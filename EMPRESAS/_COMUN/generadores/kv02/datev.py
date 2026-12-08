"""DATEV exports: monthly EXTF Buchungsstapel (SKR04), Debitoren/Kreditoren master data, month-end OPOS lists,
and the Summen- und Saldenliste. Built from the ground truth so that revenue, payments and open items reconcile."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal

import docs
from .base import (IDX, V, out, q2, dec, pd, D, TD, KV, translit, supplier, cust, comun, hnum, de, END)

BERATER, MANDANT = "1042731", "731"
SACHKONTEN = {
    "0090": "Geschäftsbauten", "0440": "Technische Anlagen und Maschinen", "0640": "Ladeneinrichtung/BGA",
    "1800": "Bank (Echaz-Alb Bank eG)", "1810": "Kreditkarte Firmenkarte",
    "2900": "Gezeichnetes Kapital", "2970": "Gewinnvortrag vor Verwendung", "3150": "Verbindlichkeiten gegenüber Kreditinstituten",
    "3720": "Verbindlichkeiten aus Lohn und Gehalt", "3730": "Verbindlichkeiten aus Lohn- und Kirchensteuer",
    "3740": "Verbindlichkeiten im Rahmen der sozialen Sicherheit", "3790": "Lohn- und Gehaltsverrechnungskonto",
    "3806": "Umsatzsteuer 19 %", "3820": "Umsatzsteuer-Vorauszahlungen", "1406": "Abziehbare Vorsteuer 19 %",
    "3837": "Umsatzsteuer nach § 13b UStG 19 %", "1407": "Abziehbare Vorsteuer nach § 13b UStG 19 %",
    "3802": "Umsatzsteuer aus innergemeinschaftlichem Erwerb 19 %", "1404": "Abziehbare Vorsteuer aus innergem. Erwerb 19 %",
    "4400": "Erlöse 19 % USt", "4120": "Steuerfreie Umsätze § 4 Nr. 1a UStG (Ausfuhr Drittland)",
    "4125": "Steuerfreie innergemeinschaftliche Lieferungen § 4 Nr. 1b UStG",
    "4337": "Erlöse aus Leistungen nach § 13b UStG (Schrott)", "4720": "Erlösschmälerungen 19 % USt",
    "4724": "Erlösschmälerungen aus steuerfreien innergem. Lieferungen", "4727": "Erlösschmälerungen Ausfuhr Drittland",
    "4736": "Gewährte Skonti 19 % USt", "4741": "Gewährte Skonti aus steuerfreien innergem. Lieferungen",
    "4769": "Gewährte Boni 19 % USt", "4766": "Gewährte Boni aus steuerfreien innergem. Lieferungen",
    "5400": "Wareneingang 19 % Vorsteuer", "5425": "Innergemeinschaftlicher Erwerb 19 % VSt und 19 % USt",
    "5736": "Erhaltene Skonti 19 % Vorsteuer", "5900": "Fremdleistungen",
    "6010": "Löhne", "6020": "Gehälter", "6024": "Geschäftsführergehälter", "6110": "Gesetzliche soziale Aufwendungen",
    "6130": "Freiwillige soziale Aufwendungen, lohnsteuerfrei", "6220": "Abschreibungen auf Sachanlagen",
    "6300": "Sonstige betriebliche Aufwendungen", "6303": "Fremdleistungen/Fremdarbeiten",
    "6325": "Gas, Strom, Wasser", "6330": "Reinigung", "6400": "Versicherungen",
    "6450": "Reparaturen und Instandhaltung von Bauten",
    "6460": "Reparaturen und Instandhaltung von technischen Anlagen und Maschinen",
    "6495": "Wartungskosten für Hard- und Software", "6540": "Kfz-Reparaturen", "6600": "Werbekosten",
    "6650": "Reisekosten Arbeitnehmer", "6710": "Verpackungsmaterial", "6740": "Ausgangsfrachten",
    "6805": "Telefon", "6815": "Bürobedarf", "6821": "Fortbildungskosten", "6825": "Rechts- und Beratungskosten",
    "6827": "Abschluss- und Prüfungskosten", "6830": "Buchführungskosten",
    "6835": "Mieten für Einrichtungen (bewegliche Wirtschaftsgüter)",
    "6837": "Aufwendungen für die zeitlich befristete Überlassung von Rechten (Lizenzen)",
    "6845": "Werkzeuge und Kleingeräte", "6850": "Sonstiger Betriebsbedarf",
    "6859": "Aufwand für Abraum- und Abfallbeseitigung", "6855": "Nebenkosten des Geldverkehrs",
    "7310": "Zinsaufwendungen für kurzfristige Verbindlichkeiten", "7600": "Körperschaftsteuer",
    "7610": "Gewerbesteuer",
}
AUTOMATIK = {"4400", "4736", "4720", "4769", "5400", "5425", "5736"}
KOST_FAM = {"SG": "410", "VG": "420", "WB": "430", "MT": "440", "MS": "450"}

KW = [  # keyword -> (account, cost centre)
    ("Stromlieferung", "6325", "1000"), ("Erdgas", "6325", "1000"), ("Wasser/Abwasser", "6325", "1000"),
    ("Mietberufskleidung", "6130", "3000"), ("SAP Business One", "6495", "1400"), ("Managed Services", "6495", "1400"),
    ("Rechenzentrum", "6495", "1400"), ("Netzwerktechnik", "6495", "1400"), ("Telefonie", "6805", "1400"),
    ("Arbeitsmedizin", "6130", "1300"), ("Versicherungsbeiträge", "6400", "1000"),
    ("Laufende Buchführung", "6830", "1200"), ("Jahresabschluss", "6827", "1200"), ("Jahresabrechnung", "6827", "1200"),
    ("Kalibrierung", "6460", "4000"), ("Beratung", "6825", "1000"), ("Überwachungsaudit", "6825", "4000"),
    ("Rezertifizierungsaudit", "6825", "4000"), ("Entsorgung", "6859", "3000"), ("Containerdienst", "6859", "3000"),
    ("Objektschutz", "6330", "1000"), ("Unterhaltsreinigung", "6330", "1000"), ("Glasreinigung", "6330", "1000"),
    ("Industriereinigung", "6330", "3000"), ("Betriebsverpflegung", "6130", "1000"), ("Catering", "6130", "1000"),
    ("Getränke", "6130", "1000"), ("Eventservice", "6130", "1000"), ("Arbeitnehmerüberlassung", "6303", "3000"),
    ("Personaldienstleistung", "6303", "3000"), ("Personalberatung", "6825", "1300"), ("Werbetechnik", "6600", "2000"),
    ("Druckerei", "6600", "2000"), ("Messebau", "6600", "2000"), ("Fotostudio", "6600", "2000"),
    ("Floristik", "6300", "1000"), ("Hotel", "6650", "2000"), ("Reisebüro", "6650", "2000"),
    ("Kfz-Werkstatt", "6540", "1000"), ("Autohaus", "6540", "1000"), ("Fahrzeugpflege", "6540", "1000"),
    ("Bürobedarf", "6815", "1000"), ("Kopiersysteme", "6815", "1000"), ("Seminare", "6821", "1300"),
    ("Schulungszentrum", "6821", "1300"), ("Staplerschulung", "6821", "3500"), ("Erste-Hilfe", "6821", "1300"),
    ("Werkzeugschleiferei", "6460", "3000"), ("Messgeräteverleih", "6835", "4000"), ("Laborbedarf", "6850", "4000"),
    ("Wasseraufbereitung", "6460", "3000"), ("Steuerungsprogrammierung", "6460", "3000"), ("Prüfung", "6460", "3000"),
    ("Technische", "6300", "5000"), ("Übersetzungsbüro", "6300", "2000"), ("Möbelhandel", "6845", "1000"),
    ("Frachtkosten", "6740", "3500"), ("Teil- und Komplettladungen", "6740", "3500"), ("Kurier", "6740", "3500"),
    ("KLT-Behältermiete", "6835", "3500"), ("Kartonagen", "6710", "3500"),
]
BAU = ("Dachdeckerei", "Malerbetrieb", "Fensterbau", "Sanitär", "Elektroinstallation", "Gerüstbau", "Bodenbeläge",
       "Akustikbau", "Lüftungstechnik", "Klimatechnik", "Aufzugsservice", "Schlüsseldienst", "Brandschutz",
       "Gartenpflege", "Schädlingsbekämpfung")
CONSUMABLE = ("Hydrauliköl", "Reinigungsmittel", "Schutzhandschuhe", "Normteile")


def expense_account(s, text):
    g = s["gruppe"]
    if g == "rohmaterial":
        return ("5400" if s["land"] == "DE" else "5425"), "3000"
    if g == "prozesse":
        return "5900", "3000"
    if g == "werkzeuge":
        return ("6850" if any(k in text for k in CONSUMABLE) else "6845"), "3000"
    if g == "instandhaltung":
        return "6460", "3000"
    for k, a, c in KW:
        if k in text:
            return a, c
    if any(text.startswith(b) for b in BAU):
        return "6450", "1000"
    return "6300", "1000"


def amt(x):
    return de(abs(Decimal(x)), 2).replace(".", "")


def ttmm(d_):
    return d_.strftime("%d%m")


class Book:
    def __init__(self):
        self.rows = []

    def add(self, d_, umsatz, konto, gegen, text, beleg1="", beleg2="", bu="", sh="S", kost1="", kost2="",
            eu="", skonto="", info=(), leistung=None, faellig=None, vat=None):
        umsatz = q2(umsatz)
        if umsatz == 0:
            return
        if umsatz < 0:
            umsatz, sh = -umsatz, ("H" if sh == "S" else "S")
        self.rows.append({"d": d_, "u": umsatz, "sh": sh, "k": str(konto), "g": str(gegen), "bu": bu, "b1": beleg1,
                          "b2": beleg2, "t": text[:60], "k1": kost1, "k2": kost2, "eu": eu, "sk": skonto,
                          "info": info, "ld": leistung, "fd": faellig, "v": vat})


def deb_konto(code):
    c = cust(code)
    return IDX()["datev"][c["sap_code"]]["datev_konto"]


def kred_konto(code):
    return IDX()["prov"][code]["datev_konto"]


def split_vat(parts, vat_total):
    """Allocate an invoice's VAT across net parts so the gross parts add up exactly."""
    tot = sum(p for _, p in parts)
    out_, acc = [], Decimal(0)
    for i, (k, p) in enumerate(parts):
        if i == len(parts) - 1:
            v = vat_total - acc
        else:
            v = q2(vat_total * p / tot) if tot else Decimal(0)
            acc += v
        out_.append((k, p, v))
    return out_


def build_bookings():
    X = IDX()
    B = Book()
    # ---------------- customer invoices and credit notes
    for f in V.facturas_venta:
        c = cust(f["kunde"])
        d_ = pd(f["datum"])
        deb = deb_konto(f["kunde"])
        ig = c["steuer"] == "innergemeinschaftliche Lieferung" and f["ust_satz"] == "0"
        ex = c["steuer"] == "Ausfuhrlieferung"
        eu = c["ust_id"] if ig else ""
        parts = defaultdict(Decimal)
        for l in X["fvl"][f["beleg"]]:
            if l["zeilenart"] == "mtz":
                k = "490"
            elif l["zeilenart"] == "muster":
                k = "480"
            elif l["artikel"]:
                k = KOST_FAM.get(X["art"][l["artikel"]]["familie"], "400")
            else:
                k = "400"
            parts[k] += dec(l["betrag"])
        alloc = split_vat(sorted(parts.items()), dec(f["ust"]))
        short = c["kurzname"][:22]
        due = pd(f["faellig"])
        if f["art"] == "RE":
            acct = "4125" if ig else "4120" if ex else "4400"
            for k, net, vat in alloc:
                B.add(d_, net + vat, deb, acct, f"RE {f['beleg']} {short}", f["beleg"], due.strftime("%d%m%y"),
                      kost1=k, eu=eu, info=(("SAP-Beleg", f["beleg"]), ("Kunden-Bestellnr.", f["kunden_bestellnr"])),
                      leistung=d_, faellig=due, vat=vat)
        else:
            if f["grund"].startswith("Jahresbonus"):
                acct = "4766" if ig else "4769"
            elif f["grund"] == "Storno":
                acct = "4400"
            else:
                acct = "4724" if ig else "4727" if ex else "4720"
            for k, net, vat in alloc:
                B.add(d_, net + vat, deb, acct, f"GU {f['beleg']} {f['grund'][:24]} {short}"[:60], f["beleg"],
                      f["bezug"], sh="H", kost1=k, eu=eu, info=(("SAP-Beleg", f["beleg"]), ("Bezug", f["bezug"])),
                      leistung=d_, vat=vat)
    # ---------------- customer payments and discounts
    for z in V.cobros:
        d_ = pd(z["datum"])
        apps = X["cobros_ap"][z["zahlung"]]
        deb = deb_konto(z["kunde"])
        re_apps = [a for a in apps if a["belegart"] == "RE"]
        main = re_apps[0]["beleg"] if re_apps else apps[0]["beleg"]
        if len(apps) == 1:
            B.add(d_, dec(z["betrag"]), "1800", deb, f"Zahlung {cust(z['kunde'])['kurzname'][:20]} RE {main}", main,
                  info=(("Verwendungszweck", z["verwendungszweck"][:200]),))
        else:
            for a in apps:  # one line per settled document, credit notes negative (Verrechnung)
                B.add(d_, dec(a["betrag"]), "1800", deb,
                      f"Zahlung {cust(z['kunde'])['kurzname'][:20]} {a['belegart']} {a['beleg']}", a["beleg"],
                      info=(("Verwendungszweck", z["verwendungszweck"][:200]),))
        for a in apps:
            sk = dec(a["skonto"])
            if sk:
                c = cust(z["kunde"])
                acct = "4741" if c["steuer"] == "innergemeinschaftliche Lieferung" else "4736"
                B.add(d_, sk, acct, deb, f"Skonto RE {a['beleg']} {c['kurzname'][:20]}", a["beleg"])
    # ---------------- supplier invoices (posted only)
    for f in V.facturas_compra:
        if not f["gebucht_am"]:
            continue
        s = supplier(f["lieferant"])
        kred = kred_konto(f["lieferant"])
        d_ = pd(f["datum"])
        lines = X["fcl"][f["sap_beleg"]]
        if f["typ"].startswith("Gutschrift"):
            B.add(d_, dec(f["brutto"]), kred, "4337", f"Gutschrift Späne {s['short'][:22]} {f['lieferant_re_nr']}",
                  f["lieferant_re_nr"], kost1="3000", info=(("SAP-Beleg", f["sap_beleg"]),))
            continue
        parts = []
        for l in lines:
            a, k = expense_account(s, l["text"])
            parts.append(((a, k, l["text"]), dec(l["betrag"])))
        alloc = split_vat(parts, dec(f["ust"]))
        for (a, k, text), net, vat in alloc:
            bu = ""
            if f["ust_satz"] == "0.19" and a not in AUTOMATIK:
                bu = "9"
            elif "13b" in f["hinweis"]:
                bu = "94"
            elif "innergemeinschaftliche" in f["hinweis"] and a not in AUTOMATIK:
                bu = "19"
            B.add(d_, net + vat, a, kred, f"{s['short'][:24]} {text[:28]}", f["lieferant_re_nr"],
                  pd(f["faellig"]).strftime("%d%m%y"), bu=bu, kost1=k,
                  info=(("SAP-Beleg", f["sap_beleg"]), ("Eingang", f["format"])), leistung=d_, faellig=pd(f["faellig"]),
                  eu=s["ust_id"] if bu == "19" or a == "5425" else "", vat=vat)
    # ---------------- supplier payments
    for z in V.pagos:
        d_ = pd(z["datum"])
        s = supplier(z["lieferant"])
        kred = kred_konto(z["lieferant"])
        for b in z["belege"].split("|"):
            f = X["fc"][b]
            if z["richtung"] == "Eingang":
                B.add(d_, dec(f["zahlbetrag"]), "1800", kred, f"Zahlungseingang {s['short'][:20]} {f['lieferant_re_nr']}",
                      f["lieferant_re_nr"])
                continue
            label = "Lastschrift" if "Lastschrift" in z["art"] else f"Zahllauf {d_.strftime('%d.%m.')}"
            B.add(d_, dec(f["zahlbetrag"]), kred, "1800", f"{label} {s['short'][:20]} {f['lieferant_re_nr']}",
                  f["lieferant_re_nr"])
            sk = dec(f["skonto_gezogen"])
            if sk:
                B.add(d_, sk, kred, "5736", f"Skonto {s['short'][:24]} {f['lieferant_re_nr']}", f["lieferant_re_nr"])
    # ---------------- software subscriptions (card / direct debit): only accounting lines
    card = defaultdict(Decimal)
    for a in V.software_abos:
        d_ = pd(a["datum"])
        gross = dec(a["betrag"])
        if "Kreditkarte" in a["zahlart"]:
            B.add(d_, gross, "6837", "1810", f"{a['anbieter'][:30]} {a['text'][:26]}", f"KK{d_.strftime('%y%m')}",
                  bu="94", kost1="1400")
            card[(d_.year, d_.month)] += gross
        else:
            B.add(d_, gross * Decimal("1.19"), "6837", "1800", f"{a['anbieter'][:30]} {a['text'][:26]}",
                  f"LS{d_.strftime('%y%m')}", bu="9", kost1="1400")
    for (y, m), s_ in card.items():
        y2, m2 = comun.add_months(y, m, 1)
        B.add(D(y2, m2, 5) if D(y2, m2, 5) <= END else D(y, m, 28), s_, "1810", "1800",
              f"Kreditkartenabrechnung {m:02d}/{y}", f"KK{y % 100:02d}{m:02d}")
    # ---------------- payroll (DATEV Lohn), monthly from Personio salaries
    sal = defaultdict(list)
    for g in V.gehaelter:
        sal[g["personalnummer"]].append(g)
    emps = IDX()["emp"]
    for (y, m) in comun.months(2025, 1, 2026, 11):
        me = comun.month_end(y, m)
        loehne = gehaelter = Decimal(0)
        for pnr, gl in sal.items():
            e = emps[pnr]
            if e["eintritt"] > me.isoformat() or (e["austritt"] and e["austritt"] < D(y, m, 1).isoformat()):
                continue
            cur = None
            for g in sorted(gl, key=lambda x: x["gueltig_ab"]):
                if g["gueltig_ab"] <= me.isoformat():
                    cur = g
            if not cur:
                continue
            v = dec(cur["monatsgehalt_brutto"])
            eg = e["entgeltgruppe"]
            if eg.startswith("EG") and int(eg.split()[1]) <= 8 and e["abteilung"] in ("Produktion", "Logistik & Versand"):
                loehne += v
            else:
                gehaelter += v
        if m == 11:  # Weihnachtsgeld (tariff: 55 % of a monthly wage in November)
            loehne, gehaelter = loehne * Decimal("1.55"), gehaelter * Decimal("1.55")
        elif m == 6:  # tarifliches Urlaubsgeld (Metall BW, paid with the June payroll)
            loehne, gehaelter = loehne * Decimal("1.69"), gehaelter * Decimal("1.69")
        elif m == 7:  # T-ZUG A (27.5 %) and T-ZUG B with the July payroll
            loehne, gehaelter = loehne * Decimal("1.40"), gehaelter * Decimal("1.40")
        gross = q2(loehne + gehaelter)
        lst = q2(gross * Decimal("0.172"))
        sv_an = q2(gross * Decimal("0.2105"))
        sv_ag = q2(gross * Decimal("0.2085"))
        net = gross - lst - sv_an
        t = f"{m:02d}/{y}"
        B.add(me, q2(loehne), "6010", "3790", f"Löhne {t}", f"LOHN{t}", kost1="3000")
        B.add(me, q2(gehaelter), "6020", "3790", f"Gehälter {t}", f"LOHN{t}", kost1="1000")
        B.add(me, sv_ag, "6110", "3740", f"Arbeitgeberanteil SV {t}", f"LOHN{t}")
        B.add(me, lst, "3790", "3730", f"Lohnsteuer/KiSt/SolZ {t}", f"LOHN{t}")
        B.add(me, sv_an, "3790", "3740", f"Arbeitnehmeranteil SV {t}", f"LOHN{t}")
        B.add(me, net, "3790", "3720", f"Nettolöhne/-gehälter {t}", f"LOHN{t}")
        pay = me - TD(days=2)
        while pay.weekday() > 4:
            pay -= TD(days=1)
        B.add(pay, net, "3720", "1800", f"Auszahlung Löhne/Gehälter {t}", f"LOHN{t}")
        sv_day = me - TD(days=3)
        while sv_day.weekday() > 4:
            sv_day -= TD(days=1)
        B.add(sv_day, sv_an + sv_ag, "3740", "1800", f"SV-Beiträge {t} (AOK, TK, Barmer u. a.)", f"SV{t}")
        y2, m2 = comun.add_months(y, m, 1)
        d10 = D(y2, m2, 10)
        if d10 <= END:
            B.add(d10, lst, "3730", "1800", f"Lohnsteuer-Anmeldung {t} FA Reutlingen", f"LStA{t}")
        # depreciation and loan interest
        B.add(me, Decimal("176400.00"), "6220", "0440", f"AfA Maschinen {t}", f"AfA{t}", kost1="3000")
        B.add(me, Decimal("21150.00"), "6220", "0090", f"AfA Gebäude {t}", f"AfA{t}", kost1="1000")
        B.add(me, Decimal("4850.00"), "6220", "0640", f"AfA BGA {t}", f"AfA{t}", kost1="1000")
        B.add(me, Decimal("18740.00") - Decimal("95.00") * (y - 2025) * 12 - Decimal("95.00") * (m - 1), "7310",
              "1800", f"Zinsen Investitionsdarlehen {t}", f"Z{t}")
        B.add(me, Decimal("75000.00"), "3150", "1800", f"Tilgung Investitionsdarlehen {t}", f"T{t}")
        B.add(me, Decimal("312.40") + Decimal(hnum("bank", y, m, mod=180)), "6855", "1800",
              f"Kontoführung/Zahlungsverkehr {t}", f"BK{t}")
    # ---------------- corporate and trade tax prepayments (quarterly, FA Reutlingen / Stadt Reutlingen)
    for y in (2025, 2026):
        for m in (3, 6, 9, 12):
            d_ = D(y, m, 10)
            while d_.weekday() > 4:
                d_ += TD(days=1)
            if d_ > END:
                continue
            kst = Decimal("1185000.00") if y == 2025 else Decimal("1240000.00")
            gew = Decimal("1052000.00") if y == 2025 else Decimal("1101000.00")
            B.add(d_, kst, "7600", "1800", f"KSt/SolZ-Vorauszahlung {m // 3}. Quartal {y}", f"KSt{y}Q{m // 3}")
            B.add(D(y, m, 15) if D(y, m, 15).weekday() < 5 else d_ + TD(days=5), gew, "7610", "1800",
                  f"GewSt-Vorauszahlung {m // 3}. Quartal {y} Stadt Reutlingen", f"GewSt{y}Q{m // 3}")
    # ---------------- monthly VAT payment (UStVA, without permanent extension)
    vat = defaultdict(Decimal)
    for f in V.facturas_venta:
        if f["ust_satz"] == "0.19":
            sign = 1 if f["art"] == "RE" else -1
            vat[f["datum"][:7]] += sign * dec(f["ust"])
    for f in V.facturas_compra:
        if f["gebucht_am"] and f["ust_satz"] == "0.19":
            vat[f["datum"][:7]] -= dec(f["ust"])
    for ym, v in sorted(vat.items()):
        y, m = map(int, ym.split("-"))
        y2, m2 = comun.add_months(y, m, 1)
        d10 = D(y2, m2, 10)
        while d10.weekday() > 4:
            d10 += TD(days=1)
        if d10 <= END:
            B.add(d10, v, "3820", "1800", f"USt-Vorauszahlung {m:02d}/{y} FA Reutlingen", f"UStVA{m:02d}{y % 100}")
    B.rows.sort(key=lambda r: (r["d"], r["b1"], r["k"]))
    return B.rows


EXTF_COLS = ["Umsatz (ohne Soll/Haben-Kz)", "Soll/Haben-Kennzeichen", "WKZ Umsatz", "Kurs", "Basis-Umsatz",
             "WKZ Basis-Umsatz", "Konto", "Gegenkonto (ohne BU-Schlüssel)", "BU-Schlüssel", "Belegdatum",
             "Belegfeld 1", "Belegfeld 2", "Skonto", "Buchungstext", "Postensperre", "Diverse Adressnummer",
             "Geschäftspartnerbank", "Sachverhalt", "Zinssperre", "Beleglink"]
for i in range(1, 9):
    EXTF_COLS += [f"Beleginfo - Art {i}", f"Beleginfo - Inhalt {i}"]
EXTF_COLS += ["KOST1 - Kostenstelle", "KOST2 - Kostenstelle", "Kost-Menge", "EU-Land u. UStID (Bestimmung)",
              "EU-Steuersatz (Bestimmung)", "Abw. Versteuerungsart", "Sachverhalt L+L", "Funktionsergänzung L+L",
              "BU 49 Hauptfunktionstyp", "BU 49 Hauptfunktionsnummer", "BU 49 Funktionsergänzung"]
for i in range(1, 21):
    EXTF_COLS += [f"Zusatzinformation - Art {i}", f"Zusatzinformation- Inhalt {i}"]
EXTF_COLS += ["Stück", "Gewicht", "Zahlweise", "Forderungsart", "Veranlagungsjahr", "Zugeordnete Fälligkeit",
              "Skontotyp", "Auftragsnummer", "Buchungstyp", "USt-Schlüssel (Anzahlungen)", "EU-Mitgliedstaat (Anzahlungen)",
              "Sachverhalt L+L (Anzahlungen)", "EU-Steuersatz (Anzahlungen)", "Erlöskonto (Anzahlungen)",
              "Herkunft-Kz", "Buchungs GUID", "KOST-Datum", "SEPA-Mandatsreferenz", "Skontosperre",
              "Gesellschaftername", "Beteiligtennummer", "Identifikationsnummer", "Zeichnernummer",
              "Postensperre bis", "Bezeichnung SoBil-Sachverhalt", "Kennzeichen SoBil-Buchung", "Festschreibung",
              "Leistungsdatum", "Datum Zuord. Steuerperiode", "Fälligkeit", "Generalumkehr (GU)", "Steuersatz",
              "Land", "Abrechnungsreferenz", "BVV-Position", "EU-Mitgliedstaat u. UStID (Ursprung)",
              "EU-Steuersatz (Ursprung)", "Abw. Skontokonto"]


def q(s):
    return '"' + str(s).replace('"', '""') + '"' if s != "" else ""


def extf_header(cat, name, fver, created, d_from=None, d_to=None, title="", dictat="JH", fixed=0):
    f = ['"EXTF"', "700", str(cat), q(name), str(fver), created.strftime("%Y%m%d%H%M%S") + "000", "", '"SV"',
         q("Jörg Hofmann"), '""', BERATER, MANDANT, "20250101" if (d_from or D(2025, 1, 1)).year == 2025 else "20260101",
         "4", d_from.strftime("%Y%m%d") if d_from else "", d_to.strftime("%Y%m%d") if d_to else "", q(title), q(dictat),
         "1" if cat == 21 else "", "0" if cat == 21 else "", str(fixed) if cat == 21 else "", '"EUR"' if cat == 21 else "",
         "", '""', "", "", '"04"', "", "", '""', '""']
    return ";".join(f)


def write_extf(rows, y, m):
    d_from, d_to = D(y, m, 1), comun.month_end(y, m)
    created = dt.datetime.combine(d_to + TD(days=6 + hnum("cr", y, m, mod=4)), dt.time(8 + hnum("h", y, m, mod=3), 14, 7))
    fixed = 1 if (y, m) < (2026, 10) else 0
    lines = [extf_header(21, "Buchungsstapel", 13, created, d_from, d_to, f"SAP B1 Export {m:02d}/{y}", "JH", fixed),
             ";".join(EXTF_COLS)]
    idx = {c: i for i, c in enumerate(EXTF_COLS)}
    for r in rows:
        v = [""] * len(EXTF_COLS)
        v[idx["Umsatz (ohne Soll/Haben-Kz)"]] = amt(r["u"])
        v[idx["Soll/Haben-Kennzeichen"]] = q(r["sh"])
        v[idx["WKZ Umsatz"]] = q("EUR")
        v[idx["Konto"]] = r["k"]
        v[idx["Gegenkonto (ohne BU-Schlüssel)"]] = r["g"]
        v[idx["BU-Schlüssel"]] = q(r["bu"]) if r["bu"] else ""
        v[idx["Belegdatum"]] = ttmm(r["d"])
        v[idx["Belegfeld 1"]] = q(r["b1"][:36]) if r["b1"] else ""
        v[idx["Belegfeld 2"]] = q(r["b2"][:12]) if r["b2"] else ""
        v[idx["Buchungstext"]] = q(r["t"])
        for i, (a, b) in enumerate(r["info"][:8], 1):
            if b:
                v[idx[f"Beleginfo - Art {i}"]] = q(a)
                v[idx[f"Beleginfo - Inhalt {i}"]] = q(str(b)[:210])
        if r["k1"]:
            v[idx["KOST1 - Kostenstelle"]] = q(r["k1"])
        if r["eu"]:
            v[idx["EU-Land u. UStID (Bestimmung)"]] = q(r["eu"].replace(" ", ""))
        if r["ld"]:
            v[idx["Leistungsdatum"]] = r["ld"].strftime("%d%m%Y")
        if r["fd"]:
            v[idx["Fälligkeit"]] = r["fd"].strftime("%d%m%Y")
        v[idx["Festschreibung"]] = str(fixed)
        lines.append(";".join(v))
    path = out("datev", "Buchungsstapel", f"EXTF_Buchungsstapel_{y}-{m:02d}_{MANDANT}.csv")
    docs.write_text(path, docs.safe("\r\n".join(lines) + "\r\n"), encoding="cp1252")
    return len(rows)


def write_master():
    X = IDX()
    cols = ["Konto", "Name (Adressattyp Unternehmen)", "Unternehmensgegenstand", "Name (Adressattyp natürl. Person)",
            "Vorname (Adressattyp natürl. Person)", "Name (Adressattyp keine Angabe)", "Adressatentyp",
            "Kurzbezeichnung", "EU-Land", "EU-UStID", "Anrede", "Titel/Akad. Grad", "Adelstitel", "Namensvorsatz",
            "Adressart", "Straße", "Postfach", "Postleitzahl", "Ort", "Land", "Versandzusatz", "Adresszusatz",
            "Abweichende Anrede", "Abw. Zustellbezeichnung 1", "Abw. Zustellbezeichnung 2",
            "Kennz. Korrespondenzadresse", "Adresse Gültig von", "Adresse Gültig bis", "Telefon",
            "Bemerkung (Telefon)", "Telefon GL", "Bemerkung (Telefon GL)", "E-Mail", "Bemerkung (E-Mail)",
            "Internet", "Bemerkung (Internet)", "Fax", "Bemerkung (Fax)", "Sonstige", "Bemerkung (Sonstige)",
            "Bankleitzahl 1", "Bankbezeichnung 1", "Bank-Kontonummer 1", "Länderkennzeichen 1", "IBAN-Nr. 1",
            "Leerfeld", "SWIFT-Code 1", "Abw. Kontoinhaber 1", "Kennz. Hauptbankverb. 1", "Bankverb 1 Gültig von",
            "Bankverb 1 Gültig bis", "Briefanrede", "Grußformel", "Kunden-/Lief.-Nr.", "Steuernummer", "Sprache",
            "Ansprechpartner", "Vertreter", "Sachbearbeiter", "Diverse-Konto", "Ausgabeziel", "Währungssteuerung",
            "Kreditlimit (Debitor)", "Zahlungsbedingung", "Fälligkeit in Tagen (Debitor)", "Skonto in Prozent (Debitor)"]
    created = dt.datetime(2026, 12, 2, 9, 12, 44)
    lines = [extf_header(16, "Debitoren/Kreditoren", 5, created, title="Stammdaten Debitoren/Kreditoren"),
             ";".join(cols)]
    from .base import cust_phone
    for c in sorted(V.clientes, key=lambda c: int(deb_konto(c["code"]))):
        k = X["datev"][c["sap_code"]]
        mism = k["abweichend"] == "true"
        eu_l = c["land"] if c["land"] in ("AT", "CZ") else ""
        v = {"Konto": k["datev_konto"], "Name (Adressattyp Unternehmen)": q(c["name"][:50]), "Adressatentyp": "2",
             "Kurzbezeichnung": q(c["kurzname"][:15].upper()), "EU-Land": q(eu_l),
             "EU-UStID": q(c["ust_id"][2:] if eu_l else ""), "Adressart": q("STR"), "Straße": q(c["strasse"]),
             "Postleitzahl": q(c["plz"]), "Ort": q(c["ort"]), "Land": q(c["land"]),
             "Telefon": q(cust_phone(c["code"])), "E-Mail": q(f"rechnung@{c['domain']}"),
             "Internet": q("www." + c["domain"]), "IBAN-Nr. 1": q(c["zahler_iban"].replace(" ", "")),
             "Länderkennzeichen 1": q(c["zahler_iban"][:2]), "Kennz. Hauptbankverb. 1": "1",
             "Kunden-/Lief.-Nr.": q("" if mism else c["sap_code"]), "Sprache": "1" if c["sprache"] == "Deutsch" else "4",
             "Zahlungsbedingung": q(c["zahlungsbedingung"][:30])}
        lines.append(";".join(v.get(col, "") for col in cols))
    for s0 in sorted(V.proveedores, key=lambda s: int(s["datev_konto"])):
        s = supplier(s0["code"])
        iban = s0["iban"]
        if s0["code"] == "S061":
            iban = [x for x in V.cambios_bancarios if x["lieferant"] == "S061"][0]["iban_neu"]
        v = {"Konto": s0["datev_konto"], "Name (Adressattyp Unternehmen)": q(s0["name"][:50]), "Adressatentyp": "2",
             "Kurzbezeichnung": q(s["short"][:15].upper()), "EU-Land": q(s0["land"] if s0["land"] in ("AT", "IT") else ""),
             "EU-UStID": q(s0["ust_id"][2:] if s0["land"] in ("AT", "IT") else ""), "Adressart": q("STR"),
             "Straße": q(s["street"]), "Postleitzahl": q(s0["plz"]), "Ort": q(s0["ort"]), "Land": q(s0["land"]),
             "Telefon": q(s["tel"]), "E-Mail": q(s["billing_mail"]), "Internet": q(s["web"]),
             "IBAN-Nr. 1": q(iban.replace(" ", "")), "Länderkennzeichen 1": q(iban[:2]), "Kennz. Hauptbankverb. 1": "1",
             "Bankverb 1 Gültig von": q("08.10.2026" if s0["code"] == "S061" else ""),
             "Kunden-/Lief.-Nr.": q(s0["sap_code"]), "Sprache": "1",
             "Zahlungsbedingung": q((f"{s0['zahlungsziel_tage']} Tage netto" + (", 14 T. 2 %" if s0["skonto_2pct_14_tage"] == "true" else ""))[:30])}
        lines.append(";".join(v.get(col, "") for col in cols))
    docs.write_text(out("datev", "Stammdaten", f"EXTF_Debitoren_Kreditoren_{MANDANT}.csv"),
                    docs.safe("\r\n".join(lines) + "\r\n"), encoding="cp1252")
    # chart of accounts in use (Sachkontenbeschriftungen)
    sk = [extf_header(20, "Kontenbeschriftungen", 3, created, title="Kontenbeschriftungen SKR04"),
          '"Konto";"Kontenbeschriftung";"Sprach-ID";"Kontenbeschriftung lang"']
    for k, lab in sorted(SACHKONTEN.items()):
        sk.append(f'{k};{q(lab[:40])};"de-DE";{q(lab)}')
    docs.write_text(out("datev", "Stammdaten", f"EXTF_Kontenbeschriftungen_{MANDANT}.csv"),
                    docs.safe("\r\n".join(sk) + "\r\n"), encoding="cp1252")


def write_opos():
    X = IDX()
    # customer documents: settlement events (date, amount incl. discount)
    ev = defaultdict(list)
    for a in V.cobros_aplicaciones:
        ev[a["beleg"]].append((a["datum"], dec(a["betrag"]) + dec(a["skonto"])))
    ev["2530445"].append(("2025-07-16", Decimal("59918.29")))
    ev["2540012"].append(("2025-07-16", Decimal("-59918.29")))
    n = 0
    for (y, m) in comun.months(2025, 1, 2026, 11):
        me = comun.month_end(y, m).isoformat()
        deb_rows, deb_sum = [], Decimal(0)
        for f in sorted(V.facturas_venta, key=lambda f: (int(deb_konto(f["kunde"])), f["datum"], f["beleg"])):
            if f["datum"] > me:
                continue
            gross = dec(f["brutto"]) * (1 if f["art"] == "RE" else -1)
            paid = sum((v for d_, v in ev.get(f["beleg"], []) if d_ <= me), Decimal(0))
            if f["art"] == "GU":
                paid = sum((v for d_, v in ev.get(f["beleg"], []) if d_ <= me), Decimal(0))
            rest = gross - paid
            if abs(rest) < Decimal("0.005"):
                continue
            c = cust(f["kunde"])
            over = (pd(me) - pd(f["faellig"])).days if f["art"] == "RE" else ""
            deb_rows.append([int(deb_konto(f["kunde"])), c["name"], pd(f["datum"]), f["beleg"], f["art"],
                             pd(f["faellig"]), q2(gross), q2(paid), q2(rest), over if over and over > 0 else ""])
            deb_sum += rest
        kred_rows, kred_sum = [], Decimal(0)
        for f in sorted(V.facturas_compra, key=lambda f: (int(kred_konto(f["lieferant"])), f["datum"])):
            if not f["gebucht_am"] or f["gebucht_am"] > me:
                continue
            if f["bezahlt_am"] and f["bezahlt_am"] <= me:
                continue
            sign = -1 if f["typ"].startswith("Gutschrift") else 1
            s = supplier(f["lieferant"])
            over = (pd(me) - pd(f["faellig"])).days
            kred_rows.append([int(kred_konto(f["lieferant"])), s["name"], pd(f["datum"]), f["lieferant_re_nr"],
                              f["sap_beleg"], pd(f["faellig"]), q2(dec(f["brutto"]) * sign),
                              pd(f["skonto_bis"]) if f["skonto_bis"] else "", over if over > 0 else ""])
            kred_sum += dec(f["brutto"]) * sign
        title = f"Offene Posten zum {comun.month_end(y, m).strftime('%d.%m.%Y')} · Mandant {MANDANT} {KV['name']} · Berater {BERATER}"
        sheets = [
            {"name": "Debitoren", "rows": [[title], [], ["Konto", "Name", "Belegdatum", "Rechnungs-Nr.", "Belegart",
                                                          "Fällig am", "Betrag Soll/Haben", "Ausgeglichen", "Offener Betrag",
                                                          "Tage überfällig"]] + deb_rows +
             [[], ["Summe Debitoren", "", "", "", "", "", "", "", q2(deb_sum), ""]],
             "bold_rows": [0, 2, len(deb_rows) + 4], "freeze": "A4"},
            {"name": "Kreditoren", "rows": [[title], [], ["Konto", "Name", "Belegdatum", "Rechnungs-Nr. Lieferant",
                                                           "SAP-Beleg", "Fällig am", "Offener Betrag", "Skonto bis",
                                                           "Tage überfällig"]] + kred_rows +
             [[], ["Summe Kreditoren", "", "", "", "", "", q2(kred_sum), "", ""]],
             "bold_rows": [0, 2, len(kred_rows) + 4], "freeze": "A4"},
        ]
        docs.xlsx(out("datev", "OPOS", f"OPOS-Liste {y}-{m:02d} ({comun.month_end(y, m).strftime('%d.%m.%Y')}).xlsx"),
                  sheets, creator="Jörg Hofmann", when=comun.month_end(y, m) + TD(days=5), date_fmt="DD.MM.YYYY")
        n += 1
    return n


R19 = Decimal("0.19")


def tax_split(r):
    """What DATEV makes of a booking line: automatic accounts and BU keys split off the VAT / input tax.
    Returns (soll, haben, amount) postings."""
    s_, h_ = (r["k"], r["g"]) if r["sh"] == "S" else (r["g"], r["k"])
    u = r["u"]
    pers = lambda k: len(k) == 5
    # the account that carries the tax: the non-personal, non-bank side
    side = None
    for k, which in ((s_, "S"), (h_, "H")):
        if not pers(k) and k not in ("1800", "1810"):
            side = (k, which)
    if not side:
        return [(s_, h_, u)]
    k, which = side
    if r["bu"] in ("94",) or k == "5425" or r["bu"] == "19":  # reverse charge / intra-EU acquisition: both sides
        t = q2(u * R19)
        vs, us = ("1404", "3802") if (k == "5425" or r["bu"] == "19") else ("1407", "3837")
        return [(s_, h_, u), (vs, us, t)]
    if not (k in AUTOMATIK or r["bu"] == "9"):
        return [(s_, h_, u)]
    if k == "5425":
        return [(s_, h_, u)]
    t = r["v"] if r.get("v") is not None else q2(u * R19 / (1 + R19))
    if not t:
        return [(s_, h_, u)]
    tax = "3806" if k[0] == "4" else "1406"
    if which == "S":
        return [(k, h_, u - t), (tax, h_, t)]
    return [(s_, k, u - t), (s_, tax, t)]


def write_susa(rows):
    names = dict(SACHKONTEN)
    for c in V.clientes:
        names[deb_konto(c["code"])] = c["name"]
    for s in V.proveedores:
        names[s["datev_konto"]] = s["name"]
    eb25 = {"1800": Decimal("1854312.66"), "0440": Decimal("14215000.00"), "0090": Decimal("6380000.00"),
            "0640": Decimal("412000.00"), "2900": Decimal("-2500000.00"), "3150": Decimal("-9450000.00")}
    eb25["2970"] = -sum(eb25.values())
    BS = lambda k: k[0] in "0123" or len(k) == 5
    res = []
    for year, (y1, m1, y2, m2) in ((2025, (2025, 1, 2025, 12)), (2026, (2026, 1, 2026, 11))):
        a, b = D(y1, m1, 1), comun.month_end(y2, m2)
        mov = defaultdict(lambda: [Decimal(0), Decimal(0)])
        last = defaultdict(lambda: [Decimal(0), Decimal(0)])
        for r in rows:
            if not (a <= r["d"] <= b):
                continue
            for s_, h_, u in tax_split(r):
                mov[s_][0] += u
                mov[h_][1] += u
                if r["d"].month == m2:
                    last[s_][0] += u
                    last[h_][1] += u
        if year == 2025:
            eb = dict(eb25)
        else:
            eb = {}
            result = Decimal(0)
            for k in set(eb_prev) | set(mov_prev):
                bal = eb_prev.get(k, Decimal(0)) + mov_prev[k][0] - mov_prev[k][1]
                if BS(k):
                    eb[k] = bal
                else:
                    result += bal
            eb["2970"] = eb.get("2970", Decimal(0)) + result
        eb_prev, mov_prev = eb, mov
        table_rows = []
        tot = [Decimal(0)] * 6
        for k in sorted(set(mov) | set(eb), key=lambda x: (len(x), int(x))):
            e = eb.get(k, Decimal(0))
            sm, hm = last[k]
            sk, hk = mov[k]
            sal = e + sk - hk
            if not (e or sk or hk):
                continue
            table_rows.append([int(k), names.get(k, ""), q2(e), q2(sm), q2(hm), q2(sk), q2(hk), q2(sal)])
            for i, v in enumerate((e, sm, hm, sk, hk, sal)):
                tot[i] += v
        title = f"Summen- und Saldenliste {('Januar – Dezember 2025' if year == 2025 else 'Januar – November 2026')} · Mandant {MANDANT} {KV['name']} · vorläufig"
        hdr = ["Konto", "Beschriftung", "EB-Wert", f"Soll {MONTHS[m2 - 1]}", f"Haben {MONTHS[m2 - 1]}",
               "Soll kumuliert", "Haben kumuliert", "Saldo"]
        sheet = {"name": f"SuSa {year}", "rows": [[title], [], hdr] + table_rows + [[], ["Summe", ""] + [q2(t) for t in tot]],
                 "bold_rows": [0, 2, len(table_rows) + 4], "freeze": "C4"}
        docs.xlsx(out("datev", f"Summen- und Saldenliste {'12-2025' if year == 2025 else '11-2026'}.xlsx"), [sheet],
                  creator="Jörg Hofmann", when=(D(2026, 1, 21) if year == 2025 else D(2026, 12, 4)))
        res.append(len(table_rows))
    return res


MONTHS = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November",
          "Dezember"]


def export_all():
    rows = build_bookings()
    per = defaultdict(list)
    for r in rows:
        per[(r["d"].year, r["d"].month)].append(r)
    n = 0
    for (y, m) in comun.months(2025, 1, 2026, 11):
        n += write_extf(per[(y, m)], y, m)
    write_master()
    o = write_opos()
    s = write_susa(rows)
    # reconciliation figures for the README / checks
    rev25 = Decimal(0)
    for r in rows:
        if r["d"].year == 2025 and r["g"] in ("4400", "4120", "4125") and r["k"].isdigit() and len(r["k"]) == 5:
            rev25 += r["u"] if r["sh"] == "S" else -r["u"]
    return {"booking_lines": n, "opos_files": o, "susa_accounts": s, "bookings": rows}
