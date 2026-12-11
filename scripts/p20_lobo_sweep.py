# -*- coding: utf-8 -*-
"""留一脑库迁移（校准按供体切分）+ alpha 扫描。"""
import os, json, time
import numpy as np
import pandas as pd

import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from stagemde.transfer import (conformal_cv, summarise, leave_group_out,  # noqa: E402
                               _chance)

D = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
LOG = os.path.join(D, "p20_lobo.log")


def say(*a):
    msg = " ".join(str(x) for x in a)
    print(msg, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")


open(LOG, "w", encoding="utf-8").close()
t0 = time.time()

des = pd.read_csv(os.path.join(D, "pb_design.tsv"), sep="\t")
df = pd.read_csv(os.path.join(D, "pb_ol.tsv.gz"), sep="\t")
assert list(des["sample"].astype(str)) == list(df["sample"].astype(str))
X = df.drop(columns=["sample"]).to_numpy(float)

des["stage6"] = des["stage"].astype(str)
des["diagnosis_bin"] = np.where(des["diagnosis"].astype(str) == "CTR", "CTR", "MS")
st = des["stage6"]
des["lesion_vs_ctrl"] = np.where(st.isin(["AL", "CAL", "CIL", "RL"]), "lesion", "control")

NHVG = int(os.environ.get("NHVG", "1500"))
ALPHA = 0.10

# ---- 留一脑库 ----
lob = []
for name, col, only in [("stage6", "stage6", None),
                        ("stage4_lesion", "stage6", ["AL", "CAL", "CIL", "RL"]),
                        ("diagnosis", "diagnosis_bin", None)]:
    idx = np.arange(len(des))
    if only:
        idx = np.where(des[col].astype(str).isin(only).to_numpy())[0]
    y = des[col].astype(str).to_numpy()[idx]
    bank = des["bank"].astype(str).to_numpy()[idx]
    donor = des["donor"].astype(str).to_numpy()[idx]
    for lv in pd.unique(bank):
        n = int((bank == lv).sum())
        if n < 4 or (bank != lv).sum() < 12:
            say("  skip %s %s (n=%d)" % (name, lv, n))
            continue
        try:
            r = leave_group_out(X[idx], y, bank, lv, alpha=ALPHA, n_hvg=NHVG,
                                calib_groups=donor)
        except Exception as e:  # noqa: BLE001
            say("  fail %s %s: %s" % (name, lv, e))
            continue
        ss = summarise(r, chance=_chance(r["samples"]["y"]))
        ss.update({"label": name, "holdout": lv})
        lob.append(ss)
        say("LOBO %-14s %-14s n=%-3d top1=%.3f chance=%.3f abstain=%.2f set=%.2f"
            % (name, lv, ss["n"], ss["top1"], ss["chance"], ss["abstain_rate"],
               ss["mean_set_size"]))

pd.DataFrame(lob).to_csv(os.path.join(D, "p20_lobo.tsv"), sep="\t", index=False,
                         encoding="utf-8-sig")

# ---- alpha 扫描：覆盖率与集合大小 ----
sweep = []
for name, col, only in [("stage6", "stage6", None),
                        ("stage4_lesion", "stage6", ["AL", "CAL", "CIL", "RL"]),
                        ("diagnosis", "diagnosis_bin", None),
                        ("bank", "bank", None)]:
    idx = np.arange(len(des))
    if only:
        idx = np.where(des[col].astype(str).isin(only).to_numpy())[0]
    y = des[col].astype(str).to_numpy()[idx]
    g = des["donor"].astype(str).to_numpy()[idx]
    for alpha in (0.5, 0.3, 0.2, 0.1, 0.05):
        res = conformal_cv(X[idx], y, g, alpha=alpha, n_hvg=NHVG)
        s = summarise(res, chance=_chance(y))
        s.update({"label": name, "alpha": alpha, "target": 1 - alpha})
        sweep.append(s)
        say("alpha %.2f  %-14s cover=%.3f (target %.2f) set=%.2f abstain=%.2f"
            % (alpha, name, s["coverage"], 1 - alpha, s["mean_set_size"], s["abstain_rate"]))

pd.DataFrame(sweep).to_csv(os.path.join(D, "p20_alpha_sweep.tsv"), sep="\t", index=False,
                           encoding="utf-8-sig")
with open(os.path.join(D, "p20_lobo_sweep.json"), "w", encoding="utf-8") as f:
    json.dump({"lobo": lob, "sweep": sweep, "n_hvg": NHVG}, f, ensure_ascii=False, indent=1)
say("done %.0fs" % (time.time() - t0))
