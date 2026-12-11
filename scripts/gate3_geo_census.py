# -*- coding: utf-8 -*-
"""Gate 3: census of public MS single-cell / spatial datasets in GEO.

Queries GEO DataSets for GSE records whose title/description mentions
multiple sclerosis, then filters by single-cell / spatial modality terms
in title+summary. Output: TSV + summary stats.
"""
import csv
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from eutils import esearch, esummary  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(OUT, exist_ok=True)

TERM = ('("multiple sclerosis"[Title] OR "multiple sclerosis"[Description]) '
        'AND gse[Entry Type]')

MODALITY_PATTERNS = {
    "snRNA": r"single[- ]?nucle(?:us|i)|snrna|single nucleus rna|snmrna",
    "scRNA": r"single[- ]?cell(?: rna)?|scrna|10x|smart[- ]?seq|drop[- ]?seq|chromium",
    "snATAC": r"single[- ]?nucle(?:us|i)[- ]?atac|snatac|scatac|atac[- ]?seq|multiome",
    "spatial": r"spatial|visium|merfish|xenium|cosmx|slide[- ]?seq|stereo[- ]?seq",
    "multiome": r"multi[- ]?ome|multi[- ]?omic",
}

STAGING = (r"lesion|nawm|normal[- ]appearing|chronic active|chronic inactive|"
           r"remyelinating|remyelination|rim\b|active lesion|inactive lesion|"
           r"lesion stage|staging|demyelin")

CNS = (r"brain|spinal cord|central nervous system|\bcns\b|white matter|"
       r"autopsy|post[- ]?mortem|parietal|frontal|cortex|cortical|"
       r"hippocamp|cerebell|thalam|substantia nigra|choroid")

BLOOD = r"pbmc|peripheral blood|whole blood|monocyte|lymphocyte|\bt cell\b|\bb cell\b"
CSF = r"cerebrospinal|\bcsf\b"


def has(pat, text):
    return bool(re.search(pat, text, flags=re.I))


def main():
    es = esearch("gds", TERM, retmax=2000, sort="pub_date")
    print(f"GEO query count={es['count']} translation={es['translation']}")
    ids = es["ids"][:2000]
    print(f"fetched ids={len(ids)}")
    summ = esummary("gds", ids)
    print(f"summaries={len(summ)}")

    rows = []
    for uid, rec in summ.items():
        if rec.get("entrytype") != "GSE":
            continue
        title = rec.get("title", "") or ""
        summary = rec.get("summary", "") or ""
        text = f"{title} {summary}"
        low = text.lower()
        if "multiple sclerosis" not in low:
            continue
        mods = [k for k, pat in MODALITY_PATTERNS.items() if has(pat, low)]
        if not mods:
            continue
        tissue = []
        if has(CNS, low):
            tissue.append("CNS")
        if has(BLOOD, low):
            tissue.append("blood")
        if has(CSF, low):
            tissue.append("CSF")
        pdat = rec.get("pdat", "") or ""
        year = pdat[:4] if len(pdat) >= 4 else ""
        rows.append({
            "accession": rec.get("accession", ""),
            "year": year,
            "pdat": pdat,
            "taxon": rec.get("taxon", ""),
            "n_samples": rec.get("n_samples", ""),
            "modality": ";".join(mods),
            "tissue": ";".join(tissue),
            "staging_term": "yes" if has(STAGING, low) else "",
            "title": title,
            "pubmed": ",".join(rec.get("pubmedids", []) or []),
            "summary": summary[:800].replace("\t", " ").replace("\n", " "),
        })

    rows.sort(key=lambda r: (r["year"], r["accession"]), reverse=True)
    out_tsv = os.path.join(OUT, "gate3_geo_ms_singlecell.tsv")
    with open(out_tsv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else
                           ["accession", "year", "pdat", "taxon", "n_samples",
                            "modality", "tissue", "staging_term", "title",
                            "pubmed", "summary"])
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(OUT, "gate3_geo_raw.json"), "w", encoding="utf-8") as f:
        json.dump(summ, f, ensure_ascii=False, indent=1)

    # summary stats
    def count(pred):
        return sum(1 for r in rows if pred(r))

    print(f"\nMS + single-cell/spatial GSE records: {len(rows)}")
    for k in MODALITY_PATTERNS:
        print(f"  modality {k}: {count(lambda r, k=k: k in r['modality'].split(';'))}")
    print(f"  CNS tissue term: {count(lambda r: 'CNS' in r['tissue'])}")
    print(f"  blood term: {count(lambda r: 'blood' in r['tissue'])}")
    print(f"  CSF term: {count(lambda r: 'CSF' in r['tissue'])}")
    print(f"  staging term: {count(lambda r: r['staging_term'] == 'yes')}")
    print(f"  CNS + staging: {count(lambda r: 'CNS' in r['tissue'] and r['staging_term'] == 'yes')}")
    print("\nBy year:")
    years = {}
    for r in rows:
        years[r["year"]] = years.get(r["year"], 0) + 1
    for y in sorted(years):
        print(f"  {y}: {years[y]}")

    print("\nStaging-term records (CNS):")
    for r in rows:
        if r["staging_term"] == "yes" and "CNS" in r["tissue"]:
            print(f"  {r['accession']} {r['year']} n={r['n_samples']} "
                  f"[{r['modality']}] {r['title'][:120]}")


if __name__ == "__main__":
    main()
