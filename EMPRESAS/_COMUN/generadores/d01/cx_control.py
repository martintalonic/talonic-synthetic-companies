"""_CONTROL files for Brote Sur's contractual documents: the terms of every document, and the traps with their evidence."""
import csv
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal

from .base import D, CLI, CONT, REC, PAG, SUP, MESES, dd, money
from .cx_base import REGISTRY, CX
from . import contratos as K

CO = os.path.dirname(os.path.dirname(os.path.dirname(CX)))
V = os.path.join(CO, "_CONTROL", "verdad")
CTRL = os.path.join(CO, "_CONTROL")
BS = "Brote Sur Comunicación S.R.L."
COLS = ["documento", "grupo", "tipo", "proveedor", "contraparte", "partes", "fecha_documento", "inicio", "vencimiento",
        "precio", "ajuste", "plazo_pago", "iva_factura", "firmado_por", "formato", "referencia", "trampa", "observacion", "ruta"]
IDX = {"lease": "Contrato de locación de oficina", "msa": "Master Services Agreement + SOW 1 (cliente)",
       "nda": "Acuerdo de confidencialidad (cliente)", "ombu": "Nota del cliente: rescisión del abono"}


def grupo(ruta):
    p = ruta.split("/")
    if p[2] == "Administración":
        return "Personal"
    return {"Proveedores": "Proveedores", "Clientes": "Clientes", "Oficina Gorriti": "Oficina", "Seguros": "Seguros",
            "Societario": "Societario"}[p[3]]


def rel(path):
    return os.path.relpath(path, CO)


def existing_rows():
    """The 14 documents written by contratos.py (retainers, lease, MSA, NDA, Ombú's notice)."""
    rows = []
    for ct in CONT:
        cl = CLI[ct["client"]]
        p = os.path.join(K._cf(K.BASE, ct["client"]), K.retainer_filename(ct))
        idx = {"semestral": "semestral por IPC", "trimestral": "trimestral por IPC"}.get(ct["indexacion"], ct["indexacion"])
        rows.append(dict(tipo="Contrato de abono (cliente)", proveedor="", contraparte=cl["legal_name"],
                         fecha=ct["firmado"], inicio=ct["inicio"], fin=ct["fin"],
                         precio=f"{ct['fee_inicial_neto_ars']} ARS/mes + IVA", ajuste=idx,
                         plazo_pago=f"{cl['pay_days']} días corridos de la factura",
                         iva=f"Factura {cl['invoice_letter']}", firmado_por="ambas partes", formato="PDF escaneado",
                         referencia=ct["contrato"], trampa="", ruta=rel(p)))
    b = K.BASE
    rows += [
        dict(tipo=IDX["lease"], proveedor="S19", contraparte="Raúl Benegas", fecha="2024-02-22", inicio="2024-03-01",
             fin="2027-02-28", precio=f"{K.LEASE_FIRST_RENT} ARS/mes (marzo 2024)", ajuste="mensual por IPC",
             plazo_pago="por mes adelantado, del 1 al 10", iva="Monotributo - Factura C", firmado_por="ambas partes",
             formato="PDF escaneado", referencia="", trampa="", ruta=rel(os.path.join(b, "Oficina Gorriti", K.EXTRA["lease"])),
             observacion="Pagos de 2025 posteriores al día 10 en varios meses (ver trampas_contratos.md)"),
        dict(tipo=IDX["msa"], proveedor="", contraparte="Northfield Outdoor Co.", fecha="2025-05-20", inicio="2025-05-20",
             fin="indeterminado (rescisión con 30 días de aviso)", precio="SOW 1: USD 18.000 precio cerrado", ajuste="",
             plazo_pago="Net 45 días, transferencia internacional", iva="Factura E (exportación de servicios)",
             firmado_por="ambas partes (firma electrónica)", formato="PDF con firma electrónica", referencia="NOC-MSA-2025-014",
             trampa="", ruta=rel(os.path.join(K._cf(b, "X1"), K.EXTRA["msa"]))),
        dict(tipo=IDX["nda"], proveedor="", contraparte="Kunan Tech", fecha="2026-06-02", inicio="2026-06-02",
             fin="2028-06-02", precio="", ajuste="", plazo_pago="", iva="", firmado_por="ambas partes",
             formato="PDF escaneado", referencia="P-26-08", trampa="", ruta=rel(os.path.join(K._cf(b, "P9"), K.EXTRA["nda"]))),
        dict(tipo=IDX["ombu"], proveedor="", contraparte="Ferretería Industrial Ombú S.A.", fecha="2026-06-25",
             inicio="", fin="2026-07-31 (último mes del abono)", precio="", ajuste="", plazo_pago="", iva="",
             firmado_por="el cliente (sello RECIBIDO de Brote Sur)", formato="PDF escaneado", referencia="CT-R4-2022",
             trampa="", ruta=rel(os.path.join(K._cf(b, "R4"), K.EXTRA["ombu"]))),
    ]
    return rows


def all_rows():
    rows = existing_rows() + [dict(r) for r in REGISTRY]
    out = []
    for i, r in enumerate(sorted(rows, key=lambda r: (grupo(r["ruta"]), r.get("proveedor", ""), r["fecha"], r["ruta"])), 1):
        cp = r.get("contraparte", "")
        out.append({"documento": f"DOC-{i:03d}", "grupo": grupo(r["ruta"]), "tipo": r["tipo"],
                    "proveedor": r.get("proveedor", ""), "contraparte": cp, "partes": f"{BS} / {cp}" if cp else BS,
                    "fecha_documento": r["fecha"], "inicio": r.get("inicio", ""), "vencimiento": r.get("fin", ""),
                    "precio": r.get("precio", ""), "ajuste": r.get("ajuste", ""), "plazo_pago": r.get("plazo_pago", ""),
                    "iva_factura": r.get("iva", ""), "firmado_por": r.get("firmado_por", ""), "formato": r.get("formato", ""),
                    "referencia": r.get("referencia", ""), "trampa": r.get("trampa", ""),
                    "observacion": r.get("observacion", ""), "ruta": r["ruta"]})
    return out


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)


# ------------------------------------------------------------------ trap evidence from the ground truth
def recs(code):
    return sorted((r for r in REC if r["proveedor"] == code), key=lambda r: r["fecha"])


def pays(code):
    return sorted((p for p in PAG if p["proveedor"] == code), key=lambda p: p["fecha"])


def n(x):
    return D.num(Decimal(x), 2)


def trap_doc(rows):
    by_tipo = defaultdict(list)
    for r in rows:
        by_tipo[(r["proveedor"], r["tipo"])].append(r)
    L = ["# Trampas de los documentos contractuales · Brote Sur", "",
         "> Clave de respuestas. No se sube a Talonic. Cada trampa dice qué documento la contiene, qué dice el documento y "
         "qué muestran los sistemas (ARCA, Colppy, Mercado Pago), con los números de la verdad.", ""]

    # 1. over-billing (cleaning)
    from .cx_serv import LIM_AGREED, cpi
    rr = recs("S21")
    agreed = sum(Decimal(LIM_AGREED) * cpi(dd(r["fecha"]).replace(day=1)) / cpi(dt.date(2025, 1, 1)) for r in rr)
    billed = sum(money(r["neto"]) for r in rr)
    L += ["## 1. Proveedor que factura por encima de lo pactado — Limpiezas Integrales Norte (S21)", "",
          f"- **Documento:** `{by_tipo[('S21', 'Contrato de servicios de limpieza')][0]['ruta']}`",
          f"- **Pactado:** $ {D.num(LIM_AGREED, 0)} + IVA por mes desde enero de 2025, ajuste mensual por IPC.",
          f"- **Facturado:** {len(rr)} facturas A desde {rr[0]['fecha']} hasta {rr[-1]['fecha']}; la primera por $ "
          f"{n(rr[0]['neto'])} + IVA (5 % más). El 5 % se arrastra en cada ajuste.",
          f"- **Diferencia acumulada (neto, aprox.):** facturado $ {n(billed)} contra $ {n(agreed)} pactado ajustado: "
          f"$ {n(billed - agreed)} de más. Todas se pagaron por débito automático, sin observación.", ""]

    # 2. early adjustment (Diego Rodríguez)
    rr = recs("S09")
    lines = []
    prev = None
    for r in rr:
        v = money(r["neto"])
        if prev is not None and v != prev:
            lines.append(f"  - {r['fecha']}: $ {n(prev)} → $ {n(v)} ({D.num((v / prev - 1) * 100, 1)} %)")
        prev = v
    L += ["## 2. Ajuste aplicado antes de tiempo — Diego Rodríguez (S09)", "",
          f"- **Documento:** `{by_tipo[('S09', 'Contrato de locación de servicios mensual (freelancer)')][0]['ruta']}`",
          "- **Dice el contrato:** honorario mensual con revisión solo en enero, abril, julio y octubre.",
          "- **Cambios de precio en sus facturas C:**", *lines,
          "- **Lo que es correcto:** el honorario sigue al volumen de cuentas de abono; los cambios de enero, abril, julio y "
          "octubre caen en las ventanas de revisión del contrato.",
          "- **La trampa:** en septiembre de 2025 (entra Cervecería Lupular) el aumento se factura un mes antes de la "
          "revisión de octubre; el contrato dice que los cambios de cuentas entre revisiones se consideran en la revisión "
          "siguiente. No hay adenda ni mail que lo autorice.",
          "- **También fuera de ventana, pero a favor de Brote Sur:** la baja de agosto de 2026, cuando termina el abono de "
          "Ferretería Ombú.", ""]

    # 3. expired contract still paid (Paula Medina)
    rr = [r for r in recs("S05") if r["fecha"] >= "2026-01-01"]
    pp = [p for p in pays("S05") if p["fecha"] >= "2026-01-01"]
    L += ["## 3. Contrato vencido que se sigue pagando — Paula Medina (S05)", "",
          f"- **Documento:** `{by_tipo[('S05', 'Contrato de locación de servicios mensual (freelancer)')][0]['ruta']}`",
          "- **Dice el contrato:** vigencia del 01/01/2025 al 31/12/2025, sin renovación automática.",
          f"- **Después del vencimiento:** {len(rr)} facturas C de 2026 por $ {n(sum(money(r['neto']) for r in rr))} y "
          f"{len(pp)} pagos por Mercado Pago por $ {n(sum(money(p['importe']) for p in pp))}. No hay renovación firmada.", ""]

    # 4. freelancer without contract (Leandro Navarro)
    rr = recs("S10")
    L += ["## 4. Freelancer sin contrato firmado — Leandro Navarro (S10)", "",
          f"- **Facturas C:** {len(rr)}, del {rr[0]['fecha']} al {rr[-1]['fecha']}, por $ "
          f"{n(sum(money(r['neto']) for r in rr))} en total (edición de video mensual y por proyecto).",
          "- **Documentos:** solo el formulario de alta de proveedor "
          f"(`{by_tipo[('S10', 'Formulario de alta de proveedor')][0]['ruta']}`). No hay contrato marco, órdenes de trabajo "
          "ni acuerdo de confidencialidad, aunque trabaja con material de clientes bajo NDA.", ""]

    # 5. signed by one party only (Tomás Ponce)
    rr = recs("S02")
    L += ["## 5. Contrato firmado por una sola parte — Tomás Ponce (S02)", "",
          f"- **Documento:** `{by_tipo[('S02', 'Contrato marco freelancer')][0]['ruta']}` (el archivo dice \"FIRMADO\").",
          "- **La trampa:** solo tiene la firma de Brote Sur (Valeria Ponce); el bloque del prestador está vacío y no hay "
          f"rúbricas suyas. Igual se le encargaron trabajos: {len(rr)} facturas C por $ "
          f"{n(sum(money(r['neto']) for r in rr))}.", ""]

    # 6. draft vs final (accounting firm)
    L += ["## 6. Borrador y versión final con diferencias — Estudio Contable Sarmiento & Galván (S22)", "",
          f"- **Borrador:** `{by_tipo[('S22', 'Carta de honorarios - BORRADOR')][0]['ruta']}`",
          f"- **Final firmada:** `{by_tipo[('S22', 'Carta de honorarios firmada (estudio contable)')][0]['ruta']}`", "",
          "| Término | Borrador v1 (02/12/2024) | Final firmada (10/12/2024) |", "|---|---|---|",
          "| Honorario mensual | $ 900.000 + IVA | $ 950.000 + IVA |",
          "| Ajuste | trimestral | mensual por IPC |", "| Plazo de pago | 10 días | 15 días |",
          "| Tope de empleados en la liquidación de sueldos | 12 | 15 |", "",
          f"- **Lo correcto es la final:** las facturas del estudio de 2025 parten de $ {n(recs('S22')[0]['neto'])} + IVA.", ""]

    # emergent findings
    from .sistemas import SAL_2025, payroll  # noqa: F401
    f = lambda y, m: Decimal("1.065") ** ((((y - 2025) * 12 + m - 1)) // 3)
    late = [(y, m) for y in (2026,) for m in range(7, 12)]
    tot = sum(Decimal(SAL_2025["bs15"]) * f(y, m) for y, m in late)
    rent = [p for p in pays("S19") if p["fecha"][:4] == "2025" and dd(p["fecha"]).day > 10]
    L += ["## Hallazgos que surgen de los datos", "",
          "### 7. Pasantía después del máximo legal — Bruno Castro", "",
          "- **Documentos:** convenio marco con la Universidad Tres Fuentes, acuerdo individual 2025 y renovación ene–jun 2026 "
          "(en `Administración/RRHH/Pasantias`).",
          "- **La trampa:** la renovación lleva la pasantía a 18 meses, el máximo de la Ley 26.427, y vence el 30/06/2026. "
          f"Bruno sigue en la liquidación mensual de julio a noviembre de 2026 sin acuerdo vigente: $ {n(tot)} de "
          "asignación pagada fuera de convenio (riesgo de relación laboral encubierta).", "",
          "### 8. Seguro de caución sin endoso de actualización — oficina Gorriti", "",
          "- **Documentos:** póliza 01-118.442 de Caución Austral Seguros (suma asegurada fija de 2024) y nota del locador del "
          "22/12/2025, que reclama el endoso.",
          "- **La trampa:** el contrato de locación exige mantener la garantía actualizada; no hay ningún endoso en 2025 ni 2026.", "",
          "### 9. Alquiler pagado después del día 10 — Raúl Benegas (S19)", "",
          "- **Dice el contrato:** pago del 1 al 10 de cada mes; la mora es automática y devenga interés.",
          f"- **Pagos de 2025 fuera de término:** {len(rent)} — "
          + ", ".join(f"{MESES[dd(p['fecha']).month - 1]} ({dd(p['fecha']).strftime('%d/%m')})" for p in rent) + ".",
          "- El locador no facturó intereses, pero lo menciona en su nota de diciembre de 2025.", ""]
    return "\n".join(L) + "\n"


def run():
    rows = all_rows()
    write_csv(os.path.join(V, "contratos_documentos.csv"), rows)
    prov = [r for r in rows if r["grupo"] in ("Proveedores", "Oficina", "Seguros")]
    write_csv(os.path.join(V, "contratos_proveedores.csv"), prov)
    open(os.path.join(CTRL, "trampas_contratos.md"), "w", encoding="utf-8").write(trap_doc(rows))
    return len(rows), len(prov)
