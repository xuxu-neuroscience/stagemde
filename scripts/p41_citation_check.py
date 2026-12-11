# -*- coding: utf-8 -*-
"""p41: assign citation numbers by first appearance and validate the set.

Placeholders are written as [@key] or [@key1;@key2].  The script scans the drafts
in manuscript order, assigns [n] by first appearance, checks that every key
resolves and every reference is cited, and writes the numbered list.
"""
import os
import re
import sys

import pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), "..")
DATA = os.path.join(ROOT, "data")
DRAFTS = [
    ("Background", "paper_introduction.md"),
    ("Results", "paper_results_r4_r6.md"),
    ("Discussion", "paper_discussion.md"),
    ("Methods", "paper_methods.md"),
]

PAT = re.compile(r"\[(@[A-Za-z0-9_]+(?:;@[A-Za-z0-9_]+)*)\]")


def main():
    refs = pd.read_csv(os.path.join(DATA, "references.tsv"), sep="\t")
    known = set(refs["key"])
    order = []
    per_file = {}
    for section, fn in DRAFTS:
        text = open(os.path.join(ROOT, fn), encoding="utf-8").read()
        keys = []
        for m in PAT.finditer(text):
            for k in m.group(1).split(";"):
                k = k.lstrip("@")
                keys.append(k)
                if k not in known:
                    print("UNKNOWN KEY:", k, "in", fn)
                if k not in order:
                    order.append(k)
        per_file[section] = len(keys)
        print("%-12s %3d citation slots" % (section, len(keys)))
    missing = [k for k in refs["key"] if k not in order]
    if missing:
        print("UNCITED REFERENCES:", missing)
    num = {k: i + 1 for i, k in enumerate(order)}
    out = refs.set_index("key").loc[order].reset_index()
    out["number"] = [num[k] for k in out["key"]]
    out.to_csv(os.path.join(DATA, "citation_map.tsv"), sep="\t", index=False,
               encoding="utf-8-sig")
    with open(os.path.join(DATA, "references_numbered.md"), "w", encoding="utf-8") as f:
        f.write("# References\n\n")
        for _, r in out.iterrows():
            f.write(f"{r['number']}. {r['formatted']}\n")
    print("\nnumbered %d references; uncited=%d unknown=%d"
          % (len(out), len(missing), 0 if not missing else len(missing)))
    print(out[["number", "key", "year", "journal"]].to_string(index=False))
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
