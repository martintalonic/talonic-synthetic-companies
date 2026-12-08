"""Runner for the extended plan (ficha §11): builds every new document, writes the new ground-truth tables to
_CONTROL/verdad and _CONTROL/trampas_extendido.md. Runs after the rest of DATOS (it copies the rent invoices from ARCA and
writes into Administración/Contabilidad, which extras.run rebuilds)."""
import csv
import os
from decimal import Decimal

from . import fin as F
from . import ext_data as X
from . import ext_contab, ext_rrhh, ext_admin, ext_politicas, ext_com
from . import eecc as EE
from .base import V, CTRL, D, TAR, REC, ORG, money, fmt_d, MESES

ZERO = Decimal(0)


def write_csv(name, rows_):
    keys = []
    for r in rows_:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(os.path.join(V, name), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        for r in rows_:
            w.writerow({k: ("" if r.get(k) is None else (r[k].isoformat() if hasattr(r[k], "isoformat") else r[k]))
                        for k in keys})
    return len(rows_)


def truth_tables():
    n = {}
    n["expensas"] = write_csv("expensas.csv", [
        dict(periodo=e["periodo"], gastos_de=e["gastos_de"], emision=e["emision"], vto1=e["vto1"], vto2=e["vto2"],
             total_consorcio=e["total_consorcio"], coeficiente_pct=e["coef"], ordinarias=e["ordinarias"],
             extraordinarias_propietario=e["extraordinarias"], extra_concepto=e["extra_concepto"], recargo=e["recargo"],
             pago_fecha=e["pago_fecha"], pago_importe=e["pago_importe"], cuenta="5.1.2.15", pagado_desde="banco")
        for e in X.EXPENSAS])
    n["luz"] = write_csv("luz.csv", [
        dict(factura=x["factura"], tipo="Factura B", titular=X.LUZ_TITULAR, cliente=X.LUZ_CLIENTE, emision=x["emision"],
             vto=x["vto"], desde=x["desde"], hasta=x["hasta"], kwh=x["kwh"], cargo_fijo=x["cargo_fijo"],
             cargo_variable=x["cargo_variable"], iva_contenido=x["iva"], contrib_municipal=x["contrib_municipal"],
             ley_23681=x["ley_23681"], total=x["total"], debito=x["debito"],
             en_libros=x["debito"] <= F.END_PAY, en_mis_comprobantes=False, cuenta="5.1.2.16",
             trampa="servicio a nombre del locador (Raúl Benegas): sin crédito fiscal, no figura en Mis Comprobantes")
        for x in X.LUZ])
    n["caja_chica"] = write_csv("caja_chica.csv", [
        dict(id=c["id"], periodo=c["periodo"], fecha=c["fecha"], comercio=c["comercio"], comprobante=c["comprobante"],
             categoria=c["categoria"], cuenta=c["cuenta"], detalle=c["detalle"], importe=c["importe"],
             responsable=ORG[c["responsable"]]["name"], sin_comprobante=c["sin_comprobante"],
             rendicion=X.rendicion_date(*map(int, c["periodo"].split("-"))))
        for c in X.CAJA])
    n["bienes_de_uso"] = write_csv("bienes_de_uso.csv", [dict((k, v) for k, v in b.items() if k != "proveedor_key")
                                                         for b in X.BIENES])
    n["art_cuotas"] = write_csv("art_cuotas.csv", X.art_cuotas())
    n["vacaciones"] = write_csv("vacaciones.csv", [
        dict(periodo=v["periodo"], legajo=v["legajo"], empleado=v["empleado"], ingreso=v["ingreso"],
             antiguedad_anios=v["antiguedad_anios"], dias_lct=v["dias_lct"], bloque=v["bloque"], bloques=v["bloques"],
             desde=v["desde"], hasta=v["hasta"], reintegro=v["reintegro"], dias_bloque=v["dias_bloque"],
             notificacion=v["notificacion"], notificada_al_snapshot=v["notificacion"] <= X.VAC_SNAPSHOT,
             dias_en_cronograma=v["dias_cronograma"],
             trampa="el cronograma muestra 14 días (los de 2024); por antigüedad corresponden 21" if
             (v["legajo"] == F.LEGAJO[X.VAC_TRAP[0]] and v["periodo"] == X.VAC_TRAP[1]) else "")
        for v in X.VACACIONES])
    n["licencias_medicas"] = write_csv("licencias_medicas.csv", X.LICENCIAS)
    n["ganancias_4ta"] = write_csv("ganancias_4ta.csv", [
        dict(periodo_fiscal=2025, legajo=g["legajo"], empleado=g["empleado"], remuneracion_bruta=g["rem"], sac=g["sac"],
             aportes_jub_pami=g["jub"] + g["pami"], obra_social=g["os"], sindicales=g["sind"], ganancia_neta=g["neta"] -
             sum(i[3] for i in g["f572"]), gni=g["gni"], deduccion_especial=g["de"], conyuge=g["conyuge"],
             hijos=g["hijos"], deduccion_hijos=g["hijos_imp"],
             deducciones_f572=" | ".join(f"{i[1]}: {i[3]}" for i in g["f572"]), total_f572=g["deducciones_generales"],
             ganancia_sujeta=g["base"], impuesto_determinado=g["impuesto"], retenido=g["retenido"], saldo=g["saldo"])
        for g in X.GAN4.values()])
    tar = [t for t in TAR if t.get("nota")]
    n["extendido_documentos"] = write_csv("extendido_documentos.csv", ext_contab.DOCS)
    return n, tar


def trampas_md(tar):
    dup = tar[0]
    luz_tot = sum(x["total"] for x in X.LUZ if x["debito"] <= F.END_PAY)
    luz_iva = sum(x["iva"] for x in X.LUZ if x["debito"] <= F.END_PAY)
    luz25 = sum(x["total"] for x in X.LUZ if x["debito"].year == 2025)
    exp25 = sum(e["pago_importe"] for e in X.EXPENSAS if e["pago_fecha"].year == 2025)
    exp_all = sum(e["pago_importe"] for e in X.EXPENSAS)
    extra = sum(e["extraordinarias"] for e in X.EXPENSAS)
    late = next(e for e in X.EXPENSAS if e["recargo"])
    cc25 = sum(c["importe"] for c in X.CAJA if c["periodo"].startswith("2025"))
    cc26 = sum(c["importe"] for c in X.CAJA if c["periodo"].startswith("2026"))
    vales = [c for c in X.CAJA if c["sin_comprobante"]]
    v_ig = next(v for v in X.VACACIONES if v["pid"] == "bs09" and v["periodo"] == 2025)
    art25 = sum(c["cuota_art"] for c in X.art_cuotas() if c["periodo"].startswith("2025"))
    n = lambda x: D.num(Decimal(x), 2)
    c = F.cierre_2025()
    L = ["# Brote Sur — trampas y datos del plan extendido (ficha §11)", "",
         "Generado por `d01/ext_run.py`. Los documentos salen de `d01/ext_contab.py`, `ext_rrhh.py`, `ext_admin.py`, "
         "`ext_politicas.py` y `ext_com.py`; la verdad nueva, de `d01/ext_data.py` (tablas `expensas.csv`, `luz.csv`, "
         "`caja_chica.csv`, `bienes_de_uso.csv`, `art_cuotas.csv`, `vacaciones.csv`, `licencias_medicas.csv`, "
         "`ganancias_4ta.csv` y `extendido_documentos.csv`, con una fila por archivo).", "",
         "## 1. Figma cobrado dos veces en la tarjeta (septiembre 2026)", "",
         f"- **Dónde se ve:** `Administración/Tarjeta/` (resumen de septiembre 2026): «FIGMA MONTHLY USD 75,00» el 08/09 y otra vez "
         f"el 09/09. Está también en el aviso del resumen en Gmail (saldo a pagar) y en el asiento «Resumen tarjeta corporativa "
         f"septiembre 2026» del Libro Diario de Colppy (cuenta 5.1.2.05).",
         f"- **La trampa:** es la misma suscripción mensual facturada dos veces. Nadie la desconoció ante el banco (la Política de "
         f"gastos v2, punto 8.3, da 30 días) y se pagó con el débito del 10/10/2026. Importe pagado de más: **$ "
         f"{n(dup['importe_ars'])}** (USD 75).",
         "- **Lectura ingenua:** tomar todos los consumos de software como suscripciones normales del mes.", "",
         "## 2. La luz de la oficina sigue a nombre del locador", "",
         f"- **Dónde se ve:** `Administración/Servicios/Luz/` (12 facturas B bimestrales de {X.DISTRIB['name']}, titular "
         f"**{X.LUZ_TITULAR}**, cliente {X.LUZ_CLIENTE}). Se debitan de la cuenta corriente de Brote Sur (Libro Diario, cuenta "
         "5.1.2.16 «Energía eléctrica»).",
         "- **La trampa:** el contrato de locación (cláusula «Expensas, servicios e impuestos») obliga a la locataria a pasar los "
         "servicios a su nombre dentro de los 30 días; nunca se hizo. Por eso las facturas **no están en Mis Comprobantes "
         "Recibidos ni en Colppy - Compras**, y el IVA que contienen no se computa como crédito fiscal.",
         f"- **Cifras:** 11 facturas debitadas hasta el 30/11/2026 por $ {n(luz_tot)} (IVA contenido no computable $ "
         f"{n(luz_iva)}); en 2025, $ {n(luz25)}. La de noviembre 2026 vence en diciembre.",
         "- **Lectura ingenua:** buscar la luz en Mis Comprobantes y concluir que la agencia no paga electricidad, o creer que "
         "el gasto tiene crédito fiscal.", "",
         "## 3. Cronograma de vacaciones 2025 con los días de Ignacio Vera mal cargados", "",
         f"- **Dónde se ve:** `Administración/RRHH/Vacaciones/Cronograma vacaciones 2025.xlsx` dice **14 días**; la notificación "
         f"firmada (`Notificaciones/2025/`) dice **{v_ig['dias_lct']} días**, del {fmt_d(v_ig['desde'])} al {fmt_d(v_ig['hasta'])}.",
         f"- **Respuesta correcta:** {v_ig['dias_lct']} días. Ingresó el {fmt_d(F.HIRE['bs09'])}: al 31/12/2025 tiene "
         f"{v_ig['antiguedad_anios']} años de antigüedad, y la LCT (art. 150) da 21 días de 5 a 10 años. El cronograma copió "
         "los 14 días de 2024.",
         "- **Lectura ingenua:** tomar la planilla como fuente de verdad.", "",
         "## 4. Alta de proveedor en Norte Grande con la dirección vieja", "",
         "- **Dónde se ve:** `Contratos/Clientes/Distribuidora Norte Grande/Alta proveedor/Ficha alta proveedor Norte Grande.pdf` "
         f"(27/08/2025) informa como domicilio fiscal **{ext_com.OLD_DOM}**.",
         "- **La trampa:** es la sede anterior. Desde febrero de 2024 la sede es Gorriti 4870, 2° piso (nota marginal del contrato "
         "social, constancia de inscripción ARCA, constancia de CUIT y todas las facturas). Julieta completó la ficha con un "
         "modelo viejo; los otros cuatro formularios están bien.",
         "- **Lectura ingenua:** tomar cualquier formulario como dato maestro de la agencia.", "",
         "## 5. Datos para validar (no son trampas)", "",
         f"- **Expensas (UF 6, coeficiente {n(X.CONSORCIO['coef'])} %):** 23 liquidaciones (ene-2025 a nov-2026); Brote Sur paga "
         f"solo las ordinarias por transferencia desde el banco: $ {n(exp25)} en 2025 y $ {n(exp_all)} en total. Las "
         f"extraordinarias (impermeabilización 2025 y pintura 2026, $ {n(extra)} para la UF 6) las paga el propietario. En "
         f"{late['periodo']} se pagó al 2° vencimiento con un recargo de $ {n(late['recargo'])}.",
         f"- **Caja chica:** fondo fijo $ 185.000 hasta 2025 y $ 300.000 desde el 05/01/2026; {len(X.CAJA)} comprobantes "
         f"(fotos y escaneos en `Caja chica/aaaa-mm`), rendidos el último día hábil de cada mes y repuestos desde el banco el "
         f"mismo día: $ {n(cc25)} en 2025 y $ {n(cc26)} en 2026. Vales sin comprobante: "
         + ", ".join(f"{v['id']} ({v['periodo']}, $ {n(v['importe'])})" for v in vales) + ".",
         f"- **ART:** la cuota es el código 312 del F.931 de cada período (1,80 % de la masa salarial de los empleados y 2,50 % "
         f"de la del pasante). Cuotas de los períodos 2025: $ {n(art25)}. El seguro de vida obligatorio es el código 028.",
         "- **Ganancias 4ta 2025:** en los 11 F.1357 el impuesto determinado es igual a lo retenido en los recibos (saldo cero); "
         "solo Carolina Méndez, Julieta Sosa y Rocío Benítez tuvieron retenciones. Las deducciones de los F.572 web (prepaga, "
         "alquiler, seguro de vida, honorarios médicos) explican por qué el resto no tributa.",
         "- **Bienes de uso:** el registro suma $ 21.430.000 de valor de origen (16.450.000 en equipos y 4.980.000 en muebles), "
         "amortización acumulada al 31/12/2024 $ 14.164.000, amortización 2025 $ 3.788.000 y valor residual al 31/12/2025 $ "
         "3.478.000, igual que el Anexo I. Sin altas desde 2023; las 13 facturas de compra son de 2019 a 2023.",
         "- **EECC 2024 firmados:** cifras 2024 iguales a las comparativas de los EECC 2025; comparativos 2023 del papel de "
         "trabajo del estudio. Informe del auditor del 04/04/2025 y legalización del CPCECABA del 10/04/2025.",
         f"- **EECC 2025 (después del plan extendido):** las expensas, la luz y la caja chica entraron en los libros, así que "
         f"cambiaron el resultado 2025 y el impuesto a las ganancias: resultado antes de impuesto $ {n(c['pre'])}, impuesto $ "
         f"{n(c['gan'])}, ganancia neta $ {n(c['net'])}, activo $ {n(EE.bal25()['activo'])}, patrimonio neto $ {n(c['pn'])}. "
         "La columna "
         "2024 no cambió.",
         ]
    path = os.path.join(CTRL, "trampas_extendido.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    return path


def run(samples=False):
    out = []
    for mod in (ext_contab, ext_rrhh, ext_admin, ext_politicas, ext_com):
        out += mod.run(samples=samples)
    if samples:
        return {"archivos": len(out)}
    n, tar = truth_tables()
    trampas_md(tar)
    from . import preguntas
    preguntas.run()
    return {"archivos": len(out), "tablas": n}
