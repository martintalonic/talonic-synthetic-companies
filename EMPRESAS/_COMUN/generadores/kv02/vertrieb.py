"""SharePoint/Vertrieb: quotes (SAP print, PDF) with their internal cost calculations (Excel), and the customers'
monthly call-off schedules (Lieferabrufe, Excel, one layout per customer).

Interfaces (bytes identical to the archived files):
    angebot_attachment(angebot)       -> (filename, bytes, mime)
    kalkulation_attachment(angebot)   -> (filename, bytes, mime)
    abruf_attachment(kunde, abruf)    -> (filename, bytes, mime)
"""
import datetime as dt
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from functools import lru_cache

import docs
from docs import mm, P, table, Spacer, KeepTogether

from .base import (V, IDX, out, rel, register, KV, D, TD, pd, dd, de, eur, qty, rng, hnum, person, cust, kv_page,
                   head_row, cust_addr_lines, in_docs, STREETS, phone_for, MONTHS_DE, MONTHS_EN, comun, translit, Q2, Q4)
from . import base
from .qm_common import save

PDF = "application/pdf"
XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

PLZ = {"Stuttgart": "70565", "Esslingen am Neckar": "73730", "Böblingen": "71034", "Sindelfingen": "71063",
       "Ludwigsburg": "71636", "Heilbronn": "74078", "Ulm": "89079", "Nürtingen": "72622", "Göppingen": "73037",
       "Schwäbisch Gmünd": "73527", "Aalen": "73431", "Ingolstadt": "85053", "Regensburg": "93055", "Reutlingen": "72770",
       "Tübingen": "72072", "Metzingen": "72555", "Balingen": "72336", "Albstadt": "72458", "Rottweil": "78628",
       "Villingen-Schwenningen": "78056", "Karlsruhe": "76185", "Freiburg im Breisgau": "79108", "Pforzheim": "75179",
       "Offenburg": "77656", "Heidenheim an der Brenz": "89522", "Tuttlingen": "78532", "Spaichingen": "78549",
       "Rietheim-Weilheim": "78604", "Wurmlingen": "78573", "Mühlheim an der Donau": "78570", "Trossingen": "78647"}


def q2(x):
    return Decimal(str(x)).quantize(Q2, ROUND_HALF_UP)


# ---------------------------------------------------------------- quotes
def _firma(hs_id):
    """Recipient of a quote: SAP master data for customers, HubSpot company otherwise."""
    h = IDX()["hs_comp"][hs_id]
    if h["kunde"]:
        c = cust(h["kunde"])
        return dict(name=c["name"], lines=cust_addr_lines(h["kunde"]), code=h["kunde"], sap=c["sap_code"],
                    terms=c["zahlungsbedingung"])
    r = rng("firma", hs_id)
    name = h["name"]
    if not any(x in name for x in ("GmbH", " AG", " KG", "e.K.", "SE")):
        name += " GmbH"
    plz = PLZ.get(h["ort"], f"7{r.randint(1000, 9999)}")
    return dict(name=name, lines=[name, f"{r.choice(STREETS)} {r.randint(1, 120)}", f"{plz} {h['ort']}"], code="",
                sap="", terms="30 Tage netto, 14 Tage 2 % Skonto")


def _contact(hs_id):
    cs = [c for c in IDX()["hs_cont_by_comp"].get(hs_id, []) if c["rolle"] in ("Einkauf", "Strategischer Einkauf",
                                                                                 "Entwicklung/Konstruktion")]
    return cs[0] if cs else None


FAM = [("Sensor", "SG"), ("Gehäuse", "SG"), ("hülse", "MT"), ("Instrument", "MT"), ("Trokar", "MT"), ("Kanül", "MT"),
       ("Ventil", "VG"), ("Steuerkolben", "VG"), ("Welle", "WB"), ("Bolzen", "WB"), ("Achse", "WB"), ("Stift", "WB"),
       ("Fitting", "MS"), ("Verschraubung", "MS")]
MAT = {"SG": ["EN AW-6082 T6", "1.4305"], "VG": ["11SMnPb30", "11SMnPb30"], "WB": ["42CrMo4+QT", "C45+C"],
       "MT": ["1.4305", "1.4404"], "MS": ["CuZn39Pb3", "CuZn39Pb3"]}
PRICE = {"SG": (4, 12), "VG": (8, 26), "WB": (2.5, 9), "MT": (14, 55), "MS": (2, 6)}
KGP = {"EN AW-6082 T6": 4.1, "1.4305": 3.4, "1.4404": 3.9, "11SMnPb30": 1.42, "42CrMo4+QT": 1.55, "C45+C": 1.40,
       "CuZn39Pb3": 6.9}


def _fam(desc):
    for k, f in FAM:
        if k in desc:
            return f
    return "SG"


@lru_cache(None)
def _quote(an):
    """Positions of a quote, deterministic and adding up exactly to `betrag`."""
    o = IDX()["ofertas"][an]
    r = rng("an", an)
    desc = o["betreff"].split(" – ", 1)[-1]
    muster = desc.startswith("Musterteil")
    part = desc.replace("Musterteil ", "")
    fam = _fam(part)
    mat = r.choice(MAT[fam])
    total = Decimal(o["betrag"])
    drawing = f"{hnum('zn', an, mod=900000) + 100000}-{r.randint(10, 99)}"
    idx = r.choice("ABCD")
    lo, hi = PRICE[fam]
    series_p = q2(r.uniform(lo, hi))
    pos = []
    if muster:
        n = r.choice([5, 10, 20, 25, 50]) if total > 600 else 5
        up = q2(total * Decimal("0.7") / n)
        pos.append(dict(t=f"Musterteile {part}", sub=f"Zeichnung {drawing} Index {idx}, Werkstoff {mat}", m=n, e="Stk", p=up))
        pos.append(dict(t="Erstmusterprüfbericht nach VDA Band 2, Vorlagestufe 2, inkl. Maßprotokoll", sub="", m=1,
                        e="psch", p=total - up * n))
        lot = n
        annual = int(round(r.uniform(3000, 40000), -2))
    else:
        p = series_p
        annual = int((total * Decimal("0.93") / p) // 100 * 100)
        while annual < 500:
            p = q2(p / 2)
            annual = int((total * Decimal("0.93") / p) // 100 * 100)
        rest = total - p * annual
        empb = q2(min(rest * Decimal("0.3"), Decimal("1450")))
        pos.append(dict(t=f"{part} – Serienpreis", sub=f"Zeichnung {drawing} Index {idx}, Werkstoff {mat}; "
                        f"Jahresbedarf lt. Anfrage {qty(annual)} Stk, Abrufe ≥ 1.000 Stk", m=annual, e="Stk", p=p))
        pos.append(dict(t="Einmalkosten Programmierung, Vorrichtung und Prüfmittel", sub="einmalig, nicht in den Stückpreis eingerechnet",
                        m=1, e="psch", p=rest - empb))
        pos.append(dict(t="Erstmuster inkl. Erstmusterprüfbericht VDA Band 2", sub="", m=1, e="psch", p=empb))
        lot = 1000
        series_p = p
    return dict(o=o, part=part, fam=fam, mat=mat, muster=muster, pos=pos, drawing=drawing, idx=idx, lot=lot,
                annual=annual, series_p=series_p)


def _angebot_pdf(an):
    q = _quote(an)
    o = q["o"]
    f = _firma(o["firma"])
    ct = _contact(o["firma"])
    me = person(o["erstellt_von"])
    d0 = pd(o["datum"])
    S = docs.styles(8.6)
    attn = f"z. Hd. {ct['name']}" if ct else None
    lines = list(f["lines"])
    if attn:
        lines.insert(1, attn)
    info = [("Angebots-Nr.", an), ("Datum", dd(d0)), ("Kunden-Nr.", f["sap"] or "–"),
            ("Ihre Anfrage", f"vom {dd(d0 - TD(days=6 + hnum('anf', an, mod=12)))}"), ("Ansprechpartner", me["name"]),
            ("Telefon", me["tel"]), ("E-Mail", me["email"])]
    st = [head_row(lines, info, info_w=(26 * mm, 50 * mm)), Spacer(1, 8 * mm), P(f"Angebot {an}", "h2", S),
          P(f"Sehr geehrte{'r Herr' if ct and ct['name'].split()[0] in comun.DE_FIRST_M else ' Frau' if ct else ' Damen und Herren'}"
            f"{' ' + ct['name'].split()[-1] if ct else ''},", "n", S),
          P(f"vielen Dank für Ihre Anfrage. Gerne bieten wir Ihnen wie folgt an ({q['part']}):", "j", S), Spacer(1, 2 * mm)]
    rows = [["Pos.", "Bezeichnung", "Menge", "ME", "Einzelpreis €", "Gesamt €"]]
    tot = Decimal(0)
    for i, p_ in enumerate(q["pos"], 1):
        g = q2(p_["p"] * p_["m"])
        tot += g
        rows.append([str(i * 10), f"{p_['t']}\n{p_['sub']}".strip(), qty(p_["m"]), p_["e"], de(p_["p"], 2), de(g)])
    rows.append(["", "Summe netto", "", "", "", de(tot)])
    st.append(table(rows, [12 * mm, 92 * mm, 18 * mm, 12 * mm, 22 * mm, 24 * mm], right=(2, 4, 5), font_size=8,
                    bold_rows=(-1,)))
    sp = q["series_p"]
    st += [Spacer(1, 3 * mm), P("Staffelpreise Serie je Abrufmenge (netto, je Stück)" + (" – Richtpreise, unverbindlich" if q["muster"] else ""), "b", S),
           table([["Abrufmenge", "bis 499 Stk", "500 – 999 Stk", "ab 1.000 Stk"],
                  ["Preis €", de(sp * Decimal("1.12"), 2), de(sp * Decimal("1.06"), 2), de(sp, 2)]],
                 [40 * mm, 45 * mm, 45 * mm, 45 * mm], right=(1, 2, 3), font_size=8), Spacer(1, 3 * mm)]
    cond = [("Lieferzeit", "Erstmuster 6–8 Wochen nach Bestellung und Zeichnungsfreigabe; Serie 4 Wochen nach Abruf"),
            ("Lieferbedingung", "FCA Reutlingen (Incoterms® 2020), Verpackung in Einweg-Kartonage bzw. Kunden-KLT"),
            ("Zahlungsbedingung", f["terms"]),
            ("Materialpreisbasis", f"Werkstoff {q['mat']}, Basis Legierungs- bzw. Schrottzuschlag {mon_de(d0)}. "
                                   "Bei Änderung des Zuschlags behalten wir uns eine Weiterberechnung als "
                                   "Materialteuerungszuschlag (MTZ) vor, sofern nicht anders vereinbart."),
            ("Gültigkeit", f"bis {dd(o['gueltig_bis'])}"),
            ("Preise", "netto zzgl. gesetzlicher Umsatzsteuer")]
    st.append(table([[a, b] for a, b in cond], [36 * mm, 144 * mm], header=False, grid=False, font_size=8))
    st += [Spacer(1, 3 * mm),
           P("Es gelten unsere Allgemeinen Verkaufs- und Lieferbedingungen (Stand 01/2024), die wir Ihnen auf Wunsch gerne "
             "zusenden. Grundlage des Angebots sind die uns übermittelten Unterlagen; Toleranzen und Oberflächen gemäß "
             "Zeichnung. Werkzeugkosten gehen nicht in das Eigentum des Bestellers über.", "j", S),
           P("Wir würden uns über Ihren Auftrag freuen und stehen für Rückfragen gerne zur Verfügung.", "j", S),
           Spacer(1, 3 * mm), P(f"Mit freundlichen Grüßen\n{KV['name']}\n\ni. A. {me['name']}\n{me['title']}", "n", S),
           Spacer(1, 2 * mm), P("Dieses Angebot wurde maschinell erstellt und ist ohne Unterschrift gültig.", "xs", S)]
    return docs.pdf_bytes(st, title=f"Angebot {an}", author=me["name"], creator="SAP Business One",
                          on_page=kv_page(f"Angebot {an}"), margins=(20, 18, 50, 24), page_numbers="Seite {p} von {n}")


def mon_de(d_):
    return f"{MONTHS_DE[d_.month - 1]} {d_.year}"


@lru_cache(None)
def angebot_attachment(an):
    o = IDX()["ofertas"][an]
    h = IDX()["hs_comp"][o["firma"]]
    short = h["name"].split()[0]
    v = hnum("anfn", an, mod=3)
    fn = [f"Angebot {an}.pdf", f"{an}_{short}.pdf", f"Angebot_{an}_{translit(short)}.pdf"][v]
    return fn, _angebot_pdf(an), PDF


RATES = {"SG": ("Drehautomat Index G220", 118), "VG": ("Dreh-Fräszentrum DMG NLX 2500", 132),
         "WB": ("Langdreher Citizen L32", 96), "MT": ("Langdreher Citizen L20 (Medizin)", 104),
         "MS": ("Mehrspindler Index MS22", 88)}
OUTS = {"SG": ("Eloxieren natur (Fremdvergabe)", Decimal("0.11")), "VG": ("Gleitschleifen / Entgraten", Decimal("0.18")),
        "WB": ("Vergüten + Rundschleifen (Fremdvergabe)", Decimal("0.64")), "MT": ("Passivieren + Laserbeschriftung", Decimal("0.25")),
        "MS": ("—", Decimal("0"))}


@lru_cache(None)
def kalkulation_attachment(an):
    q = _quote(an)
    o = q["o"]
    r = rng("kalk", an)
    calc = person(o["kalkuliert_von"])
    vk = q["pos"][0]["p"] if q["muster"] else q["series_p"]
    lot = q["lot"]
    gew, vvg = Decimal("0.08"), Decimal("0.11")
    hk = (vk / ((1 + gew) * (1 + vvg))).quantize(Q4)
    machine, rate = RATES[q["fam"]]
    kgp = Decimal(str(KGP.get(q["mat"], 2.0)))
    rohg = Decimal(str(round(r.uniform(.04, .35), 3)))
    yld = Decimal("0.6")
    mat = (rohg / yld * kgp).quantize(Q4)
    setup_h = Decimal(str(r.choice([2.5, 3, 4, 5, 6])))
    setup = (setup_h * rate / lot).quantize(Q4)
    out_txt, out_c = OUTS[q["fam"]]
    if q["fam"] == "SG" and not q["mat"].startswith("EN AW"):
        out_txt, out_c = "—", Decimal("0")
    test = (hk * Decimal("0.04")).quantize(Q4)
    pack = Decimal("0.03") if vk < 20 else Decimal("0.12")
    others = mat + setup + out_c + test + pack
    if others > hk * Decimal("0.7"):
        f = hk * Decimal("0.7") / others
        mat, setup, out_c, test = [(x * f).quantize(Q4) for x in (mat, setup, out_c, test)]
        rohg = (mat * yld / kgp).quantize(Decimal("0.001"))
        others = mat + setup + out_c + test + pack
    fert = hk - others
    cyc = (fert * 60 / rate).quantize(Decimal("0.01"))
    when = pd(o["datum"]) - TD(days=1 + hnum("kd", an, mod=3))
    title = [["Kalkulation " + an, "", "", ""], ["INTERN – nur Konstruktion/Kalkulation und Geschäftsführung", "", "", ""], []]
    head = [["Kunde / Anfrage", o["betreff"], "", ""], ["Teil", q["part"], "Zeichnung", f"{q['drawing']} Index {q['idx']}"],
            ["Werkstoff", q["mat"], "Losgröße", lot], ["Jahresbedarf", q["annual"], "Kalkuliert von", calc["name"]],
            ["Datum", when, "Maschine", machine], []]
    rows = [["Kostenart", "Basis", "Menge", "€ / Stk"],
            ["Rohmaterial", f"{de(kgp, 2)} €/kg, Ausbringung {de(yld * 100, 0)} %", f"{de(rohg, 3)} kg Fertiggewicht", mat],
            ["Rüsten", f"{de(setup_h, 1)} h × {rate} €/h", f"Los {qty(lot)} Stk", setup],
            ["Fertigung", f"{machine}, {rate} €/h", f"{de(cyc, 2)} min Taktzeit", fert.quantize(Q4)],
            ["Fremdbearbeitung", out_txt, "", out_c],
            ["Prüfen / Reinigen", "4 % auf HK", "", test],
            ["Verpackung", "Karton / KLT", "", pack],
            ["Herstellkosten (HK)", "", "", hk],
            ["Verwaltung / Vertrieb", "11 % auf HK", "", (hk * vvg).quantize(Q4)],
            ["Selbstkosten", "", "", (hk * (1 + vvg)).quantize(Q4)],
            ["Gewinnzuschlag", "8 %", "", (vk - hk * (1 + vvg)).quantize(Q4)],
            ["Verkaufspreis (Angebot)", "", "", vk.quantize(Q4)]]
    stz = [["Maschine / Kostenstelle", "Stundensatz €/h", "gültig ab"]] + \
          [[m, rr, D(2026, 1, 1)] for m, rr in RATES.values()] + [["Handarbeitsplatz Prüfen/Entgraten", 58, D(2026, 1, 1)]]
    sheets = [{"name": "Kalkulation", "rows": title + head + rows,
               "bold_rows": [0, 1, len(title) + len(head), len(title) + len(head) + 7, len(title) + len(head) + 11],
               "formats": {3: "#,##0.0000"}, "freeze": False},
              {"name": "Stundensätze", "rows": stz}]
    data = docs.xlsx_bytes(sheets, creator=calc["name"], when=when, date_fmt="DD.MM.YYYY")
    return f"Kalkulation {an}.xlsx", data, XLSX


# ---------------------------------------------------------------- call-off schedules
@lru_cache(None)
def _abrufe():
    g = defaultdict(list)
    for r in V.lieferabrufe:
        g[(r["kunde"], r["abruf"])].append(r)
    return g


EN = [("Sensorgehäuse", "Sensor housing"), ("Steckergehäuse Sensor", "Connector housing sensor"), ("Sensorhülse", "Sensor sleeve"),
      ("Drucksensor", "pressure sensor"), ("Drehzahlsensor", "speed sensor"), ("Temperatur", "temperature"),
      ("Niveausensor", "level sensor"), ("Abgastemperatur", "exhaust temperature"), ("Ventilgehäuse", "Valve body"),
      ("Ventilkörper Magnetventil", "Solenoid valve body"), ("Ventilblock 2-fach", "Valve block, 2-way"),
      ("Rückschlagventil", "check valve"), ("Druckbegrenzung", "pressure relief"), ("Proportional", "proportional"),
      ("3/2-Wege", "3/2-way"), ("Antriebswelle", "Drive shaft"), ("Welle", "Shaft"), ("Achse", "Axle"),
      ("Gelenkbolzen", "Hinge pin"), ("Bolzen", "Pin"), ("Zylinderstift", "Dowel pin"), ("-polig", "-pin")]


def _en(t):
    for a, b in EN:
        t = t.replace(a, b)
    return t


def _i(v):
    return int(v) if v not in ("", None) else None


def _abruf_date(rows):
    return pd(max(r["datum"] for r in rows))


def _next(ym, k):
    y, m = map(int, ym.split("-"))
    return comun.add_months(y, m, k)


@lru_cache(None)
def abruf_attachment(kunde, abruf):
    rows = sorted(_abrufe()[(kunde, abruf)], key=lambda r: r["kunden_teilenr"])
    c = cust(kunde)
    d0 = _abruf_date(rows)
    ym = rows[0]["monat"]
    y, m = map(int, ym.split("-"))
    (y1, m1), (y2, m2) = _next(ym, 1), _next(ym, 2)
    art = IDX()["art"]
    lnr = f"{7 if kunde in ('C1', 'C2', 'C3') else 3}{hnum('lnr', kunde, mod=90000) + 10000}"
    disp = contact_of_safe(kunde)
    bez = lambda r: art.get(r["artikel"], {}).get("bezeichnung", "")
    if kunde == "C10":
        bez = lambda r: _en(art.get(r["artikel"], {}).get("bezeichnung", ""))
    num = "#,##0"
    if kunde == "C10":
        hdr = ["Item", "Part number", "Rev.", "Description", f"Firm {MONTHS_EN[m - 1][:3]} {y}",
               f"Forecast {MONTHS_EN[m1 - 1][:3]} {y1}", f"Forecast {MONTHS_EN[m2 - 1][:3]} {y2}", "Requested delivery"]
        body = [[i + 1, r["kunden_teilenr"], r["revision"], bez(r), _i(r["menge_fest"]), _i(r["prognose_folgemonat"]),
                 _i(r["prognose_monat_2"]), D(y, m, 1) + TD(days=6)] for i, r in enumerate(rows)]
        top = [["Brno Precision Assemblies s.r.o. – Call-off schedule"], [f"PO / call-off: {abruf}", "", f"Supplier: {KV['name']} ({lnr})"],
               [f"Issued: {d0.strftime('%d/%m/%Y')}", "", f"Planner: {disp}"], ["Firm quantities are binding; forecasts for capacity planning only."], []]
        sheets = [{"name": "Call-off", "rows": top + [hdr] + body, "bold_rows": [0, len(top)], "formats": {4: num, 5: num, 6: num}}]
        fn, dfmt = f"{abruf} Call-off schedule.xlsx", "DD/MM/YYYY"
    elif kunde == "C2":
        hdr = ["Lieferplan", "Pos", "Material", "Index", "Materialkurztext", "Werk", "Lieferdatum", "Menge", "ME", "Fix",
               "Lieferant"]
        body = []
        for i, r in enumerate(rows):
            for k, (yy, mm_, mq, fx) in enumerate(((y, m, r["menge_fest"], "F"), (y1, m1, r["prognose_folgemonat"], "P"),
                                                  (y2, m2, r["prognose_monat_2"], "P"))):
                if mq in ("", None):
                    continue
                body.append([abruf, (i + 1) * 10, r["kunden_teilenr"], r["revision"], bez(r).upper()[:40], "1100",
                             D(yy, mm_, 1), _i(mq), "ST", fx, lnr])
        sheets = [{"name": "Sheet1", "rows": [hdr] + body, "header_fill": None, "formats": {7: "0"}}]
        fn, dfmt = f"EXPORT_LPL_{abruf}.xlsx", "DD.MM.YYYY"
    else:
        mo = lambda yy, mm_: f"{MONTHS_DE[mm_ - 1][:3]} {yy % 100:02d}"
        hdr = ["Sachnummer", "Index", "Benennung", f"Abruf {mo(y, m)} (fest)", f"Prognose {mo(y1, m1)}",
               f"Prognose {mo(y2, m2)}"]
        body = [[r["kunden_teilenr"], r["revision"], bez(r), _i(r["menge_fest"]), _i(r["prognose_folgemonat"]),
                 _i(r["prognose_monat_2"])] for r in rows]
        title = {"C1": f"Lieferabruf {abruf}", "C3": f"Rheintal Hydraulik – Abruf {abruf}", "C4": f"Bestellung / Lieferabruf {abruf}",
                 "C5": f"Lieferabruf zu Bestellung {abruf}", "C6": f"Abruf {abruf}", "C7": f"Lieferabruf {abruf}",
                 "C8": f"Bestellabruf {abruf}", "C9": f"Abruf Nr. {abruf}"}[kunde]
        top = [[f"{c['name']}"], [title, "", "", f"Lieferant: {KV['short']} ({lnr})"],
               [f"Datum: {dd(d0)}", "", "", f"Disposition: {disp}"], [f"Liefermonat: {MONTHS_DE[m - 1]} {y}"], []]
        if kunde == "C1":
            top = top[1:]
        sheets = [{"name": "Abruf", "rows": top + [hdr] + body, "bold_rows": [0, len(top)], "formats": {3: num, 4: num, 5: num},
                   "autofilter": kunde in ("C1", "C3")}]
        fn = {"C1": f"LAB_{ym}_Kleinert.xlsx", "C3": f"{abruf}.xlsx", "C4": f"{abruf} Lieferabruf Vellmar.xlsx",
              "C5": f"Alpstein {abruf} Abruf {MONTHS_DE[m - 1]}.xlsx", "C6": f"{abruf.replace('/', '_')} Abruf.xlsx",
              "C7": f"Lieferabruf {abruf}.xlsx", "C8": f"{abruf}_Feldberg.xlsx", "C9": f"Abruf {abruf}.xlsx"}[kunde]
        dfmt = "DD.MM.YYYY"
    data = docs.xlsx_bytes(sheets, creator=disp, when=docs._as_dt(d0).replace(hour=14), date_fmt=dfmt)
    return fn, data, XLSX


def contact_of_safe(kunde):
    from .base import contact_of
    return contact_of(kunde, "logistik")["name"]


def run():
    n = 0
    offers = [o for o in V.ofertas if in_docs(o["datum"])]
    keys = sorted(k for k, v in _abrufe().items() if in_docs(v[0]["monat"] + "-01"))  # delivery months Jun-Nov
    if base.SAMPLE:
        offers = [o for o in offers if not o["betreff"].split(" – ", 1)[-1].startswith("Musterteil")][:1]
        want = {"C1": None, "C2": None, "C10": None}
        for k in keys:
            if k[0] in want and want[k[0]] is None:
                want[k[0]] = k
        keys = [v for v in want.values() if v]
    for o in offers:
        d0 = pd(o["datum"])
        fn, data, _ = angebot_attachment(o["angebot"])
        p = save(out("vertrieb", "Angebote", str(d0.year), fn), data)
        fk, dk, _ = kalkulation_attachment(o["angebot"])
        pk = save(out("vertrieb", "Angebote", str(d0.year), "Kalkulation (intern)", fk), dk)
        register("ofertas", angebot=o["angebot"], firma=o["firma"], datum=o["datum"], art="Angebot", ruta=rel(p))
        register("ofertas", angebot=o["angebot"], firma=o["firma"], datum=o["datum"], art="Kalkulation", ruta=rel(pk))
        n += 2
    for k in keys:
        fn, data, _ = abruf_attachment(*k)
        rows = _abrufe()[k]
        p = save(out("vertrieb", "Lieferabrufe", cust(k[0])["kurzname"], rows[0]["monat"][:4], fn), data)
        register("lieferabrufe", kunde=k[0], abruf=k[1], monat=rows[0]["monat"], positionen=len(rows), ruta=rel(p))
        n += 1
    return n
