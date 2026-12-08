"""Extended plan, commercial and management: supplier onboarding forms that Brote Sur filled in at five large clients,
the union-dues workbook, Valeria's monthly management report (partners only) and the agency's credentials deck with two
case studies. Figures come from the truth (invoices, collections, hours, payroll, the journal and the client reports)."""
import csv
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from reportlab.platypus import Spacer, PageBreak

from comun import months, month_end
from . import fin as F
from . import ext_data as X
from .base import (D, CUIT, RAZON, DOM, DRIVE, V, R, fmt_d, MESES, CLI, ORG, INV, INV_BY_ID, COB, APL_BY_COB, RET_BY_COB,
                   HORAS, PROY, PAUTA, money, fx, CBU, CVU, ALIAS_MP, SWIFT, BANCO, IIBB, TEL, WEB, CLI_DOM, fecha_larga, rows)
from .cx_base import letterhead, bs_letterhead
from .cx_soc import staff_cuil
from .ext_contab import reg, OLD_DOM
from .ext_admin import CTA, CTA_USD

mm = D.mm
Dt = dt.date
ZERO = Decimal(0)
S = D.styles(8.6)
ars = lambda x: "$ " + D.num(x)
CXC = os.path.join(DRIVE, "Contratos", "Clientes")
PLAN = os.path.join(DRIVE, "Planillas")
COM = os.path.join(DRIVE, "Comercial")


def P(t, st="j", SS=None):
    return D.P(t, st, SS or S, markup=True)


# ================================================================== supplier onboarding at clients
def _kv(pairs):
    return D.kv_table(pairs, [58 * mm, 112 * mm], S=S, grid=True)


def alta_lacteos():
    d = Dt(2024, 12, 18)
    lh = letterhead("LÁCTEOS DEL PLATA S.A.", "Gerencia de Compras · Av. Circunvalación Agustín Tosco 3450 · Córdoba (X5008)",
                    color="#1565C0", mark="circle")
    st = [P("<b>SOLICITUD DE ALTA / MODIFICACIÓN DE DATOS MAESTROS DE ACREEDOR</b>", "h2"),
          P("Formulario COM-F-012 rev. 6 - Completar en computadora, firmar y enviar a proveedores@lacteosdelplata.com.ar"),
          Spacer(1, 2 * mm), P("<b>Tipo de trámite:</b> [ ] Alta   [X] Modificación de datos bancarios   [ ] Baja"),
          P("<b>A. Datos del acreedor</b>"),
          _kv([("N° de acreedor SAP (si existe)", "400118734"), ("Razón social", RAZON.upper()), ("CUIT", CUIT),
               ("Condición frente al IVA", "Responsable Inscripto"), ("Ingresos Brutos", f"{IIBB} - Régimen general"),
               ("Domicilio fiscal", DOM), ("Rubro", "Servicios de publicidad y comunicación (731001)")]),
          P("<b>B. Datos para pagos (a partir del 01/01/2025)</b>"),
          _kv([("Entidad", "Mercado Pago (cuenta de dinero electrónico)"), ("CBU / CVU", CVU), ("Alias", ALIAS_MP),
               ("Titular de la cuenta", RAZON.upper()), ("Cuenta anterior (dar de baja)", f"{BANCO} - CBU {CBU}")]),
          P("<b>C. Datos de contacto</b>"),
          _kv([("Cobranzas", "Carolina Méndez - administracion@brotesur.com.ar - " + TEL),
               ("Comercial", "Agustina Paz - agustina@brotesur.com.ar"),
               ("Envío de órdenes de pago y certificados", "administracion@brotesur.com.ar")]),
          P("<b>D. Para uso de Lácteos del Plata</b>"),
          _kv([("Grupo de cuentas", "ZNAC - Proveedores nacionales de servicios"), ("Condición de pago", "Z060 - 60 días fecha factura"),
               ("Vía de pago", "T - Transferencia"), ("Retenciones", "Ganancias RG 830 (cód. 94) · IIBB CABA · IVA RG 2854"),
               ("Requiere OC", "Sí - la factura debe citar la OC vigente")]),
          Spacer(1, 4 * mm),
          P("Declaro bajo juramento que los datos consignados son correctos y que la cuenta informada es de titularidad del "
            "acreedor. Se adjunta constancia de CVU."),
          Spacer(1, 4 * mm),
          D.table([[D.Signature("alta-r1", w=38 * mm, h_=10 * mm), D.Stamp(["RECIBIDO - COMPRAS", "20 DIC 2024", "Datos maestros"],
                                                                           seed="altar1st", w=52 * mm, h_=16 * mm, color="#1565C0")],
                   [f"Carolina Méndez - Responsable de administración\n{fmt_d(d)}", "Validó: Mariela Brizuela (Datos maestros)"]],
                  [85 * mm, 85 * mm], header=False, grid=False, S=S)]
    path = os.path.join(CXC, "Lácteos del Plata", "Alta proveedor", "Formulario alta proveedor Lacteos - modificacion CVU dic-2024.pdf")
    D.scan_story(path, st, seed="alta-r1", when=Dt(2024, 12, 20), margins=(20, 20, 30, 18), on_page=lh)
    return reg(path, "Formulario de alta/modificación de proveedor en un cliente", d, "R1 Lácteos del Plata", cliente="R1")


def alta_ribera():
    d = Dt(2024, 12, 20)
    lh = letterhead("GRUPO RIBERA DESARROLLOS S.A.", "Administración y Finanzas · Av. de los Lagos 7008, Of. 12 · Nordelta, Tigre",
                    color="#2E7D32")
    st = [P("<b>FORMULARIO DE ALTA Y ACTUALIZACIÓN DE PROVEEDORES</b>", "h2"), P("Proveedor N° PR-00872"),
          _kv([("Razón social", RAZON.upper()), ("CUIT", CUIT), ("IVA", "Responsable Inscripto"),
               ("IIBB", IIBB), ("Domicilio", DOM), ("Teléfono", TEL), ("Mail para órdenes de pago", "administracion@brotesur.com.ar"),
               ("Cuenta para transferencias", f"CVU {CVU} (Mercado Pago) - alias {ALIAS_MP}"),
               ("Rubro", "Agencia de comunicación - abono mensual y campañas")]),
          Spacer(1, 3 * mm), P("<b>Condiciones de Grupo Ribera para proveedores</b>"),
          P("1) Toda factura debe citar el número de Orden de Compra (OC) emitida por Grupo Ribera. Las facturas sin OC serán "
            "rechazadas o quedarán retenidas hasta su regularización. 2) Las facturas se reciben del 1 al 20 de cada mes en "
            "facturas@gruporibera.com.ar; el pago se realiza a los 30 días de la fecha de recepción. 3) Grupo Ribera actúa como "
            "agente de retención del Impuesto a las Ganancias (RG 830) y de Ingresos Brutos (AGIP); los certificados se envían "
            "con la orden de pago. 4) Los reintegros de gastos de pauta se facturan con el detalle de la inversión y el fee "
            "pactado."),
          P("Documentación adjunta: constancia de inscripción ARCA, constancia IIBB, constancia de CVU, certificado MiPyME."),
          Spacer(1, 4 * mm),
          D.table([[D.Signature("alta-r3", w=38 * mm, h_=10 * mm), D.Signature("alta-r3b", w=38 * mm, h_=10 * mm, color="#2E7D32")],
                   [f"Por el proveedor: Carolina Méndez ({fmt_d(d)})", "Por Grupo Ribera: Cuentas a pagar"]],
                  [85 * mm, 85 * mm], header=False, grid=False, S=S)]
    path = os.path.join(CXC, "Grupo Ribera", "Alta proveedor", "Alta proveedor Grupo Ribera PR-00872 (actualizacion 2025).pdf")
    D.build_pdf(path, st, title="Alta proveedor PR-00872", author="Grupo Ribera", creator="Microsoft Word",
                margins=(20, 20, 30, 18), on_page=lh)
    return reg(path, "Formulario de alta/modificación de proveedor en un cliente", d, "R3 Grupo Ribera", cliente="R3")


ALTA_TRAP = ("P12", "domicilio", OLD_DOM)


def alta_norte_grande():
    d = Dt(2025, 8, 27)
    lh = letterhead("DISTRIBUIDORA NORTE GRANDE S.A.", "Av. Gral. Roca 2850 · San Miguel de Tucumán (T4000) · Cuentas a pagar: "
                                                       "cxp@nortegrande.com.ar", color="#BF360C", mark="tri")
    st = [P("<b>REGISTRO DE PROVEEDORES - FICHA DE ALTA</b>", "h2"),
          P(f"Fecha de solicitud: {fmt_d(d)} - Sector solicitante: Marketing / Trade (Lic. Federico Albarracín)"),
          _kv([("Razón social", RAZON.upper()), ("Nombre comercial", "Brote Sur"), ("CUIT", CUIT),
               ("Condición IVA", "Responsable Inscripto"), ("Ingresos Brutos", "CABA - Local " + IIBB.split()[-1]),
               ("Domicilio fiscal", ALTA_TRAP[2]), ("Localidad / Provincia", "Ciudad Autónoma de Buenos Aires"),
               ("Teléfono", TEL), ("E-mail", "julieta@brotesur.com.ar"),
               ("Banco / cuenta para pagos", f"Mercado Pago - CVU {CVU} - alias {ALIAS_MP}"),
               ("Servicio a contratar", "Trade marketing Q4 - diseño de material POP (presupuesto aceptado)"),
               ("Condición de pago", "50 % anticipo / 50 % contra entrega, transferencia a 15 días")]),
          Spacer(1, 3 * mm),
          P("Retenciones que aplica Distribuidora Norte Grande S.A.: Ingresos Brutos (agente de retención CABA). Adjuntar "
            "constancia de inscripción en ARCA y constancia de CBU/CVU."),
          Spacer(1, 5 * mm),
          D.table([[D.Signature("alta-p12", w=38 * mm, h_=10 * mm), ""],
                   ["Firma y aclaración del proveedor: Julieta Sosa - Directora de cuentas", "Aprobación Cuentas a Pagar: ______"]],
                  [85 * mm, 85 * mm], header=False, grid=False, S=S)]
    path = os.path.join(CXC, "Distribuidora Norte Grande", "Alta proveedor", "Ficha alta proveedor Norte Grande.pdf")
    D.scan_story(path, st, seed="alta-p12", when=Dt(2025, 8, 28), margins=(20, 20, 30, 18), on_page=lh)
    return reg(path, "Formulario de alta/modificación de proveedor en un cliente", d, "P12 Norte Grande (domicilio desactualizado)",
               cliente="P12", trampa="domicilio fiscal de la sede anterior (Thames 1820 3° B)")


def alta_kunan():
    d = Dt(2026, 5, 26)
    st = [P("<b>Kunan Tech - Alta de proveedores</b>", "h2"),
          P("Respuesta al formulario · enviada el 26/05/2026 12:41 · Respondido por julieta@brotesur.com.ar", "s"),
          Spacer(1, 3 * mm)]
    qa = [("Razón social / nombre completo *", RAZON), ("CUIT *", CUIT.replace("-", "")),
          ("Condición frente al IVA *", "Responsable Inscripto"), ("Domicilio fiscal *", "Gorriti 4870 2° piso, CABA"),
          ("¿Qué servicio nos vas a prestar? *", "Branding y campaña de lanzamiento de la app (propuesta v2 aceptada)"),
          ("Persona de contacto *", "Julieta Sosa - Directora de cuentas"), ("Mail de facturación *", "administracion@brotesur.com.ar"),
          ("CBU / CVU para pagos *", CVU), ("Alias", ALIAS_MP), ("Titular de la cuenta *", "BROTE SUR COMUNICACION SRL"),
          ("Adjuntá tu constancia de ARCA *", "Constancia de inscripción ARCA.pdf (1 archivo)"),
          ("¿Firmaste nuestro NDA?", "Sí, el 22/05/2026"), ("Plazo de pago", "Aceptamos el estándar de Kunan: 30 días fecha de factura")]
    for q_, a in qa:
        st += [P(f"<b>{q_}</b>", "n"), P(a, "n"), Spacer(1, 1.5 * mm)]
    path = os.path.join(CXC, "Kunan Tech", "Alta proveedor", "Kunan Tech - Alta de proveedores (respuestas).pdf")
    D.build_pdf(path, st, title="Kunan Tech - Alta de proveedores", author="Formularios", creator="Chrome", margins=(25, 25, 18, 18))
    return reg(path, "Formulario de alta/modificación de proveedor en un cliente", d, "P9 Kunan Tech", cliente="P9")


def alta_northfield():
    d = Dt(2025, 5, 14)
    lh = letterhead("NORTHFIELD OUTDOOR CO.", "Accounts Payable · 1650 Wynkoop St, Suite 300, Denver, CO 80202 · ap@northfieldoutdoor.com",
                    color="#33691E")
    st = [P("<b>VENDOR INFORMATION FORM - INTERNATIONAL SUPPLIERS</b>", "h2"),
          P("Please complete all fields. Payments are made by international wire (USD) on Net 45 terms from invoice receipt."),
          _kv([("Legal name", "BROTE SUR COMUNICACION S.R.L."), ("Country", "Argentina"),
               ("Tax ID (foreign)", f"CUIT {CUIT}"), ("Address", "Gorriti 4870, 2nd floor, C1414 Buenos Aires, Argentina"),
               ("Contact (billing)", "Carolina Mendez - administracion@brotesur.com.ar - +54 11 4775-2390"),
               ("Contact (account)", "Julieta Sosa - julieta@brotesur.com.ar"),
               ("Services", "Design and content production (catalogs, social assets)"),
               ("US tax form", "W-8BEN-E on file (foreign entity, no US trade or business)")]),
          P("<b>Banking details for USD wires</b>"),
          _kv([("Beneficiary", "BROTE SUR COMUNICACION SRL"), ("Beneficiary bank", BANCO),
               ("SWIFT/BIC", SWIFT), ("Account number (USD)", CTA_USD), ("Bank address", "Av. Santa Fe 4310, Buenos Aires, Argentina"),
               ("Intermediary bank", "Lakeshore National Bank, New York - SWIFT LKSHUS33"),
               ("Payment reference", "Invoice number (Factura E)")]),
          Spacer(1, 3 * mm),
          P("I certify that the information above is correct and that the bank account belongs to the vendor."),
          Spacer(1, 4 * mm),
          D.table([[D.Signature("alta-x1", w=38 * mm, h_=10 * mm), ""],
                   [f"Valeria Ponce - Managing Partner - {d.strftime('%m/%d/%Y')}", "Approved: AP Supervisor  ____  Vendor ID V-20931"]],
                  [85 * mm, 85 * mm], header=False, grid=False, S=S)]
    path = os.path.join(CXC, "Northfield Outdoor", "Alta proveedor", "Northfield - Vendor Information Form (signed).pdf")
    D.build_pdf(path, st, title="Vendor Information Form", author="Northfield Outdoor", creator="Adobe Acrobat",
                margins=(20, 20, 30, 18), on_page=lh)
    return reg(path, "Formulario de alta/modificación de proveedor en un cliente", d, "X1 Northfield", cliente="X1")


# ================================================================== union dues workbook
def aportes_sindicales():
    rows_m = [["Período", "Empleados en convenio", "Afiliados", "Remuneración base", "Aporte FAECYS 0,5 %",
               "Cuota sindical 2 %", "Total a depositar", "Vencimiento / pago", "Estado", "Boleta"]]
    det = [["Período", "Legajo", "Empleado", "CUIL", "Categoría", "Afiliado", "Remuneración", "FAECYS 0,5 %", "Cuota sindical 2 %"]]
    by = defaultdict(list)
    for y, m, kind, ss in F.liquidations():
        by[(y, m)] += ss
    dec24 = [F.slip(p, 2024, 12) for p in F.SAL_2025 if F.active(p, 2024, 12) and p != "bs15"]
    periods = [((2024, 12), dec24)] + sorted(by.items())
    for (y, m), ss in periods:
        conv = [s for s in ss if s["cat"] not in ("FC", "PAS")]
        if not conv:
            continue
        fa = sum((d[3] for s in conv for d in s["ded"] if d[0] == "0510"), ZERO)
        cs = sum((d[3] for s in conv for d in s["ded"] if d[0] == "0511"), ZERO)
        base = sum((s["rem"] for s in conv), ZERO)
        assert fa + cs == sum(s["union"] for s in ss)
        y2, m2 = F.add_months(y, m, 1)
        due = F.bd(Dt(y2, m2, 15))
        paid = due <= F.END_PAY
        rows_m.append([f"{m:02d}/{y}", len({s['pid'] for s in conv}), len({s["pid"] for s in conv if s["pid"] in F.AFILIADOS}),
                       base, fa, cs, fa + cs, due, "Pagado (débito)" if paid else "A pagar",
                       f"SEC-{y}{m:02d}-{R('bol', y, m).randint(10000, 99999)}" if paid else ""])
        for s in sorted(conv, key=lambda s: F.LEGAJO[s["pid"]]):
            d_ = {d[0]: d[3] for d in s["ded"]}
            det.append([f"{m:02d}/{y}" + (" SAC" if s["kind"] == "sac" else ""), F.LEGAJO[s["pid"]], ORG[s["pid"]]["name"],
                        staff_cuil(s["pid"]), F.CAT[s["pid"]], "Sí" if s["pid"] in F.AFILIADOS else "No", s["rem"],
                        d_.get("0510", ZERO), d_.get("0511", ZERO)])
    tot = ["Total", "", "", sum(r[3] for r in rows_m[1:]), sum(r[4] for r in rows_m[1:]), sum(r[5] for r in rows_m[1:]),
           sum(r[6] for r in rows_m[1:]), "", "", ""]
    rows_m.append(tot)
    notes = [["Notas"], ["Empleados de comercio (CCT 130/75). Los fuera de convenio y el pasante no aportan."],
             ["Aporte FAECYS 0,5 % (art. 100 CCT) para todo el personal en convenio; cuota sindical 2 % solo para los "
              "afiliados al Sindicato de Empleados de Comercio (Lucía Morales y Nicolás Herrera)."],
             ["Se deposita con la boleta del sindicato hasta el día 15 del mes siguiente; el estudio la envía con la liquidación."],
             ["Planilla de control de Administración. Fuente: resúmenes de liquidación del estudio."]]
    path = os.path.join(PLAN, "Aportes sindicales.xlsx")
    D.xlsx(path, [{"name": "Resumen mensual", "rows": rows_m, "bold_rows": [0, len(rows_m) - 1], "formats": {7: "DD/MM/YYYY"},
                   "autofilter": True},
                  {"name": "Detalle por empleado", "rows": det, "autofilter": True, "widths": {"C": 22}},
                  {"name": "Notas", "rows": notes, "widths": {"A": 110}}],
           creator="Luciano Ferreyra", when=dt.datetime(2026, 11, 27, 12, 30))
    return reg(path, "Planilla de aportes sindicales", Dt(2026, 11, 27), f"{len(rows_m) - 2} períodos")


# ================================================================== monthly management report (partners only)
def _inv_amount(i):
    sign = -1 if i["tipo"] == "NCA" else 1
    return sign * money(i["neto"]) * Decimal(i["tipo_cambio"] or 1)


def open_at(cut):
    """Open receivables at cut: invoice total minus collections, withholdings and credit notes dated up to cut."""
    out = {}
    for i in INV:
        if i["tipo"] == "NCA" or Dt.fromisoformat(i["fecha"]) > cut:
            continue
        out[i["id"]] = money(i["total"])
    for c in COB:
        if Dt.fromisoformat(c["fecha"]) > cut:
            continue
        for a in APL_BY_COB[c["id"]]:
            if a["comprobante"] in out:
                rets = sum((money(x["importe"]) for x in RET_BY_COB.get(c["id"], []) if x["comprobante"] == a["comprobante"]),
                           ZERO)
                out[a["comprobante"]] -= money(a["importe_aplicado"]) + rets
    for i in INV:
        if i["tipo"] == "NCA" and Dt.fromisoformat(i["fecha"]) <= cut and i["asociado"] in out:
            out[i["asociado"]] -= money(i["total"])
    return {k: v for k, v in out.items() if v > Decimal("0.5")}


def gestion(y, m, budget):
    cut = month_end(y, m)
    ym = f"{y}-{m:02d}"
    inv_m = [i for i in INV if i["fecha"][:7] == ym]
    lines = {"Abonos": ZERO, "Proyectos": ZERO, "Exportación": ZERO, "Recupero de pauta": ZERO}
    by_cli = defaultdict(Decimal)
    for i in inv_m:
        k = "Exportación" if i["tipo"] == "FE" or (i["tipo"] == "NCA" and INV_BY_ID[i["asociado"]]["tipo"] == "FE") else \
            {"abono": "Abonos", "proyecto": "Proyectos", "pauta": "Recupero de pauta", "correccion": "Abonos"}[
                i["origen"] if i["tipo"] != "NCA" else INV_BY_ID[i["asociado"]]["origen"]]
        lines[k] += _inv_amount(i)
        by_cli[i["client"]] += _inv_amount(i)
    fact = sum(lines.values())
    cob = defaultdict(Decimal)
    for c in COB:
        if c["fecha"][:7] == ym:
            v = money(c["importe"]) * (fx(Dt.fromisoformat(c["fecha"]), c["moneda"]) if c["moneda"] != "ARS" else 1)
            cob[c["client"]] += F.q(v)
    hrs = defaultdict(Decimal)
    for h in HORAS:
        d = Dt.fromisoformat(h["semana"])
        if d.year == y and d.month == m:
            hrs[h["client"]] += Decimal(h["horas"])
    b = F.balances(cut)
    pl = defaultdict(Decimal)
    for e in F.journal():
        if e[0].year == y and e[0].month == m:
            for acc, db, cr in e[2]:
                pl[acc] += db - cr
    g = lambda *a: sum((pl.get(x, ZERO) for x in a), ZERO)
    ventas = -g("4.1.1.01", "4.1.1.02", "4.1.1.03", "4.1.1.04")
    sueldos = g("5.1.3.01", "5.1.3.02")
    terceros = g("5.1.1.01", "5.1.1.02")
    pauta_ = g("5.1.1.03")
    estructura = g("5.1.2.01", "5.1.2.02", "5.1.2.03", "5.1.2.04", "5.1.2.05", "5.1.2.07", "5.1.2.08", "5.1.2.09",
                   "5.1.2.15", "5.1.2.16", "5.1.2.17")
    impuestos = g("5.1.2.10", "5.1.2.12", "5.1.2.06", "5.1.2.13", "5.1.2.14")
    otros = -g("4.2.1.01", "4.2.1.02")
    res = ventas + otros - sueldos - terceros - pauta_ - estructura - impuestos
    rows_ = [[f"REPORTE DE GESTIÓN - {MESES[m - 1].upper()} {y}"], ["Confidencial - solo socios (Valeria Ponce / Tomás Ledesma)"],
             ["Fuente: ARCA (facturación), Colppy (egresos y saldos), Mercado Pago, Horas por cliente. Cifras en pesos, netas de IVA."], [],
             ["Indicador", "Mes", "Presupuesto mes" if y == 2026 else "", "Desvío %" if y == 2026 else "", "Acumulado año"]]
    ytd_f = sum((_inv_amount(i) for i in INV if i["fecha"][:4] == str(y) and i["fecha"][:7] <= ym), ZERO)

    def bud(label):
        if y != 2026 or label not in budget:
            return None, None
        v = budget[label][m - 1]
        return v, None

    def line(lab, val, blabel=None, ytd=None):
        bv = budget[blabel][m - 1] if (y == 2026 and blabel in budget) else None
        dv = F.q((val / bv - 1) * 100) if bv else None
        rows_.append([lab, F.q(val), F.q(bv) if bv is not None else None, dv, F.q(ytd) if ytd is not None else None])
    line("Facturación neta (ARCA)", fact, "Total ingresos", ytd_f)
    for k in ("Abonos", "Proyectos", "Exportación", "Recupero de pauta"):
        line(f"   {k}", lines[k], k)
    line("Cobranzas del mes (MP + banco, incluye USD/EUR al cambio del día)", sum(cob.values()))
    line("Sueldos y cargas sociales (devengado)", sueldos, "Sueldos y cargas sociales")
    line("Freelancers y producción", terceros, "Freelancers y producción")
    line("Pauta pagada con tarjeta (a refacturar)", pauta_)
    line("Gastos de estructura (alquiler, expensas, servicios, software, honorarios, oficina)", estructura)
    line("Impuestos y comisiones (IIBB, Ley 25.413, MP, banco)", impuestos)
    line("Resultado operativo según Colppy (antes de amortizaciones y Ganancias)", res, "RESULTADO")
    rows_ += [[], ["Saldos al cierre del mes", "Importe"], ["Banco del Plata Austral cta. cte.", F.q(b.get("1.1.1.02", ZERO))],
              ["Mercado Pago", F.q(b.get("1.1.1.04", ZERO))], ["Caja chica", F.q(b.get("1.1.1.01", ZERO))],
              ["Deudores por ventas (Colppy)", F.q(b.get("1.1.2.01", ZERO))], ["Proveedores", F.q(-b.get("2.1.1.01", ZERO))]]
    cli_rows = [["Cliente", "Facturado en el mes", "Cobrado en el mes", "Horas del mes"]]
    for code in sorted(set(by_cli) | set(cob) | set(hrs), key=lambda c: CLI[c]["colppy_code"] if c in CLI else "ZZ"):
        if code not in CLI:
            continue
        cli_rows.append([CLI[code]["nickname_cobranzas_2025"] or CLI[code]["trade_name"], F.q(by_cli.get(code, ZERO)),
                         F.q(cob.get(code, ZERO)), hrs.get(code, ZERO)])
    cli_rows.append(["Total", F.q(sum(by_cli.values())), F.q(sum(cob.values())), sum(hrs.values())])
    op = open_at(cut)
    al = [["Factura", "Cliente", "Fecha", "Días", "Saldo"]]
    for k, v in sorted(op.items(), key=lambda kv: INV_BY_ID[kv[0]]["fecha"]):
        i = INV_BY_ID[k]
        days = (cut - Dt.fromisoformat(i["fecha"])).days
        if days > 60:
            al.append([k, CLI[i["client"]]["trade_name"], Dt.fromisoformat(i["fecha"]), days, F.q(v)])
    al.append(["Total vencido > 60 días", "", None, None, F.q(sum(r[4] for r in al[1:]))])
    when = dt.datetime.combine(min(F.nth_bd(*F.add_months(y, m, 1), 3), Dt(2026, 12, 4)), dt.time(21, 15))
    path = os.path.join(PLAN, "Gestión", f"Reporte de gestión {ym}.xlsx")
    D.xlsx(path, [{"name": "Resumen", "rows": rows_, "bold_rows": [0, 4, len(rows_) - 6], "widths": {"A": 70},
                   "formats": {3: "0.0"}},
                  {"name": "Clientes", "rows": cli_rows, "bold_rows": [0, len(cli_rows) - 1], "widths": {"A": 24}},
                  {"name": "Alertas cobranza", "rows": al, "bold_rows": [0, len(al) - 1], "widths": {"B": 26}}],
           creator="Valeria Ponce", when=when)
    return reg(path, "Reporte de gestión mensual (solo socios)", when.date(), ym, confidencial="socios",
               facturacion=str(F.q(fact)), vencido_60=str(F.q(sum(r[4] for r in al[1:-1]))))


def budget_2026():
    from .sistemas import presupuesto_2026_rows
    out = {}
    for r in presupuesto_2026_rows():
        if r and isinstance(r[0], str) and len(r) >= 13 and all(isinstance(x, Decimal) for x in r[1:13]):
            out[r[0]] = r[1:13]
    return out


# ================================================================== credentials deck and case studies
GREEN = colors.HexColor("#2F6B4F")
INK = colors.HexColor("#1E2A24")
CREAM = colors.HexColor("#F4F1EA")


def _docs():
    return list(csv.DictReader(open(os.path.join(V, "clientes_documentos.csv"), encoding="utf-8-sig")))


def facts():
    cd = _docs()
    pub25 = sum(int(x["publicadas"]) for x in cd if x["tipo"] == "grilla" and x["periodo"].startswith("2025"))
    rep = {c: sorted([x for x in cd if x["tipo"] == "reporte" and x["cliente"] == c], key=lambda x: x["periodo"]) for c in ("R2", "R3", "R1")}
    ca0, ca1 = rep["R2"][0], next(x for x in rep["R2"] if x["periodo"] == "2026-10")
    rs_pre = next(x for x in rep["R3"] if x["periodo"] == "2026-03")
    rs_l = [x for x in rep["R3"] if x["periodo"] in ("2026-04", "2026-05")]
    rs_post = next(x for x in rep["R3"] if x["periodo"] == "2026-06")
    act26 = sorted({i["client"] for i in INV if i["fecha"][:4] == "2026" and i["tipo"] != "NCA"})
    return dict(pub25=pub25, ca0=ca0, ca1=ca1, rs_pre=rs_pre, rs_l=rs_l, rs_post=rs_post, act26=act26,
                ret=sum(1 for c in CLI.values() if c["kind"] == "retainer"))


class Deck:
    def __init__(self, path, title):
        D.ensure_dir(path)
        self.c = canvas.Canvas(path, pagesize=landscape(A4), invariant=1)
        self.c.setTitle(D.safe(title))
        self.c.setAuthor("Brote Sur")
        self.c.setCreator("Google Slides")
        self.W, self.H = landscape(A4)
        self.n = 0

    def t(self, x, y, s, size=12, bold=False, color=INK, right=False, center=False):
        c = self.c
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.setFillColor(color)
        s = D.safe(s)
        (c.drawRightString if right else c.drawCentredString if center else c.drawString)(x, y, s)

    def para(self, x, y, txt, width, size=11, color=INK, lead=1.35):
        from reportlab.lib.utils import simpleSplit
        for ln in simpleSplit(D.safe(txt), "Helvetica", size, width):
            self.t(x, y, ln, size, color=color)
            y -= size * lead
        return y

    def slide(self, title=None, dark=False):
        if self.n:
            self.c.showPage()
        self.n += 1
        c = self.c
        c.setFillColor(GREEN if dark else CREAM)
        c.rect(0, 0, self.W, self.H, fill=1, stroke=0)
        if title:
            self.t(40, self.H - 60, title, 26, True, colors.white if dark else GREEN)
        self.t(40, 24, "brote sur · comunicación, branding y contenido", 8, color=colors.white if dark else INK)
        self.t(self.W - 40, 24, str(self.n), 8, right=True, color=colors.white if dark else INK)
        c.setFont("Helvetica", 5.5)
        c.setFillColor(colors.HexColor("#9A9A9A"))
        c.drawString(40, 12, D.SYNTH_NOTE)

    def save(self):
        self.c.showPage()
        self.c.save()


def credenciales():
    f = facts()
    path = os.path.join(COM, "Credenciales Brote Sur 2026.pdf")
    k = Deck(path, "Credenciales Brote Sur 2026")
    k.slide(dark=True)
    k.t(60, k.H - 230, "brote sur", 64, True, colors.white)
    k.t(62, k.H - 270, "Comunicación que crece con tu marca.", 20, color=colors.white)
    k.t(62, k.H - 300, "Credenciales 2026 · Buenos Aires", 13, color=colors.white)
    k.slide("Quiénes somos")
    y = k.para(40, k.H - 110, "Somos una agencia independiente de comunicación fundada en 2016 por Valeria Ponce y Tomás Ledesma. "
               "Trabajamos desde Palermo para marcas de todo el país y del exterior: estrategia, branding, redes sociales, campañas "
               "y producción de contenido, con un equipo propio de quince personas y una red estable de colaboradores "
               "especializados.", 520, 13)
    stats = [("2016", "año de fundación"), ("15", "personas en el equipo"), (str(f["ret"]), "marcas con abono mensual"),
             (f"{f['pub25']:,}".replace(",", "."), "piezas publicadas en 2025 para clientes de abono"),
             (str(len(f["act26"])), "clientes facturados en 2026")]
    for i, (a, b) in enumerate(stats):
        x = 40 + i * 155
        k.t(x, 170, a, 34, True, GREEN)
        k.para(x, 145, b, 140, 10)
    k.slide("Qué hacemos")
    svc = [("Abonos de comunicación", "Estrategia, grilla mensual, diseño, redacción, community management y reporte mensual o "
                                      "trimestral. Ajuste por IPC pactado en contrato."),
           ("Campañas y lanzamientos", "Concepto creativo, piezas para redes y vía pública, reels, producción audiovisual y plan "
                                       "de medios digitales con gestión de pauta."),
           ("Branding y packaging", "Diagnóstico, plataforma de marca, identidad visual, sistemas de packaging y manuales."),
           ("Web y editorial", "Sitios institucionales, memorias y balances, catálogos e ilustración."),
           ("Exportación de servicios", "Diseño y contenido para marcas de Estados Unidos y Europa, facturado en USD y EUR.")]
    for i, (a, b) in enumerate(svc):
        x, y = 40 + (i % 3) * 260, k.H - 120 - (i // 3) * 170
        k.c.setFillColor(colors.white)
        k.c.roundRect(x, y - 130, 240, 140, 8, fill=1, stroke=0)
        k.t(x + 14, y - 10, a, 13, True, GREEN)
        k.para(x + 14, y - 32, b, 212, 10)
    k.slide("Algunas marcas que nos eligen")
    names = [CLI[c]["trade_name"] for c in ("R1", "R2", "R3", "R6", "R7", "R8", "P1", "P2", "P5", "P9", "X1", "X2")]
    for i, nm in enumerate(names):
        x, y = 60 + (i % 4) * 190, k.H - 150 - (i // 4) * 90
        k.c.setStrokeColor(GREEN)
        k.c.roundRect(x, y - 40, 170, 60, 6, fill=0, stroke=1)
        k.t(x + 85, y - 15, nm, 11, True, INK, center=True)
    k.slide("Caso · Bodega Cuesta Alta - Vendimia 2025")
    ca0, ca1 = f["ca0"], f["ca1"]
    gr = (Decimal(ca1["seguidores"]) / Decimal(ca0["seguidores"]) - 1) * 100
    k.para(40, k.H - 110, "La bodega de Luján de Cuyo nos convocó en febrero de 2025 para su campaña de Vendimia. Entregamos la "
           "campaña completa el 31 de marzo y desde abril de 2025 llevamos su comunicación con un abono mensual.", 520, 13)
    k.t(40, 200, f"+{D.num(gr, 1)} %", 40, True, GREEN)
    k.para(40, 172, f"seguidores en Instagram entre abril de 2025 ({int(ca0['seguidores']):,}) y octubre de 2026 "
           f"({int(ca1['seguidores']):,})".replace(",", "."), 330, 11)
    k.t(420, 200, "20", 40, True, GREEN)
    k.para(420, 172, "piezas por mes en el abono, con reporte mensual de resultados", 300, 11)
    k.slide("Caso · Grupo Ribera - Lanzamiento Ribera Sur")
    pre, post = f["rs_pre"], f["rs_l"]
    reach = sum(int(x["alcance"]) for x in post) / 2
    gr2 = (Decimal(reach) / Decimal(pre["alcance"]) - 1) * 100
    k.para(40, k.H - 110, "Lanzamiento comercial del barrio Ribera Sur (abril y mayo de 2026): concepto, piezas para redes y "
           "vía pública, video del máster plan y plan de medios digitales en dos olas, gestionado por nuestro equipo de "
           "planificación.", 520, 13)
    k.t(40, 200, f"+{D.num(gr2, 0)} %", 40, True, GREEN)
    k.para(40, 172, "alcance mensual promedio en Instagram durante el lanzamiento frente a marzo de 2026", 330, 11)
    k.t(420, 200, "$ 18 M", 40, True, GREEN)
    k.para(420, 172, "de inversión en medios digitales planificada y gestionada (Meta y Google)", 300, 11)
    k.slide("Cómo trabajamos")
    steps = ["Brief y diagnóstico", "Propuesta con alcance y precio cerrado", "Plan de contenidos y aprobaciones",
             "Producción y publicación", "Reporte y mejora continua"]
    for i, s_ in enumerate(steps):
        x = 40 + i * 155
        k.c.setFillColor(GREEN)
        k.c.circle(x + 20, k.H - 160, 16, fill=1, stroke=0)
        k.t(x + 20, k.H - 165, str(i + 1), 14, True, colors.white, center=True)
        k.para(x, k.H - 200, s_, 140, 11)
    k.para(40, 180, "Cada cuenta tiene una ejecutiva responsable, reuniones semanales por Meet y una grilla mensual compartida. "
           "Las propuestas de más de $ 10 millones las aprueba la dirección antes de enviarse.", 700, 12)
    k.slide("Equipo")
    team = [("Valeria Ponce", "Socia y directora general"), ("Tomás Ledesma", "Socio y director creativo"),
            ("Julieta Sosa", "Directora de cuentas"), ("Rocío Benítez", "Directora de arte"),
            ("Florencia Giménez", "Planner de medios"), ("Nicolás Herrera", "Productor audiovisual")]
    for i, (a, b) in enumerate(team):
        x, y = 60 + (i % 3) * 250, k.H - 150 - (i // 3) * 130
        k.c.setFillColor(colors.HexColor("#C9D8CF"))
        k.c.circle(x + 30, y - 10, 28, fill=1, stroke=0)
        k.t(x + 70, y, a, 13, True)
        k.t(x + 70, y - 18, b, 10)
    k.slide("Hablemos", dark=True)
    k.t(60, k.H - 200, "julieta@brotesur.com.ar", 22, True, colors.white)
    k.t(60, k.H - 230, f"{TEL} · {WEB}", 14, color=colors.white)
    k.t(60, k.H - 255, "Gorriti 4870, 2° piso · Palermo · Ciudad Autónoma de Buenos Aires", 12, color=colors.white)
    k.save()
    return reg(path, "Credenciales de la agencia (presentación)", Dt(2026, 7, 14), "10 diapositivas")


def caso(code):
    f = facts()
    S2 = D.styles(10)
    if code == "R2":
        p = PROY["P-26-02"]
        p25 = PROY["P-25-02"]
        ca0, ca1 = f["ca0"], f["ca1"]
        gr = (Decimal(ca1["seguidores"]) / Decimal(ca0["seguidores"]) - 1) * 100
        title = "Bodega Cuesta Alta: de una campaña de Vendimia a un abono de comunicación"
        body = [("El desafío", "Bodega Cuesta Alta, de Luján de Cuyo, quería llegar a la Vendimia 2025 con una imagen renovada "
                               "y una comunidad digital que pesara tanto como su enoturismo. Hasta entonces comunicaba en redes "
                               "con recursos internos y sin una línea editorial."),
                ("Lo que hicimos", f"Aceptada la propuesta el {fmt_d(Dt.fromisoformat(p25['accepted']))}, desarrollamos el concepto "
                                   "de campaña, una serie de reels en la sala de barricas y en la cosecha, piezas para redes y "
                                   "material para la bodega. Entregamos la campaña completa el "
                                   f"{fmt_d(Dt.fromisoformat(p25['delivered']))}. Desde abril de 2025 llevamos la comunicación "
                                   "con un abono mensual de 20 piezas, reporte mensual y una reunión semanal por Meet. En 2026 "
                                   "repetimos la campaña de Vendimia, esta vez con un plan de medios digitales propio."),
                ("Resultados", f"Los seguidores de Instagram pasaron de {int(ca0['seguidores']):,} en abril de 2025 a "
                               f"{int(ca1['seguidores']):,} en octubre de 2026 (+{D.num(gr, 1)} %). El alcance mensual se "
                               f"mantuvo entre {min(int(ca0['alcance']), int(ca1['alcance'])):,} y "
                               f"{max(int(ca0['alcance']), int(ca1['alcance'])):,} cuentas, con picos en marzo por la Vendimia."
                 .replace(",", ".")),
                ("Equipo", "Agustina Paz (cuentas), Rocío Benítez (dirección de arte), Santiago Aguirre (redacción), Nicolás "
                           "Herrera (producción audiovisual) y Florencia Giménez (medios).")]
        nm = "Caso Bodega Cuesta Alta - Vendimia.pdf"
        when = Dt(2026, 7, 10)
    else:
        p = PROY["P-26-03"]
        pre, post = f["rs_pre"], f["rs_l"]
        reach = sum(int(x["alcance"]) for x in post) / 2
        gr2 = (Decimal(reach) / Decimal(pre["alcance"]) - 1) * 100
        m5 = PAUTA["M-05"]
        title = "Grupo Ribera: lanzamiento de Ribera Sur"
        body = [("El desafío", "Grupo Ribera, desarrollador de barrios en Nordelta y alrededores, necesitaba lanzar Ribera Sur, su "
                               "nuevo barrio, en un mercado inmobiliario cauteloso. Ya trabajábamos con ellos en un abono de "
                               "redes y habíamos acompañado el lanzamiento de la torre 2 de Ribera Norte en 2025."),
                ("Lo que hicimos", f"La propuesta (tres versiones) se aceptó el {fmt_d(Dt.fromisoformat(p['accepted']))}. Creamos el "
                                   "concepto de lanzamiento, el video del máster plan, piezas para redes y vía pública y "
                                   "una estrategia de medios digitales en dos olas (abril y mayo de 2026), planificada y "
                                   f"gestionada por nuestro equipo, por un total de $ {D.num(Decimal(m5['gasto_total']) / 1000000, 0)} "
                                   "millones en Meta y Google. Entregamos el último material el "
                                   f"{fmt_d(Dt.fromisoformat(p['delivered']))}."),
                ("Resultados", f"El alcance mensual promedio en Instagram durante el lanzamiento fue de {int(reach):,} cuentas, "
                               f"{D.num(gr2, 0)} % más que en marzo ({int(pre['alcance']):,}). Los seguidores crecieron de "
                               f"{int(pre['seguidores']):,} a {int(f['rs_post']['seguidores']):,} entre marzo y junio de 2026."
                 .replace(",", ".")),
                ("Equipo", "Facundo Romero (cuentas), Tomás Ledesma (dirección creativa), Ignacio Vera (diseño), Florencia "
                           "Giménez (planificación de medios) y Nicolás Herrera (producción).")]
        nm = "Caso Grupo Ribera - lanzamiento Ribera Sur.pdf"
        when = Dt(2026, 7, 10)
    st = [D.P("CASO DE ÉXITO", "s", S2), D.P(title, "h1", S2), Spacer(1, 4 * mm)]
    for h, t in body:
        st += [D.P(h, "h2", S2), D.P(t, "j", S2)]
    st += [Spacer(1, 6 * mm), D.P("Brote Sur Comunicación · julieta@brotesur.com.ar · www.brotesur.com.ar", "s", S2)]
    path = os.path.join(COM, nm)
    D.build_pdf(path, st, title=title, author="Julieta Sosa", creator="Google Docs", margins=(24, 24, 30, 22),
                on_page=bs_letterhead)
    return reg(path, "Caso de éxito (presentación comercial)", when, code)


def run(samples=False):
    out = [alta_lacteos(), alta_ribera(), alta_norte_grande(), alta_kunan(), alta_northfield(), aportes_sindicales()]
    budget = budget_2026()
    for y, m in X.PERIOD:
        if samples and (y, m) != (2026, 9):
            continue
        out.append(gestion(y, m, budget))
    out += [credenciales(), caso("R2"), caso("R3")]
    return out
