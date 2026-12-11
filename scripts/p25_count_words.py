# -*- coding: utf-8 -*-
"""Count words per Results section in the draft, so the budget table stays honest."""
import re

P = r"F:\工作区\Others\resource_recon_20261210\paper_results_r4_r6.md"
txt = open(P, encoding="utf-8").read()
parts = re.split(r"\n## ", txt)
for p in parts[1:]:
    head = p.split("\n")[0]
    if not head.startswith("Results"):
        continue
    body = p.split("\n", 1)[1]
    body = body.split("## Notes")[0]
    body = re.sub(r"\*Numbers:.*?\*", "", body, flags=re.S)
    body = re.sub(r"Word count:.*", "", body)
    words = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-\.%,]*", body))
    paras = [x for x in body.strip().split("\n\n") if x.strip()]
    print("%-40s words=%d paragraphs=%d" % (head[:40], words, len(paras)))
