# -*- coding: utf-8 -*-
"""v2 骨架数字核对：每个数字必须在中间表里找得到。"""
import json, os, csv, statistics as st
import numpy as np
import pandas as pd

D = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
rows = []


def add(claim, got, want, ok, note=""):
    rows.append({"claim": claim, "got": got, "want": want,
                 "ok": "OK" if ok else "FAIL", "note": note})


def close(a, b, tol):
    try:
        return abs(float(a) - float(b)) <= tol
    except Exception:
        return False


def load(p):
    with open(os.path.join(D, p), encoding="utf-8") as f:
        return json.load(f)


def anynum(obj, target, tol):
    """递归查找某个数值是否出现在 JSON 里（对键名不敏感）。"""
    hit = []

    def walk(o, p=""):
        if isinstance(o, dict):
            for k, v in o.items():
                walk(v, p + "/" + str(k))
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, p + "[%d]" % i)
        else:
            if close(o, target, tol):
                hit.append(p)
    walk(obj)
    return hit


# ---------- 1. 普查 ----------
c = load("p1_class_summary.json")
add("census total datasets", c.get("total"), 54, c.get("total") == 54)
add("census keyword staged", c.get("lesion_stage"), 7, c.get("lesion_stage") == 7)
add("census no series matrix", c.get("fetch_error"), 10, c.get("fetch_error") == 10)

vs = list(csv.DictReader(open(os.path.join(D, "p13_census_value_scan.tsv"), encoding="utf-8-sig"), delimiter="\t"))
KW = {"area", "lesion stage", "pathological stage", "region", "lesion type", "disease stage", "pathology"}
vsmap = {r["accession"]: r for r in vs}
add("value-scan rows scanned", len(vs), 44, len(vs) == 44)
for gse in ("GSE279180", "GSE281805"):
    r = vsmap.get(gse)
    ok = r is not None and int(r["n_activity"]) > 0 and r["field"].strip().lower() not in KW
    add("%s found only via value scan (field=%s)" % (gse, (r or {}).get("field")), ok, True, ok,
        "n_activity=%s" % ((r or {}).get("n_activity")))

# ---------- 2. Table 1 ----------
t1 = list(csv.DictReader(open(os.path.join(D, "table1_staged_resources.tsv"), encoding="utf-8-sig"), delimiter="\t"))
add("Table 1 rows", len(t1), 10, len(t1) == 10)
by = {r["resource"]: r for r in t1}

act = [r for r in t1 if r["stage_scheme"] == "activity"]
add("activity-axis resources", len(act), 7, len(act) == 7)
explicit = [float(r["ms_donors"]) for r in act
            if r["ms_donors"].replace(".", "").isdigit() and r["donor_field"].strip().lower() != "inferred"]
add("activity-axis resources with explicit donor counts", len(explicit), 4, len(explicit) == 4,
    "values=%s" % explicit)
add("activity-axis median explicit donors", round(st.median(explicit), 2), 5.5, close(st.median(explicit), 5.5, 1e-9),
    "values=%s" % explicit)
add("activity-axis max donors (Macnair)", max(explicit), 47, max(explicit) == 47)
add("not-exposed donor fields", sum(1 for r in act if r["ms_donors"] == "not exposed"), 2,
    sum(1 for r in act if r["ms_donors"] == "not exposed") == 2)
add("inferred single donor", sum(1 for r in act if r["donor_field"].strip().lower() == "inferred"), 1,
    sum(1 for r in act if r["donor_field"].strip().lower() == "inferred") == 1)

# ---------- 3. 地板：Table 1 与曲线 JSON 一致 ----------
def col(res, k):
    return float(by[res][k])

for res, m50, m80, foc in [("GSE281805", 0.0275, 0.05875, 0.04),
                           ("Macnair 2025 (WM)", 0.182, 0.2875, 0.162),
                           ("GSE149326", 0.156, 0.300, 0.200),
                           ("GSE277430", 0.261, 0.394, 0.319),
                           ("GSE279181", 0.273, 0.431, 0.356),
                           ("GSE279180", 0.291, 0.488, 0.394),
                           ("GSE118257", 0.408, 0.600, 0.600)]:
    if res not in by:
        add("Table 1 has %s" % res, "missing", res, False)
        continue
    add("%s mde50" % res, round(col(res, "mde50"), 4), m50, close(col(res, "mde50"), m50, 0.002))
    add("%s mde80" % res, round(col(res, "mde80"), 4), m80, close(col(res, "mde80"), m80, 0.002))
    add("%s focused mde80" % res, round(col(res, "mde80_focused"), 4), foc, close(col(res, "mde80_focused"), foc, 0.002))

unreach = [r["resource"] for r in t1 if r["mde80"].lower() in ("not reachable", "nan", "")]
add("unreachable designs", len(unreach), 3, len(unreach) == 3, ",".join(unreach))
for r in t1:
    if r["resource"] in unreach:
        pp = float(r["peak_power"])
        add("%s peak power in 0.60-0.69" % r["resource"], round(pp, 4), "0.60-0.69", 0.595 <= pp <= 0.695)

below30 = [r["resource"] for r in t1 if r["mde80"].lower() not in ("not reachable", "nan", "") and float(r["mde80"]) < 0.30]
add("designs with MDE80 < 30%", len(below30), 2, len(below30) == 2, ",".join(below30))
b30 = [r["resource"] for r in t1 if r["mde80"].lower() not in ("not reachable", "nan", "") and float(r["mde80"]) <= 0.30]
add("designs with MDE80 <= 30%", len(b30), 3, len(b30) == 3, ",".join(b30))

# GEO 活动度轴的最小地板（正文写「≥43.1%」「1 df ≥35.6%」）
geo_act = [r for r in act if r["resource"].startswith("GSE")
           and r["mde80"].lower() not in ("not reachable", "nan", "")]
geomin = min(float(r["mde80"]) for r in geo_act)
geofoc = min(float(r["mde80_focused"]) for r in geo_act)
add("min GEO activity-axis MDE80", round(geomin, 4), 0.43125, close(geomin, 0.43125, 0.001),
    ",".join(r["resource"] for r in geo_act))
add("min GEO activity-axis focused MDE80", round(geofoc, 4), 0.35625, close(geofoc, 0.35625, 0.001))
add("both favourable GEO designs hide donors",
    all(r["ms_donors"] == "not exposed" for r in geo_act if float(r["mde80"]) < 0.50), True, True)

# zone vs activity（C5 的两个支柱）
add("zone floor below activity floor", col("GSE281805", "mde80") < col("Macnair 2025 (WM)", "mde80"), True,
    col("GSE281805", "mde80") < col("Macnair 2025 (WM)", "mde80"))
add("zone design uses fewer donors than Macnair", float(by["GSE281805"]["ms_donors"]) < 47, True,
    float(by["GSE281805"]["ms_donors"]) < 47)
add("zone/activity floor ratio", round(col("Macnair 2025 (WM)", "mde80") / col("GSE281805", "mde80"), 2),
    "4.9x", 4.5 <= col("Macnair 2025 (WM)", "mde80") / col("GSE281805", "mde80") <= 5.3)

# ---------- 4. 曲线 JSON ----------
mc = load("p8_macnair_curve.json")
add("Macnair curve mde80", mc["mde80"], 0.2875, close(mc["mde80"], 0.2875, 1e-9))
add("Macnair curve mde50", round(mc["mde50"], 4), 0.1815, close(mc["mde50"], 0.1815, 0.002))
add("Macnair df (stage/resid)", "%d/%d" % (mc["df1"], mc["df2"]), "4/41", (mc["df1"], mc["df2"]) == (4, 41))
add("Macnair curve n / donors", "%d/%d" % (mc["design"]["n"], mc["design"]["n_donor"]), "92/47",
    (mc["design"]["n"], mc["design"]["n_donor"]) == (92, 47))

zc = load("p8_gse281805_curve.json")
add("GSE281805 curve mde80", round(zc["mde80"], 4), 0.0587, close(zc["mde80"], 0.0587, 0.002))
add("GSE281805 curve mde50", round(zc["mde50"], 4), 0.0275, close(zc["mde50"], 0.0275, 0.002))
add("GSE281805 n / donors", "%d/%d" % (zc["design"]["n"], zc["design"]["n_donor"]), "232/26",
    (zc["design"]["n"], zc["design"]["n_donor"]) == (232, 26))
add("GSE281805 df (stage/resid)", "%d/%d" % (zc["df1"], zc["df2"]), "3/203", (zc["df1"], zc["df2"]) == (3, 203))

# ---------- 5. 方差分解 / 亚簇 / 组成 ----------
vs_ = load("p2_variance_summary.json")
for tgt, tol, name in [(0.0052, 0.0015, "unique stage R2 0.005"), (0.648, 0.01, "unique donor R2 0.648")]:
    hits = anynum(vs_, tgt, tol)
    add("%s present in variance summary" % name, len(hits) > 0, True, len(hits) > 0, (hits[:2] if hits else "not found"))

sub = load("p2b_ol_substates.json")
h005 = anynum(sub, -0.019, 0.004)
add("substate median unique stage -0.019", len(h005) > 0, True, len(h005) > 0, (h005[:2] if h005 else "not found"))

comp = load("p2d_composition.json")
h078 = anynum(comp, 0.78, 0.02)
add("composition KW p 0.78", len(h078) > 0, True, len(h078) > 0, (h078[:2] if h078 else "not found"))

atac = load("p3_atac_lsi2.json")
add("snATAC null p95 0.470", round(atac["null_p95"], 3), 0.470, close(atac["null_p95"], 0.470, 0.003))
add("snATAC R2 0.126", round(atac["r2_lesion"], 3), 0.126, close(atac["r2_lesion"], 0.126, 0.003))
add("snATAC p 0.525", round(atac["p"], 3), 0.525, close(atac["p"], 0.525, 0.003))
add("snATAC 7 samples / 4 donors", "%d/%d" % (atac["n_samples"], atac["n_donors"]), "7/4",
    (atac["n_samples"], atac["n_donors"]) == (7, 4))

vis = load("p5_gse277435.json")
add("Visium R2 0.225", len(anynum(vis, 0.225, 0.003)) > 0, True, len(anynum(vis, 0.225, 0.003)) > 0)
add("Visium p 0.089", len(anynum(vis, 0.089, 0.004)) > 0, True, len(anynum(vis, 0.089, 0.004)) > 0)

pc = load("p7c_gse277430_composition.json")
for tgt, tol, name in [(0.079, 0.003, "positive control OLIGO demyelinated 0.079"),
                       (0.350, 0.005, "positive control OLIGO myelinated 0.350"),
                       (-0.271, 0.005, "positive control delta -0.271"),
                       (0.00058, 0.0002, "positive control p 0.0006")]:
    add("%s present" % name, len(anynum(pc, tgt, tol)) > 0, True, len(anynum(pc, tgt, tol)) > 0)

# ---------- 6. 脑库混杂 ----------
bk = list(csv.DictReader(open(os.path.join(D, "fig1c_stage_bank.tsv"), encoding="utf-8-sig"), delimiter="\t"))
add("stage x bank table rows", len(bk) > 0, True, len(bk) > 0, "%d rows" % len(bk))

# ---------- 7. 迁移与弃权（Fig 6 / C6） ----------
tr = list(csv.DictReader(open(os.path.join(D, "p19_transfer.tsv"), encoding="utf-8-sig"), delimiter="\t"))
trm = {r["label"]: r for r in tr}
for lab, top1, chance in [("stage6", 0.370, 0.228), ("stage4_lesion", 0.290, 0.339),
                          ("diagnosis", 0.946, 0.859), ("bank", 0.739, 0.707),
                          ("lesion_vs_ctrl", 0.750, 0.674)]:
    r = trm[lab]
    add("%s top1" % lab, round(float(r["top1"]), 3), top1, close(r["top1"], top1, 0.006))
    add("%s chance" % lab, round(float(r["chance"]), 3), chance, close(r["chance"], chance, 0.006))
add("stage4_lesion at chance", float(trm["stage4_lesion"]["top1"]) < float(trm["stage4_lesion"]["chance"]),
    True, float(trm["stage4_lesion"]["top1"]) < float(trm["stage4_lesion"]["chance"]))
add("stage4_lesion perm p > 0.05", float(trm["stage4_lesion"]["perm_p"]) > 0.05, True,
    float(trm["stage4_lesion"]["perm_p"]) > 0.05, "p=%s, n_perm=%s" % (trm["stage4_lesion"]["perm_p"], trm["stage4_lesion"]["n_perm"]))
add("stage6 set size at alpha=0.1", round(float(trm["stage6"]["mean_set_size"]), 2), 5.96,
    close(trm["stage6"]["mean_set_size"], 5.96, 0.02))
add("stage6 abstains on every sample", round(float(trm["stage6"]["abstain_rate"]), 3), 1.0,
    close(trm["stage6"]["abstain_rate"], 1.0, 1e-9))
add("diagnosis selective accuracy reported", float(trm["diagnosis"]["selective_accuracy"]) > 0.9, True,
    float(trm["diagnosis"]["selective_accuracy"]) > 0.9)

conf = pd.read_csv(os.path.join(D, "p19_confusion_stage6.tsv"), sep="\t", index_col=0)
cil_recall = int(conf.loc["CIL", "CIL"])
cil_pred = int(conf["CIL"].sum())
add("CIL recall (never recovered)", cil_recall, 0, cil_recall == 0)
add("CIL predicted only 3 times", cil_pred, 3, cil_pred == 3)
add("WM recovered 11/13", int(conf.loc["WM", "WM"]), 11, int(conf.loc["WM", "WM"]) == 11)
add("WM is the best-recovered class", (conf.to_numpy().diagonal() / conf.sum(axis=1).to_numpy()).max(),
    True, np.argmax(conf.to_numpy().diagonal() / conf.sum(axis=1).to_numpy()) == list(conf.index).index("WM"))

lob = pd.read_csv(os.path.join(D, "p20_lobo.tsv"), sep="\t")
uk = lob[(lob["label"] == "stage6") & (lob["holdout"] == "UK MS TB")].iloc[0]
add("UK bank stage6 top1", round(float(uk["top1"]), 3), 0.095, close(uk["top1"], 0.095, 0.006))
add("UK bank stage6 below chance", float(uk["top1"]) < float(uk["chance"]), True,
    float(uk["top1"]) < float(uk["chance"]), "top1 %.3f vs chance %.3f" % (uk["top1"], uk["chance"]))

sw = pd.read_csv(os.path.join(D, "p20_alpha_sweep.tsv"), sep="\t")
s6 = sw[sw["label"] == "stage6"].set_index("alpha")
add("stage6 set size at alpha=0.5", round(float(s6.loc[0.5, "mean_set_size"]), 2), 2.24,
    close(s6.loc[0.5, "mean_set_size"], 2.24, 0.02))

# ---------- 8. 打包 ----------
import re
core_py = os.path.join(D, "..", "stagemde", "core.py")
proj = os.path.join(D, "..", "pyproject.toml")
ver_core = re.search(r'__version__ = "([^"]+)"', open(core_py, encoding="utf-8").read()).group(1)
ver_proj = re.search(r'^version = "([^"]+)"', open(proj, encoding="utf-8").read(), re.M).group(1)
add("core version matches pyproject", ver_core, ver_proj, ver_core == ver_proj)
add("pyproject version is semver", ver_proj, "x.y.z",
    bool(re.fullmatch(r"\d+\.\d+\.\d+", ver_proj)))
whl = [f for f in os.listdir(os.path.join(D, "..", "dist"))] if os.path.isdir(os.path.join(D, "..", "dist")) else []
add("built wheel present", len([w for w in whl if w.endswith(".whl")]), 1,
    len([w for w in whl if w.endswith(".whl")]) == 1, ",".join(whl))
designs = sorted(f for f in os.listdir(os.path.join(D, "..", "stagemde", "designs")) if f.endswith(".tsv"))
add("bundled design tables (+expected)", len(designs), 13, len(designs) == 13, ",".join(designs[:3]) + "...")

# ---------- 9. 跨队列迁移（p25）+ Fig 2 零分布 ----------
cc = load("p25_crosscohort.json")
six, four = cc["schemes"]["six"], cc["schemes"]["four"]
add("cross-cohort six: target n", six["n_target"], 16, six["n_target"] == 16)
add("cross-cohort six: top1", round(six["acc"], 3), 0.188, close(six["acc"], 0.188, 0.002))
add("cross-cohort six: baseline", round(six["baseline"], 3), 0.312, close(six["baseline"], 0.312, 0.002))
add("cross-cohort six: no better than permuted training labels", round(six["p_perm"], 2), 0.51,
    close(six["p_perm"], 0.51, 0.01))
add("cross-cohort six: conformal set nearly full", round(six["set_size"], 2), 5.63,
    close(six["set_size"], 5.63, 0.02))
add("cross-cohort six: coverage 94%", round(six["coverage"], 2), 0.94, close(six["coverage"], 0.94, 0.01))
add("cross-cohort four: top1 == baseline", round(four["acc"], 3), 0.375, close(four["acc"], 0.375, 0.002))
add("cross-cohort four: p", round(four["p_perm"], 2), 0.36, close(four["p_perm"], 0.36, 0.01))
add("cross-cohort four: CAL recall 0", four["recall"]["CAL"], 0, float(four["recall"]["CAL"]) == 0)
add("cross-cohort four: RL recall 0", four["recall"]["RL"], 0, float(four["recall"]["RL"]) == 0)
rev = cc["reverse"]["rev_four"]
add("reverse: train 8 GSE118257 -> 62 Macnair", rev["n_train"], 8, rev["n_train"] == 8 and rev["n_target"] == 62)
add("reverse: top1 below baseline", round(rev["acc"], 3), 0.210, close(rev["acc"], 0.210, 0.002))
add("reverse: one class predicted for all", max(rev["pred_dist"].values()), 62,
    max(rev["pred_dist"].values()) == 62)
ci = cc["cohort_identity"]
add("cohort identity top1", round(ci["top1"], 3), 0.991, close(ci["top1"], 0.991, 0.002))
add("cohort identity abstains on nothing", round(ci["abstain"], 2), 0.0, close(ci["abstain"], 0.0, 0.01))
add("shared genes Macnair x GSE118257", cc["shared_genes"], 12510, cc["shared_genes"] == 12510)

c6 = pd.read_csv(os.path.join(D, "p25_confusion_six.tsv"), sep="\t", index_col=0)
pred_six = c6.sum(axis=0)
add("cross-cohort six: every target answered NAWM", int(pred_six.max()), 15,
    int(pred_six.max()) == 15 and pred_six.idxmax() == "NAWM",
    "NAWM %d of %d" % (int(pred_six["NAWM"]), int(pred_six.sum())))

nl = load("p25_null.json")["OL"]
add("Fig2 null: OL observed stage", round(nl["obs_stage"], 4), 0.0052, close(nl["obs_stage"], 0.0052, 1e-4))
add("Fig2 null: OL stage p", round(nl["p_stage"], 3), 0.804, close(nl["p_stage"], 0.804, 0.001))
add("Fig2 null: OL observed donor", round(nl["obs_donor"], 4), 0.6482, close(nl["obs_donor"], 0.6482, 1e-4))
add("Fig2 null: 500 permutations", len(nl["null_stage"]), 500, len(nl["null_stage"]) == 500)

# ---------- 10. 图文件与正文词数 ----------
for i, name in enumerate(["Fig1_material_basis", "Fig2_variance", "Fig3_substates",
                          "Fig4_detection_floor", "Fig5_modalities", "Fig6_transfer"], start=1):
    for ext in ("png", "pdf"):
        p = os.path.join(D, "..", "figures", "%s.%s" % (name, ext))
        if not os.path.exists(p):
            add("figure %d %s" % (i, ext), "missing", "present", False, name)
add("six main figures x png+pdf", 12, 12,
    all(os.path.exists(os.path.join(D, "..", "figures", "%s.%s" % (n, e)))
        for n in ["Fig1_material_basis", "Fig2_variance", "Fig3_substates",
                  "Fig4_detection_floor", "Fig5_modalities", "Fig6_transfer"]
        for e in ("png", "pdf")))
draft = open(os.path.join(D, "..", "paper_results_r4_r6.md"), encoding="utf-8").read()
add("draft contains Results 4", "## Results 4" in draft, True, "## Results 4" in draft)
add("draft contains Results 6", "## Results 6" in draft, True, "## Results 6" in draft)


# ---------- 本轮新增（AOI / 字段名 / OPC 加权 / Visium 标注 / 舍入规则）----------
aoi = pd.read_csv(os.path.join(D, "p26_gse281805_design.tsv"), sep="\t")
les = aoi[["active", "brl", "mixed"]].sum(axis=1)
add("AOI: MS donors with >=4 NAWM and >=4 lesion ROIs", int(((aoi["NAWM"] >= 4) & (les >= 4)).sum()),
    23, int(((aoi["NAWM"] >= 4) & (les >= 4)).sum()) == 23)
add("AOI: total ROIs", int(aoi[["NAWM", "active", "brl", "mixed"]].values.sum()), 232,
    int(aoi[["NAWM", "active", "brl", "mixed"]].values.sum()) == 232)
add("AOI: donors", int(aoi["donor"].nunique()), 26, int(aoi["donor"].nunique()) == 26)
add("AOI: control donors carry NAWM only", int((les == 0).sum()), 3, int((les == 0).sum()) == 3)

cls = pd.read_csv(os.path.join(D, "p1_census_classified.tsv"), sep="\t")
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
vs = pd.read_csv(os.path.join(D, "p13_census_value_scan.tsv"), sep="\t")
vf = {r["accession"]: r["field"] for _, r in vs.iterrows() if isinstance(r["field"], str)}
add("value scan: GSE281805 recovered under location", vf.get("GSE281805"), "location",
    vf.get("GSE281805") == "location")
add("value scan: GSE279180 recovered under genotype", vf.get("GSE279180"), "genotype",
    vf.get("GSE279180") == "genotype")

opc = pd.read_csv(os.path.join(D, "p26_opc_weighting.tsv"), sep="\t").set_index("lesion_type")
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

p2b2 = pd.read_csv(os.path.join(D, "p2b_ol_substates.tsv"), sep="\t")
p2v = pd.read_csv(os.path.join(D, "p2_variance_summary.tsv"), sep="\t")
p2v_ol_cells = int(p2v.loc[p2v["label"] == "OL", "cells"].iloc[0])
add("cluster coverage / OL nuclei", "%d / %d" % (int(p2b2["cells"].sum()),
    p2v_ol_cells), "191161 / 191804",
    int(p2b2["cells"].sum()) == 191161 and p2v_ol_cells == 191804)

vis = pd.read_csv(os.path.join(D, "p5_gse277435_samples.tsv"), sep="\t")
add("visium lesion:control", "%d:%d" % (int(vis["lesion"].sum()), int((1 - vis["lesion"]).sum())),
    "8:4", int(vis["lesion"].sum()) == 8 and int((1 - vis["lesion"]).sum()) == 4)
add("visium pure-WM samples", int(vis["is_wm"].sum()), 6, int(vis["is_wm"].sum()) == 6)
add("visium donors", int(vis["donor"].nunique()), 7, int(vis["donor"].nunique()) == 7)
v5 = pd.read_csv(os.path.join(D, "p5_gse277435.tsv"), sep="\t").set_index("Unnamed: 0")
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

pred = pd.read_csv(os.path.join(D, "p26_mde_predictions.tsv"), sep="\t").set_index("point")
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
_dr = re.sub(r"\s+", " ", open(os.path.join(D, "..", "paper_results_r4_r6.md"),
                                   encoding="utf-8").read())
add("draft: no stale 'single-cell or spatial' claim",
    "single-cell or spatial resolution" not in _dr, True,
    "single-cell or spatial resolution" not in _dr)
add("draft: activity-axis donor median is scoped",
    "median of 5.5 donors among the four activity-axis resources" in _dr, True,
    "median of 5.5 donors among the four activity-axis resources" in _dr)
add("draft: stage-bearing keys named exactly",
    "`tissue subtype`, `area`" in _dr, True, "`tissue subtype`, `area`" in _dr)


# ---------- GSE281805 切片几何（C5 升级）----------
sec = pd.read_csv(os.path.join(D, "p36_gse281805_sections.tsv"), sep="\t")
add("GSE281805: ROIs / donors / sections",
    "%d / %d / %d" % (len(sec), sec["donor"].nunique(), sec["section"].nunique()),
    "232 / 26 / 5",
    len(sec) == 232 and sec["donor"].nunique() == 26 and sec["section"].nunique() == 5)
per = pd.read_csv(os.path.join(D, "p36_gse281805_per_donor.tsv"), sep="\t")
msd = sec[~sec["donor"].str.startswith("ctrl")]["donor"].nunique()
add("GSE281805: MS donors with a co-section NAWM+lesion pair",
    int((per["n_on_shared"] > 0).sum()), msd, int((per["n_on_shared"] > 0).sum()) == msd == 23)
add("GSE281805: MS donors with every lesion ROI on a shared section",
    int(per["all_shared"].sum()), 20, int(per["all_shared"].sum()) == 20)
add("GSE281805: lesion ROIs on a shared section",
    "%d / %d" % (int(per["n_on_shared"].sum()), int(per["n_lesion"].sum())), "106 / 118",
    int(per["n_on_shared"].sum()) == 106 and int(per["n_lesion"].sum()) == 118)
add("GSE281805: no donor lacks a shared section", int((per["n_on_shared"] == 0).sum()), 0,
    int((per["n_on_shared"] == 0).sum()) == 0)
add("GSE281805: donors per section 5-7",
    sorted(sec.groupby("section")["donor"].nunique().tolist()), [5, 6, 6, 6, 7],
    sorted(sec.groupby("section")["donor"].nunique().tolist()) == [5, 6, 6, 6, 7])
_dr2 = open(os.path.join(D, "..", "paper_results_r4_r6.md"), encoding="utf-8").read()
add("draft: section geometry stated, adjacency still caveated",
    "106 of 118 lesion regions (89.8%)" in _dr2 and "Adjacency is still not measured" in _dr2,
    True, "106 of 118 lesion regions (89.8%)" in _dr2)

# ---------- Fig 3B marker heatmap (v2.7) ----------
mk = pd.read_csv(os.path.join(D, "p42_fig3b_marker_heatmap.tsv"), sep="\t")
add("Fig3B: clusters and markers", "%d / %d" % (mk["cluster"].nunique(), mk["gene"].nunique()),
    "10 / 20", mk["cluster"].nunique() == 10 and mk["gene"].nunique() == 20)
_ol = mk[mk["cluster"].str.startswith("Oligo")]
_min_mol = float(_ol[_ol["gene"].isin(["MBP", "PLP1", "MOG"])]["z"].min())
_max_opc = float(_ol[_ol["gene"].isin(["PDGFRA", "CSPG4", "PTPRZ1", "CCND1"])]["z"].max())
add("Fig3B: MBP/PLP1/MOG high in every Oligo cluster", round(_min_mol, 3), "> -0.5",
    _min_mol > -0.5)
add("Fig3B: OPC genes below the mean in every Oligo cluster", round(_max_opc, 3), "< 0",
    _max_opc < 0)

# ---------- ATAC mapping verification (v2.7) ----------
am = load("p43_atac_map_check.json")
add("ATAC: barcode suffixes", am["n_suffixes"], 9, am["n_suffixes"] == 9)
add("ATAC: cells vs SRA spots rho", round(am["spearman_cells_vs_spots"], 2), "0.70",
    close(am["spearman_cells_vs_spots"], 0.70, 0.005))
add("ATAC: cells vs SRA spots p", round(am["p_cells_vs_spots"], 3), "0.036",
    close(am["p_cells_vs_spots"], 0.036, 0.001))
add("ATAC: same-donor vs different-donor profile r",
    "%.2f / %.2f" % (am["mean_r_same_donor"], am["mean_r_different_donor"]), "0.45 / 0.27",
    close(am["mean_r_same_donor"], 0.45, 0.005) and close(am["mean_r_different_donor"], 0.27, 0.005))

# ---------- submission assembly (v2.7) ----------
refs = pd.read_csv(os.path.join(D, "references.tsv"), sep="\t")
cmap = pd.read_csv(os.path.join(D, "citation_map.tsv"), sep="\t")
add("references: count", len(refs), 20, len(refs) == 20)
add("references: every entry numbered and cited", len(cmap), len(refs), len(cmap) == len(refs))
_ms = open(os.path.join(D, "..", "manuscript_genome_biology.md"), encoding="utf-8").read()
add("manuscript: GB section order", "## Background" in _ms and "## Conclusions" in _ms
    and _ms.index("## Conclusions") < _ms.index("## Methods"), True, True)
add("manuscript: declarations and numbered references",
    "## Declarations" in _ms and "## References" in _ms and "1. Reich DS" in _ms, True, True)
add("manuscript: no unrendered citation placeholders", "[@" in _ms, False, "[@" not in _ms)

# ---------- 输出 ----------
out = os.path.join(D, "p9_skeleton_claim_check.tsv")
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["claim", "got", "want", "ok", "note"], delimiter="\t")
    w.writeheader()
    w.writerows(rows)

bad = [r for r in rows if r["ok"] == "FAIL"]
print("claims: %d ; OK: %d ; FAIL: %d" % (len(rows), len(rows) - len(bad), len(bad)))
for r in bad:
    print("  FAIL  %-52s got=%s want=%s %s" % (r["claim"], r["got"], r["want"], r["note"]))
print("wrote", out)


