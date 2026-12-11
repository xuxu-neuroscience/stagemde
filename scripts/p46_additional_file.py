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
