"""finance@tulpwerk.nl: supplier invoices, customer AP mail, reminders, the accountant, month-end close."""
import datetime as dt
import os
from decimal import Decimal

from reportlab.lib.units import mm
from reportlab.platypus import Spacer

from comun import iban, fmt_iban
from .base import (D, CUST, INV, CHARGES, PURCH, OPEN_ITEMS, BTW, EMP, R, dd, money, out, contact, cname, pname,
                   d_nl, d_nl_long, eur, nick, signature_block, P0, P1, MAAND)
from .gmail import Thread, P_, FIN, lt

SUPPLIER = {
    "40001": ("Nordwolk Cloud B.V.", "Keizersgracht 520", "1017 EK Amsterdam", "facturen@nordwolk.nl", "NORDWOLK"),
    "40002": ("Vastgoed Biltstraat C.V.", "Maliebaan 41", "3581 CD Utrecht", "administratie@vastgoedbiltstraat.nl", "VB"),
    "40003": ("Loonhuis Salarisadministratie B.V.", "Europalaan 12", "3526 KS Utrecht", "facturatie@loonhuis.nl", "LOONHUIS"),
    "40004": ("Van Houten & Brink Accountants", "Herculesplein 300", "3584 AA Utrecht", "debiteuren@vanhoutenbrink.nl", "VHB"),
    "40005": ("Kroon Legal Advocaten", "Nieuwegracht 6", "3512 LP Utrecht", "administratie@kroonlegal.nl", "KROON"),
    "40006": ("TalentBrug Recruitment B.V.", "Stationsplein 45", "3511 ED Utrecht", "finance@talentbrug.nl", "TALENTBRUG"),
    "40007": ("Koffie & Co Kantoorservice", "Atoomweg 50", "3542 AB Utrecht", "facturen@koffieenco.nl", "KOFFIE"),
    "40008": ("Schoonmaakdienst Domstad", "Vlampijpstraat 77", "3534 AR Utrecht", "info@schoonmaakdienstdomstad.nl", "DOMSTAD"),
}
SUP_PEOPLE = {"40001": "Noortje Wessels", "40002": "Hans Vermeer", "40003": "Ilona de Klerk", "40004": "drs. P.A. Brink RB",
              "40005": "mr. S. Kroon", "40006": "Bart van Gils", "40007": "Ellen Kok", "40008": "Ahmed Benali"}


def supplier_pdf(p):
    code = p["supplier"]
    name, street, city, email, short = SUPPLIER[code]
    r = R("supinv", p["id"])
    kvk_ = str(R("supkvk", code).randint(10000000, 99999999))
    d = [R("supvat", code).randint(0, 9) for _ in range(8)]
    while d[0] == 0 or sum(x * w for x, w in zip(d, range(9, 1, -1))) % 11 >= 10:
        d = [R("supvat", code, sum(d)).randint(0, 9) for _ in range(8)]
    vat = "NL" + "".join(map(str, d)) + str(sum(x * w for x, w in zip(d, range(9, 1, -1))) % 11) + "B01"
    acc = R("supacc", code)
    while True:
        dg = [acc.randint(0, 9) for _ in range(10)]
        if dg[0] and sum(x * w for x, w in zip(dg, range(10, 0, -1))) % 11 == 0:
            break
    ib = iban("NL", "HHBA" + "".join(map(str, dg)))
    date = dd(p["date"])
    net, vat_amt, tot = money(p["net"]), money(p["vat"]), money(p["total"])
    S = D.styles(9, "Helvetica" if code not in ("40004", "40005") else "Times")
    story = [D.P(name, "h1", S=S), D.P(f"{street} · {city} · KvK {kvk_} · btw {vat}", "s", S=S), Spacer(1, 8 * mm),
             D.P(f"{EMP['legal_name']}\nt.a.v. crediteurenadministratie\n{EMP['address']}\n{EMP['postcode']} {EMP['city']}", "n", S=S),
             Spacer(1, 8 * mm), D.P("FACTUUR" if code not in ("40004", "40005") else "Declaratie", "h2", S=S),
             D.kv_table([("Factuurnummer", p["invoice_no"]), ("Factuurdatum", d_nl(date)),
                         ("Vervaldatum", d_nl(dd(p["due"])) if p["due"] != p["date"] else "automatische incasso"),
                         ("Uw referentie", r.choice(["", "Tulpwerk", "R. Janssen", "PO 2026-" + str(r.randint(10, 99))]))],
                        [40 * mm, 80 * mm], font_size=9),
             Spacer(1, 5 * mm),
             D.table([["Omschrijving", "Bedrag"], [p["description"], eur(net)], ["", ""],
                      ["Subtotaal", eur(net)], ["Btw 21%", eur(vat_amt)], ["Totaal", eur(tot)]],
                     [130 * mm, 35 * mm], right=(1,), bold_rows=[5], font_size=9),
             Spacer(1, 6 * mm),
             D.P(f"Wij verzoeken u het totaalbedrag binnen de betalingstermijn over te maken op {fmt_iban(ib)} "
                 f"t.n.v. {name} onder vermelding van het factuurnummer." if p["due"] != p["date"] else
                 f"Het bedrag wordt rond de vervaldatum automatisch afgeschreven van uw rekening.", "n", S=S)]
    if code == "40001":
        story.insert(-2, D.table([["Specificatie", "Eenheden", "Bedrag"],
                                  ["Compute productie (vCPU-uren)", D.num(r.randint(52000, 61000), 0), eur(net * Decimal("0.58"))],
                                  ["Managed PostgreSQL (2 clusters)", "2", eur(net * Decimal("0.22"))],
                                  ["Object storage en back-ups (TB)", D.num(r.randint(38, 55), 0), eur(net * Decimal("0.11"))],
                                  ["Testomgevingen en dataverkeer", "", eur(net - (net * Decimal("0.58")).quantize(Decimal("0.01"))
                                                                              - (net * Decimal("0.22")).quantize(Decimal("0.01"))
                                                                              - (net * Decimal("0.11")).quantize(Decimal("0.01")))]],
                                 [100 * mm, 30 * mm, 35 * mm], right=(1, 2), font_size=8))
    return D.pdf_bytes(story, title=f"Factuur {p['invoice_no']}", author=name, creator=name)


def supplier_mails():
    for p in PURCH:
        if p["supplier"] not in SUPPLIER:
            continue
        d = dd(p["date"])
        if not (P0 <= d <= P1):
            continue
        name, street, city, email, short = SUPPLIER[p["supplier"]]
        r = R("supmail", p["id"])
        who = SUP_PEOPLE[p["supplier"]]
        fn = {"40001": f"NWC_factuur_{p['invoice_no']}.pdf", "40002": f"Huurfactuur {d:%m-%Y} Biltstraat 140.pdf",
              "40003": f"Factuur {p['invoice_no']} Loonhuis.pdf", "40004": f"Declaratie {p['invoice_no']}.pdf",
              "40005": f"Declaratie Kroon Legal {p['invoice_no']}.pdf", "40006": f"Factuur_TalentBrug_{p['invoice_no']}.pdf",
              "40007": f"factuur {p['invoice_no']}.pdf", "40008": f"Factuur {MAAND[d.month - 1]}.pdf"}[p["supplier"]]
        subj = {"40001": f"Factuur {p['invoice_no']} - Nordwolk Cloud", "40002": f"Huurfactuur {MAAND[d.month - 1]} {d.year}",
                "40003": f"Factuur salarisverwerking {MAAND[d.month - 1]}", "40004": f"Declaratie {p['invoice_no']}",
                "40005": f"Declaratie {p['invoice_no']}", "40006": f"Factuur {p['invoice_no']} - plaatsing",
                "40007": "Factuur", "40008": f"factuur {MAAND[d.month - 1]}"}[p["supplier"]]
        body = (f"Geachte heer/mevrouw,\n\nIn de bijlage vindt u onze factuur {p['invoice_no']} van {d_nl(d)} voor een "
                f"bedrag van {eur(money(p['total']))}.\n\nMet vriendelijke groet,\n\n{who}\n{name}\n{street}, {city}")
        if p["supplier"] in ("40007", "40008"):
            body = f"Goedemiddag,\n\nBijgaand de factuur van {MAAND[d.month - 1]}.\n\nGroet,\n{who}"
        th = Thread(subj, kind="factuur_leverancier", ref=p["supplier"])
        th.add((name if p["supplier"] != "40008" else who, email), [FIN], lt(d, r.randint(6, 18), r.randint(0, 59)), body,
               attach=[(fn, supplier_pdf(p), "application/pdf")])


def customer_finance_addr(code):
    c = contact(code, "fin")
    return (cname(c) if "." in c["email"].split("@")[0] or c["email"].split("@")[0][0].islower() and
            c["email"].split("@")[0] not in ("facturen", "crediteuren", "finance", "administratie", "invoices",
                                             "accounting", "ap") else "", c["email"])


def reminders():
    """Payment reminders from finance@ for bank-transfer invoices paid late or still open."""
    for inv in INV:
        if inv["collection"] != "send_invoice":
            continue
        due = dd(inv["due"])
        paid = None
        if inv["status"] == "paid":
            paid = dd(inv["paid_at"])
        r1 = due + dt.timedelta(days=7)
        while r1.weekday() > 4:
            r1 += dt.timedelta(days=1)
        if not (P0 <= r1 <= P1) or (paid and paid <= r1):
            continue
        if inv["trap"] == "T27":
            pass
        code = inv["customer"]
        c = CUST[code]
        nl = c["language"] == "nl"
        to = customer_finance_addr(code)
        r = R("rem", inv["number"])
        subj = (f"Herinnering factuur {inv['number']}" if nl else f"Payment reminder invoice {inv['number']}")
        th = Thread(subj, lang="nl" if nl else "en", kind="herinnering", ref=code, fact=inv["trap"] or "")
        body = (f"Beste heer/mevrouw,\n\nVolgens onze administratie staat factuur {inv['number']} van "
                f"{d_nl(dd(inv['created']))} ad {eur(money(inv['total']))} nog open. De vervaldatum was {d_nl(due)}.\n\n"
                f"Wilt u het bedrag zo spoedig mogelijk overmaken? U kunt de factuur ook online betalen via de link in de "
                f"oorspronkelijke e-mail. Heeft u inmiddels betaald, dan kunt u deze herinnering als niet verzonden "
                f"beschouwen.\n\nMet vriendelijke groet,\n\nSophie Brouwer\nDebiteurenbeheer | Tulpwerk\n"
                f"finance@tulpwerk.nl | 030 760 42 10" if nl else
                f"Dear Sir or Madam,\n\nAccording to our records invoice {inv['number']} of {dd(inv['created']):%d %B %Y} "
                f"for {eur(money(inv['total']), 'en')} is still unpaid. It was due on {due:%d %B %Y}.\n\nCould you please "
                f"arrange payment? If you have already paid, please disregard this reminder.\n\nKind regards,\n\n"
                f"Sophie Brouwer\nAccounts Receivable | Tulpwerk\nfinance@tulpwerk.nl")
        th.add(FIN, [to], lt(r1, 9, r.randint(5, 50)), body)
        r2 = due + dt.timedelta(days=21)
        while r2.weekday() > 4:
            r2 += dt.timedelta(days=1)
        if (not paid or paid > r2) and r2 <= P1:
            if code == "C085":
                th.add(to, [FIN], lt(r1 + dt.timedelta(days=4), 14, 12),
                       "Goedemiddag,\n\nWe hebben uw herinnering ontvangen. Zoals aan uw collega gemeld betalen we na de "
                       "herfstvakantie, uiterlijk eind november.\n\nMet vriendelijke groet,\n\nAdministratie Hoge Veluwe Recreatie")
            th.add(FIN, [to], lt(r2, 9, r.randint(5, 50)),
                   (f"Beste heer/mevrouw,\n\nOndanks onze herinnering hebben wij de betaling van factuur {inv['number']} "
                    f"nog niet ontvangen. Wij verzoeken u het bedrag van {eur(money(inv['total']))} binnen 7 dagen te "
                    f"voldoen. Neem bij vragen gerust contact met ons op.\n\nMet vriendelijke groet,\n\nSophie Brouwer\n"
                    f"Debiteurenbeheer | Tulpwerk" if nl else
                    f"Dear Sir or Madam,\n\nWe have not yet received payment of invoice {inv['number']} despite our "
                    f"reminder. Please pay {eur(money(inv['total']), 'en')} within 7 days.\n\nKind regards,\n\nSophie Brouwer"),
                   quote=True)
            if code == "C043":
                th.add(to, [FIN], lt(r2 + dt.timedelta(days=1), 10, 40),
                       "Geachte heer/mevrouw,\n\nWij betwisten deze factuur, zie de correspondentie met de heer Van Dijk "
                       "van uw juridische afdeling. Wij hebben de overeenkomst per 30 september opgezegd en zullen deze "
                       "factuur niet betalen.\n\nMet vriendelijke groet,\n\nJoris Kuijpers\nManager Financiën\nVerbeek Mode B.V.",
                       fact="T16")


def remittances():
    """Some customers send a payment advice when they pay by bank transfer."""
    for ch in CHARGES:
        if ch["method"] != "transfer" or ch["status"] != "succeeded" or not (P0 <= dd(ch["created"]) <= P1):
            continue
        r = R("remit", ch["id"])
        if r.random() > 0.3:
            continue
        inv = next(i for i in INV if i["id"] == ch["invoice"])
        code = inv["customer"]
        nl = CUST[code]["language"] == "nl"
        to = customer_finance_addr(code)
        th = Thread("Betaalspecificatie" if nl else "Payment advice", lang="nl" if nl else "en", kind="betaaladvies", ref=code)
        body = (f"Geachte relatie,\n\nOp {d_nl(dd(ch['created']))} hebben wij de volgende betaling(en) aan u gedaan:\n\n"
                f"Factuur {inv['number']}   {d_nl(dd(inv['created']))}   {eur(money(ch['amount']))}\n\n"
                f"Totaal: {eur(money(ch['amount']))}\n\nDit is een automatisch gegenereerd bericht van "
                f"{CUST[code]['legal_name']}." if nl else
                f"Dear supplier,\n\nOn {dd(ch['created']):%d/%m/%Y} we paid:\n\nInvoice {inv['number']}   "
                f"{eur(money(ch['amount']), 'en')}\n\nThis is an automated message from {CUST[code]['legal_name']}.")
        th.add(("" if not to[0] else to[0], to[1]), [FIN], lt(dd(ch["created"]), r.randint(6, 9), r.randint(0, 59)), body)


def key_threads():
    # Kuipers paid to the bank account
    k = contact("C061", "fin")
    inv = next(i for i in INV if i.get("trap") == "T27")
    th = Thread(f"Betaling factuur {inv['number']}", kind="cobro", ref="C061", fact="T27")
    th.add((cname(k), k["email"]), [FIN], lt(dt.date(2026, 8, 4), 11, 2),
           f"Goedemorgen,\n\nHierbij laten wij weten dat factuur {inv['number']} ad {eur(money(inv['total']))} vandaag is "
           f"voldaan per bank, overgemaakt naar {fmt_iban(EMP['iban'])} t.n.v. Tulpwerk Software B.V. (rekening zoals "
           f"bij ons bekend).\n\nMet vriendelijke groet,\n\n{cname(k)}\nFinanciële administratie\nTransportbedrijf Kuipers & Zn. B.V.\nVeghel")
    th.add(P_("tx01"), [(cname(k), k["email"])], lt(dt.date(2026, 8, 5), 9, 48),
           "Beste meneer " + k["last_name"] + ",\n\nDank voor het bericht, de betaling is bij ons binnen.\n\n"
           "Met vriendelijke groet,\n\nSophie Brouwer\nDebiteurenbeheer | Tulpwerk", cc=[FIN])
    th2 = Thread("Herinneringen voor een betaalde factuur!", kind="cobro", ref="C061", fact="T27")
    th2.add((cname(k), k["email"]), [FIN], lt(dt.date(2026, 10, 12), 15, 31),
            f"Goedemiddag,\n\nWij ontvangen nu al voor de derde keer een betalingsherinnering voor factuur {inv['number']}, "
            f"terwijl wij die op 4 augustus hebben betaald (zie onze mail van die datum, en uw collega heeft de ontvangst "
            f"bevestigd). Kunt u dit rechtzetten? Onze directie is er niet blij mee.\n\nMet vriendelijke groet,\n\n"
            f"{cname(k)}\nTransportbedrijf Kuipers & Zn. B.V.")
    th2.add(FIN, [(cname(k), k["email"])], lt(dt.date(2026, 10, 13), 10, 5),
            "Beste meneer " + k["last_name"] + ",\n\nExcuses voor de verwarring. Uw betaling is inderdaad ontvangen en in onze "
            "administratie verwerkt. De herinneringen komen uit ons facturatiesysteem, wij passen dat aan.\n\n"
            "Met vriendelijke groet,\n\nSophie Brouwer\nDebiteurenbeheer | Tulpwerk")
    # Waalhaven double billing
    w = contact("C060", "fin")
    th = Thread("Dubbele incasso's Tulpwerk", kind="cobro", ref="C060", fact="T03")
    dup = [i for i in INV if i["customer"] == "C060" and i["trap"] == "T03"]
    lst = "\n".join(f"- {i['number']} ({d_nl(dd(i['created']))}) {eur(money(i['total']))}" for i in dup)
    th.add((cname(w), w["email"]), [FIN], lt(dt.date(2026, 9, 18), 12, 40),
           f"Goedemiddag,\n\nBij de controle van ons bankafschrift zien wij dat Tulpwerk sinds april elk kwartaal twee keer "
           f"incasseert: één keer onder 'Waalhaven Logistics' en één keer onder 'Logistiek Centrum Waalhaven'. Het gaat om "
           f"onder meer:\n\n{lst}\n\nWij gaan ervan uit dat dit een vergissing is en verzoeken u de dubbele bedragen terug "
           f"te storten.\n\nMet vriendelijke groet,\n\n{cname(w)}\nWaalhaven Logistics B.V.")
    th.add(P_("tw04"), [(cname(w), w["email"])], lt(dt.date(2026, 9, 18), 16, 2),
           f"Beste {w['first_name']},\n\nDank voor uw melding, u heeft gelijk. Bij de verlenging in maart is per ongeluk een "
           f"tweede klantaccount aangemaakt, terwijl het oude abonnement doorliep. We zetten het oude abonnement stop en "
           f"storten de dubbele bedragen terug. U hoort uiterlijk volgende week van ons.\n\n" + "Met vriendelijke groet,\n\n"
           + "Ruben Janssen\nFinancieel controller | Tulpwerk", cc=[FIN])
    th.add(P_("tw04"), [(cname(w), w["email"])], lt(dt.date(2026, 9, 24), 15, 20),
           f"Beste {w['first_name']},\n\nDe twee dubbele kwartaalbedragen zijn vandaag teruggestort op de rekening waarvan "
           f"geïncasseerd is. Vanaf het vierde kwartaal ontvangt u alleen nog facturen van 'Logistiek Centrum Waalhaven'.\n\n"
           f"Excuses voor het ongemak.\n\nMet vriendelijke groet,\n\nRuben Janssen\nFinancieel controller | Tulpwerk", cc=[FIN])
    # Antwerpen Haven VAT
    a = contact("C110", "fin")
    th = Thread("BTW op uw facturen", kind="factuur", ref="C110", fact="T20")
    th.add((cname(a), a["email"]), [FIN], lt(dt.date(2026, 9, 3), 8, 55),
           f"Goedemorgen,\n\nOp uw facturen van mei tot en met augustus staat 21% Nederlandse btw. Wij zijn een Belgische "
           f"onderneming met btw-nummer {CUST['C110']['vat_id']}; de btw moet verlegd worden. Kunt u de facturen crediteren "
           f"en opnieuw opmaken zonder btw? Wij kunnen deze btw niet terugvragen.\n\nMet vriendelijke groeten,\n\n"
           f"{cname(a)}\nBoekhouding\nLogistiek Antwerpen Haven NV")
    th.add(FIN, [(cname(a), a["email"])], lt(dt.date(2026, 9, 4), 11, 30),
           f"Beste {a['first_name']},\n\nDank voor uw bericht. Uw btw-nummer was bij ons niet goed vastgelegd; dat is nu "
           f"aangepast, de facturen vanaf september worden met verlegde btw opgemaakt. De facturen van mei tot en met "
           f"augustus crediteren wij en maken wij opnieuw op. U hoort van ons.\n\nMet vriendelijke groet,\n\nSophie Brouwer\n"
           f"Debiteurenbeheer | Tulpwerk")
    th.add(P_("tw04"), [("drs. P.A. Brink RB", "p.brink@vanhoutenbrink.nl")], lt(dt.date(2026, 9, 7), 10, 12),
           "Hoi Paul,\n\nVraagje: een Belgische klant heeft vier facturen met 21% NL-btw gekregen (btw-nummer ontbrak in ons "
           "facturatiesysteem). Klopt het dat we creditnota's met btw moeten maken en nieuwe facturen met verlegging, en "
           "dat we de btw corrigeren in de aangifte van het kwartaal van de creditnota?\n\nGroet,\nRuben",
           cc=[FIN], subject="Correctie btw Belgische klant", quote=False)
    th.add(("drs. P.A. Brink RB", "p.brink@vanhoutenbrink.nl"), [P_("tw04")], lt(dt.date(2026, 9, 8), 16, 40),
           "Dag Ruben,\n\nKlopt. Creditnota's met 21% en nieuwe facturen met 'btw verlegd', beide met het btw-nummer van de "
           "afnemer. De correctie loopt via de aangifte van het tijdvak waarin je crediteert; vergeet de ICP-opgaaf niet.\n\n"
           "Groet,\nPaul Brink", cc=[FIN])
    # Gouden Leeuw bankruptcy
    th = Thread("Faillissement Restaurantgroep De Gouden Leeuw B.V.", kind="faillissement", ref="C081", fact="T08")
    th.add(("mr. E.J. Peters", "curator@bosch-partners-advocaten.nl"), [FIN], lt(dt.date(2026, 10, 9), 10, 15),
           "Geachte heer/mevrouw,\n\nBij vonnis van de rechtbank Limburg van 6 oktober 2026 is Restaurantgroep De Gouden "
           "Leeuw B.V. in staat van faillissement verklaard, met benoeming van ondergetekende tot curator. Uit de "
           "administratie blijkt dat u mogelijk een vordering heeft op gefailleerde. U kunt uw vordering indienen door "
           "het bijgevoegde formulier ingevuld aan mij te retourneren.\n\nMet vriendelijke groet,\n\nmr. E.J. Peters\n"
           "Bosch & Partners Advocaten, Maastricht",
           attach=[("Formulier indienen vordering.pdf", D.pdf_bytes([D.P("Formulier indienen vordering", "h1"),
                                                                    D.P("Faillissement Restaurantgroep De Gouden Leeuw B.V. (F.03/26/412)", "n"),
                                                                    D.P("Naam schuldeiser: ............................................", "n"),
                                                                    D.P("Bedrag vordering (incl. btw): ...............................", "n"),
                                                                    D.P("Bijlagen: facturen, overeenkomst", "n")],
                                                                   title="Formulier vordering", author="Bosch & Partners"))])
    gl = [i for i in INV if i.get("trap") == "T08"]
    lst = "\n".join(f"- factuur {i['number']} van {d_nl(dd(i['created']))}: {eur(money(i['total']))}" for i in gl)
    th.add(P_("tx01"), [("mr. E.J. Peters", "curator@bosch-partners-advocaten.nl")], lt(dt.date(2026, 10, 12), 14, 2),
           f"Geachte heer Peters,\n\nHierbij dienen wij onze vordering in op Restaurantgroep De Gouden Leeuw B.V.:\n\n{lst}\n\n"
           f"Totaal {eur(sum(money(i['total']) for i in gl))} inclusief btw. Kopieën van de facturen zijn bijgevoegd.\n\n"
           f"Met vriendelijke groet,\n\nSophie Brouwer\nDebiteurenbeheer | Tulpwerk Software B.V.", cc=[FIN, P_("tw04")])
    # Speelwijs payment plan
    s = contact("C033", "fin")
    sp = next(i for i in INV if i["customer"] == "C033" and i["created"] == "2026-08-01")
    th = Thread(f"Betalingsregeling factuur {sp['number']}", kind="cobro", ref="C033")
    th.add((cname(s), s["email"]), [FIN], lt(dt.date(2026, 10, 19), 9, 40),
           f"Beste Tulpwerk,\n\nVanwege een tijdelijk liquiditeitsprobleem (subsidie van de gemeente is later uitbetaald) "
           f"willen wij voor factuur {sp['number']} een betalingsregeling voorstellen: drie termijnen vanaf december. Is "
           f"dat bespreekbaar?\n\nMet vriendelijke groet,\n\n{cname(s)}\nSpeelwijs Kinderopvang B.V.")
    th.add(FIN, [(cname(s), s["email"])], lt(dt.date(2026, 10, 20), 10, 41),
           "Beste " + s["first_name"] + ",\n\nDank voor uw bericht. Ik leg het voorstel intern voor en kom er na de "
           "begrotingsronde in november op terug.\n\nMet vriendelijke groet,\n\nSophie Brouwer\nDebiteurenbeheer | Tulpwerk")


def ap_queries():
    """Ordinary questions from customers' accounts payable."""
    pool = [("PO-nummer op factuur", "Goedemiddag,\n\nVoor het verwerken van uw facturen hebben wij een inkoopordernummer "
             "nodig. Ons PO-nummer voor 2026 is {po}. Wilt u dit op de volgende facturen vermelden?\n\nMet vriendelijke groet,\n\n{n}",
             "Beste {f},\n\nDank u, wij nemen het PO-nummer {po} op in de volgende facturen.\n\nMet vriendelijke groet,\n\nSophie Brouwer"),
            ("Nieuw factuuradres", "Beste,\n\nPer 1 {m} hebben wij een nieuw e-mailadres voor facturen: {em}. Graag uw "
             "facturen voortaan daarheen sturen.\n\nGroet,\n{n}",
             "Beste {f},\n\nAangepast in ons systeem. Dank voor het doorgeven.\n\nMet vriendelijke groet,\n\nSophie Brouwer"),
            ("Kopie factuur", "Goedemorgen,\n\nKunt u ons een kopie sturen van de laatste factuur? Wij kunnen hem niet "
             "terugvinden in ons systeem.\n\nAlvast dank,\n{n}",
             "Beste {f},\n\nU kunt de factuur downloaden via de link in de oorspronkelijke e-mail; ik heb hem voor de "
             "zekerheid opnieuw laten versturen.\n\nMet vriendelijke groet,\n\nSophie Brouwer"),
            ("Vraag over incasso", "Hallo,\n\nWe zien een incasso van Tulpwerk die hoger is dan vorige maand. Klopt dat?\n\n{n}",
             "Beste {f},\n\nDat klopt: bij de jaarlijkse herberekening is het aantal gebruikers aangepast aan het "
             "werkelijke gebruik, zoals in de overeenkomst staat.\n\nMet vriendelijke groet,\n\nSophie Brouwer")]
    codes = sorted(c for c in CUST if CUST[c]["status"].startswith("active") and CUST[c]["language"] == "nl")
    rr = R("apq")
    for i, code in enumerate(rr.sample(codes, 14)):
        r = R("apq", code)
        subj, q, a = pool[i % len(pool)]
        f = contact(code, "fin")
        d0 = P0 + dt.timedelta(days=r.randint(3, 175))
        while d0.weekday() > 4:
            d0 += dt.timedelta(days=1)
        fill = dict(po=f"PO{r.randint(450000, 459999)}", m=MAAND[(d0.month % 12)], em=f"facturen@{CUST[code]['domain']}",
                    n=cname(f) if "." in f["email"] else "Crediteurenadministratie " + CUST[code]["hubspot_name"],
                    f=f["first_name"])
        th = Thread(subj, kind="vraag_debiteur", ref=code)
        th.add((cname(f), f["email"]), [FIN], lt(d0, r.randint(8, 15), r.randint(0, 59)), q.format(**fill))
        th.add(FIN, [(cname(f), f["email"])], lt(d0 + dt.timedelta(days=1), r.randint(9, 16), r.randint(0, 59)),
               a.format(**fill) + "\nDebiteurenbeheer | Tulpwerk")


def accountant_and_close():
    acc = ("drs. P.A. Brink RB", "p.brink@vanhoutenbrink.nl")
    for b in BTW:
        if b["quarter"] not in ("2026-Q2", "2026-Q3"):
            continue
        y, q = b["quarter"][:4], b["quarter"][-1]
        d0 = dd(b["filed"]) - dt.timedelta(days=3)
        th = Thread(f"Concept btw-aangifte {q}e kwartaal {y}", kind="accountant")
        th.add(P_("tw04"), [acc], lt(d0, 15, 10),
               f"Hoi Paul,\n\nHierbij de cijfers voor de btw-aangifte van het {q}e kwartaal:\n\n1a omzet hoog: "
               f"{eur(b['r1a_turnover'])}, btw {eur(b['r1a_vat'])}\n3b diensten EU: {eur(b['r3b_turnover'])}\n4a buiten EU: "
               f"{eur(b['r4a_turnover'])} / {eur(b['r4a_vat'])}\n4b binnen EU: {eur(b['r4b_turnover'])} / {eur(b['r4b_vat'])}\n"
               f"5b voorbelasting: {eur(b['r5b'])}\nTe betalen: {eur(b['r5g'])}\n\nAls jij akkoord bent dien ik hem in.\n\nGroet,\nRuben",
               cc=[FIN])
        th.add(acc, [P_("tw04")], lt(d0 + dt.timedelta(days=2), 11, 25),
               "Dag Ruben,\n\nAkkoord, sluit aan op de grootboekkaarten. Vergeet de ICP-opgaaf voor rubriek 3b niet.\n\n"
               "Met vriendelijke groet,\nPaul Brink\nVan Houten & Brink Accountants", cc=[FIN])
        th.add(P_("tw04"), [acc], lt(dd(b["filed"]), 16, 40), "Ingediend, kenmerk " + b["kenmerk"] + ". Dank!", cc=[FIN])
    names = {"2026-06": "Openstaande posten debiteuren 30-06-2026.xlsx", "2026-07": "OP debiteuren per 31-07-2026.xlsx",
             "2026-08": "Openstaande posten debiteuren 31-08-2026.xlsx",
             "2026-09": "Openstaande posten debiteuren 30-09-2026 (na Waalhaven).xlsx",
             "2026-10": "OP debiteuren 31-10-2026.xlsx", "2026-11": "Openstaande posten debiteuren 30-11-2026.xlsx"}
    for month, fn in names.items():
        y, m = map(int, month.split("-"))
        ny, nm = (y + 1, 1) if m == 12 else (y, m + 1)
        d0 = dt.date(ny, nm, 4)
        while d0.weekday() > 4:
            d0 += dt.timedelta(days=1)
        if d0 > dt.date(2026, 12, 7):
            continue
        items = [o for o in OPEN_ITEMS if o["month"] == month]
        tot = sum(money(o["open"]) for o in items)
        over = [o for o in items if int(o["days_overdue"]) > 30 and not o["exact_no"].startswith("BET")]
        path = out("Contabilidad - Exact Online", "Openstaande posten", fn)
        att = [(fn, open(path, "rb").read(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")] \
            if os.path.exists(path) else []
        th = Thread(f"Maandafsluiting {MAAND[m - 1]} {y}", kind="intern")
        th.add(P_("tw04"), [P_("tw03")], lt(d0, 17, 5),
               f"Hoi Femke,\n\n{MAAND[m - 1].capitalize()} is afgesloten. Openstaande posten debiteuren per maandeinde: "
               f"{eur(tot)} (zie bijlage). Meer dan 30 dagen over de vervaldatum: {len(over)} posten.\n\n"
               + ("Bijzonderheden: Waalhaven teruggestort, De Gouden Leeuw failliet.\n\n" if month in ("2026-09", "2026-10") else "")
               + "Groet,\nRuben", cc=[FIN], attach=att)
        if R("close", month).random() < 0.5:
            th.add(P_("tw03"), [P_("tw04")], lt(d0 + dt.timedelta(days=1), 8, 30), "Dank Ruben, ziet er goed uit.", cc=[FIN])


def build():
    supplier_mails()
    reminders()
    remittances()
    key_threads()
    ap_queries()
    accountant_and_close()
