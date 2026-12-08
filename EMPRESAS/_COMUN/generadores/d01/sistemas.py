"""Colppy exports, Mercado Pago statements and the Google Sheets (Planillas) exports."""
import datetime as dt
import os
from collections import defaultdict, OrderedDict
from decimal import Decimal, ROUND_HALF_UP

from comun import months, month_end
from .base import (D, COLPPY, MPAGO, DRIVE, CTRL, V, CLI, SUP, ORG, INV, INV_BY_ID, INVL, REC, COB, COB_BY_ID, APL_BY_COB,
                   APL_BY_INV, RET, RET_BY_COB, PAG, MP, TAR, PROY, PAUTA, ABON, CONT, IPC, HORAS, CLI_DOM, SUP_DOM,
                   COND_IVA, R, dd, money, fmt_d, MESES, fx, END, CUIT, RAZON, PEOPLE)

Q2 = Decimal("0.01")
ZERO = Decimal(0)


def q(x):
    return Decimal(x).quantize(Q2, ROUND_HALF_UP)


# ================================================================== Colppy: what Carolina actually typed
# Re-typing errors (trap): decided here, written to _CONTROL/verdad/colppy_diferencias.csv
def _pick(pool, key, k):
    rr = R("colppy-errors", key)
    pool = sorted(pool, key=lambda x: x["id"])
    return rr.sample(pool, k)


_ok_sales = [i for i in INV if i["estado"] == "cobrada" and i["tipo"] == "FA" and i["origen"] in ("abono", "proyecto")
             and i["client"] not in ("R5",) and i["fecha"] >= "2025-02-01"]
_amount_err = _pick(_ok_sales, "sales-amount", 3)
_missing_sales = [INV_BY_ID[x] for x in ("FE 00004-00000022", "FB 00003-00000234")]
_ok_rec = [r for r in REC if r["tipo"] == "FC" and r["fecha"] >= "2025-03-01"]
_rec_amount_err = _pick(_ok_rec, "rec-amount", 1)
_missing_rec = _pick([r for r in _ok_rec if r not in _rec_amount_err], "rec-missing", 2)


def _transpose(x):
    """Typing error: swap two adjacent significant digits (6748000 -> 6478000)."""
    s = str(int(x))
    i = 1 if len(s) > 2 and s[1] != s[2] else 2
    s = s[:i] + s[i + 1] + s[i] + s[i + 2:]
    return Decimal(s)


COLPPY_SALES = {}  # id -> dict(neto, iva, total) as typed, or None if never typed
COLPPY_ERRORS = []
for _i in INV:
    COLPPY_SALES[_i["id"]] = {"neto": money(_i["neto"]), "iva": money(_i["iva"]), "total": money(_i["total"])}
for n, _i in enumerate(_amount_err):
    neto = money(_i["neto"])
    if n == 0:
        bad_neto = _transpose(neto)
        note = "dígitos invertidos al tipear el neto"
    elif n == 1:
        bad_neto = money(_i["total"])
        note = "se tipeó el total como si fuera el neto"
    else:
        bad_neto = neto - Decimal(100000)
        note = "neto tipeado con $ 100.000 de menos"
    bad = {"neto": bad_neto, "iva": q(bad_neto * Decimal("0.21")), "total": q(bad_neto * Decimal("1.21"))}
    COLPPY_SALES[_i["id"]] = bad
    COLPPY_ERRORS.append({"sistema": "Colppy - Ventas", "comprobante": _i["id"], "cliente": _i["client"],
                          "error": "importe distinto", "total_arca": money(_i["total"]), "total_colppy": bad["total"],
                          "nota": note})
for _i in _missing_sales:
    COLPPY_SALES[_i["id"]] = None
    COLPPY_ERRORS.append({"sistema": "Colppy - Ventas", "comprobante": _i["id"], "cliente": _i["client"],
                          "error": "no cargada", "total_arca": money(_i["total"]), "total_colppy": "",
                          "nota": "la factura existe en ARCA pero nunca se cargó en Colppy; el cobro quedó como anticipo"})
COLPPY_PURCH = {r["id"]: {"neto": money(r["neto"]), "iva": money(r["iva"]), "total": money(r["total"])} for r in REC}
for r in _rec_amount_err:
    bad_t = _transpose(money(r["total"]))
    COLPPY_PURCH[r["id"]] = {"neto": bad_t, "iva": ZERO, "total": bad_t}
    COLPPY_ERRORS.append({"sistema": "Colppy - Compras", "comprobante": r["id"], "cliente": r["proveedor"],
                          "error": "importe distinto", "total_arca": money(r["total"]), "total_colppy": bad_t,
                          "nota": "dígitos invertidos al tipear la factura C"})
for r in _missing_rec:
    COLPPY_PURCH[r["id"]] = None
    COLPPY_ERRORS.append({"sistema": "Colppy - Compras", "comprobante": r["id"], "cliente": r["proveedor"],
                          "error": "no cargada", "total_arca": money(r["total"]), "total_colppy": "",
                          "nota": "factura C recibida por mail y pagada, pero nunca cargada en Colppy"})

TIPO_COLPPY = {"FA": "Factura A", "FB": "Factura B", "FE": "Factura E", "NCA": "Nota de Crédito A", "FC": "Factura C"}
from . import fin as F  # noqa: E402
# Colppy numbers receipts and payment orders continuously; 2025 starts after the last 2024 document
RECIBO = {c["id"]: f"RC-{i:05d}" for i, c in enumerate(sorted(COB + F.OPEN_AR, key=lambda x: (x["fecha"], x["id"])),
                                                          start=1418)}
ORDEN = {p["id"]: f"OP-{i:05d}" for i, p in enumerate(sorted(PAG + F.OPEN_AP, key=lambda x: (x["fecha"], x["id"])),
                                                         start=2391)}

ACC = OrderedDict([
    ("1.1.1.01", "Caja"), ("1.1.1.02", "Banco del Plata Austral cta. cte. $"), ("1.1.1.03", "Banco del Plata Austral caja de ahorro US$"),
    ("1.1.1.04", "Mercado Pago"), ("1.1.2.01", "Deudores por ventas"), ("1.1.3.01", "Retenciones de Ganancias sufridas"),
    ("1.1.3.02", "Retenciones de IIBB sufridas"), ("1.1.3.03", "Retenciones de IVA sufridas"), ("1.1.3.04", "IVA Crédito Fiscal"),
    ("1.1.3.05", "Anticipos Impuesto a las Ganancias"), ("1.1.3.06", "Impuesto Ley 25.413 computable"),
    ("1.2.1.01", "Equipos de computación"), ("1.2.1.02", "Muebles y útiles"), ("1.2.1.91", "Amortización acumulada bienes de uso"),
    ("2.1.1.01", "Proveedores"), ("2.1.1.02", "Tarjeta de crédito a pagar"), ("2.1.2.01", "IVA Débito Fiscal"),
    ("2.1.2.02", "IVA a pagar"), ("2.1.2.03", "IIBB a pagar"), ("2.1.2.04", "Impuesto a las Ganancias a pagar"),
    ("2.1.3.01", "Sueldos a pagar"),
    ("2.1.3.02", "Cargas sociales a pagar"), ("2.1.3.03", "Retenciones sindicales a pagar"),
    ("2.1.3.04", "Retenciones Ganancias 4ta. categoría a pagar"), ("2.1.4.01", "Anticipos de clientes"),
    ("3.1.0.01", "Capital social"), ("3.1.0.02", "Reserva legal"), ("3.1.1.01", "Resultados no asignados"),
    ("4.1.1.01", "Ventas - abonos"), ("4.1.1.02", "Ventas - proyectos"), ("4.1.1.03", "Ventas - exportación de servicios"),
    ("4.1.1.04", "Recupero de pauta y fee de gestión"), ("4.2.1.01", "Rendimientos Mercado Pago"), ("4.2.1.02", "Diferencias de cambio"),
    ("5.1.1.01", "Honorarios freelancers"), ("5.1.1.02", "Producción y servicios de terceros"), ("5.1.1.03", "Pauta publicitaria a refacturar"),
    ("5.1.2.01", "Alquiler oficina"), ("5.1.2.02", "Internet y telefonía"), ("5.1.2.03", "Limpieza"), ("5.1.2.04", "Honorarios profesionales"),
    ("5.1.2.05", "Software y suscripciones"), ("5.1.2.06", "Comisiones Mercado Pago"), ("5.1.2.07", "Seguros"),
    ("5.1.2.08", "Gastos de oficina"), ("5.1.2.09", "Mensajería"), ("5.1.2.10", "Ingresos Brutos"),
    ("5.1.2.11", "Amortizaciones bienes de uso"), ("5.1.2.12", "Impuesto Ley 25.413"), ("5.1.2.13", "Comisiones y gastos bancarios"),
    ("5.1.2.14", "Intereses y gastos financieros"), ("5.1.2.15", "Expensas oficina"), ("5.1.2.16", "Energía eléctrica"),
    ("5.1.2.17", "Movilidad y viáticos"),
    ("5.1.3.01", "Sueldos y jornales"), ("5.1.3.02", "Cargas sociales"), ("5.1.4.01", "Impuesto a las Ganancias"),
])
VENTA_ACC = {"abono": "4.1.1.01", "proyecto": "4.1.1.02", "pauta": "4.1.1.04", "correccion": None}
SUP_ACC = {"freelance": "5.1.1.01", "produccion": "5.1.1.02", "S19": "5.1.2.01", "S20": "5.1.2.02", "S21": "5.1.2.03",
           "S22": "5.1.2.04", "S23": "5.1.2.04", "S24": "5.1.2.09", "S25": "5.1.2.08", "S26": "5.1.2.08", "S27": "5.1.2.07"}


def sup_account(code):
    return SUP_ACC.get(code) or SUP_ACC[SUP[code]["category"]]


def venta_account(inv):
    if inv["tipo"] == "FE":
        return "4.1.1.03"
    if inv["tipo"] == "NCA":
        a = INV_BY_ID[inv["asociado"]]
        return VENTA_ACC[a["origen"]]
    return VENTA_ACC[inv["origen"]]


def cname(code):
    return CLI[code]["trade_name"]


# payroll (not in the ground truth: summary entries posted from the external payroll provider)
from . import fin as F  # noqa: E402
SAL_2025 = F.SAL_2025


def payroll(y, m):
    """Gross monthly salaries of the month (without SAC), as the accountant's payroll summary shows them."""
    return sum((F.gross(p, y, m) for p in F.staff(y, m)), ZERO)


def journal():
    """Entries as Carolina posts them (sales/purchases as typed, so re-typing errors flow into the books)."""
    E = []  # (date, detalle, [(acc, debe, haber)])

    def add(d, det, lines):
        lines = [(a, q(db), q(hb)) for a, db, hb in lines if q(db) or q(hb)]
        sd, sh = sum(x[1] for x in lines), sum(x[2] for x in lines)
        if sd != sh:  # rounding residue to FX difference
            diff = sd - sh
            lines.append(("4.2.1.02", ZERO, diff) if diff > 0 else ("4.2.1.02", -diff, ZERO))
        E.append((d, det, lines))

    b0, _ = F.opening()
    add(dt.date(2025, 1, 1), "Asiento de apertura ejercicio 2025 (saldos al 31/12/2024 según balance)",
        [(a, v, 0) if v > 0 else (a, 0, -v) for a, v in sorted(b0.items()) if v])
    inv_rate = {}
    for inv in sorted(INV, key=lambda x: (x["fecha"], x["id"])):
        typed = COLPPY_SALES[inv["id"]]
        rate = Decimal(inv["tipo_cambio"] or 1)
        inv_rate[inv["id"]] = rate
        if typed is None:
            continue
        det = f"{TIPO_COLPPY[inv['tipo']]} {int(inv['pv']):04d}-{int(inv['numero']):08d} {cname(inv['client'])}"
        n, i, t = typed["neto"] * rate, typed["iva"] * rate, typed["total"] * rate
        if inv["tipo"] == "NCA":
            add(dd(inv["fecha"]), det, [(venta_account(inv), n, 0), ("2.1.2.01", i, 0), ("1.1.2.01", 0, t)])
        else:
            add(dd(inv["fecha"]), det, [("1.1.2.01", t, 0), (venta_account(inv), 0, n), ("2.1.2.01", 0, i)])
    for r in sorted(REC, key=lambda x: (x["fecha"], x["id"])):
        typed = COLPPY_PURCH[r["id"]]
        if typed is None:
            continue
        s = SUP[r["proveedor"]]
        det = f"{TIPO_COLPPY[r['tipo']]} {int(r['pv']):04d}-{int(r['numero']):08d} {s['name']}"
        add(dd(r["fecha"]), det, [(sup_account(r["proveedor"]), typed["neto"], 0), ("1.1.3.04", typed["iva"], 0),
                                  ("2.1.1.01", 0, typed["total"])])
    ret_acc = {"ganancias": "1.1.3.01", "iibb": "1.1.3.02", "iva": "1.1.3.03"}
    for c in sorted(COB, key=lambda x: (x["fecha"], x["id"])):
        d = dd(c["fecha"])
        rets = RET_BY_COB.get(c["id"], [])
        if c["moneda"] != "ARS":
            rate_c = fx(d, c["moneda"])
            ars_in = money(c["importe"]) * rate_c
            lines = [("1.1.1.03", ars_in, 0)]
            booked = Decimal(0)
            for a in APL_BY_COB[c["id"]]:
                inv = INV_BY_ID[a["comprobante"]]
                acc = "1.1.2.01" if COLPPY_SALES[inv["id"]] is not None else "2.1.4.01"
                v = money(a["importe_aplicado"]) * (inv_rate[inv["id"]] if acc == "1.1.2.01" else rate_c)
                lines.append((acc, 0, v))
                booked += v
            diff = ars_in - booked
            lines.append(("4.2.1.02", 0, diff) if diff > 0 else ("4.2.1.02", -diff, 0))
            add(d, f"Recibo {RECIBO[c['id']]} {cname(c['client'])} - transferencia del exterior", lines)
            sd = d + dt.timedelta(days=3)
            while sd.weekday() >= 5 or sd in F.HOL_AR:
                sd += dt.timedelta(days=1)
            ars_out = money(c["importe"]) * fx(sd, c["moneda"])
            add(sd, f"Venta de {c['moneda']} {D.num(money(c['importe']), 2)} - liquidación en Banco del Plata Austral",
                [("1.1.1.02", ars_out, 0), ("1.1.1.03", 0, ars_in),
                 ("4.2.1.02", 0, ars_out - ars_in) if ars_out >= ars_in else ("4.2.1.02", ars_in - ars_out, 0)])
            continue
        acc_in = "1.1.1.04" if c["canal"].startswith("mp") else "1.1.1.02"
        lines = [(acc_in, money(c["importe_neto"]), 0)]
        if money(c["comision_mp"]):
            lines.append(("5.1.2.06", money(c["comision_mp"]), 0))
        for rt in rets:
            lines.append((ret_acc[rt["tipo"]], money(rt["importe"]), 0))
        for a in APL_BY_COB[c["id"]]:
            acc = "1.1.2.01" if COLPPY_SALES[a["comprobante"]] is not None else "2.1.4.01"
            lines.append((acc, 0, money(a["importe_aplicado"]) + sum(money(x["importe"]) for x in rets if x["comprobante"] == a["comprobante"])))
        add(d, f"Recibo {RECIBO[c['id']]} {cname(c['client'])}", lines)
    for p in sorted(PAG, key=lambda x: (x["fecha"], x["id"])):
        acc_out = "1.1.1.04" if p["canal"].startswith("mp") else "1.1.1.02"
        add(dd(p["fecha"]), f"Orden de pago {ORDEN[p['id']]} {SUP[p['proveedor']]['name']}",
            [("2.1.1.01", money(p["importe"]), 0), (acc_out, 0, money(p["importe"]))])
    # receivables and payables at 31/12/2024, settled by bank transfer
    for c in F.OPEN_AR:
        lines = [("1.1.1.02", c["importe"], 0)] + [(ret_acc[r["tipo"]], money(r["importe"]), 0) for r in c["rets"]]
        add(dd(c["fecha"]), f"Recibo {RECIBO[c['id']]} {cname(c['client'])} - saldo al 31/12/2024",
            lines + [("1.1.2.01", 0, c["total"])])
    for p in F.OPEN_AP:
        add(dd(p["fecha"]), f"Orden de pago {ORDEN[p['id']]} {SUP[p['proveedor']]['name']} - saldo al 31/12/2024",
            [("2.1.1.01", p["total"], 0), ("1.1.1.02", 0, p["total"])])
    add(dt.date(2025, 1, 10), "Pago resumen tarjeta diciembre 2024", [("2.1.1.02", F.CARD_DIC_2024, 0),
                                                                     ("1.1.1.02", 0, F.CARD_DIC_2024)])
    # card: monthly summary posted when the statement arrives
    by_m = defaultdict(list)
    for t in TAR:
        by_m[t["fecha"][:7]].append(t)
    for ym, ts in sorted(by_m.items()):
        y, m = map(int, ym.split("-"))
        lines = []
        tot = Decimal(0)
        for t in ts:
            acc = "5.1.2.05" if t["categoria"] == "software" else "5.1.1.03"
            lines.append((acc, money(t["importe_ars"]), 0))
            tot += money(t["importe_ars"])
        lines.append(("2.1.1.02", 0, tot))
        add(month_end(y, m), f"Resumen tarjeta corporativa {MESES[m - 1]} {y}", lines)
        pay = month_end(y, m) + dt.timedelta(days=10)
        add(pay, f"Pago resumen tarjeta {MESES[m - 1]} {y}", [("2.1.1.02", tot, 0), ("1.1.1.02", 0, tot)])
    office_entries(add)
    for mv in MP:
        if mv["tipo"] == "Transferencia a cuenta bancaria propia":
            v = -money(mv["importe_neto"])
            add(dd(mv["fecha"]), "Transferencia Mercado Pago a Banco del Plata Austral", [("1.1.1.02", v, 0), ("1.1.1.04", 0, v)])
        elif mv["tipo"] == "Rendimientos":
            v = money(mv["importe_neto"])
            add(dd(mv["fecha"]), "Rendimientos dinero en cuenta Mercado Pago", [("1.1.1.04", v, 0), ("4.2.1.01", 0, v)])
    # payroll and taxes: the accountant's monthly summaries (detail in fin.py)
    F.payroll_entries(add)
    F.tax_entries(add, TAX_MONTHS)
    add(dt.date(2026, 1, 20), "Distribución de utilidades 2025 a socios (acta de reunión de socios)",
        [("3.1.1.01", Decimal(96000000), 0), ("1.1.1.02", 0, Decimal(96000000))])
    E.sort(key=lambda x: (x[0], x[1]))
    F.bank_entries(add, E, months(2025, 1, 2025, 12))
    F.year_end_2025(add)
    global GAN_2025_CALC
    GAN_2025_CALC = F.ganancias_2025(add, E)
    E.sort(key=lambda x: (x[0], x[1]))
    F.bank_entries(add, E, months(2026, 1, 2026, 11))
    E[:] = [e for e in E if e[0] <= END]      # the export is cut at 30/11/2026
    E.sort(key=lambda x: (x[0], x[1]))
    return E


GAN_2025_CALC = None


def office_entries(add):
    """Building fees paid by transfer, electricity paid by direct debit and the petty-cash fund (ext_data)."""
    from . import ext_data as XD
    for e in XD.EXPENSAS:
        y, m = map(int, e["periodo"].split("-"))
        add(e["pago_fecha"], f"Expensas Gorriti 4870 UF 6 {MESES[m - 1]} {y} - {XD.CONSORCIO['name']} (transferencia)",
            [("5.1.2.15", e["pago_importe"], 0), ("1.1.1.02", 0, e["pago_importe"])])
    for x in XD.LUZ:
        add(x["debito"], f"Energía eléctrica Gorriti 4870 - {XD.DISTRIB['short']} factura {x['factura']} (débito automático)",
            [("5.1.2.16", x["total"], 0), ("1.1.1.02", 0, x["total"])])
    add(XD.FONDO_UP, "Ampliación fondo fijo caja chica a $ 300.000 (extracción)",
        [("1.1.1.01", XD.FONDO[2026] - XD.FONDO[2025], 0), ("1.1.1.02", 0, XD.FONDO[2026] - XD.FONDO[2025])])
    for y, m in months(2025, 1, 2026, 11):
        cc = XD.caja_month(y, m)
        if not cc:
            continue
        by = defaultdict(Decimal)
        for c in cc:
            by[c["cuenta"]] += c["importe"]
        tot = sum(by.values())
        d = XD.rendicion_date(y, m)
        add(d, f"Rendición caja chica {MESES[m - 1]} {y} ({len(cc)} comprobantes)",
            [(a, v, 0) for a, v in sorted(by.items())] + [("1.1.1.01", 0, tot)])
        add(d, f"Reposición fondo fijo caja chica {MESES[m - 1]} {y} (extracción)", [("1.1.1.01", tot, 0), ("1.1.1.02", 0, tot)])


def _tax_months():
    out = []
    for y, m in months(2025, 1, 2026, 11):
        ym = f"{y}-{m:02d}"
        df = sum((COLPPY_SALES[i["id"]]["iva"] * (-1 if i["tipo"] == "NCA" else 1)) for i in INV
                 if i["fecha"][:7] == ym and COLPPY_SALES[i["id"]] is not None)
        cf = sum(COLPPY_PURCH[r["id"]]["iva"] for r in REC if r["fecha"][:7] == ym and COLPPY_PURCH[r["id"]] is not None)
        ri = sum(money(x["importe"]) for x in RET + F.OPEN_RET if x["tipo"] == "iva" and x["fecha"][:7] == ym)
        base = sum((money(i["neto"]) * Decimal(i["tipo_cambio"] or 1) * (-1 if i["tipo"] == "NCA" else 1)) for i in INV
                   if i["fecha"][:7] == ym and i["tipo"] != "FE")
        ret_iibb = sum(money(x["importe"]) for x in RET + F.OPEN_RET if x["tipo"] == "iibb" and x["fecha"][:7] == ym)
        out.append((y, m, q(df), q(cf), q(ri), q(base), q(ret_iibb)))
    return out


TAX_MONTHS = _tax_months()


def colppy():
    os.makedirs(COLPPY, exist_ok=True)
    when = dt.datetime(2026, 12, 3, 11, 20)
    # clients and suppliers with balances
    bal_c = defaultdict(Decimal)
    for inv in INV:
        t = COLPPY_SALES[inv["id"]]
        if t is None:
            continue
        rate = Decimal(inv["tipo_cambio"] or 1)
        bal_c[inv["client"]] += (t["total"] * rate) * (-1 if inv["tipo"] == "NCA" else 1)
    for c in COB:
        for a in APL_BY_COB[c["id"]]:
            inv = INV_BY_ID[a["comprobante"]]
            if COLPPY_SALES[inv["id"]] is None:
                continue
            rets = sum(money(x["importe"]) for x in RET_BY_COB.get(c["id"], []) if x["comprobante"] == inv["id"])
            bal_c[inv["client"]] -= (money(a["importe_aplicado"]) + rets) * Decimal(inv["tipo_cambio"] or 1)
    rows_c = [["Código", "Razón social", "Nombre de fantasía", "CUIT / ID", "Condición IVA", "Domicilio", "Email",
               "Plazo de pago (días)", "Saldo $"]]
    for code, c in sorted(CLI.items(), key=lambda x: x[1]["colppy_code"]):
        rows_c.append([c["colppy_code"], c["legal_name"], c["trade_name"], c["cuit"] or c["foreign_tax_id"],
                       COND_IVA[c["vat_status"]].replace("IVA ", ""), CLI_DOM[code], c["contact_email"],
                       int(c["pay_days"]), q(bal_c[code])])
    D.xlsx(os.path.join(COLPPY, "Colppy - Clientes.xlsx"), [{"name": "Clientes", "rows": rows_c, "autofilter": True}],
           creator="Colppy", when=when)
    bal_s = defaultdict(Decimal)
    for r in REC:
        t = COLPPY_PURCH[r["id"]]
        if t is not None:
            bal_s[r["proveedor"]] += t["total"]
    for p in PAG:
        bal_s[p["proveedor"]] -= money(p["importe"])
    rows_s = [["Código", "Razón social", "CUIT", "Condición IVA", "Rubro", "Email", "Domicilio", "Medio de pago habitual", "Saldo $"]]
    medio = {"mp": "Transferencia Mercado Pago", "debito_banco": "Débito automático banco"}
    for code, s in sorted(SUP.items(), key=lambda x: x[1]["colppy_code"]):
        rows_s.append([s["colppy_code"], s["name"], s["cuit"], COND_IVA[s["vat_status"]].replace("IVA ", ""), s["specialty"],
                       s["email"], SUP_DOM[code], medio[s["pay_channel"]], q(bal_s[code])])
    D.xlsx(os.path.join(COLPPY, "Colppy - Proveedores.xlsx"), [{"name": "Proveedores", "rows": rows_s, "autofilter": True}],
           creator="Colppy", when=when)
    # sales
    rv = [["Fecha", "Comprobante", "Punto de venta", "Número", "Cliente", "CUIT", "Moneda", "Cotización", "Neto gravado",
           "IVA 21%", "Exento / No gravado", "Total", "Total $", "Vencimiento", "Estado", "Observaciones"]]
    for inv in sorted(INV, key=lambda x: (x["fecha"], x["id"])):
        t = COLPPY_SALES[inv["id"]]
        if t is None:
            continue
        rate = Decimal(inv["tipo_cambio"] or 1)
        sign = -1 if inv["tipo"] == "NCA" else 1
        cob = sum(money(a["importe_aplicado"]) for a in APL_BY_INV[inv["id"]])
        est = {"cobrada": "Cobrada", "impaga": "Pendiente", "parcial": "Cobrada parcial", "anulada": "Anulada por NC",
               "nota de crédito": "Aplicada"}[inv["estado"]]
        obs = ""
        if inv["tipo"] == "NCA":
            a = INV_BY_ID[inv["asociado"]]
            obs = f"Anula/ajusta {TIPO_COLPPY[a['tipo']]} {int(a['pv']):04d}-{int(a['numero']):08d}"
        exento = t["neto"] if inv["tipo"] == "FE" else ZERO
        rv.append([dd(inv["fecha"]), TIPO_COLPPY[inv["tipo"]], int(inv["pv"]), int(inv["numero"]), cname(inv["client"]),
                   CLI[inv["client"]]["cuit"] or CLI[inv["client"]]["foreign_tax_id"], inv["moneda"], rate,
                   sign * (ZERO if inv["tipo"] == "FE" else t["neto"]), sign * t["iva"], sign * exento, sign * t["total"],
                   q(sign * t["total"] * rate), dd(inv["vto_pago"]), est, obs])
    D.xlsx(os.path.join(COLPPY, "Colppy - Ventas 2025-2026.xlsx"), [{"name": "Ventas", "rows": rv, "autofilter": True}],
           creator="Colppy", when=when)
    # purchases
    rc = [["Fecha", "Comprobante", "Punto de venta", "Número", "Proveedor", "CUIT", "Neto gravado", "IVA 21%",
           "No gravado", "Total", "Cuenta contable", "Estado"]]
    for r in sorted(REC, key=lambda x: (x["fecha"], x["id"])):
        t = COLPPY_PURCH[r["id"]]
        if t is None:
            continue
        s = SUP[r["proveedor"]]
        paid = bool(r["id"] in {p["comprobante"] for p in PAG})
        C = r["tipo"] == "FC"
        acc = sup_account(r["proveedor"])
        rc.append([dd(r["fecha"]), TIPO_COLPPY[r["tipo"]], int(r["pv"]), int(r["numero"]), s["name"], s["cuit"],
                   ZERO if C else t["neto"], t["iva"], t["total"] if C else ZERO, t["total"], f"{acc} {ACC[acc]}",
                   "Pagada" if paid else "Pendiente"])
    D.xlsx(os.path.join(COLPPY, "Colppy - Compras 2025-2026.xlsx"), [{"name": "Compras", "rows": rc, "autofilter": True}],
           creator="Colppy", when=when)
    # collections
    rcb = [["Fecha", "Recibo", "Cliente", "Medio de cobro", "Moneda", "Importe recibido", "Comisión MP", "Ret. Ganancias",
            "Ret. IIBB", "Ret. IVA", "Total aplicado", "Comprobantes aplicados", "Observaciones"]]
    canal = {"mp_transfer": "Transferencia a CVU Mercado Pago", "mp_link": "Link de pago Mercado Pago",
             "transferencia_bancaria": "Transferencia bancaria (exterior)"}
    for c in sorted(COB, key=lambda x: (x["fecha"], x["id"])):
        rets = RET_BY_COB.get(c["id"], [])
        rg = sum((money(x["importe"]) for x in rets if x["tipo"] == "ganancias"), ZERO)
        rb = sum((money(x["importe"]) for x in rets if x["tipo"] == "iibb"), ZERO)
        ri = sum((money(x["importe"]) for x in rets if x["tipo"] == "iva"), ZERO)
        apl = []
        obs = []
        for a in APL_BY_COB[c["id"]]:
            inv = INV_BY_ID[a["comprobante"]]
            if COLPPY_SALES[inv["id"]] is None:
                apl.append("A cuenta (anticipo)")
                obs.append("comprobante no encontrado en ventas")
            else:
                apl.append(f"{TIPO_COLPPY[inv['tipo']]} {int(inv['pv']):04d}-{int(inv['numero']):08d}")
        if c["canal"] == "mp_link" and c["nombre_pagador"] != CLI[c["client"]]["mp_payer_name"]:
            obs.append(f"pagó {c['nombre_pagador']}")
        rcb.append([dd(c["fecha"]), RECIBO[c["id"]], cname(c["client"]), canal[c["canal"]], c["moneda"], money(c["importe"]),
                    money(c["comision_mp"]), rg, rb, ri, money(c["importe"]) + rg + rb + ri, " | ".join(apl), "; ".join(obs)])
    for c in F.OPEN_AR:
        rg, rb, ri = (sum((money(x["importe"]) for x in c["rets"] if x["tipo"] == t), ZERO) for t in ("ganancias", "iibb", "iva"))
        inv = c["invoice"]
        rcb.append([dd(c["fecha"]), RECIBO[c["id"]], cname(c["client"]), "Transferencia bancaria", "ARS", c["importe"], ZERO,
                    rg, rb, ri, c["total"], f"{TIPO_COLPPY[inv[:2]]} {int(inv[3:8]):04d}-{int(inv[9:17]):08d}",
                    "saldo inicial al 31/12/2024"])
    rcb[1:] = sorted(rcb[1:], key=lambda r: (r[0][6:] + r[0][3:5] + r[0][:2] if isinstance(r[0], str) else r[0], r[1]))
    D.xlsx(os.path.join(COLPPY, "Colppy - Cobranzas 2025-2026.xlsx"), [{"name": "Cobranzas", "rows": rcb, "autofilter": True}],
           creator="Colppy", when=when)
    # payments
    rp = [["Fecha", "Orden de pago", "Proveedor", "CUIT", "Medio de pago", "Importe", "Comprobantes cancelados"]]
    medio_p = {"mp_transferencia": "Transferencia Mercado Pago", "debito_automatico_banco": "Débito automático Banco del Plata Austral"}
    for p in sorted(PAG, key=lambda x: (x["fecha"], x["id"])):
        r = next((x for x in REC if x["id"] == p["comprobante"]), None)
        s = SUP[p["proveedor"]]
        comp = f"{TIPO_COLPPY[r['tipo']]} {int(r['pv']):04d}-{int(r['numero']):08d}" if r and COLPPY_PURCH[r["id"]] is not None else "Sin comprobante asociado"
        rp.append([dd(p["fecha"]), ORDEN[p["id"]], s["name"], s["cuit"], medio_p.get(p["canal"], p["canal"]), money(p["importe"]), comp])
    for p in F.OPEN_AP:
        s_ = SUP[p["proveedor"]]
        inv = p["invoice"]
        rp.append([dd(p["fecha"]), ORDEN[p["id"]], s_["name"], s_["cuit"], "Transferencia bancaria Banco del Plata Austral",
                   p["total"], f"{TIPO_COLPPY[inv[:2]]} {int(inv[3:8]):04d}-{int(inv[9:17]):08d}"])
    rp[1:] = sorted(rp[1:], key=lambda r: (r[0] if not isinstance(r[0], str) else r[0], r[1]))
    D.xlsx(os.path.join(COLPPY, "Colppy - Pagos 2025-2026.xlsx"), [{"name": "Pagos", "rows": rp, "autofilter": True}],
           creator="Colppy", when=when)
    # journal
    E = journal()
    rj = [["Asiento", "Fecha", "Cuenta", "Nombre de la cuenta", "Debe", "Haber", "Detalle"]]
    for n, (d, det, lines) in enumerate(E, start=1):
        for a, db, hb in lines:
            rj.append([n, d, a, ACC[a], db if db else None, hb if hb else None, det])
    D.xlsx(os.path.join(COLPPY, "Colppy - Libro Diario 2025-2026.xlsx"), [{"name": "Libro Diario", "rows": rj, "autofilter": True}],
           creator="Colppy", when=when)
    write_colppy_control()
    return {"files": 7, "journal_lines": len(rj) - 1, "entries": len(E)}


def write_colppy_control():
    import csv
    path = os.path.join(V, "colppy_diferencias.csv")
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sistema", "comprobante", "cliente_o_proveedor", "error", "total_arca", "total_colppy", "nota"])
        for e in COLPPY_ERRORS:
            w.writerow([e["sistema"], e["comprobante"], e["cliente"], e["error"], e["total_arca"], e["total_colppy"], e["nota"]])


# ================================================================== Mercado Pago
MP_DETALLE = {
    "Transferencia recibida": "Transferencia recibida",
    "Transferencia enviada": "Transferencia enviada",
    "Transferencia a cuenta bancaria propia": "Retiro a cuenta bancaria",
    "Rendimientos": "Rendimientos",
    "Cobro con link de pago": "Cobro con link de pago",
}


def mercado_pago():
    os.makedirs(MPAGO, exist_ok=True)
    by_m = defaultdict(list)
    for mv in MP:
        by_m[mv["fecha"][:7]].append(mv)
    first = MP[0]
    saldo0 = money(first["saldo"]) - money(first["importe_neto"])
    hdr = ["Fecha", "Hora", "ID de operación", "Tipo de operación", "Detalle", "Contraparte", "CUIT/CUIL contraparte",
           "Referencia", "Importe bruto", "Comisión Mercado Pago", "Importe neto", "Saldo"]
    n = 0
    saldo = saldo0
    for y, m in months(2025, 1, 2026, 11):
        ym = f"{y}-{m:02d}"
        mv = by_m.get(ym, [])
        rows = [[f"Resumen de cuenta Mercado Pago - {RAZON} - CUIT {CUIT}"],
                [f"Período: 01/{m:02d}/{y} al {fmt_d(month_end(y, m))}"],
                [f"CVU: {'0000003100071584236015'} - Alias: brotesur.agencia.mp"], [],
                hdr, [f"01/{m:02d}/{y}", "", "", "Saldo inicial", "", "", "", "", "", "", "", D.num(saldo)]]
        for x in mv:
            det = MP_DETALLE[x["tipo"]]
            if x["tipo"] in ("Transferencia recibida", "Cobro con link de pago"):
                det += f" de {x['contraparte']}"
            elif x["tipo"] == "Transferencia enviada":
                det += f" a {x['contraparte']}"
            elif x["tipo"] == "Transferencia a cuenta bancaria propia":
                det = "Retiro a cuenta bancaria - Banco del Plata Austral cta. cte. *5201"
            elif x["tipo"] == "Rendimientos":
                det = "Rendimientos del dinero en cuenta"
            rows.append([fmt_d(dd(x["fecha"])), x["hora"], x["id_operacion"], x["tipo"], det, x["contraparte"],
                         x["cuit_contraparte"], x["referencia"], D.num(money(x["importe_bruto"])),
                         D.num(money(x["comision"])), D.num(money(x["importe_neto"])), D.num(money(x["saldo"]))])
            saldo = money(x["saldo"])
        rows.append([fmt_d(month_end(y, m)), "", "", "Saldo final", "", "", "", "", "", "", "", D.num(saldo)])
        D.write_text(os.path.join(MPAGO, f"Mercado Pago - resumen de cuenta {ym}.csv"), "﻿" + D.csv_text(rows, sep=";"))
        n += 1
    return {"files": n, "movimientos": len(MP)}


# ================================================================== Planillas (Google Sheets exports)
PLAN = os.path.join(DRIVE, "Planillas")


def _nick25(code):
    return CLI[code]["nickname_cobranzas_2025"] or CLI[code]["trade_name"]


def _nick26(code):
    return CLI[code]["nickname_cobranzas_2026"] or CLI[code]["trade_name"]


def _paid_info(inv, upto=None):
    """total collected (incl. withholdings) and dates for an invoice, up to a date."""
    tot, rets, dates, payers = Decimal(0), Decimal(0), [], set()
    for a in APL_BY_INV[inv["id"]]:
        c = COB_BY_ID[a["cobro"]]
        if upto and c["fecha"] > upto:
            continue
        tot += money(a["importe_aplicado"])
        rr = sum((money(x["importe"]) for x in RET_BY_COB.get(c["id"], []) if x["comprobante"] == inv["id"]), Decimal(0))
        rets += rr
        dates.append(dd(c["fecha"]))
        payers.add((c["canal"], c["nombre_pagador"]))
    return tot, rets, dates, payers


def cobranzas_2025():
    sheets = []
    tabs = [(y, m) for y, m in months(2025, 1, 2026, 2)]
    for y, m in tabs:
        ym = f"{y}-{m:02d}"
        invs = [i for i in INV if i["fecha"][:7] == ym]
        by_c = OrderedDict()
        for i in sorted(invs, key=lambda x: (CLI[x["client"]]["colppy_code"], x["fecha"])):
            by_c.setdefault(i["client"], []).append(i)
        rows = [[f"COBRANZAS {MESES[m - 1].upper()} {y}"], [],
                ["Cliente", "Concepto", "Fact. N°", "Facturado $", "Cobrado $", "Retenciones $", "Fecha cobro", "Saldo $", "Obs."]]
        tf = tc = tr = Decimal(0)
        for code, lst in by_c.items():
            fact = sum((money(i["total_ars"]) * (-1 if i["tipo"] == "NCA" else 1)) for i in lst)
            cob = ret = Decimal(0)
            dates, payers, obs = [], set(), []
            for i in lst:
                if i["tipo"] == "NCA":
                    obs.append(f"NC {int(i['numero'])} anula {int(INV_BY_ID[i['asociado']]['numero'])}")
                    continue
                t, r, ds, ps = _paid_info(i, upto="2026-02-28")
                rate = Decimal(i["tipo_cambio"] or 1)
                cob += t * rate
                ret += r
                dates += ds
                payers |= ps
            if any(p[0] == "mp_link" and "Quiroga" in p[1] for p in payers):
                obs.append("pagó Martina por link (cuenta personal)")
            if any(p[0] == "transferencia_bancaria" for p in payers):
                obs.append("entró al banco, no a MP")
            if ret:
                obs.append("certificados de retención en Drive")
            concepts = sorted({("Abono" if i["origen"] == "abono" else "Pauta" if i["origen"] == "pauta" else
                                "NC" if i["tipo"] == "NCA" else PROY.get(i["ref"], {}).get("name", "Proyecto")) for i in lst})
            nums = " / ".join(str(int(i["numero"])) for i in lst)
            saldo = fact - cob - ret
            rows.append([_nick25(code), " + ".join(concepts), nums, fact, cob or None, ret or None,
                         max(dates) if dates else None, saldo if abs(saldo) > 1 else 0, "; ".join(obs)])
            tf, tc, tr = tf + fact, tc + cob, tr + ret
        rows.append([])
        rows.append(["TOTAL", "", "", tf, tc, tr, None, tf - tc - tr, ""])
        name = f"{MESES[m - 1][:3].capitalize()} {str(y)[2:]}" if y == 2026 else MESES[m - 1].capitalize()
        sheets.append({"name": name, "rows": rows, "bold_rows": [0, 2, len(rows) - 1], "freeze": "A4",
                       "formats": {6: "DD/MM/YYYY"}})
    D.xlsx(os.path.join(PLAN, "Cobranzas 2025.xlsx"), sheets, creator=CAROLINA_NAME, when=dt.datetime(2026, 2, 27, 18, 5),
           num_fmt="#,##0.00")


CAROLINA_NAME = PEOPLE["bs03"]["name"]
LUCIANO_NAME = PEOPLE["bs04"]["name"]


def cobranzas_2026():
    asof = "2026-11-30"
    rows = [["N° Fact", "Fecha", "Cliente", "Concepto", "Total $", "Vence", "Cobrado $", "Fecha cobro", "Ret. $",
             "Saldo $", "Estado", "Días atraso", "Comentario"]]
    invs = [i for i in INV if i["tipo"] != "NCA" and (i["fecha"] >= "2026-03-01" or
            (i["fecha"] < "2026-03-01" and (i["estado"] in ("impaga", "parcial") or
             any(COB_BY_ID[a["cobro"]]["fecha"] >= "2026-03-01" for a in APL_BY_INV[i["id"]]))))]
    for i in sorted(invs, key=lambda x: (x["fecha"], int(x["numero"]))):
        rate = Decimal(i["tipo_cambio"] or 1)
        t, r, ds, ps = _paid_info(i, upto=asof)
        total = money(i["total_ars"])
        cob = q(t * rate)
        saldo = total - cob - r
        if i["estado"] == "anulada":
            est, coment = "Anulada", "anulada con NC"
            saldo = Decimal(0)
        elif saldo <= 1:
            est, coment = "Cobrada", ""
            saldo = Decimal(0)
        else:
            vence = dd(i["vto_pago"])
            late = (dd(asof) - vence).days
            est = "Vencida" if late > 0 else "Pendiente"
            if cob:
                est = "Parcial"
            coment = ""
        if i["moneda"] != "ARS":
            coment = (coment + f" factura en {i['moneda']} {D.num(money(i['total']))}; cobra al banco").strip()
        if i["client"] == "R5" and saldo > 1:
            coment = "reclamada; Martina dice que paga la semana que viene" if i["fecha"] < "2026-10-01" else "pendiente"
            if cob:
                coment = "pagó $ 1.000.000 a cuenta desde MP personal de Martina (20/10)"
        if i["client"] == "P9" and saldo > 1:
            coment = "el CFO pidió plazo hasta enero (ronda de inversión)"
        late = (dd(asof) - dd(i["vto_pago"])).days if saldo > 1 else None
        rows.append([f"{'A' if i['letra'] == 'A' else i['letra']}-{int(i['numero'])}", dd(i["fecha"]), _nick26(i["client"]),
                     ("Abono " + MESES[int(i["periodo"][5:]) - 1]) if i["origen"] == "abono" else i["concepto"][:60],
                     total, dd(i["vto_pago"]), cob or None, max(ds) if ds else None, r or None, saldo, est,
                     late if late and late > 0 else None, coment])
    D.xlsx(os.path.join(PLAN, "Cobranzas 2026.xlsx"), [{"name": "Facturas 2026", "rows": rows, "autofilter": True,
                                                         "formats": {1: "DD/MM/YYYY", 5: "DD/MM/YYYY", 7: "DD/MM/YYYY", 11: "0"}}],
           creator=LUCIANO_NAME, when=dt.datetime(2026, 11, 30, 17, 42))


HORAS_DROPPED = []


def horas():
    """The time log as the team filled it: some person-weeks never logged."""
    rows = [["Semana (lunes)", "Persona", "Cliente", "Horas", "Comentario"]]
    byk = defaultdict(list)
    for hrow in HORAS:
        byk[(hrow["semana"], hrow["persona"])].append(hrow)
    for (wk, pid), lst in sorted(byk.items()):
        rr = R("horas", wk, pid)
        p_skip = 0.16 if pid in ("bs01", "bs02", "bs06", "bs07") else 0.06
        if rr.random() < p_skip:
            HORAS_DROPPED.append((wk, pid, sum(Decimal(x["horas"]) for x in lst)))
            continue
        for x in lst:
            client = "Interno" if not x["client"] else _nick25(x["client"]) if x["client"] in CLI else x["client"]
            com = ""
            if rr.random() < 0.04:
                com = rr.choice(["incluye reunión de status", "retoques pedidos por el cliente", "cargado tarde",
                                 "horas de rodaje", "revisión de piezas"])
            rows.append([dd(x["semana"]), x["nombre"], client, float(Decimal(x["horas"])), com])
    D.xlsx(os.path.join(PLAN, "Horas por cliente.xlsx"), [{"name": "Registro", "rows": rows, "autofilter": True,
                                                            "formats": {3: "0.0"}}],
           creator=PEOPLE["bs01"]["name"], when=dt.datetime(2026, 11, 30, 19, 2))


def ajustes_ipc():
    r1 = [["Mes", "Variación mensual %", "Índice (jun-24 = 100)"]]
    for x in IPC:
        y, m = map(int, x["mes"].split("-"))
        r1.append([f"{MESES[m - 1][:3]}-{str(y)[2:]}", float(x["variacion_pct"]) if x["variacion_pct"] else None, float(x["indice"])])
    r2 = [["Cliente", "Contrato", "Mes", "Fee neto $", "Ajuste aplicado", "Indexación"]]
    for a in ABON:
        if not a["adjustment"]:
            continue
        r2.append([CLI[a["client"]]["trade_name"], a["contract"], a["period"], money(a["fee_net_ars"]), a["adjustment"], a["indexation"]])
    r3 = [["Cliente"] + [f"{MESES[m - 1][:3]}-{str(y)[2:]}" for y, m in months(2025, 1, 2026, 11)]]
    by = defaultdict(dict)
    for a in ABON:
        by[a["client"]][a["period"]] = money(a["fee_net_ars"])
    for code in sorted(by, key=lambda c: CLI[c]["colppy_code"]):
        r3.append([CLI[code]["trade_name"]] + [by[code].get(f"{y}-{m:02d}") for y, m in months(2025, 1, 2026, 11)])
    D.xlsx(os.path.join(PLAN, "Ajustes IPC.xlsx"), [{"name": "IPC INDEC", "rows": r1, "formats": {1: "0.0", 2: "0.0000"}},
                                                     {"name": "Ajustes aplicados", "rows": r2},
                                                     {"name": "Fee mensual por cliente", "rows": r3, "freeze": "B2"}],
           creator=CAROLINA_NAME, when=dt.datetime(2026, 10, 2, 9, 40))


TARIFAS_2025 = [
    ("Abonos de redes", "Abono redes sociales básico (8 piezas/mes, 1 red)", "mes", 1500000),
    ("Abonos de redes", "Abono redes sociales estándar (12–16 piezas/mes, 2 redes, reporte)", "mes", 2800000),
    ("Abonos de redes", "Abono redes sociales full (20+ piezas, reels, soporte creativo)", "mes", 6200000),
    ("Abonos de redes", "Reel adicional (guion, edición, subtítulos)", "unidad", 420000),
    ("Abonos de redes", "Pieza estática adicional", "unidad", 135000),
    ("Diseño", "Hora de diseño senior", "hora", 38000),
    ("Diseño", "Hora de diseño junior", "hora", 24000),
    ("Diseño", "Hora de dirección de arte", "hora", 52000),
    ("Branding", "Identidad visual completa (manual de marca)", "proyecto", 9500000),
    ("Branding", "Rediseño de packaging (por SKU, desde)", "SKU", 1450000),
    ("Campañas", "Concepto creativo de campaña", "proyecto", 3800000),
    ("Campañas", "Producción de fotos (jornada, sin locación)", "jornada", 1650000),
    ("Campañas", "Producción audiovisual (spot 30\", desde)", "pieza", 6800000),
    ("Web", "Sitio institucional (hasta 8 secciones, CMS)", "proyecto", 9800000),
    ("Web", "Landing page de campaña", "proyecto", 2600000),
    ("Editorial", "Diseño de memoria y balance (hasta 60 págs.)", "proyecto", 8200000),
    ("Pauta", "Gestión de pauta digital (fee sobre inversión)", "%", 10),
    ("Exportación", "Hora de diseño (clientes del exterior)", "hora USD", 45),
]


def tarifarios():
    for year, f, when in ((2025, Decimal("1"), dt.datetime(2025, 1, 8, 12, 0)), (2026, Decimal("1.32"), dt.datetime(2026, 1, 12, 10, 30))):
        rows = [[f"TARIFARIO {year} - Brote Sur Comunicación"], ["Valores netos de IVA. Ajuste trimestral por IPC para abonos."], [],
                ["Rubro", "Servicio", "Unidad", "Precio $" if True else ""]]
        for rub, srv, un, p in TARIFAS_2025:
            if un == "%":
                val = p
            elif un == "hora USD":
                val = p if year == 2025 else 48
            else:
                val = int((Decimal(p) * f / 10000).quantize(Decimal(1), ROUND_HALF_UP) * 10000)
            rows.append([rub, srv, un, val])
        D.xlsx(os.path.join(PLAN, f"Tarifario {year}.xlsx"), [{"name": f"Tarifario {year}", "rows": rows, "bold_rows": [0, 3],
                                                                "freeze": "A5", "formats": {3: "#,##0"}}],
               creator=PEOPLE["bs05"]["name"], when=when)


def pauta():
    rows = [["ID", "Cliente", "Proyecto", "Mes(es)", "Meta Ads $", "Google Ads $", "Total invertido $", "Refacturado $",
             "Fee 10% $", "Fecha refacturación", "Factura", "Pendiente refacturar $", "Estado", "Notas"]]
    inv_by_ref = {i["ref"]: i for i in INV if i["origen"] == "pauta"}
    for mid, p in sorted(PAUTA.items()):
        inv = inv_by_ref.get(mid)
        pend = money(p["no_refacturado"])
        rows.append([mid, CLI[p["client"]]["nickname_cobranzas_2025"], PROY[p["project"]]["name"] if p["project"] else "Always on",
                     p["meses"].replace("|", " / "), money(p["gasto_meta"]), money(p["gasto_google"]), money(p["gasto_total"]),
                     money(p["refacturado"]), q(money(p["refacturado"]) * Decimal("0.1")), dd(p["fecha_refacturacion"]),
                     f"A-{int(inv['numero'])}" if inv else "", pend or None,
                     "Refacturado" if not pend else "Refacturado parcial",
                     "2da tanda (fines de mayo) pendiente refacturar - ver con Facu" if pend else ""])
    det = [["Fecha", "Plataforma / concepto", "Moneda", "Importe", "Importe $", "Cliente", "Campaña"]]
    for t in TAR:
        if t["categoria"] != "pauta":
            continue
        det.append([dd(t["fecha"]), t["descripcion"], t["moneda"], money(t["importe_moneda"]), money(t["importe_ars"]),
                    CLI[t["client"]]["trade_name"] if t["client"] else "", t["media_id"]])
    D.xlsx(os.path.join(PLAN, "Pauta a refacturar.xlsx"), [{"name": "Campañas", "rows": rows, "formats": {9: "DD/MM/YYYY"}},
                                                            {"name": "Consumos tarjeta", "rows": det}],
           creator=PEOPLE["bs14"]["name"], when=dt.datetime(2026, 9, 2, 16, 15))


def presupuesto_2026():
    rows = presupuesto_2026_rows()
    D.xlsx(os.path.join(PLAN, "Presupuesto 2026.xlsx"), [{"name": "Presupuesto", "rows": rows, "bold_rows": [0, 2, 3, 8, 10, len(rows) - 3, len(rows) - 1],
                                                           "freeze": "B4", "formats": {i: "#,##0" for i in range(1, 15)}}],
           creator=PEOPLE["bs01"]["name"], when=dt.datetime(2025, 12, 16, 20, 12))


def presupuesto_2026_rows():
    # 2025 actuals by line, then the 2026 plan agreed in December 2025
    act = defaultdict(Decimal)
    for i in INV:
        if i["fecha"][:4] != "2025":
            continue
        k = "Exportación" if i["tipo"] == "FE" else {"abono": "Abonos", "proyecto": "Proyectos", "pauta": "Recupero de pauta",
                                                     "correccion": "Abonos"}[i["origen"]]
        act[k] += money(i["neto"]) * Decimal(i["tipo_cambio"] or 1) * (-1 if i["tipo"] == "NCA" else 1)
    growth = {"Abonos": Decimal("1.28"), "Proyectos": Decimal("1.22"), "Exportación": Decimal("1.30"), "Recupero de pauta": Decimal("1.35")}
    season = [0.055, 0.07, 0.095, 0.08, 0.08, 0.075, 0.08, 0.095, 0.085, 0.085, 0.1, 0.1]
    hdr = ["Concepto"] + [f"{MESES[m][:3]}-26" for m in range(12)] + ["Total 2026", "Real 2025"]
    rows = [["PRESUPUESTO 2026 - Brote Sur (versión aprobada por los socios, 16/12/2025)"], [], hdr, ["INGRESOS"]]
    tot_in = [Decimal(0)] * 12
    inc = {}
    for k in ("Abonos", "Proyectos", "Exportación", "Recupero de pauta"):
        annual = act[k] * growth[k]
        vals = [q(annual * Decimal(str(s))) if k != "Abonos" else q(annual / 12 * (Decimal("0.9") + Decimal(m) * Decimal("0.018")))
                for m, s in enumerate(season)]
        tot_in = [a + b for a, b in zip(tot_in, vals)]
        inc[k] = vals
        rows.append([k] + vals + [sum(vals), q(act[k])])
    rows.append(["Total ingresos"] + tot_in + [sum(tot_in), q(sum(act.values()))])
    rows.append([])
    rows.append(["EGRESOS"])
    costs = [("Sueldos y cargas sociales", lambda m: payroll(2026, m + 1) * Decimal("1.24")),
             ("Freelancers y producción", lambda m: tot_in[m] * Decimal("0.17")),
             ("Alquiler oficina", lambda m: Decimal(2850000) * (Decimal("1.08") ** (m // 4))),
             ("Software y suscripciones", lambda m: Decimal(1650000) * (Decimal("1.02") ** m)),
             ("Servicios, oficina y seguros", lambda m: Decimal(1450000) * (Decimal("1.025") ** m)),
             ("Honorarios contables y legales", lambda m: Decimal(1350000)),
             ("Pauta a refacturar (inversión en plataformas)", lambda m: inc["Recupero de pauta"][m] / Decimal("1.1")),
             ("Ingresos Brutos (5%)", lambda m: tot_in[m] * Decimal("0.05")),
             ("Comisiones Mercado Pago", lambda m: tot_in[m] * Decimal("0.004"))]
    tot_out = [Decimal(0)] * 12
    for name, fn in costs:
        vals = [q(fn(m)) for m in range(12)]
        tot_out = [a + b for a, b in zip(tot_out, vals)]
        rows.append([name] + vals + [sum(vals), None])
    rows.append(["Total egresos"] + tot_out + [sum(tot_out), None])
    rows.append([])
    res = [a - b for a, b in zip(tot_in, tot_out)]
    rows.append(["RESULTADO"] + res + [sum(res), None])
    return rows


def planillas():
    os.makedirs(PLAN, exist_ok=True)
    cobranzas_2025()
    cobranzas_2026()
    horas()
    ajustes_ipc()
    tarifarios()
    pauta()
    presupuesto_2026()
    return {"files": 8, "horas_semanas_sin_cargar": len(HORAS_DROPPED)}


def run():
    a = colppy()
    b = mercado_pago()
    c = planillas()
    return {"colppy": a, "mercado_pago": b, "planillas": c}
