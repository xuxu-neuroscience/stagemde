# -*- coding: utf-8 -*-
"""1: how many MS donors does each stage-resolved dataset actually have?

This is the power table. We read it straight out of the GEO header caches: an
explicit donor/subject/case field if present, otherwise the sample-title prefix.
Where neither exists we say so instead of guessing.
"""
import json
import os
import re

import pandas as pd

HDR = os.path.join(os.path.dirname(__file__), "..", "data", "geo_headers")
OUT = os.path.join(os.path.dirname(__file__), "..", "data")
TARGETS = ["GSE118257", "GSE277435", "GSE277430", "GSE149326",
           "GSE231584", "GSE279181", "GSE231586"]
DONOR_KEY = re.compile(r"(donor|subject|patient|case|individual|brain ?id)", re.I)
NOT_DONOR = re.compile(r"(diagnos|disease|treatment|death|bank|tissue|class)", re.I)


def parse(gse):
    p = os.path.join(HDR, gse + ".txt")
    if not os.path.exists(p):
        return None
    txt = open(p, encoding="utf-8", errors="replace").read()
    fields, titles, chars = {}, [], {}
    for ln in txt.splitlines():
        parts = [x.strip().strip('"') for x in ln.split("\t")]
        if ln.startswith("!Sample_title"):
            titles = parts[1:]
        elif ln.startswith("!Sample_characteristics_ch1"):
            vals = parts[1:]
            for v in vals:
                if ":" in v:
                    k, x = v.split(":", 1)
                    chars.setdefault(k.strip().lower(), []).append(x.strip())
    return dict(titles=titles, chars=chars)


def donor_col(gse, d):
    """Return (values, key) or (None, reason)."""
    for k, v in d["chars"].items():
        if DONOR_KEY.search(k) and not NOT_DONOR.search(k) and len(v) >= len(d["titles"]):
            return v[:len(d["titles"])], k
    # fall back to title prefix
    pref = []
    for t in d["titles"]:
        t = t.split(",")[0].strip()
        m = re.match(r"^(MS\d+|CO\d+|C\d+|Patient\s*\d+|SD[\d/]+|V\d+|[A-Za-z]+_\d+)", t)
        pref.append(m.group(1) if m else t)
    if len(set(pref)) < len(pref):
        return pref, "title_prefix"
    return None, "no donor field; titles not redundant"


def main():
    rows = []
    # manual overrides where the title prefix is not a donor id
    OVERRIDE = {
        "GSE279181": dict(n_donor_total=None, n_ms_donor=None, donor_key="not_exposed",
                          note="6 control + 12 MS tiles; no donor/subject field in header"),
        "GSE231586": dict(n_donor_total=1, n_ms_donor=1, donor_key="title_inferred",
                          note="titles CA_2*/RL_1* are lesion blocks; all samples age 61 -> 1 donor"),
        "GSE149326": dict(n_ms_donor=11, donor_key="title_prefix",
                          note="Patient 1..11 + 1; all MS"),
    }
    for g in TARGETS:
        d = parse(g)
        if d is None:
            rows.append(dict(accession=g, note="header not cached"))
            continue
        donor, how = donor_col(g, d)
        stages = ""
        for k in ["lesion type", "lesion", "pathological stage", "tissue pathology", "area"]:
            if k in d["chars"]:
                stages = ";".join(sorted(set(x for x in d["chars"][k] if x)))
                stage_key = k
                break
        else:
            stage_key = "?"
        if donor:
            uniq = sorted(set(donor))
            ms = [u for u in uniq if re.search(r"MS|Patient|^V\d|^\d{4}[-_]\d{3}", u)]
            n_ms = len(ms) if ms else None
        else:
            uniq, n_ms = [], None
        # diagnosis-based count when donor ids are ambiguous
        diag = d["chars"].get("case diagnosis") or d["chars"].get("disease status") or []
        rows.append(dict(accession=g, n_samples=len(d["titles"]), stage_key=stage_key,
                         stages=stages[:160], donor_key=how,
                         n_donor_total=(len(uniq) if uniq else None),
                         n_ms_donor=n_ms,
                         ms_donor_ids="|".join(ms)[:120] if donor else "",
                         diag=";".join(sorted(set(x for x in diag if x)))[:80]))
        print("%-11s n=%-3d donors=%-4s MS=%-4s [%s] stages=%s"
              % (g, len(d["titles"]), len(uniq) if uniq else "?",
                 n_ms if n_ms is not None else "?", how, stages[:70]))
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "p1d_donor_table.tsv"), sep="\t", index=False)
    with open(os.path.join(OUT, "p1d_donor_table.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    print("\n", df.to_string(index=False))


if __name__ == "__main__":
    main()
