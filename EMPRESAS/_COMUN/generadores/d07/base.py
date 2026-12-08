"""Medivalle (07): ground truth loading, people, addresses and shared helpers for the DATOS generator.

Every module builds its documents from these tables. Paths are computed at call time from `out()`, so the same code
writes the full run into DATOS or a sample set into MUESTRAS/07 (`set_out`, `SAMPLE`)."""
import csv
import datetime as dt
import json
import os
import random
import subprocess
import sys
import tempfile
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import docs as D  # noqa: E402
from comun import default_root  # noqa: E402

ROOT = default_root(os.path.join(os.path.dirname(HERE), "x.py"))
REPO = os.path.dirname(ROOT)
CO = os.path.join(ROOT, "07 Medivalle Forniture Medicali - Italia")
V = os.path.join(CO, "_CONTROL", "verdad")
CTRL = os.path.join(CO, "_CONTROL")
PKI = os.path.join(HERE, "pki")
TZ = D.ZoneInfo("Europe/Rome")

_STATE = {"out": os.path.join(CO, "DATOS"), "sample": False}


def set_out(path, sample=False):
    _STATE["out"], _STATE["sample"] = path, sample


def out(*parts):
    return os.path.join(_STATE["out"], *parts)


def sample():
    return _STATE["sample"]


# top-level systems (folder names inside DATOS)
TS = "ERP - TeamSystem"
SDI = "Facturacion - FatturaPA SdI"
PEC = "Correo - PEC"
OUTLOOK = "Correo - Outlook"
SRV = "Archivos - Server"

TODAY = dt.date(2026, 12, 7)
START, END = dt.date(2026, 6, 1), dt.date(2026, 11, 30)
Q2, Q4 = Decimal("0.01"), Decimal("0.0001")


def R(*keys):
    """Deterministic random generator per item, independent of generation order."""
    return random.Random(D.h("medivalle", *keys, n=16))


def rows(name):
    with open(os.path.join(V, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def dd(s):
    return dt.date.fromisoformat(s[:10]) if s else None


def dec(s):
    return Decimal(s) if s not in (None, "") else Decimal("0")


def m2(x):
    return Decimal(str(x)).quantize(Q2, ROUND_HALF_UP)


# ------------------------------------------------------------------ Italian formatting
MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre",
        "novembre", "dicembre"]
GIORNI = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
             "November", "December"]
MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November",
          "Dezember"]


def eur(x, dec_=2, sign=True):
    """EUR 1.234,56 -> '€ 1.234,56'"""
    return ("€ " if sign else "") + D.num(x, dec_)


def num_it(x, dec_=2):
    return D.num(x, dec_)


def price_it(x):
    """Unit prices: 4 decimals when below 1 EUR (as on the invoices), else 2."""
    x = Decimal(str(x))
    return D.num(x, 4 if x < 1 else 2)


def qty_it(n):
    return D.num(n, 0)


def d_it(d):
    if isinstance(d, str):
        d = dd(d)
    return d.strftime("%d/%m/%Y") if d else ""


def d_long(d):
    if isinstance(d, str):
        d = dd(d)
    return f"{d.day} {MESI[d.month - 1]} {d.year}"


def d_en(d):
    if isinstance(d, str):
        d = dd(d)
    return f"{d.day} {MONTHS_EN[d.month - 1]} {d.year}"


def d_de(d):
    if isinstance(d, str):
        d = dd(d)
    return d.strftime("%d.%m.%Y")


def mese(y, m, cap=False):
    s = f"{MESI[m - 1]} {y}"
    return s[0].upper() + s[1:] if cap else s


def at(d, h=9, mi=0, s=0):
    """Aware datetime in Rome."""
    if isinstance(d, str):
        d = dd(d)
    return dt.datetime(d.year, d.month, d.day, h, mi, s, tzinfo=TZ)


# ------------------------------------------------------------------ ground truth
EMP = json.load(open(os.path.join(V, "empresa.json"), encoding="utf-8"))
ORG = {r["id"]: r for r in rows("organigrama.csv")}
CLI = {r["code"]: r for r in rows("clienti.csv")}
SUP = {r["code"]: r for r in rows("fornitori.csv")}
NB = {r["id"]: r for r in rows("organismi_notificati.csv")}
ART = {r["code"]: r for r in rows("articoli.csv")}
CERT = {r["id"]: r for r in rows("certificati.csv")}
DOC = {r["id"]: r for r in rows("dichiarazioni_conformita.csv")}
LOT = {r["lotto"]: r for r in rows("lotti.csv")}
GARE = {r["id"]: r for r in rows("gare.csv")}
GLOT = rows("gare_lotti.csv")
GDOC = rows("gare_documenti_richiesti.csv")
CTR = {r["id"]: r for r in rows("contratti_pa.csv")}
CPRICE = {(r["contratto"], r["articolo"]): r for r in rows("prezzi_contratto.csv")}
ORD = {r["id"]: r for r in rows("ordini_clienti.csv")}
OLINES = defaultdict(list)
for _l in rows("ordini_righe.csv"):
    OLINES[_l["ordine"]].append(_l)
DDT = {r["id"]: r for r in rows("ddt.csv")}
DLINES = defaultdict(list)
for _l in rows("ddt_righe.csv"):
    DLINES[_l["ddt"]].append(_l)
INV = rows("fatture_attive.csv")
INV_BY = {r["id"]: r for r in INV}
ILINES = defaultdict(list)
for _l in rows("fatture_attive_righe.csv"):
    ILINES[_l["fattura"]].append(_l)
SDIN = defaultdict(list)
for _s in rows("sdi_notifiche.csv"):
    SDIN[_s["fattura"]].append(_s)
OPENING = rows("fatture_attive_ante_periodo.csv")
INC = rows("incassi.csv")
APPL = rows("incassi_applicazioni.csv")
CAR = {r["id"]: r for r in rows("carichi.csv")}
CARL = defaultdict(list)
for _l in rows("carichi_righe.csv"):
    CARL[_l["carico"]].append(_l)
PINV = rows("fatture_passive.csv")
PINV_BY = {r["id"]: r for r in PINV}
PILINES = defaultdict(list)
for _l in rows("fatture_passive_righe.csv"):
    PILINES[_l["fattura"]].append(_l)
PAG = rows("pagamenti_fornitori.csv")
MOV = rows("movimenti_magazzino.csv")
FSCA = {r["id"]: r for r in rows("fsca.csv")}
FSCA_CLI = rows("fsca_clienti.csv")
RESI = rows("resi_clienti.csv")
PAYROLL = rows("costo_personale.csv")
HECHOS = {r["id"]: r for r in rows("hechos_correo.csv")}
SUMMARY = json.load(open(os.path.join(V, "_resumen.json"), encoding="utf-8"))

# ------------------------------------------------------------------ the company
PIVA = EMP["piva"]
RAGIONE = EMP["legal_name"]
DOMAIN = EMP["domain"]
PEC_ADDR = EMP["pec"]
SEDE = EMP["sede"]
MAG = EMP["magazzino"]
SEDE_TXT = f"{SEDE['indirizzo']} - {SEDE['cap']} {SEDE['comune']} ({SEDE['provincia']})"
MAG_TXT = f"{MAG['indirizzo']} - {MAG['cap']} {MAG['comune']} ({MAG['provincia']})"
TEL, FAX, WEB = EMP["telefono"], EMP["fax"], EMP["web"]
BANK1, BANK2 = EMP["banche"]
REA = EMP["rea"]
CAPITALE = Decimal(EMP["capitale_sociale"])
MAILBOX = EMP["outlook_mailboxes"]
LEGAL_FOOTER = (f"{RAGIONE} - Sede legale e amministrativa: {SEDE_TXT} - Magazzino: {MAG_TXT} - "
                f"C.F. e P.IVA {PIVA} - REA {REA} - Capitale sociale € {D.num(CAPITALE)} i.v. - "
                f"Società soggetta a direzione e coordinamento di {EMP['socio_unico']} - PEC {PEC_ADDR}")


def person(pid):
    o = ORG[pid]
    first, last = o["name"].split(" ", 1)
    return {"id": pid, "name": o["name"], "first": first, "last": last, "title": o["title_local"], "title_en": o["title_en"],
            "email": EMP["people_email"][pid]}


P = {pid: person(pid) for pid in ORG}
ALESSANDRO, GIULIA, FRANCESCA, LUCA, MARCO, CHIARA, ELENA, DAVIDE, SARA, ROBERTO, VALENTINA, SIMONE = (
    P[x] for x in ("mv01", "mv02", "mv03", "mv04", "mv05", "mv06", "mv07", "mv08", "mv09", "mv10", "mv11", "mv12"))
# a few more people of the teams, who sign documents or write emails (not in the org chart: "+N in team")
TEAM = {
    "magazzino": ("Nicola Fabbri", "Capo magazzino"), "cs1": ("Irene Gandolfi", "Customer service"),
    "cs2": ("Martina Lelli", "Customer service"), "gare1": ("Beatrice Sarti", "Ufficio gare"),
    "qual1": ("Federica Nanni", "Assicurazione qualità"), "amm1": ("Lorenza Baraldi", "Contabilità clienti"),
    "acq1": ("Gianni Venturi", "Ufficio acquisti"),
}


def team_mail(key):
    first, last = TEAM[key][0].split(" ", 1)
    return f"{first[0].lower()}.{last.lower().replace(' ', '')}@{DOMAIN}"


def firma(pid, lang="it", box=None):
    """Outlook signature."""
    p = P[pid]
    title = p["title"] if lang == "it" else p["title_en"]
    lines = [p["name"], title, RAGIONE if lang == "it" else "Medivalle Forniture Medicali S.r.l. - Bologna, Italy",
             f"{SEDE['indirizzo']} - {SEDE['cap']} {SEDE['comune']} ({SEDE['provincia']})",
             f"Tel. {TEL} | {box or p['email']}", WEB]
    return "\n".join(lines)


def firma_team(key, box):
    n, t = TEAM[key]
    return f"{n}\n{t}\n{RAGIONE}\nTel. {TEL} | {box}\n{WEB}"


# ------------------------------------------------------------------ counterparts
def cli_addr(code, lines=False):
    c = CLI[code]
    a = [c["indirizzo"], f"{c['cap']} {c['comune']} ({c['provincia']})"]
    return a if lines else " - ".join(a)


def sup_addr(code, lines=False):
    s = SUP[code]
    country = {"IT": "", "DE": "Deutschland", "IE": "Ireland", "DK": "Denmark"}[s["paese"]]
    city = f"{s['cap']} {s['citta']}" if s["paese"] != "IE" else f"{s['citta']}, {s['cap']}"
    a = [s["indirizzo"], city] + ([country] if country else [])
    return a if lines else ", ".join(a)


def sup_mail(code, local="info"):
    return f"{local}@{SUP[code]['email_dominio']}"


def cli_pec(code):
    return CLI[code]["pec"]


def short_inv(inv):
    return inv["numero"]


def art(code):
    return ART[code]


def cert_of_item(item, day=None):
    """Certificate covering an item on a date (newest issued on or before)."""
    day = day or TODAY
    best = None
    for c in CERT.values():
        if item in c["articoli"].split("|") and dd(c["emesso"]) <= day:
            if best is None or c["emesso"] > best["emesso"]:
                best = c
    return best


# ------------------------------------------------------------------ signing (CMS, fictional certificates in d07/pki)
def cms_sign(data, who, detached=False):
    """DER CMS SignedData over data, signed with a fictional certificate. Deterministic (no signed attributes)."""
    with tempfile.TemporaryDirectory() as td:
        src = os.path.join(td, "in")
        with open(src, "wb") as f:
            f.write(data)
        args = ["openssl", "cms", "-sign", "-binary", "-outform", "DER", "-noattr", "-md", "sha256", "-in", src,
                "-signer", os.path.join(PKI, f"{who}.crt"), "-inkey", os.path.join(PKI, f"{who}.key")]
        if not detached:
            args.append("-nodetach")
        return subprocess.run(args, check=True, capture_output=True).stdout


# ------------------------------------------------------------------ registry of generated files (-> verdad/*_documentos.csv)
class Registry:
    def __init__(self):
        self.rows = defaultdict(list)

    def add(self, table, path, **kw):
        rel = os.path.relpath(path, _STATE["out"])
        self.rows[table].append(dict(path=rel.replace(os.sep, "/"), **kw))

    def write(self):
        if sample():
            return
        from comun import write_csv
        for t, rs in sorted(self.rows.items()):
            fields = []
            for r in rs:
                for k in r:
                    if k not in fields:
                        fields.append(k)
            write_csv(V, f"{t}_documentos.csv", sorted(rs, key=lambda r: r["path"]), fields)


REG = Registry()


def pick(items, n=1):
    """In sample mode keep only the first n items of a list (one document of each type)."""
    items = list(items)
    return items[:n] if sample() else items


# ------------------------------------------------------------------ letterhead on Medivalle's own PDFs
def medivalle_letterhead(title_right="", small=False):
    mm = D.mm

    def on_page(c, doc):
        w, h = D.A4
        c.setFillColor(D.colors.HexColor("#0B5E7C"))
        c.rect(0, h - 4 * mm, w, 4 * mm, stroke=0, fill=1)
        c.setFont("Helvetica-Bold", 15)
        c.drawString(18 * mm, h - 17 * mm, "medivalle")
        c.setFillColor(D.colors.HexColor("#3FA7C9"))
        c.circle(18 * mm + c.stringWidth("medivalle", "Helvetica-Bold", 15) + 2.5 * mm, h - 15.6 * mm, 1.6 * mm, stroke=0, fill=1)
        c.setFillColor(D.colors.HexColor("#333333"))
        c.setFont("Helvetica", 6.8)
        c.drawString(18 * mm, h - 21 * mm, D.safe("FORNITURE MEDICALI S.R.L. - Distribuzione dispositivi medici"))
        c.setFont("Helvetica", 6.5)
        c.drawRightString(w - 18 * mm, h - 13 * mm, D.safe(f"{SEDE['indirizzo']} - {SEDE['cap']} {SEDE['comune']} (BO)"))
        c.drawRightString(w - 18 * mm, h - 16.5 * mm, D.safe(f"Tel. {TEL} - Fax {FAX}"))
        c.drawRightString(w - 18 * mm, h - 20 * mm, D.safe(f"{WEB} - PEC {PEC_ADDR}"))
        if title_right:
            c.setFont("Helvetica-Bold", 8)
            c.drawRightString(w - 18 * mm, h - 25 * mm, D.safe(title_right))
        c.setStrokeColor(D.colors.HexColor("#0B5E7C"))
        c.setLineWidth(0.6)
        c.line(18 * mm, h - 27 * mm, w - 18 * mm, h - 27 * mm)
        c.setFont("Helvetica", 5.2)
        c.setFillColor(D.colors.HexColor("#666666"))
        foot = D.safe(LEGAL_FOOTER)
        # two lines
        cut = foot.rfind(" - ", 0, len(foot) // 2 + 20)
        c.drawCentredString(w / 2, 13 * mm, foot[:cut])
        c.drawCentredString(w / 2, 10.5 * mm, foot[cut + 3:])
    return on_page
