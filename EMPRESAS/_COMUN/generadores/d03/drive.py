"""Google Drive: Klanten (implementation plans, kick-off notes, QBR decks), Offertes (quotes with versions),
Financiën (price lists, MRR overview, budget, indexation sheet, renewals tracker), Bestuur and HR (restricted),
Legal (contract templates)."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Spacer, Table, TableStyle

from . import contract_text as T
from .base import (D, CUST, CONTRACTS, CONTRACTS_BY, DEALS, IDX, INDICES, PRICES, MRR, TICKETS, PAYROLL, PEOPLE,
                   PROSPECTS, EMP, R, dd, money, out, contact, cname, pname, first, d_nl, d_nl_long, d_en_long, eur,
                   nick, MAAND, P0, P1)

FOLDER = "Archivos - Google Drive"
INDEX = []
RED = colors.HexColor("#C8102E")
INK = colors.HexColor("#1A1F36")


def idx(path, kind, code=None, note=""):
    INDEX.append(dict(path=path, kind=kind, customer=code or "", note=note))
    return path


def when(d, h=10):
    return dt.datetime(d.year, d.month, d.day, h, 0)


# ---------------------------------------------------------------- slides (Google Slides exported to PDF)
def slide_pdf(path, slides, title, author, when_):
    """slides: list of (heading, [flowables])."""
    S = D.styles(12)
    story = []
    for i, (head, body) in enumerate(slides):
        if i:
            story.append(PageBreak())
        story.append(D.P(head, "h1", S=S))
        story.append(Spacer(1, 4 * mm))
        story += body

    def on_page(cv, doc):
        cv.setFillColor(RED)
        cv.rect(0, 0, 8 * mm, landscape(A4)[1], fill=1, stroke=0)
        cv.setFont("Helvetica-Bold", 10)
        cv.setFillColor(RED)
        cv.drawRightString(landscape(A4)[0] - 14 * mm, 12 * mm, "tulpwerk")
    D.build_pdf(path, story, title=title, author=author, creator="Google Slides", pagesize=landscape(A4),
                margins=(20, 16, 16, 18), on_page=on_page, page_numbers="{p}")
    return path


def bullets(items, S=None):
    S = S or D.styles(12)
    return [D.P("•  " + t, "n", S=S) for t in items]


# ---------------------------------------------------------------- Klanten
def impl_plan(code):
    c = CUST[code]
    of = next(x for x in CONTRACTS_BY[code] if x["kind"] == "initial")
    start = dd(of["start"])
    sig, adm = contact(code, "sig"), contact(code, "adm")
    lang = c["language"]
    nl = lang == "nl"
    owner = "tx06"
    ko = max(start - dt.timedelta(days=28), dd(of["signed"]) + dt.timedelta(days=4))
    while ko.weekday() > 4:
        ko += dt.timedelta(days=1)
    phases = [(ko, "Kick-off en inventarisatie" if nl else "Kick-off and inventory"),
              (start - dt.timedelta(days=21), "Import stamgegevens en contracturen" if nl else "Import master data and contract hours"),
              (start - dt.timedelta(days=14), "Inrichten cao-regels, toeslagen en locaties" if nl else "Configure agreement rules, allowances and sites"),
              (start - dt.timedelta(days=9), "Koppeling salarisadministratie testen" if nl else "Test payroll integration"),
              (start - dt.timedelta(days=5), "Training planners en teamleiders" if nl else "Training planners and team leads"),
              (start, "Go-live" if nl else "Go-live"),
              (start + dt.timedelta(days=30), "Evaluatie na 30 dagen" if nl else "30-day review")]
    items = [x.split(":")[0] for x in of["items"].split("|")]
    blocks = [("h1", f"Implementatieplan {c['hubspot_name']}" if nl else f"Implementation plan {c['hubspot_name']}"),
              ("meta", f"Versie 1.{R('ipv', code).randint(1, 4)} · {pname(owner)} · {d_nl(ko + dt.timedelta(days=1))}"),
              ("h2", "1. Doel" if nl else "1. Goal"),
              ("p", (f"{c['legal_name']} gaat per {d_nl(start)} roosteren met Tulpwerk {of['plan']} voor "
                     f"{D.num(int(of['users']), 0)} gebruikers. Dit plan beschrijft de stappen tot en met de livegang en "
                     f"de eerste evaluatie.") if nl else
               (f"{c['legal_name']} starts rostering with Tulpwerk {of['plan']} on {d_en_long(start)} for "
                f"{int(of['users']):,} users. This plan describes the steps up to go-live and the first review.")),
              ("h2", "2. Scope" if nl else "2. Scope"),
              ("bullets", [f"Modules: {', '.join(items)}", ("Locaties: alle vestigingen van " if nl else "Sites: all sites of ") + c["hubspot_name"],
                           ("Koppeling: export naar de salarisadministratie (CSV)" if nl else "Integration: export to payroll (CSV)"),
                           ("Buiten scope: tijdregistratie via prikklokken" if nl else "Out of scope: time clocks")]),
              ("h2", "3. Planning" if nl else "3. Timeline"),
              ("table", ["Datum" if nl else "Date", "Activiteit" if nl else "Activity", "Verantwoordelijk" if nl else "Owner"],
               [[d_nl(d) if nl else d.strftime("%d/%m/%Y"), a, pname(owner) if k % 2 == 0 else cname(adm)]
                for k, (d, a) in enumerate(phases)]),
              ("h2", "4. Projectteam" if nl else "4. Project team"),
              ("kv", [("Opdrachtgever" if nl else "Sponsor", f"{cname(sig)}, {sig['title']}"),
                      ("Projectleider klant" if nl else "Customer project lead", f"{cname(adm)}, {adm['title']}"),
                      ("Implementatieconsultant" if nl else "Implementation consultant", pname(owner)),
                      ("Customer success manager", pname(c["csm"]))]),
              ("h2", "5. Risico's" if nl else "5. Risks"),
              ("bullets", (["Aanlevering contracturen uit het HR-systeem kan vertragen",
                            "Afwijkende afspraken met de OR over toeslagen moeten vóór de training bekend zijn",
                            "Zomerperiode: beperkte beschikbaarheid planners"] if nl else
                           ["Delivery of contract hours from the HR system may be late",
                            "Local agreements on allowances must be known before training"]))]
    path = out(FOLDER, "Klanten", D.fname(c["hubspot_name"]), D.fname(f"Implementatieplan {c['hubspot_name']}.docx" if nl else
                                                                       f"Implementation plan {c['hubspot_name']}.docx"))
    D.docx(path, [b for b in blocks if b[0] != "table"] if False else _docx_blocks(blocks), title="Implementatieplan",
           author=pname(owner), when=when(ko + dt.timedelta(days=1)))
    return idx(path, "implementation plan", code)


def _docx_blocks(blocks):
    outb = []
    for b in blocks:
        if b[0] == "table":
            outb.append(("table", b[1], b[2]))
        else:
            outb.append(b)
    return outb


def kickoff_notes(code):
    c = CUST[code]
    start = dd(c["customer_since"])
    signed = dd(next(x for x in CONTRACTS_BY[code] if x["kind"] == "initial")["signed"])
    d0 = max(start - dt.timedelta(days=28), signed + dt.timedelta(days=4))
    while d0.weekday() > 4:
        d0 += dt.timedelta(days=1)
    nl = c["language"] == "nl"
    sig, adm, fin = contact(code, "sig"), contact(code, "adm"), contact(code, "fin")
    acts = (["Klant levert personeelsbestand met contracturen aan uiterlijk " + d_nl(d0 + dt.timedelta(days=5)),
             "Tulpwerk richt testomgeving in en deelt inloggegevens", f"Factuuradres: {fin['email']}",
             "Volgende overleg: wekelijks op dinsdag 10:00"] if nl else
            ["Customer delivers staff list with contract hours by " + d0.strftime("%d/%m/%Y"),
             "Tulpwerk sets up the test environment", f"Billing email: {fin['email']}", "Weekly call on Tuesday 10:00"])
    if code == "C131":
        acts.append("DPA: customer's DPO requires a German AVV; Milan to follow up")
    blocks = [("h1", f"Kick-off {c['hubspot_name']} - notulen" if nl else f"Kick-off {c['hubspot_name']} - minutes"),
              ("meta", f"{d_nl(d0)} · Teams/Zoom · {pname('tx06')}"),
              ("h2", "Aanwezig" if nl else "Present"),
              ("bullets", [f"{cname(sig)} ({sig['title']})", f"{cname(adm)} ({adm['title']})", pname("tx06"),
                           pname(c["csm"])]),
              ("h2", "Besproken" if nl else "Discussed"),
              ("bullets", (["Doelen: minder handwerk bij het roosteren, sneller ruilen, betere urenverantwoording",
                            f"Startdatum {d_nl(start)}, facturatie vanaf die datum",
                            "Rollen en rechten: planners, teamleiders, medewerkers"] if nl else
                           ["Goals: less manual rostering work, faster swaps", f"Start date {d_en_long(start)}",
                            "Roles and permissions"])),
              ("h2", "Actiepunten" if nl else "Actions"), ("bullets", acts)]
    path = out(FOLDER, "Klanten", D.fname(c["hubspot_name"]), D.fname(f"Kick-off notulen {d_nl(d0)}.docx" if nl else
                                                                       f"Kick-off minutes {d0:%Y-%m-%d}.docx"))
    D.docx(path, blocks, title="Kick-off", author=pname("tx06"), when=when(d0, 16))
    return idx(path, "kick-off notes", code)


def qbr(code, q):
    c = CUST[code]
    nl = c["language"] == "nl"
    qe = dt.date(2026, 6, 30) if q == 2 else dt.date(2026, 9, 30)
    qs = dt.date(2026, 4, 1) if q == 2 else dt.date(2026, 7, 1)
    r = R("qbr", code, q)
    users = int(c["users_now"])
    tk = [t for t in TICKETS if t["customer"] == code and qs <= dd(t["created"]) <= qe]
    deal = [d for d in DEALS if d["customer"] == code and d["pipeline"] == "Renewals" and dd(d["renewal_date"] or "2000-01-01") > qe]
    ren = min((dd(d["renewal_date"]) for d in deal), default=None)
    if code == "C091":
        ren = dt.date(2027, 4, 1)
    S = D.styles(12)
    kpi = [["KPI", f"Q{q - 1} 2026", f"Q{q} 2026"],
           ["Actieve gebruikers" if nl else "Active users", D.num(int(users * r.uniform(0.9, 0.97)), 0), D.num(users, 0)],
           ["Gebruikers met app (%)" if nl else "App users (%)", f"{r.randint(62, 80)}%", f"{r.randint(70, 92)}%"],
           ["Gepubliceerde roosters" if nl else "Rosters published", D.num(r.randint(300, 900), 0), D.num(r.randint(320, 950), 0)],
           ["Ruilverzoeken" if nl else "Shift swaps", D.num(r.randint(800, 4000), 0), D.num(r.randint(900, 4500), 0)],
           ["Gem. doorlooptijd ruil (uur)" if nl else "Avg. swap time (h)", D.num(r.uniform(3, 9), 1), D.num(r.uniform(2, 7), 1)]]
    slides = [(f"Kwartaalreview Q{q} 2026 · {c['hubspot_name']}" if nl else f"Quarterly review Q{q} 2026 · {c['hubspot_name']}",
               bullets([f"{pname(c['csm'])} · Customer Success", d_nl(qe + dt.timedelta(days=r.randint(8, 25)))], S)),
              ("Gebruik" if nl else "Usage", [D.table(kpi, [90 * mm, 50 * mm, 50 * mm], right=(1, 2), font_size=11)]),
              ("Support", [D.table([["Ticket", "Prioriteit", "Status"]] + [[t["subject"], t["priority"], t["status"]] for t in tk[:6]]
                                   or [["-", "-", "-"]], [150 * mm, 40 * mm, 40 * mm], font_size=10)] +
               bullets([f"{len(tk)} tickets dit kwartaal" if nl else f"{len(tk)} tickets this quarter"], S)),
              ("Roadmap", bullets(["Budget- en bezettingsmodule (Q1 2027)", "Verbeterde weergave meerdere locaties",
                                   "Duitse vertaling verlofmodule", "Koppeling met nieuwe salarispakketten"], S)),
              ("Contract" if nl else "Contract", bullets([f"Plan: Tulpwerk {c['plan']}", f"Gebruikers: {D.num(users, 0)}",
                                                          f"Volgende verlenging: {d_nl(ren) if ren else '-'}",
                                                          f"CSM: {pname(c['csm'])}"], S)),
              ("Afspraken" if nl else "Agreements", bullets(["Training nieuwe planners in het volgende kwartaal",
                                                             "Evaluatie open-dienstenfunctie", "Volgende QBR over drie maanden"], S))]
    path = out(FOLDER, "Klanten", D.fname(c["hubspot_name"]), D.fname(f"QBR Q{q} 2026 - {c['hubspot_name']}.pdf"))
    slide_pdf(path, slides, f"QBR Q{q} 2026", pname(c["csm"]), qe)
    return idx(path, f"QBR Q{q}", code)


# ---------------------------------------------------------------- Offertes
def price_of(item, year, users=1):
    p = next(x for x in PRICES if x["item"] == item and int(x["year"]) == year)
    if item in ("Essentials", "Professional", "Enterprise"):
        col = "tier_1_250" if users <= 250 else "tier_251_1000" if users <= 1000 else "tier_1001_2500" if users <= 2500 else "tier_2501_plus"
        return money(p[col])
    return money(p["tier_1_250"])


def quote(name, code, version, d, plan, users, addons, disc, impl, lang, owner, final=False, term=36, interval="jaarlijks"):
    nl = lang == "nl"
    yr = d.year
    S = D.ST
    rows = [["Product", "Aantal" if nl else "Qty", "Prijs p/m" if nl else "Price p/m", "Korting" if nl else "Discount",
             "Per maand" if nl else "Per month", "Per jaar" if nl else "Per year"]]
    tot = Decimal(0)
    lp = price_of(plan, yr, users)
    net = (lp * (1 - Decimal(disc) / 100)).quantize(Decimal("0.01"))
    m = net * users
    rows.append([f"Tulpwerk {plan}", D.num(users, 0), eur(lp, lang), f"{disc}%" if disc else "-", eur(m, lang), eur(m * 12, lang)])
    tot += m
    for a in addons:
        ap = price_of(a, yr)
        q = users if a in ("Urenregistratie", "Verlofbeheer") else 1
        rows.append([a, D.num(q, 0), eur(ap, lang), "-", eur(ap * q, lang), eur(ap * q * 12, lang)])
        tot += ap * q
    rows.append(["Totaal abonnement" if nl else "Total subscription", "", "", "", eur(tot, lang), eur(tot * 12, lang)])
    story = [D.P(f"Offerte {name}" if nl else f"Quote {name}", "h1"),
             D.P(f"{'Datum' if nl else 'Date'}: {d_nl(d) if nl else d_en_long(d)} · {'Versie' if nl else 'Version'} {version}"
                 f" · {'Geldig tot' if nl else 'Valid until'} {d_nl(d + dt.timedelta(days=30)) if nl else d_en_long(d + dt.timedelta(days=30))}", "n"),
             Spacer(1, 4 * mm)]
    intro = (f"Dank voor de prettige gesprekken. Hierbij ontvangt u ons voorstel voor Tulpwerk {plan} voor "
             f"{D.num(users, 0)} gebruikers. Tulpwerk ondersteunt uw planners bij het maken en publiceren van roosters, "
             f"het ruilen van diensten en het verantwoorden van gewerkte uren, op kantoor en in de app." if nl else
             f"Thank you for the good conversations. Please find our proposal for Tulpwerk {plan} for {users:,} users.")
    story += [D.P(intro, "j"), D.P("Investering" if nl else "Investment", "h2"),
              D.table(rows, [52 * mm, 18 * mm, 24 * mm, 18 * mm, 28 * mm, 30 * mm], right=(1, 2, 3, 4, 5),
                      bold_rows=[len(rows) - 1], font_size=8.5),
              Spacer(1, 3 * mm),
              D.kv_table([("Implementatie (eenmalig)" if nl else "Implementation (one-off)", eur(impl, lang)),
                          ("Looptijd" if nl else "Term", f"{term} {'maanden' if nl else 'months'}"),
                          ("Facturatie" if nl else "Billing", interval),
                          ("Indexatie" if nl else "Indexation", "jaarlijks, CPI (max. 4%)" if nl else "annual, CPI (max 4%)"),
                          ("Voorwaarden" if nl else "Terms", "Abonnementsovereenkomst Tulpwerk versie 2025")],
                         [55 * mm, 110 * mm], font_size=8.5),
              D.P("Wat u krijgt" if nl else "What you get", "h2")]
    story += [D.P("•  " + t, "n") for t in (["Implementatie door een vaste consultant, inclusief inrichting cao-regels",
                                              "Training voor planners en teamleiders (2 sessies)",
                                              "Support op werkdagen, 99,7% beschikbaarheid",
                                              "Hosting in Nederland, ISO 27001"] if nl else
                                             ["Implementation by a dedicated consultant", "Training for planners",
                                              "Support on business days, 99.7% availability", "Hosting in the Netherlands, ISO 27001"])]
    story += [Spacer(1, 6 * mm), D.P(f"{'Met vriendelijke groet' if nl else 'Kind regards'},", "n"), D.P(pname(owner), "b"),
              D.P(PEOPLE[owner]["title_local"] + " · Tulpwerk · " + PEOPLE[owner]["email"], "s")]
    vname = {1: "v1", 2: "v2", 3: "v3"}[version]
    fn = R("qfn", name, version).choice([f"Offerte {name} {yr} {vname}.pdf", f"Offerte_{name.replace(' ', '_')}_{vname}.pdf",
                                         f"Tulpwerk offerte {name} ({vname}).pdf"])
    if final:
        fn = fn.replace(".pdf", " - definitief.pdf") if R("qfin", name).random() < 0.6 else fn.replace(vname, "FINAL")
    path = out(FOLDER, "Offertes", str(yr), D.fname(fn))
    D.build_pdf(path, story, title=f"Offerte {name}", author=pname(owner), creator="Google Docs",
                page_numbers=("Pagina {p}" if nl else "Page {p}"))
    return idx(path, f"quote v{version}" + (" final" if final else ""), code)


def offertes():
    paths = []
    for code in sorted(CUST):
        c = CUST[code]
        since = dd(c["customer_since"])
        of = next(x for x in CONTRACTS_BY[code] if x["kind"] == "initial")
        if not (dt.date(2026, 5, 1) <= since <= P1):
            continue
        signed = dd(of["signed"])
        items = [x.split(":") for x in of["items"].split("|")]
        plan, users = items[0][0], int(items[0][1])
        addons = [x[0] for x in items[1:]]
        disc = int(Decimal(of["discount_pct"]))
        impl = money(of["implementation"])
        lang = c["language"]
        interval = {"1": "maandelijks", "3": "per kwartaal", "12": "jaarlijks"}[str(c["billing_interval_months"])]
        n = 2 if disc else 1
        for v in range(1, n + 1):
            dd_ = signed - dt.timedelta(days=(n - v + 1) * R("qd", code, v).randint(6, 15))
            paths.append(quote(c["hubspot_name"], code, v, dd_, plan, users, addons, 0 if v == 1 and disc else disc,
                               impl, lang, c["account_owner"], final=(v == n), term=int(of["term"]), interval=interval))
    for p in PROSPECTS:
        r = R("prq", p["name"])
        d0 = dt.date(2026, r.randint(6, 10), r.randint(1, 26))
        users = int(p["users"])
        plan = "Enterprise" if users > 1400 else "Professional"
        for v in range(1, r.choice([2, 2, 3]) + 1):
            paths.append(quote(p["name"], None, v, d0 + dt.timedelta(days=12 * (v - 1)), plan, users,
                               ["Urenregistratie"] if r.random() < 0.6 else [], [0, 5, 8][v - 1] if v <= 3 else 8,
                               Decimal(min(25000, int((2500 + 6 * users) / 500 + 0.5) * 500)),
                               "nl" if p["country"] != "DE" else "en", p["owner"]))
    return paths


# ---------------------------------------------------------------- Financiën
def prijslijst(year):
    rows = [["Plan", "1-250", "251-1.000", "1.001-2.500", "2.501+"]]
    for plan in ("Essentials", "Professional", "Enterprise"):
        p = next(x for x in PRICES if x["item"] == plan and int(x["year"]) == year)
        rows.append([f"Tulpwerk {plan}"] + [eur(p[k]) for k in ("tier_1_250", "tier_251_1000", "tier_1001_2500", "tier_2501_plus")])
    add = [["Module", "Prijs"]]
    for a in ("Urenregistratie", "Verlofbeheer"):
        p = next(x for x in PRICES if x["item"] == a and int(x["year"]) == year)
        add.append([a, f"{eur(p['tier_1_250'])} per gebruiker per maand"])
    for a in ("Salariskoppeling", "Premium Support"):
        p = next(x for x in PRICES if x["item"] == a and int(x["year"]) == year)
        add.append([a, f"{eur(p['tier_1_250'])} per maand"])
    story = [D.P(f"Prijslijst Tulpwerk {year}", "h1"),
             D.P(f"Geldig vanaf 1 januari {year} voor nieuwe overeenkomsten. Prijzen per actieve gebruiker per maand, "
                 "exclusief btw. De staffel geldt voor het totale aantal gebruikers.", "j"),
             D.table(rows, [50 * mm, 28 * mm, 28 * mm, 28 * mm, 28 * mm], right=(1, 2, 3, 4), font_size=9),
             Spacer(1, 5 * mm), D.P("Aanvullende modules", "h2"), D.table(add, [60 * mm, 100 * mm], font_size=9),
             Spacer(1, 5 * mm), D.P("Implementatie", "h2"),
             D.P("Eenmalig, op offertebasis. Richtprijs: € 2.500 plus € 6 per gebruiker, maximaal € 25.000.", "j"),
             D.P("Kortingen", "h2"),
             D.P("Accountmanagers mogen tot 10% korting geven bij een looptijd van 24 maanden of meer. Hogere kortingen "
                 "alleen met akkoord van de VP Sales.", "j")]
    path = out(FOLDER, "Financiën", f"Prijslijst {year}.pdf")
    D.build_pdf(path, story, title=f"Prijslijst {year}", author="Lotte Mulder", creator="Google Docs")
    return idx(path, "price list")


def mrr_overzicht():
    months = [f"2026-{m:02d}" for m in range(1, 12)]
    by = defaultdict(dict)
    for m in MRR:
        if m["month"] in months:
            by[m["customer"]][m["month"]] = money(m["stripe_mrr"])
    rows = [["Klant", "Debiteur Exact", "Plan"] + [f"{MAAND[int(m[5:]) - 1][:3]} {m[:4]}" for m in months]]
    for code in sorted(by, key=lambda c: CUST[c]["exact_name"]):
        c = CUST[code]
        rows.append([c["exact_name"], int(c["exact_debtor_codes"].split("|")[0]), c["plan"]] +
                    [by[code].get(m) for m in months])
    tot = ["Totaal MRR", None, None] + [sum((by[c].get(m, Decimal(0)) for c in by), Decimal(0)) for m in months]
    rows.append(tot)
    arr = ["ARR (MRR x 12)", None, None] + [t * 12 for t in tot[3:]]
    rows.append(arr)
    mut = [["Maand", "Nieuw", "Uitbreiding", "Churn", "Opmerking"]]
    mut += [["juni", "Revalidatie Twente-Zuid", "", "", ""], ["juli", "Kleine Reus, Sportcentrum Hoograven", "Vechtstreek (in Stripe?)", "", "check Mehmet"],
            ["augustus", "Hotel Am Stadtpark Münster", "", "Brood & Zo", ""],
            ["september", "DC Moerdijk-Zuid, Brussels Care Network", "Brandsma", "Duinrand (opgezegd per 31-08)", ""],
            ["oktober", "Zorgcollectief IJsselland", "", "De Gouden Leeuw (failliet)", ""], ["november", "Kristal Schoonmaak", "", "", ""]]
    path = out(FOLDER, "Financiën", "MRR-overzicht 2026.xlsx")
    D.xlsx(path, [dict(name="MRR per klant", rows=rows, bold_rows=[0, len(rows) - 2, len(rows) - 1], freeze="D2",
                       num_fmt="#,##0.00"), dict(name="Mutaties", rows=mut)],
           creator="Ruben Janssen", when=dt.datetime(2026, 12, 3, 9, 40), date_fmt="DD-MM-YYYY")
    return idx(path, "MRR overview")


def indexatie_sheet():
    """Ruben's working list: anniversaries per month and the % to apply in Stripe. Built from the HubSpot contract dates
    and the MSA version; misses the customers whose anniversary was typed wrong, and knows nothing of Order Form
    exceptions (fixed price, cap)."""
    skip = {("C002", "2026-07-01"), ("C041", "2026-09-01"), ("C130", "2026-10-01"), ("C090", "2026-11-01")}
    rows = [["Indexatiedatum", "Klant", "Debiteur", "Versie AV", "Index", "Maand index", "% CBS", "Toe te passen",
             "Verwerkt in Stripe", "Opmerking"]]
    for s in sorted(IDX, key=lambda x: (x["anniversary"], CUST[x["customer"]]["hubspot_name"])):
        a = s["anniversary"]
        if not ("2026-01-01" <= a <= "2026-12-31") or (s["customer"], a) in skip:
            continue
        c = CUST[s["customer"]]
        if c["status"].startswith("churned") and a > c["status"][-10:]:
            continue
        ver = c["msa_version"]
        ser = "CPI" if s["index_series"] == "cpi" else "CAO-lonen"
        pct = Decimal(s["index_pct"])
        toe = min(pct, Decimal("4.0")) if ver == "2025" else pct
        note = ""
        if s["negotiated"] == "true":
            note = "nieuw OF, prijs uit orderformulier"
            toe = Decimal(0)
        if s["fixed_until"] and s["fixed_until"] > a and s["customer"] != "C100":
            note = "prijsvast (OF)"
            toe = Decimal(0)
        if s["customer"] == "C042":
            note = "geen indexatie (staffel)"
            toe = Decimal(0)
        done = "ja" if a <= "2026-11-01" else ""
        rows.append([dd(a), c["hubspot_name"], int(c["exact_debtor_codes"].split("|")[0]), {"2023": "2023.1"}.get(ver, ver),
                     ser, s["index_month"], float(pct) / 100, float(toe) / 100, done, note])
    ref = [["Maand", "CPI jaarmutatie %", "CAO-lonen jaarmutatie %"]] + \
          [[m, float(v["cpi_yoy_pct"]), float(v["cao_wages_yoy_pct"])] for m, v in sorted(INDICES.items()) if m >= "2025-01"]
    path = out(FOLDER, "Financiën", "Indexatie 2026.xlsx")
    D.xlsx(path, [dict(name="Indexaties 2026", rows=rows, formats={6: "0.0%", 7: "0.0%"}, autofilter=True),
                  dict(name="CBS-reeksen", rows=ref)], creator="Ruben Janssen", when=dt.datetime(2026, 10, 29, 16, 20),
           date_fmt="DD-MM-YYYY")
    return idx(path, "indexation sheet", note="missing C002, C041, C130, C090; no OF exceptions for C100, C140")


def renewals_tracker():
    rows = [["Klant", "CSM", "Verlengdatum (HubSpot)", "ARR", "Status", "Risico", "Notitie"]]
    for d in sorted([d for d in DEALS if d["pipeline"] == "Renewals" and d["customer"] and d["renewal_date"]
                     and "2026-07-01" <= d["renewal_date"] <= "2027-03-31"], key=lambda x: x["renewal_date"]):
        code = d["customer"]
        r = R("rt", d["id"])
        risk = "Laag"
        note = ""
        if code in ("C001",):
            risk, note = "Hoog", "Escalaties juni; verlengd 24 mnd"
        if code == "C080":
            risk, note = "Opgezegd", "Opzegging 12-06, laatste maand augustus"
        if code == "C043":
            risk, note = "Hoog", "Te late opzegging, klant betwist"
        if code in ("C063",):
            risk, note = "Hoog", "Ontevreden over support"
        if code in ("C091",):
            risk, note = "Middel", "Escalatie export toeslaguren"
        if code in ("C083", "C022"):
            risk, note = "Middel", "Open ticket hoog"
        if code == "C004":
            risk, note = "Middel", "Wil geen indexatie"
        rows.append([d["company"], pname(d["owner"]), dd(d["renewal_date"]) if code != "C091" else dt.date(2027, 3, 31),
                     money(d["amount"]), d["stage"], risk, note])
    path = out(FOLDER, "Customer Success", "Renewals H2 2026 - Q1 2027.xlsx")
    D.xlsx(path, [dict(name="Renewals", rows=rows, autofilter=True)], creator="Eva Meijer",
           when=dt.datetime(2026, 11, 27, 17, 5), date_fmt="DD-MM-YYYY")
    return idx(path, "renewals tracker")


def begroting():
    months = list(range(1, 13))
    rows = [["Post"] + [MAAND[m - 1][:3] for m in months] + ["Totaal"]]
    mrr0 = Decimal("560000")
    rev = [mrr0 * (1 + Decimal("0.012") * (m - 1)) for m in months]
    lines = [("Omzet abonnementen", rev), ("Omzet implementatie", [Decimal(18000)] * 12),
             ("Personeelskosten", [Decimal(-835000) - Decimal(4000) * m for m in months]),
             ("Huisvesting", [Decimal(-22180)] * 12), ("Hosting", [Decimal(-39000) - Decimal(500) * m for m in months]),
             ("Software", [Decimal(-13500)] * 12), ("Marketing", [Decimal(-42000)] * 12),
             ("Werving", [Decimal(-15000)] * 12), ("Overig", [Decimal(-18000)] * 12)]
    for name, vals in lines:
        rows.append([name] + [v.quantize(Decimal("1")) for v in vals] + [sum(vals).quantize(Decimal("1"))])
    res = ["Resultaat"] + [sum(l[1][i] for l in lines).quantize(Decimal("1")) for i in range(12)]
    res.append(sum(res[1:]))
    rows.append(res)
    kpi = [["KPI", "Doel 2026"], ["ARR eind 2026", 7900000], ["Netto revenue retention", "108%"],
           ["Bruto churn (ARR)", "< 6%"], ["Nieuwe klanten", 14], ["FTE eind 2026", 124]]
    path = out(FOLDER, "Financiën", "Begroting 2026 (v3 RvC).xlsx")
    D.xlsx(path, [dict(name="W&V 2026", rows=rows, bold_rows=[0, len(rows) - 1], num_fmt="#,##0"),
                  dict(name="KPI's", rows=kpi)], creator="Femke Visser", when=dt.datetime(2025, 12, 11, 14, 0))
    return idx(path, "budget 2026")


# ---------------------------------------------------------------- Bestuur, HR, Legal (restricted)
def board_deck(q):
    qe = dt.date(2026, 6, 30) if q == 2 else dt.date(2026, 9, 30)
    m = qe.strftime("%Y-%m")
    mrr = sum(money(x["contract_mrr"]) for x in MRR if x["month"] == m)
    pay = [p for p in PAYROLL if p["month"] <= m]
    S = D.styles(12)
    cash = Decimal("6847215") - Decimal(310000) * (qe.month)
    slides = [(f"Raad van Commissarissen · Q{q} 2026", bullets([f"Tulpwerk Software B.V. · {d_nl(qe + dt.timedelta(days=9))}",
                                                                "Vertrouwelijk"], S)),
              ("Kerncijfers", [D.table([["", f"Q{q} 2026"], ["ARR (contract)", eur(mrr * 12)], ["Klanten", "101" if q == 2 else "102"],
                                        ["Netto revenue retention", "104%" if q == 2 else "103%"],
                                        ["Kaspositie eind kwartaal", eur(cash)], ["Burn per maand", eur(Decimal(310000))],
                                        ["Runway", f"{int(cash / 310000)} maanden"], ["FTE", str(pay[-1]["headcount"])]],
                                       [100 * mm, 70 * mm], font_size=11)]),
              ("Commercieel", bullets(["Nieuwe klanten: Revalidatie Twente-Zuid, Kleine Reus, Sportcentrum Hoograven" if q == 2 else
                                       "Nieuwe klanten: Münster, DC Moerdijk-Zuid, Brussels Care Network",
                                       "Verlenging Eemhorst (grootste klant) in voorbereiding" if q == 2 else
                                       "Eemhorst verlengd voor 24 maanden",
                                       "Churn: Brood & Zo, Duinrand" if q == 3 else "Churn-risico: Duinrand (opgezegd)"], S)),
              ("Financiering", bullets(["Series B (2024): € 18 mln, Lowlands Growth Partners (lead)",
                                        "Geen nieuwe ronde nodig vóór 2028 bij huidige burn",
                                        "Aandeelhoudersoverzicht: zie cap table"], S)),
              ("Besluiten", bullets(["Goedkeuring begroting werving Q4", "Salarisronde 2027: voorstel in december",
                                     "Prijsverhoging lijstprijzen 2027: +4,5%"], S))]
    path = out(FOLDER, "Bestuur", f"RvC deck Q{q} 2026.pdf")
    slide_pdf(path, slides, f"RvC Q{q} 2026", "Sanne de Vries", qe)
    return idx(path, "board deck", note="restricted")


def cap_table():
    rows = [["Aandeelhouder", "Soort", "Aantal aandelen", "Percentage", "Geïnvesteerd (EUR)"],
            ["Sanne de Vries", "Gewoon", 3150000, 0.2625, 0],
            ["Joost Bakker", "Gewoon", 3150000, 0.2625, 0],
            ["Lowlands Growth Partners Fund II C.V.", "Preferent B", 2520000, 0.21, 12000000],
            ["Noordzee Ventures B.V.", "Preferent A", 1560000, 0.13, 4500000],
            ["Domstad Angels Coöperatie U.A.", "Preferent A", 420000, 0.035, 900000],
            ["Stichting Administratiekantoor Tulpwerk (ESOP)", "Certificaten", 1200000, 0.10, 0],
            ["Totaal", "", 12000000, 1.0, 17400000]]
    path = out(FOLDER, "Bestuur", "Cap table Tulpwerk 30-09-2026.xlsx")
    D.xlsx(path, [dict(name="Cap table", rows=rows, formats={3: "0.00%", 4: "#,##0"}, bold_rows=[0, len(rows) - 1])],
           creator="Femke Visser", when=dt.datetime(2026, 10, 2, 11, 0))
    return idx(path, "cap table", note="restricted")


def rvc_notulen(d, items):
    blocks = [("h1", f"Notulen vergadering Raad van Commissarissen {d_nl_long(d)}"),
              ("meta", "Vertrouwelijk · Tulpwerk Software B.V."),
              ("h2", "Aanwezig"), ("bullets", ["Sanne de Vries (CEO)", "Joost Bakker (CTO)", "Femke Visser (CFO, notulist)",
                                               "M. Hoogendoorn (voorzitter RvC)", "R. Achterberg (RvC, Lowlands)"]),
              ("h2", "Besproken"), ("numbers", items),
              ("h2", "Volgende vergadering"), ("p", "Donderdag " + d_nl(d + dt.timedelta(days=91)))]
    path = out(FOLDER, "Bestuur", D.fname(f"Notulen RvC {d_nl(d)}.docx"))
    D.docx(path, blocks, title="Notulen RvC", author="Femke Visser", when=when(d + dt.timedelta(days=2)))
    return idx(path, "board minutes", note="restricted")


def hr_files():
    staff = [p for p in PEOPLE.values()]
    rows = [["Naam", "Functie", "Schaal", "Bruto maandsalaris", "FTE", "Variabel", "In dienst sinds"]]
    for p in sorted(staff, key=lambda x: x["name"]):
        r = R("sal", p["id"])
        base = {"tw01": 11500, "tw02": 11500, "tw03": 10200, "tw05": 9400, "tw07": 8200, "tw14": 7400, "tw04": 6900,
                "tw13": 6600, "tw10": 8100, "tw15": 8000, "tw11": 7900, "tw09": 7000, "tw06": 6200}.get(p["id"],
                                                                                                 r.randint(4100, 5600))
        rows.append([p["name"], p["title_local"], r.choice(["F", "G", "H", "I"]), base, r.choice([1.0, 1.0, 0.9, 0.8]),
                     "OTE 20%" if p["id"] in ("tw06", "tx02", "tx03", "tx08", "tw05") else "",
                     dd(p.get("since") or f"20{R('ys', p['id']).randint(17, 23)}-0{R('ms', p['id']).randint(1, 9)}-01")])
    path = out(FOLDER, "HR", "Salarisoverzicht oktober 2026 (vertrouwelijk).xlsx")
    D.xlsx(path, [dict(name="Salarissen", rows=rows, num_fmt="#,##0")], creator="Anouk Dekker",
           when=dt.datetime(2026, 10, 20, 15, 0), date_fmt="DD-MM-YYYY")
    rows2 = [["Groep", "FTE", "Huidige loonsom p/j", "Voorstel %", "Extra loonkosten incl. werkgeverslasten"],
             ["Engineering", 61, 4026000, 0.042, 219000], ["Customer Success & Support", 21, 1159200, 0.035, 52700],
             ["Sales & Marketing", 19, 1254000, 0.036, 58400], ["Finance, Legal, HR", 8, 576000, 0.035, 26100],
             ["Management", 3, 410400, 0.03, 15900], ["Product", 8, 638400, 0.038, 39900],
             ["Totaal", 120, 8064000, 0.038, 412000]]
    p2 = out(FOLDER, "HR", "Salarisverhogingen 2027 voorstel.xlsx")
    D.xlsx(p2, [dict(name="Voorstel 2027", rows=rows2, formats={3: "0.0%", 2: "#,##0", 4: "#,##0"}, bold_rows=[0, 7])],
           creator="Anouk Dekker", when=dt.datetime(2026, 10, 22, 16, 30))
    return [idx(path, "salaries", note="restricted HR"), idx(p2, "salary proposal", note="restricted HR")]


def legal_templates():
    arts, annex = T.sa_nl("2025")
    blocks = [("h1", "Abonnementsovereenkomst Tulpwerk - versie 2025 (model)"),
              ("meta", "Model, vastgesteld door Milan van Dijk op 03-02-2025 na review door Kroon Legal Advocaten")]
    for i, (t, cl) in enumerate(arts, 1):
        blocks.append(("h3", f"Artikel {i}. {t}"))
        for j, x in enumerate(cl, 1):
            blocks.append(("p", f"{i}.{j} {x}"))
    p1 = out(FOLDER, "Legal", "Modelcontracten", "Abonnementsovereenkomst Tulpwerk v2025 (model).docx")
    D.docx(p1, blocks, title="Abonnementsovereenkomst v2025", author="Milan van Dijk", when=dt.datetime(2025, 2, 3, 11, 0))
    arts, annexes = T.dpa_nl()
    blocks = [("h1", "Verwerkersovereenkomst Tulpwerk (model 2025)"), ("meta", "Model, versie 2025-02")]
    for i, (t, cl) in enumerate(arts, 1):
        blocks.append(("h3", f"Artikel {i}. {t}"))
        for j, x in enumerate(cl, 1):
            blocks.append(("p", f"{i}.{j} {x}"))
    for t, rows in annexes:
        blocks += [("h2", t), ("table", rows[0], rows[1:])]
    p2 = out(FOLDER, "Legal", "Modelcontracten", "Verwerkersovereenkomst model 2025.docx")
    D.docx(p2, blocks, title="Verwerkersovereenkomst model", author="Milan van Dijk", when=dt.datetime(2025, 2, 3, 11, 30))
    return [idx(p1, "contract template"), idx(p2, "DPA template")]


QBR_ACCOUNTS = ["C001", "C003", "C005", "C006", "C040", "C041", "C060", "C090", "C091", "C092", "C117", "C024"]


def run():
    INDEX.clear()
    paths = []
    for code in sorted(CUST):
        since = dd(CUST[code]["customer_since"])
        if dt.date(2026, 5, 1) <= since <= P1:
            paths += [impl_plan(code), kickoff_notes(code)]
    for code in QBR_ACCOUNTS:
        for q in (2, 3):
            if code == "C024" and q == 2:
                continue
            if code == "C024":
                continue
            paths.append(qbr(code, q))
    paths += offertes()
    paths += [prijslijst(2025), prijslijst(2026), mrr_overzicht(), indexatie_sheet(), renewals_tracker(), begroting()]
    paths += [board_deck(2), board_deck(3), cap_table(),
              rvc_notulen(dt.date(2026, 7, 9), ["Kwartaalcijfers Q2 en kaspositie", "Verlenging Eemhorst: risico en "
                                                "aanpak", "Werving engineering manager data", "Rondvraag"]),
              rvc_notulen(dt.date(2026, 10, 8), ["Kwartaalcijfers Q3", "Faillissement klant De Gouden Leeuw (beperkte "
                                                 "impact)", "Voorstel prijsverhoging lijstprijzen 2027", "Salarisronde "
                                                 "2027: kader 3,5-4%", "Rondvraag"])]
    paths += hr_files() + legal_templates()
    return paths
