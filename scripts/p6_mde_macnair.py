# -*- coding: utf-8 -*-
"""6c: MDE for the Macnair design (the only well-powered public MS resource).

92 WM samples / 47 donors / 6 stages. We sweep smaller effect sizes than for the
others because this is the design that can actually resolve them.
"""
import json
import os

import numpy as np
import pandas as pd

import p2_variance as P
from p6_mde import mde

OUT = os.path.join(os.path.dirname(__file__), "..", "data")


def main():
    mat, meta, genes = P.load()
    m = meta[["sample_id_anon", "individual_id_anon", "lesion_type"]].drop_duplicates("sample_id_anon")
    print("design:", len(m), "samples", m["individual_id_anon"].nunique(), "donors")
    print(m["lesion_type"].value_counts().to_string())
    stage = m["lesion_type"].tolist()
    donor = m["individual_id_anon"].tolist()
    deltas = [0.002, 0.005, 0.01, 0.02, 0.04, 0.07, 0.12]
    curve, m80 = mde(stage, donor, deltas, reps=60, B=100, seed=101)
    print("\npower curve:")
    for k, v in curve.items():
        print("  unique stage R2 = %-5s -> power %.2f" % (k, v))
    print("MDE80 =", m80)
    out = dict(design="Macnair_WM", n=len(stage), n_donor=len(set(donor)),
               n_stage=len(set(stage)), mde80=m80, curve=curve)
    with open(os.path.join(OUT, "p6_mde_macnair.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    pd.DataFrame([out]).to_csv(os.path.join(OUT, "p6_mde_macnair.tsv"), sep="\t", index=False)


if __name__ == "__main__":
    main()
