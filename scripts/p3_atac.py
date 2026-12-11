# -*- coding: utf-8 -*-
"""2b: snATAC (GSE231584) - does chromatin resolve lesion stage?

9 samples, barcodes suffixed -1..-9 (CellRanger-ARC aggr). The suffix order is
assumed to follow the series-matrix sample order (alphabetical). That assumption is
stated, not verified: the file exposes no library map.

Design reality: 7 MS samples from 4 donors across 3 stages. A 3-stage test would be
saturated, so we test the one identifiable contrast (lesion vs NAWM, 1 df).
"""
import json
import os

import h5py
import numpy as np
import pandas as pd
import scipy.sparse as sp
from scipy.linalg import svd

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
        data = g["data"][:]
        indices = g["indices"][:]
        indptr = g["indptr"][:]
        bc = [x.decode() if isinstance(x, bytes) else str(x) for x in g["barcodes"][:]]
    # 10x h5 stores CSC with shape (features, barcodes): indptr runs over barcodes
    mat = sp.csc_matrix((data, indices, indptr), shape=shape).T.tocsr()  # cells x peaks
    tag = np.array([int(b.rsplit("-", 1)[1]) - 1 if "-" in b else -1 for b in bc])
    print("matrix", mat.shape, "nnz", mat.nnz, "unmapped barcodes", int((tag < 0).sum()))

    ind = sp.csr_matrix((np.ones(len(tag)), (tag, np.arange(len(tag)))),
                        shape=(len(SAMPLES), len(tag)))
    pb = np.asarray((ind @ mat).todense())  # samples x peaks
    print("pseudobulk", pb.shape)

    stats = pd.DataFrame(dict(sample=SAMPLES, cells=np.bincount(tag, minlength=9),
                              peaks_detected=(pb > 0).sum(1), fragments=pb.sum(1).astype(int)))
    stats["stage"] = stats["sample"].map(STAGE)
    stats["donor"] = stats["sample"].map(DONOR)
    print(stats.to_string(index=False))

    # TF-IDF on samples x peaks
    tf = pb / np.maximum(pb.sum(1, keepdims=True), 1)
    dfreq = (pb > 0).sum(0)
    idf = np.log1p(len(SAMPLES) / np.maximum(dfreq, 1))
    x = tf * idf
    x = x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-9)
    u, s, vt = svd(x, full_matrices=False)
    k = 6
    lsi = u[:, :k] * s[:k]
    w = (s ** 2 / (s ** 2).sum())[:k]
    print("\nvariance explained by LSI 1-%d:" % k, np.round(w, 3))

    ms = [i for i, s_ in enumerate(SAMPLES) if not s_.startswith("C")]
    X = lsi[ms]
    donor = [DONOR[SAMPLES[i]] for i in ms]
    stage = [STAGE[SAMPLES[i]] for i in ms]
    les = np.array([0 if s_ == "NAWM" else 1 for s_ in stage])
    print("MS samples:", [SAMPLES[i] for i in ms], "lesion:", les)

    D = np.hstack([np.ones((len(ms), 1)), dummies(donor)])
    res = X - D @ np.linalg.lstsq(D, X, rcond=None)[0]
    S = np.hstack([np.ones((len(ms), 1)), les[:, None].astype(float)])
    obs = float((np.array([r2(res[:, j], S) for j in range(k)]) * w).sum() / w.sum())
    rng = np.random.default_rng(13)
    null = []
    for _ in range(2000):
        Sp = np.hstack([np.ones((len(ms), 1)), rng.permutation(les)[:, None].astype(float)])
        null.append(float((np.array([r2(res[:, j], Sp) for j in range(k)]) * w).sum() / w.sum()))
    null = np.array(null)
    out = dict(n_samples=len(ms), n_donors=len(set(donor)),
               n_lesion=int(les.sum()), n_nawm=int((1 - les).sum()),
               lsi_var_explained=[float(v) for v in w],
               r2_lesion=obs, null_mean=float(null.mean()),
               null_p95=float(np.quantile(null, .95)), p=float((null >= obs).mean()),
               mapping_assumption="suffix i -> SAMPLES[i] (aggr alphabetical order, unverified)")
    print("\nlesion-vs-NAWM: R2=%.3f null mean=%.3f p95=%.3f p=%.3f"
          % (obs, null.mean(), np.quantile(null, .95), out["p"]))
    stats.to_csv(os.path.join(DATA, "p3_atac_samples.tsv"), sep="\t", index=False)
    pd.DataFrame([out]).to_csv(os.path.join(DATA, "p3_atac_result.tsv"), sep="\t", index=False)
    with open(os.path.join(DATA, "p3_atac_result.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(out)


if __name__ == "__main__":
    main()
