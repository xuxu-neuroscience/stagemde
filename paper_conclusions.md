# Conclusions — draft

Working draft, English. Target ~250 words; GB requires a Conclusions section after Discussion.

---

## Conclusions

The lesion-stage axis is used as a measurement instrument, but it has never been calibrated.
Across every public resource that annotates lesions per sample, the best-powered activity-axis
design needs a 28.8% true stage effect to reach 80% power, and the stage effect actually
observed in that resource is 0.5%. The null is not an artefact of averaging, of composition or
of the assay: it survives at the substate level, at the donor level, and against a positive
control that detects a 27-point compositional shift. It is also not a verdict on biology. It
is a statement about a label that, as currently produced and shared, does not carry a
recoverable ordering.

The way out is design, not more data. A lesion-zone resource in the same tissue, with 21 fewer
MS donors and a different platform, reaches a floor of 5.9% because its labels vary within a
donor rather than between donors. That fivefold difference is the paper's central result and
its practical instruction: attach the label inside the block, pair lesion with adjacent NAWM
from the same section, and give every donor at least two samples. None of these requires new
technology; all of them require the design table to be treated as part of the result.

We release `stagemde`, the design tables, the label crosswalk and the portal so that the next
study can compute its own floor before collecting a single sample, and so that a published
stage claim can be checked against the design that produced it. The ruler is now calibrated;
the next step is to use it.

*Numbers: `table1_staged_resources.tsv`, `p8_mde_table.tsv`, `p2_variance_summary.tsv`,
`p26_mde_predictions.tsv`.*
