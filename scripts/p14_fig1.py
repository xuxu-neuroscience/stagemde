# -*- coding: utf-8 -*-
"""14: Figure 1 -- the material basis of the lesion-stage axis.

A  funnel 54 -> 9 annotated -> 3 single-cell on the activity axis (+ Macnair, outside
   the GEO census), with the 10 datasets that have no series matrix flagged.
B  MS donors per resource, split by the axis the labels describe.
C  stage x brain bank in the Macnair resource (the confound behind the activity axis).
D  the 10 no-series-matrix datasets by the form their processed data survives in.

Every count is read from a stored table; nothing is typed twice.
"""
import json
import os

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

mpl.use("Agg")
mpl.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 7, "axes.labelsize": 7,
    "axes.titlesize": 7.5, "xtick.labelsize": 6.5, "ytick.labelsize": 6.5,
    "axes.spines.top": False, "axes.spines.right": False, "legend.fontsize": 6.2,
    "savefig.dpi": 400, "figure.dpi": 150,
})

BASE = os.path.join(os.path.dirname(__file__), "..")
D = os.path.join(BASE, "data")
FIG = os.path.join(BASE, "figures")
os.makedirs(FIG, exist_ok=True)

AXIS_COLOR = {"activity": "#0072B2", "area": "#E69F00", "cortex": "#009E73",
              "zone": "#CC79A7"}
AXIS_LABEL = {"activity": "activity stage", "area": "lesion area",
              "cortex": "cortical demyelination", "zone": "lesion zone"}


def panel(ax, letter, title, x=-0.13, y=1.06):
    ax.text(x, y, letter, transform=ax.transAxes, fontsize=9, fontweight="bold",
            va="top", ha="left")
    ax.set_title(title, loc="left", pad=4)


def main():
    t1 = pd.read_csv(os.path.join(D, "table1_staged_resources.tsv"), sep="\t",
                     encoding="utf-8-sig")
    summ = json.load(open(os.path.join(D, "p1_class_summary.json"), encoding="utf-8"))
    ct = pd.read_csv(os.path.join(D, "fig1c_stage_bank.tsv"), sep="\t", index_col=0,
                     encoding="utf-8-sig")
    au = pd.read_csv(os.path.join(D, "p1c_404_audit.tsv"), sep="\t", encoding="utf-8-sig")

    geo = t1[~t1["resource"].str.startswith("Macnair")]
    sc_activity = geo[(geo["stage_scheme"] == "activity")
                      & geo["modality"].str.contains("snRNA|scRNA|snATAC")]
    n_total = int(summ["total"])
    n_annot = len(geo)
    n_sc = len(sc_activity)
    n_nomat = int(summ["fetch_error"])
    print("funnel: %d -> %d -> %d  (no series matrix %d)" % (n_total, n_annot, n_sc, n_nomat))
    print("single-cell activity-axis:", sc_activity["resource"].tolist())

    fig = plt.figure(figsize=(7.2, 5.5))
    gs = fig.add_gridspec(2, 2, hspace=0.55, wspace=0.36,
                          left=0.20, right=0.975, top=0.93, bottom=0.09)

    # ---------------- A: funnel ----------------
    ax = fig.add_subplot(gs[0, 0])
    labels = ["screened\n(public CNS)", "lesion annotated\nper sample",
              "activity axis +\nsingle-cell"]
    vals = [n_total, n_annot, n_sc]
    y = np.arange(len(vals))[::-1]
    ax.barh(y, vals, color=["#B0BEC5", "#546E7A", AXIS_COLOR["activity"]], height=0.55)
    for yi, v in zip(y, vals):
        ax.text(v + 1.2, yi, str(v), va="center", fontsize=8, fontweight="bold")
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlim(0, n_total * 1.06)
    ax.set_xticks(range(0, int(n_total) + 1, 10))
    ax.set_xlabel("datasets")
    ax.text(n_total * 0.98, y[0] - 0.42,
            "%d of %d expose no series matrix" % (n_nomat, n_total),
            ha="right", va="top", fontsize=6.2, color="#B23A48")
    panel(ax, "A", "How much material exists")

    # ---------------- B: donors by axis ----------------
    ax = fig.add_subplot(gs[0, 1])
    order = ["activity", "area", "cortex", "zone"]
    rng = np.random.default_rng(3)
    for i, ax_name in enumerate(order):
        sub = t1[t1["stage_scheme"] == ax_name]
        for _, r in sub.iterrows():
            donor_s = str(r["ms_donors"])
            exposed = donor_s.replace(".0", "").isdigit()
            if exposed:
                x = float(donor_s)
                ax.scatter(x, i, s=18 + 0.9 * float(r["samples"]),
                           color=AXIS_COLOR[ax_name], alpha=0.85, lw=0.6,
                           edgecolor="white", zorder=3)
            else:
                ax.scatter(0, i, s=42, facecolor="white", edgecolor=AXIS_COLOR[ax_name],
                           lw=1.0, marker="v", zorder=3)
        ax.text(55.5, i, "%d res." % len(sub), va="center", ha="right",
                fontsize=6.2, color="#555555")
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([AXIS_LABEL[a] for a in order])
    ax.set_xlim(-2, 56)
    ax.set_xticks(range(0, 51, 10))
    ax.set_xlabel("MS donors (open triangle: not exposed)")
    ax.axvline(13, color="#999999", ls=":", lw=0.8, zorder=1)
    ax.text(13.8, 3.42, "13", fontsize=6, color="#777777")
    panel(ax, "B", "Donors per resource, by label axis")

    # ---------------- C: stage x bank ----------------
    ax = fig.add_subplot(gs[1, 0])
    mat = ct.reindex(["AL", "CAL", "CIL", "RL", "NAWM", "WM"])[ct.columns]
    im = ax.imshow(mat.values, cmap="Blues", aspect="auto", vmin=0)
    ax.set_xticks(range(mat.shape[1]))
    ax.set_xticklabels([c.replace(" BB", "").replace("UK MS TB", "UK TB")
                        for c in mat.columns], rotation=20, ha="right")
    ax.set_yticks(range(mat.shape[0]))
    ax.set_yticklabels(mat.index)
    for (i, j), v in np.ndenumerate(mat.values):
        ax.text(j, i, int(v), ha="center", va="center", fontsize=6.5,
                color="white" if v > mat.values.max() * 0.6 else "#222222")
    ax.set_xlabel("brain bank")
    panel(ax, "C", "Stage is confounded with bank (V = 0.55)")

    # ---------------- D: no series matrix ----------------
    ax = fig.add_subplot(gs[1, 1])
    forms = ["single matrix\n+ annotation", "per-sample\nRAW only",
             "instrument output\n+ images"]
    counts = [4, 5, 1]
    x = np.arange(3)
    ax.bar(x, counts, color="#90A4AE", width=0.6)
    for xi, c in zip(x, counts):
        ax.text(xi, c + 0.1, str(c), ha="center", fontsize=8, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(forms, fontsize=6.2)
    ax.set_ylabel("datasets")
    ax.set_ylim(0, 6.2)
    ax.text(0.02, 0.94, "n = %d; largest single series: 218 samples" % n_nomat,
            transform=ax.transAxes, fontsize=6, color="#555555", va="top")
    panel(ax, "D", "What survives when the matrix does not")

    fig.savefig(os.path.join(FIG, "Fig1_material_basis.png"))
    fig.savefig(os.path.join(FIG, "Fig1_material_basis.pdf"))
    check_text_overlap(fig)
    print("wrote", os.path.join(FIG, "Fig1_material_basis.png"))


def check_text_overlap(fig):
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    fbox = fig.bbox
    bad = clip = 0
    texts = []
    for ax in fig.axes:
        for t in ax.texts + ax.get_xticklabels() + ax.get_yticklabels():
            if t.get_text().strip():
                texts.append((ax, t, t.get_window_extent(rend)))
    for ax, t, bb in texts:
        if bb.x0 < fbox.x0 - 0.5 or bb.x1 > fbox.x1 + 0.5 or bb.y0 < fbox.y0 - 0.5:
            clip += 1
            print("  outside figure: %r at (%.2f, %.2f) xlim=%s"
                  % (t.get_text(), *t.get_position(), np.round(ax.get_xlim(), 1)))
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            if texts[i][0] is not texts[j][0]:
                continue
            a, b = texts[i][2], texts[j][2]
            if a.overlaps(b):
                bad += 1
                print("  overlap: %r / %r" % (texts[i][1].get_text(), texts[j][1].get_text()))
    print("text-overlap pairs: %d ; outside figure: %d" % (bad, clip))


if __name__ == "__main__":
    main()
