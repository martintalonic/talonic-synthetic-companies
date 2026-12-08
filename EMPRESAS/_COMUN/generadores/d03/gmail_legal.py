"""milan.vandijk@tulpwerk.nl: indexation announcements, DPA Münster, Verbeek, De Kroon, Traunsee, external counsel."""
import datetime as dt
from decimal import Decimal

from .base import (D, CUST, IDX, INV, CONTRACTS_BY, R, dd, money, contact, cname, pname, d_nl, d_nl_long, d_en_long,
                   eur, signature_block, P0, P1, MAAND, EMP)
from .gmail import Thread, P_, FIN, lt

MILAN = "tw14"
SKIP = {("C002", "2026-07-01"), ("C041", "2026-09-01"), ("C130", "2026-10-01"), ("C090", "2026-11-01")}


def bd(d):
    while d.weekday() > 4:
        d += dt.timedelta(days=1)
    return d


def indexation_letters():
    """Announcement about 35 days before each anniversary, from the 'Indexatie 2026' list (so the same gaps)."""
    for s in IDX:
        a = s["anniversary"]
        if not ("2026-06-01" <= a <= "2026-12-01") or (s["customer"], a) in SKIP:
            continue
        code = s["customer"]
        c = CUST[code]
        if not c["status"].startswith("active") and code not in ("C080",):
            continue
        if s["negotiated"] == "true" or (s["fixed_until"] and s["fixed_until"] > a and code != "C100") or code == "C042":
            continue
        ad = dd(a)
        send = bd(ad - dt.timedelta(days=35))
        if send > P1:
            continue
        nl = c["language"] == "nl"
        f_ = contact(code, "fin")
        s_ = contact(code, "sig")
        ser = "consumentenprijsindex (CPI)" if s["index_series"] == "cpi" else "cao-lonen per uur (CBS)"
        ser_en = "consumer price index (CPI)" if s["index_series"] == "cpi" else "CBS collectively agreed wages index"
        pct = Decimal(s["index_pct"])
        ver = {"2023": "2023.1"}.get(c["msa_version"], c["msa_version"])
        applied = pct if c["msa_version"] != "2025" else min(pct, Decimal("4.0"))
        r = R("idxl", code, a)
        th = Thread(f"Aankondiging indexatie per {d_nl(ad)}" if nl else f"Price indexation as of {d_en_long(ad)}",
                    lang="nl" if nl else "en", kind="indexatie", ref=code,
                    fact={"C100": "T12", "C140": "T11"}.get(code, ""))
        th.add(P_(MILAN), [(cname(s_), s_["email"])], lt(send, 9, r.randint(0, 59)),
               (f"Geachte {s_['first_name']} {s_['last_name']},\n\nOp grond van artikel 8 van de Abonnementsovereenkomst "
                f"Tulpwerk (versie {ver}) worden de vergoedingen jaarlijks per de verjaardag van de ingangsdatum "
                f"geïndexeerd. Per {d_nl(ad)} bedraagt de indexatie {D.num(applied, 1)}%, gebaseerd op de jaarmutatie van de "
                f"{ser} over {MAAND[int(s['index_month'][5:]) - 1]} {s['index_month'][:4]}.\n\nDe nieuwe tarieven ziet u terug "
                f"op de eerstvolgende factuur. Voor vragen kunt u contact opnemen met uw customer success manager, "
                f"{pname(c['csm'])}.\n\nMet vriendelijke groet,\n\n" if nl else
                f"Dear {s_['first_name']} {s_['last_name']},\n\nUnder article 8 of the Tulpwerk Subscription Agreement "
                f"(version {ver}) the fees are indexed annually on the anniversary of the effective date. As of "
                f"{d_en_long(ad)} the indexation is {applied:.1f}%, based on the year-on-year change of the {ser_en} for "
                f"{s['index_month']}.\n\nThe new rates will appear on your next invoice. For questions please contact your "
                f"customer success manager, {pname(c['csm'])}.\n\nKind regards,\n\n") + signature_block(MILAN, c["language"]),
               cc=[(cname(f_), f_["email"]), FIN])
        if code == "C140":
            th.add((cname(f_), f_["email"]), [P_(MILAN)], lt(dt.date(2026, 9, 14), 10, 5),
                   "Dear Mr van Dijk,\n\nOur June invoice shows an increase of 4.1%. Could you explain how this was "
                   "calculated? We would like to understand the basis.\n\nKind regards,\n\n" + cname(f_) +
                   "\nSeniorenresidenz Traunsee GmbH", fact="T11")
            th.add(P_(MILAN), [(cname(f_), f_["email"])], lt(dt.date(2026, 9, 15), 14, 22),
                   f"Dear {f_['first_name']},\n\nThe indexation follows article 8 of the Subscription Agreement version "
                   f"2023.1: the CBS collectively agreed wages index for April 2026, which was 4.1%. I hope this clarifies "
                   f"the invoice.\n\nKind regards,\n\n" + signature_block(MILAN, "en"), fact="T11")


def munster():
    s_ = contact("C131", "sig")
    th = Thread("Data Processing Agreement Tulpwerk", lang="en", kind="dpa", ref="C131", fact="T21")
    th.add(P_(MILAN), [(cname(s_), s_["email"])], lt(dt.date(2026, 7, 22), 14, 10),
           f"Dear {s_['first_name']},\n\nFollowing the kick-off, I have sent you our Data Processing Agreement as a separate "
           f"DocuSign envelope. It is our standard agreement under Article 28 GDPR, with the list of sub-processors in "
           f"Annex C.\n\nKind regards,\n\n" + signature_block(MILAN, "en"))
    th.add((cname(s_), s_["email"]), [P_(MILAN)], lt(dt.date(2026, 7, 24), 11, 20),
           "Sehr geehrter Herr van Dijk,\n\nunser Datenschutzbeauftragter hat Ihren DPA geprüft. Wir benötigen einen "
           "Auftragsverarbeitungsvertrag in deutscher Sprache, idealerweise auf Basis unseres Konzernmusters, das ich "
           "beifüge. Den englischen Vertrag habe ich deshalb in DocuSign abgelehnt.\n\nMit freundlichen Grüßen\n\n"
           f"{cname(s_)}\nGeschäftsführung\nHotel Am Stadtpark Münster GmbH",
           attach=[("AVV Muster Hotelgruppe 2025.pdf", D.pdf_bytes([D.P("Vertrag zur Auftragsverarbeitung (Muster)", "h1"),
                                                                    D.P("gemäß Art. 28 DSGVO", "n"),
                                                                    D.P("§ 1 Gegenstand und Dauer des Auftrags", "h3"),
                                                                    D.P("Der Auftragnehmer verarbeitet personenbezogene Daten im Auftrag "
                                                                        "des Auftraggebers ...", "j"),
                                                                    D.P("§ 2 Weisungsbefugnis", "h3"),
                                                                    D.P("Der Auftragnehmer verarbeitet die Daten ausschließlich im "
                                                                        "Rahmen der dokumentierten Weisungen ...", "j")],
                                                                   title="AVV Muster", author="Hotelgruppe"))])
    th.add(P_(MILAN), [(cname(s_), s_["email"])], lt(dt.date(2026, 7, 27), 9, 55),
           f"Dear {s_['first_name']},\n\nThank you. I will review your template and come back with a German version that "
           f"fits our processing. Until then our standard data protection terms in article 11 of the Subscription "
           f"Agreement apply.\n\nKind regards,\n\n" + signature_block(MILAN, "en"))


def verbeek():
    s_, f_ = contact("C043", "sig"), contact("C043", "fin")
    th = Thread("Opzegging Tulpwerk", kind="opzegging", ref="C043", fact="T16")
    th.add((cname(s_), s_["email"]), [P_("tx04")], lt(dt.date(2026, 8, 20), 16, 44),
           "Beste Mehmet,\n\nHierbij zeggen wij de overeenkomst met Tulpwerk op per 30 september 2026, het einde van de "
           "contractperiode van drie jaar. Wij gaan het roosteren onderbrengen bij ons kassasysteem.\n\nMet vriendelijke "
           f"groet,\n\n{cname(s_)}\n{s_['title']}\nVerbeek Mode B.V.", cc=[P_("tw07")])
    th.add(P_("tx04"), [P_(MILAN)], lt(dt.date(2026, 8, 21), 9, 30),
           "Milan, kun jij hier even naar kijken? Ik heb de deal op closed lost gezet maar volgens mij is de opzegtermijn "
           "2 maanden.\n\nMehmet", fwd=True, subject="Fwd: Opzegging Tulpwerk")
    th2 = Thread("Uw opzegging van 20 augustus 2026", kind="opzegging", ref="C043", fact="T16")
    letter = D.pdf_bytes([D.P("Tulpwerk Software B.V.", "h2"), D.P(f"{EMP['address']}, {EMP['postcode']} {EMP['city']}", "s"),
                          D.P(f"Verbeek Mode B.V.\nt.a.v. {cname(s_)}\n{CUST['C043']['street']}\n{CUST['C043']['postcode']} "
                              f"{CUST['C043']['city']}", "n"),
                          D.P("Utrecht, 26 augustus 2026", "n"), D.P("Betreft: uw opzegging van 20 augustus 2026", "b"),
                          D.P(f"Geachte {s_['first_name']} {s_['last_name']},", "n"),
                          D.P("Op 20 augustus 2026 ontvingen wij uw opzegging van de overeenkomst per 30 september 2026. "
                              "Op grond van artikel 9.2 van de Abonnementsovereenkomst (versie 2023.1) wordt de "
                              "overeenkomst na de initiële looptijd stilzwijgend verlengd met twaalf maanden, tenzij uiterlijk "
                              "twee maanden vóór het einde van de lopende periode wordt opgezegd. De opzegging had ons dus "
                              "uiterlijk 31 juli 2026 moeten bereiken.", "j"),
                          D.P("Uw opzegging geldt daarom tegen 30 september 2027 (artikel 9.3). De overeenkomst loopt tot "
                              "die datum door en de jaarfactuur per 1 oktober 2026 wordt zoals gebruikelijk verstuurd. "
                              "Wij zijn bereid te kijken naar het aantal gebruikers bij de herberekening.", "j"),
                          D.P("Met vriendelijke groet,", "n"), D.P("mr. Milan van Dijk\nBedrijfsjurist contracten", "n")],
                         title="Brief Verbeek", author="Milan van Dijk")
    th2.add(P_(MILAN), [(cname(s_), s_["email"])], lt(dt.date(2026, 8, 26), 11, 15),
            f"Geachte {s_['first_name']} {s_['last_name']},\n\nIn de bijlage onze reactie op uw opzegging van 20 augustus.\n\n"
            f"Met vriendelijke groet,\n\n" + signature_block(MILAN), cc=[P_("tx04"), P_("tw07")],
            attach=[("Brief Verbeek Mode - opzegging 26-08-2026.pdf", letter, "application/pdf")])
    th2.add((cname(s_), s_["email"]), [P_(MILAN)], lt(dt.date(2026, 8, 28), 14, 3),
            "Geachte heer Van Dijk,\n\nWij zijn het hier niet mee eens. Wij hebben nooit begrepen dat het contract na drie "
            "jaar automatisch een jaar doorloopt, en in de praktijk gebruiken wij Tulpwerk vanaf oktober niet meer. Wij "
            "zullen geen nieuwe jaarfactuur betalen.\n\n" + cname(s_), cc=[P_("tx04")])
    th3 = Thread("Advies opzegging Verbeek Mode", kind="advocaat", ref="C043", fact="T16")
    th3.add(P_(MILAN), [("mr. S. Kroon", "s.kroon@kroonlegal.nl")], lt(dt.date(2026, 8, 31), 10, 0),
            "Sander,\n\nKorte vraag: klant met AV-versie 2023.1 zegt op 20/8 op tegen 30/9, termijn 2 maanden. Klant zegt de "
            "verlenging niet te kennen. AV zijn bij het eerste contract via DocuSign meegetekend (B2B). Sterk genoeg om de "
            "jaarfactuur te innen?\n\nMilan")
    th3.add(("mr. S. Kroon", "s.kroon@kroonlegal.nl"), [P_(MILAN)], lt(dt.date(2026, 9, 2), 17, 12),
            "Milan,\n\nB2B, AV ondertekend en de stilzwijgende verlenging is duidelijk geformuleerd: jullie positie is goed. "
            "Wel aan te raden om een schikking aan te bieden (bijvoorbeeld minder gebruikers) om een procedure te "
            "voorkomen. Declaratie volgt.\n\nSander Kroon\nKroon Legal Advocaten")


def kroon():
    s_ = contact("C100", "sig")
    inv = next(i for i in INV if i["customer"] == "C100" and i["created"] == "2026-10-01")
    th = Thread(f"Factuur {inv['number']} - prijsverhoging?", kind="klacht", ref="C100", fact="T12")
    th.add((cname(s_), s_["email"]), [FIN, P_(MILAN)], lt(dt.date(2026, 10, 14), 11, 2),
           f"Geachte heer/mevrouw,\n\nOp de factuur van 1 oktober zijn de prijzen verhoogd. In ons orderformulier van 2024 "
           f"staat dat de prijzen vast zijn gedurende de initiële looptijd van 36 maanden, dus tot 1 oktober 2027. Graag "
           f"een creditnota.\n\nMet vriendelijke groet,\n\n{cname(s_)}\n{s_['title']}\nTheater- en Congrescentrum De Kroon")
    th.add(P_(MILAN), [(cname(s_), s_["email"])], lt(dt.date(2026, 10, 16), 9, 40),
           f"Geachte {s_['first_name']} {s_['last_name']},\n\nU heeft gelijk: in het orderformulier is een vaste prijs tot "
           f"1 oktober 2027 afgesproken. Onze financiële afdeling stuurt u een creditnota voor het verschil.\n\nMet "
           f"vriendelijke groet,\n\n" + signature_block(MILAN), cc=[FIN, P_("tw04")])
    th.add(FIN, [(cname(s_), s_["email"])], lt(dt.date(2026, 10, 20), 15, 30),
           "Beste " + s_["first_name"] + ",\n\nDe creditnota is vandaag aangemaakt en verrekend met uw klantsaldo; u "
           "ontvangt hem per e-mail.\n\nMet vriendelijke groet,\n\nRuben Janssen\nFinancieel controller | Tulpwerk", cc=[P_(MILAN)])


def redlines():
    from .base import PROSPECTS
    for p in PROSPECTS:
        r = R("redl", p["name"])
        if p["name"] not in ("Retailgroep Vermeer", "Zorggroep Noorderbreedte", "Thuiszorg Oost-Brabant"):
            continue
        nm = r.choice(["mr. L. Vos-Hartman", "mr. J. Ploeg", "mr. drs. A. de Ruiter"])
        to = (nm, "legal@" + p["domain"])
        d0 = bd(dt.date(2026, r.randint(9, 11), r.randint(1, 20)))
        th = Thread(f"Opmerkingen abonnementsovereenkomst Tulpwerk - {p['name']}", kind="contractreview", ref=p["name"])
        th.add(to, [P_(MILAN)], lt(d0, 10, 30),
               "Geachte heer Van Dijk,\n\nNamens onze cliënt stuur ik u onze opmerkingen bij de abonnementsovereenkomst:\n\n"
               "1. Art. 8: wij willen een maximum op de indexatie van 3%.\n2. Art. 9.2: opzegtermijn één maand in plaats van "
               "twee.\n3. Art. 14: aansprakelijkheid verhogen naar twee jaarvergoedingen.\n4. Verwerkersovereenkomst: "
               "meldplicht datalekken 12 uur.\n\nGraag uw reactie.\n\nMet vriendelijke groet,\n\n" + nm)
        th.add(P_(MILAN), [to], lt(bd(d0 + dt.timedelta(days=4)), 16, 5),
               "Geachte collega,\n\nDank voor uw opmerkingen. Ad 1: akkoord met een maximum van 4%, zoals in onze versie "
               "2025. Ad 2: wij handhaven twee maanden. Ad 3: wij kunnen naar één jaarvergoeding, maximaal € 500.000. Ad 4: "
               "24 uur is onze standaard en sluit aan op de AVG-termijn van 72 uur voor de verwerkingsverantwoordelijke.\n\n"
               "Met vriendelijke groet,\n\n" + signature_block(MILAN), cc=[P_(p["owner"])])


def build():
    indexation_letters()
    munster()
    verbeek()
    kroon()
    redlines()
