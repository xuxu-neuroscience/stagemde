# -*- coding: utf-8 -*-
"""25: does a stage model trained on one resource survive on another?

Source: Macnair (92 Oligo pseudobulk samples, 47 donors, 6 stages).
Target: GSE118257 (12 MS + 4 control Oligo pseudobulk samples, 5 lesion labels).

Stage mapping (published nomenclature): WM<->Ctrl, NAWM<->NAWM, AL<->A,
CAL<->CA, CIL<->CI, RL<->RM.

Two label schemes, same harness:
  six   -- all 6 classes, i.e. the axis as it is usually reported;
  four  -- lesion stages only, i.e. the question the paper is actually about.
Reported: accuracy against the majority-class baseline, a permutation null built by
shuffling the *training* labels, conformal coverage and abstention on the target,
and a cohort-identity control (a label that is known to be present).
"""
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..")
D = os.path.join(BASE, "data")
sys.path.insert(0, BASE)
from stagemde import transfer as T  # noqa: E402

MAP = {"WM": "Ctrl", "NAWM": "NAWM", "AL": "A", "CAL": "CA", "CIL": "CI", "RL": "RM"}
INV = {v: k for k, v in MAP.items()}   # GSE118257 label -> Macnair label
LESION = ["AL", "CAL", "CIL", "RL"]
LESION_T = ["A", "CA", "CI", "RM"]
N_PERM = 200
ALPHA = 0.10
NHVG = 2000
SEED = 0


def load():
    s_src, X_src, g_src = T.load_matrix(os.path.join(D, "pb_ol.tsv.gz"))
    s_tgt, X_tgt, g_tgt = T.load_matrix(os.path.join(D, "pb_gse118257_ol.tsv.gz"))
    des_src = pd.read_csv(os.path.join(D, "pb_design.tsv"), sep="\t").set_index("sample").loc[s_src]
    des_tgt = (pd.read_csv(os.path.join(D, "pb_gse118257_design.tsv"), sep="\t")
               .rename(columns={"Lesion": "stage"})
               .set_index("sample").loc[s_tgt])
    common = sorted(set(g_src) & set(g_tgt))
    i_s = [g_src.index(g) for g in common]
    i_t = [g_tgt.index(g) for g in common]
    return (X_src[:, i_s], des_src, X_tgt[:, i_t], des_tgt, common)


def run_scheme(Xs, ds, Xt, dt, classes_src, classes_tgt, tag):
    ok_s = ds["stage"].isin(classes_src).to_numpy()
    ok_t = dt["stage"].isin(classes_tgt).to_numpy()
    Xs_, ds_ = Xs[ok_s], ds[ok_s].reset_index(drop=True)
    Xt_, dt_ = Xt[ok_t], dt[ok_t].reset_index(drop=True)
    y_s = ds_["stage"].to_numpy()
    y_t = np.array([INV[v] for v in dt_["stage"].to_numpy()])   # same vocabulary as the source

    # calibration donors: every third donor, deterministic
    donors = np.array(sorted(ds_["donor"].unique()))
    cal_don = set(donors[::3])
    is_cal = ds_["donor"].isin(cal_don).to_numpy()
    Xtr, ytr = Xs_[~is_cal], y_s[~is_cal]
    Xcal, ycal = Xs_[is_cal], y_s[is_cal]

    P, classes = T._fit_predict(Xtr, ytr, Xt_, NHVG, SEED)
    Pc, _ = T._fit_predict(Xtr, ytr, Xcal, NHVG, SEED)
    yc = T._label_index(ycal, classes)
    sc, _ = T._aps_scores(Pc, yc)
    tau = T._tau(sc, ALPHA)
    sets, _ = T.aps_sets(P, tau)
    pred = np.array([classes[i] for i in P.argmax(1)])
    yt_idx = T._label_index(y_t, classes)
    # aps_sets returns a boolean matrix (samples x classes)
    S = np.asarray(sets, dtype=bool)
    cov_hits = [bool(S[j, yt_idx[j]]) if yt_idx[j] >= 0 else False for j in range(len(yt_idx))]
    coverage = float(np.mean(cov_hits))
    sizes = S.sum(1).astype(float)
    acc = float((pred == y_t).mean())
    vc = pd.Series(y_t).value_counts()
    base = float(vc.iloc[0] / vc.sum())
    conf = pd.crosstab(pd.Series(y_t, name="true"), pd.Series(pred, name="pred"))
    conf = conf.reindex(index=[c for c in classes if (y_t == c).any()],
                        columns=list(classes), fill_value=0)
    recall = {c: (float((pred[y_t == c] == c).mean()) if (y_t == c).any() else float("nan"))
              for c in classes}

    rng = np.random.default_rng(SEED)
    null = []
    for _ in range(N_PERM):
        yp = rng.permutation(ytr)
        if len(set(yp)) < 2:
            continue
        Pp, cls = T._fit_predict(Xtr, yp, Xt_, NHVG, SEED)
        pr = np.array([cls[i] for i in Pp.argmax(1)])
        null.append(float((pr == y_t).mean()))
    null = np.array(null)
    p = float((null >= acc).mean())

    return dict(tag=tag, n_train=int(len(ytr)), n_calib=int(len(ycal)), n_target=int(len(y_t)),
                donors_train=int(ds_.loc[~is_cal, "donor"].nunique()),
                acc=acc, baseline=base, p_perm=p, n_perm=int(len(null)),
                null_mean=float(null.mean()), null_p95=float(np.quantile(null, .95)),
                coverage=coverage, alpha=ALPHA, set_size=float(sizes.mean()),
                abstain=float((sizes > 1).mean()), tau=tau,
                recall=recall, confusion=conf)


def main():
    Xs, ds, Xt, dt, genes = load()
    print("shared genes", len(genes), "| src", Xs.shape, "| tgt", Xt.shape)

    # map target labels onto the source nomenclature for display only
    res = {}
    rows = []
    for tag, cs, ct in [("six", ["WM", "NAWM", "AL", "CAL", "CIL", "RL"], list(MAP.values())),
                        ("four", LESION, LESION_T)]:
        r = run_scheme(Xs, ds, Xt, dt, cs, ct, tag)
        res[tag] = r
        print("\n[%s] train %d / calib %d / target %d | acc %.3f vs baseline %.3f (p=%.3f)"
              % (tag, r["n_train"], r["n_calib"], r["n_target"], r["acc"], r["baseline"], r["p_perm"]))
        print("  conformal: coverage %.2f (target %.2f) set size %.2f abstain %.2f"
              % (r["coverage"], 1 - ALPHA, r["set_size"], r["abstain"]))
        print("  recall:", {k: round(v, 2) for k, v in r["recall"].items()})
        print("  confusion (true x pred):\n", r["confusion"].to_string())
        rows.append({k: v for k, v in r.items() if k not in ("recall", "confusion")})

    # reverse direction: train on GSE118257 MS samples, test on Macnair lesion stages
    ms = dt["stage"].isin(LESION_T).to_numpy()
    mac = ds["stage"].isin(LESION).to_numpy()
    rev = {}
    for tag, k in [("rev_four", 4)]:
        y_tr = dt.loc[ms, "stage"].to_numpy()
        y_tr = np.array([INV[v] for v in y_tr])
        Xtr = Xt[ms]
        P, classes = T._fit_predict(Xtr, y_tr, Xs[mac], NHVG, SEED)
        pred = np.array([classes[i] for i in P.argmax(1)])
        y_te = ds.loc[mac, "stage"].to_numpy()
        acc = float((pred == y_te).mean())
        vc = pd.Series(y_te).value_counts()
        rev[tag] = dict(n_train=int(ms.sum()), n_target=int(mac.sum()), acc=acc,
                        baseline=float(vc.iloc[0] / vc.sum()),
                        pred_dist=pd.Series(pred).value_counts().to_dict())
        print("\n[reverse] train GSE118257 (%d) -> test Macnair (%d): acc %.3f vs baseline %.3f"
              % (ms.sum(), mac.sum(), acc, rev[tag]["baseline"]))
        print("  predicted:", rev[tag]["pred_dist"])

    # cohort-identity control: a label that is definitely present
    X = np.vstack([Xs[ds["stage"].isin(["WM", "NAWM", "AL", "CAL", "CIL", "RL"])],
                   Xt[dt["stage"].isin(list(MAP.values()))]])
    y = np.array(["Macnair"] * int(ds["stage"].isin(["WM", "NAWM", "AL", "CAL", "CIL", "RL"]).sum())
                 + ["GSE118257"] * int(dt["stage"].isin(list(MAP.values())).sum()))
    g = np.concatenate([ds.loc[ds["stage"].isin(["WM", "NAWM", "AL", "CAL", "CIL", "RL"]), "donor"].to_numpy(),
                        dt.loc[dt["stage"].isin(list(MAP.values())), "donor"].to_numpy()])
    out = T.conformal_cv(X, y, g, n_splits=5, alpha=ALPHA, n_hvg=NHVG, seed=SEED)
    s = T.summarise(out)
    print("\n[cohort identity] top1 %.3f coverage %.2f (chance %.3f) abstain %.2f"
          % (s["top1"], s["coverage"], T._chance(y), s["abstain_rate"]))
    cohort = {"top1": s["top1"], "coverage": s["coverage"],
              "abstain": s["abstain_rate"], "chance": T._chance(y)}

    pd.DataFrame(rows).to_csv(os.path.join(D, "p25_crosscohort.tsv"), sep="\t",
                              index=False, encoding="utf-8-sig")
    for tag, r in res.items():
        r["confusion"].to_csv(os.path.join(D, "p25_confusion_%s.tsv" % tag), sep="\t",
                              encoding="utf-8-sig")
    with open(os.path.join(D, "p25_crosscohort.json"), "w", encoding="utf-8") as f:
        json.dump({"schemes": {k: {kk: vv for kk, vv in v.items()
                                   if kk not in ("confusion",)} for k, v in res.items()},
                   "reverse": rev, "cohort_identity": cohort,
                   "shared_genes": len(genes), "alpha": ALPHA, "n_hvg": NHVG},
                  f, ensure_ascii=False, indent=1, default=str)
    print("\nwrote p25_crosscohort.tsv / .json")


if __name__ == "__main__":
    main()
