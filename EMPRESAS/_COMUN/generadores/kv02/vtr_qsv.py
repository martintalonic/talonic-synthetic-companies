"""Full-length quality assurance agreements (Qualitätssicherungsvereinbarung, QSV) between K&V (supplier) and a
customer: 22 sections and six annexes, automotive (IATF 16949 / VDA) or medical (ISO 13485 / MDR) variant.
The section numbers 3–8 are cited elsewhere (Vellmar RV § 3 note, MEET-049 transcript) and must stay where they are."""
from .base import contact_of, person, cust, dd

AUTO_DEADLINES = {
    "C1": ("24 Stunden", "5 Arbeitstagen", "10 Arbeitstagen", "60 Kalendertagen"),
    "C2": ("24 Stunden", "5 Arbeitstagen", "20 Arbeitstagen", "60 Kalendertagen"),
}


def deadlines(code, auto):
    if code in AUTO_DEADLINES:
        return AUTO_DEADLINES[code]
    return ("48 Stunden", "10 Arbeitstagen", "15 Arbeitstagen", "90 Kalendertagen") if not auto else \
        ("24 Stunden", "5 Arbeitstagen", "15 Arbeitstagen", "60 Kalendertagen")


def sections(c, auto):
    """[(title, [paragraphs])] — 22 sections. K&V is 'Lieferant', the customer 'Kunde'."""
    code = c["partner"]
    d3, d4, d8, eff = deadlines(code, auto)
    norm = "IATF 16949:2016 und DIN EN ISO 9001:2015" if auto else "DIN EN ISO 13485:2016 und DIN EN ISO 9001:2015"
    first = norm.split(" und ")[0]
    S = []
    S.append(("Geltungsbereich und Zweck", [
        "(1) Diese Vereinbarung legt die Anforderungen an die Qualität der vom Lieferanten an den Kunden gelieferten Produkte "
        "und an die zu ihrer Herstellung angewandten Prozesse fest. Sie gilt für alle Lieferungen von Serienteilen, "
        "Musterteilen, Ersatzteilen und Prototypen, soweit für Prototypen nicht ausdrücklich Abweichendes vereinbart wird.",
        "(2) Sie ergänzt die zwischen den Parteien geschlossenen Rahmen- und Lieferverträge, Bestellungen und Lieferabrufe. "
        "Bei Widersprüchen in Qualitätsfragen geht diese Vereinbarung den Einkaufsbedingungen des Kunden und den Verkaufs- und "
        "Lieferbedingungen des Lieferanten vor.",
        "(3) Ziel beider Parteien ist die Null-Fehler-Strategie. Der Lieferant verpflichtet sich, Fehler durch vorbeugende "
        "Maßnahmen zu vermeiden, statt sie durch Prüfung auszusortieren. Die Vereinbarung beschränkt die gesetzlichen Rechte "
        "des Kunden wegen Mängeln nicht, soweit hier nichts anderes geregelt ist.",
        "(4) Die Anlagen 1 bis 9 sind Bestandteil dieser Vereinbarung."]))
    S.append(("Normative Grundlagen und mitgeltende Unterlagen", [
        f"(1) Grundlage dieser Vereinbarung sind {norm} in der jeweils gültigen Fassung.",
        ("(2) Mitgeltend sind die kundenspezifischen Anforderungen (Customer Specific Requirements, CSR) des Kunden, die "
         "Bände des Verbands der Automobilindustrie VDA 2 (Sicherung der Qualität von Lieferungen), VDA 6.3 (Prozessaudit), "
         "VDA 5 (Prüfprozesseignung), VDA 19.1 (Technische Sauberkeit) und VDA 4902 (Warenanhänger) sowie die "
         "Mängelanalyse Feldschaden (VDA).") if auto else
        ("(2) Mitgeltend sind die Verordnung (EU) 2017/745 über Medizinprodukte (MDR) in den für Zulieferer relevanten "
         "Teilen, insbesondere Anhang IX Kapitel I Abschnitt 2.2 zu kritischen Zulieferern, DIN EN ISO 14971 "
         "(Risikomanagement), DIN EN ISO 10993-1 (biologische Beurteilung), ASTM A967 (Passivierung) sowie VDA Band 2 für "
         "die Erstbemusterung."),
        "(3) Zeichnungen, Spezifikationen und Prüfvorschriften des Kunden gelten in dem auf der Bestellung bzw. im "
        "Lieferabruf genannten Änderungsindex. Fehlt die Angabe, gilt der zuletzt freigegebene Index.",
        "(4) Es gelten jeweils die zum Zeitpunkt der Bestellung gültigen Ausgaben der genannten Normen. Änderungen der "
        "kundenspezifischen Anforderungen teilt der Kunde mindestens drei Monate vor ihrem Inkrafttreten schriftlich mit."]))
    S.append(("Qualitätsmanagementsystem und Zertifizierung", [
        f"(1) Der Lieferant unterhält ein nach {first} zertifiziertes Qualitätsmanagementsystem und weist dies durch ein "
        "gültiges Zertifikat einer akkreditierten Zertifizierungsstelle nach. " +
        ("Zusätzlich ist ein Umweltmanagementsystem nach DIN EN ISO 14001 anzustreben." if auto else
         "Der Geltungsbereich des Zertifikats muss die Lohnfertigung von Komponenten für chirurgische Instrumente bzw. "
         "Medizinprodukte einschließen."),
        "(2) Der Lieferant übermittelt dem Kunden unaufgefordert jedes neue Zertifikat sowie auf Anforderung die "
        "Ergebnisse der Überwachungs- und Rezertifizierungsaudits.",
        "(3) Ablauf, Aussetzung oder Entzug eines Zertifikats sind dem Kunden unverzüglich, spätestens innerhalb von fünf "
        "Arbeitstagen, schriftlich anzuzeigen. " +
        ("Der Kunde ist in diesem Fall berechtigt, weitere Lieferungen bis zur Vorlage eines gültigen Zertifikats "
         "zurückzuweisen und den Lieferanten in der Lieferantenbewertung herabzustufen." if not auto else
         "Der Kunde kann in diesem Fall eine Eskalation nach seinen CSR einleiten."),
        "(4) Der Lieferant benennt einen Qualitätsbeauftragten mit Entscheidungsbefugnis, der für alle Qualitätsfragen "
        "dieser Vereinbarung Ansprechpartner ist (Anlage 1)."]))
    S.append(("Änderungsmanagement", [
        "(1) Änderungen an Produkt, Werkstoff oder Vormaterial-Lieferant, Fertigungsverfahren, Fertigungsablauf, "
        "Fertigungseinrichtungen (Neuanschaffung oder Verlagerung von Maschinen), Prüfverfahren, Unterlieferanten für "
        "Spezialprozesse und Fertigungsstandort sind dem Kunden mindestens " +
        ("sechs Monate" if not auto else "drei Monate") + " vor der geplanten Umsetzung schriftlich anzuzeigen "
        "(Product Change Notification).",
        "(2) Die Änderung bedarf der schriftlichen Zustimmung des Kunden. Der Kunde entscheidet, ob eine erneute "
        "Erstbemusterung nach § 7 erforderlich ist. " +
        ("Bei Medizinprodukten prüft der Kunde, ob die Änderung eine Meldung an die Benannte Stelle erfordert; die dafür "
         "benötigten Unterlagen stellt der Lieferant bereit." if not auto else
         "Die Auslöser der Vorlage richten sich nach VDA Band 2, Tabelle der Vorlagegründe."),
        "(3) Der Lieferant führt eine Änderungshistorie je Teilenummer und Zeichnungsindex. Die erste Lieferung nach einer "
        "Änderung ist auf Lieferschein und Warenanhänger zu kennzeichnen.",
        "(4) Änderungen, die der Kunde veranlasst (neuer Zeichnungsindex), werden erst nach Bestätigung des Lieferanten "
        "mit Liefertermin und gegebenenfalls Preisänderung wirksam."]))
    S.append(("Rückverfolgbarkeit und Kennzeichnung", [
        "(1) Jede Lieferung muss über Lieferschein, Fertigungslos und Charge bis zur Schmelze des Vormaterials "
        "rückverfolgbar sein. Der Lieferant bewahrt dazu das Abnahmeprüfzeugnis 3.1 nach DIN EN 10204 je Vormaterial-Charge "
        "auf und legt es auf Anforderung innerhalb von zwei Arbeitstagen vor.",
        "(2) Ein Fertigungslos darf nur Teile aus einer Vormaterial-Charge enthalten. Mischlose sind unzulässig.",
        ("(3) Die Kennzeichnung der Ladeeinheiten erfolgt mit Warenanhänger nach VDA 4902 (Teilenummer, Index, Menge, "
         "Lieferschein-Nr., Charge, Herstelldatum); die Etikettendaten werden zusätzlich als Barcode bzw. 2D-Code geführt.") if auto else
        ("(3) Die Kennzeichnung erfolgt mit Teilenummer, Index, Charge, Herstelldatum und Menge. Soweit gefordert, bringt "
         "der Lieferant die vom Kunden vorgegebene UDI-DataMatrix per Laser auf; die Beschriftung ist auf Lesbarkeit "
         "(Grade B oder besser nach ISO/IEC 29158) zu prüfen und zu dokumentieren."),
        "(4) Im Reklamationsfall muss der Lieferant innerhalb von 24 Stunden alle betroffenen Lieferungen, Lose und "
        "Vormaterial-Chargen benennen können."]))
    S.append(("Technische Sauberkeit" if auto else "Reinigung und Sauberkeit", [
        ("(1) Die Restschmutzgrenzwerte nach Zeichnung bzw. Spezifikation des Kunden sind einzuhalten. Die Prüfung erfolgt "
         "nach VDA 19.1 (Extraktion, gravimetrische und lichtmikroskopische Analyse).") if auto else
        ("(1) Komponenten für Implantat- und Instrumentensysteme werden nach einem validierten Reinigungsverfahren gereinigt "
         "und, soweit gefordert, nach ASTM A967 passiviert. Änderungen am Reinigungsverfahren (Medien, Temperaturen, Zeiten) "
         "unterliegen § 4."),
        ("(2) Der Lieferant weist die Sauberkeit mindestens quartalsweise je Teilefamilie sowie nach jeder Änderung des "
         "Reinigungsprozesses nach und übermittelt die Analyseberichte auf Anforderung.") if auto else
        ("(2) Der Nachweis der Sauberkeit erfolgt bei Implantatkomponenten je Los, bei Instrumententeilen mindestens "
         "quartalsweise durch Restschmutzanalyse und Prüfung auf Rückstände von Kühlschmierstoff."),
        "(3) Verpackungen und Ladungsträger müssen sauber und trocken sein; Mehrweg-Ladungsträger werden vor Befüllung "
        "gereinigt.",
        "(4) Überschreitungen der Grenzwerte gelten als Qualitätsmangel im Sinne von § 13."]))
    S.append(("Produkt- und Prozessfreigabe", [
        "(1) Vor der ersten Serienlieferung neuer oder geänderter Teile führt der Lieferant eine Erstbemusterung nach "
        "VDA Band 2 durch. Die Vorlagestufe ist Stufe 2, soweit in der Bestellung nichts anderes festgelegt ist "
        "(Anlage 3).",
        "(2) Bestandteil der Vorlage sind insbesondere: Deckblatt, Maßprüfbericht aller Zeichnungsmerkmale an mindestens "
        "fünf Teilen, Werkstoffnachweis (Abnahmeprüfzeugnis 3.1), Nachweis der Prozessfähigkeit für besondere Merkmale "
        "(cpk ≥ 1,67, Vorlauf an mindestens 125 Teilen), Prozessablaufplan, Prozess-FMEA, Produktionslenkungsplan und "
        "Prüfmittelfähigkeit (§ 10).",
        "(3) Serienlieferungen sind erst nach schriftlicher Freigabe durch den Kunden zulässig. Wird die Bemusterung "
        "abgelehnt, ist sie innerhalb der vom Kunden genannten Frist mit Korrekturen erneut vorzulegen.",
        "(4) Bei einer Freigabe mit Auflagen darf der Lieferant nur im Rahmen der Auflagen und bis zu deren Erledigung "
        "liefern."]))
    S.append(("Audits", [
        "(1) Der Kunde ist berechtigt, nach Ankündigung mit einer Frist von mindestens zehn Arbeitstagen System-, Prozess- "
        "und Produktaudits beim Lieferanten durchzuführen. Bei schwerwiegenden Qualitätsproblemen kann die Frist auf "
        "zwei Arbeitstage verkürzt werden.",
        ("(2) Prozessaudits erfolgen nach VDA 6.3. Für die Bewertung gelten die Einstufungen A (≥ 90 %), B (80–89 %) und "
         "C (< 80 %). Bei Einstufung B oder C legt der Lieferant innerhalb von 30 Tagen einen Maßnahmenplan vor.") if auto else
        ("(2) Der Lieferant gewährt dem Kunden, der Benannten Stelle des Kunden und zuständigen Behörden im erforderlichen "
         "Umfang Zugang zu seinen Betriebsstätten und Aufzeichnungen; dies schließt unangekündigte Audits der Benannten "
         "Stelle nach MDR ein."),
        "(3) Der Lieferant führt jährlich Produktaudits an den Teilen des Kunden durch und dokumentiert die Ergebnisse.",
        "(4) Die Kosten eines Audits trägt jede Partei selbst. Nachaudits wegen nicht erfüllter Maßnahmen trägt der "
        "Lieferant."]))
    S.append(("Prüfplanung, besondere Merkmale und Prozessfähigkeit", [
        "(1) Der Lieferant erstellt für jede Teilenummer einen Produktionslenkungsplan mit Prüfmerkmalen, Prüfmitteln, "
        "Stichprobenumfang und Prüffrequenz und hält ihn aktuell.",
        "(2) Die besonderen Merkmale sind in der Zeichnung gekennzeichnet und in Anlage 4 aufgeführt. Sie werden zu 100 % "
        "geprüft oder mit statistischer Prozessregelung (SPC) überwacht; die Prozessfähigkeit muss dauerhaft cpk ≥ 1,33 "
        "betragen.",
        "(3) Unterschreitet ein Prozess die geforderte Fähigkeit, prüft der Lieferant zu 100 % bis zum Nachweis der "
        "Fähigkeit und informiert den Kunden.",
        "(4) Prüfergebnisse besonderer Merkmale werden je Los aufgezeichnet und gemäß § 19 aufbewahrt."]))
    S.append(("Prüfmittel und Messsystemanalyse", [
        "(1) Prüfmittel sind vor dem Einsatz auf ihre Eignung zu prüfen (Messsystemanalyse nach VDA Band 5 bzw. MSA). Für "
        "besondere Merkmale gilt eine Wiederholbarkeit von höchstens 10 % der Toleranz (%GRR).",
        "(2) Alle Prüfmittel unterliegen einer Prüfmittelüberwachung mit festgelegten Kalibrierintervallen, rückführbar "
        "auf nationale Normale.",
        "(3) Wird ein Prüfmittel außerhalb der Toleranz angetroffen, bewertet der Lieferant die seit der letzten "
        "Kalibrierung gelieferten Teile und informiert den Kunden, wenn gelieferte Teile betroffen sein können.",
        "(4) Kundeneigene Lehren werden vom Lieferanten sorgfältig verwahrt und auf Kosten des Kunden kalibriert."]))
    S.append(("Verpackung, Lagerung und Transport", [
        "(1) Die Teile sind so zu verpacken, dass Beschädigung, Korrosion und Verschmutzung während Transport und Lagerung "
        "ausgeschlossen sind. Es gelten die Verpackungsvorschriften des Kunden; fehlen solche, werden die Teile in "
        "Mehrweg-KLT bzw. Einwegkartonage mit Korrosionsschutz geliefert.",
        "(2) Teile verschiedener Teilenummern oder Indizes dürfen nicht in einer Verpackungseinheit gemischt werden.",
        "(3) Der Lieferant lagert Fertigteile und Vormaterial nach dem FIFO-Prinzip und schützt sie vor Witterung.",
        "(4) Gefahrübergang und Transport richten sich nach dem Rahmenvertrag."]))
    S.append(("Wareneingangsprüfung und Mängelrüge", [
        "(1) Der Lieferant sichert die Qualität der Teile durch seine Ausgangsprüfung. Der Kunde beschränkt seine "
        "Wareneingangsprüfung auf die Prüfung von Identität, Menge und äußerlich erkennbaren Transportschäden anhand der "
        "Lieferpapiere.",
        "(2) Insoweit genügt der Kunde seiner Untersuchungs- und Rügeobliegenheit nach § 377 HGB, wenn er offensichtliche "
        "Mängel innerhalb von zehn Arbeitstagen nach Eingang und verdeckte Mängel innerhalb von zehn Arbeitstagen nach "
        "Entdeckung anzeigt.",
        "(3) Mängelrügen erfolgen schriftlich (E-Mail genügt) an die in Anlage 1 genannte Stelle unter Angabe von "
        "Teilenummer, Lieferschein, Menge und Fehlerbeschreibung.",
        "(4) Die Parteien verzichten nicht auf weitergehende Rechte aus §§ 434 ff. BGB."]))
    S.append(("Reklamationsmanagement", [
        f"(1) Reklamationen bearbeitet der Lieferant nach der 8D-Methode. Es gelten folgende Fristen ab Eingang der "
        f"Reklamation: Sofortmaßnahmen (D3) innerhalb von {d3}, Ursachenanalyse (D4) innerhalb von {d4}, vollständiger "
        f"8D-Bericht (D8) innerhalb von {d8}. Die Wirksamkeit der Abstellmaßnahmen ist innerhalb von {eff} nachzuweisen.",
        "(2) Die Sofortmaßnahmen umfassen die Sperrung und Sortierung aller verdächtigen Teile beim Lieferanten, unterwegs "
        "und beim Kunden. Auf Wunsch des Kunden sortiert der Lieferant vor Ort oder beauftragt einen Dienstleister.",
        "(3) Fehlerteile stellt der Kunde dem Lieferanten zur Analyse zur Verfügung. Ausschussteile werden nach Absprache "
        "verschrottet oder zurückgesandt; die verschrottete Menge wird beidseitig dokumentiert.",
        "(4) Erkennt der Lieferant selbst, dass bereits ausgelieferte Teile fehlerhaft sein können, informiert er den "
        "Kunden unverzüglich, spätestens innerhalb von 24 Stunden."]))
    S.append(("Kosten bei Qualitätsmängeln", [
        "(1) Hat der Lieferant einen Mangel zu vertreten, trägt er die Kosten für Sortierung, Nacharbeit, Ersatzlieferung, "
        "Sonderfrachten und die notwendigen Aufwendungen des Kunden. Pauschalen für den Bearbeitungsaufwand ergeben sich "
        "aus Anlage 5; der Nachweis eines höheren oder geringeren Aufwands bleibt beiden Parteien vorbehalten.",
        "(2) Gutschriften für Ausschussteile werden zu dem Preis erstellt, der für die betroffene Lieferung vereinbart war.",
        "(3) Die Haftung für Folgeschäden richtet sich nach dem Rahmenvertrag und den gesetzlichen Bestimmungen."]))
    S.append(("Abweichungen und Sonderfreigaben", [
        "(1) Teile, die von der Spezifikation abweichen, dürfen nur nach vorheriger schriftlicher Sonderfreigabe des Kunden "
        "geliefert werden. Der Antrag beschreibt Abweichung, Menge, Zeitraum und Ursache.",
        "(2) Sonderfreigegebene Lieferungen sind auf Lieferschein und Warenanhänger mit der Nummer der Sonderfreigabe zu "
        "kennzeichnen.",
        "(3) Eine Sonderfreigabe entbindet den Lieferanten nicht von der Pflicht, die Ursache abzustellen."]))
    S.append(("Unterlieferanten", [
        "(1) Der Lieferant überträgt die Anforderungen dieser Vereinbarung sinngemäß auf seine Unterlieferanten, "
        "insbesondere für Spezialprozesse (Wärmebehandlung, Oberflächenbeschichtung, Passivierung, Laserbeschriftung), und "
        "überwacht deren Qualität durch Audits und Lieferantenbewertung.",
        "(2) Unterlieferanten für Spezialprozesse müssen mindestens nach DIN EN ISO 9001 zertifiziert sein" +
        (", für Wärmebehandlung und Beschichtung ist eine Bewertung nach CQI-9 bzw. CQI-11 vorzulegen." if auto else
         "; Unterlieferanten für Passivierung und Laserbeschriftung nach DIN EN ISO 13485.") ,
        "(3) Der Wechsel eines Unterlieferanten für Spezialprozesse ist nach § 4 anzeigepflichtig. Der Lieferant bleibt "
        "gegenüber dem Kunden für die Qualität der Zulieferungen verantwortlich."]))
    S.append(("Qualitätsziele und Lieferantenbewertung", [
        "(1) Ziel ist die Null-Fehler-Lieferung. Als Grenzwert für die Lieferqualität vereinbaren die Parteien " +
        ("50 ppm" if auto else "100 ppm") + " bezogen auf die in einem Kalenderjahr gelieferten Teile und eine "
        "Liefertreue von mindestens 98 %.",
        "(2) Der Kunde bewertet den Lieferanten mindestens jährlich nach Qualität, Liefertreue und Zusammenarbeit und "
        "teilt ihm das Ergebnis mit. Bei Einstufung als C-Lieferant vereinbaren die Parteien ein Entwicklungsprogramm.",
        "(3) Der Lieferant verfolgt Kennzahlen zu Ausschuss, Reklamationen und Liefertreue und legt sie auf Anforderung "
        "vor."]))
    S.append(("Notfallplanung und Liefersicherheit" if auto else "Notfallplanung, Vigilanz und Rückruf", [
        "(1) Der Lieferant unterhält Notfallpläne für den Ausfall von Schlüsselmaschinen, Energie, IT, Vormaterial und "
        "Personal und prüft sie jährlich. Lieferengpässe zeigt er unverzüglich an.",
        ("(2) Für Teile mit besonderen Merkmalen hält der Lieferant einen Sicherheitsbestand von mindestens zwei "
         "Wochenbedarfen gemäß Lieferabruf vor.") if auto else
        ("(2) Erhält der Lieferant Kenntnis von Informationen, die für ein Vorkommnis oder eine Sicherheitskorrekturmaßnahme "
         "im Feld relevant sein können, informiert er den Kunden innerhalb von 24 Stunden und unterstützt ihn bei "
         "Untersuchung und Meldung an die Behörden."),
        "(3) Bei einem Rückruf stellt der Lieferant alle Aufzeichnungen zur Rückverfolgbarkeit innerhalb von 24 Stunden "
        "bereit."]))
    S.append(("Dokumentation und Archivierung", [
        "(1) Qualitätsaufzeichnungen (Erstmusterprüfberichte, Prüfergebnisse, Werkstoffnachweise, Änderungshistorie, "
        "8D-Berichte, Auditberichte) sind " +
        ("mindestens 15 Jahre nach der letzten Lieferung der jeweiligen Teilenummer" if auto else
         "für die Lebensdauer des Medizinprodukts, mindestens jedoch 15 Jahre nach der letzten Lieferung") +
        " aufzubewahren.",
        "(2) Die Aufzeichnungen sind lesbar, vor Verlust geschützt und innerhalb von fünf Arbeitstagen auffindbar "
        "aufzubewahren; elektronische Archivierung ist zulässig.",
        "(3) Vor einer Vernichtung nach Ablauf der Frist bietet der Lieferant die Aufzeichnungen dem Kunden an."]))
    S.append(("Geheimhaltung", [
        "(1) Zeichnungen, Spezifikationen, Prüfpläne und sonstige nicht öffentliche Informationen, die die Parteien im "
        "Rahmen dieser Vereinbarung erhalten, sind vertraulich zu behandeln und nur für die Zwecke dieser Vereinbarung zu "
        "verwenden.",
        "(2) Die Pflicht gilt über das Ende der Vereinbarung hinaus fünf Jahre fort."]))
    S.append(("Laufzeit und Kündigung", [
        f"(1) Diese Vereinbarung tritt mit Wirkung zum {dd(c['gueltig_ab'])} in Kraft und gilt bis zum "
        f"{dd(c['gueltig_bis'])}. Eine Verlängerung bedarf der Schriftform.",
        "(2) Das Recht zur Kündigung aus wichtigem Grund bleibt unberührt.",
        "(3) Die Pflichten aus §§ 5, 13, 14 und 19 bestehen für alle bis zum Vertragsende gelieferten Teile fort."]))
    S.append(("Schlussbestimmungen", [
        "(1) Änderungen und Ergänzungen dieser Vereinbarung bedürfen der Schriftform. Dies gilt auch für die Aufhebung des "
        "Schriftformerfordernisses.",
        "(2) Sollte eine Bestimmung unwirksam sein oder werden, bleibt die Wirksamkeit der übrigen Bestimmungen unberührt. "
        "Die Parteien ersetzen die unwirksame Bestimmung durch eine wirksame, die ihrem wirtschaftlichen Zweck am nächsten "
        "kommt.",
        "(3) Es gilt das Recht der Bundesrepublik Deutschland. Gerichtsstand ist der im Rahmenvertrag vereinbarte."]))
    extra = {
        "Qualitätsmanagementsystem und Zertifizierung": [
            "(5) Der Lieferant führt jährlich eine Managementbewertung durch, in die Kennzahlen zu Reklamationen, Ausschuss und "
            "Liefertreue der Teile des Kunden einfließen.",
            "(6) Mitarbeiter, die qualitätsrelevante Tätigkeiten ausführen, sind für ihre Aufgaben qualifiziert; die "
            "Qualifikation wird in einer Qualifikationsmatrix dokumentiert und jährlich überprüft. Neue Mitarbeiter werden "
            "vor dem ersten Einsatz an Teilen des Kunden eingewiesen."],
        "Produkt- und Prozessfreigabe": [
            "(5) Für Teile mit Fertigungsverlagerung, nach einer Fertigungsunterbrechung von mehr als zwölf Monaten oder nach "
            "Werkzeug- bzw. Programmänderungen an besonderen Merkmalen ist eine erneute Bemusterung erforderlich.",
            "(6) Musterteile sind gesondert zu verpacken und mit dem Vermerk „Erstmuster“, Bestellnummer und Teilenummer zu "
            "kennzeichnen; sie werden mit dem Erstmusterprüfbericht an die Qualitätsstelle des Kunden geliefert.",
            "(7) Der Lieferant führt jährlich eine Requalifikation durch (Maßprüfung und Werkstoffprüfung nach "
            "Produktionslenkungsplan), deren Ergebnisse er auf Anforderung vorlegt."],
        "Prüfplanung, besondere Merkmale und Prozessfähigkeit": [
            "(5) Erstteil- und Letztteilprüfung sind bei jedem Rüstvorgang und jedem Schichtwechsel durchzuführen und zu "
            "dokumentieren. Bei Werkzeugwechseln an besonderen Merkmalen gilt eine Erstteilprüfung nach Werkzeugwechsel.",
            "(6) Die Ausgangsprüfung bestätigt je Los die Übereinstimmung mit Zeichnung und Bestellung. Prüfergebnisse "
            "werden auf Anforderung als Prüfbericht mitgeliefert."],
        "Verpackung, Lagerung und Transport": [
            "(5) Leergut des Kunden wird nur für Teile des Kunden verwendet. Fehlbestände an Leergut meldet der Lieferant "
            "rechtzeitig, damit keine Ersatzverpackung erforderlich wird; Ersatzverpackungen bedürfen der Freigabe.",
            "(6) Korrosionsschutz ist so auszulegen, dass die Teile mindestens sechs Monate ab Lieferung in geschlossenen, "
            "beheizten Räumen gelagert werden können."],
        "Reklamationsmanagement": [
            "(5) Der 8D-Bericht wird im Format des Kunden bzw. im VDA-8D-Format übermittelt. Er enthält das Team (D1), die "
            "Problembeschreibung mit Fehlerbildern (D2), die Sofortmaßnahmen mit gesperrten und sortierten Mengen (D3), die "
            "Fehlerursache für Entstehung und Nichtentdeckung (D4), die gewählten und eingeführten Abstellmaßnahmen "
            "(D5/D6), die Maßnahmen zur Vermeidung des Wiederauftretens einschließlich Aktualisierung von FMEA und "
            "Produktionslenkungsplan (D7) sowie den Abschluss (D8).",
            "(6) Abgelehnte Reklamationen begründet der Lieferant schriftlich mit Analyseergebnis. Kommt keine Einigung "
            "zustande, entscheidet ein gemeinsamer Termin der Qualitätsleitungen; auf Wunsch einer Partei wird ein "
            "unabhängiges Prüflabor beauftragt, dessen Kosten die unterliegende Partei trägt.",
            "(7) Feldausfälle werden nach der Mängelanalyse Feldschaden bzw. dem Verfahren des Kunden untersucht. Der "
            "Lieferant unterstützt den Kunden bei der Analyse von Teilen aus dem Feld mit eigenem Personal."],
        "Unterlieferanten": [
            "(4) Die zugelassenen Unterlieferanten für Spezialprozesse sind in Anlage 7 aufgeführt. Die Aufnahme weiterer "
            "Unterlieferanten erfolgt nach § 4."],
        "Qualitätsziele und Lieferantenbewertung": [
            "(4) Die Parteien führen mindestens einmal jährlich ein Qualitätsgespräch, in dem Kennzahlen, offene Reklamationen, "
            "Audits und geplante Änderungen besprochen werden. Das Ergebnis wird protokolliert.",
            "(5) Werden die Ziele nach Absatz 1 zwei Quartale in Folge verfehlt, legt der Lieferant einen Maßnahmenplan mit "
            "Verantwortlichen und Terminen vor und berichtet monatlich über den Fortschritt."],
        "Dokumentation und Archivierung": [
            "(4) Der Produktionslenkungsplan enthält mindestens die in Anlage 8 aufgeführten Angaben.",
            "(5) Bei Zeichnungsänderungen bewahrt der Lieferant die bisherigen Zeichnungsindizes mit den zugehörigen "
            "Prüfaufzeichnungen getrennt und eindeutig gekennzeichnet auf."],
    }
    S = [(t, ps + extra.get(t, [])) for t, ps in S]
    return S


def annexes(c, auto, items, para, table, sp, S, PageBreak):
    """Annexes 1–6 as flowables. items: the customer's parts (articulos rows)."""
    code = c["partner"]
    d3, d4, d8, eff = deadlines(code, auto)
    qm, ek, lo = contact_of(code, "qm"), contact_of(code, "einkauf"), contact_of(code, "logistik")
    kvqm, kvqs, kvpl, kvvt = person("kv10"), person("P1224"), person("kv08"), person("kv06")
    out = [PageBreak(), para("Anlage 1 – Ansprechpartner und Eskalationsmatrix", S["h2"]), sp(2)]
    rows = [["Funktion", "Lieferant (K&V)", "Kunde"],
            ["Qualitätsbeauftragte/r", f"{kvqm['name']}\n{kvqm['email']}\n{kvqm['tel']}", f"{qm['name']}\n{qm['email']}"],
            ["Reklamationen (operativ)", f"{kvqs['name']}\n{kvqs['email']}\n{kvqs['tel']}", f"{qm['name']}\n{qm['email']}"],
            ["Produktion / Notfall", f"{kvpl['name']}\n{kvpl['email']}\n{kvpl['tel']}", f"{lo['name']}\n{lo['email']}"],
            ["Vertrieb / Einkauf", f"{kvvt['name']}\n{kvvt['email']}", f"{ek['name']}\n{ek['email']}"]]
    out += [table(rows, [45, 62, 62], S), sp(4)]
    esc = [["Stufe", "Auslöser", "Beteiligte", "Reaktion"],
           ["0", "Einzelreklamation", "Qualitätsfachkräfte", "8D-Fristen nach § 13"],
           ["1", "Wiederholfehler oder überschrittene 8D-Frist", "Qualitätsleitung beider Seiten", "Klärungsgespräch innerhalb von 5 Arbeitstagen"],
           ["2", "Grenzwert ppm überschritten oder Bandstillstand", "Werkleitung / Geschäftsführung", "Maßnahmenplan, verschärfte Ausgangsprüfung (CS1)"],
           ["3", "Keine Verbesserung nach Stufe 2", "Geschäftsführung, Einkauf", "Third-Party-Sortierung (CS2), Neuvergabe möglich"]]
    out += [para("Eskalationsstufen", S["h"]), table(esc, [12, 52, 45, 60], S), PageBreak()]
    out += [para("Anlage 2 – Fristen im Reklamationsfall", S["h2"]), sp(2),
            table([["Schritt", "Inhalt", "Frist ab Eingang"],
                   ["Eingangsbestätigung", "Bestätigung der Reklamation per E-Mail", "4 Stunden (Arbeitstag)"],
                   ["D3", "Sofortmaßnahmen, Sortierung, Bestandssperre", d3],
                   ["D4", "Ursachenanalyse (5-Why, Ishikawa)", d4],
                   ["D5/D6", "Abstellmaßnahmen festgelegt und eingeführt", d8],
                   ["D8", "Vollständiger 8D-Bericht, Abschluss", d8],
                   ["Wirksamkeit", "Nachweis über drei fehlerfreie Lieferungen", eff]], [30, 90, 50], S), sp(6)]
    out += [para("Anlage 3 – Vorlagestufen und Vorlageumfang (nach VDA Band 2)", S["h2"]), sp(2)]
    elems = [("Deckblatt Erstmusterprüfbericht", "V", "V", "V"), ("Maßprüfbericht (alle Merkmale)", "–", "V", "V"),
             ("Werkstoffnachweis 3.1", "–", "V", "V"), ("Prozessfähigkeit besondere Merkmale", "–", "V", "V"),
             ("Prüfmittelfähigkeit (MSA)", "–", "H", "V"), ("Prozessablaufplan", "–", "H", "V"),
             ("Prozess-FMEA", "–", "H", "V"), ("Produktionslenkungsplan", "–", "H", "V"),
             ("Technische Sauberkeit / Reinigungsnachweis", "–", "V", "V"), ("Muster (Anzahl nach Bestellung)", "V", "V", "V"),
             ("Konformitätsbestätigung REACH/RoHS", "H", "V", "V"), ("IMDS-Eintrag" if auto else "Biokompatibilität Werkstoff (ISO 10993)", "–", "V", "V")]
    out += [table([["Element", "Stufe 1", "Stufe 2", "Stufe 3"]] + [list(e) for e in elems], [90, 26, 26, 26], S),
            para("V = vorlegen, H = beim Lieferanten hinterlegen, – = nicht erforderlich. Standard ist Stufe 2.", S["s"]),
            PageBreak()]
    out += [para("Anlage 4 – Teileumfang und besondere Merkmale", S["h2"]),
            para("Die Liste wird bei Aufnahme neuer Teile durch den Kunden fortgeschrieben; maßgeblich ist die jeweils freigegebene "
                 "Zeichnung.", S["n"]), sp(2)]
    feat = {"SG": "Ø Dichtsitz, Rundlauf, Gewinde", "VG": "Ø Ventilbohrung, Querbohrung gratfrei, Rauheit Ra",
            "WB": "Ø Lagersitz h6, Rundlauf, Härte", "MT": "Maße Funktionsflächen, Oberfläche Ra, Passivschicht",
            "MS": "Gewinde, Dichtfläche, Pb-Gehalt"}
    rows = [["K&V-Nr.", "Teilenr. Kunde", "Index", "Bezeichnung", "Besondere Merkmale"]]
    for a in items[:40]:
        rows.append([a["artikel"], a["kunden_teilenr"], a["zeichnungsrevision"], a["bezeichnung"], feat.get(a["familie"], "lt. Zeichnung")])
    out += [table(rows, [24, 30, 12, 48, 56], S), PageBreak()]
    out += [para("Anlage 5 – Pauschalen bei Qualitätsmängeln", S["h2"]), sp(2),
            table([["Position", "Pauschale"],
                   ["Bearbeitung einer Reklamation (administrativ)", "150,00 € je Reklamation"],
                   ["Sortierung durch den Kunden", "48,00 € je angefangene Stunde"],
                   ["Wiederholte Reklamation desselben Fehlers innerhalb von 12 Monaten", "300,00 € je Reklamation"],
                   ["Sonderfracht durch Verschulden des Lieferanten", "nach Aufwand"],
                   ["Third-Party-Sortierung (Eskalationsstufe 3)", "nach Aufwand des Dienstleisters"]], [110, 60], S), sp(6),
            para("Anlage 6 – Kennzeichnung der Ladeeinheiten", S["h2"]), sp(2),
            table([["Feld", "Inhalt"],
                   ["Lieferant", "Kleinert & Vogt Präzisionsteile GmbH, Lieferantennummer beim Kunden"],
                   ["Teilenummer / Index", "Teilenummer des Kunden mit Zeichnungsindex"],
                   ["Menge", "Stückzahl je Ladeeinheit"],
                   ["Lieferschein", "SAP-Lieferscheinnummer"],
                   ["Charge / Los", "Fertigungslos mit Verweis auf Schmelze"],
                   ["Herstelldatum", "TT.MM.JJJJ"],
                   ["Code", "Code 128 bzw. DataMatrix mit Teilenummer, Menge, Charge" if auto else "DataMatrix (UDI-PI) soweit gefordert"]],
                  [50, 120], S)]
    from .base import V
    procs = [x for x in V.proveedores if x["gruppe"] == "prozesse"]
    what = {"Härterei": "Wärmebehandlung (Vergüten, Einsatzhärten)", "Galvano": "Galvanik (Verzinken, Eloxieren)",
            "Passivierung": "Passivieren nach ASTM A967", "Schleiferei": "Rund- und Flachschleifen",
            "Laser": "Laserbeschriftung (UDI)", "Gleitschleif": "Gleitschleifen / Entgraten", "Strahl": "Strahlen",
            "Lohnhärterei": "Wärmebehandlung"}
    rows = [["Unterlieferant", "Ort", "Prozess"]]
    for x in procs:
        pr = next((v for k, v in what.items() if k in x["name"]), "Fremdbearbeitung")
        if not auto and pr.startswith("Wärme"):
            continue
        rows.append([x["name"], x["ort"], pr])
    out += [PageBreak(), para("Anlage 7 – Zugelassene Unterlieferanten für Spezialprozesse", S["h2"]), sp(2),
            table(rows, [60, 45, 65], S), sp(6),
            para("Anlage 8 – Mindestinhalt des Produktionslenkungsplans", S["h2"]), sp(2),
            table([["Nr.", "Inhalt"],
                   ["1", "Teilenummer, Index, Bezeichnung, Werkstoff"], ["2", "Arbeitsgang und Maschine bzw. Arbeitsplatz"],
                   ["3", "Produkt- und Prozessmerkmale mit Kennzeichnung der besonderen Merkmale"],
                   ["4", "Spezifikation und Toleranz"], ["5", "Prüfmittel mit Prüfmittelnummer"],
                   ["6", "Stichprobenumfang und Prüffrequenz"], ["7", "Lenkungsmethode (SPC, 100-%-Prüfung, Erstteilprüfung)"],
                   ["8", "Reaktionsplan bei Abweichung"], ["9", "Verantwortliche Stelle"],
                   ["10", "Bezug zur Prozess-FMEA (Fehlerfolge, Bewertung)"], ["11", "Änderungsstand und Freigabe"],
                   ["12", "Verpackung, Kennzeichnung und Ausgangsprüfung"]], [12, 158], S)]
    if auto:
        title = "Anlage 9 – Übersicht kundenspezifischer Anforderungen (CSR)"
        rows = [["Thema", "Anforderung des Kunden", "Bezug"],
                ["Lieferantenportal", "Reklamationen, 8D und Lieferantenbewertung werden über das Portal des Kunden abgewickelt", "§§ 13, 17"],
                ["IMDS", "Materialdaten je Teilenummer vor Erstbemusterung im IMDS", "§ 7, Anlage 3"],
                ["Besondere Merkmale", "Kennzeichnung nach Zeichnungssymbolik des Kunden (CC/SC)", "§ 9, Anlage 4"],
                ["Fähigkeit", "cmk ≥ 1,67 Maschinenfähigkeit, cpk ≥ 1,33 Serie", "§ 9"],
                ["Requalifikation", "Jährlich, Bericht auf Anforderung", "§ 7 (7)"],
                ["Notfallplan", "Jährliche Überprüfung, Ansprechpartner 24/7", "§ 18"],
                ["Sauberkeit", "Restschmutzanalyse nach VDA 19.1, Grenzwerte lt. Zeichnung", "§ 6"],
                ["Eskalation", "CS1 / CS2 nach Eskalationsmatrix", "Anlage 1"],
                ["Software / Programme", "Änderungen an NC-Programmen besonderer Merkmale anzeigepflichtig", "§ 4"],
                ["Konfliktmineralien", "Jährliche Erklärung (CMRT)", "–"],
                ["REACH / RoHS", "Erklärung je Teilenummer, Meldung SVHC > 0,1 %", "Anlage 3"]]
    else:
        title = "Anlage 9 – Anforderungen an Zulieferer nach MDR und ISO 13485"
        rows = [["Thema", "Anforderung", "Bezug"],
                ["Kritischer Zulieferer", "Der Kunde stuft den Lieferanten als kritischen Zulieferer ein", "§ 8"],
                ["Unangekündigte Audits", "Zugang für die Benannte Stelle des Kunden", "§ 8 (2)"],
                ["Rückverfolgbarkeit", "Bis zur Schmelze, Aufbewahrung Lebensdauer + 15 Jahre", "§§ 5, 19"],
                ["UDI", "Lasermarkierung der UDI-DataMatrix nach Vorgabe des Kunden", "§ 5 (3)"],
                ["Reinigung", "Validierter Reinigungsprozess, Revalidierung nach Änderung", "§ 6"],
                ["Passivierung", "Nach ASTM A967, Nachweis je Los", "§ 6"],
                ["Biokompatibilität", "Nur freigegebene Werkstoffe (1.4305, 1.4404, Titan Grade 5)", "Anlage 3"],
                ["Risikomanagement", "Beitrag zur Risikoanalyse des Kunden (ISO 14971) bei Änderungen", "§ 4"],
                ["Vigilanz", "Meldung relevanter Informationen innerhalb von 24 Stunden", "§ 18"],
                ["Zertifikat", "Gültiges ISO-13485-Zertifikat, Ablauf sofort melden", "§ 3"],
                ["Schulung", "Hygiene- und Sauberkeitsschulung der Mitarbeiter in Reinigung/Verpackung", "§ 3 (6)"]]
    out += [PageBreak(), para(title, S["h2"]), sp(2), table(rows, [38, 105, 27], S)]
    return out


def toc(secs, para, S, sp):
    """Inhaltsverzeichnis as real QSVs have it."""
    lines = [f"§ {i}  {t}" for i, (t, _) in enumerate(secs, 1)] + [f"§ {len(secs) + 1}  Anlagen"]
    return [para("Inhalt", S["h"]), para("\n".join(lines), S["n"]), sp(4)]
