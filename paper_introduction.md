# Introduction — draft

Working draft, English. Budget 700 words (skeleton §6). Every number is taken from a file
named in the *Numbers* line.

---

## Introduction

A histological stage is the most common way to organise a multiple-sclerosis tissue study[@reich].
Samples are labelled active, chronic active, chronic inactive, remyelinating, or
normal-appearing white matter[@kuhlmann;@franklin], and those labels order the figures, define the comparisons and
carry the biological claims. Lesions differ between patients[@lucchinetti] and a plaque
changes class over time[@frischer], so a label summarises one block at one moment. Three
kinds of claim are routinely built on them: that a cell state is enriched at a particular
stage[@jakel;@schirmer;@macnair], that the composition of the tissue shifts with
stage[@schirmer;@macnair], and that a spatial niche exists at the lesion rim[@absinta_rim;@lerma].
The rim is also the feature most closely associated with disability[@absinta_disability].
Each claim is a statement about a difference between labels.

A label used this way is an instrument, and an instrument needs a calibration: how large a
difference must exist before this design could detect it? For the lesion-stage axis that
question has not been answered. Studies report p-values, which cannot distinguish "there is
no difference" from "this design had no power"[@lakens], and they report them on designs whose donor
structure differs by an order of magnitude. The result is a literature in which negative and
positive findings are not comparable, because the two are not expressed in the same units.

This paper calibrates the axis. We ask three questions in order. First, what public material
exists, and how much of it can support a within-donor comparison at all? Second, in the
best-powered resource, how much transcriptional variance does stage actually explain once
donor identity is accounted for? Third, what is the smallest stage effect that each public
design would have detected with adequate power — and does a classifier trained in one cohort
recover the label in another?

The answers are consistent and, in one respect, surprising. Of 1,126 GEO series that mention
multiple sclerosis, 233 are single-cell or spatial and 54 are human CNS tissue; only nine
annotate a stage per sample, and of the four that report MS donor counts the median is 5.5.
In 335,694 white-matter nuclei from 47 donors, stage explains 0.5% of
oligodendrocyte transcriptional variance after donor is removed — less than the 0.9% expected
from shuffled labels — while donor explains 64.8%. Seven oligodendrocyte clusters give the
same answer, as does tissue composition, and a second cohort cannot exclude an effect only
because its own floor is too high. The most powerful activity-axis design would have detected
an effect of 28.8% of within-donor variance with 80% power; three of the ten designs we
examined cannot reach 80% power at any effect size.

The surprise is not the null but its dependence on where the label sits. A lesion-zone
resource from the same tissue, with 21 fewer MS donors, has a detection floor of 5.9%. The two
numbers are computed from nothing but stage and donor labels, so their difference cannot be
attributed to platform, sample size or pipeline. It is the difference between comparing blocks
across donors and comparing regions within one donor's section: a label attached to a whole
block encodes donor, bank and surgical batch along with the lesion, and a design that compares
such blocks cannot separate the two. The floor is therefore a design choice, and it can be
made five times lower without adding a single donor.

We deliver the axis as a usable instrument rather than as a verdict. `stagemde` computes a
design's detection floor from two columns of labels, before any expression data are
downloaded, and repeats the transfer analysis for any new resource; it ships with the design
tables it reproduces, so every number in this paper can be regenerated offline. A donor-blocked
classifier with conformal abstention[@angelopoulos;@romano] shows what the labels carry: it recovers diagnosis and
brain bank, but at 90% coverage its prediction set for stage is the entire label space. We also
release the census, the crosswalk between the label vocabularies in use, and a portal that
places all ten designs on one scale.

The contribution is not another atlas and not a claim that lesions do not differ. It is a
calibration of the ruler that the atlases are measured with, a demonstration that the ruler's
resolution is set by label placement, and a tool that lets the next study choose its
resolution before it collects a single sample.

*Numbers: `gate3_geo_raw.json`, `gate3_geo_ms_singlecell.tsv`, `gate3_human_cns.tsv`, `p1_class_summary.json`, `p1d_donor_table_v2.tsv`, `p2_variance_summary.tsv`, `p2b_ol_substates.tsv`, `table1_staged_resources.tsv`, `p8_mde_table.tsv`, `p19_transfer.tsv`, `p25_crosscohort.tsv`.*
