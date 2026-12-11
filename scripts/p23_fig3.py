# -*- coding: utf-8 -*-
"""23: Figure 3 -- the null is not an artefact of averaging.

A  seven MOL substates: unique stage against the permutation null, with donor R2.
B  six-state marker scores per cluster: every Oligo cluster is MOL.
C  OPC fraction by stage, cell-weighted versus donor-weighted.
D  73 donor-by-stage groups: the gradient disappears when donors are the unit.
"""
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
BLUE, RED, GREY = "#0072B2", "#B23A48", "#666666"
STAGE_ORDER = ["WM", "NAWM", "AL", "CAL", "CIL", "RL"]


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
    sub = pd.read_csv(os.path.join(D, "p2b_ol_substates.tsv"), sep="\t")
    six = pd.read_csv(os.path.join(D, "p2c_ol_sixstate.tsv"), sep="\t")
    comp = pd.read_csv(os.path.join(D, "p2d_composition.tsv"), sep="\t")

    fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.6))
    (axA, axB), (axC, axD) = axes

    # ---- A: substates ----
    s = sub.sort_values("unique_stage")
    y = np.arange(len(s))
    axA.axvspan(-0.05, 0.0, color="#F2E3E6", zorder=0)
    for i, (_, r) in enumerate(s.iterrows()):
        axA.plot([min(r["unique_stage"], 0), max(r["unique_stage"], 0)], [i, i],
                 color=GREY, lw=0.7, zorder=1)
        axA.plot(r["unique_stage"], i, "o", ms=4.0, color=RED, zorder=3)
        axA.plot(r["null_p95"], i, "|", ms=8, color=BLUE, mew=1.2, zorder=2)
        axA.text(0.062, i, "R$^2_{donor}$ %.2f" % r["r2_donor"], va="center",
                 fontsize=5.8, color="#444444")
    axA.axvline(0, color="#888888", lw=0.7)
    axA.set_yticks(y)
    axA.set_yticklabels(["%s (%s cells)" % (r["cluster"], format(int(r["cells"]), ","))
                         for _, r in s.iterrows()], fontsize=6.0)
    axA.set_xlim(-0.06, 0.115)
    axA.set_xlabel("unique stage R$^2$ after donor")
    panel(axA, "A", "0/7 substates reach their null (dot: observed, tick: null p95)")

    # ---- B: six-state marker heatmap ----
    mk = pd.read_csv(os.path.join(D, "p42_fig3b_marker_heatmap.tsv"), sep="\t")
    states = ["OPC", "COP", "NFOL", "MFOL", "MOL"]
    genes_by_state = {st: list(mk.loc[mk["state"] == st, "gene"].unique()) for st in states}
    gene_order = [g for st in states for g in genes_by_state[st]]
    cl_order = ["Oligo_A", "Oligo_B", "Oligo_C", "Oligo_D", "Oligo_E", "Oligo_F",
                "Oligo_G", "OPC_1", "OPC_2", "COP"]
    Z = mk.pivot(index="cluster", columns="gene", values="z").reindex(
        index=cl_order, columns=gene_order)
    im = axB.imshow(Z.to_numpy(float), cmap="RdBu_r", vmin=-1.8, vmax=1.8,
                    aspect="auto", interpolation="nearest")
    axB.set_xticks(range(len(gene_order)))
    axB.set_xticklabels(gene_order, rotation=90, fontsize=4.3)
    assigned = six.set_index("cluster")["assigned"].reindex(cl_order)
    axB.set_yticks(range(len(cl_order)))
    axB.set_yticklabels([f"{c} ({assigned[c]})" for c in cl_order], fontsize=5.2)
    for b in np.cumsum([len(genes_by_state[s]) for s in states])[:-1]:
        axB.axvline(b - 0.5, color="white", lw=1.1)
    centers = (np.cumsum([0] + [len(genes_by_state[s]) for s in states])[:-1]
               + np.array([len(genes_by_state[s]) / 2 for s in states]))
    sec = axB.secondary_xaxis("top")
    sec.set_xticks(centers)
    sec.set_xticklabels(states, fontsize=5.2)
    sec.tick_params(length=0, pad=1)
    panel(axB, "B", "all seven Oligo clusters are MBP/PLP1/MOG-high", y=1.16)
    axB.text(1.01, 0.0, "z", transform=axB.transAxes, fontsize=5.0, color="#555555")

    # ---- C: composition weighting ----
    g = comp.groupby("lesion_type").agg(n_cells=("n", "sum"), opc_cells=("opc", "sum"),
                                        opc_mean=("opc_frac", "mean"),
                                        donors=("individual_id_anon", "nunique"))
    g = g.reindex([x for x in STAGE_ORDER if x in g.index])
    cw = g["opc_cells"] / g["n_cells"]
    dw = g["opc_mean"]
    x = np.arange(len(g))
    axC.bar(x - 0.19, cw * 100, 0.36, color=BLUE, label="cell-weighted")
    axC.bar(x + 0.19, dw * 100, 0.36, color="#E69F00", label="donor-weighted")
    axC.set_xticks(x)
    axC.set_xticklabels(g.index)
    axC.set_ylabel("OPC + COP (% of nuclei)")
    axC.legend(frameon=False, loc="upper right")
    panel(axC, "C", "a 1.8-point decline, inside the between-donor scatter")
    axC.text(0.02, 0.94, "donor-weighted AL 4.8%% -> RL 3.0%%\nbetween-donor SD 3.1 points; KW p = 0.78",
             transform=axC.transAxes, fontsize=5.6, color="#555555", va="top")

    # ---- D: donor-level scatter ----
    order = [x for x in STAGE_ORDER if x in set(comp["lesion_type"])]
    for i, st in enumerate(order):
        v = comp.loc[comp["lesion_type"] == st, "opc_frac"].to_numpy() * 100
        jit = (np.random.default_rng(1).random(len(v)) - 0.5) * 0.26
        axD.plot(i + jit, v, "o", ms=2.6, color=BLUE, alpha=0.55, mew=0)
        axD.plot([i - 0.26, i + 0.26], [np.mean(v)] * 2, "-", color=RED, lw=1.2)
    axD.set_xticks(range(len(order)))
    axD.set_xticklabels(["%s\n(%d)" % (s, g.loc[s, "donors"]) for s in order], fontsize=5.8)
    axD.set_ylabel("OPC + COP fraction per donor (%)")
    panel(axD, "D", "no monotone trend at donor level")
    axD.text(0.02, 0.06, "Kruskal-Wallis p = 0.78 (Amsterdam only)\nSpearman rho = -0.03, p = 0.82",
             transform=axD.transAxes, fontsize=5.8, color="#333333", va="bottom")

    fig.tight_layout(pad=0.6, h_pad=1.1, w_pad=1.2)
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(FIG, "Fig3_substates.%s" % ext), bbox_inches="tight")
    check(fig)
    print("wrote", os.path.join(FIG, "Fig3_substates.png"))


if __name__ == "__main__":
    main()
