"""Microsoft Teams: meeting transcripts (.vtt, as Teams exports them) and meeting notes (.docx).

Scope: every meeting of reuniones.csv in the document window (Jun - Nov 2026) plus the key earlier customer and topic
meetings. Routine meetings (weekly production meeting, monthly management meeting) are built from the ground truth
of that week / month; the customer and topic meetings are hand-written in teams_kunden.py.

Folders (OneDrive of the organiser, as Teams stores them):
    Reuniones - Teams/<Organisator>/Aufzeichnungen/<Titel>-<JJJJMMTT>_<HHMMSS>-Besprechungstranskript.vtt
    Reuniones - Teams/<Organisator>/Besprechungsnotizen/<each organiser's own naming>.docx
"""
import datetime as dt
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
FILL_EN = ["Yes.", "Okay.", "Right.", "Sure.", "Understood.", "Great.", "Yes, exactly."]


# ---------------------------------------------------------------- transcript builder
class Tx:
    def __init__(self, seed, lang="de"):
        self.seed, self.lang = seed, lang
        self.r = rng("teams", seed)
        self.cues = []  # (speaker, text)
        self.last = None

    def say(self, who, text):
        """who: org key / P-number / a plain name. Long turns are cut into cues of one or two sentences."""
        name = who if " " in who and not who.startswith(("kv", "P1")) else person(who)["name"]
        sents = [s.strip() for s in _split(text) if s.strip()]
        buf = []
        for s in sents:
            buf.append(s)
            if len(" ".join(buf)) > 70 or self.r.random() < 0.45:
                self.cues.append((name, " ".join(buf)))
                buf = []
        if buf:
            self.cues.append((name, " ".join(buf)))
        self.last = name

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
            dur = max(0.9, len(txt) / r.uniform(13.5, 16.5))
            gap = r.uniform(0.15, 0.9) if spk == prev else r.uniform(0.4, 2.2)
            if r.random() < 0.03:
                gap += r.uniform(3, 9)
            t += gap
            lines += [f"{uid}/{i + 12}-0", f"{_ts(t)} --> {_ts(t + dur)}", f"<v {spk}>{txt}</v>", ""]
            t += dur
            prev = spk
        docs.write_text(path, "\n".join(lines))
        return t


def _split(text):
    out_, cur = [], ""
    for i, ch in enumerate(text):
        cur += ch
        if ch in ".?!" and (i + 1 == len(text) or text[i + 1] == " ") and not cur.rstrip().endswith(
                ("z. B.", "ca.", "Nr.", "bzw.", "Dr.", "u. a.", "d. h.", "inkl.", "Stk.", "KW.", "ggf.")):
            out_.append(cur)
            cur = ""
    if cur:
        out_.append(cur)
    return out_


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
    T.say(SB, r.choice(["Guten Morgen zusammen. Dann fangen wir an, ist ja Montag, wir haben einiges.",
                        "Morgen. Ich glaube, wir sind vollzählig, Markus ist aus der Halle zugeschaltet. Legen wir los.",
                        "So, guten Morgen. Kurze Runde heute, um halb neun habe ich schon den nächsten Termin."]))
    T.say(MZ, "Morgen. Ihr hört mich? Ich steh an der Hermle, hier ist es ein bisschen laut.")
    T.say(SB, "Geht schon. Wir machen es wie immer: Lieferungen, Maschinen, Personal, Material, Qualität. Uwe, fang du an.")
    if after_shutdown:
        T.say(SB, "Erste Woche nach dem Betriebsurlaub, also bitte realistisch planen. Die Maschinen müssen erst wieder warm werden.")
        T.say(MZ, "Die Langdreher sind seit Freitag wieder an, Warmlaufprogramm ist durch. Die Index hatte nach zwei Wochen Stillstand ein Hydraulikleck, ist aber schon dicht.")
    # deliveries of last week
    nl = sum(v[0] for v in last.values())
    pl = sum(v[1] for v in last.values())
    T.say(UK, f"Letzte Woche sind {nl} Lieferscheine rausgegangen, zusammen {de(pl, 0)} Teile. "
              + ("Alles mit Ammertal, keine Sonderfahrt." if r.random() < 0.6 else
                 "Eine Sonderfahrt hatten wir, weil der Abruf zu spät kam. Das geht auf unsere Kappe, die Kosten muss ich noch klären."))
    T.ack(SB)
    top = sorted(nxt.items(), key=lambda x: -x[1][1])[:6]
    if top:
        T.say(UK, "Für die nächsten zwei Wochen stehen fest im Plan:")
        for k, (n, p) in top:
            add = ""
            if k in ("C1", "C2", "C3"):
                add = " Das ist ein Abruf aus dem Rahmenvertrag, der Termin ist fix."
            elif r.random() < 0.3:
                add = " Da hat die Dispo schon zweimal nachgefragt."
            T.say(UK, f"{short(k)}, {n} Lieferung{'en' if n > 1 else ''}, ungefähr {de(round(p, -1), 0)} Stück.{add}")
            if r.random() < 0.35:
                T.say(SB, r.choice([f"Schaffen wir {short(k)} mit der aktuellen Belegung, Markus?",
                                    f"Ist bei {short(k)} das Material da?", f"Bei {short(k)} keine Teilmengen bitte, die haben sich letztes Mal beschwert."]))
                T.say(MZ, r.choice(["Ja, wenn die Nachtschicht durchläuft, ja.", "Material ist da, liegt in der Säge.",
                                    "Knapp. Ich würde am Mittwoch Überstunden fahren.", "Ja. Ist schon gerüstet."]))
    if back:
        tb = sorted(back.items(), key=lambda x: -x[1][1])[:3]
        T.say(SB, "Dann Rückstände. Was ist älter als vier Wochen und noch nicht komplett raus?")
        for k, (n, p) in tb:
            T.say(UK, f"{short(k)}: {n} Position{'en' if n > 1 else ''}, zusammen noch {de(p, 0)} Stück offen.")
        T.say(SB, "Das muss diese Woche runter. Markus, plan das bitte vor den neuen Abrufen ein, sonst ruft wieder der Vertrieb an.")
        T.say(MZ, "Mach ich. Wobei ich dafür die Citizen umrüsten muss, das kostet mich einen halben Tag.")
        T.ack(SB)
    else:
        T.say(UK, "Rückstände über vier Wochen haben wir aktuell keine. Das ist die erste Woche seit langem.")
        T.say(SB, "Sehr gut. Das sag ich heute auch in der GL.")
    # machines
    T.say(SB, "Maschinen. Markus.")
    inc = r.sample(INCIDENTS, 2)
    for mname, txt in inc:
        T.say(MZ, f"Die {mname}: {txt}.")
        T.say(SB, r.choice(["Wie lange steht sie dann?", "Was heißt das für die Termine?", "Haben wir eine Ausweichmaschine?"]))
        T.say(MZ, r.choice(["Einen halben Tag, wenn der Techniker pünktlich kommt.",
                            "Für die Termine erstmal nichts, ich verschiebe das auf die zweite Maschine.",
                            "Ausweichen geht nur auf die Index, aber die ist voll. Ich würde es am Samstag nachholen."]))
    for mname, place, what in r.sample(MACH, 4):
        if mname in [i[0] for i in inc]:
            continue
        T.say(MZ, f"{mname} läuft, {r.choice(['drei Schichten', 'zwei Schichten', 'durchgehend mit Nachtschicht'])}, gerade {what}.")
    oee = Decimal(str(round(r.uniform(0.71, 0.82), 3)))
    T.say(SB, f"Die OEE über alle Drehmaschinen lag letzte Woche bei {pct(oee)}. Ziel bleibt achtzig. Die Rüstzeiten sind das Thema, nicht die Störungen.")
    T.say(MZ, "Das liegt an den vielen kleinen Abrufen. Wenn ich für hundertfünfzig Stück rüste, kriege ich keine achtzig Prozent.")
    T.say(SB, "Ich weiß. Nimm das bitte trotzdem mit, wir reden in der Teamleiterrunde darüber.")
    # people
    T.say(SB, "Personal.")
    T.say(MZ, f"In der Fertigung fehlen heute {len(sk)} Leute krank, bei {hc} in der Produktion insgesamt. Das sind gut {pct(rate, 0)}."
              + (" Zwei davon in der Nachtschicht, die ist damit nur halb besetzt." if len(sk) > 6 else ""))
    if rate > Decimal("0.06"):
        T.say(SB, "Das ist viel. Können wir aus der Frühschicht jemanden in die Nacht schieben?")
        T.say(MZ, "Freiwillig ja, angeordnet nicht, das will der Betriebsrat vorher wissen.")
        T.say(SB, "Dann frag bitte freiwillig. Und gib Anja Bescheid, falls es länger dauert.")
    else:
        T.say(SB, "Geht. Urlaub ist eingeplant?")
        T.say(MZ, "Ja, alles im Personio, ich habe nichts Offenes.")
    # material
    recs = [g for g in V.recepciones if d_ - TD(days=7) <= pd(g["datum"]) < d_ and g["einheit"] == "kg"]
    kg = sum(Decimal(g["menge"]) for g in recs)
    T.say(SB, "Material. Thomas ist heute nicht dabei, ich habe mit ihm gesprochen.")
    T.say(SB, f"Letzte Woche kamen {de(kg, 0)} Kilo Stangenmaterial rein. "
              + r.choice(["Edelstahl 1.4404 ist knapp, Brehm liefert erst nächste Woche nach.",
                          "Bei Alu gibt es keine Engpässe.",
                          "Messing ist für die nächsten vier Wochen gedeckt.",
                          "Bei Stahlkontor kommt die Lieferung in zwei Teilen, die erste Hälfte ist da."]))
    T.say(UK, "Die Zeugnisse liegen beim Wareneingang. Ich gebe sie wie immer an die QS.")
    # quality
    T.say(SB, "Qualität. Petra.")
    rek = [x for x in V.reclamaciones_8d if d_ - TD(days=28) <= pd(x["datum"]) <= d_]
    if rek:
        x = rek[-1]
        T.say(PL, f"Wir haben die Reklamation {x['nr']} von {short(x['kunde'])}: {x['fehler']}, betroffen sind {de(Decimal(x['menge_betroffen']), 0)} Teile. "
                  "Der 8D ist in Arbeit, die Sofortmaßnahmen laufen.")
        T.say(SB, "Was brauchst du von der Fertigung?")
        T.say(PL, "Eine hundertprozentige Prüfung bei den nächsten zwei Losen und das Messprotokoll an mich. Danach entscheiden wir, ob wir auf Stichprobe zurückgehen.")
        T.say(MZ, "Machen wir. Das kostet aber Zeit an der Messmaschine.")
    else:
        T.say(PL, "Keine neuen Reklamationen. Die Ausschussquote liegt bei " + pct(Decimal(str(round(r.uniform(0.006, 0.014), 4))), 2)
                  + ". Restschmutz bei den Ventilgehäusen haben wir weiterhin im Blick, die letzten Analysen sind in Ordnung.")
    if d_ == D(2026, 10, 12):
        T.say(PL, "Und morgen ist das IATF-Überwachungsaudit. Der Auditor will um acht Uhr in die Halle. Bitte die Arbeitsplätze aufräumen und die Prüfanweisungen müssen an den Maschinen hängen.")
        T.say(PL, "Am 27. kommt dann noch das Rezertifizierungsaudit ISO 14001, da geht es um Kühlschmierstoffe und Abfall.")
        T.say(UK, "Und Kornmayer: Seit Freitag haben wir eine Liefersperre. Die fertigen Teile stehen gesperrt im Versandlager, ich brauche Platz.")
        T.say(SB, "Die bleiben stehen, bis Sabine etwas anderes sagt. Nicht ausliefern, auch nicht auf Zuruf vom Kunden.")
    if d_ == D(2026, 11, 23):
        T.say(SB, "Noch was: Inventur am 31.12. Die Zählteams stehen nächste Woche fest, bitte bis Freitag die Namen an mich.")
        T.say(UK, "Und die letzte Abholung vor Weihnachten ist am 21.12., danach ist ja Betriebsurlaub.")
    T.say(SB, r.choice(["Gut, sonst noch was? Nein? Dann danke, bis nächste Woche.",
                        "Okay. Wer hat noch was? ... Dann schließen wir. Danke euch.",
                        "Dann war's das. Markus, die Rückstände bitte bis Mittwoch melden. Danke."]))
    agenda = ["Lieferungen Vorwoche und Lieferplan der nächsten zwei Wochen", "Lieferrückstände", "Maschinenstatus und Instandhaltung",
              "Personal und Schichtbesetzung", "Material", "Qualität", "Verschiedenes"]
    res = [f"Vorwoche: {nl} Lieferscheine, {de(pl, 0)} Teile versendet.",
           "Lieferplan nächste zwei Wochen: " + "; ".join(f"{short(k)} {n} LS / ca. {de(round(p, -1), 0)} Stk." for k, (n, p) in top),
           ("Rückstände > 4 Wochen: " + "; ".join(f"{short(k)} {n} Pos. / {de(p, 0)} Stk." for k, (n, p) in sorted(back.items(), key=lambda x: -x[1][1])[:3])) if back else "Keine Rückstände > 4 Wochen.",
           *[f"{mname}: {txt}." for mname, txt in inc],
           f"OEE Drehmaschinen Vorwoche {pct(oee)} (Ziel 80 %).",
           f"Krankmeldungen Produktion heute: {len(sk)} von {hc} ({pct(rate, 1)}).",
           f"Wareneingang Stangenmaterial Vorwoche: {de(kg, 0)} kg."]
    tasks = [("Rückstände einplanen und Stand melden", "Markus Zimmermann", d_ + TD(days=2)),
             (f"Service {inc[0][0]} begleiten", "Markus Zimmermann", d_ + TD(days=3)),
             ("Sonderfahrten Vorwoche: Kosten klären", "Uwe Krüger", d_ + TD(days=4))]
    if rek:
        tasks.append((f"Messprotokolle 100-%-Prüfung {rek[-1]['nr']} an QS", "Markus Zimmermann", d_ + TD(days=7)))
    return dict(title=f"Produktionsbesprechung KW {w}", org="kv08", hh=(7, 30), T=T, agenda=agenda, results=res, tasks=tasks,
                notes_name=f"Protokoll Produktion KW{w:02d}-{d_.year}.docx", place="Besprechungsraum Halle 1 / Teams")


# ---------------------------------------------------------------- monthly management meeting
def management(m, d_):
    T = Tx(m["id"])
    r = T.r
    AK, SV, KW_, SB, PL = "kv01", "kv02", "kv06", "kv08", "kv10"
    y, mo = comun.add_months(d_.year, d_.month, -1)
    a, b = D(y, mo, 1), comun.month_end(y, mo)
    rev = revenue(a, b)
    rev_py = revenue(D(y - 1, mo, 1), comun.month_end(y - 1, mo)) if y > 2025 else None
    ytd = revenue(D(y, 1, 1), b)
    per = revenue(a, b, by_cust=True)
    top = sorted(per.items(), key=lambda x: -x[1])[:5]
    mg = margins(a, b)
    rv = sum(v[0] for v in mg.values())
    db = sum(v[1] for v in mg.values())
    op = open_items(b)
    op_tot = sum(v[1] for v in op.values())
    over30 = sum(v[1] for v in op.values() if (b - v[2]).days > 30)
    korn = sum(v[1] for v in open_items(d_).values() if v[0] == "C6")
    hc = len(headcount(d_))
    hc_prod = len(headcount(d_, ("Produktion",)))
    leav = [e for e in V.empleados if e["austritt"] and a.isoformat() <= e["austritt"] <= b.isoformat()]
    join = [e for e in V.empleados if a.isoformat() <= e["eintritt"] <= b.isoformat()]
    sr = sick_rate_month(y, mo)
    dls = deals_open(d_)
    pipe = sum(dec(x["betrag"]) for x in dls)
    mname = f"{MONTHS_DE[mo - 1]}"
    T.say(AK, f"Guten Morgen. Laura hat die Unterlagen gestern rumgeschickt. Wir gehen wie immer durch: Zahlen {mname}, Vertrieb, Produktion, Qualität, Personal. "
              "Sabine, bitte.")
    T.say(SV, f"Danke. Umsatz {mname}: {mio(rev)} netto, Gutschriften sind schon abgezogen."
              + (f" Vorjahresmonat waren es {mio(rev_py)}." if rev_py else "")
              + f" Kumuliert seit Januar stehen wir bei {mio(ytd)}.")
    if rev_py:
        delta = (rev - rev_py) / rev_py if rev_py else 0
        T.say(AK, f"Also {'plus' if delta >= 0 else 'minus'} {pct(abs(delta))} gegenüber Vorjahr. "
                  + ("Liegt das am August?" if mo == 8 else "Woran liegt das?"))
        T.say(SV, "Im Wesentlichen an den Abrufmengen der Großen. " + ("Der August ist wegen der zwei Wochen Betriebsurlaub nie vergleichbar." if mo == 8 else
                                                                         "Preiseffekte sind klein, die Erhöhungen zum Jahresanfang sind drin."))
    T.say(SV, "Die fünf größten Kunden im Monat:")
    for k, v in top:
        T.say(SV, f"{short(k)} mit {teur(v)}.")
    T.say(SV, f"Deckungsbeitrag auf Basis Herstellkosten: {mio(db)} auf {mio(rv)} Teileumsatz, das sind {pct(db / rv if rv else 0)}.")
    mtop = sorted(((k, v) for k, v in mg.items() if v[0] > 30000), key=lambda x: x[1][1] / x[1][0])
    if mtop:
        k, (rv_, db_) = mtop[0]
        T.say(SV, f"Am schlechtesten ist wieder {short(k)} mit {pct(db_ / rv_)}. Am besten {short(mtop[-1][0])} mit {pct(mtop[-1][1][1] / mtop[-1][1][0])}.")
        T.say(KW_, f"{short(k)} hat viele kleine Abrufe, da fressen uns die Rüstkosten auf. Ich spreche das beim nächsten Preisgespräch an.")
    T.say(AK, "Forderungen?")
    T.say(SV, f"Offene Posten zum Monatsende {mio(op_tot)}, davon mehr als dreißig Tage überfällig {teur(over30)}.")
    if korn and d_ >= D(2026, 8, 20):
        T.say(SV, f"Und Kornmayer. Da sind heute {eur_s(korn, 2)} brutto offen.")
        if d_ < D(2026, 9, 15):
            T.say(SV, "Die letzte Zahlung kam am 11. August. Seitdem nichts, auch keine Rückmeldung auf Anrufe. Jörg hat die erste Mahnung vorbereitet.")
            T.say(AK, "Kornmayer war doch immer zuverlässig. Florian, Katrin, wisst ihr was?")
            T.say(KW_, "Man hört, dass ihr größter Kunde Aufträge verlagert hat. Bestätigt ist nichts.")
            T.say(AK, "Dann bitte genau beobachten. Wenn bis Ende September nichts kommt, reden wir über eine Liefersperre.")
        elif d_ < D(2026, 10, 12):
            T.say(SV, "Zwei Mahnungen sind raus, das Gespräch über eine Ratenzahlung hat nichts gebracht. Ich schlage vor, ab morgen nicht mehr zu liefern.")
            T.say(AK, "Einverstanden. Liefersperre ab morgen, ich will keinen Euro mehr ins Risiko schieben.")
            T.say(KW_, "Ich informiere den Einkauf bei Kornmayer. Das wird nicht schön.")
            T.say(SB, "Die laufenden Teile fertigen wir zu Ende? Material ist ja schon gesägt.")
            T.say(AK, "Fertigen ja, ausliefern nein. Die Teile bleiben bei uns im Lager.")
        else:
            T.say(SV, "Kornmayer hat am 12. Oktober Insolvenz beantragt. Der vorläufige Insolvenzverwalter hat sich gemeldet. "
                      "Jörg meldet die Forderung an, die Unterlagen sind in Arbeit.")
            T.say(AK, "Und bilanziell?")
            T.say(SV, "Wir bilden eine Einzelwertberichtigung auf den Nettobetrag. Die Quote kennt noch niemand, ich rechne mit höchstens zehn Prozent.")
    T.say(AK, "Danke. Vertrieb, Katrin.")
    T.say(KW_, f"In HubSpot haben wir {len(dls)} offene Anfragen und Angebote mit zusammen {mio(pipe)}. "
               + r.choice(["Zwei größere Musteraufträge sind in der Kalkulation bei Michael.",
                           "Die Medizintechnik ist gerade der aktivste Bereich, Elena hat drei neue Anfragen.",
                           "Bei Automotive ist es ruhig, die Kunden halten sich mit neuen Projekten zurück."]))
    if d_ == D(2026, 6, 9):
        T.say(SV, "Ein Punkt noch dazu: Ab Juli schicken wir den zwölf größten Kunden die Rechnungen als ZUGFeRD. Jörg schreibt die Kunden nächste Woche an.")
        T.say(AK, "Gut. Verpflichtend wird das ja erst 2027, dann sind wir vorne dran.")
    if d_ == D(2026, 7, 8):
        T.say(SV, "Ich habe euch die Deckungsbeiträge je Kunde für das erste Halbjahr heute Morgen per Mail geschickt. Bitte vertraulich behandeln, das geht nicht an den Vertrieb weiter.")
        T.say(KW_, "Verstanden. Ich will die Zahlen aber für die Preisgespräche im Herbst haben, zumindest für meine Kunden.")
        T.say(SV, "Für deine Kunden bekommst du sie, aber nicht als Liste für alle.")
    T.say(AK, "Produktion. Stefan.")
    bl = backlog_at(d_)
    T.say(SB, f"Wir haben {sum(v[0] for v in bl.values())} Positionen im Rückstand über vier Wochen. "
              + r.choice(["Die Langdreher sind am Limit.", "Die Nachtschicht ist wegen Krankheit dünn besetzt.",
                          "Hauptthema sind die Rüstzeiten bei den kleinen Abrufen."])
              + f" Die OEE lag im {mname} bei {pct(Decimal(str(round(r.uniform(0.72, 0.8), 3))))}.")
    T.say(AK, "Und die neue Index für Halle 2?")
    T.say(SB, "Die Angebote liegen vor. Ich würde gern in der nächsten Runde eine Entscheidung haben, Lieferzeit sind acht Monate.")
    T.say(AK, "Sabine, rechne bitte die Finanzierung durch. Wir entscheiden im nächsten Monat.")
    T.say(AK, "Qualität, Petra.")
    rek = [x for x in V.reclamaciones_8d if a.isoformat() <= x["datum"] <= b.isoformat()]
    T.say(PL, f"Im {mname} hatten wir {len(rek)} neue Reklamation{'en' if len(rek) != 1 else ''}."
              + (" " + "; ".join(f"{x['nr']} {short(x['kunde'])}, {x['fehler']}" for x in rek) + "." if rek else "")
              + " Die 8D-Fristen halten wir ein.")
    if d_ == D(2026, 10, 8):
        T.say(PL, "Nächste Woche, am 13., ist das IATF-Überwachungsaudit, am 27. die Rezertifizierung ISO 14001. Ich bin zuversichtlich.")
        T.say(SV, "Und vom IT-Thema habt ihr gehört: Im September kam eine gefälschte Mail, angeblich von Stahlkontor, mit einer neuen Bankverbindung. "
                  "Melanie hat das sofort gemeldet, wir haben zurückgerufen, nichts geändert. Daniel macht im November eine Schulung für alle in der Buchhaltung.")
        T.say(AK, "Gut gemacht von Melanie. Bitte auch den Einkauf in die Schulung nehmen.")
    if d_ == D(2026, 11, 9):
        T.say(PL, "Das IATF-Audit am 13.10. haben wir ohne Hauptabweichung bestanden. ISO 14001 ist durch, das neue Zertifikat gilt ab 20. November.")
    T.say(AK, "Personal.")
    T.say(SV, f"Wir sind heute {hc} Mitarbeiter, davon {hc_prod} in der Produktion. Im {mname} {len(join)} Eintritt{'e' if len(join) != 1 else ''}, {len(leav)} Austritt{'e' if len(leav) != 1 else ''}. "
              f"Krankenquote im {mname} rund {pct(sr)}.")
    if leav:
        e = leav[0]
        T.say(SV, f"Ausgeschieden ist unter anderem {e['name']} aus {e['abteilung']}, {e['austrittsgrund'] or 'Vertragsende'}. Die Stelle ist nachbesetzt oder in der Ausschreibung, Anja kümmert sich.")
    T.say(AK, "Danke. Sonst noch etwas? Dann machen wir Schluss. Nächster Termin wie geplant.")
    agenda = [f"Monatszahlen {mname} {y}", "Forderungen und Kreditrisiken", "Vertrieb und Pipeline", "Produktion und Investitionen",
              "Qualität und Audits", "Personal", "Verschiedenes"]
    res = [f"Umsatz {mname}: {mio(rev)} netto" + (f" (Vorjahr {mio(rev_py)})" if rev_py else "") + f"; kumuliert {mio(ytd)}.",
           "Top 5 Kunden im Monat: " + "; ".join(f"{short(k)} {teur(v)}" for k, v in top) + ".",
           f"Deckungsbeitrag (Basis Herstellkosten): {mio(db)} = {pct(db / rv if rv else 0)} vom Teileumsatz.",
           *([f"DB je Kunde (Auszug): " + "; ".join(f"{short(k)} {pct(v[1] / v[0])}" for k, v in mtop[:3] + mtop[-2:])] if mtop else []),
           f"Offene Posten Monatsende {mio(op_tot)}, davon > 30 Tage überfällig {teur(over30)}.",
           *([f"Kornmayer offen (brutto): {de(korn)} €."] if korn and d_ >= D(2026, 8, 20) else []),
           f"Pipeline HubSpot: {len(dls)} offene Deals, {mio(pipe)}.",
           f"Personal: {hc} Mitarbeiter ({hc_prod} Produktion), {len(join)} Eintritte, {len(leav)} Austritte, Krankenquote {pct(sr)}."]
    tasks = [("Finanzierung neue Index Halle 2 durchrechnen", "Sabine Vogt", d_ + TD(days=28)),
             (f"Preisgespräch {short(mtop[0][0])} vorbereiten (Rüstkosten)" if mtop else "Preisgespräche vorbereiten", "Katrin Wagner", d_ + TD(days=21)),
             ("Rückstände abbauen, Stand zur nächsten Runde", "Stefan Braun", d_ + TD(days=28))]
    if korn and D(2026, 8, 20) <= d_ < D(2026, 10, 12):
        tasks.append(("Kornmayer: Mahnwesen / Liefersperre umsetzen", "Sabine Vogt", d_ + TD(days=3)))
    if d_ >= D(2026, 10, 12) and korn:
        tasks.append(("Forderungsanmeldung Kornmayer beim Insolvenzverwalter", "Jörg Hofmann", d_ + TD(days=14)))
    return dict(title=f"Geschäftsleitungsrunde {mname} {y}", org="kv01", hh=(9, 0), T=T, agenda=agenda, results=res, tasks=tasks,
                notes_name=f"{d_.isoformat()} GL-Runde Protokoll VERTRAULICH.docx", place="Besprechungsraum Achalm / Teams",
                author="kv14", conf=True)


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
    n = 0
    meetings = selected()
    for m in meetings:
        n += write_meeting(m, build(m))
    return {"meetings": len(meetings), "files": n}
