# -*- coding: utf-8 -*-
"""P2: variance decomposition of MS white-matter pseudobulk.

Question: how much of the transcriptional variance across samples is attributable
to lesion stage, versus donor, versus brain bank?

Key confound to be explicit about: in this resource stage and bank are heavily
collinear (CAL is Amsterdam-only, AL is 20/21 Amsterdam). Therefore we report
(a) marginal R2, (b) unique R2 after the other factor, and (c) within-bank
estimates, where stage contrasts are actually identified.
"""
import json
import os
import sys

import numpy as np
import pandas as pd

BASE = os.environ.get("MS_ANALYSIS") or os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "MS", "analysis"))
OUT = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(OUT, exist_ok=True)

STAGES = ["WM", "NAWM", "AL", "CAL", "CIL", "RL"]


def load():
    z = np.load(os.path.join(BASE, "wm_all_counts.npz"), allow_pickle=True)
    shape = tuple(z["shape"])
    mat = __import__("scipy.sparse", fromlist=["csr_matrix"]).csr_matrix(
        (z["data"], z["indices"], z["indptr"]), shape=shape)
    meta = pd.read_csv(os.path.join(BASE, "wm_all_cells_meta.csv"),
                       usecols=["sample_id_anon", "individual_id_anon", "lesion_type",
                                "sample_source", "diagnosis", "type_broad", "type_fine"])
    genes = pd.read_csv(os.path.join(BASE, "genes_meta.csv"))
    return mat, meta, genes


def pseudobulk(mat, meta, mask, by="sample_id_anon"):
    """Sum raw counts per sample; return DataFrame samples x genes + design."""
    idx = np.where(mask)[0]
    sub = mat[idx]
    codes, uniques = pd.factorize(meta.loc[idx, by].values)
    ind = __import__("scipy.sparse", fromlist=["csr_matrix"]).csr_matrix(
        (np.ones(len(codes)), (codes, np.arange(len(codes)))), shape=(len(uniques), len(codes)))
    pb = np.asarray((ind @ sub).todense(), dtype=np.float64)
    design = meta.loc[idx].drop_duplicates(by).set_index(by).loc[list(uniques)]
    return pd.DataFrame(pb, index=uniques), design


def cpm_log(pb, lib=None):
    lib = pb.sum(1).values if lib is None else lib
    lib = np.where(lib <= 0, 1, lib)
    return np.log2(pb.div(lib, axis=0).values * 1e6 + 1)


def r2_ols(y, X):
    """Adjusted R2 of OLS y ~ X (X includes intercept)."""
    n = len(y)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    ss_res = float(resid @ resid)
    ss_tot = float(((y - y.mean()) ** 2).sum())
    if ss_tot <= 0:
        return 0.0
    r2 = 1 - ss_res / ss_tot
    p = X.shape[1] - 1
    if n - p - 1 <= 0:
        return r2
    return 1 - (1 - r2) * (n - 1) / (n - p - 1)


def dmat(values):
    return pd.get_dummies(pd.Series(values), drop_first=True).values.astype(float)


def one(x):
    return np.ones((len(x), 1))


def cramers_v(a, b):
    ct = pd.crosstab(pd.Series(a), pd.Series(b)).values
    n = ct.sum()
    if n == 0:
        return np.nan
    exp = np.outer(ct.sum(1), ct.sum(0)) / n
    chi2 = ((ct - exp) ** 2 / np.where(exp == 0, np.nan, exp))
    chi2 = np.nansum(chi2)
    r, k = ct.shape
    return float(np.sqrt(chi2 / (n * (min(r, k) - 1))))


def vpart(pcs, design, label):
    """Variance partition across PCs for one design."""
    n = len(design)
    stage = design["lesion_type"].values
    donor = design["individual_id_anon"].values
    bank = design["sample_source"].values
    Xs, Xd, Xb = dmat(stage), dmat(donor), dmat(bank)
    Xsd = np.hstack([one(stage), Xs, Xd])
    rows = []
    for j in range(pcs.shape[1]):
        y = pcs[:, j]
        r_s = r2_ols(y, np.hstack([one(y), Xs]))
        r_d = r2_ols(y, np.hstack([one(y), Xd]))
        r_b = r2_ols(y, np.hstack([one(y), Xb])) if Xb.shape[1] else 0.0
        r_sd = r2_ols(y, Xsd)
        rows.append(dict(pc=j + 1, r2_stage=r_s, r2_donor=r_d, r2_bank=r_b,
                         r2_joint=r_sd,
                         unique_stage=max(0.0, r_sd - r_d),
                         unique_donor=max(0.0, r_sd - r_s)))
    d = pd.DataFrame(rows)
    d["set"] = label
    d["n_samples"] = n
    d["n_donors"] = len(set(donor))
    d["n_stages"] = len(set(stage))
    d["n_banks"] = len(set(bank))
    return d


def run(label, mat, meta, genes, mask):
    pb, design = pseudobulk(mat, meta, mask)
    print(f"\n### {label}: {mask.sum()} cells, {pb.shape[0]} samples, "
          f"{design['individual_id_anon'].nunique()} donors")
    print(design["lesion_type"].value_counts().to_string())
    x = cpm_log(pb)
    keep = (x > 0).mean(0) >= 0.5
    x = x[:, keep]
    sym = genes["symbol"].values[keep]
    print(f"  genes kept {keep.sum()} / {keep.size}")
    # PCA on standardized genes
    z = (x - x.mean(0)) / (x.std(0) + 1e-9)
    u, s, vt = np.linalg.svd(z, full_matrices=False)
    npc = 20
    pcs = u[:, :npc] * s[:npc]
    var_expl = (s ** 2 / (s ** 2).sum())[:npc]
    d = vpart(pcs, design, label)
    d["var_explained"] = var_expl
    d.to_csv(os.path.join(OUT, f"p2_variance_{label}.tsv"), sep="\t", index=False)
    w = d["var_explained"].values
    summary = dict(label=label, n_samples=int(len(design)),
                   n_donors=int(design["individual_id_anon"].nunique()),
                   cells=int(mask.sum()),
                   w_stage=float((d["r2_stage"] * w).sum() / w.sum()),
                   w_donor=float((d["r2_donor"] * w).sum() / w.sum()),
                   w_bank=float((d["r2_bank"] * w).sum() / w.sum()),
                   w_joint=float((d["r2_joint"] * w).sum() / w.sum()),
                   w_unique_stage=float((d["unique_stage"] * w).sum() / w.sum()),
                   w_unique_donor=float((d["unique_donor"] * w).sum() / w.sum()),
                   cramersV_stage_bank=cramers_v(design["lesion_type"], design["sample_source"]))
    print("  weighted R2: stage=%.3f donor=%.3f bank=%.3f | unique stage=%.3f unique donor=%.3f"
          % (summary["w_stage"], summary["w_donor"], summary["w_bank"],
             summary["w_unique_stage"], summary["w_unique_donor"]))
    print("  Cramers V(stage, bank) = %.3f" % summary["cramersV_stage_bank"])
    # marker genes
    mk = ["MBP", "PLP1", "MOG", "MOBP", "CLDN11", "MAG", "CNP", "OLIG2"]
    mrows = []
    for g in mk:
        if g in set(sym):
            y = x[:, np.where(sym == g)[0][0]]
            mrows.append(dict(gene=g,
                              r2_stage=r2_ols(y, np.hstack([one(y), dmat(design["lesion_type"])])),
                              r2_donor=r2_ols(y, np.hstack([one(y), dmat(design["individual_id_anon"])])),
                              r2_bank=r2_ols(y, np.hstack([one(y), dmat(design["sample_source"])]))))
    if mrows:
        m = pd.DataFrame(mrows)
        m.to_csv(os.path.join(OUT, f"p2_markers_{label}.tsv"), sep="\t", index=False)
        print(m.round(3).to_string(index=False))
    return summary


def main():
    mat, meta, genes = load()
    print("matrix", mat.shape, "meta", meta.shape)
    summaries = []
    masks = {
        "OL": (meta["type_broad"] == "Oligodendrocytes").values,
        "AST": (meta["type_broad"] == "Astrocytes").values,
        "MG": (meta["type_broad"] == "Microglia").values,
        "OPC": (meta["type_broad"] == "OPCs + COPs").values,
        "ALL": np.ones(len(meta), bool),
    }
    for label, mask in masks.items():
        summaries.append(run(label, mat, meta, genes, mask))

    # within-bank: Amsterdam (AL/CAL/CIL/NAWM/WM) and UK (CIL/NAWM/RL)
    for bank, keep_stages in [("Amsterdam BB", {"AL", "CAL", "CIL", "NAWM", "WM"}),
                              ("UK MS TB", {"CIL", "NAWM", "RL"})]:
        mask = ((meta["sample_source"] == bank) &
                (meta["lesion_type"].isin(keep_stages)) &
                (meta["type_broad"] == "Oligodendrocytes")).values
        summaries.append(run(f"OL_{bank.split()[0]}", mat, meta, genes, mask))

    s = pd.DataFrame(summaries)
    s.to_csv(os.path.join(OUT, "p2_variance_summary.tsv"), sep="\t", index=False)
    print("\n=== SUMMARY ===")
    print(s.round(3).to_string(index=False))
    with open(os.path.join(OUT, "p2_variance_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
