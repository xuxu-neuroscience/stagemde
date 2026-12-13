# Introduction — draft

Working draft, English. Budget 700 words (skeleton §6). Every number is taken from a file
named in the *Numbers* line.

---

## Introduction

A histological stage is the most common way to organise a multiple-sclerosis tissue
study[@reich]. Samples are labelled active, chronic active, chronic inactive, remyelinating or
normal-appearing white matter[@kuhlmann;@franklin], and those labels order the figures, define
the comparisons and carry the biological claims. Lesions differ between patients[@lucchinetti]
and a plaque changes class over time[@frischer], so a label summarises one block at one moment.
Three kinds of claim are routinely built on such labels: that a cell state is enriched at a
particular stage[@jakel;@schirmer;@macnair], that the composition of the tissue shifts with
stage[@schirmer;@macnair], and that a spatial niche exists at the lesion rim[@absinta_rim;@lerma],
the feature most closely associated with disability[@absinta_disability]. Each of them is a
statement about a difference between labels.

A label used in this way is an instrument, yet its resolution has never been calibrated: how
large a difference must exist before a given design could detect it? Studies report p-values,
which cannot distinguish "there is no difference" from "this design had no power"[@lakens], and
they report them on designs whose donor structure differs by an order of magnitude, so that
negative and positive findings reach the reader in units that cannot be compared.

Here we calibrated the axis on every public resource that annotates a lesion per sample,
asking first what material exists and how much of it can support a within-donor comparison,
then how much transcriptional variance stage explains once donor is accounted for, and finally
the smallest stage effect that each public design would have detected — including whether a
classifier trained in one cohort recovers the label in another.

The answers are consistent. Of 1,126 GEO series that mention multiple sclerosis, 233 are
single-cell or spatial and 54 are human CNS tissue; only nine annotate a stage per sample, and
of the four that report MS donor counts the median is 5.5. In 335,694 white-matter nuclei from
47 donors, stage explains 0.5% of oligodendrocyte transcriptional variance after donor is
removed, less than the 0.9% expected from shuffled labels, whereas donor explains 64.8%. Seven
oligodendrocyte clusters give the same answer, as does tissue composition, and a second cohort
cannot exclude an effect only because its own floor is too high: the most powerful
activity-axis design would have detected an effect of 28.8% of within-donor variance with 80%
power, and three of the ten designs we examined cannot reach 80% power at any effect size.

What the null depends on is not the disease but the placement of the label. A lesion-zone
resource from the same tissue, with 21 fewer MS donors, has a detection floor of 5.9%, and both
numbers are computed from nothing but stage and donor labels, so their difference cannot be
attributed to platform, sample size or pipeline. A label attached to a whole block encodes
donor, bank and surgical batch along with the lesion, and a design that compares such blocks
cannot separate the two; a label attached to a region inside one donor's section does not carry
that ambiguity. The floor is therefore a design choice, and it can be made five times lower
without adding a single donor.

We deliver the axis as an instrument rather than as a verdict. `stagemde` computes a design's
detection floor from two columns of labels, before any expression data are downloaded, and
repeats the transfer analysis for any new resource; it ships with the design tables it
reproduces, so every number reported here can be regenerated offline. A donor-blocked classifier
with conformal abstention[@angelopoulos;@romano] shows what the labels carry: it recovers diagnosis and
brain bank, yet at 90% coverage its prediction set for stage is the entire label space. We also
release the census, the crosswalk between the label vocabularies in use, and a portal that
places all ten designs on one scale.

The contribution is not another atlas, nor a claim that lesions do not differ, but a calibration
of the ruler against which the atlases are measured, a demonstration that the ruler's resolution
is set by where the label is attached, and a tool that lets the next study choose its resolution
before it collects a single sample.

*Numbers: `gate3_geo_raw.json`, `gate3_geo_ms_singlecell.tsv`, `gate3_human_cns.tsv`, `p1_class_summary.json`, `p1d_donor_table_v2.tsv`, `p2_variance_summary.tsv`, `p2b_ol_substates.tsv`, `table1_staged_resources.tsv`, `p8_mde_table.tsv`, `p19_transfer.tsv`, `p25_crosscohort.tsv`.*
