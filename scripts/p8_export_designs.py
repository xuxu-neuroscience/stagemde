# -*- coding: utf-8 -*-
"""8: export every design as a plain (stage, donor) table so `stagemde.py` can be run
on it by anyone -- the labels are the whole input, no expression matrix required.
"""
import os

import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(BASE, "data", "designs")
os.makedirs(OUT, exist_ok=True)

# ---- 1. GSE118257 (Jäkel 2019) OL cells, five stages and binary -------------
S118 = ["A", "A", "A", "CA", "CA", "CI", "CI", "NAWM", "NAWM", "NAWM", "RM"]
D118 = ["MS121", "MS121", "MS122", "MS121", "MS176", "MS122", "MS176",
        "MS121", "MS122", "MS176", "MS176"]
B118 = ["lesion"] * 7 + ["NAWM"] * 3 + ["lesion"]

# ---- 2. GSE231584 snATAC (peer-sample barcodes -1..-9), lesion vs NAWM ----
S_ATAC = ["NAWM", "lesion", "NAWM", "lesion", "NAWM", "lesion", "lesion"]
D_ATAC = ["MS1", "MS3", "MS3", "MS6", "MS6", "MS6", "MS7"]

# ---- 3. GSE277435 Visium, lesion vs NAWM (11 vs 1) -------------------------
S_VIS = ["lesion", "lesion", "lesion", "NAWM", "lesion", "lesion",
         "NAWM", "lesion", "lesion", "lesion", "NAWM", "NAWM"]
D_VIS = ["2015-082", "2015-082", "2007-069", "2007-069", "2017-001", "2006-041",
         "2018-056", "2004-055", "2004-055", "2004-055", "2004-055", "2011-110"]


def write(name, stage, donor, note=""):
    assert len(stage) == len(donor), name
    pd.DataFrame(dict(stage=stage, donor=donor)).to_csv(
        os.path.join(OUT, name + ".tsv"), sep="\t", index=False, encoding="utf-8-sig")
    print("%-34s n=%-3d donors=%-3d %s" % (name, len(stage), len(set(donor)), note))


write("gse118257_ol_5stage", S118, D118)
write("gse118257_ol_binary", B118, D118)
write("gse231584_atac_binary", S_ATAC, D_ATAC)
write("gse277435_visium_binary", S_VIS, D_VIS)

# ---- 4. Macnair WM (the only well-powered public MS resource) --------------
meta_path = os.path.join(os.environ.get("MS_ANALYSIS") or os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "MS", "analysis")),
    "wm_all_cells_meta.csv")
if os.path.exists(meta_path):
    m = pd.read_csv(meta_path,
                    usecols=["sample_id_anon", "individual_id_anon", "lesion_type"])
    m = m.drop_duplicates("sample_id_anon")
    write("macnair_wm", m["lesion_type"].astype(str).tolist(),
          m["individual_id_anon"].astype(str).tolist())
else:
    print("!! macnair meta not found:", meta_path)

# ---- 5. GSE277430 cortex (19 samples, 19 donors, 3 pathological stages) ----
p7 = os.path.join(BASE, "data", "p7_gse277430_design.tsv")
if os.path.exists(p7):
    d = pd.read_csv(p7, sep="\t", encoding="utf-8-sig")
    d = d[d["tissue"].astype(str).str.lower() == "cortex"]
    d = d[d["stage"].astype(str).str.contains("cortex", na=False)]
    write("gse277430_cortex_3stage", d["stage"].astype(str).tolist(),
          d["case"].astype(str).tolist())
    # the MS-only contrast: demyelinated vs myelinated cortex
    ms = d[d["stage"].isin(["Demyelinated cortex", "Myelinated cortex"])]
    write("gse277430_cortex_MS_2stage", ms["stage"].astype(str).tolist(),
          ms["case"].astype(str).tolist())
else:
    print("!! p7 design table missing; run p7_gse277430_design.py first")
