# -*- coding: utf-8 -*-
"""13: value-based re-scan of the census.

The census classified a dataset as staged when a characteristics *key* looked like a
stage field (lesion / area / pathology ...). GSE279180 shows the failure mode: its
activity axis lives under the key "genotype". This scans the cached headers for the
*values* instead, and prints every dataset that carries an activity-axis label per
sample, with the field it hides under.
"""
import os
import re

import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")
HDR = os.path.join(BASE, "data", "geo_headers")
D = os.path.join(BASE, "data")

ACT = re.compile(r"chronic active|chronic inactive|remyelinating|remyelinated|"
                 r"(^|[^a-z])(cal|cil|rl|nawm)([^a-z]|$)|active lesion", re.I)
AREA = re.compile(r"(^|[^a-z])(wml|gml|nagm)([^a-z]|$)", re.I)

rows = []
for fn in sorted(os.listdir(HDR)):
    gse = fn.replace(".txt", "")
    txt = open(os.path.join(HDR, fn), encoding="utf-8", errors="replace").read()
    n_titles, chars = 0, {}
    for ln in txt.splitlines():
        parts = [x.strip().strip('"') for x in ln.split("\t")]
        if ln.startswith("!Sample_title"):
            n_titles = len(parts) - 1
        elif ln.startswith("!Sample_characteristics_ch1"):
            for i, v in enumerate(parts[1:]):
                if ":" in v:
                    k, x = v.split(":", 1)
                    chars.setdefault(k.strip().lower(), {})[i] = x.strip()
    hit = None
    for k, d in chars.items():
        vals = [v for v in d.values() if v]
        if len(vals) < 0.8 * n_titles:
            continue
        n_act = sum(1 for v in vals if ACT.search(v))
        n_area = sum(1 for v in vals if AREA.search(v))
        if n_act >= 2 or n_area >= 2:
            hit = (k, n_act, n_area, sorted(set(vals))[:6])
            break
    rows.append(dict(accession=gse, n_samples=n_titles, field=hit[0] if hit else "",
                     n_activity=hit[1] if hit else 0, n_area=hit[2] if hit else 0,
                     values="; ".join(hit[3]) if hit else ""))

df = pd.DataFrame(rows).sort_values(["n_activity", "n_area"], ascending=False)
df.to_csv(os.path.join(D, "p13_census_value_scan.tsv"), sep="\t", index=False,
          encoding="utf-8-sig")
hit = df[df["field"] != ""]
print(hit.to_string(index=False))
print("\n%d of %d cached headers carry a per-sample activity/area label"
      % (len(hit), len(df)))

cz = pd.read_csv(os.path.join(D, "p1_census_classified.tsv"), sep="\t", encoding="utf-8-sig")
known = set(cz[cz["class2"] == "lesion_stage"]["accession"])
print("\nmissed by the key-based census:", sorted(set(hit["accession"]) - known))
print("extra in the key-based census:", sorted(known - set(hit["accession"])))
