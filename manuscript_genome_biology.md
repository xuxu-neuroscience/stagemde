# Lesion-zone labels lower the multiple sclerosis detection floor from 29% to 6%

**Running title:** Label placement sets the detection floor

**Authors:** Xu Hu<sup>1</sup>, Yanmei Tao<sup>1*</sup> **Affiliations:** 1. Key Laboratory of Developmental Genes and Human Diseases, Ministry of Education, Department of Physiology, School of Medicine, Southeast University, Nanjing 210009, China

**Correspondence:** ytao@seu.edu.cn (Yanmei Tao)

---

## Abstract

### Background

Multiple sclerosis single-cell studies organise their conclusions along a six-stage lesion
axis, yet whether it can carry such claims has never been calibrated. We audited every
public resource that annotates a lesion per sample and asked the smallest stage effect
each design could detect.

### Results

Of 54 public human CNS datasets, 9 annotate a stage per sample, only 3 at single-nucleus
resolution on the activity axis, with 4, 4 and no reported MS donors. In the largest resource
(335,694 nuclei, 47 donors), stage explains 0.5% of oligodendrocyte variance after donor is
removed (p = 0.80), less than shuffled labels produce (0.9%), whereas donor explains 64.8%
(p < 0.002); the null holds in all seven oligodendrocyte substates and in composition. The best activity-axis design detects a 28.8% stage effect with 80% power (16.3%
for a pre-specified contrast), whereas a lesion-zone resource in the same tissue with 21 fewer
donors reaches 5.9%; a cortical demyelination control detects a 27.1-point shift
(p = 0.0006). A donor-blocked classifier recovers diagnosis (0.946) and bank (0.739) but
not stage order inside lesions (0.290 against a 0.339 baseline), and across cohorts
predicts a constant while cohort identity remains decodable (0.991).

### Conclusions

The detection floor is set by where the label is attached rather than by sample size or
platform: whole-lesion labels carry donor, bank and batch, within-section zone labels do not.
Studies should report that floor and design around within-donor contrasts. We
release the design tables, crosswalk and tool that make the check possible before data
collection.

**Keywords:** Multiple sclerosis; Lesion staging; Single-nucleus RNA sequencing; Detection
floor; Study design; Conformal prediction; Data reuse; White matter

---

---

## Background

A histological stage is the most common way to organise a multiple-sclerosis tissue
study[1]. Samples are labelled active, chronic active, chronic inactive, remyelinating or
normal-appearing white matter[2,3], and those labels order the figures, define
the comparisons and carry the biological claims. Lesions differ between patients[4]
and a plaque changes class over time[5], so a label summarises one block at one moment.
Three kinds of claim are routinely built on such labels: that a cell state is enriched at a
particular stage[6-8], that the composition of the tissue shifts with
stage[7,8], and that a spatial niche exists at the lesion rim[9,10],
the feature most closely associated with disability[11]. Each of them is a
statement about a difference between labels.

A label used in this way is an instrument, yet its resolution has never been calibrated: how
large a difference must exist before a given design could detect it? Studies report p-values,
which cannot distinguish "there is no difference" from "this design had no power"[12], and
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
with conformal abstention[13,14] shows what the labels carry: it recovers diagnosis and
brain bank, yet at 90% coverage its prediction set for stage is the entire label space. We also
release the census, the crosswalk between the label vocabularies in use, and a portal that
places all ten designs on one scale.

The contribution is not another atlas, nor a claim that lesions do not differ, but a calibration
of the ruler against which the atlases are measured, a demonstration that the ruler's resolution
is set by where the label is attached, and a tool that lets the next study choose its resolution
before it collects a single sample.

## Results 1 — What the field has to work with (Fig. 1, Table 1)

Adding datasets cannot answer the question this paper asks, so the first result is a census
rather than an integration. Starting from 1,126 GEO series that mention multiple sclerosis, we
identified 233 that are single-cell or spatial, and 54 of those that derive from human CNS
tissue; these 54 constitute the entire public material on which any claim about
lesion-stage-specific cell states in human tissue now rests.

Only nine of the 54 annotate a lesion stage per sample, and even those do not announce it in
the same way. Seven expose it under a key whose name carries a stage vocabulary (`lesion`,
`lesion type`, `tissue pathology`, `pathological stage`, `tissue subtype`, `area`), whereas two
carry the same information under a key that does not, activity stages sitting under `genotype`
in GSE279180 and rim, centre and NAWM zones under `location` in GSE281805. A search restricted
to a short list of plausible field names therefore misses both, and the seven that such a
search does find are distributed over six different key names, so no fixed vocabulary retrieves
them. Specifically, thirteen datasets group samples by disease only (MS versus control), and
the remaining 34 expose no usable per-sample label at all, whatever their size (Fig. 1A).

Of the nine staged resources, only three are single-nucleus assays on the activity axis, namely
GSE118257, GSE231584 and GSE279180, and their MS donor counts are 4, 4 and, because the header
exposes no donor field, unknown. Across all activity-axis designs the donor situation is the
same: four report donor identities (4, 4, 7 and 47 MS donors, with a median of 5.5 donors among
the four activity-axis resources that report any), one is a single inferred donor (eight
samples, identical age, one harvest batch), and two expose none (Fig. 1B). A stage effect
estimated within a donor requires at least two samples per donor, and only one resource
supplies that structure at scale.

The material is also less reusable than its accession count suggests, and here the gap is
metadata rather than sequence. Ten of the 54 have no series matrix at all: of those ten, four
provide a single tidy matrix among the supplementary files, five provide per-sample raw
archives only, and one provides instrument output alongside images (Fig. 1D). Among them sit
the two most obvious inputs for a reanalysis, GSE208747, with 218 spatial samples, and
GSE180759, the expression matrix behind a widely cited lesion-stage comparison; neither can be
reanalysed without re-running alignment, and neither publishes the sample-level annotation on
which its stage claim depends. A field that reuses public data should count assembled matrices,
not accessions.

Finally, the labels are not independent of the banks that produced them. In the largest
resource, chronic active lesions come from a single bank (17 of 17) and active lesions are
almost as concentrated (20 of 21), which gives Cramér's V = 0.55 between stage and bank
(Fig. 1C). Any stage contrast estimated across the whole resource therefore carries a bank
contrast with it, and the two cannot be separated without within-bank replication; this is the
structural reason the rest of the paper works within donors rather than across them, the
cross-donor comparison being the place where stage and bank, and stage and donor, become the
same variable.

None of this argues that the biology is absent; it argues that the instrument has never been
calibrated. Nine staged resources, three of them single-nucleus on the activity axis; a median
of 5.5 donors among the four activity-axis resources that report any; ten datasets that cannot
be reused without realignment; and a stage label collinear with the bank from which it came.
Together, these observations define the question the remaining results address, which is not
whether a stage effect exists but what such an instrument can and cannot see.


---

## Results 2 — Inside the largest resource, the donor is the transcriptome (Fig. 2)

The resource that can support the question is the Macnair collection[8], which supplies
335,694 nuclei from 92 samples, 47 donors, six stages and three brain banks. Because the unit
of the stage label is the sample whereas the unit of confounding is the donor, we aggregated
counts to sample × cell type and worked on the donor-residual scale throughout: for each cell
type we took the 20 leading components of the sample-by-sample expression matrix, computed the
adjusted R² of each component against stage, donor and bank, and combined the components with
their eigenvalue weights, so that unique stage is the gain from adding stage to a model that
already contains donor and unique donor is the mirror image.

The partition is the same in every cell type. In oligodendrocytes (191,804 nuclei), stage alone
explains 3.7% of the variance, donor alone 68.7%, bank alone 4.2%, and the two together 67.1%,
leaving a unique share of 0.5% for stage and 64.8% for donor (Fig. 2A). The same asymmetry
holds at 0.5% and 68.4% in astrocytes (41,842 nuclei), 1.1% and 75.5% in microglia (40,151) and
0.5% and 50.7% in the OPC/COP class (12,971), and across all 335,694 nuclei the unique stage
share is 1.2% against 62.3% for donor. Nor is it an artefact of collapsing cells into samples:
on every one of the first 20 components the donor term exceeds the stage term, usually by an
order of magnitude (Fig. 2C).

Two structural facts constrain how that 0.5% should be read. The 92 samples come from 47 donors
at 1.96 samples per donor, 26 donors contributing a single sample and 21 contributing two or
more, and those 21 supply 66 of the 92 samples, so the stage contrast is identified within the
66 samples whose donors appear more than once while the other 26 inform the donor term without
being able to separate stage from it; the floor of 28.8% is the price of that structure, and it
is why a sample count in the nineties does not buy the resolution a balanced design with the
same count would. Second, the joint model explains less than the donor term alone (67.1%
against 68.7%), because the adjusted R² penalises the four stage degrees of freedom: the stage
term is not merely small, it is smaller than the cost of estimating it.

Permutation puts the stage estimate below its own null. Shuffling stage labels 500 times while
keeping the donor structure intact gives a null distribution for unique stage with mean 0.90%
and 95th percentile 1.63%, whereas the observed value is 0.52%, below the null mean, so that
p = 0.80: a labelling no more informative than a random one would typically explain more
variance than the real labels do (Fig. 2B). The donor term moves in the opposite direction, its
null mean of 8.5% and 95th percentile of 16.1% sitting far below an observed 64.8% (p < 0.002).
The test is therefore sensitive to a donor effect of the size that exists, and returns nothing
for stage, the two results coming from one procedure rather than from one analysis that works
and another that does not.

Restricting to a single bank does not rescue the stage term. Within Amsterdam samples (59
samples, 30 donors) unique stage is 0.49% against 55.1% for donor, and within the UK bank (20
samples, 7 donors) unique stage rises to 2.6% while donor stays at 57.0%. That rise is what a
smaller sample does to an estimate near zero rather than evidence that the UK bank holds the
signal: the two estimates bracket zero, and neither is distinguishable from it at this sample
size.

Composition behaves the same way once it is measured at the donor level. Aggregating the
OPC/COP share to 73 donor-by-stage groups gives 4.8% in active lesions, 4.2% in chronic active,
3.1% in chronic inactive, 6.1% in normal-appearing white matter, 3.0% in remyelinating and 6.4%
in control white matter, so the decline from active to remyelinating amounts to 1.8 points
against a between-donor standard deviation of 3.1 points; a Kruskal-Wallis test within the
Amsterdam bank gives p = 0.78, Spearman's rho against stage order is −0.03 (p = 0.83), and a
permutation test on the between-stage spread gives p = 0.70. Cell-weighted and donor-weighted
estimates of the same quantity differ by about a point and agree on the shape, indicating that
the null is not an artefact of how cells are counted.

The result is narrower than it may read. It does not indicate that stage has no biological
consequence, nor that a stage-specific cell state is absent; it indicates that once the donor
is accounted for, the stage label carries 0.5% of the variance in this resource, below what a
random relabelling produces, in every cell type, on every component and in both banks
separately. Any claim of a stage-specific transcriptional state in these data has to survive
that number.


---

## Results 3 — Not an artefact of averaging (Fig. 3)

A pseudobulk variance decomposition can be accused of averaging away the thing it is looking
for, since a stage-specific state confined to a minority of cells may leave the sample-level
mean unmoved. We therefore repeated the analysis at the level of the seven oligodendrocyte
clusters that the resource itself defines, each cluster being a data-driven state rather than a
mixture, and required at least 20 nuclei per sample in each cluster. This is a stronger test of
the same null, because stage information, if it exists in any state, should appear in the state
that carries it.

It appears in none. Across the seven clusters the unique stage share ranges from −0.001 to
−0.106 with a median of −0.019, whereas the unique donor share stays between 0.51 and 0.64 in
the six clusters that have adequate material (Fig. 3A). The negative signs are not evidence of
an effect in the opposite direction; they are what an adjusted R² difference looks like when
the added term contributes nothing and the adjustment removes a degree of freedom. The one
cluster with a different profile, Oligo_F, rests on 5,515 nuclei from 13 samples and 5 donors,
with a donor R² of 0.25 and a null 95th percentile of 0.174, and is reported separately as an
underpowered cluster rather than as a counterexample.

The substate statistic itself needs one qualification. It is a weighted average over 15
components, so its permutation null is narrow (95th percentiles of 0.022–0.030), and that
narrowness does not license the reading that the design can detect a 2% effect: the
quantitative floor for these data is the one derived from the single-vector pseudobulk test
(28.8%). The substate analysis is supporting evidence that the null is not an averaging
artefact, not an independent measurement of the floor.

The seven clusters are also not seven lineage states. Scoring each cluster against the Jäkel
panel[6,15] for the six oligodendrocyte states assigns all seven to MOL, with a
margin of 0.75 to 1.71 over the runner-up, and the marker heatmap shows why, MBP, PLP1 and MOG
standing high in every Oligo cluster while the OPC genes remain confined to the OPC clusters
(Fig. 3B). The two OPC clusters are assigned to OPC, as expected, and the small COP cluster to
NFOL, which is a reminder that the transitional labels in this literature are marker-based
rather than functional. In adult white matter, then, the heterogeneity that the resource
resolves is heterogeneity within myelin-forming oligodendrocytes, and it is that heterogeneity
which carries no stage information.

One limit of this analysis should be stated rather than argued away. The seven clusters are the
resource's own partitioning, not a re-clustering of ours, and they cover 191,161 of the 191,804
oligodendrocyte nuclei after the 20-nuclei-per-sample filter, so essentially the whole class is
tested; the test, however, asks whether *this* partition carries stage information and not
whether some other partition would. Re-clustering at a different resolution would be a
different paper, and a reader who suspects that the informative state was merged into a larger
cluster should note that the same suspicion applies to the original resource, which resolved
seven states and reported stage differences among them.

A cell-weighted fraction over-weights samples that contribute many cells and could in principle
create a gradient that the donor-level analysis does not see. It does not: cell-weighted
OPC/COP falls from 4.3% in active lesions to 3.1% in remyelinating ones, donor-weighted from
4.8% to 3.0%, against a between-donor spread of 3.1 points (Fig. 3C–D). The two weightings
differ by about a point and agree on the shape, so no weighting choice turns this into a
detectable gradient.

Together, the substate and composition analyses close the two escape routes from Results 2,
indicating that the null is produced neither by mixing states inside a pseudobulk sample nor by
counting cells instead of donors; it is what the stage label does in this tissue at this
resolution.


---

## Results 4 — Ten staged resources on one ruler (Fig. 4, Table 1)

Lesion-stage claims are read as though an effect size meant the same thing in every resource,
and it does not. A design that compares lesions across donors has to absorb donor variance
before any stage contrast becomes visible, whereas a design that compares zones inside one
tissue block does not, and the two can differ by an order of magnitude while both are reported
as "stage effects" with a p value attached. To make that difference visible we computed, for
every public resource that annotates lesions per sample, the smallest true stage effect the
design could detect at 80% power (MDE₈₀) on the donor-residual scale, using only the design's
own labels, namely sample count, donor identities and the stage distribution. Because the
quantity does not depend on which genes are measured, it can be computed before any expression
matrix is downloaded and is comparable across platforms (Table 1).

The best-powered activity-axis resource is also the largest. With 92 samples from 47 donors and
six stages, the Macnair design detects a true stage effect of 18.2% of within-donor variance
half the time and 28.8% of it 80% of the time, and a pre-specified single contrast lowers the
floor to 16.3% (Fig. 4A–B). Against that, the effect actually observed in this resource is 0.5%
(Fig. 2), 55-fold below the omnibus floor and 31-fold below the single-contrast one. The power
curve makes the consequence explicit: at a true effect of 1% this design rejects the null 12%
of the time and needs a 7% effect before it reaches 87% (Fig. 4C), so an observed 0.5% falls in
a region where the design has roughly 8% power. The published p value for this contrast is
therefore uninformative about absence, and what the design licenses is the statement that a
stage effect larger than 28.8% would have been seen.

Every other public activity-axis design is worse, and one of them is worse in a way that adding
samples cannot repair. The three activity-axis resources that can reach 80% power at all have
floors of 43.1%, 48.8% and 60.0% (35.6%, 39.4% and 60.0% for a single contrast), and the two
most favourable of the three, GSE279181 and GSE279180, do not expose donor identifiers at all,
so their floors rest on the optimistic assumption of one sample per donor and are lower bounds.
A fourth resource, GSE277430, reaches 39.4% on a different axis, cortical demyelination, and
its 13 MS samples come from 13 different donors: with one sample per donor there is no
within-donor contrast to compute, donor and stage being completely confounded (Cramér's
V = 1.00), which is a failure mode that no amount of sequencing depth addresses. A fifth,
GSE149326, measures lesion area rather than activity in LCM bulk tissue and reaches 30.0%.

Three designs cannot reach 80% power at any effect size. For GSE118257 the five-stage test has
4 residual degrees of freedom against 11 samples, so the smallest sample R² that could be
significant at α = 0.05 is 86.5% and the peak power of the design is 0.35; its
lesions-versus-NAWM contrast remains usable (MDE₈₀ 60.0%), but the five-stage comparison for
which the resource is usually cited does not. GSE231584 (7 MS samples, 4 donors, four labels),
GSE231586 (8 samples from a single inferred donor) and GSE277435 (8 lesions against 4 controls)
peak at 0.69, 0.61 and 0.62 respectively, and for these a non-significant result carries no
information about the axis, the correct statement being that the data cannot test it.

The contrast that carries the paper comes from a resource on a different axis in the same
disease and the same tissue. GSE281805 annotates 232 regions from 26 donors by **zone**, namely
lesion rim, lesion centre and normal-appearing white matter, rather than by whole-lesion stage,
and the design is paired at the donor level, which is verifiable from the series header: all 23
MS donors contribute both sides of the contrast, with at least four NAWM regions and at least
four lesion regions each. With 21 fewer donors than the Macnair design and a different platform
(GeoMx)[16], its floor is 5.9% (2.7% at 50% power; 4.0% for a single contrast), five
times lower than the best activity-axis design, in the same tissue and with less material
(Fig. 4A). The mechanism is not the platform but where the label is attached: a whole-lesion
label varies between donors, so the donor must be modelled before the label can be read,
whereas a zone label varies within a donor, so the comparison is made where the confounders are
shared. Three caveats belong in the same sentence. The zone resource is spatial transcriptomics
rather than snRNA; the header records no block or slide field; and the DCC files carry no X/Y
coordinates, so how far apart a rim and its NAWM region sat is still unrecorded. The header's
silence is not the whole story, however: every DCC names its own GeoMx geometry
(`DSP-<plate>-<block>-<well>`), and the DCC header repeats plate and well, which resolves the
232 regions onto **five tissue sections**. On that definition **23 of 23 MS donors** have at
least one lesion region on a section that also carries their own NAWM, **20 of 23** have every
lesion region there, and **106 of 118 lesion regions (89.8%)** share a section with the same
donor's NAWM, so the pairing is within a section for most regions and within a donor for all of
them, while adjacency remains unmeasured. The fivefold difference should therefore be read as
the expected direction and magnitude of a within-donor contrast rather than as a measured
platform effect.

Two scales are reported separately and should not be confused. MDE is a property of the design
in population units, the share of within-donor variance a true effect must have to be detected,
whereas the minimum significant sample R², df₁F/(df₁F+df₂), is a property of the test on the
sample at hand: for the Macnair design it is 20.2%, and it is not comparable to 28.8% because
the two live on different scales. Reporting the sample threshold as a detection floor
overstates the visibility of the design by roughly the factor that separates the two scales,
which is why we report both and label them.

Read together, Table 1 says that the staged literature is not a set of comparable measurements.
Between the strongest design (28.8%) and the zone resource (5.9%) lies a fivefold range
produced entirely by label placement, and below the strongest design the available
activity-axis resources are one to two orders of magnitude coarser than the effects they are
used to argue about. Together, these results establish the paper's central measurement claim
and turn it into a design instruction: the same disease, the same tissue and fewer donors give
a lower floor when the label is attached inside the block.


---

## Results 5 — Three modalities, three different limits, and a positive control (Fig. 5)

A transcriptional null can be a property of the assay rather than of the label, so we tested
the same axis in three further modalities: a chromatin assay of the same axis, a spatial assay
in the same tissue, and a positive control in which a large compositional shift is known to
exist. Each fails in a different way, and the differences are informative.

In chromatin the axis cannot be tested at all. The only public staged snATAC resource,
GSE231584[17], contains seven MS samples from four donors, four lesion samples against
three NAWM samples, and its first latent component carries 80.7% of the variance while tracking
sequencing depth, so we discarded that component and worked on components 2–12. The
lesion-versus-NAWM contrast then explains 12.6% of the variance against a permutation null
whose 95th percentile is 47.0% (p = 0.53), so the design can exclude effects larger than 47%
and nothing smaller (Fig. 5A). The reason is visible in the sample sheet, where cells per
sample range from 105 to 5,995, a 57-fold imbalance across seven samples, and no reweighting
repairs an effective sample size of seven.

The spatial assay is better powered and still short of significance. GSE277435[10] provides
twelve Visium sections from seven donors, eight lesions against four controls, and the
lesion-versus-control contrast explains 22.5% of tissue-level variance (p = 0.089; Fig. 5B).
That is the largest effect size measured anywhere in this study, and it is the one result that
points the other way, since at the level of a tissue section lesion status is visible. Two
limits keep it from being a stage result: three of the four controls include cortex, so lesion
and tissue are partly the same variable, and restricting to white matter alone leaves five
lesions against one control, where the estimate falls to 12.9% with a null 95th percentile of
50.7%. A 22.5% tissue-level difference is compatible with the 0.5% donor-residual result, being
the difference between sections, where composition differs by tens of percent, rather than
between the states within them.

The positive control closes the loop. In GSE277430 the cortex of MS donors is sampled as
demyelinated or myelinated, and the oligodendrocyte fraction differs by 27.1 points between the
two (7.9% versus 35.0%), which an exact permutation over all 1,716 partitions of 7 versus 6
samples places at p = 0.0006 (Fig. 5C). The same test detects a 10.0-point shift in inhibitory
neurons (p = 0.017) while failing to detect a 17.9-point shift in excitatory neurons
(p = 0.062), so the ordering it reports is not merely threshold-driven. The assay, the
aggregation and the statistic are therefore able to see a compositional difference of the size
that a demyelination contrast produces, which is what makes the white-matter null a statement
about the label rather than about the method.

The framework's own predictions can be checked against these two datasets, and they hold in
both directions. For the cortical contrast the design's MDE₈₀ is 24.3 points, below the
observed 27.1, and the test is significant, whereas for the OPC fraction between active and
remyelinating lesions the MDE₈₀ is 3.8 points, above the observed 1.8 (between-donor SD 3.1
points), and the test is not (p = 0.70; Fig. 5D). Either prediction could have failed, by
declaring a large effect the design could not see or by missing a small one it could, and
neither did.

Together, the three modalities give three different limits, chromatin at 47%, spatial at 50%
and transcriptome at 29%, and none of them supports a stage-specific cell state. None can be
dismissed as an insensitive assay either, because the same machinery detects a 27-point
compositional difference when one exists.


---

## Results 6 — Prediction agrees, and says when it cannot (Fig. 6)

Variance decomposition asks whether stage explains a share of expression, which is not the same
question as whether a stage can be recovered from a sample, so we asked the second question as
well, using a harness that is deliberately label-agnostic: features are the 2,000
highest-variance genes of the training fold, the model is multinomial logistic regression,
validation is GroupKFold blocked by donor so that no donor appears on both sides, and every
prediction carries a split-conformal set[13,14] at a stated coverage. Pointed
at a label that is present in the data, the harness must recover it; that is how a reader tells
a null axis from a broken pipeline (Fig. 6A).

The coarse axes are recovered. Diagnosis (MS versus control) reaches top-1 accuracy 0.946
against a 0.859 majority baseline, brain bank 0.739 against 0.707, and lesion-versus-control
0.750 against 0.674, all at p = 0.016, the smallest value 60 permutations can produce. The
features therefore carry real, donor-independent signal, and the abstention machinery works
with them, the prediction set for diagnosis collapsing to a single class at α = 0.5.

The six-stage axis gives an accuracy that is easy to misread. Top-1 is 0.370 against a 0.228
chance level (p = 0.016), which looks like a decodable stage ordering, but the confusion matrix
shows where it comes from: normal white matter is recovered 11 times out of 13, whereas chronic
inactive lesions are recovered 0 times out of 13 and are predicted as CIL only three times
(Fig. 6B). The 0.370 is control-versus-lesion detection rather than stage ordering, and when
the control class is removed so that the harness is asked only to order lesions (active,
chronic active, chronic inactive, remyelinating), accuracy falls to 0.290 against a 0.339
majority baseline (p = 0.25). Inside lesions, in the cohort the model was trained on, stage is
not recoverable.

Abstention then becomes the result rather than a caveat. At α = 0.1, the coverage at which the
tool is asked to be right 90% of the time, the stage prediction set contains 5.96 of the six
classes for every sample, which is to say the tool answers nothing (Fig. 6C); relaxing the
target to α = 0.5 shrinks the set to 2.24 classes and α = 0.2 gives 5.01, yet the
selective-prediction curve stays on the baseline across the whole confidence range (Fig. 6A),
so filtering by confidence does not convert noise into answers. A classifier forced to answer
would have reported a number here, whereas the conformal set reports the absence of one.

Transfer across studies makes the same point with less room for interpretation (Fig. 6E). We
trained on the Macnair oligodendrocyte pseudobulk[8] and tested on GSE118257[6] (12
MS and 4 control samples from 3 donors, 12,510 shared genes), mapping the published labels one
to one (WM↔control, NAWM↔NAWM, AL↔A, CAL↔CA, CIL↔CI, RL↔RM). Six-class accuracy on the target
is 0.188 against a 0.312 majority baseline (p = 0.51), the model answering NAWM for 15 of the
16 target samples and active for the sixteenth, so the only correct predictions are the three
samples that are NAWM. Restricted to the four lesion stages, accuracy is 0.375, exactly the
majority baseline (p = 0.36), with chronic active lesions recovered 0 of 2 times and
remyelinating 0 of 1: the model spreads its answers over active (5) and chronic inactive (3)
and never names the two stages that matter for repair. Reversing the direction, training on the
8 GSE118257 lesion samples and testing on the 62 Macnair lesion samples, gives 0.210 against
0.339 and predicts chronic inactive for every single sample. Calibration fails in the same
direction, the conformal threshold saturating at its maximum while the 90% sets contain 5.63 of
six classes and cover 94% of targets, so the coverage guarantee is met only by returning the
label space.

One control makes this interpretable rather than merely negative. If the same features are
asked to name the cohort they came from, accuracy is 0.991 against a 0.852 baseline (Fig. 6E,
orange), coverage 0.99, and no sample is abstained on. Cohort identity is therefore almost
perfectly decodable from oligodendrocyte pseudobulk, which is what a strong batch structure
looks like, whereas the stage label is not, which is what a label without an ordering looks
like. The failure is specific to the label and not to the pipeline, a distinction that an
accuracy alone cannot make and that the leave-one-bank-out result had already indicated, with
stage accuracy of 0.095 against 0.381 in the held-out UK bank.

The practical consequence is a reporting standard rather than a verdict on MS biology. A stage
classifier trained on one resource and validated within it reports an accuracy that mixes
control-versus-lesion detection with cohort identity, and the mixture stays invisible unless
the confusion matrix and the abstention rate are shown. We therefore report both, and we ship
the harness so that the same two numbers can be produced for any new resource in one command,
these being accuracy against the majority baseline on a held-out cohort and the fraction of
samples on which the conformal set is the whole label space. On the public data the second
number is 1.00 for stage and 0.00 for diagnosis, and that gap, not the accuracy, is the
measurement.


---

## Discussion

This study began as an attempt to integrate public multiple-sclerosis datasets and ended by
measuring the axis along which those datasets are organised. Across 335,694 white-matter
nuclei from 47 donors, lesion stage accounted for 0.5% of transcriptional variance once donor
was removed, less than the 0.9% that shuffled labels produced, whereas donor accounted for
64.8%. The same null held in seven oligodendrocyte clusters, in the composition of the tissue
and, within its lower resolution, in a second cohort. It is not a consequence of insufficient
material: the design that produced it would have detected an effect of 28.8% of within-donor
variance with 80% power, and a single pre-specified contrast 16.3%.

These observations indicate a property of the label rather than of the tissue. A stage label
is not a measurement of what a block contains; it is a pathologist's summary of that block,
attached after the fact, at a grain that may be coarser than the biology it is used to index.
The present results indicate that this summary, as currently produced and shared, carries
almost no information about which genes a sample expresses, and they leave open that lesions
differ in ways this instrument cannot resolve. The null is thus a statement about resolution,
not about biology, which is why the recommendations below concern design rather than analysis.

**Report a detection floor, not only a p-value.** A p-value cannot distinguish "there is no
effect" from "this design had no power", and the literature currently reports the first
interpretation by default. The floor is computable before data collection from two columns of
labels, and it converts every negative result into an upper bound that can be compared across
studies. Two reporting conventions matter, however. The floor is a population-scale quantity
and must be named as such, whereas the smallest significant sample R² is a different number
with a non-zero null expectation (8.9% here) and must not be placed beside it; and a design
whose power never reaches the target at any effect size should be reported as unable to test
the question rather than as a negative finding, as three of the ten designs examined here
should be.

**Change where the label is attached.** The most striking number in this paper is not the
28.8% floor of the best-powered activity-axis design but the 5.9% floor of a lesion-zone
resource in the same tissue with 21 fewer MS donors. Both come from the same statistic, the
same simulation and nothing but the stage and donor labels, so their difference is not a
platform effect, not a sample-size effect and not a pipeline effect; it is the difference
between comparing blocks across donors and comparing regions within one donor's section.
Labelling regions inside a single section, and pairing each lesion region with a
normal-appearing white matter region from the same section, lowers the floor by a factor of
4.9. A study of lesion biology should therefore be designed around within-donor contrasts from
the outset, because no number of additional donors buys back a design that compares blocks.

The feasibility constraint is sampling rather than technology. In autopsy tissue[18] one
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
unit of contribution is currently the matrix — accessions, nuclei, clusters — yet the matrix is
not the part that determines what can be asked. The part that determines it is the design
table: which sample came from which donor, which region, which section, which histological
label, and how those labels were produced. We therefore release the design tables and the tool
that consumes them, so that a reader can evaluate a resource before downloading it and a new
resource can be checked against the same floor.

The transfer harness makes the same point from the other side. A classifier trained on one
cohort and applied to another recovers diagnosis (0.946) and brain bank (0.739) but refuses to
assign a stage: at 90% coverage its prediction set is the entire label space. When forced to
choose it returns the majority class — 15 of 16 target samples were called normal-appearing
white matter, and in the reverse direction all 62 were called chronic inactive — which is what
a model does when a label carries no recoverable ordering. The failure is informative rather
than embarrassing, because the same features identify the cohort of origin with 0.991 accuracy:
the features are not impoverished, the label is. Any new staged resource might report these
two numbers, cross-cohort accuracy against the majority baseline and the fraction of samples on
which the conformal set is the whole label space, since together they separate a label that
transfers from a model that is guessing.

Several limitations bound these conclusions. The transcriptomic variance analyses are white
matter and they are 10x 3′, whereas the chromatin and spatial designs we added[10,17]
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

## Conclusions

The lesion-stage axis is used as a measuring instrument, yet it has never been calibrated.
Across every public resource that annotates lesions per sample, the best-powered activity-axis
design needs a 28.8% true stage effect to reach 80% power, whereas the effect actually observed
in that resource is 0.5%. The null is not an artefact of averaging, of composition or of the
assay: it holds at the substate level, at the donor level, and against a positive control that
detects a 27-point compositional shift. It is nevertheless a statement about a label rather
than about biology, since the label as currently produced and shared does not carry a
recoverable ordering.

The way out is design rather than more data. A lesion-zone resource from the same tissue, with
21 fewer MS donors and a different platform, reaches a floor of 5.9% because its labels vary
within a donor instead of between donors, and the fivefold difference that follows is the
paper's central result as well as its practical instruction. Attaching the label inside the
block, pairing each lesion with normal-appearing white matter from the same section, and giving
every donor at least two samples require no new technology; they require that the design table
be treated as part of the result.

These findings indicate that the resolution of a lesion-stage study is fixed before any
measurement is made. We release `stagemde`, the design tables, the label crosswalk and the
portal so that the next study can compute its own floor before collecting a single sample, and
so that a published stage claim can be checked against the design that produced it. Whether a
within-section design delivers the gain its floor predicts deserves investigation in the
samples themselves.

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

GSE281805 distributes 232 GeoMx regions of interest[16] as `.dcc` files inside one RAW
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
replicates[19]. Library size was computed per pseudobulk sample and expression was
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

Significance was assessed by permuting stage labels across samples 500 times[20] and
rebuilding the whole decomposition each time. The p-value is the fraction of permuted
unique-stage shares at least as large as the observed value.

The same procedure was repeated within each oligodendrocyte cluster (Oligo_A to Oligo_G),
requiring at least 20 nuclei per sample-cluster, with 15 components. Cluster-level tests use a
weighted average over components and are therefore more precise but less powerful against a
single coordinated direction than the pseudobulk test; they are reported as supporting
evidence, and the quantitative detection floor is taken from the pseudobulk test only.

### Minimum detectable effect

A p-value cannot distinguish "no effect" from "no power"[12]. For each design we therefore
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
stage panel validated by Jäkel et al.[6] and derived from the mouse lineage markers of
Marques et al.[15]. Assignment is at cluster level, so the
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

Abstention uses split-conformal prediction sets[13,14] with the adaptive (APS)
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

Source pseudobulk was the Macnair[8] oligodendrocyte matrix described above (92 samples
× 16,622 genes). Target pseudobulk was built for GSE118257[6] by summing oligodendrocyte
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

## Declarations

**Ethics approval and consent to participate.** Not applicable. All data analysed here are
publicly available and no individual-level or controlled-access data were accessed.

**Consent for publication.** Not applicable.

**Availability of data and materials.** All primary datasets are public: GSE118257, GSE149326,
GSE231584, GSE231586, GSE277430, GSE277435, GSE279180, GSE279181 and GSE281805, plus the
published Macnair et al. white-matter atlas. No controlled-access or individual-level data are
redistributed. The `stagemde` package (version 1.3.0, MIT licence), the 13 bundled design
tables, the label crosswalk, the detection-floor tables, the transfer results and the portal
are available at https://github.com/xuxu-neuroscience/stagemde and archived at https://doi.org/10.5281/zenodo.25154970, and the supplementary tables are provided as
Additional file 1. The portal is a self-contained page with no external requests.

**Competing interests.** The authors declare that they have no competing interests.

**Funding.** This work was supported by the Ministry of Science and Technology of the People's Republic of China (2021ZD0201700 to Y.T.) and by the National Natural Science Foundation of China (32170956, 31371075 and 31871030 to Y.T.).

**Authors' contributions.** Conceptualization: YT. Methodology: XH. Software: XH. Formal analysis: XH. Investigation: XH. Data curation: XH. Writing – original draft: XH. Writing – review & editing: YT. Visualization: XH. Supervision: YT. Project administration: YT. Funding acquisition: YT.

**Acknowledgements.** Not applicable.

## Figure legends

**Fig. 1 Public material for lesion-stage claims.** (A) Funnel from 1,126 multiple sclerosis
GEO series to 54 human CNS datasets, 9 with a per-sample lesion stage, and 3 single-nucleus
activity-axis resources. (B) MS donors per resource, coloured by label axis; open triangles
denote resources that expose no donor field, and the inferred single-donor resource is marked.
(C) Stage by brain bank for the largest resource; chronic active lesions are confined to one
bank (17/17) and active lesions are concentrated (20/21). (D) Form of the ten datasets that
publish no series matrix: one tidy matrix, per-sample raw archives, or instrument output plus
images. Data are in Table 1 and the source data provided with the paper.

**Fig. 2 Donor identity dominates white-matter transcriptomes.** (A) Variance partition for
seven cell classes: marginal stage, marginal donor, marginal bank and their unique shares
after the other term is removed. (B) Observed unique stage (0.5%) against the permutation null
(500 shuffles; mean 0.9%, 95th percentile 1.6%), and the corresponding donor null. (C)
Per-component stage and donor R² for the first 20 components. (D) Unique stage against unique
donor for each cell class. Pseudobulk was computed per sample and cell class; the statistic is
a share of total variance on the donor-residual scale.

**Fig. 3 The null is not an artefact of averaging.** (A) Unique stage for the seven
oligodendrocyte clusters, with the permutation 95th percentile and donor R². (B) Mean
expression of the 20-gene six-state marker panel in each cluster, row z-scored; all seven Oligo
clusters are MBP/PLP1/MOG-high and are assigned to MOL by argmax. (C) OPC/COP fraction by
stage, cell-weighted and donor-weighted. (D) The same fraction for 73 donor-by-stage groups;
the apparent cell-weighted gradient disappears when donors are the unit. Cluster-level tests
are supporting evidence; the quantitative floor is taken from the pseudobulk test.

**Fig. 4 Label placement sets the detection floor.** (A) MDE80 for ten staged designs, coloured
by label axis; hatched bars never reach 80% power at any effect size. (B) MDE50–MDE80 range for
the same designs. (C) Power curve for the largest activity-axis design, with the observed 0.5%
effect, its 28.8% MDE80 and the 5.9% floor of the lesion-zone design. MDE is a population-scale
share of within-donor variance, not the minimum significant sample R² (20.2% for the same
design), which is reported separately.

**Fig. 5 Three modalities, three limits, one positive control.** (A) snATAC lesion-versus-NAWM
contrast on components 2–12, with the permutation null (95th percentile 47.0%). (B) Visium
lesion-versus-control contrast (22.5%, p = 0.089) and the white-matter-only subset. (C)
Oligodendrocyte fraction in demyelinated versus myelinated cortex (7.9% versus 35.0%; exact
permutation over 1,716 partitions, p = 0.0006). (D) Observed versus predicted differences for
the cortical contrast and for the OPC fraction between active and remyelinating lesions. The
positive control shows that the composition test detects a 27-point shift when one exists.

**Fig. 6 Prediction recovers coarse axes and abstains on stage.** (A) Selective prediction
curves for five label definitions; the stage curve stays on the majority baseline. (B)
Confusion matrix for the six-stage classifier; normal white matter is recovered 11/13 times and
chronic inactive lesions 0/13. (C) Conformal set size against coverage; at 90% coverage the
stage set is the whole label space. (D) Leave-one-bank-out accuracy. (E) Cross-cohort transfer:
six-class and within-lesion accuracy, and cohort identity as a positive control. Error bars are
absent because each point is a single held-out partition; permutation p-values are reported in
the text.

---

## Table 1

**Table 1 Ten staged multiple sclerosis resources on one detection-floor scale.**

Columns: n, MS donors, label axis, MDE50, MDE80, single-contrast MDE80, and whether 80% power
is reachable at any effect size. MDE values are shares of within-donor variance. Designs with
one sample per donor are in between-subject mode; resources that expose no donor field give
optimistic (lower-bound) floors.

| resource | samples | MS donors | stage scheme | labels | modality | df | MDE50 | MDE80 | 1-df MDE80 | peak power | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GSE281805 | 232 | 26 | zone | 4 | GeoMx spatial | 3/203 | 2.7 | 5.9 | 4.0 | 1.00 | rim / centre / NAWM AOIs inside blocks; 26 donors from title prefixes |
| Macnair 2025 (WM) | 92 | 47 | activity | 6 | snRNA (10x 3') | 4/41 | 18.2 | 28.8 | 16.3 | 1.00 | reference design; 4 of 5 stage contrasts are testable within donor |
| GSE149326 | 43 | 11 | area | 4 | LCM bulk | 3/29 | 15.6 | 30.0 | 20.0 | 1.00 | WML/GML/NAWM/NAGM, not the activity axis |
| GSE277430 | 19 | 13 | cortex | 3 | snRNA | 2/16 | 26.1 | 39.4 | 31.9 | 0.99 | cortical demyelination, not the activity axis; 1 sample/donor |
| GSE279181 | 18 | not exposed | activity | 3 | Visium | 2/15 | 27.2 | 43.1 | 35.6 | 0.99 | no donor field; 12 MS sections from <=6 donors by age -> MDE is optimistic |
| GSE279180 | 16 | not exposed | activity | 3 | snRNA | 2/13 | 29.1 | 48.8 | 39.4 | 0.94 | activity axis hidden under the key 'genotype'; no donor field |
| GSE118257 | 11 | 4 | activity | 5 | snRNA | 1/7 | 40.8 | 60.0 | 60.0 | 0.82 | 5-stage test has 35% peak power; only the lesion/NAWM contrast is usable |
| GSE231584 | 7 | 4 | activity | 4 | snATAC | 1/5 | 43.7 | n/a | n/a | 0.69 | 4 labels, 7 MS samples / 4 donors -> only lesion vs NAWM identifiable |
| GSE231586 | 8 | 1 | activity | 3 | spatial | 2/5 | 53.8 | n/a | n/a | 0.60 | single inferred donor (all age 61, one harvest batch) |
| GSE277435 | 12 | 7 | activity | 5 | Visium | 1/4 | 52.8 | n/a | n/a | 0.62 | 8 lesion : 4 control; 3 controls include cortex |

## References

1. Reich DS, Lucchinetti CF, Calabresi PA. Multiple Sclerosis. N Engl J Med. 2018;378(2):169-180. doi:10.1056/NEJMra1401483.
2. Kuhlmann T, Ludwin S, Prat A, Antel J, Brück W, Lassmann H. An updated histological classification system for multiple sclerosis lesions. Acta Neuropathol. 2017;133(1):13-24. doi:10.1007/s00401-016-1653-y.
3. Franklin RJ, Ffrench-Constant C. Remyelination in the CNS: from biology to therapy. Nat Rev Neurosci. 2008;9(11):839-55. doi:10.1038/nrn2480.
4. Lucchinetti C, Brück W, Parisi J, Scheithauer B, Rodriguez M, Lassmann H. Heterogeneity of multiple sclerosis lesions: implications for the pathogenesis of demyelination. Ann Neurol. 2000;47(6):707-17. doi:10.1002/1531-8249(200006)47:6<707::aid-ana3>3.0.co;2-q.
5. Frischer JM, Weigand SD, Guo Y, Kale N, Parisi JE, Pirko I, et al. Clinical and pathological insights into the dynamic nature of the white matter multiple sclerosis plaque. Ann Neurol. 2015;78(5):710-21. doi:10.1002/ana.24497.
6. Jäkel S, Agirre E, Mendanha Falcão A, van Bruggen D, Lee KW, Knuesel I, et al. Altered human oligodendrocyte heterogeneity in multiple sclerosis. Nature. 2019;566(7745):543-547. doi:10.1038/s41586-019-0903-2.
7. Schirmer L, Velmeshev D, Holmqvist S, Kaufmann M, Werneburg S, Jung D, et al. Neuronal vulnerability and multilineage diversity in multiple sclerosis. Nature. 2019;573(7772):75-82. doi:10.1038/s41586-019-1404-z.
8. Macnair W, Calini D, Agirre E, Bryois J, Jäkel S, Smith RS, et al. snRNA-seq stratifies multiple sclerosis patients into distinct white matter glial responses. Neuron. 2025;113(3):396-410.e9. doi:10.1016/j.neuron.2024.11.016.
9. Absinta M, Maric D, Gharagozloo M, Garton T, Smith MD, Jin J, et al. A lymphocyte-microglia-astrocyte axis in chronic active multiple sclerosis. Nature. 2021;597(7878):709-714. doi:10.1038/s41586-021-03892-7.
10. Lerma-Martin C, Badia-I-Mompel P, Ramirez Flores RO, Sekol P, Schäfer PSL, Riedl CJ, et al. Cell type mapping reveals tissue niches and interactions in subcortical multiple sclerosis lesions. Nat Neurosci. 2024;27(12):2354-2365. doi:10.1038/s41593-024-01796-z.
11. Absinta M, Sati P, Masuzzo F, Nair G, Sethi V, Kolb H, et al. Association of Chronic Active Multiple Sclerosis Lesions With Disability In Vivo. JAMA Neurol. 2019;76(12):1474-1483. doi:10.1001/jamaneurol.2019.2399.
12. Lakens D. Sample Size Justification. Collabra: Psychology. 2022;8(1):33267. doi:10.1525/collabra.33267.
13. Angelopoulos AN, Bates S. A gentle introduction to conformal prediction and distribution-free uncertainty quantification. arXiv. 2021. https://arxiv.org/abs/2107.07511
14. Romano Y, Sesia M, Candès EJ. Classification with valid and adaptive coverage. arXiv. 2020. https://arxiv.org/abs/2006.02544
15. Marques S, Zeisel A, Codeluppi S, van Bruggen D, Mendanha Falcão A, Xiao L, et al. Oligodendrocyte heterogeneity in the mouse juvenile and adult central nervous system. Science. 2016;352(6291):1326-1329. doi:10.1126/science.aaf6463.
16. Merritt CR, Ong GT, Church SE, Barker K, Danaher P, Geiss G, et al. Multiplex digital spatial profiling of proteins and RNA in fixed tissue. Nat Biotechnol. 2020;38(5):586-599. doi:10.1038/s41587-020-0472-9.
17. Elkjaer ML, Hartebrodt A, Oubounyt M, Weber A, Vitved L, Reynolds R, et al. Single-Cell Multi-Omics Map of Cell Type-Specific Mechanistic Drivers of Multiple Sclerosis Lesions. Neurol Neuroimmunol Neuroinflamm. 2024;11(3):e200213. doi:10.1212/NXI.0000000000200213.
18. Dutta R, Mahajan KR, Nakamura K, Ontaneda D, Chen J, Volsko C, et al. Comprehensive Autopsy Program for Individuals with Multiple Sclerosis. J Vis Exp. 2019;(149). doi:10.3791/59511.
19. Squair JW, Gautier M, Kathe C, Anderson MA, James ND, Hutson TH, et al. Confronting false discoveries in single-cell differential expression. Nat Commun. 2021;12(1):5692. doi:10.1038/s41467-021-25960-2.
20. Phipson B, Smyth GK. Permutation P-values should never be zero: calculating exact P-values when permutations are randomly drawn. Stat Appl Genet Mol Biol. 2010;9:Article39. doi:10.2202/1544-6115.1585.

## Additional file 1

**Additional file 1: Supplementary Tables S1–S26.** S1 variance decomposition; S2
oligodendrocyte substate statistics; S3 six-state scores; S4 marker-heatmap values; S5
snATAC barcode-to-sample mapping; S6 design table; S7 census classification; S8
within-cohort transfer; S9 cross-cohort transfer. S10–S26 are the per-claim tables behind
the remaining numbers: the 500-permutation null, the two per-bank decompositions, the two
MDE predictions, the positive-control composition contrast, OPC weighting, per-donor
composition, the audit of the ten series without a processed matrix, the within- and
cross-cohort confusion matrices, leave-one-bank-out transfer, the conformal alpha sweep,
the 92-sample design table, the stage-by-bank collinearity, the field-by-field value scan,
the lesion-only confusion matrix and the snATAC power result. Each sheet is an unmodified
copy of the source table, with the file name recorded in the README sheet.
