# -*- coding: utf-8 -*-
"""5: third-resource replication on GSE277435 (Visium, 12 samples, 7 MS donors).

This one is a TISSUE-level test, not a cell-type test: Visium spots are multi-cell,
so we sum spots per block and ask whether the block's aggregate transcriptome tracks
lesion stage beyond donor. That is a different (and in some ways stricter) question:
immune infiltration should show up here even if OL states do not.

Design: 12 samples, 7 donors, 5 pathology labels -> a 5-stage test is saturated.
Only the 1-df contrast (lesion vs NAWM) is identifiable.
"""
import gzip
import io
import json
import os
import tarfile

import numpy as np
import pandas as pd
from scipy.io import mmread

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
TAR = os.path.join(DATA, "gse277435", "GSE277435_RAW.tar")
HDR = os.path.join(DATA, "geo_headers", "GSE277435.txt")


def header_map():
    txt = open(HDR, encoding="utf-8", errors="replace").read()
    titles, chars = None, {}
    for ln in txt.splitlines():
        p = [x.strip().strip('"') for x in ln.split("\t")]
        if ln.startswith("!Sample_title"):
            titles = p[1:]
        elif ln.startswith("!Sample_characteristics_ch1"):
            for i, v in enumerate(p[1:]):
                if ":" in v:
                    k, x = v.split(":", 1)
                    chars.setdefault(k.strip().lower(), {})[i] = x.strip()
    n = len(titles)
    df = pd.DataFrame({"title": titles})
    for k, d in chars.items():
        df[k] = [d.get(i, "") for i in range(n)]
    return df


def load_tar():
    tf = tarfile.open(TAR)
    names = tf.getnames()
    mats, feats = {}, None
    for n in names:
        if not n.endswith("_matrix.mtx.gz"):
            continue
        stem = n.replace("_matrix.mtx.gz", "")
        f = tf.extractfile(n).read()
        m = mmread(io.BytesIO(gzip.decompress(f))).tocsc()  # genes x spots
        mats[stem] = np.asarray(m.sum(1)).ravel()
        fn = stem + "_features.tsv.gz"
        if feats is None and fn in names:
            feats = pd.read_csv(io.BytesIO(gzip.decompress(tf.extractfile(fn).read())),
                                sep="\t", header=None)
    tf.close()
    print("samples in tar:", len(mats), "features:", None if feats is None else feats.shape)
    return mats, feats


def r2(y, X):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ beta
    sst = ((y - y.mean()) ** 2).sum()
    return 1 - (res @ res) / sst if sst > 0 else 0.0


def dummies(v):
    return pd.get_dummies(pd.Series(v), drop_first=True).values.astype(float)


def main():
    h = header_map()
    # tar order is GSM ascending == series matrix order
    mats, feats = load_tar()
    keys = sorted(mats.keys())
    print("order:", [k.split("_")[1] for k in keys])
    h = h.iloc[:len(keys)].copy()
    h["tar_key"] = keys
    print(h[["title", "case id", "tissue pathology"]].to_string(index=False))

    sym = feats[1].values if feats is not None else None
    pb = np.vstack([mats[k] for k in keys])
    print("pseudobulk", pb.shape)

    lib = pb.sum(1)
    x = np.log2(pb / np.maximum(lib, 1)[:, None] * 1e6 + 1)
    keep = (x > 0).mean(0) >= 0.5
    x = x[:, keep]
    print("genes kept", int(keep.sum()), "/", keep.size)

    z = (x - x.mean(0)) / (x.std(0) + 1e-9)
    u, s, vt = np.linalg.svd(z, full_matrices=False)
    k = min(8, len(h) - 3)
    pcs = u[:, :k] * s[:k]
    w = (s ** 2 / (s ** 2).sum())[:k]
    print("PC variance:", np.round(w, 3))

    h["is_wm"] = ~h["tissue pathology"].str.contains("cortex", case=False)
    print("\npathology x tissue:")
    print(pd.crosstab(h["tissue pathology"], np.where(h["is_wm"], "pure WM", "contains cortex")).to_string())
    res = {}
    for subset, sel in [("all", np.ones(len(h), bool)), ("WM_only", h["is_wm"].values)]:
        d = h[sel].reset_index(drop=True)
        P = pcs[sel]
        # A sample is a CONTROL if its pathology mentions NAWM at all: the string
        # "NAWM + cortex" means normal-appearing WM plus cortex, not a lesion. The
        # earlier exact-match ('== nawm') counted those three controls as lesions and
        # produced a spurious 11:1 design.
        les = np.array([0 if "nawm" in str(p).lower() else 1 for p in d["tissue pathology"]])
        print("  labels:", dict(zip(d["tissue pathology"], les)))
        if len(set(les)) < 2:
            continue
        donor = d["case id"].values
        D = np.hstack([np.ones((len(d), 1)), dummies(donor)])
        R = P - D @ np.linalg.lstsq(D, P, rcond=None)[0]
        S = np.hstack([np.ones((len(d), 1)), les[:, None].astype(float)])
        obs = float((np.array([r2(R[:, j], S) for j in range(k)]) * w).sum() / w.sum())
        rng = np.random.default_rng(29)
        null = []
        for _ in range(3000):
            Sp = np.hstack([np.ones((len(d), 1)), rng.permutation(les)[:, None].astype(float)])
            null.append(float((np.array([r2(R[:, j], Sp) for j in range(k)]) * w).sum() / w.sum()))
        null = np.array(null)
        key = subset
        res[key] = dict(n_samples=int(len(d)), n_donors=int(len(set(donor))),
                        n_lesion=int(les.sum()), n_nawm=int((1 - les).sum()),
                        n_pcs=int(k), n_perm=3000,
                        r2=obs, null_mean=float(null.mean()),
                        null_p95=float(np.quantile(null, .95)),
                        p=float((null >= obs).mean()))
        print("%-8s n=%d donors=%d lesion/nawm=%d/%d R2=%.3f null=%.3f p95=%.3f p=%.3f"
              % (key, len(d), len(set(donor)), les.sum(), (1 - les).sum(), obs,
                 null.mean(), np.quantile(null, .95), res[key]["p"]))

    pd.DataFrame(res).T.to_csv(os.path.join(DATA, "p5_gse277435.tsv"), sep="\t")
    with open(os.path.join(DATA, "p5_gse277435.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print("\n", res)


if __name__ == "__main__":
    main()
