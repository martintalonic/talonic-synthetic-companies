"""HubSpot exports (CSV with HubSpot's column names): companies, contacts, deals, line items, tickets, activities."""
import datetime as dt
from decimal import Decimal

from .base import (D, CUST, CONTACTS, DEALS, LINE_ITEMS, TICKETS, PROSPECTS, PEOPLE, CONTRACTS_BY, MRR, R, dd,
                   money, out, pname, nick, P0, P1)

FOLDER = "CRM - HubSpot"
STAMP = "2026-12-07"
INDUSTRY = {"zorg": "Hospital & Health Care", "kinderopvang": "Education Management", "retail": "Retail",
            "logistiek": "Logistics and Supply Chain", "horeca": "Hospitality", "facilitair": "Facilities Services",
            "cultuur": "Entertainment"}
COUNTRY = {"NL": "Netherlands", "BE": "Belgium", "DE": "Germany", "AT": "Austria"}


def hs_dt(d, rk):
    """HubSpot export datetime: 2026-06-12 09:14"""
    if not d:
        return ""
    r = R("hsdt", rk)
    return f"{d.isoformat()} {r.randint(8, 17):02d}:{r.randint(0, 59):02d}"


def phone(rk, cc):
    r = R("phone", rk)
    if cc == "NL":
        return r.choice([f"+31 6 {r.randint(10000000, 99999999)}", f"+31 {r.choice(['30', '20', '10', '33', '88', '85'])} {r.randint(100, 999)} {r.randint(1000, 9999)}"])
    if cc == "BE":
        return f"+32 {r.choice(['3', '9', '2', '50'])} {r.randint(100, 999)} {r.randint(10, 99)} {r.randint(10, 99)}"
    if cc == "DE":
        return f"+49 {r.choice(['228', '251', '203', '241', '421', '221'])} {r.randint(100000, 9999999)}"
    return f"+43 {r.choice(['7612', '512', '732'])} {r.randint(10000, 999999)}"


def contact_id(c):
    return str(100000 + int(D.h("contact", c["id"], n=8), 16) % 89000000)


def last_activity(code):
    r = R("lastact", code)
    return P1 - dt.timedelta(days=r.randint(0, 40))


def companies():
    rows = [["Record ID", "Company name", "Company Domain Name", "Industry", "Number of Employees", "City",
             "Country/Region", "Phone Number", "Company owner", "Customer success manager", "Lifecycle Stage",
             "Create Date", "Last Activity Date", "Plan", "Number of users", "ARR", "Contract end date",
             "Stripe customer ID", "Klantnummer Exact"]]
    for code, c in sorted(CUST.items(), key=lambda x: x[1]["hubspot_company_id"]):
        r = R("hsco", code)
        status = c["status"]
        churned = not status.startswith("active")
        # contract end date as CS typed it (term end before the next renewal)
        con = [x for x in CONTRACTS_BY[code] if x["kind"] in ("initial", "renewal")]
        renew = [dd(d["renewal_date"]) for d in DEALS if d["customer"] == code and d["pipeline"] == "Renewals"
                 and d["renewal_date"]]
        future = sorted(x for x in renew if x > P1)
        ced = (future[0] - dt.timedelta(days=1)) if future else ""
        if code == "C091":
            ced = dt.date(2027, 3, 31)
        mrr = next((Decimal(m["stripe_mrr"]) for m in MRR if m["customer"] == code and m["month"] == "2026-11"),
                   Decimal(0))
        stripe_id = ""
        if r.random() < 0.55 or code in ("C060", "C001", "C080", "C003"):
            stripe_id = c["stripe_customer_ids"].split("|")[0]
        if code in ("C008", "C009"):
            stripe_id = ""
        exact_no = c["exact_debtor_codes"].split("|")[0] if r.random() < 0.3 else ""
        rows.append([c["hubspot_company_id"], c["hubspot_name"], c["domain"], INDUSTRY[c["industry"]],
                     c.get("employees") or int(int(c["users_now"]) * r.uniform(1.05, 1.35) / 10) * 10, c["city"],
                     COUNTRY[c["country"]], phone(code, c["country"]), pname(c["account_owner"]), pname(c["csm"]),
                     "Former customer" if churned else "Customer",
                     hs_dt(dd(c["customer_since"]) - dt.timedelta(days=r.randint(90, 260)), code + "cr"),
                     hs_dt(last_activity(code) if not churned else P0 - dt.timedelta(days=r.randint(1, 200)), code + "la"),
                     c["plan"], c["users_now"], f"{mrr * 12:.2f}" if not churned else "0",
                     ced.isoformat() if ced else "", stripe_id, exact_no])
    for p in PROSPECTS:
        r = R("hspr", p["name"])
        rows.append([p["hubspot_id"], p["name"], p["domain"], INDUSTRY[p["industry"]], int(p["users"]) + 40, p["city"],
                     COUNTRY[p["country"]], phone(p["name"], p["country"]), pname(p["owner"]), "",
                     "Opportunity", hs_dt(dt.date(2026, r.randint(4, 9), r.randint(1, 28)), p["name"]),
                     hs_dt(P1 - dt.timedelta(days=r.randint(0, 30)), p["name"] + "la"), "", "", "", "", "", ""])
    path = out(FOLDER, f"hubspot-crm-exports-all-companies-{STAMP}.csv")
    D.write_text(path, D.csv_text(rows, sep=",", lineterm="\n"), encoding="utf-8")
    return path


def contacts():
    rows = [["Record ID", "First Name", "Last Name", "Email", "Phone Number", "Job Title", "Associated Company",
             "Associated Company IDs", "Contact owner", "Lifecycle Stage", "Preferred language", "Create Date",
             "Last Activity Date"]]
    for code in sorted(CUST):
        c = CUST[code]
        for p in CONTACTS[code]:
            r = R("hsct", p["id"])
            rows.append([contact_id(p), p["first_name"], p["last_name"], p["email"],
                         phone(p["id"], c["country"]) if r.random() < 0.8 else "", p["title"], c["hubspot_name"],
                         c["hubspot_company_id"], pname(c["csm"] if p["role"] != "sig" else c["account_owner"]),
                         "Customer" if c["status"].startswith("active") else "Other",
                         {"nl": "Dutch", "en": "English"}[p["language"]] if c["country"] != "DE" else "German",
                         hs_dt(dd(c["customer_since"]) - dt.timedelta(days=r.randint(30, 200)), p["id"]),
                         hs_dt(last_activity(code) - dt.timedelta(days=r.randint(0, 60)), p["id"] + "la")])
    path = out(FOLDER, f"hubspot-crm-exports-all-contacts-{STAMP}.csv")
    D.write_text(path, D.csv_text(rows, sep=",", lineterm="\n"), encoding="utf-8")
    return path


def forecast(stage):
    if stage.startswith("Closed won"):
        return "Closed won"
    if stage.startswith("Closed lost"):
        return "Not forecasted"
    if stage in ("Contract verstuurd", "Verlengingsofferte verstuurd", "Onderhandeling", "In gesprek"):
        return "Commit"
    return "Pipeline"


def deals():
    rows = [["Record ID", "Deal Name", "Pipeline", "Deal Stage", "Amount", "Close Date", "Create Date", "Deal owner",
             "Deal Type", "Associated Company", "Associated Company IDs", "Contract start date",
             "Contract term (months)", "Renewal date", "Closed Lost Reason", "Forecast category",
             "Last Activity Date"]]
    for d in DEALS:
        rows.append([d["id"], d["name"], d["pipeline"], d["stage"], d["amount"], d["close_date"],
                     hs_dt(dd(d["created"]), d["id"]), pname(d["owner"]), d["deal_type"], d["company"],
                     d["company_id"], d["contract_start"], d["term_months"], d["renewal_date"],
                     d["closed_lost_reason"], forecast(d["stage"]),
                     hs_dt(min(dd(d["close_date"]), P1) if d["close_date"] else None, d["id"] + "la")])
    path = out(FOLDER, f"hubspot-crm-exports-all-deals-{STAMP}.csv")
    D.write_text(path, D.csv_text(rows, sep=",", lineterm="\n"), encoding="utf-8")
    return path


def line_items():
    rows = [["Record ID", "Name", "SKU", "Quantity", "Unit price", "Discount Percentage", "Amount", "Term",
             "Billing frequency", "Associated Deal IDs", "Create Date"]]
    for li in LINE_ITEMS:
        rows.append([li["id"], li["name"], li["sku"], li["qty"], li["unit_price"],
                     li["discount_pct"] if li["discount_pct"] not in ("0", "0.00") else "", li["amount"],
                     f"P{li['term']}M" if li["term"] else "", li["frequency"], li["deal"],
                     hs_dt(dd(li["created"]), li["id"])])
    path = out(FOLDER, f"hubspot-crm-exports-all-line-items-{STAMP}.csv")
    D.write_text(path, D.csv_text(rows, sep=",", lineterm="\n"), encoding="utf-8")
    return path


def tickets():
    rows = [["Ticket ID", "Ticket name", "Pipeline", "Ticket status", "Priority", "Category", "Create date",
             "Close date", "Associated Company", "Associated Company IDs", "Ticket owner", "Source"]]
    for t in TICKETS:
        r = R("tk", t["id"])
        status = {"Open": r.choice(["Nieuw", "Wacht op klant", "In behandeling"]) if t["priority"] in ("Laag", "Normaal")
                  else "In behandeling", "Gesloten": "Gesloten"}[t["status"]]
        if t["status"] == "Open" and t["priority"] in ("Hoog", "Urgent"):
            status = "Geëscaleerd" if t["priority"] == "Urgent" or r.random() < 0.5 else "In behandeling"
        rows.append([t["id"], t["subject"], "Support", status, t["priority"], t["category"],
                     hs_dt(dd(t["created"]), t["id"]), hs_dt(dd(t["closed"]), t["id"] + "c") if t["closed"] else "",
                     t["company"], t["company_id"], pname(t["owner"]),
                     r.choice(["Email", "Chat", "Email", "Phone", "Form"])])
    path = out(FOLDER, f"hubspot-crm-exports-all-tickets-{STAMP}.csv")
    D.write_text(path, D.csv_text(rows, sep=",", lineterm="\n"), encoding="utf-8")
    return path


ROUTINE = [
    ("Call", "Check-in {nick}", "Korte check-in: planning loopt, vraag over toeslagregels doorgezet naar support.", "Connected"),
    ("Meeting", "Maandelijkse sync {nick}", "Roosterproces besproken, adoptie app {pct}% van actieve gebruikers.", "Completed"),
    ("Note", "Notitie {nick}", "Contactpersoon applicatiebeheer gewijzigd, nieuwe beheerder toegevoegd in Tulpwerk.", ""),
    ("Email", "Re: training nieuwe planners", "Trainingsdata voor nieuwe planners gedeeld, opname webinar meegestuurd.", ""),
    ("Task", "Follow-up {nick}: gebruikersaantallen", "Aantal actieve gebruikers controleren voor de jaarlijkse herberekening.", ""),
    ("Call", "Adoptie {nick}", "Gebeld met teamleider planning, wil extra sessie voor locatiemanagers.", "Left voicemail"),
    ("Meeting", "QBR {nick}", "Kwartaalreview: gebruik, tickets, roadmap. Geen bijzonderheden.", "Completed"),
    ("Note", "Notitie {nick}", "Klant vraagt naar koppeling met nieuw salarispakket per 2027.", ""),
]
ROUTINE_EN = [
    ("Call", "Check-in {nick}", "Short check-in; question about overtime rules passed to support.", "Connected"),
    ("Meeting", "Monthly sync {nick}", "Rostering process reviewed, app adoption {pct}% of active users.", "Completed"),
    ("Note", "Note {nick}", "New application admin added; previous one left the company.", ""),
    ("Meeting", "QBR {nick}", "Quarterly review: usage, tickets, roadmap. Nothing special.", "Completed"),
]
KEY_ACTS = [
    ("C001", "2026-06-05", "tw08", "Call", "Escalatie Eemhorst - roosters", "Roosters niet gepubliceerd na wijziging cao-regels. Support (Sem) ingeschakeld, dagelijkse update toegezegd.", "Connected"),
    ("C001", "2026-07-01", "tw08", "Email", "Re: Tulpwerk - zo kan het niet langer", "Mail van bestuurder: overweegt alternatieven. Met Eva besproken.", ""),
    ("C001", "2026-07-03", "tw08", "Note", "Eemhorst - opzeggingsrisico", "Abonnement in Stripe op 'cancel at period end' gezet tot duidelijkheid over verlenging.", ""),
    ("C001", "2026-08-20", "tw07", "Meeting", "Verlengingsgesprek Eemhorst", "Verlenging 24 maanden besproken, 5% korting, 1.900 gebruikers. Orderformulier volgt via DocuSign.", "Completed"),
    ("C001", "2026-08-28", "tw08", "Note", "Eemhorst verlengd", "Orderformulier getekend 27-08. Deal op closed won.", ""),
    ("C080", "2026-06-12", "tx05", "Email", "Opzegging Tulpwerk per 31-08-2026", "Opzegging ontvangen van Duinrand per einde contract. Exit-gesprek ingepland.", ""),
    ("C080", "2026-06-16", "tx05", "Call", "Exit-gesprek Duinrand", "Reden: overstap naar roostermodule van hun nieuwe HR-pakket. Data-export gevraagd voor eind augustus.", "Connected"),
    ("C003", "2026-07-09", "tx04", "Meeting", "Uitbreiding Vechtstreek", "Uitbreiding naar 1.250 gebruikers + Urenregistratie per 1 augustus besproken.", "Completed"),
    ("C043", "2026-08-21", "tx04", "Note", "Verbeek zegt op", "Opzegging per mail ontvangen 20-08. Deal op closed lost.", ""),
    ("C043", "2026-09-02", "tx04", "Meeting", "Gesprek Verbeek over opzegging", "Klant blijft bij opzegging; Milan houdt vast aan verlenging. Escalatie naar Lotte.", "Completed"),
    ("C101", "2026-06-23", "tw05", "Call", "Polderpop - storing 9 juni", "Compensatie besproken: twee maanden gratis (juli en augustus).", "Connected"),
    ("C044", "2026-09-08", "tx03", "Meeting", "Uitbreiding Brandsma", "Nieuwe vestigingen Drachten en Heerenveen: +120 gebruikers per half september.", "Completed"),
    ("C004", "2026-09-10", "tw08", "Meeting", "Verlengingsgesprek Het Baken", "Verlenging per 1 oktober besproken. Klant vroeg om indexatie te laten vervallen.", "Completed"),
    ("C091", "2026-11-19", "tw08", "Meeting", "QBR Wachtpost", "Escalatie export toeslaguren besproken. Verlenging komt eraan.", "Completed"),
    ("C062", "2026-08-12", "tw06", "Meeting", "Onderhandeling DC Moerdijk-Zuid", "8% korting akkoord bij 24 maanden. Implementatie € 12.000.", "Completed"),
    ("C030", "2026-06-10", "tx03", "Meeting", "Kleine Reus - laatste ronde", "12% korting voor 36 maanden afgesproken, Lotte akkoord.", "Completed"),
    ("C063", "2026-11-04", "tx04", "Call", "Venlo Fulfilment - ontevreden", "Klant klaagt over responstijden support, kijkt naar alternatieven voor februari.", "Connected"),
    ("C081", "2026-10-09", "tx05", "Note", "De Gouden Leeuw failliet", "Bericht curator ontvangen; account op inactief.", ""),
    ("C060", "2026-09-18", "tx04", "Note", "Waalhaven dubbele facturen", "Klant meldt dubbele incasso's Q2 en Q3. Doorgezet naar finance.", ""),
]


def activities():
    rows = [["Activity ID", "Activity type", "Activity date", "Assigned to", "Subject", "Body preview", "Outcome",
             "Associated Company", "Associated Company IDs", "Associated Deal IDs"]]
    acts = []
    for code, ds, owner, typ, subj, body, outc in KEY_ACTS:
        acts.append((dd(ds), code, owner, typ, subj, body, outc))
    for code, c in sorted(CUST.items()):
        if not c["status"].startswith("active") and code not in ("C080", "C081", "C045"):
            continue
        r = R("acts", code)
        n = r.randint(6, 18) if int(c["users_now"]) > 600 else r.randint(3, 10)
        pool = ROUTINE if c["language"] == "nl" else ROUTINE_EN
        for i in range(n):
            d = P0 + dt.timedelta(days=r.randint(0, 182))
            if d < dd(c["customer_since"]) or (code == "C045" and d > dt.date(2026, 7, 31)):
                continue
            typ, subj, body, outc = r.choice(pool)
            acts.append((d, code, c["csm"] if r.random() < 0.8 else c["account_owner"], typ,
                         subj.format(nick=c["hubspot_name"]), body.format(pct=r.randint(62, 94)), outc))
    for d in DEALS:
        if d["customer"] and d["pipeline"] == "Renewals" and P0 <= dd(d["created"]) <= P1:
            acts.append((dd(d["created"]), d["customer"], d["owner"], "Task",
                         f"Verlenging voorbereiden: {d['company']}", "Automatisch aangemaakt door workflow 'Renewal 120 dagen'.", ""))
    acts.sort(key=lambda a: (a[0], a[1], a[4]))
    deal_by = {}
    for d in DEALS:
        if d["customer"]:
            deal_by.setdefault(d["customer"], []).append(d)
    for i, (d, code, owner, typ, subj, body, outc) in enumerate(acts):
        c = CUST[code]
        rel = [x["id"] for x in deal_by.get(code, []) if x["pipeline"] != "New Business"
               and dd(x["created"]) <= d <= dd(x["close_date"]) + dt.timedelta(days=10)]
        rows.append([str(60000000000 + int(D.h("act", i, code, d, n=8), 16) % 9000000000), typ,
                     hs_dt(d, f"act{i}"), pname(owner), subj, body, outc, c["hubspot_name"], c["hubspot_company_id"],
                     ";".join(rel)])
    path = out(FOLDER, f"hubspot-crm-exports-all-activities-{STAMP}.csv")
    D.write_text(path, D.csv_text(rows, sep=",", lineterm="\n"), encoding="utf-8")
    return path


def run():
    return [companies(), contacts(), deals(), line_items(), tickets(), activities()]
