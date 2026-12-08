"""Personio exports (HR, sensitive): employee list, absences and compensation history, as Personio's report
export writes them (XLSX for the employee and salary reports, CSV ';' for absences), German column names."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal

from .base import V, IDX, out, docs, pd, D, TD, END, translit, person, dec, hnum, rng, KV

EXPORT = dt.datetime(2026, 12, 7, 8, 41)
EXPORT_TAG = "2026-12-07"
TEAMLEAD = {}


def email_of(e):
    if e["org_id"]:
        return person(e["org_id"])["email"]
    first, last = e["name"].split(" ", 1)
    return f"{translit(first).lower()}.{translit(last).lower().replace(' ', '-')}@{KV['domain']}"


def gender(e):
    return {"m": "männlich", "w": "weiblich", "d": "divers"}.get(e["geschlecht"], "")


def position(e):
    p = e["position"]
    if p.endswith("/in"):
        return p[:-3] + ("in" if e["geschlecht"] == "w" else "")
    return p


def status(e, day=END):
    if e["austritt"] and e["austritt"] < day.isoformat():
        return "Ausgeschieden"
    if e["eintritt"] > day.isoformat():
        return "Onboarding"
    return "Aktiv"


def employees():
    emp = IDX()["emp"]
    hdr = ["ID", "Vorname", "Nachname", "E-Mail", "Geschlecht", "Geburtsdatum", "Status", "Position", "Abteilung", "Team",
           "Vorgesetzte:r", "Eintrittsdatum", "Austrittsdatum", "Austrittsgrund", "Nachfolge für", "Beschäftigungsart",
           "Wochenstunden", "Schichtmodell", "Entgeltgruppe (ERA Metall BW)", "Kostenstelle", "Standort",
           "Urlaubsanspruch (Tage)"]
    rows = []
    for e in sorted(V.empleados, key=lambda e: int(e["personalnummer"])):
        first, last = e["name"].split(" ", 1)
        boss = emp.get(e["vorgesetzter"])
        succ = emp.get(e["ersetzt"]) if e["ersetzt"] else None
        rows.append([int(e["personalnummer"]), first, last, email_of(e), gender(e), pd(e["geburtsdatum"]), status(e),
                     position(e), e["abteilung"], e["team"], boss["name"] if boss else "", pd(e["eintritt"]),
                     pd(e["austritt"]) if e["austritt"] else None, e["austrittsgrund"],
                     succ["name"] if succ else "", e["vertragsart"].capitalize(), Decimal(e["wochenstunden"]),
                     e["schicht"], e["entgeltgruppe"], e["kostenstelle"], e["standort"],
                     30 if e["vertragsart"] != "Ausbildungsvertrag" else 30])
    sheets = [{"name": "Mitarbeiter", "rows": [hdr] + rows, "autofilter": True,
               "formats": {16: "0.0"}}]
    docs.xlsx(out("personio", f"Personio_Mitarbeiterliste_{EXPORT_TAG}.xlsx"), sheets, creator="Anja Fischer",
              when=EXPORT, date_fmt="DD.MM.YYYY")
    return len(rows)


def compensation():
    emp = IDX()["emp"]
    hdr = ["ID", "Vorname", "Nachname", "Abteilung", "Position", "Entgeltgruppe", "Gültig ab", "Gültig bis",
           "Grundgehalt monatlich (brutto)", "Währung", "Jahresgehalt (13,3 Gehälter, Prognose)", "Grund der Änderung"]
    by = defaultdict(list)
    for g in V.gehaelter:
        by[g["personalnummer"]].append(g)
    rows = []
    for pnr in sorted(by, key=int):
        e = emp[pnr]
        first, last = e["name"].split(" ", 1)
        gl = sorted(by[pnr], key=lambda g: g["gueltig_ab"])
        for i, g in enumerate(gl):
            to = pd(gl[i + 1]["gueltig_ab"]) - TD(days=1) if i + 1 < len(gl) else (pd(e["austritt"]) if e["austritt"] else None)
            m = dec(g["monatsgehalt_brutto"])
            rows.append([int(pnr), first, last, e["abteilung"], position(e), e["entgeltgruppe"], pd(g["gueltig_ab"]), to,
                         m, "EUR", (m * Decimal("13.3")).quantize(Decimal("0.01")), g["grund"]])
    sheets = [{"name": "Vergütungshistorie", "rows": [hdr] + rows, "autofilter": True,
               "formats": {8: "#,##0.00", 10: "#,##0.00"}}]
    docs.xlsx(out("personio", f"Personio_Verguetungshistorie_{EXPORT_TAG}.xlsx"), sheets, creator="Anja Fischer",
              when=EXPORT, date_fmt="DD.MM.YYYY")
    return len(rows)


ABS_TYPE = {"Urlaub": "Urlaub", "Krankheit": "Krankheit (mit AU)", "Fortbildung": "Weiterbildung",
            "Kind krank": "Kind krank (§ 45 SGB V)", "Elternzeit": "Elternzeit"}


def absences():
    emp = IDX()["emp"]
    hdr = ["Abwesenheits-ID", "Mitarbeiter-ID", "Vorname", "Nachname", "Abteilung", "Abwesenheitstyp", "Startdatum",
           "Enddatum", "Halber Tag Start", "Halber Tag Ende", "Tage", "Status", "Genehmigt von", "Kommentar"]
    rows = []
    for i, a in enumerate(sorted(V.abwesenheiten, key=lambda a: (a["von"], int(a["personalnummer"]), a["art"])), 1):
        e = emp[a["personalnummer"]]
        first, last = e["name"].split(" ", 1)
        boss = emp.get(e["vorgesetzter"])
        st = "genehmigt"
        if a["art"] == "Krankheit":
            appr = ""
        else:
            appr = boss["name"] if boss else "Anja Fischer"
        if a["von"] > END.isoformat():
            st = "beantragt"
        days = a["arbeitstage"].replace(".", ",")
        rows.append([str(4100000 + 7 * i + hnum("abs", i, mod=7)), a["personalnummer"],
                     first, last, e["abteilung"], ABS_TYPE.get(a["art"], a["art"]), pd(a["von"]).strftime("%d.%m.%Y"),
                     pd(a["bis"]).strftime("%d.%m.%Y"), "nein", "nein", days, st, appr, a["bemerkung"]])
    path = out("personio", f"Personio_Abwesenheiten_2025-01-01_bis_2026-11-30.csv")
    docs.write_text(path, docs.csv_text([hdr] + rows, sep=";"), encoding="utf-8-sig")
    return len(rows)


def run():
    return {"employees": employees(), "compensation": compensation(), "absences": absences()}
