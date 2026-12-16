# -*- coding: utf-8 -*-
"""p44: assemble the Genome Biology manuscript from the section drafts.

- renames Introduction -> Background
- renders [@key] placeholders as numbered citations (first-appearance order)
- inserts Conclusions before Methods, and Declarations after Methods
- strips internal *Numbers:* / word-count lines
- appends figure legends, Table 1 and the numbered reference list
"""
import os
import re
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fmt import word_count  # one definition of "word" for every word limit in the project

ROOT = os.path.join(os.path.dirname(__file__), "..")
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "manuscript_genome_biology.md")

PAT = re.compile(r"\[(@[A-Za-z0-9_]+(?:;@[A-Za-z0-9_]+)*)\]")


def load_num():
    d = pd.read_csv(os.path.join(DATA, "citation_map.tsv"), sep="\t")
    return {r["key"]: int(r["number"]) for _, r in d.iterrows()}


def render(text, num):
    def repl(m):
        nums = sorted({num[k.lstrip("@")] for k in m.group(1).split(";")})
        groups, start, prev = [], nums[0], nums[0]
        for n in nums[1:]:
            if n == prev + 1:
                prev = n
            else:
                groups.append((start, prev))
                start = prev = n
        groups.append((start, prev))
        parts = []
        for a, b in groups:
            if b >= a + 2:
                parts.append(f"{a}-{b}")
            elif b == a + 1:
                parts.append(f"{a},{b}")
            else:
                parts.append(f"{a}")
        return "[" + ",".join(parts) + "]"
    return PAT.sub(repl, text)


def strip_meta(text):
    """Remove the working provenance paragraphs.

    Each section ends with a paragraph beginning "*Numbers:" and usually ending with
    "Word count: N.*".  Dropping only the first line -- the old behaviour -- left the file names
    and the word count in the assembled manuscript, where a reviewer reads them as a broken
    sentence.  Remove the whole paragraph, then sweep any stray single-line marker.
    """
    text = re.sub(r"(?s)\n\*Numbers:.*?(?=\n\n|\Z)", "", text)
    keep = []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("*Numbers:") or re.match(r"^\*?Word count", s, re.I):
            continue
        keep.append(line)
    return "\n".join(keep).strip()


def between(fn, start, end=None):
    text = open(os.path.join(ROOT, fn), encoding="utf-8").read()
    i = text.find(start)
    if i < 0:
        raise SystemExit(f"{start!r} not found in {fn}")
    text = text[i:]
    if end:
        j = text.find(end, len(start))
        if j > 0:
            text = text[:j]
    return strip_meta(text)


def main():
    num = load_num()
    front = open(os.path.join(ROOT, "paper_front_matter.md"), encoding="utf-8").read()

    title_block = front.split("## Title", 1)[1].split("## Abstract", 1)[0].strip()
    title = " ".join(l.strip("* ").strip() for l in
                     title_block.split("**Running title:**")[0].splitlines() if l.strip())
    running = " ".join(l.strip("* ").strip() for l in
                       title_block.split("**Running title:**")[1].split("**Authors:**")[0].splitlines()
                       if l.strip())
    authors_region = title_block.split("**Authors:**", 1)[1].split("**Correspondence:**", 1)[0]
    # Authors and Affiliations are separate fields on the title page; splitting them here
    # keeps the affiliation block from being swallowed into the author line.
    if "**Affiliations:**" in authors_region:
        authors_part, affil_part = authors_region.split("**Affiliations:**", 1)
    else:
        authors_part, affil_part = authors_region, ""
    authors = " ".join(l.strip() for l in authors_part.splitlines() if l.strip())
    affil = " ".join(l.strip() for l in affil_part.splitlines() if l.strip())
    corr = " ".join(l.strip() for l in
                    title_block.split("**Correspondence:**")[1].splitlines()
                    if l.strip()).split("---")[0].strip()
    if "*" in corr:
        raise SystemExit("title block: stray emphasis marker in the correspondence line: %r" % corr)
    if authors.endswith("*") or authors.startswith("*"):
        raise SystemExit("title block: stray emphasis marker at the edge of the author line")
    if os.environ.get("STAGEMDE_DEBUG_TITLE"):
        print("DEBUG authors=%r" % authors)
        print("DEBUG corr=%r" % corr)
    abstract = "## Abstract" + front.split("## Abstract", 1)[1].split("**Keywords:**", 1)[0]
    keywords = "**Keywords:**" + front.split("**Keywords:**", 1)[1].split("## Declarations", 1)[0]
    declarations = "## Declarations" + front.split("## Declarations", 1)[1]

    background = between("paper_introduction.md", "## Introduction").replace(
        "## Introduction", "## Background", 1)
    results = between("paper_results_r4_r6.md", "## Results 1", "## Notes for integration")
    # The draft keeps numbered Results sections, because p29 audits them section by section and
    # p47 keys its counts on them.  The manuscript carries one unnumbered "## Results" with one
    # "### " subheading per section, which is the journal's convention.  Both substitutions are
    # asserted so that a renumbered draft cannot silently produce a heading-less Results.
    results, n_first = re.subn(r"^## Results 1 — ", "## Results\n\n### ", results, count=1, flags=re.M)
    results, n_rest = re.subn(r"^## Results [2-9] — ", "### ", results, flags=re.M)
    if n_first != 1 or n_rest != 5:
        raise SystemExit("results heading transform matched %d + %d (want 1 + 5)"
                         % (n_first, n_rest))
    discussion = between("paper_discussion.md", "## Discussion")
    conclusions = between("paper_conclusions.md", "## Conclusions")
    methods = between("paper_methods.md", "## Methods")

    back = open(os.path.join(ROOT, "paper_back_matter.md"), encoding="utf-8").read()
    legends = "## Figure legends" + back.split("## Figure legends", 1)[1].split("## Table", 1)[0]
    table_note = back.split("## Table", 1)[1].strip()

    table1 = open(os.path.join(DATA, "table1_staged_resources.md"), encoding="utf-8").read().strip()
    refs = open(os.path.join(DATA, "references_numbered.md"), encoding="utf-8").read()
    refs = refs.split("# References", 1)[1].strip()

    parts = [
        "# " + title,
        "",
        "**Running title:** " + running,
        "",
        "**Authors:** " + authors,
        "",
        "**Affiliations:** " + affil,
        "",
        "**Correspondence:** " + corr,
        "",
        "---",
        "",
        render(abstract.strip(), num),
        "",
        keywords.strip(),
        "",
        "---",
        "",
        render(background, num),
        "",
        render(results, num),
        "",
        render(discussion, num),
        "",
        render(conclusions, num),
        "",
        render(methods, num),
        "",
        declarations.strip(),
        "",
        render(legends.strip(), num),
        "",
        "## Table 1",
        "",
        table_note.strip(),
        "",
        table1,
        "",
        "## References",
        "",
        refs,
        "",
        "## Additional file 1",
        "",
        "**Additional file 1: Supplementary Tables S1–S26.** S1 variance decomposition; S2",
        "oligodendrocyte substate statistics; S3 six-state scores; S4 marker-heatmap values; S5",
        "snATAC barcode-to-sample mapping; S6 design table; S7 census classification; S8",
        "within-cohort transfer; S9 cross-cohort transfer. S10–S26 are the per-claim tables behind",
        "the remaining numbers: the 500-permutation null, the two per-bank decompositions, the two",
        "MDE predictions, the positive-control composition contrast, OPC weighting, per-donor",
        "composition, the audit of the ten series without a processed matrix, the within- and",
        "cross-cohort confusion matrices, leave-one-bank-out transfer, the conformal alpha sweep,",
        "the 92-sample design table, the stage-by-bank collinearity, the field-by-field value scan,",
        "the lesion-only confusion matrix and the snATAC power result. Each sheet is an unmodified",
        "copy of the source table, with the file name recorded in the README sheet.",
        "",
    ]
    text = "\n".join(parts)
    if "[@" in text:
        left = PAT.findall(text)
        raise SystemExit(f"unrendered placeholders: {left[:5]}")
    open(OUT, "w", encoding="utf-8").write(text)

    # counts
    def wc(s):
        return word_count(s)

    body = "\n".join([background, results, discussion, conclusions, methods])
    print("wrote", OUT)
    print("abstract words:", wc(re.sub(r"###\s*\w+", "", abstract.replace("## Abstract", "", 1))))
    # Count from the file just written, not from the section strings: counting the pieces
    # disagreed with the assembled manuscript by 41 words (headings and separators).
    ms = open(OUT, encoding="utf-8").read()
    region = ms.split("\n## Background\n", 1)[1].split("\n## Declarations", 1)[0]
    print("main text words:", wc(re.sub(r"\[\d+(?:[-,]\d+)*\]", "",
                                     re.sub(r"^#+.*$", "", region, flags=re.M))))
    print("citations rendered:", len(PAT.findall(open(
        os.path.join(ROOT, "paper_introduction.md"), encoding="utf-8").read())))


if __name__ == "__main__":
    main()
