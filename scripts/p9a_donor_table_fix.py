# -*- coding: utf-8 -*-
"""9a: correct the donor table after the round-5 re-parse of GSE277430 / GSE231586.

Two rows were wrong in `p1d_donor_table.tsv`:

  GSE277430  n_ms_donor = 19  ->  13
      19 was the number of CORTEX samples; the series has 23 samples from 21 case ids,
      of which 13 are MS (one MS sample per MS donor) and 8 are control. Verified by
      parsing the per-sample `case diagnosis` field (scripts/p7_gse277430_design.py).

  GSE231586  n_ms_donor = (blank) -> 1 (inferred)
      No donor field; all 8 samples share age 61 and a single harvest batch, so they are
      three blocks (CA/NAWM/RL) plus replicates from one donor. Flagged, not exposed.

The original file is left untouched; the corrected one is the one to cite.
"""
import os

import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")
D = os.path.join(BASE, "data")

d = pd.read_csv(os.path.join(D, "p1d_donor_table.tsv"), sep="\t", encoding="utf-8-sig")
d["n_ms_donor_verified"] = d["n_ms_donor"]
d["note"] = ""

m = d["accession"] == "GSE277430"
d.loc[m, "n_ms_donor_verified"] = 13.0
d.loc[m, "note"] = ("corrected from 19: 19 was the cortex-sample count; 13 MS samples "
                    "from 13 distinct MS donors (verified against case diagnosis)")

m = d["accession"] == "GSE231586"
d.loc[m, "n_ms_donor_verified"] = 1.0
d.loc[m, "note"] = ("inferred: no donor field, all 8 samples share age 61 and one harvest "
                    "batch -> CA/NAWM/RL blocks from a single donor")

v = pd.to_numeric(d["n_ms_donor_verified"], errors="coerce").dropna()
print(d[["accession", "n_samples", "n_donor_total", "n_ms_donor", "n_ms_donor_verified", "note"]]
      .to_string(index=False))
print("\nrecoverable MS donor counts:", sorted(v.tolist()))
print("n = %d  median = %.1f  max = %d" % (len(v), v.median(), v.max()))
print("exposed (excluding the inferred one):", sorted(v[v != 1.0].tolist()))

d.to_csv(os.path.join(D, "p1d_donor_table_v2.tsv"), sep="\t", index=False,
         encoding="utf-8-sig")
print("\nwrote p1d_donor_table_v2.tsv")
