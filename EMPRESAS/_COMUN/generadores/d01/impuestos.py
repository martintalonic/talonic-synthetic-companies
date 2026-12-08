"""Tax returns and payments filed in Drive (Administración/Impuestos): monthly VAT (IVA Simple) with the firm's working
paper and the VEP receipt, CABA gross-income tax (ISIB, contribuyente local) with the bank receipt, SICORE (income-tax
withheld from salaries), and the annual corporate income-tax returns for 2024 and 2025 with their anticipos.

The returns are prepared from Colppy's sales and purchase journals, as the firm does: where Colppy is wrong (amounts
mistyped, invoices never loaded) the return is wrong too, and _CONTROL documents it. Figures come from fin.iva_iibb()
and fin.ganancias_2025(), i.e. exactly what the books post."""
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal

from reportlab.platypus import Spacer

from . import fin as F
from . import sistemas as SI
from .base import D, CUIT, RAZON, R, MESES, INV, REC, RET, CLI, SUP, money
from .cx_base import RRHH
from .sueldos import (SNAP, ars, dd, per, vep_receipt, ver_code, EST, ACT, neto_letras, month_slips, _all_liqs)

mm = D.mm
DRIVE_ADM = os.path.dirname(RRHH)
IMP = os.path.join(DRIVE_ADM, "Impuestos")
COND = {"RI": "Responsable Inscripto", "MT": "Monotributista", "EX": "Exento", "CF": "Consumidor final",
        "EXT": "Cliente del exterior"}
ZERO = Decimal(0)


def prev_bd(d):
    d -= dt.timedelta(days=1)
    while d.weekday() >= 5 or d in F.HOL_AR:
        d -= dt.timedelta(days=1)
    return d


def stamp_time(*k):
    r = R("hora", *k)
    return f"{r.randint(9, 18):02d}:{r.randint(0, 59):02d}"


def acuse_head(S, form_title, periodo, pres, key, extra=()):
    vc = ver_code(*key)
    rows = [("CUIT", CUIT), ("Contribuyente", RAZON.upper()), ("Período", periodo), ("Secuencia", "0 - Original"),
            ("Fecha y hora de presentación", f"{dd(pres)} {stamp_time(*key)}"),
            ("Número de transacción", str(R("tx", *key).randint(10 ** 9, 10 ** 10 - 1))),
            ("Código de verificación", f"{vc[:4]}-{vc[4:8]}-{vc[8:]}")] + list(extra)
    return [D.P("ACUSE DE RECIBO DE DECLARACIÓN JURADA", "h2", S), D.P(form_title, "b", S), Spacer(1, 3 * mm),
            D.kv_table(rows, [62 * mm, 112 * mm], S=S, grid=True), Spacer(1, 4 * mm)]


# ================================================================== IVA
def _ym(s):
    return s[:7]


def sales_rows(y, m):
    ym = f"{y}-{m:02d}"
    out = []
    for i in INV:
        if i["fecha"][:7] != ym:
            continue
        t = SI.COLPPY_SALES[i["id"]]
        if t is None:
            continue
        sg = -1 if i["tipo"] == "NCA" else 1
        rate = Decimal(i["tipo_cambio"] or 1)
        c = CLI[i["client"]]
        exp = i["tipo"] == "FE"
        out.append([dt.date.fromisoformat(i["fecha"]), i["tipo"], int(i["pv"]), int(i["numero"]), c["legal_name"],
                    c["cuit"] or c["foreign_tax_id"], COND.get(c["vat_status"], c["vat_status"]),
                    ZERO if exp else sg * t["neto"], sg * t["iva"], F.q(sg * t["neto"] * rate) if exp else ZERO,
                    F.q(sg * t["total"] * rate)])
    return sorted(out, key=lambda r: (r[0], r[1], r[3]))


def purchase_rows(y, m):
    ym = f"{y}-{m:02d}"
    out = []
    for r in REC:
        if r["fecha"][:7] != ym:
            continue
        t = SI.COLPPY_PURCH.get(r["id"])
        if t is None:
            continue
        s = SUP[r["proveedor"]]
        grav = t["iva"] > 0
        out.append([dt.date.fromisoformat(r["fecha"]), r["tipo"], int(r["pv"]), int(r["numero"]), s["name"], s["cuit"],
                    COND.get(s["vat_status"], s["vat_status"]), t["neto"] if grav else ZERO, t["iva"],
                    ZERO if grav else t["total"], t["total"]])
    return sorted(out, key=lambda r: (r[0], r[4]))


def ret_rows(y, m, tipo):
    ym = f"{y}-{m:02d}"
    out = []
    for x in RET + F.OPEN_RET:
        if x["tipo"] == tipo and x["fecha"][:7] == ym:
            c = CLI[x["agente"]]
            out.append([dt.date.fromisoformat(x["fecha"]), c["legal_name"], c["cuit"], x["certificado"], x["comprobante"],
                        money(x["base"]), money(x["importe"])])
    return sorted(out, key=lambda r: (r[0], r[3]))


def iva_dir(y):
    return os.path.join(IMP, "IVA", str(y))


def iibb_dir(y):
    return os.path.join(IMP, "Ingresos Brutos CABA", str(y))


def build_pt_iva(r, prev):
    y, m = r["y"], r["m"]
    sales, purch, rets = sales_rows(y, m), purchase_rows(y, m), ret_rows(y, m, "iva")
    assert sum(x[8] for x in sales) == r["df"], (y, m)
    assert sum(x[8] for x in purch) == r["cf"], (y, m)
    assert sum(x[6] for x in rets) == r["ri"], (y, m)
    hv = ["Fecha", "Tipo", "P. venta", "Número", "Cliente", "CUIT / ID fiscal", "Condición IVA", "Neto gravado 21%",
          "IVA 21%", "Exportación (no gravado)", "Total $"]
    tv = ["", "", "", "", "TOTAL", "", ""] + [sum(x[i] for x in sales) for i in range(7, 11)]
    hc = ["Fecha", "Tipo", "P. venta", "Número", "Proveedor", "CUIT", "Condición IVA", "Neto gravado", "IVA crédito fiscal",
          "No gravado / Monotributo", "Total $"]
    tc = ["", "", "", "", "TOTAL", "", ""] + [sum(x[i] for x in purch) for i in range(7, 11)]
    hr = ["Fecha", "Agente de retención", "CUIT", "Certificado", "Comprobante", "Base", "Retención IVA"]
    tr = ["", "TOTAL", "", "", "", sum((x[5] for x in rets), ZERO), sum((x[6] for x in rets), ZERO)]
    liq = [["Concepto", "Importe"],
           ["Débito fiscal del período (21 %)", r["df"]],
           ["Crédito fiscal del período", r["cf"]],
           ["Saldo técnico a favor del responsable - período anterior", prev["saldo_tec"] if prev else ZERO],
           ["Crédito fiscal computado", r["cf_used"]],
           ["Saldo técnico a favor de ARCA", r["df"] - r["cf_used"]],
           ["Saldo técnico a favor del responsable - se traslada", r["saldo_tec"]],
           ["Retenciones IVA sufridas en el período", r["ri"]],
           ["Saldo de libre disponibilidad - período anterior", prev["saldo_lib"] if prev else ZERO],
           ["Retenciones / saldo de libre disponibilidad computado", r["ri_used"]],
           ["Saldo de libre disponibilidad - se traslada", r["saldo_lib"]],
           ["SALDO A PAGAR", r["iva_pay"]],
           [], ["Vencimiento", r["iva_due"]], ["Base: subdiarios de IVA Ventas y Compras exportados de Colppy", ""]]
    name = f"PT IVA {m:02d}-{y}.xlsx"
    path = os.path.join(iva_dir(y), name)
    fm = {i: "#,##0.00" for i in range(7, 11)}
    D.xlsx(path, [dict(name="Liquidación", rows=liq, formats={1: "#,##0.00"}, widths={"A": 58, "B": 18}),
                  dict(name="Ventas", rows=[hv] + sales + [tv], bold_rows=[0, len(sales) + 1], formats=fm,
                       widths={"E": 36}, autofilter=True),
                  dict(name="Compras", rows=[hc] + purch + [tc], bold_rows=[0, len(purch) + 1], formats=fm,
                       widths={"E": 36}, autofilter=True),
                  dict(name="Retenciones", rows=[hr] + rets + [tr], bold_rows=[0, len(rets) + 1],
                       formats={5: "#,##0.00", 6: "#,##0.00"}, widths={"B": 36})],
           creator="Agustina Ferraro", when=prev_bd(r["iva_due"]))
    return path


def build_acuse_iva(r, prev):
    y, m = r["y"], r["m"]
    S = D.styles(8)
    pres = prev_bd(r["iva_due"])
    sales = sales_rows(y, m)
    neto = sum(x[7] for x in sales)
    exp = sum(x[9] for x in sales)
    purch = purchase_rows(y, m)
    st = acuse_head(S, "Impuesto al Valor Agregado - IVA Simple (F.2051) - Declaración jurada mensual", per(y, m), pres,
                    ("iva", y, m), [("Actividad principal", ACT)])
    t = [["Concepto", "Base imponible", "Impuesto"],
         ["Débito fiscal - operaciones gravadas al 21 %", ars(neto), ars(r["df"])],
         ["Operaciones no gravadas - exportaciones de servicios", ars(exp), "0,00"],
         ["Crédito fiscal - compras y servicios gravados", ars(sum(x[7] for x in purch)), ars(r["cf"])],
         ["Saldo técnico a favor del responsable del período anterior", "", ars(prev["saldo_tec"] if prev else 0)],
         ["Saldo técnico a favor de ARCA", "", ars(r["df"] - r["cf_used"])],
         ["Saldo técnico a favor del responsable", "", ars(r["saldo_tec"])],
         ["Retenciones y percepciones sufridas", "", ars(r["ri"])],
         ["Saldo de libre disponibilidad del período anterior", "", ars(prev["saldo_lib"] if prev else 0)],
         ["Saldo de libre disponibilidad a favor del responsable", "", ars(r["saldo_lib"])],
         ["SALDO DE IMPUESTO A FAVOR DE ARCA", "", ars(r["iva_pay"])]]
    st.append(D.table(t, [104 * mm, 35 * mm, 35 * mm], right=(1, 2), S=S, bold_rows=(-1,)))
    st += [Spacer(1, 3 * mm), D.P(f"Vencimiento: {dd(r['iva_due'])}. Libro IVA Digital presentado el {dd(pres)} "
                                  f"(ventas: {len(sales)} comprobantes; compras: {len(purch)} comprobantes).", "s", S),
           Spacer(1, 4 * mm), D.P("La presente constituye constancia de presentación de la declaración jurada.", "xs", S)]
    name = f"IVA {m:02d}-{y} acuse F2051.pdf" if R("ivan", y, m).random() < 0.75 else f"acuse iva {MESES[m - 1]} {y}.pdf"
    path = os.path.join(iva_dir(y), name)
    D.build_pdf(path, st, title=f"F2051 {per(y, m)} {CUIT}", author="IVA Simple", creator="IVA Simple")
    return path, pres


def build_vep_iva(r, pres):
    y, m = r["y"], r["m"]
    name = f"VEP IVA {m:02d}-{y}.pdf" if R("vivan", y, m).random() < 0.7 else f"pago iva {MESES[m - 1][:3]} {str(y)[2:]}.pdf"
    path = os.path.join(iva_dir(y), name)
    return vep_receipt(path, concept="IVA", periodo=per(y, m),
                       codes=[("030", "IVA - Declaración jurada", "019 - Obligación mensual", r["iva_pay"])],
                       total=r["iva_pay"], generated=pres, paid=r["iva_due"], key=("iva", y, m),
                       impuesto="030 - Impuesto al Valor Agregado", form="2051")


# ================================================================== IIBB CABA (contribuyente local)
IIBB_ALIC = Decimal("0.05")


def build_ddjj_iibb(r, prev):
    y, m = r["y"], r["m"]
    S = D.styles(8)
    pres = prev_bd(r["iibb_due"])
    rets = ret_rows(y, m, "iibb")
    assert sum((x[6] for x in rets), ZERO) == r["ret_iibb"]
    exp = sum(x[9] for x in sales_rows(y, m))
    st = acuse_head(S, f"Impuesto sobre los Ingresos Brutos - Ciudad Autónoma de Buenos Aires - Contribuyente local - "
                       f"Anticipo mensual N° {m}/{y}", per(y, m), pres, ("iibb", y, m),
                    [("N° de inscripción", "1287413-05"), ("Organismo", "AGIP - Administración Gubernamental de Ingresos "
                                                                         "Públicos (CABA)")])
    t = [["Actividad (NAES)", "Base imponible", "Alícuota", "Impuesto determinado"],
         [ACT, ars(r["base"]), "5,00 %", ars(r["iibb"])],
         ["Exportaciones de servicios (exentas, art. 15 Código Fiscal)", ars(exp), "-", "0,00"]]
    st.append(D.table(t, [86 * mm, 32 * mm, 20 * mm, 36 * mm], right=(1, 2, 3), S=S))
    st.append(Spacer(1, 3 * mm))
    t2 = [["Liquidación", "Importe"], ["Impuesto determinado", ars(r["iibb"])],
          ["Saldo a favor del período anterior", ars(prev["iibb_favor"] if prev else 0)],
          ["Retenciones sufridas en el período (SIRCAR)", ars(r["ret_iibb"])],
          ["Deducciones computadas", ars(r["iibb_used"])],
          ["Saldo a favor del contribuyente", ars(r["iibb_favor"])],
          ["TOTAL A PAGAR", ars(r["iibb_pay"])]]
    st.append(D.table(t2, [138 * mm, 36 * mm], right=(1,), S=S, bold_rows=(-1,)))
    if rets:
        st += [Spacer(1, 4 * mm), D.P("Detalle de retenciones sufridas", "h3", S)]
        t3 = [["Fecha", "Agente", "CUIT", "Certificado", "Base", "Importe"]]
        t3 += [[dd(x[0]), x[1], x[2], x[3], ars(x[5]), ars(x[6])] for x in rets]
        st.append(D.table(t3, [18 * mm, 56 * mm, 26 * mm, 30 * mm, 22 * mm, 22 * mm], right=(4, 5), S=S, font_size=7))
    st += [Spacer(1, 3 * mm), D.P(f"Vencimiento: {dd(r['iibb_due'])}.", "s", S)]
    name = f"DDJJ IIBB {m:02d}-{y}.pdf" if R("iibn", y, m).random() < 0.7 else f"IIBB anticipo {m} {y}.pdf"
    path = os.path.join(iibb_dir(y), name)
    D.build_pdf(path, st, title=f"ISIB CABA {per(y, m)} {CUIT}", author="AGIP", creator="Declaración jurada en línea")
    return path, pres


def build_pago_iibb(r, pres):
    y, m = r["y"], r["m"]
    name = f"Pago IIBB {m:02d}-{y}.pdf" if R("piibn", y, m).random() < 0.65 else f"comprobante iibb {MESES[m - 1]}.pdf"
    path = os.path.join(iibb_dir(y), name)
    return vep_receipt(path, concept="IIBB", periodo=per(y, m),
                       codes=[("ISIB", "Ingresos Brutos - Contribuyente local", f"Anticipo {m}/{y}", r["iibb_pay"])],
                       total=r["iibb_pay"], generated=pres, paid=r["iibb_due"], key=("iibb", y, m),
                       impuesto="Impuesto sobre los Ingresos Brutos", form="Anticipo mensual",
                       organismo="AGIP - Administración Gubernamental de Ingresos Públicos (CABA)",
                       generado_por=f"Boleta generada por el contribuyente el {dd(pres)}", doc_label="N° de boleta",
                       title="Datos de la boleta de pago", op_title="Pago de impuestos - Operación realizada con éxito")


# ================================================================== SICORE (withholdings on salaries)
def sicore_rows():
    """[(y, m, amount, due)] withholdings on salaries, Dec-2024 to Oct-2026."""
    acc = defaultdict(Decimal)
    for y, m, kind, ss in _all_liqs():
        acc[(y, m)] += sum(s["ganancias"] for s in ss)
    out = []
    for (y, m), v in sorted(acc.items()):
        y2, m2 = F.add_months(y, m, 1)
        due = F.bd(dt.date(y2, m2, 20))
        if v and due <= SNAP:
            out.append((y, m, v, due))
    return out


def build_vep_sicore(y, m, v, due):
    name = f"VEP SICORE ganancias 4ta {m:02d}-{y}.pdf"
    path = os.path.join(IMP, "SICORE", str(y), name)
    return vep_receipt(path, concept="SICORE", periodo=per(y, m),
                       codes=[("217", "SICORE - Impuesto a las Ganancias", "Retenciones rentas 4ta. categoría (787)", v)],
                       total=v, generated=prev_bd(due), paid=due, key=("sicore", y, m),
                       impuesto="217 - SICORE - Impuesto a las Ganancias", form="744")


# ================================================================== Ganancias sociedades
GAN_DIR = os.path.join(IMP, "Ganancias")


def gan_2024():
    tax = F.GAN_2024
    ant = sum(F.ANT_2024)
    saldo = tax - F.GAN_RET_2024 - F.ITF_COMP_2024 - ant
    return dict(year=2024, pre=F.PL_2024["pre"], ventas=F.PL_2024["ventas"], tax=tax, ret=F.GAN_RET_2024,
                comp=F.ITF_COMP_2024, ant=ant, saldo=saldo, pres=prev_bd(F.bd(dt.date(2025, 5, 15))),
                due=F.bd(dt.date(2025, 5, 15)), base_next=tax - F.GAN_RET_2024 - F.ITF_COMP_2024)


def gan_2025():
    F.journal()
    g = SI.GAN_2025_CALC
    c = F.cierre_2025()
    return dict(year=2025, pre=g["pre"], ventas=c["ventas"], tax=g["tax"], ret=g["ret"], comp=g["comp"], ant=g["ant"],
                saldo=g["saldo"], pres=prev_bd(dt.date(2026, 5, 14)), due=dt.date(2026, 5, 14), base_next=g["base26"])


def scale_text(year, base):
    lo, out = ZERO, []
    for hi, fixed, rate in F.GAN_SCALE[year]:
        if hi is None or base <= hi:
            out.append(f"Escala art. 73 LIG ({year}): $ {ars(fixed)} + {int(rate * 100)} % sobre el excedente de "
                       f"$ {ars(lo)}")
            break
        lo = hi
    return out[0]


def build_ddjj_gan(g):
    y = g["year"]
    S = D.styles(8)
    st = acuse_head(S, f"Impuesto a las Ganancias - Sociedades (F.713) - Declaración jurada anual - período fiscal {y}",
                    f"{y} (ejercicio cerrado el 31/12/{y})", g["pres"], ("gan", y),
                    [("Fecha de cierre del ejercicio", f"31/12/{y}"), ("Actividad principal", ACT)])
    t = [["Determinación del impuesto", "Importe"],
         ["Ingresos por ventas y servicios (estado de resultados)", ars(g["ventas"])],
         ["Resultado contable antes del impuesto", ars(g["pre"])],
         ["Ajustes impositivos que aumentan el resultado", "0,00"],
         ["Ajustes impositivos que disminuyen el resultado", "0,00"],
         ["Ganancia neta sujeta a impuesto", ars(g["pre"])],
         ["Impuesto determinado", ars(g["tax"])],
         ["Retenciones sufridas", ars(g["ret"])],
         ["Pagos a cuenta - Impuesto sobre créditos y débitos (Ley 25.413, 33 %)", ars(g["comp"])],
         ["Anticipos ingresados", ars(g["ant"])],
         ["SALDO A FAVOR DE ARCA" if g["saldo"] >= 0 else "SALDO A FAVOR DEL CONTRIBUYENTE", ars(abs(g["saldo"]))]]
    st.append(D.table(t, [138 * mm, 36 * mm], right=(1,), S=S, bold_rows=(-1,)))
    st += [Spacer(1, 2 * mm), D.P(scale_text(y, g["pre"]) + ".", "s", S), Spacer(1, 4 * mm),
           D.P(f"Anticipos para el período fiscal {y + 1}", "h3", S)]
    base = g["base_next"]
    ants = F.anticipos(base, y + 1)
    t2 = [["Anticipo", "Porcentaje", "Importe", "Vencimiento"]]
    for k, (a, d) in enumerate(ants, 1):
        t2.append([f"N° {k}", "25,00 %" if k == 1 else "8,33 %", ars(a), dd(d)])
    t2.append(["Total", "", ars(sum(a for a, _ in ants)), ""])
    st.append(D.table(t2, [30 * mm, 30 * mm, 40 * mm, 40 * mm], right=(2,), S=S, bold_rows=(-1,), font_size=7.5))
    st += [Spacer(1, 2 * mm), D.P(f"Base de cálculo de los anticipos: impuesto determinado menos retenciones y pagos a "
                                  f"cuenta = $ {ars(base)}.", "s", S)]
    if g["saldo"] < 0:
        st.append(D.P("El saldo a favor se traslada al período fiscal siguiente.", "s", S))
    else:
        st.append(D.P(f"Vencimiento del saldo: {dd(g['due'])}.", "s", S))
    st += [Spacer(1, 4 * mm), D.P("Firmó la declaración jurada: Valeria Ponce (socia gerente), con intervención del "
                                  "Cdor. Martín E. Sarmiento.", "xs", S)]
    path = os.path.join(GAN_DIR, f"DDJJ {y}", f"F713 Ganancias {y} acuse.pdf")
    D.build_pdf(path, st, title=f"F713 {y} {CUIT}", author="Ganancias Sociedades", creator="Ganancias Sociedades")
    return path


def gan_payments():
    """[(label, folder, amount, date, key, periodo, sub)] Ganancias payments up to the snapshot."""
    out = []
    for k, (a, d) in enumerate(zip(F.ANT_2024, F.ANT_2024_DATES), 1):
        if d.year == 2025:
            out.append((f"Anticipo {k} Ganancias 2024", "Anticipos 2024", a, d, ("ant", 2024, k), "2024", f"Anticipo N° {k}"))
    g24 = gan_2024()
    out.append(("Saldo DDJJ Ganancias 2024", "DDJJ 2024", g24["saldo"], g24["due"], ("saldo", 2024), "2024",
                "Saldo de declaración jurada"))
    for k, (a, d) in enumerate(F.anticipos(g24["base_next"], 2025), 1):
        out.append((f"Anticipo {k} Ganancias 2025", "Anticipos 2025", a, d, ("ant", 2025, k), "2025", f"Anticipo N° {k}"))
    g25 = gan_2025()
    if g25["saldo"] > 0:
        out.append(("Saldo DDJJ Ganancias 2025", "DDJJ 2025", g25["saldo"], g25["due"], ("saldo", 2025), "2025",
                    "Saldo de declaración jurada"))
    for k, (a, d) in enumerate(F.anticipos(g25["base_next"], 2026), 1):
        if d <= SNAP:
            out.append((f"Anticipo {k} Ganancias 2026", "Anticipos 2026", a, d, ("ant", 2026, k), "2026",
                        f"Anticipo N° {k}"))
    return out


def build_vep_gan(lab, folder, a, d, key, periodo, sub):
    path = os.path.join(GAN_DIR, folder, f"VEP {lab}.pdf")
    return vep_receipt(path, concept="Ganancias", periodo=periodo,
                       codes=[("010", "Ganancias sociedades", sub, a)], total=a, generated=prev_bd(d), paid=d, key=key,
                       impuesto="010 - Impuesto a las Ganancias - Sociedades", form="713" if "Saldo" in lab else "-")


# ================================================================== run
def run(only=None):
    """only: optional set of (y, m) for samples. Returns (rows for verdad/impuestos.csv, docs)."""
    rows, docs = [], []
    res = F.iva_iibb(SI.TAX_MONTHS)
    prev = None
    for r in res:
        y, m = r["y"], r["m"]
        if r["iva_due"] <= SNAP and (not only or (y, m) in only):
            docs.append(build_pt_iva(r, prev))
            p, pres = build_acuse_iva(r, prev)
            docs.append(p)
            vep = ""
            if r["iva_pay"]:
                vp, vep = build_vep_iva(r, pres)
                docs.append(vp)
            rows.append(dict(impuesto="IVA", periodo=per(y, m), presentacion=pres.isoformat(),
                             vencimiento=r["iva_due"].isoformat(), determinado=r["df"], deducciones=r["cf_used"] + r["ri_used"],
                             a_pagar=r["iva_pay"], saldo_a_favor=r["saldo_tec"] + r["saldo_lib"], comprobante=vep))
        if r["iibb_due"] <= SNAP and (not only or (y, m) in only):
            p, pres = build_ddjj_iibb(r, prev)
            docs.append(p)
            bol = ""
            if r["iibb_pay"]:
                bp, bol = build_pago_iibb(r, pres)
                docs.append(bp)
            rows.append(dict(impuesto="IIBB CABA", periodo=per(y, m), presentacion=pres.isoformat(),
                             vencimiento=r["iibb_due"].isoformat(), determinado=r["iibb"], deducciones=r["iibb_used"],
                             a_pagar=r["iibb_pay"], saldo_a_favor=r["iibb_favor"], comprobante=bol))
        prev = r
    for y, m, v, due in sicore_rows():
        if only and (y, m) not in only:
            continue
        p, vep = build_vep_sicore(y, m, v, due)
        docs.append(p)
        rows.append(dict(impuesto="SICORE Ganancias 4ta. cat.", periodo=per(y, m), presentacion=prev_bd(due).isoformat(),
                         vencimiento=due.isoformat(), determinado=v, deducciones=ZERO, a_pagar=v, saldo_a_favor=ZERO,
                         comprobante=vep))
    if not only or ("gan", 0) in only:
        for g in (gan_2024(), gan_2025()):
            docs.append(build_ddjj_gan(g))
            rows.append(dict(impuesto="Ganancias sociedades (DDJJ)", periodo=str(g["year"]),
                             presentacion=g["pres"].isoformat(), vencimiento=g["due"].isoformat(), determinado=g["tax"],
                             deducciones=g["ret"] + g["comp"] + g["ant"], a_pagar=max(g["saldo"], ZERO),
                             saldo_a_favor=max(-g["saldo"], ZERO), comprobante=""))
        for pay in gan_payments():
            p, vep = build_vep_gan(*pay)
            docs.append(p)
            rows.append(dict(impuesto="Ganancias sociedades (pago)", periodo=pay[5], presentacion=prev_bd(pay[3]).isoformat(),
                             vencimiento=pay[3].isoformat(), determinado=ZERO, deducciones=ZERO, a_pagar=pay[2],
                             saldo_a_favor=ZERO, comprobante=vep, detalle=pay[0]))
    return rows, docs
