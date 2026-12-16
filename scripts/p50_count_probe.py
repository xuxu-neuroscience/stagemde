# -*- coding: utf-8 -*-
"""p50: the assembled manuscript's word count must be unambiguous.

Three ways of counting the same file used to disagree by 255 words because splitting on
"## Background" also matches the "### Background" subheading in the abstract, and by a further
41 because headings and "---" separators are counted when you count the sections separately
but stripped when you count the assembly.  This check makes the count single-valued and keeps
the trap documented.

Exit 0 only if the whole-region count equals the sum over sections.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from fmt import word_count as wc

HEAD = re.compile(r"^#+.*$", re.M)
CITE = re.compile(r"\[\d+(?:[-,]\d+)*\]")


def prose(s):
    return wc(CITE.sub("", HEAD.sub("", s)))


def main():
    ms = os.path.join(ROOT, "manuscript_genome_biology.md")
    t = open(ms, encoding="utf-8").read()

    body = "## Background" + t.split("\n## Background\n", 1)[1].split("\n## Declarations", 1)[0]
    whole = prose(body)

    parts = re.split(r"^## (.+)$", CITE.sub("", body), flags=re.M)
    per = {}
    for i in range(1, len(parts), 2):
        name = parts[i].strip()
        block = parts[i + 1]
        if name == "Results":
            # One "## Results" heading with six "### " subsections in the manuscript.
            subs = re.split(r"^### (.+)$", block, flags=re.M)
            for k in range(1, len(subs), 2):
                per["Results %d" % (k // 2 + 1)] = wc(HEAD.sub("", subs[k + 1]))
            continue
        key = name if not name.startswith("Results") else name.split(" — ")[0]
        per[key] = wc(HEAD.sub("", block))
    sections = sum(per.values())

    naive = t.split("## Background", 1)[1].split("## Declarations", 1)[0]
    print("whole region (exact heading) : %d" % whole)
    print("sum over sections            : %d" % sections)
    print("naive split (wrong delimiter): %d  (adds the abstract and keywords)" % prose(naive))
    print("")
    for k in ["Background", "Results 1", "Results 2", "Results 3", "Results 4", "Results 5",
              "Results 6", "Discussion", "Conclusions", "Methods"]:
        if k in per:
            print("  %-12s %d" % (k, per[k]))

    bad = 0
    if whole != sections:
        print("\nFAIL: region count %d != sum over sections %d" % (whole, sections))
        bad = 1
    if prose(naive) == whole:
        print("\nFAIL: the naive delimiter is supposed to differ; the trap check is broken")
        bad = 1
    if not bad:
        print("\nOK: one value, %d words" % whole)
    return bad


if __name__ == "__main__":
    sys.exit(main())
