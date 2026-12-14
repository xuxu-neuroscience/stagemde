# Methods — draft

Working draft, English. Written against `paper_skeleton.md` v2.4 §8. Every number is taken from
a file named in the *Numbers* line; none is re-derived in prose.

---

## Methods

### Census of public multiple-sclerosis single-cell and spatial data

Series were retrieved from GEO with a query for multiple sclerosis restricted to single-cell
and spatial assays, yielding 1,126 series. Filtering on assay type left 233 single-cell or
spatial series, and filtering on tissue left 54 human CNS series, the complete public material
for any claim about lesion-stage-specific cell states in human tissue.

For each series we fetched the series matrix and parsed its header rather than its title, and
used two discovery modes together. Key-name matching accepted a fixed list of field names that
announce a stage vocabulary, finding a per-sample stage in seven series under six distinct key
names (`lesion`, `lesion type`, `tissue pathology`, `pathological stage`, `tissue subtype`,
`area`), while value scanning classified every header field whose values recur across samples
and carry a stage-like vocabulary; the second mode recovered two further series whose stage
information sits under a key that announces nothing, `genotype` in GSE279180 and `location` in
GSE281805, for a total of nine staged resources. Thirteen series annotate disease group only
(MS versus control) and 34 carry no usable per-sample label. Ten series publish no series
matrix, and their supplementary files were opened individually and classified as one tidy
matrix (four series), per-sample raw archives (five), or instrument output plus images (one).

Donor identity was taken from an explicit header field where one exists (`case id` in
GSE277430), otherwise from the sample-name prefix where the prefix is a donor code, and was not
guessed otherwise. One series (GSE231586) is treated as a single inferred donor on the basis of
eight samples of identical age from one harvest batch, and two series (GSE279180, GSE279181)
expose no donor field at all.

### AOI geometry in GSE281805

GSE281805 distributes 232 GeoMx regions of interest[@merritt] as `.dcc` files inside one RAW
archive. Each file name encodes `DSP-<plate>-<block>-<well>`, and each file's
`<Scan_Attributes>` block repeats `Plate_ID` and `Well`. All 232 files were parsed. Plate
identifiers agreed with the file name in 232 of 232 cases after removing the `DSP-` prefix, and
well identifiers agreed in 232 of 232 cases. A section was defined as plate plus block, giving
five sections. ROI location was read from the series matrix title field, which takes four
values (BRL rim, NAWM, active center, mixed rim).

Sections were then crossed with donors: 26 donors contribute ROIs, 23 of them with MS. All 23
MS donors have at least one lesion and one NAWM ROI on a shared section; 20 of 23 have every
lesion ROI on a shared section; 106 of 118 lesion ROIs (89.8%) fall on a section that also
carries that donor's NAWM. No donor lacks a shared section. A single section carries ROIs from
five to seven donors (5, 6, 6, 6, 7), so section is a batch variable in its own right. The DCC
headers contain no X/Y coordinates, so physical adjacency of an ROI pair is not measured here;
the reported unit is the section, not the block face.

### Pseudobulk construction

Counts were summed over nuclei per sample and per cell class from the annotated count matrix
(335,694 nuclei, 92 samples, 47 donors). Oligodendrocytes were defined by the broad class
label, giving 191,804 nuclei. Pseudobulk aggregation avoids treating cells as independent
replicates[@squair]. Library size was computed per pseudobulk sample and expression was
expressed as counts per million and log2-transformed. Genes were retained if detected (count >
0) in at least half of the samples, and the first 20 principal components of the standardized
gene matrix were computed by SVD.

Transfer inputs use a deliberately separate preprocessing path, because a classifier needs
genes that vary between samples rather than genes that are merely detected: counts per million,
log1p, retention at CPM ≥ 1 in at least a quarter of samples, one column per gene symbol (the
highest-variance column where symbols duplicate), and a cap of 20,000 genes. The two paths are
not interchangeable and are reported separately.

### Variance decomposition

For each principal component we fitted adjusted R² for stage alone, donor alone, brain bank
alone, and stage plus donor jointly. The unique stage share is the adjusted R² of the joint
model minus that of the donor-only model, clipped at zero; the unique donor share is the joint
model minus the stage-only model. Components were weighted by the variance they explain, so the
reported quantity is a share of total transcriptional variance on the donor-residual scale.
This is the same scale on which the minimum detectable effect is defined, which is why the two
can be compared directly.

Significance was assessed by permuting stage labels across samples 500 times[@phipson] and
rebuilding the whole decomposition each time. The p-value is the fraction of permuted
unique-stage shares at least as large as the observed value.

The same procedure was repeated within each oligodendrocyte cluster (Oligo_A to Oligo_G),
requiring at least 20 nuclei per sample-cluster, with 15 components. Cluster-level tests use a
weighted average over components and are therefore more precise but less powerful against a
single coordinated direction than the pseudobulk test; they are reported as supporting
evidence, and the quantitative detection floor is taken from the pseudobulk test only.

### Minimum detectable effect

A p-value cannot distinguish "no effect" from "no power"[@lakens]. For each design we therefore
simulated a known stage effect of size δ and asked what δ the design would have called
significant with 50% and 80% power.

The simulation is carried out in the space where the effect is identified. Let W be an
orthonormal basis of the donor-residual space (donor removed; for designs with one sample per
donor, the centred space instead). A vector in that space has length n and `u·u/n` is a
variance. We draw

u = sqrt(δ)·t + sqrt(1−δ)·z

where t is a unit-length direction in the testable stage subspace and z is isotropic noise, so
the observed unique-stage statistic equals δ in expectation. δ is thus the same
population-scale quantity that the variance decomposition reports, not the sample R² that a
post-hoc F test thresholds. The testable direction is the leading direction of the stage
subspace after projection onto W; for the pre-registered single-contrast analysis the direction
is fixed and only labels are permuted, so the null is not inflated by re-selecting a direction
on each permutation.

Each replicate computes the unique-stage statistic and its permutation p-value (200
permutations of the stage labels), and power is the fraction of replicates reaching p < 0.05.
Curves were evaluated on a fixed grid (0.2%, 0.5%, 1%, 2%, 4%, 7%, 10%, 14%, 20%, 30%, 45%,
60%) with three bisection refinements between the last grid point below and the first above the
target power, and forced monotone. Defaults are 100 replicates per point. Designs whose power
never reaches the target at any δ are reported as undetectable rather than assigned a number.

Two reporting rules follow. First, the detection floor is a population-scale quantity and must
not be quoted alongside the smallest significant sample R², which is `df₁·F_crit/(df₁·F_crit +
df₂)` and whose null expectation is `df₁/m` rather than zero; both are reported, with the scale
named. Second, designs with one sample per donor are run in between-subject mode, where donor
variance sits in the error term; this is stated wherever it applies. A closed-form noncentral-F
calculation was used only as a check: it agreed with the simulation within 20% but gave
consistently higher values. The simulation is reported because it uses the same permutation
test as the analysis, so the floor and the p-value come from one procedure; the analytic value
is retained as a check rather than as a second estimate.

### Oligodendrocyte state assignment

Each oligodendrocyte cluster (Oligo_A to Oligo_G) and the OPC/COP clusters were scored against
a four-gene panel for each of five states (OPC: PDGFRA, CSPG4, PTPRZ1, CCND1; COP: GPR17, BMP4,
CD9, SGK1; NFOL: BCAS1, ENPP6, TCF7L2, NEU4; MFOL: OPALIN, TSPAN2, KLK6, DDR1; MOL: MBP, PLP1,
MOG, APOD). The score was the mean log1p(CP10K) over the panel, the assigned state was the
argmax, and the margin was the difference between the top two scores. The panel is the human
stage panel validated by Jäkel et al.[@jakel] and derived from the mouse lineage markers of
Marques et al.[@marques]. Assignment is at cluster level, so the
proliferative-versus-homeostatic OPC rule does not apply.

### Chromatin and spatial analyses

For GSE231584, the combined peak-by-barcode matrix was binarised and cell-level LSI was
computed by TF-IDF followed by 12 components of randomized SVD. The first component carried
80.7% of the variance and tracked sequencing depth, so it was discarded; components 2–12 were
averaged per sample, weighted by their eigenvalues, and the lesion-versus-NAWM contrast was
tested on the donor-residual scale with 3,000 label permutations.

Barcode suffixes (-1 to -9) were mapped to samples in the order of the GEO series matrix, which
lists nine samples. That order was checked against three independent signals: all nine suffixes
are present, per-suffix cell counts correlate with per-sample SRA spots (Spearman rho = 0.70,
p = 0.036), and peak profiles of same-donor samples are more similar than those of different
donors (mean r = 0.45 versus 0.27). No genotype-based demultiplexing is possible from a peak
matrix, so the mapping remains an assumption; it is stated here rather than hidden.

For GSE277435, spots were summed per Visium section, counts were converted to log2(CPM + 1),
genes detected in at least half of the sections were retained, and eight principal components
were computed on the standardised matrix. Lesion-versus-control was tested on the
donor-residual scale with 3,000 permutations; the white-matter-only subset was analysed
separately.

### Composition

Cell-class fractions were computed per donor and stage, retaining donor × stage groups with at
least 100 nuclei, so that cells are not treated as replicates. Stage differences in the
oligodendrocyte-precursor fraction were tested within brain bank by Kruskal–Wallis and by
permuting donor labels within bank. For the two-group cortex comparison (7 donors versus 6) all
1,716 partitions were enumerated, giving an exact permutation p-value rather than a normal
approximation.

### Transfer with abstention

Features were the 1,500 highest-variance genes of the training fold, z-scored with training
statistics only; the model was multinomial logistic regression; validation was GroupKFold with
five splits on donors, so no donor appears in both training and test. Within each outer fold,
one third of the training donors were held out as calibration donors.

Abstention uses split-conformal prediction sets[@angelopoulos;@romano] with the adaptive (APS)
score, the cumulative probability of classes ordered by decreasing probability, and the
threshold τ is the finite-sample `ceil((n+1)(1−α))/n` quantile of the calibration scores; a
sample whose prediction set contains more than one class is an abstention, so that at α = 0.10
the target coverage is 90%. Headline results use α = 0.10, with a sweep over α from 0.05 to 0.5
to show the coverage–set-size trade-off. The same harness was run with five label definitions
(six-stage, within-lesion four-stage, diagnosis, brain bank, and lesion versus NAWM), so that a
null on stage can be compared with a positive control on labels that are present in the data.

The chance level is a permutation null in which labels are shuffled across samples with donor
blocks preserved, refitting the whole pipeline 60 times. Leave-one-bank-out repeats the
analysis holding out one bank at a time; calibration donors are still drawn from the training
banks only, since otherwise the calibration set degenerates into the held-out batch.

### Cross-cohort transfer

Source pseudobulk was the Macnair[@macnair] oligodendrocyte matrix described above (92 samples
× 16,622 genes). Target pseudobulk was built for GSE118257[@jakel] by summing oligodendrocyte
nuclei per sample from the published matrix, retaining samples with at least 30 oligodendrocyte
nuclei (16 samples × 21,581 genes). Genes were intersected, leaving 12,510 shared genes. Target
labels were mapped one-to-one onto the source vocabulary (WM ↔ control, NAWM ↔ NAWM, AL ↔ A,
CAL ↔ CA, CIL ↔ CI, RL ↔ RM); without this mapping the comparison silently degenerates to a
single class.

Every third source donor was held out as calibration (28 of 92 samples), leaving 64 samples
from 31 donors for training; the target cohort contributed to no fit. The reverse direction
(GSE118257 lesions to Macnair) and a cohort-identity control (108 samples, donor-blocked) were
run with the same settings. The permutation null shuffles training labels 200 times and uses
2,000 variable genes.

### Software, audit, and rounding

All design-level calculations are released as `stagemde` 1.3.0 (MIT), installable with `pip
install .`, exposing a console script and `python -m stagemde`. The package bundles 13 design
tables so that every number in Table 1 can be recomputed offline. `stagemde selftest`
recomputes those tables at reduced replicates (40 replicates, 80 permutations per point) with
an MDE80 tolerance of 0.08 and requires exact agreement on every deterministic field (sample
count, donor count, degrees of freedom, mode, sample-scale threshold); it reproduces 12 of 12
designs. Twelve unit tests cover design parsing, MDE monotonicity, the undetectable branch, the
closed-form check, conformal behaviour at both ends (signal and pure noise), non-empty
prediction sets, selective-curve monotonicity, and leave-one-group-out transfer.

Reported percentages are rounded half-up in decimal, not in binary floating point, because
three values in this dataset are exact decimal ties at one decimal place (28.75, 16.25, 5.875).
The same routine is used by every table, figure and web page, so a value that appears in two
places is identical in both. Prose numbers were audited per section against only the files that
section cites, with derived quantities recomputed from table values rather than asserted; every
numeric token in Results, Methods and Discussion traced to a cited file, with no undeclared
values.

### Data and code availability

All primary data are public. The resources analysed here are GSE118257, GSE149326, GSE231584,
GSE231586, GSE277430, GSE277435, GSE279180, GSE279181 and GSE281805, plus the published Macnair
et al. white-matter atlas. No controlled-access or individual-level data are redistributed.
Derived tables (designs, detection floors, crosswalks, transfer results) and the portal are
provided with the code; the portal is a self-contained page with no external requests.

*Numbers: `gate3_geo_raw.json`, `gate3_geo_ms_singlecell.tsv`, `gate3_human_cns.tsv`, `p1_census_classified.tsv`, `p1c_summary.json`, `p1d_donor_table_v2.tsv`, `p36_gse281805_sections.tsv`, `p36_gse281805_per_donor.tsv`, `p2_variance_summary.tsv`, `p2b_ol_substates.tsv`, `p2d_composition.tsv`, `p26_opc_weighting.tsv`, `p26_mde_predictions.tsv`, `p8_mde_table.tsv`, `p8_mde_table_focused.tsv`, `p8_macnair_curve.json`, `p8_gse281805_curve.json`, `p19_transfer.tsv`, `p20_alpha_sweep.tsv`, `p20_lobo.tsv`, `p25_crosscohort.tsv`, `p25_crosscohort.json`, `p25_gse118257_pb_meta.json`, `p3_atac_lsi2.tsv`, `p3_atac_lsi2.json`, `p5_gse277435.json`, `p43_atac_map_check.json`, `selftest_last_run.tsv`, `designs/macnair_wm.tsv`, `designs/gse281805_zone_4stage.tsv`.*
