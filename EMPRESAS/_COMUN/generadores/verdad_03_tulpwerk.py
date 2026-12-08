#!/usr/bin/env python3
"""Ground truth for 03 Tulpwerk Software B.V. (see _CONTROL/ficha.md).

Writes CSV/JSON tables to 03 .../_CONTROL/verdad. Deterministic (fixed seed), standard library only.
The subscription book is simulated from each customer's first contract (2019 onwards) so that invoice numbers,
prices after indexation and opening balances are consistent; the tables keep 2025-01-01 .. 2026-11-30 and the
documents in DATOS cover June - November 2026.
Usage: python3 _COMUN/generadores/verdad_03_tulpwerk.py [EMPRESAS_ROOT]
"""
import json
import os
import random
import sys
import uuid
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import (D, TD, money, months, add_months, month_end, is_bd, next_bd, de_vat, at_uid, iban, iban_de,
                   write_csv, write_json, default_root, DE_FIRST_F, DE_FIRST_M, DE_LAST)

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else default_root(__file__)
OUT = os.path.join(ROOT, "03 Tulpwerk Software - Paises Bajos", "_CONTROL", "verdad")
SEED = 3003
rng = random.Random(SEED)
Q2 = Decimal("0.01")
ZERO = Decimal("0")
VAT_NL = Decimal("0.21")
KEEP_FROM = D(2025, 1, 1)          # tables keep invoices from here
P_START, P_END = D(2026, 6, 1), D(2026, 11, 30)   # documented period
EXPORT_DAY = D(2026, 12, 7)
NOW = P_END


def R(*k):
    """Independent random stream per item (order of generation does not matter)."""
    return random.Random("|".join(["tulpwerk"] + [str(x) for x in k]))


def q2(x):
    return Decimal(x).quantize(Q2, ROUND_HALF_UP)


HOL_NL = {D(*x) for x in [
    (2024, 1, 1), (2024, 4, 1), (2024, 4, 27), (2024, 5, 9), (2024, 5, 20), (2024, 12, 25), (2024, 12, 26),
    (2025, 1, 1), (2025, 4, 21), (2025, 4, 26), (2025, 5, 5), (2025, 5, 29), (2025, 6, 9), (2025, 12, 25),
    (2025, 12, 26), (2026, 1, 1), (2026, 4, 6), (2026, 4, 27), (2026, 5, 14), (2026, 5, 25), (2026, 12, 25),
    (2026, 12, 26)]}


def add_bd(d, n):
    while n > 0:
        d += TD(days=1)
        if is_bd(d, HOL_NL):
            n -= 1
    return d


def add_m(d, k):
    y, m = add_months(d.year, d.month, k)
    return D(y, m, min(d.day, month_end(y, m).day))


# ---------------------------------------------------------------- identifiers
def nl_vat(r):
    """Dutch VAT number of a legal entity: NL + 9 digits (elfproef) + B01."""
    while True:
        d = [r.randint(0, 9) for _ in range(8)]
        if d[0] == 0:
            continue
        c = sum(x * w for x, w in zip(d, range(9, 1, -1))) % 11
        if c < 10:
            return "NL" + "".join(map(str, d)) + str(c) + "B01"


def kvk(r):
    return str(r.randint(10000000, 99999999))


def nl_account(r):
    """10-digit Dutch account number that passes the elfproef."""
    while True:
        d = [r.randint(0, 9) for _ in range(10)]
        if d[0] == 0:
            continue
        if sum(x * w for x, w in zip(d, range(10, 0, -1))) % 11 == 0:
            return "".join(map(str, d))


def nl_iban(r, bank):
    return iban("NL", bank + nl_account(r))


def be_vat(r):
    n = r.randint(2000000, 9999999)
    body = f"0{n}"
    return "BE" + body + f"{97 - int(body) % 97:02d}"


def be_iban(r):
    bank = f"{r.randint(1, 999):03d}"
    acc = f"{r.randint(0, 9999999):07d}"
    chk = int(bank + acc) % 97 or 97
    return iban("BE", f"{bank}{acc}{chk:02d}")


def at_iban(r):
    return iban("AT", f"{r.choice(['14', '20', '32', '38'])}{r.randint(100, 999)}{r.randint(10**10, 10**11 - 1)}")


B62 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
ACCT = "Tw7QpLk2Rm"    # Stripe account fragment, constant in every object id of the account


def _b62(n, width):
    s = ""
    while n:
        n, r_ = divmod(n, 62)
        s = B62[r_] + s
    return s.rjust(width, "0")[-width:]


def sid(prefix, when, *key, long=True):
    """Stripe-like object id: time-sortable chunk + account fragment + random tail."""
    r = R("sid", prefix, *key)
    tail = "".join(r.choice(B62) for _ in range(8))
    if not long:
        return prefix + "_" + "".join(r.choice(B62) for _ in range(14))
    ts = int((when - D(2015, 1, 1)).days * 86400 + r.randint(0, 86399))
    ver = {"ch": "3", "py": "1", "pi": "3", "re": "3", "txn": "3"}.get(prefix, "1")
    return f"{prefix}_{ver}{_b62(ts, 5)}{ACCT}{tail}"


def _rand_prefix(*key):
    r = R(*key)
    return "".join(r.choice("ABCDEF0123456789") for _ in range(8))


def guid(*key):
    return str(uuid.UUID(int=R("guid", *key).getrandbits(128), version=4)).upper()


# ---------------------------------------------------------------- company and people
COMPANY = {
    "legal_name": "Tulpwerk Software B.V.", "trade_name": "Tulpwerk", "kvk": "71834526",
    "vat_id": "NL858624163B01", "rsin": "858624163",
    "address": "Biltstraat 140", "postcode": "3572 BK", "city": "Utrecht", "country": "NL",
    "iban": None, "bank": "Domstad Bank N.V.", "bic": "DMSTNL2U", "founded": 2017,
    "founders": ["Sanne de Vries", "Joost Bakker"], "email_domain": "tulpwerk.nl", "web": "www.tulpwerk.nl",
    "employees": 120, "currency": "EUR", "fiscal_year": "calendar",
    "stripe_account": "acct_1" + ACCT + "Nl", "stripe_statement_descriptor": "TULPWERK",
    "stripe_payout_schedule": "weekly, Monday", "exact_division": "Tulpwerk Software B.V. (administratie 1)",
    "data_period": ["2026-06-01", "2026-11-30"], "simulation_from": "2019-03-01", "export_date": "2026-12-07",
}
COMPANY["iban"] = nl_iban(random.Random("tulpwerk-iban"), "DMST")
assert COMPANY["vat_id"][2:11] == COMPANY["rsin"]

ORG = json.load(open(os.path.join(ROOT, "_COMUN", "organigramas.json"), encoding="utf-8"))["companies"]["03"]
PEOPLE = {p[0]: {"id": p[0], "name": p[1], "title_local": p[2], "title_en": p[3], "reports_to": p[4]}
          for p in ORG["people"]}


def mail_of(name):
    first, *rest = name.split()
    last = "".join(rest).lower().replace("ë", "e").replace("é", "e")
    return f"{first.lower()}.{last}@tulpwerk.nl"


for p in PEOPLE.values():
    p["email"] = mail_of(p["name"])
# Team members who are not in the org chart but write mail, Slack and notes (unnamed teams there).
EXTRA = [
    ("tx01", "Sophie Brouwer", "Medewerker debiteurenbeheer", "Accounts receivable clerk", "tw04", "2023-05-01"),
    ("tx02", "Kevin Bosman", "Account Executive", "Account executive", "tw06", "2022-09-01"),
    ("tx03", "Fleur van der Linden", "Account Executive", "Account executive", "tw06", "2024-02-01"),
    ("tx04", "Mehmet Yildiz", "Customer Success Manager", "Customer success manager", "tw07", "2023-01-09"),
    ("tx05", "Lisa van Leeuwen", "Customer Success Manager", "Customer success manager", "tw07", "2021-11-01"),
    ("tx06", "Jeroen Schouten", "Implementatieconsultant", "Implementation consultant", "tw07", "2022-03-01"),
    ("tx07", "Yara Haddou", "Support Engineer", "Support engineer", "tw12", "2024-06-03"),
    ("tx08", "Tim Verhoeven", "Account Executive (DACH)", "Account executive, DACH", "tw06", "2025-01-06"),
]
for pid, name, tl, te, rep, since in EXTRA:
    PEOPLE[pid] = {"id": pid, "name": name, "title_local": tl, "title_en": te, "reports_to": rep,
                   "email": mail_of(name), "since": since, "extra": True}
FIRST = {pid: p["name"].split()[0] for pid, p in PEOPLE.items()}
AES = ["tw06", "tx02", "tx03", "tx08"]
CSMS = ["tw08", "tx04", "tx05"]

# ---------------------------------------------------------------- indices (CBS, fictional series close to the real ones)
# year-on-year change in %, anchor months, linear in between, one decimal
_CPI_ANCH = [((2018, 11), 2.0), ((2019, 1), 2.2), ((2019, 6), 2.7), ((2019, 12), 2.7), ((2020, 6), 1.6),
             ((2020, 12), 1.0), ((2021, 3), 1.9), ((2021, 9), 3.0), ((2021, 12), 5.7), ((2022, 4), 9.6),
             ((2022, 9), 14.5), ((2022, 12), 9.6), ((2023, 3), 4.4), ((2023, 7), 4.4), ((2023, 10), -0.4),
             ((2023, 12), 1.0), ((2024, 2), 2.8), ((2024, 6), 3.2), ((2024, 12), 4.1), ((2025, 1), 3.3),
             ((2025, 3), 3.6), ((2025, 4), 4.1), ((2025, 5), 3.2), ((2025, 6), 2.9), ((2025, 9), 3.3),
             ((2025, 11), 2.6), ((2025, 12), 2.8), ((2026, 1), 2.7), ((2026, 3), 2.5), ((2026, 4), 2.6),
             ((2026, 5), 2.4), ((2026, 6), 2.3), ((2026, 7), 2.4), ((2026, 8), 2.2), ((2026, 9), 2.5),
             ((2026, 10), 2.3)]
_CAO_ANCH = [((2018, 11), 2.4), ((2019, 6), 2.6), ((2019, 12), 2.8), ((2020, 6), 3.0), ((2020, 12), 2.5),
             ((2021, 6), 1.8), ((2021, 12), 2.2), ((2022, 6), 3.4), ((2022, 12), 4.3), ((2023, 6), 6.2),
             ((2023, 12), 6.7), ((2024, 6), 6.6), ((2024, 12), 5.8), ((2025, 1), 5.5), ((2025, 6), 4.9),
             ((2025, 12), 4.4), ((2026, 1), 4.4), ((2026, 4), 4.1), ((2026, 7), 3.8), ((2026, 10), 3.6)]


def _series(anch):
    out = {}
    pts = [(y * 12 + m - 1, v) for (y, m), v in anch]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        for t in range(a, b + 1):
            out[(t // 12, t % 12 + 1)] = Decimal(str(round(va + (vb - va) * (t - a) / (b - a), 1)))
    return out


CPI = _series(_CPI_ANCH)
CAO = _series(_CAO_ANCH)


def index_for(series, anniv):
    """Indexation at an anniversary in month M uses the year-on-year figure of month M-2 (the latest one published)."""
    y, m = add_months(anniv.year, anniv.month, -2)
    return (CPI if series == "cpi" else CAO)[(y, m)]


# ---------------------------------------------------------------- products and price lists
YEARS = list(range(2019, 2027))
PLAN_PRICE = {
    "Essentials": [3.40, 3.50, 3.60, 3.80, 4.00, 4.10, 4.20, 4.40],
    "Professional": [5.20, 5.40, 5.60, 5.90, 6.20, 6.35, 6.50, 6.80],
    "Enterprise": [7.20, 7.50, 7.80, 8.20, 8.60, 8.75, 8.90, 9.30],
}
ADDON_USER = {"Urenregistratie": [0.90, 0.95, 1.00, 1.05, 1.10, 1.15, 1.20, 1.25],
              "Verlofbeheer": [0.60, 0.62, 0.65, 0.70, 0.75, 0.78, 0.80, 0.85]}
ADDON_FLAT = {"Salariskoppeling": [180, 190, 200, 215, 230, 240, 250, 260],
              "Premium Support": [300, 310, 320, 340, 370, 390, 400, 420]}
TIERS = [(250, Decimal("1.00")), (1000, Decimal("0.90")), (2500, Decimal("0.82")), (10**9, Decimal("0.76"))]
PRODUCT_ID = {}
for _p in list(PLAN_PRICE) + list(ADDON_USER) + list(ADDON_FLAT) + ["Implementatie", "Prorata"]:
    PRODUCT_ID[_p] = sid("prod", D(2019, 2, 1), _p, long=False)
SKU = {"Essentials": "TW-ESS", "Professional": "TW-PRO", "Enterprise": "TW-ENT", "Urenregistratie": "TW-UREN",
       "Verlofbeheer": "TW-VERLOF", "Salariskoppeling": "TW-SALKOP", "Premium Support": "TW-PREMSUP",
       "Implementatie": "TW-IMPL"}


def tier_factor(users):
    for top, f in TIERS:
        if users <= top:
            return f


def list_price(item, year, users=1):
    i = YEARS.index(min(max(year, 2019), 2026))
    if item in PLAN_PRICE:
        return q2(Decimal(str(PLAN_PRICE[item][i])) * tier_factor(users))
    if item in ADDON_USER:
        return Decimal(str(ADDON_USER[item][i])).quantize(Q2)
    return Decimal(str(ADDON_FLAT[item][i])).quantize(Q2)


def impl_fee(users):
    return min(Decimal(25000), Decimal(int((2500 + 6 * users) / 500 + 0.5) * 500))


# MSA versions: notice period, indexation basis and cap
MSA = {
    "2019": {"notice_m": 3, "index": "cpi", "cap": None, "label_nl": "Abonnementsovereenkomst Tulpwerk (versie 2019)",
             "label_en": "Tulpwerk Subscription Agreement (version 2019)"},
    "2021": {"notice_m": 3, "index": "cpi", "cap": None, "label_nl": "Abonnementsovereenkomst Tulpwerk (versie 2021)",
             "label_en": "Tulpwerk Subscription Agreement (version 2021)"},
    "2023": {"notice_m": 2, "index": "cao", "cap": None, "label_nl": "Abonnementsovereenkomst Tulpwerk (versie 2023.1)",
             "label_en": "Tulpwerk Subscription Agreement (version 2023.1)"},
    "2025": {"notice_m": 2, "index": "cpi", "cap": Decimal("4.0"),
             "label_nl": "Abonnementsovereenkomst Tulpwerk (versie 2025)",
             "label_en": "Tulpwerk Subscription Agreement (version 2025)"},
}


def msa_for(d):
    return "2019" if d < D(2021, 1, 1) else "2021" if d < D(2023, 3, 1) else "2023" if d < D(2025, 2, 1) else "2025"


# ---------------------------------------------------------------- customers
# code, HubSpot name (trade name), legal name, industry, country, city
CUST = [
    # care (zorg)
    ("C001", "Eemhorst Zorg", "Stichting Zorggroep Eemhorst", "zorg", "NL", "Amersfoort"),
    ("C002", "Woonzorg Lindewaerde", "Stichting Woonzorg Lindewaerde", "zorg", "NL", "Zeist"),
    ("C003", "Thuiszorg Vechtstreek", "Stichting Thuiszorg Vechtstreek", "zorg", "NL", "Maarssen"),
    ("C004", "Het Baken Ouderenzorg", "Stichting Woonzorgcentrum Het Baken", "zorg", "NL", "Harderwijk"),
    ("C005", "Rijnstreek Zorg", "Stichting Zorggroep Rijnstreek-Oost", "zorg", "NL", "Wijk bij Duurstede"),
    ("C006", "Gooi & Vecht Zorg", "Zorgcoöperatie Gooi & Vecht U.A.", "zorg", "NL", "Hilversum"),
    ("C007", "De Bremhorst", "Stichting Verpleeghuis De Bremhorst", "zorg", "NL", "Doorn"),
    ("C008", "Zonnehof Leersum", "Stichting Zonnehof", "zorg", "NL", "Leersum"),
    ("C009", "Thuiszorg Heuvelrug", "Stichting Thuiszorg Heuvelrug", "zorg", "NL", "Driebergen-Rijsenburg"),
    ("C010", "Amstelborgh", "Stichting Zorgcentrum Amstelborgh", "zorg", "NL", "Amstelveen"),
    ("C011", "Waterland Wonen & Zorg", "Stichting Waterland Wonen en Zorg", "zorg", "NL", "Purmerend"),
    ("C012", "Kempenhof", "Stichting Kempenhof", "zorg", "NL", "Eindhoven"),
    ("C013", "Zorgpartners Drechtsteden", "Zorgpartners Drechtsteden B.V.", "zorg", "NL", "Dordrecht"),
    ("C014", "De Zonnewijzer", "Stichting De Zonnewijzer Zorg", "zorg", "NL", "Enschede"),
    ("C015", "Vlietlanden Zorg", "Stichting Vlietlanden", "zorg", "NL", "Leidschendam"),
    ("C016", "Ommelander Thuiszorg", "Stichting Ommelander Thuiszorg", "zorg", "NL", "Groningen"),
    ("C017", "Scheldeoever", "Stichting Zorgcentrum De Scheldeoever", "zorg", "NL", "Vlissingen"),
    ("C018", "Maasoever Zorg", "Stichting Maasoever", "zorg", "NL", "Venlo"),
    ("C019", "GGZ Polderland", "Stichting GGZ Polderland", "zorg", "NL", "Lelystad"),
    ("C020", "Revalidatie Twente-Zuid", "Stichting Revalidatiecentrum Twente-Zuid", "zorg", "NL", "Hengelo"),
    ("C021", "Wijkzorg Utrecht-Oost", "Wijkzorg Utrecht-Oost B.V.", "zorg", "NL", "Utrecht"),
    ("C022", "Zorghuis Veluwezoom", "Stichting Zorghuis Veluwezoom", "zorg", "NL", "Dieren"),
    ("C023", "Thuiszorg Kennemerland", "Stichting Thuiszorg Kennemerland", "zorg", "NL", "Haarlem"),
    ("C024", "Zorgcollectief IJsselland", "Coöperatie Zorgcollectief IJsselland U.A.", "zorg", "NL", "Deventer"),
    ("C025", "Huize Avondlicht", "Stichting Huize Avondlicht", "zorg", "NL", "Hoorn"),
    ("C026", "Zorgboerderij Het Gulden Veld", "Het Gulden Veld Zorg B.V.", "zorg", "NL", "Barneveld"),
    # childcare (kinderopvang)
    ("C030", "Kleine Reus Kinderopvang", "Stichting Kinderopvang De Kleine Reus", "kinderopvang", "NL", "Utrecht"),
    ("C031", "Het Kabouterbos", "Kinderdagverblijf Het Kabouterbos B.V.", "kinderopvang", "NL", "Bussum"),
    ("C032", "Kinderopvang Zonnestraal", "Stichting Kinderopvang Zonnestraal", "kinderopvang", "NL", "Nijmegen"),
    ("C033", "Speelwijs", "Speelwijs Kinderopvang B.V.", "kinderopvang", "NL", "Rotterdam"),
    ("C034", "Kinderopvang Dolfijn", "Stichting Kinderopvang Dolfijn", "kinderopvang", "NL", "Den Haag"),
    ("C035", "De Boomhut", "De Boomhut Opvang B.V.", "kinderopvang", "NL", "Tilburg"),
    # retail
    ("C040", "Van Wijk Supermarkten", "Van Wijk Supermarkten B.V.", "retail", "NL", "Gorinchem"),
    ("C041", "Bouwmarkt Hoekstra", "Hoekstra Bouwmarkten B.V.", "retail", "NL", "Leeuwarden"),
    ("C042", "Drogisterij Lindeboom", "Lindeboom Drogisterijen B.V.", "retail", "NL", "Apeldoorn"),
    ("C043", "Modehuis Verbeek", "Verbeek Mode B.V.", "retail", "NL", "'s-Hertogenbosch"),
    ("C044", "Fietsenhuis Brandsma", "Brandsma Tweewielers B.V.", "retail", "NL", "Sneek"),
    ("C045", "Brood & Zo", "BZ Retail Holding B.V.", "retail", "NL", "Haarlem"),
    ("C046", "De Groene Hoek", "De Groene Hoek Tuincentra B.V.", "retail", "NL", "Boskoop"),
    ("C047", "Versslagers Van den Bosch", "Versslagers Van den Bosch B.V.", "retail", "NL", "Oss"),
    ("C048", "Helder Optiek", "Helder Optiek Groep B.V.", "retail", "NL", "Breda"),
    ("C049", "Speelgoed Kwartel", "Speelgoed Kwartel B.V.", "retail", "NL", "Ede"),
    ("C050", "Nest Interieur", "Nest Interieur B.V.", "retail", "NL", "Zwolle"),
    ("C051", "Kaashuis Van Leeuwen", "Kaashuis Van Leeuwen B.V.", "retail", "NL", "Gouda"),
    ("C052", "Stapper Schoenen", "Stapper Schoenen B.V.", "retail", "NL", "Oss"),
    ("C053", "Korenaar Bakkers", "Korenaar Bakkers B.V.", "retail", "NL", "Ede"),
    ("C054", "Kampioen Sport", "Kampioen Sport B.V.", "retail", "NL", "Arnhem"),
    ("C055", "Huishoudhuis Prins", "Huishoudhuis Prins B.V.", "retail", "NL", "Apeldoorn"),
    ("C056", "Leeslicht Boekhandels", "Leeslicht Boekhandels B.V.", "retail", "NL", "Utrecht"),
    ("C057", "Vonk Elektronica", "Vonk Elektronica B.V.", "retail", "NL", "Almere"),
    # logistics
    ("C060", "Logistiek Centrum Waalhaven", "Waalhaven Logistics B.V.", "logistiek", "NL", "Rotterdam"),
    ("C061", "Transportbedrijf Kuipers", "Transportbedrijf Kuipers & Zn. B.V.", "logistiek", "NL", "Veghel"),
    ("C062", "DC Moerdijk-Zuid", "Distributiecentrum Moerdijk-Zuid B.V.", "logistiek", "NL", "Moerdijk"),
    ("C063", "Venlo Fulfilment", "Venlo Fulfilment Services B.V.", "logistiek", "NL", "Venlo"),
    ("C064", "De Poolster Koeltransport", "De Poolster Koeltransport B.V.", "logistiek", "NL", "Barendrecht"),
    ("C065", "Snelvracht Benelux", "Snelvracht Benelux B.V.", "logistiek", "NL", "Tilburg"),
    ("C066", "Expeditie Schiphol-Noord", "Expeditiebedrijf Schiphol Noord B.V.", "logistiek", "NL", "Hoofddorp"),
    ("C067", "Stuwadoors Eemshaven", "Stuwadoors Eemshaven B.V.", "logistiek", "NL", "Delfzijl"),
    ("C068", "Maasvlakte Container Services", "Maasvlakte Container Services B.V.", "logistiek", "NL", "Rotterdam"),
    ("C069", "Betuwe Warehousing", "Betuwe Warehousing B.V.", "logistiek", "NL", "Tiel"),
    ("C070", "Van Dam Verhuizingen", "Van Dam Verhuizingen & Opslag B.V.", "logistiek", "NL", "Amersfoort"),
    ("C071", "FloraLink", "FloraLink Logistiek B.V.", "logistiek", "NL", "Aalsmeer"),
    # hospitality
    ("C080", "Hotelgroep Duinrand", "Duinrand Hotels B.V.", "horeca", "NL", "Noordwijk"),
    ("C081", "De Gouden Leeuw", "Restaurantgroep De Gouden Leeuw B.V.", "horeca", "NL", "Maastricht"),
    ("C082", "Zuidkust Paviljoens", "Zuidkust Horeca B.V.", "horeca", "NL", "Den Haag"),
    ("C083", "Hotel De Domtoren", "Hotel De Domtoren Utrecht B.V.", "horeca", "NL", "Utrecht"),
    ("C084", "Brinkhuis Horeca", "Brinkhuis Horeca Groep B.V.", "horeca", "NL", "Zwolle"),
    ("C085", "Hoge Veluwe Recreatie", "Hoge Veluwe Recreatie B.V.", "horeca", "NL", "Otterlo"),
    ("C086", "Smulpaap Catering", "Smulpaap Catering B.V.", "horeca", "NL", "Utrecht"),
    ("C087", "Funcentrum De Kegel", "Funcentrum De Kegel B.V.", "horeca", "NL", "Emmen"),
    ("C088", "Waddenzicht Hotels", "Waddenzicht Hotels B.V.", "horeca", "NL", "Harlingen"),
    ("C089", "De Vier Linden", "Partycentrum De Vier Linden B.V.", "horeca", "NL", "Ede"),
    # facility services
    ("C090", "Glansrijk Schoonmaak", "Glansrijk Facilitaire Diensten B.V.", "facilitair", "NL", "Utrecht"),
    ("C091", "Wachtpost Beveiliging", "Wachtpost Beveiliging B.V.", "facilitair", "NL", "Rotterdam"),
    ("C092", "Rivierenland Facilitair", "Rivierenland Facilitair B.V.", "facilitair", "NL", "Tiel"),
    ("C093", "Hovenier Plus", "Hovenier Plus B.V.", "facilitair", "NL", "Houten"),
    ("C094", "Kristal Schoonmaak", "Kristal Schoonmaak B.V.", "facilitair", "NL", "Alkmaar"),
    ("C095", "Parkeerservice Centrum", "Parkeerservice Nederland Centrum B.V.", "facilitair", "NL", "Amersfoort"),
    ("C096", "Proef Bedrijfsrestaurants", "Proef Bedrijfsrestaurants B.V.", "facilitair", "NL", "Nieuwegein"),
    ("C097", "Welkom Hostess Services", "Welkom Hostess Services B.V.", "facilitair", "NL", "Amsterdam"),
    # events and culture
    ("C100", "Theater De Kroon", "Theater- en Congrescentrum De Kroon B.V.", "cultuur", "NL", "Hoorn"),
    ("C101", "Polderpop Events", "Polderpop Events B.V.", "cultuur", "NL", "Biddinghuizen"),
    ("C102", "Museumkwartier Domstad", "Stichting Museumkwartier Domstad", "cultuur", "NL", "Utrecht"),
    ("C103", "Sportcentrum Hoograven", "Sportcentrum Hoograven B.V.", "cultuur", "NL", "Utrecht"),
    ("C104", "Pretpark De Waterkant", "Pretpark De Waterkant B.V.", "cultuur", "NL", "Kaatsheuvel"),
    # Belgium
    ("C110", "Logistiek Antwerpen Haven", "Logistiek Antwerpen Haven NV", "logistiek", "BE", "Antwerpen"),
    ("C111", "Thuiszorg Waasland", "Thuiszorg Waasland vzw", "zorg", "BE", "Sint-Niklaas"),
    ("C112", "WZC Ter Linde", "Woonzorgcentrum Ter Linde vzw", "zorg", "BE", "Brugge"),
    ("C113", "Hotel Duinenhof", "Hotel Duinenhof NV", "horeca", "BE", "Knokke-Heist"),
    ("C114", "Fietsen Vandamme", "Fietsen Vandamme BV", "retail", "BE", "Kortrijk"),
    ("C115", "Transport Peeters", "Transport Peeters & Zonen NV", "logistiek", "BE", "Genk"),
    ("C116", "Het Rupsje", "Kinderopvang Het Rupsje vzw", "kinderopvang", "BE", "Gent"),
    ("C117", "Netjes Facility", "Netjes Facility Services BV", "facilitair", "BE", "Mechelen"),
    ("C118", "Brussels Care Network", "Brussels Care Network SRL", "zorg", "BE", "Brussel"),
    ("C119", "Hôtel des Remparts", "Hôtel des Remparts SA", "horeca", "BE", "Liège"),
    ("C120", "Épiceries Lambert", "Épiceries Lambert SA", "retail", "BE", "Namur"),
    ("C121", "Zorggroep Kempen", "Zorggroep Kempen vzw", "zorg", "BE", "Turnhout"),
    # Germany
    ("C130", "Pflegedienst Rheinaue", "Pflegedienst Rheinaue GmbH", "zorg", "DE", "Bonn"),
    ("C131", "Hotel Am Stadtpark Münster", "Hotel Am Stadtpark Münster GmbH", "horeca", "DE", "Münster"),
    ("C132", "Niederrhein Logistik", "Niederrhein Logistik GmbH", "logistiek", "DE", "Duisburg"),
    ("C133", "Seniorenzentrum Emsland", "Seniorenzentrum Emsland gGmbH", "zorg", "DE", "Lingen (Ems)"),
    ("C134", "Kornfeld Backstuben", "Kornfeld Backstuben GmbH", "retail", "DE", "Aachen"),
    ("C135", "Velohaus Krefeld", "Velohaus Krefeld GmbH", "retail", "DE", "Krefeld"),
    ("C136", "Nordwacht Sicherheit", "Nordwacht Sicherheit GmbH", "facilitair", "DE", "Bremen"),
    ("C137", "Sonnenkinder Kita", "Sonnenkinder Kita gGmbH", "kinderopvang", "DE", "Köln"),
    # Austria
    ("C140", "Seniorenresidenz Traunsee", "Seniorenresidenz Traunsee GmbH", "zorg", "AT", "Gmunden"),
    ("C141", "Alpenhof Hotels", "Alpenhof Hotelbetriebe GmbH", "horeca", "AT", "Innsbruck"),
    ("C142", "Donau Logistik", "Donau Logistik GmbH", "logistiek", "AT", "Linz"),
]

PC = {"Amersfoort": "38", "Zeist": "370", "Maarssen": "360", "Harderwijk": "384", "Wijk bij Duurstede": "396",
      "Hilversum": "12", "Doorn": "394", "Leersum": "395", "Driebergen-Rijsenburg": "397", "Amstelveen": "118",
      "Purmerend": "144", "Eindhoven": "56", "Dordrecht": "33", "Enschede": "75", "Leidschendam": "226",
      "Groningen": "97", "Vlissingen": "438", "Venlo": "59", "Lelystad": "82", "Hengelo": "755", "Utrecht": "35",
      "Dieren": "695", "Haarlem": "20", "Deventer": "74", "Hoorn": "16", "Barneveld": "377", "Bussum": "140",
      "Nijmegen": "65", "Rotterdam": "30", "Den Haag": "25", "Tilburg": "50", "Gorinchem": "420",
      "Leeuwarden": "89", "Apeldoorn": "73", "'s-Hertogenbosch": "52", "Sneek": "860", "Boskoop": "277",
      "Oss": "534", "Breda": "48", "Ede": "67", "Zwolle": "80", "Gouda": "280", "Arnhem": "68", "Almere": "13",
      "Veghel": "546", "Moerdijk": "478", "Barendrecht": "299", "Hoofddorp": "213", "Delfzijl": "993",
      "Tiel": "400", "Aalsmeer": "143", "Noordwijk": "220", "Maastricht": "62", "Otterlo": "673", "Emmen": "78",
      "Harlingen": "886", "Alkmaar": "18", "Nieuwegein": "343", "Amsterdam": "10", "Houten": "399",
      "Biddinghuizen": "825", "Kaatsheuvel": "517"}
PC_FIX = {"Antwerpen": "2000", "Sint-Niklaas": "9100", "Brugge": "8000", "Knokke-Heist": "8300", "Kortrijk": "8500",
          "Genk": "3600", "Gent": "9000", "Mechelen": "2800", "Brussel": "1000", "Liège": "4000", "Namur": "5000",
          "Turnhout": "2300", "Bonn": "53111", "Münster": "48143", "Duisburg": "47051", "Lingen (Ems)": "49808",
          "Aachen": "52062", "Krefeld": "47798", "Bremen": "28195", "Köln": "50667", "Gmunden": "4810",
          "Innsbruck": "6020", "Linz": "4020"}
STREETS_NL = ["Industrieweg", "Stationsplein", "Kerkstraat", "Nieuweweg", "Hoofdstraat", "Molenweg", "Parkweg",
              "Havenweg", "Energieweg", "Ambachtsweg", "Spoorlaan", "Marktplein", "Zuidsingel", "Oostdijk",
              "Laan van Nieuw Oosteinde", "Pascalweg", "Edisonstraat", "Westerkade", "Burgemeester de Bruïnelaan",
              "Willemsvaart", "Prins Bernhardlaan", "Koningin Julianaweg", "Dorpsstraat", "Zandweg", "Lindelaan"]
STREETS_BE = ["Kapelsestraat", "Nijverheidslaan", "Stationsstraat", "Kerkplein", "Brugsesteenweg", "Industrieweg",
              "Rue de la Station", "Avenue Louise", "Rue des Remparts", "Grote Markt"]
STREETS_DE = ["Bahnhofstraße", "Industriestraße", "Am Stadtpark", "Hafenstraße", "Lindenallee", "Gewerbering",
              "Rheinuferweg", "Schulstraße"]
STREETS_AT = ["Seestraße", "Hauptplatz", "Industriezeile", "Maria-Theresien-Straße"]

# hand-set customers (the story and the traps); everything else is drawn from the seed
K = {
    "C001": dict(since=D(2021, 9, 1), term=36, plan="Enterprise", users=1850, interval=12, pay="transfer",
                 addons=["Urenregistratie", "Verlofbeheer", "Salariskoppeling", "Premium Support"], disc=10,
                 csm="tw08", owner="tw06", pay_behaviour="ontime"),
    "C002": dict(since=D(2021, 7, 1), term=36, plan="Professional", users=620, interval=12, pay="transfer",
                 addons=["Verlofbeheer"], disc=5, csm="tx05", owner="tx02"),
    "C003": dict(since=D(2022, 2, 1), term=24, plan="Professional", users=900, interval=1, pay="sepa",
                 addons=["Verlofbeheer"], disc=8, csm="tx04", owner="tx02"),
    "C004": dict(since=D(2022, 10, 1), term=36, plan="Professional", users=480, interval=12, pay="transfer",
                 addons=["Urenregistratie"], disc=5, csm="tw08", owner="tx02"),
    "C005": dict(since=D(2020, 7, 1), term=12, plan="Professional", users=760, interval=12, pay="transfer",
                 addons=["Urenregistratie", "Verlofbeheer"], disc=5, csm="tx05", owner="tw06"),
    "C006": dict(since=D(2022, 3, 1), term=24, plan="Enterprise", users=1320, interval=3, pay="sepa",
                 addons=["Urenregistratie", "Salariskoppeling"], disc=10, csm="tw08", owner="tw06"),
    "C007": dict(since=D(2021, 1, 1), term=12, plan="Professional", users=310, interval=12, pay="transfer",
                 addons=[], disc=0, csm="tx04", owner="tw06", group="HEUVELRUG"),
    "C008": dict(since=D(2021, 10, 1), term=12, plan="Professional", users=270, interval=12, pay="transfer",
                 addons=[], disc=0, csm="tx04", owner="tw06", group="HEUVELRUG"),
    "C009": dict(since=D(2022, 4, 1), term=12, plan="Essentials", users=430, interval=12, pay="transfer",
                 addons=["Urenregistratie"], disc=0, csm="tx04", owner="tw06", group="HEUVELRUG"),
    "C020": dict(since=D(2026, 6, 1), term=24, plan="Professional", users=540, interval=3, pay="sepa",
                 addons=["Urenregistratie", "Verlofbeheer"], disc=5, csm="tx05", owner="tx03"),
    "C024": dict(since=D(2026, 10, 1), term=36, plan="Enterprise", users=1480, interval=12, pay="transfer",
                 addons=["Urenregistratie", "Verlofbeheer", "Salariskoppeling"], disc=12, csm="tw08", owner="tw06"),
    "C012": dict(since=D(2021, 1, 1), term=12),
    "C022": dict(since=D(2022, 3, 1), term=12),
    "C033": dict(since=D(2023, 2, 1), term=24, interval=3, pay="transfer", pay_behaviour="late"),
    "C063": dict(since=D(2024, 2, 1), term=12),
    "C083": dict(since=D(2023, 1, 1), term=12),
    "C030": dict(since=D(2026, 7, 1), term=36, plan="Professional", users=380, interval=3, pay="sepa",
                 addons=["Verlofbeheer"], disc=12, csm="tx05", owner="tx03"),
    "C031": dict(since=D(2023, 11, 1), term=12, plan="Essentials", users=140, interval=1, pay="card", addons=[],
                 disc=0, csm="tx05", owner="tx03"),
    "C040": dict(since=D(2025, 6, 1), term=12, plan="Professional", users=1240, interval=12, pay="transfer",
                 addons=["Urenregistratie"], disc=0, csm="tx04", owner="tx02"),
    "C041": dict(since=D(2020, 9, 1), term=12, plan="Professional", users=690, interval=3, pay="sepa",
                 addons=["Urenregistratie"], disc=5, csm="tx04", owner="tx02"),
    "C042": dict(since=D(2025, 7, 1), term=24, plan="Professional", users=980, interval=12, pay="transfer",
                 addons=[], disc=0, csm="tx05", owner="tw06"),
    "C043": dict(since=D(2023, 10, 1), term=36, plan="Essentials", users=560, interval=12, pay="transfer",
                 addons=[], disc=5, csm="tx04", owner="tx02"),
    "C044": dict(since=D(2024, 4, 1), term=12, plan="Professional", users=520, interval=12, pay="transfer",
                 addons=["Urenregistratie"], disc=5, csm="tx05", owner="tx03"),
    "C045": dict(since=D(2022, 8, 1), term=12, plan="Essentials", users=380, interval=1, pay="sepa", addons=[],
                 disc=0, csm="tx05", owner="tx02", churn=D(2026, 7, 31)),
    "C049": dict(since=D(2021, 4, 1), term=12, plan="Essentials", users=180, interval=1, pay="card", addons=[],
                 disc=0, csm="tx05", owner="tx02", churn=D(2025, 9, 30)),
    "C060": dict(since=D(2023, 4, 1), term=36, plan="Professional", users=840, interval=3, pay="sepa",
                 addons=["Urenregistratie"], disc=8, csm="tx04", owner="tx02"),
    "C061": dict(since=D(2024, 7, 1), term=24, plan="Professional", users=610, interval=3, pay="transfer",
                 addons=["Urenregistratie"], disc=5, csm="tx04", owner="tx02", pay_behaviour="ontime"),
    "C062": dict(since=D(2026, 9, 1), term=24, plan="Professional", users=700, interval=1, pay="sepa",
                 addons=["Urenregistratie"], disc=8, csm="tx04", owner="tw06"),
    "C080": dict(since=D(2023, 9, 1), term=24, plan="Professional", users=420, interval=1, pay="sepa",
                 addons=["Verlofbeheer"], disc=5, csm="tx05", owner="tx03"),
    "C081": dict(since=D(2024, 3, 1), term=24, plan="Essentials", users=260, interval=1, pay="sepa", addons=[],
                 disc=0, csm="tx05", owner="tx03"),
    "C085": dict(since=D(2022, 10, 1), term=12, plan="Professional", users=350, interval=12, pay="transfer",
                 addons=["Verlofbeheer"], disc=0, csm="tx05", owner="tx03", pay_behaviour="verylate"),
    "C087": dict(since=D(2022, 2, 1), term=12, plan="Essentials", users=160, interval=1, pay="card", addons=[],
                 disc=0, csm="tx05", owner="tx03", churn=D(2026, 1, 31)),
    "C090": dict(since=D(2019, 11, 1), term=12, plan="Professional", users=1150, interval=12, pay="transfer",
                 addons=["Urenregistratie"], disc=8, csm="tx04", owner="tw06"),
    "C091": dict(since=D(2024, 1, 1), term=36, plan="Professional", users=880, interval=3, pay="sepa",
                 addons=["Urenregistratie"], disc=8, csm="tw08", owner="tx02"),
    "C094": dict(since=D(2026, 11, 1), term=12, plan="Essentials", users=310, interval=1, pay="card", addons=[],
                 disc=0, csm="tx05", owner="tx03"),
    "C100": dict(since=D(2024, 10, 1), term=36, plan="Professional", users=290, interval=12, pay="transfer",
                 addons=[], disc=0, csm="tx05", owner="tx03"),
    "C101": dict(since=D(2023, 3, 1), term=12, plan="Professional", users=230, interval=1, pay="card", addons=[],
                 disc=0, csm="tx05", owner="tx03"),
    "C103": dict(since=D(2026, 7, 1), term=12, plan="Essentials", users=190, interval=1, pay="card", addons=[],
                 disc=0, csm="tx05", owner="tx03"),
    "C110": dict(since=D(2026, 5, 1), term=24, plan="Professional", users=650, interval=1, pay="sepa",
                 addons=["Urenregistratie"], disc=5, csm="tx04", owner="tw06"),
    "C118": dict(since=D(2026, 9, 1), term=24, plan="Professional", users=470, interval=3, pay="transfer",
                 addons=["Verlofbeheer"], disc=5, csm="tx05", owner="tx08"),
    "C120": dict(since=D(2022, 5, 1), term=12, plan="Essentials", users=210, interval=1, pay="card", addons=[],
                 disc=0, csm="tx05", owner="tx08", churn=D(2025, 12, 31)),
    "C130": dict(since=D(2023, 10, 1), term=24, plan="Professional", users=520, interval=1, pay="sepa",
                 addons=["Urenregistratie"], disc=5, csm="tx04", owner="tx08"),
    "C131": dict(since=D(2026, 8, 1), term=12, plan="Professional", users=260, interval=3, pay="card", addons=[],
                 disc=0, csm="tx05", owner="tx08"),
    "C140": dict(since=D(2023, 6, 1), term=36, plan="Professional", users=340, interval=12, pay="transfer",
                 addons=[], disc=5, csm="tx04", owner="tx08", cap=Decimal("3.0")),
}
# customers whose story is told in the traps
TRAP_CUST = {"C001", "C002", "C003", "C004", "C005", "C006", "C007", "C008", "C009", "C030", "C040", "C041",
             "C042", "C043", "C044", "C060", "C061", "C062", "C080", "C081", "C085", "C090", "C091", "C100",
             "C101", "C110", "C130", "C131", "C140"}

INDUSTRY_NL = {"zorg": "Zorg en welzijn", "kinderopvang": "Kinderopvang", "retail": "Retail", "logistiek":
               "Transport en logistiek", "horeca": "Horeca en recreatie", "facilitair": "Facilitaire dienstverlening",
               "cultuur": "Cultuur, sport en evenementen"}
HUBSPOT_INDUSTRY = {"zorg": "HOSPITAL_HEALTH_CARE", "kinderopvang": "EDUCATION_MANAGEMENT", "retail": "RETAIL",
                    "logistiek": "LOGISTICS_AND_SUPPLY_CHAIN", "horeca": "HOSPITALITY",
                    "facilitair": "FACILITIES_SERVICES", "cultuur": "ENTERTAINMENT"}

NL_F = ["Anne", "Lieke", "Marieke", "Esther", "Ingrid", "Petra", "Linda", "Saskia", "Mirjam", "Wendy", "Joyce",
        "Ilse", "Kim", "Laura", "Eline", "Nicole", "Monique", "Yvonne", "Charlotte", "Fatima", "Samira", "Hanneke",
        "Inge", "Karin", "Marloes", "Renske", "Tessa", "Judith", "Annelies", "Miriam"]
NL_M = ["Jeroen", "Martijn", "Bas", "Erik", "Rob", "Mark", "Pieter", "Wouter", "Sander", "Niels", "Thomas", "Jan",
        "Hans", "Frank", "Arjen", "Ruud", "Koen", "Dennis", "Michiel", "Bart", "Mohammed", "Youssef", "Stefan",
        "Gert-Jan", "Jasper", "Joris", "Maarten", "Rik", "Vincent", "Hendrik"]
NL_LAST = ["de Jong", "Jansen", "van den Berg", "de Groot", "van Leeuwen", "Brouwer", "de Wit", "Dijkstra", "Smits",
           "de Graaf", "van der Meer", "Jacobs", "de Haan", "Vermeulen", "van den Heuvel", "van der Veen",
           "van den Broek", "de Bruijn", "van der Heijden", "Schouten", "van Beek", "Willems", "van Vliet",
           "van de Ven", "Maas", "Verhoeven", "Koster", "van der Wal", "Prins", "Blom", "Huisman", "Kramer",
           "Postma", "Timmermans", "Kuijpers", "Wijnands", "Bosch", "Molenaar", "Veenstra", "Wolters", "Hermans",
           "van Rijn", "Aydin", "El Amrani", "Kaya", "Bouzid", "Nijland", "Terpstra"]
BE_LAST = ["Peeters", "Janssens", "Maes", "Claes", "Wouters", "Goossens", "De Smet", "Willems", "Mertens",
           "Vermeiren", "Lambert", "Dubois", "Lemaire", "Dupont"]
BE_F = ["An", "Els", "Katrien", "Sofie", "Lien", "Nathalie", "Isabelle", "Marie"]
BE_M = ["Tom", "Pieter", "Koen", "Jan", "Wim", "Bert", "Olivier", "Luc", "François"]

ROLE_NL = {"sig": ["Bestuurder", "Directeur", "Algemeen directeur", "Raad van Bestuur"],
           "fin": ["Manager Financiën", "Hoofd Financiële Administratie", "Controller", "Crediteurenadministratie"],
           "adm": ["Teamleider Planning", "Applicatiebeheerder", "Manager Bedrijfsvoering", "Coördinator Roosterzaken",
                   "HR-manager"]}
ROLE_EN = {"sig": ["Managing Director", "CEO", "Directeur général", "Administrateur délégué"],
           "fin": ["Finance Manager", "Head of Accounting", "Controller", "Accounts Payable"],
           "adm": ["Workforce Planning Lead", "HR Manager", "Operations Manager", "Application Manager"]}
ROLE_DE = {"sig": ["Geschäftsführer", "Geschäftsführerin", "Managing Director"],
           "fin": ["Leitung Finanzen", "Buchhaltung", "Head of Finance", "Controlling"],
           "adm": ["Leitung Personaleinsatzplanung", "HR Manager", "Pflegedienstleitung", "IT-Administration"]}


def slug(s):
    s = s.lower().replace("&", "en").replace("'", "").replace("ü", "ue").replace("ö", "oe").replace("ä", "ae")
    s = s.replace("ß", "ss")
    tr = str.maketrans("äöüßéèêëïîôûçàáó", "aouseeeeiioucaao")
    s = s.translate(tr)
    return "".join(ch for ch in s if ch.isalnum())


def person(r, country):
    if country in ("NL",):
        f = r.choice(NL_F + NL_M)
        return f, r.choice(NL_LAST)
    if country == "BE":
        return r.choice(BE_F + BE_M), r.choice(BE_LAST)
    f = r.choice(DE_FIRST_F + DE_FIRST_M)
    return f, r.choice(DE_LAST)


def email_local(first, last, style):
    l = slug(last.replace("van der ", "vd").replace("van den ", "vd").replace("van ", "van").replace("de ", "de"))
    f = slug(first)
    return {0: f"{f}.{l}", 1: f"{f[0]}.{l}", 2: f"{f[0]}{l}", 3: f"{f}"}[style]


CUSTOMERS = {}
CONTACTS = []
for code, trade, legal, ind, cc, city in CUST:
    r = R("cust", code)
    k = K.get(code, {})
    since = k.get("since")
    if not since:
        # growth curve: more recent customers are more frequent; nobody new in the documented period unless hand-set
        y = r.choices([2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026], [3, 5, 8, 11, 14, 17, 18, 4])[0]
        m = r.randint(1, 12) if y < 2026 else r.randint(1, 4)
        since = D(y, m, 1)
        if y == 2019 and m < 3:
            since = D(2019, 3 + r.randint(0, 8), 1)
    size_users = {"zorg": (980, 0.55), "kinderopvang": (340, 0.5), "retail": (820, 0.6), "logistiek": (760, 0.55),
                  "horeca": (380, 0.5), "facilitair": (1050, 0.55), "cultuur": (300, 0.45)}[ind]
    users = k.get("users") or max(150, min(4200, int(r.lognormvariate(0, size_users[1]) * size_users[0] / 10) * 10))
    plan = k.get("plan") or ("Enterprise" if users > 1400 and r.random() < 0.7 else
                             "Essentials" if users < 300 and r.random() < 0.6 else
                             r.choices(["Essentials", "Professional", "Enterprise"], [15, 65, 20])[0])
    addons = k.get("addons")
    if addons is None:
        addons = [a for a, p in [("Urenregistratie", 0.5), ("Verlofbeheer", 0.4), ("Salariskoppeling", 0.3),
                                 ("Premium Support", 0.25 if plan == "Enterprise" else 0.05)] if r.random() < p]
    interval = k.get("interval") or (12 if users >= 700 and r.random() < 0.75 else
                                     r.choices([12, 3, 1], [45, 30, 25])[0])
    pay = k.get("pay") or ("transfer" if interval == 12 and r.random() < 0.7 else
                           "card" if users < 300 and r.random() < 0.35 else "sepa")
    term = k.get("term") or r.choice([12, 12, 24, 36])
    disc = k.get("disc") if "disc" in k else r.choice([0, 0, 0, 5, 5, 8, 10, 12] if users > 600 else [0, 0, 0, 5])
    lang = "nl" if cc == "NL" or (cc == "BE" and city not in ("Brussel", "Liège", "Namur")) else "en"
    dom_country = {"NL": "nl", "BE": "be", "DE": "de", "AT": "at"}[cc]
    domain = slug(trade.replace("Stichting ", ""))[:24] + "." + dom_country
    if code == "C006":
        domain = "gooienvecht.nl"
    pcode = (PC.get(city, "35") + "".join(str(r.randint(0, 9)) for _ in range(4 - len(PC.get(city, "35"))))
             + " " + r.choice("ABCDEGHJKLMNPRSTVWXZ") + r.choice("ABCDEGHJKLMNPRSTVWXZ")) if cc == "NL" else PC_FIX[city]
    street = {"NL": STREETS_NL, "BE": STREETS_BE, "DE": STREETS_DE, "AT": STREETS_AT}[cc]
    street = r.choice(street) + " " + str(r.randint(1, 240)) + (r.choice(["", "", "", "-A", " B"]) if cc == "NL" else "")
    vat = {"NL": nl_vat, "BE": be_vat, "DE": de_vat, "AT": at_uid}[cc](r)
    bank_iban = {"NL": lambda: nl_iban(r, r.choice(["HHBA", "ZDBK", "NOVB", "DMST", "VLKB"])), "BE": lambda: be_iban(r),
                 "DE": lambda: iban_de(r), "AT": lambda: at_iban(r)}[cc]()
    behaviour = k.get("pay_behaviour") or r.choices(["ontime", "slow", "late"], [60, 30, 10])[0]
    c = dict(code=code, hubspot_name=trade, legal_name=legal, industry=ind, country=cc, city=city, postcode=pcode,
             street=street, language=lang, domain=domain, vat_id=vat,
             company_reg=(kvk(r) if cc == "NL" else vat[2:] if cc == "BE" else
                          f"HRB {r.randint(1000, 39999)}" if cc == "DE" else f"FN {r.randint(100000, 599999)}{r.choice('abdfgkmp')}"),
             iban=bank_iban, since=since, term=term, plan=plan, users=users, addons=addons, interval=interval,
             pay=pay, disc=Decimal(disc), msa=msa_for(since), owner=k.get("owner") or r.choice(AES[:3] if cc != "DE" else ["tx08"]),
             csm=k.get("csm") or r.choice(CSMS), behaviour=behaviour, churn=k.get("churn"), group=k.get("group"),
             cap=k.get("cap"), employees=int(users * r.uniform(1.05, 1.4) / 10) * 10)
    if cc in ("DE", "AT") and not k.get("owner"):
        c["owner"] = "tx08"
    CUSTOMERS[code] = c
    # contacts: signatory, finance, application admin (+1 extra for larger customers)
    roles = ["sig", "fin", "adm"] + (["adm"] if users > 900 else [])
    for j, role in enumerate(roles):
        rr = R("contact", code, j)
        first, last = person(rr, cc)
        style = rr.randint(0, 2)
        local = email_local(first, last, style)
        if role == "fin" and rr.random() < 0.45:
            local = rr.choice(["facturen", "crediteuren", "finance", "administratie", "invoices"] if lang == "nl" else
                              ["invoices", "accounting", "finance", "ap"])
        title = rr.choice((ROLE_NL if lang == "nl" else ROLE_DE if cc in ("DE", "AT") else ROLE_EN)[role])
        if cc in ("DE", "AT") and role == "sig" and title.startswith("Geschäftsführer"):
            title = "Geschäftsführerin" if first in DE_FIRST_F else "Geschäftsführer"
        CONTACTS.append(dict(id=f"{code}-P{j + 1}", customer=code, first_name=first, last_name=last, role=role,
                             title=title, email=f"{local}@{domain}", phone=None, language=lang))

# names in each system (the matching gap): Stripe (who sales typed in at checkout), Exact (debtor, by the bookkeeper)
for code, c in CUSTOMERS.items():
    r = R("names", code)
    legal = c["legal_name"]
    style = r.random()
    if style < 0.45:
        stripe_name = legal
    elif style < 0.75:
        stripe_name = c["hubspot_name"]
    else:
        stripe_name = legal.replace(" B.V.", " BV").replace("Stichting ", "Stg. ")
    exact = legal
    if legal.startswith("Stichting "):
        exact = legal[len("Stichting "):] + " (Stichting)" if r.random() < 0.5 else legal
    elif legal.endswith(" B.V.") and r.random() < 0.4:
        exact = legal.replace(" B.V.", " BV")
    c["stripe_name"] = stripe_name
    c["exact_name"] = exact
# hand-set names
CUSTOMERS["C045"]["stripe_name"] = "BZ Retail Holding B.V."
CUSTOMERS["C045"]["exact_name"] = "B.Z. Retail Holding BV"
CUSTOMERS["C006"]["former_name"] = "Stichting Zorgcentra Gooiland"
CUSTOMERS["C006"]["renamed_on"] = D(2026, 3, 1)
CUSTOMERS["C006"]["exact_name"] = "Zorgcoöperatie Gooi & Vecht U.A."
CUSTOMERS["C060"]["stripe_name"] = "Waalhaven Logistics B.V."
CUSTOMERS["C060"]["stripe_name_2"] = "Logistiek Centrum Waalhaven"
CUSTOMERS["C001"]["stripe_name"] = "Stichting Zorggroep Eemhorst"
CUSTOMERS["C001"]["exact_name"] = "Zorggroep Eemhorst (Stichting)"
CUSTOMERS["C061"]["exact_name"] = "Kuipers & Zn. Transportbedrijf B.V."
for g in ("C007", "C008", "C009"):
    CUSTOMERS[g]["stripe_name"] = "Zorgadministratie Utrechtse Heuvelrug B.V."
    CUSTOMERS[g]["exact_name"] = "Zorgadministratie Utrechtse Heuvelrug B.V."
SSC = {"legal_name": "Zorgadministratie Utrechtse Heuvelrug B.V.", "street": "Hoofdstraat 88", "postcode": "3972 LC",
       "city": "Driebergen-Rijsenburg", "vat_id": nl_vat(R("ssc")), "kvk": kvk(R("ssc", 2)),
       "email": "facturen@zaheuvelrug.nl", "iban": nl_iban(R("ssc", 3), "ZDBK")}

# ---------------------------------------------------------------- Stripe customers, HubSpot ids, Exact debtor codes
for code, c in sorted(CUSTOMERS.items(), key=lambda x: (x[1]["since"], x[0])):
    created = c["since"] - TD(days=R("cr", code).randint(6, 25))
    c["created"] = created
    _ra = R("anchor", code)
    c["anchor"] = (_ra.randint(0, 22), _ra.randint(0, 59), _ra.randint(0, 59))   # time of day (UTC) of the billing anchor
    c["stripe_customer"] = sid("cus", created, code, long=False)
    c["invoice_prefix"] = _rand_prefix("pref", code)
    c["hubspot_id"] = str(5000000000 + R("hs", code).randint(10**8, 9 * 10**8 + (created - D(2019, 1, 1)).days))
    c["stripe_email"] = next(x["email"] for x in CONTACTS if x["customer"] == code and x["role"] == "fin")
# the Heuvelrug group is one Stripe customer (the shared service centre) with three subscriptions
for g in ("C008", "C009"):
    CUSTOMERS[g]["stripe_customer"] = CUSTOMERS["C007"]["stripe_customer"]
    CUSTOMERS[g]["invoice_prefix"] = CUSTOMERS["C007"]["invoice_prefix"]
for g in ("C007", "C008", "C009"):
    CUSTOMERS[g]["stripe_email"] = SSC["email"]
# Waalhaven: second Stripe customer created by sales in March 2026 for the renewal with upsell
CUSTOMERS["C060"]["stripe_customer_2"] = sid("cus", D(2026, 3, 24), "C060-2", long=False)
CUSTOMERS["C060"]["invoice_prefix_2"] = _rand_prefix("pref", "C060-2")
CUSTOMERS["C060"]["stripe_email_2"] = "finance@waalhavenlogistics.nl"

EXACT_DEBTOR = {}     # stripe customer id -> exact code
_next_debtor = [20001]


def debtor_for(stripe_id):
    if stripe_id not in EXACT_DEBTOR:
        EXACT_DEBTOR[stripe_id] = str(_next_debtor[0])
        _next_debtor[0] += 1 + (1 if R("dgap", stripe_id).random() < 0.15 else 0)
    return EXACT_DEBTOR[stripe_id]


# ---------------------------------------------------------------- contracts and the subscription book
CONTRACTS = []      # SA / OF / DPA / amendments (documents in DocuSign)
CHANGES = defaultdict(list)    # code -> [(date, kind, dict)]
PRICE_STEPS = []    # one row per customer and anniversary (indexation and true-ups)
FACTS = []          # trap facts (hechos)


def fact(fid, code, date, kind, what, where, correct, naive, amount=None):
    FACTS.append(dict(id=fid, customer=code, date=date, kind=kind, what=what, evidence=where, correct=correct,
                      naive=naive, amount=amount))


_of_seq = defaultdict(int)


def of_number(d):
    _of_seq[d.year] += 1
    return f"OF-{d.year}-{_of_seq[d.year]:03d}"


def items_at_start(c):
    y = c["since"].year
    sign_users = c["users"]
    plan_list = list_price(c["plan"], y, sign_users)
    unit = q2(plan_list * (1 - c["disc"] / 100))
    it = {c["plan"]: {"qty": sign_users, "unit": unit, "list": plan_list}}
    for a in c["addons"]:
        it[a] = {"qty": sign_users if a in ADDON_USER else 1, "unit": list_price(a, y), "list": list_price(a, y)}
    return it


def monthly(items):
    return sum((v["qty"] * v["unit"] for v in items.values()), ZERO)


def items_txt(it):
    return "|".join(f"{k}:{v['qty']}:{v['unit']}" for k, v in it.items())


def copy_items(it):
    return {k: dict(v) for k, v in it.items()}


# per-customer hand-written events: (date, kind, params)
#   upsell: contract change mid-term (Order Form), proration in Stripe unless 'stripe': False
#   renewal_of: negotiated renewal with new Order Form at an anniversary
EVENTS = {
    "C001": [(D(2026, 9, 1), "renewal_of", dict(signed=D(2026, 8, 27), term=24, users=1900, extra_disc=5,
                                                 fixed_months=24, stripe=False))],
    "C003": [(D(2026, 8, 1), "upsell", dict(signed=D(2026, 7, 14), users=1250, add=["Urenregistratie"],
                                             stripe=False))],
    "C044": [(D(2026, 9, 15), "upsell", dict(signed=D(2026, 9, 11), users=640, add=[]))],
    "C060": [(D(2026, 4, 1), "renewal_of", dict(signed=D(2026, 3, 20), term=12, users=1010, extra_disc=0,
                                                 fixed_months=0, add=["Verlofbeheer"], dup=True))],
    "C006": [(D(2025, 11, 1), "upsell", dict(signed=D(2025, 10, 22), users=1450, add=["Verlofbeheer"]))],
    "C091": [(D(2025, 6, 1), "upsell", dict(signed=D(2025, 5, 20), users=880, add=["Premium Support"]))],
}
# a handful of ordinary upsells and negotiated renewals among the other customers (2025-2026)
_pool = sorted(c for c in CUSTOMERS if c not in TRAP_CUST and not CUSTOMERS[c].get("churn")
               and CUSTOMERS[c]["since"] < D(2025, 1, 1))
_ups = random.Random(SEED + 7).sample(_pool, 14)
for i, code in enumerate(_ups):
    c = CUSTOMERS[code]
    r = R("ups", code)
    if i < 8:
        # mid-term upsell: more users and/or a module, on the 1st or 15th of a month
        y, m = [(2025, 3), (2025, 6), (2025, 9), (2025, 11), (2026, 2), (2026, 6), (2026, 8), (2026, 10)][i]
        day = r.choice([1, 15])
        d0 = D(y, m, day)
        if (d0 - c["since"]).days < 60:
            continue
        add = [a for a in ["Urenregistratie", "Verlofbeheer", "Salariskoppeling"] if a not in c["addons"]][:1]
        EVENTS.setdefault(code, []).append((d0, "upsell", dict(signed=d0 - TD(days=r.randint(5, 14)),
                                                               users=int(c["users"] * r.uniform(1.1, 1.35) / 10) * 10,
                                                               add=add if r.random() < 0.6 else [])))
    else:
        # negotiated multi-year renewal at the next anniversary in 2025-11 .. 2026-11
        ann = [add_m(c["since"], 12 * j) for j in range(1, 10)]
        ann = [a for a in ann if D(2025, 6, 1) <= a <= D(2026, 11, 1)
               and (a - c["since"]).days // 365 * 12 >= c["term"]]
        if not ann:
            continue
        a = ann[-1]
        EVENTS.setdefault(code, []).append((a, "renewal_of", dict(signed=a - TD(days=r.randint(12, 40)), term=24,
                                                                  users=None, extra_disc=r.choice([2, 3, 4]),
                                                                  fixed_months=24)))

INDEX_SKIPPED = {("C002", D(2026, 7, 1)), ("C041", D(2026, 9, 1)), ("C130", D(2026, 10, 1)), ("C090", D(2026, 11, 1))}
INDEX_FIXED_BUT_APPLIED = {("C100", D(2026, 10, 1))}
INDEX_UNCAPPED = {("C140", D(2026, 6, 1))}

SUBS = {}           # subscription id -> dict
INVOICES = []
LINES = []


def term_end(c, anniv):
    """True if the contract term ends the day before this anniversary (a renewal), given initial term then 12m."""
    months_from = (anniv.year - c["since"].year) * 12 + anniv.month - c["since"].month
    return months_from >= c["term"] and (months_from - c["term"]) % 12 == 0


def stripe_coupon(code, pstart):
    if code == "C040":
        return ("Introductiekorting 20%", Decimal(20), "forever")
    if code == "C101" and D(2026, 7, 1) <= pstart <= D(2026, 8, 1):
        return ("Compensatie storing juni 2026", Decimal(100), "repeating, 2 months")
    return None


def expected_coupon(code, pstart):
    if code == "C040" and pstart < D(2026, 6, 1):
        return Decimal(20)
    if code == "C101" and D(2026, 7, 1) <= pstart <= D(2026, 8, 1):
        return Decimal(100)
    return None


def tax_rate(c, when):
    if c["country"] == "NL":
        return VAT_NL
    if c["code"] == "C110" and when < D(2026, 9, 4):
        return VAT_NL     # Stripe customer without a VAT id until 4 Sep 2026
    return ZERO


def expected_tax(c):
    return VAT_NL if c["country"] == "NL" else ZERO


# --- simulate each customer
INV_SEQ = defaultdict(int)   # invoice prefix -> last number


def new_invoice(c, cus, prefix, created, kind, pstart, pend, lines, sub_id, coupon=None, exp_lines=None,
                exp_coupon=None, note=None, tax=None, exp_tax=None):
    INV_SEQ[prefix] += 1
    num = f"{prefix}-{INV_SEQ[prefix]:04d}"
    tax = tax_rate(c, created) if tax is None else tax
    exp_tax = expected_tax(c) if exp_tax is None else exp_tax
    sub = sum((l["amount"] for l in lines), ZERO)
    disc = q2(sub * coupon[1] / 100) if coupon else ZERO
    net = sub - disc
    vat = q2(net * tax)
    esub = sum((l["amount"] for l in (exp_lines if exp_lines is not None else lines)), ZERO)
    edisc = q2(esub * exp_coupon / 100) if exp_coupon else ZERO
    enet = esub - edisc
    evat = q2(enet * exp_tax)
    inv = dict(id=sid("in", created, num), number=num, customer=c["code"], stripe_customer=cus, subscription=sub_id,
               created=created, period_start=pstart, period_end=pend, billing_reason=kind, subtotal=sub,
               discount=disc, coupon=coupon[0] if coupon else None, net=net, tax_rate=tax, tax=vat, total=net + vat,
               expected_net=enet, expected_tax=evat, expected_total=enet + evat, diff_total=(net + vat) - (enet + evat),
               collection=("send_invoice" if c["pay"] == "transfer" else "charge_automatically"),
               pay_method=c["pay"], due=None, status=None, paid_at=None, amount_paid=ZERO, note=note, trap=None)
    inv["due"] = created + TD(days=30) if inv["collection"] == "send_invoice" else created
    inv["time"] = "%02d:%02d:%02d" % c["anchor"]
    INVOICES.append(inv)
    for i, l in enumerate(lines):
        LINES.append(dict(invoice=inv["id"], number=num, line=i + 1, **l))
    return inv


def item_lines(items, months_n, pstart, pend, lang):
    out = []
    for name, v in items.items():
        amt = q2(v["qty"] * v["unit"] * months_n)
        out.append(dict(product=name, description=f"Tulpwerk {name}" if name in PLAN_PRICE else name,
                        qty=v["qty"], unit_amount=q2(v["unit"] * months_n) if name not in PLAN_PRICE and v["qty"] == 1
                        else v["unit"], unit_basis="per month" if months_n == 1 else f"x {months_n} months",
                        amount=amt, period_start=pstart, period_end=pend, proration=False))
    return out


for code, c in sorted(CUSTOMERS.items()):
    k_events = sorted(EVENTS.get(code, []), key=lambda e: e[0])
    con = items_at_start(c)          # contract (what should be billed)
    stp = copy_items(con)            # what Stripe bills
    if code == "C030":               # Order Form discount 12% never put on the Stripe price
        stp[c["plan"]]["unit"] = c and con[c["plan"]]["list"]
    fixed_until = None
    if code == "C100":
        fixed_until = add_m(c["since"], 36)
    if code == "C042":
        fixed_until = add_m(c["since"], 24)     # ramp instead of indexation
    sub_id = sid("sub", c["created"] + TD(days=5), code)
    sub2 = None
    cus = c["stripe_customer"]
    prefix = c["invoice_prefix"]
    SUBS[sub_id] = dict(id=sub_id, customer=code, stripe_customer=cus, created=c["since"] - TD(days=2),
                        start=c["since"], interval=c["interval"], status="active", canceled_at=None,
                        cancel_at_period_end=False, ended_at=None, collection=("send_invoice" if c["pay"] == "transfer"
                                                                              else "charge_automatically"),
                        items=None, coupon=None, note=None)
    # signing documents: initial envelope (SA + OF + DPA)
    sign = {"C131": D(2026, 7, 15), "C062": D(2026, 8, 19)}.get(code) or c["since"] - TD(days=R("sign", code).randint(8, 30))
    of0 = of_number(sign)
    CONTRACTS.append(dict(id=of0, customer=code, kind="initial", signed=sign, start=c["since"], term=c["term"],
                          msa=c["msa"], plan=c["plan"], users=c["users"], unit_price=con[c["plan"]]["unit"],
                          list_price=con[c["plan"]]["list"], discount_pct=c["disc"],
                          addons="|".join(c["addons"]), monthly=monthly(con), interval=c["interval"], pay=c["pay"],
                          implementation=(Decimal(12000) if code == "C062" else impl_fee(c["users"]))
                          if c["since"] >= D(2020, 1, 1) else ZERO,
                          index=MSA[c["msa"]]["index"], cap=c["cap"] or MSA[c["msa"]]["cap"],
                          notice_m=MSA[c["msa"]]["notice_m"], fixed_until=fixed_until,
                          special=None, dpa=(code != "C131"), language=c["language"], items=items_txt(con)))
    if code == "C042":
        CONTRACTS[-1]["special"] = "ramp: year 1 EUR 5.80, year 2 EUR 6.40 per user per month; no indexation during the initial term"
        con[c["plan"]]["unit"] = stp[c["plan"]]["unit"] = Decimal("5.80")
        CONTRACTS[-1]["unit_price"] = Decimal("5.80")
        CONTRACTS[-1]["items"] = items_txt(con)
    if code == "C100":
        CONTRACTS[-1]["special"] = "price fixed for the initial term of 36 months (no indexation until 1 Oct 2027)"
    if code == "C040":
        CONTRACTS[-1]["special"] = "20% introductory discount in the first contract year only"
    if code == "C140":
        CONTRACTS[-1]["special"] = "indexation capped at 3.0% a year"
    if code == "C030":
        CONTRACTS[-1]["special"] = "12% discount for the 36-month commitment (unit price 5.39 instead of list 6.12)"
    if code == "C062":
        CONTRACTS[-1]["special"] = "8% discount; one-off implementation EUR 12,000.00"
    initial_of = CONTRACTS[-1]
    end = c["churn"] or D(2026, 11, 30)
    state_hist = []
    pstart = c["since"]
    anniv_done = set()
    ev_i = 0
    first = True
    while pstart <= min(end, D(2026, 11, 30)):
        # anniversaries falling on this period start
        months_from = (pstart.year - c["since"].year) * 12 + pstart.month - c["since"].month
        if months_from > 0 and months_from % 12 == 0 and pstart not in anniv_done:
            anniv_done.add(pstart)
            renewal = term_end(c, pstart)
            ev = [e for e in k_events if e[0] == pstart and e[1] == "renewal_of"]
            ser = initial_of["index"]
            idx = index_for(ser, pstart)
            cap = c["cap"] or MSA[c["msa"]]["cap"]
            applied = idx if cap is None else min(idx, cap)
            if fixed_until and pstart < fixed_until:
                applied_con = ZERO
            else:
                applied_con = applied
            # users true-up at the anniversary (contract clause: recount of active users), drawn per customer/year
            rr = R("trueup", code, pstart)
            f_users = 1.0 if code in TRAP_CUST else rr.choices([1.0, rr.uniform(1.04, 1.2), rr.uniform(0.9, 0.97)],
                                                               [62, 30, 8])[0]
            new_users = int(con[c["plan"]]["qty"] * f_users / 10) * 10 if f_users != 1.0 else con[c["plan"]]["qty"]
            before_con, before_stp = copy_items(con), copy_items(stp)
            for name in con:
                con[name]["unit"] = q2(con[name]["unit"] * (1 + applied_con / 100))
            # Stripe: finance updates prices from the indexation sheet
            if (code, pstart) in INDEX_SKIPPED:
                stp_rate = ZERO
            elif (code, pstart) in INDEX_FIXED_BUT_APPLIED:
                stp_rate = idx
            elif (code, pstart) in INDEX_UNCAPPED:
                stp_rate = idx
            else:
                stp_rate = applied_con
            for name in stp:
                stp[name]["unit"] = q2(stp[name]["unit"] * (1 + stp_rate / 100))
            if code == "C042" and pstart == add_m(c["since"], 12):
                con[c["plan"]]["unit"] = Decimal("6.40")       # ramp year 2; Stripe stays at 5.80
            for it in (con, stp):
                for name in it:
                    if name in PLAN_PRICE or name in ADDON_USER:
                        it[name]["qty"] = new_users
            if ev:
                _, _, p = ev[0]
                rof = of_number(p["signed"])
                if p.get("users"):
                    for it in (con, stp):
                        for name in it:
                            if name in PLAN_PRICE or name in ADDON_USER:
                                it[name]["qty"] = p["users"]
                for a in p.get("add", []):
                    for it in (con, stp):
                        it[a] = {"qty": con[c["plan"]]["qty"], "unit": list_price(a, pstart.year),
                                 "list": list_price(a, pstart.year)}
                if p.get("extra_disc"):
                    for it in (con, stp):
                        for name in it:
                            it[name]["unit"] = q2(it[name]["unit"] * (1 - Decimal(p["extra_disc"]) / 100))
                if p.get("fixed_months"):
                    fixed_until = add_m(pstart, p["fixed_months"])
                c["term_renewed"] = (pstart, p["term"])
                CONTRACTS.append(dict(id=rof, customer=code, kind="renewal", signed=p["signed"], start=pstart,
                                      term=p["term"], msa=c["msa"], plan=c["plan"], users=con[c["plan"]]["qty"],
                                      unit_price=con[c["plan"]]["unit"], list_price=list_price(c["plan"], pstart.year,
                                                                                            con[c["plan"]]["qty"]),
                                      discount_pct=Decimal(p.get("extra_disc") or 0), addons="|".join(
                                          a for a in con if a != c["plan"]), monthly=monthly(con),
                                      interval=c["interval"], pay=c["pay"], implementation=ZERO,
                                      index=initial_of["index"], cap=c["cap"] or MSA[c["msa"]]["cap"],
                                      notice_m=MSA[c["msa"]]["notice_m"], fixed_until=fixed_until,
                                      special=("price fixed for %d months" % p["fixed_months"]) if p.get("fixed_months")
                                      else None, dpa=False, language=c["language"], items=items_txt(con)))
                if p.get("dup"):
                    # Waalhaven: the renewal was set up on a NEW Stripe customer and subscription; the old one kept running
                    sub2 = sid("sub", D(2026, 3, 24), code, "dup")
                    SUBS[sub2] = dict(id=sub2, customer=code, stripe_customer=c["stripe_customer_2"],
                                      created=D(2026, 3, 24), start=pstart, interval=c["interval"], status="active",
                                      canceled_at=None, cancel_at_period_end=False, ended_at=None,
                                      collection="charge_automatically", items=None, coupon=None,
                                      note="created by sales for the 2026 renewal; duplicate customer")
            PRICE_STEPS.append(dict(customer=code, anniversary=pstart, renewal=renewal, index_series=ser,
                                    index_month=add_m(pstart, -2).strftime("%Y-%m"), index_pct=idx, cap=cap,
                                    fixed_until=fixed_until, applied_contract_pct=applied_con,
                                    applied_stripe_pct=stp_rate, users_before=before_con[c["plan"]]["qty"],
                                    users_after=con[c["plan"]]["qty"],
                                    unit_before=before_con[c["plan"]]["unit"], unit_contract=con[c["plan"]]["unit"],
                                    unit_stripe=stp[c["plan"]]["unit"],
                                    monthly_contract=monthly(con), monthly_stripe=monthly(stp),
                                    negotiated=bool(ev), trap=("index not applied" if (code, pstart) in INDEX_SKIPPED else
                                                               "index applied on a fixed price" if (code, pstart) in INDEX_FIXED_BUT_APPLIED else
                                                               "cap ignored" if (code, pstart) in INDEX_UNCAPPED else
                                                               "ramp step not applied" if code == "C042" and pstart == add_m(c["since"], 12) else None)))
        n = c["interval"]
        pend = add_m(pstart, n)
        # mid-period changes (upsells) inside [pstart, pend)
        for (d0, kind, p) in k_events:
            if kind != "upsell" or not (pstart <= d0 < pend):
                continue
            uof = of_number(p["signed"])
            old_con, old_stp = copy_items(con), copy_items(stp)
            cur = con[c["plan"]]["qty"]
            if p["users"] <= cur:
                p = dict(p, users=int(cur * 1.15 / 10) * 10)
            p = dict(p, add=[a for a in p.get("add", []) if a not in con])
            for it in (con,) + ((stp,) if p.get("stripe", True) else ()):
                for name in it:
                    if name in PLAN_PRICE or name in ADDON_USER:
                        it[name]["qty"] = p["users"]
                for a in p.get("add", []):
                    it[a] = {"qty": p["users"] if a in ADDON_USER else 1, "unit": list_price(a, d0.year),
                             "list": list_price(a, d0.year)}
            CONTRACTS.append(dict(id=uof, customer=code, kind="upsell", signed=p["signed"], start=d0,
                                  term=None, msa=c["msa"], plan=c["plan"], users=p["users"],
                                  unit_price=con[c["plan"]]["unit"], list_price=None, discount_pct=ZERO,
                                  addons="|".join(p.get("add", [])), monthly=monthly(con) - monthly(old_con),
                                  interval=c["interval"], pay=c["pay"], implementation=ZERO, index=initial_of["index"],
                                  cap=None, notice_m=None, fixed_until=None,
                                  special="co-terminous with the current term", dpa=False, language=c["language"],
                                  items=items_txt(con)))
            if d0 > pstart:
                frac = Decimal((pend - d0).days) / Decimal((pend - pstart).days)
                exp_l, st_l = [], []
                for old, new, target in ((old_con, con, exp_l), (old_stp, stp, st_l)):
                    for name in sorted(set(old) | set(new)):
                        o, nw = old.get(name), new.get(name)
                        if o == nw:
                            continue
                        if o:
                            target.append(dict(product=name, description=f"Unused time on {o['qty']} × {name} after {d0}",
                                               qty=o["qty"], unit_amount=o["unit"], unit_basis="proration",
                                               amount=-q2(o["qty"] * o["unit"] * n * frac), period_start=d0,
                                               period_end=pend, proration=True))
                        if nw:
                            target.append(dict(product=name, description=f"Remaining time on {nw['qty']} × {name} after {d0}",
                                               qty=nw["qty"], unit_amount=nw["unit"], unit_basis="proration",
                                               amount=q2(nw["qty"] * nw["unit"] * n * frac), period_start=d0,
                                               period_end=pend, proration=True))
                if st_l and d0 >= D(2024, 6, 1):
                    new_invoice(c, cus, prefix, d0, "subscription_update", d0, pend, st_l, sub_id,
                                exp_lines=exp_l)
                elif exp_l and d0 >= D(2024, 6, 1):
                    # the upsell never reached Stripe: what should have been invoiced is kept in the facts
                    c["missing_proration"] = sum((x["amount"] for x in exp_l), ZERO)
        if pstart >= D(2024, 6, 1) or True:
            lines = item_lines(stp, n, pstart, pend, c["language"])
            exp_lines = item_lines(con, n, pstart, pend, c["language"])
            kind = "subscription_create" if first else "subscription_cycle"
            # implementation fee on the first invoice of customers signed from 2025
            if first and c["since"] >= D(2025, 1, 1):
                imp = dict(product="Implementatie", description="Implementatie en onboarding (eenmalig)" if
                           c["language"] == "nl" else "Implementation and onboarding (one-off)", qty=1,
                           unit_amount=impl_fee(c["users"]) if code != "C062" else Decimal(12000),
                           unit_basis="one-off", amount=impl_fee(c["users"]) if code != "C062" else Decimal(12000),
                           period_start=pstart, period_end=pstart, proration=False)
                lines.append(imp)
                exp_lines.append(dict(imp))
            cp = stripe_coupon(code, pstart)
            ecp = expected_coupon(code, pstart)
            # cases where Stripe did not bill a period it should have, or billed one it should not have
            skip_stripe = (code == "C001" and pstart >= D(2026, 9, 1))
            if code == "C062" and first:
                exp_lines = [x for x in exp_lines]     # implementation is due once (the manual invoice); see below
            if not skip_stripe:
                inv = new_invoice(c, cus, prefix, pstart, kind, pstart, pend, lines, sub_id, coupon=cp,
                                  exp_lines=exp_lines, exp_coupon=ecp)
                if code == "C080" and pstart >= D(2026, 9, 1):
                    inv["expected_net"] = inv["expected_tax"] = inv["expected_total"] = ZERO
                    inv["diff_total"] = inv["total"]
                    inv["trap"] = "T06"
                if code == "C062" and first:
                    # implementation fee is on this invoice AND on the manual invoice of 25 Aug: the second one is extra
                    inv["trap"] = "T14"
            # Waalhaven duplicate: the new subscription on the second customer bills the same period
            if sub2 and pstart >= D(2026, 4, 1):
                inv2 = new_invoice(c, c["stripe_customer_2"], c["invoice_prefix_2"], pstart + TD(hours=0),
                                   "subscription_create" if pstart == D(2026, 4, 1) else "subscription_cycle",
                                   pstart, pend, item_lines(stp, n, pstart, pend, c["language"]), sub2,
                                   exp_lines=item_lines(con, n, pstart, pend, c["language"]))
                inv2["note"] = "subscription of the second Stripe customer"
                # the OLD subscription (first customer) is the duplicate: expected zero from April 2026
                if not skip_stripe:
                    inv["expected_net"] = inv["expected_tax"] = inv["expected_total"] = ZERO
                    inv["diff_total"] = inv["total"]
                    inv["trap"] = "T03"
            if sub2 and pstart >= D(2026, 4, 1) and pstart >= D(2026, 10, 1):
                pass
        state_hist.append((pstart, copy_items(con), copy_items(stp)))
        first = False
        pstart = pend
        if code == "C060" and sub2 and pstart >= D(2026, 10, 1):
            # old subscription cancelled on 21 Sep 2026: from October only the second customer is billed
            while pstart <= D(2026, 11, 30):
                n = c["interval"]
                pend = add_m(pstart, n)
                inv2 = new_invoice(c, c["stripe_customer_2"], c["invoice_prefix_2"], pstart, "subscription_cycle",
                                   pstart, pend, item_lines(stp, n, pstart, pend, c["language"]), sub2,
                                   exp_lines=item_lines(con, n, pstart, pend, c["language"]))
                pstart = pend
            break
        if code == "C081" and pstart > D(2026, 10, 15):
            break
    c["state_hist"] = state_hist
    c["final_contract"] = copy_items(con)
    c["final_stripe"] = copy_items(stp)
    SUBS[sub_id]["items"] = copy_items(stp)
    if sub2:
        SUBS[sub2]["items"] = copy_items(stp)

# manual one-off invoice for DC Moerdijk-Zuid's implementation (created by Daan before the subscription started)
_c62 = CUSTOMERS["C062"]
_m = new_invoice(_c62, _c62["stripe_customer"], _c62["invoice_prefix"], D(2026, 8, 25), "manual", D(2026, 8, 25),
                 D(2026, 8, 25), [dict(product="Implementatie", description="Implementatie en onboarding (eenmalig)",
                                       qty=1, unit_amount=Decimal(12000), unit_basis="one-off", amount=Decimal(12000),
                                       period_start=D(2026, 8, 25), period_end=D(2026, 8, 25), proration=False)], None)
# renumber C062: the manual invoice came first (0001), the subscription invoices after it
_c62inv = sorted([i for i in INVOICES if i["customer"] == "C062"], key=lambda i: (i["created"], i["billing_reason"] != "manual"))
for n_, i in enumerate(_c62inv, 1):
    old = i["number"]
    i["number"] = f"{_c62['invoice_prefix']}-{n_:04d}"
    for l in LINES:
        if l["invoice"] == i["id"]:
            l["number"] = i["number"]
# the implementation on the first subscription invoice is the duplicate
for i in INVOICES:
    if i["customer"] == "C062" and i["billing_reason"] == "subscription_create":
        dup = Decimal(12000)
        i["expected_net"] -= dup
        i["expected_tax"] = q2(i["expected_net"] * VAT_NL)
        i["expected_total"] = i["expected_net"] + i["expected_tax"]
        i["diff_total"] = i["total"] - i["expected_total"]
    if i["customer"] == "C062" and i["billing_reason"] == "manual":
        i["collection"] = "send_invoice"
        i["pay_method"] = "transfer"
        i["due"] = i["created"] + TD(days=14)
        i["note"] = "manual invoice created by Daan Smit (implementation)"

# Stripe: Eemhorst subscription set to cancel at period end (3 Jul 2026), ended 31 Aug 2026
SUBS_BY_CUST = defaultdict(list)
for s in SUBS.values():
    SUBS_BY_CUST[s["customer"]].append(s)
_e = SUBS_BY_CUST["C001"][0]
_e.update(status="canceled", cancel_at_period_end=True, canceled_at=D(2026, 7, 3), ended_at=D(2026, 9, 1),
          note="cancel_at_period_end set by Thijs de Boer on 3 Jul 2026 after the customer's e-mail of 1 Jul")
for code in ("C045", "C049", "C087", "C120"):
    s = SUBS_BY_CUST[code][0]
    ch = CUSTOMERS[code]["churn"]
    s.update(status="canceled", canceled_at=ch - TD(days=40), cancel_at_period_end=True, ended_at=ch + TD(days=1))
SUBS_BY_CUST["C081"][0].update(status="canceled", canceled_at=D(2026, 10, 15), ended_at=D(2026, 10, 15),
                              note="cancelled by finance after the bankruptcy (faillissement 6 Oct 2026)")
SUBS_BY_CUST["C060"][0].update(status="canceled", canceled_at=D(2026, 9, 21), ended_at=D(2026, 9, 21),
                              note="old subscription, cancelled after the customer's complaint of 18 Sep 2026")
for s in SUBS.values():
    if s["customer"] == "C101":
        s["coupon"] = "Compensatie storing juni 2026 (100%, 2 months)"
    if s["customer"] == "C040":
        s["coupon"] = "Introductiekorting 20% (forever)"

# drop invoices before 2025 from the tables but keep their numbering
INVOICES.sort(key=lambda i: (i["created"], i["number"]))
INV_BY_ID = {i["id"]: i for i in INVOICES}

# ---------------------------------------------------------------- payments (charges), dunning, refunds
CHARGES = []
REFUNDS = []
CREDIT_NOTES = []


def charge(inv, when, status, method, amount=None, failure=None, outcome=None, settle=None):
    c = CUSTOMERS[inv["customer"]]
    pref = "ch" if method == "card" else "py"
    amt = inv["total"] if amount is None else amount
    fee = ZERO
    if status == "succeeded":
        fee = (q2(amt * Decimal("0.015") + Decimal("0.25")) if method == "card" else
               Decimal("0.35") if method == "sepa" else Decimal("0.50"))
    ch = dict(id=sid(pref, when, inv["number"], len(CHARGES)), invoice=inv["id"], number=inv["number"],
              customer=inv["customer"], stripe_customer=inv["stripe_customer"], created=when,
              succeeded_at=settle if status == "succeeded" else None, amount=amt, fee=fee, method=method,
              status=status, failure_code=failure, failure_message=outcome, refunded=ZERO, payout=None,
              available_on=None,
              payment_intent=sid("pi", when, inv["number"]), card_brand=None, last4=None)
    rr = R("pm", c["code"], method)
    if method == "card":
        ch["card_brand"] = rr.choice(["visa", "mastercard", "visa", "amex"])
        ch["last4"] = f"{rr.randint(0, 9999):04d}"
    elif method == "sepa":
        ch["last4"] = c["iban"][-4:]
    CHARGES.append(ch)
    return ch


SEPA_FAIL = [("insufficient_funds", "Saldo ontoereikend (AM04)"), ("debit_not_authorized", "Incasso niet toegestaan (MD01)"),
             ("generic_could_not_process", "Geweigerd door bank (MS03)")]

for inv in INVOICES:
    c = CUSTOMERS[inv["customer"]]
    code = c["code"]
    created = inv["created"]
    if inv["total"] == ZERO:
        inv.update(status="paid", paid_at=created, amount_paid=ZERO)
        continue
    r = R("pay", inv["number"])
    method = inv["pay_method"]
    if inv["stripe_customer"] == c.get("stripe_customer_2"):
        method = "sepa"
    if inv["collection"] == "charge_automatically":
        # special stories
        if code == "C081" and created >= D(2026, 8, 1):
            t = created
            for k_, days in enumerate([0, 3, 5, 7]):
                t = created + TD(days=days + (5 if k_ else 0))
                if t > D(2026, 10, 15):
                    break
                charge(inv, t, "failed", "sepa", failure=SEPA_FAIL[0][0], outcome=SEPA_FAIL[0][1])
            inv.update(status="uncollectible", trap="T08", marked_uncollectible=D(2026, 10, 15))
            continue
        fail_first = r.random() < (0.06 if method == "card" else 0.035)
        t = created
        if fail_first and created < D(2026, 11, 20):
            fc = r.choice(SEPA_FAIL) if method == "sepa" else ("card_declined", "Your card has insufficient funds.")
            charge(inv, t, "failed", method, failure=fc[0], outcome=fc[1])
            t = created + TD(days=r.choice([3, 5]))
        settle = add_bd(t, 5) if method == "sepa" else t
        if settle > D(2026, 11, 30):
            ch = charge(inv, t, "pending", method)
            inv.update(status="open")
            continue
        charge(inv, t, "succeeded", method, settle=settle)
        inv.update(status="paid", paid_at=settle, amount_paid=inv["total"])
    else:
        # bank transfer to the customer's Stripe virtual account (send_invoice, net 30)
        beh = c["behaviour"]
        delay = {"ontime": r.randint(-12, 2), "slow": r.randint(3, 21), "late": r.randint(12, 40),
                 "verylate": r.randint(40, 75)}[beh]
        when = inv["due"] + TD(days=delay)
        when = next_bd(when, HOL_NL)
        if code == "C061" and created == D(2026, 7, 1):
            # paid to Tulpwerk's own bank account (old invoice template), never reaches Stripe
            inv.update(status="open", trap="T27", paid_outside_stripe=D(2026, 8, 4))
            continue
        if code == "C043" and created == D(2026, 10, 1):
            inv.update(status="open", trap="T16")
            continue
        if code == "C033" and created == D(2026, 8, 1):
            inv.update(status="open")      # Speelwijs: asked for a payment plan in October, nothing paid yet
            continue
        if code == "C062" and inv["billing_reason"] == "manual":
            when = D(2026, 9, 4)
        if when > D(2026, 11, 30):
            inv.update(status="open")
            continue
        charge(inv, when, "succeeded", "transfer", settle=when)
        inv.update(status="paid", paid_at=when, amount_paid=inv["total"])

# refunds and credit notes
_wh_dup = [i for i in INVOICES if i["customer"] == "C060" and i["trap"] == "T03"]
for i in _wh_dup:
    ch = next(x for x in CHARGES if x["invoice"] == i["id"] and x["status"] == "succeeded")
    when = D(2026, 9, 24)
    ch["refunded"] = ch["amount"]
    rf = dict(id=sid("re", when, i["number"]), charge=ch["id"], invoice=i["id"], number=i["number"], customer="C060",
              stripe_customer=i["stripe_customer"], created=when, amount=ch["amount"], reason="duplicate",
              status="succeeded", credit_note=None, booked_in_exact=None)
    if i["created"] == D(2026, 7, 1):
        cn_no = f"{i['number']}-CN-01"
        CREDIT_NOTES.append(dict(id=sid("cn", when, cn_no), number=cn_no, invoice=i["id"], invoice_number=i["number"],
                                 customer="C060", stripe_customer=i["stripe_customer"], created=when,
                                 amount=i["total"], net=i["net"], tax=i["tax"], reason="duplicate",
                                 memo="Dubbel gefactureerd: abonnement loopt via klantaccount Logistiek Centrum Waalhaven",
                                 refund=rf["id"], credit_balance=ZERO))
        rf["credit_note"] = cn_no
        rf["booked_in_exact"] = True
    else:
        rf["booked_in_exact"] = False   # refund straight on the charge, no credit note: Exact never gets a credit
    REFUNDS.append(rf)
# Theater De Kroon: indexation on a fixed price, credit note to the customer balance
_tk = next(i for i in INVOICES if i["customer"] == "C100" and i["created"] == D(2026, 10, 1))
_tk["trap"] = "T12"
_cn_net = _tk["net"] - _tk["expected_net"]
CREDIT_NOTES.append(dict(id=sid("cn", D(2026, 10, 20), _tk["number"]), number=f"{_tk['number']}-CN-01",
                         invoice=_tk["id"], invoice_number=_tk["number"], customer="C100",
                         stripe_customer=_tk["stripe_customer"], created=D(2026, 10, 20), amount=_cn_net + q2(_cn_net * VAT_NL),
                         net=_cn_net, tax=q2(_cn_net * VAT_NL), reason="order_change",
                         memo="Correctie indexatie 2026: prijs vast tot 01-10-2027 (orderformulier)", refund=None,
                         credit_balance=-(_cn_net + q2(_cn_net * VAT_NL))))
_tk["credited"] = _cn_net + q2(_cn_net * VAT_NL)

# ---------------------------------------------------------------- balance transactions and payouts (weekly, Monday)
BAL = []
for ch in CHARGES:
    if ch["status"] != "succeeded":
        continue
    av = add_bd(ch["succeeded_at"], 2)
    ch["available_on"] = av
    BAL.append(dict(id=sid("txn", ch["succeeded_at"], ch["id"]), type="charge" if ch["method"] == "card" else "payment",
                    source=ch["id"], created=ch["succeeded_at"], available_on=av, amount=ch["amount"], fee=ch["fee"],
                    net=ch["amount"] - ch["fee"], description=f"Payment for Invoice {ch['number']}",
                    customer=ch["customer"], invoice=ch["number"], payout=None))
for rf in REFUNDS:
    BAL.append(dict(id=sid("txn", rf["created"], rf["id"]), type="refund", source=rf["id"], created=rf["created"],
                    available_on=rf["created"], amount=-rf["amount"], fee=ZERO, net=-rf["amount"],
                    description=f"REFUND FOR PAYMENT (Invoice {rf['number']})", customer=rf["customer"],
                    invoice=rf["number"], payout=None))
# monthly Stripe Billing fee (0.5% of the invoice volume paid the month before), charged on the 2nd
_paid_by_month = defaultdict(lambda: ZERO)
for ch in CHARGES:
    if ch["status"] == "succeeded":
        _paid_by_month[(ch["succeeded_at"].year, ch["succeeded_at"].month)] += ch["amount"]
for (y, m) in months(2019, 3, 2026, 10):
    ny, nm = add_months(y, m, 1)
    amt = q2(_paid_by_month[(y, m)] * Decimal("0.005"))
    when = D(ny, nm, 2)
    BAL.append(dict(id=sid("txn", when, "billing", y, m), type="stripe_fee", source=None, created=when,
                    available_on=when, amount=-amt, fee=ZERO, net=-amt,
                    description=f"Billing - Usage Fee ({D(y, m, 1).strftime('%Y-%m')})", customer=None, invoice=None,
                    payout=None))
BAL.sort(key=lambda b: (b["available_on"], b["created"], b["id"]))
PAYOUTS = []
d = D(2019, 3, 4)
_bi = 0
while d <= D(2026, 11, 30):
    batch = []
    while _bi < len(BAL) and BAL[_bi]["available_on"] < d:
        batch.append(BAL[_bi])
        _bi += 1
    if batch:
        amt = sum((b["net"] for b in batch), ZERO)
        po = dict(id=sid("po", d, "payout"), created=d, arrival=add_bd(d, 1), amount=amt, status="paid",
                  method="standard", description="STRIPE PAYOUT", destination=COMPANY["iban"][-4:],
                  n_tx=len(batch), booked_in_exact=True, statement_descriptor="TULPWERK")
        for b in batch:
            b["payout"] = po["id"]
        PAYOUTS.append(po)
    d += TD(days=7)
for ch in CHARGES:
    b = next((x for x in BAL if x["source"] == ch["id"]), None)
    ch["payout"] = b["payout"] if b else None
PO_BY_ID = {p["id"]: p for p in PAYOUTS}

# ---------------------------------------------------------------- Exact Online
# debtor codes: one per Stripe customer, in the order Stripe created them (the connector creates them);
# Gooi & Vecht got a second debtor after its renaming on 1 Mar 2026
for code, c in sorted(CUSTOMERS.items(), key=lambda x: (x[1]["created"], x[0])):
    debtor_for(c["stripe_customer"])
    if c.get("stripe_customer_2"):
        pass
debtor_for(CUSTOMERS["C060"]["stripe_customer_2"])
GV_NEW_DEBTOR = str(_next_debtor[0])
_next_debtor[0] += 1
DEBTORS = []
for code, c in sorted(CUSTOMERS.items(), key=lambda x: x[1]["created"]):
    if c["group"] and code != "C007":
        continue
    nm = SSC["legal_name"] if c["group"] else c["exact_name"]
    DEBTORS.append(dict(code=EXACT_DEBTOR[c["stripe_customer"]], name=(c.get("former_name") or nm) if code == "C006" else nm,
                        customer=code if not c["group"] else "C007|C008|C009", stripe_customer=c["stripe_customer"],
                        street=SSC["street"] if c["group"] else c["street"],
                        postcode=SSC["postcode"] if c["group"] else c["postcode"],
                        city=SSC["city"] if c["group"] else c["city"], country=c["country"],
                        vat_id=SSC["vat_id"] if c["group"] else c["vat_id"],
                        kvk=(SSC["kvk"] if c["group"] else c["company_reg"]) if c["country"] == "NL" else None,
                        email=c["stripe_email"], iban=SSC["iban"] if c["group"] else c["iban"],
                        terms="30 dagen" if c["pay"] == "transfer" else "Incasso" if c["pay"] == "sepa" else "Creditcard",
                        created=c["created"], blocked=False))
    if code == "C060":
        DEBTORS.append(dict(code=EXACT_DEBTOR[c["stripe_customer_2"]], name="Logistiek Centrum Waalhaven",
                            customer=code, stripe_customer=c["stripe_customer_2"], street=c["street"],
                            postcode=c["postcode"], city=c["city"], country="NL", vat_id=c["vat_id"],
                            kvk=c["company_reg"], email=c["stripe_email_2"], iban=c["iban"], terms="Incasso",
                            created=D(2026, 3, 24), blocked=False))
    if code == "C006":
        DEBTORS.append(dict(code=GV_NEW_DEBTOR, name=c["exact_name"], customer=code,
                            stripe_customer=c["stripe_customer"], street=c["street"], postcode=c["postcode"],
                            city=c["city"], country="NL", vat_id=c["vat_id"], kvk=c["company_reg"],
                            email=c["stripe_email"], iban=c["iban"], terms="Incasso", created=D(2026, 3, 2),
                            blocked=False))
DEBTORS.sort(key=lambda d_: d_["code"])


def exact_debtor(inv):
    if inv["customer"] == "C006" and inv["created"] >= D(2026, 3, 2):
        return GV_NEW_DEBTOR
    return EXACT_DEBTOR[inv["stripe_customer"]]


# Stripe connector token expired on 30 Sep 2026 at 23:40 and was renewed on 1 Oct at 09:20; the events in between were
# never replayed, so the invoices finalised in that window are not in Exact
EXACT_GAP_DAY, EXACT_GAP_UNTIL = D(2026, 10, 1), "09:20:00"


def in_gap(inv):
    return inv["created"] == EXACT_GAP_DAY and inv["time"] < EXACT_GAP_UNTIL
GL = {"1100": "Domstad Bank zakelijk", "1130": "Stripe saldo (tussenrekening)", "1300": "Debiteuren",
      "1400": "Vooruitbetaalde kosten", "1510": "Te betalen btw hoog", "1520": "Te vorderen btw",
      "1530": "Btw verlegd (verwerving diensten)", "1560": "Btw-afdracht", "1600": "Crediteuren",
      "1700": "Vooruitgefactureerde omzet", "1800": "Te betalen loonheffing", "1810": "Te betalen pensioenpremie",
      "1850": "Netto lonen", "0900": "Eigen vermogen", "0950": "Resultaat lopend boekjaar",
      "8000": "Omzet abonnementen NL", "8010": "Omzet abonnementen EU (verlegd)", "8100": "Omzet implementatie",
      "8900": "Kortingen en creditnota's", "4000": "Brutolonen", "4100": "Sociale lasten werkgever",
      "4200": "Pensioenpremie werkgever", "4300": "Huisvesting", "4400": "Hosting en infrastructuur",
      "4500": "Software en licenties", "4600": "Marketing", "4610": "Betaalkosten Stripe",
      "4700": "Accountant en advies", "4710": "Juridisch advies", "4800": "Werving en selectie",
      "4900": "Overige kantoorkosten", "4910": "Kantinekosten", "4920": "Schoonmaak"}

SUPPLIERS = [
    # code, name, country, vat_mode (nl21/eu/non-eu/none), gl, monthly net, day of month, description, payment days
    ("40001", "Nordwolk Cloud B.V.", "NL", "nl21", "4400", "38600", 3, "Hosting productie- en testomgevingen", 14),
    ("40002", "Vastgoed Biltstraat C.V.", "NL", "nl21", "4300", "21450", 1, "Huur kantoor Biltstraat 140 incl. servicekosten", 0),
    ("40003", "Loonhuis Salarisadministratie B.V.", "NL", "nl21", "4900", "2940", 28, "Salarisverwerking", 14),
    ("40004", "Van Houten & Brink Accountants", "NL", "nl21", "4700", "0", 0, "Accountantscontrole en btw-advies", 30),
    ("40005", "Kroon Legal Advocaten", "NL", "nl21", "4710", "0", 0, "Juridisch advies contracten", 30),
    ("40006", "TalentBrug Recruitment B.V.", "NL", "nl21", "4800", "0", 0, "Wervingsfee", 30),
    ("40007", "Koffie & Co Kantoorservice", "NL", "nl21", "4910", "1180", 25, "Koffie, lunch en fruit", 14),
    ("40008", "Schoonmaakdienst Domstad", "NL", "nl21", "4920", "1640", 27, "Schoonmaak kantoor", 14),
    ("40009", "HubSpot Ireland Ltd", "IE", "eu", "4500", "4820", 12, "HubSpot Sales/Service Hub licenties", 0),
    ("40010", "Slack Technologies Ltd", "IE", "eu", "4500", "1910", 5, "Slack Business+", 0),
    ("40011", "Google Cloud EMEA Ltd", "IE", "eu", "4500", "2160", 1, "Google Workspace", 0),
    ("40012", "Atlassian Pty Ltd", "AU", "non-eu", "4500", "1380", 9, "Jira en Confluence", 0),
    ("40013", "Zoom Video Communications Inc.", "US", "non-eu", "4500", "640", 17, "Zoom licenties", 0),
    ("40014", "DocuSign International (EMEA) Ltd", "IE", "eu", "4500", "0", 0, "DocuSign Business Pro (jaarlicentie)", 0),
    ("40015", "Exact Software Nederland B.V.", "NL", "nl21", "4500", "312", 2, "Exact Online abonnement", 0),
    ("40016", "Stripe Technology Europe Ltd", "IE", "none", "4610", "0", 0, "Stripe fees (verrekend in uitbetalingen)", 0),
]
SUP_BY = {s[0]: s for s in SUPPLIERS}
PURCH = []
_pseq = [0]


def purchase(sup, date, net, desc, ref=None):
    s = SUP_BY[sup]
    _pseq[0] += 1
    vat = q2(net * VAT_NL) if s[3] == "nl21" else ZERO
    rc = q2(net * VAT_NL) if s[3] in ("eu", "non-eu") else ZERO
    pay = date + TD(days=s[8]) if s[8] else date
    PURCH.append(dict(id=f"I{date.year}-{_pseq[0]:04d}", supplier=sup, supplier_name=s[1], date=date,
                      invoice_no=ref or f"{date.strftime('%y%m')}{_pseq[0]:03d}", description=desc, gl=s[4],
                      net=q2(net), vat=vat, reverse_charge_vat=rc, vat_mode=s[3], total=q2(net) + vat, due=pay,
                      paid=pay if pay <= D(2026, 11, 30) else None))


for (y, m) in months(2025, 10, 2026, 11):
    for s in SUPPLIERS:
        if Decimal(s[5]) and s[6]:
            r = R("pur", s[0], y, m)
            base = Decimal(s[5])
            if s[0] == "40001":
                base = q2(base * Decimal(str(1 + 0.012 * ((y - 2025) * 12 + m)))) + Decimal(r.randint(-900, 900))
            elif s[0] in ("40007", "40008", "40003"):
                base = base + Decimal(r.randint(-120, 160))
            elif s[0] == "40002" and (y, m) >= (2026, 1):
                base = Decimal("22180")      # rent indexed on 1 Jan 2026
            ref = {"40001": f"NWC-{y}{m:02d}-{r.randint(1000, 9999)}", "40002": f"VB{y}{m:02d}-140",
                   "40009": f"IE{r.randint(10**8, 10**9 - 1)}", "40010": f"SBIE-{r.randint(100000, 999999)}",
                   "40011": f"{r.randint(10**9, 10**10 - 1)}", "40012": f"AT-{r.randint(10**8, 10**9 - 1)}",
                   "40013": f"INV{r.randint(10**8, 10**9 - 1)}"}.get(s[0])
            purchase(s[0], D(y, m, s[6]), base, f"{s[7]} {D(y, m, 1).strftime('%m-%Y')}", ref)
for d0, sup, net, desc in [(D(2026, 1, 20), "40004", 6400, "Voorschot controle jaarrekening 2025"),
                           (D(2026, 3, 31), "40004", 14250, "Controle jaarrekening 2025, slotdeclaratie"),
                           (D(2026, 4, 28), "40004", 1850, "Btw-advies reverse charge EU-klanten"),
                           (D(2026, 7, 24), "40004", 2100, "Btw-aangifte Q2 en ICP-opgaaf, review"),
                           (D(2026, 10, 23), "40004", 2100, "Btw-aangifte Q3 en ICP-opgaaf, review"),
                           (D(2026, 2, 16), "40005", 3960, "Review Abonnementsovereenkomst versie 2025"),
                           (D(2026, 9, 2), "40005", 2475, "Advies opzegging Verbeek Mode B.V."),
                           (D(2026, 10, 22), "40005", 1650, "Advies faillissement Restaurantgroep De Gouden Leeuw"),
                           (D(2026, 3, 9), "40006", 18900, "Wervingsfee Senior Backend Engineer"),
                           (D(2026, 6, 15), "40006", 16200, "Wervingsfee Customer Success Manager"),
                           (D(2026, 9, 21), "40006", 21600, "Wervingsfee Engineering Manager Data"),
                           (D(2026, 1, 15), "40014", 11880, "DocuSign Business Pro jaarlicentie 2026")]:
    purchase(sup, d0, Decimal(net), desc)
PURCH.sort(key=lambda p: (p["date"], p["id"]))

# payroll (monthly totals from the payroll provider; no individual data is handed over)
PAYROLL = []
for (y, m) in months(2025, 10, 2026, 11):
    r = R("payroll", y, m)
    heads = 112 + ((y - 2025) * 12 + m - 12) // 2
    gross = q2(Decimal(heads) * Decimal(5240 + r.randint(-60, 60)))
    if m == 5:
        gross += q2(gross * Decimal("0.08"))       # holiday allowance (vakantiegeld) paid in May
    soc = q2(gross * Decimal("0.192"))
    pens = q2(gross * Decimal("0.081"))
    lh = q2(gross * Decimal("0.348"))
    PAYROLL.append(dict(month=f"{y}-{m:02d}", headcount=heads, gross=gross, employer_social=soc,
                        employer_pension=pens, wage_tax_withheld=lh, net_pay=gross - lh, pay_date=D(y, m, 25)))

# journal lines
JOURNAL = []
_bk = defaultdict(int)


def entry(journal, date, lines, desc, rel=None, relname=None, inv=None, ref=None):
    _bk[(journal, date.year)] += 1
    no = f"{date.year % 100:02d}{journal}{_bk[(journal, date.year)]:05d}"
    tot_d = sum((l[1] for l in lines if l[1] > 0), ZERO)
    tot_c = -sum((l[1] for l in lines if l[1] < 0), ZERO)
    assert tot_d == tot_c, (desc, lines)
    for gl, amt, *opt in lines:
        JOURNAL.append(dict(journal=journal, entry=no, date=date, period=date.month, year=date.year, gl=gl,
                            gl_name=GL[gl], description=(opt[0] if opt else desc), relation=rel, relation_name=relname,
                            invoice=inv, your_ref=ref, debit=amt if amt > 0 else ZERO, credit=-amt if amt < 0 else ZERO,
                            vat_code=(opt[1] if len(opt) > 1 else None)))
    return no


EXACT_SALES = []     # verkoopboek (2025-12 .. 2026-11 booked)
_exact_inv_no = [26700000]
DEBTOR_NAME = {d_["code"]: d_["name"] for d_ in DEBTORS}
DEBTOR_NAME[GV_NEW_DEBTOR] = CUSTOMERS["C006"]["exact_name"]
OPEN = {}            # exact invoice no -> dict(debtor, amount, open, stripe number, date)


def revenue_gl(inv, product):
    if product == "Implementatie":
        return "8100"
    return "8000" if inv["tax_rate"] > 0 or CUSTOMERS[inv["customer"]]["country"] == "NL" else "8010"


BOOK_FROM = D(2019, 1, 1)     # the connector has run since the first customer; exports keep 2026
COSTS_FROM = D(2025, 10, 1)   # purchases and payroll are simulated from Q4 2025 (opening balance on 1 Jan 2026)
_exact_seq = defaultdict(int)
LINES_BY_INV = defaultdict(list)
for _l in LINES:
    LINES_BY_INV[_l["invoice"]].append(_l)
CH_BY_ID = {ch["id"]: ch for ch in CHARGES}
RF_BY_ID = {rf["id"]: rf for rf in REFUNDS}


def exact_no_for(day):
    _exact_seq[day.year] += 1
    return f"{day.year % 100:02d}70{_exact_seq[day.year]:04d}"


for inv in INVOICES:
    inv["exact_no"] = None
    if inv["created"] < BOOK_FROM or inv["total"] == ZERO:
        continue
    if in_gap(inv):
        inv["exact_synced"] = False
        continue
    inv["exact_synced"] = True
    no = exact_no_for(inv["created"])
    inv["exact_no"] = no
    deb = exact_debtor(inv)
    lines = [("1300", inv["total"], f"Stripe {inv['number']}")]
    by_gl = defaultdict(lambda: ZERO)
    for l in LINES_BY_INV[inv["id"]]:
        by_gl[revenue_gl(inv, l["product"])] += l["amount"]
    if inv["discount"]:
        by_gl["8900"] += -inv["discount"]
    vc = "1" if inv["tax_rate"] > 0 else "5"
    for gl, amt in sorted(by_gl.items()):
        lines.append((gl, -amt, f"Stripe {inv['number']} {inv['period_start']:%d-%m-%Y}", vc))
    if inv["tax"]:
        lines.append(("1510", -inv["tax"], f"Btw {inv['number']}", vc))
    entry("70", inv["created"], lines, f"Stripe {inv['number']}", deb, DEBTOR_NAME[deb], no, inv["number"])
    EXACT_SALES.append(dict(exact_no=no, date=inv["created"], debtor=deb, debtor_name=DEBTOR_NAME[deb],
                            stripe_number=inv["number"], description=f"{inv['period_start']:%d-%m-%Y} t/m "
                            f"{(inv['period_end'] - TD(days=1)):%d-%m-%Y}", net=inv["net"], vat=inv["tax"],
                            total=inv["total"], vat_code=vc, due=inv["due"], customer=inv["customer"]))
    OPEN[no] = dict(debtor=deb, amount=inv["total"], open=inv["total"], stripe=inv["number"], date=inv["created"],
                    due=inv["due"], customer=inv["customer"])
EXACT_BY_STRIPE = {s["stripe_number"]: s["exact_no"] for s in EXACT_SALES}
for cn in CREDIT_NOTES:
    inv = INV_BY_ID[cn["invoice"]]
    if inv["exact_no"] is None:
        continue
    no = exact_no_for(cn["created"])
    deb = exact_debtor(inv)
    entry("70", cn["created"], [("1300", -cn["amount"], f"Creditnota {cn['number']}"),
                                ("8900", cn["net"], f"Creditnota {cn['number']}", "1"),
                                ("1510", cn["tax"], f"Btw creditnota {cn['number']}", "1")],
          f"Stripe {cn['number']}", deb, DEBTOR_NAME[deb], no, cn["number"])
    EXACT_SALES.append(dict(exact_no=no, date=cn["created"], debtor=deb, debtor_name=DEBTOR_NAME[deb],
                            stripe_number=cn["number"], description=f"Creditnota op {inv['number']}",
                            net=-cn["net"], vat=-cn["tax"], total=-cn["amount"], vat_code="1", due=cn["created"],
                            customer=cn["customer"]))
    OPEN[no] = dict(debtor=deb, amount=-cn["amount"], open=-cn["amount"], stripe=cn["number"], date=cn["created"],
                    due=cn["created"], customer=cn["customer"])
    cn["exact_no"] = no


def settle(exact_no, amount, date, journal_entry):
    o = OPEN.get(exact_no)
    if o:
        o["open"] -= amount
        o.setdefault("payments", []).append((date, amount, journal_entry))


# Stripe payouts: connector books each payout (journal 21 Stripe) and the bank receives it (journal 20 Bank)
BAL_BY_PO = defaultdict(list)
for _b in BAL:
    BAL_BY_PO[_b["payout"]].append(_b)
for po in PAYOUTS:
    if po["created"] < BOOK_FROM:
        continue
    batch = BAL_BY_PO[po["id"]]
    lines, settles = [], []
    for b in batch:
        if b["type"] in ("charge", "payment"):
            ch = CH_BY_ID[b["source"]]
            inv = INV_BY_ID[ch["invoice"]]
            exno = inv.get("exact_no")
            deb = exact_debtor(inv)
            if inv["customer"] == "C006" and inv["created"] < D(2026, 3, 2) and ch["succeeded_at"] >= D(2026, 3, 2):
                deb = GV_NEW_DEBTOR       # payment matched by name to the new debtor: old invoice stays open
                exno = None
            lines.append(("1300", -b["amount"], f"Betaling {inv['number']} ({ch['id']})"))
            settles.append((exno, b["amount"], deb, inv))
            if b["fee"]:
                lines.append(("4610", b["fee"], f"Stripe fee {ch['id']}"))
        elif b["type"] == "refund":
            rf = RF_BY_ID[b["source"]]
            inv = INV_BY_ID[rf["invoice"]]
            lines.append(("1300", -b["amount"], f"Terugbetaling {inv['number']} ({rf['id']})"))
            settles.append((inv.get("exact_no"), b["amount"], exact_debtor(inv), inv))
        else:
            lines.append(("4610", -b["amount"], b["description"]))
    total = sum((b["net"] for b in batch), ZERO)
    lines.append(("1130", total, f"Uitbetaling {po['id']}"))
    lines = [l for l in lines if l[1] != 0]
    en = entry("21", po["created"], lines, f"Stripe uitbetaling {po['id']}", ref=po["id"])
    for exno, amt, deb, inv in settles:
        if exno:
            settle(exno, amt, po["created"], en)
        else:
            # unmatched: shows as a payment on the debtor without an invoice
            key = f"BET-{deb}-{po['created']:%y%m%d}"
            if key not in OPEN:
                OPEN[key] = dict(debtor=deb, amount=ZERO, open=ZERO, stripe=None, date=po["created"],
                                 due=po["created"], customer=inv["customer"], unapplied=True)
            OPEN[key]["open"] -= amt
    po["exact_entry"] = en
    entry("20", po["arrival"], [("1100", total, f"Stripe uitbetaling {po['id']}"), ("1130", -total)],
          f"STRIPE PAYMENTS EUROPE LTD {po['id']}", ref=po["id"])
# Kuipers: paid to the bank account directly; Sophie matched it to the invoice in Exact
_ku = next(i for i in INVOICES if i.get("trap") == "T27")
en = entry("20", D(2026, 8, 4), [("1100", _ku["total"], f"Betaling {_ku['number']}"), ("1300", -_ku["total"])],
           f"TRANSPORTBEDRIJF KUIPERS EN ZN BV factuur {_ku['number']}", exact_debtor(_ku),
           DEBTOR_NAME[exact_debtor(_ku)], _ku.get("exact_no"), _ku["number"])
settle(_ku["exact_no"], _ku["total"], D(2026, 8, 4), en)
# credit notes: Waalhaven July duplicate is credited in Exact (credit note against the open item re-opened by the
# refund); Kroon credit sits on the customer balance in Stripe and offsets nothing yet
for cn in CREDIT_NOTES:
    inv = INV_BY_ID[cn["invoice"]]
    if cn.get("exact_no") and inv.get("exact_no") and cn["refund"]:
        settle(inv["exact_no"], cn["amount"], cn["created"], cn["exact_no"])
        settle(cn["exact_no"], -cn["amount"], cn["created"], cn["exact_no"])


# purchases, payroll, rent etc.
CRED_NAME = {s[0]: s[1] for s in SUPPLIERS}
EXACT_PURCH = []
for p in PURCH:
    if p["date"] < COSTS_FROM:
        continue
    vc = {"nl21": "2", "eu": "6", "non-eu": "7", "none": "0"}[p["vat_mode"]]
    lines = [(p["gl"], p["net"], p["description"], vc), ("1600", -p["total"], p["description"])]
    if p["vat"]:
        lines.append(("1520", p["vat"], f"Btw {p['invoice_no']}", vc))
    if p["reverse_charge_vat"]:
        lines.append(("1520", p["reverse_charge_vat"], "Btw verlegd (voorbelasting)", vc))
        lines.append(("1530", -p["reverse_charge_vat"], "Btw verlegd (verschuldigd)", vc))
    no = entry("60", p["date"], lines, p["description"], p["supplier"], p["supplier_name"], p["id"], p["invoice_no"])
    p["exact_entry"] = no
    EXACT_PURCH.append(p)
    if p["paid"]:
        entry("20", p["paid"], [("1600", p["total"], p["description"]), ("1100", -p["total"])],
              f"{p['supplier_name'].upper()} {p['invoice_no']}", p["supplier"], p["supplier_name"], p["id"],
              p["invoice_no"])
for pr in PAYROLL:
    y, m = map(int, pr["month"].split("-"))
    if D(y, m, 1) < COSTS_FROM:
        continue
    dd_ = month_end(y, m)
    entry("90", dd_, [("4000", pr["gross"], "Brutolonen"), ("4100", pr["employer_social"], "Sociale lasten werkgever"),
                      ("4200", pr["employer_pension"], "Pensioenpremie werkgever"),
                      ("1800", -(pr["wage_tax_withheld"] + pr["employer_social"]), "Loonheffing en premies"),
                      ("1810", -pr["employer_pension"], "Pensioenpremie"), ("1850", -pr["net_pay"], "Netto lonen")],
          f"Salarisjournaal {pr['month']} (Loonhuis)")
    entry("20", pr["pay_date"], [("1850", pr["net_pay"]), ("1100", -pr["net_pay"])], f"Netto lonen {pr['month']}")
    ny, nm = add_months(y, m, 1)
    if D(ny, nm, 28) <= D(2026, 11, 30):
        entry("20", D(ny, nm, 28), [("1800", pr["wage_tax_withheld"] + pr["employer_social"]),
                                    ("1100", -(pr["wage_tax_withheld"] + pr["employer_social"]))],
              f"BELASTINGDIENST loonheffing {pr['month']}")
        entry("20", D(ny, nm, 15), [("1810", pr["employer_pension"]), ("1100", -pr["employer_pension"])],
              f"PENSIOENFONDS premie {pr['month']}")


# deferred revenue: invoices booked in Exact are recognised over their service period (memoriaal at month end)
def deferred_at(day):
    out = defaultdict(lambda: ZERO)
    for inv in INVOICES:
        if not inv.get("exact_no") or inv["created"] > day:
            continue
        for l in LINES_BY_INV[inv["id"]]:
            if l["product"] == "Implementatie":
                continue
            ps, pe = l["period_start"], l["period_end"]
            if pe <= day + TD(days=1) or pe <= ps:
                continue
            share = Decimal((pe - max(ps, day + TD(days=1))).days) / Decimal((pe - ps).days)
            amt = l["amount"]
            if inv["discount"] and inv["subtotal"]:
                amt = amt * (1 - inv["discount"] / inv["subtotal"])
            out[revenue_gl(inv, l["product"])] += amt * share
    return {k: q2(v) for k, v in out.items()}


DEFERRED = {}
prev = {}
for (y, m) in months(2025, 12, 2026, 11):
    me = month_end(y, m)
    cur = deferred_at(me)
    DEFERRED[f"{y}-{m:02d}"] = cur
    if (y, m) == (2025, 12):
        prev = cur
        continue
    lines = []
    for gl in sorted(set(cur) | set(prev)):
        delta = cur.get(gl, ZERO) - prev.get(gl, ZERO)
        if delta:
            lines.append((gl, delta, f"Mutatie vooruitgefactureerde omzet {me:%m-%Y}"))
    tot = sum((l[1] for l in lines), ZERO)
    if tot:
        lines.append(("1700", -tot, f"Mutatie vooruitgefactureerde omzet {me:%m-%Y}"))
        entry("90", me, lines, f"Vooruitgefactureerde omzet {me:%m-%Y}")
    prev = cur

# BTW (quarterly): VAT accounts are cleared into 1560 at each quarter end and paid on the 28th of the next month.
# Only the 2026 returns are documented (rubrieken rounded to whole euros, as filed).
VATQ = defaultdict(lambda: ZERO)
for j in JOURNAL:
    if j["gl"] in ("1510", "1520", "1530"):
        VATQ[(j["gl"], j["date"].year, (j["date"].month - 1) // 3 + 1)] += j["debit"] - j["credit"]
BTW = []
for yq in range(2019, 2027):
    for qn in range(1, 5):
        if (yq, qn) > (2026, 3):
            continue
        m0 = 3 * (qn - 1) + 1
        qs, qe = D(yq, m0, 1), month_end(yq, m0 + 2)
        tot1510 = -VATQ[("1510", yq, qn)]
        tot1530 = -VATQ[("1530", yq, qn)]
        tot1520 = VATQ[("1520", yq, qn)]
        net_due = tot1510 + tot1530 - tot1520
        if not (tot1510 or tot1520 or tot1530):
            continue
        py_, pm_ = add_months(yq, m0 + 2, 1)
        paid = D(py_, pm_, 28)
        lines = [(gl, amt, "Btw-aangifte") for gl, amt in (("1510", tot1510), ("1530", tot1530), ("1520", -tot1520))
                 if amt] + [("1560", -net_due, "Btw-aangifte")]
        entry("90", qe, lines, f"Btw-aangifte {yq}-Q{qn}")
        if yq < 2026:
            if paid <= D(2026, 11, 30):
                entry("20", paid, [("1560", net_due), ("1100", -net_due)], f"BELASTINGDIENST omzetbelasting {yq}-Q{qn}")
            continue
        s1a = sum((x["net"] for x in EXACT_SALES if qs <= x["date"] <= qe and x["vat_code"] == "1"), ZERO)
        v1a = sum((x["vat"] for x in EXACT_SALES if qs <= x["date"] <= qe and x["vat_code"] == "1"), ZERO)
        s3b = sum((x["net"] for x in EXACT_SALES if qs <= x["date"] <= qe and x["vat_code"] == "5"), ZERO)
        s4a = sum((x["net"] for x in EXACT_PURCH if qs <= x["date"] <= qe and x["vat_mode"] == "non-eu"), ZERO)
        v4a = sum((x["reverse_charge_vat"] for x in EXACT_PURCH if qs <= x["date"] <= qe and x["vat_mode"] == "non-eu"), ZERO)
        s4b = sum((x["net"] for x in EXACT_PURCH if qs <= x["date"] <= qe and x["vat_mode"] == "eu"), ZERO)
        v4b = sum((x["reverse_charge_vat"] for x in EXACT_PURCH if qs <= x["date"] <= qe and x["vat_mode"] == "eu"), ZERO)
        v5b = sum((x["vat"] + x["reverse_charge_vat"] for x in EXACT_PURCH if qs <= x["date"] <= qe), ZERO)
        # whole euros: turnover and VAT due rounded down, input VAT rounded up (in favour of the taxpayer)
        r = dict(quarter=f"{yq}-Q{qn}", period_start=qs, period_end=qe, r1a_turnover=int(s1a), r1a_vat=int(v1a),
                 r3b_turnover=int(s3b), r4a_turnover=int(s4a), r4a_vat=int(v4a), r4b_turnover=int(s4b),
                 r4b_vat=int(v4b))
        r["r5a"] = r["r1a_vat"] + r["r4a_vat"] + r["r4b_vat"]
        r["r5b"] = int(v5b) + (1 if v5b != int(v5b) else 0)
        r["r5g"] = r["r5a"] - r["r5b"]
        r["exact_net_due"] = net_due
        r["filed"] = add_bd(D(py_, pm_, 17), 1)
        r["paid"] = paid
        r["kenmerk"] = f"{COMPANY['rsin']}.B01.{yq % 10}{qn}" + f"{R('btw', yq, qn).randint(100, 999)}"
        BTW.append(r)
        rnd = Decimal(r["r5g"]) - net_due
        entry("20", paid, [("1560", net_due), ("4900", rnd, "Afronding btw-aangifte"), ("1100", -Decimal(r["r5g"]))]
              if rnd else [("1560", net_due), ("1100", -net_due)],
              f"BELASTINGDIENST omzetbelasting {yq}-Q{qn} {r['kenmerk']}")

JOURNAL.sort(key=lambda j: (j["date"], j["journal"], j["entry"]))
# opening balance on 1 Jan 2026: balance-sheet accounts as the books stand at 31 Dec 2025; the bank is set to the
# real statement balance and equity takes the difference (the 2026 export starts here)
OPENING_BANK = Decimal("6847215.38")
_ob = defaultdict(lambda: ZERO)
for j in JOURNAL:
    if j["date"] <= D(2025, 12, 31) and j["gl"][0] in "01":
        _ob[j["gl"]] += j["debit"] - j["credit"]
_ob["1100"] = OPENING_BANK
_ob["1700"] = -sum(deferred_at(D(2025, 12, 31)).values(), ZERO)
_ob["0900"] = ZERO
_ob["0900"] = -sum(_ob.values(), ZERO)
OPENING = []
for gl in sorted(_ob):
    v = _ob[gl]
    if v:
        OPENING.append(dict(journal="90", entry="26900000", date=D(2026, 1, 1), period=0, year=2026, gl=gl,
                            gl_name=GL[gl], description="Beginbalans 2026", relation=None, relation_name=None,
                            invoice=None, your_ref=None, debit=v if v > 0 else ZERO, credit=-v if v < 0 else ZERO,
                            vat_code=None))
JOURNAL_2026 = OPENING + [j for j in JOURNAL if j["date"].year == 2026]


def balance(gl, day):
    return sum((j["debit"] - j["credit"] for j in JOURNAL if j["gl"] == gl and j["date"] <= day), ZERO)


# open items per month end (Exact "Openstaande posten debiteuren")
def open_items(day):
    out = []
    for no, o in OPEN.items():
        paid = sum((a for (d_, a, e) in o.get("payments", []) if d_ <= day), ZERO)
        amt = o["amount"] if not o.get("unapplied") else ZERO
        if o["date"] > day:
            continue
        if o.get("unapplied"):
            op = o["open"]
        else:
            op = amt - paid
        if op != 0:
            out.append(dict(exact_no=no, debtor=o["debtor"], debtor_name=DEBTOR_NAME[o["debtor"]], date=o["date"],
                            due=o["due"], amount=amt, open=op, stripe=o["stripe"], customer=o["customer"],
                            days_overdue=max(0, (day - o["due"]).days)))
    return sorted(out, key=lambda x: (x["debtor"], x["date"], x["exact_no"]))


OPEN_ITEMS = {f"{y}-{m:02d}": open_items(month_end(y, m)) for (y, m) in months(2026, 6, 2026, 11)}

# ---------------------------------------------------------------- HubSpot
DEALS = []
LINE_ITEMS = []
_hs_deal = [21000000000 + 4815]


def deal_id(*k):
    return str(21000000000 + R("deal", *k).randint(10**7, 9 * 10**9))


STAGE_NB = ["Discovery", "Demo gegeven", "Offerte verstuurd", "Onderhandeling", "Contract verstuurd",
            "Closed won", "Closed lost"]
STAGE_RN = ["Upcoming (120 dagen)", "In gesprek", "Verlengingsofferte verstuurd", "Closed won - verlengd",
            "Closed lost - opgezegd"]
STAGE_EX = ["Kans geïdentificeerd", "Voorstel", "Contract verstuurd", "Closed won", "Closed lost"]


def acv(items):
    return q2(monthly({k: v for k, v in items.items() if k != "Implementatie"}) * 12)


def add_deal(code, pipeline, name, stage, amount, close, created, owner, dtype, extra=None):
    c = CUSTOMERS[code]
    dl = dict(id=deal_id(code, pipeline, name, close), customer=code, company_id=c["hubspot_id"],
              company=c["hubspot_name"], pipeline=pipeline, name=name, stage=stage, amount=amount, close_date=close,
              created=created, owner=owner, deal_type=dtype, contract_start=None, term_months=None,
              closed_lost_reason=None, renewal_date=None, hs_amount_note=None, trap=None)
    if extra:
        dl.update(extra)
    DEALS.append(dl)
    return dl


for code, c in sorted(CUSTOMERS.items()):
    # new business
    of0 = next(x for x in CONTRACTS if x["customer"] == code and x["kind"] == "initial")
    st0 = c["state_hist"][0][1]
    amt = acv(st0)
    hs_amt = amt
    if code == "C062":
        hs_amt = q2(Decimal(700) * list_price("Professional", 2026, 700) * 12 + Decimal(700) * list_price("Urenregistratie", 2026) * 12)
    if code == "C030":
        hs_amt = acv(st0)
    dl = add_deal(code, "New Business", f"{c['hubspot_name']} - nieuw", "Closed won", hs_amt, of0["signed"],
                  of0["signed"] - TD(days=R("cyc", code).randint(45, 140)), c["owner"], "newbusiness",
                  dict(contract_start=c["since"], term_months=c["term"]))
    if code == "C062":
        dl["trap"] = "T14"
        dl["hs_amount_note"] = "list price ACV, without the 8% discount; contract ACV in the Order Form"
    for l_name, v in st0.items():
        LINE_ITEMS.append(dict(id=str(R("li", code, l_name).randint(10**9, 9 * 10**9)), deal=dl["id"], name=l_name,
                               sku=SKU.get(l_name), qty=v["qty"], unit_price=v["unit"] if code != "C062" else v["list"],
                               discount_pct=c["disc"] if l_name in PLAN_PRICE and code != "C062" else ZERO,
                               amount=q2(v["qty"] * v["unit"] * 12) if code != "C062" else q2(v["qty"] * v["list"] * 12),
                               term=c["term"], frequency={1: "monthly", 3: "quarterly", 12: "annually"}[c["interval"]],
                               created=dl["created"]))
    if c["since"] >= D(2020, 1, 1):
        LINE_ITEMS.append(dict(id=str(R("li", code, "impl").randint(10**9, 9 * 10**9)), deal=dl["id"],
                               name="Implementatie", sku="TW-IMPL", qty=1,
                               unit_price=impl_fee(c["users"]) if code != "C062" else Decimal(12000), discount_pct=ZERO,
                               amount=impl_fee(c["users"]) if code != "C062" else Decimal(12000), term=None,
                               frequency="one-time", created=dl["created"]))
    # renewals: one deal per term end between 2025-01-01 and 2027-03-31
    a = add_m(c["since"], c["term"])
    while a <= D(2027, 3, 31):
        if a >= D(2025, 1, 1) and (not c["churn"] or a <= c["churn"] + TD(days=1)):
            hist = [h for h in c["state_hist"] if h[0] <= a]
            st = hist[-1][1] if hist else c["final_contract"]
            amt = acv(st)
            created = a - TD(days=120)
            if a > D(2026, 11, 30):
                stage = ("In gesprek" if (a - D(2026, 11, 30)).days < 60 else "Upcoming (120 dagen)")
                close = a - TD(days=1)
            elif c["churn"] and a > c["churn"]:
                stage, close = "Closed lost - opgezegd", c["churn"] - TD(days=R("cl", code).randint(30, 70))
            else:
                stage, close = "Closed won - verlengd", a - TD(days=R("cw", code, a).randint(0, 20))
            extra = dict(contract_start=a, term_months=12, renewal_date=a)
            neg = [x for x in CONTRACTS if x["customer"] == code and x["kind"] == "renewal" and x["start"] == a]
            if neg:
                stage = "Closed won - verlengd" if a <= D(2027, 1, 31) else stage
                close = neg[0]["signed"] + TD(days=1)
                extra["term_months"] = neg[0]["term"]
                amt = q2(neg[0]["monthly"] * 12)
            dl = add_deal(code, "Renewals", f"{c['hubspot_name']} - verlenging {a.year}", stage, amt, close,
                          created, c["csm"], "existingbusiness", extra)
            if code == "C080" and a == D(2025, 9, 1):
                pass
        a = add_m(a, 12)
    # expansion deals for upsells
    for x in CONTRACTS:
        if x["customer"] == code and x["kind"] == "upsell":
            amt = q2(x["monthly"] * 12)
            add_deal(code, "Expansion", f"{c['hubspot_name']} - uitbreiding {x['start']:%m-%Y}", "Closed won", amt,
                     x["signed"], x["signed"] - TD(days=R("ex", code).randint(20, 60)), c["owner"],
                     "existingbusiness", dict(contract_start=x["start"]))

# hand-set CRM states
for dl in DEALS:
    code = dl["customer"]
    if dl["pipeline"] != "Renewals":
        continue
    if code == "C080" and dl["renewal_date"] == D(2026, 9, 1):
        dl.update(stage="Closed lost - opgezegd", close_date=D(2026, 6, 15), closed_lost_reason="Opzegging door klant",
                  trap="T06")
    if code == "C043" and dl["renewal_date"] == D(2026, 10, 1):
        dl.update(stage="Closed lost - opgezegd", close_date=D(2026, 8, 21),
                  closed_lost_reason="Opzegging door klant", trap="T16")
    if code == "C001" and dl["renewal_date"] == D(2026, 9, 1):
        dl.update(close_date=D(2026, 8, 28), trap="T01")
    if code == "C091" and dl["renewal_date"] == D(2027, 1, 1):
        dl.update(close_date=D(2027, 3, 31), renewal_date=D(2027, 4, 1), stage="Upcoming (120 dagen)", trap="T15",
                  hs_amount_note="contract end date typed as 31-03-2027 in HubSpot; the contract ends 31-12-2026")
# Rijnstreek: a second renewal deal created by hand by the CSM next to the workflow's deal
_rj = next(dl for dl in DEALS if dl["customer"] == "C005" and dl["pipeline"] == "Renewals"
           and dl["renewal_date"] == D(2026, 7, 1))
_rj2 = dict(_rj)
_rj2.update(id=deal_id("C005", "dup"), name="Verlenging Rijnstreek Zorg 2026-2027", created=D(2026, 5, 20),
            close_date=D(2026, 6, 30), trap="T25")
_rj["trap"] = "T25"
DEALS.append(_rj2)
# open new-business pipeline at 30 Nov (prospects that are not customers): a few deals for realism
PROSPECTS = [("Zorggroep Noorderbreedte", "zorg", "NL", "Leeuwarden", 1450, "Offerte verstuurd"),
             ("Kinderopvang Klimop", "kinderopvang", "NL", "Amersfoort", 260, "Demo gegeven"),
             ("Retailgroep Vermeer", "retail", "NL", "Rotterdam", 1900, "Onderhandeling"),
             ("Hotel Zeeduin", "horeca", "NL", "Zandvoort", 180, "Closed lost"),
             ("Logistik Rheinland GmbH", "logistiek", "DE", "Düsseldorf", 820, "Discovery"),
             ("Thuiszorg Oost-Brabant", "zorg", "NL", "Oss", 690, "Contract verstuurd"),
             ("Cleanteam Benelux", "facilitair", "BE", "Antwerpen", 1100, "Closed lost"),
             ("Sportfondsen Midden", "cultuur", "NL", "Utrecht", 240, "Offerte verstuurd")]
PROSPECT_ROWS = []
for i, (nm, ind, cc, city, users, stage) in enumerate(PROSPECTS):
    r = R("prospect", nm)
    cid = str(5000000000 + r.randint(9 * 10**8, 9 * 10**8 + 90000000))
    PROSPECT_ROWS.append(dict(hubspot_id=cid, name=nm, industry=ind, country=cc, city=city, users=users,
                              domain=slug(nm)[:20] + "." + cc.lower(), owner=r.choice(AES)))
    amt = q2(Decimal(users) * list_price("Professional", 2026, users) * 12)
    DEALS.append(dict(id=deal_id("prospect", nm), customer=None, company_id=cid, company=nm, pipeline="New Business",
                      name=f"{nm} - nieuw", stage=stage, amount=amt,
                      close_date=D(2026, r.randint(6, 11), r.randint(1, 28)) if stage == "Closed lost" else
                      D(2026, 12, 15) + TD(days=r.randint(0, 80)), created=D(2026, r.randint(5, 10), r.randint(1, 28)),
                      owner=PROSPECT_ROWS[-1]["owner"], deal_type="newbusiness", contract_start=None, term_months=None,
                      closed_lost_reason=("Prijs te hoog" if stage == "Closed lost" else None), renewal_date=None,
                      hs_amount_note=None, trap=None))
DEALS.sort(key=lambda d_: (d_["created"], d_["id"]))

# HubSpot tickets (Service Hub): escalations; open ones at 30 Nov feed Persona B's question
TICKETS = []
_tk_spec = [
    ("C001", D(2026, 6, 4), D(2026, 7, 21), "Roosters worden niet gepubliceerd na wijziging cao-regels", "Hoog", "Bug"),
    ("C001", D(2026, 6, 18), D(2026, 8, 12), "Escalatie: dienstruil werkt niet over locaties heen", "Urgent", "Bug"),
    ("C091", D(2026, 11, 12), None, "Export naar salarisadministratie mist toeslaguren", "Hoog", "Integratie"),
    ("C005", D(2026, 11, 3), None, "Planning-app traag bij > 400 diensten per week", "Hoog", "Performance"),
    ("C044", D(2026, 10, 27), D(2026, 11, 9), "Nieuwe vestiging Drachten toevoegen", "Normaal", "Vraag"),
    ("C101", D(2026, 6, 9), D(2026, 6, 12), "Storing: app niet bereikbaar tijdens opbouw festival", "Urgent", "Storing"),
    ("C043", D(2026, 8, 25), None, "Klant betwist verlenging contract (zie mail Milan)", "Hoog", "Contract"),
    ("C083", D(2026, 11, 18), None, "SSO-koppeling Azure AD faalt voor nieuwe medewerkers", "Hoog", "Integratie"),
    ("C012", D(2026, 11, 24), None, "Verlofsaldo's kloppen niet na jaarovergang-test", "Normaal", "Bug"),
    ("C063", D(2026, 10, 30), None, "Klant overweegt overstap: ontevreden over support-responstijd", "Urgent", "Escalatie"),
    ("C140", D(2026, 9, 14), D(2026, 10, 2), "Invoice indexation question", "Normaal", "Facturatie"),
    ("C110", D(2026, 9, 3), None, "Facturen met Nederlandse btw (moet verlegd zijn)", "Hoog", "Facturatie"),
    ("C004", D(2026, 10, 6), None, "Klacht indexatie 2026 (toezegging in gesprek)", "Normaal", "Facturatie"),
    ("C061", D(2026, 10, 12), None, "Herinneringen voor betaalde factuur", "Normaal", "Facturatie"),
    ("C022", D(2026, 11, 20), None, "Koppeling met ONS-dossier valt dagelijks uit", "Hoog", "Integratie"),
]
for i, (code, op, cl, subj, prio, cat) in enumerate(_tk_spec):
    TICKETS.append(dict(id=str(4100000000 + R("ticket", i).randint(10**6, 9 * 10**7)), customer=code,
                        company=CUSTOMERS[code]["hubspot_name"], company_id=CUSTOMERS[code]["hubspot_id"],
                        subject=subj, priority=prio, category=cat, created=op, closed=cl,
                        status="Gesloten" if cl else "Open", owner=("tw12" if cat in ("Bug", "Storing", "Performance",
                                                                                       "Integratie") else CUSTOMERS[code]["csm"])))
# routine support tickets (noise), closed within days
for i in range(140):
    r = R("tick", i)
    code = r.choice(sorted(CUSTOMERS))
    if CUSTOMERS[code]["churn"] and CUSTOMERS[code]["churn"] < D(2026, 6, 1):
        continue
    op = D(2026, 6, 1) + TD(days=r.randint(0, 182))
    if op < CUSTOMERS[code]["since"]:
        continue
    subj, cat = r.choice([("Gebruiker kan niet inloggen", "Vraag"), ("Ruilverzoek blijft hangen", "Bug"),
                          ("Hoe stel ik een nieuwe dienstsoort in?", "Vraag"), ("Rapportage uren per afdeling", "Vraag"),
                          ("Push-notificaties komen niet aan (iOS)", "Bug"), ("Extra beheerder toevoegen", "Vraag"),
                          ("Feestdagen 2027 inladen", "Vraag"), ("CSV-export geeft verkeerde datumnotatie", "Bug"),
                          ("Wachtwoord-reset werkt niet", "Vraag"), ("Toeslagregels zondagdiensten", "Vraag")])
    cl = op + TD(days=r.randint(0, 6))
    TICKETS.append(dict(id=str(4100000000 + R("ticketn", i).randint(10**6, 9 * 10**7)), customer=code,
                        company=CUSTOMERS[code]["hubspot_name"], company_id=CUSTOMERS[code]["hubspot_id"],
                        subject=subj, priority=r.choice(["Laag", "Normaal", "Normaal"]), category=cat, created=op,
                        closed=cl if cl <= D(2026, 11, 30) else None,
                        status="Gesloten" if cl <= D(2026, 11, 30) else "Open", owner="tw12"))
TICKETS.sort(key=lambda t: (t["created"], t["id"]))

# ---------------------------------------------------------------- MRR (contract vs Stripe) per month
MRR = []
for (y, m) in months(2025, 1, 2026, 11):
    day = D(y, m, 1)
    for code, c in sorted(CUSTOMERS.items()):
        if day < c["since"] or (c["churn"] and day > c["churn"]):
            continue
        hist = [h for h in c["state_hist"] if h[0] <= day]
        if not hist:
            continue
        con, stp = hist[-1][1], hist[-1][2]
        mc, ms = monthly(con), monthly(stp)
        # what Stripe really bills that month (coupons, cancellations, duplicates)
        billed = ms
        if code == "C040":
            billed = q2(ms * Decimal("0.8"))
        if code == "C101" and (y, m) in ((2026, 7), (2026, 8)):
            billed = ZERO
        if code == "C001" and day >= D(2026, 9, 1):
            billed = ZERO
        if code == "C081" and day >= D(2026, 8, 1):
            billed = ZERO if day >= D(2026, 10, 15) else billed
        if code == "C060" and D(2026, 4, 1) <= day < D(2026, 10, 1):
            billed = ms * 2
        contract = mc
        if code == "C040" and day < D(2026, 6, 1):
            contract = q2(mc * Decimal("0.8"))
        if code == "C101" and (y, m) in ((2026, 7), (2026, 8)):
            contract = ZERO
        if code == "C080" and day >= D(2026, 9, 1):
            contract = ZERO
        if code == "C081" and day >= D(2026, 10, 15):
            contract = ZERO
        MRR.append(dict(month=f"{y}-{m:02d}", customer=code, contract_mrr=contract, stripe_mrr=billed,
                        diff=billed - contract))
# C081 ends; C080 contract ended 31 Aug but billed on

# ---------------------------------------------------------------- facts (traps) and the story
fact("T01", "C001", D(2026, 8, 28), "renewal without billing",
     "Renewal signed (Order Form 27 Aug 2026, 24 months from 1 Sep 2026) and closed won in HubSpot on 28 Aug, but the "
     "Stripe subscription had been set to cancel at period end on 3 Jul and ended on 31 Aug: no invoice since",
     "HubSpot deals (Renewals), DocuSign Order Form, Stripe subscriptions (canceled), no Stripe invoice after Sep 2025",
     "Renewed but not billed: annual invoice of 1 Sep 2026 missing", "Has a renewal deal so it is billed",
     next(q2(x["monthly"] * 12) for x in CONTRACTS if x["customer"] == "C001" and x["kind"] == "renewal"))
_dn = [i for i in INVOICES if i.get("trap") == "T06"]
fact("T06", "C080", D(2026, 6, 12), "billed after notice",
     "Hotelgroep Duinrand gave written notice by e-mail on 12 Jun 2026 (term end 31 Aug 2026, notice of two months "
     "respected); HubSpot renewal closed lost on 15 Jun; Stripe kept charging every month by SEPA",
     "Gmail (Eva Meijer), HubSpot deals, Stripe invoices/charges Sep-Nov 2026",
     "Invoices of Sep, Oct and Nov 2026 must be credited and refunded", "Active subscription, paid on time",
     sum((i["total"] for i in _dn), ZERO))
_wd = [i for i in INVOICES if i.get("trap") == "T03"]
fact("T02", "C060", None, "CRM points to the wrong Stripe customer",
     "HubSpot's custom property 'Stripe customer ID' is filled in for about half of the companies only; for Waalhaven it "
     "still holds the old cus_ (billing moved to the second customer in April 2026); for the Heuvelrug foundations it is "
     "empty because the payer is the shared service centre", "HubSpot companies export vs Stripe customers",
     "Match on name, VAT number or subscription, not on the CRM property", "No Stripe customer = not billed")
fact("T09", None, None, "names differ per system",
     "The same customer has a trade name in HubSpot, the name typed at checkout in Stripe and the legal name in Exact, "
     "often reordered ('Zorggroep Eemhorst (Stichting)'), abbreviated ('Stg.', 'BV') or a holding name ('BZ Retail "
     "Holding B.V.' for Brood & Zo; 'Kuipers & Zn. Transportbedrijf B.V.' in Exact)", "clientes.csv (all name columns)",
     "Match through VAT number, KvK, IBAN or e-mail domain", "Different names = different customers")
fact("T03", "C060", D(2026, 9, 18), "duplicate Stripe customer",
     "Two Stripe customers for Waalhaven Logistics (the renewal was set up on a new customer on 24 Mar 2026 and the old "
     "subscription kept running): April and July 2026 quarters billed twice; both refunded on 24 Sep 2026, only July "
     "with a credit note",
     "Stripe customers/subscriptions/invoices/refunds, Gmail finance@, Exact debiteuren (two debtors)",
     "Double billing of 2 quarters, refunded; Exact still shows the April duplicate as open on the old debtor",
     "Two customers, two contracts", sum((i["total"] for i in _wd), ZERO))
_kr = [i for i in INVOICES if i["customer"] == "C030" and i["created"] >= D(2026, 7, 1)]
fact("T04", "C030", D(2026, 7, 1), "discount not applied",
     "Order Form: 12% discount (EUR 5.38 per user); Stripe bills list price EUR 6.12",
     "DocuSign Order Form, Stripe subscription price, invoices Jul and Oct 2026",
     "Overbilled since July 2026", "Invoice matches the price list", sum((i["diff_total"] for i in _kr), ZERO))
_vw = [i for i in INVOICES if i["customer"] == "C040" and i["created"] == D(2026, 6, 1)]
fact("T05", "C040", D(2026, 6, 1), "discount applied too long",
     "Order Form: 20% introductory discount in the first contract year only; the Stripe coupon is 'forever', so the "
     "renewal invoice of 1 Jun 2026 still carries 20% off",
     "DocuSign Order Form, Stripe invoice and subscription (coupon)", "Underbilled on the 2026-2027 invoice",
     "Coupon on the subscription, so it is agreed", sum((i["diff_total"] for i in _vw), ZERO))
_vs = [i for i in INVOICES if i["customer"] == "C003" and i["created"] >= D(2026, 8, 1)]
fact("T07", "C003", D(2026, 7, 14), "upsell not in Stripe",
     "Upsell Order Form signed 14 Jul 2026 (1,250 users and Urenregistratie from 1 Aug 2026), closed won in HubSpot "
     "(Expansion), never set up in Stripe", "DocuSign, HubSpot deals (Expansion), Stripe subscription/invoices",
     "Underbilled every month from August 2026", "No upsell billed so no upsell sold",
     sum((i["diff_total"] for i in _vs), ZERO))
_gl = [i for i in INVOICES if i.get("trap") == "T08"]
fact("T08", "C081", D(2026, 10, 15), "uncollectible still open in Exact",
     "Restaurantgroep De Gouden Leeuw: SEPA debits of Aug, Sep and Oct 2026 failed; bankruptcy 6 Oct 2026; Stripe "
     "marked the invoices uncollectible on 15 Oct; Exact still shows them open at 30 Nov",
     "Stripe invoices/charges, Exact openstaande posten, Gmail (curator), Slack #finance-ops",
     "Receivable to write off / claim with the curator", "Open receivables that will be collected",
     sum((i["total"] for i in _gl), ZERO))
for (code, anniv) in sorted(INDEX_SKIPPED):
    invs = [i for i in INVOICES if i["customer"] == code and i["created"] >= anniv]
    fact("T10", code, anniv, "indexation not applied",
         f"Contract indexes yearly ({next(x['index'] for x in CONTRACTS if x['customer'] == code)}); anniversary "
         f"{anniv:%d-%m-%Y} billed at the old price", "DocuSign agreement, Drive 'Indexatie 2026', Stripe prices",
         "Underbilled since the anniversary", "Price unchanged, nothing to check",
         sum((i["diff_total"] for i in invs), ZERO))
_tr = [i for i in INVOICES if i["customer"] == "C140" and i["created"] == D(2026, 6, 1)]
fact("T11", "C140", D(2026, 6, 1), "indexation above cap",
     "Order Form caps indexation at 3.0%; the 2026 indexation applied the full CAO index",
     "DocuSign Order Form, Stripe invoice Jun 2026", "Overbilled", "Indexed as the agreement says",
     sum((i["diff_total"] for i in _tr), ZERO))
fact("T12", "C100", D(2026, 10, 20), "indexation on a fixed price",
     "Order Form fixes the price for 36 months; Stripe indexed the 1 Oct 2026 invoice; customer complained on 14 Oct; "
     "credit note of 20 Oct sits on the customer balance; the subscription price is still the indexed one",
     "DocuSign Order Form, Stripe invoice + credit note, Gmail", "Credited, but the price must be put back",
     "Paid invoice, no issue", _tk["credited"])
fact("T13", "C044", D(2026, 9, 15), "proration vs deal amount",
     "Upsell of 120 users on 15 Sep 2026: Stripe invoiced a prorated amount until 31 Mar 2027; HubSpot shows the full "
     "annual increase", "HubSpot Expansion deal, Stripe invoice (subscription_update)",
     "Both are right: proration for the rest of the term", "Stripe underbilled the upsell",
     next(i["total"] for i in INVOICES if i["customer"] == "C044" and i["billing_reason"] == "subscription_update"))
_md = [i for i in INVOICES if i["customer"] == "C062" and i["billing_reason"] == "subscription_create"]
fact("T14", "C062", D(2026, 9, 1), "implementation billed twice / CRM amount",
     "DC Moerdijk-Zuid: implementation EUR 12,000 invoiced manually on 25 Aug 2026 and again on the first subscription "
     "invoice of 1 Sep 2026 (both paid); HubSpot deal amount is list price without the 8% discount",
     "Stripe invoices, DocuSign Order Form, HubSpot deal", "EUR 12,000 + VAT to credit; contract ACV is the Order Form's",
     "HubSpot amount is the contract value", q2(Decimal(12000) * Decimal("1.21")))
fact("T15", "C091", D(2026, 12, 31), "renewal date wrong in CRM",
     "Wachtpost Beveiliging: contract term ends 31 Dec 2026 (renews 1 Jan 2027); HubSpot contract end date 31 Mar 2027",
     "DocuSign agreement (start 1 Jan 2024, 36 months), HubSpot deal", "Renews within 90 days, with an open escalation",
     "Renewal not until April 2027")
_vb = [i for i in INVOICES if i.get("trap") == "T16"]
fact("T16", "C043", D(2026, 8, 20), "late notice, renewal binding",
     "Verbeek Mode gave notice on 20 Aug 2026, after the deadline of 31 Jul 2026 (two months before 30 Sep); the "
     "contract renewed until 30 Sep 2027; HubSpot closed lost; Stripe invoice of 1 Oct 2026 unpaid and disputed",
     "Gmail (Milan van Dijk), DocuSign agreement, HubSpot, Stripe", "Renewal valid; receivable due",
     "Customer churned", sum((i["total"] for i in _vb), ZERO))
_gap = [i for i in INVOICES if i.get("exact_synced") is False]
fact("T17", None, D(2026, 10, 8), "invoices missing in Exact",
     "Stripe connector token expired from 6 to 8 Oct 2026: the invoices finalised on those days are not in Exact",
     "Stripe invoices vs Exact verkoopboek", "Missing in Exact; revenue and receivables understated",
     "Exact is complete", sum((i["total"] for i in _gap), ZERO))
for i in _gap:
    i["trap"] = i["trap"] or "T17"
fact("T18", "C006", D(2026, 3, 1), "two debtors for one customer",
     "Gooi & Vecht (formerly Zorgcentra Gooiland) has two Exact debtors after the renaming; the March 2026 payment was "
     "matched to the new debtor, so the old debtor shows the invoice open and the new one an unapplied payment",
     "Exact debiteuren and openstaande posten", "Net zero: nothing outstanding", "Overdue invoice of Gooiland")
_wa = [r_ for r_ in REFUNDS if not r_["booked_in_exact"]]
fact("T19", "C060", D(2026, 9, 24), "refund without credit note",
     "The April duplicate was refunded on the charge without a Stripe credit note, so Exact got the refund (receivable "
     "re-opened) but never a credit: revenue overstated and an open item on the old debtor",
     "Stripe refunds, Exact openstaande posten", "Credit note to book in Exact", "Customer owes the amount",
     sum((r_["amount"] for r_ in _wa), ZERO))
_ah = [i for i in INVOICES if i["customer"] == "C110" and i["tax_rate"] > 0]
fact("T20", "C110", D(2026, 9, 3), "VAT instead of reverse charge",
     "Logistiek Antwerpen Haven (BE) was created in Stripe without its VAT id: May-Aug 2026 invoices carry 21% Dutch "
     "VAT instead of reverse charge; fixed from 4 Sep; no credit notes yet", "Stripe invoices, Gmail finance@, BTW-aangifte",
     "4 invoices to credit and re-issue without VAT", "VAT charged correctly", sum((i["tax"] for i in _ah), ZERO))
fact("T21", "C131", D(2026, 7, 24), "no signed DPA",
     "Hotel Am Stadtpark Münster signed the agreement and Order Form, but declined the DPA envelope (wanted a German "
     "AVV) and no DPA was signed afterwards", "DocuSign (declined envelope certificate), Gmail (Milan)",
     "Customer processing personal data without a signed DPA", "Standard envelope includes the DPA")
fact("T22", "C101", D(2026, 6, 24), "agreement only in e-mail/Slack",
     "Polderpop: two free months (Jul-Aug 2026) as compensation for the outage of 9 Jun, agreed by Lotte Mulder by "
     "e-mail and in Slack; Stripe coupon 100% for 2 months; no contract amendment", "Gmail (Lotte), Slack, Stripe invoices",
     "EUR 0 invoices are agreed", "Billing error / unpaid months")
_lb = [i for i in INVOICES if i["customer"] == "C042" and i["created"] == D(2026, 7, 1)]
fact("T23", "C042", D(2026, 7, 1), "ramp price not applied",
     "Drogisterij Lindeboom: Order Form with price ramp (EUR 5.80 year 1, EUR 6.40 year 2); Stripe kept EUR 5.80 on the "
     "1 Jul 2026 annual invoice", "DocuSign Order Form, Stripe invoice", "Underbilled",
     "Same price as last year, as agreed", sum((i["diff_total"] for i in _lb), ZERO))
fact("T24", "C007|C008|C009", None, "one payer for three CRM companies",
     "De Bremhorst, Zonnehof Leersum and Thuiszorg Heuvelrug are three HubSpot companies billed under one Stripe "
     "customer and one Exact debtor (Zorgadministratie Utrechtse Heuvelrug B.V.)",
     "HubSpot companies, Stripe customer with three subscriptions, Exact debtor", "Match by subscription",
     "No Stripe customer for these companies")
fact("T25", "C005", D(2026, 6, 30), "duplicate renewal deal",
     "Rijnstreek Zorg has two closed-won renewal deals for 2026 (workflow and manual)", "HubSpot deals",
     "One renewal", "Two renewals / double ARR", _rj["amount"])
fact("T26", "C004", D(2026, 9, 10), "promise only in a call",
     "Het Baken: in the renewal call of 10 Sep 2026 the CSM said indexation would be skipped this year; the contract "
     "indexes and Stripe indexed the 1 Oct invoice; the customer complains on 5 Oct", "Zoom transcript, Gmail, Stripe",
     "Contract allows indexation; the verbal promise needs a decision", "Indexation agreed and applied")
fact("T27", "C061", D(2026, 8, 4), "paid outside Stripe",
     "Transportbedrijf Kuipers paid the 1 Jul 2026 invoice to Tulpwerk's own bank account on 4 Aug; Exact shows it paid, "
     "Stripe still open and sending reminders", "Stripe invoices, Exact bank journal, Gmail finance@, Slack",
     "Paid; mark 'paid out of band' in Stripe", "Overdue invoice", _ku["total"])
fact("T28", None, None, "permissions",
     "Salary overview (Drive/HR), board decks and cap table (Drive/Bestuur) and the Slack DM between Femke Visser "
     "and Anouk Dekker about salary increases are restricted", "Drive Bestuur, HR, Slack DMs",
     "Only Full access / HR / Finance as the organigram says", "Visible to everyone")

EVENTOS = [
    (D(2026, 6, 1), "Van Wijk Supermarkten renews; Stripe keeps the 20% introductory coupon (T05)"),
    (D(2026, 6, 1), "Seniorenresidenz Traunsee indexed above its 3% cap (T11)"),
    (D(2026, 6, 1), "Revalidatie Twente-Zuid goes live (new customer)"),
    (D(2026, 6, 4), "Eemhorst escalation: rosters not published after CAO rule change"),
    (D(2026, 6, 9), "Outage during Polderpop festival set-up"),
    (D(2026, 6, 12), "Hotelgroep Duinrand gives notice by e-mail (end 31 Aug 2026) (T06)"),
    (D(2026, 6, 24), "Lotte grants Polderpop two free months (T22)"),
    (D(2026, 7, 1), "Kleine Reus Kinderopvang and Sportcentrum Hoograven go live; Kleine Reus billed without its 12% discount (T04)"),
    (D(2026, 7, 1), "Lindewaerde anniversary: indexation not applied (T10); Lindeboom ramp step not applied (T23)"),
    (D(2026, 7, 3), "Eemhorst subscription set to cancel at period end in Stripe"),
    (D(2026, 7, 14), "Thuiszorg Vechtstreek signs upsell; never set up in Stripe (T07)"),
    (D(2026, 7, 24), "Hotel Am Stadtpark Münster declines the DPA (T21)"),
    (D(2026, 7, 31), "Brood & Zo churns (term end)"),
    (D(2026, 8, 1), "Hotel Am Stadtpark Münster goes live; De Gouden Leeuw's SEPA debits start failing"),
    (D(2026, 8, 4), "Kuipers pays the July invoice to the bank account, not to Stripe (T27)"),
    (D(2026, 8, 20), "Verbeek Mode gives notice after the deadline (T16)"),
    (D(2026, 8, 27), "Eemhorst signs a 24-month renewal; Stripe subscription ends 31 Aug (T01)"),
    (D(2026, 9, 1), "DC Moerdijk-Zuid and Brussels Care Network go live; Moerdijk implementation billed twice (T14)"),
    (D(2026, 9, 1), "Bouwmarkt Hoekstra anniversary: indexation not applied (T10)"),
    (D(2026, 9, 3), "Logistiek Antwerpen Haven complains about Dutch VAT on its invoices (T20)"),
    (D(2026, 9, 15), "Fietsenhuis Brandsma upsell, prorated (T13)"),
    (D(2026, 9, 18), "Waalhaven reports double billing; refunds on 24 Sep (T03, T19)"),
    (D(2026, 10, 1), "Pflegedienst Rheinaue anniversary: indexation not applied (T10); Theater De Kroon indexed on a fixed price (T12)"),
    (D(2026, 10, 1), "Zorgcollectief IJsselland goes live"),
    (D(2026, 10, 6), "De Gouden Leeuw declared bankrupt; Stripe-Exact connector down 6-8 Oct (T17)"),
    (D(2026, 10, 15), "De Gouden Leeuw invoices marked uncollectible in Stripe (T08)"),
    (D(2026, 10, 20), "Credit note to Theater De Kroon (T12)"),
    (D(2026, 11, 1), "Glansrijk anniversary: indexation not applied (T10); Kristal Schoonmaak goes live"),
    (D(2026, 11, 12), "Wachtpost Beveiliging escalation (renews 1 Jan 2027, HubSpot says April) (T15)"),
    (D(2026, 11, 30), "End of data"),
]


# ---------------------------------------------------------------- write
def fmt(v):
    if isinstance(v, Decimal):
        return str(v.quantize(Q2)) if v.as_tuple().exponent <= -2 or v == v.to_integral() else str(v)
    return v


def out(name, rows_, fields=None):
    rows2 = [{k: fmt(v) for k, v in r_.items()} for r_ in rows_]
    return write_csv(OUT, name, rows2, fields)


os.makedirs(OUT, exist_ok=True)
KEEP_FILES = {"README.md", "contratos_documentos.csv", "stripe_documentos.csv", "drive_documentos.csv", "correos.csv",
              "slack_mensajes.csv", "llamadas.csv"}      # written by hand or by the DATOS generator
for f_ in os.listdir(OUT):
    if not f_.startswith("organigrama") and f_ not in KEEP_FILES:
        os.remove(os.path.join(OUT, f_))

write_json(OUT, "empresa.json", {**COMPANY, "people_not_in_org_chart": [
    {k: PEOPLE[p][k] for k in ("id", "name", "title_local", "title_en", "reports_to", "email", "since")}
    for p in PEOPLE if PEOPLE[p].get("extra")], "shared_service_centre": SSC})
out("personas.csv", [dict(id=p["id"], name=p["name"], title_local=p["title_local"], title_en=p["title_en"],
                          reports_to=p["reports_to"], email=p["email"], in_org_chart=not p.get("extra"))
                     for p in PEOPLE.values()])
out("indices.csv", [dict(month=f"{y}-{m:02d}", cpi_yoy_pct=CPI.get((y, m)), cao_wages_yoy_pct=CAO.get((y, m)))
                    for (y, m) in months(2019, 1, 2026, 10)])
out("precios.csv", [dict(year=yy, item=it, kind="plan" if it in PLAN_PRICE else "per user" if it in ADDON_USER else
                         "flat per month", tier_1_250=list_price(it, yy, 100), tier_251_1000=list_price(it, yy, 500)
                         if it in PLAN_PRICE else None, tier_1001_2500=list_price(it, yy, 1500) if it in PLAN_PRICE
                         else None, tier_2501_plus=list_price(it, yy, 3000) if it in PLAN_PRICE else None,
                         sku=SKU.get(it), stripe_product=PRODUCT_ID[it])
                    for yy in YEARS for it in list(PLAN_PRICE) + list(ADDON_USER) + list(ADDON_FLAT)])
CLI_ROWS = []
for code, c in sorted(CUSTOMERS.items()):
    status = "active"
    if c["churn"]:
        status = f"churned {c['churn']}"
    if code == "C080":
        status = "terminated 2026-08-31 (still billed)"
    if code == "C081":
        status = "bankrupt 2026-10-06"
    CLI_ROWS.append(dict(
        code=code, hubspot_name=c["hubspot_name"], legal_name=c["legal_name"], stripe_name=c["stripe_name"],
        exact_name=c["exact_name"], former_name=c.get("former_name"), industry=c["industry"], country=c["country"],
        city=c["city"], postcode=c["postcode"], street=c["street"], language=c["language"], domain=c["domain"],
        vat_id=c["vat_id"], company_reg=c["company_reg"], iban=c["iban"], customer_since=c["since"],
        initial_term_months=c["term"], msa_version=c["msa"], plan=c["plan"], users_at_signing=c["users"],
        users_now=c["final_contract"][c["plan"]]["qty"], addons="|".join(c["addons"]),
        billing_interval_months=c["interval"], payment_method=c["pay"], discount_pct=c["disc"],
        account_owner=c["owner"], csm=c["csm"], payment_behaviour=c["behaviour"], status=status,
        hubspot_company_id=c["hubspot_id"], stripe_customer_ids="|".join(
            x for x in [c["stripe_customer"], c.get("stripe_customer_2")] if x),
        exact_debtor_codes="|".join(sorted({EXACT_DEBTOR[c["stripe_customer"]]} |
                                           ({EXACT_DEBTOR[c["stripe_customer_2"]]} if c.get("stripe_customer_2") else set())
                                           | ({GV_NEW_DEBTOR} if code == "C006" else set()))),
        billed_via=("Zorgadministratie Utrechtse Heuvelrug B.V." if c["group"] else None),
        invoice_prefix=c["invoice_prefix"], contract_mrr_nov_2026=next(
            (x["contract_mrr"] for x in MRR if x["customer"] == code and x["month"] == "2026-11"), ZERO),
        stripe_mrr_nov_2026=next((x["stripe_mrr"] for x in MRR if x["customer"] == code and x["month"] == "2026-11"),
                                 ZERO)))
out("clientes.csv", CLI_ROWS)
out("contactos.csv", CONTACTS)
out("contratos.csv", sorted(CONTRACTS, key=lambda x: (x["signed"], x["id"])))
out("indexaciones.csv", [s for s in PRICE_STEPS if s["anniversary"] >= D(2025, 1, 1)])
SUB_ROWS = []
for s in sorted(SUBS.values(), key=lambda s: (s["created"], s["id"])):
    c = CUSTOMERS[s["customer"]]
    its = s["items"] or {}
    SUB_ROWS.append(dict(id=s["id"], customer=s["customer"], stripe_customer=s["stripe_customer"], created=s["created"],
                         start=s["start"], interval_months=s["interval"], status=s["status"],
                         cancel_at_period_end=s["cancel_at_period_end"], canceled_at=s["canceled_at"],
                         ended_at=s["ended_at"], collection_method=s["collection"], coupon=s["coupon"],
                         items="|".join(f"{k}:{v['qty']}x{v['unit']}" for k, v in its.items()),
                         monthly_amount=monthly(its), note=s["note"]))
out("stripe_suscripciones.csv", SUB_ROWS)
KEEP = [i for i in INVOICES if i["created"] >= KEEP_FROM]
KEEP_IDS = {i["id"] for i in KEEP}
out("stripe_facturas.csv", [{k: v for k, v in i.items()} for i in KEEP],
    ["id", "number", "customer", "stripe_customer", "subscription", "created", "period_start", "period_end",
     "billing_reason", "subtotal", "discount", "coupon", "net", "tax_rate", "tax", "total", "expected_net",
     "expected_tax", "expected_total", "diff_total", "collection", "pay_method", "due", "status", "paid_at",
     "amount_paid", "time", "exact_no", "exact_synced", "trap", "note"])
out("stripe_facturas_lineas.csv", [l for l in LINES if l["invoice"] in KEEP_IDS])
out("stripe_cobros.csv", [ch for ch in CHARGES if ch["created"] >= KEEP_FROM or (ch["succeeded_at"] or D(2000, 1, 1)) >= KEEP_FROM])
out("stripe_reembolsos.csv", REFUNDS)
out("stripe_notas_credito.csv", CREDIT_NOTES)
out("stripe_payouts.csv", [p for p in PAYOUTS if p["created"] >= KEEP_FROM])
out("stripe_balance.csv", [b for b in BAL if b["created"] >= KEEP_FROM])
out("hubspot_deals.csv", DEALS)
out("hubspot_line_items.csv", LINE_ITEMS)
out("hubspot_tickets.csv", TICKETS)
out("hubspot_prospects.csv", PROSPECT_ROWS)
out("exact_deudores.csv", DEBTORS)
out("exact_acreedores.csv", [dict(code=s[0], name=s[1], country=s[2], vat_mode=s[3], gl=s[4], description=s[7])
                             for s in SUPPLIERS])
out("exact_ventas.csv", sorted([x for x in EXACT_SALES if x["date"] >= D(2025, 1, 1)], key=lambda s: (s["date"], s["exact_no"])))
out("exact_compras.csv", EXACT_PURCH)
out("exact_diario_2026.csv", JOURNAL_2026)
OI_ROWS = [dict(month=k, **x) for k, v in OPEN_ITEMS.items() for x in v]
out("exact_openstaande_posten.csv", OI_ROWS)
out("btw_aangifte.csv", BTW)
out("nominas.csv", PAYROLL)
out("mrr_mensual.csv", MRR)
out("hechos.csv", FACTS)
out("eventos.csv", [dict(fecha=d_, evento=e) for d_, e in EVENTOS])


# ---------------------------------------------------------------- summary (checked against the ficha)
def s_(xs):
    return sum(xs, ZERO)


active_end = [c for c in CUSTOMERS.values() if c["since"] <= D(2026, 11, 30)
              and not (c["churn"] and c["churn"] < D(2026, 11, 30)) and c["code"] not in ("C080", "C081")]
mrr_nov = s_(x["contract_mrr"] for x in MRR if x["month"] == "2026-11")
mrr_may = s_(x["contract_mrr"] for x in MRR if x["month"] == "2026-05")
rev25 = s_(i["net"] for i in INVOICES if i["created"].year == 2025)
inv_p = [i for i in INVOICES if P_START <= i["created"] <= P_END]
renew_won = [dl for dl in DEALS if dl["pipeline"] == "Renewals" and dl["stage"].startswith("Closed won")
             and P_START <= dl["close_date"] <= P_END]


def renewal_charge(dl):
    """Status of the first Stripe invoice of the renewed term."""
    code = dl["customer"]
    a = dl["renewal_date"]
    invs = [i for i in INVOICES if i["customer"] == code and i["period_start"] == a
            and i["billing_reason"] in ("subscription_cycle", "subscription_create")]
    if not invs:
        return "no invoice", None
    i = invs[0] if len(invs) == 1 else next((x for x in invs if x["status"] == "paid"), invs[0])
    chs = [ch for ch in CHARGES if ch["invoice"] == i["id"] and ch["status"] == "succeeded"]
    return ("charged" if chs else f"invoice {i['status']}"), i


SAMPLE = []
for dl in sorted(renew_won, key=lambda d_: (d_["customer"], d_["close_date"])):
    if dl["renewal_date"] > P_END:
        continue
    st, i = renewal_charge(dl)
    if st != "charged":
        SAMPLE.append(dict(customer=dl["customer"], company=dl["company"], deal=dl["id"], close=dl["close_date"],
                           renewal=dl["renewal_date"], status=st, invoice=i["number"] if i else None,
                           total=i["total"] if i else None, due=i["due"] if i else None,
                           overdue=(i["due"] < P_END) if i else None))
# persona B: renewals between 8 Dec 2026 and 7 Mar 2027 with open escalations (High/Urgent) or unpaid invoices
win0, win1 = D(2026, 12, 8), D(2027, 3, 7)
PB = []
for code, c in sorted(CUSTOMERS.items()):
    if (c["churn"] and c["churn"] < D(2026, 11, 30)) or code in ("C080", "C081"):
        continue
    a = add_m(c["since"], c["term"])
    while a < win0:
        a = add_m(a, 12)
    true_renewal = a if a <= win1 else None
    esc = [t for t in TICKETS if t["customer"] == code and t["status"] == "Open" and t["priority"] in ("Hoog", "Urgent")]
    unpaid = [i for i in INVOICES if i["customer"] == code and i["status"] in ("open", "uncollectible")
              and i["due"] < D(2026, 11, 30)]
    if true_renewal and (esc or unpaid):
        PB.append(dict(customer=code, company=c["hubspot_name"], renewal=true_renewal,
                       escalations=[t["subject"] for t in esc], unpaid=[i["number"] for i in unpaid]))
summary = {
    "customers_total": len(CUSTOMERS),
    "customers_active_2026_05_31": len([c for c in CUSTOMERS.values() if c["since"] <= D(2026, 5, 31)
                                        and not (c["churn"] and c["churn"] < D(2026, 5, 31))]),
    "customers_new_in_period": sorted(c["code"] for c in CUSTOMERS.values() if P_START <= c["since"] <= P_END),
    "customers_lost_in_period": ["C045", "C080", "C081"],
    "customers_active_2026_11_30": len(active_end),
    "contract_mrr_2026_05": str(mrr_may), "contract_mrr_2026_11": str(mrr_nov),
    "contract_arr_2026_11": str(mrr_nov * 12),
    "stripe_mrr_2026_11": str(s_(x["stripe_mrr"] for x in MRR if x["month"] == "2026-11")),
    "invoiced_net_2025": str(rev25),
    "invoiced_net_2026_jan_nov": str(s_(i["net"] for i in INVOICES if i["created"].year == 2026)),
    "period_invoices": len(inv_p), "period_invoices_net": str(s_(i["net"] for i in inv_p)),
    "period_invoices_total": str(s_(i["total"] for i in inv_p)),
    "period_charges_succeeded": len([ch for ch in CHARGES if ch["status"] == "succeeded" and P_START <= ch["succeeded_at"] <= P_END]),
    "period_charges_failed": len([ch for ch in CHARGES if ch["status"] == "failed" and P_START <= ch["created"] <= P_END]),
    "period_payouts": len([p for p in PAYOUTS if P_START <= p["created"] <= P_END]),
    "period_payouts_total": str(s_(p["amount"] for p in PAYOUTS if P_START <= p["created"] <= P_END)),
    "stripe_open_invoices_2026_11_30": [(i["number"], i["customer"], str(i["total"]), str(i["due"])) for i in INVOICES
                                        if i["status"] == "open"],
    "stripe_uncollectible": [(i["number"], i["customer"], str(i["total"])) for i in INVOICES if i["status"] == "uncollectible"],
    "exact_open_2026_11_30": str(s_(x["open"] for x in OPEN_ITEMS["2026-11"])),
    "btw": [{k: str(v) for k, v in b.items()} for b in BTW],
    "renewal_deals_closed_won_in_period": len(renew_won),
    "sample_question_renewed_without_charge": [{k: str(v) for k, v in x.items()} for x in SAMPLE],
    "persona_b_renewing_90d_with_issues": [{k: (v if isinstance(v, list) else str(v)) for k, v in x.items()} for x in PB],
    "persona_c_index_not_applied": [{"customer": f["customer"], "anniversary": str(f["date"]), "underbilled": str(f["amount"])}
                                    for f in FACTS if f["id"] == "T10"],
    "facts": {f["id"]: str(f["amount"]) for f in FACTS if f["amount"] is not None},
    "counts": {"contracts": len(CONTRACTS), "deals": len(DEALS), "line_items": len(LINE_ITEMS), "tickets": len(TICKETS),
               "invoices_kept": len(KEEP), "charges": len(CHARGES), "refunds": len(REFUNDS),
               "credit_notes": len(CREDIT_NOTES), "payouts": len(PAYOUTS), "journal_lines_2026": len(JOURNAL_2026),
               "exact_sales": len(EXACT_SALES), "purchases": len(EXACT_PURCH), "debtors": len(DEBTORS)},
}
write_json(OUT, "_resumen.json", summary)
if __name__ == "__main__":
    print(json.dumps({k: summary[k] for k in list(summary)[:16]}, indent=1, default=str))
    print("sample:", json.dumps(summary["sample_question_renewed_without_charge"], indent=1))
    print("persona B:", json.dumps(summary["persona_b_renewing_90d_with_issues"], indent=1, default=str))
    print("counts:", summary["counts"])
