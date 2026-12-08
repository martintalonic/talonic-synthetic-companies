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
         ("H", "Ruhig. Wir hatten ja Betriebsurlaub bis zum zweiten Januar, das tut allen gut."),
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
     ("G", "That's what I have too."), ("H", "Great. I'll send the minutes today.")],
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
    for role, text in frag:
        who = roles.get(role, role)
        txt = text.replace("{SUMMARY}", summary)
        for k, v in roles.items():
            txt = txt.replace("{" + k + "}", first(v))
        if txt.strip():
            T.say(who, txt)
