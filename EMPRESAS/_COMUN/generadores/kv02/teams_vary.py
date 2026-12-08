"""Keeps the Teams transcripts from repeating themselves: no line of more than four words may appear more than three
times, identically, across all transcripts, and short fillers ("Passt.") are capped per meeting.

Tx.say() calls `govern(tx, text)` for every cue. A repeated line is replaced by a hand-written alternative (ALT) or by
a rewrite built from its own parts (rewrite()); if nothing unused is left, the cue is dropped. The counters are global
and filled in the fixed generation order, so the output stays deterministic."""
import re
from collections import Counter

LIMIT = 3
FILL_CAP = 4
SEEN = Counter()
MEET_FILL = Counter()
FRAG_SEEN = Counter()

FILLERS_DE = ["Ja.", "Mhm.", "Genau.", "Okay.", "Passt.", "Gut.", "Ja, genau.", "Alles klar.", "Verstanden.", "Ja, klar.",
              "Richtig.", "Einverstanden.", "Ist notiert.", "In Ordnung.", "Machen wir.", "Klar.", "Gut so.", "Stimmt."]
FILLERS_EN = ["Yes.", "Okay.", "Right.", "Sure.", "Understood.", "Great.", "Yes, exactly.", "Fine.", "Agreed.", "Noted.",
              "Makes sense.", "Good."]

ALT = {
    "Die Prognose wird eher höher, wir haben einen Zusatzauftrag vom Endkunden.": [
        "Bei der Prognose sehen wir eher mehr, unser Endkunde hat nachbestellt.",
        "Rechnen Sie eher mit etwas mehr, da kommt ein Zusatzvolumen vom OEM.",
        "Die Vorschau geht nach oben, wir haben ein zusätzliches Projekt gewonnen.",
        "Eher mehr als weniger. Unser Kunde zieht ein Modell vor.",
        "Für die Folgemonate wird es mehr, der Endkunde hat die Stückzahlen erhöht.",
        "Wir haben vom Endkunden eine Zusatzmenge bekommen, die Prognose steigt also.",
        "Die Planzahlen gehen hoch, da ist ein Sonderauftrag dazugekommen.",
        "Die Mengen steigen eher, ein Zusatzauftrag ist gerade bestätigt worden.",
        "Planen Sie bitte mit etwas mehr, unser Kunde hat aufgestockt.",
        "Eher nach oben. Wir haben eine Mengenerhöhung vom Fahrzeughersteller.",
        "Ich würde mit mehr rechnen. Der Endkunde hat einen Nachschlag bestellt."],
    "Das kläre ich mit der Fertigung und gebe Ihnen bis morgen Bescheid.": [
        "Ich spreche mit der Fertigung und melde mich morgen.",
        "Das muss ich mit Stefan Braun abstimmen, Sie hören morgen von mir.",
        "Lassen Sie mich das mit der Produktion klären, Antwort kommt bis morgen Mittag.",
        "Das prüfe ich mit der Planung und schreibe Ihnen morgen früh.",
        "Da frage ich in der Fertigung nach. Morgen haben Sie eine Rückmeldung.",
        "Ich gehe heute noch in die Arbeitsvorbereitung und rufe Sie morgen an.",
        "Das kann ich nicht aus dem Stand sagen. Ich kläre es und melde mich.",
        "Ich nehme das mit in die Produktionsbesprechung und gebe Ihnen dann Bescheid.",
        "Moment, das muss ich mit der Fertigung abgleichen. Spätestens morgen wissen Sie mehr.",
        "Ich schaue mir die Maschinenbelegung an und schicke Ihnen morgen eine Mail.",
        "Das stimme ich intern ab und bestätige es Ihnen schriftlich.",
        "Ich kläre das mit der Disposition, Sie bekommen morgen eine Antwort."],
    "Da kann es sein, dass wir den Termin um eine Woche vorziehen müssen. Geht das?": [
        "Es kann sein, dass wir eine Woche früher brauchen. Wäre das machbar?",
        "Wäre es möglich, eine Woche früher zu liefern, falls es bei uns eng wird?",
        "Eventuell brauchen wir das eine Woche eher. Ginge das bei Ihnen?",
        "Kann ich Sie fragen, ob eine Woche früher drin wäre?",
        "Falls unser Kunde vorzieht, bräuchten wir eine Woche früher. Ist das realistisch?",
        "Könnten Sie die Lieferung zur Not um eine Woche vorziehen?",
        "Wir müssen das unter Umständen eine Woche vorverlegen. Was meinen Sie?",
        "Eine Woche früher, wäre das für Sie ein Problem?",
        "Möglicherweise wird es eine Woche früher. Hätten Sie die Kapazität?",
        "Was, wenn wir eine Woche früher abrufen müssten?"],
    "Da kann es sein, dass wir den Termin um eine Woche vorziehen müssen.": [
        "Gut möglich, dass wir den Termin eine Woche vorziehen.",
        "Wahrscheinlich wird der Termin eine Woche früher.",
        "Es könnte sein, dass sich das um eine Woche nach vorn verschiebt.",
        "Unter Umständen brauchen wir es eine Woche früher.",
        "Rechnen Sie damit, dass wir eventuell eine Woche vorziehen.",
        "Kann sein, dass wir da eine Woche früher dran sind.",
        "Der Termin könnte eine Woche nach vorne rutschen."],
    "Die Qualität ist zufrieden, das letzte Lieferantenaudit war gut.": [
        "Von der Qualität gibt es nichts, das Audit lief ordentlich.",
        "Unsere QS ist zufrieden, beim letzten Audit gab es keine Abweichungen.",
        "Qualitativ läuft es, das Lieferantenaudit hatte nur kleine Hinweise.",
        "Bei der Qualität sehe ich keine Themen, Audit war in Ordnung.",
        "Die Kollegen aus der Qualität sind zufrieden.",
        "Qualität passt, das Audit damals war gut.",
        "Von QS-Seite keine Beschwerden.",
        "Unsere Lieferantenbewertung sieht gut aus, auch beim Audit."],
    "Gibt es da Engpässe, Markus?": ["Markus, wird es da eng?", "Kriegst du das unter, Markus?",
                                     "Markus, reicht die Kapazität?", "Ist das machbar, Markus?",
                                     "Markus, siehst du da ein Problem?", "Passt das bei dir rein, Markus?",
                                     "Markus, wie sieht es da aus?", "Hast du dafür Luft, Markus?"],
    "Nein, die Teile laufen auf den festen Maschinen, das ist planbar.": [
        "Nein, die laufen auf ihren festen Maschinen.", "Kein Problem, das ist fest eingeplant.",
        "Nein, die haben ihre Maschine, das geht.", "Geht, die Teile sind auf festen Plätzen.",
        "Das ist planbar, die laufen immer auf denselben Maschinen.", "Nein, das ist Routine.",
        "Nein, da sind die Maschinen fest reserviert."],
    "Die wollen über die Preise 2027 reden.": ["Thema werden die Preise für 2027 sein.",
                                                 "Sie wollen die Preise 2027 besprechen.",
                                                 "Es geht um die Preisrunde 2027.", "Preise 2027 stehen auf der Agenda.",
                                                 "Der Einkauf will die 2027er Preise verhandeln."],
    "Die Werkzeuge dafür sind schon voreingestellt.": ["Werkzeuge sind schon vermessen.", "Die Werkzeuge liegen voreingestellt bereit.",
                                                       "Voreinstellung ist erledigt.", "Werkzeuge sind fertig am Wagen."],
    "Das ist knapp, aber machbar.": ["Knapp, geht aber.", "Wird eng, aber das schaffen wir.", "Machbar, wenn nichts dazwischenkommt.",
                                     "Das kriegen wir hin, ist aber auf Kante.", "Geht gerade so."],
    "Das Prüfprotokoll will der Kunde mit jeder Lieferung.": ["Der Kunde will zu jeder Lieferung ein Prüfprotokoll.",
                                                               "Prüfprotokoll muss jedes Mal mit.", "Ohne Prüfprotokoll nimmt der Kunde nichts an.",
                                                               "Bitte das Prüfprotokoll beilegen, wie immer."],
    "Ich will um acht fertig sein, ich habe danach noch einen Termin mit Thomas.": [
        "Bitte kompakt, ich muss um acht zu Thomas.", "Um acht bin ich weg, Termin mit Thomas.",
        "Lasst uns zügig machen, um acht habe ich den nächsten Termin.", "Ich habe nur bis acht, danach Einkauf.",
        "Kurz bitte heute, um acht treffe ich mich mit Thomas wegen Material."],
    "Kurz die Aufgaben von letzter Woche.": ["Erst die offenen Punkte von letzter Woche.", "Was war von letzter Woche offen?",
                                             "Kurz zu den Aufgaben aus der letzten Runde.", "Zuerst die Punkte aus dem letzten Protokoll."],
    "Und sprich es in der Schichtübergabe an.": ["Und bitte bei der Übergabe erwähnen.", "Nimm das in die Schichtübergabe mit.",
                                                 "Sag es bei der Übergabe an die Spätschicht.", "Bitte auch der nächsten Schicht sagen."],
    "Geh die Tage bitte einzeln durch, Uwe, dann kann Markus mitschreiben.": [
        "Uwe, bitte Tag für Tag, damit Markus mitkommt.", "Uwe, einmal die Tage durch, bitte.",
        "Bitte die Liefertage einzeln, Uwe.", "Uwe, lies die Tage vor, Markus schreibt mit."],
    "Das Los teile ich, die Hälfte geht vorab raus.": ["Ich teile das Los und schicke die Hälfte vorab.", "Da machen wir eine Teillieferung.",
                                                        "Das splitten wir, erster Teil geht vorher raus.", "Halbes Los vorab, Rest nachgeschoben."],
    "Da muss die Messung noch freigeben.": ["Da fehlt noch die Freigabe vom Messraum.", "Das hängt noch an der Messung.",
                                             "Messraum muss da noch drauf schauen.", "Freigabe durch die Messung steht noch aus."],
    "Da hatten wir letztes Mal Restschmutz, bitte die Waschanlage prüfen.": [
        "Beim letzten Mal war Restschmutz drauf, bitte die Waschanlage checken.", "Achtung Sauberkeit, da hatten wir schon mal Befund.",
        "Bitte die Reinigung kontrollieren, letztes Mal gab es Restschmutz.", "Waschanlage vorher prüfen, da gab es schon eine Beanstandung."],
    "Werkzeuge voreingestellt, Spannmittel am Platz.": ["Werkzeuge und Spannmittel sind bereit.", "Spannmittel liegen da, Werkzeuge vermessen.",
                                                        "Rüstwagen ist gepackt.", "Alles vorbereitet am Platz."],
    "Ist klar, die gehen zu Dragan, der macht das gut.": ["Die bekommt Dragan, der kann das.", "Dragan nimmt die, kein Problem.",
                                                           "Die zwei gebe ich Dragan.", "Bei Dragan sind die gut aufgehoben."],
    "Frühschicht voll besetzt, Spätschicht fehlen mir zwei an den Langdrehern, Nachtschicht wie immer knapp.": [
        "Früh komplett, spät zwei weniger an den Langdrehern, nachts knapp.", "Personal: Frühschicht voll, in der Spätschicht fehlen zwei, Nachtschicht dünn.",
        "In der Spätschicht sind wir zwei Leute unter Soll, sonst geht es.", "Frühschicht passt, Spätschicht minus zwei, Nachtschicht wie gehabt."],
    "Die Liste hängt am Messraum.": ["Liste ist am Messraum ausgehängt.", "Die Aufstellung hängt am Messraum.", "Steht auf dem Aushang am Messraum."],
    "Hauptsächlich, weil die Werkzeuge jetzt voreingestellt kommen und die Spannzangen am Wagen liegen.": [
        "Vor allem durch die Voreinstellung und den Rüstwagen.", "Das kommt hauptsächlich vom voreingestellten Werkzeug.",
        "Weil das Rüsten jetzt vorbereitet wird, während die Maschine noch läuft."],
    "Schneller rüsten heißt nicht, weniger prüfen.": ["Trotzdem: Erstteilprüfung bleibt.", "Prüfen müssen wir trotzdem genauso.",
                                                       "Kürzere Rüstzeit, aber keine Abstriche beim Prüfen."],
    "Dann reden wir in der Teamleiterrunde darüber, ob wir da jemanden für die Spätschicht anlernen.": [
        "Das nehmen wir in die Teamleiterrunde, vielleicht lernen wir jemanden an.", "Teamleiterrunde: Anlernen für die Spätschicht prüfen.",
        "Lass uns das in der Teamleiterrunde besprechen."],
    "Die zwei Azubis aus dem zweiten Lehrjahr sind ab heute bei dir an den Langdrehern, Markus.": [
        "Markus, du hast ab heute die beiden Azubis an den Langdrehern.", "Die Azubis wechseln jetzt zu dir, Markus.",
        "Ab heute sind die zwei Azubis bei Markus."],
    "Die Werkszeugnisse liegen beim Wareneingang, ich gebe sie wie immer an die QS zum Ablegen.": [
        "Die Zeugnisse gebe ich an die QS weiter.", "Werkszeugnisse gehen wie üblich an die QS.",
        "Die 3.1-Zeugnisse liegen im Wareneingang für die QS bereit."],
    "Die Spätschicht macht das fertig.": ["Den Rest macht die Spätschicht.", "Fertig wird es in der Spätschicht.",
                                          "Das übernimmt die Spätschicht.", "Spätschicht schließt das ab."],
    "Liegt gesägt in der Halle.": ["Ist gesägt und liegt bereit.", "Material ist gesägt.", "Liegt zugeschnitten in der Halle."],
    "Stefan, das wären die Langdreher.": ["Das waren die Langdreher, Stefan.", "So weit die Langdreher.", "Langdreher wären durch."],
    "Wie lange steht sie dann?": ["Wie lange fällt sie aus?", "Und wie lange ist sie dann weg?", "Wie viel Stillstand ist das?"],
    "Die Prognosen sind gerade unsicher.": ["Die Vorschauen schwanken gerade stark.", "Auf die Prognosen kann man sich gerade nicht verlassen.",
                                            "Die Planzahlen sind im Moment wackelig."],
    "Jetzt ja. Du warst kurz weg.": ["Jetzt geht es wieder.", "Ja, jetzt bist du wieder da.", "Ja, du warst kurz eingefroren."],
    "Wie wollen Sie das berechnen?": ["Wie rechnen Sie das?", "Nach welcher Methode?", "Wie kommen Sie auf die Werte?"],
    "Ich frage in den Schichten nach.": ["Ich höre mich in den Schichten um.", "Frage ich bei den Schichtleitern nach.", "Kläre ich mit den Schichten."],
    "Bitte bei der nächsten Runde mehr dazu.": ["Nächstes Mal bitte ausführlicher.", "Dazu bitte in der nächsten Runde mehr.",
                                               "Lass uns das nächstes Mal vertiefen."],
    "Ich spreche mit unserem Versand.": ["Ich kläre das mit dem Versand.", "Das gebe ich an den Versand weiter.", "Ich rede mit Uwe Krüger."],
    "Lassen Sie mich die Ergebnisse noch einmal zusammenfassen.": ["Ich fasse kurz zusammen.", "Einmal zusammengefasst:",
                                                                   "Dann halte ich fest, was wir vereinbart haben.", "Kurz das Ergebnis:"],
    "Markus, gab es letzte Woche was?": ["Markus, irgendwas Besonderes letzte Woche?", "Markus, war was?", "Bei dir alles ruhig, Markus?"],
    "Ich muss um halb elf weg.": ["Um halb elf muss ich los.", "Ich habe nur bis halb elf.", "Ich muss pünktlich um halb elf raus."],
    "Bevor wir zu den Zahlen kommen, kurze Runde aus den Bereichen, jeder zwei Minuten.": [
        "Erst eine kurze Runde aus den Bereichen, dann Zahlen.", "Wie immer zuerst die Bereiche, bitte kurz.",
        "Kurze Runde, jeder Bereich zwei Minuten, dann die Monatszahlen."],
    "Die größten Kunden im Monat:": ["Die Top-Kunden im Monat:", "Nach Kunden sortiert:", "Die größten Umsätze nach Kunde:"],
    "Bitte im nächsten Monat noch mal berichten.": ["Bitte nächsten Monat wieder.", "Das schauen wir uns nächsten Monat an.",
                                                    "Nächste Runde bitte ein Update."],
    "Und der Kontostand ist in Ordnung?": ["Und die Liquidität?", "Wie steht das Konto?", "Liquidität passt?"],
    "Strom ist immer noch so hoch?": ["Und der Strom?", "Energie weiter teuer?", "Wie sieht es beim Strom aus?"],
    "Wie lange brauchen wir im Schnitt, bis das Geld da ist?": ["Wie lange dauert es im Schnitt bis zum Zahlungseingang?",
                                                                "Welche Zahlungsdauer haben wir im Mittel?", "Wie viele Tage bis zum Geldeingang?"],
    "Die größeren offenen Anfragen einzeln:": ["Die größeren Anfragen in der Pipeline:", "Die wichtigsten offenen Anfragen:",
                                               "In der Pipeline die größeren:"],
}

ALT.update({
    "Nächste Woche ist ein Termin beim Einkauf.": ["Wir haben nächste Woche einen Termin mit deren Einkauf.", "Mit dem Einkauf sprechen wir nächste Woche.",
                                                   "Der Einkauf hat uns für nächste Woche eingeladen.", "Nächste Woche sitze ich bei deren Einkauf."],
    "Die Ventilgehäuse sind knapp, weil die Hermle gleichzeitig das Muster für einen anderen Kunden fräst.": [
        "Bei den Ventilgehäusen wird es eng, die Hermle hat noch ein Muster drauf.", "Die Hermle ist mit einem Musterauftrag belegt, deshalb sind die Ventilgehäuse knapp.",
        "Ventilgehäuse: knapp, die Hermle fräst parallel Muster.", "Eng bei den Gehäusen, weil auf der Hermle gerade ein Muster läuft."],
    "Einen halben Tag, wenn der Techniker pünktlich kommt.": ["Halber Tag, wenn der Service pünktlich ist.", "Vier Stunden, schätze ich.",
                                                              "Einen Vormittag, sagt der Service.", "Wenn alles klappt, bis mittags."],
    "Damit ich weiß, wo es eng wird.": ["Ich will sehen, wo es klemmt.", "Dann sehe ich, wo wir Engpässe haben.", "Wo wird es knapp?"],
    "Über das Quartal gleicht sich das aus.": ["Aufs Quartal gesehen passt es wieder.", "Im Quartal gleicht sich das aus.", "Übers Quartal ist das ausgeglichen."],
    "Eine Sonderfahrt hatten wir, weil ein Abruf zu spät reingekommen ist und der Kunde die Teile am nächsten Morgen an der Linie brauchte.": [
        "Wir hatten eine Sonderfahrt, der Abruf war zu spät im System und die Teile wurden am nächsten Morgen an der Linie gebraucht.",
        "Einmal Sonderfahrt, weil ein Abruf bei uns zu spät angelegt war.", "Eine Eilfahrt war nötig, ein Abruf ist bei uns liegen geblieben."],
    "Die Störungen sind nicht das Problem, das sind die Rüstzeiten.": ["Nicht die Störungen, die Rüstzeiten fressen uns auf.",
                                                                       "Das Problem sind die Rüstzeiten, nicht die Ausfälle.", "Die Rüstzeiten sind das Thema, Störungen weniger."],
    "Dann die nächsten zwei Wochen.": ["Jetzt die kommenden zwei Wochen.", "Weiter mit den nächsten vierzehn Tagen.", "Dann die Vorschau auf zwei Wochen."],
    "Wenn ich für hundertfünfzig Stück rüste, komme ich nicht auf achtzig Prozent.": ["Bei hundertfünfzig Stück pro Rüstung schaffe ich keine achtzig Prozent.",
                                                                                      "Kleine Lose drücken die OEE, das geht nicht anders."],
    "Was heißt das für die Termine?": ["Was bedeutet das für die Liefertermine?", "Und die Termine?", "Hat das Auswirkungen auf Termine?"],
    "Und was läuft konkret auf den Maschinen?": ["Was ist auf den Maschinen gerade drauf?", "Welche Teile laufen gerade?", "Und die Maschinenbelegung im Detail?"],
    "Und die neue Index für Halle 2?": ["Stand bei der neuen Index?", "Was macht die Index-Investition?", "Gibt es was Neues zur Index für Halle 2?"],
    "Titan auf den Langdrehern ist schwierig, das ist eine andere Zerspanung.": ["Titan ist auf den Langdrehern nicht ohne.", "Mit Titan haben wir wenig Erfahrung auf den Langdrehern."],
    "Reicht das für die Abholungen?": ["Kommen wir damit bei den Abholungen hin?", "Schaffst du die Abholungen damit?", "Genügt das für die Touren?"],
    "Nimm trotzdem mit: Rüsten vorbereiten, während die Maschine noch läuft.": ["Trotzdem: vorbereiten, solange die Maschine noch läuft.",
                                                                                "Merk dir: Rüsten parallel vorbereiten."],
    "Maschinen. Markus, einmal durch, bitte.": ["Maschinen, Markus.", "Markus, die Maschinen bitte.", "Zu den Maschinen. Markus?"],
    "Ja, die Liste hat er.": ["Die Liste liegt ihm vor.", "Hat er bekommen.", "Ja, hat er."],
    "Gut. Wir machen es wie immer: Sicherheit, Lieferungen, Rückstände, Maschinen, Personal, Material, Qualität, Verschiedenes.": [
        "Gleiche Reihenfolge wie immer, wir fangen mit Sicherheit an.", "Wie gewohnt: erst Sicherheit, dann Lieferungen und so weiter.",
        "Agenda wie jede Woche. Sicherheit zuerst.", "Los geht's, Standardagenda."],
    "Genau deswegen sage ich es.": ["Darum bringe ich es auf.", "Deshalb spreche ich es an.", "Eben."],
    "Fluktuation in der Produktion ist das Thema, oder?": ["Die Fluktuation in der Fertigung macht uns Sorgen, oder?", "Das Hauptthema ist die Fluktuation, oder?"],
    "Die Maschine wird alt, die Ersatzteile werden teurer und die Lieferzeiten länger.": ["Die Maschine hat ihre Jahre, Ersatzteile werden teuer und kommen spät.",
                                                                                         "Ersatzteile für die alte Maschine dauern immer länger."],
    "Die Lieferungen der letzten drei Monate einzeln, falls Sie abgleichen wollen:": ["Zum Abgleich die Lieferungen der letzten drei Monate:",
                                                                                     "Hier die Lieferscheine seit dem letzten Gespräch:", "Ich lese Ihnen die Lieferungen vor:"],
    "Das wird bei den Langdrehern eng.": ["An den Langdrehern wird das knapp.", "Langdreher sind dann am Limit.", "Das geht an den Langdrehern nur knapp."],
    "Das ist mehr als sonst.": ["Mehr als üblich.", "Das liegt über dem Schnitt.", "Höher als normal."],
    "Das ist ein Argument mehr für die neue.": ["Noch ein Grund für die neue Maschine.", "Spricht für die Neuanschaffung."],
    "Das deckt sich mit meiner Hochrechnung.": ["Passt zu meiner Rechnung.", "So habe ich das auch hochgerechnet.", "Deckt sich mit meinen Zahlen."],
    "Dann noch eine Runde, jeder ein Satz, wenn noch etwas ist.": ["Letzte Runde, wer hat noch was?", "Noch Punkte von euch?", "Abschlussrunde, kurz bitte."],
    "Danke. Bitte bei Edelstahl immer die Schmelzennummer auf den Laufzettel, sonst finde ich das Zeugnis nachher nicht.": [
        "Danke. Und bitte die Schmelzennummer auf den Laufzettel schreiben.", "Bei Edelstahl bitte weiter die Schmelze notieren, sonst finde ich das Zeugnis nicht."],
    "Bekommen wir für die Spätschicht endlich die zweite Messuhr für die Index?": ["Was ist mit der zweiten Messuhr für die Spätschicht?",
                                                                                   "Kommt die zweite Messuhr für die Index noch?"],
    "Bei der Verpackung bleibt alles wie gehabt? KLT, Etiketten nach VDA 4902?": ["Verpackung unverändert, KLT mit VDA-Etikett?",
                                                                                  "Bei KLT und Etiketten bleibt es wie bisher?"],
    "Aus Fertigungssicht wäre eine Mindestmenge von fünfhundert Stück je Abrufposition sinnvoll.": [
        "Für die Fertigung wären fünfhundert Stück je Position das Minimum.", "Wir bräuchten eigentlich Abrufe ab fünfhundert Stück."],
})

SHORT_ALT = {
    "Woran liegt das?": ["Warum?", "Was ist da los?", "Gründe?", "Wieso das?", "Woher kommt das?", "Und warum?"],
    "Geht das?": ["Wäre das möglich?", "Ginge das?", "Machbar?", "Klappt das?", "Ist das drin?"],
    "Und warum?": ["Warum?", "Woran liegt das?", "Wieso?"],
}
PRE_DE = ["Kurz dazu: ", "Zur Info: ", "Von meiner Seite: ", "Wie gesagt: ", "Nach wie vor: ", "Noch mal fürs Protokoll: ",
          "Stand heute: ", "Also, kurz: ", "Wie besprochen: ", "Unverändert: "]
SUF_DE = ["", " So weit.", " Das nur kurz.", " Mehr gibt es dazu nicht.", " Wie gehabt."]
PRE_EN = ["Just to note: ", "For the record: ", "As said: ", "Briefly: ", "From our side: ", "Again: "]
SUF_EN = ["", " That's it.", " Nothing more on that."]
Q_PRE_DE = ["Kurze Frage: ", "Noch mal gefragt: ", "Eine Frage noch: ", "Mal gefragt: ", "Frage dazu: "]
Q_PRE_EN = ["Quick question: ", "One more question: ", "Just asking: "]
DATA = re.compile(r"^(?P<who>[^–]+) – (?P<what>.+), (?P<amt>[\d.,]+ T€), Stand (?P<st>.+)\.$")


def rewrite(text, lang):
    """Candidate rewrites of a repeated line, in a fixed order."""
    m = DATA.match(text)
    if m:
        g = m.groupdict()
        yield f"{g['who']}: {g['what']}, {g['amt']}, steht auf {g['st']}."
        yield f"{g['what']} bei {g['who']}, {g['amt']} ({g['st']})."
        yield f"{g['who']} mit {g['amt']}, {g['what']}, unverändert {g['st']}."
        yield f"Immer noch {g['who']}, {g['amt']}, {g['st']}."
        yield f"{g['who']} ist weiter bei {g['st']}, {g['amt']}."
    q = text.endswith("?")
    pres = (Q_PRE_EN if lang == "en" else Q_PRE_DE) if q else (PRE_EN if lang == "en" else PRE_DE)
    sufs = [""] if q else (SUF_EN if lang == "en" else SUF_DE)
    for s in sufs:
        for p in pres:
            if not p and not s:
                continue
            yield p + text + s


def meeting_of(seed):
    return re.sub(r"-(pre|mid|post|intro|x\d*)$", "", seed)


def govern(tx, name, text):
    """Return the text to use for this cue, or None to drop it."""
    lang = tx.lang
    fills = FILLERS_EN if lang == "en" else FILLERS_DE
    if text in fills:
        key = (meeting_of(tx.seed), text)
        if MEET_FILL[key] < FILL_CAP:
            MEET_FILL[key] += 1
            return text
        for f in sorted(fills, key=lambda f: (MEET_FILL[(meeting_of(tx.seed), f)], fills.index(f))):
            if MEET_FILL[(meeting_of(tx.seed), f)] < FILL_CAP:
                MEET_FILL[(meeting_of(tx.seed), f)] += 1
                return f
        return None
    if len(text.split()) <= 4:
        m = meeting_of(tx.seed)
        for cand in [text] + SHORT_ALT.get(text, []):
            if MEET_FILL[(m, cand)] < 3:
                MEET_FILL[(m, cand)] += 1
                return cand
        return None
    if SEEN[text] < LIMIT:
        SEEN[text] += 1
        return text
    base = re.sub(r"^(Ähm, |Also, |Ja, also )", "", text)
    base = base[:1].upper() + base[1:]
    alts = ALT.get(text) or ALT.get(base) or [a for k, a in ALT.items() if base.startswith(k)][:1] and \
        [a for k, a in ALT.items() if base.startswith(k)][0] or []
    start = sum(SEEN[a] for a in alts) if alts else 0
    order = alts[start % len(alts):] + alts[:start % len(alts)] if alts else []
    extra = list(rewrite(text, lang)) if DATA.match(text) else []
    for cand in order + extra:
        if len(cand.split()) <= 4 or SEEN[cand] < LIMIT:
            SEEN[cand] += 1
            return cand
    return None


def reset():
    SEEN.clear()
    MEET_FILL.clear()
    FRAG_SEEN.clear()
