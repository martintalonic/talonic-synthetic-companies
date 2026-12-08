"""Garbí (10): ground truth loading, paths, formats and shared helpers for the DATOS generator."""
import csv
import datetime as dt
import json
import os
import random
import sys
import unicodedata
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import docs as D  # noqa: E402
from comun import default_root  # noqa: E402

ROOT = default_root(os.path.join(os.path.dirname(HERE), "x.py"))
CO = os.path.join(ROOT, "10 Almacenes Garbi Distribucion - Espana")
V = os.path.join(CO, "_CONTROL", "verdad")
CTRL = os.path.join(CO, "_CONTROL")
OUT = os.path.join(CO, "DATOS")

TODAY = dt.date(2026, 12, 7)
P0 = dt.date(2026, 6, 1)
P1 = dt.date(2026, 11, 30)
Q2 = Decimal("0.01")
ZERO = Decimal("0")


class Out:
    """Where files go: DATOS, or MUESTRAS/10 when sample=True (one file per type)."""
    root = OUT
    sample = False


def path(*parts):
    return os.path.join(Out.root, *parts)


def R(*keys):
    return random.Random(D.h("garbi10", *keys, n=16))


def rows(name):
    with open(os.path.join(V, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def dd(s):
    return dt.date.fromisoformat(s[:10]) if s else None


def dtm(s):
    return dt.datetime.fromisoformat(s) if s else None


def money(s):
    return Decimal(s or "0").quantize(Q2, ROUND_HALF_UP)


def eur(x, sym=True):
    """1.234,56 €"""
    return D.num(x) + (" €" if sym else "")


def num(x, dec=2):
    return D.num(x, dec)


def fd(d):
    return d.strftime("%d/%m/%Y") if d else ""


def ascii_(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()


MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
MESOS = ["gener", "febrer", "març", "abril", "maig", "juny", "juliol", "agost", "setembre", "octubre", "novembre", "desembre"]
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
DIES = ["dilluns", "dimarts", "dimecres", "dijous", "divendres", "dissabte", "diumenge"]

# ------------------------------------------------------------------ ground truth
EMP = json.load(open(os.path.join(V, "empresa.json"), encoding="utf-8"))
NIF = EMP["nif"]
RAZON = EMP["legal_name"]
DOMAIN = EMP["email_domain"]
DIR1 = EMP["address"]
DIR2 = f"{EMP['postcode']} {EMP['city']} ({EMP['province']})"
TEL = EMP["phone"]
IBAN = EMP["iban"]
REG_MERC = "Inscrita en el " + EMP["registry"]

CLI = {r["code"]: r for r in rows("clientes.csv")}
SUP = {r["code"]: r for r in rows("proveedores.csv")}
PROD = {r["ref"]: r for r in rows("productos.csv")}
PROD_BY_SKU = {r["amazon_sku"]: r for r in PROD.values() if r["amazon_sku"]}
ORG = {r["id"]: r for r in rows("organigrama.csv")}
EXTRA = {r["id"]: r for r in rows("personas_extra.csv")}
AMZB = {r["customer"]: r for r in rows("amazon_compradores_empresa.csv")}

INV = rows("facturas_emitidas.csv")
INVD = {r["number"]: r for r in INV}
INVL = defaultdict(list)
for _l in rows("facturas_emitidas_lineas.csv"):
    INVL[_l["invoice"]].append(_l)
VFR = {r["invoice"]: r for r in rows("verifactu_registros.csv")}

B2B = rows("pedidos_b2b.csv")
B2BD = {r["reference"]: r for r in B2B}
B2B_BY_ID = {r["id_order"]: r for r in B2B}
B2BL = defaultdict(list)
for _l in rows("pedidos_b2b_lineas.csv"):
    B2BL[_l["id_order"]].append(_l)
AMZ = rows("pedidos_amazon.csv")
AMZD = {r["order_id"]: r for r in AMZ}

SHIP = rows("envios.csv")
SHIP_BY_ORDER = defaultdict(list)
for _s in SHIP:
    SHIP_BY_ORDER[_s["order"]].append(_s)
CINV = rows("facturas_transportistas.csv")
CINVL = defaultdict(list)
for _l in rows("facturas_transportistas_lineas.csv"):
    CINVL[_l["invoice"]].append(_l)
PO = {r["po"]: r for r in rows("pedidos_compra.csv")}
POL = defaultdict(list)
for _l in rows("pedidos_compra_lineas.csv"):
    POL[_l["po"]].append(_l)
SINV = rows("facturas_recibidas.csv")
SINVL = defaultdict(list)
for _l in rows("facturas_recibidas_lineas.csv"):
    SINVL[_l["invoice"]].append(_l)
SERV = rows("facturas_servicios.csv")
SETTLE = rows("amazon_liquidaciones.csv")
SROWS = rows("amazon_liquidaciones_lineas.csv")
TPV = rows("tpv_operaciones.csv")
TPVL = rows("tpv_liquidaciones.csv")
BANK = rows("banco_movimientos.csv")
COBROS = rows("cobros.csv")
PAGOS = rows("pagos.csv")
TAX = rows("impuestos.csv")
NOM = rows("nominas_resumen.csv")
OPEN = rows("saldos_iniciales.csv")
TARIFAS = rows("tarifas_proveedores.csv")
EVENTS = rows("eventos.csv")


def lst(s):
    return [x for x in (s or "").split("|") if x]


# ------------------------------------------------------------------ people
MAIL = {"ga01": "jordi", "ga10": "sergi", "ga02": "montserrat", "ga03": "nuria", "ga09": "elena", "ga04": "pau",
        "ga05": "laura", "ga11": "carla", "ga07": "anna", "ga06": "marc", "ga08": "xavier",
        "ga12": "oriol", "ga13": "ivet", "ga14": "david", "ga15": "txell", "ga16": "ruben"}


def person(pid):
    if pid in ORG:
        o = ORG[pid]
        return {"id": pid, "name": o["name"], "first": o["name"].split()[0], "title": o["title_local"],
                "email": f"{MAIL[pid]}@{DOMAIN}"}
    o = EXTRA[pid]
    return {"id": pid, "name": o["name"], "first": o["name"].split()[0], "title": o["role"], "email": f"{MAIL[pid]}@{DOMAIN}"}


PEOPLE = {pid: person(pid) for pid in list(ORG) + list(EXTRA)}


def customer_name(code):
    if code == "AMAZON":
        return "Cliente Amazon (consumidor final)"
    if code.startswith("AMZB-"):
        return AMZB[code]["name"]
    return CLI[code]["holded_name"]


def customer_block(code):
    """Name, NIF and address lines of an invoice's buyer."""
    if code.startswith("AMZB-"):
        b = AMZB[code]
        return b["name"], b["nif"], ["", f"{b['postcode']} {b['city']} ({b['province']})"]
    c = CLI[code]
    return (c["legal_name"] if c["type"] == "sociedad" else c["legal_name"]), c["nif"], \
        [c["address"], f"{c['postcode']} {c['city']} ({c['province']})"]
