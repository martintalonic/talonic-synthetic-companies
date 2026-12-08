"""Supplier agreements II: production and office services (rental house, production company, printer, cleaning,
internet/telephony) and the supplier registration forms. Every amount ties to comprobantes_recibidos."""
import datetime as dt
import os
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_RIGHT, TA_CENTER
from reportlab.platypus import Spacer, PageBreak, Table, TableStyle, KeepTogether

from .base import D, SUP, SUP_DOM, REC, PROY, CLI, PEOPLE, dd, money, MESES, CUIT, R, IPC, CBU, BANCO, CVU
from .contratos import S, J, esc, grid, letras, pesos, dni, VALERIA_DNI, STAMP_BS
from .cx_base import short
from .cx_base import (CX, BS_HEAD, BS_DOM, BS_VALERIA, party, contract_story, initials_for, page_fn, emit, ars, dnum,
                      dni_from_cuit, en_dias, letterhead, bs_letterhead, sig_block, q0, add_months, REGISTRY)

mm = D.mm
PROV = os.path.join(CX, "Proveedores")
ST_R = ParagraphStyle("tr", parent=S["t"], alignment=TA_RIGHT)
ST_RB = ParagraphStyle("trb", parent=ST_R, fontName="Times-Bold")
ST_SMALL = ParagraphStyle("sm", parent=S["j"], fontSize=7.6, leading=9.4, spaceAfter=2.6)
ST_SMALL_B = ParagraphStyle("smb", parent=ST_SMALL, fontName="Times-Bold", spaceBefore=3, keepWithNext=1)
HV = ParagraphStyle("hv", parent=S["t"], fontName="Helvetica", fontSize=8, leading=10)
HVB = ParagraphStyle("hvb", parent=HV, fontName="Helvetica-Bold")
HVR = ParagraphStyle("hvr", parent=HV, alignment=TA_RIGHT)
HVRB = ParagraphStyle("hvrb", parent=HVR, fontName="Helvetica-Bold")
HVT = ParagraphStyle("hvt", parent=HV, fontName="Helvetica-Bold", fontSize=13, leading=16)


def RP(x, b=False):
    return D.P(x, ST_RB if b else ST_R, markup=True)


def H(x, st=HV):
    return D.P(x, st, markup=True)


def cpi(d):
    idx = {r["mes"]: Decimal(r["indice"]) for r in IPC}
    return idx[f"{d.year}-{d.month:02d}"]


def cpi_f(d):
    return cpi(d) / cpi(dt.date(2025, 1, 1))


def recs(code):
    return [r for r in sorted(REC, key=lambda x: (x["fecha"], x["id"])) if r["proveedor"] == code]


def biz_back(d, n):
    while n > 0:
        d -= dt.timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def biz_fwd(d, n):
    while n > 0:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


# Shoot days as the project trackers in Clientes/ tell them, where they differ from the invoice-driven default.
SHOOT = {"P-25-01": dt.date(2025, 1, 23), "P-25-02": dt.date(2025, 2, 27), "P-25-07": dt.date(2025, 7, 29),
         "P-25-09": dt.date(2025, 8, 14), "P-26-09": dt.date(2026, 7, 14)}
RENT_OUT = {"P-25-01": dt.date(2025, 1, 24), "P-25-02": dt.date(2025, 3, 12), "P-25-07": dt.date(2025, 7, 29),
            "P-25-09": dt.date(2025, 8, 14), "P-26-09": dt.date(2026, 7, 14)}
FARO_DAYS = {"P-25-01": 1, "P-25-02": 2, "P-25-09": 1}
FARO_LOC = {"P-25-02": "en la finca de Bodega Cuesta Alta, Perdriel, Luján de Cuyo (Mendoza)",
            "P-26-02": "en Bodega Cuesta Alta, Perdriel, Luján de Cuyo (Mendoza)"}


def hv_grid(rows, widths, header=True, right=(), bold_rows=(), zebra=False, font=8):
    st_n = ParagraphStyle("hg", parent=HV, fontSize=font, leading=font * 1.25)
    st_b = ParagraphStyle("hgb", parent=st_n, fontName="Helvetica-Bold")
    st_r = ParagraphStyle("hgr", parent=st_n, alignment=TA_RIGHT)
    st_rb = ParagraphStyle("hgrb", parent=st_r, fontName="Helvetica-Bold")
    data = []
    for i, r in enumerate(rows):
        b = (header and i == 0) or i in bold_rows or (i - len(rows)) in bold_rows
        data.append([c if hasattr(c, "wrap") else D.P(str(c), (st_rb if b else st_r) if j in right else (st_b if b else st_n),
                                                    markup=True) for j, c in enumerate(r)])
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    sty = [("LINEBELOW", (0, 0), (-1, -1), 0.3, colors.HexColor("#BBBBBB")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
           ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
           ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]
    if header:
        sty += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E9ECEF")), ("LINEBELOW", (0, 0), (-1, 0), 0.8, colors.black)]
    t.setStyle(TableStyle(sty))
    return t


def cbu(bank, branch, account, key=""):
    b1 = f"{bank:03d}{branch:04d}"
    w1 = [7, 1, 3, 9, 7, 1, 3]
    d1 = (10 - sum(int(a) * w for a, w in zip(b1, w1)) % 10) % 10
    b2 = f"{account:013d}"
    w2 = [3, 9, 7, 1, 3, 9, 7, 1, 3, 9, 7, 1, 3]
    d2 = (10 - sum(int(a) * w for a, w in zip(b2, w2)) % 10) % 10
    return f"{b1}{d1}{b2}{d2}"


# Fictional banks of the counterparties (names and codes not used by real Argentine banks)
FICT_BANKS = {"S15": ("Banco Cooperativo Ribereño", 437), "S16": ("Banco Mercantil del Sudeste S.A.", 452),
              "S18": ("Banco Cooperativo Ribereño", 437), "S20": ("Banco Patagónico Federal S.A.", 466),
              "S21": ("Banco Mercantil del Sudeste S.A.", 452), "S22": ("Banco Patagónico Federal S.A.", 466),
              "S27": ("Banco Patagónico Federal S.A.", 466)}


def sup_cbu(code):
    name, bank = FICT_BANKS[code]
    rr = R("cbu", code)
    return name, cbu(bank, rr.randint(100, 899), rr.randint(10 ** 11, 10 ** 12))


# ================================================================== S18 Rental Luz y Cámara
RENTAL = SUP["S18"]
RENTAL_DIR = os.path.join(PROV, "Rental Luz y Camara")
RENTAL_LH = letterhead("RENTAL LUZ Y CÁMARA S.A.", "Alquiler de equipos de cine, foto e iluminación · Av. Warnes 1435 · "
                       "C1414 CABA · (011) 4857-3310 · reservas@rentalluzycamara.com.ar", color="#B5651D", mark="circle")
RENTAL_SIGNER = ("Gabriel Ortiz", "Gerente comercial")
RENTAL_DEPOT = ["Ramiro Sosa", "Iván Correa", "Matías Peralta"]
# daily rates at January 2025 (ARS, net of VAT)
RENTAL_CAT = [
    ("CAM-014", "Kit cámara mirrorless full frame 4K (cuerpo, 3 baterías, 2 tarjetas 128 GB, cargador)", 58000),
    ("OPT-022", "Lente zoom 24-70 mm f/2.8", 24000), ("OPT-031", "Lente 85 mm f/1.4", 18000),
    ("OPT-040", "Lente macro 100 mm f/2.8", 17000),
    ("ILU-105", "Kit LED 300 W bicolor con softbox y grilla", 32000), ("ILU-112", "Panel LED bicolor 1x1 (60 W) con batería V-mount", 18000),
    ("ILU-118", "Fresnel LED 200 W con viseras", 22000), ("ILU-130", "Tubo LED RGB 120 cm (par) con DMX", 16000),
    ("ILU-141", "Reflector plegable 5 en 1 (110 cm)", 4000),
    ("GRI-201", "Pie C-stand con brazo y rótula (x4)", 16000), ("GRI-210", "Kit banderas, difusores y bastidores 60x90", 10000),
    ("GRI-220", "Fondo infinito papel 2,72 m (blanco o color) con soportes", 14000),
    ("SOP-305", "Trípode fluido de video con cabezal", 14000), ("SOP-312", "Gimbal estabilizador 3 ejes", 22000),
    ("MON-401", "Monitor de campo 7\" con baterías", 12000), ("SON-505", "Kit 2 micrófonos corbateros inalámbricos", 20000),
    ("ELE-601", "Kit alargues, zapatillas y cable de tierra", 5000), ("ELE-610", "Baterías V-mount 150 Wh (x4) con cargador", 12000),
]


def rental_items(r):
    """Deterministic equipment list whose total, after the account discount, equals the invoice net."""
    net = money(r["neto"])
    f = cpi_f(dd(r["fecha"]))
    rr = R("rental", r["id"])
    days = 2 if net > Decimal(240000) * f else 1
    cat = RENTAL_CAT[:]
    rr.shuffle(cat)
    must = [c for c in cat if c[0] in ("ILU-105", "GRI-201", "ELE-601")]
    items = []
    sub = Decimal(0)
    for c in must + [c for c in cat if c not in must]:
        price = q0(Decimal(c[2]) * f / 100) * 100
        qty = 2 if c[0].startswith("ILU-1") and c[0] != "ILU-141" and rr.random() < 0.35 else 1
        line = price * qty * days
        if sub + line > net / Decimal("0.80"):
            continue
        items.append((c[0], c[1], qty, days, price, line))
        sub += line
        if sub >= net / Decimal("0.90"):
            break
    disc = sub - net
    return items, sub, disc, days


def rental_dates(r):
    inv = dd(r["fecha"])
    ret = biz_back(inv, 1)
    out = biz_back(ret, 1) if True else ret
    _, _, _, days = rental_items(r)
    if days == 2:
        out = biz_back(out, 1)
    if r["project"] in RENT_OUT:
        out = RENT_OUT[r["project"]]
        ret = biz_fwd(out, days)
    quote = biz_back(out, R("rq", r["id"]).randint(3, 6))
    return quote, out, ret


RENTAL_CG_DATE = dt.date(2025, 2, 5)


def rental_cg_story():
    d = RENTAL_CG_DATE
    intro = (f"En la Ciudad Autónoma de Buenos Aires, {en_dias(d)}, {esc(RENTAL['name'].upper())}, CUIT {RENTAL['cuit']}, con "
             "domicilio en Av. Warnes 1435, CABA (\"RENTAL\"), representada por su gerente comercial, Gabriel Ortiz, y "
             + BS_HEAD + ", representada por su socia gerente, Valeria Ponce (\"EL CLIENTE\"), acuerdan las siguientes "
             "condiciones generales, que regirán todos los alquileres de equipos que EL CLIENTE contrate en cuenta corriente:")
    C = [
        ("Objeto y alcance", [
            "Las presentes condiciones generales se aplican a cada alquiler de equipos de cámara, óptica, iluminación, grip, "
            "sonido y accesorios (los \"Equipos\") que EL CLIENTE solicite a RENTAL. Cada alquiler se perfecciona con la "
            "aceptación de un presupuesto por correo electrónico o firmado, que indicará los Equipos, las jornadas, el precio y "
            "las fechas de retiro y devolución.",
            "Ante discrepancias, prevalecerá el presupuesto aceptado en lo que respecta a Equipos, jornadas y precio, y las "
            "presentes condiciones en todo lo demás."]),
        ("Jornada de alquiler", [
            "La jornada de alquiler comprende desde las 9 h del día de retiro hasta las 9 h del día siguiente. Los retiros a "
            "partir de las 17 h del día anterior y las devoluciones hasta las 10 h del día posterior al rodaje no generan "
            "jornada adicional. Los fines de semana se computan como una (1) jornada si el retiro es el viernes desde las 17 h y "
            "la devolución el lunes antes de las 10 h."]),
        ("Retiro, remitos y devolución", [
            "Los Equipos se entregarán en el depósito de RENTAL contra la firma de un remito de entrega por la persona "
            "autorizada por EL CLIENTE, que detallará cada Equipo y su número de serie. La firma del remito importa la "
            "conformidad con el estado y el funcionamiento de los Equipos, que EL CLIENTE podrá verificar en el depósito antes "
            "del retiro.",
            "La devolución se registrará en un remito de devolución, firmado por el personal de depósito de RENTAL, donde se "
            "dejará constancia de faltantes, roturas o suciedad. Si no se formularan observaciones en el remito, los Equipos "
            "se considerarán devueltos en buen estado, sin perjuicio de los fallos ocultos que RENTAL detecte dentro de las "
            "cuarenta y ocho (48) horas, que deberá comunicar por correo electrónico.",
            "Personas autorizadas por EL CLIENTE para retirar y devolver Equipos: Nicolás Herrera (Productor audiovisual), "
            "Rocío Benítez (Directora de arte) y Santiago Aguirre (Redactor creativo). Toda modificación se comunicará por "
            "correo electrónico desde una casilla del dominio brotesur.com.ar."]),
        ("Devolución tardía", [
            "La devolución fuera del horario indicado generará el cargo de una jornada adicional por cada día o fracción de "
            "demora. La falta de devolución dentro de los tres (3) días de vencido el plazo, sin aviso, facultará a RENTAL a "
            "formular la denuncia correspondiente."]),
        ("Responsabilidad y seguro", [
            "Desde el retiro y hasta la devolución, EL CLIENTE es responsable por la pérdida, robo, hurto o daño de los Equipos, "
            "cualquiera fuera su causa, salvo el desgaste normal o el vicio propio. En caso de siniestro deberá dar aviso a "
            "RENTAL dentro de las veinticuatro (24) horas y, en caso de robo o hurto, presentar la denuncia policial.",
            "RENTAL mantiene un seguro técnico sobre los Equipos con una franquicia a cargo de EL CLIENTE equivalente al diez "
            "por ciento (10%) del valor de reposición del Equipo siniestrado, con un mínimo de diez (10) jornadas de alquiler "
            "del Equipo. Las roturas no cubiertas por el seguro se facturarán al costo de reparación en el servicio técnico "
            "oficial o, si el Equipo no fuera reparable, a su valor de reposición según la lista vigente de RENTAL.",
            "Mientras EL CLIENTE opere en cuenta corriente con las presentes condiciones firmadas, RENTAL no exigirá depósito "
            "en garantía ni cheque de respaldo."]),
        ("Uso de los Equipos", [
            "Los Equipos serán utilizados por personal idóneo, en el territorio de la República Argentina y conforme las "
            "instrucciones del fabricante. Queda prohibido subalquilarlos, cederlos o retirarlos del país, y utilizarlos en "
            "condiciones climáticas adversas sin la protección adecuada."]),
        ("Precio, bonificaciones y facturación", [
            "Los precios por jornada serán los de la lista vigente de RENTAL a la fecha del presupuesto, más IVA. Por operar en "
            "cuenta corriente, EL CLIENTE gozará de una bonificación de entre el diez (10%) y el veinte por ciento (20%) "
            "según el volumen de cada pedido, que se indicará en el presupuesto.",
            "RENTAL emitirá una Factura A al día hábil siguiente a la devolución de los Equipos, que incluirá las jornadas "
            "adicionales o cargos que correspondan."]),
        ("Plazo de pago", [
            f"EL CLIENTE abonará cada factura dentro de los treinta (30) días corridos de su fecha, mediante transferencia a la "
            "cuenta bancaria de RENTAL informada en el formulario de alta de proveedor de EL CLIENTE. La mora será automática y "
            "devengará un interés equivalente a la tasa activa del banco de la cuenta de RENTAL. RENTAL podrá suspender la "
            "cuenta corriente ante facturas vencidas con más de quince (15) días de atraso."]),
        ("Cancelaciones", [
            "Las reservas podrán cancelarse sin cargo hasta cuarenta y ocho (48) horas antes del retiro. Las cancelaciones "
            "posteriores devengarán el cincuenta por ciento (50%) de la primera jornada."]),
        ("Vigencia", [
            "Las presentes condiciones rigen por tiempo indeterminado. RENTAL podrá modificarlas con un preaviso de treinta (30) "
            "días; las modificaciones no afectarán los alquileres en curso."]),
        ("Jurisdicción", ["Las partes se someten a los Tribunales Nacionales Ordinarios en lo Comercial de la Ciudad Autónoma de "
                          "Buenos Aires."]),
    ]
    parties = [party("Por RENTAL", RENTAL_SIGNER[0], caracter=RENTAL_SIGNER[1], company="RENTAL LUZ Y CÁMARA S.A.",
                     color="#2A2A2A", stamp=["RENTAL LUZ Y CÁMARA S.A.", f"CUIT {RENTAL['cuit']}", "Av. Warnes 1435 - CABA"]),
               dict(BS_VALERIA, label="Por EL CLIENTE")]
    st = contract_story(title="CONDICIONES GENERALES DE ALQUILER DE EQUIPOS<br/>CLIENTES EN CUENTA CORRIENTE",
                        subtitle="Cliente: Brote Sur Comunicación S.R.L. — Cuenta N° 2025-0147", intro=intro, clauses=C,
                        closing="Se firman dos ejemplares de un mismo tenor.", parties=parties, seed="rental-cg")
    return st, parties


def build_rental_cg(base=None):
    st, parties = rental_cg_story()
    on = page_fn(letterhead=RENTAL_LH, initials=initials_for(parties, "rental-cg"))
    return emit(os.path.join(base or RENTAL_DIR, "Condiciones generales Rental Luz y Camara - firmadas.pdf"), st,
                mode="scan", when=RENTAL_CG_DATE + dt.timedelta(days=1), on_page=on, margins=(25, 22, 30, 24),
                meta=dict(tipo="Condiciones generales de alquiler (rental)", proveedor="S18", contraparte=RENTAL["name"],
                          fecha=RENTAL_CG_DATE.isoformat(), inicio=RENTAL_CG_DATE.isoformat(), fin="",
                          precio="lista vigente con bonificación 10-20% por presupuesto", ajuste="lista de precios vigente",
                          plazo_pago="30 días fecha de factura", iva="RI - Factura A", firmado_por="ambas partes",
                          trampa=""))


def rental_num(r):
    k = [x["id"] for x in recs("S18")].index(r["id"])
    return 3100 + k * 37 + R("rn", r["id"]).randint(0, 20)


def rental_presupuesto_story(r):
    items, sub, disc, days = rental_items(r)
    quote, out, ret = rental_dates(r)
    p = PROY[r["project"]]
    net = money(r["neto"])
    iva = q0(net * Decimal("0.21") * 100) / 100
    st = [Spacer(1, 2 * mm), H(f"PRESUPUESTO N° {rental_num(r):05d}", HVT),
          H(f"Fecha: {dnum(quote)} · Validez: 7 días · Cuenta corriente N° 2025-0147"), Spacer(1, 3 * mm)]
    st.append(hv_grid([["Cliente", "Brote Sur Comunicación S.R.L. — CUIT " + CUIT + " — IVA Responsable Inscripto"],
                       ["Contacto", "Nicolás Herrera — nicolas@brotesur.com.ar"],
                       ["Producción", esc(p["name"])],
                       ["Retiro", f"{dnum(out)} desde las 9 h — depósito Av. Warnes 1435"],
                       ["Devolución", f"{dnum(ret)} hasta las 10 h"],
                       ["Jornadas", str(days)]], [30 * mm, 136 * mm], header=False))
    st.append(Spacer(1, 4 * mm))
    rows = [["Código", "Equipo", "Cant.", "Jorn.", "Precio jornada", "Importe"]]
    for c, desc, q, dys, price, line in items:
        rows.append([c, esc(desc), str(q), str(dys), ars(price), ars(line)])
    pct = (disc / sub * 100) if sub else Decimal(0)
    rows += [["", "Subtotal", "", "", "", ars(sub)],
             ["", f"Bonificación cuenta corriente ({D.num(pct, 1)}%)", "", "", "", "- " + ars(disc)],
             ["", "Neto gravado", "", "", "", ars(net)], ["", "IVA 21%", "", "", "", ars(iva)],
             ["", "<b>TOTAL</b>", "", "", "", f"<b>{ars(net + iva)}</b>"]]
    st.append(hv_grid(rows, [17 * mm, 85 * mm, 11 * mm, 11 * mm, 21 * mm, 21 * mm], right=(2, 3, 4, 5),
                      bold_rows=(-1,)))
    st.append(Spacer(1, 4 * mm))
    st.append(H("Condiciones: según las condiciones generales de alquiler firmadas el 05/02/2025. Precios de lista vigentes. "
                "Factura A al día hábil siguiente a la devolución. Pago a 30 días fecha de factura. El cliente es responsable "
                "por los equipos desde el retiro hasta la devolución (franquicia del seguro técnico a su cargo)."))
    st.append(Spacer(1, 8 * mm))
    acc = R("rqa", r["id"]).randint(0, 2)
    cell = [H("<b>PRESUPUESTO ACEPTADO</b>"), D.Signature(f"acc-{r['id']}", w=42 * mm, h_=12 * mm, color="#1F2F6B"),
            H(f"Nicolás Herrera — Brote Sur Comunicación S.R.L.<br/>Fecha: {dnum(quote + dt.timedelta(days=acc))}")]
    t = Table([[cell, H("Ejecutivo/a de cuentas: Gabriel Ortiz<br/>reservas@rentalluzycamara.com.ar<br/>(011) 4857-3310")]],
              colWidths=[90 * mm, 76 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (0, 0), (0, 0), 0.5, colors.HexColor("#999999"))]))
    st.append(t)
    return st


def build_rental_presupuesto(r, base=None):
    p = PROY[r["project"]]
    quote, out, ret = rental_dates(r)
    name = f"Presupuesto {rental_num(r):05d} Rental - {short(p['name'], 38)} ACEPTADO.pdf"
    return emit(os.path.join(base or RENTAL_DIR, "Presupuestos", D.fname(name[:-4]) + ".pdf"),
                rental_presupuesto_story(r), mode="scan" if R("rqs", r["id"]).random() < 0.5 else "digital", when=quote,
                on_page=RENTAL_LH, numbers=None, margins=(22, 22, 30, 20), title=f"Presupuesto {rental_num(r)}",
                author="Rental Luz y Cámara", creator="Tango Gestión",
                meta=dict(tipo="Presupuesto aceptado (rental)", proveedor="S18", contraparte=RENTAL["name"],
                          fecha=quote.isoformat(), inicio=out.isoformat(), fin=ret.isoformat(), precio=f"{r['neto']} ARS + IVA",
                          ajuste="", plazo_pago="30 días fecha de factura", iva="RI - Factura A",
                          firmado_por="aceptado por Brote Sur", trampa="", referencia=f"{r['id']} · {r['project']}"))


def serial(code, k, rid):
    rr = R("ser", code, rid, k)
    pre = {"CAM": "FF", "OPT": "LN", "ILU": "LD", "GRI": "GR", "SOP": "SP", "MON": "MN", "SON": "SN", "ELE": "EL"}[code[:3]]
    return f"{pre}{rr.randint(10000, 99999)}" + ("-" + str(rr.randint(1, 4)) if code.startswith("GRI") else "")


def remito_story(r, kind):
    items, sub, disc, days = rental_items(r)
    quote, out, ret = rental_dates(r)
    p = PROY[r["project"]]
    num = rental_num(r) * 2 + (0 if kind == "entrega" else 1) + 18000
    d = out if kind == "entrega" else ret
    dep = RENTAL_DEPOT[R("dep", r["id"], kind).randint(0, 2)]
    st = [Spacer(1, 2 * mm),
          H(f"REMITO DE {'ENTREGA' if kind == 'entrega' else 'DEVOLUCIÓN'} N° 0002-{num:08d}", HVT),
          H(f"Fecha: {dnum(d)} · Hora: {'09:' + str(10 + R('h', r['id']).randint(0, 40)) if kind == 'entrega' else '09:' + str(5 + R('h2', r['id']).randint(0, 50)).zfill(2)} h · "
            f"Presupuesto N° {rental_num(r):05d}"), H("Documento no válido como factura"), Spacer(1, 3 * mm),
          hv_grid([["Cliente", f"Brote Sur Comunicación S.R.L. — CUIT {CUIT} — {BS_DOM}"],
                   ["Producción", esc(p["name"])],
                   ["Retira / devuelve", "Nicolás Herrera (persona autorizada)"]], [32 * mm, 134 * mm], header=False),
          Spacer(1, 3 * mm)]
    rows = [["Código", "Descripción", "Cant.", "N° de serie", "Estado"]]
    for k, (c, desc, q, dys, price, line) in enumerate(items):
        sers = ", ".join(serial(c, k * 3 + j, r["id"]) for j in range(q))
        state = "OK" if kind == "entrega" else "OK — sin observaciones"
        rows.append([c, esc(desc), str(q), sers, state])
    st.append(hv_grid(rows, [17 * mm, 78 * mm, 11 * mm, 34 * mm, 26 * mm], right=(2,)))
    st.append(Spacer(1, 3 * mm))
    if kind == "entrega":
        st.append(H("El cliente declara recibir los equipos detallados en buen estado de conservación y funcionamiento, "
                    "habiéndolos verificado en el depósito. Rigen las condiciones generales de alquiler firmadas el 05/02/2025."))
    else:
        obs = "Sin observaciones." if R("obs", r["id"]).random() < 0.8 else \
            "Se devuelve un difusor 60x90 con manchas leves; se limpia en depósito sin cargo."
        st.append(H(f"Observaciones de depósito: {obs} Los equipos se revisan en las próximas 48 h conforme las condiciones "
                    "generales."))
    st.append(Spacer(1, 10 * mm))
    a = [D.Signature(f"rem-{r['id']}-{kind}-a", w=40 * mm, h_=11 * mm, color="#1F2F6B"), H("____________________________"),
         H("<b>Recibí conforme (cliente)</b><br/>Nicolás Herrera<br/>DNI " + dni("Nicolás Herrera"))]
    b = [D.Signature(f"rem-{r['id']}-{kind}-b", w=40 * mm, h_=11 * mm, color="#202020"), H("____________________________"),
         H(f"<b>Depósito Rental Luz y Cámara</b><br/>{dep}")]
    if kind == "devolucion":
        a, b = b, a
        a[2] = H(f"<b>Recibió (depósito Rental)</b><br/>{dep}")
        b[2] = H("<b>Entregó (cliente)</b><br/>Nicolás Herrera<br/>DNI " + dni("Nicolás Herrera"))
    t = Table([[a, b]], colWidths=[83 * mm, 83 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    st.append(t)
    return st


def build_remito(r, kind, base=None):
    quote, out, ret = rental_dates(r)
    p = PROY[r["project"]]
    d = out if kind == "entrega" else ret
    num = rental_num(r) * 2 + (0 if kind == "entrega" else 1) + 18000
    nm = (f"Remito {'entrega' if kind == 'entrega' else 'devolucion'} {num} - {short(p['name'], 30)}")
    return emit(os.path.join(base or RENTAL_DIR, "Remitos", D.fname(nm) + ".pdf"), remito_story(r, kind), mode="scan",
                when=d, on_page=RENTAL_LH, numbers=None, margins=(22, 22, 30, 20),
                meta=dict(tipo=f"Remito de {'entrega' if kind == 'entrega' else 'devolución'} (rental)", proveedor="S18",
                          contraparte=RENTAL["name"], fecha=d.isoformat(), inicio="", fin="", precio="", ajuste="",
                          plazo_pago="", iva="", firmado_por="ambas partes", trampa="",
                          referencia=f"{r['id']} · {r['project']}"))


# ================================================================== S15 Faro Films
FARO = SUP["S15"]
FARO_DIR = os.path.join(PROV, "Faro Films")
FARO_LH = letterhead("FARO FILMS", "Productora audiovisual · Dorrego 2560 · C1425 CABA · (011) 4776-8821 · "
                     "produccion@farofilms.com.ar", color="#0F4C5C", mark="tri")
FARO_SIGNER = ("Hernán Quiroga", "Socio gerente y productor ejecutivo")
FARO_DATE = dt.date(2025, 2, 3)


def faro_marco_story():
    d = FARO_DATE
    intro = (f"En la Ciudad Autónoma de Buenos Aires, {en_dias(d)}, entre {esc(FARO['name'].upper())}, CUIT {FARO['cuit']}, "
             "con domicilio en Dorrego 2560, CABA, representada por su socio gerente, Hernán Quiroga, DNI "
             f"{dni('Hernán Quiroga')} (\"LA PRODUCTORA\"), y {BS_HEAD}, representada por su socia gerente, Valeria Ponce, DNI "
             f"{VALERIA_DNI} (\"LA AGENCIA\"), se celebra el presente contrato marco de producción audiovisual:")
    cons = ["Que LA AGENCIA desarrolla campañas publicitarias y contenidos para sus clientes que requieren la producción de "
            "piezas audiovisuales (spots, videos para redes, contenidos de marca y registros fotográficos en movimiento);",
            "Que LA PRODUCTORA es una empresa dedicada a la producción audiovisual publicitaria que cuenta con equipo técnico, "
            "equipamiento y experiencia en el rubro;",
            "Que LAS PARTES desean regular en un único instrumento las condiciones aplicables a cada producción que LA AGENCIA "
            "encargue a LA PRODUCTORA;"]
    C = [
        ("Objeto", ["LA AGENCIA podrá encargar a LA PRODUCTORA la producción integral o parcial de piezas audiovisuales (las "
                    "\"Producciones\"). Cada Producción se formalizará mediante un presupuesto de LA PRODUCTORA aceptado por "
                    "escrito por LA AGENCIA (el \"Presupuesto Aceptado\"), que indicará el alcance, las piezas, las jornadas de "
                    "rodaje, el cronograma, el precio y las condiciones particulares.",
                    "El presente contrato no obliga a LA AGENCIA a encargar un número mínimo de Producciones."]),
        ("Etapas de cada Producción", [
            "Salvo que el Presupuesto Aceptado disponga otra cosa, cada Producción comprenderá: (a) preproducción: reunión de "
            "preproducción (PPM) con LA AGENCIA y, si correspondiera, con el cliente de LA AGENCIA (el \"Anunciante\"), "
            "scouting, casting y plan de rodaje; (b) rodaje en las jornadas previstas; (c) postproducción: edición, "
            "corrección de color, mezcla de sonido y musicalización con música de librería licenciada; y (d) entrega de los "
            "másters en los formatos indicados.",
            "LA AGENCIA aprobará el plan de rodaje con al menos dos (2) días hábiles de anticipación. LA PRODUCTORA presentará "
            "un primer corte dentro de los cinco (5) días hábiles posteriores al rodaje. Se incluyen dos (2) rondas de cambios "
            "sobre el corte; las rondas adicionales o los cambios de guion posteriores a la PPM se cotizarán por separado."]),
        ("Precio", [
            "El precio de cada Producción será el indicado en el Presupuesto Aceptado, más IVA, e incluye los honorarios de LA "
            "PRODUCTORA, el equipo técnico, el equipamiento propio de cámara y sonido, la postproducción y los gastos de "
            "producción detallados. No incluye, salvo indicación expresa: talentos y modelos, derechos de imagen por plazos "
            "superiores a doce (12) meses, locaciones pagas, alquiler de equipamiento especial, catering y viáticos fuera del AMBA.",
            "Los precios de los Presupuestos tendrán una validez de quince (15) días. Los gastos adicionales que surjan durante "
            "el rodaje deberán ser aprobados por escrito por el productor de LA AGENCIA antes de incurrirse."]),
        ("Facturación y pago", [
            "LA PRODUCTORA emitirá una única Factura A por cada Producción, una vez entregados los másters aprobados, "
            "consignando el número de presupuesto y el nombre de la Producción.",
            "LA AGENCIA abonará cada factura dentro de los treinta (30) días corridos de su fecha, por transferencia bancaria a "
            "la cuenta de LA PRODUCTORA, practicando las retenciones que correspondan. LA PRODUCTORA declara conocer que LA "
            "AGENCIA realiza sus pagos a proveedores los días viernes.",
            "Para Producciones cuyo presupuesto supere el equivalente a cinco (5) jornadas de rodaje, LAS PARTES podrán pactar "
            "en el Presupuesto Aceptado un anticipo de hasta el treinta por ciento (30%)."]),
        ("Propiedad de las piezas y cesión de derechos", [
            "LA PRODUCTORA cede a LA AGENCIA, con facultad de cederlos al Anunciante, la totalidad de los derechos patrimoniales "
            "sobre las piezas, el material de rodaje y los másters, para su explotación en todos los medios y por todo el "
            "tiempo, con la sola excepción de los derechos de imagen de talentos y de la música, que se licencian por los plazos "
            "y medios indicados en el Presupuesto Aceptado. La cesión se perfecciona con el pago del precio.",
            "LA PRODUCTORA conservará el material bruto durante doce (12) meses y podrá incluir las piezas en su reel una vez "
            "difundidas por el Anunciante."]),
        ("Talentos, locaciones y terceros", [
            "LA PRODUCTORA es la única responsable de la contratación del personal técnico y de los terceros que intervengan en "
            "cada Producción, y del pago de sus remuneraciones, cargas sociales, cachets y seguros, incluidos los aportes que "
            "correspondan a las entidades de gestión colectiva y sindicatos del sector. Mantendrá indemne a LA AGENCIA y al "
            "Anunciante frente a cualquier reclamo de dichos terceros.",
            "Las autorizaciones de uso de imagen de talentos y las autorizaciones de locaciones serán obtenidas por LA "
            "PRODUCTORA por escrito y entregadas a LA AGENCIA junto con los másters."]),
        ("Seguros", [
            "LA PRODUCTORA mantendrá vigentes durante cada rodaje: (a) cobertura de ART o seguro de accidentes personales para "
            "todo el personal que intervenga; (b) seguro de responsabilidad civil por una suma no inferior a treinta millones de "
            "pesos ($ 30.000.000); y (c) seguro técnico sobre su equipamiento. Remitirá los certificados a LA AGENCIA antes de "
            "cada rodaje."]),
        ("Cancelación y postergación", [
            "Si LA AGENCIA cancelara una Producción después de aprobado el plan de rodaje, abonará los gastos efectivamente "
            "incurridos y no recuperables, más el veinte por ciento (20%) de los honorarios. Las postergaciones por razones "
            "climáticas en exteriores no generarán costo si se comunican con veinticuatro (24) horas de anticipación."]),
        ("Confidencialidad", [
            "LA PRODUCTORA mantendrá en reserva los guiones, briefs, productos no lanzados y toda información del Anunciante, y "
            "no publicará material de rodaje antes del lanzamiento de cada campaña."]),
        ("No relación con el Anunciante", [
            "LA PRODUCTORA no cotizará ni contratará directamente con los Anunciantes que conozca a través de LA AGENCIA, durante "
            "la vigencia del presente y por doce (12) meses posteriores, sin la conformidad escrita de LA AGENCIA."]),
        ("Plazo", ["El presente contrato tiene vigencia por dos (2) años desde su firma y se renovará automáticamente por "
                   "períodos anuales, salvo notificación en contrario con treinta (30) días de anticipación."]),
        ("Jurisdicción", ["LAS PARTES se someten a los Tribunales Nacionales Ordinarios en lo Comercial de la Ciudad Autónoma de "
                          "Buenos Aires."]),
    ]
    parties = [party("Por LA PRODUCTORA", FARO_SIGNER[0], dni_=dni("Hernán Quiroga"), caracter="Socio gerente",
                     company="FARO FILMS S.R.L.", color="#202020",
                     stamp=["FARO FILMS S.R.L.", f"CUIT {FARO['cuit']}", "Hernán Quiroga - Socio Gerente"]),
               dict(BS_VALERIA, label="Por LA AGENCIA")]
    st = contract_story(title="CONTRATO MARCO DE PRODUCCIÓN AUDIOVISUAL", subtitle="Faro Films S.R.L. — Brote Sur Comunicación S.R.L.",
                        intro=intro, considerandos=cons, preamble_end="POR ELLO, LAS PARTES acuerdan:", clauses=C,
                        closing="Se firman dos ejemplares de un mismo tenor y a un solo efecto.", parties=parties,
                        seed="faro-marco")
    return st, parties


def build_faro_marco(base=None):
    st, parties = faro_marco_story()
    on = page_fn("Contrato marco de producción — Faro Films / Brote Sur", "", initials=initials_for(parties, "faro-marco"))
    return emit(os.path.join(base or FARO_DIR, "Contrato marco produccion Faro Films 2025 (firmado).pdf"), st, mode="scan",
                when=FARO_DATE + dt.timedelta(days=2), on_page=on,
                meta=dict(tipo="Contrato marco de producción audiovisual", proveedor="S15", contraparte=FARO["name"],
                          fecha=FARO_DATE.isoformat(), inicio=FARO_DATE.isoformat(), fin="2027-02-03 (renovación automática)",
                          precio="según presupuesto aceptado", ajuste="no", plazo_pago="30 días fecha de factura",
                          iva="RI - Factura A", firmado_por="ambas partes", trampa=""))


FARO_LINES = [  # (rubro, item, unit, share)
    ("Preproducción", "Dirección y producción ejecutiva (preproducción, PPM y plan de rodaje)", "global", 0.14),
    ("Preproducción", "Scouting de locación y permisos", "global", 0.04),
    ("Rodaje", "Director/a de fotografía", "jornada", 0.12),
    ("Rodaje", "Cámara 4K/6K con ópticas y estabilizador (equipo propio)", "jornada", 0.12),
    ("Rodaje", "Asistente de cámara y gaffer", "jornada", 0.09),
    ("Rodaje", "Sonidista con equipo", "jornada", 0.06),
    ("Rodaje", "Producción en set y asistente de producción", "jornada", 0.07),
    ("Rodaje", "Movilidad y traslados de equipo (AMBA)", "global", 0.03),
    ("Postproducción", "Edición offline y online (versiones y formatos)", "global", 0.15),
    ("Postproducción", "Corrección de color", "global", 0.07),
    ("Postproducción", "Mezcla de sonido y música de librería (licencia 12 meses)", "global", 0.05),
    ("Gastos", "Seguros de rodaje y ART de personal eventual", "global", 0.02),
    ("Gastos", "Imprevistos de producción (3%)", "global", 0.03),
]


def faro_budget(r):
    net = money(r["neto"])
    rr = R("faro", r["id"])
    days = 1 if net < Decimal(700000) * cpi_f(dd(r["fecha"])) else 2
    days = FARO_DAYS.get(r["project"], days)
    shares = [s * rr.uniform(0.85, 1.15) for *_, s in FARO_LINES]
    tot = sum(shares)
    lines, acc = [], Decimal(0)
    for i, ((rub, item, unit, _), sh) in enumerate(zip(FARO_LINES, shares)):
        amt = (net - acc) if i == len(FARO_LINES) - 1 else q0(net * Decimal(str(sh / tot)) / 1000) * 1000
        acc += amt
        qty = days if unit == "jornada" else 1
        if r["project"] in FARO_LOC and "(AMBA)" in item:
            item = "Pasajes, traslados y viáticos del equipo técnico (Mendoza)"
        lines.append((rub, item, qty, unit, amt))
    return lines, days


def faro_num(r):
    k = [x["id"] for x in recs("S15")].index(r["id"])
    return f"FF-{dd(r['fecha']).year % 100}-{41 + k * 3 + R('fn', r['id']).randint(0, 2):03d}"


def faro_dates(r):
    p = PROY[r["project"]]
    acc = dd(p["accepted"])
    quote = acc + dt.timedelta(days=R("fq", r["id"]).randint(4, 9))
    ok = quote + dt.timedelta(days=R("fq2", r["id"]).randint(1, 4))
    shoot = biz_back(dd(r["fecha"]), R("fs", r["id"]).randint(6, 10))
    rent = [x for x in recs("S18") if x["project"] == r["project"]]
    if rent:                       # the agency rents the lighting for the same shoot day
        shoot = rental_dates(rent[0])[1]
    if r["project"] in SHOOT:
        shoot = SHOOT[r["project"]]
        if ok >= shoot:            # quote signed two working days before the shoot at the latest
            ok = biz_back(shoot, 2)
            quote = min(quote, biz_back(ok, 1))
    return quote, ok, shoot


def faro_presupuesto_story(r):
    p = PROY[r["project"]]
    cl = CLI[p["client"]]
    lines, days = faro_budget(r)
    quote, ok, shoot = faro_dates(r)
    net = money(r["neto"])
    iva = q0(net * Decimal("0.21") * 100) / 100
    st = [Spacer(1, 2 * mm), H(f"PRESUPUESTO DE PRODUCCIÓN {faro_num(r)}", HVT),
          H(f"Buenos Aires, {dnum(quote)} · Validez 15 días"), Spacer(1, 3 * mm),
          hv_grid([["Agencia", "Brote Sur Comunicación S.R.L. — at. Nicolás Herrera (producción) / " +
                    esc(PEOPLE[p['owner']]['name']) + " (cuentas)"],
                   ["Anunciante", esc(cl["trade_name"])], ["Proyecto", esc(p["name"])],
                   ["Piezas", "1 pieza principal de hasta 30\" + 4 cortes de 6\" a 15\" en formatos 16:9, 9:16 y 1:1"],
                   ["Rodaje", f"{days} jornada{'s' if days > 1 else ''} de 10 h "
                              f"{FARO_LOC.get(r['project'], 'en estudio o locación del AMBA')} (fecha "
                              f"tentativa {dnum(shoot)}{' y siguiente' if days > 1 else ''})"],
                   ["Entrega", "Másters ProRes 422 HQ y H.264 por formato; subtítulos .srt"]], [28 * mm, 138 * mm],
                  header=False), Spacer(1, 4 * mm)]
    rows = [["Rubro", "Detalle", "Cant.", "Unidad", "Importe"]]
    for rub, item, qty, unit, amt in lines:
        rows.append([rub, esc(item), str(qty), unit, ars(amt)])
    rows += [["", "<b>Total neto</b>", "", "", f"<b>{ars(net)}</b>"], ["", "IVA 21%", "", "", ars(iva)],
             ["", "<b>Total con IVA</b>", "", "", f"<b>{ars(net + iva)}</b>"]]
    st.append(hv_grid(rows, [26 * mm, 84 * mm, 12 * mm, 18 * mm, 26 * mm], right=(2, 4)))
    st.append(Spacer(1, 3 * mm))
    st.append(H("<b>No incluye:</b> talentos y modelos, locaciones pagas, alquiler de iluminación especial (lo provee la "
                "agencia), catering, " + ("" if r["project"] in FARO_LOC else "viáticos fuera del AMBA, ") +
                "derechos de música original. <b>Condiciones:</b> según contrato "
                "marco del 03/02/2025. Factura A única contra entrega de másters aprobados; pago a 30 días fecha de factura. "
                "Incluye dos rondas de cambios sobre el corte."))
    st.append(Spacer(1, 8 * mm))
    cell = [H("<b>ACEPTADO — Brote Sur Comunicación S.R.L.</b>"), D.Signature(f"faro-ok-{r['id']}", w=42 * mm, h_=12 * mm),
            H(f"Nicolás Herrera — Productor audiovisual<br/>Fecha: {dnum(ok)}")]
    cell2 = [H("<b>Faro Films S.R.L.</b>"), D.Signature(f"faro-hq-{r['id']}", w=42 * mm, h_=12 * mm, color="#202020"),
             H("Hernán Quiroga — Productor ejecutivo")]
    t = Table([[cell2, cell]], colWidths=[83 * mm, 83 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    st.append(t)
    return st


def build_faro_presupuesto(r, base=None):
    p = PROY[r["project"]]
    quote, ok, shoot = faro_dates(r)
    nm = f"{faro_num(r)} Presupuesto {short(p['name'], 40)} - aprobado"
    return emit(os.path.join(base or FARO_DIR, "Presupuestos", D.fname(nm) + ".pdf"), faro_presupuesto_story(r),
                mode="digital" if R("fqm", r["id"]).random() < 0.6 else "scan", when=ok, on_page=FARO_LH,
                numbers="Página {p} de {n}", margins=(22, 22, 30, 20), title=f"Presupuesto {faro_num(r)}",
                author="Faro Films", creator="Microsoft Excel",
                meta=dict(tipo="Presupuesto de producción aceptado", proveedor="S15", contraparte=FARO["name"],
                          fecha=ok.isoformat(), inicio=shoot.isoformat(), fin="", precio=f"{r['neto']} ARS + IVA", ajuste="",
                          plazo_pago="30 días fecha de factura", iva="RI - Factura A", firmado_por="ambas partes",
                          trampa="", referencia=f"{r['id']} · {r['project']}"))


# ================================================================== S16 Imprenta
IMP = SUP["S16"]
IMP_DIR = os.path.join(PROV, "Imprenta Grafica Belgrano")
IMP_LH = letterhead("IMPRENTA GRÁFICA BELGRANO S.A.", "Impresión offset y digital · Packaging · Av. Belgrano 3275 · C1209 CABA "
                    "· (011) 4931-0457 · presupuestos@graficabelgrano.com.ar", color="#7A1F2B", mark="rect")
IMP_SPECS = {
    "packaging": [("Estuche plegadizo 1 pieza, cartulina dúplex 350 g, 4/0 + laca sectorizada, troquelado y pegado", 3000),
                  ("Prueba de color certificada y maqueta blanca", 1), ("Etiqueta autoadhesiva 8 x 5 cm, 4/0, troquelada", 5000)],
    "memoria": [("Memoria anual 64 pp. + tapa, 21 x 27 cm, ilustración mate 150 g interior / 300 g tapa, 4/4, laminado mate "
                 "en tapa, encuadernación rústica cosida", 250), ("Separata de estados contables 16 pp. 1/1", 250)],
    "pop": [("Exhibidor de mostrador en cartón microcorrugado, 4/0, troquelado y armado", 120),
            ("Afiche 50 x 70 cm, ilustración 170 g, 4/0", 400), ("Stoppers troquelados PVC 0,5 mm, 4/0", 600)],
    "branding": [("Papelería institucional: tarjetas 9 x 5 cm, opalina 300 g, 4/4 (12 nombres x 200)", 2400),
                 ("Carpetas institucionales con solapa, ilustración 350 g, 4/0 + laca UV", 500),
                 ("Hojas membretadas obra 90 g, 4/0", 3000)],
    "coleccion": [("Lookbook 32 pp. + tapa, 20 x 25 cm, ilustración 150 g, 4/4, abrochado", 400),
                  ("Etiquetas colgantes cartulina 300 g, 4/4, troqueladas con ojal", 6000)],
}


IMP_PROJECT = {  # jobs that are not a production run: the client's own converter prints the real packaging
    "P-26-13": [("Maquetas de estuche a escala 1:1, impresión digital 4/0 sobre cartulina dúplex 350 g, laca sectorizada "
                 "simulada, troquel en plotter y armado a mano (9 SKU x 30 juegos)", 270),
                ("Etiquetas de envase primario para maquetas, autoadhesivas, impresión digital 4/0, troqueladas "
                 "(9 SKU x 30 juegos)", 270),
                ("Pruebas de color certificadas sobre el sustrato final, 9 SKU x 2 rondas", 18),
                ("Cajas contenedoras de microcorrugado para los juegos, con etiqueta de contenido", 30)],
}


def imp_kind(p):
    n = p["name"].lower()
    for k in ("packaging", "memoria", "pop", "branding"):
        if k in n:
            return k
    return "coleccion" if "colección" in n else "branding"


def imp_lines(r):
    p = PROY[r["project"]]
    net = money(r["neto"])
    spec = IMP_PROJECT.get(r["project"]) or IMP_SPECS[imp_kind(p)]
    rr = R("imp", r["id"])
    w = [rr.uniform(0.6, 1.4) * (3 if i == 0 else 1) for i in range(len(spec))]
    lines, acc = [], Decimal(0)
    for i, ((desc, qty), wi) in enumerate(zip(spec, w)):
        amt = (net - acc) if i == len(spec) - 1 else q0(net * Decimal(str(wi / sum(w))) / 100) * 100
        acc += amt
        lines.append((desc, qty, amt))
    return lines


def imp_dates(r):
    p = PROY[r["project"]]
    inv = dd(r["fecha"])
    quote = inv - dt.timedelta(days=R("iq", r["id"]).randint(18, 26))
    ok = quote + dt.timedelta(days=R("iq2", r["id"]).randint(1, 5))
    return quote, ok, biz_back(inv, 1)


def imp_presupuesto_story(r):
    p = PROY[r["project"]]
    cl = CLI[p["client"]]
    quote, ok, deliv = imp_dates(r)
    net = money(r["neto"])
    num = 7400 + [x["id"] for x in recs("S16")].index(r["id"]) * 61 + R("in", r["id"]).randint(0, 40)
    st = [Spacer(1, 2 * mm), H(f"PRESUPUESTO N° {num}", HVT), H(f"Fecha: {dnum(quote)} · Validez: 10 días (sujeto a variación "
                                                            "del precio del papel)"), Spacer(1, 3 * mm),
          hv_grid([["Cliente", f"Brote Sur Comunicación S.R.L. — CUIT {CUIT}"], ["Trabajo", esc(p["name"])],
                   ["Marca", esc(cl["trade_name"])], ["Archivos", "PDF/X-1a provistos por el cliente, con sangrado 3 mm"],
                   ["Entrega", f"Hasta el {dnum(deliv)}, en Gorriti 4870 o en el depósito del cliente final (AMBA)"]],
                  [26 * mm, 140 * mm], header=False), Spacer(1, 4 * mm)]
    rows = [["Ítem", "Especificaciones", "Cantidad", "Importe neto"]]
    for i, (desc, qty, amt) in enumerate(imp_lines(r), 1):
        rows.append([str(i), esc(desc), D.num(qty, 0), ars(amt)])
    iva = q0(net * Decimal("0.21") * 100) / 100
    rows += [["", "<b>Subtotal neto</b>", "", f"<b>{ars(net)}</b>"], ["", "IVA 21%", "", ars(iva)],
             ["", "<b>Total</b>", "", f"<b>{ars(net + iva)}</b>"]]
    st.append(hv_grid(rows, [10 * mm, 110 * mm, 20 * mm, 26 * mm], right=(2, 3)))
    st.append(Spacer(1, 3 * mm))
    st.append(H("Se admite una tolerancia de ±5% en las cantidades entregadas, que se facturará según lo efectivamente "
                "entregado. Prueba de color a aprobar por el cliente antes de la tirada. <b>Forma de pago:</b> 30 días fecha de "
                "factura, por transferencia. Precios sujetos a variación del papel si la aprobación supera la validez."))
    st.append(Spacer(1, 8 * mm))
    signer = PEOPLE["bs08"]
    cell = [H("<b>Conformidad del cliente</b>"), D.Signature(f"imp-ok-{r['id']}", w=42 * mm, h_=12 * mm),
            H(f"{signer['name']} — {signer['title']}<br/>Brote Sur Comunicación S.R.L.<br/>Fecha: {dnum(ok)}")]
    t = Table([[H("Silvana Rey<br/>Ejecutiva comercial<br/>presupuestos@graficabelgrano.com.ar"), cell]],
              colWidths=[76 * mm, 90 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (1, 0), (1, 0), 0.5, colors.HexColor("#999999"))]))
    st.append(t)
    return st, num


def build_imp_presupuesto(r, base=None):
    p = PROY[r["project"]]
    quote, ok, deliv = imp_dates(r)
    st, num = imp_presupuesto_story(r)
    nm = f"Presup {num} Grafica Belgrano {short(p['name'], 34)} - conforme"
    return emit(os.path.join(base or IMP_DIR, D.fname(nm) + ".pdf"), st, mode="scan", when=ok, on_page=IMP_LH, numbers=None,
                margins=(22, 22, 30, 20),
                meta=dict(tipo="Presupuesto de imprenta aceptado", proveedor="S16", contraparte=IMP["name"],
                          fecha=ok.isoformat(), inicio="", fin=deliv.isoformat(), precio=f"{r['neto']} ARS + IVA", ajuste="",
                          plazo_pago="30 días fecha de factura", iva="RI - Factura A", firmado_por="aceptado por Brote Sur",
                          trampa="", referencia=f"{r['id']} · {r['project']}"))


# ================================================================== S21 Limpieza
LIM = SUP["S21"]
LIM_DIR = os.path.join(PROV, "Limpiezas Integrales Norte")
LIM_DATE = dt.date(2024, 12, 16)
LIM_AGREED = Decimal(400000)          # TRAP: invoices are 420,000 (+5%) from January 2025
LIM_LH = letterhead("LIMPIEZAS INTEGRALES NORTE S.R.L.", "Limpieza de oficinas y consorcios · Av. Constituyentes 4980 · "
                    "C1431 CABA · (011) 4572-6604 · administracion@limpiezasintegralesnorte.com.ar", color="#2E7D32",
                    mark="circle")
LIM_STAFF = [("Rosa Elena Benítez", "27-23874110-6"), ("Mirta Gladys Acosta", "27-26319485-3"),
             ("Carlos Ariel Domínguez", "20-31402776-5")]


def lim_story():
    d = LIM_DATE
    intro = (f"En la Ciudad Autónoma de Buenos Aires, {en_dias(d)}, entre {esc(LIM['name'].upper())}, CUIT {LIM['cuit']}, "
             "con domicilio en Av. Constituyentes 4980, CABA, representada por su socia gerente, Marta Gómez Vidal, DNI "
             f"{dni('Marta Gómez Vidal')} (\"LA PRESTADORA\"), y {BS_HEAD}, representada por su socia gerente, Valeria Ponce, "
             f"DNI {VALERIA_DNI} (\"LA CLIENTE\"), se celebra el presente contrato de locación de servicios de limpieza:")
    C = [
        ("Objeto", ["LA PRESTADORA prestará a LA CLIENTE el servicio de limpieza integral de las oficinas ubicadas en Gorriti "
                    "4870, 2° piso, CABA (aprox. 138 m²), conforme el plan de tareas del Anexo I."]),
        ("Frecuencia y horario", [
            "El servicio se prestará los días lunes, miércoles y viernes hábiles, de 8 a 11 h, con una (1) operaria. Los "
            "feriados nacionales no se prestará servicio ni se recuperará, salvo pedido expreso de LA CLIENTE, que se "
            "facturará como servicio adicional.",
            "LA CLIENTE entregará a LA PRESTADORA una (1) llave y el código de la alarma, bajo constancia. LA PRESTADORA "
            "responderá por su uso indebido."]),
        ("Personal", [
            "El personal afectado al servicio depende exclusivamente de LA PRESTADORA, que asume en forma exclusiva todas las "
            "obligaciones laborales, previsionales, sindicales y de seguridad e higiene respecto de dicho personal, en los "
            "términos del artículo 30 de la Ley de Contrato de Trabajo. LA CLIENTE no tendrá vínculo alguno con el personal.",
            "LA PRESTADORA informará la nómina del personal asignado y sus reemplazos, que deberán contar con cobertura de ART "
            "vigente. LA CLIENTE podrá solicitar el reemplazo de cualquier operaria/o por razones fundadas."]),
        ("Seguros y documentación", [
            "LA PRESTADORA mantendrá vigentes durante todo el contrato: (a) seguro de riesgos del trabajo con una Aseguradora de "
            "Riesgos del Trabajo autorizada, con cláusula de no repetición a favor de LA CLIENTE; (b) seguro de vida "
            "obligatorio; y (c) seguro de responsabilidad civil comprensiva por una suma no inferior a veinte millones de pesos "
            "($ 20.000.000).",
            "LA PRESTADORA entregará, al inicio y luego semestralmente (enero y julio), el certificado de cobertura de la ART con "
            "la nómina del personal asignado y la cláusula de no repetición. Si lo requiere LA CLIENTE, entregará también el "
            "comprobante de pago del formulario 931 del período anterior. La falta de entrega facultará a LA CLIENTE a retener "
            "los pagos hasta su regularización."]),
        ("Insumos", ["Los productos de limpieza, trapos, bolsas de residuos y elementos de trabajo estarán a cargo de LA "
                     "PRESTADORA. El papel higiénico, las toallas de papel y el jabón de manos estarán a cargo de LA CLIENTE."]),
        ("Precio", [
            f"LA CLIENTE abonará a LA PRESTADORA un precio mensual de {pesos(LIM_AGREED)} más IVA por el servicio descripto, "
            "a partir de enero de 2025.",
            "El precio se actualizará mensualmente según la variación del Índice de Precios al Consumidor (IPC) publicada por "
            "el INDEC, tomando como base el mes de enero de 2025. LA PRESTADORA podrá además trasladar los aumentos que se "
            "acuerden en el convenio colectivo de su actividad, previa notificación con treinta (30) días de anticipación y "
            "conformidad escrita de LA CLIENTE."]),
        ("Facturación y pago", [
            "LA PRESTADORA emitirá una Factura A el último día hábil de cada mes por el servicio del mes. El pago se realizará "
            "mediante débito directo en la cuenta corriente de LA CLIENTE en Banco del Plata Austral S.A., CBU "
            f"{CBU}, a los diez (10) días de la fecha de la factura, conforme la adhesión que LA CLIENTE suscribe en este acto.",
            "LA CLIENTE podrá observar la factura dentro de los cinco (5) días de recibida; las diferencias se regularizarán "
            "mediante nota de crédito en la facturación siguiente."]),
        ("Plazo", ["El contrato rige desde el 2 de enero de 2025 por el término de un (1) año y se renovará automáticamente por "
                   "períodos iguales, salvo comunicación en contrario con treinta (30) días de anticipación. Cualquiera de las "
                   "partes podrá rescindirlo sin causa con un preaviso de treinta (30) días."]),
        ("Daños", ["LA PRESTADORA responderá por los daños que su personal cause a los bienes de LA CLIENTE o de terceros en "
                   "ocasión del servicio. Los daños deberán ser comunicados por escrito dentro de los cinco (5) días."]),
        ("Confidencialidad", ["El personal de LA PRESTADORA no podrá manipular documentación ni equipos informáticos de LA "
                              "CLIENTE más allá de su limpieza superficial, y guardará reserva sobre lo que conozca en las "
                              "oficinas."]),
        ("Jurisdicción", ["Las partes se someten a los Tribunales Nacionales Ordinarios de la Ciudad Autónoma de Buenos Aires."]),
    ]
    plan = [grid([["Tarea", "Frecuencia"],
                  ["Barrido y trapeado de pisos de todos los ambientes", "Cada visita"],
                  ["Limpieza y desinfección de baños (sanitarios, griferías, espejos)", "Cada visita"],
                  ["Limpieza de cocina, bacha, mesadas y vajilla del día", "Cada visita"],
                  ["Vaciado de cestos y retiro de residuos (separación en origen)", "Cada visita"],
                  ["Limpieza de escritorios despejados, sillas y mesa de reuniones", "Cada visita"],
                  ["Limpieza de vidrios interiores y puertas vidriadas", "Semanal (viernes)"],
                  ["Limpieza de heladera y microondas", "Semanal (viernes)"],
                  ["Limpieza de vidrios exteriores accesibles desde el interior y aberturas", "Mensual"],
                  ["Repaso de zócalos, luminarias accesibles y depósito", "Mensual"]], [120 * mm, 46 * mm])]
    parties = [party("Por LA PRESTADORA", "Marta Gómez Vidal", dni_=dni("Marta Gómez Vidal"), caracter="Socia gerente",
                     company="LIMPIEZAS INTEGRALES NORTE S.R.L.", color="#202020",
                     stamp=["LIMPIEZAS INTEGRALES NORTE S.R.L.", f"CUIT {LIM['cuit']}", "Marta Gómez Vidal - Socia Gerente"]),
               dict(BS_VALERIA, label="Por LA CLIENTE")]
    st = contract_story(title="CONTRATO DE LOCACIÓN DE SERVICIOS DE LIMPIEZA", subtitle="Oficinas Gorriti 4870, 2° piso",
                        intro=intro, clauses=C, closing="Se firman dos ejemplares de un mismo tenor.", parties=parties,
                        seed="lim", anexos=[("ANEXO I<br/>PLAN DE TAREAS", plan)])
    return st, parties


def build_limpieza(base=None):
    st, parties = lim_story()
    on = page_fn("Contrato de limpieza — Limpiezas Integrales Norte / Brote Sur", "",
                 initials=initials_for(parties, "lim"))
    return emit(os.path.join(base or LIM_DIR, "Contrato limpieza 2025 - Limpiezas Integrales Norte firmado.pdf"), st,
                mode="scan", when=LIM_DATE + dt.timedelta(days=2), on_page=on,
                meta=dict(tipo="Contrato de servicios de limpieza", proveedor="S21", contraparte=LIM["name"],
                          fecha=LIM_DATE.isoformat(), inicio="2025-01-02", fin="2026-01-01 (renovación automática anual)",
                          precio="400000 ARS/mes + IVA (enero 2025)", ajuste="mensual IPC base enero 2025",
                          plazo_pago="débito directo a 10 días de la factura", iva="RI - Factura A",
                          firmado_por="ambas partes",
                          trampa="TRAMPA: factura 420.000 + IVA desde enero 2025 (5% por encima de lo pactado, "
                                 "se arrastra con el ajuste IPC)"))


ART_DATES = [dt.date(2025, 1, 3), dt.date(2025, 7, 2), dt.date(2026, 1, 5), dt.date(2026, 7, 2)]
ART_NAME = "Amparo Laboral ART S.A."


def art_story(d):
    k = ART_DATES.index(d)
    staff = LIM_STAFF[:2] if k < 2 else [LIM_STAFF[0], LIM_STAFF[2]]
    st = [Spacer(1, 2 * mm), H("CERTIFICADO DE COBERTURA", HVT),
          H(f"{ART_NAME} · Aseguradora de Riesgos del Trabajo · Contrato de afiliación N° 418.027"),
          H(f"Certificado N° {d.year}-{1180443 + k * 52117} · Emitido el {dnum(d)}"), Spacer(1, 4 * mm),
          H(f"Por la presente se certifica que la empresa <b>{esc(LIM['name'].upper())}</b>, CUIT {LIM['cuit']}, con domicilio "
            "en Av. Constituyentes 4980, CABA, se encuentra afiliada a esta Aseguradora de Riesgos del Trabajo, con "
            "contrato vigente y cobertura de las prestaciones previstas en la Ley N° 24.557 y sus modificatorias, para el "
            "personal que se detalla a continuación, a la fecha de emisión del presente."), Spacer(1, 3 * mm)]
    rows = [["Apellido y nombre", "CUIL", "Tarea", "Alta en la ART"]]
    for i, (n, cuil) in enumerate(staff):
        alta = dt.date(2021 + i, 3 + 2 * i, 1) if i < 2 else dt.date(2025, 11, 3)
        if n.startswith("Carlos"):
            alta = dt.date(2025, 11, 3)
        rows.append([esc(n), cuil, "Operario/a de limpieza", dnum(alta)])
    st.append(hv_grid(rows, [60 * mm, 36 * mm, 42 * mm, 28 * mm]))
    st.append(Spacer(1, 4 * mm))
    st.append(H("<b>Cláusula de no repetición.</b> " + ART_NAME + " renuncia en forma expresa a iniciar toda acción de "
                "repetición o de regreso contra <b>BROTE SUR COMUNICACIÓN S.R.L.</b>, CUIT " + CUIT + ", sus funcionarios, "
                "empleados u obreros, sea con fundamento en el artículo 39, apartado 5, de la Ley N° 24.557 o en cualquier otra "
                "norma jurídica, con motivo de las prestaciones en especie o dinerarias que se vea obligada a otorgar o abonar "
                "al personal dependiente o ex dependiente de la empresa asegurada, alcanzados por la cobertura de la presente "
                "póliza, por accidentes del trabajo o enfermedades profesionales sufridos o contraídos por el hecho o en "
                "ocasión del trabajo, o en el trayecto entre el domicilio del trabajador y el lugar de trabajo."))
    st.append(H(f"La presente cláusula tendrá vigencia desde el {dnum(d)} y hasta el {dnum(add_months(d, 6) - dt.timedelta(days=1))}, "
                "salvo rescisión del contrato de afiliación, que será comunicada al beneficiario con quince (15) días de "
                "anticipación."))
    st.append(H("Lugar de trabajo: Gorriti 4870, 2° piso, CABA. Horario: lunes, miércoles y viernes de 8 a 11 h."))
    st.append(Spacer(1, 10 * mm))
    st.append(D.Signature(f"art-{d}", w=40 * mm, h_=11 * mm, color="#202020"))
    st.append(H("____________________________<br/>Firma y sello digital<br/>Gerencia de Afiliaciones — " + ART_NAME))
    st.append(Spacer(1, 4 * mm))
    st.append(H(f"Código de verificación: {D.h('art', d, n=12).upper()} · Verifique la validez del certificado en el portal "
                "de clientes de la aseguradora.", ParagraphStyle("x", parent=HV, fontSize=6.5, textColor=colors.HexColor("#666666"))))
    return st


ART_LH = letterhead("AMPARO LABORAL ART S.A.", "Aseguradora de Riesgos del Trabajo · Av. Corrientes 1385, piso 9 · "
                    "C1043 CABA · Centro de atención 0800-345-2780", color="#1C4E80", mark="rect")


def build_art(d, base=None):
    k = ART_DATES.index(d)
    nm = ["Certificado ART Limpiezas Norte ene-2025.pdf", "cert ART + no repeticion jul25.pdf",
          "Certificado cobertura ART 2026 - Limpiezas Integrales Norte.pdf", "ART julio 2026 limpieza.pdf"][k]
    return emit(os.path.join(base or LIM_DIR, "ART y seguros", nm), art_story(d), mode="digital", when=d, on_page=ART_LH,
                numbers=None, margins=(22, 22, 30, 20), title="Certificado de cobertura", author=ART_NAME,
                creator="Portal Clientes ART",
                meta=dict(tipo="Certificado de cobertura ART con nómina", proveedor="S21", contraparte=ART_NAME,
                          fecha=d.isoformat(), inicio=d.isoformat(), fin=(add_months(d, 6) - dt.timedelta(days=1)).isoformat(),
                          precio="", ajuste="", plazo_pago="", iva="", firmado_por="emitido por la ART", trampa=""))


# ================================================================== S20 Fibra Urbana
FIB = SUP["S20"]
FIB_DIR = os.path.join(PROV, "Fibra Urbana (internet y telefonia)")
FIB_DATE = dt.date(2024, 2, 26)
FIB_PRICE_2024 = Decimal(126000)   # March 2024, deflated: 185,000 in January 2025
FIB_LH = letterhead("FIBRA URBANA", "Fibra Urbana S.A. · Av. Córdoba 5260 · C1414 CABA · Empresas: 0810-222-3427 · "
                    "empresas@fibraurbana.com.ar", color="#5B2C83", mark="tri")


def fib_box(label, val, w=None):
    return [H(f"<font size=6.5 color='#666666'>{label}</font><br/>{val}")]


def fib_solicitud_story():
    d = FIB_DATE
    st = [Spacer(1, 1 * mm), H("SOLICITUD DE SERVICIO — CLIENTES EMPRESAS", HVT),
          H(f"Solicitud N° EMP-24-018733 · Fecha: {dnum(d)} · Vendedor: Lautaro Bianchi (cód. 2214)"), Spacer(1, 3 * mm),
          H("<b>1. DATOS DEL CLIENTE</b>", HVB)]
    st.append(hv_grid([["Razón social", "BROTE SUR COMUNICACIÓN S.R.L.", "CUIT", CUIT],
                       ["Condición IVA", "Responsable Inscripto", "IIBB", "Local CABA 1287413-05"],
                       ["Domicilio de instalación", "Gorriti 4870, 2° piso, UF 6 — CABA (C1414)", "Teléfono", "+54 11 4775-2390"],
                       ["Domicilio de facturación", "Ídem instalación", "Correo", "administracion@brotesur.com.ar"],
                       ["Firmante", "Valeria Ponce — socia gerente", "DNI", VALERIA_DNI],
                       ["Contacto técnico", "Tomás Ledesma", "Correo", "tomas@brotesur.com.ar"]],
                      [36 * mm, 64 * mm, 22 * mm, 44 * mm], header=False, font=7.8))
    st += [Spacer(1, 3 * mm), H("<b>2. SERVICIOS SOLICITADOS</b>", HVB)]
    st.append(hv_grid([["Servicio", "Detalle", "Abono mensual (sin IVA)"],
                       ["[X] Plan Pyme Fibra 1 Gb", "Fibra óptica simétrica 1 Gb/1 Gb, 1 IP fija, router Wi-Fi 6 en comodato", ars(Decimal(98000))],
                       ["[X] Telefonía IP", "4 líneas con numeración +54 11 4775-2390 (portabilidad) y central virtual", ars(Decimal(28000))],
                       ["[ ] Backup 4G", "No solicitado", "—"],
                       ["", "<b>Total abono mensual</b>", f"<b>{ars(FIB_PRICE_2024)}</b>"],
                       ["", "Instalación (bonificada 100% por permanencia de 12 meses)", ars(Decimal(0))]],
                      [40 * mm, 92 * mm, 34 * mm], right=(2,), font=7.8))
    st += [Spacer(1, 3 * mm), H("<b>3. ADHESIÓN AL DÉBITO AUTOMÁTICO</b>", HVB),
           H(f"Autorizo a Fibra Urbana S.A. a debitar los importes de las facturas del servicio de la cuenta corriente N° "
             f"0940090418135 del {BANCO}, CBU {CBU}, de titularidad de Brote Sur Comunicación S.R.L., a los diez (10) "
             "días de la fecha de emisión de cada factura. Podré revocar esta autorización en cualquier momento comunicándolo "
             "al banco y a Fibra Urbana S.A."),
           Spacer(1, 3 * mm), H("<b>4. CONDICIONES PARTICULARES</b>", HVB),
           H("Permanencia mínima: doce (12) meses desde la instalación. La baja anticipada generará un cargo equivalente al "
             "abono mensual por cada mes faltante, con un máximo de tres (3) abonos. Los precios podrán actualizarse "
             "mensualmente; las actualizaciones se informarán en la factura con treinta (30) días de anticipación. Fecha de "
             "instalación estimada: 1 de marzo de 2024. Factura A mensual con vencimiento a los 10 días. El cliente declara "
             "conocer y aceptar las Condiciones Generales del Servicio para Clientes Empresas, versión 2024-01, que recibe "
             "en este acto."),
           Spacer(1, 10 * mm)]
    a = [D.Signature("fib-vp", w=42 * mm, h_=12 * mm), H("____________________________"),
         H(f"Firma del cliente — Valeria Ponce<br/>DNI {VALERIA_DNI} — Socia gerente"),
         D.Stamp(STAMP_BS, seed="fibst", w=56 * mm, h_=16 * mm, color="#2B3A8C")]
    b = [D.Signature("fib-lb", w=36 * mm, h_=11 * mm, color="#202020"), H("____________________________"),
         H("Vendedor — Lautaro Bianchi (cód. 2214)<br/>Recepción: Back Office Empresas 27/02/2024")]
    t = Table([[a, b]], colWidths=[90 * mm, 76 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    st.append(t)
    return st


def build_fibra_solicitud(base=None):
    return emit(os.path.join(base or FIB_DIR, "Solicitud alta Fibra Urbana feb 2024 + debito.pdf"), fib_solicitud_story(),
                mode="scan", when=FIB_DATE, on_page=FIB_LH, numbers=None, margins=(20, 20, 28, 16),
                meta=dict(tipo="Solicitud de alta de servicio (internet y telefonía)", proveedor="S20", contraparte=FIB["name"],
                          fecha=FIB_DATE.isoformat(), inicio="2024-03-01", fin="permanencia mínima 12 meses (2025-02-28)",
                          precio="126000 ARS/mes + IVA (marzo 2024)", ajuste="mensual, informado en factura",
                          plazo_pago="débito automático a 10 días de la factura", iva="RI - Factura A",
                          firmado_por="ambas partes", trampa=""))


def fib_condiciones_story():
    sec = [
        ("1. Objeto", "Las presentes Condiciones Generales regulan la prestación por parte de Fibra Urbana S.A. (\"FIBRA "
         "URBANA\") de los servicios de acceso a internet, telefonía IP y servicios asociados (los \"Servicios\") a clientes "
         "empresas y profesionales (el \"Cliente\"), conforme la Solicitud de Servicio firmada por el Cliente. FIBRA URBANA "
         "es licenciataria de Servicios de Tecnologías de la Información y las Comunicaciones."),
        ("2. Instalación", "La instalación se realizará en el domicilio indicado en la Solicitud, previa factibilidad técnica. "
         "El Cliente deberá permitir el acceso del personal técnico y gestionar, en su caso, la autorización del consorcio. "
         "Los equipos (ONT, router y adaptadores telefónicos) se entregan en comodato y son de propiedad de FIBRA URBANA."),
        ("3. Calidad de servicio", "FIBRA URBANA garantiza una disponibilidad mensual del servicio de acceso a internet del "
         "99,5%, excluidas las interrupciones programadas comunicadas con 48 horas de anticipación. La velocidad contratada "
         "es la máxima en la red de acceso; la velocidad efectiva puede variar según el uso, el equipamiento del Cliente y "
         "el tráfico de internet."),
        ("4. Atención de reclamos", "Los reclamos técnicos se reciben las 24 horas en la línea de Empresas y en el portal de "
         "clientes. FIBRA URBANA asignará un número de reclamo y procurará la reparación dentro de las 24 horas hábiles. Si "
         "la interrupción superara las 72 horas corridas por causa imputable a FIBRA URBANA, el Cliente tendrá derecho a un "
         "crédito proporcional en la factura siguiente."),
        ("5. Precio y facturación", "El Cliente abonará el abono mensual vigente, por mes adelantado, más los cargos "
         "variables (llamadas a destinos no incluidos y servicios adicionales). FIBRA URBANA emitirá factura electrónica el "
         "día 5 de cada mes o el hábil siguiente, con vencimiento a los diez (10) días. Los precios podrán ser modificados "
         "mensualmente, informándolo en la factura con treinta (30) días de anticipación; el Cliente podrá rescindir sin cargo "
         "dentro de los treinta (30) días de notificado un aumento si se encontrara cumplida la permanencia mínima."),
        ("6. Mora y suspensión", "La falta de pago al vencimiento producirá la mora automática y devengará intereses a la "
         "tasa activa del Banco de la Nación Argentina. Transcurridos quince (15) días de la mora, FIBRA URBANA podrá "
         "suspender el servicio previa notificación, y rescindir el contrato a los sesenta (60) días."),
        ("7. Débito automático", "La adhesión al débito automático no exime al Cliente de verificar las facturas. Si el débito "
         "fuera rechazado, el Cliente deberá abonar por otros medios dentro de los cinco (5) días."),
        ("8. Permanencia y baja", "La Solicitud puede establecer una permanencia mínima a cambio de bonificaciones. Cumplida "
         "la permanencia, el contrato continúa por tiempo indeterminado y el Cliente puede solicitar la baja en cualquier "
         "momento por los mismos medios por los que contrató, con efecto al cierre del ciclo de facturación."),
        ("9. Uso del servicio", "El Cliente se obliga a utilizar los Servicios conforme la normativa vigente y no podrá "
         "revenderlos ni utilizarlos para el envío de comunicaciones masivas no solicitadas. La numeración telefónica "
         "asignada no es de propiedad del Cliente, sin perjuicio de su derecho a la portabilidad."),
        ("10. Responsabilidad", "FIBRA URBANA no será responsable por el lucro cesante ni por los daños indirectos derivados de "
         "interrupciones del servicio, ni por los contenidos que el Cliente transmita. Su responsabilidad máxima por cualquier "
         "concepto se limita al importe de tres (3) abonos mensuales."),
        ("11. Datos personales", "Los datos del Cliente serán tratados conforme la Ley 25.326 para la prestación de los "
         "Servicios y la facturación. El Cliente puede ejercer sus derechos de acceso, rectificación y supresión."),
        ("12. Equipos en comodato", "A la baja del servicio, el Cliente deberá devolver los equipos dentro de los treinta (30) "
         "días. La falta de devolución generará un cargo equivalente a su valor de reposición."),
        ("13. Modificaciones", "FIBRA URBANA podrá modificar estas Condiciones Generales notificándolo con treinta (30) días de "
         "anticipación. Si el Cliente no aceptara las modificaciones, podrá rescindir sin cargo."),
        ("14. Telefonía IP y llamadas de emergencia", "El servicio de telefonía IP depende del suministro eléctrico y de la "
         "conexión de datos en el domicilio del Cliente. Ante cortes de energía o de la conexión, el servicio, incluidas las "
         "llamadas a los números de emergencia, podría no estar disponible. El Cliente declara conocer esta limitación y se "
         "obliga a informarla a los usuarios de las líneas."),
        ("15. IP fija y seguridad", "La dirección IP fija asignada es de propiedad de FIBRA URBANA y se mantendrá mientras "
         "el servicio se encuentre activo. El Cliente es responsable de la configuración y la seguridad de su red interna, de "
         "sus equipos y de las contraseñas de acceso al router y a la central virtual. FIBRA URBANA no será responsable por "
         "accesos no autorizados originados en la red del Cliente ni por el uso fraudulento de las líneas telefónicas que "
         "resulte de credenciales comprometidas."),
        ("16. Portabilidad numérica", "El Cliente podrá solicitar la portabilidad de su numeración hacia o desde FIBRA "
         "URBANA conforme el Reglamento de Portabilidad Numérica vigente. La portabilidad no extingue las obligaciones de pago "
         "pendientes ni la permanencia mínima pactada."),
        ("17. Cesión", "El Cliente no podrá ceder el contrato sin conformidad de FIBRA URBANA. FIBRA URBANA podrá ceder el "
         "contrato a una sociedad vinculada o a quien la suceda en la prestación de los Servicios, notificándolo al Cliente."),
        ("18. Notificaciones", "Las notificaciones al Cliente se cursarán al correo electrónico declarado en la Solicitud o "
         "mediante mensajes en la factura. El Cliente podrá notificar a FIBRA URBANA por el portal de clientes o al correo "
         "empresas@fibraurbana.com.ar."),
        ("19. Jurisdicción", "Para cualquier controversia serán competentes los Tribunales Nacionales Ordinarios en lo "
         "Comercial de la Ciudad Autónoma de Buenos Aires."),
    ]
    st = [Spacer(1, 1 * mm), H("CONDICIONES GENERALES DEL SERVICIO — CLIENTES EMPRESAS", HVT), H("Versión 2024-01"),
          Spacer(1, 3 * mm)]
    extra = {"1.": "El Cliente declara haber recibido información clara y detallada sobre las características de los "
                   "Servicios, sus precios y las condiciones de contratación, y que los contrata para su actividad "
                   "comercial.",
             "5.": "Los impuestos, tasas y contribuciones que graven los Servicios estarán a cargo del Cliente. Los "
                   "reclamos sobre la facturación deberán formularse dentro de los treinta (30) días de recibida la "
                   "factura; el reclamo no suspende la obligación de pago de los importes no observados.",
             "8.": "La baja durante la permanencia mínima genera el cargo indicado en la Solicitud. La baja no libera al "
                   "Cliente del pago de los importes devengados hasta la fecha efectiva de la desconexión."}
    for t, x in sec:
        st.append(D.P(t, ST_SMALL_B, markup=True))
        st.append(D.P(x, ST_SMALL, markup=True))
        k = t.split(" ")[0]
        if k in extra:
            st.append(D.P(extra[k], ST_SMALL, markup=True))
    return st


def build_fibra_condiciones(base=None):
    return emit(os.path.join(base or FIB_DIR, "Condiciones Generales Servicio Empresas v2024-01.pdf"), fib_condiciones_story(),
                mode="digital", when=FIB_DATE, on_page=FIB_LH, numbers="Página {p} de {n}", margins=(20, 20, 28, 16),
                title="Condiciones Generales del Servicio - Empresas", author="Fibra Urbana S.A.", creator="Adobe InDesign",
                meta=dict(tipo="Condiciones generales del servicio (internet y telefonía)", proveedor="S20",
                          contraparte=FIB["name"], fecha=FIB_DATE.isoformat(), inicio="2024-03-01", fin="indeterminado",
                          precio="según solicitud", ajuste="mensual con aviso de 30 días", plazo_pago="10 días",
                          iva="RI - Factura A", firmado_por="no requiere firma (aceptadas en la solicitud)", trampa=""))


# ================================================================== supplier registration forms
ALTA = {  # code: (date, mode, contact, phone)
    "S09": (dt.date(2024, 12, 18), "digital", "Diego Rodríguez", "11 6123-4471"),
    "S05": (dt.date(2024, 12, 20), "digital", "Paula Medina", "11 5832-0916"),
    "S10": (dt.date(2025, 1, 21), "digital", "Leandro Navarro", "11 3390-2287"),
    "S03": (dt.date(2025, 2, 10), "digital", "Victoria Cabrera", "11 4471-9035"),
    "S11": (dt.date(2025, 1, 13), "digital", "Emiliano Fernández", "11 6702-1148"),
    "S15": (dt.date(2025, 2, 4), "scan", "Hernán Quiroga", "11 4776-8821"),
    "S16": (dt.date(2025, 5, 12), "scan", "Silvana Rey", "11 4931-0457"),
    "S18": (dt.date(2025, 2, 5), "scan", "Gabriel Ortiz", "11 4857-3310"),
    "S21": (dt.date(2024, 12, 16), "scan", "Marta Gómez Vidal", "11 4572-6604"),
    "S22": (dt.date(2024, 12, 10), "digital", "Agustina Ferraro", "11 4815-2290"),
}


def alta_story(code):
    s = SUP[code]
    d, mode, contact, tel = ALTA[code]
    mt = s["vat_status"] == "MT"
    if mt:
        bank, acct = "Mercado Pago (CVU)", "0000003100" + s["cuit"].replace("-", "")[:10] + f"{int(s['cuit'][-1]) * 7 + 10:02d}"
    else:
        bank, acct = sup_cbu(code)
    iibb = "Exento / Régimen Simplificado CABA" if mt else f"Local CABA {R('iibb', code).randint(1000000, 1999999)}-0{R('iibb2', code).randint(1, 9)}"
    st = [H("FORMULARIO DE ALTA DE PROVEEDOR", HVT), H("Brote Sur Comunicación S.R.L. · Administración · ADM-F03 rev. 2"),
          Spacer(1, 3 * mm), H("<b>A. Datos fiscales</b>", HVB),
          hv_grid([["Razón social / Nombre y apellido", esc(s["name"])], ["CUIT", s["cuit"]],
                   ["Condición frente al IVA", "Monotributo (emite Factura C)" if mt else "Responsable Inscripto (emite Factura A)"],
                   ["Ingresos Brutos", iibb],
                   ["Ganancias", "No corresponde (monotributo)" if mt else "Inscripto"],
                   ["Domicilio fiscal", esc(SUP_DOM.get(code, "CABA"))],
                   ["Actividad / rubro", esc(s["specialty"])]], [60 * mm, 106 * mm], header=False),
          Spacer(1, 3 * mm), H("<b>B. Contacto</b>", HVB),
          hv_grid([["Contacto comercial", esc(contact)], ["Teléfono", tel], ["Correo para órdenes y pagos", esc(s["email"])]],
                  [60 * mm, 106 * mm], header=False),
          Spacer(1, 3 * mm), H("<b>C. Datos para pagos</b>", HVB),
          hv_grid([["Entidad", esc(bank)], ["CBU / CVU", acct], ["Titular de la cuenta", esc(s["name"])],
                   ["CUIT del titular", s["cuit"]]], [60 * mm, 106 * mm], header=False),
          Spacer(1, 3 * mm), H("<b>D. Documentación adjunta</b>", HVB),
          H(("[X] Constancia de inscripción en ARCA &nbsp; [X] Constancia de CVU &nbsp; [ ] Exclusión de retenciones" if mt else
             "[X] Constancia de inscripción en ARCA &nbsp; [X] Constancia de CBU &nbsp; [X] Constancia IIBB &nbsp; "
             "[ ] Certificado de exclusión de retenciones")),
          Spacer(1, 3 * mm),
          H("El proveedor declara que los datos consignados son correctos y se compromete a informar cualquier modificación. "
            "Brote Sur Comunicación S.R.L. realiza los pagos a proveedores los días viernes, exclusivamente a la cuenta "
            "declarada en este formulario. Los cambios de cuenta deberán solicitarse por escrito con la firma del titular."),
          Spacer(1, 8 * mm)]
    a = [D.Signature(f"alta-{code}", w=40 * mm, h_=11 * mm, color="#202020"), H("____________________________"),
         H(f"Firma del proveedor — {esc(contact)}<br/>Fecha: {dnum(d)}")]
    b = [H("<b>Uso interno</b>"), H(f"Código Colppy: {s['colppy_code']}<br/>Alta en sistema: {dnum(d + dt.timedelta(days=1))}"),
         D.Signature(f"alta-cm-{code}", w=32 * mm, h_=10 * mm), H("Carolina Méndez — Administración")]
    t = Table([[a, b]], colWidths=[90 * mm, 76 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (1, 0), (1, 0), 0.5, colors.HexColor("#999999"))]))
    st.append(t)
    return st


ALTA_DIR = os.path.join(PROV, "Altas de proveedores")


def build_alta(code, base=None):
    s = SUP[code]
    d, mode, contact, tel = ALTA[code]
    nm = D.fname(f"Alta proveedor - {s['name']}") + (" (escaneado).pdf" if mode == "scan" else ".pdf")
    return emit(os.path.join(base or ALTA_DIR, nm), alta_story(code), mode=mode, when=d, on_page=bs_letterhead,
                numbers=None, margins=(20, 20, 16, 20), title="Alta de proveedor", author="Brote Sur Comunicación",
                creator="Google Docs",
                meta=dict(tipo="Formulario de alta de proveedor", proveedor=code, contraparte=s["name"], fecha=d.isoformat(),
                          inicio="", fin="", precio="", ajuste="", plazo_pago="", iva=("Monotributo - Factura C" if
                          s["vat_status"] == "MT" else "RI - Factura A"), firmado_por="proveedor y administración",
                          trampa=""))
