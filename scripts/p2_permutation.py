# -*- coding: utf-8 -*-
"""P2b: is the (tiny) unique stage effect distinguishable from zero?

Observed unique-stage R2 is ~0.005 after donor adjustment. But with 47 donor
parameters on 92 samples, adjusted R2 is biased downward and the raw number is not
interpretable on its own. So we build the null by permuting stage labels across
samples (which destroys any stage effect while keeping n and design size) and ask
where the observed value falls. The same test is run for donor as a positive
control.
"""
import os

import numpy as np
import pandas as pd

import p2_variance as P

OUT = os.path.join(os.path.dirname(__file__), "..", "data")
N_PERM = 500


def weighted(d, w):
    return float((d * w).sum() / w.sum())


def main():
    mat, meta, genes = P.load()
    mask = (meta["type_broad"] == "Oligodendrocytes").values
    pb, design = P.pseudobulk(mat, meta, mask)
    x = P.cpm_log(pb)
    keep = (x > 0).mean(0) >= 0.5
    x = x[:, keep]
    z = (x - x.mean(0)) / (x.std(0) + 1e-9)
    u, s, vt = np.linalg.svd(z, full_matrices=False)
    pcs = u[:, :20] * s[:20]
    w = (s ** 2 / (s ** 2).sum())[:20]

    stage = design["lesion_type"].values
    donor = design["individual_id_anon"].values
    Xd = P.dmat(donor)
    Xs = P.dmat(stage)
    one = P.one(stage)

    def unique_stage(Xs_):
        Xj = np.hstack([one, Xs_, Xd])
        r_j = np.array([P.r2_ols(pcs[:, j], Xj) for j in range(20)])
        r_d = np.array([P.r2_ols(pcs[:, j], np.hstack([one, Xd])) for j in range(20)])
        return weighted(np.clip(r_j - r_d, 0, None), w)

    def unique_donor(Xd_):
        Xj = np.hstack([one, Xs, Xd_])
        r_j = np.array([P.r2_ols(pcs[:, j], Xj) for j in range(20)])
        r_s = np.array([P.r2_ols(pcs[:, j], np.hstack([one, Xs])) for j in range(20)])
        return weighted(np.clip(r_j - r_s, 0, None), w)

    obs_s = unique_stage(Xs)
    obs_d = unique_donor(Xd)
    print("observed unique stage R2 = %.4f ; unique donor R2 = %.4f" % (obs_s, obs_d))

    rng = np.random.default_rng(42)
    null_s, null_d = [], []
    for _ in range(N_PERM):
        null_s.append(unique_stage(P.dmat(rng.permutation(stage))))
        null_d.append(unique_donor(P.dmat(rng.permutation(donor))))
    null_s, null_d = np.array(null_s), np.array(null_d)

    p_s = float((null_s >= obs_s).mean())
    p_d = float((null_d >= obs_d).mean())
    print("null stage: mean %.4f p95 %.4f -> p=%.4f" % (null_s.mean(), np.quantile(null_s, .95), p_s))
    print("null donor: mean %.4f p95 %.4f -> p=%.4f" % (null_d.mean(), np.quantile(null_d, .95), p_d))

    row = dict(n_samples=len(design), n_donors=len(set(donor)),
               obs_unique_stage=obs_s, null_stage_mean=float(null_s.mean()),
               null_stage_p95=float(np.quantile(null_s, .95)), p_stage=p_s,
               obs_unique_donor=obs_d, null_donor_mean=float(null_d.mean()),
               null_donor_p95=float(np.quantile(null_d, .95)), p_donor=p_d,
               n_perm=N_PERM)
    pd.DataFrame([row]).to_csv(os.path.join(OUT, "p2_permutation.tsv"), sep="\t", index=False)
    print("\n", row)


if __name__ == "__main__":
    main()
