"""Brote Sur - Propuestas y presupuestos.

Every proposal ties to propuestas.csv: line items are quantities x the tarifario of the proposal's year, one
item is the "flex" (usually hours) and the last line absorbs the rest (project management fee, or a discount for
web lump sums), so the total is exactly importe_neto. Decks look like Google Slides exports (16:9), documents like
Google Docs exports (A4, the agency's header template)."""
import datetime as dt
import os
from decimal import Decimal, ROUND_HALF_UP, ROUND_CEILING

from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT, TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Spacer, PageBreak, KeepTogether, Table, TableStyle, Paragraph, CondPageBreak
from xml.sax.saxutils import escape

from . import slides as SL
from .base import (D, DRIVE, PROP, CLI, PEOPLE, MESES, MESES_EN, R, dd, money, RAZON, CUIT, TEL, WEB, BANCO, CBU,
                   SWIFT)
from .sistemas import TARIFAS_2025

GREEN, INK, MUTED, LINE, SOFT = "#2F6B4F", "#1E2A24", "#6B6F6C", "#D5DAD6", "#EEF3EF"
PROP_BY_ID = {p["id"]: p for p in PROP}

# ------------------------------------------------------------------ tarifario
_KEYS = ["ab_basico", "ab_std", "ab_full", "reel", "pieza", "h_sr", "h_jr", "h_arte", "identidad", "pack", "concepto",
         "foto", "spot", "sitio", "landing", "memoria", "fee_pauta", "h_usd"]
TAR = {k: (srv, un, p) for k, (rub, srv, un, p) in zip(_KEYS, TARIFAS_2025)}
UNIT_ES = {"mes": "mes", "unidad": "unidad", "hora": "hora", "proyecto": "proyecto", "SKU": "SKU", "jornada": "jornada",
           "pieza": "pieza", "hora USD": "hora"}


def price(key, year):
    srv, un, p = TAR[key]
    if key == "h_usd":
        return Decimal(45 if year <= 2025 else 48)
    if year <= 2025:
        return Decimal(p)
    return (Decimal(p) * Decimal("1.32") / 10000).quantize(Decimal(1), ROUND_HALF_UP) * 10000


class It:
    """A proposal line. key: tarifario key (price from the year's tarifario) or unit_price for anything else."""

    def __init__(self, desc, qty, key=None, unit=None, detail=None, flex=False, tag=None, unit_price=None, step=1):
        self.desc, self.qty, self.key, self.detail, self.flex = desc, Decimal(str(qty)), key, detail, flex
        self.unit = unit or (UNIT_ES[TAR[key][1]] if key else "global")
        self.tag = tag or key or desc
        self.unit_price = None if unit_price is None else Decimal(str(unit_price))
        self.step = Decimal(str(step))
        self.price = None

    @property
    def amount(self):
        return self.qty * self.price

    def copy(self):
        n = It(self.desc, self.qty, self.key, self.unit, self.detail, self.flex, self.tag, self.unit_price, self.step)
        n.price = self.price
        return n


def fit(items, T, year, mode="mgmt", p0=None, adj_label="Dirección de proyecto y gestión de producción",
        adj_detail=None, seed=("fit",)):
    """Prices the items, sizes the flex item and returns (lines, adjustment_line). sum == T exactly."""
    T = Decimal(str(T))
    items = [i.copy() for i in items]
    for it in items:
        it.price = it.unit_price if it.unit_price is not None else price(it.key, year)
    flex = [i for i in items if i.flex]
    assert len(flex) <= 1
    fixed = sum((i.amount for i in items if not i.flex), Decimal(0))
    if p0 is None:
        p0 = Decimal(str(round(R("p0", *seed).uniform(0.10, 0.14), 3))) if mode == "mgmt" else \
            Decimal(str(round(R("b0", *seed).uniform(0.03, 0.08), 3)))
    p0 = Decimal(str(p0))
    if mode == "mgmt":
        if flex:
            f = flex[0]
            f.qty = ((T / (1 + p0) - fixed) / f.price / f.step).quantize(Decimal(1), ROUND_HALF_UP) * f.step
        S = sum((i.amount for i in items), Decimal(0))
        adj = T - S
        r = adj / S
        assert Decimal("0.08") <= r <= Decimal("0.18"), (seed, float(r), [(i.desc, i.qty) for i in items])
    elif mode == "bonif":
        if flex:
            f = flex[0]
            f.qty = ((T / (1 - p0) - fixed) / f.price / f.step).quantize(Decimal(1), ROUND_CEILING) * f.step
        S = sum((i.amount for i in items), Decimal(0))
        adj = T - S
        r = adj / S
        assert Decimal("-0.12") <= r <= 0, (seed, float(r))
    else:
        S = sum((i.amount for i in items), Decimal(0))
        adj = T - S
        assert adj == 0, (seed, adj)
    for i in items:
        assert i.qty > 0, (seed, i.desc, i.qty)
    a = None
    if adj:
        a = It(adj_label, 1, unit="global", detail=adj_detail, tag="__adj__", unit_price=adj)
        a.price = adj
    total = sum((i.amount for i in items), Decimal(0)) + (a.amount if a else 0)
    assert total == T, (seed, total, T)
    return items, a


def diff(old, new):
    """[(tag, desc, old_qty|None, new_qty|None, old_amount, new_amount)] for lines that changed."""
    lo, ln = old[0] + ([old[1]] if old[1] else []), new[0] + ([new[1]] if new[1] else [])
    mo, mn = {i.tag: i for i in lo}, {i.tag: i for i in ln}
    out = []
    for tag in list(mo) + [t for t in mn if t not in mo]:
        a, b = mo.get(tag), mn.get(tag)
        if a and b and a.qty == b.qty and a.amount == b.amount:
            continue
        out.append((tag, (b or a).desc, a, b))
    return out


# ------------------------------------------------------------------ formatting
def fq(q, lang="es"):
    q = Decimal(q)
    s = f"{q.normalize():f}" if q != q.to_integral() else str(int(q))
    return s.replace(".", ",") if lang == "es" else s


def fm(x, cur="ARS", lang="es", dec=None):
    x = Decimal(str(x))
    if dec is None:
        dec = 0 if x == x.to_integral() else 2
    neg = "-" if x < 0 else ""
    x = abs(x)
    if cur == "ARS":
        return f"{neg}$ " + D.num(x, dec)
    n = D.num_en(x, dec) if lang == "en" else D.num(x, dec)
    return f"{neg}{cur} {n}"


PLURAL_ES = {"hora": "horas", "jornada": "jornadas", "unidad": "unidades", "mes": "meses", "pieza": "piezas",
             "proyecto": "proyectos", "SKU": "SKU"}


def qty_unit(i, lang):
    if i.qty == 1:
        return f"1 {i.unit}"
    u = (i.unit + "s" if not i.unit.endswith("s") else i.unit) if lang == "en" else PLURAL_ES.get(i.unit, i.unit)
    return f"{fq(i.qty, lang)} {u}"


def fdate(d, lang="es"):
    d = dd(d) if isinstance(d, str) else d
    if lang == "en":
        return f"{MESES_EN[d.month - 1]} {d.day}, {d.year}"
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


def producer(d):
    d = dd(d) if isinstance(d, str) else d
    m = 131 + (d - dt.date(2024, 11, 12)).days // 28
    return f"Skia/PDF m{m} Google Docs Renderer"


def iva_rows(total, cur, lang, vat):
    """Rows under the line items: net total, VAT and total (ARS) or a single total (exports)."""
    if cur != "ARS":
        return [["TOTAL", "", "", "", fm(total, cur, lang)]]
    iva = (total * Decimal("0.21")).quantize(Decimal("0.01"), ROUND_HALF_UP)
    return [["Total neto", "", "", "", fm(total)], ["IVA 21%", "", "", "", fm(iva)],
            ["TOTAL CON IVA", "", "", "", fm(total + iva)]]


def invest_rows(lines, adj, cur, lang):
    hdr = ["Item", "Qty", "Unit", "Unit price", "Amount"] if lang == "en" else \
        ["Ítem", "Cant.", "Unidad", "Precio unitario", "Subtotal"]
    rows = [hdr]
    for i in lines + ([adj] if adj else []):
        d = i.desc + (f"\n{i.detail}" if i.detail else "")
        if i is adj:
            rows.append([d, "", "", "", fm(i.amount, cur, lang)])
        else:
            rows.append([d, fq(i.qty, lang), i.unit, fm(i.price, cur, lang), fm(i.amount, cur, lang)])
    return rows


# ------------------------------------------------------------------ decks (Google Slides export look)
def _cover(dk, s, ctx):
    t = dk.t
    dk.new(bg=t.accent, chrome=False)
    c = dk.c
    dk.circle(668, 372, 190, fill=SL.tint(t.accent, 0.1))
    dk.circle(668, 372, 120, fill=SL.tint(t.accent, 0.2))
    SL.sprout(c, 36, SL.H - 52, 18, "#FFFFFF")
    dk.string(60, 48, "brote sur", 15, "#FFFFFF", bold=True)
    dk.string(36, 128, s.get("eyebrow", "").upper(), 9, SL.tint(t.accent, 0.55), bold=True)
    h = dk.text(36, 140, 560, s["title"], size=s.get("size", 38), color="#FFFFFF", bold=True,
                leading=s.get("size", 38) * 1.1)
    if s.get("sub"):
        dk.text(36, 150 + h, 520, s["sub"], size=15, color=SL.tint(t.accent, 0.8))
    dk.string(36, 352, s["date_line"], 10, "#FFFFFF")
    if s.get("small"):
        dk.string(36, 366, s["small"], 8, SL.tint(t.accent, 0.55))


def _bullets(dk, s, ctx):
    dk.new()
    y = dk.title(s["title"], s.get("kicker"), size=s.get("size", 22), w=640) + 16
    w = 400 if s.get("aside") else 620
    yy = dk.bullets(36, y, w, s["items"], size=s.get("bsize", 11.5), gap=s.get("gap", 7))
    if s.get("aside"):
        a = s["aside"]
        ah = 16 + dk.height(196, a["title"], 11, bold=True) + 6 + dk.height(196, a["text"], 9.5) + 14
        dk.rect(464, y - 4, 220, ah, fill=SOFT, r=6)
        h = dk.text(476, y + 8, 196, a["title"], size=11, bold=True, color=GREEN)
        dk.text(476, y + 14 + h, 196, a["text"], size=9.5, color=INK)
    if s.get("note"):
        dk.text(36, max(yy + 6, 330), 640, s["note"], size=8, color=MUTED)


def _chart(dk, s, ctx):
    dk.new()
    y = dk.title(s["title"], s.get("kicker"), size=20, w=640) + 8
    if s.get("chart_title"):
        dk.string(36, y + 12, s["chart_title"], 9, MUTED, bold=True)
    dk.vbars(62, y + 30, 380, 200, s["labels"], s["values"], s["fmt"], emphasis=s.get("emph"),
             label_idx=s.get("label_idx"), ticks=s.get("ticks", 3))
    yy = y + 30
    for head, body in s["side"]:
        h = dk.text(476, yy, 208, head, size=12, bold=True, color=GREEN)
        yy += h + 3
        yy += dk.text(476, yy, 208, body, size=9.5) + 12
    dk.text(36, 352, 640, s["source"], size=7.5, color=MUTED)


def _numbered(dk, s, ctx):
    dk.new()
    y = dk.title(s["title"], s.get("kicker"), size=s.get("size", 22), w=640) + 18
    if s.get("cols") == 3:
        w = (648 - 2 * 18) / 3
        bh = max(dk.height(w - 28, head, 12.5, bold=True) + dk.height(w - 28, body, 9.6) for head, body in s["items"]) + 84
        for k, (head, body) in enumerate(s["items"]):
            x = 36 + k * (w + 18)
            dk.rect(x, y, w, bh, fill=SOFT, r=6)
            dk.string(x + 14, y + 34, f"{k + 1:02d}", 24, GREEN, bold=True)
            h = dk.text(x + 14, y + 48, w - 28, head, size=12.5, bold=True)
            dk.text(x + 14, y + 56 + h, w - 28, body, size=9.6, color=INK)
        if s.get("measure"):
            yy = y + bh + 16
            dk.kicker(36, yy, s["measure"][0])
            dk.bullets(36, yy + 8, 620, s["measure"][1], size=10, gap=4)
    else:
        dk.numbered(36, y, s.get("w", 600), s["items"], size=s.get("bsize", 12), gap=s.get("gap", 10))
    if s.get("note"):
        dk.text(36, 340, 640, s["note"], size=8, color=MUTED)


def _insight(dk, s, ctx):
    dk.new(bg=SOFT)
    dk.kicker(36, 60, s.get("kicker", "Insight"))
    dk.string(30, 128, "“", 80, SL.tint(GREEN, 0.5), bold=True)
    h = dk.text(70, 96, 560, s["quote"], size=26, bold=True, leading=31)
    dk.text(70, 112 + h, 520, s["sub"], size=12, color=MUTED)


def _kv(dk, kv, x0, y0, w0, h0):
    """Key-visual sketch. kind: bottle, can, wine, phone, building, mountain, box, poster."""
    kind = kv.get("kind", "bottle")
    steps = 14
    for k in range(steps):
        dk.rect(x0, y0 + h0 * k / steps, w0, h0 / steps + 0.6, fill=SL.tint(kv["bg"], 0.55 * (1 - k / steps)))
    sun, cap, lab = kv.get("sun", "#F6C343"), kv.get("cap", INK), kv.get("label", INK)
    if kind in ("bottle", "can", "wine", "poster", "mountain"):
        dk.circle(x0 + w0 - 70, y0 + 78, 46, fill=sun)
        dk.circle(x0 + w0 - 70, y0 + 78, 60, stroke=sun, lw=1.2)
    bx, by = x0 + 70, y0 + 120
    if kind == "bottle":
        dk.rect(bx + 14, by - 14, 28, 18, fill=cap, r=3)
        dk.rect(bx, by, 56, 150, fill="#FFFFFF", r=14)
        dk.rect(bx, by + 52, 56, 46, fill=lab)
        dk.text(bx, by + 64, 56, kv.get("brand_short", ""), size=7.5, bold=True, color="#FFFFFF", align="center")
        sx = bx + 78
        dk.rect(sx + 10, by + 52, 18, 10, fill=cap, r=2)
        dk.rect(sx, by + 62, 38, 88, fill="#FFFFFF", r=9)
        dk.rect(sx, by + 92, 38, 30, fill=lab)
    elif kind == "can":
        for k, (dx, hh) in enumerate(((0, 150), (70, 120))):
            dk.rect(bx + dx, by + 150 - hh, 56, hh, fill="#E9ECEA", r=8)
            dk.rect(bx + dx, by + 150 - hh + 22, 56, hh - 44, fill=lab if k == 0 else cap)
        dk.text(bx, by + 60, 56, kv.get("brand_short", ""), size=7.5, bold=True, color="#FFFFFF", align="center")
    elif kind == "wine":
        for k, dx in enumerate((0, 62)):
            dk.rect(bx + dx + 18, by - 30, 20, 60, fill=cap, r=3)
            dk.rect(bx + dx, by + 20, 56, 140, fill=cap, r=16)
            dk.rect(bx + dx + 6, by + 70, 44, 44, fill="#F3EDE2")
        dk.text(bx + 6, by + 80, 44, kv.get("brand_short", ""), size=6.5, bold=True, color=INK, align="center")
    elif kind == "phone":
        px, py = x0 + w0 / 2 - 52, y0 + 92
        dk.rect(px, py, 104, 196, fill="#1E2A24", r=16)
        dk.rect(px + 7, py + 12, 90, 172, fill="#FFFFFF", r=8)
        dk.rect(px + 15, py + 24, 74, 52, fill=lab, r=6)
        for k in range(4):
            dk.rect(px + 15, py + 86 + k * 22, 74 - (k % 2) * 20, 12, fill=SL.tint(cap, 0.35 + 0.15 * k), r=4)
        dk.circle(px + 52, py + 50, 12, fill=sun)
    elif kind == "building":
        for k, (dx, ww, hh) in enumerate(((40, 70, 210), (122, 60, 168), (194, 52, 120))):
            tx, ty = x0 + dx, y0 + h0 - 30 - hh
            dk.rect(tx, ty, ww, hh, fill=cap if k == 0 else SL.tint(cap, 0.25 * k))
            for r_ in range(int(hh // 22)):
                for c_ in range(int(ww // 16)):
                    dk.rect(tx + 6 + c_ * 16, ty + 10 + r_ * 22, 8, 10, fill=SL.tint(sun, 0.3))
    elif kind == "mountain":
        base = y0 + h0 - 40
        dk.poly([(x0, base), (x0 + 90, y0 + 130), (x0 + 170, base)], fill=SL.tint(cap, 0.2))
        dk.poly([(x0 + 80, base), (x0 + 190, y0 + 110), (x0 + w0, base)], fill=cap)
        dk.poly([(x0 + 166, y0 + 140), (x0 + 190, y0 + 110), (x0 + 214, y0 + 140)], fill="#FFFFFF")
        dk.rect(x0, base, w0, 40, fill=SL.tint(lab, 0.1))
    elif kind == "box":
        for k, (dx, ww, hh) in enumerate(((30, 80, 130), (122, 64, 104), (196, 56, 88))):
            tx, ty = x0 + dx, y0 + h0 - 40 - hh
            dk.rect(tx, ty, ww, hh, fill="#FFFFFF", r=3)
            dk.rect(tx, ty + hh * 0.35, ww, hh * 0.3, fill=lab if k != 1 else cap)
        dk.text(x0 + 30, y0 + h0 - 40 - 130 + 50, 80, kv.get("brand_short", ""), size=7, bold=True, color="#FFFFFF", align="center")
    else:  # poster
        dk.circle(x0 + 80, y0 + h0 - 80, 70, fill=SL.tint(cap, 0.15))
        dk.rect(x0 + 40, y0 + 150, w0 - 80, 6, fill="#FFFFFF")
    if kind in ("bottle", "can"):
        for dx, dy, r in ((bx - 14, by + 30, 3), (bx + 64, by + 10, 2.5), (bx + 124, by + 80, 2.5), (bx - 8, by + 70, 2)):
            dk.circle(dx, dy, r, fill="#FFFFFF")
    dk.text(x0 + 18, y0 + 18, w0 - (120 if kind in ("bottle", "can", "wine", "poster", "mountain") else 36), kv["headline"],
            size=kv.get("hsize", 24), bold=True, color="#FFFFFF", leading=kv.get("hsize", 24) * 1.05)
    dk.text(x0 + 18, y0 + h0 - 30, w0 - 36, kv.get("footer", ""), size=8, color="#FFFFFF", bold=True)


def _idea(dk, s, ctx):
    dk.new()
    kv = s["kv"]
    x0, y0, w0, h0 = 36, 40, 290, 300
    _kv(dk, kv, x0, y0, w0, h0)
    cap = kv.get("caption") or ("Key visual – reference sketch, not final art" if ctx["lang"] == "en"
                                else "Key visual – boceto de referencia, no es arte final")
    dk.string(x0, y0 + h0 + 12, cap, 7.5, MUTED)
    x = 352
    dk.kicker(x, 62, s.get("kicker", "La idea"))
    h = dk.text(x, 72, 330, s["name"], size=s.get("nsize", 30), bold=True, color=GREEN, leading=s.get("nsize", 30) * 1.1)
    y = 80 + h
    for para in s["text"]:
        y += dk.text(x, y, 330, para, size=10.5, leading=14) + 8
    if s.get("tagline"):
        th = dk.height(306, s["tagline"], 10.5, bold=True) + 20
        dk.rect(x, y + 4, 330, th, fill=SOFT, r=6)
        dk.text(x + 12, y + 14, 306, s["tagline"], size=10.5, bold=True, color=INK)


def _creds(dk, s, ctx):
    dk.new()
    y = dk.title(s["title"], s.get("kicker"), size=s.get("size", 22), w=640) + 14
    if s.get("intro"):
        y += dk.text(36, y, 640, s["intro"], size=10.5) + 12
    dk.kicker(36, y + 4, s.get("clients_label", "Algunos clientes"))
    names = s["clients"]
    half = (len(names) + 1) // 2
    for k, n in enumerate(names):
        dk.text(36 + (k // half) * 150, y + 16 + (k % half) * 17, 145, n, size=10)
    dk.kicker(352, y + 4, s.get("cases_label", "Proyectos recientes"))
    yy = y + 14
    for head, body in s["cases"]:
        bh = dk.height(306, head, 10.5, bold=True) + dk.height(306, body, 9.4) + 22
        dk.rect(352, yy, 332, bh, fill=SOFT, r=6)
        hh = dk.text(364, yy + 9, 306, head, size=10.5, bold=True, color=GREEN)
        dk.text(364, yy + 12 + hh, 306, body, size=9.4)
        yy += bh + 10


def _after(dk, s, y):
    """Optional block under the main content: (kicker, [bullets]) or (kicker, text)."""
    if not s.get("after"):
        return y
    k, body = s["after"]
    y += 18
    dk.kicker(36, y, k)
    if isinstance(body, str):
        return y + 8 + dk.text(36, y + 8, 640, body, size=10.2, markup="<b>" in body)
    cols = s.get("after_cols", 1)
    if cols == 1:
        return dk.bullets(36, y + 8, 640, body, size=10.2, gap=4)
    n = (len(body) + 1) // 2
    a = dk.bullets(36, y + 8, 312, body[:n], size=10, gap=4)
    b = dk.bullets(372, y + 8, 312, body[n:], size=10, gap=4)
    return max(a, b)


def _cards(dk, s, ctx):
    dk.new()
    y = dk.title(s["title"], s.get("kicker"), size=s.get("size", 22), w=640) + 16
    cards = s["cards"]
    n = len(cards)
    gap = 12
    w = (648 - gap * (n - 1)) / n
    hmax = s.get("h") or max(dk.height(w - 24, cd[0], 12, bold=True) + dk.height(w - 24, cd[1], s.get("bsize", 9.2),
                                                                                    leading=s.get("bsize", 9.2) * 1.3) for cd in cards) + 62
    for k, cd in enumerate(cards):
        head, body = cd[0], cd[1]
        meta = cd[2] if len(cd) > 2 else None
        x = 36 + k * (w + gap)
        dk.rect(x, y, w, hmax, fill="#FFFFFF", stroke=LINE, r=6, lw=0.7)
        dk.rect(x, y, w, 4, fill=GREEN)
        h = dk.text(x + 12, y + 16, w - 24, head, size=12, bold=True)
        dk.text(x + 12, y + 22 + h, w - 24, body, size=s.get("bsize", 9.2), color=INK, leading=s.get("bsize", 9.2) * 1.3)
        if meta:
            mh = dk.height(w - 24, meta, 8.2)
            dk.text(x + 12, y + hmax - 10 - mh, w - 24, meta, size=8.2, color=GREEN, bold=True)
    yy = _after(dk, s, y + hmax)
    if s.get("note"):
        dk.text(36, max(yy, y + hmax) + 10, 640, s["note"], size=8, color=MUTED)


def _table(dk, s, ctx):
    dk.new()
    y = dk.title(s["title"], s.get("kicker"), size=s.get("size", 22), w=640) + 14
    h = dk.table(36, y, s["rows"], s["widths"], size=s.get("tsize", 9), right=s.get("right", ()),
                 total_rows=s.get("total_rows", ()))
    if s.get("note"):
        h += 8 + dk.text(36, y + h + 8, 640, s["note"], size=8, color=MUTED)
    _after(dk, s, y + h)


def _gantt(dk, s, ctx):
    dk.new()
    y = dk.title(s["title"], s.get("kicker"), size=s.get("size", 22), w=640) + 12
    yy = dk.gantt(36, y, 648, s["phases"], s["weeks"], label_w=s.get("label_w", 196), row_h=s.get("row_h", 21),
                  week_label=s.get("week_label", "Sem."))
    if s.get("note"):
        dk.text(36, yy + 10, 640, s["note"], size=8, color=MUTED)


def _team(dk, s, ctx):
    dk.new()
    y = dk.title(s["title"], s.get("kicker"), size=s.get("size", 22), w=640) + 22
    ppl = s["people"]
    per = s.get("per_row", 4)
    w = 648 / per
    for k, (name, role, line) in enumerate(ppl):
        x = 36 + (k % per) * w
        yy = y + (k // per) * 112
        ini = "".join(p[0] for p in name.split()[:2])
        dk.avatar(x + 22, yy + 22, 20, ini, fill=GREEN if k else SL.tint(GREEN, 0.0))
        dk.text(x + 50, yy + 6, w - 58, name, size=10.5, bold=True)
        dk.text(x + 50, yy + 21, w - 58, role, size=8.8, color=GREEN, bold=True)
        if line:
            dk.text(x + 50, yy + 34, w - 58, line, size=8.3, color=MUTED)
    _after(dk, s, y + ((len(ppl) + per - 1) // per) * 112 - 50)
    if s.get("note"):
        dk.text(36, 338, 640, s["note"], size=8, color=MUTED)


def _invest(dk, s, ctx):
    dk.new()
    lang, cur = ctx["lang"], ctx["cur"]
    y = dk.title(s["title"], s.get("kicker"), size=s.get("size", 22), w=640) + 12
    rows = invest_rows(ctx["lines"], ctx["adj"], cur, lang)
    tail = iva_rows(ctx["total"], cur, lang, ctx.get("vat"))
    rows += tail
    n = len(rows)
    size = s.get("tsize", 8.6 if n > 12 else 9)
    dk.table(36, y, rows, [300, 46, 62, 110, 130], size=size, right=(1, 3, 4),
             total_rows=tuple(range(-len(tail), 0)), pad=3.4)
    if s.get("note"):
        dk.text(36, 342, 640, s["note"], size=8, color=MUTED)


def _changes(dk, s, ctx):
    dk.new()
    lang, cur = ctx["lang"], ctx["cur"]
    y = dk.title(s["title"], s.get("kicker"), size=s.get("size", 22), w=640) + 12
    if s.get("intro"):
        y += dk.text(36, y, 640, s["intro"], size=10.5, color=INK) + 10
    en = lang == "en"
    rows = [["Line", f"v{ctx['prev_v']}", f"v{ctx['v']}", "Why"] if en else ["Ítem", f"v{ctx['prev_v']}", f"v{ctx['v']}", "Motivo"]]
    for tag, desc, a, b in ctx["diff"]:
        def cell(i):
            if i is None:
                return "—" if en else "no incluido"
            if i.tag == "__adj__":
                return fm(i.amount, cur, lang)
            return qty_unit(i, lang) if i.unit != "global" else fm(i.amount, cur, lang)
        rows.append([desc, cell(a), cell(b), s["why"].get(tag, "")])
    rows.append(["TOTAL NETO" if not en else "TOTAL", fm(ctx["prev_total"], cur, lang), fm(ctx["total"], cur, lang), ""])
    h = dk.table(36, y, rows, s.get("widths", [210, 92, 92, 254]), size=8.8, right=(1, 2), total_rows=(-1,), pad=3.6)
    d = ctx["total"] - ctx["prev_total"]
    pct = (d / ctx["prev_total"] * 100).quantize(Decimal("0.1"))
    pct_s = (f"{pct}%" if en else f"{pct}%".replace(".", ","))
    txt = (f"<b>Difference vs v{ctx['prev_v']}:</b> {fm(d, cur, lang)} ({pct_s})" if en else
           f"<b>Diferencia contra la v{ctx['prev_v']}:</b> {fm(d, cur, lang)} netos ({pct_s})")
    dk.rect(36, y + h + 14, 320, 30, fill=SOFT, r=6)
    dk.text(50, y + h + 23, 300, txt, size=10.5, markup=True)


def _terms(dk, s, ctx):
    dk.new()
    y = dk.title(s["title"], s.get("kicker"), size=s.get("size", 22), w=640) + 16
    cols = s["cols"]
    w = (648 - 24) / len(cols)
    ymax = y
    for k, items in enumerate(cols):
        ymax = max(ymax, dk.bullets(36 + k * (w + 24), y, w, items, size=s.get("bsize", 10.5), gap=s.get("gap", 9)))
    if s.get("foot"):
        fh = dk.height(612, s["foot"], 9.5, markup=True) + 22
        yy = max(ymax + 14, 360 - fh)
        dk.rect(36, yy, 648, fh, fill=SOFT, r=6)
        dk.text(54, yy + 11, 612, s["foot"], size=9.5, markup=True)


def _thanks(dk, s, ctx):
    t = dk.t
    dk.new(bg=t.accent, chrome=False)
    dk.circle(70, 405, 150, fill=SL.tint(t.accent, 0.1))
    SL.sprout(dk.c, 36, SL.H - 52, 18, "#FFFFFF")
    dk.string(60, 48, "brote sur", 15, "#FFFFFF", bold=True)
    dk.text(300, 120, 380, s.get("title", "Gracias."), size=40, bold=True, color="#FFFFFF")
    y = 186
    for ln in s["lines"]:
        y += dk.text(300, y, 380, ln, size=11, color="#FFFFFF") + 3
    dk.string(300, 352, s.get("foot", f"{WEB}  ·  {TEL}"), 9, SL.tint(t.accent, 0.6))


SLIDES = {"cover": _cover, "bullets": _bullets, "chart": _chart, "numbered": _numbered, "insight": _insight,
          "idea": _idea, "cards": _cards, "table": _table, "gantt": _gantt, "team": _team, "invest": _invest,
          "changes": _changes, "terms": _terms, "thanks": _thanks, "creds": _creds}


def build_deck(path, spec, ctx):
    dk = SL.Deck(path, title=spec["doc_title"], author="", creator="", producer=producer(ctx["fecha"]),
                 footer=spec.get("footer", ""), note=D.SYNTH_NOTE)
    for s in spec["slides"]:
        SLIDES[s["t"]](dk, s, ctx)
    dk.save()
    return dk.n


# ------------------------------------------------------------------ documents (Google Docs export look)
def doc_styles(base=10):
    S = D.styles(base, "Sans")
    for k in ("b", "rb", "h1", "h2", "h3"):
        S[k] = ParagraphStyle(k, parent=S[k], fontName="Sans-Bold")
    S["_bold"] = "Sans-Bold"
    S["n"] = ParagraphStyle("n", parent=S["n"], leading=base * 1.42, textColor=colors.HexColor(INK))
    S["j"] = ParagraphStyle("j", parent=S["n"], spaceAfter=6)
    S["h1"] = ParagraphStyle("h1", parent=S["h1"], fontSize=base + 5, leading=(base + 5) * 1.25,
                             textColor=colors.HexColor(GREEN), spaceBefore=12, spaceAfter=6)
    S["h2"] = ParagraphStyle("h2", parent=S["h2"], fontSize=base + 1.5, leading=(base + 1.5) * 1.3,
                             textColor=colors.HexColor(INK), spaceBefore=8, spaceAfter=3)
    S["title"] = ParagraphStyle("title", parent=S["h1"], fontSize=24, leading=28, spaceBefore=0, spaceAfter=4,
                                textColor=colors.HexColor(INK))
    S["sub"] = ParagraphStyle("sub", parent=S["n"], fontSize=12, leading=16, textColor=colors.HexColor(MUTED))
    S["bul"] = ParagraphStyle("bul", parent=S["n"], leftIndent=14, bulletIndent=3, spaceAfter=2.5)
    S["small"] = ParagraphStyle("small", parent=S["n"], fontSize=base - 1.5, leading=(base - 1.5) * 1.35,
                                textColor=colors.HexColor(MUTED))
    return S


def dtable(rows, widths, S, header=True, right=(), total_rows=(), size=8.8, zebra=False, head_bg=GREEN, center=()):
    st = ParagraphStyle("dt", parent=S["n"], fontSize=size, leading=size * 1.28)
    st_b = ParagraphStyle("dtb", parent=st, fontName="Sans-Bold")
    st_h = ParagraphStyle("dth", parent=st_b, textColor=colors.white)
    n = len(rows)
    data = []
    for i, r in enumerate(rows):
        out = []
        for j, v in enumerate(r):
            if not isinstance(v, str) and hasattr(v, "wrap"):
                out.append(v)
                continue
            base = st_h if (header and i == 0) else (st_b if (i in total_rows or i - n in total_rows) else st)
            al = TA_RIGHT if j in right else (TA_CENTER if j in center else 0)
            s = ParagraphStyle(f"c{al}", parent=base, alignment=al)
            txt = escape(D.safe("" if v is None else str(v))).replace("\n", "<br/>")
            out.append(Paragraph(txt, s))
        data.append(out)
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    cmds = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4), ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor(LINE))]
    if header:
        cmds.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(head_bg)))
    if zebra:
        for i in range(1, n):
            if i % 2 == 0:
                cmds.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F6F8F6")))
    for i in total_rows:
        k = i if i >= 0 else n + i
        cmds += [("BACKGROUND", (0, k), (-1, k), colors.HexColor(SOFT))]
    if total_rows:
        k0 = min(i if i >= 0 else n + i for i in total_rows)
        cmds.append(("LINEABOVE", (0, k0), (-1, k0), 0.8, colors.HexColor(INK)))
    t.setStyle(TableStyle(cmds))
    return t


def gantt_table(phases, weeks, S, label_w=62 * mm, week_label="S", total_w=170 * mm):
    cw = (total_w - label_w) / weeks
    rows = [[""] + [(f"{week_label}{k + 1}" if weeks <= 10 else str(k + 1)) for k in range(weeks)]]
    for name, s0, n, ms in phases:
        rows.append([name] + [""] * weeks)
    t = dtable(rows, [label_w] + [cw] * weeks, S, size=7.6, center=tuple(range(1, weeks + 1)))
    cmds = [("GRID", (1, 1), (-1, -1), 0.3, colors.HexColor("#E3E6E3"))]
    for r, (name, s0, n, ms) in enumerate(phases, 1):
        cmds.append(("BACKGROUND", (s0, r), (s0 + n - 1, r), SL.tint(GREEN, 0.4) if ms else colors.HexColor(GREEN)))
    t.setStyle(TableStyle(cmds))
    return t


DOC_MARGINS = (25.4, 25.4, 25.4, 22)
FRAME_MM = 210 - DOC_MARGINS[0] - DOC_MARGINS[1]


def _mm(ws):
    k = min(1.0, FRAME_MM / sum(ws))
    return [w * k * mm for w in ws]


def build_doc(path, spec, ctx):
    S = doc_styles(spec.get("base", 11))
    lang, cur = ctx["lang"], ctx["cur"]
    story = []
    for b in spec["blocks"]:
        k = b[0]
        if k == "title":
            story += [Paragraph(escape(D.safe(b[1])), S["title"])]
            if len(b) > 2 and b[2]:
                story += [Paragraph(escape(D.safe(b[2])), S["sub"])]
            story.append(Spacer(1, 8))
        elif k == "meta":
            story.append(dtable([[a, v] for a, v in b[1]], _mm([40, 119]), S, header=False, size=9.4))
            story.append(Spacer(1, 10))
        elif k == "h1":
            story += [CondPageBreak(40 * mm), Paragraph(escape(D.safe(b[1])), S["h1"])]
        elif k == "h2":
            story += [CondPageBreak(25 * mm), Paragraph(escape(D.safe(b[1])), S["h2"])]
        elif k == "p":
            story.append(Paragraph(escape(D.safe(b[1])).replace("\n", "<br/>"), S["j"]))
        elif k == "pm":
            story.append(Paragraph(D.safe(b[1]), S["j"]))
        elif k == "small":
            story.append(Paragraph(escape(D.safe(b[1])), S["small"]))
        elif k == "bul":
            for it in b[1]:
                m = "<b>" in it
                story.append(Paragraph(D.safe(it) if m else escape(D.safe(it)), S["bul"], bulletText="•"))
            story.append(Spacer(1, 4))
        elif k == "num":
            for i, it in enumerate(b[1], 1):
                m = "<b>" in it
                story.append(Paragraph(D.safe(it) if m else escape(D.safe(it)), S["bul"], bulletText=f"{i}."))
            story.append(Spacer(1, 4))
        elif k == "table":
            o = b[3] if len(b) > 3 else {}
            story += [dtable(b[1], _mm(b[2]), S, right=o.get("right", ()), total_rows=o.get("total", ()),
                             size=o.get("size", 8.8), zebra=o.get("zebra", False), header=o.get("header", True)),
                      Spacer(1, 8)]
        elif k == "invest":
            rows = invest_rows(ctx["lines"], ctx["adj"], cur, lang)
            tail = iva_rows(ctx["total"], cur, lang, ctx.get("vat"))
            t = dtable(rows + tail, _mm([72, 13, 20, 27, 28]), S, right=(1, 3, 4), total_rows=tuple(range(-len(tail), 0)),
                       size=8.8)
            head = []
            if story and isinstance(story[-1], Paragraph) and story[-1].style.name in ("h1", "h2"):
                head = [story.pop()]
            note = [Spacer(1, 5), Paragraph(escape(D.safe(b[1])), S["small"])] if len(b) > 1 and b[1] else []
            story += [KeepTogether(head + [t] + note), Spacer(1, 8)]
        elif k == "changes":
            en = lang == "en"
            rows = [["Ítem", f"v{ctx['prev_v']}", f"v{ctx['v']}", "Motivo"]]
            for tag, desc, a, bb in ctx["diff"]:
                def cell(i):
                    if i is None:
                        return "no incluido"
                    return fm(i.amount, cur, lang) if i.unit == "global" else qty_unit(i, lang)
                rows.append([desc, cell(a), cell(bb), b[1].get(tag, "")])
            rows.append(["Total neto" if cur == "ARS" else "Total", fm(ctx["prev_total"], cur, lang), fm(ctx["total"], cur, lang), ""])
            story += [dtable(rows, _mm([52, 24, 24, 60]), S, right=(1, 2), total_rows=(-1,), size=8.6),
                      Spacer(1, 8)]
        elif k == "gantt":
            story += [KeepTogether([gantt_table(b[1], b[2], S, week_label=b[3] if len(b) > 3 else "S", total_w=FRAME_MM * mm)]),
                      Spacer(1, 6)]
        elif k == "sign":
            sig = [["", ""], ["_______________________________", "_______________________________"],
                   [b[1][0], b[1][1]], ["Aclaración: ____________________", "Fecha: ____ / ____ / ________"]]
            tail = []
            for _ in range(4):  # keep the "Aceptación" heading and its paragraph with the signature lines
                if not story:
                    break
                f = story.pop()
                tail.insert(0, f)
                if isinstance(f, Paragraph) and f.style.name == "h1":
                    break
            tail = [f for f in tail if not isinstance(f, CondPageBreak)]
            story += [KeepTogether(tail + [Spacer(1, 18), dtable(sig, _mm([80, 80]), S, header=False, size=9)])]
        elif k == "sp":
            story.append(Spacer(1, b[1]))
        elif k == "pb":
            story.append(PageBreak())
        else:
            raise ValueError(k)

    hdr_right = spec.get("header_right", "")

    def on_page(c, doc):
        W, Hh = doc.pagesize
        lm = doc.leftMargin
        SL.sprout(c, lm, Hh - 13 * mm, 11, GREEN)
        c.setFont("Sans-Bold", 10.5)
        c.setFillColor(colors.HexColor(GREEN))
        c.drawString(lm + 14, Hh - 12.2 * mm, "brote sur")
        c.setFont("Sans", 7.5)
        c.setFillColor(colors.HexColor(MUTED))
        c.drawRightString(W - doc.rightMargin, Hh - 12 * mm, D.safe(hdr_right))
        c.setStrokeColor(colors.HexColor(LINE))
        c.setLineWidth(0.5)
        c.line(lm, Hh - 15.5 * mm, W - doc.rightMargin, Hh - 15.5 * mm)
        c.setFont("Sans", 7)
        c.drawString(lm, 12 * mm, D.safe(f"{RAZON} · Gorriti 4870, 2° piso, CABA · {TEL} · {WEB}"))

    pn = "Page {p} of {n}" if lang == "en" else "Página {p} de {n}"
    D.build_pdf(path, story, title=spec["doc_title"], author="", creator=producer(ctx["fecha"]), on_page=on_page,
                margins=DOC_MARGINS, page_numbers=pn)
    from pypdf import PdfReader
    return len(PdfReader(path).pages)


# ------------------------------------------------------------------ one proposal
def make(spec, out_root):
    """spec: {'id', 'format': 'deck'|'doc', 'lang', 'file', 'items', 'mode', 'p0', ...}; returns (path, pages, ctx)."""
    row = PROP_BY_ID[spec["id"]]
    T = money(row["importe_neto"])
    fecha = dd(row["fecha"])
    year = max(2025, fecha.year)
    cur = row["moneda"]
    lang = spec.get("lang", "es")
    lines, adj = fit(spec["items"], T, year, spec.get("mode", "mgmt"), spec.get("p0"),
                     spec.get("adj_label", "Dirección de proyecto y gestión de producción"),
                     spec.get("adj_detail"), seed=(spec["id"],))
    ctx = {"id": spec["id"], "fecha": fecha, "lang": lang, "cur": cur, "lines": lines, "adj": adj, "total": T,
           "v": row["version"], "vat": spec.get("vat")}
    if spec.get("prev"):
        pv = spec["prev"]
        prow = PROP_BY_ID[pv["id"]]
        pT = money(prow["importe_neto"])
        pl = fit(pv["items"], pT, max(2025, dd(prow["fecha"]).year), pv.get("mode", "mgmt"), pv.get("p0"),
                 spec.get("adj_label", "Dirección de proyecto y gestión de producción"), None, seed=(pv["id"],))
        ctx.update(prev_v=prow["version"], prev_total=pT, diff=diff(pl, (lines, adj)), prev_lines=pl)
    folder = os.path.join(out_root, "Propuestas y presupuestos", spec.get("folder", str(fecha.year)))
    path = os.path.join(folder, spec["file"])
    n = (build_deck if spec["format"] == "deck" else build_doc)(path, spec, ctx)
    return path, n, ctx
