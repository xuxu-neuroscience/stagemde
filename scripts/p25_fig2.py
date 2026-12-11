# -*- coding: utf-8 -*-
"""25: Figure 2 -- inside the largest resource, what explains the transcriptome.

A  variance partition per cell type: unique stage, unique donor, shared, residual.
B  permutation nulls for OL: the observed unique stage sits below its own null.
C  per-PC R2: donor dominates on every component, stage on none.
D  every cell type on one plane: unique donor against unique stage.

The null distribution is recomputed here with the same pipeline that produced the
published point estimates (p2_variance), so the comparison is on one scale.
"""
import json
import os
import sys

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

mpl.use("Agg")
mpl.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 7, "axes.labelsize": 7,
    "axes.titlesize": 7.5, "xtick.labelsize": 6.5, "ytick.labelsize": 6.5,
    "axes.spines.top": False, "axes.spines.right": False, "legend.fontsize": 6.0,
    "savefig.dpi": 400, "figure.dpi": 150,
})

BASE = os.path.join(os.path.dirname(__file__), "..")
D = os.path.join(BASE, "data")
FIG = os.path.join(BASE, "figures")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p2_variance as P  # noqa: E402

BLUE, RED, ORANGE, GREEN, GREY = "#0072B2", "#B23A48", "#E69F00", "#009E73", "#999999"
N_PERM = 500


def panel(ax, letter, title, x=-0.15, y=1.05):
    ax.text(x, y, letter, transform=ax.transAxes, fontsize=9, fontweight="bold",
            va="top", ha="left")
    ax.set_title(title, loc="left", pad=4)


def check(fig):
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    fbox = fig.bbox
    bad = clip = 0
    for ax in fig.axes:
        ts = [t for t in ax.texts if t.get_text().strip()]
        bb = [(t, t.get_window_extent(rend)) for t in ts]
        for t, b in bb:
            if b.x0 < fbox.x0 - 0.5 or b.x1 > fbox.x1 + 0.5:
                clip += 1
                print("  outside figure: %r" % t.get_text())
        for i in range(len(bb)):
            for j in range(i + 1, len(bb)):
                if bb[i][1].overlaps(bb[j][1]):
                    bad += 1
                    print("  overlap: %r / %r" % (bb[i][0].get_text(), bb[j][0].get_text()))
    print("text-overlap pairs: %d ; outside figure: %d" % (bad, clip))


def build(mask, mat, meta, genes):
    pb, design = P.pseudobulk(mat, meta, mask)
    x = P.cpm_log(pb)
    keep = (x > 0).mean(0) >= 0.5
    x = x[:, keep]
    z = (x - x.mean(0)) / (x.std(0) + 1e-9)
    u, s, vt = np.linalg.svd(z, full_matrices=False)
    pcs = u[:, :20] * s[:20]
    w = (s ** 2 / (s ** 2).sum())[:20]
    return pb, design, pcs, w, int(keep.sum())


def nulls(pcs, w, design, n_perm=N_PERM, seed=42):
    stage = design["lesion_type"].values
    donor = design["individual_id_anon"].values
    one = P.one(stage)
    Xd, Xs = P.dmat(donor), P.dmat(stage)

    def weighted(v):
        return float((v * w).sum() / w.sum())

    def u_stage(Xs_):
        rj = np.array([P.r2_ols(pcs[:, j], np.hstack([one, Xs_, Xd])) for j in range(20)])
        rd = np.array([P.r2_ols(pcs[:, j], np.hstack([one, Xd])) for j in range(20)])
        return weighted(np.clip(rj - rd, 0, None))

    def u_donor(Xd_):
        rj = np.array([P.r2_ols(pcs[:, j], np.hstack([one, Xs, Xd_])) for j in range(20)])
        rs = np.array([P.r2_ols(pcs[:, j], np.hstack([one, Xs])) for j in range(20)])
        return weighted(np.clip(rj - rs, 0, None))

    obs_s, obs_d = u_stage(Xs), u_donor(Xd)
    rng = np.random.default_rng(seed)
    ns, nd = [], []
    for _ in range(n_perm):
        ns.append(u_stage(P.dmat(rng.permutation(stage))))
        nd.append(u_donor(P.dmat(rng.permutation(donor))))
    ns, nd = np.array(ns), np.array(nd)
    return dict(obs_stage=obs_s, obs_donor=obs_d, null_stage=ns, null_donor=nd,
                p_stage=float((ns >= obs_s).mean()), p_donor=float((nd >= obs_d).mean()))


def main():
    mat, meta, genes = P.load()
    print("loaded", mat.shape)
    res = {}
    for label, mask in [("OL", meta["type_broad"].values == "Oligodendrocytes"),
                        ("ALL", np.ones(len(meta), bool))]:
        pb, design, pcs, w, ngenes = build(mask, mat, meta, genes)
        r = nulls(pcs, w, design)
        r.update({"n_samples": int(len(design)),
                  "n_donors": int(design["individual_id_anon"].nunique()),
                  "genes": ngenes})
        print("%s: obs stage %.4f (p=%.3f) donor %.4f (p=%.3f) | null stage mean %.4f p95 %.4f"
              % (label, r["obs_stage"], r["p_stage"], r["obs_donor"], r["p_donor"],
                 r["null_stage"].mean(), np.quantile(r["null_stage"], .95)))
        res[label] = r

    with open(os.path.join(D, "p25_null.json"), "w", encoding="utf-8") as f:
        json.dump({k: {kk: (vv.tolist() if isinstance(vv, np.ndarray) else vv)
                       for kk, vv in v.items()} for k, v in res.items()},
                  f, ensure_ascii=False, indent=1)

    # ---- figure ----
    summ = pd.read_json(os.path.join(D, "p2_variance_summary.json"))
    pc = pd.read_csv(os.path.join(D, "p2_variance_OL.tsv"), sep="\t")

    fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.6))
    (axA, axB), (axC, axD) = axes

    # A: stacked partition
    s = summ.sort_values("w_unique_donor").reset_index(drop=True)
    uniq_s = s["w_unique_stage"].to_numpy(float)
    uniq_d = s["w_unique_donor"].to_numpy(float)
    joint = np.clip(s["w_joint"].to_numpy(float) - uniq_s - uniq_d, 0, None)
    resid = np.clip(1 - s["w_joint"].to_numpy(float), 0, None)
    x = np.arange(len(s))
    axA.bar(x, uniq_s * 100, color=BLUE, label="unique stage")
    axA.bar(x, uniq_d * 100, bottom=uniq_s * 100, color=ORANGE, label="unique donor")
    axA.bar(x, joint * 100, bottom=(uniq_s + uniq_d) * 100, color="#CCCCCC",
            label="shared / other")
    axA.bar(x, resid * 100, bottom=(uniq_s + uniq_d + joint) * 100, color="#EEEEEE",
            label="unexplained")
    axA.set_xticks(x)
    axA.set_xticklabels([str(v).replace("Oligodendrocytes", "OL").replace("Astrocytes", "AST")
                         .replace("Microglia", "MG").replace("OPCs + COPs", "OPC/COP")
                         for v in s["label"]], rotation=40, ha="right", fontsize=5.6)
    axA.set_ylabel("share of total variance (%)")
    axA.set_ylim(0, 104)
    axA.legend(frameon=False, loc="upper left", ncol=2, columnspacing=1.0)
    panel(axA, "A", "donor, not stage, occupies the variance")

    # B: null distribution for stage
    ns = np.array(res["OL"]["null_stage"])
    axB.hist(ns * 100, bins=26, color=BLUE, alpha=0.60, label="null: stage labels shuffled")
    axB.axvline(res["OL"]["obs_stage"] * 100, color=RED, lw=1.6)
    axB.text(res["OL"]["obs_stage"] * 100 + 0.12, axB.get_ylim()[1] * 0.80,
             "observed 0.5%%\np = %.2f" % res["OL"]["p_stage"], fontsize=6.0, color=RED)
    axB.set_xlabel("unique stage R$^2$ (%)")
    axB.set_ylabel("permutations")
    axB.legend(frameon=False, loc="upper right")
    panel(axB, "B", "OL: the observed stage effect sits below its own null")
    axB.text(0.02, 0.55,
             "unique donor: %.1f%%, p %s\n(null mean %.1f%%, %d permutations)"
             % (res["OL"]["obs_donor"] * 100,
                "< 0.002" if res["OL"]["p_donor"] == 0 else "= %.2f" % res["OL"]["p_donor"],
                np.mean(res["OL"]["null_donor"]) * 100, N_PERM),
             transform=axB.transAxes, fontsize=5.8, color="#444444", va="top")

    # C: per-PC
    pc20 = pc[pc["pc"] <= 20]
    xx = np.arange(len(pc20))
    axC.bar(xx - 0.2, pc20["r2_donor"] * 100, 0.4, color=ORANGE, label="donor")
    axC.bar(xx + 0.2, pc20["r2_stage"] * 100, 0.4, color=BLUE, label="stage")
    axC.set_xticks(xx[::2])
    axC.set_xticklabels(pc20["pc"].to_numpy()[::2], fontsize=5.8)
    axC.set_xlabel("principal component")
    axC.set_ylabel("adjusted R$^2$ (%)")
    axC.legend(frameon=False, loc="upper right")
    panel(axC, "C", "donor dominates on every component")

    # D: the plane
    for _, r in summ.iterrows():
        axD.plot(r["w_unique_donor"] * 100, r["w_unique_stage"] * 100, "o", ms=4.2,
                 color=ORANGE if r["label"] == "Oligodendrocytes" else BLUE)
        name = (str(r["label"]).replace("Oligodendrocytes", "OL").replace("Astrocytes", "AST")
                .replace("Microglia", "MG").replace("OPCs + COPs", "OPC/COP"))
        axD.annotate(name, (r["w_unique_donor"] * 100, r["w_unique_stage"] * 100),
                     xytext=(3, 2), textcoords="offset points", fontsize=5.4, color="#444444")
    axD.set_xlabel("unique donor R$^2$ (%)")
    axD.set_ylabel("unique stage R$^2$ (%)")
    axD.set_ylim(-0.3, 3.2)
    panel(axD, "D", "all cell types, one plane")

    fig.tight_layout(pad=0.6, h_pad=1.2, w_pad=1.4)
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(FIG, "Fig2_variance.%s" % ext), bbox_inches="tight")
    check(fig)
    print("wrote", os.path.join(FIG, "Fig2_variance.png"))


if __name__ == "__main__":
    main()
