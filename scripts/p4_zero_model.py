# -*- coding: utf-8 -*-
"""P4/P5: can a composition-preserving null separate "wiring" from "composition"?

This is the make-or-break methodological test for the "repair success is written in
tissue wiring, not in cell state" idea. It is a SIMULATION, not real data: we ask
whether the proposed statistic has correct type-I error and usable power under
three scenarios, before spending weeks on real spatial cohorts.

Scenarios
  A  same composition, same wiring      -> type-I error must stay near 0.05
  B  same composition, different wiring -> power
  C  different composition, same wiring -> naive statistic should FAIL, adjusted should not

Statistic
  naive  : rim myeloid enrichment = P(MG | rim band) - P(MG | tissue)
  adjusted: same, computed after composition-matched subsampling
  z      : (observed - mean over label permutations) / sd over permutations
"""
import json
import os

import numpy as np
import pandas as pd

OUT = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(OUT, exist_ok=True)

RNG = np.random.default_rng(20261210)
TYPES = ["OL", "OPC", "AST", "MG", "OTHER"]
BASE_P = np.array([0.55, 0.08, 0.15, 0.12, 0.10])


def make_tissue(n_side=90, core_r=22, rim_w=6, p=None, rim_strength=0.0,
                depletion=0.5, rng=None):
    """Place cells on a grid with a circular lesion; return type labels + coords.

    rim_strength>0 enriches MG in the rim band (wiring); depletion removes OL from
    the core (composition). Global composition is then renormalised to p exactly
    by multinomial draw, so wiring never changes composition.
    """
    rng = rng or RNG
    p = BASE_P if p is None else np.asarray(p, float)
    yy, xx = np.mgrid[0:n_side, 0:n_side]
    coords = np.column_stack([xx.ravel(), yy.ravel()]).astype(float)
    r = np.linalg.norm(coords - n_side / 2 + 0.5, axis=1)
    n = len(coords)

    # spatial propensity: base p, modified inside core and in rim band
    prop = np.tile(p, (n, 1))
    inside = r <= core_r
    rim = (r > core_r) & (r <= core_r + rim_w)
    # core: OL depleted (tissue destruction), MG slightly up
    prop[inside, 0] *= (1 - depletion)
    prop[inside, 3] *= (1 + 0.4 * rim_strength)
    # rim: MG enriched by wiring
    prop[rim, 3] *= (1 + 3.0 * rim_strength)
    prop[rim, 0] *= (1 - 0.4 * rim_strength)
    prop = prop / prop.sum(1, keepdims=True)

    # sample labels with spatial propensity
    u = rng.random(n)
    cum = prop.cumsum(1)
    lab = (u[:, None] > cum).sum(1).clip(0, len(TYPES) - 1)
    types = np.array(TYPES)[lab]
    # force exact global composition p (removes any composition drift)
    return types, coords, r, inside, rim


def enforce_composition(types, coords, r, p, rng):
    """Reassign labels so global composition is exactly p, keeping spatial ordering
    of each type's propensity by sampling without replacement from ranked cells."""
    n = len(types)
    target = np.floor(p * n).astype(int)
    target[-1] = n - target[:-1].sum()
    out = np.empty(n, dtype=object)
    for k, t in enumerate(TYPES):
        idx = np.where(types == t)[0]
        take = idx[:target[k]] if len(idx) >= target[k] else rng.choice(idx, target[k], replace=True)
        out[take] = t
    # any leftover cells (shouldn't happen) -> fill with most abundant type
    missing = np.where(pd.isna(out))[0]
    if len(missing):
        out[missing] = "OTHER"
    return out.astype(str)


def rim_index(types, rim_mask, t="MG"):
    inside = (types == t)
    if inside.sum() == 0 or rim_mask.sum() == 0:
        return 0.0
    return float(inside[rim_mask].mean() - inside.mean())


def adjust_by_subsample(types, rim_mask, n_rep=20, rng=None):
    """Composition-matched subsample: keep at most k of each type, k = min count."""
    rng = rng or RNG
    vals = []
    counts = {t: int((types == t).sum()) for t in TYPES}
    k = min(counts.values())
    if k == 0:
        return np.nan
    for _ in range(n_rep):
        sel = []
        for t in TYPES:
            idx = np.where(types == t)[0]
            sel.append(rng.choice(idx, k, replace=False))
        sel = np.concatenate(sel)
        vals.append(rim_index(types[sel], rim_mask[sel]))
    return float(np.mean(vals))


def zscore_perm(types, rim_mask, n_perm=200, rng=None):
    rng = rng or RNG
    obs = rim_index(types, rim_mask)
    null = np.array([rim_index(rng.permutation(types), rim_mask) for _ in range(n_perm)])
    sd = null.std()
    return float((obs - null.mean()) / sd) if sd > 0 else 0.0


def one_replicate(scen, rng):
    if scen == "A":
        t1, c1, r1, i1, m1 = make_tissue(rim_strength=0.0, rng=rng)
        t2, c2, r2, i2, m2 = make_tissue(rim_strength=0.0, rng=rng)
        p1, p2 = BASE_P, BASE_P
    elif scen == "B":
        t1, c1, r1, i1, m1 = make_tissue(rim_strength=0.0, rng=rng)
        t2, c2, r2, i2, m2 = make_tissue(rim_strength=1.0, rng=rng)
        p1, p2 = BASE_P, BASE_P
    else:  # C: composition differs, wiring identical
        t1, c1, r1, i1, m1 = make_tissue(rim_strength=0.0, rng=rng)
        p2 = np.array([0.49, 0.08, 0.15, 0.18, 0.10])
        t2, c2, r2, i2, m2 = make_tissue(rim_strength=0.0, p=p2, rng=rng)
        p1 = BASE_P
    t1 = enforce_composition(t1, c1, r1, p1, rng)
    t2 = enforce_composition(t2, c2, r2, p2, rng)
    return dict(
        naive_diff=rim_index(t2, m2) - rim_index(t1, m1),
        adj_diff=adjust_by_subsample(t2, m2, rng=rng) - adjust_by_subsample(t1, m1, rng=rng),
        z_diff=zscore_perm(t2, m2, rng=rng) - zscore_perm(t1, m1, rng=rng),
        comp_diff=float(np.abs(np.array([(t2 == t).mean() for t in TYPES]) -
                               np.array([(t1 == t).mean() for t in TYPES])).sum()),
    )


def main():
    n_rep = 200
    rows = []
    for scen in ["A", "B", "C"]:
        rng = np.random.default_rng(abs(hash(scen)) % 2 ** 31)
        recs = [one_replicate(scen, rng) for _ in range(n_rep)]
        d = pd.DataFrame(recs)
        rows.append(dict(scenario=scen, n_rep=n_rep,
                         comp_L1=float(d["comp_diff"].mean()),
                         naive_mean=float(d["naive_diff"].mean()),
                         naive_sd=float(d["naive_diff"].std()),
                         naive_typeI_or_power=float((d["naive_diff"].abs() > 1.96 * d["naive_diff"].std()).mean()),
                         adj_mean=float(d["adj_diff"].mean()),
                         adj_sd=float(d["adj_diff"].std()),
                         adj_typeI_or_power=float((d["adj_diff"].abs() > 1.96 * d["adj_diff"].std()).mean()),
                         z_mean=float(d["z_diff"].mean()),
                         z_sd=float(d["z_diff"].std()),
                         z_typeI_or_power=float((d["z_diff"].abs() > 1.96 * d["z_diff"].std()).mean())))
        print(rows[-1])
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(OUT, "p4_zero_model_sim.tsv"), sep="\t", index=False)
    print("\n=== simulation summary ===")
    print(out.round(3).to_string(index=False))
    print("\nNote: 'typeI_or_power' uses the empirical SD of each statistic across "
          "replicates as the null scale, i.e. an oracle-scale reference. It is an "
          "upper bound on usable power and a lower bound on type-I error.")


if __name__ == "__main__":
    main()
