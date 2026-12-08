"""Lindqvist Nordic Group (09): shared helpers for the DATOS generators.

The ground truth is computed by verdad_09_lindqvist.py (imported here: the same books, numbers and dates); every
document below renders from it. OUT can be redirected to MUESTRAS/09 for the approval samples."""
import datetime as dt
import os
import random
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
_argv = sys.argv
sys.argv = [sys.argv[0]]
import docs as D  # noqa: E402
import verdad_09_lindqvist as V  # noqa: E402
sys.argv = _argv
V.number_vouchers()

ROOT = V.ROOT
CO_DIR = os.path.join(ROOT, "09 Lindqvist Nordic Group - Suecia")
TRUTH = V.OUT
CTRL_DIR = os.path.dirname(V.OUT)
OUT = os.path.join(CO_DIR, "DATOS")
SAMPLES = os.path.join(os.path.dirname(ROOT), "MUESTRAS", "09")
TODAY = V.TODAY
END, START = V.END, V.START
Q2 = Decimal("0.01")
Z = Decimal("0")

F_SE = "SE - Lindqvist Nordic Group AB och Lindqvist Sverige AB"
F_DE = "DE - Lindqvist Deutschland GmbH"
F_ES = "ES - Lindqvist Ibérica S.L."
F_UK = "UK - Lindqvist UK Ltd"
F_IC = "Intercompany"


class Out:
    """Where documents go: DATOS (full run) or MUESTRAS/09 (samples)."""
    base = OUT

    @classmethod
    def p(cls, *parts):
        return os.path.join(cls.base, *parts)


def use_samples():
    Out.base = SAMPLES


def R(*k):
    return random.Random(D.h("lindqvist", *k, n=16))


q = V.q
CO = V.CO
CUST = V.CUST
SUPP = V.SUPP


# ------------------------------------------------------------------ number and date formats
def n_sv(x, dec=2):
    """1 234 567,89 (Swedish: non-breaking thin space as thousands separator, written here as a normal space)."""
    return D.num(x, dec, " ", ",")


def n_de(x, dec=2):
    return D.num(x, dec, ".", ",")


n_es = n_de


def n_en(x, dec=2):
    return D.num(x, dec, ",", ".")


def d_sv(d):
    return d.isoformat()


def d_de(d):
    return d.strftime("%d.%m.%Y")


def d_es(d):
    return d.strftime("%d/%m/%Y")


def d_uk(d):
    return d.strftime("%d/%m/%Y")


MAN_SV = V.MAN_SV
MONATE = V.MONATE
MESES = V.MESES_ES
MONTHS_EN = V.MESES_EN


def fmt(lang, x, dec=2):
    return {"sv": n_sv, "de": n_de, "es": n_es, "en": n_en}[lang](x, dec)


def fdate(lang, d):
    return {"sv": d_sv, "de": d_de, "es": d_es, "en": d_uk}[lang](d)


# ------------------------------------------------------------------ people
PEOPLE = V.PEOPLE


def person(pid):
    p = PEOPLE[pid]
    return dict(p, email=V.staff_email(pid), first=p["name"].split()[0])


JOHAN, KARIN, ERIK, MARIA, ANDERS, SOFIA, PER, JENS, CLAUDIA, JAVIER, CARMEN, SIMON, AMY = (
    person(f"lq{i:02d}") for i in range(1, 14))

# people who are not in the org chart but appear in documents (fictional)
EXTRA = {
    "se_ar": ("Linnea Holmberg", "Kundreskontra", "linnea.holmberg@lindqvistgroup.se"),
    "se_ap": ("Oskar Wennberg", "Leverantörsreskontra", "oskar.wennberg@lindqvistgroup.se"),
    "se_order": ("Johanna Sundqvist", "Orderdesk koncernleveranser", "johanna.sundqvist@lindqvistgroup.se"),
    "de_ap": ("Marco Schütte", "Kreditorenbuchhaltung", "marco.schuette@lindqvist-group.de"),
    "de_ar": ("Tanja Wiechmann", "Debitorenbuchhaltung", "tanja.wiechmann@lindqvist-group.de"),
    "es_aux": ("Lucía Ferrando", "Administración", "lucia.ferrando@lindqvist.es"),
    "uk_ap": ("Ryan Dobson", "Purchase Ledger", "ryan.dobson@lindqvist.co.uk"),
    "gestoria": ("Vicent Albert Puig", "Turia Assessors S.L.P.", "vicent.albert@turiaassessors.es"),
    "auditor": ("Helena Kvarnström", "Auktoriserad revisor, Revisionsbyrån Kvarnström & Åberg KB", "helena.kvarnstrom@kvarnstromaberg.se"),
}


# ------------------------------------------------------------------ company blocks
def addr_lines(co):
    c = CO[co]
    if co in ("NG", "SE"):
        return [c["name"], c["street"], f"{c['zip']} {c['city']}", "Sverige"]
    if co == "DE":
        return [c["name"], c["street"], f"{c['zip']} {c['city']}", "Deutschland"]
    if co == "ES":
        return [c["name"], c["street"], f"{c['zip']} {c['city']} ({c['province']})", "España"]
    return [c["name"], c["street"], f"{c['city']} {c['zip']}", "United Kingdom"]


def cust_addr(c):
    country = {"SE": "", "DK": "Danmark", "FI": "Finland", "NO": "Norge", "DE": "", "AT": "Österreich", "PL": "Polska",
               "NL": "Nederland", "ES": "", "PT": "Portugal", "GB": "", "IE": "Ireland"}[c["country"]]
    if c["country"] in ("GB", "IE"):
        lines = [c["name"], c["street"], f"{c['city']} {c['zip']}"]
    else:
        lines = [c["name"], c["street"], f"{c['zip']} {c['city']}"]
    return lines + ([country] if country else [])


def ic_name(co):
    return V.ic_label(co)


# ------------------------------------------------------------------ truth shortcuts
IC = V.IC
IC_BY_ID = {x["id"]: x for x in IC}
IC_LINES = defaultdict(list)
for _l in V.IC_LINES:
    IC_LINES[_l["ic_id"]].append(_l)
SALES = V.SALES
PURCH = V.PURCH
VOUCHERS = [v for v in V.VOUCHERS if not v["pre"] and v["src"] not in ("IB", "YE")]
PERIOD = V.PERIOD


def rate(d, ccy):
    return V.rate(d, ccy)


def ym(d):
    return (d.year, d.month)


def in_period(d):
    return START <= d <= END


def doc_ref_table():
    return []


DOCS = []   # rows for _CONTROL/verdad/documentos.csv: every file written, with what it shows


def reg(path, kind, company, ref="", date=None, note="", trap=""):
    DOCS.append(dict(path=os.path.relpath(path, Out.base), type=kind, company=company, ref=ref,
                     date=date.isoformat() if date else "", note=note, trap=trap))
    return path
