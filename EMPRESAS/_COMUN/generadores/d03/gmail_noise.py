"""Noise in every mailbox (about 10%): newsletters, event invitations, cold outreach, phishing in Spam."""
import datetime as dt

from .base import R, P0, P1
from .gmail import Thread, P_, FIN, lt, THREADS, BOXES

SENDERS = [
    ("Domstad Bank Zakelijk", "nieuwsbrief@zakelijk.domstadbank.nl", "Zakelijk nieuws {m}: rente, betalingsverkeer en fraudepreventie",
     "Beste relatie,\n\nIn deze editie: de nieuwe limieten voor zakelijke overboekingen, tips tegen CEO-fraude en de "
     "openingstijden rond de feestdagen.\n\nLees verder in de online versie.\n\nDomstad Bank N.V."),
    ("SaaS Benelux", "redactie@saasbenelux.nl", "SaaS Benelux Weekly #{n}: churn, pricing en de nieuwe btw-regels",
     "Deze week: waarom jaarlijkse indexatie in SaaS-contracten geen vanzelfsprekendheid meer is, een interview over "
     "net revenue retention en de agenda voor het najaar.\n\nAfmelden? Klik onderaan deze mail."),
    ("ZorgTech Utrecht", "events@zorgtech-utrecht.nl", "Uitnodiging ZorgTech Utrecht 2026 - 10 en 11 november",
     "Graag nodigen wij u uit voor ZorgTech Utrecht, het event voor digitale innovatie in zorg en welzijn. Registreer "
     "voor 1 oktober met de early-bird korting."),
    ("Payroll Connect Benelux", "webinar@payrollconnect.eu", "Webinar: koppelingen tussen planning en salarisadministratie",
     "Op donderdag organiseren wij een webinar over het koppelen van rooster- en urendata aan uw salarisadministratie. "
     "Meld u gratis aan."),
    ("Ondernemersvereniging Utrecht-Oost", "secretariaat@ov-utrechtoost.nl", "Nieuwjaars- en zomerborrel ondernemers Biltstraat e.o.",
     "Beste ondernemers,\n\nOp vrijdag 3 juli organiseren we de zomerborrel op het terras van De Tolhuistuin. Iedereen "
     "welkom.\n\nHet bestuur"),
    ("TalentStroom Recruitment", "info@talentstroom.nl", "Senior developers beschikbaar - per direct",
     "Goedemiddag,\n\nWij hebben drie ervaren backend developers (Python, Go) beschikbaar voor detachering. Interesse in "
     "een vrijblijvende kennismaking?\n\nMet vriendelijke groet,\nTalentStroom"),
    ("IT Beheer", "it-beheer@mailbox-verificatie-nl.com", "Uw mailbox is bijna vol - actie vereist",
     "Beste gebruiker,\n\nUw mailbox heeft 98% van de opslag gebruikt. Klik op de onderstaande link om uw account te "
     "verifiëren, anders worden nieuwe berichten geweigerd.\n\nIT Support"),
    ("Bezorging", "noreply@pakket-volgen-service.info", "Uw pakket kon niet worden bezorgd",
     "Wij hebben geprobeerd uw pakket te bezorgen. Betaal € 1,99 verzendkosten om een nieuwe bezorgpoging in te plannen."),
]


def build():
    per_box = {b: 0 for b in BOXES}
    for th in THREADS:
        for m in th.msgs:
            for a in [m["from"]] + m["to"] + m["cc"]:
                if a[1] in per_box:
                    per_box[a[1]] += 1
    for box, n in per_box.items():
        target = max(6, n // 9)
        r = R("noise", box)
        for i in range(target):
            name, addr, subj, body = r.choice(SENDERS)
            d = P0 + dt.timedelta(days=r.randint(0, (P1 - P0).days))
            spam = addr.endswith((".com", ".info")) and "verificatie" in addr or "pakket" in addr
            th = Thread(subj.format(m=["juni", "juli", "augustus", "september", "oktober", "november"][min(5, (d.month - 6))],
                                    n=200 + i + r.randint(0, 30)), kind="ruido")
            to = (box.split("@")[0].replace(".", " ").title(), box) if box != "finance@tulpwerk.nl" else FIN
            th.add((name, addr), [to], lt(d, r.randint(6, 20), r.randint(0, 59)), body,
                   labels="Spam" if spam else ("Inbox,Categorie: promoties" if "nieuwsbrief" in addr or "redactie" in addr
                                               else None))
