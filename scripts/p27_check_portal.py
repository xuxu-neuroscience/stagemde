# -*- coding: utf-8 -*-
"""Validate the generated portal: structure, placeholder leakage, and crosswalk fidelity.

The crosswalk check is the substantive one: every term the page prints for a design must
exist in that design's stage column.  A portal that invents a label would be worse than no
portal.
"""
import glob
import os
import re
import sys
from html.parser import HTMLParser

import pandas as pd

import fmt

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..")
D = os.path.join(BASE, "data")
P = os.path.join(BASE, "portal", "index.html")
html_txt = open(P, encoding="utf-8").read()

ok = True


def check(name, cond, detail=""):
    global ok
    print("%-46s %s %s" % (name, "OK  " if cond else "FAIL", detail))
    ok = ok and bool(cond)


# ---- 1. placeholders gone
left = re.findall(r"__[A-Z]+__", html_txt)
check("no unreplaced placeholders", not left, ",".join(sorted(set(left)))[:80])

# ---- 2. structure
class P2(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.errors = []
        self.tables = 0
        self.rows = 0
        self.cells = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("meta", "input", "br", "img", "link", "hr"):
            return
        self.stack.append(tag)
        if tag == "table":
            self.tables += 1
        if tag == "tr":
            self.rows += 1
        if tag in ("td", "th"):
            self.cells += 1

    def handle_endtag(self, tag):
        if not self.stack:
            self.errors.append("extra </%s>" % tag)
            return
        if self.stack[-1] == tag:
            self.stack.pop()
        else:
            self.errors.append("expected </%s>, got </%s>" % (self.stack[-1], tag))
            if tag in self.stack:
                while self.stack and self.stack.pop() != tag:
                    pass


p = P2()
p.feed(html_txt)
check("html parses", not p.errors, "; ".join(p.errors[:3]))
check("all tags closed", not p.stack, ",".join(p.stack[-3:]))
check("five tables present", p.tables == 5, "tables=%d" % p.tables)
check("row count", p.rows == 1 + 10 + 1 + 8 + 1 + 4 + 1 + 2 + 1 + 12,
      "rows=%d (expected 41 incl. headers)" % p.rows)

# ---- 3. crosswalk fidelity against the design tables
stage_of = {}
for f in sorted(glob.glob(os.path.join(D, "designs", "*.tsv"))):
    d = pd.read_csv(f, sep="\t")
    if "stage" in d.columns:
        stage_of[os.path.basename(f)[:-4]] = set(d["stage"].astype(str))
n_designs = len(stage_of)
# GSE118257's bundled design is the two-level contrast; its five-level source vocabulary lives
# in the pseudobulk design built from the annotation table
src118 = pd.read_csv(os.path.join(D, "pb_gse118257_design.tsv"), sep="\t")
stage_of["gse118257_ol_binary"] = set(src118["Lesion"].astype(str))
# GSE231584's bundled design is likewise the two-level contrast; the four-level sample
# vocabulary that the crosswalk prints lives in the per-sample ATAC table
atac = pd.read_csv(os.path.join(D, "p3_atac_samples.tsv"), sep="\t")
stage_of["gse231584_atac_source"] = set(atac["stage"].astype(str))
# GSE277435's bundled design is the binary contrast too; the five pathology terms are
# materialised from the GEO header by p28_visium_vocab.py
vis = pd.read_csv(os.path.join(D, "p5_gse277435_samples.tsv"), sep="\t")
stage_of["gse277435_visium"] = set(vis["stage"].astype(str))
# and a sanity anchor: the lesion:control split this vocabulary implies must be 8:4, the
# number the paper reports, not the 11:1 an exact-match parse of "nawm" would give
check("visium vocabulary gives the 8:4 split", int(vis["lesion"].sum()) == 8
      and vis["is_wm"].sum() == 6,
      "lesion=%d control=%d pureWM=%d donors=%d"
      % (vis["lesion"].sum(), (1 - vis["lesion"]).sum(), vis["is_wm"].sum(), vis["donor"].nunique()))

# the same mapping the generator uses; kept here so a silent edit to either side is caught
CROSS = {
    "macnair_wm": ["WM", "NAWM", "AL", "CAL", "CIL", "RL"],
    "gse118257_ol_binary": ["Ctrl", "NAWM", "A", "CA", "CI", "RM"],
    "gse231584_atac_source": ["WM", "NAWM", "CA", "RL"],
    "gse279180_activity_3stage": ["Control", "Chronic Active", "Chronic Inactive"],
    "gse279181_lesiontype_3stage": ["Control", "Chronic Active", "Chronic Inactive"],
    "gse277435_visium": ["NAWM", "active", "CAL", "CI", "remyelinated"],    "gse281805_zone_4stage": ["NAWM", "active center", "mixed rim", "BRL rim"],
    "gse149326_area_4stage": ["NAWM", "WML", "GML"],
}
bad = []
for design, terms in CROSS.items():
    have = stage_of.get(design)
    if have is None:
        bad.append("%s: design missing" % design)
        continue
    for t in terms:
        if t not in have:
            bad.append("%s: %r not in %s" % (design, t, sorted(have)))
check("every crosswalk term exists in its design", not bad, " | ".join(bad[:3]))

# ---- 4. numbers on the page come from the tables
t1 = pd.read_csv(os.path.join(D, "table1_staged_resources.tsv"), sep="\t")
for name, val in [("GSE281805", "5.9"), ("Macnair 2025 (WM)", "28.8")]:
    row = t1[t1["resource"] == name].iloc[0]
    printed = fmt.pct1(row["mde80"])
    check("ledger %s MDE80" % name, printed == val and ("%s" % val) in html_txt, printed)

check("no stale tie rounding", ">28.7<" not in html_txt and ">16.2<" not in html_txt,
      "28.75 must print 28.8 and 16.25 must print 16.3")
check("observed 0.5% present", "0.5%" in html_txt)
check("cross-study accuracy present", "0.188" in html_txt or "0.19" in html_txt)
check("cohort identity present", "0.991" in html_txt)
check("no external requests", not re.search(r"https?://(?!www\.w3\.org)", html_txt),
      "external URLs would break offline use")

check("bundle ships 12+1 design tables", n_designs >= 12, "%d designs + 3 source vocabularies" % n_designs)
print("\n%s" % ("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED"))
sys.exit(0 if ok else 1)

