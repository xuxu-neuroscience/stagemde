# -*- coding: utf-8 -*-
"""B: does the stage signal come back at the OL substate level?

The cell-type-level pseudobulk (P2) averaged over 7 OL clusters. A reviewer's first
objection is "you averaged the states away". So we repeat the decomposition inside
each OL cluster (Oligo_A..G), requiring >=20 nuclei per sample-cluster, and run the
same permutation test for unique stage.
"""
import json
import os

import numpy as np
import pandas as pd

import p2_variance as P

OUT = os.path.join(os.path.dirname(__file__), "..", "data")
CLUSTERS = ["Oligo_A", "Oligo_B", "Oligo_C", "Oligo_D", "Oligo_E", "Oligo_F", "Oligo_G"]
MIN_CELLS = 20
N_PERM = 300


def main():
    mat, meta, genes = P.load()
    print("loaded", mat.shape)
    rows = []
    for cl in CLUSTERS:
        mask = (meta["type_fine"] == cl).values
        if mask.sum() < 200:
            print(f"{cl}: only {mask.sum()} cells, skip")
            continue
        pb, design = P.pseudobulk(mat, meta, mask)
        counts = meta.loc[mask, "sample_id_anon"].value_counts()
        keep_samples = counts[counts >= MIN_CELLS].index
        pb = pb.loc[[s for s in pb.index if s in set(keep_samples)]]
        design = design.loc[pb.index]
        if len(pb) < 12 or design["lesion_type"].nunique() < 4:
            print(f"{cl}: {len(pb)} samples after filter, skip")
            continue
        x = P.cpm_log(pb)
        keep = (x > 0).mean(0) >= 0.5
        x = x[:, keep]
        z = (x - x.mean(0)) / (x.std(0) + 1e-9)
        u, s, vt = np.linalg.svd(z, full_matrices=False)
        npc = min(15, len(design) - 2)
        pcs = u[:, :npc] * s[:npc]
        w = (s ** 2 / (s ** 2).sum())[:npc]

        stage = design["lesion_type"].values
        donor = design["individual_id_anon"].values
        D = np.hstack([P.one(stage), P.dmat(donor)])
        S = np.hstack([P.one(stage), P.dmat(stage)])
        r2_s = np.array([P.r2_ols(pcs[:, j], S) for j in range(npc)])
        r2_d = np.array([P.r2_ols(pcs[:, j], D) for j in range(npc)])
        res = pcs - D @ np.linalg.lstsq(D, pcs, rcond=None)[0]
        obs = float(((np.array([P.r2_ols(res[:, j], S) for j in range(npc)])) * w).sum() / w.sum())

        rng = np.random.default_rng(5)
        null = []
        for _ in range(N_PERM):
            Sp = np.hstack([P.one(stage), P.dmat(rng.permutation(stage))])
            null.append(float((np.array([P.r2_ols(res[:, j], Sp) for j in range(npc)]) * w).sum() / w.sum()))
        null = np.array(null)
        row = dict(cluster=cl, cells=int(mask.sum()), n_samples=int(len(design)),
                   n_donors=int(len(set(donor))),
                   r2_stage=float((r2_s * w).sum() / w.sum()),
                   r2_donor=float((r2_d * w).sum() / w.sum()),
                   unique_stage=obs, null_mean=float(null.mean()),
                   null_p95=float(np.quantile(null, .95)),
                   p=float((null >= obs).mean()))
        rows.append(row)
        print("%-8s cells=%-6d n=%-3d donors=%-2d stageR2=%.3f donorR2=%.3f unique=%.3f "
              "null=%.3f p=%.3f" % (cl, row["cells"], row["n_samples"], row["n_donors"],
                                    row["r2_stage"], row["r2_donor"], obs, null.mean(), row["p"]))

    d = pd.DataFrame(rows)
    d.to_csv(os.path.join(OUT, "p2b_ol_substates.tsv"), sep="\t", index=False)
    with open(os.path.join(OUT, "p2b_ol_substates.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    print("\n=== OL substates ===")
    print(d.round(3).to_string(index=False))
    if len(d):
        print("\nmedian unique_stage = %.3f ; clusters with p<0.05: %d/%d"
              % (d["unique_stage"].median(), int((d["p"] < 0.05).sum()), len(d)))


if __name__ == "__main__":
    main()
