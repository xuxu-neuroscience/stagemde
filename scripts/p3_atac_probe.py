# -*- coding: utf-8 -*-
"""2: can the snATAC layer (GSE231584) resolve lesion stage where RNA could not?

GSE231584 ships one combined peak x barcode matrix (CellRanger-ARC). If barcodes
carry no sample tag, per-sample pseudobulk is impossible without re-running aggr --
which is itself the answer to "is this layer reusable".
"""
import json
import os
import urllib.request

import h5py
import numpy as np

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
D = os.path.join(DATA, "gse231584")
URL = "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE231nnn/GSE231584/suppl/GSE231584_filtered_peak_bc_matrix.h5"


def fetch():
    os.makedirs(D, exist_ok=True)
    p = os.path.join(D, "GSE231584_filtered_peak_bc_matrix.h5")
    if not os.path.exists(p) or os.path.getsize(p) < 1e6:
        req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=300) as r, open(p, "wb") as f:
            f.write(r.read())
    print("h5", round(os.path.getsize(p) / 1e6, 1), "MB")
    return p


def main():
    p = fetch()
    out = {}
    with h5py.File(p, "r") as f:
        print("top keys:", list(f.keys()))
        g = f["matrix"]
        print("matrix keys:", list(g.keys()))
        shape = tuple(g["shape"][:])
        print("shape (peaks x barcodes):", shape)
        feats = [x.decode() if isinstance(x, bytes) else str(x) for x in g["features/name"][:5]]
        print("first features:", feats)
        bc = [x.decode() if isinstance(x, bytes) else str(x) for x in g["barcodes"][:5]]
        print("first barcodes:", bc)
        allbc = [x.decode() if isinstance(x, bytes) else str(x) for x in g["barcodes"][:]]
        n = len(allbc)
        out["n_barcodes"] = n
        out["n_peaks"] = int(shape[0])
        # does any barcode carry a sample tag?
        sep = [b for b in allbc[:2000] if "-" in b]
        out["barcodes_with_dash"] = len(sep)
        out["barcode_examples"] = allbc[:5]
        if sep:
            tags = sorted({b.rsplit("-", 1)[1] for b in allbc if "-" in b})
            out["suffix_tags"] = tags[:20]
            out["n_suffix_tags"] = len(tags)
        print("barcodes with '-':", len(sep), "suffix tags:", out.get("suffix_tags"))

    with open(os.path.join(DATA, "p3_atac_probe.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("\n", out)


if __name__ == "__main__":
    main()
