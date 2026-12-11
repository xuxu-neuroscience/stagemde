# -*- coding: utf-8 -*-
"""7: parse GSE277430 sample design from the cached GEO header.

The header is the only per-sample source: !Sample_<key>\t"v1"\t"v2"... one line per key.
We need (pathological stage, case id) because the MDE depends on the REAL design.
"""
import csv
import io
import json
import os

import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")
HDR = os.path.join(BASE, "data", "geo_headers", "GSE277430.txt")
OUT = os.path.join(BASE, "data")

KEYS = ["Sample_title", "Sample_geo_accession", "Sample_characteristics_ch1"]


def parse_header(path):
    rows = {}
    chars = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if not line.startswith("!Sample_"):
                continue
            line = line.rstrip("\r\n")
            key, _, rest = line.partition("\t")
            key = key[1:]  # drop '!'
            vals = next(csv.reader(io.StringIO(rest), delimiter="\t", quotechar='"'))
            if key == "Sample_characteristics_ch1":
                chars.append(vals)
            else:
                rows[key] = vals
    n = len(rows.get("Sample_title", []))
    # merge characteristics: each row is one key: value per sample
    merged = [dict() for _ in range(n)]
    for vals in chars:
        for i in range(min(n, len(vals))):
            k, _, v = vals[i].partition(": ")
            merged[i][k.strip()] = v.strip()
    return rows, merged


def main():
    rows, chars = parse_header(HDR)
    titles = rows["Sample_title"]
    gsm = rows["Sample_geo_accession"]
    recs = []
    for i, t in enumerate(titles):
        c = chars[i]
        recs.append(dict(sample=t, gsm=gsm[i], tissue=c.get("tissue class", ""),
                         case=c.get("case id", ""),
                         diagnosis=c.get("case diagnosis", ""),
                         stage=c.get("pathological stage", ""),
                         bank=c.get("brain tissue_bank", ""),
                         age=c.get("age", ""), pmi=c.get("pmi", ""),
                         sex=c.get("Sex", "")))
    d = pd.DataFrame(recs)
    print("n samples:", len(d))
    print("\n=== tissue x stage ===")
    print(pd.crosstab(d["tissue"], d["stage"]).to_string())
    print("\n=== stage x diagnosis ===")
    print(pd.crosstab(d["stage"], d["diagnosis"]).to_string())
    print("\n=== stage x bank ===")
    print(pd.crosstab(d["stage"], d["bank"]).to_string())
    print("\n=== rows ===")
    for r in recs:
        print("%-14s %-12s %-24s %-30s case=%-10s %s"
              % (r["sample"], r["gsm"], r["stage"][:24], r["diagnosis"][:30],
                 r["case"], r["bank"]))
    ms = d[d["diagnosis"].str.contains("MS", na=False)]
    print("\nMS samples: %d ; MS donors: %d" % (len(ms), ms["case"].nunique()))
    print("control samples: %d ; control donors: %d"
          % ((~d["diagnosis"].str.contains("MS", na=False)).sum(),
             d[~d["diagnosis"].str.contains("MS", na=False)]["case"].nunique()))
    d.to_csv(os.path.join(OUT, "p7_gse277430_design.tsv"), sep="\t", index=False,
             encoding="utf-8-sig")
    with open(os.path.join(OUT, "p7_gse277430_design.json"), "w", encoding="utf-8") as f:
        json.dump(recs, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
