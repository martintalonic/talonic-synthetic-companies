"""SharePoint/Verträge: framework supply contracts, amendments (Nachträge), quality agreements (QSV) and the yearly
price sheets (Preisblätter) that update Anlage 1, for every row of contratos.csv. German (Brno in English).

Every price comes from precios.csv (quelle = Vertrag); dates, surcharge clauses, scales and rebates from contratos.csv.
Interfaces for the mail generator:
    contract_attachment(vertrag_nr) -> (filename, bytes, "application/pdf")
    price_sheet_attachment(vertrag_nr, gueltig_ab) -> (filename, bytes, "application/pdf")
"""
import datetime as dt
import os
import re
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from functools import lru_cache

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import CondPageBreak, KeepTogether, PageBreak

import docs
from . import base
from .base import (V, IDX, cust, contact_of, person, KV, out, rel, register, rng, hnum, translit, pd, dec, D, TD,
                   comun, kv_page, kv_logo)
from .vtr_common import styles, para, tbl, pdf_bytes, sp

Q4 = Decimal("0.0001")
FAM_DE = {"SG": "Sensorgehäuse", "VG": "Ventilgehäuse", "WB": "Wellen und Bolzen", "MT": "Komponenten für medizinische Instrumente",
          "MS": "Messing-Fittings und Drehteile"}
FAM_EN = {"SG": "sensor housings", "VG": "valve bodies", "WB": "shafts and pins", "MT": "medical instrument components",
          "MS": "brass fittings"}
CUSTOMER_TEMPLATE = {"C1", "C2", "C6"}   # big automotive customers impose their own contract form


# ---------------------------------------------------------------- formatting
def de(x, d=2):
    return docs.num(x, d)


def dd(x):
    if isinstance(x, str):
        x = pd(x)
    return x.strftime("%d.%m.%Y")


def den(x):
    if isinstance(x, str):
        x = pd(x)
    return x.strftime("%d %B %Y").lstrip("0")


def bd_before(d_, n):
    while n > 0:
        d_ -= TD(days=1)
        if base.is_bd(d_):
            n -= 1
    return d_


def folder_name(code):
    n = cust(code)["name"]
    n = re.sub(r"\s+(GmbH & Co\. KG|GmbH|AG|s\.r\.o\.)$", "", n)
    return n.replace("/", "-")


# ---------------------------------------------------------------- parties
COURTS = {"7": "Amtsgericht Stuttgart", "8": "Amtsgericht Landshut", "5": "Amtsgericht Koblenz", "6": "Amtsgericht Mannheim",
          "9": "Amtsgericht Nürnberg", "4": "Amtsgericht Düsseldorf", "3": "Amtsgericht Hannover"}
COURTS_BW = {"71": "Amtsgericht Stuttgart", "72": "Amtsgericht Stuttgart", "73": "Amtsgericht Ulm", "74": "Amtsgericht Stuttgart",
             "75": "Amtsgericht Mannheim", "76": "Amtsgericht Mannheim", "77": "Amtsgericht Freiburg i. Br.",
             "78": "Amtsgericht Stuttgart", "79": "Amtsgericht Freiburg i. Br.", "70": "Amtsgericht Stuttgart",
             "88": "Amtsgericht Ulm", "89": "Amtsgericht Ulm", "84": "Amtsgericht Landshut"}


@lru_cache(None)
def party(code):
    c = cust(code)
    r = rng("party", code)
    legal = c["name"]
    if c["land"] == "CH":
        reg = f"Handelsregister des Kantons St. Gallen, UID {c['ust_id'].replace(' MWST', '')}"
    elif c["land"] == "AT":
        reg = f"Firmenbuch FN {r.randint(100000, 599999)}{r.choice('abdfhkmpstvwy')}, Landesgericht Linz"
    elif c["land"] == "CZ":
        reg = f"Commercial Register kept by the Regional Court in Brno, Section C, File {r.randint(20000, 129999)}; Reg. No. (IČO) {c['ust_id'][2:]}"
    else:
        court = COURTS_BW.get(c["plz"][:2]) or COURTS.get(c["plz"][0], "Amtsgericht Stuttgart")
        reg = f"{'HRA' if 'Co. KG' in legal else 'HRB'} {r.randint(100000, 799999)}, {court}"
    first = r.choice(comun.DE_FIRST_M + comun.DE_FIRST_F)
    last = r.choice(comun.DE_LAST)
    if c["land"] == "CZ":
        first, last = r.choice(["Tomáš", "Jiří", "Petr", "Martin", "Lukáš"]), r.choice(["Dvořák", "Novotný", "Procházka", "Kučera", "Veselý"])
    gf = f"{first} {last}"
    female = first in comun.DE_FIRST_F
    if legal.endswith("AG"):
        gft = "Mitglied des Vorstands"
    elif c["land"] == "CZ":
        gft = "Managing Director (jednatel)"
    else:
        gft = "Geschäftsführerin" if female else "Geschäftsführer"
    ek = contact_of(code, "strategisch")
    qm = contact_of(code, "qm")
    ekf = ek["name"].split()[0] in comun.DE_FIRST_F
    ekt = ("Leiterin" if ekf else "Leiter") + " Strategischer Einkauf"
    if c["land"] == "CZ":
        ekt = "Head of Purchasing"
    qmf = qm["name"].split()[0] in comun.DE_FIRST_F
    qmt = ("Leiterin" if qmf else "Leiter") + " Qualitätsmanagement"
    land = {"DE": "", "AT": "Österreich", "CH": "Schweiz", "CZ": "Czech Republic"}[c["land"]]
    plz = c["plz"] if c["land"] == "DE" else f"{ {'AT': 'A', 'CH': 'CH', 'CZ': 'CZ'}[c['land']]}-{c['plz']}"
    addr = f"{c['strasse']}, {plz} {c['ort']}" + (f", {land}" if land else "")
    return {"name": legal, "addr": addr, "reg": reg, "gf": gf, "gft": gft, "ek": ek["name"], "ekt": ekt, "qm": qm["name"],
            "qmt": qmt, "ust": c["ust_id"], "city": c["ort"], "short": c["kurzname"], "land": c["land"]}


KV_ADDR = f"{KV['street']}, {KV['plz']} {KV['city']}"
KV_REG = f"{KV['hrb']}, {KV['court']}"


# ---------------------------------------------------------------- truth: prices and items
@lru_cache(None)
def contract_prices():
    """{kunde: {date: {artikel: price}}} from precios.csv, quelle Vertrag."""
    res = defaultdict(lambda: defaultdict(dict))
    for r in V.precios:
        if r["quelle"] == "Vertrag":
            res[r["kunde"]][r["gueltig_ab"]][r["artikel"]] = dec(r["grundpreis"])
    return {k: dict(v) for k, v in res.items()}


def prices_at(code, day):
    """Price valid on `day` for every item of the customer (latest period on or before)."""
    per = contract_prices().get(code, {})
    out_ = {}
    for d_ in sorted(per):
        if d_ <= day:
            out_.update(per[d_])
    return out_


def staffel_of(code):
    return any(r["staffel"] for r in V.precios if r["kunde"] == code and r["quelle"] == "Vertrag")


def items_of(code, arts=None):
    A = IDX()["art"]
    rows = [A[a] for a in arts] if arts is not None else [a for a in V.articulos if a["kunde"] == code]
    return sorted(rows, key=lambda a: (a["familie"], a["artikel"]))


def families(code):
    return sorted({a["familie"] for a in V.articulos if a["kunde"] == code})


# ---------------------------------------------------------------- document list
def _contracts():
    return {c["vertrag_nr"]: c for c in V.contratos}


def main_rv(code):
    for c in V.contratos:
        if c["partner"] == code and c["typ"] in ("Rahmenvertrag", "Framework agreement"):
            yield c


def rv_for_date(code, day):
    """The framework contract in force for a customer on a date (Rheintal had two)."""
    best = None
    for c in main_rv(code):
        if c["gueltig_ab"] <= day:
            if best is None or c["gueltig_ab"] > best["gueltig_ab"]:
                best = c
    return best


@lru_cache(None)
def documents():
    """All documents to produce: dicts with id, kind, nr, code, date (signing), valid, folder, filename, scan, esign."""
    C = _contracts()
    docs_ = []
    for c in V.contratos:
        code = c["partner"]
        kind = {"Rahmenvertrag": "RV", "Framework agreement": "RV", "Nachtrag": "NT",
                "Qualitätssicherungsvereinbarung": "QSV"}[c["typ"]]
        docs_.append({"id": c["vertrag_nr"], "kind": kind, "nr": c["vertrag_nr"], "code": code, "date": c["unterzeichnet"],
                      "valid": c["gueltig_ab"], "row": c})
    # price sheets: every contract price period that neither a signed framework contract annex nor an amendment covers
    nt_dates = defaultdict(set)
    for c in V.contratos:
        if c["typ"] == "Nachtrag":
            nt_dates[c["partner"]].add(c["gueltig_ab"])
    for code, per in sorted(contract_prices().items(), key=lambda x: int(x[0][1:])):
        for d_ in sorted(per):
            rv = rv_for_date(code, d_)
            if not rv or d_ in nt_dates[code]:
                continue
            if rv["gueltig_ab"] == d_:      # prices are in the contract's own Anlage 1
                continue
            if code == "C1" and d_ == "2025-01-01":
                signed, title_from = "2024-01-23", "2024-02-01"   # the 2024 round, still in force in January 2025
            elif code == "C2" and d_ == "2025-01-01":
                signed, title_from = "2025-01-20", d_              # Hessler: prices 2025 unchanged
            else:
                lead = 9 + hnum("pbl", code, d_, mod=24)
                signed, title_from = bd_before(pd(d_), lead).isoformat(), d_
            prev = [x for x in sorted(per) if x < d_]
            docs_.append({"id": f"{rv['vertrag_nr']}/PB-{d_}", "kind": "PB", "nr": rv["vertrag_nr"], "code": code,
                          "date": signed, "valid": d_, "title_from": title_from, "row": rv,
                          "only_new": bool(prev) and len(per[d_]) < 3 and not (set(per[d_]) & set(prices_at(code, prev[-1])))})
    for d in docs_:
        d.update(_naming(d))
    return docs_


SCANNED_ALWAYS = {"RV-2023-002-N2", "RV-2022-011", "QSV-2022-004"}


def _naming(d):
    code, nr, kind = d["code"], d["nr"], d["kind"]
    p = party(code)
    fold = f"Kunden/{folder_name(code)}"
    signed = pd(d["date"])
    h = hnum("fn", d["id"], mod=6)
    short = p["short"].split()[0] if code != "C10" else "Brno"
    scan = d["id"] in SCANNED_ALWAYS or (signed.year <= 2023 and kind in ("RV", "QSV", "NT") and h in (0, 2, 4)) or \
        (kind == "PB" and signed.year == 2024 and h == 1)
    esign = (not scan) and signed >= D(2025, 1, 1) and kind != "PB" and hnum("es", d["id"], mod=3) != 0
    y = signed.year
    if kind == "RV":
        names = [f"RV {short} {y} unterschrieben.pdf", f"Rahmenvertrag_{nr}_{translit(short)}.pdf",
                 f"{nr} {folder_name(code)} final signed.pdf", f"Rahmenliefervertrag {short} {y} (gegengezeichnet).pdf",
                 f"Scan_RV_{translit(short)}_{y}.pdf", f"{nr}_Rahmenvertrag_{translit(folder_name(code)).replace(' ', '_')}.pdf"]
        if code == "C10":
            names = [f"Framework Agreement {nr} Brno Precision - signed.pdf"] * 6
    elif kind == "NT":
        n = nr.rsplit("-N", 1)[1]
        names = [f"Nachtrag_{n}_{translit(short)}_{d['row']['bezug']}_signed.pdf", f"Nachtrag {n} {short} {y}.pdf",
                 f"{d['row']['bezug']} Nachtrag {n} unterschrieben.pdf", f"NT{n} RV {short} ({dd(signed)}).pdf",
                 f"Nachtrag Nr. {n} zum RV {folder_name(code)}.pdf", f"{nr}.pdf"]
        if nr == "RV-2023-002-N2":
            names = ["Nachtrag_2_Hessler_RV-2023-002_signed.pdf"] * 6
        if nr == "RV-2022-011-N3":
            names = ["Nachtrag 3 Brennwald Preisanpassung 2025.pdf"] * 6
        if nr == "RV-2022-011-N4":
            names = ["Brennwald_Nachtrag4_Preise2026_Bonus2025_unterschrieben.pdf"] * 6
    elif kind == "QSV":
        names = [f"QSV {folder_name(code)} (final).pdf", f"QSV_{translit(short)}_{y}_unterschrieben.pdf",
                 f"Qualitätssicherungsvereinbarung {short}.pdf", f"{nr} QSV {short} signed.pdf",
                 f"QSV {short} {y}.pdf", f"Scan QSV {short}.pdf"]
    else:
        v = pd(d["title_from"])
        names = [f"Preisblatt {v.year} {short}.pdf", f"Anlage 1 Preisliste ab {dd(v)} - {folder_name(code)}.pdf",
                 f"Preise_{v.year}_{translit(short)}_unterschrieben.pdf", f"Preisblatt {short} gültig ab {v.strftime('%d.%m.%y')}.pdf",
                 f"{nr} Preisblatt {v.strftime('%Y-%m')}.pdf", f"PB {short} {v.year} gegengez.pdf"]
        if d.get("only_new"):
            names = [f"Preisblatt Ergänzung {short} {v.strftime('%m-%Y')} (neue Teilenr.).pdf"] * 6
        fold += "/Preise" if code in ("C1", "C2", "C3", "C4", "C5", "C7", "C8", "C9") else ""
    fn = names[h]
    if scan and kind == "RV" and code != "C10" and h not in (0, 4):
        fn = fn.replace(".pdf", " (Scan).pdf")
    return {"folder": fold, "filename": docs.fname(fn, 110), "scan": scan, "esign": esign}


# ---------------------------------------------------------------- page decoration
def deco(title_line, ref, lang="de", paraph=None, header_party=None):
    pg = "Seite {p} von {n}" if lang == "de" else "Page {p} of {n}"

    def _p(c, doc):
        W, H = doc.pagesize
        c.setFont(styles()["_f"], 7.2)
        c.setFillColor(colors.HexColor("#555555"))
        if header_party:
            c.setFont(styles()["_b"], 8.5)
            c.setFillColor(colors.HexColor("#1F3B5A"))
            c.drawString(20 * mm, H - 13 * mm, header_party)
            c.setFont(styles()["_f"], 7.2)
            c.setFillColor(colors.HexColor("#555555"))
        c.drawRightString(W - 20 * mm, H - 13 * mm, ref)
        c.setStrokeColor(colors.HexColor("#999999"))
        c.setLineWidth(0.4)
        c.line(20 * mm, H - 14.8 * mm, W - 20 * mm, H - 14.8 * mm)
        c.drawString(20 * mm, 11.5 * mm, title_line)
        if paraph:
            c.setFont(styles()["_f"], 6)
            c.drawString(W - 78 * mm, 15.5 * mm, "Paraphe:" if lang == "de" else "Initials:")
            for i, (seed, col) in enumerate(paraph):
                s = docs.Signature(f"{seed}{doc.page % 4}", w=16 * mm, h_=7 * mm, color=col, strokes=1)
                s.wrapOn(c, 16 * mm, 7 * mm)
                s.drawOn(c, W - 66 * mm + i * 20 * mm, 12.5 * mm)
    return _p, pg


def sig_block(d, left, right, lang="de", S=None):
    """left/right: (party, place, date, [(name, title)]). Wet signatures, or a plain e-signature note."""
    S = S or styles()
    cols = []
    for side, (pname, place, when, people) in enumerate((left, right)):
        cell = [para(f"{place}, {dd(when) if lang == 'de' else den(when)}", S["n"]), sp(1.5)]
        cell.append(para(f"**{pname}**", S["s"]))
        for i, (n, t) in enumerate(people):
            if d.get("esign"):
                sid = docs.h("esig", d["id"], n, n=12).upper()
                hh = 9 + hnum("eh", d["id"], n, mod=8)
                mi = hnum("em", d["id"], n, mod=60)
                cell += [sp(2), tbl([[para(("Elektronisch signiert" if lang == "de" else "Electronically signed") +
                                           f"\n{n}\n{dd(when)} {hh:02d}:{mi:02d} MEZ · ID {sid}", S["xs"])]],
                                    [68 * mm], S, header=False, fs=6.5)]
            else:
                col = "#1F2F6B" if (side + i) % 2 == 0 else "#202020"
                cell += [docs.Signature(f"{d['id']}|{n}", w=46 * mm, h_=12 * mm, color=col)]
            cell += [para("_" * 38, S["s"]), para(f"{n}\n{t}", S["s"])]
        cols.append(cell)
    t = tbl([cols], [83 * mm, 83 * mm], S, header=False, grid=False, pad=1)
    return KeepTogether([sp(6), t])


def kv_people(kind, day):
    if kind == "RV":
        return [(person("kv01")["name"], "Geschäftsführer"), (person("kv06")["name"], "Leiterin Vertrieb (Prokuristin)")]
    if kind == "QSV":
        return [(person("kv01")["name"], "Geschäftsführer"), (person("kv10")["name"], "Leiterin Qualitätsmanagement")]
    if kind == "NT":
        return [(person("kv02")["name"], "Kaufmännische Geschäftsführerin"), (person("kv06")["name"], "Leiterin Vertrieb (Prokuristin)")]
    return [(person("kv06")["name"], "Leiterin Vertrieb")]


def cust_people(code, kind):
    p = party(code)
    if kind == "QSV":
        return [(p["gf"], p["gft"]), (p["qm"], p["qmt"])]
    if kind == "PB":
        return [(p["ek"], p["ekt"])]
    return [(p["gf"], p["gft"]), (p["ek"], p["ekt"])]


# ---------------------------------------------------------------- price tables
def price_rows(code, day, arts=None, staffel=False, old_day=None, lang="de"):
    pr = prices_at(code, day)
    oldp = prices_at(code, old_day) if old_day else None
    arts = arts if arts is not None else sorted(pr)
    rows = []
    if lang == "en":
        hdr = ["Pos.", "K&V item no.", "Customer part no.", "Rev.", "Description", "Material", "Price EUR/pc"]
    else:
        hdr = ["Pos.", "K&V-Artikel", "Kunden-Teilenr.", "Index", "Bezeichnung", "Werkstoff"]
        if oldp is not None:
            hdr += ["bisher €/Stk", "neu €/Stk", "Änd."]
        elif staffel:
            hdr += ["ab 1.000 Stk", "500–999 Stk", "< 500 Stk"]
        else:
            hdr += ["Preis €/Stk"]
    rows.append(hdr)
    for i, a in enumerate(items_of(code, [x for x in arts if x in pr]), 1):
        p = pr[a["artikel"]]
        r = [str(i * 10), a["artikel"], a["kunden_teilenr"], a["zeichnungsrevision"], a["bezeichnung"], a["werkstoff"]]
        if oldp is not None:
            o = oldp.get(a["artikel"], p)
            ch = ((p / o - 1) * 100).quantize(Decimal("0.1"), ROUND_HALF_UP) if o else Decimal(0)
            r += [de(o, 4), de(p, 4), f"{de(ch, 1)} %" if ch else "–"]
        elif staffel:
            r += [de(p, 4), de((p * Decimal("1.06")).quantize(Q4, ROUND_HALF_UP), 4),
                  de((p * Decimal("1.12")).quantize(Q4, ROUND_HALF_UP), 4)]
        else:
            r += [de(p, 4) if lang == "de" else docs.num_en(p, 4)]
        rows.append(r)
    return rows


def price_table(rows, S, fs=7.2):
    n = len(rows[0])
    if n == 7:
        w = [10, 23, 30, 10, 55, 23, 19]
    elif n == 9:
        w = [9, 21, 27, 9, 41, 19, 15, 15, 14]
    else:
        w = [9, 21, 26, 9, 43, 19, 17, 17]
    w = [x * mm * 170 / sum(w) for x in w]
    return tbl(rows, w, S, right=tuple(range(6, n)), fs=fs)


# ---------------------------------------------------------------- framework contract (German)
def mtz_paras(c, nb, L, K):
    m = c["mtz_klausel"]
    if m.startswith("ausgeschlossen") or m == "excluded":
        return [f"{nb[0]} Mit den Preisen gemäß Anlage 1 bzw. dem jeweils gültigen Preisblatt sind sämtliche Materialkosten "
                f"einschließlich Legierungs-, Schrott- und Energiezuschlägen der Vormateriallieferanten abgegolten.",
                f"{nb[1]} Ein gesonderter Materialteuerungszuschlag (MTZ) oder sonstiger Rohstoffzuschlag wird nicht berechnet. "
                f"Dies gilt auch bei Veränderungen der Notierungen für Stahl, Edelstahl, Aluminium oder Messing während der "
                f"Vertragslaufzeit.",
                f"{nb[2]} Wesentliche Veränderungen der Materialkosten können ausschließlich im Rahmen der jährlichen "
                f"Preisüberprüfung (Anlage 1 bzw. Preisblatt) berücksichtigt werden. Rechnungspositionen, die von dieser "
                f"Regelung abweichen, ist der {K} berechtigt zurückzuweisen bzw. zu kürzen."]
    base_lz = "1,20 €/kg"
    steel = True  # the surcharge applies to stainless and free-cutting/heat-treatable steel parts alike
    ps = [f"{nb[0]} Die Preise gemäß Anlage 1 basieren für Teile aus nichtrostendem Stahl (Werkstoffe 1.4305, 1.4404 u. a.) "
          f"auf einem Legierungszuschlag des Vormaterials von {base_lz} (Basis Werkstoff 1.4305).",
          f"{nb[1]} Weicht der vom Vormateriallieferanten des {L}s veröffentlichte Legierungszuschlag für 1.4305 im "
          f"Liefermonat von der Basis ab, ist der {L} berechtigt, einen Materialteuerungszuschlag (MTZ) als gesonderte "
          f"Rechnungsposition zu berechnen. Der MTZ je kg Fertigteilgewicht beträgt: (Legierungszuschlag 1.4305 im "
          f"Liefermonat − {base_lz}) × 1,35. Der Faktor 1,35 berücksichtigt den Zerspanungsanteil (Einsatz- zu Fertiggewicht).",
          f"{nb[2]} Maßgeblich für das Fertigteilgewicht ist das in Anlage 1 bzw. in den Artikelstammdaten hinterlegte "
          f"Stückgewicht multipliziert mit der gelieferten Menge."]
    if steel:
        ps.append(f"{nb[3]} Für Teile aus Automaten- und Vergütungsstahl gilt entsprechend: MTZ je kg Fertigteilgewicht = "
                  f"Schrott- bzw. Legierungszuschlag des Stahllieferanten im Liefermonat × 1,30.")
    ps.append(f"{nb[4 if steel else 3]} Sinkt der Legierungszuschlag unter die Basis, wird kein negativer Zuschlag "
              f"berechnet. Der {L} weist die zugrunde gelegten Notierungen auf Anforderung nach.")
    return ps


def rv_sections(c, lang="de"):
    """Return list of (title, [paragraph texts]) in order, with the surcharge clause at the § the truth names."""
    code = c["partner"]
    cu = cust(code)
    k_tpl = code in CUSTOMER_TEMPLATE
    K = "Besteller" if k_tpl else "Kunde"
    L = "Lieferant"
    fams = [FAM_DE[f] for f in families(code)]
    auto = cu["branche"] == "automotive"
    med = cu["branche"] == "medical"
    r = rng("rv", c["vertrag_nr"])
    staffel = c["staffelpreise"] == "true"
    bonus = c["bonus_pct"]
    nb = ["(1)", "(2)", "(3)", "(4)", "(5)", "(6)"]
    fix = 4 if auto else 6
    inc = {"C5": "DAP St. Gallen (Incoterms® 2020), verzollt durch den Kunden", "C7": "DAP Linz (Incoterms® 2020)",
           "C1": "DAP Werk Leonberg des Bestellers (Incoterms® 2020)", "C2": "DAP Werk Ergolding des Bestellers (Incoterms® 2020)",
           "C6": "DAP Werk Öhringen des Bestellers (Incoterms® 2020)"}.get(
        code, r.choice(["FCA Reutlingen (Incoterms® 2020)", f"DAP {cu['ort']} (Incoterms® 2020), frachtfrei ab einem Auftragswert von 1.500 € netto"]))
    pay = cu["zahlungsbedingung"]
    sammel = cu["sammelrechnung"] == "true"
    qsv = [x for x in V.contratos if x["partner"] == code and x["typ"].startswith("Qualit")]
    qsv_ref = f"die Qualitätssicherungsvereinbarung {qsv[0]['vertrag_nr']} vom {dd(qsv[0]['unterzeichnet'])}" if qsv else \
        "die jeweils gültige Qualitätssicherungsvereinbarung der Parteien bzw. – soweit keine abgeschlossen ist – die Qualitätsrichtlinie des Lieferanten"
    S = []
    S.append(("Vertragsgegenstand", [
        f"{nb[0]} Dieser Vertrag regelt die Bedingungen, zu denen der {L} an den {K} kundenspezifische Präzisionsdreh- und "
        f"-frästeile ({', '.join(fams)}) nach Zeichnung des {K}s liefert (nachfolgend „Vertragsteile“).",
        f"{nb[1]} Die Vertragsteile sind in Anlage 1 mit Artikelnummer des {L}s, Teilenummer und Zeichnungsindex des {K}s "
        f"aufgeführt. Weitere Teile können durch schriftliches Preisblatt oder Nachtrag aufgenommen werden; für sie gelten "
        f"die Bestimmungen dieses Vertrags entsprechend.",
        f"{nb[2]} Der Vertrag begründet keine Abnahmeverpflichtung über die in Lieferabrufen und Bestellungen verbindlich "
        f"abgerufenen Mengen hinaus, soweit in § 3 nichts anderes bestimmt ist." if not k_tpl else
        f"{nb[2]} Ein Anspruch des {L}s auf Abnahme bestimmter Mengen besteht nur im Umfang der verbindlichen Abrufe (Ziffer 3)."]))
    S.append(("Vertragsbestandteile und Rangfolge", [
        f"{nb[0]} Bestandteile dieses Vertrags sind in nachstehender Rangfolge: (a) dieser Rahmenvertrag, (b) seine Nachträge "
        f"in zeitlich umgekehrter Reihenfolge, (c) Anlage 1 (Preisliste) bzw. das jeweils gültige, von beiden Parteien "
        f"unterzeichnete Preisblatt, (d) {qsv_ref}, (e) Anlage 2 (Logistikvereinbarung), (f) die Zeichnungen und "
        f"Spezifikationen des {K}s im jeweils freigegebenen Index.",
        f"{nb[1]} Allgemeine Geschäftsbedingungen der Parteien finden keine Anwendung, auch wenn in Bestellungen, "
        f"Auftragsbestätigungen oder Lieferscheinen auf sie verwiesen wird." if not k_tpl else
        f"{nb[1]} Es gelten ergänzend die Allgemeinen Einkaufsbedingungen des {K}s (Stand {r.choice(['01/2021', '07/2022', '01/2023'])}); "
        f"Verkaufs- und Lieferbedingungen des {L}s finden keine Anwendung."]))
    S.append(("Bestellungen und Lieferabrufe", [
        f"{nb[0]} Der {K} ruft die Vertragsteile monatlich mit einem Lieferabruf ab, der dem {L} bis zum 20. des Vormonats "
        f"als Excel-Datei per E-Mail an die vereinbarte Vertriebsadresse übermittelt wird. Der Lieferabruf enthält die "
        f"verbindlichen Mengen des Folgemonats sowie eine unverbindliche Vorschau für zwei weitere Monate.",
        f"{nb[1]} Verbindlich (Fixzone) sind die Mengen der nächsten {fix} Wochen. Für die darauffolgenden 8 Wochen gilt eine "
        f"Materialfreigabe: Der {K} trägt im Fall von Mengenreduzierungen die Kosten des nachweislich beschafften, "
        f"auftragsbezogenen Vormaterials.",
        f"{nb[2]} Der {L} bestätigt jeden Lieferabruf innerhalb von drei Arbeitstagen. Erfolgt keine Bestätigung, gilt der "
        f"Abruf als angenommen, sofern Mengen und Termine im Rahmen der Vorschau liegen.",
        f"{nb[3]} Einzelbestellungen außerhalb des Abrufsystems (z. B. Musterteile, Ersatzbedarf) bedürfen der Schriftform "
        f"(E-Mail genügt) unter Angabe der Teilenummer und des Zeichnungsindex."]))
    S.append(("Preise", [
        f"{nb[0]} Es gelten die in Anlage 1 bzw. im jeweils gültigen Preisblatt genannten Stückpreise in Euro. Die Preise sind "
        f"Festpreise netto zuzüglich der gesetzlichen Umsatzsteuer, soweit diese anfällt, und verstehen sich {inc}.",
        f"{nb[1]} In den Preisen enthalten sind Standardverpackung gemäß Anlage 2, Kennzeichnung, Prüfdokumentation im "
        f"Umfang der Qualitätssicherungsvereinbarung sowie die Beistellung von Erstmusterprüfberichten für Serienteile.",
        f"{nb[2]} Werkzeug- und Vorrichtungskosten für neue Teile werden gesondert angeboten und, soweit nicht anders "
        f"vereinbart, als Einmalkosten berechnet."]))
    S.append(("Preisüberprüfung", [
        f"{nb[0]} Die Parteien überprüfen die Preise einmal jährlich. Verhandlungen werden bis zum 30. November für das "
        f"Folgejahr geführt; vereinbarte Änderungen gelten ab dem vereinbarten Stichtag.",
        f"{nb[1]} Preisänderungen bedürfen eines schriftlichen Nachtrags oder eines von beiden Parteien unterzeichneten "
        f"Preisblatts. Bis zu dessen Unterzeichnung gelten die bisherigen Preise unverändert fort.",
        f"{nb[2]} Mengenbezogene Zugeständnisse (z. B. Preisnachlässe gegen Mengenzusagen) werden im jeweiligen Nachtrag mit "
        f"Gültigkeitsbeginn und betroffenen Teilen festgelegt."]))
    fillers = []
    if staffel:
        fillers.append(("Staffelpreise", [
            f"{nb[0]} Die Preise in Anlage 1 sind Grundpreise und gelten für Abrufpositionen ab 1.000 Stück je Teilenummer "
            f"und Lieferabruf.",
            f"{nb[1]} Für kleinere Abrufpositionen gelten folgende Zuschläge auf den Grundpreis: 500 bis 999 Stück + 6 %, "
            f"unter 500 Stück + 12 %. Maßgeblich ist die Menge der einzelnen Abrufposition, nicht die Summe mehrerer Positionen "
            f"oder Lieferungen.",
            f"{nb[2]} Die sich aus den Zuschlägen ergebenden Staffelpreise sind in Anlage 1 je Teilenummer ausgewiesen."]))
    if bonus:
        thr = {"C1": "7 Mio. €", "C7": "1,5 Mio. €", "C8": "1,5 Mio. €"}.get(code, "1 Mio. €")
        fillers.append(("Jahresbonus", [
            f"{nb[0]} Erreicht der Nettoumsatz des {K}s mit dem {L} in einem Kalenderjahr mindestens {thr}, gewährt der {L} "
            f"einen Jahresbonus von {bonus} % auf den Nettoumsatz des betreffenden Kalenderjahres (ohne Materialteuerungs"
            f"zuschläge, Muster und Werkzeugkosten).",
            f"{nb[1]} Der Bonus wird nach Vorliegen der Umsatzbestätigung bis zum 28. Februar des Folgejahres durch Gutschrift "
            f"abgerechnet und mit offenen Forderungen verrechnet."]))
    fillers.append(("Verpackung, Kennzeichnung und Lieferung", [
        f"{nb[0]} Die Teile werden in {'Kleinladungsträgern (KLT) des Bestellers' if auto else 'Mehrweg-KLT bzw. Einwegkartonage'} "
        f"gemäß Anlage 2 geliefert. Jede Ladeeinheit ist mit einem Warenanhänger nach {'VDA 4902 / Odette' if auto else 'Vorgabe des Kunden'} "
        f"zu kennzeichnen ({'inkl. UDI-relevanter Chargenangaben' if med else 'Teilenummer, Index, Menge, Charge'}).",
        f"{nb[1]} Jeder Lieferung liegt ein Lieferschein mit Lieferabrufnummer bzw. Bestellnummer des {K}s bei. "
        f"Teillieferungen sind nur nach Abstimmung zulässig."]))
    fillers.append(("Werkzeuge und Vorrichtungen", [
        f"{nb[0]} Vom {K} bezahlte Werkzeuge und Prüfmittel gehen mit Bezahlung in das Eigentum des {K}s über, verbleiben "
        f"leihweise beim {L} und sind als Eigentum des {K}s zu kennzeichnen.",
        f"{nb[1]} Der {L} versichert diese Werkzeuge auf eigene Kosten zum Neuwert gegen Feuer, Wasser und Diebstahl und "
        f"hält sie instand; der normale Verschleiß bis zur vereinbarten Standmenge geht zu Lasten des {L}s."]))
    m = re.search(r"§\s*(\d+)", c["mtz_klausel"])
    target = int(m.group(1)) if m else 6
    before = target - 1 - len(S)
    S += fillers[:before]
    mt = mtz_paras(c, nb, L, K)
    S.append(("Materialteuerungszuschlag" if not c["mtz_klausel"].startswith("ausgeschlossen") else
              "Materialkosten, Ausschluss von Materialteuerungszuschlägen", mt))
    S += fillers[before:]
    S.append(("Rechnungsstellung und Zahlung", [
        f"{nb[0]} " + ("Der Lieferant stellt für alle Lieferungen eines Kalendermonats eine Sammelrechnung zum Monatsende. "
                       if sammel else "Der Lieferant stellt je Lieferung eine Rechnung. ") +
        f"Rechnungen enthalten die Bestell- bzw. Lieferabrufnummer, die Teilenummer des {K}s und die Lieferscheinnummern.",
        f"{nb[1]} Zahlungsbedingung: {pay}, jeweils ab Rechnungseingang beim {K}." if "Skonto" in pay else
        f"{nb[1]} Zahlungsbedingung: {pay} ab Rechnungsdatum.",
        f"{nb[2]} Rechnungen können in elektronischer Form (PDF oder strukturiertes Format nach EN 16931, z. B. ZUGFeRD/"
        f"XRechnung) an die vom {K} benannte Rechnungsadresse übermittelt werden.",
        f"{nb[3]} Aufrechnung und Zurückbehaltung sind nur mit unbestrittenen oder rechtskräftig festgestellten Gegenforderungen "
        f"zulässig."]))
    qual = "IATF 16949 und DIN EN ISO 9001" if auto else ("DIN EN ISO 13485 und DIN EN ISO 9001" if med else "DIN EN ISO 9001")
    S.append(("Qualität", [
        f"{nb[0]} Der {L} unterhält ein nach {qual} zertifiziertes Qualitätsmanagementsystem und hält die Zertifizierung "
        f"während der Vertragslaufzeit aufrecht. Näheres regelt {qsv_ref}." +
        (" Ein gültiges ISO-13485-Zertifikat ist Voraussetzung für die Belieferung (QSV § 3)." if code == "C4" else ""),
        f"{nb[1]} Neue Teile und Änderungen an Teilen, Werkstoffen, Prozessen oder Fertigungsstandorten bedürfen einer "
        f"Bemusterung nach {'VDA Band 2 (PPF) bzw. AIAG PPAP Level 3' if auto else 'VDA Band 2 bzw. Vorgabe des Kunden'} und der "
        f"schriftlichen Freigabe durch den {K}.",
        f"{nb[2]} Der {L} stellt die Rückverfolgbarkeit jeder Lieferung bis zur Schmelze des Vormaterials sicher "
        f"(Abnahmeprüfzeugnis 3.1 nach DIN EN 10204) und bewahrt die Qualitätsaufzeichnungen mindestens "
        f"{'15' if (auto or med) else '10'} Jahre auf."]))
    S.append(("Mängelrüge und Gewährleistung", [
        f"{nb[0]} Die Wareneingangsprüfung des {K}s beschränkt sich auf Identität, Menge und äußerlich erkennbare "
        f"Transportschäden. Insoweit gilt eine Rüge innerhalb von {r.choice(['5', '8', '10'])} Arbeitstagen nach Wareneingang, "
        f"bei verdeckten Mängeln nach Entdeckung, als rechtzeitig im Sinne des § 377 HGB.",
        f"{nb[1]} Die Gewährleistungsfrist beträgt {'36' if auto else '24'} Monate ab Lieferung. Bei Mängeln kann der {K} "
        f"nach seiner Wahl Nachbesserung oder Ersatzlieferung verlangen; Sortier- und Prüfkosten trägt der {L}, soweit "
        f"der Mangel von ihm zu vertreten ist.",
        f"{nb[2]} Reklamationen werden nach der 8D-Methode bearbeitet; Fristen regelt die Qualitätssicherungsvereinbarung."]))
    S.append(("Haftung und Versicherung", [
        f"{nb[0]} Die Parteien haften nach den gesetzlichen Bestimmungen, soweit nachfolgend nichts anderes bestimmt ist.",
        f"{nb[1]} Bei leicht fahrlässiger Verletzung wesentlicher Vertragspflichten ist die Haftung auf den vertragstypischen, "
        f"vorhersehbaren Schaden begrenzt. Die Haftung für Verletzung von Leben, Körper und Gesundheit sowie nach dem "
        f"Produkthaftungsgesetz bleibt unberührt.",
        f"{nb[2]} Der {L} unterhält eine Betriebs- und Produkthaftpflichtversicherung mit einer Deckungssumme von mindestens "
        f"{'10' if auto or med else '5'} Mio. € je Schadensfall" + (", einschließlich einer Rückrufkostenversicherung, "
                                                                     "und weist diese auf Verlangen nach." if auto else
                                                                     ", und weist diese auf Verlangen nach.")]))
    S.append(("Geheimhaltung", [
        f"{nb[0]} Die Parteien behandeln alle im Rahmen dieses Vertrags erhaltenen Zeichnungen, Spezifikationen, Preise und "
        f"sonstigen nicht offenkundigen Informationen vertraulich und verwenden sie ausschließlich zur Durchführung dieses "
        f"Vertrags.",
        f"{nb[1]} Die Geheimhaltungspflicht besteht für fünf Jahre über das Vertragsende hinaus fort. Zeichnungen und "
        f"Unterlagen sind nach Vertragsende auf Verlangen zurückzugeben oder nachweislich zu vernichten."]))
    S.append(("Höhere Gewalt", [
        f"{nb[0]} Ereignisse höherer Gewalt, die eine Partei ohne eigenes Verschulden an der Erfüllung hindern (z. B. "
        f"Naturkatastrophen, Pandemien, behördliche Maßnahmen, Arbeitskämpfe in Drittbetrieben), befreien für die Dauer der "
        f"Störung und im Umfang ihrer Wirkung von den Leistungspflichten.",
        f"{nb[1]} Die betroffene Partei unterrichtet die andere unverzüglich und unternimmt alles Zumutbare, um die Auswirkungen "
        f"zu begrenzen."]))
    S.append(("Laufzeit und Kündigung", [
        f"{nb[0]} Der Vertrag tritt am {dd(c['gueltig_ab'])} in Kraft und läuft bis zum {dd(c['gueltig_bis'])}.",
        f"{nb[1]} Er verlängert sich jeweils um zwölf Monate, wenn er nicht mit einer Frist von sechs Monaten zum Ende der "
        f"Laufzeit schriftlich gekündigt wird.",
        f"{nb[2]} Das Recht zur außerordentlichen Kündigung aus wichtigem Grund bleibt unberührt. Ein wichtiger Grund liegt "
        f"insbesondere vor, wenn über das Vermögen der anderen Partei ein Insolvenzverfahren beantragt wird.",
        f"{nb[3]} Der {L} stellt nach Serienauslauf die Ersatzteilversorgung für {'15' if auto else '10'} Jahre zu dann "
        f"zu vereinbarenden Preisen sicher."]))
    court = f"{party(code)['city']}" if k_tpl else "Reutlingen"
    S.append(("Schlussbestimmungen", [
        f"{nb[0]} Änderungen und Ergänzungen dieses Vertrags bedürfen der Schriftform; dies gilt auch für die Aufhebung "
        f"des Schriftformerfordernisses. Die Textform (E-Mail) genügt nur für Lieferabrufe und Bestellungen.",
        f"{nb[1]} Es gilt das Recht der Bundesrepublik Deutschland unter Ausschluss des UN-Kaufrechts (CISG).",
        f"{nb[2]} Gerichtsstand ist {court}. " + ("Jede Partei kann auch am allgemeinen Gerichtsstand der anderen klagen."
                                                   if not k_tpl else "Der Besteller ist berechtigt, auch am Sitz des Lieferanten zu klagen."),
        f"{nb[3]} Sollte eine Bestimmung unwirksam sein oder werden, bleibt die Wirksamkeit der übrigen Bestimmungen unberührt. "
        f"Die Parteien ersetzen die unwirksame Bestimmung durch eine wirksame, die dem wirtschaftlichen Zweck am nächsten kommt."]))
    return S


def logistics_annex(c, S, lang="de"):
    cu = cust(c["partner"])
    auto = cu["branche"] == "automotive"
    if lang == "en":
        return [para("Annex 2 – Logistics", S["h2"]), tbl([
            ["Topic", "Agreement"],
            ["Call-offs", "Monthly Excel call-off by e-mail by the 20th of the previous month; firm month + 2 forecast months"],
            ["Packaging", "Returnable small load carriers (KLT 4147), max. 15 kg per box; VCI paper for steel parts"],
            ["Labels", "Odette/VDA 4902 label: part number, revision, quantity, batch, delivery note number"],
            ["Delivery", "DAP Brno (Incoterms® 2020); delivery window Mon–Thu 06:00–14:00; carrier arranged by supplier"],
            ["Documents", "Delivery note; certificate EN 10204 3.1 on request; first article inspection report for new parts"],
            ["Invoicing", "One invoice per delivery, VAT ID of both parties shown, intra-Community supply exempt from VAT"]],
            [35 * mm, 135 * mm], S, fs=8)]
    rows = [["Thema", "Vereinbarung"],
            ["Abrufverfahren", "Monatlicher Lieferabruf (Excel) per E-Mail bis zum 20. des Vormonats; Fixmonat + 2 Vorschaumonate"],
            ["Ladungsträger", "KLT 4147 / 6147 des Bestellers (Leergutkonto), max. 15 kg je Behälter" if auto else
             "Mehrweg-KLT des Lieferanten bzw. Einwegkarton, max. 15 kg je Packstück"],
            ["Korrosionsschutz", "VCI-Papier bzw. Ölfilm für Teile aus Automaten- und Vergütungsstahl"],
            ["Kennzeichnung", "Warenanhänger VDA 4902 (Odette) mit Teilenr., Index, Menge, Charge, Lieferscheinnr." if auto else
             "Etikett mit Teilenr., Index, Menge, Charge und Lieferscheinnr."],
            ["Anlieferung", f"Mo–Do 06:00–14:00 Uhr, Fr 06:00–11:00 Uhr; Spedition durch den Lieferanten"],
            ["Begleitpapiere", "Lieferschein; Abnahmeprüfzeugnis 3.1 auf Anforderung; Erstmusterprüfbericht bei Neuteilen"],
            ["Lieferperformance", "Zielwert Liefertreue ≥ 98 % (Menge und Termin), monatliche Auswertung durch den Besteller" if auto else
             "Zielwert Liefertreue ≥ 95 %"]]
    return [para("Anlage 2 – Logistikvereinbarung", S["h2"]), tbl(rows, [38 * mm, 132 * mm], S, fs=8)]


def head_parties(code, S, lang="de", k_tpl=False):
    p = party(code)
    kvp = [f"**{KV['name']}**", KV_ADDR, f"eingetragen im Handelsregister: {KV_REG}",
           f"USt-IdNr. {KV['ust']}", f"vertreten durch die Geschäftsführung"]
    cup = [f"**{p['name']}**", p["addr"], p["reg"], f"USt-IdNr. {p['ust']}" if p["land"] != "CH" else f"UID/MWST {p['ust']}",
           "vertreten durch die Geschäftsführung" if not p["name"].endswith("AG") else "vertreten durch den Vorstand"]
    if lang == "en":
        kvp = [f"**{KV['name']}**", KV_ADDR + ", Germany", f"registered with the commercial register: {KV_REG}",
               f"VAT ID {KV['ust']}", "represented by its managing directors"]
        cup = [f"**{p['name']}**", p["addr"], p["reg"], f"VAT ID {p['ust']}", "represented by its managing director"]
    first, second = (cup, kvp) if k_tpl else (kvp, cup)
    a = "– nachfolgend „Besteller“ –" if k_tpl else "– nachfolgend „Lieferant“ oder „K&V“ –"
    b = "– nachfolgend „Lieferant“ –" if k_tpl else "– nachfolgend „Kunde“ –"
    if lang == "en":
        a, b = "– hereinafter “Supplier” or “K&V” –", "– hereinafter “Buyer” –"
    st = S["c"]
    out_ = [para("zwischen" if lang == "de" else "between", st), sp(1)] + [para(x, st) for x in first] + \
           [para(a, S["s"] if False else st), sp(2), para("und" if lang == "de" else "and", st), sp(1)] + \
           [para(x, st) for x in second] + [para(b, st), sp(3)]
    return out_


def build_rv(d):
    c = d["row"]
    code = c["partner"]
    if code == "C10":
        return build_rv_en(d)
    k_tpl = code in CUSTOMER_TEMPLATE
    fam = "LibSerif" if k_tpl or hnum("rvfont", code, mod=2) else "LibSans"
    S = styles(fam, 9.4 if fam == "LibSans" else 10)
    p = party(code)
    title = "Rahmenliefervertrag" if k_tpl else "Rahmenvertrag über die Lieferung von Präzisionsdreh- und Frästeilen"
    story = []
    if k_tpl:
        story += [sp(8), para(p["name"].upper(), S["cb"]), para("Zentraleinkauf · Lieferantenmanagement", S["c"]), sp(10)]
    else:
        story += [sp(14)]
    story += [para(title, S["title"]),
              para(f"Vertrags-Nr. {c['vertrag_nr']}" + (f" · Lieferanten-Nr. beim Besteller {hnum('lnr', code, mod=90000) + 10000}" if k_tpl else ""), S["sub"]),
              sp(6)] + head_parties(code, S, "de", k_tpl)
    pre = (f"Der Lieferant fertigt seit vielen Jahren Präzisionsdreh- und -frästeile für die Zulieferindustrie und ist nach "
           f"IATF 16949 zertifiziert. Der {'Besteller' if k_tpl else 'Kunde'} bezieht vom Lieferanten "
           f"{', '.join(FAM_DE[f] for f in families(code))} für seine Serienfertigung. Zur Regelung der laufenden "
           f"Geschäftsbeziehung schließen die Parteien den folgenden Rahmenvertrag.")
    story += [para("Präambel" if not k_tpl else "Vorbemerkung", S["h"]), para(pre, S["j"])]
    for i, (t, ps) in enumerate(rv_sections(c), 1):
        head = f"§ {i} {t}" if not k_tpl else f"{i}. {t}"
        block = [para(head, S["h"])]
        for x in ps:
            if k_tpl:
                x = re.sub(r"^\((\d)\)", lambda m: f"{i}.{m.group(1)}", x)
            block.append(para(x, S["ind"]))
        story += block
    story.append(para(("§ " if not k_tpl else "") + f"{len(rv_sections(c)) + 1}{'' if not k_tpl else '.'} Anlagen", S["h"]))
    staffel = c["staffelpreise"] == "true"
    priced = c["gueltig_ab"] in contract_prices().get(code, {})
    story.append(para("Anlage 1 – " + ("Preisliste" + (" mit Staffelpreisen" if staffel else "") if priced else
                                        "Teileumfang (Preise gemäß jeweils gültigem Preisblatt)") +
                      "\nAnlage 2 – Logistikvereinbarung", S["n"]))
    signed = pd(c["unterzeichnet"])
    left = (KV["name"], "Reutlingen", signed, kv_people("RV", signed))
    right = (p["name"], p["city"], signed, cust_people(code, "RV"))
    if k_tpl:
        left, right = right, left
    story.append(sig_block(d, left, right, "de", S))
    # Anlage 1
    story += [PageBreak(), para("Anlage 1 – " + ("Preisliste" if priced else "Teileumfang"), S["h2"]),
              para(f"zum {title} {c['vertrag_nr']} vom {dd(c['unterzeichnet'])}", S["n"]), sp(2)]
    if priced:
        story.append(para(f"Preise in EUR je Stück, netto, gültig ab {dd(c['gueltig_ab'])}. " +
                          ("Grundpreis für Abrufpositionen ab 1.000 Stück; Staffelzuschläge gemäß § Staffelpreise." if staffel else ""), S["s"]))
        story += [sp(1), price_table(price_rows(code, c["gueltig_ab"], staffel=staffel), S)]
    else:
        arts = [a for a in items_of(code) if not a["serienstart"] or a["serienstart"] <= c["unterzeichnet"]]
        rows = [["Pos.", "K&V-Artikel", "Kunden-Teilenr.", "Index", "Bezeichnung", "Werkstoff", "Gewicht kg"]]
        for i, a in enumerate(arts, 1):
            rows.append([str(i * 10), a["artikel"], a["kunden_teilenr"], a["zeichnungsrevision"], a["bezeichnung"],
                         a["werkstoff"], docs.num(dec(a["gewicht_kg"]), 3)])
        story.append(para("Die Stückpreise ergeben sich aus dem jeweils gültigen, von beiden Parteien unterzeichneten "
                          "Preisblatt. Der Zeichnungsindex ist der zum Zeitpunkt der letzten Freigabe gültige.", S["s"]))
        story += [sp(1), price_table(rows, S)]
    story += [sp(6)] + logistics_annex(c, S)
    on, pg = deco(f"{title} {c['vertrag_nr']} · {KV['short']} / {p['short']}", c["vertrag_nr"], "de",
                  paraph=None if d["esign"] else [(f"{d['id']}kv", "#1F2F6B"), (f"{d['id']}cu", "#202020")],
                  header_party=p["name"] if k_tpl else "Kleinert & Vogt Präzisionsteile GmbH")
    return story, dict(on_page=on, page_numbers=pg, title=f"{title} {c['vertrag_nr']}", author=person("kv06")["name"],
                       margins=(20, 20, 20, 22))


def build_rv_en(d):
    c = d["row"]
    code = c["partner"]
    S = styles("DejaVu", 8.8)
    p = party(code)
    cu = cust(code)
    signed = pd(c["unterzeichnet"])
    story = [sp(12), para("Framework Supply Agreement", S["title"]), para(f"Agreement No. {c['vertrag_nr']}", S["sub"]), sp(5)]
    story += head_parties(code, S, "en")
    secs = [
        ("Subject matter", [
            "(1) This Agreement governs the supply by K&V to the Buyer of customer-specific CNC-turned and milled precision parts "
            f"({', '.join(FAM_EN[f] for f in families(code))}) manufactured to the Buyer's drawings (the “Parts”).",
            "(2) The Parts are listed in Annex 1 with K&V item number, the Buyer's part number and drawing revision. Further parts "
            "may be added by a price sheet or amendment signed by both parties."]),
        ("Call-offs and orders", [
            "(1) The Buyer sends a monthly call-off schedule as an Excel file by e-mail by the 20th of the preceding month. It "
            "contains the firm quantities for the following month and a non-binding forecast for two further months.",
            "(2) Quantities within the next six weeks are firm. The Buyer bears the cost of raw material procured for the "
            "following eight weeks in case of reductions.",
            "(3) K&V confirms each call-off within three working days."]),
        ("Prices", [
            "(1) The unit prices in Annex 1 are fixed prices in euros, net, DAP Brno (Incoterms® 2020).",
            "(2) Prices are reviewed once a year. Any change requires a written amendment or a price sheet signed by both "
            "parties; until then the existing prices continue to apply."]),
        ("Raw material costs", [
            "(1) The prices in Annex 1 include all raw material costs, including alloy, scrap and energy surcharges of K&V's "
            "material suppliers.",
            "(2) No separate material surcharge (MTZ) or other raw-material surcharge shall be invoiced. This applies "
            "irrespective of changes in market prices for steel, stainless steel, aluminium or brass during the term."]),
        ("Invoicing and payment", [
            "(1) K&V issues one invoice per delivery stating the call-off number, the Buyer's part number and the delivery note.",
            f"(2) Payment terms: {cu['zahlungsbedingung']} from the invoice date.",
            "(3) Deliveries are intra-Community supplies exempt from German VAT (§ 4 No. 1b UStG; Art. 138 VAT Directive). "
            f"The Buyer's VAT ID {p['ust']} shall be stated on every invoice; the Buyer shall notify any change immediately."]),
        ("Quality", [
            "(1) K&V maintains a quality management system certified to IATF 16949 and ISO 9001.",
            "(2) New parts and any change to parts, materials or processes require a first article inspection "
            "(VDA Volume 2 / PPAP Level 3) and the Buyer's written approval.",
            "(3) K&V ensures traceability to the heat of the raw material (inspection certificate 3.1 to EN 10204) and keeps "
            "quality records for 15 years."]),
        ("Warranty and liability", [
            "(1) The warranty period is 24 months from delivery. Complaints are handled using the 8D method; containment "
            "within 24 hours, full 8D report within 10 working days.",
            "(2) Liability is governed by statutory law. In case of slight negligence liability is limited to the typical, "
            "foreseeable damage; liability for injury to life, body or health remains unaffected.",
            "(3) K&V maintains product liability insurance of at least EUR 10 million per claim."]),
        ("Confidentiality", [
            "Each party shall keep confidential all drawings, specifications, prices and other non-public information "
            "received under this Agreement for the term and five years thereafter."]),
        ("Term and termination", [
            f"(1) This Agreement enters into force on {den(c['gueltig_ab'])} and runs until {den(c['gueltig_bis'])}.",
            "(2) It is extended by twelve months unless terminated in writing with six months' notice before expiry. The right "
            "to terminate for good cause remains unaffected."]),
        ("Final provisions", [
            "(1) Amendments require written form. E-mail is sufficient for call-offs and orders only.",
            "(2) This Agreement is governed by the laws of the Federal Republic of Germany, excluding the UN Convention on "
            "Contracts for the International Sale of Goods (CISG).",
            "(3) Place of jurisdiction is Stuttgart, Germany (Landgericht Stuttgart).",
            "(4) This Agreement is made in English. Should any provision be invalid, the remaining provisions remain valid."]),
    ]
    secs = brno_extend(secs, c, cu, p)
    story += [para("Preamble", S["h"]), para(
        "K&V manufactures precision parts for automotive and industrial customers. The Buyer assembles sensor modules and "
        "drive components in Brno and intends to source housings and shafts from K&V from July 2025. The parties therefore "
        "agree as follows.", S["j"])]
    for i, (t, ps) in enumerate(secs, 1):
        story.append(para(f"Section {i} {t}", S["h"]))
        story += [para(x, S["ind"]) for x in ps]
    story.append(para(f"Section {len(secs) + 1} Annexes", S["h"]))
    story.append(para("Annex 1 – Price list\nAnnex 2 – Logistics", S["n"]))
    story.append(sig_block(d, (KV["name"], "Reutlingen", signed, [(person("kv01")["name"], "Managing Director"),
                                                                   (person("kv07")["name"], "Key Account Manager")]),
                           (p["name"], "Brno", signed, [(p["gf"], p["gft"]), (p["ek"], p["ekt"])]), "en", S))
    story += [PageBreak(), para("Annex 1 – Price list", S["h2"]),
              para(f"to Framework Supply Agreement {c['vertrag_nr']} dated {den(c['unterzeichnet'])}. Prices in EUR per piece, net, "
                   f"valid from {den(c['gueltig_ab'])}.", S["n"]), sp(2),
              price_table(price_rows(code, c["gueltig_ab"], lang="en"), S), sp(6)] + logistics_annex(c, S, "en")
    on, pg = deco(f"Framework Supply Agreement {c['vertrag_nr']} · Kleinert & Vogt / Brno Precision", c["vertrag_nr"], "en",
                  paraph=None if d["esign"] else [(f"{d['id']}kv", "#1F2F6B"), (f"{d['id']}cu", "#202020")],
                  header_party="Kleinert & Vogt Präzisionsteile GmbH")
    return story, dict(on_page=on, page_numbers=pg, title=f"Framework Supply Agreement {c['vertrag_nr']}",
                       author=person("kv07")["name"], margins=(20, 20, 20, 22))


def brno_extend(secs, c, cu, p):
    """Bring the English framework agreement to the length and depth of the German ones."""
    add_after = {
        "Subject matter": [("Definitions", [
            "(1) “Call-off” means the monthly schedule sent by the Buyer containing firm quantities and forecasts.",
            "(2) “Firm period” means the period of six weeks following receipt of a call-off; quantities in this period are "
            "binding for both parties.",
            "(3) “Working day” means Monday to Friday except public holidays in Baden-Württemberg (for K&V) or the Czech "
            "Republic (for the Buyer).",
            "(4) “Special characteristics” means product characteristics marked as such on the Buyer's drawings."])],
        "Call-offs and orders": [("Forecasts and capacity", [
            "(1) The Buyer provides a rolling forecast for the next three months with each call-off and an annual volume "
            "forecast by 30 September for the following calendar year.",
            "(2) K&V reserves capacity for up to 120 % of the forecast annual volume. Quantities above this level are "
            "accepted subject to confirmation of capacity and delivery date.",
            "(3) Reductions of firm quantities require K&V's consent. If the forecast for any part falls by more than 30 % "
            "within six months, the parties shall agree on the handling of raw material and finished parts in stock."]),
            ("Delivery, packaging and transfer of risk", [
            "(1) Deliveries are made DAP Buyer's plant, Brno (Incoterms® 2020), by the forwarder appointed by K&V. Risk passes "
            "on delivery at the agreed place.",
            "(2) Each delivery is accompanied by a delivery note stating the Buyer's PO number, part number, drawing "
            "revision, quantity and batch number, and by a certificate of conformity.",
            "(3) Parts are packed in returnable containers (KLT) according to Annex 2 or, where agreed, in one-way cardboard "
            "boxes with corrosion protection. Parts of different part numbers shall not be mixed in one container.",
            "(4) Partial and early deliveries require the Buyer's consent; early deliveries of up to three working days are "
            "accepted without consent."]),
            ("Delays", [
            "(1) K&V shall notify the Buyer immediately of any expected delay, stating the reason and the expected new date.",
            "(2) In the event of a delay for which K&V is responsible, K&V shall bear the additional costs of express "
            "transport. Further claims are subject to Section “Warranty and liability”.",
            "(3) The Buyer's goods receipt hours are Monday to Friday, 6:00 to 14:00 CET."])],
        "Invoicing and payment": [("Incoming inspection and notice of defects", [
            "(1) The Buyer inspects deliveries for identity, quantity and visible transport damage. Obvious defects shall be "
            "notified within ten working days of receipt, hidden defects within ten working days of discovery.",
            "(2) Notices of defects are sent by e-mail to K&V's quality department and the key account manager stating the "
            "part number, delivery note, quantity and description of the defect.",
            "(3) Shortages are confirmed by the Buyer's goods receipt record; K&V issues a credit note or delivers the "
            "missing quantity at the Buyer's choice."])],
        "Quality": [("Changes", [
            "(1) Changes to materials, processes, production site or sub-suppliers for special processes require six "
            "months' written notice and the Buyer's prior written approval.",
            "(2) Drawing changes requested by the Buyer become effective once K&V has confirmed the delivery date and any "
            "price adjustment in writing."]),
            ("Tools and gauges", [
            "(1) Part-specific tools, fixtures and gauges paid for by the Buyer are the Buyer's property. K&V marks them "
            "accordingly, keeps them with due care and uses them only for the Buyer's parts.",
            "(2) Maintenance and replacement due to normal wear are at K&V's expense; replacement due to drawing changes "
            "is at the Buyer's expense."]),
            ("Spare parts", [
            "K&V shall supply spare parts for ten years after the end of series production at prices to be agreed. Six "
            "months before discontinuing a part, K&V offers the Buyer a last-time buy."])],
        "Confidentiality": [("Compliance", [
            "(1) K&V confirms compliance with Regulation (EC) No 1907/2006 (REACH) and Directive 2011/65/EU (RoHS) for the "
            "Parts and informs the Buyer if a part contains a substance of very high concern above 0.1 % by weight.",
            "(2) Both parties comply with applicable export control and sanctions regulations and with the laws against "
            "corruption. K&V provides a conflict minerals report (CMRT) once a year on request.",
            "(3) Personal data exchanged under this Agreement (contact data of employees) is processed in accordance with "
            "the GDPR and only for the performance of this Agreement."]),
            ("Force majeure", [
            "Neither party is liable for failure to perform caused by events beyond its reasonable control (natural "
            "disasters, war, epidemics, strikes not limited to the affected party, official orders, interruption of energy "
            "supply). The affected party shall notify the other party without delay and use reasonable efforts to "
            "minimise the effects. If the impediment lasts more than three months, either party may terminate the "
            "affected call-offs."]),
            ("Assignment and subcontracting", [
            "(1) Neither party may assign rights or obligations under this Agreement without the other party's written "
            "consent, which shall not be unreasonably withheld.",
            "(2) K&V may subcontract heat treatment, surface treatment and similar special processes to the "
            "sub-suppliers approved by the Buyer."]),
            ("Notices", [
            f"Notices under this Agreement shall be given in writing to the addresses stated above; operational "
            f"communication (call-offs, order confirmations, complaints) may be by e-mail. Contact persons are listed in "
            f"Annex 2."])],
    }
    out = []
    for t, ps in secs:
        out.append((t, ps))
        out += add_after.get(t, [])
    return out


# ---------------------------------------------------------------- amendment (Nachtrag)
def build_nt(d):
    c = d["row"]
    code = c["partner"]
    C = _contracts()
    rv = C[c["bezug"]]
    k_tpl = code in CUSTOMER_TEMPLATE
    S = styles("LibSerif" if k_tpl else "LibSans", 10 if k_tpl else 9.4)
    p = party(code)
    n = c["vertrag_nr"].rsplit("-N", 1)[1]
    signed = pd(c["unterzeichnet"])
    K = "Besteller" if k_tpl else "Kunde"
    story = [sp(12), para(f"Nachtrag Nr. {n}", S["title"]),
             para(f"zum Rahmen{'liefer' if k_tpl else ''}vertrag {rv['vertrag_nr']} vom {dd(rv['unterzeichnet'])}", S["sub"]),
             sp(5)] + head_parties(code, S, "de", k_tpl)
    paras = []
    v = c["gueltig_ab"]
    nr = c["vertrag_nr"]
    annex = None
    if nr == "RV-2022-011-N3":
        old = "2025-01-01"
        paras = [("Vorbemerkung", [f"Die Parteien haben am {dd(rv['unterzeichnet'])} den Rahmenliefervertrag {rv['vertrag_nr']} "
                                   f"geschlossen. Im Rahmen der jährlichen Preisüberprüfung für 2025 (Ziffer 5 des Vertrags) haben "
                                   f"sie sich auf eine Preisanpassung verständigt. Dies vorausgeschickt, vereinbaren die Parteien:"]),
                 ("Preisanpassung", [f"1.1 Die Stückpreise sämtlicher Vertragsteile werden mit Wirkung ab {dd(v)} um 3,5 % "
                                     f"angehoben. Die neuen Preise ergeben sich aus der Anlage zu diesem Nachtrag; sie ersetzen "
                                     f"das bisherige Preisblatt.",
                                     "1.2 Maßgeblich ist das Lieferdatum. Lieferungen bis einschließlich 31.01.2025 werden zu den "
                                     "bisherigen Preisen berechnet.",
                                     "1.3 Ein Materialteuerungszuschlag wird weiterhin nicht berechnet (Ziffer 6 des Vertrags bleibt unberührt)."]),
                 ("Jahresbonus", ["2.1 Die Bonusregelung des Vertrags (2 % ab 7 Mio. € Nettoumsatz) gilt unverändert fort."]),
                 ("Übrige Bestimmungen", ["3.1 Im Übrigen bleiben die Bestimmungen des Rahmenliefervertrags und seiner bisherigen "
                                          "Nachträge unverändert in Kraft.",
                                          f"3.2 Dieser Nachtrag tritt am {dd(v)} in Kraft und endet mit dem Rahmenliefervertrag ({dd(c['gueltig_bis'])})."])]
        annex = (old, v, None)
    elif nr == "RV-2022-011-N4":
        old = "2025-02-01"
        gu = [f for f in V.facturas_venta if f["kunde"] == "C1" and f["grund"].startswith("Jahresbonus")]
        g = gu[0] if gu else None
        rev = dec(cust("C1")["umsatz_2025_netto"])
        paras = [("Vorbemerkung", [f"Die Parteien haben im Jahresgespräch am 21.01.2026 die Preise für 2026 und die Abrechnung "
                                   f"des Jahresbonus 2025 verhandelt. Dies vorausgeschickt, vereinbaren die Parteien zum "
                                   f"Rahmenliefervertrag {rv['vertrag_nr']}:"]),
                 ("Preisanpassung 2026", [f"1.1 Die Stückpreise sämtlicher Vertragsteile werden mit Wirkung ab {dd(v)} um 2,0 % "
                                          f"angehoben. Die neuen Preise ergeben sich aus der Anlage zu diesem Nachtrag.",
                                          "1.2 Maßgeblich ist das Lieferdatum."]),
                 ("Jahresbonus 2025", [f"2.1 Der Nettoumsatz des Bestellers mit dem Lieferanten im Kalenderjahr 2025 beträgt "
                                       f"{de(rev)} € und überschreitet die Schwelle von 7 Mio. €.",
                                       f"2.2 Der Lieferant gewährt hierauf den vertraglichen Jahresbonus von 2 %, das sind "
                                       f"{de(dec(g['netto']) if g else rev * Decimal('0.02'))} € netto. Die Abrechnung erfolgt bis "
                                       f"15.02.2026 durch Gutschrift, die mit offenen Rechnungen verrechnet wird."]),
                 ("Übrige Bestimmungen", ["3.1 Im Übrigen bleiben die Bestimmungen des Rahmenliefervertrags und seiner Nachträge "
                                          "unverändert in Kraft."])]
        annex = (old, v, None)
    elif nr == "RV-2023-002-N2":
        old = "2025-01-01"
        vg = [a for a, p_ in contract_prices()["C2"].get(v, {}).items()]
        paras = [("Vorbemerkung", [f"Die Parteien haben am {dd(rv['unterzeichnet'])} den Rahmenliefervertrag {rv['vertrag_nr']} "
                                   f"geschlossen. Die Preise für 2025 wurden am 20.01.2025 unverändert bestätigt. Der Besteller "
                                   f"beabsichtigt, die Ventilgehäuse-Baureihen ab dem zweiten Quartal 2025 vollständig beim "
                                   f"Lieferanten zu beziehen (Single Sourcing). Im Gegenzug gewährt der Lieferant einen Preisnachlass. "
                                   f"Dies vorausgeschickt, vereinbaren die Parteien:"]),
                 ("Mengenzusage", ["1.1 Der Besteller bezieht ab 01.04.2025 seinen gesamten Bedarf an den in der Anlage genannten "
                                   "Ventilgehäusen beim Lieferanten und ruft diese über das bestehende Lieferabrufverfahren ab.",
                                   "1.2 Die Vorschaumengen der Lieferabrufe werden mindestens quartalsweise aktualisiert."]),
                 ("Preisnachlass", [f"2.1 Die Stückpreise aller Ventilgehäuse (Artikelnummern KV-VG-…) werden mit Wirkung ab "
                                    f"{dd(v)} um 4 % gesenkt. Die neuen Preise ergeben sich aus der Anlage zu diesem Nachtrag.",
                                    "2.2 Maßgeblich ist das Lieferdatum. Die Preise für Wellen und Bolzen bleiben unverändert.",
                                    "2.3 Die neuen Preise gelten bis zur nächsten Preisvereinbarung, längstens bis zum Ende der "
                                    "Vertragslaufzeit."]),
                 ("Übrige Bestimmungen", ["3.1 Im Übrigen bleiben die Bestimmungen des Rahmenliefervertrags unverändert in Kraft.",
                                          f"3.2 Dieser Nachtrag tritt mit Unterzeichnung in Kraft; die Preisänderung gilt ab {dd(v)}."])]
        annex = (old, v, vg)
    else:
        bis = dd(c["gueltig_bis"])
        old_end = dd(rv["gueltig_bis"])
        txt = c["inhalt"]
        prices_kept = "unveränderten Preisen" in txt or "Preise 2026 bleiben" in txt
        paras = [("Vorbemerkung", [f"Die Parteien haben am {dd(rv['unterzeichnet'])} den Rahmen{'liefer' if k_tpl else ''}vertrag "
                                   f"{rv['vertrag_nr']} geschlossen, der am {old_end} endet. Sie wollen die Zusammenarbeit fortsetzen "
                                   f"und vereinbaren Folgendes:"]),
                 ("Verlängerung", [f"1.1 Die Laufzeit des Vertrags wird bis zum {bis} verlängert.",
                                   "1.2 Die Verlängerungsklausel des Vertrags (stillschweigende Verlängerung um jeweils zwölf "
                                   "Monate) gilt für die neue Laufzeit entsprechend."]),
                 ("Preise", ["2.1 " + ("Die zuletzt vereinbarten Preise (Preisblatt bzw. Anlage zum letzten Nachtrag) gelten "
                                       "unverändert fort." if prices_kept or True else ""),
                             "2.2 Die jährliche Preisüberprüfung bleibt unberührt."]),
                 ("Übrige Bestimmungen", ["3.1 Im Übrigen bleiben alle Bestimmungen des Vertrags unverändert in Kraft.",
                                          f"3.2 Dieser Nachtrag tritt am {dd(v)} in Kraft."])]
    for i, (t, ps) in enumerate(paras):
        story.append(para(f"{t}" if i == 0 else f"{i}. {t}", S["h"]))
        story += [para(x, S["ind"] if i else S["j"]) for x in ps]
    left = (KV["name"], "Reutlingen", signed, kv_people("NT", signed))
    right = (p["name"], p["city"], signed, cust_people(code, "NT"))
    if k_tpl:
        left, right = right, left
    story.append(sig_block(d, left, right, "de", S))
    if annex:
        old, new, arts = annex
        story += [PageBreak(), para(f"Anlage zu Nachtrag Nr. {n} – Preisliste gültig ab {dd(new)}", S["h2"]),
                  para(f"Rahmenliefervertrag {rv['vertrag_nr']} · Preise in EUR je Stück, netto, {('DAP Werk ' + p['city'])}", S["s"]),
                  sp(2), price_table(price_rows(code, new, arts=arts, old_day=old), S)]
        if nr == "RV-2023-002-N2":
            story += [sp(3), para("Nicht aufgeführte Vertragsteile (Wellen und Bolzen) bleiben preislich unverändert.", S["s"])]
    on, pg = deco(f"Nachtrag Nr. {n} zum Vertrag {rv['vertrag_nr']} · {p['short']}", nr, "de",
                  paraph=None if d["esign"] else [(f"{d['id']}kv", "#1F2F6B"), (f"{d['id']}cu", "#202020")],
                  header_party=p["name"] if k_tpl else "Kleinert & Vogt Präzisionsteile GmbH")
    return story, dict(on_page=on, page_numbers=pg, title=f"Nachtrag {n} {rv['vertrag_nr']}", author=person("kv06")["name"],
                       margins=(20, 20, 20, 22))


# ---------------------------------------------------------------- quality agreement (QSV)
def build_qsv(d):
    c = d["row"]
    code = c["partner"]
    cu = cust(code)
    p = party(code)
    auto = cu["branche"] == "automotive"
    S = styles("LibSans" if not auto else "LibSerif", 9.3 if not auto else 9.8)
    K = "Kunde"
    signed = pd(c["unterzeichnet"])
    from . import vtr_qsv
    secs = vtr_qsv.sections(c, auto)
    story = [sp(12), para("Qualitätssicherungsvereinbarung", S["title"]), para(f"QSV-Nr. {c['vertrag_nr']}", S["sub"]), sp(4)]
    story += head_parties(code, S, "de", False)
    story += vtr_qsv.toc(secs, para, S, sp)
    story += [para("Präambel", S["h"]), para(
        "Ziel der Parteien ist die Null-Fehler-Strategie. Diese Vereinbarung beschreibt die technischen und organisatorischen "
        "Rahmenbedingungen, die dafür erforderlich sind.", S["j"])]
    for i, (t, ps) in enumerate(secs, 1):
        story.append(para(f"§ {i} {t}", S["h"]))
        story += [para(x, S["ind"]) for x in ps]
    left = (KV["name"], "Reutlingen", signed, kv_people("QSV", signed))
    right = (p["name"], p["city"], signed, cust_people(code, "QSV"))
    story.append(para(f"§ {len(secs) + 1} Anlagen", S["h"]))
    story.append(para("Anlage 1 – Ansprechpartner und Eskalationsmatrix\nAnlage 2 – Fristen im Reklamationsfall\n"
                      "Anlage 3 – Vorlagestufen und Vorlageumfang\nAnlage 4 – Teileumfang und besondere Merkmale\n"
                      "Anlage 5 – Pauschalen bei Qualitätsmängeln\nAnlage 6 – Kennzeichnung der Ladeeinheiten\n"
                      "Anlage 7 – Zugelassene Unterlieferanten für Spezialprozesse\nAnlage 8 – Mindestinhalt des Produktionslenkungsplans\n"
                      + ("Anlage 9 – Übersicht kundenspezifischer Anforderungen (CSR)" if auto else
                         "Anlage 9 – Anforderungen an Zulieferer nach MDR und ISO 13485"), S["n"]))
    story.append(sig_block(d, left, right, "de", S))
    story += vtr_qsv.annexes(c, auto, items_of(code), para, lambda rows, w, S_: tbl(rows, [x * mm for x in w], S_, fs=7.8),
                             sp, S, PageBreak)
    on, pg = deco(f"Qualitätssicherungsvereinbarung {c['vertrag_nr']} · {p['short']}", c["vertrag_nr"], "de",
                  paraph=None if d["esign"] else [(f"{d['id']}kv", "#1F2F6B"), (f"{d['id']}cu", "#202020")],
                  header_party="Kleinert & Vogt Präzisionsteile GmbH")
    return story, dict(on_page=on, page_numbers=pg, title=f"QSV {c['vertrag_nr']}", author=person("kv10")["name"],
                       margins=(20, 20, 20, 22))


# ---------------------------------------------------------------- price sheet (Preisblatt)
def build_pb(d):
    rv = d["row"]
    code = d["code"]
    p = party(code)
    S = styles("LibSans", 8.6)
    signed = pd(d["date"])
    v = d["valid"]
    tf = pd(d["title_from"])
    per = contract_prices()[code]
    staffel = staffel_of(code)
    arts = sorted(per[v]) if d.get("only_new") else None
    kam = cust(code)["key_account"]
    kamp = person(kam) if kam and kam.startswith("kv") else person("kv06")
    title = ("Preisblatt – Ergänzung" if d.get("only_new") else f"Preisblatt {tf.year}")
    cu = cust(code)
    story = [base.head_row(base.cust_addr_lines(code, f"z. Hd. {p['ek']}"),
                           [("Datum", dd(signed)), ("Ihr Ansprechpartner", kamp["name"]), ("Telefon", kamp["tel"]),
                            ("E-Mail", kamp["email"]), ("Kunden-Nr.", cu["sap_code"]), ("Vertrag", rv["vertrag_nr"])],
                           info_w=(24 * mm, 52 * mm)),
             sp(8), para(f"{title} zum Rahmenvertrag {rv['vertrag_nr']} vom {dd(rv['unterzeichnet'])}", S["h2"])]
    intro = (f"Die nachstehenden Preise gelten für Lieferungen ab dem {dd(tf)} (Lieferdatum) und ersetzen das bisherige "
             f"Preisblatt. Preise in EUR je Stück, netto zzgl. gesetzlicher USt., Lieferbedingung gemäß Rahmenvertrag.")
    if d.get("only_new"):
        intro = (f"Folgende Teilenummer(n) werden mit Wirkung ab {dd(tf)} in den Vertragsumfang aufgenommen. Die übrigen Preise "
                 f"gelten unverändert.")
    if code == "C2" and v == "2025-01-01":
        intro = ("Wie im Gespräch vom 20.01.2025 vereinbart, bleiben die Preise für 2025 gegenüber 2024 unverändert. Zur "
                 "Dokumentation bestätigen wir die ab 01.01.2025 gültigen Stückpreise. Preise in EUR je Stück, netto.")
    if staffel:
        intro += " Staffelzuschläge je Abrufposition gemäß Rahmenvertrag (500–999 Stk + 6 %, unter 500 Stk + 12 %)."
    story += [para(intro, S["j"]), sp(2), price_table(price_rows(code, v, arts=arts, staffel=staffel), S, fs=7)]
    story += [sp(4), para("Alle übrigen Bestimmungen des Rahmenvertrags und seiner Nachträge bleiben unberührt. Bitte senden Sie "
                          "uns ein gegengezeichnetes Exemplar zurück.", S["n"])]
    left = (KV["name"], "Reutlingen", signed, [(person("kv06")["name"], "Leiterin Vertrieb")] +
            ([(kamp["name"], "Key Account Manager")] if kamp["key"] != "kv06" else []))
    right = (p["name"], p["city"], signed + TD(days=2 + hnum("pbcs", d["id"], mod=8)), cust_people(code, "PB"))
    story.append(sig_block(d, left, right, "de", S))
    on = kv_page(title_right=title)

    def _on(c, doc):
        on(c, doc)
        c.setFont("Helvetica", 7)
        c.drawRightString(doc.pagesize[0] - 18 * mm, 23 * mm, f"Seite {doc.page}")
    return story, dict(on_page=_on, title=f"{title} {p['short']}", author=person("kv06")["name"], margins=(20, 18, 50, 28))


# ---------------------------------------------------------------- build / write
BUILDERS = {"RV": build_rv, "NT": build_nt, "QSV": build_qsv, "PB": build_pb}


@lru_cache(None)
def _built(doc_id):
    d = [x for x in documents() if x["id"] == doc_id][0]
    story, kw = BUILDERS[d["kind"]](d)
    when = pd(d["date"])
    data, pages = pdf_bytes(story, scan_seed=("kv02vtr", doc_id) if d["scan"] else None, when=when + TD(days=3), **kw)
    return d, data, pages


def contract_attachment(vertrag_nr):
    d, data, _ = _built(vertrag_nr)
    return d["filename"], data, "application/pdf"


def price_sheet_attachment(vertrag_nr, gueltig_ab):
    d, data, _ = _built(f"{vertrag_nr}/PB-{gueltig_ab}")
    return d["filename"], data, "application/pdf"


SAMPLE_IDS = ["RV-2022-011", "RV-2022-011-N3", "RV-2023-002-N2", "RV-2025-007", "RV-2024-003", "QSV-2024-001",
              "RV-2025-009", "RV-2023-031", "RV-2023-031/PB-2026-01-01", "RV-2023-015-N1"]


def write_template():
    """K&V's blank contract template (Word), kept in the same library."""
    p = out("vertraege", "_Vorlagen", "Vorlage Rahmenvertrag K&V Stand 2024.docx")
    c = {"vertrag_nr": "RV-JJJJ-NNN", "partner": "C8", "mtz_klausel": "ausgeschlossen", "staffelpreise": "true",
         "bonus_pct": "", "gueltig_ab": "2025-01-01", "gueltig_bis": "2027-12-31"}
    blocks = [("h1", "Rahmenvertrag über die Lieferung von Präzisionsdreh- und Frästeilen"),
              ("meta", "Vorlage Vertrieb · Stand 03/2024 · freigegeben durch Geschäftsführung · Platzhalter in [eckigen Klammern]"),
              ("p", "zwischen Kleinert & Vogt Präzisionsteile GmbH, Max-Planck-Straße 22, 72766 Reutlingen – nachfolgend "
                    "„Lieferant“ – und [Firma, Anschrift, Registergericht] – nachfolgend „Kunde“ –")]
    for i, (t, ps) in enumerate(rv_sections(c), 1):
        blocks.append(("h2", f"§ {i} {t}"))
        for x in ps:
            x = x.replace(cust("C8")["zahlungsbedingung"], "[Zahlungsbedingung]").replace("01.01.2025", "[Beginn]") \
                .replace("31.12.2027", "[Ende]")
            blocks.append(("p", x))
    blocks.append(("p", "Hinweis Vertrieb: § Materialteuerungszuschlag je nach Verhandlungsergebnis wählen "
                        "(Variante A: zulässig mit Basis LZ 1.4305; Variante B: ausgeschlossen). Rücksprache mit Einkauf (T. Becker)."))
    docs.docx(p, blocks, title="Vorlage Rahmenvertrag", author=person("kv06")["name"], when=dt.datetime(2024, 3, 14, 10, 20))
    register("contratos", vertrag_nr="", dokument="Vorlage", typ="Vorlage (leer)", partner="", datum="2024-03-14",
             gueltig_ab="", seiten="", gescannt=False, ruta=rel(p))
    return 1


def run():
    ds = documents()
    if base.SAMPLE:
        ds = [d for d in ds if d["id"] in SAMPLE_IDS]
    n, pages = 0, 0
    for d in ds:
        _, data, pg = _built(d["id"])
        path = out("vertraege", d["folder"], d["filename"])
        docs.write_bytes(path, data)
        n += 1
        pages += pg
        register("contratos", vertrag_nr=d["nr"], dokument={"PB": "Preisblatt", "RV": "Vertrag", "NT": "Nachtrag",
                                                             "QSV": "QSV"}[d["kind"]],
                 typ=d["row"]["typ"] if d["kind"] != "PB" else "Preisblatt", partner=d["code"], datum=d["date"],
                 gueltig_ab=d["valid"], seiten=pg, gescannt=d["scan"], ruta=rel(path))
    n += write_template()
    return {"dateien": n, "seiten_pdf": pages}
