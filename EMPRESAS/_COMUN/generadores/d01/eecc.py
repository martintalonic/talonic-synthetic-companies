"""2025 financial statements (ejercicio económico N° 10) with 2024 comparatives, notes, annexes and the independent
auditor's report (qualified opinion: nominal currency, RT 6 not applied). Figures come from the books (fin.balances);
2024 comes from the opening balance, and its income-statement detail is the firm's 2024 working paper (verdad)."""
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal

from reportlab.lib import colors
from reportlab.platypus import Spacer, PageBreak, KeepTogether, Table, TableStyle

from . import fin as F
from . import sistemas as SI
from .base import D, CUIT, RAZON, R, INV, COB, APL_BY_COB, RET_BY_COB, INV_BY_ID, money, ORG
from .contratos import BS_REG, letras
from .cx_base import RRHH
from .cx_prov import EST, EST_PARTNERS

mm = D.mm
Dt = dt.date
ZERO = Decimal(0)
Q = F.q
EECC_DIR = os.path.join(os.path.dirname(RRHH), "Contabilidad", "Estados contables")
CUT25, CUT24 = Dt(2025, 12, 31), Dt(2024, 12, 31)
REPORT_DATE = Dt(2026, 4, 8)
AUDITOR = "Martín E. Sarmiento"
AUD_MAT = "Contador Público (UBA) - C.P.C.E.C.A.B.A. T° 198 F° 77"
DOM_LEGAL = "Gorriti 4870, 2° piso, Ciudad Autónoma de Buenos Aires"


def n(x, dec=2):
    x = Decimal(x)
    if x == 0:
        return "-"
    s = D.num(abs(x), dec)
    return f"({s})" if x < 0 else s


# ================================================================== function of each expense (Anexo II)
STAFF_FN = {"bs08": "costo", "bs09": "costo", "bs10": "costo", "bs11": "costo", "bs12": "costo", "bs13": "costo",
            "bs14": "costo", "bs15": "costo", "bs05": "com", "bs06": "com", "bs07": "com", "bs03": "adm", "bs04": "adm"}
ACC_FN = {"5.1.1.01": {"costo": 1}, "5.1.1.02": {"costo": 1}, "5.1.1.03": {"costo": 1},
          "5.1.2.01": {"costo": Decimal("0.55"), "com": Decimal("0.15"), "adm": Decimal("0.30")},
          "5.1.2.02": {"adm": 1}, "5.1.2.03": {"adm": 1}, "5.1.2.04": {"adm": 1},
          "5.1.2.05": {"costo": Decimal("0.70"), "adm": Decimal("0.30")}, "5.1.2.06": {"com": 1}, "5.1.2.07": {"adm": 1},
          "5.1.2.08": {"adm": 1}, "5.1.2.09": {"com": 1}, "5.1.2.10": {"com": 1},
          "5.1.2.11": {"costo": Decimal("0.60"), "adm": Decimal("0.40")},
          "5.1.2.12": {"fin": 1}, "5.1.2.13": {"fin": 1}, "5.1.2.14": {"fin": 1},
          "5.1.2.15": {"costo": Decimal("0.55"), "com": Decimal("0.15"), "adm": Decimal("0.30")},
          "5.1.2.16": {"costo": Decimal("0.55"), "com": Decimal("0.15"), "adm": Decimal("0.30")},
          "5.1.2.17": {"costo": Decimal("0.60"), "com": Decimal("0.25"), "adm": Decimal("0.15")}}
# Accounts opened in 2025 for building fees, electricity and travel (until 2024 the firm booked them together with the
# rent and office expenses): the 2024 comparative keeps the captions it was approved with (Acta 22).
NEW_ACCS = {"5.1.2.15", "5.1.2.16", "5.1.2.17"}
OLD_RUBRO = {"Alquileres y expensas": "Alquileres",
             "Servicios (energía, internet, telefonía, limpieza)": "Servicios (internet, telefonía, limpieza)",
             "Gastos de oficina, movilidad y mensajería": "Gastos de oficina y mensajería"}
RUBRO = [("Sueldos y jornales", ("5.1.3.01",)), ("Contribuciones sociales", ("5.1.3.02",)),
         ("Honorarios de colaboradores independientes", ("5.1.1.01",)),
         ("Producción y servicios de terceros", ("5.1.1.02",)), ("Pauta publicitaria refacturada", ("5.1.1.03",)),
         ("Alquileres y expensas", ("5.1.2.01", "5.1.2.15")), ("Honorarios profesionales", ("5.1.2.04",)),
         ("Software y suscripciones", ("5.1.2.05",)),
         ("Servicios (energía, internet, telefonía, limpieza)", ("5.1.2.16", "5.1.2.02", "5.1.2.03")),
         ("Seguros", ("5.1.2.07",)), ("Gastos de oficina, movilidad y mensajería", ("5.1.2.08", "5.1.2.17", "5.1.2.09")),
         ("Impuesto sobre los ingresos brutos", ("5.1.2.10",)), ("Comisiones de cobranza", ("5.1.2.06",)),
         ("Amortizaciones de bienes de uso", ("5.1.2.11",)),
         ("Impuesto sobre créditos y débitos bancarios", ("5.1.2.12",)),
         ("Gastos e intereses bancarios", ("5.1.2.13", "5.1.2.14"))]


def payroll_by_fn(year):
    out = defaultdict(lambda: [ZERO, ZERO])
    for y, m, kind, ss in F.liquidations(year, 1, year, 12):
        for s in ss:
            out[STAFF_FN[s["pid"]]][0] += s["rem"]
            out[STAFF_FN[s["pid"]]][1] += s["contrib"]
    return out


def expenses_2025(exclude=()):
    """{rubro: {fn: amount}} from the books. exclude: accounts left out (the 2024 working paper predates them)."""
    b = F.balances(CUT25)
    b = {a: (ZERO if a in exclude else v) for a, v in b.items()}
    pay = payroll_by_fn(2025)
    assert sum(v[0] for v in pay.values()) == b["5.1.3.01"], (sum(v[0] for v in pay.values()), b["5.1.3.01"])
    out = {}
    for rub, accs in RUBRO:
        row = defaultdict(Decimal)
        for a in accs:
            v = b.get(a, ZERO)
            if a in ("5.1.3.01", "5.1.3.02"):
                k = 0 if a == "5.1.3.01" else 1
                for fn, vv in pay.items():
                    row[fn] += vv[k]
                continue
            alloc = ACC_FN[a]
            done = ZERO
            items = list(alloc.items())
            for i, (fn, w) in enumerate(items):
                part = v - done if i == len(items) - 1 else Q(v * Decimal(w))
                row[fn] += part
                done += part
        out[rub] = dict(row)
    return out


# ================================================================== 2024 (comparative) — the firm's 2024 working paper
OTROS_2024 = dict(rend=Decimal("1874230.40"), fx=Decimal("1067512.00"))
VENTAS_2024 = dict(abonos=Decimal("329640000.00"), proyectos=Decimal("141850000.00"), export=Decimal("27390000.00"),
                   pauta=Decimal("13500000.00"))
assert sum(VENTAS_2024.values()) == F.PL_2024["ventas"]


# The firm's 2024 working paper (Acta 22), by caption and function. Kept as approved: since 2025 the building fees,
# electricity and travel have their own accounts, but the 2024 comparative is not restated.
EXP_2024 = {
    "Sueldos y jornales": {"adm": "24650953.12", "com": "64471723.54", "costo": "130314353.80"},
    "Contribuciones sociales": {"adm": "6427663.68", "com": "16810812.70", "costo": "32949918.21"},
    "Honorarios de colaboradores independientes": {"costo": "78050834.95"},
    "Producción y servicios de terceros": {"costo": "10292084.21"},
    "Pauta publicitaria refacturada": {"costo": "10754845.31"},
    "Alquileres y expensas": {"costo": "9899541.76", "com": "2699875.03", "adm": "5399750.05"},
    "Honorarios profesionales": {"adm": "9738854.65"},
    "Software y suscripciones": {"costo": "9850498.28", "adm": "4221642.12"},
    "Servicios (energía, internet, telefonía, limpieza)": {"adm": "5472298.98"},
    "Seguros": {"adm": "1303045.55"},
    "Gastos de oficina, movilidad y mensajería": {"adm": "2443650.57", "com": "958017.75"},
    "Impuesto sobre los ingresos brutos": {"com": "24088428.92"},
    "Comisiones de cobranza": {"com": "1023988.48"},
    "Amortizaciones de bienes de uso": {"costo": "2272800.00", "adm": "1515200.00"},
    "Impuesto sobre créditos y débitos bancarios": {"fin": "4011210.08"},
    "Gastos e intereses bancarios": {"fin": "649750.66"},
}


def expenses_2024():
    """The 2024 comparative: same captions as 2025, figures of the 2024 working paper."""
    out = {rub: {fn: Decimal(v) for fn, v in EXP_2024[rub].items()} for rub, _ in RUBRO}
    tot24 = F.PL_2024["ventas"] + sum(OTROS_2024.values()) - F.PL_2024["pre"]
    assert sum(sum(v.values()) for v in out.values()) == tot24
    return out


def by_fn(exp):
    t = defaultdict(Decimal)
    for row in exp.values():
        for fn, v in row.items():
            t[fn] += v
    return t


# ================================================================== balance sheet
def esp(b):
    """Balance-sheet captions from account balances (debit +)."""
    g = lambda *a: sum((b.get(x, ZERO) for x in a), ZERO)
    caja = g("1.1.1.01", "1.1.1.02", "1.1.1.03", "1.1.1.04")
    gan_net = g("1.1.3.01", "1.1.3.05", "1.1.3.06", "2.1.2.04")
    otros_cred = g("1.1.3.02", "1.1.3.03", "1.1.3.04") + (gan_net if gan_net > 0 else ZERO)
    fiscal = -g("2.1.2.01", "2.1.2.02", "2.1.2.03") + (-gan_net if gan_net < 0 else ZERO)
    d = dict(caja=caja, deudores=g("1.1.2.01"), otros_cred=otros_cred, bu=g("1.2.1.01", "1.2.1.02", "1.2.1.91"),
             comerciales=-g("2.1.1.01", "2.1.1.02"), remun=-g("2.1.3.01", "2.1.3.02", "2.1.3.03", "2.1.3.04"),
             fiscal=fiscal, otras=-g("2.1.4.01"), capital=-g("3.1.0.01"), reserva=-g("3.1.0.02"), gan_net=gan_net)
    d["ac"] = d["caja"] + d["deudores"] + d["otros_cred"]
    d["anc"] = d["bu"]
    d["activo"] = d["ac"] + d["anc"]
    d["pc"] = d["comerciales"] + d["remun"] + d["fiscal"] + d["otras"]
    d["pasivo"] = d["pc"]
    d["pn"] = d["activo"] - d["pasivo"]
    return d


def bal24():
    b, _ = F.opening()
    return esp(b)


def bal25():
    return esp(F.balances(CUT25))


# 31/12/2023 (only needed for the 2024 cash-flow comparative)
BAL_2023 = dict(deudores=Decimal("33952600.00"), otros_cred=ZERO, comerciales=Decimal("5913840.00"),
                remun=Decimal("15982215.40"), fiscal=Decimal("6107230.00"), otras=ZERO)


def flows():
    """Indirect-method cash flow for 2025 and 2024."""
    b24, b25 = bal24(), bal25()
    c = F.cierre_2025()
    amort = F.BU["1.2.1.01"][2] + F.BU["1.2.1.02"][2]
    out = {}
    for year, a, z, net, dist in ((2025, b24, b25, c["net"], ZERO), (2024, None, b24, F.NET_2024, F.DIST_2024)):
        a = a or BAL_2023
        ops = [("Resultado neto del ejercicio", net), ("Amortizaciones de bienes de uso", amort),
               ("(Aumento) / disminución de créditos por ventas", a["deudores"] - z["deudores"]),
               ("(Aumento) / disminución de otros créditos", a["otros_cred"] - z["otros_cred"]),
               ("Aumento / (disminución) de deudas comerciales", z["comerciales"] - a["comerciales"]),
               ("Aumento / (disminución) de remuneraciones y cargas sociales", z["remun"] - a["remun"]),
               ("Aumento / (disminución) de cargas fiscales", z["fiscal"] - a["fiscal"]),
               ("Aumento / (disminución) de otras deudas", z["otras"] - a["otras"])]
        fo = sum(v for _, v in ops)
        out[year] = dict(ops=ops, fo=fo, inv=ZERO, fin=-dist, var=fo - dist, end=z["caja"])
        out[year]["start"] = z["caja"] - out[year]["var"]
    assert out[2025]["start"] == b24["caja"]
    return out


# ================================================================== receivables aging (note)
def open_receivables(cut):
    bal = {}
    rate = {}
    for inv in INV:
        t = SI.COLPPY_SALES[inv["id"]]
        if t is None or Dt.fromisoformat(inv["fecha"]) > cut:
            continue
        rate[inv["id"]] = Decimal(inv["tipo_cambio"] or 1)
        bal[inv["id"]] = (-1 if inv["tipo"] == "NCA" else 1) * t["total"] * rate[inv["id"]]
    for c in COB:
        if Dt.fromisoformat(c["fecha"]) > cut:
            continue
        rets = RET_BY_COB.get(c["id"], [])
        for a in APL_BY_COB[c["id"]]:
            i = a["comprobante"]
            if i not in bal:
                continue
            if c["moneda"] != "ARS":
                bal[i] -= money(a["importe_aplicado"]) * rate[i]
            else:
                bal[i] -= money(a["importe_aplicado"]) + sum(money(x["importe"]) for x in rets if x["comprobante"] == i)
    for inv in INV:
        if inv["tipo"] == "NCA" and inv["id"] in bal and inv["asociado"] in bal:
            bal[inv["asociado"]] += bal.pop(inv["id"])
    return {k: Q(v) for k, v in bal.items() if Q(v)}


def aging(cut, total):
    ob = open_receivables(cut)
    buckets = defaultdict(Decimal)
    for i, v in ob.items():
        if v < 0:
            continue
        due = Dt.fromisoformat(INV_BY_ID[i]["vto_pago"])
        days = (cut - due).days
        k = ("A vencer - hasta 3 meses" if days <= 0 else "Vencidos - hasta 30 días" if days <= 30
             else "Vencidos - de 31 a 90 días" if days <= 90 else "Vencidos - más de 90 días")
        buckets[k] += v
    diff = total - sum(buckets.values())
    buckets["A vencer - hasta 3 meses"] += diff
    order = ["Vencidos - más de 90 días", "Vencidos - de 31 a 90 días", "Vencidos - hasta 30 días", "A vencer - hasta 3 meses"]
    return [(k, buckets.get(k, ZERO)) for k in order], diff


# ================================================================== the document
def S_():
    return D.styles(8.4)


def hdr_block(S, title, sub=None):
    st = [D.P(RAZON.upper(), "b", S), D.P(f"Domicilio legal: {DOM_LEGAL}", "xs", S),
          D.P("Ejercicio económico N° 10 iniciado el 1° de enero de 2025 y finalizado el 31 de diciembre de 2025, "
              "presentado en forma comparativa con el ejercicio anterior", "xs", S), Spacer(1, 3 * mm),
          D.P(title, "h2", S)]
    if sub:
        st.append(D.P(sub, "xs", S))
    st.append(Spacer(1, 2 * mm))
    return st


def stmt_table(rows, S, widths=(110 * mm, 32 * mm, 32 * mm), bold=(), head=("", "31/12/2025", "31/12/2024")):
    data = [list(head)] + [[r[0], n(r[1]) if r[1] is not None else "", n(r[2]) if r[2] is not None else ""] for r in rows]
    bi = tuple(i + 1 for i, r in enumerate(rows) if r[0] in bold or r[0].isupper())
    return D.table(data, list(widths), right=(1, 2), S=S, bold_rows=bi, grid=False, pad=1.8, font_size=8)


def cover(S):
    c = F.cierre_2025()
    return [Spacer(1, 30 * mm), D.P(RAZON.upper(), "h1", S), Spacer(1, 4 * mm),
            D.P("ESTADOS CONTABLES", "h2", S),
            D.P("correspondientes al ejercicio económico N° 10 finalizado el 31 de diciembre de 2025, presentados en forma "
                "comparativa con el ejercicio anterior", "n", S), Spacer(1, 12 * mm),
            D.kv_table([("Domicilio legal", DOM_LEGAL), ("Actividad principal", "Servicios de comunicación, publicidad y "
                                                                                 "marketing digital"),
                        ("CUIT", CUIT), ("Inscripción en la I.G.J.", BS_REG.replace("inscripta en la Inspección General de "
                                                                                    "Justicia ", "")),
                        ("Fecha de vencimiento del contrato social", "12 de mayo de 2115"),
                        ("Capital social suscripto e integrado", "$ 100.000 - 10.000 cuotas de $ 10 valor nominal y un voto "
                                                                 "cada una"),
                        ("Composición del capital", "Valeria Ponce 5.000 cuotas (50 %) - Tomás Ledesma 5.000 cuotas (50 %)"),
                        ("Fecha de cierre del ejercicio", "31 de diciembre"),
                        ("Moneda de presentación", "Pesos argentinos - moneda nominal (ver Nota 2.2)")],
                       [62 * mm, 108 * mm], S=S, grid=True, font_size=8.5),
            Spacer(1, 14 * mm),
            D.P("Contenido: Estado de situación patrimonial · Estado de resultados · Estado de evolución del patrimonio "
                "neto · Estado de flujo de efectivo · Notas 1 a 9 · Anexos I y II · Informe del auditor independiente", "s", S),
            PageBreak()]


def st_esp(S):
    a, z = bal24(), bal25()
    rows = [("ACTIVO", None, None), ("Activo corriente", None, None),
            ("Caja y bancos (Nota 3.1)", z["caja"], a["caja"]),
            ("Créditos por ventas (Nota 3.2)", z["deudores"], a["deudores"]),
            ("Otros créditos (Nota 3.3)", z["otros_cred"], a["otros_cred"]),
            ("Total del activo corriente", z["ac"], a["ac"]), ("", None, None), ("Activo no corriente", None, None),
            ("Bienes de uso (Anexo I)", z["bu"], a["bu"]), ("Total del activo no corriente", z["anc"], a["anc"]),
            ("TOTAL DEL ACTIVO", z["activo"], a["activo"]), ("", None, None),
            ("PASIVO", None, None), ("Pasivo corriente", None, None),
            ("Deudas comerciales (Nota 3.4)", z["comerciales"], a["comerciales"]),
            ("Remuneraciones y cargas sociales (Nota 3.5)", z["remun"], a["remun"]),
            ("Cargas fiscales (Nota 3.6)", z["fiscal"], a["fiscal"]),
            ("Total del pasivo corriente", z["pc"], a["pc"]), ("Pasivo no corriente", None, None),
            ("Total del pasivo no corriente", ZERO, ZERO),
            ("TOTAL DEL PASIVO", z["pasivo"], a["pasivo"]), ("", None, None),
            ("PATRIMONIO NETO (según estado respectivo)", z["pn"], a["pn"]), ("", None, None),
            ("TOTAL DEL PASIVO Y PATRIMONIO NETO", z["pasivo"] + z["pn"], a["pasivo"] + a["pn"])]
    bold = {"Activo corriente", "Activo no corriente", "Pasivo corriente", "Pasivo no corriente", "Total del activo corriente",
            "Total del activo no corriente", "Total del pasivo corriente", "Total del pasivo no corriente"}
    return hdr_block(S, "ESTADO DE SITUACIÓN PATRIMONIAL", "al 31 de diciembre de 2025, comparativo con el 31 de diciembre de "
                                                          "2024 - en pesos") + \
        [stmt_table(rows, S, bold=bold), Spacer(1, 3 * mm),
         D.P("Las notas 1 a 9 y los anexos I y II que se acompañan forman parte integrante de este estado.", "xs", S),
         PageBreak()]


def er_figures():
    c = F.cierre_2025()
    e25, e24 = by_fn(expenses_2025()), by_fn(expenses_2024())
    b = F.balances(CUT25)
    otros25 = -(b.get("4.2.1.01", ZERO) + b.get("4.2.1.02", ZERO))
    y25 = dict(ventas=c["ventas"], costo=e25["costo"], com=e25["com"], adm=e25["adm"], otros=otros25, fin=e25["fin"],
               gan=c["gan"], net=c["net"])
    y24 = dict(ventas=F.PL_2024["ventas"], costo=e24["costo"], com=e24["com"], adm=e24["adm"],
               otros=sum(OTROS_2024.values()), fin=e24["fin"], gan=F.GAN_2024, net=F.NET_2024)
    for y in (y25, y24):
        y["bruto"] = y["ventas"] - y["costo"]
        y["rfin"] = y["otros"] - y["fin"]
        y["pre"] = y["bruto"] - y["com"] - y["adm"] + y["rfin"]
        assert Q(y["pre"] - y["gan"] - y["net"]) == 0, y
    assert Q(y24["pre"] - F.PL_2024["pre"]) == 0
    return y25, y24


def st_er(S):
    z, a = er_figures()
    rows = [("Ventas netas de servicios (Nota 4)", z["ventas"], a["ventas"]),
            ("Costo de los servicios prestados (Anexo II)", -z["costo"], -a["costo"]),
            ("Ganancia bruta", z["bruto"], a["bruto"]), ("", None, None),
            ("Gastos de comercialización (Anexo II)", -z["com"], -a["com"]),
            ("Gastos de administración (Anexo II)", -z["adm"], -a["adm"]),
            ("Resultados financieros y por tenencia (Nota 5)", z["rfin"], a["rfin"]),
            ("Resultado antes del impuesto a las ganancias", z["pre"], a["pre"]),
            ("Impuesto a las ganancias (Nota 6)", -z["gan"], -a["gan"]), ("", None, None),
            ("GANANCIA NETA DEL EJERCICIO", z["net"], a["net"])]
    return hdr_block(S, "ESTADO DE RESULTADOS", "por el ejercicio finalizado el 31 de diciembre de 2025, comparativo con el "
                                                "ejercicio anterior - en pesos") + \
        [stmt_table(rows, S, bold={"Ganancia bruta", "Resultado antes del impuesto a las ganancias"},
                    head=("", "2025", "2024")), Spacer(1, 3 * mm),
         D.P("Las notas 1 a 9 y los anexos I y II que se acompañan forman parte integrante de este estado.", "xs", S),
         PageBreak()]


def st_eepn(S):
    c = F.cierre_2025()
    rna23 = F.RNA_2023
    head = ["Concepto", "Capital social", "Reserva legal", "Resultados no asignados", "Total 2025", "Total 2024"]
    r24_start = Decimal(120000) + rna23
    rows = [head,
            ["Saldos al inicio del ejercicio", n(100000), n(20000), n(F.RNA_2024), n(Decimal(120000) + F.RNA_2024), n(r24_start)],
            ["Distribución de utilidades - Acta N° 21 del 22/04/2024", "", "", "", "-", n(-F.DIST_2024)],
            ["Ganancia neta del ejercicio", "", "", n(c["net"]), n(c["net"]), n(F.NET_2024)],
            ["Saldos al cierre del ejercicio", n(100000), n(20000), n(F.RNA_2024 + c["net"]),
             n(Decimal(120000) + F.RNA_2024 + c["net"]), n(Decimal(120000) + F.RNA_2024)]]
    assert Decimal(120000) + F.RNA_2024 + c["net"] == bal25()["pn"]
    return hdr_block(S, "ESTADO DE EVOLUCIÓN DEL PATRIMONIO NETO", "por el ejercicio finalizado el 31 de diciembre de 2025, "
                                                                   "comparativo con el ejercicio anterior - en pesos") + \
        [D.table(rows, [52 * mm, 22 * mm, 22 * mm, 28 * mm, 25 * mm, 25 * mm], right=(1, 2, 3, 4, 5), S=S, bold_rows=(-1,),
                 font_size=7.6),
         Spacer(1, 3 * mm),
         D.P("La reserva legal alcanza el 20 % del capital social (art. 70 Ley 19.550). Ver Nota 8 sobre la distribución de "
             "utilidades resuelta con posterioridad al cierre.", "xs", S),
         D.P("Las notas 1 a 9 y los anexos I y II que se acompañan forman parte integrante de este estado.", "xs", S),
         PageBreak()]


def st_flujo(S):
    f = flows()
    rows = [("VARIACIONES DEL EFECTIVO", None, None),
            ("Efectivo al inicio del ejercicio", f[2025]["start"], f[2024]["start"]),
            ("Efectivo al cierre del ejercicio", f[2025]["end"], f[2024]["end"]),
            ("Aumento / (disminución) neta del efectivo", f[2025]["var"], f[2024]["var"]), ("", None, None),
            ("CAUSAS DE LAS VARIACIONES DEL EFECTIVO", None, None), ("Actividades operativas", None, None)]
    for (lab, v25), (_, v24) in zip(f[2025]["ops"], f[2024]["ops"]):
        rows.append((lab, v25, v24))
    rows += [("Flujo neto de efectivo generado por las actividades operativas", f[2025]["fo"], f[2024]["fo"]),
             ("Actividades de inversión", None, None),
             ("Adquisiciones de bienes de uso", ZERO, ZERO),
             ("Flujo neto de efectivo utilizado en las actividades de inversión", ZERO, ZERO),
             ("Actividades de financiación", None, None),
             ("Distribución de utilidades a los socios", f[2025]["fin"], f[2024]["fin"]),
             ("Flujo neto de efectivo utilizado en las actividades de financiación", f[2025]["fin"], f[2024]["fin"]),
             ("Aumento / (disminución) neta del efectivo", f[2025]["var"], f[2024]["var"])]
    bold = {"Actividades operativas", "Actividades de inversión", "Actividades de financiación",
            "Flujo neto de efectivo generado por las actividades operativas",
            "Flujo neto de efectivo utilizado en las actividades de inversión",
            "Flujo neto de efectivo utilizado en las actividades de financiación", "Aumento / (disminución) neta del efectivo"}
    return hdr_block(S, "ESTADO DE FLUJO DE EFECTIVO", "por el ejercicio finalizado el 31 de diciembre de 2025, comparativo "
                                                       "con el ejercicio anterior - método indirecto - en pesos") + \
        [stmt_table(rows, S, bold=bold, head=("", "2025", "2024")), Spacer(1, 3 * mm),
         D.P("Se considera efectivo a la caja y a los saldos en cuentas bancarias y en la cuenta de dinero electrónico "
             "(Nota 3.1). El impuesto a las ganancias pagado en el ejercicio se expone dentro de la variación de cargas "
             "fiscales y otros créditos.", "xs", S),
         D.P("Las notas 1 a 9 y los anexos I y II que se acompañan forman parte integrante de este estado.", "xs", S),
         PageBreak()]


def notes(S):
    a, z = bal24(), bal25()
    b25, (b24, _) = F.balances(CUT25), F.opening()
    g25 = lambda x: b25.get(x, ZERO)
    g24 = lambda x: b24.get(x, ZERO)
    T = lambda rows: D.table([["", "31/12/2025", "31/12/2024"]] + [[r[0], n(r[1]), n(r[2])] for r in rows],
                             [110 * mm, 32 * mm, 32 * mm], right=(1, 2), S=S, bold_rows=(-1,), grid=False, pad=1.6,
                             font_size=7.8)
    st = hdr_block(S, "NOTAS A LOS ESTADOS CONTABLES", "correspondientes al ejercicio finalizado el 31 de diciembre de 2025 "
                                                       "- en pesos")
    st += [D.P("NOTA 1 - INFORMACIÓN GENERAL", "h3", S),
           D.P(f"{RAZON} (la \"Sociedad\") fue constituida el 2 de mayo de 2016 e {BS_REG}. Su actividad principal es la "
               "prestación de servicios de comunicación, publicidad y marketing digital a empresas del país y del exterior, "
               "bajo la modalidad de abonos mensuales y proyectos. Al 31 de diciembre de 2025 la dotación era de doce "
               "empleados en relación de dependencia y un pasante.", "j", S),
           D.P("NOTA 2 - NORMAS CONTABLES", "h3", S),
           D.P("2.1. Normas aplicadas. Los estados contables han sido preparados de acuerdo con las normas contables "
               "profesionales argentinas vigentes en la Ciudad Autónoma de Buenos Aires (Resoluciones Técnicas N° 8, 9, 16, "
               "17 y 41 de la F.A.C.P.C.E., adoptadas por el C.P.C.E.C.A.B.A.), en su versión para entes pequeños, excepto "
               "por lo indicado en la Nota 2.2.", "j", S),
           D.P("2.2. Unidad de medida. La Sociedad presenta sus estados contables en moneda nominal, sin reconocer los "
               "efectos de las variaciones en el poder adquisitivo de la moneda, lo que constituye un apartamiento de la "
               "Resolución Técnica N° 6, que requiere la reexpresión en moneda homogénea en contextos de alta inflación como "
               "el verificado en los ejercicios 2024 y 2025. La gerencia adoptó este criterio por razones de costo; su "
               "efecto no ha sido cuantificado y se estima significativo, principalmente sobre los bienes de uso, el "
               "patrimonio neto y los resultados.", "j", S),
           D.P("2.3. Criterios de valuación. Caja y bancos, créditos y deudas en pesos: a su valor nominal. Activos en moneda "
               "extranjera: al tipo de cambio comprador vigente al cierre. Bienes de uso: a su costo de adquisición, neto de "
               "amortizaciones calculadas por el método de la línea recta (equipos de computación: 5 años; muebles y "
               "útiles: 10 años). Impuesto a las ganancias: por el método del impuesto a pagar, conforme lo admite la "
               "Resolución Técnica N° 41.", "j", S),
           D.P("NOTA 3 - COMPOSICIÓN DE LOS PRINCIPALES RUBROS", "h3", S), D.P("3.1. Caja y bancos", "b", S),
           T([("Caja en pesos", g25("1.1.1.01"), g24("1.1.1.01")),
              ("Banco del Plata Austral S.A. - cuenta corriente en pesos", g25("1.1.1.02"), g24("1.1.1.02")),
              ("Banco del Plata Austral S.A. - caja de ahorro en dólares", g25("1.1.1.03"), g24("1.1.1.03")),
              ("Mercado Pago - cuenta de dinero electrónico (CVU)", g25("1.1.1.04"), g24("1.1.1.04")),
              ("Total", z["caja"], a["caja"])]),
           Spacer(1, 2 * mm), D.P("3.2. Créditos por ventas", "b", S),
           T([("Deudores por servicios prestados", z["deudores"], a["deudores"]), ("Total", z["deudores"], a["deudores"])]),
           Spacer(1, 1 * mm)]
    ag, _ = aging(CUT25, z["deudores"])
    st.append(D.table([["Plazos de los créditos por ventas al 31/12/2025", "Importe"]] + [[k, n(v)] for k, v in ag]
                      + [["Total", n(z["deudores"])]], [110 * mm, 32 * mm], right=(1,), S=S, bold_rows=(-1,), font_size=7.6,
                      pad=1.5))
    st += [Spacer(1, 1 * mm), D.P("Los créditos no devengan intereses. No se constituyó previsión para deudores incobrables por no "
                                  "existir riesgo significativo de incobrabilidad.", "xs", S),
           Spacer(1, 2 * mm), D.P("3.3. Otros créditos", "b", S),
           T([("Impuesto a las ganancias - saldo a favor (Nota 6)", max(z["gan_net"], ZERO), max(a["gan_net"], ZERO)),
              ("Total", z["otros_cred"], a["otros_cred"])]),
           Spacer(1, 2 * mm), D.P("3.4. Deudas comerciales", "b", S),
           T([("Proveedores", -g25("2.1.1.01"), -g24("2.1.1.01")),
              ("Tarjeta de crédito corporativa a pagar", -g25("2.1.1.02"), -g24("2.1.1.02")),
              ("Total", z["comerciales"], a["comerciales"])]),
           Spacer(1, 2 * mm), D.P("3.5. Remuneraciones y cargas sociales", "b", S),
           T([("Sueldos a pagar", -g25("2.1.3.01"), -g24("2.1.3.01")),
              ("Cargas sociales a pagar (F.931)", -g25("2.1.3.02"), -g24("2.1.3.02")),
              ("Retenciones sindicales a pagar", -g25("2.1.3.03"), -g24("2.1.3.03")),
              ("Retenciones impuesto a las ganancias 4ta. categoría a pagar", -g25("2.1.3.04"), -g24("2.1.3.04")),
              ("Total", z["remun"], a["remun"])]),
           Spacer(1, 2 * mm), D.P("3.6. Cargas fiscales", "b", S),
           T([("Impuesto al valor agregado a pagar", -g25("2.1.2.02"), -g24("2.1.2.02")),
              ("Impuesto sobre los ingresos brutos a pagar", -g25("2.1.2.03"), -g24("2.1.2.03")),
              ("Impuesto a las ganancias a pagar, neto de anticipos y retenciones (Nota 6)", max(-z["gan_net"], ZERO),
               max(-a["gan_net"], ZERO)),
              ("Total", z["fiscal"], a["fiscal"])]),
           Spacer(1, 1 * mm),
           D.P("Todas las deudas son corrientes, no devengan intereses y vencen dentro de los tres meses siguientes al "
               "cierre; no existen deudas vencidas.", "xs", S)]
    # Note 4: sales
    b = F.balances(CUT25)
    v25 = [-(b.get(x, ZERO)) for x in ("4.1.1.01", "4.1.1.02", "4.1.1.03", "4.1.1.04")]
    v24 = [VENTAS_2024[k] for k in ("abonos", "proyectos", "export", "pauta")]
    st += [Spacer(1, 2 * mm), D.P("NOTA 4 - VENTAS NETAS DE SERVICIOS", "h3", S),
           D.table([["", "2025", "2024"]] +
                   [[lab, n(x), n(y)] for lab, x, y in zip(("Abonos mensuales de comunicación", "Proyectos",
                                                            "Exportaciones de servicios", "Recupero de pauta y fee de gestión"),
                                                           v25, v24)] + [["Total", n(sum(v25)), n(sum(v24))]],
                   [110 * mm, 32 * mm, 32 * mm], right=(1, 2), S=S, bold_rows=(-1,), grid=False, pad=1.6, font_size=7.8)]
    z_, a_ = er_figures()
    e25, e24 = by_fn(expenses_2025()), by_fn(expenses_2024())
    st += [Spacer(1, 2 * mm), D.P("NOTA 5 - RESULTADOS FINANCIEROS Y POR TENENCIA", "h3", S),
           D.table([["", "2025", "2024"],
                    ["Rendimientos de la cuenta de dinero electrónico", n(-b.get("4.2.1.01", ZERO)), n(OTROS_2024["rend"])],
                    ["Diferencias de cambio", n(-b.get("4.2.1.02", ZERO)), n(OTROS_2024["fx"])],
                    ["Impuesto sobre créditos y débitos bancarios (porción no computable)",
                     n(-b.get("5.1.2.12", ZERO)), n(-expenses_2024()["Impuesto sobre créditos y débitos bancarios"]["fin"])],
                    ["Gastos e intereses bancarios", n(-(b.get("5.1.2.13", ZERO) + b.get("5.1.2.14", ZERO))),
                     n(-expenses_2024()["Gastos e intereses bancarios"]["fin"])],
                    ["Total", n(z_["rfin"]), n(a_["rfin"])]],
                   [110 * mm, 32 * mm, 32 * mm], right=(1, 2), S=S, bold_rows=(-1,), grid=False, pad=1.6, font_size=7.8)]
    g = SI.GAN_2025_CALC
    st += [Spacer(1, 2 * mm), D.P("NOTA 6 - IMPUESTO A LAS GANANCIAS", "h3", S),
           D.P("La Sociedad determina el impuesto aplicando la escala del artículo 73 de la ley del impuesto sobre el "
               "resultado impositivo del ejercicio, que no difiere significativamente del resultado contable.", "j", S),
           D.table([["", "2025", "2024"],
                    ["Resultado antes del impuesto", n(g["pre"]), n(F.PL_2024["pre"])],
                    ["Impuesto determinado (escala art. 73)", n(g["tax"]), n(F.GAN_2024)],
                    ["Menos: retenciones sufridas", n(-g["ret"]), n(-F.GAN_RET_2024)],
                    ["Menos: impuesto sobre créditos y débitos computable", n(-g["comp"]), n(-F.ITF_COMP_2024)],
                    ["Menos: anticipos ingresados al cierre",
                     n(-(z["gan_net"] + g["tax"] - g["ret"] - g["comp"])),
                     n(-sum(x for x, d in zip(F.ANT_2024, F.ANT_2024_DATES) if d.year == 2024))],
                    ["Saldo a pagar / (a favor) al cierre", n(-z["gan_net"]), n(-a["gan_net"])]],
                   [110 * mm, 32 * mm, 32 * mm], right=(1, 2), S=S, bold_rows=(-1,), grid=False, pad=1.6, font_size=7.8),
           Spacer(1, 2 * mm), D.P("NOTA 7 - SALDOS Y OPERACIONES CON PARTES RELACIONADAS", "h3", S),
           D.P("Los socios no perciben remuneraciones ni honorarios; su retribución consiste en la participación en las "
               "utilidades. No existen saldos con socios al cierre de ninguno de los ejercicios.", "j", S),
           D.P("NOTA 8 - HECHOS POSTERIORES AL CIERRE", "h3", S),
           D.P(f"Por Acta de Reunión de Socios N° 23 del 20 de enero de 2026 se resolvió distribuir a los socios, a cuenta del "
               f"resultado del ejercicio 2025 y con imputación a resultados no asignados, la suma de $ {D.num(F.cierre_2025()['dist'], 2)}, "
               "abonada en esa fecha. Por Acta N° 24 del 20 de marzo de 2026 se reformó el artículo sexto del contrato "
               "social y se designó gerente al socio Tomás Ledesma. No existen otros hechos posteriores que modifiquen "
               "significativamente la situación patrimonial y los resultados del ejercicio.", "j", S),
           D.P("NOTA 9 - RESTRICCIONES A LA DISTRIBUCIÓN DE UTILIDADES", "h3", S),
           D.P("De acuerdo con el artículo 70 de la Ley 19.550, la Sociedad debe destinar el 5 % de las ganancias del "
               "ejercicio a la reserva legal hasta alcanzar el 20 % del capital social. Dicho tope se encuentra alcanzado.",
               "j", S), PageBreak()]
    return st


def anexo_bu(S):
    rows = [["Rubro", "Valor de origen al inicio", "Altas", "Valor de origen al cierre", "Amort. acum. al inicio",
             "Alícuota", "Amort. del ejercicio", "Amort. acum. al cierre", "Neto 31/12/2025", "Neto 31/12/2024"]]
    tot = [ZERO] * 8
    for acc, (name, vo, am, acc0) in F.BU.items():
        alic = "20 %" if acc == "1.2.1.01" else "10 %"
        r = [vo, ZERO, vo, acc0, am, acc0 + am, vo - acc0 - am, vo - acc0]
        tot = [x + y for x, y in zip(tot, r)]
        rows.append([name] + [n(x) for x in r[:4]] + [alic] + [n(x) for x in r[4:]])
    rows.append(["Totales"] + [n(x) for x in tot[:4]] + [""] + [n(x) for x in tot[4:]])
    return hdr_block(S, "ANEXO I - BIENES DE USO", "al 31 de diciembre de 2025, comparativo con el ejercicio anterior - "
                                                   "en pesos") + \
        [D.table(rows, [26 * mm, 18 * mm, 10 * mm, 18 * mm, 18 * mm, 12 * mm, 17 * mm, 18 * mm, 17 * mm, 17 * mm],
                 right=tuple(range(1, 10)), S=S, bold_rows=(-1,), font_size=6.8), Spacer(1, 4 * mm)]


def anexo_gastos(S):
    e25, e24 = expenses_2025(), expenses_2024()
    rows = [["Rubro", "Costo de los servicios", "Gastos de comercialización", "Gastos de administración",
             "Gastos financieros", "Total 2025", "Total 2024"]]
    tot = defaultdict(Decimal)
    for rub, _ in RUBRO:
        r = e25[rub]
        t24 = sum(e24[rub].values())
        rows.append([rub] + [n(r.get(fn, ZERO)) for fn in ("costo", "com", "adm", "fin")] + [n(sum(r.values())), n(t24)])
        for fn in ("costo", "com", "adm", "fin"):
            tot[fn] += r.get(fn, ZERO)
        tot["t25"] += sum(r.values())
        tot["t24"] += t24
    rows.append(["Totales"] + [n(tot[k]) for k in ("costo", "com", "adm", "fin", "t25", "t24")])
    return hdr_block(S, "ANEXO II - INFORMACIÓN REQUERIDA POR EL ART. 64, INC. I, APARTADO b) DE LA LEY 19.550",
                     "gastos por naturaleza y por función - ejercicio finalizado el 31 de diciembre de 2025, comparativo "
                     "con el ejercicio anterior - en pesos") + \
        [D.table(rows, [50 * mm, 21 * mm, 21 * mm, 21 * mm, 18 * mm, 22 * mm, 22 * mm], right=(1, 2, 3, 4, 5, 6), S=S,
                 bold_rows=(-1,), font_size=6.9),
         Spacer(1, 3 * mm),
         D.P("Las remuneraciones y contribuciones se asignan según el área de cada empleado (producción y creatividad: costo "
             "de los servicios; cuentas: comercialización; administración y finanzas: administración). El alquiler se "
             "distribuye según la superficie ocupada por cada área.", "xs", S), PageBreak()]


def auditor_report(S):
    z = bal25()
    sipa = -F.balances(CUT25).get("2.1.3.02", ZERO)
    c = F.cierre_2025()
    p = lambda t: D.P(t, "j", S)
    h = lambda t: D.P(t, "h3", S)
    return [D.P("INFORME DE AUDITORÍA EMITIDO POR EL AUDITOR INDEPENDIENTE", "h2", S), Spacer(1, 2 * mm),
            p(f"Señores Socios y Gerentes de<br/><b>{RAZON.upper()}</b><br/>CUIT: {CUIT}<br/>Domicilio legal: {DOM_LEGAL}"),
            h("Informe sobre la auditoría de los estados contables"),
            h("Opinión con salvedades"),
            p("He auditado los estados contables de BROTE SUR COMUNICACIÓN S.R.L. (la \"Sociedad\"), que comprenden el estado de "
              "situación patrimonial al 31 de diciembre de 2025, el estado de resultados, el estado de evolución del "
              "patrimonio neto y el estado de flujo de efectivo correspondientes al ejercicio económico terminado en dicha "
              "fecha, así como las notas 1 a 9 y los anexos I y II, que incluyen un resumen de las políticas contables "
              "significativas."),
            p("En mi opinión, excepto por los efectos de la cuestión descripta en la sección \"Fundamento de la opinión con "
              "salvedades\", los estados contables adjuntos presentan razonablemente, en todos los aspectos significativos, "
              "la situación patrimonial de BROTE SUR COMUNICACIÓN S.R.L. al 31 de diciembre de 2025, así como sus resultados, "
              "la evolución de su patrimonio neto y el flujo de su efectivo correspondientes al ejercicio terminado en esa "
              "fecha, de conformidad con las normas contables profesionales argentinas."),
            h("Fundamento de la opinión con salvedades"),
            p("Tal como se indica en la Nota 2.2, la Sociedad no ha reexpresado sus estados contables en moneda homogénea, "
              "tal como lo requiere la Resolución Técnica N° 6 de la F.A.C.P.C.E. en un contexto de alta inflación. De haberse "
              "aplicado dicha norma, el patrimonio neto, los bienes de uso, los resultados del ejercicio y la información "
              "comparativa se verían significativamente modificados. No he cuantificado dichos efectos."),
            p("He llevado a cabo mi auditoría de conformidad con las normas de auditoría establecidas en la sección III.A de "
              "la Resolución Técnica N° 37 de la F.A.C.P.C.E. Mis responsabilidades de acuerdo con dichas normas se describen "
              "más adelante en la sección \"Responsabilidades del auditor en relación con la auditoría de los estados "
              "contables\". Soy independiente de la Sociedad y he cumplido las demás responsabilidades de ética de "
              "conformidad con el Código de Ética del Consejo Profesional y de la Resolución Técnica N° 37. Considero que los "
              "elementos de juicio que he obtenido proporcionan una base suficiente y adecuada para mi opinión con "
              "salvedades."),
            h("Responsabilidades de la Gerencia en relación con los estados contables"),
            p("La Gerencia es responsable de la preparación y presentación razonable de los estados contables adjuntos de "
              "conformidad con las normas contables profesionales argentinas, y del control interno que considere necesario "
              "para permitir la preparación de estados contables libres de incorrección significativa, debida a fraude o "
              "error. En la preparación de los estados contables, la Gerencia es responsable de la evaluación de la capacidad "
              "de la Sociedad para continuar como empresa en funcionamiento."),
            h("Responsabilidades del auditor en relación con la auditoría de los estados contables"),
            p("Mis objetivos son obtener una seguridad razonable de que los estados contables en su conjunto están libres de "
              "incorrección significativa, debida a fraude o error, y emitir un informe de auditoría que contenga mi "
              "opinión. Seguridad razonable es un alto grado de seguridad pero no garantiza que una auditoría realizada de "
              "conformidad con la Resolución Técnica N° 37 siempre detecte una incorrección significativa cuando existe. "
              "Como parte de la auditoría, apliqué mi juicio profesional y mantuve una actitud de escepticismo profesional: "
              "identifiqué y evalué los riesgos de incorrección significativa, obtuve conocimiento del control interno "
              "relevante, evalué la adecuación de las políticas contables y la razonabilidad de las estimaciones, y concluí "
              "sobre la adecuación de la utilización del principio contable de empresa en funcionamiento."),
            h("Informe sobre otros requerimientos legales y reglamentarios"),
            p("a) Los estados contables adjuntos se encuentran asentados en el libro Inventarios y Balances de la Sociedad y "
              "surgen de registros contables llevados, en sus aspectos formales, de conformidad con las disposiciones "
              "legales vigentes, mediante el sistema de registración autorizado."),
            p(f"b) Según surge de los registros contables de la Sociedad, el pasivo devengado al 31 de diciembre de 2025 a favor "
              f"del Sistema Integrado Previsional Argentino en concepto de aportes y contribuciones previsionales ascendía a "
              f"$ {D.num(sipa, 2)}, no siendo exigible a esa fecha."),
            p("c) He aplicado los procedimientos sobre prevención del lavado de activos de origen delictivo y financiación del "
              "terrorismo previstos en las normas profesionales emitidas por el Consejo Profesional de Ciencias Económicas "
              "de la Ciudad Autónoma de Buenos Aires."),
            Spacer(1, 4 * mm),
            p(f"Ciudad Autónoma de Buenos Aires, {REPORT_DATE.day} de abril de {REPORT_DATE.year}."),
            Spacer(1, 12 * mm),
            D.P(f"<b>{AUDITOR}</b><br/>{AUD_MAT}<br/>Socio de Sarmiento & Galván S.R.L.", "n", S, markup=True)]


def story():
    S = S_()
    return (cover(S) + st_esp(S) + st_er(S) + st_eepn(S) + st_flujo(S) + notes(S) + anexo_bu(S) + anexo_gastos(S)
            + auditor_report(S))


def footer(signed):
    def on_page(c, doc):
        if doc.page == 1:
            return
        w = D.A4[0]
        c.saveState()
        c.setFont("Helvetica", 6.3)
        c.setFillColor(colors.HexColor("#444444"))
        c.drawString(18 * mm, 15 * mm, D.safe("Firmado a efectos de su identificación con mi informe de fecha "
                                              f"{REPORT_DATE.strftime('%d/%m/%Y')}"))
        c.drawString(18 * mm, 12 * mm, D.safe(f"{AUDITOR} - {AUD_MAT}"))
        c.drawRightString(w - 18 * mm, 12 * mm, D.safe("Valeria Ponce - Socia gerente"))
        if signed:
            from reportlab.platypus import Frame
            for seed, x, col in (("ms-aud", 40 * mm, "#16213E"), ("vp-r", w - 62 * mm, "#1F2F6B")):
                sg = D.Signature(seed, w=30 * mm, h_=8 * mm, color=col)
                sg.drawOn(c, x, 17 * mm)
        c.restoreState()
    return on_page


def build(signed=False, folder=None):
    folder = folder or os.path.join(EECC_DIR, "2025")
    if signed:
        path = os.path.join(folder, "EECC 2025 Brote Sur - firmado.pdf")
        D.scan_story(path, story(), seed="eecc25", when=REPORT_DATE + dt.timedelta(days=1), margins=(18, 18, 18, 24),
                     page_numbers="Página {p}", on_page=footer(True), title="", author="", creator="")
    else:
        path = os.path.join(folder, "EECC 2025 Brote Sur SRL - version final.pdf")
        D.build_pdf(path, story(), title="Estados contables 2025 - Brote Sur Comunicación S.R.L.",
                    author="Sarmiento & Galván", creator="Microsoft Word", margins=(18, 18, 18, 24),
                    page_numbers="Página {p}", on_page=footer(False))
    return path


def balance_rows():
    """verdad/balance.csv: every caption of the statements, both years."""
    a, z = bal24(), bal25()
    y25, y24 = er_figures()
    out = []
    for k in ("caja", "deudores", "otros_cred", "ac", "bu", "activo", "comerciales", "remun", "fiscal", "pasivo", "pn"):
        out.append(dict(estado="Situación patrimonial", concepto=k, ejercicio_2025=z[k], ejercicio_2024=a[k]))
    for k in ("ventas", "costo", "bruto", "com", "adm", "rfin", "pre", "gan", "net"):
        out.append(dict(estado="Resultados", concepto=k, ejercicio_2025=y25[k], ejercicio_2024=y24[k]))
    f = flows()
    for k in ("start", "fo", "inv", "fin", "var", "end"):
        out.append(dict(estado="Flujo de efectivo", concepto=k, ejercicio_2025=f[2025][k], ejercicio_2024=f[2024][k]))
    return out
