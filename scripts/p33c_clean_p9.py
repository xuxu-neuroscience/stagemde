# -*- coding: utf-8 -*-
"""Replace the chr()-escaped line with readable code.

The chr() form was a quoting workaround on the command line; it works but nobody should have to
read it.  This rewrites exactly that one line.
"""
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "p9_skeleton_claims_check.py")
lines = open(P, encoding="utf-8").read().splitlines(True)

target = None
for i, ln in enumerate(lines):
    if ln.startswith("p2v_ol_cells = int(p2v[chr("):
        target = i
        break
if target is None:
    raise SystemExit("line not found")

lines[target] = 'p2v_ol_cells = int(p2v.loc[p2v["label"] == "OL", "cells"].iloc[0])\n'
open(P, "w", encoding="utf-8", newline="\n").writelines(lines)
print("fixed line %d" % (target + 1))
