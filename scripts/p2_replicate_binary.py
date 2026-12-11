# -*- coding: utf-8 -*-
"""A2: the same GSE118257 data with the contrast the field actually asks about.

Five stages on 11 samples cannot be tested (the permutation null itself explains
40% of residual variance). So we collapse to the one contrast that is identifiable
with 1 df: lesion (A/CA/CI/RM) vs NAWM.
"""
import json
import os

import numpy as np
import pandas as pd

import p2_replicate_gse118257 as R

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
SRC = os.path.join(DATA, "gse118257")


def main():
    ann = pd.read_csv(os.path.join(SRC, "GSE118257_MSCtr_snRNA_FinalAnnotationTable.txt.gz"),
                      sep="\t")
    ann["Sample"] = ann["Detected"].str.split(":").str[0]
    mat = R.load_matrix()
    col_sample = pd.Series(mat.columns, index=mat.columns).str.split(":").str[0]
    ann_idx = ann.set_index("Detected")
    ol = ["Oligo1", "Oligo2", "Oligo3", "Oligo4", "Oligo5", "Oligo6"]

    out = []
    for label, types in [("OL", ol), ("ALL", None)]:
        cells = mat.columns if types is None else mat.columns[
            ann_idx.loc[mat.columns, "Celltypes"].isin(types).values]
        sub = mat[cells]
        smp = col_sample[cells].values
        pb = {}
        for s in pd.unique(smp):
            sel = smp == s
            if sel.sum() >= (30 if types else 100):
                pb[s] = sub.iloc[:, sel].sum(axis=1).values
        pb = pd.DataFrame(pb, index=mat.index).T
        design = ann.drop_duplicates("Sample").set_index("Sample").loc[pb.index]
        design["donor"] = [R.donor_of(s) for s in design.index]
        ms = design[design["Condition"] == "MS"].copy()
        ms["les"] = np.where(ms["Lesion"] == "NAWM", 0, 1)
        if ms["les"].nunique() < 2:
            continue
        pb2 = pb.loc[ms.index]
        lib = pb2.sum(axis=1).values
        x = np.log2(pb2.div(lib, axis=0).values * 1e6 + 1)
        keep = (x > 0).mean(0) >= 0.5
        x = x[:, keep]
        z = (x - x.mean(0)) / (x.std(0) + 1e-9)
        u, s, vt = np.linalg.svd(z, full_matrices=False)
        pcs = u[:, :6] * s[:6]
        w = (s ** 2 / (s ** 2).sum())[:6]
        D = np.hstack([np.ones((len(ms), 1)), R.dummies(ms["donor"])])
        S = np.hstack([np.ones((len(ms), 1)), ms[["les"]].values])
        res = pcs - D @ np.linalg.lstsq(D, pcs, rcond=None)[0]
        obs = float((np.array([R.r2(res[:, j], S) for j in range(pcs.shape[1])]) * w).sum() / w.sum())
        rng = np.random.default_rng(9)
        null = []
        for _ in range(2000):
            Sp = np.hstack([np.ones((len(ms), 1)), rng.permutation(ms["les"].values)[:, None]])
            null.append(float((np.array([R.r2(res[:, j], Sp) for j in range(pcs.shape[1])]) * w).sum() / w.sum()))
        null = np.array(null)
        row = dict(dataset=label, n_samples=int(len(ms)), n_donors=int(ms["donor"].nunique()),
                   n_lesion=int(ms["les"].sum()), n_nawm=int((1 - ms["les"]).sum()),
                   r2_stage_binary=obs, null_mean=float(null.mean()),
                   null_p95=float(np.quantile(null, .95)), p=float((null >= obs).mean()))
        out.append(row)
        print(row)

    pd.DataFrame(out).to_csv(os.path.join(DATA, "p2_replicate_binary.tsv"), sep="\t", index=False)
    with open(os.path.join(DATA, "p2_replicate_binary.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
