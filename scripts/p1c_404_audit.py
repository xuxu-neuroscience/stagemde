# -*- coding: utf-8 -*-
"""P1c: why do 10 series have no series matrix? Is processed data available at all?

For each failing GSE we list the GEO supplementary directory and ask GEO for the
series metadata, so we can separate three very different situations:
  A  processed matrix exists, just not as a series matrix  -> reusable
  B  only raw (SRA/FASTQ), no processed matrix             -> must re-align
  C  nothing but the record                                -> not reusable
"""
import json
import os
import re
import urllib.request

import pandas as pd

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
FAILS = ["GSE344578", "GSE264094", "GSE247134", "GSE231585", "GSE208747",
         "GSE179427", "GSE180759", "GSE133028", "GSE130105", "GSE129762"]


def get(url, timeout=60):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="replace")


def suppl_dir(gse):
    prefix = gse[:-3] + "nnn"
    url = f"https://ftp.ncbi.nlm.nih.gov/geo/series/{prefix}/{gse}/suppl/"
    try:
        html = get(url)
    except Exception as e:  # noqa: BLE001
        return [], url, f"{type(e).__name__}"
    files = re.findall(r'href="([^"]+\.(?:gz|txt|tar|csv|tsv|mtx|h5|h5ad|zip|bw|loom))"', html, re.I)
    sizes = re.findall(r'(\d+[KMG]?)\s*$', html, re.M)
    return sorted(set(files)), url, "ok"


def series_meta(gse):
    url = ("https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=%s&targ=self&form=text&view=brief" % gse)
    try:
        txt = get(url)
    except Exception as e:  # noqa: BLE001
        return {}, f"{type(e).__name__}"
    out = {}
    for ln in txt.splitlines():
        if ln.startswith("!Series_supplementary_file"):
            out.setdefault("suppl", []).append(ln.split("=", 1)[1].strip())
        if ln.startswith("!Series_relation"):
            out.setdefault("relation", []).append(ln.split("=", 1)[1].strip())
        if ln.startswith("!Series_type"):
            out["type"] = ln.split("=", 1)[1].strip()
    return out, "ok"


def main():
    rows = []
    for gse in FAILS:
        files, url, st = suppl_dir(gse)
        meta, mst = series_meta(gse)
        rel = meta.get("relation", [])
        sra = [r for r in rel if "SRA" in r or "sra" in r]
        sup = meta.get("suppl", [])
        if files:
            verdict = "A_processed_available"
        elif sra:
            verdict = "B_raw_only"
        else:
            verdict = "C_record_only"
        rows.append(dict(accession=gse, n_files=len(files), files="|".join(files)[:220],
                         n_series_suppl=len(sup), series_suppl="|".join(sup)[:160],
                         n_sra=len(sra), verdict=verdict, http=st, mst=mst))
        print(f"{gse:11s} {verdict:22s} files={len(files):2d} suppl={len(sup):2d} sra={len(sra)} "
              f"{'|'.join(files)[:110]}")
    d = pd.DataFrame(rows)
    d.to_csv(os.path.join(DATA, "p1c_404_audit.tsv"), sep="\t", index=False)
    print("\n=== verdict counts ===")
    print(d["verdict"].value_counts().to_string())
    with open(os.path.join(DATA, "p1c_summary.json"), "w", encoding="utf-8") as f:
        json.dump(d["verdict"].value_counts().to_dict(), f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
