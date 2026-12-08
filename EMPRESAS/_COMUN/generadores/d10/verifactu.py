"""Garbí (10): issued invoices as Holded prints them (Verifactu QR and legend), the monthly Verifactu registry (XML,
SuministroLR records with the chained hash) and the Libro registro de facturas expedidas (xlsx)."""
import datetime as dt
import os
from decimal import Decimal
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import Spacer, Table, TableStyle

from comun import fmt_iban
from .base import (CLI, D, DIR1, DIR2, EMP, IBAN, INV, INVD, INVL, NIF, Out, PROD, RAZON, REG_MERC, TEL, VFR, ZERO,
                   B2BD, AMZD, customer_block, dd, eur, fd, money, num, path)

TEAL = colors.HexColor("#1F6F78")
GREY = colors.HexColor("#5A5A5A")
QR_URL = "https://www2.agenciatributaria.gob.es/wlpl/TIKE-CONT/ValidarQR"
TITLE = {"F1": "FACTURA", "F2": "FACTURA SIMPLIFICADA", "F3": "FACTURA", "R1": "FACTURA RECTIFICATIVA",
         "R5": "FACTURA RECTIFICATIVA (SIMPLIFICADA)"}
PAY = {"tarjeta": "Tarjeta (cobrada al confirmar el pedido)", "transferencia": "Transferencia bancaria anticipada",
       "credito30": "Transferencia a 30 días fecha factura", "credito60": "Transferencia a 60 días fecha factura"}


def qr_url(inv):
    d = dd(inv["date"])
    return f"{QR_URL}?nif={NIF}&numserie={inv['number']}&fecha={d:%d-%m-%Y}&importe={money(inv['total']):.2f}"


def due_date(inv):
    c = CLI.get(inv["customer"])
    d = dd(inv["date"])
    if not c:
        return None
    if c["payment"] in ("credito30", "credito60"):
        return d + dt.timedelta(days=30 if c["payment"] == "credito30" else 60)
    if c["payment"] == "transferencia" and inv["origin"] != "PrestaShop":
        return d + dt.timedelta(days=15)
    return None


def _header(c, doc):
    w, h = doc.pagesize
    c.setFillColor(TEAL)
    c.setFont("Helvetica-Bold", 22)
    c.drawString(18 * mm, h - 22 * mm, "garbí")
    c.setFont("Helvetica", 7.5)
    c.setFillColor(GREY)
    c.drawString(18 * mm, h - 26.5 * mm, "HOME · DISTRIBUCIÓ")
    c.setStrokeColor(TEAL)
    c.setLineWidth(1.2)
    c.line(18 * mm, h - 30 * mm, w - 18 * mm, h - 30 * mm)
    c.setFont("Helvetica", 6.5)
    c.setFillColor(GREY)
    c.drawString(18 * mm, 14.5 * mm, D.safe(f"{RAZON} · NIF {NIF} · {DIR1}, {DIR2}"))
    c.drawString(18 * mm, 12 * mm, D.safe(REG_MERC))
    c.drawString(18 * mm, 9.5 * mm, D.safe("Sus datos se tratan para la gestión de la relación comercial (RGPD). Puede ejercer sus derechos en "
                                         f"protecciondatos@{EMP['email_domain']}."))


def invoice_story(inv, S=None):
    S = S or D.styles(8.5)
    lines = INVL[inv["number"]]
    tipo = inv["type"]
    simplified = tipo in ("F2", "R5")
    vf = VFR[inv["number"]]
    d = dd(inv["date"])
    story = []
    # QR block (top right) + title
    qr = D.qr(qr_url(inv), size=30 * mm)
    qr_tbl = Table([[D.P("VERI*FACTU", "c", S)], [qr], [D.P("Factura verificable en la sede electrónica de la AEAT", "xs", S)]],
                   colWidths=[38 * mm])
    qr_tbl.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("TOPPADDING", (0, 0), (-1, -1), 0),
                                ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    meta = [["Número", inv["number"]], ["Fecha de expedición", fd(d)]]
    if tipo in ("F1", "F3") and inv["order_ref"]:
        meta.append(["Pedido", inv["order_ref"]])
    if inv["origin"] == "PrestaShop":
        o = B2BD.get(inv["order_ref"])
        if o and o["customer_po"]:
            meta.append(["Su pedido", o["customer_po"]])
    if inv["order_ref"] and inv["order_ref"] in AMZD:
        meta.append(["Pedido Amazon", inv["order_ref"]])
    if inv["rectifies"]:
        r = INVD[inv["rectifies"]]
        meta.append(["Rectifica a", f"{r['number']} de {fd(dd(r['date']))}"])
    if inv["replaces_simplified"]:
        r = INVD[inv["replaces_simplified"]]
        meta.append(["Sustituye a", f"{r['number']} de {fd(dd(r['date']))}"])
    left = [D.P(TITLE[tipo], "h1", S), D.kv_table(meta, [32 * mm, 60 * mm], font_size=8.5, S=S)]
    top = Table([[left, qr_tbl]], colWidths=[134 * mm, 40 * mm])
    top.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    story += [top, Spacer(1, 4 * mm)]
    emisor = [D.P("<b>Emisor</b>", "n", S, markup=True), D.P(RAZON, "n", S), D.P(f"NIF {NIF}", "n", S), D.P(DIR1, "n", S),
              D.P(DIR2, "n", S), D.P(f"Tel. {TEL} · administracion@{EMP['email_domain']}", "s", S)]
    if simplified:
        dest = [D.P("<b>Cliente</b>", "n", S, markup=True), D.P("Consumidor final (venta en Amazon.es)", "n", S)]
    else:
        name, nif, addr = customer_block(inv["customer"])
        dest = [D.P("<b>Cliente</b>", "n", S, markup=True), D.P(name, "n", S), D.P(f"NIF {nif}", "n", S)]
        dest += [D.P(a, "n", S) for a in addr if a]
        c = CLI.get(inv["customer"])
        if c and c["type"] == "autonomo" and c["trade_name"] != c["legal_name"]:
            dest.append(D.P(f"Establecimiento: {c['trade_name']}", "s", S))
    parties = Table([[emisor, dest]], colWidths=[87 * mm, 87 * mm])
    parties.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (1, 0), (1, 0), 0.5, colors.HexColor("#BBBBBB")),
                                 ("LEFTPADDING", (0, 0), (0, 0), 0), ("LEFTPADDING", (1, 0), (1, 0), 6)]))
    story += [parties, Spacer(1, 5 * mm)]
    if tipo in ("R1", "R5"):
        motivo = ("Devolución de mercancía" if tipo == "R1" else "Reembolso al cliente en Amazon.es (devolución o incidencia)")
        story += [D.P(f"Factura rectificativa por diferencias (art. 80 de la Ley 37/1992 del IVA y art. 15 del RD 1619/2012). "
                      f"Motivo: {motivo}.", "s", S), Spacer(1, 3 * mm)]
    if tipo == "F3":
        story += [D.P("Factura completa emitida a petición del destinatario en sustitución de la factura simplificada indicada "
                      "(art. 7.3 del RD 1619/2012).", "s", S), Spacer(1, 3 * mm)]
    # lines
    if simplified:
        rows = [["Ref.", "Descripción", "Uds.", "PVP (IVA incl.)", "Importe"]]
        for l in lines:
            rows.append([l["ref"], l["description"], l["qty"], eur(money(l["unit_price"])),
                         eur(money(l["unit_price"]) * int(l["qty"]))])
        widths = [28 * mm, 86 * mm, 14 * mm, 24 * mm, 22 * mm]
    else:
        rows = [["Ref.", "Descripción", "Cant.", "Precio", "Dto.", "Importe"]]
        for l in lines:
            disc = money(l["discount"])
            rows.append([l["ref"], l["description"], l["qty"], D.num(money(l["unit_price"])),
                         (D.num(disc * 100, 0) + "%") if disc else "", D.num(money(l["net"]))])
        widths = [28 * mm, 80 * mm, 14 * mm, 18 * mm, 12 * mm, 22 * mm]
    t = D.table(rows, widths, right=(2, 3, 4, 5), font_size=7.8, S=S, grid=False, zebra=True, header_bg="#DDEDEE")
    story += [t, Spacer(1, 4 * mm)]
    base, vat, re, total = money(inv["base"]), money(inv["vat"]), money(inv["re"]), money(inv["total"])
    tot = [["Base imponible", eur(base)], ["IVA 21%", eur(vat)]]
    if re:
        tot.append(["Recargo de equivalencia 5,2%", eur(re)])
    tot.append(["TOTAL FACTURA", eur(total)])
    if simplified:
        tot = [["Base imponible", eur(base)], ["Cuota IVA 21% incluida", eur(vat)], ["TOTAL (IVA incluido)", eur(total)]]
    tt = D.table(tot, [52 * mm, 30 * mm], header=False, right=(1,), font_size=9, S=S, grid=False, bold_rows=(-1,))
    tt.setStyle(TableStyle([("LINEABOVE", (0, -1), (-1, -1), 1, TEAL)]))
    pay = []
    c = CLI.get(inv["customer"])
    if c and tipo in ("F1",) and inv["origin"] == "PrestaShop":
        pay.append(f"Forma de pago: {PAY[c['payment']]}")
        dd_ = due_date(inv)
        if dd_:
            pay.append(f"Vencimiento: {fd(dd_)}")
            pay.append(f"IBAN: {fmt_iban(IBAN)}")
    elif tipo in ("F1",) and c:
        dd_ = due_date(inv)
        pay.append("Forma de pago: transferencia bancaria")
        if dd_:
            pay.append(f"Vencimiento: {fd(dd_)}")
        pay.append(f"IBAN: {fmt_iban(IBAN)}")
    elif tipo in ("F2", "F3"):
        pay.append("Cobrado a través de Amazon Payments")
    if c and c["recargo_equivalencia"] == "true" and not re and tipo == "F1":
        pass  # the missing surcharge is the trap: nothing on the document says so
    payblk = [D.P(p, "s", S) for p in pay]
    bottom = Table([[payblk, tt]], colWidths=[92 * mm, 82 * mm])
    bottom.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (0, 0), 0)]))
    story += [bottom, Spacer(1, 5 * mm)]
    if re:
        story.append(D.P("Operación sujeta al régimen especial del recargo de equivalencia.", "xs", S))
    story.append(D.P(f"Registro de facturación generado {vf['generated'].replace('T', ' ')} · Huella {vf['hash'][:16]}…", "xs", S))
    return story


def invoice_pdf(inv, out_path):
    d = dd(inv["date"])
    return D.build_pdf(out_path, invoice_story(inv), title=f"{TITLE[inv['type']].title()} {inv['number']}", author=RAZON,
                       creator="Holded", on_page=_header, margins=(18, 18, 34, 20), page_numbers="Página {p} de {n}")


def invoice_file(inv):
    d = dd(inv["date"])
    return path("Facturacion - Verifactu", "Emitidas", f"{d:%Y-%m}", f"{inv['number']}.pdf")


# ------------------------------------------------------------------ registry XML
NS_SUM = "https://www2.agenciatributaria.gob.es/static_files/common/internet/dep/aplicaciones/es/aeat/tike/cont/ws/SuministroLR.xsd"
NS_SUM1 = "https://www2.agenciatributaria.gob.es/static_files/common/internet/dep/aplicaciones/es/aeat/tike/cont/ws/SuministroInformacion.xsd"
SIS = {"NombreRazon": "Holded", "NIF": "B67081573", "NombreSistemaInformatico": EMP["verifactu_system"]["name"],
       "IdSistemaInformatico": EMP["verifactu_system"]["id"], "Version": EMP["verifactu_system"]["version"],
       "NumeroInstalacion": EMP["verifactu_system"]["installation"]}


def _e(tag, val):
    return f"<sum1:{tag}>{escape(str(val))}</sum1:{tag}>"


def _a(x):
    return f"{money(x):.2f}"


def record_xml(inv):
    vf = VFR[inv["number"]]
    d = dd(inv["date"])
    x = ["<sum:RegistroFactura>", "<sum1:RegistroAlta>", _e("IDVersion", "1.0"),
         "<sum1:IDFactura>", _e("IDEmisorFactura", NIF), _e("NumSerieFactura", inv["number"]),
         _e("FechaExpedicionFactura", f"{d:%d-%m-%Y}"), "</sum1:IDFactura>", _e("NombreRazonEmisor", RAZON.upper()),
         _e("TipoFactura", inv["type"])]
    if inv["type"] in ("R1", "R5"):
        r = INVD[inv["rectifies"]]
        x += [_e("TipoRectificativa", "I"), "<sum1:FacturasRectificadas>", "<sum1:IDFacturaRectificada>",
              _e("IDEmisorFactura", NIF), _e("NumSerieFactura", r["number"]), _e("FechaExpedicionFactura", f"{dd(r['date']):%d-%m-%Y}"),
              "</sum1:IDFacturaRectificada>", "</sum1:FacturasRectificadas>"]
    if inv["type"] == "F3":
        r = INVD[inv["replaces_simplified"]]
        x += ["<sum1:FacturasSustituidas>", "<sum1:IDFacturaSustituida>", _e("IDEmisorFactura", NIF),
              _e("NumSerieFactura", r["number"]), _e("FechaExpedicionFactura", f"{dd(r['date']):%d-%m-%Y}"),
              "</sum1:IDFacturaSustituida>", "</sum1:FacturasSustituidas>"]
    desc = {"F1": "Venta de artículos de menaje y hogar", "F2": "Venta a consumidor final en Amazon.es",
            "F3": "Venta de artículos de menaje y hogar (sustituye factura simplificada)", "R1": "Devolución de mercancía",
            "R5": "Reembolso venta Amazon.es"}[inv["type"]]
    x.append(_e("DescripcionOperacion", desc))
    if inv["type"] in ("F2", "R5"):
        x.append(_e("FacturaSinIdentifDestinatarioArt61d", "S"))
    else:
        name, nif, _ = customer_block(inv["customer"])
        x += ["<sum1:Destinatarios>", "<sum1:IDDestinatario>", _e("NombreRazon", name.upper()), _e("NIF", nif),
              "</sum1:IDDestinatario>", "</sum1:Destinatarios>"]
    x += ["<sum1:Desglose>", "<sum1:DetalleDesglose>", _e("Impuesto", "01"), _e("ClaveRegimen", "01"),
          _e("CalificacionOperacion", "S1"), _e("TipoImpositivo", "21.00"), _e("BaseImponibleOimporteNoSujeto", _a(inv["base"])),
          _e("CuotaRepercutida", _a(inv["vat"]))]
    if money(inv["re"]):
        x += [_e("TipoRecargoEquivalencia", "5.20"), _e("CuotaRecargoEquivalencia", _a(inv["re"]))]
    x += ["</sum1:DetalleDesglose>", "</sum1:Desglose>", _e("CuotaTotal", _a(money(inv["vat"]) + money(inv["re"]))),
          _e("ImporteTotal", _a(inv["total"])), "<sum1:Encadenamiento>", "<sum1:RegistroAnterior>", _e("IDEmisorFactura", NIF),
          _e("NumSerieFactura", vf["prev_invoice"]), _e("FechaExpedicionFactura", vf["prev_date"]), _e("Huella", vf["prev_hash"]),
          "</sum1:RegistroAnterior>", "</sum1:Encadenamiento>", "<sum1:SistemaInformatico>"]
    x += [_e(k, v) for k, v in SIS.items()]
    x += [_e("TipoUsoPosibleSoloVerifactu", "S"), _e("TipoUsoPosibleMultiOT", "S"), _e("IndicadorMultiplesOT", "S"),
          "</sum1:SistemaInformatico>", _e("FechaHoraHusoGenRegistro", vf["generated"]), _e("TipoHuella", "01"),
          _e("Huella", vf["hash"]), "</sum1:RegistroAlta>", "</sum:RegistroFactura>"]
    return "".join(x)


def registry_xml(month, invs):
    head = (f'<?xml version="1.0" encoding="UTF-8"?>\n<sum:RegFactuSistemaFacturacion xmlns:sum="{NS_SUM}" xmlns:sum1="{NS_SUM1}">'
            f"<sum:Cabecera><sum1:ObligadoEmision>{_e('NombreRazon', RAZON.upper())}{_e('NIF', NIF)}</sum1:ObligadoEmision></sum:Cabecera>")
    body = "\n".join(record_xml(i) for i in invs)
    return head + "\n" + body + "\n</sum:RegFactuSistemaFacturacion>\n"


def sorted_invoices():
    return sorted(INV, key=lambda i: int(VFR[i["number"]]["n"]))


def registry_files(sample=False):
    out = []
    by = {}
    for i in sorted_invoices():
        by.setdefault(i["date"][:7], []).append(i)
    for month, invs in sorted(by.items()):
        if sample:
            invs = invs[:40]
        p = path("Facturacion - Verifactu", "Registro de facturacion", f"RegistroFacturacion_{NIF}_{month.replace('-', '')}.xml")
        D.write_text(p, registry_xml(month, invs))
        out.append(p)
        if sample:
            break
    return out


def libro_registro(sample=False):
    hdr = ["Ejercicio", "Periodo", "Tipo de factura", "Serie-Número", "Fecha expedición", "Fecha operación", "NIF destinatario",
           "Nombre o razón social destinatario", "Factura rectificada/sustituida", "Base imponible", "Tipo IVA", "Cuota IVA",
           "Tipo recargo", "Cuota recargo", "Total factura", "Estado AEAT", "Código error", "CSV", "Huella"]
    rows = [hdr]
    for i in sorted_invoices():
        vf = VFR[i["number"]]
        d = dd(i["date"])
        if i["type"] in ("F2", "R5"):
            nif, name = "", ""
        else:
            name, nif, _ = customer_block(i["customer"])
        rows.append([d.year, f"{d.month:02d}", i["type"], i["number"], d, d, nif, name.upper(),
                     i["rectifies"] or i["replaces_simplified"], money(i["base"]), Decimal("21"), money(i["vat"]),
                     Decimal(i["re_rate"]) if money(i["re"]) else None, money(i["re"]) if money(i["re"]) else None, money(i["total"]),
                     vf["aeat_status"], vf["aeat_error"][:4] if vf["aeat_error"] else "", vf["csv_aeat"], vf["hash"]])
        if sample and len(rows) > 60:
            break
    p = path("Facturacion - Verifactu", "Registro de facturacion", "Libro registro facturas expedidas 2026 (junio-noviembre).xlsx")
    D.xlsx(p, [{"name": "Facturas expedidas", "rows": rows, "autofilter": True, "formats": {10: "0.00", 12: "0.00"}}],
           creator="Holded", when=dt.datetime(2026, 12, 7, 10, 12))
    return p


def run(sample=False):
    n = 0
    picks = None
    if sample:
        want = {}
        for i in INV:
            k = (i["type"], bool(money(i["re"])), i["origin"])
            if i["type"] in ("F2",) and not i["order_ref"]:
                continue
            want.setdefault(k, i)
        picks = list(want.values())
    for i in (picks or INV):
        if i["type"] == "F2":
            continue  # simplified invoices: only those downloaded for buyers (amazon.py)
        invoice_pdf(i, invoice_file(i))
        n += 1
    n += len(registry_files(sample))
    libro_registro(sample)
    return n + 1
