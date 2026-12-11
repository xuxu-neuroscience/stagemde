# -*- coding: utf-8 -*-
"""7c: GSE277430 composition tests with EXACT permutation (no scipy dependency).

Two contrasts at donor level (one sample per donor, so donor == sample):
  A) demyelinated cortex (7) vs myelinated cortex (6)   <- the axis this dataset owns
  B) control cortex (6) vs demyelinated cortex (7)      <- sanity / positive control

Composition is computed from per-nucleus expertAnno.l1, so no expression matrix is needed.
Exact permutation over all C(13,7)=1716 group assignments of the mean difference.
"""
import itertools
import json
import os

import numpy as np
import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")
META = os.path.join(BASE, "data", "gse277430", "GSE277430_metadata.tsv.gz")
OUT = os.path.join(BASE, "data")

MIN_CELLS = 500  # per sample, else composition is unstable


def exact_perm_diff(x, y, max_comb=200000):
    """Exact two-sided permutation p for difference of means."""
    obs = np.mean(x) - np.mean(y)
    pool = np.concatenate([x, y])
    n1, n = len(x), len(pool)
    cnt = total = 0
    combos = itertools.combinations(range(n), n1)
    for i, idx in enumerate(combos):
        if i >= max_comb:
            # fall back to random sampling for the tail
            rng = np.random.default_rng(7)
            for _ in range(max_comb):
                p = rng.permutation(pool)
                cnt += abs(np.mean(p[:n1]) - np.mean(p[n1:])) >= abs(obs) - 1e-12
                total += 1
            break
        m = np.zeros(n, dtype=bool)
        m[list(idx)] = True
        cnt += abs(np.mean(pool[m]) - np.mean(pool[~m])) >= abs(obs) - 1e-12
        total += 1
    return obs, (cnt + 0.0) / max(total, 1), total


def main():
    d = pd.read_csv(META, sep="\t", low_memory=False,
                    usecols=["sample_id", "patient", "pathology", "facility",
                             "origin", "expertAnno.l1"])
    d = d[d["origin"].astype(str).str.lower() == "cortex"].copy()
    d["stage"] = d["pathology"].astype(str)

    tab = pd.crosstab(d["sample_id"].astype(str), d["expertAnno.l1"].astype(str),
                      normalize="index")
    info = d.groupby(d["sample_id"].astype(str)).agg(
        cells=("sample_id", "size"), stage=("stage", "first"),
        patient=("patient", "first"), facility=("facility", "first"))
    tab = tab.join(info)
    tab = tab[tab["cells"] >= MIN_CELLS]
    print("cortex samples kept: %d (>=%d nuclei)" % (len(tab), MIN_CELLS))
    print(tab[["cells", "stage", "patient", "facility"]].to_string())
    print("\nstage x facility:\n", pd.crosstab(tab["stage"], tab["facility"]).to_string())

    # donor x stage confounding
    print("\nunique patients per stage:\n", tab.groupby("stage")["patient"].nunique().to_string())
    print("samples per patient (max):", tab["patient"].value_counts().max())

    celltypes = [c for c in tab.columns if c not in ("cells", "stage", "patient", "facility")]
    contrasts = [("demyelinated cortex", "myelinated cortex"),
                 ("demyelinated cortex", "control cortex")]
    rows, out = [], {}
    for a, b in contrasts:
        A, B = tab[tab["stage"] == a], tab[tab["stage"] == b]
        print("\n=== %s (n=%d) vs %s (n=%d) ===" % (a, len(A), b, len(B)))
        for ct in celltypes:
            x, y = A[ct].values, B[ct].values
            obs, p, total = exact_perm_diff(x, y)
            rows.append(dict(contrast="%s_vs_%s" % (a, b), celltype=ct,
                             n_a=len(x), n_b=len(y), mean_a=float(np.mean(x)),
                             mean_b=float(np.mean(y)), diff=float(obs), p_exact=float(p)))
        r = pd.DataFrame(rows)
        r = r[r["contrast"] == "%s_vs_%s" % (a, b)].sort_values("p_exact")
        print(r.round(5).to_string(index=False))
        out["%s_vs_%s" % (a, b)] = r.to_dict("records")

    r = pd.DataFrame(rows)
    r.to_csv(os.path.join(OUT, "p7c_gse277430_composition.tsv"), sep="\t", index=False,
             encoding="utf-8-sig")
    with open(os.path.join(OUT, "p7c_gse277430_composition.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    tab.to_csv(os.path.join(OUT, "p7c_gse277430_per_sample.tsv"), sep="\t",
               encoding="utf-8-sig")
    print("\nwrote p7c_*")


if __name__ == "__main__":
    main()
