# -*- coding: utf-8 -*-
"""P1 fix-up + P4c weak-signal sweep.

(1) The first classifier over-counted: GSE308973's characteristic key was
    "diagnosis" (active PPMS / CIDP / CIS ...), i.e. clinical groups, not lesion
    stages. Here we require an explicit tissue-scale lesion term and blacklist
    diagnosis-like keys. We also list the series whose matrix header could not be
    fetched, so the denominator is honest.
(2) The clean simulation used a 3x myeloid rim enrichment. Real lesions are
    subtler, so we sweep the effect size to find the detection floor.
"""
import json
import os

import numpy as np
import pandas as pd

import p4_zero_model as Z

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
STRICT = ("nawm", "normal appearing", "nagm", "remyelinated", "remyelinating",
          "chronic active", "chronic inactive", "active lesion", "ci lesion",
          "demyelinated cortex", "wml", "gml", "rim")
BAD_KEYS = ("diagnosis", "disease", "disease state", "clinical", "group")


def classify2(row):
    if row["per_sample_stage"] != "yes":
        return "none"
    key = str(row["stage_key"]).lower()
    vals = str(row["stage_values"]).lower()
    if any(b in key for b in BAD_KEYS):
        return "group_only"
    if int(row["n_stage_values"]) < 2:
        return "none"
    return "lesion_stage" if any(s in vals for s in STRICT) else "group_only"


def sweep():
    rows = []
    for strength in [0.15, 0.3, 0.5, 1.0]:
        rng = np.random.default_rng(11)
        d = []
        for _ in range(120):
            t1, c1, r1, i1, m1 = Z.make_tissue(rim_strength=0.0, rng=rng)
            t2, c2, r2, i2, m2 = Z.make_tissue(rim_strength=strength, rng=rng)
            t1 = Z.enforce_composition(t1, c1, r1, Z.BASE_P, rng)
            t2 = Z.enforce_composition(t2, c2, r2, Z.BASE_P, rng)
            keep = 0.3
            i1s = rng.choice(len(t1), int(len(t1) * keep), replace=False)
            i2s = rng.choice(len(t2), int(len(t2) * keep), replace=False)
            a = t1[i1s].copy(); b = t2[i2s].copy()
            for arr in (a, b):
                mm = rng.random(len(arr)) < 0.10
                arr[mm] = rng.choice(Z.TYPES, mm.sum())
            d.append(Z.rim_index(b, m2[i2s]) - Z.rim_index(a, m1[i1s]))
        d = np.array(d)
        rows.append(dict(rim_strength=strength, cells_per_group=2430, mislabel=0.10,
                         mean_diff=float(d.mean()), sd=float(d.std()),
                         frac_positive=float((d > 0).mean()),
                         power=float((d > 1.96 * d.std()).mean())))
        print(rows[-1])
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(DATA, "p4_power_sweep.tsv"), sep="\t", index=False)
    return df


def main():
    df = pd.read_csv(os.path.join(DATA, "p1_per_sample_stage_census.tsv"), sep="\t")
    df["class2"] = df.apply(classify2, axis=1)
    print("=== corrected class counts ===")
    print(df["class2"].value_counts().to_string())
    ls = df[df["class2"] == "lesion_stage"]
    print(f"\n=== lesion-stage series ({len(ls)}) ===")
    for _, r in ls.sort_values("n_stage_values", ascending=False).iterrows():
        print("%-11s n=%-4s k=%-2s %-24s | %s" % (r["accession"], r["n_samples"],
                                                  r["n_stage_values"],
                                                  str(r["modality"])[:24],
                                                  str(r["stage_values"])[:100]))
    err = df[df["fetch"] == "error"]
    print(f"\n=== header fetch failures ({len(err)}) ===")
    for _, r in err.iterrows():
        print("%-11s %-24s %s" % (r["accession"], str(r["modality"])[:24],
                                  str(r.get("error", ""))[:90]))
    sp = ls[ls["modality"].astype(str).str.contains("spatial")]
    print(f"\nspatial+stage={len(sp)}  sn+stage="
          f"{len(ls[ls['modality'].astype(str).str.contains('snRNA|snATAC|multiome')])}")
    df.to_csv(os.path.join(DATA, "p1_census_classified.tsv"), sep="\t", index=False)
    summ = dict(total=int(len(df)), lesion_stage=int(len(ls)),
                group_only=int((df["class2"] == "group_only").sum()),
                none=int((df["class2"] == "none").sum()),
                spatial_lesion_stage=int(len(sp)),
                fetch_error=int(len(err)))
    with open(os.path.join(DATA, "p1_class_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summ, f, ensure_ascii=False, indent=1)
    print("\n", summ)
    print("\n=== P4c power sweep ===")
    sweep()


if __name__ == "__main__":
    main()
