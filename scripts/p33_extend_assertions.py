# -*- coding: utf-8 -*-
"""p33: append this round's claims to the p9 assertion script.

Inserted before the output block so the existing 119 assertions keep their order.  Each new
assertion recomputes the value from a table and compares it with the number the manuscript
prints -- the point is to fail when prose and table drift apart, not to restate a constant.
"""
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "p9_skeleton_claims_check.py")
t = open(P, encoding="utf-8").read()

anchor = "# ---------- 输出 ----------"
if anchor not in t:
    raise SystemExit("anchor missing")

BLOCK = '''
# ---------- 本轮新增（AOI / 字段名 / OPC 加权 / Visium 标注 / 舍入规则）----------
aoi = pd.read_csv(os.path.join(D, "p26_gse281805_design.tsv"), sep="\\t")
les = aoi[["active", "brl", "mixed"]].sum(1)
add("AOI: MS donors with >=4 NAWM and >=4 lesion ROIs", int(((aoi["NAWM"] >= 4) & (les >= 4)).sum()),
    23, int(((aoi["NAWM"] >= 4) & (les >= 4)).sum()) == 23)
add("AOI: total ROIs", int(aoi[["NAWM", "active", "brl", "mixed"]].values.sum()), 232,
    int(aoi[["NAWM", "active", "brl", "mixed"]].values.sum()) == 232)
add("AOI: donors", int(aoi["donor"].nunique()), 26, int(aoi["donor"].nunique()) == 26)
add("AOI: control donors carry NAWM only", int((les == 0).sum()), 3, int((les == 0).sum()) == 3)

cls = pd.read_csv(os.path.join(D, "p1_census_classified.tsv"), sep="\\t")
add("census: lesion_stage rows", int((cls["class2"] == "lesion_stage").sum()), 7,
    int((cls["class2"] == "lesion_stage").sum()) == 7)
keys = set(cls.loc[cls["class2"] == "lesion_stage", "stage_key"].astype(str))
want_keys = {"lesion", "lesion type", "tissue pathology", "pathological stage",
             "tissue subtype", "area"}
add("census: the stage-bearing key names", sorted(keys), sorted(want_keys), keys == want_keys)
add("census: GSE281805 key is not name-matched", str(cls.loc[cls["accession"] == "GSE281805",
    "stage_key"].iloc[0]), "nan", str(cls.loc[cls["accession"] == "GSE281805",
    "stage_key"].iloc[0]) == "nan")
add("census: GSE279180 key is not name-matched", str(cls.loc[cls["accession"] == "GSE279180",
    "stage_key"].iloc[0]), "nan", str(cls.loc[cls["accession"] == "GSE279180",
    "stage_key"].iloc[0]) == "nan")
vs = pd.read_csv(os.path.join(D, "p13_census_value_scan.tsv"), sep="\\t")
vf = {r["accession"]: r["field"] for _, r in vs.iterrows() if isinstance(r["field"], str)}
add("value scan: GSE281805 recovered under location", vf.get("GSE281805"), "location",
    vf.get("GSE281805") == "location")
add("value scan: GSE279180 recovered under genotype", vf.get("GSE279180"), "genotype",
    vf.get("GSE279180") == "genotype")

opc = pd.read_csv(os.path.join(D, "p26_opc_weighting.tsv"), sep="\\t").set_index("lesion_type")
add("OPC cell-weighted AL", round(float(opc.loc["AL", "cell_weighted"]), 4), 0.0434,
    close(opc.loc["AL", "cell_weighted"], 0.0434, 5e-4))
add("OPC cell-weighted RL", round(float(opc.loc["RL", "cell_weighted"]), 4), 0.0314,
    close(opc.loc["RL", "cell_weighted"], 0.0314, 5e-4))
add("OPC donor-level AL", round(float(opc.loc["AL", "donor_level"]), 4), 0.0483,
    close(opc.loc["AL", "donor_level"], 0.0483, 5e-4))
add("OPC donor-level RL", round(float(opc.loc["RL", "donor_level"]), 4), 0.0302,
    close(opc.loc["RL", "donor_level"], 0.0302, 5e-4))
add("OPC donor-level decline (points)",
    round(100 * (opc.loc["AL", "donor_level"] - opc.loc["RL", "donor_level"]), 1), 1.8,
    close(100 * (opc.loc["AL", "donor_level"] - opc.loc["RL", "donor_level"]), 1.81, 0.02))

p2b2 = pd.read_csv(os.path.join(D, "p2b_ol_substates.tsv"), sep="\\t")
add("cluster coverage / OL nuclei", "%d / %d" % (int(p2b2["cells"].sum()),
    int(p2v.loc[p2v.label == "OL", "cells"].iloc[0])), "191161 / 191804",
    int(p2b2["cells"].sum()) == 191161 and int(p2v.loc[p2v.label == "OL", "cells"].iloc[0]) == 191804)

vis = pd.read_csv(os.path.join(D, "p5_gse277435_samples.tsv"), sep="\\t")
add("visium lesion:control", "%d:%d" % (int(vis["lesion"].sum()), int((1 - vis["lesion"]).sum())),
    "8:4", int(vis["lesion"].sum()) == 8 and int((1 - vis["lesion"]).sum()) == 4)
add("visium pure-WM samples", int(vis["is_wm"].sum()), 6, int(vis["is_wm"].sum()) == 6)
add("visium donors", int(vis["donor"].nunique()), 7, int(vis["donor"].nunique()) == 7)
v5 = pd.read_csv(os.path.join(D, "p5_gse277435.tsv"), sep="\\t").set_index("Unnamed: 0")
add("visium all: R2 / null p95 / p",
    "%.4f / %.4f / %.4f" % (v5.loc["all", "r2"], v5.loc["all", "null_p95"], v5.loc["all", "p"]),
    "0.2245 / 0.2478 / 0.0887",
    close(v5.loc["all", "r2"], 0.2245, 5e-4) and close(v5.loc["all", "null_p95"], 0.2478, 5e-4)
    and close(v5.loc["all", "p"], 0.0887, 5e-4))
add("visium WM-only: R2 / null p95 / p",
    "%.4f / %.4f / %.4f" % (v5.loc["WM_only", "r2"], v5.loc["WM_only", "null_p95"],
                             v5.loc["WM_only", "p"]),
    "0.1291 / 0.5074 / 0.6640",
    close(v5.loc["WM_only", "r2"], 0.1291, 5e-4)
    and close(v5.loc["WM_only", "null_p95"], 0.5074, 5e-4)
    and close(v5.loc["WM_only", "p"], 0.664, 5e-4))

pred = pd.read_csv(os.path.join(D, "p26_mde_predictions.tsv"), sep="\\t").set_index("point")
add("prediction 1: MDE80 / observed / p",
    "%.3f / %.3f / %.5f" % (pred.loc["GSE277430 OLIGO fraction", "mde80"],
                             pred.loc["GSE277430 OLIGO fraction", "observed"],
                             pred.loc["GSE277430 OLIGO fraction", "p_observed"]),
    "0.243 / 0.271 / 0.00058",
    close(pred.loc["GSE277430 OLIGO fraction", "mde80"], 0.243, 5e-4)
    and close(pred.loc["GSE277430 OLIGO fraction", "observed"], 0.2708, 5e-4)
    and close(pred.loc["GSE277430 OLIGO fraction", "p_observed"], 0.00058, 1e-5))
add("prediction 2: MDE80 / observed / p",
    "%.3f / %.3f / %.5f" % (pred.loc["Macnair OPC fraction AL vs RL", "mde80"],
                             pred.loc["Macnair OPC fraction AL vs RL", "observed"],
                             pred.loc["Macnair OPC fraction AL vs RL", "p_observed"]),
    "0.038 / 0.018 / 0.697",
    close(pred.loc["Macnair OPC fraction AL vs RL", "mde80"], 0.0379, 5e-4)
    and close(pred.loc["Macnair OPC fraction AL vs RL", "observed"], 0.0181, 5e-4)
    and close(pred.loc["Macnair OPC fraction AL vs RL", "p_observed"], 0.697, 1e-3))

import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fmt as _fmt
add("rounding: 0.2875 -> pct", _fmt.pct1(0.2875), "28.8", _fmt.pct1(0.2875) == "28.8")
add("rounding: 0.1625 -> pct", _fmt.pct1(0.1625), "16.3", _fmt.pct1(0.1625) == "16.3")
add("rounding: 0.05875 -> pct", _fmt.pct1(0.05875), "5.9", _fmt.pct1(0.05875) == "5.9")
_t1md = open(os.path.join(D, "table1_staged_resources.md"), encoding="utf-8").read()
add("Table 1 prints the rounded ties", "28.8" in _t1md and "16.3" in _t1md and "5.9" in _t1md,
    True, "28.8" in _t1md and "16.3" in _t1md and "5.9" in _t1md)
_dr = open(os.path.join(D, "..", "paper_results_r4_r6.md"), encoding="utf-8").read()
add("draft: no stale 'single-cell or spatial' claim",
    "single-cell or spatial resolution" not in _dr, True,
    "single-cell or spatial resolution" not in _dr)
add("draft: activity-axis donor median is scoped",
    "median of 5.5 donors among the four activity-axis resources" in _dr, True,
    "median of 5.5 donors among the four activity-axis resources" in _dr)
add("draft: stage-bearing keys named exactly",
    "`tissue subtype`, `area`" in _dr, True, "`tissue subtype`, `area`" in _dr)

'''

t = t.replace(anchor, BLOCK + anchor, 1)
open(P, "w", encoding="utf-8", newline="\n").write(t)
print("inserted %d lines" % BLOCK.count("\n"))
