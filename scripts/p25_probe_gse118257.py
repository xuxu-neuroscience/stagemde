# -*- coding: utf-8 -*-
"""Probe the GSE118257 annotation table: lesion labels, samples, donors, cell types."""
import os

import pandas as pd

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "gse118257")
ann = pd.read_csv(os.path.join(D, "GSE118257_MSCtr_snRNA_FinalAnnotationTable.txt.gz"), sep="\t")
print("shape", ann.shape)
print("columns", list(ann.columns))
print("\n--- Detected (first 6) ---")
print(ann["Detected"].astype(str).str.slice(0, 40).value_counts().head(6).to_string())
print("\n--- Lesion ---")
print(ann["Lesion"].astype(str).value_counts().to_string())
print("\n--- Condition ---")
print(ann["Condition"].astype(str).value_counts().to_string())
print("\n--- Celltypes ---")
print(ann["Celltypes"].astype(str).value_counts().to_string())

ann["sample"] = ann["Detected"].astype(str).str.split(":").str[0]
ann["donor"] = ann["sample"].str.split("_").str[0]
print("\n--- samples x lesion ---")
print(pd.crosstab(ann["sample"], ann["Lesion"]).to_string())
print("\n--- donors ---", ann["donor"].nunique())
print(pd.crosstab(ann["sample"], ann["donor"]).to_string())
