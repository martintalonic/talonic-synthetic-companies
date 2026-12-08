"""Everyday Slack volume (40-150 messages per business day in the exported channels): bots (HubSpot, Stripe,
DocuSign, deploys), engineering, support, sales, CS, finance, general and off-topic. Messages are assembled from
parts with slots, so they do not repeat word for word. Nothing here touches the facts of the story."""
import datetime as dt
from decimal import Decimal

from .base import CUST, DEALS, INV, CHARGES, PAYOUTS, TICKETS, CONTRACTS, PEOPLE, R, dd, nick, pname, P0, P1
from . import slack as S

ENG = ["tw10", "tw15", "tw11", "tw02", "tx07", "tw12"]
SALES = ["tw05", "tw06", "tx02", "tx03", "tx08"]
CS = ["tw07", "tw08", "tx04", "tx05", "tx06"]
FIN = ["tw03", "tw04", "tx01"]
ALL = list(PEOPLE)
SERVICES = ["roster-api", "swap-service", "payroll-export", "notifications", "web-app", "mobile-bff", "auth",
            "reporting", "leave-service", "timeclock-sync"]
EMOJI = ["+1", "eyes", "white_check_mark", "raised_hands", "pray", "100", "joy", "fire", "rocket", "tulip", "heart",
         "thinking_face", "muscle", "clap"]


def active_codes():
    return sorted(c for c in CUST if CUST[c]["status"].startswith("active"))


def fill(r, t):
    code = r.choice(active_codes())
    return t.format(
        k=nick(code), svc=r.choice(SERVICES), n=r.randint(2, 40), pr=r.randint(4100, 5900), pct=r.randint(2, 97),
        ms=r.randint(120, 2400), v=f"26.{r.randint(10, 48)}.{r.randint(0, 9)}", day=r.choice(
            ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag"]), p=r.choice(["Bram", "Jesse", "Noor", "Yara", "Sem",
                                                                                      "Joost"]),
        mod=r.choice(["Urenregistratie", "Verlofbeheer", "Salariskoppeling", "de ruilmodule", "de app"]),
        x=r.choice(["Lisa", "Mehmet", "Thijs", "Kevin", "Fleur", "Tim", "Daan", "Sophie", "Ruben"]),
        t=f"{r.randint(8, 17)}:{r.choice(['00', '15', '30', '45'])}")


# (author pool, parts A, parts B, replies) per channel; a message is A + " " + B
BANK = {
    "engineering": (ENG, [
        "PR #{pr} voor {svc} staat klaar voor review.", "Can someone review #{pr}? Small change in {svc}.",
        "Flaky test in {svc} again", "Heads up: migration on {svc} tonight.", "p95 van {svc} zit op {ms} ms sinds de laatste deploy.",
        "On-call handover: rustige nacht, 1 alert op {svc}.", "Wie heeft er ervaring met de timezone-handling in {svc}?",
        "Dependency update voor {svc} gemerged.", "Load test op {svc}: {n}k requests/min zonder errors.",
        "Rollback van {svc} gedaan, kijken morgen verder.", "Standup notes staan in Confluence.",
        "Sprint review {day} om {t}, demo's graag aanmelden.", "Nieuwe feature flag voor {mod} staat aan op staging.",
        "Memory leak in {svc} gevonden, fix in #{pr}.", "Who owns the cron for {svc}? It ran twice last night."],
        ["", "🙏", "@channel FYI", "(geen klantimpact)", "zie thread", "", "", "kan iemand meekijken?"],
        ["LGTM 👍", "Approved, één nitpick.", "Kijk ik zo naar.", "Done.", "Thanks!", "Ik pak hem op.",
         "Volgens mij komt dat door de caching.", "Hmm, bij mij lokaal gaat het goed.", "Merged.",
         "Kan pas na de lunch.", "Ja, dat was ik, sorry 😅", "Ticket aangemaakt."]),
    "support-tier2": (["tx07", "tw12", "tx07", "tw10"], [
        "{k}: gebruiker ziet oude roosters na publicatie.", "{k} vraagt hoe ze een dienst over middernacht invoeren.",
        "{k}: CSV-export {mod} mist een kolom.", "Ticket van {k}: wachtwoord-reset mail komt niet aan.",
        "{k} wil een extra beheerder voor {mod}.", "{k}: app crasht bij openen van de weekweergave (Android).",
        "{k} vraagt naar de feestdagen van 2027.", "{k}: toeslag zondag wordt dubbel berekend?",
        "{k}: kunnen we {n} gebruikers in bulk deactiveren?", "{k} meldt traagheid tussen {t} en {t}."],
        ["", "Prio normaal.", "Iemand een idee?", "Staat in HubSpot.", "Klant wacht op antwoord."],
        ["Configuratie, aangepast.", "Bekend issue, fix komt.", "Opgelost, cache geleegd.", "Handleiding gestuurd.",
         "Doorgezet naar engineering.", "Kan via beheer, gedaan.", "Ik bel ze even.", "Spam-filter aan hun kant.",
         "Rechten van de planner stonden verkeerd.", "Hebben ze de app al geüpdatet?", "Kan ik niet reproduceren, vraag om een screenshot.",
         "Was een dubbele dienst in het sjabloon.", "Staat in de kennisbank, link gestuurd."]),
    "sales": (SALES, [
        "Demo bij een prospect in de {k}-hoek ging goed, volgende stap offerte.", "Wie heeft een goede referentie in de zorg?",
        "Pipeline review {day} om {t}.", "Nieuwe lead via de website, {n}00 medewerkers, retail.",
        "Offerte de deur uit voor een prospect met {n}00 gebruikers.", "Concurrent zat er ook aan tafel, prijsdruk.",
        "Iemand ervaring met aanbestedingen in de zorg?", "Battlecard voor de nieuwe concurrent staat in Drive.",
        "Leads van de beurs zijn ingeladen in HubSpot.", "Belafspraak voor morgen {t}, wil iemand meeluisteren?"],
        ["", "🙌", "Ik hou jullie op de hoogte.", "Graag input.", ""],
        ["Top!", "Ik heb er een, DM.", "Ik schuif aan.", "Nice 💪", "Succes!", "Wat was hun budget?", "Check met Lotte."]),
    "customer-success": (CS, [
        "{k} wil een training voor nieuwe planners.", "QBR met {k} ingepland op {day}.", "{k} is blij met {mod}.",
        "Adoptie bij {k} op {pct}% deze maand.", "{k} vraagt naar de roadmap van {mod}.", "Onboarding van {k} loopt op schema.",
        "{k} heeft een nieuwe contactpersoon, HubSpot bijgewerkt.", "NPS-reactie van {k}: {n}/10.",
        "Webinar voor applicatiebeheerders {day} {t}.", "{k} vraagt om een extra sessie over {mod}."],
        ["", "👍", "Iemand tijd?", "staat in HubSpot", ""],
        ["Ik kan {day}.", "Mooi!", "Goed bezig.", "Neem ik mee.", "Kun je de slides delen?", "👍"]),
    "finance-ops": (FIN, [
        "Inkoopfacturen van deze week zijn geboekt.", "Declaraties graag voor de {n}e indienen.",
        "Bankafschriften Exact zijn ingelezen.", "Kan iemand de kostenplaats van {x} checken?",
        "Herinneringsrun gedaan.", "{k} vraagt een kopie van de factuur.", "Btw-codes in Exact gecontroleerd.",
        "Maandafsluiting staat op {day}.", "Nieuw factuuradres van {k} verwerkt.", "{k}: PO-nummer ontvangen."],
        ["", "👍", "FYI", ""],
        ["Thanks!", "👍", "Gedaan.", "Check.", "Ik kijk morgen."]),
    "random": (ALL, [
        "Wie heeft er zin in sushi vanmiddag?", "Lunchwandeling om {t}?", "Iemand een paraplu over? 🌧️",
        "Mijn trein heeft weer vertraging", "Koffie op de 2e is op ☕", "Taart in de keuken!", "Padel {day}?",
        "Wie heeft de oplader van vergaderruimte Dom meegenomen?", "Fietsenstalling vol, parkeer aan de achterkant",
        "Goedemorgen! ☀️", "Anyone watching the match tonight?", "Tip: nieuwe falafelzaak op de Biltstraat",
        "Is de printer weer stuk?", "Pubquiz {day}, nog 2 plekken in ons team", "Wie gaat er mee naar de borrel?"],
        ["", "😂", "", "🙋"],
        ["Ik!", "Ja", "Haha", "Kan niet, meetings 😩", "In de la bij de receptie", "Zeker!", "😂"]),
    "algemeen": (["tw01", "tw13", "tw09", "tw02", "tw03", "tw11", "tw07", "tw05"], [
        "Welkom {x}'s nieuwe collega in het team, zeg even hoi bij de koffie!", "Gefeliciteerd {x} met {n} jaar Tulpwerk 🎉",
        "Taart in de keuken voor de verjaardag van {x} 🎂", "Wie heeft {day} een plekje in de auto naar de klant in {k}?",
        "Vergaderruimte Dom is {day} tussen {t} en {t} gereserveerd voor de klantdemo van {k}.",
        "Dank aan iedereen die {day} meehielp bij de go-live van {k} 💪", "Shout-out voor {x}: {k} is weer helemaal tevreden.",
        "Parkeerplaats achter is {day} bezet door een verhuiswagen.", "Fotograaf komt {day} om {t} voor de nieuwe teamfoto's."],
        ["", "🌷", "Dank jullie!", "👏"], ["🎉", "Welkom!", "👍", "Gefeliciteerd!", "Haha top", "Ik!"]),
}


def daily_counts(d, r):
    wk = d.weekday() < 5
    if not wk:
        return {"engineering": r.randint(0, 3), "random": r.randint(0, 2), "support-tier2": r.randint(0, 2)}
    return {"engineering": r.randint(7, 16), "support-tier2": r.randint(5, 11), "sales": r.randint(3, 9),
            "customer-success": r.randint(3, 8), "finance-ops": r.randint(1, 4), "random": r.randint(4, 10),
            "algemeen": r.randint(0, 1)}


def human(d):
    r = R("snoise", d)
    for ch, n in daily_counts(d, r).items():
        authors, A, B, replies = BANK[ch]
        for i in range(n):
            rr = R("sn", d, ch, i)
            pid = rr.choice(authors)
            b = rr.choice(B)
            text = (fill(rr, rr.choice(A)) + (" " + b[:1].upper() + b[1:] if b else "")).strip()
            if rr.random() < 0.45:
                ref = {"engineering": f" (TW-{rr.randint(1200, 4999)})", "support-tier2": f" #{rr.randint(40000, 48999)}",
                       "sales": f" ({rr.choice(['deal', 'lead', 'demo'])} {rr.randint(2, 31)}/{rr.randint(6, 11)})",
                       "customer-success": f" ({rr.choice(['QBR', 'call', 'mail', 'ticket'])} {rr.randint(2, 31)}/{rr.randint(6, 11)})",
                       "finance-ops": f" (boekstuk 26{rr.randint(20, 90)}{rr.randint(1000, 9999)})"}.get(ch, "")
                text += ref
            if rr.random() < 0.15:
                text = text.replace("!", "").replace("?", "??") if rr.random() < 0.5 else text + " " + rr.choice(["😅", "🙈", "🤔", "😄", "🔥", "☕"])
            if rr.random() < 0.12:
                text = f"{S.mention(rr.choice(ALL))} " + text
            h = rr.randint(8, 18) if d.weekday() < 5 else rr.randint(10, 21)
            when = S.lt(d, h, rr.randint(0, 59), rr.randint(0, 59))
            reac = [(rr.choice(EMOJI), rr.sample(ALL, rr.randint(1, 4)))] if rr.random() < 0.35 else None
            ts = S.post(S.C(ch), when, pid, text, reactions=reac, varied=True)
            m = S.MSGS[S.C(ch)][-1]
            if rr.random() < 0.05:
                m["edited"] = {"user": S.UID[pid], "ts": f"{float(ts) + rr.randint(30, 900):.6f}"}
            if rr.random() < 0.04:
                fid = "F0" + S.D.h("file", ts, n=9).upper()
                kind = rr.choice([("png", "image/png", "Screenshot 2026-%s.png"), ("csv", "text/csv", "export_%s.csv"),
                                  ("pdf", "application/pdf", "notities_%s.pdf")])
                m["files"] = [{"id": fid, "created": int(float(ts)), "timestamp": int(float(ts)),
                               "name": kind[2] % d.strftime("%m-%d"), "title": kind[2] % d.strftime("%m-%d"),
                               "mimetype": kind[1], "filetype": kind[0], "user": S.UID[pid], "size": rr.randint(12000, 900000),
                               "mode": "hosted", "is_external": False, "url_private": f"https://files.slack.com/files-pri/{S.TEAM}-{fid}/x"}]
                m["upload"] = False
            nrep = rr.choice([0, 0, 0, 1, 1, 2, 3]) if ch != "random" or rr.random() < 0.4 else 0
            t = when
            for j in range(nrep):
                t = t + S.dt.timedelta(minutes=rr.randint(1, 50))
                S.post(S.C(ch), t, rr.choice(authors), fill(rr, rr.choice(replies)), thread=ts,
                       reactions=[("+1", [pid])] if rr.random() < 0.2 else None, varied=True)


def bots():
    eur = lambda x: f"€{Decimal(x):,.2f}"  # noqa: E731
    inv_by = {i["id"]: i for i in INV}
    for i in INV:
        if P0 <= dd(i["created"]) <= P1:
            h, m, s = map(int, i["time"].split(":"))
            S.bot(S.C("billing-alerts"), S.dt.datetime(*map(int, i["created"].split("-")), h, m, s, tzinfo=S.UTC)
                  .astimezone(S.TZ) + S.dt.timedelta(hours=1), "stripe",
                  f"🧾 Invoice {i['number']} finalized: {eur(i['total'])} for {CUST[i['customer']]['stripe_name']}")
    for c in CHARGES:
        if P0 <= dd(c["created"]) <= P1 and c["status"] in ("succeeded", "failed"):
            i = inv_by[c["invoice"]]
            r = R("bch", c["id"])
            when = S.lt(dd(c["succeeded_at"] or c["created"]), r.randint(7, 19), r.randint(0, 59))
            if c["status"] == "succeeded":
                S.bot(S.C("billing-alerts"), when, "stripe",
                      f"💶 Payment succeeded: {eur(c['amount'])} from {CUST[i['customer']]['stripe_name']} ({c['method']}, invoice {i['number']})")
            else:
                S.bot(S.C("billing-alerts"), when, "stripe",
                      f"❌ Payment failed: {eur(c['amount'])} from {CUST[i['customer']]['stripe_name']} ({c['failure_code']})")
    for p in PAYOUTS:
        if P0 <= dd(p["created"]) <= P1:
            S.bot(S.C("billing-alerts"), S.lt(dd(p["created"]), 5, 12), "stripe", f"🏦 Payout {p['id']} of {eur(p['amount'])} created")
    for t in TICKETS:
        if P0 <= dd(t["created"]) <= P1:
            r = R("btk", t["id"])
            S.bot(S.C("support-tier2"), S.lt(dd(t["created"]), r.randint(8, 17), r.randint(0, 59)), "hubspot",
                  f"🎫 New ticket ({t['priority']}): {t['subject']} - {t['company']}")
    for d in DEALS:
        if not d["customer"] or not d["created"] or not (P0 <= dd(d["created"]) <= P1) or d["pipeline"] == "Renewals":
            continue
        r = R("bdl", d["id"])
        S.bot(S.C("sales"), S.lt(dd(d["created"]), r.randint(8, 17), r.randint(0, 59)), "hubspot",
              f"➕ New deal: {d['name']} ({d['pipeline']}) - owner {pname(d['owner'])}")
    for c in CONTRACTS:
        sd = dd(c["signed"])
        if not (P0 <= sd <= P1):
            continue
        r = R("bds", c["id"])
        cn = CUST[c["customer"]]["hubspot_name"]
        S.bot(S.C("sales"), S.lt(sd - S.dt.timedelta(days=r.randint(2, 6)), r.randint(9, 16), r.randint(0, 59)), "docusign",
              f"✉️ Envelope sent: {c['id']} {cn}")
        if r.random() < 0.5:
            S.bot(S.C("sales"), S.lt(sd - S.dt.timedelta(days=1), 9, r.randint(0, 30)), "docusign",
                  f"⏰ Reminder sent: {c['id']} {cn} (awaiting signature)")
        S.bot(S.C("sales"), S.lt(sd, r.randint(10, 18), r.randint(0, 59)), "docusign", f"✅ Envelope completed: {c['id']} {cn}")
    d = P0
    while d <= P1:
        if d.weekday() < 5:
            r = R("deploy", d)
            for k in range(r.randint(1, 4)):
                svc = r.choice(SERVICES)
                S.bot(S.C("engineering"), S.lt(d, r.randint(10, 17), r.randint(0, 59)), "deploybot",
                      f"🚢 Deployed {svc} {r.randint(26, 26)}.{(d - P0).days // 14 + 10}.{k} to production by {pname(r.choice(ENG))}")
        d += S.dt.timedelta(days=1)


def run():
    bots()
    d = P0
    while d <= P1:
        human(d)
        d += S.dt.timedelta(days=1)
