# -*- coding: utf-8 -*-
"""迁移实验：同一套 harness 换标签，看哪些标签真的能跨供体迁移。

stage6            6 个病灶分期（论文的主轴）
stage4_lesion     仅病灶样本内的 4 个分期（AL/CAL/CIL/RL）——细轴是否可学
lesion_vs_ctrl    病灶 vs 对照（粗轴）
diagnosis         MS vs 对照
bank              脑库（批次）
"""
import os, json, time
import numpy as np
import pandas as pd

import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from stagemde.transfer import (conformal_cv, summarise, permutation_null,  # noqa: E402
                               leave_group_out, selective_curve, confusion, _chance)

D = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
LOG = os.path.join(D, "p19_transfer.log")


def say(*a):
    msg = " ".join(str(x) for x in a)
    print(msg, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")


open(LOG, "w", encoding="utf-8").close()
t0 = time.time()

des = pd.read_csv(os.path.join(D, "pb_design.tsv"), sep="\t")
mat = {}
for tag in ("ol", "all"):
    df = pd.read_csv(os.path.join(D, "pb_%s.tsv.gz" % tag), sep="\t")
    mat[tag] = (df["sample"].astype(str).to_numpy(), df.drop(columns=["sample"]).to_numpy(float))
    say("loaded %s: %s" % (tag, mat[tag][1].shape))

# 对齐：design 与矩阵同序（p17 用同一 samples 列表生成）
assert list(des["sample"].astype(str)) == list(mat["ol"][0]), "design/matrix order mismatch"

st = des["stage"].astype(str)
des["stage6"] = st
des["lesion_vs_ctrl"] = np.where(st.isin(["AL", "CAL", "CIL", "RL"]), "lesion", "control")
des["diagnosis_bin"] = np.where(des["diagnosis"].astype(str) == "CTR", "CTR", "MS")
des["bank"] = des["bank"].astype(str)

CASES = [
    ("stage6", "stage6", "ol"),
    ("stage4_lesion", "stage6", "ol"),
    ("lesion_vs_ctrl", "lesion_vs_ctrl", "ol"),
    ("diagnosis", "diagnosis_bin", "ol"),
    ("bank", "bank", "ol"),
    ("stage6_allcells", "stage6", "all"),
]
ONLY = {"stage4_lesion": ["AL", "CAL", "CIL", "RL"]}

N_PERM = int(os.environ.get("N_PERM", "60"))
ALPHA = float(os.environ.get("ALPHA", "0.10"))
NHVG = int(os.environ.get("NHVG", "1500"))

rows, curves, perms = [], [], {}
conf = None
for name, col, tag in CASES:
    idx = np.arange(len(des))
    if name in ONLY:
        m = des[col].astype(str).isin(ONLY[name]).to_numpy()
        idx = np.where(m)[0]
    y = des[col].astype(str).to_numpy()[idx]
    g = des["donor"].astype(str).to_numpy()[idx]
    X = mat[tag][1][idx]
    t = time.time()
    res = conformal_cv(X, y, g, alpha=ALPHA, n_hvg=NHVG)
    s = summarise(res, chance=_chance(y))
    null = permutation_null(X, y, g, n_perm=N_PERM, n_hvg=NHVG)
    s.update({"label": name, "n_features": int(X.shape[1]), "matrix": tag,
              "perm_p": float((1 + (null >= s["top1"]).sum()) / (1 + len(null))),
              "perm_mean": float(null.mean()), "perm_p95": float(np.quantile(null, 0.95)),
              "n_perm": N_PERM})
    rows.append(s)
    perms[name] = null.tolist()
    sc = selective_curve(res)
    sc["label"] = name
    curves.append(sc)
    if name == "stage6":
        conf = confusion(res)
    say("%-16s n=%-3d K=%d top1=%.3f chance=%.3f perm_p=%.3f cover=%.2f set=%.2f "
        "abstain=%.2f  (%.0fs)"
        % (name, s["n"], s["n_classes"], s["top1"], s["chance"], s["perm_p"],
           s["coverage"], s["mean_set_size"], s["abstain_rate"], time.time() - t))

# leave-one-bank-out：真正的跨队列迁移
lob = []
for name, col, only in [("stage6", "stage6", None), ("stage4_lesion", "stage6", ["AL", "CAL", "CIL", "RL"])]:
    idx = np.arange(len(des))
    if only:
        idx = np.where(des[col].astype(str).isin(only).to_numpy())[0]
    y = des[col].astype(str).to_numpy()[idx]
    banks = des["bank"].astype(str).to_numpy()[idx]
    X = mat["ol"][1][idx]
    for lv in pd.unique(banks):
        if (banks == lv).sum() < 4 or (banks != lv).sum() < 8:
            say("  skip bank %s (n=%d)" % (lv, int((banks == lv).sum())))
            continue
        try:
            r = leave_group_out(X, y, banks, lv, alpha=ALPHA, n_hvg=NHVG)
        except Exception as e:  # noqa: BLE001
            say("  fail bank %s: %s" % (lv, e))
            continue
        ss = summarise(r, chance=_chance(r["samples"]["y"]))
        ss.update({"label": name, "holdout": lv})
        lob.append(ss)
        say("LOBO %-14s %-14s n=%-3d top1=%.3f chance=%.3f abstain=%.2f"
            % (name, lv, ss["n"], ss["top1"], ss["chance"], ss["abstain_rate"]))

tab = pd.DataFrame(rows)
tab.to_csv(os.path.join(D, "p19_transfer.tsv"), sep="\t", index=False, encoding="utf-8-sig")
pd.concat(curves).to_csv(os.path.join(D, "p19_selective_curve.tsv"), sep="\t", index=False,
                         encoding="utf-8-sig")
if conf is not None:
    conf.to_csv(os.path.join(D, "p19_confusion_stage6.tsv"), sep="\t", encoding="utf-8-sig")
pd.DataFrame(lob).to_csv(os.path.join(D, "p19_lobo.tsv"), sep="\t", index=False, encoding="utf-8-sig")
with open(os.path.join(D, "p19_transfer.json"), "w", encoding="utf-8") as f:
    json.dump({"summary": rows, "lobo": lob, "perm_null": perms,
               "alpha": ALPHA, "n_hvg": NHVG, "n_perm": N_PERM}, f, ensure_ascii=False, indent=1)

say("")
say(tab[["label", "n", "n_classes", "top1", "chance", "perm_p", "coverage",
         "mean_set_size", "abstain_rate", "selective_n", "selective_accuracy"]]
    .to_string(index=False, float_format=lambda v: "%.3f" % v))
say("done %.0fs" % (time.time() - t0))
