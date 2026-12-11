# -*- coding: utf-8 -*-
"""4: the one positive signal - does OL state COMPOSITION track lesion stage?

Cell-state transcriptomes do not track stage (P2/P2b). But composition might, and
composition is a tissue-level (not cell-level) property. We test the OPC fraction
per donor x stage, which avoids pseudoreplication from cells.
"""
import json
import os

import numpy as np
import pandas as pd
from scipy import stats

import p2_variance as P

OUT = os.path.join(os.path.dirname(__file__), "..", "data")
CTRL = {"NAWM", "WM"}


def main():
    mat, meta, genes = P.load()
    d = meta[["sample_id_anon", "individual_id_anon", "lesion_type",
              "sample_source", "type_broad"]].copy()
    d["is_opc"] = d["type_broad"].isin(["OPCs + COPs"]).astype(int)
    d["is_ol"] = d["type_broad"].eq("Oligodendrocytes").astype(int)
    g = d.groupby(["individual_id_anon", "lesion_type", "sample_source"]).agg(
        n=("is_opc", "size"), opc=("is_opc", "sum"), ol=("is_ol", "sum")).reset_index()
    g = g[g["n"] >= 100]
    g["opc_frac"] = g["opc"] / g["n"]
    g["ol_frac"] = g["ol"] / g["n"]
    print("donor x stage groups:", len(g))

    print("\n=== OPC fraction by stage (donor-level) ===")
    s = g.groupby("lesion_type")["opc_frac"].agg(["size", "mean", "std"]).round(4)
    print(s.to_string())

    # within-bank (Amsterdam has AL/CAL/CIL/NAWM/WM)
    ams = g[g["sample_source"] == "Amsterdam BB"]
    print("\n=== Amsterdam only ===")
    print(ams.groupby("lesion_type")["opc_frac"].agg(["size", "mean"]).round(4).to_string())
    groups = [x["opc_frac"].values for _, x in ams.groupby("lesion_type") if len(x) >= 3]
    if len(groups) >= 3:
        H, p = stats.kruskal(*groups)
        print("Kruskal-Wallis across Amsterdam stages: H=%.3f p=%.4f" % (H, p))
    else:
        H, p = np.nan, np.nan

    # trend: active -> remyelinating
    order = ["AL", "CAL", "CIL", "NAWM", "RL"]
    sub = g[g["lesion_type"].isin(order)].copy()
    sub["rank"] = sub["lesion_type"].map({k: i for i, k in enumerate(order)})
    rho, prho = stats.spearmanr(sub["rank"], sub["opc_frac"])
    print("Spearman(AL->RL order, OPC frac) rho=%.3f p=%.4f" % (rho, prho))

    # permutation on the donor-level means, within bank
    rng = np.random.default_rng(23)
    obs = ams.groupby("lesion_type")["opc_frac"].mean()
    null = []
    for _ in range(5000):
        sh = rng.permutation(ams["opc_frac"].values)
        tmp = pd.DataFrame(dict(st=ams["lesion_type"].values, v=sh))
        null.append(tmp.groupby("st")["v"].mean().reindex(obs.index).fillna(0).std())
    obs_spread = obs.std()
    p_perm = float((np.array(null) >= obs_spread).mean())
    print("observed SD of stage means = %.4f ; permutation p = %.4f" % (obs_spread, p_perm))

    out = dict(n_groups=int(len(g)),
               opc_by_stage=s["mean"].round(4).to_dict(),
               n_by_stage=s["size"].to_dict(),
               amsterdam_kruskal_H=float(H) if H == H else None,
               amsterdam_kruskal_p=float(p) if p == p else None,
               spearman_rho=float(rho), spearman_p=float(prho),
               amsterdam_spread=float(obs_spread), permutation_p=p_perm)
    g.to_csv(os.path.join(OUT, "p2d_composition.tsv"), sep="\t", index=False)
    with open(os.path.join(OUT, "p2d_composition.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("\n", out)


if __name__ == "__main__":
    main()
