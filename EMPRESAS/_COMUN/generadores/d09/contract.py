"""A plain renderer for agreements, minutes and memos: numbered clauses, signature blocks, optional scan."""
import datetime as dt
import os
import tempfile

from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Spacer, Table, TableStyle, KeepTogether, PageBreak

from .base import D, R

SC = D.styles(10.8, "Times")
SC["j"] = ParagraphStyle("cj9", parent=SC["j"], alignment=TA_JUSTIFY, leading=15.2, spaceAfter=5.5)
SC["cl"] = ParagraphStyle("cl9", parent=SC["j"], fontName="Times-Bold", spaceBefore=9, spaceAfter=3, keepWithNext=1)
SC["tit"] = ParagraphStyle("tit9", parent=SC["j"], fontName="Times-Bold", fontSize=14, leading=18, alignment=TA_CENTER)
SC["sub"] = ParagraphStyle("sub9", parent=SC["j"], alignment=TA_CENTER, spaceAfter=10)
SC["li"] = ParagraphStyle("li9", parent=SC["j"], leftIndent=8 * D.mm, firstLineIndent=-5 * D.mm, spaceAfter=2)


def render(path, title, subtitle, parties, clauses, signers, *, place_date, author, scan=None, annex=None, sig_title="",
           page_fmt="Page {p} of {n}", when=None, intro=None):
    """clauses: list of (heading, [paragraphs]) ; a paragraph starting with '- ' is a list item.
    signers: list of (company, name, title, signed: bool). annex: list of flowables appended after a page break."""
    st = [D.P(title, SC["tit"], SC), D.P(subtitle, SC["sub"], SC)]
    if parties:
        for p in parties:
            st.append(D.P(p, "j", SC))
        st.append(Spacer(1, 4))
    for t in intro or []:
        st.append(D.P(t, "j", SC))
    for i, (h, paras) in enumerate(clauses, 1):
        st.append(D.P(f"{i}. {h}" if h and not h[0].isdigit() and not h.startswith("§") else h, "cl", SC))
        for t in paras:
            if isinstance(t, str):
                st.append(D.P(("•  " + t[2:]) if t.startswith("- ") else t, "li" if t.startswith("- ") else "j", SC))
            else:
                st.append(t)
    st.append(Spacer(1, 8))
    if place_date:
        st.append(D.P(place_date, "j", SC))
    if sig_title:
        st.append(D.P(sig_title, "j", SC))
    cells = []
    for co, name, tit, signed in signers:
        blk = [D.P(co, "b", SC), Spacer(1, 2),
               D.Signature(f"{name}{title}", w=48 * D.mm, h_=12 * D.mm) if signed else Spacer(1, 12 * D.mm),
               D.P("_______________________________", "n", SC), D.P(name, "n", SC), D.P(tit, "s", SC)]
        cells.append(blk)
    rows = [cells[i:i + 2] for i in range(0, len(cells), 2)]
    for r in rows:
        if len(r) == 1:
            r.append("")
        t = Table([r], colWidths=[85 * D.mm, 85 * D.mm])
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
        st.append(KeepTogether([t, Spacer(1, 6)]))
    if annex:
        st.append(PageBreak())
        st += annex
    if scan:
        with tempfile.TemporaryDirectory() as td:
            clean = os.path.join(td, "c.pdf")
            D.build_pdf(clean, st, title=title, author=author, page_numbers=page_fmt, margins=(25, 25, 25, 25))
            D.scan(clean, path, seed=scan, when=when)
    else:
        D.build_pdf(path, st, title=title, author=author, page_numbers=page_fmt, margins=(25, 25, 25, 25), creator="Microsoft Word")
    return path
