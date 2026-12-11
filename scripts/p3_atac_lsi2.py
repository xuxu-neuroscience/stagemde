# -*- coding: utf-8 -*-
"""2c: GSE231584 with a proper cell-level LSI (binarize -> TF-IDF -> SVD, drop PC1).

The pseudobulk TF-IDF put 93% of variance on component 1, which is the usual depth
axis. Standard practice is cell-level LSI with component 1 discarded; we do that and
then average per sample, so the stage test is not run on a library-size artefact.
"""
import json
import os

import h5py
import numpy as np
import pandas as pd
import scipy.sparse as sp
from sklearn.utils.extmath import randomized_svd

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
H5 = os.path.join(DATA, "gse231584", "GSE231584_filtered_peak_bc_matrix.h5")
SAMPLES = ["C1_WM", "C4_WM", "MS1_NAWM", "MS3_CA", "MS3_NAWM",
           "MS6_CA", "MS6_NAWM", "MS6_RL", "MS7_RL"]
STAGE = {"C1_WM": "WM", "C4_WM": "WM", "MS1_NAWM": "NAWM", "MS3_CA": "CA",
         "MS3_NAWM": "NAWM", "MS6_CA": "CA", "MS6_NAWM": "NAWM",
         "MS6_RL": "RL", "MS7_RL": "RL"}
DONOR = {s: s.split("_")[0] for s in SAMPLES}


def r2(y, X):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ beta
    sst = ((y - y.mean()) ** 2).sum()
    return 1 - (res @ res) / sst if sst > 0 else 0.0


def dummies(v):
    return pd.get_dummies(pd.Series(v), drop_first=True).values.astype(float)


def main():
    with h5py.File(H5, "r") as f:
        g = f["matrix"]
        shape = tuple(int(x) for x in g["shape"][:])
        data, indices, indptr = g["data"][:], g["indices"][:], g["indptr"][:]
        bc = [x.decode() if isinstance(x, bytes) else str(x) for x in g["barcodes"][:]]
    X = sp.csc_matrix((data, indices, indptr), shape=shape).T.tocsr().astype(np.float32)
    X.data[:] = 1.0  # binarize
    tag = np.array([int(b.rsplit("-", 1)[1]) - 1 for b in bc])
    print("cells x peaks", X.shape, "nnz", X.nnz)

    tf = X.multiply(1.0 / np.maximum(np.asarray(X.sum(1)).ravel(), 1)[:, None]).tocsr()
    dfreq = np.asarray((X > 0).sum(0)).ravel()
    idf = np.log1p(X.shape[0] / np.maximum(dfreq, 1))
    Xt = tf.multiply(idf[None, :]).tocsr()
    norms = np.sqrt(np.asarray(Xt.multiply(Xt).sum(1)).ravel())
    Xt = Xt.multiply(1.0 / np.maximum(norms, 1e-9)[:, None]).tocsr()

    u, s, vt = randomized_svd(Xt, n_components=12, random_state=0)
    var = s ** 2 / (s ** 2).sum()
    print("LSI variance:", np.round(var, 4))

    # per-sample mean of LSI 2..12
    keep = list(range(1, 12))
    lsi = u[:, keep] * s[keep]
    prof = np.vstack([lsi[tag == i].mean(0) for i in range(len(SAMPLES))])
    w = var[keep] / var[keep].sum()

    ms = [i for i, s_ in enumerate(SAMPLES) if not s_.startswith("C")]
    P = prof[ms]
    donor = [DONOR[SAMPLES[i]] for i in ms]
    les = np.array([0 if STAGE[SAMPLES[i]] == "NAWM" else 1 for i in ms])
    D = np.hstack([np.ones((len(ms), 1)), dummies(donor)])
    res = P - D @ np.linalg.lstsq(D, P, rcond=None)[0]
    S = np.hstack([np.ones((len(ms), 1)), les[:, None].astype(float)])
    obs = float((np.array([r2(res[:, j], S) for j in range(P.shape[1])]) * w).sum() / w.sum())
    rng = np.random.default_rng(17)
    null = []
    for _ in range(3000):
        Sp = np.hstack([np.ones((len(ms), 1)), rng.permutation(les)[:, None].astype(float)])
        null.append(float((np.array([r2(res[:, j], Sp) for j in range(P.shape[1])]) * w).sum() / w.sum()))
    null = np.array(null)
    out = dict(n_samples=len(ms), n_donors=len(set(donor)),
               n_components=12, n_perm=3000,
               lsi_var= [float(v) for v in var],
               r2_lesion=obs, null_mean=float(null.mean()),
               null_p95=float(np.quantile(null, .95)), p=float((null >= obs).mean()),
               dropped_component="LSI1 (depth)")
    print("lesion-vs-NAWM (LSI2-12): R2=%.3f null=%.3f p95=%.3f p=%.3f"
          % (obs, null.mean(), np.quantile(null, .95), out["p"]))
    pd.DataFrame([out]).to_csv(os.path.join(DATA, "p3_atac_lsi2.tsv"), sep="\t", index=False)
    with open(os.path.join(DATA, "p3_atac_lsi2.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
