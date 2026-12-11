# -*- coding: utf-8 -*-
"""11: build the three missing design tables (GSE149326 / GSE279181 / GSE231586).

Table 1 is supposed to cover every staged resource, but three of the seven GEO
datasets had no (stage, donor) table yet -- so they could not be scored. This reads
the cached GEO headers (no download) and prints the exact per-sample assignment
before writing anything, because the donor field is where this dataset family lies.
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
        parts = [x.strip().strip('"') for x in ln.split("\t")]
        if ln.startswith("!Sample_title"):
            titles = parts[1:]
        elif ln.startswith("!Sample_characteristics_ch1"):
            for i, v in enumerate(parts[1:]):
                if ":" in v:
                    k, x = v.split(":", 1)
                    chars.setdefault(k.strip().lower(), {})[i] = x.strip()
    n = len(titles)
    df = pd.DataFrame({"title": titles})
    for k, d in chars.items():
        df[k] = [d.get(i, "") for i in range(n)]
    return df


def show(gse, stage_key):
    d = parse(gse)
    print("\n=== %s  n=%d ===" % (gse, len(d)))
    print("columns:", [c for c in d.columns if c != "title"])
    print("stage values:", d[stage_key].value_counts().to_dict())
    print(d[["title", stage_key] + [c for c in d.columns if c in
                                    ("patient", "case id", "case", "donor", "age")]].to_string(index=False))
    return d


def main():
    # ---- GSE149326: 43 LCM blocks, 4 areas, "Patient N" in the title ----------
    d = show("GSE149326", "area")
    d["donor"] = d["title"].str.extract(r"(P(?:at|et)ient\s*\d+)", expand=False)
    d["donor"] = d["donor"].str.replace("Petient", "Patient", regex=False)
    print("donor parsed:", d["donor"].value_counts(dropna=False).to_dict())
    assert d["donor"].notna().all(), d[d["donor"].isna()]["title"].tolist()
    d[["area", "donor"]].rename(columns={"area": "stage"}).to_csv(
        os.path.join(OUT, "gse149326_area_4stage.tsv"), sep="\t", index=False,
        encoding="utf-8-sig")

    # ---- GSE279181: no donor field. One section per donor is the honest default,
    # and the design walker then treats it as a between-subject comparison.
    d = show("GSE279181", "lesion type")
    d["donor"] = d["title"]
    d[["lesion type", "donor"]].rename(columns={"lesion type": "stage"}).to_csv(
        os.path.join(OUT, "gse279181_lesiontype_3stage.tsv"), sep="\t", index=False,
        encoding="utf-8-sig")

    # ---- GSE231586: 8 blocks, one inferred donor (shared age + harvest batch) --
    d = show("GSE231586", "lesion type")
    d["donor"] = "D1"
    d[["lesion type", "donor"]].rename(columns={"lesion type": "stage"}).to_csv(
        os.path.join(OUT, "gse231586_lesiontype_3stage.tsv"), sep="\t", index=False,
        encoding="utf-8-sig")
    print("\nwrote 3 design tables to", OUT)


if __name__ == "__main__":
    main()
