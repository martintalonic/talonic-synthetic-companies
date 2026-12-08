"""Teams: the customer and topic meetings (hand-written dialogue, figures from the ground truth)."""
from decimal import Decimal

from .base import V, IDX, dec, pd, D, TD, person, contact_of, cust, de, dd, supplier
from .teams import Tx, open_items, mio, teur, pct, short, seg_status, seg_projects, seg_calloff_lines

# customer meetings that get the routine delivery/call-off review after the greeting: id -> (customer, K&V host role)
STATUS = {"MEET-002": "C1", "MEET-006": "C2", "MEET-016": "C3", "MEET-033": "C4", "MEET-040": "C1", "MEET-049": "C4"}


def _c(code, role):
    return contact_of(code, role)["name"]


def _rv(nr):
    return IDX()["contracts"][nr]


# ------------------------------------------------------------------ 2025
def m002(m, d_):  # Brennwald price round, +3.5 %
    T = Tx(m["id"])
    KW, FN, SV = "kv06", "kv07", "kv02"
    ek, se = _c("C1", "einkauf"), _c("C1", "strategisch")
    T.say(FN, f"Guten Morgen Frau Weiß, guten Morgen Herr Klein. Schön, dass es so kurzfristig geklappt hat. Bei uns sind Katrin Wagner und Sabine Vogt dabei.")
    T.say(se, "Morgen zusammen. Wir haben eine Stunde, danach habe ich den nächsten Lieferanten. Also gern direkt zur Sache.")
    T.say(KW, "Gern. Sie haben unser Schreiben vom Dezember bekommen. Wir haben für 2025 eine Anpassung von 4,9 Prozent angekündigt, gültig ab 1. Februar.")
    T.say(se, "Haben wir bekommen. Und ich sage Ihnen gleich: 4,9 Prozent gehen bei uns nicht durch. Unsere Kunden drücken uns jedes Jahr zwei bis drei Prozent runter, die OEMs zahlen keine Inflation.")
    T.say(SV, "Das verstehen wir. Ich will Ihnen aber kurz zeigen, wo wir herkommen. Der Tarifabschluss Metall bringt uns ab April zwei Prozent mehr Lohnkosten, dazu kommen Energie und die Einmalzahlungen. "
              "Bei den Sensorgehäusen ist der Lohnanteil über fünfzig Prozent.")
    T.say(ek, "Die Energiepreise sind doch wieder runtergegangen.")
    T.say(SV, "Gegenüber 2023 ja, gegenüber unseren Preisen von 2022 nicht. Wir haben 2024 keine Erhöhung bei Ihnen gemacht, das wissen Sie.")
    T.say(se, "Das stimmt. Trotzdem. Was wäre denn Ihre Schmerzgrenze?")
    T.say(KW, "Wir haben intern gerechnet. Unter drei Prozent machen wir bei einem Teil der Nummern Verlust, vor allem bei den Edelstahlgehäusen mit den kleinen Losgrößen.")
    T.say(se, "Ich könnte mir 2,5 vorstellen. Und dafür bleibt der Bonus wie er ist.")
    T.say(FN, "Der Bonus ist ja im Rahmenvertrag geregelt, zwei Prozent ab sieben Millionen Umsatz. Den stellen wir nicht in Frage.")
    T.say(SV, "Ich mache einen Vorschlag: 3,5 Prozent ab 1. Februar, auf alle Nummern gleich, keine Ausnahmen. Dafür garantieren wir die Preise bis Ende Januar 2026 und es gibt keinen Materialzuschlag, wie bisher.")
    T.say(se, "3,5. Hm. Uwe, was meinst du?")
    T.say(ek, "Wenn wir die Liefertreue vom letzten Quartal halten, kann ich das intern vertreten. Wir hatten im Oktober zwei Teillieferungen, das hat uns die Linie fast angehalten.")
    T.say(FN, "Das Thema kennen wir, die Ursache war die Zerspanung der Alu-Gehäuse auf der DMG. Wir haben seit November einen zweiten Rüstsatz, das passiert nicht mehr.")
    T.say(se, "Gut. Dann 3,5 Prozent ab 1. Februar 2025. Ich brauche das als Nachtrag zum Rahmenvertrag, mit der neuen Preisliste als Anlage.")
    T.say(KW, "Bekommen Sie bis Ende nächster Woche. Nachtrag Nummer drei.")
    T.say(se, "Und bitte die Preise im Lieferabruf erst ab Februar anpassen, nicht für die Januarabrufe.")
    T.say(FN, "Selbstverständlich. Die Januarlieferungen rechnen wir noch zum alten Preis ab.")
    T.say(ek, "Noch was anderes: Für das Gehäuse A 232 372 71 97 kommt im zweiten Quartal eine Zeichnungsänderung, Index D. Bitte schon mal die Kapazität für Erstmuster einplanen.")
    T.say(FN, "Notiert. Schicken Sie uns die Zeichnung, sobald sie freigegeben ist, dann bekommen Sie ein Angebot für die Änderungskosten.")
    T.say(se, "Machen wir. Danke Ihnen, dann sind wir für dieses Jahr durch. Schönen Tag.")
    T.say(KW, "Danke, Ihnen auch. Tschüss.")
    return dict(title="Preisgespräch Brennwald 2025", org="kv07", hh=(10, 0), T=T,
                external=[f"{se} (Strategischer Einkauf)", f"{ek} (Einkauf)"],
                agenda=["Preisanpassung 2025", "Liefertreue Q4 2024", "Ausblick Zeichnungsänderungen"],
                results=["Preisanpassung +3,5 % auf alle Sachnummern ab 01.02.2025 vereinbart (Forderung K&V war +4,9 %).",
                         "Januarabrufe werden noch zum alten Preis berechnet.",
                         "Jahresbonus bleibt wie im Rahmenvertrag RV-2022-011 geregelt (2 % ab 7 Mio. EUR).",
                         "Kein Materialteuerungszuschlag (wie bisher).",
                         "Dokumentation als Nachtrag 3 zum Rahmenvertrag mit neuer Preisliste."],
                tasks=[("Nachtrag 3 mit Preisliste an Brennwald", "Katrin Wagner", D(2025, 1, 24)),
                       ("Neue Preise ab 01.02.2025 in SAP (Sonderpreise) pflegen", "Florian Neumann", D(2025, 1, 31)),
                       ("Kapazität Erstmuster Index D einplanen", "Florian Neumann", D(2025, 3, 31))],
                notes_name="Gesprächsnotiz Brennwald Preisrunde 2025.docx")


def m006(m, d_):  # Hessler: -4 % on valve bodies for volume
    T = Tx(m["id"])
    FN, KW = "kv07", "kv06"
    se, ek = _c("C2", "strategisch"), _c("C2", "einkauf")
    T.say(FN, f"Hallo Frau Maier, hallo Frau Schmidt. Danke für den Termin. Katrin ist auch dabei.")
    T.say(se, "Hallo. Wir hatten es ja am Telefon schon angedeutet: Wir verlagern die Ventilgehäuse für die neue Pumpenbaureihe. Bisher hat das ein zweiter Lieferant gemacht, ab April wollen wir das bündeln.")
    T.say(KW, "Um welche Mengen reden wir?")
    T.say(se, "Ungefähr fünfzehn Prozent mehr Volumen bei den Ventilgehäusen über das Jahr. Gleiche Sachnummern, gleiche Zeichnungen, nur mehr Stück.")
    T.say(FN, "Das schaffen wir. Die Index G220 hat noch Luft, und die Hermle ist in der Nachtschicht nicht voll.")
    T.say(se, "Aber nicht zu den aktuellen Preisen. Wir hatten die Preise für 2025 eingefroren, das war schon unser Entgegenkommen. Für das Mehrvolumen erwarten wir einen Mengenrabatt.")
    T.say(KW, "Was haben Sie sich vorgestellt?")
    T.say(se, "Sechs Prozent auf alle Ventilgehäuse.")
    T.say(KW, "Sechs Prozent ist nicht darstellbar. Die Ventilgehäuse sind ohnehin schon knapp kalkuliert.")
    T.say(ek, "Der Wettbewerber war bei den Teilen sieben Prozent unter Ihnen.")
    T.say(FN, "Mit welcher Qualität? Sie wissen selbst, warum Sie bündeln wollen.")
    T.say(se, "Okay, okay. Was können Sie anbieten?")
    T.say(KW, "Vier Prozent auf alle Ventilgehäuse, also alle Sachnummern KV-VG bei uns, ab 1. April. Wellen und Bolzen bleiben unverändert. Und wir brauchen dafür eine verbindliche Mengenzusage in den Abrufen.")
    T.say(se, "Vier Prozent ab April, gegen Mengenzusage. Das bekomme ich bei uns durch. Wie dokumentieren wir das?")
    T.say(KW, "Als Nachtrag zum Rahmenvertrag, Nachtrag Nummer zwei. Mit einer Preisliste aller Ventilgehäuse alt und neu als Anlage.")
    T.say(se, "Gut. Ich hätte ihn gern bis Ende der Woche unterschrieben, unser Geschäftsjahr fängt am 1. April an.")
    T.say(FN, "Das kriegen wir hin. Ich schicke Ihnen den Entwurf morgen, Unterschrift dann Freitag.")
    T.say(ek, "Und die Sammelrechnung bleibt monatlich?")
    T.say(FN, "Bleibt monatlich, wie bisher.")
    T.say(se, "Dann sind wir uns einig. Danke Ihnen.")
    T.say(KW, "Danke, schönen Tag noch.")
    return dict(title="Hessler Ventilgehäuse Mengenbündelung", org="kv07", hh=(14, 0), T=T,
                external=[f"{se} (Strategischer Einkauf)", f"{ek} (Einkauf)"],
                agenda=["Mengenbündelung Ventilgehäuse ab April 2025", "Preis", "Dokumentation"],
                results=["Hessler bündelt die Ventilgehäuse bei K&V, ca. +15 % Volumen.",
                         "Preisnachlass −4 % auf alle Ventilgehäuse (KV-VG) ab 01.04.2025 gegen Mengenzusage; Wellen/Bolzen unverändert.",
                         "Dokumentation als Nachtrag 2 zum Rahmenvertrag RV-2023-002 mit Preisliste alt/neu.",
                         "Sammelrechnung bleibt monatlich."],
                tasks=[("Entwurf Nachtrag 2 an Hessler", "Florian Neumann", D(2025, 3, 27)),
                       ("Unterschrift Nachtrag 2", "Katrin Wagner", D(2025, 3, 28))],
                notes_name="2025-03-26 Hessler Mengenbündelung VG - Notiz.docx")


def m011(m, d_):  # Hessler complaint
    T = Tx(m["id"])
    PL, MM, FN = "kv10", "P1224", "kv07"
    rk = [x for x in V.reclamaciones_8d if x["nr"] == "8D-2025-007"][0]
    qm, lo = _c("C2", "qm"), _c("C2", "logistik")
    T.say(qm, "Guten Tag. Ich mache es kurz: Wir haben in der Montage Grat an der Querbohrung gefunden, Ventilgehäuse " + rk["kunden_teilenr"]
              + ". Zwei Ventile sind auf dem Prüfstand undicht gewesen. Wir haben den Bestand gesperrt.")
    T.say(PL, "Danke, Herr Fuchs. Wir haben Ihre Meldung am Montag bekommen und die Reklamation unter 8D-2025-007 angelegt. Marco Meyer betreut das bei uns.")
    T.say(MM, "Wir haben schon die Rückstellmuster aus der Charge KW 19 angeschaut. Der Grat sitzt an der Verschneidung der Querbohrung mit der Hauptbohrung. Das Entgratwerkzeug war verschlissen.")
    T.say(qm, "Wie viele Teile sind betroffen?")
    T.say(MM, f"Die ganze Charge aus KW 19. Laut Lieferschein {rk['lieferschein']} sind das bei Ihnen gut 1.800 Stück, plus Teile, die noch bei uns im Lager waren. Die bei uns haben wir gesperrt.")
    T.say(lo, "Wir brauchen aber Teile. Die Linie läuft nächste Woche mit voller Stückzahl.")
    T.say(FN, "Wir können bis Freitag eine Ersatzmenge liefern, 100 Prozent geprüft mit Endoskop. Die Fertigung ist informiert.")
    T.say(qm, "Gut. Und was ist mit dem gesperrten Bestand bei uns? Nacharbeiten geht nicht, das Gehäuse ist eloxiert.")
    T.say(PL, "Dann bitte nicht nacharbeiten. Wir würden die Teile bei Ihnen verschrotten lassen, mit Verschrottungsnachweis, und die Menge gutschreiben.")
    T.say(qm, "Einverstanden. Den 8D will ich bis D3 in 24 Stunden und D5 innerhalb von zehn Arbeitstagen, wie in der QSV.")
    T.say(PL, "D3 haben Sie morgen. Sofortmaßnahmen sind: Werkzeugwechsel nach festen Standmengen statt nach Sicht, Endoskopprüfung bei jedem Los bis auf Weiteres, und Sperrung aller Bestände aus KW 19.")
    T.say(MM, "Für die Ursachenanalyse machen wir ein Ishikawa mit der Fertigung. Erster Verdacht ist die Standzeit des Entgratwerkzeugs, das wurde bei der letzten Losgrößenänderung nicht angepasst.")
    T.say(qm, "Okay. Und bitte die Abstellmaßnahme in die Prüfanweisung und den Control Plan aufnehmen.")
    T.say(PL, "Selbstverständlich. Die geänderte FMEA bekommen Sie mit dem D7.")
    T.say(FN, "Die Kostenfrage klären wir dann über die Gutschrift, sobald die Verschrottungsmenge feststeht.")
    T.say(qm, "Gut. Dann warte ich auf den D3. Danke.")
    T.say(PL, "Danke Ihnen, Herr Fuchs. Bis morgen.")
    return dict(title="Reklamation Hessler 8D-2025-007", org="kv10", hh=(11, 0), T=T,
                external=[f"{qm} (Qualitätsmanagement)", f"{lo} (Logistik/Disposition)"],
                agenda=["Fehlerbild und betroffene Menge", "Sofortmaßnahmen und Ersatzlieferung", "8D-Termine"],
                results=["Fehlerbild: Grat an Querbohrung, Charge KW 19, Ventilgehäuse " + rk["kunden_teilenr"] + ".",
                         "Bestände bei Hessler und K&V gesperrt; Teile bei Hessler werden verschrottet (Nachweis), Menge wird gutgeschrieben.",
                         "Ersatzlieferung bis Freitag, 100 % mit Endoskop geprüft.",
                         "D3 innerhalb 24 h, D5 innerhalb 10 Arbeitstagen (QSV)."],
                tasks=[("D3 an Hessler", "Marco Meyer", D(2025, 5, 16)), ("Ersatzlieferung 100 % geprüft", "Florian Neumann", D(2025, 5, 16)),
                       ("Ishikawa mit Fertigung, Standzeit Entgratwerkzeug", "Marco Meyer", D(2025, 5, 20)),
                       ("Prüfanweisung / Control Plan / FMEA anpassen", "Dr. Petra Lange", D(2025, 6, 13))],
                notes_name="8D-2025-007 Besprechung Hessler 15.05.2025.docx")


def m016(m, d_):  # Rheintal new framework contract
    T = Tx(m["id"])
    KW, SV, MK = "kv06", "kv02", "kv15"
    ek, se = _c("C3", "einkauf"), _c("C3", "strategisch")
    T.say(KW, "Guten Tag Herr Reutter, guten Tag Frau Hoffmann. Wir haben heute den letzten Entwurf des neuen Rahmenvertrags vor uns. Michael Koch aus der Konstruktion ist wegen der Staffeln dabei.")
    T.say(se, "Guten Tag. Ja, wir sind fast durch. Offen sind eigentlich nur noch zwei Punkte: die Staffelpreise und der Materialzuschlag.")
    T.say(KW, "Fangen wir mit den Staffeln an. Wir schlagen vor: Grundpreis ab 1.000 Stück je Abrufposition, zwischen 500 und 999 Stück plus sechs Prozent, unter 500 Stück plus zwölf Prozent.")
    T.say(MK, "Der Hintergrund ist das Rüsten. Ein Ventilblock braucht bei uns gut drei Stunden Rüstzeit auf der Hermle. Bei 200 Stück ist das ein erheblicher Anteil.")
    T.say(ek, "Das verstehe ich. Unsere Dispo ruft aber zunehmend in kleinen Mengen ab, weil wir Lager abbauen.")
    T.say(KW, "Deshalb die Staffel. Wer kleine Mengen abruft, zahlt das Rüsten mit. Wer große Mengen abruft, bekommt den Grundpreis.")
    T.say(se, "Und der Grundpreis ist minus drei Prozent gegenüber dem alten Vertrag, wie besprochen?")
    T.say(SV, "Ja, minus drei Prozent auf den Grundpreis, ab 1. Juli 2025, Laufzeit zwei Jahre bis 30. Juni 2027.")
    T.say(se, "Gut. Dann der zweite Punkt. Wir wollen keinen Materialteuerungszuschlag. Bei uns im Haus gibt es eine klare Vorgabe: Festpreise über die Laufzeit, keine Zuschläge.")
    T.say(SV, "Das ist für uns ein Risiko. Der Schrottzuschlag beim Stahl schwankt jeden Monat.")
    T.say(se, "Das ist mir klar. Aber dafür bekommen Sie die Staffel und zwei Jahre Laufzeit. Ohne Ausschluss des Zuschlags unterschreibt unser Geschäftsführer nicht.")
    T.say(SV, "Bei den Stahlteilen ist der Materialanteil überschaubar. Katrin, ich denke, das können wir tragen.")
    T.say(KW, "Ja. Dann formulieren wir im Paragraf 6, dass ein Materialteuerungszuschlag ausdrücklich ausgeschlossen ist und die Preise Festpreise für die Laufzeit sind.")
    T.say(se, "Genau so. Bitte ausdrücklich.")
    T.say(MK, "Noch eine Frage zu den Zeichnungsständen: Die Preisliste bezieht sich auf die aktuellen Indizes. Bei Zeichnungsänderungen kalkulieren wir neu?")
    T.say(ek, "Ja, Änderungen bieten Sie neu an. Das steht so im Paragraf 4.")
    T.say(KW, "Dann schicke ich Ihnen die finale Fassung heute Nachmittag. Unterschrift am Freitag?")
    T.say(se, "Freitag passt. Danke.")
    return dict(title="Rheintal Rahmenvertrag 2025–2027", org="kv06", hh=(10, 30), T=T,
                external=[f"{se} (Strategischer Einkauf)", f"{ek} (Einkauf)"],
                agenda=["Staffelpreise", "Grundpreise", "Materialteuerungszuschlag", "Zeichnungsänderungen", "Unterschrift"],
                results=["Staffelpreise je Abrufposition: < 500 Stk +12 %, 500–999 Stk +6 %, ab 1.000 Stk Grundpreis.",
                         "Grundpreise −3 % gegenüber dem Vorvertrag; Laufzeit 01.07.2025 – 30.06.2027.",
                         "Materialteuerungszuschlag ausdrücklich ausgeschlossen (§ 6), Festpreise über die Laufzeit.",
                         "Zeichnungsänderungen werden neu angeboten (§ 4)."],
                tasks=[("Finale Fassung RV-2025-007 an Rheintal", "Katrin Wagner", D(2025, 6, 18)),
                       ("Unterschrift", "Sabine Vogt", D(2025, 6, 20)),
                       ("Neue Preise und Staffeln ab 01.07.2025 in SAP", "Katrin Wagner", D(2025, 6, 30))],
                notes_name="Notiz Verhandlung Rheintal RV 18.06.2025.docx")


def m018(m, d_):  # Brno kick-off, English
    T = Tx(m["id"], lang="en")
    FN, MK = "kv07", "kv15"
    se, ek, qm = _c("C10", "strategisch"), _c("C10", "einkauf"), _c("C10", "qm")
    T.say(FN, f"Good morning everyone, can you hear me? Great. Welcome to the kick-off. On our side it's me, Florian Neumann, key account, and Michael Koch, head of engineering.")
    T.say(se, f"Good morning, Florian. Yes, loud and clear. With me are {ek} from purchasing and {qm} from quality.")
    T.say(FN, "Perfect. The framework agreement is signed, it starts on the first of July. Today I'd like to go through three things: how the call-offs work, the first article inspection, and logistics.")
    T.say(se, "Sounds good.")
    T.say(FN, "Call-offs first. We need a monthly schedule as an Excel file, by the twentieth of the previous month at the latest. The first month is firm, the next two months are forecast.")
    T.say(ek, "We can send it from our ERP. Is our part number enough, or do you need yours?")
    T.say(FN, "Your part number with the drawing revision is enough. We map it to our item numbers. If the revision changes, please tell us before you call off.")
    T.say(ek, "Understood. The first call-off for July will come next week.")
    T.say(MK, "On the first article inspection: for the sensor housings and the shafts we will send initial samples with a full dimensional report, material certificates 3.1 and the PPAP documents, level 3.")
    T.say(qm, "We usually work with VDA 2. Is that possible?")
    T.say(MK, "Yes, we can do VDA 2 as well, we do it for our German customers anyway. Five parts per cavity, sorry, per machine, measured on our Zeiss.")
    T.say(qm, "Five parts is fine. And we need the cleanliness analysis for the shafts, residual dirt according to VDA 19.")
    T.say(MK, "Noted. We will add that to the first article report.")
    T.say(FN, "Logistics: we ship with our forwarder Spedition Ammertal, delivery FCA Reutlingen, as in the agreement. Packaging in KLT boxes, standard size, as you asked.")
    T.say(ek, "Okay. Invoices please in English and by e-mail to our accounts payable.")
    T.say(FN, "Of course. Supply within the EU, so no German VAT, your VAT number will be on every invoice.")
    T.say(qm, "One more point on quality: we need your IATF certificate and the signed quality agreement before the first delivery.")
    T.say(MK, "The certificate I can send today. The quality agreement is with our quality manager, Dr. Lange, she will send it to you this week.")
    T.say(qm, "And the 8D process: we expect a first response within twenty-four hours and the full report within ten working days.")
    T.say(FN, "That's the same as with our German customers, no problem.")
    T.say(ek, "About the labels: we need our part number as a barcode on every box. Code 128, with the quantity.")
    T.say(FN, "We use VDA 4902 labels, they have the customer part number and the quantity as barcodes. I'll send you a sample label.")
    T.say(ek, "Okay, if our goods receipt can scan it, that's fine. Please send the sample to me and to our warehouse.")
    T.say(MK, "Michael, one technical question: for the shaft with the gear, drawing revision B, the tolerance on the bearing seat is h5. We grind that, but we need to know which surface roughness you really need. The drawing says Rz 2.")
    T.say(qm, "Rz 2 is correct, it's a sealing surface. Can you measure that?")
    T.say(MK, "Yes, we have a profilometer in the measuring room. We will include it in the first article report.")
    T.say(se, "Good. And contacts: for call-offs Michael, for quality Nadine, for anything commercial me.")
    T.say(FN, "On our side: for orders and call-offs our sales back office, I'll send you the shared address, for technical questions Michael, and for everything else me.")
    T.say(se, "Good. Payment terms are thirty days, as agreed.")
    T.say(FN, "Correct. Anything else from your side?")
    T.say(se, "No, that's it. We're looking forward to working with you.")
    T.say(FN, "Same here. I'll send the minutes today. Thanks and have a good day.")
    ext = [f"{se} (Strategic Purchasing)", f"{ek} (Purchasing)", f"{qm} (Quality)"]
    return dict(title="Kick-off Brno Precision Assemblies", org="kv07", hh=(9, 30), T=T, lang="en", external=ext,
                agenda=["Monthly call-off schedules", "First article inspection", "Logistics and invoicing"],
                results=["Monthly call-off as Excel by the 20th of the previous month: month 1 firm, months 2–3 forecast.",
                         "IATF certificate and quality agreement before the first delivery; 8D: 24 h first response, report within 10 working days.",
                         "VDA 4902 labels; sample label to purchasing and warehouse. Shaft rev. B: bearing seat h5, Rz 2 measured in the first article report.",
                         "Customer part number with drawing revision is enough; revision changes announced before the call-off.",
                         "First article inspection per VDA 2 (5 parts), 3.1 certificates, cleanliness analysis VDA 19 for shafts.",
                         "Delivery FCA Reutlingen via Spedition Ammertal, KLT packaging.",
                         "Invoices in English by e-mail; intra-EU supply, customer VAT ID on every invoice; 30 days net."],
                tasks=[("First call-off for July", ek.split(" (")[0], D(2025, 7, 1)),
                       ("Initial samples with VDA 2 report", "Michael Koch", D(2025, 7, 18)),
                       ("Send minutes", "Florian Neumann", D(2025, 6, 24))],
                notes_name="Kick-off Brno Precision - minutes 24.06.2025.docx",
                doc_title="Minutes: Kick-off Brno Precision Assemblies s.r.o.")


def m026(m, d_):  # SAP master data Hessler
    T = Tx(m["id"])
    FN, TH = "kv07", "P1206"
    T.say(FN, "Hi Thomas, hast du kurz Zeit? Es geht um die Sonderpreise von Hessler.")
    T.say(TH, "Klar. Was ist los?")
    T.say(FN, "Ich habe am Freitag für den Termin mit Hessler die Preise aus SAP gezogen und die stimmen nicht mit dem Nachtrag 2 überein. Bei den Ventilgehäusen stehen noch die alten Preise drin.")
    T.say(TH, "Nachtrag 2, ist das der vom Frühjahr? Den habe ich nie bekommen. Bei mir kommt nur an, was über das Formular Stammdatenänderung läuft.")
    T.say(FN, "Ja, der ist von Ende März. Ich habe ihn damals an Katrin und Sabine geschickt. Das Formular hat offenbar keiner ausgefüllt.")
    T.say(TH, "Okay. Schick mir den Nachtrag mit der Preisliste, dann pflege ich die Sonderpreise. Welche Nummern?")
    T.say(FN, "Alle Ventilgehäuse von Hessler, alles mit KV-VG. Minus vier Prozent. Wellen und Bolzen bleiben.")
    nvg = len({x["artikel"] for x in V.precios if x["kunde"] == "C2" and x["artikel"].startswith("KV-VG") and x["quelle"].startswith("SAP")})
    T.say(TH, f"Ich teile mal den Bildschirm. Das ist die Sonderpreisliste für K13550. Ich sehe {nvg} Positionen mit KV-VG.")
    T.say(FN, "Das passt.")
    T.say(TH, "Ich lege eine neue Periode an. Gültig ab wann?")
    T.say(FN, "Ab heute. Fünfzehnter September.")
    T.say(TH, "Ab 15.09. Die Preise rechne ich mit minus vier Prozent auf die bisherigen und runde auf vier Stellen, wie immer.")
    T.say(FN, "Genau so.")
    T.say(TH, "So. Erledigt. Der nächste Auftrag aus dem Abruf zieht die neuen Preise. Die Sammelrechnung für September nimmt dann je Lieferschein den Preis, der am Lieferdatum gilt.")
    T.say(FN, "Danke dir. Den Rest kläre ich mit Katrin.")
    T.say(TH, "Und bitte in Zukunft das Formular. Sonst weiß ich von nichts.")
    T.say(FN, "Ja, mach ich. Danke.")
    return dict(title="Abstimmung Sonderpreise Hessler", org="kv07", hh=(8, 15), T=T,
                agenda=["Sonderpreise Hessler (K13550) gemäß Nachtrag 2"],
                results=[f"Sonderpreise Ventilgehäuse (KV-VG, {nvg} Positionen) Hessler in SAP auf −4 % umgestellt, gültig ab 15.09.2025.",
                         "Wellen/Bolzen unverändert.",
                         "Stammdatenänderungen künftig immer über das Formular Stammdatenänderung an die ERP-Administration."],
                tasks=[("Nachtrag 2 mit Preisliste an ERP-Administration", "Florian Neumann", D(2025, 9, 15)),
                       ("Abstimmung mit Vertriebsleitung", "Florian Neumann", D(2025, 9, 19))],
                notes_name="Notiz Stammdaten Hessler Sonderpreise.docx", author="kv07")


def m033(m, d_):  # Vellmar steel surcharge
    T = Tx(m["id"])
    EJ, KW = "P1226", "kv06"
    ek = _c("C4", "einkauf")
    mt = {r["monat"]: r for r in V.mtz_tarifas}
    old, new = dec(mt["2025-10"]["mtz_kunde_edelstahl"]), dec(mt["2025-11"]["mtz_kunde_edelstahl"])
    lz_o, lz_n = dec(mt["2025-10"]["legierungszuschlag_14305_lieferant"]), dec(mt["2025-11"]["legierungszuschlag_14305_lieferant"])
    T.say(EJ, f"Hallo Herr Müller. Danke für die Zeit. Wir hatten Ihnen am Montag geschrieben, es geht um den Materialteuerungszuschlag für Edelstahl ab November.")
    T.say(ek, "Ja, ich habe das Schreiben. Ehrlich gesagt war ich überrascht, wie hoch der Sprung ist.")
    T.say(KW, f"Wir auch. Unser Lieferant Edelstahl Brehm hat den Legierungszuschlag für 1.4305 von {de(lz_o)} auf {de(lz_n)} Euro pro Kilo angehoben. Das ist die Tagesnotierung, da haben wir keinen Einfluss.")
    T.say(EJ, f"Nach Paragraf 7 im Rahmenvertrag geben wir die Differenz über der Basis von 1,20 Euro pro Kilo weiter. Für Sie bedeutet das im November {de(new, 4)} Euro pro Kilo Einsatzgewicht statt {de(old, 4)} im Oktober.")
    T.say(ek, "Das steht so im Vertrag, das ist mir klar. Wie wird das berechnet, auf das Fertiggewicht?")
    T.say(EJ, "Auf das Fertigteilgewicht laut Artikelstamm, als eigene Zeile auf der Rechnung, wie bisher. Das ist transparent.")
    T.say(ek, "Okay. Ich hätte gern eine Übersicht, wie sich der Zuschlag die nächsten Monate entwickelt.")
    T.say(KW, "Wir schicken Ihnen jeden Monat die Tabelle mit den Notierungen. Wenn der Legierungszuschlag wieder fällt, fällt auch unser Zuschlag. Das geht in beide Richtungen.")
    T.say(ek, "Gut. Dann akzeptieren wir das. Bitte die Tabelle auch an unsere Kreditorenbuchhaltung, die fragen sonst bei jeder Rechnung.")
    T.say(EJ, "Mache ich. Danke Ihnen.")
    return dict(title="Vellmar Materialteuerungszuschlag", org="P1226", hh=(13, 30), T=T, external=[f"{ek} (Einkauf)"],
                agenda=["Erhöhung Legierungszuschlag Edelstahl ab November 2025", "Weitergabe nach § 7 Rahmenvertrag"],
                results=[f"Legierungszuschlag 1.4305 (Brehm) steigt von {de(lz_o)} auf {de(lz_n)} €/kg.",
                         f"MTZ Edelstahl an Vellmar November 2025: {de(new, 4)} €/kg (Oktober {de(old, 4)} €/kg), Basis 1,20 €/kg nach § 7 RV-2024-003.",
                         "Berechnung auf Fertigteilgewicht, eigene Rechnungszeile; Vellmar akzeptiert.",
                         "Monatliche MTZ-Tabelle an Einkauf und Kreditorenbuchhaltung Vellmar."],
                tasks=[("MTZ-Tabelle monatlich an Vellmar", "Elena Jung", D(2025, 12, 5))],
                notes_name="Vellmar MTZ Edelstahl Nov 2025.docx")


def m040(m, d_):  # Brennwald annual meeting 2026
    T = Tx(m["id"])
    KW, FN = "kv06", "kv07"
    se, ek = _c("C1", "strategisch"), _c("C1", "einkauf")
    gu = [f for f in V.facturas_venta if f["kunde"] == "C1" and f["grund"] == "Jahresbonus 2025"][0]
    rev = sum(dec(f["netto"]) * (1 if f["art"] == "RE" else -1) for f in V.facturas_venta if f["kunde"] == "C1" and f["datum"][:4] == "2025")
    T.say(FN, "Hallo Frau Weiß, hallo Herr Klein, frohes Neues noch, auch wenn es schon spät ist.")
    T.say(se, "Danke, Ihnen auch. Wir haben zwei Themen: den Bonus für 2025 und Ihre Preisanpassung.")
    T.say(KW, f"Fangen wir mit dem Bonus an, das ist das Angenehme. Ihr Umsatz 2025 bei uns war {mio(rev)} netto, damit liegen Sie über der Schwelle von sieben Millionen. Der Bonus von zwei Prozent sind {de(dec(gu['netto']))} Euro.")
    T.say(ek, "Das deckt sich mit unserer Rechnung. Wie kommt das Geld zu uns?")
    T.say(FN, "Als Gutschrift im Februar, Sie können sie mit der nächsten Zahlung verrechnen.")
    T.say(se, "Passt. Dann die Preise. Sie wollen zwei Prozent?")
    T.say(KW, "Zwei Prozent ab 1. Februar 2026. Das ist weniger als der Tarifabschluss, und wir haben letztes Jahr die Lieferzeit stabil gehalten.")
    T.say(se, "Die Liefertreue war gut, das gebe ich zu. Zwei Prozent kann ich mittragen. Aber kein Materialzuschlag, auch 2026 nicht.")
    T.say(KW, "Bleibt wie im Rahmenvertrag, kein Zuschlag.")
    T.say(se, "Dann machen wir es wie letztes Jahr: Nachtrag mit Preisliste, und den Bonus bitte im Nachtrag bestätigen.")
    T.say(FN, "Nachtrag 4 kommt diese Woche. Danke Ihnen.")
    return dict(title="Jahresgespräch Brennwald 2026", org="kv06", hh=(10, 0), T=T,
                external=[f"{se} (Strategischer Einkauf)", f"{ek} (Einkauf)"],
                agenda=["Jahresbonus 2025", "Preisanpassung 2026", "Nachtrag 4"],
                results=[f"Umsatz Brennwald 2025: {de(rev)} € netto; Jahresbonus 2 % = {de(dec(gu['netto']))} € als Gutschrift im Februar 2026.",
                         "Preisanpassung +2,0 % ab 01.02.2026; weiterhin kein Materialteuerungszuschlag.",
                         "Nachtrag 4 mit Preisliste und Bestätigung Bonus 2025."],
                tasks=[("Nachtrag 4 an Brennwald", "Katrin Wagner", D(2026, 1, 23)),
                       ("Bonusgutschrift 2025 veranlassen", "Florian Neumann", D(2026, 2, 13)),
                       ("Neue Preise ab 01.02.2026 in SAP", "Florian Neumann", D(2026, 1, 30))],
                notes_name="Brennwald Jahresgespraech 2026.docx")


def m049(m, d_):  # Vellmar certificate gap
    T = Tx(m["id"])
    PL, EJ = "kv10", "P1226"
    qm, ek = _c("C4", "qm"), _c("C4", "einkauf")
    T.say(qm, "Guten Morgen. Danke, dass Sie so schnell einen Termin gefunden haben. Wir haben bei der Lieferantenbewertung gesehen, dass Ihr ISO-13485-Zertifikat am 14. März abgelaufen ist.")
    T.say(PL, "Guten Morgen Frau Kächele. Das ist richtig, und ich hätte Ihnen das früher melden müssen, das nehme ich auf mich. Das Rezertifizierungsaudit war ursprünglich für Anfang März geplant, der Auditor ist ausgefallen.")
    T.say(qm, "Wann ist der neue Termin?")
    T.say(PL, "Am 22. April. Die Zertifizierungsstelle hat uns das schriftlich bestätigt, das schicke ich Ihnen heute noch.")
    T.say(qm, "Das sind dann gut fünf Wochen ohne gültiges Zertifikat. Unsere QSV verlangt ein gültiges Zertifikat.")
    T.say(EJ, "Wir wollen natürlich weiter liefern. Die Abrufe für März und April sind eingeplant.")
    T.say(ek, "Unsere Produktion braucht die Teile. Einen anderen Lieferanten qualifizieren wir in fünf Wochen ohnehin nicht.")
    T.say(qm, "Das Managementsystem ist ja nicht über Nacht schlechter geworden. Was ich brauche: die Bestätigung des Audittermins, den letzten Überwachungsbericht und eine Erklärung, dass sich an den Prozessen nichts geändert hat.")
    T.say(PL, "Bekommen Sie bis morgen. Und sobald das neue Zertifikat da ist, schicke ich es Ihnen sofort.")
    T.say(qm, "Gut. Ich halte das in unserer Lieferantenakte fest.")
    T.say(EJ, "Danke für das Verständnis.")
    return dict(title="Vellmar ISO 13485 Zertifikat", org="kv10", hh=(9, 0), T=T,
                external=[f"{qm} (Qualitätsmanagement)", f"{ek} (Einkauf)"],
                agenda=["Ablauf ISO-13485-Zertifikat MP-0731-2023 am 14.03.2026", "Rezertifizierung", "Weitere Lieferungen"],
                results=["Zertifikat MP-0731-2023 seit 14.03.2026 abgelaufen; Rezertifizierungsaudit am 22.04.2026.",
                         "Vellmar ruft weiter ab; K&V liefert weiter.",
                         "K&V sendet Bestätigung Audittermin, letzten Überwachungsbericht und Erklärung zu unveränderten Prozessen.",
                         "Neues Zertifikat wird sofort nach Erhalt an Vellmar gesendet."],
                tasks=[("Unterlagen an Vellmar (Audittermin, Überwachungsbericht, Erklärung)", "Dr. Petra Lange", D(2026, 3, 28)),
                       ("Neues ISO-13485-Zertifikat an Vellmar", "Dr. Petra Lange", D(2026, 4, 24))],
                notes_name="Vellmar ISO 13485 Telko 27.03.2026.docx")


# ------------------------------------------------------------------ 2026
def m065(m, d_):  # Kornmayer credit risk
    T = Tx(m["id"])
    SV, JH, KW = "kv02", "kv03", "kv06"
    op = {b: v for b, v in open_items(d_).items() if v[0] == "C6"}
    tot = sum(v[1] for v in op.values())
    over = sum(v[1] for v in op.values() if v[2] < d_)
    T.say(SV, "Danke, dass ihr beide da seid. Kornmayer. Jörg, wie ist der Stand?")
    T.say(JH, f"Offen sind heute {len(op)} Rechnungen über zusammen {de(tot)} Euro brutto. Davon sind {de(over)} Euro schon fällig. Die letzte Zahlung kam am 11. August.")
    T.say(SV, "Lies mal die Rechnungen einzeln vor, ich will sehen, wie alt das ist.")
    for b_, (k_, rest, due) in sorted(op.items()):
        f = IDX()["fv"][b_]
        T.say(JH, f"Rechnung {b_} vom {dd(f['datum'])}, {de(rest)} Euro, fällig {dd(due)}.")
    T.say(JH, "Die erste Mahnung ging am 2. September raus, die zweite am 24. Keine Reaktion außer einem Anruf, ob wir einer Ratenzahlung zustimmen würden. Ohne konkreten Vorschlag.")
    T.say(KW, "Ich habe mit deren Einkauf telefoniert. Die sagen, das sei ein vorübergehender Engpass, ihr Großkunde zahle verspätet.")
    T.say(SV, "Das sagen alle. Wir liefern aber weiter, jede Woche kommen neue Lieferscheine dazu.")
    T.say(JH, "Die Warenkreditversicherung hat das Limit noch nicht gekürzt, aber ich würde sie informieren.")
    T.say(SV, "Mach das bitte. Und wir bereiten eine Liefersperre vor. Katrin, ich will, dass die Fertigung vorgewarnt ist, aber noch nichts sagen.")
    T.say(KW, "Ich sag Stefan Bescheid. Die Teile, die gerade in der Fertigung sind, lassen wir laufen?")
    T.say(SV, "Fertigen ja, das Material ist ja da. Ausliefern entscheiden wir in der GL am 8. Oktober.")
    T.say(JH, "Ich brauche dann noch eine Freigabe für den Eigentumsvorbehalt, falls wir Ware zurückholen müssen.")
    T.say(SV, "Klär das mit der Kanzlei. Danke euch.")
    return dict(title="Kreditrisiko Kornmayer", org="kv02", hh=(15, 0), T=T,
                agenda=["Offene Posten Kornmayer", "Mahnstand", "Liefersperre"],
                results=[f"Offene Posten Kornmayer: {len(op)} Rechnungen, {de(tot)} € brutto, davon fällig {de(over)} €.",
                         "Letzte Zahlung 11.08.2026; Mahnungen am 02.09. und 24.09.; kein konkreter Ratenvorschlag.",
                         "Liefersperre wird vorbereitet, Entscheidung in der GL-Runde am 08.10.2026.",
                         "Warenkreditversicherung wird informiert."],
                tasks=[("Warenkreditversicherung informieren", "Jörg Hofmann", D(2026, 9, 23)),
                       ("Fertigung vorwarnen (Liefersperre)", "Katrin Wagner", D(2026, 9, 22)),
                       ("Eigentumsvorbehalt mit Kanzlei klären", "Jörg Hofmann", D(2026, 10, 2))],
                notes_name="2026-09-21 Kornmayer Kreditrisiko.docx")


def m069(m, d_):  # Kornmayer insolvency, confidential
    T = Tx(m["id"])
    AK, SV, JH = "kv01", "kv02", "kv03"
    op = {b: v for b, v in open_items(d_).items() if v[0] == "C6"}
    tot = sum(v[1] for v in op.values())
    net = (tot / Decimal("1.19")).quantize(Decimal("0.01"))
    T.say(AK, "Kornmayer hat Insolvenz beantragt. Jörg, erzähl.")
    T.say(JH, "Der vorläufige Insolvenzverwalter hat gestern angerufen und heute geschrieben. Antrag vom 12. Oktober, Amtsgericht Heilbronn. Wir sollen unsere Forderungen sammeln, die Anmeldung kommt nach Eröffnung.")
    T.say(JH, f"Offen sind {len(op)} Rechnungen, die älteste vom 6. Juli, zusammen {de(tot)} Euro brutto. Netto sind das {de(net)} Euro.")
    for b_, (k_, rest, due) in sorted(op.items()):
        f = IDX()["fv"][b_]
        T.say(JH, f"{b_} vom {dd(f['datum'])} über {de(rest)} Euro.")
    T.say(SV, "Die Umsatzsteuer holen wir uns zurück, sobald die Forderung uneinbringlich ist. Das eigentliche Risiko ist der Nettobetrag.")
    T.say(AK, "Und wie viel davon sehen wir wieder?")
    T.say(SV, "Erfahrungsgemäß bei solchen Verfahren zwischen null und zehn Prozent. Ich würde zum Quartal eine Einzelwertberichtigung von neunzig Prozent auf den Nettobetrag buchen.")
    T.say(AK, "Das geht voll auf das Ergebnis.")
    T.say(SV, "Ja. Das Jahr bleibt trotzdem positiv, aber das müssen wir bei der Bank erklären.")
    T.say(JH, "Wir haben noch fertige Teile für Kornmayer bei uns, die wegen der Liefersperre nicht raus sind. Die gehören uns, die können wir nur nicht verkaufen, das sind Zeichnungsteile.")
    T.say(AK, "Frag beim Insolvenzverwalter, ob er den Betrieb fortführt und die Teile gegen Vorkasse abnimmt. Sonst Verschrottung.")
    T.say(AK, "Und das bleibt bitte hier im Raum, bis der Verwalter das offiziell macht. Keine Rundmail.")
    T.say(SV, "Klar.")
    return dict(title="Insolvenz Kornmayer", org="kv01", hh=(16, 30), T=T, conf=True,
                agenda=["Insolvenzantrag Kornmayer vom 12.10.2026", "Offene Forderungen", "Wertberichtigung", "Bestand fertige Teile"],
                results=[f"Offene Forderungen Kornmayer: {len(op)} Rechnungen seit 06.07.2026, {de(tot)} € brutto ({de(net)} € netto).",
                         "Forderungsanmeldung beim Insolvenzverwalter nach Verfahrenseröffnung.",
                         "Einzelwertberichtigung 90 % auf den Nettobetrag zum Quartalsende (Vorschlag Sabine Vogt).",
                         "Fertige Teile im Versandlager: Abnahme gegen Vorkasse beim Insolvenzverwalter anfragen."],
                tasks=[("Forderungsaufstellung für Insolvenzverwalter", "Jörg Hofmann", D(2026, 10, 30)),
                       ("EWB zum 31.12. vorbereiten", "Sabine Vogt", D(2026, 12, 31)),
                       ("Anfrage Abnahme Fertigteile beim Insolvenzverwalter", "Jörg Hofmann", D(2026, 10, 21))],
                notes_name="2026-10-14 Kornmayer Insolvenz VERTRAULICH.docx", author="kv02")


def m072(m, d_):  # November invoice check
    T = Tx(m["id"])
    JH, MS, TB = "kv03", "kv04", "kv05"
    rows = [f for f in V.facturas_compra if f["datum"] >= "2026-11-01" and f["abweichung"] in ("menge", "preis", "ohne_bestellnr")
            and f["eingang"] <= d_.isoformat() and f["status"] == "in Prüfung"]
    T.say(JH, "Melanie, du hattest gestern die Liste geschickt. Geh sie mit uns durch, Thomas muss bei ein paar Sachen entscheiden.")
    T.say(MS, f"Ja. Im November habe ich bisher {len(rows)} Rechnungen, die nicht zur Bestellung oder zum Wareneingang passen. Die liegen alle in Prüfung, gebucht ist noch nichts.")
    tasks = []
    for f in rows:
        s = supplier(f["lieferant"])
        if f["abweichung"] == "menge":
            T.say(MS, f"{s['short']}, Rechnung {f['lieferant_re_nr']}: Menge stimmt nicht. {f['abweichung_detail'].replace('.', ',')}.")
            T.say(TB, "Da haben die mehr berechnet, als wir angenommen haben. Ich rufe an und lasse mir eine Gutschrift über die Differenz geben.")
            tasks.append((f"{s['short']} {f['lieferant_re_nr']}: Gutschrift über Mengendifferenz anfordern", "Thomas Becker", d_ + TD(days=3)))
        elif f["abweichung"] == "preis":
            T.say(MS, f"{s['short']}, Rechnung {f['lieferant_re_nr']}: anderer Preis als in der Bestellung. {f['abweichung_detail'].replace('.', ',')}.")
            T.say(TB, "Eine Preiserhöhung haben die nicht angekündigt. Bestellpreis gilt. Ich schreibe die an.")
            tasks.append((f"{s['short']} {f['lieferant_re_nr']}: Preis klären (Bestellpreis gilt)", "Thomas Becker", d_ + TD(days=3)))
        else:
            T.say(MS, f"{s['short']}, Rechnung {f['lieferant_re_nr']}: keine Bestellnummer drauf. Ich finde die Bestellung nur über den Lieferschein.")
            T.say(TB, "Das ist ein Dauerthema bei denen. Ich gebe dir die Bestellnummer, und ich schreibe dem Außendienst noch mal.")
            tasks.append((f"{s['short']} {f['lieferant_re_nr']}: Bestellnummer nachreichen", "Thomas Becker", d_ + TD(days=2)))
        T.ack(JH)
    T.say(JH, "Gut. Wichtig: Nichts davon geht in den Zahllauf, bevor es geklärt ist. Auch wenn das Skonto verfällt.")
    T.say(MS, "Bei Brehm verfällt das Skonto am Freitag. Das sind ein paar hundert Euro.")
    T.say(JH, "Dann ist das so. Lieber Skonto verlieren als zu viel zahlen.")
    tasks.append(("Abweichende Rechnungen aus dem Zahllauf nehmen", "Melanie Schröder", d_ + TD(days=1)))
    return dict(title="Rechnungsprüfung November", org="kv03", hh=(10, 0), T=T,
                agenda=["Eingangsrechnungen November mit Abweichungen zu Bestellung oder Wareneingang"],
                results=[f"{len(rows)} Eingangsrechnungen November mit Abweichung, alle in Prüfung:"] +
                        [f"{supplier(f['lieferant'])['short']} {f['lieferant_re_nr']} vom {dd(f['datum'])}: {f['abweichung_detail']}" for f in rows] +
                        ["Keine Zahlung vor Klärung, auch bei Skontoverlust."],
                tasks=tasks, notes_name="Rechnungspruefung 11-2026.docx")


BUILD = {"MEET-002": m002, "MEET-006": m006, "MEET-011": m011, "MEET-016": m016, "MEET-018": m018, "MEET-026": m026,
         "MEET-033": m033, "MEET-040": m040, "MEET-049": m049, "MEET-065": m065, "MEET-069": m069, "MEET-072": m072}


def build(m, d_):
    spec = BUILD[m["id"]](m, d_)
    return expand(m, d_, spec)


# ================================================================== long-form deep dives (truth-driven)
from collections import defaultdict  # noqa: E402

from .teams import (opening, wrap, _pieces, calloff_total, MONTHS_DE, comun, sup_name, seg_calloff_lines,  # noqa: E402
                    seg_projects)
from . import teams_pool as TP  # noqa: E402

Q4 = Decimal("0.0001")


def price_at(kunde, artikel, day, src="Vertrag"):
    rows = sorted((x for x in V.precios if x["kunde"] == kunde and x["artikel"] == artikel and x["quelle"].startswith(src)),
                  key=lambda x: x["gueltig_ab"])
    cur = None
    for x in rows:
        if x["gueltig_ab"] <= day.isoformat():
            cur = x
    return dec(cur["grundpreis"]) if cur else None


def items_of(kunde, fam=None, src="Vertrag"):
    X = IDX()
    arts = sorted({x["artikel"] for x in V.precios if x["kunde"] == kunde and x["quelle"].startswith(src)})
    out_ = [X["art"][a] for a in arts if a in X["art"] and (fam is None or X["art"][a]["familie"] == fam)]
    return out_


def p4(x):
    return de(x, 4) if x != x.quantize(Decimal("0.01")) else de(x, 2)


def seg_pricelist(T, code, d_old, d_new, host, guest, fam=None, n=28, intro="", scale=False):
    """Read the price list annex line by line, as people do when they check an amendment together."""
    its = items_of(code, fam)[:n]
    if not its:
        return []
    T.say(host, intro or "Ich würde die Preisliste der Anlage einmal mit Ihnen durchgehen, damit wir beide dieselben Zahlen haben. Ich lese Ihre Sachnummer, den bisherigen und den neuen Preis.")
    T.say(guest, T.r.choice(["Gern, ich habe die Liste offen.", "Ja, machen wir. Ich vergleiche mit unserem System.", "Okay, schießen Sie los."]))
    for i, a in enumerate(its):
        old, new = price_at(code, a["artikel"], d_old), price_at(code, a["artikel"], d_new)
        if old is None or new is None:
            continue
        line = f"{a['kunden_teilenr']}, {a['bezeichnung']}, bisher {p4(old)}, neu {p4(new)}."
        if scale:
            line = (f"{a['kunden_teilenr']}, {a['bezeichnung']}: Grundpreis ab tausend Stück {p4(new)}, "
                    f"fünfhundert bis neunhundertneunundneunzig {p4((new * Decimal('1.06')).quantize(Q4))}, "
                    f"unter fünfhundert {p4((new * Decimal('1.12')).quantize(Q4))}.")
        T.say(host, line)
        k = T.r.random()
        if k < 0.12:
            T.say(guest, T.r.choice(["Moment, die Nummer finde ich nicht. Ah doch, Index neu. Passt.", "Bei uns steht noch der alte Index, das korrigiere ich.",
                                     "Das ist das Teil, das wir nur noch als Ersatzteil abrufen."]))
        elif k < 0.4:
            T.ack(guest)
        if i == 12:
            T.say(guest, T.r.choice(["Sorry, kurze Unterbrechung, mein Telefon. So, weiter.", "Können Sie kurz langsamer machen? Ich hänge hinterher.",
                                     "Ich muss kurz scrollen. Okay."]))
    T.say(guest, T.r.choice(["Gut, das deckt sich alles. Danke.", "Passt, keine Abweichung zu unserer Liste.",
                             "Bis auf den Index bei einer Nummer passt alles."]))
    return [f"Preisliste (Anlage) positionsweise abgestimmt: {len(its)} Sachnummern."]


def seg_deliveries_list(T, code, d_, host, guest, n=16, en=False):
    a = d_ - TD(days=91)
    dl = sorted((e for e in V.entregas if e["kunde"] == code and a.isoformat() <= e["datum"] < d_.isoformat()), key=lambda e: e["datum"])
    if not dl:
        return []
    T.say(host, "Here are the deliveries of the last weeks:" if en else "Die Lieferungen der letzten drei Monate einzeln, falls Sie abgleichen wollen:")
    for e in dl[-n:]:
        T.say(host, f"{dd(e['datum'])}, Lieferschein {e['lieferschein']}, {de(_pieces(e['lieferschein']), 0)} Teile.")
        if T.r.random() < 0.25:
            T.ack(guest)
    T.say(guest, "Matches our goods receipt." if en else T.r.choice(["Stimmt mit unserem Wareneingang überein.", "Ja, alles gebucht bei uns.",
                                                                   "Einen Lieferschein finde ich nicht, das prüfe ich intern."]))
    return []


def seg_lot_trace(T, d_):
    """MEET-011: which deliveries carried the complained part."""
    X = IDX()
    rk = [x for x in V.reclamaciones_8d if x["nr"] == "8D-2025-007"][0]
    rows = []
    for e in V.entregas:
        if e["kunde"] == "C2" and (d_ - TD(days=50)).isoformat() <= e["datum"] <= d_.isoformat():
            for l in X["enl"][e["lieferschein"]]:
                if l["artikel"] == rk["artikel"]:
                    rows.append((e["datum"], e["lieferschein"], int(Decimal(l["menge"]))))
    T.say("P1224", f"Ich habe die Lieferungen des Teils {rk['kunden_teilenr']} der letzten sieben Wochen rausgesucht.")
    for ds, ls, q in sorted(rows):
        T.say("P1224", f"Lieferschein {ls} vom {dd(ds)}, {de(q, 0)} Stück.")
        T.ack(contact_of("C2", "qm")["name"])
    T.say("P1224", f"Betroffen ist nach unserer Rückverfolgung nur die Charge aus KW 19, also Lieferschein {rk['lieferschein']}. Die früheren Lose sind mit einem neuen Entgratwerkzeug gelaufen.")
    T.say(contact_of("C2", "qm")["name"], "Dann sperren wir nur die Charge. Die anderen Bestände geben wir frei, aber bitte schriftlich bestätigen.")
    T.say("kv10", "Bekommen Sie mit dem D3.")
    eight = [("kv10", "Zum 8D-Team: D1 sind bei uns Marco Meyer als Teamleiter, ich, Markus Zimmermann aus der Fertigung und Lisa Stöckle aus der Messtechnik."),
             ("kv10", "D2, Problembeschreibung: Grat an der Verschneidung Querbohrung zu Hauptbohrung, sichtbar unter dem Endoskop, Gratlänge bis null Komma drei Millimeter. Funktionsrelevant, weil der Grat sich im Betrieb lösen und das Ventil blockieren kann."),
             (contact_of("C2", "qm")["name"], "Genau. Bei uns waren es zwei Ventile auf dem Prüfstand, die nicht geschaltet haben."),
             ("kv10", "D3, Sofortmaßnahmen: Sperrung, hundert Prozent Endoskopprüfung, Ersatzlieferung. D4, Ursachenanalyse, läuft. Wir haben den Verdacht auf die Standzeit des Entgratwerkzeugs."),
             ("P1224", "Wir haben die Standmenge im Programm auf achthundert Teile gesetzt. Bei der Losgröße von über dreitausend Stück wurde das Werkzeug aber nicht gewechselt, weil der Zähler beim Programmwechsel zurückgesetzt wurde."),
             (contact_of("C2", "qm")["name"], "Das heißt, es ist ein Systemfehler, kein Bedienfehler?"),
             ("P1224", "Beides. Der Zähler ist ein Systemthema, aber der Werker hätte bei der Sichtprüfung den Grat sehen können. Der Prüfplan sagt aber nur jedes fünfzigste Teil, und nicht mit Endoskop."),
             ("kv10", "D5 und D6: Zähler nicht mehr rücksetzbar, Werkzeugwechsel nach fester Standmenge, Endoskopprüfung in den Prüfplan, Frequenz jedes zehnte Teil. D7: FMEA und Control Plan, Übertragung auf alle Ventilgehäuse mit Querbohrung. D8 dann mit Ihnen gemeinsam."),
             (contact_of("C2", "qm")["name"], "Das klingt schlüssig. Wie viele Teilenummern haben Querbohrungen?"),
             ("kv10", "Bei Ihnen sieben, insgesamt bei uns zweiundzwanzig. Wir übertragen das auf alle.")]
    for who, txt in eight:
        T.say(who, txt)
    return ["Rückverfolgung: betroffen nur Charge KW 19 (Lieferschein " + rk["lieferschein"] + "); frühere Lose freigegeben.",
            "8D-Team und Maßnahmen D1–D7 besprochen (Standmengenzähler, Endoskopprüfung, FMEA/Control Plan)."]


def seg_mtz_parts(T, d_, m_old="2025-10", m_new="2025-11", n=18):
    """Per part, what the steel surcharge of two months means per piece (MEET-033 Oct/Nov; MEET-049 the current month)."""
    mt = {r["monat"]: r for r in V.mtz_tarifas}
    old, new = dec(mt[m_old]["mtz_kunde_edelstahl"]), dec(mt[m_new]["mtz_kunde_edelstahl"])
    mo, mn = MONTHS_DE[int(m_old[5:]) - 1], MONTHS_DE[int(m_new[5:]) - 1]
    its = [a for a in items_of("C4") if a["werkstoffgruppe"] == "edelstahl"][:n]
    host, guest = "P1226", contact_of("C4", "einkauf")["name"]
    T.say(host, "Ich habe Ihnen pro Sachnummer ausgerechnet, was das je Stück bedeutet, damit Sie es intern erklären können.")
    for a in its:
        w = dec(a["gewicht_kg"])
        T.say(host, f"{a['kunden_teilenr']}, {a['bezeichnung']}, {de(w, 3)} Kilo: Zuschlag im {mo} {de(w * old, 4)} Euro, im {mn} {de(w * new, 4)} Euro je Stück.")
        if T.r.random() < 0.3:
            T.ack(guest)
    T.say(guest, "Danke, das ist hilfreich. Bei den kleinen Teilen ist es ja kaum spürbar.")
    T.say(host, "Genau. Bei den Griffstücken merkt man es, bei den Adaptern kaum.")
    return [f"MTZ je Stück für {len(its)} Edelstahl-Sachnummern vorgerechnet ({mo} vs. {mn})."]


def seg_brno_parts(T, d_):
    X = IDX()
    its = [a for a in V.articulos if a["kunde"] == "C10"]
    host, guest, tech = "kv15", contact_of("C10", "technik")["name"], contact_of("C10", "qm")["name"]
    T.say("kv07", "Michael, can you go through the part list? Then we know we have the same drawing revisions.")
    T.say(host, "Sure. I have ten part numbers from your inquiry.")
    for a in its:
        T.say(host, f"{a['kunden_teilenr']}, revision {a['zeichnungsrevision']}, {a['bezeichnung']}, material {a['werkstoff']}, finished weight {de(dec(a['gewicht_kg']), 3).replace(',', '.')} kilos.")
        k = T.r.random()
        if k < 0.25:
            T.say(guest, T.r.choice(["Correct.", "Yes, that's the current revision.", "Revision is correct, but a change is planned for next year."]))
        elif k < 0.4:
            T.say(tech, "For this one we need the cleanliness analysis, please.")
            T.say(host, "Noted.")
    T.say(guest, "Good, that matches our list.")
    _, _, rows = calloff_total("C10", "2025-07")
    if rows:
        T.say("kv07", "And the first call-off for July, which you sent us as a draft. Let me read the quantities.")
        for x in sorted(rows, key=lambda x: -int(x["menge_fest"] or 0)):
            T.say("kv07", f"{x['kunden_teilenr']}: {de(int(x['menge_fest']), 0).replace('.', ',')} pieces firm, forecast August {de(int(x['prognose_folgemonat'] or 0), 0).replace('.', ',')}.")
            if T.r.random() < 0.3:
                T.say(contact_of("C10", "einkauf")["name"], "Yes.")
        T.say(contact_of("C10", "einkauf")["name"], "That's right. The final version comes next week, it will not change much.")
    return ["Part list (10 part numbers, drawing revisions, materials) reviewed.", "Draft July call-off reviewed line by line."]


def seg_cert_status(T, d_):
    own = [c for c in V.certificados if c["inhaber"] == "K&V"]
    T.say("kv10", "Damit Sie das komplette Bild haben, unsere Zertifikate im Überblick:")
    for c in own:
        st = "gültig" if c["gueltig_ab"] <= d_.isoformat() <= c["gueltig_bis"] else ("abgelaufen" if c["gueltig_bis"] < d_.isoformat() else "noch nicht gültig")
        if st == "noch nicht gültig":
            continue
        T.say("kv10", f"{c['norm']}, Zertifikat {c['nr']}, gültig bis {dd(c['gueltig_bis'])}, Stand heute {st}.")
    T.say(contact_of("C4", "qm")["name"], "Danke. IATF und ISO 9001 sind also gültig, nur die 13485 fehlt.")
    T.say("kv10", "Richtig. Das Managementsystem nach 13485 läuft unverändert weiter, das interne Audit war im Januar ohne Abweichungen.")
    T.say(contact_of("C4", "qm")["name"], "Schicken Sie mir bitte auch den Bericht des internen Audits.")
    T.say("kv10", "Mache ich.")
    return ["Zertifikatslage K&V besprochen: IATF 16949 und ISO 9001 gültig, ISO 13485 bis zum Rezertifizierungsaudit ohne gültiges Zertifikat."]


def seg_sap_walk(T, d_):
    """MEET-026: the ERP admin reads the special prices he changes, line by line."""
    its = items_of("C2", "VG", src="SAP")
    T.say("P1206", "Ich gehe die Positionen einzeln durch und lese dir alt und neu vor, dann haben wir es gegengeprüft.")
    T.say("kv07", "Ja, mach.")
    for i, a in enumerate(its):
        old = price_at("C2", a["artikel"], d_ - TD(days=1), "SAP")
        new = (old * Decimal("0.96")).quantize(Q4) if old is not None else None
        if old is None:
            continue
        T.say("P1206", f"{a['artikel']}, Kundennummer {a['kunden_teilenr']}, bisher {p4(old)}, neu {p4(new)}.")
        k = T.r.random()
        if k < 0.35:
            T.say("kv07", T.r.choice(["Passt.", "Ja.", "Stimmt mit dem Nachtrag.", "Okay."]))
        elif k < 0.45:
            T.say("kv07", "Moment, die Zeile im Nachtrag hab ich... ja, passt.")
        if i == 10:
            T.say("P1206", "Kurze Pause, SAP denkt nach. So, weiter.")
    T.say("P1206", f"Das waren alle {len(its)} Positionen. Ich speichere die neue Periode.")
    return [f"Neue Preisperiode für {len(its)} Ventilgehäuse positionsweise gegengeprüft."]


def seg_kornmayer_history(T, d_):
    X = IDX()
    dl = sorted((e for e in V.entregas if e["kunde"] == "C6" and "2026-07-01" <= e["datum"] <= d_.isoformat()), key=lambda e: e["datum"])
    T.say("kv06", "Ich habe mir die Lieferungen seit Juli angeschaut:")
    for e in dl:
        T.say("kv06", f"{dd(e['datum'])}, Lieferschein {e['lieferschein']}, {de(_pieces(e['lieferschein']), 0)} Teile.")
    openl = []
    for o in V.pedidos_venta:
        if o["kunde"] == "C6" and o["datum"] <= d_.isoformat():
            for l in X["pvl"][o["auftrag"]]:
                if l["status"] not in ("geliefert", "storniert"):
                    openl.append((o["auftrag"], l))
    if openl:
        T.say("kv06", f"Offen in SAP sind noch {len(openl)} Auftragspositionen, zusammen {de(sum(int(Decimal(l['menge'])) - int(Decimal(l['geliefert'] or 0)) for _, l in openl), 0)} Stück.")
    T.say("kv02", "Und deren Einkauf? Was sagen die genau?")
    T.say("kv06", "Die Einkäuferin war sehr offen. Ihr Großkunde hat zwei Programme verschoben, die Liquidität ist knapp. Sie hat aber selbst keine Zahlen.")
    T.say("kv03", "Die Auskunftei hat das Rating letzte Woche von zwei auf drei gesetzt. Das ist noch kein Alarm, aber die Richtung stimmt nicht.")
    T.say("kv02", "Wie hoch ist unser Limit bei der Warenkreditversicherung?")
    T.say("kv03", "Dreihunderttausend. Wir sind knapp darunter, und es kommen jede Woche Lieferungen dazu.")
    T.say("kv02", "Dann dürfen wir das Limit nicht reißen, sonst sind wir nicht mehr versichert.")
    return [f"Lieferungen an Kornmayer seit Juli: {len(dl)} Lieferscheine; offene Auftragspositionen: {len(openl)}."]


def seg_insolvency_detail(T, d_):
    T.say("kv01", "Was müssen wir jetzt rechtlich tun?")
    T.say("kv03", "Erstens: keine Aufrechnung und keine Zahlungen mehr an Kornmayer, es gibt aber ohnehin keine Verbindlichkeiten an die. Zweitens: Wir sammeln alle Lieferscheine und Rechnungen mit Empfangsbestätigung. Drittens: Eigentumsvorbehalt prüfen.")
    T.say("kv02", "Unsere AGB haben einen verlängerten Eigentumsvorbehalt. Aber die Teile sind beim Kunden verbaut, das hilft wenig.")
    T.say("kv03", "Die Kanzlei sagt dasselbe. Was noch im Lager bei Kornmayer liegt, könnten wir aussondern lassen, wenn wir es identifizieren können.")
    T.say("kv01", "Wie viel ist das?")
    T.say("kv03", "Das weiß niemand. Der Insolvenzverwalter will in zwei Wochen eine Gläubigerinformation machen.")
    T.say("kv01", "Wer geht da hin?")
    T.say("kv02", "Jörg und ich. Und wir nehmen die Kanzlei mit, wenn es um den Eigentumsvorbehalt geht.")
    T.say("kv01", "Und die Mitarbeiter? Die Fertigung merkt ja, dass die Teile im Lager stehen.")
    T.say("kv02", "Ich würde nach der offiziellen Bekanntmachung eine kurze Info an die Teamleiter geben. Vorher nicht.")
    T.say("kv01", "Einverstanden. Und Katrin soll die Kapazität, die frei wird, gezielt anbieten. Medizintechnik.")
    return ["Rechtliche Schritte: Unterlagen sammeln, Eigentumsvorbehalt mit Kanzlei prüfen; Gläubigerinformation in zwei Wochen (Sabine Vogt, Jörg Hofmann)."]


def seg_invoice_detail(T, d_, rows):
    for f in rows:
        s = sup_name(f["lieferant"])
        T.say("kv04", f"Zur {s} noch die Details: Rechnung vom {dd(f['datum'])}, eingegangen am {dd(f['eingang'])} als {f['format']}, "
                      f"netto {de(dec(f['netto']))} Euro, brutto {de(dec(f['brutto']))} Euro"
                      + (f", Bestellung {f['bestellungen'].replace('|', ', ')}" if f["bestellungen"] else "")
                      + (f", Wareneingang {f['wareneingaenge'].replace('|', ', ')}." if f["wareneingaenge"] else "."))
        T.say("kv05", T.r.choice(["Ich schaue in SAP. Ja, die Bestellung habe ich vor mir.", "Okay. Den Wareneingang hat Uwe gebucht, der stimmt.",
                                  "Gut, das kläre ich heute noch."]))
    nov = [f for f in V.facturas_compra if f["eingang"][:7] == "2026-11" and f["eingang"] <= d_.isoformat()]
    fmt = defaultdict(int)
    for f in nov:
        fmt[f["format"]] += 1
    T.say("kv03", "Wie viele Rechnungen hatten wir im November insgesamt bisher?")
    T.say("kv04", f"{len(nov)} Stück. " + ", ".join(f"{v} {k}" for k, v in sorted(fmt.items(), key=lambda x: -x[1])) + ".")
    T.say("kv03", "Und der Rest ist sauber?")
    T.say("kv04", "Der Rest passt zu Bestellung und Wareneingang oder hat keine Bestellung, wie Strom und Reinigung.")
    T.say("kv03", "Gut. Dann zum Prozess: Ich möchte, dass wir Lieferanten, die regelmäßig ohne Bestellnummer schicken, noch mal schriftlich anschreiben.")
    T.say("kv05", "Mache ich. Ich hänge unsere Rechnungsanforderungen an, die haben wir 2024 schon mal verschickt.")
    T.say("kv04", "Und bei den XRechnungen könnte das System die Bestellnummer automatisch prüfen, wenn sie im Feld BT-13 steht. Das macht es aber nur, wenn der Lieferant es auch füllt.")
    T.say("kv03", "Nimm das bitte mit zu Daniel. Vielleicht kann der Viewer eine Warnung anzeigen.")
    return [f"Eingangsrechnungen November bis {dd(d_)}: {len(nov)} (" + ", ".join(f"{v} {k}" for k, v in sorted(fmt.items(), key=lambda x: -x[1])) + ")."]


DEEP = {
    "MEET-002": lambda T, d_: seg_pricelist(T, "C1", D(2025, 1, 31), D(2025, 2, 1), "kv07", contact_of("C1", "einkauf")["name"], n=30),
    "MEET-040": lambda T, d_: seg_pricelist(T, "C1", D(2026, 1, 31), D(2026, 2, 1), "kv07", contact_of("C1", "einkauf")["name"], n=30),
    "MEET-006": lambda T, d_: seg_pricelist(T, "C2", D(2025, 3, 31), D(2025, 4, 1), "kv07", contact_of("C2", "einkauf")["name"], fam="VG",
                                            intro="Ich lese Ihnen die Ventilgehäuse einmal vor, mit bisherigem Preis und dem Preis minus vier Prozent, so wie es in die Anlage zum Nachtrag kommt."),
    "MEET-016": lambda T, d_: seg_pricelist(T, "C3", D(2025, 6, 30), D(2025, 7, 1), "kv06", contact_of("C3", "einkauf")["name"], n=24, scale=True,
                                            intro="Dann gehe ich die Preisliste für den neuen Vertrag durch, mit Grundpreis und den beiden Staffeln. Das ist die Anlage 1."),
    "MEET-033": lambda T, d_: seg_mtz_parts(T, d_, n=30),
    "MEET-049": seg_cert_status,
    "MEET-011": seg_lot_trace,
    "MEET-018": seg_brno_parts,
    "MEET-026": seg_sap_walk,
    "MEET-065": seg_kornmayer_history,
    "MEET-069": seg_insolvency_detail,
}
CUSTOMER = {"MEET-002": "C1", "MEET-006": "C2", "MEET-011": "C2", "MEET-016": "C3", "MEET-018": "C10", "MEET-033": "C4",
            "MEET-040": "C1", "MEET-049": "C4"}


KV_NAMES = None


def _kv_names():
    global KV_NAMES
    if KV_NAMES is None:
        KV_NAMES = {person(k)["name"] for k in [f"kv{i:02d}" for i in range(1, 16)] + ["P1224", "P1226", "P1206"]}
    return KV_NAMES


def expand(m, d_, spec):
    """Long form: small talk and technical trouble after the greeting, then (before the goodbye) the truth-driven deep
    dive, the routine delivery / call-off review with customers, a summary and the next date."""
    mid_ = m["id"]
    T = spec["T"]
    lang = spec.get("lang", "de")
    names = [c[0] for c in T.cues]
    kvn = _kv_names()
    code = CUSTOMER.get(mid_)
    host = next((person(k)["name"] for k in ("P1226", "kv07", "kv06", "kv10", "kv03", "kv02", "kv01") if person(k)["name"] in names), names[0])
    ext = [n for n in dict.fromkeys(names) if n not in kvn]
    guest = ext[0] if ext else next((n for n in dict.fromkeys(names) if n != host), host)
    other = next((n for n in dict.fromkeys(names) if n not in (host, guest)), guest)
    roles = {"H": host, "G": guest, "O": other}
    pre = Tx(mid_ + "-pre", lang)
    opening(pre, roles, d_, lang, small=bool(code))
    if not code:
        for frag in pre.r.sample(TP.INT_SMALL, 2):
            TP.play(pre, frag, roles)
    mid = Tx(mid_ + "-mid", lang)
    res, agenda = [], []
    if mid_ == "MEET-072":
        rows = [f for f in V.facturas_compra if f["datum"] >= "2026-11-01" and f["abweichung"] in ("menge", "preis", "ohne_bestellnr")
                and f["eingang"] <= d_.isoformat() and f["status"] == "in Prüfung"]
        res += seg_invoice_detail(mid, d_, rows)
    if code:
        seg_ext(mid, mid_)
    else:
        seg_internal_ext(mid, mid_, d_)
        for who, txt in (TP.INTERNAL_EXT2.get(mid_, []) + TP.INTERNAL_EXT4.get(mid_, []) + TP.INT_EXTRA.get(mid_, [])
                         + TP.INTERNAL_EXT3.get(mid_, [])):
            mid.say(who, txt)
        if mid_ == "MEET-026":
            for a in items_of("C2", "WB", src="SAP"):
                p_ = price_at("C2", a["artikel"], d_, "SAP")
                mid.say("P1206", f"{a['artikel']}, {a['kunden_teilenr']}, {p4(p_)}, bleibt.")
                if mid.r.random() < 0.3:
                    mid.ack("kv07")
            mid.say("kv07", "Passt, die waren nicht Teil des Nachtrags.")
    if mid_ in DEEP:
        res += DEEP[mid_](mid, d_)
    if code and lang == "de":
        kam = next((person(k)["name"] for k in ("P1226", "kv07", "kv06") if person(k)["name"] in names), host)
        mid.say(kam, "Wenn Sie noch etwas Zeit haben: ganz kurz zum Stand der Lieferungen, das machen wir ja immer so.")
        mid.ack(guest)
        if d_ >= D(2025, 3, 25):  # the ground truth starts on 1 Jan 2025: no "last three months" review before that
            res += seg_status(mid, code, d_, kam, guest)
            seg_deliveries_list(mid, code, d_, kam, guest)
        res += seg_calloff_lines(mid, code, d_, kam, guest, n=45)
        res += seg_forecast2(mid, code, d_, kam, guest)
        res += seg_projects(mid, code, d_, kam, guest)
        res += seg_open_orders(mid, code, d_, kam, guest)
        if d_ >= D(2025, 3, 25):
            res += seg_ppm(mid, code, d_, kam, guest)
        res += seg_open_invoices(mid, code, d_, kam, guest)
        seg_topics(mid, kam, guest, k=8 if code == "C4" else 6, d_=d_)
        agenda += ["Stand Lieferungen und Abrufe", "Offene Aufträge und offene Posten", "Qualität (ppm, Reklamationen)", "Sonstige Themen"]
    if mid_ == "MEET-049":
        rm = {"QM": contact_of("C4", "qm")["name"], "EK": contact_of("C4", "einkauf")["name"]}
        for who, txt in TP.QSV_DE + TP.VELLMAR_AUDIT:
            mid.say(rm.get(who, who), txt)
        mid.say("P1226", "Wo wir schon dabei sind, Herr Müller: Sie hatten nach dem Zuschlag im März gefragt. Ich habe es wieder je Sachnummer gerechnet.")
        res += seg_mtz_parts(mid, d_, "2026-02", "2026-03", n=10)
        res.append("QSV-Punkte §§ 3–8 durchgesprochen; Lieferantenaudit durch Vellmar nach der Rezertifizierung (Mai/Juni).")
    if mid_ == "MEET-018":
        cmi = {"CE": contact_of("C10", "einkauf")["name"], "CQ": contact_of("C10", "qm")["name"], "CS": contact_of("C10", "strategisch")["name"]}
        intro = Tx(mid_ + "-intro", "en")
        for who, txt in TP.INTRO_EN:
            intro.say(cmi.get(who, who), txt)
        pre.cues += intro.cues
        res += seg_ppap(mid)
        cm0 = {"CE": contact_of("C10", "einkauf")["name"], "CQ": contact_of("C10", "qm")["name"], "CS": contact_of("C10", "strategisch")["name"]}
        for who, txt in TP.KICKOFF_EN:
            mid.say(cm0.get(who, who), txt)
        for who, txt in TP.BRNO_MORE:
            mid.say(cm0.get(who, who), txt)
        for frag in TP.TOPICS_EN:
            TP.play(mid, frag, {"H": "Florian Neumann", "G": cm0["CS"]})
        for who, txt in TP.BRNO_END:
            mid.say(cm0.get(who, who), txt)
        res.append("Call-off template columns agreed; quality agreement: 8D, change notification 6 months ahead, traceability to heat; cleanliness first samples then quarterly; lead time 4 weeks after approval; +20 % flexibility within 2 weeks.")
        cm = {"CE": contact_of("C10", "einkauf")["name"], "CQ": contact_of("C10", "qm")["name"], "CS": contact_of("C10", "strategisch")["name"]}
        for who, txt in EN_MORE:
            mid.say(cm.get(who, who), txt)
        res.append("Transport Tue/Thu via Ammertal; delivery note, CoC and 3.1 certificates with each delivery; heat number on label (to be checked); visit in September.")
    post = Tx(mid_ + "-post", lang)
    if not code:
        for frag in TP.INT_CLOSE:
            TP.play(post, frag, roles)
    wrap(post, roles, spec["results"] + res, lang, nxt=bool(code))
    at = T.turns[-2] if len(T.turns) > 3 else len(T.cues)
    T.cues[at:at] = mid.cues + post.cues
    at = 1 if T.cues else 0  # small talk right after the first greeting
    T.cues[at:at] = pre.cues
    spec["results"] = spec["results"] + res
    spec["agenda"] = spec["agenda"] + agenda
    return spec


def seg_ppm(T, code, d_, host, guest):
    a = max(d_ - TD(days=365), D(2025, 1, 1))
    lab = "seit Jahresanfang" if a == D(2025, 1, 1) and d_.year == 2025 else "in den letzten zwölf Monaten"
    labr = "seit Jahresanfang" if lab.startswith("seit") else "12 Monate"
    pcs = sum(_pieces(e["lieferschein"]) for e in V.entregas if e["kunde"] == code and a.isoformat() <= e["datum"] < d_.isoformat())
    rk = [x for x in V.reclamaciones_8d if x["kunde"] == code and a.isoformat() <= x["datum"] < d_.isoformat()]
    bad = sum(int(Decimal(x["menge_betroffen"])) for x in rk)
    if not pcs:
        return []
    ppm = Decimal(bad) * 1000000 / Decimal(pcs)
    T.say(host, f"Zur Qualität: {lab[0].upper() + lab[1:]} haben wir Ihnen {de(pcs, 0)} Teile geliefert, reklamiert waren {de(bad, 0)}. Das sind {de(ppm, 0)} ppm.")
    T.say(guest, T.r.choice(["Bei uns stehen Sie damit im grünen Bereich.", "Das deckt sich ungefähr mit unserer Bewertung.",
                             "Unser Ziel für Sie sind fünfzig ppm. Da liegen Sie " + ("drunter." if ppm < 50 else "drüber, das müssen wir im Auge behalten.")]))
    for x in rk:
        T.say(host, f"{x['nr']} vom {dd(x['datum'])}: {x['fehler']}, {x['menge_betroffen']} Teile, Ergebnis {x['ergebnis']}, abgeschlossen {dd(x['abgeschlossen']) if x['abgeschlossen'] else 'noch offen'}.")
        T.say(guest, T.r.choice(["Ja, erinnere ich mich.", "Die Maßnahmen waren wirksam, wir hatten keinen Wiederholer.", "Okay."]))
    return [f"Qualität {labr}: {de(pcs, 0)} Teile geliefert, {de(bad, 0)} reklamiert ({de(ppm, 0)} ppm)."]


def seg_open_orders(T, code, d_, host, guest, n=14):
    X = IDX()
    deliv = defaultdict(Decimal)
    for e in V.entregas:
        if e["kunde"] == code and e["datum"] < d_.isoformat():
            for l in X["enl"][e["lieferschein"]]:
                deliv[(l["auftrag"], l["auftrag_pos"])] += Decimal(l["menge"])
    rows = []
    for o in V.pedidos_venta:
        if o["kunde"] != code or o["datum"] > d_.isoformat():
            continue
        for l in X["pvl"][o["auftrag"]]:
            rest = Decimal(l["menge"]) - deliv[(o["auftrag"], l["pos"])]
            if rest > 0 and l["status"] != "storniert":
                rows.append((o["datum"], o["auftrag"], o["kunden_bestellnr"], l["kunden_teilenr"], int(rest)))
    if not rows:
        return []
    rows.sort()
    T.say(host, f"Offen sind bei uns im Moment {len(rows)} Auftragspositionen. Die wichtigsten:")
    for ds, au, po, tn, q in rows[-n:]:
        T.say(host, f"Auftrag {au} zu Ihrer Bestellung {po}, {tn}, noch {de(q, 0)} Stück.")
        if T.r.random() < 0.3:
            T.say(guest, T.r.choice(["Die brauchen wir dringend.", "Hat Zeit bis Monatsende.", "Passt."]))
    return [f"Offene Auftragspositionen: {len(rows)}."]


def seg_open_invoices(T, code, d_, host, guest, n=10):
    op = sorted(((b, v) for b, v in open_items(d_).items() if v[0] == code and v[1] > 0), key=lambda x: x[1][2])
    if not op:
        return []
    tot = sum(v[1] for _, v in op)
    T.say(host, f"Und kurz die Buchhaltung, Jörg hat mir die offenen Posten gegeben: {len(op)} Rechnungen, zusammen {de(tot)} Euro brutto.")
    late = [(b, v) for b, v in op if v[2] < d_]
    for b, (_, rest, due) in op[:n]:
        T.say(host, f"Rechnung {b}, {de(rest)} Euro, fällig {dd(due)}.")
    if late:
        T.say(guest, "Die überfälligen kläre ich mit unserer Kreditorenbuchhaltung. Meistens fehlt ein Wareneingang oder die Bestellnummer.")
    else:
        T.say(guest, "Ist alles noch nicht fällig, da sehe ich kein Problem.")
    return [f"Offene Posten des Kunden: {len(op)} Rechnungen, {de(tot)} € brutto."]


def seg_topics(T, host, guest, k=3, d_=None):
    pool = [f for f in TP.TOPICS_CUST if not (any("neue Drehmaschine" in t for _, t in f) and (d_ is None or d_ < D(2026, 10, 8)))]
    for frag in T.r.sample(pool, min(k, len(pool))):
        TP.play(T, frag, {"H": host, "G": guest})


def seg_ppap(T):
    host, qm = "kv15", contact_of("C10", "qm")["name"]
    T.say(qm, "Can we go through the PPAP elements one by one? Then I know what to expect in the submission.")
    T.say(host, "Sure. I'll read the element and say what we deliver.")
    for i, el in enumerate(TP.PPAP_EN, 1):
        T.say(host, f"Element {i}: {el}.")
        if T.r.random() < 0.6:
            T.say(qm, T.r.choice(["Okay.", "Good.", "For this one please use our template, I'll send it.", "Fine, that's enough for us.",
                                  "Please include the raw data, not only the summary.", "We will check that during the visit."]))
    T.say(qm, "Perfect. Submission level 3 then, with everything we just listed.")
    return ["PPAP elements 1–18 agreed; submission level 3."]


EN_MORE = [
    ("kv07", "One more thing on transport. Our forwarder Spedition Ammertal goes to Brno twice a week, Tuesday and Thursday. Is that enough?"),
    ("CE", "For the start, yes. If volumes go up we may need a third day."),
    ("kv07", "No problem, they also run on Fridays to Vienna, they could add a stop."),
    ("CE", "And the delivery documents: delivery note, certificate of conformity and the 3.1 certificates with every delivery, please. Digital is fine."),
    ("kv07", "The certificates we send by e-mail with the advance shipping notice. The delivery note travels with the goods."),
    ("CQ", "And please put the heat number on the label, so we can trace the material."),
    ("kv15", "The heat number is on our internal routing card, I'll check if we can print it on the VDA label. I think yes, there is a free field."),
    ("CS", "On pricing: we work with the price list annexed to the agreement, and we review it once a year, as agreed."),
    ("kv07", "Correct. And no steel surcharge, as agreed."),
    ("CS", "Good. Last point from me: we would like to visit you in Reutlingen in September, to see the production."),
    ("kv07", "You are very welcome. Just tell me the dates, and we'll organise a tour of the halls and the measuring room."),
]


def seg_forecast2(T, code, d_, host, guest):
    y2, m2 = comun.add_months(d_.year, d_.month, 1)
    _, _, rows = calloff_total(code, f"{y2}-{m2:02d}")
    if not rows:
        return []
    y3, m3 = comun.add_months(y2, m2, 2)
    p2 = sum(int(x["prognose_monat_2"] or 0) for x in rows)
    T.say(host, f"Die Prognose für {MONTHS_DE[m3 - 1]} liegt in Ihrem Abruf bei {de(p2, 0)} Stück. Ist die belastbar? Wir planen danach unser Material.")
    T.say(guest, T.r.choice(["Plus minus zehn Prozent, würde ich sagen.", "Eher vorsichtig. Unser Endkunde hat gerade seine Planung gesenkt.",
                             "Ja, die ist mit unserer Produktionsplanung abgestimmt."]))
    T.say(host, "Danke. Dann bestellen wir das Stangenmaterial auf dieser Basis.")
    return [f"Prognose {MONTHS_DE[m3 - 1]} {y3}: {de(p2, 0)} Stk."]


# hand-written extensions, inserted before the routine review (speaker codes: G* = customer contacts by role)
EXT = {
    "MEET-002": [("SE", "Bevor Sie die Preisliste vorlesen: Wie verteilt sich Ihre Kostensteigerung eigentlich? Ich muss das intern begründen."),
                 ("kv02", "Grob: Lohn und Lohnnebenkosten gut fünfzig Prozent der Herstellkosten, Material zwischen zehn und zwanzig Prozent je nach Werkstoff, Energie etwa sechs Prozent, der Rest Abschreibungen, Werkzeuge und Gemeinkosten."),
                 ("SE", "Und die Lohnkosten steigen bei Ihnen wie viel?"),
                 ("kv02", "Tariflich zwei Prozent ab April, dazu die Einmalzahlungen und die höheren Sozialabgaben. Effektiv rechnen wir mit knapp vier Prozent auf die Personalkosten."),
                 ("SE", "Das heißt, die 3,5 Prozent decken das gerade so."), ("kv02", "Bei den Alu-Gehäusen ja, bei den Edelstahl-Gehäusen nicht ganz."),
                 ("EK", "Können Sie bei den Edelstahl-Gehäusen nicht über die Losgrößen gehen? Wir könnten größere Mengen abrufen."),
                 ("kv07", "Das würde helfen. Wenn Sie statt monatlich zweimonatlich abrufen, sparen wir einen Rüstvorgang pro Sachnummer."),
                 ("EK", "Das muss ich mit unserer Logistik klären, die wollen eigentlich weniger Lager."), ("kv07", "Verstehe. Schauen Sie es sich gern an.")],
    "MEET-040": [("SE", "Bevor wir zu den Preisen kommen: Wie lief die Lieferperformance im letzten Jahr aus Ihrer Sicht?"),
                 ("kv07", "Wir hatten zwei Teillieferungen im Frühjahr, sonst alles pünktlich. Die Reklamation im Herbst war eine Fehlmenge, die Gutschrift ist erledigt."),
                 ("SE", "So sehen wir das auch. Ihre Lieferantenbewertung ist A, knapp."),
                 ("kv06", "Das freut uns. Wir wollen A bleiben, deshalb investieren wir auch in die Rüstzeiten."),
                 ("EK", "Für 2026 haben wir ein neues Gehäuse in Planung, Serienstart im Herbst. Die Anfrage kommt im März."),
                 ("kv07", "Sehr gut. Bitte gleich mit den Jahresmengen, dann kalkulieren wir sauber.")],
    "MEET-006": [("SE", "Noch eine Frage zur Mengenzusage: Wie wollen Sie die nachgehalten haben? Wir haben das bei anderen Lieferanten quartalsweise."),
                 ("kv06", "Quartalsweise ist in Ordnung. Wir vergleichen die Abrufmengen mit der Zusage und sprechen, wenn es deutlich drunter liegt."),
                 ("SE", "Und wenn wir drunter liegen, gilt der Rabatt trotzdem?"),
                 ("kv06", "Für das laufende Jahr ja. Für das Folgejahr würden wir dann neu sprechen."),
                 ("EK", "Das ist fair. Die Zusage steht im Nachtrag?"), ("kv07", "Als eigener Paragraf, mit den Jahresmengen je Sachnummer in der Anlage.")],
    "MEET-016": [("SE", "Zu den Zahlungsbedingungen: Wir hätten gern sechzig Tage statt dreißig."),
                 ("kv02", "Sechzig Tage sind für uns schwierig, das sind bei Ihrem Volumen schnell sechshunderttausend Euro mehr Forderungen."),
                 ("SE", "Fünfundvierzig?"), ("kv02", "Wir bleiben bei dreißig Tagen netto, mit zwei Prozent Skonto bei Zahlung innerhalb von vierzehn Tagen, wie bisher."),
                 ("SE", "Na gut. Dann lassen wir es so."),
                 ("kv15", "Noch eine technische Frage: Bei den Ventilblöcken mit Gewinde M10 im Zeichnungsindex D haben Sie die Toleranz verschärft. Das macht einen zusätzlichen Arbeitsgang nötig."),
                 ("EK", "Das ist richtig, unsere Montage hatte Probleme mit der Dichtheit."),
                 ("kv15", "Dann ist der Arbeitsgang in den neuen Preisen schon drin. Ich wollte nur, dass das klar ist.")],
    "MEET-033": [("EK", "Eine grundsätzliche Frage: Gibt es eine Obergrenze für den Zuschlag? Bei anderen Lieferanten haben wir einen Deckel vereinbart."),
                 ("kv06", "Im Vertrag ist kein Deckel vorgesehen, die Klausel gilt in beide Richtungen ohne Grenze."),
                 ("EK", "Dann sollten wir bei der Verlängerung Ende nächsten Jahres über einen Deckel sprechen."),
                 ("kv06", "Können wir gern. Dann aber auch über eine Untergrenze."), ("EK", "Fair enough, wie man so sagt.")],
    "MEET-049": [("EK", "Eine Frage von meiner Seite: Was passiert, wenn das Audit am 22. April nicht bestanden wird?"),
                 ("kv10", "Das halte ich für sehr unwahrscheinlich. Das Überwachungsaudit im letzten Jahr war ohne Abweichung, das interne Audit im Januar auch."),
                 ("EK", "Trotzdem. Ich muss das unserem Management erklären."),
                 ("kv10", "Bei Nebenabweichungen gibt es eine Frist von neunzig Tagen für Korrekturmaßnahmen, das Zertifikat wird trotzdem ausgestellt. Bei einer Hauptabweichung würde es sich verzögern. Das würde ich Ihnen sofort melden."),
                 ("QM", "Gut. Und bitte melden Sie künftig drei Monate vor Ablauf, ob die Rezertifizierung terminiert ist."),
                 ("kv10", "Das nehmen wir so in die Fristenliste auf.")],
    "MEET-011": [("QM", "Zu den Kosten: Wir hatten zwei Tage Sortieraufwand mit vier Leuten und einen Bandstopp von fünfundvierzig Minuten."),
                 ("kv07", "Schicken Sie uns bitte die Aufstellung, dann prüfen wir das. Die Teile selbst werden ja gutgeschrieben."),
                 ("QM", "Kommt mit der Belastungsanzeige."), ("kv10", "Und bitte die Verschrottungsnachweise mit Stückzahl, das brauchen wir für die Gutschrift."),
                 ("LO", "Die Ersatzteile bitte in separaten Behältern mit rotem Zusatzetikett \"geprüft 100 %\", sonst mischt unser Wareneingang die Bestände."),
                 ("kv07", "Machen wir so.")],
}


def seg_ext(T, mid_):
    rows = EXT.get(mid_, [])
    code = CUSTOMER.get(mid_)
    roles = {"SE": "strategisch", "EK": "einkauf", "QM": "qm", "LO": "logistik"}
    for who, txt in rows:
        T.say(contact_of(code, roles[who])["name"] if who in roles else who, txt)


INTERNAL_EXT = {
    "MEET-026": [("P1206", "Kurze Frage noch zum Formular: Wer muss bei Preisänderungen eigentlich unterschreiben? Im Moment ist das nicht geregelt."),
                 ("kv07", "Ich würde sagen, die Vertriebsleitung. Bei Rahmenverträgen zusätzlich die Geschäftsführung."),
                 ("P1206", "Dann schreibe ich das so in die Arbeitsanweisung. Und ich hätte gern, dass der Nachtrag immer als PDF angehängt ist."),
                 ("kv07", "Macht Sinn. Wo liegen die Verträge bei uns eigentlich verbindlich? Ich finde die Hälfte in SharePoint, die andere Hälfte in den Mails."),
                 ("P1206", "Verbindlich in SharePoint unter Verträge. Was nur in Mails liegt, existiert für mich nicht."),
                 ("kv07", "Dann lege ich den Nachtrag 2 heute noch in SharePoint ab, falls er dort fehlt."),
                 ("P1206", "Bei mir liegen übrigens noch drei andere Stammdatenänderungen, zwei Adressänderungen und eine neue Ansprechperson. Die mache ich heute Nachmittag."),
                 ("kv07", "Sind da welche von meinen Kunden dabei?"), ("P1206", "Nein, Maschinenbau."),
                 ("kv07", "Gut. Dann danke dir, du hast mir den Tag gerettet.")],
    "MEET-065": [("kv02", "Wie war das Gespräch mit deren Geschäftsführer, Jörg?"),
                 ("kv03", "Kurz. Er hat bestätigt, dass sie Liquiditätsprobleme haben, und gefragt, ob wir die Zahlungsziele auf neunzig Tage verlängern."),
                 ("kv02", "Neunzig Tage? Bei den Rückständen?"),
                 ("kv03", "Ich habe gesagt, dass wir das nicht ohne Sicherheiten machen. Er wollte sich melden, hat er aber nicht."),
                 ("kv06", "Unser Ansprechpartner im Einkauf ist auch nervös. Die bestellen gerade nur noch das Nötigste."),
                 ("kv02", "Haben wir Material speziell für Kornmayer am Lager?"),
                 ("kv06", "Ein paar Stangen Vergütungsstahl, die können wir für andere Teile nutzen. Kein Sondermaterial."),
                 ("kv02", "Gut. Jörg, bereite bitte das Schreiben zur Liefersperre vor, damit es nur noch unterschrieben werden muss."),
                 ("kv03", "Mache ich. Mit Hinweis auf die offenen Posten und die Möglichkeit, gegen Vorkasse zu liefern."),
                 ("kv06", "Vorkasse wird er nicht zahlen können."), ("kv02", "Dann ist es eben so.")],
    "MEET-069": [("kv01", "Wie hoch ist die Wertberichtigung in Zahlen?"),
                 ("kv02", "NETTO"),
                 ("kv01", "Das tut weh."), ("kv02", "Ja. Das Ergebnis bleibt trotzdem deutlich positiv, aber die Bank wird fragen."),
                 ("kv03", "Die Umsatzsteuer korrigieren wir nach Paragraf 17, wenn das Verfahren eröffnet ist. Das sind dann rund fünfundvierzigtausend Euro, die wir zurückbekommen."),
                 ("kv01", "Wenigstens etwas."), ("kv02", "Und wir müssen die Planung 2027 anpassen, Kornmayer war mit gut 1,7 Millionen im Jahr dabei."),
                 ("kv01", "Katrin soll das Volumen ersetzen. Medizintechnik, wie besprochen.")],
    "MEET-072": [("kv03", "Wie sieht es mit den Skontofristen diese Woche aus?"), ("kv04", "SKONTO"),
                 ("kv03", "Dann nimm die bitte alle in den Zahllauf am Freitag, außer den abweichenden."),
                 ("kv05", "Noch ein Punkt von mir: Bei Edelstahl Brehm haben wir das Thema mit den Mengen nicht zum ersten Mal. Die berechnen das Gewicht nach Lieferschein des Werks, nicht nach unserem Wareneingang."),
                 ("kv04", "Das habe ich auch gesehen. Die Differenz ist meistens klein, diesmal ist sie groß."),
                 ("kv05", "Ich rede mit dem Verkauf dort. Verwiegt wird bei uns, das steht so in der Bestellung."),
                 ("kv03", "Und bitte schriftlich. Ich will das in der Lieferantenbewertung sehen."),
                 ("kv04", "Darf ich noch was sagen? Die Rechnungen ohne Bestellnummer kosten mich jedes Mal eine halbe Stunde. Bei zwanzig im Monat ist das ein ganzer Tag."),
                 ("kv03", "Das ist ein gutes Argument für Thomas' Schreiben an die Lieferanten.")],
}


def seg_internal_ext(T, mid_, d_):
    for who, txt in INTERNAL_EXT.get(mid_, []):
        if txt == "NETTO":
            op = {b: v for b, v in open_items(d_).items() if v[0] == "C6"}
            net = (sum(v[1] for v in op.values()) / Decimal("1.19")).quantize(Decimal("0.01"))
            txt = f"Neunzig Prozent auf den Nettobetrag von {de(net)} Euro, also {de((net * Decimal('0.9')).quantize(Decimal('0.01')))} Euro."
        if txt == "SKONTO":
            due = [f for f in V.facturas_compra if f["skonto_bis"] and d_.isoformat() <= f["skonto_bis"] <= (d_ + TD(days=7)).isoformat()]
            txt = (f"Diese Woche laufen bei {len(due)} Rechnungen die Skontofristen ab, zusammen rund {de(sum(dec(f['brutto']) for f in due), 0)} Euro brutto. "
                   "Die sind alle geprüft, bis auf die von Brehm.")
        T.say(who, txt)
