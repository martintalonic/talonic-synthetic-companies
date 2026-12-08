"""Noise in the mailboxes (about 10 %): newsletters of fictional associations and trade fairs, tool-dealer promotions,
the tax advisor's client letter, internal IT notices, spam/phishing (Junk-E-Mail) and out-of-office replies."""
import datetime as dt

from .base import V, supplier, person, dd, hnum, rng, DOC_FROM, DOC_TO, mon_de, is_bd, MONTHS_DE
from .outlook import kv, A, send, at, DOMAIN

MB = {k: f"{n}@{DOMAIN}" for k, n in [("kv02", "sabine.vogt"), ("kv03", "joerg.hofmann"), ("kv04", "melanie.schroeder"),
                                     ("kv05", "thomas.becker"), ("kv06", "katrin.wagner"), ("kv07", "florian.neumann"),
                                     ("kv10", "petra.lange")]}


def months():
    y, m = DOC_FROM.year, DOC_FROM.month
    while (y, m) <= (DOC_TO.year, DOC_TO.month):
        yield y, m
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def bday(y, m, n, key):
    d_ = dt.date(y, m, 1) + dt.timedelta(days=n)
    while not is_bd(d_):
        d_ += dt.timedelta(days=1)
    return d_


def tax_advisor():
    for s in V.proveedores:
        if "Steuerberat" in s["name"]:
            return supplier(s["code"])
    return None


NEWS = [
    ("Fachverband Präzisionsdrehteile Süd e.V.", "newsletter@fv-drehteile-sued.de", ["kv02", "kv05", "kv06"],
     "Drehteile aktuell {mon}: Konjunkturumfrage, Energiepreise, Tarifrunde",
     "Drehteile aktuell – Newsletter des Fachverbands Präzisionsdrehteile Süd e.V.\n\nThemen im {mon}:\n\n"
     "1. Konjunkturumfrage: Auftragseingang der Mitgliedsbetriebe {trend} gegenüber dem Vorquartal\n"
     "2. Strom- und Gaspreise: Netzentgelte 2027 – was auf Zerspaner zukommt\n"
     "3. Tarifrunde Metall- und Elektroindustrie: Stand der Verhandlungen\n"
     "4. E-Rechnung ab 2027: Praxisleitfaden für den Mittelstand (Mitgliederbereich)\n"
     "5. Termine: Erfa-Kreis Qualität am 2. Donnerstag des Monats in Esslingen\n\n"
     "Sie erhalten diesen Newsletter als Ansprechpartner eines Mitgliedsunternehmens. Abmelden: "
     "https://www.fv-drehteile-sued.de/newsletter/abmelden\n\nFachverband Präzisionsdrehteile Süd e.V. · Neckarstraße 120 · "
     "70190 Stuttgart · VR 72514 Amtsgericht Stuttgart"),
    ("Werkzeug-Express Süd", "angebote@werkzeug-express-sued.de", ["kv05"],
     "Aktionswochen {mon}: bis zu 30 % auf VHM-Fräser und Wendeschneidplatten",
     "Nur für kurze Zeit: Aktionswochen bei Werkzeug-Express Süd!\n\n- VHM-Fräser Z4 alle Durchmesser: -25 %\n"
     "- Wendeschneidplatten CNMG/DNMG im 10er-Pack: -30 %\n- Spannzangen ER32 Set 18-teilig: 149,00 € statt 219,00 €\n\n"
     "Bestellen Sie bis Monatsende im Webshop oder telefonisch unter 07142 77310-0. Versandkostenfrei ab 150 € Warenwert.\n\n"
     "Werkzeug-Express Süd GmbH · Siemensstraße 8 · 74321 Bietigheim-Bissingen\nAbmelden: https://www.werkzeug-express-sued.de/abmelden"),
    ("QM-Akademie Neckar-Alb", "seminare@qm-akademie-na.de", ["kv10"],
     "Seminarprogramm {mon}: 8D-Methode, Core Tools, interne Auditoren",
     "Neue Termine der QM-Akademie Neckar-Alb:\n\n- 8D-Problemlösung in der Praxis (1 Tag)\n"
     "- Core Tools: APQP, PPAP, FMEA, MSA, SPC (3 Tage)\n- Interner Auditor IATF 16949 (5 Tage)\n"
     "- ISO 13485 kompakt für Zulieferer der Medizintechnik (1 Tag)\n\nFrühbucherrabatt 10 % bis 4 Wochen vor Beginn.\n\n"
     "QM-Akademie Neckar-Alb GmbH · Kaiserstraße 25 · 72764 Reutlingen"),
    ("PräziTec Stuttgart 2027", "info@prazitec-messe.de", ["kv06", "kv07"],
     "PräziTec 2027: Jetzt Standfläche sichern – Frühbucherpreis bis {frist}",
     "Die PräziTec – Fachmesse für Präzisionsfertigung und Zerspanung – findet vom 20. bis 23. April 2027 in Stuttgart "
     "statt. Sichern Sie sich jetzt Ihre Standfläche zum Frühbucherpreis.\n\nAnmeldung und Hallenplan: "
     "https://www.prazitec-messe.de/aussteller\n\nPräziTec Messe GmbH · Messepiazza 3 · 70629 Stuttgart"),
]

SPAM = [
    ("IT-Service Postfach", "admin@mailbox-kontingent.info", "Ihr Postfach hat das Speicherlimit erreicht",
     "Sehr geehrter Nutzer,\n\nIhr Postfach hat 99 % des Speicherplatzes erreicht. Eingehende E-Mails werden ab morgen "
     "zurückgewiesen. Bestätigen Sie Ihr Konto hier, um zusätzlichen Speicher freizuschalten:\n\n"
     "http://mailbox-kontingent.info/verify?u=kv-praezision\n\nIhr IT-Service"),
    ("DHL Paketinfo", "noreply@paket-zustellung-info.com", "Ihre Sendung konnte nicht zugestellt werden",
     "Ihre Sendung konnte wegen fehlender Zollgebühren (2,99 EUR) nicht zugestellt werden. Bitte begleichen Sie die "
     "Gebühr innerhalb von 48 Stunden: http://paket-zustellung-info.com/pay"),
    ("Industrie-Leads 24", "kontakt@industrie-leads24.biz", "Neue Aufträge für Zerspanungsbetriebe – 500 qualifizierte Anfragen",
     "Sehr geehrte Damen und Herren,\n\nwir vermitteln geprüfte Anfragen aus dem Maschinenbau direkt an Ihren Vertrieb. "
     "Testen Sie uns 14 Tage kostenlos!\n\nIhr Team von Industrie-Leads 24"),
    ("Buchhaltung", "rechnung@zahlung-offen.net", "Offene Rechnung Nr. 2026-88341 – letzte Mahnung",
     "Guten Tag,\n\ntrotz mehrfacher Erinnerung ist die Rechnung Nr. 2026-88341 noch offen. Die Rechnung finden Sie "
     "unter folgendem Link: http://zahlung-offen.net/rechnung/88341\n\nMit freundlichen Grüßen\nBuchhaltung"),
    ("Gewinnspiel Team", "aktion@premium-gewinn.club", "Herzlichen Glückwunsch – Sie haben gewonnen!",
     "Sie wurden als Gewinner unseres Monatsgewinnspiels ausgewählt. Bestätigen Sie jetzt Ihre Daten, um Ihren "
     "Gutschein über 500 € zu erhalten."),
]


def build(S, sample=False):
    r = rng("noise")
    ms = list(months())
    ta = tax_advisor()
    items = []
    for y, m in ms:
        mon = mon_de(y, m)
        for i, (nm, addr, boxes, subj, body) in enumerate(NEWS):
            if i == 3 and m % 2:
                continue
            d_ = bday(y, m, 2 + hnum("nl", i, y, m, mod=20), (i, y, m))
            fr = f"{dd(dt.date(y, m, 28))}"
            for b in boxes:
                msg = send(A(nm, addr), [A("", MB[b])], subj.format(mon=mon, frist=fr), at(d_, 6, 30 + i * 5),
                           body.format(mon=mon, trend=["leicht rückläufig", "stabil", "leicht steigend"][hnum("tr", y, m, mod=3)]),
                           headers={"List-Unsubscribe": f"<mailto:unsubscribe@{addr.split('@')[1]}>", "Precedence": "bulk"})
                items.append((msg, "newsletter", addr, [], None))
        if ta:
            d_ = bday(y, m, 8, ("ta", y, m))
            msg = send(A(ta["name"], f"mandanteninfo@{ta['domain']}"), [A("", MB["kv03"])],
                       f"Mandanten-Rundschreiben {mon}", at(d_, 7, 15),
                       f"Sehr geehrte Mandantinnen und Mandanten,\n\nin unserem Rundschreiben für {mon} informieren wir Sie "
                       "u. a. über:\n\n- E-Rechnung: Übergangsfristen enden zum 31.12.2026 für Unternehmen über 800.000 € Umsatz\n"
                       "- Wachstumschancengesetz: degressive AfA für bewegliche Wirtschaftsgüter\n"
                       "- Lohnsteuer: Sachbezugswerte und Inflationsausgleich\n\nDas vollständige Rundschreiben finden Sie in "
                       f"Ihrem Mandantenportal.\n\n{ta['name']}\n{ta['street']} · {ta['plz']} {ta['ort']}",
                       headers={"Precedence": "bulk"})
            items.append((msg, "newsletter", "steuerberater", [], None))
        # internal IT notice (every other month)
        if m % 2 == 0:
            continue_it = False
        else:
            continue_it = True
        d_ = bday(y, m, 15, ("it", y, m))
        msg = send(A("IT Kleinert & Vogt", f"it@{DOMAIN}"), [A("Alle Mitarbeitenden", f"alle@{DOMAIN}")],
                   f"Wartungsfenster SAP Business One und Fileserver am Samstag", at(d_, 14, 0),
                   "Liebe Kolleginnen und Kollegen,\n\nam kommenden Samstag zwischen 06:00 und 14:00 Uhr spielen wir Updates "
                   "auf den SAP-Business-One-Server und den Fileserver ein. In dieser Zeit sind SAP, die Netzlaufwerke und "
                   "der VPN-Zugang nicht verfügbar. Die Fertigung (DNC-Server) ist nicht betroffen.\n\nBitte meldet euch "
                   "am Freitag vor Feierabend aus SAP ab.\n\nEuer IT-Team")
        if continue_it:
            items.append((msg, "it", f"IT-{y}-{m:02d}", [], None))
        # spam
        for j in range(3):
            k = hnum("sp", y, m, j, mod=len(SPAM))
            nm, addr, subj, body = SPAM[k]
            box = list(MB)[hnum("spb", y, m, j, mod=len(MB))]
            d_ = dt.date(y, m, 1 + hnum("spd", y, m, j, mod=27))
            msg = send(A(nm, addr), [A("", MB[box])], subj, at(d_, hnum("sph", y, m, j, mod=24), hnum("spm", y, m, j, mod=60)), body)
            items.append((msg, "spam", addr, [], "Junk-E-Mail"))
    # out-of-office replies to quotes and call-off confirmations sent by K&V
    oof = [o for o in V.ofertas if DOC_FROM.isoformat() <= o["datum"] <= DOC_TO.isoformat()]
    for o in oof[::4]:
        k = o["erstellt_von"]
        if k not in ("kv06", "kv07"):
            continue
        comp = [c for c in V.hubspot_contactos if c["firma"] == o["firma"]]
        if not comp:
            continue
        c = comp[0]
        d0 = dt.date.fromisoformat(o["datum"])
        back = d0 + dt.timedelta(days=7 + hnum("oof", o["angebot"], mod=10))
        msg = send(A(c["name"], c["email"]), [kv(k)], f"Automatische Antwort: Angebot {o['angebot']}",
                   at(d0, 9 + hnum("oh", o["angebot"], mod=8), hnum("om", o["angebot"], mod=60)),
                   f"Vielen Dank für Ihre Nachricht. Ich bin bis einschließlich {dd(back)} nicht im Büro und habe keinen "
                   "Zugriff auf meine E-Mails. Ihre Nachricht wird nicht weitergeleitet. In dringenden Fällen wenden Sie "
                   "sich bitte an unsere Zentrale.\n\nThank you for your message. I am out of the office until "
                   f"{back.strftime('%d %B %Y')} with no access to e-mail.\n\n{c['name']}",
                   headers={"Auto-Submitted": "auto-replied", "X-Auto-Response-Suppress": "All"})
        items.append((msg, "abwesenheit", o["angebot"], [], None))
    if sample:
        seen, pick = set(), []
        for it in items:
            if it[1] not in seen:
                seen.add(it[1])
                pick.append(it)
        items = pick
    for msg, tipo, ref, extra, folder in items:
        S.post(msg, tipo, ref, inbox_folder=folder, extra_boxes=extra, thread=f"N-{tipo}-{ref}")
