"""Stripe invoice and credit-note PDFs, as Stripe renders them (layout of Stripe's hosted invoice PDF), in the
customer's locale (nl or en)."""
import datetime as dt
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import Spacer, Table, TableStyle

from comun import iban
from .base import (D, CUST, INV, CNOTES, CHARGES, EMP, R, dd, money, out, invoice_lines, P0, P1, d_us, d_short_us,
                   d_nl_long, eur, stripe_country, country_name)
from .stripe_csv import SC

FOLDER = ("Cobros - Stripe", "Invoices")
GREY = colors.HexColor("#687385")
INK = colors.HexColor("#1A1F36")
LINE = colors.HexColor("#E3E8EE")
ACCENT = colors.HexColor("#C8102E")

L = {
    "en": dict(invoice="Invoice", number="Invoice number", issued="Date of issue", due="Date due", bill_to="Bill to",
               due_line="{amt} due {date}", paid_line="{amt} paid on {date}", pay_online="Pay online",
               desc="Description", qty="Qty", unit="Unit price", tax="Tax", amount="Amount", subtotal="Subtotal",
               excl="Total excluding tax", total="Total", amount_due="Amount due", page="Page {p} of {n}",
               vat="VAT - Netherlands (21% on {base})", reverse="Tax to be paid on reverse charge basis.",
               bank="Pay by bank transfer", holder="Account holder", ref="Reference", discount="{name}",
               credit_note="Credit note", cn_number="Credit note number", cn_invoice="Invoice number",
               cn_issued="Date of issue", cn_total="Total credited", cn_balance="Credited to customer balance",
               cn_refund="Refunded to {method}", unused="Unused time on {qty} × {name} after {date}",
               remaining="Remaining time on {qty} × {name} after {date}", vat_id="VAT", kvk="KvK",
               auto="This invoice will be charged automatically to your payment method on file."),
    "nl": dict(invoice="Factuur", number="Factuurnummer", issued="Datum van uitgifte", due="Vervaldatum",
               bill_to="Factuur aan", due_line="{amt} verschuldigd op {date}", paid_line="{amt} betaald op {date}",
               pay_online="Online betalen", desc="Omschrijving", qty="Aantal", unit="Prijs per eenheid", tax="Btw",
               amount="Bedrag", subtotal="Subtotaal", excl="Totaal exclusief btw", total="Totaal",
               amount_due="Verschuldigd bedrag", page="Pagina {p} van {n}", vat="Btw - Nederland (21% van {base})",
               reverse="Btw verlegd (art. 44 en 196 Btw-richtlijn).", bank="Betalen per bankoverschrijving",
               holder="Rekeninghouder", ref="Kenmerk", discount="{name}", credit_note="Creditnota",
               cn_number="Creditnotanummer", cn_invoice="Factuurnummer", cn_issued="Datum van uitgifte",
               cn_total="Totaal gecrediteerd", cn_balance="Bijgeschreven op klantsaldo",
               cn_refund="Terugbetaald op {method}", unused="Ongebruikte tijd voor {qty} × {name} na {date}",
               remaining="Resterende tijd voor {qty} × {name} na {date}", vat_id="Btw-nr.", kvk="KvK",
               auto="Deze factuur wordt automatisch geïncasseerd via uw opgeslagen betaalmethode."),
}


def fdate(d, lang):
    return d_nl_long(d) if lang == "nl" else d_us(d)


def fshort(d, lang):
    return f"{d.day} {['jan', 'feb', 'mrt', 'apr', 'mei', 'jun', 'jul', 'aug', 'sep', 'okt', 'nov', 'dec'][d.month - 1]} {d.year}" \
        if lang == "nl" else d_short_us(d)


def amt(x, lang):
    return eur(x, lang)


def virtual_iban(stripe_customer):
    r = R("viban", stripe_customer)
    return iban("NL", "STRP" + f"{r.randint(10**9, 10**10 - 1)}")


def fmt_iban(s):
    return " ".join(s[i:i + 4] for i in range(0, len(s), 4))


def logo():
    """Tulpwerk wordmark (drawn): a small red tulip shape and the name."""
    from reportlab.graphics.shapes import Drawing, Ellipse, Line, String, Polygon
    d = Drawing(46 * mm, 10 * mm)
    d.add(Polygon([4, 10, 8, 26, 12, 14, 16, 26, 20, 10, 12, 4], fillColor=ACCENT, strokeColor=None))
    d.add(Line(12, 4, 12, -2, strokeColor=colors.HexColor("#2E7D32"), strokeWidth=1.6))
    d.add(String(26, 9, "tulpwerk", fontName="Helvetica-Bold", fontSize=15, fillColor=INK))
    return d


def seller_block(lang):
    lines = [EMP["legal_name"], EMP["address"], f"{EMP['postcode']} {EMP['city']}",
             "Netherlands" if lang == "en" else "Nederland", "finance@tulpwerk.nl",
             f"NL VAT {EMP['vat_id']}" if lang == "en" else f"Btw-nr. {EMP['vat_id']}"]
    return "\n".join(lines)


def buyer_block(inv, lang):
    sc = SC[inv["stripe_customer"]]
    c = CUST[inv["customer"]]
    lines = [sc["name"], sc["street"], f"{sc['postcode']} {sc['city']}",
             stripe_country(sc["country"]) if lang == "en" else country_name(sc["country"], "nl"), sc["email"]]
    show_vat = sc["country"] != "NL" and not (inv["customer"] == "C110" and inv["created"] < "2026-09-04")
    if show_vat:
        lines.append(f"{sc['country']} VAT {sc['vat']}" if lang == "en" else f"Btw-nr. {sc['vat']}")
    return "\n".join(lines)


def _p(text, size=8.5, bold=False, color=INK, align=0, leading=None):
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import Paragraph
    from xml.sax.saxutils import escape
    st = ParagraphStyle("x", fontName="Helvetica-Bold" if bold else "Helvetica", fontSize=size,
                        leading=leading or size * 1.35, textColor=color, alignment=align)
    return Paragraph(escape(D.safe(text)).replace("\n", "<br/>"), st)


def line_rows(inv, lang):
    lab = L[lang]
    rows = []
    rate = Decimal(inv["tax_rate"])
    for l in invoice_lines(inv):
        prod = l["product"]
        name = f"Tulpwerk {prod}" if prod in ("Essentials", "Professional", "Enterprise") else prod
        ps, pe = dd(l["period_start"]), dd(l["period_end"])
        if l["proration"] == "true":
            key = "unused" if Decimal(l["amount"]) < 0 else "remaining"
            desc = lab[key].format(qty=D.num(int(l["qty"]), 0) if lang == "nl" else f"{int(l['qty']):,}", name=name,
                                   date=fshort(ps, lang))
            qty, unit = "", ""
        else:
            desc = name if prod != "Implementatie" else l["description"]
            qty = D.num(int(l["qty"]), 0) if lang == "nl" else f"{int(l['qty']):,}"
            unit = amt(Decimal(l["amount"]) / Decimal(l["qty"]), lang)
        period = "" if prod == "Implementatie" else f"{fshort(ps, lang)} – {fshort(pe, lang)}"
        cell = [_p(desc, 8.5), _p(period, 7.5, color=GREY)] if period else [_p(desc, 8.5)]
        rows.append([cell, _p(qty, 8.5, align=2), _p(unit, 8.5, align=2),
                     _p(f"{int(rate * 100)}%" if rate else ("Verlegd" if lang == "nl" else "Reverse charge")
                        if CUST[inv["customer"]]["country"] != "NL" else "", 8.5, align=2),
                     _p(amt(l["amount"], lang), 8.5, align=2)])
    return rows


def totals_rows(inv, lang):
    lab = L[lang]
    sub, disc, net, tax, tot = (money(inv[k]) for k in ("subtotal", "discount", "net", "tax", "total"))
    rows = [[lab["subtotal"], amt(sub, lang)]]
    if disc:
        pct = {"Introductiekorting 20%": "20%", "Compensatie storing juni 2026": "100%"}.get(inv["coupon"], "")
        rows.append([f"{inv['coupon']} ({pct} {'korting' if lang == 'nl' else 'off'})", amt(-disc, lang)])
    rows.append([lab["excl"], amt(net, lang)])
    if tax:
        rows.append([lab["vat"].format(base=amt(net, lang)), amt(tax, lang)])
    rows.append([lab["total"], amt(tot, lang)])
    rows.append([lab["amount_due"], amt(tot, lang)])
    return rows


def build_invoice(inv, path=None):
    c = CUST[inv["customer"]]
    lang = "nl" if c["language"] == "nl" else "en"
    lab = L[lang]
    created, due = dd(inv["created"]), dd(inv["due"])
    total = money(inv["total"])
    story = []
    head = Table([[_p(lab["invoice"], 20, bold=True), logo()]], colWidths=[110 * mm, 64 * mm])
    head.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                              ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    story += [head, Spacer(1, 5 * mm)]
    meta = [[_p(lab["number"], 8.5, bold=True), _p(inv["number"], 8.5)],
            [_p(lab["issued"], 8.5, bold=True), _p(fdate(created, lang), 8.5)],
            [_p(lab["due"], 8.5, bold=True), _p(fdate(due, lang), 8.5)]]
    if c["country"] == "NL" or c["country"] in ("BE", "DE", "AT"):
        meta.append([_p(lab["kvk"], 8.5, bold=True), _p(EMP["kvk"], 8.5)])
    mt = Table(meta, colWidths=[36 * mm, 60 * mm])
    mt.hAlign = "LEFT"
    mt.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0.5),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 0.5)]))
    story += [mt, Spacer(1, 6 * mm)]
    addr = Table([[_p(seller_block(lang), 8.5), [_p(lab["bill_to"], 8.5, bold=True), _p(buyer_block(inv, lang), 8.5)]]],
                 colWidths=[70 * mm, 104 * mm])
    addr.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    story += [addr, Spacer(1, 7 * mm)]
    story.append(_p(lab["due_line"].format(amt=amt(total, lang), date=fdate(due, lang)), 13, bold=True))
    if inv["collection"] == "send_invoice":
        story.append(Spacer(1, 1.5 * mm))
        story.append(_p(lab["pay_online"] + "  →", 8.5, color=colors.HexColor("#635BFF")))
    else:
        story.append(Spacer(1, 1.5 * mm))
        story.append(_p(lab["auto"], 8, color=GREY))
    story.append(Spacer(1, 7 * mm))
    hdr = [_p(lab["desc"], 7.5, color=GREY), _p(lab["qty"], 7.5, color=GREY, align=2),
           _p(lab["unit"], 7.5, color=GREY, align=2), _p(lab["tax"], 7.5, color=GREY, align=2),
           _p(lab["amount"], 7.5, color=GREY, align=2)]
    t = Table([hdr] + line_rows(inv, lang), colWidths=[82 * mm, 18 * mm, 28 * mm, 18 * mm, 28 * mm], repeatRows=1)
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, 0), 0.6, INK), ("LINEBELOW", (0, 1), (-1, -1), 0.3, LINE),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 2), ("TOPPADDING", (0, 0), (-1, -1), 3),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    story += [t, Spacer(1, 3 * mm)]
    tr = totals_rows(inv, lang)
    tt = Table([["", _p(a, 8.5, bold=(i >= len(tr) - 1)), _p(b, 8.5, bold=(i >= len(tr) - 1), align=2)]
                for i, (a, b) in enumerate(tr)], colWidths=[84 * mm, 62 * mm, 28 * mm])
    tt.setStyle(TableStyle([("LINEABOVE", (1, 0), (-1, 0), 0.3, LINE), ("LINEABOVE", (1, -2), (-1, -2), 0.3, LINE),
                            ("LINEABOVE", (1, -1), (-1, -1), 0.3, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                            ("RIGHTPADDING", (0, 0), (-1, -1), 2), ("TOPPADDING", (0, 0), (-1, -1), 2.5),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]))
    story += [tt, Spacer(1, 6 * mm)]
    if c["country"] != "NL" and not Decimal(inv["tax"]):
        story += [_p(lab["reverse"], 8.5), Spacer(1, 3 * mm)]
    if inv["collection"] == "send_invoice":
        vib = virtual_iban(inv["stripe_customer"])
        story += [_p(lab["bank"], 8.5, bold=True),
                  _p(f"{lab['holder']}: {EMP['legal_name']}\nIBAN: {fmt_iban(vib)}\nBIC: STRPNL2AXXX\n"
                     f"{lab['ref']}: {inv['number']}", 8.5), Spacer(1, 4 * mm)]
    memo = ("Vragen over deze factuur? Mail finance@tulpwerk.nl of bel 030 760 42 10. Vermeld altijd het factuurnummer."
            if lang == "nl" else
            "Questions about this invoice? Email finance@tulpwerk.nl and quote the invoice number.")
    story.append(_p(memo, 8, color=GREY))
    foot = f"{inv['number']} · " + lab["due_line"].format(amt=amt(total, lang), date=fdate(due, lang))
    footer2 = f"{EMP['legal_name']} · {EMP['address']}, {EMP['postcode']} {EMP['city']} · KvK {EMP['kvk']} · {EMP['vat_id']}"

    def on_page(cv, doc):
        cv.setFont("Helvetica", 7.5)
        cv.setFillColor(GREY)
        cv.drawString(18 * mm, 14 * mm, D.safe(foot))
        cv.drawString(18 * mm, 10.5 * mm, D.safe(footer2))

    path = path or out(*FOLDER, f"{'Factuur' if lang == 'nl' else 'Invoice'}-{inv['number']}.pdf")
    D.build_pdf(path, story, title=f"{lab['invoice']} {inv['number']}", author="Stripe", creator="Stripe",
                on_page=on_page, margins=(18, 18, 16, 24), page_numbers=lab["page"])
    return path


def build_credit_note(cn, path=None):
    inv = next(i for i in INV if i["id"] == cn["invoice"])
    c = CUST[inv["customer"]]
    lang = "nl" if c["language"] == "nl" else "en"
    lab = L[lang]
    created = dd(cn["created"])
    story = []
    head = Table([[_p(lab["credit_note"], 20, bold=True), logo()]], colWidths=[110 * mm, 64 * mm])
    head.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                              ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    story += [head, Spacer(1, 5 * mm)]
    mt = Table([[_p(lab["cn_number"], 8.5, bold=True), _p(cn["number"], 8.5)],
                [_p(lab["cn_invoice"], 8.5, bold=True), _p(inv["number"], 8.5)],
                [_p(lab["cn_issued"], 8.5, bold=True), _p(fdate(created, lang), 8.5)]], colWidths=[36 * mm, 60 * mm])
    mt.hAlign = "LEFT"
    mt.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    story += [mt, Spacer(1, 6 * mm)]
    addr = Table([[_p(seller_block(lang), 8.5), [_p(lab["bill_to"], 8.5, bold=True), _p(buyer_block(inv, lang), 8.5)]]],
                 colWidths=[70 * mm, 104 * mm])
    addr.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    story += [addr, Spacer(1, 7 * mm)]
    total = money(cn["amount"])
    story.append(_p(f"{amt(total, lang)} {'gecrediteerd' if lang == 'nl' else 'credited'}", 13, bold=True))
    story += [Spacer(1, 3 * mm), _p(cn["memo"], 8.5, color=GREY), Spacer(1, 6 * mm)]
    hdr = [_p(lab["desc"], 7.5, color=GREY), _p(lab["qty"], 7.5, color=GREY, align=2),
           _p(lab["unit"], 7.5, color=GREY, align=2), _p(lab["amount"], 7.5, color=GREY, align=2)]
    rows = [hdr]
    if cn["customer"] == "C060":
        for l in invoice_lines(inv):
            name = f"Tulpwerk {l['product']}" if l["product"] in ("Essentials", "Professional", "Enterprise") else l["product"]
            rows.append([[_p(name, 8.5), _p(f"{fshort(dd(l['period_start']), lang)} – {fshort(dd(l['period_end']), lang)}", 7.5, color=GREY)],
                         _p(D.num(int(l["qty"]), 0), 8.5, align=2),
                         _p(amt(Decimal(l["amount"]) / Decimal(l["qty"]), lang), 8.5, align=2),
                         _p(amt(l["amount"], lang), 8.5, align=2)])
    else:
        rows.append([[_p("Correctie indexatie 2026 - prijs vast tot 01-10-2027" if lang == "nl" else
                         "Correction of the 2026 indexation", 8.5)], _p("1", 8.5, align=2),
                     _p(amt(cn["net"], lang), 8.5, align=2), _p(amt(cn["net"], lang), 8.5, align=2)])
    t = Table(rows, colWidths=[100 * mm, 18 * mm, 28 * mm, 28 * mm])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, 0), 0.6, INK), ("LINEBELOW", (0, 1), (-1, -1), 0.3, LINE),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    story += [t, Spacer(1, 3 * mm)]
    tr = [[lab["subtotal"], amt(cn["net"], lang)], [lab["excl"], amt(cn["net"], lang)]]
    if Decimal(cn["tax"]):
        tr.append([lab["vat"].format(base=amt(cn["net"], lang)), amt(cn["tax"], lang)])
    tr.append([lab["cn_total"], amt(total, lang)])
    if cn["refund"]:
        tr.append([lab["cn_refund"].format(method="SEPA-incasso ••••" + CUST[cn["customer"]]["iban"][-4:]
                                           if lang == "nl" else "SEPA Direct Debit"), amt(total, lang)])
    else:
        tr.append([lab["cn_balance"], amt(total, lang)])
    tt = Table([["", _p(a, 8.5, bold=(i == len(tr) - 2)), _p(b, 8.5, bold=(i == len(tr) - 2), align=2)]
                for i, (a, b) in enumerate(tr)], colWidths=[84 * mm, 62 * mm, 28 * mm])
    tt.setStyle(TableStyle([("LINEABOVE", (1, 0), (-1, 0), 0.3, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    story.append(tt)
    foot = f"{cn['number']} · {amt(total, lang)} {'gecrediteerd' if lang == 'nl' else 'credited'}"

    def on_page(cv, doc):
        cv.setFont("Helvetica", 7.5)
        cv.setFillColor(GREY)
        cv.drawString(18 * mm, 14 * mm, D.safe(foot))

    path = path or out(*FOLDER, f"{'Creditnota' if lang == 'nl' else 'CreditNote'}-{cn['number']}.pdf")
    D.build_pdf(path, story, title=f"{lab['credit_note']} {cn['number']}", author="Stripe", creator="Stripe",
                on_page=on_page, margins=(18, 18, 16, 24), page_numbers=lab["page"])
    return path


def period_invoices():
    return [i for i in INV if P0 <= dd(i["created"]) <= P1]


def run(only=None):
    paths = []
    for inv in period_invoices():
        if only and inv["number"] not in only:
            continue
        paths.append(build_invoice(inv))
    for cn in CNOTES:
        if only and cn["number"] not in only:
            continue
        paths.append(build_credit_note(cn))
    return paths
