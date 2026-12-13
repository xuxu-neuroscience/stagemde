# -*- coding: utf-8 -*-
"""26: the two composition predictions that test whether the MDE framework is calibrated.

Point 1 -- a large compositional shift should be detected: GSE277430 oligodendrocyte
fraction, demyelinated cortex (n=7) versus myelinated cortex (n=6).
Point 2 -- a small shift in a design with few groups should not be: Macnair OPC fraction,
active versus remyelinating lesions, at the donor level.

Both floors are fixed before the test is run; the table records whether the observed
difference cleared its own floor.  OPC here means the broad class "OPCs + COPs", the same
definition used by the composition analysis.
"""
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..")
D = os.path.join(BASE, "data")
sys.path.insert(0, BASE)
from stagemde.core import two_group_mde  # noqa: E402

META = os.path.join(os.environ.get("MS_ANALYSIS") or os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "MS", "analysis")),
    "wm_all_cells_meta.csv")
rows = []

# ---- point 1: GSE277430 cortex composition ----
per = pd.read_csv(os.path.join(D, "p7c_gse277430_per_sample.tsv"), sep="\t")
stage_col = "pathological stage" if "pathological stage" in per.columns else "stage"
val = per[stage_col].astype(str).str.strip().str.lower()
a = per.loc[val == "demyelinated cortex", "OLIGO"].to_numpy(float)
b = per.loc[val == "myelinated cortex", "OLIGO"].to_numpy(float)
sd1 = float(np.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1)) / (len(a) + len(b) - 2)))
m1 = two_group_mde(len(a), len(b), sd=sd1)
obs1 = float(b.mean() - a.mean())
rows.append(dict(point="GSE277430 OLIGO fraction", n1=len(a), n2=len(b), sd=round(sd1, 4),
                 mde80=round(m1["mde"], 4), observed=round(obs1, 4),
                 clears_floor=bool(obs1 > m1["mde"])))

# ---- point 2: Macnair OPC fraction at donor level ----
d = pd.read_csv(META, usecols=["individual_id_anon", "lesion_type", "type_broad"])
d["is_opc"] = d["type_broad"].isin(["OPCs + COPs"]).astype(int)
g = d.groupby(["individual_id_anon", "lesion_type"]).agg(n=("is_opc", "size"),
                                                         opc=("is_opc", "sum")).reset_index()
g["opc_frac"] = g["opc"] / g["n"]
al = g.loc[g["lesion_type"] == "AL", "opc_frac"].to_numpy(float)
rl = g.loc[g["lesion_type"] == "RL", "opc_frac"].to_numpy(float)
print("AL n=%d mean %.4f | RL n=%d mean %.4f" % (len(al), al.mean(), len(rl), rl.mean()))
sd2 = float(np.sqrt(((len(al) - 1) * al.var(ddof=1) + (len(rl) - 1) * rl.var(ddof=1)) / (len(al) + len(rl) - 2)))
m2 = two_group_mde(len(al), len(rl), sd=sd2)
obs2 = float(al.mean() - rl.mean())
rows.append(dict(point="Macnair OPC fraction AL vs RL", n1=len(al), n2=len(rl), sd=round(sd2, 4),
                 mde80=round(m2["mde"], 4), observed=round(obs2, 4),
                 clears_floor=bool(obs2 > m2["mde"])))

comp2 = json.load(open(os.path.join(D, "p2d_composition.json"), encoding="utf-8"))
comp7 = json.load(open(os.path.join(D, "p7c_gse277430_composition.json"), encoding="utf-8"))
oligo = [r for r in comp7["demyelinated cortex_vs_myelinated cortex"] if r["celltype"] == "OLIGO"][0]
rows[0]["p_observed"] = round(oligo["p_exact"], 5)
rows[1]["p_observed"] = round(comp2["permutation_p"], 3)

out = pd.DataFrame(rows)
print(out.to_string())
out.to_csv(os.path.join(D, "p26_mde_predictions.tsv"), sep="\t", index=False, encoding="utf-8-sig")
print("wrote", os.path.join(D, "p26_mde_predictions.tsv"))
