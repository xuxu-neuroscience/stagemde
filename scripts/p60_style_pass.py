"""Apply the style pass to Results and Methods, paragraph by paragraph.

Rules enforced here, so that the rewrite cannot silently damage the paper:

  * each rewrite is anchored on a distinctive substring and must match exactly one
    paragraph; zero or two matches abort the run,
  * the numeric tokens of the touched paragraphs must be preserved as a multiset
    (a rewritten sentence may move a number, never drop or invent one),
  * paragraphs are re-wrapped at the same width the draft already uses,
  * the file is only written if every rewrite applied.

The prose changes follow the english-writing-style profile: contrast-driven connectives
(however / in contrast / whereas / nevertheless), long sentences with participial
postmodification, "specifically" to narrow a generalisation, no em-dash insertions, and
section closers built on "Together, these ...". No claim, number or citation is altered.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIDTH = 95

# ---------------------------------------------------------------- rewrites

RESULTS = [
    ("Adding datasets cannot answer the question",
     "Adding datasets cannot answer the question this paper asks, so the first result is a "
     "census rather than an integration. Starting from 1,126 GEO series that mention multiple "
     "sclerosis, we identified 233 that are single-cell or spatial, and 54 of those that derive "
     "from human CNS tissue; these 54 constitute the entire public material on which any claim "
     "about lesion-stage-specific cell states in human tissue now rests."),

    ("Only nine of the 54 annotate a lesion stage per sample",
     "Only nine of the 54 annotate a lesion stage per sample, and even those do not announce it "
     "in the same way. Seven expose it under a key whose name carries a stage vocabulary "
     "(`lesion`, `lesion type`, `tissue pathology`, `pathological stage`, `tissue subtype`, "
     "`area`), whereas two carry the same information under a key that does not, activity stages "
     "sitting under `genotype` in GSE279180 and rim, centre and NAWM zones under `location` in "
     "GSE281805. A search restricted to a short list of plausible field names therefore misses "
     "both, and the seven that such a search does find are distributed over six different key "
     "names, so no fixed vocabulary retrieves them. Specifically, thirteen datasets group samples "
     "by disease only (MS versus control), and the remaining 34 expose no usable per-sample label "
     "at all, whatever their size (Fig. 1A)."),

    ("Of the nine staged resources, only three are single-nucleus",
     "Of the nine staged resources, only three are single-nucleus assays on the activity axis, "
     "namely GSE118257, GSE231584 and GSE279180, and their MS donor counts are 4, 4 and, because "
     "the header exposes no donor field, unknown. Across all activity-axis designs the donor "
     "situation is the same: four report donor identities (4, 4, 7 and 47 MS donors, with a "
     "median of 5.5 donors among the four activity-axis resources that report any), one is a "
     "single inferred donor (eight samples, identical age, one harvest batch), and two expose "
     "none (Fig. 1B). A stage effect estimated within a donor requires at least two samples per "
     "donor, and the one resource that supplies that structure at scale is a single resource."),

    ("The material is also less reusable than its accession count suggests",
     "The material is also less reusable than its accession count suggests, and here the gap is "
     "metadata rather than sequence. Ten of the 54 have no series matrix at all: of those ten, "
     "four provide a single tidy matrix among the supplementary files, five provide per-sample "
     "raw archives only, and one provides instrument output alongside images (Fig. 1D). Among "
     "them sit the two most obvious inputs for a reanalysis, GSE208747, with 218 spatial samples, "
     "and GSE180759, the expression matrix behind a widely cited lesion-stage comparison; neither "
     "can be reanalysed without re-running alignment, and neither publishes the sample-level "
     "annotation on which its stage claim depends. A field that reuses public data should count "
     "assembled matrices, not accessions."),

    ("Finally, the labels are not independent of the banks",
     "Finally, the labels are not independent of the banks that produced them. In the largest "
     "resource, chronic active lesions come from a single bank (17 of 17) and active lesions are "
     "almost as concentrated (20 of 21), which gives Cramér's V = 0.55 between stage and bank "
     "(Fig. 1C). Any stage contrast estimated across the whole resource therefore carries a bank "
     "contrast with it, and the two cannot be separated without within-bank replication; this is "
     "the structural reason the rest of the paper works within donors rather than across them, "
     "the cross-donor comparison being the place where stage and bank, and stage and donor, "
     "become the same variable."),

    ("None of this argues that the biology is absent",
     "None of this argues that the biology is absent; it argues that the instrument has never "
     "been calibrated. Nine staged resources, three of them single-nucleus on the activity axis; "
     "a median of 5.5 donors among the four activity-axis resources that report any; ten datasets "
     "that cannot be reused without realignment; and a stage label collinear with the bank from "
     "which it came. Together, these observations define the question the remaining results "
     "address, which is not whether a stage effect exists but what such an instrument can and "
     "cannot see."),

    ("The resource that can support the question is the Macnair collection",
     "The resource that can support the question is the Macnair collection[@macnair], which "
     "supplies 335,694 nuclei from 92 samples, 47 donors, six stages and three brain banks. "
     "Because the unit of the stage label is the sample whereas the unit of confounding is the "
     "donor, we aggregated counts to sample × cell type and worked on the donor-residual scale "
     "throughout: for each cell type we took the 20 leading components of the sample-by-sample "
     "expression matrix, computed the adjusted R² of each component against stage, donor and "
     "bank, and combined the components with their eigenvalue weights, so that unique stage is "
     "the gain from adding stage to a model that already contains donor and unique donor is the "
     "mirror image."),

    ("The partition is the same in every cell type",
     "The partition is the same in every cell type. In oligodendrocytes (191,804 nuclei), stage "
     "alone explains 3.7% of the variance, donor alone 68.7%, bank alone 4.2%, and the two "
     "together 67.1%, leaving a unique share of 0.5% for stage and 64.8% for donor (Fig. 2A). "
     "The same asymmetry holds at 0.5% and 68.4% in astrocytes (41,842 nuclei), 1.1% and 75.5% in "
     "microglia (40,151) and 0.5% and 50.7% in the OPC/COP class (12,971), and across all 335,694 "
     "nuclei the unique stage share is 1.2% against 62.3% for donor. Nor is it an artefact of "
     "collapsing cells into samples: on every one of the first 20 components the donor term "
     "exceeds the stage term, usually by an order of magnitude (Fig. 2C)."),

    ("Two structural facts constrain",
     "Two structural facts constrain how that 0.5% should be read. The 92 samples come from 47 "
     "donors at 1.96 samples per donor, 26 donors contributing a single sample and 21 "
     "contributing two or more, and those 21 supply 66 of the 92 samples, so the stage contrast "
     "is identified within the 66 samples whose donors appear more than once while the other 26 "
     "inform the donor term without being able to separate stage from it; the floor of 28.8% is "
     "the price of that structure, and it is why a sample count in the nineties does not buy the "
     "resolution a balanced design with the same count would. Second, the joint model explains "
     "less than the donor term alone (67.1% against 68.7%), because the adjusted R² penalises the "
     "four stage degrees of freedom: the stage term is not merely small, it is smaller than the "
     "cost of estimating it."),

    ("Permutation puts the stage estimate below its own null",
     "Permutation puts the stage estimate below its own null. Shuffling stage labels 500 times "
     "while keeping the donor structure intact gives a null distribution for unique stage with "
     "mean 0.90% and 95th percentile 1.63%, whereas the observed value is 0.52%, below the null "
     "mean, so that p = 0.80: a labelling no more informative than a random one would typically "
     "explain more variance than the real labels do (Fig. 2B). The donor term moves in the "
     "opposite direction, its null mean of 8.5% and 95th percentile of 16.1% sitting far below an "
     "observed 64.8% (p < 0.002). The test is therefore sensitive to a donor effect of the size "
     "that exists, and returns nothing for stage, the two results coming from one procedure "
     "rather than from one analysis that works and another that does not."),

    ("Restricting to a single bank does not rescue",
     "Restricting to a single bank does not rescue the stage term. Within Amsterdam samples (59 "
     "samples, 30 donors) unique stage is 0.49% against 55.1% for donor, and within the UK bank "
     "(20 samples, 7 donors) unique stage rises to 2.6% while donor stays at 57.0%. That rise is "
     "what a smaller sample does to an estimate near zero rather than evidence that the UK bank "
     "holds the signal: the two estimates bracket zero, and neither is distinguishable from it at "
     "this sample size."),

    ("Composition behaves the same way at the donor level",
     "Composition behaves the same way once it is measured at the donor level. Aggregating the "
     "OPC/COP share to 73 donor-by-stage groups gives 4.8% in active lesions, 4.2% in chronic "
     "active, 3.1% in chronic inactive, 6.1% in normal-appearing white matter, 3.0% in "
     "remyelinating and 6.4% in control white matter, so the decline from active to remyelinating "
     "amounts to 1.8 points against a between-donor standard deviation of 3.1 points; a "
     "Kruskal-Wallis test within the Amsterdam bank gives p = 0.78, Spearman's rho against stage "
     "order is −0.03 (p = 0.83), and a permutation test on the between-stage spread gives "
     "p = 0.70. Cell-weighted and donor-weighted estimates of the same quantity differ by about a "
     "point and agree on the shape, indicating that the null is not an artefact of how cells are "
     "counted."),

    ("The result is narrower than it may read",
     "The result is narrower than it may read. It does not indicate that stage has no biological "
     "consequence, nor that a stage-specific cell state is absent; it indicates that once the "
     "donor is accounted for, the stage label carries 0.5% of the variance in this resource, "
     "below what a random relabelling produces, in every cell type, on every component and in "
     "both banks separately. Any claim of a stage-specific transcriptional state in these data "
     "has to survive that number."),

    ("A pseudobulk variance decomposition can be accused",
     "A pseudobulk variance decomposition can be accused of averaging away the thing it is "
     "looking for, since a stage-specific state confined to a minority of cells may leave the "
     "sample-level mean unmoved. We therefore repeated the analysis at the level of the seven "
     "oligodendrocyte clusters that the resource itself defines, each cluster being a data-driven "
     "state rather than a mixture, and required at least 20 nuclei per sample in each cluster. "
     "This is a stronger test of the same null, because stage information, if it exists in any "
     "state, should appear in the state that carries it."),

    ("It appears in none.",
     "It appears in none. Across the seven clusters the unique stage share ranges from −0.001 to "
     "−0.106 with a median of −0.019, whereas the unique donor share stays between 0.51 and 0.64 "
     "in the six clusters that have adequate material (Fig. 3A). The negative signs are not "
     "evidence of an effect in the opposite direction; they are what an adjusted R² difference "
     "looks like when the added term contributes nothing and the adjustment removes a degree of "
     "freedom. The one cluster with a different profile, Oligo_F, rests on 5,515 nuclei from 13 "
     "samples and 5 donors, with a donor R² of 0.25 and a null 95th percentile of 0.174, and is "
     "reported separately as an underpowered cluster rather than as a counterexample."),

    ("The substate statistic itself needs one qualification",
     "The substate statistic itself needs one qualification. It is a weighted average over 15 "
     "components, so its permutation null is narrow (95th percentiles of 0.022–0.030), and that "
     "narrowness does not license the reading that the design can detect a 2% effect: the "
     "quantitative floor for these data is the one derived from the single-vector pseudobulk test "
     "(28.8%). The substate analysis is supporting evidence that the null is not an averaging "
     "artefact, not an independent measurement of the floor."),

    ("The seven clusters are also not seven lineage states",
     "The seven clusters are also not seven lineage states. Scoring each cluster against the "
     "Jäkel panel[@jakel;@marques] for the six oligodendrocyte states assigns all seven to MOL, "
     "with a margin of 0.75 to 1.71 over the runner-up, and the marker heatmap shows why, MBP, "
     "PLP1 and MOG standing high in every Oligo cluster while the OPC genes remain confined to "
     "the OPC clusters (Fig. 3B). The two OPC clusters are assigned to OPC, as expected, and the "
     "small COP cluster to NFOL, which is a reminder that the transitional labels in this "
     "literature are marker-based rather than functional. In adult white matter, then, the "
     "heterogeneity that the resource resolves is heterogeneity within myelin-forming "
     "oligodendrocytes, and it is that heterogeneity which carries no stage information."),

    ("One limit of this analysis should be stated",
     "One limit of this analysis should be stated rather than argued away. The seven clusters are "
     "the resource's own partitioning, not a re-clustering of ours, and they cover 191,161 of the "
     "191,804 oligodendrocyte nuclei after the 20-nuclei-per-sample filter, so essentially the "
     "whole class is tested; the test, however, asks whether *this* partition carries stage "
     "information and not whether some other partition would. Re-clustering at a different "
     "resolution would be a different paper, and a reader who suspects that the informative state "
     "was merged into a larger cluster should note that the same suspicion applies to the "
     "original resource, which resolved seven states and reported stage differences among them."),

    ("A cell-weighted fraction over-weights samples",
     "A cell-weighted fraction over-weights samples that contribute many cells and could in "
     "principle create a gradient that the donor-level analysis does not see. It does not: "
     "cell-weighted OPC/COP falls from 4.3% in active lesions to 3.1% in remyelinating ones, "
     "donor-weighted from 4.8% to 3.0%, against a between-donor spread of 3.1 points (Fig. 3C–D). "
     "The two weightings differ by about a point and agree on the shape, so no weighting choice "
     "turns this into a detectable gradient."),

    ("Together, the substate and composition analyses close",
     "Together, the substate and composition analyses close the two escape routes from Results 2, "
     "indicating that the null is produced neither by mixing states inside a pseudobulk sample "
     "nor by counting cells instead of donors; it is what the stage label does in this tissue at "
     "this resolution."),

    ("Lesion-stage claims are read as if an effect size meant the same thing",
     "Lesion-stage claims are read as though an effect size meant the same thing in every "
     "resource, and it does not. A design that compares lesions across donors has to absorb donor "
     "variance before any stage contrast becomes visible, whereas a design that compares zones "
     "inside one tissue block does not, and the two can differ by an order of magnitude while "
     "both are reported as \"stage effects\" with a p value attached. To make that difference "
     "visible we computed, for every public resource that annotates lesions per sample, the "
     "smallest true stage effect the design could detect at 80% power (MDE₈₀) on the "
     "donor-residual scale, using only the design's own labels, namely sample count, donor "
     "identities and the stage distribution. Because the quantity does not depend on which genes "
     "are measured, it can be computed before any expression matrix is downloaded and is "
     "comparable across platforms (Table 1)."),

    ("The best-powered activity-axis resource is also the largest",
     "The best-powered activity-axis resource is also the largest. With 92 samples from 47 donors "
     "and six stages, the Macnair design detects a true stage effect of 18.2% of within-donor "
     "variance half the time and 28.8% of it 80% of the time, and a pre-specified single contrast "
     "lowers the floor to 16.3% (Fig. 4A–B). Against that, the effect actually observed in this "
     "resource is 0.5% (Fig. 2), 55-fold below the omnibus floor and 31-fold below the "
     "single-contrast one. The power curve makes the consequence explicit: at a true effect of 1% "
     "this design rejects the null 12% of the time and needs a 7% effect before it reaches 87% "
     "(Fig. 4C), so an observed 0.5% falls in a region where the design has roughly 8% power. The "
     "published p value for this contrast is therefore uninformative about absence, and what the "
     "design licenses is the statement that a stage effect larger than 28.8% would have been "
     "seen."),

    ("Every other public activity-axis design is worse",
     "Every other public activity-axis design is worse, and one of them is worse in a way that "
     "adding samples cannot repair. The three activity-axis resources that can reach 80% power at "
     "all have floors of 43.1%, 48.8% and 60.0% (35.6%, 39.4% and 60.0% for a single contrast), "
     "and the two most favourable of the three, GSE279181 and GSE279180, do not expose donor "
     "identifiers at all, so their floors rest on the optimistic assumption of one sample per "
     "donor and are lower bounds. A fourth resource, GSE277430, reaches 39.4% on a different "
     "axis, cortical demyelination, and its 13 MS samples come from 13 different donors: with one "
     "sample per donor there is no within-donor contrast to compute, donor and stage being "
     "completely confounded (Cramér's V = 1.00), which is a failure mode that no amount of "
     "sequencing depth addresses. A fifth, GSE149326, measures lesion area rather than activity "
     "in LCM bulk tissue and reaches 30.0%."),

    ("Three designs cannot reach 80% power at any effect size",
     "Three designs cannot reach 80% power at any effect size. For GSE118257 the five-stage test "
     "has 4 residual degrees of freedom against 11 samples, so the smallest sample R² that could "
     "be significant at α = 0.05 is 86.5% and the peak power of the design is 0.35; its "
     "lesions-versus-NAWM contrast remains usable (MDE₈₀ 60.0%), but the five-stage comparison "
     "for which the resource is usually cited does not. GSE231584 (7 MS samples, 4 donors, four "
     "labels), GSE231586 (8 samples from a single inferred donor) and GSE277435 (8 lesions "
     "against 4 controls) peak at 0.69, 0.61 and 0.62 respectively, and for these a "
     "non-significant result carries no information about the axis, the correct statement being "
     "that the data cannot test it."),

    ("The contrast that carries the paper is a resource on a different axis",
     "The contrast that carries the paper comes from a resource on a different axis in the same "
     "disease and the same tissue. GSE281805 annotates 232 regions from 26 donors by **zone**, "
     "namely lesion rim, lesion centre and normal-appearing white matter, rather than by "
     "whole-lesion stage, and the design is paired at the donor level, which is verifiable from "
     "the series header: all 23 MS donors contribute both sides of the contrast, with at least "
     "four NAWM regions and at least four lesion regions each. With 21 fewer donors than the "
     "Macnair design and a different platform (GeoMx)[@merritt], its floor is 5.9% (2.7% at 50% "
     "power; 4.0% for a single contrast), five times lower than the best activity-axis design, in "
     "the same tissue and with less material (Fig. 4A). The mechanism is not the platform but "
     "where the label is attached: a whole-lesion label varies between donors, so the donor must "
     "be modelled before the label can be read, whereas a zone label varies within a donor, so "
     "the comparison is made where the confounders are shared. Three caveats belong in the same "
     "sentence. The zone resource is spatial transcriptomics rather than snRNA; the header "
     "records no block or slide field; and the DCC files carry no X/Y coordinates, so how far "
     "apart a rim and its NAWM region sat is still unrecorded. The header's silence is not the "
     "whole story, however: every DCC names its own GeoMx geometry "
     "(`DSP-<plate>-<block>-<well>`), and the DCC header repeats plate and well, which resolves "
     "the 232 regions onto **five tissue sections**. On that definition **23 of 23 MS donors** "
     "have at least one lesion region on a section that also carries their own NAWM, **20 of 23** "
     "have every lesion region there, and **106 of 118 lesion regions (89.8%)** share a section "
     "with the same donor's NAWM, so the pairing is within a section for most regions and within "
     "a donor for all of them, while adjacency remains unmeasured. The fivefold difference should "
     "therefore be read as the expected direction and magnitude of a within-donor contrast rather "
     "than as a measured platform effect."),

    ("Two scales are reported separately and should not be confused",
     "Two scales are reported separately and should not be confused. MDE is a property of the "
     "design in population units, the share of within-donor variance a true effect must have to "
     "be detected, whereas the minimum significant sample R², df₁F/(df₁F+df₂), is a property of "
     "the test on the sample at hand: for the Macnair design it is 20.2%, and it is not "
     "comparable to 28.8% because the two live on different scales. Reporting the sample "
     "threshold as a detection floor overstates the visibility of the design by roughly the "
     "factor that separates the two scales, which is why we report both and label them."),

    ("Read together, Table 1 says that the staged literature",
     "Read together, Table 1 says that the staged literature is not a set of comparable "
     "measurements. Between the strongest design (28.8%) and the zone resource (5.9%) lies a "
     "fivefold range produced entirely by label placement, and below the strongest design the "
     "available activity-axis resources are one to two orders of magnitude coarser than the "
     "effects they are used to argue about. Together, these results establish the paper's central "
     "measurement claim and turn it into a design instruction: the same disease, the same tissue "
     "and fewer donors give a lower floor when the label is attached inside the block."),

    ("A transcriptional null can be a property of the assay",
     "A transcriptional null can be a property of the assay rather than of the label, so we "
     "tested the same axis in three further modalities: a chromatin assay of the same axis, a "
     "spatial assay in the same tissue, and a positive control in which a large compositional "
     "shift is known to exist. Each fails in a different way, and the differences are "
     "informative."),

    ("In chromatin the axis cannot be tested at all",
     "In chromatin the axis cannot be tested at all. The only public staged snATAC resource, "
     "GSE231584[@elkjaer], contains seven MS samples from four donors, four lesion samples against "
     "three NAWM samples, and its first latent component carries 80.7% of the variance while "
     "tracking sequencing depth, so we discarded that component and worked on components 2–12. "
     "The lesion-versus-NAWM contrast then explains 12.6% of the variance against a permutation "
     "null whose 95th percentile is 47.0% (p = 0.53), so the design can exclude effects larger "
     "than 47% and nothing smaller (Fig. 5A). The reason is visible in the sample sheet, where "
     "cells per sample range from 105 to 5,995, a 57-fold imbalance across seven samples, and no "
     "reweighting repairs an effective sample size of seven."),

    ("The spatial assay is better powered and still short of significance",
     "The spatial assay is better powered and still short of significance. GSE277435[@lerma] "
     "provides twelve Visium sections from seven donors, eight lesions against four controls, and "
     "the lesion-versus-control contrast explains 22.5% of tissue-level variance (p = 0.089; "
     "Fig. 5B). That is the largest effect size measured anywhere in this study, and it is the "
     "one result that points the other way, since at the level of a tissue section lesion status "
     "is visible. Two limits keep it from being a stage result: three of the four controls "
     "include cortex, so lesion and tissue are partly the same variable, and restricting to white "
     "matter alone leaves five lesions against one control, where the estimate falls to 12.9% "
     "with a null 95th percentile of 50.7%. A 22.5% tissue-level difference is compatible with "
     "the 0.5% donor-residual result, being the difference between sections, where composition "
     "differs by tens of percent, rather than between the states within them."),

    ("The positive control closes the loop",
     "The positive control closes the loop. In GSE277430 the cortex of MS donors is sampled as "
     "demyelinated or myelinated, and the oligodendrocyte fraction differs by 27.1 points between "
     "the two (7.9% versus 35.0%), which an exact permutation over all 1,716 partitions of 7 "
     "versus 6 samples places at p = 0.0006 (Fig. 5C). The same test detects a 10.0-point shift in "
     "inhibitory neurons (p = 0.017) while failing to detect a 17.9-point shift in excitatory "
     "neurons (p = 0.062), so the ordering it reports is not merely threshold-driven. The assay, "
     "the aggregation and the statistic are therefore able to see a compositional difference of "
     "the size that a demyelination contrast produces, which is what makes the white-matter null "
     "a statement about the label rather than about the method."),

    ("The framework's own predictions can be checked",
     "The framework's own predictions can be checked against these two datasets, and they hold in "
     "both directions. For the cortical contrast the design's MDE₈₀ is 24.3 points, below the "
     "observed 27.1, and the test is significant, whereas for the OPC fraction between active and "
     "remyelinating lesions the MDE₈₀ is 3.8 points, above the observed 1.8 (between-donor SD 3.1 "
     "points), and the test is not (p = 0.70; Fig. 5D). Either prediction could have failed, by "
     "declaring a large effect the design could not see or by missing a small one it could, and "
     "neither did."),

    ("Read together, the three modalities give three different limits",
     "Together, the three modalities give three different limits, chromatin at 47%, spatial at "
     "50% and transcriptome at 29%, and none of them supports a stage-specific cell state. None "
     "can be dismissed as an insensitive assay either, because the same machinery detects a "
     "27-point compositional difference when one exists."),

    ("Variance decomposition asks whether stage explains a share of expression",
     "Variance decomposition asks whether stage explains a share of expression, which is not the "
     "same question as whether a stage can be recovered from a sample, so we asked the second "
     "question as well, using a harness that is deliberately label-agnostic: features are the "
     "2,000 highest-variance genes of the training fold, the model is multinomial logistic "
     "regression, validation is GroupKFold blocked by donor so that no donor appears on both "
     "sides, and every prediction carries a split-conformal set[@angelopoulos;@romano] at a "
     "stated coverage. Pointed at a label that is present in the data, the harness must recover "
     "it; that is how a reader tells a null axis from a broken pipeline (Fig. 6A)."),

    ("The coarse axes are recovered",
     "The coarse axes are recovered. Diagnosis (MS versus control) reaches top-1 accuracy 0.946 "
     "against a 0.859 majority baseline, brain bank 0.739 against 0.707, and lesion-versus-control "
     "0.750 against 0.674, all at p = 0.016, the smallest value 60 permutations can produce. The "
     "features therefore carry real, donor-independent signal, and the abstention machinery works "
     "with them, the prediction set for diagnosis collapsing to a single class at α = 0.5."),

    ("The six-stage axis gives an accuracy that is easy to misread",
     "The six-stage axis gives an accuracy that is easy to misread. Top-1 is 0.370 against a "
     "0.228 chance level (p = 0.016), which looks like a decodable stage ordering, but the "
     "confusion matrix shows where it comes from: normal white matter is recovered 11 times out "
     "of 13, whereas chronic inactive lesions are recovered 0 times out of 13 and are predicted "
     "as CIL only three times (Fig. 6B). The 0.370 is control-versus-lesion detection rather than "
     "stage ordering, and when the control class is removed so that the harness is asked only to "
     "order lesions (active, chronic active, chronic inactive, remyelinating), accuracy falls to "
     "0.290 against a 0.339 majority baseline (p = 0.25). Inside lesions, in the cohort the model "
     "was trained on, stage is not recoverable."),

    ("Abstention then becomes the result rather than a caveat",
     "Abstention then becomes the result rather than a caveat. At α = 0.1, the coverage at which "
     "the tool is asked to be right 90% of the time, the stage prediction set contains 5.96 of "
     "the six classes for every sample, which is to say the tool answers nothing (Fig. 6C); "
     "relaxing the target to α = 0.5 shrinks the set to 2.24 classes and α = 0.2 gives 5.01, yet "
     "the selective-prediction curve stays on the baseline across the whole confidence range "
     "(Fig. 6A), so filtering by confidence does not convert noise into answers. A classifier "
     "forced to answer would have reported a number here, whereas the conformal set reports the "
     "absence of one."),

    ("Transfer across studies makes the same point",
     "Transfer across studies makes the same point with less room for interpretation (Fig. 6E). We "
     "trained on the Macnair oligodendrocyte pseudobulk[@macnair] and tested on "
     "GSE118257[@jakel] (12 MS and 4 control samples from 3 donors, 12,510 shared genes), mapping "
     "the published labels one to one (WM↔control, NAWM↔NAWM, AL↔A, CAL↔CA, CIL↔CI, RL↔RM). "
     "Six-class accuracy on the target is 0.188 against a 0.312 majority baseline (p = 0.51), the "
     "model answering NAWM for 15 of the 16 target samples and active for the sixteenth, so the "
     "only correct predictions are the three samples that are NAWM. Restricted to the four lesion "
     "stages, accuracy is 0.375, exactly the majority baseline (p = 0.36), with chronic active "
     "lesions recovered 0 of 2 times and remyelinating 0 of 1: the model spreads its answers over "
     "active (5) and chronic inactive (3) and never names the two stages that matter for repair. "
     "Reversing the direction, training on the 8 GSE118257 lesion samples and testing on the 62 "
     "Macnair lesion samples, gives 0.210 against 0.339 and predicts chronic inactive for every "
     "single sample. Calibration fails in the same direction, the conformal threshold saturating "
     "at its maximum while the 90% sets contain 5.63 of six classes and cover 94% of targets, so "
     "the coverage guarantee is met only by returning the label space."),

    ("One control makes this interpretable rather than merely negative",
     "One control makes this interpretable rather than merely negative. If the same features are "
     "asked to name the cohort they came from, accuracy is 0.991 against a 0.852 baseline "
     "(Fig. 6E, orange), coverage 0.99, and no sample is abstained on. Cohort identity is "
     "therefore almost perfectly decodable from oligodendrocyte pseudobulk, which is what a "
     "strong batch structure looks like, whereas the stage label is not, which is what a label "
     "without an ordering looks like. The failure is specific to the label and not to the "
     "pipeline, a distinction that an accuracy alone cannot make and that the leave-one-bank-out "
     "result had already indicated, with stage accuracy of 0.095 against 0.381 in the held-out UK "
     "bank."),

    ("The practical consequence is a reporting standard",
     "The practical consequence is a reporting standard rather than a verdict on MS biology. A "
     "stage classifier trained on one resource and validated within it reports an accuracy that "
     "mixes control-versus-lesion detection with cohort identity, and the mixture stays invisible "
     "unless the confusion matrix and the abstention rate are shown. We therefore report both, "
     "and we ship the harness so that the same two numbers can be produced for any new resource "
     "in one command, these being accuracy against the majority baseline on a held-out cohort and "
     "the fraction of samples on which the conformal set is the whole label space. On the public "
     "data the second number is 1.00 for stage and 0.00 for diagnosis, and that gap, not the "
     "accuracy, is the measurement."),
]

METHODS = [
    ("For each series we fetched the series matrix and parsed its header",
     "For each series we fetched the series matrix and parsed its header rather than its title, "
     "and used two discovery modes together. Key-name matching accepted a fixed list of field "
     "names that announce a stage vocabulary, finding a per-sample stage in seven series under "
     "six distinct key names (`lesion`, `lesion type`, `tissue pathology`, `pathological stage`, "
     "`tissue subtype`, `area`), while value scanning classified every header field whose values "
     "recur across samples and carry a stage-like vocabulary; the second mode recovered two "
     "further series whose stage information sits under a key that announces nothing, `genotype` "
     "in GSE279180 and `location` in GSE281805, for a total of nine staged resources. Thirteen "
     "series annotate disease group only (MS versus control) and 34 carry no usable per-sample "
     "label. Ten series publish no series matrix, and their supplementary files were opened "
     "individually and classified as one tidy matrix (four series), per-sample raw archives "
     "(five), or instrument output plus images (one)."),

    ("Filtering on assay type left 233 single-cell or spatial series",
     "Series were retrieved from GEO with a query for multiple sclerosis restricted to "
     "single-cell and spatial assays, yielding 1,126 series. Filtering on assay type left 233 "
     "single-cell or spatial series, and filtering on tissue left 54 human CNS series, the "
     "complete public material for any claim about lesion-stage-specific cell states in human "
     "tissue."),

    ("The same harness was run with five label definitions",
     "Abstention uses split-conformal prediction sets[@angelopoulos;@romano] with the adaptive "
     "(APS) score, the cumulative probability of classes ordered by decreasing probability, and "
     "the threshold τ is the finite-sample `ceil((n+1)(1−α))/n` quantile of the calibration "
     "scores; a sample whose prediction set contains more than one class is an abstention, so "
     "that at α = 0.10 the target coverage is 90%. Headline results use α = 0.10, with a sweep "
     "over α from 0.05 to 0.5 to show the coverage–set-size trade-off. The same harness was run "
     "with five label definitions (six-stage, within-lesion four-stage, diagnosis, brain bank, "
     "and lesion versus NAWM), so that a null on stage can be compared with a positive control "
     "on labels that are present in the data."),
]

DISCUSSION = [
    ("This study began as an attempt to integrate",
     "This study began as an attempt to integrate public multiple-sclerosis datasets and ended "
     "by measuring the axis along which those datasets are organised. Across 335,694 "
     "white-matter nuclei from 47 donors, lesion stage accounted for 0.5% of transcriptional "
     "variance once donor was removed, less than the 0.9% that shuffled labels produced, "
     "whereas donor accounted for 64.8%; the same null held in seven oligodendrocyte clusters, "
     "in the composition of the tissue and, within its lower resolution, in a second cohort. "
     "Nor is it a consequence of insufficient material: the design that produced it would have "
     "detected an effect of 28.8% of within-donor variance with 80% power, and a single "
     "pre-specified contrast 16.3%."),

    ("The three recommendations converge on a change in what a resource paper is for",
     "The three recommendations converge on a change in what a resource paper is for. The "
     "field's unit of contribution is currently the matrix, meaning accessions, nuclei and "
     "clusters, yet the matrix is not the part that determines what can be asked; the part that "
     "determines it is the design table, namely which sample came from which donor, which "
     "region, which section, which histological label, and how those labels were produced. We "
     "therefore release the design tables and the tool that consumes them, so that a reader can "
     "evaluate a resource before downloading it and a new resource can be checked against the "
     "same floor."),

    ("The transfer harness makes the same point from the other side",
     "The transfer harness makes the same point from the other side. A classifier trained on one "
     "cohort and applied to another recovers diagnosis (0.946) and brain bank (0.739) but "
     "refuses to assign a stage, since at 90% coverage its prediction set is the entire label "
     "space; when forced to choose it returns the majority class, 15 of 16 target samples being "
     "called normal-appearing white matter and all 62 in the reverse direction being called "
     "chronic inactive, which is what a model does when a label carries no recoverable "
     "ordering. The failure is informative rather than embarrassing, because the same features "
     "identify the cohort of origin with 0.991 accuracy: the features are not impoverished, "
     "whereas the label is. Any new staged resource should therefore report these two numbers, "
     "cross-cohort accuracy against the majority baseline and the fraction of samples on which "
     "the conformal set is the whole label space, since together they separate a label that "
     "transfers from a model that is guessing."),

    ("A p-value cannot distinguish",
     "**Report a detection floor, not only a p-value.** A p-value cannot distinguish \"there is "
     "no effect\" from \"this design had no power\", "
     "whereas the literature currently reports the first interpretation by default. The floor is "
     "computable before data collection from two columns of labels, and it converts every "
     "negative result into an upper bound that can be compared across studies. Two reporting "
     "conventions matter, however. The floor is a population-scale quantity and must be named "
     "as such, whereas the smallest significant sample R² is a different number with a non-zero "
     "null expectation (8.9% here) and must not be placed beside it; and a design whose power "
     "never reaches the target at any effect size should be reported as unable to test the "
     "question rather than as a negative finding, as three of the ten designs examined here "
     "should be."),
]

TARGETS = [
    ("paper_results_r4_r6.md", RESULTS),
    ("paper_methods.md", METHODS),
    ("paper_discussion.md", DISCUSSION),
]

NUM = re.compile(r"\d[\d,\.]*%?")


def paragraphs(text):
    """Split on blank lines, keeping the separators out of the paragraph bodies."""
    return re.split(r"(\n\s*\n)", text)


def wrap(para, width=WIDTH):
    if "\n" in para and (para.lstrip().startswith(("#", "|", "    ", "*Numbers:"))):
        return para
    flat = re.sub(r"\s+", " ", para).strip()
    if not flat:
        return para
    words, lines, cur = flat.split(" "), [], ""
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= width:
            cur += " " + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return "\n".join(lines)


def numbers(s):
    return sorted(t.rstrip(".").rstrip(",") for t in NUM.findall(s))


def apply(name, rewrites):
    path = os.path.join(ROOT, name)
    text = open(path, encoding="utf-8").read()
    chunks = paragraphs(text)
    applied, problems = 0, []
    for anchor, new in rewrites:
        hits = [i for i in range(0, len(chunks), 2)
                if anchor.lower() in re.sub(r"\s+", " ", chunks[i]).lower()]
        if len(hits) != 1:
            problems.append("%s: anchor matched %d paragraphs: %r"
                            % (name, len(hits), anchor[:60]))
            continue
        i = hits[0]
        before, after = numbers(chunks[i]), numbers(new)
        lost = [n for n in before if before.count(n) > after.count(n)]
        gained = [n for n in after if after.count(n) > before.count(n)]
        if lost or gained:
            problems.append("%s: %r -> lost %s gained %s" % (name, anchor[:48], lost, gained))
            continue
        chunks[i] = wrap(new)
        applied += 1
    if problems:
        print("ABORT %s" % name)
        for p in problems:
            print("  " + p)
        return False
    out = "".join(chunks)
    out = re.sub(r"\n{3,}", "\n\n", out)
    open(path, "w", encoding="utf-8", newline="\n").write(out)
    print("%-24s %d/%d rewrites applied" % (name, applied, len(rewrites)))
    return True


if __name__ == "__main__":
    only = [a for a in sys.argv[1:] if a.endswith(".md")]
    ok = True
    for name, rw in TARGETS:
        if only and name not in only:
            continue
        ok = apply(name, rw) and ok
    sys.exit(0 if ok else 1)
