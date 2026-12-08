"""Intercompany invoices, credit notes and interest notes as PDF.

Sweden (SE) and the parent (NG) invoice from Fortnox: Fortnox's invoice layout, Swedish with English captions.
Germany invoices Spain from SAP (German/English). Every figure comes from intercompany.csv and its lines."""
import datetime as dt
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import Spacer, Table, TableStyle, KeepTogether

from .base import (D, V, CO, IC_LINES, n_sv, n_de, n_en, d_sv, d_de, R, q, Z, addr_lines, ic_name, EXTRA, person,
                   CLAUDIA, CARMEN, AMY, PER, MARIA, KARIN)

S = D.styles(8.3, "Helvetica")
NAVY = colors.HexColor("#1B3A5C")

BUYER_REF = {"DE": CLAUDIA["name"], "ES": CARMEN["name"], "UK": AMY["name"], "SE": PER["name"]}
VAT_TEXT = {
    "eu": "Gemenskapsintern leverans av varor, momsfri (art. 138 direktiv 2006/112/EG). Omvänd skattskyldighet: köparen redovisar momsen. / Intra-Community supply of goods, exempt; reverse charge applies.",
    "export": "Export av varor till land utanför EU, momsfri. / Export of goods outside the EU, zero-rated. Import VAT accounted for by the buyer (postponed VAT accounting).",
    "eu_service": "Omvänd betalningsskyldighet, art. 196 direktiv 2006/112/EG. / Reverse charge, Article 196 Council Directive 2006/112/EC.",
    "export_service": "Tjänsten omsätts utomlands, köparen är betalningsskyldig (reverse charge). / Outside the scope of Swedish VAT: reverse charge applies in the UK.",
    "dom": "",
    "dom_error": "",
}


def _order_refs(x):
    r = R("order", x["id"])
    return dict(order=f"KO-26-{r.randint(1200, 4800)}", delivery=f"FS-{r.randint(310000, 389999)}",
                cmr=f"{r.randint(1000000, 9999999)}", pallets=r.randint(4, 22), weight=r.randint(1800, 14500))


def _footer_fortnox(co):
    c = CO[co]
    def draw(canv, doc):
        canv.saveState()
        y = 18 * mm
        canv.setStrokeColor(colors.HexColor("#B0B0B0"))
        canv.line(18 * mm, y + 9 * mm, 192 * mm, y + 9 * mm)
        canv.setFont("Helvetica-Bold", 6.6)
        cols = [("Adress", [c["name"], c["street"], f"{c['zip']} {c['city']}", "Sverige"]),
                ("Telefon / E-post", [c["phone"], "ekonomi@lindqvistgroup.se", "www.lindqvistgroup.se"]),
                ("Bankgiro / IBAN", [f"Bankgiro {c['bankgiro']}", f"IBAN {c['iban']}", f"BIC {c['bic']}", c["bank"]]),
                ("Organisationsnr / Momsreg.nr", [c["orgnr"], c["vat"], "Godkänd för F-skatt", "Styrelsens säte: Göteborg"])]
        for i, (h, lines) in enumerate(cols):
            x = 18 * mm + i * 44 * mm
            canv.setFont("Helvetica-Bold", 6.6)
            canv.setFillColor(colors.HexColor("#333333"))
            canv.drawString(x, y + 6 * mm, D.safe(h))
            canv.setFont("Helvetica", 6.6)
            for k, t in enumerate(lines):
                canv.drawString(x, y + 3.2 * mm - k * 2.9 * mm, D.safe(t))
        canv.restoreState()
    return draw


from reportlab.lib.styles import ParagraphStyle
LOGO1 = ParagraphStyle("lg1", parent=S["h1"], textColor=NAVY, fontSize=17)
LOGO2 = ParagraphStyle("lg2", parent=S["s"], textColor=NAVY)
DE_TXT = {"Cylinder ISO 15552 Ø63x200": "Normzylinder ISO 15552 Ø63x200", "Ventil 5/2 G1/4 24VDC": "Magnetventil 5/2 G1/4 24VDC",
          "FRL-enhet G1/2": "Wartungseinheit G1/2", "Snabbkoppling 8mm (10-p)": "Steckverschraubung 8 mm (VE 10)",
          "PU-slang 8x6 50m": "PU-Schlauch 8x6 50 m", "Kompakt cylinder Ø32x50": "Kompaktzylinder Ø32x50"}


def _logo(co):
    t = Table([[D.P("LINDQVIST", LOGO1, S), D.P("NORDIC GROUP" if co == "NG" else "SVERIGE", LOGO2, S)]],
              colWidths=[52 * mm, 40 * mm])
    t.setStyle(TableStyle([("TEXTCOLOR", (0, 0), (-1, -1), NAVY), ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    return t


def _with_stamp(draw, stamp):
    if not stamp:
        return draw

    def f(canv, doc):
        draw(canv, doc)
        if doc.page == 1:
            canv.saveState()
            r = R("stamp", stamp[0], stamp[1])
            canv.translate(24 * mm, 104 * mm)
            canv.rotate(r.uniform(-9, 6))
            canv.setStrokeColor(colors.HexColor("#2747A0"))
            canv.setFillColor(colors.HexColor("#2747A0"))
            canv.setLineWidth(1.3)
            canv.roundRect(0, 0, 58 * mm, 19 * mm, 3)
            canv.setFont("Helvetica-Bold", 10)
            canv.drawCentredString(29 * mm, 13 * mm, "LINDQVIST IBERICA S.L.")
            canv.setFont("Helvetica", 8)
            canv.drawCentredString(29 * mm, 8.2 * mm, "REGISTRADO  " + stamp[0])
            canv.drawCentredString(29 * mm, 3.4 * mm, "Asiento n.º " + stamp[1])
            canv.setFont("Helvetica-Oblique", 9)
            canv.setFillColor(colors.HexColor("#1A1A1A"))
            canv.drawString(62 * mm, 6 * mm, stamp[2])
            canv.restoreState()
    return f


def fortnox_invoice(x, path, stamp=None):
    """One intercompany document issued from Fortnox (SE goods/credit notes, NG fees and interest notes)."""
    seller, buyer = x["seller"], x["buyer"]
    ccy = x["ccy"]
    nf = n_sv
    kind = x["kind"]
    title = {"goods": "FAKTURA / INVOICE", "credit": "KREDITFAKTURA / CREDIT NOTE", "fee": "FAKTURA / INVOICE",
             "interest": "RÄNTEFAKTURA / INTEREST NOTE"}[kind]
    cust_no = {"DE": "90020", "ES": "90030", "UK": "90040", "SE": "90010"}[buyer]
    bco = CO[buyer]
    story = []
    head = Table([[_logo(seller), D.P(title, "h2", S)]], colWidths=[110 * mm, 64 * mm])
    head.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    story += [head, Spacer(1, 6 * mm)]
    info = [("Fakturadatum / Invoice date", d_sv(x["date"])), ("Fakturanummer / Invoice no.", x["number"]),
            ("Kundnummer / Customer no.", cust_no),
            ("Förfallodatum / Due date", d_sv(x["due"]) if kind != "credit" else "-"),
            ("Er VAT-nr / Your VAT no.", bco["vat"])]
    if kind == "credit" and x["ref"]:
        orig = next(o for o in V.IC if o["id"] == x["ref"])
        info.insert(2, ("Avser faktura / Refers to invoice", f"{orig['number']} ({d_sv(orig['date'])})"))
    adr = "\n".join(["Fakturaadress / Invoice address", ""] + addr_lines(buyer))
    blk = Table([[D.P(adr, "n", S), D.kv_table(info, [44 * mm, 36 * mm], font_size=7.8, S=S)]], colWidths=[94 * mm, 80 * mm])
    blk.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    story += [blk, Spacer(1, 5 * mm)]
    oref = _order_refs(x)
    ours = person("lq04")["name"] if seller == "NG" else EXTRA["se_order"][0]
    terms = {"goods": "60 dagar netto / 60 days net", "credit": "-", "fee": "30 dagar netto / 30 days net",
             "interest": "30 dagar netto / 30 days net"}[kind]
    refs = [["Er referens / Your ref.", BUYER_REF[buyer], "Vår referens / Our ref.", ours],
            ["Betalningsvillkor / Terms", terms, "Dröjsmålsränta / Late interest", "8 % + referensränta"]]
    if kind in ("goods", "credit"):
        refs.append(["Leveransvillkor / Incoterms", "FCA Göteborg (Incoterms 2020)", "Ordernr / Order no.", oref["order"]])
        refs.append(["Följesedel / Delivery note", oref["delivery"], "Transport", f"Hisingen Åkeri, CMR {oref['cmr']}"])
    rt = D.table(refs, [36 * mm, 51 * mm, 38 * mm, 49 * mm], header=False, font_size=7.4, S=S, grid=False)
    story += [rt, Spacer(1, 4 * mm)]
    rows = [["Art.nr", "Benämning / Description", "Antal", "Enh", "À-pris", f"Belopp {ccy}"]]
    if kind in ("goods", "credit"):
        for l in IC_LINES[x["id"]]:
            rows.append([l["sku"], l["description"], nf(l["qty"], 0), "st", nf(l["unit_price"]), nf(l["amount"])])
        if kind == "goods":
            rows.append(["", f"Kolli: {oref['pallets']} pall, bruttovikt {nf(oref['weight'], 0)} kg", "", "", "", ""])
    elif kind == "fee":
        mon = dt.date.fromisoformat(x["period"] + "-01")
        txt = (f"Management fee {V.MAN_SV[mon.month]} {mon.year} enligt Management Services Agreement 2023-06-01, "
               f"bilaga 1 / Management fee {V.MESES_EN[mon.month]} {mon.year} as per MSA, Annex 1")
        rows.append(["MGMT-FEE", txt, "1", "st", nf(x["net"]), nf(x["net"])])
    else:
        a, b = x["period"].split("..")
        rows.append(["RÄNTA", f"Ränta koncernlån / Interest on intra-group loan, {a} - {b}", "1", "st", nf(x["net"]), nf(x["net"])])
        rows.append(["", "Beräkning / Calculation: " + x["note"].replace("x", "×").split("(")[0].strip(), "", "", "", ""])
    t = D.table(rows, [24 * mm, 84 * mm, 14 * mm, 9 * mm, 20 * mm, 23 * mm], right=(2, 4, 5), font_size=7.4, S=S,
                zebra=True, header_bg="#DCE4EE")
    story += [t, Spacer(1, 4 * mm)]
    vat_rate = "25 %" if x["vat"] else "0 %"
    tot = [["Belopp exkl. moms / Net amount", f"{nf(x['net'])} {ccy}"], [f"Moms / VAT {vat_rate}", f"{nf(x['vat'])} {ccy}"],
           ["ATT BETALA / TOTAL" if kind != "credit" else "ATT ERHÅLLA / TO BE CREDITED", f"{nf(x['total'])} {ccy}"]]
    tt = D.table(tot, [55 * mm, 35 * mm], header=False, right=(1,), font_size=8.4, S=S, grid=False, bold_rows=(-1,))
    wrap = Table([[Spacer(1, 1), tt]], colWidths=[84 * mm, 90 * mm])
    story += [wrap, Spacer(1, 4 * mm)]
    note = VAT_TEXT.get(x["vat_note"], "")
    if note:
        story.append(D.P(note, "s", S))
    story.append(D.P(f"Säljarens VAT-nr / Seller's VAT no.: {CO[seller]['vat']}   ·   Köparens VAT-nr / Buyer's VAT no.: {bco['vat']}", "s", S))
    if kind != "credit":
        story += [Spacer(1, 3 * mm), D.P(f"Betalning till / Payment to: IBAN {CO[seller]['iban']} · BIC {CO[seller]['bic']} · "
                                         f"Bankgiro {CO[seller]['bankgiro']}. Ange fakturanummer {x['number']} som referens / "
                                         f"Please quote invoice number {x['number']}.", "s", S)]
    if kind == "goods":
        story += [Spacer(1, 2 * mm), D.P("Prissättning enligt koncernens internprislista (Transfer Pricing Agreement 2023-04-01). "
                                         "Ursprung: EU. Varorna har avsänts från Göteborg.", "xs", S)]
    D.build_pdf(path, story, title=f"Faktura {x['number']}", author=CO[seller]["name"], creator="Fortnox Faktura",
                margins=(18, 18, 16, 36), on_page=_with_stamp(_footer_fortnox(seller), stamp), page_numbers="Sida {p} ({n})")
    return path


def sap_invoice_de_es(x, path, stamp=None):
    """Germany's monthly pneumatics invoice to Spain, printed from SAP (German with English captions)."""
    c = CO["DE"]
    nf = n_de
    story = []
    story.append(D.P(f"{c['name']} · {c['street']} · {c['zip']} {c['city']}", "xs", S))
    story.append(Spacer(1, 2 * mm))
    adr = "\n".join(addr_lines("ES"))
    info = [("Rechnungsnummer / Invoice no.", x["number"]), ("Rechnungsdatum / Date", d_de(x["date"])),
            ("Kundennummer / Customer no.", "900030"), ("Lieferdatum / Delivery date", d_de(x["date"])),
            ("Ihre USt-IdNr. / Your VAT no.", CO["ES"]["vat"]), ("Unsere USt-IdNr. / Our VAT no.", c["vat"]),
            ("Ansprechpartner", f"{EXTRA['de_ar'][0]}, Tel. +49 40 7325 118-24")]
    blk = Table([[D.P(adr, "n", S), D.kv_table(info, [46 * mm, 38 * mm], font_size=7.6, S=S)]], colWidths=[90 * mm, 84 * mm])
    blk.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    story += [Spacer(1, 4 * mm), blk, Spacer(1, 8 * mm), D.P("Rechnung / Invoice", "h1", S), Spacer(1, 2 * mm)]
    story.append(D.P(f"Lieferung ab Lager Hamburg-Billbrook an {ic_name('ES')}, Paterna. Lieferbedingung: DAP Paterna (Incoterms 2020).", "n", S))
    rows = [["Pos.", "Material", "Bezeichnung / Description", "Menge", "ME", "Preis EUR", "Betrag EUR"]]
    for i, l in enumerate(IC_LINES[x["id"]], 1):
        rows.append([f"{i * 10:04d}", l["sku"], DE_TXT.get(l["description"], l["description"]), nf(l["qty"], 0), "ST", nf(l["unit_price"]), nf(l["amount"])])
    story += [Spacer(1, 3 * mm), D.table(rows, [12 * mm, 26 * mm, 66 * mm, 16 * mm, 10 * mm, 20 * mm, 24 * mm], right=(3, 5, 6),
                                         font_size=7.4, S=S)]
    tot = [["Nettobetrag / Net", f"{nf(x['net'])} EUR"], ["USt 0 % / VAT 0 %", f"{nf(0)} EUR"], ["Rechnungsbetrag / Total", f"{nf(x['total'])} EUR"]]
    story += [Spacer(1, 4 * mm), Table([[Spacer(1, 1), D.table(tot, [50 * mm, 34 * mm], header=False, right=(1,), font_size=8.4, S=S, grid=False, bold_rows=(-1,))]],
                                       colWidths=[90 * mm, 84 * mm])]
    story += [Spacer(1, 4 * mm),
              D.P("Steuerfreie innergemeinschaftliche Lieferung gemäß § 4 Nr. 1 b i. V. m. § 6a UStG. / VAT-exempt intra-Community supply; "
                  "the customer is liable for VAT (reverse charge).", "s", S),
              D.P(f"Zahlungsbedingung: 60 Tage netto, fällig am {d_de(x['due'])}. Konzerninterne Verrechnung gemäß Transfer Pricing Agreement.", "s", S)]

    def foot(canv, doc):
        canv.saveState()
        canv.setFont("Helvetica", 6.4)
        canv.setFillColor(colors.HexColor("#444444"))
        lines = [f"{c['name']} · Sitz Hamburg · {c['court']} {c['hrb']} · Geschäftsführer: {', '.join(c['gf'])}",
                 f"{c['bank']} · IBAN {c['iban']} · BIC {c['bic']} · USt-IdNr. {c['vat']} · St.-Nr. {c['stnr']}"]
        for k, t in enumerate(lines):
            canv.drawCentredString(105 * mm, 19 * mm - k * 3 * mm, D.safe(t))
        canv.restoreState()
    D.build_pdf(path, story, title=f"Rechnung {x['number']}", author=c["name"], creator="SAP S/4HANA Output Management",
                margins=(20, 16, 18, 30), on_page=_with_stamp(foot, stamp), page_numbers="Seite {p} von {n}")
    return path
