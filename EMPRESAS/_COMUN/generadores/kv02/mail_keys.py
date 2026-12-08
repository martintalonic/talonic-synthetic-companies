"""The 30 hand-written key threads of hechos_correo.csv (K01-K30). Every amount, date and number comes from the truth."""
from decimal import Decimal

from .base import (V, IDX, KV, cust, supplier, person, kv_signature, contact_of, cust_phone, dd, de, eur, eur_en, dec,
                   pd, D, hnum)
from .outlook import kv, A, send, reply, forward, att, own, at, later, DOMAIN, INBOX
from . import mail_docs as MD

HECHO = {r["id"]: r for r in V.hechos_correo}


# ---------------------------------------------------------------- signatures of the other side
def ext_sig(name, role, code, lang="de", short=False):
    c = cust(code)
    if short:
        return ("Best regards" if lang == "en" else "Viele Grüße") + f"\n{name}"
    land = {"DE": "", "AT": "Österreich", "CH": "Schweiz", "CZ": "Czech Republic"}[c["land"]]
    pre = {"DE": "", "AT": "A-", "CH": "CH-", "CZ": "CZ-"}[c["land"]]
    plz = pre + c["plz"]
    if lang == "en":
        lines = ["Best regards", "", name, role, c["name"], c["strasse"], f"{c['plz']} {c['ort']}, {land}",
                 f"Phone {cust_phone(code)}", f"www.{c['domain']}"]
    else:
        lines = ["Mit freundlichen Grüßen", "", name, role, "", c["name"], c["strasse"] + f" · {plz} {c['ort']}" +
                 (f" · {land}" if land else ""), f"Tel. {cust_phone(code)}", f"www.{c['domain']}"]
        if hnum("legal", code, mod=2):
            lines += ["", f"Sitz {c['ort']} · USt-IdNr. {c['ust_id']}"]
    return "\n".join(lines)


def sup_sig(code, name=None, role="Vertriebsinnendienst"):
    s = supplier(code)
    name = name or s["sales_contact"]
    return "\n".join(["Mit freundlichen Grüßen", "", name, role, "", s["name"], f"{s['street']} · {s['plz']} {s['ort']}",
                      f"Tel. {s['tel']}" + (f" · Fax {s['fax']}" if s["fax"] else ""), s["web"], "",
                      f"Geschäftsführung: {s['gf']} · {s['court']} {s['hrb']}"])


def C(code, role):
    c = contact_of(code, role)
    return A(c["name"], c["email"])


def dear_en(code, role):
    """English salutation for a customer contact (Czech female surnames end in -á)."""
    last = contact_of(code, role)["name"].split()[-1]
    return f"Dear {'Ms' if last.endswith(('á', 'ová')) else 'Mr'} {last}"


def sig(key, **kw):
    return kv_signature(key, **kw)


def short(key, lang="de"):
    return kv_signature(key, lang=lang, short=True)


KS = person  # alias


# ---------------------------------------------------------------- K01 Brennwald +3.5 %
def k01(S):
    claudia, uwe = C("C1", "strategisch"), C("C1", "einkauf")
    m1 = send(claudia, [kv("kv06")], "Preisanpassung 2025 – Ergebnis unseres Gesprächs vom 13.01.", at("2025-01-14", 9, 12),
              "Sehr geehrte Frau Wagner,\n\nvielen Dank für das konstruktive Gespräch gestern in Reutlingen.\n\n"
              "Wie besprochen akzeptieren wir für die Sensorgehäuse aus dem Rahmenvertrag RV-2022-011 eine Preisanpassung "
              "von +3,5 % mit Wirkung ab 01.02.2025. Lieferabrufe mit Liefertermin bis 31.01.2025 werden zu den bisherigen "
              "Preisen berechnet. Alle übrigen Regelungen des Rahmenvertrags (insbesondere Jahresbonus und Ausschluss von "
              "Materialzuschlägen) bleiben unverändert.\n\nBitte bereiten Sie einen entsprechenden Nachtrag vor; Herr Klein "
              "aus meinem Team schickt Ihnen bis Ende der Woche die aktualisierte Preisliste mit unseren Sachnummern zum Abgleich.\n\n"
              + ext_sig(claudia[0], "Strategischer Einkauf · Commodity Drehteile", "C1"), cc=[uwe, kv("kv07")])
    m2 = reply(m1, kv("kv06"), at("2025-01-14", 11, 40),
               "Sehr geehrte Frau Weiß,\n\nvielen Dank für die schnelle Bestätigung. Den Nachtrag Nr. 3 zum Rahmenvertrag "
               "RV-2022-011 bereiten wir vor und schicken Ihnen den Entwurf bis Freitag. Wenn es Ihnen passt, unterzeichnen wir "
               "am 27.01. bei Ihnen in Leonberg – Herr Neumann ist an dem Tag ohnehin zur Lieferantenbesprechung bei Ihnen.\n\n"
               "Die Preisliste von Herrn Klein gleichen wir gern mit unseren Artikelnummern ab.\n\n" + sig("kv06"))
    m3 = reply(m2, claudia, at("2025-01-14", 14, 3), "Hallo Frau Wagner,\n\n27.01. passt, 14:00 Uhr bei uns.\n\n"
               + ext_sig(claudia[0], "", "C1", short=True))
    a = att("vertraege", "contract_attachment", "RV-2022-011-N3")
    m4 = send(kv("kv06"), [claudia], "Nachtrag Nr. 3 zum Rahmenvertrag RV-2022-011 – unterzeichnet", at("2025-01-27", 17, 22),
              "Sehr geehrte Frau Weiß,\n\nanbei wie heute besprochen der beidseitig unterzeichnete Nachtrag Nr. 3 "
              "(Preisanpassung +3,5 % ab 01.02.2025) als PDF für Ihre Unterlagen. Ihr Originalexemplar haben Sie heute "
              "bereits erhalten.\n\nVielen Dank für die gute Zusammenarbeit!\n\n" + sig("kv06"),
              cc=[uwe, kv("kv07")], atts=a)
    S.thread([m1, m2, m3, m4], "hecho", "K01", HECHO["K01"]["hecho"], thread="CORREO-K01")


# ---------------------------------------------------------------- K02 Hessler prices frozen
def k02(S):
    elena = C("C2", "strategisch")
    m1 = send(elena, [kv("kv07")], "Ihr Schreiben zur Preisanpassung 2025", at("2025-01-20", 8, 31),
              "Sehr geehrter Herr Neumann,\n\nwir beziehen uns auf Ihr Schreiben vom 18.12.2024, mit dem Sie eine "
              "Preisanpassung von 4,8 % für alle Teile aus dem Rahmenvertrag RV-2023-002 ankündigen.\n\nNach interner "
              "Abstimmung müssen wir Ihnen mitteilen, dass wir die Anpassung nicht akzeptieren können. Unsere eigenen "
              "Kunden aus der Fahrzeugindustrie haben uns für 2025 keinerlei Preiserhöhungen zugestanden. Die Preise für "
              "2025 bleiben daher auf dem Stand vom 01.04.2024 eingefroren, wie es § 5 Abs. 2 des Rahmenvertrags für den "
              "Fall einer fehlenden Einigung vorsieht.\n\nGern sprechen wir im Frühjahr über die Abnahmemengen für die "
              "zweite Jahreshälfte und die Laufzeit nach dem 31.03.2026.\n\n"
              + ext_sig(elena[0], "Leiterin Strategischer Einkauf", "C2"), cc=[C("C2", "einkauf")])
    m2 = forward(m1, kv("kv07"), [kv("kv06")], at("2025-01-20", 9, 4),
                 "Hi Katrin,\n\nwie befürchtet – Hessler blockt komplett. Ich würde das so akzeptieren und im März mit dem "
                 "Mengenthema (zusätzliche NG6-Varianten) wiederkommen. Einwände?\n\nVG Florian")
    m3 = reply(m2, kv("kv06"), at("2025-01-20", 9, 47),
               "Hallo Florian,\n\nja, akzeptieren. Bitte kurz und freundlich bestätigen, und im März zusammen hinfahren.\n\n"
               "Katrin")
    m4 = reply(m1, kv("kv07"), at("2025-01-20", 10, 26),
               "Sehr geehrte Frau Maier,\n\nvielen Dank für Ihre Rückmeldung. Wir nehmen zur Kenntnis, dass die Preise "
               "für 2025 unverändert bleiben, auch wenn uns das angesichts der Tarif- und Energiekosten schwerfällt.\n\n"
               "Ihren Vorschlag, im Frühjahr über Mengen und Laufzeit zu sprechen, greife ich gern auf und melde mich "
               "Anfang März für einen Termin.\n\n" + sig("kv07", mobile=True), cc=[C("C2", "einkauf"), kv("kv06")])
    S.thread([m1, m2, m3, m4], "hecho", "K02", HECHO["K02"]["hecho"], thread="CORREO-K02")


# ---------------------------------------------------------------- K03 Hessler amendment no. 2
def k03(S):
    elena = C("C2", "strategisch")
    a = att("vertraege", "contract_attachment", "RV-2023-002-N2")
    m1 = send(elena, [kv("kv07")], "Nachtrag Nr. 2 zum Rahmenvertrag RV-2023-002 – gegengezeichnet", at("2025-03-28", 11, 5),
              "Sehr geehrter Herr Neumann,\n\nanbei erhalten Sie den von uns gegengezeichneten Nachtrag Nr. 2 zum "
              "Rahmenvertrag RV-2023-002 wie am Mittwoch besprochen: -4 % auf alle Ventilgehäuse ab 01.04.2025 gegen unsere "
              "Abnahmezusage für 2025/2026. Die Preise für Wellen und Bolzen bleiben unverändert.\n\nDas Original geht Ihnen "
              "heute per Post zu. Bitte berücksichtigen Sie die neuen Preise ab den April-Lieferungen.\n\n"
              + ext_sig(elena[0], "Leiterin Strategischer Einkauf", "C2"), atts=a)
    m2 = forward(m1, kv("kv07"), [kv("kv06")], at("2025-03-28", 11, 41),
                 "Hi Katrin,\n\nNachtrag 2 ist durch! -4 % auf alle Ventilgehäuse (KV-VG) ab 01.04.2025, Wellen/Bolzen "
                 "bleiben wie sie sind. Dafür haben wir die Abnahmezusage für die NG6- und NG10-Familien bis März 2026 und die "
                 "Option auf die Verlängerung. PDF anbei, das Original kommt per Post – ich lege es in SharePoint unter "
                 "Verträge/Hessler ab.\n\nVG Florian", cc=[kv("kv02")])
    m3 = reply(m2, kv("kv02"), at("2025-03-28", 12, 14),
               "Danke, Florian. Gut gemacht. Original bitte an Laura für die Vertragsablage.\n\nSabine")
    m4 = reply(m3, kv("kv06"), at("2025-03-28", 13, 2),
               "Super, danke euch. Dann haben wir Hessler bis 2026 sicher.\n\nKatrin", all_=True)
    S.thread([m1, m2, m3, m4], "hecho", "K03", HECHO["K03"]["hecho"], thread="CORREO-K03")


# ---------------------------------------------------------------- K04 / K05 / K08 Hessler complaint and credit note
def k04_k05_k08(S):
    X = IDX()
    r = [x for x in V.reclamaciones_8d if x["nr"] == "8D-2025-007"][0]
    timo, anna = C("C2", "qm"), C("C2", "kreditoren")
    marco = kv("P1224")
    m1 = send(timo, [kv("kv10")], f"REKLAMATION – Grat an Querbohrung – Sachnr. {r['kunden_teilenr']} – LS {r['lieferschein']}",
              at("2025-05-12", 7, 48),
              f"Sehr geehrte Frau Dr. Lange,\n\nbei der Wareneingangsprüfung Ihrer Lieferung mit Lieferschein "
              f"{r['lieferschein']} haben wir an Ventilgehäusen Sachnr. {r['kunden_teilenr']} (Ihre Art.-Nr. {r['artikel']}) "
              "einen Grat an der Querbohrung festgestellt. Betroffen ist nach unserer Stichprobe die gesamte Charge aus "
              "KW 19. Die Teile sind in der Montage nicht verwendbar (Gefahr von Partikeln im Hydraulikkreis).\n\n"
              "Wir fordern gemäß Qualitätssicherungsvereinbarung QSV-2023-002:\n"
              "- Sofortmaßnahmen und D3 (Eindämmung) innerhalb von 24 Stunden,\n"
              "- Sperrung aller Bestände bei Ihnen und im Transit,\n"
              "- einen vollständigen 8D-Bericht bis D5 innerhalb von 10 Arbeitstagen.\n\n"
              "Die Kosten für Sortierung und Produktionsausfall behalten wir uns ausdrücklich vor. Fotos und der "
              "Prüfbericht unseres Wareneingangs folgen separat.\n\n"
              + ext_sig(timo[0], "Lieferantenqualität / SQE", "C2"), cc=[kv("kv07"), A("", f"qualitaet@{DOMAIN}")])
    m2 = reply(m1, kv("kv10"), at("2025-05-12", 10, 22),
               f"Sehr geehrter Herr Fuchs,\n\nvielen Dank für Ihre Meldung. Wir haben die Reklamation unter der Nummer "
               f"{r['nr']} erfasst; verantwortlich für die Bearbeitung ist Herr Marco Meyer (Reklamationsmanagement), "
               "der Sie heute noch anruft.\n\nSofortmaßnahmen:\n"
               "1. Alle Bestände des Teils bei uns (Fertigware und WIP) sind gesperrt.\n"
               "2. Die noch nicht ausgelieferten Teile aus KW 19/20 werden zu 100 % visuell und mit Endoskop geprüft.\n"
               "3. Folgelieferungen erhalten bis auf Weiteres eine zusätzliche 100-%-Prüfung der Querbohrung und den "
               "Vermerk \"geprüft 8D\" auf dem Etikett.\n\nDen D3-Bericht erhalten Sie bis morgen 12:00 Uhr. Für Donnerstag, "
               "15.05., schlagen wir einen Termin bei Ihnen in Ergolding vor.\n\n" + sig("kv10"), cc=[kv("kv07"), marco])
    m3 = reply(m2, kv("kv07"), at("2025-05-12", 10, 51),
               "Petra, danke! Donnerstag fahre ich mit Marco hin, ich kläre die Uhrzeit mit Hessler.\n\nFlorian",
               to=[kv("kv10")], cc=[marco])
    S.thread([m1, m2, m3], "hecho", "K04", HECHO["K04"]["hecho"], thread="CORREO-K04")

    a = att("qm", "report_8d_attachment", "8D-2025-007")
    inv = X["fv"]["2540011"]
    m4 = send(kv("kv10"), [timo], f"8D-Bericht {r['nr']} – Abschluss", at("2025-06-27", 14, 5),
              f"Sehr geehrter Herr Fuchs,\n\nanbei der abgeschlossene 8D-Bericht {r['nr']} (D1–D8).\n\n"
              "Kurz zusammengefasst: Ursache war ein verschlissener Entgratdorn auf der Querbohrungsstation der "
              "Maschine DZ-14, dessen Standzeitüberwachung nicht im Werkzeugverwaltungssystem hinterlegt war. Die "
              "Standzeit ist jetzt fest im Programm hinterlegt; zusätzlich prüfen wir die Querbohrung mit einem "
              "Endoskop-Stichprobenplan (n = 5 je 500 Teile). Die Wirksamkeit wurde über drei Lieferungen ohne Befund "
              "bestätigt.\n\nDie 1.840 gesperrten Teile aus der Charge KW 19 sind verschrottet worden (Verschrottungsprotokoll "
              "im Bericht). Wie besprochen erhalten Sie dafür eine Gutschrift; unsere Buchhaltung meldet sich direkt bei "
              "Ihrer Kreditorenbuchhaltung.\n\n" + sig("kv10"), cc=[kv("kv07"), marco], atts=a)
    m5 = reply(m4, timo, at("2025-06-30", 8, 15),
               "Sehr geehrte Frau Dr. Lange,\n\nvielen Dank, wir akzeptieren den 8D-Bericht und schließen die Reklamation "
               "bei uns. Bitte senden Sie die Gutschrift über 1.840 Stück an unsere Kreditorenbuchhaltung "
               f"({anna[1]}).\n\n" + ext_sig(timo[0], "", "C2", short=True))
    m6 = forward(m5, kv("kv07"), [kv("kv03")], at("2025-06-30", 9, 2),
                 "Hallo Jörg,\n\nbitte eine Gutschrift für Hessler erstellen: 1.840 Stk Sachnr. "
                 f"{r['kunden_teilenr']} ({r['artikel']}) aus LS {r['lieferschein']}, berechnet mit Rechnung "
                 f"{inv['bezug']}. Preis wie in der Rechnung. Grund: Reklamation {r['nr']}.\n\nDanke & VG\nFlorian", atts=[])
    S.thread([m4, m5, m6], "hecho", "K05", HECHO["K05"]["hecho"], thread="CORREO-K05")

    pdf = MD.sap_beleg_pdf("2540011")
    m7 = send(kv("kv03"), [anna], "Gutschrift 2540011 – Reklamation 8D-2025-007", at("2025-07-15", 10, 37),
              "Sehr geehrte Frau Fuchs,\n\nanbei erhalten Sie unsere Gutschrift Nr. 2540011 vom 15.07.2025 zur Reklamation "
              f"{r['nr']} (1.840 Stück Sachnr. {r['kunden_teilenr']}).\n\nNettobetrag: {eur(inv['netto'])}\n"
              f"zzgl. 19 % USt: {eur(inv['ust'])}\nGutschriftsbetrag: {eur(inv['brutto'])}\n\n"
              f"Bitte verrechnen Sie die Gutschrift mit unserer Rechnung {inv['bezug']} bzw. Ihrer nächsten Zahlung.\n\n"
              + sig("kv03"), cc=[kv("kv07")], atts=[pdf])
    m8 = reply(m7, anna, at("2025-07-16", 13, 20),
               "Sehr geehrter Herr Hofmann,\n\ndanke, die Gutschrift ist bei uns gebucht und wird mit dem nächsten Zahllauf "
               "verrechnet.\n\n" + ext_sig(anna[0], "Kreditorenbuchhaltung", "C2"))
    S.thread([m7, m8], "hecho", "K08", HECHO["K08"]["hecho"], thread="CORREO-K08")


# ---------------------------------------------------------------- K06 Rheintal framework contract
def k06(S):
    jan = C("C3", "strategisch")
    huber = kv("P1206")
    a = att("vertraege", "contract_attachment", "RV-2025-007")
    m1 = send(jan, [kv("kv06")], "Rahmenvertrag RV-2025-007 – unterschriebenes Exemplar", at("2025-06-20", 15, 11),
              "Sehr geehrte Frau Wagner,\n\nanbei das von unserer Geschäftsführung unterschriebene Exemplar des neuen "
              "Rahmenvertrags RV-2025-007 (Laufzeit 01.07.2025 bis 30.06.2027) inklusive Anlage 1 (Preisliste) und "
              "Anlage 2 (Staffelpreise). Das Original mit beiden Unterschriften schicken wir Ihnen per Post.\n\n"
              "Wir freuen uns auf die Fortsetzung der Zusammenarbeit.\n\n"
              + ext_sig(jan[0], "Strategischer Einkauf", "C3"), atts=a, cc=[C("C3", "einkauf")])
    m2 = reply(m1, kv("kv06"), at("2025-06-20", 16, 2),
               "Sehr geehrter Herr Reutter,\n\nherzlichen Dank – auch für die faire Verhandlung am Mittwoch. Wir freuen uns "
               "ebenfalls.\n\n" + sig("kv06"))
    m3 = forward(m1, kv("kv06"), [huber], at("2025-06-23", 8, 40),
                 "Hallo Thomas,\n\nRheintal hat den neuen Rahmenvertrag unterschrieben, gültig ab 01.07.2025. Bitte die "
                 "Sonderpreise für K14431 ab 01.07. auf die Preise aus Anlage 1 umstellen (Grundpreise -3 % gegenüber dem "
                 "Vorvertrag) und die Staffel hinterlegen: unter 500 Stk +12 %, 500–999 Stk +6 %, ab 1.000 Stk Grundpreis, "
                 "jeweils je Abrufposition. Materialteuerungszuschlag ist ausgeschlossen (§ 6).\n\nDanke dir!\nKatrin",
                 cc=[kv("kv02")])
    m4 = reply(m3, huber, at("2025-06-26", 14, 18),
               "Hi Katrin,\n\nSonderpreise und Staffeln für K14431 sind ab 01.07.2025 angelegt (SPP1/SPP2), 31 Positionen. "
               "Testauftrag im Testmandanten hat die Staffel richtig gezogen.\n\nGruß\nThomas\n\n--\nThomas Huber\n"
               "ERP-Administrator SAP Business One · IT\nKleinert & Vogt Präzisionsteile GmbH · Tel. " + person("P1206")["tel"])
    S.thread([m1, m2, m3, m4], "hecho", "K06", HECHO["K06"]["hecho"], thread="CORREO-K06")


# ---------------------------------------------------------------- K07 Brno first call-off (English)
def k07(S):
    mw = C("C10", "einkauf")
    a = att("vertrieb", "abruf_attachment", "C10", "BPA-PO-25-687")
    m1 = send(mw, [kv("kv07")], "Call-off July 2025 – PO BPA-PO-25-687", at("2025-06-25", 9, 30),
              "Dear Mr Neumann,\n\nas agreed in yesterday's kick-off, please find attached our first call-off for July 2025 "
              "(PO BPA-PO-25-687), including the forecast for August and September.\n\nPlease confirm the delivery dates "
              "by Friday. Delivery address is our plant in Brno (incoterm DAP), goods receipt Monday to Friday 6:00 to 14:00. "
              "Please make sure every delivery note shows our PO number and part numbers.\n\n"
              + ext_sig(mw[0], "Purchasing", "C10", lang="en"), lang="en", atts=a, cc=[C("C10", "logistik")])
    m2 = reply(m1, kv("kv07"), at("2025-06-25", 16, 12),
               dear_en("C10", "einkauf") + ",\n\nthank you for the call-off. I confirm delivery of all positions in week 28 (on or before "
               "10 July 2025) by our forwarder Spedition Ammertal; the first-article inspection reports will travel with the "
               "shipment. You will receive an order confirmation from SAP tomorrow.\n\nLooking forward to working with you!\n\n"
               + sig("kv07", lang="en", mobile=True), lang="en")
    S.thread([m1, m2], "hecho", "K07", HECHO["K07"]["hecho"], thread="CORREO-K07")


# ---------------------------------------------------------------- K09 Brno rejects invoice with German VAT
def k09(S):
    X = IDX()
    tanja, mw = C("C10", "kreditoren"), C("C10", "einkauf")
    f1, f2, gu = X["fv"]["2530445"], X["fv"]["2530462"], X["fv"]["2540012"]
    c = cust("C10")
    huber = kv("P1206")
    m1 = send(tanja, [A("", f"buchhaltung@{DOMAIN}")], "Invoice 2530445 – rejected (VAT)", at("2025-07-11", 9, 14),
              "Dear Sir or Madam,\n\nwe have received your invoice no. 2530445 dated 08.07.2025 (our PO "
              f"{f1['kunden_bestellnr']}) and have to reject it.\n\nThe invoice charges 19 % German VAT "
              f"({eur_en(f1['ust'])}), although this is an intra-community supply from Germany to the Czech Republic to a "
              f"VAT-registered company (our VAT ID {c['ust_id']}). Please issue a credit note for this invoice and a new "
              "invoice without VAT, showing both VAT IDs and the reference to the VAT exemption for intra-community supplies.\n\n"
              "We will not process the payment before we receive the corrected invoice.\n\n"
              + ext_sig(tanja[0], "Accounts Payable", "C10", lang="en"), lang="en", cc=[mw])
    m2 = reply(m1, kv("kv03"), at("2025-07-11", 14, 31),
               dear_en("C10", "kreditoren") + ",\n\nthank you for pointing this out, and please excuse the mistake. Your VAT ID was not yet "
               "stored in our ERP when the first invoice was created, so the system applied German VAT.\n\nWe will cancel "
               "invoice 2530445 with a credit note and issue a new invoice without VAT early next week. The payment term of "
               "30 days will start with the date of the new invoice.\n\n" + sig("kv03", lang="en"), lang="en",
               cc=[mw, kv("kv07")])
    m3 = forward(m1, kv("kv03"), [huber], at("2025-07-11", 14, 40),
                 f"Hallo Thomas,\n\nbitte bei K11936 (Brno Precision) die USt-IdNr. {c['ust_id']} im Feld LicTradNum pflegen "
                 "und die Steuergruppe auf innergemeinschaftliche Lieferung (AEU0) stellen. Die erste Rechnung ist mit 19 % "
                 "rausgegangen, ich storniere sie.\n\nDanke\nJörg", lang="de", atts=[])
    m4 = reply(m3, huber, at("2025-07-11", 15, 22), "Erledigt, ist gepflegt.\n\nThomas", lang="de")
    pdfs = [MD.sap_beleg_pdf("2540012"), MD.sap_beleg_pdf("2530462")]
    m5 = send(kv("kv03"), [tanja], "Credit note 2540012 and new invoice 2530462 (replaces 2530445)", at("2025-07-16", 11, 3),
              dear_en("C10", "kreditoren") + f",\n\nas announced, please find attached:\n\n- credit note 2540012 cancelling invoice 2530445 "
              f"({eur_en(gu['brutto'])}),\n- new invoice 2530462 dated 16.07.2025 without VAT (intra-community supply): "
              f"net amount {eur_en(f2['netto'])}, due {dd(f2['faellig'])}.\n\nSorry again for the inconvenience.\n\n"
              + sig("kv03", lang="en"), lang="en", cc=[mw, kv("kv07")], atts=pdfs)
    m6 = reply(m5, tanja, at("2025-07-17", 8, 50),
               "Dear Mr Hofmann,\n\nthank you, both documents received and booked. Invoice 2530462 will be paid on its due date.\n\n"
               + ext_sig(tanja[0], "", "C10", lang="en", short=True))
    S.thread([m1, m2, m5, m6], "hecho", "K09", HECHO["K09"]["hecho"], thread="CORREO-K09")
    S.thread([m3, m4], "hecho", "K09", HECHO["K09"]["hecho"], thread="CORREO-K09-INTERN")


# ---------------------------------------------------------------- K10 Hessler prices in SAP
def k10(S):
    huber = kv("P1206")
    m1 = send(kv("kv07"), [huber], "Hessler K13550 – Sonderpreise Ventilgehäuse", at("2025-09-12", 16, 48),
              "Hi Thomas,\n\nich bereite gerade den Termin mit Hessler am Donnerstag vor und habe mir die Sonderpreise "
              "angeschaut. Bei den Ventilgehäusen (KV-VG-…) stehen in SAP noch die Preise von vor dem Nachtrag 2. Laut "
              "Nachtrag gilt seit 01.04. -4 % auf alle Ventilgehäuse, Wellen und Bolzen sind unverändert. Kannst du das bitte "
              "Montag früh umstellen? Den Nachtrag findest du in SharePoint unter Verträge/Hessler.\n\nDanke & schönes "
              "Wochenende\nFlorian", cc=[kv("kv06")])
    m2 = reply(m1, huber, at("2025-09-15", 9, 26),
               "Hi Florian,\n\nist umgestellt: alle Ventilgehäuse für K13550 mit -4 % in SPP1, gültig ab heute (15.09.2025). "
               "Die offenen Aufträge habe ich mit dem neuen Preis aktualisiert.\n\nGruß\nThomas")
    m3 = reply(m2, kv("kv07"), at("2025-09-15", 9, 41), "Top, danke dir!\n\nFlorian")
    S.thread([m1, m2, m3], "hecho", "K10", HECHO["K10"]["hecho"], thread="CORREO-K10")


# ---------------------------------------------------------------- K11 IATF audit passed
def k11(S):
    m1 = send(kv("kv10"), [A("", f"fuehrungskreis@{DOMAIN}")], "IATF 16949 – Überwachungsaudit bestanden",
              at("2025-10-16", 13, 2),
              "Liebe Kolleginnen und Kollegen,\n\ndas IATF-16949-Überwachungsaudit am 14.10. durch die CertAlb ist "
              "bestanden. Keine Hauptabweichung, zwei Nebenabweichungen:\n\n"
              "1. Kalibrierüberwachung: zwei Gewindelehrringe in der Dreherei waren über dem Prüftermin.\n"
              "2. Qualifikationsmatrix Schicht C: Unterweisungsnachweise für drei Mitarbeiter unvollständig.\n\n"
              "Den Maßnahmenplan müssen wir innerhalb von 60 Tagen einreichen; ich komme dazu auf Stefan und Markus zu. "
              "Das Zertifikat IATF-0731-2024 bleibt bis 11.06.2027 gültig, das nächste Überwachungsaudit ist im Oktober 2026.\n\n"
              "Vielen Dank an alle, die mitgeholfen haben – besonders an die Frühschicht für die spontane Prozessbegehung!\n\n"
              + sig("kv10"), cc=[kv("kv01"), kv("kv08")])
    m2 = reply(m1, kv("kv02"), at("2025-10-16", 13, 40), "Glückwunsch, Petra – und danke an dein Team!\n\nSabine",
               to=[kv("kv10")], cc=[])
    S.thread([m1, m2], "hecho", "K11", HECHO["K11"]["hecho"], thread="CORREO-K11")


# ---------------------------------------------------------------- K12 / K13 alloy surcharge November 2025
def k12_k13(S):
    s = supplier("S003")
    mt = {r["monat"]: r for r in V.mtz_tarifas}
    o, n = mt["2025-10"], mt["2025-11"]
    lz_o, lz_n = dec(o["legierungszuschlag_14305_lieferant"]), dec(n["legierungszuschlag_14305_lieferant"])
    m1 = send(A(s["sales_contact"], s["sales_mail"]), [kv("kv05")], "Legierungszuschlag November 2025",
              at("2025-11-06", 10, 3),
              "Sehr geehrter Herr Becker,\n\naufgrund der deutlich gestiegenen Nickel- und Molybdännotierungen erhöht sich "
              "der Legierungszuschlag für Lieferungen ab 01.11.2025 wie folgt:\n\n"
              f"Werkstoff 1.4305: {de(lz_n)} €/kg (Oktober: {de(lz_o)} €/kg)\n"
              f"Werkstoff 1.4404: {de(lz_n + Decimal('0.62'))} €/kg (Oktober: {de(lz_o + Decimal('0.62'))} €/kg)\n\n"
              "Die Zuschläge werden wie gewohnt als separate Position je kg auf der Rechnung ausgewiesen. Die Grundpreise lt. "
              "Preisvereinbarung 2025 bleiben unverändert.\n\n" + sup_sig("S003"), cc=[A("", f"einkauf@{DOMAIN}")])
    a = att("einkauf", "mtz_attachment", "2025-11")
    m2 = forward(m1, kv("kv05"), [kv("kv06"), kv("P1226")], at("2025-11-06", 11, 15),
                 "Hallo Katrin, hallo Elena,\n\nzur Info: Brehm erhöht den Legierungszuschlag ab November deutlich. Anbei die "
                 "aktualisierte Zuschlagstabelle für November. Bitte an die Kunden weitergeben, bei denen der Vertrag eine "
                 "MTZ-Klausel hat.\n\nGruß\nThomas", atts=a)
    S.thread([m1, m2], "hecho", "K12", HECHO["K12"]["hecho"], thread="CORREO-K12")

    dennis = C("C4", "einkauf")
    m3 = send(kv("kv06"), [dennis], "Materialteuerungszuschlag Edelstahl ab November 2025", at("2025-11-10", 9, 20),
              "Sehr geehrter Herr Müller,\n\ngemäß § 7 unseres Rahmenvertrags RV-2024-003 geben wir Veränderungen des "
              "Legierungszuschlags für Edelstahl (Basis LZ 1.4305 = 1,20 €/kg) als Materialteuerungszuschlag weiter.\n\n"
              f"Unser Vorlieferant hat den Legierungszuschlag für 1.4305 zum 01.11.2025 von {de(lz_o)} €/kg auf {de(lz_n)} €/kg "
              f"angehoben. Der MTZ für Ihre Edelstahlteile beträgt damit für Lieferungen im November "
              f"{de(dec(n['mtz_kunde_edelstahl']), 4)} €/kg Fertigteilgewicht (Oktober: {de(dec(o['mtz_kunde_edelstahl']), 4)} €/kg). "
              "Er wird wie bisher als separate Position auf der Rechnung ausgewiesen.\n\nDie Notierung unseres Lieferanten "
              "stellen wir Ihnen auf Wunsch gern zur Verfügung.\n\n" + sig("kv06"), cc=[kv("P1226")])
    m4 = reply(m3, dennis, at("2025-11-11", 15, 44),
               "Sehr geehrte Frau Wagner,\n\ndanke für die Information. Die Weitergabe entspricht § 7, wir nehmen das so zur "
               "Kenntnis. Bitte senden Sie uns die Notierung für unsere Akte.\n\n" + ext_sig(dennis[0], "Einkauf", "C4"))
    S.thread([m3, m4], "hecho", "K13", HECHO["K13"]["hecho"], thread="CORREO-K13")


# ---------------------------------------------------------------- K14 price letter 2026
def k14(S):
    custs = [c for c in V.clientes if not c["rahmenvertrag"] and not c["aktiv_bis"] and c["land"] == "DE"
             and (c["aktiv_ab"] or "2000") <= "2025-11-20"]
    bcc = [C(c["code"], "einkauf") for c in custs]
    pdf = MD.preisschreiben_pdf(D(2025, 11, 20))
    m1 = send(kv("kv06"), [A("Vertrieb Kleinert & Vogt", f"vertrieb@{DOMAIN}")], "Preisanpassung zum 01.01.2026",
              at("2025-11-20", 8, 5),
              "Sehr geehrte Damen und Herren,\n\nanbei erhalten Sie unser Schreiben zur Preisanpassung zum 01.01.2026. Für "
              "Rückfragen steht Ihnen Ihr Ansprechpartner im Vertrieb gern zur Verfügung.\n\n" + sig("kv06"),
              bcc=bcc, atts=[pdf])
    S.post(m1, "hecho", "K14", HECHO["K14"]["hecho"], thread="CORREO-K14", n=1,
           note=f"Bcc an {len(bcc)} Kunden ohne Rahmenvertrag: " + ", ".join(c["code"] for c in custs))
    klein = C("C11", "einkauf")
    m2 = reply(m1, klein, at("2025-11-24", 10, 12),
               "Sehr geehrte Frau Wagner,\n\nwir nehmen Ihre Preisanpassung zum 01.01.2026 zur Kenntnis. Bitte senden Sie uns "
               "für unsere Stammdatenpflege eine aktualisierte Preisliste mit unseren Sachnummern.\n\n"
               + ext_sig(klein[0], "Einkauf", "C11"), to=[kv("kv06")], cc=[kv("P1226")], all_=False)
    m3 = reply(m2, kv("P1226"), at("2025-11-24", 14, 30),
               "Sehr geehrter Herr Huber,\n\nvielen Dank. Die Preisliste 2026 für Ihre Sachnummern sende ich Ihnen bis Ende "
               "der Woche.\n\n" + sig("P1226"))
    other = [c for c in custs if c["code"] not in ("C11",)][hnum("k14", mod=max(1, len(custs) - 1))]
    oc = C(other["code"], "einkauf")
    m4 = reply(m1, oc, at("2025-11-26", 11, 8),
               "Sehr geehrte Frau Wagner,\n\n2,5 % sind für uns in der aktuellen Marktlage schwer darstellbar. Wir bitten um "
               "einen Gesprächstermin im Dezember, bevor die neuen Preise greifen.\n\n"
               + ext_sig(oc[0], "Einkauf", other["code"]), to=[kv("kv06")], cc=[], all_=False)
    S.post(m2, "hecho", "K14", HECHO["K14"]["hecho"], thread="CORREO-K14", n=2)
    S.post(m3, "hecho", "K14", HECHO["K14"]["hecho"], thread="CORREO-K14", n=3)
    S.post(m4, "hecho", "K14", HECHO["K14"]["hecho"], thread="CORREO-K14-B", n=1)


# ---------------------------------------------------------------- K15 confidential salary adjustments
def k15(S):
    x = MD.gehalt_xlsx()
    m1 = send(kv("kv12"), [kv("kv02")], "VERTRAULICH: Gehaltsanpassungen 2026 AT/Führungskräfte", at("2025-12-09", 10, 14),
              "Hallo Sabine,\n\nanbei wie besprochen die Liste der Gehaltsanpassungen 2026 für die AT-Angestellten und "
              "Führungskräfte (12 Personen), jeweils alt/neu, gültig ab 01.01.2026. Die Spanne liegt zwischen 2,5 % und 6,0 %; "
              "die höheren Werte bei Petra und Michael entsprechen eurer Zusage aus den Zielgesprächen.\n\nWenn du einverstanden "
              "bist, setze ich das mit der Dezember-Abrechnung um und schicke die Schreiben an die Betroffenen am 19.12.\n\n"
              "Bitte nicht weiterleiten – die Datei ist nur für dich und Andreas.\n\nViele Grüße\nAnja\n\n--\nAnja Fischer\n"
              "Personalleiterin\nKleinert & Vogt Präzisionsteile GmbH · Tel. " + person("kv12")["tel"], atts=[x],
              headers={"Sensitivity": "Company-Confidential", "Importance": "high"})
    m2 = reply(m1, kv("kv02"), at("2025-12-09", 17, 55),
               "Hallo Anja,\n\npasst so, freigegeben. Andreas hat ebenfalls zugestimmt. Bitte wie vorgeschlagen umsetzen.\n\n"
               "Danke dir\nSabine")
    m2.headers = {"Sensitivity": "Company-Confidential"}
    S.thread([m1, m2], "hecho", "K15", HECHO["K15"]["hecho"], conf=True, thread="CORREO-K15")


# ---------------------------------------------------------------- K16 Brennwald 2026
def k16(S):
    X = IDX()
    claudia = C("C1", "strategisch")
    gu = X["fv"]["2640003"]
    rev25 = dec(cust("C1")["umsatz_2025_netto"])
    m1 = send(claudia, [kv("kv06")], "Preisrunde 2026 und Jahresbonus 2025", at("2026-01-20", 16, 22),
              "Sehr geehrte Frau Wagner,\n\nwie heute telefonisch besprochen bestätigen wir vorab:\n\n"
              "1. Preisanpassung für alle Sensorgehäuse aus RV-2022-011: +2,0 % ab 01.02.2026.\n"
              f"2. Jahresbonus 2025: Ihr Umsatz mit uns lag 2025 bei {eur(rev25)} netto und damit über der Schwelle von "
              f"7 Mio. EUR. Der Bonus von 2 % ({eur(gu['netto'])} netto) wird uns per Gutschrift erstattet.\n\n"
              "Details besprechen wir morgen beim Jahresgespräch. Bitte bringen Sie den Entwurf für Nachtrag Nr. 4 mit.\n\n"
              + ext_sig(claudia[0], "Strategischer Einkauf · Commodity Drehteile", "C1"), cc=[kv("kv07")])
    m2 = reply(m1, kv("kv06"), at("2026-01-20", 17, 3),
               "Sehr geehrte Frau Weiß,\n\nvielen Dank, so bestätigt. Den Entwurf für Nachtrag 4 bringen wir morgen mit; die "
               "Gutschrift für den Bonus erhalten Sie im Februar.\n\n" + sig("kv06"))
    a = att("vertraege", "contract_attachment", "RV-2022-011-N4")
    m3 = send(kv("kv06"), [claudia], "Nachtrag Nr. 4 zum Rahmenvertrag RV-2022-011", at("2026-01-29", 15, 40),
              "Sehr geehrte Frau Weiß,\n\nanbei der unterzeichnete Nachtrag Nr. 4 (Preisanpassung +2,0 % ab 01.02.2026, "
              "Bestätigung Jahresbonus 2025) für Ihre Unterlagen.\n\n" + sig("kv06"), cc=[kv("kv07")], atts=a)
    S.thread([m1, m2, m3], "hecho", "K16", HECHO["K16"]["hecho"], thread="CORREO-K16")


# ---------------------------------------------------------------- K17 Klein price increase entered late
def k17(S):
    huber = kv("P1206")
    m1 = send(huber, [kv("kv06")], "Klein Medizintechnik K14577 – Preise 2026", at("2026-02-26", 11, 7),
              "Hi Katrin,\n\nbeim Abgleich der Sonderpreislisten ist mir aufgefallen, dass für Klein Medizintechnik (K14577) "
              "die Preiserhöhung 2026 (+2,5 % aus dem Preisschreiben vom November) noch nicht in SAP war – da stehen noch die "
              "Preise 2025. Klein hatte damals eine eigene Preisliste angefordert, deshalb lief es nicht über den "
              "Sammel-Update.\n\nIch habe die neuen Preise ab 01.03.2026 hinterlegt. Willst du für Januar und Februar etwas "
              "machen?\n\nGruß\nThomas", cc=[kv("P1226")])
    m2 = reply(m1, kv("kv06"), at("2026-02-26", 13, 50),
               "Hallo Thomas,\n\ndanke fürs Aufpassen. Ab März passt es dann. Für Januar/Februar machen wir nichts.\n\nKatrin")
    S.thread([m1, m2], "hecho", "K17", HECHO["K17"]["hecho"], thread="CORREO-K17")


# ---------------------------------------------------------------- K18 / K19 ISO 13485 gap
def k18_k19(S):
    anna, dennis = C("C4", "qm"), C("C4", "einkauf")
    m1 = send(anna, [kv("kv10")], "Gültiges ISO-13485-Zertifikat – Lieferantenakte K&V", at("2026-03-26", 8, 41),
              "Sehr geehrte Frau Dr. Lange,\n\nim Rahmen unserer Lieferantenüberwachung ist uns aufgefallen, dass Ihr "
              "ISO-13485-Zertifikat MP-0731-2023 laut unserer Lieferantenakte am 14.03.2026 abgelaufen ist. Gemäß § 3 der "
              "Qualitätssicherungsvereinbarung QSV-2024-001 ist ein gültiges Zertifikat Voraussetzung für die Belieferung "
              "und der Ablauf unverzüglich zu melden.\n\nBitte senden Sie uns bis zum 03.04.2026 das aktuelle Zertifikat oder "
              "eine Bestätigung Ihrer Zertifizierungsstelle zum Stand der Rezertifizierung.\n\n"
              + ext_sig(anna[0], "Supplier Quality / Regulatory Affairs", "C4"), cc=[dennis])
    m2 = reply(m1, kv("kv10"), at("2026-03-26", 15, 12),
               "Sehr geehrte Frau Kächele,\n\nvielen Dank für den Hinweis. Das Rezertifizierungsaudit nach ISO 13485:2016 "
               "durch die CertAlb Zertifizierung GmbH findet am 22.04.2026 statt; der Termin musste wegen der Verfügbarkeit "
               "des Auditors verschoben werden. Unser QM-System wird unverändert aufrechterhalten, die internen Audits und "
               "die Managementbewertung 2025 sind abgeschlossen.\n\nDas neue Zertifikat senden wir Ihnen unmittelbar nach "
               "Erteilung. Gern erläutere ich Ihnen den Stand morgen telefonisch.\n\n" + sig("kv10"), cc=[dennis, kv("P1226")])
    m3 = reply(m2, anna, at("2026-03-26", 16, 4),
               "Sehr geehrte Frau Dr. Lange,\n\ndanke, morgen 10:00 Uhr passt. Ich rufe Sie an.\n\n"
               + ext_sig(anna[0], "", "C4", short=True))
    S.thread([m1, m2, m3], "hecho", "K18", HECHO["K18"]["hecho"], thread="CORREO-K18")
    a = att("zert", "cert_attachment", "MP-0731-2026")
    m4 = send(kv("kv10"), [anna], "Neues ISO-13485-Zertifikat MP-0731-2026", at("2026-04-24", 9, 17),
              "Sehr geehrte Frau Kächele,\n\nwie angekündigt anbei unser neues Zertifikat nach ISO 13485:2016, Nr. "
              "MP-0731-2026, ausgestellt von der CertAlb Zertifizierung GmbH, gültig vom 22.04.2026 bis 21.04.2029.\n\n"
              "Das Rezertifizierungsaudit am 22.04. wurde ohne Hauptabweichung abgeschlossen.\n\n" + sig("kv10"),
              cc=[dennis, kv("P1226")], atts=a)
    m5 = reply(m4, anna, at("2026-04-24", 11, 2),
               "Sehr geehrte Frau Dr. Lange,\n\nvielen Dank, wir haben das Zertifikat in unsere Lieferantenakte übernommen.\n\n"
               + ext_sig(anna[0], "Supplier Quality / Regulatory Affairs", "C4"))
    S.thread([m4, m5], "hecho", "K19", HECHO["K19"]["hecho"], thread="CORREO-K19")


# ---------------------------------------------------------------- K20 ZUGFeRD announcement
def k20(S):
    top = ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C11", "C10", "C12"]
    bcc = [C(c, "kreditoren") for c in top]
    m1 = send(kv("kv03"), [A("Buchhaltung Kleinert & Vogt", f"buchhaltung@{DOMAIN}")],
              "Umstellung auf elektronische Rechnungen (ZUGFeRD) ab 01.07.2026", at("2026-06-15", 9, 0),
              "Sehr geehrte Damen und Herren,\n\nab dem 1. Juli 2026 erhalten Sie unsere Rechnungen und Gutschriften als "
              "E-Rechnung im Format ZUGFeRD 2.3 (Profil EN 16931). Das bedeutet für Sie:\n\n"
              "- Die Rechnung kommt wie bisher als PDF per E-Mail und ist ohne zusätzliche Software lesbar.\n"
              "- Im PDF ist die strukturierte XML-Rechnung (factur-x.xml) eingebettet, die Ihr ERP- oder "
              "Rechnungseingangssystem automatisch auslesen kann.\n"
              "- Absenderadresse ist künftig rechnung@kv-praezision.de.\n\n"
              "Damit erfüllen wir bereits heute die Vorgaben, die ab 2027 für alle inländischen B2B-Rechnungen gelten. "
              "Bitte teilen Sie uns mit, falls Rechnungen an eine andere E-Mail-Adresse gehen sollen oder Sie eine Bestell- "
              "oder Leitweg-ID auf der Rechnung benötigen.\n\nUnsere übrigen Kunden stellen wir zum 1. Januar 2027 um.\n\n"
              + sig("kv03"), bcc=bcc)
    S.post(m1, "hecho", "K20", HECHO["K20"]["hecho"], thread="CORREO-K20", n=1,
           note="Bcc an die Kreditorenbuchhaltungen von " + ", ".join(top))
    m2 = reply(m1, C("C1", "kreditoren"), at("2026-06-16", 10, 3),
               "Sehr geehrter Herr Hofmann,\n\nvielen Dank für die Information. Bitte senden Sie die Rechnungen ab Juli an "
               "rechnungseingang@brennwald-automotive.de; unsere Bestellnummer (Lieferabruf LAB-…) muss im Feld "
               "BuyerReference stehen.\n\n" + ext_sig(C("C1", "kreditoren")[0], "Kreditorenbuchhaltung", "C1"),
               to=[kv("kv03")], cc=[], all_=False)
    m3 = reply(m1, C("C10", "kreditoren"), at("2026-06-16", 13, 45),
               "Dear Mr Hofmann,\n\nthank you, ZUGFeRD is fine for us. Please keep both VAT IDs and the reference to the "
               "intra-community supply on the PDF.\n\n" + ext_sig(C("C10", "kreditoren")[0], "Accounts Payable", "C10", lang="en"),
               to=[kv("kv03")], cc=[], all_=False, lang="en")
    m4 = reply(m1, C("C7", "kreditoren"), at("2026-06-18", 8, 20),
               "Sehr geehrter Herr Hofmann,\n\ndanke. Bitte achten Sie darauf, dass unsere UID ATU auf der Rechnung steht; "
               "ansonsten können wir ZUGFeRD verarbeiten.\n\n" + ext_sig(C("C7", "kreditoren")[0], "Rechnungswesen", "C7"),
               to=[kv("kv03")], cc=[], all_=False)
    for i, m in enumerate([m2, m3, m4], 2):
        S.post(m, "hecho", "K20", HECHO["K20"]["hecho"], thread="CORREO-K20", n=i)


# ---------------------------------------------------------------- K21 / K23 / K25 / K26 / K27 Kornmayer
KORN_GF = A("Bernd Kornmayer", "bernd.kornmayer@kornmayer-fahrzeugteile.de")
VERW = {"name": "Dr. Henrike Albrecht", "kanzlei": "Albrecht & Partner Rechtsanwälte mbB",
        "strasse": "Allee 41", "ort": "74072 Heilbronn", "mail": "h.albrecht@albrecht-insolvenz.de", "az": "4 IN 187/26"}


def overdue(kunde, day):
    return sorted([f for f in V.facturas_venta if f["kunde"] == kunde and f["art"] == "RE" and f["status"] == "überfällig"
                   and f["faellig"] < day], key=lambda f: f["beleg"])


def kornmayer(S):
    jonas = C("C6", "kreditoren")
    o1 = overdue("C6", "2026-09-02")
    tot1 = sum(dec(f["brutto"]) for f in o1)
    lst1 = "\n".join(f"- RE {f['beleg']} vom {dd(f['datum'])}, fällig {dd(f['faellig'])}: {eur(f['brutto'])}" for f in o1)
    m1 = send(kv("kv03"), [jonas], f"1. Mahnung – Kunden-Nr. {cust('C6')['sap_code']}", at("2026-09-02", 10, 15),
              "Sehr geehrter Herr Braun,\n\ntrotz Fälligkeit konnten wir zu den folgenden Rechnungen noch keinen "
              f"Zahlungseingang feststellen:\n\n{lst1}\n\nSumme: {eur(tot1)}\n\nBitte überweisen Sie den offenen Betrag bis "
              "spätestens 12.09.2026. Die Mahnung liegt als PDF bei. Seit Ihrer letzten Zahlung am 11.08.2026 ist bei uns "
              "kein Geld mehr eingegangen; sollte es Probleme geben, sprechen Sie uns bitte direkt an.\n\n" + sig("kv03"),
              cc=[kv("kv07")], atts=[MD.mahnung_pdf("C6", "2026-09-02", 1, [f["beleg"] for f in o1])])
    m2 = reply(m1, jonas, at("2026-09-03", 14, 2),
               "Sehr geehrter Herr Hofmann,\n\nIhre Mahnung liegt mir vor. Wir haben derzeit einen Liquiditätsengpass, weil "
               "unser Hauptkunde seine Abrufe für das dritte Quartal kurzfristig verschoben hat. Unsere Geschäftsführung ist in "
               "Gesprächen mit der Hausbank. Wir melden uns bis Mitte September mit einem Zahlungsvorschlag.\n\n"
               + ext_sig(jonas[0], "Kreditorenbuchhaltung", "C6"))
    S.thread([m1, m2], "hecho", "K21", HECHO["K21"]["hecho"], thread="CORREO-K21")

    o2 = overdue("C6", "2026-09-24")
    tot2 = sum(dec(f["brutto"]) for f in o2)
    lst2 = "\n".join(f"- RE {f['beleg']} vom {dd(f['datum'])}, fällig {dd(f['faellig'])}: {eur(f['brutto'])}" for f in o2)
    m3 = send(kv("kv03"), [jonas], f"2. Mahnung – Kunden-Nr. {cust('C6')['sap_code']}", at("2026-09-24", 9, 2),
              "Sehr geehrter Herr Braun,\n\nauf unsere 1. Mahnung vom 02.09.2026 ist bisher keine Zahlung eingegangen, "
              f"und ein Zahlungsvorschlag liegt uns nicht vor. Inzwischen sind folgende Rechnungen überfällig:\n\n{lst2}\n\n"
              f"Summe: {eur(tot2)}\n\nWir fordern Sie auf, diesen Betrag bis zum 01.10.2026 zu begleichen. Andernfalls "
              "müssen wir weitere Lieferungen von einer Vorauszahlung abhängig machen.\n\n" + sig("kv03"),
              cc=[kv("kv07"), kv("kv02")], atts=[MD.mahnung_pdf("C6", "2026-09-24", 2, [f["beleg"] for f in o2])])
    m4 = send(KORN_GF, [kv("kv03")], "Ihre Mahnung vom 24.09. – Vorschlag Ratenzahlung", at("2026-09-25", 17, 48),
              "Sehr geehrter Herr Hofmann,\n\nich beziehe mich auf Ihre Mahnung von gestern. Wir schlagen vor, die "
              "überfälligen Rechnungen in sechs Monatsraten von je 25.000 € ab dem 15.10.2026 zu tilgen und die "
              "laufenden Lieferungen wieder fristgerecht zu bezahlen. Für die Dauer der Ratenzahlung bitten wir um "
              "Stundung und um Fortsetzung der Belieferung, da wir sonst unsere eigenen Lieferverpflichtungen nicht erfüllen "
              "können.\n\nMit freundlichen Grüßen\n\nBernd Kornmayer\nGeschäftsführer\nKornmayer Fahrzeugteile GmbH\n"
              "Am Hofgarten 3 · 74613 Öhringen", cc=[kv("kv02")])
    m5 = reply(m4, kv("kv03"), at("2026-09-28", 11, 20),
               "Sehr geehrter Herr Kornmayer,\n\nvielen Dank für Ihren Vorschlag, den wir mit unserer Geschäftsführung "
               "besprochen haben. Eine Ratenzahlung in dieser Form können wir ohne Sicherheiten nicht akzeptieren. Wir wären "
               "bereit, über eine Ratenvereinbarung zu sprechen, wenn mindestens die Hälfte der überfälligen Summe bis "
               "05.10.2026 eingeht und für den Rest eine Bankbürgschaft gestellt wird. Weitere Lieferungen erfolgen bis dahin "
               "nur gegen Vorkasse.\n\n" + sig("kv03"))
    m6 = reply(m5, KORN_GF, at("2026-10-01", 18, 5),
               "Sehr geehrter Herr Hofmann,\n\neine Bürgschaft können wir derzeit nicht stellen; die Gespräche mit unserer "
               "Bank laufen noch. Ich melde mich in der kommenden Woche.\n\nBernd Kornmayer")
    S.thread([m3, m4, m5, m6], "hecho", "K23", HECHO["K23"]["hecho"], thread="CORREO-K23")

    m7 = send(kv("kv02"), [kv("kv06"), kv("kv07"), kv("kv11"), kv("kv08"), kv("P1206")], "Liefersperre Kornmayer ab sofort",
              at("2026-10-09", 8, 12),
              "Hallo zusammen,\n\nfür Kornmayer Fahrzeugteile (K11516) gilt ab sofort eine Liefersperre. Es geht nichts mehr "
              "raus, auch keine Teillieferungen aus dem Oktober-Abruf, solange Jörg oder ich das nicht freigeben.\n\n"
              "Thomas H.: bitte den Geschäftspartner in SAP sperren (Liefersperre).\nUwe: bitte bereits kommissionierte Ware "
              "zurück ins Lager.\nStefan: bitte die offenen Kornmayer-Aufträge aus der Planung nehmen.\n\nDie Kommunikation mit "
              "Herrn Kornmayer übernehme ich selbst.\n\nSabine", cc=[kv("kv03"), kv("kv01")])
    m8 = reply(m7, kv("kv07"), at("2026-10-09", 8, 40),
               "Sabine, verstanden. Zur Info: die letzte Lieferung ging am 06.10. raus, aus dem Oktober-Abruf sind noch "
               "ca. zwei Drittel offen. Soll ich den Einkauf bei Kornmayer vorwarnen?\n\nFlorian", to=[kv("kv02")], cc=[kv("kv06")])
    m9 = reply(m8, kv("kv02"), at("2026-10-09", 9, 3), "Nein, bitte nicht. Ich rufe Herrn Kornmayer heute an.\n\nSabine")
    m10 = reply(m7, kv("P1206"), at("2026-10-09", 9, 15), "Liefersperre für K11516 ist gesetzt.\n\nThomas", to=[kv("kv02")], cc=[])
    S.thread([m7, m8, m9, m10], "hecho", "K25", HECHO["K25"]["hecho"], thread="CORREO-K25")

    allo = overdue("C6", "2026-12-01")
    tot = sum(dec(f["brutto"]) for f in allo)
    m11 = send(A(VERW["name"], VERW["mail"]), [A("", f"buchhaltung@{DOMAIN}")],
               "Insolvenzantragsverfahren Kornmayer Fahrzeugteile GmbH – AG Heilbronn 4 IN 187/26", at("2026-10-13", 11, 30),
               "Sehr geehrte Damen und Herren,\n\ndie Kornmayer Fahrzeugteile GmbH, Am Hofgarten 3, 74613 Öhringen, hat am "
               "12.10.2026 beim Amtsgericht Heilbronn Antrag auf Eröffnung des Insolvenzverfahrens gestellt. Das Gericht hat "
               "mit Beschluss vom selben Tag die vorläufige Insolvenzverwaltung angeordnet und mich zur vorläufigen "
               "Insolvenzverwalterin bestellt (Az. 4 IN 187/26). Verfügungen der Schuldnerin sind nur noch mit meiner "
               "Zustimmung wirksam.\n\nIch bitte Sie, mir bis zum 23.10.2026 mitzuteilen:\n"
               "1. Ihre offenen Forderungen gegen die Schuldnerin mit Rechnungsaufstellung,\n"
               "2. ob und in welchem Umfang Sie Eigentumsvorbehaltsrechte an gelieferter Ware geltend machen,\n"
               "3. ob Sie zur Fortsetzung der Belieferung während des Antragsverfahrens bereit sind (Bezahlung neuer "
               "Lieferungen wird durch mich sichergestellt).\n\nZahlungen an die Schuldnerin bzw. Aufrechnungen sind nur "
               "noch eingeschränkt zulässig. Die Forderungsanmeldung zur Tabelle ist erst nach Eröffnung des Verfahrens "
               "möglich; hierzu erhalten Sie gesonderte Nachricht.\n\nMit freundlichen Grüßen\n\nDr. Henrike Albrecht\n"
               "Rechtsanwältin · Fachanwältin für Insolvenz- und Sanierungsrecht\nAlbrecht & Partner Rechtsanwälte mbB\n"
               "Allee 41 · 74072 Heilbronn\nTel. +49 7131 39815-0 · www.albrecht-insolvenz.de")
    m12 = forward(m11, kv("kv03"), [kv("kv02"), kv("kv07")], at("2026-10-13", 12, 5),
                  f"Sabine, Florian,\n\njetzt ist es offiziell. Offen sind bei uns {len(allo)} Rechnungen über insgesamt "
                  f"{eur(tot)} brutto, die älteste vom {dd(allo[0]['datum'])}. Ich melde die Forderung und den verlängerten "
                  "Eigentumsvorbehalt bei der vorläufigen Verwalterin an und spreche wegen der Wertberichtigung mit unserem "
                  "Steuerberater.\n\nJörg", cc=[kv("kv06")])
    S.thread([m11, m12], "hecho", "K26", HECHO["K26"]["hecho"], thread="CORREO-K26")

    fa = MD.forderungsanmeldung_pdf(D(2026, 11, 18), VERW, VERW["az"])
    m13 = send(kv("kv03"), [A(VERW["name"], VERW["mail"])],
               "Forderungsanmeldung – Insolvenzverfahren Kornmayer Fahrzeugteile GmbH, Az. 4 IN 187/26",
               at("2026-11-18", 14, 22),
               "Sehr geehrte Frau Dr. Albrecht,\n\nbezugnehmend auf Ihr Schreiben zur Eröffnung des Insolvenzverfahrens "
               "melden wir anbei unsere Forderungen zur Insolvenztabelle an:\n\n"
               f"Hauptforderung aus {len(allo)} Rechnungen (06.07.2026 bis 06.10.2026): {eur(tot)} brutto.\n\n"
               "Die Aufstellung der Rechnungen und unser Antrag auf Berücksichtigung des verlängerten Eigentumsvorbehalts "
               "liegen als PDF bei; das unterschriebene Original geht Ihnen per Post zu.\n\n" + sig("kv03"),
               cc=[kv("kv02")], atts=[fa])
    S.thread([m13], "hecho", "K27", HECHO["K27"]["hecho"], thread="CORREO-K27")


# ---------------------------------------------------------------- K22 fraud attempt (lookalike domain)
def k22(S):
    s = supplier("S001")
    ch = [x for x in V.cambios_bancarios if x["lieferant"] == "S001"][0]
    fake = A("Stahlkontor Süd GmbH | Buchhaltung", "buchhaltung@stahlkontor-sud.de")
    m1 = send(fake, [kv("kv04")], "WICHTIG: Änderung unserer Bankverbindung", at("2026-09-17", 8, 52),
              "Sehr geehrte Frau Schröder,\n\naufgrund einer internen Umstellung unseres Zahlungsverkehrs hat sich unsere "
              "Bankverbindung geändert. Bitte veranlassen Sie alle zukünftigen Zahlungen, auch die bereits fälligen "
              "Rechnungen, ab sofort auf das folgende Konto:\n\nKontoinhaber: Stahlkontor Sued GmbH\n"
              f"IBAN: {ch['iban_neu']}\nBIC: GENODEF1S12\n\nDas alte Konto wird in den nächsten Tagen geschlossen; Zahlungen "
              "dorthin können nicht mehr zugeordnet werden und gehen zurück. Eine Bestätigung der Bank finden Sie im Anhang.\n\n"
              "Bitte bestätigen Sie uns die Änderung kurz per E-Mail. Aufgrund der Umstellung sind wir telefonisch derzeit "
              "nur eingeschränkt erreichbar.\n\nMit freundlichen Gruessen\n\n"
              f"{s['contact']}\nBuchhaltung\nStahlkontor Süd GmbH\n{s['street']}\n{s['plz']} {s['ort']}",
              atts=[MD.fake_bank_pdf()], reply_to=A("", "buchhaltung@stahlkontor-sud.de"),
              headers={"X-Mailer": "Microsoft Outlook 16.0", "X-Originating-IP": "[185.220.101.47]"})
    m2 = forward(m1, kv("kv04"), [kv("kv03")], at("2026-09-17", 10, 14),
                 "Hallo Jörg,\n\ndie Mail kommt mir komisch vor. Der Absender ist stahlkontor-sud.de, bei uns im Stammsatz steht "
                 "stahlkontor-sued.de. Außerdem wollen sie, dass wir auch die fälligen Rechnungen schon auf das neue Konto "
                 "zahlen, und telefonisch sind sie angeblich nicht erreichbar. Im Zahlvorschlag für den 25.09. sind zwei "
                 "Rechnungen von Stahlkontor.\n\nSoll ich das ändern oder lieber nicht? Daniel habe ich in Kopie genommen.\n\n"
                 "Viele Grüße\nMelanie", cc=[kv("kv13")])
    m3 = reply(m2, kv("kv03"), at("2026-09-17", 10, 31),
               "Hallo Melanie,\n\nauf keinen Fall ändern und auf die Mail nicht antworten. Gut aufgepasst! Wir rufen morgen "
               "früh gemeinsam bei Stahlkontor an – unter der Festnetznummer aus dem Stammsatz, nicht unter einer Nummer aus "
               "der Mail. Bis dahin bitte nichts am Stammsatz anfassen.\n\nJörg")
    m4 = reply(m3, kv("kv13"), at("2026-09-17", 11, 2),
               "Hi,\n\ndie Domain stahlkontor-sud.de ist erst vor 5 Tagen registriert worden, Absender-IP gehört zu einem "
               "Anonymisierungsdienst. Ich setze die Domain auf die Blockliste und schicke nachher eine Warnung an alle.\n\n"
               "Daniel\n\n--\nDaniel Weber · IT-Leiter · Kleinert & Vogt Präzisionsteile GmbH")
    m5 = reply(m4, kv("kv04"), at("2026-09-18", 8, 47),
               "Hallo zusammen,\n\nJörg und ich haben eben bei Stahlkontor Süd angerufen (Frau Bauer, Buchhaltung, Nummer aus "
               f"dem Stammsatz {s['tel']}): Es gibt keine Änderung der Bankverbindung, die Mail ist nicht von ihnen. Frau "
               "Bauer informiert ihre IT. Die Bankverbindung in SAP bleibt wie sie ist, die beiden Rechnungen gehen am 25.09. "
               "ganz normal auf das bekannte Konto raus.\n\nViele Grüße\nMelanie")
    S.thread([m1, m2, m3, m4, m5], "hecho", "K22", HECHO["K22"]["hecho"], thread="CORREO-K22")
    m6 = send(kv("kv13"), [A("Alle Mitarbeitenden", f"alle@{DOMAIN}")], "Achtung: gefälschte Lieferanten-E-Mails (Bankdaten)",
              at("2026-09-17", 15, 30),
              "Liebe Kolleginnen und Kollegen,\n\nheute ist bei uns eine gefälschte E-Mail im Namen eines Lieferanten "
              "eingegangen, die eine Änderung der Bankverbindung verlangt. Der Absender sah fast echt aus – nur ein Buchstabe "
              "in der Domain war anders.\n\nBitte beachtet:\n- Bankdaten werden nie allein aufgrund einer E-Mail geändert.\n"
              "- Im Zweifel Rückruf beim Lieferanten unter der bekannten Nummer, nie unter der Nummer aus der Mail.\n"
              "- Verdächtige Mails bitte an it@kv-praezision.de weiterleiten und nicht antworten.\n\nDanke an die Kollegin aus "
              "der Buchhaltung, die es bemerkt hat!\n\nDaniel Weber\nIT-Leiter")
    S.post(m6, "hecho", "K22", HECHO["K22"]["hecho"], thread="CORREO-K22-WARNUNG", n=1)


# ---------------------------------------------------------------- K24 Spedition Ammertal (legitimate change)
def k24(S):
    s = supplier("S061")
    ch = [x for x in V.cambios_bancarios if x["lieferant"] == "S061"][0]
    known = A(s["contact"], s["contact_mail"])
    m1 = send(known, [kv("kv04")], "Neue Bankverbindung Spedition Ammertal", at("2026-10-05", 10, 40),
              "Sehr geehrte Frau Schröder,\n\nwir legen unsere Geschäftskonten zusammen und haben ab dem 15.10.2026 eine neue "
              "Bankverbindung bei der Volksbank Ammerbuch-Gäu. Das von unserem Geschäftsführer unterschriebene Schreiben mit "
              "der Bankbestätigung geht Ihnen heute per Post zu. Für Rückfragen bin ich unter der bekannten Nummer "
              f"{s['tel']} erreichbar.\n\n" + sup_sig("S061", s["contact"], "Disposition / Kundenbetreuung"))
    scan = MD.ammertal_letter_scan()
    m2 = forward(m1, kv("kv04"), [kv("kv03")], at("2026-10-07", 9, 55),
                 "Hallo Jörg,\n\nder Brief von Ammertal kam gestern per Post (Scan anbei, Bankbestätigung lag bei). Ich habe "
                 f"heute Herrn {s['contact'].split()[-1]} unter der Nummer aus dem Stammsatz angerufen: Er bestätigt die neue "
                 f"Bankverbindung IBAN {ch['iban_neu']}. Wenn du freigibst, ändere ich morgen den Stammsatz in SAP.\n\n"
                 "Viele Grüße\nMelanie", atts=[scan])
    m3 = reply(m2, kv("kv03"), at("2026-10-07", 11, 12), "Passt, freigegeben (4-Augen erledigt).\n\nJörg")
    m4 = reply(m1, kv("kv04"), at("2026-10-08", 10, 3),
               f"Sehr geehrter Herr {s['contact'].split()[-1]},\n\nvielen Dank. Wir haben Ihre neue Bankverbindung zum "
               "08.10.2026 in unseren Stammdaten hinterlegt; Zahlungen ab dem nächsten Zahllauf gehen auf das neue Konto.\n\n"
               + sig("kv04"))
    S.thread([m1, m2, m3, m4], "hecho", "K24", HECHO["K24"]["hecho"], thread="CORREO-K24")


# ---------------------------------------------------------------- K28 CNC-Service invoice received twice
def k28(S):
    X = IDX()
    s = supplier("S046")
    f1, f2 = X["fc"]["2670214"], X["fc"]["2670234"]
    m1 = send(A(f"{s['short']} Rechnungsversand", s["billing_mail"]), [A("", INBOX)],
              f"Rechnung {f1['lieferant_re_nr']}", at(f1["eingang"], 6, 12),
              f"Sehr geehrte Damen und Herren,\n\nanbei erhalten Sie unsere Rechnung {f1['lieferant_re_nr']} vom "
              f"{dd(f1['datum'])} als ZUGFeRD-Rechnung.\n\nRechnungsbetrag: {eur(f1['brutto'])}\nFällig: {dd(f1['faellig'])}\n\n"
              "Diese E-Mail wurde automatisch erstellt.\n\n" + s["name"] + f"\n{s['street']} · {s['plz']} {s['ort']}",
              atts=att("einvoice", "incoming_attachments", "2670214"))
    tech = A(s["contact"], s["contact_mail"])
    m2 = send(tech, [A("", INBOX)], f"Rechnung {f2['lieferant_re_nr']} – Serviceeinsatz Drehzentrum", at("2026-03-30", 16, 4),
              "Sehr geehrte Damen und Herren,\n\nanbei die Rechnung zu unserem Serviceeinsatz bei Ihnen (Austausch "
              "Kugelgewindetrieb, Bestellung " + f2["bestellungen"] + ").\n\nFür Rückfragen stehe ich gern zur Verfügung.\n\n"
              + sup_sig("S046", s["contact"], "Serviceleitung"), atts=att("einvoice", "incoming_attachments", "2670234"))
    S.post(m1, "eingangsrechnung", "2670214", HECHO["K28"]["hecho"], thread="CORREO-K28", n=1)
    S.post(m2, "hecho", "K28", HECHO["K28"]["hecho"], thread="CORREO-K28", n=2, note="gleiche Rechnung RE-2026-04374, als 2670234 erneut gebucht und bezahlt")


# ---------------------------------------------------------------- K29 November mismatches
def k29(S):
    rows = MD.abweichungen_rows()
    lines = []
    for f in rows:
        s = supplier(f["lieferant"])
        kind = {"preis": "Preis", "menge": "Menge", "ohne_bestellnr": "ohne Bestellnummer"}[f["abweichung"]]
        lines.append(f"- {s['short']}, RE {f['lieferant_re_nr']} vom {dd(f['datum'])} ({eur(f['brutto'])} brutto, "
                     f"Beleg {f['sap_beleg']}): {kind} – {MD.detail_de(f)}")
    m1 = send(kv("kv04"), [kv("kv03")], "Eingangsrechnungen November – Abweichungen zu Bestellung/WE", at("2026-11-24", 15, 41),
              "Hallo Jörg,\n\nwie besprochen die Eingangsrechnungen aus dem November, die nicht zu Bestellung oder "
              f"Wareneingang passen. Alle {len(rows)} stehen auf \"in Prüfung\" und sind noch nicht gebucht:\n\n"
              + "\n".join(lines) + "\n\nDie Liste hängt auch als Excel an. Thomas, könntest du bei den Lieferanten nachfragen "
              "bzw. die fehlenden Bestellnummern zuordnen? Bei Brehm und Alu-Profil ist die berechnete Menge höher als "
              "unser Wareneingang.\n\nViele Grüße\nMelanie", cc=[kv("kv05")], atts=[MD.abweichungen_xlsx()])
    m2 = reply(m1, kv("kv05"), at("2026-11-25", 8, 3),
               "Hallo Melanie,\n\ndanke. Ich kläre Brehm, Alu-Profil und die beiden Preisthemen bis Ende der Woche; die zwei "
               "ohne Bestellnummer schaue ich mir heute an. Lass uns das morgen in der Runde mit Jörg kurz durchgehen.\n\n"
               "Gruß\nThomas")
    S.thread([m1, m2], "hecho", "K29", HECHO["K29"]["hecho"], thread="CORREO-K29")


# ---------------------------------------------------------------- K30 confidential contribution margins
def k30(S):
    x = MD.db_xlsx()
    m1 = send(kv("kv02"), [kv("kv01")], "VERTRAULICH – DB je Kunde 1. Halbjahr 2026", at("2026-07-08", 7, 58),
              "Andreas,\n\nfür die GL-Runde heute anbei die Deckungsbeiträge je Kunde für das erste Halbjahr (Umsatz SAP "
              "abzüglich Herstellkosten lt. Kalkulation). Bitte nicht in die Runde verteilen, ich zeige nur die Top 10 am "
              "Bildschirm.\n\nAuffällig: Kornmayer hat im zweiten Quartal stark nachgelassen, und bei Rheintal liegt der DB "
              "über Plan.\n\nSabine", atts=[x], headers={"Sensitivity": "Company-Confidential"})
    m2 = reply(m1, kv("kv01"), at("2026-07-08", 8, 21),
               "Danke. Kornmayer sollten wir eng beobachten – bitte Jörg auf die Zahlungseingänge ansetzen.\n\nA.K.")
    m2.headers = {"Sensitivity": "Company-Confidential"}
    S.thread([m1, m2], "hecho", "K30", HECHO["K30"]["hecho"], conf=True, thread="CORREO-K30")


ALL = [k01, k02, k03, k04_k05_k08, k06, k07, k09, k10, k11, k12_k13, k14, k15, k16, k17, k18_k19, k20, kornmayer, k22,
       k24, k28, k29, k30]
SAMPLE = [k03, k15, k22, kornmayer]


def build(S, sample=False):
    for fn in (SAMPLE if sample else ALL):
        fn(S)
