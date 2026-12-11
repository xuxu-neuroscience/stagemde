# Discussion — draft

Working draft, English. Target ~1,000 words; three recommendations plus one statement
about what kind of quantity a stage label is.

---

## Discussion

This study set out to integrate public multiple-sclerosis datasets and instead found that
the axis they are organised around does not survive measurement. Across 335,694 white-matter
nuclei from 47 donors, lesion stage explains 0.5% of transcriptional variance once donor is
removed, less than the 0.9% expected from shuffled labels, while donor explains 64.8%. The
same null holds in seven oligodendrocyte clusters, in the composition of the tissue, and,
within its lower resolution, in a second cohort. It holds at three different granularities,
and it is not an artefact of insufficient material: the design that produced it would have
detected an effect of 28.8% of within-donor variance with 80% power, and a pre-registered
single contrast would have detected 16.3%.

The temptation is to read this as a statement about biology. It is not. What we have
measured is a property of a label: given the histological stage names that public resources
attach to samples, a donor-blocked design cannot recover them from expression. A stage label
is not a measurement of the tissue; it is a pathologist's summary of a block, attached after
the fact, at a grain that may be coarser than the biology it is used to index. The results
say that this summary, as currently produced and shared, carries almost no information about
which genes a sample expresses. They do not say that lesions do not differ.

Three recommendations follow, in descending order of how much they would change the field.

**Report a detection floor, not only a p-value.** A p-value cannot distinguish "there is no
effect" from "this design had no power", and the literature currently reports the first
interpretation by default. The floor is computable before data collection, from two columns
of labels, and it converts every negative result into an upper bound that can be compared
across studies. Two reporting rules matter. The floor is a population-scale quantity and
must be named as such; the smallest significant sample R² is a different number with a
non-zero null expectation (8.9% here) and must not be placed beside it. And a design whose
power never reaches the target at any effect size should be reported as unable to test the
question, not as a negative finding — three of the ten designs we examined fall in that
class.

**Change where the label is attached.** The most striking number in this paper is not the
28.8% floor of the best-powered activity-axis design. It is the 5.9% floor of a lesion-zone
resource in the same tissue with 21 fewer MS donors. The two numbers come from the same
statistic, the same simulation, and nothing but the stage and donor labels. Their difference
is therefore not a platform effect, not a sample-size effect, and not a pipeline effect: it
is the difference between comparing blocks across donors and comparing regions within a
donor's section. Labelling regions inside one section, and pairing each lesion region with a
NAWM region from the same section, lowers the floor by a factor of 4.9. The practical
implication is that a study of lesion-stage biology should be designed around within-donor
contrasts from the outset, because no amount of additional donors buys back a design that
compares blocks.

The feasibility constraint is sampling, not technology. In autopsy tissue[@dutta] one section can
carry paired lesion and NAWM regions from the same donor — all 23 MS donors in the zone
resource do exactly this — but the block must contain both lesion and adjacent NAWM, and the
regions must be selected before the section is consumed. For biopsy material, or for cohorts
that sampled lesion and NAWM from different blocks, a within-section design cannot be
recovered after the fact; this is one reason the existing resources cannot be rescued by
reanalysis, and the argument for building the design into the next collection rather than
into the next pipeline.

**Every donor should contribute at least two samples.** Among the staged resources we
catalogued, only one supplies two samples per donor at scale (1.96); across the four that
report MS donor counts, the median is 5.5, and two expose no donor field at all, which makes
donor correction impossible rather than merely omitted. A design with one sample per donor
cannot separate a stage effect from a donor effect, and its detection floor is correspondingly
larger. This is a reporting requirement as much as a design one: a table of donors and samples
per donor costs one paragraph and determines whether any stage claim in the paper is
identifiable.

These recommendations converge on a single change in what a resource paper is for. The
field's unit of contribution is currently the matrix: accessions, nuclei, clusters. But the
matrix is not the part that determines what can be asked. The part that determines it is the
design table — which sample came from which donor, which region, which section, which
histological label, and how those labels were produced. We therefore release the design
tables and the tool that consumes them, so that a reader can evaluate a resource before
downloading it, and so that a new resource can be checked against the same floor.

The transfer harness makes the same point from the other side. A classifier trained on one
cohort and applied to another recovers diagnosis (0.946) and brain bank (0.739) but refuses
to assign a stage: at 90% coverage its prediction set is the entire label space. When forced
to choose, it returns the majority class — 15 of 16 target samples were called NAWM, and in
the reverse direction all 62 were called CIL — which is what a model does when the label
carries no recoverable ordering. That failure is informative rather than embarrassing: the
same features identify the cohort of origin with 0.991 accuracy, so the features are not
impoverished, and the label is. We suggest that any new staged resource report these two
numbers — cross-cohort accuracy against the majority baseline, and the fraction of samples
on which the conformal set is the whole label space — because together they distinguish "the
label transfers" from "the model is guessing".

Several limitations bound these conclusions. The transcriptomic variance analyses are white
matter, and they are 10x 3′; the chromatin and spatial designs we added[@elkjaer;@lerma] cannot reach
significance below 47% and 65.8% of sample-level variance respectively, so they cannot
corroborate the null at the same resolution, only fail to contradict it. The one tissue-level
signal we observed — a lesion-versus-NAWM difference of 22.5% in Visium, p = 0.089 — rests on
four control samples three of which are cortex, and is a hypothesis, not a result. The zone
resource resolves the label to a section, not to a block face: 89.8% of its lesion regions
share a section with their donor's NAWM, but section-level pairing is weaker than the
block-level pairing the analysis would ideally use, and 10.2% of lesion regions fall on
sections that carry no NAWM for that donor. A section carries ROIs from five to seven donors,
so section is itself a batch. The DCC headers carry no coordinates, so physical adjacency of a
lesion–NAWM pair is unmeasured here. Two activity-axis resources expose no donor field, so
their floors are optimistic. The simulation places the effect on a single latent direction,
which is the least favourable case, so the reported floors are upper bounds. And the
oligodendrocyte six-state assignment is a cluster-level argmax on a marker panel, not a
per-cell classification.

None of these limitations moves the central comparison, because the comparison is between
designs under the same statistic rather than between biological conditions. That is the
sense in which this is a resource paper: it does not add a dataset to the pile, it calibrates
the ruler the pile is measured with, and it ships the ruler.

*Numbers: `p2_variance_summary.tsv`, `p2b_ol_substates.tsv`, `table1_staged_resources.tsv`, `p1d_donor_table_v2.tsv`, `p8_mde_table.tsv`, `p8_mde_table_focused.tsv`, `p19_transfer.tsv`, `p25_crosscohort.tsv`, `p25_crosscohort.json`, `p25_confusion_six.tsv`, `p36_gse281805_per_donor.tsv`, `p36_gse281805_sections.tsv`, `p5_gse277435.json`, `p3_atac_lsi2.json`.*
