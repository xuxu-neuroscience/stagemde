# -*- coding: utf-8 -*-
"""p45: check the assembled Genome Biology manuscript against the journal's rules.

Checks: abstract length and three-part structure, keyword count, section order,
figure-legend title/body limits, figure files, citation numbering and coverage,
absence of unrendered placeholders, and the presence of every required
Declarations item.
"""
import os
import re
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fmt import word_count  # same counter p44 prints, so the two cannot disagree

ROOT = os.path.join(os.path.dirname(__file__), "..")
MS = os.path.join(ROOT, "manuscript_genome_biology.md")
FIGDIR = os.path.join(ROOT, "figures")


def wc(s):
    return word_count(s)


def main():
    t = open(MS, encoding="utf-8").read()
    problems = []

    # abstract
    abs_txt = t.split("## Abstract", 1)[1].split("**Keywords:**", 1)[0]
    n_abs = wc(re.sub(r"###\s*\w+", "", abs_txt))
    print("abstract words: %d (limit 250)" % n_abs)
    if n_abs > 250:
        problems.append("abstract over 250 words")
    for sec in ("Background", "Results", "Conclusions"):
        if "### " + sec not in abs_txt:
            problems.append("abstract missing " + sec)

    # keywords
    kw = t.split("**Keywords:**", 1)[1].split("---", 1)[0]
    kws = [x.strip() for x in kw.replace("\n", " ").split(";") if x.strip()]
    print("keywords: %d" % len(kws))
    if not 3 <= len(kws) <= 10:
        problems.append("keyword count outside 3-10")

    # section order
    heads = [m.group(1) for m in re.finditer(r"^## (.+)$", t, flags=re.M)]
    want = ["Abstract", "Background", "Discussion", "Conclusions", "Methods",
            "Declarations", "Figure legends", "Table 1", "References"]
    pos = {}
    for w in want:
        idx = next((i for i, h in enumerate(heads) if h.startswith(w)), None)
        if idx is None:
            problems.append("missing section " + w)
        else:
            pos[w] = idx
    if len(pos) == len(want) and list(pos.values()) != sorted(pos.values()):
        problems.append("section order wrong: %r" % pos)
    print("sections:", " | ".join(heads))

    # figure legends
    leg = t.split("## Figure legends", 1)[1].split("## Table 1", 1)[0]
    entries = re.findall(r"\*\*(Fig\. \d+[^*]+)\*\*(.*?)(?=\n\n\*\*Fig\.|\Z)", leg, flags=re.S)
    print("figure legends: %d" % len(entries))
    for title, body in entries:
        ntitle, nbody = wc(title), wc(body)
        print("  %-70s title=%d body=%d" % (title[:70], ntitle, nbody))
        if ntitle > 15:
            problems.append("legend title >15 words: " + title)
        if nbody > 300:
            problems.append("legend body >300 words: " + title)

    # figure files
    for k in range(1, 7):
        png = os.path.join(FIGDIR, "Fig%d_" % k)
        hits = [f for f in os.listdir(FIGDIR) if f.startswith("Fig%d_" % k)]
        if not hits:
            problems.append("no figure file for Fig %d" % k)
        else:
            print("  Fig%d file: %s" % (k, hits[0]))

    # citations
    body = t.split("## Background", 1)[1].split("## References", 1)[0]
    nums = set()
    for c in re.findall(r"\[(\d+(?:[-,]\d+)*)\]", body):
        for part in c.split(","):
            if "-" in part:
                a, b = part.split("-")
                nums.update(range(int(a), int(b) + 1))
            else:
                nums.add(int(part))
    refs = re.findall(r"^(\d+)\. ", t.split("## References", 1)[1], flags=re.M)
    nrefs = len(refs)
    print("references listed: %d; cited numbers: %d" % (nrefs, len(nums)))
    if sorted(nums) != list(range(1, nrefs + 1)):
        problems.append("citation numbers do not cover 1..%d: %r" % (nrefs, sorted(nums)))
    if "[@" in t:
        problems.append("unrendered placeholders")

    # Internal working notes must never reach a submission: a provenance paragraph or a
    # backticked .tsv reads as a broken sentence to a reviewer, and it was leaking once.
    if "*Numbers:" in t or re.search(r"(?i)word count:", t):
        problems.append("working provenance (*Numbers: / Word count:) leaked into the manuscript")
    leaked = re.findall(r"`[^`\n]*\.(?:tsv|json|npz|rds)`", t)
    if leaked:
        problems.append("internal filenames in the manuscript: %r" % leaked[:3])

    # --submission-ready is the gate to run on the day of submission: every human-supplied
    # field must have been rendered by p49 by then.
    if "--submission-ready" in sys.argv:
        left = re.findall(r"\[[^\]]*to be added[^\]]*\]", t, flags=re.I)
        if left:
            problems.append("submission-ready: %d placeholder(s) remain: %r" % (len(left), left))
        print("submission-ready gate: %s" % ("pass" if not left else "%d placeholder(s)" % len(left)))

    # declarations
    dec = t.split("## Declarations", 1)[1]
    for item in ("Ethics approval", "Consent for publication", "Availability of data",
                 "Competing interests", "Funding", "Authors' contributions", "Acknowledgements"):
        if item not in dec:
            problems.append("declaration missing: " + item)

    # table title
    tt = t.split("## Table 1", 1)[1].strip().split("\n", 1)[0].strip("* ").strip()
    print("table title words:", wc(tt))
    if wc(tt) > 15:
        problems.append("table title >15 words")

    # main text
    main = t.split("\n## Background\n", 1)[1].split("\n## Declarations", 1)[0]
    prose = re.sub(r"\[\d+(?:[-,]\d+)*\]", "", re.sub(r"^#+.*$", "", main, flags=re.M))
    print("main text words (Background..Methods): %d prose, %d with citation numbers"
          % (wc(prose), wc(re.sub(r"^#+.*$", "", main, flags=re.M))))

    print("\n%d problems" % len(problems))
    for p in problems:
        print(" -", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
