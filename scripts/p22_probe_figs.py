# -*- coding: utf-8 -*-
"""列出 Fig 2/3/5 需要的 JSON 结构，判断哪些数据现成、哪些要重算。"""
import json, os
import pandas as pd

D = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))


def show(name, depth=0, maxdepth=2):
    p = os.path.join(D, name)
    if not os.path.exists(p):
        print("MISSING", name)
        return
    d = json.load(open(p, encoding="utf-8"))
    print("=== %s ===" % name)

    def walk(o, pre="", dep=0):
        if dep > maxdepth:
            return
        if isinstance(o, dict):
            for k, v in list(o.items())[:20]:
                if isinstance(v, (dict, list)):
                    print("%s%s -> %s(%d)" % ("  " * dep, pre + k, type(v).__name__, len(v)))
                    walk(v, pre + k + ".", dep + 1)
                else:
                    print("%s%s = %s" % ("  " * dep, pre + k, v))
        elif isinstance(o, list) and o and isinstance(o[0], dict):
            print("%s[0] keys: %s" % ("  " * dep, list(o[0].keys())))
    walk(d)


for f in ["p2_variance_summary.json", "p2b_ol_substates.json", "p2c_ol_sixstate.json",
          "p2d_composition.json", "p3_atac_lsi2.json", "p5_gse277435.json",
          "p6_mde.json", "p7c_gse277430_composition.json"]:
    show(f)
    print()

print("=== tsv heads ===")
for f in ["p2_variance_OL.tsv", "p2_variance_ALL.tsv", "p2b_ol_substates.tsv",
          "p2c_ol_sixstate.tsv", "p2c_state_by_stage.tsv", "p2d_composition.tsv"]:
    p = os.path.join(D, f)
    if not os.path.exists(p):
        print("MISSING", f)
        continue
    df = pd.read_csv(p, sep="\t")
    print("%-26s %s  cols=%s" % (f, df.shape, list(df.columns)[:9]))
