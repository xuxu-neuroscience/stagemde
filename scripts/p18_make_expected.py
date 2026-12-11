# -*- coding: utf-8 -*-
"""把 12 张设计表与已发布的 MDE 值打包进 wheel 的 package data（含 expected.tsv）。"""
import os, shutil
import pandas as pd

D = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "stagemde", "designs"))
os.makedirs(PKG, exist_ok=True)

for f in sorted(os.listdir(os.path.join(D, "designs"))):
    if f.endswith(".tsv"):
        shutil.copy2(os.path.join(D, "designs", f), os.path.join(PKG, f))

main = pd.read_csv(os.path.join(D, "p8_mde_table.tsv"), sep="\t")
foc = pd.read_csv(os.path.join(D, "p8_mde_table_focused.tsv"), sep="\t")

# Table 1 的资源名 -> 设计表文件名
MAP = {
    "macnair_wm": "Macnair 2025 (WM)",
    "gse281805_zone_4stage": "GSE281805",
    "gse149326_area_4stage": "GSE149326",
    "gse277430_cortex_3stage": "GSE277430",
    "gse279181_lesiontype_3stage": "GSE279181",
    "gse279180_activity_3stage": "GSE279180",
    "gse118257_ol_binary": "GSE118257",
    "gse231584_atac_binary": "GSE231584",
    "gse231586_lesiontype_3stage": "GSE231586",
    "gse277435_visium_binary": "GSE277435",
}

exp = main[["design", "n", "n_donor", "n_stage", "df_stage", "df_resid", "mode",
            "mde50", "mde80", "r2_threshold_sample", "peak_power"]].copy()
exp = exp.merge(foc[["design", "mde80"]].rename(columns={"mde80": "mde80_focused"}),
                on="design", how="left")
exp["resource"] = exp["design"].map(MAP).fillna("")
exp = exp[["design", "resource", "n", "n_donor", "n_stage", "df_stage", "df_resid",
           "mode", "mde50", "mde80", "mde80_focused", "r2_threshold_sample", "peak_power"]]
exp = exp.sort_values("mde80", na_position="last")
out = os.path.join(PKG, "expected.tsv")
exp.to_csv(out, sep="\t", index=False, encoding="utf-8-sig")
print(exp.to_string(index=False, float_format=lambda v: "%.4f" % v))
print("\nwrote", out, "| designs:", len(os.listdir(PKG)))
