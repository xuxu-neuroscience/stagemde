# -*- coding: utf-8 -*-
"""15: Figure 4 -- the detection floor, and what sets it.

A  every staged resource on one ruler (MDE80), coloured by the axis its labels describe.
B  MDE50 vs MDE80 per resource: the two population-scale boundaries.
C  the Macnair power curve, with the observed effect and the zone-axis floor marked.
D  same disease, same kind of tissue: the label's attachment point moves the floor 5x.
"""
import json
import os

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import fmt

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

COL = {"activity": "#0072B2", "area": "#E69F00", "cortex": "#009E73",
       "zone": "#CC79A7"}
LBL = {"activity": "activity stage", "area": "lesion area",
       "cortex": "cortical demyelination", "zone": "lesion zone"}


def panel(ax, letter, title, x=-0.13, y=1.05):
    ax.text(x, y, letter, transform=ax.transAxes, fontsize=9, fontweight="bold",
            va="top", ha="left")
    ax.set_title(title, loc="left", pad=4)


def check_overlap(fig):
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
    t1 = pd.read_csv(os.path.join(D, "table1_staged_resources.tsv"), sep="\t",
                     encoding="utf-8-sig")
    cur = json.load(open(os.path.join(D, "p8_macnair_curve.json"), encoding="utf-8"))
    obs = 0.0052

    t = t1.copy()
    t["short"] = t["resource"].str.replace(" 2025 (WM)", "", regex=False)
    reach = t[t["mde80"].notna()].sort_values("mde80")
    unreach = t[t["mde80"].isna()].sort_values("samples", ascending=False)
    order = list(reach["short"]) + list(unreach["short"])

    fig = plt.figure(figsize=(7.2, 6.4))
    gs = fig.add_gridspec(2, 2, hspace=0.62, wspace=0.42,
                          left=0.155, right=0.975, top=0.93, bottom=0.08)

    # ---------------- A: the ruler ----------------
    ax = fig.add_subplot(gs[:, 0])
    yy = np.arange(len(order))[::-1]
    for y, name in zip(yy, order):
        r = t[t["short"] == name].iloc[0]
        c = COL[r["stage_scheme"]]
        if pd.notna(r["mde80"]):
            ax.barh(y, 100 * r["mde80"], color=c, height=0.62)
            ax.text(100 * r["mde80"] + 1.2, y, fmt.pct1(r["mde80"]),
                    va="center", fontsize=6.3)
        else:
            ax.barh(y, 62, color="white", edgecolor=c, hatch="////", height=0.62, lw=0.7)
            ax.text(2.5, y, "unreachable", va="center", fontsize=6.1, color="#333333",
                    bbox=dict(facecolor="white", edgecolor="none", pad=1.2))
    ax.set_yticks(yy)
    ax.set_yticklabels(order)
    ax.set_xlim(0, 88)
    ax.set_xlabel("MDE$_{80}$: true stage effect detectable with 80% power (%)")
    ax.axvline(30, color="#B23A48", ls="--", lw=0.9, zorder=0)
    ax.text(30.8, yy[0] - 0.42, "30%", color="#B23A48", fontsize=6.2, va="top")
    handles = [plt.Rectangle((0, 0), 1, 1, color=COL[k]) for k in COL]
    ax.legend(handles, [LBL[k] for k in COL], loc="upper right", frameon=False,
              handlelength=1.0, borderaxespad=0.2)
    ax.set_ylim(-0.6, len(order) - 0.2)
    panel(ax, "A", "Every staged resource, one ruler", x=-0.16, y=1.03)

    # ---------------- B: two boundaries ----------------
    ax = fig.add_subplot(gs[0, 1])
    yy = np.arange(len(reach))[::-1]
    for y, (_, r) in zip(yy, reach.iterrows()):
        c = COL[r["stage_scheme"]]
        ax.plot([100 * r["mde50"], 100 * r["mde80"]], [y, y], color=c, lw=1.6,
                solid_capstyle="round", alpha=0.55)
        ax.plot(100 * r["mde50"], y, "o", ms=3.4, color="white", mec=c, mew=1.0, zorder=3)
        ax.plot(100 * r["mde80"], y, "o", ms=4.2, color=c, zorder=4)
    ax.set_yticks(yy)
    ax.set_yticklabels(list(reach["short"]), fontsize=6.0)
    ax.set_xlim(0, 66)
    ax.set_xlabel("effect size (%)")
    ax.axvline(30, color="#B23A48", ls="--", lw=0.8, zorder=0)
    ax.plot([], [], "o", ms=4.2, color="#555555", label="MDE$_{80}$")
    ax.plot([], [], "o", ms=3.4, color="white", mec="#555555", label="MDE$_{50}$")
    ax.legend(frameon=False, loc="lower right", handletextpad=0.2)
    panel(ax, "B", "Even odds vs 80% power")

    # ---------------- C: power curve ----------------
    ax = fig.add_subplot(gs[1, 1])
    xs = sorted((float(k), v) for k, v in cur["deltas"].items())
    ax.plot([100 * x for x, _ in xs], [v for _, v in xs], color=COL["activity"],
            lw=1.6, marker="o", ms=2.6)
    ax.axvline(100 * obs, color="#B23A48", lw=1.1)
    ax.text(100 * obs + 1.0, 0.30, "observed\n0.5%", color="#B23A48", fontsize=6.2)
    ax.axvline(100 * cur["mde80"], color="#333333", ls=":", lw=1.0)
    ax.text(100 * cur["mde80"] + 0.7, 0.62, "MDE$_{80}$\n28.7%", fontsize=6.2)
    ax.axhline(0.8, color="#999999", lw=0.6, ls=":")
    ax.axvline(5.9, color=COL["zone"], lw=1.0, ls="--")
    ax.text(6.4, 0.10, "zone axis\n5.9%", color=COL["zone"], fontsize=6.2)
    ax.set_xlim(0, 45)
    ax.set_ylim(0, 1.04)
    ax.set_xlabel("true stage effect (% of within-donor variance)")
    ax.set_ylabel("power")
    panel(ax, "C", "Macnair: nothing below 29% is caught")

    fig.savefig(os.path.join(FIG, "Fig4_detection_floor.png"))
    fig.savefig(os.path.join(FIG, "Fig4_detection_floor.pdf"))
    check_overlap(fig)
    print("wrote", os.path.join(FIG, "Fig4_detection_floor.png"))


if __name__ == "__main__":
    main()
