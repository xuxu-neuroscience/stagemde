# Discussion — draft

Working draft, English. Target ~1,000 words; three recommendations plus one statement about
what kind of quantity a stage label is.

---

## Discussion

This study began as an attempt to integrate public multiple-sclerosis datasets and ended by
measuring the axis along which those datasets are organised. Across 335,694 white-matter nuclei
from 47 donors, lesion stage accounted for 0.5% of transcriptional variance once donor was
removed, less than the 0.9% that shuffled labels produced, whereas donor accounted for 64.8%;
the same null held in seven oligodendrocyte clusters, in the composition of the tissue and,
within its lower resolution, in a second cohort. Nor is it a consequence of insufficient
material: the design that produced it would have detected an effect of 28.8% of within-donor
variance with 80% power, and a single pre-specified contrast 16.3%.

These observations indicate a property of the label rather than of the tissue. A stage label is
not a measurement of what a block contains; it is a pathologist's summary of that block,
attached after the fact, at a grain that may be coarser than the biology it is used to index.
The present results indicate that this summary, as currently produced and shared, carries
almost no information about which genes a sample expresses, and they leave open that lesions
differ in ways this instrument cannot resolve. The null is thus a statement about resolution,
not about biology, which is why the recommendations below concern design rather than analysis.

**Report a detection floor, not only a p-value.** A p-value cannot distinguish "there is no
effect" from "this design had no power", whereas the literature currently reports the first
interpretation by default. The floor is computable before data collection from two columns of
labels, and it converts every negative result into an upper bound that can be compared across
studies. Two reporting conventions matter, however. The floor is a population-scale quantity
and must be named as such, whereas the smallest significant sample R² is a different number
with a non-zero null expectation (8.9% here) and must not be placed beside it; and a design
whose power never reaches the target at any effect size should be reported as unable to test
the question rather than as a negative finding, as three of the ten designs examined here
should be.

**Change where the label is attached.** The most striking number in this paper is not the 28.8%
floor of the best-powered activity-axis design but the 5.9% floor of a lesion-zone resource in
the same tissue with 21 fewer MS donors. Both come from the same statistic, the same simulation
and nothing but the stage and donor labels, so their difference is not a platform effect, not a
sample-size effect and not a pipeline effect; it is the difference between comparing blocks
across donors and comparing regions within one donor's section. Labelling regions inside a
single section, and pairing each lesion region with a normal-appearing white matter region from
the same section, lowers the floor by a factor of 4.9. A study of lesion biology should
therefore be designed around within-donor contrasts from the outset, because no number of
additional donors buys back a design that compares blocks.

The feasibility constraint is sampling rather than technology. In autopsy tissue[@dutta] one
section can carry paired lesion and normal-appearing white matter regions from the same donor,
as all 23 MS donors of the zone resource do, but the block must contain both, and the regions
must be selected before the section is consumed. For biopsy material, or for cohorts that
sampled the two from different blocks, a within-section design cannot be recovered afterwards;
this is one reason the existing resources cannot be rescued by reanalysis, and the argument for
building the design into the next collection rather than into the next pipeline.

**Every donor should contribute at least two samples.** Among the staged resources catalogued
here only one supplies two samples per donor at scale (1.96); across the four that report MS
donor counts the median is 5.5, and two expose no donor field at all, which makes donor
correction impossible rather than merely omitted. A design with one sample per donor cannot
separate a stage effect from a donor effect, and its detection floor is correspondingly larger.
This is a reporting requirement as much as a design one, since a table of donors and samples
per donor costs one paragraph and determines whether any stage claim in the paper is
identifiable.

The three recommendations converge on a change in what a resource paper is for. The field's
unit of contribution is currently the matrix, meaning accessions, nuclei and clusters, yet the
matrix is not the part that determines what can be asked; the part that determines it is the
design table, namely which sample came from which donor, which region, which section, which
histological label, and how those labels were produced. We therefore release the design tables
and the tool that consumes them, so that a reader can evaluate a resource before downloading it
and a new resource can be checked against the same floor.

The transfer harness makes the same point from the other side. A classifier trained on one
cohort and applied to another recovers diagnosis (0.946) and brain bank (0.739) but refuses to
assign a stage, since at 90% coverage its prediction set is the entire label space; when forced
to choose it returns the majority class, 15 of 16 target samples being called normal-appearing
white matter and all 62 in the reverse direction being called chronic inactive, which is what a
model does when a label carries no recoverable ordering. The failure is informative rather than
embarrassing, because the same features identify the cohort of origin with 0.991 accuracy: the
features are not impoverished, whereas the label is. Any new staged resource should therefore
report these two numbers, cross-cohort accuracy against the majority baseline and the fraction
of samples on which the conformal set is the whole label space, since together they separate a
label that transfers from a model that is guessing.

Several limitations bound these conclusions. The transcriptomic variance analyses are white
matter and they are 10x 3′, whereas the chromatin and spatial designs we added[@elkjaer;@lerma]
cannot reach significance below 47% and 65.8% of sample-level variance respectively, so they
cannot corroborate the null at the same resolution and only fail to contradict it. The one
tissue-level signal observed, a lesion-versus-control difference of 22.5% in Visium at
p = 0.089, rests on four control samples of which three contain cortex, and remains a
hypothesis. The zone resource resolves the label to a section rather than to a block face:
89.8% of its lesion regions share a section with their donor's normal-appearing white matter,
but section-level pairing is weaker than the block-level pairing the analysis would ideally
use, and 10.2% of lesion regions fall on sections that carry none for that donor. A section
carries regions from five to seven donors, so section is itself a batch, and the DCC headers
carry no coordinates, so the physical adjacency of a lesion–normal pair is unmeasured here. Two
activity-axis resources expose no donor field, so their floors are optimistic, and the
simulation places the effect on a single latent direction, the least favourable case, so the
reported floors are upper bounds. The oligodendrocyte six-state assignment is a cluster-level
argmax on a marker panel rather than a per-cell classification.

None of these limitations moves the central comparison, which is between designs under one
statistic rather than between biological conditions. That is the sense in which this is a
resource paper: it does not add a dataset to the pile, it calibrates the ruler the pile is
measured with, and it ships the ruler.

*Numbers: `p2_variance_summary.tsv`, `p2b_ol_substates.tsv`, `table1_staged_resources.tsv`, `p1d_donor_table_v2.tsv`, `p8_mde_table.tsv`, `p8_mde_table_focused.tsv`, `p19_transfer.tsv`, `p25_crosscohort.tsv`, `p25_crosscohort.json`, `p25_confusion_six.tsv`, `p36_gse281805_per_donor.tsv`, `p36_gse281805_sections.tsv`, `p5_gse277435.json`, `p3_atac_lsi2.json`.*
