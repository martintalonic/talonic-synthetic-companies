"""Delorme & Vasseur Conseil (04): ground-truth loading, paths, French formats and shared helpers for DATOS."""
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
CO = os.path.join(ROOT, "04 Delorme Vasseur Conseil - Francia")
V = os.path.join(CO, "_CONTROL", "verdad")
CTRL = os.path.join(CO, "_CONTROL")
DATOS = os.path.join(CO, "DATOS")
MUESTRAS = os.path.join(os.path.dirname(ROOT), "MUESTRAS", "04")

_STATE = {"root": DATOS, "sample": False}
DOCS = []  # one row per generated file (written to verdad/documentos.csv on a full run)

TODAY = dt.date(2026, 12, 7)
START = dt.date(2026, 6, 1)
END = dt.date(2026, 11, 30)
Q2 = Decimal("0.01")
ZERO = Decimal("0")


def set_root(path, sample=False):
    _STATE["root"] = path
    _STATE["sample"] = sample
    DOCS.clear()


def sample():
    return _STATE["sample"]


def out(*parts):
    return os.path.join(_STATE["root"], *parts)


def rel(path):
    return os.path.relpath(path, _STATE["root"]).replace(os.sep, "/")


def reg(path, system, tipo, ref="", client="", mission="", fecha="", nota=""):
    DOCS.append(dict(path=rel(path), system=system, tipo=tipo, ref=ref, client=client, mission=mission,
                     fecha=str(fecha or ""), nota=nota))


def R(*keys):
    return random.Random(D.h("dv04", *keys, n=16))


def rows(name):
    with open(os.path.join(V, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def dd(s):
    return dt.date.fromisoformat(s) if s else None


def dec(s):
    return Decimal(s or "0")


def money(s):
    return Decimal(s or "0").quantize(Q2, ROUND_HALF_UP)


# ------------------------------------------------------------------ French formats
NB = " "


def nfr(x, dec_=2):
    """1234567.8 -> '1 234 567,80' (non-breaking space for thousands)."""
    return D.num(x, dec_, NB, ",")


def eur(x, dec_=2):
    return f"{nfr(x, dec_)}{NB}€"


def nfr_plain(x, dec_=2):
    return D.num(x, dec_, " ", ",")


def fd(d):
    return d.strftime("%d/%m/%Y") if d else ""


MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre",
        "décembre"]
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]


def flong(d):
    return f"{'1er' if d.day == 1 else d.day} {MOIS[d.month - 1]} {d.year}"


def mois(y, m, cap=False):
    s = f"{MOIS[m - 1]} {y}"
    return s[0].upper() + s[1:] if cap else s


def pct(x):
    return f"{nfr(x, 0 if Decimal(x) == int(Decimal(x)) else 1)}{NB}%"


# ------------------------------------------------------------------ ground truth
EMP = json.load(open(os.path.join(V, "empresa.json"), encoding="utf-8"))
PEO = {r["id"]: r for r in rows("personas.csv")}
CLI = {r["code"]: r for r in rows("clientes.csv")}
for _c in CLI.values():
    _c["short"] = _c["name_sharepoint"]
    _c["domain"] = _c["contact_email"].split("@")[1]
MIS = {r["code"]: r for r in rows("misiones.csv")}
TE = rows("harvest_temps.csv")
EXP = rows("harvest_frais.csv")
INV = rows("factures_clients.csv")
INV_BY = {r["number"]: r for r in INV}
INVL = defaultdict(list)
for _l in rows("factures_clients_lignes.csv"):
    INVL[_l["invoice"]].append(_l)
PAY = rows("encaissements.csv")
CHD = rows("chorus_depots.csv")
CHS = rows("chorus_statuts.csv")
ENG = rows("engagements.csv")
SUP = {r["code"]: r for r in rows("fournisseurs.csv")}
SINV = rows("factures_fournisseurs.csv")
PAIE = rows("paie.csv")
GL = rows("ecritures.csv")
BAL = rows("balance.csv")
HECHOS = {r["id"]: r for r in rows("hechos_correo.csv")}
REUN = rows("reuniones.csv")
EVENTS = rows("eventos.csv")

DOMAIN = EMP["email_domain"]
SIREN = EMP["siren"]
COMPANY_FULL = "Delorme & Vasseur Conseil"
ADDR = f"{EMP['address']}, {EMP['cp']} {EMP['city']}"


def pname(pid):
    return PEO[pid]["name"]


def first(pid):
    return PEO[pid]["name"].split(" ")[0]


def email(pid):
    return PEO[pid]["email"]


def addr_of(pid):
    return D.addr(pname(pid), email(pid))


def title(pid):
    return PEO[pid]["title"]


GRADE_LABEL = {"ASS": "Associé", "DM": "Directeur de mission", "CS": "Consultant senior", "C": "Consultant", "A": "Analyste"}


def grade_label(pid):
    p = PEO[pid]
    g = p["grade"]
    if p["sex"] == "F":
        return {"ASS": "Associée", "DM": "Directrice de mission", "CS": "Consultante senior", "C": "Consultante",
                "A": "Analyste"}.get(g, p["title"])
    return GRADE_LABEL.get(g, p["title"])


def fmt_siren(s):
    return f"{s[:3]} {s[3:6]} {s[6:9]}"


def fmt_siret(s):
    return f"{s[:3]} {s[3:6]} {s[6:9]} {s[9:]}"


def fmt_iban(s):
    return " ".join(s[i:i + 4] for i in range(0, len(s), 4))


def client_contact_email(code):
    return CLI[code]["contact_email"]


def client_addr(code):
    c = CLI[code]
    return f"{c['address']}, {c['cp']} {c['city']}"


MENTIONS = ("Paiement par virement à réception de facture, au plus tard à la date d'échéance indiquée. "
            "Pas d'escompte pour paiement anticipé. En cas de retard de paiement, des pénalités de retard sont exigibles "
            "au taux de trois fois le taux d'intérêt légal en vigueur, ainsi qu'une indemnité forfaitaire pour frais de "
            "recouvrement de 40 € (articles L. 441-10 et D. 441-5 du Code de commerce).")
MENTIONS_PUBLIC = ("Paiement par virement dans le délai global de paiement de {n} jours à compter de la réception de la "
                   "facture dans Chorus Pro (articles L. 2192-10 et R. 2192-10 et suivants du Code de la commande publique). "
                   "Tout retard ouvre droit de plein droit à des intérêts moratoires au taux de la BCE majoré de huit points "
                   "et à l'indemnité forfaitaire pour frais de recouvrement de 40 €.")
LEGAL_FOOTER = (f"{COMPANY_FULL} - SAS au capital de 150 000 € - {ADDR} - RCS Lyon {fmt_siren(SIREN)} - "
                f"SIRET {fmt_siret(EMP['siret'])} - TVA {EMP['tva']} - NAF {EMP['naf']}")

# brand
TEAL = "#1F4E5A"
GOLD = "#B8893B"
LIGHT = "#E9EEF0"


def letterhead(c, doc, small=False, title_right=""):
    """D&V letterhead for reportlab pages."""
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    w, h = doc.pagesize
    c.setFillColor(colors.HexColor(TEAL))
    c.setFont("Times-Bold", 15 if not small else 12)
    c.drawString(18 * mm, h - 17 * mm, "DELORME & VASSEUR")
    c.setFillColor(colors.HexColor(GOLD))
    c.setFont("Helvetica", 7.5)
    c.drawString(18 * mm, h - 21.5 * mm, "C O N S E I L   ·   S T R A T É G I E   &   T R A N S F O R M A T I O N")
    c.setStrokeColor(colors.HexColor(GOLD))
    c.setLineWidth(0.8)
    c.line(18 * mm, h - 24 * mm, w - 18 * mm, h - 24 * mm)
    if title_right:
        c.setFillColor(colors.HexColor("#555555"))
        c.setFont("Helvetica", 7.5)
        c.drawRightString(w - 18 * mm, h - 17 * mm, D.safe(title_right))
    c.setFont("Helvetica", 6)
    c.setFillColor(colors.HexColor("#666666"))
    c.drawCentredString(w / 2, 11 * mm, D.safe(LEGAL_FOOTER))


def ensure(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path


def tz_paris():
    from zoneinfo import ZoneInfo
    return ZoneInfo("Europe/Paris")


def at(d, hh, mm_=0):
    return dt.datetime(d.year, d.month, d.day, hh, mm_, tzinfo=tz_paris())


def write_docs_table():
    """Full run only: one row per generated file."""
    if sample():
        return
    p = os.path.join(V, "documentos.csv")
    fields = ["path", "system", "tipo", "ref", "client", "mission", "fecha", "nota"]
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(fields)
        for r in sorted(DOCS, key=lambda r: r["path"]):
            w.writerow([r[k] for k in fields])
