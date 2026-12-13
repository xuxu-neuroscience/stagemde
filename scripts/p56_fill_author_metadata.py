"""Fill the three submission metadata tables (authors, affiliations, info).

Facts and their sources:
  * affiliation  -> PubMed 40554746 <Affiliation> for both authors
  * corresponding email -> journals.biologists.com article page mailto: link
  * ORCID        -> Crossref author record for 10.1242/dev.204532
  * funding      -> verbatim Funding statement of 10.1242/dev.204532
  * acknowledgements -> user decided not to write one -> "Not applicable."
  * CRediT       -> assignment for a two-author analysis paper (editable)
"""
from __future__ import annotations

import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

AFFILIATION_1 = ("Key Laboratory of Developmental Genes and Human Diseases, Ministry of Education, "
                 "Department of Physiology, School of Medicine, Southeast University, "
                 "Nanjing 210009, China")

AUTHORS = [
    # order, name, affils, corresponding, email, orcid, equal, credit_roles
    (1, "Xu Hu", "1", "no", "", "",
     "no",
     "data curation; formal analysis; investigation; methodology; software; visualization; "
     "writing - original draft"),
    (2, "Yanmei Tao", "1", "yes", "ytao@seu.edu.cn", "0000-0002-4456-5447",
     "no",
     "conceptualization; funding acquisition; project administration; supervision; "
     "writing - review & editing"),
]

FUNDING = ("This work was supported by the Ministry of Science and Technology of the People's "
           "Republic of China (2021ZD0201700 to Y.T.) and by the National Natural Science "
           "Foundation of China (32170956, 31371075 and 31871030 to Y.T.).")

ACK = "Not applicable."


def write_tsv(path: pathlib.Path, header: list[str], rows: list[list[str]]) -> None:
    lines = ["\t".join(header)]
    lines += ["\t".join(r) for r in rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {path.name}: {len(rows)} row(s)")


def main() -> None:
    write_tsv(DATA / "submission_affiliations.tsv", ["number", "affiliation"],
              [["1", AFFILIATION_1]])

    write_tsv(DATA / "submission_authors.tsv",
              ["author_order", "name", "affiliation_numbers", "corresponding", "email",
               "orcid", "equal_contribution", "credit_roles"],
              [[str(o), n, a, c, e, r, q, cr] for (o, n, a, c, e, r, q, cr) in AUTHORS])

    info_path = DATA / "submission_info.tsv"
    rows = []
    for line in info_path.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        key, value, note = (line.split("\t") + ["", ""])[:3]
        if key == "funding":
            value = FUNDING
        elif key == "acknowledgements":
            value = ACK
        rows.append([key, value, note])
    info_path.write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
    print(f"wrote submission_info.tsv: {len(rows)} row(s); funding + acknowledgements set")


if __name__ == "__main__":
    main()
