# stagemde 1.3.0

Detection floors, design tables and conformal stage transfer for multiple-sclerosis
single-nucleus studies. Companion code for *Where a lesion label sits sets what a study can
see: a 29% detection floor for multiple sclerosis lesion-stage studies and 6% for lesion-zone
studies*.

## What this release contains

- **`stagemde`**, a command-line tool with four subcommands:
  `design` (is this design identifiable, and what is its floor?), `mde` (MDE50/MDE80, power
  curve, a Methods-ready sentence), `twogroup` (MDE for a two-group composition contrast),
  `transfer` (conformal stage transfer with an explicit abstention rate), plus `batch` and
  `selftest`.
- **Twelve design tables** for the public multiple-sclerosis resources with per-sample lesion
  stages, in `stagemde/designs/`: stage and donor labels only, no expression data, so a
  design can be judged before anything is downloaded.
- **An expected-values table** that `stagemde selftest` reproduces offline (12/12 rows within
  tolerance) — the published Table 1 can be checked without the source data.
- **The label crosswalk**, a static portal (`portal/index.html`), and every analysis script
  behind the manuscript.
- **The manuscript** (`manuscript_genome_biology.md`), the review PDF, the supplementary
  workbook build (`additional_file_1.xlsx`, S1–S26) and the full audit suite
  (`reproduce.ps1`, 12 steps).

## Headline numbers reproduced by this code

| Quantity | Value |
|---|---|
| unique stage variance in oligodendrocytes, after donor (335,694 nuclei, 47 donors) | 0.5%, permutation p = 0.80 |
| unique donor variance in the same cells | 64.8%, p < 0.002 |
| MDE80, largest activity-axis design (whole-lesion labels) | 28.8% (16.3% for one pre-specified contrast) |
| MDE80, lesion-zone design in the same tissue, 21 fewer donors | 5.9% |

The one-line claim: the detection floor is set by where the lesion label is attached, not by
sample size or platform.

## Reproduce

```bash
pip install -e ".[test,typeset]"
stagemde selftest            # 12/12 design rows, offline
python -m pytest -q          # 12 tests
./reproduce.ps1              # rebuild, audits, supplement, PDF, metadata round-trip, tests
```

## Requirements

Python 3.10+. `numpy`, `pandas`, `scipy`, `scikit-learn` for the tool; `openpyxl` for the
supplementary build; `reportlab` and `pymupdf` for the review PDF.

## Data

Every primary dataset is public (GEO). The 315 MB of downloaded GEO archives are not in the
repository — `.gitignore` excludes them, and `data/` carries only the derived tables that the
manuscript's numbers are traced to. `reproduce.ps1` reads the external pseudobulk inputs from
`$MS_ANALYSIS` when they are present and does not need them for the audit steps.

## Licence

MIT for code; CC BY 4.0 for the article text, figures and tables.
