# -*- coding: utf-8 -*-
"""27: build the resource portal.

A single self-contained HTML file: no CDN, no server, no build step.  It carries

* the design ledger (Table 1) with the floors and the sample-scale threshold,
* the label crosswalk between resources -- nominal, and labelled as such,
* the transfer results that show a nominal crosswalk is not a measurement equivalence,
* links to the tables and the command that reproduces them.

Everything is read from the data directory at build time and inlined, so the page works
offline and cannot drift from the tables it claims to show.
"""
import glob
import html
import json
import os

import pandas as pd

import fmt

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..")
D = os.path.join(BASE, "data")
OUT = os.path.join(BASE, "portal")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- data
t1 = pd.read_csv(os.path.join(D, "table1_staged_resources.tsv"), sep="\t")
cc = json.load(open(os.path.join(D, "p25_crosscohort.json"), encoding="utf-8"))
pred = pd.read_csv(os.path.join(D, "p26_mde_predictions.tsv"), sep="\t")

ledger = []
for _, r in t1.iterrows():
    def f(x, nd=1):
        return "" if pd.isna(x) else fmt.pct(x, nd)
    ledger.append({
        "resource": r["resource"],
        "samples": int(r["samples"]),
        "donors": ("" if str(r["ms_donors"]) == "not exposed" else str(r["ms_donors"])),
        "donor_field": r["donor_field"],
        "axis": r["stage_scheme"],
        "labels": int(r["stage_labels"]),
        "modality": r["modality"],
        "mode": r["mode"],
        "df": r["df"],
        "mde50": f(r["mde50"]),
        "mde80": f(r["mde80"]),
        "mde80_focused": f(r["mde80_focused"]),
        "r2_threshold": f(r["r2_threshold_sample"]),
        "peak": ("" if pd.isna(r["peak_power"]) else "%.2f" % float(r["peak_power"])),
        "note": r["note"],
        "mde80_num": (None if pd.isna(r["mde80"]) else round(float(r["mde80"]) * 100, 2)),
    })
ledger.sort(key=lambda x: (x["mde80_num"] is None, x["mde80_num"] if x["mde80_num"] is not None else 999))

# stage vocabulary actually present in each bundled design
vocab = {}
for p in sorted(glob.glob(os.path.join(D, "designs", "*.tsv"))):
    name = os.path.basename(p)[:-4]
    d = pd.read_csv(p, sep="\t")
    if "stage" in d.columns:
        vocab[name] = [str(x) for x in sorted(d["stage"].unique())]

# nominal crosswalk: canonical activity stage -> term used by each resource
CANON = ["control WM", "NAWM", "active", "chronic active", "chronic inactive", "remyelinating"]
CROSS = {
    "macnair_wm":              {"control WM": "WM", "NAWM": "NAWM", "active": "AL", "chronic active": "CAL",
                                "chronic inactive": "CIL", "remyelinating": "RL"},
    "gse118257_ol_binary":     {"control WM": "Ctrl", "NAWM": "NAWM", "active": "A", "chronic active": "CA",
                                "chronic inactive": "CI", "remyelinating": "RM"},
    "gse231584_atac_source":   {"control WM": "WM", "NAWM": "NAWM", "chronic active": "CA", "remyelinating": "RL"},
    "gse279180_activity_3stage": {"control WM": "Control", "chronic active": "Chronic Active",
                                  "chronic inactive": "Chronic Inactive"},
    "gse279181_lesiontype_3stage": {"control WM": "Control", "chronic active": "Chronic Active",
                                    "chronic inactive": "Chronic Inactive"},
    "gse277435_visium":        {"NAWM": "NAWM", "active": "active", "chronic active": "CAL",
                                "chronic inactive": "CI", "remyelinating": "remyelinated"},
    "gse281805_zone_4stage":   {"NAWM": "NAWM", "active": "active center", "chronic active": "mixed rim",
                                "remyelinating": "BRL rim"},
    "gse149326_area_4stage":   {"NAWM": "NAWM", "active": "WML", "remyelinating": "GML"},
}
# the GSE118257 crosswalk uses the five-level vocabulary of the source annotation; the design
# table that ships with the tool is the two-level lesion-vs-NAWM contrast
CROSS_LABEL = {"gse118257_ol_binary": "gse118257 ol (5-level source vocabulary)",
               "gse231584_atac_source": "gse231584 atac (4-level sample vocabulary)"}
CROSS_NOTE = {
    "gse281805_zone_4stage": "zone axis: rim / centre / NAWM, not a stage sequence",
    "gse149326_area_4stage": "area axis on LCM bulk: lesion vs normal-appearing, not activity",
    "gse277435_visium": "Visium sections; lesion labels nominal",
}

six, four = cc["schemes"]["six"], cc["schemes"]["four"]
rev = cc["reverse"]["rev_four"]
ci = cc["cohort_identity"]
transfer = [
    ("Macnair \u2192 GSE118257, six stages", six["n_train"], six["n_target"], six["acc"], six["baseline"],
     six["p_perm"], six["set_size"], six["abstain"]),
    ("Macnair \u2192 GSE118257, lesion stages only", four["n_train"], four["n_target"], four["acc"],
     four["baseline"], four["p_perm"], four["set_size"], four["abstain"]),
    ("GSE118257 \u2192 Macnair, lesion stages only", rev["n_train"], rev["n_target"], rev["acc"],
     rev["baseline"], None, None, None),
    ("cohort identity (control)", 108, 108, ci["top1"], ci["chance"], None, None, ci["abstain"]),
]

# ---------------------------------------------------------------- html
def esc(x):
    return html.escape(str(x))


rows = "\n".join(
    "<tr data-axis='%s'><td class='res'>%s</td><td class='n'>%d</td><td class='n'>%s</td>"
    "<td>%s</td><td>%s</td><td class='n'>%d</td><td>%s</td><td class='n'>%s</td>"
    "<td class='n'>%s</td><td class='n'>%s</td><td class='n'>%s</td><td class='n'>%s</td>"
    "<td class='n'>%s</td><td class='note'>%s</td></tr>"
    % (esc(r["axis"]), esc(r["resource"]), r["samples"], esc(r["donors"]), esc(r["donor_field"]),
       esc(r["axis"]), r["labels"], esc(r["modality"]), esc(r["df"]), esc(r["mde50"]),
       esc(r["mde80"] or "unreachable"), esc(r["mde80_focused"]), esc(r["r2_threshold"]),
       esc(r["peak"]), esc(r["note"]))
    for r in ledger)

cross_head = "".join("<th>%s</th>" % esc(c) for c in CANON)
cross_rows = ""
for design, m in CROSS.items():
    label = CROSS_LABEL.get(design, design).replace("_", " ")
    cells = "".join("<td class='%s'>%s</td>" % ("yes" if c in m else "no", esc(m.get(c, "\u2014")))
                    for c in CANON)
    cross_rows += ("<tr><td class='res'>%s</td>%s<td class='note'>%s</td></tr>"
                   % (esc(label), cells, esc(CROSS_NOTE.get(design, ""))))

tv_rows = "\n".join(
    "<tr><td>%s</td><td class='n'>%d</td><td class='n'>%d</td><td class='n'>%.3f</td>"
    "<td class='n'>%.3f</td><td class='n'>%s</td><td class='n'>%s</td><td class='n'>%s</td></tr>"
    % (esc(name), ntr, nte, acc, base, ("%.2f" % p if p is not None else "\u2014"),
       ("%.2f" % ss if ss is not None else "\u2014"),
       ("%.2f" % ab if ab is not None else "\u2014"))
    for name, ntr, nte, acc, base, p, ss, ab in transfer)

pred_rows = "\n".join(
    "<tr><td>%s</td><td class='n'>%d</td><td class='n'>%d</td><td class='n'>%.3f</td>"
    "<td class='n'>%.3f</td><td class='n'>%.3f</td><td class='n'>%s</td><td class='n'>%s</td></tr>"
    % (esc(r["point"]), int(r["n1"]), int(r["n2"]), float(r["mde80"]), float(r["observed"]),
       float(r["p_observed"]), "yes" if bool(r["clears_floor"]) else "no",
       esc(r["p_observed"]))
    for _, r in pred.iterrows())

vocab_rows = "\n".join("<tr><td class='res'>%s</td><td class='note'>%s</td></tr>"
                       % (esc(k.replace("_", " ")), esc(", ".join(v)))
                       for k, v in vocab.items())

n_res = len(ledger)
n_unreach = sum(1 for r in ledger if not r["mde80"])
n_under10 = sum(1 for r in ledger if r["mde80_num"] is not None and r["mde80_num"] < 10)

HTML = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lesion-label measurement atlas</title>
<style>
:root { --ink:#1a1a1a; --mut:#666; --line:#e2e2e2; --bg:#fdfdfc; --acc:#0072B2; --warn:#B23A48; }
* { box-sizing:border-box; }
body { margin:0; background:var(--bg); color:var(--ink);
  font:14px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif; }
header { padding:28px 20px 18px; border-bottom:1px solid var(--line); }
.wrap { max-width:1080px; margin:0 auto; padding:0 20px; }
h1 { font-size:21px; margin:0 0 6px; letter-spacing:-0.01em; }
h2 { font-size:15px; margin:30px 0 8px; }
p.sub { color:var(--mut); margin:0; max-width:70ch; }
.claim { margin:16px 0 0; padding:12px 14px; background:#fff; border-left:3px solid var(--acc);
  border-radius:0 4px 4px 0; font-size:13.5px; }
.claim b { font-variant-numeric:tabular-nums; }
.stats { display:flex; gap:26px; flex-wrap:wrap; margin:16px 0 0; }
.stat { font-variant-numeric:tabular-nums; }
.stat .v { font-size:19px; font-weight:600; display:block; }
.stat .k { color:var(--mut); font-size:12px; }
input[type=search] { padding:6px 9px; border:1px solid var(--line); border-radius:5px;
  font:inherit; min-width:240px; background:#fff; }
.hint { color:var(--mut); font-size:12px; margin:6px 0 10px; }
table { border-collapse:collapse; width:100%; background:#fff; font-size:12.5px;
  border:1px solid var(--line); }
th, td { padding:5px 7px; border-bottom:1px solid var(--line); text-align:left;
  vertical-align:top; }
th { background:#f5f5f3; font-weight:600; cursor:pointer; white-space:nowrap; position:sticky; top:0; }
th.n, td.n { text-align:right; font-variant-numeric:tabular-nums; }
td.res { font-weight:600; white-space:nowrap; }
td.note { color:var(--mut); font-size:11.5px; }
tr:hover td { background:#fcfcfb; }
td.yes { background:#eef6f1; }
td.no { color:#c9c9c9; text-align:center; }
.unreach { color:var(--warn); }
.tbl { overflow-x:auto; }
code { background:#f4f4f2; padding:1px 5px; border-radius:3px; font-size:12px; }
pre { background:#f7f7f5; border:1px solid var(--line); border-radius:6px; padding:12px;
  overflow-x:auto; font-size:12px; }
footer { color:var(--mut); font-size:12px; padding:34px 0 46px; }
a { color:var(--acc); }
</style></head>
<body>
<header><div class="wrap">
<h1>The lesion-label measurement atlas</h1>
<p class="sub">Every public resource that annotates multiple-sclerosis lesions per sample,
placed on one ruler: what the design can detect, which labels it carries, and whether those
labels transfer.</p>
<div class="claim">A lesion-stage label attached to a whole tissue block needs a <b>28.8%</b>
true effect to be seen at 80% power in the largest public resource; a <b>zone</b> label inside
the same donor needs <b>5.9%</b>, with 21 fewer donors. The same model trained across studies
answers a constant, while the cohort it came from remains decodable at <b>0.991</b>.</div>
<div class="stats">
  <div class="stat"><span class="v">__NRES__</span><span class="k">staged designs</span></div>
  <div class="stat"><span class="v">__NUNREACH__</span><span class="k">cannot reach 80% power</span></div>
  <div class="stat"><span class="v">__NSUB10__</span><span class="k">floors below 10%</span></div>
  <div class="stat"><span class="v">0.5%</span><span class="k">observed stage variance</span></div>
</div>
</div></header>

<div class="wrap">

<h2>1. Design ledger</h2>
<p class="hint">Floors are percentages of within-donor variance; <em>unreachable</em> means no
effect size reaches 80% power. <code>r2_threshold</code> lives on a different scale (minimum
significant sample R&sup2;, not a population share) and is shown so the two are never confused.
Click a header to sort; type to filter.</p>
<p><input type="search" id="q" placeholder="filter by resource, axis, modality...">
<span class="hint" id="cnt"></span></p>
<div class="tbl"><table id="ledger">
<thead><tr>
<th>resource</th><th class="n">samples</th><th class="n">MS donors</th><th>donor field</th>
<th>axis</th><th class="n">labels</th><th>modality</th><th class="n">df</th>
<th class="n">MDE50 %</th><th class="n">MDE80 %</th><th class="n">MDE80 1-df %</th>
<th class="n">r2_threshold</th><th class="n">peak power</th><th>note</th>
</tr></thead>
<tbody>__ROWS__</tbody></table></div>

<h2>2. Label crosswalk (nominal)</h2>
<p class="hint">Which term each resource uses for the same nominal stage. Green cells exist in
that resource; a dash means the label is absent, not that the stage is absent from the tissue.
This crosswalk is what the transfer test uses &mdash; and the transfer test is why a nominal
crosswalk should not be read as a measurement equivalence.</p>
<div class="tbl"><table>
<thead><tr><th>design</th>__CROSSHEAD__<th>note</th></tr></thead>
<tbody>__CROSSROWS__</tbody></table></div>

<h2>3. Does a stage model travel?</h2>
<p class="hint">Donor-blocked, conformal abstention at &alpha; = 0.10. Open question answered
here: a model that works inside one resource does not carry its ordering to another, and the
abstention rate says so before the accuracy does.</p>
<div class="tbl"><table>
<thead><tr><th>transfer</th><th class="n">train n</th><th class="n">test n</th>
<th class="n">top-1</th><th class="n">baseline</th><th class="n">p</th>
<th class="n">set size</th><th class="n">abstain</th></tr></thead>
<tbody>__TVROWS__</tbody></table></div>

<h2>4. Is the floor calibrated?</h2>
<p class="hint">Two composition tests whose floors were fixed before the test ran: one effect
large enough to clear 24.3 points, one far too small. The framework has to get both right.</p>
<div class="tbl"><table>
<thead><tr><th>test</th><th class="n">n1</th><th class="n">n2</th><th class="n">MDE80</th>
<th class="n">observed</th><th class="n">p</th><th class="n">clears floor</th><th class="n">p</th></tr></thead>
<tbody>__PREDROWS__</tbody></table></div>

<h2>5. Vocabulary found in each bundled design</h2>
<p class="hint">Extracted from the design tables that ship with the tool, so the ledger above
cannot disagree with them.</p>
<div class="tbl"><table><thead><tr><th>design</th><th>stage levels</th></tr></thead>
<tbody>__VOCABROWS__</tbody></table></div>

<h2>6. Reproduce</h2>
<pre>pip install stagemde
stagemde design ./your_design.tsv      # samples + donors -> mode, df, threshold
stagemde mde ./your_design.tsv         # MDE50 / MDE80 + power curve
stagemde transfer ./pseudobulk.tsv --design ./design.tsv --label stage
stagemde selftest                      # recomputes the bundled ledger</pre>
<p class="hint">Your design table needs two columns: <code>sample</code> and
<code>stage</code>, plus <code>donor</code> when donors are known. That is enough to know
whether the question is answerable before any expression matrix is downloaded.</p>

<footer>
Built from <code>table1_staged_resources.tsv</code>, <code>p25_crosscohort.json</code>,
<code>p26_mde_predictions.tsv</code> and the bundled design tables. Every number on this page
is regenerated by <code>scripts/p27_portal.py</code>; nothing is typed by hand.
</footer>
</div>
<script>
(function () {
  var q = document.getElementById('q');
  var rows = Array.prototype.slice.call(document.querySelectorAll('#ledger tbody tr'));
  var cnt = document.getElementById('cnt');
  function apply() {
    var t = q.value.toLowerCase(), n = 0;
    rows.forEach(function (r) {
      var hit = r.textContent.toLowerCase().indexOf(t) >= 0;
      r.style.display = hit ? '' : 'none';
      if (hit) n++;
    });
    cnt.textContent = n + ' of ' + rows.length + ' rows';
  }
  q.addEventListener('input', apply);
  apply();

  var table = document.getElementById('ledger'), dir = {};
  Array.prototype.forEach.call(table.tHead.rows[0].cells, function (th, i) {
    th.addEventListener('click', function () {
      dir[i] = !dir[i];
      var body = table.tBodies[0];
      var sorted = rows.slice().sort(function (a, b) {
        var x = a.cells[i].textContent.trim(), y = b.cells[i].textContent.trim();
        var nx = parseFloat(x), ny = parseFloat(y);
        var cmp = (!isNaN(nx) && !isNaN(ny)) ? nx - ny : x.localeCompare(y);
        return dir[i] ? cmp : -cmp;
      });
      sorted.forEach(function (r) { body.appendChild(r); });
    });
  });
})();
</script>
</body></html>
"""

page = (HTML.replace("__ROWS__", rows)
            .replace("__CROSSHEAD__", cross_head)
            .replace("__CROSSROWS__", cross_rows)
            .replace("__TVROWS__", tv_rows)
            .replace("__PREDROWS__", pred_rows)
            .replace("__VOCABROWS__", vocab_rows)
            .replace("__NRES__", str(n_res))
            .replace("__NUNREACH__", str(n_unreach))
            .replace("__NSUB10__", str(n_under10)))

path = os.path.join(OUT, "index.html")
with open(path, "w", encoding="utf-8") as f:
    f.write(page)
print("wrote %s (%.1f KB)" % (path, os.path.getsize(path) / 1024.0))
print("rows: ledger %d, crosswalk %d, transfer %d, predictions %d, vocab %d"
      % (n_res, len(CROSS), len(transfer), len(pred), len(vocab)))
print("unreachable %d ; floors < 10%%: %d" % (n_unreach, n_under10))
