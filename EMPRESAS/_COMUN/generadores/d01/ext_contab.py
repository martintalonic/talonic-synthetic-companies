"""Extended plan, accounting: Colppy trial balances (31/12/2025 and 30/11/2026), the signed 2024 financial statements
(ejercicio N° 9, with 2023 comparatives, the auditor's report and the CPCECABA legalization) and the fixed-asset register
with the equipment invoices. Every figure comes from the books (fin / sistemas.journal) or from ext_data."""
import base64
import datetime as dt
import json
import os
from collections import defaultdict
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.graphics import renderPDF
from reportlab.platypus import Spacer, PageBreak

from . import fin as F
from . import eecc as EE
from . import ext_data as X
from .base import D, CUIT, RAZON, DOM, COLPPY, DRIVE, R, fmt_d, MESES, CLI, money
from .contratos import BS_REG, letras

mm = D.mm
W, H = A4
ZERO = Decimal(0)
Q = F.q
n = EE.n
Dt = dt.date
ADM = os.path.join(DRIVE, "Administración")
CONT = os.path.join(ADM, "Contabilidad")
EECC24_DIR = os.path.join(CONT, "Estados contables", "2024")
BU_DIR = os.path.join(CONT, "Bienes de uso")
DOCS = []          # (path, tipo, fecha, detalle) for _CONTROL
OLD_DOM = "Thames 1820, 3° B - Ciudad Autónoma de Buenos Aires (C1414)"   # sede until February 2024 (contrato social)


def reg(path, tipo, fecha, detalle="", **kw):
    DOCS.append(dict(ruta=os.path.relpath(path, os.path.dirname(os.path.dirname(DRIVE))), tipo=tipo,
                     fecha=fecha.isoformat() if hasattr(fecha, "isoformat") else fecha, detalle=detalle, **kw))
    return path


# ================================================================== Colppy trial balances
def sumas_y_saldos(cut, since, opening_from=None):
    """Rows of Colppy's 'Balance de sumas y saldos' for [since, cut]. Balance-sheet accounts start from their balance at
    since - 1 day; P&L accounts start at zero (Colppy closes the year: the 2025 result moves to Resultados no asignados)."""
    from .sistemas import ACC, journal
    E = journal()
    deb, hab, ini = defaultdict(Decimal), defaultdict(Decimal), defaultdict(Decimal)
    for d, det, lines in E:
        if d > cut:
            continue
        for a, db, cr in lines:
            if d >= since:
                deb[a] += db
                hab[a] += cr
            elif a[0] in "123":
                ini[a] += db - cr
            else:
                ini["3.1.1.01"] += db - cr        # refundición of the previous year's results
    out = []
    for a, name in ACC.items():
        i, db, cr = ini.get(a, ZERO), deb.get(a, ZERO), hab.get(a, ZERO)
        if not (i or db or cr):
            continue
        s = i + db - cr
        out.append(dict(cuenta=a, nombre=name, inicial=i, debe=db, haber=cr, saldo=s))
    assert sum(r["debe"] for r in out) == sum(r["haber"] for r in out)
    assert Q(sum(r["saldo"] for r in out)) == 0, sum(r["saldo"] for r in out)
    return out


def build_sys(cut, since, generated):
    rows_ = sumas_y_saldos(cut, since)
    title = [[f"{RAZON} - CUIT {CUIT}"], ["Balance de sumas y saldos"],
             [f"Período: {fmt_d(since)} al {fmt_d(cut)} - Moneda: Pesos argentinos - Incluye asientos de ajuste"],
             [f"Emitido: {generated.strftime('%d/%m/%Y %H:%M')} - Usuario: administracion@brotesur.com.ar"], []]
    hdr = ["Código", "Cuenta", "Saldo inicial", "Debe", "Haber", "Saldo deudor", "Saldo acreedor"]
    body = []
    for r in rows_:
        body.append([r["cuenta"], r["nombre"], r["inicial"], r["debe"], r["haber"],
                     r["saldo"] if r["saldo"] > 0 else None, -r["saldo"] if r["saldo"] < 0 else None])
    tot = ["", "TOTALES", sum(r["inicial"] for r in rows_), sum(r["debe"] for r in rows_), sum(r["haber"] for r in rows_),
           sum(r["saldo"] for r in rows_ if r["saldo"] > 0), -sum(r["saldo"] for r in rows_ if r["saldo"] < 0)]
    rows_x = title + [hdr] + body + [tot]
    name = f"Colppy - Balance de sumas y saldos {cut.strftime('%d-%m-%Y')}.xlsx"
    path = os.path.join(COLPPY, name)
    D.xlsx(path, [{"name": "Sumas y saldos", "rows": rows_x, "bold_rows": [0, 1, 5, len(rows_x) - 1],
                   "formats": {i: "#,##0.00" for i in range(2, 7)}, "freeze": "C7", "widths": {"B": 44}}],
           creator="Colppy", when=generated)
    return reg(path, "Balance de sumas y saldos (Colppy)", cut, f"{len(body)} cuentas")


# ================================================================== 2024 financial statements (ejercicio N° 9)
CUT24, CUT23 = Dt(2024, 12, 31), Dt(2023, 12, 31)
REPORT_24 = Dt(2025, 4, 4)
LEGAL_24 = Dt(2025, 4, 10)
# 2023: the firm's 2023 working paper (only what the comparative columns need)
VENTAS_2023 = dict(abonos=Decimal("152380000.00"), proyectos=Decimal("68410000.00"), export=Decimal("10870000.00"),
                   pauta=Decimal("5090000.00"))
OTROS_2023 = dict(rend=Decimal("612340.15"), fx=Decimal("388121.40"))
GAN_SCALE_2023 = [(Decimal("14301209.21"), Decimal("0"), Decimal("0.25")),
                  (Decimal("143012092.08"), Decimal("3575302.30"), Decimal("0.30")), (None, Decimal("42188567.16"), Decimal("0.35"))]
GAN_RET_2023 = Decimal("1384350.00")
PRE_2023 = Decimal("37859634.88")


def gan_2023(base):
    lo = ZERO
    for hi, fixed, rate in GAN_SCALE_2023:
        if hi is None or base <= hi:
            return Q(fixed + (base - lo) * rate)
        lo = hi


GAN_2023 = gan_2023(PRE_2023)
ITF_COMP_2023 = GAN_2023 - GAN_RET_2023 - F.ANT_BASE_2024      # anticipos 2024 = impuesto 2023 - retenciones - ITF
NET_2023 = PRE_2023 - GAN_2023
DIST_2023 = Decimal("12000000")                 # Acta 20, 24/04/2023 (approval of the 2022 statements)
RNA_2022 = F.RNA_2023 - NET_2023 + DIST_2023
# Balance-sheet detail at 31/12/2023 (totals in eecc.BAL_2023) and totals at 31/12/2022
CAJA_2023 = dict(caja=Decimal("150000.00"), mp=Decimal("2840000.00"))
COMERC_2023 = dict(prov=Decimal("4688140.00"), tarjeta=Decimal("1225700.00"))
REMUN_2023 = dict(sueldos=Decimal("9436880.20"), cargas=Decimal("5871236.44"), sind=Decimal("98412.76"),
                  gan4=Decimal("575686.00"))
FISCAL_2023 = dict(iva=Decimal("2941560.00"), iibb=Decimal("1212480.00"))
BAL_2022 = dict(deudores=Decimal("22640300.00"), otros_cred=ZERO, comerciales=Decimal("3812600.00"),
                remun=Decimal("10384900.00"), fiscal=Decimal("4215780.00"), otras=ZERO)
COMPRAS_2023 = sum(b["valor_origen"] for b in X.BIENES if b["fecha_alta"].year == 2023)
AMORT = F.BU["1.2.1.01"][2] + F.BU["1.2.1.02"][2]          # same straight-line charge in 2023, 2024 and 2025
assert sum(COMERC_2023.values()) == EE.BAL_2023["comerciales"]
assert sum(REMUN_2023.values()) == EE.BAL_2023["remun"]


def bal23():
    b = dict(EE.BAL_2023)
    b["caja"] = EE.flows()[2024]["start"]
    b["bu"] = EE.bal24()["bu"] + AMORT
    b["gan_net"] = -(b["fiscal"] - FISCAL_2023["iva"] - FISCAL_2023["iibb"])
    b["ac"] = b["caja"] + b["deudores"] + b["otros_cred"]
    b["anc"] = b["bu"]
    b["activo"] = b["ac"] + b["anc"]
    b["pc"] = b["comerciales"] + b["remun"] + b["fiscal"] + b["otras"]
    b["pasivo"] = b["pc"]
    b["pn"] = b["activo"] - b["pasivo"]
    assert b["pn"] == Decimal(120000) + F.RNA_2023, (b["pn"], F.RNA_2023)
    return b


def er_2023():
    e24 = EE.expenses_2024()
    tot23 = sum(VENTAS_2023.values()) + sum(OTROS_2023.values()) - PRE_2023
    tot24 = sum(sum(v.values()) for v in e24.values())
    k = tot23 / tot24
    out, acc = {}, ZERO
    for rub, row in e24.items():
        if rub == "Amortizaciones de bienes de uso":
            out[rub] = {"costo": Decimal("2272800.00"), "adm": Decimal("1515200.00")}
        else:
            f = k * (Decimal("0.95") + Decimal(R("e23", rub).randint(0, 100)) / 1000)
            out[rub] = {fn: Q(v * f) for fn, v in row.items()}
        acc += sum(out[rub].values())
    out["Honorarios de colaboradores independientes"]["costo"] += tot23 - acc
    return out


def figures():
    """(2024, 2023) income-statement figures by function."""
    _, y24 = EE.er_figures()
    e23 = EE.by_fn(er_2023())
    y23 = dict(ventas=sum(VENTAS_2023.values()), costo=e23["costo"], com=e23["com"], adm=e23["adm"],
               otros=sum(OTROS_2023.values()), fin=e23["fin"], gan=GAN_2023, net=NET_2023)
    y23["bruto"] = y23["ventas"] - y23["costo"]
    y23["rfin"] = y23["otros"] - y23["fin"]
    y23["pre"] = y23["bruto"] - y23["com"] - y23["adm"] + y23["rfin"]
    assert Q(y23["pre"] - PRE_2023) == 0 and Q(y23["pre"] - y23["gan"] - y23["net"]) == 0
    return y24, y23


def flows24():
    f24 = EE.flows()[2024]
    a, z = BAL_2022, bal23()
    ops = [("Resultado neto del ejercicio", NET_2023), ("Amortizaciones de bienes de uso", AMORT),
           ("(Aumento) / disminución de créditos por ventas", a["deudores"] - z["deudores"]),
           ("(Aumento) / disminución de otros créditos", a["otros_cred"] - z["otros_cred"]),
           ("Aumento / (disminución) de deudas comerciales", z["comerciales"] - a["comerciales"]),
           ("Aumento / (disminución) de remuneraciones y cargas sociales", z["remun"] - a["remun"]),
           ("Aumento / (disminución) de cargas fiscales", z["fiscal"] - a["fiscal"]),
           ("Aumento / (disminución) de otras deudas", z["otras"] - a["otras"])]
    fo = sum(v for _, v in ops)
    f23 = dict(ops=ops, fo=fo, inv=-COMPRAS_2023, fin=-DIST_2023, end=z["caja"])
    f23["var"] = fo - COMPRAS_2023 - DIST_2023
    f23["start"] = z["caja"] - f23["var"]
    return f24, f23


def hdr24(S, title, sub=None):
    st = [D.P(RAZON.upper(), "b", S), D.P(f"Domicilio legal: {EE.DOM_LEGAL}", "xs", S),
          D.P("Ejercicio económico N° 9 iniciado el 1° de enero de 2024 y finalizado el 31 de diciembre de 2024, "
              "presentado en forma comparativa con el ejercicio anterior", "xs", S), Spacer(1, 3 * mm), D.P(title, "h2", S)]
    if sub:
        st.append(D.P(sub, "xs", S))
    st.append(Spacer(1, 2 * mm))
    return st


def tbl(rows, S, bold=(), head=("", "31/12/2024", "31/12/2023")):
    return EE.stmt_table(rows, S, bold=bold, head=head)


def story24():
    S = EE.S_()
    a, z = bal23(), EE.bal24()
    y24, y23 = figures()
    f24, f23 = flows24()
    note = "Las notas 1 a 9 y los anexos I y II que se acompañan forman parte integrante de este estado."
    st = [Spacer(1, 30 * mm), D.P(RAZON.upper(), "h1", S), Spacer(1, 4 * mm), D.P("ESTADOS CONTABLES", "h2", S),
          D.P("correspondientes al ejercicio económico N° 9 finalizado el 31 de diciembre de 2024, presentados en forma "
              "comparativa con el ejercicio anterior", "n", S), Spacer(1, 12 * mm),
          D.kv_table([("Domicilio legal", EE.DOM_LEGAL),
                      ("Actividad principal", "Servicios de comunicación, publicidad y marketing digital"), ("CUIT", CUIT),
                      ("Inscripción en la I.G.J.", BS_REG.replace("inscripta en la Inspección General de Justicia ", "")),
                      ("Fecha de vencimiento del contrato social", "12 de mayo de 2115"),
                      ("Capital social suscripto e integrado", "$ 100.000 - 10.000 cuotas de $ 10 valor nominal y un voto cada una"),
                      ("Composición del capital", "Valeria Ponce 5.000 cuotas (50 %) - Tomás Ledesma 5.000 cuotas (50 %)"),
                      ("Fecha de cierre del ejercicio", "31 de diciembre"),
                      ("Moneda de presentación", "Pesos argentinos - moneda nominal (ver Nota 2.2)")],
                     [62 * mm, 108 * mm], S=S, grid=True, font_size=8.5), Spacer(1, 14 * mm),
          D.P("Contenido: Estado de situación patrimonial · Estado de resultados · Estado de evolución del patrimonio neto · "
              "Estado de flujo de efectivo · Notas 1 a 9 · Anexos I y II · Informe del auditor independiente", "s", S),
          PageBreak()]
    rows = [("ACTIVO", None, None), ("Activo corriente", None, None), ("Caja y bancos (Nota 3.1)", z["caja"], a["caja"]),
            ("Créditos por ventas (Nota 3.2)", z["deudores"], a["deudores"]), ("Otros créditos (Nota 3.3)", z["otros_cred"], a["otros_cred"]),
            ("Total del activo corriente", z["ac"], a["ac"]), ("", None, None), ("Activo no corriente", None, None),
            ("Bienes de uso (Anexo I)", z["bu"], a["bu"]), ("Total del activo no corriente", z["anc"], a["anc"]),
            ("TOTAL DEL ACTIVO", z["activo"], a["activo"]), ("", None, None), ("PASIVO", None, None), ("Pasivo corriente", None, None),
            ("Deudas comerciales (Nota 3.4)", z["comerciales"], a["comerciales"]),
            ("Remuneraciones y cargas sociales (Nota 3.5)", z["remun"], a["remun"]),
            ("Cargas fiscales (Nota 3.6)", z["fiscal"], a["fiscal"]), ("Total del pasivo corriente", z["pc"], a["pc"]),
            ("Pasivo no corriente", None, None), ("Total del pasivo no corriente", ZERO, ZERO),
            ("TOTAL DEL PASIVO", z["pasivo"], a["pasivo"]), ("", None, None),
            ("PATRIMONIO NETO (según estado respectivo)", z["pn"], a["pn"]), ("", None, None),
            ("TOTAL DEL PASIVO Y PATRIMONIO NETO", z["pasivo"] + z["pn"], a["pasivo"] + a["pn"])]
    bold = {"Activo corriente", "Activo no corriente", "Pasivo corriente", "Pasivo no corriente", "Total del activo corriente",
            "Total del activo no corriente", "Total del pasivo corriente", "Total del pasivo no corriente"}
    st += hdr24(S, "ESTADO DE SITUACIÓN PATRIMONIAL", "al 31 de diciembre de 2024, comparativo con el 31 de diciembre de "
                                                      "2023 - en pesos") + [tbl(rows, S, bold), Spacer(1, 3 * mm),
                                                                          D.P(note, "xs", S), PageBreak()]
    rows = [("Ventas netas de servicios (Nota 4)", y24["ventas"], y23["ventas"]),
            ("Costo de los servicios prestados (Anexo II)", -y24["costo"], -y23["costo"]),
            ("Ganancia bruta", y24["bruto"], y23["bruto"]), ("", None, None),
            ("Gastos de comercialización (Anexo II)", -y24["com"], -y23["com"]),
            ("Gastos de administración (Anexo II)", -y24["adm"], -y23["adm"]),
            ("Resultados financieros y por tenencia (Nota 5)", y24["rfin"], y23["rfin"]),
            ("Resultado antes del impuesto a las ganancias", y24["pre"], y23["pre"]),
            ("Impuesto a las ganancias (Nota 6)", -y24["gan"], -y23["gan"]), ("", None, None),
            ("GANANCIA NETA DEL EJERCICIO", y24["net"], y23["net"])]
    st += hdr24(S, "ESTADO DE RESULTADOS", "por el ejercicio finalizado el 31 de diciembre de 2024, comparativo con el "
                                           "ejercicio anterior - en pesos") + \
        [tbl(rows, S, {"Ganancia bruta", "Resultado antes del impuesto a las ganancias"}, ("", "2024", "2023")),
         Spacer(1, 3 * mm), D.P(note, "xs", S), PageBreak()]
    head = ["Concepto", "Capital social", "Reserva legal", "Resultados no asignados", "Total 2024", "Total 2023"]
    tb = [head,
          ["Saldos al inicio del ejercicio", n(100000), n(20000), n(F.RNA_2023), n(Decimal(120000) + F.RNA_2023),
           n(Decimal(120000) + RNA_2022)],
          ["Distribución de utilidades - Acta N° 21 del 22/04/2024", "", "", n(-F.DIST_2024), n(-F.DIST_2024), "-"],
          ["Distribución de utilidades - Acta N° 20 del 24/04/2023", "", "", "", "-", n(-DIST_2023)],
          ["Ganancia neta del ejercicio", "", "", n(F.NET_2024), n(F.NET_2024), n(NET_2023)],
          ["Saldos al cierre del ejercicio", n(100000), n(20000), n(F.RNA_2024), n(Decimal(120000) + F.RNA_2024),
           n(Decimal(120000) + F.RNA_2023)]]
    assert Decimal(120000) + F.RNA_2024 == z["pn"]
    st += hdr24(S, "ESTADO DE EVOLUCIÓN DEL PATRIMONIO NETO", "por el ejercicio finalizado el 31 de diciembre de 2024, "
                                                              "comparativo con el ejercicio anterior - en pesos") + \
        [D.table(tb, [52 * mm, 22 * mm, 22 * mm, 28 * mm, 25 * mm, 25 * mm], right=(1, 2, 3, 4, 5), S=S, bold_rows=(-1,),
                 font_size=7.6), Spacer(1, 3 * mm),
         D.P("La reserva legal alcanza el 20 % del capital social (art. 70 Ley 19.550).", "xs", S), D.P(note, "xs", S),
         PageBreak()]
    rows = [("VARIACIONES DEL EFECTIVO", None, None), ("Efectivo al inicio del ejercicio", f24["start"], f23["start"]),
            ("Efectivo al cierre del ejercicio", f24["end"], f23["end"]),
            ("Aumento / (disminución) neta del efectivo", f24["var"], f23["var"]), ("", None, None),
            ("CAUSAS DE LAS VARIACIONES DEL EFECTIVO", None, None), ("Actividades operativas", None, None)]
    for (lab, v24), (_, v23) in zip(f24["ops"], f23["ops"]):
        rows.append((lab, v24, v23))
    rows += [("Flujo neto de efectivo generado por las actividades operativas", f24["fo"], f23["fo"]),
             ("Actividades de inversión", None, None), ("Adquisiciones de bienes de uso (Anexo I)", ZERO, -COMPRAS_2023),
             ("Flujo neto de efectivo utilizado en las actividades de inversión", ZERO, -COMPRAS_2023),
             ("Actividades de financiación", None, None),
             ("Distribución de utilidades a los socios", f24["fin"], f23["fin"]),
             ("Flujo neto de efectivo utilizado en las actividades de financiación", f24["fin"], f23["fin"]),
             ("Aumento / (disminución) neta del efectivo", f24["var"], f23["var"])]
    boldf = {"Actividades operativas", "Actividades de inversión", "Actividades de financiación",
             "Flujo neto de efectivo generado por las actividades operativas",
             "Flujo neto de efectivo utilizado en las actividades de inversión",
             "Flujo neto de efectivo utilizado en las actividades de financiación", "Aumento / (disminución) neta del efectivo"}
    st += hdr24(S, "ESTADO DE FLUJO DE EFECTIVO", "por el ejercicio finalizado el 31 de diciembre de 2024, comparativo con "
                                                  "el ejercicio anterior - método indirecto - en pesos") + \
        [tbl(rows, S, boldf, ("", "2024", "2023")), Spacer(1, 3 * mm),
         D.P("Se considera efectivo a la caja y a los saldos en cuentas bancarias y en la cuenta de dinero electrónico (Nota "
             "3.1).", "xs", S), D.P(note, "xs", S), PageBreak()]
    st += notes24(S, a, z, y24, y23) + anexo_bu24(S) + anexo_gastos24(S) + auditor24(S) + legalizacion(S)
    return st


def notes24(S, a, z, y24, y23):
    b24, _ = F.opening()
    g = lambda x: b24.get(x, ZERO)
    T = lambda rows: D.table([["", "31/12/2024", "31/12/2023"]] + [[r[0], n(r[1]), n(r[2])] for r in rows],
                             [110 * mm, 32 * mm, 32 * mm], right=(1, 2), S=S, bold_rows=(-1,), grid=False, pad=1.6,
                             font_size=7.8)
    banco23 = a["caja"] - CAJA_2023["caja"] - CAJA_2023["mp"]
    staff = len([p for p in F.SAL_2025 if F.active(p, 2024, 12) and p != "bs15"])
    st = hdr24(S, "NOTAS A LOS ESTADOS CONTABLES", "correspondientes al ejercicio finalizado el 31 de diciembre de 2024 - "
                                                   "en pesos")
    st += [D.P("NOTA 1 - INFORMACIÓN GENERAL", "h3", S),
           D.P(f"{RAZON} (la \"Sociedad\") fue constituida el 2 de mayo de 2016 e {BS_REG}. Su actividad principal es la "
               "prestación de servicios de comunicación, publicidad y marketing digital a empresas del país y del exterior, "
               f"bajo la modalidad de abonos mensuales y proyectos. Al 31 de diciembre de 2024 la dotación era de "
               f"{letras(staff)} empleados en relación de dependencia. En febrero de 2024 la Sociedad trasladó su sede a "
               "Gorriti 4870, 2° piso, Ciudad Autónoma de Buenos Aires, en virtud de un contrato de locación por tres años.",
               "j", S),
           D.P("NOTA 2 - NORMAS CONTABLES", "h3", S),
           D.P("2.1. Normas aplicadas. Los estados contables han sido preparados de acuerdo con las normas contables "
               "profesionales argentinas vigentes en la Ciudad Autónoma de Buenos Aires (Resoluciones Técnicas N° 8, 9, 16, "
               "17 y 41 de la F.A.C.P.C.E., adoptadas por el C.P.C.E.C.A.B.A.), en su versión para entes pequeños, excepto "
               "por lo indicado en la Nota 2.2.", "j", S),
           D.P("2.2. Unidad de medida. La Sociedad presenta sus estados contables en moneda nominal, sin reconocer los "
               "efectos de las variaciones en el poder adquisitivo de la moneda, lo que constituye un apartamiento de la "
               "Resolución Técnica N° 6, que requiere la reexpresión en moneda homogénea en contextos de alta inflación como "
               "el verificado en los ejercicios 2023 y 2024. La gerencia adoptó este criterio por razones de costo; su efecto "
               "no ha sido cuantificado y se estima significativo, principalmente sobre los bienes de uso, el patrimonio neto "
               "y los resultados.", "j", S),
           D.P("2.3. Criterios de valuación. Caja y bancos, créditos y deudas en pesos: a su valor nominal. Bienes de uso: a "
               "su costo de adquisición, neto de amortizaciones calculadas por el método de la línea recta, con año de alta "
               "completo (equipos de computación: 5 años; muebles y útiles: 10 años). Impuesto a las ganancias: por el "
               "método del impuesto a pagar, conforme lo admite la Resolución Técnica N° 41.", "j", S),
           D.P("NOTA 3 - COMPOSICIÓN DE LOS PRINCIPALES RUBROS", "h3", S), D.P("3.1. Caja y bancos", "b", S),
           T([("Caja en pesos", g("1.1.1.01"), CAJA_2023["caja"]),
              ("Banco del Plata Austral S.A. - cuenta corriente en pesos", g("1.1.1.02"), banco23),
              ("Mercado Pago - cuenta de dinero electrónico (CVU)", g("1.1.1.04"), CAJA_2023["mp"]),
              ("Total", z["caja"], a["caja"])]),
           Spacer(1, 2 * mm), D.P("3.2. Créditos por ventas", "b", S),
           T([("Deudores por servicios prestados", z["deudores"], a["deudores"]), ("Total", z["deudores"], a["deudores"])]),
           Spacer(1, 1 * mm)]
    ag = defaultdict(Decimal)
    for x in F.OPEN_AR:
        due = x["fecha_factura"] + dt.timedelta(days=int(CLI[x["client"]]["pay_days"]))
        k = "A vencer - hasta 3 meses" if due > CUT24 else "Vencidos - hasta 30 días"
        ag[k] += x["total"]
    st.append(D.table([["Plazos de los créditos por ventas al 31/12/2024", "Importe"]] +
                      [[k, n(ag[k])] for k in ("Vencidos - hasta 30 días", "A vencer - hasta 3 meses") if ag[k]] +
                      [["Total", n(z["deudores"])]], [110 * mm, 32 * mm], right=(1,), S=S, bold_rows=(-1,), font_size=7.6,
                      pad=1.5))
    assert sum(ag.values()) == z["deudores"]
    st += [Spacer(1, 1 * mm), D.P("Los créditos no devengan intereses. Fueron cancelados en su totalidad en enero y febrero de "
                                  "2025. No se constituyó previsión para deudores incobrables.", "xs", S),
           Spacer(1, 2 * mm), D.P("3.3. Otros créditos", "b", S),
           T([("Impuesto a las ganancias - saldo a favor", ZERO, ZERO), ("Total", z["otros_cred"], a["otros_cred"])]),
           Spacer(1, 2 * mm), D.P("3.4. Deudas comerciales", "b", S),
           T([("Proveedores", -g("2.1.1.01"), COMERC_2023["prov"]),
              ("Tarjeta de crédito corporativa a pagar", -g("2.1.1.02"), COMERC_2023["tarjeta"]),
              ("Total", z["comerciales"], a["comerciales"])]),
           Spacer(1, 2 * mm), D.P("3.5. Remuneraciones y cargas sociales", "b", S),
           T([("Sueldos a pagar", -g("2.1.3.01"), REMUN_2023["sueldos"]),
              ("Cargas sociales a pagar (F.931)", -g("2.1.3.02"), REMUN_2023["cargas"]),
              ("Retenciones sindicales a pagar", -g("2.1.3.03"), REMUN_2023["sind"]),
              ("Retenciones impuesto a las ganancias 4ta. categoría a pagar", -g("2.1.3.04"), REMUN_2023["gan4"]),
              ("Total", z["remun"], a["remun"])]),
           Spacer(1, 2 * mm), D.P("3.6. Cargas fiscales", "b", S),
           T([("Impuesto al valor agregado a pagar", -g("2.1.2.02"), FISCAL_2023["iva"]),
              ("Impuesto sobre los ingresos brutos a pagar", -g("2.1.2.03"), FISCAL_2023["iibb"]),
              ("Impuesto a las ganancias a pagar, neto de anticipos y retenciones (Nota 6)", -z["gan_net"], -a["gan_net"]),
              ("Total", z["fiscal"], a["fiscal"])]),
           Spacer(1, 1 * mm),
           D.P("Todas las deudas son corrientes, no devengan intereses y vencen dentro de los tres meses siguientes al cierre; "
               "no existen deudas vencidas.", "xs", S)]
    v24 = [EE.VENTAS_2024[k] for k in ("abonos", "proyectos", "export", "pauta")]
    v23 = [VENTAS_2023[k] for k in ("abonos", "proyectos", "export", "pauta")]
    labs = ("Abonos mensuales de comunicación", "Proyectos", "Exportaciones de servicios", "Recupero de pauta y fee de gestión")
    st += [Spacer(1, 2 * mm), D.P("NOTA 4 - VENTAS NETAS DE SERVICIOS", "h3", S),
           D.table([["", "2024", "2023"]] + [[l_, n(x), n(y)] for l_, x, y in zip(labs, v24, v23)] +
                   [["Total", n(sum(v24)), n(sum(v23))]], [110 * mm, 32 * mm, 32 * mm], right=(1, 2), S=S, bold_rows=(-1,),
                   grid=False, pad=1.6, font_size=7.8)]
    e24, e23 = EE.expenses_2024(), er_2023()
    st += [Spacer(1, 2 * mm), D.P("NOTA 5 - RESULTADOS FINANCIEROS Y POR TENENCIA", "h3", S),
           D.table([["", "2024", "2023"],
                    ["Rendimientos de la cuenta de dinero electrónico", n(EE.OTROS_2024["rend"]), n(OTROS_2023["rend"])],
                    ["Diferencias de cambio", n(EE.OTROS_2024["fx"]), n(OTROS_2023["fx"])],
                    ["Impuesto sobre créditos y débitos bancarios (porción no computable)",
                     n(-e24["Impuesto sobre créditos y débitos bancarios"]["fin"]),
                     n(-e23["Impuesto sobre créditos y débitos bancarios"]["fin"])],
                    ["Gastos e intereses bancarios", n(-e24["Gastos e intereses bancarios"]["fin"]),
                     n(-e23["Gastos e intereses bancarios"]["fin"])],
                    ["Total", n(y24["rfin"]), n(y23["rfin"])]],
                   [110 * mm, 32 * mm, 32 * mm], right=(1, 2), S=S, bold_rows=(-1,), grid=False, pad=1.6, font_size=7.8)]
    ant24 = sum(x for x, d in zip(F.ANT_2024, F.ANT_2024_DATES) if d.year == 2024)
    ant23 = GAN_2023 - GAN_RET_2023 - ITF_COMP_2023 + a["gan_net"]
    st += [Spacer(1, 2 * mm), D.P("NOTA 6 - IMPUESTO A LAS GANANCIAS", "h3", S),
           D.P("La Sociedad determina el impuesto aplicando la escala del artículo 73 de la ley del impuesto sobre el "
               "resultado impositivo del ejercicio, que no difiere significativamente del resultado contable.", "j", S),
           D.table([["", "2024", "2023"], ["Resultado antes del impuesto", n(F.PL_2024["pre"]), n(PRE_2023)],
                    ["Impuesto determinado (escala art. 73)", n(F.GAN_2024), n(GAN_2023)],
                    ["Menos: retenciones sufridas", n(-F.GAN_RET_2024), n(-GAN_RET_2023)],
                    ["Menos: impuesto sobre créditos y débitos computable", n(-F.ITF_COMP_2024), n(-ITF_COMP_2023)],
                    ["Menos: anticipos ingresados al cierre", n(-ant24), n(-ant23)],
                    ["Saldo a pagar al cierre", n(-z["gan_net"]), n(-a["gan_net"])]],
                   [110 * mm, 32 * mm, 32 * mm], right=(1, 2), S=S, bold_rows=(-1,), grid=False, pad=1.6, font_size=7.8),
           D.P(f"Los anticipos del período fiscal 2025 se determinan sobre el impuesto 2024 neto de retenciones y del impuesto "
               f"sobre créditos y débitos computable (base $ {D.num(F.GAN_2024 - F.GAN_RET_2024 - F.ITF_COMP_2024)}).", "xs", S),
           Spacer(1, 2 * mm), D.P("NOTA 7 - SALDOS Y OPERACIONES CON PARTES RELACIONADAS", "h3", S),
           D.P("Los socios no perciben remuneraciones ni honorarios; su retribución consiste en la participación en las "
               "utilidades. No existen saldos con socios al cierre de ninguno de los ejercicios.", "j", S),
           D.P("NOTA 8 - HECHOS POSTERIORES AL CIERRE", "h3", S),
           D.P("Con fecha 6 de enero de 2025 la Sociedad incorporó un pasante en el marco de la Ley 26.427 (sistema de "
               "pasantías educativas), por convenio con la Universidad Tres Fuentes. Desde enero de 2025 las cobranzas de "
               "clientes se reciben en la cuenta de dinero electrónico de la Sociedad (CVU). No existen otros hechos "
               "posteriores que modifiquen significativamente la situación patrimonial y los resultados del ejercicio.", "j", S),
           D.P("NOTA 9 - RESTRICCIONES A LA DISTRIBUCIÓN DE UTILIDADES", "h3", S),
           D.P("De acuerdo con el artículo 70 de la Ley 19.550, la Sociedad debe destinar el 5 % de las ganancias del "
               "ejercicio a la reserva legal hasta alcanzar el 20 % del capital social. Dicho tope se encuentra alcanzado.",
               "j", S), PageBreak()]
    return st


def anexo_bu24(S):
    rows = [["Rubro", "Valor de origen al inicio", "Altas", "Valor de origen al cierre", "Amort. acum. al inicio",
             "Alícuota", "Amort. del ejercicio", "Amort. acum. al cierre", "Neto 31/12/2024", "Neto 31/12/2023"]]
    tot = [ZERO] * 8
    for acc, (name, vo, am, acc24) in F.BU.items():
        dep24 = sum(b["valor_origen"] / b["vida_util"] for b in X.BIENES if b["cuenta"] == acc
                    and 2024 - b["fecha_alta"].year < b["vida_util"])
        dep24 = Q(dep24)
        acc0 = acc24 - dep24
        r = [vo, ZERO, vo, acc0, dep24, acc24, vo - acc24, vo - acc0]
        tot = [x + y for x, y in zip(tot, r)]
        rows.append([name] + [n(x) for x in r[:4]] + ["20 %" if acc == "1.2.1.01" else "10 %"] + [n(x) for x in r[4:]])
    rows.append(["Totales"] + [n(x) for x in tot[:4]] + [""] + [n(x) for x in tot[4:]])
    assert tot[4] == AMORT
    return hdr24(S, "ANEXO I - BIENES DE USO", "al 31 de diciembre de 2024, comparativo con el ejercicio anterior - en "
                                               "pesos") + \
        [D.table(rows, [26 * mm, 18 * mm, 10 * mm, 18 * mm, 18 * mm, 12 * mm, 17 * mm, 18 * mm, 17 * mm, 17 * mm],
                 right=tuple(range(1, 10)), S=S, bold_rows=(-1,), font_size=6.8), Spacer(1, 2 * mm),
         D.P("No hubo altas ni bajas de bienes de uso en el ejercicio. En 2023 se incorporaron bienes por $ "
             f"{D.num(COMPRAS_2023)} (mobiliario de la sala creativa y una notebook).", "xs", S), Spacer(1, 4 * mm)]


def anexo_gastos24(S):
    e24, e23 = EE.expenses_2024(), er_2023()
    rows = [["Rubro", "Costo de los servicios", "Gastos de comercialización", "Gastos de administración",
             "Gastos financieros", "Total 2024", "Total 2023"]]
    tot = defaultdict(Decimal)
    for rub, _ in EE.RUBRO:
        r = e24[rub]
        label = EE.OLD_RUBRO.get(rub, rub)
        t23 = sum(e23[rub].values())
        rows.append([label] + [n(r.get(fn, ZERO)) for fn in ("costo", "com", "adm", "fin")] + [n(sum(r.values())), n(t23)])
        for fn in ("costo", "com", "adm", "fin"):
            tot[fn] += r.get(fn, ZERO)
        tot["t24"] += sum(r.values())
        tot["t23"] += t23
    rows.append(["Totales"] + [n(tot[k]) for k in ("costo", "com", "adm", "fin", "t24", "t23")])
    return hdr24(S, "ANEXO II - INFORMACIÓN REQUERIDA POR EL ART. 64, INC. I, APARTADO b) DE LA LEY 19.550",
                 "gastos por naturaleza y por función - ejercicio finalizado el 31 de diciembre de 2024, comparativo con el "
                 "ejercicio anterior - en pesos") + \
        [D.table(rows, [50 * mm, 21 * mm, 21 * mm, 21 * mm, 18 * mm, 22 * mm, 22 * mm], right=(1, 2, 3, 4, 5, 6), S=S,
                 bold_rows=(-1,), font_size=6.9), Spacer(1, 3 * mm),
         D.P("Las remuneraciones y contribuciones se asignan según el área de cada empleado. El alquiler se distribuye según la "
             "superficie ocupada por cada área.", "xs", S), PageBreak()]


def auditor24(S):
    b24, _ = F.opening()
    sipa = -b24["2.1.3.02"]
    p = lambda t: D.P(t, "j", S)
    h = lambda t: D.P(t, "h3", S)
    return [D.P("INFORME DE AUDITORÍA EMITIDO POR EL AUDITOR INDEPENDIENTE", "h2", S), Spacer(1, 2 * mm),
            D.P(f"Señores Socios y Gerentes de<br/><b>{RAZON.upper()}</b><br/>CUIT: {CUIT}<br/>Domicilio legal: {EE.DOM_LEGAL}",
                "j", S, markup=True),
            h("Informe sobre la auditoría de los estados contables"), h("Opinión con salvedades"),
            p("He auditado los estados contables de BROTE SUR COMUNICACIÓN S.R.L. (la \"Sociedad\"), que comprenden el estado de "
              "situación patrimonial al 31 de diciembre de 2024, el estado de resultados, el estado de evolución del patrimonio "
              "neto y el estado de flujo de efectivo correspondientes al ejercicio económico terminado en dicha fecha, así como "
              "las notas 1 a 9 y los anexos I y II, que incluyen un resumen de las políticas contables significativas."),
            p("En mi opinión, excepto por los efectos de la cuestión descripta en la sección \"Fundamento de la opinión con "
              "salvedades\", los estados contables adjuntos presentan razonablemente, en todos los aspectos significativos, la "
              "situación patrimonial de BROTE SUR COMUNICACIÓN S.R.L. al 31 de diciembre de 2024, así como sus resultados, la "
              "evolución de su patrimonio neto y el flujo de su efectivo correspondientes al ejercicio terminado en esa fecha, "
              "de conformidad con las normas contables profesionales argentinas."),
            h("Fundamento de la opinión con salvedades"),
            p("Tal como se indica en la Nota 2.2, la Sociedad no ha reexpresado sus estados contables en moneda homogénea, tal "
              "como lo requiere la Resolución Técnica N° 6 de la F.A.C.P.C.E. en un contexto de alta inflación. De haberse "
              "aplicado dicha norma, el patrimonio neto, los bienes de uso, los resultados del ejercicio y la información "
              "comparativa se verían significativamente modificados. No he cuantificado dichos efectos."),
            p("He llevado a cabo mi auditoría de conformidad con las normas de auditoría establecidas en la sección III.A de la "
              "Resolución Técnica N° 37 de la F.A.C.P.C.E. Soy independiente de la Sociedad y he cumplido las demás "
              "responsabilidades de ética de conformidad con el Código de Ética del Consejo Profesional y de la Resolución "
              "Técnica N° 37. Considero que los elementos de juicio que he obtenido proporcionan una base suficiente y adecuada "
              "para mi opinión con salvedades."),
            h("Responsabilidades de la Gerencia en relación con los estados contables"),
            p("La Gerencia es responsable de la preparación y presentación razonable de los estados contables adjuntos de "
              "conformidad con las normas contables profesionales argentinas, y del control interno que considere necesario "
              "para permitir la preparación de estados contables libres de incorrección significativa, debida a fraude o "
              "error."),
            h("Responsabilidades del auditor en relación con la auditoría de los estados contables"),
            p("Mis objetivos son obtener una seguridad razonable de que los estados contables en su conjunto están libres de "
              "incorrección significativa, debida a fraude o error, y emitir un informe de auditoría que contenga mi opinión. "
              "Como parte de la auditoría, apliqué mi juicio profesional y mantuve una actitud de escepticismo profesional: "
              "identifiqué y evalué los riesgos de incorrección significativa, obtuve conocimiento del control interno "
              "relevante, evalué la adecuación de las políticas contables y la razonabilidad de las estimaciones, y obtuve "
              "confirmación directa de los saldos bancarios al cierre."),
            h("Informe sobre otros requerimientos legales y reglamentarios"),
            p("a) Los estados contables adjuntos se encuentran asentados en el libro Inventarios y Balances de la Sociedad y "
              "surgen de registros contables llevados, en sus aspectos formales, de conformidad con las disposiciones legales "
              "vigentes, mediante el sistema de registración autorizado."),
            p(f"b) Según surge de los registros contables de la Sociedad, el pasivo devengado al 31 de diciembre de 2024 a favor "
              f"del Sistema Integrado Previsional Argentino en concepto de aportes y contribuciones previsionales ascendía a "
              f"$ {D.num(sipa, 2)}, no siendo exigible a esa fecha."),
            p("c) He aplicado los procedimientos sobre prevención del lavado de activos de origen delictivo y financiación del "
              "terrorismo previstos en las normas profesionales emitidas por el Consejo Profesional de Ciencias Económicas de "
              "la Ciudad Autónoma de Buenos Aires."),
            Spacer(1, 4 * mm), p(f"Ciudad Autónoma de Buenos Aires, {REPORT_24.day} de abril de {REPORT_24.year}."),
            Spacer(1, 12 * mm),
            D.P(f"<b>{EE.AUDITOR}</b><br/>{EE.AUD_MAT}<br/>Socio de Sarmiento & Galván S.R.L.", "n", S, markup=True),
            PageBreak()]


def legalizacion(S):
    rr = R("legal24")
    num = f"{rr.randint(100000, 999999)}"
    code = D.h("cpce-legal", num, n=16).upper()
    p = lambda t: D.P(t, "j", S)
    return [Spacer(1, 10 * mm), D.P("CONSEJO PROFESIONAL DE CIENCIAS ECONÓMICAS<br/>DE LA CIUDAD AUTÓNOMA DE BUENOS AIRES",
                                    "h2", S, markup=True),
            D.P("LEGALIZACIÓN", "h3", S), Spacer(1, 4 * mm),
            p(f"Legalización N° {num[:3]}.{num[3:]} - Fecha: {fmt_d(LEGAL_24)}"),
            p(f"Legalizamos de acuerdo con las facultades otorgadas a este Consejo Profesional por las leyes 466 (art. 2, inc. d) "
              f"y 20.488 (art. 21, inc. i) la actuación profesional de fecha {fmt_d(REPORT_24)} referida a Estados Contables "
              f"de fecha 31/12/2024 perteneciente a {RAZON.upper()}, CUIT {CUIT}, para ser presentada ante la Inspección "
              f"General de Justicia, que se corresponde con la que el Dr. {EE.AUDITOR.upper()}, Contador Público (UBA), tiene "
              "registrada en la matrícula T° 198 F° 77 y que se han efectuado los controles de matrícula vigente y control "
              "formal de dicha actuación profesional de conformidad con lo previsto en la Res. C 236/88, no implicando estos "
              "controles la emisión de un juicio técnico sobre la actuación profesional."),
            Spacer(1, 6 * mm),
            D.kv_table([("Código de verificación", f"{code[:4]}-{code[4:8]}-{code[8:12]}-{code[12:]}"),
                        ("Oblea de seguridad", f"N° {rr.randint(1000000, 9999999)}")], [50 * mm, 90 * mm], S=S, grid=True),
            Spacer(1, 10 * mm),
            D.Stamp(["C.P.C.E.C.A.B.A.", "LEGALIZACIONES", fmt_d(LEGAL_24)], seed="cpce24", w=60 * mm, h_=20 * mm,
                    color="#1B4F8C"),
            D.Signature("cpce-firma", w=40 * mm, h_=12 * mm, color="#1B4F8C"),
            D.P("Dra. Laura B. Montenegro<br/>Secretaria de Legalizaciones", "n", S, markup=True)]


def build_eecc24():
    path = os.path.join(EECC24_DIR, "EECC 2024 Brote Sur - firmado.pdf")
    D.scan_story(path, story24(), seed="eecc24", when=LEGAL_24 + dt.timedelta(days=3), margins=(18, 18, 18, 24),
                 page_numbers="Página {p}", on_page=footer24(), title="", author="", creator="")
    return reg(path, "Estados contables 2024 firmados (escaneo) con informe del auditor y legalización", REPORT_24,
               "Ejercicio N° 9")


def footer24():
    def on_page(c, doc):
        if doc.page == 1:
            return
        w = D.A4[0]
        c.saveState()
        c.setFont("Helvetica", 6.3)
        c.setFillColor(colors.HexColor("#444444"))
        c.drawString(18 * mm, 15 * mm, D.safe("Firmado a efectos de su identificación con mi informe de fecha "
                                              f"{REPORT_24.strftime('%d/%m/%Y')}"))
        c.drawString(18 * mm, 12 * mm, D.safe(f"{EE.AUDITOR} - {EE.AUD_MAT}"))
        c.drawRightString(w - 18 * mm, 12 * mm, D.safe("Valeria Ponce - Socia gerente"))
        for seed, x, col in (("ms-aud24", 40 * mm, "#16213E"), ("vp-r24", w - 62 * mm, "#1F2F6B")):
            sg = D.Signature(seed, w=30 * mm, h_=8 * mm, color=col)
            sg.wrapOn(c, 0, 0)
            sg.drawOn(c, x, 17 * mm)
        c.restoreState()
    return on_page


# ================================================================== fixed-asset register and equipment invoices
def build_registro():
    hdr = ["N° de bien", "Cuenta", "Descripción", "Proveedor", "Factura", "Fecha de alta", "Cant.", "Valor de origen",
           "Vida útil (años)", "Amort. acum. 31/12/2024", "Amortización 2025", "Amort. acum. 31/12/2025",
           "Valor residual 31/12/2024", "Valor residual 31/12/2025", "Amort. 2026 (a contabilizar al cierre)",
           "Ubicación / asignado", "N° de serie"]
    rows_ = [hdr]
    for b in X.BIENES:
        rows_.append([b["id"], b["cuenta"], b["descripcion"], b["proveedor"], b["factura"], b["fecha_alta"], b["cantidad"],
                      b["valor_origen"], b["vida_util"], b["amort_acum_2024"], b["amort_2025"], b["amort_acum_2025"],
                      b["neto_2024"], b["neto_2025"], b["amort_2026_proyectada"], b["ubicacion"], b["serie"]])
    tot = ["", "", "TOTAL", "", "", None, None] + [sum(r[i] for r in rows_[1:]) if i != 8 else None for i in range(7, 15)] + ["", ""]
    rows_.append(tot)
    res = [["Cuenta", "Rubro", "Valor de origen", "Amort. acum. 31/12/2024", "Amortización 2025", "Amort. acum. 31/12/2025",
            "Neto 31/12/2024", "Neto 31/12/2025", "Control Anexo I EECC 2025"]]
    for acc, (name, vo, am, acc24) in F.BU.items():
        its = [b for b in X.BIENES if b["cuenta"] == acc]
        res.append([acc, name, sum(b["valor_origen"] for b in its), sum(b["amort_acum_2024"] for b in its),
                    sum(b["amort_2025"] for b in its), sum(b["amort_acum_2025"] for b in its),
                    sum(b["neto_2024"] for b in its), sum(b["neto_2025"] for b in its), "OK"])
    res.append(["", "Total", *[sum(r[i] for r in res[1:]) for i in range(2, 8)], ""])
    sched = [["N° de bien", "Descripción"] + [str(y) for y in range(2019, 2027)]]
    for b in X.BIENES:
        dep = Q(b["valor_origen"] / b["vida_util"])
        sched.append([b["id"], b["descripcion"]] + [dep if 0 <= y - b["fecha_alta"].year < b["vida_util"] else None
                                                    for y in range(2019, 2027)])
    notas = [["Notas"], ["Criterio: línea recta, año de alta completo, sin valor residual (Nota 2.3 de los EECC)."],
             ["Equipos de computación: 5 años (20 %). Muebles y útiles: 10 años (10 %)."],
             ["Los bienes BU-007 a BU-012 (compra de noviembre/diciembre 2021) quedan totalmente amortizados al 31/12/2025 y "
              "siguen en uso."],
             ["Sin altas ni bajas en 2024, 2025 y 2026 (hasta noviembre). Las notebooks de la planta abierta se mudaron a Gorriti "
              "en febrero 2024."],
             ["Inventario físico realizado por Luciano Ferreyra el 27/03/2026: todos los bienes presentes."]]
    path = os.path.join(BU_DIR, "Registro de bienes de uso.xlsx")
    D.xlsx(path, [{"name": "Registro", "rows": rows_, "freeze": "D2", "autofilter": True, "bold_rows": [0, len(rows_) - 1],
                   "widths": {"C": 46, "D": 34}},
                  {"name": "Resumen por cuenta", "rows": res, "bold_rows": [0, len(res) - 1], "widths": {"B": 26}},
                  {"name": "Cuadro de amortizaciones", "rows": sched, "widths": {"B": 46}},
                  {"name": "Notas", "rows": notas, "widths": {"A": 120}}],
           creator="Carolina Méndez", when=dt.datetime(2026, 3, 27, 17, 40))
    return reg(path, "Registro de bienes de uso", Dt(2026, 3, 27), f"{len(X.BIENES)} bienes")


INV_NAMES = {"0003-00004127": "factura muebles 2019 escaneada.pdf", "0003-00006480": "Equipamientos Belgrano FC 0003-6480.pdf",
             "0003-00006611": "Factura sillas ago-2021.pdf", "0004-00001302": "Factura equipo Equipamientos Corporativos 2023.pdf",
             "0007-00018834": "FC Compudata 0007-00018834 notebooks.pdf", "0007-00018835": "FC Compudata 0007-00018835 monitores.pdf",
             "0007-00018901": "Compudata NAS dic21.pdf", "0002-00009921": "ImagenPro FA 0002-00009921 workstation.pdf",
             "0002-00009922": "ImagenPro FA 0002-00009922 camara.pdf", "0007-00024410": "Factura equipo Compudata 2022.pdf",
             "0002-00011745": "tabletas graficas ImagenPro 2022.pdf", "0007-00025102": "FC 0007-00025102 impresora.pdf",
             "0007-00031876": "Factura equipo Compudata 2023 notebook Martina.pdf"}


def factura_equipo(path, x):
    """A supplier's own Factura A (fictional brand), with each line at its VAT rate; QR only from 2021 (RG 4291)."""
    s = X.BU_SUP[x["sup"]]
    col = colors.HexColor(s["color"])
    c = canvas.Canvas(path, pagesize=A4, invariant=1)
    c.setTitle(f"Factura A {x['nro']}")
    c.setAuthor(D.safe(s["name"]))
    c.setCreator("Sistema de facturación")
    L, Rr = 14 * mm, W - 14 * mm

    def t(xx, yy, txt, size=8, bold=False, right=False, center=False, color=None):
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.setFillColor(color or colors.black)
        txt = D.safe(txt)
        (c.drawRightString if right else c.drawCentredString if center else c.drawString)(xx, yy, txt)
        c.setFillColor(colors.black)
    top = H - 14 * mm
    c.setStrokeColor(colors.black)
    c.setLineWidth(0.7)
    c.rect(L, top - 40 * mm, Rr - L, 40 * mm)
    c.line(W / 2, top - 40 * mm, W / 2, top - 14 * mm)
    c.setFillColor(colors.white)
    c.rect(W / 2 - 8 * mm, top - 14 * mm, 16 * mm, 14 * mm, fill=1, stroke=1)
    t(W / 2, top - 8.5 * mm, "A", 22, True, center=True)
    t(W / 2, top - 12.5 * mm, "Cód. 01", 6.5, True, center=True)
    c.setFillColor(col)
    c.rect(L + 4 * mm, top - 13 * mm, 8 * mm, 8 * mm, fill=1, stroke=0)
    t(L + 15 * mm, top - 9 * mm, s["name"].upper()[:38], 11, True, color=col)
    t(L + 4 * mm, top - 19 * mm, s["tag"], 7.5, color=colors.HexColor("#444444"))
    t(L + 4 * mm, top - 23 * mm, s["dom"], 7.5)
    t(L + 4 * mm, top - 27 * mm, f"Tel. {s['tel']}", 7.5)
    t(L + 4 * mm, top - 31 * mm, "IVA Responsable Inscripto", 7.5)
    x1 = W / 2 + 10 * mm
    t(x1, top - 8 * mm, "FACTURA", 15, True)
    t(x1, top - 15 * mm, f"N° {x['nro']}", 10, True)
    t(x1, top - 20.5 * mm, f"Fecha de emisión: {fmt_d(x['fecha'])}", 8.5)
    t(x1, top - 26 * mm, f"C.U.I.T.: {s['cuit']}", 7.5)
    t(x1, top - 30 * mm, f"Ingresos Brutos: {s['cuit'].replace('-', '')}", 7.5)
    t(x1, top - 34 * mm, f"Inicio de actividades: 01/0{1 + int(D.h(s['name'], n=2), 16) % 9}/2009", 7.5)
    y = top - 46 * mm
    c.setStrokeColor(colors.HexColor("#999999"))
    c.rect(L, y - 18 * mm, Rr - L, 20 * mm)
    dom_old = OLD_DOM
    t(L + 3 * mm, y - 3 * mm, "Señor/es:", 7.5, True, color=col)
    t(L + 20 * mm, y - 3 * mm, RAZON.upper(), 8.5, True)
    t(L + 3 * mm, y - 8 * mm, f"Domicilio: {dom_old if x['fecha'].year < 2024 else DOM}", 7.5)
    t(L + 3 * mm, y - 13 * mm, f"C.U.I.T.: {CUIT}    Condición frente al IVA: IVA Responsable Inscripto", 7.5)
    t(Rr - 3 * mm, y - 3 * mm, "Condición de venta: Transferencia 50 % anticipo / 50 % contra entrega", 7, right=True)
    t(Rr - 3 * mm, y - 8 * mm, f"Remito N° R-{x['nro'][-5:]}", 7.5, right=True)
    y -= 24 * mm
    cols = [("Cant.", 14), ("Descripción", 92), ("Alíc. IVA", 16), ("Precio unit.", 30), ("Importe", 0)]
    widths = [w_ * mm for _, w_ in cols]
    widths[-1] = (Rr - L) - sum(widths[:-1])
    c.setFillColor(colors.HexColor("#ECEFF1"))
    c.rect(L, y - 6 * mm, Rr - L, 6 * mm, fill=1, stroke=0)
    xx = L
    for (lab, _), w_ in zip(cols, widths):
        t(xx + (w_ - 1.5 * mm if lab != "Descripción" else 1.5 * mm), y - 4.2 * mm, lab, 7.5, True,
          right=lab != "Descripción")
        xx += w_
    y -= 10 * mm
    rate = x["alicuota"]
    for b in x["items"]:
        qty = b["cantidad"]
        unit = Q(b["valor_origen"] / qty)
        desc = b["descripcion"].replace(f" (x{qty})", "")
        vals = [str(qty), desc, f"{D.num(rate * 100, 1 if rate * 100 % 1 else 0)} %", D.num(unit), D.num(b["valor_origen"])]
        xx = L
        for j, (v, w_) in enumerate(zip(vals, widths)):
            t(xx + (1.5 * mm if j == 1 else w_ - 1.5 * mm), y, v, 7.5, right=j != 1)
            xx += w_
        y -= 5 * mm
        if b["serie"]:
            t(L + widths[0] + 1.5 * mm, y + 1 * mm, f"N° de serie: {b['serie']}" + (" y correlativos" if qty > 1 else ""),
              6.5, color=colors.HexColor("#555555"))
            y -= 3.5 * mm
    t(L + widths[0] + 1.5 * mm, y - 2 * mm, "Garantía oficial 12 meses. Entrega e instalación en domicilio del cliente.", 7,
      color=colors.HexColor("#555555"))
    ty = 82 * mm
    lab_iva = f"IVA {D.num(rate * 100, 1 if rate * 100 % 1 else 0)} %"
    for i, (k, v) in enumerate([("Importe neto gravado", x["neto"]), (lab_iva, x["iva"]), ("TOTAL", x["total"])]):
        big = k == "TOTAL"
        t(Rr - 42 * mm, ty - i * 6 * mm, k, 9 if big else 8, True, right=True)
        t(Rr - 3 * mm, ty - i * 6 * mm, f"$ {D.num(v)}", 9.5 if big else 8, big, right=True)
    tot = x["total"]
    cents = int(round((tot - int(tot)) * 100))
    t(L, ty, D.safe(f"Son pesos {letras(int(tot))} con {cents:02d}/100.")[:110], 7.2)
    c.line(L, 44 * mm, Rr, 44 * mm)
    if x["fecha"] >= Dt(2021, 3, 1):
        payload = {"ver": 1, "fecha": x["fecha"].isoformat(), "cuit": int(s["cuit"].replace("-", "")),
                   "ptoVta": int(x["nro"][:4]), "tipoCmp": 1, "nroCmp": int(x["nro"][5:]), "importe": float(tot),
                   "moneda": "PES", "ctz": 1, "tipoDocRec": 80, "nroDocRec": int(CUIT.replace("-", "")), "tipoCodAut": "E",
                   "codAut": int(x["cae"])}
        q_ = D.qr("https://qr.example.invalid/fe/qr/?p=" + base64.b64encode(json.dumps(payload, separators=(",", ":"))
                                                                          .encode()).decode(), 27 * mm)
        renderPDF.draw(q_, c, L, 14 * mm)
        xq = L + 32 * mm
    else:
        xq = L
    t(xq, 36 * mm, "Comprobante electrónico autorizado", 8, True)
    t(Rr, 36 * mm, f"CAE N°: {x['cae']}", 8.5, True, right=True)
    t(Rr, 31.5 * mm, f"Vencimiento CAE: {fmt_d(x['fecha'] + dt.timedelta(days=10))}", 8, right=True)
    c.setFont("Helvetica", 5.5)
    c.setFillColor(colors.HexColor("#9A9A9A"))
    c.drawString(L, 7 * mm, D.SYNTH_NOTE)
    c.showPage()
    c.save()
    return path


def build_bu_invoices(only=None):
    out = []
    import tempfile
    for k, x in enumerate(X.bu_invoices()):
        if only is not None and k not in only:
            continue
        path = os.path.join(BU_DIR, INV_NAMES[x["nro"]])
        if x["fecha"].year <= 2019 or x["nro"] in ("0003-00006611",):
            with tempfile.TemporaryDirectory() as td:
                p0 = factura_equipo(os.path.join(td, "x.pdf"), x)
                D.scan(p0, path, seed=f"bu-{x['nro']}", when=x["fecha"] + dt.timedelta(days=2))
        else:
            factura_equipo(path, x)
        out.append(reg(path, "Factura de compra de bien de uso", x["fecha"], f"{X.BU_SUP[x['sup']]['name']} FA {x['nro']}",
                       importe=str(x["total"])))
    return out


def run(samples=False):
    out = [build_sys(Dt(2025, 12, 31), Dt(2025, 1, 1), dt.datetime(2026, 4, 6, 10, 42)),
           build_sys(Dt(2026, 11, 30), Dt(2026, 1, 1), dt.datetime(2026, 12, 3, 11, 25))]
    out.append(build_eecc24())
    out.append(build_registro())
    out += build_bu_invoices(only={0, 4} if samples else None)
    return out
