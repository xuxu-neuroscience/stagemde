# Back matter — figure legends and table title

---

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

## Table

**Table 1 Ten staged multiple sclerosis resources on one detection-floor scale.**

Columns: n, MS donors, label axis, MDE50, MDE80, single-contrast MDE80, and whether 80% power
is reachable at any effect size. MDE values are shares of within-donor variance. Designs with
one sample per donor are in between-subject mode; resources that expose no donor field give
optimistic (lower-bound) floors.
