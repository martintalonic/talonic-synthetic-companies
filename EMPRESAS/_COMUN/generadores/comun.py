"""Shared helpers for the ground-truth generators (standard library only)."""
import csv
import datetime as dt
import json
import os
from decimal import Decimal, ROUND_HALF_UP

D = dt.date
TD = dt.timedelta
Q2 = Decimal("0.01")


def money(x):
    return Decimal(str(x)).quantize(Q2, ROUND_HALF_UP)


def rnd(x, step):
    """Round a number to a multiple of step (e.g. 1000 for ARS fees)."""
    v = (Decimal(str(x)) / Decimal(str(step))).quantize(Decimal("1"), ROUND_HALF_UP) * Decimal(str(step))
    return v.quantize(Q2)


def months(y0, m0, y1, m1):
    out, y, m = [], y0, m0
    while (y, m) <= (y1, m1):
        out.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def add_months(y, m, k):
    t = y * 12 + (m - 1) + k
    return t // 12, t % 12 + 1


def month_end(y, m):
    y2, m2 = add_months(y, m, 1)
    return D(y2, m2, 1) - TD(days=1)


def is_bd(d, hol):
    return d.weekday() < 5 and d not in hol


def next_bd(d, hol):
    while not is_bd(d, hol):
        d += TD(days=1)
    return d


def nth_bd(y, m, n, hol):
    d, k = D(y, m, 1), 0
    while True:
        if is_bd(d, hol):
            k += 1
            if k == n:
                return d
        d += TD(days=1)


def next_weekday(d, wd):
    """Next date on weekday wd (0=Mon) on or after d."""
    return d + TD(days=(wd - d.weekday()) % 7)


# Public holidays used by the fiction (close to the real calendars).
HOL_AR = {D(*x) for x in [
    (2025, 1, 1), (2025, 3, 3), (2025, 3, 4), (2025, 3, 24), (2025, 4, 2), (2025, 4, 18), (2025, 5, 1),
    (2025, 5, 2), (2025, 6, 16), (2025, 6, 20), (2025, 7, 9), (2025, 8, 15), (2025, 11, 21), (2025, 11, 24),
    (2025, 12, 8), (2025, 12, 25),
    (2026, 1, 1), (2026, 2, 16), (2026, 2, 17), (2026, 3, 24), (2026, 4, 2), (2026, 4, 3), (2026, 5, 1),
    (2026, 5, 25), (2026, 6, 15), (2026, 6, 20), (2026, 7, 9), (2026, 8, 17), (2026, 10, 12), (2026, 11, 23),
    (2026, 12, 8), (2026, 12, 25)]}
HOL_DE_BW = {D(*x) for x in [
    (2025, 1, 1), (2025, 1, 6), (2025, 4, 18), (2025, 4, 21), (2025, 5, 1), (2025, 5, 29), (2025, 6, 9),
    (2025, 6, 19), (2025, 10, 3), (2025, 11, 1), (2025, 12, 25), (2025, 12, 26),
    (2026, 1, 1), (2026, 1, 6), (2026, 4, 3), (2026, 4, 6), (2026, 5, 1), (2026, 5, 14), (2026, 5, 25),
    (2026, 6, 4), (2026, 10, 3), (2026, 11, 1), (2026, 12, 25), (2026, 12, 26)]}


# ---------- identifiers (fictional, with valid check digits) ----------
def cuit(prefix, rng):
    while True:
        body = f"{prefix}{rng.randint(10000000, 99999999)}"
        w = [5, 4, 3, 2, 7, 6, 5, 4, 3, 2]
        r = 11 - sum(int(a) * b for a, b in zip(body, w)) % 11
        if r == 10:
            continue
        dv = 0 if r == 11 else r
        return f"{body[:2]}-{body[2:]}-{dv}"


def de_vat(rng):
    n8 = str(rng.randint(10000000, 99999999))
    p = 10
    for ch in n8:
        s = (int(ch) + p) % 10 or 10
        p = (2 * s) % 11
    c = 11 - p
    return "DE" + n8 + str(0 if c == 10 else c)


def iban(cc, bban):
    num = "".join(str(int(ch, 36)) for ch in (bban + cc + "00"))
    return f"{cc}{98 - int(num) % 97:02d}{bban}"


def iban_de(rng, blz=None):
    blz = blz or f"{rng.choice(['600', '640', '630', '700', '520'])}{rng.randint(10000, 99999)}"
    return iban("DE", f"{blz}{rng.randint(10**9, 10**10 - 1)}")


def at_uid(rng):
    """Austrian VAT ID (ATU + 8 digits) with a valid check digit."""
    d = [rng.randint(0, 9) for _ in range(7)]
    s = sum(x if i % 2 == 0 else (2 * x) // 10 + (2 * x) % 10 for i, x in enumerate(d))
    return "ATU" + "".join(map(str, d)) + str((96 - s) % 10)


def cz_dic(rng):
    """Czech VAT ID for a legal entity (CZ + 8-digit ICO with a valid check digit)."""
    d = [rng.randint(0, 9) for _ in range(7)]
    r = sum(x * w for x, w in zip(d, [8, 7, 6, 5, 4, 3, 2])) % 11
    return "CZ" + "".join(map(str, d)) + str({0: 1, 1: 0}.get(r, 11 - r))


def ch_uid(rng):
    """Swiss UID (CHE-xxx.xxx.xxx MWST) with a valid check digit."""
    while True:
        d = [rng.randint(0, 9) for _ in range(8)]
        c = 11 - sum(x * w for x, w in zip(d, [5, 4, 3, 2, 7, 6, 5, 4])) % 11
        if c == 10:
            continue
        s = "".join(map(str, d)) + str(0 if c == 11 else c)
        return f"CHE-{s[:3]}.{s[3:6]}.{s[6:]} MWST"


def fmt_iban(s):
    return " ".join(s[i:i + 4] for i in range(0, len(s), 4))


# ---------- output ----------
def _cell(v):
    if v is None:
        return ""
    if isinstance(v, (list, tuple)):
        return "|".join(_cell(x) for x in v)
    if isinstance(v, bool):
        return "true" if v else "false"
    return str(v)


def write_csv(folder, name, rows, fields=None):
    os.makedirs(folder, exist_ok=True)
    fields = fields or (list(rows[0].keys()) if rows else [])
    with open(os.path.join(folder, name), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(fields)
        for r in rows:
            w.writerow([_cell(r.get(k)) for k in fields])
    return len(rows)


def write_json(folder, name, obj):
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, default=str)


def default_root(script_file):
    """EMPRESAS root: the folder that contains _COMUN/generadores/<script>."""
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(script_file))))


# ---------- name pools ----------
AR_FIRST_F = ["Sofía", "Martina", "Lucía", "Valentina", "Paula", "Micaela", "Daniela", "Julieta", "Carla", "Belén",
              "Romina", "Natalia", "Mariana", "Florencia", "Victoria", "Agostina", "Milagros", "Ludmila", "Antonella", "Celeste"]
AR_FIRST_M = ["Matías", "Lucas", "Joaquín", "Federico", "Diego", "Gonzalo", "Pablo", "Ezequiel", "Leandro", "Hernán",
              "Sebastián", "Tomás", "Franco", "Emiliano", "Marcos", "Rodrigo", "Gastón", "Damián", "Ignacio", "Kevin"]
AR_LAST = ["González", "Rodríguez", "Fernández", "López", "Martínez", "Pereyra", "Gómez", "Díaz", "Romero", "Álvarez",
           "Acosta", "Medina", "Suárez", "Molina", "Ríos", "Ojeda", "Ferrán", "Arrieta", "Pazos", "Quiroga",
           "Benegas", "Ibarguren", "Villalba", "Cabrera", "Ledesma", "Ponce", "Toledo", "Correa", "Navarro", "Bustos"]
DE_FIRST_F = ["Anna", "Julia", "Katharina", "Sarah", "Lisa", "Lena", "Nicole", "Sabrina", "Stefanie", "Christina",
              "Melanie", "Sandra", "Nadine", "Jana", "Tanja", "Petra", "Monika", "Birgit", "Claudia", "Andrea",
              "Ayse", "Elena", "Marija", "Ewa", "Ioana"]
DE_FIRST_M = ["Thomas", "Michael", "Andreas", "Stefan", "Christian", "Markus", "Daniel", "Alexander", "Tobias", "Florian",
              "Matthias", "Sebastian", "Jan", "Patrick", "Dennis", "Marco", "Jürgen", "Ralf", "Uwe", "Frank",
              "Mehmet", "Luca", "Dragan", "Piotr", "Ionut", "Kevin", "Timo", "Felix", "Jonas", "Lukas"]
DE_LAST = ["Müller", "Schmidt", "Schneider", "Fischer", "Weber", "Meyer", "Wagner", "Becker", "Schulz", "Hoffmann",
           "Bauer", "Richter", "Klein", "Wolf", "Schröder", "Neumann", "Schwarz", "Zimmermann", "Braun", "Krüger",
           "Hartmann", "Lange", "Schmitt", "Werner", "Krause", "Maier", "Lehmann", "Schmid", "Schulze", "Maurer",
           "Huber", "Kaiser", "Fuchs", "Peters", "Lang", "Scholz", "Möller", "Weiß", "Jung", "Hahn",
           "Keller", "Vogel", "Friedrich", "Haas", "Seitz", "Yilmaz", "Kaya", "Popović", "Nowak", "Popescu",
           "Rossi", "Eberle", "Gröner", "Stöckle", "Kächele", "Rapp", "Dürr", "Bühler", "Reutter", "Gaiser"]
