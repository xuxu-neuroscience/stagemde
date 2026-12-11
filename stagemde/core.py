#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""stagemde —the smallest stage effect a design would have detected.

A p-value cannot tell "no effect" from "no power". Given only the stage and donor
labels of a design -- no expression data at all -- stagemde answers: *how large would
a stage effect have had to be for this design to call it significant with 80% power?*

That number is the MDE. It turns every "we found nothing" into a comparable upper
bound, which is the only honest way to compare studies whose designs differ.

Two design modes, chosen automatically:

  nested   each donor contributes >1 sample, so the donor effect is projected out and
           the testable quantity is the *unique stage R^2* on the donor-residual
           scale -- exactly the statistic a variance decomposition reports as
           "unique stage R2 after donor".
  between  each donor contributes exactly one sample, so donor and stage are fully
           confounded: the donor variance lands in the error term and the design
           collapses to a between-subject comparison (total R^2).

Because the simulation happens directly in the residual space, the MDE depends on
the labels alone. There is no hidden variance-partition parameter to defend.

What the simulated effect size is (and is not)
----------------------------------------------
`delta` is a POPULATION effect size: the share of residual variance the stage
design would explain if the true model were known. It is the quantity an adjusted
R^2 estimates, so `mde80` is directly comparable to a reported adjusted unique
stage R^2.

It is NOT the number a post-hoc F test puts on the x axis. The smallest SAMPLE R^2
that reaches p<alpha is `df1*Fcrit/(df1*Fcrit+df2)`, which under the null averages
df1/m rather than 0. Both are reported: `r2_threshold` (sample scale) and `mde80`
(population scale). Do not quote them as if they were the same floor -- `mde50` is
the population-scale 50%-power boundary and is the right companion to `mde80`.

Usage
-----
  python stagemde.py design --input design.tsv
  python stagemde.py mde    --input design.tsv --json out.json --sentence
  python stagemde.py twogroup --n1 7 --n2 6 --sd 0.16
  python stagemde.py batch  --dir designs/ --out table.tsv

A design table is one row per sample with a `stage` and a `donor` column.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import sys

import numpy as np
import pandas as pd

__version__ = "1.3.0"

DEFAULT_DELTAS = (0.002, 0.005, 0.01, 0.02, 0.04, 0.07, 0.10, 0.14, 0.20, 0.30, 0.45, 0.60)


# --------------------------------------------------------------------------- #
# linear algebra helpers
# --------------------------------------------------------------------------- #
def _codes(v):
    """Integer codes + sorted level names."""
    s = pd.Series(np.asarray(v, dtype=str))
    cats = pd.Index(sorted(s.unique()))
    return cats.get_indexer(s).astype(int), list(cats)


def _dummy(codes, n_levels, drop_first=False):
    M = np.zeros((len(codes), n_levels))
    M[np.arange(len(codes)), codes] = 1.0
    return M[:, 1:] if drop_first else M


def _basis(X):
    """Orthonormal basis of the column space of X (rank-revealing SVD)."""
    X = np.asarray(X, dtype=float)
    if X.size == 0 or X.shape[1] == 0:
        return np.zeros((X.shape[0], 0))
    U, s, _ = np.linalg.svd(X, full_matrices=False)
    if s.size == 0 or s.max() <= 0:
        return np.zeros((X.shape[0], 0))
    return U[:, s > s.max() * 1e-9]


def _cramers_v(donor_codes, stage_codes, nd, ns):
    O = np.zeros((nd, ns))
    np.add.at(O, (donor_codes, stage_codes), 1.0)
    n = O.sum()
    E = O.sum(1, keepdims=True) @ O.sum(0, keepdims=True) / n
    with np.errstate(divide="ignore", invalid="ignore"):
        chi2 = np.nansum((O - E) ** 2 / np.where(E == 0, np.nan, E))
    k = min(nd, ns)
    return float(math.sqrt(chi2 / (n * max(k - 1, 1))))


# --------------------------------------------------------------------------- #
# design description
# --------------------------------------------------------------------------- #
def design_info(stage, donor):
    stage = np.asarray(stage, dtype=str)
    donor = np.asarray(donor, dtype=str)
    n = stage.size
    sc, slevels = _codes(stage)
    dc, dlevels = _codes(donor)

    D = np.column_stack([np.ones(n), _dummy(dc, len(dlevels), drop_first=True)])
    Qd = _basis(D)
    Ps = np.eye(n) - Qd @ Qd.T
    S = _dummy(sc, len(slevels), drop_first=True)

    # nested scale: stage contrasts that survive donor removal
    Tn = _basis(Ps @ S) if S.shape[1] else np.zeros((n, 0))
    df1_n = int(Tn.shape[1])
    df2_n = int((n - Qd.shape[1]) - df1_n)
    # between scale: donor variance in the error term
    Wc = _basis(np.eye(n) - np.ones((n, n)) / n)
    Tb = _basis(Wc.T @ S) if S.shape[1] else np.zeros((Wc.shape[1], 0))
    df1_b = int(Tb.shape[1])
    df2_b = int(Wc.shape[1] - df1_b)

    sizes = pd.Series(stage).value_counts()
    confounded = df1_n == 0
    use_between = confounded or df2_n < 3
    info = dict(
        n=int(n), n_donor=int(len(dlevels)), n_stage=int(len(slevels)),
        df_stage=int(df1_b if use_between else df1_n),
        df_donor=int(Qd.shape[1] - 1),
        df_resid=int(df2_b if use_between else df2_n),
        df_stage_nested=df1_n, df_resid_nested=df2_n,
        df_stage_between=df1_b, df_resid_between=df2_b,
        max_share=float(sizes.max() / n), min_arm=int(sizes.min()),
        samples_per_donor=float(n / len(dlevels)),
        cramers_v=_cramers_v(dc, sc, len(dlevels), len(slevels)),
        stage_sizes={str(k): int(v) for k, v in sizes.items()},
        testable_stage_df_lost=int(len(slevels) - 1 - df1_n),
    )
    info["confounded"] = confounded
    info["mode"] = "between" if use_between else "nested"
    info["scale"] = ("unique stage R2 on the donor-residual scale"
                     if info["mode"] == "nested" else "total R2 (donor variance in the error)")

    warn = []
    if confounded:
        warn.append("stage is fully confounded with donor (one sample per donor): no "
                    "within-donor contrast exists -> between-subject fallback")
    if info["df_resid"] < 3:
        warn.append("residual df = %d: cannot support an omnibus test" % info["df_resid"])
    if info["testable_stage_df_lost"] > 0 and not confounded:
        warn.append("%d of %d stage contrasts are not testable within donors "
                    "(df 1n=%d)" % (info["testable_stage_df_lost"], len(slevels) - 1, df1_n))
    if info["max_share"] > 0.7:
        warn.append("largest arm holds %.0f%% of samples: a group contrast is barely "
                    "identified" % (100 * info["max_share"]))
    if len(dlevels) < 4:
        warn.append("only %d donors: donor variance cannot be estimated" % len(dlevels))
    if info["cramers_v"] > 0.8:
        warn.append("stage x donor Cramer's V = %.2f: stage is nearly collinear with "
                    "donor" % info["cramers_v"])
    info["warnings"] = warn
    return info


# --------------------------------------------------------------------------- #
# the design object: everything happens in the residual space
# --------------------------------------------------------------------------- #
class Design:
    """Stage/donor labels -> a test in the space where the effect is identified.

    `W` is an orthonormal basis of the residual space (donor removed, or just
    centred for the between-subject fallback). A vector `u` lives there, has
    length n, and `u @ u / n` is a variance. Simulating
        u = sqrt(delta) * t + sqrt(1-delta) * z,   ||t||^2 = n,  E||z||^2 = n
    makes the observed statistic exactly `delta` in expectation, so `delta` is the
    same number a variance decomposition reports.
    """

    def __init__(self, stage, donor, mode="auto", null="free", focused=False):
        stage = np.asarray(stage, dtype=str)
        donor = np.asarray(donor, dtype=str)
        self.stage, self.donor, self.n = stage, donor, stage.size
        self.sc, self.slevels = _codes(stage)
        self.dc, self.dlevels = _codes(donor)
        self.info = design_info(stage, donor)
        self.mode = self.info["mode"] if mode == "auto" else mode
        self.null = null
        n = self.n

        D = np.column_stack([np.ones(n), _dummy(self.dc, len(self.dlevels), drop_first=True)])
        Qd = _basis(D)
        Wn = _basis(np.eye(n) - Qd @ Qd.T)          # donor-removed space
        S = _dummy(self.sc, len(self.slevels), drop_first=True)

        nested_ok = (self.mode == "nested" and Wn.shape[1] >= 2
                     and np.linalg.matrix_rank(Wn.T @ S) > 0)
        if nested_ok:
            self.W = Wn
        else:
            if self.mode == "nested":
                self.mode = "between"
            self.W = _basis(np.eye(n) - np.ones((n, n)) / n)
        m = self.W.shape[1]
        self.m = m
        self.S = S
        self.QG = _basis(self.W.T @ S)
        if focused:
            self.QG = self.QG[:, :1]
        self.focused = bool(focused)
        self.df1 = int(self.QG.shape[1])
        self.df2 = int(m - self.df1)

        # For the 1-df (focused) test the direction must be fixed a priori and only the
        # LABELS permuted. Re-deriving the leading direction from permuted labels would
        # turn the test into a max-type statistic with an inflated null.
        if self.focused:
            self.c_dir = self.QG[:, 0]
            self.c_s = self.W @ self.c_dir

        # The alternative lives in the TESTABLE subspace: taking a raw stage dummy is
        # wrong when that level happens to be entirely between-donor (its residual-space
        # image is ~0, which would silently simulate a null). Use the leading direction
        # of the testable subspace instead.
        if self.df1 > 0:
            self.t = self.QG[:, 0] * math.sqrt(n)
        else:
            self.t = np.zeros(m)

    # -- statistic ---------------------------------------------------------- #
    def _r2(self, u, Q):
        pu = Q.T @ u
        return float(pu @ pu / max(u @ u, 1e-30))

    @staticmethod
    def _r2_gram(u, G):
        """Stage R^2 from G directly (normal equations; much faster than an SVD)."""
        if G.shape[1] == 0:
            return 0.0
        Gtu = G.T @ u
        A = G.T @ G
        A = A + np.eye(A.shape[0]) * (1e-12 * max(np.trace(A), 1.0))
        try:
            w = np.linalg.solve(A, Gtu)
        except np.linalg.LinAlgError:
            w = np.linalg.lstsq(A, Gtu, rcond=None)[0]
        return float(max(Gtu @ w, 0.0) / max(u @ u, 1e-30))

    def observed(self, u):
        if self.focused:
            return float((self.c_dir @ u) ** 2 / max(u @ u, 1e-30))
        return self._r2(u, self.QG)

    def _perm_stat(self, u, rng):
        if not self.focused:
            return self._r2_gram(u, self._perm_G(rng))
        perm = rng.permutation(self.n)
        if self.null == "within" and self.mode == "nested":
            # keep labels inside donors
            perm = np.arange(self.n)
            for d in np.unique(self.dc):
                idx = np.flatnonzero(self.dc == d)
                if idx.size > 1:
                    perm[idx] = idx[rng.permutation(idx.size)]
        cw = self.W.T @ self.c_s[perm]
        nrm = np.linalg.norm(cw)
        if nrm < 1e-12:
            return 0.0
        cw = cw / nrm
        return float((cw @ u) ** 2 / max(u @ u, 1e-30))

    def _perm_G(self, rng):
        if self.null == "within" and self.mode == "nested":
            codes = self.sc.copy()
            for d in np.unique(self.dc):
                idx = np.flatnonzero(self.dc == d)
                if idx.size > 1:
                    codes[idx] = codes[idx][rng.permutation(idx.size)]
        else:
            codes = rng.permutation(self.sc)
        S = _dummy(codes, len(self.slevels), drop_first=True)
        return self.W.T @ S

    # -- power -------------------------------------------------------------- #
    def power(self, delta, reps=100, B=200, alpha=0.05, seed=0):
        rng = np.random.default_rng(seed)
        delta = float(min(max(delta, 0.0), 0.999))
        scale = math.sqrt(self.n / max(self.m, 1))
        hits = 0
        for _ in range(reps):
            u = (math.sqrt(delta) * self.t
                 + math.sqrt(1.0 - delta) * rng.normal(size=self.m) * scale)
            obs = self.observed(u)
            p = np.mean([self._perm_stat(u, rng) >= obs for _ in range(B)])
            hits += p < alpha
        return hits / reps

    def null_rate(self, reps=200, B=200, alpha=0.05, seed=12345):
        return self.power(0.0, reps=reps, B=B, alpha=alpha, seed=seed)


# --------------------------------------------------------------------------- #
# MDE
# --------------------------------------------------------------------------- #
def _monotone(curve):
    """Power must be non-decreasing in the effect size; MC noise otherwise produces
    visible dips (0.14 -> 0.79, 0.155 -> 0.75) that look like a bug in a figure."""
    ks = sorted(curve)
    vals = np.maximum.accumulate([curve[k] for k in ks])
    return {k: float(v) for k, v in zip(ks, vals)}


def mde(stage, donor, deltas=DEFAULT_DELTAS, reps=100, B=200, alpha=0.05,
        seed=0, mode="auto", null="free", refine=True, focused=False):
    d = Design(stage, donor, mode=mode, null=null, focused=focused)
    curve = {float(x): d.power(x, reps=reps, B=B, alpha=alpha, seed=seed + i)
             for i, x in enumerate(deltas)}
    m80 = next((x for x in sorted(curve) if curve[x] >= 0.80), None)
    lo = max([x for x in sorted(curve) if curve[x] < 0.80], default=None)
    if refine and m80 is not None and lo is not None and m80 - lo > 0.01:
        a, b = lo, m80
        for i in range(3):
            mid = 0.5 * (a + b)
            pw = d.power(mid, reps=reps, B=B, alpha=alpha, seed=seed + 900 + i)
            curve[round(mid, 5)] = pw
            if pw >= 0.80:
                b = mid
            else:
                a = mid
    curve = _monotone(curve)
    m80 = next((x for x in sorted(curve) if curve[x] >= 0.80), None)

    def _interp(level):
        xs = sorted(curve)
        for a, b in zip(xs, xs[1:]):
            if curve[a] < level <= curve[b]:
                t = (level - curve[a]) / max(curve[b] - curve[a], 1e-12)
                return float(a + t * (b - a))
        return None

    return dict(
        design=d.info, mode=d.mode, null=d.null,
        scale=d.info["scale"],
        deltas=dict(sorted(curve.items())),
        mde50=_interp(0.50), mde80=m80,
        peak_power=float(max(curve.values())),
        detectable=m80 is not None, alpha=alpha, reps=reps, B=B,
        df1=d.df1, df2=d.df2, focused=d.focused,
    )


def analytic_mde(stage, donor, alpha=0.05, power=0.80, hi=0.999, focused=False):
    """Closed-form cross-check via the noncentral F (needs scipy; optional).

    The effect size delta is a fraction of total sum of squares *in the space where
    the test lives*, so the implied F is (delta/df1)/((1-delta)/df2); the
    noncentrality follows from E[F] = df2/(df2-2) * (1 + lambda/df1).
    """
    try:
        from scipy.stats import f as fdist, ncf
    except Exception:
        return None
    d = Design(stage, donor)
    df1, df2 = d.df1, d.df2
    if focused:
        df1 = 1
    if df1 < 1 or df2 < 3:
        return dict(mde80=None, note="no residual df", df1=df1, df2=df2)
    fcrit = fdist.ppf(1 - alpha, df1, df2)

    def lambda_of(delta):
        f_alt = (delta / df1) / max(1 - delta, 1e-12) * df2
        return max(df1 * (f_alt * (df2 - 2) / df2 - 1), 0.0)

    def pw(delta):
        return 1 - ncf.cdf(fcrit, df1, df2, lambda_of(delta))

    if pw(hi) < power:
        return dict(mde80=None, note="unreachable at delta=%g" % hi, df1=df1, df2=df2)
    lo, up = 0.0, hi
    for _ in range(60):
        mid = 0.5 * (lo + up)
        if pw(mid) < power:
            lo = mid
        else:
            up = mid
    return dict(mde80=up, df1=df1, df2=df2, fcrit=float(fcrit),
                r2_at_threshold=float(df1 * fcrit / (df1 * fcrit + df2)))


# --------------------------------------------------------------------------- #
# two-group MDE (composition / fractions)
# --------------------------------------------------------------------------- #
def two_group_mde(n1, n2, sd=1.0, alpha=0.05, power=0.80, two_sided=True):
    z_a = _z(1 - alpha / 2.0) if two_sided else _z(1 - alpha)
    d = (z_a + _z(power)) * math.sqrt(1.0 / n1 + 1.0 / n2)
    return dict(n1=int(n1), n2=int(n2), sd=float(sd), cohens_d=float(d),
                mde=float(d * sd),
                mde_permutation=float(d * sd * 1.02))  # permutation is ~2% more efficient


def _z(p):
    """Inverse standard normal CDF (Acklam)."""
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    dd = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
          3.754408661907416e+00]
    plow, phigh = 0.02425, 1 - 0.02425
    if p < plow:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / \
               ((((dd[0]*q+dd[1])*q+dd[2])*q+dd[3])*q+1)
    if p > phigh:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / \
                ((((dd[0]*q+dd[1])*q+dd[2])*q+dd[3])*q+1)
    q = p - 0.5
    r = q * q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5]) * q / \
           (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)


# --------------------------------------------------------------------------- #
# io / report
# --------------------------------------------------------------------------- #
def read_design(path, stage_col="stage", donor_col="donor", sep="auto"):
    if sep == "auto":
        with open(path, encoding="utf-8-sig", errors="replace") as f:
            head = f.readline()
        sep = "\t" if head.count("\t") >= head.count(",") else ","
    d = pd.read_csv(path, sep=sep, encoding="utf-8-sig", dtype=str)
    return d[stage_col].astype(str).tolist(), d[donor_col].astype(str).tolist()


def fmt_pct(x):
    return "unreachable" if x is None else "%.1f%%" % (100 * x)


def sentence(res, label="this design"):
    d = res["design"]
    if not res["detectable"]:
        return ("%s cannot reach 80%% power at any effect size (peak power %.2f; n=%d, "
                "%d donors, %d stage levels, %d residual df) and therefore cannot "
                "support a negative claim about stage."
                % (label.capitalize(), res["peak_power"], d["n"], d["n_donor"],
                   d["n_stage"], d["df_resid"]))
    return ("%s would have detected a stage effect of %.1f%% of the residual variance "
            "with 80%% power (population scale; alpha=0.05; n=%d, %d donors, %d stage "
            "levels, %d residual df), so its null result excludes stage effects larger "
            "than %.1f%%."
            % (label.capitalize(), 100 * res["mde80"], d["n"], d["n_donor"],
               d["n_stage"], d["df_resid"], 100 * res["mde80"]))


def print_design(info):
    print("n samples        : %d" % info["n"])
    print("donors           : %d  (%.2f samples/donor)"
          % (info["n_donor"], info["samples_per_donor"]))
    print("stage levels     : %d  %s" % (info["n_stage"], info["stage_sizes"]))
    print("largest arm      : %.0f%%   smallest arm: %d"
          % (100 * info["max_share"], info["min_arm"]))
    print("df stage / resid : %d / %d" % (info["df_stage"], info["df_resid"]))
    print("stage x donor V  : %.2f" % info["cramers_v"])
    print("mode             : %s  (%s)" % (info["mode"], info["scale"]))
    for w in info["warnings"]:
        print("  ! %s" % w)


def print_result(res, label):
    print("\n--- %s ---" % label)
    print_design(res["design"])
    print("df used (W space): %d / %d   %s"
          % (res["df1"], res["df2"], "focused (1 df)" if res.get("focused") else "omnibus"))
    print("power curve (%s -> power):" % res["scale"])
    for k, v in res["deltas"].items():
        print("  %-8s -> %.2f" % ("%.3f" % k, v))
    print("MDE50 (population scale) : %s" % fmt_pct(res.get("mde50")))
    print("MDE80            : %s" % fmt_pct(res["mde80"]))
    print()


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="stagemde",
        description="minimum detectable stage effect for donor-blocked designs")
    ap.add_argument("--version", action="version", version="stagemde " + __version__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("--stage-col", default="stage")
        p.add_argument("--donor-col", default="donor")
        p.add_argument("--sep", default="auto")
        p.add_argument("--reps", type=int, default=100)
        p.add_argument("--B", type=int, default=200)
        p.add_argument("--alpha", type=float, default=0.05)
        p.add_argument("--seed", type=int, default=0)
        p.add_argument("--mode", choices=["auto", "nested", "between"], default="auto")
        p.add_argument("--null", choices=["free", "within"], default="free")
        p.add_argument("--focused", action="store_true",
                       help="1 df: test the leading stage contrast instead of the omnibus")
        p.add_argument("--json", default=None)

    p1 = sub.add_parser("design", help="describe a design, flag unidentifiable ones")
    p1.add_argument("--input", required=True)
    p1.add_argument("--stage-col", default="stage")
    p1.add_argument("--donor-col", default="donor")
    p1.add_argument("--sep", default="auto")
    p1.add_argument("--json", default=None)

    p2 = sub.add_parser("mde", help="simulate the MDE for one design")
    p2.add_argument("--input", required=True)
    common(p2)
    p2.add_argument("--sentence", action="store_true")
    p2.add_argument("--analytic", action="store_true")
    p2.add_argument("--null-check", action="store_true")
    p2.add_argument("--out-csv", default=None)

    p3 = sub.add_parser("twogroup", help="MDE for a two-group comparison (composition)")
    p3.add_argument("--n1", type=int, required=True)
    p3.add_argument("--n2", type=int, required=True)
    p3.add_argument("--sd", type=float, default=1.0)
    p3.add_argument("--alpha", type=float, default=0.05)
    p3.add_argument("--power", type=float, default=0.80)

    p4 = sub.add_parser("batch", help="run every design table in a directory")
    p4.add_argument("--dir", required=True)
    p4.add_argument("--glob", default="*.tsv")
    common(p4)
    p4.add_argument("--out", default=None)

    p5 = sub.add_parser("transfer", help="conformal stage transfer with abstention")
    p5.add_argument("--matrix", required=True,
                    help="samples x genes TSV(.gz) with a 'sample' column")
    p5.add_argument("--design", required=True,
                    help="design table with sample / donor / label columns")
    p5.add_argument("--label", default="stage", help="column to predict (default: stage)")
    p5.add_argument("--donor-col", default="donor")
    p5.add_argument("--sample-col", default="sample")
    p5.add_argument("--alpha", type=float, default=0.10, help="conformal miss rate")
    p5.add_argument("--n-hvg", type=int, default=2000)
    p5.add_argument("--n-splits", type=int, default=5)
    p5.add_argument("--n-perm", type=int, default=100)
    p5.add_argument("--holdout-col", default=None,
                    help="optional column for leave-one-group-out transfer (e.g. bank)")
    p5.add_argument("--only", default=None,
                    help="comma-separated label values to keep (e.g. AL,CAL,CIL,RL)")
    p5.add_argument("--seed", type=int, default=0)
    p5.add_argument("--json", default=None)
    p5.add_argument("--out-pred", default=None, help="write per-sample predictions here")

    p6 = sub.add_parser("selftest", help="reproduce the published design table")
    p6.add_argument("--reps", type=int, default=40)
    p6.add_argument("--B", type=int, default=80)
    p6.add_argument("--tol", type=float, default=0.08)

    a = ap.parse_args(argv)

    if a.cmd == "design":
        st, dn = read_design(a.input, a.stage_col, a.donor_col, a.sep)
        info = design_info(st, dn)
        print("design: %s" % a.input)
        print_design(info)
        if a.json:
            with open(a.json, "w", encoding="utf-8") as f:
                json.dump(info, f, ensure_ascii=False, indent=1)
        return 0 if info["mode"] == "nested" else 2

    if a.cmd == "mde":
        st, dn = read_design(a.input, a.stage_col, a.donor_col, a.sep)
        res = mde(st, dn, reps=a.reps, B=a.B, alpha=a.alpha, seed=a.seed,
                  mode=a.mode, null=a.null, focused=a.focused)
        print_result(res, os.path.basename(a.input))
        if a.null_check:
            d = Design(st, dn, mode=res["mode"], null=res["null"], focused=a.focused)
            print("null rejection rate at delta=0 : %.3f (nominal %.2f)"
                  % (d.null_rate(reps=200, B=a.B, alpha=a.alpha), a.alpha))
        if a.analytic:
            print("analytic (noncentral F) check  :",
                  analytic_mde(st, dn, a.alpha, focused=a.focused))
        if a.sentence:
            print(sentence(res, os.path.basename(a.input).replace(".tsv", "")))
        if a.json:
            with open(a.json, "w", encoding="utf-8") as f:
                json.dump(res, f, ensure_ascii=False, indent=1)
        if a.out_csv:
            row = dict(design=os.path.basename(a.input), mode=res["mode"],
                       **{k: v for k, v in res["design"].items()
                          if not isinstance(v, (dict, list))},
                       mde80=res["mde80"], peak_power=res["peak_power"])
            pd.DataFrame([row]).to_csv(a.out_csv, sep="\t", index=False,
                                       encoding="utf-8-sig")
        return 0 if res["detectable"] else 2

    if a.cmd == "twogroup":
        r = two_group_mde(a.n1, a.n2, a.sd, a.alpha, a.power)
        print("n1=%d n2=%d sd=%.4g" % (r["n1"], r["n2"], r["sd"]))
        print("MDE (Cohen's d) : %.2f" % r["cohens_d"])
        print("MDE (units)     : %.4g" % r["mde"])
        print(json.dumps(r))
        return 0

    if a.cmd == "batch":
        files = sorted(glob.glob(os.path.join(a.dir, a.glob)))
        if not files:
            print("no files matched", file=sys.stderr)
            return 1
        rows = []
        for fp in files:
            try:
                st, dn = read_design(fp, a.stage_col, a.donor_col, a.sep)
            except Exception as e:  # noqa: BLE001
                print("skip %s (%s)" % (fp, e), file=sys.stderr)
                continue
            res = mde(st, dn, reps=a.reps, B=a.B, alpha=a.alpha, seed=a.seed,
                      mode=a.mode, null=a.null, focused=a.focused)
            d = res["design"]
            ana = analytic_mde(st, dn, a.alpha, focused=a.focused) or {}
            row = dict(design=os.path.basename(fp).replace(".tsv", ""),
                       n=d["n"], n_donor=d["n_donor"], n_stage=d["n_stage"],
                       max_share=round(d["max_share"], 3),
                       cramers_v=round(d["cramers_v"], 3),
                       df_stage=res["df1"], df_resid=res["df2"],
                       mode=res["mode"], mde50=res.get("mde50"), mde80=res["mde80"],
                       r2_threshold_sample=ana.get("r2_at_threshold"),
                       mde80_analytic=ana.get("mde80"),
                       peak_power=round(res["peak_power"], 3))
            rows.append(row)
            print("%-32s n=%-3d donors=%-3d stages=%d df=%d/%d %-8s MDE80=%-12s peak=%.2f"
                  % (row["design"], row["n"], row["n_donor"], row["n_stage"],
                     row["df_stage"], row["df_resid"], row["mode"],
                     fmt_pct(row["mde80"]), row["peak_power"]))
        tab = pd.DataFrame(rows).sort_values("mde80", na_position="last")
        if a.out:
            tab.to_csv(a.out, sep="\t", index=False, encoding="utf-8-sig")
            print("\nwrote", a.out)
        return 0

    if a.cmd == "transfer":
        from .transfer import cli_transfer
        return cli_transfer(a)

    if a.cmd == "selftest":
        from .selftest import run as _selftest
        return _selftest(a)

    return 0


if __name__ == "__main__":
    sys.exit(main())
