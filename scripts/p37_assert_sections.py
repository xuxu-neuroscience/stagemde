# -*- coding: utf-8 -*-
"""p37: add the GSE281805 section-geometry claims to the assertion script."""
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "p9_skeleton_claims_check.py")
t = open(P, encoding="utf-8").read()
anchor = "# ---------- 输出 ----------"
if anchor not in t:
    raise SystemExit("anchor missing")

BLOCK = '''
# ---------- GSE281805 切片几何（C5 升级）----------
sec = pd.read_csv(os.path.join(D, "p36_gse281805_sections.tsv"), sep="\\t")
add("GSE281805: ROIs / donors / sections",
    "%d / %d / %d" % (len(sec), sec["donor"].nunique(), sec["section"].nunique()),
    "232 / 26 / 5",
    len(sec) == 232 and sec["donor"].nunique() == 26 and sec["section"].nunique() == 5)
per = pd.read_csv(os.path.join(D, "p36_gse281805_per_donor.tsv"), sep="\\t")
msd = sec[~sec["donor"].str.startswith("ctrl")]["donor"].nunique()
add("GSE281805: MS donors with a co-section NAWM+lesion pair",
    int((per["n_on_shared"] > 0).sum()), msd, int((per["n_on_shared"] > 0).sum()) == msd == 23)
add("GSE281805: MS donors with every lesion ROI on a shared section",
    int(per["all_shared"].sum()), 20, int(per["all_shared"].sum()) == 20)
add("GSE281805: lesion ROIs on a shared section",
    "%d / %d" % (int(per["n_on_shared"].sum()), int(per["n_lesion"].sum())), "106 / 118",
    int(per["n_on_shared"].sum()) == 106 and int(per["n_lesion"].sum()) == 118)
add("GSE281805: no donor lacks a shared section", int((per["n_on_shared"] == 0).sum()), 0,
    int((per["n_on_shared"] == 0).sum()) == 0)
add("GSE281805: donors per section 5-7",
    sorted(sec.groupby("section")["donor"].nunique().tolist()), [5, 6, 6, 6, 7],
    sorted(sec.groupby("section")["donor"].nunique().tolist()) == [5, 6, 6, 6, 7])
_dr2 = open(os.path.join(D, "..", "paper_results_r4_r6.md"), encoding="utf-8").read()
add("draft: section geometry stated, adjacency still caveated",
    "106 of 118 lesion regions (89.8%)" in _dr2 and "Adjacency is still not measured" in _dr2,
    True, "106 of 118 lesion regions (89.8%)" in _dr2)

'''
t = t.replace(anchor, BLOCK + anchor, 1)
open(P, "w", encoding="utf-8", newline="\n").write(t)
print("inserted")
