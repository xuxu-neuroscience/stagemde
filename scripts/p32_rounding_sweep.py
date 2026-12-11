# -*- coding: utf-8 -*-
"""p32: apply the one rounding rule to every place the two tie values are printed.

28.75 -> 28.8 and 16.25 -> 16.3 (round half up on the decimal).  The regex refuses to touch a
number that continues with a digit, so 28.75 / 0.2875 / 16.25 are left alone.  Historical round
reports (pilot_round*.md) are deliberately excluded: they record what was computed at the time,
and rewriting them would destroy the audit trail.  pilot_round5.md gets a note instead.
"""
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

FILES = ["paper_results_r4_r6.md", "paper_skeleton.md", "scripts/p27_portal.py",
         "scripts/p27_check_portal.py", "STAGEMDE_README.md"]

SUBS = [(re.compile(r"(?<![\d.])28\.7(?![\d])"), "28.8"),
        (re.compile(r"(?<![\d.])16\.2(?![\d])"), "16.3")]

for rel in FILES:
    p = os.path.join(ROOT, rel)
    t = open(p, encoding="utf-8").read()
    before = t
    n = {}
    for rx, rep in SUBS:
        n[rep] = len(rx.findall(t))
        t = rx.sub(rep, t)
    if t != before:
        open(p, "w", encoding="utf-8", newline="\n").write(t)
    print("%-28s ->28.8 x%d  ->16.3 x%d" % (rel, n["28.8"], n["16.3"]))

# a note in the historical report, not an edit of its numbers
p = os.path.join(ROOT, "pilot_round5.md")
t = open(p, encoding="utf-8").read()
note = ("\n> **Note (added later).** The percentages in this report were printed with `%.1f`, which\n"
        "> rounds the binary value; exact decimal ties (28.75, 16.25, 5.875) therefore went in\n"
        "> different directions. The manuscript now uses one rule -- round half up on the decimal --\n"
        "> so its figures read 28.8, 16.3 and 5.9. The underlying simulation outputs are unchanged.\n")
if "round half up on the decimal" not in t:
    t = t.rstrip("\n") + "\n" + note
    open(p, "w", encoding="utf-8", newline="\n").write(t)
    print("pilot_round5.md: note appended")
