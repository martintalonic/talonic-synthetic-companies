#!/usr/bin/env python3
"""Ground truth for 04 Delorme & Vasseur Conseil SAS (see _CONTROL/ficha.md).

Writes CSV/JSON tables to 04 .../_CONTROL/verdad. Deterministic (fixed seed), standard library only.
Usage: python3 _COMUN/generadores/verdad_04_delorme_vasseur.py [EMPRESAS_ROOT]

What it models: a 60-person management consultancy in Lyon. Engagements (missions) are agreed in a lettre de
mission, fixed fee (forfait) or time and materials (regie). Consultants log time in Harvest; invoices come out of
Pennylane as Factur-X; public bodies are invoiced through Chorus Pro. The fiscal year runs 1 June - 31 May, so the
period of the documents (1 Jun - 30 Nov 2026) is the first half of FY 2026-27. Missions still running in June that
started earlier carry their history from March 2026 (time, invoices), so budgets and balances are complete.
"""
import json
import os
import random
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import D, TD, money, months, add_months, month_end, iban, write_csv, write_json, default_root  # noqa: E402

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else default_root(__file__)
OUT = os.path.join(ROOT, "04 Delorme Vasseur Conseil - Francia", "_CONTROL", "verdad")
SEED = 4004
rng = random.Random(SEED)

START, END = D(2026, 6, 1), D(2026, 11, 30)      # period of the documents (parameter)
HIST = D(2026, 2, 2)                              # earliest history kept for missions still running in the period
EXPORT = D(2026, 12, 7)
FY_START = D(2026, 6, 1)                          # fiscal year 1 June - 31 May
ZERO = Decimal("0")
Q2 = Decimal("0.01")
TVA = Decimal("0.20")
HOURS_PER_DAY = Decimal("8")

HOL = {D(*x) for x in [(2026, 1, 1), (2026, 4, 6), (2026, 5, 1), (2026, 5, 8), (2026, 5, 14), (2026, 5, 25),
                        (2026, 7, 14), (2026, 8, 15), (2026, 11, 1), (2026, 11, 11), (2026, 12, 25),
                        (2027, 1, 1)]}


def R(*keys):
    """Deterministic generator per item, independent of the order things are generated in."""
    return random.Random("dv04|" + "|".join(map(str, keys)))


def q2(x):
    return Decimal(x).quantize(Q2, ROUND_HALF_UP)


def bd(d):
    return d.weekday() < 5 and d not in HOL


def next_bd(d):
    while not bd(d):
        d += TD(days=1)
    return d


def prev_bd(d):
    while not bd(d):
        d -= TD(days=1)
    return d


def add_bd(d, n):
    while n > 0:
        d += TD(days=1)
        if bd(d):
            n -= 1
    return d


def nth_bd(y, m, n):
    d, k = D(y, m, 1), 0
    while True:
        if bd(d):
            k += 1
            if k == n:
                return d
        d += TD(days=1)


def bdays(a, b):
    out, d = [], a
    while d <= b:
        if bd(d):
            out.append(d)
        d += TD(days=1)
    return out


def monday(d):
    return d - TD(days=d.weekday())


# ---------------------------------------------------------------- French identifiers (fictional, valid keys)
def luhn_ok(s):
    tot = 0
    for i, ch in enumerate(reversed(s)):
        n = int(ch)
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        tot += n
    return tot % 10 == 0


def make_siren(r, first="5"):
    while True:
        body = first + "".join(str(r.randint(0, 9)) for _ in range(7))
        for c in range(10):
            if luhn_ok(body + str(c)):
                return body + str(c)


def make_siret(siren, nic4="0001"):
    for c in range(10):
        if luhn_ok(siren + nic4 + str(c)):
            return siren + nic4 + str(c)


def tva_fr(siren):
    return f"FR{(12 + 3 * (int(siren) % 97)) % 97:02d}{siren}"


def rib_key(bank, guichet, account):
    return 97 - ((89 * int(bank) + 15 * int(guichet) + 3 * int(account)) % 97)


def iban_fr(bank, guichet, account):
    k = rib_key(bank, guichet, account)
    return iban("FR", f"{bank}{guichet}{account}{k:02d}")


def nir(sex, by, bm, dept, r):
    body = f"{1 if sex == 'M' else 2}{by % 100:02d}{bm:02d}{dept}{r.randint(1, 990):03d}{r.randint(1, 999):03d}"
    return body + f"{97 - int(body) % 97:02d}"


def fmt_siren(s):
    return f"{s[:3]} {s[3:6]} {s[6:9]}"


# ---------------------------------------------------------------- company
_r = R("company")
SIREN = make_siren(_r, "5")
COMPANY = {
    "legal_name": "Delorme & Vasseur Conseil", "forme": "SAS", "capital": "150000.00",
    "siren": SIREN, "siret": make_siret(SIREN, "0002"), "rcs": f"RCS Lyon {fmt_siren(SIREN)}",
    "tva": tva_fr(SIREN), "naf": "70.22Z", "naf_label": "Conseil pour les affaires et autres conseils de gestion",
    "address": "27 rue de la Charité", "cp": "69002", "city": "Lyon", "founded": 2009,
    "presidente": "Hélène Delorme", "dg": "Marc Vasseur",
    "partners_capital": ["Hélène Delorme (45 %)", "Marc Vasseur (45 %)", "Claire Lefebvre (5 %)", "Camille Girard (5 %)"],
    "email_domain": "delorme-vasseur-conseil.fr", "web": "www.delorme-vasseur-conseil.fr", "tel": "04 78 92 41 60",
    "bank": "Banque Rhodanienne de Crédit", "bank_agency": "Agence Lyon Cordeliers",
    "iban": iban_fr("17269", "00431", "04218734120"), "bic": "BRDCFRPPLYO",
    "fiscal_year": ["2026-06-01", "2027-05-31"], "tva_regime": "Réel normal, mensuel; option pour les débits",
    "convention_collective": "Syntec (IDCC 1486)", "urssaf": "URSSAF Rhône-Alpes",
    "data_period": [str(START), str(END)], "export_date": str(EXPORT), "history_from": str(HIST),
    "chorus_siret": None,
    "fy2025_26": {"revenue_ht": "7418600.00", "net_income": "628900.00", "closing": "2026-05-31", "ago": "2026-11-17"},
}
COMPANY["chorus_siret"] = COMPANY["siret"]
DOMAIN = COMPANY["email_domain"]

# ---------------------------------------------------------------- people
GRADES = {"ASS": "Associé", "DM": "Directeur de mission", "CS": "Consultant senior", "C": "Consultant", "A": "Analyste"}
GRADE_F = {"ASS": "Associée", "DM": "Directrice de mission", "CS": "Consultante senior", "C": "Consultante",
           "A": "Analyste"}
G26 = {"ASS": 2200, "DM": 1650, "CS": 1350, "C": 1050, "A": 780}     # standard daily rates 2026 (EUR HT)
COST_DAY = {"ASS": 1150, "DM": 640, "CS": 470, "C": 360, "A": 290}  # loaded internal cost per day

# id, name, sex, grade (or SUP), pole, reports_to, title (FR), entry, exit, monthly gross, birth year
P = [
    ("dv01", "Hélène Delorme", "F", "ASS", "STR", "", "Associée fondatrice, présidente", D(2009, 3, 2), None, 15200, 1968),
    ("dv02", "Marc Vasseur", "M", "ASS", "TRF", "dv01", "Associé fondateur, directeur général", D(2009, 3, 2), None, 15200, 1966),
    ("dv03", "Claire Lefebvre", "F", "ASS", "STR", "dv01", "Associée, pôle Stratégie", D(2012, 9, 3), None, 12400, 1976),
    ("dv04", "Julien Moreau", "M", "DM", "STR", "dv03", "Directeur de mission", D(2016, 1, 4), None, 7450, 1984),
    ("dv05", "Camille Girard", "F", "ASS", "TRF", "dv02", "Associée, pôle Transformation", D(2014, 4, 1), None, 12400, 1979),
    ("dv06", "Antoine Roux", "M", "DM", "TRF", "dv05", "Directeur de mission", D(2017, 9, 4), None, 7300, 1985),
    ("dv07", "Sophie Fournier", "F", "SUP", "ADM", "dv02", "Directrice administrative et financière", D(2015, 6, 1), None, 8300, 1977),
    ("dv08", "Nathalie Bonnet", "F", "SUP", "ADM", "dv07", "Comptable", D(2018, 2, 5), None, 3350, 1981),
    ("dv09", "Élodie Lambert", "F", "SUP", "ADM", "dv07", "Responsable RH", D(2019, 5, 6), None, 4650, 1983),
    ("dv10", "Thomas Mercier", "M", "CS", "STR", "dv04", "Consultant senior", D(2020, 9, 1), None, 5300, 1991),
    ("dv11", "Inès Garnier", "F", "SUP", "ADM", "dv02", "Responsable développement commercial", D(2021, 1, 4), None, 5250, 1987),
    ("dv12", "Paul Chevalier", "M", "SUP", "ADM", "dv01", "Office manager", D(2019, 10, 1), None, 3050, 1990),
    # strategy practice (Claire Lefebvre)
    ("dv13", "Mathilde Rousset", "F", "DM", "STR", "dv03", "Directrice de mission", D(2017, 2, 6), None, 7200, 1986),
    ("dv14", "Olivier Perrin", "M", "DM", "STR", "dv03", "Directeur de mission", D(2018, 9, 3), None, 7050, 1985),
    ("dv15", "Léa Fontaine", "F", "CS", "STR", "dv13", "Consultante senior", D(2021, 9, 1), None, 5150, 1993),
    ("dv16", "Hugo Marchand", "M", "CS", "STR", "dv14", "Consultant senior", D(2020, 1, 6), None, 5400, 1990),
    ("dv17", "Chloé Vidal", "F", "CS", "STR", "dv13", "Consultante senior", D(2022, 3, 1), None, 5050, 1993),
    ("dv18", "Maxime Dufour", "M", "C", "STR", "dv14", "Consultant", D(2023, 9, 4), None, 4150, 1996),
    ("dv19", "Pauline Masson", "F", "C", "STR", "dv13", "Consultante", D(2023, 1, 9), None, 4250, 1995),
    ("dv20", "Romain Gauthier", "M", "C", "STR", "dv14", "Consultant", D(2024, 9, 2), None, 3950, 1997),
    ("dv21", "Sarah Benali", "F", "C", "STR", "dv13", "Consultante", D(2024, 1, 8), None, 4050, 1996),
    ("dv22", "Lucas Bertrand", "M", "A", "STR", "dv14", "Analyste", D(2025, 9, 1), None, 3250, 2001),
    ("dv23", "Manon Robin", "F", "A", "STR", "dv13", "Analyste", D(2025, 2, 3), None, 3300, 2000),
    ("dv24", "Ambre Petit", "F", "A", "STR", "dv14", "Analyste", D(2026, 9, 1), None, 3200, 2002),
    # Julien Moreau's team
    ("dv25", "Nicolas Faure", "M", "CS", "STR", "dv04", "Consultant senior", D(2021, 3, 1), None, 5250, 1992),
    ("dv26", "Julie Lemaire", "F", "C", "STR", "dv04", "Consultante", D(2023, 9, 4), None, 4100, 1996),
    ("dv27", "Alexandre Morel", "M", "C", "STR", "dv04", "Consultant", D(2022, 9, 5), None, 4350, 1995),
    ("dv28", "Margaux Picard", "F", "C", "STR", "dv04", "Consultante", D(2024, 2, 5), None, 4000, 1997),
    ("dv29", "Quentin Brunet", "M", "C", "STR", "dv04", "Consultant", D(2023, 1, 9), None, 4200, 1995),
    ("dv30", "Clara Giraud", "F", "A", "STR", "dv04", "Analyste", D(2025, 9, 1), None, 3250, 2001),
    ("dv31", "Baptiste Henry", "M", "A", "STR", "dv04", "Analyste", D(2024, 9, 2), None, 3350, 2000),
    ("dv32", "Zoé Lacroix", "F", "A", "STR", "dv04", "Analyste", D(2025, 1, 6), None, 3300, 2000),
    # transformation practice (Camille Girard)
    ("dv33", "Stéphane Arnaud", "M", "DM", "TRF", "dv05", "Directeur de mission", D(2016, 5, 2), None, 7350, 1982),
    ("dv34", "Nadia Haddad", "F", "DM", "TRF", "dv05", "Directrice de mission", D(2018, 1, 8), None, 7150, 1985),
    ("dv35", "Vincent Leroy", "M", "CS", "TRF", "dv33", "Consultant senior", D(2020, 9, 1), None, 5350, 1990),
    ("dv36", "Aurélie Muller", "F", "CS", "TRF", "dv34", "Consultante senior", D(2021, 6, 1), None, 5200, 1991),
    ("dv37", "Benoît Colin", "M", "CS", "TRF", "dv33", "Consultant senior", D(2022, 1, 3), None, 5100, 1992),
    ("dv38", "Florian Garcia", "M", "C", "TRF", "dv33", "Consultant", D(2023, 3, 1), None, 4200, 1995),
    ("dv39", "Charlotte Noël", "F", "C", "TRF", "dv34", "Consultante", D(2022, 9, 5), None, 4300, 1995),
    ("dv40", "Nathan Girardin", "M", "A", "TRF", "dv33", "Analyste", D(2026, 9, 1), None, 3200, 2002),
    ("dv41", "Laura Guérin", "F", "C", "TRF", "dv34", "Consultante", D(2024, 1, 8), None, 4050, 1996),
    ("dv42", "Mehdi Bouaziz", "M", "C", "TRF", "dv33", "Consultant", D(2023, 9, 4), None, 4150, 1996),
    ("dv43", "Jade Mathieu", "F", "A", "TRF", "dv34", "Analyste", D(2025, 9, 1), None, 3250, 2001),
    ("dv44", "Théo Renaud", "M", "A", "TRF", "dv33", "Analyste", D(2024, 9, 2), None, 3350, 2000),
    ("dv45", "Lina Ferrand", "F", "A", "TRF", "dv34", "Analyste", D(2025, 3, 3), None, 3300, 2000),
    ("dv46", "Adrien Barbier", "M", "A", "TRF", "dv33", "Analyste", D(2025, 9, 1), None, 3250, 2001),
    # Antoine Roux's team
    ("dv47", "Céline Dumont", "F", "CS", "TRF", "dv06", "Consultante senior", D(2019, 9, 2), None, 5450, 1989),
    ("dv48", "Guillaume Rey", "M", "CS", "TRF", "dv06", "Consultant senior", D(2021, 9, 1), None, 5200, 1991),
    ("dv49", "Elsa Moulin", "F", "C", "TRF", "dv06", "Consultante", D(2023, 1, 9), None, 4250, 1995),
    ("dv50", "Damien Lucas", "M", "C", "TRF", "dv06", "Consultant", D(2022, 9, 5), None, 4350, 1994),
    ("dv51", "Amandine Roche", "F", "C", "TRF", "dv06", "Consultante", D(2024, 2, 5), None, 4000, 1997),
    ("dv52", "Yanis Chérif", "M", "C", "TRF", "dv06", "Consultant", D(2024, 9, 2), None, 3950, 1997),
    ("dv53", "Louise Martinez", "F", "A", "TRF", "dv06", "Analyste", D(2025, 9, 1), None, 3250, 2001),
    ("dv54", "Victor Lemoine", "M", "A", "TRF", "dv06", "Analyste", D(2024, 9, 2), None, 3350, 2000),
    ("dv55", "Anaïs Brun", "F", "A", "TRF", "dv06", "Analyste", D(2025, 1, 6), None, 3300, 2000),
    ("dv56", "Mathis Carpentier", "M", "A", "TRF", "dv06", "Analyste", D(2025, 9, 1), None, 3250, 2002),
    # administration
    ("dv57", "Laetitia Fabre", "F", "SUP", "ADM", "dv07", "Chargée de facturation et de recouvrement", D(2022, 4, 4), None, 2750, 1992),
    ("dv58", "Karim Benhamou", "M", "SUP", "ADM", "dv07", "Contrôleur de gestion", D(2023, 6, 5), None, 4050, 1990),
    ("dv59", "Sandrine Jacquet", "F", "SUP", "ADM", "dv09", "Gestionnaire paie et administration du personnel", D(2020, 11, 2), None, 3000, 1984),
    ("dv60", "Morgane Leclerc", "F", "SUP", "ADM", "dv11", "Chargée d'appels d'offres", D(2023, 10, 2), None, 3150, 1994),
    # left during the period (not in the current org chart)
    ("dv61", "Kévin Blanc", "M", "C", "TRF", "dv05", "Consultant", D(2023, 3, 6), D(2026, 9, 30), 4100, 1995),
]
# freelance subcontractors in Harvest (not employees): id, name, company, legal form, daily price (EUR HT), grade billed
EXT = [
    ("ext1", "Frédéric Aubert", "FA Conseil", "EI", 760, "CS"),
    ("ext2", "Isabelle Ricard", "Ricard Public Conseil", "SASU", 820, "CS"),
    ("ext3", "Bruno Delmas", "Delmas Data", "SASU", 690, "C"),
]

_TR = str.maketrans("àâäéèêëîïôöùûüçÀÂÉÈÊÎÔÙÛÇ", "aaaeeeeiioouuucAAEEEIOUUC")


def email_of(name):
    first, last = name.split(" ", 1)
    return f"{first.lower().translate(_TR)}.{last.lower().replace(' ', '-').translate(_TR)}@{DOMAIN}"


PEOPLE = {}
for (pid, name, sex, grade, pole, mgr, title, entry, exit_, gross, by) in P:
    rr = R("person", pid)
    PEOPLE[pid] = dict(id=pid, name=name, sex=sex, grade=grade, pole=pole, reports_to=mgr, title=title, entry=entry,
                       exit=exit_, gross=gross, birth_year=by, email=email_of(name), employee=True,
                       matricule=f"{int(pid[2:]) + 100:05d}", harvest=grade != "SUP" or pid == "dv11",
                       nir=nir(sex, by, rr.randint(1, 12), rr.choice(["69", "69", "69", "42", "01", "38", "71", "75", "13", "21"]), rr),
                       pas_rate=Decimal(str(rr.choice([3.2, 4.5, 5.8, 6.9, 7.5, 8.6, 9.9, 11.2, 12.8, 14.5]))) if gross > 3400
                       else Decimal(str(rr.choice([0.0, 1.5, 2.4, 3.1, 4.0]))),
                       cadre=grade != "SUP" or gross >= 3300, mandataire=pid in ("dv01", "dv02"))
for (eid, name, comp, form, price, grade) in EXT:
    PEOPLE[eid] = dict(id=eid, name=name, sex="F" if name.startswith("Isabelle") else "M", grade=grade, pole="EXT",
                       reports_to="", title=f"Consultant externe ({comp})", entry=D(2025, 1, 1), exit=None, gross=0,
                       birth_year=0, email=f"{name.split()[0].lower().translate(_TR)}@{comp.lower().replace(' ', '')}.fr",
                       employee=False, matricule="", harvest=True, nir="", pas_rate=ZERO, cadre=False, mandataire=False,
                       company=comp, legal_form=form, price=price)
EMAIL_SHARED = {"compta": f"comptabilite@{DOMAIN}", "rh": f"rh@{DOMAIN}", "contact": f"contact@{DOMAIN}",
                "factures": f"factures@{DOMAIN}"}


def active(pid, d):
    p = PEOPLE[pid]
    return p["entry"] <= d and (p["exit"] is None or d <= p["exit"])


# ---------------------------------------------------------------- clients
# code, legal name, short (SharePoint folder), Harvest name, kind, legal form/type, address, cp, city, sector,
# contact (name, role, email user), domain, pole, payment terms (days, end-of-month), extra delay mean, sd,
# Chorus: code service, engagement required, public category
CL = [
    ("C01", "Laboratoires Velcor", "Velcor", "Velcor Labs", "prive", "SA", "14 avenue Roberto Rossellini", "69100", "Villeurbanne",
     "Laboratoire pharmaceutique (génériques)", ("Bertrand Lacombe", "Directeur général délégué", "b.lacombe"), "velcor-labs.fr",
     "STR", (30, False), 3, 3, None, False, None),
    ("C02", "Transports Berthier & Fils", "Berthier", "Berthier Transports", "prive", "SAS", "112 boulevard Joliot-Curie", "69200",
     "Vénissieux", "Transport routier et logistique", ("Catherine Berthier", "Directrice générale", "c.berthier"),
     "transports-berthier.fr", "TRF", (30, False), 4, 3, None, False, None),
    ("C03", "Mécanique de Précision du Pilat", "MPP Pilat", "MPP", "prive", "SAS", "ZI du Coin, 8 rue des Forges", "42400",
     "Saint-Chamond", "Usinage de précision (aéronautique, médical)", ("Jean-Luc Faverjon", "Président", "jl.faverjon"),
     "mpp-pilat.fr", "TRF", (45, True), 9, 4, None, False, None),
    ("C04", "Groupe Hôtelier Saône-Lumière", "Saone-Lumiere", "Saône-Lumière Hôtels", "prive", "SAS", "6 quai Saint-Antoine",
     "69002", "Lyon", "Hôtellerie (11 hôtels en Auvergne-Rhône-Alpes)", ("Valérie Desgranges", "Directrice générale", "vdesgranges"),
     "saone-lumiere-hotels.fr", "STR", (30, False), 18, 6, None, False, None),
    ("C05", "Coopérative Laitière du Revermont", "Revermont", "Coop Revermont", "prive", "SCA", "Route de Ceyzériat",
     "01000", "Bourg-en-Bresse", "Coopérative laitière", ("Gilles Perraud", "Directeur", "g.perraud"),
     "coop-revermont.fr", "STR", (30, False), 2, 2, None, False, None),
    ("C06", "Textiles Croix-Paquet", "Croix-Paquet", "Croix-Paquet Textiles", "prive", "SAS", "3 place Croix-Paquet", "69001",
     "Lyon", "Textile technique et distribution", ("Anne-Sophie Mabire", "Directrice des opérations", "as.mabire"),
     "croixpaquet-textiles.fr", "TRF", (30, False), 1, 2, None, False, None),
    ("C07", "Néolab Software", "Neolab", "Néolab", "prive", "SAS", "54 rue de Gerland", "69007", "Lyon",
     "Éditeur de logiciels (SaaS laboratoires)", ("Raphaël Toussaint", "CEO", "raphael"), "neolab-software.io", "STR",
     (30, False), -2, 2, None, False, None),
    ("C08", "Éditions du Confluent", "Confluent", "Ed. Confluent", "prive", "SAS", "21 rue Smith", "69002", "Lyon",
     "Édition (scolaire et beaux livres)", ("Françoise Ollier", "Directrice générale", "f.ollier"), "editions-confluent.fr",
     "STR", (30, False), 12, 4, None, False, None),
    ("C09", "Clinique des Tilleuls", "Clinique des Tilleuls", "Clinique Tilleuls", "prive", "SAS", "41 rue Bossuet",
     "69006", "Lyon", "Clinique privée (chirurgie ambulatoire)", ("Dr Pierre-Yves Gaillard", "Directeur", "py.gaillard"),
     "clinique-tilleuls.fr", "TRF", (30, False), 16, 5, None, False, None),
    ("C10", "Vignobles Coteaux de Brouilly Réunis", "Brouilly", "Brouilly Réunis", "prive", "SCA", "Le Bourg",
     "69220", "Saint-Lager", "Cave coopérative viticole", ("Sébastien Dubost", "Directeur commercial", "s.dubost"),
     "brouilly-reunis.fr", "STR", (30, False), 9, 4, None, False, None),
    ("C11", "Groupe Ferroux Distribution", "Ferroux", "Ferroux", "prive", "SA", "2 avenue de Vizille", "38000",
     "Grenoble", "Distribution bricolage et matériaux (64 magasins)", ("Laurent Ferroux", "Directeur général", "l.ferroux"),
     "groupe-ferroux.fr", "TRF", (45, True), 6, 4, None, False, None),
    ("C12", "Alpes Ingénierie Fluides", "Alpes IF", "Alpes Ingénierie Fluides", "prive", "SAS", "9 avenue du Pré-Félin",
     "74940", "Annecy", "Ingénierie CVC et fluides", ("Damien Collomb", "Directeur général", "d.collomb"),
     "alpes-if.fr", "TRF", (30, False), 4, 3, None, False, None),
    ("C13", "Chocolaterie Morel-Vercors", "Morel-Vercors", "Morel Vercors", "prive", "SAS", "15 avenue Gambetta",
     "26100", "Romans-sur-Isère", "Chocolaterie industrielle", ("Hervé Morel", "Président", "herve.morel"),
     "morel-vercors.fr", "STR", (30, False), 0, 2, None, False, None),
    ("C14", "Rhodanienne de Plasturgie", "Rhodanienne", "Rhodanienne Plasturgie", "prive", "SAS",
     "Zone industrielle Nord, 22 rue Brillat-Savarin", "01100", "Oyonnax", "Injection plastique", ("Marion Ducret", "Directrice industrielle",
                                                                                                    "m.ducret"),
     "rhodanienne-plasturgie.fr", "TRF", (30, False), 2, 2, None, False, None),
    ("C15", "Assurances Mutuelles du Lyonnais", "AML", "AML Mutuelle", "prive", "SAM", "88 rue Servient", "69003", "Lyon",
     "Assurance mutuelle", ("Philippe Garnier-Revol", "Directeur général", "pgarnier-revol"), "aml-mutuelle.fr", "STR",
     (30, False), 1, 2, None, False, None),
    ("P01", "Communauté de communes des Coteaux d'Azergues", "CC Coteaux d'Azergues", "CC Coteaux d'Azergues", "public",
     "Établissement public de coopération intercommunale", "1 place de la Mairie", "69380", "Chazay-d'Azergues",
     "Intercommunalité (14 communes)", ("Sylvie Brossard", "Directrice générale des services", "dgs"),
     "cc-coteaux-azergues.fr", "STR", (30, False), 0, 0, "DGS", True, "collectivite"),
    ("P02", "Centre hospitalier intercommunal des Monts d'Or", "CHI Monts d'Or", "CHI Monts d'Or", "public",
     "Établissement public de santé", "2 chemin des Hospices", "69760", "Limonest", "Hôpital public (420 lits)",
     ("Benoît Rigaud", "Directeur adjoint, finances et admissions", "b.rigaud"), "chi-montsdor.fr", "TRF",
     (50, False), 0, 0, "FIN-FOURN", True, "hopital"),
    ("P03", "Syndicat mixte des eaux du Garon et du Gier", "SMEGG", "SMEGG", "public", "Syndicat mixte",
     "12 rue de la Gare", "69530", "Brignais", "Production et distribution d'eau potable",
     ("Marc-Antoine Pellet", "Directeur", "direction"), "smegg-eau.fr", "TRF", (30, False), 0, 0, None, True, "syndicat"),
    ("P04", "Rhône Solidaire Habitat", "Rhone Solidaire Habitat", "RSH (OPH)", "public", "Office public de l'habitat",
     "45 cours Gambetta", "69003", "Lyon", "Bailleur social (9 800 logements)",
     ("Agnès Vautrin", "Directrice du patrimoine", "a.vautrin"), "rhone-solidaire-habitat.fr", "STR", (30, False), 0, 0,
     "DIR-PATRIMOINE", True, "oph"),
    ("P05", "Régie des transports de l'Ouest lyonnais", "RTOL", "RTOL", "public", "Établissement public industriel et commercial",
     "30 avenue Charles de Gaulle", "69160", "Tassin-la-Demi-Lune", "Transport public de voyageurs",
     ("Karine Lopez", "Directrice de la transformation", "k.lopez"), "rtol-transports.fr", "TRF", (30, False), 0, 0,
     None, True, "epic"),
    ("P06", "Institut national supérieur des métiers du textile", "INSMT", "INSMT Roanne", "public",
     "Établissement public à caractère administratif", "11 rue Albert Thomas", "42300", "Roanne",
     "Enseignement supérieur", ("Hélène Brunel", "Secrétaire générale", "sg"), "insmt.fr", "TRF", (30, False), 0, 0,
     "SG-ACHATS", False, "epa"),
    ("P07", "Commune de Saint-Vérand-les-Monts", "Saint-Verand-les-Monts", "Mairie St-Vérand", "public", "Commune",
     "Place de l'Église", "69620", "Saint-Vérand-les-Monts", "Commune (4 200 habitants)",
     ("Josiane Bréchard", "Maire", "mairie"), "saintverandlesmonts.fr", "STR", (30, False), 0, 0, None, False, "commune"),
]
CLIENTS = {}
for c in CL:
    (code, legal, short, hv, kind, form, addr, cp, city, sector, contact, dom, pole, terms, delay, sd, svc, eng, cat) = c
    rr = R("client", code)
    siren = make_siren(rr, "2" if kind == "public" else rr.choice(["3", "4", "5", "7", "8"]))
    full = legal if kind == "public" else f"{legal} {form}" if form not in ("SCA", "SAM") else legal
    penny = (legal if kind == "public" else f"{legal} {form}").upper()
    CLIENTS[code] = dict(code=code, legal=legal, legal_full=full, short=short, harvest=hv, pennylane=penny,
                         sharepoint=short, kind=kind, form=form, address=addr, cp=cp, city=city, sector=sector,
                         contact=contact[0], contact_role=contact[1], contact_email=f"{contact[2]}@{dom}",
                         domain=dom, pole=pole, terms_days=terms[0], terms_eom=terms[1], delay=delay, delay_sd=sd,
                         chorus=kind == "public", code_service=svc, engagement_required=eng, public_cat=cat,
                         siren=siren, siret=make_siret(siren, "0001" if kind == "public" else "0002"),
                         tva=tva_fr(siren), aux=("411" + "".join(ch for ch in short.upper().translate(_TR) if ch.isalnum())[:8]))

# ---------------------------------------------------------------- missions (lettres de mission)
G_FERROUX = {"ASS": 2100, "DM": 1600, "CS": 1250, "C": 980, "A": 740}
G_BERTHIER = {"ASS": 2100, "DM": 1570, "CS": 1280, "C": 1000, "A": 740}
G_CHIMO = {"ASS": 1900, "DM": 1450, "CS": 1150, "C": 900, "A": 680}
G_RTOL = {"ASS": 1950, "DM": 1500, "CS": 1180, "C": 920, "A": 700}

# code, client, title, pole, kind, partner, dm, signed, start, end (planned), closed?, rates, forfait HT, budget days,
# effort ratio (actual / budget for forfaits; FTE for regie), frais, acompte %, milestones [(label, pct, date)],
# engagement ref, team [(person, weight)]
M = [
    ("STR-2603", "C01", "Plan stratégique 2027-2031", "STR", "forfait", "dv01", "dv04", D(2026, 2, 24), D(2026, 3, 2),
     D(2026, 9, 30), True, G26, 248000, 180, Decimal("0.95"), "inclus", 30,
     [("Diagnostic stratégique validé en comité de pilotage", 30, D(2026, 5, 12)),
      ("Remise du plan stratégique 2027-2031", 40, D(2026, 9, 30))], None,
     [("dv01", 3), ("dv03", 3), ("dv04", 18), ("dv10", 22), ("dv26", 24), ("dv30", 22)]),
    ("STR-2604", "C04", "Revue stratégique du portefeuille hôtelier", "STR", "regie", "dv03", "dv13", D(2026, 4, 8),
     D(2026, 4, 13), D(2026, 7, 31), True, G26, None, None, Decimal("3.4"), "reel", 0, [], None,
     [("dv03", 1), ("dv13", 4), ("dv15", 9), ("dv19", 10), ("dv23", 8), ("dv18", 8), ("dv22", 7)]),
    ("STR-2605", "C05", "Stratégie de diversification produits frais", "STR", "forfait", "dv03", "dv14", D(2026, 5, 6),
     D(2026, 5, 11), D(2026, 10, 30), True, G26, 112000, 80, Decimal("1.27"), "forfait4", 30,
     [("Diagnostic et pistes de diversification", 30, D(2026, 7, 17)),
      ("Plan de diversification et business plans", 40, D(2026, 10, 30))], None,
     [("dv03", 2), ("dv14", 12), ("dv16", 26), ("dv20", 30), ("dv22", 22)]),
    ("STR-2606", "C07", "Due diligence commerciale - levée de fonds série B", "STR", "forfait", "dv03", "dv04",
     D(2026, 6, 3), D(2026, 6, 8), D(2026, 7, 17), True, G26, 72000, 48, Decimal("0.94"), "inclus", 50,
     [("Remise du rapport de due diligence", 50, D(2026, 7, 17))], None,
     [("dv03", 3), ("dv04", 12), ("dv25", 30), ("dv28", 30), ("dv32", 20), ("ext3", 25)]),
    ("STR-2607", "C10", "Stratégie commerciale export Asie du Sud-Est", "STR", "regie", "dv03", "dv13", D(2026, 6, 24),
     D(2026, 7, 1), D(2026, 9, 30), False, G26, None, None, Decimal("2.6"), "reel", 0, [], None,
     [("dv03", 1), ("dv13", 4), ("dv17", 10), ("dv21", 10), ("dv23", 7), ("dv22", 8)]),
    ("STR-2609", "C15", "Schéma directeur stratégique Horizon 2030", "STR", "forfait", "dv01", "dv04", D(2026, 9, 2),
     D(2026, 9, 7), D(2027, 1, 29), False, G26, 214000, 150, Decimal("1.00"), "inclus", 30,
     [("Diagnostic et ambitions validés", 30, D(2026, 11, 20)), ("Schéma directeur final", 40, D(2027, 1, 29))], None,
     [("dv01", 3), ("dv03", 3), ("dv04", 16), ("dv25", 26), ("dv29", 28), ("dv24", 24), ("dv26", 22), ("dv32", 18)]),
    ("STR-2610", "C01", "Déploiement du plan export - accompagnement", "STR", "regie", "dv03", "dv04", D(2026, 9, 29),
     D(2026, 10, 5), D(2027, 3, 31), False, G26, None, None, Decimal("2.8"), "reel", 0, [], None,
     [("dv03", 1), ("dv04", 4), ("dv10", 10), ("dv27", 7), ("dv26", 9), ("dv30", 8), ("dv31", 6)]),
    ("STR-2611", "C08", "Diagnostic stratégique et business plan numérique", "STR", "forfait", "dv03", "dv14",
     D(2026, 6, 10), D(2026, 6, 15), D(2026, 9, 25), True, G26, 38500, 26, Decimal("0.95"), "inclus", 30,
     [("Remise du diagnostic et du business plan", 70, D(2026, 9, 25))], None,
     [("dv03", 2), ("dv14", 10), ("dv16", 18), ("dv18", 30), ("dv22", 20)]),
    ("STR-2608", "C13", "Croissance externe - screening et approche de cibles", "STR", "forfait", "dv03", "dv13",
     D(2026, 8, 18), D(2026, 8, 24), D(2026, 11, 27), True, G26, 78000, 56, Decimal("1.16"), "reel", 30,
     [("Long list et short list validées", 30, D(2026, 10, 9)), ("Rapport final et approche des cibles", 40, D(2026, 11, 27))],
     None, [("dv03", 2), ("dv13", 10), ("dv15", 24), ("dv19", 24), ("dv23", 18), ("dv16", 14)]),
    ("STR-2601P", "P01", "Élaboration du projet de territoire 2026-2032", "STR", "forfait", "dv03", "dv14", D(2026, 5, 22),
     D(2026, 6, 1), D(2026, 12, 18), False, G26, 96000, 68, Decimal("0.96"), "inclus", 0,
     [("Phase 1 - diagnostic territorial", 40, D(2026, 9, 18)), ("Phase 2 - enjeux et orientations", 30, D(2026, 11, 13)),
      ("Phase 3 - programme d'actions", 30, D(2026, 12, 18))], "BC 2026-118",
     [("dv03", 2), ("dv14", 10), ("dv17", 22), ("dv20", 20), ("dv32", 22), ("dv18", 16)]),
    ("STR-2602P", "P04", "Plan stratégique de patrimoine 2027-2036", "STR", "forfait", "dv03", "dv04", D(2026, 5, 12),
     D(2026, 5, 18), D(2026, 12, 18), False, G26, 118000, 86, Decimal("0.93"), "inclus", 0,
     [("Diagnostic patrimonial", 30, D(2026, 7, 10)), ("Scénarios d'évolution du patrimoine", 40, D(2026, 10, 23)),
      ("Plan stratégique de patrimoine", 30, D(2026, 12, 18))], "2026-EJ-00731",
     [("dv03", 2), ("dv04", 10), ("dv10", 16), ("dv28", 22), ("dv32", 18), ("dv31", 14), ("dv16", 16)]),
    ("STR-2612P", "P07", "Analyse financière rétrospective et prospective 2027-2031", "STR", "forfait", "dv03", "dv14",
     D(2026, 9, 28), D(2026, 10, 5), D(2026, 11, 27), True, G26, 18600, 13, Decimal("0.95"), "inclus", 0,
     [("Rapport d'analyse financière", 100, D(2026, 11, 27))], None,
     [("dv14", 6), ("dv18", 12), ("dv22", 10)]),
    # transformation practice
    ("TRF-2603", "C02", "Transformation de la fonction achats", "TRF", "regie", "dv05", "dv06", D(2026, 3, 5),
     D(2026, 3, 16), D(2026, 10, 30), True, G_BERTHIER, None, None, Decimal("3.4"), "inclus", 0, [], None,
     [("dv05", 1), ("dv06", 4), ("dv48", 9), ("dv49", 9), ("ext1", 5)]),
    ("TRF-2604", "C03", "Lean management - atelier usinage", "TRF", "forfait", "dv05", "dv33", D(2026, 4, 14),
     D(2026, 4, 20), D(2026, 9, 30), True, G26, 168000, 122, Decimal("0.96"), "reel", 30,
     [("Diagnostic flux et chantiers pilotes", 30, D(2026, 6, 26)), ("Déploiement et bilan", 40, D(2026, 9, 30))], None,
     [("dv05", 2), ("dv33", 12), ("dv35", 26), ("dv38", 28), ("dv44", 20), ("dv46", 18)]),
    ("TRF-2605", "C11", "PMO du programme de transformation logistique", "TRF", "regie", "dv02", "dv06", D(2026, 4, 28),
     D(2026, 5, 4), D(2027, 3, 31), False, G_FERROUX, None, None, Decimal("5.2"), "reel", 0, [], None,
     [("dv02", 2), ("dv05", 1), ("dv06", 6), ("dv47", 11), ("dv50", 10), ("dv54", 9), ("dv51", 9), ("dv56", 7), ("ext3", 5)]),
    ("TRF-2606", "C06", "Réorganisation de la supply chain aval", "TRF", "forfait", "dv05", "dv34", D(2026, 5, 27),
     D(2026, 6, 1), D(2026, 10, 30), True, G26, 98000, 72, Decimal("0.95"), "forfait5", 30,
     [("Diagnostic et cible", 30, D(2026, 7, 24)), ("Plan de mise en oeuvre", 40, D(2026, 10, 30))], None,
     [("dv05", 2), ("dv34", 12), ("dv36", 18), ("dv39", 26), ("ext1", 18)]),
    ("TRF-2607", "C09", "Optimisation du parcours patient ambulatoire et du bloc", "TRF", "regie", "dv05", "dv34",
     D(2026, 6, 29), D(2026, 7, 6), D(2026, 11, 27), True, G26, None, None, Decimal("3.2"), "inclus", 0, [], None,
     [("dv05", 1), ("dv34", 4), ("dv36", 8), ("dv41", 9), ("dv45", 8)]),
    ("TRF-2608", "C12", "Mise en place d'un PMO et d'outils de pilotage de la performance", "TRF", "regie", "dv05",
     "dv33", D(2026, 7, 15), D(2026, 7, 20), D(2027, 1, 29), False, G26, None, None, Decimal("2.8"), "reel", 0, [],
     None, [("dv05", 1), ("dv33", 4), ("dv37", 10), ("dv42", 10), ("dv46", 6)]),
    ("TRF-2609", "C14", "Plan de performance industrielle 2027", "TRF", "forfait", "dv05", "dv06", D(2026, 10, 2),
     D(2026, 9, 14), D(2027, 2, 26), False, G26, 154000, 110, Decimal("1.00"), "reel", 30,
     [("Diagnostic de performance", 30, D(2026, 12, 18)), ("Plan de performance et feuille de route", 40, D(2027, 2, 26))],
     None, [("dv05", 2), ("dv06", 10), ("dv48", 22), ("dv52", 26), ("dv55", 20), ("dv53", 14)]),
    ("TRF-2601P", "P02", "Réorganisation des admissions et préparation de la certification", "TRF", "regie", "dv02",
     "dv34", D(2026, 5, 25), D(2026, 6, 1), D(2026, 11, 27), True, G_CHIMO, None, None, Decimal("2.6"), "inclus", 0, [],
     "BC-2026-0412", [("dv02", 1), ("dv34", 3), ("ext2", 9), ("dv39", 7), ("dv43", 9)]),
    ("TRF-2602P", "P03", "Audit organisationnel et schéma de mutualisation des services", "TRF", "forfait", "dv05",
     "dv33", D(2026, 6, 5), D(2026, 6, 15), D(2026, 9, 30), True, G26, 58500, 42, Decimal("0.95"), "inclus", 0,
     [("Phase 1 - audit organisationnel", 40, D(2026, 7, 24)), ("Phase 2 - schéma de mutualisation", 60, D(2026, 10, 1))],
     "2026/0093", [("dv33", 8), ("ext2", 14), ("dv41", 18), ("dv53", 16)]),
    ("TRF-2603P", "P05", "Conduite du changement - nouveau système billettique", "TRF", "regie", "dv05", "dv06",
     D(2026, 8, 27), D(2026, 9, 1), D(2027, 2, 26), False, G_RTOL, None, None, Decimal("2.8"), "inclus", 0, [],
     "CMD-26-00385", [("dv05", 1), ("dv06", 3), ("dv35", 9), ("dv51", 8), ("dv55", 8), ("dv40", 8)]),
    ("TRF-2604P", "P06", "Diagnostic organisationnel des fonctions support", "TRF", "forfait", "dv05", "dv34",
     D(2026, 8, 31), D(2026, 9, 7), D(2026, 11, 20), True, G26, 29800, 20, Decimal("1.03"), "inclus", 0,
     [("Rapport de diagnostic et recommandations", 100, D(2026, 11, 20))], None,
     [("dv34", 6), ("dv49", 14), ("dv45", 12)]),
    ("TRF-2610", "C07", "Structuration des opérations - phase scale-up", "TRF", "regie", "dv05", "dv33", D(2026, 10, 26),
     D(2026, 11, 2), D(2027, 2, 26), False, G26, None, None, Decimal("2.6"), "inclus", 0, [], None,
     [("dv33", 3), ("dv37", 9), ("dv61", 0), ("dv44", 8), ("ext3", 5)]),
    ("STR-2613", "C04", "Plan de repositionnement de trois hôtels", "STR", "forfait", "dv03", "dv13", D(2026, 9, 9),
     D(2026, 9, 14), D(2027, 1, 15), False, G26, 86000, 62, Decimal("1.00"), "reel", 30,
     [("Diagnostic des trois établissements", 30, D(2026, 11, 6)), ("Plans de repositionnement", 40, D(2027, 1, 15))], None,
     [("dv03", 2), ("dv13", 8), ("dv18", 26), ("dv27", 24), ("dv30", 22)]),
    ("STR-2614", "C15", "Étude de marché - assurance emprunteur", "STR", "forfait", "dv01", "dv14", D(2026, 5, 29),
     D(2026, 6, 3), D(2026, 7, 31), True, G26, 61000, 44, Decimal("0.97"), "inclus", 40,
     [("Rapport d'étude de marché", 60, D(2026, 7, 31))], None,
     [("dv01", 2), ("dv14", 8), ("dv29", 30), ("dv27", 26), ("dv31", 22), ("dv28", 20)]),
    ("TRF-2611", "C11", "Diagnostic de l'organisation des magasins", "TRF", "forfait", "dv02", "dv34", D(2026, 6, 30),
     D(2026, 7, 6), D(2026, 10, 30), True, G_FERROUX, 104000, 84, Decimal("0.97"), "reel", 30,
     [("Diagnostic de 12 magasins pilotes", 30, D(2026, 9, 11)), ("Modèle d'organisation cible", 40, D(2026, 10, 30))], None,
     [("dv02", 1), ("dv34", 6), ("dv52", 26), ("dv53", 22), ("dv55", 22), ("dv61", 14)]),
    ("TRF-2612", "C03", "Déploiement lean - atelier assemblage", "TRF", "regie", "dv05", "dv33", D(2026, 9, 25),
     D(2026, 10, 5), D(2027, 1, 29), False, G26, None, None, Decimal("2.2"), "reel", 0, [], None,
     [("dv33", 2), ("dv38", 10), ("dv44", 9), ("dv40", 6)]),
    ("TRF-2613", "C02", "Déploiement des catégories achats - vague 2", "TRF", "regie", "dv05", "dv06", D(2026, 10, 22),
     D(2026, 11, 2), D(2027, 3, 31), False, G_BERTHIER, None, None, Decimal("2.0"), "inclus", 0, [], None,
     [("dv06", 2), ("dv49", 9), ("dv53", 7), ("dv56", 6)]),
]
KEEP = {"STR-2611", "STR-2612P", "TRF-2604P"}
M = [m[:12] + ((int(round(m[12] * 1.3 / 1000)) * 1000, int(round(m[13] * 1.3)), m[14]) if m[4] == "forfait" and m[0] not in KEEP
               else (m[12], m[13], (m[14] * Decimal("1.35")).quantize(Decimal("0.1")) if m[4] == "regie" else m[14])) + m[15:]
     for m in M]
MISSIONS = {}
for m in M:
    (code, cli, title, pole, kind, partner, dm, signed, start, end, closed, rates, amount, budget, effort, frais,
     acompte, ms, eng, team) = m
    MISSIONS[code] = dict(code=code, client=cli, title=title, pole=pole, kind=kind, partner=partner, dm=dm,
                          signed=signed, start=start, end=end, closed=closed, rates=dict(rates),
                          amount=Decimal(amount) if amount else None, budget_days=budget, effort=effort, frais=frais,
                          acompte=acompte, milestones=ms, engagement=eng, team=[t for t in team if t[1] > 0])
# Brouilly: the lettre de mission ends on 30/09/2026; the work goes on to 30/11 on an email agreement (trap)
MISSIONS["STR-2607"]["work_end"] = D(2026, 11, 27)
for _c in ("STR-2609", "STR-2610", "TRF-2605", "TRF-2608", "TRF-2609", "TRF-2603P", "TRF-2610", "STR-2601P", "STR-2602P",
           "STR-2613", "TRF-2612", "TRF-2613"):
    MISSIONS[_c]["work_end"] = END
for _m in MISSIONS.values():
    _m.setdefault("work_end", _m["end"])
# Harvest project names as the team typed them
HARVEST_NAME = {
    "STR-2603": "Plan stratégique 2027-2031", "STR-2604": "Revue portefeuille hôtels", "STR-2605": "Diversification produits frais",
    "STR-2606": "DD commerciale série B", "STR-2607": "Export Asie SE", "STR-2609": "Schéma directeur 2030",
    "STR-2610": "Déploiement plan export", "STR-2611": "Diag strat + BP numérique", "STR-2608": "Croissance externe - screening",
    "STR-2601P": "Projet de territoire", "STR-2602P": "PSP 2027-2036", "STR-2612P": "Analyse financière prospective",
    "TRF-2603": "Transfo achats", "TRF-2604": "Lean atelier usinage", "TRF-2605": "PMO transfo logistique",
    "TRF-2606": "Supply chain aval", "TRF-2607": "Parcours patient & bloc", "TRF-2608": "PMO & pilotage perf",
    "TRF-2609": "Plan perf industrielle 2027", "TRF-2601P": "Admissions & certification", "TRF-2602P": "Audit orga mutualisation",
    "TRF-2603P": "Conduite du changement billettique", "TRF-2604P": "Diag fonctions support", "TRF-2610": "Ops scale-up",
    "STR-2613": "Repositionnement 3 hôtels", "STR-2614": "Etude marché assurance emprunteur", "TRF-2611": "Diag orga magasins",
    "TRF-2612": "Lean assemblage", "TRF-2613": "Catégories achats vague 2",
}
INTERNAL = [  # code, Harvest project name, tasks
    ("INT-AV", "Avant-vente et propositions", ["Proposition commerciale", "Réponse à appel d'offres", "Soutenance"]),
    ("INT-FOR", "Formation", ["Formation suivie", "Formation dispensée"]),
    ("INT-VIE", "Vie du cabinet", ["Réunion interne", "Recrutement", "Capitalisation"]),
    ("INT-DIR", "Direction du cabinet", ["Direction", "Développement commercial"]),
    ("INT-IC", "Intercontrat", ["Intercontrat"]),
    ("INT-ABS", "Absences", ["Congés payés", "Jours de repos (forfait jours)"]),
]

# ---------------------------------------------------------------- leave
LEAVE = defaultdict(set)
for pid, p in PEOPLE.items():
    if not p["employee"]:
        continue
    rr = R("leave", pid)
    wk = rr.choice([D(2026, 7, 13), D(2026, 7, 20), D(2026, 7, 27), D(2026, 8, 3), D(2026, 8, 10)])
    if p["entry"] > D(2026, 6, 1):
        wk = None
    if wk:
        for d in bdays(wk, wk + TD(days=18)):
            LEAVE[pid].add(d)
    if rr.random() < 0.6:
        LEAVE[pid].add(D(2026, 7, 13))
    for (y, mth) in months(2026, 2, 2026, 11):
        if mth in (7, 8):
            continue
        days = [d for d in bdays(D(y, mth, 1), month_end(y, mth)) if d not in LEAVE[pid]]
        if p["cadre"] and days and rr.random() < 0.85:
            LEAVE[pid].add(rr.choice(days))
    if rr.random() < 0.55:
        for d in bdays(D(2026, 10, 26), D(2026, 10, 30))[rr.randint(0, 2):]:
            LEAVE[pid].add(d)
    if rr.random() < 0.5:
        LEAVE[pid].add(D(2026, 5, 15))
    if rr.random() < 0.3:
        for d in bdays(D(2026, 4, 20), D(2026, 4, 24)):
            LEAVE[pid].add(d)
    if rr.random() < 0.25:
        for d in bdays(D(2026, 2, 16), D(2026, 2, 20)):
            LEAVE[pid].add(d)
LEAVE_TYPE = {}
for pid, ds in LEAVE.items():
    rr = R("leavetype", pid)
    for d in sorted(ds):
        LEAVE_TYPE[(pid, d)] = "Jours de repos (forfait jours)" if (d.month not in (7, 8) and rr.random() < 0.6 and PEOPLE[pid]["cadre"]) else "Congés payés"

# ---------------------------------------------------------------- time entries (Harvest)
PHASES = [(0.0, "Cadrage"), (0.12, "Diagnostic"), (0.40, "Ateliers"), (0.72, "Analyse et recommandations"),
          (0.88, "Rédaction des livrables")]
NOTES = {
    "Cadrage": ["Réunion de lancement", "Préparation du kick-off", "Note de cadrage", "Planning détaillé", "Revue documentaire",
                "Collecte des données", "Liste des entretiens"],
    "Diagnostic": ["Entretiens direction", "Entretiens managers", "Analyse des données", "Visite de site", "Benchmark",
                   "Synthèse des entretiens", "Analyse financière", "Cartographie des processus", "Questionnaire"],
    "Ateliers": ["Atelier de co-construction", "Préparation atelier", "Animation atelier", "Compte rendu atelier",
                 "Atelier avec les équipes", "Restitution intermédiaire"],
    "Analyse et recommandations": ["Scénarios", "Business plan", "Chiffrage des leviers", "Feuille de route",
                                   "Recommandations", "Modélisation", "Analyse d'impacts"],
    "Rédaction des livrables": ["Rédaction rapport", "Relecture", "Mise en forme du livrable", "Préparation restitution",
                                "Support de restitution", "Synthèse exécutive"],
    "Gestion de mission": ["Point d'avancement client", "Pilotage mission", "Point équipe", "Préparation COPIL",
                           "Comité de pilotage", "Suivi budget"],
}
PMO_NOTES = ["Revue hebdomadaire du portefeuille projets", "Mise à jour du tableau de bord", "Comité opérationnel",
             "Suivi des risques", "Préparation comité programme", "Animation réunion chefs de projet",
             "Mise à jour planning directeur", "Reporting mensuel", "Suivi des plans d'action"]


def task_for(m, d, pid):
    span = max(1, (m["work_end"] - m["start"]).days)
    x = (d - m["start"]).days / span
    rr = R("task", m["code"], pid, d)
    if pid == m["dm"] and rr.random() < 0.45:
        return "Gestion de mission"
    if pid in ("dv01", "dv02", "dv03", "dv05"):
        return "Gestion de mission" if rr.random() < 0.6 else "Comité de pilotage" if rr.random() < 0.5 else "Analyse et recommandations"
    if m["kind"] == "regie" and ("PMO" in m["title"] or "changement" in m["title"]):
        return rr.choice(["Pilotage programme", "Pilotage programme", "Accompagnement des équipes", "Reporting"])
    ph = PHASES[0][1]
    for thr, name in PHASES:
        if x >= thr:
            ph = name
    return ph


def note_for(task, m, d, pid):
    rr = R("note", m["code"], pid, d, task)
    if task in ("Pilotage programme", "Reporting", "Accompagnement des équipes"):
        return rr.choice(PMO_NOTES) if rr.random() < 0.8 else ""
    if task == "Comité de pilotage":
        return rr.choice(["Préparation COPIL", "COPIL", "Relecture support COPIL"])
    if rr.random() < 0.12:
        return ""
    return rr.choice(NOTES.get(task, NOTES["Gestion de mission"]))


def weeks_between(a, b):
    w, out = monday(a), []
    while w <= b:
        out.append(w)
        w += TD(days=7)
    return out


def desired_days(m):
    if m["kind"] != "forfait":
        return None
    t = Decimal(m["budget_days"]) * m["effort"]
    if m["work_end"] < m["end"] or not m["closed"]:
        full = len(bdays(m["start"], m["end"]))
        t = t * Decimal(len(bdays(m["start"], m["work_end"]))) / Decimal(full)
    return t


def build_entries(mult):
    # target days per person per mission
    ASSIGN = []  # (mission, pid, days target)
    for code, m in MISSIONS.items():
        wd = len(bdays(m["start"], m["work_end"]))
        if m["kind"] == "forfait":
            target = Decimal(m["budget_days"]) * m["effort"]
            if m["work_end"] < m["end"] or not m["closed"]:
                # ongoing forfait: effort already spent in proportion to elapsed time
                full = len(bdays(m["start"], m["end"]))
                target = target * Decimal(wd) / Decimal(full)
        else:
            target = m["effort"] * wd * Decimal("0.82")
        target = target * mult.get(code, Decimal(1))
        tw = sum(w for _, w in m["team"])
        for pid, w in m["team"]:
            ASSIGN.append((code, pid, target * Decimal(w) / Decimal(tw)))

    # halves per person per week
    DEMAND = defaultdict(lambda: defaultdict(float))  # (pid, week) -> mission -> halves
    for code, pid, days in ASSIGN:
        m = MISSIONS[code]
        a = max(m["start"], PEOPLE[pid]["entry"])
        b = m["work_end"] if PEOPLE[pid]["exit"] is None else min(m["work_end"], PEOPLE[pid]["exit"])
        wks = [w for w in weeks_between(a, b) if any(bd(w + TD(days=i)) for i in range(5))]
        if not wks:
            continue
        per = float(days) * 2 / len(wks)
        carry = R("carry", code, pid).random() * 0.5
        for w in wks:
            carry += per
            n = int(carry)
            carry -= n
            if n:
                DEMAND[(pid, w)][code] += n

    ENTRIES = []  # time entries
    INTERNAL_POOL = {"partner": [("INT-DIR", "Direction", 5), ("INT-DIR", "Développement commercial", 4),
                                 ("INT-AV", "Proposition commerciale", 3), ("INT-VIE", "Réunion interne", 1)],
                     "DM": [("INT-AV", "Proposition commerciale", 4), ("INT-VIE", "Réunion interne", 2),
                            ("INT-VIE", "Recrutement", 1), ("INT-FOR", "Formation dispensée", 1)],
                     "staff": [("INT-IC", "Intercontrat", 4), ("INT-AV", "Proposition commerciale", 2),
                               ("INT-FOR", "Formation suivie", 2), ("INT-VIE", "Capitalisation", 2),
                               ("INT-VIE", "Réunion interne", 1)],
                     "sales": [("INT-AV", "Réponse à appel d'offres", 5), ("INT-AV", "Proposition commerciale", 4),
                               ("INT-AV", "Soutenance", 1)]}


    def pick_internal(pid, d, k):
        p = PEOPLE[pid]
        pool = INTERNAL_POOL["sales" if pid == "dv11" else "partner" if p["grade"] == "ASS" else "DM" if p["grade"] == "DM" else "staff"]
        rr = R("int", pid, d, k)
        tot = sum(w for *_, w in pool)
        x = rr.random() * tot
        for proj, task, w in pool:
            x -= w
            if x <= 0:
                return proj, task
        return pool[-1][:2]


    all_weeks = weeks_between(HIST, END)
    for pid, p in PEOPLE.items():
        if not p["harvest"]:
            continue
        for w in all_weeks:
            days = [w + TD(days=i) for i in range(5) if bd(w + TD(days=i)) and HIST <= w + TD(days=i) <= END and active(pid, w + TD(days=i))]
            if not days:
                continue
            work_days = [d for d in days if d not in LEAVE[pid]]
            cap = len(work_days) * 2
            dem = dict(DEMAND.get((pid, w), {}))
            # only missions running on those days
            tot = sum(dem.values())
            if tot > cap and tot > 0:
                f = cap / tot
                dem = {k: int(v * f) for k, v in dem.items()}
            slots = []
            for code in sorted(dem):
                m = MISSIONS[code]
                ok_days = [d for d in work_days if m["start"] <= d <= m["work_end"]]
                if not ok_days:
                    continue
                slots += [code] * min(int(dem[code]), len(ok_days) * 2)
            slots = slots[:cap]
            rr = R("week", pid, w)
            rr.shuffle(slots)
            # place mission halves on days where the mission runs
            day_halves = {d: [] for d in work_days}
            for code in slots:
                m = MISSIONS[code]
                cands = [d for d in work_days if m["start"] <= d <= m["work_end"] and len(day_halves[d]) < 2]
                if not cands:
                    continue
                cands.sort(key=lambda d: (len(day_halves[d]), d))
                day_halves[cands[0] if rr.random() < 0.7 else rr.choice(cands)].append(code)
            for d in days:
                if d in LEAVE[pid]:
                    if p["employee"]:
                        ENTRIES.append(dict(date=d, pid=pid, project="INT-ABS", task=LEAVE_TYPE[(pid, d)], hours=Decimal("8.0"),
                                            notes=""))
                    continue
                hs = day_halves.get(d, [])
                if not p["employee"] and not hs:
                    continue
                k = 0
                while len(hs) < 2 and p["employee"]:
                    hs.append(pick_internal(pid, d, k))
                    k += 1
                merged = []
                for h_ in hs:
                    if merged and merged[-1][0] == h_:
                        merged[-1][1] += 1
                    else:
                        merged.append([h_, 1])
                for item, n in merged:
                    rr2 = R("hrs", pid, d, str(item))
                    base = Decimal("4.0") * n
                    if isinstance(item, str):
                        extra = rr2.choice([Decimal("0"), Decimal("0"), Decimal("0"), Decimal("0.5"), Decimal("0.5"),
                                            Decimal("1.0"), Decimal("-0.5")])
                        if p["grade"] in ("ASS",) and rr2.random() < 0.3:
                            extra = Decimal("-1.0")
                        m = MISSIONS[item]
                        task = task_for(m, d, pid)
                        ENTRIES.append(dict(date=d, pid=pid, project=item, task=task, hours=base + extra,
                                            notes=note_for(task, m, d, pid)))
                    else:
                        proj, task = item
                        extra = rr2.choice([Decimal("0"), Decimal("0"), Decimal("-0.5"), Decimal("-1.0")])
                        ENTRIES.append(dict(date=d, pid=pid, project=proj, task=task, hours=base + extra,
                                            notes=rr2.choice(["", "", "Proposition AO", "Point hebdo pôle", "Préparation séminaire",
                                                              "Entretien candidat", "Mise à jour références"])
                                            if proj in ("INT-AV", "INT-VIE") else ""))

    return ENTRIES


MULT = {}
for _it in range(4):
    ENTRIES = build_entries(MULT)
    _got = defaultdict(lambda: ZERO)
    for e in ENTRIES:
        if e["project"] in MISSIONS:
            _got[e["project"]] += e["hours"] / HOURS_PER_DAY
    for code, m in MISSIONS.items():
        want = desired_days(m)
        if want and _got[code]:
            MULT[code] = (MULT.get(code, Decimal(1)) * want / _got[code]).quantize(Decimal("0.0001"))

# Thomas Mercier keeps logging Velcor time on the closed project STR-2603 until 23/10 instead of STR-2610 (trap)
for e in ENTRIES:
    if e["pid"] == "dv10" and e["project"] == "STR-2610" and e["date"] <= D(2026, 10, 23):
        e["project"] = "STR-2603"
        e["task"] = "Analyse et recommandations" if e["task"] not in ("Gestion de mission",) else e["task"]
        e["trap"] = "T08"
# Guillaume Rey's August time on Berthier was entered on 14/09, after the August invoice (trap)
for e in ENTRIES:
    if e["pid"] == "dv48" and e["project"] == "TRF-2603" and e["date"].month == 8:
        e["entered"] = D(2026, 9, 14)
        e["trap"] = "T01"

ENTRIES.sort(key=lambda e: (e["date"], e["pid"], e["project"], e["task"]))
for i, e in enumerate(ENTRIES):
    e["id"] = f"TE{i + 1:06d}"
    e.setdefault("entered", e["date"] if e["date"].weekday() < 4 else e["date"] + TD(days=(7 - e["date"].weekday()) % 7))
    if e["project"] in MISSIONS:
        m = MISSIONS[e["project"]]
        e["client"] = m["client"]
        e["billable"] = True
        g = PEOPLE[e["pid"]]["grade"]
        e["grade_billed"] = g
        e["rate_day"] = Decimal(m["rates"][g])
        e["rate_hour"] = q2(Decimal(m["rates"][g]) / HOURS_PER_DAY)
        e["amount"] = q2(e["hours"] * e["rate_hour"])
    else:
        e["client"] = "INT"
        e["billable"] = False
        e["grade_billed"] = ""
        e["rate_day"] = ZERO
        e["rate_hour"] = ZERO
        e["amount"] = ZERO
    p = PEOPLE[e["pid"]]
    cost_day = Decimal(p["price"]) if not p["employee"] else Decimal(COST_DAY[p["grade"]] if p["grade"] in COST_DAY else 300)
    e["cost_hour"] = q2(cost_day / HOURS_PER_DAY)
    e["cost"] = q2(e["hours"] * e["cost_hour"])
    e["invoice"] = ""

# ---------------------------------------------------------------- expenses (Harvest expenses)
CITY_TRAVEL = {  # client -> (mode, details)
    "C04": ("mix", "Beaune / Annecy"), "C10": ("car", 52), "C01": ("paris", None), "C13": ("car", 104),
    "C03": ("train_ter", (12.40, "Lyon Part-Dieu - Saint-Chamond")), "C11": ("train_ter", (23.80, "Lyon Part-Dieu - Grenoble")),
    "C12": ("annecy", None), "C14": ("car", 96), "C05": ("car", 70),
}
IK = Decimal("0.636")  # barème kilométrique 5 CV (<= 5 000 km)
EXPENSES = []


def add_exp(d, pid, code, cat, amount, vat_rate, notes, via):
    EXPENSES.append(dict(date=d, pid=pid, mission=code, client=MISSIONS[code]["client"], category=cat,
                         amount=q2(amount), vat_rate=Decimal(vat_rate), notes=notes, via=via, billable=True,
                         invoice="", invoice2=""))


by_mission_day = defaultdict(set)
for e in ENTRIES:
    if e["project"] in MISSIONS and MISSIONS[e["project"]]["frais"] == "reel":
        by_mission_day[(e["project"], e["date"])].add(e["pid"])
for (code, d), pids in sorted(by_mission_day.items()):
    m = MISSIONS[code]
    cli = m["client"]
    if cli not in CITY_TRAVEL:
        continue
    rr = R("exp", code, d)
    mode, det = CITY_TRAVEL[cli]
    # client visits: about one day in three on site
    if rr.random() > (0.30 if mode != "paris" else 0.08):
        continue
    who = sorted(pids)[: rr.randint(1, min(2, len(pids)))]
    for pid in who:
        if not PEOPLE[pid]["employee"] and pid != "ext3":
            continue
        if mode == "car":
            km = det * 2
            add_exp(d, pid, code, "Indemnités kilométriques", Decimal(km) * IK, 0, f"A/R Lyon - {CLIENTS[cli]['city']} ({km} km)", "ndf")
            if rr.random() < 0.5:
                add_exp(d, pid, code, "Repas", Decimal(str(rr.choice([16.5, 18.9, 21.0, 23.4, 26.8]))), "0.10", "Déjeuner sur site", "ndf")
        elif mode == "train_ter":
            price, route = det
            add_exp(d, pid, code, "Transport - Train", Decimal(str(price)) * 2, "0.10", f"TER A/R {route}", "ndf")
            if rr.random() < 0.4:
                add_exp(d, pid, code, "Repas", Decimal(str(rr.choice([15.9, 17.5, 19.8, 22.3]))), "0.10", "Déjeuner", "ndf")
        elif mode == "paris":
            add_exp(d, pid, code, "Transport - Train", Decimal(str(rr.choice([118.0, 136.0, 162.0, 184.0, 207.0]))), "0.10",
                    "TGV A/R Lyon Part-Dieu - Paris Gare de Lyon", "agence")
            add_exp(d, pid, code, "Taxi / VTC", Decimal(str(rr.choice([24.6, 31.2, 38.9]))), "0.10", "Taxi Gare de Lyon - client", "ndf")
        elif mode == "annecy":
            add_exp(d, pid, code, "Transport - Train", Decimal("67.20"), "0.10", "TER A/R Lyon Part-Dieu - Annecy", "agence")
            if rr.random() < 0.45:
                add_exp(d, pid, code, "Hébergement", Decimal(str(rr.choice([128.0, 139.0, 146.0]))), "0.10",
                        "Hôtel Annecy (1 nuit)", "agence")
            add_exp(d, pid, code, "Repas", Decimal(str(rr.choice([19.5, 24.0, 28.5]))), "0.10", "Dîner / déjeuner", "ndf")
        elif mode == "mix":
            add_exp(d, pid, code, "Transport - Train", Decimal(str(rr.choice([44.0, 58.6, 67.2]))), "0.10",
                    f"Train A/R visite d'hôtel ({rr.choice(['Beaune', 'Annecy', 'Chambéry', 'Valence'])})", "agence")
            if rr.random() < 0.3:
                add_exp(d, pid, code, "Repas", Decimal(str(rr.choice([18.5, 22.0, 26.4]))), "0.10", "Déjeuner", "ndf")
EXPENSES = [x for x in EXPENSES if x["amount"] > Decimal("0.01")]
# Ferroux: a Paris meeting at the head office of the logistics provider on 26/08 (billed twice later: trap T06)
for pid, amt, cat, note in [("dv06", "184.00", "Transport - Train", "TGV A/R Lyon - Paris, réunion prestataire logistique"),
                            ("dv47", "184.00", "Transport - Train", "TGV A/R Lyon - Paris, réunion prestataire logistique"),
                            ("dv06", "38.90", "Taxi / VTC", "Taxi gare - siège prestataire"),
                            ("dv47", "21.40", "Repas", "Déjeuner Paris")]:
    add_exp(D(2026, 8, 26), pid, "TRF-2605", cat, Decimal(amt), "0.10", note, "agence" if "Train" in cat else "ndf")
    EXPENSES[-1]["ferroux_paris"] = True
EXPENSES.sort(key=lambda x: (x["date"], x["pid"], x["mission"], x["category"], x["amount"]))
for i, x in enumerate(EXPENSES):
    x["id"] = f"EX{i + 1:05d}"
    x["ht"] = x["amount"] if x["vat_rate"] == 0 else q2(x["amount"] / (1 + x["vat_rate"]))
    x["vat"] = x["amount"] - x["ht"]

# ---------------------------------------------------------------- customer invoices
INVOICES = []   # dicts; numbers assigned at the end
LINES = []


def due_date(cli, d):
    c = CLIENTS[cli]
    if c["terms_eom"]:
        # 45 jours fin de mois: end of the month of invoice + 45 days
        return month_end(d.year, d.month) + TD(days=c["terms_days"])
    return d + TD(days=c["terms_days"])


def new_invoice(key, cli, code, d, kind, lines, note="", period=None, trap="", ref=None):
    ht = sum((l["ht"] for l in lines), ZERO)
    tva = q2(ht * TVA)
    inv = dict(key=key, client=cli, mission=code, date=d, due=due_date(cli, d), kind=kind, ht=ht, tva=tva, ttc=ht + tva,
               note=note, period=period or "", trap=trap, ref=ref or "", doc="facture" if ht >= 0 else "avoir",
               number="", chorus=CLIENTS[cli]["chorus"], engagement="", code_service=CLIENTS[cli]["code_service"] or "",
               paid=ZERO, paid_date=None, status="", credited_by="", replaces="")
    INVOICES.append(inv)
    for i, l in enumerate(lines):
        l["invoice_key"] = key
        l["n"] = i + 1
        LINES.append(l)
    return inv


def line(desc, qty, unit, pu, kind, grade="", pids=""):
    qty = Decimal(qty)
    pu = Decimal(pu)
    return dict(desc=desc, qty=qty, unit=unit, pu=pu, ht=q2(qty * pu), kind=kind, grade=grade, pids=pids)


MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]


def regie_invoice(m, y, mth, d, trap_rate=None, extra_days=None):
    """Time-and-materials invoice for month (y, mth), issued on d: billable entries of the month entered by d."""
    code = m["code"]
    ents = [e for e in ENTRIES if e["project"] == code and e["date"].year == y and e["date"].month == mth
            and e["billable"] and not e["invoice"] and e["entered"] <= d]
    by_g = defaultdict(lambda: [ZERO, []])
    for e in ents:
        g = e["grade_billed"]
        by_g[g][0] += e["hours"]
        if e["pid"] not in by_g[g][1]:
            by_g[g][1].append(e["pid"])
    lines = []
    for g in ["ASS", "DM", "CS", "C", "A"]:
        if g not in by_g:
            continue
        hrs, pids = by_g[g]
        qty = (hrs / HOURS_PER_DAY).quantize(Q2, ROUND_HALF_UP)
        if extra_days and g in extra_days:
            qty += extra_days[g]
        rate = Decimal(m["rates"][g])
        if trap_rate and g in trap_rate:
            rate = Decimal(trap_rate[g])
        lines.append(line(f"{GRADES[g]} - {MOIS[mth - 1]} {y}", qty, "jour", rate, "honoraires", g, "|".join(sorted(pids))))
    exps = []
    if m["frais"] == "reel":
        exps = [x for x in EXPENSES if x["mission"] == code and x["date"].year == y and x["date"].month == mth and not x["invoice"]]
        if exps:
            tot = sum((x["ht"] for x in exps), ZERO)
            lines.append(line(f"Frais de déplacement refacturés au réel - {MOIS[mth - 1]} {y} (détail joint)", 1, "forfait",
                              tot, "frais"))
    return ents, exps, lines


KEYN = [0]


def nk():
    KEYN[0] += 1
    return f"K{KEYN[0]:04d}"


# regie: monthly invoice on the 3rd business day of the next month; November is invoiced on 8 December (after export)
for code, m in MISSIONS.items():
    if m["kind"] != "regie":
        continue
    for (y, mth) in months(m["start"].year, m["start"].month, 2026, 10):
        if D(y, mth, 1) > m["work_end"]:
            break
        d = nth_bd(*add_months(y, mth, 1), 3)
        trap_rate = extra = None
        trap = ""
        if code == "TRF-2605" and (y, mth) in ((2026, 8), (2026, 9)):
            trap_rate, trap = {"CS": 1350}, "T02"
        if code == "TRF-2607" and (y, mth) == (2026, 10):
            extra, trap = {"A": Decimal("1.50")}, "T14"
        ents, exps, lines = regie_invoice(m, y, mth, d, trap_rate, extra)
        if code == "TRF-2608" and (y, mth) in ((2026, 9), (2026, 10)):
            lines = [l for l in lines if l["kind"] != "frais"]
            exps = []
            trap = "T07"
        if code == "TRF-2605" and (y, mth) == (2026, 9):
            dup = [x for x in EXPENSES if x.get("ferroux_paris")]
            tot = sum((x["ht"] for x in dup), ZERO)
            lines.append(line("Frais de déplacement Paris du 26/08/2026 (réunion prestataire logistique)", 1, "forfait", tot, "frais"))
            for x in dup:
                x["invoice2"] = "pending"
            trap = "T02|T06"
        if not lines:
            continue
        inv = new_invoice(nk(), m["client"], code, d, "regie", lines, period=f"{y}-{mth:02d}", trap=trap)
        for e in ents:
            e["invoice"] = inv["key"]
        for x in exps:
            x["invoice"] = inv["key"]
        if trap and "T06" in trap:
            for x in EXPENSES:
                if x["invoice2"] == "pending":
                    x["invoice2"] = inv["key"]


def frais_lines_until(m, d):
    exps = [x for x in EXPENSES if x["mission"] == m["code"] and x["date"] <= d and not x["invoice"]]
    if not exps:
        return [], []
    tot = sum((x["ht"] for x in exps), ZERO)
    return exps, [line(f"Frais de déplacement refacturés au réel au {d.strftime('%d/%m/%Y')} (détail joint)", 1, "forfait", tot,
                       "frais")]


def mark_forfait(m, d, inv):
    for e in ENTRIES:
        if e["project"] == m["code"] and e["billable"] and not e["invoice"] and e["date"] <= d and e.get("trap") != "T08":
            e["invoice"] = inv["key"]


for code, m in MISSIONS.items():
    if m["kind"] != "forfait":
        continue
    A = m["amount"]
    pct_frais = {"forfait4": Decimal("0.04"), "forfait5": Decimal("0.05")}.get(m["frais"])
    billed = []
    if m["acompte"]:
        d = next_bd(m["signed"]) if code != "TRF-2609" else D(2026, 10, 5)
        amt = q2(A * m["acompte"] / 100)
        lines = [line(f"Acompte de {m['acompte']} % à la commande - {m['title']} (lettre de mission du {m['signed'].strftime('%d/%m/%Y')})",
                      1, "forfait", amt, "acompte")]
        inv = new_invoice(nk(), m["client"], code, d, "acompte", lines, trap="T15" if code == "TRF-2609" else "")
        billed.append((inv, amt))
    for k, (label, pct, d0) in enumerate(m["milestones"]):
        if d0 > END:
            continue
        d = next_bd(d0) if code != "TRF-2602P" else d0
        is_last = k == len(m["milestones"]) - 1
        amt = q2(A * pct / 100)
        lines = []
        if is_last and m["acompte"]:
            prev = sum((a for _, a in billed), ZERO)
            if code == "STR-2611":
                # trap T13: the acompte is not deducted on the final invoice
                lines.append(line(f"Solde - {label} : forfait {D_fmt if False else ''}".replace(" : forfait ", " - forfait total de la mission"),
                                  1, "forfait", A, "solde"))
            else:
                lines.append(line(f"{label} - forfait total de la mission", 1, "forfait", A, "solde"))
                for inv_prev, a in billed:
                    lines.append(line(f"À déduire : facture {inv_prev['key']} du {inv_prev['date'].strftime('%d/%m/%Y')}", 1,
                                      "forfait", -a, "deduction"))
            kind = "solde"
        else:
            if pct == 100:
                lines.append(line(f"{label} - forfait de la mission", 1, "forfait", amt, "solde"))
                kind = "solde"
            else:
                lines.append(line(f"{label} - échéance de {pct} % du forfait", 1, "forfait", amt, "jalon"))
                kind = "jalon"
        if pct_frais:
            base = sum((l["ht"] for l in lines), ZERO)
            lines.append(line(f"Frais forfaitaires ({int(pct_frais * 100)} % des honoraires facturés)", 1, "forfait",
                              q2(base * pct_frais), "frais"))
        exps = []
        if m["frais"] == "reel":
            exps, fl = frais_lines_until(m, d)
            lines += fl
        if pct_frais and m["acompte"] and k == 0:
            pass
        inv = new_invoice(nk(), m["client"], code, d, kind, lines, trap="T13" if code == "STR-2611" else "")
        for x in exps:
            x["invoice"] = inv["key"]
        billed.append((inv, sum((l["ht"] for l in lines if l["kind"] in ("jalon", "solde")), ZERO)))
        mark_forfait(m, d, inv)
    # frais forfaitaires on the acompte invoice as well
# acompte invoices of forfait4/5 missions carry their frais share too (done here to keep the code simple)
for inv in INVOICES:
    m = MISSIONS[inv["mission"]]
    if inv["kind"] == "acompte" and m["frais"] in ("forfait4", "forfait5"):
        pct = Decimal("0.04") if m["frais"] == "forfait4" else Decimal("0.05")
        l0 = [l for l in LINES if l["invoice_key"] == inv["key"]][0]
        fl = line(f"Frais forfaitaires ({int(pct * 100)} % des honoraires facturés)", 1, "forfait", q2(l0["ht"] * pct), "frais")
        fl["invoice_key"], fl["n"] = inv["key"], 2
        LINES.append(fl)
        inv["ht"] += fl["ht"]
        inv["tva"] = q2(inv["ht"] * TVA)
        inv["ttc"] = inv["ht"] + inv["tva"]
# solde invoices deduct the full amount of previous invoices' fees (jalon/acompte) only; frais are not deducted.
# Fix deduction amounts to the honoraires part of each previous invoice.
for inv in INVOICES:
    for l in LINES:
        if l["invoice_key"] == inv["key"] and l["kind"] == "deduction":
            src_key = l["desc"].split("facture ")[1].split(" ")[0]
            src_hon = sum((x["ht"] for x in LINES if x["invoice_key"] == src_key and x["kind"] in ("acompte", "jalon")), ZERO)
            l["pu"] = -src_hon
            l["ht"] = -src_hon
    ls = [l for l in LINES if l["invoice_key"] == inv["key"]]
    if any(l["kind"] == "deduction" for l in ls) or inv["kind"] == "solde":
        m = MISSIONS[inv["mission"]]
        if m["frais"] in ("forfait4", "forfait5"):
            pct = Decimal("0.04") if m["frais"] == "forfait4" else Decimal("0.05")
            base = sum((l["ht"] for l in ls if l["kind"] in ("solde", "deduction")), ZERO)
            for l in ls:
                if l["kind"] == "frais":
                    l["pu"] = l["ht"] = q2(base * pct)
        inv["ht"] = sum((l["ht"] for l in ls), ZERO)
        inv["tva"] = q2(inv["ht"] * TVA)
        inv["ttc"] = inv["ht"] + inv["tva"]

# Morel-Vercors: 8 extra days agreed by email only, invoiced as "avenant n°1" with the solde (trap T04)
_mv = [i for i in INVOICES if i["mission"] == "STR-2608" and i["kind"] == "solde"][0]
_l = line("Avenant n° 1 - 8 jours complémentaires (approche de 3 cibles supplémentaires), selon accord du 21/10/2026",
          8, "jour", 1400, "avenant")
_l["invoice_key"], _l["n"] = _mv["key"], 99
LINES.append(_l)
_mv["ht"] += _l["ht"]
_mv["tva"] = q2(_mv["ht"] * TVA)
_mv["ttc"] = _mv["ht"] + _mv["tva"]
_mv["trap"] = "T04"

# ---------------------------------------------------------------- credit notes and Chorus Pro rejections
CREDITS = []


def credit(inv, d, reason, amount_ht=None, trap=""):
    amt = inv["ht"] if amount_ht is None else Decimal(amount_ht)
    l = [line(f"Avoir sur facture {inv['key']} du {inv['date'].strftime('%d/%m/%Y')} - {reason}", 1, "forfait", -amt, "avoir")]
    cn = new_invoice(nk(), inv["client"], inv["mission"], d, "avoir", l, note=reason, trap=trap, ref=inv["key"])
    inv["credited_by"] = cn["key"]
    return cn


# T13 Confluent: final invoice billed 38 500 without the acompte; client contests on 2/10, avoir of the acompte on 6/10
_conf = [i for i in INVOICES if i["mission"] == "STR-2611" and i["kind"] == "solde"][0]
_conf_ac = [i for i in INVOICES if i["mission"] == "STR-2611" and i["kind"] == "acompte"][0]
_cn_conf = credit(_conf, D(2026, 10, 6), "acompte de 30 % non déduit", _conf_ac["ht"], "T13")

# T05 CHIMO: invoice for June deposited without the engagement number -> rejected -> avoir and new invoice
_chimo_jun = [i for i in INVOICES if i["mission"] == "TRF-2601P" and i["period"] == "2026-06"][0]
_chimo_jun["engagement"] = ""
_chimo_jun["rejected"] = (D(2026, 7, 9), "Numéro d'engagement absent ou erroné")
_chimo_jun["trap"] = "T05"
_cn_chimo = credit(_chimo_jun, D(2026, 7, 10), "facture rejetée dans Chorus Pro (numéro d'engagement absent)", trap="T05")
_new_lines = [dict(l) for l in LINES if l["invoice_key"] == _chimo_jun["key"]]
for l in _new_lines:
    l.pop("invoice_key")
_chimo_new = new_invoice(nk(), "P02", "TRF-2601P", D(2026, 7, 10), "regie", _new_lines, period="2026-06", trap="T05",
                         ref=_chimo_jun["key"])
_chimo_new["replaces"] = _chimo_jun["key"]
for e in ENTRIES:
    if e["invoice"] == _chimo_jun["key"]:
        e["invoice"] = _chimo_new["key"]

# T20 INSMT: final invoice deposited without the service code -> rejected -> avoir and new invoice
_insmt = [i for i in INVOICES if i["mission"] == "TRF-2604P"][0]
_insmt["rejected"] = (D(2026, 11, 25), "Code service absent (obligatoire pour ce destinataire)")
_insmt["code_service"] = ""
_insmt["trap"] = "T20"
_cn_insmt = credit(_insmt, D(2026, 11, 26), "facture rejetée dans Chorus Pro (code service absent)", trap="T20")
_nl = [dict(l) for l in LINES if l["invoice_key"] == _insmt["key"]]
for l in _nl:
    l.pop("invoice_key")
_insmt_new = new_invoice(nk(), "P06", "TRF-2604P", D(2026, 11, 26), "solde", _nl, trap="T20", ref=_insmt["key"])
_insmt_new["replaces"] = _insmt["key"]
for e in ENTRIES:
    if e["invoice"] == _insmt["key"]:
        e["invoice"] = _insmt_new["key"]

# ---------------------------------------------------------------- numbering
INVOICES.sort(key=lambda i: (i["date"], 0 if i["doc"] == "facture" else 1, i["mission"], i["key"]))
_nf, _na = 167, 9
KEY2NUM = {}
for inv in INVOICES:
    if inv["doc"] == "facture":
        inv["number"] = f"FAC-2026-{_nf:04d}"
        _nf += 1
    else:
        inv["number"] = f"AV-2026-{_na:04d}"
        _na += 1
    KEY2NUM[inv["key"]] = inv["number"]
for inv in INVOICES:
    for f in ("ref", "credited_by", "replaces"):
        if inv[f]:
            inv[f] = KEY2NUM[inv[f]]
for l in LINES:
    for k, v in KEY2NUM.items():
        if k in l["desc"]:
            l["desc"] = l["desc"].replace(f"facture {k}", f"facture {v}")
    l["invoice"] = KEY2NUM[l["invoice_key"]]
for e in ENTRIES:
    e["invoice"] = KEY2NUM.get(e["invoice"], "")
for x in EXPENSES:
    x["invoice"] = KEY2NUM.get(x["invoice"], "")
    x["invoice2"] = KEY2NUM.get(x["invoice2"], "")
INV = {i["number"]: i for i in INVOICES}

# engagement numbers and Chorus deposits
for inv in INVOICES:
    m = MISSIONS[inv["mission"]]
    if inv["chorus"] and inv["doc"] == "facture" and not inv.get("rejected"):
        inv["engagement"] = m["engagement"] or ""
# CHIMO: from September the hospital issues a second purchase order (BC-2026-0587)
for inv in INVOICES:
    if inv["mission"] == "TRF-2601P" and inv["doc"] == "facture" and inv["date"] >= D(2026, 10, 1):
        inv["engagement"] = "BC-2026-0587"

# ---------------------------------------------------------------- payments received
PAYMENTS = []
CHORUS = []      # status history rows
CHORUS_DOCS = []  # one per deposited invoice


def add_payment(inv, d, amount, ref, channel):
    PAYMENTS.append(dict(date=d, client=inv["client"], invoice=inv["number"], amount=q2(amount), ref=ref, channel=channel))
    inv["paid"] += q2(amount)
    inv["paid_date"] = d


_cpp = [9_418_220]
for inv in INVOICES:
    c = CLIENTS[inv["client"]]
    if inv["doc"] == "avoir":
        continue
    if inv["credited_by"]:
        continue
    rr = R("pay", inv["number"])
    if c["chorus"]:
        dep = inv["date"] if inv["date"].weekday() < 4 else next_bd(inv["date"] + TD(days=1))
        _cpp[0] += rr.randint(1200, 9800)
        cid = f"{_cpp[0]}"
        hist = [(dep, "Déposée"), (dep, "Mise à disposition du destinataire")]
        limit = 50 if c["public_cat"] == "hopital" else 30
        if inv["client"] == "P03" and inv["date"] >= D(2026, 10, 1):
            hist.append((dep + TD(days=1), "Mise à disposition du destinataire - en attente de validation du service fait"))
            mand = None
            inv["trap"] = (inv["trap"] + "|T10").strip("|")
        elif inv["client"] == "P02":
            mand = add_bd(dep, rr.randint(28, 38))
        else:
            mand = add_bd(dep, rr.randint(10, 17))
        paydate = None
        if mand and mand <= END:
            hist.append((mand, "Mandatée"))
            mep = add_bd(mand, rr.randint(3, 7))
            if mep <= END:
                hist.append((mep, "Mise en paiement"))
                paydate = add_bd(mep, 2)
        if paydate and paydate <= END:
            add_payment(inv, paydate, inv["ttc"], f"DGFIP {c['legal'][:28].upper()} MDT {rr.randint(1000, 9999)}", "virement Trésor public")
        CHORUS_DOCS.append(dict(invoice=inv["number"], chorus_id=cid, deposit=dep, client=inv["client"],
                                engagement=inv["engagement"], code_service=inv["code_service"], limit_days=limit,
                                status=hist[-1][1], rejected=""))
        for d_, s in hist:
            CHORUS.append(dict(chorus_id=cid, invoice=inv["number"], date=d_, status=s, motif=""))
        continue
    target = inv["due"] + TD(days=int(round(rr.gauss(c["delay"], c["delay_sd"]))))
    target = next_bd(max(target, inv["date"] + TD(days=5)))
    if target <= END:
        add_payment(inv, target, inv["ttc"], f"VIR SEPA {c['legal'][:24].upper()} {inv['number']}", "virement")

# rejected invoices in Chorus Pro (deposited, then rejected)
for inv in INVOICES:
    if inv.get("rejected"):
        rr = R("pay", inv["number"])
        dep = inv["date"]
        _cpp[0] += rr.randint(1200, 9800)
        cid = f"{_cpp[0]}"
        dr, motif = inv["rejected"]
        CHORUS_DOCS.append(dict(invoice=inv["number"], chorus_id=cid, deposit=dep, client=inv["client"],
                                engagement=inv["engagement"], code_service=inv["code_service"],
                                limit_days=50 if inv["client"] == "P02" else 30, status="Rejetée", rejected=motif))
        for d_, s, mo in [(dep, "Déposée", ""), (dep, "Mise à disposition du destinataire", ""), (dr, "Rejetée", motif)]:
            CHORUS.append(dict(chorus_id=cid, invoice=inv["number"], date=d_, status=s, motif=mo))
CHORUS_DOCS.sort(key=lambda r: (r["deposit"], r["invoice"]))
_remap, _cid = {}, 9_418_220
for _r in CHORUS_DOCS:
    _cid += R("cpp", _r["invoice"]).randint(1800, 9800)
    _remap[_r["chorus_id"]] = str(_cid)
    _r["chorus_id"] = str(_cid)
for _r in CHORUS:
    _r["chorus_id"] = _remap[_r["chorus_id"]]
CHORUS.sort(key=lambda r: (r["date"], r["invoice"]))

# Confluent pays the corrected amount (invoice minus avoir) on 20/10 (trap T13)
_conf_pay = _conf["ttc"] + _cn_conf["ttc"]
for p_ in list(PAYMENTS):
    if p_["invoice"] == _conf["number"]:
        PAYMENTS.remove(p_)
        _conf["paid"] = ZERO
add_payment(_conf, D(2026, 10, 20), _conf_pay, "VIR EDITIONS DU CONFLUENT SOLDE BP NUMERIQUE", "virement")
_cn_conf["paid"] = _cn_conf["ttc"]
_cn_conf["paid_date"] = D(2026, 10, 20)
# rejected Chorus invoices are cancelled by their avoir
for inv in (_chimo_jun, _insmt):
    inv["paid"] = ZERO
for cn in (_cn_chimo, _cn_insmt):
    cn["paid"] = cn["ttc"]
    cn["paid_date"] = cn["date"]
PAYMENTS.sort(key=lambda p_: (p_["date"], p_["client"], p_["invoice"]))
for i, p_ in enumerate(PAYMENTS):
    p_["id"] = f"ENC-{i + 1:04d}"

for inv in INVOICES:
    if inv["doc"] == "avoir":
        inv["status"] = "Imputé"
        continue
    if inv["credited_by"] and inv["number"] in (_chimo_jun["number"], _insmt["number"]):
        inv["status"] = "Annulée (avoir)"
        continue
    bal = inv["ttc"] - inv["paid"] + (_cn_conf["ttc"] if inv is _conf else ZERO)
    inv["balance"] = bal
    if bal <= 0:
        inv["status"] = "Payée"
    elif inv["due"] < END:
        inv["status"] = "En retard"
    else:
        inv["status"] = "À venir"
for inv in INVOICES:
    inv.setdefault("balance", ZERO if inv["status"] in ("Imputé", "Annulée (avoir)") else inv["ttc"] - inv["paid"])

# ---------------------------------------------------------------- suppliers and supplier invoices
# code, name, form, city, cp, address, category, account, pay terms, e-invoice from 1/9 (Factur-X via PA)
SU = [
    ("F01", "SCI Grenette Patrimoine", "SCI", "Lyon", "69002", "4 rue Grenette", "Loyer et charges", "613200", 0, False),
    ("F02", "Cabinet Ravier & Associés", "SAS", "Lyon", "69006", "17 rue Tronchet", "Expert-comptable", "622600", 30, True),
    ("F03", "Voyages Affaires Saône", "SARL", "Lyon", "69003", "190 rue Garibaldi", "Agence de voyages", "625100", 30, True),
    ("F04", "Nettoyage Pro Lyonnais", "SARL", "Villeurbanne", "69100", "33 rue Francis de Pressensé", "Nettoyage", "615200", 30, True),
    ("F05", "Imprimerie des Terreaux", "SARL", "Lyon", "69001", "8 rue Constantine", "Impression", "623600", 30, False),
    ("F06", "Bellecour Réceptions", "SAS", "Lyon", "69002", "11 rue des Archers", "Traiteur", "625700", 30, False),
    ("F07", "Rhône IT Services", "SAS", "Écully", "69130", "36 chemin du Petit Bois", "Informatique", "615600", 30, True),
    ("F08", "Laure Vidal-Chassagne", "Avocat", "Lyon", "69003", "75 cours Lafayette", "Avocat", "622610", 30, False),
    ("F09", "Duverney Courtage", "SARL", "Lyon", "69006", "52 boulevard des Belges", "Assurances", "616000", 15, False),
    ("F10", "Espace Confluence Séminaires", "SAS", "Lyon", "69002", "112 cours Charlemagne", "Location de salles", "613500", 30, False),
    ("F11", "Lingua Rhône Traductions", "SARL", "Lyon", "69007", "9 rue de Marseille", "Traduction", "604000", 30, False),
    ("F12", "FA Conseil", "EI", "Lyon", "69004", "21 rue d'Austerlitz", "Sous-traitance", "604100", 30, False),
    ("F13", "Ricard Public Conseil", "SASU", "Villeurbanne", "69100", "2 rue Anatole France", "Sous-traitance", "604100", 30, True),
    ("F14", "Delmas Data", "SASU", "Lyon", "69007", "48 avenue Jean Jaurès", "Sous-traitance", "604100", 30, True),
    ("F15", "Café & Co Distribution", "SAS", "Vaulx-en-Velin", "69120", "5 rue Ampère", "Machines à café", "606400", 30, False),
    ("F16", "Fournitures Bureau Rhône", "SARL", "Saint-Priest", "69800", "14 rue du Dauphiné", "Fournitures", "606400", 30, False),
]
SUPPLIERS = {}
for s in SU:
    code, name, form, city, cp, addr, cat, acc, terms, ef = s
    rr = R("sup", code)
    siren = make_siren(rr, rr.choice(["4", "5", "8", "9"]))
    SUPPLIERS[code] = dict(code=code, name=name, form=form, city=city, cp=cp, address=addr, category=cat, account=acc,
                           terms=terms, einvoice_from=D(2026, 9, 1) if ef else None, siren=siren,
                           siret=make_siret(siren, "0001"), tva=tva_fr(siren) if form != "Avocat" else tva_fr(siren),
                           iban=iban_fr(f"{rr.randint(10000, 19999)}", f"{rr.randint(100, 999):05d}",
                                        f"{rr.randint(10**10, 10**11 - 1)}"),
                           aux="401" + "".join(ch for ch in name.upper().translate(_TR) if ch.isalnum())[:8])
SUP_INV = []


def sup_inv(code, d, lines, number, note="", trap="", channel=None, vat_rate="0.20"):
    s = SUPPLIERS[code]
    ht = sum((Decimal(a) for _, a, *_ in lines), ZERO)
    tva = ZERO
    for l in lines:
        rate = Decimal(l[2]) if len(l) > 2 else Decimal(vat_rate)
        tva += q2(Decimal(l[1]) * rate)
    ch = channel or ("pa_facturx" if s["einvoice_from"] and d >= s["einvoice_from"] else "email_pdf")
    SUP_INV.append(dict(supplier=code, date=d, number=number, lines=[(a, Decimal(b), Decimal(l[2]) if len(l) > 2 else Decimal(vat_rate))
                                                                     for l in lines for a, b in [l[:2]]],
                        ht=q2(ht), tva=q2(tva), ttc=q2(ht + tva), due=d + TD(days=s["terms"]), channel=ch, note=note, trap=trap,
                        paid_date=None, booked=1))


# rent: quarterly in advance (1 Jul, 1 Oct), plus the April quarter paid before the period
for d, q in [(D(2026, 7, 1), "T3 2026"), (D(2026, 10, 1), "T4 2026")]:
    sup_inv("F01", d, [(f"Loyer bureaux 27 rue de la Charité - {q}", "28650.00"), (f"Provision sur charges - {q}", "3600.00"),
                       (f"Provision taxe foncière - {q}", "1450.00")], f"AE-{d.year}-{'03' if d.month == 7 else '04'}",
            note="Avis d'échéance")
for i, (y, mth) in enumerate(months(2026, 6, 2026, 11)):
    d = nth_bd(y, mth, 1) if mth != 6 else D(2026, 6, 1)
    me = month_end(y, mth)
    sup_inv("F02", me, [(f"Honoraires mission de tenue et révision - {MOIS[mth - 1]} {y}", "1850.00"),
                        (f"Assistance paie et déclarations sociales (contrôle PayFit) - {MOIS[mth - 1]} {y}", "620.00")]
            + ([("Établissement des comptes annuels clos le 31/05/2026 et liasse fiscale", "6800.00")] if mth == 9 else []),
            f"RA{y % 100}{mth:02d}-{118 + i * 7:04d}")
    sup_inv("F04", me, [(f"Entretien des locaux (5 passages/semaine) - {MOIS[mth - 1]} {y}", "1180.00"),
                        ("Fourniture consommables sanitaires", f"{R('nett', mth).choice(['84.60', '96.30', '71.20']) }")],
            f"NPL-{y}-{mth:02d}{R('npl', mth).randint(10, 99)}")
    sup_inv("F07", me, [(f"Infogérance et support utilisateurs (62 postes) - {MOIS[mth - 1]} {y}", "1890.00"),
                        ("Supervision et sauvegarde serveurs", "340.00")]
            + ([("Ordinateurs portables 14\" (x2) - nouveaux arrivants", "2780.00")] if mth == 8 else [])
            + ([("Ordinateur portable 14\" (x1) - remplacement", "1390.00")] if mth == 11 else []),
            f"FA{y}{mth:02d}{R('rit', mth).randint(100, 999)}")
    sup_inv("F15", d, [(f"Location et maintenance machines à café - {MOIS[mth - 1]} {y}", "245.00"),
                       ("Café en grains et consommables", f"{R('cafe', mth).choice(['168.40', '192.80', '214.10'])}", "0.055")],
            f"CC{y % 100}{mth:02d}{R('cc', mth).randint(1000, 9999)}")
    if mth in (6, 9, 11):
        sup_inv("F16", d + TD(days=R("fb", mth).randint(3, 12)), [("Fournitures de bureau (commande du mois)",
                                                                   f"{R('fb2', mth).choice(['312.40', '486.90', '228.70'])}")],
                f"FBR-{R('fbr', mth).randint(40000, 49999)}")
# travel agency: monthly statement of train and hotel bookings
for (y, mth) in months(2026, 6, 2026, 11):
    ag = [x for x in EXPENSES if x["via"] == "agence" and x["date"].year == y and x["date"].month == mth]
    if not ag:
        continue
    t10 = sum((x["ht"] for x in ag), ZERO)
    fees = Decimal(len(ag)) * Decimal("8.00")
    num = f"VAS{y % 100}{mth:02d}{R('vas', mth).randint(100, 999)}"
    sup_inv("F03", month_end(y, mth), [(f"Prestations transport et hébergement - relevé {MOIS[mth - 1]} {y} ({len(ag)} dossiers)",
                                        str(t10), "0.10"), (f"Frais de service agence ({len(ag)} x 8,00 €)", str(fees))], num)
# freelancers: monthly invoice of the days worked (from Harvest)
for eid, scode in (("ext1", "F12"), ("ext2", "F13"), ("ext3", "F14")):
    price = Decimal(PEOPLE[eid]["price"])
    for (y, mth) in months(2026, 6, 2026, 11):
        hrs = sum((e["hours"] for e in ENTRIES if e["pid"] == eid and e["date"].year == y and e["date"].month == mth), ZERO)
        if not hrs:
            continue
        days = (hrs / HOURS_PER_DAY * 2).quantize(Decimal("1"), ROUND_HALF_UP) / 2
        trap = ""
        if eid == "ext1" and (y, mth) == (2026, 10):
            days += 2
            trap = "T17"
        missions = sorted({MISSIONS[e["project"]]["client"] for e in ENTRIES if e["pid"] == eid and e["date"].month == mth and e["project"] in MISSIONS})
        desc = f"Prestations de conseil - {MOIS[mth - 1]} {y} - missions {', '.join(CLIENTS[c]['short'] for c in missions)}"
        num = {"ext1": f"FA-{y}-{mth:02d}", "ext2": f"RPC{y}-{40 + mth}", "ext3": f"DD-{y}{mth:02d}"}[eid]
        lines = [(desc + f" ({days:.1f} j x {price} €)".replace(".", ","), str(q2(days * price)))]
        sup_inv(scode, month_end(y, mth) if eid != "ext1" else nth_bd(*add_months(y, mth, 1), 1), lines, num, trap=trap,
                vat_rate="0.20")
        SUP_INV[-1]["days"] = days
        SUP_INV[-1]["harvest_days"] = (hrs / HOURS_PER_DAY).quantize(Q2)
# one-offs
sup_inv("F05", D(2026, 9, 29), [("Impression et reliure rapport final (12 ex., 84 p. couleur) - Velcor", "642.00")], "IT-26-0913")
sup_inv("F05", D(2026, 11, 26), [("Impression supports COPIL (20 ex.) - AML", "286.00")], "IT-26-1188")
sup_inv("F06", D(2026, 9, 11), [("Séminaire de rentrée du cabinet - déjeuner et pauses (64 personnes)", "3648.00", "0.10"),
                                ("Boissons (vins)", "412.00")], "BR-2026-0457")
sup_inv("F10", D(2026, 9, 11), [("Location salle plénière + 3 salles de sous-commission, journée du 10/09/2026", "2950.00"),
                                ("Matériel audiovisuel", "380.00")], "ECS-26-319")
sup_inv("F09", D(2026, 9, 1), [("Prime annuelle RC professionnelle conseil - période 01/09/2026 - 31/08/2027", "9860.00", "0")],
        "DC-RCP-2026-0871", note="Taxe d'assurance incluse, hors TVA")
sup_inv("F08", D(2026, 10, 16), [("Honoraires - revue des conditions générales de prestations et du modèle de lettre de mission", "2400.00")],
        "2026-147")
sup_inv("F11", D(2026, 9, 18), [("Traduction FR>EN et FR>VI - étude de marché vins (38 pages)", "2280.00")], "LRT-2609-22")
sup_inv("F11", D(2026, 11, 6), [("Traduction FR>EN - plan d'action export (16 pages)", "960.00")], "LRT-2611-08")
# T11: Delmas Data October invoice: the Factur-X XML and the PDF disagree (XML booked)
for si in SUP_INV:
    if si["supplier"] == "F14" and si["date"].month == 10:
        si["trap"] = "T11"
        si["pdf_days"] = si["days"] - Decimal("0.5")
# T12: Voyages Affaires Saône September statement received twice (PDF by email + Factur-X), booked twice
for si in list(SUP_INV):
    if si["supplier"] == "F03" and si["date"].month == 9:
        si["trap"] = "T12"
        dup = dict(si)
        dup["channel"] = "email_pdf"
        dup["booked"] = 2
        dup["trap"] = "T12"
        SUP_INV.append(dup)
# supplier invoices before the period still unpaid on 31/05 (opening balance)
OPEN_SUP = [("F02", D(2026, 5, 29), "RA2605-0111", "2470.00"), ("F04", D(2026, 5, 29), "NPL-2026-0547", "1262.30"),
            ("F07", D(2026, 5, 29), "FA202605418", "2230.00"), ("F03", D(2026, 5, 29), "VAS2605331", "3416.00"),
            ("F12", D(2026, 6, 1), "FA-2026-05", "8360.00"), ("F14", D(2026, 5, 29), "DD-202605", "6900.00")]
SUP_INV.sort(key=lambda s: (s["date"], s["supplier"], s["number"], s["booked"]))
for i, si in enumerate(SUP_INV):
    si["id"] = f"ACH-{i + 1:04d}"
    s = SUPPLIERS[si["supplier"]]
    if si["booked"] == 2:
        continue
    rr = R("suppay", si["number"])
    if si["supplier"] == "F01":
        pd = si["date"] + TD(days=4)
    elif si["supplier"] == "F09":
        pd = D(2026, 9, 10)
    else:
        pd = next_bd(si["due"] + TD(days=rr.randint(-3, 6)))
    if pd <= END:
        si["paid_date"] = next_bd(pd)

# ---------------------------------------------------------------- payroll (PayFit)
PMSS = Decimal("4005.00")
SMIC = Decimal("1823.03")


def payslip(pid, y, mth):
    p = PEOPLE[pid]
    a, b = D(y, mth, 1), month_end(y, mth)
    if not active(pid, b) and not (p["exit"] and a <= p["exit"] <= b):
        return None
    if p["entry"] > b:
        return None
    gross = Decimal(p["gross"])
    lines = [("Salaire de base (forfait annuel 218 jours)" if p["cadre"] else "Salaire de base (151,67 h)", gross)]
    extra = ZERO
    if p["exit"] and a <= p["exit"] <= b:
        cp_days = Decimal("11.5")
        ind = q2(gross / Decimal("21.67") * cp_days)
        lines.append(("Indemnité compensatrice de congés payés (11,5 jours)", ind))
        extra += ind
    if mth == 11 and p["grade"] in ("CS", "DM") and int(pid[2:]) % 3 == 0:
        bonus = Decimal("1500") if p["grade"] == "CS" else Decimal("2500")
        lines.append(("Prime exceptionnelle sur objectifs", bonus))
        extra += bonus
    brut = gross + extra
    t1 = min(brut, PMSS)
    t2 = max(ZERO, min(brut, 8 * PMSS) - PMSS)
    mand = p["mandataire"]
    sal, pat = [], []
    # health and social security
    pat.append(("Sécurité sociale - Maladie, maternité, invalidité, décès", brut, Decimal("0.13") if brut > Decimal("2.5") * SMIC else Decimal("0.07")))
    pat.append(("Complémentaire santé (part patronale)", None, Decimal("62.00")))
    sal.append(("Complémentaire santé (part salariale)", None, Decimal("41.00")))
    if p["cadre"]:
        pat.append(("Prévoyance cadres (1,50 % tranche A)", t1, Decimal("0.015")))
    pat.append(("Accidents du travail - maladies professionnelles", brut, Decimal("0.0070")))
    # retirement
    sal.append(("Sécurité sociale plafonnée", t1, Decimal("0.069")))
    pat.append(("Sécurité sociale plafonnée", t1, Decimal("0.0855")))
    sal.append(("Sécurité sociale déplafonnée", brut, Decimal("0.004")))
    pat.append(("Sécurité sociale déplafonnée", brut, Decimal("0.0211")))
    sal.append(("Complémentaire tranche 1 (AGIRC-ARRCO)", t1, Decimal("0.0401")))
    pat.append(("Complémentaire tranche 1 (AGIRC-ARRCO)", t1, Decimal("0.0601")))
    if t2 > 0:
        sal.append(("Complémentaire tranche 2 (AGIRC-ARRCO)", t2, Decimal("0.0986")))
        pat.append(("Complémentaire tranche 2 (AGIRC-ARRCO)", t2, Decimal("0.1478")))
    if p["cadre"]:
        sal.append(("APEC", min(brut, 4 * PMSS), Decimal("0.00024")))
        pat.append(("APEC", min(brut, 4 * PMSS), Decimal("0.00036")))
    # family, unemployment, other
    pat.append(("Famille", brut, Decimal("0.0525") if brut > Decimal("3.5") * SMIC else Decimal("0.0345")))
    if not mand:
        pat.append(("Assurance chômage", min(brut, 4 * PMSS), Decimal("0.0400")))
        pat.append(("AGS", min(brut, 4 * PMSS), Decimal("0.0025")))
    pat.append(("Autres contributions dues par l'employeur (FNAL, CSA, formation, apprentissage, dialogue social)", brut, Decimal("0.0293")))
    pat.append(("Versement mobilité (AOM Lyon)", brut, Decimal("0.0200")))
    rows_sal, rows_pat = [], []
    for lab, base, rate in sal:
        amt = rate if base is None else q2(base * rate)
        rows_sal.append((lab, base, rate if base is not None else None, amt))
    for lab, base, rate in pat:
        amt = rate if base is None else q2(base * rate)
        rows_pat.append((lab, base, rate if base is not None else None, amt))
    prev_pat = sum((r_[3] for r_ in rows_pat if r_[0].startswith(("Prévoyance", "Complémentaire santé"))), ZERO)
    base_csg = q2(brut * Decimal("0.9825") + prev_pat)
    csg_d = q2(base_csg * Decimal("0.068"))
    csg_nd = q2(base_csg * Decimal("0.024"))
    crds = q2(base_csg * Decimal("0.005"))
    rows_sal.append(("CSG déductible de l'impôt sur le revenu", base_csg, Decimal("0.068"), csg_d))
    rows_sal.append(("CSG/CRDS non déductible de l'impôt sur le revenu", base_csg, Decimal("0.029"), csg_nd + crds))
    tot_sal = sum((r_[3] for r_ in rows_sal), ZERO)
    tot_pat = sum((r_[3] for r_ in rows_pat), ZERO)
    tr = Decimal("100.80") if not mand else ZERO          # titres-restaurant, part salariale (18 x 5,60)
    net_avant = brut - tot_sal - tr
    net_imposable = brut - tot_sal + csg_nd + crds + q2(prev_pat * Decimal("0")) + [r_[3] for r_ in rows_pat if r_[0].startswith("Complémentaire santé")][0]
    pas = q2(net_imposable * p["pas_rate"] / 100)
    net_paye = net_avant - pas
    net_social = brut - tot_sal + [r_[3] for r_ in rows_pat if r_[0].startswith("Complémentaire santé")][0] * 0
    return dict(pid=pid, y=y, m=mth, brut=brut, lines=lines, sal=rows_sal, pat=rows_pat, tot_sal=tot_sal, tot_pat=tot_pat,
                tr=tr, net_avant=net_avant, net_imposable=net_imposable, pas=pas, pas_rate=p["pas_rate"], net_paye=net_paye,
                net_social=q2(net_social), cout=brut + tot_pat, pay_date=prev_bd(D(y, mth, 28)) if mth != 12 else D(y, 12, 23))


PAYSLIPS = []
for (y, mth) in months(2026, 6, 2026, 11):
    for pid in sorted(PEOPLE):
        if not PEOPLE[pid]["employee"]:
            continue
        ps = payslip(pid, y, mth)
        if ps:
            PAYSLIPS.append(ps)

# ---------------------------------------------------------------- ledger (Pennylane): journals AN, VT, HA, BQ, OD, NDF
ACC = {
    "101300": "Capital souscrit - appelé, versé", "106100": "Réserve légale", "106800": "Autres réserves",
    "110000": "Report à nouveau (solde créditeur)", "120000": "Résultat de l'exercice (bénéfice)",
    "218300": "Matériel de bureau et matériel informatique", "281830": "Amortissements du matériel de bureau et informatique",
    "275000": "Dépôts et cautionnements versés", "411000": "Clients", "401000": "Fournisseurs",
    "421000": "Personnel - rémunérations dues", "421800": "Personnel - notes de frais à rembourser",
    "428200": "Dettes provisionnées pour congés à payer", "431000": "Sécurité sociale (URSSAF)",
    "437300": "Caisses de retraite et de prévoyance", "438200": "Charges sociales sur congés à payer",
    "442100": "Prélèvement à la source (impôt sur le revenu)", "444000": "État - impôt sur les bénéfices",
    "445510": "TVA à décaisser", "445660": "TVA déductible sur autres biens et services", "445710": "TVA collectée",
    "445860": "Taxes sur le chiffre d'affaires sur factures non parvenues", "512000": "Banque Rhodanienne de Crédit",
    "604000": "Achats d'études et prestations de services", "604100": "Sous-traitance (consultants externes)",
    "606400": "Fournitures administratives", "613200": "Locations immobilières", "613500": "Locations mobilières",
    "614000": "Charges locatives et de copropriété", "615200": "Entretien et réparations sur biens immobiliers",
    "615600": "Maintenance informatique", "616000": "Primes d'assurances", "622600": "Honoraires comptables",
    "622610": "Honoraires juridiques", "623600": "Catalogues et imprimés", "625100": "Voyages et déplacements",
    "625600": "Missions (repas, hébergement)", "625700": "Réceptions", "626000": "Frais postaux et télécommunications",
    "627000": "Services bancaires", "628100": "Abonnements logiciels (SaaS)", "635100": "Taxe foncière",
    "641100": "Salaires et appointements", "641200": "Congés payés", "641400": "Indemnités et avantages divers",
    "645100": "Cotisations à l'URSSAF", "645300": "Cotisations aux caisses de retraite", "645800": "Cotisations aux autres organismes sociaux",
    "647500": "Médecine du travail, pharmacie", "706100": "Prestations de services - honoraires de conseil",
    "708500": "Ports et frais accessoires facturés (frais refacturés)", "709000": "Rabais, remises et ristournes accordés",
    "467000": "Autres comptes débiteurs ou créditeurs", "425000": "Personnel - avances et acomptes",
    "455100": "Associés - comptes courants", "164000": "Emprunts auprès des établissements de crédit",
}
JOURNALS = {"AN": "À nouveaux", "VT": "Ventes", "HA": "Achats", "BQ": "Banque Rhodanienne de Crédit", "OD": "Opérations diverses",
            "PAIE": "Paie", "NDF": "Notes de frais"}
GL = []
_en = defaultdict(int)


def post(j, d, piece, lib, lines, piece_date=None):
    """lines: (account, aux, aux_lib, debit, credit)."""
    dsum = sum((Decimal(l[3]) for l in lines), ZERO)
    csum = sum((Decimal(l[4]) for l in lines), ZERO)
    assert dsum == csum, (j, d, piece, lib, dsum, csum)
    _en[j] += 1
    num = f"{j}{_en[j]:05d}"
    for acc, aux, auxlib, de, cr in lines:
        if Decimal(de) == 0 and Decimal(cr) == 0:
            continue
        GL.append(dict(journal=j, num=num, date=d, account=acc, aux=aux or "", aux_lib=auxlib or "", piece=piece,
                       piece_date=piece_date or d, label=lib, debit=q2(de), credit=q2(cr)))


# opening balances at 01/06/2026 (after closing the year 2025-26)
open_ar = []
for inv in INVOICES:
    if inv["date"] < FY_START and inv["doc"] == "facture":
        if not (inv["paid_date"] and inv["paid_date"] < FY_START):
            open_ar.append(inv)
an = []
for inv in open_ar:
    c = CLIENTS[inv["client"]]
    an.append(("411000", c["aux"], c["pennylane"], inv["ttc"], ZERO))
for code, d, num, ttc in OPEN_SUP:
    s = SUPPLIERS[code]
    an.append(("401000", s["aux"], s["name"].upper(), ZERO, Decimal(ttc)))
an += [("218300", "", "", Decimal("186420.00"), ZERO), ("281830", "", "", ZERO, Decimal("112360.00")),
       ("275000", "", "", Decimal("57300.00"), ZERO), ("512000", "", "", Decimal("1342815.40"), ZERO),
       ("428200", "", "", ZERO, Decimal("412600.00")), ("438200", "", "", ZERO, Decimal("185670.00")),
       ("431000", "", "", ZERO, Decimal("118940.00")), ("437300", "", "", ZERO, Decimal("46210.00")),
       ("442100", "", "", ZERO, Decimal("21480.00")), ("445510", "", "", ZERO, Decimal("98640.00")),
       ("444000", "", "", ZERO, Decimal("61200.00")), ("101300", "", "", ZERO, Decimal("150000.00")),
       ("106100", "", "", ZERO, Decimal("15000.00")), ("120000", "", "", ZERO, Decimal("628900.00"))]
_d = sum((l[3] for l in an), ZERO)
_c = sum((l[4] for l in an), ZERO)
an.append(("106800", "", "", ZERO, _d - _c) if _d > _c else ("106800", "", "", _c - _d, ZERO))
post("AN", FY_START, "AN-2026", "Reprise des soldes au 31/05/2026", an)

# sales journal
for inv in INVOICES:
    if inv["date"] < FY_START:
        continue
    c = CLIENTS[inv["client"]]
    ls = [l for l in LINES if l["invoice_key"] == inv["key"]]
    hon = sum((l["ht"] for l in ls if l["kind"] != "frais"), ZERO)
    fr = sum((l["ht"] for l in ls if l["kind"] == "frais"), ZERO)
    lib = f"{'Avoir' if inv['doc'] == 'avoir' else 'Facture'} {inv['number']} - {c['pennylane']}"
    if inv["doc"] == "facture":
        lines = [("411000", c["aux"], c["pennylane"], inv["ttc"], ZERO), ("706100", "", "", ZERO, hon)]
        if fr:
            lines.append(("708500", "", "", ZERO, fr))
        lines.append(("445710", "", "", ZERO, inv["tva"]))
    else:
        lines = [("411000", c["aux"], c["pennylane"], ZERO, -inv["ttc"]), ("706100", "", "", -hon, ZERO)]
        if fr:
            lines.append(("708500", "", "", -fr, ZERO))
        lines.append(("445710", "", "", -inv["tva"], ZERO))
    post("VT", inv["date"], inv["number"], lib, lines)
# purchases journal
for si in SUP_INV:
    s = SUPPLIERS[si["supplier"]]
    lines = [("401000", s["aux"], s["name"].upper(), ZERO, si["ttc"])]
    by_acc = defaultdict(lambda: ZERO)
    for desc, ht, rate in si["lines"]:
        acc = s["account"]
        if si["supplier"] == "F01":
            acc = "613200" if desc.startswith("Loyer") else "614000" if "charges" in desc else "635100"
        if si["supplier"] == "F03":
            acc = "625100"
        if si["supplier"] == "F06":
            acc = "625700"
        if si["supplier"] == "F07" and "Ordinateur" in desc:
            acc = "606400"
        by_acc[acc] += ht
    for acc in sorted(by_acc):
        lines.append((acc, "", "", by_acc[acc], ZERO))
    if si["tva"]:
        lines.append(("445660", "", "", si["tva"], ZERO))
    post("HA", si["date"], si["number"], f"{s['name'].upper()} - {si['number']}", lines)
# SaaS and bank fees by direct debit (no invoice documents: platform names only appear in the ledger)
SAAS = [("Harvest", "628100", Decimal("612.00")), ("Pennylane", "628100", Decimal("489.00")),
        ("PayFit", "628100", Decimal("846.00")), ("Microsoft 365", "628100", Decimal("1488.00")),
        ("Orange Business", "626000", Decimal("1236.00"))]
for (y, mth) in months(2026, 6, 2026, 11):
    for name, acc, ht in SAAS:
        d = nth_bd(y, mth, 2 if name in ("Harvest", "Pennylane") else 5)
        tva = q2(ht * TVA)
        post("HA", d, f"PRLV-{name[:4].upper()}-{y}{mth:02d}", f"{name.upper()} - abonnement {MOIS[mth - 1]} {y}",
             [("401000", "401" + name.upper().replace(" ", "")[:8], name.upper(), ZERO, ht + tva), (acc, "", "", ht, ZERO),
              ("445660", "", "", tva, ZERO)])
        post("BQ", d, f"PRLV-{name[:4].upper()}-{y}{mth:02d}", f"PRLV SEPA {name.upper()}",
             [("401000", "401" + name.upper().replace(" ", "")[:8], name.upper(), ht + tva, ZERO), ("512000", "", "", ZERO, ht + tva)])
    post("BQ", month_end(y, mth), f"FRAIS-{y}{mth:02d}", f"FRAIS TENUE DE COMPTE ET CARTES {MOIS[mth - 1].upper()}",
         [("627000", "", "", Decimal("86.40"), ZERO), ("512000", "", "", ZERO, Decimal("86.40"))])
# receipts
for p_ in PAYMENTS:
    if p_["date"] < FY_START:
        continue
    c = CLIENTS[p_["client"]]
    post("BQ", p_["date"], p_["invoice"], p_["ref"], [("512000", "", "", p_["amount"], ZERO),
                                                      ("411000", c["aux"], c["pennylane"], ZERO, p_["amount"])])
# credit notes against invoices: lettering only (no cash)
# supplier payments
for si in SUP_INV:
    if si["paid_date"]:
        s = SUPPLIERS[si["supplier"]]
        post("BQ", si["paid_date"], si["number"], f"VIR {s['name'].upper()} {si['number']}",
             [("401000", s["aux"], s["name"].upper(), si["ttc"], ZERO), ("512000", "", "", ZERO, si["ttc"])])
for code, d, num, ttc in OPEN_SUP:
    s = SUPPLIERS[code]
    pd = next_bd(D(2026, 6, 10) if code != "F12" else D(2026, 6, 30))
    post("BQ", pd, num, f"VIR {s['name'].upper()} {num}", [("401000", s["aux"], s["name"].upper(), Decimal(ttc), ZERO),
                                                         ("512000", "", "", ZERO, Decimal(ttc))])
# payroll
PAYROLL_MONTH = {}
for (y, mth) in months(2026, 6, 2026, 11):
    ps = [x for x in PAYSLIPS if x["y"] == y and x["m"] == mth]
    brut = sum((x["brut"] for x in ps), ZERO)
    sal = sum((x["tot_sal"] for x in ps), ZERO)
    pat = sum((x["tot_pat"] for x in ps), ZERO)
    tr = sum((x["tr"] for x in ps), ZERO)
    pas = sum((x["pas"] for x in ps), ZERO)
    net = sum((x["net_paye"] for x in ps), ZERO)
    ret_s = sum((r_[3] for x in ps for r_ in x["sal"] if "AGIRC" in r_[0] or r_[0] == "APEC"), ZERO)
    ret_p = sum((r_[3] for x in ps for r_ in x["pat"] if "AGIRC" in r_[0] or r_[0] == "APEC" or r_[0].startswith("Prévoyance")
                 or r_[0].startswith("Complémentaire santé")), ZERO)
    mut_s = sum((r_[3] for x in ps for r_ in x["sal"] if r_[0].startswith("Complémentaire santé")), ZERO)
    urs_s = sal - ret_s - mut_s
    urs_p = pat - ret_p
    d = month_end(y, mth)
    PAYROLL_MONTH[(y, mth)] = dict(brut=brut, sal=sal, pat=pat, pas=pas, net=net, tr=tr, urssaf=urs_s + urs_p,
                                   retraite=ret_s + ret_p + mut_s, n=len(ps))
    post("PAIE", d, f"PAIE-{y}{mth:02d}", f"Paie {MOIS[mth - 1]} {y}",
         [("641100", "", "", brut, ZERO), ("645100", "", "", urs_p, ZERO), ("645300", "", "", ret_p, ZERO),
          ("421000", "", "", ZERO, net), ("431000", "", "", ZERO, urs_s + urs_p), ("437300", "", "", ZERO, ret_s + ret_p + mut_s),
          ("442100", "", "", ZERO, pas), ("467000", "", "", ZERO, tr)])
    pay_d = prev_bd(D(y, mth, 28))
    post("BQ", pay_d, f"PAIE-{y}{mth:02d}", f"VIR SALAIRES {MOIS[mth - 1].upper()} {y}",
         [("421000", "", "", net, ZERO), ("512000", "", "", ZERO, net)])
    ny, nm = add_months(y, mth, 1)
    dd5 = next_bd(D(ny, nm, 5))
    if dd5 <= END:
        post("BQ", dd5, f"DSN-{y}{mth:02d}", f"PRLV URSSAF RHONE-ALPES DSN {mth:02d}/{y}",
             [("431000", "", "", urs_s + urs_p, ZERO), ("512000", "", "", ZERO, urs_s + urs_p)])
        post("BQ", dd5, f"DSN-{y}{mth:02d}", f"PRLV CAISSE RETRAITE ET PREVOYANCE {mth:02d}/{y}",
             [("437300", "", "", ret_s + ret_p + mut_s, ZERO), ("512000", "", "", ZERO, ret_s + ret_p + mut_s)])
        post("BQ", dd5, f"DSN-{y}{mth:02d}", f"PRLV DGFIP PAS {mth:02d}/{y}",
             [("442100", "", "", pas, ZERO), ("512000", "", "", ZERO, pas)])
        post("BQ", dd5, f"TR-{y}{mth:02d}", f"PRLV TITRES-RESTAURANT {mth:02d}/{y}",
             [("467000", "", "", tr, ZERO), ("647500", "", "", tr, ZERO), ("512000", "", "", ZERO, tr * 2)])
# May social charges paid in June (opening balance)
post("BQ", D(2026, 6, 5), "DSN-202605", "PRLV URSSAF RHONE-ALPES DSN 05/2026",
     [("431000", "", "", Decimal("118940.00"), ZERO), ("512000", "", "", ZERO, Decimal("118940.00"))])
post("BQ", D(2026, 6, 5), "DSN-202605", "PRLV CAISSE RETRAITE ET PREVOYANCE 05/2026",
     [("437300", "", "", Decimal("46210.00"), ZERO), ("512000", "", "", ZERO, Decimal("46210.00"))])
post("BQ", D(2026, 6, 5), "DSN-202605", "PRLV DGFIP PAS 05/2026",
     [("442100", "", "", Decimal("21480.00"), ZERO), ("512000", "", "", ZERO, Decimal("21480.00"))])
# expense reports (non-agency expenses) reimbursed on the 5th business day of the next month
for (y, mth) in months(2026, 6, 2026, 11):
    nd = [x for x in EXPENSES if x["via"] == "ndf" and x["date"].year == y and x["date"].month == mth and PEOPLE[x["pid"]]["employee"]]
    if not nd:
        continue
    by_acc = defaultdict(lambda: ZERO)
    vat = ZERO
    for x in nd:
        acc = "625600" if x["category"] in ("Repas", "Hébergement") else "625100"
        by_acc[acc] += x["ht"]
        vat += x["vat"]
    tot = sum((x["amount"] for x in nd), ZERO)
    me = month_end(y, mth)
    lines = [(a, "", "", v, ZERO) for a, v in sorted(by_acc.items())] + [("445660", "", "", vat, ZERO), ("421800", "", "", ZERO, tot)]
    post("NDF", me, f"NDF-{y}{mth:02d}", f"Notes de frais {MOIS[mth - 1]} {y} ({len({x['pid'] for x in nd})} collaborateurs)", lines)
    rd = nth_bd(*add_months(y, mth, 1), 5)
    if rd <= END:
        post("BQ", rd, f"NDF-{y}{mth:02d}", f"VIR REMBOURSEMENT NOTES DE FRAIS {MOIS[mth - 1].upper()}",
             [("421800", "", "", tot, ZERO), ("512000", "", "", ZERO, tot)])
# VAT: monthly CA3 (option débits): due = collected - deductible of the month, paid on the 19th-24th of the next month
VAT_RETURNS = []
post("BQ", D(2026, 6, 19), "CA3-202605", "PRLV DGFIP TVA 05/2026",
     [("445510", "", "", Decimal("98640.00"), ZERO), ("512000", "", "", ZERO, Decimal("98640.00"))])
for (y, mth) in months(2026, 6, 2026, 11):
    col = sum((g["credit"] - g["debit"] for g in GL if g["account"] == "445710" and g["date"].year == y and g["date"].month == mth
               and g["journal"] != "AN"), ZERO)
    ded = sum((g["debit"] - g["credit"] for g in GL if g["account"] == "445660" and g["date"].year == y and g["date"].month == mth
               and g["journal"] != "AN"), ZERO)
    due = col - ded
    d = month_end(y, mth)
    post("OD", d, f"CA3-{y}{mth:02d}", f"Liquidation TVA {MOIS[mth - 1]} {y}",
         [("445710", "", "", col, ZERO), ("445660", "", "", ZERO, ded), ("445510", "", "", ZERO, due)])
    pdd = next_bd(D(*add_months(y, mth, 1), 19))
    VAT_RETURNS.append(dict(period=f"{y}-{mth:02d}", collected=col, deductible=ded, due=due, paid=pdd if pdd <= END else None))
    if pdd <= END:
        post("BQ", pdd, f"CA3-{y}{mth:02d}", f"PRLV DGFIP TVA {mth:02d}/{y}", [("445510", "", "", due, ZERO), ("512000", "", "", ZERO, due)])
# corporate income tax: balance of FY 2025-26 on 15/09, instalments on 15/08 and 15/11 for FY 2026-27
post("BQ", D(2026, 9, 15), "IS-SOLDE-2026", "PRLV DGFIP IS SOLDE EXERCICE 2025-2026",
     [("444000", "", "", Decimal("61200.00"), ZERO), ("512000", "", "", ZERO, Decimal("61200.00"))])
for d in (D(2026, 8, 17), D(2026, 11, 16)):
    post("BQ", d, f"IS-AC-{d.month:02d}", "PRLV DGFIP ACOMPTE IS", [("444000", "", "", Decimal("52400.00"), ZERO),
                                                                ("512000", "", "", ZERO, Decimal("52400.00"))])
# AGO of 17/11/2026: the 2025-26 profit goes to reserves (no dividend)
post("OD", D(2026, 11, 17), "AGO-2026", "Affectation du résultat 2025-2026 (AGO du 17/11/2026)",
     [("120000", "", "", Decimal("628900.00"), ZERO), ("106800", "", "", ZERO, Decimal("628900.00"))])
GL.sort(key=lambda g: (g["date"], ["AN", "VT", "HA", "PAIE", "NDF", "OD", "BQ"].index(g["journal"]), g["num"]))

BAL = defaultdict(lambda: [ZERO, ZERO])
for g in GL:
    BAL[g["account"]][0] += g["debit"]
    BAL[g["account"]][1] += g["credit"]
assert sum(v[0] for v in BAL.values()) == sum(v[1] for v in BAL.values())

# ---------------------------------------------------------------- public purchase orders / legal commitments
ENGAGEMENTS = []
for code, m in MISSIONS.items():
    if CLIENTS[m["client"]]["kind"] != "public":
        continue
    invs = [i for i in INVOICES if i["mission"] == code and i["doc"] == "facture" and not i["credited_by"]]
    if code == "TRF-2601P":
        for ref, d, amt in (("BC-2026-0412", D(2026, 5, 25), Decimal("160000.00")), ("BC-2026-0587", D(2026, 9, 22), Decimal("180000.00"))):
            used = sum((i["ht"] for i in invs if i["engagement"] == ref), ZERO)
            ENGAGEMENTS.append(dict(ref=ref, client=m["client"], mission=code, date=d, amount_ht=amt, invoiced_ht=used))
    elif code == "TRF-2603P":
        used = sum((i["ht"] for i in invs), ZERO)
        ENGAGEMENTS.append(dict(ref=m["engagement"], client=m["client"], mission=code, date=m["signed"], amount_ht=Decimal("240000.00"),
                                invoiced_ht=used))
    elif m["engagement"]:
        used = sum((i["ht"] for i in invs), ZERO)
        ENGAGEMENTS.append(dict(ref=m["engagement"], client=m["client"], mission=code, date=m["signed"], amount_ht=m["amount"],
                                invoiced_ht=used))

# ---------------------------------------------------------------- commercial proposals (SharePoint)
PROPOSALS = []
TWO_VERSIONS = {"STR-2603": Decimal("1.08"), "STR-2605": Decimal("1.07"), "TRF-2605": None, "STR-2609": Decimal("1.05"),
                "TRF-2604": Decimal("1.06"), "STR-2613": Decimal("1.04"), "TRF-2611": Decimal("1.05")}
for code, m in MISSIONS.items():
    c = CLIENTS[m["client"]]
    pub = c["kind"] == "public"
    rr = R("prop", code)
    d_final = m["signed"] - TD(days=rr.randint(6, 12) if not pub else rr.randint(28, 45))
    author = m["dm"]
    if code in TWO_VERSIONS:
        d1 = d_final - TD(days=rr.randint(12, 21))
        f = TWO_VERSIONS[code]
        amt1 = (m["amount"] * f / 1000).quantize(Decimal("1"), ROUND_HALF_UP) * 1000 if m["amount"] else None
        PROPOSALS.append(dict(id=f"PR-{code}-v1", mission=code, client=m["client"], prospect="", title=m["title"], version="v1",
                              date=next_bd(d1), author=author, amount_ht=amt1, budget_days=m["budget_days"], status="remplacée",
                              note="Grille tarifaire standard" if code == "TRF-2605" else "Première version avant négociation"))
    PROPOSALS.append(dict(id=f"PR-{code}-{'v2' if code in TWO_VERSIONS else 'v1'}", mission=code, client=m["client"], prospect="",
                          title=m["title"], version="v2" if code in TWO_VERSIONS else "v1", date=next_bd(d_final), author=author,
                          amount_ht=m["amount"], budget_days=m["budget_days"], status="gagnée",
                          note="Offre remise dans le cadre d'une consultation (MAPA)" if pub else
                          ("Tarifs négociés" if code in ("TRF-2605", "TRF-2603", "TRF-2613") else "")))
LOST = [
    ("PR-L1", "C11", "", "Schéma directeur des systèmes d'information magasins", D(2026, 9, 8), "dv06", 186000, 124, "perdue",
     "Le client retient un cabinet spécialisé SI"),
    ("PR-L2", "", "Syndicat intercommunal des eaux des Monts du Lyonnais", "Assistance à maîtrise d'ouvrage - schéma de mutualisation",
     D(2026, 7, 2), "dv33", 64500, 46, "perdue", "Appel d'offres MAPA, classés 2e sur 4"),
    ("PR-L3", "C09", "", "Stratégie RH et attractivité des métiers soignants", D(2026, 10, 12), "dv34", 58000, 42, "sans suite",
     "Pas de réponse malgré deux relances"),
    ("PR-L4", "C07", "", "Organisation commerciale et go-to-market Europe", D(2026, 8, 25), "dv04", 72000, 50, "reportée",
     "Reporté après la levée de fonds (T1 2027)"),
    ("PR-L5", "", "Brasseries du Mont-Pilat", "Plan stratégique et business plan 2027-2030", D(2026, 10, 27), "dv13", 68000, 48,
     "en attente", "Soutenance le 19/11, décision attendue en décembre"),
    ("PR-L6", "C01", "", "Revue des achats indirects", D(2026, 6, 16), "dv06", 49000, 36, "perdue", "Le client internalise le sujet"),
]
for (pid_, cli, prospect, title, d, author, amt, days, status, note) in LOST:
    PROPOSALS.append(dict(id=pid_, mission="", client=cli, prospect=prospect, title=title, version="v1", date=d, author=author,
                          amount_ht=Decimal(amt), budget_days=days, status=status, note=note))
PROPOSALS.sort(key=lambda x: (x["date"], x["id"]))

# ---------------------------------------------------------------- facts, meetings, events
LDM_DOCS = []  # filled by the DATOS generator
REV_DAYS_1410 = int(sum((e["hours"] for e in ENTRIES if e["project"] == "STR-2605" and e["date"] <= D(2026, 10, 14)), ZERO) / HOURS_PER_DAY)
REV_DAYS_END = str((sum((e["hours"] for e in ENTRIES if e["project"] == "STR-2605"), ZERO) / HOURS_PER_DAY).quantize(Decimal("0.1"))).replace(".", ",")
HECHOS = [
    ("H01", D(2026, 10, 21), "STR-2608", "C13", "dv03", "Hervé Morel accepte par email 8 jours complémentaires (11 200 € HT) pour approcher 3 cibles de plus; aucun avenant signé",
     "avenant_email"),
    ("H02", D(2026, 10, 1), "STR-2607", "C10", "dv13", "Sébastien Dubost demande de poursuivre la mission jusqu'à fin novembre au même tarif; la lettre de mission expirait le 30/09; pas d'avenant",
     "prolongation_email"),
    ("H03", D(2026, 10, 2), "STR-2611", "C08", "dv57", "Françoise Ollier conteste la facture de solde : l'acompte de 11 550 € HT n'est pas déduit; avoir émis le 06/10",
     "contestation"),
    ("H04", D(2026, 7, 9), "TRF-2601P", "P02", "dv57", "Rejet Chorus Pro de la facture de juin du CHI des Monts d'Or : numéro d'engagement absent; le bon de commande est BC-2026-0412",
     "rejet_chorus"),
    ("H05", D(2026, 9, 22), "TRF-2601P", "P02", "dv34", "Le CHI envoie un second bon de commande BC-2026-0587 (180 000 € HT); le premier (BC-2026-0412, 160 000 € HT) est presque consommé",
     "bon_commande"),
    ("H06", D(2026, 11, 25), "TRF-2604P", "P06", "dv57", "Rejet Chorus Pro de la facture INSMT : code service SG-ACHATS absent",
     "rejet_chorus"),
    ("H07", D(2026, 11, 10), "TRF-2602P", "P03", "dv07", "Relance du SMEGG : facture de solde mise à disposition le 01/10, service fait non validé, toujours pas mandatée",
     "relance_public"),
    ("H08", D(2026, 9, 14), "TRF-2603", "C02", "dv06", "Guillaume Rey saisit en retard ses temps d'août sur Berthier (après la facture d'août)",
     "saisie_tardive"),
    ("H09", D(2026, 10, 7), "TRF-2605", "C11", "dv57", "Laetitia applique la grille standard (consultant senior 1 350 €) au lieu du tarif négocié de 1 250 € sur les factures d'août et de septembre de Ferroux",
     "tarif"),
    ("H10", D(2026, 10, 14), "STR-2605", "C05", "dv14", f"Olivier Perrin signale en interne le dépassement du forfait Revermont ({REV_DAYS_1410} jours saisis au 14/10 pour {MISSIONS['STR-2605']['budget_days']} vendus), sans avenant",
     "depassement"),
    ("H11", D(2026, 11, 13), "", "", "dv09", "Revue des rémunérations 2027 envoyée aux associés (confidentiel : salaires individuels)",
     "confidentiel_rh"),
    ("H12", D(2026, 10, 2), "TRF-2609", "C14", "dv06", "La lettre de mission Rhodanienne est signée le 02/10 alors que l'équipe travaille depuis le 14/09",
     "ldm_tardive"),
    ("H13", D(2026, 11, 3), "", "", "dv58", "Karim prépare la liste des temps non facturés pour la revue de facturation; oublie Berthier",
     "revue_facturation"),
    ("H14", D(2026, 10, 12), "", "F03", "dv08", "Nathalie reçoit le relevé de septembre de Voyages Affaires Saône par email et via la plateforme; enregistré deux fois",
     "doublon_fournisseur"),
    ("H15", D(2026, 11, 6), "", "F12", "dv08", "Frédéric Aubert facture 14 jours en octobre; Harvest n'en montre que 12",
     "freelance_jours"),
    ("H16", D(2026, 9, 30), "", "", "dv09", "Départ de Kévin Blanc (démission), solde de tout compte",
     "rh_depart"),
]
REUNIONS = [  # id, date, time, kind, mission, organizer, attendees, minutes, fact
    ("TEAMS-01", D(2026, 6, 3), "09:00", "staffing", "", "dv05", ["dv05", "dv03", "dv04", "dv06", "dv13", "dv14", "dv33", "dv34"], 32, "Staffing juin: lancement Croix-Paquet, CHI, Néolab DD"),
    ("TEAMS-02", D(2026, 6, 8), "14:00", "facturation", "", "dv07", ["dv07", "dv02", "dv57", "dv58", "dv08"], 28, "Revue de facturation mai: Saône-Lumière en retard"),
    ("TEAMS-03", D(2026, 6, 26), "10:00", "copil", "TRF-2604", "dv33", ["dv33", "dv05", "dv35", "dv38"], 46, "COPIL MPP: chantiers pilotes, report de fin au 30/09"),
    ("TEAMS-04", D(2026, 7, 6), "14:00", "facturation", "", "dv07", ["dv07", "dv02", "dv57", "dv58"], 26, "Revue de facturation juin; dépôts Chorus"),
    ("TEAMS-05", D(2026, 7, 10), "10:30", "copil", "STR-2602P", "dv04", ["dv04", "dv03", "dv10", "dv28"], 52, "COPIL RSH: diagnostic patrimonial validé"),
    ("TEAMS-06", D(2026, 7, 15), "09:00", "staffing", "", "dv03", ["dv03", "dv05", "dv04", "dv06", "dv13", "dv14", "dv33", "dv34"], 35, "Staffing été et rentrée"),
    ("TEAMS-07", D(2026, 7, 17), "14:00", "copil", "STR-2605", "dv14", ["dv14", "dv03", "dv16", "dv20"], 41, "COPIL Revermont: pistes de diversification"),
    ("TEAMS-08", D(2026, 8, 31), "09:00", "staffing", "", "dv05", ["dv05", "dv03", "dv04", "dv06", "dv13", "dv14", "dv33", "dv34"], 38, "Staffing rentrée: AML, RTOL, INSMT, Rhodanienne"),
    ("TEAMS-09", D(2026, 9, 7), "14:00", "facturation", "", "dv07", ["dv07", "dv02", "dv57", "dv58", "dv01"], 31, "Revue de facturation août"),
    ("TEAMS-10", D(2026, 9, 18), "10:00", "copil", "STR-2601P", "dv14", ["dv14", "dv03", "dv17", "dv20"], 48, "COPIL CC Coteaux d'Azergues: phase 1"),
    ("TEAMS-11", D(2026, 9, 24), "16:00", "copil", "STR-2603", "dv04", ["dv04", "dv01", "dv03", "dv10", "dv26"], 55, "COPIL final Velcor; lancement phase export"),
    ("TEAMS-12", D(2026, 9, 28), "09:00", "staffing", "", "dv03", ["dv03", "dv05", "dv04", "dv06", "dv13", "dv14", "dv33", "dv34"], 33, "Staffing octobre"),
    ("TEAMS-13", D(2026, 10, 5), "14:00", "facturation", "", "dv07", ["dv07", "dv02", "dv57", "dv58"], 34, "Revue de facturation septembre"),
    ("TEAMS-14", D(2026, 10, 14), "11:00", "interne", "STR-2605", "dv14", ["dv14", "dv03", "dv16"], 18, "Point budget Revermont: dépassement"),
    ("TEAMS-15", D(2026, 10, 23), "10:00", "copil", "STR-2602P", "dv04", ["dv04", "dv03", "dv10", "dv28", "dv32"], 50, "COPIL RSH: scénarios"),
    ("TEAMS-16", D(2026, 10, 26), "09:00", "staffing", "", "dv05", ["dv05", "dv03", "dv04", "dv06", "dv13", "dv14", "dv33", "dv34"], 36, "Staffing novembre; Néolab ops"),
    ("TEAMS-17", D(2026, 10, 29), "15:00", "copil", "TRF-2605", "dv06", ["dv06", "dv02", "dv47", "dv50"], 44, "Comité programme Ferroux"),
    ("TEAMS-18", D(2026, 11, 4), "14:00", "facturation", "", "dv07", ["dv07", "dv02", "dv57", "dv58", "dv01"], 39, "Revue de facturation octobre; SMEGG; temps non facturés"),
    ("TEAMS-19", D(2026, 11, 13), "10:00", "copil", "STR-2601P", "dv14", ["dv14", "dv03", "dv17", "dv20"], 45, "COPIL Coteaux d'Azergues: enjeux"),
    ("TEAMS-20", D(2026, 11, 20), "09:30", "copil", "STR-2609", "dv04", ["dv04", "dv01", "dv03", "dv25", "dv29"], 53, "COPIL AML: diagnostic et ambitions"),
    ("TEAMS-21", D(2026, 11, 23), "09:00", "staffing", "", "dv03", ["dv03", "dv05", "dv04", "dv06", "dv13", "dv14", "dv33", "dv34"], 31, "Staffing décembre"),
    ("TEAMS-22", D(2026, 11, 24), "14:00", "copil", "TRF-2608", "dv33", ["dv33", "dv05", "dv37", "dv42"], 42, "COPIL Alpes IF: tableau de bord"),
]
EVENTS = [
    (D(2026, 2, 24), "Lettre de mission Velcor (plan stratégique, forfait 186 000 € HT) signée"),
    (D(2026, 3, 5), "Lettre de mission Berthier (achats, régie) signée"),
    (D(2026, 4, 28), "Lettre de mission Ferroux (PMO logistique, régie, tarifs négociés CS 1 250 €) signée"),
    (D(2026, 6, 1), "Début de l'exercice 2026-2027; démarrage CHI des Monts d'Or, Croix-Paquet, CC Coteaux d'Azergues"),
    (D(2026, 7, 9), "Chorus Pro: facture de juin du CHI rejetée (numéro d'engagement absent); avoir et nouvelle facture le 10/07"),
    (D(2026, 9, 1), "Réforme: réception obligatoire des factures électroniques; premières factures fournisseurs Factur-X via Pennylane"),
    (D(2026, 9, 1), "Arrivée d'Ambre Petit et Nathan Girardin (analystes)"),
    (D(2026, 9, 14), "Rhodanienne: l'équipe démarre sans lettre de mission signée (signée le 02/10)"),
    (D(2026, 9, 14), "Berthier: Guillaume Rey saisit ses temps d'août après la facture d'août; jamais facturés"),
    (D(2026, 9, 30), "Fin de la mission Velcor STR-2603; départ de Kévin Blanc"),
    (D(2026, 10, 1), "Brouilly: lettre de mission expirée, poursuite acceptée par email; SMEGG: facture de solde déposée"),
    (D(2026, 10, 2), "Confluent conteste la facture de solde (acompte non déduit)"),
    (D(2026, 10, 5), "Lancement Velcor phase 2 (STR-2610); Thomas Mercier saisit encore sur STR-2603 jusqu'au 23/10"),
    (D(2026, 10, 21), "Morel-Vercors: 8 jours complémentaires acceptés par email (avenant n° 1 jamais signé)"),
    (D(2026, 10, 30), f"Fin de la mission Revermont: {REV_DAYS_END} jours consommés pour {MISSIONS['STR-2605']['budget_days']} vendus, sans avenant"),
    (D(2026, 11, 17), "AGO: approbation des comptes 2025-2026, résultat affecté en réserves"),
    (D(2026, 11, 25), "Chorus Pro: facture INSMT rejetée (code service absent); avoir et nouvelle facture le 26/11"),
    (D(2026, 11, 30), "Fin des données; facturation régie de novembre prévue le 08/12"),
]

# ---------------------------------------------------------------- write tables
os.makedirs(OUT, exist_ok=True)
write_json(OUT, "empresa.json", COMPANY)
write_csv(OUT, "personas.csv", [dict(id=p["id"], name=p["name"], sex=p["sex"], grade=p["grade"], harvest_role=GRADES.get(p["grade"], ""),
                                     pole=p["pole"], reports_to=p["reports_to"], title=p["title"], email=p["email"],
                                     employee=p["employee"], entry=p["entry"], exit=p["exit"], monthly_gross=p["gross"] or "",
                                     birth_year=p["birth_year"] or "", matricule=p["matricule"], in_harvest=p["harvest"],
                                     pas_rate=p["pas_rate"], cadre=p["cadre"], mandataire=p["mandataire"],
                                     company=p.get("company", ""), daily_price=p.get("price", "")) for p in PEOPLE.values()])
write_csv(OUT, "clientes.csv", [dict(code=c["code"], legal_name=c["legal_full"], kind=c["kind"], form=c["form"],
                                     name_harvest=c["harvest"], name_pennylane=c["pennylane"], name_sharepoint=c["sharepoint"],
                                     siren=c["siren"], siret=c["siret"], tva=c["tva"], address=c["address"], cp=c["cp"],
                                     city=c["city"], sector=c["sector"], contact=c["contact"], contact_role=c["contact_role"],
                                     contact_email=c["contact_email"], pole=c["pole"], terms_days=c["terms_days"],
                                     terms_end_of_month=c["terms_eom"], chorus=c["chorus"], code_service=c["code_service"],
                                     engagement_required=c["engagement_required"], public_category=c["public_cat"],
                                     pennylane_aux=c["aux"]) for c in CLIENTS.values()])
write_csv(OUT, "misiones.csv", [dict(code=m["code"], client=m["client"], title=m["title"], harvest_name=HARVEST_NAME[m["code"]],
                                     pole=m["pole"], kind=m["kind"], partner=m["partner"], dm=m["dm"], ldm_signed=m["signed"],
                                     start=m["start"], end_ldm=m["end"], work_end=m["work_end"], closed=m["closed"],
                                     forfait_ht=m["amount"] or "", budget_days=m["budget_days"] or "", frais=m["frais"],
                                     acompte_pct=m["acompte"] or "", milestones="|".join(f"{l} ({p}% le {d})" for l, p, d in m["milestones"]),
                                     engagement=m["engagement"] or "",
                                     rate_ass=m["rates"]["ASS"], rate_dm=m["rates"]["DM"], rate_cs=m["rates"]["CS"],
                                     rate_c=m["rates"]["C"], rate_a=m["rates"]["A"],
                                     team="|".join(pid for pid, _ in m["team"])) for m in MISSIONS.values()])
write_csv(OUT, "harvest_temps.csv", [dict(id=e["id"], date=e["date"], person=e["pid"], name=PEOPLE[e["pid"]]["name"],
                                          project=e["project"], client=e["client"], task=e["task"], notes=e["notes"],
                                          hours=e["hours"], billable=e["billable"], grade=e["grade_billed"],
                                          rate_day=e["rate_day"], rate_hour=e["rate_hour"], amount=e["amount"],
                                          cost_hour=e["cost_hour"], cost=e["cost"], invoice=e["invoice"],
                                          invoiced=bool(e["invoice"]), entered=e["entered"], in_export=e["date"] >= START,
                                          trap=e.get("trap", "")) for e in ENTRIES])
write_csv(OUT, "harvest_frais.csv", [dict(id=x["id"], date=x["date"], person=x["pid"], mission=x["mission"], client=x["client"],
                                          category=x["category"], notes=x["notes"], amount_ttc=x["amount"], vat_rate=x["vat_rate"],
                                          ht=x["ht"], vat=x["vat"], via=x["via"], billable=x["billable"], invoice=x["invoice"],
                                          invoice_again=x["invoice2"], invoiced=bool(x["invoice"])) for x in EXPENSES])
write_csv(OUT, "factures_clients.csv", [dict(number=i["number"], doc=i["doc"], date=i["date"], due=i["due"], client=i["client"],
                                             mission=i["mission"], kind=i["kind"], period=i["period"], ht=i["ht"], tva=i["tva"],
                                             ttc=i["ttc"], paid=i["paid"], paid_date=i["paid_date"], balance=i["balance"],
                                             status=i["status"], chorus=i["chorus"], engagement=i["engagement"],
                                             code_service=i["code_service"], ref=i["ref"], credited_by=i["credited_by"],
                                             replaces=i["replaces"], in_period=i["date"] >= START, trap=i["trap"], note=i["note"])
                                        for i in INVOICES])
write_csv(OUT, "factures_clients_lignes.csv", [dict(invoice=l["invoice"], n=l["n"], desc=l["desc"], qty=l["qty"], unit=l["unit"],
                                                    pu=l["pu"], ht=l["ht"], kind=l["kind"], grade=l["grade"], people=l["pids"])
                                               for l in LINES])
write_csv(OUT, "encaissements.csv", [dict(id=p_["id"], date=p_["date"], client=p_["client"], invoice=p_["invoice"],
                                          amount=p_["amount"], channel=p_["channel"], bank_label=p_["ref"]) for p_ in PAYMENTS])
write_csv(OUT, "chorus_depots.csv", [dict(invoice=r_["invoice"], chorus_id=r_["chorus_id"], deposit=r_["deposit"], client=r_["client"],
                                          engagement=r_["engagement"], code_service=r_["code_service"], limit_days=r_["limit_days"],
                                          last_status=r_["status"], reject_reason=r_["rejected"]) for r_ in CHORUS_DOCS])
write_csv(OUT, "chorus_statuts.csv", CHORUS)
write_csv(OUT, "engagements.csv", ENGAGEMENTS)
write_csv(OUT, "propositions.csv", PROPOSALS)
write_csv(OUT, "fournisseurs.csv", [dict(code=s["code"], name=s["name"], form=s["form"], address=s["address"], cp=s["cp"],
                                         city=s["city"], category=s["category"], account=s["account"], terms_days=s["terms"],
                                         einvoice_from=s["einvoice_from"], siren=s["siren"], siret=s["siret"], tva=s["tva"],
                                         iban=s["iban"], pennylane_aux=s["aux"]) for s in SUPPLIERS.values()])
write_csv(OUT, "factures_fournisseurs.csv", [dict(id=si["id"], supplier=si["supplier"], number=si["number"], date=si["date"],
                                                  due=si["due"], ht=si["ht"], tva=si["tva"], ttc=si["ttc"], channel=si["channel"],
                                                  booked_copy=si["booked"], paid_date=si["paid_date"],
                                                  lines="|".join(f"{a} = {b} (TVA {int(r_ * 1000) / 10} %)" for a, b, r_ in si["lines"]),
                                                  days=si.get("days", ""), harvest_days=si.get("harvest_days", ""),
                                                  pdf_days=si.get("pdf_days", ""), trap=si["trap"], note=si["note"])
                                             for si in SUP_INV])
write_csv(OUT, "paie.csv", [dict(person=x["pid"], name=PEOPLE[x["pid"]]["name"], month=f"{x['y']}-{x['m']:02d}", brut=x["brut"],
                                 cotisations_salariales=x["tot_sal"], cotisations_patronales=x["tot_pat"],
                                 titres_restaurant=x["tr"], net_avant_impot=x["net_avant"], net_imposable=x["net_imposable"],
                                 pas_taux=x["pas_rate"], pas=x["pas"], net_paye=x["net_paye"], cout_employeur=x["cout"],
                                 date_paiement=x["pay_date"]) for x in PAYSLIPS])
write_csv(OUT, "ecritures.csv", [dict(journal=g["journal"], num=g["num"], date=g["date"], account=g["account"],
                                      account_label=ACC.get(g["account"], ""), aux=g["aux"], aux_label=g["aux_lib"],
                                      piece=g["piece"], piece_date=g["piece_date"], label=g["label"], debit=g["debit"],
                                      credit=g["credit"]) for g in GL])
write_csv(OUT, "balance.csv", [dict(account=a, label=ACC.get(a, ""), debit=v[0], credit=v[1],
                                    solde=v[0] - v[1]) for a, v in sorted(BAL.items())])
write_csv(OUT, "tva.csv", VAT_RETURNS)
write_csv(OUT, "hechos_correo.csv", [dict(id=h_[0], date=h_[1], mission=h_[2], party=h_[3], owner=h_[4], fact=h_[5], kind=h_[6])
                                     for h_ in HECHOS])
write_csv(OUT, "reuniones.csv", [dict(id=r_[0], date=r_[1], time=r_[2], kind=r_[3], mission=r_[4], organizer=r_[5],
                                      attendees="|".join(r_[6]), minutes=r_[7], summary=r_[8]) for r_ in REUNIONS])
write_csv(OUT, "eventos.csv", [dict(fecha=d, evento=e) for d, e in EVENTS])

# ---------------------------------------------------------------- summary
per = [i for i in INVOICES if START <= i["date"] <= END]
rev = sum((i["ht"] for i in per), ZERO)
hon = sum((l["ht"] for l in LINES if INV[l["invoice"]]["date"] >= START and l["kind"] != "frais"), ZERO)
fr = sum((l["ht"] for l in LINES if INV[l["invoice"]]["date"] >= START and l["kind"] == "frais"), ZERO)
unb = defaultdict(lambda: [ZERO, ZERO])
for e in ENTRIES:
    if e["billable"] and not e["invoice"] and e["date"] >= START:
        unb[e["client"]][0] += e["hours"]
        unb[e["client"]][1] += e["amount"]
mission_days = {}
for code, m in MISSIONS.items():
    hrs = sum((e["hours"] for e in ENTRIES if e["project"] == code), ZERO)
    mission_days[code] = str((hrs / HOURS_PER_DAY).quantize(Q2))
util = {}
for pid, p in PEOPLE.items():
    if p["harvest"] and p["employee"]:
        tot = sum((e["hours"] for e in ENTRIES if e["pid"] == pid and e["date"] >= START and e["project"] != "INT-ABS"), ZERO)
        bil = sum((e["hours"] for e in ENTRIES if e["pid"] == pid and e["date"] >= START and e["billable"]), ZERO)
        util[pid] = str((bil / tot * 100).quantize(Decimal("0.1"))) if tot else "0"
summary = {
    "period": [str(START), str(END)],
    "revenue_period_ht": str(rev), "fees_period_ht": str(hon), "frais_period_ht": str(fr),
    "invoices_period": len([i for i in per if i["doc"] == "facture"]), "credit_notes_period": len([i for i in per if i["doc"] == "avoir"]),
    "receipts_period": str(sum((p_["amount"] for p_ in PAYMENTS if p_["date"] >= START), ZERO)),
    "open_receivables_end": str(sum((i["balance"] for i in INVOICES if i["status"] in ("En retard", "À venir")), ZERO)),
    "unbilled_billable_by_client": {k: {"hours": str(v[0]), "amount": str(v[1])} for k, v in sorted(unb.items())},
    "unbilled_total": str(sum((v[1] for v in unb.values()), ZERO)),
    "mission_days_total": mission_days,
    "harvest_entries_in_export": len([e for e in ENTRIES if e["date"] >= START]),
    "harvest_entries_total": len(ENTRIES), "expenses": len(EXPENSES),
    "supplier_invoices": len(SUP_INV), "payslips": len(PAYSLIPS),
    "payroll_brut_period": str(sum((x["brut"] for x in PAYSLIPS), ZERO)),
    "payroll_cost_period": str(sum((x["cout"] for x in PAYSLIPS), ZERO)),
    "bank_end": str(BAL["512000"][0] - BAL["512000"][1]),
    "headcount_end": len([p for p in PEOPLE.values() if p["employee"] and active(p["id"], END)]),
    "utilisation_pct": util,
    "chorus_deposits": len(CHORUS_DOCS), "chorus_rejected": [r_["invoice"] for r_ in CHORUS_DOCS if r_["status"] == "Rejetée"],
    "gl_lines": len(GL),
    "counts": {"personas": len(PEOPLE), "clientes": len(CLIENTS), "misiones": len(MISSIONS), "harvest_temps": len(ENTRIES),
               "harvest_frais": len(EXPENSES), "factures_clients": len(INVOICES), "factures_clients_lignes": len(LINES),
               "encaissements": len(PAYMENTS), "chorus_depots": len(CHORUS_DOCS), "chorus_statuts": len(CHORUS),
               "fournisseurs": len(SUPPLIERS), "factures_fournisseurs": len(SUP_INV), "paie": len(PAYSLIPS),
               "ecritures": len(GL), "balance": len(BAL), "hechos_correo": len(HECHOS), "reuniones": len(REUNIONS),
               "engagements": len(ENGAGEMENTS), "propositions": len(PROPOSALS),
               "eventos": len(EVENTS)},
}
write_json(OUT, "_resumen.json", summary)
if __name__ == "__main__":
    print(json.dumps({k: summary[k] for k in ("revenue_period_ht", "fees_period_ht", "frais_period_ht", "invoices_period",
                                              "unbilled_total", "bank_end", "headcount_end", "gl_lines", "counts")}, indent=1))
