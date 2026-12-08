"""Microsoft Teams: meeting transcripts (.vtt, as Teams exports them) and meeting notes (.docx).

Scope: every meeting of reuniones.csv in the document window (Jun - Nov 2026) plus the key earlier customer and topic
meetings. Routine meetings (weekly production meeting, monthly management meeting) are built from the ground truth
of that week / month; the customer and topic meetings are hand-written in teams_kunden.py.

Folders (OneDrive of the organiser, as Teams stores them):
    Reuniones - Teams/<Organisator>/Aufzeichnungen/<Titel>-<JJJJMMTT>_<HHMMSS>-Besprechungstranskript.vtt
    Reuniones - Teams/<Organisator>/Besprechungsnotizen/<each organiser's own naming>.docx
"""
import datetime as dt
import re
from collections import defaultdict
from decimal import Decimal

import docs
from .base import (IDX, V, out, rel, register, dec, pd, q2, D, TD, person, contact_of, cust, rng, hnum, de, dd,
                   MONTHS_DE, WD_DE, in_docs, comun)
from . import base

KEY_EARLY = ["MEET-002", "MEET-006", "MEET-011", "MEET-016", "MEET-018", "MEET-026", "MEET-033", "MEET-040",
             "MEET-049"]
SAMPLE_IDS = ["MEET-059", "MEET-062", "MEET-049", "MEET-018"]

# the machine park (fictional, stable across meetings)
MACH = [("Index G220", "Halle 1, Platz 3", "Ventilgehäuse"), ("DMG Mori NLX 2500", "Halle 1, Platz 7", "Sensorgehäuse Alu"),
        ("Citizen L20", "Halle 2, Langdreher 5", "Wellen und Bolzen"), ("Traub TNL20", "Halle 2, Langdreher 2", "Medizinteile"),
        ("Hermle C 32", "Halle 1, Fräsen 1", "Ventilgehäuse Fräsbearbeitung"),
        ("Studer S33", "Halle 3, Schleiferei", "Wellen Lagersitz"), ("Index MS32", "Halle 2, Mehrspindler", "Messingteile"),
        ("Star SR-32J", "Halle 2, Langdreher 8", "Medizinteile")]
INCIDENTS = [
    ("Index G220", "Spindel 2 hat seit Donnerstag Temperaturwarnungen, Service von CNC-Service Hohenlohe ist für Mittwoch bestellt"),
    ("Citizen L20", "der Stangenlader hat zweimal blockiert, wir haben die Führungsbuchse getauscht"),
    ("DMG Mori NLX 2500", "Kühlmittelpumpe macht Geräusche, Ersatzpumpe liegt im Lager"),
    ("Hermle C 32", "Achse Y wird nächste Woche neu vermessen, Laser-Messung ist bestellt"),
    ("Studer S33", "Schleifscheibe musste außerplanmäßig gewechselt werden, Rundheit war grenzwertig"),
    ("Index MS32", "Spänefördereinrichtung ist zweimal ausgefallen, Haustechnik hat den Motor getauscht"),
    ("Traub TNL20", "Software-Update der Steuerung ist für Samstag eingeplant"),
    ("Star SR-32J", "Messprotokolle der Erstteile mussten zweimal wiederholt werden, liegt am Messmittel, nicht an der Maschine"),
]
FILL_DE = ["Ja.", "Mhm.", "Genau.", "Okay.", "Passt.", "Gut.", "Ja, genau.", "Alles klar.", "Verstanden.", "Ja, klar."]
LOWER_OK = {"Wir", "Das", "Die", "Der", "Ich", "Und", "Dann", "Bei", "Im", "In", "Es", "Da", "Den", "Mit", "Für", "Wenn",
            "Aber", "Ab", "Auf", "Nach", "Unser", "Unsere", "Bitte"}
FILL_EN = ["Yes.", "Okay.", "Right.", "Sure.", "Understood.", "Great.", "Yes, exactly."]


# ---------------------------------------------------------------- transcript builder
class Tx:
    def __init__(self, seed, lang="de"):
        self.seed, self.lang = seed, lang
        self.r = rng("teams", seed)
        self.cues = []  # (speaker, text)
        self.turns = []  # index of the first cue of each turn
        self.last = None

    def say(self, who, text):
        """who: org key / P-number / a plain name. Long turns are cut into cues of one or two sentences."""
        name = who if " " in who and not who.startswith(("kv", "P1")) else person(who)["name"]
        self.turns.append(len(self.cues))
        fw = text.split(" ", 1)[0]
        if self.lang == "de" and fw in LOWER_OK and len(text) > 40 and self.r.random() < 0.16:
            text = self.r.choice(["Ähm, ", "Also, ", "Ähm, ", "Ja, also "]) + fw.lower() + text[len(fw):]
        sents = [s.strip() for s in _split(text) if s.strip()]
        buf = []
        for s in sents:
            buf.append(s)
            if len(" ".join(buf)) > 70 or self.r.random() < 0.45:
                self._cue(name, " ".join(buf))
                buf = []
        if buf:
            self._cue(name, " ".join(buf))
        self.last = name

    def _cue(self, name, text):
        from . import teams_vary
        t = teams_vary.govern(self, name, text)
        if t:
            self.cues.append((name, t))

    def ack(self, who):
        self.say(who, self.r.choice(FILL_DE if self.lang == "de" else FILL_EN))

    def words(self):
        return sum(len(t.split()) for _, t in self.cues)

    def vtt(self, path, start=None):
        r = rng("vtt", self.seed)
        uid = docs.h(self.seed, "uuid", n=32)
        uid = f"{uid[:8]}-{uid[8:12]}-{uid[12:16]}-{uid[16:20]}-{uid[20:]}"
        t = r.uniform(2.0, 9.0)
        lines = ["WEBVTT", ""]
        prev = None
        for i, (spk, txt) in enumerate(self.cues):
            dur = max(1.0, len(txt) / r.uniform(12.5, 15.0))
            gap = r.uniform(0.2, 1.0) if spk == prev else r.uniform(0.5, 2.2)
            if r.random() < 0.04:
                gap += r.uniform(3, 12)
            t += gap
            lines += [f"{uid}/{i + 12}-0", f"{_ts(t)} --> {_ts(t + dur)}", f"<v {spk}>{txt}</v>", ""]
            t += dur
            prev = spk
        docs.write_text(path, "\n".join(lines))
        return t


def _split(text):
    """Sentences, without cutting after abbreviations, ordinals ('12. Oktober') or 'Mio. €'."""
    out_, cur = [], ""
    for i, ch in enumerate(text):
        cur += ch
        if ch in ".?!" and (i + 1 == len(text) or text[i + 1] == " "):
            nxt = text[i + 2:i + 3]
            prev = cur[:-1].split(" ")[-1] if cur[:-1].split(" ") else ""
            if i + 1 < len(text) and (not nxt.isupper() or prev.isdigit() or prev in ABBR):
                continue
            out_.append(cur)
            cur = ""
    if cur:
        out_.append(cur)
    return out_


ABBR = {"z.", "B.", "ca.", "Nr.", "bzw.", "Dr.", "u.", "a.", "d.", "h.", "inkl.", "Stk.", "KW.", "ggf.", "Mio", "T€", "Pos.",
        "LS", "St.-Nr.", "Abs.", "S.", "rev.", "Rev.", "No.", "approx.", "z", "ca", "Nr", "bzw", "Dr", "inkl", "Stk", "ggf", "Pos", "Abs"}


def _ts(t):
    hh, rem = divmod(t, 3600)
    mi, s = divmod(rem, 60)
    return f"{int(hh):02d}:{int(mi):02d}:{s:06.3f}"


def eur_s(x, dec_=0):
    """Amounts as people say them: 'eins Komma acht Millionen' is too much; we say '1,84 Millionen' / '23.400 Euro'."""
    x = Decimal(str(x))
    if abs(x) >= 1000000:
        return f"{de(x / 1000000, 2)} Millionen"
    return f"{de(x, dec_)} Euro"


def mio(x):
    return f"{de(Decimal(str(x)) / 1000000, 2)} Mio. €"


def teur(x):
    return f"{de(Decimal(str(x)) / 1000, 0)} T€"


def pct(x, d=1):
    return f"{de(Decimal(str(x)) * 100, d)} %"


# ---------------------------------------------------------------- truth figures
def _ent_by_date():
    g = defaultdict(list)
    for e in V.entregas:
        g[e["datum"]].append(e)
    return g


def _pieces(ls):
    return sum(int(Decimal(l["menge"])) for l in IDX()["enl"].get(ls, []))


def deliveries_between(a, b):
    """Deliveries (not free replacements) in [a, b]: {customer: (n_deliveries, pieces)}."""
    res = defaultdict(lambda: [0, 0])
    for e in V.entregas:
        if a.isoformat() <= e["datum"] <= b.isoformat():
            res[e["kunde"]][0] += 1
            res[e["kunde"]][1] += _pieces(e["lieferschein"])
    return res


def backlog_at(d_):
    """Order lines ordered more than 4 weeks before d_ and not completely delivered by d_ (Lieferrückstand)."""
    X = IDX()
    deliv = defaultdict(Decimal)
    for e in V.entregas:
        if e["datum"] < d_.isoformat():
            for l in X["enl"][e["lieferschein"]]:
                deliv[(l["auftrag"], l["auftrag_pos"])] += Decimal(l["menge"])
    lim = (d_ - TD(days=28)).isoformat()
    res = defaultdict(lambda: [0, 0])
    for o in V.pedidos_venta:
        if o["datum"] > lim or o["typ"] == "Kostenlose Ersatzlieferung":
            continue
        for l in X["pvl"][o["auftrag"]]:
            if l["status"] == "storniert":
                continue
            rest = Decimal(l["menge"]) - deliv[(o["auftrag"], l["pos"])]
            if rest > 0 and Decimal(l["geliefert"] or 0) > deliv[(o["auftrag"], l["pos"])]:
                res[o["kunde"]][0] += 1
                res[o["kunde"]][1] += int(rest)
    return res


def headcount(d_, dept=None):
    s = d_.isoformat()
    return [e for e in V.empleados if e["eintritt"] <= s and (not e["austritt"] or e["austritt"] >= s)
            and (dept is None or e["abteilung"] in dept)]


def sick(d_, dept=None):
    ids = {e["personalnummer"] for e in headcount(d_, dept)}
    s = d_.isoformat()
    return [a for a in V.abwesenheiten if a["art"] in ("Krankheit", "Kind krank") and a["personalnummer"] in ids
            and a["von"] <= s <= a["bis"]]


def sick_rate_month(y, m, dept=None):
    days = [D(y, m, k) for k in range(1, comun.month_end(y, m).day + 1)]
    days = [x for x in days if base.is_bd(x) and not base.in_shutdown(x)]
    if not days:
        return Decimal(0)
    tot = n = 0
    for x in days[::3]:
        hc = len(headcount(x, dept))
        tot += len(sick(x, dept))
        n += hc
    return Decimal(tot) / Decimal(n) if n else Decimal(0)


def revenue(a, b, by_cust=False):
    tot, per = Decimal(0), defaultdict(Decimal)
    for f in V.facturas_venta:
        if a.isoformat() <= f["datum"] <= b.isoformat():
            v = dec(f["netto"]) * (1 if f["art"] == "RE" else -1)
            tot += v
            per[f["kunde"]] += v
    return per if by_cust else tot


def margins(a, b):
    """Contribution per customer on part lines: revenue - quantity x Herstellkosten."""
    X = IDX()
    rev, cost = defaultdict(Decimal), defaultdict(Decimal)
    for f in V.facturas_venta:
        if f["art"] != "RE" or not (a.isoformat() <= f["datum"] <= b.isoformat()):
            continue
        for l in X["fvl"][f["beleg"]]:
            if l["zeilenart"] == "teil" and l["artikel"] in X["art"]:
                rev[f["kunde"]] += dec(l["betrag"])
                cost[f["kunde"]] += dec(l["menge"]) * dec(X["art"][l["artikel"]]["herstellkosten"])
    return {k: (rev[k], rev[k] - cost[k]) for k in rev}


_EV = None


def open_items(at):
    """Open customer items (gross) at a date, per invoice: {beleg: (kunde, rest, faellig)}."""
    global _EV
    if _EV is None:
        _EV = defaultdict(list)
        for a in V.cobros_aplicaciones:
            _EV[a["beleg"]].append((a["datum"], dec(a["betrag"]) + dec(a["skonto"])))
        _EV["2530445"].append(("2025-07-16", Decimal("59918.29")))
        _EV["2540012"].append(("2025-07-16", Decimal("-59918.29")))
    s = at.isoformat()
    res = {}
    for f in V.facturas_venta:
        if f["datum"] > s:
            continue
        gross = dec(f["brutto"]) * (1 if f["art"] == "RE" else -1)
        paid = sum((v for d_, v in _EV.get(f["beleg"], []) if d_ <= s), Decimal(0))
        rest = gross - paid
        if abs(rest) >= Decimal("0.005"):
            res[f["beleg"]] = (f["kunde"], rest, pd(f["faellig"]))
    return res


def deals_open(at):
    s = at.isoformat()
    return [x for x in V.hubspot_deals if x["erstellt"] <= s and (not x["abschluss"] or x["abschluss"] > s)]


def short(code):
    return cust(code)["kurzname"]


def kw(d_):
    return d_.isocalendar()[1]


# ---------------------------------------------------------------- more truth figures
SHIFT_TEAMS = [("Frühschicht", "Wechselschicht Früh/Spät"), ("Spätschicht", "Wechselschicht Früh/Spät/Nacht"),
               ("Nachtschicht", "Nachtschicht")]
NEAR_MISS = ["Ein Kollege ist an der Säge fast über einen Stangenrest gestolpert, der lag im Gang. Bitte die Gänge frei halten.",
             "An der Index G220 war die Schutztür offen, während jemand gemessen hat. Das geht nicht, auch nicht kurz.",
             "Ein Stapler ist im Wareneingang zu schnell um die Ecke gefahren, da stand jemand mit dem Hubwagen. Ist nichts passiert.",
             "Kühlschmierstoff auf dem Boden vor der Hermle, da ist einer ausgerutscht, aber nicht gefallen. Die Ölbindemittel-Station war leer.",
             "Beim Spänecontainer-Wechsel hat jemand ohne Handschuhe angefasst. Schnittverletzung, nur ein Pflaster, ist im Verbandbuch.",
             "Die Absaugung an der Schleiferei war über Nacht aus, morgens war Ölnebel in der Halle. Haustechnik hat den Filter getauscht."]
MACH_STATUS = ["läuft stabil", "läuft, aber mit erhöhtem Werkzeugverschleiß", "läuft im Dreischichtbetrieb",
               "hatte Freitag einen Alarm an der Hydraulik, seitdem ruhig", "läuft, Rüstzeiten sind das Thema",
               "ist voll ausgelastet bis Ende nächster Woche", "hat noch Kapazität in der Nachtschicht"]


def receipts_between(a, b):
    """Goods receipts by supplier: {supplier code: [(text, unit, qty)]}"""
    res = defaultdict(list)
    for g in V.recepciones:
        if a.isoformat() <= g["datum"] <= b.isoformat():
            res[g["lieferant"]].append((g["text"], g["einheit"], Decimal(g["menge"])))
    return res


def calloff_total(code, month):
    """Firm quantity and forecast of the call-off schedule(s) for a customer and month (YYYY-MM)."""
    rows = [x for x in V.lieferabrufe if x["kunde"] == code and x["monat"] == month]
    fest = sum(int(x["menge_fest"] or 0) for x in rows)
    p1 = sum(int(x["prognose_folgemonat"] or 0) for x in rows)
    return fest, p1, rows


def sup_name(code):
    from .base import supplier
    return supplier(code)["short"]


def say_qty(unit, q):
    if unit == "kg":
        return f"{de(q, 0)} Kilo"
    return f"{de(q, 0)} {'Stück' if unit == 'Stk' else unit}"


def say_block(T, lines, cap=1, ack=None):
    """Speak a block of (who, text) lines unless the same block has already been spoken `cap` times in any meeting."""
    from . import teams_vary
    if not lines:
        return False
    key = tuple(t for _, t in lines)
    if teams_vary.FRAG_SEEN[key] >= cap:
        return False
    teams_vary.FRAG_SEEN[key] += 1
    for who, txt in lines:
        T.say(who, txt)
        if ack and ack[0].random() < ack[2]:
            T.ack(ack[0].choice(ack[1]))
    return True


# ---------------------------------------------------------------- rotating topics (production) and strategy items (GL)
PROD_TOPICS = [
    ("Rüstzeitreduzierung", [
        ("kv08", "Thema der Woche: Rüsten. Wir haben im Juni mit dem Rüstworkshop an der Citizen angefangen. Markus, wo stehen wir?"),
        ("kv09", "Wir haben die Rüstzeit an der Citizen von gut zwei Stunden auf achtzig Minuten runter. Hauptsächlich, weil die Werkzeuge jetzt voreingestellt kommen und die Spannzangen am Wagen liegen."),
        ("kv08", "Das ist gut. Und an den anderen Langdrehern?"),
        ("kv09", "Da fehlen uns die Werkzeugwagen. Ich habe drei bestellt, aber Thomas sagt, die kommen erst in vier Wochen."),
        ("kv08", "Dann leih dir den Wagen von der Citizen, wenn die gerade Serie fährt. Ich will das Ergebnis nicht nur an einer Maschine sehen."),
        ("kv09", "Mach ich. Wir dokumentieren das mit Fotos, dann kann die Spätschicht es nachmachen."),
        ("kv10", "Und bitte beim ersten Teil nach dem Rüsten trotzdem die volle Erstteilprüfung. Schneller rüsten heißt nicht, weniger prüfen."),
        ("kv09", "Klar. Das ist im Ablauf drin."),
    ]),
    ("Kühlschmierstoff", [
        ("kv10", "Kurzer Punkt zum Kühlschmierstoff. Die Konzentrationsmessung letzte Woche war an zwei Maschinen zu niedrig, unter vier Prozent."),
        ("kv09", "Welche?"),
        ("kv10", "Index MS32 und die Hermle. Bei der Hermle auch der pH-Wert grenzwertig."),
        ("kv09", "Die Hermle hatten wir nach dem Leck nachgefüllt, da hat wohl jemand nur Wasser genommen."),
        ("kv08", "Das darf nicht passieren. Nachfüllen nur mit dem Mischgerät, das hängt doch daneben."),
        ("kv11", "Die Gebinde von Kühlschmierstoffe Neckar sind letzte Woche gekommen, Konzentrat ist genug da."),
        ("kv10", "Ich messe Donnerstag noch mal nach. Wenn es dann nicht passt, muss die Hermle komplett gereinigt werden, das kostet uns einen Tag."),
        ("kv08", "Bitte nicht. Markus, sprich das in allen drei Schichten an."),
    ]),
    ("5S-Audit", [
        ("kv08", "Das 5S-Audit letzte Woche. Ergebnis: Halle 1 vierundachtzig Prozent, Halle 2 einundsiebzig, Halle 3 achtundachtzig."),
        ("kv09", "Halle 2 ist der Langdreherbereich, da liegen halt immer Stangenreste rum."),
        ("kv08", "Genau das ist das Problem. Die Reststücke gehören in den Container, nicht unter die Maschine. Und die Messmittel lagen offen auf der Maschine."),
        ("kv10", "Das mit den Messmitteln ist mir wichtig, die Bügelmessschrauben müssen in den Schrank, sonst stimmt die Kalibrierung nicht mehr."),
        ("kv09", "Ich rede mit den Schichtführern. Bis zum nächsten Audit sind wir über achtzig."),
        ("kv08", "Das ist das Ziel. Und vor dem IATF-Audit machen wir noch einen Rundgang."),
    ]),
    ("Druckluft", [
        ("kv11", "Haustechnik hat gemeldet, dass der Kompressor nachts durchläuft, obwohl in Halle 3 keine Schicht ist."),
        ("kv08", "Leckage?"),
        ("kv11", "Wahrscheinlich. Sie haben mit dem Ultraschallgerät gesucht und elf Leckagen gefunden, die meisten an den Schnellkupplungen."),
        ("kv08", "Elf. Das kostet uns richtig Strom. Wann sind die repariert?"),
        ("kv11", "Diese Woche, die Kupplungen sind bestellt. Und wir sperren nachts den Strang für Halle 3 ab."),
        ("kv09", "Aber bitte nicht den Strang für die Schleiferei, die Studer braucht Luft für die Abdeckung."),
        ("kv11", "Ist notiert."),
    ]),
    ("Säge und Zuschnitt", [
        ("kv09", "Die Säge ist unser Engpass. Wir sägen in zwei Schichten und kommen trotzdem nicht hinterher, wenn alle Langdreher gleichzeitig neues Material brauchen."),
        ("kv08", "Die Langdreher brauchen doch ganze Stangen?"),
        ("kv09", "Die Langdreher ja, aber die Index und die DMG brauchen Abschnitte. Und das Edelstahl schneidet sich langsam."),
        ("kv08", "Können wir Zuschnitt beim Händler kaufen? Stahlkontor bietet das an."),
        ("kv11", "Bietet sie an, kostet aber pro Schnitt. Thomas hat das mal gerechnet, das waren um die acht Prozent mehr auf den Materialpreis."),
        ("kv08", "Bei den großen Durchmessern könnte sich das lohnen. Ich nehme das mit zu Thomas."),
    ]),
    ("Messraum", [
        ("kv10", "Messraum. Die neue Software für die Zeiss ist installiert. Die Prüfprogramme laufen, aber zwölf Programme müssen noch umgestellt werden."),
        ("kv09", "Welche?"),
        ("kv10", "Die Medizinteile. Da brauchen wir die Freigabe vom Kunden, wenn sich das Prüfverfahren ändert."),
        ("kv08", "Wie lange dauert das?"),
        ("kv10", "Zwei bis drei Wochen. Bis dahin messen wir mit dem alten Programm auf dem zweiten Rechner."),
        ("kv09", "Dann bitte die Messzeiten für die Spätschicht reservieren, sonst stehen meine Leute wieder in der Schlange."),
        ("kv10", "Machen wir. Lisa stellt den Plan in Teams."),
    ]),
    ("Überstunden und Arbeitszeitkonten", [
        ("kv08", "Arbeitszeitkonten. Anja hat mir die Liste geschickt. In der Fertigung haben wir im Schnitt zweiundzwanzig Plusstunden, einige über sechzig."),
        ("kv09", "Das sind die Einrichter. Die werden halt überall gebraucht."),
        ("kv08", "Über sechzig dürfen wir nach der Betriebsvereinbarung nicht. Die müssen abbauen, spätestens im nächsten Monat."),
        ("kv09", "Dann fehlen mir die Einrichter."),
        ("kv08", "Dann müssen wir die Maschinenbediener weiter qualifizieren. Ich rede mit Anja über die Schulung."),
    ]),
    ("Späne und Entsorgung", [
        ("kv11", "Die Späne. Der Recycler holt jetzt zweimal die Woche, trotzdem stehen die Container am Donnerstag voll."),
        ("kv09", "Messing- und Stahlspäne bitte nicht mischen, das hat letztes Mal eine Gutschrift gekostet."),
        ("kv11", "Ist klar, die Container sind beschriftet. Aber die Spätschicht kippt manchmal in den falschen."),
        ("kv08", "Dann Schilder größer und farbig. Und Markus, das bitte in die Schichtübergabe."),
        ("kv10", "Für das ISO-14001-Audit brauchen wir außerdem die Entsorgungsnachweise vollständig. Uwe, hast du die?"),
        ("kv11", "Liegen im Ordner, ich scanne sie diese Woche ein."),
    ]),
]

GL_TOPICS = {
    6: [("kv01", "Ein Punkt von mir: Medizintechnik. Wir machen dort gut fünfzehn Prozent vom Umsatz, mit den besten Deckungsbeiträgen. Ich möchte, dass wir das gezielt ausbauen."),
        ("kv06", "Elena hat gerade drei Anfragen von Instrumentenherstellern aus Tuttlingen. Das Problem ist die Kapazität auf den Langdrehern."),
        ("kv08", "Die Traub und die Star sind voll. Eine weitere Star bräuchte acht Monate Lieferzeit."),
        ("kv02", "Und das Zertifikat. Nach der Geschichte im Frühjahr mit der ISO 13485 dürfen wir uns keinen zweiten Fehler erlauben."),
        ("kv10", "Das Audit war sauber. Wir haben jetzt eine Fristenliste mit Vorlauf von sechs Monaten, das passiert nicht noch mal."),
        ("kv01", "Gut. Katrin, ich möchte bis September eine Liste mit Zielkunden und Volumen. Dann entscheiden wir über die Maschine.")],
    7: [("kv01", "Strategisch noch ein Thema: die Abhängigkeit von Automotive. Mehr als die Hälfte vom Umsatz, und die Signale aus der Branche sind schlecht."),
        ("kv06", "Brennwald und Hessler sind stabil. Aber bei den kleineren Zulieferern sehen wir Abrufkürzungen."),
        ("kv02", "Und das Zahlungsverhalten wird schlechter. Wir sollten die Kreditlimits für die kleineren Automotive-Kunden überprüfen."),
        ("kv01", "Mach das bitte, Sabine. Ich will eine Liste der Kunden mit mehr als hunderttausend Euro offen und schlechter Bonität."),
        ("kv02", "Bekommst du bis zur nächsten Runde.")],
    8: [("kv01", "Energie. Die Stromkosten sind über das Jahr der größte Brocken nach Personal und Material, wenn man die Abschreibungen rausnimmt."),
        ("kv08", "Wir haben die Druckluftleckagen reduziert und die Hallenbeleuchtung umgestellt. Das bringt vielleicht fünf Prozent."),
        ("kv01", "Die Photovoltaik auf Halle 3: Wie ist der Stand?"),
        ("kv02", "Das Angebot liegt bei. Amortisation knapp sieben Jahre. Ich würde es machen, wenn wir die Index nicht gleichzeitig finanzieren müssen."),
        ("kv01", "Dann beides in die Investitionsplanung 2027, und wir priorisieren im Oktober.")],
    9: [("kv01", "Tarifrunde. Die IG Metall fordert für 2027 sieben Prozent. Was heißt das für uns?"),
        ("kv02", "Bei unserer Lohnsumme sind ein Prozent ungefähr hundertsechzigtausend Euro im Jahr inklusive Arbeitgeberanteile. Sieben Prozent wären über eine Million."),
        ("kv01", "Das bekommen wir nicht über Preise rein."),
        ("kv06", "Nicht komplett. Die großen Kunden haben Festpreise bis Anfang nächsten Jahres, danach können wir verhandeln."),
        ("kv01", "Dann bereiten wir die Preisrunde 2027 jetzt vor. Katrin, mit Sabine zusammen, je Kunde mit Deckungsbeitrag.")],
    10: [("kv01", "Noch zu den Azubis: Wir haben für September nur vier statt sechs Auszubildende gefunden."),
         ("kv08", "Zerspanungsmechaniker will keiner mehr werden. Die gehen lieber zu Bosch, wegen des Namens."),
         ("kv01", "Dann müssen wir sichtbarer werden. Schulkooperation, Praktika, Tag der offenen Tür. Sabine, sprich bitte mit Anja."),
         ("kv02", "Mache ich. Anja hat schon Kontakt zur Gewerblichen Schule in Reutlingen.")],
    11: [("kv01", "Jahresplanung 2027. Ich möchte die Budgets bis Mitte Dezember auf dem Tisch haben."),
         ("kv02", "Die Vorlagen sind raus. Ich brauche von jedem Bereich Umsatz, Personal und Investitionen."),
         ("kv06", "Den Umsatz plane ich je Kunde aus den Prognosen in den Abrufen und den offenen Angeboten."),
         ("kv01", "Und bitte Kornmayer rausrechnen. Den Umsatz sehen wir nicht wieder."),
         ("kv08", "Bei den Investitionen sind es die Index und die Werkzeugwagen. Die PV-Anlage hängt von Sabine ab.")],
}


def seg_cash(T, a, b, mname):
    cin = sum(dec(z["betrag"]) for z in V.cobros if a.isoformat() <= z["datum"] <= b.isoformat())
    sk = sum(dec(x["skonto"]) for x in V.cobros_aplicaciones if a.isoformat() <= x["datum"] <= b.isoformat())
    cout = sum(dec(z["betrag"]) for z in V.pagos if a.isoformat() <= z["datum"] <= b.isoformat() and z["richtung"] == "Ausgang")
    T.say("kv02", f"Liquidität: Zahlungseingänge von Kunden im {mname} {mio(cin)}, davon haben die Kunden {teur(sk)} Skonto gezogen. "
                  f"Zahlungen an Lieferanten {mio(cout)}, Löhne und Steuern kommen dazu.")
    T.say("kv01", "Und der Kontostand ist in Ordnung?")
    T.say("kv02", "Ja, wir sind komfortabel. Die Kreditlinie haben wir seit dem Frühjahr nicht gebraucht.")
    return f"Zahlungseingänge Kunden {mio(cin)} (Kundenskonto {teur(sk)}); Zahlungen an Lieferanten {mio(cout)}."


def seg_fremd(T, d_):
    """Outside processing and tools bought in the last two weeks."""
    X = IDX()
    a = d_ - TD(days=14)
    pc = defaultdict(Decimal)
    for po, lines in X["pc"].items():
        if a.isoformat() <= lines[0]["datum"] < d_.isoformat():
            g = X["prov"][lines[0]["lieferant"]]["gruppe"]
            if g in ("prozesse", "werkzeuge", "instandhaltung"):
                pc[(g, lines[0]["lieferant"])] += sum(dec(l["menge"]) * dec(l["preis"]) for l in lines)
    proz = sorted([(k[1], v) for k, v in pc.items() if k[0] == "prozesse"], key=lambda x: -x[1])[:3]
    tools = sum(v for k, v in pc.items() if k[0] == "werkzeuge")
    inst = sorted([(k[1], v) for k, v in pc.items() if k[0] == "instandhaltung"], key=lambda x: -x[1])[:2]
    if proz:
        T.say("kv08", "Fremdbearbeitung. In den letzten zwei Wochen bestellt: " + ", ".join(f"{sup_name(c)} für {teur(v)}" for c, v in proz) + ".")
        T.say("kv09", T.r.choice(["Bei der Härterei Kocher waren die Durchlaufzeiten zuletzt wieder länger, eine Woche statt drei Tage.",
                                  "Die Galvanik ist pünktlich, keine Probleme.",
                                  "Das Schleifen läuft, aber die Lose kommen manchmal gemischt zurück. Uwe, bitte beim Wareneingang darauf achten."]))
        T.ack("kv11")
    if tools:
        T.say("kv08", f"Werkzeuge und Betriebsmittel: Bestellungen über {teur(tools)} in zwei Wochen. "
                      + ("Das ist mehr als sonst." if tools > 15000 else "Das ist im Rahmen."))
        T.say("kv09", T.r.choice(["Das sind die Wendeplatten für Edelstahl, die halten einfach nicht lange.",
                                  "Wir hatten zwei VHM-Fräser-Brüche an der Hermle, das waren teure.",
                                  "Da war auch der Vorrat an Bohrern dabei, das hält jetzt eine Weile."]))
    for c, v in inst:
        T.say("kv08", f"Instandhaltung: Auftrag an {sup_name(c)} über {teur(v)}.")
        T.ack("kv09")
    return [f"Fremdbearbeitung bestellt (2 Wochen): " + "; ".join(f"{sup_name(c)} {teur(v)}" for c, v in proz) + "."] if proz else []


def seg_projects(T, code, d_, host, guest):
    """Open quotes / first-article reports for this customer around the meeting."""
    c = cust(code)
    off = [o for o in V.ofertas if o["firma"] == c["hubspot_id"] and (d_ - TD(days=120)).isoformat() <= o["datum"] <= d_.isoformat()]
    emp = [x for x in V.informes_primera_muestra if x["kunde"] == code and (d_ - TD(days=120)).isoformat() <= x["datum"] <= (d_ + TD(days=30)).isoformat()]
    res = []
    if off:
        T.say(host, "Dann noch die offenen Angebote: " + "; ".join(f"{o['angebot']}, {o['betreff'].split(' – ', 1)[-1]}" for o in off[:3]) + ".")
        T.say(guest, T.r.choice(["Die liegen bei der Technik, ich frage nach.", "Eins davon ist entschieden, Sie bekommen die Bestellung nächste Woche.",
                                 "Da warten wir noch auf das Budget vom Endkunden."]))
        res.append("Offene Angebote besprochen: " + ", ".join(o["angebot"] for o in off[:3]) + ".")
    if emp:
        for x in emp[:2]:
            T.say(host, f"Erstmuster für {x['kunden_teilenr']} Index {x['revision']}, Bericht {x['nr']}, Stand: {x['ergebnis']}.")
            T.say(guest, "Ja, das hat unsere Qualität auf dem Tisch.")
        res.append("Erstmuster: " + ", ".join(f"{x['nr']} ({x['ergebnis']})" for x in emp[:2]) + ".")
    T.say(host, "Bei der Verpackung bleibt alles wie gehabt? KLT, Etiketten nach VDA 4902?")
    T.say(guest, T.r.choice(["Ja. Bitte nur die Füllmengen pro Behälter einhalten, letztes Mal waren zwei Behälter überfüllt.",
                             "Ja, passt so.", "Ja. Wir stellen nächstes Jahr eventuell auf Einwegkartons um, das kündigen wir rechtzeitig an."]))
    return res


# ---------------------------------------------------------------- weekly production meeting
def production(m, d_):
    T = Tx(m["id"])
    r = T.r
    w = kw(d_)
    SB, MZ, UK, PL = "kv08", "kv09", "kv11", "kv10"
    nxt = deliveries_between(d_, d_ + TD(days=11))
    last = deliveries_between(d_ - TD(days=7), d_ - TD(days=1))
    back = backlog_at(d_)
    prod = ("Produktion",)
    hc = len(headcount(d_, prod))
    sk = sick(d_, prod)
    rate = Decimal(len(sk)) / Decimal(hc) if hc else Decimal(0)
    after_shutdown = D(2026, 8, 15) <= d_ <= D(2026, 8, 21)
    results, tasks = [], []
    # --- opening
    T.say(SB, r.choice(["Guten Morgen zusammen. Hört ihr mich? Markus, du auch?",
                        "Morgen. Kurze Technikprobe, Markus, bist du drin?",
                        "So, guten Morgen. Ich sehe Uwe und Petra, Markus kommt aus der Halle dazu."]))
    T.say(MZ, r.choice(["Ja, hört man. Ich stehe an der Hermle, hier ist es ein bisschen laut, sorry.",
                        "Moment, ich muss das Headset noch... jetzt. Jetzt höre ich euch.",
                        "Bin da. Ich habe nur das Tablet, die Kamera bleibt aus."]))
    T.say(UK, "Morgen.")
    T.say(PL, "Guten Morgen.")
    opening(T, {"H": SB, "G": MZ, "O": r.choice([UK, PL, MZ])}, d_, small=False)
    if r.random() < 0.4:
        TP.play(T, r.choice(TP.LATE_DE), {"H": SB, "O": PL})
    T.say(SB, "Gut. Wir machen es wie immer: Sicherheit, Lieferungen, Rückstände, Maschinen, Personal, Material, Qualität, Verschiedenes. "
              "Ich will um acht fertig sein, ich habe danach noch einen Termin mit Thomas.")
    if after_shutdown:
        T.say(SB, "Erste Woche nach dem Betriebsurlaub. Bitte realistisch planen, die Maschinen müssen erst wieder warm werden, und die Leute auch.")
        T.say(MZ, "Die Langdreher sind seit Freitag wieder an, das Warmlaufprogramm ist durch. Die Index hatte nach zwei Wochen Stillstand ein kleines Hydraulikleck am Spannzylinder, ist aber schon dicht.")
        T.say(SB, "Und die Messmaschine?")
        T.say(PL, "Die Zeiss ist eingemessen, Klima im Messraum war auch über den Urlaub an. Da gibt es keine Einschränkung.")
        results.append("Wiederanlauf nach Betriebsurlaub: Warmlaufprogramme durchgeführt, kleines Hydraulikleck Index G220 behoben.")
    seg_last_tasks(T, d_)
    # --- safety
    days_safe = 20 + hnum("safe", d_, mod=140)
    nm = r.choice(NEAR_MISS)
    T.say(SB, f"Sicherheit zuerst. Wir sind bei {days_safe} Tagen ohne meldepflichtigen Unfall. Markus, gab es letzte Woche was?")
    T.say(MZ, "Einen Beinaheunfall. " + nm)
    T.say(SB, "Danke. Schreib das bitte ins Formular, die Sicherheitsfachkraft will die Beinaheunfälle gesammelt haben. Und sprich es in der Schichtübergabe an.")
    T.say(MZ, "Mach ich.")
    results.append(f"Arbeitssicherheit: {days_safe} Tage ohne meldepflichtigen Unfall; Beinaheunfall Vorwoche besprochen.")
    # --- deliveries last week
    nl = sum(v[0] for v in last.values())
    pl = sum(v[1] for v in last.values())
    T.say(SB, "Uwe, Versand.")
    T.say(UK, f"Letzte Woche sind {nl} Lieferscheine rausgegangen, zusammen {de(pl, 0)} Teile, alles über Ammertal.")
    if r.random() < 0.45:
        T.say(UK, "Eine Sonderfahrt hatten wir, weil ein Abruf zu spät reingekommen ist und der Kunde die Teile am nächsten Morgen an der Linie brauchte.")
        T.say(SB, "Wer zahlt die?")
        T.say(UK, "Das kläre ich mit dem Vertrieb. Der Abruf kam rechtzeitig, nur die Auftragsanlage hat gedauert.")
        T.say(SB, "Dann geht sie auf uns. Bitte mit Katrin klären, dass die Aufträge am selben Tag angelegt werden.")
        tasks.append(("Sonderfahrt Vorwoche: Ursache (Auftragsanlage) mit Vertrieb klären", "Uwe Krüger", d_ + TD(days=4)))
    else:
        T.say(UK, "Keine Sonderfahrt, keine Reklamation wegen Transportschäden. Die neuen KLT-Behälter sind da, wir haben genug.")
    T.say(SB, "Gut. Dann die nächsten zwei Wochen.")
    top = sorted(nxt.items(), key=lambda x: -x[1][1])[:8]
    for i, (k, (n, p)) in enumerate(top):
        T.say(UK, f"{short(k)}, {n} Lieferung{'en' if n > 1 else ''}, ungefähr {de(round(p, -1), 0)} Stück.")
        x = r.random()
        if k in ("C1", "C2", "C3"):
            T.say(SB, f"{short(k)} hat Sammelrechnung und feste Abruftermine. Gibt es da Engpässe, Markus?")
            T.say(MZ, r.choice(["Nein, die Teile laufen auf den festen Maschinen, das ist planbar.",
                                "Die Ventilgehäuse sind knapp, weil die Hermle gleichzeitig das Muster für einen anderen Kunden fräst. Ich ziehe das vor.",
                                "Bei zwei Nummern fehlt noch das Eloxieren, die kommen Mittwoch von Galvanotechnik Murrtal zurück."]))
        elif x < 0.35:
            T.say(SB, f"Ist bei {short(k)} das Material da?")
            T.say(MZ, r.choice(["Liegt gesägt in der Halle.", "Ja, kam letzte Woche.", "Teilweise. Den Rest bringt Thomas bis Donnerstag."]))
        elif x < 0.55:
            T.say(PL, f"Bei {short(k)} bitte das Prüfprotokoll mitschicken, die verlangen das bei jeder Lieferung.")
            T.ack(UK)
        elif x < 0.7:
            T.ack(SB)
    if top:
        results.append("Lieferplan nächste zwei Wochen: " + "; ".join(f"{short(k)} {n} LS / ca. {de(round(p, -1), 0)} Stk." for k, (n, p) in top) + ".")
    seg_delivery_days(T, d_)
    # call-offs for next month
    nm_y, nm_m = comun.add_months(d_.year, d_.month, 1)
    if d_.day >= 18:
        T.say(SB, "Die Abrufe für nächsten Monat sind teilweise schon da. Uwe, hast du die Zahlen?")
        said = []
        for k in ("C1", "C2", "C3", "C4", "C7"):
            fest, p1, rows = calloff_total(k, f"{nm_y}-{nm_m:02d}")
            pfest, _, _ = calloff_total(k, f"{d_.year}-{d_.month:02d}")
            if not fest:
                continue
            ch = (Decimal(fest) - pfest) / pfest if pfest else Decimal(0)
            T.say(UK, f"{short(k)}: fest {de(fest, 0)} Stück für {MONTHS_DE[nm_m - 1]}, das sind {'plus' if ch >= 0 else 'minus'} {pct(abs(ch), 0)} gegenüber diesem Monat.")
            said.append(f"{short(k)} {de(fest, 0)} Stk. ({'+' if ch >= 0 else '−'}{pct(abs(ch), 0)})")
        if said:
            T.say(SB, "Okay. Das plane ich heute Nachmittag mit Markus in die Belegung ein.")
            results.append(f"Abrufe {MONTHS_DE[nm_m - 1]} (fest): " + "; ".join(said) + ".")
    # --- backlog
    if back:
        tb = sorted(back.items(), key=lambda x: -x[1][1])[:5]
        T.say(SB, "Rückstände. Was ist älter als vier Wochen und noch nicht komplett raus?")
        for k, (n, p) in tb:
            T.say(UK, f"{short(k)}: {n} Position{'en' if n > 1 else ''}, zusammen noch {de(p, 0)} Stück offen.")
            if r.random() < 0.5:
                T.say(MZ, r.choice(["Das ist die Restmenge, die wegen Werkzeugbruch liegen geblieben ist.",
                                    "Da fehlt die Fremdbearbeitung, die Teile sind beim Härten.",
                                    "Das sind Kleinstmengen, die lohnt sich nicht einzeln zu rüsten. Ich nehme sie mit dem nächsten Abruf mit.",
                                    "Material war nicht da, kam erst Freitag."]))
        T.say(SB, "Das muss diese Woche runter, vor den neuen Abrufen. Sonst ruft wieder der Vertrieb an, und dann ruft der Kunde Sabine an.")
        T.say(MZ, "Ich plane es ein. Dafür muss ich die Citizen umrüsten, das kostet mich einen halben Tag.")
        T.ack(SB)
        results.append("Rückstände > 4 Wochen: " + "; ".join(f"{short(k)} {n} Pos. / {de(p, 0)} Stk." for k, (n, p) in tb) + ".")
        tasks.append(("Rückstände > 4 Wochen einplanen und Stand melden", "Markus Zimmermann", d_ + TD(days=2)))
    else:
        T.say(UK, "Rückstände über vier Wochen haben wir aktuell keine.")
        T.say(SB, "Sehr gut. Das sage ich auch in der GL.")
        results.append("Keine Rückstände > 4 Wochen.")
    # --- machines
    T.say(SB, "Maschinen. Markus, einmal durch, bitte.")
    inc = r.sample(INCIDENTS, 2)
    incn = [i[0] for i in inc]
    for mname, place, what in MACH:
        if mname in incn:
            txt = [i[1] for i in inc if i[0] == mname][0]
            T.say(MZ, f"Die {mname}, {place}: {txt}.")
            T.say(SB, r.choice(["Wie lange steht sie dann?", "Was heißt das für die Termine?", "Haben wir eine Ausweichmaschine?"]))
            T.say(MZ, r.choice(["Einen halben Tag, wenn der Techniker pünktlich kommt.",
                                "Für die Termine erst mal nichts, ich verschiebe das auf die zweite Maschine.",
                                "Ausweichen geht nur auf die Index MS32, aber die ist voll. Ich würde es am Samstag nachholen, wenn ich Leute finde."]))
            results.append(f"{mname}: {txt}.")
        else:
            T.say(MZ, f"{mname}, {what}, {r.choice(MACH_STATUS)}.")
            if r.random() < 0.2:
                T.say(SB, "Okay.")
    seg_machine_jobs(T, d_)
    oee = Decimal(str(round(r.uniform(0.71, 0.82), 3)))
    T.say(SB, f"Die OEE über alle Drehmaschinen lag letzte Woche bei {pct(oee)}. Ziel bleibt achtzig. Die Störungen sind nicht das Problem, das sind die Rüstzeiten.")
    T.say(MZ, "Das liegt an den kleinen Abrufen. Wenn ich für hundertfünfzig Stück rüste, komme ich nicht auf achtzig Prozent. Das geht rechnerisch nicht.")
    T.say(SB, "Ich weiß. Nimm trotzdem mit: Rüsten vorbereiten, während die Maschine noch läuft. Werkzeuge voreingestellt, Spannmittel am Platz.")
    T.say(MZ, "Machen wir ja schon. Aber der Voreinstellplatz ist nur in der Frühschicht besetzt.")
    T.say(SB, "Dann reden wir in der Teamleiterrunde darüber, ob wir da jemanden für die Spätschicht anlernen.")
    results.append(f"OEE Drehmaschinen Vorwoche {pct(oee)} (Ziel 80 %); Hauptverlust Rüstzeiten bei kleinen Abrufen.")
    tasks.append((f"Service {inc[0][0]} begleiten", "Markus Zimmermann", d_ + TD(days=3)))
    # --- people
    T.say(SB, "Personal.")
    per_shift = []
    for label, sch in SHIFT_TEAMS:
        ids = [e for e in headcount(d_, prod) if e["schicht"] == sch]
        s_ = [a for a in sk if a["personalnummer"] in {e["personalnummer"] for e in ids}]
        per_shift.append((label, len(ids), len(s_)))
    T.say(MZ, f"In der Produktion fehlen heute {len(sk)} Leute krank, bei {hc} insgesamt. Das sind {pct(rate, 1)}.")
    for label, n, s_ in per_shift:
        if n:
            T.say(MZ, f"{label}: {s_} von {n} krank.")
    if rate > Decimal("0.06"):
        T.say(SB, "Das ist viel. Können wir aus der Frühschicht jemanden in die Nacht schieben?")
        T.say(MZ, "Freiwillig ja. Angeordnet nicht, das will der Betriebsrat vorher wissen.")
        T.say(SB, "Dann frag freiwillig. Und gib Anja Bescheid, falls es länger dauert, dann reden wir über Leiharbeit.")
        tasks.append(("Freiwillige für Nachtschicht abfragen", "Markus Zimmermann", d_ + TD(days=1)))
    else:
        T.say(SB, "Geht. Urlaub ist alles eingetragen?")
        T.say(MZ, "Ja, alles im Personio, ich habe keine offenen Anträge.")
    T.say(SB, "Die zwei Azubis aus dem zweiten Lehrjahr sind ab heute bei dir an den Langdrehern, Markus. Bitte einen Paten zuteilen.")
    T.say(MZ, "Ist klar, die gehen zu Dragan, der macht das gut.")
    results.append(f"Krankmeldungen Produktion heute: {len(sk)} von {hc} ({pct(rate, 1)}); " +
                   ", ".join(f"{l} {s_}/{n}" for l, n, s_ in per_shift if n) + ".")
    seg_shiftplan(T, d_)
    # --- material
    recs = receipts_between(d_ - TD(days=7), d_ - TD(days=1))
    kg = sum(q for lst in recs.values() for (_, u, q) in lst if u == "kg")
    T.say(SB, "Material. Thomas ist heute nicht dabei, ich habe vorher mit ihm gesprochen. Uwe, was kam rein?")
    T.say(UK, f"Stangenmaterial insgesamt {de(kg, 0)} Kilo.")
    for code, lst in sorted(recs.items(), key=lambda x: -sum(q for (_, u, q) in x[1]))[:5]:
        t, u, q = lst[0]
        T.say(UK, f"Von {sup_name(code)}: {t}, {say_qty(u, q)}" + (f", und noch {len(lst) - 1} weitere Position{'en' if len(lst) > 2 else ''}." if len(lst) > 1 else "."))
    T.say(SB, r.choice(["Edelstahl 1.4404 ist knapp, Brehm liefert die Restmenge erst nächste Woche. Thomas hat schon nachgefragt.",
                        "Bei Alu gibt es keine Engpässe.", "Messing ist für die nächsten vier Wochen gedeckt.",
                        "Bei Stahlkontor kommt die nächste Lieferung in zwei Teilen."]))
    T.say(UK, "Die Werkszeugnisse liegen beim Wareneingang, ich gebe sie wie immer an die QS zum Ablegen.")
    T.say(PL, "Danke. Bitte bei Edelstahl immer die Schmelzennummer auf den Laufzettel, sonst finde ich das Zeugnis nachher nicht.")
    results.append(f"Wareneingang Stangenmaterial Vorwoche: {de(kg, 0)} kg.")
    # --- quality
    T.say(SB, "Qualität. Petra.")
    rek = [x for x in V.reclamaciones_8d if d_ - TD(days=28) <= pd(x["datum"]) <= d_]
    if rek:
        for x in rek[-2:]:
            T.say(PL, f"Wir haben die Reklamation {x['nr']} von {short(x['kunde'])}: {x['fehler']}, betroffen sind {de(Decimal(x['menge_betroffen']), 0)} Teile. "
                      "Der 8D ist in Arbeit, die Sofortmaßnahmen laufen.")
            results.append(f"Reklamation {x['nr']} ({short(x['kunde'])}): {x['fehler']}, {x['menge_betroffen']} Teile.")
        T.say(SB, "Was brauchst du von der Fertigung?")
        T.say(PL, "Eine hundertprozentige Prüfung bei den nächsten zwei Losen und die Messprotokolle an mich. Danach entscheiden wir, ob wir auf Stichprobe zurückgehen.")
        T.say(MZ, "Machen wir. Das kostet aber Zeit an der Messmaschine, die ist jetzt schon voll.")
        T.say(PL, "Dann messen wir die Stichproben in der Spätschicht. Lisa ist diese Woche Spätschicht.")
        tasks.append((f"Messprotokolle 100-%-Prüfung {rek[-1]['nr']} an QS", "Markus Zimmermann", d_ + TD(days=7)))
    else:
        T.say(PL, "Keine neuen Reklamationen. Die Ausschussquote liegt bei " + pct(Decimal(str(round(r.uniform(0.006, 0.014), 4))), 2)
                  + ". Restschmutz bei den Ventilgehäusen haben wir weiter im Blick, die letzten Analysen waren in Ordnung.")
    emp = [x for x in V.informes_primera_muestra if d_ - TD(days=10) <= pd(x["datum"]) <= d_ + TD(days=14)]
    for x in emp[:2]:
        when = "letzte Woche" if pd(x["datum"]) < d_ else f"bis {dd(x['datum'])}"
        T.say(PL, f"Erstmuster für {short(x['kunde'])}, Teil {x['kunden_teilenr']} Index {x['revision']}: Bericht {x['nr']} {when}.")
        T.say(MZ, "Die Muster laufen auf der Traub, das passt.")
        results.append(f"Erstmuster {x['nr']} {short(x['kunde'])} {x['kunden_teilenr']} Index {x['revision']}.")
    T.say(PL, f"Und Messmittel: {r.randint(3, 9)} Messschieber und zwei Gewindelehrringe sind diese Woche zur Kalibrierung fällig. Die Liste hängt am Messraum.")
    # --- outside processing, tools, maintenance; topic of the week
    results += seg_fremd(T, d_)
    from . import teams_vary
    order = [PROD_TOPICS[(w + i * 3) % len(PROD_TOPICS)] for i in range(len(PROD_TOPICS))]
    picked = [t for t in order if teams_vary.FRAG_SEEN[tuple(x for _, x in t[1])] < 2][:2]
    for tname, lines in picked:
        say_block(T, lines, cap=2, ack=(r, ["kv08", "kv09", "kv11"], 0.15))
        results.append(f"Thema: {tname} (siehe Aufzeichnung).")
    for frag in r.sample(TP.SIDE_PROD, 3):
        TP.play(T, frag, {})
    # --- misc
    if d_ == D(2026, 10, 12):
        T.say(PL, "Morgen ist das IATF-Überwachungsaudit. Der Auditor will um acht in die Halle. Bitte Arbeitsplätze aufräumen, die Prüfanweisungen müssen an den Maschinen hängen, und keine abgelaufenen Prüfmittel.")
        T.say(PL, "Am 27. kommt noch das Rezertifizierungsaudit ISO 14001, da geht es um Kühlschmierstoffe, Späne und Abfalltrennung.")
        T.say(UK, "Und Kornmayer: Seit Freitag haben wir eine Liefersperre. Die fertigen Teile stehen gesperrt im Versandlager, ich brauche den Platz eigentlich.")
        T.say(SB, "Die bleiben stehen, bis Sabine etwas anderes sagt. Nicht ausliefern, auch nicht, wenn der Kunde anruft.")
        results += ["IATF-Überwachungsaudit 13.10., ISO-14001-Rezertifizierung 27.10.", "Kornmayer: Liefersperre seit 09.10., Fertigteile gesperrt im Versandlager."]
    if d_ == D(2026, 11, 23):
        T.say(SB, "Inventur am 31.12. Die Zählteams müssen nächste Woche feststehen. Bitte bis Freitag die Namen an mich.")
        T.say(UK, "Die letzte Abholung vor Weihnachten ist am 21.12., danach ist Betriebsurlaub.")
        results.append("Inventur 31.12.; letzte Abholung 21.12.")
        tasks.append(("Namen Zählteams Inventur", "Markus Zimmermann", d_ + TD(days=4)))
    T.say(SB, "Verschiedenes? Uwe?")
    T.say(UK, r.choice(["Nein.", "Die Rolltore im Versand werden Donnerstag gewartet, dann ist eins zwei Stunden zu.",
                        "Ammertal hat gefragt, ob wir Freitagnachmittag früher fertig sein können. Ich habe nein gesagt."]))
    T.say(SB, r.choice(["Gut, dann danke, bis nächste Woche.", "Okay. Dann schließen wir. Danke euch.",
                        "Dann war's das. Markus, Rückstände bitte bis Mittwoch melden. Danke."]))
    agenda = ["Arbeitssicherheit", "Lieferungen Vorwoche und Lieferplan der nächsten zwei Wochen", "Lieferrückstände",
              "Maschinenstatus und Instandhaltung", "Personal und Schichtbesetzung", "Material", "Qualität", "Verschiedenes"]
    results.insert(1, f"Vorwoche: {nl} Lieferscheine, {de(pl, 0)} Teile versendet.")
    return dict(title=f"Produktionsbesprechung KW {w}", org="kv08", hh=(7, 30), T=T, agenda=agenda, results=results, tasks=tasks,
                notes_name=f"Protokoll Produktion KW{w:02d}-{d_.year}.docx", place="Besprechungsraum Halle 1 / Teams")


# ---------------------------------------------------------------- monthly management meeting
def management(m, d_):
    T = Tx(m["id"])
    r = T.r
    AK, SV, KW_, SB, PL = "kv01", "kv02", "kv06", "kv08", "kv10"
    y, mo = comun.add_months(d_.year, d_.month, -1)
    a, b = D(y, mo, 1), comun.month_end(y, mo)
    mname = MONTHS_DE[mo - 1]
    rev = revenue(a, b)
    rev_py = revenue(D(y - 1, mo, 1), comun.month_end(y - 1, mo))
    ytd = revenue(D(y, 1, 1), b)
    ytd_py = revenue(D(y - 1, 1, 1), comun.month_end(y - 1, mo))
    per = revenue(a, b, by_cust=True)
    pm_y, pm_m = comun.add_months(y, mo, -1)
    per_prev = revenue(D(pm_y, pm_m, 1), comun.month_end(pm_y, pm_m), by_cust=True)
    top = sorted(per.items(), key=lambda x: -x[1])[:8]
    by_ind = defaultdict(Decimal)
    for k, v in per.items():
        by_ind[cust(k)["branche"]] += v
    ind_de = {"automotive": "Automotive", "hydraulics": "Hydraulik", "mechanical": "Maschinenbau", "medical": "Medizintechnik"}
    gus = [f for f in V.facturas_venta if f["art"] == "GU" and a.isoformat() <= f["datum"] <= b.isoformat()]
    mg = margins(a, b)
    rv = sum(v[0] for v in mg.values())
    db = sum(v[1] for v in mg.values())
    op = open_items(b)
    op_tot = sum(v[1] for v in op.values())
    buckets = [Decimal(0)] * 4
    for k_, rest, due in op.values():
        o = (b - due).days
        buckets[0 if o <= 0 else 1 if o <= 30 else 2 if o <= 60 else 3] += rest
    over_c = defaultdict(Decimal)
    for k_, rest, due in op.values():
        if (b - due).days > 30:
            over_c[k_] += rest
    korn = sum(v[1] for v in open_items(d_).values() if v[0] == "C6")
    hc = len(headcount(d_))
    deps = defaultdict(int)
    for e in headcount(d_):
        deps[e["abteilung"]] += 1
    leav = [e for e in V.empleados if e["austritt"] and a.isoformat() <= e["austritt"] <= b.isoformat()]
    join = [e for e in V.empleados if a.isoformat() <= e["eintritt"] <= b.isoformat()]
    sr = sick_rate_month(y, mo)
    dls = deals_open(d_)
    pipe = sum(dec(x["betrag"]) for x in dls)
    stages = defaultdict(lambda: [0, Decimal(0)])
    for x in dls:
        st = x["stage"] if x["stage"] not in ("Gewonnen", "Verloren") else "Verhandlung"
        stages[st][0] += 1
        stages[st][1] += dec(x["betrag"])
    won = [x for x in V.hubspot_deals if x["stage"] == "Gewonnen" and a.isoformat() <= x["abschluss"] <= b.isoformat()]
    lost = [x for x in V.hubspot_deals if x["stage"] == "Verloren" and a.isoformat() <= x["abschluss"] <= b.isoformat()]
    offers = [x for x in V.ofertas if a.isoformat() <= x["datum"] <= b.isoformat()]
    purch = sum(dec(f["netto"]) for f in V.facturas_compra if f["gebucht_am"] and a.isoformat() <= f["datum"] <= b.isoformat()
                and not f["typ"].startswith("Gutschrift"))
    mtz = {x["monat"]: x for x in V.mtz_tarifas}.get(f"{y}-{mo:02d}")
    results, tasks = [], []
    # --- opening
    T.say(AK, "Guten Morgen. Sind alle da? Stefan, du bist aus der Halle zugeschaltet?")
    T.say(SB, "Ja, bin da. Kamera geht hier nicht, sorry.")
    opening(T, {"H": AK, "G": SV, "O": r.choice([KW_, PL, SB])}, d_, small=False)
    T.say(KW_, r.choice(["Bevor wir anfangen: Hat jemand die Unterlagen nicht bekommen? Bei mir war der Anhang leer.",
                         "Kurze Frage vorab: Ist das die Version von gestern Abend oder die korrigierte von heute früh?"]))
    T.say("kv02", r.choice(["Die von heute früh. Da war ein Zahlendreher in der Kundenliste, sorry.",
                            "Ich schicke sie dir gleich noch mal. Ich teile ohnehin den Bildschirm."]))
    T.say(AK, f"Macht nichts. Laura hat die Unterlagen gestern rumgeschickt. Wir gehen wie immer durch: Aufgaben aus dem letzten Protokoll, Zahlen {mname}, "
              "Forderungen, Vertrieb, Produktion, Qualität, Personal, Verschiedenes. Ich muss um halb elf weg.")
    for who, txt in TASK_REVIEW.get(d_.month, []):
        T.say(who, txt)
    seg_dept_reports(T, d_)
    T.say(AK, "Gut. Dann Zahlen.")
    # --- figures
    T.say(SV, f"Umsatz {mname}: {mio(rev)} netto, Gutschriften sind abgezogen. Vorjahresmonat {mio(rev_py)}.")
    delta = (rev - rev_py) / rev_py if rev_py else Decimal(0)
    T.say(SV, f"Das sind {'plus' if delta >= 0 else 'minus'} {pct(abs(delta))}. Kumuliert seit Januar {mio(ytd)}, Vorjahr {mio(ytd_py)}.")
    T.say(AK, "Woran liegt die Abweichung?")
    T.say(SV, "Im Wesentlichen an den Abrufmengen der Großen. " + ("Der August ist wegen der zwei Wochen Betriebsurlaub nie gut vergleichbar. " if mo == 8 else "")
              + "Die Preiserhöhungen vom Jahresanfang sind drin, der Preiseffekt liegt bei etwa zwei Prozent.")
    T.say(SV, "Nach Branchen: " + ", ".join(f"{ind_de[k]} {mio(v)}" for k, v in sorted(by_ind.items(), key=lambda x: -x[1])) + ".")
    T.say(SV, "Die größten Kunden im Monat:")
    seg_customers_detail(T, per, per_prev, 20, AK, KW_)
    results += [f"Umsatz {mname}: {mio(rev)} netto (Vorjahr {mio(rev_py)}, {'+' if delta >= 0 else '−'}{pct(abs(delta))}); kumuliert {mio(ytd)} (Vorjahr {mio(ytd_py)}).",
                "Umsatz nach Branchen: " + "; ".join(f"{ind_de[k]} {mio(v)}" for k, v in sorted(by_ind.items(), key=lambda x: -x[1])) + ".",
                "Top-Kunden: " + "; ".join(f"{short(k)} {teur(v)}" for k, v in top) + "."]
    if gus:
        T.say(SV, f"Gutschriften im {mname}: {len(gus)} Stück, zusammen {eur_s(sum(dec(f['netto']) for f in gus))}, " +
                  ", ".join(f"{short(f['kunde'])} {f['grund']}" for f in gus[:4]) + ".")
        results.append(f"Gutschriften {mname}: {len(gus)}, {de(sum(dec(f['netto']) for f in gus))} € netto.")
    T.say(SV, f"Deckungsbeitrag auf Basis Herstellkosten: {mio(db)} auf {mio(rv)} Teileumsatz, das sind {pct(db / rv if rv else 0)}.")
    seg_db_detail(T, mg)
    mtop = sorted(((k, v) for k, v in mg.items() if v[0] > 30000), key=lambda x: x[1][1] / x[1][0])
    if mtop:
        T.say(SV, "Je Kunde, die größten: " + ", ".join(f"{short(k)} {pct(v[1] / v[0])}" for k, v in sorted(mtop, key=lambda x: -x[1][0])[:6]) + ".")
        k, (rv_, db_) = mtop[0]
        T.say(SV, f"Am schlechtesten ist {short(k)} mit {pct(db_ / rv_)}. Am besten {short(mtop[-1][0])} mit {pct(mtop[-1][1][1] / mtop[-1][1][0])}.")
        T.say(AK, f"Warum ist {short(k)} so schlecht?")
        if k in ("C1", "C2", "C3"):
            T.say(KW_, f"{short(k)} hat Festpreise aus dem Rahmenvertrag und verhandelt jedes Jahr hart, da ist wenig Luft. Dazu kommen die vielen Abrufpositionen.")
        else:
            T.say(KW_, f"{short(k)} ruft viele kleine Mengen ab, da fressen uns die Rüstkosten. Ich spreche das beim nächsten Preisgespräch an, notfalls mit Mindestmengen.")
        T.say(SB, "Aus Fertigungssicht wäre eine Mindestmenge von fünfhundert Stück je Abrufposition sinnvoll.")
        results.append(f"Deckungsbeitrag (Basis Herstellkosten): {mio(db)} = {pct(db / rv if rv else 0)} vom Teileumsatz; "
                       "je Kunde: " + "; ".join(f"{short(k)} {pct(v[1] / v[0])}" for k, v in sorted(mtop, key=lambda x: -x[1][0])[:6]) + ".")
        tasks.append((f"Preisgespräch {short(k)}: Mindestmengen/Rüstkosten", "Katrin Wagner", d_ + TD(days=21)))
    for frag in r.sample(TP.QA_GL["zahlen"], 2):
        TP.play(T, frag, {})
    results.append(seg_cash(T, a, b, mname))
    TP.play(T, r.choice(TP.FIN_GL), {})
    T.say(SV, f"Einkauf: Eingangsrechnungen im {mname} {mio(purch)} netto." +
              (f" Der Legierungszuschlag 1.4305 bei Brehm lag bei {de(dec(mtz['legierungszuschlag_14305_lieferant']))} Euro pro Kilo." if mtz else ""))
    seg_suppliers(T, a, b)
    T.say(AK, "Material bleibt also teuer.")
    T.say(SV, "Ja. Bei den Kunden mit MTZ-Klausel geben wir das weiter, bei den anderen nicht.")
    # --- receivables
    T.say(AK, "Forderungen?")
    T.say(SV, f"Offene Posten zum {dd(b)}: {mio(op_tot)}. Nicht fällig {mio(buckets[0])}, bis dreißig Tage überfällig {teur(buckets[1])}, "
              f"dreißig bis sechzig Tage {teur(buckets[2])}, über sechzig Tage {teur(buckets[3])}.")
    seg_overdue(T, op, b)
    for frag in TP.QA_GL["forderungen"]:
        TP.play(T, frag, {})
    results.append(f"Offene Posten {dd(b)}: {mio(op_tot)}; nicht fällig {mio(buckets[0])}, 1–30 T. {teur(buckets[1])}, 31–60 T. {teur(buckets[2])}, > 60 T. {teur(buckets[3])}.")
    if korn and d_ >= D(2026, 8, 20):
        T.say(SV, f"Und Kornmayer. Da sind heute {eur_s(korn, 2)} brutto offen.")
        results.append(f"Kornmayer offen heute (brutto): {de(korn)} €.")
        if d_ < D(2026, 9, 15):
            T.say(SV, "Die letzte Zahlung kam am 11. August. Seitdem nichts, auch keine Rückmeldung auf Anrufe. Jörg bereitet die erste Mahnung vor.")
            T.say(AK, "Kornmayer war doch immer zuverlässig. Katrin, weißt du was?")
            T.say(KW_, "Man hört, dass ihr größter Kunde Aufträge verlagert hat. Bestätigt ist nichts.")
            T.say(AK, "Dann bitte genau beobachten. Wenn bis Ende September nichts kommt, reden wir über eine Liefersperre.")
            tasks.append(("Kornmayer: Mahnung, Kontakt Geschäftsführung", "Sabine Vogt", d_ + TD(days=7)))
        elif d_ < D(2026, 10, 12):
            T.say(SV, "Zwei Mahnungen sind raus, das Gespräch über eine Ratenzahlung hat nichts gebracht. Ich schlage vor, ab morgen nicht mehr zu liefern.")
            T.say(AK, "Einverstanden. Liefersperre ab morgen. Ich will keinen Euro mehr ins Risiko schieben.")
            T.say(KW_, "Ich informiere den Einkauf bei Kornmayer. Das wird nicht schön.")
            T.say(SB, "Die laufenden Teile fertigen wir zu Ende? Das Material ist ja schon gesägt.")
            T.say(AK, "Fertigen ja, ausliefern nein. Die Teile bleiben bei uns im Lager.")
            results.append("Liefersperre Kornmayer ab 09.10.2026 beschlossen; laufende Teile werden gefertigt, nicht ausgeliefert.")
            tasks.append(("Liefersperre Kornmayer umsetzen und Kunde informieren", "Sabine Vogt", d_ + TD(days=1)))
        else:
            T.say(SV, "Kornmayer hat am 12. Oktober Insolvenz beantragt. Der vorläufige Insolvenzverwalter hat sich gemeldet. Jörg meldet die Forderung an.")
            T.say(AK, "Und bilanziell?")
            T.say(SV, "Einzelwertberichtigung auf den Nettobetrag. Die Quote kennt noch niemand, ich rechne mit höchstens zehn Prozent.")
            tasks.append(("Forderungsanmeldung Kornmayer beim Insolvenzverwalter", "Jörg Hofmann", d_ + TD(days=14)))
    # --- sales
    T.say(AK, "Danke. Vertrieb, Katrin.")
    seg_key_accounts(T, d_, a, b)
    T.say(KW_, f"In HubSpot haben wir {len(dls)} offene Anfragen und Angebote mit zusammen {mio(pipe)}. "
               + ", ".join(f"{n} in {st}" for st, (n, v) in sorted(stages.items(), key=lambda x: -x[1][0])) + ".")
    T.say(KW_, f"Im {mname} haben wir {len(offers)} Angebote verschickt, {len(won)} Deals gewonnen und {len(lost)} verloren.")
    if lost:
        reasons = defaultdict(int)
        for x in lost:
            reasons[x["verlustgrund"] or "ohne Angabe"] += 1
        T.say(KW_, "Verloren meistens wegen " + ", ".join(f"{k} ({v})" for k, v in sorted(reasons.items(), key=lambda x: -x[1])[:2]) + ".")
        if any("Preis" in k for k in reasons):
            T.say(AK, "Beim Preis verlieren wir also immer noch am meisten?")
            T.say(KW_, "Bei Musterteilen ja. Da sind die Osteuropäer zwanzig Prozent günstiger. Bei Serien zählt die Liefertreue.")
        else:
            T.say(AK, "Lieferzeit und Kapazität, das ist ärgerlich. Das Geschäft wäre da gewesen.")
            T.say(KW_, "Ja. Solange die Langdreher voll sind, sagen wir lieber ab, als einen Termin zuzusagen, den wir nicht halten.")
    seg_deals(T, dls, KW_)
    TP.play(T, r.choice(TP.QA_GL["vertrieb"]), {})
    T.say(KW_, r.choice(["Zwei größere Musteraufträge sind in der Kalkulation bei Michael.",
                         "Die Medizintechnik ist gerade der aktivste Bereich, Elena hat drei neue Anfragen.",
                         "Bei Automotive ist es ruhig, die Kunden halten sich mit neuen Projekten zurück."]))
    results.append(f"Pipeline HubSpot: {len(dls)} offene Deals, {mio(pipe)}; im {mname} {len(offers)} Angebote, {len(won)} gewonnen, {len(lost)} verloren.")
    if d_ == D(2026, 6, 9):
        T.say(SV, "Dazu noch: Ab Juli schicken wir den zwölf größten Kunden die Rechnungen als ZUGFeRD. Jörg schreibt die Kunden nächste Woche an.")
        T.say(AK, "Gut. Verpflichtend ist das ja erst 2027, dann sind wir vorne dran.")
        results.append("ZUGFeRD-Ausgangsrechnungen an die 12 größten Kunden ab Juli 2026; Ankündigung durch Rechnungswesen.")
    if d_ == D(2026, 7, 8):
        T.say(SV, "Ich habe euch die Deckungsbeiträge je Kunde für das erste Halbjahr heute Morgen per Mail geschickt. Bitte vertraulich, das geht nicht an den Vertrieb weiter.")
        T.say(KW_, "Verstanden. Ich will die Zahlen aber für die Preisgespräche im Herbst haben, zumindest für meine Kunden.")
        T.say(SV, "Für deine Kunden bekommst du sie, aber nicht als Liste für alle.")
        results.append("Deckungsbeiträge je Kunde H1 2026 an GL versandt (vertraulich).")
    # --- production
    T.say(AK, "Produktion. Stefan.")
    bl = backlog_at(d_)
    T.say(SB, f"Wir haben {sum(v[0] for v in bl.values())} Positionen im Rückstand über vier Wochen. "
              + r.choice(["Die Langdreher sind am Limit.", "Die Nachtschicht ist wegen Krankheit dünn besetzt.",
                          "Hauptthema sind die Rüstzeiten bei den kleinen Abrufen."]))
    oee = Decimal(str(round(r.uniform(0.72, 0.8), 3)))
    T.say(SB, f"Die OEE lag im {mname} bei {pct(oee)}. Ausschuss unter einem Prozent.")
    T.say(AK, "Und die neue Index für Halle 2?")
    for who, txt in INDEX_ARC.get(d_.month, []):
        T.say(who, txt)
    for frag in TP.QA_GL["produktion"]:
        TP.play(T, frag, {})
    if d_.month in INDEX_TASK:
        t_, o_, res_ = INDEX_TASK[d_.month]
        tasks.append((t_, o_, d_ + TD(days=28)))
        results.append(res_)
    results.append(f"Produktion: {sum(v[0] for v in bl.values())} Positionen Rückstand > 4 Wochen; OEE {pct(oee)}.")
    # --- quality
    T.say(AK, "Qualität, Petra.")
    rek = [x for x in V.reclamaciones_8d if a.isoformat() <= x["datum"] <= b.isoformat()]
    T.say(PL, f"Im {mname} hatten wir {len(rek)} neue Reklamation{'en' if len(rek) != 1 else ''}."
              + (" " + "; ".join(f"{x['nr']} {short(x['kunde'])}, {x['fehler']}" for x in rek) + "." if rek else "")
              + " Die 8D-Fristen halten wir ein.")
    seg_complaints_gl(T, rek)
    soon = [c for c in V.certificados if c["inhaber"] != "K&V" and d_.isoformat() <= c["gueltig_bis"] <= (d_ + TD(days=90)).isoformat()]
    if soon:
        T.say(PL, f"Bei {len(soon)} Lieferanten läuft das ISO-Zertifikat in den nächsten drei Monaten ab, Thomas fordert die neuen an.")
    results.append(f"Qualität: {len(rek)} neue Reklamation(en) im {mname}.")
    if d_ == D(2026, 10, 8):
        T.say(PL, "Nächste Woche, am 13., ist das IATF-Überwachungsaudit, am 27. die Rezertifizierung ISO 14001.")
        T.say(SV, "Noch zur IT: Im September kam eine gefälschte Mail, angeblich von Stahlkontor, mit neuer Bankverbindung. "
                  "Melanie hat das sofort gemeldet, wir haben zurückgerufen, nichts geändert. Daniel macht im November eine Schulung für Buchhaltung und Einkauf.")
        T.say(AK, "Gut gemacht von Melanie.")
        results.append("Betrugsversuch Bankverbindung (Lookalike-Domain Stahlkontor) abgewehrt; Schulung im November.")
    if d_ == D(2026, 11, 9):
        T.say(PL, "Das IATF-Audit am 13.10. haben wir ohne Hauptabweichung bestanden. ISO 14001 ist durch, das neue Zertifikat gilt ab 20. November.")
        results.append("IATF-Überwachungsaudit bestanden; ISO 14001 rezertifiziert (gültig ab 20.11.2026).")
    # --- people
    T.say(AK, "Personal.")
    T.say(SV, f"Wir sind heute {hc} Mitarbeiter: " + ", ".join(f"{k} {v}" for k, v in sorted(deps.items(), key=lambda x: -x[1])[:5]) + ".")
    T.say(SV, f"Im {mname} {len(join)} Eintritt{'e' if len(join) != 1 else ''}, {len(leav)} Austritt{'e' if len(leav) != 1 else ''}. Krankenquote rund {pct(sr)}.")
    seg_people_detail(T, d_, leav, join, deps)
    seg_sick_depts(T, y, mo)
    T.say(AK, "Fluktuation in der Produktion ist das Thema, oder?")
    T.say(SB, "Ja. Gute Zerspaner werden von den Großen abgeworben. Wir halten über die Schichtzulagen und das Arbeitsklima, aber das reicht nicht immer.")
    results.append(f"Personal: {hc} Mitarbeiter, {len(join)} Eintritte, {len(leav)} Austritte im {mname}, Krankenquote {pct(sr)}.")
    seg_zugferd(T, a, b)
    seg_safety_gl(T, d_)
    for frag in r.sample(TP.SIDE_GL, 3):
        TP.play(T, frag, {})
    T.say(AK, "Danke. Bevor wir schließen, noch ein Punkt von mir.")
    say_block(T, GL_TOPICS.get(d_.month, []), ack=(r, [SV, KW_, SB], 0.2))
    for i in range(2 if d_.month <= 7 else 1):
        say_block(T, GL_TOPICS_2[(d_.month + i) % len(GL_TOPICS_2)])
    if d_.month in GL_TOPICS:
        results.append("Strategiethema: " + GL_TOPICS[d_.month][0][1][:90].rstrip() + " …")
    for off in (2, 4):
        mm = 6 + (d_.month + off) % 6
        if mm < d_.month and mm in GL_TOPICS:
            T.say(AK, r.choice(["Und weil wir noch Zeit haben, ein Thema, das wir schon mal hatten und wo ich den Stand wissen will.",
                                "Noch ein Punkt, der immer wieder hochkommt, kurz zum Stand.",
                                "Lasst uns noch kurz auf ein älteres Thema schauen."]))
            if not say_block(T, GL_TOPICS[mm]):
                T.say(AK, "Ach, das hatten wir ja schon. Dann lassen wir das.")
    seg_outlook_gl(T, d_)
    seg_gl_more(T, d_, a, b, per, per_prev)
    seg_dates(T, d_)
    T.say(AK, "Sonst noch etwas? Nein? Dann machen wir Schluss. Laura schickt das Protokoll.")
    agenda = ["Aufgaben aus dem letzten Protokoll", f"Monatszahlen {mname} {y}", "Forderungen und Kreditrisiken", "Vertrieb und Pipeline",
              "Produktion und Investitionen", "Qualität und Audits", "Personal", "Verschiedenes"]
    return dict(title=f"Geschäftsleitungsrunde {mname} {y}", org="kv01", hh=(9, 0), T=T, agenda=agenda, results=results, tasks=tasks,
                notes_name=f"{d_.isoformat()} GL-Runde Protokoll VERTRAULICH.docx", place="Besprechungsraum Achalm / Teams",
                author="kv14", conf=True)


# ---------------------------------------------------------------- reusable customer-meeting segments
def seg_open(T, host, guests, topic):
    r = T.r
    T.say(host, r.choice(["Hallo zusammen. Hören Sie mich?", "Guten Tag. Können Sie mich hören? Ich habe heute ein neues Headset.",
                          "Hallo, guten Tag. Einen Moment, ich teile gleich meinen Bildschirm."]))
    T.say(guests[0], r.choice(["Ja, gut zu hören.", "Ja, alles gut. Wir sind zu zweit im Raum.", "Hallo. Ja, wir hören Sie."]))
    T.say(host, r.choice(["Schön. Wie war die Anreise heute Morgen, die B 27 ist ja wieder gesperrt?",
                          "Sehr gut. Bei Ihnen alles in Ordnung, die Messe gut überstanden?",
                          "Prima. Danke, dass das so kurzfristig geklappt hat."]))
    T.say(guests[0], r.choice(["Ach, wir sind ja im Homeoffice heute, zum Glück.", "Ja, danke, war anstrengend, aber gut.",
                               "Kein Problem, das Thema ist ja auch für uns wichtig."]))
    T.say(host, f"Dann zum Thema: {topic}. Ich würde vorher kurz auf die laufenden Lieferungen schauen, wenn das für Sie in Ordnung ist.")
    T.say(guests[0], "Ja, gern.")


def seg_status(T, code, d_, host, guest):
    """Deliveries of the last three months, complaints of the last twelve, next call-off."""
    a = d_ - TD(days=91)
    dl = [e for e in V.entregas if e["kunde"] == code and a.isoformat() <= e["datum"] < d_.isoformat()]
    pcs = sum(_pieces(e["lieferschein"]) for e in dl)
    rk = [x for x in V.reclamaciones_8d if x["kunde"] == code and (d_ - TD(days=365)).isoformat() <= x["datum"] < d_.isoformat()]
    if dl:
        T.say(host, f"In den letzten drei Monaten haben wir Ihnen {len(dl)} Lieferungen geschickt, zusammen {de(pcs, 0)} Teile.")
        T.say(guest, T.r.choice(["Das deckt sich mit unseren Zahlen.", "Ja. Die Liefertreue war gut, bis auf eine Teillieferung.",
                                 "Okay. Wir hatten keine Bandstillstände, das ist die Hauptsache."]))
    if rk:
        T.say(host, f"Reklamationen gab es in den letzten zwölf Monaten {len(rk)}: " + ", ".join(f"{x['nr']}, {x['fehler']}" for x in rk) + ".")
        T.say(guest, "Die sind alle abgeschlossen, soweit ich weiß.")
    nm_y, nm_m = comun.add_months(d_.year, d_.month, 1)
    fest, p1, rows = calloff_total(code, f"{nm_y}-{nm_m:02d}")
    if rows:
        big = sorted(rows, key=lambda x: -int(x["menge_fest"] or 0))[:3]
        T.say(host, f"Im Abruf für {MONTHS_DE[nm_m - 1]} stehen fest {de(fest, 0)} Stück, Prognose für den Folgemonat {de(p1, 0)}. Die größten Positionen sind "
                    + ", ".join(f"{x['kunden_teilenr']} mit {de(int(x['menge_fest']), 0)}" for x in big) + ".")
        T.say(guest, "Richtig. Die Prognose ist noch unsicher, die Endkunden ändern gerade viel.")
        return [f"Lieferungen letzte 3 Monate: {len(dl)} LS, {de(pcs, 0)} Teile; Reklamationen 12 Monate: {len(rk)}.",
                f"Abruf {MONTHS_DE[nm_m - 1]} {nm_y}: fest {de(fest, 0)} Stk., Prognose Folgemonat {de(p1, 0)} Stk."]
    return [f"Lieferungen letzte 3 Monate: {len(dl)} LS, {de(pcs, 0)} Teile; Reklamationen 12 Monate: {len(rk)}."]


def seg_close(T, host, guest):
    T.say(host, T.r.choice(["Gut. Habe ich noch etwas vergessen?", "Gibt es von Ihrer Seite noch Themen?", "Sonst noch etwas?"]))
    T.say(guest, T.r.choice(["Nein, von meiner Seite nicht.", "Nein. Danke für die Zeit.", "Ich glaube, wir haben alles."]))
    T.say(host, "Dann schicke ich Ihnen heute noch eine kurze Zusammenfassung. Danke und einen schönen Tag.")
    T.say(guest, "Danke, Ihnen auch. Tschüss.")


def seg_calloff_lines(T, code, d_, host, guest, n=8):
    """Going through next month's call-off schedule line by line, as KAMs do with the customer's dispatcher."""
    nm_y, nm_m = comun.add_months(d_.year, d_.month, 1)
    _, _, rows = calloff_total(code, f"{nm_y}-{nm_m:02d}")
    if not rows:
        return []
    T.say(host, f"Ich würde den Abruf für {MONTHS_DE[nm_m - 1]} einmal mit Ihnen durchgehen, nur die großen Positionen.")
    T.ack(guest)
    for x in sorted(rows, key=lambda x: -int(x["menge_fest"] or 0))[:n]:
        T.say(host, f"{x['kunden_teilenr']}, Index {x['revision']}: {de(int(x['menge_fest']), 0)} fest, Prognose {de(int(x['prognose_folgemonat'] or 0), 0)}.")
        k = T.r.random()
        if k < 0.2:
            T.say(guest, "Die Prognose wird eher höher, wir haben einen Zusatzauftrag vom Endkunden.")
        elif k < 0.35:
            T.say(guest, "Da kann es sein, dass wir den Termin um eine Woche vorziehen müssen. Geht das?")
            T.say(host, "Das kläre ich mit der Fertigung und gebe Ihnen bis morgen Bescheid.")
        elif k < 0.5:
            T.say(guest, "Passt.")
        else:
            T.ack(guest)
    return [f"Abruf {MONTHS_DE[nm_m - 1]} {nm_y} positionsweise abgestimmt ({min(n, len(rows))} größte Positionen)."]


GL_TOPICS_2 = [
    [("kv06", "Noch ein Vertriebsthema: Die Messe in Stuttgart. Wir hätten einen Gemeinschaftsstand mit dem Verband bekommen können."),
     ("kv01", "Was kostet das?"), ("kv06", "Mit Standbau und Personal gut fünfundzwanzigtausend Euro."),
     ("kv02", "Und was hat die letzte Messe gebracht? Zwei Anfragen, wenn ich mich richtig erinnere."),
     ("kv06", "Drei, und eine davon ist heute Kunde. Aber ich gebe zu, das ist dünn."),
     ("kv01", "Dann lassen wir es dieses Jahr. Lieber gezielt Besuche bei den Medizintechnikern.")],
    [("kv08", "Von mir noch: Die Hallenbeleuchtung in Halle 2 ist auf LED umgestellt. Das Ergebnis sieht man in der Stromrechnung erst nächsten Monat."),
     ("kv02", "Die Abschlagszahlung an Achalm Energie passen wir dann an, wenn die Jahresabrechnung kommt."),
     ("kv01", "Gut. Weiter so.")],
    [("kv10", "Ein Punkt zur Qualität: Die Kundenaudits nehmen zu. Brennwald hat für das nächste Quartal ein Prozessaudit angekündigt."),
     ("kv01", "Schaffen wir das neben dem Tagesgeschäft?"),
     ("kv10", "Ja, aber ich brauche Stefan einen halben Tag für die Vorbereitung in der Fertigung."),
     ("kv08", "Den bekommst du.")],
    [("kv02", "Ich wollte noch kurz die IT ansprechen. Daniel plant das Update von SAP Business One im ersten Quartal. Das bedeutet zwei Tage ohne ERP."),
     ("kv01", "Zwei Tage ohne ERP? Wann genau?"),
     ("kv02", "Über ein Wochenende plus einen Montag. Er schlägt Ende Februar vor."),
     ("kv08", "Dann müssen wir die Lieferscheine an dem Montag vorher drucken."),
     ("kv01", "Einverstanden, aber bitte mit Notfallplan.")],
]


# ---------------------------------------------------------------- long-form segments (truth-driven)
from . import teams_pool as TP  # noqa: E402

FAM_OF_MACH = {"Index G220": "VG", "DMG Mori NLX 2500": "SG", "Citizen L20": "WB", "Traub TNL20": "MT", "Hermle C 32": "VG",
               "Studer S33": "WB", "Index MS32": "MS", "Star SR-32J": "MT"}
JOB_REPLY = ["Das ist knapp, aber machbar.", "Da habe ich Puffer.", "Die Werkzeuge dafür sind schon voreingestellt.",
             "Material liegt bereit.", "Das Los teile ich, die Hälfte geht vorab raus.", "Da muss die Messung noch freigeben.",
             "Die Spätschicht macht das fertig.", "Danach rüste ich auf das nächste Teil um."]


def opening(T, roles, d_, lang="de", tech=True, small=True):
    r = T.r
    if small:
        pool = TP.SMALL_EN if lang == "en" else TP.SMALL_DE[TP.season(d_)]
        TP.play(T, r.choice(pool), roles)
    if tech and r.random() < 0.75:
        TP.play(T, r.choice(TP.TECH_EN if lang == "en" else TP.TECH_DE), roles)


def wrap(T, roles, results, lang="de", nxt=True):
    summ = " ".join(x if x.endswith(".") else x + "." for x in results[:10])
    for a_, b_ in (("Stk.", "Stück"), (" LS", " Lieferscheine"), ("< ", "unter "), (" %", " Prozent"), (" €", " Euro"), ("§ ", "Paragraf "),
                   ("−", "minus "), ("+", "plus "), (" – ", " bis "), ("Pos.", "Positionen"), ("T€", "tausend Euro"), ("Mio.", "Millionen")):
        summ = summ.replace(a_, b_)
    if lang == "en":
        summ = summ.replace(" Prozent", " percent").replace("Paragraf ", "section ").replace(" bis ", " to ").replace("plus ", "+").replace("minus ", "-")
    TP.play(T, T.r.choice(TP.WRAP_EN if lang == "en" else TP.WRAP_DE), roles, summary=summ)
    if nxt and lang == "de":
        TP.play(T, T.r.choice(TP.NEXT_DE), roles)


def seg_delivery_days(T, d_, speaker="kv11", asker="kv08"):
    """Uwe goes through the next two weeks day by day."""
    days = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for e in V.entregas:
        if d_.isoformat() <= e["datum"] <= (d_ + TD(days=11)).isoformat():
            x = days[e["datum"]][e["kunde"]]
            x[0] += 1
            x[1] += _pieces(e["lieferschein"])
    if not days:
        return
    T.say(asker, "Geh die Tage bitte einzeln durch, Uwe, dann kann Markus mitschreiben.")
    for ds in sorted(days):
        d = pd(ds)
        parts = [f"{short(k)} {'mit ' + str(n) + ' Lieferscheinen' if n > 1 else ''} {de(p, 0)} Stück".replace("  ", " ")
                 for k, (n, p) in sorted(days[ds].items(), key=lambda x: -x[1][1])]
        T.say(speaker, f"{WD_DE[d.weekday()]}, {d.day}.{d.month}.: " + ", ".join(parts) + ".")
        k = T.r.random()
        if k < 0.25:
            T.say("kv09", T.r.choice(["Das ist sportlich.", "Passt.", "Da brauche ich die Frühschicht komplett.",
                                      "Kann ich, wenn die Fremdbearbeitung pünktlich zurückkommt."]))
        elif k < 0.4:
            T.ack(asker)


def seg_machine_jobs(T, d_):
    """Per machine: which real part runs now (from the deliveries of the next two weeks)."""
    X = IDX()
    up = defaultdict(list)
    for e in V.entregas:
        if d_.isoformat() <= e["datum"] <= (d_ + TD(days=11)).isoformat():
            for l in X["enl"][e["lieferschein"]]:
                a = X["art"].get(l["artikel"])
                if a:
                    up[a["familie"]].append((e["datum"], e["kunde"], l["kunden_teilenr"], int(Decimal(l["menge"])), a["bezeichnung"]))
    T.say("kv08", "Und was läuft konkret auf den Maschinen? Damit ich weiß, wo es eng wird.")
    used = set()
    for mname, place, what in MACH:
        lst = [x for x in sorted(up.get(FAM_OF_MACH[mname], []), key=lambda x: (x[0], -x[3])) if x[2] not in used]
        if not lst:
            T.say("kv09", f"Auf der {mname} läuft gerade nichts für die nächsten zwei Wochen, die nutze ich für Muster und Kleinstmengen.")
            continue
        ds, k, tn, q, bez = lst[0]
        used.add(tn)
        dd_ = pd(ds)
        T.say("kv09", f"{mname}: {bez}, {tn} für {short(k)}, {de(q, 0)} Stück, Liefertermin {WD_DE[dd_.weekday()]}.")
        T.say("kv09", T.r.choice(JOB_REPLY))
        if T.r.random() < 0.3:
            T.say("kv10", T.r.choice(["Bei dem Teil bitte die Erstteilfreigabe abwarten.", "Das Prüfprotokoll will der Kunde mit jeder Lieferung.",
                                      "Da hatten wir letztes Mal Restschmutz, bitte die Waschanlage prüfen."]))


def seg_customers_detail(T, per, per_prev, n, AK, KW_, FN="kv07"):
    """GL: each of the top n customers with a question and an answer from the responsible account manager."""
    r = T.r
    for k, v in sorted(per.items(), key=lambda x: -x[1])[:n]:
        pv = per_prev.get(k, Decimal(0))
        T.say("kv02", f"{short(k)}: {teur(v)}" + (f", Vormonat {teur(pv)}." if pv else ", im Vormonat nichts."))
        kam = cust(k)["key_account"]
        who = kam if kam in ("kv06", "kv07") else KW_
        if not pv:
            T.say(AK, f"{short(k)} hatten wir im Vormonat gar nicht?")
            T.say(who, f"{short(k)} ruft nur alle paar Monate ab, das ist normal.")
            continue
        ch = (v - pv) / pv
        if abs(ch) < Decimal("0.08"):
            if r.random() < 0.5:
                T.say(who, r.choice([f"{short(k)} ist stabil, keine Besonderheiten.", f"Bei {short(k)} alles im Plan.",
                                     f"{short(k)} läuft. Nächsten Monat habe ich ein Gespräch mit dem Einkauf dort."]))
            continue
        T.say(AK, r.choice([f"{short(k)} {'mehr' if ch > 0 else 'weniger'} als im Vormonat, warum?", f"Und {short(k)}?", "Woran liegt das?"]))
        if ch > 0:
            opts = [f"{short(k)} hat mehr abgerufen, die fahren gerade ein neues Projekt hoch.",
                    f"Bei {short(k)} ist ein Nachholeffekt aus dem Vormonat drin.",
                    f"{short(k)} hat einen Zusatzabruf geschickt, weil ein anderer Lieferant ausgefallen ist."]
        else:
            opts = [f"{short(k)} baut gerade Lager ab, das sehen wir in den Abrufen.",
                    f"Bei {short(k)} schwanken die Abrufe, das ist normal. Über das Quartal gleicht sich das aus.",
                    f"{short(k)} hatte Stillstandstage in der Linie, das wussten wir vorher."]
        if cust(k)["sammelrechnung"] == "true":
            opts.append(f"Bei {short(k)} hängt das auch an der Sammelrechnung, die Lieferungen vom Monatsende landen manchmal im nächsten Monat.")
        T.say(who, r.choice(opts))
        if r.random() < 0.3:
            T.say(AK, r.choice(["Gut, beobachten.", "Okay.", "Bitte im nächsten Monat noch mal berichten."]))


def seg_suppliers(T, a, b):
    per = defaultdict(Decimal)
    for f in V.facturas_compra:
        if f["gebucht_am"] and a.isoformat() <= f["datum"] <= b.isoformat() and not f["typ"].startswith("Gutschrift"):
            per[f["lieferant"]] += dec(f["netto"])
    top = sorted(per.items(), key=lambda x: -x[1])[:5]
    if not top:
        return
    T.say("kv02", "Die größten Lieferanten im Monat: " + ", ".join(f"{sup_name(k)} {teur(v)}" for k, v in top) + ".")
    T.say("kv01", "Strom ist immer noch so hoch?" if any("Energie" in sup_name(k) for k, _ in top) else "Material vorne, wie immer.")
    T.say("kv02", T.r.choice(["Der Abschlag ist fest, die Abrechnung kommt im Frühjahr. Ich rechne mit einer kleinen Rückzahlung.",
                              "Ja. Thomas verhandelt gerade die Rahmenpreise mit Stahlkontor für das nächste Jahr.",
                              "Bei der Fremdbearbeitung sind die Härtereipreise im Frühjahr gestiegen, das ist durch."]))


def seg_overdue(T, op, b):
    over = defaultdict(lambda: [Decimal(0), 0])
    for k_, rest, due in op.values():
        if (b - due).days > 30 and rest > 0:
            over[k_][0] += rest
            over[k_][1] += 1
    lst = sorted(over.items(), key=lambda x: -x[1][0])[:10]
    if not lst:
        T.say("kv02", "Über dreißig Tage überfällig ist praktisch nichts, nur Kleinbeträge.")
        return
    T.say("kv02", "Die Kunden mit Posten über dreißig Tage überfällig:")
    for k, (v, n) in lst:
        T.say("kv02", f"{short(k)}, {n} Rechnung{'en' if n > 1 else ''}, {de(v)} Euro.")
        if k == "C6":
            continue
        T.say("kv01", T.r.choice(["Ist da was im Busch?", "Wird gemahnt?", "Und?"]))
        T.say("kv02", T.r.choice(["Nein, das ist eine Klärung zu einer Fehlmenge, die Gutschrift kommt.",
                                  "Jörg hat gemahnt, Zahlung ist angekündigt.",
                                  "Das ist die übliche Zahlweise dort, die zahlen immer zum Monatsende.",
                                  "Da fehlt beim Kunden der Wareneingang im System, wir haben den Lieferschein noch mal geschickt."]))


def seg_deals(T, dls, KW_):
    big = sorted([x for x in dls if dec(x["betrag"]) >= 20000], key=lambda x: -dec(x["betrag"]))[:12]
    if not big:
        return
    T.say(KW_, "Die größeren offenen Anfragen einzeln:")
    for x in big:
        st = x["stage"] if x["stage"] not in ("Gewonnen", "Verloren") else "Verhandlung"
        T.say(KW_, f"{x['name']}, {teur(dec(x['betrag']))}, Stand {st}.")
        k = T.r.random()
        if k < 0.3:
            T.say("kv01", T.r.choice(["Wie sind die Chancen?", "Wer ist der Wettbewerb?", "Schaffen wir das kapazitätsmäßig?"]))
            T.say(KW_, T.r.choice(["Fünfzig-fünfzig. Die Technik dort mag uns, der Einkauf will billiger.",
                                   "Ein Wettbewerber aus Tschechien und einer aus Baden.",
                                   "Stefan, das wären die Langdreher.", "Gut, wir sind Bestandslieferant."]))
        elif k < 0.45:
            T.say("kv08", "Das wäre wieder für die Langdreher. Bitte rechtzeitig Bescheid geben.")


def seg_complaints_gl(T, rek):
    for x in rek:
        T.say("kv10", f"{x['nr']}, {short(x['kunde'])}: {x['fehler']}, {de(Decimal(x['menge_betroffen']), 0)} Teile betroffen, "
                      f"Ergebnis {x['ergebnis'].lower()}.")
        T.say("kv01", T.r.choice(["Ursache?", "Kostet uns das viel?", "Ist das abgestellt?"]))
        T.say("kv10", T.r.choice(["Werkzeugverschleiß, wir haben die Standmengen angepasst.",
                                  "Die Waschanlage war überfällig für den Badwechsel. Ist jetzt im Wartungsplan.",
                                  "Messmittelfehler beim Werker, Schulung ist gemacht.",
                                  "Überschaubar. Die Teile sind sortiert, der Rest geht zurück an den Kunden."]))


def seg_people_detail(T, d_, leav, join, deps):
    T.say("kv02", "Nach Bereichen: " + ", ".join(f"{k} {v}" for k, v in sorted(deps.items(), key=lambda x: -x[1])) + ".")
    for e in leav[:4]:
        T.say("kv02", f"Ausgeschieden: {e['name']}, {e['abteilung']}, {e['position'].replace('/in', '')}, {e['austrittsgrund'] or 'Vertragsende'}.")
        if T.r.random() < 0.5:
            T.say("kv08" if e["abteilung"] == "Produktion" else "kv01", T.r.choice(["Schade, der war gut.", "Die Stelle ist schon ausgeschrieben.",
                                                                                   "Das hat sich angekündigt."]))
    for e in join[:4]:
        T.say("kv02", f"Neu: {e['name']}, {e['abteilung']}, {e['position'].replace('/in', '')}.")


# ---------------------------------------------------------------- GL: month-specific investment arc and department reports
INDEX_ARC = {
    6: [("kv08", "Zur neuen Index für Halle 2: Wir haben zwei Angebote, Index direkt und ein Händler mit einer Vorführmaschine. Die Vorführmaschine wäre zwanzig Prozent günstiger, aber mit einem Jahr Gewährleistung weniger."),
        ("kv01", "Wie alt ist die Vorführmaschine?"), ("kv08", "Achtzehn Monate, knapp tausend Spindelstunden."),
        ("kv02", "Bei einer Investition in der Größenordnung würde ich keine gebrauchte nehmen. Wir fahren die drei Schichten, da zählt jede Stunde Verfügbarkeit."),
        ("kv01", "Sehe ich auch so. Stefan, hol bitte ein finales Angebot für die neue ein, mit Stangenlader und Späneförderer."),
        ("kv08", "Mache ich. Ich frage auch nach dem Liefertermin, im Moment sind es acht Monate.")],
    7: [("kv08", "Index: Wir waren letzte Woche in Esslingen bei der Vorführung. Die Maschine schafft das Ventilgehäuse in zweiundvierzig Sekunden statt einundsechzig auf der alten G220."),
        ("kv01", "Das ist ein Drittel weniger. Was heißt das für die Kapazität?"),
        ("kv08", "Rund achttausend Stunden im Jahr in drei Schichten, davon können wir die Hälfte für die Ventilgehäuse nehmen und den Rest für die Medizintechnik."),
        ("kv06", "Dann könnte ich die drei Anfragen aus Tuttlingen annehmen."),
        ("kv02", "Ich brauche das Angebot schriftlich mit allem Zubehör, dann rechne ich die Finanzierung.")],
    8: [("kv02", "Zur Index: Das finale Angebot liegt bei 685.000 Euro netto inklusive Stangenlader, Späneförderer und Inbetriebnahme. Ich habe drei Finanzierungsvarianten gerechnet."),
        ("kv02", "Eigenmittel, Darlehen über die Echaz-Alb Bank mit fünf Jahren Laufzeit, oder Leasing über sechzig Monate. Das Darlehen ist am günstigsten, auch wegen der Abschreibung."),
        ("kv01", "Was kostet uns das Darlehen?"), ("kv02", "Die Bank hat 4,1 Prozent angeboten. Das Leasing liegt umgerechnet bei etwa 5,3."),
        ("kv01", "Dann Darlehen. Entscheiden wir im September, wenn die Abrufe für das vierte Quartal da sind.")],
    9: [("kv01", "Index-Entscheidung. Die Abrufe für das vierte Quartal sind da. Katrin?"),
        ("kv06", "Brennwald und Hessler stabil, Rheintal leicht rückläufig, Medizintechnik deutlich steigend. Und Kornmayer, das wissen wir alle."),
        ("kv02", "Kornmayer macht mich vorsichtig. Wenn wir dort ausfallen, fehlen uns rund 1,7 Millionen Umsatz im Jahr."),
        ("kv08", "Die neue Maschine ist aber nicht für Kornmayer, sondern für Ventilgehäuse und Medizintechnik."),
        ("kv01", "Ich würde die Entscheidung noch einen Monat schieben, bis wir bei Kornmayer klarer sehen. Einwände?"),
        ("kv08", "Nein, aber jeder Monat Verschiebung ist ein Monat später Lieferung.")],
    10: [("kv01", "Zur Index: Kornmayer ist jetzt klar, leider. Trotzdem bin ich dafür, die Maschine zu bestellen. Die Medizintechnik wächst, und die G220 ist zwölf Jahre alt."),
         ("kv02", "Finanziell ist es tragbar, auch mit der Wertberichtigung. Ich würde das Darlehen bei der Echaz-Alb Bank zeichnen."),
         ("kv06", "Ich bin dafür."), ("kv10", "Ich auch, wenn wir die Erstmusterkapazität im Messraum mitdenken."),
         ("kv01", "Dann ist es beschlossen. Stefan, bestell bitte. Sabine, Darlehen.")],
    11: [("kv08", "Die Index ist bestellt, Auftragsbestätigung kam letzte Woche. Liefertermin ist Ende Juli 2027, Inbetriebnahme August im Betriebsurlaub."),
         ("kv01", "Gut. Fundament?"), ("kv08", "Das Fundament machen wir im April, der Bauantrag ist nicht nötig, das geht über die Haustechnik."),
         ("kv02", "Das Darlehen ist unterschrieben, Auszahlung bei Lieferung.")],
}

DEPT_REPORT = {
    "kv08": [
        [("kv08", "Kurz aus der Produktion vorweg: Wir haben im letzten Monat die Nachtschicht in Halle 2 durchgehend besetzt bekommen, das war das erste Mal seit März."),
         ("kv01", "Mit Leiharbeitern?"), ("kv08", "Zwei Leiharbeiter, der Rest eigene Leute. Die Leiharbeiter sind gut, einen würde ich gern übernehmen."),
         ("kv02", "Dann bitte mit Anja klären, ob die Stelle im Budget ist.")],
        [("kv08", "Aus der Produktion: Die OEE ist leicht besser, aber die Rüstzeiten sind weiterhin das Hauptthema. Der Rüstworkshop an der Citizen hat etwas gebracht, wir übertragen das jetzt auf die anderen Langdreher."),
         ("kv01", "Wie viel hat es gebracht?"), ("kv08", "Rund vierzig Minuten pro Rüstvorgang. Bei zwanzig Rüstvorgängen pro Woche an der Maschine ist das ein ganzer Tag."),
         ("kv01", "Das ist ordentlich. Weiter so.")],
        [("kv08", "Aus der Produktion: Wir hatten zwei längere Maschinenstillstände, beide an der Index G220. Die Maschine wird alt, die Ersatzteile werden teurer und die Lieferzeiten länger."),
         ("kv01", "Das ist ein Argument mehr für die neue."), ("kv08", "Genau deswegen sage ich es.")],
    ],
    "kv10": [
        [("kv10", "Aus der Qualität vorweg: Die Reklamationsquote liegt bei unter zwanzig ppm über alle Kunden. Das ist gut. Was mich stört, ist der Restschmutz bei den Ventilgehäusen, das kommt immer wieder."),
         ("kv08", "Wir haben die Waschanlage im Frühjahr überholt. Die Ursache ist eher die Verpackung."),
         ("kv10", "Das sehe ich anders, aber das klären wir in der Qualitätsrunde.")],
        [("kv10", "Qualität vorweg: Die Lieferantenbewertung für das Halbjahr ist fertig. Zwei Lieferanten sind auf C gefallen, beide wegen Liefertermintreue, nicht wegen Qualität."),
         ("kv01", "Welche?"), ("kv10", "Eine Härterei und ein Werkzeughändler. Thomas führt Gespräche.")],
    ],
    "kv06": [
        [("kv06", "Aus dem Vertrieb vorweg: Elena war zwei Tage in Tuttlingen bei Medizintechnik-Kunden. Drei konkrete Anfragen, eine davon über Langdreherteile in Titan."),
         ("kv08", "Titan auf den Langdrehern ist schwierig, das ist eine andere Zerspanung."),
         ("kv06", "Ich weiß. Michael rechnet es trotzdem durch, die Margen sind interessant.")],
        [("kv06", "Vertrieb vorweg: Wir haben die Preisanfragen der Kunden für 2027 bekommen, die meisten wollen Preise einfrieren. Ich werde das nicht akzeptieren, solange die Tarifrunde offen ist."),
         ("kv01", "Richtig. Lieber eine Gleitklausel als ein Einfrieren."),
         ("kv02", "Eine Lohnkostengleitklausel wäre fair, die akzeptieren aber nur die wenigsten.")],
    ],
}


TASK_REVIEW = {
    6: [("kv01", "Aufgaben vom letzten Mal. Stefan, die Angebote für die neue Drehmaschine?"),
        ("kv08", "Liegen vor, dazu komme ich unter Produktion."),
        ("kv01", "Katrin, die Zielkundenliste Medizintechnik?"), ("kv06", "In Arbeit, Elena sammelt noch.")],
    7: [("kv01", "Aufgaben vom letzten Mal. Stefan, das finale Angebot der Index?"),
        ("kv08", "Wir waren zur Vorführung, ich berichte gleich. Das schriftliche Angebot kommt diese Woche."),
        ("kv01", "Sabine, die Kreditlimits?"), ("kv02", "Liste ist fertig, ich habe sie euch geschickt. Auffällig ist eigentlich nur ein Kunde.")],
    8: [("kv01", "Aufgaben. Sabine, Finanzierung der Index?"), ("kv02", "Durchgerechnet, kommt unter Produktion."),
        ("kv01", "Katrin, Zielkunden Medizintechnik?"), ("kv06", "Liste ist fertig, sieben Firmen, drei davon mit konkretem Bedarf.")],
    9: [("kv01", "Aufgaben vom letzten Mal: Die Index wollten wir heute entscheiden. Machen wir unter Produktion."),
        ("kv01", "Sabine, die PV-Anlage?"), ("kv02", "Angebot liegt vor, ich würde es mit der Investitionsplanung 2027 entscheiden.")],
    10: [("kv01", "Aufgaben: Die Index-Entscheidung hatten wir um einen Monat geschoben. Heute entscheiden wir."),
         ("kv01", "Katrin, die Preisrunde 2027?"), ("kv06", "Die Vorbereitung läuft, je Kunde mit Deckungsbeitrag, wie besprochen.")],
    11: [("kv01", "Aufgaben vom letzten Mal: Index bestellen, Darlehen. Stefan?"), ("kv08", "Bestellt, ich berichte gleich."),
         ("kv01", "Jörg, die Forderungsanmeldung Kornmayer?"), ("kv02", "Jörg ist heute nicht dabei. Sie ist vorbereitet und geht nächste Woche raus.")],
}
INDEX_TASK = {6: ("Finales Angebot neue Index Halle 2 einholen", "Stefan Braun", "Neue Drehmaschine Halle 2: finales Angebot für Neumaschine einholen (keine Vorführmaschine)."),
              7: ("Finanzierungsvarianten Index Halle 2", "Sabine Vogt", "Index Halle 2: Vorführung in Esslingen; Taktzeit Ventilgehäuse 42 s statt 61 s."),
              8: ("Entscheidungsvorlage Index Halle 2 (September)", "Sabine Vogt", "Index Halle 2: Angebot 685.000 € netto; Finanzierung über Darlehen bevorzugt; Entscheidung im September."),
              9: ("Index-Entscheidung zur nächsten GL", "Dr. Andreas Kleinert", "Index Halle 2: Entscheidung wegen Kornmayer um einen Monat verschoben."),
              10: ("Index bestellen; Darlehen zeichnen", "Stefan Braun", "Index Halle 2 beschlossen; Bestellung und Darlehen Echaz-Alb Bank."),
              11: ("Fundament Index Halle 2 planen", "Stefan Braun", "Index Halle 2 bestellt; Liefertermin Ende Juli 2027.")}


def seg_dept_reports(T, d_):
    r = T.r
    T.say("kv01", "Bevor wir zu den Zahlen kommen, kurze Runde aus den Bereichen, jeder zwei Minuten.")
    for k in ("kv08", "kv10", "kv06"):
        for i, frag in enumerate(r.sample(DEPT_REPORT[k], 2 if k != "kv08" else 3)):
            if i:
                w0, t0 = frag[0]
                t0 = re.sub(r"^(Kurz )?(Aus der |Aus dem )?(Produktion|Qualität|Vertrieb)( vorweg)?: ", "", t0)
                frag = [(w0, r.choice(["Und noch was: ", "Zweiter Punkt: ", "Außerdem: "]) + t0[0].lower() + t0[1:] if t0.split(" ", 1)[0] in LOWER_OK else
                         r.choice(["Und noch was: ", "Zweiter Punkt: ", "Außerdem: "]) + t0)] + frag[1:]
            TP.play(T, frag, {})


def seg_db_industry(T, mg):
    ind = defaultdict(lambda: [Decimal(0), Decimal(0)])
    for k, (rv_, db_) in mg.items():
        ind[cust(k)["branche"]][0] += rv_
        ind[cust(k)["branche"]][1] += db_
    names = {"automotive": "Automotive", "hydraulics": "Hydraulik", "mechanical": "Maschinenbau", "medical": "Medizintechnik"}
    T.say("kv02", "Nach Branchen: " + ", ".join(f"{names[k]} {pct(v[1] / v[0]) if v[0] else '–'}" for k, v in sorted(ind.items())) + ".")
    T.say("kv01", "Die Medizintechnik bleibt also vorne?" if ind["medical"][0] and ind["medical"][1] / ind["medical"][0] >= max(
        (v[1] / v[0] for v in ind.values() if v[0]), default=0) else "Interessant, die Medizintechnik ist nicht mehr vorne.")
    T.say("kv02", T.r.choice(["Ja, wegen der Spezifikationen und der kleineren Konkurrenz.", "Das schwankt mit dem Produktmix.",
                              "Bei Automotive drücken die Preise, das sieht man deutlich."]))


def seg_db_detail(T, mg):
    seg_db_industry(T, mg)
    big = sorted(((k, v) for k, v in mg.items() if v[0] > 40000), key=lambda x: -x[1][0])[:15]
    if not big:
        return
    T.say("kv02", "Ich gehe die Deckungsbeiträge der größten Kunden einmal durch, die Liste habt ihr im Anhang.")
    for k, (rv_, db_) in big:
        p = db_ / rv_
        T.say("kv02", f"{short(k)}: Teileumsatz {teur(rv_)}, Deckungsbeitrag {teur(db_)}, {pct(p)}.")
        if p < Decimal("0.22"):
            T.say("kv01", T.r.choice([f"{short(k)} ist unter zweiundzwanzig Prozent. Das ist zu wenig.", f"Bei {short(k)} müssen wir ran."]))
            T.say("kv06", T.r.choice(["Das nehme ich in die Preisrunde mit.", "Das sind die kleinen Losgrößen, wir reden über Mindestmengen.",
                                      "Da ist viel Edelstahl drin, und wir haben keine MTZ-Klausel."]))
        elif p > Decimal("0.32") and T.r.random() < 0.6:
            T.say("kv01", f"{short(k)} ist sehr gut. Bitte pflegen.")


def seg_shiftplan(T, d_):
    """Production: next week's shift plan and overtime."""
    r = T.r
    nw = d_ + TD(days=7)
    absn = [a for a in V.abwesenheiten if a["art"] == "Urlaub" and a["von"] <= (nw + TD(days=4)).isoformat() and a["bis"] >= nw.isoformat()]
    prod_ids = {e["personalnummer"] for e in headcount(d_, ("Produktion",))}
    urlaub = len([a for a in absn if a["personalnummer"] in prod_ids])
    T.say("kv08", f"Schichtplan für KW {kw(nw)}. Markus, wie sieht es aus?")
    T.say("kv09", f"Für nächste Woche sind in der Produktion {urlaub} Leute im Urlaub eingetragen. "
                  + r.choice(["Das ist machbar.", "Das ist viel, ich brauche Überstunden am Samstag.", "Geht, solange keiner krank wird."]))
    T.say("kv09", "Frühschicht voll besetzt, Spätschicht fehlen mir zwei an den Langdrehern, Nachtschicht wie immer knapp.")
    T.say("kv08", r.choice(["Samstag nur freiwillig, und nur Früh. Ich will keine Diskussion mit dem Betriebsrat.",
                            "Dann Samstagsschicht für die Langdreher, bitte bis Mittwoch die Namen.",
                            "Keine Samstagsschicht diese Woche, das Überstundenkonto ist zu voll."]))
    T.say("kv09", r.choice(["Okay.", "Ich frage rum.", "Dann schiebe ich die Muster auf die Woche danach."]))
    if r.random() < 0.5:
        T.say("kv11", "Und im Versand habe ich nächste Woche nur drei Leute, einer ist auf Schulung für den Gefahrgutschein.")
        T.say("kv08", "Reicht das für die Abholungen?")
        T.say("kv11", "Wenn die Lieferscheine bis vierzehn Uhr fertig sind, ja.")


def seg_last_tasks(T, d_):
    r = T.r
    T.say("kv08", "Kurz die Aufgaben von letzter Woche.")
    T.say("kv09", r.choice(["Die Rückstände sind bis auf zwei Positionen raus. Die zwei warten auf die Härterei.",
                            "Rückstände sind abgearbeitet, bis auf eine Kleinstmenge.",
                            "Die Rückstände: Hälfte ist raus, der Rest kommt diese Woche."]))
    T.say("kv11", r.choice(["Die Sonderfahrt ist geklärt, die Kosten gehen auf uns, der Vertrieb legt die Aufträge jetzt am selben Tag an.",
                            "Die neuen Etiketten für die KLT sind da.",
                            "Die Spedition hat die Abholzeiten bestätigt, ab nächster Woche um vierzehn und neunzehn Uhr."]))
    T.say("kv10", r.choice(["Die Messprotokolle habe ich bekommen, alles in Ordnung, wir gehen zurück auf Stichprobe.",
                            "Die Prüfanweisungen an den Maschinen sind aktualisiert.",
                            "Die Kalibrierung der Messschieber ist durch."]))
    T.say("kv08", "Gut. Danke.")


def seg_key_accounts(T, d_, a, b):
    """GL: Florian and Katrin each go through their largest accounts: deliveries last month and open order lines."""
    X = IDX()
    T.say("kv01", "Florian ist heute nicht dabei. Katrin, gib uns bitte kurz den Stand bei den großen Kunden, auch bei Florians.")
    deliv = defaultdict(lambda: [0, 0])
    for e in V.entregas:
        if a.isoformat() <= e["datum"] <= b.isoformat():
            deliv[e["kunde"]][0] += 1
            deliv[e["kunde"]][1] += _pieces(e["lieferschein"])
    openl = defaultdict(int)
    for o in V.pedidos_venta:
        if o["datum"] <= d_.isoformat():
            for l in X["pvl"][o["auftrag"]]:
                if l["status"] not in ("geliefert", "storniert"):
                    openl[o["kunde"]] += 1
    for k in ("C1", "C2", "C3", "C4", "C5", "C7", "C8", "C9", "C10", "C11"):
        n, p = deliv.get(k, (0, 0))
        T.say("kv06", f"{short(k)}: im {MONTHS_DE[b.month - 1]} {n} Lieferungen mit {de(p, 0)} Teilen, heute {openl.get(k, 0)} offene Auftragspositionen. "
                      + T.r.choice(["Keine Besonderheiten.", "Nächste Woche ist ein Termin beim Einkauf.", "Die wollen über die Preise 2027 reden.",
                                    "Die Qualität ist zufrieden, das letzte Lieferantenaudit war gut.", "Die Prognosen sind gerade unsicher."]))
        if T.r.random() < 0.35:
            T.say("kv01", T.r.choice(["Danke.", "Gut.", "Bitte bei der nächsten Runde mehr dazu.", "Wann warst du zuletzt vor Ort?"]))


def seg_zugferd(T, a, b):
    n = len([f for f in V.facturas_venta if f["format"].startswith("ZUGFeRD") and a.isoformat() <= f["datum"] <= b.isoformat()])
    if not n:
        return
    T.say("kv02", f"Zur E-Rechnung: Im {MONTHS_DE[b.month - 1]} sind {n} Rechnungen als ZUGFeRD an die zwölf großen Kunden gegangen. "
                  + T.r.choice(["Rückfragen gab es keine.", "Ein Kunde hatte Probleme beim Einlesen, das lag an deren Software.",
                                "Die Kunden sind zufrieden, die Zahlungseingänge sind eher schneller geworden."]))
    T.say("kv01", "Und ab Januar 2027 für alle?")
    T.say("kv02", "Ja, ab 2027 ist es Pflicht. Jörg testet das im Dezember mit den restlichen Kunden.")


def seg_sick_depts(T, y, mo):
    parts = []
    for dep in ("Produktion", "Logistik & Versand", "Qualitätsmanagement", "Konstruktion", "Vertrieb"):
        parts.append(f"{dep} {pct(sick_rate_month(y, mo, (dep,)))}")
    T.say("kv02", "Krankenquote nach Bereichen: " + ", ".join(parts) + ".")
    T.say("kv01", T.r.choice(["Die Produktion ist wieder über dem Schnitt.", "Das ist im Rahmen.", "Haben wir da Langzeitkranke drin?"]))
    T.say("kv02", T.r.choice(["Zwei Langzeitkranke, die verzerren das.", "Ja, saisonal. Anja beobachtet das.",
                              "Ja. Das betriebliche Eingliederungsmanagement läuft für drei Kollegen."]))


def seg_safety_gl(T, d_):
    T.say("kv01", "Arbeitssicherheit, Stefan.")
    T.say("kv08", T.r.choice(["Keine meldepflichtigen Unfälle. Zwei Beinaheunfälle, beide im Gang zur Säge, wir haben die Markierung erneuert.",
                              "Ein Arbeitsunfall mit Ausfallzeit, Schnittverletzung beim Spänewechsel, drei Tage. Die Unterweisung ist wiederholt.",
                              "Keine Unfälle. Die Begehung mit der Fachkraft für Arbeitssicherheit war ohne große Mängel."]))
    T.say("kv01", "Danke. Das bleibt bitte so.")


DATES = {6: "Betriebsversammlung am 2. Juli, Sommerfest am 17. Juli.",
         7: "Betriebsurlaub 3. bis 14. August, Notdienst Versand ist organisiert.",
         8: "Brennwald-Prozessaudit im vierten Quartal, Termin kommt noch.",
         9: "IATF-Überwachungsaudit am 13. Oktober, ISO 14001 am 27. Oktober.",
         10: "Weihnachtsfeier am 11. Dezember, Inventur am 31. Dezember.",
         11: "Budgetabgabe Mitte Dezember, Weihnachtsfeier am 11., Betriebsurlaub ab 21. Dezember."}


def seg_dates(T, d_):
    t = DATES.get(d_.month)
    if t:
        T.say("kv01", "Termine noch, Laura hat mir eine Liste gegeben: " + t)
        T.say("kv02", T.r.choice(["Danke, ist im Kalender.", "Bitte rechtzeitig an alle.", "Passt."]))


# ---------------------------------------------------------------- write
def _names(keys):
    return [person(k)["name"] if k.startswith(("kv", "P")) else k for k in keys]


def write_meeting(m, spec):
    d_ = pd(m["fecha"])
    T = spec["T"]
    org = person(spec["org"])["name"]
    hh, mi = spec["hh"]
    sec = hnum("sec", m["id"], mod=50)
    stamp = f"{d_.strftime('%Y%m%d')}_{hh:02d}{mi:02d}{sec:02d}"
    vtt_path = out("teams", org, "Aufzeichnungen", docs.fname(f"{spec['title']}-{stamp}-Besprechungstranskript", 120) + ".vtt")
    total = T.vtt(vtt_path)
    minutes = round(total / 60, 1)
    parts = spec.get("participants") or _names(m["participantes"].split("|"))
    ext = spec.get("external", [])
    author = person(spec.get("author", spec["org"]))["name"]
    blocks = []
    if spec.get("conf"):
        blocks.append(("b", "VERTRAULICH – nur Geschäftsleitung"))
    blocks += [("h1", spec.get("doc_title", f"Besprechungsnotiz: {spec['title']}")),
               ("kv", [("Datum", f"{WD_DE[d_.weekday()]}, {dd(d_)}"), ("Uhrzeit", f"{hh:02d}:{mi:02d} – " + _end(hh, mi, minutes)),
                       ("Ort", spec.get("place", "Microsoft Teams")),
                       ("Teilnehmer K&V", ", ".join(parts)),
                       *([("Teilnehmer extern", ", ".join(ext))] if ext else []),
                       ("Protokoll", author)])]
    if spec.get("lang") == "en":
        blocks = [("h1", spec.get("doc_title", f"Meeting notes: {spec['title']}")),
                  ("kv", [("Date", d_.strftime("%d %B %Y")), ("Time", f"{hh:02d}:{mi:02d} – " + _end(hh, mi, minutes) + " CET"),
                          ("Location", "Microsoft Teams"), ("Kleinert & Vogt", ", ".join(parts)),
                          ("Brno Precision Assemblies", ", ".join(ext)), ("Minutes", author)])]
    en = spec.get("lang") == "en"
    spec["results"] = [re.sub(r"(?<!\.)\.\.(?!\.)", ".", x) for x in spec["results"]]
    blocks += [("h2", "Agenda" if en else "Tagesordnung"), ("numbers", spec["agenda"]),
               ("h2", "Results" if en else "Ergebnisse"), ("bullets", spec["results"]),
               ("h2", "Action items" if en else "Aufgaben"),
               ("table", ["No.", "Action", "Owner", "Due"] if en else ["Nr.", "Aufgabe", "Verantwortlich", "Termin"],
                [[str(i + 1), t, o, dd(x)] for i, (t, o, x) in enumerate(spec["tasks"])])]
    if spec.get("extra"):
        blocks += spec["extra"]
    blocks.append(("meta", ("Minutes based on the Teams transcript; please send corrections within three working days." if en else
                            "Protokoll auf Basis der Teams-Aufzeichnung erstellt. Korrekturen bitte innerhalb von drei Arbeitstagen an "
                            + author + ".")))
    notes_path = out("teams", org, "Besprechungsnotizen", docs.fname(spec["notes_name"], 120))
    when = dt.datetime(d_.year, d_.month, d_.day, min(hh + 2 + hnum("n", m["id"], mod=5), 18), hnum("nm", m["id"], mod=60))
    docs.docx(notes_path, blocks, title=spec["title"], author=author, when=when)
    register("reuniones", id=m["id"], fecha=m["fecha"], hora=f"{hh:02d}:{mi:02d}", organisator=org,
             teilnehmer="; ".join(parts + ext), minuten=minutes, woerter=T.words(), vertraulich=m["confidencial"],
             hecho=m["hecho"], notizen=rel(notes_path), transkript=rel(vtt_path))
    return 2


def _end(hh, mi, minutes):
    t = hh * 60 + mi + int(round(minutes))
    return f"{t // 60:02d}:{t % 60:02d}"


def build(m):
    d_ = pd(m["fecha"])
    if m["tipo"] == "Produktionsbesprechung":
        return production(m, d_)
    if m["tipo"] == "Geschäftsleitungsrunde":
        return management(m, d_)
    from . import teams_kunden
    return teams_kunden.build(m, d_)


def selected():
    ids = SAMPLE_IDS if base.SAMPLE else None
    res = []
    for m in V.reuniones:
        if ids is not None:
            if m["id"] in ids:
                res.append(m)
        elif in_docs(m["fecha"]) or m["id"] in KEY_EARLY:
            res.append(m)
    return res


def run():
    from . import teams_vary
    teams_vary.reset()
    n = 0
    meetings = selected()
    for m in meetings:
        n += write_meeting(m, build(m))
    return {"meetings": len(meetings), "files": n}


def seg_gl_more(T, d_, a, b, per, per_prev):
    """GL long form: MTZ table, supplier certificates, payroll, HR, side remarks and the final round."""
    r = T.r
    mt = {x["monat"]: x for x in V.mtz_tarifas}
    cur, prv = mt.get(f"{b.year}-{b.month:02d}"), mt.get(f"{comun.add_months(b.year, b.month, -1)[0]}-{comun.add_months(b.year, b.month, -1)[1]:02d}")
    if cur and prv:
        T.say("kv02", f"Die Zuschläge: Legierungszuschlag 1.4305 bei Brehm {de(dec(cur['legierungszuschlag_14305_lieferant']))} Euro pro Kilo, Vormonat "
                      f"{de(dec(prv['legierungszuschlag_14305_lieferant']))}. Stahlzuschlag {de(dec(cur['stahlzuschlag_lieferant']))}, Vormonat {de(dec(prv['stahlzuschlag_lieferant']))}.")
        T.say("kv01", r.choice(["Das bleibt ein Thema.", "Wenigstens stabil.", "Thomas soll die Preisentwicklung im Blick behalten."]))
    soon = [c for c in V.certificados if c["inhaber"] != "K&V" and d_.isoformat() <= c["gueltig_bis"] <= (d_ + TD(days=120)).isoformat()]
    if soon:
        T.say("kv10", "Lieferantenzertifikate, die in den nächsten vier Monaten ablaufen: " +
              ", ".join(f"{sup_name(c['inhaber'])} {c['norm']} bis {dd(c['gueltig_bis'])}" for c in soon) + ".")
        T.say("kv01", "Thomas fordert die an?")
        T.say("kv10", "Ja, die Liste hat er.")
    sal = defaultdict(list)
    for g in V.gehaelter:
        sal[g["personalnummer"]].append(g)
    tot = Decimal(0)
    for e in headcount(b):
        cur_ = None
        for g in sorted(sal.get(e["personalnummer"], []), key=lambda x: x["gueltig_ab"]):
            if g["gueltig_ab"] <= b.isoformat():
                cur_ = g
        if cur_:
            tot += dec(cur_["monatsgehalt_brutto"])
    T.say("kv02", f"Die Lohn- und Gehaltssumme brutto lag im {MONTHS_DE[b.month - 1]} bei {mio(tot)} ohne Arbeitgeberanteile und Einmalzahlungen.")
    for frag in r.sample(TP.SIDE_GL, 3):
        TP.play(T, frag, {})
    for frag in r.sample(TP.HR_GL, 2):
        TP.play(T, frag, {})
    T.say("kv01", "Dann noch eine Runde, jeder ein Satz, wenn noch etwas ist.")
    for who, opts in TP.ROUND_GL:
        T.say(who, r.choice(opts))


def seg_outlook_gl(T, d_):
    y2, m2 = comun.add_months(d_.year, d_.month, 1)
    TP.play(T, TP.FORECAST_GL, {})
    tot = 0
    for k in ("C1", "C2", "C3", "C4", "C5", "C7", "C8", "C9", "C10"):
        fest, p1, rows = calloff_total(k, f"{d_.year}-{d_.month:02d}")
        nf, _, _ = calloff_total(k, f"{y2}-{m2:02d}")
        if not fest:
            continue
        tot += fest
        T.say("kv06", f"{short(k)}: {de(fest, 0)} Stück fest für {MONTHS_DE[d_.month - 1]}" + (f", für {MONTHS_DE[m2 - 1]} schon {de(nf, 0)} im neuen Abruf." if nf else
                                                                                         f", Prognose {MONTHS_DE[m2 - 1]} {de(p1, 0)}."))
        if T.r.random() < 0.3:
            T.say("kv08", T.r.choice(["Das schaffen wir.", "Das wird bei den Langdrehern eng.", "Okay."]))
    T.say("kv06", f"Zusammen bei den Großen gut {de(round(tot, -3), 0)} Stück fest. Vom Umsatz her erwarte ich einen ähnlichen Monat wie den letzten.")
    T.say("kv02", "Das deckt sich mit meiner Hochrechnung.")
