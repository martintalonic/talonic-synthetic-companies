"""lotte.mulder@tulpwerk.nl: new business, prospects, discount approvals, upsells, Polderpop, forecasts."""
import datetime as dt
import os
from decimal import Decimal

from .base import (D, CUST, CONTRACTS_BY, DEALS, PROSPECTS, R, dd, money, out, contact, cname, pname, first, d_nl,
                   eur, nick, signature_block, P0, P1, MAAND)
from .gmail import Thread, P_, FIN, lt
from . import drive

LOTTE = "tw05"


def sig(pid, lang="nl"):
    return signature_block(pid, lang)


def quote_files(name):
    """Quote PDFs written by drive.py for this account, sorted by version."""
    key = name.lower().replace(" ", "")[:10]
    fs = [x for x in drive.INDEX if x["kind"].startswith("quote")
          and key in os.path.basename(x["path"]).lower().replace(" ", "").replace("_", "")]
    return [x["path"] for x in sorted(fs, key=lambda x: x["kind"])]


def bd(d):
    while d.weekday() > 4:
        d += dt.timedelta(days=1)
    return d


def new_business():
    for code in sorted(CUST):
        c = CUST[code]
        since = dd(c["customer_since"])
        if not (dt.date(2026, 5, 1) <= since <= P1):
            continue
        of = next(x for x in CONTRACTS_BY[code] if x["kind"] == "initial")
        signed = dd(of["signed"])
        ae = c["account_owner"]
        nl = c["language"] == "nl"
        s_ = contact(code, "sig")
        to = (cname(s_), s_["email"])
        qs = quote_files(c["hubspot_name"])
        r = R("nb", code)
        th = Thread(f"Offerte Tulpwerk - {c['hubspot_name']}" if nl else f"Tulpwerk proposal - {c['hubspot_name']}",
                    lang="nl" if nl else "en", kind="offerte", ref=code)
        d1 = bd(signed - dt.timedelta(days=r.randint(18, 30)))
        th.add(P_(ae), [to], lt(d1, 16, r.randint(0, 59)),
               (f"Beste {s_['first_name']},\n\nDank voor het prettige gesprek van vorige week. Zoals beloofd stuur ik je "
                f"hierbij ons voorstel voor Tulpwerk {of['plan']} voor {D.num(int(of['users']), 0)} gebruikers, inclusief "
                f"implementatie en training.\n\nIk hoor graag wat je ervan vindt; volgende week bel ik even.\n\n"
                f"Met vriendelijke groet,\n\n" if nl else
                f"Dear {s_['first_name']},\n\nThank you for the good conversation last week. As promised, please find our "
                f"proposal for Tulpwerk {of['plan']} for {int(of['users']):,} users, including implementation and training."
                f"\n\nLooking forward to your feedback.\n\nKind regards,\n\n") + sig(ae, c["language"]),
               cc=[P_(LOTTE)], attach=[(os.path.basename(qs[0]), open(qs[0], "rb").read(), "application/pdf")] if qs else ())
        d2 = bd(d1 + dt.timedelta(days=r.randint(3, 7)))
        th.add(to, [P_(ae)], lt(d2, 9, r.randint(0, 59)),
               (f"Hoi,\n\nDank voor de offerte. Functioneel zijn we enthousiast. Over de prijs moeten we nog praten, "
                f"zeker als we voor langere tijd tekenen. Kunnen we volgende week bellen?\n\nGroet,\n{s_['first_name']}" if nl else
                f"Hi,\n\nThanks for the proposal. We like the product; we need to discuss the price, especially for a "
                f"longer term. Can we talk next week?\n\nBest,\n{s_['first_name']}"), cc=[P_(LOTTE)])
        disc = int(Decimal(of["discount_pct"]))
        if disc:
            ap = Thread(f"Akkoord korting {c['hubspot_name']} ({disc}%)", kind="kortingsakkoord", ref=code,
                        fact="T04" if code == "C030" else "")
            d3 = bd(d2 + dt.timedelta(days=2))
            ap.add(P_(ae), [P_(LOTTE)], lt(d3, 11, r.randint(0, 59)),
                   f"Hoi Lotte,\n\n{c['hubspot_name']} wil {of['term']} maanden tekenen als we {disc}% korting geven op de "
                   f"abonnementsprijs. Dat komt neer op {eur(money(of['unit_price']))} per gebruiker per maand (lijstprijs "
                   f"{eur(money(of['list_price']))}). Implementatie {eur(money(of['implementation']))}. Akkoord?\n\nGroet,\n{first(ae)}")
            ap.add(P_(LOTTE), [P_(ae)], lt(d3, 13, r.randint(0, 59)),
                   (f"Akkoord, mits de looptijd {of['term']} maanden is. Zet het netjes als bijzondere bepaling in het "
                    f"orderformulier.\n\nLotte"))
        d4 = bd(signed - dt.timedelta(days=r.randint(1, 3)))
        th.add(P_(ae), [to], lt(d4, 15, r.randint(0, 59)),
               (f"Beste {s_['first_name']},\n\nZoals besproken: {of['plan']}, {D.num(int(of['users']), 0)} gebruikers, "
                f"looptijd {of['term']} maanden" + (f", {disc}% korting" if disc else "") + f", start {d_nl(dd(of['start']))}. "
                f"Je ontvangt zo de contractstukken via DocuSign ter ondertekening (abonnementsovereenkomst, "
                f"orderformulier en verwerkersovereenkomst).\n\nMet vriendelijke groet,\n\n" if nl else
                f"Dear {s_['first_name']},\n\nAs agreed: {of['plan']}, {int(of['users']):,} users, {of['term']} months"
                + (f", {disc}% discount" if disc else "") + f", start {dd(of['start']):%d %B %Y}. You will receive the "
                f"contract documents through DocuSign shortly.\n\nKind regards,\n\n") + sig(ae, c["language"]),
               cc=[P_(LOTTE)], attach=[(os.path.basename(qs[-1]), open(qs[-1], "rb").read(), "application/pdf")] if len(qs) > 1 else ())
        th.add(to, [P_(ae)], lt(signed, 17, r.randint(0, 59)),
               ("Getekend! Wij kijken uit naar de samenwerking.\n\n" + s_["first_name"]) if nl else
               ("Signed. Looking forward to working together.\n\n" + s_["first_name"]), cc=[P_(LOTTE)])


def prospects():
    for p in PROSPECTS:
        r = R("prosp", p["name"])
        qs = quote_files(p["name"])
        if not qs:
            continue
        nl = p["country"] != "DE"
        contact_name = r.choice(["Marjolein", "Arnoud", "Hester", "Ronald", "Femke", "Wim"]) + " " + r.choice(
            ["Dekkers", "van Os", "Hoogland", "Smeets", "Bakker", "Vos"]) if nl else r.choice(["Katrin", "Jörg", "Miriam"]) + " " + r.choice(["Hoffmann", "Wagner"])
        to = (contact_name, D.safe(contact_name.split()[0].lower()) + "@" + p["domain"])
        th = Thread(f"Voorstel Tulpwerk {p['name']}" if nl else f"Tulpwerk proposal {p['name']}", lang="nl" if nl else "en",
                    kind="offerte", ref=p["name"])
        d1 = dt.date(2026, 6, 1) + dt.timedelta(days=r.randint(20, 150))
        d1 = bd(d1)
        for k, q in enumerate(qs):
            dk = bd(d1 + dt.timedelta(days=12 * k))
            if dk > P1:
                break
            th.add(P_(p["owner"]), [to], lt(dk, 14, r.randint(0, 59)),
                   ((f"Beste {to[0].split()[0]},\n\n" + ("Hierbij ons voorstel, zoals besproken." if k == 0 else
                     "Hierbij de aangepaste versie met de besproken korting.") + "\n\nMet vriendelijke groet,\n\n") if nl else
                    (f"Dear {to[0].split()[0]},\n\n" + ("Please find our proposal attached." if k == 0 else
                     "Attached the revised version.") + "\n\nKind regards,\n\n")) + sig(p["owner"], "nl" if nl else "en"),
                   cc=[P_(LOTTE)], attach=[(os.path.basename(q), open(q, "rb").read(), "application/pdf")])
            if r.random() < 0.6:
                th.add(to, [P_(p["owner"])], lt(bd(dk + dt.timedelta(days=r.randint(2, 6))), 10, r.randint(0, 59)),
                       r.choice(["Dank, we bespreken het intern en komen erop terug.", "Ontvangen. Kunnen jullie nog iets "
                                 "doen aan de implementatiekosten?", "Dank je. De directie beslist eind van de maand."])
                       if nl else "Thanks, we will discuss internally.", cc=[P_(LOTTE)])


def upsells():
    for code in sorted(CUST):
        for x in CONTRACTS_BY[code]:
            if x["kind"] != "upsell" or not (P0 <= dd(x["signed"]) <= P1):
                continue
            c = CUST[code]
            nl = c["language"] == "nl"
            s_ = contact(code, "sig")
            owner = c["csm"] if code in ("C003",) else c["account_owner"]
            r = R("ups", code)
            th = Thread(f"Uitbreiding Tulpwerk {c['hubspot_name']}" if nl else f"Tulpwerk expansion {c['hubspot_name']}",
                        lang="nl" if nl else "en", kind="uitbreiding", ref=code, fact="T07" if code == "C003" else
                        ("T13" if code == "C044" else ""))
            sd = dd(x["signed"])
            items = ", ".join(i.split(":")[0] for i in x["items"].split("|"))
            th.add(P_(owner), [(cname(s_), s_["email"])], lt(bd(sd - dt.timedelta(days=4)), 11, r.randint(0, 59)),
                   (f"Beste {s_['first_name']},\n\nZoals besproken stuur ik je het orderformulier voor de uitbreiding naar "
                    f"{D.num(int(x['users']), 0)} gebruikers per {d_nl(dd(x['start']))} ({items}). De uitbreiding loopt gelijk "
                    f"met jullie huidige contract en wordt naar rato gefactureerd.\n\nMet vriendelijke groet,\n\n" if nl else
                    f"Dear {s_['first_name']},\n\nAs discussed, here is the order form for the expansion to {int(x['users']):,} "
                    f"users from {dd(x['start']):%d %B %Y}.\n\nKind regards,\n\n") + sig(owner, c["language"]),
                   cc=[P_(LOTTE)])
            th.add((cname(s_), s_["email"]), [P_(owner)], lt(sd, 15, r.randint(0, 59)),
                   "Getekend via DocuSign. Fijn dat het zo snel kan." if nl else "Signed through DocuSign.", cc=[P_(LOTTE)])
            if code == "C003":
                th.add(P_("tx04"), [FIN], lt(dt.date(2026, 7, 15), 9, 12),
                       "Hoi finance,\n\nVechtstreek heeft getekend voor de uitbreiding naar 1.250 gebruikers + "
                       "Urenregistratie per 1 augustus (orderformulier in DocuSign). Willen jullie dit in Stripe zetten?\n\n"
                       "Groet,\nMehmet", cc=[P_(LOTTE)], fwd=True, subject=f"Fwd: Uitbreiding Tulpwerk {c['hubspot_name']}",
                       fact="T07")


def polderpop():
    c = contact("C101", "sig")
    th = Thread("Compensatie storing 9 juni", kind="afspraak", ref="C101", fact="T22")
    th.add((cname(c), c["email"]), [P_(LOTTE)], lt(dt.date(2026, 6, 10), 8, 12),
           f"Lotte,\n\nDe storing van gisterochtend kwam op het slechtst denkbare moment: we waren 400 crewleden aan het "
           f"inroosteren voor de opbouw. Dit kost ons geld. Ik verwacht een voorstel.\n\n{c['first_name']}\nPolderpop Events")
    th.add(P_(LOTTE), [(cname(c), c["email"])], lt(dt.date(2026, 6, 10), 9, 40),
           f"Beste {c['first_name']},\n\nVolkomen terecht, en excuses namens ons allemaal. Ik bel je volgende week om het te "
           f"bespreken.\n\nMet vriendelijke groet,\n\n" + sig(LOTTE))
    th.add(P_(LOTTE), [(cname(c), c["email"])], lt(dt.date(2026, 6, 24), 10, 5),
           f"Beste {c['first_name']},\n\nDank voor het gesprek van gisteren. Zoals afgesproken rekenen wij als compensatie "
           f"voor de storing van 9 juni de maanden juli en augustus 2026 niet; je ziet dat terug op de facturen van die "
           f"maanden. Vanaf september loopt de facturatie weer normaal.\n\nNogmaals excuses voor het ongemak.\n\n"
           f"Met vriendelijke groet,\n\n" + sig(LOTTE), cc=[P_("tw06")])
    th.add((cname(c), c["email"]), [P_(LOTTE)], lt(dt.date(2026, 6, 24), 13, 20), "Dank je, Lotte. Zo kunnen we verder.\n\n" + c["first_name"])


def internal():
    for m in range(6, 12):
        d0 = bd(dt.date(2026, m, 1) + dt.timedelta(days=R("fc", m).randint(0, 3)))
        won = [d for d in DEALS if d["stage"] in ("Closed won", "Closed won - verlengd") and d["pipeline"] != "Renewals"
               and dd(d["close_date"]).month == m - 1 and dd(d["close_date"]).year == 2026] if m > 6 else []
        th = Thread(f"Forecast {MAAND[m - 1]} 2026", kind="intern")
        lines = "\n".join(f"- {d['name']}: {eur(money(d['amount']))}" for d in won) or "- (geen)"
        th.add(P_(LOTTE), [P_("tw01")], lt(d0, 8, 20),
               f"Hoi Sanne,\n\nForecast en stand van zaken:\n\nGewonnen vorige maand (new business en uitbreidingen):\n{lines}\n\n"
               f"Pipeline nieuwe klanten in Commit: zie HubSpot-dashboard 'Sales MT'. Grootste kansen: Retailgroep Vermeer "
               f"en Zorggroep Noorderbreedte.\n\nGroet,\nLotte", cc=[P_("tw03")])
    e = Thread("Eemhorst - verlenging", kind="intern", ref="C001", fact="T01")
    e.add(P_("tw07"), [P_(LOTTE)], lt(dt.date(2026, 8, 14), 16, 2),
          "Lotte,\n\nVoor het gesprek met Eemhorst op 20/8: mag ik 5% korting bieden op de geïndexeerde prijs bij 24 "
          "maanden, prijs vast? Ze dreigen weg te gaan na de storingen in juni. ACV is nu ruim 2 ton.\n\nEva", cc=[P_("tw08")])
    e.add(P_(LOTTE), [P_("tw07")], lt(dt.date(2026, 8, 14), 17, 40), "Akkoord met 5%, niet meer. Succes!\n\nLotte", cc=[P_("tw08")])
    e.add(P_("tw08"), [P_("tw07"), P_(LOTTE)], lt(dt.date(2026, 8, 28), 11, 2),
          "Getekend! Orderformulier is gisteren rondgekomen in DocuSign, deal staat op closed won.\n\nThijs")


def build():
    new_business()
    prospects()
    upsells()
    polderpop()
    internal()
