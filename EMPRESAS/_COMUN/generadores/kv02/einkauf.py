"""SharePoint/Einkauf: yearly supplier price agreements (raw material, outside processing, tools), the monthly alloy and
steel surcharge sheets with the customer MTZ rates, an overview workbook and the supplier evaluation 2025.

Prices come from pedidos_compra.csv (fixed process prices; raw-material base prices with the bandwidth the purchase orders
actually show), surcharges from mtz_tarifas.csv. Interface: mtz_attachment("2026-09") -> (filename, bytes, mime)."""
import datetime as dt
import math
import re
import statistics
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from functools import lru_cache

from reportlab.lib.units import mm

import docs
from . import base
from .base import (V, IDX, KV, out, rel, register, hnum, pd, dec, D, TD, person, supplier, kv_page, head_row, comun,
                   MONTHS_DE)
from .vtr_common import styles, para, tbl, pdf_bytes, sp
from .vertraege import sig_block

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
RAW = ["S001", "S002", "S003", "S004", "S005", "S006", "S007", "S008"]
PROC = ["S009", "S010", "S011", "S012", "S013", "S014"]
TOOLS = {"S021": (2025, 2026), "S024": (2026,), "S025": (2026,), "S045": (2026,)}
UNIT_TXT = {"kg": "€/kg", "Stk": "€/Stk", "Pos": "€/Pos"}


def de(x, d=2):
    return docs.num(x, d)


def dd(x):
    if isinstance(x, str):
        x = pd(x)
    return x.strftime("%d.%m.%Y")


def bd_back(d_):
    while not base.is_bd(d_):
        d_ -= TD(days=1)
    return d_


@lru_cache(None)
def po_lines():
    g = defaultdict(list)
    for p in V.pedidos_compra:
        g[(p["lieferant"], p["datum"][:4])].append(p)
    return g


def material_key(text):
    """'Blankstahl 11SMnPb30 Ø12 h9' -> ('Blankstahl 11SMnPb30 Ø… h9', '12')."""
    m = re.search(r"Ø(\d+)", text)
    if m:
        return text.replace(f"Ø{m.group(1)}", "Ø…"), m.group(1)
    m = re.search(r"40x(\d+)$", text)
    if m:
        return text[:m.start()] + "40x…", m.group(1)
    return text, ""


def raw_rows(code, year):
    groups = defaultdict(list)
    dims = defaultdict(set)
    for p in po_lines().get((code, str(year)), []):
        k, d_ = material_key(p["text"])
        groups[k].append(dec(p["preis"]))
        if d_:
            dims[k].add(int(d_))
    rows = []
    for k in sorted(groups):
        ps = groups[k]
        basis = Decimal(str(statistics.median(ps))).quantize(Decimal("0.01"), ROUND_HALF_UP)
        dev = max(abs(p / basis - 1) for p in ps) * 100
        band = Decimal(str(max(2.0, math.ceil(float(dev) * 2) / 2))).quantize(Decimal("0.1"))
        fixed = len(set(ps)) == 1
        rows.append({"material": k, "dims": sorted(dims[k]), "basis": ps[0] if fixed else basis, "band": None if fixed else band,
                     "n": len(ps)})
    return rows


def proc_rows(code, year):
    seen = {}
    for p in po_lines().get((code, str(year)), []):
        seen.setdefault((p["text"], p["einheit"]), set()).add(dec(p["preis"]))
    return [{"text": t, "unit": u, "price": sorted(v)[0], "n": len(v)} for (t, u), v in sorted(seen.items())]


# ---------------------------------------------------------------- price agreement PDF
def agreement(code, year):
    s = supplier(code)
    S = styles("LibSans", 8.8)
    tb = person("kv05")
    signed = bd_back(D(year - 1, 12, 8 + hnum("pvsig", code, year, mod=12)))
    grp = s["gruppe"]
    title = ("Konditionsvereinbarung" if code in TOOLS else "Preisvereinbarung") + f" {year}"
    skonto = s["skonto_2pct_14_tage"] == "true"
    pay = f"{s['zahlungsziel_tage']} Tage netto" + (", bei Zahlung innerhalb von 14 Tagen 2 % Skonto" if skonto else "")
    story = [head_row([s["name"], f"z. Hd. {s['sales_contact']}", s["street"], f"{s['plz']} {s['ort']}"] +
                      ([{"AT": "ÖSTERREICH", "IT": "ITALIEN", "CH": "SCHWEIZ"}.get(s["land"], "")] if s["land"] != "DE" else []),
                      [("Datum", dd(signed)), ("Ansprechpartner", tb["name"]), ("Telefon", tb["tel"]), ("E-Mail", tb["email"]),
                       ("Lieferanten-Nr.", s["sap_code"]), ("Unsere Kd.-Nr. bei Ihnen", s["kdnr"])], info_w=(30 * mm, 46 * mm)),
             sp(8), para(f"{title} – {s['name']}", S["h2"]),
             para(f"Gültig für Bestellungen vom 01.01.{year} bis 31.12.{year}", S["b"]), sp(2),
             para(f"Sehr geehrte Damen und Herren,\n\nwie in unseren Gesprächen im {('November' if hnum('m', code, year, mod=2) else 'Dezember')} "
                  f"{year - 1} vereinbart, bestätigen wir Ihnen die Konditionen für {year}. Sie gelten für alle Bestellungen der "
                  f"Kleinert & Vogt Präzisionsteile GmbH, Werk Reutlingen, sofern in der einzelnen Bestellung nichts Abweichendes "
                  f"vereinbart ist.", S["j"])]
    secs = []
    if grp == "rohmaterial":
        rows = raw_rows(code, year)
        fixed = all(r["band"] is None for r in rows)
        t = [["Pos.", "Werkstoff / Lieferform", "Abmessungen Ø mm", "Basispreis €/kg" if not fixed else "Preis €/kg",
              "Bandbreite" if not fixed else ""]]
        for i, r in enumerate(rows, 1):
            t.append([str(i), r["material"], ", ".join(map(str, r["dims"])) or "–", de(r["basis"], 4 if fixed else 2),
                      f"± {de(r['band'], 1)} %" if r["band"] is not None else "Festpreis"])
        secs.append(("1. Preise", [tbl(t, [12 * mm, 70 * mm, 40 * mm, 26 * mm, 22 * mm], S, right=(3,), fs=8)]))
        if fixed:
            secs.append(("2. Preisstellung", [para("Festpreise je kg für das Kalenderjahr, frei Haus Reutlingen (DAP, Incoterms® 2020), "
                                                   "einschließlich Zuschnitt auf Lagerlänge 3.000 mm und Verpackung.", S["j"])]))
        else:
            ztxt = ("Der Legierungszuschlag (LZ) wird nach der monatlichen Notierung des Lieferanten je kg gesondert "
                    "berechnet; für 1.4404 gilt ein Aufschlag auf den LZ von 1.4305." if code == "S003" else
                    "Der Schrott- bzw. Legierungszuschlag wird nach der monatlichen Notierung je kg gesondert ausgewiesen."
                    if code in ("S001", "S002") else "Zuschläge werden nicht berechnet; die Preise schließen Legierungs- und "
                    "Energiekosten ein.")
            secs.append(("2. Preisstellung und Zuschläge", [para(
                "Die Basispreise verstehen sich je kg frei Haus Reutlingen (DAP, Incoterms® 2020) für Stangen in Lagerlänge "
                "3.000 mm. Der Bestellpreis wird bei jeder Bestellung als Tagespreis innerhalb der angegebenen Bandbreite um den "
                "Basispreis festgelegt und in der Bestellung ausgewiesen; maßgeblich für die Rechnung ist der Bestellpreis. " + ztxt,
                S["j"])]))
        secs.append(("3. Qualität und Dokumentation", [para(
            "Jeder Lieferung ist ein Abnahmeprüfzeugnis 3.1 nach DIN EN 10204 mit Schmelzennummer beizufügen (Papier oder PDF an "
            "wareneingang@kv-praezision.de). Werkstoffe für Medizinprodukte (1.4305, 1.4404, Titan) zusätzlich mit RoHS-/REACH-"
            "Erklärung. Abweichungen von Abmessung oder Toleranz (h9 / h11) sind vor Versand anzuzeigen.", S["j"])]))
    elif grp == "prozesse":
        rows = proc_rows(code, year)
        t = [["Pos.", "Leistung", "Einheit", "Preis"]]
        for i, r in enumerate(rows, 1):
            t.append([str(i), r["text"], r["unit"], f"{de(r['price'], 4)} {UNIT_TXT.get(r['unit'], '€')}"])
        prev = proc_rows(code, year - 1) if year > 2025 else []
        note = ""
        if prev and prev[0]["price"] != rows[0]["price"]:
            note = f" Gegenüber {year - 1} ({de(prev[0]['price'], 4)}) ändert sich der Preis aufgrund gestiegener Energiekosten."
        elif prev:
            note = f" Die Preise bleiben gegenüber {year - 1} unverändert."
        secs.append(("1. Preise", [tbl(t, [12 * mm, 100 * mm, 22 * mm, 36 * mm], S, right=(3,), fs=8),
                                   para(("Mindermengenzuschlag je Charge unter 50 kg bzw. unter 500 Stück: pauschal 45,00 €."
                                         " ") + note, S["s"])]))
        secs.append(("2. Abwicklung", [para(
            "Abholung und Anlieferung durch den Lieferanten im Pendelverkehr (Di/Do). Durchlaufzeit 5–8 Arbeitstage ab Abholung. "
            "Mit jeder Rücklieferung ist ein Prüfprotokoll (Härte, Schichtdicke bzw. Maßprüfung) beizufügen. Abrechnung nach "
            "tatsächlich bearbeiteter und mit Lieferschein bestätigter Menge.", S["j"])]))
        secs.append(("3. Qualität", [para(
            "Der Lieferant hält seine Zertifizierung nach ISO 9001 (bei Passivierung ISO 13485) aufrecht und übermittelt neue "
            "Zertifikate unaufgefordert. Prozessänderungen sind vorab schriftlich anzuzeigen.", S["j"])]))
    else:
        n_po = len({p["bestellung"] for p in po_lines().get((code, str(year - 1)), [])})
        rab = {"S021": "34", "S024": "22", "S025": "18", "S045": "28"}[code]
        secs.append(("1. Konditionen", [tbl([
            ["Kondition", "Vereinbarung"],
            ["Rabatt", f"{rab} % auf die jeweils gültige Listenpreisliste des Lieferanten (Katalog {year})"],
            ["Sonderpreise", "Für Wendeschneidplatten und VHM-Fräser gelten die in der Bestellung genannten Nettopreise"],
            ["Lieferzeit", "Lagerware innerhalb von 24 Stunden, Sonderwerkzeuge nach Vereinbarung"],
            ["Konsignationslager", "Ausgabeautomat in Halle 2 (Wendeplatten, Bohrer), monatliche Abrechnung der Entnahmen"
             if code == "S021" else "–"],
            ["Bestellvolumen Vorjahr", f"{n_po} Bestellungen"]], [40 * mm, 130 * mm], S, fs=8)]))
    secs.append((f"{len(secs) + 1}. Zahlungs- und Rechnungsbedingungen", [para(
        f"Zahlung: {pay}, gerechnet ab Rechnungseingang. Rechnungen sind ausschließlich elektronisch (XRechnung, ZUGFeRD oder "
        f"PDF) an {base.INVOICE_INBOX} zu senden. Jede Rechnung muss unsere Bestellnummer und Ihre Lieferscheinnummer "
        f"enthalten; Rechnungen ohne Bestellnummer können nicht bearbeitet werden.", S["j"])]))
    secs.append((f"{len(secs) + 1}. Allgemeines", [para(
        "Im Übrigen gelten die Allgemeinen Einkaufsbedingungen der Kleinert & Vogt Präzisionsteile GmbH (Stand 01/2024). "
        "Wir bitten um Gegenzeichnung und Rücksendung eines Exemplars.", S["j"])]))
    for h_, items in secs:
        story += [para(h_, S["h"])] + items
    contact = (s["sales_contact"], "Vertrieb / Key Account")
    d = {"id": f"PV-{code}-{year}", "esign": False}
    story.append(sig_block(d, (KV["name"], "Reutlingen", signed, [(tb["name"], "Leiter Einkauf")]),
                           (s["name"], s["ort"].split("/")[0], signed + TD(days=3 + hnum("pvcs", code, mod=9)), [contact]), "de", S))
    on = kv_page(title_right=title)
    data, pages = pdf_bytes(story, on_page=on, title=f"{title} {s['short']}", author=tb["name"], margins=(20, 18, 50, 28))
    h = hnum("pvfn", code, year, mod=4)
    fn = [f"Preisvereinbarung {year} {s['short']}.pdf", f"PV_{year}_{base.translit(s['short']).replace(' ', '_')}_gegengezeichnet.pdf",
          f"{s['short']} Preise {year} (unterschrieben).pdf", f"Preisvereinbarung {s['short']} {year} final.pdf"][h]
    if code in TOOLS:
        fn = f"Konditionsvereinbarung {year} {s['short']}.pdf"
    return docs.fname(fn, 110), data, pages


# ---------------------------------------------------------------- alloy surcharge sheets
@lru_cache(None)
def mtz_months():
    return {r["monat"]: r for r in V.mtz_tarifas}


def mtz_customers():
    C = {c["partner"]: c for c in V.contratos if c["typ"] in ("Rahmenvertrag", "Framework agreement")}
    rows = []
    for c in sorted(V.clientes, key=lambda c: int(c["code"][1:])):
        if c["mtz_erlaubt"] != "true":
            continue
        k = C.get(c["code"])
        rows.append([c["sap_code"], c["name"], k["vertrag_nr"] if k else "Angebot/Bestellung",
                     (re.search(r"§\s*\d+", k["mtz_klausel"]).group(0) if k and "§" in k["mtz_klausel"] else "lt. Angebot"),
                     "Edelstahl + Stahl"])
    return rows


def mtz_sheet(monat):
    y, m = map(int, monat.split("-"))
    r = mtz_months()[monat]
    lz = dec(r["legierungszuschlag_14305_lieferant"])
    rows = [[f"Legierungs- und Schrottzuschläge {MONTHS_DE[m - 1]} {y}"], [],
            ["Position", "Quelle", "Wert", "Einheit", "Bemerkung"],
            ["LZ Edelstahl 1.4305", "Edelstahl Brehm GmbH (Notierung)", lz, "€/kg", ""],
            ["LZ Edelstahl 1.4404", "Edelstahl Brehm GmbH (Notierung)", lz + Decimal("0.62"), "€/kg", "LZ 1.4305 + 0,62"],
            ["Schrott-/Legierungszuschlag Stahl", "Stahlkontor Süd / Blankstahl Remstal", dec(r["stahlzuschlag_lieferant"]),
             "€/kg", "11SMnPb30, C45, 42CrMo4"],
            [], ["Weitergabe an Kunden (MTZ, nur wo vertraglich vereinbart)"],
            ["MTZ Edelstahl je kg Fertiggewicht", "(LZ 1.4305 − 1,20) × 1,35", dec(r["mtz_kunde_edelstahl"]), "€/kg", ""],
            ["MTZ Stahl je kg Fertiggewicht", "Stahlzuschlag × 1,30", dec(r["mtz_kunde_stahl"]), "€/kg", ""]]
    prev = comun.add_months(y, m, -1)
    pk = f"{prev[0]}-{prev[1]:02d}"
    if pk in mtz_months():
        pr = mtz_months()[pk]
        rows += [[], ["Vergleich Vormonat", MONTHS_DE[prev[1] - 1] + f" {prev[0]}",
                      dec(pr["legierungszuschlag_14305_lieferant"]), "€/kg", "LZ 1.4305"]]
    cust_rows = [["SAP-Nr.", "Kunde", "Vertrag", "Klausel", "MTZ für"]] + mtz_customers()
    sheets = [{"name": "Zuschläge", "rows": rows, "bold_rows": [0, 2, 7], "formats": {2: "#,##0.0000"}, "freeze": False},
              {"name": "Kunden mit MTZ", "rows": [[f"Kunden mit vertraglicher MTZ-Weitergabe (Stand {MONTHS_DE[m - 1]} {y})"], []] +
               cust_rows, "bold_rows": [0, 2], "freeze": "A4"}]
    when = dt.datetime(y, m, 1, 9, 5) + TD(days=2 + hnum("mtzd", monat, mod=3))
    data = docs.xlsx_bytes(sheets, creator=person("kv05")["name"], when=when, date_fmt="DD.MM.YYYY", num_fmt="#,##0.00")
    return f"Legierungszuschläge {MONTHS_DE[m - 1]} {y}.xlsx", data


@lru_cache(None)
def mtz_attachment(monat):
    fn, data = mtz_sheet(monat)
    return fn, data, XLSX


def mtz_overview():
    rows = [["Legierungs-/Schrottzuschläge Vormaterial und MTZ-Sätze Kunden 2025–2026"], [],
            ["Monat", "LZ 1.4305 €/kg", "LZ 1.4404 €/kg", "Stahlzuschlag €/kg", "MTZ Kunde Edelstahl €/kg", "MTZ Kunde Stahl €/kg"]]
    for r in V.mtz_tarifas:
        lz = dec(r["legierungszuschlag_14305_lieferant"])
        rows.append([r["monat"], lz, lz + Decimal("0.62"), dec(r["stahlzuschlag_lieferant"]), dec(r["mtz_kunde_edelstahl"]),
                     dec(r["mtz_kunde_stahl"])])
    sheets = [{"name": "Übersicht", "rows": rows, "bold_rows": [0, 2], "freeze": "A4", "formats": {4: "#,##0.0000", 5: "#,##0.0000"}},
              {"name": "Formeln", "rows": [["Berechnung MTZ (Weitergabe an Kunden)"], [],
                                           ["Edelstahl", "MTZ = (LZ 1.4305 im Liefermonat − 1,20 €/kg) × 1,35; nie negativ"],
                                           ["Stahl", "MTZ = Schrott-/Legierungszuschlag Stahllieferant im Liefermonat × 1,30"],
                                           ["Mengenbasis", "Stückgewicht lt. Artikelstamm × gelieferte Menge (Fertiggewicht)"],
                                           ["Anwendung", "Nur Kunden mit vertraglicher MTZ-Klausel (siehe Blatt „Kunden mit MTZ“ der Monatsdateien)"]],
               "bold_rows": [0], "freeze": False}]
    data = docs.xlsx_bytes(sheets, creator=person("kv05")["name"], when=dt.datetime(2026, 11, 4, 8, 40), date_fmt="DD.MM.YYYY")
    return "Legierungszuschläge und MTZ 2025-2026 (Übersicht).xlsx", data


# ---------------------------------------------------------------- supplier evaluation 2025
def evaluation():
    X = IDX()
    po = defaultdict(set)
    pos = defaultdict(list)
    for p in V.pedidos_compra:
        if p["datum"][:4] == "2025":
            po[p["lieferant"]].add(p["bestellung"])
            pos[p["lieferant"]].append(p)
    gr = defaultdict(set)
    for g in V.recepciones:
        if g["datum"][:4] == "2025":
            gr[g["lieferant"]].add(g["wareneingang"])
    inv = defaultdict(int)
    dev = defaultdict(int)
    for f in V.facturas_compra:
        if f["datum"][:4] == "2025":
            inv[f["lieferant"]] += 1
            if f["abweichung"]:
                dev[f["lieferant"]] += 1
    cert = {}
    stichtag = "2026-01-23"
    for c in sorted(V.certificados, key=lambda c: c["gueltig_bis"]):
        if not c["inhaber"].startswith("S") or c["gueltig_ab"] > stichtag:
            continue
        cur = cert.get(c["inhaber"])
        if cur is None or cur["gueltig_bis"] < stichtag:
            cert[c["inhaber"]] = c
    rows = [["Lieferantenbewertung 2025 · Einkauf · Stand 23.01.2026"], [],
            ["SAP-Nr.", "Lieferant", "Gruppe", "Bestellungen", "Positionen", "Wareneingänge", "Teillief. %",
             "Mengenabw. Pos.", "Rechnungen", "Rechn. mit Abweichung", "Zertifikat", "gültig bis", "Punkte Logistik",
             "Punkte Rechnung", "Gesamt", "Klasse"]]
    GR = {"rohmaterial": "Rohmaterial", "prozesse": "Fremdbearbeitung", "werkzeuge": "Werkzeuge/Betriebsstoffe",
          "instandhaltung": "Instandhaltung"}
    for code in sorted(po, key=lambda c: (list(GR).index(X["prov"][c]["gruppe"]) if X["prov"][c]["gruppe"] in GR else 9, c)):
        s = X["prov"][code]
        if s["gruppe"] not in GR:
            continue
        npos = len(pos[code])
        short = sum(1 for p in pos[code] if dec(p["erhalten"]) < dec(p["menge"]))
        partial = max(0, len(gr[code]) - len(po[code]))
        pp = Decimal(partial * 100) / max(1, len(po[code]))
        logi = max(0, 40 - int(pp) // 2 - short * 4)
        rech = max(0, 30 - dev[code] * 6)
        c = cert.get(code)
        qual = 30 if c and c["gueltig_bis"] >= "2026-01-23" else (15 if c else 20)
        tot = logi + rech + qual
        rows.append([s["sap_code"], s["name"], GR[s["gruppe"]], len(po[code]), npos, len(gr[code]),
                     pp.quantize(Decimal("0.1")), short, inv[code], dev[code], c["norm"] if c else "–",
                     pd(c["gueltig_bis"]) if c else "", logi, rech, tot, "A" if tot >= 85 else ("B" if tot >= 70 else "C")])
    crit = [["Bewertungskriterien"], [],
            ["Kriterium", "Max. Punkte", "Berechnung"],
            ["Logistik", 40, "40 − Teillieferquote/2 − 4 je Position mit Mindermenge"],
            ["Rechnungsqualität", 30, "30 − 6 je Rechnung mit Abweichung zu Bestellung/Wareneingang"],
            ["Qualität/Zertifikat", 30, "30 bei gültigem Zertifikat am Stichtag, 15 wenn abgelaufen, 20 wenn keines hinterlegt"],
            [], ["Klasse A ≥ 85 Punkte · B ≥ 70 · C < 70 (Lieferantengespräch erforderlich)"]]
    sheets = [{"name": "Bewertung 2025", "rows": rows, "bold_rows": [0, 2], "freeze": "C4", "autofilter": True,
               "formats": {6: "0.0"}},
              {"name": "Kriterien", "rows": crit, "bold_rows": [0, 2], "freeze": False}]
    return "Lieferantenbewertung 2025.xlsx", docs.xlsx_bytes(sheets, creator=person("kv05")["name"],
                                                             when=dt.datetime(2026, 1, 23, 14, 10), date_fmt="DD.MM.YYYY")


# ---------------------------------------------------------------- run
def run():
    n = pages = 0
    jobs = [(c, y) for c in RAW + PROC for y in (2025, 2026)] + [(c, y) for c, ys in TOOLS.items() for y in ys]
    if base.SAMPLE:
        jobs = [("S003", 2026), ("S013", 2026), ("S021", 2026)]
    for code, year in jobs:
        if not po_lines().get((code, str(year))):
            continue
        fn, data, pg = agreement(code, year)
        p = out("einkauf", "Preisvereinbarungen", str(year), fn)
        docs.write_bytes(p, data)
        register("einkauf", dokument="Preisvereinbarung" if code not in TOOLS else "Konditionsvereinbarung",
                 lieferant=code, jahr=year, monat="", seiten=pg, ruta=rel(p))
        n += 1
        pages += pg
    months = [r["monat"] for r in V.mtz_tarifas if base.in_docs(r["monat"] + "-01")]
    if base.SAMPLE:
        months = months[-1:]
    for mo in months:
        fn, data, _ = mtz_attachment(mo)
        p = out("einkauf", "Legierungszuschläge", mo[:4], fn)
        docs.write_bytes(p, data)
        register("einkauf", dokument="Legierungszuschläge", lieferant="S003|S001|S002", jahr=int(mo[:4]), monat=mo, seiten="",
                 ruta=rel(p))
        n += 1
    for fn, data in ([mtz_overview()] if not base.SAMPLE else []) + [evaluation()]:
        p = out("einkauf", "Legierungszuschläge" if "MTZ" in fn else "Lieferantenbewertung", fn)
        docs.write_bytes(p, data)
        register("einkauf", dokument=fn.rsplit(".", 1)[0], lieferant="", jahr="", monat="", seiten="", ruta=rel(p))
        n += 1
    return {"dateien": n, "seiten_pdf": pages}
