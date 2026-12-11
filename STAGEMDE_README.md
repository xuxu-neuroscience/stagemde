# stagemde

**The smallest stage effect a design would have detected — and whether the label survives
a new cohort.**

A p-value cannot distinguish *"there is no effect"* from *"this design had no power"*. Given
nothing but the **stage** and **donor** labels of a design — no expression matrix, no
metadata beyond two columns — `stagemde` reports the smallest stage effect that the design
would have called significant with 80% power.

That number is a *minimum detectable effect* (MDE). It converts every "we found nothing"
into an upper bound that can be compared across studies whose designs differ.

The second half is `stagemde transfer`: given pseudobulk expression and a label, does a
donor-blocked classifier recover the label in donors it has never seen — and does it say so
when it cannot?  See [Transfer](#transfer-does-the-label-survive-a-new-cohort).

```
$ stagemde mde --input designs/macnair_wm.tsv --sentence

df used (W space): 4 / 41   omnibus
power curve (unique stage R2 on the donor-residual scale -> power):
  ...
MDE50 (population scale) : 18.2%
MDE80            : 28.8%
macnair_wm would have detected a stage effect of 28.8% of the residual variance with
80% power (population scale; alpha=0.05; n=92, 47 donors, 6 stage levels, 41 residual
df), so its null result excludes stage effects larger than 28.8%.
```

## Install

```bash
pip install .              # provides the `stagemde` console script
pip install -e .[test]     # development install, with pytest
python -m stagemde ...     # equivalent, without installing the script
```

Commands in the paper are written `python stagemde.py ...`. That path is kept as a thin
forwarder, so both spellings work inside a checkout.

## One thing to get right: two scales, two numbers

`mde50`/`mde80` are **population** effect sizes: the share of residual variance the
stage design would explain if the true model were known. That is what an adjusted R²
estimates, so an MDE can be compared directly with a reported (adjusted) unique stage R².

`r2_threshold_sample` is a different quantity: the smallest **sample** R² that reaches
p<α, `df1·F_crit/(df1·F_crit+df2)`. Under the null a sample R² averages `df1/m`, not 0,
so this number is always larger than the population boundary. For Macnair the pair is
**20.2% sample vs 18.2% population** (and 28.8% at 80% power). Quoting the sample
threshold next to an MDE, as if they were the same floor, is the easiest way to be
caught in review.

## Why labels are enough

The power of a donor-blocked ("nested") design depends on the *arrangement* of stage
labels across donors, not on the expression values. Two designs with the same n can differ
by an order of magnitude in MDE: 11 samples spread over 3 donors and 8 vs 3 group sizes
cannot resolve anything, while 92 samples over 47 donors with 6 balanced stages resolves
tens of percent.

## Two modes, chosen automatically

| mode | when | statistic | meaning of the effect size |
|---|---|---|---|
| `nested` | a donor contributes >1 sample | unique stage R² on the donor-residual scale | the number a variance decomposition reports as *unique stage R² after donor* |
| `between` | one sample per donor | total R² | donor variance is in the error term; stage and donor are perfectly confounded |

`between` is a fallback, not a design. It means the study compared patients rather than
lesions, and every donor difference — age, PMI, brain bank, treatment — is inside the
contrast.

## Usage

```bash
stagemde design --input d.tsv            # describe + flag unidentifiable designs
stagemde mde    --input d.tsv --sentence --analytic --null-check --json out.json
stagemde mde    --input d.tsv --focused  # 1 df: a pre-specified contrast
stagemde twogroup --n1 7 --n2 6 --sd 0.16  # composition / fractions
stagemde batch  --dir designs/ --out table.tsv
stagemde transfer --matrix pb.tsv.gz --design d.tsv --label stage
stagemde selftest                        # recompute the 12 bundled designs
```

A design table is one row per sample:

```
stage	donor
NAWM	MS121
lesion	MS121
lesion	MS122
```

Options worth knowing: `--reps` (Monte-Carlo replicates, default 100; use 200+ for a
manuscript number), `--B` (permutations, default 200), `--null within` (permute stage labels
inside donors; the exact conditional test — the default `free` is more conservative),
`--focused` (test one pre-specified direction instead of the omnibus F).

## What it reports, and why that ordering matters

- **MDE50 / MDE80** — population effect size reaching 50% / 80% power. MDE80 is the
  number to report as the design's detection floor.
- **r2_threshold_sample** — the smallest *sample* R² that could be significant at all
  (`df1·F_crit / (df1·F_crit + df2)`). Use it to answer "what would the paper's R² have
  had to look like?"; do not put it on the same axis as an MDE.
- **mode / warnings** — perfect confounding, a dominant arm, too few donors, collinearity.

The pair is worth reading before anything else. For the best public MS dataset (92 samples,
47 donors, 6 stages) the sample threshold is **20.2%** (4 numerator, 41 residual df) and the
population-scale MDE80 is **28.8%** — *nothing* smaller can be called a stage effect at
α=0.05, and nothing smaller than 28.8% would be caught 4 times out of 5.

## Validation

- **Size**: the empirical null rejection rate at δ=0 is 0.030–0.055 across designs
  (nominal 0.05); the free-permutation test is the conservative end.
- **Agreement with closed form**: the simulated MDE sits below the noncentral-F MDE by
  10–20% for every design here, the direction expected from a slightly conservative
  permutation test.
- **Detection pattern**: applied to composition (two-group) the same framework predicts
  which contrasts come out significant in two independent datasets — see
  `p7c`/`p9` in the parent directory.

## Transfer: does the label survive a new cohort?

`stagemde transfer` answers the second question. It takes pseudobulk expression
(samples x genes, one `sample` column), a design table, and a label:

* **features** — the `--n-hvg` highest-variance genes of the *training* fold, z-scored with
  training statistics only (no leakage);
* **model** — multinomial logistic regression;
* **validation** — GroupKFold **on donors**, so no donor appears in both train and test;
* **abstention** — split-conformal prediction sets (adaptive prediction sets) at `--alpha`:
  within each outer fold the training donors are split into proper-train and calibration
  donors, tau is the finite-sample `(n+1)(1-alpha)/n` quantile of the calibration scores, and
  the prediction set is every class below tau. A set with more than one class is an
  abstention, and `--alpha 0.10` reads as "be right 90% of the time, or refuse".

The harness is deliberately **label-agnostic**. Point `--label` at lesion stage, at brain
bank, or at diagnosis and the same code runs. That is how a reader tells a broken tool from
a null axis.

```bash
stagemde transfer --matrix pb_ol.tsv.gz --design pb_design.tsv --label stage --n-perm 100
stagemde transfer ... --label stage --only AL,CAL,CIL,RL   # the fine axis, lesions only
stagemde transfer ... --label diagnosis                    # positive control
stagemde transfer ... --holdout-col bank                   # cross-bank transfer
```

On MS white matter (92 samples, 47 donors, 191,804 oligodendrocyte nuclei):

| label | classes | top-1 | chance | perm p | set size at 90% | abstain |
|---|---|---|---|---|---|---|
| lesion stage | 6 | 0.370 | 0.228 | 0.016 | 5.96 / 6 | 1.00 |
| lesion stage, lesions only | 4 | 0.290 | 0.339 | 0.25 | 3.92 / 4 | 1.00 |
| diagnosis (MS vs control) | 2 | 0.946 | 0.859 | 0.016 | 1.80 | 0.80 |
| brain bank | 3 | 0.739 | 0.707 | 0.016 | 2.26 | 0.88 |

Read it in that order: the coarse axes transfer, the stage ordering **inside** lesions does
not (`0.290 < 0.339`, p = 0.25), and at 90% coverage the conformal set for a stage label is
the whole label space — the tool refuses to answer, which is the correct answer when the
ordering carries no signal. Lower `--alpha` to 0.5 and the mean set shrinks to 2.24; the
selective-prediction curve (`selective_curve`) stays flat at chance, so confidence carries no
information either.

Cross-bank transfer (leave-one-bank-out) makes it sharper: holding out the UK bank,
6-class accuracy is **0.095 against a 0.381 majority baseline** — below chance, because the
classifier learned bank-specific structure rather than the ordering.

## Self-test

`stagemde selftest` recomputes the published design table from the 12 bundled design files.
Deterministic quantities (n, donors, df, mode, `r2_threshold_sample`) must match exactly; the
simulated MDE80 must match within `--tol` (0.08 by default). Use
`stagemde selftest --reps 200 --B 200 --tol 0.05` before quoting a number.

## Limitations

1. The simulated alternative is a **single latent direction**. When a real effect is spread
   over several stage contrasts the omnibus test is more powerful, so the reported MDE is an
   upper bound. `--focused` gives the 1-df version, which is the lowest achievable.
2. `free` permutation destroys the stage–donor association, so the null is inflated and
   power is underestimated (again conservative).
3. MDE assumes independent samples given donor. Repeated measures within a donor are handled
   by the donor term, but batch/facility effects are not.
4. It answers "how large an effect would this design have detected", not "is the design
   adequate for the effect that exists".

## Minimal API

```python
from stagemde import design_info, mde, two_group_mde
from stagemde.transfer import conformal_cv, summarise, selective_curve

design_info(["lesion", "NAWM", "lesion"], ["D1", "D1", "D2"])
res = mde(stage, donor, reps=200, B=200)
res["mde50"], res["mde80"], res["df1"], res["df2"]
two_group_mde(7, 6, sd=0.16)["mde"]

out = conformal_cv(X, labels, donors, alpha=0.10, n_hvg=2000)
summarise(out)["abstain_rate"]
```

Dependencies: `numpy`, `pandas`, `scikit-learn` (transfer). `scipy` is optional (only for the
closed-form cross-check).
