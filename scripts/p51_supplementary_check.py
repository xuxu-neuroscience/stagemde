# -*- coding: utf-8 -*-
"""p51: Additional file 1 must match the manuscript and the source tables.

The manuscript makes a checkable promise: "Each sheet is an unmodified copy of the source
table, with the file name recorded in the README sheet."  This script verifies that promise
cell by cell, then reports which source tables the Results sections cite but the supplement
does not ship, so the decision to include or exclude them is explicit rather than accidental.

Exit 0 only if every shipped sheet is an exact copy of a named source and every sheet is
described in the manuscript's Additional file section.
"""
import math
import os
import re
import sys

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX = os.path.join(ROOT, "additional_file_1.xlsx")
MS = os.path.join(ROOT, "manuscript_genome_biology.md")
RES = os.path.join(ROOT, "paper_results_r4_r6.md")
DATA = os.path.join(ROOT, "data")


def read_xlsx(sheet):
    return pd.read_excel(XLSX, sheet_name=sheet, dtype=str, keep_default_na=False)


def values_equal(a, b):
    a, b = str(a), str(b)
    if a == b:
        return True
    try:
        return math.isclose(float(a), float(b), rel_tol=1e-12, abs_tol=1e-15)
    except (ValueError, TypeError):
        return False


def main():
    problems = []
    xl = pd.ExcelFile(XLSX)
    sheets = [s for s in xl.sheet_names if s.upper().startswith("S")]
    print("sheets in the workbook: %d (%s)" % (len(sheets), ", ".join(sheets)))
    if "README" not in xl.sheet_names:
        problems.append("README sheet missing")

    readme = read_xlsx("README")
    for col in ("sheet", "source_table", "content"):
        if col not in readme.columns:
            problems.append("README missing column %r" % col)
    if problems:
        print("\n".join(problems))
        return 1

    mapped = {}
    for _, r in readme.iterrows():
        mapped[str(r["sheet"]).strip()] = str(r["source_table"]).strip()

    print("\n== sheet vs source table ==")
    for s in sheets:
        if s not in mapped:
            problems.append("%s is not described in the README sheet" % s)
            continue
        src = os.path.join(DATA, mapped[s])
        if not os.path.exists(src):
            problems.append("%s points at a missing source table: %s" % (s, mapped[s]))
            continue
        sd = pd.read_csv(src, sep="\t", encoding="utf-8-sig", dtype=str, keep_default_na=False)
        sh = read_xlsx(s)
        if list(sd.columns) != list(sh.columns):
            problems.append("%s columns differ from %s" % (s, mapped[s]))
            continue
        if sd.shape != sh.shape:
            problems.append("%s shape %s != source %s" % (s, sh.shape, sd.shape))
            continue
        bad = 0
        for c in sd.columns:
            for a, b in zip(sd[c], sh[c]):
                if not values_equal(a, b):
                    bad += 1
        status = "exact" if bad == 0 else "%d cell(s) differ" % bad
        print("  %-18s %-32s %-10s %s" % (s, mapped[s], str(sh.shape), status))
        if bad:
            problems.append("%s is not an unmodified copy (%d cells differ)" % (s, bad))

    # every sheet must fall inside the range the manuscript declares
    t = open(MS, encoding="utf-8").read()
    i = t.find("## Additional file 1")
    section = t[i:] if i >= 0 else ""
    if not section:
        problems.append("manuscript has no Additional file 1 section")
    print("\n== manuscript description ==")
    declared = set()
    for a, b in re.findall(r"S(\d+)\s*[–\-]\s*S(\d+)", section):
        declared |= set(range(int(a), int(b) + 1))
    for one in re.findall(r"\bS(\d+)\b", section):
        declared.add(int(one))
    actual = {int(s.split("_")[0][1:]) for s in sheets}
    print("  declared in manuscript: %s" % ("S%d-S%d" % (min(declared), max(declared)) if declared else "none"))
    print("  sheets in workbook    : %s" % ("S%d-S%d" % (min(actual), max(actual)) if actual else "none"))
    if declared != actual:
        problems.append("declared range %r != workbook sheets %r" % (sorted(declared), sorted(actual)))

    # coverage: source tables cited by Results but not shipped
    res = open(RES, encoding="utf-8").read()
    cited = set(re.findall(r"`([A-Za-z0-9_]+\.(?:tsv|json))`", res))
    shipped = {os.path.basename(v) for v in mapped.values()}
    missing = sorted(c for c in cited if c not in shipped)
    print("\n== cited by Results, not shipped (%d) ==" % len(missing))
    for m in missing:
        print("  " + m)

    print("")
    if problems:
        print("%d problem(s):" % len(problems))
        for p in problems:
            print("  -", p)
        return 1
    print("OK: %d sheets, all exact copies, all described" % len(sheets))
    return 0


if __name__ == "__main__":
    sys.exit(main())
