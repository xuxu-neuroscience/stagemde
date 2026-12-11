# -*- coding: utf-8 -*-
"""Tests for stagemde: design parsing, MDE sanity, conformal behaviour.

Run with `pytest -q` from the repository root, or `python -m pytest tests`.
"""
import os

import numpy as np
import pandas as pd
import pytest

import stagemde
from stagemde.core import analytic_mde, design_info, mde, read_design
from stagemde.transfer import (aps_sets, conformal_cv, leave_group_out,
                               permutation_null, selective_curve, summarise)

DESIGNS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "stagemde", "designs")


def test_version_is_set():
    assert isinstance(stagemde.__version__, str)
    assert stagemde.__version__.count(".") == 2


def test_design_parsing_nested():
    st, dn = read_design(os.path.join(DESIGNS, "macnair_wm.tsv"))
    info = design_info(st, dn)
    assert info["n"] == 92
    assert info["n_donor"] == 47
    assert info["n_stage"] == 6
    assert info["mode"] == "nested"
    assert info["df_stage"] == 4      # WM control is between donors -> not testable


def test_design_parsing_between():
    st, dn = read_design(os.path.join(DESIGNS, "gse277430_cortex_3stage.tsv"))
    info = design_info(st, dn)
    assert info["mode"] == "between"
    assert info["samples_per_donor"] == pytest.approx(1.0)
    assert info["cramers_v"] == pytest.approx(1.0)


def test_r2_threshold_matches_published():
    st, dn = read_design(os.path.join(DESIGNS, "macnair_wm.tsv"))
    ana = analytic_mde(st, dn)
    assert ana["r2_at_threshold"] == pytest.approx(0.2023, abs=2e-3)


def test_mde_is_ordered_and_feasible():
    st, dn = read_design(os.path.join(DESIGNS, "macnair_wm.tsv"))
    res = mde(st, dn, reps=12, B=25)
    assert res["detectable"] is True
    # MDE50 must sit below MDE80, and both inside (0, 1)
    if res.get("mde50") is not None:
        assert 0 < res["mde50"] <= res["mde80"] < 1


def test_mde_reports_unreachable_design():
    st, dn = read_design(os.path.join(DESIGNS, "gse231584_atac_binary.tsv"))
    res = mde(st, dn, reps=8, B=20)
    assert res["detectable"] is False
    assert res["peak_power"] < 0.8


def _synthetic(n=120, p=60, k=4, signal=True, seed=0):
    rng = np.random.default_rng(seed)
    y = np.array(["c%d" % i for i in rng.integers(0, k, n)])
    X = rng.normal(size=(n, p))
    if signal:
        for c in range(k):
            X[y == "c%d" % c, c * 2:(c + 1) * 2] += 3.0
    donors = np.array(["d%02d" % (i % max(6, n // 3)) for i in range(n)])
    return X, y, donors


def test_conformal_detects_signal():
    X, y, d = _synthetic(signal=True)
    res = conformal_cv(X, y, d, alpha=0.1, n_hvg=40)
    s = summarise(res)
    assert s["top1"] > 0.7
    assert s["mean_set_size"] <= 2.5
    assert s["coverage"] >= 0.6


def test_conformal_abstains_on_noise():
    X, y, d = _synthetic(signal=False, seed=3)
    res = conformal_cv(X, y, d, alpha=0.1, n_hvg=40)
    s = summarise(res)
    assert s["top1"] < 0.6                    # near 1/4
    assert s["mean_set_size"] > 2.0           # sets must widen when there is no signal


def test_aps_sets_never_empty():
    P = np.array([[0.7, 0.2, 0.1], [0.1, 0.1, 0.8]])
    sets, _ = aps_sets(P, tau=0.0)
    assert sets.sum(axis=1).min() == 1


def test_selective_curve_is_monotone_in_coverage():
    X, y, d = _synthetic(signal=True)
    res = conformal_cv(X, y, d, alpha=0.1, n_hvg=40)
    sc = selective_curve(res)
    assert sc["coverage"].is_monotonic_increasing
    assert sc["accuracy"].iloc[0] >= sc["accuracy"].iloc[-1] - 1e-9


def test_leave_group_out_runs():
    X, y, d = _synthetic(signal=True)
    banks = np.where(np.arange(len(y)) % 2 == 0, "A", "B")
    r = leave_group_out(X, y, banks, "A", alpha=0.1, n_hvg=40, calib_groups=d)
    s = summarise(r)
    assert s["n"] > 0
    assert 0 <= s["top1"] <= 1


def test_permutation_null_is_near_chance():
    X, y, d = _synthetic(signal=False, seed=5)
    null = permutation_null(X, y, d, n_perm=8, n_hvg=30)
    assert len(null) == 8
    assert null.mean() < 0.45
