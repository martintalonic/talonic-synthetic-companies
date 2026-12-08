#!/usr/bin/env python3
"""Ground truth for 02 Kleinert & Vogt Präzisionsteile GmbH (see _CONTROL/ficha.md).

Writes CSV/JSON tables to 02 .../_CONTROL/verdad. Deterministic (fixed seed), standard library only.
Usage: python3 _COMUN/generadores/verdad_02_kleinert_vogt.py [EMPRESAS_ROOT]

Money is EUR. Amounts on documents are positive; the document type (RE invoice, GU credit note) gives the sign.
"""
import json
import os
import random
import sys
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import (D, TD, HOL_DE_BW, DE_FIRST_F, DE_FIRST_M, DE_LAST, money, months, month_end, is_bd, next_bd,
                   next_weekday, de_vat, at_uid, cz_dic, ch_uid, iban, iban_de, fmt_iban, write_csv, write_json,
                   default_root)

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else default_root(__file__)
OUT = os.path.join(ROOT, "02 Kleinert Vogt Praezisionsteile - Alemania", "_CONTROL", "verdad")
rng = random.Random(2002)
H = HOL_DE_BW
START, END = D(2025, 1, 1), D(2026, 11, 30)
MONTHS = months(2025, 1, 2026, 11)
VAT = Decimal("0.19")
ZERO = Decimal("0")
Q4 = Decimal("0.0001")
TARGET_2025 = 42_000_000
MON = ["", "Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober",
       "November", "Dezember"]


def p4(x):
    return Decimal(str(x)).quantize(Q4, ROUND_HALF_UP)


def q3(x):
    return Decimal(str(x)).quantize(Decimal("0.001"), ROUND_HALF_UP)


def mtxt(y, m):
    return f"{MON[m]} {y}"


def daterange(a, b):
    d = a
    while d <= b:
        yield d
        d += TD(days=1)


# Company shutdowns (Betriebsurlaub): no production, shipping or payment runs.
CLOSED = set()
for _a, _b in [(D(2025, 8, 4), D(2025, 8, 15)), (D(2025, 12, 22), D(2026, 1, 2)), (D(2026, 8, 3), D(2026, 8, 14))]:
    CLOSED.update(daterange(_a, _b))
HK = H | CLOSED


def bdays(y, m, cal=HK):
    return [d for d in daterange(D(y, m, 1), month_end(y, m)) if is_bd(d, cal)]


def add_bd(d, n, cal=HK):
    while n > 0:
        d += TD(days=1)
        if is_bd(d, cal):
            n -= 1
    return d


def prev_bd(d, cal=HK):
    while not is_bd(d, cal):
        d -= TD(days=1)
    return d


def workdays(a, b, cal=H):
    return sum(1 for d in daterange(a, b) if is_bd(d, cal))


KSEQ = [0]


def nk():
    KSEQ[0] += 1
    return KSEQ[0]


COMPANY = {
    "legal_name": "Kleinert & Vogt Präzisionsteile GmbH", "ust_id": "DE146972358",
    "register": "HRB 731524, Amtsgericht Stuttgart", "address": "Max-Planck-Straße 22, 72766 Reutlingen",
    "founded": 1979, "managing_directors": ["Dr. Andreas Kleinert (CEO)", "Sabine Vogt (CFO)"],
    "email_domain": "kv-praezision.de", "invoice_inbox": "rechnungseingang@kv-praezision.de",
    "bank": {"name": "Echaz-Alb Bank eG (fictional)", "iban": fmt_iban(iban("DE", "6409018" + "0" + "4718203300"))},
    "erp": "SAP Business One", "accounting": "DATEV (SKR04)", "crm": "HubSpot", "hr": "Personio",
    "sap_docnum": "YY + series digit + 4-digit counter: 1 sales order, 2 delivery, 3 invoice, 4 credit note, "
                  "5 purchase order, 6 goods receipt, 7 supplier invoice",
    "betriebsurlaub": ["2025-08-04/2025-08-15", "2025-12-22/2026-01-02", "2026-08-03/2026-08-14"],
    "data_period": ["2025-01-01", "2026-11-30"],
}

# ---------------------------------------------------------------- names
USED = set()


def new_name(female=None):
    while True:
        f = (rng.random() < 0.5) if female is None else female
        n = f"{rng.choice(DE_FIRST_F if f else DE_FIRST_M)} {rng.choice(DE_LAST)}"
        if n not in USED:
            USED.add(n)
            return n, f


def translit(s):
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss"), ("Ä", "Ae"), ("Ö", "Oe"), ("Ü", "Ue"),
                 ("é", "e"), ("ć", "c"), ("ě", "e"), ("ř", "r"), ("š", "s"), ("č", "c")):
        s = s.replace(a, b)
    return s


def slug(name):
    s = translit(name.lower())
    for form in (" gmbh & co. kg", " gmbh", " s.r.o.", " s.r.l.", " partg mbb", " mbb", " eg", " ag", " kg"):
        s = s.replace(form, "")
    s = "".join(ch if ch.isalnum() else "-" for ch in s)
    while "--" in s:
        s = s.replace("--", "-")
    return s.strip("-")


def email(name, domain):
    first, last = name.replace("Dr. ", "").split(" ", 1)
    return f"{translit(first).lower()}.{translit(last).lower().replace(' ', '')}@{domain}"


ORG = json.load(open(os.path.join(ROOT, "_COMUN", "organigramas.json"), encoding="utf-8"))["companies"]["02"]
PEOPLE = {p[0]: dict(org_id=p[0], name=p[1], titel=p[2], title_en=p[3], reports_to=p[4]) for p in ORG["people"]}
for _p in PEOPLE.values():
    USED.add(_p["name"].replace("Dr. ", ""))
FEMALE_ORG = {"kv02", "kv04", "kv06", "kv10", "kv12", "kv14"}

# ---------------------------------------------------------------- Personio: employees, salaries, absences
EG = {4: 3050, 5: 3220, 6: 3400, 7: 3610, 8: 3840, 9: 4100, 10: 4390, 11: 4710, 12: 5060, 13: 5440}
AZUBI = [1180, 1240, 1310, 1380]
TARIF_UP = [(D(2025, 4, 1), Decimal("1.020")), (D(2026, 4, 1), Decimal("1.031"))]
NAMED_HR = {  # org id: (grade, monthly gross 2025 for AT/GF, entry, birth year)
    "kv01": ("GF", 16500, D(2004, 4, 1), 1968), "kv02": ("GF", 15800, D(2006, 9, 1), 1971),
    "kv03": ("AT", 8900, D(2011, 3, 1), 1975), "kv04": (9, None, D(2018, 6, 1), 1987),
    "kv05": ("AT", 8600, D(2009, 1, 1), 1972), "kv06": ("AT", 9800, D(2014, 10, 1), 1979),
    "kv07": ("AT", 7400, D(2019, 2, 1), 1988), "kv08": ("AT", 9600, D(2002, 8, 1), 1970),
    "kv09": (12, None, D(2008, 9, 1), 1981), "kv10": ("AT", 9400, D(2013, 5, 1), 1977),
    "kv11": ("AT", 7100, D(2010, 4, 1), 1974), "kv12": ("AT", 8200, D(2016, 1, 1), 1980),
    "kv13": ("AT", 8400, D(2015, 7, 1), 1983), "kv14": (10, None, D(2020, 3, 1), 1992),
    "kv15": ("AT", 9100, D(2007, 11, 1), 1973),
}
DEPTS = [  # department, team, leader, named members, unnamed positions (title, count, grades)
    ("Geschäftsführung", "", "kv01", ["kv01", "kv02", "kv14"], []),
    ("Rechnungswesen", "", "kv03", ["kv03", "kv04"],
     [("Buchhalter/in Debitoren", 1, (9, 10)), ("Buchhalter/in Hauptbuch", 1, (10, 11)),
      ("Buchhalter/in Kreditoren", 1, (8, 9)), ("Controller/in", 1, (11, 12))]),
    ("Einkauf", "", "kv05", ["kv05"],
     [("Einkäufer/in", 2, (10, 11)), ("Disponent/in Materialwirtschaft", 1, (9, 10)), ("Sachbearbeiter/in Einkauf", 1, (8, 9))]),
    ("Personal", "", "kv12", ["kv12"],
     [("Personalreferent/in", 1, (10, 11)), ("Entgeltabrechner/in", 1, (9, 10)), ("Ausbildungsleiter/in", 1, (10, 11))]),
    ("IT", "", "kv13", ["kv13"], [("Systemadministrator/in", 2, (10, 11)), ("ERP-Administrator/in SAP Business One", 1, (11, 12))]),
    ("Vertrieb", "", "kv06", ["kv06", "kv07"],
     [("Key Account Manager/in Industrie", 1, "AT"), ("Key Account Manager/in Medizintechnik", 1, "AT"),
      ("Vertriebsinnendienst", 3, (8, 10)), ("Exportsachbearbeiter/in", 1, (9, 10))]),
    ("Produktion", "Dreherei/Fräserei", "kv08", ["kv08"],
     [("Schichtführer/in", 2, (11, 12)), ("Einrichter/in CNC", 18, (9, 10)), ("CNC-Dreher/in", 46, (7, 9)),
      ("CNC-Fräser/in", 30, (7, 9)), ("Maschinenbediener/in", 24, (4, 6)), ("Instandhalter/in", 8, (8, 10)),
      ("Nachbearbeitung/Gleitschleifen", 7, (4, 6)), ("Auszubildende/r Zerspanungsmechaniker/in", 8, "AZUBI")]),
    ("Produktion", "CNC-Fertigung Schicht Zimmermann", "kv09", ["kv09"],
     [("Einrichter/in CNC", 6, (9, 10)), ("CNC-Dreher/in", 18, (7, 9)), ("CNC-Fräser/in", 10, (7, 9)),
      ("Maschinenbediener/in", 4, (4, 6))]),
    ("Logistik & Versand", "", "kv11", ["kv11"],
     [("Disponent/in Versand", 2, (8, 9)), ("Lagerist/in", 6, (5, 7)), ("Versandmitarbeiter/in", 4, (4, 6)),
      ("Staplerfahrer/in", 2, (5, 6))]),
    ("Qualitätsmanagement", "", "kv10", ["kv10"],
     [("QM-Beauftragte/r Medizintechnik", 1, (12, 13)), ("Reklamationsmanager/in", 1, (11, 12)),
      ("Messtechniker/in", 3, (9, 10)), ("Qualitätsprüfer/in", 3, (7, 8))]),
    ("Konstruktion", "", "kv15", ["kv15"],
     [("Konstrukteur/in", 4, (11, 13)), ("CAM-Programmierer/in", 4, (10, 12)), ("Kalkulator/in", 2, (10, 11)),
      ("Technische/r Zeichner/in", 2, (8, 9))]),
]
PROD = {"Produktion", "Logistik & Versand"}

staff = []
for dept, team, leader, named, positions in DEPTS:
    for oid in named:
        g, sal, entry, by = NAMED_HR[oid]
        staff.append(dict(org_id=oid, name=PEOPLE[oid]["name"], female=oid in FEMALE_ORG, abteilung=dept, team=team,
                          position=PEOPLE[oid]["titel"], leader_org=PEOPLE[oid]["reports_to"], grade=g,
                          at_salary=sal, eintritt=entry, birth_year=by, hours=40 if g in ("AT", "GF") else 35))
    for title, n, grades in positions:
        for _ in range(n):
            nm, fem = new_name(rng.random() < (0.15 if dept in PROD else 0.55))
            if grades == "AZUBI":
                entry = D(rng.choice([2023, 2024]), 9, 1)
                by, g, sal = entry.year - rng.randint(16, 19), "AZUBI", None
            else:
                years = min(36, int(rng.expovariate(1 / 8.5)))
                entry = D(2024 - years, rng.randint(1, 12), 1)
                by = entry.year - rng.randint(19, 44)
                if 2026 - by > 64:
                    by = 2026 - rng.randint(52, 64)
                if grades == "AT":
                    g, sal = "AT", rng.choice([6800, 7000, 7200, 7400, 7600])
                else:
                    g, sal = min(grades[1], grades[0] + (1 if years > 8 and rng.random() < 0.5 else 0)), None
            hours = 35
            if g != "AZUBI" and rng.random() < (0.05 if dept in PROD else 0.15):
                hours = rng.choice([20, 25, 30])
            staff.append(dict(org_id=None, name=nm, female=fem, abteilung=dept, team=team, position=title,
                              leader_org=leader, grade=g, at_salary=sal, eintritt=entry, birth_year=by, hours=hours))
assert len(staff) == ORG["employees"] == 250

staff.sort(key=lambda s: (s["eintritt"], s["name"]))
for i, s in enumerate(staff):
    s["pn"] = 1001 + i
    s["austritt"] = None
    s["austrittsgrund"] = None
ORGPN = {s["org_id"]: s["pn"] for s in staff if s["org_id"]}

# 30 leavers during the period, each replaced
cands = [s for s in staff if not s["org_id"] and s["grade"] not in ("AZUBI", "AT")]
leavers = rng.sample(cands, 30)
repl = []
for s in leavers:
    y, m = MONTHS[rng.randint(0, 20)]
    s["austritt"] = month_end(y, m) if rng.random() < 0.8 else D(y, m, 15)
    age = s["austritt"].year - s["birth_year"]
    s["austrittsgrund"] = "Ruhestand" if age >= 62 else rng.choices(
        ["Eigenkündigung", "Aufhebungsvertrag", "Befristung ausgelaufen", "Kündigung durch Arbeitgeber"], [60, 12, 14, 14])[0]
    t_ = s["austritt"] + TD(days=rng.randint(10, 55))
    ent = D(t_.year, t_.month, 1) + TD(days=31)
    ent = D(ent.year, ent.month, 1)
    ent = min(ent, D(2026, 11, 1))
    name, fem = new_name(rng.random() < (0.15 if s["abteilung"] in PROD else 0.55))
    g = s["grade"] if s["grade"] == "AT" else (s["grade"] - 1 if isinstance(s["grade"], int) and s["grade"] > 4 else s["grade"])
    repl.append(dict(org_id=None, name=name, female=fem, abteilung=s["abteilung"], team=s["team"], position=s["position"],
                     leader_org=s["leader_org"], grade=g, at_salary=s["at_salary"], eintritt=ent,
                     birth_year=ent.year - rng.randint(20, 40), hours=35, austritt=None, austrittsgrund=None,
                     ersetzt=None))
    repl[-1]["_replaces"] = s
repl.sort(key=lambda s: (s["eintritt"], s["name"]))
for i, s in enumerate(repl):
    s["pn"] = 1001 + len(staff) + i
EMP = staff + repl
for s in EMP:
    s["vorgesetzter"] = ORGPN.get(s["leader_org"]) if s["leader_org"] else None
    if s["org_id"]:
        s["vorgesetzter"] = ORGPN.get(PEOPLE[s["org_id"]]["reports_to"])
    s["geburtsdatum"] = D(s["birth_year"], rng.randint(1, 12), rng.randint(1, 28))
    s["vertragsart"] = "befristet" if s["eintritt"] >= D(2024, 1, 1) and rng.random() < 0.35 and s["grade"] not in ("AZUBI", "GF", "AT") else "unbefristet"
    if s["grade"] == "AZUBI":
        s["vertragsart"] = "Ausbildungsvertrag"
    if s["abteilung"] == "Produktion":
        s["schicht"] = "Wechselschicht Früh/Spät/Nacht" if s["team"].startswith("CNC") else rng.choices(
            ["Wechselschicht Früh/Spät", "Nachtschicht", "Normalschicht"], [60, 15, 25])[0]
    elif s["abteilung"] == "Logistik & Versand":
        s["schicht"] = "Normalschicht"
    else:
        s["schicht"] = "Gleitzeit"
    s["kostenstelle"] = {"Geschäftsführung": "1000", "Rechnungswesen": "1100", "Einkauf": "1200", "Personal": "1300",
                         "IT": "1400", "Vertrieb": "2000", "Produktion": "3000" if not s["team"].startswith("CNC") else "3100",
                         "Logistik & Versand": "3200", "Qualitätsmanagement": "4000", "Konstruktion": "5000"}[s["abteilung"]]
for s in repl:
    s["ersetzt"] = s.pop("_replaces")["pn"]


def staff_by_pos(title):
    return [s for s in staff if s["position"] == title and not s["austritt"]]


KAM_I = staff_by_pos("Key Account Manager/in Industrie")[0]
KAM_M = staff_by_pos("Key Account Manager/in Medizintechnik")[0]
VID = staff_by_pos("Vertriebsinnendienst")
KALK = staff_by_pos("Kalkulator/in")
REKL = staff_by_pos("Reklamationsmanager/in")[0]
ERPADM = staff_by_pos("ERP-Administrator/in SAP Business One")[0]


def pref(s):
    return s["org_id"] or f"P{s['pn']}"


def pname(ref):
    if ref in PEOPLE:
        return PEOPLE[ref]["name"]
    return next(s["name"] for s in EMP if f"P{s['pn']}" == ref)


# salaries
SAL, GEHALT26 = [], []


def tarif_factor(d):
    f = Decimal("1")
    for when, x in TARIF_UP:
        if d >= when:
            f *= x
    return f


for s in EMP:
    rows = []
    t0 = max(s["eintritt"], START)
    pt = Decimal(s["hours"]) / Decimal(35)
    if s["grade"] in ("AT", "GF"):
        cur = Decimal(s["at_salary"])
        rows.append((t0, cur, "Eintritt" if s["eintritt"] >= START else "Stand 01.01.2025"))
        if s["grade"] == "AT" and s["eintritt"] < D(2026, 1, 1) and not (s["austritt"] and s["austritt"] < D(2026, 1, 1)):
            pct = Decimal(rng.choice(["2.5", "3.0", "3.5", "4.0", "5.0", "6.0"]))
            new = money(cur * (1 + pct / 100))
            GEHALT26.append(dict(personalnummer=s["pn"], name=s["name"], abteilung=s["abteilung"], position=s["position"],
                                 gehalt_2025=cur, erhoehung_pct=pct, gehalt_2026=new, gueltig_ab=D(2026, 1, 1)))
            rows.append((D(2026, 1, 1), new, "Individuelle Gehaltsanpassung 2026"))
    elif s["grade"] == "AZUBI":
        yr = (t0 - s["eintritt"]).days // 365
        rows.append((t0, Decimal(AZUBI[min(yr, 3)]), "Stand 01.01.2025"))
        for y in (2025, 2026):
            k = y - s["eintritt"].year
            rows.append((D(y, 9, 1), Decimal(AZUBI[min(k, 3)]), f"{k + 1}. Ausbildungsjahr"))
    else:
        g = s["grade"]
        rows.append((t0, money(EG[g] * tarif_factor(t0) * pt), "Eintritt" if s["eintritt"] >= START else "Stand 01.01.2025"))
        for when, x in TARIF_UP:
            if when > t0:
                rows.append((when, money(EG[g] * tarif_factor(when) * pt), f"Tariferhöhung +{(x - 1) * 100:.1f} %"))
        if g < 13 and not s["org_id"] and rng.random() < 0.025:
            when = D(*MONTHS[rng.randint(4, 20)], 1)
            if when > t0:
                rows.append((when, money(EG[g + 1] * tarif_factor(when) * pt), f"Höhergruppierung EG {g} → EG {g + 1}"))
                rows.sort(key=lambda r: r[0])
                # later tariff rows follow the new grade
                rows = [r if r[0] <= when or not r[2].startswith("Tarif") else
                        (r[0], money(EG[g + 1] * tarif_factor(r[0]) * pt), r[2]) for r in rows]
    for when, amt, why in sorted(rows, key=lambda r: r[0]):
        if s["austritt"] and when > s["austritt"]:
            continue
        SAL.append(dict(personalnummer=s["pn"], gueltig_ab=when, monatsgehalt_brutto=amt, grund=why))

# absences
ABS = []
BU = {2025: [(D(2025, 8, 4), D(2025, 8, 15)), (D(2025, 12, 22), D(2025, 12, 31))],
      2026: [(D(2026, 1, 1), D(2026, 1, 2)), (D(2026, 8, 3), D(2026, 8, 14))]}
for s in EMP:
    lo, hi = max(s["eintritt"], START), min(s["austritt"] or END, END)
    if lo > hi:
        continue
    taken = set()

    def put(a, b, art, note=""):
        days = [d for d in daterange(a, b) if is_bd(d, H) and lo <= d <= hi and d not in taken]
        if not days:
            return 0
        taken.update(days)
        ABS.append(dict(personalnummer=s["pn"], art=art, von=days[0], bis=days[-1], arbeitstage=len(days), bemerkung=note))
        return len(days)

    def block(n, art, note="", y=None):
        for _ in range(40):
            a = lo + TD(days=rng.randint(0, max(0, (hi - lo).days)))
            if y and a.year != y:
                continue
            if not is_bd(a, HK) or a in taken:
                continue
            ds, d = [], a
            while len(ds) < n and d <= hi:
                if is_bd(d, H):
                    if d in taken or d in CLOSED:
                        break
                    ds.append(d)
                d += TD(days=1)
            if len(ds) == n:
                return put(ds[0], ds[-1], art, note)
        return 0

    for y in (2025, 2026):
        used = 0
        for a, b in BU[y]:
            used += put(a, b, "Urlaub", "Betriebsurlaub")
        share = max(0, min((hi - max(lo, D(y, 1, 1))).days, 365)) / 365
        rest = int(round(30 * share)) - used - (3 if y == 2026 else 0)
        while rest > 0:
            n = min(rest, rng.choice([1, 2, 3, 4, 5, 5]))
            got = block(n, "Urlaub", y=y)
            rest -= n if got else rest
        lam = 3.2 if s["abteilung"] in PROD else 1.8
        for _ in range(sum(1 for _ in range(6) if rng.random() < lam / 6)):
            n = rng.choices([1, 2, 3, 4, 5, 8, 15, 25], [20, 20, 18, 12, 12, 9, 6, 3])[0]
            block(n, "Krankheit", "mit AU" if n >= 3 else "", y=y)
        if rng.random() < 0.10:
            block(rng.choice([1, 2]), "Kind krank", y=y)
        if s["abteilung"] not in PROD and rng.random() < 0.6:
            block(rng.choice([1, 2, 3]), "Fortbildung", y=y)
for pn_, a, b in [(staff[60]["pn"], D(2025, 5, 5), D(2025, 11, 28)), (staff[140]["pn"], D(2026, 2, 2), D(2026, 7, 31))]:
    ABS.append(dict(personalnummer=pn_, art="Elternzeit", von=a, bis=b, arbeitstage=workdays(a, b), bemerkung=""))
ABS.sort(key=lambda r: (r["von"], r["personalnummer"]))

# ---------------------------------------------------------------- customers
TOP = [
    # code, legal name, HubSpot short name, street, postcode, city, country, industry, share 2025, net days, skonto,
    # pay days (lo, hi), collective invoice, steel surcharge allowed, quantity scales, yearly rebate, key account
    ("C1", "Brennwald Automotive GmbH & Co. KG", "Brennwald", "Hertichstraße 61", "71229", "Leonberg", "DE", "automotive",
     .18, 60, False, (57, 61), True, False, False, Decimal("0.02"), "kv07"),
    ("C2", "Hessler Fahrzeugtechnik AG", "Hessler FT", "Gewerbering 12", "84030", "Ergolding", "DE", "automotive",
     .14, 45, False, (43, 47), True, False, False, None, "kv07"),
    ("C3", "Rheintal Hydraulik GmbH", "Rheintal Hydraulik", "Am Kronenbühl 7", "77933", "Lahr/Schwarzwald", "DE",
     "hydraulics", .09, 30, True, (9, 14), True, False, True, None, "kv06"),
    ("C4", "Vellmar Medizintechnik GmbH", "Vellmar Medical", "Gänsäcker 9", "78532", "Tuttlingen", "DE", "medical",
     .07, 30, False, (30, 38), False, True, False, None, "KAM_M"),
    ("C5", "Alpstein Antriebstechnik AG", "Alpstein", "Lerchenfeldstrasse 30", "9014", "St. Gallen", "CH", "mechanical",
     .05, 30, False, (28, 40), False, False, False, None, "kv06"),
    ("C6", "Kornmayer Fahrzeugteile GmbH", "Kornmayer", "Am Hofgarten 3", "74613", "Öhringen", "DE", "automotive",
     .04, 30, False, (35, 45), False, False, False, None, "kv07"),
    ("C7", "Donautal Pumpen GmbH", "Donautal Pumpen", "Industriezeile 56", "4020", "Linz", "AT", "hydraulics",
     .04, 30, True, (9, 14), False, True, False, Decimal("0.015"), "KAM_I"),
    ("C8", "Feldberg Maschinenbau GmbH", "Feldberg MB", "Josefstraße 22", "78166", "Donaueschingen", "DE", "mechanical",
     .04, 30, False, (24, 34), False, False, True, Decimal("0.01"), "KAM_I"),
    ("C9", "Lauterbach Elektromotoren GmbH", "Lauterbach", "Ermsstraße 88", "72574", "Bad Urach", "DE", "mechanical",
     .03, 30, True, (9, 14), False, True, True, None, "KAM_I"),
    ("C10", "Brno Precision Assemblies s.r.o.", "Brno Precision", "Hněvkovského 65", "617 00", "Brno", "CZ", "automotive",
     .02, 30, False, (27, 35), False, False, False, None, "kv07"),
]
SMALL_WORDS = {
    "automotive": ["Fahrzeugkomponenten", "Automotive Components", "Zulieferteile", "Fahrzeugelektrik", "Sensortechnik",
                   "Antriebskomponenten", "Bremsentechnik", "Kfz-Komponenten", "Präzisionsmechanik"],
    "mechanical": ["Maschinenbau", "Fördertechnik", "Antriebstechnik", "Getriebebau", "Sondermaschinen"],
    "hydraulics": ["Hydraulik", "Pneumatik", "Pumpenbau", "Armaturen", "Fluidtechnik"],
    "medical": ["Medizintechnik", "Chirurgie-Instrumente", "Dentaltechnik", "Endoskopie", "Orthopädietechnik", "Medical Devices"],
}
CITIES = {
    "automotive": [("Stuttgart", "70565"), ("Esslingen am Neckar", "73730"), ("Böblingen", "71034"), ("Sindelfingen", "71063"),
                   ("Ludwigsburg", "71636"), ("Heilbronn", "74078"), ("Ulm", "89079"), ("Nürtingen", "72622"),
                   ("Göppingen", "73037"), ("Schwäbisch Gmünd", "73527"), ("Aalen", "73431"), ("Ingolstadt", "85053"),
                   ("Regensburg", "93055")],
    "mechanical": [("Reutlingen", "72770"), ("Tübingen", "72072"), ("Metzingen", "72555"), ("Balingen", "72336"),
                   ("Albstadt", "72458"), ("Rottweil", "78628"), ("Villingen-Schwenningen", "78056"), ("Karlsruhe", "76185")],
    "hydraulics": [("Freiburg im Breisgau", "79108"), ("Pforzheim", "75179"), ("Offenburg", "77656"), ("Heidenheim an der Brenz", "89522")],
    "medical": [("Tuttlingen", "78532"), ("Spaichingen", "78549"), ("Rietheim-Weilheim", "78604"), ("Wurmlingen", "78573"),
                ("Mühlheim an der Donau", "78570"), ("Trossingen", "78647")],
}
STREETS = ["Industriestraße", "Gewerbestraße", "Robert-Bosch-Straße", "Carl-Zeiss-Straße", "Daimlerstraße", "Siemensstraße",
           "Max-Eyth-Straße", "Benzstraße", "Im Gewerbegebiet", "Werkstraße", "Raiffeisenstraße", "Otto-Hahn-Straße",
           "Zeppelinstraße", "Kelterstraße", "Wiesenstraße", "Talstraße"]
used_k = {10023}


def kcode():
    while True:
        n = rng.randint(10100, 14999)
        if n not in used_k:
            used_k.add(n)
            return n


def vat_id(country):
    return {"DE": lambda: de_vat(rng), "AT": lambda: at_uid(rng), "CZ": lambda: cz_dic(rng), "CH": lambda: ch_uid(rng)}[country]()


def payer_iban(country):
    if country == "CH":
        return iban("CH", f"{rng.randint(10000, 99999)}{rng.randint(10**11, 10**12 - 1)}")
    if country == "AT":
        return iban("AT", f"{rng.randint(10000, 99999)}{rng.randint(10**10, 10**11 - 1)}")
    if country == "CZ":
        return iban("CZ", f"{rng.choice(['0100', '0300', '0800', '2010'])}{rng.randint(0, 999999):06d}{rng.randint(10**9, 10**10 - 1)}")
    return iban_de(rng)


TERMS_TXT = {(60, False): "60 Tage netto", (45, False): "45 Tage netto", (30, True): "14 Tage 2 % Skonto, 30 Tage netto",
             (30, False): "30 Tage netto"}
PO_PATS = {"C1": "LAB-{Y}-{M}", "C2": "45{R8}", "C3": "RH-AB-{y}{M}", "C4": "VM-B{R6}", "C5": "PO {R5}",
           "C6": "KM/{y}/{R4}", "C7": "DP-{R7}", "C8": "B-{y}-{R4}", "C9": "{y}{R6}", "C10": "BPA-PO-{y}-{R3}"}
SMALL_PO_PATS = ["{y}-{R5}", "BE{R6}", "{R7}", "PO-{y}{R4}", "Best. {R5}"]
PN_PATS = {"C1": "A {R3} {R3} {R2} {R2}", "C2": "HFT-{R4}-{R3}", "C3": "RH {R6}-{R2}", "C4": "VM-{R5}.{R2}",
           "C5": "AA.{R4}.{R3}", "C6": "KFT {R5}", "C7": "DTP-{R6}", "C8": "FMB {R3}.{R3}", "C9": "LEM-{R5}",
           "C10": "BPA-{R4}-{R2}"}
SMALL_PN_PATS = ["{R6}", "{R2}.{R3}.{R3}", "{A}{R5}", "{A}{A}-{R4}-{R2}", "{R3}-{R4}"]


def fill(pat, d=None):
    out = pat
    if d:
        out = out.replace("{Y}", str(d.year)).replace("{y}", f"{d.year % 100:02d}").replace("{M}", f"{d.month:02d}")
    for k, n in (("{R8}", 8), ("{R7}", 7), ("{R6}", 6), ("{R5}", 5), ("{R4}", 4), ("{R3}", 3), ("{R2}", 2)):
        while k in out:
            out = out.replace(k, str(rng.randint(10 ** (n - 1), 10 ** n - 1)), 1)
    while "{A}" in out:
        out = out.replace("{A}", rng.choice("ABCDEFGHKLMNPRSTVWZ"), 1)
    return out


CUST = {}
for (code, name, short, street, plz, city, cc, ind, share, net, sk, pay, coll, mtz, staffel, bonus, kam) in TOP:
    kamref = {"KAM_I": pref(KAM_I), "KAM_M": pref(KAM_M)}.get(kam, kam)
    CUST[code] = dict(code=code, sap=10023 if code == "C1" else kcode(), name=name, kurzname=short, strasse=street,
                      plz=plz, ort=city, land=cc, branche=ind, share=share, ziel=net, skonto=sk, pay=pay,
                      sammelrechnung=coll, mtz=mtz, staffel=staffel, bonus=bonus, kam=kamref, top=True,
                      aktiv_ab=D(2025, 7, 1) if code == "C10" else D(2019, 1, 1),
                      aktiv_bis=D(2026, 10, 9) if code == "C6" else D(2030, 1, 1),
                      po_pat=PO_PATS[code], pn_pat=PN_PATS[code],
                      sprache="Englisch" if code == "C10" else "Deutsch")
smalls = []
for ind, n, share in [("automotive", 40, .17), ("mechanical", 8, .03), ("hydraulics", 7, .02), ("medical", 20, .08)]:
    ws = [rng.lognormvariate(0, 0.9) for _ in range(n)]
    tot = sum(ws)
    for w in ws:
        city, plz = rng.choice(CITIES[ind])
        while True:
            nm = f"{rng.choice(DE_LAST)} {rng.choice(SMALL_WORDS[ind])} {rng.choices(['GmbH', 'GmbH & Co. KG', 'AG'], [75, 20, 5])[0]}"
            if nm not in [s["name"] for s in smalls]:
                break
        smalls.append(dict(name=nm, branche=ind, share=share * w / tot, ort=city, plz=plz))
smalls.sort(key=lambda s: -s["share"])
for i, s in enumerate(smalls, 11):
    code = f"C{i}"
    sk = rng.random() < 0.40
    slow = (not sk) and rng.random() < 0.08
    kam = pref(KAM_M) if s["branche"] == "medical" else ("kv07" if s["branche"] == "automotive" else pref(KAM_I))
    first = s["name"].split(" ")[0]
    short = first if rng.random() < 0.5 else " ".join(s["name"].split(" ")[:2])
    CUST[code] = dict(code=code, sap=kcode(), name=s["name"], kurzname=short,
                      strasse=f"{rng.choice(STREETS)} {rng.randint(1, 120)}", plz=s["plz"], ort=s["ort"], land="DE",
                      branche=s["branche"], share=s["share"], ziel=30 if not slow else 45, skonto=sk,
                      pay=(8, 14) if sk else ((50, 85) if slow else (18, 42)), sammelrechnung=False,
                      mtz=False, staffel=rng.random() < 0.6, bonus=None, kam=kam, top=False,
                      aktiv_ab=D(2019, 1, 1), aktiv_bis=D(2030, 1, 1), po_pat=rng.choice(SMALL_PO_PATS),
                      pn_pat=rng.choice(SMALL_PN_PATS), sprache="Deutsch")
SMALL = [c for c in CUST.values() if not c["top"]]
for c, (y, m) in zip([c for c in SMALL if c["share"] < 0.002][:3], [(2026, 2), (2026, 4), (2026, 6)]):
    c["aktiv_ab"], c["neu_2026"] = D(y, m, 1), True
for c in [c for c in SMALL if c["share"] < 0.003 and not c.get("neu_2026")][:2]:
    c["aktiv_bis"] = D(2025, 12, 31)
for c in CUST.values():
    c["steuer"] = {"DE": "Inland 19 %", "AT": "innergemeinschaftliche Lieferung", "CZ": "innergemeinschaftliche Lieferung",
                   "CH": "Ausfuhrlieferung"}[c["land"]]
    c["ust_id"] = vat_id(c["land"])
    c["domain"] = {"C10": "brno-precision.cz", "C5": "alpstein-antriebe.ch", "C7": "donautal-pumpen.at"}.get(c["code"], slug(c["name"]) + ".de")
    c["zahlungsbedingung"] = TERMS_TXT[(c["ziel"], c["skonto"])] if c["code"] != "C10" else "30 days net"
    c["pay_wd"] = rng.randint(0, 4)
    c["iban_zahler"] = payer_iban(c["land"])
    c["hubspot_id"] = rng.randint(10 ** 10, 10 ** 11 - 1)
    c["datev"], c["datev_abweichend"] = c["sap"], False
UNDER = "C11"  # its 2026 price increase reached SAP only on 1 Mar 2026
# Customers whose steel-surcharge clause is allowed (beyond C4, C7, C9): a quarter of the small ones
for c in SMALL:
    if c["branche"] in ("hydraulics", "mechanical", "medical") and rng.random() < 0.35:
        c["mtz"] = True
# Six DATEV accounts that don't follow the SAP code (opened by the tax advisor before 2025)
for c in [CUST["C8"]] + rng.sample([c for c in SMALL if c["aktiv_ab"] < START], 5):
    c["datev"], c["datev_abweichend"] = rng.randint(15000, 19999), True
# HubSpot "SAP Kundennummer" field filled for about 60% of customers
for c in CUST.values():
    c["hubspot_sap_feld"] = f"K{c['sap']}" if (c["top"] and c["code"] not in ("C5", "C10")) or (not c["top"] and rng.random() < 0.55) else ""

# ---------------------------------------------------------------- contracts
CONTRACTS = []


def add_contract(nr, typ, partner, signed, vfrom, vto, mtz="nicht geregelt", staffel=False, bonus=None, inhalt="", bezug=None):
    CONTRACTS.append(dict(vertrag_nr=nr, typ=typ, partner=partner, partner_name=(CUST.get(partner) or {}).get("name", partner),
                          unterzeichnet=signed, gueltig_ab=vfrom, gueltig_bis=vto, mtz_klausel=mtz, staffelpreise=staffel,
                          bonus_pct=bonus, bezug=bezug, inhalt=inhalt))


SC = "<500 Stk +12 %, 500–999 Stk +6 %, ab 1.000 Stk Grundpreis (je Abrufposition)"
add_contract("RV-2022-011", "Rahmenvertrag", "C1", D(2022, 1, 24), D(2022, 2, 1), D(2027, 1, 31), "ausgeschlossen", False, "2,0",
             "Sensorgehäuse; Lieferabrufe monatlich; Sammelrechnung monatlich; jährliche Preisüberprüfung; Jahresbonus 2 % ab 7 Mio. EUR Umsatz")
add_contract("RV-2022-011-N3", "Nachtrag", "C1", D(2025, 1, 27), D(2025, 2, 1), D(2027, 1, 31), inhalt="Preisanpassung +3,5 % ab 01.02.2025", bezug="RV-2022-011")
add_contract("RV-2022-011-N4", "Nachtrag", "C1", D(2026, 1, 29), D(2026, 2, 1), D(2027, 1, 31), inhalt="Preisanpassung +2,0 % ab 01.02.2026; Bestätigung Jahresbonus 2025", bezug="RV-2022-011")
add_contract("RV-2023-002", "Rahmenvertrag", "C2", D(2023, 3, 20), D(2023, 4, 1), D(2026, 3, 31), "ausgeschlossen", False, None,
             "Ventilgehäuse und Wellen; Sammelrechnung monatlich; Festpreise, jährliche Preisgespräche")
add_contract("RV-2023-002-N2", "Nachtrag", "C2", D(2025, 3, 28), D(2025, 4, 1), D(2026, 3, 31),
             inhalt="-4 % auf alle Ventilgehäuse (KV-VG) ab 01.04.2025 gegen Mengenzusage; Wellen/Bolzen unverändert", bezug="RV-2023-002")
add_contract("RV-2023-002-N3", "Nachtrag", "C2", D(2026, 3, 10), D(2026, 4, 1), D(2028, 3, 31), inhalt="Verlängerung bis 31.03.2028 zu unveränderten Preisen", bezug="RV-2023-002")
add_contract("RV-2022-019", "Rahmenvertrag", "C3", D(2022, 6, 14), D(2022, 7, 1), D(2025, 6, 30), "ausgeschlossen", False, None, "Hydraulikteile; Festpreise")
add_contract("RV-2025-007", "Rahmenvertrag", "C3", D(2025, 6, 20), D(2025, 7, 1), D(2027, 6, 30), "ausgeschlossen (§ 6)", True, None,
             f"Neuer Rahmenvertrag; Grundpreise -3 % gegenüber Vorvertrag; Staffelpreise: {SC}; Materialteuerungszuschlag ausdrücklich ausgeschlossen")
add_contract("RV-2024-003", "Rahmenvertrag", "C4", D(2023, 12, 12), D(2024, 1, 1), D(2026, 12, 31),
             "zulässig (§ 7, Basis LZ 1.4305 = 1,20 €/kg)", False, None, "Medizinische Komponenten; Voraussetzung gültiges ISO-13485-Zertifikat (QSV § 3)")
add_contract("QSV-2024-001", "Qualitätssicherungsvereinbarung", "C4", D(2023, 12, 12), D(2024, 1, 1), D(2026, 12, 31),
             inhalt="Lieferant hält ISO 13485 gültig; Ablauf ist unverzüglich zu melden")
add_contract("RV-2023-015", "Rahmenvertrag", "C5", D(2023, 9, 4), D(2023, 10, 1), D(2026, 9, 30), "ausgeschlossen", False, None, "Antriebswellen; Lieferung DAP St. Gallen; Ausfuhr")
add_contract("RV-2023-015-N1", "Nachtrag", "C5", D(2026, 9, 18), D(2026, 10, 1), D(2027, 9, 30), inhalt="Verlängerung um 12 Monate", bezug="RV-2023-015")
add_contract("RV-2024-008", "Rahmenvertrag", "C6", D(2024, 2, 1), D(2024, 3, 1), D(2027, 2, 28), "ausgeschlossen", False, None, "Fahrzeugteile")
add_contract("RV-2024-012", "Rahmenvertrag", "C7", D(2024, 5, 6), D(2024, 6, 1), D(2027, 5, 31), "zulässig (§ 8, Stahl und Edelstahl)", False, "1,5", "Pumpenteile; Jahresbonus 1,5 %")
add_contract("RV-2025-002", "Rahmenvertrag", "C8", D(2024, 12, 9), D(2025, 1, 1), D(2027, 12, 31), "ausgeschlossen", True, "1,0", f"Staffelpreise: {SC}; Jahresbonus 1 %")
add_contract("RV-2023-021", "Rahmenvertrag", "C9", D(2023, 10, 30), D(2023, 11, 1), D(2026, 10, 31), "zulässig (§ 7)", True, None, f"Staffelpreise: {SC}")
add_contract("RV-2023-021-N1", "Nachtrag", "C9", D(2026, 10, 12), D(2026, 11, 1), D(2028, 10, 31), inhalt="Verlängerung, Preise 2026 bleiben", bezug="RV-2023-021")
add_contract("RV-2025-009", "Framework agreement", "C10", D(2025, 6, 12), D(2025, 7, 1), D(2027, 6, 30), "excluded", False, None, "Sensor housings and shafts; English; intra-EU supply")
add_contract("QSV-2022-004", "Qualitätssicherungsvereinbarung", "C1", D(2022, 1, 24), D(2022, 2, 1), D(2027, 1, 31), inhalt="IATF 16949, 8D-Bearbeitung binnen 10 Arbeitstagen")
add_contract("QSV-2023-002", "Qualitätssicherungsvereinbarung", "C2", D(2023, 3, 20), D(2023, 4, 1), D(2026, 3, 31), inhalt="IATF 16949, 8D-Bearbeitung")
nrv, nqsv = 30, 10
for c in SMALL:
    if (c["staffel"] or c["mtz"]) and c["aktiv_ab"] < START and rng.random() < 0.45:
        nrv += 1
        y = rng.choice([2022, 2023, 2024])
        add_contract(f"RV-{y}-{nrv:03d}", "Rahmenvertrag", c["code"], D(y, rng.randint(1, 12), 15), D(y + 1, 1, 1), D(y + 4, 12, 31),
                     "zulässig (§ 7)" if c["mtz"] else "ausgeschlossen", c["staffel"], None,
                     (("Staffelpreise: " + SC + "; ") if c["staffel"] else "") + "jährliche Preisüberprüfung")
        c["rahmenvertrag"] = CONTRACTS[-1]["vertrag_nr"]
    if c["branche"] == "medical" and rng.random() < 0.3:
        nqsv += 1
        add_contract(f"QSV-2024-{nqsv:03d}", "Qualitätssicherungsvereinbarung", c["code"], D(2024, rng.randint(1, 12), 10),
                     D(2024, 1, 1), D(2027, 12, 31), inhalt="ISO 13485 gefordert")
for code, nr in [("C1", "RV-2022-011"), ("C2", "RV-2023-002"), ("C3", "RV-2025-007"), ("C4", "RV-2024-003"),
                 ("C5", "RV-2023-015"), ("C6", "RV-2024-008"), ("C7", "RV-2024-012"), ("C8", "RV-2025-002"),
                 ("C9", "RV-2023-021"), ("C10", "RV-2025-009")]:
    CUST[code]["rahmenvertrag"] = nr

# ---------------------------------------------------------------- items and prices
FAM = {"SG": ((4.0, 28.0), (0.03, 0.25)), "VG": ((9.0, 60.0), (0.20, 1.80)), "WB": ((1.5, 14.0), (0.02, 0.60)),
       "MT": ((9.0, 60.0), (0.01, 0.15)), "MS": ((2.0, 18.0), (0.03, 0.30))}
MATS = {"SG": [("EN AW-6082", "alu", 70), ("1.4305", "edelstahl", 30)],
        "VG": [("11SMnPb30", "stahl", 40), ("42CrMo4", "stahl", 35), ("C45", "stahl", 25)],
        "WB": [("42CrMo4", "stahl", 40), ("C45", "stahl", 35), ("1.4305", "edelstahl", 25)],
        "MT": [("1.4305", "edelstahl", 55), ("1.4404", "edelstahl", 45)], "MS": [("CuZn39Pb3", "messing", 100)]}
DESC = {"SG": ["Sensorgehäuse M12 Drucksensor", "Sensorgehäuse M18 Temperatur", "Sensorgehäuse Drehzahlsensor",
               "Sensorgehäuse Niveausensor", "Sensorgehäuse Ø22x48", "Steckergehäuse Sensor 4-polig", "Sensorhülse Abgastemperatur"],
        "VG": ["Ventilgehäuse 3/2-Wege", "Ventilgehäuse Druckbegrenzung", "Ventilgehäuse Rückschlagventil", "Ventilgehäuse NG6",
               "Ventilgehäuse NG10 Proportional", "Ventilkörper Magnetventil", "Ventilblock 2-fach"],
        "WB": ["Welle Ø{d} x {l}", "Bolzen Ø{d} x {l}", "Achse Ø{d} x {l}", "Zylinderstift Ø{d} x {l}", "Gelenkbolzen Ø{d} x {l}",
               "Antriebswelle Ø{d} x {l}"],
        "MT": ["Schaftrohr Laparoskopie-Instrument", "Gelenkteil Zange", "Klemmhülse Endoskop", "Griffstück Instrument",
               "Instrumentenspitze", "Kanülenansatz", "Adapter Trokar"],
        "MS": ["Einschraubverschraubung G1/4", "Winkelfitting 90° G3/8", "Schottverschraubung M16x1,5", "Reduzierstück G1/2-G1/4",
               "T-Stück G1/4", "Schlauchtülle Ø10"]}
MIX = {"automotive": [("SG", 60), ("VG", 25), ("WB", 15)], "hydraulics": [("VG", 50), ("WB", 30), ("MS", 20)],
       "mechanical": [("WB", 50), ("MS", 30), ("SG", 20)], "medical": [("MT", 90), ("WB", 10)]}
NITEMS = {"C1": 70, "C2": 45, "C3": 35, "C4": 40, "C5": 20, "C6": 18, "C7": 15, "C8": 15, "C9": 12, "C10": 10}
used_item = set()
ITEMS = []


def new_item(c, fam, start):
    (pa, pb), (wa, wb) = FAM[fam]
    mat, mcl, _ = rng.choices(MATS[fam], [w for *_, w in MATS[fam]])[0]
    while True:
        n = rng.randint(10000, 49999)
        if n not in used_item:
            used_item.add(n)
            break
    price = money(rng.uniform(pa, pb))
    frac = (float(price) - pa) / (pb - pa)
    weight = q3(max(wa, (wa + frac * (wb - wa)) * rng.uniform(0.7, 1.3)))
    desc = rng.choice(DESC[fam]).replace("{d}", str(rng.choice([6, 8, 10, 12, 16, 20, 25]))).replace("{l}", str(rng.randint(3, 22) * 10))
    it = dict(code=f"KV-{fam}-{n}", fam=fam, desc=desc, material=mat, mclass=mcl, gewicht=weight, p0=price,
              kosten=money(float(price) * rng.uniform(0.66, 0.84)), kunde=c["code"], kunden_nr=fill(c["pn_pat"]),
              revision=rng.choices("ABCDEF", [10, 25, 30, 20, 10, 5])[0], start=start, w=rng.lognormvariate(0, 0.8))
    ITEMS.append(it)
    return it


for c in CUST.values():
    c["items"] = []
small_total = sum(c["share"] for c in SMALL)
alloc = {c["code"]: max(2, round(370 * c["share"] / small_total)) for c in SMALL}
diff = 370 - sum(alloc.values())
alloc[SMALL[0]["code"]] += diff
NITEMS.update(alloc)
for c in CUST.values():
    n = NITEMS[c["code"]]
    for i in range(n):
        if c["code"] == "C1":
            fam = "SG"
        elif c["code"] == "C2":
            fam = "VG" if i < 25 else "WB"
        else:
            fam = rng.choices([f for f, _ in MIX[c["branche"]]], [w for _, w in MIX[c["branche"]]])[0]
        start = c["aktiv_ab"] if c["aktiv_ab"] > START else START
        if c["code"] == "C3" and i >= 29:
            start = D(2025, 7, 1)
        c["items"].append(new_item(c, fam, start))
assert len(ITEMS) == 650, len(ITEMS)
# nine new parts for existing small customers during 2026 (first-article inspection)
newp = rng.sample([it for it in ITEMS if not CUST[it["kunde"]]["top"] and CUST[it["kunde"]]["aktiv_ab"] < START
                   and CUST[it["kunde"]]["aktiv_bis"] > END], 9)
for it in newp:
    it["start"] = D(2026, rng.randint(2, 9), 1)
# Hessler complaint part: a small valve body at EUR 12.72
HC = CUST["C2"]["items"][3]
HC.update(desc="Ventilgehäuse Rückschlagventil", material="11SMnPb30", mclass="stahl", p0=Decimal("12.72"),
          gewicht=Decimal("0.320"), kosten=Decimal("9.41"), w=2.2)

SEASON_RAW = {1: .95, 2: 1.0, 3: 1.08, 4: 1.0, 5: 1.02, 6: 1.03, 7: 1.0, 8: .75, 9: 1.05, 10: 1.05, 11: 1.02, 12: .80}
SEASON = {m: v * 12 / sum(SEASON_RAW.values()) for m, v in SEASON_RAW.items()}
for c in CUST.values():
    R = c["share"] * TARGET_2025
    groups = [c["items"]]
    if c["code"] == "C2":
        groups = [([it for it in c["items"] if it["fam"] == "VG"], .55), ([it for it in c["items"] if it["fam"] == "WB"], .45)]
    elif c["code"] == "C3":
        groups = [([it for it in c["items"] if it["start"] <= START], .85), ([it for it in c["items"] if it["start"] > START], .15)]
    else:
        groups = [(c["items"], 1.0)]
    for its, gshare in groups:
        tw = sum(it["w"] for it in its)
        for it in its:
            r_item = R * gshare * it["w"] / tw
            if it["start"].year >= 2026:   # annual run-rate for parts starting in 2026
                eff = 12
            else:
                eff = sum(SEASON[m] for (y, m) in MONTHS if y == 2025 and D(y, m, 1) >= D(it["start"].year, it["start"].month, 1))
            it["q"] = r_item / eff / float(it["p0"])


def trend(c, y, m):
    if c["code"] == "C6":
        if y == 2025:
            return 0.95 if m >= 10 else 1.0
        return 0.85 if m <= 3 else (0.65 if m <= 7 else 0.5)
    if y == 2025:
        return 1.0
    return {"C1": 1.03, "C2": 1.06, "C3": 1.10, "C4": 1.04, "C5": 0.97, "C7": 1.0, "C8": 0.95, "C9": 1.02,
            "C10": 1.25}.get(c["code"], c.setdefault("_t26", rng.uniform(0.85, 1.15)))


def quiet_trend(c, y, m):
    """trend() without touching the main random sequence (trend draws from rng on every call)."""
    st = rng.getstate()
    t = trend(c, min(y, 2026), m)
    rng.setstate(st)
    return t


def round_lot(x):
    if x < 5:
        return 0
    lot = 10 if x < 200 else 50 if x < 2000 else 100 if x < 10000 else 500
    return max(lot, int(round(x / lot)) * lot)


# price periods: what the contracts say, and what SAP's special prices (OSPP) say
def periods(c, it, sap):
    p0, s = it["p0"], it["start"]
    code = c["code"]
    if code == "C1":
        return [(s, p0), (D(2025, 2, 1), p4(p0 * Decimal("1.035"))), (D(2026, 2, 1), p4(p0 * Decimal("1.035") * Decimal("1.02")))]
    if code == "C2":
        if it["fam"] != "VG":
            return [(s, p0)]
        return [(s, p0), (D(2025, 9, 15) if sap else D(2025, 4, 1), p4(p0 * Decimal("0.96")))]
    if code == "C3":
        return [(s, p0)] + ([(D(2025, 7, 1), p4(p0 * Decimal("0.97")))] if s < D(2025, 7, 1) else [])
    if code == "C10":
        return [(s, p0)]
    up = D(2026, 3, 1) if (sap and code == UNDER) else D(2026, 1, 1)
    return [(s, p0)] + ([(up, p4(p0 * Decimal("1.025")))] if s < D(2026, 1, 1) else [])


def base_at(per, d):
    b = per[0][1]
    for f, p in per:
        if f <= d:
            b = p
    return b


def tier(c, d, qty):
    if not c["staffel"] or (c["code"] == "C3" and d < D(2025, 7, 1)):
        return Decimal("1")
    return Decimal("1.12") if qty < 500 else (Decimal("1.06") if qty < 1000 else Decimal("1"))


def sap_price(c, it, d, qty):
    return p4(base_at(periods(c, it, True), d) * tier(c, d, qty))


def contract_price(c, it, d, qty):
    return p4(base_at(periods(c, it, False), d) * tier(c, d, qty))


# steel-surcharge inputs: supplier alloy surcharge (1.4305) and steel scrap/alloy surcharge, EUR/kg per month
LZ = dict(zip(MONTHS, [Decimal(x) for x in ["1.64", "1.66", "1.70", "1.68", "1.72", "1.74", "1.71", "1.69", "1.73", "1.76",
                                              "2.12", "2.15", "2.18", "2.14", "2.10", "2.08", "2.11", "2.06", "2.02", "2.05",
                                              "2.09", "2.13", "2.16"]]))
SZ = dict(zip(MONTHS, [Decimal(x) for x in ["0.11", "0.11", "0.12", "0.12", "0.13", "0.12", "0.11", "0.10", "0.10", "0.11",
                                              "0.12", "0.12", "0.13", "0.13", "0.14", "0.14", "0.13", "0.12", "0.12", "0.12",
                                              "0.13", "0.14", "0.14"]]))
MTZ_RATE = {"edelstahl": {k: p4((v - Decimal("1.20")) * Decimal("1.35")) for k, v in LZ.items()},
            "stahl": {k: p4(v * Decimal("1.30")) for k, v in SZ.items()}}

# ---------------------------------------------------------------- sales: call-offs, orders, deliveries, invoices
SOS, DELS, INVS, ABRUFE = [], [], [], []


def mk_so(c, datum, typ, lines, po=None):
    so = dict(_k=nk(), datum=datum, kunde=c["code"], typ=typ, kunden_bestellnr=po or fill(c["po_pat"], datum), lines=[])
    for i, ln in enumerate(lines, 1):
        so["lines"].append(dict(_so=so, pos=i, item=ln["item"], menge=ln["menge"], geliefert=0, preis_fix=ln.get("preis")))
    SOS.append(so)
    return so


def mk_del(c, datum, parts, kostenlos=False):
    dl = dict(_k=nk(), datum=datum, kunde=c["code"], kostenlos=kostenlos, lines=[], invoiced=False)
    for sol, q in parts:
        it = sol["item"]
        if kostenlos:
            sp, cp = ZERO, ZERO
        elif sol["preis_fix"] is not None:
            sp, cp = sol["preis_fix"], None
        else:
            sp, cp = sap_price(c, it, datum, sol["menge"]), contract_price(c, it, datum, sol["menge"])
        dl["lines"].append(dict(_del=dl, _sol=sol, item=it, menge=q, preis=sp, preis_vertrag=cp))
        sol["geliefert"] += q
    DELS.append(dl)
    return dl


def vat_rate(c):
    return VAT if c["land"] == "DE" else ZERO


TAXTXT = {"innergemeinschaftliche Lieferung": "Steuerfreie innergemeinschaftliche Lieferung (§ 4 Nr. 1b i. V. m. § 6a UStG)",
          "Ausfuhrlieferung": "Steuerfreie Ausfuhrlieferung (§ 4 Nr. 1a i. V. m. § 6 UStG)", "Inland 19 %": ""}


def totals(doc, rate):
    doc["netto"] = sum((l["betrag"] for l in doc["lines"]), ZERO)
    doc["ust_satz"] = rate
    doc["ust"] = money(doc["netto"] * rate)
    doc["brutto"] = doc["netto"] + doc["ust"]


def mk_inv(c, datum, dels):
    lines = []
    for dl in dels:
        dl["invoiced"] = True
        for l in dl["lines"]:
            it = l["item"]
            amt = money(l["menge"] * l["preis"])
            pv = l["preis_vertrag"]
            lines.append(dict(art="muster" if it["fam"] == "MU" else "teil", item=it, menge=l["menge"], preis=l["preis"],
                              betrag=amt, preis_vertrag=pv, betrag_vertrag=money(l["menge"] * pv) if pv is not None else None,
                              _dl=l, fehler=None))
    mtz_err = c["code"] == "C3" and datum >= D(2025, 10, 1)
    if c["mtz"] or mtz_err:
        for cls, lab in (("stahl", "Stahl"), ("edelstahl", "Edelstahl")):
            kg = sum((l["menge"] * l["item"]["gewicht"] for l in lines if l["art"] == "teil" and l["item"]["mclass"] == cls), ZERO)
            if kg > 0:
                rate = MTZ_RATE[cls][(datum.year, datum.month)]
                amt = money(kg * rate)
                lines.append(dict(art="mtz", item=None, mtz_klasse=lab, menge=q3(kg), preis=rate, betrag=amt,
                                  preis_vertrag=rate if c["mtz"] else ZERO, betrag_vertrag=amt if c["mtz"] else ZERO, _dl=None,
                                  fehler=None if c["mtz"] else "MTZ by contract excluded (RV-2025-007 § 6), added by SAP"))
    inv = dict(_k=nk(), tipo="RE", datum=datum, kunde=c["code"], lines=lines, dels=dels, fehler=None, bezug=None,
               grund=None, text=TAXTXT[c["steuer"]])
    totals(inv, vat_rate(c))
    inv["faellig"] = datum + TD(days=c["ziel"])
    inv["skonto_bis"] = datum + TD(days=14) if c["skonto"] else None
    INVS.append(inv)
    return inv


def mk_gu(c, datum, bezug, grund, lines, rate=None):
    gu = dict(_k=nk(), tipo="GU", datum=datum, kunde=c["code"], bezug=bezug, grund=grund, dels=[], fehler=None,
              lines=[dict(art=l.get("art", "gutschrift"), item=l.get("item"), menge=l["menge"], preis=l["preis"],
                          betrag=money(l["menge"] * l["preis"]), preis_vertrag=None, betrag_vertrag=None, _dl=None,
                          fehler=None, text=l.get("text")) for l in lines], text=TAXTXT[c["steuer"]])
    totals(gu, vat_rate(c) if rate is None else rate)
    gu["faellig"], gu["skonto_bis"] = datum, None
    INVS.append(gu)
    return gu


KDEL = {"C1": 4, "C2": 4, "C3": 3, "C4": 3, "C5": 2, "C6": 3, "C7": 2, "C8": 2, "C9": 2, "C10": 2}
TOPC = [CUST[f"C{i}"] for i in range(1, 11)]
MU_DESC = ["Sensorgehäuse Gen. 5", "Ventilgehäuse NG6 Variante B", "Antriebswelle mit Verzahnung", "Instrumentenschaft 5 mm",
           "Gehäuse Durchflusssensor", "Fitting mit Sonderdichtfläche", "Klemmhülse Ø4", "Steuerkolben"]
PROTOS = []
month_slots = {}
for idx, (y, m) in enumerate(MONTHS):
    days = bdays(y, m)
    m_end = month_end(y, m)
    for c in TOPC:
        if c["aktiv_ab"] > m_end or c["aktiv_bis"] < D(y, m, 1):
            continue
        k = KDEL[c["code"]]
        slots = days if len(days) <= k else [days[int((i + 0.5) * len(days) / k)] for i in range(k)]
        lines = []
        for it in c["items"]:
            if it["start"] > m_end or rng.random() > (0.92 if c["code"] == "C1" else 0.9):
                continue
            q = round_lot(it["q"] / 0.9 * SEASON[m] * trend(c, y, m) * rng.uniform(0.85, 1.15))
            if it is HC and (y, m) == (2025, 5):
                q = 6000
            if q:
                lines.append(dict(item=it, menge=q))
        if not lines:
            continue
        so = mk_so(c, days[0], "Lieferabruf", lines)
        # call-off schedule as sent by email (firm month plus two forecast months)
        for sol in so["lines"]:
            it = sol["item"]
            # forecasts beyond the data period (Dec 2026, Jan 2027) draw from their own generator, so the main
            # random sequence stays as it was
            fc = [round_lot(it["q"] * SEASON[add[1]] * trend(c, *add) * rng.uniform(0.9, 1.1)) if add in MONTHS else
                  round_lot(it["q"] * SEASON[add[1]] * quiet_trend(c, *add)
                            * random.Random(f"kv02-fc|{c['code']}|{it['code']}|{add}").uniform(0.9, 1.1))
                  for add in [((y * 12 + m) // 12, (y * 12 + m) % 12 + 1), ((y * 12 + m + 1) // 12, (y * 12 + m + 1) % 12 + 1)]]
            ABRUFE.append(dict(kunde=c["code"], abruf=so["kunden_bestellnr"], datum=so["datum"] - TD(days=rng.randint(6, 12)),
                               monat=f"{y}-{m:02d}", artikel=it["code"], kunden_teilenr=it["kunden_nr"], revision=it["revision"],
                               menge_fest=sol["menge"], prognose_folgemonat=fc[0], prognose_monat_2=fc[1]))
        plan = {d: [] for d in slots}
        for sol in so["lines"]:
            q = sol["menge"]
            if len(slots) >= 2 and q >= 1500 and (rng.random() < 0.6 or sol["item"] is HC):
                q1 = round_lot(q / 2)
                if 0 < q1 < q:
                    a, b = sorted(rng.sample(slots, 2))
                    plan[a].append((sol, q1))
                    plan[b].append((sol, q - q1))
                    continue
            plan[rng.choice(slots)].append((sol, q))
        for d in slots:
            if plan[d] and d <= END and d <= c["aktiv_bis"]:
                dl = mk_del(c, d, plan[d])
                if not c["sammelrechnung"]:
                    mk_inv(c, d, [dl])
    for c in SMALL:
        if c["aktiv_ab"] > m_end or c["aktiv_bis"] < D(y, m, 1):
            continue
        if "_cyc" not in c:
            c["_cyc"] = rng.choices([1, 2, 3], [35, 40, 25])[0]
            c["_off"] = rng.randint(0, c["_cyc"] - 1)
        if (idx - c["_off"]) % c["_cyc"]:
            continue
        od = rng.choice(days[: max(1, len(days) * 2 // 3)])
        if od < c["aktiv_ab"]:
            continue
        lines = []
        for it in c["items"]:
            if it["start"] <= m_end and rng.random() < 0.8:
                q = round_lot(it["q"] / 0.8 * SEASON[m] * trend(c, y, m) * c["_cyc"] * rng.uniform(0.8, 1.2))
                if q:
                    lines.append(dict(item=it, menge=q))
        if not lines:
            act = [it for it in c["items"] if it["start"] <= m_end]
            if not act:
                continue
            it = rng.choice(act)
            lines = [dict(item=it, menge=max(10, round_lot(it["q"] * c["_cyc"])))]
        so = mk_so(c, od, "Bestellung", lines)
        d1 = add_bd(od, rng.randint(5, 15))
        if d1 > END or d1 > c["aktiv_bis"]:
            continue
        if rng.random() < 0.15:
            first = [(sol, round_lot(sol["menge"] * 0.6)) for sol in so["lines"]]
            first = [(s_, q) for s_, q in first if 0 < q < s_["menge"]]
            if first:
                dl = mk_del(c, d1, first)
                mk_inv(c, d1, [dl])
                d2 = add_bd(d1, rng.randint(5, 10))
                rest = [(s_, s_["menge"] - s_["geliefert"]) for s_ in so["lines"] if s_["menge"] > s_["geliefert"]]
                if d2 <= END and rest:
                    dl = mk_del(c, d2, rest)
                    mk_inv(c, d2, [dl])
                continue
        dl = mk_del(c, d1, [(sol, sol["menge"]) for sol in so["lines"]])
        mk_inv(c, d1, [dl])
    # prototypes / first samples, quoted one by one
    for _ in range(rng.choice([2, 3, 3, 4])):
        pool = [c for c in CUST.values() if c["aktiv_ab"] <= D(y, m, 1) and c["aktiv_bis"] >= m_end
                and not (c["code"] == "C6" and y == 2026 and m >= 5)]
        c = rng.choice(pool)
        od = rng.choice(days)
        fam = rng.choice(["SG", "VG", "WB", "MT", "MS"])
        mu = dict(code=f"KV-MU-{rng.randint(50000, 59999)}", fam="MU", desc=f"Musterteil {rng.choice(MU_DESC)}",
                  material=rng.choice(MATS[fam])[0], mclass="muster", gewicht=Decimal("0.1"), kunden_nr=fill(c["pn_pat"]),
                  revision="A", kunde=c["code"])
        price = money(rng.uniform(35, 480))
        so = mk_so(c, od, "Musterbestellung", [dict(item=mu, menge=rng.choice([5, 10, 10, 20, 25, 50]), preis=price)])
        PROTOS.append(so)
        d1 = add_bd(od, rng.randint(15, 30))
        if d1 <= END:
            dl = mk_del(c, d1, [(so["lines"][0], so["lines"][0]["menge"])])
            mk_inv(c, d1, [dl])

# monthly collective invoices (Brennwald, Hessler, Rheintal)
for c in TOPC:
    if not c["sammelrechnung"]:
        continue
    for (y, m) in MONTHS:
        dls = [dl for dl in DELS if dl["kunde"] == c["code"] and not dl["invoiced"] and not dl["kostenlos"]
               and (dl["datum"].year, dl["datum"].month) == (y, m) and dl["lines"][0]["item"]["fam"] != "MU"]
        if dls:
            mk_inv(c, bdays(y, m)[-1], sorted(dls, key=lambda x: x["datum"]))
assert all(dl["invoiced"] for dl in DELS if not dl["kostenlos"])

# ---------------------------------------------------------------- complaints (8D), shortages, rebates, VAT mistake
COMPL = []
DEFECTS = ["Grat an Querbohrung", "Maß außerhalb Toleranz", "Oberflächenfehler/Kratzer", "Gewinde nicht lehrenhaltig",
           "Falsche Zeichnungsrevision geliefert", "Korrosion durch beschädigte Verpackung", "Härte außerhalb Spezifikation",
           "Restschmutz über Grenzwert (Sauberkeit)"]


def find_line(inv, it):
    return next(l for l in inv["lines"] if l["art"] == "teil" and l["item"] is it)


# Hessler, May 2025: burrs on valve bodies, 1,840 parts scrapped, credit note in July
h_del = next(dl for dl in DELS if dl["kunde"] == "C2" and dl["datum"].month == 5 and dl["datum"].year == 2025
             and any(l["item"] is HC and l["menge"] >= 1840 for l in dl["lines"]))
h_inv = next(i for i in INVS if i["tipo"] == "RE" and h_del in i["dels"])
h_line = next(l for l in h_del["lines"] if l["item"] is HC)
gu_h = mk_gu(CUST["C2"], D(2025, 7, 15), h_inv, "Reklamation 8D-2025-007",
             [dict(item=HC, menge=1840, preis=h_line["preis"], text=f"Gutschrift Reklamation 8D-2025-007: 1.840 Stk {HC['kunden_nr']} verschrottet")])
COMPL.append(dict(nr="8D-2025-007", kunde="C2", datum=D(2025, 5, 12), artikel=HC["code"], kunden_teilenr=HC["kunden_nr"],
                  lieferschein=h_del, fehler="Grat an Querbohrung (Charge aus KW 19)", menge_betroffen=1840,
                  ergebnis="Gutschrift", gutschrift=gu_h, ersatz=None, abgeschlossen=D(2025, 6, 27), bearbeiter="kv10"))
pool = [i for i in INVS if i["tipo"] == "RE" and D(2025, 2, 1) <= i["datum"] <= D(2026, 10, 15)
        and not (i["kunde"] == "C6" and i["datum"] >= D(2026, 4, 1)) and any(l["art"] == "teil" for l in i["lines"])]
outcomes = ["Gutschrift"] * 15 + ["Ersatzlieferung"] * 8 + ["abgelehnt"] * 6
rng.shuffle(outcomes)
cn = 7
for res in outcomes:
    inv = rng.choice(pool)
    l = rng.choice([x for x in inv["lines"] if x["art"] == "teil"])
    dl = l["_dl"]["_del"]
    c = CUST[inv["kunde"]]
    cdate = next_bd(dl["datum"] + TD(days=rng.randint(3, 25)), H)
    cn += 1
    nr = f"8D-{cdate.year}-{cn:03d}" if cdate.year == 2025 else f"8D-{cdate.year}-{cn:03d}"
    qty = max(10, int(l["menge"] * rng.uniform(0.04, 0.3)) // 10 * 10)
    closed = cdate + TD(days=rng.randint(18, 55))
    rec = dict(nr=nr, kunde=c["code"], datum=cdate, artikel=l["item"]["code"], kunden_teilenr=l["item"]["kunden_nr"],
               lieferschein=dl, fehler=rng.choice(DEFECTS), menge_betroffen=qty, ergebnis=res, gutschrift=None, ersatz=None,
               abgeschlossen=closed if closed <= END else None, bearbeiter=rng.choice(["kv10", pref(REKL)]))
    if res == "Gutschrift" and closed <= END:
        rec["gutschrift"] = mk_gu(c, next_bd(closed, H), inv, f"Reklamation {nr}",
                                  [dict(item=l["item"], menge=qty, preis=l["preis"], text=f"Gutschrift Reklamation {nr}")])
    elif res == "Ersatzlieferung":
        d2 = add_bd(cdate, rng.randint(5, 12))
        if d2 <= END:
            so = mk_so(c, cdate, "Kostenlose Ersatzlieferung", [dict(item=l["item"], menge=qty, preis=ZERO)], po=f"Reklamation {nr}")
            rec["ersatz"] = mk_del(c, d2, [(so["lines"][0], qty)], kostenlos=True)
    COMPL.append(rec)
# renumber complaints in date order
COMPL.sort(key=lambda r: r["datum"])
seq = {}
for r in COMPL:
    if r["nr"] == "8D-2025-007":
        continue
    y = r["datum"].year
    seq[y] = seq.get(y, 0) + 1
    n = seq[y] + (1 if y == 2025 and seq[y] >= 7 else 0)
    old = r["nr"]
    r["nr"] = f"8D-{y}-{n:03d}"
    if r["gutschrift"]:
        r["gutschrift"]["grund"] = f"Reklamation {r['nr']}"
        r["gutschrift"]["lines"][0]["text"] = f"Gutschrift Reklamation {r['nr']}"
    if r["ersatz"]:
        r["ersatz"]["lines"][0]["_sol"]["_so"]["kunden_bestellnr"] = f"Reklamation {r['nr']}"
assert len({r["nr"] for r in COMPL}) == len(COMPL) == 30

# shortages found at the customer's goods receipt (Fehlmengen)
for _ in range(15):
    inv = rng.choice([i for i in pool if i["kunde"] in ("C1", "C2", "C4", "C5", "C8", "C9") or rng.random() < 0.3])
    l = rng.choice([x for x in inv["lines"] if x["art"] == "teil"])
    miss = max(10, int(l["menge"] * rng.uniform(0.01, 0.03)) // 10 * 10)
    dl = l["_dl"]["_del"]
    mk_gu(CUST[inv["kunde"]], max(next_bd(dl["datum"] + TD(days=rng.randint(6, 20)), H), next_bd(inv["datum"] + TD(days=3), H)), inv, "Fehlmenge",
          [dict(item=l["item"], menge=miss, preis=l["preis"], text="Gutschrift Fehlmenge lt. Wareneingangsprotokoll des Kunden")])


def net_rev(code, year, products_only=True):
    tot = ZERO
    for i in INVS:
        if i["kunde"] != code or i["datum"].year != year:
            continue
        s = sum((l["betrag"] for l in i["lines"] if (l["art"] == "teil" or not products_only)), ZERO) if i["tipo"] == "RE" else -i["netto"]
        tot += s
    return tot


for code, pct, d in [("C1", Decimal("0.02"), D(2026, 2, 12)), ("C8", Decimal("0.01"), D(2026, 2, 20)), ("C7", Decimal("0.015"), D(2026, 3, 5))]:
    base = net_rev(code, 2025)
    mk_gu(CUST[code], d, None, "Jahresbonus 2025",
          [dict(art="bonus", menge=1, preis=money(base * pct),
                text=f"Jahresbonus 2025 lt. {CUST[code]['rahmenvertrag']}: {pct * 100:.1f} % auf Nettoumsatz 2025 EUR {base:,.2f}")])

# Brno: the first invoice went out with German VAT (VAT ID missing in SAP): cancelled and reissued
c10 = CUST["C10"]
first10 = min((i for i in INVS if i["kunde"] == "C10" and i["tipo"] == "RE"), key=lambda i: (i["datum"], i["_k"]))
totals(first10, VAT)
first10["fehler"] = "German VAT charged to an EU customer (VAT ID missing in SAP master data)"
first10["text"] = ""
sd = add_bd(first10["datum"], 6, H)
storno = mk_gu(c10, sd, first10, "Storno", [dict(item=l["item"], menge=l["menge"], preis=l["preis"], art="storno",
                                                  text="Storno der Rechnung wegen falscher Umsatzsteuer") for l in first10["lines"]], rate=VAT)
reissue = mk_inv(c10, sd, first10["dels"])
reissue["bezug"] = first10
reissue["grund"] = "Neuausstellung ohne USt (innergemeinschaftliche Lieferung)"
first10["storniert"] = storno

# ---------------------------------------------------------------- numbering and formats
SERIES = {"AU": 1, "LS": 2, "RE": 3, "GU": 4, "BE": 5, "WE": 6, "ER": 7}


def number(docs, series):
    cnt = {}
    for d in sorted(docs, key=lambda x: (x["datum"], x["_k"])):
        y = d["datum"].year
        cnt[y] = cnt.get(y, 0) + 1
        d["num"] = f"{y % 100}{SERIES[series]}{cnt[y]:04d}"


number(SOS, "AU")
number(DELS, "LS")
number([i for i in INVS if i["tipo"] == "RE"], "RE")
number([i for i in INVS if i["tipo"] == "GU"], "GU")
rev25 = {c: net_rev(c, 2025, False) for c in CUST}
TOP12 = [c for c, _ in sorted(rev25.items(), key=lambda x: -x[1])[:12]]
for c in CUST.values():
    c["zugferd_ab"] = D(2026, 7, 1) if c["code"] in TOP12 else None
for i in INVS:
    c = CUST[i["kunde"]]
    i["format"] = "ZUGFeRD 2.3 (E-Mail)" if c["zugferd_ab"] and i["datum"] >= c["zugferd_ab"] else "PDF (E-Mail)"
for so in SOS:
    for sol in so["lines"]:
        sol["status"] = "geliefert" if sol["geliefert"] >= sol["menge"] else (
            "storniert (Insolvenz Kunde)" if so["kunde"] == "C6" and so["datum"] >= D(2026, 10, 1) else
            ("teilgeliefert" if sol["geliefert"] else "offen"))

# ---------------------------------------------------------------- customer payments
PAY_IN, APL_IN = [], []
KORN_STOP = D(2026, 8, 15)
for c in CUST.values():
    invs = sorted([i for i in INVS if i["kunde"] == c["code"] and i["tipo"] == "RE" and not i.get("storniert")],
                  key=lambda i: (i["datum"], i["_k"]))
    gus = sorted([g for g in INVS if g["kunde"] == c["code"] and g["tipo"] == "GU" and g["grund"] != "Storno"],
                 key=lambda g: (g["datum"], g["_k"]))
    groups = {}
    for inv in invs:
        lo, hi = c["pay"]
        if c["code"] == "C6" and inv["datum"].year == 2026:
            lo, hi = 45, 60
        t = inv["datum"] + TD(days=rng.randint(lo, hi))
        if c["skonto"]:
            t -= TD(days=(t.weekday() - c["pay_wd"]) % 7)
            t = max(t, inv["datum"] + TD(days=2))
        else:
            t = next_weekday(t, c["pay_wd"])
        t = next_bd(t, H)
        if t > END or (c["code"] == "C6" and t >= KORN_STOP):
            continue
        groups.setdefault(t, []).append(inv)
    pending = list(gus)
    for t in sorted(groups):
        apl, total = [], ZERO
        for inv in groups[t]:
            sk = money(inv["brutto"] * Decimal("0.02")) if c["skonto"] and (t - inv["datum"]).days <= 14 else ZERO
            apl.append((inv, inv["brutto"] - sk, sk))
            total += inv["brutto"] - sk
        for g in list(pending):
            if g["datum"] + TD(days=3) <= t and total - g["brutto"] > 0:
                apl.append((g, -g["brutto"], ZERO))
                total -= g["brutto"]
                pending.remove(g)
        pay = dict(_k=nk(), datum=t, kunde=c["code"], betrag=total, zahler=c["name"].upper(), zahler_iban=fmt_iban(c["iban_zahler"]),
                   apl=apl, avis=c["code"] in ("C1", "C2", "C3", "C5", "C7"))
        refs = " ".join(("RE " if a[0]["tipo"] == "RE" else "ABZGL GU ") + a[0]["num"] for a in apl)
        pay["verwendungszweck"] = (refs if len(refs) < 120 else f"ZAHLUNGSAVIS {t:%d%m%Y} {len(apl)} BELEGE")
        PAY_IN.append(pay)
PAY_IN.sort(key=lambda p: (p["datum"], p["_k"]))
seq = {}
for p in PAY_IN:
    seq[p["datum"].year] = seq.get(p["datum"].year, 0) + 1
    p["nr"] = f"ZE-{p['datum'].year % 100}-{seq[p['datum'].year]:04d}"
    for doc, amt, sk in p["apl"]:
        APL_IN.append(dict(zahlung=p["nr"], datum=p["datum"], kunde=p["kunde"], beleg=doc["num"], belegart=doc["tipo"],
                           betrag=amt, skonto=sk))
applied, skonto_in = {}, {}
for a in APL_IN:
    applied[a["beleg"]] = applied.get(a["beleg"], ZERO) + a["betrag"]
    skonto_in[a["beleg"]] = skonto_in.get(a["beleg"], ZERO) + a["skonto"]
for i in INVS:
    if i["tipo"] == "RE":
        if i.get("storniert"):
            i["bezahlt"], i["skonto"], i["offen"], i["status"] = ZERO, ZERO, ZERO, "storniert"
            continue
        i["bezahlt"] = applied.get(i["num"], ZERO)
        i["skonto"] = skonto_in.get(i["num"], ZERO)
        i["offen"] = i["brutto"] - i["bezahlt"] - i["skonto"]
        i["status"] = "bezahlt" if i["offen"] == 0 else ("überfällig" if i["faellig"] < END else "offen")
        assert i["offen"] in (ZERO, i["brutto"]), i["num"]
    else:
        if i["grund"] == "Storno":
            i["bezahlt"], i["skonto"], i["offen"], i["status"] = ZERO, ZERO, ZERO, "mit stornierter Rechnung verrechnet"
            continue
        i["bezahlt"] = -applied.get(i["num"], ZERO)
        i["skonto"] = ZERO
        i["offen"] = i["brutto"] - i["bezahlt"]
        i["status"] = "verrechnet" if i["offen"] == 0 else "offen (noch nicht verrechnet)"

# ---------------------------------------------------------------- suppliers
SUP = []
used_l = set()


def lcode():
    while True:
        n = rng.randint(70010, 79999)
        if n not in used_l:
            used_l.add(n)
            return n


FMT_P = {"rohmaterial": [60, 30, 10, 0], "prozesse": [60, 30, 10, 0], "werkzeuge": [50, 30, 20, 0],
         "instandhaltung": [40, 30, 25, 5], "logistik": [60, 30, 10, 0], "dienstleistung": [45, 20, 25, 10]}
INVPATS = ["RE-{Y}-{N5}", "{y}{N6}", "R{N7}", "{Y}/{N4}", "VR{y}-{N4}", "{N8}", "{y}-{N5}"]


def add_sup(name, grp, city, plz, cc="DE", key=None, ziel=30, skonto=False, lastschrift=False, po=False, sammel=False):
    s = dict(code=f"S{len(SUP) + 1:03d}", sap=lcode(), name=name, gruppe=grp, ort=city, plz=plz, land=cc,
             ust_id=vat_id(cc) if cc in ("DE", "AT") else ("IT" + str(rng.randint(10**10, 10**11 - 1)) if cc == "IT" else ch_uid(rng)),
             domain=slug(name) + {"DE": ".de", "AT": ".at", "IT": ".it", "CH": ".ch"}[cc], key=key, ziel=ziel,
             skonto=skonto, lastschrift=lastschrift, po=po, sammel=sammel,
             format=("PDF (E-Mail)" if cc != "DE" else rng.choices(["XRechnung", "ZUGFeRD", "PDF (E-Mail)", "Papier (Scan)"], FMT_P[grp])[0]),
             nennt_bestellnr=(rng.random() < 0.88) if po else False, inv_pat=rng.choice(INVPATS), inv_seq=rng.randint(1000, 90000))
    if cc == "DE":
        s["iban"] = iban_de(rng)
    elif cc == "AT":
        s["iban"] = iban("AT", f"{rng.randint(10000, 99999)}{rng.randint(10**10, 10**11 - 1)}")
    elif cc == "IT":
        s["iban"] = iban("IT", f"X{rng.randint(1000, 9999):05d}{rng.randint(10000, 99999)}{rng.randint(10**11, 10**12 - 1)}")
    else:
        s["iban"] = iban("CH", f"{rng.randint(10000, 99999)}{rng.randint(10**11, 10**12 - 1)}")
    s["datev"] = s["sap"]
    SUP.append(s)
    return s


PLACES = ["Alb", "Neckar", "Echaz", "Erms", "Fils", "Rems", "Kocher", "Jagst", "Murr", "Enz", "Nagold", "Steinlach",
          "Lauter", "Blau", "Brenz", "Starzel", "Eyach", "Glems"]
S = {}
S["stahl1"] = add_sup("Stahlkontor Süd GmbH", "rohmaterial", "Esslingen am Neckar", "73730", key="stahl1", skonto=True, po=True)
S["stahl1"]["domain"] = "stahlkontor-sued.de"
S["stahl2"] = add_sup("Blankstahl Remstal GmbH", "rohmaterial", "Waiblingen", "71332", key="stahl2", skonto=True, po=True)
S["edel"] = add_sup("Edelstahl Brehm GmbH", "rohmaterial", "Hagen", "58099", key="edel", skonto=True, po=True)
S["alu"] = add_sup("Alu-Profil Westerwald GmbH", "rohmaterial", "Montabaur", "56410", key="alu", skonto=True, po=True)
S["mess"] = add_sup("Messing-Halbzeug Jagst GmbH", "rohmaterial", "Crailsheim", "74564", key="mess", skonto=True, po=True)
S["kunst"] = add_sup("Kunststoff-Halbzeuge Fils GmbH", "rohmaterial", "Göppingen", "73037", key="kunst", po=True)
S["rohr"] = add_sup("Präzisrohr Kocher GmbH", "rohmaterial", "Schwäbisch Hall", "74523", key="rohr", po=True)
S["titan"] = add_sup("Sondermetalle Alb GmbH", "rohmaterial", "Albstadt", "72458", key="titan", po=True)
S["haert"] = add_sup("Härterei Kocher GmbH", "prozesse", "Künzelsau", "74653", key="haert", skonto=True, po=True, sammel=True)
S["galv"] = add_sup("Galvanotechnik Murrtal GmbH", "prozesse", "Backnang", "71522", key="galv", skonto=True, po=True, sammel=True)
S["schleif"] = add_sup("Schleiferei Fils GmbH", "prozesse", "Eislingen/Fils", "73054", key="schleif", po=True, sammel=True)
S["gleit"] = add_sup("Gleitschliff Ermstal GmbH", "prozesse", "Metzingen", "72555", key="gleit", po=True, sammel=True)
S["passiv"] = add_sup("Passivierung Alb GmbH", "prozesse", "Balingen", "72336", key="passiv", po=True)
S["laser"] = add_sup("Laserbeschriftung Echaz GmbH", "prozesse", "Pfullingen", "72793", key="laser", po=True)
for w in ["Oberflächentechnik", "Lohnfertigung", "Drahterodieren", "Strahltechnik", "Brünierungen", "Lohnhärterei"]:
    add_sup(f"{w} {rng.choice(DE_LAST)} GmbH", "prozesse", *rng.choice(CITIES["mechanical"]), po=True, key="proc_misc")
S["lenz"] = add_sup("Präzisionswerkzeuge Lenz GmbH", "werkzeuge", "Nürtingen", "72622", key="lenz", skonto=True, po=True, sammel=True)
S["kss"] = add_sup("Kühlschmierstoffe Neckar GmbH", "werkzeuge", "Plochingen", "73207", key="tool", po=True)
S["mess_t"] = add_sup("Messtechnik Albrecht GmbH", "werkzeuge", "Tübingen", "72072", key="tool", po=True)
TOOLW = ["Werkzeughandel", "Spanntechnik", "Industriebedarf", "Schleifmittel", "Arbeitsschutz", "Zerspanungswerkzeuge",
         "Hartmetall", "Präzisionsbohrer", "Schraubtechnik", "Betriebsausstattung", "Reinigungstechnik", "Gewindewerkzeuge",
         "Messmittel", "Druckluftzubehör", "Lagertechnik", "Schmierstoffe", "Prüfmittel", "Normteile", "Spannmittel"]
for i, w in enumerate(TOOLW):
    add_sup(f"{w} {rng.choice(DE_LAST)} GmbH", "werkzeuge", *rng.choice(CITIES["automotive"] + CITIES["mechanical"]),
            po=True, sammel=i < 4, key="tool")
add_sup("Utensileria Brambilla S.r.l.", "werkzeuge", "Lecco", "23900", cc="IT", po=True, key="tool")
add_sup("Präzisionsbohrer Wels GmbH", "werkzeuge", "Wels", "4600", cc="AT", po=True, key="tool")
add_sup("Wendeplatten Rauch GmbH", "werkzeuge", "Schorndorf", "73614", po=True, key="tool")
S["cnc"] = add_sup("CNC-Service Hohenlohe GmbH", "instandhaltung", "Öhringen", "74613", key="maint", ziel=14, po=True)
for w in ["Spindelservice", "Kompressoren-Service", "Kranprüfung", "Elektrotechnik", "Hydraulikservice", "Maschinenumzüge",
          "Werkzeugmaschinen-Ersatzteile", "Absaugtechnik", "Steuerungstechnik", "Industrieservice", "Kältetechnik", "Torservice",
          "Schweißtechnik"]:
    add_sup(f"{w} {rng.choice(DE_LAST)} GmbH", "instandhaltung", *rng.choice(CITIES["mechanical"]), ziel=14, po=True, key="maint")
add_sup("Drehautomaten-Service Jura AG", "instandhaltung", "Biel/Bienne", "2502", cc="CH", ziel=30, po=True, key="maint")
S["ammer"] = add_sup("Spedition Ammertal GmbH", "logistik", "Ammerbuch", "72119", key="ammer")
S["sped2"] = add_sup(f"Spedition {rng.choice(DE_LAST)} GmbH", "logistik", "Kornwestheim", "70806", key="log")
S["kurier"] = add_sup("Albkurier GmbH", "logistik", "Reutlingen", "72764", key="log")
S["verp"] = add_sup("Verpackungsmittel Neckar-Alb GmbH", "logistik", "Metzingen", "72555", key="log")
S["klt"] = add_sup("Behälterlogistik Fils GmbH", "logistik", "Göppingen", "73037", key="log")
S["luft"] = add_sup(f"Luftfracht {rng.choice(DE_LAST)} GmbH", "logistik", "Filderstadt", "70794", key="log")
SERV = [  # key, name, monthly/quarterly/annual pattern handled below
    ("strom", "Achalm Energie GmbH", True), ("gas", "Erdgas Neckar-Alb GmbH", True),
    ("wasser", "Zweckverband Wasserversorgung Echaz", True), ("sap", "Neckar ERP Consulting GmbH", False),
    ("stb", "Steuerberatung Rapp & Partner mbB", False), ("reinig", f"Gebäudereinigung {rng.choice(DE_LAST)} GmbH", False),
    ("kantine", f"Betriebsrestaurant {rng.choice(DE_LAST)} GmbH", False), ("kleidung", "Berufskleidung Neckar GmbH", True),
    ("recycl", "Metallrecycling Steinlach GmbH", False), ("entsorg", "Entsorgung Echaz-Alb GmbH", False),
    ("wach", f"Wachdienst {rng.choice(DE_LAST)} GmbH", False), ("zeitarb", "Zeitarbeit Neckar-Alb GmbH", False),
    ("it", f"IT-Systemhaus {rng.choice(DE_LAST)} GmbH", False), ("tel", "AlbNet Kommunikation GmbH", True),
    ("vers", f"Versicherungsmakler {rng.choice(DE_LAST)} & Partner GmbH", False),
    ("ra", f"Rechtsanwälte {rng.choice(DE_LAST)} & {rng.choice(DE_LAST)} PartG mbB", False),
    ("dguv", f"Prüfdienst {rng.choice(DE_LAST)} GmbH", False), ("kalib", "Kalibrierlabor Neckar GmbH", False),
    ("cert", "CertAlb Zertifizierung GmbH", False), ("arbmed", "Arbeitsmedizin Reutlingen GmbH", False),
]
for key, name, ls in SERV:
    S[key] = add_sup(name, "dienstleistung", *rng.choice(CITIES["mechanical"][:3]), key=key, ziel=14, lastschrift=ls)
S["recycl"]["gutschriftsverfahren"] = True
OCC = ["Bürobedarf", "Druckerei", "Messebau", "Gartenpflege", "Werbetechnik", "Seminare", "Personalberatung",
       "Elektroinstallation", "Sanitär und Heizung", "Dachdeckerei", "Malerbetrieb", "Schlüsseldienst", "Getränkehandel",
       "Fotostudio", "Übersetzungsbüro", "Arbeitsschutzberatung", "Brandschutz", "Aufzugsservice", "Fahrzeugpflege",
       "Autohaus", "Reisebüro", "Hotel", "Datenschutzberatung", "Kopiersysteme", "Klimatechnik", "Laborbedarf",
       "Getränkeautomaten", "Erste-Hilfe-Ausbildung", "Staplerschulung", "Catering", "Eventservice", "Floristik",
       "Kfz-Werkstatt", "Containerdienst", "Schädlingsbekämpfung", "Glasreinigung", "Fensterbau", "Bodenbeläge",
       "Steuerungsprogrammierung", "Technische Dokumentation", "Rechenzentrum", "Netzwerktechnik", "Akustikbau",
       "Industriereinigung", "Messgeräteverleih", "Zertifizierungsberatung", "Unternehmensberatung", "Personaldienstleistung",
       "Schulungszentrum", "Werkzeugschleiferei", "Wasseraufbereitung", "Lüftungstechnik", "Gerüstbau", "Möbelhandel"]
for w in OCC:
    add_sup(f"{w} {rng.choice(DE_LAST)}" + rng.choice([" GmbH", " GmbH & Co. KG", " e.K."]), "dienstleistung",
            *rng.choice(CITIES["mechanical"] + CITIES["automotive"]), key="occ", ziel=14)
assert 135 <= len(SUP) <= 145, len(SUP)
AMMER_NEW_IBAN = iban_de(rng)
FRAUD_IBAN = iban_de(rng)

# ---------------------------------------------------------------- purchasing: orders, receipts, supplier invoices
POS, GRS, SINV = [], [], []
YIELD = {"stahl": 0.62, "edelstahl": 0.58, "alu": 0.55, "messing": 0.60}
KG, PCS = {}, {}
for dl in DELS:
    ym = (dl["datum"].year, dl["datum"].month)
    for l in dl["lines"]:
        it = l["item"]
        if it["fam"] == "MU":
            continue
        KG.setdefault(ym, {}).setdefault(it["mclass"], ZERO)
        KG[ym][it["mclass"]] += l["menge"] * it["gewicht"]
        key = (it["fam"], it["material"])
        PCS.setdefault(ym, {}).setdefault(key, 0)
        PCS[ym][key] += l["menge"]


def mk_po(s, datum, lines):
    po = dict(_k=nk(), datum=datum, lief=s["code"], lines=[], sup=s)
    for i, (desc, unit, qty, price) in enumerate(lines, 1):
        po["lines"].append(dict(_po=po, pos=i, text=desc, einheit=unit, menge=qty, preis=p4(price), erhalten=ZERO))
    POS.append(po)
    return po


def receive(po, lead):
    for pl in po["lines"]:
        q = pl["menge"]
        if rng.random() < 0.02:
            q = q3(q * Decimal("0.9")) if pl["einheit"] == "kg" else (q * 9) // 10
        if rng.random() < 0.12 and q > 1:
            q1 = q3(q * Decimal("0.6")) if pl["einheit"] == "kg" else max(1, (q * 6) // 10)
            parts = [(add_bd(po["datum"], lead, H), q1), (add_bd(po["datum"], lead + rng.randint(3, 8), H), q - q1)]
        else:
            parts = [(add_bd(po["datum"], lead, H), q)]
        for d, qq in parts:
            if d > END:
                continue
            d = next_bd(d, HK)
            gr = next((g for g in GRS if g["_po"] is po and g["datum"] == d), None)
            if gr is None:
                gr = dict(_k=nk(), datum=d, lief=po["lief"], _po=po, lines=[])
                GRS.append(gr)
            gr["lines"].append(dict(_pl=pl, menge=qq))
            pl["erhalten"] += qq


RAWART = {"stahl1": [("Blankstahl 11SMnPb30 Ø{d} h9", "1.38"), ("Vergütungsstahl 42CrMo4+QT Ø{d}", "1.52"), ("C45 Ø{d} gezogen", "1.36")],
          "stahl2": [("Blankstahl 11SMnPb30 Ø{d} h9", "1.42"), ("C45 Ø{d} gezogen", "1.40")],
          "edel": [("Edelstahl 1.4305 Ø{d} h9", "2.95"), ("Edelstahl 1.4404 Ø{d} h9", "3.25")],
          "alu": [("EN AW-6082 T6 Ø{d}", "4.05"), ("EN AW-6082 T6 Flachprofil 40x{d}", "4.18")],
          "mess": [("CuZn39Pb3 Ø{d}", "6.85")]}
RAW_SPLIT = [("stahl", "stahl1", .7, 5), ("stahl", "stahl2", .3, 2), ("edelstahl", "edel", 1, 4), ("alu", "alu", 1, 4), ("messing", "mess", 1, 2)]
TOOLART = [("Wendeschneidplatte CNMG 120408", "Stk", 6, 14, 20, 200), ("VHM-Fräser Ø{d} Z4", "Stk", 38, 120, 2, 20),
           ("Bohrer HSS-E Ø{d}", "Stk", 6, 28, 10, 100), ("Gewindebohrer M{d}", "Stk", 12, 45, 5, 50),
           ("Spannzange ER32 Ø{d}", "Stk", 18, 40, 2, 20), ("Schleifscheibe Ø200", "Stk", 35, 90, 2, 10),
           ("Messschieber digital 150 mm", "Stk", 60, 140, 1, 4), ("Gewindelehrring M{d}", "Stk", 70, 190, 1, 4),
           ("Schutzhandschuhe Schnittschutz", "Paar", 3, 7, 50, 300), ("Hydrauliköl HLP 46, 208 l", "Fass", 520, 690, 1, 3),
           ("Reinigungsmittel Industrie 25 l", "Kanister", 48, 95, 2, 10), ("Normteile Sortiment", "Pos", 40, 380, 1, 3)]


def raw_price(key, base, y, m):
    drift = 1 + (0.02 if y == 2026 else 0) + rng.uniform(-0.015, 0.015)
    return Decimal(base) * Decimal(str(drift))


for (y, m) in MONTHS:
    days = bdays(y, m, H)
    kg = KG.get((y, m), {})
    for cls, key, share, n in RAW_SPLIT:
        need = float(kg.get(cls, 0)) / YIELD[cls] * share
        if need <= 0:
            continue
        s = S[key]
        for d in sorted(rng.sample(days, min(n, len(days)))):
            art, base = rng.choice(RAWART[key])
            qty = q3(max(50, round(need / n * rng.uniform(0.8, 1.2) / 10) * 10))
            po = mk_po(s, d, [(art.replace("{d}", str(rng.choice([12, 16, 20, 25, 30, 40, 50]))), "kg", qty, raw_price(key, base, y, m))])
            receive(po, rng.randint(4, 10))
    for key, every, lo, hi in [("kunst", 1, 1200, 3200), ("rohr", 2, 4000, 9000), ("titan", 3, 6000, 14000)]:
        if MONTHS.index((y, m)) % every == 0:
            d = rng.choice(days)
            price = Decimal(str({"kunst": 9.80, "rohr": 14.50, "titan": 38.0}[key]))
            qty = q3(round(rng.uniform(lo, hi) / float(price)))
            art = {"kunst": "POM-C Rundstab Ø{d}", "rohr": "Präzisionsrohr 1.4301 Ø{d}x0,5", "titan": "Titan Grade 5 Ø{d}"}[key]
            po = mk_po(S[key], d, [(art.replace("{d}", str(rng.choice([6, 8, 10, 12]))), "kg", qty, price)])
            receive(po, rng.randint(5, 12))
    pcs = PCS.get((y, m), {})

    def pieces(pred):
        return sum(v for (fam, mat), v in pcs.items() if pred(fam, mat))
    proc = [("haert", 7, "Vergüten 42CrMo4 auf 900–1100 N/mm² (Charge)", "kg",
             float(kg.get("stahl", 0)) * 0.35, "1.12" if y == 2025 else "1.16"),
            ("galv", 5, "Eloxieren natur / Verzinken Fe/Zn8 transparent", "Stk",
             pieces(lambda f, mt: (f == "SG" and mt == "EN AW-6082") or f == "VG") * 0.6, "0.11"),
            ("schleif", 3, "Rundschleifen Lagersitz h6", "Stk", pieces(lambda f, mt: f == "WB") * 0.3, "0.52"),
            ("gleit", 3, "Gleitschleifen / Entgraten", "kg", float(sum(kg.values(), ZERO)) * 0.25, "0.72"),
            ("passiv", 2, "Passivieren nach ASTM A967", "Stk", pieces(lambda f, mt: f == "MT"), "0.07"),
            ("laser", 2, "Laserbeschriftung UDI-DataMatrix", "Stk", pieces(lambda f, mt: f == "MT") * 0.7, "0.18")]
    for key, n, art, unit, total, price in proc:
        if total <= 0:
            continue
        for d in sorted(rng.sample(days, min(n, len(days)))):
            qty = q3(round(total / n * rng.uniform(0.8, 1.2))) if unit == "kg" else int(round(total / n * rng.uniform(0.8, 1.2) / 10) * 10)
            if qty <= 0:
                continue
            po = mk_po(S[key], d, [(art, unit, qty, Decimal(price))])
            receive(po, rng.randint(5, 12))
    for s in [x for x in SUP if x["key"] == "proc_misc"]:
        if rng.random() < 0.5:
            po = mk_po(s, rng.choice(days), [(f"Lohnarbeit lt. Angebot – Los {rng.randint(100, 999)}", "Pos", 1, money(rng.uniform(300, 4000)))])
            receive(po, rng.randint(5, 12))
    for s, n in [(S["lenz"], 6)] + [(x, 1 if rng.random() < 0.8 else 0) for x in SUP if x["key"] == "tool"]:
        for _ in range(n):
            lines = []
            for _ in range(rng.randint(3, 6) if s is S["lenz"] else rng.randint(1, 3)):
                art, unit, pa, pb, qa, qb = rng.choice(TOOLART)
                lines.append((art.replace("{d}", str(rng.choice([4, 6, 8, 10, 12, 16]))), unit, rng.randint(qa, qb), money(rng.uniform(pa, pb))))
            po = mk_po(s, rng.choice(days), lines)
            receive(po, rng.randint(2, 8))
    for s in [x for x in SUP if x["key"] == "maint"]:
        n = 2 if s is S["cnc"] else (1 if rng.random() < 0.3 else 0)
        for _ in range(n):
            what = rng.choice(["Wartung Drehzentrum lt. Wartungsvertrag", "Reparatur Spindelantrieb", "Ersatzteile Revolverkopf",
                               "Prüfung und Instandsetzung", "Servicetechniker vor Ort, inkl. Anfahrt", "Austausch Kugelgewindetrieb"])
            po = mk_po(s, rng.choice(days), [(what, "Pos", 1, money(rng.uniform(400, 18000) if s is S["cnc"] else rng.uniform(250, 6500)))])
            receive(po, rng.randint(1, 15))

TAX_SUP = {"DE": (VAT, ""), "AT": (ZERO, "Steuerschuldnerschaft des Leistungsempfängers / innergemeinschaftliche Lieferung"),
           "IT": (ZERO, "Steuerschuldnerschaft des Leistungsempfängers / innergemeinschaftliche Lieferung"),
           "CH": (ZERO, "Steuerschuldnerschaft des Leistungsempfängers (§ 13b UStG)")}


def sup_invno(s, d):
    s["inv_seq"] += rng.randint(1, 40)
    out = s["inv_pat"].replace("{Y}", str(d.year)).replace("{y}", f"{d.year % 100:02d}")
    for k, n in (("{N8}", 8), ("{N7}", 7), ("{N6}", 6), ("{N5}", 5), ("{N4}", 4)):
        out = out.replace(k, f"{s['inv_seq'] % 10 ** n:0{n}d}")
    return out


def eingang(s, d):
    f = s["format"]
    return d + TD(days=rng.randint(0, 1) if f in ("XRechnung", "ZUGFeRD") else (rng.randint(0, 2) if f.startswith("PDF") else rng.randint(2, 6)))


def mk_sinv(s, datum, lines, grs=(), pos=(), text=""):
    rate, note = TAX_SUP[s["land"]]
    if s["key"] == "wasser":
        rate = Decimal("0.07")
    if s["key"] == "vers":
        rate, note = ZERO, "Versicherungsteuer im Beitrag enthalten (keine Umsatzsteuer)"
    if s["key"] == "recycl":
        rate, note = ZERO, "Steuerschuldnerschaft des Leistungsempfängers (§ 13b UStG, Schrott)"
    inv = dict(_k=nk(), lief=s["code"], datum=datum, eingang=eingang(s, datum), re_nr=sup_invno(s, datum),
               lines=[dict(text=t[0], einheit=t[1], menge=t[2], preis=t[3], betrag=money(Decimal(str(t[2])) * t[3]),
                           bestellung=t[4], we=t[5], pl=t[6] if len(t) > 6 else None) for t in lines], grs=list(grs), pos=list(pos), typ="Rechnung",
               format=s["format"], bestellnr_angegeben=bool(pos) and s["nennt_bestellnr"], abweichung="", abweichung_detail="",
               ueberbetrag=ZERO, status="gebucht", korrektur_von=None, duplikat_von=None, hinweis=note or text, sup=s)
    totals(inv, rate)
    inv["faellig"] = datum + TD(days=s["ziel"])
    inv["skonto_bis"] = datum + TD(days=14) if s["skonto"] else None
    SINV.append(inv)
    return inv


def gr_lines(gr):
    po = gr["_po"]
    out = []
    for gl in gr["lines"]:
        pl = gl["_pl"]
        out.append((pl["text"], pl["einheit"], gl["menge"], pl["preis"], po, gr, pl))
        s = po["sup"]
        if s["key"] in ("stahl1", "stahl2"):
            out.append(("Schrott-/Legierungszuschlag", "kg", gl["menge"], SZ[(gr["datum"].year, gr["datum"].month)], po, gr))
        if s["key"] == "edel":
            lz = LZ[(gr["datum"].year, gr["datum"].month)] + (Decimal("0.62") if "1.4404" in pl["text"] else 0)
            out.append(("Legierungszuschlag lt. Tagesnotierung", "kg", gl["menge"], lz, po, gr))
    return out


for s in SUP:
    if not s["po"]:
        continue
    grs = sorted([g for g in GRS if g["lief"] == s["code"]], key=lambda g: g["datum"])
    if s["sammel"]:
        for (y, m) in MONTHS:
            gm = [g for g in grs if (g["datum"].year, g["datum"].month) == (y, m)]
            if gm:
                d = bdays(y, m, H)[-1]
                if eingang(s, d) <= END:
                    mk_sinv(s, d, [x for g in gm for x in gr_lines(g)], gm, sorted({id(g["_po"]): g["_po"] for g in gm}.values(), key=lambda p: p["_k"]))
    elif s["gruppe"] in ("rohmaterial", "prozesse"):
        for g in grs:
            d = next_bd(g["datum"] + TD(days=rng.randint(0, 2)), H)
            mk_sinv(s, d, gr_lines(g), [g], [g["_po"]])
    else:
        for po in [p for p in POS if p["lief"] == s["code"]]:
            pg = [g for g in grs if g["_po"] is po]
            if not pg:
                continue
            d = next_bd(pg[-1]["datum"] + TD(days=rng.randint(1, 5)), H)
            mk_sinv(s, d, [x for g in pg for x in gr_lines(g)], pg, [po])

# invoices without purchase order (services, energy, freight)
for (y, m) in MONTHS:
    days = bdays(y, m, H)
    kgm = float(sum(KG.get((y, m), {}).values(), ZERO))
    shipments = sum(1 for dl in DELS if (dl["datum"].year, dl["datum"].month) == (y, m))
    winter = m in (1, 2, 3, 11, 12)
    sched = [("strom", days[1], f"Stromlieferung Abschlag {mtxt(y, m)}", money(rng.uniform(78000, 92000))),
             ("gas", days[1], f"Erdgas Abschlag {mtxt(y, m)}", money(rng.uniform(7500, 10500) if winter else rng.uniform(2200, 3600))),
             ("reinig", days[-1], f"Unterhaltsreinigung {mtxt(y, m)}", Decimal("6180.00") if y == 2025 else Decimal("6390.00")),
             ("kantine", days[-1], f"Betriebsverpflegung {mtxt(y, m)}", money(rng.uniform(12500, 15200))),
             ("kleidung", days[2], f"Mietberufskleidung {mtxt(y, m)}", Decimal("3120.00") if y == 2025 else Decimal("3240.00")),
             ("entsorg", days[-1], f"Entsorgung Gewerbeabfall/Emulsion {mtxt(y, m)}", money(rng.uniform(1900, 2900))),
             ("wach", days[-1], f"Objektschutz {mtxt(y, m)}", Decimal("2940.00")),
             ("it", days[3], f"Managed Services und Support {mtxt(y, m)}", money(rng.uniform(4100, 5200))),
             ("tel", days[4], f"Telefonie und Internet {mtxt(y, m)}", Decimal("1885.40") if y == 2025 else Decimal("1912.70")),
             ("ammer", days[-1], f"Frachtkosten {mtxt(y, m)} lt. Frachtvertrag – {shipments} Sendungen",
              money(shipments * rng.uniform(150, 190))),
             ("sped2", days[-1], f"Teil- und Komplettladungen {mtxt(y, m)}", money(rng.uniform(1800, 4200))),
             ("kurier", days[-1], f"Kurier- und Expresssendungen {mtxt(y, m)}", money(rng.uniform(600, 1500))),
             ("verp", days[rng.randint(5, 10)], f"Kartonagen und Packmittel {mtxt(y, m)}", money(rng.uniform(2200, 4800))),
             ("klt", days[-1], f"KLT-Behältermiete {mtxt(y, m)}", money(rng.uniform(900, 1400)))]
    if m in (3, 4, 5, 6, 7, 9, 10, 11):
        sched.append(("zeitarb", days[-1], f"Arbeitnehmerüberlassung {mtxt(y, m)}", money(rng.uniform(18000, 35000))))
    if m in (1, 4, 7, 10):
        sched += [("wasser", days[5], f"Wasser/Abwasser Quartal {(m - 1) // 3 + 1}/{y}", money(rng.uniform(3600, 4600))),
                  ("sap", days[2], f"SAP Business One Wartung und Support Q{(m - 1) // 3 + 1}/{y}", Decimal("6840.00")),
                  ("stb", days[8], f"Laufende Buchführung und Lohn Q{(m - 1) // 3 + 1}/{y}", Decimal("7480.00")),
                  ("kalib", days[10], f"Kalibrierung Messmittel Q{(m - 1) // 3 + 1}/{y}", money(rng.uniform(2800, 3600))),
                  ("arbmed", days[6], f"Arbeitsmedizinische Betreuung Q{(m - 1) // 3 + 1}/{y}", Decimal("2140.00"))]
    if m == 1:
        sched.append(("vers", days[3], f"Versicherungsbeiträge {y} (Betriebshaftpflicht, Inhalt, Betriebsunterbrechung)", Decimal("148600.00") if y == 2025 else Decimal("153900.00")))
        sched.append(("strom", days[8], f"Jahresabrechnung Strom {y - 1} (Nachzahlung)", money(rng.uniform(4000, 16000))))
    if m == 6:
        sched += [("stb", days[6], f"Jahresabschluss {y - 1} und Steuererklärungen", Decimal("18600.00")),
                  ("dguv", days[8], f"Prüfung ortsveränderlicher Betriebsmittel (DGUV V3) {y}", money(rng.uniform(5800, 7200)))]
    if (y, m) in [(2025, 3), (2025, 9), (2026, 2), (2026, 5)]:
        sched.append(("sap", days[12], "Projekt: Anpassung Druckformulare / Schnittstelle DATEV" if y == 2025 else "Projekt: ZUGFeRD-Ausgangsrechnungen",
                      money(rng.uniform(4500, 14000))))
    if (y, m) == (2025, 10):
        sched.append(("cert", days[12], "Überwachungsaudit IATF 16949 / ISO 9001", Decimal("9800.00")))
    if (y, m) == (2026, 4):
        sched.append(("cert", D(2026, 4, 29), "Rezertifizierungsaudit ISO 13485", Decimal("14500.00")))
    if (y, m) == (2026, 10):
        sched.append(("cert", days[14], "Überwachungsaudit IATF 16949 / Rezertifizierung ISO 14001", Decimal("12900.00")))
    if (y, m) in [(2026, 10), (2026, 11)]:
        sched.append(("ra", days[-3], "Beratung Insolvenzverfahren Kornmayer, Forderungsanmeldung" if m == 11 else "Beratung Lieferstopp / Insolvenzantrag Kunde",
                      Decimal("3850.00") if m == 11 else Decimal("2210.00")))
    for key, d, text, amt in sched:
        s = S[key]
        if eingang(s, d) <= END:
            mk_sinv(s, d, [(text, "Pos", 1, amt, None, None)])
    # self-billing credit note for metal chips (Späneankauf), issued by the recycler early next month
    if (y, m) < (2026, 11):
        chips = sum((Decimal(str(float(v) / YIELD[k] - float(v))) * {"stahl": Decimal("0.21"), "edelstahl": Decimal("0.95"),
                     "alu": Decimal("1.05"), "messing": Decimal("4.10")}[k] for k, v in KG.get((y, m), {}).items()), ZERO)
        nd = bdays(*((y, m + 1) if m < 12 else (y + 1, 1)), H)[3]
        g = mk_sinv(S["recycl"], nd, [(f"Gutschrift Späneankauf {mtxt(y, m)} (Stahl, Edelstahl, Aluminium, Messing)", "Pos", 1, money(chips), None, None)])
        g["typ"] = "Gutschrift (Gutschriftsverfahren)"
for s in [x for x in SUP if x["key"] == "occ"]:
    for _ in range(rng.choice([1, 1, 2, 2, 3, 4, 5])):
        d = next_bd(START + TD(days=rng.randint(0, (END - START).days - 10)), H)
        mk_sinv(s, d, [(f"{s['name'].split(' ')[0]} – Leistung lt. Auftrag", "Pos", 1, money(rng.lognormvariate(6.6, 0.9)), None, None)])

SINV[:] = [i for i in SINV if i["eingang"] <= END]


# mismatches against purchase order / goods receipt, and duplicates
def po_backed(i):
    return bool(i["pos"]) and i["typ"] == "Rechnung"


base_pool = [i for i in SINV if po_backed(i) and i["datum"] < D(2026, 11, 1)]
nov_pool = [i for i in SINV if po_backed(i) and i["datum"] >= D(2026, 11, 1)]
mism = [(i, rng.choices(["menge", "preis", "ohne_bestellnr"], [40, 35, 25])[0], False) for i in rng.sample(base_pool, round(len(base_pool) * 0.04))]
nov_pick = rng.sample(nov_pool, 6)
mism += [(i, t, True) for i, t in zip(nov_pick, ["menge", "menge", "preis", "preis", "ohne_bestellnr", "ohne_bestellnr"])]
CORR = []
for inv, typ, nov in mism:
    s = inv["sup"]
    inv["abweichung"] = typ
    if typ == "ohne_bestellnr":
        inv["bestellnr_angegeben"] = False
        inv["abweichung_detail"] = "Rechnung ohne Bestellnummer; Zuordnung nur über Lieferschein/Positionstexte"
        inv["_delay"] = rng.randint(5, 10)
        if nov:
            inv["status"] = "in Prüfung"
        continue
    l = rng.choice([x for x in inv["lines"] if x["pl"] is not None])
    old = l["betrag"]
    if typ == "menge":
        extra = q3(l["menge"] * Decimal(str(rng.uniform(0.05, 0.12)))) if l["einheit"] == "kg" else max(1, int(l["menge"] * rng.uniform(0.05, 0.12)))
        inv["abweichung_detail"] = f"Menge {l['text']}: berechnet {l['menge'] + extra}, Wareneingang {l['menge']}"
        l["menge"] = l["menge"] + extra
    else:
        newprice = p4(l["preis"] * Decimal(str(rng.uniform(1.03, 1.08))))
        inv["abweichung_detail"] = f"Preis {l['text']}: berechnet {newprice}, Bestellung {l['preis']}"
        l["preis"] = newprice
    l["betrag"] = money(Decimal(str(l["menge"])) * l["preis"])
    before = inv["brutto"]
    totals(inv, inv["ust_satz"])
    inv["ueberbetrag"] = inv["brutto"] - before
    assert old < l["betrag"]
    if nov:
        inv["status"] = "in Prüfung"
    elif rng.random() < 0.7:
        inv["status"] = "zurückgewiesen"
        d = next_bd(inv["eingang"] + TD(days=rng.randint(4, 12)), H)
        if d <= END:
            k = dict(inv)
            k.update(_k=nk(), datum=d, eingang=eingang(s, d), re_nr=inv["re_nr"] + "-K", status="gebucht", abweichung="",
                     abweichung_detail="", ueberbetrag=ZERO, korrektur_von=inv, typ="Rechnungskorrektur",
                     lines=[dict(x) for x in inv["lines"]])
            for x in k["lines"]:
                if x["pl"] is l["pl"] and x["we"] is l["we"]:
                    gl = next(g for g in l["we"]["lines"] if g["_pl"] is l["pl"])
                    x["menge"], x["preis"] = gl["menge"], l["pl"]["preis"]
                    x["betrag"] = money(Decimal(str(x["menge"])) * x["preis"])
            totals(k, inv["ust_satz"])
            k["faellig"] = d + TD(days=s["ziel"])
            k["skonto_bis"] = d + TD(days=14) if s["skonto"] else None
            CORR.append(k)
    else:
        inv["status"] = "gebucht (Abweichung nicht bemerkt)"
SINV += CORR
dups = []
dpool = [i for i in SINV if i["typ"] == "Rechnung" and D(2025, 3, 1) <= i["datum"] <= D(2026, 10, 15) and not i["abweichung"]
         and i["sup"]["gruppe"] in ("werkzeuge", "dienstleistung", "instandhaltung")]
for n, inv in enumerate(rng.sample(dpool, 6)):
    d = dict(inv)
    d.update(_k=nk(), eingang=inv["eingang"] + TD(days=rng.randint(3, 20)), format="PDF (E-Mail)", duplikat_von=inv,
             status="als Duplikat erkannt", abweichung="duplikat", abweichung_detail="gleiche Rechnung erneut per E-Mail erhalten")
    dups.append(d)
paid_twice = min(dups, key=lambda x: abs((x["datum"] - D(2026, 3, 10)).days))
paid_twice["status"] = "gebucht (Duplikat nicht erkannt)"
SINV += [d for d in dups if d["eingang"] <= END]
SINV.sort(key=lambda i: (i["eingang"], i["_k"]))
seq = {}
for i in SINV:
    y = i["eingang"].year
    seq[y] = seq.get(y, 0) + 1
    i["num"] = f"{y % 100}{SERIES['ER']}{seq[y]:04d}"
number(POS, "BE")
number(GRS, "WE")

# supplier payments: runs on Tuesdays and Fridays
RUNS = [d for d in daterange(START, END) if d.weekday() in (1, 4) and is_bd(d, HK)]


def last_run(upto, frm):
    c = [d for d in RUNS if frm <= d <= upto]
    return c[-1] if c else None


def first_run(frm):
    return next((d for d in RUNS if d >= frm), None)


PAY_OUT = []
for i in SINV:
    s = i["sup"]
    i.update(gebucht_am=None, bezahlt_am=None, zahlbetrag=ZERO, skonto_gezogen=ZERO, skonto_verloren=ZERO)
    if i["status"] not in ("gebucht", "gebucht (Abweichung nicht bemerkt)", "gebucht (Duplikat nicht erkannt)"):
        continue
    gb = add_bd(i["eingang"], rng.randint(1, 3) + i.get("_delay", 0), HK)
    if gb > END:
        i["status"] = "erfasst, noch nicht gebucht"
        continue
    i["gebucht_am"] = gb
    if i["typ"].startswith("Gutschrift"):
        pd = next_bd(i["datum"] + TD(days=14), H)
        if pd <= END:
            i["bezahlt_am"], i["zahlbetrag"] = pd, i["brutto"]
            PAY_OUT.append(dict(_k=nk(), datum=pd, lief=s["code"], richtung="Eingang", iban=fmt_iban(s["iban"]), betrag=i["brutto"], belege=[i]))
        continue
    if s["lastschrift"]:
        pd, sk = next_bd(max(i["faellig"], gb), H), ZERO
    else:
        pd, sk = None, ZERO
        if s["skonto"] and rng.random() > 0.05:
            pd = last_run(i["skonto_bis"], gb)
            if pd:
                sk = money(i["brutto"] * Decimal("0.02"))
        if pd is None:
            pd = last_run(i["faellig"], gb) or first_run(gb)
            if s["skonto"]:
                i["skonto_verloren"] = money(i["brutto"] * Decimal("0.02"))
    if pd is None or pd > END:
        i["skonto_verloren"] = ZERO
        continue
    i["bezahlt_am"], i["zahlbetrag"], i["skonto_gezogen"] = pd, i["brutto"] - sk, sk
    acct = AMMER_NEW_IBAN if (s["key"] == "ammer" and pd >= D(2026, 10, 8)) else s["iban"]
    key = (pd, s["code"], acct)
    p = next((x for x in PAY_OUT if (x["datum"], x["lief"], x["iban"]) == (pd, s["code"], fmt_iban(acct))), None)
    if p is None:
        p = dict(_k=nk(), datum=pd, lief=s["code"], richtung="Ausgang", iban=fmt_iban(acct), betrag=ZERO, belege=[],
                 art="SEPA-Lastschrift" if s["lastschrift"] else "Überweisung (Zahllauf)")
        PAY_OUT.append(p)
    p["betrag"] += i["brutto"] - sk
    p["belege"].append(i)
for i in SINV:
    if i["status"].startswith("gebucht") and not i["bezahlt_am"]:
        i["status_ende"] = "offen"
    else:
        i["status_ende"] = "bezahlt" if i["bezahlt_am"] else i["status"]
PAY_OUT.sort(key=lambda p: (p["datum"], p["_k"]))
seq = {}
for p in PAY_OUT:
    seq[p["datum"].year] = seq.get(p["datum"].year, 0) + 1
    p["nr"] = f"ZA-{p['datum'].year % 100}-{seq[p['datum'].year]:04d}"
    p.setdefault("art", "Gutschrift Späne (Eingang)")
BANKCHG = [dict(datum=D(2026, 9, 17), lieferant=S["stahl1"]["code"], absender="buchhaltung@stahlkontor-sud.de",
                kanal="E-Mail (Lookalike-Domain)", iban_alt=fmt_iban(S["stahl1"]["iban"]), iban_neu=fmt_iban(FRAUD_IBAN),
                geprueft=D(2026, 9, 18), geprueft_von="kv04, kv03", pruefung="Rückruf unter bekannter Festnetznummer: Lieferant bestätigt keine Änderung",
                ergebnis="abgelehnt – Betrugsversuch", geaendert_am=None),
           dict(datum=D(2026, 10, 5), lieferant=S["ammer"]["code"], absender="Geschäftsführung Spedition Ammertal (Brief, unterschrieben)",
                kanal="Brief + E-Mail von bekannter Adresse", iban_alt=fmt_iban(S["ammer"]["iban"]), iban_neu=fmt_iban(AMMER_NEW_IBAN),
                geprueft=D(2026, 10, 7), geprueft_von="kv04", pruefung="Rückruf beim bekannten Ansprechpartner, Bankbestätigung liegt bei",
                ergebnis="geändert", geaendert_am=D(2026, 10, 8))]
SOFT = []
for (y, m) in MONTHS:
    d = bdays(y, m, H)[0]
    SOFT += [dict(datum=d, anbieter="Microsoft 365 Business Standard", text=f"62 Lizenzen {mtxt(y, m)}", betrag=Decimal("775.00") if y == 2025 else Decimal("806.00"), zahlart="Kreditkarte"),
             dict(datum=d, anbieter="HubSpot Sales Hub Professional", text=f"8 Seats {mtxt(y, m)}", betrag=Decimal("720.00"), zahlart="Kreditkarte"),
             dict(datum=d, anbieter="Personio", text=f"Abonnement {mtxt(y, m)}", betrag=Decimal("1090.00"), zahlart="SEPA-Lastschrift"),
             dict(datum=d, anbieter="DATEV Unternehmen online", text=f"Nutzung {mtxt(y, m)} (über Steuerberater)", betrag=Decimal("86.00"), zahlart="über Steuerberater")]

# ---------------------------------------------------------------- certificates
CERT = [
    dict(inhaber="K&V", norm="IATF 16949", nr="IATF-0731-2024", aussteller="CertAlb Zertifizierung GmbH", gueltig_ab=D(2024, 6, 12), gueltig_bis=D(2027, 6, 11), notiz="Überwachungsaudits 14.10.2025 und 13.10.2026 bestanden"),
    dict(inhaber="K&V", norm="ISO 9001:2015", nr="QM-0731-2024", aussteller="CertAlb Zertifizierung GmbH", gueltig_ab=D(2024, 6, 12), gueltig_bis=D(2027, 6, 11), notiz=""),
    dict(inhaber="K&V", norm="ISO 14001:2015", nr="UM-0731-2023", aussteller="CertAlb Zertifizierung GmbH", gueltig_ab=D(2023, 11, 20), gueltig_bis=D(2026, 11, 19), notiz="abgelöst durch UM-0731-2026"),
    dict(inhaber="K&V", norm="ISO 14001:2015", nr="UM-0731-2026", aussteller="CertAlb Zertifizierung GmbH", gueltig_ab=D(2026, 11, 20), gueltig_bis=D(2029, 11, 19), notiz="Rezertifizierungsaudit 27.10.2026"),
    dict(inhaber="K&V", norm="ISO 13485:2016", nr="MP-0731-2023", aussteller="CertAlb Zertifizierung GmbH", gueltig_ab=D(2023, 3, 15), gueltig_bis=D(2026, 3, 14), notiz="abgelaufen; Rezertifizierung erst am 22.04.2026"),
    dict(inhaber="K&V", norm="ISO 13485:2016", nr="MP-0731-2026", aussteller="CertAlb Zertifizierung GmbH", gueltig_ab=D(2026, 4, 22), gueltig_bis=D(2029, 4, 21), notiz="Lücke 14.03.–21.04.2026 ohne gültiges Zertifikat"),
]
for s in [x for x in SUP if x["gruppe"] in ("rohmaterial", "prozesse")][:18] + [S["lenz"], S["kss"], S["mess_t"], S["cnc"], S["ammer"], S["kalib"], S["verp"]]:
    a = D(rng.choice([2023, 2024, 2025]), rng.randint(1, 12), 1)
    norm = "ISO 13485:2016" if s["key"] == "passiv" else ("IATF 16949" if s["key"] in ("haert", "galv") and rng.random() < 0.5 else "ISO 9001:2015")
    bis = a + TD(days=3 * 365 - 1)
    note = ""
    if s["key"] == "haert":
        a, bis, note = D(2023, 8, 1), D(2026, 7, 31), "abgelaufen; Folgezertifikat liegt nicht vor"
    CERT.append(dict(inhaber=s["code"], norm=norm, nr=f"{norm.split()[0].replace(':2015', '')}-{rng.randint(10000, 99999)}",
                     aussteller=rng.choice(["Zertifizierungsstelle Süd (fiktiv)", "QualiCert Rhein (fiktiv)", "CertAlb Zertifizierung GmbH"]),
                     gueltig_ab=a, gueltig_bis=bis, notiz=note))
# fictional bodies get real-sounding names on the documents; suppliers renew on time (only Härterei Kocher does not).
# A separate generator keeps the main random sequence (and every table after this point) unchanged.
_rc = random.Random("kv02-cert-renewals")
for c in list(CERT):
    c["aussteller"] = c["aussteller"].replace("Zertifizierungsstelle Süd (fiktiv)", "Zertifizierungsstelle Süd GmbH") \
        .replace("QualiCert Rhein (fiktiv)", "QualiCert Rhein GmbH")
    if c["inhaber"] != "K&V" and not c["notiz"] and c["gueltig_bis"] < END:
        a2 = c["gueltig_bis"] - TD(days=_rc.randint(3, 40))
        nr2 = f"{c['nr'].split('-')[0]}-{_rc.randint(10000, 99999)}"
        c["notiz"] = f"abgelöst durch {nr2}"
        CERT.append(dict(inhaber=c["inhaber"], norm=c["norm"], nr=nr2, aussteller=c["aussteller"], gueltig_ab=a2,
                         gueltig_bis=a2 + TD(days=3 * 365 - 1), notiz=f"Rezertifizierung; Nachfolger von {c['nr']}"))
MATCERT = []
for g in sorted(GRS, key=lambda g: g["datum"]):
    s = g["_po"]["sup"]
    if s["key"] in ("stahl1", "stahl2", "edel", "titan", "rohr"):
        filed = s["key"] in ("edel", "titan", "rohr") or rng.random() < 0.2
        MATCERT.append(dict(wareneingang=g, lieferant=s["code"], datum=g["datum"], material=g["lines"][0]["_pl"]["text"],
                            schmelze=f"{rng.choice(['S', 'H', 'C'])} {rng.randint(100000, 999999)}",
                            zeugnis=f"3.1-{g['datum'].year}-{rng.randint(10000, 99999)}", norm="EN 10204 Typ 3.1", abgelegt=filed))

# ---------------------------------------------------------------- first-article inspections (EMPB)
EMPB = []
empb_items = [it for it in CUST["C3"]["items"] if it["start"] > START] + CUST["C10"]["items"] + \
             [it for c in SMALL if c.get("neu_2026") for it in c["items"]] + newp
for it in empb_items:
    d = prev_bd(it["start"] - TD(days=rng.randint(8, 30)), HK)
    res = rng.choices(["freigegeben", "freigegeben mit Abweichungsgenehmigung", "abgelehnt, Nachbemusterung freigegeben"], [84, 10, 6])[0]
    EMPB.append(dict(nr=f"EMPB-{d.year}-{len(EMPB) + 1:03d}", datum=d, kunde=it["kunde"], artikel=it["code"],
                     kunden_teilenr=it["kunden_nr"], revision=it["revision"], ergebnis=res, pruefer=rng.choice(["kv10"] + [pref(s) for s in staff_by_pos("Messtechniker/in")])))

# ---------------------------------------------------------------- HubSpot: companies, contacts, deals; quotes
HS_CO, HS_CT, DEALS, QUOTES = [], [], [], []
used_hs = {c["hubspot_id"] for c in CUST.values()}


def hsid(n=11):
    while True:
        x = rng.randint(10 ** (n - 1), 10 ** n - 1)
        if x not in used_hs:
            used_hs.add(x)
            return x


SALES = ["kv06", "kv07", pref(KAM_I), pref(KAM_M)]
for c in CUST.values():
    HS_CO.append(dict(hubspot_id=c["hubspot_id"], name=c["kurzname"], domain=c["domain"], ort=c["ort"], land=c["land"],
                      branche=c["branche"], lifecycle="Kunde", owner=c["kam"], sap_kundennummer=c["hubspot_sap_feld"],
                      erstellt=D(2021, rng.randint(1, 12), rng.randint(1, 28)) if c["aktiv_ab"] < START else c["aktiv_ab"] - TD(days=120),
                      duplikat_von=None, kunde=c["code"]))
for code, nm in [("C2", "Hessler Fahrzeugtechnik"), ("C9", "Lauterbach Elektromotoren GmbH"), ("C14", None)]:
    c = CUST[code]
    HS_CO.append(dict(hubspot_id=hsid(), name=nm or c["name"], domain=c["domain"], ort=c["ort"], land=c["land"], branche=c["branche"],
                      lifecycle="Lead", owner=rng.choice(SALES), sap_kundennummer="", erstellt=D(2024, rng.randint(3, 11), 14),
                      duplikat_von=c["hubspot_id"], kunde=code))
prospects = []
while len(HS_CO) < 300:
    ind = rng.choices(["automotive", "mechanical", "hydraulics", "medical"], [45, 25, 10, 20])[0]
    nm = f"{rng.choice(DE_LAST)} {rng.choice(SMALL_WORDS[ind])} {rng.choices(['GmbH', 'GmbH & Co. KG', 'AG'], [75, 20, 5])[0]}"
    if nm in [x["name"] for x in HS_CO] or nm in [c["name"] for c in CUST.values()]:
        continue
    city, _ = rng.choice(CITIES[ind])
    co = dict(hubspot_id=hsid(), name=nm, domain=slug(nm) + ".de", ort=city, land="DE", branche=ind,
              lifecycle=rng.choices(["Lead", "Marketing Qualified Lead", "Opportunity", "Ehemaliger Kunde"], [45, 20, 25, 10])[0],
              owner=rng.choice(SALES), sap_kundennummer="", erstellt=D(rng.choice([2022, 2023, 2024, 2025, 2026]), rng.randint(1, 11), rng.randint(1, 28)),
              duplikat_von=None, kunde=None)
    co["erstellt"] = min(co["erstellt"], END)
    HS_CO.append(co)
    prospects.append(co)
ROLES = ["Einkauf", "Strategischer Einkauf", "Qualitätsmanagement", "Logistik/Disposition", "Entwicklung/Konstruktion",
         "Kreditorenbuchhaltung", "Geschäftsführung"]
for co in HS_CO:
    n = 6 if co["kunde"] in [f"C{i}" for i in range(1, 11)] and not co["duplikat_von"] else (3 if co["kunde"] else rng.choice([1, 2, 2, 3]))
    for j in range(n):
        nm, _ = new_name()
        HS_CT.append(dict(hubspot_id=hsid(), name=nm, email=email(nm, co["domain"]), firma=co["hubspot_id"],
                          rolle=ROLES[j] if j < len(ROLES) else rng.choice(ROLES), owner=co["owner"],
                          erstellt=max(co["erstellt"], D(2021, 1, 1))))
HS_CT = HS_CT[:700]
# contacts of Czech companies get Czech names (own generator: the main random sequence stays unchanged)
_rcz = random.Random("kv02-cz-names")
CZ_F = ["Jana", "Petra", "Lucie", "Kateřina", "Tereza", "Veronika", "Markéta", "Hana"]
CZ_M = ["Jan", "Tomáš", "Martin", "Petr", "Jiří", "Lukáš", "Ondřej", "Pavel", "Radek"]
CZ_L_M = ["Novák", "Dvořák", "Černý", "Procházka", "Kučera", "Veselý", "Horák", "Němec", "Marek", "Pokorný"]
_czf = {co["hubspot_id"] for co in HS_CO if co.get("land") == "CZ"}
_czl = _rcz.sample(CZ_L_M, len(CZ_L_M))
for ct in HS_CT:
    if ct["firma"] in _czf:
        last = _czl.pop() if _czl else _rcz.choice(CZ_L_M)
        if _rcz.random() < 0.5:
            nm = f"{_rcz.choice(CZ_M)} {last}"
        else:
            last = (last[:-1] + "á") if last.endswith("ý") else (last[:-2] + "ková" if last.endswith("ek") else
                    last[:-1] + "ová" if last.endswith("a") else last + "ová")
            nm = f"{_rcz.choice(CZ_F)} {last}"
        import unicodedata as _ud
        _a = _ud.normalize("NFKD", email(nm, [co for co in HS_CO if co["hubspot_id"] == ct["firma"]][0]["domain"]))
        ct["name"], ct["email"] = nm, _a.encode("ascii", "ignore").decode()
STAGES = ["Anfrage eingegangen", "Machbarkeit/Kalkulation", "Angebot versendet", "Verhandlung", "Gewonnen", "Verloren"]


def add_deal(company, owner, name, created, stage, amount, close=None, quote_date=None, reason="", source=""):
    dl = dict(deal_id=hsid(10), name=name, firma=company, owner=owner, pipeline="Anfragen & Angebote", stage=stage,
              betrag=amount, erstellt=created, abschluss=close, angebot=None, verlustgrund=reason, quelle=source)
    if quote_date:
        QUOTES.append(dict(_d=quote_date, deal=dl, datum=quote_date, firma=company, betrag=amount, status={"Gewonnen": "angenommen", "Verloren": "abgelehnt"}.get(stage, "offen"),
                           erstellt_von=owner, kalkuliert_von=pref(rng.choice(KALK)), gueltig_bis=quote_date + TD(days=60)))
        dl["_q"] = QUOTES[-1]
    DEALS.append(dl)
    return dl


for so in PROTOS:
    c = CUST[so["kunde"]]
    won = so["datum"] - TD(days=rng.randint(0, 3))
    qd = won - TD(days=rng.randint(7, 30))
    sol = so["lines"][0]
    d = add_deal(c["hubspot_id"], c["kam"], f"{c['kurzname']} – {sol['item']['desc']}", qd - TD(days=rng.randint(5, 20)),
                 "Gewonnen", money(sol["menge"] * sol["preis_fix"]), won, qd, source="Bestandskunde")
    so["_deal"] = d
add_deal(CUST["C3"]["hubspot_id"], "kv06", "Rheintal – Rahmenvertrag 2025–2027", D(2025, 3, 10), "Gewonnen", Decimal("3900000.00"),
         D(2025, 6, 20), D(2025, 4, 14), source="Bestandskunde")
add_deal(CUST["C10"]["hubspot_id"], "kv07", "Brno Precision – sensor housings and shafts", D(2025, 2, 14), "Gewonnen",
         Decimal("1700000.00"), D(2025, 6, 12), D(2025, 3, 28), source="Messe")
for c in [c for c in SMALL if c.get("neu_2026")]:
    won = c["aktiv_ab"] - TD(days=rng.randint(20, 50))
    add_deal(c["hubspot_id"], c["kam"], f"{c['kurzname']} – Serienteile", won - TD(days=90), "Gewonnen",
             money(c["share"] * TARGET_2025), won, won - TD(days=40), source=rng.choice(["Website-Anfrage", "Empfehlung"]))
for it in newp:
    c = CUST[it["kunde"]]
    won = it["start"] - TD(days=rng.randint(30, 60))
    add_deal(c["hubspot_id"], c["kam"], f"{c['kurzname']} – {it['desc']}", won - TD(days=70), "Gewonnen",
             money(it["q"] * 12 * float(it["p0"])), won, won - TD(days=35), source="Bestandskunde")
LOSS = ["Preis zu hoch", "Lieferzeit", "Kunde fertigt selbst", "Projekt gestoppt", "kein Angebot: Kapazität",
        "kein Angebot: technisch nicht machbar", "Wettbewerber mit Bestandsteil"]
while len(DEALS) < 260:
    is_cust = rng.random() < 0.6
    if is_cust:
        c = rng.choice(list(CUST.values()))
        comp, owner, label = c["hubspot_id"], c["kam"], c["kurzname"]
    else:
        co = rng.choice(prospects)
        comp, owner, label = co["hubspot_id"], co["owner"], co["name"].split(" ")[0]
    created = START + TD(days=rng.randint(0, (END - START).days - 5))
    n_with_q = sum(1 for d in DEALS if d.get("_q"))
    want_q = n_with_q < 150 and rng.random() < 0.55
    if want_q:
        qd = created + TD(days=rng.randint(5, 20))
        if qd > END:
            continue
        stage = "Verloren" if rng.random() < 0.75 else rng.choice(["Angebot versendet", "Verhandlung"])
        close = qd + TD(days=rng.randint(15, 60)) if stage == "Verloren" else None
        if close and close > END:
            stage, close = "Verhandlung", None
        add_deal(comp, owner, f"{label} – {rng.choice(MU_DESC + DESC['SG'] + DESC['VG'])}", created, stage,
                 money(rng.lognormvariate(10.5, 1.1)), close, qd, reason=rng.choice(LOSS[:4] + LOSS[6:]) if stage == "Verloren" else "",
                 source="Bestandskunde" if is_cust else rng.choice(["Messe", "Website-Anfrage", "Empfehlung", "Kaltakquise"]))
    else:
        stage = rng.choices(["Verloren", "Anfrage eingegangen", "Machbarkeit/Kalkulation"], [70, 15, 15])[0]
        close = created + TD(days=rng.randint(5, 30)) if stage == "Verloren" else None
        if close and close > END:
            stage, close = "Machbarkeit/Kalkulation", None
        add_deal(comp, owner, f"{label} – Anfrage {rng.choice(['Drehteil', 'Frästeil', 'Baugruppe', 'Ersatzteil'])}", created, stage,
                 money(rng.lognormvariate(10.2, 1.0)), close, None, reason=rng.choice(LOSS[4:6] + LOSS[:2]) if stage == "Verloren" else "",
                 source="Bestandskunde" if is_cust else rng.choice(["Messe", "Website-Anfrage", "Kaltakquise"]))
QUOTES.sort(key=lambda q: q["datum"])
seq = {}
for q in QUOTES:
    y = q["datum"].year
    seq[y] = seq.get(y, 0) + 1
    q["nr"] = f"AN-{y % 100}-{seq[y]:04d}"
    q["deal"]["angebot"] = q["nr"]
for so in PROTOS:
    so["angebot"] = so["_deal"]["angebot"]

# ---------------------------------------------------------------- facts that live in email and meetings
KORN_OPEN = sum((i["offen"] for i in INVS if i["kunde"] == "C6" and i["tipo"] == "RE"), ZERO)
HILOS = [
    ("K01", D(2025, 1, 14), "kv06", "C1", "Brennwald akzeptiert +3,5 % ab 01.02.2025; Nachtrag 3 wird am 27.01. unterschrieben.", False),
    ("K02", D(2025, 1, 20), "kv07", "C2", "Hessler: Preise 2025 eingefroren (keine Erhöhung).", False),
    ("K03", D(2025, 3, 28), "kv07", "C2", "Hessler-Nachtrag 2 unterschrieben: -4 % auf alle Ventilgehäuse ab 01.04.2025. Florian schickt das PDF an Katrin und Sabine; die Stammdatenpflege wird nicht informiert.", False),
    ("K04", D(2025, 5, 12), "kv10", "C2", "Hessler reklamiert Grat an Querbohrung (Ventilgehäuse), fordert 8D-Bericht. 8D-2025-007.", False),
    ("K05", D(2025, 6, 27), "kv10", "C2", "8D-2025-007 abgeschlossen: 1.840 Teile verschrottet, Gutschrift vereinbart.", False),
    ("K06", D(2025, 6, 20), "kv06", "C3", "Rheintal: neuer Rahmenvertrag RV-2025-007 ab 01.07.2025 unterschrieben; Staffelpreise, MTZ ausdrücklich ausgeschlossen (§ 6).", False),
    ("K07", D(2025, 6, 25), "kv07", "C10", "Brno Precision: first call-off for July, communication in English.", False),
    ("K08", D(2025, 7, 15), "kv03", "C2", f"Gutschrift {gu_h['num']} an Hessler versendet (EUR {gu_h['netto']:,.2f} netto).", False),
    ("K09", first10["datum"] + TD(days=3), "kv03", "C10", f"Brno AP rejects invoice {first10['num']}: German VAT charged although intra-EU supply. Storno {storno['num']} and new invoice {reissue['num']}.", False),
    ("K10", D(2025, 9, 12), "kv07", "C2", "Florian bemerkt bei der Vorbereitung eines Termins, dass SAP noch die alten Hessler-Preise hat; ERP-Admin stellt am 15.09. um. Eine Rückrechnung für April–September wird nicht angestoßen.", False),
    ("K11", D(2025, 10, 16), "kv10", None, "IATF-16949-Überwachungsaudit am 14.10. bestanden.", False),
    ("K12", D(2025, 11, 6), "kv05", None, "Edelstahl Brehm kündigt höheren Legierungszuschlag ab November an.", False),
    ("K13", D(2025, 11, 10), "kv06", "C4", "K&V informiert Vellmar über den höheren MTZ ab November (Vertrag § 7 erlaubt die Weitergabe).", False),
    ("K14", D(2025, 11, 20), "kv06", None, "Preisschreiben an Kunden ohne Sonderregelung: +2,5 % ab 01.01.2026.", False),
    ("K15", D(2025, 12, 9), "kv12", None, "VERTRAULICH Personal: Anja Fischer an Sabine Vogt mit Anhang 'Gehaltsanpassungen 2026.xlsx' (AT-Gehälter alt/neu).", True),
    ("K16", D(2026, 1, 20), "kv06", "C1", "Brennwald: +2,0 % ab 01.02.2026, Jahresbonus 2 % für 2025 bestätigt (Nachtrag 4).", False),
    ("K17", D(2026, 2, 26), "kv06", UNDER, f"ERP-Admin bemerkt, dass die Preiserhöhung für {CUST[UNDER]['kurzname']} nicht in SAP war; ab 01.03.2026 korrigiert, Januar/Februar nicht nachberechnet.", False),
    ("K18", D(2026, 3, 26), "kv10", "C4", "Vellmar fragt nach dem gültigen ISO-13485-Zertifikat; Petra Lange antwortet, das Audit sei am 22.04.", False),
    ("K19", D(2026, 4, 24), "kv10", "C4", "Petra Lange schickt Vellmar das neue ISO-13485-Zertifikat MP-0731-2026.", False),
    ("K20", D(2026, 6, 15), "kv03", None, "Ankündigung an die 12 größten Kunden: Rechnungen ab Juli 2026 als ZUGFeRD.", False),
    ("K21", D(2026, 9, 2), "kv03", "C6", "Kornmayer zahlt seit Mitte August nicht mehr; erste Mahnung.", False),
    ("K22", D(2026, 9, 17), "kv04", "S001", "Betrugsversuch: E-Mail von stahlkontor-sud.de verlangt neue Bankverbindung. Melanie leitet an Jörg und Daniel weiter; Rückruf bei Stahlkontor Süd: keine Änderung.", False),
    ("K23", D(2026, 9, 24), "kv03", "C6", "Kornmayer: zweite Mahnung, Gespräch über Ratenzahlung ohne Ergebnis.", False),
    ("K24", D(2026, 10, 5), "kv04", S["ammer"]["code"], "Spedition Ammertal teilt neue Bankverbindung per unterschriebenem Brief mit; Rückruf am 07.10., Änderung in SAP am 08.10.", False),
    ("K25", D(2026, 10, 9), "kv02", "C6", "Liefersperre für Kornmayer ab sofort (Sabine Vogt).", False),
    ("K26", D(2026, 10, 13), "kv03", "C6", "Vorläufiger Insolvenzverwalter meldet sich: Kornmayer hat am 12.10.2026 Insolvenz beantragt.", False),
    ("K27", D(2026, 11, 18), "kv03", "C6", f"Forderungsanmeldung beim Insolvenzverwalter über EUR {KORN_OPEN:,.2f} brutto.", False),
    ("K28", paid_twice["eingang"], "kv04", paid_twice["lief"], f"Lieferant schickt Rechnung {paid_twice['re_nr']} ein zweites Mal als PDF; wird erneut gebucht und bezahlt.", False),
    ("K29", D(2026, 11, 24), "kv04", None, "Melanie listet die Eingangsrechnungen im November, die nicht zu Bestellung oder Wareneingang passen (in Prüfung).", False),
    ("K30", D(2026, 7, 8), "kv02", None, "VERTRAULICH Geschäftsführung: Deckungsbeiträge je Kunde 1. Halbjahr 2026.", True),
]
hilos = [dict(id=i, fecha=d, buzon=b, contraparte=cp, hecho=t, confidencial=conf) for i, d, b, cp, t, conf in HILOS]
REU = [
    ("MEET-01", D(2025, 1, 13), "C1", ["kv06", "kv07", "kv02"], "Preisgespräch Brennwald: +3,5 % ab Februar vereinbart."),
    ("MEET-02", D(2025, 3, 26), "C2", ["kv07", "kv06"], "Hessler: Mengenzusage gegen -4 % auf Ventilgehäuse ab April."),
    ("MEET-03", D(2025, 5, 15), "C2", ["kv10", pref(REKL), "kv07"], "Reklamationsgespräch Hessler: Grat an Querbohrung, Sofortmaßnahmen, 8D."),
    ("MEET-04", D(2025, 6, 18), "C3", ["kv06", "kv02", "kv15"], "Verhandlung neuer Rahmenvertrag Rheintal: Staffelpreise, kein MTZ."),
    ("MEET-05", D(2025, 6, 24), "C10", ["kv07", "kv15"], "Kick-off Brno Precision (English): call-off process and first-article inspection."),
    ("MEET-06", D(2025, 9, 15), None, ["kv07", pref(ERPADM)], "Abstimmung Stammdaten: Hessler-Preise in SAP auf -4 % umgestellt (gültig ab 15.09.)."),
    ("MEET-07", D(2025, 11, 12), "C4", [pref(KAM_M), "kv06"], "Vellmar: Weitergabe des höheren Legierungszuschlags besprochen."),
    ("MEET-08", D(2026, 1, 21), "C1", ["kv06", "kv07"], "Brennwald Jahresgespräch: +2,0 % und Bonus 2025."),
    ("MEET-09", D(2026, 3, 27), "C4", ["kv10", pref(KAM_M)], "Vellmar: Zertifikatslücke ISO 13485 bis zum Audit am 22.04."),
    ("MEET-10", D(2026, 9, 21), None, ["kv02", "kv03", "kv06"], "Kreditrisiko Kornmayer: offene Posten, Liefersperre vorbereitet."),
    ("MEET-11", D(2026, 10, 14), None, ["kv01", "kv02", "kv03"], "VERTRAULICH Geschäftsführung: Insolvenz Kornmayer, Wertberichtigung."),
    ("MEET-12", D(2026, 11, 25), None, ["kv03", "kv04", "kv05"], "Rechnungsprüfung November: Abweichungen zu Bestellungen und Wareneingängen."),
]
reus = [dict(id=i, fecha=d, contraparte=cp, participantes=ps, tipo="Termin", hecho=t, confidencial=t.startswith("VERTRAULICH"))
        for i, d, cp, ps, t in REU]
k = len(reus)
for d in [d for d in daterange(START, END) if d.weekday() == 0 and is_bd(d, HK)]:
    if rng.random() < 0.37:
        k += 1
        reus.append(dict(id=f"MEET-{k:02d}", fecha=d, contraparte=None, participantes=["kv08", "kv09", "kv11", "kv10"],
                         tipo="Produktionsbesprechung", hecho="Wochenplanung, Maschinenbelegung, Lieferrückstände", confidencial=False))
for (y, m) in MONTHS:
    k += 1
    reus.append(dict(id=f"MEET-{k:02d}", fecha=bdays(y, m)[min(5, len(bdays(y, m)) - 1)], contraparte=None,
                     participantes=["kv01", "kv02", "kv06", "kv08", "kv10"], tipo="Geschäftsleitungsrunde",
                     hecho="VERTRAULICH Monatszahlen, Umsatz und Deckungsbeitrag je Kunde, Personal", confidencial=True))
reus.sort(key=lambda r: r["fecha"])
for i, r in enumerate(reus, 1):
    r["id"] = f"MEET-{i:03d}"

EVENTOS = [(D(2025, 2, 1), "Brennwald +3.5% price increase in force (amendment 3)"),
           (D(2025, 3, 28), "Hessler amendment 2 signed: -4% on valve bodies from 1 Apr 2025"),
           (D(2025, 4, 1), "Hessler -4% in force by contract, not in SAP (overbilling starts)"),
           (D(2025, 5, 12), "Hessler complaint 8D-2025-007 (burrs, 1,840 parts scrapped)"),
           (D(2025, 7, 1), "Rheintal framework contract RV-2025-007 starts (scales, no steel surcharge); Brno starts"),
           (D(2025, 7, 15), f"Credit note {gu_h['num']} to Hessler for the complaint"),
           (first10["datum"], f"First Brno invoice {first10['num']} with German VAT; cancelled and reissued"),
           (D(2025, 9, 15), "Hessler -4% entered in SAP (no correction for April to mid-September)"),
           (D(2025, 10, 14), "IATF 16949 surveillance audit passed"),
           (D(2025, 10, 31), "First Rheintal invoice with a steel-surcharge line (not allowed by contract)"),
           (D(2025, 11, 1), "Edelstahl Brehm raises the alloy surcharge; passed on to Vellmar (allowed)"),
           (D(2026, 1, 1), "+2.5% price increase for customers without special terms"),
           (D(2026, 2, 1), "Brennwald +2.0%"),
           (D(2026, 2, 12), "Brennwald 2025 rebate (2%) credited"),
           (D(2026, 3, 1), f"{CUST[UNDER]['kurzname']}: 2026 price increase finally in SAP (Jan–Feb underbilled)"),
           (D(2026, 3, 14), "ISO 13485 certificate expires"),
           (D(2026, 4, 22), "ISO 13485 recertification: new certificate valid from today"),
           (D(2026, 7, 1), "ZUGFeRD invoices to the top 12 customers"),
           (D(2026, 8, 15), "Kornmayer stops paying"),
           (D(2026, 9, 17), "Bank-details fraud attempt (stahlkontor-sud.de), rejected"),
           (D(2026, 10, 8), "Spedition Ammertal bank details changed (legitimate, verified)"),
           (D(2026, 10, 9), "Delivery stop for Kornmayer"),
           (D(2026, 10, 12), "Kornmayer files for insolvency"),
           (D(2026, 11, 30), "End of data")]

# ---------------------------------------------------------------- answer key computations
over = []
for i in INVS:
    if i["tipo"] != "RE" or i.get("storniert"):
        continue
    for l in i["lines"]:
        if l["art"] == "teil" and l["preis_vertrag"] is not None and l["preis"] != l["preis_vertrag"]:
            over.append(dict(rechnung=i["num"], datum=i["datum"], kunde=i["kunde"], lieferschein=l["_dl"]["_del"]["num"],
                             lieferdatum=l["_dl"]["_del"]["datum"], art="Preis", artikel=l["item"]["code"],
                             kunden_teilenr=l["item"]["kunden_nr"], menge=l["menge"], preis_berechnet=l["preis"],
                             preis_vertrag=l["preis_vertrag"], differenz=l["betrag"] - l["betrag_vertrag"],
                             ursache="Hessler -4 % not in SAP until 15 Sep 2025" if i["kunde"] == "C2" else
                             ("2026 price increase entered late in SAP" if i["kunde"] == UNDER else "?")))
        if l["art"] == "mtz" and l["fehler"]:
            over.append(dict(rechnung=i["num"], datum=i["datum"], kunde=i["kunde"], lieferschein="", lieferdatum="", art="MTZ",
                             artikel=f"MTZ {l['mtz_klasse']}", kunden_teilenr="", menge=l["menge"], preis_berechnet=l["preis"],
                             preis_vertrag=ZERO, differenz=l["betrag"], ursache=l["fehler"]))
assert all(o["ursache"] != "?" for o in over), [o for o in over if o["ursache"] == "?"][:3]


def osum(pred):
    return sum((o["differenz"] for o in over if pred(o)), ZERO)


hess = osum(lambda o: o["kunde"] == "C2")
hess_credit_back = (h_line["preis"] - contract_price(CUST["C2"], HC, h_del["datum"], h_line["_sol"]["menge"])) * 1840
rhein25 = osum(lambda o: o["kunde"] == "C3" and o["datum"].year == 2025)
rhein_all = osum(lambda o: o["kunde"] == "C3")
under = osum(lambda o: o["kunde"] == UNDER)
scale_lines_2025 = [(i, l) for i in INVS if i["tipo"] == "RE" and i["datum"].year == 2025 for l in i["lines"]
                    if l["art"] == "teil" and l["preis_vertrag"] is not None and tier(CUST[i["kunde"]], l["_dl"]["_del"]["datum"], l["_dl"]["_sol"]["menge"]) > 1]
vellmar_mtz_2025 = sum((l["betrag"] for i in INVS if i["kunde"] == "C4" and i["tipo"] == "RE" and i["datum"].year == 2025
                        for l in i["lines"] if l["art"] == "mtz"), ZERO)
gap = [dl for dl in DELS if D(2026, 3, 14) <= dl["datum"] <= D(2026, 4, 21) and CUST[dl["kunde"]]["branche"] == "medical"]
rev2025 = sum((net_rev(c, 2025, False) for c in CUST), ZERO)
nov_mism = [i for i in SINV if i["abweichung"] in ("menge", "preis", "ohne_bestellnr") and i["datum"] >= D(2026, 11, 1)]

# ---------------------------------------------------------------- write
def iso(x):
    return x.isoformat() if hasattr(x, "isoformat") else x


os.makedirs(OUT, exist_ok=True)
n = {}
write_json(OUT, "empresa.json", COMPANY)
n["empresa"] = 1
n["empleados"] = write_csv(OUT, "empleados.csv", [dict(
    personalnummer=s["pn"], org_id=s["org_id"] or "", name=s["name"], geschlecht="w" if s["female"] else "m",
    geburtsdatum=s["geburtsdatum"], abteilung=s["abteilung"], team=s["team"], position=s["position"],
    vorgesetzter=s["vorgesetzter"], eintritt=s["eintritt"], austritt=s["austritt"], austrittsgrund=s["austrittsgrund"],
    ersetzt=s.get("ersetzt"), vertragsart=s["vertragsart"], wochenstunden=s["hours"], schicht=s["schicht"],
    entgeltgruppe={"AT": "AT", "GF": "GF-Vertrag", "AZUBI": "Ausbildung"}.get(s["grade"], f"EG {s['grade']}"),
    kostenstelle=s["kostenstelle"], standort="Reutlingen") for s in sorted(EMP, key=lambda s: s["pn"])])
n["gehaelter"] = write_csv(OUT, "gehaelter.csv", SAL)
n["gehaltsanpassungen_2026"] = write_csv(OUT, "gehaltsanpassungen_2026.csv", GEHALT26)
n["abwesenheiten"] = write_csv(OUT, "abwesenheiten.csv", ABS)
cust_fields = ["code", "sap_code", "datev_konto", "datev_abweichend", "name", "kurzname", "hubspot_id", "hubspot_sap_feld",
               "strasse", "plz", "ort", "land", "ust_id", "steuer", "branche", "key_account", "key_account_name",
               "zahlungsbedingung", "sammelrechnung", "mtz_erlaubt", "staffelpreise", "bonus_pct", "rahmenvertrag",
               "zugferd_ab", "domain", "sprache", "aktiv_ab", "aktiv_bis", "zahler_iban", "umsatz_2025_netto"]
n["clientes"] = write_csv(OUT, "clientes.csv", [dict(
    code=c["code"], sap_code=f"K{c['sap']}", datev_konto=c["datev"], datev_abweichend=c["datev_abweichend"], name=c["name"],
    kurzname=c["kurzname"], hubspot_id=c["hubspot_id"], hubspot_sap_feld=c["hubspot_sap_feld"], strasse=c["strasse"],
    plz=c["plz"], ort=c["ort"], land=c["land"], ust_id=c["ust_id"], steuer=c["steuer"], branche=c["branche"],
    key_account=c["kam"], key_account_name=pname(c["kam"]), zahlungsbedingung=c["zahlungsbedingung"],
    sammelrechnung=c["sammelrechnung"], mtz_erlaubt=c["mtz"], staffelpreise=c["staffel"],
    bonus_pct=(c["bonus"] * 100) if c["bonus"] else None, rahmenvertrag=c.get("rahmenvertrag"), zugferd_ab=c["zugferd_ab"],
    domain=c["domain"], sprache=c["sprache"], aktiv_ab=c["aktiv_ab"] if c["aktiv_ab"] > START else None,
    aktiv_bis=c["aktiv_bis"] if c["aktiv_bis"] < END else None, zahler_iban=fmt_iban(c["iban_zahler"]),
    umsatz_2025_netto=rev25[c["code"]]) for c in CUST.values()], cust_fields)
n["contratos"] = write_csv(OUT, "contratos.csv", CONTRACTS)
n["articulos"] = write_csv(OUT, "articulos.csv", [dict(
    artikel=it["code"], familie=it["fam"], bezeichnung=it["desc"], werkstoff=it["material"], werkstoffgruppe=it["mclass"],
    gewicht_kg=it["gewicht"], kunde=it["kunde"], kunden_teilenr=it["kunden_nr"], zeichnungsrevision=it["revision"],
    grundpreis_2025=it["p0"], herstellkosten=it["kosten"], serienstart=it["start"] if it["start"] > START else None) for it in ITEMS])
pr = []
for it in ITEMS:
    c = CUST[it["kunde"]]
    for src in (False, True):
        for f, p in periods(c, it, src):
            pr.append(dict(quelle="SAP (OSPP/SPP1)" if src else "Vertrag", kunde=c["code"], artikel=it["code"], gueltig_ab=f,
                           grundpreis=p, staffel=SC if c["staffel"] else ""))
n["precios"] = write_csv(OUT, "precios.csv", pr)
n["mtz_tarifas"] = write_csv(OUT, "mtz_tarifas.csv", [dict(
    monat=f"{y}-{m:02d}", legierungszuschlag_14305_lieferant=LZ[(y, m)], stahlzuschlag_lieferant=SZ[(y, m)],
    mtz_kunde_edelstahl=MTZ_RATE["edelstahl"][(y, m)], mtz_kunde_stahl=MTZ_RATE["stahl"][(y, m)]) for (y, m) in MONTHS])
n["lieferabrufe"] = write_csv(OUT, "lieferabrufe.csv", ABRUFE)
n["pedidos_venta"] = write_csv(OUT, "pedidos_venta.csv", [dict(
    auftrag=so["num"], datum=so["datum"], kunde=so["kunde"], typ=so["typ"], kunden_bestellnr=so["kunden_bestellnr"],
    angebot=so.get("angebot"), positionen=len(so["lines"])) for so in sorted(SOS, key=lambda x: x["num"])])
n["pedidos_venta_lineas"] = write_csv(OUT, "pedidos_venta_lineas.csv", [dict(
    auftrag=so["num"], pos=l["pos"], artikel=l["item"]["code"], kunden_teilenr=l["item"]["kunden_nr"], menge=l["menge"],
    geliefert=l["geliefert"], status=l["status"]) for so in sorted(SOS, key=lambda x: x["num"]) for l in so["lines"]])
n["entregas"] = write_csv(OUT, "entregas.csv", [dict(
    lieferschein=dl["num"], datum=dl["datum"], kunde=dl["kunde"], kostenlos=dl["kostenlos"],
    auftraege=sorted({l["_sol"]["_so"]["num"] for l in dl["lines"]}),
    gewicht_kg=q3(sum((l["menge"] * l["item"]["gewicht"] for l in dl["lines"]), ZERO)),
    spediteur="Spedition Ammertal GmbH" if CUST[dl["kunde"]]["land"] != "DE" or dl["kunde"] in [f"C{i}" for i in range(1, 11)] else rng.choice(["Spedition Ammertal GmbH", "Albkurier GmbH"]))
    for dl in sorted(DELS, key=lambda x: x["num"])])
n["entregas_lineas"] = write_csv(OUT, "entregas_lineas.csv", [dict(
    lieferschein=dl["num"], auftrag=l["_sol"]["_so"]["num"], auftrag_pos=l["_sol"]["pos"], artikel=l["item"]["code"],
    kunden_teilenr=l["item"]["kunden_nr"], revision=l["item"]["revision"], menge=l["menge"])
    for dl in sorted(DELS, key=lambda x: x["num"]) for l in dl["lines"]])
doc_fields = ["beleg", "art", "datum", "kunde", "kunden_bestellnr", "lieferscheine", "netto", "ust_satz", "ust", "brutto",
              "faellig", "skonto_bis", "format", "bezug", "grund", "steuertext", "bezahlt", "skonto", "offen", "status", "fehler"]
n["facturas_venta"] = write_csv(OUT, "facturas_venta.csv", [dict(
    beleg=i["num"], art=i["tipo"], datum=i["datum"], kunde=i["kunde"],
    kunden_bestellnr=sorted({dl["lines"][0]["_sol"]["_so"]["kunden_bestellnr"] for dl in i["dels"]}) if i["tipo"] == "RE" else "",
    lieferscheine=[dl["num"] for dl in i["dels"]] if i["tipo"] == "RE" else [], netto=i["netto"], ust_satz=i["ust_satz"],
    ust=i["ust"], brutto=i["brutto"], faellig=i["faellig"], skonto_bis=i["skonto_bis"], format=i["format"],
    bezug=i["bezug"]["num"] if i["bezug"] else "", grund=i["grund"], steuertext=i["text"], bezahlt=i["bezahlt"],
    skonto=i["skonto"], offen=i["offen"], status=i["status"], fehler=i["fehler"])
    for i in sorted(INVS, key=lambda x: (x["datum"], x["num"]))], doc_fields)
n["facturas_venta_lineas"] = write_csv(OUT, "facturas_venta_lineas.csv", [dict(
    beleg=i["num"], art=i["tipo"], pos=k_ + 1, zeilenart=l["art"], artikel=l["item"]["code"] if l["item"] else "",
    kunden_teilenr=l["item"]["kunden_nr"] if l["item"] else "", text=l.get("text") or (l["item"]["desc"] if l["item"] else f"Materialteuerungszuschlag {l['mtz_klasse']}"),
    lieferschein=l["_dl"]["_del"]["num"] if l["_dl"] else "", menge=l["menge"], einzelpreis=l["preis"], betrag=l["betrag"],
    preis_vertrag=l["preis_vertrag"], betrag_vertrag=l["betrag_vertrag"], fehler=l["fehler"])
    for i in sorted(INVS, key=lambda x: x["num"]) for k_, l in enumerate(i["lines"])])
n["cobros"] = write_csv(OUT, "cobros.csv", [dict(
    zahlung=p["nr"], datum=p["datum"], kunde=p["kunde"], betrag=p["betrag"], zahler=p["zahler"], zahler_iban=p["zahler_iban"],
    verwendungszweck=p["verwendungszweck"], zahlungsavis=p["avis"]) for p in PAY_IN])
n["cobros_aplicaciones"] = write_csv(OUT, "cobros_aplicaciones.csv", APL_IN)
n["reclamaciones_8d"] = write_csv(OUT, "reclamaciones_8d.csv", [dict(
    nr=r["nr"], datum=r["datum"], kunde=r["kunde"], artikel=r["artikel"], kunden_teilenr=r["kunden_teilenr"],
    lieferschein=r["lieferschein"]["num"], fehler=r["fehler"], menge_betroffen=r["menge_betroffen"], ergebnis=r["ergebnis"],
    gutschrift=r["gutschrift"]["num"] if r["gutschrift"] else "", ersatzlieferung=r["ersatz"]["num"] if r["ersatz"] else "",
    abgeschlossen=r["abgeschlossen"], bearbeiter=r["bearbeiter"]) for r in COMPL])
n["informes_primera_muestra"] = write_csv(OUT, "informes_primera_muestra.csv", EMPB)
n["proveedores"] = write_csv(OUT, "proveedores.csv", [dict(
    code=s["code"], sap_code=f"L{s['sap']}", datev_konto=s["datev"], name=s["name"], gruppe=s["gruppe"], plz=s["plz"],
    ort=s["ort"], land=s["land"], ust_id=s["ust_id"], iban=fmt_iban(s["iban"]), domain=s["domain"],
    zahlungsziel_tage=s["ziel"], skonto_2pct_14_tage=s["skonto"], lastschrift=s["lastschrift"], mit_bestellung=s["po"],
    sammelrechnung=s["sammel"], rechnungsformat=s["format"], nennt_bestellnr=s["nennt_bestellnr"]) for s in SUP])
n["pedidos_compra"] = write_csv(OUT, "pedidos_compra.csv", [dict(
    bestellung=po["num"], datum=po["datum"], lieferant=po["lief"], pos=pl["pos"], text=pl["text"], einheit=pl["einheit"],
    menge=pl["menge"], preis=pl["preis"], erhalten=pl["erhalten"]) for po in sorted(POS, key=lambda x: x["num"]) for pl in po["lines"]])
n["recepciones"] = write_csv(OUT, "recepciones.csv", [dict(
    wareneingang=g["num"], datum=g["datum"], lieferant=g["lief"], bestellung=g["_po"]["num"], pos=gl["_pl"]["pos"],
    text=gl["_pl"]["text"], einheit=gl["_pl"]["einheit"], menge=gl["menge"]) for g in sorted(GRS, key=lambda x: x["num"]) for gl in g["lines"]])
n["facturas_compra"] = write_csv(OUT, "facturas_compra.csv", [dict(
    sap_beleg=i["num"], lieferant=i["lief"], lieferant_re_nr=i["re_nr"], typ=i["typ"], datum=i["datum"], eingang=i["eingang"],
    format=i["format"], bestellungen=[p["num"] for p in i["pos"]], wareneingaenge=[g["num"] for g in i["grs"]],
    bestellnr_angegeben=i["bestellnr_angegeben"], netto=i["netto"], ust_satz=i["ust_satz"], ust=i["ust"], brutto=i["brutto"],
    faellig=i["faellig"], skonto_bis=i["skonto_bis"], hinweis=i["hinweis"], abweichung=i["abweichung"],
    abweichung_detail=i["abweichung_detail"], ueberbetrag=i["ueberbetrag"],
    korrektur_von=i["korrektur_von"]["num"] if i["korrektur_von"] else "", duplikat_von=i["duplikat_von"]["num"] if i["duplikat_von"] else "",
    status=i["status_ende"], gebucht_am=i["gebucht_am"], bezahlt_am=i["bezahlt_am"], zahlbetrag=i["zahlbetrag"],
    skonto_gezogen=i["skonto_gezogen"], skonto_verloren=i["skonto_verloren"]) for i in SINV])
n["facturas_compra_lineas"] = write_csv(OUT, "facturas_compra_lineas.csv", [dict(
    sap_beleg=i["num"], pos=k_ + 1, text=l["text"], einheit=l["einheit"], menge=l["menge"], preis=l["preis"], betrag=l["betrag"],
    bestellung=l["bestellung"]["num"] if l["bestellung"] else "", wareneingang=l["we"]["num"] if l["we"] else "")
    for i in SINV for k_, l in enumerate(i["lines"])])
n["pagos"] = write_csv(OUT, "pagos.csv", [dict(
    zahlung=p["nr"], datum=p["datum"], lieferant=p["lief"], richtung=p["richtung"], art=p["art"], iban=p["iban"],
    betrag=p["betrag"], belege=[b["num"] for b in p["belege"]]) for p in PAY_OUT])
n["cambios_bancarios"] = write_csv(OUT, "cambios_bancarios.csv", BANKCHG)
n["software_abos"] = write_csv(OUT, "software_abos.csv", SOFT)
n["certificados"] = write_csv(OUT, "certificados.csv", CERT)
n["certificados_material"] = write_csv(OUT, "certificados_material.csv", [dict(
    wareneingang=r["wareneingang"]["num"], lieferant=r["lieferant"], datum=r["datum"], material=r["material"],
    schmelze=r["schmelze"], zeugnis=r["zeugnis"], norm=r["norm"], abgelegt=r["abgelegt"]) for r in MATCERT])
n["datev_konten"] = write_csv(OUT, "datev_konten.csv", [dict(sap_code=f"K{c['sap']}", datev_konto=c["datev"], name=c["name"],
                                                            abweichend=c["datev_abweichend"]) for c in CUST.values()] +
                              [dict(sap_code=f"L{s['sap']}", datev_konto=s["datev"], name=s["name"], abweichend=False) for s in SUP])
n["hubspot_empresas"] = write_csv(OUT, "hubspot_empresas.csv", HS_CO)
n["hubspot_contactos"] = write_csv(OUT, "hubspot_contactos.csv", HS_CT)
n["hubspot_deals"] = write_csv(OUT, "hubspot_deals.csv", [{k_: v for k_, v in d.items() if not k_.startswith("_")} for d in DEALS])
n["ofertas"] = write_csv(OUT, "ofertas.csv", [dict(angebot=q["nr"], datum=q["datum"], deal_id=q["deal"]["deal_id"], firma=q["firma"],
                                                   betreff=q["deal"]["name"], betrag=q["betrag"], gueltig_bis=q["gueltig_bis"],
                                                   status=q["status"], erstellt_von=q["erstellt_von"], kalkuliert_von=q["kalkuliert_von"]) for q in QUOTES])
n["hechos_correo"] = write_csv(OUT, "hechos_correo.csv", hilos)
n["reuniones"] = write_csv(OUT, "reuniones.csv", reus)
n["eventos"] = write_csv(OUT, "eventos.csv", [dict(fecha=d, evento=e) for d, e in sorted(EVENTOS)])
n["diferencias_precio_contrato"] = write_csv(OUT, "diferencias_precio_contrato.csv", over)

summary = dict(
    revenue_2025_net_eur=str(rev2025),
    revenue_2025_by_industry={b: str(sum((rev25[c["code"]] for c in CUST.values() if c["branche"] == b), ZERO))
                              for b in ("automotive", "hydraulics", "mechanical", "medical")},
    top10_share_2025=str(round(sum((rev25[f"C{i}"] for i in range(1, 11)), ZERO) / rev2025, 4)),
    revenue_2025_top10={f"C{i}": str(rev25[f"C{i}"]) for i in range(1, 11)},
    sample_question_overbilled_2025={
        "C2 Hessler (valve bodies, deliveries 1 Apr – 14 Sep 2025)": str(hess),
        "C2 Hessler, of which refunded through the complaint credit note (1,840 parts credited at the old price)": str(money(hess_credit_back)),
        "C3 Rheintal (steel surcharge, Oct–Dec 2025)": str(rhein25),
        "total": str(hess + rhein25),
        "must_not_include": {"scale_price_lines_2025": len(scale_lines_2025), "vellmar_mtz_2025_allowed": str(vellmar_mtz_2025)}},
    rheintal_mtz_oct2025_nov2026=str(rhein_all),
    underbilled_c11_jan_feb_2026=str(-under),
    kornmayer_open_at_end_gross=str(KORN_OPEN),
    kornmayer_open_invoices=[i["num"] for i in INVS if i["kunde"] == "C6" and i["tipo"] == "RE" and i["offen"] > 0],
    iso13485_gap_deliveries_medical=[dict(lieferschein=dl["num"], datum=str(dl["datum"]), kunde=dl["kunde"]) for dl in gap],
    customer_open_items_at_end_gross=str(sum((i["offen"] for i in INVS if i["tipo"] == "RE"), ZERO)),
    supplier_invoices=len(SINV),
    supplier_mismatches={t: sum(1 for i in SINV if i["abweichung"] == t) for t in ("menge", "preis", "ohne_bestellnr", "duplikat")},
    supplier_mismatches_nov_2026=[dict(beleg=i["num"], lieferant=i["lief"], re_nr=i["re_nr"], abweichung=i["abweichung"],
                                       detail=i["abweichung_detail"]) for i in nov_mism],
    supplier_overpaid_unnoticed=str(sum((i["ueberbetrag"] for i in SINV if i["status"] == "gebucht (Abweichung nicht bemerkt)" and i["bezahlt_am"]), ZERO)),
    supplier_paid_twice=dict(beleg=paid_twice["num"], original=paid_twice["duplikat_von"]["num"], betrag=str(paid_twice["brutto"]),
                             bezahlt=bool(paid_twice.get("bezahlt_am"))),
    skonto_lost_eur=str(sum((i["skonto_verloren"] for i in SINV), ZERO)),
    skonto_lost_count=sum(1 for i in SINV if i["skonto_verloren"] > 0),
    skonto_eligible_paid=sum(1 for i in SINV if i["sup"]["skonto"] and i["bezahlt_am"]),
    incoming_formats={f: sum(1 for i in SINV if i["format"] == f) for f in ("XRechnung", "ZUGFeRD", "PDF (E-Mail)", "Papier (Scan)")},
    outgoing_zugferd=sum(1 for i in INVS if i["format"].startswith("ZUGFeRD")),
    top12_zugferd=TOP12,
    headcount_at_end=sum(1 for s in EMP if s["eintritt"] <= END and not (s["austritt"] and s["austritt"] < END)),
    leavers=sum(1 for s in EMP if s["austritt"]),
    counts=n,
)
assert summary["headcount_at_end"] == 250
write_json(OUT, "_resumen.json", summary)
print(json.dumps({k_: summary[k_] for k_ in ("revenue_2025_net_eur", "revenue_2025_by_industry", "top10_share_2025",
                                             "sample_question_overbilled_2025", "rheintal_mtz_oct2025_nov2026",
                                             "underbilled_c11_jan_feb_2026", "kornmayer_open_at_end_gross",
                                             "supplier_invoices", "supplier_mismatches", "supplier_overpaid_unnoticed",
                                             "supplier_paid_twice", "skonto_lost_eur", "skonto_lost_count",
                                             "skonto_eligible_paid", "incoming_formats", "outgoing_zugferd",
                                             "headcount_at_end", "leavers")}, indent=1, ensure_ascii=False))
print("gap deliveries:", len(gap), " complaints:", len(COMPL), " credit notes:", sum(1 for i in INVS if i["tipo"] == "GU"))
print("rows:", n)
