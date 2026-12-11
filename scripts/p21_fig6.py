# -*- coding: utf-8 -*-
"""21: Figure 6 -- does the label transfer, and does the model know when it cannot?

A  selective-prediction curves: accuracy among the most confident samples, by coverage.
B  the stage confusion matrix: which classes are ever recovered.
C  conformal set size against the miss rate alpha, per label.
D  leave-one-brain-bank-out: transfer accuracy against the majority baseline.
"""
import json
import os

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

COL = {"stage6": "#0072B2", "stage4_lesion": "#56B4E9", "lesion_vs_ctrl": "#E69F00",
       "diagnosis": "#009E73", "bank": "#CC79A7", "stage6_allcells": "#666666"}
GREY, BLUE, ORANGE = "#999999", "#0072B2", "#E69F00"
LBL = {"stage6": "lesion stage (6)", "stage4_lesion": "stage within lesions (4)",
       "lesion_vs_ctrl": "lesion vs control", "diagnosis": "diagnosis",
       "bank": "brain bank", "stage6_allcells": "stage, all cells"}


def panel(ax, letter, title, x=-0.13, y=1.05):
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
    sc = pd.read_csv(os.path.join(D, "p19_selective_curve.tsv"), sep="\t")
    conf = pd.read_csv(os.path.join(D, "p19_confusion_stage6.tsv"), sep="\t", index_col=0)
    sw = pd.read_csv(os.path.join(D, "p20_alpha_sweep.tsv"), sep="\t")
    lob = pd.read_csv(os.path.join(D, "p20_lobo.tsv"), sep="\t")
    tr = pd.read_csv(os.path.join(D, "p19_transfer.tsv"), sep="\t")

    fig = plt.figure(figsize=(7.2, 7.1))
    gs = fig.add_gridspec(3, 2, height_ratios=[1.0, 1.0, 0.72])
    axA = fig.add_subplot(gs[0, 0])
    axB = fig.add_subplot(gs[0, 1])
    axC = fig.add_subplot(gs[1, 0])
    axD = fig.add_subplot(gs[1, 1])
    axE = fig.add_subplot(gs[2, :])

    # ---- A: selective prediction ----
    chance = dict(zip(tr["label"], tr["chance"]))
    for lab in ["stage6", "stage4_lesion", "lesion_vs_ctrl", "diagnosis", "bank"]:
        s = sc[sc["label"] == lab]
        if s.empty:
            continue
        axA.plot(s["coverage"], s["accuracy"], "-o", ms=2.6, lw=1.2,
                 color=COL[lab], label=LBL[lab])
        if lab in ("stage6", "stage4_lesion"):
            axA.axhline(chance[lab], color=COL[lab], lw=0.7, ls=":", zorder=0)
    axA.set_xlabel("coverage (fraction of samples answered)")
    axA.set_ylabel("accuracy among answered")
    axA.set_xlim(0, 1.02)
    axA.set_ylim(0, 1.02)
    axA.legend(frameon=False, loc="lower left", ncol=1, handlelength=1.6)
    panel(axA, "A", "confidence carries no information for stage")
    axA.text(0.98, 0.96, "dotted: majority baseline", transform=axA.transAxes,
             ha="right", va="top", fontsize=5.8, color="#555555")

    # ---- B: confusion ----
    M = conf.to_numpy(float)
    Mn = M / np.maximum(M.sum(axis=1, keepdims=True), 1)
    im = axB.imshow(Mn, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    axB.set_xticks(range(len(conf.columns)))
    axB.set_xticklabels(conf.columns, rotation=0)
    axB.set_yticks(range(len(conf.index)))
    axB.set_yticklabels(conf.index)
    axB.set_xlabel("predicted")
    axB.set_ylabel("true stage")
    for i in range(Mn.shape[0]):
        for j in range(Mn.shape[1]):
            if M[i, j] == 0:
                continue
            axB.text(j, i, "%d" % M[i, j], ha="center", va="center", fontsize=5.8,
                     color="white" if Mn[i, j] > 0.55 else "#222222")
    axB.set_title("CIL is never recovered (0/13)", loc="left", pad=4)
    axB.text(-0.13, 1.05, "B", transform=axB.transAxes, fontsize=9, fontweight="bold",
             va="top", ha="left")
    cb = fig.colorbar(im, ax=axB, fraction=0.046, pad=0.02)
    cb.set_label("row fraction", fontsize=6)
    cb.ax.tick_params(labelsize=5.5)

    # ---- C: alpha sweep ----
    K = {"stage6": 6, "stage4_lesion": 4, "diagnosis": 2, "bank": 3}
    for lab in ["stage6", "stage4_lesion", "diagnosis", "bank"]:
        s = sw[sw["label"] == lab].sort_values("alpha")
        if s.empty:
            continue
        axC.plot(s["alpha"], s["mean_set_size"], "-o", ms=2.8, lw=1.2,
                 color=COL[lab], label=LBL[lab])
        axC.axhline(K[lab], color=COL[lab], lw=0.6, ls=":", zorder=0)
    axC.set_xscale("log")
    axC.invert_xaxis()
    axC.set_xlabel(r"conformal miss rate $\alpha$ (right = stricter)")
    axC.set_ylabel("mean prediction-set size")
    axC.set_ylim(0.8, 6.4)
    axC.legend(frameon=False, loc="upper left", handlelength=1.6)
    panel(axC, "C", r"at $\alpha$=0.1 a stage set is the whole label space")
    axC.text(0.98, 0.06, "dotted: number of classes", transform=axC.transAxes,
             ha="right", va="bottom", fontsize=5.8, color="#555555")

    # ---- D: leave-one-bank-out ----
    sub = lob[lob["label"].isin(["stage6", "stage4_lesion"])].copy()
    order = ["Amsterdam BB", "UK MS TB", "Edinburgh BB"]
    sub["bank_ord"] = sub["holdout"].map({b: i for i, b in enumerate(order)})
    sub = sub.sort_values(["label", "bank_ord"])
    ypos, labels = [], []
    y = 0.0
    for lab in ["stage6", "stage4_lesion"]:
        s = sub[sub["label"] == lab]
        for _, r in s.iterrows():
            axD.plot([r["chance"], r["top1"]], [y, y], "-", color=COL[lab], lw=1.0, alpha=0.7)
            axD.plot(r["chance"], y, "o", ms=3.4, mfc="white", mec=COL[lab], mew=1.0)
            axD.plot(r["top1"], y, "o", ms=4.0, color=COL[lab])
            if r["top1"] < r["chance"]:
                axD.annotate("below chance", (r["top1"], y), xytext=(6, -1),
                             textcoords="offset points", fontsize=5.6, color="#B23A48",
                             va="center")
            ypos.append(y)
            labels.append("%s\n%s" % (r["holdout"].replace(" BB", ""), LBL[lab].split(" (")[0]))
            y -= 1.0
        y -= 0.4
    axD.set_yticks(ypos)
    axD.set_yticklabels(labels, fontsize=5.8)
    axD.set_xlabel("top-1 accuracy (open = majority baseline)")
    axD.set_xlim(0, 1.0)
    axD.set_ylim(y + 0.6, 0.6)
    panel(axD, "D", "held-out brain bank: transfer at or below chance")

    # ---- E: cross-study transfer ----
    cc = json.load(open(os.path.join(D, "p25_crosscohort.json"), encoding="utf-8"))
    six, four = cc["schemes"]["six"], cc["schemes"]["four"]
    rev = cc["reverse"]["rev_four"]
    ci = cc["cohort_identity"]
    rowsE = [
        ("Macnair -> GSE118257\nsix stages", six["acc"], six["baseline"], GREY),
        ("Macnair -> GSE118257\nlesion stages only", four["acc"], four["baseline"], BLUE),
        ("GSE118257 -> Macnair\nlesion stages only", rev["acc"], rev["baseline"], BLUE),
        ("cohort identity\n(control)", ci["top1"], ci["chance"], ORANGE),
    ]
    for i, (name, acc, base, col) in enumerate(rowsE):
        y = i
        axE.plot([base, acc], [y, y], "-", color=col, lw=1.1, alpha=0.75, zorder=2)
        axE.plot(base, y, "o", ms=3.8, mfc="white", mec=col, mew=1.1, zorder=3)
        axE.plot(acc, y, "o", ms=4.6, color=col, zorder=3)
        axE.annotate("%.3f" % acc, (acc, y), xytext=(0, 6), textcoords="offset points",
                     fontsize=5.6, color=col, ha="center")
    axE.set_yticks(range(len(rowsE)))
    axE.set_yticklabels([r[0] for r in rowsE], fontsize=6.0)
    axE.set_xlim(0, 1.06)
    axE.set_ylim(-0.6, len(rowsE) - 0.25)
    axE.set_xlabel("top-1 accuracy (open = majority baseline of the target set)")
    panel(axE, "E", "across studies the stage model answers a constant; cohort identity is decodable", x=-0.30)

    fig.tight_layout(pad=0.6, h_pad=1.1, w_pad=1.2)
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(FIG, "Fig6_transfer.%s" % ext), bbox_inches="tight")
    check(fig)
    print("wrote", os.path.join(FIG, "Fig6_transfer.png"))


if __name__ == "__main__":
    main()
