# -*- coding: utf-8 -*-
"""p30: write the GSE277430 donor/stage table the draft cites.

Results 4 quotes "1.00 samples per donor" and "Cramer's V = 1.00" for this resource, but the
file it named (p6_gse277430_stage_donor.tsv) was never written -- the numbers had been computed
ad hoc.  This materialises the per-sample mapping so both figures are recomputable.

Two designs live in this one resource and they must not be confused:
  cortex 3-stage : 19 samples = 7 demyelinated + 6 myelinated + 6 control cortex
  MS 2-stage     : 13 samples = 7 demyelinated + 6 myelinated  (all MS)
The 4 control-WM samples are a different tissue and belong to neither cortex design; they are
kept in the table with in_cortex_design = 0 rather than dropped, so the count 23 is auditable.
"""
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "data")

src = pd.read_csv(os.path.join(D, "p7_gse277430_samples.tsv"), sep="\t")

stage3 = {"demyelinated cortex": "demyelinated", "myelinated cortex": "myelinated",
          "control cortex": "control", "control WM": "control"}
df = pd.DataFrame({
    "sample_id": src["sample_id"],
    "donor": src["patient_id"],
    "pathology": src["pathology"],
    "stage3": src["pathology"].map(stage3),
    "tissue": src["origin"],
    "bank": src["facility2"],
    "is_ms": src["pathology_class"].isin(["CX_Demye", "CX_Mye"]).astype(int),
    "in_cortex_design": (src["origin"] == "cortex").astype(int),
})

out = os.path.join(D, "p6_gse277430_stage_donor.tsv")
df.to_csv(out, sep="\t", index=False, encoding="utf-8-sig")


def cramers_v(a, b):
    ct = pd.crosstab(a, b).values.astype(float)
    n = ct.sum()
    exp = ct.sum(1, keepdims=True) @ ct.sum(0, keepdims=True) / n
    chi2 = ((ct - exp) ** 2 / exp).sum()
    return float(np.sqrt(chi2 / (n * (min(ct.shape) - 1))))


cx = df[df.in_cortex_design == 1]
ms = df[df.is_ms == 1]
print("rows %d | cortex design %d | MS %d samples / %d donors | samples per donor %.2f"
      % (len(df), len(cx), len(ms), ms.donor.nunique(), len(ms) / ms.donor.nunique()))
print("stage3 x donor Cramer's V (MS subset) = %.4f" % cramers_v(ms.stage3, ms.donor))
print("stage3 counts (cortex) %s" % cx.stage3.value_counts().to_dict())
print("wrote %s" % out)
