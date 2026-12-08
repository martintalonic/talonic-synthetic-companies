"""Shared data and helpers for the K&V (company 02) DATOS generator."""
import csv
import datetime as dt
import hashlib
import json
import os
import random
import re
import sys
import unicodedata
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.dirname(HERE)
if GEN not in sys.path:
    sys.path.insert(0, GEN)

import comun  # noqa: E402
import docs  # noqa: E402
from docs import mm, colors, P, table, kv_table, build_pdf, Spacer, PageBreak, KeepTogether, safe  # noqa: E402,F401

ROOT = os.path.dirname(os.path.dirname(GEN))
CO = os.path.join(ROOT, "02 Kleinert Vogt Praezisionsteile - Alemania")
VERDAD = os.path.join(CO, "_CONTROL", "verdad")
DATOS = os.path.join(CO, "DATOS")

F = {
    "sap": "ERP - SAP Business One",
    "datev": "Contabilidad - DATEV",
    "hubspot": "CRM - HubSpot",
    "outlook": "Correo - Outlook",
    "vertraege": "Archivos - SharePoint/Verträge",
    "zert": "Archivos - SharePoint/Zertifikate",
    "qm": "Archivos - SharePoint/Qualitätsmanagement",
    "einkauf": "Archivos - SharePoint/Einkauf",
    "vertrieb": "Archivos - SharePoint/Vertrieb",
    "ein": "Facturacion - XRechnung ZUGFeRD/Eingangsrechnungen",
    "aus": "Facturacion - XRechnung ZUGFeRD/Ausgangsrechnungen",
    "personio": "RRHH - Personio",
    "teams": "Reuniones - Teams",
}


# Output root: DATOS for the full run, MUESTRAS/02 for the samples (the runner switches it with set_sample_mode).
OUT_ROOT = DATOS
SAMPLE = False
MUESTRAS = os.path.join(os.path.dirname(ROOT), "MUESTRAS", "02")


def set_sample_mode(on=True):
    global OUT_ROOT, SAMPLE
    SAMPLE = on
    OUT_ROOT = MUESTRAS if on else DATOS


def out(key, *parts):
    return os.path.join(OUT_ROOT, F[key], *parts)


def rel(path):
    """Path as stored in the *_documentos.csv tables: 'DATOS/<system>/...'."""
    return "DATOS/" + os.path.relpath(path, OUT_ROOT).replace(os.sep, "/")


# file <-> record registry, written to _CONTROL/verdad/<table>_documentos.csv at the end of a full run
_REG = defaultdict(list)


def register(table, **row):
    """Record which file shows which ground-truth record. `ruta` should be rel(path)."""
    if not SAMPLE:
        _REG[table].append(row)


def write_registries():
    if SAMPLE:
        return {}
    res = {}
    for table, rows in sorted(_REG.items()):
        fields = []
        for r in rows:
            for k in r:
                if k not in fields:
                    fields.append(k)
        if "ruta" in fields:
            fields.remove("ruta")
            fields.append("ruta")
        rows = sorted(rows, key=lambda r: (str(r.get("ruta", "")), str(list(r.values())[0])))
        comun.write_csv(VERDAD, f"{table}_documentos.csv", rows, fields)
        res[table] = len(rows)
    return res


D = dt.date
TD = dt.timedelta
Q2 = Decimal("0.01")
Q4 = Decimal("0.0001")
TODAY = D(2026, 12, 7)
END = D(2026, 11, 30)
# Documents (mail, SharePoint, e-invoices, Teams) concentrate on this window; system exports cover the whole period.
# Key documents from earlier (framework contracts in force, the Hessler case, the Rheintal surcharge...) are added by
# each module explicitly. Change DOC_FROM to extend the light scope.
DOC_FROM = D(2026, 6, 1)
DOC_TO = END


def in_docs(d_):
    if isinstance(d_, str):
        d_ = pd(d_)
    return d_ is not None and DOC_FROM <= d_ <= DOC_TO


def q2(x):
    return Decimal(str(x)).quantize(Q2, ROUND_HALF_UP)


def dec(s):
    return Decimal(s) if s not in (None, "") else Decimal("0")


def pd(s):
    return dt.date.fromisoformat(s) if s else None


def de(x, d=2):
    return docs.num(x, d)


def eur(x, d=2):
    return f"{docs.num(x, d)} €"


def eur_en(x, d=2):
    return f"EUR {docs.num_en(x, d)}"


def dd(d_):
    if isinstance(d_, str):
        d_ = pd(d_)
    return d_.strftime("%d.%m.%Y") if d_ else ""


def qty(x, unit=""):
    """German quantity: integers without decimals, kg with 3 decimals trimmed to what is needed."""
    v = Decimal(str(x))
    if v == v.to_integral():
        s = docs.num(v, 0)
    else:
        s = docs.num(v, 3).rstrip("0").rstrip(",")
    return f"{s} {unit}".strip()


MONTHS_DE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober",
             "November", "Dezember"]
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
             "November", "December"]
WD_DE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]


def mon_de(y, m):
    return f"{MONTHS_DE[m - 1]} {y}"


def rng(*key):
    return random.Random("kv02|" + "|".join(map(str, key)))


def hnum(*key, mod=10 ** 9):
    return int(hashlib.sha1("|".join(map(str, key)).encode()).hexdigest(), 16) % mod


def translit(s):
    s = s.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("Ä", "Ae").replace("Ö", "Oe") \
        .replace("Ü", "Ue").replace("ß", "ss")
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()


def is_bd(d_):
    return d_.weekday() < 5 and d_ not in comun.HOL_DE_BW


def add_bd(d_, n):
    while n > 0:
        d_ += TD(days=1)
        if is_bd(d_):
            n -= 1
    return d_


def bd_on_or_after(d_):
    while not is_bd(d_):
        d_ += TD(days=1)
    return d_


SHUTDOWNS = [(D(2025, 8, 4), D(2025, 8, 15)), (D(2025, 12, 22), D(2026, 1, 2)), (D(2026, 8, 3), D(2026, 8, 14))]


def in_shutdown(d_):
    return any(a <= d_ <= b for a, b in SHUTDOWNS)


def at(d_, hh, mi=0, tz=docs.TZ_DE):
    return dt.datetime(d_.year, d_.month, d_.day, hh, mi, tzinfo=tz)


def worktime(d_, r, start=7, end=17):
    """A plausible office timestamp on date d_."""
    h_ = r.randint(start, end - 1)
    return at(d_, h_, r.randint(0, 59))


# ---------------------------------------------------------------- data
def _read(name):
    with open(os.path.join(VERDAD, name + ".csv"), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


class _V:
    def __init__(self):
        self._c = {}

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        if name not in self._c:
            self._c[name] = _read(name)
        return self._c[name]


V = _V()
EMPRESA = json.load(open(os.path.join(VERDAD, "empresa.json"), encoding="utf-8"))


def by(rows, key):
    return {r[key]: r for r in rows}


def group(rows, key):
    g = defaultdict(list)
    for r in rows:
        g[r[key]].append(r)
    return g


@lru_cache(None)
def IDX():
    """Indices over the ground truth, built once."""
    x = {}
    x["cli"] = by(V.clientes, "code")
    x["prov"] = by(V.proveedores, "code")
    x["art"] = by(V.articulos, "artikel")
    x["emp"] = by(V.empleados, "personalnummer")
    x["org"] = by(V.organigrama, "id")
    x["emp_by_org"] = {e["org_id"]: e for e in V.empleados if e["org_id"]}
    x["hs_comp"] = by(V.hubspot_empresas, "hubspot_id")
    x["hs_cont_by_comp"] = group(V.hubspot_contactos, "firma")
    x["deals"] = by(V.hubspot_deals, "deal_id")
    x["ofertas"] = by(V.ofertas, "angebot")
    x["fv"] = by(V.facturas_venta, "beleg")
    x["fvl"] = group(V.facturas_venta_lineas, "beleg")
    x["fc"] = by(V.facturas_compra, "sap_beleg")
    x["fcl"] = group(V.facturas_compra_lineas, "sap_beleg")
    x["pv"] = by(V.pedidos_venta, "auftrag")
    x["pvl"] = group(V.pedidos_venta_lineas, "auftrag")
    x["en"] = by(V.entregas, "lieferschein")
    x["enl"] = group(V.entregas_lineas, "lieferschein")
    x["pc"] = group(V.pedidos_compra, "bestellung")
    x["rc"] = group(V.recepciones, "wareneingang")
    x["contracts"] = by(V.contratos, "vertrag_nr")
    x["precios"] = group(V.precios, "kunde")
    x["cobros_ap"] = group(V.cobros_aplicaciones, "zahlung")
    x["cobros"] = by(V.cobros, "zahlung")
    x["pagos"] = by(V.pagos, "zahlung")
    x["datev"] = {r["sap_code"]: r for r in V.datev_konten}
    x["mtz"] = by(V.mtz_tarifas, "monat")
    # delivery -> invoice
    inv_of_ls = {}
    for f in V.facturas_venta:
        if f["art"] == "RE" and f["status"] != "storniert":
            for ls in f["lieferscheine"].split("|"):
                if ls:
                    inv_of_ls[ls] = f["beleg"]
    x["inv_of_ls"] = inv_of_ls
    # receipt -> invoice(s)
    return x


# ---------------------------------------------------------------- K&V itself
KV = {
    "name": "Kleinert & Vogt Präzisionsteile GmbH",
    "short": "Kleinert & Vogt",
    "street": "Max-Planck-Straße 22",
    "plz": "72766",
    "city": "Reutlingen",
    "country": "DE",
    "tel": "+49 7121 9480-0",
    "fax": "+49 7121 9480-199",
    "web": "www.kv-praezision.de",
    "mail": "info@kv-praezision.de",
    "domain": "kv-praezision.de",
    "ust": "DE146972358",
    "stnr": "78012/34567",
    "hrb": "HRB 731524",
    "court": "Amtsgericht Stuttgart",
    "gf": "Dr. Andreas Kleinert, Sabine Vogt",
    "bank": "Echaz-Alb Bank eG",
    "iban": "DE42 6409 0180 4718 2033 00",
    "bic": "ECHADES1XXX",
    "gln": "4260731524006",
}
KV_ADDR_LINE = f"{KV['name']} · {KV['street']} · {KV['plz']} {KV['city']}"
INVOICE_INBOX = "rechnungseingang@kv-praezision.de"


def kv_email(name):
    n = re.sub(r"^(Dr\.|Prof\.)\s+", "", name).strip()
    parts = translit(n).lower().replace(" ", ".")
    return f"{parts}@{KV['domain']}"


@lru_cache(None)
def person(key):
    """key: org id (kv07) or 'P1207' or a Personio number '1207'. Returns a dict with name, title, email, phone."""
    X = IDX()
    if key.startswith("kv"):
        e = X["emp_by_org"].get(key)
        o = X["org"][key]
        name, title = o["name"], o["title_local"]
        pnr = e["personalnummer"] if e else ""
        dept = e["abteilung"] if e else ""
    else:
        pnr = key[1:] if key.startswith("P") else key
        e = X["emp"][pnr]
        name, title, dept = e["name"], e["position"].replace("/in", "").replace("Manager", "Manager"), e["abteilung"]
        if e["geschlecht"] == "w" and e["position"].endswith("/in"):
            title = e["position"].replace("/in", "in")
        else:
            title = e["position"].replace("/in", "")
        if e["org_id"]:
            title = X["org"][e["org_id"]]["title_local"]
    ext = 200 + hnum("ext", pnr or name, mod=700)
    plain = re.sub(r"^(Dr\.|Prof\.)\s+", "", name)
    first, last = plain.split(" ", 1) if " " in plain else (plain, "")
    return {"key": key, "pnr": pnr, "name": name, "first": first, "last": last, "title": title, "dept": dept,
            "email": kv_email(name), "tel": f"+49 7121 9480-{ext}",
            "mobile": f"+49 1{hnum('mob', name, mod=3) + 51} {hnum('mobn', name, mod=9000000) + 1000000}",
            "addr": docs.addr(name, kv_email(name))}


def kv_signature(key, lang="de", mobile=False, short=False):
    p = person(key)
    greet = "Mit freundlichen Grüßen" if lang == "de" else "Best regards"
    if short:
        return f"{greet}\n{p['first']} {p['last']}"
    lines = [greet, "", p["name"], p["title"] if lang == "de" else p["title"], "",
             KV["name"], f"{KV['street']} · {KV['plz']} {KV['city']}" + (" · Germany" if lang == "en" else ""),
             f"Tel. {p['tel']}" + (f" · Mobil {p['mobile']}" if mobile else ""),
             f"{p['email']} · {KV['web']}", "",
             f"Geschäftsführer: {KV['gf']} · Sitz Reutlingen · {KV['court']} {KV['hrb']} · USt-IdNr. {KV['ust']}"]
    return "\n".join(lines)


# ---------------------------------------------------------------- customers & contacts
def cust(code):
    return IDX()["cli"][code]


def cust_contacts(code):
    c = cust(code)
    return IDX()["hs_cont_by_comp"].get(c["hubspot_id"], [])


ROLE_PREF = {
    "einkauf": ["Einkauf", "Strategischer Einkauf"],
    "strategisch": ["Strategischer Einkauf", "Einkauf"],
    "qm": ["Qualitätsmanagement", "Einkauf"],
    "logistik": ["Logistik/Disposition", "Einkauf"],
    "kreditoren": ["Kreditorenbuchhaltung", "Einkauf"],
    "technik": ["Entwicklung/Konstruktion", "Qualitätsmanagement", "Einkauf"],
}


def contact_of(code, role="einkauf"):
    """A customer contact dict(name, email, role); generated deterministically if HubSpot has none for the role."""
    cs = cust_contacts(code)
    for want in ROLE_PREF[role]:
        for c_ in cs:
            if c_["rolle"] == want:
                return {"name": c_["name"], "email": c_["email"], "role": c_["rolle"]}
    c = cust(code)
    r = rng("cc", code, role)
    first = r.choice(comun.DE_FIRST_F + comun.DE_FIRST_M)
    last = r.choice(comun.DE_LAST)
    if role == "kreditoren":
        return {"name": f"{first} {last}", "email": f"buchhaltung@{c['domain']}", "role": "Kreditorenbuchhaltung"}
    return {"name": f"{first} {last}", "email": f"{translit(first).lower()}.{translit(last).lower()}@{c['domain']}",
            "role": {"einkauf": "Einkauf", "qm": "Qualitätsmanagement", "logistik": "Disposition"}.get(role, "Einkauf")}


def cust_phone(code):
    c = cust(code)
    return phone_for(c["plz"], c["land"], code)


AREA = {"70": "0711", "71": "07031", "72": "07121", "73": "07161", "74": "07131", "75": "07231", "76": "0721",
        "77": "0781", "78": "07461", "79": "0761", "88": "0751", "89": "0731", "84": "0871", "56": "02602",
        "58": "02331", "54": "0651", "60": "069", "80": "089", "90": "0911", "97": "0931", "68": "0621",
        "66": "0681", "67": "0631", "69": "06221", "63": "06021", "64": "06151", "55": "06131", "57": "0271",
        "59": "02381", "40": "0211", "44": "0231", "45": "0201", "50": "0221", "51": "0214", "52": "0241",
        "53": "0228", "86": "0821", "87": "0831", "91": "0911", "92": "0961", "93": "0941", "94": "0851",
        "95": "0921", "96": "0951", "98": "03681", "99": "0361", "30": "0511", "20": "040", "10": "030"}


def phone_for(plz, land, seed):
    r = rng("tel", seed)
    if land == "AT":
        return f"+43 732 {r.randint(200000, 899999)}"
    if land == "CH":
        return f"+41 71 {r.randint(200, 899)} {r.randint(10, 99)} {r.randint(10, 99)}"
    if land == "CZ":
        return f"+420 5{r.randint(10, 49)} {r.randint(100, 999)} {r.randint(100, 999)}"
    if land == "IT":
        return f"+39 0{r.randint(30, 59)} {r.randint(1000000, 9999999)}"
    ac = AREA.get(str(plz)[:2], "07" + str(r.randint(121, 499)))
    return f"+49 {ac[1:]} {r.randint(10, 99)}{r.randint(100, 999)}-{r.choice(['0', '0', '0', '10', '100'])}"


STREETS = ["Industriestraße", "Gewerbestraße", "Robert-Bosch-Straße", "Daimlerstraße", "Carl-Zeiss-Straße",
           "Siemensstraße", "Im Gewerbegebiet", "Bahnhofstraße", "Hauptstraße", "Werkstraße", "Max-Eyth-Straße",
           "Gutenbergstraße", "Benzstraße", "Raiffeisenstraße", "Ferdinand-Porsche-Straße", "Otto-Hahn-Straße",
           "Wilhelm-Maybach-Straße", "Talstraße", "Mühlweg", "Am Neckar", "Lindenstraße", "Kelterstraße",
           "Röntgenstraße", "Einsteinstraße", "Steinbeisstraße", "Kanalstraße", "Uhlandstraße", "Schillerstraße",
           "In den Seewiesen", "Hölderlinweg", "Lerchenstraße", "Ziegeleistraße", "Sägewerkstraße", "Am Bahndamm"]


@lru_cache(None)
def supplier(code):
    """Supplier master data enriched with what a letterhead needs (deterministic per supplier)."""
    s = dict(IDX()["prov"][code])
    r = rng("sup", code)
    s["street"] = f"{r.choice(STREETS)} {r.randint(1, 140)}"
    if code == "S001":
        s["street"] = "Fabrikstraße 31"
    s["tel"] = phone_for(s["plz"], s["land"], code)
    s["fax"] = re.sub(r"-\d+$", "-99", s["tel"]) if s["land"] == "DE" else ""
    s["web"] = "www." + s["domain"]
    legal = s["name"]
    if "e.K." in legal:
        owner = legal.split(" e.K.")[0].split()[-1]
        s["gf"] = f"Inh. {r.choice(comun.DE_FIRST_M + comun.DE_FIRST_F)} {owner}"
        s["hrb"] = f"HRA {r.randint(200000, 799999)}"
    elif "mbB" in legal or "PartG" in legal:
        s["gf"] = "Partner: " + ", ".join(f"{r.choice(comun.DE_FIRST_M + comun.DE_FIRST_F)} {n}" for n in
                                         re.findall(r"([A-ZÄÖÜ][a-zäöüß]+)(?= &| PartG| mbB)", legal)[:2])
        s["hrb"] = f"PR {r.randint(100, 999)}"
    elif "Zweckverband" in legal:
        s["gf"] = f"Verbandsvorsitzender {r.choice(comun.DE_FIRST_M)} {r.choice(comun.DE_LAST)}"
        s["hrb"] = ""
    else:
        n = r.choice([1, 1, 2])
        s["gf"] = ", ".join(f"{r.choice(comun.DE_FIRST_M + comun.DE_FIRST_F)} {r.choice(comun.DE_LAST)}"
                            for _ in range(n))
        s["hrb"] = f"{'HRA' if 'Co. KG' in legal else 'HRB'} {r.randint(100000, 799999)}"
    courts = {"7": "Amtsgericht Stuttgart", "8": "Amtsgericht Ulm", "5": "Amtsgericht Koblenz",
              "6": "Amtsgericht Mannheim"}
    courts2 = {"58": "Amtsgericht Hagen", "57": "Amtsgericht Siegen", "59": "Amtsgericht Hamm", "50": "Amtsgericht Köln",
               "51": "Amtsgericht Köln", "52": "Amtsgericht Aachen", "53": "Amtsgericht Bonn", "54": "Amtsgericht Wittlich",
               "55": "Amtsgericht Mainz", "60": "Amtsgericht Frankfurt am Main", "63": "Amtsgericht Aschaffenburg",
               "64": "Amtsgericht Darmstadt", "66": "Amtsgericht Saarbrücken", "67": "Amtsgericht Ludwigshafen",
               "80": "Amtsgericht München", "81": "Amtsgericht München", "84": "Amtsgericht Landshut",
               "86": "Amtsgericht Augsburg", "87": "Amtsgericht Kempten", "90": "Amtsgericht Nürnberg",
               "91": "Amtsgericht Fürth", "93": "Amtsgericht Regensburg", "97": "Amtsgericht Würzburg",
               "76": "Amtsgericht Mannheim", "77": "Amtsgericht Freiburg", "78": "Amtsgericht Freiburg",
               "79": "Amtsgericht Freiburg", "88": "Amtsgericht Ulm", "89": "Amtsgericht Ulm"}
    s["court"] = courts2.get(s["plz"][:2]) or courts.get(s["plz"][0], "Amtsgericht Stuttgart")
    if s["land"] == "AT":
        s["court"], s["hrb"] = "Landesgericht Linz", f"FN {r.randint(100000, 599999)}{r.choice('abcdhkmpsv')}"
    if s["land"] == "IT":
        s["court"], s["hrb"] = "Registro Imprese", f"REA {r.randint(100000, 999999)}"
    if s["land"] == "CH":
        s["court"], s["hrb"] = "Handelsregister", f"CHE-{r.randint(100, 999)}.{r.randint(100, 999)}.{r.randint(100, 999)}"
    s["kdnr"] = f"{r.choice(['', 'KD-', '1', '20', 'K'])}{r.randint(10000, 89999)}"  # K&V's customer number there
    s["bank"] = r.choice(["Kreissparkasse", "Volksbank", "Sparkasse", "Commerzbank", "Deutsche Bank", "BW-Bank",
                          "Raiffeisenbank"]) + " " + s["ort"].split("/")[0].split(" am ")[0].split(" an der ")[0]
    if s["land"] != "DE":
        s["bank"] = {"AT": "Oberbank Linz", "IT": "Banca Popolare", "CH": "St. Galler Kantonalbank"}.get(s["land"], "Bank")
    s["layout"] = hnum("layout", code, mod=6)
    s["contact"] = f"{r.choice(comun.DE_FIRST_F + comun.DE_FIRST_M)} {r.choice(comun.DE_LAST)}"
    s["contact_mail"] = f"{translit(s['contact'].split()[0]).lower()}.{translit(s['contact'].split()[1]).lower()}@{s['domain']}"
    s["sales_contact"] = f"{r.choice(comun.DE_FIRST_F + comun.DE_FIRST_M)} {r.choice(comun.DE_LAST)}"
    s["sales_mail"] = f"{translit(s['sales_contact'].split()[0]).lower()}.{translit(s['sales_contact'].split()[1]).lower()}@{s['domain']}"
    s["billing_mail"] = r.choice(["rechnung", "rechnungen", "buchhaltung", "invoice", "faktura"]) + "@" + s["domain"]
    s["ls_prefix"] = r.choice(["LS", "LS-", "Lief.", "", "DN"])
    s["short"] = re.sub(r"\s+(GmbH & Co\. KG|GmbH|e\.K\.|AG|PartG mbB|mbB)$", "", s["name"])
    return s


def supplier_ls(code, we):
    s = supplier(code)
    return f"{s['ls_prefix']}{hnum('ls', code, we, mod=900000) + 100000}"


def sap_supplier_cardcode(code):
    return IDX()["prov"][code]["sap_code"]


# ---------------------------------------------------------------- customer prices (SAP side)
def sap_price(kunde, artikel, day, menge=None):
    """Unit price SAP would use on `day` for kunde/artikel, incl. quantity scale where the customer has one."""
    rows = [r for r in IDX()["precios"].get(kunde, []) if r["artikel"] == artikel and r["quelle"].startswith("SAP")]
    if not rows:
        a = IDX()["art"].get(artikel)
        return dec(a["grundpreis_2025"]) if a else Decimal("0")
    rows.sort(key=lambda r: r["gueltig_ab"])
    cur = rows[0]
    for r in rows:
        if r["gueltig_ab"] <= day.isoformat():
            cur = r
    p = dec(cur["grundpreis"])
    if cur["staffel"] and menge is not None:
        m = Decimal(str(menge))
        if m < 500:
            p = p * Decimal("1.12")
        elif m < 1000:
            p = p * Decimal("1.06")
    return p.quantize(Q4, ROUND_HALF_UP)


# ---------------------------------------------------------------- PDF letterheads
def kv_logo(c, x, y, s=1.0):
    c.saveState()
    c.setFillColor(colors.HexColor("#123B6D"))
    c.rect(x, y, 15 * mm * s, 15 * mm * s, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 13 * s)
    c.drawCentredString(x + 7.5 * mm * s, y + 5.2 * mm * s, "K&V")
    c.setFillColor(colors.HexColor("#123B6D"))
    c.setFont("Helvetica-Bold", 12.5 * s)
    c.drawString(x + 18 * mm * s, y + 8.4 * mm * s, "KLEINERT & VOGT")
    c.setFont("Helvetica", 7.6 * s)
    c.setFillColor(colors.HexColor("#4A5A6A"))
    c.drawString(x + 18 * mm * s, y + 4.2 * mm * s, "Präzisionsteile GmbH · Reutlingen")
    c.restoreState()


def kv_page(title_right=None, lang="de", footer=True):
    """on_page callback with K&V letterhead and DIN-style footer."""
    def _p(c, doc):
        W, H = doc.pagesize
        kv_logo(c, 18 * mm, H - 27 * mm)
        c.setFont("Helvetica", 7)
        c.setFillColor(colors.HexColor("#4A5A6A"))
        c.drawRightString(W - 18 * mm, H - 16 * mm, f"{KV['street']} · {KV['plz']} {KV['city']}" + (" · Germany" if lang == "en" else ""))
        c.drawRightString(W - 18 * mm, H - 19.5 * mm, f"Tel. {KV['tel']} · {KV['mail']} · {KV['web']}")
        if title_right:
            c.setFont("Helvetica-Bold", 8)
            c.drawRightString(W - 18 * mm, H - 24 * mm, safe(title_right))
        if doc.page == 1:
            c.setFont("Helvetica", 6.3)
            c.setFillColor(colors.HexColor("#333333"))
            c.drawString(20 * mm, H - 47 * mm, safe(KV_ADDR_LINE))
            c.setLineWidth(0.3)
            c.line(20 * mm, H - 47.8 * mm, 105 * mm, H - 47.8 * mm)
        if footer:
            c.setStrokeColor(colors.HexColor("#123B6D"))
            c.setLineWidth(0.6)
            c.line(18 * mm, 19 * mm, W - 18 * mm, 19 * mm)
            c.setFont("Helvetica", 6.2)
            c.setFillColor(colors.HexColor("#333333"))
            cols = [
                [KV["name"], KV["street"], f"{KV['plz']} {KV['city']}"],
                [("Geschäftsführer:" if lang == "de" else "Managing directors:"), KV["gf"], f"{KV['court']} {KV['hrb']}"],
                [f"USt-IdNr. {KV['ust']}", f"St.-Nr. {KV['stnr']}", "IATF 16949 · ISO 9001 · ISO 14001"],
                [KV["bank"], f"IBAN {KV['iban']}", f"BIC {KV['bic']}"],
            ]
            xs = [18 * mm, 63 * mm, 112 * mm, 152 * mm]
            for x, col in zip(xs, cols):
                for i, t in enumerate(col):
                    c.drawString(x, 15.5 * mm - i * 2.8 * mm, safe(t))
    return _p


def address_block(lines, w=85 * mm):
    return table([[l] for l in lines], [w], header=False, grid=False, font_size=9, pad=0.6)


def info_block(pairs, w=(30 * mm, 42 * mm), size=8):
    return table([[a, b] for a, b in pairs], list(w), header=False, grid=False, font_size=size, pad=0.8)


def head_row(addr_lines, info_pairs, info_w=(30 * mm, 44 * mm)):
    """Address window (left) + info block (right), DIN 5008 style. Use with top margin ~50 mm."""
    return table([[address_block(addr_lines), info_block(info_pairs, info_w)]], [98 * mm, 76 * mm], header=False,
                 grid=False, pad=0)


def cust_addr_lines(code, attn=None):
    c = cust(code)
    land = {"DE": "", "AT": "ÖSTERREICH", "CH": "SCHWEIZ", "CZ": "CZECH REPUBLIC"}.get(c["land"], c["land"])
    plz = c["plz"] if c["land"] == "DE" else (f"{'A' if c['land'] == 'AT' else 'CH' if c['land'] == 'CH' else 'CZ'}-{c['plz']}")
    lines = [c["name"]]
    if attn:
        lines.append(attn)
    lines += [c["strasse"], f"{plz} {c['ort']}"]
    if land:
        lines.append(land)
    return lines


def kv_addr_lines(attn=None):
    l = [KV["name"]]
    if attn:
        l.append(attn)
    return l + [KV["street"], f"{KV['plz']} {KV['city']}"]


def sup_addr(s):
    return f"{s['street']}, {s['plz']} {s['ort']}"


# ---------------------------------------------------------------- misc
def write_csv_de(path, header, rows, sep=";", encoding="utf-8-sig"):
    docs.write_text(path, docs.csv_text([header] + rows, sep=sep), encoding=encoding)
    return len(rows)


def file_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def count_files(folder):
    n, size = 0, 0
    for dp, dn, fn in os.walk(folder):
        for f in fn:
            n += 1
            size += os.path.getsize(os.path.join(dp, f))
    return n, size
