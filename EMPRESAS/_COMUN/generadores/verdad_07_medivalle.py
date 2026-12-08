#!/usr/bin/env python3
"""Ground truth for 07 Medivalle Forniture Medicali S.r.l. (see _CONTROL/ficha.md).

Writes CSV/JSON tables to 07 .../_CONTROL/verdad. Deterministic (fixed seed), standard library + comun.py only.
Usage: python3 _COMUN/generadores/verdad_07_medivalle.py [EMPRESAS_ROOT]

Money is EUR. Prices of cheap consumables have 4 decimals (as on the invoices); line totals are rounded to cents.
The period is a parameter (PERIOD_START, PERIOD_END): the simulation runs month by month inside it.
"""
import json
import os
import random
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP, ROUND_CEILING

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import (D, TD, money, months, month_end, is_bd, next_bd, iban, write_csv, write_json,  # noqa: E402
                   default_root, de_vat)

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else default_root(__file__)
CO = os.path.join(ROOT, "07 Medivalle Forniture Medicali - Italia")
OUT = os.path.join(CO, "_CONTROL", "verdad")
SEED = 2007
PERIOD_START, PERIOD_END = D(2026, 6, 1), D(2026, 11, 30)
EXPORT = D(2026, 12, 7)
MONTHS = months(PERIOD_START.year, PERIOD_START.month, PERIOD_END.year, PERIOD_END.month)
Q2, Q4 = Decimal("0.01"), Decimal("0.0001")
ZERO = Decimal("0")


def R(*k):
    """Random generator per item: independent of the order in which things are generated."""
    return random.Random("|".join(map(str, (SEED,) + k)))


def m2(x):
    return Decimal(str(x)).quantize(Q2, ROUND_HALF_UP)


def p4(x):
    return Decimal(str(x)).quantize(Q4, ROUND_HALF_UP)


def it_money(x):
    s = f"{Decimal(x):,.2f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


# ------------------------------------------------------------------ calendar (Italy + Bologna's patron saint, 4 Oct)
HOL_IT = {D(*x) for x in [
    (2026, 1, 1), (2026, 1, 6), (2026, 4, 5), (2026, 4, 6), (2026, 4, 25), (2026, 5, 1), (2026, 6, 2), (2026, 8, 15),
    (2026, 10, 4), (2026, 11, 1), (2026, 12, 8), (2026, 12, 25), (2026, 12, 26),
    (2027, 1, 1), (2027, 1, 6), (2027, 3, 28), (2027, 3, 29), (2027, 4, 25), (2027, 5, 1), (2027, 6, 2)]}
# warehouse closed for the August break (no shipments, no receipts)
AUG_CLOSED = {D(2026, 8, d) for d in range(10, 22)}
HK = HOL_IT | AUG_CLOSED


def bd(d):
    return next_bd(d, HK)


def add_bd(d, n):
    while n > 0:
        d += TD(days=1)
        if is_bd(d, HK):
            n -= 1
    return d


def bdays_in(y, m):
    out, d = [], D(y, m, 1)
    while d.month == m:
        if is_bd(d, HK):
            out.append(d)
        d += TD(days=1)
    return out


def fine_mese_plus(d, days):
    """'gg d.f.f.m.': invoice date + days, then end of that month."""
    x = d + TD(days=days)
    return month_end(x.year, x.month)


# ------------------------------------------------------------------ Italian identifiers
def piva(body10):
    s = 0
    for i, c in enumerate(body10):
        v = int(c)
        if i % 2 == 1:
            v *= 2
            if v > 9:
                v -= 9
        s += v
    return body10 + str((10 - s % 10) % 10)


def piva_rand(rng, office):
    return piva(f"{rng.randint(1000000, 3999999):07d}{office}")


_ODD = [1, 0, 5, 7, 9, 13, 15, 17, 19, 21, 2, 4, 18, 20, 11, 3, 6, 8, 12, 14, 16, 10, 22, 25, 24, 23]


def iban_it(abi, cab, conto):
    s = abi + cab + conto
    t = 0
    for i, ch in enumerate(s):
        v = int(ch) if ch.isdigit() else ord(ch.upper()) - 65
        t += _ODD[v] if i % 2 == 0 else v
    return iban("IT", chr(65 + t % 26) + abi + cab + conto)


_MONTH_CF = "ABCDEHLMPRST"
_ODD_CF = {**{str(i): v for i, v in enumerate([1, 0, 5, 7, 9, 13, 15, 17, 19, 21])},
           **{chr(65 + i): v for i, v in enumerate(_ODD)}}
_EVEN_CF = {**{str(i): i for i in range(10)}, **{chr(65 + i): i for i in range(26)}}


def _cons(s):
    s = s.upper().replace(" ", "").replace("'", "")
    for a, b in (("À", "A"), ("È", "E"), ("É", "E"), ("Ì", "I"), ("Ò", "O"), ("Ù", "U")):
        s = s.replace(a, b)
    c = [x for x in s if x.isalpha() and x not in "AEIOU"]
    v = [x for x in s if x in "AEIOU"]
    return c, v


def cf_persona(nome, cognome, nascita, sesso, belfiore):
    c, v = _cons(cognome)
    sur = (c + v + ["X"] * 3)[:3]
    c, v = _cons(nome)
    nm = [c[0], c[2], c[3]] if len(c) >= 4 else (c + v + ["X"] * 3)[:3]
    day = nascita.day + (40 if sesso == "F" else 0)
    body = "".join(sur) + "".join(nm) + f"{nascita.year % 100:02d}" + _MONTH_CF[nascita.month - 1] + f"{day:02d}" + belfiore
    t = sum(_ODD_CF[ch] if i % 2 == 0 else _EVEN_CF[ch] for i, ch in enumerate(body))
    return body + chr(65 + t % 26)


def gtin14(prefix12):
    """GTIN-14 (UDI-DI) from 13 digits (packaging indicator + company prefix + item ref) with GS1 check digit."""
    digits = [int(x) for x in prefix12]
    s = sum(d * (3 if i % 2 == 0 else 1) for i, d in enumerate(digits))
    return prefix12 + str((10 - s % 10) % 10)


def ie_vat(rng):
    d = [rng.randint(0, 9) for _ in range(7)]
    r = sum(x * w for x, w in zip(d, [8, 7, 6, 5, 4, 3, 2])) % 23
    return "IE" + "".join(map(str, d)) + "WABCDEFGHIJKLMNOPQRSTUV"[r]


def dk_vat(rng):
    while True:
        d = [rng.randint(1, 9)] + [rng.randint(0, 9) for _ in range(7)]
        if sum(x * w for x, w in zip(d, [2, 7, 6, 5, 4, 3, 2, 1])) % 11 == 0:
            return "DK" + "".join(map(str, d))


ALNUM = "ABCDEFGHJKLMNPQRSTUVWXYZ0123456789"


def code(rng, n):
    return "".join(rng.choice(ALNUM) for _ in range(n))


# ------------------------------------------------------------------ the company
COMPANY = {
    "legal_name": "Medivalle Forniture Medicali S.r.l.",
    "short_name": "Medivalle",
    "piva": "04182730376", "codice_fiscale": "04182730376",
    "rea": "BO-361204", "rea_ufficio": "BO", "rea_numero": "361204",
    "capitale_sociale": "520000.00", "socio_unico": "Bianchi Holding S.r.l.",
    "sede": {"indirizzo": "Via Ferruccio Parri 14", "cap": "40128", "comune": "Bologna", "provincia": "BO"},
    "magazzino": {"indirizzo": "Via dell'Artigianato 22", "cap": "40057", "comune": "Granarolo dell'Emilia",
                  "provincia": "BO"},
    "founded": 1996, "employees": 90,
    "domain": "medivalle-forniture.it",
    "pec": "medivalle@pec.medivalle-forniture.it",
    "telefono": "+39 051 638 4410", "fax": "+39 051 638 4499",
    "web": "www.medivalle-forniture.it",
    "regime_fiscale": "RF01",
    "codice_destinatario_ricezione": "T04ZHR3",
    "banche": [
        {"id": "B1", "nome": "Credito Felsineo S.p.A.", "filiale": "Filiale di Bologna Fiera", "abi": "03318", "cab": "02411",
         "conto": "000010472815", "bic": "CFELITB1XXX", "uso": "incassi PA e bonifici clienti, pagamenti fornitori"},
        {"id": "B2", "nome": "Banca Agricola del Reno Soc. Coop.", "filiale": "Agenzia di Granarolo dell'Emilia",
         "abi": "08697", "cab": "36870", "conto": "000000071093", "bic": "BARNIT21XXX", "uso": "portafoglio Ri.Ba."},
    ],
    "certificazioni_qualita": [
        {"norma": "ISO 9001:2015", "ente": "CertiMed Europa S.r.l.", "numero": "CME-QMS-11873", "scadenza": "2027-04-17"},
        {"norma": "ISO 13485:2016", "ente": "CertiMed Europa S.r.l.", "numero": "CME-MD-04412", "scadenza": "2027-04-17"},
    ],
    "legale_rappresentante": "mv01",
    "outlook_mailboxes": {"commerciale": "commerciale@medivalle-forniture.it", "qualita": "qualita@medivalle-forniture.it",
                          "amministrazione": "amministrazione@medivalle-forniture.it", "gare": "gare@medivalle-forniture.it"},
    "period": [PERIOD_START.isoformat(), PERIOD_END.isoformat()], "export_date": EXPORT.isoformat(),
    "sdi": {"canale": "intermediario TeamSystem (hub fatturazione elettronica)", "id_trasmittente": "IT04182730376",
            "sezionali": {"PA": "fatture a enti pubblici (FPA12)", "FV": "fatture a privati (FPR12)",
                          "NC": "note di credito", "AF": "autofatture e integrazioni (TD18)"}},
}
for b in COMPANY["banche"]:
    b["iban"] = iban_it(b["abi"], b["cab"], b["conto"])

PEOPLE_MAIL = {"mv01": "a.bianchi", "mv02": "g.romano", "mv03": "f.colombo", "mv04": "l.ricci", "mv05": "m.esposito",
               "mv06": "c.greco", "mv07": "e.marino", "mv08": "d.bruno", "mv09": "s.gallo", "mv10": "r.conti",
               "mv11": "v.deluca", "mv12": "s.mancini"}
PEOPLE_BIRTH = {"mv01": ("Alessandro", "Bianchi", D(1971, 3, 14), "M", "A944")}

# ------------------------------------------------------------------ notified bodies and manufacturers
NB = [
    {"id": "NB1", "nome": "CertiMed Europa S.r.l.", "numero": "2981", "citta": "Milano", "paese": "IT", "lingua": "it"},
    {"id": "NB2", "nome": "Prüfstelle Medizinprodukte Nord GmbH", "numero": "2874", "citta": "Hamburg", "paese": "DE",
     "lingua": "de"},
    {"id": "NB3", "nome": "Shannon Notified Body Ltd", "numero": "2917", "citta": "Limerick", "paese": "IE", "lingua": "en"},
]

r0 = random.Random(SEED)
SUPPLIERS = [
    # manufacturers
    dict(code="M01", ts="F00104", name="Valtrebbia Biomedica S.p.A.", nick="Valtrebbia", kind="fabbricante", country="IT",
         lang="it", addr="Strada Agazzana 112", cap="29122", city="Piacenza", prov="PC", vat_office="033",
         email_domain="valtrebbia-biomedica.it", invoice="sdi_p7m", terms_days=90, freq="biweekly", lead=5,
         contact=("Ing. Paolo Ferrari", "Responsabile vendite Italia"), quality=("Dott.ssa Marta Silvestri", "Regulatory Affairs Manager")),
    dict(code="M02", ts="F00117", name="Orthelia Implants S.r.l.", nick="Orthelia", kind="fabbricante", country="IT",
         lang="it", addr="Via Giacomo Brodolini 7", cap="41037", city="Mirandola", prov="MO", vat_office="036",
         email_domain="orthelia-implants.it", invoice="sdi_xml", terms_days=60, freq="biweekly", lead=6,
         contact=("Stefano Malaguti", "Key account manager"), quality=("Ing. Chiara Vezzali", "Quality & Regulatory Manager")),
    dict(code="M03", ts="F00122", name="Arnoldi Dispositivi S.r.l.", nick="Arnoldi", kind="fabbricante", country="IT",
         lang="it", addr="Via per Concordia 51", cap="41037", city="Mirandola", prov="MO", vat_office="036",
         email_domain="arnoldi-dispositivi.it", invoice="sdi_p7m", terms_days=60, freq="biweekly", lead=4,
         contact=("Giorgia Pederzoli", "Ufficio commerciale"), quality=("Dott. Ivano Gualdi", "Responsabile Assicurazione Qualità")),
    dict(code="M04", ts="F00131", name="Steriltex Medical GmbH", nick="Steriltex", kind="fabbricante", country="DE",
         lang="de", addr="Gewerbestraße 18", cap="24539", city="Neumünster", prov="", vat_office=None,
         email_domain="steriltex-medical.de", invoice="pdf_ue", terms_days=60, freq="monthly", lead=8,
         contact=("Jens Albrecht", "Export Sales Manager Südeuropa"), quality=("Dr. Katrin Hollmann", "Leiterin Regulatory Affairs")),
    dict(code="M05", ts="F00138", name="Kessler Wundversorgung GmbH", nick="Kessler", kind="fabbricante", country="DE",
         lang="de", addr="Hermann-Mitsch-Straße 9", cap="79108", city="Freiburg im Breisgau", prov="", vat_office=None,
         email_domain="kessler-wundversorgung.de", invoice="pdf_ue", terms_days=60, freq="monthly", lead=7,
         contact=("Sandra Weißhaupt", "Key Account Export"), quality=("Michael Brugger", "Qualitätsmanagementbeauftragter")),
    dict(code="M06", ts="F00142", name="Lindauer Handschuhwerk GmbH", nick="Lindauer", kind="fabbricante", country="DE",
         lang="de", addr="Kemptener Straße 44", cap="88131", city="Lindau (Bodensee)", prov="", vat_office=None,
         email_domain="lindauer-handschuhwerk.de", invoice="pdf_ue", terms_days=30, freq="monthly", lead=6,
         contact=("Tobias Rapp", "Vertrieb International"), quality=("Birgit Eberle", "Qualitätssicherung")),
    dict(code="M07", ts="F00150", name="Haverford Surgical Europe Ltd", nick="Haverford", kind="fabbricante", country="IE",
         lang="en", addr="Unit 4, Ringaskiddy Business Park", cap="P43 X2Y7", city="Ringaskiddy, Co. Cork", prov="",
         vat_office=None, email_domain="haverford-surgical.ie", invoice="pdf_ue", terms_days=60, freq="monthly", lead=9,
         contact=("Ciarán Doyle", "Southern Europe Distribution Manager"), quality=("Dr. Helen Whitcombe", "Head of Regulatory Affairs"),
         legal_manufacturer="Haverford Surgical Ltd, 22 Kirkstall Road, Leeds LS3 1JN, United Kingdom"),
    dict(code="M08", ts="F00156", name="Nordhavn Respiratory ApS", nick="Nordhavn", kind="fabbricante", country="DK",
         lang="en", addr="Industrivej 21", cap="8660", city="Skanderborg", prov="", vat_office=None,
         email_domain="nordhavn-respiratory.dk", invoice="pdf_ue", terms_days=60, freq="monthly", lead=8,
         contact=("Mette Kjærgaard", "Export Manager"), quality=("Rasmus Holm", "QA/RA Manager")),
    # services (Italian, through the SdI)
    dict(code="S01", ts="F00201", name="Trasporti Sanitari Emiliani S.r.l.", nick="TSE corriere", kind="servizi", country="IT",
         lang="it", addr="Via del Fresatore 3", cap="40138", city="Bologna", prov="BO", vat_office="037",
         email_domain="tse-trasporti.it", invoice="sdi_xml", terms_days=60, service="Servizio di trasporto e consegna ospedaliera"),
    dict(code="S02", ts="F00204", name="Immobiliare Granarolo S.r.l.", nick="Immobiliare Granarolo", kind="servizi", country="IT",
         lang="it", addr="Via San Donato 190", cap="40057", city="Granarolo dell'Emilia", prov="BO", vat_office="037",
         email_domain="immobiliaregranarolo.it", invoice="sdi_xml", terms_days=0, service="Canone di locazione magazzino"),
    dict(code="S03", ts="F00209", name="Ecoservizi Felsinei S.r.l.", nick="Ecoservizi", kind="servizi", country="IT",
         lang="it", addr="Via Stalingrado 61", cap="40128", city="Bologna", prov="BO", vat_office="037",
         email_domain="ecoservizifelsinei.it", invoice="sdi_p7m", terms_days=60, service="Ritiro e smaltimento rifiuti speciali"),
    dict(code="S04", ts="F00211", name="Studio Paghe Zanardi & Associati", nick="Studio Zanardi", kind="servizi", country="IT",
         lang="it", addr="Via Marconi 47", cap="40122", city="Bologna", prov="BO", vat_office="037",
         email_domain="studiozanardi-paghe.it", invoice="sdi_xml", terms_days=30, service="Elaborazione paghe e adempimenti"),
    dict(code="S05", ts="F00215", name="Gestionali Emilia S.r.l.", nick="Gestionali Emilia", kind="servizi", country="IT",
         lang="it", addr="Via della Liberazione 6", cap="40128", city="Bologna", prov="BO", vat_office="037",
         email_domain="gestionaliemilia.it", invoice="sdi_xml", terms_days=30, service="Canone assistenza ERP TeamSystem e hub SdI"),
    dict(code="S06", ts="F00219", name="Pulinova Servizi S.r.l.", nick="Pulinova", kind="servizi", country="IT",
         lang="it", addr="Via Emilia 112", cap="40068", city="San Lazzaro di Savena", prov="BO", vat_office="037",
         email_domain="pulinova.it", invoice="sdi_xml", terms_days=60, service="Servizio di pulizia uffici e magazzino"),
    dict(code="S07", ts="F00223", name="Energia Felsinea S.p.A.", nick="Energia Felsinea", kind="servizi", country="IT",
         lang="it", addr="Viale Berti Pichat 2", cap="40127", city="Bologna", prov="BO", vat_office="037",
         email_domain="energiafelsinea.it", invoice="sdi_xml", terms_days=20, service="Fornitura energia elettrica magazzino"),
    dict(code="S08", ts="F00228", name="Carrellificio Bolognese S.r.l.", nick="Carrellificio", kind="servizi", country="IT",
         lang="it", addr="Via Larga 9", cap="40138", city="Bologna", prov="BO", vat_office="037",
         email_domain="carrellificiobolognese.it", invoice="sdi_xml", terms_days=60, service="Noleggio carrelli elevatori"),
    dict(code="S09", ts="F00231", name="Vigilanza Notturna Reno S.r.l.", nick="Vigilanza Reno", kind="servizi", country="IT",
         lang="it", addr="Via Ferrarese 155", cap="40128", city="Bologna", prov="BO", vat_office="037",
         email_domain="vigilanzareno.it", invoice="sdi_p7m", terms_days=30, service="Vigilanza notturna e teleallarme magazzino"),
]
SERVICE_FEES = {"S01": (14800, 19600), "S02": (11500, 11500), "S03": (1350, 2200), "S04": (2380, 2380), "S05": (1620, 1620),
                "S06": (2150, 2150), "S07": (3100, 4400), "S08": (1980, 1980), "S09": (690, 690)}
for s in SUPPLIERS:
    rs = R("sup", s["code"])
    if s["country"] == "IT":
        s["vat"] = "IT" + piva_rand(rs, s["vat_office"])
        s["cf"] = s["vat"][2:]
    elif s["country"] == "DE":
        s["vat"] = de_vat(rs)
    elif s["country"] == "IE":
        s["vat"] = ie_vat(rs)
    elif s["country"] == "DK":
        s["vat"] = dk_vat(rs)
    s["iban"] = (iban_it(f"0{rs.randint(3000, 8999)}", f"{rs.randint(10000, 99999)}", f"{rs.randint(10**9, 10**10 - 1):012d}")
                 if s["country"] == "IT" else
                 iban("DE", f"{rs.choice(['200', '680', '700', '230'])}{rs.randint(10000, 99999)}{rs.randint(10**9, 10**10 - 1)}")
                 if s["country"] == "DE" else
                 iban("IE", f"HAVS{rs.randint(900000, 999999)}{rs.randint(10**7, 10**8 - 1)}")
                 if s["country"] == "IE" else iban("DK", f"{rs.randint(1000, 9999)}{rs.randint(10**9, 10**10 - 1)}"))
SUP = {s["code"]: s for s in SUPPLIERS}

# ------------------------------------------------------------------ items
# (code, description, manufacturer, REF, class, CND, VAT, UM, pack, list price, cost ratio, shelf life months, base monthly qty)
ITEMS_RAW = [
    ("MV-CVC-0712", "Catetere venoso centrale 2 lumi 7 Fr 20 cm in poliuretano, kit Seldinger", "M01", "VT-CV2-7020", "III", "C01020101", 22, "PZ", 10, "38.50", .62, 36, 120),
    ("MV-CVC-0715", "Catetere venoso centrale 3 lumi 7 Fr 20 cm in poliuretano, kit Seldinger", "M01", "VT-CV3-7020", "III", "C01020101", 22, "PZ", 10, "44.90", .62, 36, 90),
    ("MV-CVC-0516", "Catetere venoso centrale pediatrico 1 lume 5 Fr 13 cm", "M01", "VT-CV1-5013", "III", "C01020101", 22, "PZ", 10, "41.20", .62, 36, 25),
    ("MV-PICC-0450", "Catetere PICC 4 Fr 1 lume 55 cm in poliuretano con kit di inserzione", "M01", "VT-PI1-4055", "III", "C01020102", 22, "PZ", 5, "96.00", .60, 36, 40),
    ("MV-AGC-1820", "Ago cannula periferico di sicurezza 18G 45 mm con alette e valvola", "M01", "VT-AC-1845S", "IIa", "C01030101", 22, "PZ", 50, "0.6200", .64, 60, 2500),
    ("MV-AGC-2025", "Ago cannula periferico di sicurezza 20G 32 mm con alette e valvola", "M01", "VT-AC-2032S", "IIa", "C01030101", 22, "PZ", 50, "0.5800", .64, 60, 4000),
    ("MV-AGC-2225", "Ago cannula periferico di sicurezza 22G 25 mm con alette e valvola", "M01", "VT-AC-2225S", "IIa", "C01030101", 22, "PZ", 50, "0.5800", .64, 60, 3500),
    ("MV-INF-0180", "Set per infusione a gravità 180 cm con regolatore di flusso, senza PVC", "M01", "VT-IS-180G", "IIa", "A030101", 22, "PZ", 100, "0.7400", .63, 60, 6000),
    ("MV-INF-0250", "Set per infusione per pompa volumetrica 250 cm con filtro 15 micron", "M01", "VT-IS-250P", "IIa", "A030102", 22, "PZ", 50, "3.8500", .61, 60, 1500),
    ("MV-VCO-3514", "Vite corticale autofilettante Ø 3,5 mm L 14 mm in lega di titanio, sterile", "M02", "OR-VC35-14", "IIb", "P091201", 4, "PZ", 1, "18.40", .55, 120, 400),
    ("MV-VCO-3520", "Vite corticale autofilettante Ø 3,5 mm L 20 mm in lega di titanio, sterile", "M02", "OR-VC35-20", "IIb", "P091201", 4, "PZ", 1, "18.40", .55, 120, 450),
    ("MV-VCO-4530", "Vite corticale Ø 4,5 mm L 30 mm in lega di titanio, sterile", "M02", "OR-VC45-30", "IIb", "P091201", 4, "PZ", 1, "21.60", .55, 120, 250),
    ("MV-VSP-6545", "Vite spongiosa cannulata Ø 6,5 mm L 45 mm filetto 16 mm, sterile", "M02", "OR-VS65-45C", "IIb", "P091202", 4, "PZ", 1, "64.00", .56, 120, 60),
    ("MV-PLC-3506", "Placca a stabilità angolare diritta 3,5 mm 6 fori in titanio, sterile", "M02", "OR-PL35-06", "IIb", "P091203", 4, "PZ", 1, "212.00", .57, 120, 35),
    ("MV-PLC-3508", "Placca a stabilità angolare diritta 3,5 mm 8 fori in titanio, sterile", "M02", "OR-PL35-08", "IIb", "P091203", 4, "PZ", 1, "248.00", .57, 120, 25),
    ("MV-PLC-DRA", "Placca volare per radio distale a stabilità angolare, destra/sinistra, sterile", "M02", "OR-PLDR-V", "IIb", "P091203", 4, "PZ", 1, "395.00", .57, 120, 20),
    ("MV-SIR-0250", "Siringa monouso 2,5 ml luer lock senza ago, sterile", "M03", "AR-S25LL", "IIa", "A020101", 22, "PZ", 100, "0.0480", .66, 60, 15000),
    ("MV-SIR-0500", "Siringa monouso 5 ml luer lock senza ago, sterile", "M03", "AR-S50LL", "IIa", "A020101", 22, "PZ", 100, "0.0550", .66, 60, 20000),
    ("MV-SIR-1000", "Siringa monouso 10 ml luer lock senza ago, sterile", "M03", "AR-S100LL", "IIa", "A020101", 22, "PZ", 100, "0.0720", .66, 60, 18000),
    ("MV-SIR-2000", "Siringa monouso 20 ml luer lock senza ago, sterile", "M03", "AR-S200LL", "IIa", "A020101", 22, "PZ", 50, "0.1180", .66, 60, 9000),
    ("MV-SIR-5000", "Siringa 50 ml luer lock per pompa a siringa, sterile", "M03", "AR-S500PS", "IIa", "A020102", 22, "PZ", 25, "0.4600", .64, 60, 2500),
    ("MV-AGO-2140", "Ago ipodermico 21G x 40 mm, sterile", "M03", "AR-A2140", "IIa", "A010101", 22, "PZ", 100, "0.0210", .66, 60, 25000),
    ("MV-AGO-2330", "Ago ipodermico 23G x 30 mm, sterile", "M03", "AR-A2330", "IIa", "A010101", 22, "PZ", 100, "0.0210", .66, 60, 15000),
    ("MV-RUB-3V00", "Rubinetto a tre vie luer lock rotante, sterile", "M03", "AR-R3V", "IIa", "A060101", 22, "PZ", 50, "0.2900", .62, 60, 4000),
    ("MV-PRL-0150", "Prolunga per infusione 150 cm luer lock maschio/femmina, sterile", "M03", "AR-P150", "IIa", "A060102", 22, "PZ", 50, "0.3800", .62, 60, 3000),
    ("MV-TEL-U150", "Telo chirurgico universale 150 x 200 cm in TNT, sterile", "M04", "STX-U1520", "I", "T020101", 22, "PZ", 30, "3.2000", .58, 60, 1200),
    ("MV-TEL-KIT1", "Kit teli per chirurgia addominale (laparotomia), sterile", "M04", "STX-K-LAP", "I", "T020201", 22, "PZ", 6, "24.50", .58, 60, 150),
    ("MV-TEL-KIT2", "Kit teli per artroscopia di ginocchio, sterile", "M04", "STX-K-ARK", "I", "T020201", 22, "PZ", 6, "31.80", .58, 60, 90),
    ("MV-CAM-RL", "Camice chirurgico rinforzato taglia L, sterile", "M04", "STX-CR-L", "I", "T020301", 22, "PZ", 30, "2.9500", .58, 60, 2500),
    ("MV-CAM-RXL", "Camice chirurgico rinforzato taglia XL, sterile", "M04", "STX-CR-XL", "I", "T020301", 22, "PZ", 30, "3.0500", .58, 60, 1500),
    ("MV-TEL-MAY", "Copritavolo Mayo 80 x 145 cm, sterile", "M04", "STX-MAY80", "I", "T020101", 22, "PZ", 40, "1.1500", .58, 60, 1000),
    ("MV-MED-AG10", "Medicazione in schiuma di poliuretano all'argento 10 x 10 cm, sterile", "M05", "KW-AGF-1010", "IIb", "M040401", 22, "PZ", 10, "6.9000", .60, 36, 600),
    ("MV-MED-AG15", "Medicazione in schiuma di poliuretano all'argento 15 x 15 cm, sterile", "M05", "KW-AGF-1515", "IIb", "M040401", 22, "PZ", 10, "12.40", .60, 36, 250),
    ("MV-MED-SC10", "Medicazione in schiuma di poliuretano adesiva con bordo 10 x 10 cm, sterile", "M05", "KW-PUB-1010", "IIa", "M040402", 22, "PZ", 10, "2.8500", .60, 36, 1500),
    ("MV-MED-ID20", "Medicazione idrocolloidale 20 x 20 cm, sterile", "M05", "KW-HC-2020", "IIb", "M040403", 22, "PZ", 10, "5.6000", .60, 36, 400),
    ("MV-MED-ALG", "Medicazione in alginato di calcio 10 x 10 cm, sterile", "M05", "KW-ALG-1010", "IIb", "M040404", 22, "PZ", 10, "2.4000", .60, 36, 800),
    ("MV-MED-TNT", "Medicazione post-operatoria adesiva in TNT 10 x 25 cm, sterile", "M05", "KW-PO-1025", "I", "M040101", 22, "PZ", 50, "0.5200", .60, 36, 6000),
    ("MV-GUA-NS", "Guanto da esame in nitrile non sterile senza polvere, taglia S (conf. 100 pz)", "M06", "LH-NI-S", "I", "T010201", 22, "CF", 10, "4.9000", .62, 60, 300),
    ("MV-GUA-NM", "Guanto da esame in nitrile non sterile senza polvere, taglia M (conf. 100 pz)", "M06", "LH-NI-M", "I", "T010201", 22, "CF", 10, "4.9000", .62, 60, 600),
    ("MV-GUA-NL", "Guanto da esame in nitrile non sterile senza polvere, taglia L (conf. 100 pz)", "M06", "LH-NI-L", "I", "T010201", 22, "CF", 10, "4.9000", .62, 60, 400),
    ("MV-STA-LIN60", "Suturatrice lineare taglia e cuci 60 mm monouso", "M07", "HSL-LC60", "IIb", "H020101", 22, "PZ", 6, "189.00", .63, 36, 40),
    ("MV-STA-RIC60B", "Ricarica per suturatrice lineare 60 mm, tessuto medio (blu)", "M07", "HSL-RL60-B", "IIb", "H020102", 22, "PZ", 12, "98.00", .63, 36, 120),
    ("MV-STA-RIC60V", "Ricarica per suturatrice lineare 60 mm, tessuto spesso (verde)", "M07", "HSL-RL60-G", "IIb", "H020102", 22, "PZ", 12, "98.00", .63, 36, 80),
    ("MV-STA-CIR28", "Suturatrice circolare 28 mm monouso", "M07", "HSL-CS28", "IIb", "H020103", 22, "PZ", 6, "362.00", .62, 36, 25),
    ("MV-STA-CUT", "Suturatrice cutanea monouso 35 punti", "M07", "HSL-SK35", "IIa", "H020201", 22, "PZ", 12, "9.8000", .60, 36, 150),
    ("MV-CIR-AD180", "Circuito per anestesia adulti coassiale 180 cm con sacca 2 L", "M08", "NR-CA-180", "IIa", "R010101", 22, "PZ", 20, "6.2000", .61, 60, 900),
    ("MV-CIR-PED", "Circuito per anestesia pediatrico 150 cm con sacca 1 L", "M08", "NR-CP-150", "IIa", "R010101", 22, "PZ", 20, "7.4000", .61, 60, 150),
    ("MV-FIL-HME", "Filtro HME antibatterico e antivirale per adulti", "M08", "NR-HME-A", "IIa", "R010201", 22, "PZ", 50, "1.9500", .61, 60, 3000),
    ("MV-MAS-O2A", "Maschera per ossigenoterapia adulti con tubo 2 m", "M08", "NR-MO2-A", "IIa", "R030101", 22, "PZ", 50, "0.6800", .61, 60, 1500),
    ("MV-PAL-2L", "Pallone reservoir 2 L senza lattice", "M08", "NR-RB-2L", "IIa", "R010102", 22, "PZ", 20, "2.1000", .61, 60, 300),
]
FAM = {"CVC": "Cateteri venosi centrali e PICC", "PICC": "Cateteri venosi centrali e PICC", "AGC": "Cateteri venosi periferici",
       "INF": "Set per infusione", "VCO": "Viti per osteosintesi", "VSP": "Viti per osteosintesi", "PLC": "Placche per osteosintesi",
       "SIR": "Siringhe", "AGO": "Aghi ipodermici", "RUB": "Accessori per infusione", "PRL": "Accessori per infusione",
       "TEL": "Teli chirurgici", "CAM": "Camici chirurgici", "MED": "Medicazioni", "GUA": "Guanti da esame",
       "STA": "Suturatrici meccaniche", "CIR": "Circuiti e accessori per anestesia", "FIL": "Circuiti e accessori per anestesia",
       "MAS": "Circuiti e accessori per anestesia", "PAL": "Circuiti e accessori per anestesia"}
GS1_PREFIX = {"M01": "8033417", "M02": "8052904", "M03": "8027781", "M04": "4260591", "M05": "4049863", "M06": "4260217",
              "M07": "5391520", "M08": "5701932"}
DEMAND_SCALE = 3.5  # monthly quantities of a large public hospital = base x DEMAND_SCALE
ITEMS = []
for i, (c, desc, mfr, ref, cls, cnd, vat, um, pack, price, cost, shelf, base) in enumerate(ITEMS_RAW):
    ri = R("item", c)
    item_ref = f"{ri.randint(10000, 99999)}"[: 12 - len(GS1_PREFIX[mfr])]
    udi = gtin14("0" + GS1_PREFIX[mfr] + item_ref.rjust(12 - len(GS1_PREFIX[mfr]), "0"))
    lp = Decimal(price)
    ITEMS.append(dict(code=c, desc=desc, mfr=mfr, ref=ref, cls=cls, cnd=cnd, vat=vat, um=um, pack=pack,
                      price=lp, cost=p4(lp * Decimal(str(cost))), shelf=shelf, base=int(base * DEMAND_SCALE),
                      rdm=str(1650000 + R("rdm", c).randint(1000, 390000)), udi=udi,
                      family=FAM[c.split("-")[1]], sterile="non sterile" not in desc))
IT = {x["code"]: x for x in ITEMS}

# ------------------------------------------------------------------ certificates (the regulatory core)
# Each item is covered by exactly one certificate in force at a given date (class I non-sterile: no certificate, DoC only).
CERTS = [
    dict(id="CRT-01", numero="CME-MDR-2981-0412", nb="NB1", mfr="M01", reg="MDR", tipo="EU quality management system certificate (Annex IX, Chapter I and III)",
         items=["MV-CVC-0712", "MV-CVC-0715", "MV-CVC-0516", "MV-PICC-0450"], classi="III",
         emesso="2022-03-01", scadenza="2027-02-28", stato="valido", nota="Class III central venous catheters; also EU technical documentation assessment certificate CME-MDR-2981-0413 (same expiry)."),
    dict(id="CRT-02", numero="CME-MDR-2981-0588", nb="NB1", mfr="M01", reg="MDR", tipo="EU quality management system certificate (Annex IX, Chapter I)",
         items=["MV-AGC-1820", "MV-AGC-2025", "MV-AGC-2225", "MV-INF-0180", "MV-INF-0250"], classi="IIa",
         emesso="2023-06-12", scadenza="2028-06-11", stato="valido", nota=""),
    dict(id="CRT-03", numero="CME-MDR-2981-0291", nb="NB1", mfr="M02", reg="MDR", tipo="EU quality management system certificate (Annex IX, Chapter I and III)",
         items=["MV-VCO-3514", "MV-VCO-3520", "MV-VCO-4530", "MV-VSP-6545"], classi="IIb",
         emesso="2021-10-01", scadenza="2026-09-30", stato="scaduto",
         nota="Renewal audit postponed by the manufacturer; no new certificate at 7 Dec 2026. Covers bone screws only."),
    dict(id="CRT-04", numero="CME-MDR-2981-0517", nb="NB1", mfr="M02", reg="MDR", tipo="EU quality management system certificate (Annex IX, Chapter I and III)",
         items=["MV-PLC-3506", "MV-PLC-3508", "MV-PLC-DRA"], classi="IIb",
         emesso="2024-05-20", scadenza="2029-05-19", stato="valido", nota="Covers bone plates only."),
    dict(id="CRT-05", numero="CME-CE-2981-1093", nb="NB1", mfr="M03", reg="MDD 93/42/EEC", tipo="EC certificate, full quality assurance system (Annex II excluding section 4)",
         items=["MV-SIR-0250", "MV-SIR-0500", "MV-SIR-1000", "MV-SIR-2000", "MV-SIR-5000", "MV-AGO-2140", "MV-AGO-2330",
                "MV-RUB-3V00", "MV-PRL-0150"], classi="IIa",
         emesso="2019-05-27", scadenza="2024-05-26", stato="prorogato_2023_607", proroga="2028-12-31",
         nota="Legacy MDD certificate. Validity extended by Reg. (EU) 2023/607 (art. 120(2) MDR) to 31/12/2028: the manufacturer lodged an MDR application and signed a written agreement with the notified body (confirmation letter on file, 14/03/2024)."),
    dict(id="CRT-06", numero="PMN-MDR-2874-3317", nb="NB2", mfr="M04", reg="MDR", tipo="EU quality assurance certificate, sterility aspects (Annex IX, Chapter I, class Is)",
         items=["MV-TEL-U150", "MV-TEL-KIT1", "MV-TEL-KIT2", "MV-CAM-RL", "MV-CAM-RXL", "MV-TEL-MAY"], classi="Is",
         emesso="2023-11-02", scadenza="2028-11-01", stato="valido", nota="Class I sterile: the certificate covers only the aspects of sterility."),
    dict(id="CRT-07", numero="PMN-MDR-2874-2950", nb="NB2", mfr="M05", reg="MDR", tipo="EU quality management system certificate (Annex IX, Chapter I and III)",
         items=["MV-MED-AG10", "MV-MED-AG15", "MV-MED-SC10", "MV-MED-ID20", "MV-MED-ALG", "MV-MED-TNT"], classi="Is, IIa, IIb",
         emesso="2024-02-15", scadenza="2029-02-14", stato="valido", nota=""),
    dict(id="CRT-08", numero="SNB-MDR-2917-00731", nb="NB3", mfr="M07", reg="MDR", tipo="EU quality management system certificate (Annex IX, Chapter I and III)",
         items=["MV-STA-LIN60", "MV-STA-RIC60B", "MV-STA-RIC60V", "MV-STA-CIR28", "MV-STA-CUT"], classi="IIa, IIb",
         emesso="2022-02-01", scadenza="2027-01-31", stato="valido", nota="Renewal audit scheduled by the notified body for January 2027."),
    dict(id="CRT-09", numero="SNB-CE-2917-00218", nb="NB3", mfr="M08", reg="MDD 93/42/EEC", tipo="EC certificate, production quality assurance (Annex V)",
         items=["MV-CIR-AD180", "MV-CIR-PED", "MV-FIL-HME", "MV-MAS-O2A", "MV-PAL-2L"], classi="IIa",
         emesso="2021-08-16", scadenza="2026-08-15", stato="sostituito", sostituito_da="CRT-10",
         nota="Old certificate, superseded by CRT-10 (MDR) issued on 01/08/2026. Both PDFs are in the folder."),
    dict(id="CRT-10", numero="SNB-MDR-2917-01164", nb="NB3", mfr="M08", reg="MDR", tipo="EU quality management system certificate (Annex IX, Chapter I)",
         items=["MV-CIR-AD180", "MV-CIR-PED", "MV-FIL-HME", "MV-MAS-O2A", "MV-PAL-2L"], classi="IIa",
         emesso="2026-08-01", scadenza="2031-07-31", stato="valido", nota="Replaces CRT-09."),
]
for c in CERTS:
    c.setdefault("proroga", "")
    c.setdefault("sostituito_da", "")
# the gloves: class I non-sterile, no notified body (declaration of conformity only; also PPE category III under Reg. 2016/425)
CERT_OF = {}


def cert_for(item, day):
    """The certificate that covers an item on a day (the newest one issued on or before that day)."""
    best = None
    for c in CERTS:
        if item in c["items"] and D.fromisoformat(c["emesso"]) <= day:
            if best is None or c["emesso"] > best["emesso"]:
                best = c
    return best


def cert_valid_until(c):
    if not c:
        return None
    return D.fromisoformat(c["proroga"] or c["scadenza"])


DOCS_CONF = []
_doc_groups = [("M01", ["MV-CVC-0712", "MV-CVC-0715", "MV-CVC-0516", "MV-PICC-0450"], "2022-03-10", "3"),
               ("M01", ["MV-AGC-1820", "MV-AGC-2025", "MV-AGC-2225"], "2023-06-20", "2"),
               ("M01", ["MV-INF-0180", "MV-INF-0250"], "2023-06-20", "2"),
               ("M02", ["MV-VCO-3514", "MV-VCO-3520", "MV-VCO-4530", "MV-VSP-6545"], "2021-10-15", "1"),
               ("M02", ["MV-PLC-3506", "MV-PLC-3508", "MV-PLC-DRA"], "2024-06-03", "1"),
               ("M03", ["MV-SIR-0250", "MV-SIR-0500", "MV-SIR-1000", "MV-SIR-2000", "MV-SIR-5000"], "2019-06-04", "4"),
               ("M03", ["MV-AGO-2140", "MV-AGO-2330", "MV-RUB-3V00", "MV-PRL-0150"], "2019-06-04", "4"),
               ("M04", ["MV-TEL-U150", "MV-TEL-MAY", "MV-TEL-KIT1"], "2023-11-15", "2"),
               ("M04", ["MV-CAM-RL", "MV-CAM-RXL"], "2023-11-15", "2"),
               ("M05", ["MV-MED-AG10", "MV-MED-AG15", "MV-MED-ID20", "MV-MED-ALG"], "2024-03-01", "3"),
               ("M05", ["MV-MED-SC10", "MV-MED-TNT"], "2024-03-01", "3"),
               ("M06", ["MV-GUA-NS", "MV-GUA-NM", "MV-GUA-NL"], "2022-09-01", "2"),
               ("M07", ["MV-STA-LIN60", "MV-STA-RIC60B", "MV-STA-RIC60V"], "2022-02-14", "5"),
               ("M07", ["MV-STA-CIR28", "MV-STA-CUT"], "2022-02-14", "5"),
               ("M08", ["MV-CIR-AD180", "MV-CIR-PED", "MV-PAL-2L"], "2026-08-05", "1"),
               ("M08", ["MV-FIL-HME", "MV-MAS-O2A"], "2026-08-05", "1")]
for i, (mfr, its, dte, ver) in enumerate(_doc_groups, 1):
    cert = cert_for(its[0], D(2026, 12, 7))
    DOCS_CONF.append(dict(id=f"DOC-{i:02d}", mfr=mfr, items=its, data=dte, versione=ver,
                          reg="MDD 93/42/EEC" if mfr == "M03" else "MDR (EU) 2017/745",
                          cert=cert["id"] if cert else "", presente_in_server=True, nota=""))
# MV-TEL-KIT2 has no declaration of conformity on file: Steriltex never sent it (needed for the open tender G7)
DOCS_CONF.append(dict(id="DOC-17", mfr="M04", items=["MV-TEL-KIT2"], data="", versione="", reg="MDR (EU) 2017/745",
                      cert="CRT-06", presente_in_server=False,
                      nota="Requested from Steriltex on 26/11/2026 for tender G7; not received at 7 Dec 2026."))

# ------------------------------------------------------------------ customers
CUSTOMERS = [
    # public bodies: (code, name, nick, struttura, address, cap, city, prov, vat office, pay lag days (min,max), scale)
    dict(code="P01", name="Azienda Unità Sanitaria Locale Valle del Reno", nick="AUSL Valle del Reno", tipo="pubblico",
         struttura="azienda_sanitaria", addr="Via Porrettana 360", cap="40033", city="Casalecchio di Reno", prov="BO", office="037",
         lag=(62, 75), scale=1.6, agent="mv05", deliver="Magazzino Unico Farmaceutico - Via del Lavoro 14, 40033 Casalecchio di Reno (BO)",
         contact=("Dott.ssa Laura Cevolani", "Direttore UO Farmacia - Area Dispositivi Medici"), pec_dom="pec.auslvalledelreno.it",
         dom="auslvalledelreno.it", nso="AVR"),
    dict(code="P02", name="Azienda Ospedaliero-Universitaria Policlinico Felsineo", nick="Policlinico Felsineo", tipo="pubblico",
         struttura="azienda_ospedaliera", addr="Via Pietro Albertoni 15", cap="40138", city="Bologna", prov="BO", office="037",
         lag=(84, 101), scale=2.6, agent="mv04", deliver="Farmacia Ospedaliera - Magazzino Dispositivi, Padiglione 9, Via Pietro Albertoni 15, 40138 Bologna (BO)",
         contact=("Dott. Federico Righini", "Responsabile Logistica Beni Sanitari"), pec_dom="pec.policlinicofelsineo.it",
         dom="policlinicofelsineo.it", nso="PFE"),
    dict(code="P03", name="Azienda Unità Sanitaria Locale Pianura Estense", nick="AUSL Pianura Estense", tipo="pubblico",
         struttura="azienda_sanitaria", addr="Corso della Giovecca 203", cap="44121", city="Ferrara", prov="FE", office="038",
         lag=(108, 131), scale=1.9, agent="mv05", deliver="Polo Logistico Sanitario - Via Arginone 290, 44122 Ferrara (FE)",
         contact=("Dott.ssa Silvia Pancaldi", "UO Acquisizione Beni e Servizi"), pec_dom="pec.auslpianuraestense.it",
         dom="auslpianuraestense.it", nso="APE"),
    dict(code="P04", name="Azienda Unità Sanitaria Locale Terre del Panaro", nick="AUSL Terre del Panaro", tipo="pubblico",
         struttura="azienda_sanitaria", addr="Viale Gramsci 92", cap="41049", city="Sassuolo", prov="MO", office="036",
         lag=(58, 66), scale=1.7, agent="mv05", deliver="Magazzino Dispositivi Medici - Via Radici in Piano 210, 41049 Sassuolo (MO)",
         contact=("Dott. Marco Ferrarini", "Servizio Unico Acquisti"), pec_dom="pec.auslterredelpanaro.it",
         dom="auslterredelpanaro.it", nso="ATP"),
    dict(code="P05", name="IRCCS Istituto Ortopedico Villa Aldrovandi", nick="Villa Aldrovandi", tipo="pubblico",
         struttura="irccs", addr="Via di Barbiano 31", cap="40136", city="Bologna", prov="BO", office="037",
         lag=(74, 90), scale=2.4, agent="mv04", deliver="Farmacia - Magazzino Protesi e Impiantabili, Via di Barbiano 31, 40136 Bologna (BO)",
         contact=("Dott.ssa Elisa Monari", "Farmacista dirigente - Dispositivi impiantabili"), pec_dom="pec.villaaldrovandi.it",
         dom="villaaldrovandi.it", nso="IVA"),
    dict(code="P06", name="Azienda Unità Sanitaria Locale Romagna Costiera", nick="AUSL Romagna Costiera", tipo="pubblico",
         struttura="azienda_sanitaria", addr="Via Coriano 38", cap="47924", city="Rimini", prov="RN", office="099",
         lag=(60, 68), scale=0.5, agent="mv05", deliver="Magazzino Area Vasta - Via Settembrini 2, 47923 Rimini (RN)",
         contact=("Dott. Andrea Pasini", "Responsabile Procedimento - UO Acquisti"), pec_dom="pec.auslromagnacostiera.it",
         dom="auslromagnacostiera.it", nso="ARC"),
    dict(code="P07", name="Azienda Ospedaliera Santa Viviana", nick="Santa Viviana", tipo="pubblico",
         struttura="azienda_ospedaliera", addr="Via Gramsci 14", cap="43126", city="Parma", prov="PR", office="034",
         lag=(88, 96), scale=1.8, agent="mv04", deliver="Magazzino Economale e Sanitario - Strada del Taglio 9, 43126 Parma (PR)",
         contact=("Ing. Giacomo Bergonzi", "Ingegneria Clinica e Logistica"), pec_dom="pec.aosantaviviana.it",
         dom="aosantaviviana.it", nso="ASV"),
    dict(code="P08", name="Azienda Unità Sanitaria Locale Val d'Enza", nick="AUSL Val d'Enza", tipo="pubblico",
         struttura="azienda_sanitaria", addr="Via Roma 84", cap="42027", city="Montecchio Emilia", prov="RE", office="035",
         lag=(63, 70), scale=1.2, agent="mv05", deliver="Magazzino Sanitario Provinciale - Via Fratelli Cervi 66, 42124 Reggio Emilia (RE)",
         contact=("Dott.ssa Giovanna Tirelli", "UO Farmacia Territoriale"), pec_dom="pec.auslvaldenza.it",
         dom="auslvaldenza.it", nso="AVE"),
    dict(code="P09", name="Azienda Ospedaliera di Rilievo Regionale Ospedale dei Colli Bolognesi", nick="Ospedale dei Colli",
         tipo="pubblico", struttura="azienda_ospedaliera", addr="Via San Mamolo 168", cap="40136", city="Bologna", prov="BO", office="037",
         lag=(118, 128), scale=0.6, agent="mv04", deliver="Farmacia Ospedaliera, Via San Mamolo 168, 40136 Bologna (BO)",
         contact=("Dott. Riccardo Zucchini", "Provveditorato - Economato"), pec_dom="pec.ospedalecollibolognesi.it",
         dom="ospedalecollibolognesi.it", nso="OCB"),
    # private
    dict(code="C01", name="Casa di Cura Villa Ginestre S.p.A.", nick="Villa Ginestre", tipo="privato", struttura="casa_di_cura",
         addr="Via Castiglione 115", cap="40136", city="Bologna", prov="BO", office="037", pay="riba60", scale=0.7, agent="mv05",
         basket="surgery_ortho", contact=("Dott.ssa Sara Melega", "Responsabile acquisti"), dom="villaginestre.it", order_channel=.7),
    dict(code="C02", name="Villa dei Gelsi Casa di Cura S.r.l.", nick="Villa dei Gelsi", tipo="privato", struttura="casa_di_cura",
         addr="Via Montanara 77", cap="40026", city="Imola", prov="BO", office="037", pay="bon60", scale=0.5, agent="mv05",
         basket="surgery", contact=("Roberta Ghini", "Ufficio acquisti"), dom="villadeigelsi.it", order_channel=.6),
    dict(code="C03", name="Centro Medico Porta Saragozza S.r.l.", nick="Porta Saragozza", tipo="privato", struttura="poliambulatorio",
         addr="Via Saragozza 154", cap="40135", city="Bologna", prov="BO", office="037", pay="riba60", scale=0.15, agent="mv05",
         basket="outpatient", contact=("Monica Lolli", "Segreteria amministrativa"), dom="cmportasaragozza.it", order_channel=.8),
    dict(code="C04", name="Casa di Cura Santa Liberata S.r.l.", nick="Santa Liberata", tipo="privato", struttura="casa_di_cura",
         addr="Via Giardini 1260", cap="41126", city="Modena", prov="MO", office="036", pay="bon90", scale=0.6, agent="mv05",
         basket="surgery_cvc", contact=("Dott. Luca Barbieri", "Direttore sanitario"), dom="santaliberata.it", order_channel=.5),
    dict(code="C05", name="Ospedale Privato Accreditato Villa Mirasole S.r.l.", nick="Villa Mirasole", tipo="privato",
         struttura="casa_di_cura", addr="Via Ravenna 640", cap="44124", city="Ferrara", prov="FE", office="038", pay="bon60",
         scale=0.6, agent="mv05", basket="surgery_cvc", contact=("Elena Tassinari", "Ufficio acquisti e logistica"),
         dom="villamirasole.it", order_channel=.6),
    dict(code="C06", name="Poliambulatorio Ravennate Salus S.r.l.", nick="Salus Ravenna", tipo="privato", struttura="poliambulatorio",
         addr="Via Faentina 88", cap="48124", city="Ravenna", prov="RA", office="039", pay="riba60", scale=0.12, agent="mv05",
         basket="outpatient", contact=("Patrizia Zannoni", "Amministrazione"), dom="salusravenna.it", order_channel=.9),
    dict(code="C07", name="RSA Il Glicine Società Cooperativa Sociale", nick="RSA Il Glicine", tipo="privato", struttura="rsa",
         addr="Via Marconi 51", cap="40033", city="Casalecchio di Reno", prov="BO", office="037", pay="riba60", scale=0.18,
         agent="mv05", basket="nursing", contact=("Franca Lodi", "Coordinatrice infermieristica"), dom="rsailglicine.it", order_channel=.8),
    dict(code="C08", name="Centro Dialisi Emilia S.r.l.", nick="Centro Dialisi Emilia", tipo="privato", struttura="dialisi",
         addr="Via Emilia all'Angelo 31", cap="42124", city="Reggio Emilia", prov="RE", office="035", pay="bon60", scale=0.25,
         agent="mv05", basket="dialysis", contact=("Dott. Paolo Iori", "Responsabile sanitario"), dom="centrodialisiemilia.it", order_channel=.7),
    dict(code="C09", name="Casa di Cura Villa Fiorita del Reno S.r.l.", nick="Villa Fiorita", tipo="privato", struttura="casa_di_cura",
         addr="Via Emilia Ponente 418", cap="40133", city="Bologna", prov="BO", office="037", pay="bon60", scale=0.55, agent="mv05",
         basket="surgery_cvc", contact=("Giada Zanotti", "Ufficio acquisti"), dom="villafioritadelreno.it", order_channel=.7),
    dict(code="C10", name="Day Surgery Modena Est S.r.l.", nick="Day Surgery Modena", tipo="privato", struttura="poliambulatorio",
         addr="Strada Vignolese 1150", cap="41126", city="Modena", prov="MO", office="036", pay="bon60", scale=0.3, agent="mv05",
         basket="daysurgery", contact=("Chiara Bellei", "Coordinatrice di sala"), dom="dsmodenaest.it", order_channel=.8),
    dict(code="C11", name="Fondazione Casa di Riposo San Vitale", nick="San Vitale", tipo="privato", struttura="rsa",
         addr="Via San Vitale 136", cap="40125", city="Bologna", prov="BO", office="037", pay="bon60", scale=0.15, agent="mv05",
         basket="nursing", contact=("Suor Maria Grazia Neri", "Economato"), dom="fondazionesanvitale.it", order_channel=.5,
         no_sdi=True),
    dict(code="C12", name="Ospedale Privato Accreditato Villa Tamerici S.r.l.", nick="Villa Tamerici", tipo="privato",
         struttura="casa_di_cura", addr="Via Granarolo 75", cap="48018", city="Faenza", prov="RA", office="039", pay="riba60",
         scale=0.45, agent="mv05", basket="surgery", contact=("Daniele Fabbri", "Responsabile approvvigionamenti"),
         dom="villatamerici.it", order_channel=.6),
    dict(code="C13", name="Centro Ortopedico Emiliano S.r.l.", nick="Centro Ortopedico Emiliano", tipo="privato",
         struttura="casa_di_cura", addr="Via Pansa 22", cap="42124", city="Reggio Emilia", prov="RE", office="035", pay="bon60",
         scale=0.5, agent="mv04", basket="ortho", contact=("Dott. Matteo Corradini", "Direttore sanitario"), dom="centroortopedicoemiliano.it",
         order_channel=.7),
    dict(code="C14", name="Poliambulatorio San Felice S.r.l.", nick="San Felice Parma", tipo="privato", struttura="poliambulatorio",
         addr="Via Emilia Est 21", cap="43123", city="Parma", prov="PR", office="034", pay="riba60", scale=0.1, agent="mv05",
         basket="outpatient", contact=("Sonia Ugolotti", "Amministrazione"), dom="poliambulatoriosanfelice.it", order_channel=.9),
    dict(code="C15", name="Casa di Cura Prof. Lambertini S.r.l.", nick="Lambertini", tipo="privato", struttura="casa_di_cura",
         addr="Via dell'Osservanza 19", cap="40136", city="Bologna", prov="BO", office="037", pay="bon90", scale=0.5, agent="mv04",
         basket="surgery_ortho", contact=("Dott.ssa Anna Lambertini", "Amministratore delegato"), dom="clinicalambertini.it", order_channel=.6),
    dict(code="C16", name="Hospice Colline Bolognesi Società Cooperativa Sociale", nick="Hospice Colline", tipo="privato",
         struttura="hospice", addr="Via Nazionale 44", cap="40065", city="Pianoro", prov="BO", office="037", pay="bon60",
         scale=0.1, agent="mv05", basket="nursing", contact=("Ilaria Bonetti", "Coordinatrice"), dom="hospicecolline.it", order_channel=.8,
         pec_only=True),
    dict(code="C17", name="Centro di Medicina dello Sport Navile S.r.l.", nick="Medicina Sport Navile", tipo="privato",
         struttura="poliambulatorio", addr="Via del Navile 9", cap="40131", city="Bologna", prov="BO", office="037", pay="riba60",
         scale=0.08, agent="mv05", basket="outpatient", contact=("Davide Righi", "Direttore amministrativo"), dom="medsportnavile.it",
         order_channel=.9),
]
PAY_TXT = {"riba60": ("Ri.Ba. 60 gg d.f.f.m.", "MP12", 60), "bon60": ("Bonifico 60 gg d.f.f.m.", "MP05", 60),
           "bon90": ("Bonifico 90 gg d.f.f.m.", "MP05", 90), "pa60": ("Bonifico 60 gg d.r.f.", "MP05", 60)}
STRUTTURA_TXT = {"azienda_sanitaria": "Azienda sanitaria pubblica", "azienda_ospedaliera": "Azienda ospedaliera pubblica",
                 "irccs": "IRCCS pubblico", "casa_di_cura": "Casa di cura privata (ospedale privato)",
                 "poliambulatorio": "Poliambulatorio / day surgery", "rsa": "Residenza sanitaria assistenziale",
                 "hospice": "Hospice", "dialisi": "Centro dialisi"}
HOSPITAL = {"azienda_sanitaria", "azienda_ospedaliera", "irccs", "casa_di_cura"}
BASKETS = {
    "surgery_ortho": ["MV-TEL-U150", "MV-TEL-KIT1", "MV-TEL-KIT2", "MV-CAM-RL", "MV-CAM-RXL", "MV-TEL-MAY", "MV-SIR-0500",
                      "MV-SIR-1000", "MV-AGO-2140", "MV-AGC-2025", "MV-INF-0180", "MV-MED-TNT", "MV-MED-SC10", "MV-GUA-NM",
                      "MV-CIR-AD180", "MV-FIL-HME", "MV-VCO-3514", "MV-VCO-3520", "MV-VCO-4530", "MV-PLC-3506", "MV-PLC-DRA",
                      "MV-STA-CUT"],
    "surgery": ["MV-TEL-U150", "MV-TEL-KIT1", "MV-CAM-RL", "MV-CAM-RXL", "MV-TEL-MAY", "MV-SIR-0500", "MV-SIR-1000",
                "MV-SIR-2000", "MV-AGO-2140", "MV-AGC-1820", "MV-AGC-2025", "MV-INF-0180", "MV-INF-0250", "MV-MED-TNT",
                "MV-GUA-NM", "MV-GUA-NL", "MV-CIR-AD180", "MV-FIL-HME", "MV-STA-LIN60", "MV-STA-RIC60B", "MV-STA-CUT"],
    "surgery_cvc": ["MV-TEL-U150", "MV-TEL-KIT1", "MV-CAM-RL", "MV-SIR-0500", "MV-SIR-1000", "MV-AGO-2140", "MV-AGC-2025",
                    "MV-AGC-2225", "MV-INF-0180", "MV-INF-0250", "MV-CVC-0712", "MV-CVC-0715", "MV-RUB-3V00", "MV-PRL-0150",
                    "MV-MED-TNT", "MV-MED-SC10", "MV-GUA-NM", "MV-CIR-AD180", "MV-FIL-HME", "MV-STA-LIN60",
                    "MV-STA-RIC60B", "MV-STA-RIC60V", "MV-STA-CIR28"],
    "ortho": ["MV-VCO-3514", "MV-VCO-3520", "MV-VCO-4530", "MV-VSP-6545", "MV-PLC-3506", "MV-PLC-3508", "MV-PLC-DRA",
              "MV-TEL-KIT2", "MV-CAM-RL", "MV-CAM-RXL", "MV-MED-TNT", "MV-GUA-NM", "MV-SIR-1000"],
    "outpatient": ["MV-SIR-0250", "MV-SIR-0500", "MV-AGO-2330", "MV-GUA-NS", "MV-GUA-NM", "MV-MED-TNT", "MV-MED-SC10",
                   "MV-TEL-U150"],
    "nursing": ["MV-SIR-0500", "MV-SIR-1000", "MV-AGO-2330", "MV-AGC-2225", "MV-INF-0180", "MV-GUA-NM", "MV-GUA-NL",
                "MV-MED-SC10", "MV-MED-ID20", "MV-MED-ALG", "MV-MED-AG10", "MV-MAS-O2A"],
    "dialysis": ["MV-CVC-0712", "MV-CVC-0715", "MV-SIR-1000", "MV-SIR-2000", "MV-GUA-NM", "MV-GUA-NL", "MV-INF-0180",
                 "MV-RUB-3V00", "MV-PRL-0150", "MV-MED-TNT"],
    "daysurgery": ["MV-TEL-U150", "MV-TEL-KIT2", "MV-CAM-RL", "MV-SIR-0500", "MV-AGO-2140", "MV-AGC-2025", "MV-GUA-NM",
                   "MV-MED-TNT", "MV-STA-CUT", "MV-CIR-AD180", "MV-FIL-HME", "MV-MAS-O2A"],
}
for c in CUSTOMERS:
    rc = R("cli", c["code"])
    c["ts"] = f"C00{12 + int(c['code'][1:]) * 3:03d}" if c["tipo"] == "pubblico" else f"C00{200 + int(c['code'][1:]) * 11:03d}"
    c["piva"] = piva_rand(rc, c["office"])
    if c["tipo"] == "pubblico":
        c["cf"] = c["piva"]
        c["ipa"] = code(rc, 6)
        c["cod_dest"] = c["ipa"]
        c["pec"] = f"protocollo@{c['pec_dom']}"
        c["pay"] = "pa60"
        c["split"] = True
    else:
        c["cf"] = c["piva"]
        c["ipa"] = ""
        c["cod_dest"] = "0000000" if (c.get("no_sdi") or c.get("pec_only")) else code(rc, 7)
        c["pec"] = "" if c.get("no_sdi") else f"{c['dom'].split('.')[0]}@pec.{c['dom']}"
        c["split"] = False
    c["ts_name"] = c["name"].upper().replace("SOCIETÀ", "SOCIETA'").replace("À", "A'")
    c["email"] = f"{'acquisti' if c['tipo'] == 'privato' else 'farmacia.dm'}@{c['dom']}"
CU = {c["code"]: c for c in CUSTOMERS}
# a few customers are known in TeamSystem under a different/short name (data entry) - all recorded here
CU["P02"]["ts_name"] = "AZ. OSP.-UNIV. POLICLINICO FELSINEO"
CU["P05"]["ts_name"] = "IST. ORTOPEDICO VILLA ALDROVANDI IRCCS"
CU["C09"]["ts_name"] = "VILLA FIORITA DEL RENO SRL"
CU["C16"]["ts_name"] = "HOSPICE COLLINE BOLOGNESI SOC.COOP.SOC."
# P02: office code. The typo used once in July (SdI rejection) is generated below.
# Private-clinic discounts on the list price (Condizioni clienti privati)
DISCOUNT = {"C01": 18, "C02": 15, "C03": 8, "C04": 16, "C05": 15, "C06": 6, "C07": 10, "C08": 12, "C09": 16, "C10": 12,
            "C11": 10, "C12": 15, "C13": 17, "C14": 6, "C15": 14, "C16": 10, "C17": 5}

# ------------------------------------------------------------------ tenders, lots, contracts
TENDERS = [
    dict(id="G1", ente="P02", oggetto="Procedura aperta per la fornitura triennale di cateteri venosi centrali, PICC e cateteri venosi periferici di sicurezza",
         procedura="Procedura aperta (art. 71 D.Lgs. 36/2023), criterio dell'offerta economicamente più vantaggiosa", stato="aggiudicata",
         pubblicazione="2025-04-14", scadenza_offerte="2025-05-30", aggiudicazione="2025-08-28", decorrenza="2025-10-01", mesi=36,
         rup="Dott. Federico Righini", determina="Determinazione dirigenziale n. 1147 del 28/08/2025",
         lotti=[("1", "Cateteri venosi centrali in poliuretano 1-2-3 lumi", ["MV-CVC-0712", "MV-CVC-0715", "MV-CVC-0516"], "aggiudicato"),
                ("2", "Cateteri PICC", ["MV-PICC-0450"], "non_aggiudicato"),
                ("3", "Cateteri venosi periferici di sicurezza", ["MV-AGC-1820", "MV-AGC-2025", "MV-AGC-2225"], "aggiudicato")]),
    dict(id="G2", ente="P05", oggetto="Fornitura di mezzi di osteosintesi in titanio (viti e placche) per l'IRCCS",
         procedura="Procedura aperta (art. 60 D.Lgs. 50/2016), criterio dell'offerta economicamente più vantaggiosa", stato="aggiudicata",
         pubblicazione="2024-09-02", scadenza_offerte="2024-10-21", aggiudicazione="2025-01-29", decorrenza="2025-03-01", mesi=36,
         rup="Dott.ssa Elisa Monari", determina="Delibera del Direttore Generale n. 58 del 29/01/2025",
         lotti=[("4", "Viti corticali e spongiose in titanio", ["MV-VCO-3514", "MV-VCO-3520", "MV-VCO-4530", "MV-VSP-6545"], "aggiudicato"),
                ("5", "Placche a stabilità angolare", ["MV-PLC-3506", "MV-PLC-3508", "MV-PLC-DRA"], "aggiudicato")]),
    dict(id="G3", ente="P01", oggetto="Fornitura biennale di medicazioni avanzate per le strutture aziendali",
         procedura="Procedura aperta (art. 71 D.Lgs. 36/2023), criterio del minor prezzo", stato="aggiudicata",
         pubblicazione="2025-11-17", scadenza_offerte="2026-01-09", aggiudicazione="2026-03-05", decorrenza="2026-04-01", mesi=24,
         rup="Dott.ssa Laura Cevolani", determina="Determinazione n. 412 del 05/03/2026",
         lotti=[("2", "Medicazioni in schiuma all'argento", ["MV-MED-AG10", "MV-MED-AG15"], "aggiudicato"),
                ("6", "Medicazioni idrocolloidali e alginati", ["MV-MED-ID20", "MV-MED-ALG"], "aggiudicato")]),
    dict(id="G4", ente="P03", oggetto="Fornitura triennale di suturatrici meccaniche lineari e circolari e relative ricariche",
         procedura="Procedura aperta (art. 60 D.Lgs. 50/2016), criterio dell'offerta economicamente più vantaggiosa", stato="aggiudicata",
         pubblicazione="2025-02-03", scadenza_offerte="2025-03-21", aggiudicazione="2025-06-12", decorrenza="2025-07-01", mesi=36,
         rup="Dott.ssa Silvia Pancaldi", determina="Determinazione n. 903 del 12/06/2025",
         lotti=[("1", "Suturatrici lineari taglia e cuci e ricariche", ["MV-STA-LIN60", "MV-STA-RIC60B", "MV-STA-RIC60V"], "aggiudicato"),
                ("3", "Suturatrici circolari", ["MV-STA-CIR28"], "aggiudicato")]),
    dict(id="G5", ente="P07", oggetto="Fornitura triennale di circuiti per anestesia, filtri e accessori per ventilazione",
         procedura="Procedura aperta (art. 71 D.Lgs. 36/2023), criterio del minor prezzo", stato="aggiudicata",
         pubblicazione="2025-07-07", scadenza_offerte="2025-09-05", aggiudicazione="2025-11-20", decorrenza="2026-01-01", mesi=36,
         rup="Ing. Giacomo Bergonzi", determina="Delibera n. 1882 del 20/11/2025",
         lotti=[("U", "Lotto unico: circuiti, filtri HME, maschere e palloni", ["MV-CIR-AD180", "MV-CIR-PED", "MV-FIL-HME", "MV-MAS-O2A", "MV-PAL-2L"], "aggiudicato")]),
    dict(id="G6", ente="P04", oggetto="Procedura aperta in forma aggregata (AUSL Terre del Panaro capofila e AUSL Val d'Enza) per la fornitura di siringhe, aghi e accessori per infusione",
         procedura="Procedura aperta in forma aggregata (art. 62 D.Lgs. 36/2023), criterio del minor prezzo", stato="aggiudicata",
         pubblicazione="2025-06-23", scadenza_offerte="2025-08-01", aggiudicazione="2025-10-09", decorrenza="2025-11-01", mesi=24,
         rup="Dott. Marco Ferrarini", determina="Determinazione n. 1520 del 09/10/2025",
         lotti=[("1", "Siringhe monouso luer lock", ["MV-SIR-0250", "MV-SIR-0500", "MV-SIR-1000", "MV-SIR-2000", "MV-SIR-5000"], "aggiudicato"),
                ("2", "Aghi ipodermici, rubinetti e prolunghe", ["MV-AGO-2140", "MV-AGO-2330", "MV-RUB-3V00", "MV-PRL-0150"], "aggiudicato")],
         enti=["P04", "P08"]),
    dict(id="G7", ente="P06", oggetto="Procedura aperta per la fornitura quadriennale di teli e camici chirurgici sterili monouso",
         procedura="Procedura aperta (art. 71 D.Lgs. 36/2023), criterio dell'offerta economicamente più vantaggiosa", stato="in_corso",
         pubblicazione="2026-10-26", scadenza_offerte="2026-12-18", aggiudicazione="", decorrenza="", mesi=48,
         rup="Dott. Andrea Pasini", determina="Determinazione a contrarre n. 1733 del 20/10/2026",
         lotti=[("3", "Teli chirurgici e kit procedurali sterili", ["MV-TEL-U150", "MV-TEL-KIT1", "MV-TEL-KIT2", "MV-TEL-MAY"], "offerta_in_preparazione"),
                ("4", "Camici chirurgici rinforzati sterili", ["MV-CAM-RL", "MV-CAM-RXL"], "offerta_in_preparazione")]),
    dict(id="G8", ente="P08", oggetto="Procedura aperta per la fornitura triennale di cateteri venosi periferici di sicurezza",
         procedura="Procedura aperta (art. 71 D.Lgs. 36/2023), criterio dell'offerta economicamente più vantaggiosa", stato="in_corso",
         pubblicazione="2026-11-02", scadenza_offerte="2027-01-12", scadenza_originale="2026-12-22", aggiudicazione="", decorrenza="", mesi=36,
         rup="Dott.ssa Giovanna Tirelli", determina="Determinazione a contrarre n. 2210 del 28/10/2026",
         lotti=[("1", "Cateteri venosi periferici di sicurezza con valvola", ["MV-AGC-1820", "MV-AGC-2025", "MV-AGC-2225"], "offerta_in_preparazione")]),
]
for t in TENDERS:
    t.setdefault("enti", [t["ente"]])
    t.setdefault("scadenza_originale", "")
TEN = {t["id"]: t for t in TENDERS}


def cig(rng):
    return "".join(rng.choice("0123456789ABCDEF") for _ in range(10))


# adjudicated price = list price x (1 - discount offered in the tender)
TENDER_DISCOUNT = {"G1": Decimal("0.17"), "G2": Decimal("0.22"), "G3": Decimal("0.19"), "G4": Decimal("0.066"),
                   "G5": Decimal("0.21"), "G6": Decimal("0.24")}
GARA_LOTS = []
CONTRACTS = []
CPRICE = {}  # (contract id, item) -> adjudicated price
for t in TENDERS:
    rt = R("gara", t["id"])
    for (lot, desc, its, esito) in t["lotti"]:
        base = sum(IT[i]["price"] * IT[i]["base"] * Decimal("2.4") * Decimal(str(t["mesi"])) for i in its)
        base = m2(base.quantize(Decimal("1000"), ROUND_HALF_UP))
        lot_cig = cig(rt)
        row = dict(gara=t["id"], lotto=lot, cig=lot_cig, descrizione=desc, articoli=its, base_asta=base, esito=esito,
                   importo_aggiudicato="", ribasso_pct="")
        if esito == "aggiudicato":
            disc = TENDER_DISCOUNT[t["id"]]
            row["importo_aggiudicato"] = m2(base * (1 - disc - Decimal("0.03")))
            row["ribasso_pct"] = str(((disc + Decimal("0.03")) * 100).quantize(Decimal("0.01")))
            for ente in t["enti"]:
                cid = f"CT-{t['id']}-L{lot}-{ente}"
                cig_ente = lot_cig if ente == t["ente"] else cig(R("cig-derivato", t["id"], lot, ente))
                dec = D.fromisoformat(t["decorrenza"])
                y2, m2_ = divmod(dec.month - 1 + t["mesi"], 12)
                end = D(dec.year + y2, m2_ + 1, 1) - TD(days=1)
                CONTRACTS.append(dict(id=cid, cliente=ente, gara=t["id"], lotto=lot, cig=cig_ente, cig_padre=lot_cig if ente != t["ente"] else "",
                                      tipo="gara", decorrenza=dec.isoformat(), scadenza=end.isoformat(),
                                      importo_massimo=m2(row["importo_aggiudicato"] * (Decimal("0.6") if ente != t["ente"] else Decimal("1")))
                                      if len(t["enti"]) > 1 else row["importo_aggiudicato"], articoli=its,
                                      residual_life_min="2/3" if t["id"] in ("G3", "G1") else ""))
                for i in its:
                    CPRICE[(cid, i)] = p4(IT[i]["price"] * (1 - disc)) if IT[i]["price"] < 1 else m2(IT[i]["price"] * (1 - disc))
        GARA_LOTS.append(row)
# direct awards (affidamenti diretti, art. 50 D.Lgs. 36/2023) with their own CIG
DIRECT = [("P01", ["MV-GUA-NS", "MV-GUA-NM", "MV-GUA-NL"], "2026-01-15", 12, Decimal("0.10")),
          ("P02", ["MV-TEL-U150", "MV-TEL-KIT1", "MV-CAM-RL", "MV-CAM-RXL"], "2026-02-01", 12, Decimal("0.12")),
          ("P03", ["MV-SIR-0500", "MV-SIR-1000", "MV-AGO-2140"], "2026-03-01", 12, Decimal("0.15")),
          ("P05", ["MV-TEL-KIT2", "MV-CAM-RL", "MV-CAM-RXL"], "2026-01-10", 12, Decimal("0.12")),
          ("P06", ["MV-GUA-NM", "MV-GUA-NL", "MV-MED-SC10", "MV-MED-TNT"], "2026-05-04", 12, Decimal("0.08")),
          ("P07", ["MV-SIR-1000", "MV-SIR-2000", "MV-SIR-5000"], "2026-04-01", 12, Decimal("0.14")),
          ("P09", ["MV-AGC-2025", "MV-AGC-2225", "MV-INF-0180", "MV-CIR-AD180", "MV-FIL-HME", "MV-MED-SC10"], "2026-02-16", 12, Decimal("0.10")),
          ("P08", ["MV-MED-AG10", "MV-MED-SC10", "MV-GUA-NM"], "2026-03-16", 12, Decimal("0.09"))]
for k, (ente, its, dec, mesi, disc) in enumerate(DIRECT, 1):
    cid = f"CT-AD{k:02d}-{ente}"
    dd_ = D.fromisoformat(dec)
    y2, m2_ = divmod(dd_.month - 1 + mesi, 12)
    end = D(dd_.year + y2, m2_ + 1, 1) - TD(days=1)
    tot = m2(sum(IT[i]["price"] * IT[i]["base"] for i in its) * Decimal(str(CU[ente]["scale"])) * 12 * Decimal("0.9"))
    tot = min(tot.quantize(Decimal("100")), Decimal("139000.00"))  # direct award ceiling for supplies: EUR 140,000
    CONTRACTS.append(dict(id=cid, cliente=ente, gara="", lotto="", cig=cig(R("cig-ad", ente, k)), cig_padre="", tipo="affidamento_diretto",
                          decorrenza=dec, scadenza=end.isoformat(), importo_massimo=tot, articoli=its, residual_life_min=""))
    for i in its:
        CPRICE[(cid, i)] = p4(IT[i]["price"] * (1 - disc)) if IT[i]["price"] < 1 else m2(IT[i]["price"] * (1 - disc))
CT = {c["id"]: c for c in CONTRACTS}

# The G4 price revision (trap): Haverford +3% from 1 Sep 2026, requested to P03 but rejected; invoiced anyway
REVISION = {"contract_lot": "1", "gara": "G4", "from": D(2026, 9, 1), "pct": Decimal("0.03"),
            "items": ["MV-STA-LIN60", "MV-STA-RIC60B", "MV-STA-RIC60V"], "request": D(2026, 6, 18), "rejected": D(2026, 9, 22)}


def contract_price(cid, item, day):
    p = CPRICE[(cid, item)]
    c = CT[cid]
    if c["gara"] == "G4" and c["lotto"] == "1" and item in REVISION["items"] and day >= REVISION["from"]:
        return m2(p * (1 + REVISION["pct"]))
    return p


def list_price(item):
    return IT[item]["price"]


def private_price(cust, item):
    p = IT[item]["price"] * (1 - Decimal(DISCOUNT[cust]) / 100)
    return p4(p) if IT[item]["price"] < 1 else m2(p)


# ------------------------------------------------------------------ demand: customer orders
def round_pack(q, pack):
    q = max(pack, int(q))
    return int(-(-q // pack) * pack)


ORDERS, OLINES = [], []
_ord_n = {"OC": 1184}
_nso_n = defaultdict(lambda: 0)


def new_order(cust, day, channel, contract=None, ext_ref="", lines=()):
    _ord_n["OC"] += 1
    oid = f"OC26/{_ord_n['OC']:05d}"
    o = dict(id=oid, cliente=cust, data=day.isoformat(), canale=channel, contratto=contract or "",
             cig=CT[contract]["cig"] if contract else "", rif_cliente=ext_ref, stato="evaso")
    ORDERS.append(o)
    for n, (item, qty, price) in enumerate(lines, 1):
        OLINES.append(dict(ordine=oid, riga=n, articolo=item, qta=qty, prezzo=price, qta_evasa=0))
    return o


for (y, m) in MONTHS:
    days = bdays_in(y, m)
    for c in CUSTOMERS:
        rc = R("orders", c["code"], y, m)
        if c["tipo"] == "pubblico":
            for ct in [x for x in CONTRACTS if x["cliente"] == c["code"]]:
                if D.fromisoformat(ct["decorrenza"]) > D(y, m, 28):
                    continue
                n_orders = 1 if ct["tipo"] == "affidamento_diretto" or c["scale"] < 1 else rc.choice([1, 1, 2])
                if m == 8:
                    n_orders = 1
                picks = sorted(rc.sample(days[:len(days) // 2] if n_orders == 2 else days[:-3], n_orders))
                if n_orders == 2:
                    picks[1] = days[min(len(days) - 3, days.index(picks[0]) + rc.randint(8, 11))]
                for od in picks:
                    lines = []
                    for item in ct["articoli"]:
                        if rc.random() < (0.9 if len(ct["articoli"]) <= 3 else 0.78):
                            mult = Decimal(str(c["scale"] * (0.85 if ct["tipo"] == "affidamento_diretto" else 1.0)))
                            q = float(IT[item]["base"] * mult) / n_orders * rc.uniform(0.7, 1.3) * (0.6 if m == 8 else 1)
                            lines.append((item, round_pack(q, IT[item]["pack"]), contract_price(ct["id"], item, od)))
                    if not lines:
                        item = ct["articoli"][0]
                        lines.append((item, round_pack(float(IT[item]["base"]) * c["scale"] / 2, IT[item]["pack"]),
                                      contract_price(ct["id"], item, od)))
                    _nso_n[c["code"]] += 1
                    ext = f"{c['nso']}-ORD-2026-{_nso_n[c['code']] + 300 * (int(c['code'][1:]) % 3) + 41:05d}"
                    new_order(c["code"], od, "NSO", ct["id"], ext, lines)
        else:
            n_orders = rc.choice([1, 2, 2]) if c["scale"] >= 0.3 else rc.choice([1, 1, 2])
            if m == 8:
                n_orders = 1
            picks = sorted(rc.sample(days[:-2], n_orders))
            basket = BASKETS[c["basket"]]
            for k, od in enumerate(picks):
                lines = []
                for item in basket:
                    p = 0.55 if len(basket) > 15 else 0.7
                    if c["code"] == "C09" and item in ("MV-CVC-0715",) and (y, m) in ((2026, 8), (2026, 9)):
                        p = 1.1
                    if c["code"] in ("C01", "C13", "C15") and item.startswith(("MV-VCO", "MV-PLC")):
                        p = 0.9
                    if rc.random() < p:
                        q = float(IT[item]["base"]) * c["scale"] * 0.55 / n_orders * rc.uniform(0.6, 1.4)
                        lines.append((item, round_pack(q, IT[item]["pack"] if IT[item]["pack"] <= 12 else max(10, IT[item]["pack"] // 5)),
                                      private_price(c["code"], item)))
                if not lines:
                    item = basket[0]
                    lines.append((item, IT[item]["pack"], private_price(c["code"], item)))
                ch = "email" if rc.random() < c["order_channel"] else rc.choice(["telefono", "telefono", "agente"])
                ref = f"Ord. {rc.randint(100, 999)}/{str(y)[2:]}" if ch == "email" and rc.random() < 0.6 else ""
                new_order(c["code"], od, ch, None, ref, lines)

ORD = {o["id"]: o for o in ORDERS}
OL_BY = defaultdict(list)
for l in OLINES:
    OL_BY[l["ordine"]].append(l)

# ------------------------------------------------------------------ supply: lots and goods receipts
LOTS = {}           # lot -> dict
LOT_QTY = {}        # lot -> available qty
RECEIPTS, RLINES = [], []
_lot_seq = defaultdict(lambda: 0)


def lot_code(mfr, item, made):
    _lot_seq[mfr] += 1
    n = _lot_seq[mfr]
    r = R("lotcode", mfr, item, made.isoformat(), n)
    if mfr == "M01":
        return f"VT{made.year % 100}{'ABCDEFGHJKLM'[made.month - 1]}{r.randint(1000, 9999)}"
    if mfr == "M02":
        return f"OR-{made.year % 100}{made.month:02d}-{r.randint(100, 399)}"
    if mfr == "M03":
        return f"A{made.year % 100}-{r.randint(1000, 4999)}"
    if mfr == "M04":
        return f"STX{made.year % 100}{made.month:02d}{r.randint(100, 999)}"
    if mfr == "M05":
        return f"KW{made.year % 100}{r.randint(10000, 99999)}"
    if mfr == "M06":
        return f"LH{made.strftime('%y%m%d')}"[:8] + f"{r.randint(1, 9)}"
    if mfr == "M07":
        return f"HSL-P{r.randint(40000, 49999)}"
    return f"NR{made.year % 100}{made.month:02d}-{r.randint(1, 40):02d}"


CAMPAIGN = {"M01": 75, "M02": 40, "M03": 120, "M04": 95, "M05": 90, "M06": 120, "M07": 100, "M08": 90}
CURRENT_LOT = {}


def make_lot(item, made, qty, receipt_id, received, force_new=False):
    """A production lot can be shipped in several deliveries: reuse the item's current lot while the campaign lasts."""
    cur = CURRENT_LOT.get(item)
    if cur and not force_new and (made - D.fromisoformat(LOTS[cur]["data_produzione"])).days < CAMPAIGN[IT[item]["mfr"]]:
        LOTS[cur]["qta_caricata"] += qty
        LOTS[cur]["carichi"].append(receipt_id)
        LOT_QTY[cur] += qty
        return cur
    mfr = IT[item]["mfr"]
    lot = lot_code(mfr, item, made)
    while lot in LOTS:
        lot = lot_code(mfr, item, made)
    sh = IT[item]["shelf"]
    y2, m2_ = divmod(made.month - 1 + sh, 12)
    exp = month_end(made.year + y2, m2_ + 1)
    LOTS[lot] = dict(lotto=lot, articolo=item, fabbricante=mfr, data_produzione=made.isoformat(), scadenza=exp.isoformat(),
                     data_carico=received.isoformat(), qta_caricata=qty, carico=receipt_id, carichi=[receipt_id])
    LOT_QTY[lot] = qty
    CURRENT_LOT[item] = lot
    return lot


# demand by item and half-month window, to size the receipts
need = defaultdict(int)
for o in ORDERS:
    od = D.fromisoformat(o["data"])
    for l in OL_BY[o["id"]]:
        need[(l["articolo"], od.year, od.month)] += l["qta"]

_rec_n = defaultdict(lambda: 0)
SUP_DDT_N = {"M01": 6120, "M02": 1102, "M03": 3880}


def receipt_days(s, y, m):
    days = bdays_in(y, m)
    if s["freq"] == "biweekly":
        return [days[1], days[min(len(days) - 1, 11)]]
    return [days[min(len(days) - 1, 4)]]


# opening stock at 31 May 2026: two lots per item (older one first), received in April and May
for it in ITEMS:
    ro = R("open", it["code"])
    first = need[(it["code"], 2026, 6)] + need[(it["code"], 2026, 7)] // 2
    q1 = round_pack(first * 0.45 + it["pack"], it["pack"])
    q2 = round_pack(first * 0.75 + it["pack"], it["pack"])
    made1 = D(2026, 1, 1) - TD(days=ro.randint(60, 300))
    if it["code"] == "MV-MED-AG10":
        made1 = D(2024, 7, 9)  # old lot: residual shelf life under 2/3 when shipped to P01 (tender G3 requires 2/3)
    made2 = D(2026, 3, 1) + TD(days=ro.randint(0, 40))
    RECEIPTS.append(dict(id=f"CAR-APERTURA-{it['code']}", fornitore=it["mfr"], data=D(2026, 4, 20).isoformat(), ddt_fornitore="",
                         data_ddt_fornitore="", apertura=True))
    l1 = make_lot(it["code"], made1, q1, f"CAR-APERTURA-{it['code']}", D(2026, 4, 20), force_new=True)
    l2 = make_lot(it["code"], made2, q2, f"CAR-APERTURA-{it['code']}", D(2026, 5, 18), force_new=True)
    LOTS[l1]["apertura"] = True
    LOTS[l2]["apertura"] = True

# receipts in the period
for (y, m) in MONTHS:
    for s in SUPPLIERS:
        if s["kind"] != "fabbricante":
            continue
        its = [i for i in ITEMS if i["mfr"] == s["code"]]
        rdays = receipt_days(s, y, m)
        for k, rd in enumerate(rdays):
            nxt = (y, m + 1) if m < 12 else (y + 1, 1)
            share = 1 / len(rdays)
            lines = []
            for it in its:
                q = (need[(it["code"], *nxt)] if nxt in MONTHS else need[(it["code"], y, m)]) * share * 1.05 + \
                    need[(it["code"], y, m)] * share * 0.1
                if q <= 0:
                    continue
                lines.append((it["code"], round_pack(q, it["pack"])))
            if not lines:
                continue
            _rec_n[s["code"]] += 1
            rid = f"CAR26/{s['code']}-{_rec_n[s['code']]:02d}"
            rr = R("rec", rid)
            ship = rd - TD(days=s["lead"] // 2 + rr.randint(0, 2))
            while not is_bd(ship, HOL_IT):
                ship -= TD(days=1)
            if s["code"] in SUP_DDT_N:
                SUP_DDT_N[s["code"]] += rr.randint(9, 30)
                sddt = f"{SUP_DDT_N[s['code']]}/{y % 100}" if s["code"] != "M02" else f"DDT {SUP_DDT_N[s['code']]}"
            else:
                sddt = {"M04": f"LS-{y}-{rr.randint(40000, 49999)}", "M05": f"LF{rr.randint(7100000, 7199999)}",
                        "M06": f"{rr.randint(880000, 899999)}", "M07": f"DN-IE-{rr.randint(210000, 219999)}",
                        "M08": f"NR-DN-{rr.randint(26000, 26999)}"}[s["code"]]
            RECEIPTS.append(dict(id=rid, fornitore=s["code"], data=rd.isoformat(), ddt_fornitore=sddt,
                                 data_ddt_fornitore=ship.isoformat(), apertura=False))
            for item, q in lines:
                made = ship - TD(days=rr.randint(12, 30))
                force = False
                if item.startswith("MV-VCO") or item == "MV-VSP-6545":
                    # Orthelia screws: the first October lot was made just before the certificate expired (30/09/2026),
                    # the next ones after it
                    if rd.month == 10 and k == 0:
                        made, force = D(2026, 9, 24), True
                    elif rd >= D(2026, 10, 1):
                        made = D(2026, 10, 9) if rd.month == 10 else D(2026, 10, 9) + TD(days=rr.randint(0, 3))
                        force = CURRENT_LOT.get(item) and LOTS[CURRENT_LOT[item]]["data_produzione"] < "2026-10-01"
                lot = make_lot(item, made, q, rid, rd, force_new=bool(force))
                RLINES.append(dict(carico=rid, articolo=item, lotto=lot, qta=q, qta_ddt_fornitore=q))

# ------------------------------------------------------------------ shipments: DDT with FEFO lot allocation
# Two passes: the first finds the lots hit by the FSCA and the recall; the second blocks them from the notice date on.
LOT_QTY0 = dict(LOT_QTY)
REC_BY = {r["id"]: r for r in RECEIPTS}
FSCA_DATE = D(2026, 10, 13)
RECALL_DATE = D(2026, 11, 9)

ship_plan = []
for o in ORDERS:
    od = D.fromisoformat(o["data"])
    ro = R("ship", o["id"])
    sd = add_bd(od, ro.randint(1, 4) if o["canale"] == "NSO" else ro.randint(1, 3))
    split = o["canale"] == "NSO" and ro.random() < 0.12 and len(OL_BY[o["id"]]) > 1
    ship_plan.append((sd, o["id"], 0 if not split else 1))
    if split:
        ship_plan.append((add_bd(sd, ro.randint(4, 8)), o["id"], 2))
ship_plan.sort()


def simulate(blocks):
    """FEFO allocation of every order line; blocks = {lot: first day it can no longer be shipped}."""
    LOT_QTY.clear()
    LOT_QTY.update(LOT_QTY0)
    for l in OLINES:
        l["qta_evasa"] = 0
    ddts, dlines, short = [], [], []
    n = 3126

    def avail(item, day):
        ls = [l for l, x in LOTS.items() if x["articolo"] == item and D.fromisoformat(x["data_carico"]) <= day and LOT_QTY[l] > 0
              and (l not in blocks or day < blocks[l])]
        return sorted(ls, key=lambda l: (LOTS[l]["scadenza"], LOTS[l]["data_carico"], l))

    for sd, oid, part in ship_plan:
        o = ORD[oid]
        lines = OL_BY[oid]
        if part == 1:
            lines = lines[: len(lines) // 2 + 1]
        elif part == 2:
            lines = lines[len(OL_BY[oid]) // 2 + 1:]
        dn = n + 1
        rd = R("ddt", dn)
        cust = CU[o["cliente"]]
        ddt = dict(id=f"DDT-{dn}", numero=dn, data=sd.isoformat(), ordine=oid, cliente=o["cliente"],
                   destinazione=cust.get("deliver") or f"{cust['addr']}, {cust['cap']} {cust['city']} ({cust['prov']})",
                   vettore="Trasporti Sanitari Emiliani S.r.l.", ora_partenza=f"{rd.randint(7, 11):02d}:{rd.choice(['00', '15', '30', '45'])}",
                   colli=0, peso_kg=Decimal("0"), parziale=part > 0)
        mine = []
        for l in lines:
            q = l["qta"]
            for lot in avail(l["articolo"], sd):
                if q <= 0:
                    break
                take = min(q, LOT_QTY[lot])
                LOT_QTY[lot] -= take
                q -= take
                mine.append(dict(ddt=ddt["id"], riga=len(mine) + 1, ordine=oid, riga_ordine=l["riga"], articolo=l["articolo"],
                                 lotto=lot, scadenza=LOTS[lot]["scadenza"], qta=take, prezzo=l["prezzo"]))
                l["qta_evasa"] += take
            if q > 0:
                short.append((oid, l["articolo"], q))
        if not mine:
            continue
        n = dn
        dlines += mine
        ddt["colli"] = max(1, sum(-(-x["qta"] // IT[x["articolo"]]["pack"]) for x in mine) // 4)
        ddt["peso_kg"] = m2(Decimal(ddt["colli"]) * Decimal(str(rd.uniform(2.2, 6.5))))
        ddts.append(ddt)
    return ddts, dlines, short


DDTS, DLINES, SHORT = simulate({})
assert not SHORT, f"stock shortages: {SHORT[:5]}"
_ddt_by0 = {d["id"]: d for d in DDTS}
c09_cvc = [l for l in DLINES if _ddt_by0[l["ddt"]]["cliente"] == "C09" and l["articolo"] == "MV-CVC-0715"
           and D(2026, 8, 1) <= D.fromisoformat(_ddt_by0[l["ddt"]]["data"]) <= D(2026, 9, 30)]
assert c09_cvc, "C09 must receive MV-CVC-0715 in Aug-Sep"
fsca_lot1 = c09_cvc[0]["lotto"]
cands = sorted([l for l, x in LOTS.items() if x["articolo"] == "MV-CVC-0715" and l != fsca_lot1
                and "2026-06-01" <= x["data_carico"] <= "2026-09-30"], key=lambda l: LOTS[l]["data_carico"])
later = [l for l in cands if LOTS[l]["data_carico"] > LOTS[fsca_lot1]["data_carico"]]
fsca_lot2 = later[0] if later else cands[-1]
FSCA_LOTS = sorted([fsca_lot1, fsca_lot2])
recall_cands = sorted([l for l, x in LOTS.items() if x["articolo"] == "MV-MED-SC10" and "2026-07-01" <= x["data_carico"] <= "2026-09-30"],
                      key=lambda l: LOTS[l]["data_carico"])
RECALL_LOT = recall_cands[-1]
BLOCKS = {fsca_lot1: FSCA_DATE, fsca_lot2: FSCA_DATE, RECALL_LOT: RECALL_DATE}
# urgent replacement deliveries: what pass 1 shipped from a blocked lot after its block date is ordered again
for lot, since in sorted(BLOCKS.items()):
    item = LOTS[lot]["articolo"]
    q = sum(l["qta"] for l in DLINES if l["lotto"] == lot and D.fromisoformat(_ddt_by0[l["ddt"]]["data"]) >= since)
    if q <= 0:
        continue
    mfr = IT[item]["mfr"]
    rd = since  # the manufacturer ships unaffected stock together with the notice
    rid = f"CAR26/{mfr}-U{len([r for r in RECEIPTS if r['id'].startswith(f'CAR26/{mfr}-U')]) + 1}"
    if any(r["id"] == rid for r in RECEIPTS):
        continue
    rr = R("urgent", lot)
    ship = since - TD(days=1 if since.weekday() > 0 else 3)
    SUP_DDT_N[mfr] = SUP_DDT_N.get(mfr, 0) + 7
    sddt = f"{SUP_DDT_N[mfr]}/26" if mfr == "M01" else f"LF{rr.randint(7200000, 7299999)}"
    RECEIPTS.append(dict(id=rid, fornitore=mfr, data=rd.isoformat(), ddt_fornitore=sddt, data_ddt_fornitore=ship.isoformat(),
                         apertura=False, urgente=True))
    qq = round_pack(q * 1.1, IT[item]["pack"])
    newlot = make_lot(item, since - TD(days=rr.randint(8, 15)), qq, rid, rd, force_new=True)
    LOT_QTY0[newlot] = qq
    RLINES.append(dict(carico=rid, articolo=item, lotto=newlot, qta=qq, qta_ddt_fornitore=qq))
DDTS, DLINES, SHORT = simulate(BLOCKS)
assert not SHORT, f"stock shortages after blocking: {SHORT[:5]}"
DDT_BY = {d["id"]: d for d in DDTS}
DL_BY = defaultdict(list)
for l in DLINES:
    DL_BY[l["ddt"]].append(l)
DDT_BY_ORDER = defaultdict(list)
for d in DDTS:
    DDT_BY_ORDER[d["ordine"]].append(d)
c09_cvc = [l for l in DLINES if DDT_BY[l["ddt"]]["cliente"] == "C09" and l["lotto"] == fsca_lot1]
for l in FSCA_LOTS:
    LOTS[l]["fsca"] = "FSCA-VT-2026-07"
    LOTS[l]["bloccato"] = True
LOTS[RECALL_LOT]["richiamo"] = "RICH-KW-2026-03"

# returns of the recalled lot: customers that still hold stock send it back (part of what they received)
RETURNS = []
recall_deliv = defaultdict(int)
for l in DLINES:
    if l["lotto"] == RECALL_LOT:
        recall_deliv[DDT_BY[l["ddt"]]["cliente"]] += l["qta"]
_res_n = {"n": 41}
for cu in sorted(recall_deliv):
    rr = R("reso", cu)
    q = int(recall_deliv[cu] * rr.uniform(0.25, 0.6)) // 10 * 10
    if q <= 0:
        continue
    _res_n["n"] += 1
    rd_ = add_bd(RECALL_DATE, rr.randint(4, 10))
    price = next(l["prezzo"] for l in DLINES if l["lotto"] == RECALL_LOT and DDT_BY[l["ddt"]]["cliente"] == cu)
    RETURNS.append(dict(id=f"RES26/{_res_n['n']:04d}", cliente=cu, data=rd_.isoformat(), articolo="MV-MED-SC10", lotto=RECALL_LOT,
                        qta=q, prezzo=price, motivo="Richiamo volontario del fabbricante RICH-KW-2026-03"))
LOTS[RECALL_LOT]["bloccato"] = True

# ------------------------------------------------------------------ issued invoices (FatturaPA)
INVOICES, ILINES, SDI = [], [], []
_num = {"PA": 237, "FV": 654, "NC": 13}
_prog = {"n": 46655}      # ProgressivoInvio, base 36 on 5 chars
_idsdi = {"n": 18833412904}


def b36(n, w=5):
    s = ""
    while n:
        n, r = divmod(n, 36)
        s = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"[r] + s
    return s.rjust(w, "0")


def next_file():
    _prog["n"] += R("prog", _prog["n"]).randint(1, 3)
    return f"IT{COMPANY['piva']}_{b36(_prog['n'])}.xml"


def sdi_id():
    _idsdi["n"] += R("sdi", _idsdi["n"]).randint(40000, 900000)
    return str(_idsdi["n"])


def add_invoice(sez, tipo, day, cust, lines, ddts, order=None, sent=None, causale="", ref_inv=None, codice_dest=None):
    _num[sez] += 1
    num = f"{_num[sez]}/{sez}"
    c = CU[cust]
    inv = dict(id=f"FT-{sez}-{_num[sez]}", numero=num, sezionale=sez, tipo_documento=tipo, data=day.isoformat(),
               cliente=cust, formato="FPA12" if c["tipo"] == "pubblico" else "FPR12",
               codice_destinatario=codice_dest or c["cod_dest"], ordine=order["id"] if order else "",
               rif_ordine_cliente=order["rif_cliente"] if order else "", data_ordine=order["data"] if order else "",
               cig=order["cig"] if order else "", contratto=order["contratto"] if order else "",
               ddt="|".join(d["id"] for d in ddts), split_payment=c["split"], causale=causale,
               fattura_collegata=ref_inv or "", nome_file=next_file(), data_invio=(sent or day).isoformat())
    imp = defaultdict(lambda: ZERO)
    n = 0
    for l in lines:
        n += 1
        tot = m2(Decimal(l["qta"]) * Decimal(l["prezzo"]))
        ILINES.append(dict(fattura=inv["id"], riga=n, articolo=l["articolo"], descrizione=IT[l["articolo"]]["desc"],
                           lotto=l["lotto"], scadenza_lotto=l.get("scadenza", ""), ddt=l.get("ddt", ""), qta=l["qta"],
                           um=IT[l["articolo"]]["um"], prezzo=l["prezzo"], totale=tot, aliquota=IT[l["articolo"]]["vat"]))
        imp[IT[l["articolo"]]["vat"]] += tot
    inv["imponibile"] = m2(sum(imp.values()))
    inv["iva"] = m2(sum(m2(v * Decimal(k) / 100) for k, v in imp.items()))
    inv["totale"] = m2(inv["imponibile"] + inv["iva"])
    inv["imponibile_22"] = m2(imp.get(22, ZERO))
    inv["imponibile_04"] = m2(imp.get(4, ZERO))
    pay = PAY_TXT[c["pay"]]
    inv["pagamento"] = pay[0]
    inv["modalita"] = pay[1]
    inv["scadenza"] = (day + TD(days=60)).isoformat() if c["tipo"] == "pubblico" else fine_mese_plus(day, pay[2]).isoformat()
    inv["da_incassare"] = inv["imponibile"] if c["split"] else inv["totale"]
    if tipo == "TD04":
        inv["scadenza"] = ""
    inv["stato_sdi"] = ""
    inv["esito"] = ""
    INVOICES.append(inv)
    return inv


def sdi_rec(inv, tipo, when, **kw):
    r = dict(fattura=inv["id"], nome_file=inv["nome_file"], tipo=tipo, data_ora=when, identificativo_sdi=inv.get("id_sdi", ""))
    r.update(kw)
    SDI.append(r)
    return r


def at(day, h, mi):
    return f"{day.isoformat()}T{h:02d}:{mi:02d}:{R('t', day, h, mi).randint(0, 59):02d}"


def transmit(inv, kind="ok"):
    """Write the SdI notifications for an invoice. kind: ok | scarto | mc."""
    sent = D.fromisoformat(inv["data_invio"])
    rr = R("tx", inv["id"])
    inv["id_sdi"] = sdi_id()
    h0 = rr.randint(9, 17)
    if kind == "scarto":
        inv["stato_sdi"] = "scartata"
        sdi_rec(inv, "NS", at(sent, h0 + 1, rr.randint(0, 59)), errore="00311",
                descrizione="1.1.4 <CodiceDestinatario> non valido : codice ufficio non presente in IPA")
        return
    c = CU[inv["cliente"]]
    if kind == "mc":
        inv["stato_sdi"] = "mancata_consegna"
        sdi_rec(inv, "MC", at(add_bd(sent, 0), h0 + 2, rr.randint(0, 59)),
                descrizione="Impossibile recapitare la fattura: messa a disposizione del destinatario nell'area riservata")
        return
    rc_day = sent if rr.random() < 0.8 else add_bd(sent, 1)
    sdi_rec(inv, "RC", at(rc_day, min(h0 + 1, 20), rr.randint(0, 59)))
    inv["stato_sdi"] = "consegnata"
    if c["tipo"] == "pubblico" and inv["tipo_documento"] != "TD04":
        if inv.get("_reject"):
            sdi_rec(inv, "NE", at(add_bd(rc_day, 6), 11, 20), esito="EC02", descrizione=inv["_reject"])
            inv["esito"] = "rifiutata"
            inv["stato_sdi"] = "rifiutata"
        elif rr.random() < 0.35 and inv["cliente"] in ("P01", "P04", "P07", "P08"):
            ne = add_bd(rc_day, rr.randint(2, 9))
            sdi_rec(inv, "NE", at(ne, rr.randint(9, 16), rr.randint(0, 59)), esito="EC01", descrizione="")
            inv["esito"] = "accettata"
        else:
            dt_ = rc_day + TD(days=15)
            if dt_ <= EXPORT:
                sdi_rec(inv, "DT", at(dt_, 0, rr.randint(5, 50)))
                inv["esito"] = "decorrenza_termini"
            else:
                inv["esito"] = "in_attesa_esito"


# public: one invoice per order, once the order is fully shipped (date of the last DDT, sent same or next business day)
for o in sorted(ORDERS, key=lambda o: o["data"]):
    if o["canale"] != "NSO":
        continue
    ds = sorted(DDT_BY_ORDER[o["id"]], key=lambda d: d["data"])
    if not ds:
        continue
    day = D.fromisoformat(ds[-1]["data"])
    if day > PERIOD_END:
        continue
    lines = []
    for d in ds:
        for l in DL_BY[d["id"]]:
            lines.append(dict(l, ddt=d["id"]))
    rr = R("inv", o["id"])
    sent = day if rr.random() < 0.6 else add_bd(day, 1)
    if sent > EXPORT:
        sent = day
    add_invoice("PA", "TD01", day, o["cliente"], lines, ds, order=o, sent=sent)

# private: deferred monthly invoice (TD24) dated the last day of the month, sent in the first days of the next month
for (y, m) in MONTHS:
    for c in CUSTOMERS:
        if c["tipo"] != "privato":
            continue
        ds = sorted([d for d in DDTS if d["cliente"] == c["code"] and D.fromisoformat(d["data"]).year == y
                     and D.fromisoformat(d["data"]).month == m], key=lambda d: (d["data"], d["numero"]))
        if not ds:
            continue
        lines = []
        for d in ds:
            for l in DL_BY[d["id"]]:
                lines.append(dict(l, ddt=d["id"]))
        day = month_end(y, m)
        ny, nm = (y, m + 1) if m < 12 else (y + 1, 1)
        sent = add_bd(D(ny, nm, 1), R("sent", c["code"], y, m).randint(1, 4))
        add_invoice("FV", "TD24", day, c["code"], lines, ds, sent=sent, causale=f"Fattura differita - beni consegnati nel mese di "
                    f"{['gennaio','febbraio','marzo','aprile','maggio','giugno','luglio','agosto','settembre','ottobre','novembre','dicembre'][m - 1]} {y}")

# chronological order of numbers within each register (TeamSystem numbers by date)
for sez in ("PA", "FV"):
    regs = sorted([i for i in INVOICES if i["sezionale"] == sez], key=lambda i: (i["data"], i["data_invio"], i["cliente"], i["ordine"]))
    base = {"PA": 237, "FV": 654}[sez]
    old2new = {}
    for k, inv in enumerate(regs, 1):
        newid = f"FT-{sez}-{base + k}"
        old2new[inv["id"]] = newid
        inv["numero"] = f"{base + k}/{sez}"
    for inv in regs:
        inv["_newid"] = old2new[inv["id"]]
    for l in ILINES:
        if l["fattura"] in old2new:
            l["_newid"] = old2new[l["fattura"]]
    for inv in regs:
        inv["id"] = inv.pop("_newid")
    for l in ILINES:
        if "_newid" in l:
            l["fattura"] = l.pop("_newid")
_num["PA"] = 237 + len([i for i in INVOICES if i["sezionale"] == "PA"])
_num["FV"] = 654 + len([i for i in INVOICES if i["sezionale"] == "FV"])
# file names follow the sending order
for inv in sorted(INVOICES, key=lambda i: (i["data_invio"], i["sezionale"], int(i["numero"].split("/")[0]))):
    inv["nome_file"] = next_file()

# --- trap: the July P02 invoice rejected by the SdI (office-code typo) and re-issued under the next free number
TYPO_IPA = None
p02_jul = sorted([i for i in INVOICES if i["cliente"] == "P02" and i["data"].startswith("2026-07")], key=lambda i: i["data"])[0]
good_ipa = CU["P02"]["ipa"]
TYPO_IPA = good_ipa[:4] + ("0" if good_ipa[4] != "0" else "O") + good_ipa[5]
p02_jul["codice_destinatario"] = TYPO_IPA
p02_jul["stato_sdi"] = "scartata"
_scarto_inv = p02_jul
# the re-issue: same lines, new number (end of the PA register at that time), sent 3 business days later
_num["PA"] += 1
re_day = add_bd(D.fromisoformat(p02_jul["data_invio"]), 3)
reissue = dict(p02_jul)
reissue.update(id=f"FT-PA-{_num['PA']}", numero=f"{_num['PA']}/PA", data=re_day.isoformat(), data_invio=re_day.isoformat(),
               codice_destinatario=good_ipa, fattura_collegata=p02_jul["id"], nome_file=next_file(), stato_sdi="",
               causale="Riemissione della fattura " + p02_jul["numero"] + " scartata dal SdI")
INVOICES.append(reissue)
_scarto_id, _reissue_id = p02_jul["id"], reissue["id"]
for l in [x for x in ILINES if x["fattura"] == p02_jul["id"]]:
    ILINES.append(dict(l, fattura=reissue["id"]))

# --- trap: P07 rejects (EC02) one invoice without the NSO order reference; credit note + new invoice
p07 = sorted([i for i in INVOICES if i["cliente"] == "P07" and i["data"].startswith("2026-09")], key=lambda i: i["data"])[0]
p07["_reject"] = "Fattura rifiutata: manca il riferimento all'ordine NSO (DatiOrdineAcquisto). Si prega di emettere nota di credito e nuova fattura."
p07["rif_ordine_cliente_omesso"] = True

# send everything (the scartata first, its re-issue after)
for inv in sorted(INVOICES, key=lambda i: (i["data_invio"], i["nome_file"])):
    if inv is _scarto_inv:
        transmit(inv, "scarto")
    elif CU[inv["cliente"]].get("no_sdi"):
        transmit(inv, "mc")
    else:
        transmit(inv)

# credit note + re-issue for the P07 rejection
nc_day = add_bd(D.fromisoformat([s for s in SDI if s["fattura"] == p07["id"] and s["tipo"] == "NE"][0]["data_ora"][:10]), 2)
p07_lines = [dict(l, ddt=l["ddt"]) for l in ILINES if l["fattura"] == p07["id"]]
nc = add_invoice("NC", "TD04", nc_day, "P07", p07_lines, [DDT_BY[x] for x in p07["ddt"].split("|")],
                 order=ORD[p07["ordine"]], sent=nc_day, causale=f"Nota di credito a storno totale della fattura n. {p07['numero']} del "
                 f"{D.fromisoformat(p07['data']).strftime('%d/%m/%Y')} rifiutata", ref_inv=p07["id"])
nc["nome_file"] = next_file()
transmit(nc)
_num["PA"] += 1
p07b = add_invoice("PA", "TD01", nc_day, "P07", p07_lines, [DDT_BY[x] for x in p07["ddt"].split("|")], order=ORD[p07["ordine"]],
                   sent=nc_day, causale=f"Sostituisce la fattura n. {p07['numero']} (rifiutata)", ref_inv=p07["id"])
_num["PA"] -= 1
p07b["nome_file"] = next_file()
transmit(p07b)
_p07_id, _p07b_id = p07["id"], p07b["id"]

# --- trap: lot on the invoice differs from the lot on the DDT
#   (a) C09: the DDT ships the FSCA lot; the invoice (typed from the order confirmation) shows another lot
#   (b) P07: an anaesthesia circuit line, harmless but inconsistent
LOT_MISMATCH = []
c09_line = c09_cvc[0]
other = sorted([l for l, x in LOTS.items() if x["articolo"] == "MV-CVC-0715" and l not in FSCA_LOTS
                and x["data_carico"] <= DDT_BY[c09_line["ddt"]]["data"]], key=lambda l: LOTS[l]["data_carico"])[-1]
for il in ILINES:
    if il["ddt"] == c09_line["ddt"] and il["articolo"] == "MV-CVC-0715" and il["lotto"] == c09_line["lotto"]:
        il["lotto_ddt"] = il["lotto"]
        il["lotto"] = other
        il["scadenza_lotto"] = LOTS[other]["scadenza"]
        LOT_MISMATCH.append(dict(fattura=il["fattura"], ddt=il["ddt"], articolo=il["articolo"], lotto_fattura=other,
                                 lotto_ddt=c09_line["lotto"], cliente="C09", qta=il["qta"],
                                 nota="The DDT and the stock movements show the FSCA lot; the invoice shows another lot."))
        break
_inv_tmp = {i["id"]: i for i in INVOICES}
p07_circ = [il for il in ILINES if _inv_tmp[il["fattura"]]["cliente"] == "P07" and _inv_tmp[il["fattura"]]["tipo_documento"] == "TD01"
            and _inv_tmp[il["fattura"]]["data"] >= "2026-10-01" and il["articolo"].startswith(("MV-CIR", "MV-FIL"))
            and len([l for l, x in LOTS.items() if x["articolo"] == il["articolo"] and x["data_carico"] <= _inv_tmp[il["fattura"]]["data"]]) > 1]
if p07_circ:
    il = p07_circ[0]
    alt = sorted([l for l, x in LOTS.items() if x["articolo"] == "MV-CIR-AD180" and l != il["lotto"]
                  and x["data_carico"] <= next(i for i in INVOICES if i["id"] == il["fattura"])["data"]],
                 key=lambda l: LOTS[l]["data_carico"])[-1]
    il["lotto_ddt"] = il["lotto"]
    il["lotto"] = alt
    il["scadenza_lotto"] = LOTS[alt]["scadenza"]
    LOT_MISMATCH.append(dict(fattura=il["fattura"], ddt=il["ddt"], articolo=il["articolo"], lotto_fattura=alt, lotto_ddt=il["lotto_ddt"],
                             cliente="P07", qta=il["qta"], nota="Picking changed the lot after the invoice draft; DDT is right."))

# --- credit notes for the recall returns (end of November)
for r_ in RETURNS:
    rd_ = D.fromisoformat(r_["data"])
    nd = add_bd(rd_, 3)
    if nd > PERIOD_END:
        nd = PERIOD_END if is_bd(PERIOD_END, HK) else add_bd(PERIOD_END - TD(days=3), 0)
    c = CU[r_["cliente"]]
    orig = next(i for i in INVOICES if any(l["lotto"] == RECALL_LOT for l in ILINES if l["fattura"] == i["id"])
                and i["cliente"] == r_["cliente"] and i["tipo_documento"] != "TD04")
    nc_ = add_invoice("NC", "TD04", nd, r_["cliente"], [dict(articolo=r_["articolo"], lotto=r_["lotto"],
                                                             scadenza=LOTS[RECALL_LOT]["scadenza"], qta=r_["qta"],
                                                             prezzo=r_["prezzo"], ddt="")], [],
                      sent=nd, causale=f"Reso merce per richiamo volontario del fabbricante (lotto {RECALL_LOT}) - rif. fattura "
                      f"{orig['numero']}", ref_inv=orig["id"])
    nc_["nome_file"] = next_file()
    nc_["reso"] = r_["id"]
    r_["nota_credito"] = nc_["id"]
    transmit(nc_, "mc" if c.get("no_sdi") else "ok")

INV_BY = {i["id"]: i for i in INVOICES}
IL_BY = defaultdict(list)
for l in ILINES:
    IL_BY[l["fattura"]].append(l)

# ------------------------------------------------------------------ invoices before the period still open at 31 May 2026
OPENING = []
for c in CUSTOMERS:
    ro = R("opening", c["code"])
    if c["tipo"] == "pubblico":
        lag = c["lag"][1]
        start = D(2026, 5, 31) - TD(days=lag + 10)
        d = start
        k = 0
        while d <= D(2026, 5, 29):
            d = add_bd(d, ro.randint(8, 16))
            if d > D(2026, 5, 29):
                break
            k += 1
            amt = m2(Decimal(str(c["scale"])) * Decimal(ro.randint(14000, 26000)))
            OPENING.append(dict(id=f"FT-PA-{110 + len(OPENING)}", numero="", data=d.isoformat(), cliente=c["code"], imponibile=amt,
                                iva=m2(amt * Decimal("0.22")), totale=m2(amt * Decimal("1.22")), da_incassare=amt,
                                scadenza=(d + TD(days=60)).isoformat(), pagamento=PAY_TXT["pa60"][0]))
    else:
        for (yy, mm) in ((2026, 4), (2026, 5)):
            if PAY_TXT[c["pay"]][2] == 60 and mm == 3:
                continue
            amt = m2(Decimal(str(c["scale"])) * Decimal(ro.randint(14000, 24000)) * Decimal("0.55"))
            dd_ = month_end(yy, mm)
            OPENING.append(dict(id="", numero="", data=dd_.isoformat(), cliente=c["code"], imponibile=amt, iva=m2(amt * Decimal("0.22")),
                                totale=m2(amt * Decimal("1.22")), da_incassare=m2(amt * Decimal("1.22")),
                                scadenza=fine_mese_plus(dd_, PAY_TXT[c["pay"]][2]).isoformat(), pagamento=PAY_TXT[c["pay"]][0]))
OPENING.sort(key=lambda x: (x["data"], x["cliente"]))
npa, nfv = 237 - len([o for o in OPENING if o["cliente"].startswith("P")]), 654 - len([o for o in OPENING if o["cliente"].startswith("C")])
for o in OPENING:
    if o["cliente"].startswith("P"):
        npa += 1
        o["numero"] = f"{npa}/PA"
        o["id"] = f"FT-PA-{npa}"
    else:
        nfv += 1
        o["numero"] = f"{nfv}/FV"
        o["id"] = f"FT-FV-{nfv}"

# ------------------------------------------------------------------ collections (incassi)
INCASSI, APPL = [], []
_inc = {"n": 0}


def add_incasso(day, cust, channel, invs, ref, esito="pagato", note=""):
    _inc["n"] += 1
    iid = f"INC-{_inc['n']:04d}"
    tot = m2(sum(a for _, a in invs))
    INCASSI.append(dict(id=iid, data=day.isoformat(), cliente=cust, canale=channel, importo=tot, riferimento=ref, esito=esito,
                        banca="B2" if channel == "riba" else "B1", nota=note))
    for inv_id, a in invs:
        APPL.append(dict(incasso=iid, fattura=inv_id, importo=a))
    return iid


open_items = []  # (id, cliente, data, scadenza, da_incassare, origin)
for o in OPENING:
    open_items.append((o["id"], o["cliente"], D.fromisoformat(o["data"]), D.fromisoformat(o["scadenza"]), o["da_incassare"], "apertura"))
for inv in INVOICES:
    if inv["stato_sdi"] in ("scartata",) or inv["esito"] == "rifiutata":
        continue
    if inv["tipo_documento"] == "TD04":
        continue
    open_items.append((inv["id"], inv["cliente"], D.fromisoformat(inv["data"]), D.fromisoformat(inv["scadenza"]),
                       inv["da_incassare"], "periodo"))

# credit notes for returns reduce what the customer pays (netted in the next payment)
NC_OFFSET = {}
for inv in INVOICES:
    if inv["tipo_documento"] == "TD04" and inv.get("reso"):
        NC_OFFSET[inv["fattura_collegata"]] = NC_OFFSET.get(inv["fattura_collegata"], ZERO) + inv["da_incassare"]

RIBA_INSOLUTA = None
by_cust = defaultdict(list)
for it_ in open_items:
    by_cust[it_[1]].append(it_)
for cust in sorted(by_cust):
    c = CU[cust]
    items_ = sorted(by_cust[cust], key=lambda x: (x[2], x[0]))
    if c["tipo"] == "pubblico":
        # payment orders (mandati) grouping the invoices that reached the lag
        rr = R("pay", cust)
        batches = defaultdict(list)
        for (iid, _, d, sc, amt, orig) in items_:
            lag = rr.randint(*c["lag"])
            pd = d + TD(days=lag)
            # ASL pay on fixed runs: the 2nd and 4th Thursday of the month
            ths = [x for x in [D(pd.year, pd.month, k) for k in range(1, 29)] if x.weekday() == 3]
            run = next((t for t in ths[1::2] if t >= pd), None)
            if run is None:
                ny, nm = (pd.year, pd.month + 1) if pd.month < 12 else (pd.year + 1, 1)
                run = [x for x in [D(ny, nm, k) for k in range(1, 29)] if x.weekday() == 3][1]
            run = bd(run)
            if run < PERIOD_START:  # open at 31/05: paid at the first June payment run
                run = bd([x for x in [D(2026, 6, k) for k in range(1, 29)] if x.weekday() == 3][1])
            if run <= PERIOD_END:
                batches[run].append((iid, amt))
        for run in sorted(batches):
            mand = f"{rr.randint(1000, 9999)}/{run.year}"
            add_incasso(run, cust, "bonifico_pa", batches[run], f"Mandato n. {mand}")
    else:
        rr = R("pay", cust)
        for (iid, _, d, sc, amt, orig) in items_:
            off = NC_OFFSET.get(iid, ZERO)
            if c["pay"] == "riba60":
                pd = bd(sc)
                if cust == "C07" and d == D(2026, 7, 31):
                    if pd <= PERIOD_END:
                        RIBA_INSOLUTA = add_incasso(pd, cust, "riba", [(iid, amt)], f"Ri.Ba. scad. {sc.strftime('%d/%m/%Y')}",
                                                    esito="insoluto", note="Effetto richiamato insoluto il " +
                                                    add_bd(pd, 4).strftime("%d/%m/%Y") + " - spese EUR 7,50")
                    continue
                if cust == "C07" and d >= D(2026, 8, 1):
                    continue  # supplies continue but the clinic stopped paying after the unpaid Ri.Ba.
                if pd <= PERIOD_END:
                    add_incasso(pd, cust, "riba", [(iid, amt)], f"Ri.Ba. scad. {sc.strftime('%d/%m/%Y')}")
            else:
                pd = bd(sc + TD(days=rr.randint(-3, 12)))
                if pd <= PERIOD_END:
                    add_incasso(pd, cust, "bonifico", [(iid, m2(amt - off))] + ([] if not off else []),
                                f"Bonifico {c['nick']} saldo fatt. {iid.split('-')[-1]}/{iid.split('-')[1]}")
PAID = defaultdict(lambda: ZERO)
INC_BY = {x["id"]: x for x in INCASSI}
for a in APPL:
    if INC_BY[a["incasso"]]["esito"] == "pagato":
        PAID[a["fattura"]] += a["importo"]

# ------------------------------------------------------------------ supplier invoices (passive) and payments
PINV, PILINES = [], []
_pinv = defaultdict(lambda: 0)
SUP_INV_START = {"M01": 4417, "M02": 862, "M03": 2290, "M04": 260417, "M05": 9031650, "M06": 64210, "M07": 18840, "M08": 2026150,
                 "S01": 512, "S02": 31, "S03": 1407, "S04": 288, "S05": 1730, "S06": 902, "S07": 77812040, "S08": 1203, "S09": 640}
PURCHASE_MISMATCH = []


def add_pinv(sup, day, received, lines, ddts, kind, note="", tipo="TD01"):
    _pinv[sup] += 1
    s = SUP[sup]
    SUP_INV_START[sup] += 1 if sup[0] == "S" else R("pinvstep", sup, _pinv[sup]).randint(3, 17)
    n = SUP_INV_START[sup]  # each supplier numbers its invoices in order
    num = {"M01": f"{n}/E", "M02": f"FT{n}", "M03": f"{n}", "M04": f"RE-{n}", "M05": f"{n}", "M06": f"R{n}",
           "M07": f"INV-{n}", "M08": f"{n}", "S01": f"{n}/2026", "S02": f"{n}/26", "S03": f"FPR {n}/26", "S04": f"{n}/A",
           "S05": f"FV/{n}", "S06": f"{n}/26", "S07": f"{n}", "S08": f"{n}", "S09": f"{n}/S"}[sup]
    pid = f"FP-{sup}-{_pinv[sup]:03d}"
    imp = defaultdict(lambda: ZERO)
    for k, l in enumerate(lines, 1):
        tot = m2(Decimal(l["qta"]) * Decimal(l["prezzo"]))
        PILINES.append(dict(fattura=pid, riga=k, articolo=l.get("articolo", ""), descrizione=l["descrizione"], lotto=l.get("lotto", ""),
                            qta=l["qta"], prezzo=l["prezzo"], totale=tot, aliquota=l["aliquota"], ddt_fornitore=l.get("ddt", "")))
        imp[l["aliquota"]] += tot
    imponibile = m2(sum(imp.values()))
    iva = m2(sum(m2(v * Decimal(k) / 100) for k, v in imp.items())) if s["country"] == "IT" else ZERO
    terms = s["terms_days"]
    due = day if terms == 0 else fine_mese_plus(day, terms)
    PINV.append(dict(id=pid, fornitore=sup, numero=num, data=day.isoformat(), data_ricezione=received.isoformat(), tipo=tipo,
                     canale=kind, imponibile=imponibile, iva=iva, totale=m2(imponibile + iva), scadenza=due.isoformat(),
                     ddt_fornitore="|".join(ddts), nota=note, id_sdi=sdi_id() if kind.startswith("sdi") else "",
                     nome_file=(f"{s['vat']}_{b36(R('pf', pid).randint(100, 60000))}.xml" + (".p7m" if kind == "sdi_p7m" else ""))
                     if kind.startswith("sdi") else "", cortesia_pdf=False, td18=""))
    return PINV[-1]


PURCH_PRICE = {it["code"]: it["cost"] for it in ITEMS}
# purchase price agreed for 2026 (Listino acquisti 2026); Arnoldi invoices one item above it once (trap)
for rec in sorted([r for r in RECEIPTS if not r["apertura"]], key=lambda r: (r["data"], r["id"])):
    s = SUP[rec["fornitore"]]
    lines = []
    for rl in [x for x in RLINES if x["carico"] == rec["id"]]:
        lines.append(dict(articolo=rl["articolo"], descrizione=f"{IT[rl['articolo']]['ref']} {IT[rl['articolo']]['desc']}",
                          lotto=rl["lotto"], qta=rl["qta"], prezzo=PURCH_PRICE[rl["articolo"]], aliquota=IT[rl["articolo"]]["vat"]
                          if s["country"] == "IT" else 0, ddt=rec["ddt_fornitore"]))
    rec["_lines"] = lines
# Italian manufacturers: one invoice per delivery, dated the shipping day
for rec in sorted([r for r in RECEIPTS if not r["apertura"] and SUP[r["fornitore"]]["country"] == "IT"], key=lambda r: (r["data"], r["id"])):
    ship = D.fromisoformat(rec["data_ddt_fornitore"])
    lines = [dict(l) for l in rec["_lines"]]
    note = ""
    if rec["fornitore"] == "M01" and rec["data"].startswith("2026-09") and not any(p["fornitore"] == "M01" and p["nota"] for p in PINV):
        # trap: invoiced 600 cannulas, the DDT and the goods receipt say 500 (one carton short)
        for l in lines:
            if l["articolo"] == "MV-AGC-2025":
                rl_q = next(rl["qta"] for rl in RLINES if rl["carico"] == rec["id"] and rl["articolo"] == "MV-AGC-2025")
                l["qta"] = rl_q + 500
                note = "qty_mismatch"
                PURCHASE_MISMATCH.append(dict(fornitore="M01", articolo="MV-AGC-2025", carico=rec["id"], ddt_fornitore=rec["ddt_fornitore"],
                                              qta_fatturata=l["qta"], qta_ricevuta=rl_q, prezzo_fatturato=l["prezzo"],
                                              prezzo_concordato=PURCH_PRICE["MV-AGC-2025"],
                                              differenza=m2(Decimal(l["qta"] - rl_q) * l["prezzo"]), tipo="quantità fatturata > quantità consegnata"))
                break
    if rec["fornitore"] == "M03" and rec["data"].startswith("2026-10") and not any(p["fornitore"] == "M03" and p["nota"] for p in PINV):
        for l in lines:
            if l["articolo"] == "MV-SIR-1000":
                l["prezzo"] = p4(PURCH_PRICE["MV-SIR-1000"] * Decimal("1.09"))
                note = "price_mismatch"
                PURCHASE_MISMATCH.append(dict(fornitore="M03", articolo="MV-SIR-1000", carico=rec["id"], ddt_fornitore=rec["ddt_fornitore"],
                                              qta_fatturata=l["qta"], qta_ricevuta=l["qta"], prezzo_fatturato=l["prezzo"],
                                              prezzo_concordato=PURCH_PRICE["MV-SIR-1000"],
                                              differenza=m2(Decimal(l["qta"]) * (l["prezzo"] - PURCH_PRICE["MV-SIR-1000"])),
                                              tipo="prezzo fatturato > prezzo del listino acquisti 2026"))
                break
    ddts = [rec["ddt_fornitore"]]
    if rec["fornitore"] == "M02" and rec["data"].startswith("2026-11") and not any(p["fornitore"] == "M02" and p["nota"] for p in PINV):
        # trap: Orthelia invoices two lines that were not in the delivery (back-order), quoting a DDT that never arrived
        extra = [("MV-PLC-3508", 10), ("MV-VSP-6545", 20)]
        ghost = f"DDT {int(rec['ddt_fornitore'].split()[-1]) - 4}"
        for item, q in extra:
            lines.append(dict(articolo=item, descrizione=f"{IT[item]['ref']} {IT[item]['desc']}", lotto="", qta=q,
                              prezzo=PURCH_PRICE[item], aliquota=4, ddt=ghost))
            PURCHASE_MISMATCH.append(dict(fornitore="M02", articolo=item, carico=rec["id"], ddt_fornitore=ghost, qta_fatturata=q,
                                          qta_ricevuta=0, prezzo_fatturato=PURCH_PRICE[item], prezzo_concordato=PURCH_PRICE[item],
                                          differenza=m2(Decimal(q) * PURCH_PRICE[item]),
                                          tipo="riga fatturata con un DDT mai ricevuto (merce non consegnata)"))
        ddts.append(ghost)
        note = "not_received"
    pi = add_pinv(rec["fornitore"], ship, add_bd(ship, R("rx", rec["id"]).randint(0, 1)), lines, ddts, SUP[rec["fornitore"]]["invoice"], note)
    rec["fattura"] = pi["id"]
    pi["carichi"] = rec["id"]

# foreign manufacturers: one invoice a month (PDF by email) + the TD18 integration Medivalle sends to the SdI
for (y, m) in MONTHS:
    for s in [x for x in SUPPLIERS if x["kind"] == "fabbricante" and x["country"] != "IT"]:
        recs = [r for r in RECEIPTS if not r["apertura"] and r["fornitore"] == s["code"] and r["data_ddt_fornitore"][:7] == f"{y}-{m:02d}"]
        if not recs:
            continue
        lines = []
        for r in recs:
            lines += [dict(l) for l in r["_lines"]]
        note = ""
        if s["code"] == "M04" and m == 9:
            # trap: Steriltex invoices in September 30 arthroscopy kits that were back-ordered (shipped and invoiced again in October)
            lines.append(dict(articolo="MV-TEL-KIT2", descrizione=f"{IT['MV-TEL-KIT2']['ref']} {IT['MV-TEL-KIT2']['desc']}",
                              lotto="", qta=30, prezzo=PURCH_PRICE["MV-TEL-KIT2"], aliquota=0, ddt=recs[0]["ddt_fornitore"]))
            note = "not_received"
            PURCHASE_MISMATCH.append(dict(fornitore="M04", articolo="MV-TEL-KIT2", carico=recs[0]["id"], ddt_fornitore=recs[0]["ddt_fornitore"],
                                          qta_fatturata=30, qta_ricevuta=0, prezzo_fatturato=PURCH_PRICE["MV-TEL-KIT2"],
                                          prezzo_concordato=PURCH_PRICE["MV-TEL-KIT2"],
                                          differenza=m2(30 * PURCH_PRICE["MV-TEL-KIT2"]),
                                          tipo="riga fatturata ma non presente nel DDT (back-order, consegnata e fatturata di nuovo a ottobre)"))
        day = month_end(y, m)
        while day.weekday() >= 5:
            day -= TD(days=1)
        rx = add_bd(day, R("rxf", s["code"], m).randint(1, 4))
        pi = add_pinv(s["code"], day, rx, lines, [r["ddt_fornitore"] for r in recs], "pdf_ue", note)
        pi["carichi"] = "|".join(r["id"] for r in recs)
        for r in recs:
            r["fattura"] = pi["id"]
# TD18 integrations (reverse charge on intra-EU purchases) - issued by Medivalle within the 15th of the following month
_af = {"n": 0}
for pi in [p for p in PINV if p["canale"] == "pdf_ue"]:
    _af["n"] += 1
    rx = D.fromisoformat(pi["data_ricezione"])
    d18 = add_bd(rx, R("td18", pi["id"]).randint(1, 5))
    lim = D(rx.year, rx.month, 15) if rx.day <= 15 else (D(rx.year, rx.month + 1, 15) if rx.month < 12 else D(rx.year + 1, 1, 15))
    d18 = min(d18, lim)
    pi["td18"] = f"{_af['n'] + 52}/AF"
    pi["td18_data"] = d18.isoformat()
    pi["td18_iva"] = m2(pi["imponibile"] * Decimal("0.22") if not any(
        l["aliquota"] == 4 for l in PILINES if l["fattura"] == pi["id"]) else 0)
    pi["td18_file"] = next_file()
    pi["td18_id_sdi"] = sdi_id()
# service suppliers: monthly
for (y, m) in MONTHS:
    for s in [x for x in SUPPLIERS if x["kind"] == "servizi"]:
        if s["code"] == "S03" and m % 2 == 1:
            continue
        rr = R("svc", s["code"], y, m)
        lo, hi = SERVICE_FEES[s["code"]]
        amt = m2(Decimal(rr.randint(lo * 100, hi * 100)) / 100)
        if s["code"] == "S01":
            n_cons = len([d for d in DDTS if d["data"][:7] == f"{y}-{m:02d}"])
            amt = m2(Decimal(n_cons) * Decimal("118.50") + Decimal("1450.00"))
        day = D(y, m, 1) if s["code"] == "S02" else month_end(y, m)
        while day.weekday() >= 5:
            day -= TD(days=1)
        mon = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre",
               "novembre", "dicembre"][m - 1]
        desc = f"{s['service']} - {mon} {y}" if s["code"] != "S03" else f"{s['service']} - bimestre {['', 'gen-feb', '', 'mar-apr', '', 'mag-giu', '', 'lug-ago', '', 'set-ott', '', 'nov-dic'][m]} {y}"
        lines = [dict(descrizione=desc, qta=1, prezzo=amt, aliquota=22)]
        pi = add_pinv(s["code"], day, add_bd(day, rr.randint(0, 3)), lines, [], s["invoice"])
        pi["carichi"] = ""
# courtesy PDFs: Valtrebbia and the courier always attach one; others sometimes
for pi in PINV:
    if pi["canale"].startswith("sdi"):
        pi["cortesia_pdf"] = pi["fornitore"] in ("M01", "S01", "S02") or R("cort", pi["id"]).random() < 0.2

PAYMENTS = []
for pi in sorted(PINV, key=lambda p: (p["scadenza"], p["id"])):
    due = D.fromisoformat(pi["scadenza"])
    if pi["nota"] in ("qty_mismatch", "price_mismatch", "not_received"):
        continue  # held by accounts payable
    pdue = bd(due)
    if pdue <= PERIOD_END:
        tot = pi["totale"]
        PAYMENTS.append(dict(id=f"PAG-{len(PAYMENTS) + 1:04d}", data=pdue.isoformat(), fornitore=pi["fornitore"], fattura=pi["id"],
                             importo=tot, banca="B1", modalita="bonifico SEPA"))

# ------------------------------------------------------------------ stock movements (TeamSystem 'Movimenti di magazzino')
MOVES = []
for r in RECEIPTS:
    if r["apertura"]:
        continue
    for rl in [x for x in RLINES if x["carico"] == r["id"]]:
        MOVES.append(dict(data=r["data"], causale="CAR", descrizione_causale="Carico da fornitore", documento=r["ddt_fornitore"],
                          rif_interno=r["id"], soggetto=r["fornitore"], articolo=rl["articolo"], lotto=rl["lotto"],
                          scadenza=LOTS[rl["lotto"]]["scadenza"], qta=rl["qta"], segno=1))
for d in DDTS:
    for l in DL_BY[d["id"]]:
        MOVES.append(dict(data=d["data"], causale="SCA", descrizione_causale="Scarico per vendita (DDT)", documento=f"DDT {d['numero']}",
                          rif_interno=d["ordine"], soggetto=d["cliente"], articolo=l["articolo"], lotto=l["lotto"],
                          scadenza=l["scadenza"], qta=l["qta"], segno=-1))
for r_ in RETURNS:
    MOVES.append(dict(data=r_["data"], causale="RES", descrizione_causale="Reso da cliente (merce in quarantena)", documento=r_["id"],
                      rif_interno=r_.get("nota_credito", ""), soggetto=r_["cliente"], articolo=r_["articolo"], lotto=r_["lotto"],
                      scadenza=LOTS[r_["lotto"]]["scadenza"], qta=r_["qta"], segno=1))
rfo_day = D(2026, 11, 27)
rfo_q = LOT_QTY[RECALL_LOT] + sum(r_["qta"] for r_ in RETURNS)
MOVES.append(dict(data=rfo_day.isoformat(), causale="RFO", descrizione_causale="Reso a fornitore", documento="DDT 3999/RF",
                  rif_interno="RICH-KW-2026-03", soggetto="M05", articolo="MV-MED-SC10", lotto=RECALL_LOT,
                  scadenza=LOTS[RECALL_LOT]["scadenza"], qta=rfo_q, segno=-1))
LOT_QTY[RECALL_LOT] = 0
MOVES.sort(key=lambda x: (x["data"], {"CAR": 0, "RES": 1, "SCA": 2, "RFO": 3}[x["causale"]], x["documento"], x["articolo"], x["lotto"]))

# ------------------------------------------------------------------ the FSCA: who received the lots, who was told
FSCA = [dict(id="FSCA-VT-2026-07", fabbricante="M01", tipo="FSCA - Field Safety Notice", data=FSCA_DATE.isoformat(),
             articoli=["MV-CVC-0715"], lotti=FSCA_LOTS,
             motivo="Possibile difficoltà di avanzamento della guida metallica (filo guida J) inclusa nel kit: rischio di ritardo nella procedura",
             azione="Verificare le giacenze, mettere in quarantena le unità non utilizzate dei lotti indicati e restituire il modulo di riscontro entro il 30/10/2026",
             data_comunicazione_clienti="2026-10-15"),
        dict(id="RICH-KW-2026-03", fabbricante="M05", tipo="Richiamo volontario di lotto (recall)", data=RECALL_DATE.isoformat(),
             articoli=["MV-MED-SC10"], lotti=[RECALL_LOT],
             motivo="Difetto di saldatura di una parte delle buste: sterilità non garantita",
             azione="Interrompere l'uso, mettere in quarantena e restituire le unità del lotto", data_comunicazione_clienti="2026-11-10")]
FSCA_INFO = dict(id="FSCA-NR-2026-01", fabbricante="M08", tipo="FSN informativo - aggiornamento istruzioni per l'uso",
                 data="2026-03-18", articoli=["MV-FIL-HME"], lotti=[],
                 motivo="Aggiornamento istruzioni per l'uso: durata massima di utilizzo 24 h (nessun lotto da ritirare)",
                 azione="Nessuna azione sui lotti; informativa interna", data_comunicazione_clienti="")
FSCA_CUST = []
for f in FSCA:
    got = defaultdict(lambda: [0, set(), []])
    for l in DLINES:
        if l["lotto"] in f["lotti"] and D.fromisoformat(DDT_BY[l["ddt"]]["data"]) <= D.fromisoformat(f["data"]):
            g = got[DDT_BY[l["ddt"]]["cliente"]]
            g[0] += l["qta"]
            g[1].add(l["lotto"])
            g[2].append(l["ddt"])
    for cu in sorted(got):
        notified = not (f["id"] == "FSCA-VT-2026-07" and cu == "C09")
        FSCA_CUST.append(dict(avviso=f["id"], cliente=cu, lotti=sorted(got[cu][1]), qta_consegnata=got[cu][0],
                              ddt=sorted(set(got[cu][2]), key=lambda x: int(x.split("-")[1])),
                              comunicato=notified, data_comunicazione=f["data_comunicazione_clienti"] if notified else "",
                              canale=("PEC" if notified else ""),
                              nota="" if notified else "Not notified: the invoice for this delivery shows another lot (see lot mismatch); the PRRC built the list from the invoices."))

# ------------------------------------------------------------------ the answer to the sample question
def lots_cert_answer(window_days):
    out = []
    limit = EXPORT + TD(days=window_days)
    for l in DLINES:
        d = DDT_BY[l["ddt"]]
        cu = CU[d["cliente"]]
        day = D.fromisoformat(d["data"])
        c = cert_for(l["articolo"], day)
        if c is None:
            continue
        cnow = cert_for(l["articolo"], EXPORT)
        vu = cert_valid_until(cnow)
        status = None
        if vu < day:
            status = "venduto_dopo_scadenza"
        elif vu < EXPORT:
            status = "scaduto"
        elif vu <= limit:
            status = f"scade_entro_{window_days}_giorni"
        if status:
            out.append(dict(ddt=d["id"], ddt_numero=d["numero"], data=d["data"], cliente=d["cliente"], struttura=cu["struttura"],
                            ospedale=cu["struttura"] in HOSPITAL, articolo=l["articolo"], lotto=l["lotto"], qta=l["qta"],
                            certificato=cnow["id"], numero_certificato=cnow["numero"], valido_fino=vu.isoformat(), stato=status,
                            lotto_prodotto_il=LOTS[l["lotto"]]["data_produzione"], lotto_ricevuto_il=LOTS[l["lotto"]]["data_carico"],
                            ricevuto_dopo_scadenza=D.fromisoformat(LOTS[l["lotto"]]["data_carico"]) > vu))
    return out


CERT_ANSWER = lots_cert_answer(90)
for r_ in CERT_ANSWER:
    vu = D.fromisoformat(r_["valido_fino"])
    r_["giorni_al_07_12"] = (vu - EXPORT).days
    r_["entro_60"] = (vu - EXPORT).days <= 60

# ------------------------------------------------------------------ payroll cost summary (HR only)
DEPTS = [("Direzione", 2, 9800), ("Amministrazione e finanza", 6, 3350), ("Commerciale e area manager", 21, 3900),
         ("Ufficio gare", 4, 3300), ("Customer service", 7, 2650), ("Qualità e regolatorio", 4, 3600),
         ("Magazzino e logistica", 31, 2350), ("Acquisti", 3, 3250), ("IT", 2, 3450), ("Risorse umane", 2, 3100),
         ("Autisti e consegne urgenti", 8, 2300)]
assert sum(x[1] for x in DEPTS) == 90
PAYROLL = []
for (y, m) in MONTHS:
    for dep, n, gross in DEPTS:
        rr = R("pay", dep, y, m)
        g = m2(Decimal(n * gross) * Decimal(str(rr.uniform(0.98, 1.04))) * (Decimal("2") if m == 12 else 1))
        if m == 7:
            g = m2(g * Decimal("1.0"))
        contrib = m2(g * Decimal("0.3021"))
        tfr = m2(g / Decimal("13.5"))
        PAYROLL.append(dict(mese=f"{y}-{m:02d}", reparto=dep, dipendenti=n - (1 if (dep == "Magazzino e logistica" and m in (8,)) else 0),
                            retribuzione_lorda=g, contributi_azienda=contrib, tfr=tfr, costo_totale=m2(g + contrib + tfr)))

# ------------------------------------------------------------------ open tenders: required documents
TENDER_DOCS = []
for gid, docs in (("G7", [("Domanda di partecipazione", "pronto", ""), ("DGUE elettronico", "pronto", ""),
                          ("Garanzia provvisoria (2% della base d'asta)", "mancante", "Polizza fideiussoria richiesta all'agenzia il 20/11/2026: non ancora emessa"),
                          ("Ricevuta contributo ANAC", "pronto", ""), ("Patto di integrità sottoscritto", "pronto", ""),
                          ("Offerta tecnica - relazione", "in_preparazione", ""),
                          ("Schede tecniche dei prodotti offerti", "pronto", ""),
                          ("Certificati CE dei prodotti offerti", "pronto", ""),
                          ("Dichiarazioni di conformità UE dei prodotti offerti", "mancante", "Manca la dichiarazione di conformità di MV-TEL-KIT2 (Steriltex non l'ha inviata)"),
                          ("Campionatura", "non_richiesta", ""), ("Offerta economica", "in_preparazione", "")]),
                  ("G8", [("Domanda di partecipazione", "pronto", ""),
                          ("DGUE elettronico", "mancante", "Compilato ma non firmato digitalmente dal legale rappresentante"),
                          ("Garanzia provvisoria (2% della base d'asta)", "pronto", ""),
                          ("Ricevuta contributo ANAC", "pronto", ""), ("Patto di integrità sottoscritto", "pronto", ""),
                          ("Offerta tecnica - relazione", "in_preparazione", ""),
                          ("Schede tecniche dei prodotti offerti", "pronto", ""), ("Certificati CE dei prodotti offerti", "pronto", ""),
                          ("Dichiarazioni di conformità UE dei prodotti offerti", "pronto", ""),
                          ("Campionatura (10 pezzi per codice)", "mancante", "Da consegnare entro l'08/01/2027 al Magazzino Sanitario Provinciale"),
                          ("Offerta economica", "in_preparazione", "")])):
    for k, (doc, st, nota) in enumerate(docs, 1):
        TENDER_DOCS.append(dict(gara=gid, n=k, documento=doc, obbligatorio=st != "non_richiesta", stato=st, nota=nota))

# ------------------------------------------------------------------ facts that live only in email / PEC
HECHOS = [
    dict(id="H01", data="2026-06-04", canale="Outlook commerciale@", chi="Haverford -> Luca Ricci",
         fatto="Haverford Surgical Europe announces +3% on staplers and reloads from 1 Sep 2026 (raw materials)."),
    dict(id="H02", data="2026-06-18", canale="PEC (sent)", chi="Medivalle -> AUSL Pianura Estense",
         fatto="Request for price revision (art. 60 D.Lgs. 36/2023) of +3% on G4 lot 1 from 1 Sep 2026."),
    dict(id="H03", data="2026-09-22", canale="PEC (received)", chi="AUSL Pianura Estense -> Medivalle",
         fatto="Revision rejected: the ISTAT index variation is below the 5% threshold; contract prices unchanged."),
    dict(id="H04", data="2026-09-08", canale="Outlook qualita@", chi="Orthelia -> Elena Marino",
         fatto="Orthelia says the MDR renewal audit for bone screws moved to November; 'the certificate remains valid in the meantime' (it does not: it expires on 30/09/2026)."),
    dict(id="H05", data="2026-10-13", canale="PEC + Outlook qualita@", chi="Valtrebbia -> Medivalle",
         fatto="FSCA-VT-2026-07 on two MV-CVC-0715 lots. The PEC copy has the final notice (rev. 1); the Outlook copy has the draft (rev. 0) with only one lot."),
    dict(id="H06", data="2026-12-02", canale="PEC + Outlook gare@", chi="AUSL Val d'Enza -> Medivalle",
         fatto="Clarifications no. 2 for tender G8: the PEC attachment moves the deadline to 12/01/2027; the attachment emailed to gare@ is the previous version (deadline 22/12/2026)."),
    dict(id="H07", data="2026-10-05", canale="Outlook amministrazione@", chi="Credito Agricolo del Reno -> Medivalle",
         fatto="Ri.Ba. of RSA Il Glicine (due 30/09/2026) returned unpaid; the RSA asks to wait for a regional reimbursement."),
    dict(id="H08", data="2026-11-26", canale="Outlook gare@ / qualita@", chi="Chiara Greco -> Steriltex",
         fatto="Request for the EU declaration of conformity of the knee arthroscopy kit for tender G7; no answer."),
]

# ------------------------------------------------------------------ final numbering of the PA register
# Numbers must follow the invoice dates: the re-issues (July, October) take the next free number at their date.
_pa = sorted([i for i in INVOICES if i["sezionale"] == "PA"], key=lambda i: (i["data"], i["data_invio"], i["nome_file"]))
_first = 238
RENUM = {}
for k, inv in enumerate(_pa):
    new = f"FT-PA-{_first + k}"
    RENUM[inv["id"]] = new
    inv["_numero"] = f"{_first + k}/PA"
for inv in _pa:
    inv["id"] = RENUM[inv["id"]]
    inv["numero"] = inv.pop("_numero")


def _ren(x):
    return RENUM.get(x, x)


for inv in INVOICES:
    inv["fattura_collegata"] = _ren(inv["fattura_collegata"])
    if inv["causale"].startswith(("Riemissione", "Sostituisce", "Nota di credito a storno")):
        pass
for coll, key in ((ILINES, "fattura"), (SDI, "fattura"), (APPL, "fattura"), (LOT_MISMATCH, "fattura")):
    for x in coll:
        x[key] = _ren(x[key])
for x in open_items:
    pass
open_items = [(_ren(a_), *rest) for (a_, *rest) in open_items]
PAID = {_ren(k): v for k, v in PAID.items()}
NC_OFFSET = {_ren(k): v for k, v in NC_OFFSET.items()}
INV_BY = {i["id"]: i for i in INVOICES}
IL_BY = defaultdict(list)
for l in ILINES:
    IL_BY[l["fattura"]].append(l)
_scarto_num, _reissue_num = INV_BY[_ren(_scarto_id)]["numero"], INV_BY[_ren(_reissue_id)]["numero"]
_p07_num, _p07b_num = INV_BY[_ren(_p07_id)]["numero"], INV_BY[_ren(_p07b_id)]["numero"]
for inv in INVOICES:
    if inv["fattura_collegata"]:
        ref = INV_BY[inv["fattura_collegata"]]
        dref = D.fromisoformat(ref["data"]).strftime("%d/%m/%Y")
        if inv["causale"].startswith("Riemissione"):
            inv["causale"] = f"Riemissione della fattura n. {ref['numero']} del {dref} scartata dal SdI"
        elif inv["causale"].startswith("Sostituisce"):
            inv["causale"] = f"Sostituisce la fattura n. {ref['numero']} del {dref} rifiutata dal committente"
        elif inv["causale"].startswith("Nota di credito a storno"):
            inv["causale"] = f"Nota di credito a storno totale della fattura n. {ref['numero']} del {dref} rifiutata"
        elif "rif. fattura" in inv["causale"]:
            inv["causale"] = inv["causale"].split(" - rif. fattura")[0] + f" - rif. fattura n. {ref['numero']} del {dref}"

# ------------------------------------------------------------------ events
EVENTS = [
    ("2026-06-01", "period", "Start of the data period"),
    ("2026-06-04", "H01", "Haverford announces +3% on staplers from 1 Sep 2026"),
    ("2026-06-18", "H02", "PEC to AUSL Pianura Estense: price revision request on G4 lot 1"),
    (_scarto_inv["data_invio"], "SDI-NS", f"Invoice {_scarto_inv['numero']} to Policlinico Felsineo rejected by the SdI (office code {TYPO_IPA} instead of {good_ipa})"),
    (reissue["data"], "SDI-REISSUE", f"Re-issued as {reissue['numero']} with the right office code"),
    ("2026-08-01", "CRT-10", "Nordhavn's new MDR certificate (CRT-10) replaces the MDD one expiring on 15/08/2026"),
    ("2026-08-10", "AUG", "Warehouse closed 10-21 Aug"),
    ("2026-09-01", "REV", "Revised Haverford prices applied to P03 invoices (G4 lot 1) although not approved"),
    ("2026-09-08", "H04", "Orthelia: renewal audit postponed"),
    ("2026-09-22", "H03", "AUSL Pianura Estense rejects the price revision by PEC"),
    ("2026-09-30", "CRT-03", "Orthelia bone-screw certificate CME-MDR-2981-0291 expires"),
    ([s for s in SDI if s["fattura"] == p07["id"] and s["tipo"] == "NE"][0]["data_ora"][:10], "SDI-EC02",
     f"Santa Viviana rejects invoice {p07['numero']} (no NSO order reference)"),
    (nc["data"], "NC", f"Credit note {nc['numero']} and new invoice {p07b['numero']} to Santa Viviana"),
    (INC_BY[RIBA_INSOLUTA]["data"] if RIBA_INSOLUTA else "", "RIBA", "Ri.Ba. of RSA Il Glicine returned unpaid"),
    ("2026-10-13", "FSCA", f"Valtrebbia FSCA-VT-2026-07 on MV-CVC-0715 lots {', '.join(FSCA_LOTS)}"),
    ("2026-10-15", "FSCA-PEC", "Elena notifies the customers by PEC (Villa Fiorita not included)"),
    ("2026-10-26", "G7", "Tender G7 (AUSL Romagna Costiera) published, due 18/12/2026"),
    ("2026-11-02", "G8", "Tender G8 (AUSL Val d'Enza) published, due 22/12/2026"),
    ("2026-11-09", "RECALL", f"Kessler recalls MV-MED-SC10 lot {RECALL_LOT}"),
    ("2026-11-26", "H08", "Steriltex asked for the missing declaration of conformity (G7)"),
    ("2026-11-27", "RFO", f"Recalled stock returned to Kessler ({rfo_q} pieces)"),
    ("2026-11-30", "end", "End of the data period"),
    ("2026-12-02", "H06", "Tender G8 deadline moved to 12/01/2027 (clarifications no. 2)"),
    ("2027-01-31", "CRT-08", "Haverford stapler certificate expires (within 60 days of the export)"),
    ("2027-02-28", "CRT-01", "Valtrebbia central-catheter certificate expires (within 90 days of the export)"),
]

# ------------------------------------------------------------------ write
os.makedirs(OUT, exist_ok=True)
emp = dict(COMPANY)
emp["people_email"] = {k: f"{v}@{COMPANY['domain']}" for k, v in PEOPLE_MAIL.items()}
emp["legale_rappresentante_cf"] = cf_persona(*PEOPLE_BIRTH["mv01"])
emp["revenue_2025"] = None  # filled below
write_csv(OUT, "clienti.csv", [dict(code=c["code"], ts_code=c["ts"], ragione_sociale=c["name"], nome_teamsystem=c["ts_name"],
                                    nickname=c["nick"], tipo=c["tipo"], struttura=c["struttura"], struttura_it=STRUTTURA_TXT[c["struttura"]],
                                    ospedale=c["struttura"] in HOSPITAL, partita_iva=c["piva"], codice_fiscale=c["cf"],
                                    indirizzo=c["addr"], cap=c["cap"], comune=c["city"], provincia=c["prov"],
                                    codice_destinatario=c["cod_dest"], codice_ipa=c["ipa"], pec=c["pec"], email=c["email"],
                                    contatto=c["contact"][0], ruolo_contatto=c["contact"][1], split_payment=c["split"],
                                    pagamento=PAY_TXT[c["pay"]][0], agente=c["agent"], sconto_listino_pct=DISCOUNT.get(c["code"], ""),
                                    luogo_consegna=c.get("deliver", ""),
                                    banca_appoggio=(f"{['Banca Popolare Emiliana', 'Cassa di Risparmio del Panaro', 'Banca del Navile', 'Credito Romagnolo Cooperativo'][R('bk', c['code']).randint(0, 3)]} - ABI {R('bk', c['code']).choice(['05387', '06230', '08883', '03069'])} CAB {R('bk2', c['code']).randint(10000, 99999)}" if c["pay"] == "riba60" else ""),
                                    nota=("SdI code 0000000 and no PEC: every invoice ends in 'mancata consegna'" if c.get("no_sdi") else ""))
                               for c in CUSTOMERS])
write_csv(OUT, "fornitori.csv", [dict(code=s["code"], ts_code=s["ts"], ragione_sociale=s["name"], nickname=s["nick"], tipo=s["kind"],
                                      paese=s["country"], lingua=s["lang"], partita_iva=s["vat"], indirizzo=s["addr"], cap=s["cap"],
                                      citta=s["city"], iban=s["iban"], fatturazione=s["invoice"], giorni_pagamento=s["terms_days"],
                                      contatto=(s.get("contact") or ("", ""))[0], qualita=(s.get("quality") or ("", ""))[0],
                                      email_dominio=s["email_domain"], fabbricante_legale=s.get("legal_manufacturer", ""),
                                      servizio=s.get("service", "")) for s in SUPPLIERS])
write_csv(OUT, "organismi_notificati.csv", NB)
write_csv(OUT, "articoli.csv", [dict(code=i["code"], descrizione=i["desc"], famiglia=i["family"], fabbricante=i["mfr"], ref=i["ref"],
                                     classe=i["cls"], cnd=i["cnd"], repertorio=i["rdm"], udi_di=i["udi"], aliquota_iva=i["vat"],
                                     um=i["um"], confezione=i["pack"], prezzo_listino=i["price"], prezzo_acquisto=i["cost"],
                                     vita_utile_mesi=i["shelf"], sterile=i["sterile"],
                                     certificato_al_07_12=(cert_for(i["code"], EXPORT) or {}).get("id", "")) for i in ITEMS])
write_csv(OUT, "certificati.csv", [dict(id=c["id"], numero=c["numero"], organismo=c["nb"], fabbricante=c["mfr"], regolamento=c["reg"],
                                        tipo=c["tipo"], classi=c["classi"], articoli=c["items"], emesso=c["emesso"],
                                        scadenza=c["scadenza"], proroga_fino=c["proroga"], stato_al_07_12=c["stato"],
                                        sostituito_da=c["sostituito_da"], nota=c["nota"]) for c in CERTS])
write_csv(OUT, "dichiarazioni_conformita.csv", [dict(id=d["id"], fabbricante=d["mfr"], articoli=d["items"], data=d["data"],
                                                     versione=d["versione"], regolamento=d["reg"], certificato=d["cert"],
                                                     presente_in_server=d["presente_in_server"], nota=d["nota"]) for d in DOCS_CONF])
lot_rows = []
for l, x in sorted(LOTS.items(), key=lambda kv: (kv[1]["articolo"], kv[1]["data_carico"], kv[0])):
    shipped = sum(d["qta"] for d in DLINES if d["lotto"] == l)
    c_at = cert_for(x["articolo"], D.fromisoformat(x["data_produzione"]))
    cnow = cert_for(x["articolo"], EXPORT)
    lot_rows.append(dict(lotto=l, articolo=x["articolo"], fabbricante=x["fabbricante"], data_produzione=x["data_produzione"],
                         scadenza=x["scadenza"], data_carico=x["data_carico"], carico=x["carico"], apertura=x.get("apertura", False),
                         qta_caricata=x["qta_caricata"], qta_venduta=shipped, giacenza_30_11=LOT_QTY[l],
                         certificato=(cnow or {}).get("id", ""), certificato_valido_fino=cert_valid_until(cnow).isoformat() if cnow else "",
                         prodotto_dopo_scadenza_certificato=bool(cnow and cert_valid_until(cnow) < D.fromisoformat(x["data_produzione"])),
                         fsca=x.get("fsca", ""), richiamo=x.get("richiamo", ""), stato="Richiamato" if x.get("richiamo") else
                         ("Bloccato FSCA" if x.get("fsca") else "Disponibile")))
write_csv(OUT, "lotti.csv", lot_rows)
write_csv(OUT, "gare.csv", [dict(id=t["id"], ente=t["ente"], enti=t["enti"], oggetto=t["oggetto"], procedura=t["procedura"],
                                 stato=t["stato"], pubblicazione=t["pubblicazione"], scadenza_offerte=t["scadenza_offerte"],
                                 scadenza_originale=t["scadenza_originale"], aggiudicazione=t["aggiudicazione"],
                                 decorrenza=t["decorrenza"], durata_mesi=t["mesi"], rup=t["rup"], atto=t["determina"])
                            for t in TENDERS])
write_csv(OUT, "gare_lotti.csv", GARA_LOTS)
write_csv(OUT, "gare_documenti_richiesti.csv", TENDER_DOCS)
write_csv(OUT, "contratti_pa.csv", CONTRACTS)
write_csv(OUT, "prezzi_contratto.csv", [dict(contratto=k[0], articolo=k[1], prezzo_aggiudicato=v,
                                             prezzo_fatturato_da_01_09=contract_price(k[0], k[1], D(2026, 9, 1)))
                                        for k, v in sorted(CPRICE.items())])
write_csv(OUT, "ordini_clienti.csv", ORDERS)
write_csv(OUT, "ordini_righe.csv", OLINES)
write_csv(OUT, "ddt.csv", DDTS)
write_csv(OUT, "ddt_righe.csv", DLINES)
_inv_fields = []
for i in INVOICES:
    for k in i:
        if not k.startswith("_") and k not in _inv_fields:
            _inv_fields.append(k)
write_csv(OUT, "fatture_attive.csv", [{k: v for k, v in i.items() if not k.startswith("_")} for i in
                                      sorted(INVOICES, key=lambda i: (i["data_invio"], i["nome_file"]))], fields=_inv_fields)
write_csv(OUT, "fatture_attive_righe.csv", ILINES, fields=["fattura", "riga", "articolo", "descrizione", "lotto", "lotto_ddt",
                                                           "scadenza_lotto", "ddt", "qta", "um", "prezzo", "totale", "aliquota"])
write_csv(OUT, "sdi_notifiche.csv", SDI, fields=["fattura", "nome_file", "tipo", "data_ora", "identificativo_sdi", "esito",
                                                 "errore", "descrizione"])
for s in SDI:
    s["identificativo_sdi"] = INV_BY[s["fattura"]]["id_sdi"]
write_csv(OUT, "sdi_notifiche.csv", SDI, fields=["fattura", "nome_file", "tipo", "data_ora", "identificativo_sdi", "esito",
                                                 "errore", "descrizione"])
write_csv(OUT, "fatture_attive_ante_periodo.csv", OPENING)
write_csv(OUT, "incassi.csv", INCASSI)
write_csv(OUT, "incassi_applicazioni.csv", APPL)
write_csv(OUT, "carichi.csv", [{k: v for k, v in r.items() if not k.startswith("_")} for r in RECEIPTS if not r["apertura"]])
write_csv(OUT, "carichi_righe.csv", RLINES)
write_csv(OUT, "fatture_passive.csv", PINV, fields=["id", "fornitore", "numero", "data", "data_ricezione", "tipo", "canale", "imponibile",
                                                    "iva", "totale", "scadenza", "ddt_fornitore", "carichi", "nota", "id_sdi",
                                                    "nome_file", "cortesia_pdf", "td18", "td18_data", "td18_iva", "td18_file",
                                                    "td18_id_sdi"])
write_csv(OUT, "fatture_passive_righe.csv", PILINES)
write_csv(OUT, "differenze_fatture_passive.csv", PURCHASE_MISMATCH)
write_csv(OUT, "pagamenti_fornitori.csv", PAYMENTS)
write_csv(OUT, "movimenti_magazzino.csv", MOVES)
write_csv(OUT, "resi_clienti.csv", RETURNS)
write_csv(OUT, "fsca.csv", FSCA + [FSCA_INFO])
write_csv(OUT, "fsca_clienti.csv", FSCA_CUST)
write_csv(OUT, "lotti_certificato_critico.csv", CERT_ANSWER)
write_csv(OUT, "differenze_lotto_fattura_ddt.csv", LOT_MISMATCH)
# deliveries under a contract that requires a residual shelf life of at least 2/3 at delivery (G1, G3)
RESIDUAL = []
for d in DDTS:
    o = ORD[d["ordine"]]
    if not o["contratto"] or CT[o["contratto"]]["residual_life_min"] != "2/3":
        continue
    for l in DL_BY[d["id"]]:
        made, exp, day = (D.fromisoformat(LOTS[l["lotto"]]["data_produzione"]), D.fromisoformat(l["scadenza"]), D.fromisoformat(d["data"]))
        frac = Decimal((exp - day).days) / Decimal((exp - made).days)
        if frac < Decimal(2) / 3:
            RESIDUAL.append(dict(ddt=d["id"], ddt_numero=d["numero"], data=d["data"], cliente=d["cliente"], contratto=o["contratto"],
                                 articolo=l["articolo"], lotto=l["lotto"], qta=l["qta"], data_produzione=made.isoformat(),
                                 scadenza=exp.isoformat(), validita_residua_pct=str((frac * 100).quantize(Decimal("0.1")))))
write_csv(OUT, "validita_residua_insufficiente.csv", RESIDUAL)
write_csv(OUT, "costo_personale.csv", PAYROLL)
write_csv(OUT, "hechos_correo.csv", HECHOS)
write_csv(OUT, "eventos.csv", [dict(fecha=a, codigo=b, evento=c) for a, b, c in sorted(EVENTS)])

# ------------------------------------------------------------------ summary and key answers
valid_inv = [i for i in INVOICES if i["stato_sdi"] != "scartata" and i["esito"] != "rifiutata"]
sales = m2(sum(i["imponibile"] for i in valid_inv if i["tipo_documento"] != "TD04") -
           sum(i["imponibile"] for i in valid_inv if i["tipo_documento"] == "TD04"))
rev_items = defaultdict(lambda: ZERO)
for i in valid_inv:
    if i["tipo_documento"] != "TD04":
        rev_items["pubblico" if CU[i["cliente"]]["tipo"] == "pubblico" else "privato"] += i["imponibile"]
over = ZERO
over_lines = []
for i in valid_inv:
    if i["contratto"] and CT[i["contratto"]]["gara"] == "G4":
        for l in IL_BY[i["id"]]:
            adj = CPRICE[(i["contratto"], l["articolo"])]
            if Decimal(l["prezzo"]) != adj:
                d_ = m2(Decimal(l["qta"]) * (Decimal(l["prezzo"]) - adj))
                over += d_
                over_lines.append(dict(fattura=i["numero"], data=i["data"], articolo=l["articolo"], qta=l["qta"],
                                       prezzo_fatturato=l["prezzo"], prezzo_aggiudicato=adj, differenza=d_))
write_csv(OUT, "differenze_prezzo_gara.csv", over_lines)
open_rec = []
for (iid, cu, d, sc, amt, orig) in open_items:
    paid = PAID.get(iid, ZERO)
    res = m2(amt - paid - NC_OFFSET.get(iid, ZERO) * (0 if CU[cu]["tipo"] == "pubblico" else 0))
    if res > 0:
        open_rec.append(dict(fattura=iid, cliente=cu, data=d.isoformat(), scadenza=sc.isoformat(), residuo=res,
                             giorni_scaduto_al_30_11=max(0, (PERIOD_END - sc).days)))
write_csv(OUT, "scadenzario_clienti_30_11.csv", sorted(open_rec, key=lambda x: (x["cliente"], x["data"])))
annual = m2(sales * 2 * Decimal("0.97"))
emp["revenue_2025"] = str(annual.quantize(Decimal("1000")))
write_json(OUT, "empresa.json", emp)
summary = {
    "period": COMPANY["period"],
    "customers": len(CUSTOMERS), "customers_public": sum(1 for c in CUSTOMERS if c["tipo"] == "pubblico"),
    "suppliers": len(SUPPLIERS), "manufacturers": sum(1 for s in SUPPLIERS if s["kind"] == "fabbricante"),
    "items": len(ITEMS), "certificates": len(CERTS), "lots": len(LOTS), "lots_received_in_period": sum(1 for x in LOTS.values() if not x.get("apertura")),
    "orders": len(ORDERS), "order_lines": len(OLINES), "ddt": len(DDTS), "ddt_lines": len(DLINES),
    "invoices_issued": len(INVOICES), "invoices_by_type": {t: sum(1 for i in INVOICES if i["tipo_documento"] == t) for t in ("TD01", "TD24", "TD04")},
    "sdi_notifications": {t: sum(1 for s in SDI if s["tipo"] == t) for t in ("RC", "NS", "MC", "NE", "DT")},
    "sales_net_period": str(sales), "sales_public": str(m2(rev_items["pubblico"])), "sales_private": str(m2(rev_items["privato"])),
    "revenue_2025_stated": emp["revenue_2025"],
    "collections_period": str(m2(sum(x["importo"] for x in INCASSI if x["esito"] == "pagato"))),
    "open_receivables_30_11": str(m2(sum(x["residuo"] for x in open_rec))),
    "supplier_invoices": len(PINV), "supplier_invoices_by_channel": {k: sum(1 for p in PINV if p["canale"] == k) for k in ("sdi_p7m", "sdi_xml", "pdf_ue")},
    "purchases_net_period": str(m2(sum(p["imponibile"] for p in PINV))),
    "supplier_payments": str(m2(sum(p["importo"] for p in PAYMENTS))),
    "td18": sum(1 for p in PINV if p["td18"]),
    "stock_movements": len(MOVES),
    "answer_sample_question": {
        "lots_sold_after_certificate_expired": sorted({(r["lotto"]) for r in CERT_ANSWER if r["stato"] in ("venduto_dopo_scadenza",)}),
        "deliveries_after_expiry": sum(1 for r in CERT_ANSWER if r["stato"] == "venduto_dopo_scadenza"),
        "lots_cert_expiring_60d": sorted({r["lotto"] for r in CERT_ANSWER if r["stato"].startswith("scade") and r["entro_60"]}),
        "lots_cert_expiring_61_90d": sorted({r["lotto"] for r in CERT_ANSWER if r["stato"].startswith("scade") and not r["entro_60"]}),
    },
    "g4_overbilling": str(m2(over)),
    "fsca_lots": FSCA_LOTS, "fsca_customers": [x["cliente"] for x in FSCA_CUST if x["avviso"] == "FSCA-VT-2026-07"],
    "fsca_not_notified": [x["cliente"] for x in FSCA_CUST if not x["comunicato"]],
    "recall_lot": RECALL_LOT, "recall_returns": len(RETURNS),
    "sdi_rejected_invoice": _scarto_num, "sdi_reissued_as": _reissue_num, "typo_office_code": TYPO_IPA,
    "p07_rejected_invoice": _p07_num, "p07_credit_note": nc["numero"], "p07_new_invoice": _p07b_num,
    "riba_insoluta": RIBA_INSOLUTA,
    "lot_mismatches": len(LOT_MISMATCH), "purchase_mismatches": len(PURCHASE_MISMATCH),
}
write_json(OUT, "_resumen.json", summary)
print(json.dumps(summary, indent=1, ensure_ascii=False, default=str))
