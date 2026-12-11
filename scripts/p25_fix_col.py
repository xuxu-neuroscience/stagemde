# -*- coding: utf-8 -*-
"""Transpose the GSE118257 pseudobulk to samples x genes (transfer expects that)."""
import os

import pandas as pd

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
p = os.path.join(D, "pb_gse118257_ol.tsv.gz")
df = pd.read_csv(p, sep="\t", index_col=0)          # genes x samples
print("read", df.shape)
df = df.T
df.index.name = "sample"
df.round(5).to_csv(p, sep="\t", compression="gzip")
print("wrote", df.shape, "| first cols", list(df.columns[:3]))
