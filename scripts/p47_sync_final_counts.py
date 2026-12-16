# -*- coding: utf-8 -*-
"""p47: make the draft and skeleton counts equal to the assembled manuscript.

Counts are prose only: headings, citation brackets and *Numbers:* lines are removed.
This supersedes p34 for the final manuscript, which now includes Conclusions and a
longer Methods.
"""
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fmt import word_count  # one definition of "word" across the project
MS = os.path.join(ROOT, "manuscript_genome_biology.md")
RES = os.path.join(ROOT, "paper_results_r4_r6.md")
SKEL = os.path.join(ROOT, "paper_skeleton.md")


def wc(s):
    return word_count(s)


def main():
    t = open(MS, encoding="utf-8").read()
    # The exact heading matters: "### Background" in the abstract also contains
    # "## Background", and splitting on that substring pulls the abstract and keywords into the
    # body, inflating every count by ~255 words.  Anchor on the newline-delimited heading.
    body = "## Background" + t.split("\n## Background\n", 1)[1].split("\n## Declarations", 1)[0]
    body = re.sub(r"\[\d+(?:[-,]\d+)*\]", "", body)
    parts = re.split(r"^## (.+)$", body, flags=re.M)
    counts = {}
    res_counts = []
    for i in range(1, len(parts), 2):
        name = parts[i].strip()
        block = parts[i + 1]
        if name == "Results":
            # The manuscript carries one "## Results" with a "### " subheading per section,
            # so the six sections are counted inside that block rather than as top headings.
            subs = re.split(r"^### (.+)$", block, flags=re.M)
            for k in range(1, len(subs), 2):
                res_counts.append(wc(re.sub(r"^#+.*$", "", subs[k + 1], flags=re.M)))
            continue
        key = name if not name.startswith("Results") else name.split(" — ")[0]
        counts[key] = wc(re.sub(r"^#+.*$", "", block, flags=re.M))
    if len(res_counts) != 6:
        raise SystemExit("expected 6 Results subsections, found %d" % len(res_counts))
    for i, v in enumerate(res_counts, 1):
        counts["Results %d" % i] = v
    results = res_counts
    total_res = sum(results)
    total = counts["Background"] + total_res + counts["Discussion"] + counts["Conclusions"] + counts["Methods"]
    print(counts, "results total", total_res, "body total", total)

    # draft header + per-section word-count lines
    d = open(RES, encoding="utf-8").read()
    header = ("Word counts (prose only, excluding the source lines): Results 1 %d, Results 2 %d,\n"
              "Results 3 %d, Results 4 %s, Results 5 %d, Results 6 %d — **%s words**. With\n"
              "Background (%s), Methods (%s), Discussion (%s) and Conclusions (%s) the manuscript\n"
              "body is %s words."
              % (results[0], results[1], results[2], format(results[3], ","), results[4],
                 results[5], format(total_res, ","), format(counts["Background"], ","),
                 format(counts["Methods"], ","), format(counts["Discussion"], ","),
                 format(counts["Conclusions"], ","), format(total, ",")))
    d, n = re.subn(r"Word counts \(prose only, excluding the source lines\):.*?manuscript\s+body is [\d,]+ words\.",
                   header, d, flags=re.S)
    if n == 0:
        # The draft header no longer carries numbers: p50 recomputes them from the assembled
        # manuscript on every build, so there is nothing to sync there.
        print("draft header carries no counts (p50 owns them); footers still synced")
    elif n > 1:
        raise SystemExit("draft header matched %d times" % n)
    blocks = re.split(r"(?=^## Results \d+)", d, flags=re.M)
    for i, b in enumerate(blocks):
        m = re.match(r"## Results (\d+)", b)
        if m:
            k = int(m.group(1)) - 1
            blocks[i] = re.sub(r"Word count: [\d,]+\.\*",
                               "Word count: %s.*" % format(results[k], ","), b, flags=re.I)
    open(RES, "w", encoding="utf-8", newline="\n").write("".join(blocks))

    # skeleton
    s = open(SKEL, encoding="utf-8").read()
    line = ("- 正文总量（去掉引文编号后）：Background %s + Results %s + Discussion %s + "
            "Conclusions %s + Methods %s = **%s 词**"
            % (format(counts["Background"], ","), format(total_res, ","),
               format(counts["Discussion"], ","), format(counts["Conclusions"], ","),
               format(counts["Methods"], ","), format(total, ",")))
    s, n = re.subn(r"^- 正文总量.*$", line, s, flags=re.M)
    if n != 1:
        raise SystemExit("skeleton total line not matched (%d)" % n)
    s = re.sub(r"## 6\. 章节结构与字数（[\d,]+ 词正文 \+ 6 图）",
               "## 6. 章节结构与字数（%s 词正文 + 6 图）" % format(total, ","), s)
    rows = {
        "Background": counts["Background"],
        "Results 1": results[0], "Results 2": results[1], "Results 3": results[2],
        "Results 4": results[3], "Results 5": results[4], "Results 6": results[5],
        "Discussion": counts["Discussion"], "Conclusions": counts["Conclusions"],
        "Methods": counts["Methods"],
    }
    for key, val in rows.items():
        if key == "Background":
            pat = r"\| Background \| \*\*[\d,]+（已写）\*\*"
            rep = "| Background | **%s（已写）**" % format(val, ",")
        elif key.startswith("Results"):
            pat = r"\| %s[^|]*\| \*\*[\d,]+（已写）\*\*" % key
            rep = "| %s（已写）**" % format(val, ",")  # only used for the count capture
            # rebuild the full row prefix from the existing line
            m = re.search(pat, s)
            if not m:
                raise SystemExit("row not found: " + key)
            prefix = m.group(0).split("**")[0]
            rep = prefix + "**%s（已写）**" % format(val, ",")
        else:
            pat = r"\| %s \| \*\*[\d,]+（已写）\*\*" % key
            rep = "| %s | **%s（已写）**" % (key, format(val, ","))
        s, n = re.subn(pat, rep, s, count=1)
        if n != 1:
            raise SystemExit("row not matched: " + key)
    open(SKEL, "w", encoding="utf-8", newline="\n").write(s)
    print("draft + skeleton synced")


if __name__ == "__main__":
    main()
