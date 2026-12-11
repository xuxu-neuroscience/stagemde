# Front matter — Genome Biology submission

---

## Title

**Where a lesion label sits sets what a study can see: a 29% detection floor for multiple
sclerosis lesion-stage studies and 6% for lesion-zone studies**

**Running title:** Label placement sets the detection floor

**Authors:** [Author names and affiliations to be added]

**Corresponding author:** [Name and email to be added]

---

## Abstract

### Background

Multiple sclerosis single-cell studies organise their conclusions along a six-stage lesion
axis, from active to chronic inactive. Whether that axis can carry those claims has never been
calibrated. We audited every public resource with per-sample lesion labels.

### Results

Of 54 public human CNS datasets, 9 annotate a lesion stage per sample, but only 3 do so at
single-cell resolution on the activity axis, with 4, 4 and no MS donors. In the largest
resource (335,694 nuclei, 47 donors), stage explains 0.5% of oligodendrocyte variance after
donor (p = 0.80) while donor explains 64.8% (p < 0.002); the null holds in all seven
oligodendrocyte substates and in composition. The best activity-axis design detects a 28.8%
stage effect with 80% power (16.3% for a pre-specified contrast), whereas a lesion-zone
resource in the same tissue, with 21 fewer donors, reaches 5.9%. A cortical demyelination
control detects a 27.1-point compositional shift (p = 0.0006). A donor-blocked classifier
recovers diagnosis (0.946) and brain bank (0.739) but not the stage order inside lesions
(0.290 versus 0.339), and across cohorts predicts a constant while cohort identity remains
decodable (0.991).

### Conclusions

The detection floor is set by where the label is attached, not by sample size or platform:
whole-lesion labels encode donor, bank and batch, whereas within-section zone labels do not.
Studies should report that floor, and lesion biology should be designed around within-donor
contrasts. We release the tool, design tables and crosswalk that make this
checkable before data collection.

**Keywords:** Multiple sclerosis; Lesion staging; Single-nucleus RNA sequencing; Detection
floor; Study design; Conformal prediction; Data reuse; White matter

---

## Declarations

**Ethics approval and consent to participate.** Not applicable. All data analysed here are
publicly available and no individual-level or controlled-access data were accessed.

**Consent for publication.** Not applicable.

**Availability of data and materials.** All primary datasets are public: GSE118257, GSE149326,
GSE231584, GSE231586, GSE277430, GSE277435, GSE279180, GSE279181 and GSE281805, plus the
published Macnair et al. white-matter atlas. No controlled-access or individual-level data are
redistributed. The `stagemde` package (version 1.3.0, MIT licence), the 13 bundled design
tables, the label crosswalk, the detection-floor tables, the transfer results and the portal
are available at [repository URL to be added], and the supplementary tables are provided as
Additional file 1. The portal is a self-contained page with no external requests.

**Competing interests.** The authors declare that they have no competing interests.

**Funding.** [To be added.]

**Authors' contributions.** [To be added.]

**Acknowledgements.** [To be added.]
