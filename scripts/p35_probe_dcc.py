# -*- coding: utf-8 -*-
"""p35: inspect one GeoMx DCC to see what geometry it records.

The GEO header has no block/slide field, but the DCC filenames carry a slide id and the DCC
itself may carry ROI coordinates.  If both are present, "are the rim and NAWM ROIs from the
same section?" becomes a measurement rather than an assumption.
"""
import gzip
import io
import os
import tarfile

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "gse281805")
tf = tarfile.open(os.path.join(D, "GSE281805_RAW.tar"))
names = [n for n in tf.getnames() if n.endswith(".dcc.gz")]
print("dcc files:", len(names))
print("first three names:")
for n in names[:3]:
    print("  ", n)

raw = gzip.decompress(tf.extractfile(names[0]).read()).decode("utf-8", "replace")
lines = raw.splitlines()
print("\ntotal lines in first dcc:", len(lines))
# print the bracketed sections and the first few key=value lines of each
section = None
shown = 0
for ln in lines:
    if ln.startswith("[") and ln.endswith("]"):
        section = ln
        shown = 0
        print("\n%s" % section)
        continue
    if "=" in ln and shown < 8:
        print("   ", ln[:120])
        shown += 1
