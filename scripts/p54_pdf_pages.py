# -*- coding: utf-8 -*-
"""p54: inspect the built review PDF page by page (first line, size, image count)."""
import sys

import pymupdf

PDF = sys.argv[1] if len(sys.argv) > 1 else "dist/manuscript_review.pdf"
doc = pymupdf.open(PDF)
for i, page in enumerate(doc, 1):
    txt = page.get_text().strip().splitlines()
    head = (txt[0][:78] if txt else "(no text)")
    kind = "LANDSCAPE" if page.rect.width > page.rect.height else "portrait "
    print("%2d %s %3d imgs  %5d chars  %s" % (
        i, kind, len(page.get_images(full=True)), len(page.get_text()), head))
print("total pages:", doc.page_count)
