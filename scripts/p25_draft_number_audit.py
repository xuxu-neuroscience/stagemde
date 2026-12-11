# -*- coding: utf-8 -*-
"""Audit the draft: every numeric token it quotes must exist in a source table.

This is deliberately shallow -- it checks that the *digits* appear in the files the
draft cites, not that each is used in the right sentence.  Semantic checks live in
p9_skeleton_claims_check.py.
"""
import os
import re

import pandas as pd

D = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
draft = open(os.path.join(ROOT, "paper_results_r4_r6.md"), encoding="utf-8").read()

# numbers the prose is allowed to use, with the file that carries them
t1 = pd.read_csv(os.path.join(D, "table1_staged_resources.tsv"), sep="\t")
pool = ""
for f in ["table1_staged_resources.tsv", "p2_variance_summary.json", "p8_macnair_curve.json",
          "p19_transfer.tsv", "p20_alpha_sweep.tsv", "p20_lobo.tsv", "p25_crosscohort.json",
          "p25_crosscohort.tsv", "p25_null.json"]:
    pool += open(os.path.join(D, f), encoding="utf-8").read()
for f in ["p19_confusion_stage6.tsv", "p25_confusion_six.tsv", "p25_confusion_four.tsv"]:
    pool += open(os.path.join(D, f), encoding="utf-8").read()
pool += t1.to_string()

nums = {}
for m in re.finditer(r"\d+\.\d+|\d{2,}", draft):
    tok = m.group(0)
    if re.match(r"^\d{4}$", tok):      # years
        continue
    nums[tok] = nums.get(tok, 0) + 1

missing = []
for tok, n in sorted(nums.items()):
    f = float(tok)
    found = tok in pool
    if not found:
        # try the rounded / unrounded counterpart
        for cand in (f, f / 100, f * 100):
            if ("%.4f" % cand).rstrip("0") in pool or ("%.2f" % cand) in pool:
                found = True
                break
    if not found:
        missing.append((tok, n))

print("distinct numeric tokens in draft: %d" % len(nums))
print("not found verbatim in a cited table: %d" % len(missing))
for tok, n in missing:
    print("  %-8s x%d" % (tok, n))
