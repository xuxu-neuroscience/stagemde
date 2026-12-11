# -*- coding: utf-8 -*-
"""Gate 2: PubMed occupancy probe for MS / OL resource ideas."""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from eutils import esearch, efetch, parse_pubmed_text  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(OUT, exist_ok=True)

QUERIES = {
    "ms_sc_integrated": ('("multiple sclerosis"[tiab]) AND ("single-nucleus"[tiab] OR '
                         '"single-cell"[tiab] OR "snRNA"[tiab]) AND (atlas[tiab] OR '
                         'integrated[tiab] OR "cross-cohort"[tiab] OR harmonized[tiab] OR '
                         '"meta-analysis"[tiab])'),
    "ms_lesion_stage": ('("multiple sclerosis"[tiab]) AND ("lesion stage"[tiab] OR '
                        '"lesion staging"[tiab] OR "chronic active"[tiab] OR '
                        '"normal-appearing white matter"[tiab]) AND (transcriptom*[tiab] OR '
                        '"single-cell"[tiab] OR "single-nucleus"[tiab])'),
    "ms_spatial_lesion": ('("multiple sclerosis"[tiab]) AND ("spatial transcriptomics"[tiab] OR '
                          '"spatial transcriptomic"[tiab] OR Visium[tiab] OR MERFISH[tiab] OR '
                          'Xenium[tiab]) AND lesion*[tiab]'),
    "ms_cell_atlas": ('("multiple sclerosis"[tiab]) AND ("cell atlas"[tiab] OR '
                      '"reference atlas"[tiab] OR "single-cell atlas"[tiab])'),
    "ol_atlas": ('("oligodendrocyte"[tiab] OR "oligodendrocyte lineage"[tiab]) AND '
                 '("single-nucleus"[tiab] OR "single-cell"[tiab]) AND (atlas[tiab] OR '
                 'integrated[tiab] OR "cross-dataset"[tiab] OR harmonized[tiab])'),
    "ms_unified_framework": ('("multiple sclerosis"[tiab]) AND (unified[tiab] OR '
                             '"common coordinate"[tiab] OR framework[tiab]) AND '
                             '("single-cell"[tiab] OR "single-nucleus"[tiab])'),
    "ms_eae_cross_species": ('("multiple sclerosis"[tiab]) AND ("experimental autoimmune '
                             'encephalomyelitis"[tiab] OR EAE[tiab]) AND ("single-cell"[tiab] OR '
                             '"single-nucleus"[tiab]) AND (integrat*[tiab] OR compar*[tiab] OR '
                             '"cross-species"[tiab])'),
}

rows = []
for name, q in QUERIES.items():
    es = esearch("pubmed", q, retmax=40, sort="relevance")
    print(f"\n### {name}: count={es['count']}")
    ids = es["ids"][:40]
    if not ids:
        continue
    txt = efetch("pubmed", ids, rettype="medline", retmode="text")
    recs = parse_pubmed_text(txt)
    for rec in recs:
        yr = (rec.get("DP", "") or "")[:4]
        rows.append({
            "query": name,
            "pmid": rec.get("PMID", ""),
            "year": yr,
            "journal": rec.get("TA", ""),
            "title": rec.get("TI", ""),
            "abstract": (rec.get("AB", "") or "")[:1500],
        })
    # print top titles for quick read
    for rec in recs[:20]:
        yr = (rec.get("DP", "") or "")[:4]
        print(f"  {rec.get('PMID','')} {yr} {rec.get('TA','')[:30]:30s} {rec.get('TI','')[:130]}")

out = os.path.join(OUT, "gate2_pubmed_hits.tsv")
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["query", "pmid", "year", "journal", "title", "abstract"])
    w.writeheader()
    w.writerows(rows)
print(f"\nsaved {len(rows)} records -> {out}")
