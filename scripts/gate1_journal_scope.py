# -*- coding: utf-8 -*-
"""Gate 1: sample recent resource-type papers in candidate journals."""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from eutils import esearch, efetch, parse_pubmed_text  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(OUT, exist_ok=True)

JOURNALS = [
    ("Sci Data", "Scientific Data"),
    ("Gigascience", "GigaScience"),
    ("Cell Rep", "Cell Reports"),
    ("Nat Commun", "Nature Communications"),
    ("Cell Genom", "Cell Genomics"),
    ("Genome Biol", "Genome Biology"),
    ("Genome Med", "Genome Medicine"),
    ("Nucleic Acids Res", "Nucleic Acids Research"),
    ("Brief Bioinform", "Briefings in Bioinformatics"),
    ("Neuron", "Neuron"),
    ("Brain", "Brain"),
    ("Acta Neuropathol", "Acta Neuropathologica"),
    ("Mol Neurodegener", "Molecular Neurodegeneration"),
]

TOPIC = ('(atlas[tiab] OR resource[tiab] OR database[tiab] OR benchmark[tiab] OR '
         '"data descriptor"[tiab]) AND (single-cell[tiab] OR "single cell"[tiab] OR '
         'single-nucleus[tiab] OR "single nucleus"[tiab] OR transcriptomic[tiab] OR '
         'spatial[tiab] OR omics[tiab])')

NEW = re.compile(r"we (generated|collected|performed|sequenced|profiled|isolated|"
                 r"recruited|obtained)|samples were|patients were|mice were|newly generated",
                 re.I)
PUB = re.compile(r"publicly available|public dataset|public data|re-?analy|integrat|"
                 r"meta-?analys|existing dataset|Gene Expression Omnibus|\bGEO\b|"
                 r"ArrayExpress|secondary analys", re.I)
METHOD = re.compile(r"we (present|develop|introduce|describe)|algorithm|pipeline|"
                    r"framework|benchmark|computational tool", re.I)

rows = []
for ta, name in JOURNALS:
    q = f'("{ta}"[ta]) AND (2024:2026[dp]) AND {TOPIC}'
    try:
        es = esearch("pubmed", q, retmax=20, sort="relevance")
    except Exception as e:  # noqa: BLE001
        print(f"{name}: ERROR {e}")
        continue
    print(f"\n### {name}: count={es['count']}")
    ids = es["ids"][:20]
    if not ids:
        continue
    txt = efetch("pubmed", ids, rettype="medline", retmode="text")
    recs = parse_pubmed_text(txt)
    for rec in recs:
        ab = rec.get("AB", "") or ""
        ti = rec.get("TI", "") or ""
        flags = []
        if NEW.search(ab):
            flags.append("new_data")
        if PUB.search(ab):
            flags.append("public_data")
        if METHOD.search(ab):
            flags.append("method")
        rows.append({
            "journal": name,
            "pmid": rec.get("PMID", ""),
            "year": (rec.get("DP", "") or "")[:4],
            "title": ti,
            "flags": ";".join(flags),
            "pubtype": rec.get("PT", ""),
            "abstract": ab[:1200],
        })
        print(f"  {rec.get('PMID','')} {(rec.get('DP','') or '')[:4]} [{','.join(flags)}] {ti[:135]}")

out = os.path.join(OUT, "gate1_journal_samples.tsv")
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["journal", "pmid", "year", "title", "flags", "pubtype", "abstract"])
    w.writeheader()
    w.writerows(rows)
print(f"\nsaved {len(rows)} -> {out}")
