# -*- coding: utf-8 -*-
"""P1: per-sample stage metadata census over human CNS MS GEO series.

For every GSE in data/gate3_human_cns.tsv we fetch only the header of the GEO
series matrix (up to !series_matrix_table_begin) and parse
!Sample_characteristics_ch1 / !Sample_title / !Sample_source_name_ch1.

We are asking: does this series expose a PER-SAMPLE lesion-stage label, and how
many distinct stages does it cover? Abstract keyword hits are not enough.
"""
import gzip
import io
import json
import os
import re
import time
import urllib.request

import pandas as pd

HERE = os.path.dirname(__file__)
DATA = os.path.join(HERE, "..", "data")
CACHE = os.path.join(DATA, "geo_headers")
os.makedirs(CACHE, exist_ok=True)

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
STAGE_KEYS = re.compile(r"(lesion|stage|tissue|region|area|patholog|disease.?group|"
                        r"condition|group|classif|subtype|sample.?type|diagnos)", re.I)
STAGE_VALS = re.compile(r"(normal.?appearing|naWM|NAGM|active|inactive|chronic|"
                        r"remyelinat|rim|control|ctrl|healthy|donor|MS|EAE)", re.I)


def series_matrix_url(gse):
    prefix = gse[:-3] + "nnn"
    return (f"https://ftp.ncbi.nlm.nih.gov/geo/series/{prefix}/{gse}/matrix/"
            f"{gse}_series_matrix.txt.gz")


def fetch_header(gse, max_lines=6000, timeout=90):
    cache = os.path.join(CACHE, f"{gse}.txt")
    if os.path.exists(cache) and os.path.getsize(cache) > 200:
        return open(cache, encoding="utf-8", errors="replace").read(), "cache"
    url = series_matrix_url(gse)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
        txt = gzip.decompress(raw).decode("utf-8", errors="replace")
    except Exception as e:  # noqa: BLE001
        return f"__ERROR__ {type(e).__name__}: {e}", "error"
    lines = txt.splitlines()[:max_lines]
    out = []
    for ln in lines:
        out.append(ln)
        if ln.startswith("!series_matrix_table_begin"):
            break
    header = "\n".join(out)
    with open(cache, "w", encoding="utf-8") as f:
        f.write(header)
    return header, "net"


def parse_header(txt):
    """Return dict of characteristic key -> list of per-sample values."""
    chars, titles, source = {}, [], []
    for ln in txt.splitlines():
        if ln.startswith("!Sample_characteristics_ch1"):
            parts = ln.split("\t")[1:]
            for p in parts:
                p = p.strip().strip('"')
                if not p:
                    continue
                if ":" in p:
                    k, v = p.split(":", 1)
                    chars.setdefault(k.strip().lower(), []).append(v.strip())
                else:
                    chars.setdefault("_unkeyed", []).append(p)
        elif ln.startswith("!Sample_title"):
            titles = [x.strip().strip('"') for x in ln.split("\t")[1:]]
        elif ln.startswith("!Sample_source_name_ch1"):
            source = [x.strip().strip('"') for x in ln.split("\t")[1:]]
    return chars, titles, source


def main():
    df = pd.read_csv(os.path.join(DATA, "gate3_human_cns.tsv"), encoding="utf-8-sig")
    rows = []
    for i, r in df.iterrows():
        gse = r["accession"]
        txt, how = fetch_header(gse)
        rec = dict(accession=gse, year=r.get("year"), modality=r.get("modality"),
                   tissue=r.get("tissue"), n_samples=r.get("n_samples"),
                   pubmed=r.get("pubmed"), title=str(r.get("title"))[:120], fetch=how)
        if txt.startswith("__ERROR__"):
            rec["error"] = txt[:160]
            rows.append(rec)
            print(f"{gse:12s} ERROR {txt[:70]}")
            continue
        chars, titles, source = parse_header(txt)
        rec["n_char_keys"] = len(chars)
        rec["char_keys"] = ";".join(sorted(chars.keys()))[:300]
        # candidate stage keys
        cand = {k: v for k, v in chars.items()
                if STAGE_KEYS.search(k) and len(set(v)) > 1}
        best_k, best_v = None, []
        for k, v in cand.items():
            vals = [x for x in v if x and x.lower() not in ("na", "n/a", "unknown", "")]
            nuniq = len(set(x.lower() for x in vals))
            if nuniq >= 2 and (best_k is None or nuniq > len(set(x.lower() for x in best_v))):
                best_k, best_v = k, vals
        if best_k:
            uniq = sorted(set(x.lower() for x in best_v))
            rec["stage_key"] = best_k
            rec["n_stage_values"] = len(uniq)
            rec["stage_values"] = "|".join(uniq)[:240]
            rec["per_sample_stage"] = "yes"
        else:
            rec["stage_key"] = ""
            rec["n_stage_values"] = 0
            rec["stage_values"] = ""
            rec["per_sample_stage"] = "no"
        rec["n_titles"] = len(titles)
        rec["title_example"] = (titles[0][:80] if titles else "")
        rows.append(rec)
        print(f"{gse:12s} {rec['per_sample_stage']:3s} k={rec.get('n_stage_values',0):2d} "
              f"{rec.get('stage_key','')[:22]:22s} {rec.get('stage_values','')[:80]}")
        time.sleep(0.3)

    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(DATA, "p1_per_sample_stage_census.tsv"), sep="\t", index=False)
    ok = (out.get("per_sample_stage") == "yes").sum()
    print(f"\n{ok}/{len(out)} series expose a per-sample stage-like label")
    with open(os.path.join(DATA, "p1_summary.json"), "w", encoding="utf-8") as f:
        json.dump(dict(total=int(len(out)), with_stage=int(ok),
                       by_modality=out.groupby("modality")["per_sample_stage"]
                       .apply(lambda s: int((s == "yes").sum())).to_dict()), f,
                  ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
