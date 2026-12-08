"""Canvas helpers for fiscal documents (DANFE, DANFSe): framed cells with a small label and a value."""
from reportlab.graphics import renderPDF
from reportlab.graphics.barcode import code128
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

from .base import D

W, H = A4
LM = 8 * mm
RM = W - 8 * mm
CW = RM - LM


def new(path, title, author, creator):
    D.ensure_dir(path)
    c = canvas.Canvas(path, pagesize=A4, invariant=1)
    c.setTitle(D.safe(title))
    c.setAuthor(D.safe(author))
    c.setCreator(D.safe(creator))
    c.setProducer(D.safe(creator))
    return c


def txt(c, x, y, s, size=7, bold=False, right=False, center=False, color=None, font=None):
    c.setFont(font or ("Helvetica-Bold" if bold else "Helvetica"), size)
    if color:
        c.setFillColor(colors.HexColor(color))
    s = D.safe(s)
    if right:
        c.drawRightString(x, y, s)
    elif center:
        c.drawCentredString(x, y, s)
    else:
        c.drawString(x, y, s)
    if color:
        c.setFillColor(colors.black)


def wrap(c, x, y, s, width, size=7, leading=None, bold=False, maxlines=None):
    font = "Helvetica-Bold" if bold else "Helvetica"
    leading = leading or size * 1.22
    lines = []
    for para in D.safe(s).split("\n"):
        lines += simpleSplit(para, font, size, width) or [""]
    if maxlines:
        lines = lines[:maxlines]
    c.setFont(font, size)
    for i, ln in enumerate(lines):
        c.drawString(x, y - i * leading, ln)
    return y - len(lines) * leading


def cell(c, x, y, w, h, label, value, size=7.5, bold=False, right=False, lsize=5.2, center=False):
    """A framed cell whose top-left corner is (x, y)."""
    c.setLineWidth(0.5)
    c.rect(x, y - h, w, h)
    txt(c, x + 1.3, y - lsize - 1.1, label.upper(), size=lsize)
    if value is None:
        return
    vy = y - h + 2.2 if h < 10 * mm else y - lsize - size - 2.5
    if right:
        txt(c, x + w - 1.6, vy, value, size=size, bold=bold, right=True)
    elif center:
        txt(c, x + w / 2, vy, value, size=size, bold=bold, center=True)
    else:
        txt(c, x + 1.6, vy, value, size=size, bold=bold)


def row(c, y, h, cells, x0=LM, width=CW, size=7.5):
    """cells: [(label, value, frac[, opts])]. Fractions add up to 1. Returns the y below the row."""
    x = x0
    for k in cells:
        label, value, frac = k[0], k[1], k[2]
        opts = k[3] if len(k) > 3 else {}
        w = width * frac
        cell(c, x, y, w, h, label, value, size=opts.get("size", size), bold=opts.get("bold", False),
             right=opts.get("right", False), center=opts.get("center", False))
        x += w
    return y - h


def band(c, y, title, h=4.2 * mm, fill="#E6E6E6"):
    c.setFillColor(colors.HexColor(fill))
    c.rect(LM, y - h, CW, h, fill=1, stroke=1)
    c.setFillColor(colors.black)
    txt(c, LM + 1.5, y - h + 1.3 * mm, title, size=6.8, bold=True)
    return y - h


def barcode(c, x, y, value, width=85 * mm, height=10 * mm):
    b = code128.Code128(value, barHeight=height, barWidth=0.62)
    scale = width / b.width
    c.saveState()
    c.translate(x, y)
    c.scale(scale, 1)
    b.drawOn(c, 0, 0)
    c.restoreState()


def qr(c, x, y, data, size=26 * mm):
    d = D.qr(data, size)
    renderPDF.draw(d, c, x, y)


def footer(c, note=D.SYNTH_NOTE):
    c.setFont("Helvetica", 5.5)
    c.setFillColor(colors.HexColor("#9A9A9A"))
    c.drawString(LM, 4 * mm, note)
    c.setFillColor(colors.black)


def chave_fmt(ch, group=4):
    return " ".join(ch[i:i + group] for i in range(0, len(ch), group))
