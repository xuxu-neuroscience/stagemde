# -*- coding: utf-8 -*-
"""p42: per-cluster expression of the 20-gene six-state marker panel.

Produces the data behind Fig. 3B: mean log1p(CP10K) for each marker in each
Macnair OL cluster, plus a per-gene z-score across clusters.  The heatmap itself
is drawn by p23_fig3.py, so the figure stays one four-panel file.
"""
import json
import os

import numpy as np
import pandas as pd

import p2_variance as P

OUT = os.path.join(os.path.dirname(__file__), "..", "data")
HUMAN = {
    "OPC": ["PDGFRA", "CSPG4", "PTPRZ1", "CCND1"],
    "COP": ["GPR17", "BMP4", "CD9", "SGK1"],
    "NFOL": ["BCAS1", "ENPP6", "TCF7L2", "NEU4"],
    "MFOL": ["OPALIN", "TSPAN2", "KLK6", "DDR1"],
    "MOL": ["MBP", "PLP1", "MOG", "APOD"],
}
CLUSTERS = ["Oligo_A", "Oligo_B", "Oligo_C", "Oligo_D", "Oligo_E", "Oligo_F",
            "Oligo_G", "OPC_1", "OPC_2", "COP"]


def main():
    mat, meta, genes = P.load()
    sym = genes["symbol"].values
    idx = {}
    for i, g in enumerate(sym):
        idx.setdefault(g, i)
    cols = [idx[g] for st in HUMAN.values() for g in st if g in idx]
    genes_used = [g for st in HUMAN.values() for g in st if g in idx]
    missing = [g for st in HUMAN.values() for g in st if g not in idx]
    print("markers used:", len(genes_used), "missing:", missing)

    lib = np.asarray(mat.sum(1)).ravel()
    sub = mat[:, cols]
    x = np.log1p(np.asarray(sub.todense(), dtype=np.float32) /
                 np.maximum(lib, 1)[:, None] * 1e4)

    rows = []
    for cl in CLUSTERS:
        m = (meta["type_fine"] == cl).values
        if m.sum() < 50:
            print("skip", cl, int(m.sum()))
            continue
        means = x[m].mean(0)
        for g, mu in zip(genes_used, means):
            state = next(st for st, panel in HUMAN.items() if g in panel)
            rows.append(dict(cluster=cl, cells=int(m.sum()), gene=g, state=state,
                             mean_log1p_cp10k=float(mu)))
    d = pd.DataFrame(rows)
    d["z"] = d.groupby("gene")["mean_log1p_cp10k"].transform(
        lambda v: (v - v.mean()) / v.std(ddof=0) if v.std(ddof=0) > 0 else 0.0)
    d.to_csv(os.path.join(OUT, "p42_fig3b_marker_heatmap.tsv"), sep="\t",
             index=False, encoding="utf-8-sig")

    wide = d.pivot(index="cluster", columns="gene", values="mean_log1p_cp10k")
    z = d.pivot(index="cluster", columns="gene", values="z")
    print("\nmean log1p(CP10K), MOL panel:")
    print(wide[["MBP", "PLP1", "MOG", "APOD"]].round(2).to_string())
    print("\ncross-cluster z, MOL panel:")
    print(z[["MBP", "PLP1", "MOG", "APOD"]].round(2).to_string())
    summary = dict(
        n_clusters=int(d["cluster"].nunique()),
        n_markers=len(genes_used),
        missing_markers=missing,
        mol_genes_min_z_across_oligo=float(
            z.loc[[c for c in CLUSTERS if c.startswith("Oligo")],
                  ["MBP", "PLP1", "MOG", "APOD"]].min().min()),
        opc_genes_max_z_across_oligo=float(
            z.loc[[c for c in CLUSTERS if c.startswith("Oligo")],
                  ["PDGFRA", "CSPG4", "PTPRZ1", "CCND1"]].max().max()),
    )
    json.dump(summary, open(os.path.join(OUT, "p42_fig3b_marker_heatmap.json"),
                            "w", encoding="utf-8"), indent=1)
    print("\n", json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
