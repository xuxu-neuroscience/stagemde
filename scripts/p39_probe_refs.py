# -*- coding: utf-8 -*-
"""Probe PubMed for candidate references; print top hits for manual selection."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from eutils import esearch, esummary  # noqa: E402

QUERIES = [
    ("frischer", "Frischer[Author] AND multiple sclerosis AND plaque[Title]"),
    ("kuhlmann", "Kuhlmann[Author] AND updated histological classification multiple sclerosis"),
    ("absinta", "Absinta[Author] AND chronic active multiple sclerosis lesions disability"),
    ("macnair", "Macnair[Author] AND multiple sclerosis"),
    ("jakel", "Jakel[Author] AND oligodendrocyte heterogeneity multiple sclerosis"),
    ("schirmer", "Schirmer[Author] AND neuronal vulnerability multiple sclerosis"),
    ("merritt", "Merritt[Author] AND digital spatial profiling"),
    ("squair", "Squair[Author] AND false discoveries single-cell"),
    ("romano", "Romano[Author] AND classification with valid and adaptive coverage"),
    ("angelopoulos", "Angelopoulos[Author] AND gentle introduction conformal prediction"),
    ("phipson", "Phipson[Author] AND permutation p-values"),
    ("marques", "Marques[Author] AND oligodendrocyte heterogeneity mouse"),
    ("atac_ms", "single-nucleus ATAC-seq multiple sclerosis"),
    ("visium_ms", "spatial transcriptomics multiple sclerosis lesion"),
    ("lakens", "Lakens[Author] AND sample size justification"),
]

for key, q in QUERIES:
    try:
        r = esearch("pubmed", q, retmax=5)
    except Exception as e:  # noqa: BLE001
        print("\n== %s == SEARCH ERROR %s" % (key, e))
        continue
    ids = r["ids"][:4]
    print("\n== %s == count=%d %s" % (key, r["count"], q))
    if not ids:
        continue
    sm = esummary("pubmed", ids)
    for uid in ids:
        d = sm.get(uid, {})
        au = d.get("authors", [])
        first = au[0]["name"] if au else "?"
        print("  %s | %s | %s | %s | %s" % (uid, d.get("pubdate", ""), d.get("source", ""),
                                            first, d.get("title", "")[:110]))
