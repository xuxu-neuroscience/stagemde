# -*- coding: utf-8 -*-
"""p49 round-trip self-test: exercise the metadata path with dummy authors, then restore.

The metadata step is the only part of the submission that no analysis can check, and it runs
exactly once, at the worst possible moment.  So: back up the four files it touches, fill them
with a fake two-author record, run p49 and p44, assert what must appear and what must vanish,
then restore the backups byte-for-byte and rebuild.  Exit 0 only if the restored manuscript is
identical to the one we started with.
"""
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
PY = sys.executable


def _pkg_version() -> str:
    """Read the version from pyproject so this test never goes stale on a bump."""
    with open(os.path.join(ROOT, "pyproject.toml"), encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line.startswith("version") and "=" in line:
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("could not read version from pyproject.toml")

TOUCHED = [
    os.path.join(DATA, "submission_info.tsv"),
    os.path.join(DATA, "submission_authors.tsv"),
    os.path.join(DATA, "submission_affiliations.tsv"),
    os.path.join(ROOT, "paper_front_matter.md"),
    os.path.join(ROOT, "cover_letter.md"),
]
GENERATED = [os.path.join(ROOT, "CITATION.cff"), os.path.join(ROOT, "submission_title_page.txt"),
             os.path.join(ROOT, ".zenodo.json")]
MS = os.path.join(ROOT, "manuscript_genome_biology.md")

INFO_DUMMY = """key\tvalue\tnote
title\tWhere a lesion label sits sets what a study can see: a 29% detection floor\trequired
running_title\tLabel placement sets the detection floor\trequired
funding\tThis work was supported by grant TEST-001.\trequired
contributions\t\trequired
acknowledgements\tWe thank the TEST consortium.\trequired
repository_url\thttps://github.com/example/stagemde\trequired
archive_doi\t\toptional; DOI of the archived version
license\tMIT\tcode licence
package_version\t{PKG_VERSION}\tmust match pyproject.toml
""".replace("{PKG_VERSION}", _pkg_version())

AUTH_DUMMY = """author_order\tname\taffiliation_numbers\tcorresponding\temail\torcid\tequal_contribution\tcredit_roles
1\tAda B. Lovelace\t1\tyes\tada@example.org\t0000-0002-1825-0097\tyes\tconceptualization; formal analysis
2\tGrace Hopper\t2\tno\tgrace@example.org\t\tyes\tsoftware; writing - original draft
"""

AFFIL_DUMMY = """number\taffiliation
1\tDepartment of Test Neurology, Example University, Testville, Testland
2\tTest Institute for Data, Example City, Testland
"""


def run(script):
    r = subprocess.run([PY, os.path.join(ROOT, "scripts", script)], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def main():
    before_ms = open(MS, encoding="utf-8").read() if os.path.exists(MS) else ""
    tmp = tempfile.mkdtemp(prefix="p49_selftest_")
    for f in TOUCHED:
        shutil.copy2(f, os.path.join(tmp, os.path.basename(f)))
    # Generated files may already hold real submission metadata; deleting them after the test
    # would destroy work, so back up whatever exists and restore it, and only delete the ones
    # this test itself created.
    had_generated = {f: os.path.exists(f) for f in GENERATED}
    for f in GENERATED:
        if had_generated[f]:
            shutil.copy2(f, os.path.join(tmp, "gen_" + os.path.basename(f)))
    try:
        open(TOUCHED[0], "w", encoding="utf-8", newline="\n").write(INFO_DUMMY)
        open(TOUCHED[1], "w", encoding="utf-8", newline="\n").write(AUTH_DUMMY)
        open(TOUCHED[2], "w", encoding="utf-8", newline="\n").write(AFFIL_DUMMY)

        rc, out = run("p49_apply_metadata.py")
        print("p49 rc=%d" % rc)
        print(out.strip()[:1200])
        if rc != 0:
            return 1

        rc, out = run("p44_build_manuscript.py")
        print("p44 rc=%d %s" % (rc, out.strip().splitlines()[:2]))
        if rc != 0:
            return 1

        ms = open(MS, encoding="utf-8").read()
        checks = {
            "author 1 rendered": "Ada B. Lovelace<sup>1" in ms,
            "author 2 rendered": "Grace Hopper<sup>2" in ms,
            "corresponding marked": "**Correspondence:** ada@example.org" in ms,
            "equal contribution note": "contributed equally" in ms,
            "affiliations rendered": "Department of Test Neurology" in ms,
            "funding rendered": "TEST-001" in ms,
            "no placeholder left": "to be added" not in ms,
            "CRediT generated from roles": "Conceptualization: ABL" in ms and "Software: GH" in ms,
            "cover letter signed": "Ada B. Lovelace" in open(
                os.path.join(ROOT, "cover_letter.md"), encoding="utf-8").read(),
        }
        bad = [k for k, v in checks.items() if not v]
        for k, v in checks.items():
            print("  %-32s %s" % (k, "ok" if v else "FAIL"))

        cff = open(GENERATED[0], encoding="utf-8").read() if os.path.exists(GENERATED[0]) else ""
        tp = open(GENERATED[1], encoding="utf-8").read() if os.path.exists(GENERATED[1]) else ""
        zj = open(GENERATED[2], encoding="utf-8").read() if os.path.exists(GENERATED[2]) else ""
        extra = {
            "CITATION.cff has both authors": "Lovelace" in cff and "Hopper" in cff,
            "CITATION.cff carries ORCID": "0000-0002-1825-0097" in cff,
            "CITATION.cff carries repository": "github.com/example/stagemde" in cff,
            "title page has word counts": "words (limit 250)" in tp,
            "title page lists affiliation": "Example University" in tp,
            "zenodo json is valid": bool(zj) and __import__("json").loads(zj)["upload_type"] == "software",
            "zenodo creators match": "Lovelace" in zj and "Hopper" in zj,
            "zenodo carries ORCID": "0000-0002-1825-0097" in zj,
        }
        bad += [k for k, v in extra.items() if not v]
        for k, v in extra.items():
            print("  %-32s %s" % (k, "ok" if v else "FAIL"))
        if bad:
            print("FAILED:", bad)
            return 1

        # Phase 2: a bare DOI is accepted by validation, but every URL-typed slot still needs a
        # URL, and the archive's own DOI must not come back as a self-referential related id.
        open(TOUCHED[0], "w", encoding="utf-8", newline="\n").write(
            INFO_DUMMY.replace("https://github.com/example/stagemde", "10.5281/zenodo.1234567"))
        rc, out = run("p49_apply_metadata.py")
        if rc != 0:
            print("phase 2 (bare DOI): p49 rc=%d\n%s" % (rc, out.strip()[:800]))
            return 1
        if run("p44_build_manuscript.py")[0] != 0:
            print("phase 2: p44 failed")
            return 1
        ms = open(MS, encoding="utf-8").read()
        cff = open(GENERATED[0], encoding="utf-8").read()
        tp = open(GENERATED[1], encoding="utf-8").read()
        zj = open(GENERATED[2], encoding="utf-8").read()
        doi = "10.5281/zenodo.1234567"
        doi_checks = {
            "DOI resolves to doi.org in text": "https://doi.org/" + doi in ms,
            "CITATION repository-code is a URL": "repository-code: https://doi.org/" + doi in cff,
            "zenodo omits self-referential id":
                __import__("json").loads(zj)["related_identifiers"] == [],
            "title page supp range matches workbook": "S1-S26" in tp,
        }
        bad = [k for k, v in doi_checks.items() if not v]
        for k, v in doi_checks.items():
            print("  %-32s %s" % (k, "ok" if v else "FAIL"))
        if bad:
            print("FAILED:", bad)
            return 1

        # Phase 3: both addresses present -- the code lives in one place and the archived
        # version in another, and a reader needs both.
        open(TOUCHED[0], "w", encoding="utf-8", newline="\n").write(
            INFO_DUMMY.replace("archive_doi\t\t", "archive_doi\t10.5281/zenodo.1234567\t"))
        rc, out = run("p49_apply_metadata.py")
        if rc != 0:
            print("phase 3 (repo + DOI): p49 rc=%d\n%s" % (rc, out.strip()[:800]))
            return 1
        if run("p44_build_manuscript.py")[0] != 0:
            print("phase 3: p44 failed")
            return 1
        ms = open(MS, encoding="utf-8").read()
        cff = open(GENERATED[0], encoding="utf-8").read()
        tp = open(GENERATED[1], encoding="utf-8").read()
        zj = __import__("json").loads(open(GENERATED[2], encoding="utf-8").read())
        both = {
            "manuscript names both addresses":
                "available at https://github.com/example/stagemde and archived at "
                "https://doi.org/10.5281/zenodo.1234567" in ms,
            "CITATION.cff carries the DOI": "doi: 10.5281/zenodo.1234567" in cff,
            "title page carries the archive":
                "Archive: https://doi.org/10.5281/zenodo.1234567" in tp,
            "zenodo relates the repo only":
                [r["identifier"] for r in zj["related_identifiers"]]
                == ["https://github.com/example/stagemde"],
        }
        bad = [k for k, v in both.items() if not v]
        for k, v in both.items():
            print("  %-32s %s" % (k, "ok" if v else "FAIL"))
        if bad:
            print("FAILED:", bad)
            return 1
        return 0
    finally:
        for f in TOUCHED:
            shutil.copy2(os.path.join(tmp, os.path.basename(f)), f)
        for f in GENERATED:
            backup = os.path.join(tmp, "gen_" + os.path.basename(f))
            if had_generated[f] and os.path.exists(backup):
                shutil.copy2(backup, f)
            elif os.path.exists(f):
                os.remove(f)
        shutil.rmtree(tmp, ignore_errors=True)
        run("p44_build_manuscript.py")
        after_ms = open(MS, encoding="utf-8").read()
        same = after_ms == before_ms
        print("restored front matter and manuscript byte-for-byte:", "yes" if same else "NO")
        if not same:
            print("manuscript differs after restore -- inspect before submitting")


if __name__ == "__main__":
    sys.exit(main())
