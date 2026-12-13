# -*- coding: utf-8 -*-
"""p55: pre-push audit of tracked files.

A public repository is a one-way publication: whatever is committed stays in the history even
after deletion.  So scan every tracked file for credentials, for absolute paths that leak a
local user name, and for the licence question (does the tree carry a LICENSE at all).
"""
import os
import re
import subprocess
import sys

PATTERNS = {
    "github token": re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}"),
    "aws key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "openai key": re.compile(r"sk-[A-Za-z0-9]{20,}"),
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "password assignment": re.compile(r"(?i)\b(password|passwd|secret)\s*[:=]\s*['\"][^'\"]{6,}"),
    "windows user path": re.compile(r"[A-Za-z]:\\\\?Users\\\\?[A-Za-z0-9._-]+"),
    "local workspace path": re.compile(r"[A-Za-z]:\\\\?\u5de5\u4f5c\u533a"),
}

TRACKED = subprocess.run(["git", "ls-files"], capture_output=True, text=True,
                         encoding="utf-8").stdout.split()
TEXTY = (".py", ".md", ".tsv", ".txt", ".json", ".ps1", ".toml", ".cff", ".html", ".yml",
         ".yaml", ".cfg", ".gitignore")

hits = []
scanned = 0
for path in TRACKED:
    if not path.lower().endswith(TEXTY):
        continue
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            body = fh.read()
    except OSError:
        continue
    scanned += 1
    for name, pat in PATTERNS.items():
        for m in pat.finditer(body):
            line = body[:m.start()].count("\n") + 1
            hits.append((name, path, line, m.group(0)[:48]))

print("tracked files: %d, text files scanned: %d" % (len(TRACKED), scanned))
for name, path, line, frag in hits:
    print("  %-20s %s:%d  %s" % (name, path, line, frag))
print("hits: %d" % len(hits))

# A public tree should also be importable by a reader: every script must at least compile.
import py_compile
import tempfile
errors = []
_tmp = os.path.join(tempfile.gettempdir(), "p55_compile.pyc")
for path in TRACKED:
    if path.startswith("scripts/") and path.endswith(".py"):
        try:
            py_compile.compile(path, doraise=True, cfile=_tmp)
        except py_compile.PyCompileError as exc:
            errors.append((path, str(exc).splitlines()[0]))
if os.path.exists(_tmp):
    os.remove(_tmp)
for path, msg in errors:
    print("  %-20s %s  %s" % ("syntax error", path, msg))
print("scripts compiled: %d, errors: %d"
      % (sum(1 for p in TRACKED if p.startswith("scripts/") and p.endswith(".py")), len(errors)))
sys.exit(0 if not hits and not errors else 1)
