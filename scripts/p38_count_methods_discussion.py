# -*- coding: utf-8 -*-
"""Count prose words in Introduction, Methods and Discussion (same rule as p25)."""
import re

ROOT = r"F:\工作区\Others\resource_recon_20261210"
for name, head in (("paper_introduction.md", "Introduction"),
                   ("paper_methods.md", "Methods"),
                   ("paper_discussion.md", "Discussion")):
    txt = open(ROOT + "\\" + name, encoding="utf-8").read()
    body = txt.split("\n## " + head, 1)[1]
    body = body.split("\n## ", 1)[0]
    body = re.sub(r"\*Numbers:.*?(?=\n\n|\Z)", "", body, flags=re.S)
    body = re.sub(r"^#.*$", "", body, flags=re.M)
    words = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-\.%,]*", body))
    paras = [x for x in body.strip().split("\n\n") if x.strip()]
    print("%-12s words=%d paragraphs=%d" % (head, words, len(paras)))
