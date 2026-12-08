"""Small helpers shared by zert.py, qm.py and vertrieb.py (K&V, company 02)."""
import os
import tempfile

import docs
from docs import mm, colors, safe

from .base import KV, kv_logo


def scan_bytes(pdf, seed, when=None):
    """A clean PDF (bytes) turned into a scanned PDF (bytes), deterministic per seed."""
    with tempfile.TemporaryDirectory() as td:
        a, b = os.path.join(td, "a.pdf"), os.path.join(td, "b.pdf")
        with open(a, "wb") as f:
            f.write(pdf)
        docs.scan(a, b, seed, when=when)
        with open(b, "rb") as f:
            return f.read()


def save(path, data):
    docs.write_bytes(path, data)
    return path


def letterhead(name, lines, color="#333333", logo_text=None, right=None):
    """on_page callback for a third party's letterhead: name block top left, contact lines top right, rule below."""
    def _p(c, doc):
        W, H = doc.pagesize
        c.saveState()
        x = 18 * mm
        if logo_text:
            c.setFillColor(colors.HexColor(color))
            c.rect(x, H - 25 * mm, 11 * mm, 11 * mm, stroke=0, fill=1)
            c.setFillColor(colors.white)
            c.setFont("Helvetica-Bold", 8)
            c.drawCentredString(x + 5.5 * mm, H - 20.8 * mm, safe(logo_text))
            x += 14 * mm
        c.setFillColor(colors.HexColor(color))
        c.setFont("Helvetica-Bold", 12)
        c.drawString(x, H - 19 * mm, safe(name))
        c.setFont("Helvetica", 7)
        c.setFillColor(colors.HexColor("#444444"))
        for i, t in enumerate(lines):
            c.drawRightString(W - 18 * mm, H - 14 * mm - i * 3.2 * mm, safe(t))
        if right:
            c.setFont("Helvetica-Bold", 8)
            c.drawString(x, H - 23.5 * mm, safe(right))
        c.setStrokeColor(colors.HexColor(color))
        c.setLineWidth(0.8)
        c.line(18 * mm, H - 28 * mm, W - 18 * mm, H - 28 * mm)
        c.restoreState()
    return _p


def kv_small_head(title, sub=""):
    """Internal K&V form header (QM forms, calculations): logo left, form title right, thin footer."""
    def _p(c, doc):
        W, H = doc.pagesize
        kv_logo(c, 15 * mm, H - 24 * mm, 0.8)
        c.saveState()
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(colors.HexColor("#123B6D"))
        c.drawRightString(W - 15 * mm, H - 15 * mm, safe(title))
        if sub:
            c.setFont("Helvetica", 7)
            c.setFillColor(colors.HexColor("#444444"))
            c.drawRightString(W - 15 * mm, H - 19 * mm, safe(sub))
        c.setStrokeColor(colors.HexColor("#123B6D"))
        c.setLineWidth(0.6)
        c.line(15 * mm, H - 26 * mm, W - 15 * mm, H - 26 * mm)
        c.setFont("Helvetica", 6)
        c.setFillColor(colors.HexColor("#555555"))
        c.drawString(15 * mm, 11 * mm, safe(f"{KV['name']} · {KV['street']} · {KV['plz']} {KV['city']} · {KV['web']}"))
        c.restoreState()
    return _p
