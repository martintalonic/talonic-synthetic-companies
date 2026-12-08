"""DocuSign: one folder per completed envelope with the signed documents (Subscription Agreement, Order Form,
Verwerkersovereenkomst / DPA) and the Certificate of Completion (Summary.pdf). One declined envelope."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import Flowable, KeepTogether, PageBreak, Spacer, Table, TableStyle

from . import contract_text as T
from .base import (D, CUST, CONTRACTS, PRICES, PEOPLE, EMP, R, dd, money, out, contact, cname, d_nl, d_en_long,
                   d_nl_long, eur, pname, first, country_name)

FOLDER = "Contratos - DocuSign"
INK = colors.HexColor("#1A1F36")
DS_YELLOW = colors.HexColor("#FFC820")
DOCS = []     # index rows for contratos_documentos.csv


def guid(*k):
    import uuid
    return str(uuid.UUID(int=R("env", *k).getrandbits(128), version=4)).upper()


def price_of(item, year):
    return next(Decimal(p["tier_1_250"]) for p in PRICES if p["item"] == item and int(p["year"]) == min(max(year, 2019), 2026))


# ---------------------------------------------------------------- people on the Tulpwerk side
def tw_signer(doc, signed):
    if doc == "SA":
        return "tw01"
    if doc == "OF":
        return "tw05" if signed >= dt.date(2022, 1, 1) else "tw01"
    return "tw14" if signed >= dt.date(2023, 2, 1) else "tw02"


def sender_of(c, signed, kind):
    owner = c["account_owner"]
    since = PEOPLE[owner].get("since") or ""
    if kind in ("dpa",):
        return "tw14"
    if signed >= dt.date(2023, 2, 1):
        return "tw14" if kind == "initial" and R("snd", c["code"]).random() < 0.5 else owner if (not since or since <= signed.isoformat()) else "tw05"
    return "tw05" if signed >= dt.date(2022, 1, 1) else "tw01"


# ---------------------------------------------------------------- flowables
class DSSign(Flowable):
    """DocuSign adopted signature: 'DocuSigned by:' bracket, a scribble and the signature id."""

    def __init__(self, seed, name, w=52 * mm, h_=19 * mm):
        super().__init__()
        self.seed, self.name, self.w, self.h_ = seed, name, w, h_
        self.sid = D.h("sig", seed, n=15).upper()

    def wrap(self, aw, ah):
        return self.w, self.h_

    def draw(self):
        c = self.canv
        c.setStrokeColor(colors.HexColor("#1F3C88"))
        c.setLineWidth(0.9)
        c.line(1, self.h_ - 3, 1, 4)
        c.line(1, self.h_ - 3, 6, self.h_ - 3)
        c.line(1, 4, 6, 4)
        c.setFont("Helvetica", 6)
        c.setFillColor(colors.HexColor("#1F3C88"))
        c.drawString(4, self.h_ - 6.5, "DocuSigned by:")
        sig = D.Signature(self.seed, w=self.w - 10, h_=9 * mm)
        sig.canv = c
        c.saveState()
        c.translate(5, 6)
        sig.draw()
        c.restoreState()
        c.setFont("Helvetica", 5.5)
        c.setFillColor(colors.HexColor("#555555"))
        c.drawString(4, 0.5, self.sid + "...")


def stamp_fn(env_id, signed):
    label = "DocuSign Envelope ID" if signed < dt.date(2024, 5, 1) else "Docusign Envelope ID"

    def on_page(cv, doc):
        cv.setFont("Helvetica", 7)
        cv.setFillColor(colors.HexColor("#333333"))
        cv.drawString(12 * mm, 287 * mm, f"{label}: {env_id}")
    return on_page


def tw_header(cv, doc, title):
    cv.setFont("Helvetica-Bold", 9)
    cv.setFillColor(colors.HexColor("#C8102E"))
    cv.drawRightString(192 * mm, 281 * mm, "tulpwerk")
    cv.setFont("Helvetica", 7)
    cv.setFillColor(colors.HexColor("#777777"))
    cv.drawString(18 * mm, 281 * mm, D.safe(title))


def party_block(c, lang):
    sig = contact(c["code"], "sig")
    if c["billed_via"]:
        pass
    reg = (f"ingeschreven in het Handelsregister onder nummer {c['company_reg']}" if c["country"] == "NL" else
           f"ondernemingsnummer {c['company_reg']}" if c["country"] == "BE" else f"registered under {c['company_reg']}")
    if lang == "nl":
        return (f"{EMP['legal_name']}, gevestigd te Utrecht aan de {EMP['address']}, ingeschreven in het "
                f"Handelsregister onder nummer {EMP['kvk']}, hierbij rechtsgeldig vertegenwoordigd door haar "
                f"bestuurder, hierna: 'Tulpwerk';",
                f"{c['legal_name']}, gevestigd te {c['city']} aan de {c['street']}, {reg}, hierbij rechtsgeldig "
                f"vertegenwoordigd door {cname(sig)} ({sig['title']}), hierna: 'Klant';")
    reg_en = (f"registered with the Dutch Chamber of Commerce under number {c['company_reg']}" if c["country"] == "NL"
              else f"enterprise number {c['company_reg']}" if c["country"] == "BE" else
              f"registered under {c['company_reg']}")
    return (f"{EMP['legal_name']}, a private limited company having its registered office at {EMP['address']}, "
            f"{EMP['postcode']} Utrecht, the Netherlands, registered with the Dutch Chamber of Commerce under number "
            f"{EMP['kvk']} ('Tulpwerk');",
            f"{c['legal_name']}, having its registered office at {c['street']}, {c['postcode']} {c['city']}, "
            f"{country_name(c['country'], 'en')}, {reg_en}, duly represented by {cname(sig)} ({sig['title']}) "
            f"('Customer');")


def sign_table(c, lang, env_id, doc, signed, tw_pid, cust_date, tw_date):
    sig = contact(c["code"], "sig")
    S = D.ST
    lab = ("Naam", "Functie", "Datum", "Handtekening") if lang == "nl" else ("Name", "Title", "Date", "Signature")
    left = [D.P(c["legal_name"] if lang == "nl" else c["legal_name"], "b"),
            D.P(f"{lab[0]}: {cname(sig)}"), D.P(f"{lab[1]}: {sig['title']}"),
            D.P(f"{lab[2]}: {d_nl(cust_date) if lang == 'nl' else cust_date.strftime('%d/%m/%Y')}"),
            DSSign((env_id, doc, "c"), cname(sig))]
    p = PEOPLE[tw_pid]
    right = [D.P(EMP["legal_name"], "b"), D.P(f"{lab[0]}: {p['name']}"),
             D.P(f"{lab[1]}: {p['title_local'] if lang == 'nl' else p['title_en']}"),
             D.P(f"{lab[2]}: {d_nl(tw_date) if lang == 'nl' else tw_date.strftime('%d/%m/%Y')}"),
             DSSign((env_id, doc, "t"), p["name"])]
    t = Table([[left, right]], colWidths=[85 * mm, 85 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    return KeepTogether([Spacer(1, 6 * mm), D.P("Aldus overeengekomen en elektronisch ondertekend:" if lang == "nl"
                                                 else "Agreed and signed electronically:", "n"), Spacer(1, 3 * mm), t])


S10 = D.styles(10.6, "Times")


def articles(story, arts, lang):
    for i, (title, clauses) in enumerate(arts, 1):
        story.append(D.P(f"{'Artikel' if lang == 'nl' else 'Article'} {i}. {title}", "h3", S=S10))
        for j, cl in enumerate(clauses, 1):
            story.append(D.P(f"{i}.{j}  {cl}", "j", S=S10))


# ---------------------------------------------------------------- documents
def build_sa(path, c, ver, env_id, signed, dates):
    lang = c["language"]
    arts, annex = (T.sa_nl if lang == "nl" else T.sa_en)(ver)
    label = T.VERSION_LABEL[ver]
    title = (f"Abonnementsovereenkomst Tulpwerk - versie {label}" if lang == "nl"
             else f"Tulpwerk Subscription Agreement - version {label}")
    story = [Spacer(1, 4 * mm), D.P(title, "h1"), Spacer(1, 2 * mm),
             D.P("DE ONDERGETEKENDEN:" if lang == "nl" else "THE UNDERSIGNED:", "b")]
    a, b = party_block(c, lang)
    story += [D.P("1. " + a, "j"), D.P("2. " + b, "j")]
    story.append(D.P("hierna gezamenlijk 'Partijen',", "j") if lang == "nl" else D.P("together the 'Parties',", "j"))
    story.append(D.P("OVERWEGENDE DAT:" if lang == "nl" else "WHEREAS:", "b"))
    if lang == "nl":
        rec = ["Tulpwerk een softwaretoepassing voor rooster- en personeelsplanning als dienst aanbiedt;",
               f"Klant deze dienst wil afnemen ten behoeve van haar organisatie ({c['industry_nl']});",
               "Partijen de voorwaarden daarvan in deze overeenkomst wensen vast te leggen;"]
    else:
        rec = ["Tulpwerk offers a software application for shift and workforce planning as a service;",
               "Customer wishes to use this service for its organisation;",
               "the Parties wish to record the terms in this agreement;"]
    for k, r_ in enumerate(rec):
        story.append(D.P(f"({'ABC'[k]}) {r_}", "j"))
    story.append(D.P("KOMEN OVEREEN ALS VOLGT:" if lang == "nl" else "HAVE AGREED AS FOLLOWS:", "b"))
    articles(story, arts, lang)
    story.append(sign_table(c, lang, env_id, "SA", signed, "tw01", dates[0], dates[1]))
    story += [PageBreak(), D.P(annex[0], "h2"), D.table(annex[1], [24 * mm, 70 * mm, 42 * mm, 34 * mm], font_size=8.5),
              Spacer(1, 5 * mm), D.table(annex[2], [100 * mm, 60 * mm], font_size=8.5), Spacer(1, 8 * mm),
              D.P("Bijlage 2 - Productbeschrijving" if lang == "nl" else "Annex 2 - Product description", "h2"),
              D.table(T.PRODUCT_NL if lang == "nl" else T.PRODUCT_EN, [70 * mm, 32 * mm, 32 * mm, 36 * mm], font_size=8.5)]
    stamp = stamp_fn(env_id, signed)

    def on_page(cv, doc):
        stamp(cv, doc)
        tw_header(cv, doc, title)
    D.build_pdf(path, story, title=title, author="Tulpwerk Software B.V.", creator="Microsoft Word",
                on_page=on_page, margins=(25, 25, 24, 22),
                page_numbers=("Pagina {p} van {n}" if lang == "nl" else "Page {p} of {n}"))
    return path


SPECIAL = {
    "C030": ("Korting van 12% op de abonnementsprijs in verband met de initiële looptijd van 36 maanden. De korting "
             "geldt gedurende de volledige initiële looptijd en is verwerkt in de nettoprijs hierboven.", None),
    "C040": ("Introductiekorting van 20% op de abonnementsprijs in het eerste contractjaar (01-06-2025 t/m "
             "31-05-2026). Vanaf het tweede contractjaar geldt de nettoprijs per gebruiker zonder introductiekorting, "
             "met inachtneming van artikel 8 (Indexatie).", None),
    "C042": ("Prijsstaffel in plaats van indexatie: contractjaar 1 (01-07-2025 t/m 30-06-2026) € 5,80 en "
             "contractjaar 2 (01-07-2026 t/m 30-06-2027) € 6,40 per gebruiker per maand. Gedurende de initiële "
             "looptijd vindt geen indexatie op grond van artikel 8 plaats.", None),
    "C100": ("De prijzen in dit orderformulier zijn vast gedurende de initiële looptijd van 36 maanden, tot "
             "01-10-2027. Artikel 8 (Indexatie) is pas vanaf die datum van toepassing.", None),
    "C140": (None, "Indexation under article 8 of the Subscription Agreement is capped at three per cent (3.0%) per "
                   "year."),
    "C062": ("Korting van 8% op de abonnementsprijs. De implementatie wordt eenmalig gefactureerd voor € 12.000,00 "
             "bij de start van de implementatie.", None),
}


def build_of(path, c, row, env_id, signed, dates):
    lang = c["language"]
    nl = lang == "nl"
    kind = row["kind"]
    start = dd(row["start"])
    title = f"{'Orderformulier' if nl else 'Order Form'} {row['id']}"
    story = [Spacer(1, 4 * mm), D.P(title, "h1")]
    sub = {"initial": "Nieuwe overeenkomst" if nl else "New agreement",
           "upsell": "Uitbreiding" if nl else "Expansion", "renewal": "Verlenging" if nl else "Renewal"}[kind]
    story.append(D.P(sub, "h3"))
    sig = contact(c["code"], "sig")
    fin = contact(c["code"], "fin")
    adm = contact(c["code"], "adm")
    kv = [("Klant" if nl else "Customer", c["legal_name"]),
          ("Adres" if nl else "Address", f"{c['street']}, {c['postcode']} {c['city']}, {country_name(c['country'], lang)}"),
          ("KvK / registratie" if nl else "Registration", c["company_reg"]),
          ("Btw-nummer" if nl else "VAT number", c["vat_id"]),
          ("Contactpersoon contract" if nl else "Contract contact", f"{cname(sig)}, {sig['email']}"),
          ("Factuur-e-mail" if nl else "Billing email", fin["email"]),
          ("Applicatiebeheerder" if nl else "Application administrator", f"{cname(adm)}, {adm['email']}"),
          ("Accountmanager Tulpwerk" if nl else "Tulpwerk account manager", pname(c["account_owner"]))]
    story.append(D.kv_table(kv, [52 * mm, 118 * mm], font_size=8.5, grid=False))
    story.append(Spacer(1, 4 * mm))
    plan = row["plan"]
    users = int(row["users"])
    items = [(x.split(":")[0], int(x.split(":")[1]), money(x.split(":")[2])) for x in row["items"].split("|") if x]
    disc = Decimal(row["discount_pct"] or 0)
    hdr = (["Product", "Aantal", "Lijstprijs p/m" if kind == "initial" else "Huidige prijs p/m", "Korting",
            "Nettoprijs p/m", "Per maand"] if nl else
           ["Product", "Quantity", "List price p/m" if kind == "initial" else "Current price p/m", "Discount",
            "Net price p/m", "Per month"])
    rows = [hdr]
    monthly_total = Decimal(0)
    for name, q, unit in items:
        is_plan = name == plan
        if kind == "initial":
            base = money(row["list_price"]) if is_plan else unit
            d_ = disc if is_plan else Decimal(0)
        elif kind == "renewal" and disc:
            base = (unit / (1 - disc / 100)).quantize(Decimal("0.01"))
            d_ = disc
        else:
            base, d_ = unit, Decimal(0)
        m = (unit * q).quantize(Decimal("0.01"))
        label = (f"Tulpwerk {name}" if is_plan else name) + (
            (" (per gebruiker)" if nl else " (per user)") if name in ("Essentials", "Professional", "Enterprise",
                                                                     "Urenregistratie", "Verlofbeheer") else "")
        if kind == "upsell" and is_plan:
            label = f"Tulpwerk {name} ({'nieuw totaal aantal gebruikers' if nl else 'new total number of users'})"
        rows.append([label, D.num(q, 0) if nl else f"{q:,}", eur(base, lang),
                     (f"{D.num(d_, 0)}%" if nl else f"{d_:.0f}%") if d_ else "-", eur(unit, lang), eur(m, lang)])
        monthly_total += m
    rows.append(["Totaal per maand (excl. btw)" if nl else "Total per month (excl. VAT)", "", "", "", "",
                 eur(monthly_total, lang)])
    story.append(D.table(rows, [62 * mm, 18 * mm, 24 * mm, 16 * mm, 24 * mm, 26 * mm], right=(1, 2, 3, 4, 5),
                         bold_rows=[len(rows) - 1], font_size=8))
    if kind == "upsell":
        story.append(D.P(("Bedragen in de regel 'nieuw totaal' vervangen de bestaande regel. " if nl else
                          "The 'new total' line replaces the existing line. ") +
                         (f"Meerprijs per maand ten opzichte van het huidige abonnement: {eur(money(row['monthly']), lang)}."
                          if nl else f"Additional amount per month compared with the current subscription: "
                                     f"{eur(money(row['monthly']), lang)}."), "s"))
    story.append(Spacer(1, 4 * mm))
    interval = {"1": ("maandelijks vooraf", "monthly in advance"), "3": ("per kwartaal vooraf", "quarterly in advance"),
                "12": ("jaarlijks vooraf", "annually in advance")}[row["interval"]]
    pay = {"sepa": ("SEPA-incasso (machtiging via het facturatieplatform)", "SEPA Direct Debit"),
           "card": ("creditcard", "card"), "transfer": ("bankoverschrijving, 30 dagen", "bank transfer, 30 days")}[row["pay"]]
    terms = [("Ingangsdatum" if nl else "Start date", d_nl(start) if nl else d_en_long(start))]
    if kind != "upsell":
        terms.append(("Looptijd" if nl else "Term", (f"{row['term']} maanden, daarna stilzwijgende verlenging met "
                                                      f"12 maanden" if nl else f"{row['term']} months, then automatic "
                                                      f"renewal for 12 months")))
        terms.append(("Opzegtermijn" if nl else "Notice period", f"{row['notice_m']} {'maanden' if nl else 'months'}"))
    else:
        terms.append(("Looptijd" if nl else "Term", "gelijk aan de lopende contractperiode" if nl else
                      "co-terminous with the current term"))
    terms.append(("Facturatie" if nl else "Billing", interval[0] if nl else interval[1]))
    terms.append(("Betaalwijze" if nl else "Payment", pay[0] if nl else pay[1]))
    if money(row["implementation"]) and kind == "initial" and dd(row["start"]) >= dt.date(2020, 1, 1):
        terms.append(("Implementatie (eenmalig)" if nl else "Implementation (one-off)", eur(row["implementation"], lang)))
    terms.append(("Algemene voorwaarden" if nl else "Terms", (f"Abonnementsovereenkomst Tulpwerk versie "
                                                               f"{T.VERSION_LABEL[row['msa']]}" if nl else
                                                               f"Tulpwerk Subscription Agreement version "
                                                               f"{T.VERSION_LABEL[row['msa']]}")))
    story.append(D.kv_table(terms, [52 * mm, 118 * mm], font_size=8.5, grid=False))
    special = None
    if kind == "initial" and c["code"] in SPECIAL:
        special = SPECIAL[c["code"]][0 if nl else 1]
    elif kind == "renewal":
        fm = row["special"] or ""
        extra = Decimal(row["discount_pct"] or 0)
        special = ((f"Verlenging voor {row['term']} maanden" + (f" met {D.num(extra, 0)}% korting op de geïndexeerde "
                    f"prijs" if extra else "") + (". De prijzen zijn vast gedurende deze periode." if "fixed" in fm else "."))
                   if nl else (f"Renewal for {row['term']} months" + (f" with a {extra:.0f}% discount on the indexed "
                               f"price" if extra else "") + (". Prices are fixed for this period." if "fixed" in fm else ".")))
    elif kind == "upsell":
        special = ("Deze uitbreiding loopt gelijk met de lopende contractperiode en wordt naar rato gefactureerd tot het "
                   "einde van de lopende factuurperiode." if nl else
                   "This expansion is co-terminous with the current term and is invoiced pro rata until the end of the "
                   "current billing period.")
    if special:
        story += [Spacer(1, 3 * mm), D.P("Bijzondere bepalingen" if nl else "Special terms", "h3"), D.P(special, "j")]
    story.append(Spacer(1, 3 * mm))
    story.append(D.P(("Dit orderformulier is onderdeel van de Abonnementsovereenkomst tussen Partijen. Bij strijdigheid "
                      "gaat dit orderformulier voor." if nl else
                      "This Order Form forms part of the Subscription Agreement between the Parties and prevails in "
                      "case of conflict."), "s"))
    tw = tw_signer("OF", signed)
    story.append(sign_table(c, lang, env_id, "OF", signed, tw, dates[0], dates[1]))
    stamp = stamp_fn(env_id, signed)

    def on_page(cv, doc):
        stamp(cv, doc)
        tw_header(cv, doc, title)
    D.build_pdf(path, story, title=title, author=pname(sender_of(c, signed, kind)), creator="Microsoft Word",
                on_page=on_page, margins=(20, 20, 22, 20),
                page_numbers=("Pagina {p} van {n}" if nl else "Page {p} of {n}"))
    return path, tw


def build_dpa(path, c, env_id, signed, dates, signed_ok=True):
    lang = c["language"]
    nl = lang == "nl"
    arts, annexes = T.dpa_nl() if nl else T.dpa_en()
    title = "Verwerkersovereenkomst" if nl else "Data Processing Agreement"
    story = [Spacer(1, 4 * mm), D.P(title, "h1"),
             D.P("als bedoeld in artikel 28 van de Algemene Verordening Gegevensbescherming (AVG)" if nl else
                 "pursuant to Article 28 of the General Data Protection Regulation (GDPR)", "n"), Spacer(1, 3 * mm),
             D.P("DE ONDERGETEKENDEN:" if nl else "THE UNDERSIGNED:", "b")]
    a, b = party_block(c, lang)
    b = b.replace("'Klant'", "'Klant' of 'Verwerkingsverantwoordelijke'") if nl else b.replace("('Customer')", "('Customer' or 'Controller')")
    a = a.replace("'Tulpwerk'", "'Tulpwerk' of 'Verwerker'") if nl else a.replace("('Tulpwerk')", "('Tulpwerk' or 'Processor')")
    story += [D.P("1. " + b, "j"), D.P("2. " + a, "j"),
              D.P("KOMEN OVEREEN ALS VOLGT:" if nl else "HAVE AGREED AS FOLLOWS:", "b")]
    articles(story, arts, lang)
    tw = tw_signer("DPA", signed)
    if signed_ok:
        story.append(sign_table(c, lang, env_id, "DPA", signed, tw, dates[0], dates[1]))
    for t, rows in annexes:
        story += [PageBreak() if t.startswith(("Bijlage A", "Annex A")) else Spacer(1, 6 * mm), D.P(t, "h2"),
                  D.table(rows, [40 * mm, 130 * mm] if len(rows[0]) == 2 else [45 * mm, 40 * mm, 55 * mm, 30 * mm],
                          font_size=8)]
    stamp = stamp_fn(env_id, signed)

    def on_page(cv, doc):
        stamp(cv, doc)
        tw_header(cv, doc, title + " Tulpwerk")
    D.build_pdf(path, story, title=title, author="Milan van Dijk" if signed >= dt.date(2023, 2, 1) else "Joost Bakker",
                creator="Microsoft Word", on_page=on_page, margins=(25, 25, 24, 22),
                page_numbers=("Pagina {p} van {n}" if nl else "Page {p} of {n}"))
    return path, tw


# ---------------------------------------------------------------- certificate of completion
def ip(*k):
    r = R("ip", *k)
    return r.choice([f"192.0.2.{r.randint(2, 254)}", f"198.51.100.{r.randint(2, 254)}", f"203.0.113.{r.randint(2, 254)}"])


def fts(t, lang):
    if lang == "nl":
        return f"{t.day}-{t.month}-{t.year} | {t.strftime('%H:%M:%S')}"
    h = t.hour % 12 or 12
    return f"{t.month}/{t.day}/{t.year} | {h}:{t.strftime('%M:%S')} {'AM' if t.hour < 12 else 'PM'}"


def build_certificate(path, env, lang):
    """env: dict(id, subject, status, docs [(name, pages)], sender pid, signers [(name, email, title, role, sent, viewed,
    signed or None, declined reason)], cc [(name, email)], sent, completed)."""
    rows_sum = [["Envelope Id:", env["id"].replace("-", ""), "Status:", env["status"]],
                ["Subject:", env["subject"], "", ""],
                ["Source Envelope:", "", "", ""],
                ["Document Pages:", str(sum(p for _, p in env["docs"])), "Signatures:", str(env["n_sig"])],
                ["Certificate Pages:", "2", "Initials:", "0"],
                ["AutoNav: Enabled", "", "Envelope Originator:", pname(env["sender"])],
                ["EnvelopeId Stamping: Enabled", "", "", f"{EMP['address']}"],
                ["Time Zone: (UTC+01:00) Amsterdam, Berlin, Bern, Rome, Stockholm, Vienna", "", "",
                 f"{EMP['postcode']} {EMP['city']}"],
                ["", "", "", PEOPLE[env["sender"]]["email"]],
                ["", "", "IP Address:", ip(env["id"], "sender")]]
    story = [D.P("Certificate Of Completion", "h1"), D.table(rows_sum, [38 * mm, 62 * mm, 34 * mm, 40 * mm],
                                                             header=False, grid=False, font_size=7.5)]
    story += [Spacer(1, 3 * mm), D.P("Record Tracking", "h3"),
              D.table([["Status: Original", "Holder: " + pname(env["sender"]), "Location: DocuSign"],
                       [fts(env["sent"], lang), PEOPLE[env["sender"]]["email"], ""]],
                      [60 * mm, 70 * mm, 44 * mm], header=False, grid=False, font_size=7.5)]
    story += [Spacer(1, 3 * mm), D.P("Signer Events", "h3")]
    srows = [["Signer Events", "Signature", "Timestamp"]]
    for s in env["signers"]:
        name, email, title, sent, viewed, signed, declined = s
        left = f"{name}\n{email}\n{title}\nSecurity Level: Email, Account Authentication (None)"
        if signed:
            mid = f"Signature Adoption: Pre-selected Style\nSignature ID: {D.h('sigid', env['id'], email, n=8).upper()}-" \
                  f"{D.h('sigid2', env['id'], email, n=4).upper()}\nUsing IP Address: {ip(env['id'], email)}"
            right = f"Sent: {fts(sent, lang)}\nViewed: {fts(viewed, lang)}\nSigned: {fts(signed, lang)}"
        elif declined:
            mid = f"Declined\nUsing IP Address: {ip(env['id'], email)}"
            right = f"Sent: {fts(sent, lang)}\nViewed: {fts(viewed, lang)}\nDeclined: {fts(declined[0], lang)}\n" \
                    f"Reason: {declined[1]}"
        else:
            mid, right = "", f"Sent: {fts(sent, lang)}"
        left += "\nElectronic Record and Signature Disclosure:\n    Accepted: " + fts(viewed, lang)
        srows.append([left, mid, right])
    story.append(D.table(srows, [70 * mm, 52 * mm, 52 * mm], font_size=7, grid=False))
    for label in ("In Person Signer Events", "Editor Delivery Events", "Agent Delivery Events",
                  "Intermediary Delivery Events", "Certified Delivery Events"):
        story.append(D.table([[label, "Signature", "Timestamp"]], [70 * mm, 52 * mm, 52 * mm], font_size=7,
                             grid=False))
    cc_rows = [["Carbon Copy Events", "Status", "Timestamp"]]
    for name, email in env["cc"]:
        cc_rows.append([f"{name}\n{email}\nSecurity Level: Email, Account Authentication (None)", "COPIED",
                        f"Sent: {fts(env['completed'], lang)}"])
    story.append(D.table(cc_rows, [70 * mm, 52 * mm, 52 * mm], font_size=7, grid=False))
    for label in ("Witness Events", "Notary Events"):
        story.append(D.table([[label, "Signature", "Timestamp"]], [70 * mm, 52 * mm, 52 * mm], font_size=7, grid=False))
    ev = [["Envelope Summary Events", "Status", "Timestamps"],
          ["Envelope Sent", "Hashed/Encrypted", fts(env["sent"], lang)]]
    if env["status"] == "Completed":
        ev += [["Certified Delivered", "Security Checked", fts(env["delivered"], lang)],
               ["Signing Complete", "Security Checked", fts(env["completed"], lang)],
               ["Completed", "Security Checked", fts(env["completed"], lang)]]
    else:
        ev += [["Envelope Declined", "Security Checked", fts(env["completed"], lang)]]
    story += [D.table(ev, [70 * mm, 52 * mm, 52 * mm], font_size=7, grid=False),
              D.table([["Payment Events", "Status", "Timestamps"]], [70 * mm, 52 * mm, 52 * mm], font_size=7, grid=False),
              D.table([["Electronic Record and Signature Disclosure", "", ""]], [70 * mm, 52 * mm, 52 * mm], font_size=7,
                      grid=False),
              PageBreak(), D.P("ELECTRONIC RECORD AND SIGNATURE DISCLOSURE", "h2"),
              D.P(f"Created on: {fts(dt.datetime(2019, 2, 14, 10, 31, 7), lang)}", "s"),
              D.P("Parties agreed to: " + ", ".join(s[0] for s in env["signers"]), "s"), Spacer(1, 3 * mm)]
    for para in DISCLOSURE:
        story.append(D.P(para, "j"))
    D.build_pdf(path, story, title="Certificate Of Completion", author="DocuSign", creator="DocuSign",
                margins=(16, 16, 16, 18), page_numbers="Page {p} of {n}")
    return path


DISCLOSURE = [
    "From time to time, Tulpwerk Software B.V. (we, us or Company) may be required by law to provide to you certain "
    "written notices or disclosures. Described below are the terms and conditions for providing to you such notices "
    "and disclosures electronically through the DocuSign system. Please read the information below carefully and "
    "thoroughly, and if you can access this information electronically to your satisfaction and agree to this "
    "Electronic Record and Signature Disclosure, please confirm your agreement by selecting the check-box next to "
    "'I agree to use electronic records and signatures' before clicking 'CONTINUE' within the DocuSign system.",
    "Getting paper copies. At any time, you may request from us a paper copy of any record provided or made "
    "available electronically to you by us. You will have the ability to download and print documents we send to you "
    "through the DocuSign system during and immediately after the signing session. Requests for paper copies can be "
    "sent to legal@tulpwerk.nl; we do not charge a fee.",
    "Withdrawing your consent. If you decide to receive notices and disclosures from us electronically, you may at "
    "any time change your mind and tell us that thereafter you want to receive required notices and disclosures only "
    "in paper format. To withdraw your consent, send an email to legal@tulpwerk.nl stating your name, email address "
    "and that you withdraw your consent, or decline to sign a document sent to you through the DocuSign system.",
    "Required hardware and software. The minimum system requirements for using the DocuSign system may change over "
    "time. The current requirements are a supported browser and operating system and an email account. Acknowledging "
    "your access and consent to receive and sign documents electronically: by selecting the check-box you confirm "
    "that you can access and read this disclosure and print or electronically save it for future reference.",
]


# ---------------------------------------------------------------- envelopes
SUBJ = {
    "initial_nl": ["Tulpwerk - {name} - Abonnementsovereenkomst, Orderformulier en Verwerkersovereenkomst",
                   "Ter ondertekening: contractstukken Tulpwerk {name}", "Graag uw handtekening: Tulpwerk x {name}",
                   "Contract Tulpwerk {name} {year}"],
    "initial_en": ["Tulpwerk - {name} - Subscription Agreement, Order Form and DPA",
                   "Please DocuSign: Tulpwerk contract documents {name}", "Tulpwerk x {name} - agreement for signature"],
    "upsell_nl": ["Orderformulier {of} - uitbreiding {name}", "Uitbreiding Tulpwerk {name} ({of})"],
    "upsell_en": ["Order Form {of} - expansion {name}"],
    "renewal_nl": ["Verlenging {name} - orderformulier {of}", "Tulpwerk verlenging {name} {year}"],
    "renewal_en": ["Renewal {name} - Order Form {of}"],
}
FN_SA = {"nl": ["Tulpwerk Abonnementsovereenkomst v{v}.pdf", "Abonnementsovereenkomst Tulpwerk - {short} (def).pdf",
                "Abonnementsovereenkomst_v{v}_{short}.pdf"],
         "en": ["Tulpwerk Subscription Agreement v{v} - {short}.pdf", "Subscription Agreement Tulpwerk v{v}.pdf"]}
FN_OF = {"nl": ["Orderformulier {of} {short}.pdf", "{of} {short}.pdf", "Orderformulier_{of}.pdf",
                "{of} {short} v2.pdf"],
         "en": ["Order Form {of} {short}.pdf", "{of}_{short}.pdf"]}
FN_DPA = {"nl": ["Verwerkersovereenkomst Tulpwerk - {short}.pdf", "Verwerkersovereenkomst_{short} (getekend).pdf",
                 "VWO Tulpwerk {short}.pdf"],
          "en": ["DPA Tulpwerk {short}.pdf", "Data Processing Agreement - {short}.pdf"]}


def timeline(env_key, signed, n_signers):
    """sent, viewed, signed timestamps per signer (local time), last signature on `signed` (customer) and Tulpwerk
    on the same or next business day."""
    r = R("tl", env_key)
    sent_day = signed - dt.timedelta(days=r.choice([0, 1, 1, 2, 3, 5, 7]))
    while sent_day.weekday() > 4:
        sent_day -= dt.timedelta(days=1)
    sent = dt.datetime(sent_day.year, sent_day.month, sent_day.day, r.randint(8, 16), r.randint(0, 59), r.randint(0, 59))
    cust_signed = dt.datetime(signed.year, signed.month, signed.day, r.randint(8, 17), r.randint(0, 59), r.randint(0, 59))
    if cust_signed <= sent:
        cust_signed = sent + dt.timedelta(minutes=r.randint(25, 240))
    viewed = sent + (cust_signed - sent) * r.uniform(0.05, 0.6)
    tw_signed = cust_signed + dt.timedelta(minutes=r.randint(12, 900))
    if tw_signed.hour < 8 or tw_signed.hour >= 19 or tw_signed.date() != cust_signed.date():
        nd = tw_signed.date() if tw_signed.hour < 8 else tw_signed.date() + dt.timedelta(days=1 if tw_signed.hour >= 19 else 0)
        while nd.weekday() > 4:
            nd += dt.timedelta(days=1)
        tw_signed = dt.datetime(nd.year, nd.month, nd.day, r.randint(8, 10), r.randint(0, 59), r.randint(0, 59))
    tw_viewed = cust_signed + (tw_signed - cust_signed) * r.uniform(0.1, 0.8)
    return sent, viewed.replace(microsecond=0), cust_signed, tw_viewed.replace(microsecond=0), tw_signed


def short_name(c):
    s = c["hubspot_name"]
    return s.replace("Stichting ", "").replace(" B.V.", "")


def pages_of(path):
    import re
    with open(path, "rb") as f:
        data = f.read()
    return len(re.findall(rb"/Type\s*/Page[^s]", data))


def envelope(row, only_dir=None):
    c = dict(CUST[row["customer"]])
    c["industry_nl"] = {"zorg": "zorg en welzijn", "kinderopvang": "kinderopvang", "retail": "retail",
                        "logistiek": "transport en logistiek", "horeca": "horeca en recreatie",
                        "facilitair": "facilitaire dienstverlening", "cultuur": "cultuur en evenementen"}[c["industry"]]
    lang = c["language"]
    signed = dd(row["signed"])
    kind = row["kind"]
    env_id = guid(row["id"], row["customer"])
    r = R("envsubj", row["id"])
    subj = r.choice(SUBJ[f"{kind}_{lang}"]).format(name=c["hubspot_name"] if r.random() < 0.6 else c["legal_name"],
                                                   of=row["id"], year=signed.year)
    folder = out(FOLDER, str(signed.year), D.fname(subj, 90) + f" ({env_id[:8]})")
    sent, viewed, cust_signed, tw_viewed, tw_signed = timeline(row["id"], signed, 2)
    dates = (cust_signed.date(), tw_signed.date())
    short = short_name(c)
    docs = []
    tw_signers = []
    ver = row["msa"]
    if kind == "initial":
        fn = r.choice(FN_SA[lang]).format(v=T.VERSION_LABEL[ver], short=short)
        p = build_sa(f"{folder}/{D.fname(fn)}", c, ver, env_id, signed, dates)
        docs.append((p, "Subscription Agreement", "tw01"))
        tw_signers.append("tw01")
    fn = r.choice(FN_OF[lang]).format(of=row["id"], short=short)
    p, tw = build_of(f"{folder}/{D.fname(fn)}", c, row, env_id, signed, dates)
    docs.append((p, "Order Form", tw))
    tw_signers.append(tw)
    if kind == "initial" and row["dpa"] == "true":
        fn = r.choice(FN_DPA[lang]).format(short=short)
        p, tw = build_dpa(f"{folder}/{D.fname(fn)}", c, env_id, signed, dates)
        docs.append((p, "DPA", tw))
        tw_signers.append(tw)
    sig = contact(c["code"], "sig")
    signers = [(cname(sig), sig["email"], sig["title"], sent, viewed, cust_signed, None)]
    for k, pid in enumerate(dict.fromkeys(tw_signers)):
        pp = PEOPLE[pid]
        signers.append((pp["name"], pp["email"], pp["title_en"], cust_signed, tw_viewed, tw_signed + dt.timedelta(minutes=2 * k), None))
    sender = sender_of(c, signed, kind)
    env = dict(id=env_id, subject=subj, status="Completed", docs=[(d[0], pages_of(d[0])) for d in docs],
               sender=sender, signers=signers, cc=[("Finance Tulpwerk", "finance@tulpwerk.nl")], sent=sent,
               delivered=viewed, completed=max(s[5] for s in signers),
               n_sig=sum(1 for d in docs for _ in (0, 1)))
    cert = build_certificate(f"{folder}/Summary.pdf", env, lang)
    for p, typ, tw in docs:
        DOCS.append(dict(path=p, envelope_id=env_id, envelope_subject=subj, status="completed", contract=row["id"],
                         customer=c["code"], doc_type=typ, language=lang, msa_version=T.VERSION_LABEL[ver],
                         signed_customer=cust_signed.isoformat(), signed_tulpwerk=tw_signed.isoformat(),
                         signer_customer=cname(sig), signer_tulpwerk=pname(tw), pages=pages_of(p)))
    DOCS.append(dict(path=cert, envelope_id=env_id, envelope_subject=subj, status="completed", contract=row["id"],
                     customer=c["code"], doc_type="Certificate of Completion", language="en", msa_version="",
                     signed_customer=cust_signed.isoformat(), signed_tulpwerk=tw_signed.isoformat(),
                     signer_customer=cname(sig), signer_tulpwerk="", pages=pages_of(cert)))
    return [d[0] for d in docs] + [cert]


def declined_dpa():
    """Hotel Am Stadtpark Münster: DPA sent separately on 22 Jul 2026 and declined on 24 Jul 2026."""
    c = dict(CUST["C131"])
    c["industry_nl"] = "horeca"
    env_id = guid("C131", "dpa-declined")
    subj = "Data Processing Agreement Tulpwerk - Hotel Am Stadtpark Münster"
    folder = out(FOLDER, "2026", D.fname(f"{subj} ({env_id[:8]})"))
    sig = contact("C131", "sig")
    p, _ = build_dpa(f"{folder}/Data Processing Agreement - Hotel Am Stadtpark.pdf", c, env_id, dt.date(2026, 7, 22),
                     (dt.date(2026, 7, 22), dt.date(2026, 7, 22)), signed_ok=False)
    sent = dt.datetime(2026, 7, 22, 14, 6, 51)
    viewed = dt.datetime(2026, 7, 23, 9, 41, 12)
    declined = (dt.datetime(2026, 7, 24, 11, 17, 3),
                "Wir benötigen den AVV auf Deutsch (Muster unseres Datenschutzbeauftragten). Bitte deutsche Fassung senden.")
    env = dict(id=env_id, subject=subj, status="Declined", docs=[(p, pages_of(p))], sender="tw14",
               signers=[(cname(sig), sig["email"], sig["title"], sent, viewed, None, declined),
                        (pname("tw14"), PEOPLE["tw14"]["email"], PEOPLE["tw14"]["title_en"], sent, sent, None, None)],
               cc=[("Finance Tulpwerk", "finance@tulpwerk.nl")], sent=sent, delivered=viewed, completed=declined[0],
               n_sig=0)
    cert = build_certificate(f"{folder}/Summary.pdf", env, "en")
    for path, typ in ((p, "DPA (unsigned)"), (cert, "Certificate of Completion")):
        DOCS.append(dict(path=path, envelope_id=env_id, envelope_subject=subj, status="declined", contract="",
                         customer="C131", doc_type=typ, language="en", msa_version="", signed_customer="",
                         signed_tulpwerk="", signer_customer=cname(sig), signer_tulpwerk="", pages=pages_of(path)))
    return [p, cert]


def run(only=None):
    paths = []
    for row in sorted(CONTRACTS, key=lambda x: (x["signed"], x["id"])):
        if only and row["id"] not in only:
            continue
        paths += envelope(row)
    if not only or "C131-declined" in only:
        paths += declined_dpa()
    return paths
