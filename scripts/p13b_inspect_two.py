# -*- coding: utf-8 -*-
"""Inspect two datasets the keyword census missed."""
import os

BASE = os.path.join(os.path.dirname(__file__), "..")
H = os.path.join(BASE, "data", "geo_headers")

for g in ["GSE279180", "GSE281805"]:
    txt = open(os.path.join(H, g + ".txt"), encoding="utf-8", errors="replace").read()
    titles, keys = [], {}
    for ln in txt.splitlines():
        p = [x.strip().strip('"') for x in ln.split("\t")]
        if ln.startswith("!Sample_title"):
            titles = p[1:]
        elif ln.startswith("!Sample_characteristics_ch1"):
            for i, v in enumerate(p[1:]):
                if ":" in v:
                    k, x = v.split(":", 1)
                    keys.setdefault(k.strip().lower(), {})[i] = x.strip()
    print("===", g, "n =", len(titles))
    print("keys:", list(keys))
    print("titles[:10]:", titles[:10])
    for k in ("donor", "patient", "case", "individual", "subject", "case id",
              "genotype", "location", "age"):
        if k in keys:
            print("  %-9s" % k, [v for _, v in sorted(keys[k].items())][:8])
    print()
