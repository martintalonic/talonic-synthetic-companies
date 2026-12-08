#!/usr/bin/env python3
"""Ground truth for 05 Wisłotrans Logistyka Sp. z o.o. (see _CONTROL/ficha.md).

Writes CSV/JSON tables to 05 .../_CONTROL/verdad. Deterministic (fixed seed), standard library only.
Usage: python3 _COMUN/generadores/verdad_05_wislotrans.py [EMPRESAS_ROOT]

The period is a parameter (P_START, P_END): everything (orders, trips, GPS, fuel, tolls, invoices, payments,
purchases, claims, traps) is derived from it.
"""
import json
import math
import os
import random
import sys
from collections import defaultdict
from datetime import datetime as DT, timedelta
from decimal import Decimal, ROUND_HALF_UP, ROUND_FLOOR

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import D, TD, money, months, add_months, month_end, is_bd, next_bd, iban, de_vat, cz_dic, write_csv, \
    write_json, default_root  # noqa: E402

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else default_root(__file__)
OUT = os.path.join(ROOT, "05 Wislotrans Logistyka - Polonia", "_CONTROL", "verdad")
SEED = 5005
rng = random.Random(SEED)

P_START, P_END = D(2026, 6, 1), D(2026, 11, 30)
EXPORT = D(2026, 12, 7)
OPENING = P_START - TD(days=1)
MONTHS = months(P_START.year, P_START.month, P_END.year, P_END.month)
ZERO = Decimal("0")
Q2 = Decimal("0.01")
Q4 = Decimal("0.0001")


def R(*k):
    """Deterministic random generator per item, independent of generation order."""
    return random.Random("|".join(map(str, (SEED,) + k)))


def q2(x):
    return Decimal(x).quantize(Q2, ROUND_HALF_UP)


# ---------------------------------------------------------------- calendar
HOL_PL = {D(*x) for x in [
    (2025, 1, 1), (2025, 1, 6), (2025, 4, 20), (2025, 4, 21), (2025, 5, 1), (2025, 5, 3), (2025, 6, 8), (2025, 6, 19),
    (2025, 8, 15), (2025, 11, 1), (2025, 11, 11), (2025, 12, 24), (2025, 12, 25), (2025, 12, 26),
    (2026, 1, 1), (2026, 1, 6), (2026, 4, 5), (2026, 4, 6), (2026, 5, 1), (2026, 5, 3), (2026, 5, 24), (2026, 6, 4),
    (2026, 8, 15), (2026, 11, 1), (2026, 11, 11), (2026, 12, 24), (2026, 12, 25), (2026, 12, 26),
    (2027, 1, 1), (2027, 1, 6)]}


def bd(d):
    return is_bd(d, HOL_PL)


def nbd(d):
    return next_bd(d, HOL_PL)


def prev_bd(d):
    d -= TD(days=1)
    while not bd(d):
        d -= TD(days=1)
    return d


def add_bd(d, n):
    while n > 0:
        d += TD(days=1)
        if bd(d):
            n -= 1
    return d


def days(a, b):
    out, d = [], a
    while d <= b:
        out.append(d)
        d += TD(days=1)
    return out


# ---------------------------------------------------------------- identifiers (fictional, valid check digits)
def nip(r, prefix):
    while True:
        dg = [int(c) for c in prefix] + [r.randint(0, 9) for _ in range(9 - len(prefix))]
        c = sum(a * b for a, b in zip(dg, [6, 5, 7, 2, 3, 4, 5, 6, 7])) % 11
        if c != 10:
            return "".join(map(str, dg)) + str(c)


def fmt_nip(n):
    return f"{n[:3]}-{n[3:6]}-{n[6:8]}-{n[8:]}"


def regon(r, prefix="30"):
    dg = [int(c) for c in prefix] + [r.randint(0, 9) for _ in range(8 - len(prefix))]
    c = sum(a * b for a, b in zip(dg, [8, 9, 2, 3, 4, 5, 6, 7])) % 11 % 10
    return "".join(map(str, dg)) + str(c)


def bank_sort(prefix3, r):
    dg = [int(c) for c in prefix3] + [r.randint(0, 9) for _ in range(4)]
    c = (10 - sum(a * b for a, b in zip(dg, [3, 9, 7, 1, 3, 9, 7])) % 10) % 10
    return "".join(map(str, dg)) + str(c)


def pl_iban(r, bank3):
    return iban("PL", bank_sort(bank3, r) + "".join(str(r.randint(0, 9)) for _ in range(16)))


def nl_vat(r):
    while True:
        dg = [r.randint(0, 9) for _ in range(8)]
        c = sum(a * b for a, b in zip(dg, [9, 8, 7, 6, 5, 4, 3, 2])) % 11
        if c < 10:
            return "NL" + "".join(map(str, dg)) + str(c) + "B01"


def fr_vat(r):
    while True:
        dg = [r.randint(1, 9)] + [r.randint(0, 9) for _ in range(7)]
        s = 0
        for i, x in enumerate(reversed(dg)):  # Luhn on 9 digits incl. check
            pass
        for c in range(10):
            full = dg + [c]
            t = 0
            for i, x in enumerate(reversed(full)):
                y = x * 2 if i % 2 == 1 else x
                t += y - 9 if y > 9 else y
            if t % 10 == 0:
                siren = int("".join(map(str, full)))
                key = (12 + 3 * (siren % 97)) % 97
                return f"FR{key:02d}{siren:09d}"


def it_vat(r):
    dg = [r.randint(0, 9) for _ in range(7)] + [0, 1, 3]  # province code 013 (Como) style
    t = 0
    for i, x in enumerate(dg):
        if i % 2 == 1:
            y = x * 2
            t += y - 9 if y > 9 else y
        else:
            t += x
    return "IT" + "".join(map(str, dg)) + str((10 - t % 10) % 10)


# ---------------------------------------------------------------- the company
CRNG = R("company")
CO_NIP = nip(CRNG, "779")
CO_REGON = regon(CRNG, "63")
BANK_NAME = "Wielkopolski Bank Kupiecki S.A."
BANK_SWIFT = "WBKUPLP1XXX"
CO = {
    "legal_name": "Wisłotrans Logistyka Sp. z o.o.", "short": "Wisłotrans", "nip": CO_NIP, "nip_fmt": fmt_nip(CO_NIP),
    "vat_ue": "PL" + CO_NIP, "regon": CO_REGON, "krs": "0000214877", "court": "Sąd Rejonowy Poznań – Nowe Miasto i "
    "Wilda w Poznaniu, VIII Wydział Gospodarczy KRS", "share_capital_pln": "2500000.00",
    "street": "ul. Starołęcka 214", "postal": "61-361", "city": "Poznań", "country": "PL",
    "depot": "Magazyn i baza transportowa: ul. Rolna 9, 62-080 Tarnowo Podgórne",
    "founded": 1998, "founders": ["Krzysztof Nowak", "Jerzy Nowak (†2019)"],
    "board": [["Krzysztof Nowak", "Prezes Zarządu"], ["Paweł Zieliński", "Członek Zarządu"]],
    "licence": "Licencja wspólnotowa nr PL 0118742/2014, ważna do 15.04.2029",
    "ocp_policy": "OCP przewoźnika krajowego i międzynarodowego nr OCP/2026/447102, suma gwarancyjna 300 000 EUR",
    "bdo": None, "email_domain": "wislotrans-poznan.pl", "web": "www.wislotrans-poznan.pl",
    "phone": "+48 61 874 22 10", "bank": BANK_NAME, "swift": BANK_SWIFT,
    "iban_pln": pl_iban(CRNG, "187"), "iban_eur": pl_iban(CRNG, "187"), "iban_vat_note": "rachunek VAT (MPP) prowadzony do rachunku PLN",
    "employees": 300, "fleet_tractors": 104, "fleet_trailers": 118,
    "data_period": [P_START.isoformat(), P_END.isoformat()], "export_date": EXPORT.isoformat(),
    "systems": {"tms": "KursPlan TMS (SaaS)", "erp": "Comarch ERP Optima", "einvoice": "KSeF (FA(3))",
                "gps": "Lokator GPS (telematics)", "fuel_card": "PaliwoNet Flota (fuel card)",
                "tolls": "EuroMyto Serwis (foreign tolls) and e-TOLL (PL)", "mail": "Microsoft 365 Outlook",
                "files": "file server (Serwer plików)"},
}
DOMAIN = CO["email_domain"]

# ---------------------------------------------------------------- NBP table A (fictional, coherent), EUR only
NBP = {}  # date -> (table_no, rate) for business days
_r = R("nbp")
_v = Decimal("4.2480")
_n = 0
for d in days(D(2026, 1, 2), D(2026, 12, 31)):
    if not bd(d):
        continue
    _n += 1
    drift = Decimal(str(round(_r.gauss(0, 0.0095), 4)))
    _v = (_v + drift + (Decimal("4.2550") - _v) * Decimal("0.04")).quantize(Q4)
    NBP[d] = (f"{_n:03d}/A/NBP/{d.year}", _v)


def nbp_before(d):
    """Average NBP rate of the last business day before d (art. 31a ustawy o VAT)."""
    k = prev_bd(d)
    while k not in NBP:
        k = prev_bd(k)
    return k, NBP[k][0], NBP[k][1]


def nbp_on(d):
    k = d
    while k not in NBP:
        k = prev_bd(k)
    return k, NBP[k][0], NBP[k][1]


# ---------------------------------------------------------------- diesel index (monthly avg wholesale ON, PLN/l net)
FUEL_INDEX = {(2025, 12): "5.68", (2026, 1): "5.71", (2026, 2): "5.64", (2026, 3): "5.78", (2026, 4): "5.95",
              (2026, 5): "6.02", (2026, 6): "6.10", (2026, 7): "6.21", (2026, 8): "6.18", (2026, 9): "6.05",
              (2026, 10): "6.12", (2026, 11): "6.26"}
FUEL_INDEX = {k: Decimal(v) for k, v in FUEL_INDEX.items()}


def fuel_pct(base, share, ym):
    """Fuel surcharge in % of freight for loadings in month ym, from the index of the previous month."""
    idx = FUEL_INDEX[add_months(*ym, -1)]
    p = (idx - base) / base * share * 100
    return max(ZERO, p.quantize(Decimal("0.1"), ROUND_HALF_UP))


def fuel_pct_idx(base, share, idx):
    p = (idx - base) / base * share * 100
    return max(ZERO, p.quantize(Decimal("0.1"), ROUND_HALF_UP))


# ---------------------------------------------------------------- geography
CITY = {  # name: (cc, lat, lon)
    "Poznań": ("PL", 52.406, 16.925), "Tarnowo Podgórne": ("PL", 52.466, 16.660), "Września": ("PL", 52.325, 17.566),
    "Swarzędz": ("PL", 52.411, 17.081), "Wronki": ("PL", 52.709, 16.381), "Grodzisk Wielkopolski": ("PL", 52.227, 16.366),
    "Koło": ("PL", 52.200, 18.638), "Luboń": ("PL", 52.347, 16.876), "Opoczno": ("PL", 51.376, 20.278),
    "Błonie": ("PL", 52.198, 20.617), "Stryków": ("PL", 51.900, 19.600), "Bielany Wrocławskie": ("PL", 51.037, 16.968),
    "Gdańsk": ("PL", 54.352, 18.646), "Gdynia": ("PL", 54.518, 18.531), "Kraków": ("PL", 50.064, 19.945),
    "Sosnowiec": ("PL", 50.286, 19.104), "Szczecin": ("PL", 53.428, 14.553), "Bydgoszcz": ("PL", 53.123, 18.008),
    "Gądki": ("PL", 52.315, 17.050), "Piotrków Trybunalski": ("PL", 51.405, 19.703), "Lublin": ("PL", 51.246, 22.568),
    "Białystok": ("PL", 53.132, 23.169), "Rzeszów": ("PL", 50.041, 21.999), "Łódź": ("PL", 51.759, 19.456),
    "Herford": ("DE", 52.115, 8.672), "Bielefeld": ("DE", 52.021, 8.532), "Hamburg": ("DE", 53.480, 10.020),
    "Duisburg": ("DE", 51.434, 6.762), "Köln": ("DE", 50.990, 6.900), "München": ("DE", 48.190, 11.620),
    "Stuttgart": ("DE", 48.700, 9.200), "Ludwigsfelde": ("DE", 52.290, 13.260), "Leipzig": ("DE", 51.390, 12.330),
    "Nürnberg": ("DE", 49.420, 11.080), "Frankfurt am Main": ("DE", 50.110, 8.750), "Hannover": ("DE", 52.400, 9.780),
    "Venlo": ("NL", 51.370, 6.172), "Rotterdam": ("NL", 51.880, 4.420), "Tilburg": ("NL", 51.555, 5.091),
    "Utrecht": ("NL", 52.060, 5.060), "Antwerpen": ("BE", 51.260, 4.390), "Genk": ("BE", 50.965, 5.500),
    "Saint-Priest": ("FR", 45.700, 4.940), "Gonesse": ("FR", 48.987, 2.449), "Lesquin": ("FR", 50.590, 3.110),
    "Strasbourg": ("FR", 48.570, 7.750), "Lissone": ("IT", 45.610, 9.240), "Verona": ("IT", 45.400, 10.950),
    "Bologna": ("IT", 44.530, 11.300), "Praha": ("CZ", 50.075, 14.437), "Brno": ("CZ", 49.195, 16.606),
    "Ostrava": ("CZ", 49.820, 18.260), "Bratislava": ("SK", 48.148, 17.107), "Žilina": ("SK", 49.220, 18.740),
    "Wiener Neudorf": ("AT", 48.080, 16.310), "Linz": ("AT", 48.300, 14.290),
}
# towns along the corridors (GPS labels of pauses and fuel stops)
TOWNS = {
    "Konin": (52.223, 18.251), "Nowy Tomyśl": (52.318, 16.128), "Świebodzin": (52.247, 15.533),
    "Rzepin": (52.350, 14.830), "Słubice": (52.350, 14.560), "Frankfurt (Oder)": (52.340, 14.550),
    "Berlin-Schönefeld": (52.390, 13.520), "Magdeburg": (52.120, 11.630), "Helmstedt": (52.230, 11.010),
    "Bad Oeynhausen": (52.200, 8.800), "Dortmund": (51.510, 7.460), "Kassel": (51.310, 9.480),
    "Erfurt": (50.980, 11.030), "Würzburg": (49.790, 9.950), "Aachen": (50.770, 6.080), "Mannheim": (49.490, 8.460),
    "Saarbrücken": (49.230, 7.000), "Metz": (49.120, 6.170), "Reims": (49.260, 4.030), "Dijon": (47.320, 5.040),
    "Mâcon": (46.310, 4.830), "Liège": (50.630, 5.570), "Eindhoven": (51.440, 5.480), "Oberhausen": (51.490, 6.860),
    "Łódź": (51.759, 19.456), "Piotrków Trybunalski": (51.405, 19.703), "Kalisz": (51.760, 18.090),
    "Ostrów Wielkopolski": (51.650, 17.810), "Oleśnica": (51.210, 17.390), "Opole": (50.670, 17.930),
    "Gliwice": (50.290, 18.670), "Cieszyn": (49.750, 18.630), "Mosty u Jablunkova": (49.530, 18.760),
    "Olomouc": (49.590, 17.250), "Mikulov": (48.800, 16.640), "Graz": (47.070, 15.440), "Villach": (46.610, 13.850),
    "Udine": (46.060, 13.240), "Padova": (45.410, 11.880), "Brescia": (45.540, 10.210), "Kudowa-Zdrój": (50.440, 16.240),
    "Hradec Králové": (50.210, 15.830), "Wrocław": (51.110, 17.030), "Legnica": (51.210, 16.160),
    "Bolesławiec": (51.260, 15.570), "Görlitz": (51.150, 14.990), "Dresden": (51.050, 13.740),
    "Chemnitz": (50.830, 12.920), "Hof": (50.310, 11.910), "Gniezno": (52.530, 17.600), "Toruń": (53.010, 18.600),
    "Świecie": (53.410, 18.440), "Grudziądz": (53.480, 18.750), "Pyrzyce": (53.140, 14.890),
    "Gorzów Wielkopolski": (52.730, 15.240), "Leszno": (51.840, 16.570), "Warszawa": (52.230, 21.010),
    "Kutno": (52.230, 19.360), "Częstochowa": (50.810, 19.120), "Katowice": (50.260, 19.020), "Kielce": (50.870, 20.630),
    "Radom": (51.400, 21.150), "Siedlce": (52.170, 22.290), "Ostrów Mazowiecka": (52.800, 21.890),
    "Tarnów": (50.010, 20.990), "Hamm": (51.680, 7.820), "Osnabrück": (52.280, 8.050), "Bremen": (53.080, 8.800),
    "Wittenberge": (52.990, 11.750), "Salzgitter": (52.150, 10.330), "Göttingen": (51.540, 9.930),
    "Augsburg": (48.370, 10.900), "Ingolstadt": (48.760, 11.420), "Heilbronn": (49.140, 9.220),
    "Kraków": (50.064, 19.945), "Ostrava": (49.820, 18.260), "Brno": (49.195, 16.606), "Linz": (48.300, 14.290),
}
for _c, (_cc, _la, _lo) in CITY.items():
    TOWNS.setdefault(_c, (_la, _lo))
BORDER = {"PL-DE": (52.310, 14.580), "DE-NL": (51.370, 6.200), "DE-BE": (50.770, 6.080), "DE-FR": (49.200, 6.950),
          "BE-FR": (50.700, 3.200), "PL-CZ-W": (50.440, 16.240), "PL-CZ-S": (49.750, 18.630),
          "CZ-SK": (49.500, 18.760), "CZ-AT": (48.800, 16.640), "AT-IT": (46.500, 13.580), "DE-AT": (47.600, 12.900)}
ROUTE_VIA = {  # destination country / city -> border waypoints from Poland
    "DE": ["PL-DE"], "NL": ["PL-DE", "DE-NL"], "BE": ["PL-DE", "DE-BE"], "FR": ["PL-DE", "DE-FR"],
    "Lesquin": ["PL-DE", "DE-BE", "BE-FR"], "CZ": ["PL-CZ-S"], "Praha": ["PL-CZ-W"], "SK": ["PL-CZ-S", "CZ-SK"],
    "AT": ["PL-CZ-S", "CZ-AT"], "IT": ["PL-CZ-S", "CZ-AT", "AT-IT"],
}
SEG_CC = {"PL-DE": ("PL", "DE"), "DE-NL": ("DE", "NL"), "DE-BE": ("DE", "BE"), "DE-FR": ("DE", "FR"),
          "BE-FR": ("BE", "FR"), "PL-CZ-W": ("PL", "CZ"), "PL-CZ-S": ("PL", "CZ"), "CZ-SK": ("CZ", "SK"),
          "CZ-AT": ("CZ", "AT"), "AT-IT": ("AT", "IT"), "DE-AT": ("DE", "AT")}


def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    x = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(x))


ROAD = 1.22


def route(a_city, b_city):
    """Waypoints [(lat, lon, cc)] from city a to city b, through border points; and km per country."""
    ca, cb = CITY[a_city], CITY[b_city]
    if ca[0] == "PL" and cb[0] == "PL":
        via = []
    elif ca[0] == "PL":
        via = ROUTE_VIA.get(b_city) or ROUTE_VIA[cb[0]]
    elif cb[0] == "PL":
        via = list(reversed(ROUTE_VIA.get(a_city) or ROUTE_VIA[ca[0]]))
    else:
        via = []
    pts = [(ca[1], ca[2], ca[0])]
    cur = ca[0]
    for w in via:
        c1, c2 = SEG_CC[w]
        nxt = c2 if cur == c1 else c1
        pts.append((BORDER[w][0], BORDER[w][1], nxt))
        cur = nxt
    pts.append((cb[1], cb[2], cb[0]))
    km_cc = defaultdict(float)
    for p, q in zip(pts, pts[1:]):
        km_cc[p[2]] += hav(p, q) * ROAD
    return pts, dict(km_cc)


def km_between(a_city, b_city):
    if a_city == b_city:
        return 0
    return int(round(sum(route(a_city, b_city)[1].values())))


def point_at(pts, frac):
    """Point at a fraction of the route length."""
    segs = [hav(p, q) for p, q in zip(pts, pts[1:])]
    tot = sum(segs) or 1
    target = tot * frac
    for (p, q), s in zip(zip(pts, pts[1:]), segs):
        if target <= s or s == 0:
            t = target / s if s else 0
            return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] if t < 0.5 else q[2])
        target -= s
    return pts[-1]


def nearest_town(lat, lon):
    best = min(TOWNS.items(), key=lambda kv: (kv[1][0] - lat) ** 2 + ((kv[1][1] - lon) * 0.62) ** 2)
    return best[0]


# ---------------------------------------------------------------- people
ORG = json.load(open(os.path.join(ROOT, "_COMUN", "organigramas.json"), encoding="utf-8"))["companies"]["05"]
PEOPLE = {p[0]: {"id": p[0], "name": p[1], "title": p[2], "title_en": p[3]} for p in ORG["people"]}

PL_F = ["Anna", "Katarzyna", "Małgorzata", "Agnieszka", "Barbara", "Ewa", "Krystyna", "Magdalena", "Joanna", "Aleksandra",
        "Monika", "Natalia", "Karolina", "Justyna", "Beata", "Dorota", "Paulina", "Sylwia", "Izabela", "Marta"]
PL_M = ["Piotr", "Krzysztof", "Andrzej", "Tomasz", "Paweł", "Marcin", "Michał", "Grzegorz", "Jakub", "Adam", "Łukasz",
        "Mariusz", "Dariusz", "Rafał", "Robert", "Kamil", "Sławomir", "Jarosław", "Wojciech", "Mateusz", "Zbigniew",
        "Ryszard", "Bartosz", "Damian", "Sebastian", "Artur", "Przemysław", "Leszek", "Waldemar", "Janusz", "Henryk",
        "Radosław", "Dawid", "Szymon", "Arkadiusz", "Zdzisław", "Mirosław", "Tadeusz", "Bogdan", "Jacek"]
PL_L = ["Nowak", "Kowalski", "Wiśniewski", "Wójcik", "Kowalczyk", "Kamiński", "Lewandowski", "Zieliński", "Szymański",
        "Woźniak", "Dąbrowski", "Kozłowski", "Jankowski", "Mazur", "Kwiatkowski", "Krawczyk", "Piotrowski", "Grabowski",
        "Nowakowski", "Pawłowski", "Michalski", "Nowicki", "Adamczyk", "Dudek", "Zając", "Wieczorek", "Jabłoński",
        "Król", "Majewski", "Olszewski", "Jaworski", "Wróbel", "Malinowski", "Pawlak", "Witkowski", "Walczak",
        "Stępień", "Górski", "Rutkowski", "Michalak", "Sikora", "Ostrowski", "Baran", "Duda", "Szewczyk", "Tomaszewski",
        "Pietrzak", "Marciniak", "Wróblewski", "Zalewski", "Jakubowski", "Jasiński", "Zawadzki", "Sadowski",
        "Bąk", "Chmielewski", "Włodarczyk", "Borkowski", "Czarnecki", "Sawicki", "Sokołowski", "Urbański", "Kubiak",
        "Maciejewski", "Szczepański", "Kucharski", "Wilk", "Kalinowski", "Lis", "Mazurek", "Wysocki", "Adamski",
        "Kaźmierczak", "Wasilewski", "Sobczak", "Czerwiński", "Andrzejewski", "Cieślak", "Głowacki", "Zakrzewski",
        "Kołodziej", "Sikorski", "Krajewski", "Gajewski", "Szymczak", "Szulc", "Baranowski", "Laskowski", "Brzeziński",
        "Makowski", "Ziółkowski", "Przybylski", "Domański", "Nowaczyk", "Kaczmarek", "Wawrzyniak", "Frąckowiak",
        "Sobkowiak", "Grześkowiak", "Pietrzyk", "Musiał", "Ratajczak", "Wojciechowski", "Kasprzak", "Michalak"]
UA_M = ["Ołeksandr", "Andrij", "Wołodymyr", "Serhij", "Mykoła", "Jurij", "Wasyl", "Iwan", "Petro", "Ołeh", "Dmytro",
        "Witalij", "Bohdan", "Roman", "Taras", "Wiktor", "Ihor", "Maksym"]
UA_L = ["Kowalenko", "Bondarenko", "Tkaczenko", "Kraweć", "Szewczenko", "Melnyk", "Boyko", "Kowalczuk", "Ołijnyk",
        "Łysenko", "Moroz", "Pawłenko", "Sawczuk", "Hryhorczuk", "Romaniuk", "Marczenko", "Kuźmenko", "Polischuk",
        "Daniluk", "Zinczenko"]
BY_M = ["Siarhiej", "Aliaksandr", "Andrej", "Dzmitry", "Uładzimir"]
BY_L = ["Łukaszenka", "Kazłou", "Navumčyk", "Hurynovič", "Kavalionak"]


def fem(last):
    for a, b in (("ski", "ska"), ("cki", "cka"), ("dzki", "dzka")):
        if last.endswith(a):
            return last[:-len(a)] + b
    return last


def pl_person(r, female=None):
    f = r.random() < 0.5 if female is None else female
    last = r.choice(PL_L)
    return (r.choice(PL_F) if f else r.choice(PL_M)) + " " + (fem(last) if f else last)


def ascii_mail(s):
    tr = str.maketrans("ąćęłńóśźżĄĆĘŁŃÓŚŹŻäöüéèàçÄÖÜ", "acelnoszzACELNOSZZaoueeacAOU")
    return s.translate(tr).replace("ß", "ss").lower().replace(" ", ".")


# ---------------------------------------------------------------- customers
# code, tms_code, optima akronim, legal name, ksef name, country, city (registered office), street, postal,
# lang, contact, contact role, domain, pay days, term basis, invoicing, kind, since, sales owner, dispatcher
CUST = [
    ("K01", "MEBWAR", "MEBLE WARTA", "Meble Warta S.A.", "MEBLE WARTA SPÓŁKA AKCYJNA", "PL", "Września",
     "ul. Fabryczna 18", "62-300", "pl", "Beata Grześkowiak", "Kierownik Logistyki", "meblewarta.com.pl", 45,
     "invoice", "half_month", "contract", 2009, "wt09", "wt06"),
    ("K02", "HAUSMANN", "HAUSMANN KUECHEN", "Hausmann Küchen GmbH", "Hausmann Küchen GmbH", "DE", "Herford",
     "Industriestraße 41", "32051", "de", "Sabine Krüger", "Leiterin Beschaffungslogistik", "hausmann-kuechen.de", 30,
     "invoice", "month", "contract", 2017, "wt09", "wt06"),
    ("K03", "ZLOTKLOS", "ZŁOTY KŁOS", "Mleczarnia Złoty Kłos Sp. z o.o.", "MLECZARNIA ZŁOTY KŁOS SPÓŁKA Z OGRANICZONĄ "
     "ODPOWIEDZIALNOŚCIĄ", "PL", "Koło", "ul. Toruńska 77", "62-600", "pl", "Rafał Wawrzyniak", "Kierownik Dystrybucji",
     "zlotyklos.pl", 30, "invoice", "half_month", "contract", 2012, "wt09", "wt05"),
    ("K04", "DETALIX", "DETALIX", "Detalix Automotive Sp. z o.o.", "DETALIX AUTOMOTIVE SPÓŁKA Z OGRANICZONĄ "
     "ODPOWIEDZIALNOŚCIĄ", "PL", "Swarzędz", "ul. Kórnicka 140", "62-020", "pl", "Marek Sobkowiak",
     "Kierownik ds. Logistyki Wysyłek", "detalix-automotive.pl", 60, "invoice", "half_month", "contract", 2015,
     "wt09", "wt06"),
    ("K05", "VDM VENLO", "VAN DER MEULEN", "Van der Meulen Distributie B.V.", "Van der Meulen Distributie B.V.", "NL",
     "Venlo", "Celsiusweg 12", "5928 PR", "en", "Joost Hendriks", "Transport Planner", "vandermeulen-distributie.nl",
     30, "invoice", "month", "contract", 2019, "wt09", "wt06"),
    ("K06", "ELEKTRADOM", "ELEKTRA-DOM", "Electra-Dom Sp. z o.o.", "ELECTRA-DOM SPÓŁKA Z OGRANICZONĄ "
     "ODPOWIEDZIALNOŚCIĄ", "PL", "Wronki", "ul. Sportowa 4", "64-510", "pl", "Natalia Ratajczak",
     "Specjalista ds. Transportu", "electra-dom.pl", 45, "invoice", "half_month", "contract", 2014, "wt09", "wt05"),
    ("K07", "JANTAR", "NAPOJE JANTAR", "Napoje Jantar Sp. z o.o.", "NAPOJE JANTAR SPÓŁKA Z OGRANICZONĄ "
     "ODPOWIEDZIALNOŚCIĄ", "PL", "Grodzisk Wielkopolski", "ul. Słoneczna 3", "62-065", "pl", "Wojciech Kasprzak",
     "Kierownik Logistyki", "napojejantar.pl", 30, "invoice", "half_month", "contract", 2016, "wt09", "wt05"),
    ("K08", "CERBYS", "CERAMIKA BYSTRZYCA", "Ceramika Bystrzyca S.A.", "CERAMIKA BYSTRZYCA SPÓŁKA AKCYJNA", "PL",
     "Opoczno", "ul. Przemysłowa 22", "26-300", "pl", "Henryk Musiał", "Dyrektor ds. Logistyki",
     "ceramikabystrzyca.pl", 60, "invoice", "month", "contract", 2018, "wt09", "wt05"),
    ("K09", "DELACROIX", "MAISON DELACROIX", "Maison Delacroix Distribution SAS", "Maison Delacroix Distribution SAS",
     "FR", "Saint-Priest", "14 rue du Dauphiné", "69800", "en", "Claire Martin", "Supply Chain Coordinator",
     "maison-delacroix.fr", 45, "documents", "order", "contract", 2021, "wt09", "wt06"),
    ("K10", "BALTBRIDGE", "BALTIC BRIDGE", "Baltic Bridge Spedycja Sp. z o.o.", "BALTIC BRIDGE SPEDYCJA SPÓŁKA Z "
     "OGRANICZONĄ ODPOWIEDZIALNOŚCIĄ", "PL", "Gdynia", "ul. Hutnicza 35", "81-061", "pl", "Kacper Laskowski",
     "Spedytor Senior", "balticbridge.com.pl", 30, "invoice", "half_month", "contract", 2020, "wt09", "wt06"),
    ("K11", "KARTONEX", "KARTONEX", "Kartonex Sp. z o.o.", "KARTONEX SPÓŁKA Z OGRANICZONĄ ODPOWIEDZIALNOŚCIĄ", "PL",
     "Luboń", "ul. Armii Poznań 50", "62-030", "pl", "Iwona Frąckowiak", "Specjalista ds. Logistyki", "kartonex.pl",
     21, "invoice", "half_month", "contract", 2011, "wt09", "wt05"),
    ("K12", "LOMBARDA", "LOMBARDA ARREDI", "Lombarda Arredi S.r.l.", "Lombarda Arredi S.r.l.", "IT", "Lissone",
     "Via Matteotti 112", "20851", "en", "Davide Colombo", "Logistics Manager", "lombardaarredi.it", 60, "documents",
     "order", "contract", 2022, "wt09", "wt06"),
]
SPOT = [  # code, name, city, street, postal, contact, domain, pay days, currency
    ("S01", "Drewpal Sp. z o.o.", "Gniezno", "ul. Kostrzyńska 61", "62-200", "Tomasz Bąk", "drewpal.pl", 14),
    ("S02", "Agro-Mix Kalisz Sp. z o.o.", "Kalisz", "ul. Wrocławska 155", "62-800", "Leszek Pietrzyk", "agromix-kalisz.pl", 21),
    ("S03", "Hurtownia Budowlana Domax s.c.", "Leszno", "ul. Gronowska 21", "64-100", "Jacek Domański", "domax-leszno.pl", 14),
    ("S04", "Plastimet Sp. z o.o.", "Ostrów Wielkopolski", "ul. Wysocka 90", "63-400", "Dawid Kubiak", "plastimet.com.pl", 30),
    ("S05", "Fabryka Okien Lumen Sp. z o.o.", "Gorzów Wielkopolski", "ul. Kasprzaka 16", "66-400", "Sylwia Jasińska", "lumen-okna.pl", 30),
    ("S06", "Papiernia Noteć Sp. z o.o.", "Bydgoszcz", "ul. Przemysłowa 8", "85-758", "Arkadiusz Szulc", "papiernianotec.pl", 21),
    ("S07", "Metalbud Konin Sp. z o.o.", "Konin", "ul. Przemysłowa 112", "62-510", "Mariusz Wilk", "metalbud-konin.pl", 30),
    ("S08", "Eko-Granulat Sp. z o.o.", "Gądki", "ul. Magazynowa 5", "62-023", "Paulina Szymczak", "ekogranulat.pl", 14),
    ("S09", "Tekstil-Pol Sp. z o.o.", "Łódź", "ul. Brzezińska 27", "92-103", "Izabela Kołodziej", "tekstilpol.pl", 21),
    ("S10", "Nordholz Handels GmbH", "Hannover", "Bremer Straße 140", "30179", "Jan Peters", "nordholz-handel.de", 30),
    ("S11", "Bałtyk Fish Sp. z o.o.", "Gdańsk", "ul. Przemysłowa 1", "80-298", "Szymon Kucharski", "baltykfish.pl", 14),
    ("S12", "Mebelstyl Kępno Sp. z o.o.", "Ostrów Wielkopolski", "ul. Kaliska 40", "63-400", "Robert Kaczmarek", "mebelstyl.pl", 30),
]

CUSTOMERS = {}
for c in CUST:
    (code, tms, akr, legal, ksefn, cc, city, street, postal, lang, contact, role, dom, payd, basis, inv, kind, since,
     owner, disp) = c
    r = R("cust", code)
    vat = {"PL": lambda: "PL" + nip(r, r.choice(["778", "781", "777", "783", "584", "666", "769", "618"])),
           "DE": lambda: de_vat(r), "NL": lambda: nl_vat(r), "FR": lambda: fr_vat(r), "IT": lambda: it_vat(r)}[cc]()
    CUSTOMERS[code] = dict(code=code, tms_code=tms, optima_akronim=akr, legal_name=legal, ksef_name=ksefn, country=cc,
                           vat_id=vat, nip=vat[2:] if cc == "PL" else "", street=street, postal=postal, city=city,
                           lang=lang, contact=contact, contact_role=role, domain=dom,
                           contact_email=ascii_mail(contact) + "@" + dom, pay_days=payd, term_basis=basis,
                           invoicing=inv, kind=kind, since=since, sales_owner=owner, dispatcher=disp,
                           optima_konto=f"201-{len(CUSTOMERS) + 1:03d}", note="")
for s in SPOT:
    code, legal, city, street, postal, contact, dom, payd = s
    r = R("cust", code)
    cc = CITY.get(city, ("PL",))[0] if city in CITY else ("DE" if code == "S10" else "PL")
    vat = de_vat(r) if cc == "DE" else "PL" + nip(r, r.choice(["618", "625", "697", "554", "599", "727", "665"]))
    akr = legal.upper().replace(" SP. Z O.O.", "").replace(" S.C.", "").replace(" GMBH", "")[:20]
    CUSTOMERS[code] = dict(code=code, tms_code=akr.replace(" ", "")[:10], optima_akronim=akr, legal_name=legal,
                           ksef_name=legal.upper().replace("SP. Z O.O.", "SPÓŁKA Z OGRANICZONĄ ODPOWIEDZIALNOŚCIĄ"),
                           country=cc, vat_id=vat, nip=vat[2:] if cc == "PL" else "", street=street, postal=postal,
                           city=city, lang="de" if cc == "DE" else "pl", contact=contact, contact_role="",
                           domain=dom, contact_email=ascii_mail(contact) + "@" + dom, pay_days=payd,
                           term_basis="invoice", invoicing="order", kind="spot", since=2026, sales_owner="wt09",
                           dispatcher="wt06", optima_konto=f"201-{len(CUSTOMERS) + 1:03d}", note="")
# Detalix changed its name on 1 Sep 2026 (new KRS entry, same NIP); the TMS keeps the old one (trap)
CUSTOMERS["K04"]["note"] = "Renamed to Detalix Automotive Poland Sp. z o.o. on 2026-09-01 (same NIP); TMS keeps the old name"
DETALIX_NEW = "Detalix Automotive Poland Sp. z o.o."
DETALIX_NEW_KSEF = "DETALIX AUTOMOTIVE POLAND SPÓŁKA Z OGRANICZONĄ ODPOWIEDZIALNOŚCIĄ"
DETALIX_RENAME = D(2026, 9, 1)

# ---------------------------------------------------------------- sites (loading / unloading points)
SITES = {}


def site(sid, name, street, postal, city):
    cc, la, lo = CITY[city]
    r = R("site", sid)
    SITES[sid] = dict(id=sid, name=name, street=street, postal=postal, city=city, country=cc,
                      lat=round(la + r.uniform(-0.02, 0.02), 5), lon=round(lo + r.uniform(-0.03, 0.03), 5))


for args in [
    ("MW-WRZ", "Meble Warta S.A. – Zakład nr 1", "ul. Fabryczna 18", "62-300", "Września"),
    ("MW-SWA", "Meble Warta S.A. – Zakład tapicerski", "ul. Rabowicka 6", "62-020", "Swarzędz"),
    ("HK-HER", "Hausmann Küchen GmbH – Werk Herford", "Industriestraße 41", "32051", "Herford"),
    ("ZK-KOL", "Mleczarnia Złoty Kłos – zakład produkcyjny", "ul. Toruńska 77", "62-600", "Koło"),
    ("DX-SWA", "Detalix Automotive – magazyn wysyłkowy", "ul. Kórnicka 140", "62-020", "Swarzędz"),
    ("DX-OST", "Detalix s.r.o. – Werk Ostrava", "Mošnovská 12", "70900", "Ostrava"),
    ("VDM-VEN", "Van der Meulen Distributie – DC Venlo", "Celsiusweg 12", "5928 PR", "Venlo"),
    ("ED-WRO", "Electra-Dom – fabryka Wronki", "ul. Sportowa 4", "64-510", "Wronki"),
    ("NJ-GRO", "Napoje Jantar – rozlewnia", "ul. Słoneczna 3", "62-065", "Grodzisk Wielkopolski"),
    ("CB-OPO", "Ceramika Bystrzyca – zakład Opoczno", "ul. Przemysłowa 22", "26-300", "Opoczno"),
    ("BB-GDY", "Baltic Container Terminal – plac Hutnicza", "ul. Kontenerowa 7", "81-061", "Gdynia"),
    ("KX-LUB", "Kartonex – zakład Luboń", "ul. Armii Poznań 50", "62-030", "Luboń"),
    ("LA-LIS", "Lombarda Arredi – magazzino", "Via Matteotti 112", "20851", "Lissone"),
    ("WT-TPG", "Wisłotrans – magazyn Tarnowo Podgórne", "ul. Rolna 9", "62-080", "Tarnowo Podgórne"),
    # consignees
    ("C-HER2", "Möbelzentrum Westfalen GmbH", "Bielefelder Str. 200", "32051", "Herford"),
    ("C-BIE", "Wohnwelt Ostwestfalen GmbH – Zentrallager", "Eckendorfer Str. 91", "33719", "Bielefeld"),
    ("C-DUI", "Rhein-Ruhr Möbellogistik GmbH", "Hafenstraße 25", "47059", "Duisburg"),
    ("C-TIL", "Huis & Thuis Logistiek B.V.", "Kraaivenstraat 31", "5048 AB", "Tilburg"),
    ("C-STP", "Entrepôt Rhône Meubles SARL", "Rue Lavoisier 7", "69800", "Saint-Priest"),
    ("C-BLO", "Centrum Dystrybucyjne Domar Market", "ul. Grodziska 15", "05-870", "Błonie"),
    ("C-GDA", "Meblomarket Pomorze Sp. z o.o.", "ul. Elbląska 70", "80-718", "Gdańsk"),
    ("C-STR", "Panattoni Park Stryków – Hala C (operator: LogiHub Sp. z o.o.)", "ul. Kolejowa 1", "95-010", "Stryków"),
    ("C-KRA", "Domar Market – CD Kraków", "ul. Półłanki 82", "30-740", "Kraków"),
    ("C-WRO", "Centrum Logistyczne Bielany – Hala B2", "ul. Logistyczna 3", "55-040", "Bielany Wrocławskie"),
    ("C-SOS", "CD Śląsk Sp. z o.o.", "ul. Lenartowicza 39", "41-219", "Sosnowiec"),
    ("C-POZ", "Hurtownia Spożywcza Smakosz Sp. z o.o.", "ul. Głogowska 432", "60-004", "Poznań"),
    ("C-SZC", "Pomorskie Centrum Dystrybucji Sp. z o.o.", "ul. Pomorska 115", "70-812", "Szczecin"),
    ("C-BYD", "Hurtownia Napojów Kujawianka Sp. z o.o.", "ul. Przemysłowa 8", "85-758", "Bydgoszcz"),
    ("C-STU", "Kerner Fahrzeugtechnik GmbH", "Schockenriedstraße 17", "70565", "Stuttgart"),
    ("C-MUC", "Bayern Autoteile Logistik GmbH", "Frankfurter Ring 160", "80807", "München"),
    ("C-BRN", "Moravia Automotive s.r.o.", "Vídeňská 300", "61900", "Brno"),
    ("C-BRA", "SlovAuto Parts s.r.o.", "Galvaniho 15", "82104", "Bratislava"),
    ("C-KOL", "Rheinland Teilezentrum GmbH", "Emil-Hoffmann-Str. 30", "50996", "Köln"),
    ("C-LUD", "Elektromarkt Brandenburg Logistik GmbH", "Industriestraße 3", "14974", "Ludwigsfelde"),
    ("C-PRA", "Domácí Spotřebiče CZ s.r.o. – sklad", "Pražská 820", "19000", "Praha"),
    ("C-WIE", "Haushaltsgeräte Ost GmbH", "IZ NÖ-Süd Straße 7", "2351", "Wiener Neudorf"),
    ("C-LEI", "Fliesenhandel Sachsen GmbH", "Maximilianallee 20", "04129", "Leipzig"),
    ("C-GON", "Mobilier Île-de-France SAS", "Avenue du Parisis 12", "95500", "Gonesse"),
    ("C-LES", "Nord Ameublement Distribution SARL", "Rue de la Haute Borne 3", "59810", "Lesquin"),
    ("C-HAM", "Hansa Cargo Center GmbH", "Altenwerder Hauptstraße 5", "21129", "Hamburg"),
    ("C-VER", "Veneta Casa S.p.A. – deposito", "Via Fermi 40", "37135", "Verona"),
    ("C-ROT", "Maasvlakte Distribution Center B.V.", "Europaweg 875", "3089 KM", "Rotterdam"),
    ("C-UTR", "Midden Nederland Retail DC B.V.", "Ravenswade 4", "3439 LD", "Utrecht"),
    ("C-GEN", "Limburg Retail Logistics NV", "Hermesstraat 2", "3600", "Genk"),
    ("C-PIO", "Centrum Dystrybucji Piotrków – Hala 4", "ul. Dmowskiego 38", "97-300", "Piotrków Trybunalski"),
    ("C-LUBL", "Hurtownia Budmat Lublin Sp. z o.o.", "ul. Zemborzycka 112", "20-445", "Lublin"),
    ("C-BIA", "Podlaskie Centrum Handlowe Sp. z o.o.", "ul. Elewatorska 13", "15-620", "Białystok"),
    ("C-RZE", "Podkarpacka Hurtownia Spożywcza Sp. z o.o.", "ul. Lubelska 47", "35-233", "Rzeszów"),
    ("C-LODZ", "Magazyn Centralny Tekstil-Pol", "ul. Brzezińska 27", "92-103", "Łódź"),
    ("C-HAN", "Nordholz Handels GmbH – Lager", "Bremer Straße 140", "30179", "Hannover"),
    ("C-TPG", "Centrum Logistyczne Sady – Hala 2", "ul. Bukowska 1", "62-080", "Tarnowo Podgórne"),
    ("C-GAD", "Gądki Logistics Park – Hala A", "ul. Magazynowa 5", "62-023", "Gądki"),
]:
    site(*args)

# ---------------------------------------------------------------- lanes and rate cards
# client: [(origin site, destination site, weight)]; currency follows the lane (PL->PL in PLN unless K10)
LANES = {
    "K01": [("MW-WRZ", "C-BIE", 5), ("MW-WRZ", "C-HER2", 4), ("MW-WRZ", "C-DUI", 3), ("MW-WRZ", "C-TIL", 2),
            ("MW-WRZ", "C-STP", 1), ("MW-WRZ", "C-BLO", 5), ("MW-WRZ", "C-GDA", 3), ("MW-SWA", "C-STR", 4),
            ("MW-SWA", "C-KRA", 3), ("MW-SWA", "C-BIE", 2)],
    "K02": [("MW-SWA", "HK-HER", 3), ("KX-LUB", "HK-HER", 2), ("ED-WRO", "HK-HER", 1), ("HK-HER", "MW-WRZ", 4),
            ("WT-TPG", "HK-HER", 2)],
    "K03": [("ZK-KOL", "C-BLO", 4), ("ZK-KOL", "C-STR", 5), ("ZK-KOL", "C-GDA", 2), ("ZK-KOL", "C-KRA", 2),
            ("ZK-KOL", "C-WRO", 3), ("ZK-KOL", "C-SOS", 2), ("ZK-KOL", "C-POZ", 4), ("ZK-KOL", "C-PRA", 1),
            ("ZK-KOL", "C-RZE", 1), ("ZK-KOL", "C-BIA", 1)],
    "K04": [("DX-SWA", "C-STU", 4), ("DX-SWA", "C-MUC", 3), ("DX-SWA", "C-BRN", 2), ("DX-SWA", "C-BRA", 2),
            ("DX-SWA", "C-KOL", 2), ("DX-OST", "DX-SWA", 5)],
    "K05": [("C-GAD", "VDM-VEN", 4), ("C-STR", "VDM-VEN", 3), ("C-WRO", "VDM-VEN", 2), ("VDM-VEN", "C-STR", 4),
            ("VDM-VEN", "C-TPG", 3)],
    "K06": [("ED-WRO", "C-STR", 5), ("ED-WRO", "C-BLO", 4), ("ED-WRO", "C-WRO", 3), ("ED-WRO", "C-GDA", 2),
            ("ED-WRO", "C-SOS", 2), ("ED-WRO", "C-LUD", 2), ("ED-WRO", "C-PRA", 1), ("ED-WRO", "C-WIE", 1),
            ("ED-WRO", "WT-TPG", 3)],
    "K07": [("NJ-GRO", "C-POZ", 5), ("NJ-GRO", "C-BLO", 3), ("NJ-GRO", "C-SZC", 3), ("NJ-GRO", "C-BYD", 3),
            ("NJ-GRO", "C-WRO", 3), ("NJ-GRO", "C-STR", 3), ("NJ-GRO", "C-PIO", 2)],
    "K08": [("CB-OPO", "C-TPG", 3), ("CB-OPO", "C-GDA", 2), ("CB-OPO", "C-SZC", 2), ("CB-OPO", "C-PRA", 1),
            ("CB-OPO", "C-LEI", 2), ("CB-OPO", "C-LUBL", 2)],
    "K09": [("MW-WRZ", "C-STP", 3), ("MW-SWA", "C-GON", 2), ("WT-TPG", "C-LES", 1)],
    "K10": [("BB-GDY", "C-TPG", 3), ("BB-GDY", "C-LUD", 2), ("BB-GDY", "C-HAM", 2), ("BB-GDY", "C-WRO", 2),
            ("BB-GDY", "C-PRA", 1)],
    "K11": [("KX-LUB", "ED-WRO", 4), ("KX-LUB", "MW-WRZ", 4), ("KX-LUB", "NJ-GRO", 3), ("KX-LUB", "C-STR", 2),
            ("KX-LUB", "ZK-KOL", 2), ("KX-LUB", "C-GAD", 2)],
    "K12": [("MW-WRZ", "LA-LIS", 2), ("MW-SWA", "C-VER", 1), ("LA-LIS", "MW-WRZ", 2)],
    "S01": [("C-TPG", "C-BLO", 1), ("C-TPG", "C-HAN", 1)], "S02": [("C-PIO", "C-POZ", 1), ("C-POZ", "C-RZE", 1)],
    "S03": [("C-TPG", "C-WRO", 1), ("C-GAD", "C-LUBL", 1)], "S04": [("C-GAD", "C-STU", 1), ("C-GAD", "C-SOS", 1)],
    "S05": [("C-TPG", "C-UTR", 1), ("C-TPG", "C-GEN", 1)], "S06": [("C-BYD", "C-ROT", 1), ("C-BYD", "C-WRO", 1)],
    "S07": [("C-GAD", "C-KOL", 1), ("C-GAD", "C-STR", 1)], "S08": [("C-GAD", "C-HAM", 1), ("C-GAD", "C-BIA", 1)],
    "S09": [("C-LODZ", "C-HAN", 1), ("C-LODZ", "C-GDA", 1)], "S10": [("C-TPG", "C-HAN", 1)],
    "S11": [("C-GDA", "C-POZ", 1), ("C-GDA", "C-PRA", 1)], "S12": [("C-PIO", "C-GON", 1), ("C-TPG", "C-LEI", 1)],
}
REEFER = {"K03"}
CONTRACT_CLIENTS = [c[0] for c in CUST]
EUR_DOMESTIC = {"K10"}  # forwarder billed in EUR also for domestic legs (23% VAT converted at NBP rate)

LANE = {}
for cl, lst in LANES.items():
    for i, (o, dd_, w) in enumerate(lst):
        so, sd = SITES[o], SITES[dd_]
        km = km_between(so["city"], sd["city"]) + R("lanekm", cl, i).randint(6, 28)
        intl = so["country"] != "PL" or sd["country"] != "PL"
        cur = "EUR" if (intl or cl in EUR_DOMESTIC or CUSTOMERS[cl]["country"] != "PL") else "PLN"
        r = R("lane", cl, i)
        if cur == "EUR":
            rate = r.uniform(1.42, 1.68) if km > 350 else r.uniform(1.85, 2.30)
            p26 = max(Decimal("520"), Decimal(str(round(km * rate / 5) * 5)))
        else:
            rate = r.uniform(6.2, 7.4) if km > 150 else r.uniform(8.5, 11.0)
            p26 = max(Decimal("1050"), Decimal(str(round(km * rate / 10) * 10)))
        p25 = (p26 / Decimal(str(r.uniform(1.035, 1.065)))).quantize(Decimal("1"))
        p25 = Decimal(str(round(p25 / 5) * 5)) if cur == "EUR" else Decimal(str(round(p25 / 10) * 10))
        lid = f"{cl}-R{i + 1:02d}"
        LANE[lid] = dict(lane_id=lid, client=cl, origin=o, dest=dd_, origin_city=so["city"], dest_city=sd["city"],
                         origin_cc=so["country"], dest_cc=sd["country"], km=km, currency=cur, intl=intl,
                         price_2025=p25.quantize(Q2), price_2026=p26.quantize(Q2), weight=w,
                         trailer="chłodnia" if cl in REEFER else "plandeka")

# rate cards: client -> list of versions
CENNIK = {}
for cl in CONTRACT_CLIENTS:
    c = CUSTOMERS[cl]
    eur = c["country"] != "PL" or cl in EUR_DOMESTIC
    v26_from = {"K07": D(2026, 7, 1), "K11": D(2026, 3, 1), "K05": D(2026, 2, 1)}.get(cl, D(2026, 1, 1))
    base = {"K02": Decimal("5.60"), "K05": Decimal("5.60"), "K09": Decimal("5.60"), "K12": Decimal("5.60")}.get(
        cl, Decimal("5.50"))
    share = {"K03": Decimal("0.32"), "K10": Decimal("0.28")}.get(cl, Decimal("0.30"))
    common = dict(free_hours=2, wait_pln=Decimal("90.00"), wait_eur=Decimal("40.00"), stop_pln=Decimal("150.00"),
                  stop_eur=Decimal("50.00"), fuel_share=share, fuel=cl not in ("K12",))
    CENNIK[cl] = [
        dict(id=f"CEN/{cl}/2025", client=cl, year=2025, valid_from=D(2025, 1, 1), valid_to=v26_from - TD(days=1),
             fuel_base=base + Decimal("0.40"), **common),
        dict(id=f"CEN/{cl}/2026", client=cl, year=2026, valid_from=v26_from, valid_to=D(2026, 12, 31),
             fuel_base=base, **common),
    ]


def cennik_for(cl, d):
    for v in CENNIK.get(cl, []):
        if v["valid_from"] <= d <= v["valid_to"]:
            return v
    return None


# contracts and addenda
CONTRACTS = []
for i, cl in enumerate(CONTRACT_CLIENTS):
    c = CUSTOMERS[cl]
    r = R("contract", cl)
    signed = D(max(c["since"], 2019) + (1 if c["since"] < 2019 else 0), r.randint(1, 12), r.randint(2, 27))
    if signed > D(2025, 12, 1):
        signed = D(2025, 11, 14)
    no = f"UR/{signed.year}/{i + 3:02d}" if c["lang"] == "pl" else f"FA-{signed.year}-{i + 3:02d}"
    CONTRACTS.append(dict(id=no, client=cl, kind="umowa_ramowa", signed=signed, valid_from=signed,
                          valid_to="" if r.random() < 0.6 else D(2027, 12, 31),
                          language={"pl": "pl", "de": "de/pl", "en": "en/pl"}[c["lang"]], payment_days=c["pay_days"],
                          note=""))
    an = 0
    for v in CENNIK[cl]:
        an += 1
        d0 = v["valid_from"] - TD(days=r.randint(12, 40))
        CONTRACTS.append(dict(id=f"{no}/A{an}", client=cl, kind="aneks_cennik", signed=d0, valid_from=v["valid_from"],
                              valid_to=v["valid_to"], language="pl" if c["lang"] == "pl" else f"{c['lang']}/pl",
                              payment_days=c["pay_days"], note=f"Aneks nr {an}: cennik {v['year']} ({v['id']})"))
# Electra-Dom: addendum on storage (warehouse) services; Detalix: name change notice
CONTRACTS.append(dict(id="UM/2024/11", client="K06", kind="umowa_skladowania", signed=D(2024, 10, 28),
                      valid_from=D(2024, 11, 1), valid_to="", language="pl", payment_days=45,
                      note="Umowa składowania i obsługi magazynowej, Tarnowo Podgórne: 28,00 PLN/paleta/miesiąc + "
                           "8,50 PLN/paleta przyjęcie i 8,50 PLN wydanie"))

# ---------------------------------------------------------------- fleet
MAKES = [("MAN", "TGX 18.510 4x2 BLS"), ("Scania", "R 450 A4x2NA"), ("DAF", "XF 480 FT"), ("Volvo", "FH 500 4x2T"),
         ("Mercedes-Benz", "Actros 1848 LS")]
LESSORS = ["Leasing Wielkopolski S.A.", "Prime Truck Leasing Sp. z o.o.", "własny"]
VEH = []
TRAILERS = []
used_plates = set()


def plate(r, pref="PO"):
    al = "ACEFGHJKLMNPRSTUVWXY"
    while True:
        p = f"{pref} {r.randint(1, 9)}{r.choice(al)}{r.choice(al)}{r.randint(10, 99)}"
        if p not in used_plates:
            used_plates.add(p)
            return p


def vin(r, make):
    wmi = {"MAN": "WMA", "Scania": "YS2", "DAF": "XLR", "Volvo": "YV2", "Mercedes-Benz": "WDB",
           "Schmitz Cargobull": "WSM", "Krone": "WKE", "Wielton": "SUW"}[make]
    al = "ABCDEFGHJKLMNPRSTUVWXYZ0123456789"
    return wmi + "".join(r.choice(al) for _ in range(6)) + str(r.randint(0, 9)) + "".join(r.choice(al) for _ in range(7))


vr = R("fleet")
for i in range(104):
    make, model = MAKES[i % 5] if i % 7 else MAKES[(i // 7) % 5]
    year = vr.choice([2019, 2020, 2021, 2021, 2022, 2022, 2023, 2023, 2024, 2025])
    reefer = i < 16
    VEH.append(dict(id=f"C{i + 1:03d}", kind="ciągnik siodłowy", plate=plate(vr), make=make, model=model,
                    year=year, vin=vin(vr, make), euro="EURO 6", axles=2,
                    fuel_l100=Decimal(str(round(vr.uniform(26.5, 30.8), 1))),
                    tank_l=vr.choice([1100, 1200, 1300, 1400]),
                    lessor=LESSORS[0] if i % 3 == 0 else (LESSORS[1] if i % 3 == 1 else LESSORS[2]),
                    lease_pln=Decimal(str(vr.choice([8900, 9450, 9800, 10400, 11200]))) if i % 3 != 2 else ZERO,
                    inspection_until=D(2027, vr.randint(1, 12), vr.randint(1, 28)),
                    oc_until=D(2027, vr.randint(1, 6), vr.randint(1, 28)),
                    tachograph="smart v2" if year >= 2024 else "smart v1",
                    card=f"7083 5501 {vr.randint(1000, 9999)} {vr.randint(1000, 9999)}", reefer_unit="",
                    pair_trailer=""))
for i in range(118):
    reefer = i < 16
    make = vr.choice(["Schmitz Cargobull", "Krone", "Wielton"])
    TRAILERS.append(dict(id=f"N{i + 1:03d}", kind="naczepa chłodnia" if reefer else
                         ("naczepa plandeka mega" if i % 9 == 0 else "naczepa plandeka standard"),
                         plate=f"PO {vr.randint(1000, 9999)}{vr.choice('ACEFHJKLNPRSTUWXY')}", make=make,
                         model={"Schmitz Cargobull": "SKO 24" if reefer else "S.CS",
                                "Krone": "SD Cool Liner" if reefer else "Profi Liner",
                                "Wielton": "NS 3 K" if reefer else "NS 3 S"}[make],
                         year=vr.choice([2018, 2019, 2020, 2021, 2022, 2023, 2024]), vin=vin(vr, make),
                         pallets=33, payload_kg=24000 if not reefer else 22500,
                         inspection_until=D(2027, vr.randint(1, 12), vr.randint(1, 28))))
# reefer tractors pull reefer trailers
for i, v in enumerate(VEH):
    v["pair_trailer"] = TRAILERS[i]["id"]
    v["reefer"] = i < 16
# trap: tractor whose technical inspection expired on 12 Sep 2026 and kept running until 3 Oct
INSPECTION_TRAP = "C047"
VEH_BY = {v["id"]: v for v in VEH}
VEH_BY[INSPECTION_TRAP]["inspection_until"] = D(2026, 9, 12)
TR_BY = {t["id"]: t for t in TRAILERS}

# drivers: two per tractor (2-week rotation) + spares
DRIVERS = []
dr = R("drivers")
for i in range(212):
    nat = "PL" if i % 4 else dr.choice(["UA", "UA", "UA", "BY"])
    if nat == "PL":
        name = pl_person(dr, female=(i == 77 or i == 151))
    elif nat == "UA":
        name = f"{dr.choice(UA_M)} {dr.choice(UA_L)}"
    else:
        name = f"{dr.choice(BY_M)} {dr.choice(BY_L)}"
    DRIVERS.append(dict(id=f"KIE-{i + 1:03d}", name=name, nationality=nat,
                        phone=f"+48 {dr.choice([5, 6, 7, 8])}{dr.randint(10, 99)} {dr.randint(100, 999)} {dr.randint(100, 999)}",
                        licence=f"{dr.randint(10000, 99999)}/{dr.randint(10, 26):02d}/{dr.randint(3000, 3299)}",
                        categories="B, C, CE", card_no=f"PL{dr.randint(10**13, 10**14 - 1)}",
                        card_until=D(2027 + dr.randint(0, 3), dr.randint(1, 12), dr.randint(1, 28)),
                        qualification_until=D(2027 + dr.randint(0, 4), dr.randint(1, 12), dr.randint(1, 28)),
                        medical_until=D(2027 + dr.randint(0, 3), dr.randint(1, 12), dr.randint(1, 28)),
                        adr=dr.random() < 0.18, employment="umowa o pracę" if dr.random() < 0.82 else "B2B (kontrakt)",
                        since=D(dr.randint(2008, 2025), dr.randint(1, 12), 1), vehicle=""))
DRV_BY = {d["id"]: d for d in DRIVERS}
for i, v in enumerate(VEH):
    v["drivers"] = [DRIVERS[2 * i]["id"], DRIVERS[2 * i + 1]["id"]]
    DRIVERS[2 * i]["vehicle"] = DRIVERS[2 * i + 1]["vehicle"] = v["id"]
MEDICAL_TRAP = VEH_BY["C022"]["drivers"][0]
DRV_BY[MEDICAL_TRAP]["medical_until"] = D(2026, 8, 14)


def driver_for(v, d):
    k = d.isocalendar()[1] // 2 % 2
    return v["drivers"][k]


# ---------------------------------------------------------------- subcontractors and suppliers
SUBS = [  # code, name, city, street, postal, invoicing, discount vs freight
    ("P01", "Trans-Kos Jan Kos", "Konin", "ul. Spółdzielców 14", "62-510", "month"),
    ("P02", "Usługi Transportowe Marek Lis", "Gniezno", "ul. Pałucka 4", "62-200", "order"),
    ("P03", "KRAM-TRANS Sp. z o.o.", "Kalisz", "ul. Częstochowska 140", "62-800", "month"),
    ("P04", "Fenix Logistic Sp. z o.o.", "Łódź", "ul. Rokicińska 156", "92-412", "month"),
    ("P05", "Al-Trans Adam Lewicki", "Leszno", "ul. Poznańska 70", "64-100", "month"),
    ("P06", "Euro-Kurs Sp. z o.o.", "Ostrów Wielkopolski", "ul. Kaliska 99", "63-400", "month"),
]
SUPPLIERS = {}
for code, name, city, street, postal, inv in SUBS:
    r = R("sup", code)
    n_ = nip(r, r.choice(["665", "784", "618", "697", "622", "727"]))
    SUPPLIERS[code] = dict(code=code, name=name, kind="przewoźnik (podwykonawca)", nip=n_, street=street, postal=postal,
                           city=city, invoicing=inv, pay_days=45, optima_konto=f"202-{len(SUPPLIERS) + 1:03d}",
                           iban=pl_iban(r, r.choice(["102", "105", "109", "114", "124"])),
                           email=f"biuro@{ascii_mail(name.split()[0]).replace('-', '')}-transport.pl")
OTHER_SUP = [  # code, name, kind, city, street, postal, pay days, email domain
    ("D01", "PaliwoNet Sp. z o.o.", "karty paliwowe", "Warszawa", "ul. Grzybowska 87", "00-844", 14, "paliwonet.pl"),
    ("D02", "EuroMyto Serwis Sp. z o.o.", "opłaty drogowe (zagraniczne)", "Wrocław", "ul. Strzegomska 140", "54-429", 14, "euromyto.pl"),
    ("D03", "Leasing Wielkopolski S.A.", "leasing operacyjny", "Poznań", "ul. Królowej Jadwigi 43", "61-872", 10, "leasingwlkp.pl"),
    ("D04", "Prime Truck Leasing Sp. z o.o.", "leasing operacyjny", "Warszawa", "ul. Postępu 21", "02-676", 10, "primetruckleasing.pl"),
    ("D05", "Truck-Serwis Komorniki Sp. z o.o.", "serwis pojazdów", "Komorniki", "ul. Fabryczna 3", "62-052", 21, "truckserwis-komorniki.pl"),
    ("D06", "OponPol Sp. z o.o.", "opony i serwis ogumienia", "Poznań", "ul. Krzywoustego 72", "61-144", 21, "oponpol.pl"),
    ("D07", "Lokator GPS Sp. z o.o.", "telematyka GPS", "Gdańsk", "ul. Trzy Lipy 3", "80-172", 14, "lokatorgps.pl"),
    ("D08", "KursPlan Software Sp. z o.o.", "system TMS (abonament)", "Kraków", "ul. Lubomirskiego 20", "31-509", 14, "kursplan.pl"),
    ("D09", "TelNet Mobile Sp. z o.o.", "telefonia komórkowa", "Warszawa", "ul. Marynarska 12", "02-674", 14, "telnetmobile.pl"),
    ("D10", "Wielkopolska Energia Obrót Sp. z o.o.", "energia elektryczna (baza)", "Poznań", "ul. Strzeszyńska 58", "60-479", 14, "wlkpenergia.pl"),
    ("D11", "Securo Poznań Sp. z o.o.", "ochrona bazy", "Poznań", "ul. Bułgarska 69", "60-320", 14, "securo.pl"),
    ("D12", "Myjnia Truck Wash Komorniki s.c.", "myjnia pojazdów", "Komorniki", "ul. Poznańska 140", "62-052", 14, "truckwash-komorniki.pl"),
    ("D13", "IT Partner Poznań Sp. z o.o.", "obsługa IT i licencje", "Poznań", "ul. Grunwaldzka 182", "60-166", 14, "itpartner-poznan.pl"),
]
for code, name, kind, city, street, postal, payd, dom in OTHER_SUP:
    r = R("sup", code)
    SUPPLIERS[code] = dict(code=code, name=name, kind=kind, nip=nip(r, r.choice(["525", "779", "897", "777", "584", "679"])),
                           street=street, postal=postal, city=city, invoicing="month", pay_days=payd,
                           optima_konto=f"202-{len(SUPPLIERS) + 1:03d}",
                           iban=pl_iban(r, r.choice(["102", "105", "109", "114", "124", "116"])), email=f"faktury@{dom}")

# ---------------------------------------------------------------- order demand
RATE = {"K01": 6.4, "K02": 2.9, "K03": 6.0, "K04": 3.2, "K05": 2.2, "K06": 5.0, "K07": 5.1, "K08": 2.5, "K09": 0.9,
        "K10": 1.7, "K11": 3.0, "K12": 0.7}
SEASON = {6: 1.0, 7: 0.95, 8: 0.88, 9: 1.05, 10: 1.1, 11: 1.12}
GOODS = {
    "K01": ("meble skrzyniowe (paczki)", "Möbel in Kartons", "furniture (flat-pack)", (22, 33), (7500, 12800)),
    "K02": ("elementy meblowe / fronty", "Möbelteile / Fronten", "furniture components", (24, 33), (9000, 16500)),
    "K03": ("nabiał – produkty mleczne (2–6 °C)", "Milchprodukte (2–6 °C)", "dairy products (2–6 °C)", (26, 33), (17500, 22000)),
    "K04": ("części samochodowe w skrzyniach", "Autoteile in Gitterboxen", "automotive parts", (14, 26), (6500, 14500)),
    "K05": ("towary AGD i elektronika", "Elektrogeräte", "household appliances", (28, 33), (8000, 13500)),
    "K06": ("sprzęt AGD", "Haushaltsgeräte", "household appliances", (26, 33), (8500, 14000)),
    "K07": ("napoje w butelkach PET", "Getränke (PET)", "soft drinks (PET)", (30, 33), (20500, 23900)),
    "K08": ("płytki ceramiczne", "Keramikfliesen", "ceramic tiles", (20, 26), (21000, 24000)),
    "K09": ("meble tapicerowane", "Polstermöbel", "upholstered furniture", (30, 33), (6000, 9500)),
    "K10": ("towar drobnicowy z kontenera", "Stückgut aus Container", "general cargo (ex container)", (18, 33), (9000, 21000)),
    "K11": ("opakowania kartonowe", "Kartonagen", "cardboard packaging", (26, 33), (5500, 9800)),
    "K12": ("meble kuchenne", "Küchenmöbel", "kitchen furniture", (26, 33), (8000, 12500)),
}
PACK = {"K04": "Gitterbox / skrzynia metalowa", "K08": "palety EUR (płytki, folia)"}


def poisson(r, lam):
    L, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= r.random()
        if p <= L:
            return k
        k += 1


ORDERS = []
WORKDAYS = [d for d in days(P_START, P_END) if d.weekday() < 6 and d not in HOL_PL]
for d in WORKDAYS:
    sat = d.weekday() == 5
    for cl, lam in RATE.items():
        lam_d = lam * SEASON[d.month] * (0.18 if sat else 1.0)
        n = poisson(R("demand", cl, d), lam_d)
        for k in range(n):
            ORDERS.append({"client": cl, "load_date": d, "k": k})
    if not sat:
        rs = R("spot", d)
        if rs.random() < 0.55:
            sc = rs.choice([s[0] for s in SPOT])
            ORDERS.append({"client": sc, "load_date": d, "k": 0})
# K06 storage moves into our depot only from ED-WRO -> WT-TPG lanes (already in lanes)

# order attributes
mcount = defaultdict(int)
for o in sorted(ORDERS, key=lambda o: (o["load_date"], o["client"], o["k"])):
    r = R("order", o["client"], o["load_date"], o["k"])
    lanes = [l for l in LANE.values() if l["client"] == o["client"]]
    lane = r.choices(lanes, weights=[l["weight"] for l in lanes])[0]
    mcount[(o["load_date"].year, o["load_date"].month)] += 1
    ym = (o["load_date"].year, o["load_date"].month)
    o["id"] = f"ZL/{ym[0] % 100:02d}/{ym[1]:02d}/{mcount[ym]:04d}"
    o["lane"] = lane["lane_id"]
    g = GOODS.get(o["client"], ("towar paletowy", "Palettenware", "palletised goods", (12, 33), (4000, 18000)))
    o["goods_pl"], o["goods_de"], o["goods_en"] = g[0], g[1], g[2]
    o["pallets"] = r.randint(*g[3])
    o["weight_kg"] = int(round(r.uniform(*g[4]) * (o["pallets"] / g[3][1]) ** 0.35 / 10) * 10)
    o["packaging"] = PACK.get(o["client"], "palety EUR")
    o["received"] = o["load_date"] - TD(days=r.choice([1, 1, 1, 2, 2, 3, 4]))
    o["load_slot"] = DT.combine(o["load_date"], DT.min.time()) + timedelta(hours=r.choice([6, 7, 7, 8, 8, 9, 10, 11, 12, 13, 14]),
                                                                           minutes=r.choice([0, 0, 30]))
    pref = {"K01": "ZT", "K02": "BA-", "K03": "ZK/", "K04": "4500", "K05": "VDM-", "K06": "ED-WZ-", "K07": "NJ/",
            "K08": "CB-", "K09": "PO-", "K10": "BB/", "K11": "KX-", "K12": "ORD-"}.get(o["client"], "")
    o["client_ref"] = {"K01": f"ZT-{r.randint(20000, 29999)}/26", "K02": f"BA-{r.randint(4100000, 4199999)}",
                       "K03": f"ZK/{r.randint(1000, 9999)}/{ym[1]:02d}", "K04": f"4500{r.randint(100000, 999999)}",
                       "K05": f"VDM-{r.randint(250000, 259999)}", "K06": f"ED-WZ-{r.randint(70000, 89999)}",
                       "K07": f"NJ/{r.randint(100, 999)}/{ym[1]:02d}/26", "K08": f"CB-{r.randint(5000, 7999)}",
                       "K09": f"PO-{r.randint(88000, 89999)}", "K10": f"BB/{r.randint(1200, 1999)}/26",
                       "K11": f"KX-{r.randint(3000, 3999)}", "K12": f"ORD-{r.randint(7000, 7999)}"}.get(
        o["client"], f"tel./e-mail {o['received'].strftime('%d.%m')}")
    del pref
    o["drops"] = 2 if (o["client"] in ("K03", "K06", "K07", "K11") and not LANE[o["lane"]]["intl"]
                       and r.random() < 0.09) else 1
    o["second_drop"] = ""
    if o["drops"] == 2:
        cands = [s for s in SITES.values() if s["country"] == "PL" and s["id"] != lane["dest"] and s["id"].startswith("C-")
                 and 15 < hav((s["lat"], s["lon"]), (SITES[lane["dest"]]["lat"], SITES[lane["dest"]]["lon"])) < 130]
        if cands:
            o["second_drop"] = sorted(cands, key=lambda s: s["id"])[r.randrange(len(cands))]["id"]
        else:
            o["drops"] = 1
    o["temp"] = "+2/+6 °C" if o["client"] in REEFER else ""
    o["dispatcher"] = CUSTOMERS[o["client"]]["dispatcher"]
ORDERS.sort(key=lambda o: o["load_slot"])
ORD_BY = {o["id"]: o for o in ORDERS}

# ---------------------------------------------------------------- dispatch: vehicles, timelines, GPS
SPEED = 68.0
KURSY = []
STOPS = []          # GPS stops (truth), with kurs reference
FUEL = []           # fuel card transactions
TOLLS = []          # (date, plate, country, km, amount, currency, system)
vstate = {v["id"]: {"free": DT(2026, 5, 31, 18, 0), "loc": ("Tarnowo Podgórne"), "since_fill": 0.0,
                    "odo": R("odo", v["id"]).randint(180000, 690000), "card_balance": 0.0} for v in VEH}

PRICE_DIESEL = {  # net price per litre in local currency, by country and month
    "PL": {m: (FUEL_INDEX[(2026, m)] + Decimal("0.36")).quantize(Q2) for m in range(6, 12)},
}
EUR_DIESEL = {"DE": Decimal("1.362"), "NL": Decimal("1.452"), "BE": Decimal("1.398"), "FR": Decimal("1.441"),
              "IT": Decimal("1.468"), "CZ": Decimal("1.302"), "SK": Decimal("1.317"), "AT": Decimal("1.335")}
VAT_FOREIGN = {"DE": 19, "NL": 21, "BE": 21, "FR": 20, "IT": 22, "CZ": 21, "SK": 23, "AT": 20, "PL": 23}
TOLL_RATE = {  # share of km tolled, rate per km, currency, system
    "PL": (0.42, Decimal("0.46"), "PLN", "e-TOLL"), "DE": (0.93, Decimal("0.348"), "EUR", "Toll Collect"),
    "NL": (0.55, Decimal("0.181"), "EUR", "Vrachtwagenheffing"), "BE": (0.80, Decimal("0.196"), "EUR", "Viapass"),
    "FR": (0.65, Decimal("0.284"), "EUR", "Télépéage"), "IT": (0.85, Decimal("0.231"), "EUR", "Telepass"),
    "CZ": (0.62, Decimal("0.214"), "EUR", "MYTO CZ"), "SK": (0.55, Decimal("0.208"), "EUR", "eMýto"),
    "AT": (0.90, Decimal("0.474"), "EUR", "GO-Maut")}
STATION = {"PL": ["Stacja Paliw TIR-Serwis", "MOP Stacja Kierowca", "Truck Stop Paliwa 24h", "Stacja Wielkopolanka"],
           "DE": ["Autohof", "Truck Center", "LKW-Tankstelle"], "NL": ["Truckstop", "Tankstation"],
           "BE": ["Truckstop"], "FR": ["Relais Routier", "Station PL"], "IT": ["Stazione TIR", "Area di Servizio"],
           "CZ": ["Čerpací stanice TIR"], "SK": ["Čerpacia stanica TIR"], "AT": ["Autohof", "LKW-Tankstelle"]}


def hm(t):
    return t.replace(second=0, microsecond=0)


def drive(vid, t, pts, km_total, kurs, phase, r):
    """Drive along pts for km_total km starting at t: pauses after 4.5 h, daily rest after 9 h, fuel stops.
    Returns arrival time. Records GPS stops, fuel transactions and toll rows."""
    v = VEH_BY[vid]
    st = vstate[vid]
    if km_total <= 0:
        return t
    hours = km_total / SPEED
    driven, block, day_drive = 0.0, 0.0, 0.0
    remaining = hours
    seg_hours = 0.25
    km_done = 0.0
    while remaining > 1e-6:
        step = min(seg_hours, remaining)
        t += timedelta(hours=step)
        remaining -= step
        driven += step
        block += step
        day_drive += step
        km_step = step * SPEED
        km_done += km_step
        st["since_fill"] += km_step * float(v["fuel_l100"]) / 100
        st["odo"] += km_step
        if remaining <= 1e-6:
            break
        stop = None
        if day_drive >= 9.0:
            stop = ("Odpoczynek dobowy", timedelta(hours=11, minutes=r.randint(0, 50)))
            day_drive, block = 0.0, 0.0
        elif block >= 4.5:
            stop = ("Pauza", timedelta(minutes=r.randint(45, 62)))
            block = 0.0
        if stop:
            lat, lon, cc = point_at(pts, km_done / km_total)
            typ, dur = stop
            if st["since_fill"] > r.uniform(620, 900) and typ == "Pauza":
                typ = "Tankowanie"
                add_fill(vid, t, lat, lon, cc, r)
            STOPS.append(dict(vehicle=vid, start=hm(t), end=hm(t + dur), kind=typ, lat=round(lat, 4),
                              lon=round(lon, 4), place=nearest_town(lat, lon), country=cc, kurs=kurs, site="",
                              order=""))
            t += dur
    return t


def add_fill(vid, t, lat, lon, cc, r):
    v = VEH_BY[vid]
    st = vstate[vid]
    litres = Decimal(str(round(st["since_fill"] + r.uniform(-8, 25), 2)))
    st["since_fill"] = 0.0
    town = nearest_town(lat, lon)
    FUEL.append(dict(vehicle=vid, card=v["card"], ts=hm(t + timedelta(minutes=r.randint(3, 20))), country=cc,
                     station=f"{r.choice(STATION[cc])} {town}", product="ON", litres=litres,
                     odometer=int(st["odo"]), flag=""))
    if r.random() < 0.22:
        FUEL.append(dict(vehicle=vid, card=v["card"], ts=hm(t + timedelta(minutes=r.randint(21, 30))), country=cc,
                         station=f"{r.choice(STATION[cc])} {town}", product="AdBlue",
                         litres=Decimal(str(r.choice([20, 30, 40, 50, 60]))), odometer=int(st["odo"]), flag=""))


def add_tolls(vid, start, km_cc, kurs):
    for cc, km in sorted(km_cc.items()):
        share, rate, cur, system = TOLL_RATE[cc]
        tk = Decimal(str(round(km * share, 1)))
        if tk <= 0:
            continue
        TOLLS.append(dict(date=start.date(), vehicle=vid, country=cc, system=system, km=tk,
                          amount=(tk * rate).quantize(Q2, ROUND_HALF_UP), currency=cur, kurs=kurs))


def site_stop(vid, t_arr, minutes, sid, kind, kurs, order):
    s = SITES[sid]
    STOPS.append(dict(vehicle=vid, start=hm(t_arr), end=hm(t_arr + timedelta(minutes=minutes)), kind=kind,
                      lat=s["lat"], lon=s["lon"], place=f"{s['city']}, {s['street']}", country=s["country"],
                      kurs=kurs, site=sid, order=order))
    return t_arr + timedelta(minutes=minutes)


def onsite_minutes(r):
    x = r.random()
    if x < 0.83:
        return r.randint(38, 112)
    if x < 0.945:
        return r.randint(124, 236)
    return r.randint(247, 515)


def slot_after(t, r):
    """Unloading slot: next half hour after ETA, inside 6:00-16:00 working hours."""
    s = t.replace(minute=0, second=0, microsecond=0) + timedelta(minutes=30 if t.minute < 30 else 60)
    if s.hour < 6:
        s = s.replace(hour=6, minute=0)
    if s.hour >= 16:
        s = (s + timedelta(days=1)).replace(hour=r.choice([6, 7, 8]), minute=0)
    while s.weekday() == 6 or s.date() in HOL_PL:
        s = (s + timedelta(days=1)).replace(hour=r.choice([6, 7, 8]), minute=0)
    return s


kcount = defaultdict(int)
SUB_KURS = []
# groupage: two small domestic orders of the same client and day from the same origin travel together
merged = set()
pair_of = {}
by_key = defaultdict(list)
for o in ORDERS:
    ln = LANE[o["lane"]]
    if not ln["intl"] and o["client"] in ("K07", "K11") and o["drops"] == 1:
        by_key[(o["client"], o["load_date"], ln["origin"])].append(o)
for key, lst in by_key.items():
    lst = [o for o in lst]
    for a, b in zip(lst[0::2], lst[1::2]):
        if R("grp", a["id"]).random() < 0.5:
            pa = max(10, R("grpp", a["id"]).randint(10, 16))
            pb = 33 - pa - R("grpp", b["id"]).randint(0, 6)
            for x_, pn in ((a, pa), (b, pb)):
                x_["weight_kg"] = int(round(x_["weight_kg"] * pn / x_["pallets"] / 10) * 10)
                x_["pallets"] = pn
            b["load_slot"] = a["load_slot"]
            pair_of[a["id"]] = b["id"]
            merged.add(b["id"])

for o in ORDERS:
    if o["id"] in merged:
        continue
    group = [o] + ([ORD_BY[pair_of[o["id"]]]] if o["id"] in pair_of else [])
    ln = LANE[o["lane"]]
    r = R("kurs", o["id"])
    ym = (o["load_date"].year, o["load_date"].month)
    kcount[ym] += 1
    kid = f"KR-{ym[0] % 100:02d}{ym[1]:02d}-{kcount[ym]:04d}"
    reefer = o["client"] in REEFER
    org_city = ln["origin_city"]
    # choose the free vehicle closest to the loading point
    best = None
    for v in VEH:
        if v["reefer"] != reefer:
            continue
        st = vstate[v["id"]]
        dkm = km_between(st["loc"], org_city) if st["loc"] != org_city else 0
        ready = st["free"] + timedelta(hours=dkm / SPEED * 1.25 + 0.5)
        if ready <= o["load_slot"] + timedelta(minutes=30):
            score = dkm + (r.random() * 25)
            if best is None or score < best[0]:
                best = (score, v, dkm)
    for g in group:
        g["kurs"] = kid
    k = dict(id=kid, orders=[g["id"] for g in group], client=o["client"], lane=o["lane"], load_date=o["load_date"],
             own=best is not None)
    if best is not None and r.random() < (0.10 if ln["intl"] else 0.05) and not reefer:
        best = None  # dispatcher gives the load to a subcontractor (peak days, lanes without a return load)
        k["own"] = False
    if best is None:  # no own truck available: subcontract
        sub = r.choice(["P01", "P02", "P03", "P04", "P05", "P06"] + (["P03", "P04"] if ln["intl"] else []))
        al = "ACEFGHJKLMNPRSTUVWXY"
        k.update(vehicle="", trailer="", driver="", subcontractor=sub,
                 sub_plate=f"{r.choice(['PKN', 'PGN', 'PKA', 'EL', 'PL', 'POS'])} {r.randint(10000, 99999)}"
                           if r.random() < 0.5 else f"{r.choice(['PKN', 'PKA', 'EL'])} {r.randint(1, 9)}{r.choice(al)}{r.choice(al)}{r.randint(10, 99)}",
                 sub_trailer=f"{r.choice(['PKN', 'PKA', 'EL', 'POS'])} {r.randint(1000, 9999)}{r.choice('ACEFHJKLNPRSTUWXY')}",
                 sub_driver=f"{r.choice(PL_M)} {r.choice(PL_L)}",
                 empty_km=0, loaded_km=ln["km"], depart=None, arrive_load=None)
        transit_h = ln["km"] / 62
        t = o["load_slot"] + timedelta(minutes=r.randint(-20, 40))
        k["arrive_load"] = hm(t)
        t += timedelta(minutes=r.randint(50, 110))
        k["depart_load"] = hm(t)
        t += timedelta(hours=transit_h + (11 * int(transit_h // 9)) + 0.75 * int(transit_h // 4.5))
        for i, g in enumerate(group):
            slot = slot_after(t, r)
            g["unload_slot"] = slot
            g["arrive_unload"] = hm(slot + timedelta(minutes=r.randint(-25, 30)))
            t = g["arrive_unload"] + timedelta(minutes=r.randint(40, 100))
            g["depart_unload"] = hm(t)
            g["load_arrive"], g["load_depart"] = k["arrive_load"], k["depart_load"]
            g["onsite_load_min"] = int((k["depart_load"] - k["arrive_load"]).total_seconds() // 60)
            g["onsite_unload_min"] = int((g["depart_unload"] - g["arrive_unload"]).total_seconds() // 60)
            g["onsite_unload2_min"] = 0
            if g["drops"] == 2:
                t += timedelta(hours=1.2)
                g["onsite_unload2_min"] = r.randint(40, 95)
                t += timedelta(minutes=g["onsite_unload2_min"])
                g["depart_unload"] = hm(t)
        k["end"] = hm(t)
        KURSY.append(k)
        continue
    _, v, dkm = best
    vid = v["id"]
    st = vstate[vid]
    drv = driver_for(v, o["load_date"])
    k.update(vehicle=vid, trailer=v["pair_trailer"], driver=drv, subcontractor="", sub_plate="", sub_trailer="",
             sub_driver="", empty_km=dkm + r.randint(4, 18), loaded_km=0)
    # positioning
    t = max(st["free"], o["load_slot"] - timedelta(hours=dkm / SPEED * 1.25 + r.uniform(0.6, 2.2)))
    k["depart"] = hm(t)
    if dkm > 0:
        pts, kmcc = route(st["loc"], org_city)
        t = drive(vid, t, pts, dkm, kid, "dojazd", r)
        add_tolls(vid, k["depart"], kmcc, kid)
    arr = max(t, o["load_slot"] + timedelta(minutes=r.randint(-50, 25)))
    k["arrive_load"] = hm(arr)
    mins = onsite_minutes(r)
    t = site_stop(vid, arr, mins, ln["origin"], "Załadunek", kid, "|".join(g["id"] for g in group))
    k["depart_load"] = hm(t)
    for g in group:
        g["load_arrive"], g["load_depart"] = k["arrive_load"], k["depart_load"]
        g["onsite_load_min"] = mins
    loc = org_city
    loaded = 0
    for i, g in enumerate(group):
        gl = LANE[g["lane"]]
        dest_city = gl["dest_city"]
        pts, kmcc = route(loc, dest_city)
        km = km_between(loc, dest_city) + (R("lanekm2", g["id"]).randint(4, 16) if loc != dest_city else 0)
        if i == 0:
            km = gl["km"]
            pts, kmcc = route(gl["origin_city"], dest_city)
        start = t
        t = drive(vid, t, pts, km, kid, "ładowny", r)
        add_tolls(vid, start, kmcc, kid)
        loaded += km
        slot = slot_after(t, r)
        g["unload_slot"] = slot
        arr = max(t, slot + timedelta(minutes=r.randint(-35, 20)))
        g["arrive_unload"] = hm(arr)
        um = onsite_minutes(r)
        t = site_stop(vid, arr, um, gl["dest"], "Rozładunek", kid, g["id"])
        g["onsite_unload_min"] = um
        g["onsite_unload2_min"] = 0
        g["depart_unload"] = hm(t)
        loc = dest_city
        if g["drops"] == 2:
            s2 = SITES[g["second_drop"]]
            km2 = km_between(dest_city, s2["city"]) + R("drop2", g["id"]).randint(5, 20)
            pts2, kmcc2 = route(dest_city, s2["city"]) if dest_city != s2["city"] else ([(0, 0, "PL")], {"PL": km2})
            if dest_city != s2["city"]:
                t = drive(vid, t, pts2, km2, kid, "ładowny", r)
            else:
                t += timedelta(hours=km2 / 40)
            add_tolls(vid, t, kmcc2, kid)
            loaded += km2
            arr2 = t + timedelta(minutes=r.randint(0, 20))
            um2 = onsite_minutes(r) if r.random() < 0.5 else r.randint(35, 90)
            t = site_stop(vid, arr2, um2, s2["id"], "Rozładunek", kid, g["id"])
            g["onsite_unload2_min"] = um2
            g["depart_unload"] = hm(t)
            loc = s2["city"]
    k["loaded_km"] = loaded
    k["end"] = hm(t)
    # weekend: trucks rest at the last point (or base) until Monday 5:00 if the kurs ends on Sat/Sun
    nf = t
    if nf.weekday() >= 5 or (nf.weekday() == 4 and nf.hour >= 15):
        mon = (nf + timedelta(days=(7 - nf.weekday()) % 7 or 7)).replace(hour=5, minute=0)
        nf = mon
    st["free"] = nf
    st["loc"] = loc
    KURSY.append(k)
KURS_BY = {k["id"]: k for k in KURSY}

# ---------------------------------------------------------------- delivery documents (CMR / ePOD), status
for o in ORDERS:
    ln = LANE[o["lane"]]
    o["completed"] = o["depart_unload"].date() <= P_END
    o["pod_type"] = "CMR" if ln["intl"] else "ePOD"
    o["delivered"] = o["depart_unload"].date()
    r = R("pod", o["id"])
    # driver brings paper back to the office: domestic ePOD is immediate; CMR comes back with the driver
    o["pod_received"] = o["delivered"] if o["pod_type"] == "ePOD" else add_bd(o["delivered"], r.choice([2, 3, 4, 5, 6, 8]))
    o["cmr_no"] = f"{r.randint(100000, 999999)}" if ln["intl"] else ""
    o["cmr_status"] = "signed" if o["pod_type"] == "CMR" else ""
    o["epod_status"] = "signed" if o["pod_type"] == "ePOD" else ""
    o["remarks_cmr"] = ""
    o["pallets_cmr"] = o["pallets"]
    o["weight_cmr"] = o["weight_kg"]
    o["photo_pod"] = False
    if o["completed"] and r.random() < 0.05 and o["pod_type"] == "CMR":
        o["photo_pod"] = True  # driver sends a phone photo of the CMR to dispatch (client asked for fast POD)

# own trucks: a driver brings the CMRs of his recent trips back together, in one envelope (up to 6, trips loaded in
# the same two weeks), so the office receives all of them on the day the last one comes in
_env = defaultdict(list)
for o in ORDERS:
    if o["completed"] and o["pod_type"] == "CMR" and o.get("kurs") and KURS_BY[o["kurs"]]["own"]:
        _env[(KURS_BY[o["kurs"]]["driver"], o["load_slot"].date().isocalendar()[1] // 2)].append(o)
for _key in sorted(_env):
    _lst = sorted(_env[_key], key=lambda o: (o["load_slot"], o["id"]))
    for _i in range(0, len(_lst), 6):
        _day = max(o["pod_received"] for o in _lst[_i:_i + 6])
        for o in _lst[_i:_i + 6]:
            o["pod_received"] = _day

# ---------------------------------------------------------------- traps on operations
TRAPS = []        # (id, type, refs, detail)
EVENTS = []


def ev(d, text):
    EVENTS.append((d, text))


def pick(lst, n, key):
    rr = R("pick", key)
    lst = sorted(lst, key=lambda o: o["id"] if isinstance(o, dict) else o)
    return rr.sample(lst, n)


completed_intl = [o for o in ORDERS if o["completed"] and o["pod_type"] == "CMR"
                  and o["delivered"] <= P_END - TD(days=12) and o["client"] not in ("K09", "K12")]
# T01: international orders with no CMR at all (lost envelope / never handed in)
T01 = pick([o for o in completed_intl if not o.get("kurs") is None], 6, "T01")
for o in T01:
    o["cmr_status"] = "missing"
    o["pod_received"] = None
TRAPS.append(("T01", "Viaje internacional sin CMR escaneado", [o["id"] for o in T01], ""))
# T02: CMR scanned but box 24 (consignee) not signed / not stamped
T02 = pick([o for o in completed_intl if o["cmr_status"] == "signed"], 3, "T02")
for o in T02:
    o["cmr_status"] = "unsigned"
TRAPS.append(("T02", "CMR escaneado sin firma ni sello del destinatario (casilla 24)", [o["id"] for o in T02], ""))
# T01b: domestic order whose ePOD was never captured (driver app offline), no paper either
dom_done = [o for o in ORDERS if o["completed"] and o["pod_type"] == "ePOD" and o["delivered"] <= P_END - TD(days=12)]
T01B = pick(dom_done, 2, "T01B")
for o in T01B:
    o["epod_status"] = "missing"
    o["pod_received"] = None
TRAPS.append(("T01B", "Viaje nacional sin ePOD (la app no registró la entrega)", [o["id"] for o in T01B], ""))
# T10: pallets on the CMR differ from the order -> claim
T10_O = pick([o for o in completed_intl if o["cmr_status"] == "signed" and o["client"] == "K01"
              and o["pallets"] >= 30 and o["delivered"] >= D(2026, 7, 1)], 1, "T10")[0]
T10_O["pallets_cmr"] = T10_O["pallets"] - 1
T10_O["remarks_cmr"] = f"Brak 1 palety / 1 Palette fehlt – przyjęto {T10_O['pallets'] - 1} pal."
T10B_O = pick([o for o in completed_intl if o["cmr_status"] == "signed" and o["client"] == "K04"
               and o["delivered"] >= D(2026, 8, 1) and o["delivered"] <= D(2026, 9, 20)], 1, "T10B")[0]
T10B_O["weight_cmr"] = T10B_O["weight_kg"] - 640
T10B_O["remarks_cmr"] = "2 Gitterboxen beschädigt, Ware teilweise verformt"
# T17: TMS kurs shows one truck, CMR and GPS show another (dispatcher swapped trucks at the yard)
T17 = []
cand = [k for k in KURSY if k["own"] and LANE[k["lane"]]["intl"] and P_START + TD(days=20) < k["load_date"] < P_END - TD(days=20)
        and all(ORD_BY[x]["cmr_status"] == "signed" for x in k["orders"])]
for k in pick(cand, 2, "T17"):
    real = k["vehicle"]
    others = [v for v in VEH if v["id"] != real and v["reefer"] == VEH_BY[real]["reefer"]]
    k["tms_vehicle"] = R("t17", k["id"]).choice(sorted(others, key=lambda v: v["id"]))["id"]
    T17.append(k["id"])
for k in KURSY:
    k.setdefault("tms_vehicle", k["vehicle"])
TRAPS.append(("T17", "Patente del TMS distinta de la del CMR y del GPS", T17, ""))

# ---------------------------------------------------------------- surcharges (due vs charged)
SURCH = []   # one row per surcharge due or charged
WAIT_UNCHARGED = []
for o in ORDERS:
    if not o["completed"]:
        continue
    cl = o["client"]
    c = cennik_for(cl, o["load_date"])
    ln = LANE[o["lane"]]
    cur = ln["currency"]
    r = R("surch", o["id"])
    for stop, mins in (("załadunek", o["onsite_load_min"]), ("rozładunek", o["onsite_unload_min"]),
                       ("rozładunek 2", o["onsite_unload2_min"])):
        if not mins:
            continue
        excess = mins - 120
        hours = excess // 60 if excess > 0 else 0
        if hours <= 0:
            continue
        rate = (c["wait_eur"] if cur == "EUR" else c["wait_pln"]) if c else (Decimal("40.00") if cur == "EUR" else Decimal("90.00"))
        due = (rate * hours).quantize(Q2)
        charged = r.random() < (0.82 if excess >= 60 else 0)
        SURCH.append(dict(order=o["id"], kind="postój", stop=stop, minutes_on_site=mins, excess_min=excess,
                          hours=hours, rate=rate, currency=cur, due=due, charged=charged))
    if o["drops"] == 2:
        rate = (c["stop_eur"] if cur == "EUR" else c["stop_pln"]) if c else Decimal("150.00")
        SURCH.append(dict(order=o["id"], kind="dodatkowy punkt", stop="rozładunek 2", minutes_on_site=None,
                          excess_min=None, hours=None, rate=rate, currency=cur, due=rate, charged=True))
# T04: GPS waiting beyond free time > 2 h not charged: force a fixed set uncharged, the rest of >2h charged
big = [s for s in SURCH if s["kind"] == "postój" and s["excess_min"] > 120 and CUSTOMERS[ORD_BY[s["order"]]["client"]]["kind"] == "contract"
       and ORD_BY[s["order"]]["kurs"] and KURS_BY[ORD_BY[s["order"]]["kurs"]]["own"]]
T04 = sorted(R("T04").sample(sorted(big, key=lambda s: (s["order"], s["stop"])), 12), key=lambda s: (s["order"], s["stop"]))
for s in big:
    s["charged"] = s in T04 and False or (s not in T04)
for s in SURCH:
    if s["kind"] == "postój" and s["excess_min"] > 120 and s not in T04 and s not in big:
        s["charged"] = True  # spot / subcontracted: charged when reported
TRAPS.append(("T04", "Espera > 2 h por encima de la franquicia (GPS) no cobrada", [f"{s['order']} ({s['stop']})" for s in T04], ""))
# T05: extra unloading point not charged
extra = [s for s in SURCH if s["kind"] == "dodatkowy punkt"]
T05 = sorted(R("T05").sample(sorted(extra, key=lambda s: s["order"]), min(5, len(extra))), key=lambda s: s["order"])
for s in T05:
    s["charged"] = False
TRAPS.append(("T05", "Punto de descarga adicional no cobrado", [s["order"] for s in T05], ""))

# ---------------------------------------------------------------- pricing per order (truth vs billed)
# T07: Napoje Jantar July-August billed at the 2025 rates although aneks nr 2 set the 2026 card from 1 July
# T06: Electra-Dom September invoices: fuel surcharge with the September index instead of August's
for o in ORDERS:
    ln = LANE[o["lane"]]
    cl = o["client"]
    c = cennik_for(cl, o["load_date"])
    if CUSTOMERS[cl]["kind"] == "contract":
        price = ln["price_2026"] if c["year"] == 2026 else ln["price_2025"]
        billed = price
        if cl == "K07" and D(2026, 7, 1) <= o["load_date"] <= D(2026, 8, 31):
            billed = ln["price_2025"]
        o["freight_due"], o["freight_billed"] = price, billed
        o["fuel_pct_due"] = fuel_pct(c["fuel_base"], c["fuel_share"], (o["load_date"].year, o["load_date"].month)) if c["fuel"] else ZERO
        o["fuel_pct_billed"] = o["fuel_pct_due"]
        if cl == "K06" and o["load_date"].month == 10 and c["fuel"]:  # T06: October billed with August's index
            o["fuel_pct_billed"] = fuel_pct_idx(c["fuel_base"], c["fuel_share"], FUEL_INDEX[(2026, 8)])
    else:
        r = R("spotprice", o["id"])
        base = ln["price_2026"] * Decimal(str(round(r.uniform(0.92, 1.12), 3)))
        price = Decimal(str(round(base / 10) * 10)).quantize(Q2) if ln["currency"] == "PLN" else Decimal(str(round(base / 5) * 5)).quantize(Q2)
        o["freight_due"] = o["freight_billed"] = price
        o["fuel_pct_due"] = o["fuel_pct_billed"] = ZERO
    o["currency"] = ln["currency"]
# T19: spot price agreed by e-mail differs from the TMS / invoice
spot_eur = [o for o in ORDERS if CUSTOMERS[o["client"]]["kind"] == "spot" and o["completed"] and o["currency"] == "EUR"
            and o["delivered"] < P_END - TD(days=15)]
T19 = pick(spot_eur, 1, "T19")[0]
T19["freight_due"] = T19["freight_billed"] + Decimal("100.00")
T19_NOTE = f"Precio acordado por e-mail {T19['freight_due']} EUR; TMS y factura {T19['freight_billed']} EUR"
spot_pln = [o for o in ORDERS if CUSTOMERS[o["client"]]["kind"] == "spot" and o["completed"] and o["currency"] == "PLN"
            and o["delivered"] < P_END - TD(days=25)]
T19B = pick(spot_pln, 1, "T19B")[0]
T19B["freight_due"] = T19B["freight_billed"] - Decimal("200.00")  # client disputes: the e-mail said 200 less

# ---------------------------------------------------------------- invoices (sales)
INV = []
INVL = []
inv_seq = defaultdict(int)


def inv_number(kind, d, cur):
    key = (kind, cur if kind == "FV" else "", d.year, d.month)
    inv_seq[key] += 1
    n = inv_seq[key]
    if kind == "FK":
        return f"FK/{n:03d}/{d.month:02d}/{d.year}"
    if cur == "EUR":
        return f"FVE/{n:03d}/{d.month:02d}/{d.year}"
    return f"FV/{n:04d}/{d.month:02d}/{d.year}"


NOT_INVOICED = set()
completed = [o for o in ORDERS if o["completed"]]
# T03: orders with signed CMR / ePOD but never invoiced
cand = [o for o in completed if o["delivered"] < P_END - TD(days=20) and o["cmr_status"] in ("signed", "")
        and o["epod_status"] in ("signed", "") and o not in (T10_O, T10B_O, T19, T19B)]
T03 = pick(cand, 5, "T03")
for o in T03:
    NOT_INVOICED.add(o["id"])
TRAPS.append(("T03", "Viaje con CMR/ePOD firmado y nunca facturado en KSeF", [o["id"] for o in T03], ""))
# orders whose documents are not back by the export date are not invoiced yet (legit, per-order clients)

# subcontracted trips: the carrier e-mails a photo or scan of the signed CMR to dispatch (that e-mail is the POD date in
# the TMS, `pod_received`) and posts the original later, with its invoice: one envelope per trip for carriers that
# invoice per order, one per month for carriers that invoice monthly. `cmr_orig_received` = original CMR in the office
# (own trucks: the driver's envelope, i.e. `pod_received`).
def sub_issue_date(k):
    last = max(ORD_BY[x]["depart_unload"].date() for x in k["orders"])
    if SUPPLIERS[k["subcontractor"]]["invoicing"] == "order":
        return add_bd(last, R("subiss", k["id"]).randint(2, 6))
    return nbd(month_end(last.year, last.month) + TD(days=1))


_post = defaultdict(list)
for k in KURSY:
    if not k["own"]:
        k["sub_issue"] = sub_issue_date(k)
        per_order = SUPPLIERS[k["subcontractor"]]["invoicing"] == "order"
        _post[(k["subcontractor"], k["id"] if per_order else k["sub_issue"].isoformat())].append(k)
for _key in sorted(_post):
    _ks = _post[_key]
    _pods = [ORD_BY[x]["pod_received"] for k in _ks for x in k["orders"] if ORD_BY[x]["pod_received"]]
    _arr = add_bd(max([_ks[0]["sub_issue"]] + _pods), R("subpost", *_key).randint(2, 5))
    for k in _ks:
        k["cmr_orig"] = _arr
for o in ORDERS:
    o["cmr_orig_received"] = None
    if o["pod_type"] == "CMR" and o["pod_received"] and o["cmr_status"] != "missing":
        k = KURS_BY[o["kurs"]] if o.get("kurs") else None
        o["cmr_orig_received"] = k["cmr_orig"] if k and not k["own"] else o["pod_received"]


def vat_kind(cl, ln, cur):
    c = CUSTOMERS[cl]
    if c["country"] != "PL":
        return "np II"
    if ln["intl"]:
        return "0 KR"
    return "23"


def tax_point(d):
    return d


def make_invoice(cl, issue, orders, cur, period_label, kind="FV", extra_lines=None, note="", dup_of=""):
    c = CUSTOMERS[cl]
    no = inv_number(kind, issue, cur)
    lines = []
    for o in orders:
        ln = LANE[o["lane"]]
        vk = vat_kind(cl, ln, cur)
        lines.append(dict(kind="fracht", order=o["id"], qty=1, unit_net=o["freight_billed"], net=o["freight_billed"],
                          vat=vk, service_date=o["delivered"]))
        for s in SURCH:
            if s["order"] == o["id"] and s["charged"]:
                lines.append(dict(kind=s["kind"], order=o["id"], qty=s["hours"] or 1, unit_net=s["rate"], net=s["due"],
                                  vat=vk, service_date=o["delivered"], stop=s["stop"]))
    # fuel surcharge aggregated per invoice and per percentage (and per VAT kind)
    agg = defaultdict(lambda: ZERO)
    for o in orders:
        if o["fuel_pct_billed"] > 0:
            agg[(o["fuel_pct_billed"], vat_kind(cl, LANE[o["lane"]], cur), o["load_date"].month)] += o["freight_billed"]
    for (pct, vk, m), base in sorted(agg.items()):
        lines.append(dict(kind="dopłata paliwowa", order="", qty=1, unit_net=(base * pct / 100).quantize(Q2, ROUND_HALF_UP),
                          net=(base * pct / 100).quantize(Q2, ROUND_HALF_UP), vat=vk, service_date=None,
                          fuel_pct=pct, fuel_base=base, fuel_month=m))
    for x in extra_lines or []:
        lines.append(x)
    net = sum((l["net"] for l in lines), ZERO)
    vat = ZERO
    for l in lines:
        if l["vat"] == "23":
            l["vat_amt"] = (l["net"] * Decimal("0.23")).quantize(Q2, ROUND_HALF_UP)
        else:
            l["vat_amt"] = ZERO
    # VAT computed on the sum per rate (as on the invoice)
    base23 = sum((l["net"] for l in lines if l["vat"] == "23"), ZERO)
    vat = (base23 * Decimal("0.23")).quantize(Q2, ROUND_HALF_UP)
    rate_d, table, rate = (None, "", Decimal("1"))
    vat_pln = vat
    if cur == "EUR":
        rate_d, table, rate = nbp_before(issue)
        vat_pln = (vat * rate).quantize(Q2, ROUND_HALF_UP)
    if c["term_basis"] == "documents":
        docs_recv = add_bd(issue, R("docs", no).randint(6, 11))
        orig = [o["cmr_orig_received"] for o in orders if o.get("cmr_orig_received")]
        if orig and max(orig) > issue:   # invoiced on the carrier's photo: the original CMR follows once it is here
            docs_recv = max(docs_recv, add_bd(max(orig), R("docsorig", no).randint(5, 8)))
        due = docs_recv + TD(days=c["pay_days"])
    else:
        docs_recv = None
        due = issue + TD(days=c["pay_days"])
    name = c["ksef_name"]
    if cl == "K04" and issue >= DETALIX_RENAME:
        name = DETALIX_NEW_KSEF
    inv = dict(id=no, kind=kind, client=cl, buyer_name=name, issue=issue, period=period_label, currency=cur,
               net=net, vat=vat, gross=net + vat, nbp_date=rate_d, nbp_table=table, nbp_rate=rate if cur == "EUR" else "",
               net_pln=(net * rate).quantize(Q2, ROUND_HALF_UP) if cur == "EUR" else net, vat_pln=vat_pln,
               due=due, docs_received=docs_recv, orders=[o["id"] for o in orders], corrects="", note=note,
               dup_of=dup_of, ksef_no="", ksef_date=None, in_optima=True, optima_vat_pln=vat_pln)
    INV.append(inv)
    for i, l in enumerate(lines, 1):
        l.update(invoice=no, line=i)
        INVL.append(l)
    return inv


def half_periods():
    out = []
    for y, m in MONTHS:
        out.append((D(y, m, 1), D(y, m, 15), f"{y}-{m:02d}-H1"))
        out.append((D(y, m, 16), month_end(y, m), f"{y}-{m:02d}-H2"))
    return out


inv_orders = defaultdict(list)
for o in completed:
    if o["id"] in NOT_INVOICED:
        continue
    inv_orders[o["client"]].append(o)

for cl, lst in inv_orders.items():
    c = CUSTOMERS[cl]
    lst.sort(key=lambda o: (o["delivered"], o["id"]))
    if c["invoicing"] in ("half_month", "month"):
        periods = half_periods() if c["invoicing"] == "half_month" else \
            [(D(y, m, 1), month_end(y, m), f"{y}-{m:02d}") for y, m in MONTHS]
        for a, b, label in periods:
            sel = [o for o in lst if a <= o["delivered"] <= b]
            for cur in ("PLN", "EUR"):
                s2 = [o for o in sel if o["currency"] == cur]
                if s2:
                    make_invoice(cl, nbd(b + TD(days=1)), s2, cur, label)
    else:
        for o in lst:
            # invoice when the documents are back (CMR) or the next business day (ePOD)
            if o["pod_received"] is None:
                continue
            issue = add_bd(o["pod_received"], R("issue", o["id"]).choice([0, 1, 1, 2]))
            if issue > EXPORT:
                continue
            make_invoice(cl, issue, [o], o["currency"], o["id"])

# storage invoices for Electra-Dom (monthly, depot)
STORAGE = []
for y, m in MONTHS:
    r = R("storage", y, m)
    pal = r.randint(1450, 1980)
    inn, outn = r.randint(380, 620), r.randint(360, 640)
    lines = [dict(kind="składowanie", order="", qty=pal, unit_net=Decimal("28.00"), net=(Decimal("28.00") * pal).quantize(Q2),
                  vat="23", service_date=month_end(y, m), text=f"Składowanie towaru – średni stan {pal} palet – {m:02d}/{y}"),
             dict(kind="przyjęcie", order="", qty=inn, unit_net=Decimal("8.50"), net=(Decimal("8.50") * inn).quantize(Q2),
                  vat="23", service_date=month_end(y, m), text=f"Przyjęcie palet na magazyn – {m:02d}/{y}"),
             dict(kind="wydanie", order="", qty=outn, unit_net=Decimal("8.50"), net=(Decimal("8.50") * outn).quantize(Q2),
                  vat="23", service_date=month_end(y, m), text=f"Wydanie palet z magazynu – {m:02d}/{y}")]
    STORAGE.append(dict(month=f"{y}-{m:02d}", avg_pallets=pal, in_=inn, out=outn))
    make_invoice("K06", nbd(month_end(y, m) + TD(days=1)), [], "PLN", f"{y}-{m:02d} magazyn", extra_lines=lines)

# T12: one Baltic Bridge EUR invoice with 23% VAT converted at the rate of the issue day (not the day before)
k10_23 = [i for i in INV if i["client"] == "K10" and i["vat"] > 0 and i["issue"] in NBP and i["issue"] < P_END - TD(days=30)]
T12 = pick([i["id"] for i in k10_23], 1, "T12")[0]
T12_INV = next(i for i in INV if i["id"] == T12)
_d, _t, _rate = nbp_on(T12_INV["issue"])
T12_INV.update(nbp_date=_d, nbp_table=_t, nbp_rate=_rate, vat_pln=(T12_INV["vat"] * _rate).quantize(Q2, ROUND_HALF_UP),
               net_pln=(T12_INV["net"] * _rate).quantize(Q2, ROUND_HALF_UP), optima_vat_pln=(T12_INV["vat"] * _rate).quantize(Q2, ROUND_HALF_UP))
_rd, _rt, _rr = nbp_before(T12_INV["issue"])
T12_CORRECT = dict(date=_rd, table=_rt, rate=_rr, vat_pln=(T12_INV["vat"] * _rr).quantize(Q2, ROUND_HALF_UP))
TRAPS.append(("T12", "Factura EUR con IVA 23% convertido al tipo NBP del día de emisión (debe ser el día hábil anterior)", [T12], ""))

# T08: duplicate invoice: an Electra-Dom order invoiced in the collective FV and again on its own
k06_sep = [i for i in INV if i["client"] == "K06" and i["period"] == "2026-09-H1" and i["currency"] == "PLN"]
DUP_SRC = k06_sep[0]
dup_order = ORD_BY[sorted(DUP_SRC["orders"])[3]]
DUP_INV = make_invoice("K06", D(2026, 9, 10), [dup_order], "PLN", dup_order["id"], dup_of=DUP_SRC["id"],
                       note="wystawiona na prośbę klienta (osobna faktura na zlecenie)")
TRAPS.append(("T08", "Factura duplicada: misma orden en dos números KSeF", [DUP_SRC["id"], DUP_INV["id"], dup_order["id"]], ""))
INV.sort(key=lambda i: (i["issue"], i["id"]))

# ---------------------------------------------------------------- claims (reklamacje)
CLAIMS = []
cl_seq = [0]


def claim(o, kind, amount, cur, status, settle, opened, closed, note, cmr_remark=None):
    cl_seq[0] += 1
    cid = f"REK/{cl_seq[0]:03d}/2026"
    if cmr_remark:
        o["remarks_cmr"] = cmr_remark
    CLAIMS.append(dict(id=cid, order=o["id"], client=o["client"], kind=kind, amount=amount, currency=cur,
                       opened=opened, status=status, settlement=settle, closed=closed, note=note, credit_note=""))
    return CLAIMS[-1]


rc = R("claims")
pool = [o for o in completed if o["kurs"] and o["delivered"] < P_END - TD(days=10) and o not in T01 + T02 + T03
        and o["id"] not in (T10_O["id"], T10B_O["id"])]
pool.sort(key=lambda o: o["id"])
C_T10 = claim(T10_O, "brak towaru (1 paleta)", None, "PLN", "uznana", "korekta faktury", add_bd(T10_O["delivered"], 2),
              None, "Brak 1 palety stwierdzony przy rozładunku, adnotacja w CMR (pole 24). Wartość palety wg faktury handlowej.")
C_T10B = claim(T10B_O, "uszkodzenie (2 Gitterboxy)", None, "EUR", "uznana", "korekta faktury (nieujęta w Optimie)",
               add_bd(T10B_O["delivered"], 3), None, "Uszkodzenie 2 skrzyń, adnotacja w CMR. Uznana w kwocie 1 240,00 EUR.")
kinds = [("uszkodzenie", "PLN"), ("uszkodzenie", "EUR"), ("opóźnienie dostawy", "EUR"), ("brak towaru", "PLN"),
         ("temperatura", "PLN"), ("uszkodzenie", "PLN"), ("opóźnienie dostawy", "PLN")]
for i in range(22):
    o = pool[rc.randrange(len(pool))]
    if any(c["order"] == o["id"] for c in CLAIMS):
        continue
    kind, _ = kinds[i % len(kinds)]
    if kind == "temperatura" and o["client"] not in REEFER:
        kind = "uszkodzenie"
    cur = o["currency"]
    amt = Decimal(str(rc.choice([380, 520, 760, 940, 1250, 1680, 2400, 3150, 4800]))) if cur == "PLN" else \
        Decimal(str(rc.choice([150, 250, 320, 480, 650, 900])))
    st = rc.choices(["uznana – ubezpieczyciel OCP", "odrzucona", "w toku", "uznana – nota obciążeniowa"],
                    weights=[4, 4, 3, 2])[0]
    opened = add_bd(o["delivered"], rc.randint(1, 6))
    closed = None if st == "w toku" else add_bd(opened, rc.randint(8, 35))
    if closed and closed > P_END:
        closed, st = None, "w toku"
    remark = {"uszkodzenie": "Uszkodzona folia, 1 paleta przewrócona" if cur == "PLN" else "Palette beschädigt / damaged pallet",
              "brak towaru": "Brak 2 kartonów na palecie nr 14", "temperatura": "Temp. przy rozładunku +8,4 °C",
              "opóźnienie dostawy": None}[kind]
    if remark and o["pod_type"] != "CMR":
        remark = None
    claim(o, kind, amt, cur, st, {"uznana – ubezpieczyciel OCP": "szkoda zgłoszona do ubezpieczyciela OCP",
                                   "odrzucona": "", "w toku": "",
                                   "uznana – nota obciążeniowa": "nota obciążeniowa klienta potrącona z płatności"}[st],
          opened, closed, "", remark)
# T11: Hausmann deducts a delay penalty via a debit note (Belastungsanzeige) from a payment
k02 = sorted([o for o in pool if o["client"] == "K02" and D(2026, 8, 1) <= o["delivered"] <= D(2026, 9, 15)], key=lambda o: o["id"])
T11_O = k02[2]
C_T11 = claim(T11_O, "opóźnienie dostawy", Decimal("250.00"), "EUR", "nota obciążeniowa", "potrącona z płatności (nota "
              "obciążeniowa klienta)", add_bd(T11_O["delivered"], 4), add_bd(T11_O["delivered"], 4),
              "Belastungsanzeige BA-2026-0871: Lieferverzug 6 Std., Vertragsstrafe 250,00 EUR")
CLAIMS.sort(key=lambda c: c["id"])

# credit notes (korekty)
CORR = []


def find_inv(order_id, kind="FV"):
    for i in INV:
        if order_id in i["orders"] and i["kind"] == kind and not i["dup_of"]:
            return i
    return None


def credit(src, issue, amount_net, reason, order=None, in_optima=True, vat_kind_=None):
    cl = src["client"]
    cur = src["currency"]
    vk = vat_kind_ or ("23" if src["vat"] > 0 else ("np II" if CUSTOMERS[cl]["country"] != "PL" else "0 KR"))
    line = dict(kind="korekta", order=order or "", qty=1, unit_net=-amount_net, net=-amount_net, vat=vk,
                service_date=None, text=reason)
    no = inv_number("FK", issue, cur)
    vat = (-amount_net * Decimal("0.23")).quantize(Q2, ROUND_HALF_UP) if vk == "23" else ZERO
    rate_d, table, rate = (None, "", "")
    vat_pln = vat
    if cur == "EUR":
        rate_d, table, rate = src["nbp_date"], src["nbp_table"], src["nbp_rate"]
        vat_pln = (vat * rate).quantize(Q2, ROUND_HALF_UP)
    name = src["buyer_name"]
    if cl == "K04" and issue >= DETALIX_RENAME:
        name = DETALIX_NEW_KSEF
    inv = dict(id=no, kind="FK", client=cl, buyer_name=name, issue=issue, period=src["period"], currency=cur,
               net=-amount_net, vat=vat, gross=-amount_net + vat, nbp_date=rate_d, nbp_table=table, nbp_rate=rate,
               net_pln=(-amount_net * rate).quantize(Q2, ROUND_HALF_UP) if cur == "EUR" else -amount_net,
               vat_pln=vat_pln, due=src["due"], docs_received=None, orders=[order] if order else [],
               corrects=src["id"], note=reason, dup_of="", ksef_no="", ksef_date=None, in_optima=in_optima,
               optima_vat_pln=vat_pln)
    line.update(invoice=no, line=1, vat_amt=vat)
    INV.append(inv)
    INVL.append(line)
    CORR.append(inv)
    return inv


s10 = find_inv(T10_O["id"])
val_pallet = Decimal("1860.00") if T10_O["currency"] == "PLN" else Decimal("438.00")
C_T10["amount"] = val_pallet
C_T10["currency"] = T10_O["currency"]
fk1 = credit(s10, add_bd(C_T10["opened"], 9), val_pallet,
             f"Korekta – uznana reklamacja {C_T10['id']} (brak 1 palety, zlec. {T10_O['id']})", T10_O["id"])
C_T10["credit_note"] = fk1["id"]
C_T10["closed"] = fk1["issue"]
s10b = find_inv(T10B_O["id"])
C_T10B["amount"] = Decimal("1240.00")
fk2 = credit(s10b, add_bd(C_T10B["opened"], 12), Decimal("1240.00"),
             f"Korekta – uznana reklamacja {C_T10B['id']} (uszkodzenie 2 skrzyń, zlec. {T10B_O['id']})", T10B_O["id"],
             in_optima=False)
C_T10B["credit_note"] = fk2["id"]
C_T10B["closed"] = fk2["issue"]
TRAPS.append(("T10", "CMR con pallets distintos de la orden → reclamación → nota de crédito",
              [T10_O["id"], C_T10["id"], fk1["id"]], ""))
TRAPS.append(("T09", "Corrección emitida en KSeF y no registrada en Optima", [fk2["id"], s10b["id"], T10B_O["id"]], ""))
# T19B: spot client disputes the price agreed by email -> credit note
s19b = find_inv(T19B["id"])
if s19b:
    fk3 = credit(s19b, add_bd(s19b["issue"], 12), Decimal("200.00"),
                 f"Korekta ceny frachtu zgodnie z ustaleniem mailowym (zlec. {T19B['id']})", T19B["id"])
TRAPS.append(("T19", "Precio pactado por e-mail distinto del TMS y la factura", [T19["id"], T19B["id"]], T19_NOTE))
# K07 rate error noticed and corrected? No: still open at the export (trap T07)
TRAPS.append(("T07", "Tarifas 2025 facturadas después de que el aneks fijó el cennik 2026 (Napoje Jantar, jul-ago)",
              sorted({i["id"] for i in INV if i["client"] == "K07" and i["kind"] == "FV" and i["period"][:7] in ("2026-07", "2026-08")}), ""))
TRAPS.append(("T06", "Recargo de combustible de octubre calculado con el índice de agosto (debe ser septiembre)",
              sorted({i["id"] for i in INV if i["client"] == "K06" and i["kind"] == "FV"
                      and any(ORD_BY[x]["load_date"].month == 10 for x in i["orders"])}), ""))
INV.sort(key=lambda i: (i["issue"], i["id"]))

# ---------------------------------------------------------------- KSeF numbers and sessions (UPO)
def crc8(s):
    c = 0
    for b in s.encode():
        c ^= b
        for _ in range(8):
            c = ((c << 1) ^ 0x07) & 0xFF if c & 0x80 else (c << 1) & 0xFF
    return f"{c:02X}"


def ksef_no(nip_, d, key):
    hexpart = R("ksefhex", key).getrandbits(48)
    base = f"{nip_}-{d.strftime('%Y%m%d')}-{hexpart:012X}"
    return base + "-" + crc8(base)


SESSIONS = []
by_day = defaultdict(list)
for i in INV:
    # invoices are sent in a batch session at 18:00-20:00 on the issue day; accepted the same evening
    by_day[i["issue"]].append(i)
for d in sorted(by_day):
    lst = by_day[d]
    r = R("session", d)
    sid = f"{d.strftime('%Y%m%d')}-SB-{r.getrandbits(40):010X}-{r.getrandbits(8):02X}"
    t0 = DT.combine(d, DT.min.time()) + timedelta(hours=18, minutes=r.randint(2, 50))
    for j, i in enumerate(lst):
        i["ksef_no"] = ksef_no(CO_NIP, d, i["id"])
        i["ksef_date"] = d
        i["ksef_ts"] = t0 + timedelta(seconds=40 + 7 * j)
        i["session"] = sid
    SESSIONS.append(dict(id=sid, date=d, opened=t0, closed=t0 + timedelta(seconds=60 + 7 * len(lst)),
                         invoices=[i["id"] for i in lst]))
INV_BY = {i["id"]: i for i in INV}

# ---------------------------------------------------------------- payments received
PAY = []
BEHAV = {"K01": (2, 3), "K02": (0, 2), "K03": (1, 2), "K04": (9, 6), "K05": (-1, 2), "K06": (4, 4), "K07": (3, 3),
         "K08": (14, 8), "K09": (6, 4), "K10": (2, 2), "K11": (26, 10), "K12": (11, 6)}
pay_seq = defaultdict(int)


def pay(cl, d, amount, cur, invs, ref, note=""):
    pay_seq[d.year * 100 + d.month] += 1
    PAY.append(dict(id=f"WB/{d.year}/{d.month:02d}/{pay_seq[d.year * 100 + d.month]:04d}", client=cl, date=d,
                    amount=amount, currency=cur, invoices=invs, title=ref, note=note,
                    account="EUR" if cur == "EUR" else "PLN"))


# corrections reduce what the client pays on the corrected invoice (they pay net of the FK if it arrived before)
fk_by_src = defaultdict(list)
for i in INV:
    if i["kind"] == "FK":
        fk_by_src[i["corrects"]].append(i)
for i in INV:
    if i["kind"] != "FV":
        continue
    cl = i["client"]
    c = CUSTOMERS[cl]
    r = R("pay", i["id"])
    if c["kind"] == "spot":
        mu, sd = 3, 5
    else:
        mu, sd = BEHAV[cl]
    delay = int(round(r.gauss(mu, sd)))
    d = i["due"] + TD(days=delay)
    while d.weekday() >= 5 or d in HOL_PL:
        d += TD(days=1)
    if i["dup_of"]:
        continue  # the client pays the collective invoice only
    if cl in ("S06", "S04") and i["issue"] >= D(2026, 8, 1):
        continue  # Papiernia Noteć and Plastimet stop paying from August (payment problems, reminders only)
    amount = i["gross"]
    note = ""
    for fk in fk_by_src.get(i["id"], []):
        if fk["issue"] <= d:
            amount += fk["gross"]
            note = f"po korekcie {fk['id']}"
    if i["id"] == find_inv(T11_O["id"])["id"]:
        amount -= Decimal("250.00")
        note = "potrącenie wg noty obciążeniowej BA-2026-0871"
    if d > P_END:
        continue
    title = {"pl": f"Faktura {i['id']}", "de": f"RE {i['id']}", "en": f"INV {i['id']}"}[c["lang"]]
    pay(cl, d, amount, i["currency"], [i["id"]], title, note)
# a correction issued after the payment of the original is refunded or netted: K04 credit for damage is netted on
# the next payment (client deducts it); see fk2 handling: they deduct fk2 from a later invoice
for p in PAY:
    pass
PAY.sort(key=lambda p: (p["date"], p["id"]))

# ---------------------------------------------------------------- purchases
PUR = []
PURL = []
pur_seq = defaultdict(int)


def purchase(sup, issue, lines, cur="PLN", number=None, orders=None, due_days=None, note="", due_from=None):
    s = SUPPLIERS[sup]
    pur_seq[sup] += 1
    r = R("purno", sup, issue, pur_seq[sup])
    fmt = {"D01": f"PN/{issue.year}/{issue.month:02d}/{r.randint(10000, 99999)}",
           "D02": f"EMS/{issue.strftime('%y%m')}/{r.randint(1000, 9999)}",
           "D03": f"LW/{issue.year}/{r.randint(100000, 999999)}", "D04": f"PTL-{issue.year}-{r.randint(10000, 99999)}",
           "D05": f"FS {r.randint(1000, 4999)}/{issue.month:02d}/{issue.year % 100}",
           "D06": f"FV/OP/{r.randint(1000, 9999)}/{issue.year}"}.get(sup, f"FV/{pur_seq[sup]:03d}/{issue.month:02d}/{issue.year}")
    no = number or fmt
    net = sum((l["net"] for l in lines), ZERO)
    vat = sum(((l["net"] * Decimal(l["vat"]) / 100).quantize(Q2, ROUND_HALF_UP) for l in lines if l["vat"].isdigit()), ZERO)
    due = (due_from or issue) + TD(days=due_days if due_days is not None else s["pay_days"])
    pid = f"ZAK-{len(PUR) + 1:04d}"
    PUR.append(dict(id=pid, supplier=sup, number=no, issue=issue, net=net, vat=vat, gross=net + vat, currency=cur,
                    due=due, orders=orders or [], note=note, ksef_no=ksef_no(s["nip"], issue, no),
                    category=s["kind"]))
    for k, l in enumerate(lines, 1):
        l.update(purchase=pid, line=k)
        PURL.append(l)
    return PUR[-1]


# subcontractors
sub_k = defaultdict(list)
for k in KURSY:
    if not k["own"] and all(ORD_BY[x]["completed"] for x in k["orders"]):
        sub_k[k["subcontractor"]].append(k)
SUB_COST = {}
for sup, lst in sub_k.items():
    for k in lst:
        r = R("subprice", k["id"])
        f = sum((ORD_BY[x]["freight_billed"] for x in k["orders"]), ZERO)
        cur = ORD_BY[k["orders"][0]]["currency"]
        cost = (f * Decimal(str(round(r.uniform(0.80, 0.88), 3)))).quantize(Decimal("1"))
        SUB_COST[k["id"]] = (cost.quantize(Q2), cur)
    if SUPPLIERS[sup]["invoicing"] == "order":
        for k in lst:
            issue = k["sub_issue"]
            if issue > EXPORT:
                continue
            cost, cur = SUB_COST[k["id"]]
            ln = LANE[k["lane"]]
            vk = "23" if not ln["intl"] else "0"
            purchase(sup, issue, [dict(text=f"Usługa transportowa {ln['origin_city']} – {ln['dest_city']}, zlecenie "
                                        f"{k['id'].replace('KR', 'PZ')}", net=cost, vat=vk, currency=cur,
                                   kurs=k["id"])], cur=cur, orders=k["orders"], due_days=45, due_from=k["cmr_orig"])
    else:
        for y, m in MONTHS:
            sel = [k for k in lst if max(ORD_BY[x]["depart_unload"].date() for x in k["orders"]).month == m]
            for cur in ("PLN", "EUR"):
                s2 = [k for k in sel if SUB_COST[k["id"]][1] == cur]
                if not s2:
                    continue
                lines = []
                for k in s2:
                    ln = LANE[k["lane"]]
                    lines.append(dict(text=f"Transport {ln['origin_city']} – {ln['dest_city']}, zlec. "
                                           f"{k['id'].replace('KR', 'PZ')}", net=SUB_COST[k["id"]][0],
                                      vat="23" if not ln["intl"] else "0", currency=cur, kurs=k["id"]))
                purchase(sup, nbd(month_end(y, m) + TD(days=1)), lines, cur=cur,
                         orders=[x for k in s2 for x in k["orders"]], due_days=45, due_from=s2[0]["cmr_orig"])
# T13: a subcontractor invoices a trip our own truck made (GPS shows our tractor)
own_intl = [k for k in KURSY if k["own"] and LANE[k["lane"]]["intl"] and D(2026, 9, 1) <= k["load_date"] <= D(2026, 10, 15)
            and k["id"] not in T17]
T13_K = pick(own_intl, 1, "T13")[0]
_ln = LANE[T13_K["lane"]]
T13_COST = (sum((ORD_BY[x]["freight_billed"] for x in T13_K["orders"]), ZERO) * Decimal("0.84")).quantize(Decimal("1")).quantize(Q2)
T13_P = purchase("P02", add_bd(max(ORD_BY[x]["depart_unload"].date() for x in T13_K["orders"]), 4),
                 [dict(text=f"Usługa transportowa {_ln['origin_city']} – {_ln['dest_city']}, zlecenie "
                            f"{T13_K['id'].replace('KR', 'PZ')}", net=T13_COST, vat="0",
                       currency=ORD_BY[T13_K["orders"][0]]["currency"], kurs=T13_K["id"])],
                 cur=ORD_BY[T13_K["orders"][0]]["currency"], orders=T13_K["orders"], due_days=45)
TRAPS.append(("T13", "Subcontratista factura un viaje que hizo un camión propio (GPS)", [T13_P["id"], T13_K["id"]], ""))

# fuel: monthly totals by vehicle -> fuel card invoices (semi-monthly), PL lines 23%, foreign lines np I
# T14: card used in Poland while the truck's GPS is abroad
own_abroad = [s for s in STOPS if s["kind"] == "Odpoczynek dobowy" and s["country"] in ("DE", "FR", "IT")
              and D(2026, 8, 1) <= s["start"].date() <= D(2026, 10, 31)]
T14 = []
for s in pick([f"{s['vehicle']}|{s['start'].isoformat()}" for s in own_abroad], 2, "T14"):
    vid, ts = s.split("|")
    t = DT.fromisoformat(ts) + timedelta(hours=3, minutes=17)
    v = VEH_BY[vid]
    FUEL.append(dict(vehicle=vid, card=v["card"], ts=t, country="PL", station="Stacja Wielkopolanka Komorniki",
                     product="ON", litres=Decimal("412.60") if not T14 else Decimal("388.04"),
                     odometer=int(vstate[vid]["odo"] * 0 + 0), flag="T14"))
    T14.append(f"{vid} {t.strftime('%Y-%m-%d %H:%M')}")
TRAPS.append(("T14", "Tarjeta de combustible usada en Polonia mientras el GPS ubica al camión en el extranjero", T14, ""))
FUEL.sort(key=lambda f: (f["ts"], f["vehicle"], f["product"]))
for i, f in enumerate(FUEL, 1):
    f["id"] = f"TX{i:06d}"
    m = f["ts"].month
    if f["country"] == "PL":
        unit_net = (PRICE_DIESEL["PL"][m] if f["product"] == "ON" else Decimal("2.45"))
        f["currency"] = "PLN"
    else:
        unit_net = EUR_DIESEL[f["country"]] + Decimal(str(round(R("fuelp", f["id"]).uniform(-0.04, 0.05), 3))) \
            if f["product"] == "ON" else Decimal("0.78")
        f["currency"] = "EUR"
    unit_net = unit_net.quantize(Decimal("0.001"))
    f["unit_net"] = unit_net
    f["vat_rate"] = VAT_FOREIGN[f["country"]]
    f["net"] = (f["litres"] * unit_net).quantize(Q2, ROUND_HALF_UP)
    f["vat"] = (f["net"] * Decimal(f["vat_rate"]) / 100).quantize(Q2, ROUND_HALF_UP)
    f["gross"] = f["net"] + f["vat"]
    if f["odometer"] == 0:
        f["odometer"] = ""
for y, m in MONTHS:
    for a, b in ((1, 15), (16, month_end(y, m).day)):
        sel = [f for f in FUEL if f["ts"].year == y and f["ts"].month == m and a <= f["ts"].day <= b]
        issue = nbd(D(y, m, b) + TD(days=1))
        pl_on = sum((f["net"] for f in sel if f["currency"] == "PLN" and f["product"] == "ON"), ZERO)
        pl_ab = sum((f["net"] for f in sel if f["currency"] == "PLN" and f["product"] == "AdBlue"), ZERO)
        _d, _t, rate = nbp_before(issue)
        fx_on = sum((f["net"] for f in sel if f["currency"] == "EUR" and f["product"] == "ON"), ZERO)
        fx_ab = sum((f["net"] for f in sel if f["currency"] == "EUR" and f["product"] == "AdBlue"), ZERO)
        lines = [dict(text=f"Olej napędowy – transakcje kartami flotowymi w Polsce {a:02d}–{b:02d}.{m:02d}.{y}", net=pl_on, vat="23",
                      currency="PLN"),
                 dict(text=f"AdBlue – transakcje w Polsce {a:02d}–{b:02d}.{m:02d}.{y}", net=pl_ab, vat="23", currency="PLN"),
                 dict(text=f"Olej napędowy – transakcje zagraniczne (przeliczone po kursie NBP {rate} EUR/PLN)",
                      net=(fx_on * rate).quantize(Q2, ROUND_HALF_UP), vat="np", currency="PLN", eur=fx_on),
                 dict(text="AdBlue – transakcje zagraniczne", net=(fx_ab * rate).quantize(Q2, ROUND_HALF_UP), vat="np",
                      currency="PLN", eur=fx_ab),
                 dict(text="Opłata za obsługę kart flotowych (104 karty)", net=Decimal("416.00"), vat="23", currency="PLN")]
        purchase("D01", issue, [l for l in lines if l["net"] != 0], note=f"zestawienie transakcji {a:02d}-{b:02d}.{m:02d}.{y}")
# tolls
TOLLS.sort(key=lambda t: (t["date"], t["vehicle"], t["country"]))
for y, m in MONTHS:
    sel = [t for t in TOLLS if t["date"].year == y and t["date"].month == m and t["country"] != "PL"]
    issue = nbd(month_end(y, m) + TD(days=1))
    _d, _t, rate = nbp_before(issue)
    lines = []
    for cc in ("DE", "NL", "BE", "FR", "IT", "CZ", "SK", "AT"):
        amt = sum((t["amount"] for t in sel if t["country"] == cc), ZERO)
        if amt:
            lines.append(dict(text=f"Opłaty drogowe {TOLL_RATE[cc][3]} ({cc}) {m:02d}/{y} – {amt} EUR wg kursu NBP {rate}",
                              net=(amt * rate).quantize(Q2, ROUND_HALF_UP), vat="np", currency="PLN", eur=amt))
    lines.append(dict(text=f"Prowizja za obsługę opłat drogowych {m:02d}/{y}", net=Decimal("1240.00"), vat="23", currency="PLN"))
    purchase("D02", issue, lines, note="zestawienie przejazdów w załączniku (CSV)")
# leasing, service and fixed monthly costs
for y, m in MONTHS:
    for sup, lessor in (("D03", LESSORS[0]), ("D04", LESSORS[1])):
        vs = [v for v in VEH if v["lessor"] == lessor]
        purchase(sup, D(y, m, 1) if bd(D(y, m, 1)) else nbd(D(y, m, 1)),
                 [dict(text=f"Rata leasingowa nr {(y - 2023) * 12 + m} – {v['make']} {v['model']} {v['plate']} (VIN {v['vin']})",
                       net=v["lease_pln"], vat="23", currency="PLN") for v in vs])
    r = R("service", y, m)
    for k in range(r.randint(4, 7)):
        v = VEH[r.randrange(len(VEH))]
        d = nbd(D(y, m, r.randint(1, 27)))
        work = r.choice([("Przegląd okresowy, wymiana oleju i filtrów", 2400, 3900), ("Naprawa układu hamulcowego", 3100, 7800),
                         ("Wymiana sprzęgła", 9200, 14800), ("Naprawa klimatyzacji", 1450, 3200),
                         ("Diagnostyka i naprawa układu AdBlue (SCR)", 2800, 6900), ("Wymiana akumulatorów", 1800, 2600)])
        purchase("D05", d, [dict(text=f"{work[0]} – {v['plate']} ({v['make']}), przebieg wg zlecenia warsztatowego",
                                 net=Decimal(str(r.randint(work[1], work[2]))).quantize(Q2), vat="23", currency="PLN")])
    for k in range(r.randint(1, 3)):
        v = VEH[r.randrange(len(VEH))]
        n = r.choice([2, 4, 6])
        purchase("D06", nbd(D(y, m, r.randint(1, 27))),
                 [dict(text=f"Opony 315/70 R22.5 – {n} szt. z montażem i wyważeniem – {v['plate']}",
                       net=Decimal(str(n * r.randint(1680, 2150))).quantize(Q2), vat="23", currency="PLN")])
    fixed = [("D07", f"Abonament telematyczny Lokator GPS – 104 urządzenia + 16 sond temp. – {m:02d}/{y}", Decimal("8320.00")),
             ("D08", f"Abonament KursPlan TMS – 18 licencji + moduł ePOD (210 kierowców) – {m:02d}/{y}", Decimal("6740.00")),
             ("D09", f"Usługi telekomunikacyjne – 236 kart SIM – {m:02d}/{y}", Decimal("5130.00") + Decimal(r.randint(-180, 260))),
             ("D10", f"Energia elektryczna – baza Tarnowo Podgórne – {m:02d}/{y}", Decimal(str(r.randint(14800, 21900)))),
             ("D11", f"Ochrona fizyczna i monitoring bazy – {m:02d}/{y}", Decimal("11400.00")),
             ("D12", f"Mycie zestawów ciężarowych – {r.randint(140, 190)} usług – {m:02d}/{y}", Decimal(str(r.randint(15200, 20400)))),
             ("D13", f"Obsługa informatyczna, Comarch ERP Optima – opieka serwisowa – {m:02d}/{y}", Decimal("3850.00"))]
    for sup, txt, amt in fixed:
        issue = nbd(month_end(y, m) + TD(days=1)) if sup in ("D07", "D09", "D10", "D11", "D12") else nbd(D(y, m, 1))
        purchase(sup, issue, [dict(text=txt, net=Decimal(amt).quantize(Q2), vat="23", currency="PLN")])
PUR.sort(key=lambda p: (p["issue"], p["id"]))

# payments to suppliers
PAYOUT = []
for p in PUR:
    r = R("payout", p["id"])
    d = p["due"] - TD(days=r.choice([0, 0, 0, 1, 2]))
    while d.weekday() >= 5 or d in HOL_PL:
        d -= TD(days=1)
    if p["id"] == T13_P["id"]:
        continue  # still unpaid: the trap is still open
    if d > P_END:
        continue
    PAYOUT.append(dict(id=f"WP/{d.year}/{d.month:02d}/{len(PAYOUT) + 1:04d}", supplier=p["supplier"], date=d,
                       amount=p["gross"], currency=p["currency"], purchase=p["id"], title=f"Zapłata za {p['number']}"))

# ---------------------------------------------------------------- opening balances (31.05.2026)
OPEN_AR = []
for cl in CONTRACT_CLIENTS + [s[0] for s in SPOT[:4]]:
    c = CUSTOMERS[cl]
    r = R("openar", cl)
    nmonths = 2 if c["pay_days"] >= 45 else 1
    cur = "EUR" if (c["country"] != "PL" or cl in EUR_DOMESTIC) else "PLN"
    for k in range(nmonths * (2 if c["invoicing"] == "half_month" else 1)):
        issue = D(2026, 5, 18) - TD(days=16 * k + r.randint(0, 3))
        while not bd(issue):
            issue -= TD(days=1)
        amt = Decimal(str(round(RATE.get(cl, 0.4) * r.uniform(9, 13) * (1700 if cur == "EUR" else 6200) / (2 if c["invoicing"] == "half_month" else 1), -1))).quantize(Q2)
        if cur == "PLN" and c["country"] == "PL":
            amt = (amt * Decimal("1.23")).quantize(Q2)
        no = f"{'FVE' if cur == 'EUR' else 'FV'}/{r.randint(12, 78) if cur == 'PLN' else r.randint(12, 70):0{3 if cur == 'EUR' else 4}d}/{issue.month:02d}/{issue.year}"
        due = issue + TD(days=c["pay_days"] + (9 if c["term_basis"] == "documents" else 0))
        rr = R("openpay", no)
        mu, sd = BEHAV.get(cl, (3, 4))
        pd_ = due + TD(days=int(round(rr.gauss(mu, sd))))
        while pd_.weekday() >= 5 or pd_ in HOL_PL:
            pd_ += TD(days=1)
        if pd_ < P_START:
            pd_ = nbd(P_START + TD(days=rr.randint(0, 6)))
        OPEN_AR.append(dict(invoice=no, client=cl, issue=issue, due=due, currency=cur, gross=amt, paid_on=pd_))
OPEN_AR.sort(key=lambda x: (x["issue"], x["client"]))
_oseq = {}
for x in OPEN_AR:
    k_ = (x["currency"], x["issue"].month)
    _oseq[k_] = _oseq.get(k_, R("oseq", *k_).randint(5, 30)) + R("ostep", x["client"], x["issue"]).randint(1, 4)
    x["invoice"] = (f"FVE/{_oseq[k_]:03d}" if x["currency"] == "EUR" else f"FV/{_oseq[k_]:04d}") + f"/{x['issue'].month:02d}/{x['issue'].year}"
    if x["paid_on"] <= P_END:
        lang = CUSTOMERS[x["client"]]["lang"]
        title = {"pl": f"Faktura {x['invoice']}", "de": f"RE {x['invoice']}", "en": f"INV {x['invoice']}"}[lang]
        pay(x["client"], x["paid_on"], x["gross"], x["currency"], [x["invoice"]], title, "saldo otwarcia")
PAY.sort(key=lambda p: (p["date"], p["id"]))
# renumber payments chronologically
seq = defaultdict(int)
for p in PAY:
    k = (p["date"].year, p["date"].month)
    seq[k] += 1
    p["id"] = f"WB/{k[0]}/{k[1]:02d}/{seq[k]:04d}"

# ---------------------------------------------------------------- trip economics (margin per customer)
fuel_price_vm = {}
for f in FUEL:
    if f["product"] != "ON" or f["flag"]:
        continue
    key = (f["vehicle"], f["ts"].month)
    rate = Decimal("1") if f["currency"] == "PLN" else nbp_on(f["ts"].date())[2]
    a = fuel_price_vm.setdefault(key, [ZERO, ZERO])
    a[0] += f["litres"]
    a[1] += f["net"] * rate
for k in KURSY:
    if not k["own"]:
        k["fuel_l"] = ZERO
        k["fuel_pln"] = ZERO
        k["toll_pln"] = ZERO
        k["sub_cost_pln"] = ZERO
        if k["id"] in SUB_COST:
            cost, cur = SUB_COST[k["id"]]
            k["sub_cost_pln"] = (cost * (nbp_on(k["load_date"])[2] if cur == "EUR" else 1)).quantize(Q2)
        continue
    v = VEH_BY[k["vehicle"]]
    km = k["empty_km"] + k["loaded_km"]
    k["fuel_l"] = (Decimal(km) * v["fuel_l100"] / 100).quantize(Q2)
    a = fuel_price_vm.get((v["id"], k["load_date"].month))
    pr = (a[1] / a[0]) if a and a[0] else PRICE_DIESEL["PL"][k["load_date"].month]
    k["fuel_pln"] = (k["fuel_l"] * pr).quantize(Q2, ROUND_HALF_UP)
    tl = ZERO
    for t in TOLLS:
        pass
    k["toll_pln"] = ZERO
    k["sub_cost_pln"] = ZERO
toll_by_k = defaultdict(lambda: ZERO)
for t in TOLLS:
    rate = Decimal("1") if t["currency"] == "PLN" else nbp_on(t["date"])[2]
    toll_by_k[t["kurs"]] += (t["amount"] * rate).quantize(Q2, ROUND_HALF_UP)
for k in KURSY:
    if k["own"]:
        k["toll_pln"] = toll_by_k[k["id"]]

# revenue per order in PLN (as billed, at the invoice's NBP rate)
order_rev = defaultdict(lambda: ZERO)
for l in INVL:
    i = INV_BY[l["invoice"]]
    rate = i["nbp_rate"] if i["currency"] == "EUR" else Decimal("1")
    if l["order"]:
        order_rev[l["order"]] += (l["net"] * rate).quantize(Q2, ROUND_HALF_UP)
# fuel surcharge lines are per invoice: spread on the invoice's orders by freight
for l in INVL:
    if l["kind"] == "dopłata paliwowa":
        i = INV_BY[l["invoice"]]
        rate = i["nbp_rate"] if i["currency"] == "EUR" else Decimal("1")
        os_ = [ORD_BY[x] for x in i["orders"] if ORD_BY[x]["fuel_pct_billed"] == l["fuel_pct"]
               and ORD_BY[x]["load_date"].month == l["fuel_month"]]
        tot = sum((o["freight_billed"] for o in os_), ZERO)
        for o in os_:
            order_rev[o["id"]] += (l["net"] * rate * o["freight_billed"] / tot).quantize(Q2, ROUND_HALF_UP)

# ---------------------------------------------------------------- write
def iso(x):
    if isinstance(x, DT):
        return x.strftime("%Y-%m-%d %H:%M")
    return x.isoformat() if x else ""


n = {}
os.makedirs(OUT, exist_ok=True)
write_json(OUT, "empresa.json", CO)
n["klienci"] = write_csv(OUT, "klienci.csv", list(CUSTOMERS.values()))
n["lokalizacje"] = write_csv(OUT, "lokalizacje.csv", list(SITES.values()))
n["relacje"] = write_csv(OUT, "relacje.csv", [{k: v for k, v in l.items()} for l in LANE.values()])
n["cenniki"] = write_csv(OUT, "cenniki.csv", [dict(v, valid_from=iso(v["valid_from"]), valid_to=iso(v["valid_to"]))
                                              for cl in CENNIK for v in CENNIK[cl]])
n["umowy"] = write_csv(OUT, "umowy.csv", [dict(c, signed=iso(c["signed"]), valid_from=iso(c["valid_from"]),
                                                valid_to=iso(c["valid_to"]) if c["valid_to"] else "") for c in CONTRACTS])
n["indeks_paliwowy"] = write_csv(OUT, "indeks_paliwowy.csv", [dict(month=f"{y}-{m:02d}", diesel_wholesale_pln_l=v)
                                                              for (y, m), v in sorted(FUEL_INDEX.items())])
n["kursy_nbp"] = write_csv(OUT, "kursy_nbp.csv", [dict(date=iso(d), table=t, eur_pln=r_) for d, (t, r_) in sorted(NBP.items())
                                                  if d <= EXPORT])
n["pojazdy"] = write_csv(OUT, "pojazdy.csv", [dict({k: v for k, v in x.items() if k != "drivers"},
                                                   drivers="|".join(x["drivers"])) for x in VEH])
n["naczepy"] = write_csv(OUT, "naczepy.csv", TRAILERS)
n["kierowcy"] = write_csv(OUT, "kierowcy.csv", DRIVERS)
n["dostawcy"] = write_csv(OUT, "dostawcy.csv", list(SUPPLIERS.values()))

ord_rows = []
for o in ORDERS:
    ln = LANE[o["lane"]]
    k = KURS_BY[o["kurs"]]
    ord_rows.append(dict(
        id=o["id"], client=o["client"], client_ref=o["client_ref"], received=iso(o["received"]), lane=o["lane"],
        origin=ln["origin"], dest=ln["dest"], second_drop=o["second_drop"], drops=o["drops"], intl=ln["intl"],
        km=ln["km"], goods=o["goods_pl"], pallets=o["pallets"], weight_kg=o["weight_kg"], packaging=o["packaging"],
        temp=o["temp"], load_slot=iso(o["load_slot"]), load_arrive=iso(o["load_arrive"]), load_depart=iso(o["load_depart"]),
        unload_slot=iso(o["unload_slot"]), unload_arrive=iso(o["arrive_unload"]), unload_depart=iso(o["depart_unload"]),
        onsite_load_min=o["onsite_load_min"], onsite_unload_min=o["onsite_unload_min"],
        onsite_unload2_min=o["onsite_unload2_min"], kurs=o["kurs"], own=k["own"],
        vehicle=k["vehicle"] or k["sub_plate"], tms_vehicle=k["tms_vehicle"] or k["sub_plate"],
        subcontractor=k["subcontractor"], status="zrealizowane" if o["completed"] else "w realizacji",
        delivered=iso(o["delivered"]) if o["completed"] else "", pod_type=o["pod_type"], cmr_no=o["cmr_no"],
        cmr_status=o["cmr_status"], epod_status=o["epod_status"], pod_received=iso(o["pod_received"]),
        cmr_orig_received=iso(o["cmr_orig_received"]),
        pallets_cmr=o["pallets_cmr"], weight_cmr=o["weight_cmr"], remarks_cmr=o["remarks_cmr"],
        photo_pod=o["photo_pod"], currency=o["currency"], freight_due=o["freight_due"],
        freight_billed=o["freight_billed"], fuel_pct_due=o["fuel_pct_due"], fuel_pct_billed=o["fuel_pct_billed"],
        invoiced="|".join(i["id"] for i in INV if o["id"] in i["orders"]), revenue_pln=order_rev[o["id"]],
        dispatcher=o["dispatcher"]))
n["zlecenia"] = write_csv(OUT, "zlecenia.csv", ord_rows)
n["kursy"] = write_csv(OUT, "kursy.csv", [dict(
    id=k["id"], orders="|".join(k["orders"]), client=k["client"], lane=k["lane"], own=k["own"], vehicle=k["vehicle"],
    tms_vehicle=k["tms_vehicle"], trailer=k["trailer"], driver=k["driver"], subcontractor=k["subcontractor"],
    sub_plate=k["sub_plate"], sub_trailer=k["sub_trailer"], sub_driver=k["sub_driver"], depart=iso(k.get("depart")),
    arrive_load=iso(k["arrive_load"]), depart_load=iso(k["depart_load"]), end=iso(k["end"]), empty_km=k["empty_km"],
    loaded_km=k["loaded_km"], fuel_l=k["fuel_l"], fuel_pln=k["fuel_pln"], toll_pln=k["toll_pln"],
    sub_cost_pln=k["sub_cost_pln"]) for k in KURSY])
for s in STOPS:
    s["minutes"] = int((s["end"] - s["start"]).total_seconds() // 60)
n["postoje_gps"] = write_csv(OUT, "postoje_gps.csv", [dict(s, start=iso(s["start"]), end=iso(s["end"])) for s in
                                                       sorted(STOPS, key=lambda s: (s["start"], s["vehicle"]))])
n["doplaty"] = write_csv(OUT, "doplaty.csv", SURCH)
n["faktury_sprzedazy"] = write_csv(OUT, "faktury_sprzedazy.csv", [dict(
    {k: v for k, v in i.items() if k not in ("orders", "ksef_ts")}, issue=iso(i["issue"]), due=iso(i["due"]),
    nbp_date=iso(i["nbp_date"]), docs_received=iso(i["docs_received"]), ksef_date=iso(i["ksef_date"]),
    ksef_ts=iso(i.get("ksef_ts")), orders="|".join(i["orders"])) for i in INV])
n["faktury_sprzedazy_pozycje"] = write_csv(OUT, "faktury_sprzedazy_pozycje.csv", [dict(
    invoice=l["invoice"], line=l["line"], kind=l["kind"], order=l["order"], stop=l.get("stop", ""), qty=l["qty"],
    unit_net=l["unit_net"], net=l["net"], vat=l["vat"], vat_amt=l.get("vat_amt", ""), service_date=iso(l["service_date"]),
    fuel_pct=l.get("fuel_pct", ""), fuel_base=l.get("fuel_base", ""), fuel_month=l.get("fuel_month", ""),
    text=l.get("text", "")) for l in INVL])
n["sesje_ksef"] = write_csv(OUT, "sesje_ksef.csv", [dict(s, date=iso(s["date"]), opened=s["opened"].isoformat(),
                                                         closed=s["closed"].isoformat(), invoices="|".join(s["invoices"]))
                                                    for s in SESSIONS])
n["wplaty"] = write_csv(OUT, "wplaty.csv", [dict(p, date=iso(p["date"]), invoices="|".join(p["invoices"])) for p in PAY])
n["saldo_otwarcia_naleznosci"] = write_csv(OUT, "saldo_otwarcia_naleznosci.csv",
                                           [dict(x, issue=iso(x["issue"]), due=iso(x["due"]), paid_on=iso(x["paid_on"])) for x in OPEN_AR])
n["faktury_zakupu"] = write_csv(OUT, "faktury_zakupu.csv", [dict(p, issue=iso(p["issue"]), due=iso(p["due"]),
                                                                 orders="|".join(p["orders"])) for p in PUR])
n["faktury_zakupu_pozycje"] = write_csv(OUT, "faktury_zakupu_pozycje.csv", [dict(
    purchase=l["purchase"], line=l["line"], text=l["text"], net=l["net"], vat=l["vat"], currency=l["currency"],
    eur=l.get("eur", ""), kurs=l.get("kurs", "")) for l in PURL])
n["platnosci_dostawcy"] = write_csv(OUT, "platnosci_dostawcy.csv", [dict(p, date=iso(p["date"])) for p in PAYOUT])
n["paliwo_transakcje"] = write_csv(OUT, "paliwo_transakcje.csv", [dict(f, ts=iso(f["ts"])) for f in FUEL])
n["oplaty_drogowe"] = write_csv(OUT, "oplaty_drogowe.csv", [dict(t, date=iso(t["date"])) for t in TOLLS])
n["reklamacje"] = write_csv(OUT, "reklamacje.csv", [dict(c, opened=iso(c["opened"]), closed=iso(c["closed"])) for c in CLAIMS])
n["magazyn_k06"] = write_csv(OUT, "magazyn_k06.csv", [dict(month=s["month"], avg_pallets=s["avg_pallets"],
                                                          pallets_in=s["in_"], pallets_out=s["out"]) for s in STORAGE])
TRAPS.append(("T15", "Camión circulando con la revisión técnica vencida", [INSPECTION_TRAP], "inspection_until 2026-09-12"))
TRAPS.append(("T16", "Conductor con el examen médico vencido", [MEDICAL_TRAP], "medical_until 2026-08-14"))
TRAPS.append(("T11", "Pago menor por nota de débito del cliente (penalidad por demora)", [T11_O["id"], C_T11["id"],
              find_inv(T11_O["id"])["id"]], "BA-2026-0871 250,00 EUR"))
TRAPS.append(("T18", "Mismo cliente con nombres distintos según el sistema (Detalix renombrada; VDM)", ["K04", "K05"], ""))
n["trampas"] = write_csv(OUT, "trampas.csv", [dict(id=t[0], tipo=t[1], refs="|".join(map(str, t[2])), detalle=t[3])
                                              for t in sorted(TRAPS)])

# events
ev(D(2026, 1, 1), "Rate cards 2026 in force for most contract clients (K11 from 1 Mar, K05 from 1 Feb)")
ev(D(2026, 2, 1), "KSeF mandatory for large taxpayers (Wisłotrans issues all invoices through KSeF)")
ev(D(2026, 6, 10), "Napoje Jantar signs aneks nr 2: 2026 rate card from 1 Jul 2026 (TMS not updated until 1 Sep)")
ev(D(2026, 7, 1), "Netherlands starts its truck toll (vrachtwagenheffing); Van der Meulen lanes get NL toll costs")
ev(D(2026, 8, 14), f"Medical certificate of driver {MEDICAL_TRAP} ({DRV_BY[MEDICAL_TRAP]['name']}) expires; he keeps driving")
ev(D(2026, 8, 1), "Spot clients Papiernia Noteć (S06) and Plastimet (S04) stop paying their invoices")
ev(D(2026, 9, 1), "Detalix Automotive renamed Detalix Automotive Poland Sp. z o.o. (same NIP); TMS keeps the old name")
ev(D(2026, 9, 1), "TMS updated with Napoje Jantar 2026 prices (July-August invoices remain at 2025 prices)")
ev(D(2026, 9, 10), f"Duplicate invoice {DUP_INV['id']} for order {dup_order['id']} (already in {DUP_SRC['id']})")
ev(D(2026, 9, 12), f"Technical inspection of tractor {VEH_BY[INSPECTION_TRAP]['plate']} expires; it runs until early October")
ev(D(2026, 10, 16), "Electra-Dom October invoices: fuel surcharge with the August index (should be September)")
for c in CLAIMS:
    ev(c["opened"], f"Claim {c['id']} ({c['kind']}) on order {c['order']} – {c['status']}")
n["eventos"] = write_csv(OUT, "eventos.csv", [dict(fecha=iso(d), evento=e) for d, e in sorted(EVENTS)])

# ---------------------------------------------------------------- summary
def s(x):
    return str(q2(x))


inv_fv = [i for i in INV]
rev_by_cur = defaultdict(lambda: ZERO)
rev_pln = ZERO
for i in inv_fv:
    rev_by_cur[i["currency"]] += i["net"]
    rev_pln += i["net_pln"]
summary = dict(
    period=[P_START.isoformat(), P_END.isoformat()], export_date=EXPORT.isoformat(), counts=n,
    orders=len(ORDERS), orders_completed=len(completed), orders_intl=sum(1 for o in ORDERS if LANE[o["lane"]]["intl"]),
    kursy=len(KURSY), kursy_own=sum(1 for k in KURSY if k["own"]), kursy_sub=sum(1 for k in KURSY if not k["own"]),
    invoices=len([i for i in INV if i["kind"] == "FV"]), corrections=len([i for i in INV if i["kind"] == "FK"]),
    revenue_net_by_currency={k: s(v) for k, v in rev_by_cur.items()}, revenue_net_pln=s(rev_pln),
    purchases=len(PUR), purchases_net_pln=s(sum((p["net"] for p in PUR if p["currency"] == "PLN"), ZERO)),
    fuel_litres=s(sum((f["litres"] for f in FUEL if f["product"] == "ON"), ZERO)),
    km_own=sum(k["empty_km"] + k["loaded_km"] for k in KURSY if k["own"]),
    claims=len(CLAIMS), sessions=len(SESSIONS),
    traps={t[0]: t[2] for t in sorted(TRAPS)},
)
write_json(OUT, "_resumen.json", summary)
print(json.dumps({k: v for k, v in summary.items() if k != "traps"}, ensure_ascii=False, indent=1, default=str))
