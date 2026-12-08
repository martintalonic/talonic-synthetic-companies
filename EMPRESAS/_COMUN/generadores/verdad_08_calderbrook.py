#!/usr/bin/env python3
"""Ground truth for 08 Calderbrook Lettings & Estates Ltd (see _CONTROL/ficha.md).

Writes CSV/JSON tables to 08 .../_CONTROL/verdad. Deterministic (fixed seeds per item), standard library only.
Usage: python3 _COMUN/generadores/verdad_08_calderbrook.py [EMPRESAS_ROOT]

Money is GBP. The period is a parameter (P_START, P_END): everything is simulated from SIM_START (one month earlier,
so the first statement payouts of the period exist) and documents are produced for the period only.
"""
import hashlib
import json
import os
import random
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import D, TD, money, months, add_months, month_end, write_csv, write_json, default_root  # noqa: E402

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else default_root(__file__)
CO = os.path.join(ROOT, "08 Calderbrook Lettings and Estates - Reino Unido")
OUT = os.path.join(CO, "_CONTROL", "verdad")

# ---------------------------------------------------------------- period (parameters)
P_START, P_END = D(2026, 6, 1), D(2026, 11, 30)
SIM_START = D(2026, 5, 1)          # one month before: May statements are paid on 1 June
OPEN = SIM_START - TD(days=1)      # opening balances (30 Apr) for the simulation; 31 May for the period
TODAY = D(2026, 12, 7)             # export date
RRA = D(2026, 5, 1)                # Renters' Rights Act: tenancies become assured periodic
PMONTHS = months(P_START.year, P_START.month, P_END.year, P_END.month)
SMONTHS = months(SIM_START.year, SIM_START.month, P_END.year, P_END.month)
VAT = Decimal("0.20")
Z = Decimal("0")
Q2 = Decimal("0.01")

HOL = {D(*x) for x in [(2025, 1, 1), (2025, 4, 18), (2025, 4, 21), (2025, 5, 5), (2025, 5, 26), (2025, 8, 25),
                       (2025, 12, 25), (2025, 12, 26), (2026, 1, 1), (2026, 4, 3), (2026, 4, 6), (2026, 5, 4),
                       (2026, 5, 25), (2026, 8, 31), (2026, 12, 25), (2026, 12, 28), (2027, 1, 1)]}


def R(*keys):
    """Random generator per item: independent of generation order."""
    return random.Random(hashlib.sha1("|".join(map(str, ("cb08",) + keys)).encode()).hexdigest())


def m2(x):
    return Decimal(str(x)).quantize(Q2, ROUND_HALF_UP)


def r5(x):
    return (Decimal(str(x)) / 5).quantize(Decimal(1), ROUND_HALF_UP) * 5


def is_bd(d):
    return d.weekday() < 5 and d not in HOL


def next_bd(d):
    while not is_bd(d):
        d += TD(days=1)
    return d


def prev_bd(d):
    while not is_bd(d):
        d -= TD(days=1)
    return d


def first_bd(y, m):
    return next_bd(D(y, m, 1))


def add_m(d, k):
    """Same day k months later (day capped at month end)."""
    y, m = add_months(d.year, d.month, k)
    return D(y, m, min(d.day, month_end(y, m).day))


def due_dates(day, a, b):
    """Rent due dates on 'day' of each month between a and b inclusive."""
    out = []
    for (y, m) in months(a.year, a.month, b.year, b.month):
        d = D(y, m, min(day, month_end(y, m).day))
        if a <= d <= b:
            out.append(d)
    return out


def iso(d):
    return d.isoformat() if d else ""


def gb_vat(rng):
    while True:
        d = [rng.randint(0, 9) for _ in range(7)]
        if d[0] == 0:
            continue
        c = (-sum(a * b for a, b in zip(d, [8, 7, 6, 5, 4, 3, 2]))) % 97
        return "GB" + "".join(map(str, d)) + f"{c:02d}"


def gb_vat_fmt(v):
    s = v[2:]
    return f"GB {s[:3]} {s[3:7]} {s[7:]}"


def sort_code(rng, prefix=None):
    p = prefix or f"{rng.randint(10, 99)}"
    return f"{p}-{rng.randint(10, 99)}-{rng.randint(10, 99)}"


def acct(rng):
    return f"{rng.randint(10000000, 99999999)}"


# ---------------------------------------------------------------- company
COMPANY = {
    "legal_name": "Calderbrook Lettings & Estates Ltd", "trading_name": "Calderbrook",
    "company_number": "06847215", "vat_number": "GB284615343", "vat_display": "GB 284 6153 43",
    "address": ["Calder House", "14 Brookfield Row", "Leeds", "LS1 4PQ"], "phone": "0113 496 0412",
    "web": "www.calderbrook-estates.co.uk", "email_domain": "calderbrook-estates.co.uk",
    "founded": 2009, "director": "Richard Hale", "shareholder": "Richard Hale (100%)",
    "financial_year_end": "31 March", "vat_quarters": "Feb, May, Aug, Nov",
    "client_account": {"bank": "Aire Valley Bank plc", "name": "Calderbrook Lettings & Estates Ltd Client Account",
                       "sort_code": "40-61-27", "account": "41873026", "branch": "Park Row, Leeds"},
    "office_account": {"bank": "Pennine Mutual Bank", "name": "Calderbrook Lettings & Estates Ltd",
                       "sort_code": "60-21-48", "account": "12093384", "branch": "Leeds City"},
    "deposit_scheme": {"name": "SafeHold Deposit Protection", "type": "custodial", "member_ref": "SH-AG-004417",
                       "sort_code": "20-44-93", "account": "70114492"},
    "cmp_scheme": "Client Money Protect UK (fictional) member 2041",
    "redress": "Property Redress Network (fictional) member PRN-18820",
    "data_period": [iso(P_START), iso(P_END)], "export_date": iso(TODAY), "rra_commencement": iso(RRA),
    "employees": 40,
}
DOM = COMPANY["email_domain"]

# ---------------------------------------------------------------- name pools (UK, diverse)
F_NAMES = ["Olivia", "Amelia", "Isla", "Ava", "Mia", "Grace", "Lily", "Freya", "Chloe", "Ella", "Lucy", "Megan",
           "Charlotte", "Jessica", "Holly", "Bethany", "Laura", "Rebecca", "Natalie", "Gemma", "Kirsty", "Joanne",
           "Sarah", "Helen", "Claire", "Karen", "Susan", "Margaret", "Aisha", "Fatima", "Zainab", "Anika",
           "Aleksandra", "Oksana", "Wei", "Mei", "Chiamaka", "Ngozi", "Niamh", "Siobhan", "Eleanor", "Harriet",
           "Imogen", "Phoebe", "Ruby", "Zara", "Leah", "Abigail", "Katie", "Jade", "Stacey", "Nadia", "Amira",
           "Simran", "Harpreet", "Ewa", "Marta", "Ioana", "Lauren", "Victoria"]
M_NAMES = ["Oliver", "Harry", "Jack", "George", "Noah", "Charlie", "Jacob", "Thomas", "Oscar", "William", "Joshua",
           "Liam", "Ryan", "Callum", "Lewis", "Adam", "Matthew", "Luke", "Ben", "Sam", "Tom", "Chris", "Paul",
           "Steven", "Andrew", "David", "Ian", "Graham", "Keith", "Mohammed", "Imran", "Arjun", "Rahul", "Tomasz",
           "Piotr", "Chen", "Kwame", "Tunde", "Marek", "Connor", "Declan", "Ethan", "Alfie", "Freddie", "Harvey",
           "Kieran", "Nathan", "Owen", "Rhys", "Samuel", "Yusuf", "Bilal", "Hamza", "Aryan", "Dominic", "Gary",
           "Neil", "Philip", "Stuart", "Martin"]
SURNAMES = ["Smith", "Jones", "Taylor", "Brown", "Wilson", "Evans", "Thomas", "Johnson", "Roberts", "Walker",
            "Wright", "Robinson", "Thompson", "White", "Edwards", "Green", "Hall", "Wood", "Harris", "Lewis",
            "Martin", "Jackson", "Turner", "Hill", "Scott", "Cooper", "Ward", "Morris", "King", "Watson", "Baker",
            "Harrison", "Morgan", "Patel", "Young", "Allen", "Mitchell", "Anderson", "Phillips", "Lee", "Bell",
            "Parker", "Davies", "Shaw", "Holmes", "Atkinson", "Barker", "Sutcliffe", "Ackroyd", "Hirst", "Brook",
            "Firth", "Haigh", "Kaur", "Hussain", "Akhtar", "Begum", "Khan", "Ali", "Nowak", "Kowalska", "Zielinski",
            "Chen", "Wang", "Okafor", "Adeyemi", "Mensah", "O'Brien", "Murphy", "McDonald", "Campbell", "Stewart",
            "Dobson", "Greenwood", "Halliday", "Pickles", "Ramsden", "Lockwood", "Mahmood", "Iqbal", "Rahman",
            "Popescu", "Novak", "Sharma", "Singh", "Gill", "Nguyen", "Okoro", "Asante", "Fletcher", "Lambert"]
MAIL_PROV = ["gmail.com", "gmail.com", "gmail.com", "outlook.com", "hotmail.co.uk", "yahoo.co.uk", "icloud.com",
             "btinternet.com"]

used_mobiles = set()


def mobile(rng):
    """Ofcom's numbers reserved for drama: 07700 900000-900999."""
    for _ in range(50):
        n = f"07700 900{rng.randint(0, 999):03d}"
        if n not in used_mobiles or len(used_mobiles) > 950:
            used_mobiles.add(n)
            return n
    return n


def person(rng, sex=None):
    sex = sex or rng.choice("FM")
    first = rng.choice(F_NAMES if sex == "F" else M_NAMES)
    last = rng.choice(SURNAMES)
    return first, last, sex


def pmail(rng, first, last):
    f, l = first.lower(), last.lower().replace("'", "")
    pat = rng.choice(["{f}.{l}", "{f}{l}", "{f}.{l}{n}", "{f0}{l}{n}", "{l}.{f}", "{f}_{l}{y}"])
    return pat.format(f=f, l=l, f0=f[0], n=rng.randint(1, 99), y=rng.randint(80, 99)) + "@" + rng.choice(MAIL_PROV)


# ---------------------------------------------------------------- staff
ORG = [
    ("cb01", "Richard Hale", "Managing Director", "", "full", "richard.hale"),
    ("cb02", "Emma Walsh", "Lettings Director", "cb01", "ops", "emma.walsh"),
    ("cb03", "James Thornton", "Senior Lettings Negotiator", "cb02", "own", "james.thornton"),
    ("cb04", "Priya Shah", "Head of Property Management", "cb01", "ops", "priya.shah"),
    ("cb05", "Daniel Hughes", "Property Manager, North Leeds", "cb04", "own", "daniel.hughes"),
    ("cb06", "Sophie Clarke", "Property Manager, City Centre", "cb04", "own", "sophie.clarke"),
    ("cb07", "Mark Bennett", "Maintenance Coordinator", "cb04", "own", "mark.bennett"),
    ("cb08", "Rachel Moore", "Compliance Officer", "cb01", "ops", "rachel.moore"),
    ("cb09", "Gareth Lloyd", "Finance Manager", "cb01", "fin", "gareth.lloyd"),
    ("cb10", "Hannah Price", "Client Accounts Administrator", "cb09", "fin", "hannah.price"),
    ("cb11", "Oliver Grant", "Head of Sales", "cb01", "sales", "oliver.grant"),
]
TEAMS = [("cb02", "Lettings Negotiator", 4), ("cb03", "Lettings Negotiator", 5), ("cb05", "Assistant Property Manager", 3),
         ("cb06", "Assistant Property Manager", 3), ("cb07", "Maintenance Administrator", 2),
         ("cb10", "Accounts Assistant", 2), ("cb11", "Sales Negotiator", 4), ("cb04", "Property Management Administrator", 6)]
SAL = {"cb01": 78000, "cb02": 46000, "cb03": 30000, "cb04": 44000, "cb05": 29500, "cb06": 29500, "cb07": 27000,
       "cb08": 31000, "cb09": 47000, "cb10": 25500, "cb11": 42000}
TEAM_SAL = {"Lettings Negotiator": 23000, "Assistant Property Manager": 24000, "Maintenance Administrator": 22500,
            "Accounts Assistant": 23000, "Sales Negotiator": 23500, "Property Management Administrator": 22000}
staff = []
for sid, name, title, rep, acc, mail in ORG:
    staff.append({"id": sid, "name": name, "title": title, "reports_to": rep, "access": acc,
                  "email": f"{mail}@{DOM}", "mobile": "", "salary": SAL[sid], "start_date": "", "team": ""})
_n = 12
for boss, title, k in TEAMS:
    for i in range(k):
        r = R("staff", boss, i)
        first, last, _ = person(r)
        staff.append({"id": f"cb{_n:02d}", "name": f"{first} {last}", "title": title, "reports_to": boss,
                      "access": "own" if title != "Accounts Assistant" else "fin",
                      "email": f"{first.lower()}.{last.lower().replace(chr(39), '')}@{DOM}", "mobile": "",
                      "salary": TEAM_SAL[title] + r.randint(-6, 10) * 250, "start_date": "", "team": boss})
        _n += 1
for s in staff:
    r = R("staffdates", s["id"])
    s["start_date"] = iso(D(r.randint(2010, 2025), r.randint(1, 12), r.randint(1, 28)))
    s["mobile"] = mobile(r)
STAFF = {s["id"]: s for s in staff}
NEG = [s["id"] for s in staff if s["title"] == "Lettings Negotiator"] + ["cb03"]
SALES_NEG = [s["id"] for s in staff if s["title"] == "Sales Negotiator"]
APM = {"North Leeds": [s["id"] for s in staff if s["team"] == "cb05"],
       "City Centre": [s["id"] for s in staff if s["team"] == "cb06"]}
PM = {"North Leeds": "cb05", "City Centre": "cb06"}

# ---------------------------------------------------------------- contractors
CONTRACTORS = [
    # code, name, trade, vat?, invoicing, gas safe business no, engineers (name, gas safe id), domain
    ("C01", "Aire Heating & Gas Services Ltd", "Gas & heating", True, "monthly", "571204",
     [("Wayne Pickering", "4120587"), ("Craig Holroyd", "4387120"), ("Liam Doherty", "4611938")], "aireheating-gas.co.uk"),
    ("C02", "Kirkgate Property Maintenance Ltd", "General maintenance", True, "monthly", "", [], "kirkgatepm.co.uk"),
    ("C03", "Brightwire Electrical Contractors Ltd", "Electrical", True, "monthly", "", [], "brightwire-electrical.co.uk"),
    ("C04", "Moorside Plumbing & Drainage", "Plumbing & drainage", False, "monthly", "", [], "moorsideplumbing.co.uk"),
    ("C05", "Holbeck Gas & Boiler Care", "Gas & heating", False, "per job", "602871", [("Asif Rahman", "5023316")], "holbeckboilercare.co.uk"),
    ("C06", "Westgate Heating Solutions Ltd", "Gas & heating", True, "monthly", "588930",
     [("Darren Hirst", "4877201"), ("Kevin Lumb", "4902157")], "westgateheating.co.uk"),
    ("C07", "Spark & Circuit Ltd", "Electrical", True, "monthly", "", [], "sparkandcircuit.co.uk"),
    ("C08", "A1 Locks Leeds", "Locksmith", False, "per job", "", [], "a1locksleeds.co.uk"),
    ("C09", "Ridgeline Roofing (Yorkshire) Ltd", "Roofing", True, "per job", "", [], "ridgeline-roofing.co.uk"),
    ("C10", "Sparkle Clean Leeds", "Cleaning", False, "per job", "", [], "sparklecleanleeds.co.uk"),
    ("C11", "PestAway Yorkshire", "Pest control", False, "per job", "", [], "pestawayyorks.co.uk"),
    ("C12", "Inventory Hub Leeds", "Inventory", False, "monthly", "", [], "inventoryhubleeds.co.uk"),
    ("C13", "Greenleaf Energy Assessments", "EPC assessor", False, "per job", "", [], "greenleafepc.co.uk"),
    ("C14", "Damp Doctors Northern Ltd", "Damp & mould", True, "monthly", "", [], "dampdoctorsnorthern.co.uk"),
]
CON_STREETS = ["Unit 4, Sandleas Way, Leeds LS15 8AR", "17 Kirkgate Arches, Leeds LS2 7DJ",
               "Unit 9, Wortley Moor Trading Estate, Leeds LS12 4JH", "42 Moorside Road, Leeds LS13 1BT",
               "8 Domestic Road Workshops, Leeds LS11 9QE", "Unit 2, Westgate Court, Wakefield WF2 9NA",
               "31 Gelderd Lane, Leeds LS12 6BN", "5 Tong Road Parade, Leeds LS12 3NE",
               "Unit 6, Brigshaw Industrial Park, Castleford WF10 2RB", "112 Harehills Lane, Leeds LS8 4HQ",
               "Unit 3, Cross Green Close, Leeds LS9 0RY", "22 Station Parade, Leeds LS5 3HH",
               "4 Otley Old Road Studios, Leeds LS16 6HF", "Unit 11, Thornes Park Works, Wakefield WF2 8QZ"]
contractors = []
for i, (code, name, trade, vatreg, inv, gsb, eng, dom) in enumerate(CONTRACTORS):
    r = R("con", code)
    first, last, _ = person(r)
    contractors.append({
        "code": code, "name": name, "trade": trade, "vat_registered": vatreg,
        "vat_number": gb_vat(r) if vatreg else "", "company_number": f"{r.randint(7, 13):02d}{r.randint(100000, 999999)}" if name.endswith("Ltd") else "",
        "invoicing": inv, "gas_safe_business": gsb, "engineers": ";".join(f"{a} ({b})" for a, b in eng),
        "address": CON_STREETS[i], "email": f"accounts@{dom}", "domain": dom, "contact": f"{first} {last}",
        "phone": f"0113 496 0{r.randint(500, 999)}", "sort_code": sort_code(r), "account": acct(r),
        "xero_name": name if r.random() < 0.6 else name.replace(" Ltd", "").replace(" (Yorkshire)", ""),
    })
CON = {c["code"]: c for c in contractors}
GAS_ENG = {c[0]: c[6] for c in CONTRACTORS if c[6]}

# ---------------------------------------------------------------- geography
DISTRICTS = [
    # name, postcode district, portfolio, weight, house share
    ("Headingley", "LS6", "North Leeds", 9, 0.8), ("Hyde Park", "LS6", "North Leeds", 5, 0.85),
    ("Meanwood", "LS6", "North Leeds", 5, 0.75), ("Chapel Allerton", "LS7", "North Leeds", 7, 0.7),
    ("Roundhay", "LS8", "North Leeds", 6, 0.8), ("Moortown", "LS17", "North Leeds", 4, 0.85),
    ("Alwoodley", "LS17", "North Leeds", 2, 0.9), ("Horsforth", "LS18", "North Leeds", 5, 0.85),
    ("Adel", "LS16", "North Leeds", 3, 0.9), ("Kirkstall", "LS5", "North Leeds", 5, 0.7),
    ("Weetwood", "LS16", "North Leeds", 2, 0.75),
    ("Leeds City Centre", "LS1", "City Centre", 10, 0.0), ("Leeds City Centre", "LS2", "City Centre", 6, 0.0),
    ("Holbeck", "LS11", "City Centre", 5, 0.35), ("Hunslet", "LS10", "City Centre", 5, 0.4),
    ("Burley", "LS4", "City Centre", 5, 0.75), ("Armley", "LS12", "City Centre", 5, 0.85),
    ("Woodhouse", "LS2", "City Centre", 3, 0.6), ("Harehills", "LS8", "City Centre", 3, 0.9),
    ("Beeston", "LS11", "City Centre", 4, 0.9),
]
STREET_A = ["Larkfield", "Brackenwood", "Ashgrove", "Kirkdale", "Thornbury", "Wensley", "Ravenscar", "Hollin",
            "Moorfield", "Beechwood", "Elmete", "Granby", "Grosmont", "Cliffe", "Spenser", "Ridgeway", "Hawkstone",
            "Cranmer", "Fernbank", "Lidgett", "Stainbeck", "Gledhow", "Oakwood", "Brookhill", "Woodlea", "Hanover",
            "Cardwell", "Ebor", "Raynville", "Harland", "Whingate", "Stanmore", "Cottingley", "Mayville", "Lumley",
            "Tilbury", "Brudenell", "Bayswater", "Lindley", "Stratford", "Thirlmere", "Coniston", "Ullswater",
            "Wharfedale", "Nidd", "Calverley", "Silverdale", "Hawthorn", "Rosebank", "Kelso"]
STREET_B = ["Road", "Avenue", "Grove", "Terrace", "Mount", "Place", "Drive", "Lane", "Close", "View", "Crescent",
            "Street", "Walk", "Gardens", "Rise", "Court", "Way"]
BLOCKS = {"LS1": ["Wharfside Quay", "Granary Lofts", "Saxton Point", "Albion Yard", "Pinnacle House", "Merchant's Court"],
          "LS2": ["Mill Race Apartments", "Quarry Hill Mews", "Templar House", "The Ironworks"],
          "LS10": ["Dockside Studios", "Navigation Point"], "LS11": ["Bridgewater Place West", "Tower Works Lofts"],
          "LS4": ["Kirkstall Road Apartments"], "LS12": ["Armley Mills Apartments"]}
INWARD = "ABDEFGHJLNPQRSTUWXYZ"
_street_cache = {}


def street_for(r, dist, pc):
    key = (dist, r.randint(0, 9))
    if key not in _street_cache:
        rr = R("street", dist, key[1])
        _street_cache[key] = (f"{rr.choice(STREET_A)} {rr.choice(STREET_B)}",
                              f"{pc} {rr.randint(1, 9)}{rr.choice(INWARD)}{rr.choice(INWARD)}")
    return _street_cache[key]


# ---------------------------------------------------------------- landlords
landlords = []
PORTFOLIO_LL = [
    ("L001", "company", "Kestrel Residential Ltd", None, "Fully managed", "0.10", 6, "kestrel-residential.co.uk"),
    ("L002", "company", "Aldermoor Property Holdings Ltd", None, "Fully managed", "0.14", 14, "aldermoorholdings.co.uk"),
    ("L003", "couple", "Whitaker", ("Jonathan", "Claire"), "Fully managed", "0.14", 9, None),
    ("L004", "company", "Headingley Student Homes LLP", None, "Fully managed", "0.14", 0, "hshomes-leeds.co.uk"),
    ("L005", "company", "Brookvale Lettings Ltd", None, "Fully managed", "0.12", 8, "brookvale-lettings.co.uk"),
    ("L006", "person", "Pickles", ("Margaret",), "Fully managed", "0.14", 7, None),
    ("L007", "company", "Northern Oak Estates Ltd", None, "Fully managed", "0.13", 6, "northernoakestates.co.uk"),
    ("L008", "couple", "Iqbal", ("Imran", "Sadia"), "Rent collection", "0.09", 5, None),
    ("L009", "person", "Greenwood", ("Philip",), "Fully managed", "0.14", 4, None),
    ("L010", "company", "Ravenscar Homes Ltd", None, "Fully managed", "0.14", 4, "ravenscarhomes.co.uk"),
]


def mk_landlord(code, kind, name, firsts, level, rate, dom=None):
    r = R("ll", code)
    addr_pool = ["{n} {s}, Harrogate HG2 {d}{a}{b}", "{n} {s}, Wetherby LS22 {d}{a}{b}", "{n} {s}, Ilkley LS29 {d}{a}{b}",
                 "{n} {s}, Leeds LS17 {d}{a}{b}", "{n} {s}, York YO24 {d}{a}{b}", "{n} {s}, Otley LS21 {d}{a}{b}",
                 "{n} {s}, Leeds LS16 {d}{a}{b}", "{n} {s}, Manchester M20 {d}{a}{b}", "{n} {s}, Sheffield S10 {d}{a}{b}",
                 "{n} {s}, Leeds LS8 {d}{a}{b}", "{n} {s}, Bradford BD9 {d}{a}{b}", "{n} {s}, London SW18 {d}{a}{b}"]
    a = r.choice(addr_pool).format(n=r.randint(1, 140), s=f"{r.choice(STREET_A)} {r.choice(STREET_B)}", d=r.randint(1, 9),
                                   a=r.choice(INWARD), b=r.choice(INWARD))
    if kind == "company":
        display = name
        contact_first, contact_last, _ = person(r)
        email = f"{r.choice(['accounts', 'finance', 'property', 'info'])}@{dom}"
        bank_name = name.upper().replace("&", "AND")[:18]
        xero = name if code not in ("L001",) else "Kestrel Residential"
        payee = name.upper()
        salutation = f"{contact_first} {contact_last}"
    else:
        if kind == "couple":
            t1 = "Mr"
            display = f"Mr & Mrs {firsts[0][0]} {name}"
            salutation = f"{firsts[0]} and {firsts[1]}"
            email = pmail(r, firsts[0], name)
            xero = f"{name}, {firsts[0]}" if code == "L003" else f"{firsts[0]} & {firsts[1]} {name}"
            payee = f"{firsts[0][0]} {firsts[1][0]} {name}".upper()
        else:
            sex = "F" if firsts[0] in F_NAMES else "M"
            t1 = r.choice(["Mrs", "Ms", "Miss"]) if sex == "F" else r.choice(["Mr", "Dr"])
            display = f"{t1} {firsts[0]} {name}"
            salutation = firsts[0]
            email = pmail(r, firsts[0], name)
            xero = f"{firsts[0]} {name}"
            payee = f"{t1} {firsts[0][0]} {name}".upper()
        contact_first, contact_last = firsts[0], name
    return {"code": code, "arthur_id": f"OWN-{10000 + int(code[1:]) * 7 + r.randint(0, 6):05d}", "kind": kind,
            "display_name": display, "xero_contact": xero, "bank_payee": payee[:18], "salutation": salutation,
            "contact_name": f"{contact_first} {contact_last}", "email": email, "phone": mobile(r) if kind != "company" else f"0113 496 0{r.randint(100, 499)}",
            "address": a, "service": level, "commission_rate": rate, "agreed_rate_note": "",
            "sort_code": sort_code(r), "account": acct(r), "bank_name": r.choice(["Barclays", "HSBC UK", "Lloyds", "NatWest", "Santander", "Nationwide", "Yorkshire BS", "Halifax"]),
            "nrl": "Yes" if r.random() < 0.03 else "No", "reserve": "250.00" if r.random() < 0.12 else "0.00",
            "tob_signed": "", "since": iso(D(r.randint(2010, 2025), r.randint(1, 12), r.randint(1, 28))),
            "company_number": f"{r.randint(8, 14):02d}{r.randint(100000, 999999)}" if kind == "company" and not name.endswith("LLP") else ("OC" + str(r.randint(300000, 449999)) if name.endswith("LLP") else "")}
# bank_name of a landlord's own bank is just a label on the landlord record (never a document)


for code, kind, name, firsts, lvl, rate, nprops, dom in PORTFOLIO_LL:
    landlords.append(mk_landlord(code, kind, name, firsts, lvl, rate, dom))
landlords[0]["agreed_rate_note"] = "10% + VAT per side letter dated 14/03/2023"
landlords[1]["agreed_rate_note"] = "14% + VAT per Terms of Business; 12% + VAT from 01/09/2026 agreed by email 21/08/2026 (not entered in Arthur)"
landlords[4]["agreed_rate_note"] = "12% + VAT per Terms of Business 2024"
landlords[6]["agreed_rate_note"] = "13% + VAT per Terms of Business 2022"
landlords[2]["reserve"] = "500.00"
landlords[0]["reserve"] = "0.00"

# ---------------------------------------------------------------- properties and units
properties, units = [], []
TARGET_SINGLES = 520


def new_prop(pid, dist, pc, port, kind, beds, owner, r, addr1=None, block=None, flat=None, gas=None):
    if addr1 is None:
        st, postcode = street_for(r, dist, pc)
        addr1 = f"{r.randint(1, 160)} {st}"
    else:
        postcode = f"{pc} {r.randint(1, 9)}{r.choice(INWARD)}{r.choice(INWARD)}"
    epc_r = r.random()
    epc = "B" if epc_r < 0.12 else "C" if epc_r < 0.52 else "D" if epc_r < 0.88 else "E"
    if kind in ("Flat", "Apartment") and block:
        epc = "B" if epc_r < 0.55 else "C"
    return {"id": pid, "arthur_ref": f"PRP-{20000 + int(pid[1:]) * 3 + r.randint(0, 2):05d}", "address1": addr1,
            "address2": dist if dist != "Leeds City Centre" else "", "city": "Leeds", "postcode": postcode,
            "district": dist, "portfolio": port, "type": kind, "bedrooms": beds, "landlord": owner,
            "gas": gas if gas is not None else (r.random() < (0.85 if kind not in ("Flat", "Apartment") else 0.45)),
            "council_tax_band": r.choice("AABBBCCD" if beds <= 2 else "BCCDDE"), "epc_rating": epc,
            "hmo": False, "units": 0, "built": r.choice(["pre-1900", "1900-1929", "1930-1949", "1950-1966", "1967-1982", "1983-1995", "1996-2006", "2007-2015", "2016+"]) if not block else "2007-2015",
            "furnished": r.choice(["Unfurnished", "Unfurnished", "Part furnished", "Furnished"])}


# Kestrel: Calder Mill Apartments block (28 flats, all-electric) + 6 houses
pid_n = 1
cm = new_prop("P001", "Hunslet", "LS10", "City Centre", "Apartment block", 0, "L001", R("prop", 1),
              addr1="Calder Mill Apartments, 3 Navigation Walk", gas=False, block=True)
cm["postcode"] = "LS10 1JX"
properties.append(cm)
for i in range(28):
    r = R("cmunit", i)
    beds = 1 if i % 3 else 2
    units.append({"id": f"U{len(units) + 1:04d}", "property": "P001", "name": f"Apartment {i + 1}",
                  "bedrooms": beds, "market_rent": r5((825 if beds == 1 else 1050) + r.randint(0, 12) * 5)})
# HMOs for Headingley Student Homes LLP
for k, (n_rooms, dist) in enumerate([(5, "Headingley"), (6, "Hyde Park"), (7, "Headingley")]):
    pid_n += 1
    r = R("prop", pid_n)
    p = new_prop(f"P{pid_n:03d}", dist, "LS6", "North Leeds", "HMO (house in multiple occupation)", n_rooms, "L004", r, gas=True)
    p["hmo"] = True
    properties.append(p)
    for j in range(n_rooms):
        units.append({"id": f"U{len(units) + 1:04d}", "property": p["id"], "name": f"Room {j + 1}", "bedrooms": 1,
                      "market_rent": r5(520 + R("room", p["id"], j).randint(0, 26) * 5)})

TYPES_H = [("Terraced house", 2, 0.30), ("Terraced house", 3, 0.20), ("Semi-detached house", 3, 0.25),
           ("Semi-detached house", 4, 0.08), ("Detached house", 4, 0.05), ("Back-to-back terrace", 2, 0.12)]
TYPES_F = [("Flat", 1, 0.45), ("Flat", 2, 0.45), ("Studio", 0, 0.10)]
dist_w = [(d, w) for d, _, _, w, _ in DISTRICTS]
tot_w = sum(w for _, w in dist_w)
singles = []
for i in range(TARGET_SINGLES):
    pid_n += 1
    r = R("prop", pid_n)
    x = r.random() * tot_w
    for dd in DISTRICTS:
        x -= dd[3]
        if x <= 0:
            break
    dist, pc, port, _, house_share = dd
    if r.random() < house_share:
        t = r.random()
        for kind, beds, w in TYPES_H:
            t -= w
            if t <= 0:
                break
        p = new_prop(f"P{pid_n:03d}", dist, pc, port, kind, beds, None, r)
    else:
        t = r.random()
        for kind, beds, w in TYPES_F:
            t -= w
            if t <= 0:
                break
        blk = BLOCKS.get(pc)
        if blk and r.random() < 0.7:
            addr1 = f"Flat {r.randint(1, 9)}{r.randint(0, 3)}{r.randint(1, 9)}, {r.choice(blk)}" if port == "City Centre" else None
            if addr1:
                addr1 = f"Apartment {r.randint(1, 120)}, {r.choice(blk)}"
            p = new_prop(f"P{pid_n:03d}", dist, pc, port, "Apartment" if addr1 else kind, beds, None, r, addr1=addr1, block=bool(addr1))
            if addr1:
                p["gas"] = False
        else:
            st, postcode = street_for(r, dist, pc)
            p = new_prop(f"P{pid_n:03d}", dist, pc, port, kind, beds, None, r,
                         addr1=f"Flat {r.choice(['1', '2', '3', 'A', 'B', 'C'])}, {r.randint(1, 160)} {st}")
            p["postcode"] = postcode
    properties.append(p)
    singles.append(p)
    base = {0: 720, 1: 850, 2: 1050, 3: 1300, 4: 1650}[min(p["bedrooms"], 4)]
    if port == "City Centre" and p["type"] in ("Flat", "Apartment", "Studio"):
        base += 90
    if dist in ("Roundhay", "Alwoodley", "Adel", "Horsforth", "Chapel Allerton"):
        base += 120
    if dist in ("Harehills", "Beeston", "Armley", "Holbeck"):
        base -= 110
    if p["type"] == "Back-to-back terrace":
        base -= 80
    units.append({"id": f"U{len(units) + 1:04d}", "property": p["id"], "name": "", "bedrooms": p["bedrooms"],
                  "market_rent": r5((base + r.randint(-10, 14) * 10) * 1.06)})
# unique addresses
seen = set()
for p in properties:
    while (p["address1"], p["postcode"]) in seen:
        p["address1"] = p["address1"].split(" ", 1)[0] + "A " + p["address1"].split(" ", 1)[1] if not p["address1"][0].isdigit() else f"{int(p['address1'].split(' ', 1)[0]) + 1} {p['address1'].split(' ', 1)[1]}"
    seen.add((p["address1"], p["postcode"]))

# assign singles to landlords: portfolio landlords first, then individuals
r_assign = R("assign")
order = list(singles)
r_assign.shuffle(order)
it = iter(order)
for code, kind, name, firsts, lvl, rate, nprops, dom in PORTFOLIO_LL:
    take = 0
    while take < nprops:
        p = next(it)
        if code == "L001" and p["type"] in ("Studio",):
            continue
        p["landlord"] = code
        take += 1
rest = [p for p in singles if p["landlord"] is None]
k = 11
i = 0
while i < len(rest):
    r = R("indiv", k)
    n = 1 if r.random() < 0.62 else 2 if r.random() < 0.7 else 3
    sex = r.choice("FM")
    first, last, _ = person(r, sex)
    kind = "couple" if r.random() < 0.22 else "person"
    if kind == "couple":
        f2, _, _ = person(r, "F" if sex == "M" else "M")
        ll = mk_landlord(f"L{k:03d}", "couple", last, (first, f2), "Fully managed" if r.random() < 0.85 else "Rent collection", "0.14", None)
    elif r.random() < 0.08:
        nm = f"{r.choice(STREET_A)} {r.choice(['Property', 'Homes', 'Lettings', 'Estates', 'Residential'])} Ltd"
        ll = mk_landlord(f"L{k:03d}", "company", nm, None, "Fully managed", "0.14", nm.split()[0].lower() + "-" + nm.split()[1].lower() + ".co.uk")
    else:
        ll = mk_landlord(f"L{k:03d}", "person", last, (first,), "Fully managed" if r.random() < 0.85 else "Rent collection", "0.14", None)
    if ll["service"] == "Rent collection":
        ll["commission_rate"] = "0.09"
    landlords.append(ll)
    for p in rest[i:i + n]:
        p["landlord"] = ll["code"]
    i += n
    k += 1
LL = {l["code"]: l for l in landlords}
PROP = {p["id"]: p for p in properties}
for u in units:
    PROP[u["property"]]["units"] += 1
    p = PROP[u["property"]]
    u["arthur_ref"] = f"UNT-{30000 + int(u['id'][1:]) * 2:05d}"
    u["label"] = (f"{u['name']}, " if u["name"] else "") + f"{p['address1']}, {p['postcode']}"
UNIT = {u["id"]: u for u in units}
UNITS_BY_PROP = defaultdict(list)
for u in units:
    UNITS_BY_PROP[u["property"]].append(u)

# ---------------------------------------------------------------- tenants and tenancies
tenants, tenancies = [], []
TEN_N = [0]


def new_tenant(r, student=False, sex=None):
    TEN_N[0] += 1
    first, last, sex = person(r, sex)
    t = {"id": f"T{TEN_N[0]:05d}", "arthur_id": f"TEN-{50000 + TEN_N[0] * 3 + r.randint(0, 2):05d}", "title": "",
         "first_name": first, "last_name": last, "email": pmail(r, first, last), "mobile": mobile(r),
         "student": student, "guarantor": "", "guarantor_email": "", "payer_name": ""}
    t["title"] = r.choice(["Ms", "Miss", "Mrs"]) if sex == "F" else "Mr"
    if student:
        gf, _, _ = person(r)
        t["guarantor"] = f"{gf} {last}"
        t["guarantor_email"] = pmail(r, gf, last)
    tenants.append(t)
    return t


TNC_N = [0]


def new_tenancy(unit, start, rent, tenants_, r, kind, deposit=None, end=None, note=""):
    TNC_N[0] += 1
    due = min(start.day, 28)
    wk = m2(Decimal(rent) * 12 / 52)
    dep = deposit if deposit is not None else (r5(wk * 5 - 2) if start >= D(2019, 6, 1) else r5(wk * 6))
    if dep > wk * 5 and start >= D(2019, 6, 1):
        dep -= 5
    tn = {"id": f"TNC-{70000 + TNC_N[0] * 7 + r.randint(0, 6):05d}", "unit": unit["id"], "property": unit["property"],
          "start": start, "end": end, "type": kind, "rent": Decimal(rent), "rent_at_start": Decimal(rent),
          "due_day": due, "deposit": dep, "tenants": [t["id"] for t in tenants_], "lead": tenants_[0]["id"],
          "status": "", "notice_given": None, "note": note, "behaviour": "ontime", "last_increase": None,
          "agreement_rent": Decimal(rent), "negotiator": r.choice(NEG)}
    tenancies.append(tn)
    return tn


TEN = {}
for u in units:
    p = PROP[u["property"]]
    r = R("tn0", u["id"])
    if p["hmo"]:
        # student room: current academic year from Sep 2025, ends at end of June/July 2026 (tenant notice)
        t = new_tenant(r, student=True)
        start = D(2025, 9, r.choice([1, 1, 6, 13]))
        tn = new_tenancy(u, start, u["market_rent"] - 10, [t], r, "AST (converted 01/05/2026)")
        continue
    if r.random() < 0.035:
        continue  # vacant at 30/04/2026
    yrs = r.choice([0, 0, 1, 1, 1, 2, 2, 3, 4, 5, 6, 8])
    start = D(2026 - yrs - 1 if yrs else 2025, r.randint(1, 12), r.randint(1, 28))
    if start > D(2026, 4, 20):
        start = D(2025, start.month, start.day)
    n = 1 if u["bedrooms"] <= 1 and r.random() < 0.7 else min(max(1, u["bedrooms"]), r.choice([1, 2, 2, 2, 3, 4]))
    ts = [new_tenant(r) for _ in range(n)]
    age_factor = Decimal(1) - Decimal("0.035") * Decimal(min(yrs, 6))
    rent = r5(u["market_rent"] * age_factor)
    tn = new_tenancy(u, start, rent, ts, r, "AST (converted 01/05/2026)")
    if yrs >= 1:
        tn["last_increase"] = D(2025, r.randint(3, 12), tn["due_day"]) if r.random() < 0.45 else None

# ---------------------------------------------------------------- period events: endings, new lets, reviews
def active(tn, d):
    return tn["start"] <= d and (tn["end"] is None or tn["end"] >= d)


def period_end_before(tn, d):
    """Last day of a rent period: day before a due date, on or after d."""
    for dd in due_dates(tn["due_day"], d, d + TD(days=62)):
        if dd > d:
            return dd - TD(days=1)
    return d


new_lets = []
for u in units:
    p = PROP[u["property"]]
    r = R("cycle", u["id"])
    cur = [t for t in tenancies if t["unit"] == u["id"]]
    tn = cur[0] if cur else None
    if p["hmo"]:
        if r.random() < 0.72:
            # student leaves at end of June/July; new student from August/September
            notice = D(2026, r.choice([4, 5]), r.randint(1, 28))
            tn["notice_given"] = notice
            tn["end"] = period_end_before(tn, notice + TD(days=61))
            start = D(2026, r.choice([8, 9, 9]), r.choice([1, 1, 6, 13]))
            t = new_tenant(r, student=True)
            nt = new_tenancy(u, start, r5(u["market_rent"] + 15), [t], r, "Assured periodic (written statement)")
            new_lets.append(nt)
        continue
    if tn is None:
        start = D(2026, r.choice([5, 6, 6, 7]), r.randint(1, 28))
        n = 1 if u["bedrooms"] <= 1 else r.choice([1, 2, 2, 3])
        nt = new_tenancy(u, start, r5(u["market_rent"]), [new_tenant(r) for _ in range(n)], r, "Assured periodic (written statement)")
        new_lets.append(nt)
        continue
    if r.random() < 0.155:
        notice = D(2026, r.choice([4, 5, 6, 7, 8, 9]), r.randint(1, 28))
        tn["notice_given"] = notice
        tn["end"] = period_end_before(tn, notice + TD(days=61))
        if tn["end"] < SIM_START:
            tn["end"] = SIM_START + TD(days=r.randint(10, 25))
        void = r.randint(9, 45)
        start = tn["end"] + TD(days=void)
        if start <= P_END - TD(days=3):
            n = 1 if u["bedrooms"] <= 1 else r.choice([1, 2, 2, 3])
            nt = new_tenancy(u, start, r5(u["market_rent"] * Decimal("1.04")), [new_tenant(r) for _ in range(n)], r,
                             "Assured periodic (written statement)")
            new_lets.append(nt)

for tn in tenancies:
    if tn["start"] >= RRA:
        tn["type"] = "Assured periodic (written statement)"

# rent reviews (Section 13): tenancies running > 12 months and no increase in the last 12 months
rent_reviews = []
RR_N = [0]


def add_review(tn, served, new_rent, arthur_rent=None, note="", valid=True, invalid_reason="", effective=None,
               tenant_pays=None, served_by="email"):
    RR_N[0] += 1
    if effective is None:
        cands = [d for d in due_dates(tn["due_day"], served + TD(days=61), served + TD(days=120)) if d >= add_m(served, 2)]
        effective = cands[0]
    rr = {"id": f"S13-{RR_N[0]:04d}", "tenancy": tn["id"], "unit": tn["unit"], "property": tn["property"],
          "served": served, "effective": effective, "old_rent": tn["rent"], "new_rent": Decimal(new_rent),
          "arthur_new_rent": Decimal(arthur_rent if arthur_rent is not None else new_rent),
          "tenant_pays": Decimal(tenant_pays if tenant_pays is not None else (arthur_rent if arthur_rent is not None else new_rent)),
          "served_by": served_by, "valid": valid, "invalid_reason": invalid_reason, "note": note,
          "landlord_approved": served - TD(days=R("rr", tn["id"]).randint(3, 12)), "previous_increase": tn["last_increase"]}
    rent_reviews.append(rr)
    return rr


cands = [t for t in tenancies if t["start"] < D(2025, 6, 1) and t["end"] is None and not PROP[t["property"]]["hmo"]
         and (t["last_increase"] is None or t["last_increase"] < D(2025, 7, 1))]
for tn in cands:
    r = R("review", tn["id"])
    if r.random() < 0.27:
        served = D(2026, r.choice([6, 6, 7, 7, 8, 8, 9, 10, 11]), r.randint(1, 28))
        if served > P_END:
            continue
        u = UNIT[tn["unit"]]
        target = min(u["market_rent"], tn["rent"] * Decimal("1.07"))
        new = max(r5(tn["rent"] * Decimal("1.03")), r5(target))
        if new <= tn["rent"]:
            new = tn["rent"] + 25
        add_review(tn, served, new, served_by="email" if r.random() < 0.62 else "post")

# ---------------------------------------------------------------- traps on tenancies and reviews
rv_by_t = {rv["tenancy"]: rv for rv in rent_reviews}
eff_in = [rv for rv in rent_reviews if P_START <= rv["effective"] <= D(2026, 10, 31)]
# R1: Arthur rent differs from the notice (notice 1,025-type; Arthur entered +25)
TR = {}
rv = eff_in[3]
rv["arthur_new_rent"] = rv["new_rent"] + 25
rv["tenant_pays"] = rv["new_rent"]
rv["note"] = "Arthur updated with a different figure from the notice served"
TR["R1"] = rv["id"]
# R2: short notice (served 6 weeks before the effective date) -> invalid; tenant keeps paying the old rent
rv = eff_in[8]
tn = next(t for t in tenancies if t["id"] == rv["tenancy"])
eff = [d for d in due_dates(tn["due_day"], rv["served"] + TD(days=40), rv["served"] + TD(days=75))][0]
rv["effective"] = eff
rv["valid"] = False
rv["invalid_reason"] = f"Less than two months' notice ({(eff - rv['served']).days} days)"
rv["tenant_pays"] = rv["old_rent"]
TR["R2"] = rv["id"]
# R3: second increase within 12 months
rv = eff_in[14]
tn = next(t for t in tenancies if t["id"] == rv["tenancy"])
tn["last_increase"] = add_m(rv["effective"], -8)
rv["previous_increase"] = tn["last_increase"]
rv["valid"] = False
rv["invalid_reason"] = f"Previous increase took effect on {tn['last_increase'].strftime('%d/%m/%Y')}: less than 52 weeks"
TR["R3"] = rv["id"]
# R4: agreed lower rent by email after the tenant objected; Arthur keeps the notice figure
rv = eff_in[20]
rv["tenant_pays"] = rv["new_rent"] - 30
rv["note"] = f"Tenant objected; landlord agreed £{rv['new_rent'] - 30} by email; Arthur not updated"
TR["R4"] = rv["id"]
for rv in rent_reviews:
    tn = next(t for t in tenancies if t["id"] == rv["tenancy"])
    if rv["effective"] <= P_END:
        tn["last_increase"] = rv["effective"] if rv["valid"] else tn["last_increase"]

# A1: tenancy agreement rent differs from Arthur (typed wrong)
nl_sorted = sorted(new_lets, key=lambda t: (t["start"], t["id"]))
nl_sorted = [t for t in nl_sorted if t["start"] >= P_START]
tA1 = nl_sorted[11]
tA1["agreement_rent"] = tA1["rent"] + 45
TR["A1"] = tA1["id"]

# behaviours and arrears
for tn in tenancies:
    r = R("beh", tn["id"])
    x = r.random()
    tn["behaviour"] = "ontime" if x < 0.84 else "late" if x < 0.94 else "uc" if x < 0.97 else "partial"
    t0 = next(t for t in tenants if t["id"] == tn["lead"])
    if t0["student"]:
        tn["payer"] = t0["guarantor"]
    else:
        tn["payer"] = f"{t0['first_name']} {t0['last_name']}"
ARREARS = [t for t in tenancies if t["end"] is None and t["start"] < D(2026, 3, 1) and not PROP[t["property"]]["hmo"]]
for k, tn in enumerate(sorted(ARREARS, key=lambda t: t["id"])[5::41][:9]):
    tn["behaviour"] = "arrears"
    tn["arrears_from"] = D(2026, 7 + k % 4, 1)
    tn["arrears_kind"] = ["stop", "half", "skip_alt"][k % 3]

# ---------------------------------------------------------------- compliance certificates
certs = []
CERT_N = [0]


def add_cert(kind, asset_prop, asset_unit, issued, expiry, contractor, engineer="", result="Pass", extra=None, saved=True,
             arthur_updated=True, note=""):
    CERT_N[0] += 1
    r = R("cert", kind, asset_prop, asset_unit, issued)
    c = {"id": f"CRT-{CERT_N[0]:05d}", "type": kind, "property": asset_prop, "unit": asset_unit or "",
         "issued": issued, "expiry": expiry, "contractor": contractor, "engineer": engineer, "result": result,
         "serial": "", "rating": "", "score": "", "potential": "", "observations": "", "appliances": "",
         "saved_onedrive": saved, "arthur_updated": arthur_updated, "note": note, "in_period": P_START <= issued <= P_END,
         "works_order": ""}
    if kind == "Gas Safety Record":
        c["serial"] = f"{CON[contractor]['gas_safe_business']}-{r.randint(100000, 999999)}"
    elif kind == "EICR":
        c["serial"] = f"EICR-{issued.year}-{r.randint(10000, 99999)}"
    elif kind == "EPC":
        c["serial"] = "-".join(f"{r.randint(0, 9999):04d}" for _ in range(5))
    if extra:
        c.update(extra)
    certs.append(c)
    return c


def gas_appliances(p, r):
    boiler = r.choice(["Worcester Bosch Greenstar 30i (combi)", "Vaillant ecoTEC plus 832 (combi)", "Baxi 830 (combi)",
                       "Ideal Logic+ C30 (combi)", "Vaillant ecoTEC pro 28 (combi)", "Ideal Vogue S32 (system)",
                       "Worcester Bosch Greenstar 4000 25kW (combi)", "Glow-worm Energy 30c (combi)"])
    loc = r.choice(["Kitchen", "Kitchen cupboard", "Utility", "Loft", "Bathroom cupboard", "Landing cupboard"])
    out = [("Boiler", boiler, loc, "Room sealed", "Pass")]
    if r.random() < 0.5:
        out.append(("Hob", r.choice(["Gas hob 4-burner", "Cooker (gas hob, electric oven)", "Freestanding gas cooker"]), "Kitchen", "Flueless", "Pass"))
    if r.random() < 0.08:
        out.append(("Gas fire", r.choice(["Living flame fire", "Inset gas fire"]), "Living room", "Open flue", "Pass"))
    return out


gas_assets = [p for p in properties if p["gas"]]
GAS_CON = ["C01"] * 7 + ["C05", "C06"]
for p in gas_assets:
    r = R("gas", p["id"])
    exp = D(2026, 6, 1) + TD(days=r.randint(-30, 364))  # current expiry at 31/05/2026
    con = r.choice(GAS_CON)
    eng = r.choice(GAS_ENG[con])
    app = gas_appliances(p, r)
    add_cert("Gas Safety Record", p["id"], "", add_m(exp, -12) - TD(days=r.randint(0, 20)), exp, con, f"{eng[0]} ({eng[1]})",
             extra={"appliances": json.dumps(app)})

gas_by_prop = defaultdict(list)
for c in certs:
    gas_by_prop[c["property"]].append(c)


def occupied_on(prop_id, d):
    return [t for t in tenancies if t["property"] == prop_id and active(t, d)]


# renewals: booked 3-35 days before expiry; MOT-style (expiry + 1 year) if within 2 months
GAS_TRAPS = {}
gas_exp_in = sorted([gas_by_prop[p["id"]][0] for p in gas_assets if gas_by_prop[p["id"]][0]["expiry"] <= P_END + TD(days=30)],
                    key=lambda c: (c["expiry"], c["property"]))
occ_late = [c for c in gas_exp_in if D(2026, 10, 5) <= c["expiry"] <= P_END - TD(days=5) and occupied_on(c["property"], TODAY)
            and not PROP[c["property"]]["hmo"]]
hmo_c = [c for c in gas_exp_in if PROP[c["property"]]["hmo"]]
GAS_TRAPS["G1"] = occ_late[2]["property"]             # access refused by tenant, never done
GAS_TRAPS["G2"] = occ_late[7]["property"]             # contractor cancelled, not rebooked
GAS_TRAPS["G4"] = occ_late[11]["property"]            # renewed, but Arthur not updated
GAS_TRAPS["G5"] = occ_late[5]["property"]             # CP12 'At Risk' appliance, remedial open
# HMO with expiry in the period: make one HMO expire in November and not renewed
hmo_prop = [p for p in properties if p["hmo"]][1]
hc = gas_by_prop[hmo_prop["id"]][0]
hc["expiry"] = D(2026, 11, 18)
hc["issued"] = D(2025, 11, 12)
GAS_TRAPS["G3"] = hmo_prop["id"]                       # HMO, booking missed: 6 rooms affected
# vacant property with expired gas (void for refurbishment) - not a breach
void_c = [c for c in gas_exp_in if D(2026, 9, 1) <= c["expiry"] <= D(2026, 11, 1) and c["property"] not in GAS_TRAPS.values()
          and not occupied_on(c["property"], TODAY) and not PROP[c["property"]]["hmo"]]
GAS_TRAPS["G6"] = void_c[0]["property"] if void_c else None

for p in gas_assets:
    c0 = gas_by_prop[p["id"]][0]
    r = R("gasrenew", p["id"])
    if c0["expiry"] > P_END + TD(days=35):
        continue
    if p["id"] in (GAS_TRAPS["G1"], GAS_TRAPS["G2"], GAS_TRAPS["G3"], GAS_TRAPS["G6"]):
        continue
    issued = c0["expiry"] - TD(days=r.randint(3, 35))
    if p["id"] == GAS_TRAPS["G4"]:
        issued = c0["expiry"] - TD(days=4)
    if issued > P_END:
        continue  # due in December/January, not yet done at 30/11
    issued = next_bd(issued)
    if issued > P_END:
        continue
    new_exp = c0["expiry"] + TD(days=365) if (c0["expiry"] - issued).days <= 61 else issued + TD(days=365)
    con = c0["contractor"] if r.random() < 0.85 else r.choice(GAS_CON)
    eng = r.choice(GAS_ENG[con])
    app = json.loads(c0["appliances"])
    res = "Pass"
    note = ""
    if p["id"] == GAS_TRAPS["G5"]:
        app = app + [("Gas fire", "Inset gas fire", "Living room", "Open flue", "AR - At Risk: spillage test failed, turned off with consent")] \
            if not any(a[0] == "Gas fire" for a in app) else [(a[0], a[1], a[2], a[3], "AR - At Risk: spillage test failed, turned off with consent") if a[0] == "Gas fire" else a for a in app]
        res = "Pass with defects (AR)"
        note = "Gas fire At Risk; remedial works order still open at 30/11/2026"
    add_cert("Gas Safety Record", p["id"], "", issued, new_exp, con, f"{eng[0]} ({eng[1]})", result=res,
             extra={"appliances": json.dumps(app)}, arthur_updated=p["id"] != GAS_TRAPS["G4"], note=note)
# duplicate filing of one CP12 (two folders)
# EICR: due every 5 years (some 3); EPC 10 years
EL_CON = ["C03", "C03", "C03", "C07"]
for p in properties:
    assets = [(p["id"], u["id"]) for u in UNITS_BY_PROP[p["id"]]] if p["id"] == "P001" else [(p["id"], "")]
    for pid, uid in assets:
        r = R("eicr", pid, uid)
        yrs = 5 if r.random() < 0.85 else 3
        due = D(2026, 6, 1) + TD(days=r.randint(-20, 365 * yrs - 30))
        con = r.choice(EL_CON)
        add_cert("EICR", pid, uid, add_m(due, -12 * yrs), due, con, CON[con]["contact"], "Satisfactory",
                 extra={"observations": "C3 x2", "potential": f"{yrs} years"})
        r2 = R("epc", pid, uid)
        exp = D(2026, 6, 1) + TD(days=r2.randint(-40, 3650))
        rating = p["epc_rating"]
        score = {"B": r2.randint(81, 91), "C": r2.randint(69, 80), "D": r2.randint(55, 68), "E": r2.randint(39, 54),
                 "F": r2.randint(21, 38)}[rating]
        add_cert("EPC", pid, uid, add_m(exp, -120), exp, "C13", "", rating,
                 extra={"rating": rating, "score": score, "potential": "C" if rating in "DEF" else "B"})
certs_by = defaultdict(list)
for c in certs:
    certs_by[(c["type"], c["property"], c["unit"])].append(c)

EICR_TRAPS = {}
eicr_due = sorted([v[0] for k, v in certs_by.items() if k[0] == "EICR" and v[0]["expiry"] <= P_END], key=lambda c: (c["expiry"], c["property"], c["unit"]))
occ_eicr = [c for c in eicr_due if occupied_on(c["property"], TODAY) and c["property"] != "P001" and D(2026, 8, 1) <= c["expiry"] <= D(2026, 10, 15)]
EICR_TRAPS["E2"] = occ_eicr[1]["property"]   # expired, nothing booked
for c0 in eicr_due:
    if c0["property"] == EICR_TRAPS["E2"]:
        continue
    r = R("eicrrenew", c0["property"], c0["unit"])
    issued = next_bd(c0["expiry"] - TD(days=r.randint(5, 40)))
    if issued > P_END:
        continue
    con = c0["contractor"]
    add_cert("EICR", c0["property"], c0["unit"], issued, add_m(issued, 60), con, CON[con]["contact"], "Satisfactory",
             extra={"observations": r.choice(["None", "C3 x1", "C3 x2", "C3 x3", "C3 x1, FI x0"]), "potential": "5 years"})
renew_eicr = [c for c in certs if c["type"] == "EICR" and c["in_period"] and c["property"] != "P001"
              and occupied_on(c["property"], c["issued"])]
e1 = renew_eicr[len(renew_eicr) // 3]
e1["result"] = "Unsatisfactory"
e1["observations"] = "C2 x2 (no RCD protection to socket circuits; damaged accessory in kitchen), C3 x1"
e1["note"] = "Remedial works required within 28 days; works order still open at 30/11/2026"
EICR_TRAPS["E1"] = e1["property"]
EICR_TRAPS["E1_cert"] = e1["id"]
# a second unsatisfactory one, fixed in time (control case)
e1b = renew_eicr[2 * len(renew_eicr) // 3]
e1b["result"] = "Unsatisfactory"
e1b["observations"] = "C2 x1 (no main protective bonding to gas pipework), C3 x2"
e1b["note"] = "Remedial completed within 28 days; satisfactory completion certificate filed"
EICR_TRAPS["E1b"] = e1b["property"]
EICR_TRAPS["E1b_cert"] = e1b["id"]

# EPC: renewals for expired ones where a new let happens (needed before marketing) and some renewals in period
EPC_TRAPS = {}
nl_props = {t["property"] for t in new_lets if t["start"] >= P_START}
for k, v in sorted(certs_by.items()):
    if k[0] != "EPC":
        continue
    c0 = v[0]
    if c0["expiry"] > P_END:
        continue
    r = R("epcrenew", *k)
    need = k[1] in nl_props or r.random() < 0.5
    if not need:
        continue
    issued = next_bd(c0["expiry"] - TD(days=r.randint(-10, 30)))
    if issued > P_END:
        continue
    add_cert("EPC", c0["property"], c0["unit"], issued, add_m(issued, 120), "C13", "Greenleaf Energy Assessments",
             c0["rating"], extra={"rating": c0["rating"], "score": c0["score"], "potential": c0["potential"]})
# P1: an F-rated EPC at a property let in the period (MEES breach)
p1_t = [t for t in nl_sorted if PROP[t["property"]]["type"] in ("Terraced house", "Back-to-back terrace") and t["start"] >= D(2026, 8, 1)][2]
P1 = p1_t["property"]
for c in certs:
    if c["type"] == "EPC" and c["property"] == P1:
        c["rating"] = c["result"] = "F"
        c["score"] = 34
        c["potential"] = "C"
PROP[P1]["epc_rating"] = "F"
PROP[P1]["built"] = "pre-1900"
EPC_TRAPS["P1"] = P1
# P2: EPC expired before the property was re-let, never renewed
p2_t = [t for t in nl_sorted if t["property"] != P1 and t["start"] >= D(2026, 7, 1) and not PROP[t["property"]]["hmo"]][6]
P2 = p2_t["property"]
for c in [c for c in certs if c["type"] == "EPC" and c["property"] == P2]:
    if c["in_period"]:
        certs.remove(c)
for c in certs:
    if c["type"] == "EPC" and c["property"] == P2:
        c["expiry"] = p2_t["start"] - TD(days=47)
        c["issued"] = add_m(c["expiry"], -120)
EPC_TRAPS["P2"] = P2

# duplicate CP12 filed twice
dup_cert = [c for c in certs if c["type"] == "Gas Safety Record" and c["in_period"]][17]
dup_cert["note"] = "Saved twice in OneDrive (property folder and 'Gas certs - to file')"

# ---------------------------------------------------------------- deposits
deposits = []
DEP_N = [0]
for tn in tenancies:
    if tn["start"] < SIM_START:
        r = R("depold", tn["id"])
        deposits.append({"tenancy": tn["id"], "amount": tn["deposit"], "received": tn["start"] - TD(days=r.randint(1, 6)),
                         "protected": tn["start"] + TD(days=r.randint(3, 20)), "scheme_ref": f"SHD-{tn['start'].year % 100:02d}-{r.randint(1000000, 9999999)}",
                         "pi_served": None, "certificate_amount": tn["deposit"],
                         "status": "Protected", "trap": "", "in_period": False})
        deposits[-1]["pi_served"] = deposits[-1]["protected"] + TD(days=r.randint(0, 3))
        continue
    r = R("dep", tn["id"])
    rec = max(SIM_START, tn["start"] - TD(days=r.randint(1, 7)))
    prot = next_bd(rec + TD(days=r.randint(2, 16)))
    deposits.append({"tenancy": tn["id"], "amount": tn["deposit"], "received": rec, "protected": prot,
                     "scheme_ref": f"SHD-26-{r.randint(1000000, 9999999)}", "pi_served": prot,
                     "certificate_amount": tn["deposit"], "status": "Protected", "trap": "", "in_period": rec >= P_START})
DEPO = {d["tenancy"]: d for d in deposits}
dp = [DEPO[t["id"]] for t in nl_sorted if DEPO[t["id"]]["in_period"] and t["id"] != tA1["id"] and not PROP[t["property"]]["hmo"]]
DEP_TRAPS = {}
d = dp[4]
d["protected"] = d["received"] + TD(days=41)
d["pi_served"] = d["protected"]
d["trap"] = "D1 late protection (41 days)"
DEP_TRAPS["D1"] = d["tenancy"]
d = dp[13]
d["protected"] = None
d["pi_served"] = None
d["scheme_ref"] = ""
d["status"] = "Not protected"
d["trap"] = "D2 never protected: still in the client account"
DEP_TRAPS["D2"] = d["tenancy"]
d = dp[21]
d["pi_served"] = None
d["trap"] = "D3 prescribed information never served"
DEP_TRAPS["D3"] = d["tenancy"]
d = dp[27]
tn = next(t for t in tenancies if t["id"] == d["tenancy"])
wk = m2(tn["rent"] * 12 / 52)
tn["deposit"] = r5(wk * 6)
d["amount"] = d["certificate_amount"] = tn["deposit"]
d["trap"] = f"D4 deposit above the 5-week cap (cap {m2(wk * 5)})"
DEP_TRAPS["D4"] = d["tenancy"]
d = dp[33]
d["certificate_amount"] = d["amount"] - 100
d["trap"] = "D5 certificate amount £100 lower than the deposit received"
DEP_TRAPS["D5"] = d["tenancy"]

# ---------------------------------------------------------------- Fixflo: issues, works orders, contractor invoices
issues, works, cinv = [], [], []
ISS_N, WO_N, INV_N = [0], [0], defaultdict(int)
CATS = [("Plumbing", ["Leaking kitchen tap", "Toilet not flushing properly", "Blocked bathroom sink", "Leak under kitchen sink",
                      "Shower drain slow", "Dripping overflow pipe outside", "Toilet cistern constantly running"], ["C04", "C02"], (68, 240)),
        ("Heating & hot water", ["No hot water", "Boiler losing pressure", "Radiator cold at the top", "Boiler showing F28 fault",
                                 "Heating not coming on", "Thermostat not responding"], ["C01", "C06", "C01", "C06", "C05"], (85, 320)),
        ("Electrical", ["Kitchen sockets tripping", "Light fitting not working in hallway", "Extractor fan not working",
                        "Consumer unit trips at night", "Smoke alarm beeping", "Oven not heating"], ["C03", "C07"], (70, 260)),
        ("Damp & mould", ["Black mould in bathroom ceiling", "Damp patch on bedroom wall", "Condensation and mould on windows"],
         ["C14", "C02"], (180, 650)),
        ("Doors, windows & locks", ["Front door lock stiff", "Window won't close properly", "Lost keys - locked out",
                                    "Back door handle broken", "Window handle snapped"], ["C08", "C02"], (60, 210)),
        ("Appliances", ["Washing machine not draining", "Fridge freezer not cooling", "Dishwasher leaking"], ["C02"], (75, 380)),
        ("Roof & gutters", ["Water coming through ceiling after rain", "Gutter overflowing", "Slipped roof tiles"], ["C09"], (150, 900)),
        ("Pests", ["Mice in kitchen", "Wasp nest under eaves", "Ants in kitchen"], ["C11"], (85, 180)),
        ("General", ["Fence panel blown down", "Bathroom sealant mouldy", "Kitchen cupboard door hanging off", "Carpet trip hazard on stairs"],
         ["C02"], (60, 290))]
BIG_JOBS = [("Boiler replacement", "Heating & hot water", ["C01", "C06"], (2450, 3400)),
            ("Roof repair - replace slipped tiles and flashing", "Roof & gutters", ["C09"], (850, 2100)),
            ("Bathroom re-seal and replace extractor", "Damp & mould", ["C14"], (420, 980)),
            ("Rewire kitchen circuit and new consumer unit", "Electrical", ["C03", "C07"], (680, 1450)),
            ("Replace rotten back door and frame", "Doors, windows & locks", ["C02"], (520, 1100)),
            ("Damp proof course injection to rear wall", "Damp & mould", ["C14"], (900, 1900)),
            ("Replace kitchen worktop and sink unit", "General", ["C02"], (650, 1350))]


def con_vat(code):
    return CON[code]["vat_registered"]


def add_invoice(con, date, wo_ids, net, desc, prop, landlord, kind="job"):
    INV_N[con] += 1
    c = CON[con]
    r = R("cinv", con, INV_N[con])
    base = {"C01": 4400, "C02": 9100, "C03": 2200, "C04": 310, "C05": 1180, "C06": 6050, "C07": 1900, "C08": 870,
            "C09": 2310, "C10": 120, "C11": 3300, "C12": 640, "C13": 215, "C14": 1450}[con]
    num = base + INV_N[con] * (1 if c["invoicing"] == "monthly" else r.randint(1, 3))
    vat = m2(net * VAT) if con_vat(con) else Z
    inv = {"id": f"CI-{len(cinv) + 1:05d}", "contractor": con, "number": "", "date": date, "works_orders": wo_ids, "net": m2(net),
           "vat": vat, "gross": m2(net) + vat, "description": desc, "property": prop, "landlord": landlord, "kind": kind,
           "received": date + TD(days=r.randint(0, 4)), "paid": None, "deducted": [], "trap": "", "lines": []}
    pref = {"C01": "AHG-", "C02": "KPM", "C03": "BW-", "C04": "", "C05": "HBC", "C06": "WHS-INV-", "C07": "SC", "C08": "",
            "C09": "RR", "C10": "SCL-", "C11": "PA", "C12": "IH-", "C13": "GEA", "C14": "DDN-"}[con]
    inv["number"] = f"{pref}{num:05d}" if pref.endswith("-") or pref == "" else f"{pref}{num}"
    if pref == "":
        inv["number"] = str(num)
    cinv.append(inv)
    return inv


def manager_for(prop_id):
    return PM[PROP[prop_id]["portfolio"]]


def add_issue(prop_id, unit_id, reported, cat, title, priority, reporter):
    ISS_N[0] += 1
    iss = {"id": f"FX-{100000 + ISS_N[0] * 3:06d}", "property": prop_id, "unit": unit_id, "created": reported, "category": cat,
           "title": title, "priority": priority, "reported_by": reporter, "status": "", "assigned": manager_for(prop_id)}
    issues.append(iss)
    return iss


def add_wo(iss, con, created, quote, approved, status, completed, inv_amount, needs_approval=False, approval=None, note=""):
    WO_N[0] += 1
    w = {"id": f"WO-{50000 + WO_N[0]}", "issue": iss["id"] if iss else "", "property": iss["property"] if iss else "",
         "contractor": con, "created": created, "quote": quote, "approved_amount": approved, "needs_approval": needs_approval,
         "landlord_approval": approval, "status": status, "completed": completed, "invoice_amount": inv_amount,
         "invoice": "", "note": note, "category": iss["category"] if iss else "", "title": iss["title"] if iss else ""}
    works.append(w)
    return w


# repairs
for u in units:
    p = PROP[u["property"]]
    r = R("repairs", u["id"])
    n = sum(1 for _ in range(4) if r.random() < 0.27)
    for j in range(n):
        rr = R("rep", u["id"], j)
        rep = SIM_START + TD(days=rr.randint(0, (P_END - SIM_START).days))
        occ = [t for t in tenancies if t["unit"] == u["id"] and active(t, rep)]
        if not occ:
            continue
        lead = next(t for t in tenants if t["id"] == occ[0]["lead"])
        cat, titles, cons, (lo, hi) = rr.choices(CATS, weights=[24, 21, 13, 10, 12, 8, 4, 3, 7])[0]
        title = rr.choice(titles)
        prio = "Emergency" if ("No hot water" in title or "locked out" in title or "ceiling" in title) else rr.choice(["Urgent", "Routine", "Routine"])
        iss = add_issue(p["id"], u["id"], rep, cat, title, prio, f"{lead['first_name']} {lead['last_name']}")
        if rr.random() < 0.12:
            iss["status"] = rr.choice(["Closed - no action", "Closed - tenant resolved", "Closed - tenant damage recharged"])
            continue
        con = rr.choice(cons)
        if LL[p["landlord"]]["service"] == "Rent collection":
            iss["status"] = "Passed to landlord"
            continue
        created = rep + TD(days=rr.randint(0, 2))
        net = m2(rr.randint(lo, hi))
        days = {"Emergency": rr.randint(0, 1), "Urgent": rr.randint(1, 5), "Routine": rr.randint(3, 20)}[prio]
        done = created + TD(days=days)
        if done > P_END:
            iss["status"] = "Works order raised"
            add_wo(iss, con, created, None, net, "Assigned", None, None)
            continue
        iss["status"] = "Completed"
        add_wo(iss, con, created, None, net, "Completed", done, net)
# big jobs with quotes and landlord approvals
fm_props = [p for p in properties if LL[p["landlord"]]["service"] == "Fully managed" and p["id"] != "P001"]
r_big = R("bigjobs")
big_props = r_big.sample(fm_props, 44)
for k, p in enumerate(sorted(big_props, key=lambda x: x["id"])):
    rr = R("big", p["id"])
    title, cat, cons, (lo, hi) = rr.choice(BIG_JOBS)
    rep = SIM_START + TD(days=rr.randint(5, (P_END - SIM_START).days - 20))
    u = UNITS_BY_PROP[p["id"]][0]
    occ = [t for t in tenancies if t["unit"] == u["id"] and active(t, rep)]
    reporter = "Inspection" if not occ else (lambda l: f"{l['first_name']} {l['last_name']}")(next(t for t in tenants if t["id"] == occ[0]["lead"]))
    iss = add_issue(p["id"], u["id"], rep, cat, title, "Urgent" if "Boiler" in title or "Roof" in title else "Routine", reporter)
    con = rr.choice(cons)
    q = m2(rr.randint(lo, hi))
    created = rep + TD(days=rr.randint(1, 4))
    appr = created + TD(days=rr.randint(1, 6))
    done = appr + TD(days=rr.randint(3, 21))
    if done > P_END:
        iss["status"] = "Works order raised"
        add_wo(iss, con, created, q, q, "Approved - booked", None, None, True, appr)
        continue
    iss["status"] = "Completed"
    add_wo(iss, con, created, q, q, "Completed", done, q, True, appr)
# compliance jobs: gas checks, EICR, EPC as works orders
COMP_PRICE = {"Gas Safety Record": (Decimal("72.00"), Decimal("85.00")), "EICR": (Decimal("165.00"), Decimal("210.00")),
              "EPC": (Decimal("75.00"), Decimal("75.00"))}
for c in [c for c in certs if c["in_period"] or (SIM_START <= c["issued"] < P_START)]:
    p = PROP[c["property"]]
    lo, hi = COMP_PRICE[c["type"]]
    price = lo if (p["type"] in ("Flat", "Apartment", "Studio") or c["unit"]) else hi
    if c["type"] == "Gas Safety Record" and p["hmo"]:
        price = Decimal("95.00")
    iss = add_issue(p["id"], c["unit"] or UNITS_BY_PROP[p["id"]][0]["id"], c["issued"] - TD(days=R("cj", c["id"]).randint(10, 30)),
                    "Compliance", {"Gas Safety Record": "Annual gas safety check (CP12)", "EICR": "Electrical inspection (EICR)",
                                   "EPC": "Energy Performance Certificate"}[c["type"]], "Planned", "Compliance (R. Moore)")
    iss["status"] = "Completed"
    iss["assigned"] = "cb08"
    w = add_wo(iss, c["contractor"], iss["created"], None, price, "Completed", c["issued"], price, note=c["id"])
    c["works_order"] = w["id"]
# inventories for new lets (check-in)
for tn in tenancies:
    if tn["start"] >= SIM_START and tn["start"] <= P_END:
        p = PROP[tn["property"]]
        if LL[p["landlord"]]["service"] != "Fully managed":
            continue
        rr = R("inv", tn["id"])
        price = m2({0: 95, 1: 110, 2: 125, 3: 145, 4: 165}[min(UNIT[tn["unit"]]["bedrooms"], 4)])
        iss = add_issue(p["id"], tn["unit"], tn["start"] - TD(days=5), "Inventory", "Check-in inventory and schedule of condition", "Planned", "Lettings")
        iss["status"] = "Completed"
        add_wo(iss, "C12", iss["created"], None, price, "Completed", tn["start"] - TD(days=rr.randint(0, 2)), price)

# remedial jobs for traps
e1c = next(c for c in certs if c["id"] == EICR_TRAPS["E1_cert"])
iss = add_issue(e1c["property"], UNITS_BY_PROP[e1c["property"]][0]["id"], e1c["issued"] + TD(days=1), "Electrical",
                "EICR remedials C2 - RCD protection and kitchen accessory", "Urgent", "Compliance (R. Moore)")
iss["status"] = "Works order raised"
iss["assigned"] = "cb08"
wE1 = add_wo(iss, e1c["contractor"], e1c["issued"] + TD(days=2), Decimal("485.00"), None, "Quote submitted - awaiting landlord approval", None, None, True, None,
             note="E1 remedials outstanding")
e1bc = next(c for c in certs if c["id"] == EICR_TRAPS["E1b_cert"])
iss = add_issue(e1bc["property"], UNITS_BY_PROP[e1bc["property"]][0]["id"], e1bc["issued"] + TD(days=1), "Electrical",
                "EICR remedials C2 - main protective bonding", "Urgent", "Compliance (R. Moore)")
iss["status"] = "Completed"
add_wo(iss, e1bc["contractor"], e1bc["issued"] + TD(days=1), None, Decimal("145.00"), "Completed", e1bc["issued"] + TD(days=12), Decimal("145.00"),
       note="E1b remedials done in time")
g5c = [c for c in certs if c["property"] == GAS_TRAPS["G5"] and c["in_period"]][0]
iss = add_issue(g5c["property"], UNITS_BY_PROP[g5c["property"]][0]["id"], g5c["issued"], "Heating & hot water",
                "Gas fire condemned (At Risk) - remove or repair", "Urgent", "Compliance (R. Moore)")
iss["status"] = "Works order raised"
wG5 = add_wo(iss, g5c["contractor"], g5c["issued"] + TD(days=1), Decimal("340.00"), None, "Quote submitted - awaiting landlord approval", None, None, True, None,
             note="G5 remedial open")
# gas G1/G2/G3 booking attempts (works orders open / cancelled)
for key, st in (("G1", "No access - tenant refused"), ("G2", "Cancelled by contractor"), ("G3", "Not booked")):
    pid = GAS_TRAPS[key]
    c0 = gas_by_prop[pid][0]
    if key == "G3":
        continue
    iss = add_issue(pid, UNITS_BY_PROP[pid][0]["id"], c0["expiry"] - TD(days=30), "Compliance", "Annual gas safety check (CP12)", "Planned",
                    "Compliance (R. Moore)")
    iss["status"] = "Open"
    iss["assigned"] = "cb08"
    add_wo(iss, c0["contractor"], iss["created"], None, Decimal("85.00"), st, None, None, note=key)

# ---- invoices: per job for small contractors, monthly schedules for C01-C03
works.sort(key=lambda w: (w["created"], w["id"]))
done_wos = [w for w in works if w["status"] == "Completed"]
# C2: completed works orders never invoiced
no_inv = [w for w in done_wos if w["contractor"] in ("C04", "C02", "C08") and P_START <= w["completed"] <= D(2026, 10, 31)
          and w["category"] not in ("Compliance", "Inventory")]
C2 = [no_inv[7]["id"], no_inv[23]["id"], no_inv[41]["id"]]
for wid in C2:
    w = next(x for x in works if x["id"] == wid)
    w["status"] = "Completed - awaiting invoice"
    w["invoice_amount"] = None
    w["note"] = "C2 no invoice received"
# C4: invoice over the quote
big_done = [w for w in done_wos if w["needs_approval"]]
wC4 = big_done[5]
wC4["invoice_amount"] = m2(wC4["quote"] * Decimal("1.35"))
wC4["note"] = "C4 invoice above approved quote, no variation approved"
# C3: over-limit job with no landlord approval
small = [w for w in done_wos if not w["needs_approval"] and w["category"] in ("Plumbing", "General", "Damp & mould")
         and P_START <= w["completed"] <= D(2026, 10, 20) and w["contractor"] in ("C04", "C14", "C02")]
wC3 = small[9]
wC3["approved_amount"] = Decimal("1240.00")
wC3["invoice_amount"] = Decimal("1240.00")
wC3["title"] = "Replace leaking hot water cylinder valves and pipework" if wC3["category"] == "Plumbing" else wC3["title"] + " - extended works"
wC3["note"] = "C3 over £300 + VAT limit, no quote and no landlord approval"
# over budget small jobs (invoice > approved) for persona C
for w in [x for x in done_wos if not x["needs_approval"] and x["category"] not in ("Compliance", "Inventory")][::37][:8]:
    if w["id"] in C2 or w is wC3:
        continue
    w["invoice_amount"] = m2(w["approved_amount"] * Decimal("1.22")) if w["invoice_amount"] else None
    w["note"] = (w["note"] + "; " if w["note"] else "") + "invoice over approved amount"

for w in works:
    if w["status"] != "Completed" or w["invoice_amount"] is None:
        continue
    if CON[w["contractor"]]["invoicing"] == "monthly":
        continue
    rr = R("winv", w["id"])
    d = w["completed"] + TD(days=rr.randint(0, 9))
    inv = add_invoice(w["contractor"], d, [w["id"]], w["invoice_amount"], w["title"], w["property"], PROP[w["property"]]["landlord"])
    w["invoice"] = inv["number"]
for con in [c["code"] for c in contractors if c["invoicing"] == "monthly"]:
    for (y, m) in SMONTHS:
        ws_ = [w for w in works if w["contractor"] == con and w["status"] == "Completed" and w["invoice_amount"] is not None
               and w["completed"] and (w["completed"].year, w["completed"].month) == (y, m)]
        if not ws_:
            continue
        d = month_end(y, m)
        net = sum(w["invoice_amount"] for w in ws_)
        inv = add_invoice(con, d, [w["id"] for w in ws_], net, f"Works completed {d.strftime('%B %Y')} - schedule attached", "", "", kind="monthly")
        vat_r = VAT if con_vat(con) else Z
        inv["lines"] = [{"wo": w["id"], "property": w["property"], "landlord": PROP[w["property"]]["landlord"], "net": w["invoice_amount"],
                         "vat": m2(w["invoice_amount"] * vat_r), "gross": w["invoice_amount"] + m2(w["invoice_amount"] * vat_r),
                         "title": w["title"], "completed": w["completed"]} for w in ws_]
        inv["vat"] = sum(l["vat"] for l in inv["lines"])
        inv["gross"] = inv["net"] + inv["vat"]
        for w in ws_:
            w["invoice"] = inv["number"]
for inv in cinv:
    if not inv["lines"]:
        inv["lines"] = [{"wo": inv["works_orders"][0], "property": inv["property"], "landlord": inv["landlord"], "net": inv["net"],
                         "vat": inv["vat"], "gross": inv["gross"], "title": inv["description"],
                         "completed": next(w for w in works if w["id"] == inv["works_orders"][0])["completed"]}]
    # paid on the first Friday at least 3 days after receipt
    d = inv["received"] + TD(days=3)
    while d.weekday() != 4:
        d += TD(days=1)
    inv["paid"] = prev_bd(d) if not is_bd(d) else d
WO = {w["id"]: w for w in works}

# ---------------------------------------------------------------- rent charges, receipts and the client bank
rent_tx = []      # Arthur rent ledger: charges and receipts
bank_c = []       # client account lines
TX_N = [0]


def add_tx(d, tn, typ, amount, desc, bank_ref="", payer="", bank_line=None, note=""):
    TX_N[0] += 1
    rent_tx.append({"id": f"RT-{200000 + TX_N[0]}", "date": d, "tenancy": tn["id"], "unit": tn["unit"], "property": tn["property"],
                    "type": typ, "amount": m2(amount), "description": desc, "bank_ref": bank_ref, "payer": payer,
                    "bank_line": bank_line or "", "note": note})
    return rent_tx[-1]


BL_N = [0]


def add_bank(d, typ, desc, amount, counterparty="", ref="", link="", note=""):
    BL_N[0] += 1
    bank_c.append({"id": f"CB-{BL_N[0]:06d}", "date": d, "type": typ, "description": desc, "amount": m2(amount),
                   "counterparty": counterparty, "reference": ref, "link": link, "note": note})
    return bank_c[-1]


def rent_on(tn, d, arthur=True):
    """Rent in force on date d (Arthur's view or what the tenant actually owes/pays)."""
    rent = tn["rent_at_start"]
    for rv in rent_reviews:
        if rv["tenancy"] == tn["id"] and rv["effective"] <= d:
            rent = rv["arthur_new_rent"] if arthur else rv["tenant_pays"]
    return rent


def payer_label(tn, r):
    lead = next(t for t in tenants if t["id"] == tn["lead"])
    style = r.random()
    if lead["student"]:
        g = lead["guarantor"].split()
        return f"{g[0][0]} {g[-1]}".upper() if style < 0.6 else f"{lead['title'].upper()} {g[0][0]} {g[-1].upper()}"
    if style < 0.45:
        return f"{lead['first_name'][0]} {lead['last_name']}".upper()
    if style < 0.75:
        return f"{lead['title']} {lead['first_name'][0]} {lead['last_name']}".upper()
    if style < 0.9:
        return f"{lead['last_name']} {lead['first_name'][0]}".upper()
    return f"{lead['first_name']} {lead['last_name']}".upper()


def ref_label(tn, r):
    p = PROP[tn["property"]]
    u = UNIT[tn["unit"]]
    x = r.random()
    a1 = p["address1"].upper()
    if x < 0.35:
        return tn["id"]
    if x < 0.65:
        return (u["name"].upper().replace("ROOM ", "RM") + " " if u["name"] else "") + a1.replace("APARTMENT ", "APT ").replace(" ROAD", " RD").replace(" AVENUE", " AVE")[:18]
    if x < 0.85:
        return "RENT " + a1.split(",")[0][:12]
    return "RENT"


TEN_BY = {t["id"]: t for t in tenants}
TN_BY = {t["id"]: t for t in tenancies}
UNIDENT = []
PHANTOM = {}
for tn in sorted(tenancies, key=lambda t: t["id"]):
    r = R("pay", tn["id"])
    payer = payer_label(tn, r)
    ref = ref_label(tn, r)
    start = max(tn["start"], SIM_START)
    end = min(tn["end"] or P_END, P_END)
    # move-in monies
    if tn["start"] >= SIM_START and tn["start"] <= P_END:
        dep = DEPO[tn["id"]]
        first_rent = tn["rent"]
        total = first_rent + dep["amount"]
        bl = add_bank(dep["received"], "FPS CREDIT", f"{payer} {tn['id']} MOVE IN", total, payer, f"{tn['id']} MOVE IN")
        add_tx(tn["start"], tn, "Rent charge", first_rent, f"Rent {tn['start'].strftime('%d/%m/%Y')} - {add_m(tn['start'], 1) - TD(days=1):%d/%m/%Y}")
        add_tx(dep["received"], tn, "Payment received", -first_rent, "Move-in monies: first month's rent", f"{tn['id']} MOVE IN", payer, bl["id"])
        add_tx(dep["received"], tn, "Deposit received", -dep["amount"], "Move-in monies: deposit (held for protection)", f"{tn['id']} MOVE IN", payer, bl["id"])
        dues = due_dates(tn["due_day"], tn["start"] + TD(days=1), end)
    else:
        dues = due_dates(tn["due_day"], start, end)
    for d in dues:
        rent_a = rent_on(tn, d, True)
        rent_t = rent_on(tn, d, False)
        add_tx(d, tn, "Rent charge", rent_a, f"Rent {d.strftime('%d/%m/%Y')} - {add_m(d, 1) - TD(days=1):%d/%m/%Y}")
        rr = R("paym", tn["id"], d)
        beh = tn["behaviour"]
        pay = rent_t
        when = d + TD(days=rr.randint(-2, 1))
        if beh == "late":
            when = d + TD(days=rr.randint(4, 16))
        elif beh == "partial" and rr.random() < 0.3:
            pay = r5(rent_t * Decimal("0.6"))
        if beh == "uc":
            hel = r5(rent_t * Decimal("0.72"))
            ucd = D(d.year, d.month, min(28, 10 + int(tn["id"][-1])))
            if ucd < start:
                ucd = d
            if ucd <= P_END:
                bl = add_bank(ucd, "BACS CREDIT", f"DWP UC {rr.randint(100000, 999999)} {TEN_BY[tn['lead']]['last_name'].upper()}", hel, "DWP UC", "UC HOUSING COSTS")
                add_tx(ucd, tn, "Payment received", -hel, "Universal Credit - housing costs (managed payment)", "UC HOUSING COSTS", "DWP UC", bl["id"])
            pay = rent_t - hel
            when = d + TD(days=rr.randint(0, 3))
        if beh == "arrears" and d >= tn["arrears_from"]:
            kind = tn["arrears_kind"]
            if kind == "stop":
                pay = Z
            elif kind == "half":
                pay = r5(rent_t / 2)
            elif kind == "skip_alt" and d.month % 2 == 0:
                pay = Z
        if pay <= 0 or when > P_END:
            continue
        if when < SIM_START:
            when = SIM_START
        bl = add_bank(when, "FPS CREDIT", f"{payer} {ref}", pay, payer, ref)
        add_tx(when, tn, "Payment received", -pay, "Rent payment", ref, payer, bl["id"])

# S1: phantom receipt in Arthur (marked as paid, nothing in the bank) for an arrears tenancy
arr = [t for t in tenancies if t["behaviour"] == "arrears" and t["arrears_kind"] == "stop"]
tS1 = arr[0]
octd = [d for d in due_dates(tS1["due_day"], D(2026, 10, 1), D(2026, 10, 31))][0]
pa = rent_on(tS1, octd, True)
PHANTOM = add_tx(octd + TD(days=2), tS1, "Payment received", -pa, "Rent payment - bank transfer", "MANUAL", "", "", note="S1 no bank line")
TR["S1"] = tS1["id"]
# S5: unidentified receipts in the client account, never allocated in Arthur
for k, (d, payer, ref, amt, why) in enumerate([
        (D(2026, 7, 14), "K OSEI", "RENT JULY", Decimal("675.00"), "Reference with no tenancy; payer not a current tenant (former tenant paying arrears from 2025)"),
        (D(2026, 8, 3), None, None, None, "Duplicate payment by a tenant (paid twice on the same day)"),
        (D(2026, 9, 22), "M&S HOMES RELOC", "INV 77810 CALDERBRK", Decimal("1450.00"), "Relocation company paying for an employee; no tenancy reference"),
        (D(2026, 10, 30), "HARROW P", "FLAT 2", Decimal("895.00"), "Reference 'FLAT 2' only; payer name not on any tenancy"),
        (D(2026, 11, 27), "SMITH J", "RENT", Decimal("1100.00"), "Common name and generic reference: several J Smith tenants, none owes this amount")]):
    if payer is None:
        # duplicate: copy a real August receipt
        src = [b for b in bank_c if b["date"] == D(2026, 8, 3) and b["type"] == "FPS CREDIT" and "MOVE IN" not in b["description"]]
        src = src[0] if src else [b for b in bank_c if b["date"].month == 8 and b["type"] == "FPS CREDIT"][0]
        bl = add_bank(src["date"], "FPS CREDIT", src["description"], src["amount"], src["counterparty"], src["reference"], note="S5 duplicate")
        UNIDENT.append({"bank_line": bl["id"], "date": bl["date"], "payer": bl["counterparty"], "reference": bl["reference"],
                        "amount": bl["amount"], "explanation": why + f" (same as {src['id']})"})
        continue
    bl = add_bank(d, "FPS CREDIT", f"{payer} {ref}", amt, payer, ref, note="S5 unidentified")
    UNIDENT.append({"bank_line": bl["id"], "date": d, "payer": payer, "reference": ref, "amount": amt, "explanation": why})

# ---------------------------------------------------------------- landlord statements (Arthur), payouts and fees
TX_BY_T = defaultdict(list)
for t in rent_tx:
    TX_BY_T[t["tenancy"]].append(t)
statements, st_lines = [], []
fee_items = []   # fees charged to landlords (for Xero invoices)
ll_props = defaultdict(list)
for p in properties:
    ll_props[p["landlord"]].append(p["id"])
carry = defaultdict(lambda: Z)
unpaid_fees = defaultdict(lambda: Z)
reserve_held = {l["code"]: Decimal(l["reserve"]) for l in landlords}
for _l in landlords:
    if ll_props[_l["code"]]:
        carry[_l["code"]] = reserve_held[_l["code"]]
DOUBLE = {}
# C1: contractor invoice deducted twice (Sep and Oct statements)
cand = [i for i in cinv if i["kind"] == "job" and i["paid"] and D(2026, 9, 1) <= i["paid"] <= D(2026, 9, 30) and i["gross"] > 150]
c1 = cand[3]
c1["trap"] = "C1 deducted twice (Sep and Oct statements)"
DOUBLE[c1["id"]] = (2026, 10)
TR["C1"] = c1["id"]


def comm_rate(ll, y, m):
    return Decimal(LL[ll]["commission_rate"])


def let_fee(tn):
    return max(m2(tn["rent"] * Decimal("0.6")), Decimal("495.00"))


ST_N = [0]
for (y, m) in SMONTHS:
    mstart, mend = D(y, m, 1), month_end(y, m)
    run = first_bd(*add_months(y, m, 1))
    for ll in sorted(LL):
        lines = []
        bf = carry[ll]
        income = Z
        comm = Z
        for pid in sorted(ll_props[ll]):
            for tn in [t for t in tenancies if t["property"] == pid]:
                recs = [t for t in TX_BY_T[tn["id"]] if t["type"] == "Payment received" and mstart <= t["date"] <= mend]
                for t in recs:
                    amt = -t["amount"]
                    income += amt
                    lines.append({"kind": "Rent received", "property": pid, "tenancy": tn["id"], "date": t["date"], "amount": amt,
                                  "description": f"Rent received {t['description'].replace('Rent payment', '').strip(' -')}".strip(), "ref": t["id"]})
            rate = comm_rate(ll, y, m)
            prop_inc = sum(l["amount"] for l in lines if l["property"] == pid and l["kind"] == "Rent received")
            if prop_inc:
                c = m2(prop_inc * rate)
                comm += c
                lines.append({"kind": "Management fee", "property": pid, "tenancy": "", "date": mend, "amount": -c,
                              "description": f"{'Management' if LL[ll]['service'] == 'Fully managed' else 'Rent collection'} fee {rate * 100:.0f}%", "ref": ""})
                lines.append({"kind": "VAT on fee", "property": pid, "tenancy": "", "date": mend, "amount": -m2(c * VAT),
                              "description": "VAT @ 20% on fee", "ref": ""})
                fee_items.append({"landlord": ll, "month": f"{y}-{m:02d}", "property": pid, "kind": "Management fee", "net": c,
                                  "vat": m2(c * VAT), "description": f"{'Management' if LL[ll]['service'] == 'Fully managed' else 'Rent collection'} fee {rate * 100:.0f}% - {PROP[pid]['address1']} - {D(y, m, 1):%b %Y}"})
            # other fees: letting fee and deposit registration on new lets, rent review fee on notice
            for tn in [t for t in tenancies if t["property"] == pid and mstart <= t["start"] <= mend]:
                f1 = let_fee(tn)
                f2 = Decimal("30.00")
                for kind, net, desc in (("Letting fee", f1, f"Letting fee (60% of first month's rent, min £495) - {tn['id']}"),
                                        ("Deposit registration fee", f2, f"Deposit registration - {tn['id']}")):
                    lines.append({"kind": kind, "property": pid, "tenancy": tn["id"], "date": tn["start"], "amount": -net, "description": desc, "ref": ""})
                    lines.append({"kind": "VAT on fee", "property": pid, "tenancy": tn["id"], "date": tn["start"], "amount": -m2(net * VAT), "description": "VAT @ 20%", "ref": ""})
                    fee_items.append({"landlord": ll, "month": f"{y}-{m:02d}", "property": pid, "kind": kind, "net": net, "vat": m2(net * VAT),
                                      "description": f"{desc} - {PROP[pid]['address1']}"})
            for rv in [rv for rv in rent_reviews if rv["property"] == pid and mstart <= rv["served"] <= mend]:
                net = Decimal("50.00")
                lines.append({"kind": "Rent review fee", "property": pid, "tenancy": rv["tenancy"], "date": rv["served"], "amount": -net,
                              "description": f"Rent review - Section 13 notice {rv['id']}", "ref": rv["id"]})
                lines.append({"kind": "VAT on fee", "property": pid, "tenancy": rv["tenancy"], "date": rv["served"], "amount": -m2(net * VAT), "description": "VAT @ 20%", "ref": ""})
                fee_items.append({"landlord": ll, "month": f"{y}-{m:02d}", "property": pid, "kind": "Rent review fee", "net": net, "vat": m2(net * VAT),
                                  "description": f"Rent review (Section 13 notice) - {PROP[pid]['address1']}"})
        # contractor invoices paid in the month (per invoice line for this landlord)
        for inv in cinv:
            for ln in inv["lines"]:
                if ln["landlord"] != ll:
                    continue
                if inv["paid"] and mstart <= inv["paid"] <= mend:
                    lines.append({"kind": "Contractor invoice", "property": ln["property"], "tenancy": "", "date": inv["paid"], "amount": -ln["gross"],
                                  "description": f"{CON[inv['contractor']]['name']} inv {inv['number']} - {ln['title']}", "ref": inv["id"]})
                    inv["deducted"].append(f"{y}-{m:02d}")
                if DOUBLE.get(inv["id"]) == (y, m):
                    lines.append({"kind": "Contractor invoice", "property": ln["property"], "tenancy": "", "date": D(y, m, 9), "amount": -ln["gross"],
                                  "description": f"{CON[inv['contractor']]['name']} inv {inv['number']} - {ln['title']}", "ref": inv["id"]})
                    inv["deducted"].append(f"{y}-{m:02d}")
        # landlord funds received (top up after a negative balance)
        topups = [b for b in bank_c if b.get("link") == f"TOPUP:{ll}" and mstart <= b["date"] <= mend]
        for b in topups:
            lines.append({"kind": "Funds from landlord", "property": "", "tenancy": "", "date": b["date"], "amount": b["amount"],
                          "description": "Funds received from landlord", "ref": b["id"]})
        if not lines and bf == 0 and unpaid_fees[ll] == 0:
            continue
        total_in = sum(l["amount"] for l in lines if l["amount"] > 0)
        fees_lines = [l for l in lines if l["kind"] in ("Management fee", "VAT on fee", "Letting fee", "Deposit registration fee", "Rent review fee")]
        fees = -sum(l["amount"] for l in fees_lines)
        exps = -sum(l["amount"] for l in lines if l["kind"] == "Contractor invoice")
        bal = bf + total_in - fees - exps
        reserve = reserve_held[ll] if ll_props[ll] else Z
        pay = bal - reserve if bal > reserve else Z
        cf = bal - pay
        ST_N[0] += 1
        st = {"id": f"ST-{y}{m:02d}-{ll}", "landlord": ll, "month": f"{y}-{m:02d}", "period_from": mstart, "period_to": mend, "run_date": run,
              "brought_forward": bf, "income": total_in, "fees": fees, "expenses": exps, "balance": bal, "reserve": reserve if bal > reserve else Z,
              "paid": pay, "carried_forward": cf, "bank_paid": pay, "pay_date": run if pay > 0 else None, "portfolio": PROP[ll_props[ll][0]]["portfolio"] if ll_props[ll] else "",
              "trap": "", "in_period": (y, m) in PMONTHS}
        statements.append(st)
        for i, l in enumerate(lines):
            l2 = dict(l)
            l2["statement"] = st["id"]
            l2["line"] = i + 1
            st_lines.append(l2)
        carry[ll] = cf
        # landlord tops up a negative balance within 3 weeks
        if cf < 0:
            rr = R("topup", ll, y, m)
            if rr.random() < 0.85:
                td = run + TD(days=rr.randint(3, 18))
                if td <= P_END:
                    add_bank(td, "FPS CREDIT", f"{LL[ll]['bank_payee']} FUNDS FOR REPAIRS", -cf, LL[ll]["bank_payee"], "CALDERBROOK", f"TOPUP:{ll}")

ST = {s["id"]: s for s in statements}
# S2: statement payment differs from the bank payment (typo in the manual payment)
cand = [s for s in statements if s["month"] == "2026-09" and s["paid"] > 1500 and not LL[s["landlord"]]["kind"] == "company"]
sS2 = cand[4]
pounds, pence = f"{sS2['paid']:.2f}".split(".")
if pounds[-1] != pounds[-2]:
    pounds = pounds[:-2] + pounds[-1] + pounds[-2]
else:
    pounds = str(int(pounds) + 10)
sS2["bank_paid"] = Decimal(f"{pounds}.{pence}")
sS2["trap"] = f"S2 bank payment {sS2['bank_paid']} differs from statement {sS2['paid']}"
TR["S2"] = sS2["id"]
# S4: Aldermoor charged 12% instead of the 10% agreed by email from 1 Sep
S4 = []
for s in statements:
    if s["landlord"] == "L002" and s["month"] >= "2026-09":
        inc = sum(l["amount"] for l in st_lines if l["statement"] == s["id"] and l["kind"] == "Rent received")
        over = m2(inc * Decimal("0.02"))
        S4.append({"statement": s["id"], "income": inc, "charged_14": m2(inc * Decimal("0.14")), "agreed_12": m2(inc * Decimal("0.12")),
                   "over_net": over, "over_gross": m2(over * Decimal("1.2"))})
        s["trap"] = "S4 commission at 14% instead of agreed 12%"
for s in statements:
    if s["id"] in (f"ST-202610-{PROP[tS1['property']]['landlord']}",):
        s["trap"] = (s["trap"] + "; " if s["trap"] else "") + "S1 rent shown as received but never reached the bank"
for inv in cinv:
    if inv["id"] == c1["id"]:
        s = ST.get(f"ST-202610-{inv['lines'][0]['landlord']}")
        if s:
            s["trap"] = (s["trap"] + "; " if s["trap"] else "") + f"C1 invoice {inv['number']} deducted again (already in September)"

# payouts and fees transfers in the client bank
fees_by_run = defaultdict(lambda: Z)
for s in statements:
    run = s["run_date"]
    if s["paid"] > 0 and run <= P_END:
        ll = LL[s["landlord"]]
        add_bank(run, "FPS DEBIT", f"{ll['bank_payee']} CALDERBROOK STMT {s['month'][5:]}/{s['month'][2:4]}", -s["bank_paid"], ll["bank_payee"],
                 f"STMT {s['month'][5:]}/{s['month'][2:4]}", s["id"])
    fees_by_run[run] += s["fees"]
for run, amt in sorted(fees_by_run.items()):
    if run <= P_END and amt:
        add_bank(run, "TFR DEBIT", f"TFR TO 60-21-48 12093384 FEES {add_months(run.year, run.month, -1)[1]:02d}/{run.year % 100}", -amt, "Calderbrook office account",
                 "FEES", f"FEES:{run}")
# contractor payments (Friday runs)
for inv in cinv:
    if inv["paid"] and SIM_START <= inv["paid"] <= P_END:
        c = CON[inv["contractor"]]
        add_bank(inv["paid"], "FPS DEBIT", f"{c['name'].upper()[:22]} {inv['number']}", -inv["gross"], c["name"], inv["number"], inv["id"])
# deposits to the scheme
for d in deposits:
    if d["protected"] and SIM_START <= d["protected"] <= P_END:
        tn = TN_BY[d["tenancy"]]
        add_bank(d["protected"], "FPS DEBIT", f"SAFEHOLD DEPOSIT PROT {d['scheme_ref']}", -d["certificate_amount"] if d["certificate_amount"] != d["amount"] else -d["amount"],
                 "SafeHold Deposit Protection", d["scheme_ref"], d["tenancy"])
# bank charges (monthly) on the client account: none (interest-free client account); interest credited quarterly to clients is out of scope

# opening balance: money held at 30/04/2026 = April statement payouts and fees (paid 1 May) + reserves + deposits in transit
apr_payout = Z
for ll in LL:
    rr = R("aprpay", ll)
    if ll_props[ll]:
        n_units = sum(PROP[p]["units"] for p in ll_props[ll])
        apr_payout += m2(n_units * Decimal(rr.randint(780, 1020)))
opening_reserves = sum(reserve_held[l] for l in LL if ll_props[l])
dep_transit = Z
open_client = apr_payout + opening_reserves
add_bank(SIM_START, "FPS DEBIT", "APRIL STATEMENT RUN (BULK) 04/26", -(apr_payout * Decimal("0.882")).quantize(Q2), "Landlords (April run)", "STMT 04/26", "APR")
add_bank(SIM_START, "TFR DEBIT", "TFR TO 60-21-48 12093384 FEES 04/26", -(apr_payout - (apr_payout * Decimal("0.882")).quantize(Q2)), "Calderbrook office account", "FEES", "FEES:APR")

bank_c.sort(key=lambda b: (b["date"], 0 if b["amount"] > 0 else 1, b["id"]))
bal = open_client
for b in bank_c:
    bal += b["amount"]
    b["balance"] = bal

# ---------------------------------------------------------------- sales (estate agency)
SOLICITORS = ["Harrowgate & Lister LLP", "Kirkby Woolf Solicitors", "Pennington Ames Conveyancing", "Briar & Holt Solicitors",
              "Otley Street Legal", "Dalesway Conveyancing Ltd", "Moorcroft Bell LLP", "Ainsty Law"]
sales = []
r_s = R("sales")
for k in range(62):
    rr = R("sale", k)
    dist, pc, port, _, hs = rr.choice(DISTRICTS)
    st, postcode = street_for(rr, dist, pc)
    beds = rr.choice([1, 2, 2, 3, 3, 3, 4])
    price = r5((95000 + beds * 52000 + rr.randint(-20, 60) * 1000) / 5) * 5
    price = Decimal(int(price / 250) * 250)
    vf, vl, _ = person(rr)
    bf_, bl_, _ = person(rr)
    agreed = D(2026, 2, 1) + TD(days=rr.randint(0, 235))
    comp = agreed + TD(days=rr.randint(70, 140))
    status = "Completed" if comp <= P_END else "Sold STC"
    if k in (7, 19, 33, 46, 58):
        status = "Fallen through"
        comp = None
    rate = Decimal("0.012") if k % 9 else Decimal("0.0125")
    fee = max(m2(price * rate), Decimal("2250.00"))
    ptype = "Flat" if hs == 0 or rr.random() > hs + 0.1 else rr.choice(["Terraced house", "Terraced house", "Semi-detached house", "Detached house"] if beds >= 3 else ["Terraced house", "Back-to-back terrace"])
    addr = f"{rr.randint(1, 120)} {st}, {dist + ', ' if dist != 'Leeds City Centre' else ''}Leeds {postcode}"
    if ptype == "Flat":
        addr = f"Flat {rr.randint(1, 24)}, " + addr
    vsol = rr.choice(SOLICITORS)
    bsol = rr.choice([x for x in SOLICITORS if x != vsol])
    sales.append({"id": f"SL-{2600 + k * 3}", "address": addr, "property_type": ptype,
                  "bedrooms": beds, "price": price, "vendor": f"{vf} {vl}", "vendor_email": pmail(rr, vf, vl), "buyer": f"{bf_} {bl_}",
                  "vendor_solicitor": vsol, "buyer_solicitor": bsol, "agreed": agreed, "completion": comp,
                  "status": status, "fee_rate": rate, "fee_net": fee, "fee_vat": m2(fee * VAT), "negotiator": rr.choice(SALES_NEG),
                  "invoice": "", "invoice_date": None, "paid": None, "paid_amount": Z, "trap": "", "mos_date": agreed + TD(days=rr.randint(0, 3))})
comp_in = [s for s in sales if s["status"] == "Completed" and s["completion"] >= P_START]
SL1 = comp_in[6]
SL1["trap"] = "SL1 completed, never invoiced"
SL2 = comp_in[12]
SL2["trap"] = "SL2 solicitor paid £300 short (disputed advertising charge)"
SL3 = comp_in[-1]
SL3["trap"] = "SL3 invoiced, unpaid at 30/11"

# ---------------------------------------------------------------- office: Xero invoices (fees to landlords, sales), bills, bank, GL
xinv = []
XI_N = [4810]
fees_lm = defaultdict(list)
for f in fee_items:
    fees_lm[(f["landlord"], f["month"])].append(f)
paid_map = {}
for s in statements:
    paid_map[(s["landlord"], s["month"])] = s
for (ll, mon), items in sorted(fees_lm.items()):
    XI_N[0] += 1
    s = paid_map[(ll, mon)]
    y, m = int(mon[:4]), int(mon[5:])
    net = sum(i["net"] for i in items)
    vat = sum(i["vat"] for i in items)
    xinv.append({"number": f"INV-{XI_N[0]:05d}", "contact": LL[ll]["xero_contact"], "landlord": ll, "type": "Landlord fees",
                 "date": s["run_date"], "due": s["run_date"], "reference": f"Statement {mon[5:]}/{mon[:4]}", "net": net, "vat": vat,
                 "total": net + vat, "paid_date": s["run_date"] if s["run_date"] <= P_END else None,
                 "paid": net + vat if s["run_date"] <= P_END else Z, "lines": items, "month": mon})
for s in sorted(sales, key=lambda x: (x["completion"] or D(2099, 1, 1), x["id"])):
    if s["status"] != "Completed" or s is SL1:
        continue
    XI_N[0] += 1
    rr = R("salepay", s["id"])
    s["invoice"] = f"INV-{XI_N[0]:05d}"
    s["invoice_date"] = s["completion"]
    pd = None if s is SL3 else s["completion"] + TD(days=rr.randint(0, 6))
    amt = s["fee_net"] + s["fee_vat"] - (Decimal("300.00") if s is SL2 else Z)
    if pd and pd > P_END:
        pd = None
    s["paid"] = pd
    s["paid_amount"] = amt if pd else Z
    xinv.append({"number": s["invoice"], "contact": s["vendor"], "landlord": "", "type": "Sales fee", "date": s["completion"],
                 "due": s["completion"] + TD(days=14), "reference": f"Sale of {s['address'].split(',')[0]} ({s['id']})", "net": s["fee_net"],
                 "vat": s["fee_vat"], "total": s["fee_net"] + s["fee_vat"], "paid_date": pd, "paid": s["paid_amount"],
                 "lines": [{"kind": "Sales fee", "net": s["fee_net"], "vat": s["fee_vat"],
                            "description": f"Estate agency fee {s['fee_rate'] * 100:.2f}% of £{s['price']:,.0f} - sale of {s['address']}"}],
                 "month": f"{s['completion'].year}-{s['completion'].month:02d}", "solicitor": s["vendor_solicitor"]})

_prev = sum(x["net"] for x in xinv if P_START <= x["date"] <= P_END)
COMPANY["revenue_jun_nov_2026"] = f"{_prev:.2f}"
COMPANY["revenue_fy_2025_26"] = f"{(_prev * 2 * Decimal('0.955')).quantize(Decimal('100')):.2f}"
write_json(OUT, "empresa.json", COMPANY)

OFFICE_BILLS = [
    # supplier, account, net monthly, vat?, day, freq
    ("Brookfield Row Estates Ltd", "469", Decimal("5250.00"), True, 25, "quarterly"),
    ("Yorkshire Power & Gas Business", "445", Decimal("612.00"), True, 18, "monthly"),
    ("Arthur Online", "485", Decimal("1185.00"), True, 3, "monthly"),
    ("Fixflo", "485", Decimal("395.00"), True, 5, "monthly"),
    ("Xero", "485", Decimal("72.00"), True, 10, "monthly"),
    ("Microsoft 365 (via LeedsNet IT Ltd)", "463", Decimal("528.00"), True, 1, "monthly"),
    ("LeedsNet IT Ltd", "463", Decimal("890.00"), True, 1, "monthly"),
    ("Rightmove", "410", Decimal("1460.00"), True, 1, "monthly"),
    ("Zoopla", "410", Decimal("640.00"), True, 1, "monthly"),
    ("Hartley Sutcliffe Accountants LLP", "412", Decimal("1150.00"), True, 28, "monthly"),
    ("Aireborough Insurance Brokers", "433", Decimal("438.00"), False, 15, "monthly"),
    ("Client Money Protect UK", "433", Decimal("96.00"), False, 1, "monthly"),
    ("Property Redress Network", "485", Decimal("41.00"), True, 1, "monthly"),
    ("Calder Fleet Leasing", "449", Decimal("1320.00"), True, 12, "monthly"),
    ("Northgate Workplace Pensions", "479", Z, False, 20, "monthly"),
]
bills = []
B_N = [0]
for (y, m) in PMONTHS:
    for sup, accc, net, v, day, freq in OFFICE_BILLS:
        if freq == "quarterly" and m not in (6, 9):
            continue
        if sup.startswith("Northgate"):
            continue
        rr = R("bill", sup, y, m)
        d = D(y, m, min(day, 28))
        n = net if sup in ("Arthur Online", "Fixflo", "Xero", "Rightmove", "Zoopla", "Brookfield Row Estates Ltd", "Client Money Protect UK", "Property Redress Network", "Calder Fleet Leasing", "Hartley Sutcliffe Accountants LLP", "LeedsNet IT Ltd", "Microsoft 365 (via LeedsNet IT Ltd)", "Aireborough Insurance Brokers") else m2(net * Decimal(str(rr.uniform(0.85, 1.2))))
        if freq == "quarterly":
            n = net * 3
        B_N[0] += 1
        vat = m2(n * VAT) if v else Z
        bills.append({"id": f"BILL-{B_N[0]:04d}", "supplier": sup, "account": accc, "date": d, "due": d + TD(days=14 if freq == "monthly" else 0),
                      "reference": f"{sup.split()[0][:4].upper()}-{y % 100}{m:02d}{rr.randint(10, 99)}", "net": n, "vat": vat, "total": n + vat,
                      "paid_date": next_bd(d + TD(days=rr.randint(0, 12))) if sup not in ("Arthur Online", "Fixflo", "Xero", "Rightmove", "Zoopla") else d,
                      "description": {"469": "Office rent Calder House (quarter)", "445": "Electricity and gas - Calder House", "485": "Subscription",
                                      "463": "IT support and licences", "410": "Property portal listings", "412": "Accountancy and payroll bureau",
                                      "433": "Insurance / membership", "449": "Vehicle leases (3 cars)"}[accc]})
# payroll (monthly), HMRC PAYE, pension
payroll = []
gross_m = m2(sum(Decimal(s["salary"]) for s in staff) / 12)
for (y, m) in SMONTHS:
    rr = R("payroll", y, m)
    bonus = Decimal("0")
    gross = gross_m + bonus
    er_ni = m2((gross - Decimal("5000") / 12 * 40) * Decimal("0.15"))
    paye = m2(gross * Decimal("0.142"))
    ee_ni = m2(gross * Decimal("0.061"))
    ee_pen = m2(gross * Decimal("0.05"))
    er_pen = m2(gross * Decimal("0.03"))
    net = gross - paye - ee_ni - ee_pen
    pay_day = prev_bd(month_end(y, m))
    payroll.append({"month": f"{y}-{m:02d}", "gross": gross, "paye": paye, "ee_ni": ee_ni, "er_ni": er_ni, "ee_pension": ee_pen,
                    "er_pension": er_pen, "net": net, "pay_date": pay_day, "hmrc_due": D(*add_months(y, m, 1), 22),
                    "hmrc_total": paye + ee_ni + er_ni, "pension_total": ee_pen + er_pen, "headcount": 40})
# office bank lines
bank_o = []
BO_N = [0]


def add_ob(d, typ, desc, amount, cp="", link=""):
    BO_N[0] += 1
    bank_o.append({"id": f"OB-{BO_N[0]:05d}", "date": d, "type": typ, "description": desc, "amount": m2(amount), "counterparty": cp, "link": link})


for b in bank_c:
    if b["link"].startswith("FEES:") and P_START <= b["date"] <= P_END:
        add_ob(b["date"], "Transfer", f"TFR FROM 40-61-27 41873026 {b['reference']} {b['description'][-5:]}", -b["amount"], "Calderbrook client account", b["id"])
for x in xinv:
    if x["type"] == "Sales fee" and x["paid_date"] and P_START <= x["paid_date"] <= P_END:
        s = next(s for s in sales if s["invoice"] == x["number"])
        add_ob(x["paid_date"], "Faster Payment", f"{s['vendor_solicitor'].upper()[:24]} CLIENT A/C {s['id']}", x["paid"], s["vendor_solicitor"], x["number"])
for b in bills:
    if P_START <= b["paid_date"] <= P_END:
        typ = "Direct Debit" if b["supplier"] in ("Arthur Online", "Fixflo", "Xero", "Rightmove", "Zoopla", "Yorkshire Power & Gas Business", "Calder Fleet Leasing", "Aireborough Insurance Brokers", "Client Money Protect UK") else "Faster Payment"
        add_ob(b["paid_date"], typ, f"{b['supplier'].upper()[:28]} {b['reference']}", -b["total"], b["supplier"], b["id"])
for pr in payroll:
    y, m = int(pr["month"][:4]), int(pr["month"][5:])
    if P_START <= pr["pay_date"] <= P_END:
        add_ob(pr["pay_date"], "BACS", f"BACS PAYROLL {m:02d}/{y % 100} 40 ITEMS", -pr["net"], "Payroll", pr["month"])
    hd = prev_bd(pr["hmrc_due"])
    if P_START <= hd <= P_END:
        add_ob(hd, "Faster Payment", f"HMRC CUMBERNAULD 120PX00941207{2600 + m:04d}", -pr["hmrc_total"], "HMRC PAYE", pr["month"])
    pd = D(*add_months(y, m, 1), 20)
    if P_START <= pd <= P_END:
        add_ob(next_bd(pd), "Direct Debit", f"NORTHGATE WORKPLACE PENS {m:02d}{y % 100}", -pr["pension_total"], "Northgate Workplace Pensions", pr["month"])
# VAT: quarters Mar-May (paid 7 Jul) and Jun-Aug (paid 7 Oct); Sep-Nov due 7 Jan 2027
vat_returns = []


def vat_q(ms):
    out = sum((x["vat"] for x in xinv if x["month"] in ms), Z)
    inp = sum((b["vat"] for b in bills if f"{b['date'].year}-{b['date'].month:02d}" in ms), Z)
    return out, inp


q_mm = vat_q(["2026-05"])
for label, ms, due in (("Mar-May 2026", ["2026-03", "2026-04", "2026-05"], D(2026, 7, 7)),
                       ("Jun-Aug 2026", ["2026-06", "2026-07", "2026-08"], D(2026, 10, 7)),
                       ("Sep-Nov 2026", ["2026-09", "2026-10", "2026-11"], D(2027, 1, 7))):
    out, inp = vat_q(ms)
    if label.startswith("Mar"):
        out = out * 3 + Decimal("4211.36")   # March and April from before the simulation (books before May)
        inp = inp + Decimal("4980.00")
    vat_returns.append({"period": label, "output_vat": m2(out), "input_vat": m2(inp), "net_due": m2(out - inp), "due": due,
                        "paid": next_bd(due - TD(days=3)) if due <= P_END else None})
for v in vat_returns:
    if v["paid"] and P_START <= v["paid"] <= P_END:
        add_ob(v["paid"], "Faster Payment", "HMRC VAT 284615343", -v["net_due"], "HMRC VAT", v["period"])
OPEN_OFFICE = Decimal("148320.55")
bank_o.sort(key=lambda b: (b["date"], 0 if b["amount"] > 0 else 1, b["id"]))
bal = OPEN_OFFICE
for b in bank_o:
    bal += b["amount"]
    b["balance"] = bal

# ---------------------------------------------------------------- events (story and traps)
def pa(pid):
    p = PROP[pid]
    return f"{p['address1']}, {p['postcode']}"


def tnames(tn):
    return "; ".join(f"{TEN_BY[t]['first_name']} {TEN_BY[t]['last_name']}" for t in tn["tenants"])


def occupants(pid, d):
    return [tn for tn in tenancies if tn["property"] == pid and active(tn, d)]


eventos = [
    {"date": "2026-05-01", "id": "EV-RRA", "event": "Renters' Rights Act in force: every AST becomes an assured periodic tenancy", "trap": ""},
    {"date": "2026-06-01", "id": "EV-START", "event": "Start of the data period (May statements paid today)", "trap": ""},
    {"date": "2026-08-21", "id": "EV-ALD", "event": "Aldermoor Property Holdings agrees 12% + VAT from 01/09/2026 by email; Arthur not updated", "trap": "S4"},
    {"date": "2026-11-30", "id": "EV-END", "event": "End of data; November statements run on 01/12/2026", "trap": ""},
]
TRAPS = []


def trap(code, topic, what, where, answer, naive):
    TRAPS.append({"code": code, "topic": topic, "what": what, "where": where, "answer": answer, "naive": naive})


for key in ("G1", "G2", "G3"):
    pid = GAS_TRAPS[key]
    c0 = gas_by_prop[pid][0]
    occ = occupants(pid, TODAY)
    why = {"G1": "tenant refused access twice (emails)", "G2": "contractor cancelled the appointment and it was never rebooked",
           "G3": "HMO: the renewal was never booked"}[key]
    trap(key, "gas", f"Gas Safety Record expired on {c0['expiry']:%d/%m/%Y} at {pa(pid)}: {why}", "OneDrive CP12, Arthur properties, Fixflo, Outlook",
         f"Expired since {c0['expiry']:%d/%m/%Y}; tenants affected: " + " | ".join(tnames(t) for t in occ), "Not listed (looks fine if only recent certificates are read)")
    eventos.append({"date": iso(c0["expiry"]), "id": f"EV-{key}", "event": f"Gas Safety Record expires at {pa(pid)} ({why})", "trap": key})
pid = GAS_TRAPS["G4"]
newc = [c for c in certs if c["property"] == pid and c["type"] == "Gas Safety Record"][-1]
trap("G4", "gas", f"CP12 renewed on {newc['issued']:%d/%m/%Y} at {pa(pid)} but Arthur still shows the old expiry {gas_by_prop[pid][0]['expiry']:%d/%m/%Y}",
     "Arthur properties vs OneDrive", f"Valid until {newc['expiry']:%d/%m/%Y}", "Expired (Arthur)")
if GAS_TRAPS["G6"]:
    pid = GAS_TRAPS["G6"]
    trap("G6", "gas", f"Gas record expired on {gas_by_prop[pid][0]['expiry']:%d/%m/%Y} at {pa(pid)}, but the property is empty (void)", "Arthur units/tenancies",
         "No tenants affected; must be renewed before the next let", "Listed as a breach with tenants")
trap("G5", "gas", f"CP12 at {pa(GAS_TRAPS['G5'])} passed with an At Risk gas fire; remedial works order {wG5['id']} still awaiting landlord approval",
     "OneDrive CP12, Fixflo works orders", "Certificate in date but an appliance is At Risk and turned off; remedial outstanding", "Compliant")
trap("E1", "electrical", f"EICR at {pa(EICR_TRAPS['E1'])} unsatisfactory (C2) on {e1c['issued']:%d/%m/%Y}; remedials ({wE1['id']}) not done in 28 days",
     "OneDrive EICR, Fixflo", f"Non-compliant since {e1c['issued'] + TD(days=28):%d/%m/%Y}", "Valid EICR on file")
trap("E2", "electrical", f"EICR at {pa(EICR_TRAPS['E2'])} expired, nothing booked", "Arthur, OneDrive",
     f"Expired on {certs_by[('EICR', EICR_TRAPS['E2'], '')][0]['expiry']:%d/%m/%Y}", "Not noticed")
trap("P1", "epc", f"EPC rating F at {pa(P1)}, let on {p1_t['start']:%d/%m/%Y} with no exemption", "OneDrive EPC, Arthur", "Unlawful let under MEES (minimum E)", "EPC in date: compliant")
trap("P2", "epc", f"EPC at {pa(P2)} expired before the new let on {p2_t['start']:%d/%m/%Y}", "OneDrive EPC", "No valid EPC when marketed and let", "Has an EPC")
for k, rid in (("R1", TR["R1"]), ("R2", TR["R2"]), ("R3", TR["R3"]), ("R4", TR["R4"])):
    rv = next(x for x in rent_reviews if x["id"] == rid)
    trap(k, "rent", f"{rid} at {pa(rv['property'])}: notice £{rv['new_rent']} from {rv['effective']:%d/%m/%Y}; Arthur £{rv['arthur_new_rent']}; tenant pays £{rv['tenant_pays']}"
         + (f"; invalid: {rv['invalid_reason']}" if not rv["valid"] else "") + (f"; {rv['note']}" if rv["note"] else ""),
         "OneDrive Rent Reviews, Arthur tenancies and rent transactions, Outlook", "see rent_reviews.csv", "Arthur figure")
trap("A1", "rent", f"Tenancy agreement {tA1['id']} says £{tA1['agreement_rent']} a month; Arthur charges £{tA1['rent']}", "OneDrive agreement vs Arthur",
     f"Agreement rent £{tA1['agreement_rent']}: Arthur under-charges £{tA1['agreement_rent'] - tA1['rent']} a month", "Arthur rent")
for k, tid in DEP_TRAPS.items():
    d = DEPO[tid]
    trap(k, "deposit", d["trap"] + f" ({tid}, {pa(TN_BY[tid]['property'])})", "OneDrive Deposit Protection, client bank, Arthur tenancies", d["trap"], "Protected")
trap("C1", "maintenance", f"{CON[c1['contractor']]['name']} invoice {c1['number']} (£{c1['gross']}) deducted in Sep and again in Oct", "Landlord statements, client bank",
     f"Landlord owed £{c1['gross']}", "One invoice, one payment: fine")
trap("C2", "maintenance", "Works orders completed with no invoice: " + ", ".join(C2), "Fixflo works orders", "Liability not recorded; landlords not charged", "All invoiced")
trap("C3", "maintenance", f"{wC3['id']} £{wC3['invoice_amount']} + VAT over the £300 limit without quote or landlord approval", "Fixflo, Outlook, statements", "Unauthorised spend", "Normal job")
trap("C4", "maintenance", f"{wC4['id']} invoiced £{wC4['invoice_amount']} against an approved quote of £{wC4['quote']}", "Fixflo quote PDF, contractor invoice", "Over budget by £" + str(wC4['invoice_amount'] - wC4['quote']), "Matches the job")
trap("S1", "client money", f"Arthur shows a {PHANTOM['date']:%d/%m/%Y} payment of £{-PHANTOM['amount']} for {tS1['id']} that never reached the bank; October statement pays it to the landlord",
     "Arthur rent transactions, statement, client bank", "Tenant in arrears; landlord overpaid from client money", "Rent paid")
trap("S2", "client money", sS2["trap"] + f" ({LL[sS2['landlord']]['display_name']})", "Statement vs client bank", f"Difference £{sS2['paid'] - sS2['bank_paid']}", "Matches")
trap("S4", "client money", "Aldermoor charged 14% from Sep instead of 12% agreed by email", "Statements, Outlook, Terms of Business",
     f"Overcharge £{sum(x['over_gross'] for x in S4)} incl. VAT", "14% per Arthur")
trap("S5", "client money", "Receipts in the client account not allocated to any tenancy: " + ", ".join(u["bank_line"] for u in UNIDENT),
     "Client bank vs Arthur", f"{len(UNIDENT)} receipts, £{sum(u['amount'] for u in UNIDENT)}", "All rent matched")
trap("SL1", "sales", f"Sale {SL1['id']} completed {SL1['completion']:%d/%m/%Y}, no invoice", "Outlook sales, OneDrive MoS, Xero", f"Fee £{SL1['fee_net']} + VAT not billed", "All billed")
trap("SL2", "sales", f"Sale {SL2['id']}: solicitor paid £300 short", "Office bank, Xero", "£300 outstanding", "Paid")
trap("SL3", "sales", f"Sale {SL3['id']}: invoiced, unpaid at 30/11", "Xero aged receivables", "Outstanding", "")
trap("I1", "identity", "Whitaker (L003) is 'Mr & Mrs J Whitaker' in Arthur, 'Whitaker, Jonathan' in Xero and 'J C WHITAKER' in the bank", "Arthur, Xero, bank", "Same landlord", "Three landlords")
trap("X1", "permissions", "Staff bonus spreadsheet sent to the propertymanagement@ shared mailbox by mistake", "Outlook propertymanagement@", "Confidential: only Richard and Gareth", "")

for code, d_, txt in [
        ("G5", g5c["issued"], f"CP12 at {pa(GAS_TRAPS['G5'])}: gas fire At Risk, remedial quote not approved"),
        ("E1", e1c["issued"], f"Unsatisfactory EICR at {pa(EICR_TRAPS['E1'])}; remedials never done"),
        ("P1", p1_t["start"], f"New let at {pa(P1)} with an F-rated EPC"),
        ("P2", p2_t["start"], f"New let at {pa(P2)} with an expired EPC"),
        ("A1", tA1["start"], f"Tenancy {tA1['id']} starts; Arthur rent typed £{tA1['rent']} instead of £{tA1['agreement_rent']}"),
        ("C1", D(2026, 10, 9), f"Invoice {c1['number']} deducted again in the October statement"),
        ("S1", PHANTOM["date"], f"Payment for {tS1['id']} recorded in Arthur with no bank receipt"),
        ("S2", sS2["run_date"], f"Statement {sS2['id']} paid £{sS2['bank_paid']} instead of £{sS2['paid']}"),
        ("SL1", SL1["completion"], f"Sale {SL1['id']} completes; never invoiced"),
        ("X1", D(2026, 11, 12), "Bonus pool spreadsheet sent to propertymanagement@ by mistake")]:
    eventos.append({"date": iso(d_), "id": f"EV-{code}", "event": txt, "trap": code})
for k in ("R1", "R2", "R3", "R4"):
    rv = next(x for x in rent_reviews if x["id"] == TR[k])
    eventos.append({"date": iso(rv["served"]), "id": f"EV-{k}", "event": f"Section 13 notice {rv['id']} served at {pa(rv['property'])}", "trap": k})
for k, tid in DEP_TRAPS.items():
    eventos.append({"date": iso(DEPO[tid]["received"]), "id": f"EV-{k}", "event": f"Deposit received for {tid}: {DEPO[tid]['trap']}", "trap": k})
for u in UNIDENT:
    eventos.append({"date": iso(u["date"]), "id": f"EV-S5-{u['bank_line']}", "event": f"Unidentified receipt £{u['amount']} from {u['payer']}", "trap": "S5"})

# ---------------------------------------------------------------- write
os.makedirs(OUT, exist_ok=True)


def dump(name, rows_, fields=None):
    def conv(v):
        if isinstance(v, D):
            return v.isoformat()
        if isinstance(v, Decimal):
            return f"{v:.2f}"
        if isinstance(v, bool):
            return "true" if v else "false"
        return v
    rows2 = [{k: conv(v) for k, v in r.items()} for r in rows_]
    write_csv(OUT, name, rows2, fields)


write_json(OUT, "empresa.json", COMPANY)
dump("staff.csv", staff)
dump("contractors.csv", contractors)
dump("landlords.csv", landlords)
dump("properties.csv", properties)
dump("units.csv", units, ["id", "property", "arthur_ref", "name", "label", "bedrooms", "market_rent"])
dump("tenants.csv", tenants)
dump("tenancies.csv", [{**{k: v for k, v in t.items() if k not in ("tenants",)}, "tenants": "|".join(t["tenants"])} for t in tenancies])
dump("rent_reviews.csv", rent_reviews)
dump("certificates.csv", certs)
dump("deposits.csv", deposits)
dump("issues.csv", issues)
dump("works_orders.csv", [{**w, "landlord_approval": w["landlord_approval"]} for w in works])
dump("contractor_invoices.csv", [{**{k: v for k, v in i.items() if k not in ("lines", "works_orders", "deducted")},
                                  "works_orders": "|".join(i["works_orders"]), "deducted": "|".join(i["deducted"])} for i in cinv])
dump("contractor_invoice_lines.csv", [{"invoice": i["id"], **l} for i in cinv for l in i["lines"]])
dump("rent_transactions.csv", rent_tx)
dump("client_bank.csv", bank_c)
dump("office_bank.csv", bank_o)
dump("statements.csv", statements)
dump("statement_lines.csv", st_lines, ["statement", "line", "kind", "property", "tenancy", "date", "amount", "description", "ref"])
dump("unidentified_receipts.csv", UNIDENT)
dump("hechos_comision_aldermoor.csv", S4)
dump("sales.csv", [{**x, "fee_rate": f"{x['fee_rate']:.4f}"} for x in sales])
dump("xero_invoices.csv", [{**{k: v for k, v in x.items() if k != "lines"}} for x in xinv])
dump("xero_invoice_lines.csv", [{"invoice": x["number"], **{k: v for k, v in l.items() if k in ("kind", "property", "net", "vat", "description")}} for x in xinv for l in x["lines"]],
     ["invoice", "kind", "property", "net", "vat", "description"])
dump("xero_bills.csv", bills)
dump("payroll.csv", payroll)
dump("vat_returns.csv", vat_returns)
dump("eventos.csv", sorted(eventos, key=lambda e: (e["date"], e["id"])))
dump("trampas.csv", TRAPS)

# ---------------------------------------------------------------- summary
per_c = [b for b in bank_c if P_START <= b["date"] <= P_END]
gas_now = []
for p in gas_assets:
    cs = sorted([c for c in certs if c["type"] == "Gas Safety Record" and c["property"] == p["id"]], key=lambda c: c["issued"])
    gas_now.append((p["id"], cs[-1]["expiry"], cs[-1]))
expired = sorted([(pid, e) for pid, e, c in gas_now if e < TODAY], key=lambda x: x[1])
soon = sorted([(pid, e) for pid, e, c in gas_now if TODAY <= e <= TODAY + TD(days=30)], key=lambda x: x[1])
resumen = {
    "period": [iso(P_START), iso(P_END)],
    "properties": len(properties), "units": len(units), "landlords": len([l for l in landlords if ll_props[l["code"]]]),
    "tenants": len(tenants), "tenancies": len(tenancies),
    "occupied_units_at_2026_11_30": len({t["unit"] for t in tenancies if active(t, P_END)}),
    "new_lets_in_period": len([t for t in tenancies if P_START <= t["start"] <= P_END]),
    "tenancies_ended_in_period": len([t for t in tenancies if t["end"] and P_START <= t["end"] <= P_END]),
    "rent_reviews_served_in_period": len([r for r in rent_reviews if P_START <= r["served"] <= P_END]),
    "certificates_issued_in_period": {k: len([c for c in certs if c["in_period"] and c["type"] == k]) for k in ("Gas Safety Record", "EICR", "EPC")},
    "gas_expired_at_2026_12_07": [{"property": pid, "address": pa(pid), "expiry": iso(e),
                                   "tenants": [tnames(t) for t in occupants(pid, TODAY)]} for pid, e in expired],
    "gas_expiring_2026_12_07_to_2027_01_06": [{"property": pid, "address": pa(pid), "expiry": iso(e),
                                                "tenants": [tnames(t) for t in occupants(pid, TODAY)]} for pid, e in soon],
    "issues": len(issues), "works_orders": len(works), "contractor_invoices": len(cinv),
    "rent_received_in_period": str(sum(-t["amount"] for t in rent_tx if t["type"] == "Payment received" and P_START <= t["date"] <= P_END)),
    "client_bank_receipts_in_period": str(sum(b["amount"] for b in per_c if b["amount"] > 0)),
    "client_bank_payments_in_period": str(sum(b["amount"] for b in per_c if b["amount"] < 0)),
    "client_bank_opening_2026_05_31": str(next(b["balance"] - b["amount"] for b in bank_c if b["date"] >= P_START)),
    "client_bank_closing_2026_11_30": str(bank_c[-1]["balance"]),
    "office_bank_closing_2026_11_30": str(bank_o[-1]["balance"]),
    "statements_in_period": len([s for s in statements if s["in_period"]]),
    "fees_invoiced_in_period_net": str(sum(x["net"] for x in xinv if x["type"] == "Landlord fees" and x["month"] in [f"{y}-{m:02d}" for y, m in PMONTHS])),
    "sales_completed_in_period": len([s for s in sales if s["status"] == "Completed" and s["completion"] >= P_START]),
    "sales_fees_invoiced_in_period_net": str(sum(x["net"] for x in xinv if x["type"] == "Sales fee" and x["date"] >= P_START)),
    "unidentified_receipts": [{k: (iso(v) if isinstance(v, D) else str(v)) for k, v in u.items()} for u in UNIDENT],
    "traps": len(TRAPS),
}
write_json(OUT, "_resumen.json", resumen)
print(json.dumps({k: v for k, v in resumen.items() if not isinstance(v, list)}, indent=1, default=str))
print("gas expired:", len(expired), "expiring 30d:", len(soon))
