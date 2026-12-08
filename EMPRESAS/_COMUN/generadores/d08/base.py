"""Calderbrook (08): ground truth loading, people, addresses, formats and letterheads for the DATOS generator."""
import csv
import datetime as dt
import json
import os
import random
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import docs as D  # noqa: E402
from comun import default_root  # noqa: E402
from reportlab.lib import colors  # noqa: E402
from reportlab.lib.units import mm  # noqa: E402
from reportlab.lib.pagesizes import A4  # noqa: E402

ROOT = default_root(os.path.join(os.path.dirname(HERE), "x.py"))
CO = os.path.join(ROOT, "08 Calderbrook Lettings and Estates - Reino Unido")
V = os.path.join(CO, "_CONTROL", "verdad")
CTRL = os.path.join(CO, "_CONTROL")
OUT = os.path.join(CO, "DATOS")
SAMPLES = os.path.join(os.path.dirname(ROOT), "MUESTRAS", "08")

ARTHUR = "Gestion - Arthur Online"
FIXFLO = "Mantenimiento - Fixflo"
XERO = "Contabilidad - Xero"
BANK = "Banco - Aire Valley y Pennine Mutual"
OUTLOOK = "Correo - Outlook"
ONEDRIVE = "Archivos - OneDrive"

TODAY = dt.date(2026, 12, 7)
P_START, P_END = dt.date(2026, 6, 1), dt.date(2026, 11, 30)
Q2 = Decimal("0.01")


class Target:
    """Where documents go: DATOS (full run) or MUESTRAS/08 (samples, flat names)."""

    def __init__(self, root, sample=False):
        self.root, self.sample = root, sample
        self.written = []

    def path(self, *parts):
        p = os.path.join(self.root, *parts)
        self.written.append(p)
        return p


def R(*keys):
    """Deterministic random generator per item."""
    return random.Random(D.h("calderbrook", *keys, n=16))


def rows(name):
    with open(os.path.join(V, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def dd(s):
    return dt.date.fromisoformat(s) if s else None


def dec(s):
    return Decimal(s or "0").quantize(Q2, ROUND_HALF_UP)


def gbp(x, sign=True):
    x = Decimal(x)
    s = f"£{abs(x):,.2f}" if sign else f"{abs(x):,.2f}"
    return ("-" if x < 0 else "") + s


def gbp0(x):
    return f"£{Decimal(x):,.0f}"


def d_uk(d):
    return d.strftime("%d/%m/%Y") if d else ""


def d_long(d):
    return f"{d.day} {d.strftime('%B %Y')}" if d else ""


def ordinal(n):
    return f"{n}{'th' if 11 <= n % 100 <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def d_ord(d):
    return f"{ordinal(d.day)} {d.strftime('%B %Y')}"


# ------------------------------------------------------------------ ground truth
EMP = json.load(open(os.path.join(V, "empresa.json"), encoding="utf-8"))
DOM = EMP["email_domain"]
STAFF = {r["id"]: r for r in rows("staff.csv")}
LL = {r["code"]: r for r in rows("landlords.csv")}
PROP = {r["id"]: r for r in rows("properties.csv")}
UNIT = {r["id"]: r for r in rows("units.csv")}
TEN = {r["id"]: r for r in rows("tenants.csv")}
TNC = {r["id"]: r for r in rows("tenancies.csv")}
for _t in TNC.values():
    _t["tenant_ids"] = _t["tenants"].split("|")
CON = {r["code"]: r for r in rows("contractors.csv")}
CERTS = rows("certificates.csv")
DEPO = {r["tenancy"]: r for r in rows("deposits.csv")}
RR = rows("rent_reviews.csv")
ISS = {r["id"]: r for r in rows("issues.csv")}
WO = {r["id"]: r for r in rows("works_orders.csv")}
CINV = rows("contractor_invoices.csv")
CINVL = defaultdict(list)
for _l in rows("contractor_invoice_lines.csv"):
    CINVL[_l["invoice"]].append(_l)
RTX = rows("rent_transactions.csv")
CBANK = rows("client_bank.csv")
OBANK = rows("office_bank.csv")
STMT = rows("statements.csv")
STL = defaultdict(list)
for _l in rows("statement_lines.csv"):
    STL[_l["statement"]].append(_l)
SALES = rows("sales.csv")
XINV = rows("xero_invoices.csv")
XINVL = defaultdict(list)
for _l in rows("xero_invoice_lines.csv"):
    XINVL[_l["invoice"]].append(_l)
BILLS = rows("xero_bills.csv")
PAYROLL = rows("payroll.csv")
VATR = rows("vat_returns.csv")
TRAPS = {r["code"]: r for r in rows("trampas.csv")}
UNIDENT = rows("unidentified_receipts.csv")

UNITS_BY_PROP = defaultdict(list)
for _u in UNIT.values():
    UNITS_BY_PROP[_u["property"]].append(_u)
TNC_BY_UNIT = defaultdict(list)
for _t in TNC.values():
    TNC_BY_UNIT[_t["unit"]].append(_t)
PROPS_BY_LL = defaultdict(list)
for _p in PROP.values():
    PROPS_BY_LL[_p["landlord"]].append(_p["id"])


def prop_addr(pid, unit=None, lines=False, pc=True):
    p = PROP[pid]
    parts = []
    if unit and UNIT[unit]["name"]:
        parts.append(UNIT[unit]["name"])
    parts.append(p["address1"])
    if p["address2"]:
        parts.append(p["address2"])
    parts.append("Leeds")
    if pc:
        parts.append(p["postcode"])
    return parts if lines else ", ".join(parts)


def short_addr(pid, unit=None):
    p = PROP[pid]
    a = p["address1"]
    if unit and UNIT[unit]["name"]:
        a = f"{UNIT[unit]['name']}, {a}"
    return a


def abbrev(a):
    for x, y in ((" Road", " Rd"), (" Avenue", " Ave"), (" Street", " St"), (" Terrace", " Terr"), (" Crescent", " Cres"),
                 (" Gardens", " Gdns"), (" Close", " Cl"), (" Drive", " Dr"), (" Place", " Pl"), ("Apartment ", "Apt ")):
        a = a.replace(x, y)
    return a


def tname(tid, title=False):
    t = TEN[tid]
    return (f"{t['title']} " if title else "") + f"{t['first_name']} {t['last_name']}"


def tenants_of(tn, title=False):
    return [tname(t, title) for t in tn["tenant_ids"]]


def staff_sig(sid, mailbox=None):
    s = STAFF[sid]
    lines = [s["name"], s["title"], "Calderbrook Lettings & Estates", f"T: {EMP['phone']}"]
    if s["mobile"] and sid not in ("cb01",):
        lines.append(f"M: {s['mobile']}")
    lines.append(f"E: {mailbox or s['email']}")
    lines.append(EMP["web"])
    return "\n".join(lines)


LEGAL_FOOT = (f"Calderbrook Lettings & Estates Ltd. Registered in England and Wales No. {EMP['company_number']}. "
              f"Registered office: Calder House, 14 Brookfield Row, Leeds LS1 4PQ. VAT No. {EMP['vat_display']}. "
              f"Client money protection: {EMP['cmp_scheme']}. Redress: {EMP['redress']}.")

GREEN = colors.HexColor("#1E4D3A")
GOLD = colors.HexColor("#B08D3C")


def cb_letterhead(title=None, ref=None, first_only=False):
    """Calderbrook letterhead (on_page callback). first_only: letterhead on page 1 only (e.g. a covering letter + a form)."""
    def on_page(c, doc):
        w, h = A4
        if first_only and doc.page > 1:
            return
        c.setFillColor(GREEN)
        c.rect(0, h - 26 * mm, w, 26 * mm, stroke=0, fill=1)
        c.setFillColor(colors.white)
        c.setFont("Times-Bold", 20)
        c.drawString(18 * mm, h - 15 * mm, "CALDERBROOK")
        c.setFont("Helvetica", 7.5)
        c.drawString(18 * mm, h - 20.5 * mm, "LETTINGS  ·  PROPERTY MANAGEMENT  ·  SALES")
        c.setFont("Helvetica", 7.5)
        for i, t in enumerate(["Calder House, 14 Brookfield Row", "Leeds LS1 4PQ", f"{EMP['phone']}  ·  {EMP['web']}"]):
            c.drawRightString(w - 18 * mm, h - 10 * mm - i * 4 * mm, t)
        c.setFillColor(GOLD)
        c.rect(0, h - 27.2 * mm, w, 1.2 * mm, stroke=0, fill=1)
        c.setFillColor(colors.HexColor("#555555"))
        c.setFont("Helvetica", 5.6)
        foot = D.safe(LEGAL_FOOT)
        cut = foot.rfind(" ", 0, 150)
        c.drawString(18 * mm, 12.5 * mm, foot[:cut])
        c.drawString(18 * mm, 10 * mm, foot[cut + 1:])
        if ref:
            c.drawRightString(w - 18 * mm, 15 * mm, D.safe(ref))
    return on_page


def tz_london(d, hm):
    """Aware datetime in Europe/London (BST until 25/10/2026)."""
    from zoneinfo import ZoneInfo
    if isinstance(d, str):
        d = dt.date.fromisoformat(d)
    hh, mi = (int(x) for x in hm.split(":"))
    return dt.datetime(d.year, d.month, d.day, hh, mi, R("sec", d, hm).randrange(60), tzinfo=ZoneInfo("Europe/London"))


def cert_current(pid, kind, unit=""):
    cs = sorted([c for c in CERTS if c["type"] == kind and c["property"] == pid and c["unit"] == unit], key=lambda c: c["issued"])
    return cs


def lead_tenancy_at(unit_id, d):
    for t in TNC_BY_UNIT[unit_id]:
        if dd(t["start"]) <= d and (not t["end"] or dd(t["end"]) >= d):
            return t
    return None
