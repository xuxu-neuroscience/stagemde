# -*- coding: utf-8 -*-
"""7b: audit GSE277430 at CELL level from the submission metadata (no expression needed).

The metadata carries per-nucleus `pathology`, `pathology_class`, `patient`,
`origin` (wm/cortex) and expert annotations, so we can
  (1) verify the real sample design (nuclei per sample, donors per stage),
  (2) test whether cell-type COMPOSITION changes with cortical demyelination,
  (3) get the design's MDE for that composition test,
without downloading the 909 MB Seurat object.
"""
import json
import os

import numpy as np
import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")
META = os.path.join(BASE, "data", "gse277430", "GSE277430_metadata.tsv.gz")
OUT = os.path.join(BASE, "data")

pd.set_option("display.width", 200)


def main():
    d = pd.read_csv(META, sep="\t", low_memory=False)
    print("cells:", len(d), "cols:", len(d.columns))
    print("cols:", list(d.columns))

    for c in ["sample_id", "pathology", "pathology_class", "patient", "origin",
              "disease", "facility"]:
        if c in d.columns:
            vc = d[c].astype(str).value_counts()
            print("\n=== %s (%d levels) ===" % (c, len(vc)))
            print(vc.head(20).to_string())

    # sample-level design table
    key = d["sample_id"].astype(str)
    s = d.groupby(key).agg(
        cells=("sample_id", "size"),
        patient=("patient", "nunique"),
        patient_id=("patient", "first"),
        facility2=("facility", "first"),
        origin=("origin", "first"),
        pathology=("pathology", "first"),
        pathology_class=("pathology_class", "first"),
        disease=("disease", "first"),
    ).reset_index()
    print("\n=== sample-level design (%d samples) ===" % len(s))
    print(s.to_string(index=False))
    print("\npathology x origin:\n", pd.crosstab(s["pathology"], s["origin"]).to_string())
    print("\npathology x disease:\n", pd.crosstab(s["pathology"], s["disease"]).to_string())
    print("\ncells per sample: min %d med %d max %d"
          % (s["cells"].min(), int(s["cells"].median()), s["cells"].max()))

    s.to_csv(os.path.join(OUT, "p7_gse277430_samples.tsv"), sep="\t", index=False,
             encoding="utf-8-sig")

    # ---- composition by stage, donor level ----
    ann_col = "expertAnno.l1" if "expertAnno.l1" in d.columns else "expertAnno.l1.old"
    if ann_col not in d.columns:
        cand = [c for c in d.columns if c.startswith("expertAnno")]
        ann_col = cand[0] if cand else None
    print("\nusing annotation column:", ann_col)
    if ann_col:
        ct = d[ann_col].astype(str)
        print(pd.Series(ct).value_counts().head(20).to_string())

        cortex = s[s["origin"].astype(str).str.lower().str.startswith("c")].copy()
        keep = cortex[cortex["patient"].notna()]
        mask = d["sample_id"].astype(str).isin(set(keep["sample_id"].astype(str)))
        dd = d[mask].copy()
        dd["stage"] = dd["pathology"].astype(str)
        # per-sample composition
        tab = pd.crosstab(dd["sample_id"].astype(str), dd[ann_col].astype(str), normalize="index")
        tab = tab.join(keep.set_index(keep["sample_id"].astype(str))[["patient_id", "pathology", "facility2"]]
                       .rename(columns={"pathology": "stage", "facility2": "facility"}))
        print("\n=== stage x facility (donor level) ===")
        print(pd.crosstab(tab["stage"], tab["facility"]).to_string())
        print("\n=== per-sample composition (cortex) ===")
        print(tab.round(3).to_string())

        targets = ["Oligodendrocytes", "OPC", "Astrocytes", "Microglia", "Excitatory neurons"]

        def donor_test(frame, stage_col, a, b):
            sub = frame[frame[stage_col].isin([a, b])]
            if len(sub) < 6:
                return None
            try:
                from scipy.stats import mannwhitneyu
            except Exception:
                return None
            rows = []
            for t in targets:
                if t not in sub.columns:
                    continue
                x = sub.loc[sub[stage_col] == a, t].values
                y = sub.loc[sub[stage_col] == b, t].values
                if len(x) < 3 or len(y) < 3:
                    continue
                u, p = mannwhitneyu(x, y, alternative="two-sided")
                rows.append(dict(celltype=t, n_a=len(x), n_b=len(y),
                                 mean_a=float(np.mean(x)), mean_b=float(np.mean(y)),
                                 diff=float(np.mean(x) - np.mean(y)), p=float(p)))
            if not rows:
                return None
            r = pd.DataFrame(rows).sort_values("p")
            print("\n=== %s: %s vs %s ===" % (stage_col, a, b))
            print(r.round(4).to_string(index=False))
            return r

        out = {}
        # stage inside MS cortex: demyelinated vs myelinated
        stages = [x for x in tab["stage"].unique() if str(x).lower() not in ("nan", "")]
        print("\nstages present in cortex:", stages)
        for a, b in [("Demyelinated cortex", "Myelinated cortex"),
                     ("Demyelinated cortex", "Normal cortex"),
                     ("Myelinated cortex", "Normal cortex")]:
            if a in stages and b in stages:
                r = donor_test(tab, "stage", a, b)
                if r is not None:
                    out["%s_vs_%s" % (a, b)] = r.to_dict("records")
        with open(os.path.join(OUT, "p7_gse277430_composition.json"), "w",
                  encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
        tab.to_csv(os.path.join(OUT, "p7_gse277430_composition.tsv"), sep="\t",
                   encoding="utf-8-sig")


if __name__ == "__main__":
    main()
