# -*- coding: utf-8 -*-
"""10b: sanity-check the substate null scale.

p2b reports null_stage_mean ~0.0005 and null p95 ~0.025 for every OL cluster. With
47 donor parameters on ~85 samples, a permuted 6-column stage design fitted to the
donor-residual should explain roughly df1/df2 ~ 0.1 of it, not 0.0005. This script
rebuilds the same linear algebra on random PCs to see which number is right.
"""
import os
import sys

import numpy as np
import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(BASE, "scripts"))

import p2_variance as P  # noqa: E402

D_PATH = os.path.join(BASE, "data", "designs", "macnair_wm.tsv")


def main():
    d = pd.read_csv(D_PATH, sep="\t", encoding="utf-8-sig", dtype=str)
    stage = d["stage"].values
    donor = d["donor"].values
    n = len(stage)
    print("n=%d donors=%d stages=%d" % (n, len(set(donor)), len(set(stage))))

    D = np.hstack([P.one(stage), P.dmat(donor)])
    print("rank(D)=%d  resid df=%d" % (np.linalg.matrix_rank(D), n - np.linalg.matrix_rank(D)))

    rng = np.random.default_rng(0)
    pcs = rng.normal(size=(n, 15))
    res = pcs - D @ np.linalg.lstsq(D, pcs, rcond=None)[0]

    S0 = np.hstack([P.one(stage), P.dmat(stage)])
    print("R2(observed stage on residual) = %.4f" % P.r2_ols(res[:, 0], S0))

    vals = []
    for _ in range(300):
        Sp = np.hstack([P.one(stage), P.dmat(rng.permutation(stage))])
        vals.append(P.r2_ols(res[:, 0], Sp))
    vals = np.array(vals)
    print("permuted stage: mean=%.4f p95=%.4f" % (vals.mean(), np.quantile(vals, .95)))

    # what the p2b statistic actually averages: r2_ols over donor-residual PCs
    ws = rng.random(15) + 0.1
    ws /= ws.sum()
    stat = lambda S: float((np.array([P.r2_ols(res[:, j], S) for j in range(15)]) * ws).sum())
    null = np.array([stat(np.hstack([P.one(stage), P.dmat(rng.permutation(stage))]))
                     for _ in range(200)])
    print("p2b-style weighted stat: null mean=%.4f p95=%.4f"
          % (null.mean(), np.quantile(null, .95)))


if __name__ == "__main__":
    main()
