"""E-invoice archive: incoming supplier invoices (XRechnung UBL/CII, ZUGFeRD, plain PDF, paper scans) and the outgoing
ZUGFeRD customer invoices (Jul - Nov 2026).

Folder `Facturacion - XRechnung ZUGFeRD`:
  Eingangsrechnungen/<YYYY-MM of receipt>/<file as the supplier named it>
  Ausgangsrechnungen/<YYYY-MM>/RE_<Beleg>_<Kurzname>.pdf  ·  GU_<Beleg>_<Kurzname>.pdf

Incoming: every invoice dated in the docs window, plus from the whole period every invoice with a mismatch, every
duplicate and correction (with the document it refers to). Everything comes from facturas_compra(_lineas); a mismatching
invoice shows exactly the invoiced quantity / price of the truth.

Interface for the Outlook module (cached, byte-identical to the archived files):
  incoming_attachments(sap_beleg) -> [(filename, bytes, mime)]   (empty for paper invoices)
  outgoing_attachment(beleg) -> (filename, bytes, mime)
"""
import datetime as dt
import os
import tempfile
from collections import defaultdict
from decimal import Decimal
from functools import lru_cache

from reportlab.lib import colors
from reportlab.lib.units import mm

import docs
from docs import Spacer, Stamp, Signature
from . import einv_xml as X_
from .base import (IDX, V, KV, out, rel, register, q2, dec, pd, dd, de, qty, rng, hnum, supplier, supplier_ls, cust,
                   person, in_docs, kv_page, head_row, cust_addr_lines, kv_addr_lines, MONTHS_DE, TD, D)
from . import base

PDF_MIME = "application/pdf"
XML_MIME = "application/xml"
CREATORS = ["Lexware faktura+auftrag", "Sage 100", "abas ERP", "DATEV Auftragswesen next",
            "Microsoft Dynamics 365 Business Central", "proALPHA", "orgaMAX", "weclapp"]


# ---------------------------------------------------------------- selection
@lru_cache(None)
def selected_incoming():
    X = IDX()
    keep = set()
    for f in V.facturas_compra:
        if in_docs(f["datum"]) or f["abweichung"] or f["duplikat_von"] or f["korrektur_von"]:
            keep.add(f["sap_beleg"])
    for b in list(keep):
        f = X["fc"][b]
        for ref in (f["duplikat_von"], f["korrektur_von"]):
            if ref:
                keep.add(ref)
    keep |= {"2670214", "2670234"}
    return sorted(keep)


@lru_cache(None)
def selected_outgoing():
    return sorted(f["beleg"] for f in V.facturas_venta if f["format"].startswith("ZUGFeRD"))


# ---------------------------------------------------------------- supplier details
def sup_iban(s, d_):
    if s["code"] == "S061" and d_ >= D(2026, 10, 5):
        return [x for x in V.cambios_bancarios if x["lieferant"] == "S061"][0]["iban_neu"]
    return s["iban"]


def bic_for(s):
    b = s["bank"]
    r = rng("bic", s["code"])
    city = "".join(ch for ch in base.translit(s["ort"]).upper() if ch.isalpha())[:3].ljust(3, "X")
    if "Sparkasse" in b:
        return "SOLADES1" + city
    if "Volksbank" in b or "Raiffeisen" in b:
        return "GENODES1" + city[:2] + "B"
    if "Commerzbank" in b:
        return f"COBADEFF{r.randint(600, 699)}"
    if "Deutsche Bank" in b:
        return f"DEUTDESS{r.randint(600, 699)}"
    if "BW-Bank" in b:
        return "SOLADEST600"
    return {"AT": "OBKLAT2L", "IT": "BPMOIT22XXX", "CH": "KBSGCH22"}.get(s["land"], "MARKDEF1640")


def steuernr(s):
    if s["land"] != "DE":
        return ""
    return f"{hnum('stnr', s['code'], mod=90000) + 10000}/{hnum('stnr2', s['code'], mod=90000) + 10000}"


def creator(s):
    return CREATORS[hnum("creator", s["code"], mod=len(CREATORS))]


def is_ubl(s):
    return hnum("syntax", s["code"], mod=5) < 2  # about 40 % of the XRechnung senders use UBL


def sup_party(s, d_):
    return {"name": s["name"], "short": s["short"], "street": s["street"], "plz": s["plz"], "city": s["ort"],
            "country": s["land"], "vat": s["ust_id"], "taxno": steuernr(s), "contact": s["contact"], "tel": s["tel"],
            "mail": s["billing_mail"], "register": f"{s['court']} {s['hrb']}".strip(), "domain": s["domain"]}


def kv_party(contact="Melanie Schröder", mail=base.INVOICE_INBOX):
    return {"name": KV["name"], "short": KV["short"], "street": KV["street"], "plz": KV["plz"], "city": KV["city"],
            "country": "DE", "vat": KV["ust"], "taxno": KV["stnr"], "contact": contact, "tel": KV["tel"], "mail": mail,
            "register": f"{KV['court']} {KV['hrb']}", "domain": KV["domain"]}


def tax_cat(f):
    h_ = f["hinweis"]
    if "innergemeinschaftliche" in h_:
        return "K", Decimal(0), "Innergemeinschaftliche Lieferung, steuerfrei nach Art. 138 MwStSystRL"
    if "13b" in h_:
        return "AE", Decimal(0), "Steuerschuldnerschaft des Leistungsempfängers (§ 13b UStG)"
    if "Versicherungsteuer" in h_:
        return "E", Decimal(0), "Versicherungsleistung, umsatzsteuerfrei nach § 4 Nr. 10 UStG"
    return "S", dec(f["ust_satz"]) * 100, ""


def terms(f, s):
    brutto = dec(f["brutto"])
    if s["lastschrift"] == "true":
        return (f"Der Rechnungsbetrag von {de(brutto)} EUR wird zum {dd(f['faellig'])} per SEPA-Lastschrift von Ihrem "
                f"Konto eingezogen (Mandatsreferenz {mandate(s)}, Gläubiger-ID {creditor_id(s)}).")
    if f["skonto_bis"]:
        return (f"Zahlbar bis {dd(f['skonto_bis'])} abzüglich 2 % Skonto ({de(q2(brutto * Decimal('0.98')))} EUR) "
                f"oder bis {dd(f['faellig'])} netto ohne Abzug.")
    days = (pd(f["faellig"]) - pd(f["datum"])).days
    return f"Zahlbar innerhalb von {days} Tagen bis {dd(f['faellig'])} ohne Abzug."


def mandate(s):
    return f"KV{hnum('mandat', s['code'], mod=900000) + 100000}"


def creditor_id(s):
    return f"DE{hnum('ci', s['code'], mod=90) + 10:02d}ZZZ0000{hnum('ci2', s['code'], mod=9000000) + 1000000}"


# ---------------------------------------------------------------- neutral invoice dict (incoming)
def _po_line(bestellung, text):
    for l in IDX()["pc"].get(bestellung, []):
        if l["text"] == text:
            return l["pos"]
    return ""


@lru_cache(None)
def inc_doc(sap_beleg):
    """The invoice as the supplier issued it. A duplicate shows the original's document."""
    X = IDX()
    f = X["fc"][sap_beleg]
    src = X["fc"][f["duplikat_von"]] if f["duplikat_von"] else f
    s = supplier(f["lieferant"])
    d_ = pd(src["datum"])
    lines = X["fcl"][src["sap_beleg"]]
    cat, rate, reason = tax_cat(src)
    grs = [g for g in src["wareneingaenge"].split("|") if g]
    pos = [p for p in src["bestellungen"].split("|") if p]
    show_po = src["bestellnr_angegeben"] == "true"
    gr_dates = sorted({pd(X["rc"][g][0]["datum"]) for g in grs if g in X["rc"]})
    despatch = [supplier_ls(s["code"], g) for g in grs]
    L = []
    for i, l in enumerate(lines, 1):
        L.append({"id": str(i), "name": l["text"], "qty": dec(l["menge"]), "unit": l["einheit"], "price": dec(l["preis"]),
                  "net": dec(l["betrag"]), "cat": cat, "rate": rate,
                  "seller_id": f"{hnum('sart', s['code'], l['text'], mod=900000) + 100000}" if l["einheit"] != "Pos" else "",
                  "order_line": _po_line(l["bestellung"], l["text"]) if show_po and l["bestellung"] else "",
                  "_we": l["wareneingang"], "_po": l["bestellung"]})
    net, tax, gross = dec(src["netto"]), dec(src["ust"]), dec(src["brutto"])
    assert sum(l["net"] for l in L) == net, sap_beleg
    typ = src["typ"]
    gutschrift = typ.startswith("Gutschrift")
    period = None
    if not gr_dates:
        a = d_.replace(day=1)
        period = (a, (a.replace(day=28) + TD(days=4)).replace(day=1) - TD(days=1))
    prev = None
    note = []
    if src["korrektur_von"]:
        o = X["fc"][src["korrektur_von"]]
        prev = (o["lieferant_re_nr"], pd(o["datum"]))
        note.append(f"Rechnungskorrektur zu Rechnung {o['lieferant_re_nr']} vom {dd(o['datum'])}. "
                    f"Diese Rechnung ersetzt die ursprüngliche Rechnung vollständig.")
    if src["hinweis"]:
        note.append(src["hinweis"] + (f". USt-IdNr. Leistungsempfänger: {KV['ust']}" if cat in ("K", "AE") and not gutschrift else ""))
    inv = {"id": src["lieferant_re_nr"], "type": "389" if gutschrift else ("384" if prev else "380"), "date": d_,
           "due": pd(src["faellig"]), "note": note,
           "buyer_ref": ("|".join(pos) if show_po and pos else s["kdnr"]),
           "order_ref": pos[0] if show_po and pos else "", "despatch": despatch,
           "delivery_date": gr_dates[-1] if gr_dates else None, "period": period, "prev": prev,
           "customization": X_.XR_CUST, "lines": L,
           "taxes": [{"cat": cat, "rate": rate, "basis": net, "amount": tax, "reason": reason}],
           "net": net, "tax": tax, "gross": gross, "payable": gross, "terms": terms(src, s),
           "skonto": (14, 2.0) if src["skonto_bis"] else None, "means": "58", "iban": sup_iban(s, d_),
           "bic": bic_for(s), "_f": src, "_s": s, "_grs": grs, "_pos": pos, "_show_po": show_po,
           "_gr_dates": gr_dates, "_gut": gutschrift}
    if gutschrift:  # self-billing: the recycler issues the document, K&V is the supplier of the scrap
        inv["seller"], inv["buyer"] = kv_party("Thomas Becker", "einkauf@" + KV["domain"]), sup_party(s, d_)
        inv["iban"], inv["bic"] = KV["iban"], KV["bic"]
        inv["terms"] = f"Der Betrag wird bis {dd(src['faellig'])} auf Ihr Konto überwiesen."
        inv["buyer_ref"] = s["kdnr"]
    else:
        inv["seller"], inv["buyer"] = sup_party(s, d_), kv_party()
    if s["lastschrift"] == "true" and not gutschrift:
        inv["means"], inv["mandate"], inv["payer_iban"] = "59", mandate(s), KV["iban"].replace(" ", "")
    return inv


# ---------------------------------------------------------------- PDF: supplier letterheads (6 layouts)
PALETTE = ["#7A1F1F", "#1F4E79", "#2E6B30", "#5B3A87", "#8A5A00", "#00666E", "#444444", "#9C2A5A"]


def _font(layout):
    return {0: "Helvetica", 1: "Times", 2: "Helvetica", 3: "Courier", 4: "Helvetica", 5: "Times"}[layout]


def sup_page(s, layout, color):
    font = _font(layout)
    bold = {"Times": "Times-Bold", "Courier": "Courier-Bold"}.get(font, "Helvetica-Bold")
    reg = {"Times": "Times-Roman"}.get(font, font)
    col = colors.HexColor(color)
    foot = [[s["name"], s["street"], f"{s['plz']} {s['ort']}"],
            ["Geschäftsführung:" if "Inh." not in s["gf"] and "Partner" not in s["gf"] else "", s["gf"],
             f"{s['court']} {s['hrb']}".strip()],
            [f"USt-IdNr. {s['ust_id']}", f"St.-Nr. {steuernr(s)}" if steuernr(s) else "", f"Tel. {s['tel']}"],
            [s["bank"], f"IBAN {s['iban']}", f"BIC {bic_for(s)}"]]

    def _p(c, doc):
        W, H = doc.pagesize
        c.setFillColor(col)
        c.setStrokeColor(col)
        if layout == 0:
            c.rect(0, H - 9 * mm, W, 9 * mm, stroke=0, fill=1)
            c.setFont(bold, 16)
            c.drawString(18 * mm, H - 22 * mm, docs.safe(s["short"].upper()))
            c.setFont(reg, 7.5)
            c.setFillColor(colors.HexColor("#333333"))
            c.drawString(18 * mm, H - 27 * mm, docs.safe(f"{s['street']} · {s['plz']} {s['ort']} · {s['web']}"))
        elif layout == 1:
            c.setFont(bold, 17)
            c.drawCentredString(W / 2, H - 20 * mm, docs.safe(s["name"]))
            c.setFont(reg, 8)
            c.setFillColor(colors.HexColor("#333333"))
            c.drawCentredString(W / 2, H - 25 * mm, docs.safe(f"{s['street']} · D-{s['plz']} {s['ort']} · Telefon {s['tel']}"))
            c.setLineWidth(0.8)
            c.line(18 * mm, H - 28 * mm, W - 18 * mm, H - 28 * mm)
        elif layout == 2:
            c.rect(W - 46 * mm, 0, 46 * mm, H, stroke=0, fill=1)
            c.setFillColor(colors.white)
            c.setFont(bold, 10)
            y = H - 25 * mm
            for t in s["short"].split()[:3]:
                c.drawString(W - 43 * mm, y, docs.safe(t))
                y -= 5 * mm
            c.setFont(reg, 6.2)
            y -= 6 * mm
            for t in [s["street"], f"{s['plz']} {s['ort']}", "", f"Tel. {s['tel']}", s["billing_mail"], s["web"], "",
                      s["bank"], f"IBAN {s['iban']}", f"BIC {bic_for(s)}", "", f"USt-IdNr. {s['ust_id']}",
                      f"St.-Nr. {steuernr(s)}", f"{s['court']}", s["hrb"], "", s["gf"][:34]]:
                c.drawString(W - 43 * mm, y, docs.safe(t))
                y -= 3.3 * mm
        elif layout == 3:
            c.setFillColor(colors.black)
            c.setFont(bold, 12)
            c.drawString(18 * mm, H - 18 * mm, docs.safe(s["name"].upper()))
            c.setFont(reg, 7.5)
            c.drawString(18 * mm, H - 22 * mm, docs.safe(f"{s['street']}  {s['plz']} {s['ort']}  TEL {s['tel']}"))
            c.drawString(18 * mm, H - 25.5 * mm, "-" * 96)
        elif layout == 4:
            c.setFont(bold, 13)
            c.drawString(18 * mm, H - 20 * mm, docs.safe(s["short"]))
            c.setLineWidth(2.2)
            c.line(18 * mm, H - 23 * mm, 60 * mm, H - 23 * mm)
            c.setFont(reg, 7)
            c.setFillColor(colors.HexColor("#555555"))
            c.drawRightString(W - 18 * mm, H - 16 * mm, docs.safe(f"{s['street']} | {s['plz']} {s['ort']}"))
            c.drawRightString(W - 18 * mm, H - 19.5 * mm, docs.safe(f"{s['tel']} | {s['billing_mail']}"))
            c.drawRightString(W - 18 * mm, H - 23 * mm, docs.safe(s["web"]))
        else:
            c.setFont(bold, 14)
            c.drawString(18 * mm, H - 19 * mm, docs.safe(s["name"]))
            c.setFont(reg, 8.5)
            c.setFillColor(colors.HexColor("#333333"))
            c.drawString(18 * mm, H - 24 * mm, docs.safe(f"{s['street']}, {s['plz']} {s['ort']}"))
            c.drawString(18 * mm, H - 28 * mm, docs.safe(f"Telefon {s['tel']}" + (f" · Fax {s['fax']}" if s["fax"] else "")))
        if doc.page == 1:
            c.setFont(reg, 6.3)
            c.setFillColor(colors.HexColor("#333333"))
            c.drawString(20 * mm, H - 46 * mm, docs.safe(f"{s['name']} · {s['street']} · {s['plz']} {s['ort']}"))
        if layout != 2:
            c.setFont(reg, 6)
            c.setFillColor(colors.HexColor("#444444"))
            c.setStrokeColor(colors.HexColor("#999999"))
            c.setLineWidth(0.4)
            c.line(18 * mm, 20 * mm, W - 18 * mm, 20 * mm)
            xs = [18 * mm, 64 * mm, 112 * mm, 152 * mm]
            for x, colz in zip(xs, foot):
                for i, t in enumerate(colz):
                    c.drawString(x, 16.5 * mm - i * 2.7 * mm, docs.safe(t)[:48])
    return _p


def _unit_q(v, unit):
    return qty(v, unit)


def sup_story(inv, stamp=None):
    s, f = inv["_s"], inv["_f"]
    layout = s["layout"]
    S = docs.styles(base=8.2 if layout != 3 else 7.6, font=_font(layout))
    color = PALETTE[hnum("pal", s["code"], mod=len(PALETTE))]
    st = []
    gut = inv["_gut"]
    if gut:
        title = "Gutschrift"
        addr = kv_addr_lines("Finanzbuchhaltung")
    else:
        title = {"380": "Rechnung", "384": "Rechnungskorrektur", "389": "Gutschrift"}[inv["type"]]
        addr = kv_addr_lines(rng("attn", s["code"]).choice(["Buchhaltung", "Kreditorenbuchhaltung", "Rechnungseingang",
                                                              "z. Hd. Einkauf", None, None]))
    if s["land"] == "IT":
        title = "Fattura / " + title
    info = [("Rechnungs-Nr." if not gut else "Gutschrift-Nr.", inv["id"]), ("Datum", dd(inv["date"])),
            ("Kunden-Nr." if not gut else "Lieferanten-Nr.", s["kdnr"])]
    if inv["_show_po"] and inv["_pos"]:
        info.append(("Ihre Bestellung", ", ".join(inv["_pos"])))
    if inv["despatch"]:
        info.append(("Lieferschein", ", ".join(inv["despatch"][:3]) + (" u. a." if len(inv["despatch"]) > 3 else "")))
    if inv["_gr_dates"]:
        info.append(("Leistungsdatum", ", ".join(dd(x) for x in inv["_gr_dates"][:3])))
    elif inv["period"]:
        info.append(("Leistungszeitraum", f"{dd(inv['period'][0])} – {dd(inv['period'][1])}"))
    info.append(("Bearbeiter/in", s["contact"]))
    if layout == 2:
        wtab = (28 * mm, 32 * mm)
    else:
        wtab = (30 * mm, 44 * mm)
    st.append(Spacer(1, 15 * mm))  # address window starts ~50 mm from the top (DIN 5008)
    st.append(docs.table([[base.address_block(addr, 80 * mm if layout == 2 else 85 * mm), base.info_block(info, wtab, size=7.8)]],
                         [82 * mm if layout == 2 else 98 * mm, (wtab[0] + wtab[1])], header=False, grid=False, pad=0))
    st.append(Spacer(1, 8 * mm))
    head = f"{title} {inv['id']}" if layout != 4 else title.upper()
    st.append(docs.P(head, "h2" if layout != 4 else "h1", S=S))
    if layout == 4:
        st.append(docs.P(f"Nr. {inv['id']} vom {dd(inv['date'])}", "b", S=S))
    if stamp:
        st.append(stamp)
    if inv["prev"]:
        st.append(docs.P(f"Rechnungskorrektur zu unserer Rechnung {inv['prev'][0]} vom {dd(inv['prev'][1])}. "
                         f"Diese Rechnung ersetzt die ursprüngliche Rechnung vollständig.", S=S))
    intro = rng("intro", s["code"]).choice([
        "Sehr geehrte Damen und Herren,\nfür unsere Lieferungen und Leistungen erlauben wir uns zu berechnen:",
        "Wir danken für Ihren Auftrag und berechnen Ihnen wie folgt:",
        "Gemäß Ihrer Bestellung berechnen wir:", "", "Wir berechnen Ihnen folgende Leistungen:"])
    if gut:
        intro = ("Gemäß Rahmenvereinbarung über den Ankauf von Spänen und Stanzabfällen schreiben wir Ihnen im "
                 "Gutschriftsverfahren gut:")
    if intro:
        st.append(Spacer(1, 2 * mm))
        st.append(docs.P(intro, S=S))
    st.append(Spacer(1, 3 * mm))
    rows = [["Pos.", "Art.-Nr.", "Bezeichnung", "Menge", "Einzelpreis EUR", "Gesamt EUR"]]
    for l in inv["lines"]:
        desc = l["name"]
        if l.get("_we") and len(inv["despatch"]) > 1 and l["_we"] in inv["_grs"]:
            desc += f"\nLS {supplier_ls(s['code'], l['_we'])}"
        if l.get("order_line"):
            desc += f"\nIhre Bestellung {l['_po']} Pos. {l['order_line']}"
        prec = 4 if l["price"] != l["price"].quantize(Decimal("0.01")) else 2
        rows.append([l["id"], l["seller_id"] or "", desc, _unit_q(l["qty"], l["unit"]), de(l["price"], prec), de(l["net"])])
    st.append(docs.table(rows, ([10 * mm, 18 * mm, 72 * mm, 24 * mm, 22 * mm, 24 * mm] if layout != 2 else
                          [9 * mm, 15 * mm, 48 * mm, 24 * mm, 22 * mm, 24 * mm]),
                         right=(3, 4, 5), font_size=7.6 if layout != 3 else 7, S=S, grid=layout in (0, 1),
                         zebra=layout == 4, header_bg="#E8E8E8" if layout != 3 else None))
    st.append(Spacer(1, 2 * mm))
    t = inv["taxes"][0]
    rate_txt = f"{de(t['rate'], 0)} %" if t["cat"] == "S" else "0 %"
    tot = [["Summe netto", de(inv["net"])], [f"Umsatzsteuer {rate_txt}", de(inv["tax"])],
           ["Rechnungsbetrag" if not gut else "Gutschriftsbetrag", f"{de(inv['gross'])} EUR"]]
    st.append(docs.table(tot, [140 * mm if layout != 2 else 112 * mm, 30 * mm], header=False, grid=False,
                         right=(1,), bold_rows=(-1,), S=S, font_size=8))
    st.append(Spacer(1, 4 * mm))
    if f["hinweis"]:
        h_ = f["hinweis"]
        if t["cat"] in ("K", "AE") and not gut:
            h_ += f". USt-IdNr. Leistungsempfänger: {KV['ust']}; unsere USt-IdNr.: {s['ust_id']}"
        if gut:
            h_ += f". USt-IdNr. des Leistenden (Kleinert & Vogt): {KV['ust']}; USt-IdNr. Leistungsempfänger: {s['ust_id']}"
        st.append(docs.P(h_, S=S))
    st.append(docs.P(inv["terms"], S=S))
    if not gut and inv["means"] == "58":
        st.append(docs.P(f"Bitte überweisen Sie unter Angabe der Rechnungsnummer auf unser Konto bei der {s['bank']}, "
                         f"IBAN {sup_iban(s, inv['date'])}, BIC {bic_for(s)}.", S=S))
    if inv["_gr_dates"] or inv["period"]:
        pass
    st.append(Spacer(1, 3 * mm))
    st.append(docs.P(rng("close", s["code"]).choice(["Vielen Dank für Ihren Auftrag.", "Mit freundlichen Grüßen",
                                                      "Wir danken für die gute Zusammenarbeit.", ""]) or " ", S=S))
    margins = (18, 50 if layout == 2 else 18, 32, 26)
    return st, sup_page(s, layout, color), margins


def _pdf_bytes(story, page, margins, title, author, creator_):
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "x.pdf")
        docs.build_pdf(p, story, on_page=page, margins=margins, title=title, author=author, creator=creator_,
                       page_numbers="Seite {p} von {n}")
        with open(p, "rb") as fh:
            return fh.read()


# ---------------------------------------------------------------- file names
def _clean(x):
    return docs.fname(x.replace("/", "-"))


def inc_filename(sap_beleg):
    X = IDX()
    f = X["fc"][sap_beleg]
    s = supplier(f["lieferant"])
    nr = _clean(f["lieferant_re_nr"])
    d_ = pd(f["datum"])
    k = hnum("fn", s["code"], mod=6)
    sh = docs.fname(s["short"]).replace(" ", "_")
    fmt = f["format"]
    if fmt == "XRechnung":
        pats = [f"{nr}.xml", f"xrechnung_{nr}.xml", f"{sh}_Rechnung_{nr}.xml", f"INV_{nr}_{d_:%Y%m%d}.xml",
                f"{nr}_XRechnung.xml", f"Rechnung_{nr}_{KV['short'].replace(' & ', '_')}.xml"]
    elif fmt == "ZUGFeRD":
        pats = [f"{nr}.pdf", f"Rechnung_{nr}.pdf", f"{s['short']} RE {nr}.pdf", f"{'' if nr[:1].isalpha() else 'RE'}{nr}_{d_:%Y%m%d}.pdf",
                f"Rechnung {nr} vom {dd(d_)}.pdf", f"{sh}-{nr}.pdf"]
    elif fmt.startswith("PDF"):
        pats = [f"Rechnung {nr}.pdf", f"{sh}_{nr}.pdf", f"RG {nr} Kleinert Vogt.pdf", f"Invoice_{nr}.pdf",
                f"{d_:%Y-%m-%d}_Rechnung_{nr}.pdf", f"Rechnung_Nr._{nr}.pdf"]
    else:
        r = rng("scan", sap_beleg)
        e = pd(f["eingang"])
        return f"Scan_{e:%Y%m%d}_{r.randint(8, 15):02d}{r.randint(0, 59):02d}{r.randint(0, 59):02d}.pdf"
    if f["duplikat_von"]:  # the same document sent again: same name as the first time
        o = X["fc"][f["duplikat_von"]]
        if o["format"] in ("ZUGFeRD", "PDF (E-Mail)"):
            return inc_filename(o["sap_beleg"])
    if f["typ"].startswith("Gutschrift"):
        return f"Gutschrift_{nr}." + pats[0].rsplit(".", 1)[1]
    if f["typ"] == "Rechnungskorrektur" and k in (0, 4):
        base_, ext = pats[k].rsplit(".", 1)
        return f"{base_}_Korrektur.{ext}"
    return pats[k]


# ---------------------------------------------------------------- incoming files
@lru_cache(None)
def incoming_file(sap_beleg):
    """(filename, bytes, mime) of the archived document."""
    X = IDX()
    f = X["fc"][sap_beleg]
    inv = inc_doc(sap_beleg)
    s = inv["_s"]
    fmt = f["format"]
    name = inc_filename(sap_beleg)
    if fmt == "XRechnung":
        return name, (X_.ubl(inv) if is_ubl(s) else X_.cii(inv)), XML_MIME
    title = f"Rechnung {inv['id']}"
    if fmt == "ZUGFeRD":
        st, page, mg = sup_story(inv)
        pdf = _pdf_bytes(st, page, mg, title, s["name"], creator(s))
        inv2 = dict(inv, customization=X_.FX_CUST)
        xml = X_.cii(inv2)
        when = dt.datetime.combine(inv["date"], dt.time(10, 0))
        return name, X_.embed_facturx(pdf, xml, when, title=title, author=s["name"]), PDF_MIME
    if fmt.startswith("PDF"):
        st, page, mg = sup_story(inv)
        return name, _pdf_bytes(st, page, mg, title, s["name"], creator(s)), PDF_MIME
    # paper: print, stamp on receipt, scan
    e = pd(f["eingang"])
    stamp = Stamp(["EINGEGANGEN", dd(e), "Kleinert & Vogt"], seed=sap_beleg, color="#1F3F9A")
    st, page, mg = sup_story(inv, stamp=stamp)
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "clean.pdf")
        docs.build_pdf(p, st, on_page=page, margins=mg, title="", page_numbers="Seite {p} von {n}")
        o = os.path.join(td, "scan.pdf")
        docs.scan(p, o, seed=f"kv02|scan|{sap_beleg}", when=dt.datetime.combine(e, dt.time(9, 12)))
        with open(o, "rb") as fh:
            return name, fh.read(), PDF_MIME


def incoming_attachments(sap_beleg):
    f = IDX()["fc"][sap_beleg]
    if f["format"].startswith("Papier"):
        return []
    return [incoming_file(sap_beleg)]


def inc_path(sap_beleg):
    f = IDX()["fc"][sap_beleg]
    return out("ein", f["eingang"][:7])


# ---------------------------------------------------------------- outgoing ZUGFeRD
def _mon(d_):
    return f"{MONTHS_DE[d_.month - 1]} {d_.year}"


@lru_cache(None)
def out_doc(beleg):
    X = IDX()
    f = X["fv"][beleg]
    c = cust(f["kunde"])
    d_ = pd(f["datum"])
    lines = X["fvl"][beleg]
    rate = dec(f["ust_satz"]) * 100
    if rate:
        cat, reason = "S", ""
    elif c["steuer"] == "Ausfuhrlieferung":
        cat, reason = "G", "Steuerfreie Ausfuhrlieferung (§ 4 Nr. 1a UStG)"
    else:
        cat, reason = "K", "Steuerfreie innergemeinschaftliche Lieferung (§ 4 Nr. 1b UStG)"
    lss = [x for x in f["lieferscheine"].split("|") if x]
    ldates = sorted({pd(X["en"][x]["datum"]) for x in lss if x in X["en"]})
    L = []
    for i, l in enumerate(lines, 1):
        a = X["art"].get(l["artikel"]) if l["artikel"] else None
        unit = "kg" if l["zeilenart"] == "mtz" else "Stk"
        L.append({"id": str(i), "name": l["text"], "qty": dec(l["menge"]), "unit": unit, "price": dec(l["einzelpreis"]),
                  "net": dec(l["betrag"]), "cat": cat, "rate": rate, "seller_id": l["artikel"],
                  "buyer_id": l["kunden_teilenr"], "_l": l, "_a": a})
    net, tax, gross = dec(f["netto"]), dec(f["ust"]), dec(f["brutto"])
    gu = f["art"] == "GU"
    zb = c["zahlungsbedingung"]
    if gu:
        terms_ = f"Die Gutschrift wird mit offenen Rechnungen verrechnet."
        sk = None
    elif f["skonto_bis"]:
        terms_ = (f"Zahlbar bis {dd(f['skonto_bis'])} mit 2 % Skonto ({de(q2(gross * Decimal('0.98')))} EUR) oder bis "
                  f"{dd(f['faellig'])} netto ({zb}).")
        sk = (14, 2.0)
    else:
        terms_ = f"Zahlbar bis {dd(f['faellig'])} ohne Abzug ({zb})."
        sk = None
    note = []
    if f["steuertext"]:
        note.append(f"{f['steuertext']}. USt-IdNr. des Kunden: {c['ust_id']}")
    if gu:
        o = X["fv"].get(f["bezug"])
        note.append(f"Gutschrift zu Rechnung {f['bezug']}" + (f" vom {dd(o['datum'])}" if o else "") + f": {f['grund']}")
    ka = person(c["key_account"]) if c["key_account"] else person("kv06")
    buyer = {"name": c["name"], "short": c["kurzname"], "street": c["strasse"], "plz": c["plz"], "city": c["ort"],
             "country": c["land"], "vat": c["ust_id"], "contact": "Kreditorenbuchhaltung",
             "mail": f"rechnung@{c['domain']}", "domain": c["domain"]}
    return {"id": beleg, "type": "381" if gu else "380", "date": d_, "due": pd(f["faellig"]), "note": note,
            "buyer_ref": f["kunden_bestellnr"] or c["sap_code"], "order_ref": f["kunden_bestellnr"],
            "contract_ref": c["rahmenvertrag"], "despatch": lss, "delivery_date": ldates[-1] if ldates else None,
            "period": None, "prev": (f["bezug"], pd(X["fv"][f["bezug"]]["datum"])) if gu and f["bezug"] in X["fv"] else None,
            "customization": X_.FX_CUST, "seller": kv_party(ka["name"], "buchhaltung@" + KV["domain"]), "buyer": buyer,
            "lines": L, "taxes": [{"cat": cat, "rate": rate, "basis": net, "amount": tax, "reason": reason}],
            "net": net, "tax": tax, "gross": gross, "payable": gross, "terms": terms_, "skonto": sk, "means": "58",
            "iban": KV["iban"], "bic": KV["bic"], "_f": f, "_c": c, "_ldates": ldates, "_ka": ka}


def out_story(inv):
    f, c = inv["_f"], inv["_c"]
    X = IDX()
    gu = f["art"] == "GU"
    st = []
    info = [("Rechnungs-Nr." if not gu else "Gutschrift-Nr.", inv["id"]), ("Datum", dd(inv["date"])),
            ("Kunden-Nr.", c["sap_code"])]
    if f["kunden_bestellnr"]:
        info.append(("Ihre Bestellung", f["kunden_bestellnr"]))
    if c["rahmenvertrag"]:
        info.append(("Rahmenvertrag", c["rahmenvertrag"]))
    if inv["_ldates"]:
        a, b = inv["_ldates"][0], inv["_ldates"][-1]
        info.append(("Lieferdatum", dd(a) if a == b else f"{dd(a)} – {dd(b)}"))
    if f["steuertext"]:
        info.append(("Ihre USt-IdNr.", c["ust_id"]))
    info.append(("Ansprechpartner", inv["_ka"]["name"]))
    st.append(Spacer(1, 2 * mm))
    st.append(head_row(cust_addr_lines(c["code"], "Kreditorenbuchhaltung"), info))
    st.append(Spacer(1, 9 * mm))
    st.append(docs.P(("Gutschrift " if gu else "Rechnung ") + inv["id"], "h2"))
    if gu:
        o = X["fv"].get(f["bezug"])
        st.append(docs.P(f"Gutschrift zu unserer Rechnung {f['bezug']}" + (f" vom {dd(o['datum'])}" if o else "") +
                         f". Grund: {f['grund']}."))
    elif c["sammelrechnung"] == "true":
        st.append(docs.P(f"Sammelrechnung für die Lieferungen im {_mon(inv['_ldates'][-1] if inv['_ldates'] else inv['date'])} "
                         f"gemäß Ihren Lieferabrufen."))
    else:
        st.append(docs.P("Für unsere Lieferung berechnen wir Ihnen:"))
    st.append(Spacer(1, 3 * mm))
    rows = [["Pos.", "Ihre Sach-Nr. / Index", "Bezeichnung", "LS-Nr.", "Menge", "Preis EUR", "Betrag EUR"]]
    for l in inv["lines"]:
        tl, a = l["_l"], l["_a"]
        sach = f"{tl['kunden_teilenr']}\nIdx. {a['zeichnungsrevision']}" if a else ""
        desc = tl["text"] + (f"\nunsere Art.-Nr. {tl['artikel']}" if tl["artikel"] else "")
        if tl["zeilenart"] == "mtz":
            desc += f"\n{_mon(inv['date'])}, {de(l['price'], 4)} EUR/kg"
        rows.append([l["id"], sach, desc, tl["lieferschein"], qty(l["qty"], "kg" if l["unit"] == "kg" else "Stk"),
                     de(l["price"], 4), de(l["net"])])
    st.append(docs.table(rows, [9 * mm, 28 * mm, 55 * mm, 17 * mm, 21 * mm, 19 * mm, 25 * mm], right=(4, 5, 6),
                         font_size=7.3, zebra=True, grid=False))
    st.append(Spacer(1, 2 * mm))
    t = inv["taxes"][0]
    tot = [["Warenwert netto", de(inv["net"])],
           [f"Umsatzsteuer {de(t['rate'], 0)} %" if t["cat"] == "S" else "Umsatzsteuer 0 %", de(inv["tax"])],
           ["Gutschriftsbetrag" if gu else "Rechnungsbetrag", f"{de(inv['gross'])} EUR"]]
    st.append(docs.table(tot, [148 * mm, 26 * mm], header=False, grid=False, right=(1,), bold_rows=(-1,), font_size=8.5))
    st.append(Spacer(1, 4 * mm))
    if f["steuertext"]:
        st.append(docs.P(f"{f['steuertext']}. USt-IdNr. des Leistungsempfängers: {c['ust_id']}; "
                         f"unsere USt-IdNr.: {KV['ust']}."))
    st.append(docs.P(inv["terms"]))
    st.append(docs.P(f"Bankverbindung: {KV['bank']}, IBAN {KV['iban']}, BIC {KV['bic']}. Bitte geben Sie bei Zahlung "
                     f"die {'Gutschrift' if gu else 'Rechnungs'}nummer an."))
    st.append(Spacer(1, 2 * mm))
    st.append(docs.P("Es gelten unsere Allgemeinen Liefer- und Zahlungsbedingungen bzw. die Bedingungen des "
                     "Rahmenvertrags. Diese Rechnung enthält eine strukturierte Rechnung im Format ZUGFeRD 2.3 "
                     "(Profil EN 16931) als eingebettete XML-Datei.", "s"))
    return st


@lru_cache(None)
def outgoing_attachment(beleg):
    inv = out_doc(beleg)
    f, c = inv["_f"], inv["_c"]
    pre = "GU" if f["art"] == "GU" else "RE"
    name = f"{pre}_{beleg}_{docs.fname(c['kurzname']).replace(' ', '_')}.pdf"
    title = ("Gutschrift " if pre == "GU" else "Rechnung ") + beleg
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "x.pdf")
        docs.build_pdf(p, out_story(inv), on_page=kv_page(title), margins=(20, 16, 50, 25), title=title,
                       author=KV["name"], creator="SAP Business One 10.0", page_numbers="Seite {p} von {n}")
        with open(p, "rb") as fh:
            pdf = fh.read()
    xml = X_.cii(inv)
    when = dt.datetime.combine(inv["date"], dt.time(17, 30))
    return name, X_.embed_facturx(pdf, xml, when, title=title, author=KV["name"]), PDF_MIME


# ---------------------------------------------------------------- sample choice
def _sample_incoming():
    X = IDX()
    sel = selected_incoming()
    rows = [X["fc"][b] for b in sel]
    pick = []

    def first(pred):
        for r in rows:
            if pred(r) and r["sap_beleg"] not in pick:
                pick.append(r["sap_beleg"])
                return

    first(lambda r: r["format"] == "XRechnung" and is_ubl(supplier(r["lieferant"])) and r["typ"] == "Rechnung")
    first(lambda r: r["format"] == "XRechnung" and not is_ubl(supplier(r["lieferant"])) and r["typ"] == "Rechnung")
    first(lambda r: r["format"] == "ZUGFeRD" and r["typ"] == "Rechnung" and not r["abweichung"])
    for lay in range(6):
        first(lambda r, lay=lay: r["format"].startswith("PDF") and supplier(r["lieferant"])["layout"] == lay)
    first(lambda r: r["format"].startswith("Papier"))
    first(lambda r: r["abweichung"] == "menge" and r["format"] == "XRechnung")
    first(lambda r: r["abweichung"] == "preis")
    first(lambda r: r["abweichung"] == "ohne_bestellnr")
    first(lambda r: r["typ"] == "Rechnungskorrektur")
    first(lambda r: r["typ"].startswith("Gutschrift"))
    first(lambda r: "innergemeinschaftliche" in r["hinweis"])
    first(lambda r: supplier(r["lieferant"])["lastschrift"] == "true")
    for b in ("2670214", "2670234"):
        if b not in pick:
            pick.append(b)
    return pick


def _sample_outgoing():
    X = IDX()
    rows = [X["fv"][b] for b in selected_outgoing()]
    pick = []
    for pred in (lambda r: r["kunde"] == "C1" and r["art"] == "RE",
                 lambda r: r["kunde"] == "C7" and r["art"] == "RE",
                 lambda r: r["kunde"] == "C5" and r["art"] == "RE",
                 lambda r: r["art"] == "GU"):
        for r in rows:
            if pred(r):
                pick.append(r["beleg"])
                break
    return pick


# ---------------------------------------------------------------- run
def _write(folder, name, data, used):
    base_, ext = name.rsplit(".", 1)
    n, nm = 1, name
    while os.path.join(folder, nm).lower() in used:
        nm = f"{base_} ({n}).{ext}"
        n += 1
    path = os.path.join(folder, nm)
    used.add(path.lower())
    docs.write_bytes(path, data)
    return path


def run():
    X = IDX()
    inc = _sample_incoming() if base.SAMPLE else selected_incoming()
    outg = _sample_outgoing() if base.SAMPLE else selected_outgoing()
    used = set()
    counts = defaultdict(int)
    for b in inc:
        f = X["fc"][b]
        name, data, mime = incoming_file(b)
        path = _write(inc_path(b), name, data, used)
        s = supplier(f["lieferant"])
        kind = {"XRechnung": "XRechnung UBL" if is_ubl(s) else "XRechnung CII", "ZUGFeRD": "ZUGFeRD (PDF + CII)",
                "PDF (E-Mail)": "PDF", "Papier (Scan)": "Scan"}[f["format"]]
        counts[kind] += 1
        register("facturas_compra", sap_beleg=b, lieferant=f["lieferant"], re_nr=f["lieferant_re_nr"],
                 datum=f["datum"], eingang=f["eingang"], format=f["format"], archivo_tipo=kind,
                 abweichung=f["abweichung"], duplikat_von=f["duplikat_von"], korrektur_von=f["korrektur_von"],
                 brutto=f["brutto"], ruta=rel(path))
    for b in outg:
        f = X["fv"][b]
        name, data, mime = outgoing_attachment(b)
        path = _write(out("aus", f["datum"][:7]), name, data, used)
        counts["Ausgang ZUGFeRD " + f["art"]] += 1
        register("facturas_venta", beleg=b, art=f["art"], datum=f["datum"], kunde=f["kunde"],
                 kunden_bestellnr=f["kunden_bestellnr"], format=f["format"], brutto=f["brutto"], ruta=rel(path))
    return dict(counts)
