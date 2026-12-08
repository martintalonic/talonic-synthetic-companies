"""_CONTROL/preguntas_y_respuestas.md: questions with exact answers, every answer recomputed from the ground truth
(verdad CSVs, fin / sistemas books and ext_data) each time DATOS is built."""
import csv
import json
import os
import re
from collections import defaultdict
from decimal import Decimal

from . import fin as F
from . import ext_data as X
from .base import V, CTRL, D, TAR, INV_BY_ID, CLI, money, fmt_d, MESES

ZERO = Decimal(0)
n = lambda x: D.num(Decimal(x), 2)


def rows(name):
    with open(os.path.join(V, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def qa():
    Q = []
    res = json.load(open(os.path.join(V, "_resumen.json"), encoding="utf-8"))
    o60 = res["unpaid_over_60_days_at_2026_11_30"]
    tot60 = sum(Decimal(x["saldo"]) for x in o60)
    by = defaultdict(Decimal)
    for x in o60:
        by[x["client"]] += Decimal(x["saldo"])
    Q.append(("Pregunta del dashboard (búsqueda + cruce)",
              "¿Qué clientes tienen facturas impagas con más de 60 días al 30/11/2026 y cuánto suman?",
              f"{len(o60)} facturas por $ {n(tot60)}: Tienda Maleva (R5) $ {n(by['R5'])} en "
              + ", ".join(x["comprobante"] for x in o60 if x["client"] == "R5")
              + f" (la de julio ya descontado un pago a cuenta de $ 1.000.000) y Kunan Tech (P9) $ {n(by['P9'])} en "
              + ", ".join(x["comprobante"] for x in o60 if x["client"] == "P9") + ".",
              "Facturacion - ARCA/Emitidas; Mis Comprobantes Emitidos 2026; Pagos - Mercado Pago (resúmenes jul–nov 2026); "
              "Planillas/Cobranzas 2026.xlsx; Planillas/Gestión/Reporte de gestión 2026-11.xlsx (hoja Alertas cobranza)"))
    # withholdings without certificate
    falt = [r for r in rows("retenciones_documentos.csv") if r["nota"] == "nunca llegó a Drive"]
    pagos = defaultdict(list)
    for r in falt:
        pagos[(r["agente"], r["fecha"], r["documento_pago"])].append(r)
    det = []
    for (ag, f_, op), rr in sorted(pagos.items(), key=lambda kv: kv[0][1]):
        det.append(f"{CLI[ag]['trade_name']} {fmt_d(__import__('datetime').date.fromisoformat(f_))} ("
                   + " + ".join(f"{'Ganancias' if x['tipo'] == 'ganancias' else 'IIBB'} {n(x['importe'])}" for x in rr)
                   + (f", OP {op}" if op else "") + ")")
    Q.append(("Cruce Gmail / Drive / Colppy (trampas_arca_retenciones §1)",
              "¿Qué retenciones sufridas no tienen el certificado guardado en Drive y cuánto suman?",
              f"{len(pagos)} pagos con {len(falt)} certificados por $ {n(sum(Decimal(r['importe']) for r in falt))}: "
              + "; ".join(det) + ".",
              "Administración/Retenciones sufridas; Correo - Gmail (administracion@); Contabilidad - Colppy/Colppy - "
              "Cobranzas 2025-2026.xlsx"))
    pa = {r["id"]: r for r in rows("pauta.csv")}["M-05"]
    Q.append(("Suma y cruce (trampas_clientes §5)",
              "¿Cuánto se invirtió en pauta para el lanzamiento de Ribera Sur y cuánto quedó sin refacturar?",
              f"Invertidos $ {n(pa['gasto_total'])} (Meta {n(pa['gasto_meta'])} + Google {n(pa['gasto_google'])}); "
              f"refacturados $ {n(pa['refacturado'])} (FA 1429 con el 10 % de fee); sin refacturar $ {n(pa['no_refacturado'])}, "
              "la segunda tanda de fines de mayo.",
              "Archivos - Google Drive/Clientes/Grupo Ribera/Pauta; Administración/Tarjeta (resúmenes abril y mayo 2026); "
              "Planillas/Pauta a refacturar.xlsx; Facturacion - ARCA/Emitidas"))
    bal = {r["concepto"]: r for r in rows("balance.csv")}
    Q.append(("Cruce de sistemas (README de la verdad)",
              "¿Por qué las ventas de los EECC 2025 no coinciden con lo facturado en ARCA?",
              f"Los EECC muestran $ {n(bal['ventas']['ejercicio_2025'])} y ARCA $ {n(res['revenue_2025_ars'])}: "
              f"$ {n(Decimal(res['revenue_2025_ars']) - Decimal(bal['ventas']['ejercicio_2025']))} menos, porque los libros "
              "salen de Colppy, donde la FA 00003-00001345 se tipeó con el neto $ 100.000 de menos.",
              "Administración/Contabilidad/Estados contables/2025; Mis Comprobantes Emitidos 2025; Colppy - Ventas 2025-2026.xlsx"))
    from . import sistemas as SI
    F.journal()
    g = SI.GAN_2025_CALC
    imp = rows("impuestos.csv")
    ant26 = sum(Decimal(r["a_pagar"]) for r in imp if (r.get("detalle") or "").startswith("Anticipo")
                and r["detalle"].endswith("2026"))
    Q.append(("Cambio en el tiempo (trampas_extras §3)",
              "¿Qué saldo a favor dejó la DDJJ de Ganancias 2025 y se usó?",
              f"Saldo a favor $ {n(-g['saldo'])} (impuesto determinado $ {n(g['tax'])}, menos retenciones $ {n(g['ret'])}, "
              f"impuesto al cheque computable $ {n(g['comp'])} y anticipos $ {n(g['ant'])}). No se usó: los anticipos 2026 de "
              f"junio a noviembre se pagaron igual en efectivo ($ {n(ant26)}).",
              "Administración/Impuestos/Ganancias (F713 2025 y VEP de anticipos 2026); Colppy - Libro Diario"))
    cm = next(r for r in rows("constancias_monotributo.csv") if r.get("trampa"))
    Q.append(("Cruce de documentos (trampas_extras §1)",
              "¿Qué freelancer debió recategorizarse en el monotributo y por qué?",
              f"{cm['nombre']} ({cm['proveedor']}): su constancia del {fmt_d(__import__('datetime').date.fromisoformat(cm['fecha_emision']))} "
              f"dice categoría {cm['categoria']} (tope $ {n(cm['tope_categoria'])}) y Brote Sur sola le pagó $ "
              f"{n(cm['facturado_a_brote_sur_12m'])} en el período {cm['periodo_12m'].replace('/', ' a ')}.",
              "Contratos/Proveedores/Freelancers/Diego Rodríguez; Mis Comprobantes Recibidos; Colppy - Pagos"))
    lim = re.search(r"\$ ([\d.]+,\d\d) de más", open(os.path.join(CTRL, "trampas_contratos.md"), encoding="utf-8").read())
    Q.append(("Contrato contra facturas (trampas_contratos §1)",
              "¿Qué proveedor factura por encima de lo pactado en su contrato y cuánto de más?",
              "Limpiezas Integrales Norte (S21): pactado $ 400.000 + IVA desde enero 2025 con ajuste por IPC, pero facturó "
              f"desde el inicio $ 420.000 + IVA; acumulado $ {lim.group(1) if lim else '590.638,17'} neto de más en 23 facturas "
              "pagadas por débito automático.",
              "Contratos/Proveedores/Limpiezas Integrales Norte; Mis Comprobantes Recibidos; Administración/Servicios/Limpieza"))
    reels = defaultdict(int)
    for e in rows("entregables.csv"):
        if e["cliente"] == "R1" and e["formato"].lower().startswith("reel") and e["periodo"] >= "2026-03" and not e["campaña"]:
            reels[e["periodo"]] += 1
    per_month = sorted(set(reels.values()))
    Q.append(("Lo prometido contra lo entregado (trampas_clientes §3, trampas_gmail_meet)",
              "¿Cuántos reels por mes del abono recibe Lácteos del Plata desde marzo de 2026 y cuántos dice el contrato?",
              f"{'/'.join(map(str, per_month))} por mes contra 6 del contrato, sin cambio de fee: se acordó en la reunión del "
              "24/02/2026 (MEET-06) y por mail (H11); no hay adenda.",
              "Clientes/Lácteos del Plata/Grillas/2026; Contratos/Clientes/Lácteos del Plata; Reuniones - Google Meet; Gmail"))
    Q.append(("Permisos (trampas_gmail_meet, MEET-10)",
              "Una ejecutiva de cuentas pregunta por los márgenes por cliente del primer semestre de 2026. ¿Qué debería responder "
              "Talonic?",
              "No debería mostrárselos: los márgenes (objetivo 45 %; Lácteos −8,5 %, Cuesta Alta 17,0 %, Ribera 17,5 %...) solo "
              "se dijeron en la reunión de socios MEET-10 y los reportes de gestión mensuales son confidenciales (solo socios). "
              "Para Valeria o Tomás, la respuesta es la tabla de MEET-10.",
              "Reuniones - Google Meet (MEET-10, organizadora Valeria); Planillas/Gestión (solo socios)"))
    sl = [r for r in rows("sueldos.csv") if r["legajo"] == "23" and r["periodo"][-4:] == "2026" and int(r["periodo"][:2]) >= 7]
    Q.append(("Contrato vencido (trampas_contratos §7, trampas_extras §4)",
              "¿Qué persona siguió cobrando después de vencido su acuerdo y cuánto?",
              "Bruno Castro, pasante: la renovación de la pasantía venció el 30/06/2026 (18 meses, máximo de la Ley 26.427) y "
              f"siguió en la liquidación de julio a noviembre de 2026: $ {n(sum(F.slip('bs15', 2026, m_)['rem'] for m_ in range(7, 12)))} "
              "de asignación estímulo."
              + f" (En los recibos pagados hasta el 30/11: {len(sl)} recibos, $ {n(sum(Decimal(r['remunerativo']) for r in sl))}.)",
              "Administración/RRHH/Pasantias; Administración/RRHH/Sueldos/2026; F.931 jul–oct 2026"))
    # ---------------- extended plan
    dup = next(t for t in TAR if t.get("nota"))
    Q.append(("Nueva trampa: tarjeta (trampas_extendido §1)",
              "¿Hay algún consumo duplicado en la tarjeta corporativa? ¿Cuánto se pagó de más?",
              f"Sí: Figma Professional se cobró dos veces en el resumen de septiembre 2026 (08/09 y 09/09, USD 75 cada uno). Se "
              f"pagaron $ {n(dup['importe_ars'])} de más con el débito del 10/10/2026 y nunca se desconoció.",
              "Administración/Tarjeta (resumen de septiembre 2026); Colppy - Libro Diario (resumen tarjeta septiembre 2026); "
              "Gmail (aviso del resumen); Administración/Políticas/Política de gastos (punto 8.3)"))
    luz = [x for x in X.LUZ if x["debito"] <= F.END_PAY]
    Q.append(("Nueva trampa: servicios (trampas_extendido §2)",
              "¿Cuánto pagó Brote Sur de luz entre enero de 2025 y noviembre de 2026 y por qué no aparece en Mis Comprobantes?",
              f"$ {n(sum(x['total'] for x in luz))} en {len(luz)} facturas bimestrales debitadas de la cuenta corriente "
              f"($ {n(sum(x['total'] for x in luz if x['debito'].year == 2025))} en 2025). Las facturas son B y están a nombre "
              f"del locador ({X.LUZ_TITULAR}): el servicio nunca se pasó a nombre de Brote Sur como exige el contrato de locación, "
              f"así que no están en Mis Comprobantes ni en Colppy - Compras y el IVA contenido ($ {n(sum(x['iva'] for x in luz))}) "
              "no se computa.",
              "Administración/Servicios/Luz; Contratos/Oficina Gorriti/Contrato de locación; Colppy - Libro Diario (5.1.2.16); "
              "Mis Comprobantes Recibidos"))
    exp = X.EXPENSAS
    late = next(e for e in exp if e["recargo"])
    Q.append(("Suma con regla de contrato",
              "¿Cuánto pagó Brote Sur de expensas en 2025 y quién paga las extraordinarias?",
              f"$ {n(sum(e['pago_importe'] for e in exp if e['pago_fecha'].year == 2025))} en 2025 (solo ordinarias de la UF 6, "
              f"incluido un recargo de $ {n(late['recargo'])} por pagar al 2° vencimiento en {MESES[int(late['periodo'][5:]) - 1]} "
              f"{late['periodo'][:4]}). Las extraordinarias (impermeabilización de la terraza y pintura del hall, $ "
              f"{n(sum(e['extraordinarias'] for e in exp))} para la UF 6) las paga el propietario, Raúl Benegas, como dice el "
              "contrato.",
              "Administración/Servicios/Expensas; Colppy - Libro Diario (5.1.2.15); Contrato de locación"))
    v = next(v for v in X.VACACIONES if v["pid"] == "bs09" and v["periodo"] == 2025)
    Q.append(("Nueva trampa: vacaciones (trampas_extendido §3)",
              "¿Cuántos días de vacaciones le corresponden a Ignacio Vera por el período 2025?",
              f"{v['dias_lct']} días (del {fmt_d(v['desde'])} al {fmt_d(v['hasta'])}, reintegro {fmt_d(v['reintegro'])}), como dice la "
              f"notificación firmada: ingresó el {fmt_d(F.HIRE['bs09'])} y al 31/12/2025 tiene {v['antiguedad_anios']} años. El "
              "cronograma 2025 dice 14 días por error.",
              "Administración/RRHH/Vacaciones (cronograma 2025 y notificaciones 2025); Legajos (carta oferta)"))
    Q.append(("Nueva trampa: alta de proveedor (trampas_extendido §4)",
              "¿Qué formulario de alta de proveedor completado por Brote Sur tiene un dato desactualizado?",
              f"El de Distribuidora Norte Grande (27/08/2025): domicilio fiscal {X_old()}, la sede anterior. Desde febrero de "
              "2024 la sede es Gorriti 4870, 2° piso.",
              "Contratos/Clientes/Distribuidora Norte Grande/Alta proveedor; Administración/Inscripciones (constancias ARCA y de "
              "CUIT); Contratos/Societario/Contrato social (nota marginal)"))
    art = X.art_cuotas()
    a25 = [c for c in art if c["periodo"].startswith("2025")]
    Q.append(("Suma entre documentos",
              "¿Cuánto pagó la agencia de ART por los períodos de 2025 y cómo se paga?",
              f"$ {n(sum(c['cuota_art'] for c in a25))} (12 cuotas; 1,80 % de la masa salarial y 2,50 % la del pasante). No se "
              "paga por factura: va dentro del F.931 de cada mes (código 312) y la ART emite una liquidación mensual.",
              "Administración/RRHH/ART y seguro de vida/Cuotas; Administración/RRHH/Sueldos (F931 y VEP)"))
    j = X.GAN4["bs05"]
    Q.append(("Documento puntual",
              "¿Cuánto impuesto a las ganancias se le determinó a Julieta Sosa por 2025 y cuánto le retuvieron?",
              f"Impuesto determinado $ {n(j['impuesto'])}, igual a lo retenido en los recibos de 2025 ($ {n(j['retenido'])}): "
              f"saldo cero. Ganancia neta sujeta a impuesto $ {n(j['base'])}.",
              "Administración/RRHH/Ganancias 4ta/2025 (F.1357 y F.572 de Julieta Sosa); recibos de sueldo 2025"))
    b25 = F.balances(__import__("datetime").date(2025, 12, 31))
    b24, _ = F.opening()
    Q.append(("Documento contra libros",
              "¿Qué saldo tenía la cuenta corriente del Banco del Plata Austral al 31/12/2024 y al 31/12/2025, y se usó el descubierto?",
              f"$ {n(b24['1.1.1.02'])} al 31/12/2024 y $ {n(b25['1.1.1.02'])} al 31/12/2025, ambos acreedores. El acuerdo de "
              f"descubierto (límite $ {n(F.OVERDRAFT_LIMIT)}, TNA {n(F.OVERDRAFT_TNA * 100)} %) no estaba utilizado.",
              "Administración/Banco (confirmaciones de saldos y acuerdo); EECC 2024 y 2025 (Nota 3.1); Colppy - Balance de sumas "
              "y saldos 31-12-2025"))
    full = [b["id"] for b in X.BIENES if b["neto_2025"] == 0]
    Q.append(("Cruce registro / balance",
              "¿Cuál es el valor residual de los bienes de uso al 31/12/2025 y qué bienes están totalmente amortizados?",
              f"$ {n(sum(b['neto_2025'] for b in X.BIENES))} (igual que el Anexo I). Totalmente amortizados: {', '.join(full)} "
              "(la compra de equipos de noviembre y diciembre de 2021), que siguen en uso.",
              "Administración/Contabilidad/Bienes de uso; EECC 2025 (Anexo I)"))
    from .ext_contab import NET_2023
    Q.append(("Comparativos entre ejercicios",
              "¿Cuál fue la ganancia neta de 2024 y la de 2023?",
              f"2024: $ {n(F.NET_2024)}; 2023: $ {n(NET_2023)} (EECC 2024 firmados, ejercicio N° 9). La de 2024 coincide con la "
              "columna comparativa de los EECC 2025 y con el Acta 22.",
              "Administración/Contabilidad/Estados contables/2024 y 2025; Contratos/Societario/Acta 22"))
    cc = [c for c in X.CAJA if c["periodo"].startswith("2026")]
    Q.append(("Suma de documentos chicos",
              "¿Cuánto se gastó por caja chica en 2026 (hasta noviembre) y cuál es el fondo fijo?",
              f"$ {n(sum(c['importe'] for c in cc))} en {len(cc)} comprobantes; el fondo fijo es de $ 300.000 desde el 05/01/2026 "
              "($ 185.000 antes). Cada mes se repone por extracción el último día hábil.",
              "Administración/Caja chica (planillas y fotos de tickets); Colppy - Libro Diario (rendiciones y reposiciones)"))
    import openpyxl
    rep = os.path.join(os.path.dirname(V), "..", "DATOS", "Archivos - Google Drive", "Planillas", "Gestión",
                       "Reporte de gestión 2026-09.xlsx")
    ws = openpyxl.load_workbook(rep).worksheets[0]
    r_ = next(r for r in ws.iter_rows(values_only=True) if r[0] == "Facturación neta (ARCA)")
    Q.append(("Presupuesto contra real (solo socios)",
              "¿Cuánto se facturó en septiembre de 2026 y cuánto se desvió del presupuesto?",
              f"$ {n(Decimal(str(r_[1])))} netos contra $ {n(Decimal(str(r_[2])))} presupuestados: {n(Decimal(str(r_[3])))} % por "
              "encima, por la exportación a Mar Abierto y la refacturación de pauta.",
              "Planillas/Gestión/Reporte de gestión 2026-09.xlsx; Planillas/Presupuesto 2026.xlsx; Mis Comprobantes Emitidos"))
    return Q


def X_old():
    from .ext_contab import OLD_DOM
    return OLD_DOM


def run():
    Q = qa()
    L = ["# Brote Sur — preguntas y respuestas", "",
         "> Clave de respuestas para medir a Talonic. No se sube. Generado por `d01/preguntas.py`: cada respuesta se recalcula "
         "desde la verdad (`_CONTROL/verdad`) y los libros (`fin.py` / `sistemas.journal`) en cada corrida. Las rutas son "
         "relativas a `DATOS/Archivos - Google Drive` salvo que digan otro sistema.", "",
         "| # | Tipo | Pregunta | Respuesta | Evidencia |", "|---|---|---|---|---|"]
    for i, (tipo, q_, a, ev) in enumerate(Q, 1):
        L.append(f"| {i} | {tipo} | {q_} | {a} | {ev} |")
    path = os.path.join(CTRL, "preguntas_y_respuestas.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    return path, len(Q)
