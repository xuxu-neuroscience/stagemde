# -*- coding: utf-8 -*-
"""3: map Macnair's data-driven OL clusters (Oligo_A..G) onto the 6-state scheme.

Uses the workspace standard panel (ol-lineage-annotation v2.0, HUMAN_STAGE_MARKERS,
Jäkel 2019 validated): score = mean log1p(CP10K) over the panel genes, argmax wins.
Cluster-level scoring, so the act/hOPC split (a cell-level rule) does not apply here;
Oligo_A..G are expected to land in COP/NFOL/MFOL/MOL.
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
CLUSTERS = ["Oligo_A", "Oligo_B", "Oligo_C", "Oligo_D", "Oligo_E", "Oligo_F", "Oligo_G",
            "OPC_1", "OPC_2", "COP"]


def main():
    mat, meta, genes = P.load()
    sym = genes["symbol"].values
    idx = {g: i for i, g in enumerate(sym)}
    missing = {k: [g for g in v if g not in idx] for k, v in HUMAN.items()}
    print("missing markers:", {k: v for k, v in missing.items() if v})

    # log1p(CP10K) once for the marker columns only
    cols = sorted({idx[g] for v in HUMAN.values() for g in v if g in idx})
    sub = mat[:, cols]
    lib = np.asarray(mat.sum(1)).ravel()
    x = np.log1p(np.asarray(sub.todense(), dtype=np.float32) /
                 np.maximum(lib, 1)[:, None] * 1e4)
    col2gene = {c: sym[c] for c in cols}

    rows = []
    for cl in CLUSTERS:
        m = (meta["type_fine"] == cl).values
        if m.sum() < 50:
            continue
        means = x[m].mean(0)
        score = {}
        for state, panel in HUMAN.items():
            vals = [means[cols.index(idx[g])] for g in panel if g in idx]
            score[state] = float(np.mean(vals)) if vals else np.nan
        best = max(score, key=lambda k: score[k] if not np.isnan(score[k]) else -1)
        rows.append(dict(cluster=cl, cells=int(m.sum()), **{f"score_{k}": v for k, v in score.items()},
                         assigned=best))
        print("%-8s n=%-6d %s -> %s" % (cl, m.sum(),
                                        " ".join(f"{k}={score[k]:.2f}" for k in HUMAN), best))

    d = pd.DataFrame(rows)
    d["margin"] = d[[f"score_{k}" for k in HUMAN]].apply(
        lambda r: r.nlargest(2).iloc[0] - r.nlargest(2).iloc[1], axis=1)
    d.to_csv(os.path.join(OUT, "p2c_ol_sixstate.tsv"), sep="\t", index=False)

    # stage composition of each mapped state: does the state itself track stage?
    mapped = {r["cluster"]: r["assigned"] for r in rows}
    tmp = meta[meta["type_fine"].isin(mapped.keys())].copy()
    tmp["state"] = tmp["type_fine"].map(mapped)
    ct = pd.crosstab(tmp["state"], tmp["lesion_type"], normalize="columns")
    ct.to_csv(os.path.join(OUT, "p2c_state_by_stage.tsv"), sep="\t")
    print("\n=== state fraction per stage (columns sum to 1) ===")
    print((100 * ct).round(1).to_string())
    if len(d):
        agree = (d[d["cluster"].str.startswith("Oligo")]["assigned"] == "MOL").mean()
        print("\nOligo clusters assigned MOL: %d/%d ; median margin %.3f"
              % (int(agree * 7), 7, d["margin"].median()))
    with open(os.path.join(OUT, "p2c_ol_sixstate.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
