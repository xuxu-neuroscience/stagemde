# -*- coding: utf-8 -*-
"""p46: assemble Additional file 1 (supplementary tables) as one workbook.

Each sheet is an unmodified copy of the table named in its header, so a reader
can trace any manuscript number to a column without re-running the analysis.
"""
import os

import pandas as pd
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

ROOT = os.path.join(os.path.dirname(__file__), "..")
D = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "additional_file_1.xlsx")

SHEETS = [
    ("S1_variance", "p2_variance_summary.tsv",
     "Variance decomposition per cell class: marginal and unique stage/donor shares."),
    ("S2_substates", "p2b_ol_substates.tsv",
     "Unique stage and donor R2 for the seven oligodendrocyte clusters, with permutation nulls."),
    ("S3_six_state", "p2c_ol_sixstate.tsv",
     "Cluster-level six-state marker scores, assignment and margin."),
    ("S4_marker_heatmap", "p42_fig3b_marker_heatmap.tsv",
     "Mean log1p(CP10K) and cross-cluster z for the 20-gene marker panel (Fig. 3B)."),
    ("S5_ATAC_map", "p43_atac_map_samples.tsv",
     "GSE231584 barcode suffixes, GEO sample order, cells, fragments and SRA spots."),
    ("S6_designs", "table1_staged_resources.tsv",
     "Ten staged resources: design, degrees of freedom, MDE50/MDE80 and notes."),
    ("S7_census", "p1_census_classified.tsv",
     "Per-series classification of the 54 human CNS datasets."),
    ("S8_transfer", "p19_transfer.tsv",
     "Within-cohort transfer: accuracy, majority baseline and permutation p by label definition."),
    ("S9_crosscohort", "p25_crosscohort.tsv",
     "Macnair to GSE118257 transfer and the reverse direction."),

    # S10 onwards: the per-claim tables.  Every headline number in Results has one of these
    # behind it, so a reader can recompute it instead of trusting the sentence.
    ("S10_null_500", "p2_permutation.tsv",
     "Observed unique stage/donor shares and the 500-permutation null for the OL decomposition."),
    ("S11_variance_amsterdam", "p2_variance_OL_Amsterdam.tsv",
     "Per-PC variance decomposition, Amsterdam brain bank only (stage tested within one bank)."),
    ("S12_variance_uk", "p2_variance_OL_UK.tsv",
     "Per-PC variance decomposition, UK MS tissue bank only."),
    ("S13_mde_predictions", "p26_mde_predictions.tsv",
     "The two out-of-sample predictions of the MDE framework and what was observed."),
    ("S14_composition_control", "p7c_gse277430_composition.tsv",
     "GSE277430 donor-level composition contrast (demyelinated vs myelinated cortex): the positive control."),
    ("S15_opc_weighting", "p26_opc_weighting.tsv",
     "OPC share by lesion type, cell-weighted and donor-weighted (why the cell-level gradient disappears)."),
    ("S16_composition_donors", "p2d_composition.tsv",
     "Per-donor cell-type proportions and counts in the Macnair white-matter atlas."),
    ("S17_404_audit", "p1c_404_audit.tsv",
     "The ten series with no processed matrix: what GEO actually serves for each."),
    ("S18_confusion_stage6", "p19_confusion_stage6.tsv",
     "Six-stage confusion matrix of the donor-blocked classifier (CIL is never recalled)."),
    ("S19_bank_holdout", "p20_lobo.tsv",
     "Leave-one-bank-out transfer: accuracy against the majority baseline per held-out bank."),
    ("S20_alpha_sweep", "p20_alpha_sweep.tsv",
     "Conformal alpha sweep: coverage, prediction-set size and abstention rate per label definition."),
    ("S21_confusion_crosscohort", "p25_confusion_six.tsv",
     "Cross-cohort confusion matrix (Macnair to GSE118257): 15 of 16 samples answered NAWM."),
    ("S22_design_pseudobulk", "pb_design.tsv",
     "The 92-sample Macnair design table: sample, donor, stage, bank, diagnosis, cell counts."),
    ("S23_stage_by_bank", "fig1c_stage_bank.tsv",
     "Lesion stage crossed with brain bank: the 17/17 and 20/21 collinearity behind Cramer's V = 0.546."),
    ("S24_value_scan", "p13_census_value_scan.tsv",
     "Field-by-field value scan of the 54 series: which stage vocabulary was found by value, not by key."),
    ("S25_confusion_lesion_only", "p25_confusion_four.tsv",
     "Four-class confusion matrix inside lesions only (0.290 against a 0.339 majority baseline)."),
    ("S26_atac_result", "p3_atac_lsi2.tsv",
     "GSE231584 LSI2-12 lesion test: R2, permutation null and the power this design actually has."),
]


def main():
    readme = pd.DataFrame({
        "sheet": [s[0] for s in SHEETS],
        "source_table": [s[1] for s in SHEETS],
        "content": [s[2] for s in SHEETS],
    })
    with pd.ExcelWriter(OUT, engine="openpyxl") as xw:
        readme.to_excel(xw, sheet_name="README", index=False)
        for name, fn, _ in SHEETS:
            path = os.path.join(D, fn)
            if not os.path.exists(path):
                print("missing, skipped:", fn)
                continue
            df = pd.read_csv(path, sep="\t")
            df.to_excel(xw, sheet_name=name, index=False)
            ws = xw.book[name]
            ws.freeze_panes = "A2"
            for j, col in enumerate(df.columns, start=1):
                width = max(10, min(40, int(max([len(str(col))] + [len(str(v)) for v in df[col].head(50)]) + 2)))
                ws.column_dimensions[get_column_letter(j)].width = width
        for ws in xw.book.worksheets:
            ws["A1"].font = Font(bold=True)
    print("wrote", OUT, round(os.path.getsize(OUT) / 1024, 1), "KB")


if __name__ == "__main__":
    main()
