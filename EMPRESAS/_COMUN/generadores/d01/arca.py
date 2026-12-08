"""ARCA: issued and received e-invoices, plus the *Mis Comprobantes* Excel exports.

- Brote Sur issues every document in ARCA's *Comprobantes en línea*. The PDF that Carolina downloads and emails has the
  three copies (ORIGINAL, DUPLICADO, TRIPLICADO), one per page.
- Freelancers and other monotributistas invoice from the same service: same layout; some send the three copies, some only
  the original.
- Companies invoice from their own management systems (`erp_pdf`): each has its own design, with the data the law asks
  for (letter and code, issuer and receiver, CAE and its due date, QR) and their own extras (amount in words, bank
  details, the quote or delivery note the invoice refers to). Production suppliers' lines are the lines of the quote
  that Brote Sur accepted (`cx_serv`)."""
import base64
import datetime as dt
import functools
import json
import os
from decimal import Decimal

from reportlab.graphics import renderPDF
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

from comun import month_end
from .base import (D, ARCA, CLI, SUP, INV, INVL, REC, CUIT, RAZON, DOM, INICIO_ACT, IIBB, CLI_DOM, SUP_DOM,
                   SUP_IIBB_INICIO, COND_IVA, COD_CBTE, NOMBRE_CBTE, MIS_CBTE, R, dd, money, fmt_d,
                   arca_filename, INV_BY_ID, PROY, Q2)

W, H = A4
QR_URL = "https://qr.example.invalid/fe/qr/?p="  # fictional verification address (not ARCA's real one)
MON_ARCA = {"ARS": "PES", "USD": "DOL", "EUR": "060"}
MON_NOMBRE = {"USD": "Dólar Estadounidense", "EUR": "Euro"}
CUIT_PAIS = {"X1": ("55000002206", "Estados Unidos"), "X2": ("50000000059", "España")}


def _s(c, x, y, txt, size=8, bold=False, right=False, center=False, color=None):
    c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    if color:
        c.setFillColor(color)
    t = D.safe(txt)
    if right:
        c.drawRightString(x, y, t)
    elif center:
        c.drawCentredString(x, y, t)
    else:
        c.drawString(x, y, t)
    if color:
        c.setFillColor(colors.black)


def _lv(c, x, y, label, value, size=8):
    """'Label: value' with bold label."""
    c.setFont("Helvetica-Bold", size)
    lab = D.safe(label) + " "
    c.drawString(x, y, lab)
    c.setFont("Helvetica", size)
    c.drawString(x + c.stringWidth(lab, "Helvetica-Bold", size), y, D.safe(value))


COPIES_3 = ("ORIGINAL", "DUPLICADO", "TRIPLICADO")


def arca_pdf(path, d, copies=COPIES_3):
    """d: emisor{name,cuit,dom,cond,iibb,inicio}, tipo, pv, nro, fecha, desde, hasta, vto, receptor{doc,name,cond,dom},
    cond_venta, items[{desc,qty,price,bonif,sub,alic,sub_iva}], moneda, cotiz, totals{...}, cae, cae_vto,
    asociado (text), extra_rows (list of (label, value)) for exports. One page per copy."""
    D.ensure_dir(path)
    c = canvas.Canvas(path, pagesize=A4, invariant=1)
    c.setTitle(D.safe(f"{NOMBRE_CBTE[d['tipo']]} {d['letra']} {int(d['pv']):05d}-{int(d['nro']):08d}"))
    c.setAuthor(D.safe(d["emisor"]["name"]))
    c.setCreator("Comprobantes en linea")
    for copy in copies:
        _arca_page(c, d, copy)
        c.showPage()
    c.save()
    return path


def _arca_page(c, d, copy):
    L, Rr = 12 * mm, W - 12 * mm
    c.setLineWidth(0.8)
    # ORIGINAL band
    top = H - 12 * mm
    c.rect(L, top - 7 * mm, Rr - L, 7 * mm)
    _s(c, W / 2, top - 5 * mm, copy, 11, bold=True, center=True)
    # header box
    hb_top, hb_h = top - 7 * mm, 45 * mm
    c.rect(L, hb_top - hb_h, Rr - L, hb_h)
    c.line(W / 2, hb_top - hb_h, W / 2, hb_top - 15 * mm)
    # letter box
    bw = 16 * mm
    c.setFillColor(colors.white)
    c.rect(W / 2 - bw / 2, hb_top - 15 * mm, bw, 15 * mm, fill=1)
    c.setFillColor(colors.black)
    _s(c, W / 2, hb_top - 9.5 * mm, d["letra"], 24, bold=True, center=True)
    _s(c, W / 2, hb_top - 13.5 * mm, f"COD. {COD_CBTE[d['tipo']]:02d}", 6.5, bold=True, center=True)
    # left: issuer
    e = d["emisor"]
    x0 = L + 4 * mm
    name_lines = simpleSplit(D.safe(e["name"].upper()), "Helvetica-Bold", 15, W / 2 - L - 14 * mm)
    y = hb_top - 11 * mm
    for ln in name_lines[:2]:
        _s(c, W / 4 + 2 * mm, y, ln, 15, bold=True, center=True)
        y -= 6 * mm
    y = hb_top - 27 * mm
    for lab, val in (("Razón Social:", e.get("razon") or e["name"].upper()), ("Domicilio Comercial:", e["dom"]),
                     ("Condición frente al IVA:", e["cond"])):
        lines = simpleSplit(D.safe(val), "Helvetica", 7.5, W / 2 - L - 8 * mm - c.stringWidth(D.safe(lab) + " ", "Helvetica-Bold", 7.5))
        _lv(c, x0, y, lab, lines[0] if lines else "", 7.5)
        for extra in lines[1:2]:
            y -= 3.6 * mm
            _s(c, x0 + c.stringWidth(D.safe(lab) + " ", "Helvetica-Bold", 7.5), y, extra, 7.5)
        y -= 5 * mm
    # right: document
    x1 = W / 2 + 10 * mm
    _s(c, x1, hb_top - 10 * mm, NOMBRE_CBTE[d["tipo"]], 15 if len(NOMBRE_CBTE[d["tipo"]]) < 12 else 12, bold=True)
    _lv(c, x1, hb_top - 18 * mm, "Punto de Venta:", f"{int(d['pv']):05d}", 8.5)
    _lv(c, x1 + 42 * mm, hb_top - 18 * mm, "Comp. Nro:", f"{int(d['nro']):08d}", 8.5)
    _lv(c, x1, hb_top - 23.5 * mm, "Fecha de Emisión:", fmt_d(d["fecha"]), 8.5)
    _lv(c, x1, hb_top - 31 * mm, "CUIT:", e["cuit"].replace("-", ""), 7.5)
    _lv(c, x1, hb_top - 35 * mm, "Ingresos Brutos:", e["iibb"], 7.5)
    _lv(c, x1, hb_top - 39 * mm, "Fecha de Inicio de Actividades:", fmt_d(e["inicio"]), 7.5)
    # period band
    pb_top = hb_top - hb_h - 1.5 * mm
    c.rect(L, pb_top - 7 * mm, Rr - L, 7 * mm)
    yy = pb_top - 4.7 * mm
    if d.get("desde"):
        _lv(c, L + 3 * mm, yy, "Período Facturado Desde:", fmt_d(d["desde"]), 8)
        _lv(c, L + 62 * mm, yy, "Hasta:", fmt_d(d["hasta"]), 8)
    _lv(c, L + 102 * mm, yy, "Fecha de Vto. para el pago:", fmt_d(d["vto"]), 8)
    # receiver
    rb_top = pb_top - 8.5 * mm
    rcv = d["receptor"]
    extra = d.get("extra_rows") or []
    rb_h = (20 + 4.2 * ((len(extra) + 1) // 2)) * mm
    c.rect(L, rb_top - rb_h, Rr - L, rb_h)
    _lv(c, L + 3 * mm, rb_top - 5 * mm, rcv["doc_label"] + ":", rcv["doc"], 8)
    nm = simpleSplit(D.safe(rcv["name"]), "Helvetica", 8, 95 * mm)
    _lv(c, L + 55 * mm, rb_top - 5 * mm, "Apellido y Nombre / Razón Social:", nm[0], 8)
    _lv(c, L + 3 * mm, rb_top - 10.5 * mm, "Condición frente al IVA:", rcv["cond"], 8)
    dl = simpleSplit(D.safe(rcv["dom"]), "Helvetica", 8, 80 * mm)
    _lv(c, L + 92 * mm, rb_top - 10.5 * mm, "Domicilio:", dl[0], 8)
    if len(dl) > 1:
        _s(c, L + 92 * mm + c.stringWidth("Domicilio: ", "Helvetica-Bold", 8), rb_top - 14 * mm, dl[1], 8)
    _lv(c, L + 3 * mm, rb_top - 16 * mm, "Condición de venta:", d["cond_venta"], 8)
    for i, (lab, val) in enumerate(extra):
        _lv(c, L + 3 * mm + (i % 2) * 92 * mm, rb_top - (20.5 + 4.2 * (i // 2)) * mm, lab + ":", val, 8)
    # items
    it_top = rb_top - rb_h - 2 * mm
    A = d["letra"] == "A"
    if A:
        cols = [("Código", 12), ("Producto / Servicio", 52), ("Cantidad", 14), ("U. Medida", 15), ("Precio Unit.", 22),
                ("% Bonif", 11), ("Subtotal", 22), ("Alícuota IVA", 13), ("Subtotal c/IVA", 0)]
    else:
        cols = [("Código", 14), ("Producto / Servicio", 72), ("Cantidad", 15), ("U. Medida", 16), ("Precio Unit.", 24),
                ("% Bonif", 11), ("Imp. Bonif.", 16), ("Subtotal", 0)]
    widths = [w * mm for _, w in cols]
    widths[-1] = (Rr - L) - sum(widths[:-1])
    c.setFillColor(colors.HexColor("#CFCFCF"))
    c.rect(L, it_top - 7 * mm, Rr - L, 7 * mm, fill=1, stroke=1)
    c.setFillColor(colors.black)
    x = L
    for (lab, _), w in zip(cols, widths):
        lines = simpleSplit(D.safe(lab), "Helvetica-Bold", 7, w - 1.5 * mm)
        for k, ln in enumerate(lines[:2]):
            _s(c, x + w / 2, it_top - (3 + 3 * k) * mm - (0 if len(lines) > 1 else 1.3 * mm), ln, 7, bold=True, center=True)
        x += w
    y = it_top - 11 * mm
    for it in d["items"]:
        x = L
        if A:
            vals = [it.get("code", ""), it["desc"], D.num(it["qty"]), "unidades", D.num(it["price"]),
                    D.num(it.get("bonif", 0)), D.num(it["sub"]), it["alic"], D.num(it["sub_iva"])]
        else:
            vals = [it.get("code", ""), it["desc"], D.num(it["qty"]), "unidades", D.num(it["price"]),
                    D.num(it.get("bonif", 0)), D.num(0), D.num(it["sub"])]
        desc_lines = simpleSplit(D.safe(vals[1]), "Helvetica", 7.5, widths[1] - 2 * mm)
        for j, (v, w) in enumerate(zip(vals, widths)):
            if j == 1:
                for k, ln in enumerate(desc_lines):
                    _s(c, x + 1 * mm, y - k * 3.3 * mm, ln, 7.5)
            elif j in (0,):
                _s(c, x + 1 * mm, y, v, 7.5)
            elif j == 3 or (A and j == 7):
                _s(c, x + w / 2, y, v, 7.5, center=True)
            else:
                _s(c, x + w - 1.2 * mm, y, v, 7.5, right=True)
            x += w
        y -= (3.3 * len(desc_lines) + 2.5) * mm
    if d.get("asociado"):
        _s(c, L + 1 * mm, y - 2 * mm, d["asociado"], 7.5)
    # totals box
    tb_bottom = 52 * mm
    t = d["totals"]
    sym = {"ARS": "$", "USD": "USD", "EUR": "EUR"}[d["moneda"]]
    if A:
        trows = [("Importe Neto Gravado:", t["neto"]), ("IVA 27%:", 0), ("IVA 21%:", t["iva"]), ("IVA 10.5%:", 0),
                 ("IVA 5%:", 0), ("IVA 2.5%:", 0), ("IVA 0%:", 0), ("Importe Otros Tributos:", 0),
                 ("Importe Total:", t["total"])]
    else:
        trows = [("Subtotal:", t["total"]), ("Importe Otros Tributos:", 0), ("Importe Total:", t["total"])]
    tb_h = (len(trows) * 5.2 + 6) * mm
    c.rect(L, tb_bottom, Rr - L, tb_h)
    yy = tb_bottom + tb_h - 6 * mm
    for lab, val in trows:
        big = lab.startswith("Importe Total")
        _s(c, Rr - 45 * mm, yy, lab, 9 if big else 8.5, bold=True, right=True)
        _s(c, Rr - 4 * mm, yy, f"{sym} {D.num(val)}", 9 if big else 8.5, bold=True, right=True)
        yy -= 5.2 * mm
    if d["letra"] == "B" and t.get("iva"):
        _s(c, L + 3 * mm, tb_bottom + tb_h - 6 * mm, "Régimen de Transparencia Fiscal al Consumidor (Ley 27.743)", 7.5, bold=True)
        _lv(c, L + 3 * mm, tb_bottom + tb_h - 10.5 * mm, "IVA Contenido:", f"$ {D.num(t['iva'])}", 7.5)
        _lv(c, L + 3 * mm, tb_bottom + tb_h - 14.5 * mm, "Otros Impuestos Nacionales Indirectos:", "$ 0,00", 7.5)
    if d["moneda"] != "ARS":
        _lv(c, L + 3 * mm, tb_bottom + tb_h - 6 * mm, "Moneda:", MON_NOMBRE[d["moneda"]], 8)
        _lv(c, L + 3 * mm, tb_bottom + tb_h - 10.5 * mm, "Tipo de cambio:", D.num(d["cotiz"], 2), 8)
    # footer: QR + CAE
    payload = {"ver": 1, "fecha": d["fecha"].isoformat(), "cuit": int(e["cuit"].replace("-", "")), "ptoVta": int(d["pv"]),
               "tipoCmp": COD_CBTE[d["tipo"]], "nroCmp": int(d["nro"]), "importe": float(t["total"]),
               "moneda": MON_ARCA[d["moneda"]], "ctz": float(d.get("cotiz") or 1), "tipoDocRec": rcv["tipo_doc"],
               "nroDocRec": int(rcv["doc"].replace("-", "") or 0), "tipoCodAut": "E", "codAut": int(d["cae"])}
    url = QR_URL + base64.b64encode(json.dumps(payload, separators=(",", ":")).encode()).decode()
    q = D.qr(url, 30 * mm)
    renderPDF.draw(q, c, L, 16 * mm)
    _s(c, L + 35 * mm, 38 * mm, "Comprobante Autorizado", 10, bold=True)
    _s(c, L + 35 * mm, 33.5 * mm, "Esta Agencia no se responsabiliza por los datos", 6.5)
    _s(c, L + 35 * mm, 30.5 * mm, "ingresados en el detalle de la operación", 6.5)
    _s(c, Rr - 45 * mm, 38 * mm, "CAE N°:", 8.5, bold=True, right=True)
    _s(c, Rr - 4 * mm, 38 * mm, d["cae"], 8.5, right=True)
    _s(c, Rr - 45 * mm, 33 * mm, "Fecha de Vto. de CAE:", 8.5, bold=True, right=True)
    _s(c, Rr - 4 * mm, 33 * mm, fmt_d(d["cae_vto"]), 8.5, right=True)
    _s(c, W / 2, 16 * mm, "Pág. 1/1", 8, bold=True, center=True)
    c.setFont("Helvetica", 5.5)
    c.setFillColor(colors.HexColor("#9A9A9A"))
    c.drawString(L, 7 * mm, D.SYNTH_NOTE)
    c.setFillColor(colors.black)


# ------------------------------------------------------------------ issued
EMISOR_BS = {"name": RAZON, "cuit": CUIT, "dom": DOM, "cond": "IVA Responsable Inscripto", "iibb": IIBB,
             "inicio": INICIO_ACT}


def receptor(code):
    cl = CLI[code]
    if cl["code"].startswith("X"):
        doc, pais = CUIT_PAIS[code]
        return {"doc_label": "CUIT", "doc": doc, "tipo_doc": 80, "name": cl["arca_name"], "cond": COND_IVA["EXT"],
                "dom": CLI_DOM[code], "pais": pais}
    return {"doc_label": "CUIT", "doc": cl["cuit"].replace("-", ""), "tipo_doc": 80, "name": cl["arca_name"],
            "cond": COND_IVA[cl["vat_status"]], "dom": CLI_DOM[code]}


@functools.lru_cache(maxsize=None)
def _ocs(code):
    from .cx_cli import oc_list
    return tuple(oc_list(code))


def oc_ref(inv):
    """The client's purchase order the invoice must quote (Lácteos and Ribera reject invoices without it). Only POs that
    already existed on the invoice date: Ribera's 2025 and 2026 retainer POs came a week after the January invoices."""
    code = inv["client"]
    if code not in ("R1", "R3") or inv["tipo"] != "FA":
        return None
    f = dd(inv["fecha"])
    for o in _ocs(code):
        if o["date"] > f:
            continue
        if o["kind"] == "abono" and inv["origen"] == "abono" and (inv["periodo"] or "").startswith(str(o["year"])):
            return o["num"]
        if o["kind"] == "proyecto" and inv["ref"] == o["project"]["id"]:
            return o["num"]
    return None


def issued_doc(inv):
    fecha = dd(inv["fecha"])
    lines = INVL[inv["id"]]
    letra = inv["letra"]
    oc = oc_ref(inv)
    items = []
    for i, l in enumerate(lines, 1):
        neto = money(l["neto"])
        qty = Decimal(l["cantidad"])
        alic = l["alicuota_iva"]
        rate = Decimal(alic.rstrip("%") or "0") / 100
        if letra == "B":
            sub = (neto * (1 + rate)).quantize(Decimal("0.01"))
            price = (money(l["precio_unitario"]) * (1 + rate)).quantize(Decimal("0.01"))
        else:
            sub, price = neto, money(l["precio_unitario"])
        desc = l["descripcion"]
        if oc and i == 1:
            desc += f" - OC N° {oc.replace('OC-', '').replace('OC ', '')}"
        items.append({"code": "", "desc": desc, "qty": qty, "price": price, "sub": sub,
                      "alic": alic if letra == "A" else "", "sub_iva": (neto * (1 + rate)).quantize(Decimal("0.01"))})
    per = inv["periodo"]
    if per:
        y, m = map(int, per.split("-"))
        desde, hasta = dt.date(y, m, 1), month_end(y, m)
    else:
        desde = hasta = fecha
    d = {"emisor": EMISOR_BS, "tipo": inv["tipo"], "letra": letra, "pv": inv["pv"], "nro": inv["numero"], "fecha": fecha,
         "desde": desde, "hasta": hasta, "vto": dd(inv["vto_pago"]), "receptor": receptor(inv["client"]),
         "cond_venta": "Cuenta Corriente" if not inv["client"].startswith("X") else "Transferencia Bancaria",
         "items": items, "moneda": inv["moneda"], "cotiz": Decimal(inv["tipo_cambio"] or "1"),
         "totals": {"neto": money(inv["neto"]), "iva": money(inv["iva"]), "total": money(inv["total"])},
         "cae": inv["cae"], "cae_vto": dd(inv["cae_vto"])}
    if inv["asociado"]:
        a = INV_BY_ID[inv["asociado"]]
        d["asociado"] = (f"Comprobante asociado: Factura {a['letra']} {int(a['pv']):05d}-{int(a['numero']):08d} "
                         f"del {fmt_d(dd(a['fecha']))}")
    if inv["tipo"] == "FE":
        r = d["receptor"]
        d["extra_rows"] = [("Tipo de exportación", "Servicios"), ("País de destino", r["pais"]),
                           ("ID Impositivo", CLI[inv["client"]]["foreign_tax_id"]), ("Forma de pago", "Transferencia bancaria al exterior"),
                           ("Idioma del comprobante", "Español"), ("Incoterms", "-")]
    return d


def issued_path(inv):
    return os.path.join(ARCA, "Emitidas", arca_filename(CUIT, inv["tipo"], inv["pv"], inv["numero"]))


def issued_pdf_bytes(inv):
    p = issued_path(inv)
    with open(p, "rb") as f:
        return f.read()


def build_issued(inv, path=None):
    return arca_pdf(path or issued_path(inv), issued_doc(inv))


# ------------------------------------------------------------------ received
NO_PDF_SUPPLIERS = {"S20", "S21", "S27"}  # billed through their own portals / bank debit; nobody downloads the PDF


def received_has_pdf(r):
    if r["proveedor"] in NO_PDF_SUPPLIERS:
        return False
    return R("rec-pdf", r["id"]).random() > 0.17


def emisor_sup(code):
    s = SUP[code]
    return {"name": s["name"], "razon": s["arca_name"], "cuit": s["cuit"], "dom": SUP_DOM[code],
            "cond": COND_IVA[s["vat_status"]],
            "iibb": s["cuit"].replace("-", ""), "inicio": SUP_IIBB_INICIO[code]}


RECEPTOR_BS = {"doc_label": "CUIT", "doc": CUIT.replace("-", ""), "tipo_doc": 80, "name": RAZON.upper(),
               "cond": "IVA Responsable Inscripto", "dom": DOM}


def uses_arca(code):
    """Monotributistas invoice from Comprobantes en línea; companies from their own systems."""
    return SUP[code]["vat_status"] == "MT"


def _person_habits(code):
    """Each freelancer does it the same way every month: copies in the PDF, sale condition, days to due date."""
    rr = R("habits", code)
    copies = COPIES_3 if rr.random() < 0.55 else ("ORIGINAL",)
    return copies, rr.choice(["Contado", "Cuenta Corriente", "Otra"]), rr.choice([0, 7, 10, 15])


def received_doc(r):
    fecha = dd(r["fecha"])
    tipo = r["tipo"]
    letra = tipo[-1]
    neto, iva, total = money(r["neto"]), money(r["iva"]), money(r["total"])
    _, cond, due = _person_habits(r["proveedor"])
    if letra == "C":
        items = [{"desc": r["concepto"], "qty": Decimal(1), "price": total, "sub": total, "alic": "", "sub_iva": total}]
    else:
        items = [{"desc": r["concepto"], "qty": Decimal(1), "price": neto, "sub": neto, "alic": "21%", "sub_iva": total}]
    return {"emisor": emisor_sup(r["proveedor"]), "tipo": tipo, "letra": letra, "pv": r["pv"], "nro": r["numero"],
            "fecha": fecha, "desde": fecha.replace(day=1), "hasta": month_end(fecha.year, fecha.month),
            "vto": fecha + dt.timedelta(days=due), "receptor": RECEPTOR_BS,
            "cond_venta": cond if letra == "C" else "Cuenta Corriente",
            "items": items, "moneda": "ARS", "cotiz": Decimal(1),
            "totals": {"neto": neto, "iva": iva, "total": total}, "cae": r["cae"],
            "cae_vto": fecha + dt.timedelta(days=10)}


# Companies' own invoice designs (fictional brands). bank: from the supplier's onboarding form (cx_serv.sup_cbu).
SUP_STYLE = {
    "S15": dict(layout="modern", color="#0E5E6F", mark="tri", tagline="Productora audiovisual",
                contact="Av. Belgrano 2560 · (011) 4776-8821 · administracion@farofilms.com.ar", terms="30 días fecha de factura",
                fname="Factura A {pv:04d}-{nro:08d} - Faro Films.pdf"),
    "S16": dict(layout="classic", color="#7A1F2B", mark="rect", tagline="Impresión offset y digital · Packaging",
                contact="(011) 4931-0457 · facturacion@graficabelgrano.com.ar", terms="30 días fecha de factura",
                fname="FAC_A_{pv:04d}_{nro:08d}.pdf"),
    "S17": dict(layout="modern", color="#8A5A00", mark="circle", tagline="Catering para producciones y eventos",
                contact="(011) 4833-1902 · pedidos@saboresdepalermo.com.ar", terms="Contado contra entrega",
                fname="Sabores de Palermo - FA {nro}.pdf"),
    "S18": dict(layout="classic", color="#B5651D", mark="circle", tagline="Alquiler de equipos de cine, foto e iluminación",
                contact="Tel. (011) 4857-3310 · administracion@rentalluzycamara.com.ar",
                terms="30 días fecha de factura", fname="Rental_FA_{pv:04d}-{nro:08d}.pdf"),
    "S22": dict(layout="classic", color="#14325A", mark=None, serif=True,
                tagline="Contadores Públicos · Asesoramiento impositivo, laboral y societario",
                contact="Tel. (011) 4815-2290 · estudio@sarmientogalvan.com.ar",
                terms="15 días de recibida la factura", fname="Factura {nro:05d} Brote Sur.pdf"),
    "S24": dict(layout="modern", color="#C62828", mark="rect", tagline="Mensajería en moto · CABA y GBA",
                contact="(011) 4774-6120 · facturacion@mensajeriarapida.com.ar", terms="Cuenta corriente mensual",
                fname="MRP-FA-{pv:04d}-{nro:08d}.pdf"),
    "S25": dict(layout="classic", color="#2E6B3A", mark="rect", tagline="Librería comercial · Insumos de oficina",
                contact="Tel. (011) 4773-0418 · ventas@libreriathames.com.ar", terms="Cuenta corriente 15 días",
                fname="Libreria Thames FA {nro}.pdf"),
    "S26": dict(layout="modern", color="#4E342E", mark="circle", tagline="Café en grano, vending y máquinas en comodato",
                contact="(011) 4772-5530 · cobranzas@cafeteriaandes.com.ar", terms="Débito automático o transferencia a 10 días",
                fname="ANDES_FA_{pv:04d}{nro:08d}.pdf"),
}


def erp_lines(r):
    """Invoice lines as the supplier's system prints them: [(code, description, qty, unit, unit price, amount)];
    their sum is the invoice net. Production suppliers bill the lines of the accepted quote."""
    from . import cx_serv as V
    code, net = r["proveedor"], money(r["neto"])
    if code == "S15" and r["project"]:
        lines, days = V.faro_budget(r)
        return [("", f"{rub} - {item}", Decimal(qty), unit, (amt / qty).quantize(Q2), amt) for rub, item, qty, unit, amt in lines]
    if code == "S18" and r["project"]:
        items, sub, disc, days = V.rental_items(r)
        out = [(c, desc, Decimal(q * dys), "jornada", price, line) for c, desc, q, dys, price, line in items]
        if disc:
            out.append(("BON-CC", f"Bonificación cuenta corriente ({D.num(disc / sub * 100, 1)} %)", Decimal(1), "", -disc, -disc))
        return out
    if code == "S16" and r["project"]:
        return [("", desc + (f" - {D.num(qty, 0)} unidades" if qty > 1 else ""), Decimal(1), "trabajo", amt, amt)
                for desc, qty, amt in V.imp_lines(r)]
    return [("", r["concepto"], Decimal(1), "servicio", net, net)]


def erp_refs(r):
    """What the supplier's invoice quotes in its observations: the quote or the delivery notes it bills."""
    from . import cx_serv as V
    code = r["proveedor"]
    p = PROY.get(r["project"]) if r["project"] else None
    if code == "S15" and p:
        quote, ok, shoot = V.faro_dates(r)
        return (f"Presupuesto {V.faro_num(r)} aceptado el {fmt_d(ok)} - Proyecto: {p['name']} - Rodaje {fmt_d(shoot)}. "
                f"Contrato marco de producción del 03/02/2025.")
    if code == "S18" and p:
        quote, out, ret = V.rental_dates(r)
        k = V.rental_num(r)
        return (f"Presupuesto N° {k:05d} - Remitos de entrega y devolución {fmt_d(out)} / {fmt_d(ret)} - "
                f"Producción: {p['name']} - Cuenta corriente N° 2025-0147")
    if code == "S16" and p:
        return f"Trabajo: {p['name']} - según presupuesto aceptado - entrega en Gorriti 4870 con remito"
    if code == "S22":
        return "Honorarios según carta de honorarios 2025 y su adenda, con actualización mensual por IPC."
    return ""


def _mark(c, x, y, size, mark, col):
    c.setFillColor(col)
    if mark == "circle":
        c.circle(x + size / 2, y + size / 2, size / 2, fill=1, stroke=0)
    elif mark == "tri":
        p = c.beginPath()
        p.moveTo(x, y)
        p.lineTo(x + size / 2, y + size)
        p.lineTo(x + size, y)
        p.close()
        c.drawPath(p, fill=1, stroke=0)
    elif mark == "rect":
        c.rect(x, y, size, size, fill=1, stroke=0)
    c.setFillColor(colors.black)


def _wrap(c, txt, font, size, width):
    return simpleSplit(D.safe(txt), font, size, width)


def erp_pdf(path, d, r, st):
    """A company's own invoice: letterhead, letter box, issuer and receiver blocks, lines, totals, amount in words,
    observations, bank details and the CAE block with its QR."""
    D.ensure_dir(path)
    from .contratos import letras
    serif = st.get("serif")
    F, FB = ("Times-Roman", "Times-Bold") if serif else ("Helvetica", "Helvetica-Bold")
    col = colors.HexColor(st["color"])
    light = colors.HexColor("#F1F3F4")
    e = d["emisor"]
    c = canvas.Canvas(path, pagesize=A4, invariant=1)
    c.setTitle(D.safe(f"Factura {d['letra']} {int(d['pv']):04d}-{int(d['nro']):08d}"))
    c.setAuthor(D.safe(e["name"]))
    c.setCreator("Sistema de gestión")
    L, Rr = 14 * mm, W - 14 * mm

    def txt(x, y, s, size=8, bold=False, right=False, center=False, color=None):
        c.setFont(FB if bold else F, size)
        c.setFillColor(color or colors.black)
        s = D.safe(s)
        (c.drawRightString if right else c.drawCentredString if center else c.drawString)(x, y, s)
        c.setFillColor(colors.black)

    top = H - 14 * mm
    modern = st["layout"] == "modern"
    if modern:
        c.setFillColor(col)
        c.rect(0, H - 34 * mm, W, 34 * mm, fill=1, stroke=0)
        _mark(c, L, H - 24 * mm, 11 * mm, st["mark"], colors.white)
        txt(L + 15 * mm, H - 17 * mm, e["name"].upper(), 15, True, color=colors.white)
        txt(L + 15 * mm, H - 22.5 * mm, st["tagline"], 8, color=colors.white)
        txt(L, H - 30 * mm, st["contact"], 7.2, color=colors.white)
        txt(Rr, H - 17 * mm, "FACTURA", 18, True, right=True, color=colors.white)
        txt(Rr, H - 23 * mm, f"N° {int(d['pv']):04d}-{int(d['nro']):08d}", 10, True, right=True, color=colors.white)
        txt(Rr, H - 29 * mm, f"Fecha: {fmt_d(d['fecha'])}", 8.5, right=True, color=colors.white)
        # letter box straddling the band
        bx = W / 2 - 8 * mm
        c.setFillColor(colors.white)
        c.setStrokeColor(colors.black)
        c.rect(bx, H - 40 * mm, 16 * mm, 14 * mm, fill=1, stroke=1)
        txt(W / 2, H - 33.5 * mm, d["letra"], 22, True, center=True)
        txt(W / 2, H - 38 * mm, f"Cód. {COD_CBTE[d['tipo']]:02d}", 6.5, True, center=True)
        y = H - 47 * mm
        rows = [("Razón social", e["name"].upper()), ("CUIT", e["cuit"]), ("Ingresos Brutos", e["iibb"]),
                ("Inicio de actividades", fmt_d(e["inicio"])), ("Condición frente al IVA", e["cond"]),
                ("Domicilio comercial", e["dom"])]
        for i, (k, v) in enumerate(rows):
            xx = L if i % 2 == 0 else W / 2 + 4 * mm
            yy = y - (i // 2) * 4.6 * mm
            txt(xx, yy, k + ":", 7.5, True, color=col)
            txt(xx + c.stringWidth(D.safe(k + ": "), FB, 7.5), yy, v, 7.5)
        y -= 16 * mm
    else:
        c.setStrokeColor(colors.black)
        c.setLineWidth(0.7)
        hb = 40 * mm
        c.rect(L, top - hb, Rr - L, hb)
        c.line(W / 2, top - hb, W / 2, top - 14 * mm)
        c.setFillColor(colors.white)
        c.rect(W / 2 - 8 * mm, top - 14 * mm, 16 * mm, 14 * mm, fill=1, stroke=1)
        txt(W / 2, top - 8.5 * mm, d["letra"], 22, True, center=True)
        txt(W / 2, top - 12.5 * mm, f"Cód. {COD_CBTE[d['tipo']]:02d}", 6.5, True, center=True)
        if st["mark"]:
            _mark(c, L + 4 * mm, top - 14 * mm, 9 * mm, st["mark"], col)
            nx = L + 16 * mm
        else:
            nx = L + 4 * mm
        name_lines = _wrap(c, e["name"].upper(), FB, 12.5, W / 2 - nx - 12 * mm)
        yy = top - 8 * mm
        for ln in name_lines[:2]:
            txt(nx, yy, ln, 12.5, True, color=col)
            yy -= 5 * mm
        yy = top - 21 * mm
        for ln in _wrap(c, st["tagline"], F, 7.5, W / 2 - L - 14 * mm)[:2]:
            txt(L + 4 * mm, yy, ln, 7.5, color=colors.HexColor("#444444"))
            yy -= 3.6 * mm
        for ln in _wrap(c, e["dom"], F, 7.5, W / 2 - L - 14 * mm)[:2]:
            txt(L + 4 * mm, yy, ln, 7.5)
            yy -= 3.6 * mm
        for ln in _wrap(c, st["contact"], F, 7, W / 2 - L - 14 * mm)[:2]:
            txt(L + 4 * mm, yy, ln, 7, color=colors.HexColor("#444444"))
            yy -= 3.4 * mm
        x1 = W / 2 + 10 * mm
        txt(x1, top - 8 * mm, "FACTURA", 15, True)
        txt(x1, top - 15 * mm, f"N° {int(d['pv']):04d} - {int(d['nro']):08d}", 10, True)
        txt(x1, top - 20.5 * mm, f"Fecha de emisión: {fmt_d(d['fecha'])}", 8.5)
        for i, (k, v) in enumerate((("C.U.I.T.", e["cuit"]), ("Ingresos Brutos", e["iibb"]),
                                    ("Inicio de actividades", fmt_d(e["inicio"])), ("IVA", e["cond"]))):
            txt(x1, top - (26 + 3.8 * i) * mm, f"{k}: {v}", 7.5)
        y = top - hb - 6 * mm
    # receiver
    rcv = d["receptor"]
    c.setStrokeColor(colors.HexColor("#999999"))
    c.setLineWidth(0.5)
    c.rect(L, y - 18 * mm, Rr - L, 20 * mm)
    txt(L + 3 * mm, y - 3 * mm, "Señor/es:", 7.5, True, color=col)
    txt(L + 20 * mm, y - 3 * mm, rcv["name"], 8.5, True)
    txt(L + 3 * mm, y - 8 * mm, f"Domicilio: {rcv['dom']}", 7.5)
    txt(L + 3 * mm, y - 13 * mm, f"C.U.I.T.: {CUIT}    Condición frente al IVA: {rcv['cond']}", 7.5)
    txt(Rr - 3 * mm, y - 3 * mm, f"Condición de venta: {d['cond_venta']}", 7.5, right=True)
    txt(Rr - 3 * mm, y - 8 * mm, f"Vencimiento: {fmt_d(d['vto'])}", 7.5, right=True)
    if d.get("ref_short"):
        txt(Rr - 3 * mm, y - 13 * mm, d["ref_short"], 7.5, right=True)
    y -= 24 * mm
    # lines
    cols = [("Código", 16), ("Descripción", 86), ("Cant.", 14), ("Unidad", 16), ("Precio unit.", 24), ("Importe", 0)]
    widths = [w * mm for _, w in cols]
    widths[-1] = (Rr - L) - sum(widths[:-1])
    c.setFillColor(col if modern else light)
    c.rect(L, y - 6 * mm, Rr - L, 6 * mm, fill=1, stroke=0)
    x = L
    for (lab, _), w in zip(cols, widths):
        if lab in ("Cant.", "Precio unit.", "Importe"):
            txt(x + w - 1.5 * mm, y - 4.2 * mm, lab, 7.5, True, right=True, color=colors.white if modern else colors.black)
        else:
            txt(x + 1.5 * mm, y - 4.2 * mm, lab, 7.5, True, color=colors.white if modern else colors.black)
        x += w
    y -= 10 * mm
    for k, (code, desc, qty, unit, price, amt) in enumerate(d["erp_lines"]):
        dl = _wrap(c, desc, F, 7.5, widths[1] - 3 * mm)
        h = (3.4 * len(dl) + 2.2) * mm
        if modern and k % 2 == 1:
            c.setFillColor(light)
            c.rect(L, y - h + 3.2 * mm, Rr - L, h, fill=1, stroke=0)
        vals = [code, None, D.num(qty, 0 if qty == int(qty) else 2), unit, D.num(price), D.num(amt)]
        x = L
        for j, (v, w) in enumerate(zip(vals, widths)):
            if j == 1:
                for m, ln in enumerate(dl):
                    txt(x + 1.5 * mm, y - m * 3.4 * mm, ln, 7.5)
            elif j in (2, 4, 5):
                txt(x + w - 1.5 * mm, y, v, 7.5, right=True)
            else:
                txt(x + 1.5 * mm, y, v, 7.5)
            x += w
        y -= h
    c.setStrokeColor(colors.HexColor("#999999"))
    c.line(L, y + 1 * mm, Rr, y + 1 * mm)
    # totals
    t = d["totals"]
    ty = 78 * mm
    rows = [("Subtotal neto gravado", t["neto"]), ("IVA 21 %", t["iva"]), ("TOTAL", t["total"])]
    for i, (k, v) in enumerate(rows):
        big = k == "TOTAL"
        if big:
            c.setFillColor(col if modern else light)
            c.rect(Rr - 72 * mm, ty - i * 6 * mm - 2 * mm, 72 * mm, 6.5 * mm, fill=1, stroke=0)
        txt(Rr - 40 * mm, ty - i * 6 * mm, k, 9 if big else 8, True, right=True,
            color=colors.white if (big and modern) else colors.black)
        txt(Rr - 3 * mm, ty - i * 6 * mm, f"$ {D.num(v)}", 9.5 if big else 8, big, right=True,
            color=colors.white if (big and modern) else colors.black)
    tot = t["total"]
    cents = int(round((tot - int(tot)) * 100))
    words = f"Son pesos {letras(int(tot))} con {cents:02d}/100."
    wy = ty + 2 * mm
    for ln in _wrap(c, words, F, 7.5, 95 * mm)[:3]:
        txt(L, wy, ln, 7.5)
        wy -= 3.6 * mm
    oy = wy - 2 * mm
    if d.get("refs"):
        txt(L, oy, "Observaciones:", 7.5, True, color=col)
        oy -= 3.6 * mm
        for ln in _wrap(c, d["refs"], F, 7, 100 * mm)[:4]:
            txt(L, oy, ln, 7)
            oy -= 3.3 * mm
    if d.get("bank"):
        bn, cb = d["bank"]
        for i, ln in enumerate(_wrap(c, f"Pagos por transferencia: {bn} - CBU {cb} - Titular: {d['emisor']['name']}",
                                     F, 7, 100 * mm)[:2]):
            txt(L, oy - 1.5 * mm - i * 3.3 * mm, ln, 7, color=colors.HexColor("#333333"))
    # CAE block
    c.setStrokeColor(colors.HexColor("#999999"))
    c.line(L, 44 * mm, Rr, 44 * mm)
    payload = {"ver": 1, "fecha": d["fecha"].isoformat(), "cuit": int(e["cuit"].replace("-", "")), "ptoVta": int(d["pv"]),
               "tipoCmp": COD_CBTE[d["tipo"]], "nroCmp": int(d["nro"]), "importe": float(t["total"]), "moneda": "PES",
               "ctz": 1, "tipoDocRec": 80, "nroDocRec": int(CUIT.replace("-", "")), "tipoCodAut": "E", "codAut": int(d["cae"])}
    q = D.qr(QR_URL + base64.b64encode(json.dumps(payload, separators=(",", ":")).encode()).decode(), 27 * mm)
    renderPDF.draw(q, c, L, 14 * mm)
    txt(L + 32 * mm, 36 * mm, "Comprobante electrónico autorizado", 8, True)
    txt(L + 32 * mm, 32 * mm, f"Condiciones de pago: {st['terms']}", 7)
    txt(Rr, 36 * mm, f"CAE N°: {d['cae']}", 8.5, True, right=True)
    txt(Rr, 31.5 * mm, f"Vencimiento CAE: {fmt_d(d['cae_vto'])}", 8, right=True)
    txt(Rr, 17 * mm, "Original", 7, right=True, color=colors.HexColor("#666666"))
    c.setFont("Helvetica", 5.5)
    c.setFillColor(colors.HexColor("#9A9A9A"))
    c.drawString(L, 7 * mm, D.SYNTH_NOTE)
    c.showPage()
    c.save()
    return path


def received_path(r):
    code = r["proveedor"]
    if uses_arca(code):
        return os.path.join(ARCA, "Recibidas", arca_filename(SUP[code]["cuit"], r["tipo"], r["pv"], r["numero"]))
    return os.path.join(ARCA, "Recibidas", SUP_STYLE[code]["fname"].format(pv=int(r["pv"]), nro=int(r["numero"])))


def build_received(r, path=None):
    code = r["proveedor"]
    d = received_doc(r)
    path = path or received_path(r)
    if uses_arca(code):
        return arca_pdf(path, d, _person_habits(code)[0])
    from . import cx_serv as V
    st = SUP_STYLE[code]
    d["cond_venta"] = "Cuenta corriente" if "Contado" not in st["terms"] else "Contado"
    d["erp_lines"] = erp_lines(r)
    assert sum(x[5] for x in d["erp_lines"]) == money(r["neto"]), r["id"]
    d["refs"] = erp_refs(r)
    if code in V.FICT_BANKS:
        d["bank"] = V.sup_cbu(code)
    if code == "S15" and r["project"]:
        d["ref_short"] = f"Presupuesto {V.faro_num(r)}"
    return erp_pdf(path, d, r, st)


# ------------------------------------------------------------------ Mis Comprobantes exports
HDR = ["Fecha", "Tipo", "Punto de Venta", "Número Desde", "Número Hasta", "Cód. Autorización", "Tipo Doc. {who}",
       "Nro. Doc. {who}", "Denominación {who}", "Tipo Cambio", "Moneda", "Imp. Neto Gravado", "Imp. Neto No Gravado",
       "Imp. Op. Exentas", "Otros Tributos", "IVA", "Imp. Total"]


def _mis(path, title, who, data):
    hdr = [h.format(who=who) for h in HDR]
    D.xlsx(path, [{"name": "Hoja1", "rows": [[title]] + [hdr] + data, "bold_rows": [0, 1], "freeze": "A3",
                   "formats": {0: "DD/MM/YYYY", 9: "#,##0.000000"}}], creator="ARCA", when=dt.datetime(2026, 12, 2, 10, 14))


def mis_comprobantes():
    for year, rng in ((2025, ("2025-01-01", "2025-12-31")), (2026, ("2026-01-01", "2026-11-30"))):
        em = []
        for inv in sorted(INV, key=lambda x: (x["fecha"], x["tipo"], int(x["numero"]))):
            if not rng[0] <= inv["fecha"] <= rng[1]:
                continue
            r = receptor(inv["client"])
            sign = Decimal(1)
            em.append([dd(inv["fecha"]), MIS_CBTE[inv["tipo"]], int(inv["pv"]), int(inv["numero"]), int(inv["numero"]),
                       inv["cae"], "CUIT", int(r["doc"]), r["name"], Decimal(inv["tipo_cambio"] or 1),
                       {"ARS": "$", "USD": "USD", "EUR": "EUR"}[inv["moneda"]],
                       money(inv["neto"]) * sign if inv["letra"] != "E" else Decimal(0),
                       Decimal(0), money(inv["neto"]) if inv["letra"] == "E" else Decimal(0), Decimal(0),
                       money(inv["iva"]), money(inv["total"])])
        _mis(os.path.join(ARCA, "Emitidas", f"Mis Comprobantes Emitidos - CUIT {CUIT.replace('-', '')} - {year}.xlsx"),
             f"Mis Comprobantes Emitidos - CUIT {CUIT.replace('-', '')}", "Receptor", em)
        rc = []
        for r in sorted(REC, key=lambda x: (x["fecha"], x["proveedor"], int(x["numero"]))):
            if not rng[0] <= r["fecha"] <= rng[1]:
                continue
            s = SUP[r["proveedor"]]
            C = r["tipo"] == "FC"
            rc.append([dd(r["fecha"]), MIS_CBTE[r["tipo"]], int(r["pv"]), int(r["numero"]), int(r["numero"]), r["cae"],
                       "CUIT", int(s["cuit"].replace("-", "")), s["arca_name"], Decimal(1), "$",
                       Decimal(0) if C else money(r["neto"]), Decimal(0), Decimal(0), Decimal(0),
                       money(r["iva"]), money(r["total"])])
        _mis(os.path.join(ARCA, "Recibidas", f"Mis Comprobantes Recibidos - CUIT {CUIT.replace('-', '')} - {year}.xlsx"),
             f"Mis Comprobantes Recibidos - CUIT {CUIT.replace('-', '')}", "Emisor", rc)


def run():
    n = {"emitidas": 0, "recibidas": 0}
    for inv in INV:
        build_issued(inv)
        n["emitidas"] += 1
    for r in REC:
        if received_has_pdf(r):
            build_received(r)
            n["recibidas"] += 1
    mis_comprobantes()
    return n
