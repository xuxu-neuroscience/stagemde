# -*- coding: utf-8 -*-
"""10: are the reported floor and the MDE on the same scale?

`r2_threshold = df1*Fcrit/(df1*Fcrit+df2)` is the smallest SAMPLE R^2 that reaches
p<alpha.  The simulator instead parameterises a POPULATION effect size rho (the
fraction of variance the stage design would explain if we knew the true model), so
the same simulation reports a different number.  The two are linked by the null
offset df1/m:

    E[sample R^2 | rho] = rho + (1-rho) * df1/m

Solving at the critical F gives the population-scale boundary

    rho_threshold = df1*(Fcrit-1) / (df1*Fcrit + df2)

Internal validation: power at rho_threshold must be ~0.5 (the boundary is where the
expected sample R^2 equals the critical value), and power at MDE80 must be ~0.80.
"""
import os
import sys

import numpy as np

BASE = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, BASE)

import stagemde as S  # noqa: E402

DESIGNS = os.path.join(BASE, "data", "designs")


def rho_threshold(df1, df2, alpha=0.05):
    from scipy.stats import f as fdist
    fcrit = fdist.ppf(1 - alpha, df1, df2)
    return float(df1 * (fcrit - 1.0) / (df1 * fcrit + df2)), float(fcrit)


def main():
    for name in ["macnair_wm", "gse118257_ol_binary", "gse277430_cortex_3stage",
                 "gse277435_visium_binary"]:
        path = os.path.join(DESIGNS, name + ".tsv")
        if not os.path.exists(path):
            continue
        stage, donor = S.read_design(path)
        for focused in (False, True):
            d = S.Design(stage, donor, focused=focused)
            if d.df1 < 1 or d.df2 < 3:
                print("%-24s focused=%-5s no residual df" % (name, focused))
                continue
            rho, fcrit = rho_threshold(d.df1, d.df2)
            pw_rho = d.power(rho, reps=300, B=300, seed=7)
            print("%-24s focused=%-5s df=%d/%d Fcrit=%.3f rho_thr=%.3f power@rho_thr=%.2f"
                  % (name, focused, d.df1, d.df2, fcrit, rho, pw_rho))


if __name__ == "__main__":
    main()
