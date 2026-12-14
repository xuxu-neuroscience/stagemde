"""Locate the sentences that carry an em-dash, with their paragraph index.

Used to target the style pass: the profile asks for almost no em-dash insertions.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def paras(text):
    return [p for p in re.split(r"\n\s*\n", text) if p.strip()]


for name in (sys.argv[1:] or ["paper_results_r4_r6.md", "paper_methods.md"]):
    text = open(os.path.join(ROOT, name), encoding="utf-8").read()
    print("=== %s ===" % name)
    for i, p in enumerate(paras(text)):
        if "\u2014" in p:
            flat = re.sub(r"\s+", " ", p).strip()
            for m in re.finditer(r"[^.]*\u2014[^.]*\.", flat):
                print("  para %2d: %s" % (i, m.group(0).strip()[:190]))
    print()
