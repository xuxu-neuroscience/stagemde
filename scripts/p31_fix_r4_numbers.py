# -*- coding: utf-8 -*-
"""Insert p8_mde_table.tsv into Results 4's provenance line.

Table 1 carries one row per resource, so the GSE118257 five-stage design (peak power 0.35,
sample threshold 86.5%) exists only in p8_mde_table.tsv.  Results 4's *Numbers:* line must
name that file or the audit cannot trace those two figures.
"""
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "paper_results_r4_r6.md")
t = open(P, encoding="utf-8").read()

old = ("*Numbers: `data/table1_staged_resources.tsv` (all floors, df, peak power, sample\n"
       "thresholds), `data/p8_macnair_curve.json` (power curve), `data/p2_variance_summary.json`")
new = ("*Numbers: `data/table1_staged_resources.tsv` (all floors, df, peak power, sample\n"
       "thresholds), `data/p8_mde_table.tsv` (per-design rows, including the designs Table 1\n"
       "does not carry), `data/p8_macnair_curve.json` (power curve), `data/p2_variance_summary.json`")

if old not in t:
    raise SystemExit("anchor not found")
t = t.replace(old, new, 1)
open(P, "w", encoding="utf-8", newline="\n").write(t)

i = t.find("*Numbers: `data/table1")
print(repr(t[i:i + 420]))
