# -*- coding: utf-8 -*-
"""p35b: dump the first 40 lines of a DCC verbatim, plus its first 3 lines' byte repr."""
import gzip
import os
import tarfile

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "gse281805")
tf = tarfile.open(os.path.join(D, "GSE281805_RAW.tar"))
name = [n for n in tf.getnames() if n.endswith(".dcc.gz")][0]
raw = gzip.decompress(tf.extractfile(name).read())
print("bytes:", len(raw))
for i, ln in enumerate(raw.decode("utf-8", "replace").splitlines()[:40]):
    print("%3d | %s" % (i, ln[:150]))
