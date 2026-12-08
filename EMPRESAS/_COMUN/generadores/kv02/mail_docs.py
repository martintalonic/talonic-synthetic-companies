"""Attachments that only exist as mail attachments: SAP print-outs of 2025 invoices/credit notes, dunning letters, the
claim filed with the insolvency administrator, the price letter 2026, Spedition Ammertal's signed letter (scan), the
fraudsters' fake bank confirmation and the internal Excel lists (salary adjustments, contribution margins,
November invoice check)."""
import datetime as dt
import os
import tempfile
from collections import defaultdict
from decimal import Decimal

import docs
from docs import mm, colors, Spacer
from .base import (IDX, V, KV, P, table, kv_page, head_row, cust_addr_lines, cust, supplier, person, dd, de, eur,
                   q2, dec, pd, D, qty, build_pdf, kv_logo, safe, mon_de)

S = docs.ST


def _pdf(story, title, author="", on_page=None, margins=(20, 18, 52, 24), page_numbers="Seite {p} von {n}"):
    return docs.pdf_bytes(story, title=title, author=author, creator="SAP Business One 10.0 (Crystal Reports)",
                          on_page=on_page or kv_page(), margins=margins, page_numbers=page_numbers)


# ---------------------------------------------------------------- SAP invoice / credit note print-out
def sap_beleg_pdf(beleg):
    X = IDX()
    f = X["fv"][beleg]
    c = cust(f["kunde"])
    en = c["sprache"] == "Englisch"
    gu = f["art"] == "GU"
    title = ("Credit note" if en else "Gutschrift") if gu else ("Invoice" if en else "Rechnung")
    info = [("Credit note no." if gu and en else "Invoice no." if en else "Gutschrift-Nr." if gu else "Rechnungs-Nr.", beleg),
            ("Date" if en else "Datum", dd(f["datum"])),
            ("Customer no." if en else "Kunden-Nr.", c["sap_code"]),
            ("Your order" if en else "Ihre Bestellung", f["kunden_bestellnr"] or "–"),
            ("Your VAT ID" if en else "Ihre USt-IdNr.", c["ust_id"] or "–"),
            ("Contact" if en else "Ansprechpartner", person(c["key_account"])["name"] if c["key_account"] else "–")]
    if f["bezug"]:
        info.append(("Reference" if en else "Bezug", f"{'Invoice' if en else 'Rechnung'} {f['bezug']}"))
    story = [head_row(cust_addr_lines(f["kunde"]), info), Spacer(1, 10 * mm),
             P(f"{title} {beleg}", "h1")]
    if gu and f["grund"]:
        story.append(P(("Reason: " if en else "Grund: ") + f["grund"]))
        story.append(Spacer(1, 3 * mm))
    rows = [["Pos.", "Item / your part no." if en else "Artikel / Ihre Sachnr.", "Description" if en else "Bezeichnung",
             "Qty" if en else "Menge", "Unit price EUR" if en else "Einzelpreis EUR", "Amount EUR" if en else "Betrag EUR"]]
    for l in X["fvl"][beleg]:
        art = l["artikel"] or ""
        txt = l["text"] + (f"\nLS {l['lieferschein']}" if l["lieferschein"] else "")
        rows.append([l["pos"], f"{art}\n{l['kunden_teilenr']}".strip(), txt,
                     qty(l["menge"], "kg" if l["zeilenart"] == "mtz" else ("pcs" if en else "Stk")),
                     de(l["einzelpreis"], 4), de(l["betrag"])])
    story.append(table(rows, [11 * mm, 34 * mm, 58 * mm, 22 * mm, 25 * mm, 24 * mm], right=(3, 4, 5), font_size=7.6, zebra=True))
    rate = Decimal(f["ust_satz"]) * 100
    tot = [["Net amount" if en else "Nettobetrag", eur(f["netto"])],
           [f"{'VAT' if en else 'USt'} {de(rate, 0)} %", eur(f["ust"])],
           ["Total" if en else ("Gutschriftsbetrag" if gu else "Rechnungsbetrag"), eur(f["brutto"])]]
    story += [Spacer(1, 3 * mm), table(tot, [140 * mm, 34 * mm], header=False, grid=False, right=(1,), bold_rows=(2,))]
    if f["steuertext"]:
        story += [Spacer(1, 3 * mm), P(f["steuertext"], "s")]
    if not gu:
        story += [Spacer(1, 3 * mm), P(("Payment terms: " if en else "Zahlungsbedingung: ") + c["zahlungsbedingung"] +
                                       (f" · {'due' if en else 'fällig am'} {dd(f['faellig'])}"), "s")]
    else:
        story += [Spacer(1, 3 * mm), P("The credit note will be offset against open items." if en else
                                       "Die Gutschrift wird mit offenen Posten verrechnet.", "s")]
    story += [P(("Delivery date = invoice date unless stated otherwise." if en else
                 "Leistungsdatum entspricht dem Lieferdatum lt. Lieferschein."), "xs")]
    name = f"{'Gutschrift' if gu else 'Rechnung'}_{beleg}.pdf" if not en else f"{'CreditNote' if gu else 'Invoice'}_{beleg}.pdf"
    return (name, _pdf(story, f"{title} {beleg}", "SAP Business One"), "application/pdf")


# ---------------------------------------------------------------- dunning letters (Kornmayer and others)
def mahnung_pdf(kunde, datum, stufe, belege, author_key="kv03"):
    X = IDX()
    c = cust(kunde)
    datum = pd(datum) if isinstance(datum, str) else datum
    titles = {0: "Zahlungserinnerung", 1: "1. Mahnung", 2: "2. Mahnung"}
    acct = contact_of(kunde, "kreditoren")
    rows = [["Rechnung", "Datum", "Fällig am", "Betrag EUR", "offen EUR", "Tage überfällig"]]
    total = Decimal(0)
    for b in belege:
        f = X["fv"][b]
        over = (datum - pd(f["faellig"])).days
        rows.append([b, dd(f["datum"]), dd(f["faellig"]), de(f["brutto"]), de(f["brutto"]), str(max(over, 0))])
        total += dec(f["brutto"])
    rows.append(["Summe", "", "", "", de(total), ""])
    frist = datum + dt.timedelta(days=10 if stufe < 2 else 7)
    txt = {0: f"bei der Durchsicht unserer Buchhaltung ist uns aufgefallen, dass die folgenden Rechnungen noch offen sind. "
              f"Sicher handelt es sich um ein Versehen. Wir bitten Sie, den Betrag bis zum {dd(frist)} zu überweisen.",
           1: f"trotz Fälligkeit konnten wir zu den unten aufgeführten Rechnungen noch keinen Zahlungseingang feststellen. "
              f"Wir bitten Sie, den offenen Betrag von {eur(total)} bis spätestens {dd(frist)} auf unser Konto zu überweisen.",
           2: f"auf unsere 1. Mahnung haben wir bisher weder eine Zahlung noch eine Rückmeldung erhalten. Wir fordern Sie "
              f"hiermit letztmalig auf, den offenen Betrag von {eur(total)} bis zum {dd(frist)} zu begleichen. Nach "
              f"fruchtlosem Ablauf der Frist behalten wir uns vor, weitere Lieferungen nur gegen Vorkasse auszuführen und "
              f"die Forderung ohne weitere Ankündigung gerichtlich geltend zu machen. Verzugszinsen gemäß § 288 Abs. 2 BGB "
              f"(9 Prozentpunkte über dem Basiszinssatz) sowie die Pauschale nach § 288 Abs. 5 BGB behalten wir uns vor."}[stufe]
    story = [head_row(cust_addr_lines(kunde, "Kreditorenbuchhaltung"),
                      [("Datum", dd(datum)), ("Kunden-Nr.", c["sap_code"]), ("Bearbeiter", person(author_key)["name"]),
                       ("Telefon", person(author_key)["tel"])]),
             Spacer(1, 10 * mm), P(titles[stufe], "h1"), Spacer(1, 2 * mm),
             P("Sehr geehrte Damen und Herren,", "j"), P(txt, "j"), Spacer(1, 2 * mm),
             table(rows, [28 * mm, 24 * mm, 24 * mm, 30 * mm, 30 * mm, 28 * mm], right=(3, 4, 5), font_size=8,
                   bold_rows=(-1,)),
             Spacer(1, 4 * mm),
             P(f"Bankverbindung: {KV['bank']} · IBAN {KV['iban']} · BIC {KV['bic']}. Bitte geben Sie bei der Zahlung die "
               f"Rechnungsnummern an.", "j"),
             P("Sollten Sie die Zahlung zwischenzeitlich veranlasst haben, betrachten Sie dieses Schreiben bitte als "
               "gegenstandslos.", "j"), Spacer(1, 6 * mm), P("Mit freundlichen Grüßen", "n"), Spacer(1, 8 * mm),
             P(f"{person(author_key)['name']}\n{person(author_key)['title']}", "n")]
    return (f"{titles[stufe].replace('. ', '_').replace(' ', '_')}_{c['sap_code']}_{datum.strftime('%Y%m%d')}.pdf",
            _pdf(story, titles[stufe], person(author_key)["name"], margins=(20, 18, 52, 24), page_numbers=None),
            "application/pdf")


def forderungsanmeldung_pdf(datum, verwalter, az):
    X = IDX()
    inv = [f for f in V.facturas_venta if f["kunde"] == "C6" and f["status"] == "überfällig"]
    inv.sort(key=lambda f: f["beleg"])
    rows = [["Nr.", "Rechnung", "Rechnungsdatum", "Fällig am", "Lieferschein(e)", "Betrag brutto EUR"]]
    tot = Decimal(0)
    for i, f in enumerate(inv, 1):
        rows.append([str(i), f["beleg"], dd(f["datum"]), dd(f["faellig"]), f["lieferscheine"].replace("|", ", "), de(f["brutto"])])
        tot += dec(f["brutto"])
    rows.append(["", "Summe Hauptforderung", "", "", "", de(tot)])
    story = [head_row([verwalter["kanzlei"], f"z. Hd. {verwalter['name']}", verwalter["strasse"], verwalter["ort"]],
                      [("Datum", dd(datum)), ("Ihr Az.", az), ("Unser Zeichen", "JH/C6"), ("Gläubiger-Nr.", "wird vergeben")]),
             Spacer(1, 10 * mm), P("Anmeldung einer Forderung zur Insolvenztabelle (§ 174 InsO)", "h2"),
             P("Insolvenzverfahren über das Vermögen der Kornmayer Fahrzeugteile GmbH, Am Hofgarten 3, 74613 Öhringen", "b"),
             P(f"Amtsgericht Heilbronn – Insolvenzgericht – Az. {az}", "n"), Spacer(1, 4 * mm),
             P("Gläubigerin: " + f"{KV['name']}, {KV['street']}, {KV['plz']} {KV['city']}, vertreten durch die "
               f"Geschäftsführer {KV['gf']}", "j"),
             P("Wir melden die nachstehenden Forderungen aus Warenlieferungen (Kaufpreisforderungen gemäß "
               "Rahmenvertrag RV-2024-008) zur Insolvenztabelle an:", "j"),
             table(rows, [10 * mm, 22 * mm, 28 * mm, 24 * mm, 56 * mm, 34 * mm], right=(5,), font_size=7.8, bold_rows=(-1,)),
             Spacer(1, 3 * mm),
             P(f"Angemeldeter Gesamtbetrag (Hauptforderung): {eur(tot)}. Zinsen und Kosten werden nicht angemeldet.", "j"),
             P("Hinsichtlich der gelieferten und noch beim Schuldner vorhandenen Ware wird der verlängerte "
               "Eigentumsvorbehalt gemäß Ziffer 9 unserer Allgemeinen Liefer- und Zahlungsbedingungen geltend gemacht; "
               "ein Aussonderungs- bzw. Absonderungsrecht wird vorsorglich angezeigt.", "j"),
             P("Anlagen: Kopien der Rechnungen, Lieferscheine und Rahmenvertrag; Kontoauszug Debitor 11516.", "j"),
             Spacer(1, 8 * mm), P("Kleinert & Vogt Präzisionsteile GmbH", "n"), docs.Signature("fa-jh"),
             P("i. A. Jörg Hofmann, Leiter Rechnungswesen", "n")]
    return ("Forderungsanmeldung Kornmayer Fahrzeugteile GmbH.pdf",
            _pdf(story, "Forderungsanmeldung", "Jörg Hofmann", page_numbers=None), "application/pdf")


def preisschreiben_pdf(datum):
    story = [head_row(["An unsere Kunden"], [("Datum", dd(datum)), ("Ansprechpartner", "Katrin Wagner"),
                                             ("Telefon", person("kv06")["tel"])]),
             Spacer(1, 10 * mm), P("Preisanpassung zum 01.01.2026", "h1"), Spacer(1, 2 * mm),
             P("Sehr geehrte Damen und Herren,", "j"),
             P("wir danken Ihnen für die gute Zusammenarbeit im Jahr 2025. Leider sind auch bei uns die Kosten erneut "
               "deutlich gestiegen: Die tarifliche Entgelterhöhung der Metall- und Elektroindustrie zum 01.04.2025, höhere "
               "Netzentgelte für Strom sowie gestiegene Preise für Werkzeuge und Fremdbearbeitung (Härten, Beschichten) "
               "können wir nicht länger vollständig auffangen.", "j"),
             P("Wir passen daher unsere Preise für alle Teile, für die keine abweichende vertragliche Vereinbarung "
               "besteht, zum 01.01.2026 um 2,5 % an. Bereits bestätigte Aufträge und Lieferabrufe mit Liefertermin "
               "bis 31.12.2025 berechnen wir zu den bisherigen Preisen.", "j"),
             P("Kunden mit Rahmenvertrag erhalten zu den dort vereinbarten Terminen eine gesonderte Mitteilung.", "j"),
             P("Für Rückfragen stehen Ihnen Ihre Ansprechpartner im Vertrieb gern zur Verfügung. Wir freuen uns auf die "
               "weitere Zusammenarbeit im Jahr 2026.", "j"), Spacer(1, 6 * mm), P("Mit freundlichen Grüßen", "n"),
             Spacer(1, 2 * mm), docs.Signature("ps-kw"), P("Katrin Wagner\nLeiterin Vertrieb", "n")]
    return ("Preisanpassung 2026 Kleinert & Vogt.pdf", _pdf(story, "Preisanpassung 2026", "Katrin Wagner", page_numbers=None),
            "application/pdf")


# ---------------------------------------------------------------- Spedition Ammertal: signed letter (scanned)
def ammertal_letter_scan():
    s = supplier("S061")
    ch = [x for x in V.cambios_bancarios if x["lieferant"] == "S061"][0]

    def page(c, doc):
        W, H = doc.pagesize
        c.setFillColor(colors.HexColor("#1D5E3A"))
        c.setFont("Helvetica-Bold", 17)
        c.drawString(20 * mm, H - 22 * mm, "SPEDITION AMMERTAL")
        c.setFont("Helvetica", 8)
        c.drawString(20 * mm, H - 27 * mm, safe(f"Spedition Ammertal GmbH · {s['street']} · {s['plz']} {s['ort']}"))
        c.drawString(20 * mm, H - 31 * mm, safe(f"Tel. {s['tel']} · {s['web']}"))
        c.setFont("Helvetica", 6.5)
        c.setFillColor(colors.HexColor("#333333"))
        c.drawString(20 * mm, 14 * mm, safe(f"Geschäftsführung: {s['gf']} · {s['court']} {s['hrb']} · USt-IdNr. {s['ust_id']}"))
    gf = s["gf"].split(",")[0].strip()
    story = [P(KV["name"] + "\nBuchhaltung / Kreditoren\n" + KV["street"] + f"\n{KV['plz']} {KV['city']}", "n"),
             Spacer(1, 8 * mm), P(f"{s['ort'].split('/')[0]}, {dd(ch['datum'])}", "r"), Spacer(1, 6 * mm),
             P("Änderung unserer Bankverbindung", "h2"), Spacer(1, 2 * mm),
             P("Sehr geehrte Damen und Herren,", "j"),
             P("im Zuge der Zusammenlegung unserer Geschäftskonten führen wir ab sofort nur noch ein Geschäftskonto. "
               "Bitte überweisen Sie alle Zahlungen ab dem 15.10.2026 ausschließlich auf die folgende Bankverbindung:", "j"),
             table([["Kontoinhaber", "Spedition Ammertal GmbH"], ["Bank", "Volksbank Ammerbuch-Gäu eG"],
                    ["IBAN (neu)", ch["iban_neu"]], ["BIC", "GENODES1VAG"]], [40 * mm, 90 * mm], header=False, font_size=9),
             Spacer(1, 3 * mm),
             P(f"Unsere bisherige Verbindung (IBAN {ch['iban_alt']}) wird zum 31.12.2026 aufgelöst. Eine Bestätigung "
               "der Bank über die Kontoinhaberschaft liegt diesem Schreiben bei. Für Rückfragen erreichen Sie unseren "
               f"Ansprechpartner Herrn {s['contact']} unter {s['tel']}.", "j"),
             Spacer(1, 6 * mm), P("Mit freundlichen Grüßen", "n"), docs.Signature("amm-gf", w=50 * mm),
             P(f"{gf}\nGeschäftsführer", "n"), Spacer(1, 8 * mm),
             docs.Stamp(["Eingegangen", dd(D(2026, 10, 6))], seed="amm-stamp", color="#2A3F8F")]
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "a.pdf")
        build_pdf(p, story, on_page=page, margins=(22, 20, 40, 22), title="", creator="")
        q = os.path.join(td, "s.pdf")
        docs.scan(p, q, seed="ammertal-letter", when=dt.datetime(2026, 10, 6, 8, 41))
        with open(q, "rb") as fh:
            return ("Scan_20261006_084112.pdf", fh.read(), "application/pdf")


def fake_bank_pdf():
    ch = [x for x in V.cambios_bancarios if x["lieferant"] == "S001"][0]
    story = [P("Bestätigung der Kontoverbindung", "h1"), Spacer(1, 4 * mm),
             P("Hiermit bestätigen wir, dass das nachfolgende Konto auf den Namen des Kontoinhabers geführt wird:", "j"),
             table([["Kontoinhaber", "Stahlkontor Sued GmbH"], ["IBAN", ch["iban_neu"]], ["BIC", "GENODEF1S12"],
                    ["Eröffnet am", "02.09.2026"]], [40 * mm, 90 * mm], header=False, font_size=9),
             Spacer(1, 8 * mm), P("Mit freundlichen Gruessen\nIhre Kundenbetreuung", "n"),
             P("Dieses Schreiben wurde maschinell erstellt und ist ohne Unterschrift gültig.", "xs")]
    return ("Bankbestaetigung_Stahlkontor.pdf", docs.pdf_bytes(story, title="Bankbestaetigung", creator="Microsoft Word",
                                                              margins=(25, 25, 30, 25), note=docs.SYNTH_NOTE),
            "application/pdf")


# ---------------------------------------------------------------- internal Excel lists
XL = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def gehalt_xlsx():
    rows = [["Gehaltsanpassungen 2026 – AT-Angestellte und Führungskräfte (VERTRAULICH)"], [],
            ["Pers.-Nr.", "Name", "Abteilung", "Position", "Monatsgehalt 2025", "Erhöhung %", "Monatsgehalt 2026",
             "gültig ab", "Mehrkosten p. a. (13,3 Gehälter)"]]
    tot = Decimal(0)
    for g in V.gehaltsanpassungen_2026:
        diff = q2((dec(g["gehalt_2026"]) - dec(g["gehalt_2025"])) * Decimal("13.3"))
        tot += diff
        rows.append([int(g["personalnummer"]), g["name"], g["abteilung"], g["position"], dec(g["gehalt_2025"]),
                     dec(g["erhoehung_pct"]) / 100, dec(g["gehalt_2026"]), pd(g["gueltig_ab"]), diff])
    rows += [[], ["Summe", "", "", "", "", "", "", "", tot]]
    sheet = {"name": "AT 2026", "rows": rows, "bold_rows": [0, 2, len(rows) - 1], "freeze": "A4",
             "formats": {5: "0.0%", 4: "#,##0.00 €", 6: "#,##0.00 €", 8: "#,##0.00 €"}}
    return ("Gehaltsanpassungen 2026.xlsx", docs.xlsx_bytes([sheet], creator="Anja Fischer",
                                                            when=dt.datetime(2025, 12, 9, 10, 5), date_fmt="DD.MM.YYYY"), XL)


def db_xlsx():
    """Contribution margin per customer, H1 2026: net revenue of invoices minus credit notes, minus manufacturing cost
    of the parts invoiced (articulos.herstellkosten)."""
    X = IDX()
    rev, hk = defaultdict(Decimal), defaultdict(Decimal)
    for f in V.facturas_venta:
        if not ("2026-01-01" <= f["datum"] <= "2026-06-30") or f["status"] == "storniert":
            continue
        sign = 1 if f["art"] == "RE" else -1
        rev[f["kunde"]] += sign * dec(f["netto"])
        if f["art"] == "RE":
            for l in X["fvl"][f["beleg"]]:
                if l["artikel"] and l["artikel"] in X["art"]:
                    hk[f["kunde"]] += dec(l["menge"]) * dec(X["art"][l["artikel"]]["herstellkosten"])
    rows = [["Deckungsbeitrag je Kunde 1. Halbjahr 2026 (VERTRAULICH – nur Geschäftsführung)"],
            ["Basis: Nettoumsatz SAP (Rechnungen abzgl. Gutschriften), Herstellkosten lt. Kalkulation"], [],
            ["Kunde", "Kd.-Nr.", "Branche", "Umsatz netto", "Herstellkosten", "DB I", "DB-Quote"]]
    order = sorted(rev, key=lambda k: -rev[k])
    T = [Decimal(0)] * 3
    for k in order:
        c = cust(k)
        h_ = q2(hk[k])
        db = rev[k] - h_
        rows.append([c["name"], c["sap_code"], c["branche"], q2(rev[k]), h_, q2(db),
                     (db / rev[k]) if rev[k] else Decimal(0)])
        T[0] += rev[k]
        T[1] += h_
        T[2] += db
    rows += [[], ["Summe", "", "", q2(T[0]), q2(T[1]), q2(T[2]), T[2] / T[0]]]
    sheet = {"name": "DB H1 2026", "rows": rows, "bold_rows": [0, 3, len(rows) - 1], "freeze": "B5",
             "formats": {6: "0.0%"}, "autofilter": True}
    return ("DB je Kunde H1 2026.xlsx", docs.xlsx_bytes([sheet], creator="Sabine Vogt",
                                                        when=dt.datetime(2026, 7, 8, 7, 52), date_fmt="DD.MM.YYYY"), XL)


def abweichungen_rows():
    """The November 2026 supplier invoices that don't match PO or goods receipt (status 'in Prüfung')."""
    X = IDX()
    rows = []
    for f in V.facturas_compra:
        # Melanie's list of 24.11.2026: only what had arrived by then (Schleiferei Fils comes on 30.11.)
        if f["status"] == "in Prüfung" and "2026-11-01" <= f["eingang"] <= "2026-11-24":
            rows.append(f)
    rows.sort(key=lambda f: f["sap_beleg"])
    return rows


def detail_de(f):
    d = f["abweichung_detail"]
    import re
    m = re.match(r"(Preis|Menge) (.+): berechnet ([\d.]+), (Bestellung|Wareneingang) ([\d.]+)", d)
    if not m:
        return d
    kind, art, a, ref, b = m.groups()
    nd = 4 if kind == "Preis" else 3

    def f_(x):
        v = Decimal(x)
        return de(v, nd) if kind == "Preis" else qty(v)
    return f"{art}: berechnet {f_(a)}{' €' if kind == 'Preis' else ''}, lt. {ref} {f_(b)}{' €' if kind == 'Preis' else ''}"


def abweichungen_xlsx():
    rows = [["Eingangsrechnungen November 2026 – Abweichungen zu Bestellung / Wareneingang"], [],
            ["SAP-Beleg (Eingangsbuch)", "Lieferant", "Rechnungs-Nr.", "Rechnungsdatum", "Eingang", "Format", "Netto",
             "Brutto", "Abweichung", "Detail", "Bestellung", "Wareneingang", "Status"]]
    for f in abweichungen_rows():
        s = supplier(f["lieferant"])
        rows.append([f["sap_beleg"], s["name"], f["lieferant_re_nr"], pd(f["datum"]), pd(f["eingang"]), f["format"],
                     dec(f["netto"]), dec(f["brutto"]),
                     {"preis": "Preis", "menge": "Menge", "ohne_bestellnr": "ohne Bestellnummer"}[f["abweichung"]],
                     detail_de(f), f["bestellungen"].replace("|", ", "), f["wareneingaenge"].replace("|", ", "), "in Prüfung"])
    sheet = {"name": "Abweichungen 11-2026", "rows": rows, "bold_rows": [0, 2], "freeze": "A4", "autofilter": True}
    return ("Abweichungen ER November 2026.xlsx", docs.xlsx_bytes([sheet], creator="Melanie Schröder",
                                                                  when=dt.datetime(2026, 11, 24, 15, 37), date_fmt="DD.MM.YYYY"), XL)


from .base import contact_of  # noqa: E402  (used by mahnung_pdf)
