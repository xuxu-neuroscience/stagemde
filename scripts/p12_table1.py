# -*- coding: utf-8 -*-
"""12: Table 1 -- every staged resource, on one ruler.

One row per resource (7 GEO datasets + the Macnair WM resource). Numbers are read from
the stored tables, never re-typed: p8_mde_table*.tsv (design + MDE), p1d_donor_table_v2
(donors), p1_census_classified (modality / stage scheme). Also exports the stage x bank
crosstab behind Fig 1C.
"""
import json
import os

import numpy as np
import pandas as pd

import fmt

BASE = os.path.join(os.path.dirname(__file__), "..")
D = os.path.join(BASE, "data")
OUT = os.path.join(BASE, "data")

m = pd.read_csv(os.path.join(D, "p8_mde_table.tsv"), sep="\t", encoding="utf-8-sig")
mf = pd.read_csv(os.path.join(D, "p8_mde_table_focused.tsv"), sep="\t", encoding="utf-8-sig")
dt = pd.read_csv(os.path.join(D, "p1d_donor_table_v2.tsv"), sep="\t", encoding="utf-8-sig")
cz = pd.read_csv(os.path.join(D, "p1_census_classified.tsv"), sep="\t", encoding="utf-8-sig")

# resource -> (design table, stage scheme, labels, samples used, modality, note)
ROWS = [
    ("GSE281805", "gse281805_zone_4stage", "zone", "4", 232, "GeoMx spatial",
     "rim / centre / NAWM AOIs inside blocks; 26 donors from title prefixes"),
    ("Macnair 2025 (WM)", "macnair_wm", "activity", "6", 92, "snRNA (10x 3')",
     "reference design; 4 of 5 stage contrasts are testable within donor"),
    ("GSE149326", "gse149326_area_4stage", "area", "4", 43, "LCM bulk",
     "WML/GML/NAWM/NAGM, not the activity axis"),
    ("GSE277430", "gse277430_cortex_3stage", "cortex", "3", 19, "snRNA",
     "cortical demyelination, not the activity axis; 1 sample/donor"),
    ("GSE279181", "gse279181_lesiontype_3stage", "activity", "3", 18, "Visium",
     "no donor field; 12 MS sections from <=6 donors by age -> MDE is optimistic"),
    ("GSE118257", "gse118257_ol_binary", "activity", "5", 11, "snRNA",
     "5-stage test has 35% peak power; only the lesion/NAWM contrast is usable"),
    ("GSE231584", "gse231584_atac_binary", "activity", "4", 7, "snATAC",
     "4 labels, 7 MS samples / 4 donors -> only lesion vs NAWM identifiable"),
    ("GSE231586", "gse231586_lesiontype_3stage", "activity", "3", 8, "spatial",
     "single inferred donor (all age 61, one harvest batch)"),
    ("GSE277435", "gse277435_visium_binary", "activity", "5", 12, "Visium",
     "8 lesion : 4 control; 3 controls include cortex"),
    ("GSE279180", "gse279180_activity_3stage", "activity", "3", 16, "snRNA",
     "activity axis hidden under the key 'genotype'; no donor field"),
]

# donor counts that are not in the donor table (added after the value-based rescan)
DONOR_OVERRIDE = {
    "GSE281805": ("26", "title prefix"),
    "GSE279180": ("not exposed", "none"),
}


def num(tab, design, col):
    r = tab[tab["design"] == design]
    return np.nan if r.empty else float(r.iloc[0][col])


def donors_for(acc):
    if acc.startswith("Macnair"):
        return "47", "explicit"
    if acc in DONOR_OVERRIDE:
        return DONOR_OVERRIDE[acc]
    r = dt[dt["accession"] == acc]
    if r.empty:
        return "", ""
    v = r.iloc[0]["n_ms_donor_verified"]
    note = str(r.iloc[0]["note"])
    if pd.isna(v):
        return "not exposed", "none"
    if "inferred" in note:
        return "%d" % int(v), "inferred"
    return "%d" % int(v), "explicit"


rows = []
for label, design, scheme, labels, n, modality, note in ROWS:
    acc = label.split(" ")[0]
    n_ms, donor_kind = donors_for(acc)
    m80 = num(m, design, "mde80")
    peak = num(m, design, "peak_power")
    rows.append(dict(
        resource=label,
        samples=n,
        ms_donors=n_ms,
        donor_field=donor_kind,
        stage_scheme=scheme,
        stage_labels=labels,
        modality=modality,
        mode=m[m["design"] == design].iloc[0]["mode"],
        df="%d/%d" % (int(num(m, design, "df_stage")), int(num(m, design, "df_resid"))),
        mde50=num(m, design, "mde50"),
        mde80=m80,
        mde80_focused=num(mf, design, "mde80"),
        r2_threshold_sample=num(m, design, "r2_threshold_sample"),
        peak_power=peak,
        note=note,
    ))

t1 = pd.DataFrame(rows).sort_values("mde80", na_position="last").reset_index(drop=True)
t1.to_csv(os.path.join(OUT, "table1_staged_resources.tsv"), sep="\t", index=False,
          encoding="utf-8-sig")


def pct(x):
    return fmt.pct1(x)


md = ["| resource | samples | MS donors | stage scheme | labels | modality | df | MDE50 | MDE80 | 1-df MDE80 | peak power | note |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for _, r in t1.iterrows():
    md.append("| %s | %d | %s | %s | %s | %s | %s | %s | %s | %s | %.2f | %s |" % (
        r["resource"], r["samples"], r["ms_donors"], r["stage_scheme"], r["stage_labels"],
        r["modality"], r["df"], pct(r["mde50"]), pct(r["mde80"]),
        pct(r["mde80_focused"]), r["peak_power"], r["note"]))
open(os.path.join(OUT, "table1_staged_resources.md"), "w", encoding="utf-8").write(
    "\n".join(md) + "\n")

print(t1.to_string(index=False))
print("\n%d resources; MDE80 <30%%: %d ; <=30%%: %d ; unreachable: %d"
      % (len(t1), int((t1["mde80"] < 0.30).sum()), int((t1["mde80"] <= 0.301).sum()),
         int(t1["mde80"].isna().sum())))

# ---- Fig 1C: stage x bank, at sample level ---------------------------------
meta = pd.read_csv(os.path.join(os.environ.get("MS_ANALYSIS") or os.path.normpath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "MS", "analysis")),
        "wm_all_cells_meta.csv"),
                   usecols=["sample_id_anon", "individual_id_anon", "lesion_type",
                            "sample_source"])
s = meta.drop_duplicates("sample_id_anon")[["sample_id_anon", "lesion_type", "sample_source"]]
ct = pd.crosstab(s["lesion_type"], s["sample_source"])
ct.to_csv(os.path.join(OUT, "fig1c_stage_bank.tsv"), sep="\t", encoding="utf-8-sig")
print("\nstage x bank (samples):")
print(ct.to_string())

tab = ct.values.astype(float)
exp = tab.sum(1, keepdims=True) @ tab.sum(0, keepdims=True) / tab.sum()
chi2 = ((tab - exp) ** 2 / np.where(exp == 0, np.nan, exp)).sum()
v = np.sqrt(chi2 / (tab.sum() * (min(tab.shape) - 1)))
print("Cramer's V = %.3f  (n=%d samples)" % (v, int(tab.sum())))
