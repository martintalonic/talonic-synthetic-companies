#!/usr/bin/env python3
"""Ground truth for 09 Lindqvist Nordic Group AB (see _CONTROL/ficha.md).

Five companies (NG parent, SE, DE, ES, UK), each with its own books in its own chart, currency and system; the
intercompany flows between them; daily and monthly exchange rates; the group consolidation in SEK and the monthly
intercompany reconciliation. Writes CSV/JSON tables to 09 .../_CONTROL/verdad.
Deterministic (fixed seed), standard library only.
Usage: python3 _COMUN/generadores/verdad_09_lindqvist.py [EMPRESAS_ROOT]
"""
import json
import math
import os
import random
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import D, TD, months, add_months, month_end, iban, de_vat, at_uid, write_csv, write_json, default_root  # noqa: E402

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else default_root(__file__)
OUT = os.path.join(ROOT, "09 Lindqvist Nordic Group - Suecia", "_CONTROL", "verdad")
SEED = 92026

# ---------------------------------------------------------------- period (a parameter: extend by changing these)
PERIOD = months(2026, 6, 2026, 11)          # months handed over
PRE = months(2026, 3, 2026, 5)              # earlier months, only for the items still open at the opening date
START, END = D(2026, 6, 1), D(2026, 11, 30)
OPEN_DATE = D(2026, 5, 31)
TODAY = D(2026, 12, 7)
FY = ("2026-06-01", "2027-05-31")
Q2 = Decimal("0.01")
Z = Decimal("0")


def q(x, n=2):
    return Decimal(str(x)).quantize(Decimal(1).scaleb(-n), ROUND_HALF_UP)


def R(*k):
    """A random generator per item, independent of the order of generation."""
    return random.Random("|".join(map(str, (SEED,) + k)))


def ym(d):
    return (d.year, d.month)


def ymk(d):
    return f"{d.year}-{d.month:02d}"


# ---------------------------------------------------------------- calendars
def _hol(*xs):
    return {D(*x) for x in xs}


HOL = {
    "SE": _hol((2026, 1, 1), (2026, 1, 6), (2026, 4, 3), (2026, 4, 6), (2026, 5, 1), (2026, 5, 14), (2026, 6, 19),
               (2026, 12, 24), (2026, 12, 25), (2026, 12, 31)),
    "DE": _hol((2026, 1, 1), (2026, 4, 3), (2026, 4, 6), (2026, 5, 1), (2026, 5, 14), (2026, 5, 25), (2026, 12, 25),
               (2026, 12, 26)),
    "ES": _hol((2026, 1, 1), (2026, 1, 6), (2026, 3, 19), (2026, 4, 3), (2026, 4, 6), (2026, 5, 1), (2026, 6, 24),
               (2026, 10, 9), (2026, 10, 12), (2026, 12, 8), (2026, 12, 25)),
    "UK": _hol((2026, 1, 1), (2026, 4, 3), (2026, 4, 6), (2026, 5, 4), (2026, 5, 25), (2026, 8, 31), (2026, 12, 25),
               (2026, 12, 28)),
}
HOL["NG"] = HOL["SE"]


def is_bd(d, c="SE"):
    return d.weekday() < 5 and d not in HOL[c]


def next_bd(d, c="SE"):
    while not is_bd(d, c):
        d += TD(days=1)
    return d


def prev_bd(d, c="SE"):
    while not is_bd(d, c):
        d -= TD(days=1)
    return d


def last_bd(y, m, c="SE"):
    return prev_bd(month_end(y, m), c)


def bdays(y, m, c="SE"):
    d, out = D(y, m, 1), []
    while d.month == m:
        if is_bd(d, c):
            out.append(d)
        d += TD(days=1)
    return out


def nth_bd(y, m, n, c="SE"):
    return bdays(y, m, c)[n - 1]


def weekdays_in(y, m, wd, c="SE"):
    """Business days of the month that fall on weekday wd (0 = Monday); a holiday moves to the next business day."""
    out = []
    d = D(y, m, 1)
    while d.month == m:
        if d.weekday() == wd:
            x = next_bd(d, c)
            if x.month == m:
                out.append(x)
        d += TD(days=1)
    return out


# ---------------------------------------------------------------- exchange rates (fictional fixing)
# Kattegatt Bank AB publishes a daily mid fixing at 16:00 CET. P&L in the consolidation uses the monthly average of the
# daily fixings, the balance sheet the last fixing of the month (dagskurs = fixing of the day before 16:00 is not used).
def _fx_series():
    r = R("fx")
    d, eur, gbp = D(2026, 2, 2), 11.0420, 12.7710
    out = {}
    # mean-reverting walk around a monthly path close to the real 2026 trend (EUR firm, GBP softening in autumn)
    tgt_e = {2: 11.05, 3: 11.02, 4: 10.98, 5: 10.96, 6: 10.99, 7: 11.06, 8: 11.12, 9: 11.15, 10: 11.10, 11: 11.08, 12: 11.07}
    tgt_g = {2: 12.78, 3: 12.80, 4: 12.84, 5: 12.81, 6: 12.79, 7: 12.74, 8: 12.70, 9: 12.62, 10: 12.55, 11: 12.58, 12: 12.60}
    while d <= D(2026, 12, 11):
        if is_bd(d, "SE"):
            eur = eur * (1 + r.gauss(0, 0.0018)) + 0.08 * (tgt_e[d.month] - eur)
            gbp = gbp * (1 + r.gauss(0, 0.0022)) + 0.08 * (tgt_g[d.month] - gbp)
            out[d] = (q(eur, 4), q(gbp, 4))
        d += TD(days=1)
    return out


FX = _fx_series()


def rate(d, ccy):
    """SEK per unit of ccy at the fixing of d (or the last fixing before it)."""
    if ccy == "SEK":
        return Decimal(1)
    while d not in FX:
        d -= TD(days=1)
    return FX[d][0 if ccy == "EUR" else 1]


def m_avg(y, m, ccy):
    if ccy == "SEK":
        return Decimal(1)
    xs = [v[0 if ccy == "EUR" else 1] for k, v in FX.items() if (k.year, k.month) == (y, m)]
    return q(sum(xs) / len(xs), 4)


def m_close(y, m, ccy):
    return rate(month_end(y, m), ccy)


BUDGET_RATE = {"SEK": Decimal(1), "EUR": Decimal("11.10"), "GBP": Decimal("12.80")}
# Banco de Levante's selling rate that Spain used for the one invoice in SEK (trap T06)
ES_BANK_SEK_RATE = Decimal("11.2350")


# ---------------------------------------------------------------- identifiers with valid check digits
def luhn(s):
    tot = 0
    for i, ch in enumerate(reversed(s)):
        v = int(ch)
        if i % 2 == 0:
            v *= 2
            v = v - 9 if v > 9 else v
        tot += v
    return str((10 - tot % 10) % 10)


def se_orgnr(r, pre="556"):
    b = pre + str(r.randint(100000, 999999))
    return b + luhn(b)


def fmt_orgnr(o):
    return o[:6] + "-" + o[6:]


def dk_cvr(r):
    while True:
        d = [r.randint(1, 9)] + [r.randint(0, 9) for _ in range(6)]
        s = sum(x * w for x, w in zip(d, [2, 7, 6, 5, 4, 3, 2]))
        c = (11 - s % 11) % 11
        if c < 10:
            return "DK" + "".join(map(str, d)) + str(c)


def fi_ytunnus(r):
    while True:
        d = [r.randint(0, 9) for _ in range(7)]
        s = sum(x * w for x, w in zip(d, [7, 9, 10, 5, 8, 4, 2])) % 11
        if s == 1:
            continue
        c = 0 if s == 0 else 11 - s
        return "FI" + "".join(map(str, d)) + str(c)


def no_orgnr(r):
    while True:
        d = [9] + [r.randint(0, 9) for _ in range(7)]
        s = sum(x * w for x, w in zip(d, [3, 2, 7, 6, 5, 4, 3, 2])) % 11
        c = 0 if s == 0 else 11 - s
        if c < 10:
            return "NO" + "".join(map(str, d)) + str(c) + "MVA"


def pl_nip(r):
    while True:
        d = [r.randint(1, 9)] + [r.randint(0, 9) for _ in range(8)]
        c = sum(x * w for x, w in zip(d, [6, 5, 7, 2, 3, 4, 5, 6, 7])) % 11
        if c < 10:
            return "PL" + "".join(map(str, d)) + str(c)


def nl_btw(r):
    while True:
        d = [r.randint(1, 9)] + [r.randint(0, 9) for _ in range(7)]
        c = sum(x * w for x, w in zip(d, [9, 8, 7, 6, 5, 4, 3, 2])) % 11
        if c < 10:
            return "NL" + "".join(map(str, d)) + str(c) + "B01"


def es_cif(r, letter="B"):
    d = [r.randint(0, 9) for _ in range(7)]
    a = sum(d[i] for i in (1, 3, 5))
    b = 0
    for i in (0, 2, 4, 6):
        x = d[i] * 2
        b += x // 10 + x % 10
    c = (10 - (a + b) % 10) % 10
    return letter + "".join(map(str, d)) + (str(c) if letter in "ABEH" else "JABCDEFGHI"[c])


def pt_nif(r):
    while True:
        d = [5] + [r.randint(0, 9) for _ in range(7)]
        s = sum(x * w for x, w in zip(d, [9, 8, 7, 6, 5, 4, 3, 2])) % 11
        c = 0 if s < 2 else 11 - s
        return "PT" + "".join(map(str, d)) + str(c)


def gb_vat(r):
    d = [r.randint(1, 9)] + [r.randint(0, 9) for _ in range(6)]
    s = sum(x * w for x, w in zip(d, [8, 7, 6, 5, 4, 3, 2]))
    return "GB" + "".join(map(str, d)) + f"{(-s) % 97:02d}"


def ie_vat(r):
    d = [r.randint(0, 9) for _ in range(7)]
    s = sum(x * w for x, w in zip(d, [8, 7, 6, 5, 4, 3, 2]))
    return "IE" + "".join(map(str, d)) + "WABCDEFGHIJKLMNOPQRSTUV"[s % 23]


def bankgiro(r):
    b = str(r.randint(500000, 599999))
    s = b + luhn(b)
    return s[:3] + "-" + s[3:]


def es_iban(bank, branch, acct):
    w = [1, 2, 4, 8, 5, 10, 9, 7, 3, 6]

    def dc(s):
        v = 11 - sum(int(a) * b for a, b in zip(s.zfill(10), w)) % 11
        return {10: 1, 11: 0}.get(v, v)
    return iban("ES", f"{bank}{branch}{dc('00' + bank + branch)}{dc(acct)}{acct}")


def vat_for(cc, r):
    return {"SE": lambda: "SE" + se_orgnr(r, r.choice(["556", "556", "559"])) + "01", "DK": lambda: dk_cvr(r),
            "FI": lambda: fi_ytunnus(r), "NO": lambda: no_orgnr(r), "DE": lambda: de_vat(r), "AT": lambda: at_uid(r),
            "PL": lambda: pl_nip(r), "NL": lambda: nl_btw(r), "ES": lambda: "ES" + es_cif(r, r.choice("BBBA")),
            "PT": lambda: pt_nif(r), "GB": lambda: gb_vat(r), "IE": lambda: ie_vat(r)}[cc]()


# ---------------------------------------------------------------- the companies
CO = {
    "NG": dict(code="NG", name="Lindqvist Nordic Group AB", country="SE", ccy="SEK", system="Fortnox",
               orgnr="556352-1508", vat="SE556352150801", bankgiro="560-4822", bank="Kattegatt Bank AB",
               iban=None, bban="96500000043117622093", bic="KTGBSESS", street="Exportgatan 46", zip="422 46",
               city="Hisings Backa", city_en="Gothenburg", phone="+46 31 708 42 00", domain="lindqvistgroup.se",
               founded="1987", share_capital=Decimal("10000000"), fortnox_db="LQNG"),
    "SE": dict(code="SE", name="Lindqvist Sverige AB", country="SE", ccy="SEK", system="Fortnox",
               orgnr="559892-3323", vat="SE559892332301", bankgiro="534-1235", bank="Kattegatt Bank AB",
               iban=None, bban="96500000043117631085", bic="KTGBSESS", street="Exportgatan 46", zip="422 46",
               city="Hisings Backa", city_en="Gothenburg", phone="+46 31 708 42 00", domain="lindqvistgroup.se",
               founded="2017", share_capital=Decimal("5000000"), fortnox_db="LQSE"),
    "DE": dict(code="DE", name="Lindqvist Deutschland GmbH", country="DE", ccy="EUR", system="SAP",
               vat="DE237428620", hrb="HRB 118452", court="Amtsgericht Hamburg", stnr="47/731/02286",
               bank="Elbufer Bank AG", iban="DE87 2013 0412 6022 2445 66", bic="ELBUDEHHXXX",
               street="Billbrookdeich 210", zip="22113", city="Hamburg", phone="+49 40 7325 118-0",
               domain="lindqvist-group.de", founded="2011", share_capital=Decimal("2500000"), bukrs="LQDE",
               gf=["Jens Hartmann", "Karin Andersson"]),
    "ES": dict(code="ES", name="Lindqvist Ibérica S.L.", country="ES", ccy="EUR", system="PDF",
               vat="ESB21726617", nif="B21726617", bank="Banco de Levante S.A.",
               iban="ES86 3187 0412 3068 8204 2008", bic="BLEVESVVXXX", bank2="Caixa Turia S.C.C.",
               iban2="ES96 2114 0711 2931 9104 8774", bic2="CXTUESV1XXX",
               street="Calle Ciudad de Sevilla, 27 (Pol. Ind. Fuente del Jarro)", zip="46988", city="Paterna",
               province="Valencia", phone="+34 961 327 450", domain="lindqvist.es", founded="2019",
               share_capital=Decimal("600000"), registro="Registro Mercantil de Valencia, Tomo 10.412, Folio 87, Hoja V-178.233"),
    "UK": dict(code="UK", name="Lindqvist UK Ltd", country="GB", ccy="GBP", system="Sage",
               vat="GB234799329", crn="10284417", bank="Pennine & Mersey Bank plc", sort_code="30-96-34",
               account_no="13620776", iban="GB79 PMBK 3096 3413 6207 76", bic="PMBKGB2M",
               street="Unit 7, Westinghouse Road, Trafford Park", zip="M17 1PG", city="Manchester",
               phone="+44 161 872 4410", domain="lindqvist.co.uk", founded="2016", share_capital=Decimal("1000000")),
}
for _k in ("NG", "SE"):
    _i = iban("SE", CO[_k]["bban"])
    CO[_k]["iban"] = " ".join(_i[j:j + 4] for j in range(0, len(_i), 4))
CCY = {k: v["ccy"] for k, v in CO.items()}
CAL = {"NG": "SE", "SE": "SE", "DE": "DE", "ES": "ES", "UK": "UK"}
HEADCOUNT = {"NG": 15, "SE": 248, "DE": 155, "ES": 83, "UK": 99}

# ---------------------------------------------------------------- people (from the org chart)
ORGJ = json.load(open(os.path.join(ROOT, "_COMUN", "organigramas.json"), encoding="utf-8"))["companies"]["09"]
PEOPLE = {p[0]: {"id": p[0], "name": p[1], "title": p[2]} for p in ORGJ["people"]}


def staff_email(pid):
    name = PEOPLE[pid]["name"]
    t = str.maketrans("åäöéíáóúüñ", "aaoeiaouun")
    first, last = name.lower().translate(t).split()[0], name.lower().translate(t).split()[-1]
    dom = {"lq08": "lindqvist-group.de", "lq09": "lindqvist-group.de", "lq10": "lindqvist.es", "lq11": "lindqvist.es",
           "lq12": "lindqvist.co.uk", "lq13": "lindqvist.co.uk"}.get(pid, "lindqvistgroup.se")
    return f"{first}.{last}@{dom}"


# ---------------------------------------------------------------- customers
# Name parts per country; every company is fictional.
SE_TOWNS = ["Alingsås", "Trollhättan", "Borås", "Uddevalla", "Lidköping", "Skövde", "Vänersborg", "Mölndal", "Kungälv",
            "Stenungsund", "Falkenberg", "Halmstad", "Varberg", "Kungsbacka", "Ulricehamn", "Mariestad", "Jönköping",
            "Karlstad", "Åmål", "Lerum", "Tidaholm", "Falköping", "Strömstad", "Lysekil", "Hjo", "Gislaved", "Värnamo",
            "Ljungskile", "Tanum", "Svenljunga", "Herrljunga", "Vara", "Grästorp", "Bengtsfors", "Säffle", "Laholm"]
SE_TRADE = ["Mekaniska Verkstad", "Pressgjuteri", "Maskinservice", "Pappersbruk", "Plåtslageri", "Hydraulik",
            "Förpackningsteknik", "Industriservice", "Gjuteri", "Verktyg", "Bruk", "Livsmedelsteknik", "Transportband",
            "Svets & Montage", "Sågverk", "Plast", "Underhåll", "Automation", "Kvarn", "Elmotor", "Smide", "Lackering",
            "Betong", "Snickerifabrik", "Fjäderfabrik", "Valsverk", "Pumpteknik", "Lyftteknik", "Kraftvärme", "Stål"]
DK_NAMES = ["Vejle Maskinfabrik A/S", "Aarhus Procesudstyr ApS", "Fyns Emballageteknik A/S", "Herning Transportbånd A/S",
            "Esbjerg Offshore Service ApS", "Randers Pumpeteknik A/S"]
FI_NAMES = ["Tampereen Konepaja Oy", "Oulun Paperikone Oy", "Vaasan Sähkömoottori Oy", "Lahden Muovitekniikka Oy",
            "Turun Telakkahuolto Oy", "Kuopion Sahateollisuus Oy"]
NO_NAMES = ["Drammen Mekaniske AS", "Moss Prosessteknikk AS", "Sarpsborg Treforedling AS", "Fredrikstad Sveiseservice AS",
            "Halden Emballasje AS", "Kongsberg Pumpeservice AS"]
DE_TOWNS = ["Hamburg", "Bremen", "Lübeck", "Kiel", "Lüneburg", "Stade", "Buxtehude", "Neumünster", "Rendsburg",
            "Flensburg", "Cuxhaven", "Bremerhaven", "Oldenburg", "Wilhelmshaven", "Celle", "Uelzen", "Schwerin",
            "Wismar", "Rostock", "Itzehoe", "Elmshorn", "Pinneberg", "Norderstedt", "Ahrensburg", "Geesthacht",
            "Verden", "Rotenburg", "Soltau", "Hannover", "Osnabrück"]
DE_TRADE = ["Fördertechnik", "Maschinenbau", "Kranbau", "Verpackungsmaschinen", "Antriebstechnik", "Lebensmitteltechnik",
            "Schiffstechnik", "Hydraulik", "Metallbau", "Papierfabrik", "Getriebebau", "Anlagenbau", "Pumpenwerk",
            "Kunststofftechnik", "Mühlenbau", "Stahlbau", "Instandhaltung", "Werkzeugbau", "Druckluftservice",
            "Holzverarbeitung", "Brauereitechnik", "Hafenlogistik", "Landtechnik", "Recyclingtechnik"]
DE_FORM = ["GmbH", "GmbH", "GmbH", "GmbH & Co. KG", "AG", "GmbH", "KG"]
AT_NAMES = ["Linzer Antriebstechnik GmbH", "Steyr Fördersysteme GmbH", "Grazer Maschinenservice GmbH",
            "Wels Verpackungstechnik GmbH", "Salzburger Papiermaschinen GmbH"]
PL_NAMES = ["Szczecińskie Zakłady Mechaniczne Sp. z o.o.", "Gdańska Technika Napędowa Sp. z o.o.",
            "Poznańskie Maszyny Pakujące Sp. z o.o.", "Bydgoskie Serwisy Przemysłowe Sp. z o.o."]
NL_NAMES = ["Groningen Procestechniek B.V.", "Zwolle Transportbanden B.V.", "Rotterdam Haventechniek B.V."]
ES_TOWNS = ["Paterna", "Manises", "Quart de Poblet", "Ribarroja", "Alzira", "Sagunto", "Gandía", "Xàtiva", "Ontinyent",
            "Alcoy", "Elche", "Villarreal", "Castellón", "Onda", "Almazora", "Vila-real", "Burriana", "Requena",
            "Sueca", "Cullera", "Silla", "Alginet", "Murcia", "Lorca", "Albacete", "Teruel", "Utiel", "Buñol"]
ES_TRADE = ["Talleres Mecánicos", "Cerámicas", "Envases", "Mantenimientos Industriales", "Maquinaria Agrícola",
            "Transformados Metálicos", "Papelera", "Plásticos", "Conservas", "Citrícola", "Hidráulica", "Calderería",
            "Automatismos", "Embalajes", "Esmaltes", "Muebles", "Textil", "Fundiciones", "Bombas", "Recambios"]
ES_FORM = ["S.L.", "S.L.", "S.L.", "S.A.", "S.L.U.", "Coop. V."]
PT_NAMES = ["Metalúrgica do Vouga, Lda.", "Cerâmica de Aveiro, S.A.", "Embalagens do Norte, Lda.", "Moldes da Marinha, Lda."]
UK_TOWNS = ["Bolton", "Wigan", "Warrington", "Stockport", "Oldham", "Rochdale", "Bury", "Preston", "Blackburn",
            "Burnley", "Salford", "Widnes", "Runcorn", "St Helens", "Leeds", "Bradford", "Huddersfield", "Halifax",
            "Sheffield", "Rotherham", "Barnsley", "Wakefield", "Chester", "Crewe", "Macclesfield", "Stoke", "Derby",
            "Lancaster", "Kendal", "Carlisle"]
UK_TRADE = ["Conveyors", "Engineering", "Gearboxes", "Paper Mills", "Packaging", "Food Systems", "Fabrications",
            "Hydraulics", "Pumps", "Plastics", "Textile Machinery", "Maintenance Services", "Foundry", "Steel",
            "Bottling", "Process Equipment", "Lifting Equipment", "Precision", "Mill Services", "Automation"]
IE_NAMES = ["Dundalk Process Engineering Ltd", "Drogheda Packaging Machinery Ltd", "Athlone Conveyor Systems Ltd",
            "Limerick Food Equipment Ltd"]

FIRST = {"SE": ["Anna", "Lars", "Karl", "Eva", "Mikael", "Lena", "Anders", "Sara", "Johan", "Emma", "Peter", "Maria",
                "Fredrik", "Linda", "Magnus", "Camilla", "Henrik", "Jenny", "Daniel", "Ulrika", "Mats", "Åsa", "Niklas"],
         "DE": ["Thomas", "Sabine", "Michael", "Katrin", "Stefan", "Anja", "Frank", "Nicole", "Jörg", "Birgit", "Ralf",
                "Kerstin", "Holger", "Silke", "Dirk", "Heike", "Torsten", "Melanie", "Sven", "Jana"],
         "ES": ["José", "María", "Vicente", "Amparo", "Juan", "Rosa", "Francisco", "Pilar", "Salvador", "Inmaculada",
                "Rafael", "Desamparados", "Pedro", "Lucía", "Jorge", "Elena", "Andrés", "Marta", "Pablo", "Nuria"],
         "GB": ["James", "Sarah", "David", "Emma", "Paul", "Claire", "Mark", "Rachel", "Andrew", "Helen", "Steven",
                "Joanne", "Gary", "Nicola", "Ian", "Lisa", "Craig", "Gemma", "Neil", "Louise"]}
LAST = {"SE": ["Karlsson", "Nilsson", "Svensson", "Gustafsson", "Pettersson", "Jonsson", "Larsson", "Olsson",
               "Persson", "Magnusson", "Lindström", "Axelsson", "Bergström", "Lundgren", "Holm", "Sandberg", "Ek",
               "Wallin", "Fransson", "Hedlund", "Sjöberg", "Björk", "Engström", "Forsberg"],
        "DE": ["Meyer", "Schulz", "Krüger", "Wolff", "Brandt", "Petersen", "Hansen", "Jensen", "Lorenz", "Voß",
               "Martens", "Claußen", "Behrens", "Thiele", "Schröder", "Möller", "Dreyer", "Ehlers", "Lange", "Albers"],
        "ES": ["García", "Martínez", "López", "Sánchez", "Navarro", "Ferrer", "Moreno", "Soler", "Ortega", "Gil",
               "Serrano", "Vidal", "Peris", "Pastor", "Climent", "Cervera", "Llorens", "Bosch", "Andreu", "Mas"],
        "GB": ["Smith", "Taylor", "Brown", "Wilson", "Walker", "Wright", "Hughes", "Edwards", "Clarke", "Hall",
               "Turner", "Hill", "Cooper", "Ward", "Morris", "Lees", "Shaw", "Barker", "Holt", "Ashworth"]}
SE_ZIP = {"Alingsås": "441", "Trollhättan": "461", "Borås": "504", "Uddevalla": "451", "Lidköping": "531", "Skövde": "541",
          "Vänersborg": "462", "Mölndal": "431", "Kungälv": "442", "Stenungsund": "444", "Falkenberg": "311",
          "Halmstad": "302", "Varberg": "432", "Kungsbacka": "434", "Ulricehamn": "523", "Mariestad": "542",
          "Jönköping": "553", "Karlstad": "652", "Åmål": "662", "Lerum": "443", "Tidaholm": "522", "Falköping": "521",
          "Strömstad": "452", "Lysekil": "453", "Hjo": "544", "Gislaved": "332", "Värnamo": "331", "Ljungskile": "459",
          "Tanum": "457", "Svenljunga": "512", "Herrljunga": "524", "Vara": "534", "Grästorp": "467", "Bengtsfors": "666",
          "Säffle": "661", "Laholm": "312"}
DE_ZIP = {"Hamburg": "221", "Bremen": "281", "Lübeck": "235", "Kiel": "241", "Lüneburg": "213", "Stade": "216",
          "Buxtehude": "216", "Neumünster": "245", "Rendsburg": "247", "Flensburg": "249", "Cuxhaven": "274",
          "Bremerhaven": "275", "Oldenburg": "261", "Wilhelmshaven": "263", "Celle": "292", "Uelzen": "295",
          "Schwerin": "190", "Wismar": "239", "Rostock": "181", "Itzehoe": "255", "Elmshorn": "253", "Pinneberg": "254",
          "Norderstedt": "228", "Ahrensburg": "229", "Geesthacht": "215", "Verden": "272", "Rotenburg": "273",
          "Soltau": "296", "Hannover": "301", "Osnabrück": "490"}
DE_ADJ = {"Hannover": "Hannoversche", "Celle": "Celler", "Stade": "Stader", "Buxtehude": "Buxtehuder",
          "Neumünster": "Neumünsteraner", "Itzehoe": "Itzehoer", "Bremen": "Bremer", "Osnabrück": "Osnabrücker"}
ES_ZIP = {"Paterna": "46980", "Manises": "46940", "Quart de Poblet": "46930", "Ribarroja": "46190", "Alzira": "46600",
          "Sagunto": "46500", "Gandía": "46700", "Xàtiva": "46800", "Ontinyent": "46870", "Alcoy": "03801",
          "Elche": "03203", "Villarreal": "12540", "Castellón": "12006", "Onda": "12200", "Almazora": "12550",
          "Vila-real": "12540", "Burriana": "12530", "Requena": "46340", "Sueca": "46410", "Cullera": "46400",
          "Silla": "46460", "Alginet": "46230", "Murcia": "30169", "Lorca": "30817", "Albacete": "02007",
          "Teruel": "44195", "Utiel": "46300", "Buñol": "46360"}
UK_ZIP = {"Bolton": "BL", "Wigan": "WN", "Warrington": "WA", "Stockport": "SK", "Oldham": "OL", "Rochdale": "OL",
          "Bury": "BL", "Preston": "PR", "Blackburn": "BB", "Burnley": "BB", "Salford": "M", "Widnes": "WA",
          "Runcorn": "WA", "St Helens": "WA", "Leeds": "LS", "Bradford": "BD", "Huddersfield": "HD", "Halifax": "HX",
          "Sheffield": "S", "Rotherham": "S", "Barnsley": "S", "Wakefield": "WF", "Chester": "CH", "Crewe": "CW",
          "Macclesfield": "SK", "Stoke": "ST", "Derby": "DE", "Lancaster": "LA", "Kendal": "LA", "Carlisle": "CA"}
COUNTRY_CC = {"SE": "SE", "DE": "DE", "ES": "ES", "UK": "GB", "NG": "SE"}


def person_name(cc, r):
    cc = {"DK": "SE", "FI": "SE", "NO": "SE", "AT": "DE", "PL": "DE", "NL": "DE", "PT": "ES", "IE": "GB"}.get(cc, cc)
    return r.choice(FIRST[cc]) + " " + r.choice(LAST[cc])


def slug(s):
    t = str.maketrans("åäöéíáóúüñçàèòêâîôûœß", "aaoeiaouuncaeoeaiouos")
    s = s.lower().translate(t)
    return "".join(ch for ch in s if ch.isalnum())


def _uniq_names(make, n, r):
    out, seen = [], set()
    while len(out) < n:
        x = make(r)
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


CUSTOMERS = []   # one row per customer per company


def _add_customer(co, cid, name, cc, r, tier, weight, terms, behaviour, street=None, city=None, zip_=None, special=""):
    vat = vat_for(cc, r)
    contact = person_name(cc, r)
    words = [w for w in name.replace(",", "").split() if w not in ("AB", "GmbH", "&", "Co.", "KG", "AG", "Ltd", "S.L.",
                                                                  "S.A.", "S.L.U.", "Coop.", "V.", "A/S", "ApS", "Oy",
                                                                  "AS", "Sp.", "z", "o.o.", "B.V.", "Lda.")]
    dom = "-".join(slug(w) for w in words[:2])
    tld = {"SE": "se", "DK": "dk", "FI": "fi", "NO": "no", "DE": "de", "AT": "at", "PL": "pl", "NL": "nl", "ES": "es",
           "PT": "pt", "GB": "co.uk", "IE": "ie"}[cc]
    CUSTOMERS.append(dict(company=co, id=cid, name=name, country=cc, vat=vat, tier=tier, weight=round(weight, 6),
                          terms_days=terms, behaviour=behaviour, contact=contact,
                          email=f"{slug(contact.split()[0])}.{slug(contact.split()[-1])}@{dom}.{tld}",
                          ap_email=f"{ {'SE': 'faktura', 'DK': 'faktura', 'FI': 'laskut', 'NO': 'faktura', 'DE': 'rechnungseingang', 'AT': 'rechnung', 'PL': 'faktury', 'NL': 'facturen', 'ES': 'facturas', 'PT': 'faturas', 'GB': 'accounts.payable', 'IE': 'accounts'}[cc]}@{dom}.{tld}",
                          street=street, city=city, zip=zip_, group_key=special))


def build_customers():
    r = R("customers")
    # Sweden: 140
    names = _uniq_names(lambda x: f"{x.choice(SE_TOWNS)} {x.choice(SE_TRADE)} AB" if x.random() < 0.75 else
                        f"{x.choice(LAST['SE'])}s {x.choice(SE_TRADE)} AB", 122, r)
    names = ["Nordvik Food Machinery AB"] + names
    se_list = [(n, "SE") for n in names] + [(n, "DK") for n in DK_NAMES[:6]] + [(n, "FI") for n in FI_NAMES[:6]] + \
              [(n, "NO") for n in NO_NAMES[:5]]
    order = list(range(len(se_list)))
    r.shuffle(order)
    # Nordvik ranked 6th; the rest shuffled
    order.remove(0)
    order.insert(5, 0)
    for rank, i in enumerate(order):
        n, cc = se_list[i]
        w = 1 / (rank + 1.5) ** 0.95
        tier = "A" if rank < 20 else "B" if rank < 60 else "C"
        beh = "late" if R("beh", n).random() < 0.12 else "ontime"
        _add_customer("SE", str(10001 + i), n, cc, R("c", n), tier, w, 30, beh, special="NORDVIK" if i == 0 else "")
    # Germany: 90
    names = _uniq_names(lambda x: (f"{DE_ADJ.get(t, t + 'er')} {x.choice(DE_TRADE)} {x.choice(DE_FORM)}"
                                   if (t := x.choice(DE_TOWNS)) and x.random() < 0.7 else
                                   f"{x.choice(LAST['DE'])} {x.choice(DE_TRADE)} {x.choice(DE_FORM)}"), 77, r)
    names = ["Nordvik Lebensmitteltechnik GmbH"] + names
    de_list = [(n, "DE") for n in names] + [(n, "AT") for n in AT_NAMES] + [(n, "PL") for n in PL_NAMES] + \
              [(n, "NL") for n in NL_NAMES]
    order = list(range(len(de_list)))
    r.shuffle(order)
    order.remove(0)
    order.insert(9, 0)
    for rank, i in enumerate(order):
        n, cc = de_list[i]
        w = 1 / (rank + 1.5) ** 0.95
        tier = "A" if rank < 14 else "B" if rank < 40 else "C"
        beh = "late" if R("beh", n).random() < 0.10 else "ontime"
        _add_customer("DE", str(200001 + i), n, cc, R("c", n), tier, w, 30, beh, special="NORDVIK" if i == 0 else "")
    # Spain: 60
    names = _uniq_names(lambda x: f"{x.choice(ES_TRADE)} {x.choice(ES_TOWNS)} {x.choice(ES_FORM)}" if x.random() < 0.7 else
                        f"{x.choice(ES_TRADE)} {x.choice(LAST['ES'])} {x.choice(ES_FORM)}", 56, r)
    es_list = [(n, "ES") for n in names] + [(n, "PT") for n in PT_NAMES]
    order = list(range(len(es_list)))
    r.shuffle(order)
    for rank, i in enumerate(order):
        n, cc = es_list[i]
        w = 1 / (rank + 1.5) ** 0.9
        tier = "A" if rank < 10 else "B" if rank < 28 else "C"
        beh = "late" if R("beh", n).random() < 0.15 else "ontime"
        pay = "transfer" if rank < 8 or cc == "PT" else "remesa"
        _add_customer("ES", f"4300{i + 1:04d}", n, cc, R("c", n), tier, w, 60, beh + "|" + pay)
    # UK: 70
    names = _uniq_names(lambda x: f"{x.choice(UK_TOWNS)} {x.choice(UK_TRADE)} Ltd" if x.random() < 0.7 else
                        f"{x.choice(LAST['GB'])} & {x.choice(LAST['GB'])} {x.choice(UK_TRADE)} Ltd", 63, r)
    names = ["Ashworth Food Systems Ltd", "Nordvik Food Machinery Ltd", "Hollins Packaging Ltd"] + names
    uk_list = [(n, "GB") for n in names] + [(n, "IE") for n in IE_NAMES]
    order = list(range(len(uk_list)))
    r.shuffle(order)
    for k in (2, 1, 0):
        order.remove(k)
    order[0:0] = [0]
    order.insert(4, 2)
    order.insert(7, 1)
    used = set()
    for rank, i in enumerate(order):
        n, cc = uk_list[i]
        w = 1 / (rank + 1.5) ** 0.95
        if i == 0:
            w *= 1.9          # Ashworth: about a fifth of UK sales
        tier = "A" if rank < 12 else "B" if rank < 32 else "C"
        beh = "late" if R("beh", n).random() < 0.12 else "ontime"
        base = slug(n.replace("Ltd", ""))[:5].upper()
        k = 1
        while f"{base}{k:03d}" in used:
            k += 1
        used.add(f"{base}{k:03d}")
        sp = {0: "ASHWORTH", 1: "NORDVIK", 2: "HOLLINS"}.get(i, "")
        _add_customer("UK", f"{base}{k:03d}", n, cc, R("c", n), tier, w, 30, beh, special=sp)
    # normalise weights per company
    for co in ("SE", "DE", "ES", "UK"):
        rows = [c for c in CUSTOMERS if c["company"] == co]
        tot = sum(c["weight"] for c in rows)
        for c in rows:
            c["weight"] = round(c["weight"] / tot, 6)
    # addresses
    streets = {"SE": ["Industrivägen", "Verkstadsgatan", "Fabriksgatan", "Hamnvägen", "Bruksvägen", "Järnvägsgatan"],
               "DE": ["Industriestraße", "Am Hafen", "Gewerbering", "Werkstraße", "Hansestraße", "Am Kanal"],
               "ES": ["Calle de la Industria", "Avenida del Mediterráneo", "Calle del Metal", "Polígono El Oliveral, calle",
                      "Camino Viejo de Xàtiva", "Calle Ceramistas"],
               "GB": ["Mill Lane", "Canal Street", "Station Road", "Wharf Road", "Brunswick Way", "Foundry Street"]}
    zips = {"SE": lambda x: f"{x.randint(411, 579)} {x.randint(10, 99)}", "DE": lambda x: f"{x.randint(20095, 29699)}",
            "ES": lambda x: f"46{x.randint(1, 990):03d}", "GB": lambda x: f"{x.choice(['BL', 'WN', 'WA', 'SK', 'OL', 'BB'])}{x.randint(1, 9)} {x.randint(1, 9)}{x.choice('ABDEFGHJLNPQRSTUWXY')}{x.choice('ABDEFGHJLNPQRSTUWXY')}"}
    for c in CUSTOMERS:
        x = R("addr", c["company"], c["id"])
        nm, cc = c["name"], c["country"]
        if cc == "SE":
            c["city"] = next((t for t in SE_TOWNS if nm.startswith(t)), None) or x.choice(SE_TOWNS)
            c["zip"] = f"{SE_ZIP[c['city']]} {x.randint(30, 96)}"
            c["street"] = f"{x.choice(streets['SE'])} {x.randint(1, 60)}"
        elif cc == "DE":
            c["city"] = next((t for t in DE_TOWNS if nm.startswith(DE_ADJ.get(t, t + 'er'))), None) or x.choice(DE_TOWNS)
            c["zip"] = f"{DE_ZIP[c['city']]}{x.randint(10, 99)}"
            c["street"] = f"{x.choice(streets['DE'])} {x.randint(1, 140)}"
        elif cc == "ES":
            c["city"] = next((t for t in ES_TOWNS if f" {t} " in nm), None) or x.choice(ES_TOWNS)
            c["zip"] = ES_ZIP[c["city"]]
            c["street"] = f"{x.choice(streets['ES'])} {x.randint(1, 60)}"
        elif cc == "GB":
            c["city"] = next((t for t in UK_TOWNS if nm.startswith(t)), None) or x.choice(UK_TOWNS)
            c["zip"] = f"{UK_ZIP[c['city']]}{x.randint(1, 12)} {x.randint(1, 9)}{x.choice('ABDEFGHJLNPQRSTUWXY')}{x.choice('ABDEFGHJLNPQRSTUWXY')}"
            c["street"] = f"{x.randint(2, 180)} {x.choice(streets['GB'])}" if x.random() < 0.6 else f"Unit {x.randint(1, 24)}, {x.choice(streets['GB'])}"
        else:
            c["street"], c["zip"], c["city"] = {
                "DK": ("Industrivej 14", "7100", "Vejle"), "FI": ("Hatanpään valtatie 30", "33100", "Tampere"),
                "NO": ("Lierstranda 85", "3013", "Drammen"), "AT": ("Industriezeile 47", "4020", "Linz"),
                "PL": ("ul. Hutnicza 12", "71-610", "Szczecin"), "NL": ("Industrieweg 21", "9723 JA", "Groningen"),
                "PT": ("Zona Industrial de Taboeira, Lote 8", "3800-055", "Aveiro"),
                "IE": ("Coes Road Industrial Estate, Unit 4", "A91 YD2", "Dundalk")}[cc]
            c["street"] = c["street"].replace(" 14", f" {x.randint(2, 90)}")
    special_fix = {("SE", "NORDVIK"): ("Fabriksgatan 12", "531 40", "Lidköping"),
                   ("DE", "NORDVIK"): ("Am Holzhafen 7", "28197", "Bremen"),
                   ("UK", "NORDVIK"): ("Unit 3, Lostock Industrial Estate", "BL6 4SD", "Bolton"),
                   ("UK", "ASHWORTH"): ("Ashworth House, Pilsworth Road", "BL9 8RE", "Bury"),
                   ("UK", "HOLLINS"): ("Hollins Mill, Hollins Lane", "BL9 8AT", "Bury")}
    for c in CUSTOMERS:
        k = (c["company"], c["group_key"])
        if k in special_fix:
            c["street"], c["zip"], c["city"] = special_fix[k]
    nv = {"SE": "nordvikfood.se", "DE": "nordvikfood.de", "UK": "nordvikfood.co.uk"}
    for c in CUSTOMERS:
        if c["group_key"] == "NORDVIK":
            c["email"] = c["email"].split("@")[0] + "@" + nv[c["company"]]
            c["ap_email"] = c["ap_email"].split("@")[0] + "@" + nv[c["company"]]


build_customers()
CUST = {(c["company"], c["id"]): c for c in CUSTOMERS}


# ---------------------------------------------------------------- suppliers
# (company, id, name, country, ccy, kind, freq, monthly amount or share, vat mode, terms)
#   kind: goods (stock purchases, share of the company's external purchases) or an expense account key
#   freq: weekly / biweekly / monthly / quarterly; amount: fixed monthly net in the supplier's currency
SUPPLIER_SPEC = {
    "SE": [
        ("Brenner Wälzlager GmbH", "DE", "EUR", "goods", "weekly", 0.21), ("Tecnotrasmissioni Lombarda S.p.A.", "IT", "EUR", "goods", "weekly", 0.13),
        ("Hydroflex Oy", "FI", "EUR", "goods", "biweekly", 0.08), ("Pneumatik Werke Stade GmbH", "DE", "EUR", "goods", "biweekly", 0.06),
        ("Dichtungstechnik Rhein-Main GmbH", "DE", "EUR", "goods", "biweekly", 0.05), ("Kettenwerk Bayreuth GmbH", "DE", "EUR", "goods", "monthly", 0.04),
        ("Rodamientos Navarra S.A.", "ES", "EUR", "goods", "monthly", 0.03), ("Transmisiones Gipuzkoa S.L.", "ES", "EUR", "goods", "monthly", 0.02),
        ("Svenska Tätningsfabriken AB", "SE", "SEK", "goods", "weekly", 0.09), ("Kugghjul & Kedja i Jönköping AB", "SE", "SEK", "goods", "biweekly", 0.07),
        ("Västsvenska Hydraulikcentralen AB", "SE", "SEK", "goods", "biweekly", 0.06), ("Nordiska Remfabriken AB", "SE", "SEK", "goods", "monthly", 0.05),
        ("Smörjteknik i Göteborg AB", "SE", "SEK", "goods", "monthly", 0.04), ("Verktygsgrossisten Mölndal AB", "SE", "SEK", "goods", "monthly", 0.04),
        ("Hisingen Åkeri AB", "SE", "SEK", "freight", "weekly", 1150000), ("Kattegatt Linjefrakt AB", "SE", "SEK", "freight", "monthly", 1380000),
        ("Nordic Road Freight AB", "SE", "SEK", "freight", "biweekly", 640000),
        ("Fastighets AB Ringön", "SE", "SEK", "rent", "monthly", 2150000), ("Göteborgs Energi Partner AB", "SE", "SEK", "energy", "monthly", 410000),
        ("Truckcenter Väst AB", "SE", "SEK", "lease", "monthly", 265000), ("Bemanningspoolen Väst AB", "SE", "SEK", "temp", "biweekly", 520000),
        ("Nordic IT Partner AB", "SE", "SEK", "it", "monthly", 310000), ("Kontorsservice i Hisings Backa AB", "SE", "SEK", "office", "monthly", 48000),
        ("Wellpapp & Emballage Väst AB", "SE", "SEK", "packaging", "biweekly", 230000), ("Telekom Väst AB", "SE", "SEK", "telecom", "monthly", 86000),
        ("Städbolaget Hisingen AB", "SE", "SEK", "office", "monthly", 72000), ("Industriförsäkringar Göteborg AB", "SE", "SEK", "insurance", "quarterly", 390000),
        ("Säkerhetstjänst Väst AB", "SE", "SEK", "office", "monthly", 54000)],
    "NG": [
        ("Nordic IT Partner AB", "SE", "SEK", "it", "monthly", 520000), ("Revisionsbyrån Kvarnström & Åberg KB", "SE", "SEK", "audit", "monthly", 210000),
        ("Advokatfirman Lindahl Berg KB", "SE", "SEK", "legal", "monthly", 140000), ("Fastighets AB Ringön", "SE", "SEK", "rent", "monthly", 185000),
        ("Resebyrån Väst AB", "SE", "SEK", "travel", "monthly", 160000), ("Konsultgruppen Ekonomi & Skatt AB", "SE", "SEK", "consulting", "monthly", 120000),
        ("Kontorsservice i Hisings Backa AB", "SE", "SEK", "office", "monthly", 36000), ("Telekom Väst AB", "SE", "SEK", "telecom", "monthly", 28000),
        ("Ledarskapsakademin Göteborg AB", "SE", "SEK", "consulting", "quarterly", 150000)],
    "DE": [
        ("Pneumatik Werke Stade GmbH", "DE", "EUR", "goods", "weekly", 0.34), ("Brenner Wälzlager GmbH", "DE", "EUR", "goods", "weekly", 0.22),
        ("Antriebstechnik Hessen GmbH", "DE", "EUR", "goods", "biweekly", 0.14), ("Dichtungstechnik Rhein-Main GmbH", "DE", "EUR", "goods", "biweekly", 0.10),
        ("Hydraulik Nord GmbH & Co. KG", "DE", "EUR", "goods", "biweekly", 0.12), ("Werkzeug-Großhandel Harburg GmbH", "DE", "EUR", "goods", "monthly", 0.08),
        ("Billbrook Gewerbepark GmbH & Co. KG", "DE", "EUR", "rent", "monthly", 94000), ("Elbspedition Krohn GmbH", "DE", "EUR", "freight", "weekly", 46000),
        ("Nordkurier Logistik GmbH", "DE", "EUR", "freight", "monthly", 24000), ("Hamburger Stadtwerke Energie Vertrieb GmbH", "DE", "EUR", "energy", "monthly", 17500),
        ("Staplerservice Hansa GmbH", "DE", "EUR", "lease", "monthly", 12800), ("Personalservice Elbe GmbH", "DE", "EUR", "temp", "biweekly", 21000),
        ("DataNord IT-Systemhaus GmbH", "DE", "EUR", "it", "monthly", 16500), ("Kanzlei Brandt & Petersen Steuerberater PartG mbB", "DE", "EUR", "audit", "monthly", 6800),
        ("Verpackungen Wandsbek GmbH", "DE", "EUR", "packaging", "biweekly", 8200), ("Hanse Kommunikation GmbH", "DE", "EUR", "telecom", "monthly", 4300),
        ("Gebäudereinigung Alster GmbH", "DE", "EUR", "office", "monthly", 3900)],
    "ES": [
        ("Rodamientos Navarra S.A.", "ES", "EUR", "goods", "biweekly", 0.40), ("Hidráulica Levantina S.L.", "ES", "EUR", "goods", "biweekly", 0.30),
        ("Suministros Industriales del Turia S.L.", "ES", "EUR", "goods", "monthly", 0.30),
        ("Naves Industriales Paterna S.L.", "ES", "EUR", "rent", "monthly", 31500), ("Transportes Hermanos Climent S.L.", "ES", "EUR", "freight", "weekly", 9800),
        ("Logística Palleter S.L.", "ES", "EUR", "freight", "monthly", 8700), ("Comercializadora Eléctrica del Turia S.L.", "ES", "EUR", "energy", "monthly", 6100),
        ("Carretillas Elevadoras Mediterráneo S.L.", "ES", "EUR", "lease", "monthly", 4200), ("Turia Assessors S.L.P.", "ES", "EUR", "audit", "monthly", 5900),
        ("Sistemas Informáticos Campanar S.L.", "ES", "EUR", "it", "monthly", 3800), ("Embalajes Ribera S.L.", "ES", "EUR", "packaging", "monthly", 4100),
        ("Telecomunicaciones Valencianas S.L.", "ES", "EUR", "telecom", "monthly", 1600), ("Limpiezas Fuente del Jarro S.L.", "ES", "EUR", "office", "monthly", 1450)],
    "UK": [
        ("Mersey Bearings & Transmission Ltd", "GB", "GBP", "goods", "weekly", 0.45), ("Pennine Fluid Power Ltd", "GB", "GBP", "goods", "biweekly", 0.30),
        ("Northern Industrial Supplies Ltd", "GB", "GBP", "goods", "monthly", 0.25),
        ("Trafford Park Estates Ltd", "GB", "GBP", "rent", "quarterly", 36500), ("Mersey Haulage Ltd", "GB", "GBP", "freight", "weekly", 17800),
        ("Irwell Parcel Services Ltd", "GB", "GBP", "freight", "monthly", 9400), ("Northern Power Supply Ltd", "GB", "GBP", "energy", "monthly", 6900),
        ("Lancashire Forklift Hire Ltd", "GB", "GBP", "lease", "monthly", 5600), ("Peak Recruitment Ltd", "GB", "GBP", "temp", "biweekly", 9800),
        ("Byte Northwest IT Ltd", "GB", "GBP", "it", "monthly", 6200), ("Hargreaves Clough LLP", "GB", "GBP", "audit", "monthly", 3100),
        ("Pennine Packaging Supplies Ltd", "GB", "GBP", "packaging", "monthly", 4800), ("Northwest Telecom Ltd", "GB", "GBP", "telecom", "monthly", 1900),
        ("Bridgewater Cleaning Ltd", "GB", "GBP", "office", "monthly", 1700)],
}
SUPPLIERS = []


def build_suppliers():
    for co, specs in SUPPLIER_SPEC.items():
        for i, (name, cc, ccy, kind, freq, amt) in enumerate(specs):
            r = R("sup", name)
            sid = {"NG": f"{1001 + i}", "SE": f"{2001 + i}", "DE": f"{300001 + i}", "ES": f"4000{i + 1:04d}",
                   "UK": None}[co]
            if co == "UK":
                sid = slug(name)[:5].upper() + "001"
            terms = {"rent": 0, "insurance": 30, "freight": 30, "goods": 45 if ccy != "SEK" else 30}.get(kind, 30)
            if co == "ES":
                terms = 60 if kind == "goods" else 30
            SUPPLIERS.append(dict(company=co, id=sid, name=name, country=cc, ccy=ccy, kind=kind, freq=freq,
                                  amount=str(amt), terms_days=terms, vat=vat_for(cc if cc != "IT" else "AT", r).replace("ATU", "IT0") if cc == "IT" else vat_for(cc, r),
                                  iban=""))
    for s in SUPPLIERS:
        if s["country"] == "IT":
            r = R("itvat", s["name"])
            d = [r.randint(0, 9) for _ in range(10)]
            tot = 0
            for k, x in enumerate(d):
                if k % 2 == 0:
                    tot += x
                else:
                    y = 2 * x
                    tot += y - 9 if y > 9 else y
            s["vat"] = "IT" + "".join(map(str, d)) + str((10 - tot % 10) % 10)


build_suppliers()
SUPP = {(s["company"], s["id"]): s for s in SUPPLIERS}


# ---------------------------------------------------------------- products (for the intercompany invoice lines)
PRODUCT_FAMILIES = [
    ("BRG", "Kullager / Ball bearing", [("6204-2RS", 38), ("6205-2Z", 44), ("6206-2RS C3", 61), ("6208-2RS", 96), ("6310-2Z C3", 212),
                                        ("22216 EK", 1180), ("NU 2212 ECP", 1460), ("32210 J2/Q", 395), ("7312 BECBP", 860), ("UC 208", 142)]),
    ("PTR", "Kraftöverföring / Power transmission", [("SPZ 1250 Lw", 86), ("SPB 2000 Lw", 168), ("Kedja 12B-1 5m", 610), ("Kedjehjul 12B-1 z19", 298),
                                                     ("Koppling HRC 150", 940), ("Taper Lock 2012 28mm", 132), ("Kuggrem HTD 1600-8M-30", 455),
                                                     ("Växelmotor 1,5 kW i=25", 6850)]),
    ("PNE", "Pneumatik / Pneumatics", [("Cylinder ISO 15552 Ø63x200", 1240), ("Ventil 5/2 G1/4 24VDC", 865), ("FRL-enhet G1/2", 1390),
                                       ("Snabbkoppling 8mm (10-p)", 118), ("PU-slang 8x6 50m", 410), ("Kompakt cylinder Ø32x50", 640)]),
    ("HYD", "Hydraulik / Hydraulics", [("Hydraulslang 2SN DN12 1m", 214), ("Kugghjulspump 11 cm³", 2380), ("Riktningsventil NG6 24VDC", 1880),
                                       ("Tryckfilter 10 µm", 1265), ("Hydraulcylinder Ø50/28x300", 3920), ("Kopplingsnippel BSP 1/2 (10-p)", 192)]),
    ("SEA", "Tätningar / Seals", [("O-ringssats NBR 382 st", 545), ("Axeltätning 40x62x8", 28), ("V-ring VA 50", 34), ("Packboxpackning PTFE 10mm 5m", 890),
                                  ("Hydraultätningssats Ø63", 412)]),
    ("MRO", "Underhåll / Maintenance", [("Lagerfett EP2 18 kg", 1295), ("Kedjeolja 5 l", 438), ("Lagerdragare 3-armad", 1980), ("Induktionsvärmare 3,6 kVA", 18900),
                                        ("Vibrationsmätare", 9650), ("Uppriktningsverktyg laser", 31800)]),
]
PRODUCTS = []
for fam, fam_name, items in PRODUCT_FAMILIES:
    for k, (desc, cost) in enumerate(items):
        PRODUCTS.append(dict(sku=f"LQ-{fam}-{1000 + 37 * k + len(fam_name)}", family=fam, family_name=fam_name,
                             description=desc, cost_sek=q(cost)))
PRICE_INCREASE = Decimal("1.04")      # manufacturers' price increase from 1 Sep 2026
PRICE_INCREASE_DATE = D(2026, 9, 1)
TP_MARKUP = Decimal("0.06")           # transfer-pricing agreement: cost plus 6%
TP_MARKUP_UK_ERROR = Decimal("0.08")  # what the GBP price list used from 1 Sep (trap T10)


def ic_unit_price(p, d, ccy, buyer):
    cost = p["cost_sek"] * (PRICE_INCREASE if d >= PRICE_INCREASE_DATE else 1)
    mk = TP_MARKUP_UK_ERROR if (buyer == "UK" and d >= PRICE_INCREASE_DATE) else TP_MARKUP
    return q(cost * (1 + mk) / BUDGET_RATE[ccy])


# ---------------------------------------------------------------- charts of accounts and the group chart
GROUP = [  # group account, Swedish, English, statement
    ("3010", "Nettoomsättning, externa kunder", "Net revenue, external", "RR"),
    ("3020", "Nettoomsättning, koncernföretag", "Net revenue, group companies", "RR"),
    ("3030", "Management fee, koncernföretag", "Management fees, group companies", "RR"),
    ("4010", "Handelsvaror, externa leverantörer", "Goods for resale, external", "RR"),
    ("4020", "Handelsvaror, koncernföretag", "Goods for resale, group companies", "RR"),
    ("5010", "Lokalkostnader", "Premises", "RR"),
    ("5020", "Frakt och logistik", "Freight and logistics", "RR"),
    ("5030", "Övriga externa kostnader", "Other external expenses", "RR"),
    ("5040", "Management fee, koncernföretag (kostnad)", "Management fees, group companies (cost)", "RR"),
    ("7010", "Personalkostnader", "Personnel costs", "RR"),
    ("7810", "Avskrivningar", "Depreciation", "RR"),
    ("7960", "Valutakursdifferenser, rörelsen", "Exchange differences, operating", "RR"),
    ("8010", "Utdelning från koncernföretag", "Dividends from group companies", "RR"),
    ("8310", "Ränteintäkter, koncernföretag", "Interest income, group companies", "RR"),
    ("8410", "Räntekostnader, koncernföretag", "Interest expense, group companies", "RR"),
    ("8420", "Räntekostnader, externa", "Interest expense, external", "RR"),
    ("8430", "Valutakursdifferenser, finansiella", "Exchange differences, financial", "RR"),
    ("1070", "Goodwill", "Goodwill", "BR"),
    ("1210", "Materiella anläggningstillgångar", "Property, plant and equipment", "BR"),
    ("1310", "Andelar i koncernföretag", "Shares in group companies", "BR"),
    ("1320", "Lån till koncernföretag", "Loans to group companies", "BR"),
    ("1410", "Varulager", "Inventories", "BR"),
    ("1510", "Kundfordringar", "Trade receivables", "BR"),
    ("1560", "Kundfordringar, koncernföretag", "Trade receivables, group companies", "BR"),
    ("1680", "Övriga fordringar, koncernföretag", "Other receivables, group companies", "BR"),
    ("1690", "Övriga kortfristiga fordringar", "Other current receivables", "BR"),
    ("1930", "Kassa och bank", "Cash and bank", "BR"),
    ("2081", "Aktiekapital", "Share capital", "BR"),
    ("2090", "Balanserade vinstmedel", "Retained earnings", "BR"),
    ("2095", "Omräkningsreserv", "Translation reserve", "BR"),
    ("2099", "Periodens resultat", "Result for the period", "BR"),
    ("2350", "Skulder till kreditinstitut", "Bank loans", "BR"),
    ("2360", "Lån från koncernföretag", "Loans from group companies", "BR"),
    ("2440", "Leverantörsskulder", "Trade payables", "BR"),
    ("2460", "Leverantörsskulder, koncernföretag", "Trade payables, group companies", "BR"),
    ("2610", "Momsskulder", "VAT payable", "BR"),
    ("2710", "Personalrelaterade skulder", "Payroll liabilities", "BR"),
    ("2860", "Övriga skulder, koncernföretag", "Other liabilities, group companies", "BR"),
    ("2990", "Upplupna kostnader och övriga skulder", "Accruals and other liabilities", "BR"),
]
GROUP_NAME = {g[0]: g for g in GROUP}

# role -> (account, name, group account)
_SE = {
    "fa": ("1220", "Inventarier och verktyg", "1210"), "fa_dep": ("1229", "Ackumulerade avskrivningar på inventarier", "1210"),
    "invest": ("1310", "Andelar i koncernföretag", "1310"), "loan_ic_a": ("1320", "Långfristiga fordringar hos koncernföretag", "1320"),
    "inv": ("1460", "Lager av handelsvaror", "1410"), "ar": ("1510", "Kundfordringar", "1510"),
    "ar_ic": ("1560", "Kundfordringar hos koncernföretag", "1560"), "int_accr_a": ("1661", "Upplupna ränteintäkter, koncernföretag", "1680"),
    "prepaid_tax": ("1630", "Avräkning för skatter och avgifter (skattekonto)", "1690"), "bank": ("1930", "Företagskonto Kattegatt Bank", "1930"),
    "equity_sc": ("2081", "Aktiekapital", "2081"), "equity_re": ("2091", "Balanserad vinst eller förlust", "2090"),
    "bank_loan": ("2350", "Skulder till kreditinstitut", "2350"), "ap": ("2440", "Leverantörsskulder", "2440"),
    "ap_ic": ("2460", "Leverantörsskulder till koncernföretag", "2460"),
    "vat_out": ("2611", "Utgående moms på försäljning inom Sverige, 25 %", "2610"),
    "vat_out_rc": ("2614", "Utgående moms omvänd skattskyldighet, 25 %", "2610"),
    "vat_in": ("2641", "Debiterad ingående moms", "2610"), "vat_in_rc": ("2645", "Beräknad ingående moms på förvärv från utlandet", "2610"),
    "vat_settle": ("2650", "Redovisningskonto för moms", "2610"), "tax_liab": ("2710", "Personalskatt", "2710"),
    "social_liab": ("2730", "Lagstadgade sociala avgifter och särskild löneskatt", "2710"),
    "pension_liab": ("2740", "Avtalade sociala avgifter (pension)", "2710"),
    "accr": ("2990", "Övriga upplupna kostnader och förutbetalda intäkter", "2990"),
    "rev_dom": ("3001", "Försäljning inom Sverige, 25 % moms", "3010"), "rev_exp": ("3105", "Försäljning varor till land utanför EU", "3010"),
    "rev_eu": ("3108", "Försäljning varor till annat EU-land, momsfri", "3010"),
    "rev_ic": ("3150", "Försäljning varor till koncernföretag", "3020"),
    "mgmt_rev_dom": ("3591", "Management fee koncernföretag, Sverige", "3030"),
    "mgmt_rev_eu": ("3308", "Management fee koncernföretag, EU (omvänd skattskyldighet)", "3030"),
    "mgmt_rev_exp": ("3305", "Management fee koncernföretag, utanför EU", "3030"),
    "fx_gain": ("3960", "Valutakursvinster på fordringar och skulder av rörelsekaraktär", "7960"),
    "purch_dom": ("4010", "Inköp av handelsvaror", "4010"), "purch_eu": ("4056", "Inköp av varor från annat EU-land, 25 %", "4010"),
    "inv_change": ("4990", "Lagerförändring, handelsvaror", "4010"),
    "rent": ("5010", "Lokalhyra", "5010"), "energy": ("5310", "El för drift", "5010"),
    "lease": ("5220", "Hyra av inventarier och verktyg (truckar)", "5030"), "packaging": ("5460", "Förbrukningsmaterial och emballage", "5030"),
    "freight": ("5710", "Frakter och transporter", "5020"), "travel": ("5800", "Resekostnader", "5030"),
    "telecom": ("6210", "Telekommunikation", "5030"), "insurance": ("6310", "Företagsförsäkringar", "5030"),
    "audit": ("6420", "Ersättningar till revisor", "5030"), "it": ("6540", "IT-tjänster", "5030"),
    "consulting": ("6550", "Konsultarvoden", "5030"), "bank_fees": ("6570", "Bankkostnader", "5030"),
    "legal": ("6580", "Advokat- och rättegångskostnader", "5030"), "temp": ("6800", "Inhyrd personal", "5030"),
    "office": ("6110", "Kontorsmateriel och lokalservice", "5030"),
    "mgmt_cost": ("6992", "Management fee, Lindqvist Nordic Group AB", "5040"),
    "salaries": ("7210", "Löner till tjänstemän och kollektivanställda", "7010"),
    "pension": ("7410", "Pensionsförsäkringspremier", "7010"), "social": ("7510", "Lagstadgade sociala avgifter", "7010"),
    "fx_loss": ("7960", "Valutakursförluster på fordringar och skulder av rörelsekaraktär", "7960"),
    "depr": ("7832", "Avskrivningar på inventarier och verktyg", "7810"),
    "div_income": ("8012", "Utdelning på andelar i koncernföretag", "8010"),
    "int_ic_rev": ("8311", "Ränteintäkter från koncernföretag", "8310"),
    "fin_fx": ("8330", "Valutakursdifferenser på långfristiga fordringar, koncernföretag", "8430"),
    "int_ext": ("8410", "Räntekostnader för långfristiga skulder till kreditinstitut", "8420"),
}
_DE = {
    "fa": ("034000", "Betriebs- und Geschäftsausstattung", "1210"), "fa_dep": ("034900", "Wertberichtigung BGA", "1210"),
    "inv": ("039000", "Handelswaren", "1410"), "equity_sc": ("080000", "Gezeichnetes Kapital", "2081"),
    "equity_re": ("086000", "Gewinnvortrag vor Verwendung", "2090"), "bank": ("113100", "Elbufer Bank Kontokorrent", "1930"),
    "ar": ("140000", "Forderungen aus Lieferungen und Leistungen", "1510"),
    "ar_ic": ("141000", "Forderungen gegen verbundene Unternehmen", "1560"),
    "prepaid_tax": ("145000", "Steuervorauszahlungen KSt/GewSt", "1690"),
    "vat_in": ("154000", "Vorsteuer 19 %", "2610"), "vat_in_rc": ("154100", "Vorsteuer innergem. Erwerb / §13b 19 %", "2610"),
    "ap": ("160000", "Verbindlichkeiten aus Lieferungen und Leistungen", "2440"),
    "ap_ic": ("161000", "Verbindlichkeiten gegenüber verbundenen Unternehmen", "2460"),
    "loan_ic_l": ("171000", "Darlehen Lindqvist Nordic Group AB", "2360"),
    "other_ic_l": ("172000", "Sonstige Verbindlichkeiten gg. verbundene Unternehmen", "2860"),
    "tax_liab": ("174100", "Verbindlichkeiten Lohn- und Kirchensteuer", "2710"),
    "social_liab": ("174200", "Verbindlichkeiten soziale Sicherheit", "2710"),
    "vat_out": ("175000", "Umsatzsteuer 19 %", "2610"), "vat_out_rc": ("175100", "Umsatzsteuer innergem. Erwerb / §13b 19 %", "2610"),
    "vat_settle": ("176000", "Umsatzsteuer-Vorauszahlungen (Zahllast)", "2610"),
    "accr": ("199000", "Sonstige Verbindlichkeiten und Abgrenzungen", "2990"),
    "rev_dom": ("800000", "Umsatzerlöse Inland 19 %", "3010"), "rev_eu": ("800100", "Umsatzerlöse innergem. Lieferungen", "3010"),
    "rev_exp": ("800200", "Umsatzerlöse Ausfuhr Drittland", "3010"), "rev_ic": ("800500", "Umsatzerlöse verbundene Unternehmen", "3020"),
    "purch_dom": ("540000", "Wareneingang Handelswaren 19 %", "4010"), "purch_eu": ("540100", "Wareneingang innergem. Erwerb", "4010"),
    "purch_ic": ("540500", "Wareneingang von verbundenen Unternehmen", "4020"),
    "inv_change": ("549000", "Bestandsveränderung Handelswaren", "4010"),
    "salaries": ("410000", "Gehälter und Löhne", "7010"), "social": ("420000", "Gesetzliche soziale Aufwendungen", "7010"),
    "rent": ("470000", "Miete Lager und Büro Billbrook", "5010"), "lease": ("471000", "Leasing Flurförderzeuge", "5030"),
    "packaging": ("472000", "Verpackungsmaterial", "5030"), "freight": ("473000", "Ausgangsfrachten", "5020"),
    "energy": ("474000", "Energie", "5010"), "temp": ("475000", "Fremdpersonal (Arbeitnehmerüberlassung)", "5030"),
    "mgmt_cost": ("476000", "Konzernumlage Management Fee", "5040"), "it": ("477000", "EDV-Dienstleistungen", "5030"),
    "office": ("478000", "Reinigung und Bürobedarf", "5030"), "telecom": ("478500", "Telekommunikation", "5030"),
    "audit": ("478800", "Rechts- und Beratungskosten, Abschlussprüfung", "5030"), "bank_fees": ("479000", "Nebenkosten Geldverkehr", "5030"),
    "depr": ("482000", "Abschreibungen auf Sachanlagen", "7810"),
    "int_ic_cost": ("275000", "Zinsaufwand verbundene Unternehmen", "8410"),
    "fx_gain": ("284000", "Erträge aus Kursdifferenzen", "7960"), "fx_loss": ("230000", "Aufwendungen aus Kursdifferenzen", "7960"),
}
_ES = {
    "equity_sc": ("10000000", "Capital social", "2081"), "equity_re": ("11300000", "Reservas voluntarias", "2090"),
    "loan_ic_l": ("16330000", "Otras deudas a largo plazo con empresas del grupo", "2360"),
    "fa": ("21600000", "Mobiliario y equipos", "1210"), "fa_dep": ("28160000", "Amortización acumulada de mobiliario y equipos", "1210"),
    "inv": ("30000000", "Mercaderías", "1410"), "ap": ("40000000", "Proveedores", "2440"),
    "ap_ic": ("40300000", "Proveedores, empresas del grupo", "2460"), "ar": ("43000000", "Clientes", "1510"),
    "prepaid_tax": ("47300000", "Hacienda Pública, retenciones y pagos a cuenta", "1690"),
    "vat_in": ("47200000", "Hacienda Pública, IVA soportado", "2610"),
    "vat_out": ("47700000", "Hacienda Pública, IVA repercutido", "2610"),
    "vat_settle": ("47500000", "Hacienda Pública, acreedora por IVA", "2610"),
    "tax_liab": ("47510000", "Hacienda Pública, acreedora por retenciones practicadas", "2710"),
    "social_liab": ("47600000", "Organismos de la Seguridad Social, acreedores", "2710"),
    "accr": ("41000000", "Acreedores por prestaciones de servicios", "2990"),
    "bank": ("57200001", "Banco de Levante, c/c", "1930"), "bank2": ("57200002", "Caixa Turia, c/c", "1930"),
    "purch_dom": ("60000000", "Compras de mercaderías", "4010"), "purch_eu": ("60000001", "Compras intracomunitarias de mercaderías", "4010"),
    "purch_ic": ("60000002", "Compras de mercaderías a empresas del grupo", "4020"),
    "packaging": ("60200000", "Compras de otros aprovisionamientos (embalajes)", "5030"),
    "inv_change": ("61000000", "Variación de existencias de mercaderías", "4010"),
    "rent": ("62100000", "Arrendamientos y cánones (nave)", "5010"), "lease": ("62100001", "Renting de carretillas", "5030"),
    "audit": ("62300000", "Servicios de profesionales independientes", "5030"),
    "mgmt_cost": ("62300001", "Servicios de gestión del grupo (management fee)", "5040"),
    "freight": ("62400000", "Transportes", "5020"), "bank_fees": ("62600000", "Servicios bancarios y similares", "5030"),
    "energy": ("62800000", "Suministros", "5010"), "office": ("62900000", "Otros servicios", "5030"),
    "it": ("62900001", "Servicios informáticos", "5030"), "telecom": ("62900002", "Comunicaciones", "5030"),
    "salaries": ("64000000", "Sueldos y salarios", "7010"), "social": ("64200000", "Seguridad Social a cargo de la empresa", "7010"),
    "int_ic_cost": ("66200000", "Intereses de deudas con empresas del grupo", "8410"),
    "fx_loss": ("66800000", "Diferencias negativas de cambio", "7960"),
    "depr": ("68100000", "Amortización del inmovilizado material", "7810"),
    "rev_dom": ("70000000", "Ventas de mercaderías", "3010"), "rev_eu": ("70000001", "Ventas de mercaderías, entregas intracomunitarias", "3010"),
    "fx_gain": ("76800000", "Diferencias positivas de cambio", "7960"),
    "net_wage_liab": ("46500000", "Remuneraciones pendientes de pago", "2710"),
    "int_accr_l": ("51330000", "Otras deudas a corto plazo con empresas del grupo (intereses)", "2860"),
    "rent_wht": ("47510001", "Hacienda Pública, acreedora por retenciones (alquileres, mod. 115)", "2710"),
}
_UK = {
    "fa": ("0030", "Office Equipment and Racking", "1210"), "fa_dep": ("0031", "Office Equipment Depreciation", "1210"),
    "inv": ("1001", "Stock", "1410"), "ar": ("1100", "Debtors Control Account", "1510"),
    "prepaid": ("1103", "Prepayments", "1690"),
    "bank": ("1200", "Bank Current Account", "1930"), "ap": ("2100", "Creditors Control Account", "2440"),
    "accr": ("2109", "Accruals", "2990"), "vat_out": ("2200", "Sales Tax Control Account", "2610"),
    "vat_in": ("2201", "Purchase Tax Control Account", "2610"), "vat_settle": ("2202", "VAT Liability", "2610"),
    "tax_liab": ("2210", "P.A.Y.E.", "2710"), "social_liab": ("2211", "National Insurance", "2710"),
    "net_wage_liab": ("2220", "Net Wages", "2710"), "pension_liab": ("2230", "Pension Fund", "2710"),
    "loan_ic_l": ("2310", "Intercompany Loan - Lindqvist Nordic Group AB", "2360"),
    "int_accr_l": ("2320", "Accrued Interest - Intercompany Loan", "2860"),
    "equity_sc": ("3000", "Ordinary Shares", "2081"), "equity_re": ("3200", "Profit and Loss Account", "2090"),
    "rev_dom": ("4000", "Sales - UK", "3010"), "rev_exp": ("4001", "Sales - Export", "3010"),
    "purch_dom": ("5000", "Materials Purchased", "4010"), "purch_ic": ("5001", "Purchases - Lindqvist Sverige AB", "4020"),
    "packaging": ("5002", "Packaging Materials", "5030"), "freight": ("5100", "Carriage", "5020"),
    "inv_change": ("5201", "Stock Movement", "4010"),
    "salaries": ("7000", "Gross Wages", "7010"), "social": ("7006", "Employers N.I.", "7010"), "pension": ("7007", "Employers Pensions", "7010"),
    "temp": ("7005", "Agency Staff", "5030"), "rent": ("7100", "Rent", "5010"), "energy": ("7200", "Electricity", "5010"),
    "telecom": ("7502", "Telephone and Internet", "5030"), "audit": ("7600", "Accountancy and Audit Fees", "5030"),
    "mgmt_cost": ("7605", "Group Management Charges", "5040"), "lease": ("7700", "Equipment Hire (Forklifts)", "5030"),
    "office": ("7801", "Cleaning", "5030"), "it": ("7505", "Computer Costs and IT Support", "5030"),
    "bank_fees": ("7901", "Bank Charges", "5030"), "int_ic_cost": ("7903", "Loan Interest - Intercompany", "8410"),
    "depr": ("8000", "Depreciation", "7810"),
    "fx_gain": ("7906", "Exchange Rate Variance", "7960"), "fx_loss": ("7906", "Exchange Rate Variance", "7960"),
}
ROLE = {"NG": _SE, "SE": _SE, "DE": _DE, "ES": _ES, "UK": _UK}
ACCOUNT = {co: {a: (n, g) for (a, n, g) in roles.values()} for co, roles in ROLE.items()}


def acct(co, role):
    return ROLE[co][role][0]


def group_of(co, account, partner=""):
    """Group account of a local account; a partner (IC counterparty) moves trade items to the IC lines."""
    g = ACCOUNT[co][account][1]
    if partner and g in ("1510", "2440"):
        return {"1510": "1560", "2440": "2460"}[g]
    return g


# ---------------------------------------------------------------- business plan per month (local currency)
ALL_MONTHS = PRE + PERIOD
BASE_REV = {"SE": Decimal("95800000"), "DE": Decimal("5000000"), "ES": Decimal("2000000"), "UK": Decimal("2000000")}
SEASON = {
    "SE": {3: 1.02, 4: 0.98, 5: 1.01, 6: 1.04, 7: 0.66, 8: 0.98, 9: 1.10, 10: 1.12, 11: 1.06},
    "DE": {3: 1.01, 4: 0.99, 5: 0.97, 6: 1.00, 7: 0.97, 8: 0.86, 9: 1.05, 10: 1.08, 11: 1.04},
    "ES": {3: 1.03, 4: 0.97, 5: 1.02, 6: 1.06, 7: 1.05, 8: 0.52, 9: 1.08, 10: 1.10, 11: 1.06},
    "UK": {3: 1.01, 4: 0.98, 5: 1.00, 6: 1.00, 7: 0.98, 8: 0.93, 9: 1.00, 10: 1.03, 11: 1.00},
}
GM = {  # gross margin on external sales, by month (the story: UK drops in Q2)
    "SE": {m: 0.270 for m in range(1, 13)} | {7: 0.272},
    "DE": {3: 0.247, 4: 0.246, 5: 0.246, 6: 0.246, 7: 0.247, 8: 0.245, 9: 0.243, 10: 0.242, 11: 0.244},
    "ES": {3: 0.220, 4: 0.219, 5: 0.220, 6: 0.219, 7: 0.220, 8: 0.218, 9: 0.215, 10: 0.214, 11: 0.215},
    "UK": {3: 0.253, 4: 0.252, 5: 0.252, 6: 0.254, 7: 0.251, 8: 0.250, 9: 0.224, 10: 0.221, 11: 0.223},
}
IC_SHARE = {"DE": 0.40, "ES": 0.70, "UK": 0.55}   # share of goods bought from Sweden
DE_TO_ES_SHARE = 0.08                            # pneumatics from Hamburg


def rev_target(co, y, m):
    return BASE_REV[co] * Decimal(str(SEASON[co][m])) * Decimal(str(round(1 + R("revnoise", co, y, m).gauss(0, 0.012), 4)))


# ---------------------------------------------------------------- external sales invoices
SALES = []   # one row per external customer invoice / credit note


def build_sales():
    for co in ("SE", "DE", "ES", "UK"):
        cal = CAL[co]
        custs = [c for c in CUSTOMERS if c["company"] == co]
        for (y, m) in ALL_MONTHS:
            target = rev_target(co, y, m)
            active = []
            for c in custs:
                r = R("active", co, c["id"], y, m)
                if c["group_key"] == "HOLLINS" and D(y, m, 1) >= D(2026, 9, 1):
                    continue
                if c["tier"] == "C" and r.random() < 0.25:
                    continue
                if co == "SE" and m == 7 and c["tier"] == "C" and r.random() < 0.5:
                    continue
                active.append(c)
            wsum = sum(Decimal(str(c["weight"])) for c in active)
            days = bdays(y, m, cal)
            for c in active:
                r = R("sales", co, c["id"], y, m)
                share = Decimal(str(c["weight"])) / wsum * target * Decimal(str(round(r.uniform(0.82, 1.18), 4)))
                if c["tier"] == "A":
                    dates = weekdays_in(y, m, 4, cal) if co != "ES" else weekdays_in(y, m, 3, cal)
                elif c["tier"] == "B":
                    dates = [d for i, d in enumerate(weekdays_in(y, m, 4, cal)) if i % 2 == 1] or [days[-1]]
                else:
                    dates = [days[r.randint(len(days) // 3, len(days) - 1)]]
                if co == "UK" and c["tier"] != "C":
                    dates = [last_bd(y, m, cal)] if c["tier"] == "B" else dates
                ws = [r.uniform(0.6, 1.4) for _ in dates]
                tot_w = sum(ws)
                for d, w in zip(dates, ws):
                    net = q(share * Decimal(str(w / tot_w)))
                    if net < 150:
                        net = q(150 + r.randint(0, 900))
                    SALES.append(_sale(co, c, d, net, "invoice"))
            # a few credit notes for returns
            r = R("cn", co, y, m)
            for _ in range({"SE": 4, "DE": 2, "ES": 1, "UK": 2}[co]):
                c = r.choice(custs[:40])
                d = days[r.randint(3, len(days) - 1)]
                SALES.append(_sale(co, c, d, -q(r.uniform(300, 9000) * (10 if co == "SE" else 1)), "credit"))
    SALES.sort(key=lambda s: (s["company"], s["date"], s["customer"], s["net"]))
    # invoice numbers per company (Fortnox and SAP share the sequence with the intercompany invoices: see number_all)
    # customer payments
    for s in SALES:
        c = CUST[(s["company"], s["customer"])]
        r = R("pay", s["company"], s["customer"], s["date"], s["net"])
        beh, *pay = c["behaviour"].split("|")
        if s["kind"] == "credit":
            s["payments"] = []   # settled against the next invoice: see below
            continue
        delay = s["terms_days"] + (r.randint(-6, 4) if beh == "ontime" else r.randint(8, 45))
        if r.random() < 0.015 and s["date"] >= D(2026, 8, 1):
            delay = 400   # disputed / stuck: still open
        if s["company"] == "ES" and pay and pay[0] == "remesa":
            # SEPA direct debit batches on the 5th and 20th: the invoice is charged in the first batch after its due date
            due = s["date"] + TD(days=s["terms_days"])
            pd_ = next_bd(due if due.day in (5, 20) else (D(due.year, due.month, 20) if due.day < 20 else D(*add_months(due.year, due.month, 1), 5)), "ES")
            if beh == "late" and r.random() < 0.08:
                s["returned"] = True   # devolución de recibo: charged in the batch, returned, paid later by transfer
                s["remesa_date"] = pd_
                pd_ = next_bd(pd_ + TD(days=r.randint(10, 25)), "ES")
            s["channel"] = "remesa"
        else:
            pd_ = next_bd(s["date"] + TD(days=delay), CAL[s["company"]])
            s["channel"] = "transfer"
        s["payments"] = [(pd_, s["total"])] if pd_ <= END else []
    # credit notes: deducted from the customer's next payment after the credit date
    for s in SALES:
        if s["kind"] != "credit":
            continue
        nxt = [x for x in SALES if x["company"] == s["company"] and x["customer"] == s["customer"] and x["kind"] == "invoice"
               and x["payments"] and x["payments"][0][0] > s["date"]]
        if nxt:
            pdx = min(x["payments"][0][0] for x in nxt)
            s["payments"] = [(pdx, s["total"])]
    for s in SALES:
        paid = sum((a for _, a in s["payments"]), Z)
        s["open_at_end"] = s["total"] - paid


def _sale(co, c, d, net, kind):
    cc = c["country"]
    if co == "SE":
        code, rate_ = ("dom", Decimal("0.25")) if cc == "SE" else (("eu", Z) if cc in ("DK", "FI") else ("exp", Z))
        ccy = "SEK" if cc == "SE" else "EUR"
    elif co == "DE":
        code, rate_ = ("dom", Decimal("0.19")) if cc == "DE" else ("eu", Z)
        ccy = "EUR"
    elif co == "ES":
        code, rate_ = ("dom", Decimal("0.21")) if cc == "ES" else ("eu", Z)
        ccy = "EUR"
    else:
        code, rate_ = ("dom", Decimal("0.20")) if cc == "GB" else ("exp", Z)
        ccy = "GBP"
    if ccy == "EUR" and co == "SE":
        net = q(net / rate(d, "EUR"))
    vat = q(net * rate_)
    return dict(company=co, number="", customer=c["id"], date=d, due=d + TD(days=c["terms_days"]), ccy=ccy, net=net,
                vat=vat, total=net + vat, vat_code=code, vat_rate=str(rate_), kind=kind, terms_days=c["terms_days"],
                payments=[], channel="", returned=False, remesa_date=None)


build_sales()


# ---------------------------------------------------------------- cost of sales and purchase plan
def sales_local(co, y, m):
    """External net revenue of a company in local currency for a month (SE's EUR invoices at the invoice-date rate)."""
    t = Z
    for s in SALES:
        if s["company"] == co and (s["date"].year, s["date"].month) == (y, m):
            t += q(s["net"] * rate(s["date"], s["ccy"])) if s["ccy"] != CCY[co] else s["net"]
    return t


PLAN = {}   # (co, y, m) -> dict(cogs, purchases, ic_target, de_es_target, ext_goods)
for _co in ("DE", "ES", "UK"):
    for (_y, _m) in ALL_MONTHS:
        _r = R("plan", _co, _y, _m)
        _cogs = q(sales_local(_co, _y, _m) * Decimal(str(1 - GM[_co][_m])))
        _pur = q(_cogs * Decimal(str(round(1 + _r.uniform(-0.03, 0.035), 4))))
        _ic = q(_pur * Decimal(str(IC_SHARE[_co])))
        _dees = q(_pur * Decimal(str(DE_TO_ES_SHARE))) if _co == "ES" else Z
        PLAN[(_co, _y, _m)] = dict(cogs=_cogs, purchases=_pur, ic_target=_ic, de_es_target=_dees, ext_goods=_pur - _ic - _dees)


# ---------------------------------------------------------------- intercompany documents
IC = []        # every intercompany invoice / credit note / interest note / fee invoice (and the dividend)
IC_LINES = []


def _ic(**k):
    base = dict(id="", seller="", buyer="", kind="", number="", date=None, due=None, ccy="", net=Z, vat=Z, total=Z,
                vat_note="", period="", seller_book=None, buyer_books=None, payments=[], trap="", note="", ref="",
                cost_sek=Z, rate_basis="")
    base.update(k)
    base["total"] = base["net"] + base["vat"]
    if base["buyer_books"] is None:
        base["buyer_books"] = [(base["date"], base["total"])]
    if base["seller_book"] is None:
        base["seller_book"] = base["date"]
    IC.append(base)
    return base


def _goods_lines(key, target, d, ccy, buyer, seller="SE"):
    r = R("iclines", key)
    fams = {"DE": ["BRG", "PTR", "HYD", "SEA", "MRO"], "ES": ["BRG", "PTR", "PNE", "HYD", "SEA", "MRO"],
            "UK": ["BRG", "PTR", "PNE", "HYD", "SEA", "MRO"]}[buyer] if seller == "SE" else ["PNE"]
    pool = [p for p in PRODUCTS if p["family"] in fams]
    k = min(len(pool), r.randint(12, 26)) if seller == "SE" else min(len(pool), r.randint(4, 6))
    items = r.sample(pool, k)
    ws = [r.uniform(0.3, 1.7) for _ in items]
    tw = sum(ws)
    lines = []
    for p, w in zip(items, ws):
        price = ic_unit_price(p, d, ccy, buyer)
        if seller == "DE":
            price = q(p["cost_sek"] * Decimal("1.06") * Decimal("0.97") / BUDGET_RATE["EUR"])
        qty = max(1, int(float(target) * w / tw / float(price)))
        if price < 60 and qty > 20:
            qty = qty // 10 * 10
        lines.append(dict(sku=p["sku"], description=p["description"], family=p["family"], qty=qty, unit_price=price,
                          amount=q(price * qty),
                          unit_cost_sek=q(p["cost_sek"] * (PRICE_INCREASE if d >= PRICE_INCREASE_DATE else 1))))
    lines.sort(key=lambda x: x["sku"])
    return lines


def build_ic():
    seq = 0
    for buyer, wd in (("DE", 3), ("ES", 1), ("UK", 2)):
        ccy = CCY[buyer]
        for (y, m) in ALL_MONTHS:
            dates = weekdays_in(y, m, wd, "SE")
            tgt = PLAN[(buyer, y, m)]["ic_target"] / len(dates)
            for d in dates:
                seq += 1
                key = f"SE-{buyer}-{d.isoformat()}"
                lines = _goods_lines(key, tgt, d, ccy, buyer)
                net = sum(l["amount"] for l in lines)
                doc = _ic(id=f"IC{seq:04d}", seller="SE", buyer=buyer, kind="goods", date=d, due=d + TD(days=60), ccy=ccy,
                          net=net, cost_sek=sum(q(l["qty"] * l["unit_cost_sek"]) for l in lines),
                          vat_note={"DE": "eu", "ES": "eu", "UK": "export"}[buyer], period=f"{y}-{m:02d}",
                          rate_basis="TP cost+8%" if buyer == "UK" and d >= PRICE_INCREASE_DATE else "TP cost+6%")
                for i, l in enumerate(lines, 1):
                    IC_LINES.append(dict(ic_id=doc["id"], line=i, **l))
        # Germany -> Spain: pneumatics, monthly
    for (y, m) in ALL_MONTHS:
        d = last_bd(y, m, "DE")
        seq += 1
        lines = _goods_lines(f"DE-ES-{d}", PLAN[("ES", y, m)]["de_es_target"], d, "EUR", "ES", seller="DE")
        net = sum(l["amount"] for l in lines)
        doc = _ic(id=f"IC{seq:04d}", seller="DE", buyer="ES", kind="goods", date=d, due=d + TD(days=60), ccy="EUR",
                  net=net, vat_note="eu", period=f"{y}-{m:02d}", rate_basis="TP cost+6%")
        for i, l in enumerate(lines, 1):
            IC_LINES.append(dict(ic_id=doc["id"], line=i, **l))
    # management fees: last business day of each month, 30 days
    old = {"SE": Decimal("1590000"), "DE": Decimal("79400"), "ES": Decimal("35190"), "UK": Decimal("31800")}
    new = {"SE": Decimal("1562400"), "DE": Decimal("82110"), "ES": Decimal("32260"), "UK": Decimal("33060")}
    for (y, m) in ALL_MONTHS:
        d = last_bd(y, m, "SE")
        for b in ("SE", "DE", "ES", "UK"):
            amt = new[b] if (y, m) >= (2026, 6) else old[b]
            trap = ""
            if b == "ES" and (y, m) in ((2026, 6), (2026, 7), (2026, 8)):
                amt, trap = old["ES"], "T19"
            seq += 1
            vat = q(amt * Decimal("0.25")) if b == "SE" else Z
            _ic(id=f"IC{seq:04d}", seller="NG", buyer=b, kind="fee", date=d, due=d + TD(days=30), ccy=CCY[b], net=amt,
                vat=vat, vat_note={"SE": "dom", "DE": "eu_service", "ES": "eu_service", "UK": "export_service"}[b],
                period=f"{y}-{m:02d}", trap=trap)
            if b == "UK" and (y, m) == (2026, 9):
                seq += 1
                _ic(id=f"IC{seq:04d}", seller="NG", buyer=b, kind="fee", date=d, due=d + TD(days=30), ccy="GBP",
                    net=amt, vat_note="export_service", period="2026-09", trap="T07", note="duplicate of the September fee")
    # interest notes
    seq += 1
    _ic(id=f"IC{seq:04d}", seller="NG", buyer="ES", kind="interest", date=D(2026, 5, 29), due=D(2026, 6, 29), ccy="EUR",
        net=Decimal("54000.00"), period="2025-06-01..2026-05-31", note="EUR 1,200,000 x 4.50% x 12/12 (30/360)")
    seq += 1
    _ic(id=f"IC{seq:04d}", seller="NG", buyer="UK", kind="interest", date=D(2026, 5, 29), due=D(2026, 6, 29), ccy="GBP",
        net=q(Decimal("1500000") * Decimal("0.0585") * 182 / 365), period="2025-12-01..2026-05-31",
        note="GBP 1,500,000 x 5.85% x 182/365")
    seq += 1
    _ic(id=f"IC{seq:04d}", seller="NG", buyer="DE", kind="interest", date=D(2026, 6, 30), due=D(2026, 7, 30), ccy="EUR",
        net=q(Decimal("4000000") * Decimal("0.041") * 91 / 360), period="2026-04-01..2026-06-30",
        note="EUR 4,000,000 x 4.10% x 91/360")
    seq += 1
    _ic(id=f"IC{seq:04d}", seller="NG", buyer="DE", kind="interest", date=D(2026, 9, 30), due=D(2026, 10, 30), ccy="EUR",
        net=q(Decimal("4000000") * Decimal("0.046") * 92 / 360), period="2026-07-01..2026-09-30",
        note="EUR 4,000,000 x 4.60% x 92/360 (contract: 4.10%)", trap="T08")
    seq += 1
    _ic(id=f"IC{seq:04d}", seller="NG", buyer="UK", kind="interest", date=D(2026, 11, 30), due=D(2026, 12, 30), ccy="GBP",
        net=q(Decimal("1500000") * Decimal("0.0585") * 183 / 365), period="2026-06-01..2026-11-30",
        note="GBP 1,500,000 x 5.85% x 183/365")
    # dividend Germany -> parent (not an invoice): resolution 15 Oct, paid 5 Nov
    seq += 1
    _ic(id=f"IC{seq:04d}", seller="NG", buyer="DE", kind="dividend", date=D(2026, 10, 15), due=D(2026, 11, 5), ccy="EUR",
        net=Decimal("1500000.00"), period="FY 2025/26", seller_book=D(2026, 11, 5), buyer_books=[(D(2026, 10, 15), Decimal("1500000.00"))],
        trap="T18", note="Gesellschafterbeschluss 15.10.2026; NG books the dividend only when the cash arrives")
    return seq


_IC_SEQ = build_ic()


def _find(seller, buyer, d, kind="goods"):
    return next(x for x in IC if x["seller"] == seller and x["buyer"] == buyer and x["date"] == d and x["kind"] == kind)


def _swap_digits(x):
    """A typing slip: two adjacent digits swapped in the hundreds and tens (41,870.50 -> 41,780.50)."""
    s = f"{x:.2f}"
    ip, dp = s.split(".")
    i = len(ip) - 3
    if ip[i] == ip[i + 1]:
        i -= 1
    ip = ip[:i] + ip[i + 1] + ip[i] + ip[i + 2:]
    return Decimal(ip + "." + dp)


def apply_ic_traps():
    global _IC_SEQ
    traps = {}
    # T06: July invoice to Spain issued in SEK; Spain converts at its bank's selling rate
    t = _find("SE", "ES", D(2026, 7, 14))
    for l in [l for l in IC_LINES if l["ic_id"] == t["id"]]:
        l["unit_price"] = q(l["unit_cost_sek"] * (1 + TP_MARKUP))
        l["amount"] = q(l["unit_price"] * l["qty"])
    t["ccy"] = "SEK"
    t["net"] = sum(l["amount"] for l in IC_LINES if l["ic_id"] == t["id"])
    t["total"] = t["net"]
    eur = q(t["total"] / ES_BANK_SEK_RATE)
    t["buyer_books"] = [(D(2026, 7, 16), eur)]
    t["buyer_ccy"] = "EUR"
    t["trap"], t["note"] = "T06", f"issued in SEK; Spain booked EUR {eur} at Banco de Levante's rate {ES_BANK_SEK_RATE}"
    traps["T06"] = t
    # T16: August invoice to Spain with Swedish VAT; Spain sends it back; credit note and new invoice on 3 Sep
    t = _find("SE", "ES", D(2026, 8, 11))
    t["vat"] = q(t["net"] * Decimal("0.25"))
    t["total"] = t["net"] + t["vat"]
    t["vat_note"] = "dom_error"
    t["buyer_books"] = []
    t["trap"], t["note"] = "T16", "issued with 25 % Swedish VAT by mistake; Spain did not book it"
    lines = [l for l in IC_LINES if l["ic_id"] == t["id"]]
    _IC_SEQ += 1
    cn = _ic(id=f"IC{_IC_SEQ:04d}", seller="SE", buyer="ES", kind="credit", date=D(2026, 9, 3), due=D(2026, 9, 3), ccy="EUR",
             net=-t["net"], vat=-t["vat"], vat_note="dom_error", period="2026-09", ref=t["id"], trap="T16",
             note="credit note for the invoice with Swedish VAT", buyer_books=[], cost_sek=-t["cost_sek"])
    for i, l in enumerate(lines, 1):
        IC_LINES.append(dict(ic_id=cn["id"], line=i, **{k: (-v if k in ("qty", "amount") else v) for k, v in l.items()
                                                       if k not in ("ic_id", "line")}))
    _IC_SEQ += 1
    nw = _ic(id=f"IC{_IC_SEQ:04d}", seller="SE", buyer="ES", kind="goods", date=D(2026, 9, 3), due=D(2026, 11, 2), ccy="EUR",
             net=t["net"], vat_note="eu", period="2026-09", ref=t["id"], trap="T16", cost_sek=t["cost_sek"],
             note="reissued without VAT (replaces the August invoice)", buyer_books=[(D(2026, 9, 4), t["net"])],
             rate_basis="TP cost+6%")
    for i, l in enumerate(lines, 1):
        IC_LINES.append(dict(ic_id=nw["id"], line=i, **{k: v for k, v in l.items() if k not in ("ic_id", "line")}))
    # T05: September invoice to Spain typed with two digits swapped
    t = _find("SE", "ES", D(2026, 9, 15))
    t["buyer_books"] = [(D(2026, 9, 17), _swap_digits(t["total"]))]
    t["trap"], t["note"] = "T05", f"Spain booked {_swap_digits(t['total'])} instead of {t['total']}"
    # T21: last November invoice to Spain still in transit: Spain books it in December
    t = _find("SE", "ES", D(2026, 11, 24))
    t["buyer_books"] = [(D(2026, 12, 2), t["total"])]
    t["trap"], t["note"] = "T21", "goods in transit at 30 Nov; Spain books the invoice on 2 Dec 2026"
    # T01: September invoice to the UK booked by the UK in October
    t = _find("SE", "UK", D(2026, 9, 30))
    t["buyer_books"] = [(D(2026, 10, 2), t["total"])]
    t["trap"], t["note"] = "T01", "the UK posted it on 2 Oct (goods received), Sweden on 30 Sep"
    # T04: credit note to the UK for returned goods, posted in Sage as a purchase invoice
    src = _find("SE", "UK", D(2026, 8, 5))
    sl = [l for l in IC_LINES if l["ic_id"] == src["id"]][:3]
    ret = []
    for l in sl:
        qty = max(1, l["qty"] // 6)
        ret.append(dict(l, qty=-qty, amount=-q(l["unit_price"] * qty)))
    net = sum(l["amount"] for l in ret)
    _IC_SEQ += 1
    cn = _ic(id=f"IC{_IC_SEQ:04d}", seller="SE", buyer="UK", kind="credit", date=D(2026, 8, 20), due=D(2026, 8, 20),
             ccy="GBP", net=net, vat_note="export", period="2026-08", ref=src["id"], trap="T04",
             buyer_books=[(D(2026, 8, 24), -net)], cost_sek=sum(q(l["qty"] * l["unit_cost_sek"]) for l in ret),
             note="returned goods; the UK posted the credit note as a purchase invoice (positive) and put it on hold")
    for i, l in enumerate(ret, 1):
        IC_LINES.append(dict({k: v for k, v in l.items() if k not in ("ic_id", "line")}, ic_id=cn["id"], line=i))
    # an ordinary credit note to Germany (returned goods, July): booked correctly by both
    src = _find("SE", "DE", D(2026, 7, 2))
    sl = [l for l in IC_LINES if l["ic_id"] == src["id"]][2:5]
    ret = [dict(l, qty=-max(1, l["qty"] // 5), amount=-q(l["unit_price"] * max(1, l["qty"] // 5))) for l in sl]
    net = sum(l["amount"] for l in ret)
    _IC_SEQ += 1
    cn = _ic(id=f"IC{_IC_SEQ:04d}", seller="SE", buyer="DE", kind="credit", date=D(2026, 7, 16), due=D(2026, 7, 16),
             ccy="EUR", net=net, vat_note="eu", period="2026-07", ref=src["id"],
             buyer_books=[(D(2026, 7, 17), net)], cost_sek=sum(q(l["qty"] * l["unit_cost_sek"]) for l in ret),
             note="returned goods (wrong bearing series)")
    for i, l in enumerate(ret, 1):
        IC_LINES.append(dict({k: v for k, v in l.items() if k not in ("ic_id", "line")}, ic_id=cn["id"], line=i))
    # T02: last November invoice to Germany never reached SAP
    t = _find("SE", "DE", D(2026, 11, 26))
    t["buyer_books"] = []
    t["trap"], t["note"] = "T02", "sent to an old e-mail address; Germany has not booked it (as of 7 Dec 2026)"
    # T03: an October invoice booked twice in SAP (PDF from e-mail and paper copy)
    t = _find("SE", "DE", D(2026, 10, 8))
    t["buyer_books"] = [(D(2026, 10, 12), t["total"]), (D(2026, 10, 19), t["total"])]
    t["trap"], t["note"] = "T03", "posted twice in SAP (12 and 19 Oct), paid once"
    # T15: September invoice paid short by EUR 3,250.00 (damaged pallet agreed by e-mail, no credit note)
    t = _find("SE", "DE", D(2026, 9, 3))
    t["trap"], t["note"] = "T15", "Germany paid EUR 3,250.00 short (damaged pallet, agreed by e-mail); no credit note issued"


apply_ic_traps()


def build_ic_payments():
    """The buyer pays each document on its due date (next business day), in the currency of what it booked."""
    for x in IC:
        cal = CAL[x["buyer"]]
        x.setdefault("buyer_ccy", x["ccy"])
        if x["kind"] == "dividend":
            x["payments"] = [dict(date=D(2026, 11, 5), amount=x["net"], paid_ccy="EUR", paid_amount=x["net"])]
            continue
        if x["kind"] == "credit":
            continue
        if not x["buyer_books"]:
            continue
        if x["trap"] == "T04":
            continue
        pd_ = next_bd(x["due"], cal)
        if pd_ > END:
            continue
        booked = x["buyer_books"][0][1]
        if x["trap"] == "T06":
            sek = q(booked * rate(pd_, "EUR"))
            x["payments"] = [dict(date=pd_, amount=sek, paid_ccy="EUR", paid_amount=booked)]
        elif x["trap"] == "T15":
            x["payments"] = [dict(date=pd_, amount=x["total"] - Decimal("3250.00"), paid_ccy=x["ccy"],
                                  paid_amount=x["total"] - Decimal("3250.00"), short=Decimal("3250.00"))]
        else:
            x["payments"] = [dict(date=pd_, amount=booked, paid_ccy=x["ccy"], paid_amount=booked)]
    # ordinary credit notes: deducted in the buyer's next payment to the same seller
    for x in IC:
        if x["kind"] != "credit" or x["trap"] in ("T04",):
            continue
        if x["trap"] == "T16":
            # the credit note cancels the August invoice in Sweden's ledger (matched on 3 Sep)
            x["payments"] = [dict(date=x["date"], amount=x["total"], paid_ccy=x["ccy"], paid_amount=Z, offset=x["ref"])]
            orig = next(o for o in IC if o["id"] == x["ref"])
            orig["payments"] = [dict(date=x["date"], amount=orig["total"], paid_ccy=orig["ccy"], paid_amount=Z, offset=x["id"])]
            continue
        nxt = sorted((p["date"], o["id"]) for o in IC for p in o["payments"]
                     if o["seller"] == x["seller"] and o["buyer"] == x["buyer"] and p["date"] > x["date"] and o["kind"] == "goods")
        if nxt:
            x["payments"] = [dict(date=nxt[0][0], amount=x["total"], paid_ccy=x["ccy"], paid_amount=x["total"])]


build_ic_payments()


# ---------------------------------------------------------------- external purchase invoices
PURCH = []


def _sup_number(s, k, d):
    r = R("supno", s["name"])
    base = r.randint(10000, 89000)
    n = base + k * r.randint(3, 40)
    cc = s["country"]
    if cc == "SE":
        return str(n + 100000)
    if cc == "DE":
        return r.choice(["RE-{y}-{n:05d}", "{n:06d}", "R{y}{n:05d}", "VR-{n:06d}"]).format(y=d.year, n=n)
    if cc == "IT":
        return f"{d.year}/VE/{n % 9000 + 100:04d}"
    if cc == "FI":
        return str(n + 300000)
    if cc == "ES":
        return r.choice(["FV{yy}-{n:05d}", "A/{y}/{n:06d}", "{y}-{n:05d}", "F{y}{n:06d}"]).format(y=d.year, yy=d.year % 100, n=n)
    return r.choice(["INV-{n:06d}", "SI{n:06d}", "{n:07d}", "INV{y}-{n:05d}"]).format(y=d.year, n=n)


def _dates(freq, y, m, co, r):
    cal = CAL[co]
    if freq == "weekly":
        return weekdays_in(y, m, 4, cal)
    if freq == "biweekly":
        w = weekdays_in(y, m, 4, cal)
        return [w[1], w[3]] if len(w) >= 4 else w[1:2]
    if freq == "quarterly":
        return [nth_bd(y, m, 1, cal)] if m in (3, 6, 9, 12) else []
    bd = bdays(y, m, cal)
    return [bd[r.randint(2, len(bd) - 3)]]


def build_purchases():
    counters = defaultdict(int)
    se_ext = {}
    for (y, m) in ALL_MONTHS:
        cogs = q(sales_local("SE", y, m) * Decimal(str(1 - GM["SE"][m])))
        cogs += sum((x["cost_sek"] for x in IC if x["seller"] == "SE" and x["kind"] in ("goods", "credit")
                     and (x["date"].year, x["date"].month) == (y, m)), Z)
        pur = q(cogs * Decimal(str(round(1 + R("plan", "SE", y, m).uniform(-0.025, 0.03), 4))))
        PLAN[("SE", y, m)] = dict(cogs=cogs, purchases=pur, ext_goods=pur)
        se_ext[(y, m)] = pur
    for (y, m) in ALL_MONTHS:   # Germany also buys the pneumatics it sells on to Spain
        ic_cost = sum((q(x["net"] / Decimal("1.06")) for x in IC if x["seller"] == "DE" and (x["date"].year, x["date"].month) == (y, m)), Z)
        pl = PLAN[("DE", y, m)]
        pl["cogs"] += ic_cost
        pl["ext_goods"] += q(ic_cost * Decimal(str(round(1 + R("plan-dees", y, m).uniform(-0.02, 0.03), 4))))
        pl["purchases"] = pl["ic_target"] + pl["ext_goods"]
    for co, specs in SUPPLIER_SPEC.items():
        sups = [s for s in SUPPLIERS if s["company"] == co]
        goods_share = sum(Decimal(str(s["amount"])) for s in sups if s["kind"] == "goods")
        for s in sups:
            for (y, m) in ALL_MONTHS:
                r = R("purch", co, s["id"], y, m)
                dates = _dates(s["freq"], y, m, co, r)
                if not dates:
                    continue
                if s["kind"] == "goods":
                    tgt = PLAN[(co, y, m)]["ext_goods"] * Decimal(s["amount"]) / goods_share
                    if s["ccy"] != CCY[co]:
                        tgt = tgt / rate(dates[0], s["ccy"])
                    month_amt = tgt
                else:
                    month_amt = Decimal(s["amount"])
                    if s["kind"] in ("freight", "packaging", "temp"):
                        month_amt *= Decimal(str(SEASON[co if co != "NG" else "SE"][m]))
                    if s["freq"] == "quarterly":
                        month_amt *= 3
                ws = [r.uniform(0.75, 1.25) if s["kind"] in ("goods", "freight", "temp", "packaging") else 1 for _ in dates]
                tw = sum(ws)
                for d, w in zip(dates, ws):
                    net = q(month_amt * Decimal(str(w / tw)))
                    if s["kind"] not in ("goods", "rent", "lease", "insurance"):
                        net = q(net * Decimal(str(round(r.uniform(0.93, 1.07), 4))))
                    counters[s["name"]] += 1
                    PURCH.append(_purch(co, s, d, net, _sup_number(s, counters[s["name"]], d)))
    PURCH.sort(key=lambda p: (p["company"], p["date"], p["supplier"], p["number"]))
    for p in PURCH:
        co = p["company"]
        due = p["date"] + TD(days=p["terms_days"])
        if p["kind"] == "rent" and co in ("SE", "NG", "DE", "ES"):
            due = p["date"] + TD(days=5)
        wd = {"SE": (1, 3), "NG": (1, 3), "DE": (2,), "UK": (4,), "ES": None}[co]
        pd_ = next_bd(due, CAL[co])
        if wd:
            while pd_.weekday() not in wd or not is_bd(pd_, CAL[co]):
                pd_ += TD(days=1)
        p["due"] = due
        p["payments"] = [(pd_, p["total"] - p["wht"])] if pd_ <= END else []


def _purch(co, s, d, net, number):
    cc = s["country"]
    vat_mode, vr = "dom", Z
    if co in ("SE", "NG"):
        vat_mode, vr = ("dom", Decimal("0.25")) if cc == "SE" else ("eu_rc", Decimal("0.25"))
        if s["kind"] in ("insurance",):
            vat_mode, vr = "exempt", Z
    elif co == "DE":
        vr = Decimal("0.19")
    elif co == "ES":
        vr = Decimal("0.21")
    else:
        vr = Decimal("0.20")
    vat = q(net * vr) if vat_mode == "dom" else Z
    wht = q(net * Decimal("0.19")) if (co == "ES" and s["kind"] == "rent") else Z
    return dict(company=co, supplier=s["id"], number=number, date=d, ccy=s["ccy"], net=net, vat=vat, vat_rate=str(vr),
                vat_mode=vat_mode, total=net + vat, wht=wht, kind=s["kind"], terms_days=s["terms_days"], due=None,
                payments=[], our_no="")


build_purchases()


# ---------------------------------------------------------------- document numbers
def number_all():
    def seq(docs, start, fmt):
        docs.sort(key=lambda x: (x["date"], x.get("customer", x.get("buyer", "")), x.get("id", ""), str(x["net"])))
        for i, d in enumerate(docs):
            d["number"] = fmt(start + i)
    seq([s for s in SALES if s["company"] == "SE"] + [x for x in IC if x["seller"] == "SE"], 48120, str)
    seq([x for x in IC if x["seller"] == "NG" and x["kind"] != "dividend"], 2611, str)
    seq([s for s in SALES if s["company"] == "DE"] + [x for x in IC if x["seller"] == "DE"], 90031200, str)
    seq([s for s in SALES if s["company"] == "ES" and s["kind"] == "invoice"], 851, lambda n: f"FV26-{n:05d}")
    seq([s for s in SALES if s["company"] == "ES" and s["kind"] == "credit"], 12, lambda n: f"R26-{n:04d}")
    seq([s for s in SALES if s["company"] == "UK"], 41250, str)
    for x in IC:
        if x["kind"] == "dividend":
            x["number"] = "Beschluss 15.10.2026"


number_all()


# ---------------------------------------------------------------- the books
VOUCHERS = []     # every voucher of every company, including the pre-period ones (pre=True: not handed over)
ROUND = Decimal("0.01")
PAYROLL = []      # monthly payroll totals per company (HR-sensitive)
DEPR = {"NG": Decimal("40000"), "SE": Decimal("820000"), "DE": Decimal("31000"), "ES": Decimal("9500"), "UK": Decimal("11000")}
GROSS = {"NG": Decimal("1020000"), "SE": Decimal("9300000"), "DE": Decimal("565750"), "ES": Decimal("186750"), "UK": Decimal("262350")}
BANK_FEES = {"NG": Decimal("6500"), "SE": Decimal("22000"), "DE": Decimal("1450"), "ES": Decimal("520"), "UK": Decimal("520")}
TAX_PREPAY = {"SE": [(12, Decimal("1050000"))], "DE": [(D(2026, 6, 10), Decimal("165000")), (D(2026, 9, 10), Decimal("165000"))],
              "ES": [(D(2026, 4, 20), Decimal("88000")), (D(2026, 10, 20), Decimal("88000"))]}
LOAN_IC = {"DE": (Decimal("4000000"), "EUR"), "UK": (Decimal("1500000"), "GBP"), "ES": (Decimal("1200000"), "EUR")}
INVEST = {"SE": Decimal("60000000"), "DE": Decimal("45000000"), "UK": Decimal("28000000"), "ES": Decimal("15000000")}
BANK_LOAN = Decimal("160000000")
BANK_LOAN_RATE = Decimal("0.042")
INIT = {  # balances at 1 Mar 2026 (start of the engine) besides open items; retained earnings is the balancing figure
    "NG": {"fa": Decimal("1650000"), "fa_dep": Decimal("-420000"), "bank": Decimal("31000000"),
           "bank_loan": -BANK_LOAN, "equity_sc": -CO["NG"]["share_capital"]},
    "SE": {"fa": Decimal("52000000"), "fa_dep": Decimal("-24000000"), "inv": Decimal("205000000"),
           "bank": Decimal("34000000"), "equity_sc": -CO["SE"]["share_capital"]},
    "DE": {"fa": Decimal("2900000"), "fa_dep": Decimal("-1500000"), "inv": Decimal("7400000"), "bank": Decimal("2350000"),
           "equity_sc": -CO["DE"]["share_capital"]},
    "ES": {"fa": Decimal("950000"), "fa_dep": Decimal("-500000"), "inv": Decimal("3500000"), "bank": Decimal("2350000"),
           "bank2": Decimal("260000"), "equity_sc": -CO["ES"]["share_capital"]},
    "UK": {"fa": Decimal("1100000"), "fa_dep": Decimal("-500000"), "inv": Decimal("3300000"), "bank": Decimal("1050000"),
           "equity_sc": -CO["UK"]["share_capital"]},
}
SERIES = {  # voucher series per system and event
    "Fortnox": dict(sale="B", sale_cn="B", ic_buy_cn="D", sale_pay="C", purch="D", purch_pay="E", manual="A", payroll="L", ic_sell="B", ic_sell_pay="C",
                    ic_buy="D", ic_buy_pay="E", fx="A", bank="A"),
    "SAP": dict(sale="DR", sale_cn="DG", sale_pay="DZ", purch="KR", purch_cn="KG", purch_pay="KZ", manual="SA",
                payroll="PR", ic_sell="DR", ic_sell_pay="DZ", ic_buy="KR", ic_buy_cn="KG", ic_buy_pay="KZ", fx="SA", bank="ZP"),
    "PDF": dict(sale="AS", sale_pay="AS", purch="AS", purch_pay="AS", manual="AS", payroll="AS", ic_sell="AS",
                ic_sell_pay="AS", ic_buy="AS", ic_buy_pay="AS", fx="AS", bank="AS"),
    "Sage": dict(sale="SI", sale_cn="SC", sale_pay="SR", purch="PI", purch_cn="PC", purch_pay="PP", manual="JD",
                 payroll="JD", ic_sell="SI", ic_sell_pay="SR", ic_buy="PI", ic_buy_cn="PC", ic_buy_pay="PP", fx="JD", bank="BP"),
}


class Book:
    def __init__(self, co):
        self.co = co
        self.local = CCY[co]
        self.items = {}
        self.sys = CO[co]["system"]

    def A(self, role):
        return acct(self.co, role)

    def post(self, date, kind, text, lines, src="", ref="", cp="", partner="", order=5):
        lines = [l for l in lines if l[1] != 0]
        tot = sum(l[1] for l in lines)
        assert tot == 0, (self.co, date, text, tot, lines)
        series = SERIES[self.sys].get(kind, SERIES[self.sys]["manual"])
        VOUCHERS.append(dict(company=self.co, series=series, kind=kind, date=date, text=text, src=src, ref=ref, cp=cp,
                             partner=partner, order=order, pre=date < START,
                             lines=[dict(account=a, amount=amt, partner=(o or {}).get("partner", ""),
                                         cp=(o or {}).get("cp", ""), tx_ccy=(o or {}).get("ccy", ""),
                                         tx_amount=(o or {}).get("fc", None), item=(o or {}).get("item", ""))
                                    for (a, amt, *rest) in lines for o in [rest[0] if rest else None]]))

    # open items -----------------------------------------------------------------------------------------------
    def open(self, key, account, ccy, fc, date, partner="", cp="", fin=False):
        carry = fc if ccy == self.local else q(fc * rate(date, ccy))
        self.items[key] = dict(account=account, ccy=ccy, fc=fc, carry=carry, partner=partner, cp=cp, fin=fin)
        return carry

    def settle(self, key, fc, cash_local):
        """Settle fc of an item; returns the lines (item, fx) for cash_local entering (+) or leaving (-) the bank."""
        it = self.items[key]
        part = it["carry"] if fc == it["fc"] else q(it["carry"] * fc / it["fc"])
        it["fc"] -= fc
        it["carry"] -= part
        out = [(it["account"], -part, dict(partner=it["partner"], cp=it["cp"], ccy=it["ccy"], fc=-fc, item=key))]
        diff = part - cash_local
        if diff:
            out.append(self.fx_line(-diff if False else diff, it["fin"]))
        if it["fc"] == 0:
            del self.items[key]
        return out

    def fx_line(self, amount, fin=False):
        """amount > 0 is a debit (loss)."""
        if fin:
            return (self.A("fin_fx"), amount)
        if self.co in ("ES",):
            return (self.A("fx_loss") if amount > 0 else self.A("fx_gain"), amount)
        return (self.A("fx_loss") if amount > 0 else self.A("fx_gain"), amount)

    def revalue(self, d):
        lines = []
        for key in sorted(self.items):
            it = self.items[key]
            if it["ccy"] == self.local:
                continue
            new = q(it["fc"] * rate(d, it["ccy"]))
            diff = new - it["carry"]
            if diff:
                it["carry"] = new
                lines.append((it["account"], diff, dict(partner=it["partner"], cp=it["cp"], ccy=it["ccy"], fc=Z, item=key)))
                lines.append(self.fx_line(-diff, it["fin"]))
        return lines


BOOKS = {co: Book(co) for co in CO}


def ic_label(co):
    return {"NG": "Lindqvist Nordic Group AB", "SE": "Lindqvist Sverige AB", "DE": "Lindqvist Deutschland GmbH",
            "ES": "Lindqvist Ibérica S.L.", "UK": "Lindqvist UK Ltd"}[co]


def _tx(ccy, fc, **k):
    return dict(ccy=ccy, fc=fc, **k)


def build_books():
    EV = defaultdict(list)   # co -> [(date, order, seq, fn)]
    n = [0]

    def ev(co, d, order, fn):
        n[0] += 1
        EV[co].append((d, order, n[0], fn))

    t0 = D(2026, 3, 1)
    # initial balances
    for co, bal in INIT.items():
        def _init(co=co, bal=bal):
            b = BOOKS[co]
            lines = [(b.A(role), amt) for role, amt in bal.items()]
            if co == "NG":
                for sub, (amt, ccy) in LOAN_IC.items():
                    lines.append((b.A("loan_ic_a"), b.open(f"LOAN-{sub}", b.A("loan_ic_a"), ccy, amt, t0 - TD(days=1), partner=sub, fin=True), dict(partner=sub, ccy=ccy, fc=amt)))
                for sub, amt in INVEST.items():
                    lines.append((b.A("invest"), amt, dict(partner=sub)))
                acc_uk = q(Decimal("1500000") * Decimal("0.0585") * 90 / 365)
                lines.append((b.A("int_accr_a"), b.open("ACCR-UK-init", b.A("int_accr_a"), "GBP", acc_uk, t0 - TD(days=1), partner="UK", fin=True), dict(partner="UK", ccy="GBP", fc=acc_uk)))
                lines.append((b.A("int_accr_a"), b.open("ACCR-ES-init", b.A("int_accr_a"), "EUR", Decimal("40500"), t0 - TD(days=1), partner="ES", fin=True), dict(partner="ES", ccy="EUR", fc=Decimal("40500"))))
            if co in LOAN_IC:
                amt, ccy = LOAN_IC[co]
                lines.append((b.A("loan_ic_l"), -amt, dict(partner="NG")))
            if co == "UK":
                acc = q(Decimal("1500000") * Decimal("0.0585") * 90 / 365)
                lines.append((b.A("int_accr_l"), -acc, dict(partner="NG")))
            lines.append((b.A("equity_re"), -sum(l[1] for l in lines)))
            b.post(t0, "manual", "Ingående balans" if co in ("NG", "SE") else "Opening balance", lines, src="IB")
        ev(co, t0, 0, _init)

    # external sales -------------------------------------------------------------------------------------------
    for s in SALES:
        co = s["company"]
        c = CUST[(co, s["customer"])]

        def _sale(s=s, co=co, c=c):
            b = BOOKS[co]
            key = f"S-{s['number']}"
            local_net = s["net"] if s["ccy"] == b.local else q(s["net"] * rate(s["date"], s["ccy"]))
            local_vat = s["vat"] if s["ccy"] == b.local else q(s["vat"] * rate(s["date"], s["ccy"]))
            carry = b.open(key, b.A("ar"), s["ccy"], s["total"], s["date"], cp=s["customer"])
            local_net = carry - local_vat
            kind = "sale" if s["kind"] == "invoice" else "sale_cn"
            text = {"SE": f"Kundfaktura {s['number']}, {c['name']}", "DE": f"{'Rechnung' if s['kind'] == 'invoice' else 'Gutschrift'} {s['number']} {c['name']}",
                    "ES": f"N/Fra. {s['number']} {c['name']}", "UK": f"{s['number']} {c['name']}"}[co]
            b.post(s["date"], kind, text, [(b.A("ar"), carry, _tx(s["ccy"], s["total"], cp=s["customer"], item=key)),
                                           (b.A("rev_" + s["vat_code"]), -local_net), (b.A("vat_out"), -local_vat)],
                   src="SALE", ref=s["number"], cp=s["customer"])
        ev(co, s["date"], 1, _sale)
        if s["returned"]:
            def _rem(s=s, co=co):
                b = BOOKS[co]
                b.post(s["remesa_date"], "sale_pay", f"Remesa SEPA - cobro recibo {s['number']}",
                       [(b.A("bank"), s["total"]), (b.A("ar"), -s["total"], dict(cp=s["customer"]))], src="REMESA", ref=s["number"], cp=s["customer"])
                b.post(next_bd(s["remesa_date"] + TD(days=4), "ES"), "sale_pay", f"Devolución recibo {s['number']}",
                       [(b.A("bank"), -s["total"] - Decimal("4.50")), (b.A("ar"), s["total"], dict(cp=s["customer"])), (b.A("bank_fees"), Decimal("4.50"))],
                       src="DEVOLUCION", ref=s["number"], cp=s["customer"])
            if s["remesa_date"] <= END:
                ev(co, s["remesa_date"], 3, _rem)
        for (pd_, amt) in s["payments"]:
            def _pay(s=s, co=co, pd_=pd_, amt=amt):
                b = BOOKS[co]
                key = f"S-{s['number']}"
                cash = amt if s["ccy"] == b.local else q(amt * rate(pd_, s["ccy"]))
                bank = "bank"
                if co == "ES":
                    beh = CUST[(co, s["customer"])]["behaviour"]
                    bank = "bank2" if CUST[(co, s["customer"])]["country"] == "PT" or s["returned"] else "bank"
                text = {"SE": f"Inbetalning kundfaktura {s['number']}", "DE": f"Zahlungseingang {s['number']}",
                        "ES": (f"Cobro remesa SEPA fra. {s['number']}" if s["channel"] == "remesa" and not s["returned"] else f"Cobro transferencia fra. {s['number']}"),
                        "UK": f"Receipt {s['number']}"}[co]
                b.post(pd_, "sale_pay", text, [(b.A(bank), cash)] + b.settle(key, amt, cash), src="SALE_PAY", ref=s["number"], cp=s["customer"])
            ev(co, pd_, 3, _pay)

    # external purchases ---------------------------------------------------------------------------------------
    for p in PURCH:
        co = p["company"]
        sp = SUPP[(co, p["supplier"])]

        def _pur(p=p, co=co, sp=sp):
            b = BOOKS[co]
            key = f"P-{p['supplier']}-{p['number']}"
            carry = b.open(key, b.A("ap"), p["ccy"], -(p["total"] - p["wht"]), p["date"], cp=p["supplier"])
            r_ = rate(p["date"], p["ccy"]) if p["ccy"] != b.local else Decimal(1)
            net_l, vat_l = q(p["net"] * r_), q(p["vat"] * r_)
            exp = b.A("purch_dom" if p["kind"] == "goods" and p["vat_mode"] == "dom" else
                      "purch_eu" if p["kind"] == "goods" else p["kind"])
            if co == "UK" and p["kind"] == "rent":
                exp = b.A("prepaid")
            lines = [(b.A("ap"), carry, _tx(p["ccy"], -(p["total"] - p["wht"]), cp=p["supplier"], item=key)), (exp, -carry - vat_l - (-q(p["wht"] * r_)))]
            lines[1] = (exp, net_l)
            if vat_l:
                lines.append((b.A("vat_in"), vat_l))
            if p["vat_mode"] == "eu_rc":
                rc = q(net_l * Decimal("0.25"))
                lines += [(b.A("vat_in_rc"), rc), (b.A("vat_out_rc"), -rc)]
            if p["wht"]:
                lines.append((b.A("rent_wht"), -p["wht"]))
            diff = sum(l[1] for l in lines)
            if diff:   # rounding between the converted net, VAT and total
                lines[1] = (exp, net_l - diff)
            text = {"SE": f"Leverantörsfaktura {sp['name']}, fakt.nr {p['number']}", "NG": f"Leverantörsfaktura {sp['name']}, fakt.nr {p['number']}",
                    "DE": f"{sp['name']} RE {p['number']}", "ES": f"S/Fra. {p['number']} {sp['name']}", "UK": f"{sp['name']} {p['number']}"}[co]
            b.post(p["date"], "purch", text, lines, src="PURCH", ref=p["number"], cp=p["supplier"])
        ev(co, p["date"], 1, _pur)
        for (pd_, amt) in p["payments"]:
            def _ppay(p=p, co=co, pd_=pd_, amt=amt, sp=sp):
                b = BOOKS[co]
                key = f"P-{p['supplier']}-{p['number']}"
                cash = amt if p["ccy"] == b.local else q(amt * rate(pd_, p["ccy"]))
                text = {"SE": f"Utbetalning {sp['name']} {p['number']}", "NG": f"Utbetalning {sp['name']} {p['number']}",
                        "DE": f"Zahlung {sp['name']} {p['number']}", "ES": f"Pago transferencia {sp['name']} fra. {p['number']}",
                        "UK": f"BACS {sp['name']} {p['number']}"}[co]
                b.post(pd_, "purch_pay", text, [(b.A("bank"), -cash)] + b.settle(key, -amt, -cash), src="PURCH_PAY", ref=p["number"], cp=p["supplier"])
            ev(co, pd_, 3, _ppay)

    # intercompany ---------------------------------------------------------------------------------------------
    for x in IC:
        _ic_events(x, ev)

    # payroll, taxes, fees, depreciation, month end ------------------------------------------------------------
    for co in CO:
        for (y, m) in ALL_MONTHS:
            _payroll_events(co, y, m, ev)
            _month_events(co, y, m, ev)

    allev = [e for co in CO for e in EV[co] if e[0] <= END]
    for d, order, k, fn in sorted(allev, key=lambda e: (e[0], e[1], e[2])):
        fn()


def _ic_events(x, ev):
    s_co, b_co = x["seller"], x["buyer"]
    kind = x["kind"]
    if kind == "dividend":
        def _decl(x=x):
            b = BOOKS["DE"]
            b.post(x["buyer_books"][0][0], "manual", "Gewinnausschüttung an Lindqvist Nordic Group AB lt. Gesellschafterbeschluss 15.10.2026",
                   [(b.A("equity_re"), x["net"]), (b.A("other_ic_l"), -x["net"], dict(partner="NG"))], src="DIVIDEND", ref=x["id"], partner="NG")
        ev("DE", x["buyer_books"][0][0], 1, _decl)

        def _dpay(x=x):
            p = x["payments"][0]
            b = BOOKS["DE"]
            b.post(p["date"], "bank", "Auszahlung Dividende an Lindqvist Nordic Group AB",
                   [(b.A("other_ic_l"), x["net"], dict(partner="NG")), (b.A("bank"), -x["net"])], src="DIVIDEND_PAY", ref=x["id"], partner="NG")
            g = BOOKS["NG"]
            sek = q(x["net"] * rate(p["date"], "EUR"))
            g.post(p["date"], "manual", "Utdelning Lindqvist Deutschland GmbH, EUR 1 500 000,00",
                   [(g.A("bank"), sek), (g.A("div_income"), -sek, dict(partner="DE"))], src="DIVIDEND", ref=x["id"], partner="DE")
        ev("DE", x["payments"][0]["date"], 2, _dpay)
        return

    # seller side
    def _sell(x=x):
        b = BOOKS[s_co]
        key = f"IC-{x['id']}"
        carry = b.open(key, b.A("ar_ic"), x["ccy"], x["total"], x["date"], partner=b_co)
        r_ = rate(x["date"], x["ccy"]) if x["ccy"] != b.local else Decimal(1)
        vat_l = q(x["vat"] * r_)
        if kind in ("goods", "credit"):
            rev = b.A("rev_ic")
        elif kind == "fee":
            rev = b.A({"SE": "mgmt_rev_dom", "DE": "mgmt_rev_eu", "ES": "mgmt_rev_eu", "UK": "mgmt_rev_exp"}[b_co])
        else:
            rev = b.A("int_ic_rev")
        lines = [(b.A("ar_ic"), carry, _tx(x["ccy"], x["total"], partner=b_co, item=key)), (rev, -(carry - vat_l), dict(partner=b_co))]
        if vat_l:
            lines.append((b.A("vat_out"), -vat_l))
        if kind == "interest" and s_co == "NG" and b_co in ("UK", "ES") and x["date"] >= D(2026, 5, 1):
            # the note replaces what was accrued: the accrued interest moves to the receivable
            keys = sorted(k for k in b.items if k.startswith(f"ACCR-{b_co}"))
            acc_lines, acc_fc = [], Z
            for k in keys:
                it = b.items[k]
                acc_fc += it["fc"]
                acc_lines += b.settle(k, it["fc"], q(it["fc"] * rate(x["date"], it["ccy"])))
            lines = [lines[0]] + acc_lines + [(rev, -q((x["total"] - acc_fc) * r_), dict(partner=b_co))]
            gap = sum(l[1] for l in lines)
            if gap:
                lines.append(b.fx_line(-gap, True))
        text = {"SE": f"Kundfaktura {x['number']}, {ic_label(b_co)}", "NG": f"Kundfaktura {x['number']}, {ic_label(b_co)}",
                "DE": f"Rechnung {x['number']} {ic_label(b_co)}"}[s_co]
        if kind == "credit":
            text = text.replace("Kundfaktura", "Kreditfaktura").replace("Rechnung", "Gutschrift")
        b.post(x["seller_book"], "ic_sell", text, lines, src="IC", ref=x["id"], partner=b_co)
    ev(s_co, x["seller_book"], 1, _sell)

    # buyer side
    for i, (bd, amt) in enumerate(x["buyer_books"]):
        def _buy(x=x, i=i, bd=bd, amt=amt):
            b = BOOKS[b_co]
            key = f"IC-{x['id']}-{i}"
            bccy = x.get("buyer_ccy", x["ccy"])
            carry = b.open(key, b.A("ap_ic") if b_co != "UK" else b.A("ap"), bccy, -amt, bd, partner=s_co)
            lines = [(b.items[key]["account"], carry, _tx(bccy, -amt, partner=s_co, item=key))]
            net = amt - (x["vat"] if x["trap"] != "T16" else Z)
            if kind in ("goods", "credit"):
                exp = b.A("purch_ic")
            elif kind == "fee":
                exp = b.A("mgmt_cost")
            else:
                exp = b.A("int_ic_cost")
            if kind == "interest" and b_co == "UK" and bd >= D(2026, 5, 1):
                exp = b.A("int_accr_l")    # the note settles what the UK accrued month by month
            lines.append((exp, net, dict(partner=s_co)))
            if x["vat"] and b_co == "SE":
                lines.append((b.A("vat_in"), x["vat"]))
            if kind in ("goods", "credit", "fee") and b_co in ("DE", "ES", "UK"):
                vr = {"DE": Decimal("0.19"), "ES": Decimal("0.21"), "UK": Decimal("0.20")}[b_co]
                rc = q(net * vr)
                lines += [(b.A("vat_in" if b_co != "DE" else "vat_in_rc"), rc), (b.A("vat_out" if b_co != "DE" else "vat_out_rc"), -rc)]
            text = {"SE": f"Leverantörsfaktura {ic_label(s_co)}, fakt.nr {x['number']}",
                    "DE": f"{ic_label(s_co)} RE {x['number']}" + (" (Gutschrift)" if kind == "credit" else ""),
                    "ES": f"S/Fra. {x['number']} {ic_label(s_co)}" + (" (abono)" if kind == "credit" else ""),
                    "UK": f"{ic_label(s_co)} inv {x['number']}"}[b_co]
            ser = "ic_buy_cn" if amt < 0 else "ic_buy"
            b.post(bd, ser, text, lines, src="IC", ref=x["id"], partner=s_co)
        ev(b_co, bd, 1, _buy)

    # payments: the buyer pays, the seller receives
    for p in x["payments"]:
        if p.get("offset"):
            if x["kind"] == "credit":
                def _off(x=x, p=p):
                    b = BOOKS[s_co]
                    inv = next(o for o in IC if o["id"] == x["ref"])
                    k1, k2 = f"IC-{inv['id']}", f"IC-{x['id']}"
                    l1 = b.settle(k1, inv["total"], q(inv["total"] * rate(p["date"], inv["ccy"])))
                    l2 = b.settle(k2, x["total"], q(x["total"] * rate(p["date"], x["ccy"])))
                    b.post(p["date"], "manual", f"Kvittning kreditfaktura {x['number']} mot faktura {inv['number']}", l1 + l2,
                           src="IC_OFFSET", ref=x["id"], partner=b_co)
                ev(s_co, p["date"], 2, _off)
            continue

        def _pay(x=x, p=p):
            bb, sb = BOOKS[b_co], BOOKS[s_co]
            # buyer
            key = f"IC-{x['id']}-0"
            if key in bb.items:
                it = bb.items[key]
                cash_b = p["paid_amount"]
                lines = [(bb.A("bank"), cash_b)]
                lines = [(lines[0][0], -cash_b)] + bb.settle(key, it["fc"], -cash_b)
                if p.get("short"):
                    lines = [l for l in lines if l[0] not in (bb.A("fx_gain"), bb.A("fx_loss"))]
                    lines.append((bb.A("purch_ic"), -p["short"], dict(partner=s_co)))
                tb = {"DE": f"Zahlung an {ic_label(s_co)} RE {x['number']}", "ES": f"Pago transferencia {ic_label(s_co)} fra. {x['number']}",
                      "UK": f"BACS {ic_label(s_co)} {x['number']}", "SE": f"Utbetalning {ic_label(s_co)} {x['number']}"}[b_co]
                bb.post(p["date"], "ic_buy_pay", tb, lines, src="IC_PAY", ref=x["id"], partner=s_co)
            # seller
            k = f"IC-{x['id']}"
            if k in sb.items:
                cash_s = p["amount"] if x["ccy"] == sb.local and p["paid_ccy"] == x["ccy"] else (
                    p["amount"] if x["ccy"] == sb.local else q(p["amount"] * rate(p["date"], x["ccy"])))
                fc = p["amount"]
                ts = {"SE": f"Inbetalning {ic_label(b_co)}, faktura {x['number']}", "NG": f"Inbetalning {ic_label(b_co)}, faktura {x['number']}",
                      "DE": f"Zahlungseingang {ic_label(b_co)} RE {x['number']}"}[s_co]
                sb.post(p["date"], "ic_sell_pay", ts, [(sb.A("bank"), cash_s)] + sb.settle(k, fc, cash_s), src="IC_PAY", ref=x["id"], partner=b_co)
        ev(b_co, p["date"], 3, _pay)


def _payday(co, y, m):
    if co in ("NG", "SE"):
        return prev_bd(D(y, m, 25), "SE")
    return last_bd(y, m, CAL[co])


def _payroll_events(co, y, m, ev):
    r = R("payroll", co, y, m)
    gross = q(GROSS[co] * Decimal(str(round(1 + r.uniform(-0.006, 0.008), 4))))
    if co == "ES" and m == 6:
        gross = q(gross * 2)          # paga extra de verano
    if co == "UK" and m == 7:
        gross = q(gross * Decimal("1.004"))
    cal = CAL[co]
    pd_ = _payday(co, y, m)
    ny, nm = add_months(y, m, 1)
    hc = HEADCOUNT[co]
    if co in ("NG", "SE"):
        tax, social, pension = q(gross * Decimal("0.296")), q(gross * Decimal("0.3142")), q(gross * Decimal("0.045"))
        net = gross - tax
        PAYROLL.append(dict(company=co, month=f"{y}-{m:02d}", headcount=hc, gross=gross, employee_tax=tax, employee_social=Z,
                            employer_social=social, employer_pension=pension, net_paid=net, pay_date=pd_))

        def _lon(co=co, d=pd_):
            b = BOOKS[co]
            b.post(d, "payroll", f"Lön {y}-{m:02d}", [(b.A("salaries"), gross), (b.A("tax_liab"), -tax), (b.A("bank"), -net)], src="PAYROLL")
            b.post(last_bd(y, m, "SE"), "payroll", f"Arbetsgivaravgifter och pension {y}-{m:02d}",
                   [(b.A("social"), social), (b.A("social_liab"), -social), (b.A("pension"), pension), (b.A("pension_liab"), -pension)], src="PAYROLL")
        ev(co, pd_, 4, _lon)
        due = next_bd(D(ny, nm, 17 if nm in (1, 8) else 12), "SE")

        def _skatt(co=co, d=due):
            b = BOOKS[co]
            b.post(d, "bank", f"Skatteverket: personalskatt och arbetsgivaravgifter {y}-{m:02d}",
                   [(b.A("tax_liab"), tax), (b.A("social_liab"), social), (b.A("bank"), -(tax + social))], src="TAXPAY")
        ev(co, due, 4, _skatt)
        pdue = last_bd(ny, nm, "SE")

        def _pens(co=co, d=pdue):
            b = BOOKS[co]
            b.post(d, "bank", f"Pensionspremie {y}-{m:02d} (ITP)", [(b.A("pension_liab"), pension), (b.A("bank"), -pension)], src="PENSION")
        ev(co, pdue, 4, _pens)
    elif co == "DE":
        lst, sv_an, sv_ag = q(gross * Decimal("0.212")), q(gross * Decimal("0.202")), q(gross * Decimal("0.208"))
        net = gross - lst - sv_an
        PAYROLL.append(dict(company=co, month=f"{y}-{m:02d}", headcount=hc, gross=gross, employee_tax=lst, employee_social=sv_an,
                            employer_social=sv_ag, employer_pension=Z, net_paid=net, pay_date=pd_))
        sv_day = bdays(y, m, "DE")[-3]

        def _geh(co=co):
            b = BOOKS[co]
            b.post(pd_, "payroll", f"Gehaltsabrechnung {m:02d}/{y}", [(b.A("salaries"), gross), (b.A("tax_liab"), -lst),
                                                                      (b.A("social_liab"), -sv_an), (b.A("bank"), -net)], src="PAYROLL")
            b.post(pd_, "payroll", f"Arbeitgeberanteil Sozialversicherung {m:02d}/{y}", [(b.A("social"), sv_ag), (b.A("social_liab"), -sv_ag)], src="PAYROLL")
        ev(co, pd_, 4, _geh)

        def _sv(co=co):
            b = BOOKS[co]
            b.post(sv_day, "bank", f"Beitragsnachweis Krankenkassen {m:02d}/{y}", [(b.A("social_liab"), sv_an + sv_ag), (b.A("bank"), -(sv_an + sv_ag))], src="TAXPAY")
        ev(co, sv_day, 5, _sv)
        lday = next_bd(D(ny, nm, 10), "DE")

        def _lst(co=co):
            b = BOOKS[co]
            b.post(lday, "bank", f"Finanzamt Hamburg-Mitte Lohnsteuer {m:02d}/{y}", [(b.A("tax_liab"), lst), (b.A("bank"), -lst)], src="TAXPAY")
        ev(co, lday, 4, _lst)
    elif co == "ES":
        irpf, ss_t, ss_e = q(gross * Decimal("0.14")), q(gross * Decimal("0.0648")), q(gross * Decimal("0.31") * (Decimal("0.5") if m == 6 else 1))
        net = gross - irpf - ss_t
        PAYROLL.append(dict(company=co, month=f"{y}-{m:02d}", headcount=hc, gross=gross, employee_tax=irpf, employee_social=ss_t,
                            employer_social=ss_e, employer_pension=Z, net_paid=net, pay_date=pd_))

        def _nom(co=co):
            b = BOOKS[co]
            b.post(pd_, "payroll", f"Nóminas {MESES_ES[m]} {y}" + (" (incl. paga extra de verano)" if m == 6 else ""),
                   [(b.A("salaries"), gross), (b.A("tax_liab"), -irpf), (b.A("social_liab"), -ss_t), (b.A("net_wage_liab"), -net)], src="PAYROLL")
            b.post(pd_, "payroll", f"Seguridad Social a cargo de la empresa {MESES_ES[m]} {y}", [(b.A("social"), ss_e), (b.A("social_liab"), -ss_e)], src="PAYROLL")
            b.post(pd_, "bank", f"Pago nóminas {MESES_ES[m]} {y}", [(b.A("net_wage_liab"), net), (b.A("bank2"), -net)], src="PAYROLL_PAY")
        ev(co, pd_, 4, _nom)
        d111 = next_bd(D(ny, nm, 20), "ES")

        def _m111(co=co):
            b = BOOKS[co]
            b.post(d111, "bank", f"Modelo 111 {MESES_ES[m]} {y}", [(b.A("tax_liab"), irpf), (b.A("bank"), -irpf)], src="TAXPAY")
        ev(co, d111, 4, _m111)
        dss = last_bd(ny, nm, "ES")

        def _ss(co=co):
            b = BOOKS[co]
            b.post(dss, "bank", f"TGSS cotizaciones {MESES_ES[m]} {y}", [(b.A("social_liab"), ss_t + ss_e), (b.A("bank2"), -(ss_t + ss_e))], src="TAXPAY")
        ev(co, dss, 4, _ss)
    else:
        paye, ee_ni, er_ni = q(gross * Decimal("0.186")), q(gross * Decimal("0.072")), q(gross * Decimal("0.118"))
        ee_pen, er_pen = q(gross * Decimal("0.05")), q(gross * Decimal("0.03"))
        net = gross - paye - ee_ni - ee_pen
        PAYROLL.append(dict(company=co, month=f"{y}-{m:02d}", headcount=hc, gross=gross, employee_tax=paye, employee_social=ee_ni + ee_pen,
                            employer_social=er_ni, employer_pension=er_pen, net_paid=net, pay_date=pd_))

        def _wages(co=co):
            b = BOOKS[co]
            b.post(pd_, "payroll", f"Payroll {MESES_EN[m]} {y}", [(b.A("salaries"), gross), (b.A("social"), er_ni), (b.A("pension"), er_pen),
                                                                  (b.A("tax_liab"), -paye), (b.A("social_liab"), -(ee_ni + er_ni)),
                                                                  (b.A("pension_liab"), -(ee_pen + er_pen)), (b.A("net_wage_liab"), -net)], src="PAYROLL")
            b.post(pd_, "bank", f"Net wages {MESES_EN[m]} {y}", [(b.A("net_wage_liab"), net), (b.A("bank"), -net)], src="PAYROLL_PAY")
        ev(co, pd_, 4, _wages)
        dh = next_bd(D(ny, nm, 22), "UK")

        def _hmrc(co=co):
            b = BOOKS[co]
            b.post(dh, "bank", f"HMRC PAYE/NI month {MESES_EN[m]} {y}", [(b.A("tax_liab"), paye), (b.A("social_liab"), ee_ni + er_ni),
                                                                         (b.A("bank"), -(paye + ee_ni + er_ni))], src="TAXPAY")
        ev(co, dh, 4, _hmrc)
        dp = next_bd(D(ny, nm, 19), "UK")

        def _pen(co=co):
            b = BOOKS[co]
            b.post(dp, "bank", f"Pension contributions {MESES_EN[m]} {y}", [(b.A("pension_liab"), ee_pen + er_pen), (b.A("bank"), -(ee_pen + er_pen))], src="PENSION")
        ev(co, dp, 4, _pen)


MESES_ES = ["", "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
MESES_EN = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
MAN_SV = ["", "januari", "februari", "mars", "april", "maj", "juni", "juli", "augusti", "september", "oktober", "november", "december"]
MONATE = ["", "Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
VAT_ACCTS = {"NG": ["vat_out", "vat_out_rc", "vat_in", "vat_in_rc"], "SE": ["vat_out", "vat_out_rc", "vat_in", "vat_in_rc"],
             "DE": ["vat_out", "vat_out_rc", "vat_in", "vat_in_rc"], "ES": ["vat_out", "vat_in"], "UK": ["vat_out", "vat_in"]}
VAT_DUE = {}
VAT_RETURNS = []   # one row per return: company, period, output, input, payable, due, paid


def _month_events(co, y, m, ev):
    me = month_end(y, m)
    cal = CAL[co]

    # bank fees
    def _fees(co=co):
        b = BOOKS[co]
        b.post(last_bd(y, m, cal), "bank", {"NG": "Bankavgifter", "SE": "Bankavgifter", "DE": "Kontoführung und Entgelte",
                                            "ES": "Comisiones bancarias", "UK": "Bank charges"}[co] + f" {m:02d}/{y}",
               [(b.A("bank_fees"), BANK_FEES[co]), (b.A("bank"), -BANK_FEES[co])], src="BANKFEE")
    ev(co, last_bd(y, m, cal), 6, _fees)
    # tax prepayments
    for when, amt in TAX_PREPAY.get(co, []):
        d = next_bd(D(y, m, when), cal) if isinstance(when, int) else (when if (when.year, when.month) == (y, m) else None)
        if not d:
            continue

        def _tp(co=co, d=d, amt=amt):
            b = BOOKS[co]
            b.post(d, "bank", {"SE": "Debiterad preliminärskatt (F-skatt)", "DE": "Vorauszahlung KSt/SolZ/GewSt",
                               "ES": "Modelo 202 pago fraccionado IS"}[co], [(b.A("prepaid_tax"), amt), (b.A("bank"), -amt)], src="TAXPREPAY")
        ev(co, d, 4, _tp)
    # the parent's bank loan: interest and amortisation every quarter of the fiscal year
    if co == "NG" and m in (5, 8, 11):
        d = last_bd(y, m, "SE")

        def _loan(d=d):
            b = BOOKS["NG"]
            outst = -sum(l["amount"] for v in VOUCHERS if v["company"] == "NG" for l in v["lines"] if l["account"] == b.A("bank_loan"))
            start = D(*add_months(y, m, -3), 1) - TD(days=1)
            interest = q(outst * BANK_LOAN_RATE * (d - start).days / 360)
            b.post(d, "bank", f"Kattegatt Bank: ränta och amortering lån 4471-20 ({start + TD(days=1)} - {d})",
                   [(b.A("int_ext"), interest), (b.A("bank_loan"), Decimal("2500000")), (b.A("bank"), -(interest + Decimal("2500000")))], src="LOAN")
        ev(co, d, 4, _loan)
    # the parent accrues interest on the UK and Spanish loans every month; the UK accrues its side too
    if co == "NG":
        days = (me - D(y, m, 1)).days + 1

        lbd = last_bd(y, m, "SE")

        def _accr(me=lbd, days=days):
            b = BOOKS["NG"]
            uk = q(Decimal("1500000") * Decimal("0.0585") * days / 365)
            es = Decimal("4500.00")
            l1 = b.open(f"ACCR-UK-{y}{m:02d}", b.A("int_accr_a"), "GBP", uk, me, partner="UK", fin=True)
            l2 = b.open(f"ACCR-ES-{y}{m:02d}", b.A("int_accr_a"), "EUR", es, me, partner="ES", fin=True)
            b.post(lbd, "manual", f"Periodisering ränteintäkter koncernlån {MAN_SV[m]} {y} (UK, ES)",
                   [(b.A("int_accr_a"), l1, dict(partner="UK", ccy="GBP", fc=uk, item=f"ACCR-UK-{y}{m:02d}")),
                    (b.A("int_accr_a"), l2, dict(partner="ES", ccy="EUR", fc=es, item=f"ACCR-ES-{y}{m:02d}")),
                    (b.A("int_ic_rev"), -l1, dict(partner="UK")), (b.A("int_ic_rev"), -l2, dict(partner="ES"))], src="ACCRUAL")
        ev(co, lbd, 0, _accr)
    if co == "UK":
        days = (me - D(y, m, 1)).days + 1

        lbd_uk = last_bd(y, m, "UK")

        def _accr_uk(me=me, days=days):
            b = BOOKS["UK"]
            uk = q(Decimal("1500000") * Decimal("0.0585") * days / 365)
            b.post(lbd_uk, "manual", f"Accrue intercompany loan interest {MESES_EN[m]} {y}", [(b.A("int_ic_cost"), uk, dict(partner="NG")),
                                                                                     (b.A("int_accr_l"), -uk, dict(partner="NG"))], src="ACCRUAL")
        ev(co, lbd_uk, 0, _accr_uk)
        if m in (6, 7, 8, 9, 10, 11, 3, 4, 5):
            def _prep(me=me):
                b = BOOKS["UK"]
                rent = sum((p["net"] for p in PURCH if p["company"] == "UK" and p["kind"] == "rent" and
                            add_months(p["date"].year, p["date"].month, 0) <= (y, m) < add_months(p["date"].year, p["date"].month, 3)), Z)
                if rent:
                    b.post(me, "manual", f"Release prepaid rent {MESES_EN[m]} {y}", [(b.A("rent"), q(rent / 3)), (b.A("prepaid"), -q(rent / 3))], src="PREPAY")
            ev(co, me, 7, _prep)

    # month end: FX revaluation (Sweden), depreciation, stock movement, VAT
    def _close(co=co, me=me):
        b = BOOKS[co]
        if co in ("NG", "SE"):
            lines = b.revalue(me)
            if lines:
                b.post(me, "fx", f"Omvärdering valutaposter {me.isoformat()} (kurs {rate(me, 'EUR')} EUR, {rate(me, 'GBP')} GBP)", lines, src="REVAL")
        dep = DEPR[co]
        b.post(me, "manual", {"NG": "Avskrivningar inventarier", "SE": "Avskrivningar inventarier", "DE": "AfA Sachanlagen",
                              "ES": "Amortización inmovilizado material", "UK": "Depreciation"}[co] + f" {m:02d}/{y}",
               [(b.A("depr"), dep), (b.A("fa_dep"), -dep)], src="DEPR")
        if co != "NG":
            dinv = stock_movement(co, y, m)
            b.post(me, "manual", {"SE": "Lagerförändring enligt inventering", "DE": "Bestandsveränderung lt. Inventur",
                                  "ES": "Variación de existencias", "UK": "Closing stock adjustment"}[co] + f" {m:02d}/{y}",
                   [(b.A("inv"), dinv), (b.A("inv_change"), -dinv)], src="STOCK")
        # VAT: monthly (SE, NG, DE, ES); quarterly in the UK (stagger 2: May-Jul, Aug-Oct, Nov-Jan, Feb-Apr)
        if co == "UK" and m not in (1, 4, 7, 10):
            return
        months_in = [(y, m)] if co != "UK" else [add_months(y, m, -2), add_months(y, m, -1), (y, m)]
        accts = [b.A(r_) for r_ in VAT_ACCTS[co]]
        bal = defaultdict(lambda: Z)
        for v in VOUCHERS:
            if v["company"] == co and (v["date"].year, v["date"].month) in months_in and v["src"] != "VAT":
                for l in v["lines"]:
                    if l["account"] in accts:
                        bal[l["account"]] += l["amount"]
        lines = [(a, -bal[a]) for a in accts if bal[a]]
        payable = sum(bal.values())
        lines.append((b.A("vat_settle"), payable))
        b.post(me, "manual", {"NG": "Momsredovisning", "SE": "Momsredovisning", "DE": "Umbuchung USt-Zahllast",
                              "ES": "Liquidación IVA (modelo 303)", "UK": "VAT return"}[co] + f" {m:02d}/{y}", lines, src="VAT")
        out = -sum(bal[a] for a in accts if bal[a] < 0)
        inp = sum(bal[a] for a in accts if bal[a] > 0)
        due = {"NG": next_bd(D(*add_months(y, m, 1), 26), "SE"), "SE": next_bd(D(*add_months(y, m, 1), 26), "SE"),
               "DE": next_bd(D(*add_months(y, m, 2), 10), "DE"), "ES": next_bd(D(*add_months(y, m, 1), 30) if add_months(y, m, 1)[1] != 2 else D(*add_months(y, m, 1), 28), "ES"),
               "UK": next_bd(D(*add_months(y, m, 2), 7), "UK")}[co]
        VAT_RETURNS.append(dict(company=co, period=f"{months_in[0][0]}-{months_in[0][1]:02d}" + (f"..{y}-{m:02d}" if co == "UK" else ""),
                                output_vat=out, input_vat=inp, payable=-payable, due=due, paid=due if due <= END else None))

        VAT_DUE[(co, y, m)] = (-payable, due)
    ev(co, me, 9, _close)
    # VAT payment (the amount is known once the month is closed)
    if co != "UK" or m in (1, 4, 7, 10):
        due = {"NG": next_bd(D(*add_months(y, m, 1), 26), "SE"), "SE": next_bd(D(*add_months(y, m, 1), 26), "SE"),
               "DE": next_bd(D(*add_months(y, m, 2), 10), "DE"), "ES": next_bd(D(*add_months(y, m, 1), 30), "ES"),
               "UK": next_bd(D(*add_months(y, m, 2), 7), "UK")}[co]

        def _vatpay(co=co, due=due):
            if (co, y, m) not in VAT_DUE:
                return
            amt = VAT_DUE[(co, y, m)][0]
            bb = BOOKS[co]
            bb.post(due, "bank", {"NG": "Skatteverket moms", "SE": "Skatteverket moms", "DE": "Finanzamt USt-Vorauszahlung",
                                  "ES": "AEAT modelo 303", "UK": "HMRC VAT"}[co] + f" {m:02d}/{y}" + (" (kvartal)" if False else ""),
                    [(bb.A("vat_settle"), amt), (bb.A("bank"), -amt)], src="VATPAY")
        ev(co, due, 4, _vatpay)
    # Spain: monthly transfer from Banco de Levante to Caixa Turia to fund payroll and social security
    if co == "ES":
        dtr = next_bd(D(y, m, 22), "ES")
        amt = Decimal("330000") if m in (6, 12) else Decimal("185000")

        def _trasp(dtr=dtr, amt=amt):
            b = BOOKS["ES"]
            b.post(dtr, "bank", "Traspaso Banco de Levante a Caixa Turia (nóminas y seguros sociales)",
                   [(b.A("bank2"), amt), (b.A("bank"), -amt)], src="TRANSFER")
        ev(co, dtr, 4, _trasp)
    # Spain: rent withholdings (modelo 115) quarterly
    if co == "ES" and m in (3, 6, 9):
        d115 = next_bd(D(*add_months(y, m, 1), 20), "ES")

        def _m115(d115=d115):
            b = BOOKS["ES"]
            amt = sum((p["wht"] for p in PURCH if p["company"] == "ES" and p["wht"] and (p["date"].year, p["date"].month) in
                       [add_months(y, m, -2), add_months(y, m, -1), (y, m)]), Z)
            b.post(d115, "bank", f"Modelo 115 {['', '1T', '', '', '', '', '2T', '', '', '3T'][m]} {y} retenciones alquiler",
                   [(b.A("rent_wht"), amt), (b.A("bank"), -amt)], src="TAXPAY")
        ev(co, d115, 4, _m115)
    # year end 31 May: the result goes to retained earnings (fiscal year 2025/26 closes)
    if (y, m) == (2026, 5):
        def _ye(co=co):
            b = BOOKS[co]
            pl = defaultdict(lambda: Z)
            for v in VOUCHERS:
                if v["company"] == co:
                    for l in v["lines"]:
                        if GROUP_NAME[ACCOUNT[co][l["account"]][1]][3] == "RR":
                            pl[l["account"]] += l["amount"]
            lines = [(a, -v_) for a, v_ in sorted(pl.items()) if v_]
            lines.append((b.A("equity_re"), -sum(l[1] for l in lines)))
            b.post(D(2026, 5, 31), "manual", "Bokslut 2025/26: årets resultat" if co in ("NG", "SE") else "Year-end closing FY 2025/26", lines, src="YE")
        ev(co, D(2026, 5, 31), 10, _ye)


def stock_movement(co, y, m):
    """Physical stock change of the month: goods received (at their true value) minus cost of sales."""
    rec = Z
    if co == "SE":
        for p in PURCH:
            if p["company"] == "SE" and p["kind"] == "goods" and (p["date"].year, p["date"].month) == (y, m):
                rec += p["net"] if p["ccy"] == "SEK" else q(p["net"] * rate(p["date"], p["ccy"]))
    else:
        for x in IC:
            if x["buyer"] == co and x["kind"] in ("goods", "credit") and (x["date"].year, x["date"].month) == (y, m):
                if x["trap"] == "T16" and ((x["vat"] == 0 and x["kind"] == "goods") or x["kind"] == "credit"):
                    continue   # the credit note and the reissued invoice: the goods arrived in August
                rec += x["buyer_books"][0][1] if x["trap"] == "T06" else x["net"]
        for p in PURCH:
            if p["company"] == co and p["kind"] == "goods" and (p["date"].year, p["date"].month) == (y, m):
                rec += p["net"]
    return rec - PLAN[(co, y, m)]["cogs"]


build_books()


# ---------------------------------------------------------------- numbering of vouchers (per company and series)
def number_vouchers():
    start = {"Fortnox": {"A": 1, "B": 1, "C": 1, "D": 1, "E": 1, "L": 1},
             "SAP": {"DR": 1800000001, "DG": 1700000001, "DZ": 1400000001, "KR": 5100000001, "KG": 5200000001,
                     "KZ": 1500000001, "SA": 100000001, "PR": 4900000001, "ZP": 1600000001},
             "PDF": {"AS": 1}, "Sage": {}}
    by = defaultdict(list)
    for i, vo in enumerate(VOUCHERS):
        vo["seq"] = i
        if vo["pre"] or vo["src"] in ("IB", "YE"):
            vo["number"] = ""
            continue
        sysn = CO[vo["company"]]["system"]
        key = (vo["company"], vo["series"] if sysn != "Sage" else "ALL")
        by[key].append(vo)
    for (co, ser), vs in by.items():
        vs.sort(key=lambda x: (x["date"], x["order"], x["seq"]))
        sysn = CO[co]["system"]
        n0 = start[sysn].get(ser, 1) if sysn != "Sage" else 18452
        if sysn == "PDF":
            n0 = 1
        for k, vo in enumerate(vs):
            vo["number"] = str(n0 + k)


# ---------------------------------------------------------------- balances and consolidation
def tb(co, d, since=None):
    """Balance per local account at date d (P&L accounts from the start of the fiscal year)."""
    out = defaultdict(lambda: Z)
    for vo in VOUCHERS:
        if vo["company"] != co or vo["date"] > d or (since and vo["date"] < since):
            continue
        for l in vo["lines"]:
            out[(l["account"], l["partner"] if group_of(co, l["account"], l["partner"]) in IC_GROUP else "")] += l["amount"]
    return out


IC_GROUP = {"1310", "1320", "1560", "1680", "2360", "2460", "2860", "3020", "3030", "4020", "5040", "8010", "8310", "8410"}
HIST = {"SE": dict(rate=Decimal("1"), preacq=Decimal("55000000")),
        "DE": dict(rate=Decimal("9.10"), re_rate=Decimal("10.20"), preacq=Decimal("9000000")),
        "UK": dict(rate=Decimal("11.95"), re_rate=Decimal("11.90"), preacq=Decimal("6500000")),
        "ES": dict(rate=Decimal("10.55"), re_rate=Decimal("10.80"), preacq=Decimal("4200000"))}
MARGIN_IN_STOCK = {"DE": Decimal("0.40") * Decimal("0.06") / Decimal("1.06"), "ES": Decimal("0.78") * Decimal("0.06") / Decimal("1.06"),
                   "UK": Decimal("0.55") * Decimal("0.06") / Decimal("1.06")}


def group_lines(co, y, m):
    """Group-account amounts for one company at month end: BS in local and SEK (closing), P&L YTD in local and SEK
    (each month at its average rate). Positive = debit."""
    me = month_end(y, m)
    loc = defaultdict(lambda: Z)
    sek = defaultdict(lambda: Z)
    close = m_close(y, m, CCY[co])
    for vo in VOUCHERS:
        if vo["company"] != co or vo["date"] > me:
            continue
        for l in vo["lines"]:
            g = group_of(co, l["account"], l["partner"])
            key = (g, l["partner"] if g in IC_GROUP else "")
            if GROUP_NAME[g][3] == "RR":
                if vo["date"] < START:
                    continue
                loc[key] += l["amount"]
                sek[key] += l["amount"] * m_avg(vo["date"].year, vo["date"].month, CCY[co])
            else:
                loc[key] += l["amount"]
    for k in list(loc):
        if GROUP_NAME[k[0]][3] == "BR":
            sek[k] = q(loc[k] * close)
        else:
            sek[k] = q(sek[k])
    return loc, sek


def consolidate(y, m, gbp_close_override=None, stale_de_ic=None):
    """Consolidated statements in SEK at a month end. The two overrides reproduce the errors of the October and
    November workbooks (traps T11 and T12)."""
    me = month_end(y, m)
    ent = {}
    for co in CO:
        loc, sek = group_lines(co, y, m)
        if co == "UK" and gbp_close_override:
            for k in loc:
                if GROUP_NAME[k[0]][3] == "BR":
                    sek[k] = q(loc[k] * gbp_close_override)
        # subsidiaries' equity at historical rates; the translation reserve is what is left
        if co in HIST and co != "SE":
            h = HIST[co]
            sc = -loc[("2081", "")]
            re_open = -sum(l["amount"] for vo in VOUCHERS if vo["company"] == co and vo["date"] <= OPEN_DATE
                           for l in vo["lines"] if l["account"] == acct(co, "equity_re"))
            div = -sum(l["amount"] for vo in VOUCHERS if vo["company"] == co and START <= vo["date"] <= me and vo["src"] == "DIVIDEND"
                       for l in vo["lines"] if l["account"] == acct(co, "equity_re"))
            pre_loc = h["preacq"] / h["rate"]
            sek[("2081", "")] = -q(sc * h["rate"])
            sek[("2090", "pre")] = -h["preacq"]
            sek[("2090", "")] = -q((re_open - pre_loc) * h["re_rate"]) - q(div * rate(D(2026, 10, 15), CCY[co]))
            res_sek = -sum(v_ for k, v_ in sek.items() if GROUP_NAME[k[0]][3] == "RR")
            bs = sum(v_ for k, v_ in sek.items() if GROUP_NAME[k[0]][3] == "BR" and k[0] not in ("2081", "2090"))
            sek[("2095", "")] = -(bs + sek[("2081", "")] + sek[("2090", "pre")] + sek[("2090", "")] - res_sek)
        elif co == "SE":
            re_total = sek[("2090", "")]
            sek[("2090", "pre")] = -HIST["SE"]["preacq"]
            sek[("2090", "")] = re_total + HIST["SE"]["preacq"]
        ent[co] = (loc, sek)
    # eliminations (SEK)
    E = defaultdict(lambda: Z)
    notes = []

    def el(g, amt, label):
        E[(g, label)] += amt

    for co in CO:
        sek = ent[co][1]
        for (g, p), v_ in sek.items():
            if g in ("3020", "4020", "3030", "5040", "8310", "8410", "1560", "1680", "2460", "2860", "1320", "2360"):
                el(g, -v_, "E-IC")
            if g == "8010":   # dividend from a subsidiary: against the retained earnings it came out of
                el("8010", -v_, "E-DIV")
                el("2090", v_, "E-DIV")
    if stale_de_ic is not None:
        # the November workbook took Germany's IC payable to Sweden from October
        real = ent["DE"][1].get(("2460", "SE"), Z)
        el("2460", real - stale_de_ic, "E-IC")   # undo the real elimination, eliminate the stale figure instead
        notes.append(("2460", real - stale_de_ic))
    # what does not net to zero is the unreconciled IC difference
    rr = sum(v_ for (g, lab), v_ in E.items() if GROUP_NAME[g][3] == "RR" and lab == "E-IC")
    br = sum(v_ for (g, lab), v_ in E.items() if GROUP_NAME[g][3] == "BR" and lab == "E-IC")
    el("7960", -rr, "E-IC-diff")
    el("2990", -br, "E-IC-diff")
    # dividend received by the parent is eliminated against the subsidiary's retained earnings (already reduced)
    # shares in subsidiaries against equity at acquisition; the rest is goodwill
    for sub in ("SE", "DE", "UK", "ES"):
        sek = ent[sub][1]
        inv = INVEST[sub]
        eq = -(sek[("2081", "")] + sek[("2090", "pre")])
        el("1310", -inv, "E-SHARES")
        el("2081", -sek[("2081", "")], "E-SHARES")
        el("2090", -sek[("2090", "pre")], "E-SHARES")
        el("1070", inv - eq, "E-SHARES")
    # internal profit in the subsidiaries' stock (opening against retained earnings, change in the period in goods)
    for sub, f in MARGIN_IN_STOCK.items():
        inv_now = ent[sub][1].get(("1410", ""), Z)
        loc_open = sum(l["amount"] for vo in VOUCHERS if vo["company"] == sub and vo["date"] <= OPEN_DATE
                       for l in vo["lines"] if l["account"] == acct(sub, "inv"))
        inv_open = q(loc_open * m_close(2026, 5, CCY[sub]))
        now, op = q(inv_now * f), q(inv_open * f)
        el("1410", -now, "E-STOCK")
        el("2090", op, "E-STOCK")
        el("4010", now - op, "E-STOCK")
    # consolidated
    cons = defaultdict(lambda: Z)
    for co in CO:
        for (g, p), v_ in ent[co][1].items():
            cons[g] += v_
    for (g, lab), v_ in E.items():
        cons[g] += v_
    res = -sum(v_ for g, v_ in cons.items() if GROUP_NAME[g][3] == "RR")
    cons["2099"] = -res
    check = sum(v_ for g, v_ in cons.items() if GROUP_NAME[g][3] == "BR")
    return dict(ent=ent, elim=E, cons=cons, result=res, check=check)


# ---------------------------------------------------------------- intercompany reconciliation (the truth)
PAIRS = [("SE", "DE"), ("SE", "ES"), ("SE", "UK"), ("DE", "ES"), ("NG", "SE"), ("NG", "DE"), ("NG", "ES"), ("NG", "UK")]


def ic_balances(d):
    """Receivable of each company from each partner and payable to it, in local currency, at date d."""
    bal = defaultdict(lambda: Z)
    for vo in VOUCHERS:
        if vo["date"] > d:
            continue
        for l in vo["lines"]:
            if l["partner"]:
                g = group_of(vo["company"], l["account"], l["partner"])
                if g in ("1560", "1680", "1320", "2460", "2860", "2360"):
                    bal[(vo["company"], l["partner"], g)] += l["amount"]
    return bal


def ic_doc_gaps(d):
    """Per document: open in the seller's books vs open in the buyer's books (document currency) at date d."""
    out = []
    for x in IC:
        if x["date"] > d and x["seller_book"] > d:
            continue
        s_open = Z
        if x["seller_book"] <= d:
            s_open = x["total"] if x["kind"] != "dividend" else x["net"]
            for p in x["payments"]:
                if p["date"] <= d:
                    s_open -= p["amount"] if not p.get("offset") else p["amount"]
        b_open = Z
        for (bd, amt) in x["buyer_books"]:
            if bd <= d:
                b_open += amt
        for i, p in enumerate(x["payments"]):
            if p["date"] <= d and not p.get("offset"):
                b_open -= p["paid_amount"] + (p.get("short") or Z)
        if x["trap"] == "T06":
            b_open_sek = q(b_open * m_close(d.year, d.month, "EUR"))
            gap = s_open - b_open_sek
            out.append(dict(doc=x, seller_open=s_open, buyer_open=b_open, gap_ccy="SEK", gap=gap)) if gap else None
            continue
        if x["kind"] == "dividend" and x["seller_book"] > d:
            s_open = Z
        gap = s_open - b_open
        if gap:
            out.append(dict(doc=x, seller_open=s_open, buyer_open=b_open, gap_ccy=x["ccy"], gap=gap))
    return out


def ic_recon(y, m):
    me = month_end(y, m)
    bal = ic_balances(me)
    gaps = ic_doc_gaps(me)
    rows = []
    for a, b in PAIRS:
        ra = sum(v_ for (c, p, g), v_ in bal.items() if c == a and p == b and g in ("1560", "1680", "1320"))
        pb = -sum(v_ for (c, p, g), v_ in bal.items() if c == b and p == a and g in ("2460", "2860", "2360"))
        ra_sek, pb_sek = q(ra * m_close(y, m, CCY[a])), q(pb * m_close(y, m, CCY[b]))
        expl = []
        for g_ in gaps:
            x = g_["doc"]
            if (x["seller"], x["buyer"]) == (a, b):
                expl.append(f"{x['trap'] or 'timing'} {x['number']} ({x['kind']}): {g_['gap_ccy']} {g_['gap']}")
        if (a, b) == ("NG", "ES"):
            acc = sum((v_ for (c, p, g), v_ in bal.items() if c == "NG" and p == "ES" and g == "1680"), Z)
            fc = sum(Decimal("4500") for (yy, mm) in PERIOD if (yy, mm) <= (y, m))
            expl.append(f"T09 interest accrued by NG, not by ES: EUR {fc}")
        rows.append(dict(month=f"{y}-{m:02d}", seller=a, buyer=b, seller_receivable_local=ra, seller_ccy=CCY[a],
                         buyer_payable_local=pb, buyer_ccy=CCY[b], seller_receivable_sek=ra_sek, buyer_payable_sek=pb_sek,
                         difference_sek=ra_sek - pb_sek, explanation=" | ".join(expl)))
    return rows


# ---------------------------------------------------------------- margins per quarter (the CEO's question)
def margins():
    out = []
    for co in ("SE", "DE", "ES", "UK"):
        for qname, ms in (("Q1 FY26/27 (Jun-Aug 2026)", PERIOD[:3]), ("Q2 FY26/27 (Sep-Nov 2026)", PERIOD[3:6])):
            rev = goods = Z
            for vo in VOUCHERS:
                if vo["company"] == co and (vo["date"].year, vo["date"].month) in ms and not vo["pre"]:
                    for l in vo["lines"]:
                        g = group_of(co, l["account"], l["partner"])
                        if g in ("3010", "3020"):
                            rev -= l["amount"]
                        elif g in ("4010", "4020"):
                            goods += l["amount"]
            out.append(dict(company=co, quarter=qname, currency=CCY[co], net_revenue=rev, goods=goods,
                            gross_profit=rev - goods, gross_margin_pct=q((rev - goods) / rev * 100, 2)))
    return out


# ---------------------------------------------------------------- events (story and traps)
EVENTS = [
    ("2026-05-31", "", "Fiscal year 2025/26 closes; opening balances of FY 2026/27", ""),
    ("2026-06-01", "NG", "New management-fee annex (allocation key SE 48% / DE 28% / ES 11% / UK 13%) in force", ""),
    ("2026-06-30", "NG", "Management fee to Spain for June still invoiced at the old amount EUR 35,190 (annex: EUR 32,260); also July and August", "T19"),
    ("2026-07-14", "SE", "Invoice to Spain issued in SEK instead of EUR; Spain books it at its bank's rate 11.2350", "T06"),
    ("2026-07-16", "SE", "Credit note to Germany for returned bearings (booked correctly by both)", ""),
    ("2026-08-11", "SE", "Invoice to Spain issued with 25% Swedish VAT; Spain sends it back", "T16"),
    ("2026-08-20", "SE", "Credit note to the UK for returned goods; the UK posts it in Sage as a purchase invoice", "T04"),
    ("2026-09-01", "", "Manufacturers raise prices ~4%; Sweden's transfer prices follow. Hollins Packaging (UK) moves to a competitor", ""),
    ("2026-09-01", "SE", "The GBP transfer price list is built with a 8% mark-up instead of 6% (TP agreement)", "T10"),
    ("2026-09-03", "SE", "Credit note and reissued invoice to Spain without VAT", "T16"),
    ("2026-09-03", "SE", "Invoice to Germany later paid EUR 3,250.00 short (damaged pallet agreed by e-mail, no credit note)", "T15"),
    ("2026-09-15", "SE", "Invoice to Spain: Spain types the amount with two digits swapped", "T05"),
    ("2026-09-30", "NG", "September management fee invoiced twice to the UK", "T07"),
    ("2026-09-30", "NG", "Q3 interest note to Germany calculated at 4.60% instead of 4.10%", "T08"),
    ("2026-09-30", "SE", "Invoice to the UK dated 30 Sep; the UK books it on 2 Oct", "T01"),
    ("2026-10-08", "SE", "Invoice to Germany booked twice in SAP (12 and 19 Oct)", "T03"),
    ("2026-10-15", "DE", "Shareholders' resolution: EUR 1.5 M dividend to the parent; the parent books it only on receipt (5 Nov)", "T18"),
    ("2026-10-31", "NG", "October consolidation workbook uses September's GBP closing rate", "T11"),
    ("2026-11-05", "NG", "Dividend from Germany received", "T18"),
    ("2026-11-24", "SE", "Invoice to Spain in transit at month end; Spain books it on 2 Dec", "T21"),
    ("2026-11-26", "SE", "Invoice to Germany sent to an old address; not in SAP", "T02"),
    ("2026-11-30", "NG", "November consolidation workbook eliminates Germany's IC payable with October's figure", "T12"),
    ("2026-11-30", "NG", "Interest on the Spanish loan accrued monthly by the parent and not by Spain (EUR 27,000 at 30 Nov)", "T09"),
]


# ---------------------------------------------------------------- output
def s2(x):
    if isinstance(x, Decimal):
        return str(x) if x.as_tuple().exponent < -2 else f"{x:.2f}"
    return x


def main():
    number_vouchers()
    os.makedirs(OUT, exist_ok=True)
    w = lambda name, rows, fields=None: write_csv(OUT, name, [{k: s2(v_) for k, v_ in r.items()} for r in rows], fields)
    emp = {"group": "Lindqvist Nordic Group", "reporting_currency": "SEK", "fiscal_year": list(FY),
           "data_period": [START.isoformat(), END.isoformat()], "export_date": TODAY.isoformat(),
           "fx_source": "Kattegatt Bank AB daily mid fixing 16:00 CET (fictional); P&L at the monthly average, balance sheet at the last fixing of the month",
           "budget_rates_fy2026_27": {"EUR": "11.10", "GBP": "12.80"},
           "companies": {k: {kk: (str(vv) if isinstance(vv, Decimal) else vv) for kk, vv in c.items() if kk != "bban"} for k, c in CO.items()},
           "headcount": HEADCOUNT}
    write_json(OUT, "empresa.json", emp)
    w("sociedades.csv", [dict(code=k, name=c["name"], country=c["country"], currency=c["ccy"], system=c["system"],
                              vat=c["vat"], org_or_register=c.get("orgnr") or c.get("hrb") or c.get("nif") or c.get("crn"),
                              bank=c["bank"], iban=c["iban"], headcount=HEADCOUNT[k], city=c["city"]) for k, c in CO.items()])
    w("tipos_cambio_diarios.csv", [dict(date=d.isoformat(), eur_sek=e, gbp_sek=g, eur_gbp=q(e / g, 4)) for d, (e, g) in sorted(FX.items())])
    w("tipos_cambio_mensuales.csv", [dict(month=f"{y}-{m:02d}", eur_sek_avg=m_avg(y, m, "EUR"), eur_sek_close=m_close(y, m, "EUR"),
                                          gbp_sek_avg=m_avg(y, m, "GBP"), gbp_sek_close=m_close(y, m, "GBP"),
                                          close_date=prev_bd(month_end(y, m), "SE").isoformat())
                                     for (y, m) in [(2026, 5)] + PERIOD])
    w("clientes.csv", [{k: v_ for k, v_ in c.items() if k not in ("street",)} | {"address": c["street"]} for c in CUSTOMERS])
    w("proveedores.csv", SUPPLIERS)
    w("productos.csv", PRODUCTS)
    w("facturas_venta.csv", [dict(company=s["company"], number=s["number"], kind=s["kind"], customer=s["customer"],
                                  customer_name=CUST[(s["company"], s["customer"])]["name"], date=s["date"].isoformat(),
                                  due=s["due"].isoformat(), currency=s["ccy"], net=s["net"], vat=s["vat"], total=s["total"],
                                  vat_code=s["vat_code"], vat_rate=s["vat_rate"], channel=s["channel"], returned_direct_debit=s["returned"],
                                  paid_date=s["payments"][0][0].isoformat() if s["payments"] else "", open_at_30_nov=s["open_at_end"],
                                  in_period=s["date"] >= START or s["open_at_end"] != 0 or any(p[0] >= START for p in s["payments"]))
                             for s in SALES if s["date"] >= START or any(p[0] >= START for p in s["payments"]) or s["open_at_end"]])
    w("facturas_compra.csv", [dict(company=p["company"], supplier=p["supplier"], supplier_name=SUPP[(p["company"], p["supplier"])]["name"],
                                   number=p["number"], kind=p["kind"], date=p["date"].isoformat(), due=p["due"].isoformat(),
                                   currency=p["ccy"], net=p["net"], vat=p["vat"], vat_mode=p["vat_mode"], withholding=p["wht"],
                                   total=p["total"], paid_date=p["payments"][0][0].isoformat() if p["payments"] else "")
                              for p in PURCH if p["date"] >= START or any(x[0] >= START for x in p["payments"]) or not p["payments"]])
    w("intercompany.csv", [dict(id=x["id"], seller=x["seller"], buyer=x["buyer"], kind=x["kind"], number=x["number"],
                                date=x["date"].isoformat(), due=x["due"].isoformat(), currency=x["ccy"], net=x["net"], vat=x["vat"],
                                total=x["total"], vat_treatment=x["vat_note"], period=x["period"], price_basis=x["rate_basis"],
                                cost_sek=x["cost_sek"], seller_booked=x["seller_book"].isoformat(),
                                buyer_booked="|".join(f"{d.isoformat()}:{a}" for d, a in x["buyer_books"]),
                                buyer_currency=x.get("buyer_ccy", x["ccy"]),
                                payments="|".join(f"{p['date'].isoformat()}:{p['paid_amount']}" for p in x["payments"] if not p.get("offset")),
                                ref=x["ref"], trap=x["trap"], note=x["note"]) for x in IC])
    w("intercompany_lineas.csv", IC_LINES)
    w("prestamos_intragrupo.csv", [
        dict(id="LOAN-DE", lender="NG", borrower="DE", currency="EUR", principal="4000000.00", rate_pct="4.10", basis="act/360",
             interest="quarterly in arrears (31 Mar, 30 Jun, 30 Sep, 31 Dec)", agreement="2024-03-01", maturity="2029-02-28",
             note="Q3 2026 note calculated at 4.60% (T08): EUR 47,022.22 instead of 41,911.11; excess 5,111.11"),
        dict(id="LOAN-UK", lender="NG", borrower="UK", currency="GBP", principal="1500000.00", rate_pct="5.85", basis="act/365",
             interest="half-yearly in arrears (31 May, 30 Nov); accrued monthly by both", agreement="2023-12-01", maturity="2028-11-30",
             note="note of 30 Nov 2026 = GBP 43,995.21 (183 days)"),
        dict(id="LOAN-ES", lender="NG", borrower="ES", currency="EUR", principal="1200000.00", rate_pct="4.50", basis="30/360",
             interest="annually in arrears on 31 May", agreement="2022-06-01", maturity="2027-05-31",
             note="NG accrues EUR 4,500 a month; ES books interest only when the note arrives (T09)")])
    fees = []
    agreed = {"SE": Decimal("1562400"), "DE": Decimal("82110"), "ES": Decimal("32260"), "UK": Decimal("33060")}
    for (y, m) in PERIOD:
        for b in ("SE", "DE", "ES", "UK"):
            inv = [x for x in IC if x["kind"] == "fee" and x["buyer"] == b and x["period"] == f"{y}-{m:02d}"]
            fees.append(dict(month=f"{y}-{m:02d}", company=b, currency=CCY[b], agreed=agreed[b], invoices=len(inv),
                             invoiced=sum(x["net"] for x in inv), numbers="|".join(x["number"] for x in inv),
                             excess=sum(x["net"] for x in inv) - agreed[b]))
    w("management_fees.csv", fees)
    # journal (handed-over period) and opening balances
    jr = []
    for vo in sorted(VOUCHERS, key=lambda x: (x["company"], x["date"], x["series"], x.get("number", ""))):
        if vo["pre"] or vo["src"] in ("IB", "YE"):
            continue
        for i, l in enumerate(vo["lines"], 1):
            jr.append(dict(company=vo["company"], series=vo["series"], voucher=vo["number"], date=vo["date"].isoformat(), line=i,
                           account=l["account"], account_name=ACCOUNT[vo["company"]][l["account"]][0],
                           group_account=group_of(vo["company"], l["account"], l["partner"]), amount=l["amount"],
                           currency=CCY[vo["company"]], tx_currency=l["tx_ccy"], tx_amount=l["tx_amount"] if l["tx_amount"] is not None else "",
                           partner=l["partner"], counterparty=l["cp"], text=vo["text"], source=vo["src"], ref=vo["ref"]))
    w("libro_diario.csv", jr)
    ob = []
    for co in CO:
        t = tb(co, OPEN_DATE)
        for (a, p), v_ in sorted(t.items()):
            if v_:
                ob.append(dict(company=co, account=a, account_name=ACCOUNT[co][a][0], partner=p,
                               group_account=group_of(co, a, p), balance=v_, currency=CCY[co]))
    w("saldos_apertura.csv", ob)
    mb = []
    for co in CO:
        for (y, m) in PERIOD:
            me = month_end(y, m)
            t = tb(co, me)
            for (a, p), v_ in sorted(t.items()):
                if v_ or True:
                    if not v_:
                        continue
                    mb.append(dict(company=co, month=f"{y}-{m:02d}", account=a, account_name=ACCOUNT[co][a][0], partner=p,
                                   group_account=group_of(co, a, p), balance=v_, currency=CCY[co]))
    w("balances_mensuales.csv", mb)
    w("plan_de_cuentas.csv", [dict(company=co, account=a, name=n, group_account=g, group_name=GROUP_NAME[g][1])
                              for co in CO for a, (n, g) in sorted(ACCOUNT[co].items())])
    w("plan_grupo.csv", [dict(group_account=g[0], name_sv=g[1], name_en=g[2], statement=g[3]) for g in GROUP])
    # consolidation: correct, and the figures of the two workbooks with errors
    cons_rows, recon_rows = [], []
    CONS = {}
    for (y, m) in PERIOD:
        c = consolidate(y, m)
        CONS[(y, m)] = c
        for g in GROUP:
            row = dict(month=f"{y}-{m:02d}", version="correct", group_account=g[0], name=g[1])
            for co in CO:
                row[co] = sum((v_ for (gg, p), v_ in c["ent"][co][1].items() if gg == g[0]), Z)
            row["eliminations"] = sum((v_ for (gg, lab), v_ in c["elim"].items() if gg == g[0]), Z)
            row["consolidated"] = c["cons"].get(g[0], Z)
            cons_rows.append(row)
        recon_rows += ic_recon(y, m)
    oct_bad = consolidate(2026, 10, gbp_close_override=m_close(2026, 9, "GBP"))
    stale = consolidate(2026, 10)["ent"]["DE"][1].get(("2460", "SE"), Z)
    nov_bad = consolidate(2026, 11, stale_de_ic=stale)
    for (y, m), c in (((2026, 10), oct_bad), ((2026, 11), nov_bad)):
        for g in GROUP:
            row = dict(month=f"{y}-{m:02d}", version="as in the workbook", group_account=g[0], name=g[1])
            for co in CO:
                row[co] = sum((v_ for (gg, p), v_ in c["ent"][co][1].items() if gg == g[0]), Z)
            row["eliminations"] = sum((v_ for (gg, lab), v_ in c["elim"].items() if gg == g[0]), Z)
            row["consolidated"] = c["cons"].get(g[0], Z)
            cons_rows.append(row)
    w("consolidacion.csv", cons_rows)
    w("conciliacion_ic.csv", recon_rows)
    w("margenes_trimestrales.csv", margins())
    w("iva_declaraciones.csv", [dict(r, due=r["due"].isoformat(), paid=r["paid"].isoformat() if r["paid"] else "") for r in VAT_RETURNS])
    w("nominas_resumen.csv", [dict(r, pay_date=r["pay_date"].isoformat()) for r in PAYROLL if r["month"] >= "2026-06"])
    w("eventos.csv", [dict(date=a, company=b, event=c, trap=d) for a, b, c, d in EVENTS])
    # summary
    res = {}
    for co in CO:
        rev_ext = sum((-l["amount"] for vo in VOUCHERS if vo["company"] == co and not vo["pre"] for l in vo["lines"]
                       if group_of(co, l["account"], l["partner"]) == "3010"), Z)
        res[co] = dict(currency=CCY[co], external_revenue_jun_nov=s2(rev_ext),
                       sales_invoices=sum(1 for s in SALES if s["company"] == co and s["date"] >= START),
                       purchase_invoices=sum(1 for p in PURCH if p["company"] == co and p["date"] >= START),
                       vouchers=sum(1 for vo in VOUCHERS if vo["company"] == co and not vo["pre"] and vo["src"] not in ("IB", "YE")))
    nov = CONS[(2026, 11)]
    summary = {
        "period": [START.isoformat(), END.isoformat()], "companies": res,
        "ic_documents_in_period": sum(1 for x in IC if x["date"] >= START),
        "ic_lines": len(IC_LINES),
        "consolidated_result_ytd_nov_sek": s2(nov["result"]),
        "consolidated_revenue_ytd_nov_sek": s2(-nov["cons"]["3010"]),
        "ic_differences_30_nov_sek": {f"{r['seller']}-{r['buyer']}": s2(r["difference_sek"]) for r in recon_rows if r["month"] == "2026-11"},
        "ic_explanations_30_nov": {f"{r['seller']}-{r['buyer']}": r["explanation"] for r in recon_rows if r["month"] == "2026-11" and r["explanation"]},
        "unreconciled_ic_balance_sheet_30_nov_sek": s2(nov["elim"][("2990", "E-IC-diff")]),
        "workbook_errors": {
            "2026-10 GBP closing rate (T11)": {"used": s2(m_close(2026, 9, "GBP")), "correct": s2(m_close(2026, 10, "GBP")),
                                               "translation_reserve_correct": s2(CONS[(2026, 10)]["cons"]["2095"]),
                                               "translation_reserve_in_workbook": s2(oct_bad["cons"]["2095"])},
            "2026-11 stale DE IC payable (T12)": {"eliminated_sek": s2(-stale), "de_books_30_nov_sek": s2(-CONS[(2026, 11)]["ent"]["DE"][1].get(("2460", "SE"), Z)),
                                                  "unreconciled_in_workbook": s2(nov_bad["elim"][("2990", "E-IC-diff")])}},
        "margins": [{k: s2(v_) for k, v_ in r.items()} for r in margins()],
        "management_fee_excess": {"ES (T19) EUR": "8790.00", "UK (T07) GBP": "33060.00"},
        "uk_ic_markup_excess_gbp_sep_nov": s2(sum((q(x["net"] * (1 - (1 + TP_MARKUP) / (1 + TP_MARKUP_UK_ERROR))) for x in IC
                                                   if x["buyer"] == "UK" and x["seller"] == "SE" and x["date"] >= PRICE_INCREASE_DATE and x["kind"] == "goods"), Z)),
        "de_interest_q3_excess_eur": "5111.11",
    }
    write_json(OUT, "_resumen.json", summary)
    print("verdad 09 written to", OUT)
    print(json.dumps({k: summary[k] for k in ("companies", "consolidated_result_ytd_nov_sek", "ic_differences_30_nov_sek")}, indent=1, default=str))


if __name__ == "__main__":
    main()
