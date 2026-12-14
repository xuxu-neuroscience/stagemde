"""Style probe: which strings must survive a rewrite, and how uniform is the prose?

Reports, for Results and Methods:
  - the exact substrings that p9 asserts on the draft (must not be broken),
  - em-dash count (the style profile asks for almost none),
  - sentence-length distribution (AI-flavoured prose tends to be uniform),
  - counts of the transitional markers the profile relies on.

Read-only. Safe to run before and after a rewrite.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REQUIRED = [
    "single-cell or spatial resolution",
    "median of 5.5 donors among the four activity-axis resources",
    "`tissue subtype`, `area`",
    "106 of 118 lesion regions (89.8%)",
    "Adjacency is still not measured",
]

MARKERS = ["however", "in contrast", "nevertheless", "whereas", "although",
           "despite", "therefore", "thus", "specifically", "notably",
           "interestingly", "importantly", "together", "consistent with",
           "moreover", "further", "given that"]


def read(name):
    return open(os.path.join(ROOT, name), encoding="utf-8").read()


def sentences(text):
    body = re.sub(r"^\*Numbers:.*$", "", text, flags=re.M)
    body = re.sub(r"^#.*$", "", body, flags=re.M)
    body = re.sub(r"\[@[^\]]+\]", "", body)
    parts = re.split(r"(?<=[.!?])\s+", body)
    return [re.sub(r"\s+", " ", p).strip() for p in parts if len(p.split()) > 3]


def report(name):
    text = read(name)
    flat = re.sub(r"\s+", " ", text)
    print("=== %s ===" % name)
    print("  em-dashes: %d" % text.count("\u2014"))
    sents = sentences(text)
    lens = sorted(len(s.split()) for s in sents)
    n = len(lens)
    if n:
        mean = sum(lens) / n
        var = sum((x - mean) ** 2 for x in lens) / n
        print("  sentences: %d  mean %.1f words  sd %.1f  min %d  max %d"
              % (n, mean, var ** 0.5, lens[0], lens[-1]))
        print("  <=12 words: %.0f%%   >=40 words: %.0f%%"
              % (100.0 * sum(1 for x in lens if x <= 12) / n,
                 100.0 * sum(1 for x in lens if x >= 40) / n))
        buckets = [0, 10, 20, 30, 40, 50, 999]
        hist = []
        for i in range(len(buckets) - 1):
            c = sum(1 for x in lens if buckets[i] <= x < buckets[i + 1])
            hist.append("%d-%d:%d" % (buckets[i], buckets[i + 1] - 1, c))
        print("  histogram: " + "  ".join(hist))
    low = text.lower()
    used = ["%s:%d" % (m, low.count(m)) for m in MARKERS if low.count(m)]
    print("  markers: " + ("  ".join(used) if used else "none"))
    if name.startswith("paper_results"):
        print("  --- p9-required substrings ---")
        for s in REQUIRED:
            print("    %-4s %s" % ("OK" if s in flat else "MISS", s))
    print()


if __name__ == "__main__":
    for f in (sys.argv[1:] or ["paper_results_r4_r6.md", "paper_methods.md"]):
        report(f)
