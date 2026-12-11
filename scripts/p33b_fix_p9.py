# -*- coding: utf-8 -*-
"""Define p2v once in the assertion script instead of reading the table inline twice."""
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "p9_skeleton_claims_check.py")
t = open(P, encoding="utf-8").read()

old = 'p2b2 = pd.read_csv(os.path.join(D, "p2b_ol_substates.tsv"), sep="\\t")'
new = ('p2b2 = pd.read_csv(os.path.join(D, "p2b_ol_substates.tsv"), sep="\\t")\n'
       'p2v = pd.read_csv(os.path.join(D, "p2_variance_summary.tsv"), sep="\\t")\n'
       'p2v_ol_cells = int(p2v.loc[p2v["label"] == "OL", "cells"].iloc[0])')

if old not in t:
    raise SystemExit("anchor missing")
t = t.replace(old, new, 1)
t = t.replace('int(p2v.loc[p2v.label == "OL", "cells"].iloc[0])', "p2v_ol_cells")
t = t.replace('int(p2v.loc[p2v["label"] == "OL", "cells"].iloc[0])', "p2v_ol_cells")
t = t.replace("aoi[[\"active\", \"brl\", \"mixed\"]].sum(1)", "aoi[[\"active\", \"brl\", \"mixed\"]].sum(axis=1)")
open(P, "w", encoding="utf-8", newline="\n").write(t)
print("patched")
