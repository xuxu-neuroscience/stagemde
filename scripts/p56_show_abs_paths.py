# -*- coding: utf-8 -*-
"""Show every tracked occurrence of an absolute local path, with surrounding context."""
import re
import subprocess

pat = re.compile(r"[A-Za-z]:\\+\u5de5\u4f5c\u533a[^\"'\n]*")
for path in subprocess.run(["git", "ls-files"], capture_output=True, text=True,
                           encoding="utf-8").stdout.split():
    if not path.lower().endswith((".py", ".md", ".tsv", ".txt", ".ps1", ".json")):
        continue
    try:
        body = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        continue
    for m in pat.finditer(body):
        line_no = body[:m.start()].count("\n") + 1
        line = body.split("\n")[line_no - 1]
        print("%s:%d\n    %s" % (path, line_no, line.strip()))
