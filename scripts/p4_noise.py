# -*- coding: utf-8 -*-
"""P4b: noise sensitivity of the composition-normalised rim index.

The clean simulation showed the statistic is unbiased and fully powered. Real
spatial data is worse: sparse panels, segmentation error, mislabelled cells. Here
we degrade the best-case scenario and ask how much power survives.
"""
import os

import numpy as np
import pandas as pd

import p4_zero_model as Z

OUT = os.path.join(os.path.dirname(__file__), "..", "data")


def degrade(types, coords, r, inside, rim, keep=1.0, mislabel=0.0, rng=None):
    rng = rng or Z.RNG
    n = len(types)
    idx = np.arange(n)
    if keep < 1.0:
        idx = rng.choice(idx, int(n * keep), replace=False)
    t = types[idx].copy()
    if mislabel > 0:
        m = rng.random(len(t)) < mislabel
        t[m] = rng.choice(Z.TYPES, m.sum())
    return t, coords[idx], r[idx], inside[idx], rim[idx]


def main():
    rows = []
    for keep, mis in [(1.0, 0.0), (0.3, 0.0), (0.3, 0.10), (0.3, 0.20), (0.1, 0.10)]:
        rng = np.random.default_rng(7)
        hits, diffs = 0, []
        for _ in range(120):
            t1, c1, r1, i1, m1 = Z.make_tissue(rim_strength=0.0, rng=rng)
            t2, c2, r2, i2, m2 = Z.make_tissue(rim_strength=1.0, rng=rng)
            t1 = Z.enforce_composition(t1, c1, r1, Z.BASE_P, rng)
            t2 = Z.enforce_composition(t2, c2, r2, Z.BASE_P, rng)
            a = degrade(t1, c1, r1, i1, m1, keep, mis, rng)
            b = degrade(t2, c2, r2, i2, m2, keep, mis, rng)
            d = Z.rim_index(b[0], b[4]) - Z.rim_index(a[0], a[4])
            diffs.append(d)
        diffs = np.array(diffs)
        # one-sided: wiring enrichment is positive
        thr = 1.96 * diffs.std() if diffs.std() > 0 else 1
        rows.append(dict(keep=keep, mislabel=mis, cells=int(8100 * keep),
                         mean_diff=float(diffs.mean()), sd=float(diffs.std()),
                         frac_positive=float((diffs > 0).mean()),
                         power_at_oracle_scale=float((diffs > 1.96 * diffs.std()).mean())))
        print(rows[-1])
    d = pd.DataFrame(rows)
    d.to_csv(os.path.join(OUT, "p4_noise_sensitivity.tsv"), sep="\t", index=False)
    print("\n=== noise sensitivity (scenario B: real wiring difference) ===")
    print(d.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
