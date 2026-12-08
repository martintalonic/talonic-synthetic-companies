"""Slack workspace export (Business+ with DMs): users.json, channels.json, dms.json and one JSON per channel and day."""
import datetime as dt
import json
from collections import defaultdict
from decimal import Decimal

from .base import (contact, D, CUST, DEALS, INV, CHARGES, PAYOUTS, TICKETS, PEOPLE, R, dd, money, out, eur, nick, pname,
                   first, d_nl, P0, P1, TZ, UTC)

FOLDER = "Mensajería - Slack"
TEAM = "T03TWRKUTR"
INDEX = []          # rows for slack_mensajes.csv

UID = {pid: "U0" + D.h("slackuser", pid, n=9).upper() for pid in PEOPLE}
BOTS = {"hubspot": ("B03HUBSP0T1", "HubSpot"), "stripe": ("B03STR1PE02", "Stripe"),
        "statuspage": ("B03STATUS03", "Statuspage"), "docusign": ("B03DOCUSG04", "DocuSign"),
        "deploybot": ("B03DEPLOY05", "Deploybot")}
CHANNELS = [
    ("algemeen", "Algemene mededelingen voor iedereen bij Tulpwerk", True),
    ("sales-wins", "Gewonnen deals (HubSpot) 🎉", False),
    ("renewals", "Verlengingen, opzeggingen en churn-risico", False),
    ("cs-escalaties", "Escalaties van klanten - CS, support en product", False),
    ("finance-ops", "Facturatie, Stripe, Exact en debiteuren", False),
    ("support-tier2", "Tier-2 support en incidenten", False),
    ("product-releases", "Release notes", False),
    ("random", "Alles wat nergens anders past", False),
    ("team-dach", "Sales & CS Duitsland/Oostenrijk (English)", False),
    ("engineering", "Engineering: PR's, deploys, on-call (NL/EN)", False),
    ("billing-alerts", "Stripe-meldingen (automatisch)", False),
    ("sales", "Sales team: pipeline, demo's, DocuSign", False),
    ("customer-success", "CS team: klanten, QBR's, onboarding", False),
]
CID = {name: "C0" + D.h("slackch", name, n=9).upper() for name, _, _ in CHANNELS}
DMS = [("tw05", "tw06"), ("tw03", "tw13"), ("tw07", "tw08"), ("tw04", "tx01")]
DID = {pair: "D0" + D.h("slackdm", *pair, n=9).upper() for pair in DMS}
MSGS = defaultdict(list)      # channel/dm id -> list of message dicts


def ts_of(when, k=0):
    """Slack ts from a local datetime."""
    epoch = when.astimezone(UTC).timestamp()
    micro = int(D.h("tsmicro", when.isoformat(), k, n=6), 16) % 1000000
    return f"{int(epoch)}.{micro:06d}"


def lt(d, h, m, s=0):
    return dt.datetime(d.year, d.month, d.day, h, m, s, tzinfo=TZ)


def text_blocks(text, k):
    return [{"type": "rich_text", "block_id": D.h("blk", k, n=5),
             "elements": [{"type": "rich_text_section", "elements": [{"type": "text", "text": text}]}]}]


def mention(pid):
    return f"<@{UID[pid]}>"


SEEN = {}
OPEN_NL = ["Btw, ", "Even checken: ", "Vraagje: ", "FYI: ", "Hoi! ", "Oké, ", "Kort: ", "Hé, ", "Zeg, ", "Nou, "]
OPEN_EN = ["Quick one: ", "FYI ", "Heads up: ", "Hey, ", "Btw ", "So, ", "Ok so ", "Small thing: "]
TAILS = [" (ticket #{t})", " zie HUB-{t}", " - #{t}", " ref {t}", " vanmiddag nog", " vóór {h}u", " morgen verder",
         " ✌️", " 🙏", " 👀", " 🤞", " 😬", " 🙂", " (2e keer deze week)", " @ {h}:{m:02d}", " cc {who}"]
ABBR = [(" vandaag", " vdg"), (" morgen", " mrgn"), (" even ", " ff "), (" please", " pls"), (" zometeen", " zo"),
        (" volgens mij", " vgm"), (" trouwens", " btw"), (" because", " bc"), (" met ", " m/ "), ("Thanks", "thx")]


def _typo(r, text):
    words = text.split(" ")
    idx = [i for i, w in enumerate(words) if len(w) >= 6 and w.isalpha()]
    if not idx:
        return text
    i = r.choice(idx)
    w = words[i]
    j = r.randint(1, len(w) - 2)
    words[i] = w[:j] + w[j + 1] + w[j] + w[j + 2:]
    return " ".join(words)


def vary(text, key):
    """Keep any message of more than 4 words at most 3 times identical: rephrase lightly when needed."""
    if len(text.split()) <= 4:
        return text
    a = 0
    base = text
    while SEEN.get(text, 0) >= 3:
        a += 1
        r = R("vary", base, a, key)
        t = base
        en = any(w in base.lower() for w in (" the ", "can ", "anyone", "someone", " is ", "please", "thanks"))
        ops = r.sample(["open", "tail", "abbr", "typo", "lower", "nodot", "tail"], r.randint(1, 3) + (a // 4))
        for op in ops:
            if op == "open":
                t = r.choice(OPEN_EN if en else OPEN_NL) + (t[0].lower() + t[1:] if t[:1].isupper() and not t[1:2].isupper() else t)
            elif op == "tail":
                t = t.rstrip(".") + r.choice(TAILS).format(t=r.randint(1000, 99999), h=r.randint(9, 17), m=r.randint(0, 59),
                                                           who=r.choice(["Sem", "Yara", "Bram", "Jesse", "Lisa", "Mehmet", "Sophie", "Kevin"]))
            elif op == "abbr":
                for x, y in r.sample(ABBR, 3):
                    t = t.replace(x, y)
            elif op == "typo":
                t = _typo(r, t)
            elif op == "lower":
                t = t[:1].lower() + t[1:]
            elif op == "nodot":
                t = t.rstrip(".!")
        text = t
    SEEN[text] = SEEN.get(text, 0) + 1
    return text


def post(ch, when, pid, text, thread=None, reactions=None, fact=None, varied=False):
    """Add a message; returns its ts (thread parent ts for replies)."""
    if varied:
        text = vary(text, (ch, when.isoformat(), pid))
    k = len(MSGS[ch])
    ts = ts_of(when, k + len(text))
    p = PEOPLE[pid]
    m = {"client_msg_id": D.h("cmid", ch, ts, n=32)[:8] + "-" + D.h("cmid2", ch, ts, n=4) + "-4" +
         D.h("cmid3", ch, ts, n=3) + "-a" + D.h("cmid4", ch, ts, n=3) + "-" + D.h("cmid5", ch, ts, n=12),
         "type": "message", "text": text, "user": UID[pid], "ts": ts, "blocks": text_blocks(text, ts), "team": TEAM,
         "user_team": TEAM, "source_team": TEAM,
         "user_profile": {"avatar_hash": D.h("av", pid, n=12), "image_72": f"https://avatars.slack-edge.com/2024-01-15/{D.h('img', pid, n=12)}_72.png",
                          "first_name": p["name"].split()[0], "real_name": p["name"],
                          "display_name": p["name"].split()[0].lower(), "team": TEAM, "name": p["email"].split("@")[0],
                          "is_restricted": False, "is_ultra_restricted": False}}
    if thread:
        m["thread_ts"] = thread
        m["parent_user_id"] = next(x["user"] for x in MSGS[ch] if x["ts"] == thread)
    if reactions:
        m["reactions"] = [{"name": n, "users": [UID[u] for u in us], "count": len(us)} for n, us in reactions]
    MSGS[ch].append(m)
    INDEX.append(dict(channel=ch_name(ch), ts=ts, datetime=when.isoformat(), user=pid, name=p["name"],
                      thread_ts=thread or "", text=text, fact=fact or ""))
    return ts


def bot(ch, when, key, text, attachments=None, fact=None):
    bid, uname = BOTS[key]
    ts = ts_of(when, len(MSGS[ch]) + 7)
    m = {"type": "message", "subtype": "bot_message", "text": text, "ts": ts, "bot_id": bid, "username": uname,
         "icons": {"image_48": f"https://slack-files2.s3-us-west-2.amazonaws.com/avatars/2024-03-01/{bid.lower()}_48.png"}}
    if attachments:
        m["attachments"] = attachments
    MSGS[ch].append(m)
    INDEX.append(dict(channel=ch_name(ch), ts=ts, datetime=when.isoformat(), user=uname, name=uname, thread_ts="",
                      text=text, fact=fact or ""))
    return ts


def ch_name(ch):
    for n, i in CID.items():
        if i == ch:
            return n
    for pair, i in DID.items():
        if i == ch:
            return "dm:" + "+".join(pname(p) for p in pair)
    return ch


def thread(ch, start, items, fact=None, varied=False):
    """items: [(pid, minutes_after_previous, text, reactions)]; first is the parent."""
    t = start
    parent = None
    for j, it in enumerate(items):
        pid, mins, text = it[0], it[1], it[2]
        reac = it[3] if len(it) > 3 else None
        t = t + dt.timedelta(minutes=mins)
        ts = post(ch, t, pid, text, thread=parent, reactions=reac, fact=fact, varied=varied)
        if parent is None:
            parent = ts
    return parent


def C(name):
    return CID[name]


# ---------------------------------------------------------------- bots
def bots():
    for d in DEALS:
        if not d["customer"] and d["stage"] != "Closed won":
            continue
        cd = dd(d["close_date"])
        if not (P0 <= cd <= P1):
            continue
        r = R("dealbot", d["id"])
        when = lt(cd, r.randint(9, 17), r.randint(0, 59))
        if d["pipeline"] in ("New Business", "Expansion") and d["stage"] == "Closed won":
            emoji = "🎉" if d["pipeline"] == "New Business" else "🚀"
            ts = bot(C("sales-wins"), when, "hubspot", f"{emoji} Deal won: *{d['name']}*",
                     [{"fallback": d["name"], "color": "#00BDA5", "title": d["name"],
                       "fields": [{"title": "Amount", "value": f"€{Decimal(d['amount']):,.2f}", "short": True},
                                  {"title": "Deal owner", "value": pname(d["owner"]), "short": True},
                                  {"title": "Pipeline", "value": d["pipeline"], "short": True},
                                  {"title": "Close date", "value": d["close_date"], "short": True}]}])
            # people react
            MSGS[C("sales-wins")][-1]["reactions"] = [{"name": r.choice(["tada", "rocket", "fire", "clap"]),
                                                       "users": [UID[u] for u in r.sample(["tw05", "tw06", "tw01", "tw07", "tx02", "tx03", "tw03"], r.randint(2, 5))],
                                                       "count": 0}]
            MSGS[C("sales-wins")][-1]["reactions"][0]["count"] = len(MSGS[C("sales-wins")][-1]["reactions"][0]["users"])
        elif d["pipeline"] == "Renewals" and d["stage"].startswith("Closed"):
            won = d["stage"].startswith("Closed won")
            bot(C("renewals"), when, "hubspot", f"{'✅ Renewal closed won' if won else '⚠️ Renewal closed lost'}: *{d['name']}*",
                [{"fallback": d["name"], "color": "#00BDA5" if won else "#F2545B", "title": d["name"],
                  "fields": [{"title": "Amount", "value": f"€{Decimal(d['amount']):,.2f}", "short": True},
                             {"title": "Deal owner", "value": pname(d["owner"]), "short": True},
                             {"title": "Stage", "value": d["stage"], "short": True}]}])
    for d in DEALS:
        if d["pipeline"] == "Renewals" and d["customer"] and P0 <= dd(d["created"]) <= P1:
            r = R("rnbot", d["id"])
            bot(C("renewals"), lt(dd(d["created"]), 7, r.randint(0, 20)), "hubspot",
                f"📅 Nieuwe renewal-deal aangemaakt: *{d['name']}* (verlengdatum {d['renewal_date']}) - eigenaar {pname(d['owner'])}")
    for ch in CHARGES:
        if ch["status"] == "failed" and P0 <= dd(ch["created"]) <= P1:
            inv = next(i for i in INV if i["id"] == ch["invoice"])
            r = R("fbot", ch["id"])
            bot(C("finance-ops"), lt(dd(ch["created"]) + dt.timedelta(days=0 if ch["method"] == "card" else 5), r.randint(7, 10), r.randint(0, 59)),
                "stripe", f"❌ Payment failed: €{Decimal(ch['amount']):,.2f} from {CUST[inv['customer']]['stripe_name']} "
                          f"for invoice {inv['number']} ({ch['failure_code']})")
    for po in PAYOUTS:
        if P0 <= dd(po["created"]) <= P1:
            bot(C("finance-ops"), lt(dd(po["arrival"]), 6, 2), "stripe",
                f"💸 Payout of €{Decimal(po['amount']):,.2f} has been paid to your bank account ending in {po['destination']}")


# ---------------------------------------------------------------- the story
def story():
    fo, rn, ce, sw, st = C("finance-ops"), C("renewals"), C("cs-escalaties"), C("sales-wins"), C("support-tier2")
    # Eemhorst escalation (June) and the cancel-at-period-end (July)
    thread(ce, lt(dt.date(2026, 6, 4), 8, 41), [
        ("tw08", 0, "🔴 Eemhorst: sinds de cao-update van gisteren worden roosters niet meer gepubliceerd op 6 locaties. "
                    "Planners bellen ons rechtstreeks. Ticket staat op Hoog."),
        ("tw12", 6, "Kijken we nu naar. Lijkt de nieuwe toeslagregel voor zondagnachten, die faalt op locaties met "
                    "gedeelde pools."),
        ("tw10", 34, "Fix staat klaar, gaat vanmiddag mee in een hotfix. @Thijs kun je ze laten weten dat ze om 15u "
                     "opnieuw kunnen publiceren?"),
        ("tw08", 5, f"Gedaan. Ze zijn niet blij, de bestuurder ({contact('C001', 'sig')['first_name']}) zat zelf in de mail."),
        ("tw07", 12, "Houd me op de hoogte, Eemhorst verlengt per 1 september.", [("eyes", ["tw01", "tw05"])])])
    thread(ce, lt(dt.date(2026, 6, 18), 10, 2), [
        ("tw08", 0, "Eemhorst weer: dienstruil tussen locaties werkt niet sinds de release van dinsdag. Urgent "
                    "volgens hen, ze draaien de zomerplanning."),
        ("tw12", 18, "Bevestigd, regressie. Rollback van de ruilmodule vanavond."),
        ("tw07", 40, "Dit is de tweede in twee weken. Ik plan een gesprek met hun bestuur, @Joost wil jij aansluiten?"),
        ("tw02", 22, "Ja, zet maar in mijn agenda. We moeten de testdekking voor multi-locatie ophogen.")])
    thread(rn, lt(dt.date(2026, 7, 3), 16, 12), [
        ("tw08", 0, "Eemhorst heeft gisteren een behoorlijk boze mail gestuurd ('we oriënteren ons op alternatieven'). "
                    "Voor de zekerheid heb ik hun abonnement in Stripe op 'cancel at period end' gezet, dan lopen we "
                    "niet het risico dat we in september een jaarfactuur sturen die ze niet willen.", None),
        ("tw07", 9, "Snap ik, maar het is geen opzegging. Laten we het verlengingsgesprek in augustus afwachten."),
        ("tw08", 3, "Ja. Als ze tekenen zet ik het terug.", [("+1", ["tw07"])])], fact="T01")
    thread(rn, lt(dt.date(2026, 8, 28), 11, 5), [
        ("tw08", 0, "Eemhorst heeft getekend! 24 maanden, 1.900 gebruikers, 5% korting. Orderformulier is gisteren via "
                    "DocuSign rondgekomen. 🙌", [("tada", ["tw07", "tw05", "tw01", "tw06"])]),
        ("tw05", 4, "Mooi werk Thijs en Eva. Dit was spannend."),
        ("tw07", 2, "Top. Deal staat op closed won.")], fact="T01")
    # Duinrand notice
    thread(rn, lt(dt.date(2026, 6, 12), 14, 20), [
        ("tx05", 0, "Duinrand zegt op per 31-08 (einde contract). Mail van hun HR-manager vanochtend, ze stappen over "
                    "naar de roostermodule van hun nieuwe HR-pakket. Opzegtermijn is netjes gehaald.", None),
        ("tw07", 7, "Jammer. Exit-gesprek plannen aub, en zorg dat ze hun data-export krijgen."),
        ("tx05", 3, "Staat volgende week. Deal zet ik op closed lost.")], fact="T06")
    # Polderpop compensation
    thread(st, lt(dt.date(2026, 6, 9), 7, 58), [
        ("tx07", 0, "🔥 Storing: app en web geven 502 voor alle klanten. Statuspage staat op 'investigating'."),
        ("tw15", 3, "Load balancer in Amsterdam-2 hangt. Failover loopt."),
        ("tw15", 46, "Hersteld om 08:47. Totale downtime 49 minuten. Post-mortem volgt."),
        ("tw12", 12, "Polderpop belde, zij waren hun festivalcrew aan het inroosteren. Flink chagrijnig.")])
    bot(C("support-tier2"), lt(dt.date(2026, 6, 9), 8, 49), "statuspage",
        "Resolved: Tulpwerk app en webomgeving niet bereikbaar (07:58 - 08:47 CEST)")
    dm_ld = DID[("tw05", "tw06")]
    thread(dm_ld, lt(dt.date(2026, 6, 24), 9, 12), [
        ("tw05", 0, "Polderpop: ik heb ze juli en augustus gratis gegeven vanwege de storing van 9 juni. Kun jij zorgen "
                    "dat dat in Stripe komt? Coupon voor 2 maanden is prima.", None),
        ("tw06", 11, "Komt goed. Moet er een addendum bij?"),
        ("tw05", 3, "Nee, mailtje is genoeg, het is een goodwill-gebaar.")], fact="T22")
    post(dm_ld, lt(dt.date(2026, 8, 12), 17, 20), "tw06", "Moerdijk: 8% bij 24 maanden, implementatie 12k. Akkoord?")
    post(dm_ld, lt(dt.date(2026, 8, 12), 17, 31), "tw05", "Akkoord. Implementatie mag niet lager.")
    thread(fo, lt(dt.date(2026, 8, 25), 15, 40), [
        ("tw06", 0, "FYI ik heb de implementatiefactuur voor DC Moerdijk-Zuid (€ 12.000) alvast handmatig in Stripe "
                    "gemaakt, dan kunnen ze die nog in augustus boeken. Abonnement start 1 september.", None),
        ("tx01", 26, "👍 staat erin.")], fact="T14")
    # Kleine Reus set-up
    post(sw, lt(dt.date(2026, 6, 26), 16, 3), "tx03", "Kleine Reus staat in Stripe, start 1 juli 🎈 Kwartaalfacturatie, incasso.")
    # Vechtstreek upsell
    thread(sw, lt(dt.date(2026, 7, 14), 15, 2), [
        ("tx04", 0, "Vechtstreek heeft getekend voor de uitbreiding naar 1.250 gebruikers + Urenregistratie per 1 augustus 💪"),
        ("tw05", 15, "Lekker Mehmet!"),
        ("tw06", 2, "@Mehmet zet jij het door naar finance voor Stripe?"),
        ("tx04", 40, "Ja, doe ik.")])
    # Kuipers paid to the bank
    dm_rs = DID[("tw04", "tx01")]
    thread(dm_rs, lt(dt.date(2026, 8, 5), 10, 2), [
        ("tx01", 0, "Ruben, Kuipers heeft de factuur van juli overgemaakt naar onze Domstad-rekening in plaats van naar "
                    "Stripe. Staat op de bank van 4/8. Ik heb hem in Exact op de factuur afgeletterd.", None),
        ("tw04", 22, "Prima. Moeten we in Stripe dan nog iets doen?"),
        ("tx01", 4, "Ik kijk er later naar, druk met de maandafsluiting.")], fact="T27")
    thread(fo, lt(dt.date(2026, 10, 13), 11, 15), [
        ("tx01", 0, "Kuipers belde boos: ze krijgen herinneringen van Stripe voor de juli-factuur die ze al betaald "
                    "hebben. Wie weet hoe je in Stripe 'paid out of band' doet?", None),
        ("tw04", 31, "Kan via de factuur > Change invoice status. Doe ik deze week.", [("pray", ["tx01"])])], fact="T27")
    # Waalhaven double billing
    thread(fo, lt(dt.date(2026, 9, 18), 13, 48), [
        ("tx01", 0, "Waalhaven meldt dat ze sinds april alles dubbel betalen 😬 Ik zie in Stripe twee klanten: 'Waalhaven "
                    "Logistics B.V.' en 'Logistiek Centrum Waalhaven'. Wie heeft die tweede gemaakt?"),
        ("tx02", 12, "Dat was ik bij de verlenging in maart, nieuwe checkout met de nieuwe aantallen. Had het oude "
                     "abonnement moeten stoppen, sorry!"),
        ("tw04", 20, "Ok. Oude abonnement opzeggen, Q2 en Q3 van de oude klant terugbetalen. Ik regel de creditnota's."),
        ("tw04", 4400, "Terugbetaald: april direct op de betaling, juli met creditnota. Oud abonnement staat uit.",
         [("white_check_mark", ["tx01", "tw03"])])], fact="T03")
    # Antwerpen Haven VAT
    thread(fo, lt(dt.date(2026, 9, 3), 9, 30), [
        ("tx01", 0, "Logistiek Antwerpen Haven mailt dat er 21% btw op hun facturen staat. Klopt, hun btw-nummer zat "
                    "niet in Stripe. Toegevoegd, vanaf nu verlegd."),
        ("tw04", 14, "En de facturen van mei t/m augustus? Die moeten gecrediteerd en opnieuw zonder btw."),
        ("tx01", 6, "Zet ik op mijn lijstje.")], fact="T20")
    # Gouden Leeuw
    thread(fo, lt(dt.date(2026, 10, 9), 14, 4), [
        ("tx01", 0, "De Gouden Leeuw is failliet verklaard (6 oktober). Mail van de curator binnen. Incasso's van aug, "
                    "sep en okt zijn allemaal gestorneerd."),
        ("tw04", 18, "Vordering indienen bij de curator. Abonnement stoppen in Stripe en de facturen op oninbaar."),
        ("tx01", 3, "Doe ik.", [("+1", ["tw04"])])], fact="T08")
    post(fo, lt(dt.date(2026, 10, 15), 16, 2), "tx01", "Gouden Leeuw: abonnement gestopt, 3 facturen op uncollectible in Stripe.", fact="T08")
    # Exact connector
    thread(fo, lt(dt.date(2026, 10, 1), 9, 22), [
        ("tw04", 0, "De Stripe-koppeling met Exact gaf vannacht 'authorization expired'. Token vernieuwd, draait weer."),
        ("tx01", 8, "👍")], fact="T17")
    # monthly indexation
    for d0, text in [(dt.date(2026, 5, 27), "Indexaties per 1 juni verwerkt in Stripe (lijst uit 'Indexatie 2026')."),
                     (dt.date(2026, 6, 26), "Indexaties per 1 juli verwerkt in Stripe (lijst uit 'Indexatie 2026'). 6 klanten."),
                     (dt.date(2026, 7, 28), "Indexaties augustus gedaan."),
                     (dt.date(2026, 8, 27), "Indexaties per 1 september verwerkt in Stripe."),
                     (dt.date(2026, 9, 28), "Indexaties per 1 oktober verwerkt in Stripe."),
                     (dt.date(2026, 10, 29), "Indexaties per 1 november staan erin.")]:
        post(fo, lt(d0, 16, R("idx", d0).randint(0, 59)), "tw04", text)
    # De Kroon complaint
    thread(fo, lt(dt.date(2026, 10, 14), 11, 30), [
        ("tw14", 0, "De Kroon klaagt over de indexatie op hun factuur van 1 oktober. In hun orderformulier staat prijs "
                    "vast tot 1-10-2027. Ze hebben gelijk."),
        ("tw04", 25, "Ik maak een creditnota voor het verschil."),
        ("tw14", 3, "Graag. En de prijs op het abonnement terugzetten.")], fact="T12")
    # Verbeek
    thread(rn, lt(dt.date(2026, 8, 21), 9, 4), [
        ("tx04", 0, "Verbeek Mode zegt op per 30-09. Deal op closed lost gezet."),
        ("tw14", 47, "Wacht even: hun opzegtermijn is 2 maanden (versie 2023.1), dus uiterlijk 31 juli. Mail kwam 20 "
                     "augustus. Contract is verlengd tot 30-09-2027. Ik stuur ze een brief."),
        ("tx04", 6, "Oei. Ok, ik laat het aan jou."),
        ("tw07", 15, "Laten we wel netjes blijven, het is een kleine klant. Maar contract is contract.")], fact="T16")
    # Het Baken
    thread(rn, lt(dt.date(2026, 10, 5), 15, 10), [
        ("tw08", 0, "Het Baken mailt boos over de indexatie op hun factuur. Ik had in het verlengingsgesprek gezegd dat "
                    "we daar dit jaar naar zouden kijken... misschien iets te stellig."),
        ("tw07", 12, "Wat staat er in hun contract?"),
        ("tw14", 30, "Versie 2021, CPI. Indexatie is gewoon contractueel. Een toezegging in een call bindt "
                     "ons niet (art. 2.3), maar dat is een commerciële keuze."),
        ("tw07", 9, "Ik bespreek het met Lotte.")], fact="T26")
    # Rijnstreek duplicate deal
    post(rn, lt(dt.date(2026, 6, 30), 13, 44), "tx05", "Rijnstreek verlengd 🎉 (deal 'Verlenging Rijnstreek Zorg 2026-2027')", fact="T25")
    # Wachtpost and Persona B accounts
    thread(ce, lt(dt.date(2026, 11, 12), 11, 0), [
        ("tw08", 0, "Wachtpost: export naar salarisadministratie mist toeslaguren sinds de november-release. Hun "
                    "loonrun is op 20/11. Prio hoog."),
        ("tw12", 25, "Gereproduceerd. Fix staat gepland voor de release van 24/11."),
        ("tw07", 10, "Wanneer verlengen ze?"),
        ("tw08", 6, "Volgens HubSpot eind maart, dus we hebben even.")], fact="T15")
    thread(ce, lt(dt.date(2026, 11, 4), 16, 30), [
        ("tx04", 0, "Venlo Fulfilment overweegt over te stappen, ze vinden onze supportresponstijden te traag. "
                    "Verlenging is per 1 februari."),
        ("tw12", 14, "We zaten 3x boven de SLA in oktober, klopt helaas. Ik pak hun tickets zelf op."),
        ("tw07", 5, "Graag een save-plan voor het eind van de maand.")])
    thread(ce, lt(dt.date(2026, 11, 18), 9, 15), [
        ("tx05", 0, "Hotel De Domtoren: nieuwe medewerkers kunnen niet inloggen via Azure AD (SSO). Hoog."),
        ("tw15", 22, "Certificaat van hun IdP is vernieuwd, wij hebben de oude nog. Moeten zij ons de metadata sturen.")])
    thread(ce, lt(dt.date(2026, 11, 20), 13, 2), [
        ("tx04", 0, "Zorghuis Veluwezoom: koppeling met ONS valt elke nacht uit. Hoog. Ze verlengen 1 maart."),
        ("tw10", 30, "Het is hun kant (rate limit), maar we kunnen retries inbouwen. Kijk ik naar.")])
    # Brandsma upsell
    post(sw, lt(dt.date(2026, 9, 11), 14, 5), "tx03", "Brandsma +120 gebruikers per 15/9 (nieuwe vestigingen Drachten en Heerenveen). "
                                                       "Stripe rekent naar rato tot einde contractjaar.")
    # Speelwijs payment
    post(fo, lt(dt.date(2026, 10, 20), 10, 41), "tx01", "Speelwijs vraagt om een betalingsregeling voor de factuur van augustus. "
                                                         "Ik heb gezegd dat we het na hun begroting in november oppakken.")
    post(fo, lt(dt.date(2026, 11, 26), 9, 12), "tx01", "Hoge Veluwe heeft de jaarfactuur van oktober nog steeds niet betaald, "
                                                        "tweede herinnering eruit.")
    # Femke - Anouk (HR, salaries)
    dm_fa = DID[("tw03", "tw13")]
    thread(dm_fa, lt(dt.date(2026, 10, 22), 17, 2), [
        ("tw13", 0, "Femke, voorstel salarisverhogingen 2027 staat in de HR-map ('Salarisverhogingen 2027 voorstel'). "
                    "Gemiddeld 3,8%, engineering iets hoger vanwege de markt."),
        ("tw03", 20, "Dank. 3,8% past net in de begroting als we de twee vacatures in Q1 schuiven. Sanne wil voor de "
                     "RvC van december een totaalbedrag."),
        ("tw13", 6, "Totaal komt op € 412k extra loonkosten op jaarbasis incl. werkgeverslasten."),
        ("tw03", 3, "Ok, neem ik mee.")], fact="T28")
    # Eva - Thijs
    dm_et = DID[("tw07", "tw08")]
    thread(dm_et, lt(dt.date(2026, 7, 2), 18, 40), [
        ("tw08", 0, "Heb je de mail van Eemhorst gezien? 'zo kan het niet langer'"),
        ("tw07", 5, "Ja. Bellen morgen om 9? Ik wil Joost erbij."),
        ("tw08", 2, "👍")])
    post(dm_et, lt(dt.date(2026, 9, 2), 8, 55), "tw07", "Goed gedaan met Eemhorst trouwens. Vergeet je de admin-kant niet?")
    post(dm_et, lt(dt.date(2026, 9, 2), 9, 3), "tw08", "Nee, Daan heeft de deal al gesloten, de rest gaat automatisch toch?")


# ---------------------------------------------------------------- everyday chatter
GENERAL = [
    (dt.date(2026, 6, 4), "tw01", "Welkom aan iedereen die in juni is begonnen! Donderdag om 16u all-hands in de Domzaal 🌷"),
    (dt.date(2026, 6, 15), "tw13", "Herinnering: vul je vakantiedagen voor de zomer in Tulpwerk in (ja, we eten onze eigen kookkunst)."),
    (dt.date(2026, 7, 7), "tw09", "Nieuwe case study over Zorggroep Rijnstreek staat online, deel 'm gerust op LinkedIn."),
    (dt.date(2026, 7, 13), "tw02", "Q3 roadmap-review staat in Confluence. Feedback graag voor vrijdag 17 juli."),
    (dt.date(2026, 7, 9), "tw01", "Trots op het team: 100+ klanten en de NPS van Q2 is 47. Dank jullie wel!"),
    (dt.date(2026, 8, 26), "tw13", "Vrijdag borrel op het dakterras als het droog blijft ☀️"),
    (dt.date(2026, 9, 2), "tw13", "De nieuwe laptops voor engineering zijn binnen, ophalen bij de receptie."),
    (dt.date(2026, 9, 16), "tw11", "Discovery-sessies voor de nieuwe budgetmodule: wie een klant heeft die wil meedenken, laat het weten."),
    (dt.date(2026, 9, 29), "tw03", "Reminder: declaraties van september uiterlijk 5 oktober indienen."),
    (dt.date(2026, 10, 12), "tw09", "We staan op ZorgTech Utrecht (10-11 november), stand 42. Wie wil een dagdeel staan?"),
    (dt.date(2026, 10, 21), "tw02", "Q4 roadmap staat in Confluence: budgetmodule, multi-locatieweergave en Duitse vertaling verlof."),
    (dt.date(2026, 11, 5), "tw13", "Kantoor is vrijdag 13 november dicht vanwege onderhoud aan de verwarming. Iedereen thuis 🏠"),
    (dt.date(2026, 11, 18), "tw09", "Nieuwe blog online: 'Vijf fouten bij het roosteren in de thuiszorg'. Delen mag!"),
    (dt.date(2026, 11, 25), "tw13", "Kerstborrel 18 december bij De Tolhuistuin, aanmelden via het formulier in je mail 🎄"),
]
RANDOM = ["Iemand een oplader voor een MacBook over?", "Wie heeft mijn tulpenmok meegenomen 😅",
          "Koffiemachine op de 2e doet het weer", "Lunchwandeling rondje Griftpark om 12:30?",
          "Fietsenstalling staat weer vol met fietsen van de buren", "Taart in de keuken! Lisa is jarig 🎂",
          "Wie gaat er mee naar de pubquiz donderdag?", "Parkeerplaats achter is morgen dicht vanwege werkzaamheden",
          "Mijn trein staat al 20 min stil bij Amersfoort, ik schuif later aan", "Anyone up for padel on Wednesday?"]
RELEASES = ["Release {v}: nieuwe weergave dienstruil, verbeterde export naar loonpakketten, 14 bugfixes.",
            "Release {v}: toeslagregels per cao-schaal, sneller laden van weekroosters (> 500 diensten).",
            "Release {v}: SSO-verbeteringen (Azure AD), push-notificaties Android 15, 9 bugfixes.",
            "Release {v}: verlofsaldi per jaarovergang, nieuwe rapportage bezetting vs. budget.",
            "Release {v}: beschikbaarheid per locatie, CSV-export met ISO-datums, 11 bugfixes."]
SUPPORT = ["Klant {k} kan geen diensten meer ruilen tussen afdelingen, iemand een idee?",
           "{k}: push-notificaties komen niet aan op iOS 19, bekend probleem?",
           "Wie kan meekijken bij {k}, export naar loonpakket geeft lege kolom 'toeslag'",
           "{k} vraagt of feestdagen 2027 al ingeladen kunnen worden",
           "{k} heeft per ongeluk een rooster van volgende week gepubliceerd, kunnen we terugdraaien?"]
SUPPORT_RE = ["Is een configuratiefout in hun cao-regels, aangepast.", "Bekend, fix zit in de volgende release.",
              "Opgelost, cache van de app geleegd.", "Kan via beheer > publicaties > terugdraaien, heb ik gedaan.",
              "Ticket aangemaakt, pak ik morgen op."]
DACH = ["Rheinaue asked again for the German UI translations of the leave module.",
        "Münster go-live went fine, 260 users imported.", "Brussels Care Network wants the invoice in French, is that possible in Stripe?",
        "Traunsee asked how the 2026 indexation was calculated, I sent them the CAO index explanation.",
        "Niederrhein Logistik expanding to a third warehouse in Q1, will follow up.",
        "Can someone check why Sonnenkinder Kita gets English invoices instead of German?"]


def chatter():
    d = P0
    rel = 26.10
    while d <= P1:
        if d.weekday() < 5:
            r = R("chat", d)
            for gd, pid, text in GENERAL:
                if gd == d:
                    post(C("algemeen"), lt(d, r.randint(8, 16), r.randint(0, 59)), pid, text,
                         reactions=[("tulip", r.sample(list(UID)[:15], r.randint(2, 7)))])
            for _ in range(r.choice([0, 1, 1, 2])):
                pid = r.choice(list(PEOPLE))
                post(C("random"), lt(d, r.randint(9, 17), r.randint(0, 59)), pid, r.choice(RANDOM), varied=True)
            if d.weekday() == 1 and (d - P0).days % 14 < 7:
                rel = round(rel + 0.01, 2)
                post(C("product-releases"), lt(d, 15, r.randint(0, 30)), r.choice(["tw11", "tw10", "tw15"]),
                     r.choice(RELEASES).format(v=f"{rel:.2f}"), reactions=[("rocket", r.sample(list(UID)[:15], 3))])
            for _ in range(r.choice([1, 2, 2, 3])):
                code = r.choice(sorted(c for c in CUST if CUST[c]["status"].startswith("active")))
                t0 = lt(d, r.randint(8, 16), r.randint(0, 59))
                thread(C("support-tier2"), t0, [(r.choice(["tx07", "tw12", "tx07"]), 0,
                                                 r.choice(SUPPORT).format(k=nick(code))),
                                                (r.choice(["tw12", "tx07", "tw10"]), r.randint(5, 90), r.choice(SUPPORT_RE))], varied=True)
            if r.random() < 0.25:
                post(C("team-dach"), lt(d, r.randint(9, 17), r.randint(0, 59)), r.choice(["tx08", "tx04", "tx05"]),
                     r.choice(DACH), varied=True)
            if r.random() < 0.3:
                code = r.choice(sorted(c for c in CUST if CUST[c]["status"].startswith("active")))
                post(C("renewals"), lt(d, r.randint(9, 17), r.randint(0, 59)), CUST[code]["csm"],
                     r.choice(["{k}: verlengingsgesprek gehad, gaan door 👍", "{k} wil meer gebruikers bij de herberekening",
                               "{k} vraagt om een offerte voor Urenregistratie", "{k} QBR gedaan, tevreden klant"]).format(k=nick(code)), varied=True)
            if r.random() < 0.35:
                post(C("finance-ops"), lt(d, r.randint(9, 17), r.randint(0, 59)), r.choice(["tx01", "tw04"]),
                     r.choice(["Maandafsluiting loopt, graag declaraties indienen", "Inkoopfacturen Nordwolk geboekt",
                               "Herinneringen voor openstaande facturen > 14 dagen verstuurd",
                               "Iemand een PO-nummer voor {k}? Hun crediteurenadministratie vraagt erom",
                               "Nieuw factuuradres voor {k} doorgevoerd in Stripe"]).format(
                         k=nick(r.choice(sorted(CUST)))), varied=True)
        d += dt.timedelta(days=1)


# ---------------------------------------------------------------- write
def users_json():
    out_ = []
    for pid, p in PEOPLE.items():
        out_.append({"id": UID[pid], "team_id": TEAM, "name": p["email"].split("@")[0], "deleted": False,
                     "color": "9f69e7", "real_name": p["name"], "tz": "Europe/Amsterdam", "tz_label": "Central European Time",
                     "tz_offset": 3600,
                     "profile": {"title": p["title_local"], "phone": "", "skype": "", "real_name": p["name"],
                                 "real_name_normalized": D.safe(p["name"]), "display_name": p["name"].split()[0].lower(),
                                 "display_name_normalized": p["name"].split()[0].lower(), "email": p["email"],
                                 "first_name": p["name"].split()[0], "last_name": " ".join(p["name"].split()[1:]),
                                 "team": TEAM, "status_text": "", "status_emoji": ""},
                     "is_admin": pid in ("tw01", "tw02", "tw13"), "is_owner": pid == "tw01", "is_bot": False,
                     "is_app_user": False, "updated": 1767225600})
    for key, (bid, name) in BOTS.items():
        out_.append({"id": "U0" + bid[2:], "team_id": TEAM, "name": key, "deleted": False, "real_name": name,
                     "is_bot": True, "profile": {"real_name": name, "bot_id": bid, "team": TEAM}, "updated": 1767225600})
    return out_


def write():
    base = out(FOLDER)
    paths = []
    D.write_text(f"{base}/users.json", json.dumps(users_json(), ensure_ascii=False, indent=4))
    chans = []
    for name, purpose, gen in CHANNELS:
        members = list(UID.values()) if gen or name in ("random", "product-releases") else \
            [UID[p] for p in PEOPLE if R("mem", name, p).random() < 0.6 or p in ("tw01", "tw03", "tw04", "tx01", "tw07", "tw05")]
        chans.append({"id": CID[name], "name": name, "created": 1546300800 + int(D.h("chcr", name, n=6), 16) % 50000000,
                      "creator": UID["tw02"], "is_archived": False, "is_general": gen, "members": members,
                      "topic": {"value": "", "creator": "", "last_set": 0},
                      "purpose": {"value": purpose, "creator": UID["tw02"], "last_set": 1546300800}})
    D.write_text(f"{base}/channels.json", json.dumps(chans, ensure_ascii=False, indent=4))
    dms = [{"id": DID[p], "created": 1640995200 + int(D.h("dmcr", *p, n=6), 16) % 100000000,
            "members": [UID[p[0]], UID[p[1]]]} for p in DMS]
    D.write_text(f"{base}/dms.json", json.dumps(dms, ensure_ascii=False, indent=4))
    D.write_text(f"{base}/integration_logs.json", json.dumps([
        {"service_id": "B03HUBSP0T1", "service_type": "HubSpot", "user_id": UID["tw05"], "user_name": "lotte.mulder",
         "date": "1641027600", "change_type": "added", "channel": "#sales-wins"},
        {"service_id": "B03STR1PE02", "service_type": "Stripe", "user_id": UID["tw04"], "user_name": "ruben.janssen",
         "date": "1648803600", "change_type": "added", "channel": "#finance-ops"},
        {"service_id": "B03DOCUSG04", "service_type": "DocuSign", "user_id": UID["tw14"], "user_name": "milan.vandijk",
         "date": "1677664800", "change_type": "added", "channel": "#sales"},
        {"service_id": "B03DEPLOY05", "service_type": "Deploybot", "user_id": UID["tw15"], "user_name": "jesse.kok",
         "date": "1672567200", "change_type": "added", "channel": "#engineering"}], indent=4))
    paths += [f"{base}/users.json", f"{base}/channels.json", f"{base}/dms.json", f"{base}/integration_logs.json"]
    folder_of = {CID[n]: n for n, _, _ in CHANNELS}
    folder_of.update({DID[p]: DID[p] for p in DMS})
    for ch, msgs in MSGS.items():
        # reply bookkeeping on parents
        by_ts = {m["ts"]: m for m in msgs}
        for m in msgs:
            if "thread_ts" in m and m["thread_ts"] != m["ts"]:
                pm = by_ts[m["thread_ts"]]
                pm.setdefault("replies", []).append({"user": m["user"], "ts": m["ts"]})
        for m in msgs:
            if m.get("replies"):
                m["thread_ts"] = m["ts"]
                m["reply_count"] = len(m["replies"])
                m["reply_users"] = list(dict.fromkeys(x["user"] for x in m["replies"]))
                m["reply_users_count"] = len(m["reply_users"])
                m["latest_reply"] = m["replies"][-1]["ts"]
                m["is_locked"] = False
                m["subscribed"] = False
        days = defaultdict(list)
        for m in sorted(msgs, key=lambda x: float(x["ts"])):
            day = dt.datetime.fromtimestamp(float(m["ts"]), UTC).date().isoformat()
            days[day].append(m)
        for day, ms in sorted(days.items()):
            p = f"{base}/{folder_of[ch]}/{day}.json"
            D.write_text(p, json.dumps(ms, ensure_ascii=False, indent=4))
            paths.append(p)
    return paths


def run():
    MSGS.clear()
    INDEX.clear()
    SEEN.clear()
    bots()
    story()
    chatter()
    from . import slack_noise
    slack_noise.run()
    return write()
