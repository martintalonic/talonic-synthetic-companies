"""Templated mail traffic in the document window (Jun - Nov 2026): call-offs, incoming invoices, quotes, payment
advices, dunning, rejected supplier invoices, material certificates, alloy surcharges, shipping plans and short
internal questions. Every number comes from the truth tables."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal

from .base import (V, IDX, cust, supplier, person, kv_signature, contact_of, dd, de, eur, eur_en, dec, pd, D, hnum, rng,
                   in_docs, DOC_FROM, DOC_TO, mon_de, MONTHS_EN, qty, translit, is_bd, add_bd)
from .outlook import kv, A, send, reply, forward, att, at, DOMAIN, INBOX
from .mail_keys import ext_sig, sup_sig, C
from . import mail_docs as MD

TOP10 = ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C10"]
EXPORTED_KAM = {"kv06", "kv07"}


def kam(code):
    return cust(code)["key_account"] or "kv06"


def kam_cc(code):
    return [] if kam(code) in EXPORTED_KAM else [kv("kv06")]


def tstamp(d_, key, lo=7, hi=17):
    r = rng("t", key)
    return at(d_, r.randint(lo, hi - 1), r.randint(0, 59))


def at(d_, hh, mi=0):
    from .outlook import at as _at
    return _at(d_, hh, mi)


# ---------------------------------------------------------------- incoming invoices -> rechnungseingang@
SUBJ = [lambda f, s: f"Rechnung {f['lieferant_re_nr']}",
        lambda f, s: f"Ihre Rechnung Nr. {f['lieferant_re_nr']} vom {dd(f['datum'])}",
        lambda f, s: f"Rechnung {f['lieferant_re_nr']} – {s['short']}",
        lambda f, s: f"XRechnung {f['lieferant_re_nr']} / Kd.-Nr. {s['kdnr']}",
        lambda f, s: f"{s['short']}: Rechnung {f['lieferant_re_nr']}",
        lambda f, s: f"Rechnungsversand {s['short']} – {f['lieferant_re_nr']}"]


def invoice_mail(f, n_in_thread=1):
    s = supplier(f["lieferant"])
    lay = s["layout"]
    fmt = f["format"]
    subj = SUBJ[lay](f, s)
    frm = A(f"{s['short']} – Rechnungsversand" if lay % 2 else s["name"], s["billing_mail"])
    if fmt == "XRechnung":
        body = (f"Sehr geehrte Damen und Herren,\n\nanbei erhalten Sie die Rechnung {f['lieferant_re_nr']} vom "
                f"{dd(f['datum'])} als XRechnung (XML, Syntax UBL bzw. CII nach EN 16931).\n\n"
                f"Rechnungsbetrag: {eur(f['brutto'])}\nFälligkeit: {dd(f['faellig'])}\n\n"
                "Bitte verarbeiten Sie die XML-Datei in Ihrem Rechnungseingangssystem. Eine Visualisierung kann mit "
                "jedem gängigen XRechnung-Viewer erzeugt werden.\n\nDiese Nachricht wurde automatisch erzeugt; Antworten "
                "an diese Adresse werden nicht gelesen.\n\n" + s["name"] + f"\n{s['street']} · {s['plz']} {s['ort']}")
        hh = (2, 6)
    elif fmt == "ZUGFeRD":
        body = (f"Sehr geehrte Damen und Herren,\n\nim Anhang finden Sie unsere Rechnung {f['lieferant_re_nr']} als "
                "ZUGFeRD-PDF (hybride E-Rechnung mit eingebetteter XML-Datei).\n\n"
                f"Betrag: {eur(f['brutto'])} · Zahlungsziel: {dd(f['faellig'])}"
                + (f" · 2 % Skonto bis {dd(f['skonto_bis'])}" if f["skonto_bis"] else "") +
                "\n\nVielen Dank für Ihren Auftrag.\n\n" + sup_sig(f["lieferant"], role="Buchhaltung"))
        hh = (6, 18)
    else:
        greet = ["Sehr geehrte Damen und Herren,", "Guten Tag,", "Hallo zusammen,"][lay % 3]
        body = (f"{greet}\n\nanbei unsere Rechnung {f['lieferant_re_nr']} vom {dd(f['datum'])}"
                + (f" zu Ihrer Bestellung {f['bestellungen'].split('|')[0]}" if f["bestellnr_angegeben"] == "true" else "")
                + ".\n\nWir bedanken uns für den Auftrag.\n\n"
                + sup_sig(f["lieferant"], name=s["contact"], role=["Buchhaltung", "Auftragsabwicklung", "Büro"][lay % 3]))
        hh = (7, 17)
    r = rng("inv", f["sap_beleg"])
    date = at(f["eingang"], r.randint(*hh), r.randint(0, 59))
    m = send(frm, [A("", INBOX)], subj, date, body, atts=att("einvoice", "incoming_attachments", f["sap_beleg"]))
    return m


def invoices(S, sample=False):
    rows = [f for f in V.facturas_compra if in_docs(f["eingang"]) and f["format"] != "Papier (Scan)"]
    rows.sort(key=lambda f: (f["eingang"], f["sap_beleg"]))
    if sample:
        seen, pick = set(), []
        for f in rows:
            if f["format"] not in seen:
                seen.add(f["format"])
                pick.append(f)
        rows = pick
    for f in rows:
        m = invoice_mail(f)
        S.post(m, "eingangsrechnung", f["sap_beleg"], thread=f"ER-{f['sap_beleg']}",
               note=f"{f['format']}; {f['abweichung'] or 'ohne Abweichung'}")


# ---------------------------------------------------------------- rejected supplier invoices (Melanie -> supplier)
def rejections(S, sample=False):
    rows = [f for f in V.facturas_compra if in_docs(f["eingang"]) and f["status"] == "zurückgewiesen"]
    if sample:
        rows = rows[:1]
    for f in rows:
        s = supplier(f["lieferant"])
        kind = {"preis": "Der berechnete Preis weicht von unserer Bestellung ab",
                "menge": "Die berechnete Menge weicht von unserem Wareneingang ab"}.get(f["abweichung"], "Die Rechnung ist nicht zuordenbar")
        d0 = add_bd(pd(f["eingang"]), 1 + hnum("rj", f["sap_beleg"], mod=3))
        m1 = send(kv("kv04"), [A("", s["billing_mail"])], f"Ihre Rechnung {f['lieferant_re_nr']} – Rückweisung / Bitte um Korrektur",
                  tstamp(d0, ("rj", f["sap_beleg"]), 9, 15),
                  f"Sehr geehrte Damen und Herren,\n\nIhre Rechnung {f['lieferant_re_nr']} vom {dd(f['datum'])} über "
                  f"{eur(f['brutto'])} können wir leider nicht buchen. {kind}:\n\n{MD.detail_de(f)}\n\n"
                  f"Bestellung: {f['bestellungen'].replace('|', ', ') or '–'} · Wareneingang: {f['wareneingaenge'].replace('|', ', ') or '–'}\n\n"
                  "Bitte senden Sie uns eine Gutschrift und eine korrigierte Rechnung. Die Rechnung ist bei uns bis zur Klärung "
                  "gesperrt.\n\n" + kv_signature("kv04"), cc=[kv("kv05")])
        corr = [g for g in V.facturas_compra if g["korrektur_von"] == f["sap_beleg"]]
        msgs = [m1]
        if corr:
            g = corr[0]
            m2 = reply(m1, A(s["contact"], s["contact_mail"]), tstamp(pd(g["eingang"]), ("rj2", g["sap_beleg"]), 8, 16),
                       f"Sehr geehrte Frau Schröder,\n\nentschuldigen Sie bitte den Fehler. Die korrigierte Rechnung "
                       f"{g['lieferant_re_nr']} erhalten Sie separat über unseren Rechnungsversand.\n\n"
                       + sup_sig(f["lieferant"], s["contact"], "Auftragsabwicklung"))
            msgs.append(m2)
        S.thread(msgs, "rechnungspruefung", f["sap_beleg"], thread=f"RJ-{f['sap_beleg']}")


# ---------------------------------------------------------------- call-offs (Lieferabrufe) of the top 10
def calloffs(S, sample=False):
    first, mon1 = {}, {}
    for r in V.lieferabrufe:
        if r["kunde"] in TOP10:
            k = (r["kunde"], r["abruf"])
            first[k] = min(first.get(k, r["datum"]), r["datum"])
            mon1[k] = min(mon1.get(k, r["monat"]), r["monat"])
    lo, hi = DOC_FROM.strftime("%Y-%m"), DOC_TO.strftime("%Y-%m")
    items = sorted((d_, k) for k, d_ in first.items() if lo <= mon1[k] <= hi)
    if sample:
        items = [x for x in items if x[1][0] == "C1"][:1] + [x for x in items if x[1][0] == "C10"][:1]
    for d_, (code, abruf) in items:
        c = cust(code)
        en = c["sprache"] == "Englisch"
        months = sorted({r["monat"] for r in V.lieferabrufe if r["kunde"] == code and r["abruf"] == abruf})
        y, m = map(int, months[0].split("-"))
        disp = C(code, "logistik")
        k = kam(code)
        to = [kv(k)]
        n_pos = len([r for r in V.lieferabrufe if r["kunde"] == code and r["abruf"] == abruf])
        if en:
            subj = f"Call-off {MONTHS_EN[m - 1]} {y} – {abruf}"
            body = (f"Dear Mr Neumann,\n\nplease find attached our call-off {abruf} for {MONTHS_EN[m - 1]} {y} "
                    f"({n_pos} positions, firm quantities for {MONTHS_EN[m - 1]}, forecast for the following two months).\n\n"
                    "Please confirm the delivery dates within three working days.\n\n"
                    + ext_sig(disp[0], "Logistics / Material Planning", code, lang="en"))
        else:
            subj = [f"Lieferabruf {abruf} – {mon_de(y, m)}", f"Abruf {mon_de(y, m)} {c['kurzname']}",
                    f"LAB {abruf} / Liefereinteilung {m:02d}/{y}"][hnum("lab", code, mod=3)]
            body = (f"Sehr geehrte Damen und Herren,\n\nanbei erhalten Sie unseren Lieferabruf {abruf} für {mon_de(y, m)} "
                    f"mit {n_pos} Positionen (Fixmengen {mon_de(y, m)}, Vorschau für die beiden Folgemonate).\n\n"
                    "Bitte bestätigen Sie die Liefertermine innerhalb von drei Arbeitstagen. Abweichungen von den Fixmengen "
                    "bitte umgehend an die Disposition melden.\n\n" + ext_sig(disp[0], "Disposition / Materialwirtschaft", code))
        m1 = send(disp, to, subj, tstamp(d_, ("lab", code, abruf), 6, 15), body, cc=kam_cc(code),
                  atts=att("vertrieb", "abruf_attachment", code, abruf), lang="en" if en else "de")
        msgs = [m1]
        if k in EXPORTED_KAM and hnum("labr", code, abruf, mod=10) < 4:
            dl = [e for e in V.entregas if e["kunde"] == code and e["datum"][:7] == months[0]]
            when = ", ".join(sorted({dd(e["datum"]) for e in dl})[:4]) or "laufend"
            if en:
                b = (f"Dear Mr {disp[0].split()[-1]},\n\nthank you, call-off {abruf} is scheduled. Planned shipping dates: "
                     f"{when}.\n\n" + kv_signature(k, lang="en"))
            else:
                b = (f"Hallo Herr {disp[0].split()[-1]}," if hnum("du", code, mod=2) else
                     f"Sehr geehrte{'r Herr' if disp[0].split()[0] in ('Thomas','Michael','Andreas','Stefan','Christian','Markus','Daniel','Alexander','Tobias','Florian','Matthias','Sebastian','Jan','Patrick','Dennis','Marco','Jürgen','Ralf','Uwe','Frank','Mehmet','Luca','Dragan','Piotr','Ionut','Kevin','Timo','Felix','Jonas','Lukas') else ' Frau'} {disp[0].split()[-1]},")
                b += (f"\n\nvielen Dank, der Abruf {abruf} ist eingeplant. Geplante Versandtermine: {when}.\n\n"
                      + kv_signature(k))
            m2 = reply(m1, kv(k), later(m1, 60 * 26), b, lang="en" if en else "de")
            msgs.append(m2)
        folder = {f"florian.neumann@{DOMAIN}": "Posteingang/Lieferabrufe", f"katrin.wagner@{DOMAIN}": "Posteingang/Lieferabrufe"}
        S.thread(msgs, "lieferabruf", f"{code}/{abruf}", thread=f"LAB-{code}-{abruf}", inbox_folder=folder)


def later(m, minutes):
    d_ = m.date + dt.timedelta(minutes=minutes)
    while d_.weekday() > 4:
        d_ += dt.timedelta(days=1)
    return d_


# ---------------------------------------------------------------- quotes sent
def hs_contacts(hid):
    return [c for c in V.hubspot_contactos if c["firma"] == hid]


def quotes(S, sample=False):
    X = IDX()
    rows = [o for o in V.ofertas if in_docs(o["datum"])]
    if sample:
        rows = rows[:1]
    for o in rows:
        comp = X["hs_comp"].get(o["firma"])
        if comp and comp["kunde"]:
            to = C(comp["kunde"], "einkauf")
            company = cust(comp["kunde"])["name"]
        else:
            cs = hs_contacts(o["firma"])
            cs = [c for c in cs if c["rolle"] in ("Einkauf", "Strategischer Einkauf")] or cs
            if not cs:
                continue
            to = A(cs[0]["name"], cs[0]["email"])
            company = comp["name"] if comp else ""
        k = o["erstellt_von"]
        subj = f"Angebot {o['angebot']} – {o['betreff'].split('–', 1)[-1].strip()}"
        first = to[0].split()[0]
        sal = f"Sehr geehrte{'r Herr' if first in MALE else ' Frau'} {to[0].split()[-1]},"
        body = (f"{sal}\n\nvielen Dank für Ihre Anfrage. Anbei erhalten Sie unser Angebot {o['angebot']} vom {dd(o['datum'])} "
                f"über {eur(o['betrag'])} netto. Das Angebot ist gültig bis {dd(o['gueltig_bis'])}.\n\n"
                "Die Preise verstehen sich frei Haus (DAP), zzgl. gesetzlicher USt. Für Musterteile rechnen wir mit einer "
                "Lieferzeit von 4–5 Wochen nach Bestelleingang und Freigabe der Zeichnung; der Erstmusterprüfbericht (VDA "
                "Band 2) liegt der Lieferung bei.\n\nFür Rückfragen stehe ich Ihnen gern zur Verfügung.\n\n" + kv_signature(k))
        m1 = send(kv(k), [to], subj, tstamp(o["datum"], ("q", o["angebot"]), 9, 17), body,
                  cc=[] if k in EXPORTED_KAM else [kv("kv06")], atts=att("vertrieb", "angebot_attachment", o["angebot"]))
        msgs = [m1]
        if o["status"] in ("angenommen", "abgelehnt"):
            d2 = add_bd(pd(o["datum"]), 6 + hnum("q2", o["angebot"], mod=12))
            if d2 <= DOC_TO:
                if o["status"] == "angenommen":
                    b = (f"Sehr geehrte{'r Herr' if kv(k)[0].split()[0] in MALE else ' Frau'} {kv(k)[0].split()[-1]},\n\n"
                         f"vielen Dank für Ihr Angebot {o['angebot']}. Wir möchten die Teile wie angeboten bestellen; die "
                         "Bestellung erhalten Sie in den nächsten Tagen über unser Einkaufssystem.\n\nMit freundlichen Grüßen\n"
                         f"{to[0]}" + (f"\n{company}" if company else ""))
                else:
                    b = (f"Guten Tag,\n\nvielen Dank für Ihr Angebot {o['angebot']}. Wir haben uns in diesem Fall für einen "
                         "anderen Lieferanten entschieden, der preislich deutlich unter Ihrem Angebot lag. Wir kommen bei "
                         f"künftigen Anfragen gern wieder auf Sie zu.\n\nMit freundlichen Grüßen\n{to[0]}"
                         + (f"\n{company}" if company else ""))
                m2 = reply(m1, to, at(d2, 8 + hnum("q3", o["angebot"], mod=9), hnum("q4", o["angebot"], mod=60)), b)
                msgs.append(m2)
        S.thread(msgs, "angebot", o["angebot"], thread=f"AN-{o['angebot']}")


MALE = {"Thomas", "Michael", "Andreas", "Stefan", "Christian", "Markus", "Daniel", "Alexander", "Tobias", "Florian",
        "Matthias", "Sebastian", "Jan", "Patrick", "Dennis", "Marco", "Jürgen", "Ralf", "Uwe", "Frank", "Mehmet", "Luca",
        "Dragan", "Piotr", "Ionut", "Kevin", "Timo", "Felix", "Jonas", "Lukas", "Jörg", "Helmut", "Bernd", "Dr."}


# ---------------------------------------------------------------- payment advices
def advices(S, sample=False):
    X = IDX()
    rows = [z for z in V.cobros if z["zahlungsavis"] == "true" and in_docs(z["datum"])]
    if sample:
        rows = rows[:1]
    for z in rows:
        c = cust(z["kunde"])
        apps = X["cobros_ap"][z["zahlung"]]
        fr = C(z["kunde"], "kreditoren")
        en = c["sprache"] == "Englisch"
        lines = []
        for a in apps:
            sk = dec(a["skonto"])
            lines.append(f"{a['belegart']} {a['beleg']}".ljust(16) + f"{de(dec(a['betrag']) + sk):>14}"
                         + (f"   Skonto {de(sk)}" if sk else "") + f"   gezahlt {de(a['betrag'])}")
        if en:
            subj = f"Payment advice {dd(z['datum'])} – {c['name']}"
            body = (f"Dear Sir or Madam,\n\nwe have today transferred {eur_en(z['betrag'])} to your account "
                    f"(reference: {z['verwendungszweck']}).\n\n" + "\n".join(lines) + "\n\n"
                    + ext_sig(fr[0], "Accounts Payable", z["kunde"], lang="en"))
        else:
            subj = f"Zahlungsavis {c['kurzname']} vom {dd(z['datum'])}"
            body = (f"Sehr geehrte Damen und Herren,\n\nwir haben heute {eur(z['betrag'])} an Sie überwiesen "
                    f"(Verwendungszweck: {z['verwendungszweck']}). Die Zahlung betrifft folgende Belege:\n\n"
                    + "\n".join(lines) + f"\n\nZahlbetrag gesamt: {eur(z['betrag'])}\n\n"
                    + ext_sig(fr[0], "Kreditorenbuchhaltung", z["kunde"]))
        m = send(A(fr[0] if hnum("av", z["kunde"], mod=2) else "", fr[1]), [A("", f"buchhaltung@{DOMAIN}")], subj,
                 tstamp(z["datum"], ("av", z["zahlung"]), 8, 16), body, lang="en" if en else "de")
        S.post(m, "zahlungsavis", z["zahlung"], thread=f"AV-{z['zahlung']}")


# ---------------------------------------------------------------- payment reminders (other customers)
def reminders(S, sample=False):
    rows = [f for f in V.facturas_venta if f["status"] == "überfällig" and f["kunde"] != "C6" and f["art"] == "RE"]
    out_ = []
    for f in rows:
        d0 = add_bd(pd(f["faellig"]), 3)
        if in_docs(d0):
            out_.append((d0, f))
    if sample:
        out_ = out_[:1]
    jh = kv("P1069") if "1069" in IDX()["emp"] else kv("kv03")
    for d0, f in out_:
        c = cust(f["kunde"])
        to = C(f["kunde"], "kreditoren")
        m = send(jh, [to], f"Zahlungserinnerung Rechnung {f['beleg']}", tstamp(d0, ("zr", f["beleg"]), 9, 12),
                 f"Sehr geehrte Damen und Herren,\n\nsicher ist es Ihrer Aufmerksamkeit entgangen: Unsere Rechnung "
                 f"{f['beleg']} vom {dd(f['datum'])} über {eur(f['brutto'])} war am {dd(f['faellig'])} fällig. Bitte "
                 "überweisen Sie den Betrag in den nächsten Tagen. Sollte sich Ihre Zahlung mit diesem Schreiben gekreuzt "
                 "haben, betrachten Sie es bitte als gegenstandslos.\n\n" + kv_signature("P1069" if jh[1] != kv("kv03")[1] else "kv03"),
                 cc=[kv("kv03")], atts=[MD.mahnung_pdf(f["kunde"], d0, 0, [f["beleg"]], "P1069")])
        S.post(m, "zahlungserinnerung", f["beleg"], thread=f"ZE-{f['beleg']}")


# ---------------------------------------------------------------- material certificates from Edelstahl Brehm
def certs31(S, sample=False):
    rows = [c for c in V.certificados_material if in_docs(c["datum"]) and c["lieferant"] == "S003" and c["abgelegt"] == "true"]
    if sample:
        rows = rows[:1]
    s = supplier("S003")
    for c in rows:
        m = send(A(f"{s['short']} Qualitätswesen", f"qs@{s['domain']}"), [A("", f"qualitaet@{DOMAIN}")],
                 f"Abnahmeprüfzeugnis 3.1 {c['zeugnis']} – Lieferung {dd(c['datum'])}", tstamp(c["datum"], ("z", c["zeugnis"]), 6, 14),
                 f"Sehr geehrte Damen und Herren,\n\nanbei das Abnahmeprüfzeugnis nach {c['norm']} Nr. {c['zeugnis']} zu "
                 f"unserer heutigen Lieferung:\n\nWerkstoff: {c['material']}\nSchmelze: {c['schmelze']}\n\n"
                 "Das Zeugnis wurde elektronisch erstellt und ist ohne Unterschrift gültig.\n\n" + sup_sig("S003", role="Qualitätswesen"),
                 atts=att("zert", "cert31_attachment", c["zeugnis"]))
        S.post(m, "zeugnis31", c["zeugnis"], thread=f"Z31-{c['zeugnis']}")


# ---------------------------------------------------------------- alloy surcharge notices and K&V's monthly table
def alloy(S, sample=False):
    s = supplier("S003")
    mt = {r["monat"]: r for r in V.mtz_tarifas}
    months = [m for m in sorted(mt) if DOC_FROM.strftime("%Y-%m") <= m <= DOC_TO.strftime("%Y-%m")]
    if sample:
        months = months[:1]
    for mo in months:
        y, m = map(int, mo.split("-"))
        r = mt[mo]
        prev = mt.get(f"{y if m > 1 else y - 1}-{(m - 1) or 12:02d}")
        lz = dec(r["legierungszuschlag_14305_lieferant"])
        d0 = D(y, m, 1)
        d0 = d0 - dt.timedelta(days=3)
        while d0.weekday() > 4:
            d0 -= dt.timedelta(days=1)
        m1 = send(A(s["sales_contact"], s["sales_mail"]), [kv("kv05")], f"Legierungszuschlag {mon_de(y, m)}",
                  tstamp(d0, ("lz", mo), 8, 11),
                  f"Sehr geehrter Herr Becker,\n\nder Legierungszuschlag für Lieferungen im {mon_de(y, m)} beträgt:\n\n"
                  f"1.4305: {de(lz)} €/kg" + (f" (Vormonat {de(dec(prev['legierungszuschlag_14305_lieferant']))} €/kg)" if prev else "")
                  + f"\n1.4404: {de(lz + Decimal('0.62'))} €/kg\n\n" + sup_sig("S003"))
        a = att("einkauf", "mtz_attachment", mo)
        m2 = forward(m1, kv("kv05"), [kv("kv06"), kv("P1226")], later(m1, 75),
                     f"Hallo zusammen,\n\nanbei die Zuschlagstabelle für {mon_de(y, m)}. MTZ für Kunden: Edelstahl "
                     f"{de(dec(r['mtz_kunde_edelstahl']), 4)} €/kg, Stahl {de(dec(r['mtz_kunde_stahl']), 4)} €/kg.\n\nGruß\nThomas",
                     atts=a)
        S.thread([m1, m2], "legierungszuschlag", mo, thread=f"LZ-{mo}")


# ---------------------------------------------------------------- weekly shipping plan (Uwe Krüger)
def shipping(S, sample=False):
    X = IDX()
    weeks = defaultdict(list)
    for e in V.entregas:
        d_ = pd(e["datum"])
        if in_docs(d_):
            weeks[d_.isocalendar()[:2]].append(e)
    keys = sorted(weeks)
    if sample:
        keys = keys[:1]
    for (y, w) in keys:
        es = sorted(weeks[(y, w)], key=lambda e: (e["datum"], e["kunde"]))
        mon = dt.date.fromisocalendar(y, w, 1)
        send_day = mon - dt.timedelta(days=3)
        lines = []
        for e in es:
            c = cust(e["kunde"])
            lines.append(f"{dd(e['datum'])}  {c['kurzname'][:22]:<22}  Auftrag {e['auftraege'].replace('|', ', '):<18}  "
                         f"{qty(dec(e['gewicht_kg']), 'kg'):>12}  {e['spediteur']}" + ("  (kostenlose Ersatzlieferung)" if e["kostenlos"] == "true" else ""))
        tot = sum(dec(e["gewicht_kg"]) for e in es)
        m = send(kv("kv11"), [kv("kv06"), kv("kv08")], f"Versandplanung KW {w:02d}/{y}", tstamp(send_day, ("vp", y, w), 13, 16),
                 f"Hallo zusammen,\n\nhier die Versandplanung für KW {w} ({len(es)} Sendungen, ca. {qty(tot.quantize(Decimal(1)), 'kg')}):\n\n"
                 + "\n".join(lines) + "\n\nÄnderungen bitte bis Montag 10 Uhr an mich. Ammertal ist für Mo/Mi/Fr gebucht.\n\n"
                 "Gruß\nUwe\n\n--\nUwe Krüger · Leiter Logistik & Versand · Tel. " + person("kv11")["tel"],
                 cc=[kv("P1207"), kv("P1226")])
        S.post(m, "versandplanung", f"KW{w:02d}/{y}", thread=f"VP-{y}-{w:02d}")


# ---------------------------------------------------------------- delivery-date questions from customers
def date_questions(S, sample=False):
    X = IDX()
    cands = [e for e in V.entregas if in_docs(e["datum"]) and e["kunde"] in TOP10 + ["C11", "C12", "C13"]
             and kam(e["kunde"]) in EXPORTED_KAM and e["kostenlos"] == "false"]
    cands = [e for e in cands if hnum("dq", e["lieferschein"], mod=100) < 12]
    if sample:
        cands = cands[:1]
    for e in cands:
        code = e["kunde"]
        c = cust(code)
        en = c["sprache"] == "Englisch"
        disp = C(code, "logistik")
        order = e["auftraege"].split("|")[0]
        o = X["pv"].get(order, {})
        ref = o.get("kunden_bestellnr", order)
        l = X["enl"][e["lieferschein"]][0]
        ask = add_bd(pd(e["datum"]), -0) - dt.timedelta(days=4)
        while ask.weekday() > 4:
            ask -= dt.timedelta(days=1)
        k = kam(code)
        if en:
            m1 = send(disp, [kv(k)], f"Delivery date {ref} – part {l['kunden_teilenr']}", tstamp(ask, ("dq", e["lieferschein"]), 7, 12),
                      f"Hello,\n\ncould you please confirm the delivery date for part {l['kunden_teilenr']} ({qty(l['menge'])} pcs) "
                      f"from our call-off {ref}? Our assembly line needs the parts next week.\n\n"
                      + ext_sig(disp[0], "Logistics", code, lang="en"), lang="en")
            b = (f"Hello Mr {disp[0].split()[-1]},\n\nthe parts will ship on {dd(e['datum'])} with {e['spediteur']} "
                 f"(delivery note will follow by e-mail).\n\n" + kv_signature(k, lang="en"))
        else:
            m1 = send(disp, [kv(k)], f"Liefertermin {ref} – Sachnr. {l['kunden_teilenr']}", tstamp(ask, ("dq", e["lieferschein"]), 7, 12),
                      ("Hallo Herr Neumann,\n\n" if k == "kv07" else "Hallo Frau Wagner,\n\n") +
                      f"können Sie mir bitte den Liefertermin für Sachnr. {l['kunden_teilenr']} "
                      f"(Rev. {l['revision']}, {qty(l['menge'])} Stk) aus {ref} bestätigen? Wir haben nur noch "
                      "Bestand für wenige Tage.\n\n" + ext_sig(disp[0], "Disposition", code))
            b = (f"Hallo Herr {disp[0].split()[-1]},\n\n" if disp[0].split()[0] in MALE else f"Hallo Frau {disp[0].split()[-1]},\n\n")
            b += (f"die Teile gehen am {dd(e['datum'])} mit {e['spediteur']} raus, Lieferschein folgt mit der Ware.\n\n"
                  + kv_signature(k, mobile=(k == 'kv07')))
        m2 = reply(m1, kv(k), later(m1, 90 + hnum("dq2", e["lieferschein"], mod=200)), b, lang="en" if en else "de")
        S.thread([m1, m2], "liefertermin", e["lieferschein"], thread=f"LT-{e['lieferschein']}")


# ---------------------------------------------------------------- invoices without PO: Melanie asks Thomas
def po_questions(S, sample=False):
    rows = [f for f in V.facturas_compra if in_docs(f["eingang"]) and f["bestellnr_angegeben"] == "false"
            and f["bestellungen"] and f["status"] not in ("in Prüfung",)]
    rows = [f for f in rows if hnum("poq", f["sap_beleg"], mod=100) < 25]
    if sample:
        rows = rows[:1]
    for f in rows:
        s = supplier(f["lieferant"])
        d0 = add_bd(pd(f["eingang"]), 1)
        m1 = send(kv("kv04"), [kv("kv05")], f"Rechnung {s['short']} {f['lieferant_re_nr']} – welche Bestellung?",
                  tstamp(d0, ("poq", f["sap_beleg"]), 8, 12),
                  f"Hallo Thomas,\n\nauf der Rechnung {f['lieferant_re_nr']} von {s['short']} ({eur(f['netto'])} netto) steht "
                  "keine Bestellnummer, nur deren Lieferschein. Weißt du, zu welcher Bestellung das gehört?\n\nDanke\nMelanie")
        m2 = reply(m1, kv("kv05"), later(m1, 40 + hnum("poq2", f["sap_beleg"], mod=180)),
                   f"Hi Melanie,\n\ndas ist Bestellung {f['bestellungen'].replace('|', ' und ')}, Wareneingang "
                   f"{f['wareneingaenge'].replace('|', ', ') or 'folgt'}. Passt so.\n\nThomas")
        S.thread([m1, m2], "rechnungspruefung", f["sap_beleg"], thread=f"POQ-{f['sap_beleg']}")


# ---------------------------------------------------------------- supplier ISO certificates about to expire
def supplier_certs(S, sample=False):
    rows = [c for c in V.certificados if c["inhaber"].startswith("S") and "2026-06-01" <= c["gueltig_bis"] <= "2026-12-31"]
    if sample:
        rows = rows[:1]
    for c in rows:
        s = supplier(c["inhaber"])
        d0 = pd(c["gueltig_bis"]) - dt.timedelta(days=30)
        while d0.weekday() > 4:
            d0 -= dt.timedelta(days=1)
        if d0 < DOC_FROM:
            d0 = add_bd(DOC_FROM, hnum("sc", c["nr"], mod=8))
        m1 = send(kv("kv10"), [A(s["contact"], s["contact_mail"])], f"Ihr Zertifikat {c['norm']} Nr. {c['nr']} – Gültigkeit",
                  tstamp(d0, ("sc", c["nr"]), 9, 15),
                  f"Sehr geehrte Damen und Herren,\n\nlaut unserer Lieferantenakte läuft Ihr Zertifikat {c['norm']} "
                  f"Nr. {c['nr']} ({c['aussteller']}) am {dd(c['gueltig_bis'])} ab. Bitte senden Sie uns das Folgezertifikat "
                  "bzw. eine Bestätigung des Rezertifizierungsaudits, sobald es vorliegt.\n\n" + kv_signature("kv10"),
                  cc=[A("", f"einkauf@{DOMAIN}")])
        msgs = [m1]
        if "Folgezertifikat liegt nicht vor" not in c["notiz"]:
            m2 = reply(m1, A(s["contact"], s["contact_mail"]), later(m1, 60 * 24 * 2),
                       "Sehr geehrte Frau Dr. Lange,\n\ndas Rezertifizierungsaudit ist terminiert; das neue Zertifikat senden "
                       "wir Ihnen nach Erhalt unaufgefordert zu.\n\n" + sup_sig(c["inhaber"], s["contact"], "Qualitätsmanagement"))
            msgs.append(m2)
        else:
            d2 = add_bd(pd(c["gueltig_bis"]), 10)
            m2 = reply(m1, kv("kv10"), at(d2, 10, 5),
                       f"Sehr geehrte Damen und Herren,\n\nwir haben bisher keine Rückmeldung erhalten. Ihr Zertifikat ist "
                       f"seit dem {dd(c['gueltig_bis'])} abgelaufen. Bitte senden Sie uns umgehend den aktuellen Stand.\n\n"
                       + kv_signature("kv10"), to=[A(s["contact"], s["contact_mail"])], cc=[kv("kv05")])
            msgs.append(m2)
        S.thread(msgs, "lieferantenzertifikat", c["nr"], thread=f"ZERT-{c['nr']}")


# ---------------------------------------------------------------- outgoing ZUGFeRD questions (a few)
def zugferd_replies(S, sample=False):
    X = IDX()
    rows = sorted([f for f in V.facturas_venta if f["format"].startswith("ZUGFeRD") and f["art"] == "RE"],
                  key=lambda f: f["beleg"])
    pick = [f for f in rows if f["kunde"] in ("C2", "C9", "C4")][:3]
    if sample:
        pick = pick[:1]
    for f in pick:
        c = cust(f["kunde"])
        fr = C(f["kunde"], "kreditoren")
        m1 = send(fr, [kv("kv03")], f"Ihre Rechnung {f['beleg']} – Rückfrage", tstamp(add_bd(pd(f["datum"]), 2), ("zq", f["beleg"]), 9, 15),
                  f"Sehr geehrter Herr Hofmann,\n\nIhre Rechnung {f['beleg']} vom {dd(f['datum'])} ist als ZUGFeRD bei uns "
                  "eingegangen, unser System hat die Bestellnummer aus der XML aber nicht zuordnen können. Können Sie bitte "
                  "prüfen, ob im Feld BuyerReference die Bestellnummer steht? Die Rechnung hängt an.\n\n"
                  + ext_sig(fr[0], "Kreditorenbuchhaltung", f["kunde"]), atts=att("einvoice", "outgoing_attachment", f["beleg"]))
        m2 = reply(m1, kv("kv03"), later(m1, 120),
                   f"Sehr geehrte{'r Herr' if fr[0].split()[0] in MALE else ' Frau'} {fr[0].split()[-1]},\n\n"
                   f"in der XML steht Ihre Bestellnummer {f['kunden_bestellnr']} im Feld BuyerOrderReferencedDocument, "
                   "BuyerReference ist leer. Wir stellen das ab der nächsten Rechnung um und befüllen beide Felder.\n\n"
                   + kv_signature("kv03"), atts=[])
        S.thread([m1, m2], "ausgangsrechnung", f["beleg"], thread=f"ZF-{f['beleg']}")


# ---------------------------------------------------------------- short internal coordination
INTERNAL = [
    ("kv07", "kv15", "Zeichnungsindex {tn}", "Hi Michael,\n\n{kunde} hat für Sachnr. {tn} einen neuen Zeichnungsindex "
     "angekündigt. Weißt du schon, ob sich an der Querbohrung was ändert? Dann müssten wir das Programm anpassen.\n\nFlorian",
     "Hi Florian,\n\nnur Toleranz am Außendurchmesser, Programm bleibt. Ich schicke dir die Änderungsbewertung.\n\nMichael"),
    ("kv06", "kv03", "Offene Posten {kunde}", "Hallo Jörg,\n\nich habe nächste Woche einen Termin bei {kunde}. Gibt es "
     "aktuell überfällige Posten, die ich ansprechen sollte?\n\nKatrin",
     "Hallo Katrin,\n\nnein, {kunde} zahlt pünktlich, alles im Ziel.\n\nJörg"),
    ("kv05", "kv04", "Zahllauf Freitag – {sup}", "Hallo Melanie,\n\nkannst du bitte darauf achten, dass {sup} am Freitag mit "
     "Skonto rausgeht? Die haben letzte Woche nachgefragt.\n\nDanke, Thomas",
     "Hallo Thomas,\n\nist im Zahlvorschlag drin, mit 2 % Skonto.\n\nViele Grüße\nMelanie"),
    ("kv10", "kv07", "Erstmuster {kunde}", "Hallo Florian,\n\ndie Erstmuster für {kunde} sind gemessen, EMPB geht morgen "
     "raus. Ein Maß am Einstich liegt an der oberen Toleranzgrenze, ist aber i. O.\n\nPetra",
     "Danke Petra, ich kündige es beim Kunden an.\n\nFlorian"),
    ("kv06", "kv07", "Forecast Q1 {kunde}", "Florian,\n\nhast du von {kunde} schon einen Forecast für Q1? Stefan braucht die "
     "Zahlen für die Kapazitätsplanung bis Freitag.\n\nKatrin",
     "Kommt laut Einkauf nächste Woche, ich hake nach.\n\nVG Florian"),
]


def internal(S, sample=False):
    r = rng("int")
    days = []
    d_ = DOC_FROM
    while d_ <= DOC_TO:
        if is_bd(d_) and not (D(2026, 8, 3) <= d_ <= D(2026, 8, 14)):
            days.append(d_)
        d_ += dt.timedelta(days=1)
    picks = sorted(r.sample(days, 20))
    if sample:
        picks = picks[:1]
    custs = ["Brennwald", "Hessler", "Rheintal", "Feldberg", "Lauterbach", "Alpstein", "Donautal", "Klein", "Gaiser"]
    sups = [supplier(c)["short"] for c in ("S010", "S011", "S013", "S022", "S041")]
    arts = [a for a in V.articulos if a["kunde"] in ("C1", "C2")]
    for i, d_ in enumerate(picks):
        a, b, subj, t1, t2 = INTERNAL[i % len(INTERNAL)]
        art = arts[hnum("ia", i, mod=len(arts))]
        fill = dict(kunde=custs[hnum("ic", i, mod=len(custs))], sup=sups[hnum("is", i, mod=len(sups))],
                    tn=art["kunden_teilenr"])
        if "{tn}" in subj:
            fill["kunde"] = cust(art["kunde"])["kurzname"]
        m1 = send(kv(a), [kv(b)], subj.format(**fill), tstamp(d_, ("int", i), 8, 16), t1.format(**fill))
        m2 = reply(m1, kv(b), later(m1, 25 + hnum("ir", i, mod=150)), t2.format(**fill))
        S.thread([m1, m2], "intern", f"INT-{i + 1:02d}", thread=f"INT-{i + 1:02d}")


def build(S, sample=False):
    for fn in (invoices, rejections, calloffs, quotes, advices, reminders, certs31, alloy, shipping, date_questions,
               po_questions, supplier_certs, zugferd_replies, internal):
        fn(S, sample=sample)
