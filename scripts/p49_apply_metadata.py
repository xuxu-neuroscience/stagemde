# -*- coding: utf-8 -*-
"""p49: render the submission metadata into the manuscript, one place to fill.

The six items no analysis can supply -- author names, affiliations, corresponding e-mail,
funding, contributions, acknowledgements -- plus the repository URL live in three small TSVs
under data/.  This script validates them, renders the title page and the Declarations, writes
CITATION.cff and a plain-text title page for the submission system, and refuses to write
anything if a required field is still empty.

Usage:
    python scripts/p49_apply_metadata.py            # validate + render
    python scripts/p49_apply_metadata.py --check    # validate only, write nothing
"""
import os
import re
import sys

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
sys.path.insert(0, os.path.join(ROOT, "scripts"))

INFO = os.path.join(DATA, "submission_info.tsv")
SUPP = os.path.join(ROOT, "additional_file_1.xlsx")

DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")


def is_doi(value):
    """True when the field holds a bare DOI rather than a URL."""
    return bool(DOI_RE.match(str(value).strip()))


def as_url(value):
    """Every URL-typed slot needs a URL, so a bare DOI is resolved to doi.org."""
    v = str(value).strip()
    return "https://doi.org/" + v if is_doi(v) else v


def as_doi(value):
    """Bare DOI from either a bare DOI or a doi.org URL; empty when the field is not a DOI."""
    v = str(value).strip()
    m = re.match(r"^https?://(?:dx\.)?doi\.org/(10\.\d{4,9}/\S+)$", v)
    if m:
        return m.group(1)
    return v if is_doi(v) else ""


def availability(repo, doi):
    """One sentence must carry both addresses: the code lives in one place, the archived
    version in another, and a reader needs the second one to cite what was actually run."""
    txt = as_url(repo)
    if doi:
        txt += " and archived at https://doi.org/" + doi
    return txt


def supp_range():
    """Sheets actually in the workbook, so the title page cannot drift from it."""
    try:
        from openpyxl import load_workbook
        names = load_workbook(SUPP, read_only=True).sheetnames
        nums = [int(m.group(1)) for m in (re.match(r"S(\d+)", n) for n in names) if m]
        if nums:
            return "S%d-S%d" % (min(nums), max(nums))
    except Exception:
        pass
    return None
AUTH = os.path.join(DATA, "submission_authors.tsv")
AFFIL = os.path.join(DATA, "submission_affiliations.tsv")
FRONT = os.path.join(ROOT, "paper_front_matter.md")
CFF = os.path.join(ROOT, "CITATION.cff")
ZENODO = os.path.join(ROOT, ".zenodo.json")
TITLE_PAGE = os.path.join(ROOT, "submission_title_page.txt")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
ORCID_RE = re.compile(r"^\d{4}-\d{4}-\d{4}-\d{3}[\dX]$")

# CRediT roles in the order the taxonomy lists them, so a generated statement reads like the
# standard rather than like whatever order the spreadsheet happened to use.
CREDIT_ORDER = [
    "conceptualization", "methodology", "software", "validation", "formal analysis",
    "investigation", "resources", "data curation", "writing - original draft",
    "writing - review & editing", "visualization", "supervision", "project administration",
    "funding acquisition",
]
CREDIT_LABEL = {
    "conceptualization": "Conceptualization", "methodology": "Methodology",
    "software": "Software", "validation": "Validation", "formal analysis": "Formal analysis",
    "investigation": "Investigation", "resources": "Resources",
    "data curation": "Data curation", "writing - original draft": "Writing – original draft",
    "writing - review & editing": "Writing – review & editing",
    "visualization": "Visualization", "supervision": "Supervision",
    "project administration": "Project administration", "funding acquisition": "Funding acquisition",
}
REQUIRED_INFO = ["title", "running_title", "funding", "acknowledgements", "repository_url"]


def read_tsv(path):
    return pd.read_csv(path, sep="\t", dtype=str, keep_default_na=False, encoding="utf-8-sig")


def corresponding_rows(auth):
    """Row mask for the corresponding author, using one definition of "yes"."""
    return auth["corresponding"].astype(str).str.strip().str.lower().isin(["yes", "true", "1"])


def initials(name):
    """'Ada B. Lovelace' -> 'ABL'; 'Ada Lovelace' -> 'AL'.  Single-token names are ambiguous."""
    parts = [p for p in re.split(r"\s+", name.strip()) if p]
    if len(parts) < 2:
        return parts[0][:1].upper() if parts else ""
    return "".join(p[0].upper() for p in parts if p[0].isalpha()) or parts[-1][:1].upper()


def load():
    info = {r["key"].strip(): str(r["value"]).strip() for _, r in read_tsv(INFO).iterrows()}
    auth = read_tsv(AUTH)
    affil = read_tsv(AFFIL)
    auth = auth[[str(a).strip() != "" for a in auth["name"]]].copy()
    affil = affil[[str(a).strip() != "" for a in affil["affiliation"]]].copy()
    return info, auth, affil


def validate(info, auth, affil, problems, warnings):
    for k in REQUIRED_INFO:
        if k not in info:
            problems.append("submission_info.tsv missing key %r" % k)
        elif not info[k]:
            problems.append("submission_info.tsv: %r is empty" % k)

    if info.get("running_title") and len(info["running_title"]) > 60:
        problems.append("running title is %d characters (max 60)" % len(info["running_title"]))

    # the package version in the metadata must be the one actually shipped
    pv = re.search(r'^version\s*=\s*"([^"]+)"', open(os.path.join(ROOT, "pyproject.toml"),
                                                    encoding="utf-8").read(), re.M)
    if pv and info.get("package_version") and info["package_version"] != pv.group(1):
        problems.append("package_version %r != pyproject %r" % (info["package_version"], pv.group(1)))

    if len(auth) == 0:
        problems.append("submission_authors.tsv: no author rows")
    if len(affil) == 0:
        problems.append("submission_affiliations.tsv: no affiliation rows")
    if len(auth) == 0 or len(affil) == 0:
        return

    nums = {str(n).strip() for n in affil["number"]}
    for _, a in auth.iterrows():
        nm = str(a["name"]).strip()
        if not nm:
            problems.append("author row %s has no name" % a["author_order"])
        got = [x.strip() for x in str(a["affiliation_numbers"]).replace(";", ",").split(",") if x.strip()]
        if not got:
            problems.append("author %r has no affiliation number" % nm)
        for g in got:
            if g not in nums:
                problems.append("author %r cites affiliation %r, which has no row" % (nm, g))
        if str(a["orcid"]).strip() and not ORCID_RE.match(str(a["orcid"]).strip()):
            problems.append("author %r has malformed ORCID %r" % (nm, a["orcid"]))
        if len([p for p in nm.split() if p]) < 2:
            warnings.append("author %r has a single-token name: initials in a generated CRediT "
                            "statement will not be meaningful -- write contributions by hand" % nm)

    corr = auth[corresponding_rows(auth)]
    if len(corr) != 1:
        problems.append("exactly one author must have corresponding=yes (found %d)" % len(corr))
    else:
        em = str(corr.iloc[0]["email"]).strip()
        if not em:
            problems.append("the corresponding author has no email")
        elif not EMAIL_RE.match(em):
            problems.append("corresponding email looks malformed: %r" % em)

    if not info.get("contributions"):
        have_roles = [(str(a["credit_roles"]).strip() != "") for _, a in auth.iterrows()]
        if not all(have_roles):
            problems.append("no contributions text, and not every author has credit_roles")

    if info.get("repository_url") and not re.match(r"^https?://\S+$", as_url(info["repository_url"])):
        problems.append("repository_url must be an http(s) URL or a bare DOI (10.xxxx/...)")
    if str(info.get("archive_doi", "")).strip() and not as_doi(info["archive_doi"]):
        problems.append("archive_doi must be a DOI (10.xxxx/...) or a doi.org URL")


def render_contributions(auth):
    """Group authors by CRediT role, in taxonomy order."""
    by_role = {}
    for _, a in auth.iterrows():
        nm = str(a["name"]).strip()
        roles = [r.strip().lower() for r in str(a["credit_roles"]).replace(";", ",").split(",") if r.strip()]
        unknown = [r for r in roles if r not in CREDIT_LABEL]
        if unknown:
            raise ValueError("unknown CRediT role(s) for %r: %r" % (nm, unknown))
        for r in roles:
            by_role.setdefault(r, []).append(initials(nm))
    bits = []
    for role in CREDIT_ORDER:
        if role in by_role:
            bits.append("%s: %s." % (CREDIT_LABEL[role], ", ".join(by_role[role])))
    return " ".join(bits)


def build_title_block(info, auth):
    marks = {}
    if any(str(x).strip().lower() in ("yes", "true", "1") for x in auth["equal_contribution"]):
        for _, a in auth.iterrows():
            if str(a["equal_contribution"]).strip().lower() in ("yes", "true", "1"):
                marks[str(a["author_order"])] = "†"
    corr_order = None
    for _, a in auth.iterrows():
        if str(a["corresponding"]).strip().lower() in ("yes", "true", "1"):
            corr_order = str(a["author_order"])

    names = []
    for _, a in auth.iterrows():
        sup = str(a["affiliation_numbers"]).strip().replace(" ", "")
        extra = marks.get(str(a["author_order"]), "")
        if str(a["author_order"]) == corr_order:
            extra += "*"
        tag = "<sup>%s%s</sup>" % (sup, extra) if (sup or extra) else ""
        names.append(str(a["name"]).strip() + tag)

    lines = ["## Title", "", "**%s**" % info["title"], "",
             "**Running title:** %s" % info["running_title"], "",
             "**Authors:** " + ", ".join(names), "", "**Affiliations:**", ""]
    for _, r in read_tsv(AFFIL).iterrows():
        if str(r["affiliation"]).strip():
            lines.append("%s. %s  " % (str(r["number"]).strip(), str(r["affiliation"]).strip()))
    lines.append("")
    if marks:
        lines += ["<sup>†</sup>These authors contributed equally to this work.", ""]
    corr_row = auth[corresponding_rows(auth)].iloc[0]
    em = str(corr_row["email"]).strip()
    lines += ["**Correspondence:** %s (%s)" % (em, str(corr_row["name"]).strip()),
              "", "---", ""]
    return "\n".join(lines)


def build_cff(info, auth):
    def split_name(nm):
        if "," in nm:
            fam, giv = [x.strip() for x in nm.split(",", 1)]
            return fam, giv
        parts = nm.split()
        return (parts[-1], " ".join(parts[:-1])) if len(parts) > 1 else (nm, "")

    out = ["cff-version: 1.2.0",
           'message: "If you use this software or the design tables, please cite the article below."',
           "title: %s" % info["title"],
           "type: software",
           "version: %s" % info.get("package_version", ""),
           "license: %s" % info.get("license", "MIT"),
           "repository-code: %s" % as_url(info["repository_url"])]
    if as_doi(info.get("archive_doi", "")):
        out.append("doi: %s" % as_doi(info["archive_doi"]))
    out += ["abstract: Detection floors, design tables, a label crosswalk and a conformal "
            "lesion-stage transfer tool for multiple sclerosis single-nucleus studies.",
            "authors:"]
    for _, a in auth.iterrows():
        fam, giv = split_name(str(a["name"]).strip())
        out.append("  - family-names: %s" % fam)
        if giv:
            out.append("    given-names: %s" % giv)
        if str(a["orcid"]).strip():
            out.append("    orcid: https://orcid.org/%s" % str(a["orcid"]).strip())
        row = read_tsv(AFFIL)
        idx = str(a["affiliation_numbers"]).split(",")[0].strip()
        m = row[[str(x).strip() == idx for x in row["number"]]]
        if len(m):
            out.append("    affiliation: %s" % str(m.iloc[0]["affiliation"]).strip())
    return "\n".join(out) + "\n"


def build_zenodo_json(info, auth):
    """Zenodo deposition metadata, generated from the same record as the manuscript.

    Hand-editing this file is how a DOI ends up attached to a different author list than the
    paper; generating it keeps one source of truth.
    """
    import json

    def split_name(nm):
        if "," in nm:
            fam, giv = [x.strip() for x in nm.split(",", 1)]
            return fam, giv
        parts = nm.split()
        return (parts[-1], " ".join(parts[:-1])) if len(parts) > 1 else (nm, "")

    creators = []
    for _, a in auth.iterrows():
        fam, giv = split_name(str(a["name"]).strip())
        c = {"name": ("%s, %s" % (fam, giv)).strip(", ")}
        idx = str(a["affiliation_numbers"]).split(",")[0].strip()
        m = read_tsv(AFFIL)[[str(x).strip() == idx for x in read_tsv(AFFIL)["number"]]]
        if len(m):
            c["affiliation"] = str(m.iloc[0]["affiliation"]).strip()
        if str(a["orcid"]).strip():
            c["orcid"] = str(a["orcid"]).strip()
        creators.append(c)

    doc = {
        "title": info["title"],
        "upload_type": "software",
        "access_right": "open",
        "license": info.get("license", "MIT"),
        "version": info.get("package_version", ""),
        "creators": creators,
        "description": (
            "<p>Code, design tables and manuscript source for a measurement audit of the "
            "multiple sclerosis lesion-stage axis. The package computes the minimum detectable "
            "lesion-stage effect for a donor-blocked design from two columns of labels, and "
            "performs conformal stage transfer with an explicit abstention rate. It ships the "
            "twelve design tables it reproduces, the expected-values table used to check them, "
            "and a self-test that regenerates the published table offline.</p>"
        ),
        "keywords": ["multiple sclerosis", "lesion staging", "detection floor",
                     "power analysis", "conformal prediction", "single-nucleus RNA sequencing",
                     "data reuse"],
        "related_identifiers": zenodo_related(info["repository_url"]),
    }
    return json.dumps(doc, indent=2, ensure_ascii=False) + "\n"


def zenodo_related(value):
    """Point at the code repository.  A bare DOI is the archive's own identifier once
    published, so it is not emitted as a related identifier (Zenodo would self-reference)."""
    v = str(value).strip()
    if is_doi(v):
        print("note: repository_url is a bare DOI, so .zenodo.json omits related_identifiers")
        return []
    return [{"identifier": v, "relation": "isIdenticalTo", "scheme": "url"}]


def build_title_page(info, auth, n_abs, n_body):
    lines = [info["title"], "", "Running title: " + info["running_title"], "", "Authors"]
    for _, a in auth.iterrows():
        sup = str(a["affiliation_numbers"]).strip()
        lines.append("  %s (%s) %s" % (str(a["name"]).strip(), sup, str(a["email"]).strip()))
    lines += ["", "Affiliations"]
    for _, r in read_tsv(AFFIL).iterrows():
        if str(r["affiliation"]).strip():
            lines.append("  %s. %s" % (str(r["number"]).strip(), str(r["affiliation"]).strip()))
    em = str(auth[corresponding_rows(auth)].iloc[0]["email"]).strip()
    lines += ["", "Corresponding author: " + em,
              "", "Abstract: %d words (limit 250)" % n_abs,
              "Main text (Background to Methods): %d words" % n_body,
              "Figures: 6", "Tables: 1",
              "Additional file: 1 (Supplementary Tables %s)" % (supp_range() or "S1"),
              "", "Repository: " + as_url(info["repository_url"])]
    if as_doi(info.get("archive_doi", "")):
        lines.append("Archive: https://doi.org/" + as_doi(info["archive_doi"]))
    return "\n".join(lines) + "\n"


def main():
    check_only = "--check" in sys.argv
    info, auth, affil = load()
    problems, warnings = [], []
    validate(info, auth, affil, problems, warnings)

    for w in warnings:
        print("WARNING:", w)
    if problems:
        print("\n%d field(s) still need a human:\n" % len(problems))
        for p in problems:
            print("  -", p)
        print("\nEdit data/submission_info.tsv, data/submission_authors.tsv and")
        print("data/submission_affiliations.tsv, then re-run this script.")
        return 2

    contrib = info["contributions"] or render_contributions(auth)
    front = open(FRONT, encoding="utf-8").read()

    title_block = build_title_block(info, auth)
    i = front.index("## Title")
    j = front.index("## Abstract")
    front = front[:i] + title_block + "\n" + front[j:]

    def sub_line(text, label, value):
        pat = re.compile(r"^\*\*%s\*\*.*$" % re.escape(label), re.M)
        if not pat.search(text):
            raise SystemExit("cannot find Declarations item %r" % label)
        return pat.sub(lambda m: "**%s** %s" % (label, value), text, count=1)

    front = sub_line(front, "Funding.", info["funding"])
    front = sub_line(front, "Authors' contributions.", contrib)
    front = sub_line(front, "Acknowledgements.", info["acknowledgements"])
    def sub_repo(text, value):
        # Replacing the placeholder only once would silently keep a stale URL on a re-run, so
        # match the sentence itself and overwrite whatever sits in it (one address or two).
        pat = re.compile(r"(are available at )(.+?)(, and the supplementary)")
        if not pat.search(text):
            raise SystemExit("cannot find the availability sentence")
        return pat.sub(lambda m: m.group(1) + value + m.group(3), text, count=1)

    front = sub_repo(front, availability(info["repository_url"], as_doi(info.get("archive_doi", ""))))

    left = [m for m in re.findall(r"\[[^\]]*to be added[^\]]*\]", front, flags=re.I)]
    if left:
        print("rendered text still contains placeholders:", left)
        return 2

    print("contributions:", contrib)
    print("corresponding:", str(auth[corresponding_rows(auth)].iloc[0]["email"]).strip())
    if check_only:
        print("\n--check: validation passed, nothing written")
        return 0

    open(FRONT, "w", encoding="utf-8", newline="\n").write(front)

    # word counts straight from the assembled manuscript, so the title page cannot disagree
    n_abs = n_body = 0
    ms = os.path.join(ROOT, "manuscript_genome_biology.md")
    if os.path.exists(ms):
        t = open(ms, encoding="utf-8").read()
        import re as _re
        from fmt import word_count
        a = t.split("## Abstract", 1)[1].split("**Keywords:**", 1)[0]
        n_abs = word_count(_re.sub(r"###\s*\w+", "", a))
        body = t.split("## Background", 1)[1].split("\n## Declarations", 1)[0]
        n_body = word_count(_re.sub(r"^#+.*$", "", body, flags=_re.M))

    open(CFF, "w", encoding="utf-8", newline="\n").write(build_cff(info, auth))
    open(ZENODO, "w", encoding="utf-8", newline="\n").write(build_zenodo_json(info, auth))
    open(TITLE_PAGE, "w", encoding="utf-8", newline="\n").write(build_title_page(info, auth, n_abs, n_body))

    # Sign the cover letter from the same record, so the letter cannot name a different person
    # than the title page.  Rebuilt from the greeting down, so re-running never stacks signatures.
    cl = os.path.join(ROOT, "cover_letter.md")
    if os.path.exists(cl):
        row = auth[corresponding_rows(auth)].iloc[0]
        sig = "%s\n\n%s" % (str(row["name"]).strip(), str(row["email"]).strip())
        txt = open(cl, encoding="utf-8").read()
        if "Yours sincerely," in txt:
            txt = txt.split("Yours sincerely,")[0].rstrip() + \
                  "\n\nYours sincerely,\n\n" + sig + "\n"
            open(cl, "w", encoding="utf-8", newline="\n").write(txt)
            print("signed", cl)
    print("\nwrote", FRONT)
    print("wrote", CFF)
    print("wrote", ZENODO)
    print("wrote", TITLE_PAGE)
    print("\nnow rebuild the manuscript:  python scripts/p44_build_manuscript.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
