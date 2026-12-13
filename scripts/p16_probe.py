# -*- coding: utf-8 -*-
"""探测 Macnair 表达矩阵与元数据的形状/列名，决定 pseudobulk 怎么建。"""
import os, json
import numpy as np
import pandas as pd
import scipy.sparse as sp

MS = os.environ.get("MS_ANALYSIS") or os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "MS", "analysis"))
out = {}

# 元数据
meta_head = pd.read_csv(os.path.join(MS, "wm_all_cells_meta.csv"), nrows=5)
out["meta_cols"] = list(meta_head.columns)
out["meta_head"] = meta_head.to_dict(orient="records")[:2]

meta = pd.read_csv(os.path.join(MS, "wm_all_cells_meta.csv"), usecols=lambda c: c in meta_head.columns)
out["n_cells"] = int(len(meta))
for c in meta.columns:
    nu = meta[c].nunique(dropna=True)
    if nu <= 60:
        out.setdefault("low_card", {})[c] = sorted(map(str, meta[c].dropna().unique()))[:40]
    else:
        out.setdefault("high_card", {})[c] = int(nu)

# 计数矩阵
Z = sp.load_npz(os.path.join(MS, "wm_all_counts.npz"))
out["counts_shape"] = list(Z.shape)
out["counts_dtype"] = str(Z.dtype)
out["counts_nnz"] = int(Z.nnz)

gm = pd.read_csv(os.path.join(MS, "genes_meta.csv"))
out["genes_meta_cols"] = list(gm.columns)
out["genes_meta_head"] = gm.head(3).astype(str).to_dict(orient="records")
out["n_genes"] = int(len(gm))

with open(os.path.join(os.path.dirname(__file__), "..", "data", "p16_probe.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1)[:3000])
