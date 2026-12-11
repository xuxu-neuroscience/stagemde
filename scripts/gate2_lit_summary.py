# -*- coding: utf-8 -*-
"""Summarize local-library gate2 query JSONs."""
import csv
import json
import os

D = os.path.join(os.path.dirname(__file__), "..", "data", "lit")
out_rows = []
for fn in sorted(os.listdir(D)):
    if not fn.endswith(".json"):
        continue
    j = json.load(open(os.path.join(D, fn), encoding="utf-8-sig"))
    print(f"\n### {fn}  total={j.get('total_docs')}  returned={j.get('returned')}")
    for i, r in enumerate(j.get("results", [])[:15], 1):
        snip = (r.get("snippet") or "").replace("\n", " ")[:160]
        print(f"{i:2d}. {r.get('year','')} {r.get('journal','')[:28]:28s} p{r.get('best_page','')} | {r.get('title','')[:100]}")
        print(f"    {snip}")
        out_rows.append({
            "query": fn[:-5],
            "rank": i,
            "title": r.get("title", ""),
            "year": r.get("year", ""),
            "journal": r.get("journal", ""),
            "best_page": r.get("best_page", ""),
            "doc_id": r.get("doc_id", ""),
            "pdf_path": r.get("pdf_path", ""),
            "snippet": snip,
        })

out = os.path.join(D, "..", "gate2_lit_hits.tsv")
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out_rows[0].keys()))
    w.writeheader()
    w.writerows(out_rows)
print(f"\nsaved {len(out_rows)} -> {out}")
