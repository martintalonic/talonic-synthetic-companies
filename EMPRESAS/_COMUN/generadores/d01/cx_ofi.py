"""Office documents: rent guarantee insurance (caución), commercial multi-risk policy, landlord's price notes and the
deposit receipt. Insurers are fictional; amounts tie to the lease and to comprobantes_recibidos (S19, S27)."""
import datetime as dt
import os
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Spacer, PageBreak, Table, TableStyle

from .base import D, SUP, REC, CUIT, BANCO, CBU, MESES, dd, money
from .contratos import S, J, esc, letras, pesos, VALERIA_DNI, STAMP_BS, LEASE_FIRST_RENT
from .cx_base import CX, BS_DOM, emit, ars, dnum, dni_from_cuit, letterhead, q0
from .cx_serv import H, HV, HVB, HVT, hv_grid, ST_SMALL, ST_SMALL_B, cpi, recs

mm = D.mm
SEG = os.path.join(CX, "Seguros")
OFI = os.path.join(CX, "Oficina Gorriti")
LANDLORD = SUP["S19"]
LL_DNI = dni_from_cuit(LANDLORD["cuit"])


# ================================================================== caución (rent guarantee)
CAU_LH = letterhead("CAUCIÓN AUSTRAL SEGUROS S.A.", "Seguros de caución y garantías · Tte. Gral. J. D. Perón 925, piso 4 · "
                    "C1038 CABA · 0810-777-2286 · emisiones@caucionaustral.com.ar", color="#8C6D1F", mark="rect")
CAU_POL = "01-118.442"
CAU_SUM = LEASE_FIRST_RENT * 36
CAU_DATE = dt.date(2024, 2, 20)
CAU_PRIMA = q0(CAU_SUM * Decimal("0.032"))


def caucion_story():
    rec = q0(CAU_PRIMA * Decimal("0.08"))
    sub = CAU_PRIMA + rec
    iva = q0(sub * Decimal("0.21"))
    sell = q0(sub * Decimal("0.012"))
    ssn = q0(sub * Decimal("0.006"))
    premio = sub + iva + sell + ssn
    st = [H("PÓLIZA DE SEGURO DE CAUCIÓN", HVT), H("Garantía de obligaciones emergentes de contratos de locación"),
          Spacer(1, 3 * mm),
          hv_grid([["Póliza N°", CAU_POL, "Endoso", "0 (emisión)"],
                   ["Fecha de emisión", dnum(CAU_DATE), "Productor asesor", "Mariano Lugones — Matr. 71.224"],
                   ["Ramo", "Caución — Alquileres", "Moneda", "Pesos argentinos"]],
                  [32 * mm, 55 * mm, 30 * mm, 49 * mm], header=False), Spacer(1, 3 * mm),
          H("<b>CONDICIONES PARTICULARES</b>", HVB),
          hv_grid([["Tomador", f"BROTE SUR COMUNICACIÓN S.R.L. — CUIT {CUIT} — {BS_DOM}"],
                   ["Asegurado (beneficiario)", f"RAÚL BENEGAS — DNI {LL_DNI} — CUIT {LANDLORD['cuit']} — Charcas 4418, 6° B, CABA"],
                   ["Objeto garantizado", "Cumplimiento de las obligaciones del Tomador en su carácter de locatario bajo el "
                                          "contrato de locación de la unidad funcional N° 6, segundo piso, Gorriti 4870, "
                                          "CABA, celebrado el 22/02/2024, por el plazo de 36 meses desde el 01/03/2024: "
                                          "pago de alquileres, expensas ordinarias y servicios a cargo del locatario."],
                   ["Suma asegurada", f"{ars(CAU_SUM)} ({esc(letras(int(CAU_SUM)))} pesos), equivalente a 36 meses del "
                                      "alquiler inicial"],
                   ["Vigencia", "Desde el 01/03/2024 y hasta la extinción de las obligaciones del Tomador garantizadas por "
                                "la presente póliza, incluida la restitución del inmueble"],
                   ["Actualización", "El Asegurado podrá solicitar anualmente el endoso de actualización de la suma asegurada "
                                     "en función del precio vigente de la locación; el endoso devengará el premio "
                                     "complementario correspondiente."]],
                  [42 * mm, 124 * mm], header=False), Spacer(1, 3 * mm),
          H("<b>LIQUIDACIÓN DEL PREMIO</b>", HVB),
          hv_grid([["Concepto", "Importe"], ["Prima", ars(CAU_PRIMA)], ["Recargo administrativo", ars(rec)],
                   ["IVA 21%", ars(iva)], ["Impuesto de sellos CABA", ars(sell)], ["Tasa SSN", ars(ssn)],
                   ["<b>Premio total (pago único)</b>", f"<b>{ars(premio)}</b>"]], [120 * mm, 46 * mm], right=(1,)),
          Spacer(1, 2 * mm),
          H("Forma de pago: contado, por transferencia, previo a la entrega de la póliza al Asegurado. El premio no es "
            "reembolsable una vez entregada la póliza."), Spacer(1, 3 * mm),
          H("<b>Codeudores solidarios del Tomador:</b> Valeria Ponce (DNI " + VALERIA_DNI + ") y Tomás Ledesma, socios de la "
            "sociedad tomadora, conforme la solicitud de seguro firmada el 19/02/2024."),
          PageBreak(), H("<b>CONDICIONES GENERALES — SEGURO DE CAUCIÓN DE ALQUILERES</b>", HVB), Spacer(1, 2 * mm)]
    cg = [
        ("Artículo 1 — Ley de las partes", "Las partes contratantes se someten a las disposiciones de la Ley de Seguros N° "
         "17.418 y a las de la presente póliza. En caso de discordancia entre las Condiciones Generales y las Particulares, "
         "predominarán estas últimas."),
        ("Artículo 2 — Objeto del seguro", "La presente póliza garantiza al Asegurado, hasta la suma indicada en las "
         "Condiciones Particulares, el cobro de las sumas adeudadas por el Tomador en virtud del contrato de locación "
         "identificado, por los conceptos allí indicados. La garantía no cubre multas, cláusulas penales, intereses "
         "punitorios, honorarios ni gastos judiciales, salvo indicación expresa."),
        ("Artículo 3 — Vigencia", "Los derechos del Asegurado comienzan con la vigencia del contrato de locación y subsisten "
         "hasta la extinción de las obligaciones del Tomador. La falta de pago del premio por parte del Tomador no podrá ser "
         "opuesta al Asegurado."),
        ("Artículo 4 — Configuración del siniestro", "El siniestro quedará configurado cuando, habiendo el Asegurado "
         "intimado fehacientemente al Tomador el pago de lo adeudado, éste no lo hubiera abonado dentro del plazo de diez (10) "
         "días. El Asegurado deberá denunciar el siniestro al Asegurador dentro de los treinta (30) días de configurado, "
         "acompañando copia del contrato, de la intimación y la liquidación de la deuda."),
        ("Artículo 5 — Pago de la indemnización", "El Asegurador abonará la indemnización dentro de los quince (15) días de "
         "aceptado el siniestro, hasta el límite de la suma asegurada. Los pagos efectuados reducirán en igual medida la "
         "suma asegurada remanente."),
        ("Artículo 6 — Subrogación", "Una vez abonada la indemnización, el Asegurador se subrogará en los derechos del "
         "Asegurado contra el Tomador y sus codeudores solidarios, hasta el monto pagado."),
        ("Artículo 7 — Modificaciones del contrato garantizado", "Las prórrogas, renovaciones o modificaciones del contrato "
         "de locación que agraven el riesgo deberán ser aceptadas por el Asegurador mediante endoso. En su defecto, la "
         "garantía se mantendrá en los términos originales."),
        ("Artículo 8 — Restitución del inmueble", "Restituido el inmueble y canceladas las obligaciones garantizadas, el "
         "Asegurado deberá entregar al Tomador la constancia de libre deuda, que éste presentará al Asegurador para la baja "
         "de la póliza."),
        ("Artículo 9 — Prescripción", "Las acciones fundadas en la presente póliza prescriben en el plazo de un (1) año "
         "contado desde que la correspondiente obligación es exigible."),
        ("Artículo 10 — Domicilio y jurisdicción", "Para todas las cuestiones derivadas de la presente póliza las partes "
         "constituyen domicilio en los indicados y se someten a la jurisdicción de los tribunales ordinarios del domicilio "
         "del Asegurado."),
    ]
    for t, x in cg:
        st += [D.P(t, ST_SMALL_B, markup=True), D.P(x, ST_SMALL, markup=True)]
    st += [Spacer(1, 6 * mm), D.Signature("cau-firma", w=38 * mm, h_=11 * mm, color="#202020"),
           H("____________________________<br/>Firma autorizada — Caución Austral Seguros S.A.<br/>Gerencia Técnica")]
    return st, premio


def build_caucion(base=None):
    st, premio = caucion_story()
    return emit(os.path.join(base or SEG, "Poliza caucion alquiler 01-118442 Caucion Austral.pdf"), st, mode="digital",
                when=CAU_DATE, on_page=CAU_LH, numbers="Página {p} de {n}", margins=(22, 22, 30, 20),
                title=f"Póliza {CAU_POL}", author="Caución Austral Seguros S.A.", creator="Sistema de emisión",
                meta=dict(tipo="Póliza de seguro de caución (alquiler)", proveedor="", contraparte="Caución Austral Seguros S.A.",
                          fecha=CAU_DATE.isoformat(), inicio="2024-03-01", fin="hasta restitución del inmueble (contrato a 2027-02-28)",
                          precio=f"premio único {premio} ARS (pagado feb-2024)", ajuste="endoso anual a pedido del asegurado",
                          plazo_pago="contado", iva="", firmado_por="emitida por la aseguradora",
                          trampa="", observacion="Sin endoso de actualización en 2025/2026 aunque el contrato lo exige "
                                                 "(el locador lo reclama en su nota de diciembre de 2025)"))


# ================================================================== integral de comercio (S27)
INT = SUP["S27"]
INT_LH = letterhead("SEGUROS DEL LITORAL", "Seguros del Litoral Compañía de Seguros S.A. · Av. Leandro N. Alem 815, piso 6 · "
                    "C1001 CABA · Atención 0800-555-4871 · clientes@segurosdellitoral.com.ar", color="#00587A", mark="circle")


def integral_story(year):
    cuotas = [r for r in recs("S27") if dd(r["fecha"]).year == year]
    first = money(cuotas[0]["neto"])
    k = year - 2025
    f = cpi(dt.date(year, 1, 1)) / cpi(dt.date(2025, 1, 1))
    def sa(x):
        return q0(Decimal(x) * f / 100000) * 100000
    pol = f"0457-0089321-{k + 1:02d}"
    emis = dt.date(year - 1, 12, 18 + k)
    st = [H("PÓLIZA — SEGURO INTEGRAL DE COMERCIO", HVT),
          H(f"{'Emisión' if k == 0 else 'Renovación'} · Póliza N° {pol} · Fecha de emisión {dnum(emis)}"), Spacer(1, 3 * mm),
          hv_grid([["Asegurado / tomador", f"BROTE SUR COMUNICACIÓN S.R.L. — CUIT {CUIT} — IVA Responsable Inscripto"],
                   ["Ubicación del riesgo", "Gorriti 4870, 2° piso, UF 6, CABA (C1414) — oficinas, 138 m², edificio de "
                                            "hormigón, planta 2 de 8, con portero eléctrico y alarma monitoreada"],
                   ["Actividad", "Agencia de publicidad y comunicación (oficina administrativa y estudio de diseño)"],
                   ["Vigencia", f"Desde las 12 h del 01/01/{year} hasta las 12 h del 01/01/{year + 1}"],
                   ["Productor asesor", "Mariano Lugones — Matr. 71.224"],
                   ["Forma de pago", f"4 cuotas trimestrales (enero, abril, julio y octubre), débito automático en {BANCO}, "
                                     f"CBU {CBU}"]], [40 * mm, 126 * mm], header=False), Spacer(1, 3 * mm),
          H("<b>COBERTURAS Y SUMAS ASEGURADAS</b>", HVB)]
    rows = [["Cobertura", "Suma asegurada", "Franquicia / condiciones"],
            ["Incendio — contenido general (mobiliario, instalaciones)", ars(sa(28000000), 0), "Sin franquicia"],
            ["Incendio — mejoras edilicias del locatario", ars(sa(12000000), 0), "Sin franquicia"],
            ["Robo y/o hurto de contenido general (a primer riesgo absoluto)", ars(sa(9000000), 0), "Franquicia 5% del siniestro"],
            ["Equipos electrónicos (notebooks, monitores, cámaras) — todo riesgo, en ubicación", ars(sa(38000000), 0),
             "Franquicia 10%, mín. $ " + D.num(sa(150000), 0)],
            ["Equipos portátiles fuera de la ubicación (Argentina)", ars(sa(8000000), 0), "Franquicia 15%; excluye robo en vehículos"],
            ["Cristales y vidrios", ars(sa(1500000), 0), "Sin franquicia"],
            ["Daños por agua al contenido", ars(sa(3000000), 0), "Franquicia 5%"],
            ["Responsabilidad civil comprensiva (incluye linderos y ascensores)", ars(sa(50000000), 0),
             "Franquicia 10% del siniestro"],
            ["Gastos extraordinarios y remoción de escombros", ars(sa(2000000), 0), "—"]]
    st.append(hv_grid(rows, [86 * mm, 32 * mm, 48 * mm], right=(1,), font=7.6))
    st += [Spacer(1, 3 * mm), H("<b>PREMIO Y PLAN DE PAGOS</b>", HVB)]
    iva1 = q0(first * Decimal("0.21") * 100) / 100
    rows = [["Cuota", "Vencimiento", "Importe neto", "IVA", "Total"],
            ["1/4", f"07/01/{year}", ars(first), ars(iva1), ars(first + iva1)],
            ["2/4", f"abril {year}", "s/ ajuste", "—", "—"], ["3/4", f"julio {year}", "s/ ajuste", "—", "—"],
            ["4/4", f"octubre {year}", "s/ ajuste", "—", "—"]]
    st.append(hv_grid(rows, [16 * mm, 32 * mm, 40 * mm, 36 * mm, 42 * mm], right=(2, 3, 4)))
    st += [Spacer(1, 2 * mm),
           H("<b>Cláusula de ajuste automático (CL-AJ 12).</b> Las sumas aseguradas y el importe de las cuotas 2 a 4 se "
             "ajustarán al inicio de cada trimestre en la misma proporción que la variación del Índice de Precios al "
             "Consumidor (INDEC) entre el mes de inicio de vigencia y el mes de vencimiento de la cuota. Cada cuota se "
             "facturará con Factura A el cuarto día hábil del trimestre y se debitará a los diez (10) días."),
           Spacer(1, 3 * mm), H("<b>CLÁUSULAS Y EXCLUSIONES PRINCIPALES</b>", HVB)]
    for t, x in [
        ("Medidas de seguridad", "Es condición de cobertura de robo la existencia de puerta de acceso blindada o con "
         "cerradura de doble paleta, alarma con monitoreo activa fuera del horario de trabajo y rejas o vidrios de seguridad "
         "en aberturas accesibles. El incumplimiento libera al asegurador respecto del robo."),
        ("Equipos electrónicos", "Se cubren los equipos detallados en la declaración jurada de equipos anexa a la "
         "solicitud, con antigüedad máxima de cinco (5) años. Se excluyen el desgaste, las fallas de software, la pérdida de "
         "datos y los daños estéticos."),
        ("Responsabilidad civil", "Cubre la responsabilidad del asegurado por daños a terceros causados en la ubicación o "
         "por su actividad. Se excluyen los daños a los bienes de terceros bajo su custodia, la responsabilidad profesional "
         "por el contenido de las piezas de comunicación y la responsabilidad contractual."),
        ("Denuncia de siniestros", "El asegurado deberá denunciar el siniestro dentro de los tres (3) días de conocido y, "
         "en caso de robo, acompañar la denuncia policial. La falta de denuncia en término libera al asegurador, salvo "
         "caso fortuito o fuerza mayor (Ley 17.418, arts. 46 y 47)."),
        ("Infraseguro", "Para incendio, si al momento del siniestro el valor de los bienes excediera la suma asegurada, el "
         "asegurado soportará la parte proporcional del daño (regla proporcional), salvo en las coberturas a primer "
         "riesgo absoluto."),
        ("Mora en el pago", "La cobertura quedará suspendida desde el vencimiento de una cuota impaga y se rehabilitará "
         "desde las 24 h del día de su pago. Transcurridos sesenta (60) días de mora, el asegurador podrá rescindir."),
    ]:
        st += [D.P(t, ST_SMALL_B, markup=True), D.P(x, ST_SMALL, markup=True)]
    st += [PageBreak(), H("<b>CONDICIONES GENERALES COMUNES</b>", HVB)]
    for i, (t, x) in enumerate([
        ("Ley de las partes", "Las partes se someten a la Ley de Seguros N° 17.418 y a las condiciones de la presente póliza."),
        ("Reticencia", "Toda declaración falsa o reticencia de circunstancias conocidas por el asegurado, aun hechas de buena "
         "fe, que a juicio de peritos hubiese impedido el contrato o modificado sus condiciones, hace nulo el contrato."),
        ("Agravación del riesgo", "El asegurado debe denunciar al asegurador las agravaciones del riesgo causadas por un "
         "hecho suyo, antes de que se produzcan, y las debidas a un hecho ajeno, inmediatamente después de conocerlas."),
        ("Pluralidad de seguros", "Quien asegura el mismo interés y el mismo riesgo con más de un asegurador notificará "
         "sin dilación a cada uno de ellos los demás contratos celebrados."),
        ("Cargas del asegurado", "El asegurado está obligado a proveer al asegurador la información necesaria para "
         "verificar el siniestro o la extensión de la prestación, y a permitir las indagaciones necesarias a tal fin."),
        ("Salvamento", "El asegurado está obligado a proveer lo necesario, en la medida de las posibilidades, para evitar o "
         "disminuir el daño y observar las instrucciones del asegurador."),
        ("Abandono", "El asegurado no puede hacer abandono de los bienes afectados por el siniestro, salvo pacto en contrario."),
        ("Pago de la indemnización", "El crédito del asegurado se pagará dentro de los quince (15) días de fijado el monto "
         "de la indemnización o de la aceptación de la indemnización ofrecida, una vez vencido el plazo del artículo 56 de "
         "la Ley de Seguros."),
        ("Rescisión unilateral", "Cualquiera de las partes podrá rescindir el contrato sin expresar causa. Si el asegurador "
         "ejerce este derecho, dará un preaviso no menor de quince (15) días y reembolsará la prima proporcional. Si lo "
         "ejerce el asegurado, el asegurador tendrá derecho a la prima devengada según la tarifa de corto plazo."),
        ("Prescripción", "Las acciones fundadas en el contrato de seguro prescriben en el plazo de un (1) año desde que la "
         "correspondiente obligación es exigible."),
        ("Domicilio y jurisdicción", "Toda controversia se dirimirá ante los jueces competentes del domicilio del "
         "asegurado, siempre que éste se encuentre en la República Argentina."),
    ], 1):
        st += [D.P(f"Cláusula {i} — {t}", ST_SMALL_B, markup=True), D.P(x, ST_SMALL, markup=True)]
    st += [Spacer(1, 6 * mm), D.Signature(f"int-{year}", w=38 * mm, h_=11 * mm, color="#202020"),
           H("____________________________<br/>Firma autorizada — Seguros del Litoral Compañía de Seguros S.A.")]
    return st, pol, emis, first


def build_integral(year, base=None):
    st, pol, emis, first = integral_story(year)
    nm = {2025: "Poliza integral comercio 2025 - Seguros del Litoral.pdf",
          2026: "Renovacion poliza integral 2026 (Seguros del Litoral).pdf"}[year]
    return emit(os.path.join(base or SEG, nm), st, mode="digital", when=emis, on_page=INT_LH, numbers="Página {p} de {n}",
                margins=(22, 22, 30, 20), title=f"Póliza {pol}", author="Seguros del Litoral", creator="Sistema de emisión",
                meta=dict(tipo="Póliza integral de comercio", proveedor="S27", contraparte=INT["name"], fecha=emis.isoformat(),
                          inicio=f"{year}-01-01", fin=f"{year + 1}-01-01", precio=f"cuota trimestral {first} ARS + IVA (enero {year})",
                          ajuste="trimestral IPC (cláusula CL-AJ 12)", plazo_pago="débito automático a 10 días de la factura",
                          iva="RI - Factura A", firmado_por="emitida por la aseguradora", trampa=""))


# ================================================================== landlord notes and deposit receipt
def rent_table(year):
    rs = {dd(r["fecha"]).month: money(r["neto"]) for r in recs("S19") if dd(r["fecha"]).year == year}
    if year == 2024:
        rows = [(dt.date(2024, 3, 1), LEASE_FIRST_RENT), (dt.date(2024, 4, 1), Decimal(1333000)),
                (dt.date(2024, 5, 1), Decimal(1390000))]
        base = cpi(dt.date(2025, 1, 1))
        for m in range(6, 13):
            rows.append((dt.date(2024, m, 1), q0(Decimal(1800000) * cpi(dt.date(2024, m, 1)) / base / 1000) * 1000))
        return rows
    return [(dt.date(year, m, 1), v) for m, v in sorted(rs.items())]


def nota_story(which):
    if which == 2024:
        d, y, nxt = dt.date(2024, 12, 23), 2024, (dt.date(2025, 1, 1), Decimal(1800000))
    else:
        d, y, nxt = dt.date(2025, 12, 22), 2025, (dt.date(2026, 1, 1), Decimal(2364000))
    rows = rent_table(y)
    tab = [["Mes", "Alquiler", "Variación"]]
    prev = None
    for m, v in rows + [nxt]:
        var = "—" if prev is None else D.num((v / prev - 1) * 100, 1) + " %"
        tab.append([f"{MESES[m.month - 1].capitalize()} {m.year}", ars(v, 0), var])
        prev = v
    tab[-1] = [f"<b>{tab[-1][0]}</b>", f"<b>{tab[-1][1]}</b>", f"<b>{tab[-1][2]}</b>"]
    S3 = D.styles(10.5, "Times")
    st = [Spacer(1, 4 * mm), D.P(f"Buenos Aires, {d.day} de {MESES[d.month - 1]} de {d.year}", "r", S3), Spacer(1, 6 * mm),
          D.P("Señores\nBROTE SUR COMUNICACIÓN S.R.L.\nAt. Sra. Valeria Ponce / Sra. Carolina Méndez\nGorriti 4870, 2° piso - "
              "CABA", "n", S3), Spacer(1, 5 * mm),
          D.P(f"Ref.: Contrato de locación Gorriti 4870, 2° piso, UF 6 — Precio de enero de {nxt[0].year}", "b", S3),
          Spacer(1, 3 * mm), D.P("De mi consideración:", "j", S3),
          D.P(f"Conforme la cláusula de actualización del contrato de la referencia, les informo el precio de la locación "
              f"correspondiente a enero de {nxt[0].year}, que asciende a {pesos(nxt[1])}, y les acompaño el detalle de los "
              f"precios del año {y} para su control.", "j", S3), Spacer(1, 2 * mm)]
    t = Table([[D.P(c, ("r" if j else "n"), S3, markup=c.startswith("<b>")) for j, c in enumerate(r)] for r in tab],
              colWidths=[50 * mm, 40 * mm, 30 * mm])
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.black), ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E6E6E6")), ("FONTSIZE", (0, 0), (-1, -1), 9)]))
    st += [t, Spacer(1, 3 * mm)]
    if which == 2024:
        st.append(D.P("Les recuerdo que, como hasta ahora, emitiré la Factura C del mes dentro de los primeros días hábiles "
                      "y que el pago debe realizarse del 1 al 10 de cada mes al CVU indicado en el contrato. En marzo se "
                      "cumple el primer año de la locación.", "j", S3))
    else:
        st.append(D.P("Aprovecho para señalarles que la póliza de caución N° 01-118.442 no fue actualizada al cumplirse el "
                      "primer año del contrato, como prevé la cláusula de Garantía. Les pido que gestionen el endoso de "
                      "actualización antes del 1 de marzo de 2026. Asimismo les recuerdo que el pago debe hacerse del 1 al 10 "
                      "de cada mes: en varios meses de este año la transferencia llegó después del día 10.", "j", S3))
    st += [D.P("Sin otro particular, los saludo atentamente.", "j", S3), Spacer(1, 8 * mm),
           D.Signature(f"benegas-{which}", w=46 * mm, h_=14 * mm, color="#14325A"),
           D.P(f"Raúl Benegas\nDNI {LL_DNI}\nraul.benegas@gmail.com · 11 5419-2087", "n", S3), Spacer(1, 8 * mm)]
    rec = Table([[D.Stamp(["RECIBIDO", d.strftime("%d %b %Y").upper().replace("DEC", "DIC"), "BROTE SUR COMUNICACIÓN"],
                          seed=f"bnrec{which}", w=54 * mm, h_=18 * mm, color="#2B3A8C"),
                  D.Signature(f"bn-cm-{which}", w=28 * mm, h_=10 * mm, strokes=1)]], colWidths=[60 * mm, 40 * mm])
    rec.hAlign = "RIGHT"
    st.append(rec)
    return st, d


def build_nota(which, base=None):
    st, d = nota_story(which)
    nm = {2024: "Nota Benegas - precio enero 2025.pdf", 2025: "nota locador actualizacion alquiler ene-2026 + caucion.pdf"}[which]
    return emit(os.path.join(base or OFI, nm), st, mode="scan", when=d + dt.timedelta(days=1), numbers=None,
                margins=(25, 22, 22, 22),
                meta=dict(tipo="Nota del locador: actualización del alquiler", proveedor="S19", contraparte=LANDLORD["name"],
                          fecha=d.isoformat(), inicio=f"{d.year + 1}-01-01", fin="",
                          precio=("1800000 ARS (enero 2025)" if which == 2024 else "2364000 ARS (enero 2026)"),
                          ajuste="mensual IPC (cláusula de actualización)", plazo_pago="del 1 al 10 de cada mes",
                          iva="Monotributo - Factura C", firmado_por="locador", trampa="",
                          observacion=("" if which == 2024 else "El locador reclama el endoso de la caución y pagos "
                                                                 "posteriores al día 10")))


def recibo_story():
    d = dt.date(2024, 2, 22)
    S3 = D.styles(11, "Times")
    st = [Spacer(1, 10 * mm), D.P("RECIBO", "h1", S3), Spacer(1, 2 * mm),
          D.P(f"Buenos Aires, 22 de febrero de 2024 — Por {ars(LEASE_FIRST_RENT, 0)}", "r", S3), Spacer(1, 8 * mm),
          D.P(f"Recibí de BROTE SUR COMUNICACIÓN S.R.L., CUIT {CUIT}, la suma de {pesos(LEASE_FIRST_RENT)}, en concepto de "
              "DEPÓSITO EN GARANTÍA del contrato de locación de la unidad funcional N° 6, 2° piso, de Gorriti 4870, CABA, "
              "firmado en el día de la fecha, equivalente a un (1) mes del alquiler inicial. El importe fue recibido mediante "
              f"transferencia bancaria desde la cuenta corriente de la locataria en {BANCO} al CVU de mi titularidad "
              "0000003100034740050112.", "j", S3), Spacer(1, 4 * mm),
          D.P("El depósito se restituirá al finalizar la locación en las condiciones previstas en el contrato.", "j", S3),
          Spacer(1, 14 * mm), D.Signature("benegas-rec", w=46 * mm, h_=14 * mm, color="#14325A"),
          D.P(f"Raúl Benegas\nDNI {LL_DNI}\nCUIT {LANDLORD['cuit']}", "n", S3)]
    return st


def build_recibo(base=None):
    return emit(os.path.join(base or OFI, "Recibo deposito garantia Benegas 22-02-2024.pdf"), recibo_story(), mode="scan",
                when=dt.date(2024, 2, 22), numbers=None, margins=(28, 28, 30, 30),
                meta=dict(tipo="Recibo de depósito en garantía", proveedor="S19", contraparte=LANDLORD["name"],
                          fecha="2024-02-22", inicio="", fin="", precio=f"{LEASE_FIRST_RENT} ARS", ajuste="",
                          plazo_pago="", iva="", firmado_por="locador", trampa=""))
