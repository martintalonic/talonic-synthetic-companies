"""Shared layout helpers for contracts and purchasing documents (TTF fonts, so names like Hněvkovského keep their letters)."""
import os
import re
import tempfile
from functools import lru_cache
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_RIGHT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

import docs

FONT_DIRS = ["/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/truetype/liberation"]
FAMILIES = {
    "LibSerif": ("LiberationSerif-Regular.ttf", "LiberationSerif-Bold.ttf", "LiberationSerif-Italic.ttf"),
    "LibSans": ("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf", "LiberationSans-Italic.ttf"),
    "DejaVu": ("DejaVuSans.ttf", "DejaVuSans-Bold.ttf", None),
    "DejaVuSerif": ("DejaVuSerif.ttf", "DejaVuSerif-Bold.ttf", None),
}


def _find(fn):
    for d in FONT_DIRS:
        p = os.path.join(d, fn)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(fn)


@lru_cache(None)
def font(fam):
    reg, bold, it = FAMILIES[fam]
    pdfmetrics.registerFont(TTFont(fam, _find(reg)))
    pdfmetrics.registerFont(TTFont(fam + "-B", _find(bold)))
    if it:
        pdfmetrics.registerFont(TTFont(fam + "-I", _find(it)))
    from reportlab.lib.fonts import addMapping
    addMapping(fam, 0, 0, fam)
    addMapping(fam, 1, 0, fam + "-B")
    addMapping(fam, 0, 1, fam + "-I" if it else fam)
    addMapping(fam, 1, 1, fam + "-B")
    return fam


@lru_cache(None)
def styles(fam="LibSerif", base=9.6):
    f = font(fam)
    b = f + "-B"
    mk = lambda n, **k: ParagraphStyle(n + fam + str(base), fontName=k.pop("fn", f), fontSize=k.pop("fs", base),
                                       leading=k.pop("ld", base * 1.36), **k)
    return {
        "n": mk("n"), "j": mk("j", alignment=TA_JUSTIFY, spaceAfter=3.2),
        "b": mk("b", fn=b), "s": mk("s", fs=base - 1.6, ld=(base - 1.6) * 1.3),
        "xs": mk("xs", fs=base - 2.6, ld=(base - 2.6) * 1.3, textColor=colors.HexColor("#555555")),
        "r": mk("r", alignment=TA_RIGHT), "rb": mk("rb", fn=b, alignment=TA_RIGHT),
        "c": mk("c", alignment=TA_CENTER), "cb": mk("cb", fn=b, alignment=TA_CENTER),
        "title": mk("t", fn=b, fs=base + 6.5, ld=(base + 6.5) * 1.25, alignment=TA_CENTER, spaceAfter=3),
        "sub": mk("sub", fs=base + 0.6, alignment=TA_CENTER, spaceAfter=2),
        "h": mk("h", fn=b, fs=base + 1.0, ld=(base + 1.0) * 1.3, spaceBefore=7, spaceAfter=2.5, keepWithNext=1),
        "h2": mk("h2", fn=b, fs=base + 3, ld=(base + 3) * 1.3, spaceBefore=4, spaceAfter=4, keepWithNext=1),
        "ind": mk("ind", alignment=TA_JUSTIFY, leftIndent=7 * mm, firstLineIndent=-7 * mm, spaceAfter=2.6),
        "ind2": mk("ind2", alignment=TA_JUSTIFY, leftIndent=13 * mm, firstLineIndent=-6 * mm, spaceAfter=2),
        "_f": f, "_b": b,
    }


_DECL = [(r"\bdes Kundes\b", "des Kunden"), (r"\b(dem|den) Kunde\b", r"\1 Kunden"), (r"\bKundeen\b", "Kunden"),
         (r"\bdes Lieferants\b", "des Lieferanten"), (r"\b(dem|den) Lieferant\b", r"\1 Lieferanten")]


def de_fix(text):
    """German declension of the role nouns that templates fill in (der Kunde / des Kunden ...)."""
    for a, b in _DECL:
        text = re.sub(a, b, text)
    return text


def para(text, st):
    """Plain text paragraph (escaped). Supports **bold** fragments."""
    t = escape(de_fix(str(text))).replace("\n", "<br/>")
    parts = t.split("**")
    t = "".join(f"<b>{p}</b>" if i % 2 else p for i, p in enumerate(parts))
    return Paragraph(t, st)


def tbl(rows, widths, S, header=True, right=(), fs=8, bold_rows=(), grid=True, pad=2.2, header_bg="#E6E6E6", span=()):
    n = ParagraphStyle("tn" + S["_f"] + str(fs), fontName=S["_f"], fontSize=fs, leading=fs * 1.22)
    r = ParagraphStyle("tr" + S["_f"] + str(fs), parent=n, alignment=TA_RIGHT)
    b = ParagraphStyle("tb" + S["_f"] + str(fs), parent=n, fontName=S["_b"])
    br = ParagraphStyle("tbr" + S["_f"] + str(fs), parent=b, alignment=TA_RIGHT)
    data = []
    for i, row in enumerate(rows):
        bold = (header and i == 0) or i in bold_rows
        out = []
        for j, v in enumerate(row):
            if hasattr(v, "wrap") or isinstance(v, list):
                out.append(v)
            else:
                st = (br if j in right else b) if bold else (r if j in right else n)
                out.append(Paragraph(escape("" if v is None else str(v)).replace("\n", "<br/>"), st))
        data.append(out)
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    cmds = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), pad),
            ("RIGHTPADDING", (0, 0), (-1, -1), pad), ("TOPPADDING", (0, 0), (-1, -1), pad * 0.6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), pad * 0.8)]
    if grid:
        cmds.append(("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#8C8C8C")))
    if header and header_bg:
        cmds.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(header_bg)))
    for sp in span:
        cmds.append(("SPAN",) + tuple(sp))
    t.setStyle(TableStyle(cmds))
    return t


def pdf_bytes(story, scan_seed=None, when=None, **kw):
    """Build a PDF (optionally turned into a paper scan) and return its bytes and page count."""
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "x.pdf")
        docs.build_pdf(p, story, **kw)
        if scan_seed is not None:
            p2 = os.path.join(td, "s.pdf")
            docs.scan(p, p2, scan_seed, when=when, dpi=105)
            p = p2
        data = open(p, "rb").read()
    return data, page_count(data)


def page_count(data):
    import re
    m = re.findall(rb"/Type\s*/Pages\b[^>]*?/Count\s+(\d+)", data)
    if m:
        return max(int(x) for x in m)
    return len(re.findall(rb"/Type\s*/Page\b", data))


def sp(h=3):
    return Spacer(1, h * mm)
