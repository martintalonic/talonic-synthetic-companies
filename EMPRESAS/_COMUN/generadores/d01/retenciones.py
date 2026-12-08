"""Brote Sur (01): withholding certificates received from clients, as saved in Drive
(Administración/Retenciones sufridas/<año>/).

Every client that withholds sends them from its own system, and each looks different:
  R1 Lácteos del Plata (SAP): one "Aviso de pago" per payment: the remittance page, then one certificate per tax
     (Ganancias, IIBB CABA, IVA). File AvisoPago_<doc>.pdf, as it comes attached to the e-mail.
  R3 Grupo Ribera (Tango): "Orden de pago" with the Ganancias and IIBB certificates.
  R2 Bodega Cuesta Alta: prints its IIBB certificate, signs and stamps it, and sends a scan.
  P1 Andina Farma: two separate PDFs per payment (Ganancias, IIBB) from its supplier portal.
  P12 Distribuidora Norte Grande: a short IIBB constancia.
Amounts, dates and certificate numbers come from retenciones.csv (2025-2026) and fin.OPEN_RET (opening collections of
the 2024 invoices). The certificate's Ganancias calculation shows the month's running total for that agent: payments
made earlier in the month, the non-taxable minimum (once a month) and the withholdings already made.
A few certificates never reached Drive; retenciones_documentos.csv in the ground truth lists every certificate, the
file it is in, or that it is missing."""
import csv
import datetime as dt
import os
import tempfile
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

from . import fin as F
from .base import (D, R, V, DRIVE, CLI, CLI_DOM, COB, INV, INV_BY_ID, INVL, APL_BY_COB, RET, CUIT, RAZON, CVU, BANCO,
                   CBU, MESES, dd, money, Q2)

W, H = A4
ZERO = Decimal("0.00")
BASE_DIR = os.path.join(DRIVE, "Administración", "Retenciones sufridas")
BS_IIBB = "1287413-05"
BS_DOM_UP = ("GORRITI 4870 2 PISO", "C1414 CIUDAD AUTONOMA DE BUENOS AIRES")
BS_DOM = "Gorriti 4870, 2° piso - Ciudad Autónoma de Buenos Aires (C1414)"

GAN_IMP = "217 - Impuesto a las Ganancias"
GAN_REG = "094 - Locaciones de obra y/o servicios no ejecutados en relación de dependencia"
IVA_IMP = "767 - Impuesto al Valor Agregado"
IVA_REG = "RG (AFIP) 2854 - Prestaciones de servicios (80 % del impuesto facturado)"
IIBB_REG = "Régimen general de retención - Res. 939/AGIP/2013"

# withholding agents (fiction): AGIP agent number, signatory
AGENT = {
    "R1": dict(agip="0912874-01", firma=("Cr. Marcelo D. Aguirre", "Jefe de Impuestos"), tel="(0351) 497-2100 int. 318",
               mail="proveedores@lacteosdelplata.com.ar"),
    "R3": dict(agip="1180455-07", firma=("Lic. Andrea Pagano", "Tesorería"), tel="(011) 4871-6600",
               mail="tesoreria@gruporibera.com.ar"),
    "R2": dict(agip="1307719-03", firma=("Hugo Sardi", "Administración"), tel="(0261) 488-0915",
               mail="administracion@cuestaalta.com.ar"),
    "P1": dict(agip="0844216-02", firma=("Cra. Silvina Rocca", "Gerencia de Impuestos"), tel="(011) 4756-3300",
               mail="proveedores@andinafarma.com.ar"),
    "P12": dict(agip="1418093-09", firma=("Ramón E. Paz", "Administración"), tel="(0381) 433-7712",
                mail="pagos@nortegrande.com.ar"),
}
TAX_LABEL = {"ganancias": "Impuesto a las Ganancias", "iibb": "Ingresos Brutos CABA", "iva": "IVA"}
TAX_ORDER = {"ganancias": 0, "iibb": 1, "iva": 2}


def n(x):
    return D.num(x)


def d_sap(d):
    return d.strftime("%d.%m.%Y")


def d_ar(d):
    return d.strftime("%d/%m/%Y")


def letras_pesos(x):
    from .contratos import letras
    x = money(x)
    ent = int(x)
    cent = int((x - ent) * 100)
    return f"{letras(ent)} con {cent:02d}/100"


def inv_parts(inv_id):
    """'FA 00003-00001287' -> ('FA', 3, 1287)"""
    t, rest = inv_id.split(" ")
    pv, nro = rest.split("-")
    return t, int(pv), int(nro)


def inv_short(inv_id):
    t, pv, nro = inv_parts(inv_id)
    return f"{pv:04d}-{nro:08d}"


# ------------------------------------------------------------------ payments that carry withholdings
def _payments():
    """One entry per payment with withholdings: agent, date, the invoice it settles, the withholdings, the amount paid."""
    out = []
    by_cob = defaultdict(list)
    for r in RET:
        by_cob[r["cobro"]].append(r)
    for c in COB:
        rets = by_cob.get(c["id"])
        if not rets:
            continue
        apl = APL_BY_COB[c["id"]]
        assert len(apl) == 1, c["id"]
        inv = INV_BY_ID[apl[0]["comprobante"]]
        desc = INVL[inv["id"]][0]["descripcion"] if INVL[inv["id"]] else ""
        nc = [(x["id"], dd(x["fecha"]), money(x["total"])) for x in INV
              if x["asociado"] == inv["id"] and x["tipo"].startswith("NC") and x["fecha"] <= c["fecha"]]
        out.append(dict(id=c["id"], agent=c["client"], fecha=dd(c["fecha"]), inv=inv["id"], inv_fecha=dd(inv["fecha"]),
                        neto=money(inv["neto"]), iva=money(inv["iva"]), total=money(inv["total"]), desc=desc, nc=nc,
                        rets=sorted(rets, key=lambda x: TAX_ORDER[x["tipo"]]), pagado=money(c["importe"]),
                        ref=c["referencia"], via="cvu", inv_row=inv))
    for o in F.OPEN_AR:
        if not o["rets"]:
            continue
        out.append(dict(id=o["id"], agent=o["client"], fecha=dd(o["fecha"]), inv=o["invoice"], inv_fecha=o["fecha_factura"],
                        neto=money(o["neto"]), iva=money(o["iva"]), total=money(o["total"]), desc=o["concepto"], nc=[],
                        rets=sorted(o["rets"], key=lambda x: TAX_ORDER[x["tipo"]]), pagado=money(o["importe"]),
                        ref="", via="cbu", inv_row=None))
    for p in out:
        p["aplicado"] = p["total"] - sum(x[2] for x in p["nc"])
        assert p["aplicado"] - sum(money(r["importe"]) for r in p["rets"]) == p["pagado"], p["id"]
    return sorted(out, key=lambda p: (p["fecha"], p["agent"], p["id"]))


PAYMENTS = _payments()


def _gan_running():
    """For each Ganancias withholding: the month's earlier payments and withholdings of the same agent."""
    rows = []
    for p in PAYMENTS:
        for r in p["rets"]:
            if r["tipo"] == "ganancias":
                rows.append((p["agent"], p["fecha"], r["certificado"], r))
    rows.sort(key=lambda x: (x[0], x[1], x[2]))
    acc = defaultdict(lambda: [ZERO, ZERO, False])
    out = {}
    for agent, f, cert, r in rows:
        k = (agent, f.year, f.month)
        prev_base, prev_ret, mns_used = acc[k]
        base, mns, imp = money(r["base"]), money(r["minimo_no_sujeto"]), money(r["importe"])
        acum = prev_base + base
        mns_tot = F.GAN_MNS
        sujeto = acum - mns_tot
        ret_acum = (sujeto * Decimal("0.02")).quantize(Q2, ROUND_HALF_UP)
        assert abs(ret_acum - prev_ret - imp) <= Decimal("0.02"), (cert, ret_acum, prev_ret, imp)
        assert (mns > 0) == (not mns_used), cert
        out[cert] = dict(prev_base=prev_base, base=base, acum=acum, mns=mns_tot, sujeto=sujeto, ret_acum=prev_ret + imp,
                         prev_ret=prev_ret, imp=imp)
        acc[k] = [acum, prev_ret + imp, True]
    return out


GAN_CALC = _gan_running()


def _numbers():
    """The agents' own payment-document numbers: Lácteos' SAP payment documents (the transfer says PAGO PROV <last 5>),
    Ribera's Tango payment orders, Andina Farma's portal OPs. Opening payments (Jan-Feb 2025) fall in between."""
    nums = {}
    r1 = [p for p in PAYMENTS if p["agent"] == "R1"]
    known = [(p["fecha"], int(p["ref"].split()[-1])) for p in r1 if p["ref"]]
    for p in r1:
        if p["ref"]:
            nums[p["id"]] = 1500000000 + int(p["ref"].split()[-1])
    for p in r1:
        if p["ref"]:
            continue
        prev = max([v for f, v in known if f < p["fecha"]], default=None)
        nxt = min(v for f, v in known if f > p["fecha"])
        rr = R("sap-pago", p["id"])
        k = nxt - rr.randint(380, 560) if prev is None else prev + rr.randint((nxt - prev) // 5, (nxt - prev) // 3)
        nums[p["id"]] = 1500000000 + k
        known.append((p["fecha"], k))
    r3 = [p for p in PAYMENTS if p["agent"] == "R3"]
    op = 18204
    last = None
    for p in r3:
        if last:
            op += max(3, (p["fecha"] - last).days * R("ribera-op", p["id"]).randint(4, 9))
        nums[p["id"]] = op
        last = p["fecha"]
    for p in PAYMENTS:
        if p["agent"] == "P1":
            nums[p["id"]] = int(p["ref"].split()[-1])
    return nums


PAYNUM = _numbers()


def sap_doc_factura(p):
    """SAP FI document of the vendor invoice in Lácteos' books (posted a few days after the invoice date)."""
    rr = R("sap-fi", p["inv"])
    day = (p["inv_fecha"] - dt.date(2024, 1, 1)).days
    return 5105000000 + day * 37 + rr.randint(0, 30)


def sap_texto(p):
    if p["inv_row"] is not None:
        from .arca import oc_ref
        oc = oc_ref(p["inv_row"])
        if oc:
            return f"OC {oc.replace('OC-', '')}"
    t = p["desc"].replace("Abono mensual de servicios de comunicación", "Abono").replace(" – ", " ")
    return t[:30]


# ------------------------------------------------------------------ drawing helpers
class Pen:
    def __init__(self, c, font="Helvetica", bold="Helvetica-Bold"):
        self.c, self.f, self.fb = c, font, bold

    def t(self, x, y, s, size=8, bold=False, right=False, center=False, color=None, font=None):
        c = self.c
        c.setFont(font or (self.fb if bold else self.f), size)
        c.setFillColor(color or colors.black)
        s = D.safe(str(s))
        (c.drawRightString if right else c.drawCentredString if center else c.drawString)(x, y, s)

    def para(self, x, y, s, width, size=8, lead=None, bold=False, color=None):
        lead = lead or size * 1.3
        for i, ln in enumerate(simpleSplit(D.safe(s), self.fb if bold else self.f, size, width)):
            self.t(x, y - i * lead, ln, size, bold, color=color)
        return y - (len(simpleSplit(D.safe(s), self.fb if bold else self.f, size, width))) * lead

    def hline(self, x1, x2, y, w=0.5, color=colors.black, dash=None):
        c = self.c
        c.setStrokeColor(color)
        c.setLineWidth(w)
        if dash:
            c.setDash(*dash)
        c.line(x1, y, x2, y)
        c.setDash()

    def box(self, x, y, w, h, lw=0.6, fill=None, stroke=colors.black):
        c = self.c
        c.setLineWidth(lw)
        if stroke is not None:
            c.setStrokeColor(stroke)
        if fill is not None:
            c.setFillColor(fill)
        c.rect(x, y, w, h, fill=1 if fill is not None else 0, stroke=1 if stroke is not None else 0)
        c.setFillColor(colors.black)


def _new_canvas(path, title, author, creator):
    D.ensure_dir(path)
    c = canvas.Canvas(path, pagesize=A4, invariant=1)
    c.setTitle(D.safe(title))
    c.setAuthor(D.safe(author))
    c.setCreator(D.safe(creator))
    c.setProducer(D.safe(creator))
    return c


def _note(c):
    c.setFont("Helvetica", 5.5)
    c.setFillColor(colors.HexColor("#9A9A9A"))
    c.drawString(14 * mm, 6 * mm, D.SYNTH_NOTE)
    c.setFillColor(colors.black)


def _gan_rows(cert, fmt=n):
    g = GAN_CALC[cert]
    return [("Pagos anteriores del mes (netos de IVA)", fmt(g["prev_base"])),
            ("Importe del presente pago (neto de IVA)", fmt(g["base"])),
            ("Total acumulado del mes", fmt(g["acum"])),
            ("Mínimo no sujeto a retención", fmt(g["mns"])),
            ("Base sujeta a retención", fmt(g["sujeto"])),
            ("Alícuota", "2,00 %"),
            ("Retención acumulada del mes", fmt(g["ret_acum"])),
            ("Retenciones anteriores del mes", fmt(g["prev_ret"])),
            ("Retención del presente pago", fmt(g["imp"]))]


# ------------------------------------------------------------------ R1 Lácteos del Plata (SAP)
SAP_BLUE = colors.HexColor("#1D4E89")


def _lacteos_logo(c, x, y):
    c.setFillColor(SAP_BLUE)
    p = c.beginPath()
    p.moveTo(x + 5 * mm, y + 12 * mm)
    p.curveTo(x + 1 * mm, y + 6 * mm, x, y + 3 * mm, x + 5 * mm, y)
    p.curveTo(x + 10 * mm, y + 3 * mm, x + 9 * mm, y + 6 * mm, x + 5 * mm, y + 12 * mm)
    c.drawPath(p, fill=1, stroke=0)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(x + 12 * mm, y + 6.5 * mm, "Lácteos del Plata")
    c.setFont("Helvetica", 6.5)
    c.setFillColor(colors.HexColor("#4A6A8F"))
    c.drawString(x + 12 * mm, y + 2.5 * mm, "Calidad que nace en el campo")
    c.setFillColor(colors.black)


def _sap_header(c, pen, doc, f, page, pages):
    _lacteos_logo(c, 14 * mm, H - 26 * mm)
    pen.t(W - 14 * mm, H - 17 * mm, f"Página {page} de {pages}", 7.5, right=True)
    pen.t(W - 14 * mm, H - 21 * mm, f"Doc. pago {doc} / {d_sap(f)}", 7.5, right=True)
    pen.hline(14 * mm, W - 14 * mm, H - 29 * mm, 0.8, SAP_BLUE)


def _sap_cert(c, pen, p, r, doc, page, pages):
    ag = CLI["R1"]
    _sap_header(c, pen, doc, p["fecha"], page, pages)
    y = H - 40 * mm
    tit = {"ganancias": "CERTIFICADO DE RETENCION - IMPUESTO A LAS GANANCIAS",
           "iibb": "CERTIFICADO DE RETENCION - INGRESOS BRUTOS C.A.B.A.",
           "iva": "CERTIFICADO DE RETENCION - IMPUESTO AL VALOR AGREGADO"}[r["tipo"]]
    pen.t(W / 2, y, tit, 10, bold=True, center=True)
    pen.t(W / 2, y - 5 * mm, f"Nro. {r['certificado']}          Fecha {d_sap(dd(r['fecha']))}", 9, center=True)
    y -= 15 * mm
    L = 18 * mm

    def sec(title, rows, y):
        pen.t(L, y, title, 8.5, bold=True)
        pen.hline(L, W - 18 * mm, y - 1.5 * mm, 0.4)
        y -= 6 * mm
        for k, v in rows:
            pen.t(L + 2 * mm, y, k, 8.5)
            pen.t(L + 62 * mm, y, v, 8.5)
            y -= 4.6 * mm
        return y - 3 * mm

    y = sec("A. DATOS DEL AGENTE DE RETENCION", [
        ("Denominación", "LACTEOS DEL PLATA S.A."), ("C.U.I.T.", ag["cuit"]),
        ("Domicilio", "AV. CIRCUNVALACION AGUSTIN TOSCO 3450 - X5008 CORDOBA"),
        ("Nro. agente AGIP" if r["tipo"] == "iibb" else "Condición", AGENT["R1"]["agip"] if r["tipo"] == "iibb"
         else "Agente de retención SICORE")], y)
    y = sec("B. DATOS DEL SUJETO RETENIDO", [
        ("Denominación", "BROTE SUR COMUNICACION S.R.L."), ("C.U.I.T.", CUIT), ("Domicilio", " - ".join(BS_DOM_UP)),
        ("Nro. Ingresos Brutos" if r["tipo"] == "iibb" else "Nro. de acreedor",
         f"{BS_IIBB} (Contribuyente local CABA)" if r["tipo"] == "iibb" else "1002231")], y)
    base = money(r["base"])
    imp = money(r["importe"])
    if r["tipo"] == "ganancias":
        rows = [("Impuesto", GAN_IMP), ("Régimen", "094 - Locaciones de obra/servicios no en rel. de dependencia"),
                ("Comprobante que origina", f"Documento de pago {doc} del {d_sap(p['fecha'])}"),
                ("Factura del proveedor", f"A {inv_short(p['inv'])} del {d_sap(p['inv_fecha'])}"),
                ("Monto del comprobante", f"{n(p['total'])}  (neto gravado {n(p['neto'])})")]
    elif r["tipo"] == "iibb":
        rows = [("Impuesto", "Ingresos Brutos - Ciudad Autónoma de Buenos Aires"), ("Régimen", IIBB_REG),
                ("Comprobante que origina", f"Documento de pago {doc} del {d_sap(p['fecha'])}"),
                ("Factura del proveedor", f"A {inv_short(p['inv'])} del {d_sap(p['inv_fecha'])}"),
                ("Base imponible", n(base)), ("Alícuota (padrón AGIP)", "1,50 %")]
    else:
        rows = [("Impuesto", IVA_IMP), ("Régimen", "RG (AFIP) 2854 - Prestaciones de servicios"),
                ("Comprobante que origina", f"Documento de pago {doc} del {d_sap(p['fecha'])}"),
                ("Factura del proveedor", f"A {inv_short(p['inv'])} del {d_sap(p['inv_fecha'])}"),
                ("IVA facturado", n(base)), ("Porcentaje de retención", "80,00 %")]
    y = sec("C. DATOS DE LA RETENCION PRACTICADA", rows, y)
    if r["tipo"] == "ganancias":
        pen.t(L, y, "Detalle del cálculo (acumulado mensual)", 8.5, bold=True)
        y -= 6 * mm
        for k, v in _gan_rows(r["certificado"]):
            pen.t(L + 2 * mm, y, k, 8.5)
            pen.t(L + 110 * mm, y, v, 8.5, right=True)
            y -= 4.6 * mm
        y -= 3 * mm
    pen.box(L, y - 9 * mm, W - 36 * mm, 11 * mm, 0.6, fill=colors.HexColor("#EEF2F7"))
    pen.t(L + 3 * mm, y - 4.5 * mm, "IMPORTE RETENIDO  ARS", 10, bold=True)
    pen.t(W - 21 * mm, y - 4.5 * mm, n(imp), 11, bold=True, right=True)
    y -= 15 * mm
    pen.para(L, y, f"Son pesos {letras_pesos(imp)}.", W - 36 * mm, 8.5)
    y -= 22 * mm
    sig = D.Signature(f"lacteos-firma-{r['tipo']}", w=42 * mm, h_=12 * mm)
    sig.drawOn(c, W - 75 * mm, y)
    pen.hline(W - 80 * mm, W - 22 * mm, y - 1 * mm, 0.4)
    pen.t(W - 51 * mm, y - 5 * mm, AGENT["R1"]["firma"][0], 8, center=True)
    pen.t(W - 51 * mm, y - 9 * mm, f"{AGENT['R1']['firma'][1]} - Lácteos del Plata S.A.", 7.5, center=True)
    pen.t(L, 18 * mm, "Certificado emitido según RG (AFIP) 2233 - SICORE. Firma digitalizada.", 6.8,
          color=colors.HexColor("#555555"))


def build_r1(p, path):
    doc = PAYNUM[p["id"]]
    c = _new_canvas(path, f"Aviso de pago {doc}", "Lacteos del Plata S.A.", "SAP NetWeaver")
    pen = Pen(c, "Courier", "Courier-Bold")
    pages = 1 + len(p["rets"])
    _sap_header(c, pen, doc, p["fecha"], 1, pages)
    hp = Pen(c)
    hp.t(14 * mm, H - 35 * mm, "Lácteos del Plata S.A. · Av. Circunvalación Agustín Tosco 3450 · X5008 Córdoba · "
                               f"CUIT {CLI['R1']['cuit']}", 7, color=colors.HexColor("#555555"))
    hp.t(W - 14 * mm, H - 44 * mm, "AVISO DE PAGO", 15, bold=True, right=True, color=SAP_BLUE)
    y = H - 52 * mm
    for k, v in (("Documento de pago", str(doc)), ("Fecha de pago", d_sap(p["fecha"])), ("Sociedad", "1000"),
                 ("Nro. de acreedor", "1002231"), ("Moneda", "ARS")):
        pen.t(W - 85 * mm, y, f"{k:<20}{v:>14}", 8.5)
        y -= 4.3 * mm
    y = H - 52 * mm
    for ln in ["BROTE SUR COMUNICACION S.R.L.", *BS_DOM_UP, f"CUIT {CUIT}"]:
        pen.t(18 * mm, y, ln, 9)
        y -= 4.5 * mm
    y = H - 85 * mm
    pen.t(18 * mm, y, "Estimados señores:", 8.5)
    y -= 5 * mm
    via = "transferencia a su cuenta" if p["via"] == "cbu" else "transferencia a su cuenta"
    pen.para(18 * mm, y, f"Les informamos que con fecha {d_sap(p['fecha'])} hemos efectuado el pago de las partidas "
                         f"detalladas a continuación, mediante {via}, neto de las retenciones practicadas.",
             W - 36 * mm, 8.5)
    y -= 14 * mm
    cols = [18, 50, 74, 100, 150]
    hdr = ["Su referencia", "Fecha doc", "Nro doc SAP", "Texto", "Importe bruto"]
    pen.hline(18 * mm, W - 18 * mm, y + 3.5 * mm, 0.5)
    for x, h_ in zip(cols, hdr):
        if h_ == "Importe bruto":
            pen.t(W - 18 * mm, y, h_, 8, bold=True, right=True)
        else:
            pen.t(x * mm, y, h_, 8, bold=True)
    pen.hline(18 * mm, W - 18 * mm, y - 1.8 * mm, 0.5)
    y -= 6 * mm
    pen.t(18 * mm, y, inv_short(p["inv"]), 8)
    pen.t(50 * mm, y, d_sap(p["inv_fecha"]), 8)
    pen.t(74 * mm, y, str(sap_doc_factura(p)), 8)
    pen.t(100 * mm, y, sap_texto(p).upper(), 8)
    pen.t(W - 18 * mm, y, n(p["total"]), 8, right=True)
    y -= 5 * mm
    pen.hline(130 * mm, W - 18 * mm, y + 2 * mm, 0.3)
    pen.t(130 * mm, y - 1 * mm, "Total partidas", 8)
    pen.t(W - 18 * mm, y - 1 * mm, n(p["total"]), 8, right=True)
    y -= 12 * mm
    pen.t(18 * mm, y, "Retenciones practicadas", 8.5, bold=True)
    y -= 5 * mm
    for x, h_ in zip((18, 30, 92), ("Tipo", "Descripción", "Certificado")):
        pen.t(x * mm, y, h_, 8, bold=True)
    pen.t(158 * mm, y, "Base imponible", 8, bold=True, right=True)
    pen.t(W - 18 * mm, y, "Importe", 8, bold=True, right=True)
    pen.hline(18 * mm, W - 18 * mm, y - 1.8 * mm, 0.5)
    y -= 6 * mm
    desc = {"ganancias": "Ganancias RG 830 Reg. 094", "iibb": "IIBB CABA - AGIP 1,50%", "iva": "IVA RG 2854 80%"}
    code = {"ganancias": "GAN", "iibb": "IIBB", "iva": "IVA"}
    for r in p["rets"]:
        base = GAN_CALC[r["certificado"]]["sujeto"] if r["tipo"] == "ganancias" else money(r["base"])
        pen.t(18 * mm, y, code[r["tipo"]], 8)
        pen.t(30 * mm, y, desc[r["tipo"]], 8)
        pen.t(92 * mm, y, r["certificado"], 8)
        pen.t(158 * mm, y, n(base), 8, right=True)
        pen.t(W - 18 * mm, y, n(money(r["importe"])), 8, right=True)
        y -= 4.6 * mm
    tot_ret = sum(money(r["importe"]) for r in p["rets"])
    pen.hline(130 * mm, W - 18 * mm, y + 2 * mm, 0.3)
    pen.t(130 * mm, y - 1 * mm, "Total retenciones", 8)
    pen.t(W - 18 * mm, y - 1 * mm, n(tot_ret), 8, right=True)
    y -= 9 * mm
    pen.box(125 * mm, y - 3 * mm, W - 143 * mm, 8 * mm, 0.8, fill=colors.HexColor("#EEF2F7"))
    pen.t(128 * mm, y, "IMPORTE TRANSFERIDO", 9, bold=True)
    pen.t(W - 20 * mm, y, n(p["pagado"]), 9, bold=True, right=True)
    y -= 16 * mm
    if p["via"] == "cvu":
        dest = [("Vía de pago", "T - Transferencia"), ("Cuenta destino", f"CVU {CVU}"),
                ("Referencia", f"PAGO PROV {str(doc)[-5:]}")]
    else:
        dest = [("Vía de pago", "T - Transferencia"), ("Cuenta destino", f"CBU {CBU}"),
                ("Banco", BANCO.upper()), ("Referencia", f"PAGO PROV {str(doc)[-5:]}")]
    for k, v in dest:
        pen.t(18 * mm, y, f"{k:<18}{v}", 8.5)
        y -= 4.5 * mm
    y -= 6 * mm
    pen.para(18 * mm, y, "Los certificados de retención se adjuntan en las páginas siguientes. Ante cualquier consulta "
                         f"comunicarse con Cuentas a Pagar: {AGENT['R1']['mail']} - Tel. {AGENT['R1']['tel']}.",
             W - 36 * mm, 8)
    pen.t(18 * mm, 18 * mm, "Documento generado automáticamente. No requiere firma.", 7, color=colors.HexColor("#555555"))
    _note(c)
    c.showPage()
    for i, r in enumerate(p["rets"], 2):
        _sap_cert(c, pen, p, r, doc, i, pages)
        _note(c)
        c.showPage()
    c.save()
    return path


# ------------------------------------------------------------------ R3 Grupo Ribera (Tango)
RIB = colors.HexColor("#0F5C4D")
GREY = colors.HexColor("#E6E6E6")


def _ribera_head(c, pen, title, nro, fecha):
    pen.box(14 * mm, H - 44 * mm, W - 28 * mm, 30 * mm, 0.8)
    c.setFillColor(RIB)
    c.circle(22 * mm, H - 24 * mm, 5 * mm, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(22 * mm, H - 25.5 * mm, "GR")
    c.setFillColor(colors.black)
    pen.t(30 * mm, H - 22 * mm, "GRUPO RIBERA DESARROLLOS S.A.", 11, bold=True)
    pen.t(30 * mm, H - 27 * mm, "Av. de los Lagos 7008, Of. 12 - Nordelta, Tigre (B1670)", 7.5)
    pen.t(30 * mm, H - 31 * mm, f"C.U.I.T.: {CLI['R3']['cuit']}   IVA Responsable Inscripto", 7.5)
    pen.t(30 * mm, H - 35 * mm, f"Ingresos Brutos C.M.: 901-226174-3   Agente de recaudación AGIP: {AGENT['R3']['agip']}", 7.5)
    pen.t(30 * mm, H - 39 * mm, "Inicio de actividades: 03/2009", 7.5)
    c.setLineWidth(0.8)
    c.line(128 * mm, H - 14 * mm, 128 * mm, H - 44 * mm)
    pen.t(169 * mm, H - 21 * mm, title, 10.5 if len(title) < 20 else 9.5, bold=True, center=True)
    pen.t(169 * mm, H - 29 * mm, f"Nº {nro}", 10, bold=True, center=True)
    pen.t(169 * mm, H - 36 * mm, f"Fecha: {d_ar(fecha)}", 9, center=True)


def _ribera_party(pen, y):
    pen.box(14 * mm, y - 20 * mm, W - 28 * mm, 20 * mm, 0.6)
    pen.t(17 * mm, y - 5 * mm, "Proveedor:", 8, bold=True)
    pen.t(37 * mm, y - 5 * mm, f"P-418  {RAZON.upper()}", 8)
    pen.t(17 * mm, y - 10 * mm, "Domicilio:", 8, bold=True)
    pen.t(37 * mm, y - 10 * mm, BS_DOM, 8)
    pen.t(17 * mm, y - 15 * mm, "C.U.I.T.:", 8, bold=True)
    pen.t(37 * mm, y - 15 * mm, CUIT, 8)
    pen.t(80 * mm, y - 15 * mm, "Cond. IVA: Responsable Inscripto", 8)
    pen.t(140 * mm, y - 15 * mm, f"IIBB: {BS_IIBB}", 8)
    return y - 24 * mm


def _ribera_table(pen, y, cols, rows, widths_right=()):
    """cols: [(title, x_mm, align)], header band in grey."""
    pen.box(14 * mm, y - 5.5 * mm, W - 28 * mm, 5.5 * mm, 0.5, fill=GREY)
    for t, x, al in cols:
        pen.t(x * mm, y - 4 * mm, t, 7.5, bold=True, right=al == "r")
    y -= 10 * mm
    for row in rows:
        for (t, x, al), v in zip(cols, row):
            pen.t(x * mm, y, v, 8, right=al == "r")
        y -= 4.8 * mm
    return y


def _ribera_firmas(c, pen, y, seed):
    for i, lab in enumerate(("Confeccionó", "Autorizó", "Recibí conforme")):
        x = 22 * mm + i * 60 * mm
        if i < 2:
            D.Signature(f"{seed}-{i}", w=36 * mm, h_=11 * mm, strokes=2).drawOn(c, x + 4 * mm, y + 1 * mm)
        pen.hline(x, x + 45 * mm, y, 0.4)
        pen.t(x + 22.5 * mm, y - 4 * mm, lab, 7.5, center=True)


def build_r3(p, path):
    op = f"0001-{PAYNUM[p['id']]:08d}"
    c = _new_canvas(path, f"Orden de Pago {op}", "Grupo Ribera Desarrollos S.A.", "Tango Gestion")
    pen = Pen(c)
    # page 1: payment order
    _ribera_head(c, pen, "ORDEN DE PAGO", op, p["fecha"])
    y = _ribera_party(pen, H - 47 * mm)
    pen.t(14 * mm, y, "Comprobantes cancelados", 8.5, bold=True)
    y = _ribera_table(pen, y - 2 * mm, [("Tipo", 16, "l"), ("Número", 30, "l"), ("Fecha", 62, "l"), ("Vencimiento", 86, "l"),
                                        ("Importe", 150, "r"), ("Aplicado", 194, "r")],
                      [["FAC A", inv_short(p["inv"]), d_ar(p["inv_fecha"]),
                        d_ar(dd(p["inv_row"]["vto_pago"]) if p["inv_row"] else p["inv_fecha"] + dt.timedelta(days=30)),
                        n(p["total"]), n(p["total"])]])
    y -= 4 * mm
    pen.t(14 * mm, y, "Retenciones", 8.5, bold=True)
    rows = []
    for r in p["rets"]:
        lab = "Ret. Ganancias - Reg. 094" if r["tipo"] == "ganancias" else "Ret. IIBB CABA - Res. 939/13"
        base = GAN_CALC[r["certificado"]]["sujeto"] if r["tipo"] == "ganancias" else money(r["base"])
        rows.append([lab, r["certificado"], n(base), n(money(r["importe"]))])
    y = _ribera_table(pen, y - 2 * mm, [("Concepto", 16, "l"), ("Nº certificado", 80, "l"), ("Base", 150, "r"),
                                        ("Importe", 194, "r")], rows)
    y -= 4 * mm
    pen.t(14 * mm, y, "Valores entregados", 8.5, bold=True)
    y = _ribera_table(pen, y - 2 * mm, [("Medio", 16, "l"), ("Cuenta", 50, "l"), ("Referencia", 120, "l"), ("Importe", 194, "r")],
                      [["Transferencia", "Bco. Ribereño CC 0412-118733/4", p["ref"] or f"OP {op}", n(p["pagado"])]])
    if p["via"] == "cvu":
        pen.t(16 * mm, y + 1 * mm, f"Destino: CVU {CVU}", 7.5, color=colors.HexColor("#444444"))
    else:
        pen.t(16 * mm, y + 1 * mm, f"Destino: CBU {CBU}", 7.5, color=colors.HexColor("#444444"))
    y -= 8 * mm
    tot_ret = sum(money(r["importe"]) for r in p["rets"])
    for k, v, b in (("Total comprobantes", p["total"], False), ("Total retenciones", tot_ret, False),
                    ("TOTAL ORDEN DE PAGO", p["pagado"], True)):
        pen.t(122 * mm, y, k, 8.5, bold=b)
        pen.t(W - 16 * mm, y, n(v), 8.5, bold=b, right=True)
        y -= 5 * mm
    y -= 4 * mm
    pen.para(14 * mm, y, f"Son pesos {letras_pesos(p['pagado'])}.", W - 28 * mm, 8)
    _ribera_firmas(c, pen, 40 * mm, f"ribera-op-{op}")
    pen.t(14 * mm, 14 * mm, f"Consultas: {AGENT['R3']['mail']} - {AGENT['R3']['tel']}", 7, color=colors.HexColor("#555555"))
    _note(c)
    c.showPage()
    for r in p["rets"]:
        _ribera_cert(c, pen, p, r, op)
        _note(c)
        c.showPage()
    c.save()
    return path


def _ribera_cert(c, pen, p, r, op):
    gan = r["tipo"] == "ganancias"
    title = "CERTIFICADO DE RETENCIÓN" if gan else "CONSTANCIA DE RETENCIÓN"
    _ribera_head(c, pen, title, r["certificado"], dd(r["fecha"]))
    pen.t(W / 2, H - 52 * mm, "IMPUESTO A LAS GANANCIAS - RG (AFIP) 830" if gan
          else "IMPUESTO SOBRE LOS INGRESOS BRUTOS - CIUDAD AUTÓNOMA DE BUENOS AIRES", 9.5, bold=True, center=True)
    y = _ribera_party(pen, H - 56 * mm)
    pen.box(14 * mm, y - 6 * mm, W - 28 * mm, 6 * mm, 0.5, fill=GREY)
    pen.t(16 * mm, y - 4.3 * mm, "Datos de la retención", 8, bold=True)
    y -= 11 * mm
    if gan:
        rows = [("Impuesto", GAN_IMP), ("Régimen", GAN_REG),
                ("Comprobante que origina la retención", f"Orden de pago {op} del {d_ar(p['fecha'])}"),
                ("Comprobante del proveedor", f"Factura A {inv_short(p['inv'])} del {d_ar(p['inv_fecha'])}"),
                ("Monto del comprobante", n(p["total"]))]
    else:
        rows = [("Régimen", IIBB_REG), ("Nº de inscripción del agente", AGENT["R3"]["agip"]),
                ("Nº de inscripción del sujeto retenido", f"{BS_IIBB} (local)"),
                ("Comprobante que origina la retención", f"Orden de pago {op} del {d_ar(p['fecha'])}"),
                ("Comprobante del proveedor", f"Factura A {inv_short(p['inv'])} del {d_ar(p['inv_fecha'])}"),
                ("Base imponible", n(money(r["base"]))), ("Alícuota", "1,50 %")]
    for k, v in rows:
        pen.t(17 * mm, y, k + ":", 8, bold=True)
        y = pen.para(95 * mm, y, v, W - 110 * mm, 8) - 1.2 * mm
    if gan:
        y -= 3 * mm
        pen.t(17 * mm, y, "Cálculo de la retención", 8, bold=True)
        y -= 5 * mm
        for k, v in _gan_rows(r["certificado"]):
            pen.t(22 * mm, y, k, 8)
            pen.t(130 * mm, y, v, 8, right=True)
            y -= 4.4 * mm
    y -= 4 * mm
    pen.box(110 * mm, y - 4 * mm, W - 124 * mm, 9 * mm, 0.8)
    pen.t(113 * mm, y - 0.5 * mm, "Importe retenido $", 9.5, bold=True)
    pen.t(W - 17 * mm, y - 0.5 * mm, n(money(r["importe"])), 10, bold=True, right=True)
    y -= 12 * mm
    pen.para(17 * mm, y, f"Son pesos {letras_pesos(money(r['importe']))}.", W - 34 * mm, 8)
    sy = 52 * mm
    D.Signature(f"ribera-cert-{r['tipo']}", w=40 * mm, h_=12 * mm).drawOn(c, W - 72 * mm, sy)
    pen.hline(W - 78 * mm, W - 22 * mm, sy - 1 * mm, 0.4)
    pen.t(W - 50 * mm, sy - 5 * mm, AGENT["R3"]["firma"][0], 8, center=True)
    pen.t(W - 50 * mm, sy - 9 * mm, f"{AGENT['R3']['firma'][1]} - Grupo Ribera Desarrollos S.A.", 7.5, center=True)
    pen.t(14 * mm, 24 * mm, "Declaro que los datos consignados en este certificado son correctos y completos, y que se ha "
                            "confeccionado sin omitir ni falsear dato alguno.", 7, color=colors.HexColor("#444444"))


# ------------------------------------------------------------------ R2 Bodega Cuesta Alta (printed, signed, scanned)
WINE = colors.HexColor("#6B1E2E")


def r2_scan_time(cert, fecha):
    """When Bodega's administration scanned the signed certificate: a working day, 0-3 days after the payment."""
    d = fecha + dt.timedelta(days=R("r2-scan", cert).randint(0, 3))
    while d.weekday() >= 5:
        d += dt.timedelta(days=1)
    return dt.datetime.combine(d, dt.time(R("r2-scan-h", cert).randint(9, 17), R("r2-scan-m", cert).randint(0, 59)))


def build_r2(p, path):
    r = p["rets"][0]
    when = r2_scan_time(r["certificado"], p["fecha"])
    with tempfile.TemporaryDirectory() as td:
        clean = os.path.join(td, "c.pdf")
        c = _new_canvas(clean, "", "", "")
        pen = Pen(c)
        pen.box(16 * mm, H - 48 * mm, W - 32 * mm, 32 * mm, 1)
        c.setFillColor(WINE)
        p_ = c.beginPath()
        x0, y0 = 24 * mm, H - 40 * mm
        p_.moveTo(x0, y0)
        p_.lineTo(x0 + 7 * mm, y0 + 16 * mm)
        p_.lineTo(x0 + 14 * mm, y0)
        p_.close()
        c.drawPath(p_, fill=1, stroke=0)
        c.setFillColor(colors.black)
        pen.t(44 * mm, H - 26 * mm, "BODEGA CUESTA ALTA S.A.", 12, bold=True)
        pen.t(44 * mm, H - 31 * mm, "Ruta Provincial 15 km 23,5 - Perdriel, Luján de Cuyo, Mendoza (M5509)", 7.5)
        pen.t(44 * mm, H - 35 * mm, f"CUIT {CLI['R2']['cuit']} - IIBB C.M. 913-007731-2 - Agente AGIP {AGENT['R2']['agip']}", 7.5)
        pen.t(44 * mm, H - 39 * mm, f"Tel. {AGENT['R2']['tel']} - {AGENT['R2']['mail']}", 7.5)
        pen.t(W / 2, H - 58 * mm, "CERTIFICADO DE RETENCIÓN", 13, bold=True, center=True)
        pen.t(W / 2, H - 64 * mm, "Impuesto sobre los Ingresos Brutos - Ciudad Autónoma de Buenos Aires", 9, center=True)
        pen.t(W - 20 * mm, H - 74 * mm, f"Nº {r['certificado']}", 11, bold=True, right=True)
        pen.t(W - 20 * mm, H - 80 * mm, f"Fecha: {d_ar(dd(r['fecha']))}", 9, right=True)
        y = H - 92 * mm
        rows = [("Sujeto retenido", RAZON.upper()), ("CUIT", CUIT), ("Domicilio", BS_DOM),
                ("Nº IIBB", f"{BS_IIBB} - Contribuyente local CABA"), ("Régimen", IIBB_REG),
                ("Factura", f"A {inv_short(p['inv'])} del {d_ar(p['inv_fecha'])}"),
                ("Importe de la factura", f"$ {n(p['total'])}"), ("Base imponible (neto)", f"$ {n(money(r['base']))}"),
                ("Alícuota", "1,50 %")]
        for k, v in rows:
            pen.t(22 * mm, y, k, 9)
            pen.t(75 * mm, y, v, 9)
            y -= 6 * mm
        y -= 4 * mm
        pen.box(22 * mm, y - 5 * mm, W - 44 * mm, 11 * mm, 1)
        pen.t(26 * mm, y - 1 * mm, "IMPORTE RETENIDO", 11, bold=True)
        pen.t(W - 26 * mm, y - 1 * mm, f"$ {n(money(r['importe']))}", 12, bold=True, right=True)
        y -= 14 * mm
        pen.para(22 * mm, y, f"Son pesos {letras_pesos(money(r['importe']))}.", W - 44 * mm, 9)
        D.Stamp(["BODEGA CUESTA ALTA S.A.", "ADMINISTRACIÓN", "Luján de Cuyo - Mendoza"], seed=f"r2-st-{r['certificado']}",
                w=52 * mm, h_=20 * mm, color="#24356B").drawOn(c, 30 * mm, 62 * mm)
        D.Signature(f"r2-sig-{r['certificado']}", w=44 * mm, h_=14 * mm, color="#1F2F6B").drawOn(c, W - 80 * mm, 70 * mm)
        pen.hline(W - 86 * mm, W - 24 * mm, 68 * mm, 0.5)
        pen.t(W - 55 * mm, 63 * mm, "Firma y aclaración del agente de retención", 7.5, center=True)
        pen.t(W - 55 * mm, 59 * mm, f"{AGENT['R2']['firma'][0]} - {AGENT['R2']['firma'][1]}", 7.5, center=True)
        pen.t(20 * mm, 30 * mm, "Original para el sujeto retenido", 7.5)
        _note(c)
        c.showPage()
        c.save()
        D.scan(clean, path, f"r2-{r['certificado']}", when=when)
    return path


# ------------------------------------------------------------------ P1 Andina Farma (supplier portal, one PDF per tax)
TEAL = colors.HexColor("#00796B")


def build_p1(p, r, path):
    op = PAYNUM[p["id"]]
    gan = r["tipo"] == "ganancias"
    c = _new_canvas(path, f"Certificado {r['certificado']}", "Laboratorios Andina Farma S.A.", "Portal de Proveedores")
    pen = Pen(c)
    c.setFillColor(TEAL)
    c.rect(0, H - 24 * mm, W, 24 * mm, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(16 * mm, H - 13 * mm, "andina farma")
    c.setFont("Helvetica", 7.5)
    c.drawString(16 * mm, H - 18 * mm, "Laboratorios Andina Farma S.A. · Portal de Proveedores")
    c.drawRightString(W - 16 * mm, H - 13 * mm, f"Orden de pago OP {op}")
    c.drawRightString(W - 16 * mm, H - 18 * mm, f"Emitido: {d_ar(dd(r['fecha']))}")
    c.setFillColor(colors.black)
    y = H - 38 * mm
    pen.t(16 * mm, y, "Certificado de retención", 15, bold=True, color=TEAL)
    pen.t(16 * mm, y - 7 * mm, "Impuesto a las Ganancias" if gan else "Ingresos Brutos - Ciudad Autónoma de Buenos Aires", 10)
    pen.t(W - 16 * mm, y, f"N° {r['certificado']}", 12, bold=True, right=True)
    y -= 20 * mm

    def card(title, rows, y, h_):
        pen.box(16 * mm, y - h_, W - 32 * mm, h_, 0.5, fill=colors.HexColor("#F4F8F7"), stroke=colors.HexColor("#B6D3CE"))
        pen.t(20 * mm, y - 5.5 * mm, title, 8, bold=True, color=TEAL)
        yy = y - 11 * mm
        for k, v in rows:
            pen.t(20 * mm, yy, k, 8, color=colors.HexColor("#555555"))
            pen.t(88 * mm, yy, v, 8.5)
            yy -= 5 * mm
        return y - h_ - 5 * mm

    y = card("AGENTE DE RETENCIÓN", [("Razón social", "LABORATORIOS ANDINA FARMA S.A."), ("CUIT", CLI["P1"]["cuit"]),
                                     ("Domicilio", CLI_DOM["P1"]),
                                     ("Agente AGIP" if not gan else "Condición", AGENT["P1"]["agip"] if not gan
                                      else "Agente de retención - SICORE")], y, 33 * mm)
    y = card("SUJETO RETENIDO", [("Razón social", RAZON.upper()), ("CUIT", CUIT), ("Domicilio", BS_DOM),
                                 ("N° IIBB" if not gan else "Condición IVA", f"{BS_IIBB}" if not gan else "Responsable Inscripto")],
             y, 33 * mm)
    if gan:
        rows = [("Impuesto", GAN_IMP), ("Régimen", "094 - Locaciones de obra/servicios"),
                ("Comprobante", f"Factura A {inv_short(p['inv'])} - {d_ar(p['inv_fecha'])}"),
                ("Importe del pago", f"$ {n(p['total'])}")]
        rows += [(k, v) for k, v in _gan_rows(r["certificado"], lambda x: "$ " + n(x))]
        y = card("RETENCIÓN", rows, y, (len(rows) * 5 + 14) * mm)
    else:
        rows = [("Régimen", IIBB_REG), ("Comprobante", f"Factura A {inv_short(p['inv'])} - {d_ar(p['inv_fecha'])}"),
                ("Base imponible", f"$ {n(money(r['base']))}"), ("Alícuota", "1,50 %")]
        y = card("RETENCIÓN", rows, y, 34 * mm)
    pen.box(16 * mm, y - 12 * mm, W - 32 * mm, 12 * mm, 0, fill=TEAL, stroke=None)
    pen.t(20 * mm, y - 7.5 * mm, "MONTO RETENIDO", 10, bold=True, color=colors.white)
    pen.t(W - 20 * mm, y - 7.5 * mm, f"$ {n(money(r['importe']))}", 12, bold=True, right=True, color=colors.white)
    y -= 19 * mm
    pen.para(16 * mm, y, f"Son pesos {letras_pesos(money(r['importe']))}.", W - 32 * mm, 8.5)
    D.Signature(f"p1-sig-{r['tipo']}", w=40 * mm, h_=12 * mm).drawOn(c, W - 70 * mm, 40 * mm)
    pen.hline(W - 76 * mm, W - 18 * mm, 39 * mm, 0.4)
    pen.t(W - 47 * mm, 35 * mm, AGENT["P1"]["firma"][0], 8, center=True)
    pen.t(W - 47 * mm, 31 * mm, AGENT["P1"]["firma"][1], 7.5, center=True)
    pen.t(16 * mm, 14 * mm, f"Documento generado electrónicamente. Consultas: {AGENT['P1']['mail']}", 7,
          color=colors.HexColor("#666666"))
    _note(c)
    c.showPage()
    c.save()
    return path


# ------------------------------------------------------------------ P12 Distribuidora Norte Grande (short constancia)
def build_p12(p, path):
    r = p["rets"][0]
    c = _new_canvas(path, "Constancia de retencion", "Distribuidora Norte Grande", "Sistema Administrativo")
    pen = Pen(c, "Times-Roman", "Times-Bold")
    pen.t(20 * mm, H - 22 * mm, "DISTRIBUIDORA NORTE GRANDE S.A.", 13, bold=True)
    pen.t(20 * mm, H - 27 * mm, "Av. Gral. Roca 2850 - (T4000) San Miguel de Tucumán", 9)
    pen.t(20 * mm, H - 31.5 * mm, f"C.U.I.T. {CLI['P12']['cuit']} - Agente de Recaudación AGIP Nº {AGENT['P12']['agip']}", 9)
    pen.hline(20 * mm, W - 20 * mm, H - 35 * mm, 1)
    pen.t(W / 2, H - 45 * mm, "CONSTANCIA DE RETENCIÓN - INGRESOS BRUTOS C.A.B.A.", 12, bold=True, center=True)
    pen.t(W - 20 * mm, H - 54 * mm, f"Nº {r['certificado']}", 11, bold=True, right=True)
    pen.t(W - 20 * mm, H - 59 * mm, f"San Miguel de Tucumán, {d_ar(dd(r['fecha']))}", 10, right=True)
    y = H - 72 * mm
    txt = (f"Por la presente se deja constancia de que en el día de la fecha se ha retenido a {RAZON.upper()}, "
           f"C.U.I.T. {CUIT}, inscripta en el Impuesto sobre los Ingresos Brutos de la Ciudad Autónoma de Buenos Aires "
           f"bajo el Nº {BS_IIBB}, la suma de $ {n(money(r['importe']))} (pesos {letras_pesos(money(r['importe']))}), "
           f"en concepto de retención del Impuesto sobre los Ingresos Brutos ({IIBB_REG}), aplicando la alícuota del "
           f"1,50 % sobre una base imponible de $ {n(money(r['base']))}, correspondiente al pago de su Factura A "
           f"{inv_short(p['inv'])} de fecha {d_ar(p['inv_fecha'])} por un total de $ {n(p['total'])}"
           + "".join(f", neto de su Nota de Crédito A {inv_short(x[0])} del {d_ar(x[1])} por $ {n(x[2])}" for x in p["nc"])
           + ".")
    y = pen.para(20 * mm, y, txt, W - 40 * mm, 11, lead=15)
    y -= 10 * mm
    pen.para(20 * mm, y, f"Importe neto transferido: $ {n(p['pagado'])}.", W - 40 * mm, 11)
    D.Signature(f"p12-{r['certificado']}", w=42 * mm, h_=13 * mm).drawOn(c, W - 80 * mm, H - 175 * mm)
    pen.hline(W - 86 * mm, W - 24 * mm, H - 176 * mm, 0.5)
    pen.t(W - 55 * mm, H - 181 * mm, f"{AGENT['P12']['firma'][0]}", 10, center=True)
    pen.t(W - 55 * mm, H - 186 * mm, AGENT["P12"]["firma"][1], 9.5, center=True)
    _note(c)
    c.showPage()
    c.save()
    return path


# ------------------------------------------------------------------ where each certificate lands in Drive
MISSING = set()          # payment ids whose certificate never reached Drive (filled by _plan)
DUPLICATE = set()        # payment ids saved twice ("(1)" copy)


def _plan():
    """[(payment, [(certificates in the file)], relative path or None, note)] in Drive order."""
    plan = []
    r2 = [p for p in PAYMENTS if p["agent"] == "R2"]
    r3 = [p for p in PAYMENTS if p["agent"] == "R3"]
    r1 = [p for p in PAYMENTS if p["agent"] == "R1"]
    MISSING.update({r2[8]["id"], r2[19]["id"], r3[13]["id"]})
    DUPLICATE.add(r1[17]["id"])
    for p in PAYMENTS:
        y = str(p["fecha"].year)
        a = p["agent"]
        certs = [r["certificado"] for r in p["rets"]]
        rr = R("ret-fname", p["id"])
        mes = MESES[p["fecha"].month - 1]
        if a == "R1":
            doc = PAYNUM[p["id"]]
            name = f"AvisoPago_{doc}.pdf" if rr.random() < 0.85 else f"Retenciones Lacteos {mes} {str(p['fecha'].year)[2:]}.pdf"
        elif a == "R3":
            op = f"0001-{PAYNUM[p['id']]:08d}"
            name = f"OP_{op}.pdf" if rr.random() < 0.8 else f"OP Ribera {mes}.pdf"
        elif a == "R2":
            if rr.random() < 0.7:
                name = f"CamScanner {r2_scan_time(certs[0], p['fecha']).strftime('%d-%m-%Y %H.%M')}.pdf"
            else:
                name = f"ret iibb bodega {mes}.pdf"
        elif a == "P1":
            for r in p["rets"]:
                pre = "CERT_GAN" if r["tipo"] == "ganancias" else "CERT_IIBB"
                plan.append((p, [r], os.path.join(y, f"{pre}_{r['certificado']}.pdf"), ""))
            continue
        else:
            name = f"Constancia Retencion IIBB {certs[0]}.pdf"
        if p["id"] in MISSING:
            plan.append((p, p["rets"], None, "nunca llegó a Drive"))
            continue
        plan.append((p, p["rets"], os.path.join(y, name), ""))
        if p["id"] in DUPLICATE:
            plan.append((p, p["rets"], os.path.join(y, name[:-4] + " (1).pdf"), "copia duplicada"))
    # two payments of the same month with a renamed file would collide: keep both, the second with a suffix
    seen = {}
    out = []
    for p, rets, rel, note in plan:
        if rel and rel in seen and note != "copia duplicada":
            rel = rel[:-4] + " 2.pdf"
        if rel:
            seen[rel] = True
        out.append((p, rets, rel, note))
    return out


def build(p, rets, path):
    a = p["agent"]
    if a == "R1":
        return build_r1(p, path)
    if a == "R3":
        return build_r3(p, path)
    if a == "R2":
        return build_r2(p, path)
    if a == "P1":
        return build_p1(p, rets[0], path)
    return build_p12(p, path)


def run():
    plan = _plan()
    rows = []
    built = {}
    for p, rets, rel, note in plan:
        if rel:
            path = os.path.join(BASE_DIR, rel)
            if note == "copia duplicada":
                D.ensure_dir(path)
                with open(built[p["id"]], "rb") as f:
                    D.write_bytes(path, f.read())
            else:
                build(p, rets, path)
                built[p["id"]] = path
        for r in rets:
            rows.append(dict(certificado=r["certificado"], fecha=r["fecha"], agente=p["agent"], tipo=r["tipo"],
                             importe=r["importe"], cobro=p["id"], comprobante=p["inv"],
                             documento_pago={"R1": str(PAYNUM.get(p["id"], "")), "R3": f"0001-{PAYNUM[p['id']]:08d}"
                                             if p["agent"] == "R3" else "", "P1": f"OP {PAYNUM.get(p['id'], '')}"}
                             .get(p["agent"], ""),
                             archivo=os.path.join(os.path.basename(DRIVE), "Administración", "Retenciones sufridas", rel)
                             if rel else "",
                             nota=note))
    rows.sort(key=lambda x: (x["fecha"], x["agente"], TAX_ORDER[x["tipo"]], x["archivo"]))
    with open(os.path.join(V, "retenciones_documentos.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    write_trampas(rows)
    return {"archivos": sum(1 for x in plan if x[2]), "faltantes": len(MISSING), "certificados": len(rows)}


def write_trampas(rows):
    """_CONTROL/trampas_arca_retenciones.md: the answer key for the ARCA invoices and the withholding certificates."""
    from .base import CTRL, SUP, REC, INV as _INV
    from .arca import received_has_pdf, oc_ref, received_path
    L = ["# Trampas y datos para validar · ARCA y certificados de retención · Brote Sur", "",
         "> Clave de respuestas. No se sube a Talonic. Generado por `d01/arca.py` y `d01/retenciones.py` a partir de la "
         "verdad (`retenciones.csv`, `retenciones_documentos.csv`, `comprobantes_emitidos.csv`, "
         "`comprobantes_recibidos.csv`, `proveedores.csv`).", ""]
    # 1. missing certificates
    miss = [r for r in rows if r["nota"] == "nunca llegó a Drive"]
    L += ["## 1. Retenciones sin certificado en Drive", "",
          f"{len({r['cobro'] for r in miss})} pagos con retenciones cuyo certificado nunca se guardó en "
          "`Administración/Retenciones sufridas`. La retención existe igual: está en Colppy (Cobranzas), en la planilla "
          "de cobranzas y en la DDJJ, pero no hay respaldo en Drive.", "",
          "| Fecha | Cliente | Impuesto | Certificado | Importe | Factura | Documento de pago |", "|---|---|---|---|---:|---|---|"]
    for r in miss:
        L.append(f"| {r['fecha']} | {CLI[r['agente']]['trade_name']} ({r['agente']}) | {TAX_LABEL[r['tipo']]} | "
                 f"{r['certificado']} | {n(money(r['importe']))} | {r['comprobante']} | {r['documento_pago'] or '-'} |")
    L.append(f"\nTotal sin respaldo: $ {n(sum(money(r['importe']) for r in miss))}.\n")
    # 2. duplicate
    dup = [r for r in rows if r["nota"] == "copia duplicada"]
    if dup:
        L += ["## 2. Aviso de pago guardado dos veces", "",
              f"`{dup[0]['archivo'].replace(' (1).pdf', '.pdf')}` y `{dup[0]['archivo']}` son el mismo archivo "
              f"(pago del {dup[0]['fecha']}, certificados {', '.join(r['certificado'] for r in dup)}). Contar las "
              "retenciones por archivo las duplica.", ""]
    # 3. padron names
    L += ["## 3. Nombres de padrón de ARCA distintos del nombre con el que se conoce al proveedor", "",
          "En *Mis Comprobantes Recibidos* y en el campo \"Razón Social\" de las facturas C figura el nombre del padrón "
          "de ARCA (apellido primero, sin acentos, a veces con un segundo nombre); Colppy, Mercado Pago y los mails usan "
          "el nombre de pila. Los que agregan un segundo nombre:", "",
          "| Código | Nombre que usa Brote Sur | Nombre en ARCA |", "|---|---|---|"]
    for code, sp in SUP.items():
        if sp["vat_status"] == "MT" and len(sp["arca_name"].split()) > len(sp["name"].split()):
            L.append(f"| {code} | {sp['name']} | {sp['arca_name']} |")
    L.append("")
    # 4. received invoices without PDF
    nopdf = [r for r in REC if not received_has_pdf(r)]
    by = defaultdict(list)
    for r in nopdf:
        by[r["proveedor"]].append(r)
    L += ["## 4. Facturas recibidas que solo están en Mis Comprobantes", "",
          f"De {len(REC)} facturas recibidas, {len(REC) - len(nopdf)} tienen PDF en `Facturacion - ARCA/Recibidas`; "
          f"{len(nopdf)} existen solo en el Excel de *Mis Comprobantes Recibidos*. Tres proveedores con débito automático "
          "nunca mandan el PDF (Fibra Urbana, Limpiezas Integrales Norte, Seguros del Litoral); al resto le falta "
          "alguno suelto.", "", "| Proveedor | Facturas sin PDF | Total |", "|---|---:|---:|"]
    for code in sorted(by, key=lambda c: int(c[1:])):
        L.append(f"| {SUP[code]['name']} ({code}) | {len(by[code])} | {n(sum(money(r['total']) for r in by[code]))} |")
    L.append("")
    # 5. invoices without PO
    from .arca import _ocs
    sin_oc = [i for i in _INV if i["client"] in ("R1", "R3") and i["tipo"] == "FA" and not oc_ref(i)]
    L += ["## 5. Facturas a Lácteos y Ribera sin orden de compra", "",
          "Lácteos del Plata y Grupo Ribera piden que la factura cite su OC. Estas salieron sin OC: la OC del período "
          "llegó después de la factura, o el concepto (reintegro de pauta) nunca tuvo OC.", "",
          "| Factura | Fecha | Cliente | Concepto | Motivo |", "|---|---|---|---|---|"]
    for i in sin_oc:
        oc = next((o for o in _ocs(i["client"]) if
                   (o["kind"] == "abono" and i["origen"] == "abono" and (i["periodo"] or "").startswith(str(o["year"])))
                   or (o["kind"] == "proyecto" and i["ref"] == o["project"]["id"])), None)
        if oc:
            why = f"la {oc['num']} es del {oc['date'].strftime('%d/%m/%Y')}, posterior a la factura"
        elif i["origen"] == "pauta":
            why = "reintegro de pauta: no hay OC"
        else:
            why = "no hay OC"
        L.append(f"| {i['id']} | {i['fecha']} | {CLI[i['client']]['trade_name']} | {i['concepto']} | {why} |")
    L.append("")
    # 6. data to validate
    tot = defaultdict(Decimal)
    for r in rows:
        if r["nota"] != "copia duplicada":
            tot[(r["agente"], r["tipo"])] += money(r["importe"])
    L += ["## 6. Datos para validar (no son trampas)", "",
          "- Cada pago con retenciones: total de la factura (menos notas de crédito) − retenciones = importe cobrado en "
          "Mercado Pago o en el banco (los saldos al 31/12/2024 se cobraron por banco).",
          "- Ganancias (RG 830, régimen 94): 2 % sobre lo pagado en el mes neto de IVA menos un mínimo no sujeto de "
          "$ 67.170 por agente y por mes, que se descuenta solo en el primer pago del mes. El certificado muestra el "
          "acumulado del mes. En enero y febrero 2025 Lácteos, y en enero 2025 Ribera, el primer pago del mes fue el de "
          "una factura de 2024 (saldos iniciales): los pagos siguientes de ese mes ya no descuentan el mínimo.",
          "- IIBB CABA: 1,5 % del neto (alícuota de Brote Sur en el padrón de AGIP), igual para todos los agentes.",
          "- IVA (RG 2854): 80 % del IVA facturado; solo retiene Lácteos del Plata.",
          "- Cada agente numera sus certificados en su propia serie; los saltos entre números son certificados emitidos "
          "a otros proveedores.", "",
          "| Agente | Impuesto | Certificados | Total retenido |", "|---|---|---:|---:|"]
    cnt = defaultdict(int)
    for r in rows:
        if r["nota"] != "copia duplicada":
            cnt[(r["agente"], r["tipo"])] += 1
    for k in sorted(tot, key=lambda k: (k[0][0], int(k[0][1:]), TAX_ORDER[k[1]])):
        L.append(f"| {CLI[k[0]]['trade_name']} ({k[0]}) | {TAX_LABEL[k[1]]} | {cnt[k]} | {n(tot[k])} |")
    L.append(f"| **Total** | | **{sum(cnt.values())}** | **{n(sum(tot.values()))}** |")
    L.append("")
    D.write_text(os.path.join(CTRL, "trampas_arca_retenciones.md"), "\n".join(L))


def samples(out):
    """One of each style into out/: R1 (COB-0001), R1 opening (Jan 2025, bank), R3 (COB-0002), R2, P1 (both), P12."""
    pick = {}
    for p in PAYMENTS:
        if p["id"] == "COB-0001":
            pick["r1"] = p
        if p["id"] == "COB-0007":
            pick["r1_enero"] = p
        if p["id"] == "COB-0002":
            pick["r3"] = p
        if p["agent"] == "R2" and "r2" not in pick:
            pick["r2"] = p
        if p["agent"] == "P1" and "p1" not in pick:
            pick["p1"] = p
        if p["agent"] == "P12":
            pick["p12"] = p        # the last one: paid net of a credit note
    pick["r1_si"] = next(p for p in PAYMENTS if p["agent"] == "R1" and p["via"] == "cbu")
    pick["r3_si"] = next(p for p in PAYMENTS if p["agent"] == "R3" and p["via"] == "cbu")
    plan = {(p["id"], tuple(r["certificado"] for r in rets)): rel for p, rets, rel, note in _plan() if rel}
    done = []
    for k, p in pick.items():
        if p["agent"] == "P1":
            for r in p["rets"]:
                rel = plan[(p["id"], (r["certificado"],))]
                done.append(build_p1(p, r, os.path.join(out, os.path.basename(rel))))
        else:
            rel = plan.get((p["id"], tuple(r["certificado"] for r in p["rets"])), f"{k}.pdf")
            done.append(build(p, p["rets"], os.path.join(out, os.path.basename(rel))))
    return done
