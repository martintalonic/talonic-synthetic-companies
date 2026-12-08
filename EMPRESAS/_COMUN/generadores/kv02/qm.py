"""SharePoint/Qualitätsmanagement: 8D reports (complaints) and first-article inspection reports (EMPB, VDA Band 2;
PPAP in English for Brno Precision).

Interfaces (bytes identical to the archived files):
    report_8d_attachment(nr)  -> (filename, bytes, mime)
    empb_attachment(nr)       -> list of (filename, bytes, mime)   (two files when a resubmission was needed)
"""
import re
from functools import lru_cache

import docs
from docs import mm, P, table, Spacer, PageBreak, KeepTogether

from .base import (V, IDX, out, rel, register, KV, D, TD, pd, dd, de, qty, rng, hnum, person, cust, contact_of,
                   add_bd, END)
from . import base
from .qm_common import save, kv_small_head

PDF = "application/pdf"
DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _art(a):
    return IDX()["art"].get(a, {})


def _kv_supplier_no(code):
    return f"{7 if code in ('C1', 'C2', 'C3') else 3}{hnum('lnr', code, mod=90000) + 10000}"


# ---------------------------------------------------------------- 8D content
def _team(r):
    lead = person(r["bearbeiter"])
    c = cust(r["kunde"])
    mem = [(lead["name"], lead["title"] + " (Teamleiter)")]
    f = r["fehler"]
    if "Verpackung" in f:
        mem.append((person("kv11")["name"], person("kv11")["title"]))
    else:
        mem.append((person("kv09")["name"], person("kv09")["title"]))
    if r["bearbeiter"] != "kv10":
        mem.append((person("kv10")["name"], person("kv10")["title"]))
    else:
        mem.append((person("P1224")["name"], person("P1224")["title"]))
    if "Restschmutz" in f or "Maß" in f or "Gewinde" in f:
        mem.append((person("P1098")["name"], person("P1098")["title"]))
    if "Revision" in f:
        mem.append((person("kv15")["name"], person("kv15")["title"]))
    if "Härte" in f:
        mem.append((person("kv05")["name"], person("kv05")["title"] + " (Lieferant Härterei)"))
    if c["key_account"]:
        mem.append((person(c["key_account"])["name"], person(c["key_account"])["title"]))
    return mem


def _content(r):
    """Text of D2-D8 by defect type; outcome 'abgelehnt' means the analysis found no fault at K&V."""
    rr = rng("8d", r["nr"])
    a = _art(r["artikel"])
    bez = a.get("bezeichnung", "Drehteil")
    f = r["fehler"]
    n = int(r["menge_betroffen"])
    mach = rr.choice(["Index G220 (M14)", "Index C200 (M09)", "Traub TNL20 (M21)", "DMG Mori NLX 2500 (M04)",
                      "Citizen L32 (M17)", "Hermle C32 (F03)"])
    rej = r["ergebnis"] == "abgelehnt"
    if f.startswith("Grat an Querbohrung"):
        hessler = r["nr"] == "8D-2025-007"
        d2 = (f"Bei der Montage bzw. Dichtheitsprüfung beim Kunden wurden an der Querbohrung Ø3 mm zur Längsbohrung des "
              f"Teils {bez} lose bzw. anhaftende Grate festgestellt. Betroffen: {qty(n)} Teile aus Lieferschein "
              f"{r['lieferschein']}" + (" (Fertigungscharge KW 19)." if hessler else "."))
        d3 = ["Sperrung aller Bestände bei K&V (Fertigware, Versandbereich) am Tag der Meldung",
              f"100-%-Sortierung mit Endoskop beim Kunden durch K&V-Mitarbeiter ({'zwei' if n > 500 else 'ein'} Mitarbeiter vor Ort)",
              "Kennzeichnung der nachfolgenden Lieferungen mit grünem Punkt (\"geprüft 8D\")"]
        if hessler:
            d3.append(f"Die {qty(n)} Teile der Charge wurden in Abstimmung mit dem Kunden verschrottet (Verschrottungsnachweis liegt vor)")
        d4o = (f"Verschlissener Rückwärtsentgrater auf {mach}. Die Standzeit des Werkzeugs war nach dem Wechsel auf einen neuen "
               "Werkzeugtyp nicht in der Werkzeugverwaltung hinterlegt; das Werkzeug wurde erst bei sichtbarem Ausbruch getauscht.")
        d4n = ("Die Sichtprüfung (5 Teile je 2 Stunden) erfasst die Innenkante der Querbohrung nicht; im Prüfplan war keine "
               "Endoskopprüfung vorgesehen.")
        why = ["Warum Grat? – Entgratwerkzeug schneidet nicht mehr sauber.", "Warum? – Schneide verschlissen.",
               "Warum? – Werkzeug über die zulässige Standzeit eingesetzt.", "Warum? – Standzeit für neuen Werkzeugtyp nicht hinterlegt.",
               "Warum? – Freigabeprozess für neue Werkzeuge ohne Pflichtfeld Standzeit."]
        d5 = ["Standzeit Rückwärtsentgrater auf 2.500 Teile festgelegt und in der Werkzeugverwaltung hinterlegt",
              "Zusätzlicher Arbeitsgang Bürstentgraten der Querbohrung", "Endoskopprüfung 5 Teile je Stunde für 3 Monate, danach je Schicht"]
        d7 = ["Prozess-FMEA (Fehlerfolge Leckage) und Prüfplan aktualisiert", "Werkzeugfreigabe: Pflichtfeld Standzeit",
              "Übertragung auf alle Teile mit Querbohrungen (Lessons Learned, 23 Teilenummern)"]
    elif f.startswith("Restschmutz"):
        d2 = (f"Bei der Sauberkeitsprüfung nach VDA 19.1 beim Kunden wurde die zulässige Partikelbelastung überschritten "
              f"(größtes metallisches Partikel {rr.randint(620, 980)} µm, zulässig 600 µm). Betroffen: {qty(n)} Teile, LS {r['lieferschein']}.")
        d3 = ["Sperrung Fertigware und Nachreinigung in der Kammerreinigungsanlage", "Restschmutzanalyse an 3 Teilen je Los vor Versand"]
        if rej:
            d4o = ("Die Rückstellmuster des Loses lagen bei der Analyse im K&V-Labor deutlich unter dem Grenzwert. Die Teile wurden "
                   "beim Kunden in offenen Gitterboxen zwischengelagert; die gefundenen Partikel stammen nicht aus der Bearbeitung "
                   "(Aluminiumspäne, K&V bearbeitet das Teil aus Edelstahl).")
            d4n = "Nicht zutreffend."
            why = ["Warum Partikel? – Verschmutzung nach Wareneingang beim Kunden.", "Warum? – Lagerung ohne Abdeckung neben der eigenen Alu-Fertigung."]
            d5 = ["Keine Maßnahme bei K&V erforderlich; Empfehlung an Kunden: Lagerung in geschlossenen KLT"]
            d7 = ["Verpackungsvorschrift mit Kunde abgestimmt (Deckel für KLT)"]
        else:
            d4o = "Verstopfter Filter in der Reinigungsanlage (Bad 2), Wechselintervall überschritten."
            d4n = "Restschmutzanalyse nur quartalsweise statt je Los für dieses sauberkeitskritische Teil."
            why = ["Warum Partikel? – Reinigungswirkung unzureichend.", "Warum? – Filter Bad 2 verstopft.",
                   "Warum? – Wechselintervall nach Mengen statt nach Druckdifferenz."]
            d5 = ["Druckdifferenzüberwachung am Filter mit Alarm", "Restschmutzanalyse je Los für sauberkeitskritische Teile"]
            d7 = ["Wartungsplan Reinigungsanlage geändert", "Kennzeichnung sauberkeitskritischer Teile im Arbeitsplan"]
    elif f.startswith("Maß"):
        merk = rr.choice(["Ø12 H7 Bohrung", "Länge 48 ±0,05", "Ø8 h6 Lagersitz", "Einstichbreite 2,2 +0,1"])
        d2 = (f"Merkmal \"{merk}\" außerhalb der Toleranz (Kundenmessung). Betroffen: {qty(n)} Teile aus LS {r['lieferschein']}.")
        d3 = ["Sperrung Bestände, 100-%-Prüfung des Merkmals mit Lehre", "Nachmessung Rückstellmuster im Messraum"]
        if rej:
            d4o = ("Die Nachmessung im K&V-Messraum (klimatisiert, Zeiss Contura) ergab alle Werte in Toleranz. Ursache der "
                   "Abweichung ist die Messung beim Kunden bei ca. 31 °C Hallentemperatur ohne Temperaturkompensation. Gegenmessung "
                   "mit dem Kunden am gleichen Teil bestätigt.")
            d4n = "Nicht zutreffend."
            why = ["Warum außer Toleranz gemessen? – Messung beim Kunden temperaturabhängig.", "Warum? – Keine Messraumbedingungen."]
            d5 = ["Keine Korrekturmaßnahme bei K&V; Messprotokoll an Kunden übergeben"]
            d7 = ["Abstimmung der Messbedingungen in der QSV vorgeschlagen"]
        else:
            d4o = f"Werkzeugkorrektur nach Schneidplattenwechsel auf {mach} falsch eingegeben (Vorzeichenfehler)."
            d4n = "Erstteilprüfung nach Werkzeugwechsel nicht dokumentiert, nächste Stichprobe erst nach 2 Stunden."
            why = ["Warum Maß falsch? – Falsche Werkzeugkorrektur.", "Warum? – Manuelle Eingabe ohne Plausibilitätsprüfung.",
                   "Warum? – Keine Erstteilfreigabe nach Werkzeugwechsel gefordert."]
            d5 = ["Erstteilprüfung nach jedem Werkzeugwechsel mit Freigabe durch Schichtleiter", "Grenzwerte für Korrekturen in der Steuerung"]
            d7 = ["Arbeitsanweisung Werkzeugwechsel überarbeitet", "Schulung aller Einrichter (Teilnehmerliste)"]
    elif f.startswith("Korrosion"):
        d2 = (f"Korrosionsspuren (Flugrost) an {qty(n)} Teilen aus LS {r['lieferschein']}; Verpackung (Karton/KLT-Deckel) beim "
              "Wareneingang beschädigt bzw. durchfeuchtet.")
        d3 = ["Sperrung Restbestand, Sichtprüfung aller Teile im Lager", "Neuverpackung mit VCI-Folie und Trockenmittel"]
        if rej:
            d4o = ("Lieferung wurde beim Kunden laut Wareneingangsbeleg 9 Tage im Außenbereich zwischengelagert. Bei Übergabe an den "
                   "Spediteur war die Verpackung unbeschädigt (Fotodokumentation Versand).")
            d4n = "Nicht zutreffend."
            why = ["Warum Korrosion? – Feuchtigkeit in der Verpackung.", "Warum? – Lagerung im Freien beim Kunden."]
            d5 = ["Keine Maßnahme bei K&V; Fotos und Versandprotokoll an Kunden übergeben"]
            d7 = ["Fotodokumentation bei Versand für diesen Kunden beibehalten"]
        else:
            d4o = "Konservierung (Korrosionsschutzöl) bei diesem Teil nicht im Arbeitsplan vorgesehen; Transportschaden am Karton."
            d4n = "Verpackungsvorschrift ohne VCI-Schutz für Lieferungen mit Umschlag beim Spediteur."
            why = ["Warum Korrosion? – Kein Korrosionsschutz.", "Warum? – Konservierung nicht im Arbeitsplan.",
                   "Warum? – Verpackungsvorschrift nicht auf Transportdauer abgestimmt."]
            d5 = ["Konservierung und VCI-Beutel in Arbeitsplan aufgenommen", "Kantenschutz für Kartons"]
            d7 = ["Verpackungsvorschriften für 41 Teilenummern überarbeitet"]
    elif f.startswith("Gewinde"):
        g = rr.choice(["M12x1", "M18x1,5", "G1/4", "M8"])
        d2 = f"Gewinde {g} nicht lehrenhaltig (Gutlehrdorn geht nicht durch). Betroffen: {qty(n)} Teile, LS {r['lieferschein']}."
        d3 = ["Sperrung, 100-%-Prüfung mit Gewindelehrdorn Gut/Ausschuss", "Austausch der Lehre an der Maschine"]
        d4o = f"Gewindeformer auf {mach} verschlissen; Kühlschmierstoffkonzentration zu niedrig (4,1 % statt 6–8 %)."
        d4n = "Lehrenprüfung nur am Losanfang; Lehre an der Maschine selbst verschlissen (Kalibrierung überfällig)."
        why = ["Warum nicht lehrenhaltig? – Gewinde zu eng geformt.", "Warum? – Werkzeugverschleiß.",
               "Warum? – Schmierung unzureichend.", "Warum? – KSS-Konzentration nicht täglich geprüft."]
        d5 = ["Tägliche KSS-Konzentrationsmessung mit Refraktometer", "Lehrenprüfung je 200 Teile", "Lehre neu kalibriert"]
        d7 = ["Prüfmittelüberwachung: Erinnerung 14 Tage vor Kalibrierfälligkeit"]
    elif f.startswith("Falsche Zeichnungsrevision"):
        d2 = (f"Geliefert wurde Revision {chr(ord(a.get('zeichnungsrevision', 'C')) - 1)} statt der gültigen Revision "
              f"{a.get('zeichnungsrevision', 'C')} (geändertes Merkmal: Fase/Einstich). Betroffen: {qty(n)} Teile, LS {r['lieferschein']}.")
        d3 = ["Rückruf/Sperrung der Teile beim Kunden und bei K&V", "Prüfung aller offenen Aufträge auf Zeichnungsstand"]
        d4o = "Änderungsmitteilung des Kunden ging per E-Mail an den Vertrieb; im Arbeitsplan blieb die alte Zeichnung hinterlegt."
        d4n = "Abgleich Zeichnungsindex Auftrag/Arbeitsplan bei Auftragsfreigabe nicht systematisch."
        why = ["Warum alte Revision? – Arbeitsplan nicht aktualisiert.", "Warum? – Änderungsmitteilung nicht an Konstruktion weitergeleitet.",
               "Warum? – Kein definierter Eingangskanal für Zeichnungsänderungen."]
        d5 = ["Zentrales Postfach für Zeichnungsänderungen (zeichnungen@)", "Pflichtfeld Zeichnungsindex im SAP-Fertigungsauftrag"]
        d7 = ["Prozessbeschreibung Änderungswesen überarbeitet"]
    elif f.startswith("Härte"):
        d2 = f"Härte außerhalb Spezifikation (gemessen {rr.randint(27, 30)} HRC, gefordert 32–38 HRC). Betroffen: {qty(n)} Teile."
        d3 = ["Sperrung, Härteprüfung Stichprobe je Charge", "Rückfrage beim Härtedienstleister, Chargenprotokoll angefordert"]
        if rej:
            d4o = ("Härteprüfung im K&V-Labor und Chargenprotokoll der Härterei zeigen 34–36 HRC. Die Kundenmessung erfolgte an "
                   "der entkohlten Randzone ohne Abtrag; mit Vorbereitung nach Prüfvorschrift liegen alle Werte in Spezifikation.")
            d4n = "Nicht zutreffend."
            why = ["Warum zu weich gemessen? – Messung in der Randzone."]
            d5 = ["Keine Maßnahme; Prüfprotokoll mit Messstellen an Kunden"]
            d7 = ["Messstelle in Zeichnung/QSV präzisieren (Vorschlag an Kunden)"]
        else:
            d4o = "Fremdvergebene Wärmebehandlung: Anlassen bei zu hoher Temperatur (Ofenregelung defekt beim Lieferanten)."
            d4n = "Wareneingangsprüfung Härte nur mit Lieferanten-Prüfprotokoll, keine eigene Stichprobe."
            why = ["Warum zu weich? – Anlasstemperatur zu hoch.", "Warum? – Regelung Ofen beim Lieferanten defekt."]
            d5 = ["Eigene Härteprüfung im Wareneingang (3 Teile je Charge)", "8D vom Lieferanten angefordert"]
            d7 = ["Lieferantenbewertung angepasst"]
    else:  # Oberfläche
        d2 = f"Kratzer/Druckstellen an Funktionsflächen. Betroffen: {qty(n)} Teile, LS {r['lieferschein']}."
        d3 = ["Sperrung und Sichtprüfung aller Bestände unter Lupe", "Teile einzeln in Trennlagen verpackt"]
        if rej:
            d4o = ("Die Beschädigungen entstehen beim Schüttgutverfahren im Kundenwerk (Zuführung). Rückstellmuster und "
                   "Versandfotos ohne Befund.")
            d4n = "Nicht zutreffend."
            why = ["Warum Kratzer? – Mechanische Beschädigung nach Anlieferung."]
            d5 = ["Keine Maßnahme bei K&V"]
            d7 = ["Hinweis auf Handhabung im Lieferantenportal des Kunden"]
        else:
            d4o = "Teile fallen am Teileauswurf ungebremst in den Behälter; Rutsche ohne Dämpfung."
            d4n = "Sichtprüfung im Prüfplan ohne Grenzmuster."
            why = ["Warum Kratzer? – Teile schlagen aneinander.", "Warum? – Auswurf ohne Dämpfung."]
            d5 = ["Teileauswurf mit Kunststoffauskleidung und Bremsrutsche", "Grenzmuster am Arbeitsplatz"]
            d7 = ["Übertragung auf baugleiche Maschinen"]
    return dict(d2=d2, d3=d3, d4o=d4o, d4n=d4n, why=why, d5=d5, d7=d7, rej=rej, bez=bez)


def _dates(r):
    d0 = pd(r["datum"])
    end = pd(r["abgeschlossen"]) if r["abgeschlossen"] else None
    d3 = add_bd(d0, 1)
    d4 = add_bd(d0, 5 + hnum("d4", r["nr"], mod=5))
    d5 = add_bd(d4, 3)
    d6 = add_bd(d5, 5 + hnum("d6", r["nr"], mod=5))
    if end and d6 > end:
        d6 = end
    return d0, d3, d4, d5, d6, end


def _sections_8d(r):
    c = cust(r["kunde"])
    k = _content(r)
    d0, d3, d4, d5, d6, end = _dates(r)
    cc = contact_of(r["kunde"], "qm")
    kref = f"{c['kurzname'][:3].upper()}-Q{pd(r['datum']).year % 100}-{hnum('qref', r['nr'], mod=90000) + 10000}"
    head = [("8D-Nr.", r["nr"]), ("Reklamation Kunde", kref), ("Kunde", c["name"]), ("Ansprechpartner Kunde", cc["name"]),
            ("Teil", f"{k['bez']} · Sachnr. {r['kunden_teilenr']} · {r['artikel']}"),
            ("Lieferschein", r["lieferschein"]), ("Menge betroffen", qty(r["menge_betroffen"], "Stk")),
            ("Eröffnet", dd(d0)), ("Status", f"abgeschlossen am {dd(end)}" if end else "offen (D7 in Bearbeitung)")]
    sec = []
    sec.append(("D1 Team", ("table", ["Name", "Funktion"], [[a, b] for a, b in _team(r)])))
    sec.append(("D2 Problembeschreibung", ("p", k["d2"] + f" Fehlerbild laut Kundenmeldung {kref} vom {dd(d0)}; Fotos im Anhang der Meldung.")))
    sec.append((f"D3 Sofortmaßnahmen (umgesetzt {dd(d3)})", ("bullets", k["d3"])))
    sec.append((f"D4 Ursachenanalyse ({dd(d4)})", ("multi", [("p", "Methode: Ishikawa (Mensch, Maschine, Methode, Material, Messung, Mitwelt) und 5-Why."),
                                                            ("b", "Ursache Entstehung"), ("p", k["d4o"]),
                                                            ("b", "Ursache Nichterkennung"), ("p", k["d4n"]),
                                                            ("b", "5-Why"), ("numbers", k["why"])])))
    if k["rej"]:
        sec.append(("D5/D6 Abstellmaßnahmen", ("p", "Die Analyse ergibt keinen Fehler im Verantwortungsbereich von K&V. "
                                                     "Die Reklamation wird nicht anerkannt. " + " ".join(k["d5"]) + ".")))
    else:
        sec.append((f"D5 Abstellmaßnahmen (festgelegt {dd(d5)})", ("bullets", k["d5"])))
        sec.append((f"D6 Wirksamkeitsprüfung ({dd(d6)})", ("p", "Wirksamkeit über drei aufeinanderfolgende Lieferlose ohne Befund "
                                                                "nachgewiesen; Prüfergebnisse im CAQ abgelegt.")))
    sec.append(("D7 Vorbeugemaßnahmen", ("bullets", k["d7"])))
    if r["ergebnis"] == "Gutschrift":
        kost = f"Kostenregelung: Gutschrift der betroffenen Teile, Beleg {r['gutschrift']}."
    elif r["ergebnis"] == "Ersatzlieferung":
        kost = f"Kostenregelung: kostenlose Ersatzlieferung mit Lieferschein {r['ersatzlieferung']}."
    else:
        kost = "Reklamation nicht anerkannt; keine Gutschrift. Ergebnis mit dem Kunden besprochen."
    if end:
        sec.append((f"D8 Abschluss ({dd(end)})", ("p", f"{kost} Das Team wurde über den Abschluss informiert. "
                                                     f"8D-Bericht an {cc['name']} übermittelt.")))
    else:
        sec.append(("D8 Abschluss", ("p", "Noch offen.")))
    return head, sec


def _render_8d_pdf(r):
    head, sec = _sections_8d(r)
    S = docs.styles(8.5)
    st = [P(f"8D-Report {r['nr']}", "h1", S), table([[a, b] for a, b in head], [42 * mm, 138 * mm], header=False, font_size=8)]
    for title, (kind, *body) in sec:
        st.append(P(title, "h3", S))
        st += _flow(kind, body, S)
    lead = person(r["bearbeiter"])
    st += [Spacer(1, 6 * mm), table([[P(f"Erstellt: {lead['name']}", "s", S), docs.Signature(("8d", r["nr"]), w=38 * mm),
                                      P(f"Freigabe QM: {person('kv10')['name']}", "s", S)]],
                                    [60 * mm, 55 * mm, 65 * mm], header=False, grid=False)]
    return docs.pdf_bytes(st, title=f"8D {r['nr']}", author=lead["name"], creator="Microsoft Word",
                          on_page=kv_small_head("8D-Report", "QM-FB-08 · Rev. 4"), margins=(15, 15, 30, 18),
                          page_numbers="Seite {p} von {n}")


def _flow(kind, body, S):
    if kind == "p":
        return [P(body[0], "j", S)]
    if kind == "b":
        return [P(body[0], "b", S)]
    if kind in ("bullets", "numbers"):
        return [P(("• " if kind == "bullets" else f"{i + 1}. ") + t, "n", S) for i, t in enumerate(body[0])]
    if kind == "table":
        return [table([body[0]] + body[1], [70 * mm, 110 * mm], font_size=8)]
    if kind == "multi":
        out_ = []
        for k2, *b2 in body[0]:
            out_ += _flow(k2, b2, S)
        return out_
    return []


def _render_8d_docx(r):
    head, sec = _sections_8d(r)
    blocks = [("h1", f"8D-Report {r['nr']}"), ("meta", f"{KV['name']} · Qualitätsmanagement · Formblatt QM-FB-08 Rev. 4"),
              ("kv", head)]

    def add(kind, body):
        if kind == "p":
            blocks.append(("p", body[0]))
        elif kind == "b":
            blocks.append(("b", body[0]))
        elif kind in ("bullets", "numbers"):
            blocks.append((kind, body[0]))
        elif kind == "table":
            blocks.append(("table", body[0], body[1]))
        elif kind == "multi":
            for k2, *b2 in body[0]:
                add(k2, b2)
    for title, (kind, *body) in sec:
        blocks.append(("h2", title))
        add(kind, body)
    lead = person(r["bearbeiter"])
    end = r["abgeschlossen"] or r["datum"]
    return docs.docx_bytes(blocks, title=f"8D {r['nr']}", author=lead["name"], when=pd(end))


def _is_docx(nr):
    return nr != "8D-2025-007" and hnum("8dfmt", nr, mod=3) == 0


@lru_cache(None)
def report_8d_attachment(nr):
    r = next(x for x in V.reclamaciones_8d if x["nr"] == nr)
    c = cust(r["kunde"])
    short = c["kurzname"].split()[0]
    if nr == "8D-2025-007":
        return f"8D-2025-007 Hessler Grat Querbohrung.pdf", _render_8d_pdf(r), PDF
    v = hnum("8dfn", nr, mod=4)
    if _is_docx(nr):
        fn = [f"8D_{nr}_{short}.docx", f"8D Report {nr} Rev2.docx", f"{nr} {short} 8D.docx", f"8D_{nr}_{short}.docx"][v]
        return fn, _render_8d_docx(r), DOCX
    fn = [f"{nr} 8D-Report final.pdf", f"8D_{nr}_{short}.pdf", f"8D-Report {nr} {short}.pdf", f"{nr}_{short}_8D_abgeschlossen.pdf"][v]
    if not r["abgeschlossen"]:
        fn = f"{nr} 8D-Report Zwischenstand.pdf"
    return fn, _render_8d_pdf(r), PDF


# ---------------------------------------------------------------- first-article inspection
def _dims(a):
    """Characteristics (Merkmal, nominal, upper, lower) for a part, by family and the dimensions in its name."""
    rr = rng("dims", a["artikel"])
    fam = a["familie"]
    nums = [float(x.replace(",", ".")) for x in re.findall(r"Ø\s?(\d+(?:,\d+)?)|x\s?(\d+)", a["bezeichnung"]) for x in x if x]
    D_ = nums[0] if nums else rr.choice([12, 16, 18, 22, 25])
    L_ = nums[1] if len(nums) > 1 else rr.choice([28, 35, 42, 48, 60])
    ch = []
    if fam == "SG":
        ch = [("Außen-Ø", D_, 0, -0.05), ("Gesamtlänge", L_, 0.1, -0.1), ("Gewinde M12x1-6g", None, None, None),
              ("Innen-Ø Sensoraufnahme", round(D_ * .55, 1), 0.021, 0), ("Tiefe Bohrung", round(L_ * .7, 1), 0.1, 0),
              ("Einstich Breite (O-Ring)", 2.2, 0.1, 0), ("Einstich Ø", round(D_ * .8, 1), 0, -0.1),
              ("Fase 0,5 x 45°", 0.5, 0.1, -0.1), ("Rundlauf Innen-Ø zu A", 0.03, 0.03, 0), ("Rz Dichtfläche", 6.3, 0, -6.3),
              ("Schlüsselweite SW", round(D_ * .9), 0, -0.2), ("Länge Gewinde", round(L_ * .3, 1), 0.2, 0)]
    elif fam == "VG":
        ch = [("Bohrung Ø8 H7", 8.0, 0.015, 0), ("Querbohrung Ø3", 3.0, 0.1, 0), ("Lage Querbohrung", 14.0, 0.05, -0.05),
              ("Anschlussgewinde G1/4", None, None, None), ("Planfläche Ebenheit", 0.02, 0.02, 0),
              ("Kantenlänge", round(D_ * 1.8, 1), 0.1, -0.1), ("Höhe", round(L_ * .8, 1), 0.05, -0.05),
              ("Senkung Ventilsitz 90°", 90, 0.5, -0.5), ("Rz Ventilsitz", 1.6, 0, -1.6), ("Gratfreiheit Querbohrung (Endoskop)", None, None, None),
              ("Position Befestigungsbohrungen", 0.1, 0.1, 0), ("Gewinde M5 (4x)", None, None, None)]
    elif fam == "WB":
        ch = [("Lagersitz Ø h6", D_, 0, -0.011), ("Gesamtlänge", L_, 0.1, -0.1), ("Rundlauf Lagersitz", 0.01, 0.01, 0),
              ("Ra Lagersitz", 0.4, 0, -0.4), ("Fase 1 x 45°", 1.0, 0.2, -0.2), ("Einstich Sicherungsring", round(D_ * .94, 2), 0, -0.06),
              ("Breite Einstich", 1.1, 0.14, 0), ("Härte (nach Vergüten)", 35, 3, -3), ("Zentrierbohrung A2,5", None, None, None)]
    elif fam == "MT":
        ch = [("Außen-Ø", D_, 0, -0.02), ("Länge", L_, 0.05, -0.05), ("Innen-Ø", round(D_ * .6, 2), 0.02, 0),
              ("Ra Außenfläche", 0.4, 0, -0.4), ("Konzentrizität", 0.02, 0.02, 0), ("Gratfreiheit (Lupe 10x)", None, None, None),
              ("Passivierung (Kupfersulfattest)", None, None, None), ("UDI-Beschriftung lesbar (Grade A/B)", None, None, None),
              ("Fase 0,2 x 45°", 0.2, 0.05, -0.05)]
    else:
        ch = [("Gewinde G1/4", None, None, None), ("Schlüsselweite SW19", 19, 0, -0.2), ("Länge", L_ if nums else 32, 0.2, -0.2),
              ("Durchgangsbohrung Ø", 6.0, 0.1, 0), ("Dichtfläche Rz", 3.2, 0, -3.2), ("Bund-Ø", 24.0, 0, -0.1)]
    n = 15 + hnum("nchar", a["artikel"], mod=10)
    extra = 0
    while len(ch) < n:
        extra += 1
        ch.append((f"Maß {extra} lt. Zeichnung", round(rr.uniform(2, max(L_, 10)), 1), 0.1, -0.1))
    return ch


def _measure(rr, nom, up, lo, bad=False):
    if nom is None:
        return ["i. O."] * 3
    span = (up - lo) if (up is not None and lo is not None and up != lo) else 0.02
    vals = []
    for i in range(3):
        v = nom + lo + span * rr.uniform(.25, .75)
        if bad and i == 1:
            v = nom + up + span * rr.uniform(.08, .3)
        vals.append(v)
    dec_ = 3 if span < .1 else 2
    return [de(v, dec_) for v in vals]


def _tol(nom, up, lo):
    if nom is None:
        return "", "", ""
    dec_ = 3 if abs(up - lo) < .1 and (up or lo) else 2
    return de(nom, 2 if nom != int(nom) else 0), ("+" if up >= 0 else "") + de(up, dec_), ("+" if lo > 0 else "") + de(lo, dec_)


def _empb_pdf(r, sub=1, when=None, decision=None):
    """One submission. sub=1 first, 2 resubmission. decision: customer's decision text."""
    c = cust(r["kunde"])
    a = _art(r["artikel"])
    en = r["kunde"] == "C10"
    rr = rng("empb", r["nr"], sub)
    when = when or pd(r["datum"])
    bad_idx = -1
    if decision in ("abgelehnt", "Abweichung"):
        dims = _dims(a)
        cand = [i for i, d in enumerate(dims) if d[1] is not None]
        bad_idx = cand[hnum("bad", r["nr"], mod=len(cand))]
    dims = _dims(a)
    pr = person(r["pruefer"])
    S = docs.styles(8)
    reason = "Neuteil" if r["kunde"] in ("C3", "C10", "C65", "C66", "C67") else rr.choice(["Neuteil", "Zeichnungsänderung", "Neuteil"])
    nr_disp = r["nr"] + (f"-N{sub - 1}" if sub > 1 else "")
    rows = []
    for i, (m, nom, up, lo) in enumerate(dims):
        n_, u_, l_ = _tol(nom, up, lo)
        vals = _measure(rr, nom, up, lo, bad=(i == bad_idx))
        ok = ("n. i. O." if not en else "NOK") if i == bad_idx else ("i. O." if not en else "OK")
        rows.append([str(i + 1), m, n_, u_, l_] + vals + [ok])
    if en:
        st = [P("PART SUBMISSION WARRANT (PSW)", "h1", S), P(f"PPAP Level 3 · Submission {sub} · Ref. {nr_disp}", "n", S), Spacer(1, 2 * mm)]
        from .vertrieb import _en
        head = [("Part name", _en(a.get("bezeichnung", ""))), ("Customer part number", r["kunden_teilenr"]),
                ("Engineering change level", f"Rev. {r['revision']}"), ("K&V item number", r["artikel"]),
                ("Customer", c["name"]), ("Supplier", f"{KV['name']}, {KV['city']}, Germany"),
                ("Supplier code", _kv_supplier_no(r["kunde"])), ("Reason for submission", "Initial submission" if sub == 1 else "Correction of discrepancy"),
                ("Requested submission level", "Level 3 – PSW with product samples and complete supporting data"),
                ("Material", a.get("werkstoff", "")), ("Date", dd(when))]
        st.append(table([[x, y] for x, y in head], [60 * mm, 115 * mm], header=False, font_size=8))
        st += [Spacer(1, 3 * mm), P("Submission results", "b", S),
               P("Dimensional measurements, material and functional tests, appearance criteria: see attached results. "
                 "IMDS ID " + f"{hnum('imds', r['artikel'], mod=9000000) + 1000000}" + " submitted.", "n", S),
               P("Declaration: I hereby affirm that the samples represented by this warrant are representative of our parts, "
                 "which were made by a process that meets all PPAP manual requirements.", "s", S), Spacer(1, 3 * mm),
               table([[P(f"Supplier authorized signature: {pr['name']}, {pr['title']}", "s", S), docs.Signature(("psw", r["nr"], sub), w=40 * mm)]],
                     [110 * mm, 65 * mm], header=False, grid=False),
               Spacer(1, 3 * mm), P("For customer use only", "b", S),
               P(f"Part submission: {'Approved' if decision in (None, 'freigegeben') else 'Rejected – resubmission required' if decision == 'abgelehnt' else 'Interim approval (deviation)'}", "n", S),
               PageBreak(), P("DIMENSIONAL RESULTS", "h2", S)]
        hdr = ["#", "Characteristic", "Nominal", "Upper", "Lower", "Part 1", "Part 2", "Part 3", "OK/NOK"]
        rows = [[x.replace("Außen-Ø", "Outer dia.").replace("Gesamtlänge", "Overall length").replace("Länge", "Length")
                 .replace("lt. Zeichnung", "per drawing").replace("Maß", "Dim.") if j == 1 else x for j, x in enumerate(rw)] for rw in rows]
    else:
        st = [P("Erstmusterprüfbericht (EMPB) – Deckblatt", "h1", S), P(f"nach VDA Band 2 · Vorlagestufe 2 · Bericht {nr_disp}", "n", S),
              Spacer(1, 2 * mm)]
        head = [("Lieferant", f"{KV['name']}, {KV['plz']} {KV['city']}"), ("Lieferanten-Nr. beim Kunden", _kv_supplier_no(r["kunde"])),
                ("Kunde", c["name"]), ("Sachnummer Kunde", r["kunden_teilenr"]), ("Zeichnungsindex", r["revision"]),
                ("Benennung", a.get("bezeichnung", "")), ("Artikel-Nr. Lieferant", r["artikel"]), ("Werkstoff", a.get("werkstoff", "")),
                ("Grund der Vorlage", reason if sub == 1 else "Nachbemusterung nach Ablehnung"), ("Vorlagestufe", "2 (Deckblatt, Muster, Prüfergebnisse)"),
                ("Musterteile", "5 Stück, gekennzeichnet EM 1–5"), ("Datum", dd(when))]
        st.append(table([[x, y] for x, y in head], [60 * mm, 115 * mm], header=False, font_size=8))
        res = [["Prüfbereich", "Ergebnis Lieferant"], ["Maßprüfung", "siehe Anlage 1" + (" – 1 Merkmal n. i. O." if bad_idx >= 0 else " – alle Merkmale i. O.")],
               ["Werkstoff", f"{a.get('werkstoff', '')}: Abnahmeprüfzeugnis 3.1 liegt vor"],
               ["Funktion / Haptik / Optik", "i. O."], ["Prozessfähigkeit (cmk ≥ 1,67 für Kennzeichnung SC)", "i. O."],
               ["IMDS", f"ID {hnum('imds', r['artikel'], mod=9000000) + 1000000} eingestellt"]]
        st += [Spacer(1, 3 * mm), table(res, [70 * mm, 105 * mm], font_size=8), Spacer(1, 3 * mm),
               table([[P(f"Lieferant: {pr['name']}, {pr['title']}", "s", S), docs.Signature(("empb", r["nr"], sub), w=40 * mm)]],
                     [110 * mm, 65 * mm], header=False, grid=False)]
        dec_txt = {None: "freigegeben", "freigegeben": "freigegeben", "abgelehnt": "abgelehnt – Nachbemusterung erforderlich",
                   "Abweichung": f"freigegeben mit Abweichungsgenehmigung Nr. AG-{when.year % 100}-{hnum('ag', r['nr'], mod=900) + 100}"}[decision]
        st += [Spacer(1, 2 * mm), P("Entscheidung Kunde", "b", S),
               table([["Entscheidung", dec_txt], ["Datum", dd(when + TD(days=7 + hnum('ed', r['nr'], sub, mod=10)))],
                      ["Name", contact_of(r["kunde"], "qm")["name"]]], [60 * mm, 115 * mm], header=False, font_size=8),
               PageBreak(), P("Anlage 1: Maßprüfbericht", "h2", S)]
        hdr = ["Nr.", "Merkmal", "Nennmaß", "ob. Abm.", "unt. Abm.", "EM 1", "EM 2", "EM 3", "Bewertung"]
    st.append(table([hdr] + rows, [9 * mm, 52 * mm, 17 * mm, 15 * mm, 15 * mm, 17 * mm, 17 * mm, 17 * mm, 17 * mm],
                    font_size=7, right=(2, 3, 4, 5, 6, 7)))
    st += [Spacer(1, 2 * mm), P(("Measuring equipment: Zeiss Contura CMM, thread gauges, roughness tester. Ambient 20 °C ± 1."
                                if en else "Messmittel: KMG Zeiss Contura, Lehren, Rauheitsmessgerät. Messraum 20 °C ± 1."), "s", S)]
    return docs.pdf_bytes(st, title=f"EMPB {nr_disp}", author=pr["name"], creator="CAQ",
                          on_page=kv_small_head("Part Submission" if en else "Erstmusterprüfbericht", nr_disp),
                          margins=(15, 15, 30, 18), page_numbers="Page {p} of {n}" if en else "Seite {p} von {n}")


@lru_cache(None)
def empb_attachment(nr):
    r = next(x for x in V.informes_primera_muestra if x["nr"] == nr)
    c = cust(r["kunde"])
    short = c["kurzname"].split()[0]
    d0 = pd(r["datum"])
    en = r["kunde"] == "C10"
    base_fn = (f"PPAP_{r['kunden_teilenr'].replace(' ', '')}_Rev{r['revision']}" if en else
               [f"EMPB {r['kunden_teilenr']} Index {r['revision']}", f"{nr} {short}", f"Erstmusterprüfbericht {r['artikel']}"][hnum('efn', nr, mod=3)])
    e = r["ergebnis"]
    if e.startswith("abgelehnt"):
        d1 = d0
        d2 = add_bd(d0, 15 + hnum("nb", nr, mod=8))
        return [(base_fn + ".pdf", _empb_pdf(r, 1, d1, "abgelehnt"), PDF),
                (base_fn + (" resubmission.pdf" if en else " Nachbemusterung.pdf"), _empb_pdf(r, 2, min(d2, END), "freigegeben"), PDF)]
    dec_ = "Abweichung" if "Abweichung" in e else "freigegeben"
    return [(base_fn + ".pdf", _empb_pdf(r, 1, d0, dec_), PDF)]


def run():
    n = 0
    recs = list(V.reclamaciones_8d)
    empbs = list(V.informes_primera_muestra)
    if base.SAMPLE:
        recs = [x for x in recs if x["nr"] == "8D-2025-007"] + \
               [x for x in recs if _is_docx(x["nr"])][:1] + \
               [x for x in recs if not _is_docx(x["nr"]) and x["ergebnis"] == "abgelehnt"][:1]
        empbs = [x for x in empbs if x["ergebnis"] == "freigegeben" and x["kunde"] != "C10"][:1] + \
                [x for x in empbs if x["ergebnis"].startswith("abgelehnt") and x["kunde"] == "C10"][:1]
    for r in recs:
        fn, data, _ = report_8d_attachment(r["nr"])
        p = save(out("qm", "8D-Reports", r["datum"][:4], fn), data)
        register("reclamaciones_8d", nr=r["nr"], kunde=r["kunde"], ergebnis=r["ergebnis"], ruta=rel(p))
        n += 1
    for r in empbs:
        for i, (fn, data, _) in enumerate(empb_attachment(r["nr"])):
            p = save(out("qm", "Erstmusterprüfberichte", r["datum"][:4], cust(r["kunde"])["kurzname"], fn), data)
            register("informes_primera_muestra", nr=r["nr"], kunde=r["kunde"], vorlage=i + 1, ergebnis=r["ergebnis"], ruta=rel(p))
            n += 1
    return n
