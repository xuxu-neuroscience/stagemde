# -*- coding: utf-8 -*-
"""6b: minimum detectable stage effect (MDE) using each design's REAL labels.

A p-value cannot tell "no effect" from "no power". For every design we simulate a
known unique stage effect and ask what size would have been detected with 80% power.
Using the actual stage/donor vectors matters: unbalanced designs (e.g. 11 lesion vs
1 NAWM) lose far more power than balanced ones of the same n.
"""
import json
import os

import numpy as np
import pandas as pd

OUT = os.path.join(os.path.dirname(__file__), "..", "data")

# real designs: (stage labels, donor labels)
DESIGNS = {
    "GSE118257_OL_5stage": (
        ["A", "A", "A", "CA", "CA", "CI", "CI", "NAWM", "NAWM", "NAWM", "RM"],
        ["MS121", "MS121", "MS122", "MS121", "MS176", "MS122", "MS176",
         "MS121", "MS122", "MS176", "MS176"]),
    "GSE118257_OL_binary": (
        ["L", "L", "L", "L", "L", "L", "L", "N", "N", "N", "L"],
        ["MS121", "MS121", "MS122", "MS121", "MS176", "MS122", "MS176",
         "MS121", "MS122", "MS176", "MS176"]),
    "GSE231584_ATAC_binary": (
        ["N", "L", "N", "L", "N", "L", "L"],
        ["MS1", "MS3", "MS3", "MS6", "MS6", "MS6", "MS7"]),
    "GSE277435_Visium_binary": (
        ["L", "L", "L", "N", "L", "L", "L", "L", "L", "L", "L", "L"],
        ["2015-082", "2015-082", "2007-069", "2007-069", "2017-001", "2006-041",
         "2018-056", "2004-055", "2004-055", "2004-055", "2004-055", "2011-110"]),
}


def dummies(v):
    return pd.get_dummies(pd.Series(v), drop_first=True).values.astype(float)


def proj(X):
    Q, _ = np.linalg.qr(X)
    return Q


def mde(stage, donor, deltas, reps=60, B=100, vd=0.5, seed=0):
    rng = np.random.default_rng(seed)
    stage, donor = np.array(stage), np.array(donor)
    n = len(stage)
    D = np.hstack([np.ones((n, 1)), dummies(donor)])
    Qd = proj(D)
    Ps = np.eye(n) - Qd @ Qd.T
    Sfull = dummies(pd.Series(stage).astype("category"))
    Qs = proj(np.hstack([np.ones((n, 1)), Sfull]))
    # a stage direction that is orthogonal to donor (the only testable part)
    tpl = Ps @ Qs[:, -1]
    if tpl.std() < 1e-8:
        return {}, None
    tpl = (tpl - tpl.mean()) / tpl.std()

    def obs_r2(y):
        r = Ps @ y
        Q = proj(np.hstack([np.ones((n, 1)), dummies(stage)]))
        rr = r - Q @ (Q.T @ r)
        return 1 - (rr @ rr) / (r @ r)

    def perm_r2(y):
        r = Ps @ y
        Q = proj(np.hstack([np.ones((n, 1)), dummies(rng.permutation(stage))]))
        rr = r - Q @ (Q.T @ r)
        return 1 - (rr @ rr) / (r @ r)

    curve = {}
    for d in deltas:
        hit = []
        for _ in range(reps):
            de = Qd[:, 1:] @ rng.normal(0, np.sqrt(vd / max(Qd.shape[1] - 1, 1)),
                                        Qd.shape[1] - 1)
            y = de + np.sqrt(d) * tpl + np.sqrt(max(1 - vd - d, 1e-6)) * rng.normal(0, 1, n)
            obs = obs_r2(y)
            p = np.mean([perm_r2(y) >= obs for _ in range(B)])
            hit.append(p < 0.05)
        curve[d] = float(np.mean(hit))
    m = next((d for d in sorted(curve) if curve[d] >= 0.8), None)
    return curve, m


def main():
    deltas = [0.02, 0.05, 0.08, 0.12, 0.18, 0.25, 0.35, 0.5]
    rows = []
    for name, (stage, donor) in DESIGNS.items():
        curve, m = mde(stage, donor, deltas, seed=abs(hash(name)) % 2 ** 31)
        rows.append(dict(design=name, n=len(stage), n_donor=len(set(donor)),
                         n_stage=len(set(stage)),
                         max_share=float(max(pd.Series(stage).value_counts()) / len(stage)),
                         mde80=m, curve=json.dumps(curve)))
        print("%-26s n=%-2d donors=%d stages=%d largest_arm=%.2f MDE80=%s peak_power=%.2f"
              % (name, len(stage), len(set(donor)), len(set(stage)),
                 rows[-1]["max_share"], m, max(curve.values()) if curve else np.nan))
    d = pd.DataFrame(rows)
    d.to_csv(os.path.join(OUT, "p6_mde.tsv"), sep="\t", index=False)
    with open(os.path.join(OUT, "p6_mde.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    print("\n", d[["design", "n", "n_donor", "n_stage", "mde80"]].to_string(index=False))


if __name__ == "__main__":
    main()
