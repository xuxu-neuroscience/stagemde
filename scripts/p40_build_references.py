# -*- coding: utf-8 -*-
"""p40: build the reference list from verified PubMed / arXiv / Crossref records.

Every entry is keyed and carries its provenance (pmid / arxiv / doi) so that a
reader can check it.  Numbering is assigned later, by p41, in order of first
citation in the assembled manuscript.
"""
import json
import os
import re
import urllib.request

import pandas as pd

import eutils

OUT = os.path.join(os.path.dirname(__file__), "..", "data")
HEADERS = {"User-Agent": "Mozilla/5.0 (stagemde reference builder)"}

# key -> PubMed PMID
PMIDS = {
    "reich": "29320652",
    "kuhlmann": "27988845",
    "frischer": "26239536",
    "lucchinetti": "10852536",
    "jakel": "30747918",
    "schirmer": "31316211",
    "macnair": "39708806",
    "absinta_rim": "34497421",
    "lerma": "39501036",
    "franklin": "18931697",
    "lakens": None,  # Crossref
    "merritt": "32393914",
    "elkjaer": "38564686",
    "marques": "27284195",
    "angelopoulos": None,  # arXiv
    "romano": None,  # arXiv
    "squair": "34584091",
    "phipson": "21044043",
    "dutta": "31380830",
    "absinta_disability": "31403674",
}

MANUAL = {
    "angelopoulos": dict(
        authors="Angelopoulos AN, Bates S",
        title="A gentle introduction to conformal prediction and distribution-free uncertainty quantification",
        journal="arXiv", year="2021", volume="", issue="", pages="",
        doi="", url="https://arxiv.org/abs/2107.07511", source_id="arXiv:2107.07511"),
    "romano": dict(
        authors="Romano Y, Sesia M, Candès EJ",
        title="Classification with valid and adaptive coverage",
        journal="arXiv", year="2020", volume="", issue="", pages="",
        doi="", url="https://arxiv.org/abs/2006.02544", source_id="arXiv:2006.02544"),
}


def crossref(doi):
    u = f"https://api.crossref.org/works/{doi}"
    with urllib.request.urlopen(urllib.request.Request(u, headers=HEADERS), timeout=60) as r:
        m = json.load(r)["message"]
    authors = []
    for a in m.get("author", []):
        fam = a.get("family", "")
        given = a.get("given", "")
        ini = "".join(x[0] for x in re.split(r"[\s\-]+", given) if x)
        authors.append(f"{fam} {ini}".strip())
    return dict(
        authors=", ".join(authors),
        title=re.sub(r"<[^>]+>", "", (m.get("title") or [""])[0]),
        journal=(m.get("container-title") or [""])[0],
        year=str((m.get("issued", {}).get("date-parts") or [[""]])[0][0]),
        volume=m.get("volume", ""), issue=m.get("issue", ""),
        pages=m.get("page", "") or m.get("article-number", ""), doi=m.get("DOI", doi),
        url=f"https://doi.org/{m.get('DOI', doi)}", source_id=f"doi:{doi}")


def shorten_authors(s):
    parts = [p.strip() for p in s.split(",") if p.strip()]
    if len(parts) > 6:
        return ", ".join(parts[:6]) + ", et al"
    return ", ".join(parts)


def format_entry(r):
    au = shorten_authors(r["authors"])
    title = r["title"].rstrip(".")
    loc = ""
    if r["journal"] == "arXiv":
        loc = f"arXiv. {r['year']}."
    elif r["journal"] == "J Vis Exp":
        loc = f"{r['journal']}. {r['year']};({r['issue']})."
    else:
        vol = r["volume"]
        iss = f"({r['issue']})" if r["issue"] else ""
        pages = f":{r['pages']}" if r["pages"] else ""
        loc = f"{r['journal']}. {r['year']};{vol}{iss}{pages}."
    doi = f" doi:{r['doi']}." if r["doi"] else ""
    url = "" if r["doi"] else (f" {r['url']}" if r.get("url") else "")
    return f"{au}. {title}. {loc}{doi}{url}".strip()


def main():
    sm = eutils.esummary("pubmed", [p for p in PMIDS.values() if p])
    rows = []
    for key, pmid in PMIDS.items():
        if pmid is None:
            continue
        d = sm[pmid]
        doi = ""
        for a in d.get("articleids", []):
            if a.get("idtype") == "doi":
                doi = a.get("value", "")
        rows.append(dict(
            key=key, authors=", ".join(x["name"] for x in d.get("authors", [])),
            title=d.get("title", ""), journal=d.get("source", ""),
            year=d.get("pubdate", "")[:4], volume=d.get("volume", ""),
            issue=d.get("issue", ""), pages=d.get("pages", ""), doi=doi,
            url=f"https://doi.org/{doi}" if doi else
                f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
            source_id=f"pmid:{pmid}"))
    rows.append(dict(key="lakens", **crossref("10.1525/collabra.33267")))
    for key, m in MANUAL.items():
        rows.append(dict(key=key, **m))
    for r in rows:
        r["formatted"] = format_entry(r)
    df = pd.DataFrame(rows)
    order = list(PMIDS.keys())
    df["order"] = df["key"].map({k: i for i, k in enumerate(order)})
    df = df.sort_values("order").drop(columns="order")
    df.to_csv(os.path.join(OUT, "references.tsv"), sep="\t", index=False,
              encoding="utf-8-sig")
    with open(os.path.join(OUT, "references.md"), "w", encoding="utf-8") as f:
        f.write("# References\n\n")
        for _, r in df.iterrows():
            f.write(f"- **{r['key']}** — {r['formatted']}\n")
    print(df[["key", "year", "journal", "volume", "pages", "doi"]].to_string(index=False))
    print("\nwrote", len(df), "references")


if __name__ == "__main__":
    main()
