# -*- coding: utf-8 -*-
"""Conformal stage transfer with abstention.

Why abstention is the point, not a defect
-----------------------------------------
A stage classifier trained on one cohort and applied to another either predicts a
stage or says nothing.  Reporting accuracy on the samples it chose to answer --
and how often it refused -- is the only honest way to describe transfer, because a
forced choice on a label that carries no signal is noise dressed as an answer.

The harness is deliberately label-agnostic.  Point `--label` at lesion stage, at
brain bank, or at diagnosis and the same pipeline runs.  That is how a reader tells
a broken tool from a null axis: swap in a label that *is* present in the data
(diagnosis, bank) and the harness should recover it.

Method
------
* features: the `--n-hvg` highest-variance genes of the training fold, z-scored with
  training statistics only;
* model: multinomial logistic regression;
* validation: GroupKFold on donors, so no donor appears in both train and test;
* abstention: split-conformal prediction sets (adaptive prediction sets, APS) at
  `--alpha`.  Within each outer fold the training donors are split into proper-train
  and calibration donors, tau is the finite-sample (n+1)(1-alpha)/n quantile of the
  calibration APS scores, and the prediction set is every class whose score is below
  tau.  A set with more than one class is an abstention.
* null: labels permuted across samples (donor blocks preserved) to get the chance
  level of top-1 accuracy for this label and this design.

Exit codes: 0 ok, 2 bad input.
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

__all__ = ["load_matrix", "conformal_cv", "leave_group_out", "permutation_null",
           "summarise", "format_table"]


def _zscore_fit(X):
    mu = X.mean(axis=0)
    sd = X.std(axis=0)
    sd[sd == 0] = 1.0
    return mu, sd


def _select_hvg(X, k):
    v = X.var(axis=0)
    k = min(k, X.shape[1])
    return np.argsort(-v)[:k]


def _logreg(seed=0):
    """Logistic regression across scikit-learn versions (C -> alpha in >=1.10)."""
    from sklearn.linear_model import LogisticRegression
    try:
        return LogisticRegression(alpha=1.0, max_iter=3000, random_state=seed)
    except TypeError:
        return LogisticRegression(C=1.0, max_iter=3000, random_state=seed)


def _fit_predict(Xtr, ytr, Xte, k, seed=0):
    idx = _select_hvg(Xtr, k)
    mu, sd = _zscore_fit(Xtr[:, idx])
    A = (Xtr[:, idx] - mu) / sd
    B = (Xte[:, idx] - mu) / sd
    clf = _logreg(seed)
    clf.fit(A, ytr)
    P = clf.predict_proba(B)
    return P, clf.classes_


def _aps_scores(P, y_idx=None):
    """Adaptive prediction set scores.  Returns (scores_all, scores_true).

    `y_idx` are integer class indices into the columns of `P` (-1 = label not in model).
    """
    order = np.argsort(-P, axis=1)
    cum = np.cumsum(np.take_along_axis(P, order, axis=1), axis=1)
    scores = np.empty_like(P)
    np.put_along_axis(scores, order, cum, axis=1)
    if y_idx is None:
        return scores, None
    y_idx = np.asarray(y_idx)
    ok = y_idx >= 0
    s_true = np.full(len(y_idx), np.nan)
    s_true[ok] = scores[np.where(ok)[0], y_idx[ok]]
    return scores, s_true


def aps_sets(P, tau, y_idx=None):
    scores, s_true = _aps_scores(P, y_idx)
    sets = scores <= tau
    # 至少保留 argmax，避免空集
    for i in range(sets.shape[0]):
        if not sets[i].any():
            sets[i, int(np.argmax(P[i]))] = True
    return sets, s_true


def _label_index(labels, classes):
    m = {c: i for i, c in enumerate(classes)}
    return np.array([m.get(v, -1) for v in labels], dtype=int)


def _tau(scores, alpha):
    n = len(scores)
    if n == 0:
        return np.inf
    q = min(1.0, np.ceil((n + 1) * (1 - alpha)) / n)
    return float(np.quantile(scores, q, method="higher"))


def conformal_cv(X, y, groups, n_splits=5, alpha=0.10, n_hvg=2000,
                 calib_frac=1 / 3, seed=0):
    """Donor-blocked cross-validation with conformal abstention.

    Parameters
    ----------
    X : (n_samples, n_genes) array
    y : (n_samples,) labels (strings)
    groups : (n_samples,) donor ids

    Returns
    -------
    dict with "samples" (per-sample records) and the summary keys used by
    `summarise`.
    """
    from sklearn.model_selection import GroupKFold

    y = np.asarray(y).astype(str)
    groups = np.asarray(groups).astype(str)
    uy = np.unique(y)
    rng = np.random.default_rng(seed)
    gkf = GroupKFold(n_splits=n_splits)
    recs = []
    for fold, (tr, te) in enumerate(gkf.split(X, y, groups)):
        donors_tr = np.unique(groups[tr])
        perm = rng.permutation(donors_tr)
        n_cal = max(1, int(round(calib_frac * len(donors_tr))))
        cal_donors = set(perm[:n_cal])
        cal = tr[np.isin(groups[tr], list(cal_donors))]
        prop = tr[~np.isin(groups[tr], list(cal_donors))]
        if len(np.unique(y[prop])) < 2 or len(cal) < 2:
            continue
        # 一次拟合，同时预测 calib 与 test（避免重复训练）
        P_all, cls = _fit_predict(X[prop], y[prop], np.vstack([X[cal], X[te]]), n_hvg, seed)
        Pc, Pt = P_all[:len(cal)], P_all[len(cal):]
        yi_cal = _label_index(y[cal], cls)
        _, s_true = _aps_scores(Pc, yi_cal)
        seen = yi_cal >= 0
        tau = _tau(s_true[seen], alpha)
        yi_te = _label_index(y[te], cls)
        sets, _ = aps_sets(Pt, tau, yi_te)
        in_set = np.array([sets[i, yi_te[i]] if yi_te[i] >= 0 else False
                           for i in range(len(te))])
        top1 = cls[np.argmax(Pt, axis=1)]
        for j, i in enumerate(te):
            recs.append({"sample_idx": int(i), "fold": fold, "donor": groups[i],
                         "y": y[i], "top1": top1[j],
                         "maxp": float(Pt[j].max()),
                         "set_size": int(sets[j].sum()),
                         "covered": bool(in_set[j]),
                         "in_model": bool(yi_te[j] >= 0),
                         "tau": tau})
    df = pd.DataFrame(recs)
    return {"samples": df,
            "alpha": alpha, "n_splits": n_splits, "n_hvg": n_hvg}


def summarise(res, chance=None):
    df = res["samples"]
    ok = df[df["in_model"]]
    n = len(ok)
    if n == 0:
        return {"n": 0}
    singleton = ok[ok["set_size"] == 1]
    out = {
        "n": int(n),
        "top1": float((ok["top1"] == ok["y"]).mean()),
        "coverage": float(ok["covered"].mean()),
        "mean_set_size": float(ok["set_size"].mean()),
        "abstain_rate": float((ok["set_size"] > 1).mean()),
        "selective_n": int(len(singleton)),
        "selective_accuracy": float((singleton["top1"] == singleton["y"]).mean()) if len(singleton) else float("nan"),
        "alpha": res["alpha"],
        "n_hvg": res["n_hvg"],
        "n_classes": int(ok["y"].nunique()),
    }
    if chance is not None:
        out["chance"] = float(chance)
        out["lift"] = out["top1"] - float(chance)
    return out


def leave_group_out(X, y, groups, holdout_value, alpha=0.10, n_hvg=2000, seed=0,
                    calib_frac=1 / 3, calib_groups=None):
    """Train on every group except `holdout_value`, test on it (cross-cohort transfer).

    `groups` is the thing being held out (e.g. brain bank).  `calib_groups` is the
    blocking unit for the calibration split and should normally be the donor, so that
    the calibration set is not a whole held-out-like batch.
    """
    y = np.asarray(y).astype(str)
    groups = np.asarray(groups).astype(str)
    cg = groups if calib_groups is None else np.asarray(calib_groups).astype(str)
    te = np.where(groups == str(holdout_value))[0]
    tr = np.where(groups != str(holdout_value))[0]
    if len(te) == 0 or len(tr) == 0:
        raise ValueError("holdout group %r has %d samples" % (holdout_value, len(te)))
    rng = np.random.default_rng(seed)
    donors = np.unique(cg[tr])
    perm = rng.permutation(donors)
    n_cal = max(1, int(round(calib_frac * len(donors))))
    cal_d = set(perm[:n_cal])
    cal = tr[np.isin(cg[tr], list(cal_d))]
    prop = tr[~np.isin(cg[tr], list(cal_d))]
    if len(prop) < 3 or len(cal) < 2:
        raise ValueError("holdout %r leaves too few training/calibration samples (%d/%d)"
                         % (holdout_value, len(prop), len(cal)))
    Pc, cls = _fit_predict(X[prop], y[prop], X[cal], n_hvg, seed)
    yi_cal = _label_index(y[cal], cls)
    _, s_true = _aps_scores(Pc, yi_cal)
    seen = yi_cal >= 0
    tau = _tau(s_true[seen], alpha)
    Pt, _ = _fit_predict(X[prop], y[prop], X[te], n_hvg, seed)
    yi_te = _label_index(y[te], cls)
    sets, _ = aps_sets(Pt, tau, yi_te)
    in_set = np.array([sets[i, yi_te[i]] if yi_te[i] >= 0 else False
                       for i in range(len(te))])
    top1 = cls[np.argmax(Pt, axis=1)]
    df = pd.DataFrame({"donor": groups[te], "y": y[te], "top1": top1,
                       "set_size": sets.sum(axis=1), "covered": in_set,
                       "in_model": yi_te >= 0})
    return {"samples": df, "alpha": alpha, "n_hvg": n_hvg,
            "holdout": str(holdout_value), "tau": tau}


def permutation_null(X, y, groups, n_perm=100, n_splits=5, n_hvg=2000, seed=0):
    """Top-1 accuracy when labels are permuted across samples (donor blocks kept)."""
    from sklearn.model_selection import GroupKFold
    y = np.asarray(y).astype(str)
    groups = np.asarray(groups).astype(str)
    rng = np.random.default_rng(seed)
    gkf = GroupKFold(n_splits=n_splits)
    folds = list(gkf.split(X, y, groups))
    accs = []
    for b in range(n_perm):
        yp = rng.permutation(y)
        hits, tot = 0, 0
        for tr, te in folds:
            if len(np.unique(yp[tr])) < 2:
                continue
            P, cls = _fit_predict(X[tr], yp[tr], X[te], n_hvg, seed)
            top = cls[np.argmax(P, axis=1)]
            hits += int((top == yp[te]).sum())
            tot += len(te)
        accs.append(hits / max(tot, 1))
    return np.array(accs)


def load_matrix(path):
    """Read a samples x genes TSV(.gz) with a `sample` column."""
    df = pd.read_csv(path, sep="\t")
    if "sample" not in df.columns:
        raise ValueError("%s: first column must be named 'sample'" % path)
    X = df.drop(columns=["sample"]).to_numpy(dtype=float)
    return df["sample"].astype(str).to_numpy(), X, list(df.columns[1:])


def format_table(rows):
    tab = pd.DataFrame(rows)
    cols = [c for c in ["label", "n", "n_classes", "top1", "chance", "lift", "perm_p",
                        "coverage", "mean_set_size", "abstain_rate",
                        "selective_n", "selective_accuracy", "note"] if c in tab.columns]
    return tab[cols]


def _chance(y):
    v = pd.Series(np.asarray(y).astype(str)).value_counts(normalize=True)
    return float(v.iloc[0]) if len(v) else float("nan")


def selective_curve(res, levels=(0.1, 0.25, 0.5, 0.75, 0.9, 1.0)):
    """Accuracy among the most confident samples, as a function of coverage.

    This is the answer to "if the model only answers when it is confident, how often
    is it right?" -- independent of any single alpha.
    """
    df = res["samples"]
    df = df[df["in_model"]].sort_values("maxp", ascending=False)
    n = len(df)
    rows = []
    for c in levels:
        k = max(1, int(round(c * n)))
        sub = df.iloc[:k]
        rows.append({"coverage": round(k / n, 3), "n": k,
                     "accuracy": float((sub["top1"] == sub["y"]).mean())})
    return pd.DataFrame(rows)


def confusion(res):
    df = res["samples"]
    df = df[df["in_model"]]
    return pd.crosstab(df["y"], df["top1"])


def _align(matrix_path, design_path, sample_col="sample", donor_col="donor",
           label_col="stage"):
    samp, X, genes = load_matrix(matrix_path)
    des = pd.read_csv(design_path, sep="\t") if design_path.endswith(".tsv") else pd.read_csv(design_path)
    for c in (sample_col, donor_col, label_col):
        if c not in des.columns:
            raise ValueError("design table needs a %r column (has: %s)"
                             % (c, ", ".join(map(str, des.columns))))
    des[sample_col] = des[sample_col].astype(str)
    m = {s: i for i, s in enumerate(samp)}
    keep = [j for j, s in enumerate(des[sample_col]) if s in m]
    if len(keep) < len(des):
        missing = [des[sample_col].iloc[j] for j in range(len(des)) if des[sample_col].iloc[j] not in m]
        print("warning: %d design rows have no matrix column, dropped: %s"
              % (len(missing), ", ".join(missing[:5])), file=sys.stderr)
    des = des.iloc[keep].reset_index(drop=True)
    X = X[[m[s] for s in des[sample_col]]]
    ok = des[label_col].notna()
    if not ok.all():
        print("warning: %d rows have no %s label, dropped" % (int((~ok).sum()), label_col),
              file=sys.stderr)
    return des[ok].reset_index(drop=True), X[ok.to_numpy()], genes


def cli_transfer(a):
    des, X, genes = _align(a.matrix, a.design, a.sample_col, a.donor_col, a.label)
    if getattr(a, "only", None):
        want = {s.strip() for s in a.only.split(",") if s.strip()}
        m = des[a.label].astype(str).isin(want).to_numpy()
        if m.sum() < 4:
            print("error: --only matched only %d samples" % int(m.sum()), file=sys.stderr)
            return 2
        des, X = des[m].reset_index(drop=True), X[m]
    y = des[a.label].astype(str).to_numpy()
    g = des[a.donor_col].astype(str).to_numpy()
    print("matrix : %d samples x %d genes" % X.shape)
    print("label  : %s (%d classes) ; %d donors ; alpha=%.2f"
          % (a.label, len(np.unique(y)), len(np.unique(g)), a.alpha))

    res = conformal_cv(X, y, g, n_splits=a.n_splits, alpha=a.alpha, n_hvg=a.n_hvg, seed=a.seed)
    s = summarise(res, chance=_chance(y))
    null = permutation_null(X, y, g, n_perm=a.n_perm, n_splits=a.n_splits,
                            n_hvg=a.n_hvg, seed=a.seed) if a.n_perm > 0 else np.array([])
    s["perm_p"] = float((1 + (null >= s["top1"]).sum()) / (1 + len(null))) if len(null) else None
    s["perm_mean"] = float(null.mean()) if len(null) else None
    s["label"] = a.label

    print("")
    print("top-1 accuracy %6.3f   chance %6.3f   lift %+6.3f   perm p %.3f (null mean %.3f)"
          % (s["top1"], s["chance"], s["lift"], s["perm_p"], s["perm_mean"]))
    print("conformal      coverage %6.3f (target %.2f)   mean set %.2f   abstain %.3f"
          % (s["coverage"], 1 - a.alpha, s["mean_set_size"], s["abstain_rate"]))
    print("answered       %d/%d samples, accuracy %.3f"
          % (s["selective_n"], s["n"], s["selective_accuracy"]))
    if s["perm_p"] is not None and s["perm_p"] > 0.05:
        print("verdict        no transferable signal for %r (accuracy indistinguishable "
              "from permuted labels)" % a.label)
    else:
        print("verdict        %r carries transferable signal" % a.label)

    rows = [s]
    if a.holdout_col:
        if a.holdout_col not in des.columns:
            print("error: --holdout-col %r not in design table" % a.holdout_col, file=sys.stderr)
            return 2
        print("")
        print("leave-one-group-out transfer on %r:" % a.holdout_col)
        for level in pd.unique(des[a.holdout_col].astype(str)):
            try:
                r = leave_group_out(X, y, des[a.holdout_col].astype(str).to_numpy(), level,
                                    alpha=a.alpha, n_hvg=a.n_hvg, seed=a.seed,
                                    calib_groups=g)
            except ValueError as e:
                print("  %-16s skipped (%s)" % (level, e))
                continue
            ss = summarise(r, chance=_chance(r["samples"]["y"]))
            ss.update({"label": "%s [%s=%s]" % (a.label, a.holdout_col, level),
                       "note": "holdout", "perm_p": None})
            rows.append(ss)
            print("  %-16s n=%-3d top1=%.3f chance=%.3f abstain=%.2f answered=%d"
                  % (level, ss["n"], ss["top1"], ss["chance"], ss["abstain_rate"],
                     ss["selective_n"]))

    tab = format_table(rows)
    print("")
    print(tab.to_string(index=False, float_format=lambda v: "%.3f" % v))
    if a.json:
        import json
        payload = {"summary": rows, "per_sample": res["samples"].to_dict(orient="records")}
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=1, default=str)
        print("wrote", a.json)
    if a.out_pred:
        res["samples"].assign(sample=des["sample"].astype(str).to_numpy()[res["samples"]["sample_idx"]]) \
            .to_csv(a.out_pred, sep="\t", index=False, encoding="utf-8-sig")
        print("wrote", a.out_pred)
    return 0

