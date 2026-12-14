"""Re-wrap the two prose files without splitting figure references or test statistics.

Rewriting a paragraph moves its line breaks, and the first pass produced breaks inside
"(Fig. 1C)" and "p = 0.062", which read badly in a submitted PDF. This pass glues those
units with a sentinel before wrapping and restores a normal space afterwards, so a
reference or a statistic is never separated across lines. It also applies one wording fix
found on re-reading ("resource ... a single resource").

Headings, the pipe tables, indented blocks and the *Numbers* footers are left untouched.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIDTH = 95
SENT = "\x00"

FIXES = [
    ("and the one resource that supplies that structure at scale is a single resource.",
     "and only one resource supplies that structure at scale."),
]

GLUE = [
    # figure and table references: (Fig. 1C), Fig. 2A, (Figs. 1, 2, 3), Table 1
    (re.compile(r"(?<![\w])(\(?Figs?\.[^)]{0,1})\s+(?=[\dA-Z])"), r"\1" + SENT),
    (re.compile(r"(?<![\w])(\(?Table)\s+(?=[\dA-Z])"), r"\1" + SENT),
    # short test statistics: p = 0.062, alpha = 0.05, V = 0.55, rho = -0.03
    (re.compile(r"(?<![\w])(p|α|β|ρ|V|n)\s*=\s*(?=[−\-]?\d)"), r"\1" + SENT + "=" + SENT),
]


def wrap(para):
    flat = re.sub(r"\s+", " ", para).strip()
    for rx, rep in GLUE:
        flat = rx.sub(rep, flat)
    words, lines, cur = flat.split(" "), [], ""
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= WIDTH:
            cur += " " + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return "\n".join(lines).replace(SENT, " ")


def is_opaque(p):
    s = p.lstrip()
    return (not s) or s.startswith("#") or s.startswith("|") or s.startswith("    ") \
        or s.startswith("*Numbers:") or s.startswith("---")


def run(name):
    path = os.path.join(ROOT, name)
    text = open(path, encoding="utf-8").read()
    for old, new in FIXES:
        if old in re.sub(r"\s+", " ", text):
            text = re.sub(re.escape(old).replace(r"\ ", r"\s+"), new, text, count=1)
            print("%-24s wording fix applied" % name)
    chunks = re.split(r"(\n\s*\n)", text)
    out = []
    for i, c in enumerate(chunks):
        out.append(c if (i % 2) or is_opaque(c) else wrap(c))
    new_text = "".join(out)
    old_long = [l for l in text.split("\n") if len(l) > WIDTH + 2]
    new_long = [l for l in new_text.split("\n") if len(l) > WIDTH + 2]
    open(path, "w", encoding="utf-8", newline="\n").write(new_text)
    print("%-24s rewrapped; lines over %d chars: %d -> %d"
          % (name, WIDTH, len(old_long), len(new_long)))
    for l in new_long[:5]:
        print("   long: " + l[:110])


if __name__ == "__main__":
    for f in (sys.argv[1:] or ["paper_results_r4_r6.md", "paper_methods.md"]):
        run(f)
