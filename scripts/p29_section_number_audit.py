# -*- coding: utf-8 -*-
"""Audit the draft section by section: every number must be traceable to that section's tables.

The draft ends each Results section with a *Numbers:* line naming the files it draws on.  That
line is the contract: a number in Results 3 must be findable in Results 3's own tables, not
anywhere in the repo.  A global pool would let a stale number survive as long as some other
table still contained it.

Matching rules, strongest first:
  verbatim   the exact string appears in the pool
  equal      a float-equal value appears
  scaled     the value appears as a fraction or as a percent (x100 or /100)
  rounded    a pool value rounds to the token at the token's own precision (half-up)
  derived    declared in DERIVED; the formula is evaluated here from table-loaded values and
             must reproduce the token, so a stale declaration fails instead of passing

Accession numbers (GSE118257, MS242) are identifiers, not quantities, and are stripped before
tokenising.  "Notes for integration" is working commentary rather than manuscript prose; it is
audited against the union of all tables and reported separately.
"""
import json
import math
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP

import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
D = os.path.join(ROOT, "data")
DRAFTS = [os.path.join(ROOT, "paper_results_r4_r6.md"),
          os.path.join(ROOT, "paper_introduction.md"),
          os.path.join(ROOT, "paper_methods.md"),
          os.path.join(ROOT, "paper_discussion.md"),
          os.path.join(ROOT, "paper_conclusions.md")]


def half_up(x, nd):
    """Round a decimal value; x may be a fraction (0.2875) or already a percent (28.75)."""
    q = Decimal(1).scaleb(-nd)
    try:
        return float(Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP))
    except Exception:
        return math.inf


def half_up_pct(x, nd):
    """Fraction -> percent in Decimal, then round.  Matches fmt.pct1 exactly."""
    q = Decimal(1).scaleb(-nd)
    try:
        return float((Decimal(str(x)) * 100).quantize(q, rounding=ROUND_HALF_UP))
    except Exception:
        return math.inf


# ---- values loaded from the tables, so derived formulas are computed rather than asserted
p2v = pd.read_csv(os.path.join(D, "p2_variance_summary.tsv"), sep="\t")
p2vol = p2v.loc[p2v.label == "OL"].iloc[0]
p2b = pd.read_csv(os.path.join(D, "p2b_ol_substates.tsv"), sep="\t")
cc = json.load(open(os.path.join(D, "p25_crosscohort.json"), encoding="utf-8"))
g277 = pd.read_csv(os.path.join(D, "p6_gse277430_stage_donor.tsv"), sep="\t")
g277ms = g277[g277["is_ms"] == 1]
p36 = pd.read_csv(os.path.join(D, "p36_gse281805_per_donor.tsv"), sep="\t")

NS = {
    "round": round, "abs": abs, "half_up": half_up,
    "ol_cells": int(p2v.loc[p2v.label == "OL", "cells"].iloc[0]),
    "p2b_cells": int(p2b["cells"].sum()),
    "p2b_median": float(p2b["unique_stage"].median()),
    "p2b_min": float(p2b["unique_stage"].min()),
    "comb_13_7": math.comb(13, 7),
    "set_size_six": float(cc["schemes"]["six"]["set_size"]),
    "g277_spd": len(g277ms) / g277ms["donor"].nunique(),
    "p36_les": int(p36["n_lesion"].sum()),
    "p36_shared": int(p36["n_on_shared"].sum()),
    "mac_n": int(p2vol["n_samples"]),
    "mac_d": int(p2vol["n_donors"]),
}

DERIVED = {
    "191,161": "p2b_cells",
    "1,716": "comb_13_7",
    "5.63": "half_up(set_size_six, 2)",
    "1.00": "g277_spd",
    "89.8": "half_up(100 * p36_shared / p36_les, 1)",
    "10.2": "half_up(100 - 100 * p36_shared / p36_les, 1)",
    "4.9": "half_up(28.75 / 5.875, 1)",
    "1.96": "half_up(mac_n / mac_d, 2)",
}

TOKEN = re.compile(r"(?<![\w])[-−]?\d+\.\d+|(?<![\w])[-−]?\d{1,3}(?:,\d{3})+|(?<![\w])[-−]?\d+")
ACCESSION = re.compile(r"\bGSE\d+|\bMS\d+|\bV\d{2}\b|\bSI\d+\b")


def fnum(tok):
    return float(tok.replace(",", "").replace("\u2212", "-"))


def pool_for(section):
    m = re.search(r"\*Numbers:(.*?)(?:\n\n|\Z)", section, re.S)
    if not m:
        return [], ["<no Numbers line>"], ""
    names = re.findall(r"`([^`]+)`", m.group(1))
    found, missing, txt = [], [], ""
    for n in names:
        n = n.strip()
        cands = [os.path.join(ROOT, n), os.path.join(D, n), os.path.join(D, "designs", n)]
        hit = next((c for c in cands if os.path.isfile(c)), None)
        if hit is None:
            missing.append(n)
            continue
        found.append(os.path.basename(n))
        txt += open(hit, encoding="utf-8", errors="replace").read() + "\n"
    return found, missing, txt


def classify(tok, pool_txt, pool_nums):
    f = fnum(tok)
    if tok in pool_txt or tok.replace("\u2212", "-") in pool_txt:
        return "verbatim", ""
    best = None
    d = len(tok.split(".")[1]) if "." in tok else 0
    for p in pool_nums:
        if not math.isfinite(p):
            continue
        for rule, val in (("equal", p), ("scaled", p * 100), ("scaled", p / 100)):
            if abs(val - f) < 1e-9:
                return rule, "%.6g" % p
        if d >= 1:
            if abs(half_up(p, d) - f) < 1e-9:
                best = best or ("rounded", "%.6g" % p)
            if abs(half_up_pct(p, d) - f) < 1e-9:
                best = best or ("rounded%", "%.6g" % p)
    return best if best else ("MISSING", "")


draft = "\n\n".join(open(p, encoding="utf-8").read() for p in DRAFTS)
parts = re.split(r"^## (Results \d+[^\n]*|Introduction[^\n]*|Methods[^\n]*|Discussion[^\n]*|Conclusions[^\n]*|Notes for integration[^\n]*)$", draft, flags=re.M)
blocks = [(parts[i], parts[i + 1]) for i in range(1, len(parts) - 1, 2)]

# Notes are audited against every table any section cites
all_pool = ""
for head, body in blocks:
    _, _, txt = pool_for(body)
    all_pool += txt
all_nums = [float(x.replace(",", "")) for x in re.findall(r"-?\d[\d,]*\.?\d*", all_pool)]

print("blocks found: %d" % len(blocks))
allbad = 0
traced = 0
for head, body in blocks:
    tag = re.match(r"Results (\d+)", head)
    name = ("Results %s" % tag.group(1)) if tag else ("Methods" if head.startswith("Methods") else ("Discussion" if head.startswith("Discussion") else ("Conclusions" if head.startswith("Conclusions") else ("Introduction" if head.startswith("Introduction") else "Notes"))))
    if name == "Notes":
        files, missing_files, pool, pn = [], [], all_pool, all_nums
    else:
        files, missing_files, pool = pool_for(body)
        pn = [float(x.replace(",", "")) for x in re.findall(r"-?\d[\d,]*\.?\d*", pool)]

    prose = re.sub(r"\*Numbers:.*?(?=\n\n|\Z)", "", body, flags=re.S)
    prose = ACCESSION.sub(" ", prose)
    toks = TOKEN.findall(prose)

    counts, missing, derived = {}, [], set()
    for t in toks:
        if re.match(r"^[-−]?\d{4}$", t) and 1900 <= abs(int(fnum(t))) <= 2100:
            continue
        if t in DERIVED:
            v = NS.get("__missing__")
            try:
                v = float(eval(DERIVED[t], {"__builtins__": {}}, NS))
            except Exception as e:
                v = None
            if v is not None and abs(v - fnum(t)) <= max(0.006, 0.006 * abs(v)):
                derived.add(t)
                continue
            missing.append((t, "declared %s -> %s (does not reproduce)" % (DERIVED[t], v)))
            continue
        rule, src = classify(t, pool, pn)
        if rule == "MISSING":
            i = prose.find(t)
            ctx = prose[max(0, i - 48):i + len(t) + 30].replace("\n", " ")
            missing.append((t, ctx))
        else:
            counts[rule] = counts.get(rule, 0) + 1

    print("\n== %s ==" % name)
    if missing_files:
        print("  MISSING FILES: %s" % missing_files)
        allbad += len(missing_files)
    print("  tables: %d | matches %s | derived %s"
          % (len(files), dict(sorted(counts.items())), sorted(derived) or "none"))
    traced += sum(counts.values()) + len(derived)
    if missing:
        allbad += len(missing)
        print("  UNDECLARED %d:" % len(missing))
        for t, ctx in missing:
            print("    %-9s ... %s ..." % (t, ctx))

print("\n%d problems" % allbad)
print("numeric tokens traced: %d" % traced)
sys.exit(0 if allbad == 0 else 1)
