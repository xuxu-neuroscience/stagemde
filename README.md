# Lesion-zone labels lower the multiple sclerosis detection floor from 29% to 6%

Code, design tables and manuscript source for a measurement audit of the multiple sclerosis
lesion-stage axis.

The claim the repository exists to make checkable: **a study's detection floor is set by where
its lesion label is attached**, not by sample size or platform. On the same disease and the
same tissue, a whole-lesion label needs a 28.8% true stage effect to reach 80% power, whereas a
within-section zone label reaches 5.9% — with 21 fewer donors.

Two halves, one tool:

- `stagemde mde` answers *could this design see the effect at all?* — before any data are
  downloaded. It reads only two columns, `stage` and `donor`.
- `stagemde transfer` answers *does what I trained actually transfer, and when should it
  decline to answer?* — conformal prediction sets with an explicit abstention rate.

## Install

```bash
python -m venv .venv
.venv/Scripts/activate        # Windows;  source .venv/bin/activate on macOS/Linux
pip install -e ".[test]"
stagemde --version            # 1.3.0
```

## Quick start

Nothing below needs a download, except the `transfer` example, which needs the pseudobulk matrix
that `scripts/p17_pseudobulk.py` builds from the Macnair et al. atlas.

```bash
# what is this design, and is the stage contrast even identifiable?
stagemde design --input data/designs/macnair_wm.tsv

# minimum detectable effect, power curve, and a sentence for the Methods
stagemde mde --input data/designs/macnair_wm.tsv --reps 100 --B 200 --sentence

# every design table in a directory -> one ledger
stagemde batch --dir data/designs

# MDE for a two-group composition comparison (7 donors vs 6)
stagemde twogroup --n1 7 --n2 6

# conformal stage transfer with abstention
stagemde transfer --matrix data/pb_ol.tsv.gz --design data/pb_design.tsv --label stage

# reproduce the published design table from the bundled tables (no data needed)
stagemde selftest
```

A design table is two columns (plus any extra columns you want carried through):

```
stage	donor
AL	D01
NAWM	D01
CIL	D07
```

## What is in here

| Path | What it is |
| --- | --- |
| `stagemde/` | the package: design parsing, MDE simulation, grouped conformal transfer |
| `stagemde/designs/` | 12 design tables + the expected-values table `selftest` checks them against (shipped in the wheel) |
| `data/` | derived tables the audits read: census, crosswalk, detection floors, transfer results |
| `figures/` | the six manuscript figures, PNG and PDF |
| `scripts/` | one script per analysis, numbered in the order the claims were built |
| `tests/` | 12 pytest tests: design parsing, MDE monotonicity, unreachable designs, conformal behaviour |
| `paper_*.md` | manuscript source, one file per section |
| `manuscript_genome_biology.md` | the assembled submission |
| `portal/index.html` | self-contained, offline portal; no external requests |
| `additional_file_1.xlsx` | Supplementary Tables S1–S26 (each an exact copy of a source table) |

## Reproduce every check

```powershell
.\reproduce.ps1                 # build + all audits + tests
.\reproduce.ps1 -SubmissionReady  # additionally require every human field to be filled
```

On macOS/Linux run the same scripts directly with `python`:

```bash
python scripts/p44_build_manuscript.py
python scripts/p29_section_number_audit.py   # every number in the text traced to a table
python scripts/p9_skeleton_claims_check.py   # 168 assertions over the headline numbers
python scripts/p45_manuscript_check.py       # journal format, citations, figure legends
python scripts/p50_count_probe.py            # the word count must be single-valued
python scripts/p46_additional_file.py        # build Additional file 1
python scripts/p51_supplementary_check.py    # every sheet is an exact copy of its source
python scripts/p53_typeset_pdf.py            # review PDF, then re-check it (needs .[typeset])
python scripts/p27_check_portal.py           # portal contents
python -m pytest -q
```

### Review PDF

There is no pandoc or LaTeX here, so `scripts/p53_typeset_pdf.py` renders a small Markdown
subset with reportlab: A4 body, Table 1 on its own landscape page with its caption attached,
six figures placed directly above their legends, `page N of M` in the footer.

```bash
pip install -e ".[typeset]"
python scripts/p53_typeset_pdf.py             # dist/manuscript_review.pdf
python scripts/p53_typeset_pdf.py --verify-only
python scripts/p54_pdf_pages.py               # page-by-page listing: size, images, first line
```

The build verifies itself: every word of the manuscript must appear on some page (a dropped
paragraph is worse than no PDF), six images must be embedded, one page must be landscape, no
block may cross the frame, no two blocks may overlap, and no internal note (`*Numbers:`,
`Word count`) may reach a reader. It is a review copy, so unfilled placeholders read as square
brackets and the first page says so.

`dist/` is git-ignored: the PDF and the archive are derived, not source.

The audits are the point. `p29` builds a per-section pool of the tables a section cites and
fails on any number it cannot trace; `p9` re-derives each headline number from its source
table and compares, so a stale sentence fails the build rather than the review; `p51`
compares every supplementary sheet cell by cell against the table it claims to copy.

## Data

Everything analysed is public: GSE118257, GSE149326, GSE231584, GSE231586, GSE277430,
GSE277435, GSE279180, GSE279181, GSE281805, plus the published Macnair et al. white-matter
atlas. No controlled-access or individual-level data are redistributed here. Raw GEO archives
are not committed (see `.gitignore`); each script records the accession it fetched and the
matrix it expects.

## Before submitting

Six items cannot be derived from the analysis and live in one place:

```
data/submission_info.tsv          # funding, contributions, acknowledgements, repository URL
data/submission_authors.tsv       # authors, affiliations, corresponding e-mail, CRediT roles
data/submission_affiliations.tsv
```

Fill them, then:

```bash
python scripts/p49_apply_metadata.py     # validates, renders the title page and Declarations,
                                         # writes CITATION.cff, .zenodo.json and the title page
python scripts/p44_build_manuscript.py   # rebuild
python scripts/p45_manuscript_check.py --submission-ready
```

Then build the deposit:

```bash
python scripts/p52_zenodo_package.py     # dist/stagemde_v<version>_zenodo.zip + .sha256
```

The archive is the git-tracked tree, so `.gitignore` decides what can enter it and the 315 MB
of downloaded GEO archives cannot drift in. It is written with a fixed timestamp and a sorted
file list, so two runs on the same tree produce identical bytes, and it carries a MANIFEST.txt
with a SHA256 per file. `CITATION.cff` and `.zenodo.json` are generated from the same three
tables as the manuscript, so the deposit cannot name a different author list than the paper.

`p49` refuses to write anything while a required field is empty, and
`scripts/p49_selftest.py` exercises the whole path with dummy authors and restores the files
byte-for-byte.

### The repository URL, and the DOI

Two fields, because the code and its archived version live at different addresses:

| field | what it is | where it lands |
|---|---|---|
| `repository_url` | the code repository (`https://github.com/<user>/stagemde`) | Availability sentence, `CITATION.cff` `repository-code`, `.zenodo.json` `related_identifiers`, title page |
| `archive_doi` | the DOI of the archived release (`10.5281/zenodo.…`), optional | Availability sentence as `https://doi.org/…`, `CITATION.cff` `doi`, title page `Archive:` line |

With both filled the Availability sentence reads *available at <repo> and archived at
<doi.org/…>*, which is what a reader needs: one address to run the tool, one to cite the exact
bytes. `repository_url` also accepts a bare DOI when there is no separate repository; it is
resolved to `https://doi.org/…` in every URL slot, and `.zenodo.json` then omits
`related_identifiers`, because a deposit cannot list its own DOI as a related identifier.

The order matters, because the DOI exists only after the deposit does: push the repository,
archive the release (Zenodo's GitHub integration mints the DOI), then fill `archive_doi` and
re-run `p49` and `p44`. Re-running overwrites the previous values in every rendered place, so
switching a URL for a DOI, or adding one, is a single edit and one command.

## Citation

`CITATION.cff` is generated from the same metadata as the manuscript, so it cannot drift from
the author list. Until the article is published, cite the repository; after, cite both.

## Licence

MIT for code; CC BY 4.0 for the article text, figures and tables.
