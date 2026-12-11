# -*- coding: utf-8 -*-
"""p36: resolve GSE281805's ROI-to-section geometry from filenames + DCC headers.

The GEO header exposes no block or slide field, which is why C5 had to be written as "within
donor".  But every DCC names its own geometry:

    GSM8630198_DSP-1001660023887-B-A02.dcc.gz
                plate          block well

and the DCC's <Scan_Attributes> block repeats Plate_ID and Well.  A GeoMx slide carries blocks
(A, B, ...), each of which is one tissue section.  So (plate, block) is a section identifier we
can join to the ROI labels.

What this can and cannot establish: it says whether two AOIs came from the same section.  It
does not say how far apart they were -- the DCC records no X/Y coordinates, so adjacency remains
undocumented even though co-section membership is now measured.

Output: data/p36_gse281805_sections.tsv, one row per ROI.
"""
import os
import re
import tarfile
import gzip

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "data")
HDR = os.path.join(D, "geo_headers", "GSE281805.txt")
TAR = os.path.join(D, "gse281805", "GSE281805_RAW.tar")

# ---- header: accession, title, roi type
txt = open(HDR, encoding="utf-8", errors="replace").read()
acc, title, loc = None, None, {}
for ln in txt.splitlines():
    p = [x.strip().strip('"') for x in ln.split("\t")]
    if ln.startswith("!Sample_geo_accession"):
        acc = p[1:]
    elif ln.startswith("!Sample_title"):
        title = p[1:]
    elif ln.startswith("!Sample_characteristics_ch1"):
        key = p[1].split(":", 1)[0].strip().lower()
        if key == "location":
            for i, v in enumerate(p[1:]):
                loc[i] = v.split(":", 1)[-1].strip()
n = len(acc)
print("samples %d ; location values %s" % (n, sorted(set(loc.values()))))

# ---- tar: GSM -> declared plate / block / well
tf = tarfile.open(TAR)
rows = []
for name in tf.getnames():
    if not name.endswith(".dcc.gz"):
        continue
    m = re.match(r"(GSM\d+)_(DSP-\d+)-([A-Z])-([A-Z]\d{2})\.dcc\.gz$", name)
    if not m:
        print("unparsed name:", name)
        continue
    gsm, plate, block, well = m.groups()
    blob = gzip.decompress(tf.extractfile(name).read())
    head = b"\n".join(blob.split(b"\n", 12)[:12]).decode("utf-8", "replace")
    plate2 = re.search(r"^Plate_ID,(\S+)", head, re.M)
    well2 = re.search(r"^Well,(\S+)", head, re.M)
    rows.append({"gsm": gsm, "dcc": name, "plate": plate.replace("DSP-", ""), "block": block,
                 "well": well, "plate_in_dcc": plate2.group(1) if plate2 else "",
                 "well_in_dcc": well2.group(1) if well2 else ""})

geo = pd.DataFrame(rows)
print("dcc parsed: %d ; plate agrees with filename: %d ; well agrees: %d"
      % (len(geo), int((geo["plate"] == geo["plate_in_dcc"]).sum()),
         int((geo["well"] == geo["well_in_dcc"]).sum())))
geo["section"] = geo["plate"] + "-" + geo["block"]

sm = pd.DataFrame({"gsm": acc, "title": title, "roi": [loc.get(i, "") for i in range(n)]})
sm["donor"] = sm["title"].str.split("_").str[0]
df = sm.merge(geo, on="gsm", how="left")
assert df["section"].notna().all(), "unjoined ROIs"


def kind(roi):
    r = roi.lower()
    if "nawm" in r:
        return "NAWM"
    if "active center" in r:
        return "active center"
    if "mixed rim" in r:
        return "mixed rim"
    if "brl" in r:
        return "BRL rim"
    return roi


df["roi_type"] = df["roi"].map(kind)
df = df[["donor", "roi_type", "roi", "gsm", "plate", "block", "well", "section"]]
out = os.path.join(D, "p36_gse281805_sections.tsv")
df.to_csv(out, sep="\t", index=False, encoding="utf-8-sig")

print("\nROIs %d ; donors %d ; sections %d" % (len(df), df.donor.nunique(), df.section.nunique()))
print("\nsections (plate-block): ROIs / donors / roi-type mix")
for s, g in df.groupby("section"):
    print("  %-22s %3d ROIs / %2d donors / %s"
          % (s, len(g), g.donor.nunique(), g.roi_type.value_counts().to_dict()))

# ---- the test C5 needs: does a donor's lesion ROI share a section with that same donor's NAWM?
per, no_shared = [], []
for donor, g in df.groupby("donor"):
    nawm = set(g.loc[g.roi_type == "NAWM", "section"])
    les = g[g.roi_type != "NAWM"]
    if not len(les):
        continue
    on = les[les.section.isin(nawm)]
    per.append({"donor": donor, "n_lesion": len(les), "n_on_shared": len(on),
                "all_shared": len(on) == len(les)})
    if not len(on):
        no_shared.append(donor)

per = pd.DataFrame(per)
print("\ndonors with >=1 lesion ROI on a section that also carries their NAWM: %d / %d"
      % (int((per["n_on_shared"] > 0).sum()), len(per)))
print("donors whose every lesion ROI is on such a section: %d / %d"
      % (int(per["all_shared"].sum()), len(per)))
print("lesion ROIs on a shared section: %d / %d (%.1f%%)"
      % (int(per["n_on_shared"].sum()), int(per["n_lesion"].sum()),
         100.0 * per["n_on_shared"].sum() / per["n_lesion"].sum()))
print("donors with no shared section: %s" % (no_shared or "none"))
per.to_csv(os.path.join(D, "p36_gse281805_per_donor.tsv"), sep="\t", index=False,
           encoding="utf-8-sig")
print("wrote %s" % out)
