"""Extended plan, administration: corporate card statements, the bank's overdraft agreement and balance confirmations,
office services (rent, building fees, electricity, internet usage summaries, cleaning service sheets), petty cash
(monthly reports and phone photos of the receipts) and Brote Sur's own registrations."""
import datetime as dt
import os
import shutil
from collections import defaultdict
from decimal import Decimal

from reportlab.lib import colors
from reportlab.platypus import Spacer, PageBreak

from comun import months, month_end
from . import fin as F
from . import ext_data as X
from . import photo as PH
from .base import (D, CUIT, CUIT_N, RAZON, DOM, DRIVE, R, fmt_d, MESES, TAR, REC, SUP, ORG, money, IIBB, CBU, BANCO, SWIFT,
                   CVU, ALIAS_MP, INICIO_ACT, TEL, WEB, fecha_larga)
from .cx_base import letterhead, bs_letterhead
from .cx_soc import staff_dni, VALERIA_DNI
from .contratos import letras
from .ext_contab import reg

mm = D.mm
Dt = dt.date
ZERO = Decimal(0)
ADM = os.path.join(DRIVE, "Administración")
S = D.styles(8.4)
ars = lambda x: "$ " + D.num(x)


def P(t, st="j", SS=None):
    return D.P(t, st, SS or S, markup=True)


BANK_LH = letterhead("BANCO DEL PLATA AUSTRAL S.A.", "Banca Empresas · Sucursal 0590 Palermo · Av. Santa Fe 4310, CABA · "
                                                    "0810-555-7282 · www.plataaustral.com.ar", color="#8C1D18", mark="rect")
CTA = "0590-0418135/2"
CTA_USD = "0590-0418136/9"
CARD = "4417"
CARD_LIMIT = {2025: Decimal(22000000), 2026: Decimal(30000000)}
DESCRIPTOR = {"Google Workspace": "GOOGLE*WORKSPACE BROTESUR", "Adobe Creative": "ADOBE *CREATIVE CLD",
              "Figma Professional": "FIGMA MONTHLY", "Canva para equipos": "CANVA* TEAMS", "Colppy": "COLPPY SUSCRIPCION",
              "Meta Ads": "FACEBK *ADS", "Google Ads": "GOOGLE *ADS"}


def descriptor(t):
    for k, v in DESCRIPTOR.items():
        if t["descripcion"].startswith(k):
            return v
    return t["descripcion"].upper()[:28]


# ================================================================== corporate card statements
def card_months():
    by = defaultdict(list)
    for t in TAR:
        by[t["fecha"][:7]].append(t)
    return by


def card_statement(ym, prev_total, prev_due):
    y, m = map(int, ym.split("-"))
    ts = sorted(card_months()[ym], key=lambda t: (t["fecha"], t["descripcion"]))
    close = month_end(y, m)
    due = close + dt.timedelta(days=10)
    usd = [t for t in ts if t["moneda"] == "USD"]
    pes = [t for t in ts if t["moneda"] != "USD"]
    usd_tot = sum(Decimal(t["importe_moneda"]) for t in usd)
    usd_ars = sum(money(t["importe_ars"]) for t in usd)
    tc = X.q(usd_ars / Decimal("1.30") / usd_tot) if usd_tot else ZERO
    base = X.q(usd_tot * tc)
    perc = usd_ars - base
    pes_tot = sum(money(t["importe_ars"]) for t in pes)
    total = usd_ars + pes_tot
    rows = [["Fecha", "Cupón", "Detalle de transacción", "Cuota", "Pesos", "Dólares"]]
    for k, t in enumerate(ts):
        d = Dt.fromisoformat(t["fecha"])
        cup = f"{R('cup', ym, k, t['descripcion']).randint(100000, 999999)}"
        if t["moneda"] == "USD":
            rows.append([d.strftime("%d-%b-%y").replace("Jan", "Ene").replace("Apr", "Abr").replace("Aug", "Ago")
                         .replace("Dec", "Dic"), cup, descriptor(t) + " USD " + D.num(Decimal(t["importe_moneda"])), "",
                         "", D.num(Decimal(t["importe_moneda"]))])
        else:
            rows.append([d.strftime("%d-%b-%y").replace("Jan", "Ene").replace("Apr", "Abr").replace("Aug", "Ago")
                         .replace("Dec", "Dic"), cup, descriptor(t), "", D.num(money(t["importe_ars"])), ""])
    st = [P("<b>RESUMEN DE CUENTA - VISA BUSINESS</b>", "h2"),
          D.kv_table([("Titular", "BROTE SUR COMUNICACION S.R.L."), ("CUIT", CUIT), ("Domicilio", DOM),
                      ("Tarjeta", f"XXXX XXXX XXXX {CARD} - Responsable: PONCE VALERIA"),
                      ("Cierre actual", fmt_d(close)), ("Vencimiento actual", fmt_d(due)),
                      ("Límite de compra", ars(CARD_LIMIT[y])),
                      ("Forma de pago", f"Débito automático cta. cte. $ {CTA} (pago total)")],
                     [45 * mm, 125 * mm], S=S, grid=True), Spacer(1, 4 * mm),
          D.table([["Saldo anterior", "Su pago", "Consumos del período", "Saldo actual", "Pago mínimo"],
                   [ars(prev_total), f"-{ars(prev_total)}\n({fmt_d(prev_due)})", ars(total), ars(total),
                    ars(X.q(total * Decimal("0.05")))]],
                  [34 * mm] * 5, right=(0, 1, 2, 3, 4), S=S), Spacer(1, 4 * mm),
          P("<b>Detalle de consumos</b>"),
          D.table(rows, [20 * mm, 18 * mm, 76 * mm, 12 * mm, 24 * mm, 20 * mm], right=(4, 5), S=S, font_size=7.4, zebra=True),
          Spacer(1, 3 * mm)]
    tot_rows = [["Concepto", "Pesos", "Dólares"], ["Consumos en pesos", ars(pes_tot), ""]]
    if usd:
        tot_rows += [["Consumos en dólares", "", "US$ " + D.num(usd_tot)],
                     [f"Dólares convertidos al tipo de cambio de cierre ($ {D.num(tc)} por US$)", ars(base), ""],
                     ["Percepción RG 5617 (30 %) - pago en pesos de consumos en moneda extranjera", ars(perc), ""]]
    tot_rows.append(["TOTAL A PAGAR EN PESOS", ars(total), ""])
    st += [D.table(tot_rows, [110 * mm, 36 * mm, 24 * mm], right=(1, 2), S=S, bold_rows=(-1,)), Spacer(1, 3 * mm),
           P("TNA compensatoria 92,00 % - TEA 147,94 % - CFTEA 189,35 %. El pago total al vencimiento no genera intereses. Las "
             "percepciones de la RG 5617 son computables según la normativa vigente. Los consumos en moneda extranjera se "
             "convierten al tipo de cambio vendedor del cierre.", "s"),
           P("Consultas: Plata Austral Empresas > Tarjetas > Resúmenes · 0810-555-7282 · Denuncias de cargos no reconocidos "
             "dentro de los 30 días de recibido el resumen (Ley 25.065, art. 26).", "s")]
    nm = [f"Resumen tarjeta empresa {MESES[m - 1]} {y}.pdf", f"Resumen Visa {m:02d}-{y}.pdf",
          f"VISA BUSINESS 4417 {y}{m:02d}.pdf"][R("tcn", ym).randrange(3)]
    path = os.path.join(ADM, "Tarjeta", nm)
    D.build_pdf(path, st, title=f"Resumen Visa Business {ym}", author="Banco del Plata Austral", creator="Resúmenes Empresas",
                margins=(20, 20, 30, 18), on_page=BANK_LH, page_numbers="Hoja {p} de {n}")
    return reg(path, "Resumen de tarjeta corporativa", close, f"cierre {close}", importe=str(total)), total, due


def build_card(samples=False):
    out = []
    prev, prev_due = F.CARD_DIC_2024, Dt(2025, 1, 10)
    for ym in sorted(card_months()):
        tot = sum(money(t["importe_ars"]) for t in card_months()[ym])
        if not samples or ym in ("2025-01", "2026-09"):
            p, tot2, due = card_statement(ym, prev, prev_due)
            assert tot2 == tot
            out.append(p)
        y, m = map(int, ym.split("-"))
        prev, prev_due = tot, month_end(y, m) + dt.timedelta(days=10)
    return out


def DOCS_RM(path):
    from .ext_contab import DOCS
    rel = os.path.relpath(path, os.path.dirname(os.path.dirname(DRIVE)))
    DOCS[:] = [d for d in DOCS if d["ruta"] != rel]


# ================================================================== bank
def acuerdo_descubierto():
    d = Dt(2024, 12, 16)
    st = [P("<b>SOLICITUD Y ACUERDO DE GIRO EN DESCUBIERTO EN CUENTA CORRIENTE</b>", "h2"),
          P(f"Ciudad Autónoma de Buenos Aires, {fecha_larga(d)}"), Spacer(1, 3 * mm),
          D.kv_table([("Cliente", RAZON.upper()), ("CUIT", CUIT), ("Cuenta corriente en pesos", f"N° {CTA} - CBU {CBU}"),
                      ("Límite acordado", f"{ars(F.OVERDRAFT_LIMIT)} (pesos sesenta millones)"),
                      ("Vigencia", "01/01/2025 al 31/12/2025, renovable automáticamente por períodos anuales salvo "
                                   "aviso en contrario con 30 días de anticipación"),
                      ("Tasa", f"TNA {D.num(F.OVERDRAFT_TNA * 100, 2)} % fija sobre saldos deudores diarios, revisable "
                               "trimestralmente; intereses debitados al cierre de cada mes"),
                      ("Comisión por acuerdo", "Bonificada (paquete PyME Plus)"),
                      ("Garantía", "A sola firma, con fianza personal de los socios")],
                     [50 * mm, 120 * mm], S=S, grid=True), Spacer(1, 3 * mm)]
    cl = [("Objeto", "El Banco acuerda al Cliente la facultad de girar en descubierto en la cuenta corriente indicada hasta el "
                     "límite pactado, para atender necesidades transitorias de capital de trabajo. El acuerdo no implica "
                     "obligación del Banco de mantenerlo frente a cambios sustanciales en la situación del Cliente."),
          ("Intereses", "Los saldos deudores devengarán intereses compensatorios a la tasa indicada, calculados sobre saldos "
                        "diarios en base a un año de 365 días. Los excesos sobre el límite devengarán la tasa de excesos "
                        "vigente en la cartelera del Banco."),
          ("Impuestos", "Serán a cargo del Cliente el impuesto sobre los créditos y débitos en cuentas bancarias (Ley 25.413), el "
                        "IVA sobre intereses y comisiones y cualquier otro tributo que grave la operación."),
          ("Información", "El Cliente se obliga a presentar sus estados contables anuales dentro de los 150 días del cierre de "
                          "cada ejercicio y la información que el Banco le requiera para el análisis de su riesgo crediticio."),
          ("Caducidad", "El Banco podrá dejar sin efecto el acuerdo, con aviso de 10 días, ante: falta de pago de intereses, "
                        "rechazo de cheques por falta de fondos, inclusión del Cliente en la Central de Deudores en situación "
                        "2 o superior, o incumplimiento de cualquier obligación con el Banco."),
          ("Fianza", "Valeria Ponce (DNI " + VALERIA_DNI + ") y Tomás Ledesma se constituyen en fiadores solidarios, lisos, llanos "
                     "y principales pagadores de todas las obligaciones emergentes del presente acuerdo, con renuncia a los "
                     "beneficios de excusión y división."),
          ("Domicilios y jurisdicción", "Las partes constituyen domicilios en los indicados en el encabezado y se someten a los "
                                        "tribunales nacionales en lo comercial de la Ciudad Autónoma de Buenos Aires.")]
    for i, (t, x) in enumerate(cl, 1):
        st.append(P(f"<b>{i}. {t}.</b> {x}"))
    st += [Spacer(1, 4 * mm), P("Aprobado por el Comité de Crédito Empresas el 13/12/2024 - Calificación interna: B+ - "
                                "Oficial de cuenta: Lic. Diego Arismendi.", "s"), Spacer(1, 6 * mm),
           D.table([[D.Signature("acu-vp", w=40 * mm, h_=11 * mm), D.Signature("acu-tl", w=40 * mm, h_=11 * mm, color="#202020"),
                     D.Signature("acu-bk", w=40 * mm, h_=11 * mm, color="#8C1D18")],
                    ["Valeria Ponce\nSocia gerente y fiadora", "Tomás Ledesma\nFiador", "Banco del Plata Austral S.A.\nApoderado"]],
                   [57 * mm, 57 * mm, 57 * mm], header=False, grid=False, S=S)]
    path = os.path.join(ADM, "Banco", "Acuerdo de descubierto 2025 - Banco del Plata Austral (firmado).pdf")
    D.scan_story(path, st, seed="acuerdo25", when=d + dt.timedelta(days=2), margins=(22, 22, 30, 20), on_page=BANK_LH)
    return reg(path, "Acuerdo de giro en descubierto (firmado, escaneado)", d, f"límite {F.OVERDRAFT_LIMIT}")


def confirmacion(year):
    cut = Dt(year, 12, 31)
    if year == 2024:
        b, _ = F.opening()
    else:
        b = F.balances(cut)
    cta = b.get("1.1.1.02", ZERO)
    usd = b.get("1.1.1.03", ZERO)
    req = Dt(year + 1, 2, 17 if year == 2024 else 12)
    ans = req + dt.timedelta(days=16)
    from .eecc import AUDITOR
    st = [P(f"Ciudad Autónoma de Buenos Aires, {fecha_larga(ans)}", "r"), Spacer(1, 4 * mm),
          P(f"Señor<br/>Cdor. {AUDITOR}<br/>Sarmiento & Galván S.R.L.<br/>Av. Callao 1046, 5° piso - CABA", "n"),
          Spacer(1, 3 * mm), P(f"<b>Ref.: Confirmación de saldos al {fmt_d(cut)} - {RAZON.upper()} - CUIT {CUIT}</b>", "n"),
          Spacer(1, 2 * mm),
          P(f"En respuesta al pedido de confirmación firmado por nuestro cliente con fecha {fmt_d(req)}, le informamos que, según "
            f"nuestros registros, al cierre de operaciones del día {fmt_d(cut)} el cliente de la referencia mantenía las "
            "siguientes cuentas y operaciones con este Banco:"),
          D.table([["Producto", "Número", "Moneda", "Saldo", "Naturaleza"],
                   ["Cuenta corriente", CTA, "Pesos", ars(abs(cta)), "Acreedor (a favor del cliente)" if cta >= 0 else "Deudor"],
                   ["Caja de ahorro", CTA_USD, "Dólares", "US$ " + D.num(usd), "Acreedor (a favor del cliente)"],
                   ["Acuerdo de giro en descubierto", CTA, "Pesos", f"Límite {ars(F.OVERDRAFT_LIMIT)}",
                    "Utilizado al cierre: $ 0,00"],
                   ["Tarjeta Visa Business (cuenta corporativa)", f"XXXX {CARD}", "Pesos",
                    ars(F.CARD_DIC_2024 if year == 2024 else sum(money(t["importe_ars"]) for t in TAR
                                                                 if t["fecha"][:7] == f"{year}-12")),
                    "Saldo del resumen cerrado al 31/12, a vencer"]],
                  [46 * mm, 30 * mm, 16 * mm, 36 * mm, 42 * mm], right=(3,), S=S, font_size=7.6),
          Spacer(1, 3 * mm),
          P("No registra préstamos, descuento de documentos, garantías otorgadas a favor de terceros, cauciones, plazos fijos "
            "ni otras operaciones vigentes a esa fecha. No existen embargos ni medidas cautelares sobre las cuentas."),
          P("Firmantes registrados: Valeria Ponce (DNI " + VALERIA_DNI + "), socia gerente, en forma individual" +
            (". Tomás Ledesma registrado como firmante conjunto desde el 23/03/2026." if year == 2025 and False else ".")),
          P("La presente se emite a solicitud del cliente, exclusivamente para ser utilizada por el auditor en el examen de los "
            "estados contables, y no implica responsabilidad alguna para el Banco ni para sus funcionarios.", "s"),
          Spacer(1, 6 * mm), D.Signature(f"conf{year}", w=42 * mm, h_=12 * mm, color="#8C1D18"),
          D.Stamp(["BANCO DEL PLATA AUSTRAL S.A.", "Suc. 0590 Palermo", "Gerencia"], seed=f"confst{year}", w=60 * mm,
                  h_=17 * mm, color="#8C1D18"),
          P("Lic. Diego Arismendi - Oficial de Negocios Empresas", "n")]
    path = os.path.join(ADM, "Banco", f"Confirmación de saldos al 31-12-{year}.pdf")
    D.scan_story(path, st, seed=f"conf{year}", when=ans + dt.timedelta(days=3), margins=(22, 22, 30, 20), on_page=BANK_LH)
    return reg(path, "Confirmación bancaria de saldos para el auditor", ans, f"al {cut}: cta. cte. {cta}, USD {usd}",
               importe=str(cta))


# ================================================================== services
def rent_copies():
    from . import arca as A
    out = []
    for r in REC:
        if r["proveedor"] != "S19":
            continue
        src = A.received_path(r)
        d = Dt.fromisoformat(r["fecha"])
        nm = [f"Factura alquiler {MESES[d.month - 1]} {d.year}.pdf", f"Alquiler Gorriti FC {int(r['numero'])} {MESES[d.month - 1][:3]}-{str(d.year)[2:]}.pdf",
              f"FC Benegas {d.month:02d}-{d.year}.pdf"][R("altn", r["id"]).randrange(3)]
        dst = os.path.join(ADM, "Servicios", "Alquiler", nm)
        D.ensure_dir(dst)
        shutil.copyfile(src, dst)
        out.append(reg(dst, "Factura de alquiler (copia del PDF recibido por mail)", d, r["id"], importe=r["total"]))
    return out


EXP_LH = letterhead("ADMINISTRACIÓN RIVAS & FERRO", f"{X.ADMINISTRADOR['razon']} · {X.ADMINISTRADOR['rpa']} · "
                                                     f"{X.ADMINISTRADOR['dom']} · {X.ADMINISTRADOR['tel']}", color="#455A64")


def expensas_doc(e, prev):
    y, m = map(int, e["periodo"].split("-"))
    gy, gm = map(int, e["gastos_de"].split("-"))
    S2 = D.styles(8)
    items = [[lab, ars(v)] for lab, v in e["items"]] + [["TOTAL GASTOS ORDINARIOS DEL MES", ars(e["total_consorcio"])]]
    st = [P(f"<b>{X.CONSORCIO['name'].upper()}</b> - CUIT {X.CONSORCIO['cuit']}", "n"),
          P(f"<b>LIQUIDACIÓN DE EXPENSAS - {MESES[m - 1].upper()} {y}</b> (gastos de {MESES[gm - 1]} {gy})", "h2"),
          D.table([["Concepto", "Importe"]] + items, [130 * mm, 40 * mm], right=(1,), S=S2, bold_rows=(-1,), font_size=7.6)]
    if e["extra_consorcio"]:
        st += [Spacer(1, 2 * mm), D.table([["Expensas extraordinarias (a cargo de los propietarios)", "Importe"],
                                           [e["extra_concepto"], ars(e["extra_consorcio"])]],
                                          [130 * mm, 40 * mm], right=(1,), S=S2, font_size=7.6)]
    fondo = sum(v for lab, v in e["items"] if lab == "Fondo de reserva")
    st += [Spacer(1, 2 * mm),
           P(f"Fondo de reserva acumulado al cierre: {ars(X.q(fondo * (12 + (y - 2025) * 12 + m)))}. Encargado: Sr. Ramón "
             "Villalba. Próxima asamblea ordinaria: segunda quincena de abril.", "s"),
           Spacer(1, 4 * mm), P("<b>ESTADO DE CUENTA POR UNIDAD FUNCIONAL - UF 6 (2° piso, oficina)</b>"),
           D.kv_table([("Propietario", "BENEGAS RAUL HERNAN"), ("Ocupante", "BROTE SUR COMUNICACION S.R.L. (inquilino)"),
                       ("Porcentual", f"{D.num(X.CONSORCIO['coef'])} %")], [45 * mm, 125 * mm], S=S2, grid=True)]
    rows = [["Concepto", "Importe"]]
    if prev:
        ptot = prev["ordinarias"] + prev["extraordinarias"]
        rows.append([f"Saldo anterior (liquidación {MESES[int(prev['periodo'][5:]) - 1]} {prev['periodo'][:4]})", ars(ptot)])
        if prev["recargo"]:
            rows.append(["Recargo por pago al 2° vencimiento (3 % s/ ordinarias)", ars(prev["recargo"])])
        rows.append([f"Pago {fmt_d(prev['pago_fecha'])} - transferencia BROTE SUR COMUNICACION SRL", f"-{ars(prev['pago_importe'])}"])
        if prev["extraordinarias"]:
            rows.append([f"Pago {fmt_d(prev['emision'] + dt.timedelta(days=5))} - transferencia BENEGAS RAUL H.",
                         f"-{ars(prev['extraordinarias'])}"])
        rows.append(["Saldo al cierre", "$ 0,00"])
    else:
        rows.append(["Saldo anterior", "$ 0,00"])
    rows.append([f"Expensas ordinarias {MESES[m - 1]} {y}", ars(e["ordinarias"])])
    if e["extraordinarias"]:
        rows.append([f"Expensas extraordinarias: {e['extra_concepto']}", ars(e["extraordinarias"])])
    total = e["ordinarias"] + e["extraordinarias"]
    rows.append(["TOTAL A PAGAR", ars(total)])
    st += [D.table(rows, [130 * mm, 40 * mm], right=(1,), S=S2, bold_rows=(-1,), font_size=7.6), Spacer(1, 2 * mm),
           D.table([["1° vencimiento", "2° vencimiento (recargo 3 %)", "Forma de pago"],
                    [f"{fmt_d(e['vto1'])} - {ars(total)}", f"{fmt_d(e['vto2'])} - {ars(X.q(total * Decimal('1.03')))}",
                     f"Transferencia a {X.ADMINISTRADOR['banco']} CBU {X.ADMINISTRADOR['cbu']} (alias "
                     f"{X.ADMINISTRADOR['alias']}). Informar el pago a {X.ADMINISTRADOR['mail']} indicando UF 6."]],
                   [40 * mm, 45 * mm, 85 * mm], S=S2, font_size=7.4),
           Spacer(1, 2 * mm),
           P("Las expensas extraordinarias corresponden al propietario de la unidad. Los pagos posteriores al 1° vencimiento "
             "devengan el recargo informado. Liquidación emitida conforme Ley 941 CABA y Reglamento de Copropiedad.", "s")]
    nm = [f"Expensas Gorriti 4870 {MESES[m - 1]} {y}.pdf", f"expensas {MESES[m - 1][:3]} {y}.pdf",
          f"Liquidacion expensas UF6 {y}-{m:02d}.pdf"][R("expn", e["periodo"]).randrange(3)]
    path = os.path.join(ADM, "Servicios", "Expensas", nm)
    D.build_pdf(path, st, title=f"Expensas {MESES[m - 1]} {y}", author="Rivas & Ferro", creator="Sistema Consorcios",
                margins=(20, 20, 30, 18), on_page=EXP_LH, page_numbers="Página {p} de {n}")
    return reg(path, "Liquidación de expensas (Gorriti 4870, UF 6)", e["emision"], e["periodo"],
               importe=str(e["ordinarias"]))


def build_expensas(samples=False):
    out, prev = [], None
    for e in X.EXPENSAS:
        if not samples or e["periodo"] in ("2025-04", "2025-09"):
            out.append(expensas_doc(e, prev))
        prev = e
    return out


LUZ_LH = letterhead(X.DISTRIB["name"].upper(), f"CUIT {X.DISTRIB['cuit']} · {X.DISTRIB['dom']} · Atención comercial "
                                               f"{X.DISTRIB['tel']} · {X.DISTRIB['web']}", color="#F57F17", mark="circle")


def luz_doc(x):
    st = [D.table([[P("<b>FACTURA B</b> - Cód. 006", "n"), P(f"N° {x['factura']}<br/>Fecha de emisión: {fmt_d(x['emision'])}", "r")]],
                  [85 * mm, 85 * mm], header=False, grid=False, S=S),
          D.kv_table([("Titular", X.LUZ_TITULAR), ("Condición IVA", "Responsable Monotributo"),
                      ("Domicilio de suministro", "Gorriti 4870 Piso 2 Dto. UF 6 - CABA (C1414)"),
                      ("N° de cliente", X.LUZ_CLIENTE), ("Medidor", X.LUZ_MEDIDOR), ("Tarifa", X.LUZ_TARIFA),
                      ("Período de consumo", f"{fmt_d(x['desde'])} al {fmt_d(x['hasta'])} ({x['dias']} días)")],
                     [50 * mm, 120 * mm], S=S, grid=True), Spacer(1, 3 * mm),
          D.table([["Lectura anterior", "Lectura actual", "Consumo (kWh)", "Promedio diario"],
                   [f"{x['lect_ant']:,}".replace(",", "."), f"{x['lect_act']:,}".replace(",", "."),
                    f"{x['kwh']:,}".replace(",", "."), D.num(Decimal(x["kwh"]) / x["dias"], 1)]],
                  [42 * mm] * 4, right=(0, 1, 2, 3), S=S), Spacer(1, 3 * mm),
          D.table([["Concepto", "Importe"], ["Cargo fijo", ars(x["cargo_fijo"])],
                   [f"Cargo variable: {x['kwh']} kWh x $ {D.num(x['precio_kwh'], 4)}", ars(x["cargo_variable"])],
                   ["Subtotal energía", ars(x["cargo_fijo"] + x["cargo_variable"])],
                   ["IVA 27 %", ars(x["iva"])], ["Contribución municipal (6,383 %)", ars(x["contrib_municipal"])],
                   ["Ley 23.681 (0,6 %)", ars(x["ley_23681"])], ["TOTAL A PAGAR", ars(x["total"])]],
                  [130 * mm, 40 * mm], right=(1,), S=S, bold_rows=(-1,)),
          Spacer(1, 2 * mm),
          P(f"<b>Vencimiento: {fmt_d(x['vto'])}</b> - Adherida a débito automático: el importe se debitará en la cuenta "
            "informada por el titular en la fecha de vencimiento.", "n"),
          P(f"Régimen de Transparencia Fiscal al Consumidor (Ley 27.743): IVA contenido {ars(x['iva'])}; otros impuestos "
            f"nacionales indirectos {ars(x['ley_23681'])}.", "s"),
          P(f"CAE N° {x['cae']} - Vto. CAE {fmt_d(x['emision'] + dt.timedelta(days=10))}", "s"),
          Spacer(1, 3 * mm),
          D.table([["Historial de consumo (kWh)"] + [""] * 5,
                   *[[f"Bim. {i + 1}", ""] + [""] * 4 for i in range(0)]], [170 * mm / 6] * 6, S=S, font_size=6.5)
          if False else Spacer(1, 1)]
    hist = [l for l in X.LUZ if l["emision"] <= x["emision"]][-6:]
    st.append(D.table([["Período"] + [h["hasta"].strftime("%m/%y") for h in hist],
                       ["kWh"] + [str(h["kwh"]) for h in hist]], [28 * mm] + [24 * mm] * len(hist), S=S, font_size=7))
    d = x["hasta"]
    nm = [f"Factura luz {MESES[d.month - 2 if d.month > 1 else 11][:3]}-{MESES[d.month - 1][:3]} {d.year}.pdf",
          f"luz gorriti {x['emision'].strftime('%m-%Y')}.pdf", f"Electro Metropolitana {x['factura']}.pdf"][
        R("luzn", x["factura"]).randrange(3)]
    path = os.path.join(ADM, "Servicios", "Luz", nm)
    D.build_pdf(path, st, title=f"Factura B {x['factura']}", author=X.DISTRIB["name"], creator="Oficina Virtual",
                margins=(20, 20, 30, 18), on_page=LUZ_LH)
    return reg(path, "Factura de energía eléctrica (a nombre del locador)", x["emision"], x["factura"],
               importe=str(x["total"]))


def fibra_doc(r):
    from .cx_serv import FIB_LH
    d = Dt.fromisoformat(r["fecha"])
    from .base import PAG
    pays = [p for p in PAG if p["comprobante"] == r["id"]]
    deb = Dt.fromisoformat(pays[0]["fecha"]) if pays else None
    rr = R("fib", r["id"])
    gb = rr.randint(1450, 2900)
    mins = rr.randint(380, 920)
    st = [P(f"<b>MI FIBRA - RESUMEN DE SERVICIO {MESES[d.month - 1].upper()} {d.year}</b>", "h2"),
          D.kv_table([("Cliente", "BROTE SUR COMUNICACION S.R.L."), ("N° de cliente", "2084471"),
                      ("Domicilio de instalación", "Gorriti 4870, 2° piso - CABA"),
                      ("Plan", "Pyme Fibra 1 Gb simétrico + IP fija + Telefonía IP 4 líneas (central virtual)"),
                      ("Medio de pago", f"Débito automático cta. cte. Banco del Plata Austral ****{CBU[-4:]}")],
                     [50 * mm, 120 * mm], S=S, grid=True), Spacer(1, 3 * mm),
          D.table([["Uso del período", "Valor"], ["Tráfico de datos (descarga + subida)", f"{gb:,} GB".replace(",", ".")],
                   ["Disponibilidad del enlace", f"{D.num(Decimal(rr.randint(9970, 9999)) / 100)} %"],
                   ["Llamadas salientes a fijos y móviles", f"{mins} minutos"],
                   ["Llamadas entrantes atendidas por la central", f"{rr.randint(140, 420)}"]], [110 * mm, 60 * mm], S=S),
          Spacer(1, 3 * mm),
          D.table([["Comprobante", "Emisión", "Importe", "Débito"],
                   [f"Factura A {int(r['pv']):04d}-{int(r['numero']):08d}", fmt_d(d), ars(money(r["total"])),
                    fmt_d(deb) if deb else "programado"]], [60 * mm, 35 * mm, 40 * mm, 35 * mm], right=(2,), S=S),
          Spacer(1, 2 * mm),
          P("El comprobante fiscal se emite electrónicamente y queda registrado en ARCA a nombre del cliente. Este resumen es "
            "informativo y no reemplaza a la factura.", "s")]
    path = os.path.join(ADM, "Servicios", "Internet y telefonía", f"Fibra Urbana resumen servicio {d.strftime('%m-%Y')}.pdf")
    D.build_pdf(path, st, title=f"Resumen {d.strftime('%m-%Y')}", author="Fibra Urbana", creator="Mi Fibra",
                margins=(22, 22, 30, 20), on_page=FIB_LH)
    return reg(path, "Resumen de servicio Fibra Urbana (no es la factura)", d, r["id"], importe=r["total"])


LIM_MONTHS = [(2025, 2), (2025, 5), (2025, 7), (2025, 10), (2025, 12), (2026, 3), (2026, 6), (2026, 9), (2026, 11)]


def limpieza_doc(y, m):
    from .cx_serv import LIM_DIR
    rr = R("lim", y, m)
    days = [Dt(y, m, k) for k in range(1, month_end(y, m).day + 1)
            if Dt(y, m, k).weekday() in (0, 2, 4) and Dt(y, m, k) not in F.HOL_AR]
    oper = rr.choice(["Norma Benítez", "Graciela Ojeda", "Rosa Quispe"])
    rows = [["Fecha", "Día", "Ingreso", "Egreso", "Operaria", "Firma operaria", "Conforme Brote Sur"]]
    for d in days:
        rows.append([fmt_d(d), ["lun", "mar", "mié", "jue", "vie"][d.weekday()], "08:0" + str(rr.randint(0, 9)),
                     f"11:{rr.randint(0, 9):02d}", oper, "", ""])
    rec = next(r for r in REC if r["proveedor"] == "S21" and r["fecha"][:7] == f"{y}-{m:02d}")
    st = [P("<b>LIMPIEZAS INTEGRALES NORTE S.R.L.</b> - Parte mensual de servicio", "h2"),
          D.kv_table([("Cliente", "Brote Sur Comunicación S.R.L. - Gorriti 4870, 2° piso"), ("Mes", f"{MESES[m - 1]} {y}"),
                      ("Frecuencia contratada", "Lunes, miércoles y viernes hábiles, 8 a 11 h, una operaria"),
                      ("Servicios prestados", f"{len(days)} visitas ({len(days) * 3} horas)"),
                      ("Factura del mes", f"A {int(rec['pv']):04d}-{int(rec['numero']):08d} (débito automático)")],
                     [50 * mm, 120 * mm], S=S, grid=True), Spacer(1, 3 * mm),
          D.table(rows, [22 * mm, 12 * mm, 16 * mm, 16 * mm, 34 * mm, 34 * mm, 36 * mm], S=S, font_size=7.4),
          Spacer(1, 4 * mm), P("Observaciones: " + rr.choice(["sin novedad.", "reposición de bolsas de residuos a cargo del "
                                                                "cliente.", "se solicitó limpieza de vidrios exteriores "
                                                                "(adicional, se cotiza aparte).", "la operaria titular tuvo "
                                                                "un reemplazo una semana."]), "n"),
          Spacer(1, 6 * mm),
          D.table([[D.Signature(f"lim{y}{m}", w=36 * mm, h_=10 * mm), D.Signature(f"limbs{y}{m}", w=36 * mm, h_=10 * mm,
                                                                                    color="#202020")],
                   ["Supervisora Limpiezas Integrales Norte", "Conforme: " + ("Luciano Ferreyra" if (y, m) >= (2026, 3)
                                                                             else "Carolina Méndez")]],
                  [85 * mm, 85 * mm], header=False, grid=False, S=S)]
    nm = [f"Parte limpieza {MESES[m - 1]} {y}.pdf", f"planilla limpieza {m:02d}-{y} firmada.pdf"][R("limn", y, m).randrange(2)]
    path = os.path.join(ADM, "Servicios", "Limpieza", nm)
    D.scan_story(path, st, seed=f"lim{y}{m}", when=month_end(y, m) + dt.timedelta(days=2), margins=(18, 18, 18, 18))
    return reg(path, "Parte mensual de servicio de limpieza (escaneado)", month_end(y, m), f"{y}-{m:02d}",
               importe=rec["total"])


# ================================================================== petty cash
CAJA_DIR = os.path.join(ADM, "Caja chica")


def caja_xlsx(y, m):
    cc = X.caja_month(y, m)
    fondo = X.FONDO[y]
    who = "Luciano Ferreyra" if (y, m) >= (2026, 3) else "Carolina Méndez"
    rows = [[f"Rendición de caja chica - {MESES[m - 1]} {y}"], [f"{RAZON} - Fondo fijo {ars(fondo)}"],
            [f"Responsable: {who}"], [],
            ["N°", "Fecha", "Comercio / proveedor", "Comprobante", "Detalle", "Rubro", "Cuenta", "Solicitó", "Importe"]]
    for k, c in enumerate(cc, 1):
        rows.append([k, c["fecha"], c["comercio"], {"tique": "Tique fiscal", "factura_b": "Factura B", "factura_c": "Factura C",
                                                   "recibo": "Recibo", "vale": "Vale (sin comprobante)"}[c["comprobante"]],
                     c["detalle"], X.CAT_LAB[c["categoria"]], c["cuenta"], ORG[c["responsable"]]["name"], c["importe"]])
    tot = sum((c["importe"] for c in cc), ZERO)
    n0 = len(rows)
    rows += [[], ["", "", "", "", "", "", "", "Total rendido", tot],
             ["", "", "", "", "", "", "", "Efectivo en caja (arqueo)", fondo - tot],
             ["", "", "", "", "", "", "", "Fondo fijo", fondo],
             ["", "", "", "", "", "", "", "Reposición solicitada", tot],
             [], [f"Reposición por extracción del {fmt_d(X.rendicion_date(y, m))} - Banco del Plata Austral cta. cte."]]
    if any(c["sin_comprobante"] for c in cc):
        rows.append(["Vale sin comprobante autorizado por Carolina (política de gastos, punto 4.6)."])
    res = [["Rubro", "Cuenta", "Importe"]]
    by = defaultdict(Decimal)
    for c in cc:
        by[(X.CAT_LAB[c["categoria"]], c["cuenta"])] += c["importe"]
    for (lab, acc), v in sorted(by.items()):
        res.append([lab, acc, v])
    res.append(["Total", "", tot])
    path = os.path.join(CAJA_DIR, f"Caja chica {y}-{m:02d}.xlsx")
    D.xlsx(path, [{"name": "Rendición", "rows": rows, "bold_rows": [0, 4], "widths": {"C": 30, "E": 46, "H": 22},
                   "formats": {1: "DD/MM/YYYY", 8: "#,##0.00"}},
                  {"name": "Resumen", "rows": res, "bold_rows": [0, len(res) - 1]}],
           creator=who, when=dt.datetime.combine(X.rendicion_date(y, m), dt.time(17, 30)))
    return reg(path, "Rendición mensual de caja chica", X.rendicion_date(y, m), f"{len(cc)} comprobantes", importe=str(tot))


def ticket_lines(c):
    rr = R("tk", c["id"])
    d = c["fecha"]
    hh = f"{rr.randint(8, 20):02d}:{rr.randint(0, 59):02d}"
    imp = D.num(c["importe"])
    from comun import cuit as mk_cuit
    cuit = mk_cuit(rr.choice(["20", "27", "30", "33"]), R("tk-cuit", c["comercio"]))
    if c["comprobante"] == "recibo":
        return [("RECIBO", "big"), (c["comercio"], "c"), ("", "sep"), (f"Fecha: {fmt_d(d)}", "l"),
                (f"Recibí de Brote Sur", "l"), (f"la suma de $ {imp}", "l"), (f"por: {c['detalle'][:30]}", "l"),
                ("", "sep"), ("firma ...........", "r")], True
    if c["comprobante"] == "vale":
        return [("VALE DE CAJA", "big"), (f"Fecha {fmt_d(d)}", "l"), (f"$ {imp}", "b"), (c["detalle"][:32], "l"),
                ("(se perdió el ticket)", "l"), ("Autorizó: Carolina", "l"), ("Recibió: " + ORG[c["responsable"]]["name"], "l")], True
    lines = [(c["comercio"][:30], "b"), (f"CUIT {cuit}", "c"), ("IVA RESPONSABLE INSCRIPTO" if c["comprobante"] != "factura_c"
                                                                else "RESPONSABLE MONOTRIBUTO", "c"),
             (f"Inicio act. 0{rr.randint(1, 9)}/20{rr.randint(10, 22)}", "c"), ("", "sep"),
             ({"tique": "TIQUE FACTURA B", "factura_b": "FACTURA B", "factura_c": "FACTURA C"}[c["comprobante"]], "b"),
             (f"P.V. {rr.randint(1, 9):05d} Nro. {rr.randint(1000, 99999):08d}", "c"), (f"Fecha {fmt_d(d)} Hora {hh}", "c"),
             ("A CONSUMIDOR FINAL", "c"), ("", "sep")]
    words = c["detalle"]
    k = rr.randint(2, 4) if c["categoria"] in ("comida", "oficina") else 1
    total = c["importe"]
    parts, acc = [], ZERO
    for i in range(k):
        v = total - acc if i == k - 1 else (total * Decimal(rr.uniform(0.15, 0.4)) / 10).quantize(Decimal(1)) * 10
        parts.append(v)
        acc += v
    ITEMS = {"comida": ["Agua mineral 2 L x6", "Gaseosa 2,25 L", "Sandwiches de miga x24", "Medialunas x12", "Café molido 500 g",
                        "Ensalada de frutas", "Menú del día", "Pizza muzzarella grande", "Empanadas x12", "Bebidas varias"],
             "oficina": ["Cinta de embalar", "Marcadores x4", "Resma A4 75 g", "Cartulina color x10", "Lámpara LED 9 W",
                         "Rollo de cocina x3", "Detergente 750 ml", "Precintos x100", "Pilas AA x4", "Alcohol en gel 1 L"]}
    labs = rr.sample(ITEMS.get(c["categoria"], ["x"]), k) if k > 1 else [words[:24]]
    for lab, v in zip(labs, parts):
        lines.append(((f"1 x {lab[:22]}", D.num(v)), "lr"))
    lines += [("", "sep"), (("TOTAL", f"$ {imp}"), "lr"), ((rr.choice(["EFECTIVO", "Efectivo"]), f"$ {imp}"), "lr"),
              ("", "sep")]
    if c["comprobante"] in ("tique", "factura_b"):
        iva = X.q(total - total / Decimal("1.21"))
        lines.append((("IVA contenido (Ley 27.743)", D.num(iva)), "lr"))
    lines += [(f"CAE {rr.randint(10 ** 13, 10 ** 14 - 1)}" if c["comprobante"] != "tique" else
               f"CF {rr.choice(['HAS', 'EPS', 'NCR'])}{rr.randint(1000000, 9999999)}", "c"), ("GRACIAS POR SU COMPRA", "c")]
    return lines, False


def ticket_file(c):
    lines, hand = ticket_lines(c)
    img = PH.ticket(lines, c["id"], handwritten=hand)
    d = c["fecha"]
    rr = R("tkn", c["id"])
    short = c["comercio"].split(" - ")[0].split("(")[0].strip().lower()
    style = rr.random()
    folder = os.path.join(CAJA_DIR, c["periodo"])
    if style < 0.35:
        nm = f"IMG_{d.strftime('%Y%m%d')}_{rr.randint(8, 20):02d}{rr.randint(0, 59):02d}{rr.randint(0, 59):02d}.jpg"
    elif style < 0.75:
        nm = f"ticket {short} {d.strftime('%d-%m')}.jpg"
    elif style < 0.9:
        nm = f"WhatsApp Image {d.isoformat()} at {rr.randint(9, 20)}.{rr.randint(10, 59)}.{rr.randint(10, 59)}.jpeg"
    else:
        nm = f"CamScanner {d.strftime('%d-%m-%Y')} {rr.randint(9, 19)}.{rr.randint(10, 59)}.pdf"
    path = os.path.join(folder, nm)
    PH.photographed(img, c["id"], path, when=d, scale=0.9)
    return reg(path, "Comprobante de caja chica (foto)", d, f"{c['id']} {c['comercio']}", importe=str(c["importe"]))


# ================================================================== registrations
ARCA_LH = letterhead("ARCA - Agencia de Recaudación y Control Aduanero", "Constancia generada por internet · verificable con "
                                                                         "el código de transacción", color="#0B3D91")
AGIP_LH = letterhead("AGIP - Administración Gubernamental de Ingresos Públicos", "Gobierno de la Ciudad de Buenos Aires · "
                                                                                 "Ingresos Brutos", color="#F9A825")


def insc_arca():
    d = Dt(2026, 9, 15)
    st = [P("<b>CONSTANCIA DE INSCRIPCIÓN</b>", "h2"), P(f"CUIT {CUIT} - {RAZON.upper()}"), Spacer(1, 2 * mm),
          D.kv_table([("Forma jurídica", "SOCIEDAD DE RESPONSABILIDAD LIMITADA"), ("Fecha de contrato social", "18/04/2016"),
                      ("Inscripción", "Inspección General de Justicia N° 4.218 L° 148 de S.R.L. (12/05/2016)"),
                      ("Mes de cierre", "12"), ("Domicilio fiscal", "GORRITI 4870 Piso:2 - CIUDAD AUTONOMA BUENOS AIRES - 1414"),
                      ("Domicilio fiscal electrónico", "Constituido")], [55 * mm, 115 * mm], S=S, grid=True),
          Spacer(1, 3 * mm), P("<b>Impuestos y regímenes</b>"),
          D.table([["Impuesto / régimen", "Desde"], ["GANANCIAS SOCIEDADES", "06-2016"], ["IVA", "06-2016"],
                   ["EMPLEADOR-APORTES SEG. SOCIAL", "03-2017"], ["REGIMENES DE INFORMACION", "06-2016"],
                   ["IMPUESTO A LOS DEBITOS Y CREDITOS BANCARIOS", "06-2016"]], [120 * mm, 50 * mm], S=S),
          Spacer(1, 3 * mm), P("<b>Actividades</b>"),
          D.table([["Código", "Descripción", "Orden", "Desde"],
                   ["731001", "SERVICIOS DE PUBLICIDAD", "1",
                    "06/2016"],
                   ["741000", "SERVICIOS DE DISEÑO ESPECIALIZADO", "2", "03/2019"],
                   ["591110", "PRODUCCION DE FILMES Y VIDEOCINTAS", "3", "09/2021"]],
                  [20 * mm, 110 * mm, 14 * mm, 26 * mm], S=S, font_size=7.4),
          Spacer(1, 4 * mm),
          P(f"La información contenida en la presente constancia está sujeta a verificación. Fecha de emisión: {fmt_d(d)} "
            f"11:{R('ia').randint(10, 59)}. Código de transacción: {D.h('arca-insc', n=12).upper()}", "s")]
    path = os.path.join(ADM, "Inscripciones", "Constancia de inscripción ARCA.pdf")
    D.build_pdf(path, st, title="Constancia de inscripción", author="ARCA", creator="Servicios web", margins=(20, 20, 30, 18),
                on_page=ARCA_LH)
    return reg(path, "Constancia de inscripción en ARCA", d, CUIT)


def insc_cuit():
    d = Dt(2026, 2, 3)
    st = [P("<b>CONSTANCIA DE CUIT</b>", "h2"),
          D.kv_table([("CUIT", CUIT), ("Denominación", RAZON.upper()), ("Tipo de persona", "JURÍDICA"),
                      ("Domicilio fiscal", "GORRITI 4870 PISO 2 - (1414) CIUDAD AUTONOMA BUENOS AIRES"),
                      ("Domicilio legal", "GORRITI 4870 PISO 2 - (1414) CIUDAD AUTONOMA BUENOS AIRES"),
                      ("Estado de la clave", "ACTIVO"), ("Fecha de alta", "02/06/2016")], [55 * mm, 115 * mm], S=S, grid=True),
          Spacer(1, 3 * mm),
          P(f"Consulta realizada el {fmt_d(d)}. Constancia válida para ser presentada ante terceros. Verificación: "
            f"{D.h('cuit-const', n=10).upper()}", "s")]
    path = os.path.join(ADM, "Inscripciones", "Constancia de CUIT con domicilio fiscal.pdf")
    D.build_pdf(path, st, title="Constancia de CUIT", author="ARCA", creator="Servicios web", margins=(20, 20, 30, 18),
                on_page=ARCA_LH)
    return reg(path, "Constancia de CUIT con domicilio fiscal", d, CUIT)


def insc_mipyme():
    d = Dt(2026, 5, 12)
    st = [P("<b>CERTIFICADO MiPyME</b>", "h2"),
          P("Registro de Empresas MiPyMES - Secretaría de la Pequeña y Mediana Empresa"), Spacer(1, 2 * mm),
          D.kv_table([("CUIT", CUIT), ("Razón social", RAZON.upper()), ("Categoría", "PEQUEÑA"), ("Sector", "SERVICIOS"),
                      ("Actividad principal", "731001 - Servicios de publicidad"),
                      ("Promedio de ventas (últimos 3 ejercicios)", "Dentro del límite de la categoría Pequeña - Servicios"),
                      ("Vigencia", "Desde 12/05/2026 hasta 30/04/2027"), ("N° de registro", f"{R('mipyme').randint(100000, 999999)}")],
                     [65 * mm, 105 * mm], S=S, grid=True), Spacer(1, 3 * mm),
          P("El presente certificado acredita la condición de Micro, Pequeña o Mediana Empresa a los fines de los beneficios "
            "previstos por la normativa vigente (entre otros, pago diferido del IVA a 90 días y cómputo del impuesto sobre los "
            "créditos y débitos bancarios). Se renueva automáticamente con la presentación de la declaración jurada de "
            "Ganancias del ejercicio.", "j")]
    path = os.path.join(ADM, "Inscripciones", "Certificado MiPyME 2026.pdf")
    D.build_pdf(path, st, title="Certificado MiPyME", author="Registro MiPyME", creator="Servicios web", margins=(20, 20, 30, 18),
                on_page=ARCA_LH)
    return reg(path, "Certificado MiPyME", d, "Pequeña - Servicios")


def insc_iibb():
    d = Dt(2026, 3, 9)
    st = [P("<b>CONSTANCIA DE INSCRIPCIÓN - IMPUESTO SOBRE LOS INGRESOS BRUTOS</b>", "h2"),
          D.kv_table([("Contribuyente", RAZON.upper()), ("CUIT", CUIT), ("N° de inscripción", IIBB.replace("Local CABA ", "")),
                      ("Régimen", "Contribuyente local - Régimen general"), ("Fecha de inscripción", "01/06/2016"),
                      ("Domicilio fiscal", "Gorriti 4870 Piso 2 - CABA (C1414)")], [55 * mm, 115 * mm], S=S, grid=True),
          Spacer(1, 3 * mm),
          D.table([["Código NAES", "Actividad", "Alícuota"], ["731001", "Servicios de publicidad", "5,00 %"],
                   ["741000", "Servicios de diseño especializado", "5,00 %"]], [26 * mm, 110 * mm, 34 * mm], S=S),
          Spacer(1, 3 * mm),
          P("Padrón de regímenes generales de recaudación: alícuota de retención 1,50 % - alícuota de percepción 1,00 % "
            f"(vigencia {MESES[d.month - 1]} {d.year}).", "j"),
          P(f"Constancia emitida el {fmt_d(d)}. Código de verificación {D.h('agip', n=10).upper()}.", "s")]
    path = os.path.join(ADM, "Inscripciones", "Constancia IIBB CABA.pdf")
    D.build_pdf(path, st, title="Constancia IIBB", author="AGIP", creator="AGIP web", margins=(20, 20, 30, 18), on_page=AGIP_LH)
    return reg(path, "Constancia de inscripción en Ingresos Brutos CABA", d, IIBB)


def insc_cbu():
    d = Dt(2025, 2, 10)
    st = [P("<b>CERTIFICADO DE CBU</b>", "h2"),
          P(f"Ciudad Autónoma de Buenos Aires, {fecha_larga(d)}"), Spacer(1, 2 * mm),
          P("Certificamos que la cuenta que se detalla se encuentra abierta y operativa en esta entidad:"),
          D.kv_table([("Titular", RAZON.upper()), ("CUIT", CUIT), ("Tipo de cuenta", "Cuenta corriente en pesos"),
                      ("Número", CTA), ("CBU", CBU), ("Alias", "BROTESUR.CTACTE.PLATA"), ("Sucursal", "0590 - Palermo"),
                      ("SWIFT (transferencias del exterior)", f"{SWIFT} - cuenta en dólares N° {CTA_USD}")],
                     [65 * mm, 105 * mm], S=S, grid=True), Spacer(1, 6 * mm),
          D.Signature("cbu-bk", w=40 * mm, h_=11 * mm, color="#8C1D18"), P("Banco del Plata Austral S.A. - Sucursal Palermo", "n")]
    path = os.path.join(ADM, "Inscripciones", "Certificado CBU Banco del Plata Austral.pdf")
    D.build_pdf(path, st, title="Certificado CBU", author="Banco del Plata Austral", creator="Home Banking Empresas",
                margins=(22, 22, 30, 20), on_page=BANK_LH)
    return reg(path, "Certificado de CBU", d, CBU)


def insc_modelo():
    d = Dt(2026, 2, 18)
    st = [P("<b>FICHA DE PROVEEDOR - DATOS PARA ALTA</b>", "h2"),
          P("Brote Sur Comunicación S.R.L. - información para el registro en su sistema de proveedores"), Spacer(1, 2 * mm),
          D.kv_table([("Razón social", RAZON), ("Nombre de fantasía", "Brote Sur"), ("CUIT", CUIT),
                      ("Condición frente al IVA", "Responsable Inscripto"), ("Ingresos Brutos", f"{IIBB} (régimen general)"),
                      ("Ganancias", "Sociedad - inscripta"), ("Certificado MiPyME", "Pequeña - Servicios (vigente)"),
                      ("Domicilio fiscal y comercial", DOM), ("Teléfono", TEL), ("Web", WEB),
                      ("Inicio de actividades", fmt_d(INICIO_ACT)), ("Actividad", "731001 - Servicios de publicidad"),
                      ("Contacto comercial", "Julieta Sosa - julieta@brotesur.com.ar"),
                      ("Contacto administración y cobranzas", "Carolina Méndez / Luciano Ferreyra - administracion@brotesur.com.ar"),
                      ("Cuenta para pagos en pesos (preferida)", f"Mercado Pago - CVU {CVU} - alias {ALIAS_MP}"),
                      ("Cuenta bancaria en pesos", f"{BANCO} - cta. cte. {CTA} - CBU {CBU}"),
                      ("Pagos del exterior", f"{BANCO} - SWIFT {SWIFT} - cuenta en USD {CTA_USD}"),
                      ("Envío de órdenes de pago y certificados de retención", "administracion@brotesur.com.ar")],
                     [65 * mm, 105 * mm], S=S, grid=True), Spacer(1, 3 * mm),
          P("Se adjuntan: constancia de inscripción en ARCA, constancia de Ingresos Brutos CABA, certificado MiPyME, certificado "
            "de CBU. Brote Sur no está exenta ni excluida de regímenes de retención.", "s")]
    path = os.path.join(ADM, "Inscripciones", "Formulario alta proveedor (modelo).pdf")
    D.build_pdf(path, st, title="Ficha de proveedor", author="Carolina Méndez", creator="Microsoft Word",
                margins=(22, 22, 26, 20), on_page=bs_letterhead)
    return reg(path, "Ficha de alta de proveedor (modelo propio)", d, "")


def run(samples=False):
    out = []
    out += build_card(samples)
    out += [acuerdo_descubierto(), confirmacion(2024), confirmacion(2025)]
    rents = rent_copies()
    out += rents[:1] if samples else rents
    out += build_expensas(samples)
    for x in (X.LUZ[:1] if samples else X.LUZ):
        out.append(luz_doc(x))
    fib = [r for r in REC if r["proveedor"] == "S20"]
    for r in (fib[:1] if samples else fib):
        out.append(fibra_doc(r))
    for y, m in (LIM_MONTHS[:1] if samples else LIM_MONTHS):
        out.append(limpieza_doc(y, m))
    for y, m in X.PERIOD:
        if samples and (y, m) != (2025, 10):
            continue
        out.append(caja_xlsx(y, m))
        for c in X.caja_month(y, m):
            out.append(ticket_file(c))
    out += [insc_arca(), insc_mipyme(), insc_iibb(), insc_cbu(), insc_cuit(), insc_modelo()]
    return out
