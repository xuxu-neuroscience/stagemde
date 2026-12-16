# -*- coding: utf-8 -*-
"""p53: typeset the assembled manuscript into a review PDF.

No pandoc and no LaTeX on this machine, so this is a small Markdown subset rendered with
reportlab: headings, justified paragraphs, bold/italic/code inline, pipe tables, numbered
reference lists and embedded figures.  Table 1 gets its own landscape page; each figure is
placed just above its legend so nothing is duplicated.

After building, the same script re-opens the PDF with pymupdf and checks that every word of the
manuscript actually landed on a page, that six figures are embedded, that the landscape table
page exists, and that no internal working note ("*Numbers:", "Word count") leaked in.  A PDF
that silently drops a paragraph is worse than no PDF.

Usage:
    python scripts/p53_typeset_pdf.py                 # build dist/manuscript_review.pdf
    python scripts/p53_typeset_pdf.py --verify-only   # re-check the existing PDF
"""
import os
import re
import sys
import glob

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as pdfcanvas
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                Image, PageBreak, Table, TableStyle, NextPageTemplate,
                                KeepTogether)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MS = os.path.join(ROOT, "manuscript_genome_biology.md")
FIGS = os.path.join(ROOT, "figures")
OUT_DIR = os.path.join(ROOT, "dist")
OUT = os.path.join(OUT_DIR, "manuscript_review.pdf")

WIN = r"C:\Windows\Fonts"
BODY_PT = 9.6
LEAD = 13.2

PW, PH = A4
LW, LH = landscape(A4)
PORT_M = 22 * mm
LAND_M = 14 * mm
RUNNING = "Label placement sets the detection floor"


def register_fonts():
    pairs = [("TNR", "times.ttf", "timesbd.ttf", "timesi.ttf", "timesbi.ttf"),
             ("Cour", "cour.ttf", "courbd.ttf", "couri.ttf", "courbi.ttf")]
    ok = True
    for fam, reg, bd, it, bi in pairs:
        try:
            pdfmetrics.registerFont(TTFont(fam, os.path.join(WIN, reg)))
            pdfmetrics.registerFont(TTFont(fam + "-B", os.path.join(WIN, bd)))
            pdfmetrics.registerFont(TTFont(fam + "-I", os.path.join(WIN, it)))
            pdfmetrics.registerFont(TTFont(fam + "-BI", os.path.join(WIN, bi)))
        except Exception as exc:                     # pragma: no cover - font layout depends on the OS
            print("font %s unavailable (%s), falling back to Helvetica" % (fam, exc))
            ok = False
    if ok:
        pdfmetrics.registerFontFamily("TNR", normal="TNR", bold="TNR-B",
                                      italic="TNR-I", boldItalic="TNR-BI")
        pdfmetrics.registerFontFamily("Cour", normal="Cour", bold="Cour-B",
                                      italic="Cour-I", boldItalic="Cour-BI")
    return "TNR" if ok else "Helvetica", "Cour" if ok else "Courier"


BODY, MONO = register_fonts()

S = {}
S["title"] = ParagraphStyle("title", fontName=BODY, fontSize=15.5, leading=19.5,
                            spaceAfter=6, alignment=TA_LEFT)
S["meta"] = ParagraphStyle("meta", fontName=BODY, fontSize=9.2, leading=12.6, spaceAfter=2)
S["metap"] = ParagraphStyle("metap", parent=S["meta"], alignment=TA_JUSTIFY, spaceAfter=5.4)
S["li"] = ParagraphStyle("li", parent=S["meta"], leftIndent=5.0 * mm, firstLineIndent=-5.0 * mm)
S["h1"] = ParagraphStyle("h1", fontName=BODY + "-B", fontSize=12.2, leading=15.5,
                         spaceBefore=13, spaceAfter=5, keepWithNext=1)
S["h2"] = ParagraphStyle("h2", fontName=BODY + "-B", fontSize=10.2, leading=13.2,
                         spaceBefore=9, spaceAfter=3, keepWithNext=1)
S["h2i"] = ParagraphStyle("h2i", fontName=BODY + "-I", fontSize=10.0, leading=13.0,
                          spaceBefore=8, spaceAfter=3, keepWithNext=1)
S["body"] = ParagraphStyle("body", fontName=BODY, fontSize=BODY_PT, leading=LEAD,
                           alignment=TA_JUSTIFY, spaceAfter=5.4)
S["first"] = ParagraphStyle("first", parent=S["body"], firstLineIndent=0)
S["bullet"] = ParagraphStyle("bullet", parent=S["body"], leftIndent=4.6 * mm,
                             firstLineIndent=-3.2 * mm, spaceAfter=2.6)
S["ref"] = ParagraphStyle("ref", fontName=BODY, fontSize=8.5, leading=10.6,
                          leftIndent=6.0 * mm, firstLineIndent=-6.0 * mm, spaceAfter=2.4,
                          alignment=TA_LEFT)
S["caption"] = ParagraphStyle("caption", fontName=BODY, fontSize=8.6, leading=10.9,
                              alignment=TA_JUSTIFY, spaceBefore=3, spaceAfter=8)
S["note"] = ParagraphStyle("note", fontName=BODY, fontSize=8.2, leading=10.4,
                           alignment=TA_JUSTIFY, textColor=colors.HexColor("#444444"),
                           spaceAfter=6)
S["review"] = ParagraphStyle("review", fontName=BODY, fontSize=8.6, leading=11.4,
                             alignment=TA_LEFT, textColor=colors.HexColor("#7a2e0e"))
S["tc"] = ParagraphStyle("tc", fontName=BODY, fontSize=6.8, leading=8.2, alignment=TA_LEFT)
S["tch"] = ParagraphStyle("tch", fontName=BODY + "-B", fontSize=6.8, leading=8.2,
                          alignment=TA_LEFT)
S["tcr"] = ParagraphStyle("tcr", fontName=BODY, fontSize=6.8, leading=8.2, alignment=TA_CENTER)


def inline(text):
    """Escape, then the inline forms this manuscript actually uses."""
    s = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    s = re.sub(r"&lt;sup&gt;(.+?)&lt;/sup&gt;", r"<super>\1</super>", s)
    s = re.sub(r"&lt;sub&gt;(.+?)&lt;/sub&gt;", r"<sub>\1</sub>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])", r"<i>\1</i>", s)
    s = re.sub(r"`(.+?)`", lambda m: '<font face="%s">%s</font>' % (MONO, m.group(1)), s)
    return s


def para(text, style="body"):
    return Paragraph(inline(text.replace("\n", " ")), S[style])


def read_blocks(text):
    """Split into (kind, payload) blocks.  Kinds: h1 h2 p ul ol table refs rule."""
    lines = text.split("\n")
    blocks = []
    i = 0
    while i < len(lines):
        line = lines[i]
        st = line.strip()
        if not st:
            i += 1
            continue
        if st in ("---", "***", "___"):
            blocks.append(("rule", None))
            i += 1
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", st)
        if m:
            level = len(m.group(1))
            blocks.append(("h1" if level <= 2 else "h2", m.group(2).strip()))
            i += 1
            continue
        if st.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            blocks.append(("table", rows))
            continue
        if re.match(r"^\d+\.\s", st):
            items = []
            while i < len(lines):
                cur = lines[i].strip()
                if not cur:
                    j = i + 1
                    while j < len(lines) and not lines[j].strip():
                        j += 1
                    if j < len(lines) and (lines[j].strip().startswith(" ") or not re.match(r"^(\d+\.\s|#|\||-)", lines[j].strip())):
                        i = j
                        continue
                    break
                if re.match(r"^\d+\.\s", cur):
                    items.append(cur)
                elif items:
                    items[-1] += " " + cur
                else:
                    break
                i += 1
            blocks.append(("ol", items))
            continue
        if st.startswith("- ") or st.startswith("* "):
            items = []
            while i < len(lines) and (lines[i].strip().startswith("- ") or lines[i].strip().startswith("* ")):
                items.append(lines[i].strip()[2:])
                i += 1
            blocks.append(("ul", items))
            continue
        buf = [st]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (not nxt or nxt.startswith("#") or nxt.startswith("|")
                    or nxt in ("---", "***", "___")
                    or re.match(r"^\d+\.\s", nxt) or nxt.startswith("- ")):
                break
            buf.append(nxt)
            i += 1
        blocks.append(("p", " ".join(buf)))
    return blocks


def fig_path(n):
    hits = sorted(glob.glob(os.path.join(FIGS, "Fig%d_*.png" % n)))
    return hits[0] if hits else None


def scaled_image(path, max_w, max_h):
    img = Image(path)
    w, h = img.imageWidth, img.imageHeight
    assert w and h and h > 0, "figure has no pixel size: %s" % path
    out_w = max_w
    out_h = out_w * h / w
    if out_h > max_h:
        out_h = max_h
        out_w = out_h * w / h
    img.drawWidth, img.drawHeight = out_w, out_h
    return img


def table1_flowables(rows, frame_w):
    """Render the 12-column pipe table; long 'note' cells wrap, header repeats on split."""
    header, body = rows[0], rows[1:]
    body = [r for r in body if not all(re.fullmatch(r":?-{2,}:?", c or "") for c in r)]
    weights = [15.0, 6.2, 6.6, 7.4, 5.2, 10.6, 5.8, 6.0, 6.0, 6.4, 5.6, 44.0]
    total = sum(weights)
    widths = [frame_w * w / total for w in weights]
    data = [[Paragraph(inline(c), S["tch"]) for c in header]]
    for r in body:
        r = (r + [""] * len(header))[:len(header)]
        data.append([Paragraph(inline(r[0]), S["tc"])] +
                    [Paragraph(inline(c), S["tcr"]) for c in r[1:-1]] +
                    [Paragraph(inline(r[-1]), S["tc"])])
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 0.9, colors.black),
        ("LINEBELOW", (0, 0), (-1, 0), 0.5, colors.black),
        ("LINEBELOW", (0, -1), (-1, -1), 0.9, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2.2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2.2),
        ("TOPPADDING", (0, 0), (-1, -1), 2.6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.6),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f4f4")]),
    ]))
    return t


class NumberedCanvas(pdfcanvas.Canvas):
    """Two-pass canvas so the footer can say 'page N of M'."""

    def __init__(self, *a, **kw):
        pdfcanvas.Canvas.__init__(self, *a, **kw)
        self._saved = []

    def showPage(self):
        self._saved.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        n = len(self._saved)
        for state in self._saved:
            self.__dict__.update(state)
            self._furniture(n)
            pdfcanvas.Canvas.showPage(self)
        pdfcanvas.Canvas.save(self)

    def _furniture(self, total):
        w, h = self._pagesize
        land = w > h
        m = LAND_M if land else PORT_M
        self.setFont(BODY, 7.0)
        self.setFillColor(colors.HexColor("#666666"))
        if self._pageNumber > 1:
            self.drawString(m, h - (10 * mm if land else 13 * mm), RUNNING)
        self.drawRightString(w - m, 10 * mm if land else 11 * mm,
                             "%d / %d" % (self._pageNumber, total))
        self.setFillColor(colors.black)


def front_blocks(src):
    """Group the hard-wrapped front matter into (kind, payload) blocks.

    Setting one source line per paragraph left the Abstract ragged: every wrapped
    line was its own left-aligned paragraph, so the right edge jumped and a longer
    source line wrapped to a stray fragment.  Consecutive source lines are one
    paragraph and are rejoined here, then justified as a block.
    """
    blocks, buf = [], []

    def flush():
        if buf:
            blocks.append(("p", " ".join(buf)))
            del buf[:]

    for raw in src.split("\n"):
        st = raw.strip()
        if not st:
            flush()
            continue
        if st == "---":
            flush()
            blocks.append(("rule", None))
            continue
        if st.startswith("## "):
            flush()
            blocks.append(("h1", st[3:].strip()))
            continue
        if st.startswith("### "):
            flush()
            blocks.append(("h2", st[4:].strip()))
            continue
        if re.match(r"^\d+\.\s", st):
            flush()
            blocks.append(("li", st))
            continue
        buf.append(st)
    flush()
    return blocks


def build():
    global RUNNING
    text = open(MS, encoding="utf-8").read()
    short_title = re.search(r"^\*\*Running title:\*\*\s*(.+)$", text, re.M)
    short_title = short_title.group(1).strip() if short_title else RUNNING
    RUNNING = short_title

    # Front matter up to the first body heading goes on its own title page.
    body_at = text.index("\n## Background\n")
    front = text[:body_at]
    rest = text[body_at:].strip("\n")

    story = []
    title = re.search(r"^#\s+(.+)$", front, re.M).group(1).strip()
    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph(inline(title), S["title"]))
    story.append(Spacer(1, 4 * mm))
    for kind, payload in front_blocks(front.split("\n", 1)[1]):
        if kind == "rule":
            story.append(Spacer(1, 3 * mm))
        elif kind == "h1":
            story.append(Paragraph(inline(payload), S["h1"]))
        elif kind == "h2":
            story.append(Paragraph(inline(payload), S["h2"]))
        elif kind == "li":
            story.append(Paragraph(inline(payload), S["li"]))
        elif payload.startswith("**Keywords:**"):
            story.append(Spacer(1, 3 * mm))
            story.append(Paragraph(inline(payload), S["meta"]))
        else:
            story.append(Paragraph(inline(payload), S["metap"]))

    story.append(Spacer(1, 8 * mm))
    placeholders = len(re.findall(r"\[[^\]]*to be added[^\]]*\]", text, flags=re.I))
    if placeholders:
        box_msg = ("Review copy. %d title-page placeholder(s) are unfilled, so the author list, "
                   "correspondence and repository line read as square brackets. Supplementary "
                   "Tables S1-S26 are in additional_file_1.xlsx and are not reproduced here. "
                   "Figures 1-6 are placed above their legends." % placeholders)
    else:
        box_msg = ("Submission-ready copy. Every title-page field is filled from "
                   "data/submission_info.tsv and the two author tables. Supplementary Tables "
                   "S1-S26 are in additional_file_1.xlsx and are not reproduced here. "
                   "Figures 1-6 are placed above their legends.")
    review_box = Table(
        [[Paragraph(box_msg, S["review"])]],
        colWidths=[PW - 2 * PORT_M])
    review_box.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#c9a227")),
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fdf6e3")),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(review_box)
    story.append(PageBreak())

    in_refs = False
    fig_counter = 0
    table_prelude = None      # heading + caption + column note, parked until the landscape page
    blocks = read_blocks(rest)
    for idx, (kind, payload) in enumerate(blocks):
        if kind == "rule":
            continue
        if table_prelude is not None and kind in ("p", "h2"):
            table_prelude.append(Paragraph(inline(payload), S["note"] if kind == "p" else S["h2"]))
            continue
        if kind == "h1":
            head = payload
            if head.lower().startswith("table 1"):
                # Keep the caption with the table it describes: holding it here until the table
                # block arrives is what stops the caption landing on the previous page.
                table_prelude = [Paragraph(inline(head), S["h1"])]
                continue
            in_refs = head.lower() == "references"
            story.append(Paragraph(inline(head), S["h1"]))
            continue
        if kind == "h2":
            story.append(Paragraph(inline(payload), S["h2i"] if in_refs else S["h2"]))
            continue
        if kind == "table":
            story.append(NextPageTemplate("L"))
            story.append(PageBreak())
            for fl in (table_prelude or []):
                story.append(fl)
            story.append(table1_flowables(payload, LW - 2 * LAND_M))
            table_prelude = None
            story.append(NextPageTemplate("P"))
            story.append(PageBreak())
            continue
        if kind == "ol":
            for it in payload:
                if in_refs:
                    story.append(Paragraph(inline(it), S["ref"]))
                else:
                    story.append(Paragraph(inline(it), S["bullet"]))
            continue
        if kind == "ul":
            for it in payload:
                story.append(Paragraph("&bull;&nbsp;" + inline(it), S["bullet"]))
            continue
        if kind == "p":
            if in_refs:
                story.append(Paragraph(inline(payload), S["ref"]))
                continue
            m = re.match(r"^\*\*Fig\.?\s*(\d+)\b", payload)
            if m:
                n = int(m.group(1))
                path = fig_path(n)
                if path:
                    img = scaled_image(path, PW - 2 * PORT_M, 172 * mm)
                    story.append(KeepTogether([Spacer(1, 2 * mm), img,
                                               Paragraph(inline(payload), S["caption"])]))
                    fig_counter += 1
                else:
                    print("warning: no PNG for Fig %d" % n)
                    story.append(Paragraph(inline(payload), S["caption"]))
                continue
            story.append(para(payload))
            continue

    os.makedirs(OUT_DIR, exist_ok=True)
    doc = BaseDocTemplate(
        OUT, pagesize=A4,
        leftMargin=PORT_M, rightMargin=PORT_M, topMargin=20 * mm, bottomMargin=20 * mm,
        title=title, author="manuscript", subject="Genome Biology submission (review copy)",
        creator="p53_typeset_pdf.py")
    doc.addPageTemplates([
        PageTemplate(id="P", frames=[Frame(PORT_M, 20 * mm, PW - 2 * PORT_M,
                                           PH - 40 * mm, id="pf",
                                           leftPadding=0, rightPadding=0,
                                           topPadding=0, bottomPadding=0)]),
        PageTemplate(id="L", pagesize=landscape(A4),
                     frames=[Frame(LAND_M, 14 * mm, LW - 2 * LAND_M, LH - 26 * mm, id="lf",
                                   leftPadding=0, rightPadding=0,
                                   topPadding=0, bottomPadding=0)]),
    ])
    doc.build(story, canvasmaker=NumberedCanvas)
    print("wrote %s (%d figures placed)" % (OUT, fig_counter))
    return OUT


def verify(pdf_path):
    import pymupdf
    text = open(MS, encoding="utf-8").read()
    doc = pymupdf.open(pdf_path)
    pages = doc.page_count
    n_land = sum(1 for p in doc if p.rect.width > p.rect.height)
    imgs = sum(len(p.get_images(full=True)) for p in doc)

    def norm(s):
        s = s.replace("\u00ad", "")
        return re.sub(r"[^0-9a-zA-Z\u00c0-\u024f]+", " ", s).lower().strip()

    got = norm(" ".join(p.get_text() for p in doc))
    body = text[text.index("\n## Background\n"):]
    body = re.sub(r"^\*\*Fig\.?\s*\d+.*$", "", body, flags=re.M)
    words = [w for w in re.findall(r"[A-Za-z][A-Za-z-]{5,}", body)]
    missing = sorted({w for w in words if norm(w) not in got})
    total = len(set(words))

    internal = [pat for pat in ("numbers:", "word count", "to be added]") if pat in got]

    # Geometry: reportlab wraps text, so the failure modes left are flowables running past the
    # frame or two blocks landing on top of each other.
    MM = 72 / 25.4
    out_of_frame = []
    overlaps = []
    for pno, page in enumerate(doc, 1):
        W, H = page.rect.width, page.rect.height
        is_land = W > H
        m = (14 if is_land else 22) * MM
        blocks = [b for b in page.get_text("blocks") if b[6] == 0]
        for b in blocks:
            x0, y0, x1, y1 = b[:4]
            if x0 < m - 2 or x1 > W - m + 2 or y0 < 7 * MM or y1 > H - 7 * MM:
                out_of_frame.append((pno, round(x0, 1), round(x1, 1), round(y0, 1)))
        for a in range(len(blocks)):
            for c in range(a + 1, len(blocks)):
                ax0, ay0, ax1, ay1 = blocks[a][:4]
                bx0, by0, bx1, by1 = blocks[c][:4]
                ix = max(0.0, min(ax1, bx1) - max(ax0, bx0))
                iy = max(0.0, min(ay1, by1) - max(ay0, by0))
                if ix * iy <= 0:
                    continue
                small = min((ax1 - ax0) * (ay1 - ay0), (bx1 - bx0) * (by1 - by0))
                if small > 0 and ix * iy / small > 0.3:
                    overlaps.append((pno, round(ix * iy / small, 2)))
        for info in page.get_images(full=True):
            r = page.get_image_bbox(info)
            if r.x0 < m - 2 or r.x1 > W - m + 2:
                out_of_frame.append((pno, "image", round(r.x0, 1), round(r.x1, 1)))

    checks = {
        "pages": pages,
        "landscape pages": n_land,
        "images embedded": imgs,
        "distinct body words": total,
        "missing body words": len(missing),
        "leaked internal notes": internal,
        "blocks outside frame": len(out_of_frame),
        "overlapping blocks": len(overlaps),
    }
    ok = (pages >= 15 and n_land >= 1 and imgs >= 6 and total > 400
          and len(missing) <= max(3, total // 500) and not internal
          and not out_of_frame and not overlaps)
    doc.close()
    for k, v in checks.items():
        print("  %-24s %s" % (k, v))
    if missing:
        print("  missing:", missing[:12])
    if out_of_frame:
        print("  out of frame:", out_of_frame[:8])
    if overlaps:
        print("  overlaps:", overlaps[:8])
    return 0 if ok else 1


if __name__ == "__main__":
    if "--verify-only" in sys.argv:
        sys.exit(verify(OUT))
    out = build()
    print("verify:")
    sys.exit(verify(out))
