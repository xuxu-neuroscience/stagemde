# -*- coding: utf-8 -*-
"""从 wm_all_counts.npz 建 pseudobulk（OL / 全部细胞），产出迁移器的输入。

用一次稀疏指示矩阵乘法代替逐样本布尔索引：S(n_samples x n_cells) @ Z(n_cells x genes)。
"""
import os, sys, time
import numpy as np
import pandas as pd
import scipy.sparse as sp

MS = os.environ.get("MS_ANALYSIS") or os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "MS", "analysis"))
D = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
LOG = os.path.join(D, "p17_pseudobulk.log")


def say(*a):
    msg = " ".join(str(x) for x in a)
    print(msg, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")


t0 = time.time()
open(LOG, "w", encoding="utf-8").close()

COLS = ["sample_id_anon", "individual_id_anon", "type_broad", "lesion_type",
        "sample_source", "diagnosis", "exclude_pseudobulk"]
meta = pd.read_csv(os.path.join(MS, "wm_all_cells_meta.csv"), usecols=COLS)
say("cells %d  (%.0fs)" % (len(meta), time.time() - t0))

flag = meta["exclude_pseudobulk"].astype(str).str.lower().isin(["true", "1"])
keep = (~flag).to_numpy()
say("flagged for pseudobulk exclusion: %d" % (~keep).sum())

Z = sp.load_npz(os.path.join(MS, "wm_all_counts.npz")).tocsc()
genes = pd.read_csv(os.path.join(MS, "genes_meta.csv"))
symbols = genes["symbol"].astype(str).to_numpy()
say("matrix %s  genes %d  (%.0fs)" % (Z.shape, len(symbols), time.time() - t0))

samples = sorted(meta["sample_id_anon"].unique())
sidx = pd.Index(samples).get_indexer(meta["sample_id_anon"])
donor = meta["individual_id_anon"].to_numpy()
stage = meta["lesion_type"].to_numpy()
bank = meta["sample_source"].to_numpy()
diag = meta["diagnosis"].to_numpy()
is_ol = (meta["type_broad"].to_numpy() == "Oligodendrocytes")
say("samples %d  donors %d  OL cells %d" % (len(samples), len(set(donor)), is_ol.sum()))


def pseudobulk(cell_mask, tag):
    t = time.time()
    rows = np.where(cell_mask & keep)[0]
    S = sp.csr_matrix((np.ones(len(rows), dtype=np.float32), (sidx[rows], rows)),
                      shape=(len(samples), Z.shape[0]))
    P = np.asarray((S @ Z).todense(), dtype=np.float64)
    cpm = P / np.maximum(P.sum(axis=1, keepdims=True), 1) * 1e6
    lg = np.log1p(cpm)
    det = (cpm >= 1).mean(axis=0)
    m = det >= 0.25
    lg, sym = lg[:, m], symbols[m]
    var = lg.var(axis=0)
    # 同名 symbol 保留方差最大的一列
    seen, cols = set(), []
    for j in np.argsort(-var):
        s = sym[j]
        if s in ("nan", "") or s in seen:
            continue
        seen.add(s)
        cols.append(j)
        if len(cols) >= 20000:
            break
    cols = np.array(cols)
    X = lg[:, cols]
    df = pd.DataFrame(X, columns=sym[cols])
    df.insert(0, "sample", samples)
    out = os.path.join(D, "pb_%s.tsv.gz" % tag)
    df.to_csv(out, sep="\t", index=False, compression="gzip")
    say("%s: %d samples x %d genes -> %s  (%.0fs)" % (tag, df.shape[0], df.shape[1] - 1, out, time.time() - t))
    return df


ol_df = pseudobulk(is_ol, "ol")
all_df = pseudobulk(np.ones(len(meta), dtype=bool), "all")

# 设计表：每样本一行
des = (pd.DataFrame({"sample": meta["sample_id_anon"], "donor": donor, "stage": stage,
                     "bank": bank, "diagnosis": diag, "is_ol": is_ol})
       .groupby("sample", as_index=False)
       .agg(donor=("donor", "first"), stage=("stage", "first"), bank=("bank", "first"),
            diagnosis=("diagnosis", "first"), n_cells=("is_ol", "size"), n_ol=("is_ol", "sum")))
des["sample"] = pd.Categorical(des["sample"], categories=samples, ordered=True)
des = des.sort_values("sample")
des.to_csv(os.path.join(D, "pb_design.tsv"), sep="\t", index=False, encoding="utf-8-sig")
say("design: %d samples x %d donors" % (len(des), des["donor"].nunique()))
say(des.groupby("stage").agg(n=("sample", "size"), donors=("donor", "nunique")).to_string())
say(des.groupby("bank").agg(n=("sample", "size"), donors=("donor", "nunique")).to_string())
say("done %.0fs" % (time.time() - t0))
