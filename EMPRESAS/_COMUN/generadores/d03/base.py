"""Tulpwerk (03): ground truth loading, people, formats and shared helpers for the DATOS generator."""
import csv
import datetime as dt
import json
import os
import random
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import docs as D  # noqa: E402
from comun import default_root  # noqa: E402

ROOT = default_root(os.path.join(os.path.dirname(HERE), "x.py"))
CO = os.path.join(ROOT, "03 Tulpwerk Software - Paises Bajos")
V = os.path.join(CO, "_CONTROL", "verdad")
CTRL = os.path.join(CO, "_CONTROL")
OUT = os.path.join(CO, "DATOS")


def set_out(path):
    """Redirect the output (used for samples)."""
    global OUT
    OUT = path


def out(*parts):
    return os.path.join(OUT, *parts)


TZ = ZoneInfo("Europe/Amsterdam")
UTC = dt.timezone.utc
TODAY = dt.date(2026, 12, 7)
P0, P1 = dt.date(2026, 6, 1), dt.date(2026, 11, 30)
Q2 = Decimal("0.01")
ZERO = Decimal("0")


def R(*keys):
    """Deterministic random generator per item, independent of generation order."""
    return random.Random(D.h("tulpwerk", *keys, n=16))


def rows(name):
    with open(os.path.join(V, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def dd(s):
    return dt.date.fromisoformat(s) if s else None


def money(s):
    return Decimal(s or "0").quantize(Q2, ROUND_HALF_UP)


# ---------------------------------------------------------------- formats
MAAND = ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus", "september", "oktober",
         "november", "december"]
MAAND_K = ["jan", "feb", "mrt", "apr", "mei", "jun", "jul", "aug", "sep", "okt", "nov", "dec"]
MONTH = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
         "November", "December"]
DAG = ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"]
DAY_EN = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def eur(x, lang="nl", sign=True):
    """€ 1.234,56 (nl) or €1,234.56 (en)."""
    x = Decimal(x)
    if lang == "nl":
        s = D.num(abs(x))
        return ("-" if x < 0 else "") + ("€ " if sign else "") + s
    s = D.num_en(abs(x))
    return ("-" if x < 0 else "") + ("€" if sign else "") + s


def num(x, lang="nl", dec=2):
    return D.num(x, dec) if lang == "nl" else D.num_en(x, dec)


def d_nl(d):
    return d.strftime("%d-%m-%Y") if d else ""


def d_nl_long(d):
    return f"{d.day} {MAAND[d.month - 1]} {d.year}"


def d_en_long(d):
    return f"{d.day} {MONTH[d.month - 1]} {d.year}"


def d_us(d):
    """Stripe's English format: September 1, 2026."""
    return f"{MONTH[d.month - 1]} {d.day}, {d.year}"


def d_short_us(d):
    return f"{MONTH[d.month - 1][:3]} {d.day}, {d.year}"


def d_long(d, lang):
    return d_nl_long(d) if lang == "nl" else d_en_long(d)


def d_doc(d, lang):
    return d_nl(d) if lang == "nl" else d_en_long(d)


def mm_yyyy(d):
    return d.strftime("%m-%Y")


def at(d, h=9, m=0, s=0, tz=TZ):
    return dt.datetime(d.year, d.month, d.day, h, m, s, tzinfo=tz)


# ---------------------------------------------------------------- ground truth
EMP = json.load(open(os.path.join(V, "empresa.json"), encoding="utf-8"))
PEOPLE = {r["id"]: r for r in rows("personas.csv")}
for _x in EMP["people_not_in_org_chart"]:
    PEOPLE[_x["id"]]["since"] = _x["since"]
CUST = {r["code"]: r for r in rows("clientes.csv")}
CONTACTS = defaultdict(list)
for _c in rows("contactos.csv"):
    CONTACTS[_c["customer"]].append(_c)
CONTRACTS = rows("contratos.csv")
CONTRACTS_BY = defaultdict(list)
for _c in CONTRACTS:
    CONTRACTS_BY[_c["customer"]].append(_c)
IDX = rows("indexaciones.csv")
INDICES = {r["month"]: r for r in rows("indices.csv")}
PRICES = rows("precios.csv")
SUBS = rows("stripe_suscripciones.csv")
INV = rows("stripe_facturas.csv")
INV_BY_ID = {r["id"]: r for r in INV}
INV_BY_NO = {r["number"]: r for r in INV}
LINES = defaultdict(list)
for _l in rows("stripe_facturas_lineas.csv"):
    LINES[_l["invoice"]].append(_l)
CHARGES = rows("stripe_cobros.csv")
CH_BY_INV = defaultdict(list)
for _c in CHARGES:
    CH_BY_INV[_c["invoice"]].append(_c)
REFUNDS = rows("stripe_reembolsos.csv")
CNOTES = rows("stripe_notas_credito.csv")
PAYOUTS = rows("stripe_payouts.csv")
BAL = rows("stripe_balance.csv")
DEALS = rows("hubspot_deals.csv")
LINE_ITEMS = rows("hubspot_line_items.csv")
TICKETS = rows("hubspot_tickets.csv")
PROSPECTS = rows("hubspot_prospects.csv")
DEBTORS = rows("exact_deudores.csv")
CREDITORS = rows("exact_acreedores.csv")
SALES = rows("exact_ventas.csv")
PURCH = rows("exact_compras.csv")
JOURNAL = rows("exact_diario_2026.csv")
OPEN_ITEMS = rows("exact_openstaande_posten.csv")
BTW = rows("btw_aangifte.csv")
PAYROLL = rows("nominas.csv")
MRR = rows("mrr_mensual.csv")
FACTS = {}
for _f in rows("hechos.csv"):
    FACTS.setdefault(_f["id"], []).append(_f)
SSC = EMP["shared_service_centre"]

COMPANY = EMP["legal_name"]
ADDR = f"{EMP['address']}, {EMP['postcode']} {EMP['city']}"
WEB = EMP["web"]


def person(pid):
    return PEOPLE[pid]


def pname(pid):
    return PEOPLE[pid]["name"]


def pmail(pid):
    return PEOPLE[pid]["email"]


def first(pid):
    return PEOPLE[pid]["name"].split()[0]


def addr_of(pid):
    return D.addr(pname(pid), pmail(pid))


def contact(code, role):
    return next((c for c in CONTACTS[code] if c["role"] == role), CONTACTS[code][0])


def cname(c):
    return f"{c['first_name']} {c['last_name']}"


def caddr(c):
    return D.addr(cname(c), c["email"])


def lang_of(code):
    return CUST[code]["language"]


def country_name(cc, lang="nl"):
    return {"nl": {"NL": "Nederland", "BE": "België", "DE": "Duitsland", "AT": "Oostenrijk"},
            "en": {"NL": "Netherlands", "BE": "Belgium", "DE": "Germany", "AT": "Austria"}}[lang][cc]


def stripe_country(cc):
    return {"NL": "Netherlands", "BE": "Belgium", "DE": "Germany", "AT": "Austria"}[cc]


def invoice_lines(inv):
    return sorted(LINES[inv["id"]], key=lambda l: int(l["line"]))


def signature_block(pid, lang="nl", phone=True):
    p = PEOPLE[pid]
    title = p["title_local"] if lang == "nl" else p["title_en"]
    tel = f"\nT +31 30 {R('tel', pid).randint(200, 799)} {R('tel2', pid).randint(10, 99)} {R('tel3', pid).randint(10, 99)}" if phone else ""
    return f"{p['name']}\n{title} | Tulpwerk\n{EMP['address']}, {EMP['postcode']} {EMP['city']}{tel}\n{WEB}"


# Customer-facing nicknames used internally (Slack, notes)
NICK = {"C001": "Eemhorst", "C002": "Lindewaerde", "C003": "Vechtstreek", "C004": "Het Baken", "C005": "Rijnstreek",
        "C006": "Gooi & Vecht", "C007": "Bremhorst", "C008": "Zonnehof", "C009": "TZ Heuvelrug",
        "C030": "Kleine Reus", "C040": "Van Wijk", "C041": "Hoekstra", "C042": "Lindeboom", "C043": "Verbeek",
        "C044": "Brandsma", "C060": "Waalhaven", "C061": "Kuipers", "C062": "Moerdijk", "C080": "Duinrand",
        "C081": "Gouden Leeuw", "C085": "Hoge Veluwe", "C090": "Glansrijk", "C091": "Wachtpost", "C100": "de Kroon",
        "C101": "Polderpop", "C110": "Antwerpen Haven", "C130": "Rheinaue", "C131": "Münster", "C140": "Traunsee"}


def nick(code):
    return NICK.get(code) or CUST[code]["hubspot_name"]
