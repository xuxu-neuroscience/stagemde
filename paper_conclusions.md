# Conclusions — draft

Working draft, English. Target ~250 words; GB requires a Conclusions section after Discussion.

---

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

*Numbers: `table1_staged_resources.tsv`, `p8_mde_table.tsv`, `p2_variance_summary.tsv`,
`p26_mde_predictions.tsv`.*
