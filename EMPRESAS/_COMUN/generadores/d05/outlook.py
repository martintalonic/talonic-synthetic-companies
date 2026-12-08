"""Outlook (Microsoft 365): three mailboxes exported as one .eml per message.

- spedycja@ (dispatch shared mailbox: Tomasz Wójcik, Kamil Lewandowski and team): spot orders and price
  confirmations, orders to subcontractors (PZ PDF), drivers' POD photos, subcontractors' CMR photos and scans (one per
  subcontracted international order, on its `pod_received` day), waiting reports, delay notices, noise.
- rozliczenia@ (billing shared mailbox: Ewa Szymańska's team): monthly invoices to foreign clients, payment advices,
  reminders, the client's debit note, the rename notice, the rate card addendum, a duplicate-invoice request, claims.
- k.nowak@ (CEO): management reports, sales, fleet, insurance, newsletters and spam.
Every fact in a message comes from the ground truth; correos.csv in verdad lists each message."""
import datetime as dt
import io
import os
from collections import defaultdict
from decimal import Decimal
from zoneinfo import ZoneInfo

from reportlab.lib.units import mm
from reportlab.platypus import Spacer, Table, TableStyle

from . import base as B
from . import cmr as CM
from . import ksef as KS
from .base import D, dd, dtm, dec, pl, d_pl, P, table

TZ = ZoneInfo("Europe/Warsaw")
FOLDER = "Correo - Outlook"
SPED, ROZL, CEO = B.MAILBOX["spedycja"], B.MAILBOX["rozliczenia"], B.MAILBOX["zarzad"]
BOXES = {"spedycja": SPED, "rozliczenia": ROZL, "zarzad": CEO}
DNI_EN = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DNI_DE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]


class Mail:
    def __init__(self):
        self.boxes = {k: D.Mailbox(B.out(FOLDER, v)) for k, v in BOXES.items()}
        self.log = []
        self.n = 0

    def send(self, cat, when, frm, to, subject, body, cc=None, att=(), reply=None, refs="", lang="pl", boxes=None):
        """frm/to: (name, email). reply: previous message dict to quote. Returns the message dict."""
        when = when.replace(tzinfo=TZ) if when.tzinfo is None else when
        to_l = to if isinstance(to, list) else [to]
        cc_l = cc or []
        self.n += 1
        mid = f"<{D.h('wt', cat, self.n, subject, when.isoformat(), n=20).upper()}@{frm[1].split('@')[1]}>"
        full = body
        headers = {"X-Mailer": "Microsoft Outlook 16.0", "Content-Language": {"pl": "pl-PL", "de": "de-DE", "en": "en-GB"}[lang],
                   "Thread-Index": D.h("ti", subject.replace("RE: ", "").replace("AW: ", "").replace("Odp: ", ""), n=22)}
        irt, refl = None, None
        if reply:
            full = body + "\n\n" + quote(reply, lang)
            irt = reply["msgid"]
            refl = (reply.get("refs_chain") or []) + [reply["msgid"]]
        data = D.eml_bytes(frm=D.addr(*frm), to=[D.addr(*t) for t in to_l], cc=[D.addr(*c) for c in cc_l] or None,
                           subject=subject, date=when, body=full, msgid=mid, in_reply_to=irt, references=refl,
                           attachments=att, headers=headers)
        addrs = {frm[1]} | {t[1] for t in to_l} | {c[1] for c in cc_l}
        mine = [k for k, v in BOXES.items() if v in addrs] if boxes is None else boxes
        if frm[1] == B.PEOPLE["wt01"]["email"] or CEO in addrs:
            mine = sorted(set(mine) | {"zarzad"})
        for k in mine:
            self.boxes[k].add(when, subject, data)
        msg = dict(msgid=mid, date=when, frm=frm, to=to_l, cc=cc_l, subject=subject, body=body, refs_chain=refl or [],
                   lang=lang)
        self.log.append(dict(id=f"M{len(self.log) + 1:04d}", mailboxes="|".join(mine), date=when.strftime("%Y-%m-%d %H:%M"),
                             sender=frm[1], to="|".join(t[1] for t in to_l), cc="|".join(c[1] for c in cc_l),
                             subject=subject, category=cat, refs=refs, attachments="|".join(a[0] for a in att)))
        return msg

    def write(self):
        n = 0
        for k, mb in self.boxes.items():
            if mb.items:
                n += mb.write()
        return n


def _a(x):
    return f"{x[0]} <{x[1]}>"


def quote(m, lang):
    when = m["date"]
    if lang == "de":
        hdr = (f"Von: {_a(m['frm'])}\nGesendet: {DNI_DE[when.weekday()]}, {when:%d.%m.%Y %H:%M}\n"
               f"An: {'; '.join(_a(t) for t in m['to'])}\nBetreff: {m['subject']}")
    elif lang == "en":
        hdr = (f"From: {_a(m['frm'])}\nSent: {DNI_EN[when.weekday()]}, {when.day} {when:%B %Y %H:%M}\n"
               f"To: {'; '.join(_a(t) for t in m['to'])}\nSubject: {m['subject']}")
    else:
        hdr = (f"Od: {_a(m['frm'])}\nWysłano: {B.DNI[when.weekday()]}, {when.day} {B.MIES_D[when.month - 1]} "
               f"{when.year} {when:%H:%M}\nDo: {'; '.join(_a(t) for t in m['to'])}\nTemat: {m['subject']}")
    return "-----Original Message-----\n" + hdr + "\n\n" + m["body"]


def at(d, h, mi=0):
    return dt.datetime.combine(d, dt.time(h, mi))


def person(pid):
    p = B.PEOPLE[pid]
    return (p["name"], p["email"])


SPED_BOX = ("Spedycja Wisłotrans", SPED)
ROZL_BOX = ("Rozliczenia Wisłotrans", ROZL)


def sig_sped(pid="wt06"):
    return "\n\nPozdrawiam\n" + B.podpis(pid).replace(B.PEOPLE[pid]["email"], SPED)


def sig_rozl(pid="wt08"):
    return "\n\nZ poważaniem\n" + B.podpis(pid).replace(B.PEOPLE[pid]["email"], ROZL)


def contact(code):
    c = B.CUS[code]
    return (c["contact"], c["contact_email"])


def gmail(name, key):
    r = B.R("gm", key)
    base = B.D.fname(name).lower()
    tr = str.maketrans("ąćęłńóśźżäöüé", "acelnoszzaoue")
    import unicodedata
    base = unicodedata.normalize("NFKD", base.translate(tr)).encode("ascii", "ignore").decode()
    base = base.replace(" ", r.choice([".", "", "_"]))
    return f"{base}{r.choice(['', str(r.randint(70, 99)), str(r.randint(1, 9))])}@gmail.com"


def wd(d, r, h0=7, h1=16):
    return at(d, r.randint(h0, h1), r.randint(0, 59))


# ------------------------------------------------------------------ attachments
SS = B.styles(8.6)


def pz_pdf(k):
    """Order to a subcontractor (zlecenie przewozowe PZ)."""
    ords = [B.ORD_BY[x] for x in k["orders"].split("|")]
    o = ords[0]
    s = B.SUP[k["subcontractor"]]
    so, sd = B.SITES[o["origin"]], B.SITES[ords[-1]["dest"]]
    cost = None
    for p in B.PUR:
        if k["id"] in [l["kurs"] for l in B.PURL[p["id"]]]:
            cost = next(dec(l["net"]) for l in B.PURL[p["id"]] if l["kurs"] == k["id"])
    cur = o["currency"]
    rows = [["Załadunek", f"{so['name']}, {so['street']}, {so['postal']} {so['city']} ({so['country']})\n{B.dt_pl(dtm(o['load_slot']))}"],
            ["Rozładunek", f"{sd['name']}, {sd['street']}, {sd['postal']} {sd['city']} ({sd['country']})\n{B.dt_pl(dtm(ords[-1]['unload_slot']))}"],
            ["Towar", f"{o['goods']}, {sum(int(x['pallets']) for x in ords)} palet, {sum(int(x['weight_kg']) for x in ords)} kg"
             + (f", temp. {o['temp']}" if o["temp"] else "")],
            ["Pojazd", f"{k['sub_plate']} / {k['sub_trailer']}, kierowca {k['sub_driver']}"],
            ["Fracht", f"{pl(cost) if cost else '—'} {cur} netto" + (" + VAT 23%" if not B.LANES[k["lane"]]["intl"] == "true" else " (stawka 0%)")],
            ["Dokumenty", f"skan lub zdjęcie podpisanego CMR e-mailem na {B.MAILBOX['spedycja']} po rozładunku; "
                          "oryginał CMR wraz z fakturą pocztą na adres biura"],
            ["Płatność", "45 dni od otrzymania faktury i oryginału CMR (pocztą na adres biura)"]]
    story = [P("ZLECENIE PRZEWOZOWE", "h1", SS), P(f"nr {k['id'].replace('KR', 'PZ')} z dnia {d_pl(dd(o['received']))}", "b", SS),
             Spacer(1, 3 * mm),
             P(f"Zleceniodawca: {B.NAME}, {B.ADDR1}, {B.ADDR2}, NIP {B.NIP_F}", "n", SS),
             P(f"Przewoźnik: {s['name']}, {s['street']}, {s['postal']} {s['city']}, NIP {s['nip']}", "n", SS),
             Spacer(1, 3 * mm), table(rows, [30 * mm, 140 * mm], header=False, font_size=8.5, S=SS), Spacer(1, 3 * mm),
             P("Warunki: zlecenie realizowane na podstawie umowy o współpracy przewozowej. Przewoźnik oświadcza, że posiada "
               "ważne ubezpieczenie OCP. Postój ponad 24 h: 100 EUR/dobę. Zakaz przeładunków i doładunków. Kara za "
               "niepodstawienie pojazdu: 50% frachtu. Brak potwierdzenia w ciągu 30 min = akceptacja zlecenia.", "j", SS),
             Spacer(1, 6 * mm), P("Kamil Lewandowski – spedytor", "n", SS)]
    return B.D.pdf_bytes(story, title=f"Zlecenie {k['id'].replace('KR', 'PZ')}", author="Wisłotrans",
                         creator="KursPlan TMS", margins=(18, 18, 18, 18))


def debit_note_pdf(o, claim):
    c = B.CUS["K02"]
    S = B.styles(9)
    story = [P("Hausmann Küchen GmbH", "h2", S), P("Industriestraße 41 · 32051 Herford · Deutschland", "n", S),
             Spacer(1, 6 * mm), P(f"{B.NAME}\n{B.ADDR1}\n{B.ADDR2}\nPolen", "n", S), Spacer(1, 6 * mm),
             P("BELASTUNGSANZEIGE Nr. BA-2026-0871", "h2", S),
             P(f"Datum: {d_pl(dd(claim['opened']))}", "n", S),
             P(f"Betreff: Lieferverzug – Ihr Auftrag {o['id']}, unsere Bestellung {o['client_ref']}, CMR {o['cmr_no']}", "b", S),
             P(f"Die Anlieferung war für den {B.dt_pl(dtm(o['unload_slot']))} avisiert. Gemäß § 9 Abs. 2 des Rahmenvertrags "
               f"{next(u['id'] for u in B.UMOWY if u['client'] == 'K02' and u['kind'] == 'umowa_ramowa')} berechnen wir "
               "eine Vertragsstrafe für Lieferverzug über 4 Stunden.", "j", S),
             table([["Position", "Betrag"], ["Vertragsstrafe Lieferverzug", "250,00 EUR"], ["Summe", "250,00 EUR"]],
                   [120 * mm, 40 * mm], right=(1,), S=S, bold_rows=(-1,)),
             P("Der Betrag wird mit Ihrer nächsten Rechnung verrechnet. Keine Umsatzsteuer (Schadensersatz).", "n", S),
             Spacer(1, 8 * mm), P("Sabine Krüger\nLeiterin Beschaffungslogistik", "n", S)]
    return B.D.pdf_bytes(story, title="Belastungsanzeige BA-2026-0871", author="Hausmann Küchen GmbH", creator="SAP")


def avis_text(p, lang):
    inv = p["invoices"]
    if lang == "de":
        return (f"Sehr geehrte Damen und Herren,\n\nwir haben heute folgende Zahlung veranlasst:\n\nRechnung {inv}: "
                f"{pl(dec(p['amount']))} EUR" + (f"\nAbzug: Belastungsanzeige BA-2026-0871 (250,00 EUR)" if "potrącenie" in p["note"] else "")
                + f"\n\nZahlungsbetrag: {pl(dec(p['amount']))} EUR\nValuta: {d_pl(dd(p['date']))}\n\nMit freundlichen Grüßen\nKreditorenbuchhaltung\nHausmann Küchen GmbH")
    return (f"Dear Sir or Madam,\n\nplease find below our payment advice:\n\nInvoice {inv}: EUR {D.num_en(dec(p['amount']))}\n"
            f"Value date: {dd(p['date']).strftime('%d/%m/%Y')}\n\nKind regards,\nAccounts Payable")


# ------------------------------------------------------------------ categories
def spot_orders(M, sample):
    lst = [o for o in B.ORD if o["client"].startswith("S")]
    if sample:
        t19 = B.TRAPS["T19"]["refs"].split("|")
        lst = [B.ORD_BY[t19[0]]]
    t19 = B.TRAPS["T19"]["refs"].split("|")
    for o in lst:
        c = B.CUS[o["client"]]
        r = B.R("spot", o["id"])
        so, sd = B.SITES[o["origin"]], B.SITES[o["dest"]]
        recv = dd(o["received"])
        de = c["country"] == "DE"
        price = dec(o["freight_due"]) if o["id"] in t19 else dec(o["freight_billed"])
        cur = o["currency"]
        if de:
            subj = r.choice([f"Anfrage Transport {so['city']} – {sd['city']}", f"LKW gesucht {d_pl(dd(o['load_slot'][:10]))}"])
            body = (f"Guten Tag,\n\nwir benötigen einen Komplett-LKW (Plane, 13,6 m):\nBeladung: {so['name']}, {so['street']}, "
                    f"{so['postal']} {so['city']} am {d_pl(dd(o['load_slot'][:10]))} ab {o['load_slot'][11:]}\nEntladung: "
                    f"{sd['name']}, {sd['postal']} {sd['city']}\nWare: {o['pallets']} Paletten, {o['weight_kg']} kg\n\n"
                    f"Bitte um Ihr bestes Angebot.\n\nMit freundlichen Grüßen\n{c['contact']}\n{c['legal_name']}\n{c['street']}, "
                    f"{c['postal']} {c['city']}")
            m1 = M.send("spot_zapytanie", wd(recv, r, 7, 11), contact(o["client"]), SPED_BOX, subj, body, refs=o["id"], lang="de")
            body2 = (f"Guten Tag Herr {c['contact'].split()[-1]},\n\nvielen Dank für Ihre Anfrage. Wir bestätigen den Transport "
                     f"zum Preis von {pl(price)} EUR netto (Reverse Charge), Zahlungsziel {c['pay_days']} Tage.\nUnsere "
                     f"Auftragsnummer: {o['id']}. Fahrzeug und Fahrer teilen wir am Vortag der Beladung mit.\n\nMit freundlichen "
                     f"Grüßen\nKamil Lewandowski\nSpedycja / Disposition\n{B.NAME}\n{SPED} | {B.TEL}")
            M.send("spot_potwierdzenie", m1["date"] + dt.timedelta(minutes=r.randint(25, 140)), SPED_BOX,
                   contact(o["client"]), "AW: " + subj, body2, reply=m1, refs=o["id"], lang="de")
            continue
        subj = r.choice([f"Zapytanie o transport {so['city']} – {sd['city']} {d_pl(dd(o['load_slot'][:10]))}",
                         f"transport {o['pallets']} palet na {dd(o['load_slot'][:10]).strftime('%d.%m')}",
                         f"FTL {so['city']} > {sd['city']}", f"Wycena transportu – {c['legal_name'].split(' Sp.')[0]}"])
        body = (f"Dzień dobry,\n\nproszę o wycenę transportu:\nzaładunek: {so['name']}, {so['street']}, {so['postal']} {so['city']}"
                f" – {d_pl(dd(o['load_slot'][:10]))} od godz. {o['load_slot'][11:]}\nrozładunek: {sd['name']}, {sd['street']}, "
                f"{sd['postal']} {sd['city']} ({B.CC_NAME[sd['country']]})\ntowar: {o['goods']}, {o['pallets']} palet, "
                f"{o['weight_kg']} kg\n\nProszę o informację, czy macie wolne auto i za ile.\n\nPozdrawiam\n{c['contact']}\n"
                f"{c['legal_name']}\ntel. +48 {r.randint(500, 799)} {r.randint(100, 999)} {r.randint(100, 999)}")
        m1 = M.send("spot_zapytanie", wd(recv, r, 7, 12), contact(o["client"]), SPED_BOX, subj, body, refs=o["id"])
        if o["id"] == t19[1]:
            # the client offers less, Kamil accepts by e-mail; the TMS keeps the original price
            offer = dec(o["freight_due"])
            m2 = M.send("spot_oferta", m1["date"] + dt.timedelta(minutes=40), SPED_BOX, contact(o["client"]), "RE: " + subj,
                        f"Dzień dobry,\n\nmożemy podstawić auto. Cena: {pl(dec(o['freight_billed']))} zł netto + VAT."
                        + sig_sped(), reply=m1, refs=o["id"])
            m3 = M.send("spot_negocjacja", m2["date"] + dt.timedelta(minutes=r.randint(15, 50)), contact(o["client"]), SPED_BOX,
                        "RE: " + subj, f"Panie Kamilu,\n\nza drogo, mamy ofertę z giełdy za mniej. Możemy dać {pl(offer)} zł "
                        f"netto i zlecamy od razu.\n\nPozdrawiam\n{c['contact']}", reply=m2, refs=o["id"])
            M.send("spot_potwierdzenie", m3["date"] + dt.timedelta(minutes=r.randint(10, 30)), SPED_BOX, contact(o["client"]),
                   "RE: " + subj, f"Dzień dobry,\n\nok, zgoda – {pl(offer)} zł netto + VAT. Potwierdzam zlecenie {o['id']}, "
                   f"termin płatności {c['pay_days']} dni. Dane auta prześlę jutro rano." + sig_sped(), reply=m3, refs=o["id"])
            continue
        vat = " + VAT 23%" if cur == "PLN" or c["country"] == "PL" and sd["country"] == "PL" else " (stawka 0%, transport międzynarodowy)"
        body2 = (f"Dzień dobry,\n\ndziękujemy za zapytanie. Potwierdzamy przyjęcie zlecenia nr {o['id']}:\n"
                 f"cena: {pl(price)} {'zł' if cur == 'PLN' else 'EUR'} netto{vat}\ntermin płatności: {c['pay_days']} dni od "
                 f"daty faktury\nfaktura po otrzymaniu potwierdzenia dostawy (CMR / ePOD).\n\nDane pojazdu i kierowcy "
                 f"wyślemy dzień przed załadunkiem." + sig_sped())
        M.send("spot_potwierdzenie", m1["date"] + dt.timedelta(minutes=r.randint(20, 150)), SPED_BOX, contact(o["client"]),
               "RE: " + subj, body2, reply=m1, refs=o["id"])


def subcontractor_orders(M, sample):
    ks = [k for k in B.KUR if k["own"] == "false"]
    ks = ks[::10] if not sample else ks[:1]
    for k in ks:
        s = B.SUP[k["subcontractor"]]
        o = B.ORD_BY[k["orders"].split("|")[0]]
        r = B.R("pz", k["id"])
        t = wd(dd(o["received"]), r, 9, 16)
        pz = k["id"].replace("KR", "PZ")
        M.send("pz_podwykonawca", t, SPED_BOX, (s["name"], s["email"]), f"Zlecenie {pz} {B.LANES[k['lane']]['origin_city']} – "
               f"{B.LANES[k['lane']]['dest_city']}", f"Dzień dobry,\n\nw załączeniu zlecenie {pz}. Proszę o potwierdzenie "
               f"i podanie nr rej. auta.\nPo rozładunku proszę o skan/zdjęcie CMR mailem, oryginał CMR + faktura pocztą "
               f"na adres biura." + sig_sped(),
               att=[(f"{pz}.pdf", pz_pdf(k), "application/pdf")], refs=k["id"])


def driver_photos(M, sample):
    lst = [o for o in B.ORD if o["photo_pod"] == "true" and o["cmr_status"] == "signed" and B.KUR_BY[o["kurs"]]["own"] == "true"]
    if sample:
        lst = lst[:1]
    for o in lst:
        k = B.KUR_BY[o["kurs"]]
        drv = B.DRV[k["driver"]]
        vv, tt = B.VEH[k["vehicle"]], B.TRL[k["trailer"]]
        img = CM.draw_cmr(o, f"cmr|{o['id']}", vv["plate"], tt["plate"], drv["name"], CM.wt_carrier_lines())
        ph = CM.photo(img, f"photo|{o['id']}")
        buf = io.BytesIO()
        ph.save(buf, "JPEG", quality=78)
        t = dtm(o["unload_depart"]) + dt.timedelta(minutes=B.R("ph", o["id"]).randint(4, 40))
        rng = B.R("phn", o["id"])
        name = rng.choice([f"IMG_{t:%Y%m%d_%H%M%S}.jpg", f"WhatsApp Image {t:%Y-%m-%d} at {t:%H.%M.%S}.jpeg"])
        r = B.R("phm", o["id"])
        sd = B.SITES[o["dest"]]
        subj = r.choice([f"CMR {sd['city']}", "cmr", f"rozladunek {sd['city']} ok", f"{vv['plate']} cmr", ""])
        body = r.choice(["zdjecie cmr", f"rozładowany {sd['city']}, cmr w zalaczniku", "w zalaczniku",
                         f"Dzien dobry, cmr z {sd['city']}. Jade na baze."]) + "\n\nWysłane z mojego telefonu"
        M.send("pod_zdjecie", t + dt.timedelta(minutes=2), (drv["name"], gmail(drv["name"], drv["id"])), SPED_BOX,
               subj or "(brak tematu)", body, att=[(name, buf.getvalue(), "image/jpeg")], refs=o["id"])


def sub_cmr_photos(M, sample):
    """The carrier's office e-mails the signed CMR after unloading: dispatch marks the POD in the TMS that day
    (`pod_received`) and billing can invoice; the original comes later by post with the carrier's invoice."""
    lst = [o for o in B.ORD if o["pod_type"] == "CMR" and o["status"] == "zrealizowane" and o["cmr_status"] != "missing"
           and B.KUR_BY[o["kurs"]]["own"] == "false" and dd(o["pod_received"]) and dd(o["pod_received"]) <= B.TODAY]
    if sample:
        lst = lst[:1]
    for o in lst:
        k = B.KUR_BY[o["kurs"]]
        s = B.SUP[k["subcontractor"]]
        sd = B.SITES[o["dest"]]
        pz = k["id"].replace("KR", "PZ")
        r = B.R("subpod", o["id"])
        img = CM.sub_cmr(o)
        buf = io.BytesIO()
        t = wd(dd(o["pod_received"]), r, 8, 16)
        if r.random() < 0.6:   # the driver's phone photo, forwarded by the office
            tp = dtm(o["unload_depart"]) + dt.timedelta(minutes=r.randint(3, 50))
            CM.photo(img, f"subphoto|{o['id']}").save(buf, "JPEG", quality=72)
            att = (r.choice([f"IMG_{tp:%Y%m%d_%H%M%S}.jpg", f"WhatsApp Image {tp:%Y-%m-%d} at {tp:%H.%M.%S}.jpeg"]),
                   buf.getvalue(), "image/jpeg")
        else:                  # or the office scans the paper the driver brought back
            ts = (t - dt.timedelta(minutes=r.randint(3, 40))).timetuple()
            CM.scan_page(img, f"subscanmail|{o['id']}").save(buf, "PDF", resolution=CM.DPI, quality=40, creationDate=ts,
                                                             modDate=ts, producer="Scanner", creator="Scanner", title="")
            att = (r.choice([f"CMR {o['cmr_no']}.pdf", f"CMR {pz}.pdf", f"skan_cmr_{o['cmr_no']}.pdf"]), buf.getvalue(),
                   "application/pdf")
        post = ("razem z fakturą" if s["invoicing"] == "order" else "z fakturą zbiorczą za " + B.MIES[dd(o["delivered"]).month - 1])
        subj = r.choice([f"CMR {pz}", f"CMR do zlecenia {pz}", f"{pz} – CMR {sd['city']}", f"{k['sub_plate']} CMR {o['cmr_no']}",
                         f"rozładunek {sd['city']} – CMR"])
        sig = f"\n\nPozdrawiam\n{s['name']}\n{s['street']}, {s['postal']} {s['city']}\nNIP {s['nip']}"
        body = r.choice([
            f"Dzień dobry,\n\nw załączeniu CMR nr {o['cmr_no']} do zlecenia {pz}. Rozładunek {B.d_pl(dd(o['delivered']))}, "
            f"{sd['city']}.\nOryginał prześlemy pocztą {post}.",
            f"Dzień dobry,\nprzesyłam podpisany CMR – zlecenie {pz}, auto {k['sub_plate']}. Oryginał wyślemy {post}.",
            f"W załączeniu CMR {pz}, towar rozładowany bez uwag." if not o["remarks_cmr"] else
            f"W załączeniu CMR {pz}. Odbiorca wpisał uwagi w CMR – proszę sprawdzić.",
            f"Dzień dobry,\nCMR z rozładunku w {sd['city']} ({pz}) w załączniku."]) + sig
        M.send("pod_podwykonawca", t, (s["name"], s["email"]), SPED_BOX, subj, body,
               att=[att], refs=o["id"])


def waiting_reports(M, sample):
    big = [s for s in B.SUR if s["kind"] == "postój" and int(s["excess_min"]) >= 120]
    big.sort(key=lambda s: (s["order"], s["stop"]))
    t04 = set(B.TRAPS["T04"]["refs"].split("|"))
    sel = [s for s in big if B.KUR_BY[B.ORD_BY[s["order"]]["kurs"]]["own"] == "true"]
    if sample:
        sel = [s for s in sel if f"{s['order']} ({s['stop']})" in t04][:1]
    else:
        trap = [s for s in sel if f"{s['order']} ({s['stop']})" in t04][::2]
        rest = [s for s in sel if f"{s['order']} ({s['stop']})" not in t04]
        sel = sorted(trap + B.R("waitsel").sample(rest, min(26, len(rest))), key=lambda s: (s["order"], s["stop"]))
    for s in sel:
        o = B.ORD_BY[s["order"]]
        k = B.KUR_BY[o["kurs"]]
        drv = B.DRV[k["driver"]]
        r = B.R("wait", o["id"], s["stop"])
        if s["stop"] == "załadunek":
            sid, t0 = o["origin"], dtm(o["load_arrive"])
        else:
            sid = o["dest"] if s["stop"] == "rozładunek" else o["second_drop"]
            t0 = dtm(o["unload_arrive"])
        site = B.SITES[sid]
        t = t0 + dt.timedelta(minutes=150 + r.randint(0, 60))
        gdzie = "zaladunku" if s["stop"] == "załadunek" else "rozladunku"
        body = r.choice([f"Stoje na {gdzie} w {site['city']} od {t0:%H:%M}, dalej nic. Mowia ze brak ludzi na rampie.",
                         f"Dzien dobry, {B.VEH[k['vehicle']]['plate']}, czekam w {site['city']} ({site['name'][:30]}) od {t0:%H:%M}. "
                         f"Prosze o info dla klienta.",
                         f"Kolejka na bramie w {site['city']}, jestem od {t0:%H:%M}. Pewnie postoj bedzie."]) + "\n\nWysłane z mojego telefonu"
        m1 = M.send("postoj_zgloszenie", t, (drv["name"], gmail(drv["name"], drv["id"])), SPED_BOX,
                    f"postoj {site['city']} {o['id']}" if r.random() < 0.5 else f"czekam {site['city']}", body, refs=o["id"])
        reply = r.choice(["Ok, przyjąłem. Zapisuję postój, doliczymy klientowi.", "Dzięki za info, zgłoszę do klienta.",
                          "Przyjąłem, proszę dać znać o godzinie wyjazdu."])
        M.send("postoj_odpowiedz", t + dt.timedelta(minutes=r.randint(5, 35)), SPED_BOX,
               (drv["name"], gmail(drv["name"], drv["id"])), "RE: " + m1["subject"], reply + "\n\nKamil Lewandowski\nSpedycja Wisłotrans",
               reply=m1, refs=o["id"])


def delays(M, sample):
    lst = []
    for o in B.ORD:
        if o["status"] != "zrealizowane" or not o["unload_arrive"]:
            continue
        late = (dtm(o["unload_arrive"]) - dtm(o["unload_slot"])).total_seconds() / 3600
        if late > 0.4 and B.CUS[o["client"]]["kind"] == "contract":
            lst.append(o)
    lst = lst[::3][:18] if not sample else lst[:1]
    for o in lst:
        c = B.CUS[o["client"]]
        r = B.R("delay", o["id"])
        slot = dtm(o["unload_slot"])
        t = slot - dt.timedelta(minutes=r.randint(60, 180))
        eta = dtm(o["unload_arrive"])
        if c["lang"] == "de":
            body = (f"Sehr geehrte Frau {c['contact'].split()[-1]},\n\nunser Fahrzeug für Auftrag {o['client_ref']} (unsere Nr. "
                    f"{o['id']}) wird sich wegen Stau verspäten. Neue ETA: {eta:%d.%m.%Y %H:%M}.\nWir bitten um Verständnis."
                    f"\n\nMit freundlichen Grüßen\nKamil Lewandowski\nWisłotrans Logistyka – Disposition")
            M.send("opoznienie", t, SPED_BOX, contact(o["client"]), f"Verspätung Auftrag {o['client_ref']}", body, refs=o["id"], lang="de")
        elif c["lang"] == "en":
            body = (f"Dear {c['contact'].split()[0]},\n\nour truck for your order {o['client_ref']} (our ref. {o['id']}) is delayed "
                    f"(traffic / road works). New ETA: {eta:%d/%m/%Y %H:%M}.\n\nApologies for the inconvenience.\n\nKind regards,\n"
                    f"Kamil Lewandowski\nWisłotrans Logistyka – Dispatch")
            M.send("opoznienie", t, SPED_BOX, contact(o["client"]), f"Delay – order {o['client_ref']}", body, refs=o["id"], lang="en")
        else:
            body = (f"Dzień dobry,\n\nauto ze zlecenia {o['client_ref']} (nasz nr {o['id']}) będzie opóźnione – korek na "
                    f"trasie. Nowa godzina przyjazdu: ok. {eta:%H:%M} ({d_pl(eta.date())}).\nPrzepraszamy za utrudnienia." + sig_sped())
            M.send("opoznienie", t, SPED_BOX, contact(o["client"]), f"Opóźnienie – zlecenie {o['client_ref']}", body, refs=o["id"])


def billing(M, sample):
    # monthly invoices to foreign clients with the PDF visualisations
    for code in ("K02", "K05", "K09", "K12"):
        c = B.CUS[code]
        invs = [i for i in B.INV if i["client"] == code and i["kind"] == "FV"]
        months = sorted({i["issue"][:7] for i in invs})
        if sample:
            months = months[:1] if code == "K02" else []
        for m in months:
            sel = [i for i in invs if i["issue"][:7] == m]
            last = max(dd(i["issue"]) for i in sel)
            r = B.R("billmail", code, m)
            t = wd(B.dt.date.fromordinal(last.toordinal()), r, 10, 15)
            att = [(KS.pdf_name(i), KS.invoice_pdf_bytes(i), "application/pdf") for i in sel]
            if c["lang"] == "de":
                body = (f"Sehr geehrte Frau {c['contact'].split()[-1]},\n\nanbei erhalten Sie unsere Rechnung(en) "
                        f"{', '.join(i['id'] for i in sel)} (KSeF). Die CMR-Originale senden wir per Post.\n\nMit freundlichen Grüßen\n"
                        f"Ewa Szymańska\nKierownik ds. Rozliczeń / Abrechnung\n{B.NAME}\n{ROZL}")
                subj = f"Rechnung(en) Wisłotrans – Leistungen {sel[0]['period'][5:7]}/{sel[0]['period'][:4]}"
            else:
                body = (f"Dear {c['contact'].split()[0]},\n\nplease find attached our invoice(s) {', '.join(i['id'] for i in sel)} "
                        f"issued in the Polish KSeF system. Original CMR notes follow by post.\n\nKind regards,\nEwa Szymańska\n"
                        f"Billing Manager\n{B.NAME}\n{ROZL}")
                subj = f"Invoices Wisłotrans {m[5:]}/{m[:4]}"
            M.send("faktury_wysylka", t, ROZL_BOX, contact(code), subj, body, att=att, refs="|".join(i["id"] for i in sel),
                   lang="de" if c["lang"] == "de" else "en")
    # payment advices from Hausmann and VDM
    for p in B.PAY:
        if p["client"] not in ("K02", "K05") or p["note"] == "saldo otwarcia":
            continue
        if sample and "potrącenie" not in p["note"]:
            continue
        r = B.R("avis", p["id"])
        lang = "de" if p["client"] == "K02" else "en"
        M.send("awizo_platnosci", wd(dd(p["date"]), r, 8, 12), (("Kreditorenbuchhaltung Hausmann", "kreditoren@hausmann-kuechen.de")
                                                               if lang == "de" else ("VDM Accounts Payable", "ap@vandermeulen-distributie.nl")),
               ROZL_BOX, "Zahlungsavis" if lang == "de" else "Remittance advice", avis_text(p, lang), refs=p["id"], lang=lang)
    # debit note (T11)
    t11 = B.TRAPS["T11"]["refs"].split("|")
    o, cl_ = B.ORD_BY[t11[0]], B.CLAIM_BY[t11[1]]
    M.send("nota_obciazeniowa", at(dd(cl_["opened"]), 11, 4), contact("K02"), [ROZL_BOX, ("Reklamacje Wisłotrans", f"reklamacje@{B.DOMAIN}")],
           f"Belastungsanzeige BA-2026-0871 – Auftrag {o['client_ref']}",
           f"Sehr geehrte Damen und Herren,\n\nanbei unsere Belastungsanzeige BA-2026-0871 wegen Lieferverzug (Auftrag "
           f"{o['client_ref']}). Der Betrag von 250,00 EUR wird mit der nächsten Zahlung verrechnet.\n\nMit freundlichen Grüßen\n"
           f"Sabine Krüger\nHausmann Küchen GmbH", att=[("BA-2026-0871.pdf", debit_note_pdf(o, cl_), "application/pdf")],
           refs="|".join(t11), lang="de")
    # rename notice (T18)
    M.send("zmiana_nazwy", at(dt.date(2026, 8, 24), 9, 41), contact("K04"), [ROZL_BOX],
           "Zmiana nazwy spółki – Detalix Automotive Poland Sp. z o.o.",
           "Szanowni Państwo,\n\ninformujemy, że z dniem 1 września 2026 r. nasza spółka zmienia nazwę na Detalix Automotive Poland "
           "Sp. z o.o. (wpis do KRS z dnia 19.08.2026). NIP, REGON, adres i numery rachunków pozostają bez zmian.\nProsimy o "
           "wystawianie faktur od 1.09.2026 na nową nazwę.\n\nZ poważaniem\nDział Finansowy\nDetalix Automotive Sp. z o.o.",
           refs="K04")
    if sample:
        return
    # rate-card addendum for Napoje Jantar (T07): sales tells dispatch and billing; TMS updated only in September
    an = next(u for u in B.UMOWY if u["client"] == "K07" and u["kind"] == "aneks_cennik" and u["valid_from"] == "2026-07-01")
    m1 = M.send("aneks_cennik", at(dd(an["signed"]) + dt.timedelta(days=1), 10, 12), person("wt09"),
                [ROZL_BOX, SPED_BOX], f"Jantar – aneks nr 2, nowy cennik od 1.07",
                f"Cześć,\n\npodpisaliśmy z Napojami Jantar aneks nr 2: cennik 2026 obowiązuje od 1 lipca 2026 r. (załadunki od "
                f"01.07). Skan aneksu i cennik są na serwerze w Umowach i Cennikach. Proszę o wprowadzenie stawek do TMS "
                f"przed końcem czerwca.\n\nMichał", refs="K07")
    M.send("aneks_cennik", at(dt.date(2026, 9, 1), 14, 5), SPED_BOX, [person("wt09"), ROZL_BOX], "RE: Jantar – aneks nr 2, nowy cennik od 1.07",
           "Michał,\n\nstawki Jantar 2026 wprowadzone w TMS (od dziś na nowych zleceniach).\n\nKamil", reply=m1, refs="K07")
    # duplicate invoice request (T08)
    t08 = B.TRAPS["T08"]["refs"].split("|")
    dup = B.INV_BY[t08[1]]
    o = B.ORD_BY[t08[2]]
    m1 = M.send("prosba_faktura", at(dd(dup["issue"]) - dt.timedelta(days=1), 13, 20), contact("K06"), ROZL_BOX,
                f"Prośba o osobną fakturę – zlecenie {o['client_ref']}",
                f"Dzień dobry,\n\nprosimy o wystawienie osobnej faktury za transport ze zlecenia {o['client_ref']} (Wasz nr {o['id']}) – "
                "koszt przenoszony na inny MPK.\n\nPozdrawiam\nNatalia Ratajczak\nElectra-Dom Sp. z o.o.", refs=o["id"])
    M.send("prosba_faktura", at(dd(dup["issue"]), 9, 2), ROZL_BOX, contact("K06"), "RE: " + m1["subject"],
           f"Dzień dobry,\n\nfaktura {dup['id']} wystawiona w KSeF (nr {dup['ksef_no']}), wizualizacja w załączniku." + sig_rozl("wt08"),
           att=[(KS.pdf_name(dup), KS.invoice_pdf_bytes(dup), "application/pdf")], reply=m1, refs=dup["id"])
    # claim T10: credit note sent to Meble Warta
    t10 = B.TRAPS["T10"]["refs"].split("|")
    fk = B.INV_BY[t10[2]]
    M.send("korekta", at(dd(fk["issue"]), 12, 30), ROZL_BOX, [contact("K01")], f"Faktura korygująca {fk['id']} – reklamacja {t10[1]}",
           f"Dzień dobry,\n\nw związku z uznaniem reklamacji {t10[1]} (brak 1 palety, zlec. {t10[0]}) przesyłamy fakturę "
           f"korygującą {fk['id']} do faktury {fk['corrects']}." + sig_rozl(), cc=[("Joanna Kozłowska", f"reklamacje@{B.DOMAIN}")],
           att=[(KS.pdf_name(fk), KS.invoice_pdf_bytes(fk), "application/pdf")], refs=fk["id"])
    # T19B: spot client disputes the invoice -> correction
    t19 = B.TRAPS["T19"]["refs"].split("|")
    o = B.ORD_BY[t19[1]]
    inv = next(i for i in B.INV if o["id"] in i["orders"].split("|") and i["kind"] == "FV")
    fkb = next((i for i in B.INV if i["kind"] == "FK" and i["corrects"] == inv["id"]), None)
    c = B.CUS[o["client"]]
    m1 = M.send("reklamacja_ceny", at(dd(inv["issue"]) + dt.timedelta(days=4), 9, 50), contact(o["client"]), ROZL_BOX,
                f"Faktura {inv['id']} – zła kwota", f"Dzień dobry,\n\nna fakturze {inv['id']} jest fracht {pl(dec(o['freight_billed']))} zł, "
                f"a uzgodniliśmy mailowo z p. Kamilem {pl(dec(o['freight_due']))} zł. Prosimy o korektę.\n\nPozdrawiam\n{c['contact']}",
                refs=inv["id"])
    if fkb:
        M.send("reklamacja_ceny", at(dd(fkb["issue"]), 11, 15), ROZL_BOX, contact(o["client"]), "RE: " + m1["subject"],
               f"Dzień dobry,\n\nprzepraszamy za pomyłkę – w załączeniu faktura korygująca {fkb['id']}." + sig_rozl(),
               att=[(KS.pdf_name(fkb), KS.invoice_pdf_bytes(fkb), "application/pdf")], reply=m1, refs=fkb["id"])
    # reminders for overdue invoices (Kartonex, Ceramika, spot)
    for code in ("K11", "K08", "K04", "S06", "S04"):
        for m in ("2026-08", "2026-10", "2026-11"):
            d0 = dt.date(int(m[:4]), int(m[5:]), 10)
            over = [i for i in B.INV if i["client"] == code and i["kind"] == "FV" and dd(i["due"]) < d0 and
                    not any(i["id"] == p["invoices"] and dd(p["date"]) <= d0 for p in B.PAY)]
            if not over:
                continue
            r = B.R("rem", code, m)
            lst = "\n".join(f"- {i['id']} z {d_pl(dd(i['issue']))}, termin {d_pl(dd(i['due']))}, {pl(dec(i['gross']))} {i['currency']}" for i in over)
            M.send("wezwanie", wd(d0, r, 9, 14), ROZL_BOX, contact(code), f"Przypomnienie o płatności – {B.CUS[code]['optima_akronim']}",
                   f"Dzień dobry,\n\nuprzejmie przypominamy o nieuregulowanych fakturach:\n{lst}\n\nProsimy o pilną płatność lub "
                   f"informację o terminie." + sig_rozl(r.choice(["wt08", "wt08"])), refs="|".join(i["id"] for i in over))
    # supplier notices: fuel card and tolls (with the toll CSV of the month)
    for p in B.PUR:
        if p["supplier"] not in ("D01", "D02", "P02"):
            continue
        if p["supplier"] == "P02" and p["id"] not in B.TRAPS["T13"]["refs"] and B.R("p02", p["id"]).random() < 0.75:
            continue
        s = B.SUP[p["supplier"]]
        r = B.R("supn", p["id"])
        t = wd(dd(p["issue"]), r, 8, 17)
        if p["supplier"] == "D02":
            body = (f"Szanowni Państwo,\n\nuprzejmie informujemy, że faktura {p['number']} za opłaty drogowe została wystawiona w "
                    f"KSeF (nr {p['ksef_no']}). Zestawienie przejazdów dostępne w portalu klienta.\n\nEuroMyto Serwis – dział rozliczeń")
        elif p["supplier"] == "D01":
            body = (f"Dzień dobry,\n\nfaktura {p['number']} ({p['note']}) jest dostępna w KSeF pod numerem {p['ksef_no']}.\n"
                    f"Kwota do zapłaty: {pl(dec(p['gross']))} zł, termin {d_pl(dd(p['due']))}.\n\nPaliwoNet – Obsługa Klienta Flotowego")
        else:
            kurs = B.PURL[p["id"]][0]["kurs"]
            body = (f"Dzień dobry,\n\nfaktura {p['number']} za kurs zlecenie {kurs.replace('KR', 'PZ')} wystawiona w KSeF. CMR "
                    f"wysłałem listem poleconym.\n\nMarek Lis\nUsługi Transportowe")
        M.send("dostawca_faktura", t, (s["name"], s["email"]), ROZL_BOX, f"Faktura {p['number']}", body, refs=p["id"])


def management(M, sample):
    months = ["2026-06", "2026-07", "2026-08", "2026-09", "2026-10", "2026-11"]
    if sample:
        months = months[:1]
    for m in months:
        y, mo = int(m[:4]), int(m[5:])
        nxt = dt.date(y + (mo == 12), mo % 12 + 1, 1)
        d0 = nxt + dt.timedelta(days=9)
        while d0.weekday() >= 5:
            d0 += dt.timedelta(days=1)
        if d0 > B.TODAY:
            continue
        inv = [i for i in B.INV if i["issue"][:7] == m]
        rev = sum((dec(i["net_pln"]) for i in inv), Decimal(0))
        rev_eur = sum((dec(i["net"]) for i in inv if i["currency"] == "EUR"), Decimal(0))
        fuel = sum((dec(p["net"]) for p in B.PUR if p["issue"][:7] == m and p["supplier"] == "D01"), Decimal(0))
        n_ord = sum(1 for o in B.ORD if o["delivered"][:7] == m)
        rows = [["Pozycja", "Wartość"], ["Liczba zleceń zrealizowanych", n_ord],
                ["Sprzedaż netto wg faktur wystawionych w miesiącu [PLN]", rev], ["w tym faktury w EUR [EUR]", rev_eur],
                ["Paliwo – faktury PaliwoNet netto [PLN]", fuel]]
        att = [(f"Raport miesięczny {m}.xlsx", D.xlsx_bytes([{"name": m, "rows": rows}], creator="Agnieszka Wiśniewska",
                                                             when=at(d0, 8, 0)), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")]
        M.send("raport_zarzadczy", at(d0, 8, 12), person("wt02"), [person("wt01")], f"Raport miesięczny {B.MIES[mo - 1]} {y}",
               f"Krzysztof,\n\nw załączeniu podsumowanie {B.MIES[mo - 1]}a: {n_ord} zleceń, sprzedaż netto {pl(rev)} zł "
               f"(faktury wystawione w miesiącu). Pełne rozrachunki w Optimie.\n\nAgnieszka", att=att, refs=m)
    if sample:
        return
    lines = [
        (dt.date(2026, 6, 18), person("wt09"), [person("wt01")], "Meble Warta – rozmowy o cenniku 2027",
         "Krzysztof,\n\nbyłem we Wrześni. Meble Warta chce na 2027 trzymać stawki 2026 i wydłużyć termin do 60 dni. "
         "Zaproponowałem +3,5% i 45 dni. Wracają z odpowiedzią po wakacjach.\n\nMichał"),
        (dt.date(2026, 7, 2), person("wt04"), [person("wt01")], "Flota – oferta na 10 ciągników (wymiana 2019)",
         "Krzysztof,\n\nmamy oferty leasingu na 10 nowych ciągników w miejsce roczników 2019 (MAN i DAF). Rata ok. 11 200 zł "
         "netto miesięcznie za sztukę przy 36 miesiącach. Zestawienie omówimy w czwartek.\n\nPaweł"),
        (dt.date(2026, 9, 21), person("wt04"), [person("wt01")], "Kontrola ITD – Świecko",
         "Krzysztof,\n\nw piątek ITD skontrolowała na Świecku dwa nasze zestawy (tachografy, czas pracy). Bez mandatów, "
         "protokoły u Grzegorza.\n\nPaweł"),
        (dt.date(2026, 10, 5), ("Agencja Ubezpieczeniowa Wielkopolanka", "oferty@wielkopolanka-ubezpieczenia.pl"), [person("wt01")],
         "Odnowienie OCP przewoźnika 2027", "Szanowny Panie Prezesie,\n\nw załączeniu przesyłamy warunki odnowienia polisy OCP "
         "na 2027 r. (suma gwarancyjna 300 000 EUR). Składka bez zmian, franszyza 500 EUR.\n\nZ poważaniem\nAgencja Wielkopolanka"),
        (dt.date(2026, 11, 16), person("wt09"), [person("wt01")], "Nowy klient – zapytanie z Gniezna",
         "Krzysztof,\n\nDrewpal z Gniezna pyta o stałą współpracę (ok. 15 aut miesięcznie do Niemiec). Przygotuję ofertę.\n\nMichał"),
    ]
    for d0, frm, to, subj, body in lines:
        M.send("zarzad", at(d0, 9, 30), frm, to, subj, body)


NOISE = [("Trans-Info Newsletter", "newsletter@trans-info-news.example", "Ceny paliw, kabotaż, nowe stawki e-TOLL – przegląd tygodnia"),
         ("Giełda Ładunków Express", "powiadomienia@gielda-ladunkow.example", "Nowe ładunki na Twoich trasach (PL > DE)"),
         ("KursPlan TMS", "noreply@kursplan.pl", "Raport dzienny: zlecenia bez przypisanego pojazdu"),
         ("Lokator GPS", "alerty@lokatorgps.pl", "Alert: postój pojazdu powyżej 3 h"),
         ("Konferencja Logistyka 2026", "rejestracja@konferencja-logistyka.example", "Zaproszenie: Forum Przewoźników, Poznań"),
         ("Opony24 Promocje", "promocje@opony24-sklep.example", "-20% na opony ciężarowe tylko do niedzieli!"),
         ("DHL Paket", "noreply@paket-zustellung-info.example", "Ihr Paket konnte nicht zugestellt werden"),
         ("Microsoft 365", "no-reply@m365-notifications.example", "Twoja skrzynka jest prawie pełna"),
         ("Szkolenia BHP Poznań", "biuro@bhp-szkolenia.example", "Szkolenia okresowe kierowców – terminy grudniowe")]


def noise(M, sample):
    r = B.R("noise")
    n = {"spedycja": 30, "rozliczenia": 13, "zarzad": 14}
    if sample:
        n = {"spedycja": 1, "rozliczenia": 0, "zarzad": 1}
    for box, cnt in n.items():
        for i in range(cnt):
            name, addr, subj = NOISE[r.randrange(len(NOISE))]
            d0 = B.P_START + dt.timedelta(days=r.randint(0, 182))
            body = ("Wiadomość wygenerowana automatycznie. Nie odpowiadaj na tę wiadomość.\n\n" if "noreply" in addr or "alert" in addr
                    else "") + f"{subj}\n\nAby zrezygnować z otrzymywania wiadomości, kliknij link w stopce."
            M.send("szum", wd(d0, r, 5, 22), (name, addr), [(box, BOXES[box])], subj, body, boxes=[box])


def run():
    M = Mail()
    sample = B.SAMPLE
    spot_orders(M, sample)
    subcontractor_orders(M, sample)
    driver_photos(M, sample)
    sub_cmr_photos(M, sample)
    waiting_reports(M, sample)
    delays(M, sample)
    billing(M, sample)
    management(M, sample)
    noise(M, sample)
    n = M.write()
    if not sample:
        D.write_text(os.path.join(B.V, "correos.csv"),
                     "﻿" + D.csv_text([list(M.log[0].keys())] + [list(x.values()) for x in M.log], sep=",", lineterm="\n"))
    return n
