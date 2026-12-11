# -*- coding: utf-8 -*-
"""p34: keep every stated word count equal to what the counter reports.

Word counts are easy to state and easy to let rot: the draft header, each section's source line
and the skeleton's budget table all repeat them.  This reads the counts from
p25_count_words.py (the single source of truth) and rewrites all three places, so prose edits
cannot leave a stale total behind.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DRAFT = os.path.join(ROOT, "paper_results_r4_r6.md")
SKEL = os.path.join(ROOT, "paper_skeleton.md")

out = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "p25_count_words.py")],
                     capture_output=True, text=True, encoding="utf-8").stdout
counts = [int(m) for m in re.findall(r"words=(\d+)", out)]
if len(counts) != 6:
    raise SystemExit("expected 6 section counts, got %r" % counts)
total = sum(counts)
print("counts %s total %d" % (counts, total))

# ---- draft header and each section's source line
out2 = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "p38_count_methods_discussion.py")],
                      capture_output=True, text=True, encoding="utf-8").stdout
md = dict((k, int(v)) for k, v in re.findall(r"(Introduction|Methods|Discussion)\s+words=(\d+)", out2))
if any(k not in md for k in ("Introduction", "Methods", "Discussion")):
    raise SystemExit("could not read Introduction/Methods/Discussion counts from p38: %r" % out2)
body_total = total + md["Introduction"] + md["Methods"] + md["Discussion"]
print("intro %d methods %d discussion %d body total %d"
      % (md["Introduction"], md["Methods"], md["Discussion"], body_total))

t = open(DRAFT, encoding="utf-8").read()
header = ("Word counts (prose only, excluding the source lines): Results 1 %d, Results 2 %d,\n"
          "Results 3 %d, Results 4 %s, Results 5 %d, Results 6 %d \u2014 **%s words**. With\n"
          "Introduction (%s), Methods (%s) and Discussion (%s) the manuscript body is %s words."
          % (counts[0], counts[1], counts[2], format(counts[3], ","), counts[4], counts[5],
             format(total, ","), format(md["Introduction"], ","), format(md["Methods"], ","),
             format(md["Discussion"], ","), format(body_total, ",")))
t, n_sub = re.subn(r"Word counts \(prose only, excluding the source lines\):.*?manuscript body is [\d,]+ words\.",
                   header, t, flags=re.S)
if n_sub != 1:
    raise SystemExit("draft header paragraph not found exactly once (%d)" % n_sub)

# per-section "Word count: N.*"
def fix_line(m):
    idx = int(m.group(1)) - 1
    return "Word count: %d.*" % counts[idx]


blocks = re.split(r"(?=^## Results \d+)", t, flags=re.M)
for i, b in enumerate(blocks):
    m = re.match(r"## Results (\d+)", b)
    if m:
        n = int(m.group(1))
        b2 = re.sub(r"Word count: [\d,]+\.\*", "Word count: %s.*" % format(counts[n - 1], ","), b)
        blocks[i] = b2
t = "".join(blocks)
open(DRAFT, "w", encoding="utf-8", newline="\n").write(t)

# ---- skeleton status line and budget table
s = open(SKEL, encoding="utf-8").read()
s = re.sub(r"\*\*[\d,]+ 词\*\*：[^）]*）", "**%s 词**：%s）"
           % (format(total, ","), " / ".join(format(c, ",") for c in counts)), s)
s = re.sub(r"^- 正文总量：Results [\d,]+ \+ Introduction [\d,]+ \+ Methods [\d,]+ \+ Discussion [\d,]+ = \*\*[\d,]+ 词\*\*",
           "- 正文总量：Results %s + Introduction %s + Methods %s + Discussion %s = **%s 词**"
           % (format(total, ","), format(md["Introduction"], ","), format(md["Methods"], ","),
              format(md["Discussion"], ","), format(body_total, ",")), s, flags=re.M)
s = re.sub(r"## 6\. 章节结构与字数预算（[\d,]+ 词正文 \+ 6 图）",
           "## 6. 章节结构与字数预算（%s 词正文 + 6 图）" % format(body_total, ","), s)
s = re.sub(r"\| Introduction \| \*\*[\d,]+（已写）\*\*",
           "| Introduction | **%s（已写）**" % format(md["Introduction"], ","), s)
s = re.sub(r"\| Results 1（Fig 1, Table 1） \| \*\*[\d,]+（已写）\*\*",
           "| Results 1（Fig 1, Table 1） | **%s（已写）**" % counts[0], s)
s = re.sub(r"\| Results 2（Fig 2, Table 2） \| \*\*[\d,]+（已写）\*\*",
           "| Results 2（Fig 2, Table 2） | **%s（已写）**" % counts[1], s)
s = re.sub(r"\| Results 3（Fig 3） \| \*\*[\d,]+（已写）\*\*",
           "| Results 3（Fig 3） | **%s（已写）**" % counts[2], s)
s = re.sub(r"\| Results 4（Fig 4） \| \*\*[\d,]+（已写）\*\*",
           "| Results 4（Fig 4） | **%s（已写）**" % format(counts[3], ","), s)
s = re.sub(r"\| Results 5（Fig 5） \| \*\*[\d,]+（已写）\*\*",
           "| Results 5（Fig 5） | **%s（已写）**" % counts[4], s)
s = re.sub(r"\| Results 6（Fig 6） \| \*\*[\d,]+（已写）\*\*",
           "| Results 6（Fig 6） | **%s（已写）**" % counts[5], s)
s = re.sub(r"\| Methods \| \*\*[\d,]+（已写）\*\*",
           "| Methods | **%s（已写）**" % format(md["Methods"], ","), s)
s = re.sub(r"\| Discussion \| \*\*[\d,]+（已写）\*\*",
           "| Discussion | **%s（已写）**" % format(md["Discussion"], ","), s)
open(SKEL, "w", encoding="utf-8", newline="\n").write(s)

print("draft + skeleton updated")
