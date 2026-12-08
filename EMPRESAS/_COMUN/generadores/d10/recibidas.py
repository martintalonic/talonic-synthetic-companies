"""Garbí (10): invoices received from suppliers of goods, packaging and services, each in its own design and language
(Catalan suppliers write in Catalan). Two suppliers send paper invoices that Garbí scans; Plàstics Montcada's August invoice
arrives twice (the reminder carries the same invoice)."""
import datetime as dt
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import Spacer, Table, TableStyle

from comun import fmt_iban
from .base import (D, DIR1, DIR2, MESOS, MESES, NIF, PO, POL, PROD, R, RAZON, SERV, SINV, SINVL, SUP, dd, eur, fd, money, path)

T = {
    "ca": {"inv": "FACTURA", "num": "Núm. factura", "date": "Data", "client": "Client", "code": "Codi", "ref": "Ref. client",
           "desc": "Descripció", "qty": "Quantitat", "price": "Preu", "amount": "Import", "base": "Base imposable", "vat": "IVA",
           "total": "Total a pagar", "due": "Data de venciment", "pay": "Forma de pagament", "transfer": "Transferència bancària",
           "debit": "Domiciliació bancària", "order": "Comanda", "irpf": "Retenció IRPF", "page": "Pàgina {p}",
           "delivery": "Albarà", "thanks": "Gràcies per la seva confiança."},
    "es": {"inv": "FACTURA", "num": "Nº factura", "date": "Fecha", "client": "Cliente", "code": "Código", "ref": "Ref. cliente",
           "desc": "Descripción", "qty": "Cantidad", "price": "Precio", "amount": "Importe", "base": "Base imponible", "vat": "IVA",
           "total": "Total factura", "due": "Vencimiento", "pay": "Forma de pago", "transfer": "Transferencia bancaria",
           "debit": "Domiciliación bancaria", "order": "Su pedido", "irpf": "Retención IRPF", "page": "Página {p}",
           "delivery": "Albarán", "thanks": ""},
}
STYLE = {  # accent colour, font, scanned?, has Verifactu QR?, file name pattern
    "P01": ("#7A3B2E", "Helvetica", False, False, lambda n: f"FRA_{n.replace('/', '-')}.pdf"),
    "P02": ("#B5651D", "Times", False, True, lambda n: f"{n}.pdf"),
    "P03": ("#2E5E8C", "Helvetica", False, False, lambda n: f"{n}_GARBI.pdf"),
    "P04": ("#2F7D6D", "Helvetica", False, False, lambda n: f"Vidres Maresme factura {n}.pdf"),
    "P05": ("#C0392B", "Helvetica", False, False, lambda n: f"{n}.pdf"),
    "P06": ("#34495E", "Helvetica", False, True, lambda n: f"{n.replace('/', '_')}.pdf"),
    "P07": ("#555555", "Times", True, False, lambda n: f"Factura {n.replace('/', '-')}.pdf"),
    "P08": ("#B03A2E", "Helvetica", False, False, lambda n: f"{n}.pdf"),
    "P09": ("#6C3483", "Helvetica", False, False, lambda n: f"{n} ALMACENES GARBI.pdf"),
    "P10": ("#1E8449", "Helvetica", False, False, lambda n: f"factura {n}.pdf"),
    "P11": ("#7D6608", "Courier", True, False, None),
    "P12": ("#1B4F72", "Helvetica", False, False, lambda n: f"{n.replace('/', '-')}.pdf"),
    "P13": ("#5D6D7E", "Helvetica", False, False, lambda n: f"Factura {n}.pdf"),
    "S01": ("#4A4A4A", "Times", False, False, lambda n: f"Factura lloguer {n}.pdf"),
    "S02": ("#E67E22", "Helvetica", False, True, lambda n: f"{n}.pdf"),
    "S03": ("#2874A6", "Helvetica", False, False, lambda n: f"Fra {n.replace('/', '-')} Assessoria.pdf"),
    "S04": ("#AF601A", "Helvetica", False, False, lambda n: f"{n}.pdf"),
    "S05": ("#148F77", "Helvetica", True, False, None),
    "S06": ("#1F618D", "Helvetica", False, False, lambda n: f"Factura_{n}.pdf"),
    "S07": ("#212F3C", "Helvetica", False, False, lambda n: f"{n.replace('/', '-')}.pdf"),
}


def _hdr(s, accent, lang):
    def draw(c, doc):
        w, h = doc.pagesize
        c.setFillColor(colors.HexColor(accent))
        c.rect(0, h - 9 * mm, w, 9 * mm, stroke=0, fill=1)
        c.setFont("Helvetica-Bold", 14)
        c.drawString(18 * mm, h - 22 * mm, D.safe(s["name"]))
        c.setFont("Helvetica", 7.5)
        c.setFillColor(colors.HexColor("#444444"))
        c.drawString(18 * mm, h - 27 * mm, D.safe(f"{s['address']} · {s['postcode']} {s['city']} ({s['province']}) · NIF {s['nif']}"))
        c.drawString(18 * mm, h - 31 * mm, D.safe(f"{s['email']} · www.{s['domain']}"))
        c.setFont("Helvetica", 6)
        reg = "Inscrita al Registre Mercantil" if lang == "ca" else "Inscrita en el Registro Mercantil"
        c.drawString(18 * mm, 12 * mm, D.safe(f"{s['name']} · {reg} de {s['province']} · NIF {s['nif']}"))
    return draw


def invoice_story(s, number, date, lines, base, vat_rows, total, due, po=None, irpf=None, irpf_pct=None):
    lang = s["lang"]
    t = T[lang]
    S = D.styles(8.5, STYLE[s["code"]][1])
    story = []
    meta = [[t["num"], number], [t["date"], fd(date)]]
    if po:
        meta.append([t["order"], po])
    cli = [D.P(f"<b>{t['client']}</b>", "n", S, markup=True), D.P(RAZON, "n", S), D.P(f"NIF {NIF}", "n", S), D.P(DIR1, "n", S), D.P(DIR2, "n", S)]
    top = Table([[[D.P(t["inv"], "h1", S), D.kv_table(meta, [28 * mm, 45 * mm], font_size=9, S=S)], cli]], colWidths=[90 * mm, 84 * mm])
    top.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (1, 0), (1, 0), 0.5, colors.HexColor("#999999")),
                             ("LEFTPADDING", (0, 0), (0, 0), 0)]))
    story += [top, Spacer(1, 6 * mm)]
    story.append(D.table(lines, [24 * mm, 82 * mm, 18 * mm, 22 * mm, 28 * mm], right=(2, 3, 4), font_size=8, S=S,
                         header_bg="#EEEEEE"))
    story.append(Spacer(1, 4 * mm))
    tot = [[t["base"], eur(base)]] + vat_rows
    if irpf:
        tot.append([f"{t['irpf']} {irpf_pct}%", "-" + eur(irpf)])
    tot.append([t["total"], eur(total)])
    tt = D.table(tot, [50 * mm, 30 * mm], header=False, right=(1,), font_size=9, S=S, bold_rows=(-1,))
    payinfo = [f"{t['pay']}: {t['debit'] if s['payment'] == 'domiciliación' else t['transfer']}"]
    if s["payment"] != "domiciliación":
        payinfo.append(f"IBAN {fmt_iban(s['iban'])}")
    if due:
        payinfo.append(f"{t['due']}: {fd(due)}")
    bt = Table([[[D.P(x, "n", S) for x in payinfo], tt]], colWidths=[94 * mm, 80 * mm])
    bt.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (0, 0), 0)]))
    story.append(bt)
    if STYLE[s["code"]][3]:
        url = (f"https://www2.agenciatributaria.gob.es/wlpl/TIKE-CONT/ValidarQR?nif={s['nif']}&numserie={number}"
               f"&fecha={date:%d-%m-%Y}&importe={total:.2f}")
        q = Table([[D.P("VERI*FACTU", "c", S)], [D.qr(url, 26 * mm)]], colWidths=[34 * mm])
        story += [Spacer(1, 4 * mm), q]
    if t["thanks"]:
        story += [Spacer(1, 6 * mm), D.P(t["thanks"], "s", S)]
    return story


def goods_invoice(inv):
    s = SUP[inv["supplier"]]
    lang = s["lang"]
    t = T[lang]
    date = dd(inv["date"])
    rows = [[t["code"], t["desc"], t["qty"], t["price"], t["amount"]]]
    base = Decimal("0")
    by_rate = {}
    for l in SINVL[inv["number"]]:
        net = money(l["net"])
        rate = Decimal(l["vat_rate"])
        desc = l["desc"] + (f"  [IVA {rate:.0f}%]" if rate != 21 else "")
        rows.append([l["supplier_ref"], desc, l["qty"], D.num(money(l["unit_price"]), 2), D.num(net)])
        base += net
        by_rate[rate] = by_rate.get(rate, Decimal("0")) + net
    vat_rows, vat = [], Decimal("0")
    for rate, b in sorted(by_rate.items(), reverse=True):
        v = money(b * rate / 100)
        vat += v
        vat_rows.append([f"{t['vat']} {rate:.0f}%" + (f" s/ {D.num(b)}" if len(by_rate) > 1 else ""), eur(v)])
    total = base + vat
    po = PO[inv["po"]]
    alb = f"{t['delivery']} {R('alb', inv['number']).randint(10000, 99999)}"
    rows.insert(1, ["", f"{alb} · {t['order']} {inv['po']}", "", "", ""])
    return invoice_story(s, inv["number"], date, rows, base, vat_rows, total, dd(inv["due"]), po=inv["po"])


def service_invoice(sv):
    s = SUP[sv["supplier"]]
    t = T[s["lang"]]
    date = dd(sv["date"])
    base = money(sv["base"])
    rows = [[t["code"], t["desc"], t["qty"], t["price"], t["amount"]], ["01", sv["concept"], "1", D.num(base), D.num(base)]]
    irpf = money(sv["irpf"])
    return invoice_story(s, sv["number"], date, rows, base, [[f"{t['vat']} 21%", eur(money(sv["vat"]))]], money(sv["total"]),
                         dd(sv["due"]), irpf=irpf if irpf else None, irpf_pct=19)


def out_path(code, number, date, k):
    s = SUP[code]
    folder = s["name"].replace(",", "").replace(".", "").strip()
    pat = STYLE[code][4]
    if pat is None:
        fn = f"{'DOC' if code == 'P11' else 'Escaneig'}{date:%Y%m%d}_{k:04d}.pdf"
    else:
        fn = pat(number)
    return path("Facturacion - Verifactu", "Recibidas", D.fname(folder), D.fname(fn))


def write(code, number, date, story, k, extra_name=None):
    s = SUP[code]
    p = out_path(code, number, date, k)
    if extra_name:
        p = p[:-4] + extra_name + ".pdf"
    accent, font, scanned, _, _ = STYLE[code]
    kw = dict(title=f"Factura {number}", author=s["name"], creator="", on_page=_hdr(s, accent, s["lang"]),
              margins=(18, 18, 38, 20), page_numbers=T[s["lang"]]["page"])
    if scanned:
        D.scan_story(p, story, seed=f"scan-{number}", when=dt.datetime.combine(date + dt.timedelta(days=3), dt.time(9, 30)), **kw)
    else:
        D.build_pdf(p, story, **kw)
    return p


def run(sample=False):
    out = []
    seen = set()
    for k, inv in enumerate(SINV, 1):
        if sample and (inv["supplier"] in seen or inv["supplier"] not in ("P01", "P11", "P06", "P04")):
            continue
        if sample and inv["supplier"] == "P04" and not inv["trap"]:
            continue
        seen.add(inv["supplier"])
        story = goods_invoice(inv)
        out.append(write(inv["supplier"], inv["number"], dd(inv["date"]), story, k))
        if inv["booked_twice"] == "true":
            out.append(write(inv["supplier"], inv["number"], dd(inv["date"]), goods_invoice(inv), k, extra_name=" - RECORDATORI"))
    for k, sv in enumerate(SERV, 500):
        if sample and (sv["supplier"] in seen or sv["supplier"] not in ("S01",)):
            continue
        seen.add(sv["supplier"])
        out.append(write(sv["supplier"], sv["number"], dd(sv["date"]), service_invoice(sv), k))
    return len(out)
