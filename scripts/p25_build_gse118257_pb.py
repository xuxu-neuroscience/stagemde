# -*- coding: utf-8 -*-
"""Build an Oligo pseudobulk for GSE118257 so it can be compared with Macnair.

The published matrix is genes x cells.  We read it in row chunks and accumulate
sums over the Oligo cells of each sample, so nothing dense of full size is ever
held in memory.
"""
import gzip
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "data")
G = os.path.join(D, "gse118257")
MIN_NUCLEI = 30

ann = pd.read_csv(os.path.join(G, "GSE118257_MSCtr_snRNA_FinalAnnotationTable.txt.gz"), sep="\t")
ann["sample"] = ann["Detected"].astype(str).str.split(":").str[0]
ann["donor"] = ann["sample"].str.split("_").str[0]
ann["is_oligo"] = ann["Celltypes"].astype(str).str.startswith("Oligo")

path = os.path.join(G, "GSE118257_MSCtr_snRNA_ExpressionMatrix_R.txt.gz")
with gzip.open(path, "rt") as f:
    header = f.readline().rstrip("\n").split("\t")
cells = header[1:]
print("cells in matrix", len(cells), "| first", cells[0][:40])

pos = {c: i for i, c in enumerate(cells)}
ann["col"] = ann["Detected"].astype(str).map(pos)
missing = int(ann["col"].isna().sum())
print("annotation rows without a matrix column:", missing)
ann = ann.dropna(subset=["col"])
ann["col"] = ann["col"].astype(int)

keep = ann[ann["is_oligo"]].copy()
per_sample = keep.groupby("sample").size()
print("\nnuclei per sample (Oligo only):")
print(per_sample.to_string())
use = per_sample[per_sample >= MIN_NUCLEI].index.tolist()
print("samples kept (>=%d nuclei): %d" % (MIN_NUCLEI, len(use)))

sub = keep[keep["sample"].isin(use)]
samples = sorted(use)
sidx = {s: i for i, s in enumerate(samples)}
cols = sub["col"].to_numpy()
c2s = sub["sample"].map(sidx).to_numpy()
acc = []
genes = []

CH = 400
with gzip.open(path, "rt") as f:
    f.readline()
    chunk = []
    nrow = 0
    for line in f:
        parts = line.rstrip("\n").split("\t")
        genes.append(parts[0])
        chunk.append(np.asarray(parts[1:], dtype=np.float32)[cols])
        if len(chunk) == CH:
            M = np.vstack(chunk)
            ind = np.zeros((len(cols), len(samples)), dtype=np.float32)
            ind[np.arange(len(cols)), c2s] = 1.0
            acc.append(M @ ind)
            chunk = []
            nrow += CH
            if nrow % 4000 == 0:
                print("  %d genes" % nrow, flush=True)
    if chunk:
        M = np.vstack(chunk)
        ind = np.zeros((len(cols), len(samples)), dtype=np.float32)
        ind[np.arange(len(cols)), c2s] = 1.0
        acc.append(M @ ind)

acc = np.vstack(acc)

print("pseudobulk shape", acc.shape)
pb = pd.DataFrame(acc, index=genes, columns=samples)
# collapse duplicate symbols by summing
if pb.index.duplicated().any():
    n0 = pb.shape[0]
    pb = pb.groupby(level=0).sum()
    print("collapsed duplicates: %d -> %d genes" % (n0, pb.shape[0]))

lib = pb.sum(0).replace(0, np.nan)
x = np.log2(pb.div(lib, axis=1) * 1e6 + 1)

design = (sub.drop_duplicates("sample").set_index("sample")[["donor", "Lesion", "Condition"]]
          .loc[samples].reset_index())
design.to_csv(os.path.join(D, "pb_gse118257_design.tsv"), sep="\t", index=False, encoding="utf-8-sig")
x.round(5).reset_index().rename(columns={"index": "gene"}).to_csv(
    os.path.join(D, "pb_gse118257_ol.tsv.gz"), sep="\t", index=False, compression="gzip")
print("\ndesign:")
print(design.to_string())
print("\nwrote", os.path.join(D, "pb_gse118257_ol.tsv.gz"))
