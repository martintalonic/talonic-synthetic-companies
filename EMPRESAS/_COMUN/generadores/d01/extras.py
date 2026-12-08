"""Runner for the payroll, tax, financial-statement and monotributo documents, with their ground-truth tables
(_CONTROL/verdad: sueldos.csv, cargas_sociales_931.csv, impuestos.csv, balance.csv, constancias_monotributo.csv,
saldos_iniciales_2024.csv) and _CONTROL/trampas_extras.md."""
import csv
import glob
import os
import shutil
from decimal import Decimal

from . import fin as F, sistemas as SI, sueldos as SU, impuestos as IM, eecc as EE, constancias as CO
from .base import CTRL, V, D, INV, CLI, SUP, money
from .cx_base import CX, RRHH

ADM = os.path.dirname(RRHH)


def write_csv(name, rows):
    path = os.path.join(V, name)
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: ("" if r.get(k) is None else r.get(k)) for k in keys})
    return path


def clean():
    for d in (os.path.join(RRHH, "Sueldos"), os.path.join(ADM, "Impuestos"), os.path.join(ADM, "Contabilidad")):
        shutil.rmtree(d, ignore_errors=True)
    for p in glob.glob(os.path.join(CX, "**", "*onstancia*"), recursive=True):
        if os.path.isfile(p):
            os.remove(p)
    shutil.rmtree(os.path.join(CX, "Proveedores", "Constancias monotributo"), ignore_errors=True)


def iva_vs_arca():
    """VAT declared (from Colppy) vs VAT on the documents actually issued in ARCA, by month."""
    out = []
    for r in F.iva_iibb(SI.TAX_MONTHS):
        ym = f"{r['y']}-{r['m']:02d}"
        real = sum((money(i["iva"]) * (-1 if i["tipo"] == "NCA" else 1) for i in INV if i["fecha"][:7] == ym), Decimal(0))
        if real != r["df"]:
            docs = [e for e in SI.COLPPY_ERRORS if e["sistema"] == "Colppy - Ventas" and
                    next(i for i in INV if i["id"] == e["comprobante"])["fecha"][:7] == ym]
            out.append(dict(periodo=f"{r['m']:02d}/{r['y']}", df_declarado=r["df"], df_arca=real, diferencia=real - r["df"],
                            comprobantes="; ".join(f"{e['comprobante']} ({e['error']}: {e['nota']})" for e in docs)))
    return out


def trampas_md(f931, imp, cons):
    g25 = IM.gan_2025()
    iva = iva_vs_arca()
    dieg = [c for c in cons if c["trampa"]]
    n = lambda x: D.num(Decimal(x), 2)
    L = ["# Brote Sur — trampas y hallazgos en sueldos, impuestos, balance y constancias", "",
         "Generado por `d01/extras.py`. Cada monto sale de los libros (`fin.py` / `sistemas.journal`), así que se puede "
         "verificar contra los documentos de `DATOS`.", "",
         "## 1. Diego Rodríguez no se recategorizó en el monotributo (constancia de septiembre 2026)", ""]
    for c in dieg:
        L += [f"- Constancia `{c['ruta']}` (emitida {c['fecha_emision']}): categoría **{c['categoria']}**, tope anual "
              f"$ {n(c['tope_categoria'])}.",
              f"- Brote Sur sola le pagó **$ {n(c['facturado_a_brote_sur_12m'])}** en el período {c['periodo_12m']} "
              "(facturas C en ARCA y pagos de Colppy/Mercado Pago). Debió pasar a la categoría E en la recategorización de "
              "julio 2026; además trabaja casi en exclusiva para Brote Sur (abono mensual), lo que suma riesgo laboral.", ""]
    L += ["## 2. La DDJJ de IVA se armó con el subdiario de Colppy, no con lo emitido en ARCA", "",
          "El estudio importa el Libro IVA Digital desde Colppy. Donde Colppy tiene errores de tipeo o facturas sin cargar, "
          "el débito fiscal declarado difiere del de los comprobantes emitidos:", "",
          "| Período | Débito declarado | Débito según ARCA | Diferencia | Comprobantes |", "|---|---:|---:|---:|---|"]
    for r in iva:
        L.append(f"| {r['periodo']} | {n(r['df_declarado'])} | {n(r['df_arca'])} | {n(r['diferencia'])} | {r['comprobantes']} |")
    L += ["", "La base de Ingresos Brutos, en cambio, se tomó de *Mis Comprobantes* (ARCA): en esos meses la base de IIBB "
              "no coincide con el débito de IVA / 21 %.", "",
          "## 3. Saldo a favor de Ganancias 2025 sin usar", "",
          f"- La DDJJ 2025 (F.713, presentada {g25['pres'].strftime('%d/%m/%Y')}) da un **saldo a favor de "
          f"$ {n(-g25['saldo'])}**: los anticipos se calcularon sobre el impuesto 2024 (escala 2024, tramo del 30 %) y el "
          "de 2025 quedó en el primer tramo.",
          f"- Igual se pagaron en efectivo los anticipos 2026 de junio a noviembre "
          f"($ {n(sum(r['a_pagar'] for r in imp if r.get('detalle', '').endswith('2026')))}); el saldo a favor podía "
          "compensarse o pedirse la reducción de anticipos.", "",
          "## 4. Pasante con la pasantía vencida", "",
          "- Bruno Castro (legajo 23) sigue cobrando la asignación estímulo después de junio 2026 (recibos en "
          "`Administración/RRHH/Sueldos/2026/…`) después del vencimiento de la renovación (ver `trampas_contratos.md`).", "",
          "## 5. Datos para validar (no son trampas)", "",
          f"- F.931: {len(f931)} períodos (dic-2024 a oct-2026); el total de cada VEP = aportes + contribuciones de los "
          "recibos del mes (incluye el SAC en junio y diciembre).",
          f"- Deuda con el SIPA al 31/12/2025 según el informe del auditor: $ "
          f"{n(-F.balances(EE.CUT25).get('2.1.3.02', Decimal(0)))} = F.931 de diciembre 2025 (pagado el "
          f"{F.f931_due(2025, 12).strftime('%d/%m/%Y')}).",
          "- Balance 2025: el activo y el pasivo exponen la provisión de Ganancias neta de anticipos, retenciones e "
          "impuesto al cheque (saldo a favor en *Otros créditos*); el Acta 25 usa las mismas cifras.",
          f"- Saldos al 31/12/2024: deudores $ {n(sum(x['total'] for x in F.OPEN_AR))} (6 facturas de nov/dic 2024) y "
          f"proveedores $ {n(sum(x['total'] for x in F.OPEN_AP))} (4 facturas), cancelados por banco en enero/febrero "
          "2025 (`saldos_iniciales_2024.csv`).", ""]
    path = os.path.join(CTRL, "trampas_extras.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    return path


def opening_rows():
    out = []
    for x in F.OPEN_AR:
        rets = {r["tipo"]: money(r["importe"]) for r in x["rets"]}
        out.append(dict(tipo="deudor", comprobante=x["invoice"], contraparte=x["client"],
                        nombre=CLI[x["client"]]["legal_name"], fecha=x["fecha_factura"].isoformat(), neto=x["neto"],
                        iva=x["iva"], total=x["total"], cancelado=x["fecha"], importe_cancelado=x["importe"],
                        ret_ganancias=rets.get("ganancias", ""), ret_iibb=rets.get("iibb", ""), ret_iva=rets.get("iva", ""),
                        concepto=x["concepto"]))
    for x in F.OPEN_AP:
        out.append(dict(tipo="proveedor", comprobante=x["invoice"], contraparte=x["proveedor"],
                        nombre=SUP[x["proveedor"]]["name"], fecha=x["fecha_factura"].isoformat(), neto=x["neto"],
                        iva=x["iva"], total=x["total"], cancelado=x["fecha"], importe_cancelado=x["total"],
                        concepto=x["concepto"]))
    out.append(dict(tipo="tarjeta", comprobante="Resumen tarjeta diciembre 2024", contraparte="", nombre=F.PAY_BANK,
                    fecha="2024-12-31", total=F.CARD_DIC_2024, cancelado="2025-01-10", importe_cancelado=F.CARD_DIC_2024))
    return out


def run():
    clean()
    rows_s, f931, docs_s = SU.run()
    rows_i, docs_i = IM.run()
    docs_e = [EE.build(False), EE.build(True)]
    rows_c, docs_c = CO.run()
    write_csv("sueldos.csv", rows_s)
    write_csv("cargas_sociales_931.csv", f931)
    write_csv("impuestos.csv", rows_i)
    write_csv("balance.csv", EE.balance_rows())
    write_csv("constancias_monotributo.csv", rows_c)
    write_csv("saldos_iniciales_2024.csv", opening_rows())
    trampas_md(f931, rows_i, rows_c)
    return dict(sueldos=len(docs_s), impuestos=len(docs_i), eecc=len(docs_e), constancias=len(docs_c),
                recibos=len(rows_s))
