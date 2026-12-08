"""Serra do Ipê letterhead for its own documents (BMs, contracts, reports) and simple styles."""
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm

from .base import D, RAZAO, CNPJ, IM, TEL, DOMAIN, EMP

GREEN = "#2F5D3A"
OCHRE = "#C28E2B"


def logo(c, x, y, s=1.0):
    """A small ipê tree: trunk and a yellow crown, plus the name."""
    c.saveState()
    c.setFillColor(colors.HexColor(OCHRE))
    for dx, dy, r in [(0, 9, 4.2), (-4, 6.5, 3.4), (4, 6.5, 3.4), (-2.2, 11.5, 3), (2.4, 11.6, 3)]:
        c.circle(x + dx * s, y + dy * s, r * s, stroke=0, fill=1)
    c.setStrokeColor(colors.HexColor("#5A3E1B"))
    c.setLineWidth(1.4 * s)
    c.line(x, y, x, y + 7 * s)
    c.line(x, y + 4 * s, x - 2.5 * s, y + 6.5 * s)
    c.line(x, y + 4.5 * s, x + 2.5 * s, y + 6.8 * s)
    c.setFillColor(colors.HexColor(GREEN))
    c.setFont("Helvetica-Bold", 12 * s)
    c.drawString(x + 8 * s, y + 7 * s, "SERRA DO IPÊ")
    c.setFont("Helvetica", 6.5 * s)
    c.drawString(x + 8 * s, y + 1.5 * s, "CONSTRUTORA")
    c.restoreState()


def on_page_factory(title_right="", land=False):
    size = landscape(A4) if land else A4

    def on_page(c, doc):
        w, h = size
        logo(c, 18 * mm, h - 17 * mm)
        c.setFont("Helvetica", 6.5)
        c.setFillColor(colors.HexColor("#444444"))
        c.drawRightString(w - 15 * mm, h - 9 * mm, D.safe(RAZAO + " - CNPJ " + CNPJ))
        c.drawRightString(w - 15 * mm, h - 12.5 * mm, D.safe(f"{EMP['endereco']} - Belo Horizonte/MG - CEP {EMP['cep']}"))
        c.drawRightString(w - 15 * mm, h - 16 * mm, D.safe(f"{TEL} - www.{DOMAIN}"))
        if title_right:
            c.setFont("Helvetica-Bold", 7)
            c.drawRightString(w - 15 * mm, h - 20 * mm, D.safe(title_right))
        c.setStrokeColor(colors.HexColor(GREEN))
        c.setLineWidth(1.2)
        c.line(15 * mm, h - 22 * mm, w - 15 * mm, h - 22 * mm)
        c.setFillColor(colors.black)
    return on_page
