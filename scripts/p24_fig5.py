# -*- coding: utf-8 -*-
"""24: Figure 5 -- other modalities, and proof that the assays are not blind.

A  what each modality could have excluded: observed R2 against its permutation 95th pct.
B  cortical demyelination positive control: composition shift by cell type.
C  the MDE framework predicts which composition contrasts can be significant.
D  the snATAC spectrum: the first component is depth, and it is dropped.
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
sys.path.insert(0, BASE)
from stagemde.core import two_group_mde  # noqa: E402

BLUE, RED, GREEN, GREY = "#0072B2", "#B23A48", "#009E73", "#666666"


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


def main():
    atac = json.load(open(os.path.join(D, "p3_atac_lsi2.json"), encoding="utf-8"))
    vis = json.load(open(os.path.join(D, "p5_gse277435.json"), encoding="utf-8"))
    pos = json.load(open(os.path.join(D, "p7c_gse277430_composition.json"), encoding="utf-8"))

    fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.6))
    (axA, axB), (axC, axD) = axes

    # ---- A: what each modality could exclude ----
    rows = [("snATAC (7 / 4)", atac["r2_lesion"], atac["null_p95"], atac["p"]),
            ("Visium, all tissue (12 / 7)", vis["all"]["r2"], vis["all"]["null_p95"], vis["all"]["p"]),
            ("Visium, WM only (6 / 3)", vis["WM_only"]["r2"], vis["WM_only"]["null_p95"],
             vis["WM_only"]["p"])]
    y = np.arange(len(rows))[::-1]
    for yy, (lab, obs, p95, p) in zip(y, rows):
        axA.plot([obs, p95], [yy, yy], "-", color=GREY, lw=1.0, zorder=1)
        axA.plot(p95, yy, "|", ms=11, mew=1.6, color=RED, zorder=2)
        axA.plot(obs, yy, "o", ms=4.6, color=BLUE, zorder=3)
        axA.text(p95 + 0.012, yy, "cannot exclude\nbelow %.0f%%" % (100 * p95),
                 va="center", fontsize=5.8, color=RED)
        axA.text(obs - 0.012, yy, "%.0f%%" % (100 * obs), va="center", ha="right",
                 fontsize=5.8, color=BLUE)
    axA.set_yticks(y)
    axA.set_yticklabels([r[0] for r in rows], fontsize=6.0)
    axA.set_xlim(0, 0.78)
    axA.set_ylim(-0.6, len(rows) - 0.4)
    axA.set_xlabel("unique lesion R$^2$ (observed: dot, null 95th: tick)")
    panel(axA, "A", "observed versus what the design could resolve")

    # ---- B: positive control ----
    plist = pos["demyelinated cortex_vs_myelinated cortex"]
    df = pd.DataFrame(plist)
    df = df.reindex(df["diff"].abs().sort_values(ascending=False).index).head(6)
    yy = np.arange(len(df))[::-1]
    for i, (_, r) in zip(yy, df.iterrows()):
        axB.plot([r["mean_b"], r["mean_a"]], [i, i], "-", color=GREY, lw=0.9)
        axB.plot(r["mean_b"], i, "o", ms=3.8, color=GREY, mfc="white")
        axB.plot(r["mean_a"], i, "o", ms=4.4, color=GREEN)
        star = "***" if r["p_exact"] < 0.001 else ("*" if r["p_exact"] < 0.05 else "n.s.")
        axB.text(max(r["mean_a"], r["mean_b"]) + 0.012, i, star, va="center", fontsize=6.0,
                 color="#333333")
    axB.set_yticks(yy)
    axB.set_yticklabels([r["celltype"] for _, r in df.iterrows()], fontsize=6.0)
    axB.set_xlabel("fraction of nuclei (open: myelinated cortex, filled: demyelinated)")
    axB.set_xlim(0, max(df[["mean_a", "mean_b"]].to_numpy().max() + 0.12, 0.45))
    panel(axB, "B", "cortical demyelination: OLIGO -27 points, p = 0.0006")

    # ---- C: MDE prediction vs observed ----
    cases = [("GSE277430 OLIGO\n7 vs 6 donors", 7, 6, 0.16, 0.271),
             ("Macnair OPC, AL vs RL\n14 vs 8 donors", 14, 8, 0.027, 0.018)]
    yy = np.arange(len(cases))[::-1]
    for i, (lab, n1, n2, sd, obs) in zip(yy, cases):
        mde = two_group_mde(n1, n2, sd=sd)["mde"]
        axC.plot([0, max(mde, obs)], [i, i], "-", color="#DDDDDD", lw=1.0, zorder=0)
        axC.plot([mde, obs], [i - 0.12, i + 0.12], "-", color=GREY, lw=1.0)
        axC.plot(mde, i - 0.12, "v", ms=4.4, color=RED)
        axC.plot(obs, i + 0.12, "o", ms=4.4, color=GREEN)
        axC.text(max(mde, obs) + 0.012, i, "predicted %.3f / observed %.3f"
                 % (mde, obs), va="center", fontsize=5.8, color="#333333")
    axC.set_yticks(yy)
    axC.set_yticklabels([c[0] for c in cases], fontsize=6.0)
    axC.set_xlim(0, 0.46)
    axC.set_ylim(-0.6, len(cases) - 0.4)
    axC.set_xlabel("absolute composition difference")
    panel(axC, "C", "the floor predicts which contrasts survive")
    axC.text(0.02, 0.03, "red: MDE80   green: observed difference",
             transform=axC.transAxes, fontsize=5.6, color="#555555")

    # ---- D: snATAC spectrum ----
    v = np.array(atac["lsi_var"], float)
    axD.bar(np.arange(len(v)), v * 100, color=[RED] + [BLUE] * (len(v) - 1))
    axD.set_xlabel("LSI component")
    axD.set_ylabel("variance explained (%)")
    axD.set_xticks(range(len(v)))
    axD.set_xticklabels(["%d" % (i + 1) for i in range(len(v))], fontsize=5.8)
    panel(axD, "D", "component 1 is depth (%.0f%%) and is dropped" % (100 * v[0]))
    axD.text(1.6, v[1] * 100 + 3, "analysis uses LSI2-12", fontsize=5.8, color=BLUE)

    fig.tight_layout(pad=0.6, h_pad=1.2, w_pad=1.4)
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(FIG, "Fig5_modalities.%s" % ext), bbox_inches="tight")
    check(fig)
    print("wrote", os.path.join(FIG, "Fig5_modalities.png"))


if __name__ == "__main__":
    main()
