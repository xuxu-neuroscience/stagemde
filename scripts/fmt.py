# -*- coding: utf-8 -*-
"""One rounding rule for every percentage this project prints.

Formatting a float with "%.1f" rounds the *binary* value, and the MDE grid contains exact
decimal ties (0.2875, 0.1625, 0.05875).  Whether such a tie went up or down then depended on
which side of the tie its binary representation happened to fall -- 28.75 printed as 28.7 while
5.875 printed as 5.9.  In a paper about measurement hygiene that is not a defensible artefact.

pct1() multiplies in Decimal, so the value is the decimal the simulation actually wrote, and
rounds ties half-up.  Every table, figure label and portal cell must use it.
"""
import math
import re
from decimal import Decimal, ROUND_HALF_UP


def pct(x, nd=1):
    """0.2875 -> '28.8' at nd=1.  Returns 'n/a' for NaN/None."""
    if x is None:
        return "n/a"
    if isinstance(x, float) and math.isnan(x):
        return "n/a"
    q = Decimal(1).scaleb(-nd)
    d = (Decimal(str(x)) * 100).quantize(q, rounding=ROUND_HALF_UP)
    return str(d)


def pct1(x):
    """0.2875 -> '28.8'.  Returns 'n/a' for NaN/None."""
    return pct(x, 1)


def pct1f(x):
    """Same rule, as a float for plotting."""
    s = pct1(x)
    return float("nan") if s == "n/a" else float(s)


def word_count(text):
    """Count words for a journal limit, taking the larger of two defensible definitions.

    Whitespace splitting is what most journals' own counters do; counting character runs is
    stricter when a sentence contains "p = 0.80" or "0.290 versus 0.339".  A manuscript must
    not pass a limit by picking the lenient counter, so the maximum is returned.
    """
    ws = len([w for w in text.split() if any(c.isalnum() for c in w)])
    tok = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9%.,/<>=\-]*", text))
    return max(ws, tok)
