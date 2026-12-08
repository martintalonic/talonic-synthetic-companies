"""Teams: hand-written dialogue fragments (small talk, technical trouble, side remarks) with several variants each.

Roles in the fragments: H = host (K&V), G = first guest, O = another participant. The builder picks variants with the
meeting's seeded rng, so the same meeting always gets the same text and different meetings rarely repeat verbatim."""

SMALL_DE = {
    "winter": [
        [("H", "Bei Ihnen auch so viel Schnee heute früh? Auf der Alb war die B 312 heute Morgen eine Katastrophe."),
         ("G", "Bei uns ist es eher Matsch. Aber die Kollegen aus dem Umland sind alle zu spät gekommen."),
         ("H", "Dann sind wir ja in guter Gesellschaft. Unsere Spätschicht hat auch eine halbe Stunde gebraucht.")],
        [("H", "Haben Sie die Feiertage gut überstanden?"),
         ("G", "Ja, danke. Ein bisschen zu viel gegessen, wie jedes Jahr. Und Sie?"),
         ("H", "Ruhig, mit der Familie. Und dann gleich wieder volle Pulle."),
         ("G", "Bei uns lief die Montage durch, leider. Die Kunden wollten Ware.")],
        [("H", "Ich hoffe, Sie sind gesund? Bei uns geht gerade die Grippe um, halbe Mannschaft im Büro fehlt."),
         ("G", "Bei uns genauso. Ich hatte es letzte Woche, bin aber wieder fit."),
         ("H", "Gute Besserung nachträglich.")],
    ],
    "spring": [
        [("H", "Endlich wird es heller morgens. Ich bin heute zum ersten Mal mit dem Rad gekommen."),
         ("G", "Respekt. Bei uns ist das wegen der Steigung leider nichts."),
         ("H", "Mit E-Bike geht alles. Ich will ja nicht angeben.")],
        [("H", "Waren Sie auf der Hannover Messe?"),
         ("G", "Nur einen Tag. Viel Automatisierung, viel KI, wenig Zerspanung."),
         ("H", "Das habe ich auch gehört. Wir waren dieses Jahr nicht dort, zu teuer für das, was rauskommt.")],
        [("H", "Haben Sie Ostern frei gehabt?"),
         ("G", "Zwei Tage, mit den Kindern im Allgäu. Und Sie?"),
         ("H", "Zu Hause, Garten. War auch schön.")],
    ],
    "summer": [
        [("H", "Ist es bei Ihnen auch so heiß? In unserer Halle 2 hatten wir gestern zweiunddreißig Grad."),
         ("G", "Im Büro geht es, die Montage leidet. Wir haben die Frühschicht um eine Stunde vorverlegt."),
         ("H", "Das überlegen wir auch. Bei der Hitze laufen uns die Maße an den Langdrehern weg.")],
        [("H", "Waren Sie schon im Urlaub?"),
         ("G", "Erst im August, zwei Wochen Kroatien. Und Sie?"),
         ("H", "Bei uns ist ja im August Betriebsurlaub, da fahren alle gleichzeitig weg."),
         ("G", "Praktisch. Dann bekommen Sie wenigstens keine Mails.")],
        [("H", "Haben Sie das Spiel am Wochenende gesehen?"),
         ("G", "Leider ja. Das war nichts."),
         ("H", "Ich habe nach der Halbzeit ausgemacht. Reden wir lieber über Ventilgehäuse.")],
    ],
    "autumn": [
        [("H", "Ist der Herbst bei Ihnen auch so hektisch? Alle wollen vor Jahresende noch etwas."),
         ("G", "Absolut. Budgets, Planung, Inventur. Ich habe jeden Tag sechs Termine."),
         ("H", "Dann danke, dass Sie uns noch reingeschoben haben.")],
        [("H", "Waren Sie auf der Motek in Stuttgart?"),
         ("G", "Einen halben Tag. Schöne Roboterzellen, aber nichts, was wir uns gerade leisten."),
         ("H", "Da geht es uns ähnlich.")],
        [("H", "Haben Sie die Herbstferien genutzt?"),
         ("G", "Ein paar Tage am Bodensee. War neblig, aber schön ruhig."),
         ("H", "Der Bodensee im Herbst ist unterschätzt.")],
    ],
}

SMALL_EN = [
    [("H", "How is the weather in Brno? Here it's grey and raining since Monday."),
     ("G", "Sunny today, actually. Twenty-five degrees."),
     ("H", "Then I'm a bit jealous.")],
    [("H", "Did you have a good trip back from the trade fair?"),
     ("G", "Yes, thanks. Long drive, but no traffic jams for once."),
     ("H", "Lucky you. The A8 near Stuttgart is always a disaster.")],
]

TECH_DE = [
    [("O", "Ich glaube, {H} ist eingefroren."), ("H", "Hallo? Hört ihr mich jetzt? Mein WLAN hier im Besprechungsraum ist schwach."),
     ("O", "Jetzt ja. Du warst kurz weg."), ("H", "Sorry. Ich gehe ins LAN, Moment.")],
    [("H", "Hört ihr mich? Ich habe ein Echo bei mir."), ("O", "Ja, wir hören dich. Das Echo kommt, glaube ich, von uns, wir haben zwei Laptops offen."),
     ("O", "Ich mache meinen aus. Besser?"), ("H", "Viel besser, danke.")],
    [("O", "{H}, du bist stumm geschaltet."), ("H", "Oh. Jetzt? ... Okay. Ich hatte gerade erzählt, dass wir anfangen können."),
     ("O", "Haben wir uns schon gedacht.")],
    [("H", "Ich teile mal meinen Bildschirm. Seht ihr die Tabelle?"), ("O", "Wir sehen nur deinen Posteingang."),
     ("H", "Oh, falsches Fenster. Moment. Jetzt?"), ("O", "Jetzt sehen wir die Tabelle.")],
    [("O", "Kannst du das ein bisschen größer machen? Ich bin am Laptop."), ("H", "So besser?"), ("O", "Ja, danke.")],
]

TECH_EN = [
    [("H", "Can you hear me? I think my headset just disconnected."), ("G", "Now we can hear you. You were gone for a few seconds."),
     ("H", "Sorry about that. Bluetooth.")],
    [("G", "Florian, you're on mute, I think."), ("H", "Ah, sorry. I was saying: shall we start?"), ("G", "Yes, please.")],
]

LATE_DE = [
    [("O", "Sorry, ich bin zu spät, mein vorheriger Termin hat überzogen."), ("H", "Kein Problem, wir haben gerade erst angefangen.")],
    [("O", "Entschuldigung, ich musste noch schnell in die Halle."), ("H", "Alles gut. Du hast nichts verpasst.")],
]

WRAP_DE = [
    [("H", "Dann fasse ich kurz zusammen, damit wir alle das Gleiche aufschreiben."),
     ("G", "Gern."), ("H", "{SUMMARY}"), ("G", "So habe ich es auch notiert."),
     ("H", "Gut. Protokoll kommt heute oder morgen per Mail.")],
    [("H", "Lassen Sie mich die Ergebnisse noch einmal zusammenfassen."), ("H", "{SUMMARY}"),
     ("G", "Ja, das passt. Schicken Sie uns das bitte schriftlich."), ("H", "Mache ich.")],
]
WRAP_EN = [
    [("H", "Let me sum up quickly so we all have the same notes."), ("H", "{SUMMARY}"),
     ("G", "That's what I have too."), ("H", "Great, thank you.")],
]

NEXT_DE = [
    [("H", "Wann sehen wir uns das nächste Mal? Ich würde vorschlagen, in drei Monaten wieder, gern auch bei Ihnen vor Ort."),
     ("G", "Vor Ort wäre gut, dann können Sie sich die neue Montagelinie ansehen."),
     ("H", "Sehr gern. Ich schicke Ihnen Terminvorschläge.")],
    [("H", "Den nächsten Termin machen wir dann zum Quartalsende?"), ("G", "Ja, das passt. Meine Assistenz meldet sich."),
     ("H", "Prima.")],
    [("G", "Ich muss leider pünktlich los, ich habe gleich die nächste Runde."), ("H", "Verstehe. Dann machen wir den Rest per Mail.")],
]

SIDE_PROD = [
    [("kv09", "Nebenbei: Der Kaffeeautomat in Halle 2 ist schon wieder kaputt. Die Nachtschicht beschwert sich."),
     ("kv08", "Ich sag es der Haustechnik. Aber das ist nicht unser wichtigstes Problem."),
     ("kv09", "Für die Nachtschicht schon.")],
    [("kv11", "Kleine Info: Der Stapler mit der Nummer drei ist zum TÜV, wir haben zwei Tage einen weniger."),
     ("kv08", "Reicht das für den Wareneingang?"), ("kv11", "Wenn nicht alle Lieferungen am selben Vormittag kommen, ja.")],
    [("kv10", "Und noch eine Bitte: Die Prüfmittelausgabe ist kein Selbstbedienungsladen. Wir haben zwei Gewindelehrringe, die seit drei Wochen niemand zurückgegeben hat."),
     ("kv09", "Ich frage in den Schichten nach."), ("kv08", "Bitte. Die kosten jeweils zweihundert Euro.")],
    [("kv09", "Der Betriebsrat hat gefragt, ob wir die Pausenzeiten in der Nachtschicht anpassen können. Die wollen zwei kurze statt einer langen."),
     ("kv08", "Das klären wir mit Anja. Grundsätzlich habe ich nichts dagegen, solange die Maschinen durchlaufen.")],
    [("kv11", "Die Ammertal-Fahrer beschweren sich, dass sie an der Rampe warten müssen. Freitag stand einer anderthalb Stunden."),
     ("kv08", "Warum?"), ("kv11", "Weil die Lieferpapiere nicht fertig waren. Der Drucker im Versand ist wieder ausgefallen."),
     ("kv08", "Dann bitte einen zweiten Drucker beantragen. Daniel soll das schnell machen.")],
    [("kv09", "Kurze Frage: Bekommen wir für die Spätschicht endlich die zweite Messuhr für die Index? Die Leute laufen jedes Mal in den Messraum."),
     ("kv10", "Ist bestellt, kommt nächste Woche. Kalibrierschein liegt dann bei.")],
]

SIDE_GL = [
    [("kv01", "Nebenbei: Die Sparkasse hat angerufen, ob wir für die Index ein Angebot wollen."),
     ("kv02", "Ich habe schon zwei Angebote. Ich nehme sie trotzdem mit auf, schadet nicht.")],
    [("kv06", "Am Rande: Ich war letzte Woche bei Vellmar, die bauen eine neue Halle. Da kommt Volumen."),
     ("kv01", "Das ist gut. Bitte im Auge behalten, ohne dass wir uns kapazitätsmäßig übernehmen.")],
    [("kv08", "Nur zur Info: Wir hatten am Dienstag einen kurzen Stromausfall, zwanzig Minuten. Alle Maschinen mussten neu referenziert werden."),
     ("kv01", "Wieder das Umspannwerk?"), ("kv08", "Ja. Achalm Energie sagt, es lag am Netzbetreiber."),
     ("kv02", "Ich frage, ob wir eine Entschädigung bekommen. Wohl eher nicht.")],
    [("kv10", "Am Rande: Der Auditor von Brennwald kommt im nächsten Quartal, Prozessaudit nach VDA 6.3."),
     ("kv01", "Dann bitte rechtzeitig vorbereiten, letztes Mal waren wir knapp an der B-Einstufung."),
     ("kv10", "Ich weiß. Wir sind diesmal besser vorbereitet.")],
    [("kv02", "Kurze Zwischenbemerkung: Die Kaffeekasse in der Verwaltung ist leer. Ich habe es einfach mal gesagt."),
     ("kv01", "Darüber reden wir nicht im Protokoll. Laura, bitte streichen.")],
    [("kv06", "Am Rande noch: Ein Wettbewerber aus Tuttlingen ist übernommen worden, von einem Finanzinvestor."),
     ("kv01", "Welcher?"), ("kv06", "Der Drehteilehersteller an der B 14. Die Kunden dort sind unruhig."),
     ("kv01", "Dann gezielt ansprechen. Aber seriös, nicht über den Preis.")],
]


def season(d_):
    m = d_.month
    return "winter" if m in (12, 1, 2) else "spring" if m in (3, 4, 5) else "summer" if m in (6, 7, 8) else "autumn"


def play(T, frag, roles, summary=""):
    """Speak a fragment. roles: {'H': key/name, 'G': ..., 'O': ...}; {H} etc. in text are replaced by first names."""
    from .base import person
    def first(x):
        if x.startswith(("kv", "P1")):
            return person(x)["first"]
        return x.split(" ")[0]
    from . import teams_vary
    key = tuple(t for _, t in frag)
    if len(frag) > 1 or len(frag[0][1].split()) > 4:  # a whole exchange is reused at most three times in all meetings
        if teams_vary.FRAG_SEEN[key] >= teams_vary.LIMIT:
            return
        teams_vary.FRAG_SEEN[key] += 1
    for role, text in frag:
        who = roles.get(role, role)
        txt = text.replace("{SUMMARY}", summary)
        for k, v in roles.items():
            txt = txt.replace("{" + k + "}", first(v))
        if txt.strip():
            T.say(who, txt)

# customer meetings: further topics the two sides bring up (H = K&V host, G = customer)
TOPICS_CUST = [
    [("G", "Noch ein Thema von unserer Seite: CO2-Fußabdruck. Unser Kunde will für jedes Zukaufteil einen Product Carbon Footprint haben, spätestens ab dem nächsten Jahr."),
     ("H", "Das kommt bei allen Automobilkunden gerade. Wir arbeiten daran, haben aber noch keine Werte je Sachnummer."),
     ("G", "Wie wollen Sie das berechnen?"),
     ("H", "Material über die Angaben der Stahlwerke, dazu Strom je Maschinenstunde und die Transporte. Wir haben dafür einen externen Berater, die ersten Werte kommen im Frühjahr."),
     ("G", "Das wäre gut. Bitte für unsere Top-Teile zuerst."), ("H", "Notiert.")],
    [("G", "Wir stellen unsere Abrufe nächstes Jahr auf EDI um, VDA 4905 bzw. das Nachfolgeformat. Können Sie das empfangen?"),
     ("H", "Grundsätzlich ja, unser SAP-Partner hat ein Modul dafür. Wir bräuchten einen Testlauf."),
     ("G", "Dann schicke ich Ihnen den Kontakt unserer IT. Bis dahin bleibt es bei Excel."),
     ("H", "Gern. Ehrlich gesagt sind wir mit Excel auch ganz zufrieden, aber EDI ist natürlich sicherer.")],
    [("G", "Wir brauchen die jährliche Lieferantenselbstauskunft und die REACH- und Konfliktmineralien-Erklärung."),
     ("H", "Die REACH-Erklärung schicke ich Ihnen diese Woche. Konfliktmineralien betreffen uns bei Stahl und Messing eigentlich nicht, wir füllen das Template aber trotzdem aus."),
     ("G", "Bitte im aktuellen CMRT-Format, die alte Version akzeptiert unser System nicht mehr."), ("H", "Ist notiert.")],
    [("G", "Unsere Logistik hat gefragt, ob Sie die Lieferavise früher schicken können. Heute kommen sie oft erst, wenn der LKW schon unterwegs ist."),
     ("H", "Der Avis geht automatisch mit dem Druck des Lieferscheins raus. Wir können den Lieferschein früher buchen, dann kommt auch der Avis früher."),
     ("G", "Das würde reichen. Ein halber Tag Vorlauf wäre ideal."), ("H", "Ich spreche mit unserem Versand.")],
    [("G", "Eine Frage zu den Verpackungen: Wir bekommen immer wieder KLT mit alten Etiketten zurück. Können Sie die vor dem Befüllen entfernen?"),
     ("H", "Das sollte passieren. Ich nehme das als Reklamation an unseren Versand mit."),
     ("G", "Keine formale Reklamation, aber unsere Scanner lesen sonst das falsche Etikett."),
     ("H", "Verstehe. Wir schulen das noch mal.")],
    [("G", "Für nächstes Jahr planen wir einen Hochlauf auf einer neuen Plattform. Die Zeichnungen kommen im ersten Quartal, Serienstart wäre Herbst."),
     ("H", "Um welche Mengen geht es ungefähr?"),
     ("G", "Grob zweihunderttausend Teile im Jahr, verteilt auf fünf Sachnummern."),
     ("H", "Das wäre interessant. Wir brauchen die Zeichnungen so früh wie möglich, damit wir die Kapazität planen können."),
     ("G", "Ich versuche, eine Vorabversion zu bekommen.")],
    [("H", "Von unserer Seite: Wir investieren in eine neue Drehmaschine für Ventilgehäuse und Medizintechnik. Das gibt uns ab Herbst nächsten Jahres zusätzliche Kapazität."),
     ("G", "Das ist gut zu hören. Unsere Abrufe werden eher mehr."),
     ("H", "Deshalb sage ich es. Wenn Sie neue Projekte haben, sprechen Sie uns früh an.")],
    [("G", "Noch zur Rechnungsstellung: Bitte immer unsere Bestellnummer und die Abrufnummer auf die Rechnung, sonst bleibt sie bei uns in der Prüfung hängen."),
     ("H", "Steht beides drauf, die Abrufnummer im Feld Ihre Bestellung. Wenn eine Rechnung hängt, rufen Sie bitte direkt Jörg Hofmann an."),
     ("G", "Mache ich.")],
]

PPAP_EN = ["Design records, that is your drawing", "Engineering change documents, not relevant for the first samples",
           "Customer engineering approval, not needed", "Design FMEA, not applicable, we are build-to-print",
           "Process flow diagram", "Process FMEA", "Control plan", "Measurement system analysis studies, gauge R&R for the critical characteristics",
           "Dimensional results, five parts measured", "Material and performance test results, the 3.1 certificates",
           "Initial process studies, Cpk for the special characteristics", "Qualified laboratory documentation, our accreditation",
           "Appearance approval report, not applicable", "Sample production parts", "Master sample, we keep one",
           "Checking aids", "Customer-specific requirements, your quality agreement", "Part submission warrant"]

SIDE_GL += [
    [("kv06", "Am Rande: Elena hat ihre Prüfung zur Medizinprodukteberaterin bestanden."), ("kv01", "Glückwunsch. Bitte richte es aus."),
     ("kv02", "Und die Prämie dafür ist im Budget, Anja weiß Bescheid.")],
    [("kv08", "Nebenbei: Die Kantine fragt, ob wir das Essen für die Nachtschicht weiter subventionieren. Das sind etwa dreihundert Euro im Monat."),
     ("kv01", "Selbstverständlich. Darüber müssen wir nicht reden."), ("kv02", "Ich gebe es frei.")],
    [("kv10", "Am Rande: Die Messraumklimatisierung muss erneuert werden, die Anlage ist zwanzig Jahre alt. Angebot liegt bei rund vierzigtausend Euro."),
     ("kv01", "Kommt in die Investitionsplanung 2027."), ("kv10", "Wenn sie vorher ausfällt, stehen wir mit der Erstmusterprüfung."),
     ("kv02", "Dann bitte einen Wartungsvertrag als Übergang.")],
    [("kv02", "Kurz zur Versicherung: Die Betriebsunterbrechungsversicherung wird zum Jahreswechsel teurer, plus zwölf Prozent."),
     ("kv01", "Haben wir Alternativen?"), ("kv02", "Der Makler holt Angebote ein. Ich berichte im Dezember.")],
]

HR_GL = [
    [("kv02", "Personalthemen von Anja: Wir suchen weiterhin zwei Zerspanungsmechaniker und einen Einrichter für die Langdreher. Die Anzeigen laufen seit sechs Wochen."),
     ("kv08", "Den Einrichter brauche ich am dringendsten."), ("kv01", "Dann bitte mit Personalberater, auch wenn es Geld kostet."),
     ("kv02", "Wir haben einen Rahmenvertrag mit einem Personalberater in Stuttgart, ich gebe den Auftrag.")],
    [("kv02", "Der Betriebsrat hat die Mehrarbeit für die Samstage im nächsten Monat genehmigt, aber nur für zwei Samstage."),
     ("kv08", "Das reicht für die Rückstände."), ("kv01", "Gut. Bitte die Zusammenarbeit mit dem Betriebsrat so weiterführen.")],
    [("kv02", "Anja bereitet die Mitarbeiterbefragung vor. Die letzte war vor drei Jahren, die Rücklaufquote war damals nur vierzig Prozent."),
     ("kv01", "Machen wir. Aber nur, wenn wir danach auch etwas umsetzen."), ("kv08", "In der Produktion würde ich die Fragebögen auf Papier verteilen, nicht nur online.")],
]

ROUND_GL = [
    ("kv06", ["Von mir nichts mehr.", "Nur: Ich bin nächste Woche zwei Tage bei Kunden in Bayern.", "Ich bin am Freitag nicht erreichbar, Florian vertritt mich."]),
    ("kv08", ["Nichts weiter.", "Nur die Bitte, dass die Investitionsentscheidungen nicht wieder geschoben werden.", "Ich habe nächste Woche Urlaub, Markus vertritt mich."]),
    ("kv10", ["Nichts.", "Die Prüfmittelüberwachung ist auf dem aktuellen Stand, keine offenen Fristen.", "Nächsten Monat ist das Managementreview, bitte Termine freihalten."]),
    ("kv02", ["Von mir auch nichts.", "Nur: Die Spesenabrechnungen bitte bis zum Fünften, sonst gehen sie nicht mehr in den Monat.", "Die Bank kommt nächste Woche zum Jahresgespräch."]),
]

QA_GL = {
    "zahlen": [[("kv06", "Eine Frage zu den Zahlen: Sind die Bonusrückstellungen für Brennwald schon drin?"),
                ("kv02", "Ja, monatlich anteilig. Das ist im Deckungsbeitrag schon abgezogen."), ("kv06", "Danke, dann passt das zu meiner Rechnung.")],
               [("kv08", "Warum ist der Teileumsatz höher als der Umsatz gesamt? Habe ich was übersehen?"),
                ("kv02", "Gutschriften. Die ziehen wir vom Gesamtumsatz ab, aber nicht vom Teileumsatz."), ("kv08", "Ah, okay.")],
               [("kv10", "Sind die Musterteile im Umsatz drin?"), ("kv02", "Ja, aber getrennt ausgewiesen. Das sind nur ein paar tausend Euro im Monat.")]],
    "forderungen": [[("kv06", "Bei den überfälligen Posten: Soll ich die Kunden direkt ansprechen oder macht das Jörg?"),
                     ("kv02", "Erst Jörg mit der Mahnung. Wenn das nichts bringt, du. Der Vertrieb ist die letzte Eskalationsstufe, nicht die erste.")],
                    [("kv01", "Wie lange brauchen wir im Schnitt, bis das Geld da ist?"),
                     ("kv02", "Rund achtunddreißig Tage, gerechnet ab Rechnungsdatum. Die Großen zahlen pünktlich zum Zahlungsziel, die Kleinen streuen.")]],
    "vertrieb": [[("kv02", "Katrin, kannst du die Pipeline nach Wahrscheinlichkeit gewichten? So sagt mir die Summe wenig."),
                  ("kv06", "HubSpot macht das automatisch nach Phase. Gewichtet sind es ungefähr vierzig Prozent der Summe."), ("kv02", "Dann bitte nächstes Mal beide Zahlen.")],
                 [("kv08", "Bei den Musterteilen bitte immer vorher fragen, ob wir die Kapazität haben. Ich will nicht wieder ein Muster zwischen zwei Serienlose quetschen."),
                  ("kv06", "Michael rechnet die Kapazität ja mit. Aber ich nehme es mit.")]],
    "produktion": [[("kv02", "Stefan, die Überstunden in der Produktion: Wo stehen wir?"),
                    ("kv08", "Im Schnitt zweiundzwanzig Plusstunden, bei den Einrichtern deutlich mehr. Abbau im Dezember über den Betriebsurlaub."),
                    ("kv02", "Das sind Rückstellungen, die ich im Abschluss bilden muss. Bitte nicht weiter aufbauen.")],
                   [("kv10", "Stefan, die Messmaschine ist der Engpass, nicht nur die Drehmaschinen. Wenn die Index kommt, brauche ich einen zweiten Messplatz."),
                    ("kv08", "Das sehe ich auch so. Nehmen wir in den Investitionsantrag auf.")]],
}

FIN_GL = [
    [("kv02", "Kurz zu den Finanzen allgemein: Die Liquidität ist gut, die Kreditlinie ist ungenutzt. Die Tilgung des Investitionsdarlehens läuft planmäßig, fünfundsiebzigtausend im Monat."),
     ("kv01", "Und die Steuervorauszahlungen?"), ("kv02", "Sind angepasst. Das Finanzamt hat die Vorauszahlungen für dieses Jahr nach dem Bescheid für 2024 erhöht.")],
    [("kv02", "Zur Liquiditätsplanung: Im November kommt das Weihnachtsgeld, im Dezember die Steuervorauszahlungen. Das sind die beiden Monate mit dem höchsten Abfluss im Jahr."),
     ("kv01", "Reicht das Polster?"), ("kv02", "Ja, problemlos.")],
    [("kv02", "Die Bank hat nach den Halbjahreszahlen gefragt. Ich schicke ihnen die BWA und die Summen- und Saldenliste, wie jedes Jahr."),
     ("kv01", "Bitte mit einer kurzen Kommentierung, gerade wegen der Investition.")],
]

KICKOFF_EN = [
    ("kv07", "Let me also show you how our call-off template looks. You can of course use your own format, as long as these columns are in it."),
    ("kv07", "Column A your part number, B the drawing revision, C the delivery week, D the firm quantity, E and F the forecast for the next two months. And on top the call-off number, which we put on the invoice."),
    ("CE", "We have our own format from our ERP, but it has all of that. The call-off number is in the header."),
    ("kv07", "Perfect. Then please send the file to our sales back office and in copy to me."),
    ("CQ", "On the quality agreement: we will send you our standard. The most important points are the 8D process, change notification six months in advance, and traceability down to the heat."),
    ("kv15", "Change notification: does that include changes of our raw material supplier?"),
    ("CQ", "Yes. Supplier change, process change, change of location. Everything that can influence the part."),
    ("kv15", "Understood. We buy the stainless steel from two mills, both approved. I'll list them in the PPAP."),
    ("CQ", "Good. And for the cleanliness we want the residual dirt analysis on the first samples and then once a quarter."),
    ("kv15", "Once a quarter is fine. We do the extraction in our own lab, the particle analysis we send to an external lab."),
    ("CS", "One commercial question: what is your lead time for the first series delivery after sample approval?"),
    ("kv07", "Four weeks after approval, if the material is in stock. For the stainless parts we usually have it."),
    ("CS", "And if we need more than the forecast at short notice?"),
    ("kv07", "Up to twenty percent above the firm quantity we can usually manage within two weeks. More than that we need to discuss."),
    ("CS", "That's fair. We'll try to keep the forecasts realistic."),
    ("CE", "Who is our contact if Florian is on holiday?"),
    ("kv07", "Our head of sales, Katrin Wagner, and for daily business our sales back office. I'll send you a contact sheet with phone numbers."),
    ("CQ", "And for quality, Dr. Lange?"), ("kv15", "Yes, and her deputy for complaints, Marco Meyer. He speaks English too."),
]

QSV_DE = [
    ("QM", "Ich würde die Gelegenheit nutzen und mit Ihnen die QSV-Punkte durchgehen, die mit dem Zertifikat zusammenhängen. Dann ist das sauber dokumentiert."),
    ("kv10", "Gern."),
    ("QM", "Paragraf drei: Der Lieferant unterhält ein nach ISO 13485 zertifiziertes Qualitätsmanagementsystem und meldet den Ablauf unverzüglich. Das ist der Punkt, über den wir reden."),
    ("kv10", "Richtig. Gemeldet haben wir es zu spät, das ist mein Fehler."),
    ("QM", "Paragraf vier, Änderungsmanagement: Keine Änderungen an Prozess, Material oder Standort ohne unsere Zustimmung. Hat sich da etwas geändert?"),
    ("kv10", "Nein. Gleiche Maschinen, gleiches Material, gleiche Prüfpläne."),
    ("QM", "Paragraf fünf, Rückverfolgbarkeit: Charge bis zur Schmelze, UDI-Lasermarkierung, wo gefordert."),
    ("kv10", "Unverändert. Die Laserbeschriftung macht weiterhin unser Dienstleister, der ist selbst 13485-zertifiziert."),
    ("QM", "Paragraf sechs, Reinigung und Sauberkeit: Restschmutzanalysen je Los bei den Implantatkomponenten, quartalsweise bei den Instrumententeilen."),
    ("kv10", "Läuft. Die letzten Analysen schicke ich Ihnen mit."),
    ("QM", "Paragraf acht, Audits: Wir behalten uns ein Lieferantenaudit vor. Ehrlich gesagt würde ich das nach Ihrer Rezertifizierung gern machen, im Mai oder Juni."),
    ("kv10", "Sehr gern. Wir schlagen Ihnen Termine vor."),
    ("EK", "Und für den Einkauf: Die Preise und Abrufe bleiben unverändert?"), ("P1226", "Ja, das hat mit dem Zertifikat nichts zu tun."),
]

TOPICS_EN = [
    [("G", "Another topic: our customer asks for the carbon footprint per part from next year. Can you provide that?"),
     ("H", "We are working on it. Material data from the steel mills, electricity per machine hour and transport. The first values should be ready next spring."),
     ("G", "Good. Please start with the parts with the highest volume."), ("H", "Will do.")],
    [("G", "We would like to receive the REACH declaration and the conflict minerals report, in the current template."),
     ("H", "Sure, our quality department sends them every year to all customers. I'll make sure you're on the list."),
     ("G", "Thank you.")],
    [("H", "From our side: we are planning to send invoices as ZUGFeRD in the future, that's a PDF with an embedded XML. Can your system read that?"),
     ("G", "I have to ask our accounting. For now, a PDF by e-mail is fine."), ("H", "No problem, we'll ask again before we switch.")],
]

INT_SMALL = [
    [("H", "Hast du einen Kaffee? Ich brauche noch eine Minute."), ("G", "Ich warte. Ich habe sowieso noch die Liste offen.")],
    [("G", "Sorry, ich komme gerade aus der Halle, da war ein Gabelstapler im Weg."), ("H", "Kein Stress.")],
    [("H", "Bist du wieder fit? Du warst doch letzte Woche krank."), ("G", "Geht wieder, danke. Halb Reutlingen hat gerade was.")],
]

INTERNAL_EXT2 = {
    "MEET-065": [("kv02", "Was haben wir an Sicherheiten, abgesehen vom Eigentumsvorbehalt?"), ("kv03", "Nichts. Keine Bürgschaft, keine Abtretung."),
                 ("kv02", "Dann ist die Versicherung das Einzige. Bitte die Meldefrist nicht verpassen, das sind meines Wissens sechzig Tage nach Fälligkeit."),
                 ("kv03", "Ich schaue in die Police. Ich glaube, es sind neunzig Tage, aber sicher ist sicher."),
                 ("kv06", "Und wie kommuniziere ich das intern? Die Fertigung fragt schon, warum die Kornmayer-Teile so drängeln."),
                 ("kv02", "Noch gar nicht. Erst wenn wir die Liefersperre beschließen."),
                 ("kv06", "Okay. Dann bleibt es bei mir.")],
    "MEET-069": [("kv01", "Haben wir eigentlich bei anderen Kunden ein ähnliches Risiko?"),
                 ("kv02", "Ich habe die Liste der Kreditlimits im Juli durchgesehen. Kornmayer war der einzige mit schlechter Bonität und hohem Saldo."),
                 ("kv03", "Bei zwei kleineren Automotive-Kunden sehe ich längere Zahlungsziele, aber keine Ausfälle."),
                 ("kv01", "Dann bitte die beiden monatlich beobachten. Und die Kreditlimits jedes Quartal überprüfen, nicht nur einmal im Jahr."),
                 ("kv02", "Machen wir. Ich nehme es in den Monatsbericht auf.")],
    "MEET-072": [("kv04", "Darf ich kurz zeigen, wie die XRechnungen bei uns ankommen? Thomas hat das noch nie gesehen."),
                 ("kv05", "Gern."), ("kv04", "Die XML-Datei kommt per Mail an rechnungseingang, ich öffne sie im Viewer, dann sehe ich die Positionen, die Bestellnummer, wenn vorhanden, und die Bankverbindung."),
                 ("kv05", "Und wie prüfst du gegen die Bestellung?"),
                 ("kv04", "Händisch. Ich habe SAP daneben offen und vergleiche Menge und Preis je Position mit Bestellung und Wareneingang."),
                 ("kv05", "Das ist viel Arbeit."), ("kv03", "Deshalb schauen wir uns im nächsten Jahr eine automatische Rechnungsprüfung an.")],
    "MEET-026": [("P1206", "Willst du die Wellen und Bolzen auch noch sehen? Damit du sicher bist, dass sich da nichts geändert hat."),
                 ("kv07", "Ja, kurz.")],
}

BRNO_MORE = [
    ("CQ", "What is the timeline for the samples? We would like to approve before the first series call-off in July."),
    ("kv15", "The material is ordered, the programs are written. Samples will be produced in the week after next, measurement takes three days, so you will have them in about two and a half weeks."),
    ("CQ", "That's tight but fine. We will measure on our side within one week."),
    ("kv07", "And if there are findings, we can still deliver the first series under a deviation permit?"),
    ("CQ", "Only for minor findings, and only with a written deviation. For critical characteristics, no."),
    ("kv15", "Understood. The critical ones on your drawings are the bearing seat and the thread, we will measure them one hundred percent on the samples."),
    ("CS", "One more thing on the forecast: our project with the end customer ramps up in the autumn, so from October the quantities will roughly double."),
    ("kv07", "Thank you, that is important for us. We will plan the capacity on the long-turning machines accordingly."),
    ("CS", "We will confirm it with the September call-off at the latest."),
]

INTERNAL_EXT3 = {
    "MEET-065": [("kv03", "Ich habe noch die Zahlungshistorie angeschaut. Bis Juni haben die immer pünktlich gezahlt, im Juli schon zehn Tage später, und seit August gar nicht mehr."),
                 ("kv02", "Das ist das klassische Muster. Hätten wir das im Juli sehen können?"),
                 ("kv03", "Theoretisch ja. Zehn Tage Verzug fallen bei uns aber nicht auf, das haben viele."),
                 ("kv02", "Dann sollten wir eine Auswertung einführen: Kunden, deren Zahlungsverhalten sich um mehr als zehn Tage verschlechtert. Kannst du das aus DATEV ziehen?"),
                 ("kv03", "Aus der OPOS-Liste ja, mit etwas Handarbeit. Ich baue eine Vorlage."),
                 ("kv06", "Und schick mir die Liste auch, dann weiß ich, bei welchen Kunden ich mal nachfragen sollte."),
                 ("kv02", "Gut. Dann haben wir für heute alles. Ich schreibe das kurz zusammen.")],
    "MEET-069": [("kv01", "Noch zu den Mitarbeitern bei Kornmayer: Die suchen ja jetzt neue Arbeitsplätze. Da sind gute Dreher dabei."),
                 ("kv02", "Das ist ein heikles Thema. Wir sollten nicht aktiv abwerben, solange das Verfahren läuft."),
                 ("kv01", "Nicht abwerben. Aber wenn sich jemand bei uns bewirbt, nehmen wir ihn gern."),
                 ("kv02", "Einverstanden. Ich sage Anja Bescheid."),
                 ("kv03", "Und für den Jahresabschluss brauche ich die Entscheidung über die Wertberichtigung schriftlich. Am besten als Beschluss der Geschäftsführung."),
                 ("kv01", "Bekommst du. Laura bereitet ihn vor, wir unterschreiben beide."),
                 ("kv02", "Dann noch mal: Das hier bleibt im Raum. Danke euch.")],
    "MEET-072": [("kv05", "Eine letzte Frage: Wie viele Rechnungen kommen eigentlich noch auf Papier?"),
                 ("kv04", "Eine Handvoll im Monat, meistens kleine Handwerker. Die scanne ich ein und lege sie zum Beleg."),
                 ("kv03", "Ab 2027 müssen die auch elektronisch kommen, dann ist das Thema durch.")],
}

FORECAST_GL = [("kv01", "Und der Ausblick auf den nächsten Monat? Katrin, was sagen die Abrufe?")]

BRNO_MORE += [
    ("CE", "Packaging: we prefer small load carriers, the KLT 4147, with a maximum weight of fifteen kilos per box. Our operators lift them by hand."),
    ("kv07", "That fits our standard. For the shafts we use inserts so they don't touch each other. Is that acceptable?"),
    ("CQ", "Yes, please, the bearing seats must not be damaged. Plastic inserts, no cardboard, because of the cleanliness."),
    ("kv07", "Plastic inserts, noted. And the boxes go back to us empty with the forwarder?"),
    ("CE", "Yes, we collect the empties and give them to your forwarder when he delivers. We'll keep an account of the boxes."),
    ("kv07", "Good. Our logistics manager, Uwe Krüger, will send you the box account monthly."),
    ("CS", "Then I think we have covered everything. Florian, Michael, thank you for the preparation, this was very structured."),
]

VELLMAR_AUDIT = [
    ("QM", "Wer macht das Rezertifizierungsaudit bei Ihnen, und wie lange dauert es?"),
    ("kv10", "Die CertAlb, derselbe Leadauditor wie beim letzten Mal. Zwei Tage vor Ort, mit Schwerpunkt Produktion der Medizinteile, Reinigung, Rückverfolgbarkeit und Reklamationsmanagement."),
    ("QM", "Werden auch die Sonderfreigaben angeschaut?"),
    ("kv10", "Ja, das gehört dazu. Wir hatten im letzten Jahr zwei Sonderfreigaben, beide mit Kundenzustimmung."),
    ("QM", "Und wann haben Sie das Zertifikat dann in der Hand?"),
    ("kv10", "Erfahrungsgemäß ein bis zwei Tage nach dem Audit als PDF, das Original kommt per Post. Ich schicke Ihnen das PDF sofort."),
    ("EK", "Könnten Sie uns bitte auch eine kurze Bestätigung schicken, dass die Lieferungen bis dahin unter denselben Bedingungen laufen? Unser Wareneingang braucht das für die Akte."),
    ("P1226", "Das schreibe ich Ihnen heute zusammen mit Frau Langes Unterlagen."),
]

INTERNAL_EXT4 = {
    "MEET-065": [("kv06", "Eins noch: Kornmayer hat gestern einen neuen Abruf geschickt, für Oktober. Ganz normale Mengen."),
                 ("kv02", "Das ist entweder Optimismus oder sie wollen noch so viel Ware wie möglich bekommen."),
                 ("kv03", "Im Zweifel das Zweite."),
                 ("kv02", "Dann bitte den Abruf in SAP anlegen, aber mit Liefersperre-Vermerk, bis wir in der GL entschieden haben."),
                 ("kv06", "Mache ich. Die Fertigung plant dann erst mal nur, was schon im Material ist.")],
    "MEET-069": [("kv02", "Zur Bank: Ich würde das Thema beim Jahresgespräch im November aktiv ansprechen, bevor sie es aus der Presse erfahren."),
                 ("kv01", "Richtig. Was sagst du ihnen?"),
                 ("kv02", "Einmaleffekt, ausreichend Liquidität, Investition in die Index trotzdem tragbar, keine weiteren Kunden mit vergleichbarem Risiko."),
                 ("kv01", "Gut. Und die Warenkreditversicherung?"),
                 ("kv03", "Ist informiert, die Schadensmeldung geht diese Woche raus. Die Versicherung zahlt erst nach Eröffnung des Verfahrens, und nur bis zum Limit."),
                 ("kv02", "Das Limit war dreihunderttausend, das deckt den Großteil. Mit Selbstbehalt bleiben wir auf einem Teil sitzen."),
                 ("kv01", "Dann ist das zumindest nicht so schlimm, wie es zuerst aussah.")],
}

INTRO_EN = [
    ("CS", "Maybe a short round of introductions first, since we haven't all met. I'm head of strategic purchasing, I've been with the company for eight years, before that I worked for a German automotive supplier in Mladá Boleslav."),
    ("CE", "I'm in operational purchasing, I will send you the call-offs and I'm your contact for anything about orders and deliveries."),
    ("CQ", "I'm responsible for supplier quality. I will handle the sample approval, the quality agreement and, I hope not, complaints."),
    ("kv07", "Thank you. I'm the key account manager for automotive, I've been with Kleinert & Vogt for six years. Before that I was in sales at a machine tool manufacturer."),
    ("kv15", "I'm head of engineering. My team does the process planning, the CNC programs and the cost calculation. For anything technical on the drawings, I'm your contact."),
]
INT_CLOSE = [
    [("H", "Wer schreibt das Protokoll?"), ("G", "Ich mache das, schicke es heute noch rum."), ("H", "Danke. Und bitte nur an uns drei.")],
    [("H", "Dann machen wir hier Schluss. Ich schreibe eine kurze Notiz."), ("G", "Schick sie mir bitte auch, dann habe ich die Punkte für meine Liste.")],
]

BRNO_END = [
    ("kv07", "Let me go through the next steps, so nobody is surprised."),
    ("kv07", "One: you send the final July call-off next week. Two: Michael sends the PPAP plan and the samples in about two and a half weeks. Three: you send us the quality agreement and the label specification."),
    ("kv07", "Four: our quality manager sends you our IATF certificate today. Five: I send you the contact sheet and the minutes."),
    ("CS", "And six: we plan the visit in September. I will send dates."),
    ("kv07", "Exactly. Anything I forgot?"),
    ("CQ", "The cleanliness specification for the shafts. I'll attach it to the quality agreement."),
    ("kv15", "Thank you, then I can include it in the sample measurement."),
]
INT_EXTRA = {
    "MEET-065": [("kv06", "Darf ich noch was fragen: Wenn wir sperren und die zahlen dann doch, liefern wir dann sofort wieder?"),
                 ("kv02", "Sofort, wenn die überfälligen Posten bezahlt sind. Die nicht fälligen lassen wir laufen. Und für neue Lieferungen dann Vorkasse oder kürzeres Zahlungsziel."),
                 ("kv03", "Ich würde vierzehn Tage netto vorschlagen, ohne Skonto."), ("kv02", "Einverstanden."),
                 ("kv06", "Und wer sagt es ihnen? Ich würde es gern persönlich machen, bevor das Schreiben kommt. Wir arbeiten seit Jahren zusammen."),
                 ("kv02", "Mach das, aber am selben Tag, an dem das Schreiben rausgeht. Nicht vorher."),
                 ("kv06", "Okay. Das wird ein unangenehmes Telefonat.")],
    "MEET-069": [("kv01", "Wie hoch ist eigentlich der Wert der fertigen Teile, die bei uns im Lager stehen?"),
                 ("kv03", "Zu Herstellkosten etwa fünfundzwanzigtausend Euro, schätzt Stefan. Ich bekomme die genaue Zahl aus der Inventur."),
                 ("kv01", "Und Material, das nur für Kornmayer taugt?"), ("kv03", "Nichts Nennenswertes, sagt Thomas. Das Stangenmaterial ist Standard."),
                 ("kv01", "Dann fragen wir den Verwalter, ob er die Teile abnimmt. Wenn er den Betrieb fortführt, braucht er sie ja."),
                 ("kv02", "Und wenn er fortführt, liefern wir dann wieder?"),
                 ("kv01", "Nur gegen Vorkasse oder mit Zahlungszusage des Verwalters. Das ist nicht verhandelbar.")],
}
