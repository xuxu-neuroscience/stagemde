# -*- coding: utf-8 -*-
"""Classify the P1 census: real lesion-stage labels vs disease-group labels only."""
import json
import os

import pandas as pd

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
LESION = ("active", "inactive", "chronic", "remyelinat", "rim", "normal appearing",
          "nawm", "nagm", "na wm", "na gm", "demyelinat", "lesion", "ms normal")
GROUP_ONLY = ("control", "healthy", "multiple sclerosis", "ms", "non-neurological",
              "other neurological", "donor")


def classify(row):
    if row["per_sample_stage"] != "yes":
        return "none"
    vals = str(row["stage_values"]).lower()
    hits = sum(1 for k in LESION if k in vals)
    if hits >= 1 and int(row["n_stage_values"]) >= 3:
        return "lesion_stage"
    if hits >= 1 and int(row["n_stage_values"]) == 2:
        return "lesion_stage_binary"
    return "group_only"


def main():
    df = pd.read_csv(os.path.join(DATA, "p1_per_sample_stage_census.tsv"), sep="\t")
    df["class"] = df.apply(classify, axis=1)
    print("=== class x fetch ===")
    print(pd.crosstab(df["class"], df["fetch"]).to_string())
    print("\n=== class counts ===")
    print(df["class"].value_counts().to_string())

    ls = df[df["class"].str.startswith("lesion_stage")]
    print(f"\n=== lesion-stage series: {len(ls)} ===")
    for _, r in ls.sort_values("n_stage_values", ascending=False).iterrows():
        print("%-11s n=%-4s k=%-2s %-26s %-18s | %s" % (
            r["accession"], r["n_samples"], r["n_stage_values"],
            str(r["modality"])[:26], str(r["stage_key"])[:18], str(r["stage_values"])[:110]))

    sp = ls[ls["modality"].astype(str).str.contains("spatial")]
    print(f"\n=== spatial + lesion-stage: {len(sp)} ===")
    for _, r in sp.iterrows():
        print("%-11s n=%-4s k=%-2s | %s" % (r["accession"], r["n_samples"],
                                            r["n_stage_values"], str(r["stage_values"])[:110]))

    sn = ls[ls["modality"].astype(str).str.contains("snRNA|snATAC|multiome")]
    print(f"\n=== snRNA/snATAC/multiome + lesion-stage: {len(sn)} ===")
    for _, r in sn.iterrows():
        print("%-11s n=%-4s k=%-2s %-26s | %s" % (r["accession"], r["n_samples"],
                                                  r["n_stage_values"], str(r["modality"])[:26],
                                                  str(r["stage_values"])[:100]))

    df.to_csv(os.path.join(DATA, "p1_census_classified.tsv"), sep="\t", index=False)
    summ = dict(total=int(len(df)),
                lesion_stage=int(len(ls)),
                lesion_stage_binary=int((df["class"] == "lesion_stage_binary").sum()),
                group_only=int((df["class"] == "group_only").sum()),
                none=int((df["class"] == "none").sum()),
                spatial_lesion_stage=int(len(sp)),
                sn_lesion_stage=int(len(sn)))
    with open(os.path.join(DATA, "p1_class_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summ, f, ensure_ascii=False, indent=1)
    print("\n", summ)


if __name__ == "__main__":
    main()
