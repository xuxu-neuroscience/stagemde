# -*- coding: utf-8 -*-
"""What does GSE281805 actually annotate per sample, and does anything identify a block?

C5 says the zone label is attached inside the block, which is why its detection floor is
lower.  That claim needs the rim and NAWM AOIs to come from the same tissue, and the GEO
header is the only public place to check it.
"""
import collections
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "geo_headers",
                 "GSE281805.txt")
lines = open(P, encoding="utf-8", errors="replace").read().split("\n")

titles = None
chars = []
design = None
for ln in lines:
    if ln.startswith("!Sample_title"):
        titles = [x.strip('"') for x in ln.split("\t")[1:]]
    elif ln.startswith("!Sample_characteristics_ch1"):
        chars.append([x.strip('"') for x in ln.split("\t")[1:]])
    elif ln.startswith("!Series_overall_design"):
        design = ln.split("\t", 1)[1].strip().strip('"')

print("samples:", len(titles))
print("titles (first 6):", titles[:6])
print("\noverall_design:\n ", design[:400])

print("\ncharacteristic rows:", len(chars))
keys = []
for row in chars:
    if not row:
        continue
    k = row[0].split(":")[0].strip()
    keys.append(k)
    vals = collections.Counter([r.split(":", 1)[1].strip() if ":" in r else "" for r in row])
    print("  %-18s %d distinct | top: %s" % (k, len(vals), ", ".join("%s x%d" % (v, n) for v, n in vals.most_common(5))))

# donor from title prefix
donors = [t.split("_")[0] for t in titles]
print("\ndonors:", len(set(donors)))
ct = collections.Counter(donors)
print("samples per donor:", ", ".join("%s x%d" % (d, n) for d, n in sorted(ct.items())))

# lesion type from title suffix
suf = [re.sub(r"\d+$", "", t.split("_", 1)[1]) for t in titles if "_" in t]
print("\nsuffix types:", collections.Counter(suf).most_common())

# does any characteristic mention block / slide / ROI / coordinate?
for row in chars:
    k = row[0].split(":")[0].strip()
    if re.search(r"block|slide|roi|coord|aoi|section", k, re.I):
        print("\nblock-like field:", k, row[:4])

# donor x lesion-type crosstab
import pandas as pd
les = [re.sub(r"\d+$", "", t.split("_", 1)[1]) for t in titles]
df = pd.DataFrame({"donor": donors, "roi_type": les})
print("\ndonor x roi type:")
ctab = pd.crosstab(df["donor"], df["roi_type"])
print(ctab.to_string())

# ---- evidence table for the paper ----
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
ctab_out = ctab.reset_index()
ctab_out.to_csv(os.path.join(D, "p26_gse281805_design.tsv"), sep="\t", index=False,
                encoding="utf-8-sig")

ms = ctab_out[~ctab_out["donor"].str.startswith("ctrl")]
paired = ms[(ms.get("NAWM", 0) > 0) & (ms[[c for c in ["mixed", "active", "brl"] if c in ms]].sum(axis=1) > 0)]
print("\nMS donors: %d ; with both NAWM and a lesion ROI: %d" % (len(ms), len(paired)))
print("NAWM ROIs per MS donor: min %d max %d" % (ms["NAWM"].min(), ms["NAWM"].max()))
print("lesion ROIs per MS donor: min %d max %d" %
      (ms[["mixed", "active", "brl"]].sum(axis=1).min(), ms[["mixed", "active", "brl"]].sum(axis=1).max()))
print("control donors: %d (NAWM only)" % len(ctab_out[ctab_out["donor"].str.startswith("ctrl")]))
print("any block/slide/coordinate field in the header:",
      any(re.search(r"block|slide|coord|aoi|section", (r[0] if r else ""), re.I) for r in chars))
print("wrote", os.path.join(D, "p26_gse281805_design.tsv"))
