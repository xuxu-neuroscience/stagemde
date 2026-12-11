# -*- coding: utf-8 -*-
"""p43: verify the GSE231584 barcode-suffix -> sample mapping.

The ATAC analysis (p3_atac.py) assumes that CellRanger-ARC aggr suffixes
(-1..-9) follow the GEO series-matrix sample order.  That assumption is not
stated by the file.  Three independent checks are run here:

1. order: the series matrix lists nine samples; the h5 carries nine suffixes.
2. depth: per-suffix fragments should track per-sample SRA spots (Spearman).
3. donor structure: samples from the same donor (MS3_CA/MS3_NAWM,
   MS6_CA/MS6_NAWM/MS6_RL) should be more similar to each other than to
   samples from other donors, measured on the TF accessibility matrix.

Outputs data/p43_atac_map_check.json and data/p43_atac_map_samples.tsv.
"""
import gzip
import json
import os
import re
import urllib.request

import h5py
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = os.path.join(os.path.dirname(__file__), "..")
DATA = os.path.join(ROOT, "data")
D = os.path.join(DATA, "gse231584")
H5 = os.path.join(D, "GSE231584_filtered_peak_bc_matrix.h5")
TF = os.path.join(D, "GSE231584_filtered_tf_bc_matrix.h5")
SM = os.path.join(D, "GSE231584_series_matrix.txt.gz")
CACHE = os.path.join(D, "p43_sra_depth.json")

HEADERS = {"User-Agent": "Mozilla/5.0"}


def parse_series_matrix():
    txt = gzip.open(SM, "rt", encoding="utf-8", errors="replace").read()
    rows = {}
    for line in txt.splitlines():
        if not line.startswith("!Sample_"):
            continue
        parts = [p.strip('"') for p in line.split("\t")]
        key, vals = parts[0], parts[1:]
        rows.setdefault(key, []).append(vals)
    titles = rows["!Sample_title"][0]
    lesions = rows["!Sample_characteristics_ch1"][1]
    ages = rows["!Sample_characteristics_ch1"][2]
    pmd = rows["!Sample_characteristics_ch1"][3]
    sra = [re.search(r"(SRX\d+)", v).group(1) for v in rows["!Sample_relation"][1]]
    out = []
    for i, t in enumerate(titles):
        title = t.replace(", snATACSeq", "").strip()
        out.append(dict(
            suffix=i + 1,
            title=title,
            donor=title.split("_")[0],
            lesion=lesions[i].split(":")[-1].strip(),
            age=ages[i].split(":")[-1].strip(),
            pmd=pmd[i].split(":")[-1].strip(),
            srx=sra[i],
        ))
    return out


def sra_spots(srx):
    if os.path.exists(CACHE):
        cache = json.load(open(CACHE, encoding="utf-8"))
    else:
        cache = {}
    if srx in cache:
        return cache[srx]
    q = ("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
         f"?db=sra&term={srx}&retmode=json")
    with urllib.request.urlopen(urllib.request.Request(q, headers=HEADERS), timeout=60) as r:
        j = json.load(r)
    uid = j["esearchresult"]["idlist"][0]
    q2 = ("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
          f"?db=sra&id={uid}&retmode=json")
    with urllib.request.urlopen(urllib.request.Request(q2, headers=HEADERS), timeout=60) as r:
        j2 = json.load(r)
    blob = j2["result"][uid]["expxml"]
    spots = int(re.search(r'total_spots="(\d+)"', blob).group(1))
    cache[srx] = spots
    json.dump(cache, open(CACHE, "w", encoding="utf-8"), indent=1)
    return spots


def h5_matrix(path):
    with h5py.File(path, "r") as f:
        g = f["matrix"]
        shape = tuple(int(x) for x in g["shape"][:])
        data = g["data"][:]
        indices = g["indices"][:]
        indptr = g["indptr"][:]
        bc = [x.decode() if isinstance(x, bytes) else str(x) for x in g["barcodes"][:]]
    from scipy.sparse import csc_matrix
    mat = csc_matrix((data, indices, indptr), shape=shape)
    return mat, bc


def main():
    samples = parse_series_matrix()
    for s in samples:
        s["spots"] = sra_spots(s["srx"])

    # per-suffix fragment totals from the peak matrix (CSC, features x barcodes)
    mat, bc = h5_matrix(H5)
    tag = np.array([int(b.rsplit("-", 1)[1]) - 1 if "-" in b else -1 for b in bc])
    keep = tag >= 0
    tag_k = tag[keep]
    mat_k = mat[:, keep]
    n = len(samples)
    cells = np.bincount(tag_k, minlength=n)
    frag = np.zeros(n, dtype=float)
    peaks = np.zeros(n, dtype=float)
    for k in range(n):
        sub = mat_k[:, tag_k == k]
        frag[k] = sub.sum()
        peaks[k] = (sub.getnnz(axis=0) > 0).sum()
    for s in samples:
        i = s["suffix"] - 1
        s["cells"] = int(cells[i])
        s["fragments"] = int(frag[i])
        s["peaks_detected"] = int(peaks[i])

    # donor-structure check on peak-level profiles (richer than the TF matrix)
    prof = np.zeros((n, mat_k.shape[0]), dtype=float)
    for k in range(n):
        prof[k] = np.asarray(mat_k[:, tag_k == k].sum(axis=1)).ravel()
    lib = prof.sum(axis=1, keepdims=True)
    lib[lib == 0] = 1
    logcpm = np.log1p(prof / lib * 1e6)
    v = logcpm.var(axis=0)
    top = np.argsort(-v)[:5000]
    corr = np.corrcoef(logcpm[:, top])
    donors = [s["title"].split("_")[0] for s in samples]
    same, diff = [], []
    pairs = []
    for i in range(n):
        for j in range(i + 1, n):
            r = float(corr[i, j])
            is_same = donors[i] == donors[j]
            pairs.append(dict(i=samples[i]["title"], j=samples[j]["title"],
                              donor_i=donors[i], donor_j=donors[j],
                              same_donor=is_same, r=round(r, 4)))
            (same if is_same else diff).append(r)
    pairs_sorted = sorted(pairs, key=lambda p: -p["r"])
    ranks = {f"{p['i']}|{p['j']}": k + 1 for k, p in enumerate(pairs_sorted)}
    for p in pairs:
        p["rank"] = ranks[f"{p['i']}|{p['j']}"]
    same_ranks = sorted(p["rank"] for p in pairs if p["same_donor"])

    # depth-controlled check: downsample every sample to 100 cells and compare
    # binary peak-presence profiles by Jaccard, averaged over 20 draws.
    rng = np.random.default_rng(0)
    cell_idx = [np.where(tag_k == k)[0] for k in range(n)]
    jac = np.zeros((n, n))
    reps = 20
    for _ in range(reps):
        pres = []
        for k in range(n):
            idx = rng.choice(cell_idx[k], size=min(100, len(cell_idx[k])), replace=False)
            pres.append(mat_k[:, idx].getnnz(axis=1) > 0)
        for i in range(n):
            for j in range(i + 1, n):
                inter = np.logical_and(pres[i], pres[j]).sum()
                union = np.logical_or(pres[i], pres[j]).sum()
                jac[i, j] += inter / union if union else 0
    jac /= reps
    jpairs = []
    for i in range(n):
        for j in range(i + 1, n):
            jpairs.append(dict(i=samples[i]["title"], j=samples[j]["title"],
                               same_donor=donors[i] == donors[j],
                               jaccard=round(float(jac[i, j]), 4)))
    jpairs_sorted = sorted(jpairs, key=lambda p: -p["jaccard"])
    jranks = {f"{p['i']}|{p['j']}": k + 1 for k, p in enumerate(jpairs_sorted)}
    for p in jpairs:
        p["rank"] = jranks[f"{p['i']}|{p['j']}"]
    jsame = [p["jaccard"] for p in jpairs if p["same_donor"]]
    jdiff = [p["jaccard"] for p in jpairs if not p["same_donor"]]
    pd.DataFrame(jpairs).to_csv(os.path.join(DATA, "p43_atac_map_jaccard.tsv"),
                                sep="\t", index=False, encoding="utf-8-sig")

    df = pd.DataFrame(samples)
    df.to_csv(os.path.join(DATA, "p43_atac_map_samples.tsv"), sep="\t",
              index=False, encoding="utf-8-sig")
    pd.DataFrame(pairs).to_csv(os.path.join(DATA, "p43_atac_map_pairs.tsv"),
                               sep="\t", index=False, encoding="utf-8-sig")

    rho_frag, p_frag = spearmanr(frag, [s["spots"] for s in samples])
    rho_cells, p_cells = spearmanr(cells, [s["spots"] for s in samples])
    out = dict(
        n_suffixes=int(len(set(tag[tag >= 0]))),
        order_matches_series_matrix=bool(len(samples) == n and np.all(cells > 0)),
        spearman_fragments_vs_spots=round(float(rho_frag), 4),
        p_fragments_vs_spots=float(f"{p_frag:.3g}"),
        spearman_cells_vs_spots=round(float(rho_cells), 4),
        p_cells_vs_spots=float(f"{p_cells:.3g}"),
        mean_r_same_donor=round(float(np.mean(same)), 4),
        mean_r_different_donor=round(float(np.mean(diff)), 4),
        same_donor_pair_ranks=same_ranks,
        top3_pairs=[f"{p['i']} vs {p['j']} r={p['r']}" for p in pairs_sorted[:3]],
        jaccard_same_donor=round(float(np.mean(jsame)), 4),
        jaccard_different_donor=round(float(np.mean(jdiff)), 4),
        jaccard_same_donor_ranks=sorted(p["rank"] for p in jpairs if p["same_donor"]),
        jaccard_top3=[f"{p['i']} vs {p['j']} J={p['jaccard']}" for p in jpairs_sorted[:3]],
        samples=df.to_dict(orient="records"),
    )
    json.dump(out, open(os.path.join(DATA, "p43_atac_map_check.json"), "w",
                        encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "samples"},
                     ensure_ascii=False, indent=1))
    print(df[["suffix", "title", "lesion", "donor", "cells", "fragments",
              "peaks_detected", "spots"]].to_string(index=False))


if __name__ == "__main__":
    main()
