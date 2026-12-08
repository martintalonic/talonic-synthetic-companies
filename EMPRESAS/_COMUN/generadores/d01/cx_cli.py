"""Client-side contractual documents: amendment (Cuesta Alta extra reel), fee adjustment notes, purchase orders (Lácteos
del Plata, Grupo Ribera), accepted project quotes, renewal notes and the Ombú August invoice claim and reply."""
import datetime as dt
import os
from decimal import Decimal

from reportlab.lib import colors
from reportlab.platypus import Spacer, PageBreak, Table, TableStyle, KeepTogether

from .base import D, CLI, CLI_DOM, CONT, ABON, PROY, PROP, PEOPLE, INV_BY_ID, CUIT, MESES, dd, money, R
from .contratos import J, esc, grid, letras, pesos, dni, VALERIA_DNI, STAMP_BS, SIGNER, _ombu_page
from .cx_base import short
from .cx_base import (CX, BS_HEAD, BS_DOM, BS_VALERIA, party, contract_story, initials_for, page_fn, emit, ars, dnum,
                      en_dias, letterhead, bs_letterhead, sig_block, q0, add_months)
from .cx_serv import H, HV, HVB, HVT, hv_grid, cpi

mm = D.mm
CLI_DIR = os.path.join(CX, "Clientes")
JULIETA = party("Por Brote Sur Comunicación S.R.L.", "Julieta Sosa", dni_=dni("Julieta Sosa"),
                caracter="Directora de cuentas — apoderada (esc. N° 45/2023)", company="BROTE SUR COMUNICACIÓN S.R.L.",
                stamp=STAMP_BS)


def cfolder(code):
    return os.path.join(CLI_DIR, D.fname(CLI[code]["trade_name"]))


def fee_rows(code):
    out, prev = [], None
    for a in ABON:
        if a["client"] == code and a["fee_net_ars"] != prev:
            out.append(a)
            prev = a["fee_net_ars"]
    return out


def ym(s):
    y, m = s.split("-")
    return dt.date(int(y), int(m), 1)


# ================================================================== Cuesta Alta amendment (extra reel)
def adenda_r2_story():
    d = dt.date(2026, 1, 15)
    cl = CLI["R2"]
    signer, role, power = SIGNER["R2"]
    intro = (f"En la Ciudad Autónoma de Buenos Aires, {en_dias(d)}, entre <b>{esc(cl['legal_name'].upper())}</b>, CUIT "
             f"{cl['cuit']}, con domicilio en {esc(CLI_DOM['R2'])}, representada por {esc(signer)}, en su carácter de "
             f"{esc(role)}, {esc(power)} (\"EL CLIENTE\"), y {BS_HEAD}, representada por su socia gerente, Valeria Ponce, DNI "
             f"{VALERIA_DNI} (\"LA AGENCIA\"), en relación con el contrato de locación de servicios N° CT-R2-2025 suscripto el "
             "27 de marzo de 2025 (el \"Contrato\"), acuerdan la siguiente adenda:")
    C = [
        ("Ampliación del alcance", [
            "A partir del mes de febrero de 2026 y hasta la finalización del Contrato el 31 de marzo de 2026, el alcance "
            "mensual del Anexo I se amplía de cuatro (4) a cinco (5) reels por mes, para acompañar la campaña de Vendimia 2026 "
            "en redes sociales. Las especificaciones del reel adicional (duración de hasta 30 segundos, formato 9:16, una "
            "ronda de cambios) son las mismas que las de los reels previstos en el Anexo I.",
            "La cantidad de piezas estáticas (16 por mes) y el reporte mensual se mantienen sin cambios."]),
        ("Honorarios", [
            "La ampliación no modifica el honorario mensual vigente, que asciende a PESOS CINCO MILLONES OCHOCIENTOS SETENTA Y "
            "DOS MIL ($ 5.872.000) más IVA desde enero de 2026 por aplicación del ajuste trimestral previsto en el Contrato. "
            "LA AGENCIA absorbe el costo del reel adicional como bonificación comercial en el marco de la negociación de la "
            "renovación del Contrato para el período abril 2026 – marzo 2027.",
            "LAS PARTES dejan constancia de que, de renovarse el Contrato, el alcance de cinco (5) reels por mes se considerará "
            "incluido en el nuevo honorario que se acuerde."]),
        ("Ratificación", ["En todo lo que no se modifica por la presente adenda, rigen las cláusulas del Contrato y sus anexos."]),
    ]
    parties = [party("Por EL CLIENTE", signer, caracter=role, company=cl["legal_name"].upper(), color="#5A1E2E",
                     stamp=[cl["legal_name"].upper(), f"CUIT {cl['cuit']}", "Gerencia General"]),
               dict(BS_VALERIA, label="Por LA AGENCIA")]
    st = contract_story(title="ADENDA N° 1 AL CONTRATO DE LOCACIÓN DE SERVICIOS<br/>N° CT-R2-2025",
                        subtitle="Bodega Cuesta Alta S.A. — Brote Sur Comunicación S.R.L.", intro=intro, clauses=C,
                        closing="Se firman dos (2) ejemplares de un mismo tenor y a un solo efecto.", parties=parties,
                        seed="adenda-r2")
    return st, parties


def build_adenda_r2(base=None):
    st, parties = adenda_r2_story()
    on = page_fn("Adenda N° 1 — CT-R2-2025", "Bodega Cuesta Alta / Brote Sur", initials=initials_for(parties, "adenda-r2"))
    return emit(os.path.join(base or cfolder("R2"), "Adenda 1 CT-R2-2025 reel extra - firmada.pdf"), st, mode="scan",
                when=dt.date(2026, 1, 19), on_page=on,
                meta=dict(tipo="Adenda de cambio de alcance (cliente)", proveedor="", contraparte=CLI["R2"]["legal_name"],
                          fecha="2026-01-15", inicio="2026-02-01", fin="2026-03-31", precio="sin cambio (5872000 ARS/mes + IVA)",
                          ajuste="trimestral IPC (sin cambios)", plazo_pago="30 días", iva="RI - Factura A",
                          firmado_por="ambas partes", trampa="", referencia="CT-R2-2025"))


# ================================================================== fee adjustment notes (R1 semestral, R3 quarterly)
def nota_ajuste_story(code, row, prev):
    cl = CLI[code]
    ct = next(c for c in CONT if c["contrato"] == row["contract"])
    m = ym(row["period"])
    lagto, lagfrom = (2, 8) if ct["indexacion"] == "semestral" else (2, 5)
    a, b = add_months(m, -lagfrom), add_months(m, -lagto)
    f = cpi(b) / cpi(a)
    d = add_months(m, -1) + dt.timedelta(days=R("na", code, row["period"]).randint(17, 24))
    while d.weekday() >= 5:
        d += dt.timedelta(days=1)
    new, old = money(row["fee_net_ars"]), money(prev["fee_net_ars"])
    who = PEOPLE[cl["account_owner"]]
    st = [Spacer(1, 4 * mm), J(f"Buenos Aires, {d.day} de {MESES[d.month - 1]} de {d.year}"), Spacer(1, 2 * mm),
          J(f"Señores<br/>{esc(cl['legal_name'].upper())}<br/>At. {esc(cl['contact_name'])} — {esc(cl['contact_role'])}<br/>"
            f"C.c.: Cuentas a pagar<br/>{esc(CLI_DOM[code])}"), Spacer(1, 2 * mm),
          J(f"<b>Ref.: Contrato N° {ct['contrato']} — Ajuste {ct['indexacion']} del honorario mensual a partir de "
            f"{MESES[m.month - 1]} de {m.year}</b>"),
          J("De nuestra consideración:"),
          J(f"Conforme la cláusula de actualización y el Anexo II del contrato de la referencia, les informamos el nuevo "
            f"honorario mensual que regirá a partir de la factura de {MESES[m.month - 1]} de {m.year}, calculado según la "
            f"variación del Índice de Precios al Consumidor (IPC, nivel general, INDEC) entre {MESES[a.month - 1]} de {a.year} "
            f"y {MESES[b.month - 1]} de {b.year}:")]
    st.append(grid([["Concepto", "Valor"],
                    [f"IPC {MESES[a.month - 1]} {a.year}", D.num(cpi(a), 4)], [f"IPC {MESES[b.month - 1]} {b.year}", D.num(cpi(b), 4)],
                    ["Coeficiente de ajuste", D.num(f, 4)],
                    ["Honorario mensual vigente (neto de IVA)", ars(old, 0)],
                    ["Honorario ajustado (redondeado a la unidad de mil)", f"<b>{ars(new, 0)}</b>"],
                    ["IVA 21%", ars(new * Decimal("0.21"), 0)], ["Total mensual", ars(new * Decimal("1.21"), 0)]],
                   [110 * mm, 56 * mm]))
    st.append(Spacer(1, 3 * mm))
    nxt = "julio" if m.month == 1 else "enero" if ct["indexacion"] == "semestral" else MESES[add_months(m, 3).month - 1]
    st += [J(f"El alcance de los servicios no se modifica. El próximo ajuste corresponderá a {nxt}, en las condiciones del "
             f"contrato. Agradeceremos que se actualice la orden de compra abierta, si correspondiera."),
           J(f"Ante cualquier consulta, quedamos a disposición. {esc(who['name'])}, ejecutiva/o de la cuenta, les enviará la "
             "factura por los canales habituales."), J("Saludamos a ustedes muy atentamente."),
           Spacer(1, 2 * mm), sig_block([JULIETA], f"ajuste-{code}-{row['period']}")]
    return st, d, f


def build_nota_ajuste(code, period, base=None):
    rows = fee_rows(code)
    i = next(k for k, r in enumerate(rows) if r["period"] == period)
    prev = rows[i - 1] if i else {"fee_net_ars": next(c for c in CONT if c["contrato"] == rows[i]["contract"])["fee_inicial_neto_ars"]}
    st, d, f = nota_ajuste_story(code, rows[i], prev)
    nm = f"Nota ajuste {CLI[code]['nickname_cobranzas_2025'] or code} {period}"
    return emit(os.path.join(base or cfolder(code), "Notas de ajuste", D.fname(nm) + ".pdf"), st, mode="digital", when=d,
                on_page=bs_letterhead, numbers=None, margins=(22, 22, 18, 22), title=f"Ajuste de honorarios {period}",
                author="Julieta Sosa", creator="Google Docs",
                meta=dict(tipo="Nota de ajuste de honorarios (cliente)", proveedor="", contraparte=CLI[code]["legal_name"],
                          fecha=d.isoformat(), inicio=f"{period}-01", fin="", precio=f"{rows[i]['fee_net_ars']} ARS/mes + IVA",
                          ajuste=f"{rows[i]['indexation']} IPC x{D.num(f, 4)}", plazo_pago=f"{CLI[code]['pay_days']} días",
                          iva="RI - Factura A", firmado_por="Brote Sur (apoderada)", trampa="", referencia=rows[i]["contract"]))


def adjustment_periods(code):
    return [r["period"] for r in fee_rows(code) if "ajuste" in r["adjustment"]]


# ================================================================== purchase orders (R1, R3)
OC_LH = {"R1": letterhead("LÁCTEOS DEL PLATA S.A.", "Gerencia de Abastecimiento · Av. Circunvalación Agustín Tosco 3450 · "
                          "X5008 Córdoba · compras@lacteosdelplata.com.ar", color="#1565C0", mark="circle"),
         "R3": letterhead("GRUPO RIBERA DESARROLLOS S.A.", "Compras y Contrataciones · Av. de los Lagos 7008, Of. 12 · "
                          "Nordelta, Tigre · compras@gruporibera.com.ar", color="#37474F", mark="rect")}
OC_BUYER = {"R1": ("Marcelo Tissera", "Comprador Sr. — Servicios"), "R3": ("Verónica Ledesma Paz", "Jefa de Compras")}
OC_APPROVER = {"R1": ("Ricardo Alessandri", "Director Comercial"), "R3": ("Esteban Ribera", "Presidente")}


def oc_list(code):
    out = []
    ct = [c for c in CONT if c["client"] == code][0]
    for y in (2025, 2026):
        rows = [r for r in ABON if r["client"] == code and r["period"].startswith(str(y))]
        fee = money(rows[0]["fee_net_ars"])
        d = dt.date(y - 1, 12, 20) if code == "R1" else dt.date(y, 1, 8)
        if code == "R1" and y == 2025:
            d = dt.date(2024, 12, 27)
        out.append(dict(kind="abono", year=y, date=d, fee=fee, contract=ct["contrato"]))
    for p in PROY.values():
        if p["client"] == code and p["id"] in ("P-25-01", "P-25-09", "P-26-09", "P-25-07", "P-26-03"):
            acc = dd(p["accepted"])
            out.append(dict(kind="proyecto", project=p, date=acc + dt.timedelta(days=R("ocd", p["id"]).randint(2, 6))))
    out.sort(key=lambda o: o["date"])
    base = {"R1": 4500118000, "R3": 26000}
    for k, o in enumerate(out):
        o["num"] = (f"OC-{base['R1'] + k * 1373 + R('ocn', k).randint(0, 90)}" if code == "R1"
                    else f"OC {o['date'].year}-{base['R3'] % 1000 + 120 + k * 37:05d}")
    return out


def oc_story(code, o):
    cl = CLI[code]
    rows = [["Pos.", "Descripción", "Cant.", "U.M.", "Precio unit.", "Importe"]]
    if o["kind"] == "abono":
        fee = o["fee"]
        rows.append(["10", f"Servicio mensual de comunicación y redes — contrato {o['contract']} — período enero a "
                           f"diciembre {o['year']}", "12", "MES", ars(fee), ars(fee * 12)])
        net = fee * 12
        note = ("Orden de compra ABIERTA. El precio unitario se ajustará según la cláusula de actualización del contrato; "
                "los ajustes se incorporarán mediante revisión de esta OC. Facturación mensual por mes vencido.")
        title = f"Abono {o['year']}"
    else:
        p = o["project"]
        net = money(p["net_amount"])
        rows.append(["10", f"{esc(p['name'])} — anticipo 50% a la aceptación", "1", "SERV", ars(net / 2), ars(net / 2)])
        rows.append(["20", f"{esc(p['name'])} — saldo 50% a la entrega", "1", "SERV", ars(net / 2), ars(net / 2)])
        note = (f"Según propuesta aceptada de Brote Sur ({[x['id'] for x in PROP if x['project'] == p['id'] and x['estado'] == 'aceptada'][0]}). "
                f"Entrega comprometida: {dnum(dd(p['promised_delivery']))}.")
        title = p["name"]
    iva = net * Decimal("0.21")
    rows += [["", "<b>Subtotal neto</b>", "", "", "", f"<b>{ars(net)}</b>"], ["", "IVA 21%", "", "", "", ars(iva)],
             ["", "<b>Total</b>", "", "", "", f"<b>{ars(net + iva)}</b>"]]
    buyer, brole = OC_BUYER[code]
    appr, arole = OC_APPROVER[code]
    st = [H(f"ORDEN DE COMPRA {o['num']}", HVT), H(f"Fecha de emisión: {dnum(o['date'])} · Moneda: ARS · Sociedad: "
                                                 f"{esc(cl['legal_name'])} — CUIT {cl['cuit']}"), Spacer(1, 3 * mm),
          hv_grid([["Proveedor", f"BROTE SUR COMUNICACIÓN S.R.L. — CUIT {CUIT} — N° proveedor {'100' if code == 'R1' else 'P-'}{2231 if code == 'R1' else 418}"],
                   ["Domicilio", BS_DOM], ["Contacto proveedor", "administracion@brotesur.com.ar"],
                   ["Solicitante", f"{esc(cl['contact_name'])} — {esc(cl['contact_role'])}"],
                   ["Concepto", esc(title)],
                   ["Condición de pago", f"{cl['pay_days']} días fecha de recepción de factura — transferencia"],
                   ["Retenciones", "Se practicarán las retenciones de " + ", ".join(
                       {"ganancias": "Ganancias", "iibb": "Ingresos Brutos", "iva": "IVA"}[w] for w in cl["withholds"].split("|"))
                    if cl["withholds"] else "No corresponde"]], [38 * mm, 128 * mm], header=False),
          Spacer(1, 3 * mm),
          hv_grid(rows, [12 * mm, 84 * mm, 12 * mm, 14 * mm, 22 * mm, 22 * mm], right=(2, 4, 5), font=7.6),
          Spacer(1, 3 * mm), H(f"<b>Observaciones:</b> {note}"), Spacer(1, 2 * mm),
          H("<b>Condiciones generales de compra:</b> La aceptación de esta OC implica la aceptación de las condiciones "
            "generales de compra del comprador publicadas en su portal de proveedores, salvo en lo que se oponga al contrato "
            "vigente entre las partes, que prevalecerá. Las facturas deben enviarse a cuentasapagar@" + cl["email_domain"] +
            " con copia de esta OC. No se recibirán facturas por importes superiores al saldo disponible de la OC."),
          Spacer(1, 8 * mm)]
    sig = Table([[[D.Signature(f"oc-b-{o['num']}", w=34 * mm, h_=10 * mm, color="#202020"), H(f"{buyer}<br/>{brole}")],
                  [D.Signature(f"oc-a-{o['num']}", w=34 * mm, h_=10 * mm, color="#0D2B6B"), H(f"Aprobó: {appr}<br/>{arole}")],
                  [H("<font size=6.5>Documento generado por el sistema de compras. Aprobación electrónica registrada "
                     f"({D.h('oc', o['num'], n=10).upper()}).</font>")]]], colWidths=[55 * mm, 55 * mm, 56 * mm])
    sig.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    st.append(sig)
    return st, net


def build_oc(code, o, base=None):
    st, net = oc_story(code, o)
    tag = f"abono {o['year']}" if o["kind"] == "abono" else o["project"]["id"]
    nm = f"{o['num']} {CLI[code]['nickname_cobranzas_2025']} - {tag}"
    return emit(os.path.join(base or cfolder(code), "Ordenes de compra", D.fname(nm) + ".pdf"), st, mode="digital",
                when=o["date"], on_page=OC_LH[code], numbers="Página {p} de {n}", margins=(20, 20, 28, 18),
                title=f"Orden de compra {o['num']}", author=CLI[code]["legal_name"], creator="ERP compras",
                meta=dict(tipo="Orden de compra del cliente", proveedor="", contraparte=CLI[code]["legal_name"],
                          fecha=o["date"].isoformat(), inicio="", fin="", precio=f"{net} ARS + IVA",
                          ajuste=("según contrato" if o["kind"] == "abono" else "no"),
                          plazo_pago=f"{CLI[code]['pay_days']} días", iva="RI - Factura A", firmado_por="cliente (comprador y aprobador)",
                          trampa="", referencia=(o["contract"] if o["kind"] == "abono" else o["project"]["id"])))


# ================================================================== accepted project quotes
KEY_PROJECTS = ["P-25-01", "P-25-03", "P-25-04", "P-25-07", "P-25-09", "P-25-11", "P-26-03", "P-26-08", "P-26-09", "P-26-13"]
PHASES = {
    "campaña": [("Estrategia y concepto", 0.18, ["Brief de campaña y objetivos", "Concepto creativo y 2 rutas", "Plan de medios digitales"]),
                ("Producción de piezas", 0.42, ["Key visual y adaptaciones", "Piezas para redes (estáticas y carruseles)", "Reels y videos cortos"]),
                ("Rodaje y fotografía", 0.25, ["Jornada de rodaje con productora", "Fotografía de producto y lifestyle"]),
                ("Lanzamiento y reporte", 0.15, ["Calendario y publicación", "Reporte de resultados a 30 días"])],
    "packaging": [("Investigación y estrategia", 0.15, ["Relevamiento de góndola y competencia", "Arquitectura de línea"]),
                  ("Diseño", 0.45, ["3 rutas de diseño", "Desarrollo de la ruta elegida", "Adaptación a SKUs"]),
                  ("Artes finales y preimpresión", 0.25, ["Artes finales por SKU", "Control de pruebas de color"]),
                  ("Acompañamiento de producción", 0.15, ["Supervisión de tirada", "Fotografía de producto final"])],
    "branding": [("Diagnóstico", 0.15, ["Entrevistas y auditoría de marca", "Benchmark"]),
                 ("Identidad", 0.45, ["Plataforma de marca", "Logotipo y sistema visual", "Manual de marca"]),
                 ("Aplicaciones", 0.25, ["Papelería y señalética", "Plantillas digitales"]),
                 ("Lanzamiento", 0.15, ["Campaña de presentación", "Capacitación al equipo"])],
}


def phases_for(p):
    n = p["name"].lower()
    return PHASES["packaging" if "packaging" in n or "pop" in n else "branding" if "brand" in n or "app" in n else "campaña"]


def presupuesto_story(pid):
    p = PROY[pid]
    cl = CLI[p["client"]]
    prop = [x for x in PROP if x["project"] == pid and x["estado"] == "aceptada"][0]
    acc = dd(p["accepted"])
    net = money(p["net_amount"])
    owner = PEOPLE[p["owner"]]
    st = [J(f"PRESUPUESTO Y ORDEN DE SERVICIO N° {pid.replace('P-', 'PS-')}", "tit"),
          J(f"{esc(p['name'])} — {esc(cl['trade_name'])}", "sub"),
          grid([["Cliente", f"{esc(cl['legal_name'])} — CUIT {cl['cuit']}"], ["Contacto", f"{esc(cl['contact_name'])} — "
                f"{esc(cl['contact_role'])}"], ["Propuesta de referencia", f"{prop['id']} (versión {prop['version']}, del "
                f"{dnum(dd(prop['fecha']))})"], ["Responsable de la cuenta", f"{esc(owner['name'])} — {owner['email']}"],
                ["Entrega comprometida", dnum(dd(p["promised_delivery"]))]], [50 * mm, 116 * mm], header=False,
               bold_first_col=True), Spacer(1, 4 * mm), J("<b>1. Alcance y entregables</b>")]
    rows = [["Etapa", "Entregables", "Importe neto"]]
    acc_amt = Decimal(0)
    ph = phases_for(p)
    for i, (name, share, items) in enumerate(ph):
        amt = net - acc_amt if i == len(ph) - 1 else q0(net * Decimal(str(share)) / 1000) * 1000
        acc_amt += amt
        rows.append([name, "<br/>".join("• " + esc(x) for x in items), ars(amt, 0)])
    iva = net * Decimal("0.21")
    rows += [["", "<b>Total neto</b>", f"<b>{ars(net, 0)}</b>"], ["", "IVA 21%", ars(iva, 0)],
             ["", "<b>Total con IVA</b>", f"<b>{ars(net + iva, 0)}</b>"]]
    st.append(grid(rows, [44 * mm, 88 * mm, 34 * mm]))
    st += [Spacer(1, 3 * mm), J("<b>2. Cronograma</b>"),
           J(f"Inicio: semana del {dnum(acc + dt.timedelta(days=(7 - acc.weekday()) % 7))}. Las fechas de cada etapa se "
             "detallan en el plan de trabajo que se compartirá en la reunión de arranque. La entrega comprometida supone la "
             "aprobación de cada etapa por el cliente dentro de los tres (3) días hábiles de presentada."),
           J("<b>3. Facturación y pago</b>"),
           J(f"50% de anticipo a la firma del presente ({ars(net / 2, 0)} + IVA) y 50% a la entrega final ({ars(net / 2, 0)} + "
             f"IVA). Factura {cl['invoice_letter']}. Pago a {cl['pay_days']} días de la fecha de factura. Los honorarios están "
             "expresados en pesos y no se ajustan durante la vigencia del proyecto, salvo que la entrega se postergue más de "
             "sesenta (60) días por causas ajenas a la agencia."),
           J("<b>4. Condiciones</b>"),
           J("Incluye hasta dos (2) rondas de cambios por entregable. Los cambios de brief posteriores a la aprobación del "
             "concepto se cotizarán por separado. No incluye inversión en medios, impresiones ni producción de terceros, salvo "
             "que se indique expresamente. Los derechos patrimoniales sobre las piezas finales se ceden al cliente con el pago "
             "total; la agencia podrá exhibirlas en su portfolio una vez publicadas. Rige la confidencialidad sobre la "
             "información del cliente."),
           J("<b>5. Aceptación</b>"),
           J("La firma del presente por el cliente, o la emisión de su orden de compra por igual importe, implica la "
             "aceptación del presupuesto y de las condiciones indicadas.")]
    signer = party("Aceptado por el CLIENTE", cl["contact_name"], caracter=cl["contact_role"],
                   company=cl["legal_name"].upper(), color="#202020")
    st.append(KeepTogether([J(f"Fecha de aceptación: {dnum(acc)}"), sig_block([JULIETA, signer], f"ps-{pid}", keep=False)]))
    return st


def build_presupuesto(pid, base=None):
    p = PROY[pid]
    mode = "scan" if R("psm", pid).random() < 0.6 else "digital"
    nm = f"{pid} Presupuesto aceptado - {short(p['name'], 40)}" + (" FIRMADO" if mode == "scan" else "")
    return emit(os.path.join(base or cfolder(p["client"]), "Presupuestos aceptados", D.fname(nm) + ".pdf"),
                presupuesto_story(pid), mode=mode, when=dd(p["accepted"]) + dt.timedelta(days=1),
                on_page=bs_letterhead, numbers="Página {p} de {n}", margins=(22, 22, 18, 22),
                title=f"Presupuesto {pid}", author="Brote Sur Comunicación", creator="Google Docs",
                meta=dict(tipo="Presupuesto de proyecto aceptado (cliente)", proveedor="", contraparte=CLI[p["client"]]["legal_name"],
                          fecha=p["accepted"], inicio=p["accepted"], fin=p["promised_delivery"], precio=f"{p['net_amount']} ARS + IVA",
                          ajuste="no", plazo_pago=f"50/50 · {CLI[p['client']]['pay_days']} días",
                          iva=f"Factura {CLI[p['client']]['invoice_letter']}", firmado_por="ambas partes", trampa="",
                          referencia=pid))


# ================================================================== renewal notes
RENEWALS = {
    "R2": dict(date=dt.date(2026, 2, 27), file="Propuesta renovacion abono abr26-mar27 - Cuesta Alta.pdf",
               status="aceptada: contrato CT-R2-2026 firmado el 30/03/2026"),
    "R8": dict(date=dt.date(2025, 11, 28), file="Nota renovacion 2026 Puentes Verdes (tarifa social).pdf",
               status="aceptada: contrato CT-R8-2026 firmado el 19/12/2025"),
    "R1": dict(date=dt.date(2026, 11, 20), file="Renovacion 2027 Lacteos del Plata - nota enviada (pendiente).pdf",
               status="pendiente de respuesta al 30/11/2026"),
}


def renov_story(code):
    cl = CLI[code]
    r = RENEWALS[code]
    d = r["date"]
    rows = fee_rows(code)
    cur = money([x for x in ABON if x["client"] == code and ym(x["period"]) <= d][-1]["fee_net_ars"])
    if code == "R2":
        new, start, end, idx = Decimal(6166000), "1 de abril de 2026", "31 de marzo de 2027", "trimestral según IPC"
        extra = ("El alcance se mantiene en dieciséis (16) piezas y pasa a cinco (5) reels por mes, tal como se viene "
                 "prestando desde febrero en virtud de la Adenda N° 1. El honorario propuesto equivale al vigente más un "
                 "cinco por ciento (5%).")
        ct = "CT-R2-2025"
    elif code == "R8":
        new, start, end, idx = Decimal(1950000), "1 de enero de 2026", "31 de diciembre de 2026", "fijo por el año"
        extra = ("Mantenemos la tarifa social (50% de descuento sobre nuestro tarifario) y el alcance de ocho (8) piezas por "
                 "mes. El honorario fijo para 2026 refleja la inflación del año manteniendo el descuento.")
        ct = "CT-R8-2025"
    else:
        new = q0(cur * Decimal("1.12") / 1000) * 1000
        start, end, idx = "1 de enero de 2027", "31 de diciembre de 2028", "semestral según IPC"
        extra = ("Proponemos mantener el alcance actual (20 piezas, 6 reels y 20 horas de soporte creativo por mes) e "
                 "incorporar un tablero de métricas en línea sin costo adicional. El honorario propuesto equivale al vigente "
                 "más un doce por ciento (12%) por la ampliación del equipo asignado a la cuenta.")
        ct = "CT-R1-2025"
    st = [Spacer(1, 4 * mm), J(f"Buenos Aires, {d.day} de {MESES[d.month - 1]} de {d.year}"), Spacer(1, 2 * mm),
          J(f"Señores<br/>{esc(cl['legal_name'].upper())}<br/>At. {esc(cl['contact_name'])} — {esc(cl['contact_role'])}<br/>"
            f"{esc(CLI_DOM[code])}"), Spacer(1, 2 * mm),
          J(f"<b>Ref.: Renovación del contrato de servicios N° {ct}</b>"), J("De nuestra consideración:"),
          J(f"Atento el próximo vencimiento del contrato de la referencia, tenemos el agrado de proponerles su renovación por "
            f"el período comprendido entre el {start} y el {end}, en las siguientes condiciones:")]
    st.append(grid([["Condición", "Propuesta"], ["Honorario mensual vigente", ars(cur, 0) + " + IVA"],
                    ["Honorario mensual propuesto", f"<b>{ars(new, 0)} + IVA</b>"], ["Actualización", idx],
                    ["Plazo de pago", f"{cl['pay_days']} días de la fecha de factura"],
                    ["Resto de las condiciones", "Sin cambios respecto del contrato vigente"]], [60 * mm, 106 * mm]))
    st += [Spacer(1, 3 * mm), J(extra),
           J("De resultar aceptada, les enviaremos el nuevo contrato para su firma. La presente propuesta tiene una validez de "
             "treinta (30) días."), J("Saludamos a ustedes muy atentamente."), sig_block([JULIETA], f"renov-{code}")]
    return st, new


def build_renovacion(code, base=None):
    st, new = renov_story(code)
    r = RENEWALS[code]
    return emit(os.path.join(base or cfolder(code), r["file"]), st, mode="digital", when=r["date"], on_page=bs_letterhead,
                numbers=None, margins=(22, 22, 18, 22), title="Propuesta de renovación", author="Julieta Sosa",
                creator="Google Docs",
                meta=dict(tipo="Nota de renovación (cliente)", proveedor="", contraparte=CLI[code]["legal_name"],
                          fecha=r["date"].isoformat(), inicio="", fin="", precio=f"{new} ARS/mes + IVA (propuesto)",
                          ajuste="", plazo_pago=f"{CLI[code]['pay_days']} días", iva="RI - Factura A",
                          firmado_por="Brote Sur (apoderada)", trampa="", observacion=r["status"]))


# ================================================================== Ombú: claim on the August invoice and the reply
def ombu_reclamo_story():
    fa = INV_BY_ID["FA 00003-00001457"]
    S3 = D.styles(10.5, "Times")
    st = [Spacer(1, 6 * mm), D.P("Avellaneda, 6 de agosto de 2026", "r", S3), Spacer(1, 6 * mm),
          D.P("Señores\nBROTE SUR COMUNICACIÓN S.R.L.\nAt. Administración — Sra. Carolina Méndez\nC.c.: Sr. Facundo Romero",
              "n", S3), Spacer(1, 5 * mm),
          D.P(f"Ref.: Factura {fa['id']} del {dnum(dd(fa['fecha']))} — Rechazo", "b", S3), Spacer(1, 3 * mm)]
    for t in [
        "De nuestra consideración:",
        f"Hemos recibido la factura de la referencia, por un total de {ars(money(fa['total']))} ({ars(money(fa['neto']))} más "
        "IVA), en concepto de \"Abono mensual de servicios de comunicación – agosto 2026\".",
        "Como les comunicamos por nota del 25 de junio de 2026, recibida por ustedes el día 26, rescindimos el contrato N° "
        "CT-R4-2022 con efecto al 31 de julio de 2026, y el último mes de servicio y de facturación fue julio. Durante agosto "
        "no se prestó servicio alguno: los accesos a nuestras cuentas fueron removidos el 31 de julio.",
        "Por lo expuesto, rechazamos la factura y les solicitamos su anulación mediante la emisión de la nota de crédito "
        "correspondiente, que deberá remitirse a administracion@ferreteriaombu.com.ar. Hasta tanto, la factura no será "
        "registrada ni incluida en nuestro proceso de pagos.",
        "Aprovechamos para confirmar que la factura de julio fue abonada en término y que, con la emisión de la nota de "
        "crédito, no existirán saldos pendientes entre las partes.",
        "Sin otro particular, saludamos a ustedes atentamente."]:
        st.append(D.P(t, "j", S3))
    st += [Spacer(1, 8 * mm), D.Signature("ombu-rec-ago", w=46 * mm, h_=14 * mm, color="#1A1A1A"),
           D.P("Héctor Gaitán\nGerente Comercial y apoderado\nFERRETERÍA INDUSTRIAL OMBÚ S.A.", "n", S3), Spacer(1, 8 * mm)]
    rec = Table([[D.Stamp(["RECIBIDO", "07 AGO 2026", "BROTE SUR COMUNICACIÓN"], seed="ombu-rec2", w=54 * mm, h_=18 * mm,
                          color="#2B3A8C"), D.Signature("ombu-rec2-f", w=28 * mm, h_=10 * mm, strokes=1)]],
                colWidths=[60 * mm, 40 * mm])
    rec.hAlign = "RIGHT"
    st.append(rec)
    return st


def ombu_respuesta_story():
    fa, nc = INV_BY_ID["FA 00003-00001457"], INV_BY_ID["NCA 00003-00000044"]
    st = [Spacer(1, 4 * mm), J("Buenos Aires, 10 de agosto de 2026"), Spacer(1, 2 * mm),
          J("Señores<br/>FERRETERÍA INDUSTRIAL OMBÚ S.A.<br/>At. Sr. Héctor Gaitán — Gerente Comercial<br/>Av. Mitre 2245 - "
            "Avellaneda, Buenos Aires (B1870)"), Spacer(1, 2 * mm),
          J(f"<b>Ref.: Su nota del 6 de agosto de 2026 — Anulación de la factura {fa['id']}</b>"),
          J("De nuestra consideración:"),
          J(f"Acusamos recibo de su nota de la referencia, recibida el 7 de agosto. Les asiste razón: la factura {fa['id']} "
            f"del {dnum(dd(fa['fecha']))} fue emitida por error, ya que el abono del contrato CT-R4-2022 finalizó el 31 de "
            "julio de 2026 conforme su comunicación de rescisión del 25 de junio. Pedimos disculpas por el inconveniente."),
          J(f"En el día de la fecha emitimos la <b>Nota de Crédito {nc['id']}</b>, que anula en su totalidad la factura "
            "mencionada, con el siguiente detalle:")]
    st.append(grid([["Comprobante", "Fecha", "Neto", "IVA", "Total"],
                    [fa["id"], dnum(dd(fa["fecha"])), ars(money(fa["neto"])), ars(money(fa["iva"])), ars(money(fa["total"]))],
                    [nc["id"], dnum(dd(nc["fecha"])), "-" + ars(money(nc["neto"])), "-" + ars(money(nc["iva"])),
                     "-" + ars(money(nc["total"]))],
                    ["<b>Saldo</b>", "", "", "", f"<b>{ars(Decimal(0))}</b>"]],
                   [44 * mm, 24 * mm, 34 * mm, 30 * mm, 34 * mm]))
    st += [Spacer(1, 3 * mm),
           J("La nota de crédito fue enviada a administracion@ferreteriaombu.com.ar junto con su CAE. Con ella, la cuenta "
             "corriente de Ferretería Ombú con Brote Sur queda en cero."),
           J("Hemos revisado nuestro proceso de facturación de abonos para que las bajas de contrato se reflejen en el sistema "
             "en la misma fecha en que se reciben. Agradecemos nuevamente estos cuatro años de trabajo conjunto."),
           J("Saludamos a ustedes muy atentamente.")]
    st.append(sig_block([party("Por Brote Sur Comunicación S.R.L.", "Carolina Méndez", caracter="Responsable de "
                               "administración y finanzas", company="BROTE SUR COMUNICACIÓN S.R.L.")], "ombu-resp"))
    return st


def build_ombu(which, base=None):
    folder = base or cfolder("R4")
    if which == "reclamo":
        return emit(os.path.join(folder, "Ombu - rechazo factura agosto 2026.pdf"), ombu_reclamo_story(), mode="scan",
                    when=dt.date(2026, 8, 7), on_page=_ombu_page, numbers=None, margins=(25, 22, 32, 22),
                    meta=dict(tipo="Nota del cliente: rechazo de factura", proveedor="", contraparte=CLI["R4"]["legal_name"],
                              fecha="2026-08-06", inicio="", fin="", precio="6322000 ARS + IVA (FA 00003-00001457)", ajuste="",
                              plazo_pago="", iva="", firmado_por="cliente", trampa="", referencia="H18"))
    return emit(os.path.join(folder, "Respuesta a Ombu - NC 0003-00000044 (anulacion FA agosto).pdf"),
                ombu_respuesta_story(), mode="digital", when=dt.date(2026, 8, 10), on_page=bs_letterhead, numbers=None,
                margins=(22, 22, 18, 22), title="Respuesta Ombú", author="Carolina Méndez", creator="Google Docs",
                meta=dict(tipo="Respuesta al cliente con nota de crédito", proveedor="", contraparte=CLI["R4"]["legal_name"],
                          fecha="2026-08-10", inicio="", fin="", precio="NCA 00003-00000044 por 7649620 ARS", ajuste="",
                          plazo_pago="", iva="", firmado_por="Brote Sur", trampa="", referencia="H18"))
