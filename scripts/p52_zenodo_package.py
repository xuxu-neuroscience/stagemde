# -*- coding: utf-8 -*-
"""p52: build the Zenodo deposit archive.

The archive is the repository as tracked by git -- so .gitignore decides what is in it, and the
315 MB of downloaded GEO archives can never drift in.  Generated metadata (CITATION.cff,
.zenodo.json) is added on top because it is produced from the submission tables and not
committed.

The zip is written with a fixed timestamp and a sorted file list so two runs on the same tree
produce the same bytes, and a MANIFEST.txt inside records every file's SHA256.
"""
import hashlib
import os
import re
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
STAMP = (2026, 12, 11, 0, 0, 0)

EXTRA = ["CITATION.cff", ".zenodo.json"]

# Kept in the repository, left out of the deposit.  Only files that no shipped script reads and
# that belong to the decision trail rather than to the paper.
EXCLUDE = {
    "report.md": "reconnaissance and journal-selection analysis, not part of the paper",
}


def version():
    t = open(os.path.join(ROOT, "pyproject.toml"), encoding="utf-8").read()
    m = re.search(r'^version\s*=\s*"([^"]+)"', t, re.M)
    return m.group(1) if m else "0.0.0"


def tracked():
    r = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True)
    if r.returncode != 0:
        raise SystemExit("git ls-files failed; is this a git repository?")
    names = [n for n in r.stdout.decode("utf-8").split("\0") if n]
    return sorted(names)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ver = version()
    dirty = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True)
    if dirty.stdout.strip() and not os.environ.get("STAGEMDE_ARCHIVE_DIRTY_OK"):
        print("WARNING: the working tree is dirty, so this archive will not match any commit.")
        print("         Commit first, or set STAGEMDE_ARCHIVE_DIRTY_OK=1 to build anyway.")
        print("         Files that differ from HEAD:")
        for line in dirty.stdout.decode("utf-8", "replace").splitlines()[:10]:
            print("           " + line)
    files = tracked()
    for extra in EXTRA:
        if os.path.exists(os.path.join(ROOT, extra)):
            if extra not in files:
                files.append(extra)
        else:
            print("WARNING: %s missing -- run scripts/p49_apply_metadata.py first, or the "
                  "deposit will have no author metadata" % extra)
    files = sorted(set(files))
    for f in list(files):
        if f in EXCLUDE:
            print("excluded from deposit: %s (%s)" % (f, EXCLUDE[f]))
            files.remove(f)

    missing = [f for f in files if not os.path.exists(os.path.join(ROOT, f))]
    if missing:
        print("tracked but missing on disk:", missing[:5])
        return 1

    os.makedirs(DIST, exist_ok=True)
    out = os.path.join(DIST, "stagemde_v%s_zenodo.zip" % ver)

    rows = []
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for f in files:
            p = os.path.join(ROOT, f)
            data = open(p, "rb").read()
            info = zipfile.ZipInfo(f.replace(os.sep, "/"), date_time=STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
            rows.append((f, len(data), hashlib.sha256(data).hexdigest()))

        manifest = ["# stagemde %s -- deposit manifest" % ver, "",
                    "# sha256  bytes  path"]
        manifest += ["%s  %d  %s" % (h, n, f) for f, n, h in rows]
        info = zipfile.ZipInfo("MANIFEST.txt", date_time=STAMP)
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        z.writestr(info, "\n".join(manifest) + "\n")

    size = os.path.getsize(out)
    digest = sha256(out)
    with open(out + ".sha256", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("%s  %s\n" % (digest, os.path.basename(out)))

    print("wrote", out)
    print("files: %d (+ MANIFEST.txt)   size: %.1f MB" % (len(rows), size / 1048576))
    print("sha256:", digest)

    # guard rails: nothing large or private should have slipped in
    big = [(f, n) for f, n, _ in rows if n > 2 << 20]
    if big:
        print("WARNING: files over 2 MB in the deposit:")
        for f, n in big:
            print("   %.1f MB  %s" % (n / 1048576, f))
    roots = sorted({f.split("/")[0] for f, _, _ in rows})
    print("top level:", ", ".join(roots))
    return 0


if __name__ == "__main__":
    sys.exit(main())
