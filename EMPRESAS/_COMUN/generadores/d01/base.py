"""Brote Sur (01): ground truth loading, people, addresses and shared helpers for the DATOS generator."""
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

ROOT = default_root(os.path.join(os.path.dirname(HERE), "x.py"))
CO = os.path.join(ROOT, "01 Brote Sur Comunicacion - Argentina")
V = os.path.join(CO, "_CONTROL", "verdad")
OUT = os.path.join(CO, "DATOS")
ALT = os.path.join(CO, "_CONTROL", "alternativos")
CTRL = os.path.join(CO, "_CONTROL")

ARCA = os.path.join(OUT, "Facturacion - ARCA")
COLPPY = os.path.join(OUT, "Contabilidad - Colppy")
MPAGO = os.path.join(OUT, "Pagos - Mercado Pago")
GMAIL = os.path.join(OUT, "Correo - Gmail")
DRIVE = os.path.join(OUT, "Archivos - Google Drive")
MEET = os.path.join(OUT, "Reuniones - Google Meet")

TODAY = dt.date(2026, 12, 7)
END = dt.date(2026, 11, 30)
Q2 = Decimal("0.01")


def R(*keys):
    """Deterministic random generator per item, independent of generation order."""
    return random.Random(D.h("brote", *keys, n=16))


def rows(name):
    with open(os.path.join(V, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def dd(s):
    return dt.date.fromisoformat(s) if s else None


def money(s):
    return Decimal(s or "0").quantize(Q2, ROUND_HALF_UP)


def ars(x, sign=True):
    """$ 1.234.567,89"""
    return ("$ " if sign else "") + D.num(x)


def fmt_d(d):
    return d.strftime("%d/%m/%Y") if d else ""


MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]
MESES_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
            "November", "December"]
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


def mes_txt(y, m, cap=False):
    s = f"{MESES[m - 1]} {y}"
    return s[0].upper() + s[1:] if cap else s


def fecha_larga(d):
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


# ------------------------------------------------------------------ ground truth
EMP = json.load(open(os.path.join(V, "empresa.json"), encoding="utf-8"))
CLI = {r["code"]: r for r in rows("clientes.csv")}
SUP = {r["code"]: r for r in rows("proveedores.csv")}
ORG = {r["id"]: r for r in rows("organigrama.csv")}
INV = rows("comprobantes_emitidos.csv")
INV_BY_ID = {r["id"]: r for r in INV}
INVL = defaultdict(list)
for _l in rows("comprobantes_emitidos_lineas.csv"):
    INVL[_l["comprobante"]].append(_l)
REC = rows("comprobantes_recibidos.csv")
REC_BY_ID = {r["id"]: r for r in REC}
COB = rows("cobros.csv")
COB_BY_ID = {r["id"]: r for r in COB}
APL = rows("cobros_aplicaciones.csv")
APL_BY_COB = defaultdict(list)
APL_BY_INV = defaultdict(list)
for _a in APL:
    APL_BY_COB[_a["cobro"]].append(_a)
    APL_BY_INV[_a["comprobante"]].append(_a)
RET = rows("retenciones.csv")
RET_BY_COB = defaultdict(list)
for _r in RET:
    RET_BY_COB[_r["cobro"]].append(_r)
PAG = rows("pagos.csv")
PAG_BY_REC = defaultdict(list)
for _p in PAG:
    PAG_BY_REC[_p["comprobante"]].append(_p)
MP = rows("mercado_pago_movimientos.csv")
TAR = rows("gastos_tarjeta.csv")
PROY = {r["id"]: r for r in rows("proyectos.csv")}
PROP = rows("propuestas.csv")
PAUTA = {r["id"]: r for r in rows("pauta.csv")}
ABON = rows("abonos_mensuales.csv")
CONT = rows("contratos_abono.csv")
IPC = rows("ipc.csv")
FX = {r["fecha"]: (Decimal(r["usd_ars"]), Decimal(r["eur_ars"])) for r in rows("tipo_cambio.csv")}
HORAS = rows("horas.csv")
HECHOS = {r["id"]: r for r in rows("hechos_correo.csv")}
REUN = rows("reuniones.csv")


def fx(d, cur):
    k = d
    while k.isoformat() not in FX:
        k -= dt.timedelta(days=1)
    usd, eur = FX[k.isoformat()]
    return usd if cur == "USD" else eur


# ------------------------------------------------------------------ the company
CUIT = EMP["cuit"]
CUIT_N = CUIT.replace("-", "")
RAZON = EMP["legal_name"]
DOM = "Gorriti 4870, 2° piso - Ciudad Autónoma de Buenos Aires (C1414)"
INICIO_ACT = dt.date(2016, 6, 1)
IIBB = "Local CABA 1287413-05"
DOMAIN = EMP["email_domain"]
CVU = EMP["mercado_pago_cvu"]
ALIAS_MP = "brotesur.agencia.mp"
BANCO = "Banco del Plata Austral S.A."
CBU = "2850590940090418135201"
SWIFT = "BPAUARBAXXX"
TEL = "+54 11 4775-2390"
WEB = "www.brotesur.com.ar"

# staff email: first name, except admin
_MAIL = {"bs03": "administracion", "bs04": "administracion"}


def person(pid):
    o = ORG[pid]
    first = o["name"].split()[0]
    local = _MAIL.get(pid) or D.safe(first).lower().replace("á", "a").replace("é", "e").replace("í", "i") \
        .replace("ó", "o").replace("ú", "u")
    import unicodedata
    local = unicodedata.normalize("NFKD", local).encode("ascii", "ignore").decode()
    return {"id": pid, "name": o["name"], "first": first, "title": o["title_local"],
            "email": f"{local}@{DOMAIN}", "personal": f"{unicodedata.normalize('NFKD', first.lower()).encode('ascii','ignore').decode()}@{DOMAIN}"}


PEOPLE = {pid: person(pid) for pid in ORG}
VALERIA, TOMAS, CAROLINA, LUCIANO, JULIETA, AGUSTINA, FACUNDO, FLORENCIA = (
    PEOPLE[x] for x in ("bs01", "bs02", "bs03", "bs04", "bs05", "bs06", "bs07", "bs14"))
ADMIN = "administracion@" + DOMAIN
MAILBOXES = ["valeria@" + DOMAIN, ADMIN, "julieta@" + DOMAIN, "agustina@" + DOMAIN, "facundo@" + DOMAIN,
             "florencia@" + DOMAIN]


def firma(pid, short=False, en=False):
    p = PEOPLE[pid]
    if short:
        return p["first"]
    title = p["title"]
    if en:
        title = ORG[pid]["title_en"]
    mail = ADMIN if pid in ("bs03", "bs04") else p["email"]
    return f"{p['name']}\n{title} | Brote Sur Comunicación\n{mail} | {TEL}\nGorriti 4870, 2° piso, CABA | {WEB}"


# ------------------------------------------------------------------ addresses (fiction)
CLI_DOM = {
    "R1": "Av. Circunvalación Agustín Tosco 3450 - Córdoba (X5008)",
    "R2": "Ruta Provincial 15 km 23,5 - Perdriel, Luján de Cuyo, Mendoza (M5509)",
    "R3": "Av. de los Lagos 7008, Of. 12 - Nordelta, Tigre, Buenos Aires (B1670)",
    "R4": "Av. Mitre 2245 - Avellaneda, Buenos Aires (B1870)",
    "R5": "Thames 1620 - Ciudad Autónoma de Buenos Aires (C1414)",
    "R6": "Av. Maipú 1840 - Florida, Vicente López, Buenos Aires (B1602)",
    "R7": "Av. Exequiel Bustillo km 11,2 - San Carlos de Bariloche, Río Negro (R8402)",
    "R8": "Av. Belgrano 1370, piso 4 - Ciudad Autónoma de Buenos Aires (C1093)",
    "X1": "1650 Wynkoop St, Suite 300 - Denver, CO 80202 - Estados Unidos",
    "X2": "Carrer de Cádis 41 - 46006 València - España",
    "P1": "Av. Bartolomé Mitre 3690 - Munro, Buenos Aires (B1605)",
    "P2": "Caseros 765 - Salta (A4400)",
    "P3": "Av. Colón 1150 - Pergamino, Buenos Aires (B2700)",
    "P4": "Tucumán 1455, piso 8 B - Ciudad Autónoma de Buenos Aires (C1050)",
    "P5": "Av. del Libertador 1215 - El Calafate, Santa Cruz (Z9405)",
    "P6": "Gorriti 5911 - Ciudad Autónoma de Buenos Aires (C1414)",
    "P7": "Bv. Oroño 1255 - Rosario, Santa Fe (S2000)",
    "P8": "Venezuela 1240 - Ciudad Autónoma de Buenos Aires (C1095)",
    "P9": "Av. Hipólito Yrigoyen 146, piso 9 - Córdoba (X5000)",
    "P10": "Ruta 25 km 2,5 - Pilar, Buenos Aires (B1629)",
    "P11": "Charcas 3920, 5° C - Ciudad Autónoma de Buenos Aires (C1425)",
    "P12": "Av. Gral. Roca 2850 - San Miguel de Tucumán, Tucumán (T4000)",
}
SUP_DOM = {
    "S01": "Humboldt 1967, 3° A - CABA (C1414)", "S02": "Av. Díaz Vélez 4410, 7° B - CABA (C1200)",
    "S03": "Malabia 1220, PB 2 - CABA (C1414)", "S04": "Av. Rivadavia 6120, 9° D - CABA (C1406)",
    "S05": "Laprida 5021 - Villa Martelli, Buenos Aires (B1603)", "S06": "Bonpland 1745, 2° - CABA (C1414)",
    "S07": "Av. Pueyrredón 2240, 6° A - CABA (C1119)", "S08": "Yerbal 1580, 4° C - CABA (C1406)",
    "S09": "Av. San Martín 3102 - Caseros, Buenos Aires (B1678)", "S10": "Cabrera 3780, 1° B - CABA (C1186)",
    "S11": "Lavalleja 1023, 5° - CABA (C1414)", "S12": "Av. Federico Lacroze 2650, 11° A - CABA (C1426)",
    "S13": "El Salvador 4877 - CABA (C1414)", "S14": "Av. Forest 1130, 3° C - CABA (C1427)",
    "S15": "Dorrego 2560 - CABA (C1425)", "S16": "Av. Belgrano 3275 - CABA (C1209)",
    "S17": "Carranza 1780 - CABA (C1414)", "S18": "Av. Warnes 1435 - CABA (C1414)",
    "S19": "Av. Santa Fe 3412, 9° B - CABA (C1425)", "S20": "Av. Córdoba 5260 - CABA (C1414)",
    "S21": "Av. Constituyentes 4980 - CABA (C1431)", "S22": "Av. Callao 1046, 5° - CABA (C1023)",
    "S23": "Montevideo 711, 3° - CABA (C1019)", "S24": "Godoy Cruz 2155 - CABA (C1425)",
    "S25": "Thames 1885 - CABA (C1414)", "S26": "Av. Juan B. Justo 2780 - CABA (C1414)",
    "S27": "Av. Leandro N. Alem 815, piso 6 - CABA (C1001)",
}
SUP_IIBB_INICIO = {}
for _c, _s in SUP.items():
    _r = R("sup-inicio", _c)
    SUP_IIBB_INICIO[_c] = dt.date(_r.randint(2008, 2022), _r.randint(1, 12), _r.randint(1, 28))

COND_IVA = {"RI": "IVA Responsable Inscripto", "EX": "IVA Sujeto Exento", "MT": "Responsable Monotributo",
            "EXT": "Cliente del Exterior", "CF": "Consumidor Final"}
COD_CBTE = {"FA": 1, "NCA": 3, "FB": 6, "NCB": 8, "FC": 11, "FE": 19, "NCE": 21}
NOMBRE_CBTE = {"FA": "FACTURA", "FB": "FACTURA", "FC": "FACTURA", "FE": "FACTURA DE EXPORTACIÓN",
               "NCA": "NOTA DE CRÉDITO", "NCB": "NOTA DE CRÉDITO", "NCE": "NOTA DE CRÉDITO"}
MIS_CBTE = {"FA": "1 - Factura A", "NCA": "3 - Nota de Crédito A", "FB": "6 - Factura B",
            "FC": "11 - Factura C", "FE": "19 - Factura E"}


def cbte_num(pv, n):
    return f"{int(pv):05d}-{int(n):08d}"


def arca_filename(cuit_emisor, tipo, pv, n):
    return f"{cuit_emisor.replace('-', '')}_{COD_CBTE[tipo]:03d}_{int(pv):05d}_{int(n):08d}.pdf"


def short_inv(inv):
    """'FA 00003-00001287' -> 'Factura A 0003-00001287' as people write it."""
    t = inv["tipo"]
    lab = {"FA": "Factura A", "FB": "Factura B", "FE": "Factura E", "NCA": "Nota de crédito A"}[t]
    return f"{lab} {int(inv['pv']):04d}-{int(inv['numero']):08d}"


def nro_corto(inv):
    return f"{int(inv['pv']):04d}-{int(inv['numero']):08d}"


def contacto(code):
    c = CLI[code]
    return D.addr(c["contact_name"], c["contact_email"])


# second contact per client (accounts payable), fictional
PAGOS_CLI = {
    "R1": ("Cuentas a Pagar - Lácteos del Plata", "proveedores@lacteosdelplata.com.ar"),
    "R2": ("Administración Cuesta Alta", "administracion@cuestaalta.com.ar"),
    "R3": ("Pagos Grupo Ribera", "pagos@gruporibera.com.ar"),
    "R4": ("Administración Ombú", "administracion@ferreteriaombu.com.ar"),
    "R5": None, "R6": ("Silvia Arce", "administracion@sonrisanorte.com.ar"), "R7": None,
    "R8": ("Administración FPV", "administracion@puentesverdes.org.ar"),
    "X1": ("Northfield Accounts Payable", "ap@northfieldoutdoor.com"), "X2": None,
    "P1": ("Proveedores Andina Farma", "proveedores@andinafarma.com.ar"),
    "P2": None, "P3": ("Tesorería Coop. La Unión", "tesoreria@coopnlaunion.com.ar"), "P4": None, "P5": None,
    "P6": None, "P7": ("Administración Pulso", "admin@gimnasiospulso.com.ar"), "P8": None,
    "P9": None, "P10": ("Administración Los Aromos", "administracion@losaromos.edu.ar"), "P11": None,
    "P12": ("Cuentas a Pagar Norte Grande", "cxp@nortegrande.com.ar"),
}


def pagos_addr(code):
    p = PAGOS_CLI.get(code)
    return D.addr(*p) if p else None
