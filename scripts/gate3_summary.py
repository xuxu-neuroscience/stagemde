# -*- coding: utf-8 -*-
"""Summarize gate3 TSV: human CNS MS datasets only."""
import csv
import os

D = os.path.join(os.path.dirname(__file__), "..", "data")
src = os.path.join(D, "gate3_geo_ms_singlecell.tsv")
rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))

human_cns = [r for r in rows
             if "Homo sapiens" in r["taxon"] and "CNS" in r["tissue"]]
human_cns.sort(key=lambda r: (r["year"], r["accession"]), reverse=True)

out = os.path.join(D, "gate3_human_cns.tsv")
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(human_cns)

print(f"human CNS MS datasets: {len(human_cns)}")
print(f"  with staging term: {sum(1 for r in human_cns if r['staging_term'])}")
print(f"  snRNA: {sum(1 for r in human_cns if 'snRNA' in r['modality'])}")
print(f"  snATAC: {sum(1 for r in human_cns if 'snATAC' in r['modality'])}")
print(f"  spatial: {sum(1 for r in human_cns if 'spatial' in r['modality'])}")
print()
for r in human_cns:
    print(f"{r['accession']}\t{r['year']}\tn={r['n_samples']}\t"
          f"{r['modality']}\tstaging={r['staging_term'] or '-'}\t{r['title'][:110]}")
