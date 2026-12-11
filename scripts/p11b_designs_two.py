# -*- coding: utf-8 -*-
"""11b: the two staged datasets the keyword census missed.

GSE279180 -- activity axis hidden under the key "genotype" (16 snRNA samples).
GSE281805 -- zone axis (BRL rim / mixed rim / active centre / NAWM) in the sample
             titles, 232 GeoMx AOIs, donor id as the title prefix.

Both are added because a resource paper whose thesis is "the metadata is the barrier"
cannot afford to have missed them itself.
"""
import os
import re

import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")
HDR = os.path.join(BASE, "data", "geo_headers")
OUT = os.path.join(BASE, "data", "designs")


def parse(gse):
    txt = open(os.path.join(HDR, gse + ".txt"), encoding="utf-8", errors="replace").read()
    titles, chars = [], {}
    for ln in txt.splitlines():
        p = [x.strip().strip('"') for x in ln.split("\t")]
        if ln.startswith("!Sample_title"):
            titles = p[1:]
        elif ln.startswith("!Sample_characteristics_ch1"):
            for i, v in enumerate(p[1:]):
                if ":" in v:
                    k, x = v.split(":", 1)
                    chars.setdefault(k.strip().lower(), {})[i] = x.strip()
    df = pd.DataFrame({"title": titles})
    for k, d in chars.items():
        df[k] = [d.get(i, "") for i in range(len(titles))]
    return df


def write(name, stage, donor):
    pd.DataFrame({"stage": stage, "donor": donor}).to_csv(
        os.path.join(OUT, name + ".tsv"), sep="\t", index=False, encoding="utf-8-sig")
    print("%-34s n=%-3d donors=%-3d stages=%s"
          % (name, len(stage), len(set(donor)),
             dict(pd.Series(stage).value_counts())))


def main():
    # ---- GSE279180: activity axis under "genotype"; no donor field ----
    d = parse("GSE279180")
    print(d[["title", "genotype", "age"]].to_string(index=False))
    # No donor/subject field and repeated ages -> one section per donor is the only
    # defensible default, and the walker then treats it as between-subject (optimistic).
    write("gse279180_activity_3stage", d["genotype"].tolist(), d["title"].tolist())

    # ---- GSE281805: zone axis; donor id is the title prefix before "_" ----
    d = parse("GSE281805")
    d["donor"] = d["title"].str.split("_").str[0]
    d["zone"] = d["location"]
    print("\nGSE281805 zones:", d["zone"].value_counts().to_dict())
    print("donors:", d["donor"].nunique(), "AOIs/donor:",
          d["donor"].value_counts().describe()[["min", "50%", "max"]].to_dict())
    print(pd.crosstab(d["donor"], d["zone"]).head(8).to_string())
    write("gse281805_zone_4stage", d["zone"].tolist(), d["donor"].tolist())


if __name__ == "__main__":
    main()
