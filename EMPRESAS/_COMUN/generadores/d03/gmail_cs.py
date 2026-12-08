"""eva.meijer@tulpwerk.nl: escalations, notices, renewal reminders, QBR invitations, weekly CS updates."""
import datetime as dt
import os
from decimal import Decimal

from .base import (D, CUST, DEALS, INV, R, dd, money, contact, cname, pname, first, d_nl, d_en_long, eur, nick,
                   signature_block, P0, P1, MAAND)
from .gmail import Thread, P_, FIN, lt

EVA = "tw07"


def bd(d):
    while d.weekday() > 4:
        d += dt.timedelta(days=1)
    return d


def eemhorst():
    s_, a_ = contact("C001", "sig"), contact("C001", "adm")
    th = Thread("Roosters worden niet gepubliceerd", kind="escalatie", ref="C001")
    th.add((cname(a_), a_["email"]), [P_("tw08")], lt(dt.date(2026, 6, 4), 8, 12),
           f"Thijs,\n\nSinds gisteravond kunnen we op zes locaties de roosters voor volgende week niet publiceren. De "
           f"knop doet niets en er staat 'fout bij toeslagregel'. Dit is urgent, de medewerkers moeten vandaag hun rooster "
           f"hebben.\n\n{a_['first_name']}\n{a_['title']}\nZorggroep Eemhorst", cc=[(cname(s_), s_["email"]), P_(EVA)])
    th.add(P_("tw08"), [(cname(a_), a_["email"])], lt(dt.date(2026, 6, 4), 8, 47),
           f"Beste {a_['first_name']},\n\nWe zitten erbovenop, support heeft de oorzaak gevonden (de nieuwe toeslagregel "
           f"voor zondagnachten). Vanmiddag om 15:00 staat een fix live; ik bel je zodra jullie weer kunnen publiceren.\n\n"
           f"Met vriendelijke groet,\n\n" + signature_block("tw08"), cc=[(cname(s_), s_["email"]), P_(EVA)])
    th2 = Thread("Tulpwerk - zo kan het niet langer", kind="escalatie", ref="C001", fact="T01")
    th2.add((cname(s_), s_["email"]), [P_(EVA)], lt(dt.date(2026, 7, 1), 21, 14),
            f"Mevrouw Meijer,\n\nIn juni hebben wij twee keer meegemaakt dat onze planning dagenlang niet goed werkte, de "
            f"tweede keer midden in de zomerplanning. Mijn teamleiders hebben avonden met Excel gewerkt. Zo kan het niet "
            f"langer. Wij oriënteren ons op alternatieven en ik wil voor de verlenging per 1 september een gesprek op "
            f"bestuursniveau.\n\nMet vriendelijke groet,\n\n{cname(s_)}\n{s_['title']}\nStichting Zorggroep Eemhorst",
            cc=[P_("tw08")])
    th2.add(P_(EVA), [(cname(s_), s_["email"])], lt(dt.date(2026, 7, 2), 9, 3),
            f"Beste mevrouw {s_['last_name']},\n\nDank voor uw openheid. Ik begrijp uw frustratie volledig en wil graag met u "
            f"en onze CTO Joost Bakker in gesprek over wat er is gebeurd en wat wij hebben veranderd. Mag ik u voorstellen "
            f"om in augustus een afspraak te maken, ruim voor de verlengingsdatum?\n\nMet vriendelijke groet,\n\n"
            + signature_block(EVA), cc=[P_("tw08"), P_("tw02")])
    th2.add((cname(s_), s_["email"]), [P_(EVA)], lt(dt.date(2026, 7, 6), 14, 30),
            "Akkoord, plan maar in voor de tweede helft van augustus. Onze controller schuift aan.\n\n" + s_["first_name"],
            cc=[P_("tw08")])
    th3 = Thread("Uitnodiging: verlengingsgesprek Tulpwerk 20 augustus", kind="verlenging", ref="C001", fact="T01")
    th3.add(P_("tw08"), [(cname(s_), s_["email"]), (cname(a_), a_["email"])], lt(dt.date(2026, 7, 28), 10, 0),
            "Beste allen,\n\nHierbij de uitnodiging voor het verlengingsgesprek op donderdag 20 augustus om 13:00 via Zoom. "
            "Van onze kant schuiven Eva Meijer, Joost Bakker en ik aan.\n\nMet vriendelijke groet,\n\n" + signature_block("tw08"),
            cc=[P_(EVA)])
    th4 = Thread("Samenvatting verlengingsgesprek 20-08", kind="verlenging", ref="C001", fact="T01")
    th4.add(P_("tw08"), [(cname(s_), s_["email"])], lt(dt.date(2026, 8, 21), 9, 30),
            "Beste mevrouw " + s_["last_name"] + ",\n\nDank voor het goede gesprek. Samengevat:\n\n- verlenging voor 24 maanden "
            "per 1 september 2026\n- 1.900 gebruikers, Enterprise met Urenregistratie, Verlofbeheer, Salariskoppeling en "
            "Premium Support\n- 5% korting op de geïndexeerde prijs; de prijzen staan vast voor 24 maanden\n- jaarlijkse "
            "facturatie vooraf per 1 september, betaling per overschrijving\n\nHet orderformulier ontvangt u via DocuSign.\n\n"
            "Met vriendelijke groet,\n\n" + signature_block("tw08"), cc=[P_(EVA), (cname(contact("C001", "fin")), contact("C001", "fin")["email"])])
    th4.add((cname(s_), s_["email"]), [P_("tw08")], lt(dt.date(2026, 8, 27), 16, 2),
            "Getekend. Wij rekenen op een rustiger najaar.\n\n" + s_["first_name"], cc=[P_(EVA)])


def duinrand():
    s_, f_ = contact("C080", "sig"), contact("C080", "adm")
    th = Thread("Opzegging overeenkomst Tulpwerk", kind="opzegging", ref="C080", fact="T06")
    th.add((cname(s_), s_["email"]), [P_(EVA)], lt(dt.date(2026, 6, 12), 9, 44),
           f"Geachte mevrouw Meijer,\n\nHierbij zeggen wij de overeenkomst met Tulpwerk Software B.V. op tegen het einde van "
           f"de lopende contractperiode, 31 augustus 2026. Duinrand Hotels gaat over op de roostermodule van het HR-pakket "
           f"dat de hele groep gaat gebruiken.\n\nWilt u de ontvangst van deze opzegging bevestigen en ons laten weten hoe "
           f"wij onze gegevens kunnen exporteren?\n\nMet vriendelijke groet,\n\n{cname(s_)}\n{s_['title']}\nDuinrand Hotels B.V.\n"
           f"Noordwijk", cc=[(cname(f_), f_["email"])])
    th.add(P_("tx05"), [(cname(s_), s_["email"])], lt(dt.date(2026, 6, 15), 10, 20),
           f"Geachte heer {s_['last_name']},\n\nHierbij bevestigen wij de ontvangst van uw opzegging per 31 augustus 2026. De "
           f"opzegging is tijdig ontvangen. Wij vinden het jammer dat u vertrekt en plannen graag een kort exitgesprek om de "
           f"export van uw gegevens te regelen.\n\nMet vriendelijke groet,\n\n" + signature_block("tx05"),
           cc=[P_(EVA), (cname(f_), f_["email"])])


def renewal_reminders():
    """CSMs send a reminder about 100 days before the term end; Eva is in cc."""
    for d in DEALS:
        if d["pipeline"] != "Renewals" or not d["customer"] or not d["renewal_date"]:
            continue
        rd = dd(d["renewal_date"])
        send = bd(rd - dt.timedelta(days=100))
        if not (P0 <= send <= P1) or d["customer"] in ("C080",):
            continue
        code = d["customer"]
        c = CUST[code]
        r = R("rrem", d["id"])
        if r.random() > 0.55 and code not in ("C001", "C004", "C043", "C091", "C090", "C092", "C035", "C085"):
            continue
        nl = c["language"] == "nl"
        s_ = contact(code, "sig")
        owner = d["owner"]
        th = Thread(f"Verlenging Tulpwerk per {d_nl(rd)}" if nl else f"Tulpwerk renewal on {d_en_long(rd)}",
                    lang="nl" if nl else "en", kind="verlengingsbericht", ref=code)
        th.add(P_(owner), [(cname(s_), s_["email"])], lt(send, 10, r.randint(0, 59)),
               (f"Beste {s_['first_name']},\n\nJullie overeenkomst met Tulpwerk wordt per {d_nl(rd)} stilzwijgend verlengd "
                f"met twaalf maanden. Bij de verlenging herberekenen we het aantal gebruikers en passen we de jaarlijkse "
                f"indexatie toe zoals in de overeenkomst staat.\n\nIk plan graag een kort gesprek om het afgelopen jaar door te "
                f"nemen en te horen wat er bij jullie speelt. Past een van de volgende momenten?\n\nMet vriendelijke groet,\n\n"
                if nl else
                f"Dear {s_['first_name']},\n\nYour agreement with Tulpwerk renews automatically on {d_en_long(rd)} for twelve "
                f"months. At renewal we recount the users and apply the annual indexation as per the agreement.\n\nI'd like to "
                f"schedule a short review call.\n\nKind regards,\n\n") + signature_block(owner, c["language"]), cc=[P_(EVA)])
        if r.random() < 0.6:
            th.add((cname(s_), s_["email"]), [P_(owner)], lt(bd(send + dt.timedelta(days=r.randint(1, 6))), 9, r.randint(0, 59)),
                   r.choice(["Dank voor het bericht. Donderdagmiddag past goed.", "Prima, plan maar iets in.",
                             "Helder. Onze controller schuift ook aan."]) if nl else "Thanks, Thursday afternoon works.",
                   cc=[P_(EVA)])


def het_baken():
    s_ = contact("C004", "sig")
    inv = next(i for i in INV if i["customer"] == "C004" and i["created"] == "2026-10-01")
    th = Thread(f"Factuur {inv['number']} - indexatie", kind="klacht", ref="C004", fact="T26")
    th.add((cname(s_), s_["email"]), [P_("tw08")], lt(dt.date(2026, 10, 5), 13, 41),
           f"Beste Thijs,\n\nTot onze verbazing staat op de jaarfactuur van 1 oktober toch weer een indexatie. In ons "
           f"gesprek van 10 september zei je letterlijk dat jullie de indexatie dit jaar achterwege zouden laten. Op basis "
           f"daarvan hebben wij niet opgezegd. Graag een gecorrigeerde factuur.\n\nMet vriendelijke groet,\n\n{cname(s_)}\n"
           f"{s_['title']}\nStichting Woonzorgcentrum Het Baken", cc=[P_(EVA)])
    th.add(P_("tw08"), [(cname(s_), s_["email"])], lt(dt.date(2026, 10, 6), 10, 2),
           f"Beste {s_['first_name']},\n\nDank voor je bericht. Ik heb in het gesprek aangegeven dat ik het intern zou "
           f"bespreken; ik begrijp dat dat anders is overgekomen. Ik leg het nu voor aan Eva en onze VP Sales en kom deze "
           f"week bij je terug.\n\nMet vriendelijke groet,\n\n" + signature_block("tw08"), cc=[P_(EVA)])
    th.add(P_(EVA), [P_("tw05")], lt(dt.date(2026, 10, 6), 11, 30),
           "Lotte, zie hieronder. Contract staat indexatie toe, maar Thijs heeft het in de call vrij stellig gezegd (staat "
           "in de opname). Ik zou voorstellen om de indexatie dit jaar te crediteren uit goodwill. Jouw call.\n\nEva",
           fwd=True, subject=f"Fwd: Factuur {inv['number']} - indexatie")


def escalations():
    for code, d0, subj, body in [
        ("C063", dt.date(2026, 11, 3), "Responstijden support",
         "Eva,\n\nIn oktober hebben we drie keer meer dan een dag moeten wachten op een reactie op een ticket met hoge "
         "prioriteit. Ons contract loopt in februari af en ik moet de directie adviseren. Ik verwacht verbetering.\n\n{n}"),
        ("C091", dt.date(2026, 11, 12), "Export salarisadministratie mist toeslaguren",
         "Thijs,\n\nDe export naar onze salarisadministratie mist sinds de laatste update de toeslaguren. Onze loonrun is "
         "op 20 november. Graag met spoed.\n\n{n}"),
        ("C083", dt.date(2026, 11, 18), "Inloggen nieuwe medewerkers lukt niet",
         "Hallo,\n\nNieuwe medewerkers kunnen sinds maandag niet inloggen via onze Microsoft-accounts. Oude medewerkers wel. "
         "Wie kan ons helpen?\n\n{n}"),
        ("C022", dt.date(2026, 11, 20), "Koppeling ONS valt uit",
         "Beste,\n\nDe koppeling met ons ECD valt elke nacht uit, waardoor de diensten van de wijkteams niet goed doorkomen. "
         "Al een week. Wij willen dit opgelost hebben voor onze verlenging in maart.\n\n{n}")]:
        c = CUST[code]
        a_ = contact(code, "adm" if code != "C063" else "sig")
        csm = c["csm"]
        th = Thread(subj, kind="escalatie", ref=code)
        th.add((cname(a_), a_["email"]), [P_(csm if code != "C063" else EVA)], lt(d0, 9, R("esc", code).randint(0, 59)),
               body.format(n=f"{cname(a_)}\n{a_['title']}\n{c['legal_name']}"), cc=[P_(EVA)] if code != "C063" else [P_(csm)])
        th.add(P_(csm), [(cname(a_), a_["email"])], lt(d0, 14, R("esc2", code).randint(0, 59)),
               f"Beste {a_['first_name']},\n\nDank voor je bericht. Ik heb het met hoge prioriteit bij ons supportteam "
               f"neergelegd en houd je dagelijks op de hoogte.\n\nMet vriendelijke groet,\n\n" + signature_block(csm),
               cc=[P_(EVA), P_("tw12")])
    # Wachtpost: question about the end date of the contract
    a_ = contact("C091", "sig")
    th = Thread("Einddatum contract", kind="verlenging", ref="C091", fact="T15")
    th.add((cname(a_), a_["email"]), [P_("tw08")], lt(dt.date(2026, 11, 23), 16, 8),
           f"Thijs,\n\nZoals besproken in de QBR: kun je bevestigen wanneer ons contract afloopt? Wij gaan uit van 31 "
           f"december 2026 (36 maanden vanaf januari 2024). We willen tijdig weten waar we aan toe zijn.\n\n{cname(a_)}\n"
           f"Wachtpost Beveiliging B.V.", cc=[P_(EVA)])
    th.add(P_("tw08"), [(cname(a_), a_["email"])], lt(dt.date(2026, 11, 24), 11, 10),
           f"Beste {a_['first_name']},\n\nIn ons CRM staat als einddatum 31 maart 2027. Ik laat het voor de zekerheid nog "
           f"even nakijken door onze juridische afdeling.\n\nMet vriendelijke groet,\n\n" + signature_block("tw08"), cc=[P_(EVA)])


def weekly():
    d = P0
    k = 0
    while d <= P1:
        if d.weekday() == 4:
            k += 1
            r = R("wk", d)
            open_esc = r.randint(2, 7)
            th = Thread(f"CS weekupdate week {d.isocalendar()[1]}", kind="intern")
            th.add(P_(EVA), [P_("tw01"), P_("tw05")], lt(d, 16, r.randint(0, 40)),
                   f"Hoi Sanne en Lotte,\n\nKorte update CS deze week:\n\n- Open escalaties: {open_esc}\n- Verlengingen deze "
                   f"maand: zie #renewals\n- NPS-reacties: {r.randint(4, 19)} (gemiddeld {r.randint(30, 55)})\n- Aandacht: "
                   + r.choice(["Eemhorst (verlenging)", "Duinrand (exit)", "Verbeek (betwist verlenging)", "Venlo Fulfilment",
                               "Wachtpost", "onboarding Kleine Reus", "Hoge Veluwe (betaling)", "geen bijzonderheden"])
                   + "\n\nGroet,\nEva", cc=[P_("tw08"), P_("tx04"), P_("tx05")])
        d += dt.timedelta(days=1)


def qbr_invites():
    from . import drive
    from .drive import QBR_ACCOUNTS
    for code in QBR_ACCOUNTS:
        if code == "C024":
            continue
        c = CUST[code]
        s_ = contact(code, "sig")
        for q, d0 in ((2, dt.date(2026, 7, 8)), (3, dt.date(2026, 10, 7))):
            r = R("qinv", code, q)
            dd_ = bd(d0 + dt.timedelta(days=r.randint(0, 12)))
            th = Thread(f"Kwartaalreview Q{q} {c['hubspot_name']}", kind="qbr", ref=code)
            att = [x["path"] for x in drive.INDEX if x["kind"] == f"QBR Q{q}" and x["customer"] == code]
            th.add(P_(c["csm"]), [(cname(s_), s_["email"])], lt(dd_, 11, r.randint(0, 59)),
                   f"Beste {s_['first_name']},\n\nIn de bijlage de presentatie van onze kwartaalreview. Fijn dat we "
                   f"de cijfers samen konden doornemen.\n\nMet vriendelijke groet,\n\n" + signature_block(c["csm"]), cc=[P_(EVA)],
                   attach=[(os.path.basename(att[0]), open(att[0], "rb").read(), "application/pdf")] if att else ())


def build():
    eemhorst()
    duinrand()
    renewal_reminders()
    het_baken()
    escalations()
    weekly()
    qbr_invites()
