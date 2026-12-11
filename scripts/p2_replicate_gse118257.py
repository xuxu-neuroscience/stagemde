# -*- coding: utf-8 -*-
"""A: independent replication of the variance decomposition in GSE118257 (Jäkel 2019).

This is the smallest possible honest test: 20 samples, but only 4 MS donors across
5 lesion stages. We therefore do not rely on adjusted R2 with 4+4 parameters on 15
samples. Primary statistic: residualise each PC on donor, then ask how much of the
remaining variance lesion stage explains, with a permutation null.
"""
import gzip
import json
import os

import numpy as np
import pandas as pd

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
SRC = os.path.join(DATA, "gse118257")
OUT = DATA
STAGE_ORDER = ["A", "CA", "CI", "NAWM", "RM"]


def load_matrix():
    p = os.path.join(SRC, "GSE118257_MSCtr_snRNA_ExpressionMatrix_R.txt.gz")
    df = pd.read_csv(p, sep="\t", index_col=0)
    # rows = genes, cols = cells
    return df


def donor_of(s):
    return s.split("_")[0]


def r2(y, X):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ beta
    sst = ((y - y.mean()) ** 2).sum()
    return 1 - (res @ res) / sst if sst > 0 else 0.0


def dummies(v):
    return pd.get_dummies(pd.Series(v), drop_first=True).values.astype(float)


def main():
    ann = pd.read_csv(os.path.join(SRC, "GSE118257_MSCtr_snRNA_FinalAnnotationTable.txt.gz"),
                      sep="\t")
    ann["Sample"] = ann["Detected"].str.split(":").str[0]
    print("annotation", ann.shape)
    print(ann.groupby("Lesion").size().to_string())

    mat = load_matrix()
    print("matrix", mat.shape)
    # map columns -> samples
    col_sample = pd.Series(mat.columns, index=mat.columns).str.split(":").str[0]
    ol_types = ["Oligo1", "Oligo2", "Oligo3", "Oligo4", "Oligo5", "Oligo6"]
    ann_idx = ann.set_index("Detected")

    results = {}
    for label, keep_types, min_cells in [
            ("OL", ol_types, 30),
            ("OL_ImOlG", ol_types + ["ImOlGs"], 30),
            ("ALL", None, 100),
            ("OPC_COP", ["OPCs", "COPs"], 15)]:
        if keep_types is None:
            cells = mat.columns
        else:
            mask = ann_idx.loc[mat.columns, "Celltypes"].isin(keep_types).values
            cells = mat.columns[mask]
        print(f"\n### {label}: {len(cells)} cells")
        sub = mat[cells]
        smp = col_sample[cells].values
        pb = {}
        for s in pd.unique(smp):
            sel = smp == s
            if sel.sum() >= min_cells:
                pb[s] = sub.iloc[:, sel].sum(1).values
        pb = pd.DataFrame(pb, index=mat.index).T
        design = ann.drop_duplicates("Sample").set_index("Sample").loc[pb.index]
        design["donor"] = [donor_of(s) for s in design.index]
        print(f"  {pb.shape[0]} samples kept (>= {min_cells} nuclei of this type)")
        print(design.groupby(["Lesion", "donor"]).size().to_string())

        lib = pb.sum(1).values
        x = np.log2(pb.div(lib, axis=0).values * 1e6 + 1)
        keep = (x > 0).mean(0) >= 0.5
        x = x[:, keep]
        z = (x - x.mean(0)) / (x.std(0) + 1e-9)
        u, s, vt = np.linalg.svd(z, full_matrices=False)
        npc = min(10, len(design) - 2)
        pcs = u[:, :npc] * s[:npc]
        w = (s ** 2 / (s ** 2).sum())[:npc]

        ms = design["Condition"] == "MS"
        d = design[ms]
        P = pcs[ms.values]
        stage = d["Lesion"].values
        donor = d["donor"].values
        print(f"  MS-only: {len(d)} samples, {len(set(donor))} donors, "
              f"stages {sorted(set(stage))}")

        # residualise on donor, then R2 of stage
        D = np.hstack([np.ones((len(d), 1)), dummies(donor)])
        S = np.hstack([np.ones((len(d), 1)), dummies(stage)])
        r2_stage_raw = np.array([r2(P[:, j], S) for j in range(P.shape[1])])
        r2_donor = np.array([r2(P[:, j], D) for j in range(P.shape[1])])
        res = P - D @ np.linalg.lstsq(D, P, rcond=None)[0]
        r2_stage_resid = np.array([r2(res[:, j], S) for j in range(P.shape[1])])
        # ^ note: S still has intercept collinear with residual mean ~0; harmless
        obs = float((r2_stage_resid * w).sum() / w.sum())

        rng = np.random.default_rng(3)
        null = []
        for _ in range(1000):
            sp = rng.permutation(stage)
            Sp = np.hstack([np.ones((len(d), 1)), dummies(sp)])
            rr = np.array([r2(res[:, j], Sp) for j in range(P.shape[1])])
            null.append(float((rr * w).sum() / w.sum()))
        null = np.array(null)
        p = float((null >= obs).mean())
        results[label] = dict(n_samples=int(len(d)), n_donors=int(len(set(donor))),
                              cells=int(len(cells)),
                              r2_stage_raw=float((r2_stage_raw * w).sum() / w.sum()),
                              r2_donor=float((r2_donor * w).sum() / w.sum()),
                              r2_stage_resid=obs, null_mean=float(null.mean()),
                              null_p95=float(np.quantile(null, .95)), p=p)
        print("  stage R2 raw=%.3f donor R2=%.3f | stage-on-residual=%.3f "
              "null %.3f p=%.3f" % (results[label]["r2_stage_raw"],
                                     results[label]["r2_donor"], obs, null.mean(), p))

    pd.DataFrame(results).T.to_csv(os.path.join(OUT, "p2_replicate_gse118257.tsv"), sep="\t")
    with open(os.path.join(OUT, "p2_replicate_gse118257.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    print("\n=== summary ===")
    print(pd.DataFrame(results).T.round(3).to_string())


if __name__ == "__main__":
    main()
