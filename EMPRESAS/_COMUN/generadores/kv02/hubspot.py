"""HubSpot CRM export (German UI): companies, contacts, deals and logged activities, as HubSpot writes them
(comma-separated UTF-8 CSV, one file per object, 'hubspot-crm-exports-…' names, IDs in 'Datensatz-ID')."""
import datetime as dt
from collections import defaultdict

from .base import (V, IDX, out, rng, hnum, person, cust, pd, D, TD, END, dec, docs, KV)

EXPORT_DAY = "2026-12-07"


def owner_name(key):
    return person(key)["name"] if key else ""


def ts(d_, seed, h0=8, h1=17):
    """HubSpot export timestamp 'YYYY-MM-DD HH:MM' (Europe/Berlin), deterministic per seed."""
    if isinstance(d_, str):
        d_ = pd(d_)
    r = rng("hsts", seed)
    return f"{d_.isoformat()} {r.randint(h0, h1 - 1):02d}:{r.randint(0, 59):02d}"


STAGE = {"Anfrage eingegangen": "Anfrage eingegangen", "Machbarkeit/Kalkulation": "Machbarkeit / Kalkulation",
         "Angebot versendet": "Angebot versendet", "Verhandlung": "Verhandlung", "Gewonnen": "Abgeschlossen und gewonnen",
         "Verloren": "Abgeschlossen und verloren"}
PROB = {"Anfrage eingegangen": "10", "Machbarkeit/Kalkulation": "20", "Angebot versendet": "40", "Verhandlung": "60",
        "Gewonnen": "100", "Verloren": "0"}
LIFE = {"Lead": "Lead", "Marketing Qualified Lead": "Marketingqualifizierter Lead", "Opportunity": "Verkaufschance",
        "Kunde": "Kunde", "Ehemaliger Kunde": "Sonstiges"}
BRANCHE = {"automotive": "Automobilindustrie", "hydraulics": "Maschinenbau", "mechanical": "Maschinenbau",
           "medical": "Medizinische Geräte"}
ROLE_TITLE = {"Einkauf": ["Einkäufer", "Einkäuferin", "Sachbearbeitung Einkauf", "Operativer Einkauf"],
              "Strategischer Einkauf": ["Strategischer Einkäufer", "Leiter Einkauf", "Commodity Manager Zerspanung",
                                        "Lead Buyer"],
              "Qualitätsmanagement": ["Lieferantenentwicklung", "Qualitätsingenieur", "Leiterin QM", "Supplier Quality Engineer"],
              "Logistik/Disposition": ["Disponent", "Disposition", "Leiter Logistik"],
              "Entwicklung/Konstruktion": ["Konstrukteur", "Entwicklungsingenieur", "Projektleiter Entwicklung"],
              "Kreditorenbuchhaltung": ["Kreditorenbuchhaltung", "Buchhaltung"]}


def _csv(path, header, rows):
    docs.write_text(path, docs.csv_text([header] + rows, sep=",", lineterm="\n", quote_all=True), encoding="utf-8")
    return len(rows)


def companies():
    X = IDX()
    hdr = ["Datensatz-ID", "Name des Unternehmens", "Unternehmensdomain-Name", "Stadt", "Land/Region", "Branche",
           "Lebenszyklusphase", "Unternehmensinhaber", "SAP Kundennummer", "Telefonnummer", "Anzahl der Mitarbeiter",
           "Erstellungsdatum", "Datum der letzten Aktivität", "Anzahl zugeordneter Kontakte", "Anzahl zugeordneter Deals",
           "Gesamtumsatz (gewonnene Deals)"]
    ncont = defaultdict(int)
    for c in V.hubspot_contactos:
        ncont[c["firma"]] += 1
    deals = defaultdict(list)
    for d in V.hubspot_deals:
        deals[d["firma"]].append(d)
    last = last_activity()
    rows = []
    for e in sorted(V.hubspot_empresas, key=lambda e: e["erstellt"]):
        land = {"DE": "Germany", "AT": "Austria", "CH": "Switzerland", "CZ": "Czech Republic", "IT": "Italy"}.get(e["land"], e["land"])
        won = sum((dec(d["betrag"]) for d in deals[e["hubspot_id"]] if d["stage"] == "Gewonnen"), dec(0))
        r = rng("hsco", e["hubspot_id"])
        tel = ""
        if e["kunde"]:
            from .base import cust_phone
            tel = cust_phone(e["kunde"]) if not e["duplikat_von"] else ""
        elif r.random() < 0.6:
            from .base import phone_for
            tel = phone_for(str(r.randint(70000, 89999)), e["land"], e["hubspot_id"])
        rows.append([e["hubspot_id"], e["name"], e["domain"], e["ort"], land, BRANCHE.get(e["branche"], ""),
                     LIFE.get(e["lifecycle"], e["lifecycle"]), owner_name(e["owner"]), e["sap_kundennummer"], tel,
                     str(r.choice([45, 80, 120, 180, 250, 420, 650, 900, 1400, 2300])) if r.random() < 0.7 else "",
                     ts(e["erstellt"], e["hubspot_id"]), last.get(e["hubspot_id"], ""),
                     str(ncont[e["hubspot_id"]]), str(len(deals[e["hubspot_id"]])), docs.num_en(won, 2).replace(",", "") if won else ""])
    return _csv(out("hubspot", f"hubspot-crm-exports-alle-unternehmen-{EXPORT_DAY}.csv"), hdr, rows)


def contacts():
    comp = IDX()["hs_comp"]
    hdr = ["Datensatz-ID", "Vorname", "Nachname", "E-Mail", "Telefonnummer", "Berufsbezeichnung", "Rolle (K&V)",
           "Zugeordnetes Unternehmen", "Zugeordnete Unternehmens-ID", "Kontaktinhaber", "Lebenszyklusphase",
           "Erstellungsdatum", "Letzte Kontaktaufnahme"]
    last = last_activity(by="contact")
    rows = []
    for c in sorted(V.hubspot_contactos, key=lambda c: (c["erstellt"], c["hubspot_id"])):
        e = comp.get(c["firma"], {})
        first, lastn = c["name"].split(" ", 1)
        r = rng("hsct", c["hubspot_id"])
        title = r.choice(ROLE_TITLE.get(c["rolle"], ["Einkauf"]))
        tel = ""
        if r.random() < 0.55 and e:
            from .base import phone_for
            base_tel = phone_for(str(r.randint(70000, 89999)), e.get("land", "DE"), c["firma"])
            tel = base_tel.rsplit("-", 1)[0] + f"-{r.randint(100, 899)}" if "-" in base_tel else base_tel
        rows.append([c["hubspot_id"], first, lastn, c["email"], tel, title, c["rolle"], e.get("name", ""), c["firma"],
                     owner_name(c["owner"]), LIFE.get(e.get("lifecycle", ""), "Lead"),
                     ts(c["erstellt"], c["hubspot_id"]), last.get(c["hubspot_id"], "")])
    return _csv(out("hubspot", f"hubspot-crm-exports-alle-kontakte-{EXPORT_DAY}.csv"), hdr, rows)


def deals_export():
    comp = IDX()["hs_comp"]
    hdr = ["Datensatz-ID", "Dealname", "Pipeline", "Deal-Phase", "Wahrscheinlichkeit (%)", "Betrag", "Währung",
           "Abschlussdatum", "Erstellungsdatum", "Dealinhaber", "Zugeordnetes Unternehmen", "Zugeordnete Unternehmens-ID",
           "Angebotsnummer (SAP)", "Grund für verlorenen Deal", "Quelle", "Zuletzt geändert"]
    rows = []
    for d in sorted(V.hubspot_deals, key=lambda d: (d["erstellt"], d["deal_id"])):
        e = comp.get(d["firma"], {})
        mod = d["abschluss"] if d["stage"] in ("Gewonnen", "Verloren") and d["abschluss"] else \
            min(END, pd(d["erstellt"]) + TD(days=7 + hnum("dm", d["deal_id"], mod=60))).isoformat()
        rows.append([d["deal_id"], d["name"], "Anfragen & Angebote", STAGE[d["stage"]], PROB[d["stage"]],
                     d["betrag"], "EUR", d["abschluss"], ts(d["erstellt"], d["deal_id"]), owner_name(d["owner"]),
                     e.get("name", ""), d["firma"], d["angebot"], d["verlustgrund"], d["quelle"],
                     ts(mod, "m" + d["deal_id"])])
    return _csv(out("hubspot", f"hubspot-crm-exports-alle-deals-{EXPORT_DAY}.csv"), hdr, rows)


# ---------------------------------------------------------------- activities (logged mails, calls, meetings, notes)
CALL_TXT = ["Rückruf wegen Liefertermin {teil}: Termin bestätigt.", "Telefonat zu Abruf {monat}: Mengen wie besprochen.",
            "Kurz telefoniert, Kunde fragt nach Kapazität für Q{q}. Melde mich mit Belegungsplan.",
            "Anruf Einkauf: Prognose für {monat} etwas niedriger, Firmabruf unverändert.",
            "Kunde bittet um Vorziehen einer Teillieferung {teil}. Mit Produktion abgestimmt, machbar.",
            "Telefonat: Zeichnungsänderung {teil} angekündigt, neue Revision kommt per Mail.",
            "Rückfrage Wareneingang beim Kunden zur Verpackung (KLT statt Karton). Geklärt.",
            "Erreicht, kein Bedarf aktuell. Wiedervorlage in 3 Monaten."]
MAIL_TXT = ["Abruf {monat} erhalten und an Disposition weitergeleitet.", "Liefertermine {monat} bestätigt.",
            "Rückfrage zu Verpackungsvorschrift beantwortet.", "Aktuelle Zertifikate (IATF/ISO) auf Anfrage geschickt.",
            "Prüfbericht zur letzten Lieferung nachgereicht.", "Ansprechpartner Einkauf hat gewechselt, Kontakt aktualisiert.",
            "Anfrage Musterteile weitergeleitet an Konstruktion.", "Info zu Betriebsurlaub und Lieferplanung verschickt."]
NOTE_TXT = ["Kundenbesuch vorbereitet, offene Punkte: Liefertreue, Prognosequalität.",
            "Kunde zufrieden mit Liefertreue im {monat}.", "Ansprechpartner bevorzugt Kontakt per Mail.",
            "Wettbewerber aus Osteuropa bietet laut Einkauf günstiger an, kein konkretes Angebot gesehen.",
            "Jahresgespräch im Q1 einplanen.", "Neue Teilenummern für {jahr} angekündigt, noch keine Zeichnungen."]
DEAL_STEPS = {"Anfrage eingegangen": ["Anfrage per Mail eingegangen, Zeichnung und Stückzahl angefragt."],
              "Machbarkeit/Kalkulation": ["Zeichnung an Konstruktion zur Machbarkeitsprüfung.",
                                          "Kalkulation läuft, Rückfrage zu Toleranzen an Kunden."],
              "Angebot versendet": ["Angebot {an} versendet."],
              "Verhandlung": ["Kunde verhandelt Preis, Staffel bei 1.000 Stk. angefragt."],
              "Gewonnen": ["Auftrag erhalten. Übergabe an Auftragsabwicklung."],
              "Verloren": ["Absage erhalten: {grund}."]}
TYPE = {"call": "Anruf", "mail": "E-Mail", "meeting": "Meeting", "note": "Notiz", "task": "Aufgabe"}


def _fill(t, r, d_):
    return t.format(teil=r.choice(["Sensorgehäuse", "Ventilgehäuse", "Welle", "Adapter", "Gehäuse", "Bolzen"]),
                    monat=docs_month(d_), q=(d_.month - 1) // 3 + 1, jahr=d_.year + (1 if d_.month > 9 else 0),
                    an="", grund="")


def docs_month(d_):
    from .base import MONTHS_DE
    y, m = (d_.year, d_.month + 1) if d_.month < 12 else (d_.year + 1, 1)
    return f"{MONTHS_DE[m - 1]} {y}"


def build_activities():
    """Deterministic activity log: deal steps plus regular account care for customers (≈1,500 rows)."""
    comp = IDX()["hs_comp"]
    contacts_by = defaultdict(list)
    for c in V.hubspot_contactos:
        contacts_by[c["firma"]].append(c)
    acts = []
    start = D(2025, 1, 1)
    for d in V.hubspot_deals:
        r = rng("act-deal", d["deal_id"])
        d0 = max(pd(d["erstellt"]), start)
        d1 = pd(d["abschluss"]) if d["abschluss"] else min(END, d0 + TD(days=30 + r.randint(0, 60)))
        if d1 < d0 or d1 > END:
            d1 = min(END, max(d0, d1))
        cs = contacts_by.get(d["firma"]) or [None]
        c = r.choice(cs)
        steps = [("mail", DEAL_STEPS["Anfrage eingegangen"][0], d0)]
        if d["stage"] != "Anfrage eingegangen":
            steps.append(("note", "Zeichnung an Konstruktion zur Machbarkeitsprüfung.", min(d1, d0 + TD(days=r.randint(1, 6)))))
        if d["angebot"]:
            o = IDX()["ofertas"].get(d["angebot"])
            if o:
                steps.append(("mail", f"Angebot {d['angebot']} versendet ({o['betreff']}).", pd(o["datum"])))
                steps.append(("call", f"Nachgefasst zu Angebot {d['angebot']}.", min(END, pd(o["datum"]) + TD(days=r.randint(6, 14)))))
        if d["stage"] == "Verhandlung":
            steps.append(("meeting", "Verhandlung Preise/Staffel mit Einkauf (Teams).", min(END, d1)))
        if d["stage"] == "Gewonnen":
            steps.append(("note", "Auftrag erhalten. Übergabe an Auftragsabwicklung.", d1))
        if d["stage"] == "Verloren":
            steps.append(("note", f"Absage: {d['verlustgrund'] or 'ohne Begründung'}.", d1))
        for i, (t, txt, when) in enumerate(steps):
            if when < start or when > END:
                continue
            acts.append(dict(typ=t, datum=when, text=txt, owner=d["owner"], firma=d["firma"],
                             kontakt=c["hubspot_id"] if c else "", deal=d["deal_id"], seed=f"{d['deal_id']}-{i}"))
    # account care for the customers (calls/mails/notes, more for the big ones)
    for e in V.hubspot_empresas:
        if e["lifecycle"] != "Kunde":
            continue
        code = e["kunde"]
        size = dec(cust(code)["umsatz_2025_netto"] or "0")
        n = 14 if size > 1_500_000 else 7 if size > 400_000 else 3 if size > 150_000 else 2
        r = rng("act-acc", e["hubspot_id"])
        cs = contacts_by.get(e["hubspot_id"]) or [None]
        days = (END - start).days
        for i in range(n):
            when = start + TD(days=r.randint(0, days))
            while when.weekday() > 4:
                when += TD(days=1)
            if when > END:
                continue
            t = r.choice(["call", "call", "mail", "mail", "note"])
            pool = {"call": CALL_TXT, "mail": MAIL_TXT, "note": NOTE_TXT}[t]
            c = r.choice(cs)
            acts.append(dict(typ=t, datum=when, text=_fill(r.choice(pool), r, when), owner=e["owner"],
                             firma=e["hubspot_id"], kontakt=c["hubspot_id"] if c else "", deal="", seed=f"{e['hubspot_id']}-a{i}"))
    # prospects: cold calls and fair follow-ups
    for e in V.hubspot_empresas:
        if e["lifecycle"] not in ("Lead", "Marketing Qualified Lead", "Opportunity"):
            continue
        r = rng("act-pro", e["hubspot_id"])
        for i in range(r.choice([0, 1, 1, 2, 3])):
            when = max(start, pd(e["erstellt"])) + TD(days=r.randint(0, 400))
            while when.weekday() > 4:
                when += TD(days=1)
            if when > END:
                continue
            t = r.choice(["call", "mail", "task"])
            txt = {"call": r.choice(["Kaltakquise: Einkauf erreicht, Interesse an Drehteilen Ø10–40. Unterlagen gesendet.",
                                     "Nicht erreicht, Nachricht hinterlassen.", "Gesprächstermin für nach der Messe vereinbart.",
                                     "Kein Bedarf, Lieferantenpanel voll."]),
                   "mail": r.choice(["Firmenpräsentation und Zertifikate gesendet.", "Follow-up nach Messekontakt.",
                                     "Lieferantenselbstauskunft ausgefüllt zurückgeschickt."]),
                   "task": r.choice(["Wiedervorlage: Anfrage nachfassen.", "Lieferantenselbstauskunft ausfüllen.",
                                     "Besuchstermin abstimmen."])}[t]
            acts.append(dict(typ=t, datum=when, text=txt, owner=e["owner"], firma=e["hubspot_id"], kontakt="",
                             deal="", seed=f"{e['hubspot_id']}-p{i}"))
    acts.sort(key=lambda a: (a["datum"], a["seed"]))
    for i, a in enumerate(acts):
        a["id"] = str(10 ** 10 + hnum("actid", a["seed"], mod=9 * 10 ** 10))
    return acts


_ACTS = None


def acts():
    global _ACTS
    if _ACTS is None:
        _ACTS = build_activities()
    return _ACTS


def last_activity(by="company"):
    res = {}
    for a in acts():
        k = a["firma"] if by == "company" else a["kontakt"]
        if k:
            res[k] = ts(a["datum"], a["seed"])
    return res


def activities():
    comp = IDX()["hs_comp"]
    cont = {c["hubspot_id"]: c for c in V.hubspot_contactos}
    deals = IDX()["deals"]
    hdr = ["Aktivitäts-ID", "Aktivitätstyp", "Aktivitätsdatum", "Betreff", "Inhalt", "Ergebnis (Anruf)",
           "Aktivität erstellt von", "Zugeordnetes Unternehmen", "Zugeordneter Kontakt", "Zugeordneter Deal"]
    rows = []
    for a in acts():
        c = cont.get(a["kontakt"])
        r = rng("actrow", a["seed"])
        subj = {"call": "Anruf", "mail": "E-Mail protokolliert", "meeting": "Teams-Besprechung", "note": "Notiz",
                "task": "Aufgabe"}[a["typ"]]
        if a["typ"] == "mail":
            t = a["text"].split(":")[0].rstrip(".")
            if len(t) > 60:
                t = t[:60].rsplit(" ", 1)[0]
            subj = r.choice(["AW: ", "WG: ", ""]) + t
        res = ""
        if a["typ"] == "call":
            res = "Nicht erreicht" if a["text"].startswith("Nicht erreicht") else "Verbunden"
        rows.append([a["id"], TYPE[a["typ"]], ts(a["datum"], a["seed"]), subj, a["text"], res, owner_name(a["owner"]),
                     comp.get(a["firma"], {}).get("name", ""), c["name"] if c else "",
                     deals[a["deal"]]["name"] if a["deal"] else ""])
    return _csv(out("hubspot", f"hubspot-crm-exports-aktivitaeten-{EXPORT_DAY}.csv"), hdr, rows)


def run():
    return {"companies": companies(), "contacts": contacts(), "deals": deals_export(), "activities": activities()}
