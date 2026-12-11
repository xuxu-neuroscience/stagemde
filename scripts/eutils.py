# -*- coding: utf-8 -*-
"""Minimal NCBI E-utilities client (no external deps)."""
import json
import time
import urllib.parse
import urllib.request

BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"


def _get(endpoint, params, retries=4, timeout=60):
    params = dict(params)
    params.setdefault("tool", "future_agent_recon")
    params.setdefault("email", "agent@localhost")
    url = BASE + endpoint + "?" + urllib.parse.urlencode(params)
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(1.2 * (i + 1))
    raise last


def esearch(db, term, retmax=500, retstart=0, sort="relevance"):
    p = {"db": db, "term": term, "retmode": "json",
         "retmax": str(retmax), "retstart": str(retstart), "sort": sort}
    j = json.loads(_get("esearch.fcgi", p))
    r = j["esearchresult"]
    return {"count": int(r["count"]), "ids": r.get("idlist", []),
            "translation": r.get("querytranslation", "")}


def esummary(db, ids):
    out = {}
    ids = [str(x) for x in ids]
    for i in range(0, len(ids), 120):
        chunk = ids[i:i + 120]
        p = {"db": db, "id": ",".join(chunk), "retmode": "json"}
        j = json.loads(_get("esummary.fcgi", p))
        res = j.get("result", {})
        for uid in res.get("uids", []):
            out[uid] = res[uid]
        time.sleep(0.35)
    return out


def efetch(db, ids, rettype="abstract", retmode="text"):
    out = []
    ids = [str(x) for x in ids]
    for i in range(0, len(ids), 80):
        chunk = ids[i:i + 80]
        p = {"db": db, "id": ",".join(chunk), "rettype": rettype,
             "retmode": retmode, "retmax": str(len(chunk))}
        out.append(_get("efetch.fcgi", p))
        time.sleep(0.35)
    return "\n".join(out)


def parse_pubmed_text(txt):
    """Parse PubMed abstract text into list of dicts."""
    records = []
    cur = {}
    last_key = None
    for line in txt.splitlines():
        if not line.strip():
            if cur.get("PMID"):
                records.append(cur)
            cur, last_key = {}, None
            continue
        if len(line) > 6 and line[4:6] == "- ":
            key = line[:4].strip()
            val = line[6:].strip()
            if key in ("PMID",):
                cur["PMID"] = val
            elif key in ("TI", "AB", "DP", "TA", "JT", "PT", "AU"):
                if key in cur:
                    cur[key] = cur[key] + " " + val
                else:
                    cur[key] = val
            last_key = key
        elif last_key in ("TI", "AB") and line.startswith("      "):
            cur[last_key] = cur.get(last_key, "") + " " + line.strip()
    if cur.get("PMID"):
        records.append(cur)
    return records
