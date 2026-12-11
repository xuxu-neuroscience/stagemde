# -*- coding: utf-8 -*-
"""p28: materialise GSE277435's per-sample source vocabulary as a table.

The crosswalk on the portal prints the five pathology terms this resource uses
(NAWM / active / CAL / CI / remyelinated).  Those strings only exist inside the GEO
header, so the checker had nothing to validate them against.  This writes the table
that both the portal and the supplementary material can cite.

Normalisation is the same rule the round-4 analysis used: a sample is a CONTROL if
its pathology mentions NAWM at all ("NAWM+cortex" included), which is why the
lesion:control split is 8:4 and not 11:1.
"""
import os
import re

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "data")
HDR = os.path.join(D, "geo_headers", "GSE277435.txt")

txt = open(HDR, encoding="utf-8", errors="replace").read()
titles, case, patho = None, {}, {}
for ln in txt.splitlines():
    p = [x.strip().strip('"') for x in ln.split("\t")]
    if ln.startswith("!Sample_title"):
        titles = p[1:]
    elif ln.startswith("!Sample_characteristics_ch1"):
        key = p[1].split(":", 1)[0].strip().lower()
        if key in ("case id", "tissue pathology"):
            for i, v in enumerate(p[1:]):
                (case if key == "case id" else patho)[i] = v.split(":", 1)[-1].strip()

n = len(titles)


def norm(s):
    """Map a free-text pathology string onto the resource's five-term vocabulary."""
    s = s.lower()
    if "nawm" in s:
        return "NAWM"
    if "remyelinated" in s:
        return "remyelinated"
    if re.search(r"\bcal\b", s):
        return "CAL"
    if re.search(r"\bci\b", s):
        return "CI"
    if "active" in s:
        return "active"
    return "unknown"


rows = []
for i, t in enumerate(titles):
    raw = patho.get(i, "")
    rows.append({"sample": t, "donor": case.get(i, ""), "pathology": raw,
                 "stage": norm(raw),
                 "is_wm": "cortex" not in raw.lower(),
                 "lesion": 0 if "nawm" in raw.lower() else 1})
df = pd.DataFrame(rows)

out = os.path.join(D, "p5_gse277435_samples.tsv")
df.to_csv(out, sep="\t", index=False, encoding="utf-8-sig")

print(df.to_string(index=False))
print("\nvacabulary: %s" % sorted(df["stage"].unique()))
print("lesion:control = %d:%d   pure-WM samples = %d"
      % (df["lesion"].sum(), (1 - df["lesion"]).sum(), df["is_wm"].sum()))
print("donors = %d   samples per donor = %s"
      % (df["donor"].nunique(), sorted(df.groupby("donor").size().tolist())))
print("wrote %s" % out)
