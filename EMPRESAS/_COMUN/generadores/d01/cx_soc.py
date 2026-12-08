"""Corporate (contrato social, partners' meeting minutes, partners' agreement, special power of attorney) and staff
documents (offer letters, internship agreements, NDA and equipment use, onboarding form). Figures tie to Colppy."""
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.platypus import Spacer, PageBreak, Table, TableStyle, KeepTogether

from .base import D, CUIT, MESES, PEOPLE, ORG, R, BANCO
from .contratos import S, J, esc, grid, letras, pesos, dni, VALERIA_DNI, STAMP_BS, BS_REG, curly
from .cx_base import (CX, RRHH, BS_DOM, BS_HEAD, BS_VALERIA, party, contract_story, initials_for, page_fn, emit, ars,
                      dnum, en_dias, bs_letterhead, sig_block, q0, esign_record, add_months, REGISTRY, pesos_c)
from .cx_serv import H, HV, HVB, HVT, hv_grid, cpi

mm = D.mm
SOC = os.path.join(CX, "Societario")
TOMAS_DNI = dni("Tomás Ledesma")
SOCIOS = [("Valeria Ponce", VALERIA_DNI), ("Tomás Ledesma", TOMAS_DNI)]
LIBRO = ("Libro de Actas de Reuniones de Socios N° 1, rubricado por la Inspección General de Justicia el 14 de junio de "
         "2016 bajo el N° 41.207-16")


def cuil(key, fem, lo, hi):
    rr = R("cuil", key)
    pref = "27" if fem else "20"
    while True:
        body = f"{pref}{rr.randint(lo, hi)}"
        w = [5, 4, 3, 2, 7, 6, 5, 4, 3, 2]
        r = 11 - sum(int(a) * b for a, b in zip(body, w)) % 11
        if r != 10:
            return f"{body[:2]}-{body[2:]}-{0 if r == 11 else r}"


# Young staff: plausible ID numbers for their age (the generic dni() helper gives 17-34 M)
YOUNG = {"bs04": ("Luciano Ferreyra", False, 41200000, 43900000), "bs15": ("Bruno Castro", False, 44100000, 45600000),
         "bs10": ("Camila Ortiz", True, 40100000, 41900000), "bs14": ("Florencia Giménez", True, 37200000, 38900000),
         "bs12": ("Lucía Morales", True, 38100000, 39700000), "bs09": ("Ignacio Vera", False, 35100000, 36900000)}


def cuit_for(dni_s, pref):
    n = int(dni_s.replace(".", ""))
    for p in (pref, "23"):
        body = f"{p}{n:08d}"
        w = [5, 4, 3, 2, 7, 6, 5, 4, 3, 2]
        r = 11 - sum(int(a) * b for a, b in zip(body, w)) % 11
        if r != 10:
            return f"{body[:2]}-{body[2:]}-{0 if r == 11 else r}"


VALERIA_CUIT = cuit_for(VALERIA_DNI, "27")
TOMAS_CUIT = cuit_for(TOMAS_DNI, "20")
BRUNO_2026 = q0(Decimal(700000) * Decimal("1.065") ** 4 * 100) / 100


def staff_cuil(pid):
    if pid in YOUNG:
        n, f, lo, hi = YOUNG[pid]
        return cuil(pid, f, lo, hi)
    name = ORG[pid]["name"]
    n = int(dni(name).replace(".", ""))
    fem = name.split()[0] in ("Valeria", "Carolina", "Julieta", "Agustina", "Rocío", "Camila", "Lucía", "Florencia")
    pref = "27" if fem else "20"
    for p in (pref, "23"):
        body = f"{p}{n:08d}"
        w = [5, 4, 3, 2, 7, 6, 5, 4, 3, 2]
        r = 11 - sum(int(a) * b for a, b in zip(body, w)) % 11
        if r != 10:
            return f"{body[:2]}-{body[2:]}-{0 if r == 11 else r}"


def staff_dni(pid):
    c = staff_cuil(pid)
    return f"{int(c.split('-')[1]):,}".replace(",", ".")


# ================================================================== contrato social 2016
def acta_style_page(title, folio0):
    def on_page(c, doc):
        w, h = D.A4
        c.setFont("Times-Roman", 8)
        c.setFillColor(colors.HexColor("#444444"))
        c.drawString(25 * mm, h - 13 * mm, D.safe(title))
        c.drawRightString(w - 22 * mm, h - 13 * mm, D.safe(f"Folio {folio0 + doc.page - 1}"))
        c.setLineWidth(0.3)
        c.line(25 * mm, h - 14.5 * mm, w - 22 * mm, h - 14.5 * mm)
        for k, (seed, col) in enumerate([("vp-r", "#1F2F6B"), ("tl-r", "#202020")]):
            s = D.Signature(f"{seed}{doc.page % 3}", w=22 * mm, h_=8 * mm, color=col, strokes=1)
            s.wrap(0, 0)
            s.drawOn(c, w - 50 * mm - 28 * mm * k, 11 * mm)
    return on_page


def contrato_social_story():
    d = dt.date(2016, 4, 18)
    intro = (f"En la Ciudad Autónoma de Buenos Aires, {en_dias(d)}, se reúnen: <b>VALERIA PONCE</b>, argentina, nacida el 14 de "
             f"septiembre de 1977, DNI {VALERIA_DNI}, CUIT {VALERIA_CUIT}, licenciada en Publicidad, casada en primeras "
             "nupcias, con domicilio real en Av. Raúl Scalabrini Ortiz 1550, 7° A, CABA; y <b>TOMÁS LEDESMA</b>, argentino, "
             f"nacido el 2 de marzo de 1982, DNI {TOMAS_DNI}, CUIT {TOMAS_CUIT}, diseñador gráfico, "
             "soltero, con domicilio real en Bonpland 1745, 3° C, CABA; y resuelven constituir una sociedad de "
             "responsabilidad limitada que se regirá por la Ley General de Sociedades N° 19.550 (t.o. 1984) y por las "
             "siguientes cláusulas:")
    A = [
        ("Denominación y domicilio", ["La sociedad se denomina \"BROTE SUR COMUNICACIÓN S.R.L.\" y tiene su domicilio legal "
                                      "en la jurisdicción de la Ciudad Autónoma de Buenos Aires, pudiendo establecer "
                                      "sucursales, agencias o representaciones en cualquier lugar del país o del extranjero."]),
        ("Plazo", ["Su duración es de noventa y nueve (99) años contados desde la fecha de su inscripción en la Inspección "
                   "General de Justicia."]),
        ("Objeto", ["La sociedad tiene por objeto realizar, por cuenta propia, de terceros o asociada a terceros, en el país o "
                    "en el extranjero, las siguientes actividades: (a) <i>Publicidad y comunicación:</i> creación, "
                    "planificación, producción y ejecución de campañas publicitarias y de comunicación institucional, en "
                    "cualquier medio, incluidos los digitales y las redes sociales; gestión de cuentas y comunidades "
                    "digitales; relaciones públicas y prensa; (b) <i>Diseño:</i> diseño gráfico, de identidad corporativa, "
                    "de packaging, editorial, web y de interfaces; (c) <i>Producción de contenidos:</i> producción "
                    "fotográfica y audiovisual, edición y postproducción; (d) <i>Medios:</i> planificación, compra y "
                    "contratación de espacios publicitarios por cuenta y orden de terceros; (e) <i>Consultoría:</i> "
                    "asesoramiento en marketing, marca y estrategia de comunicación; y (f) <i>Capacitación</i> en las "
                    "materias mencionadas. Las actividades que así lo requieran serán prestadas por profesionales con "
                    "título habilitante. A tal fin la sociedad tiene plena capacidad jurídica para adquirir derechos, "
                    "contraer obligaciones y ejercer los actos que no sean prohibidos por las leyes o por este contrato."]),
        ("Capital", ["El capital social se fija en la suma de PESOS CIEN MIL ($ 100.000), dividido en diez mil (10.000) cuotas "
                     "de PESOS DIEZ ($ 10) valor nominal cada una, totalmente suscriptas por los socios en la siguiente "
                     "proporción: Valeria Ponce, cinco mil (5.000) cuotas, por un total de PESOS CINCUENTA MIL ($ 50.000); y "
                     "Tomás Ledesma, cinco mil (5.000) cuotas, por un total de PESOS CINCUENTA MIL ($ 50.000).",
                     "Las cuotas se integran en un veinticinco por ciento (25%) en dinero efectivo en este acto, y el saldo "
                     "dentro del plazo de dos (2) años contados desde la fecha de inscripción de la sociedad.",
                     "El capital podrá aumentarse por decisión de los socios que representen la mayoría del capital social, "
                     "conforme el artículo 160 de la Ley General de Sociedades."]),
        ("Cesión de cuotas", ["Las cuotas son libremente transmisibles entre los socios. La cesión a terceros requerirá la "
                              "conformidad de los socios que representen la mayoría del capital, excluido el cedente. El "
                              "socio que se proponga ceder sus cuotas deberá comunicarlo a la gerencia y a los demás socios, "
                              "quienes tendrán derecho de preferencia por el plazo de treinta (30) días, conforme el "
                              "artículo 153 de la Ley General de Sociedades."]),
        ("Administración y representación", ["La administración, representación legal y uso de la firma social estarán a "
                                             "cargo de uno o más gerentes, socios o no, en forma individual e indistinta, "
                                             "por el plazo de duración de la sociedad. En tal carácter tienen todas las "
                                             "facultades para realizar los actos y contratos tendientes al cumplimiento "
                                             "del objeto social, incluso los previstos en el artículo 375 del Código Civil y "
                                             "Comercial de la Nación, y para otorgar poderes generales o especiales.",
                                             "Los gerentes depositarán en la sociedad una garantía conforme la normativa de "
                                             "la Inspección General de Justicia."]),
        ("Fiscalización", ["La sociedad prescinde de la sindicatura. Los socios ejercerán el derecho de inspección previsto "
                           "en el artículo 55 de la Ley General de Sociedades."]),
        ("Reuniones de socios", ["Las resoluciones sociales se adoptarán en reunión de socios convocada por la gerencia o por "
                                 "cualquier socio, o mediante el procedimiento del artículo 159 de la Ley General de "
                                 "Sociedades. Cada cuota da derecho a un (1) voto. Las resoluciones se adoptarán por las "
                                 "mayorías del artículo 160 de dicha ley y se asentarán en el libro de actas."]),
        ("Ejercicio social y balance", ["El ejercicio social cierra el treinta y uno (31) de diciembre de cada año. A esa "
                                        "fecha se confeccionarán los estados contables conforme las normas vigentes, que "
                                        "serán puestos a disposición de los socios con no menos de quince (15) días de "
                                        "anticipación a la reunión que deba considerarlos."]),
        ("Distribución de utilidades", ["De las utilidades líquidas y realizadas se destinará: (a) el cinco por ciento (5%) "
                                        "al fondo de reserva legal, hasta alcanzar el veinte por ciento (20%) del capital "
                                        "social; (b) la remuneración de los gerentes, en su caso; y (c) el saldo, a "
                                        "distribuir entre los socios en proporción a sus cuotas, o al destino que "
                                        "resuelva la reunión de socios. Las pérdidas serán soportadas en la misma "
                                        "proporción."]),
        ("Disolución y liquidación", ["La sociedad se disolverá por cualquiera de las causales del artículo 94 de la Ley "
                                      "General de Sociedades. La liquidación estará a cargo de la gerencia o de quien "
                                      "designen los socios. Cancelado el pasivo, el remanente se repartirá entre los "
                                      "socios en proporción al capital integrado."]),
        ("Fallecimiento o incapacidad", ["En caso de fallecimiento o incapacidad de un socio, sus herederos o representantes "
                                         "se incorporarán a la sociedad, debiendo unificar su representación. Los socios "
                                         "restantes podrán optar por adquirir las cuotas a su valor según el último balance "
                                         "aprobado."]),
    ]
    st = [J("CONTRATO SOCIAL", "tit"), J("BROTE SUR COMUNICACIÓN S.R.L.", "sub")]
    st.append(J(intro))
    for i, (t, ps) in enumerate(A, 1):
        st.append(J(f"<b>ARTÍCULO {['PRIMERO', 'SEGUNDO', 'TERCERO', 'CUARTO', 'QUINTO', 'SEXTO', 'SÉPTIMO', 'OCTAVO', 'NOVENO', 'DÉCIMO', 'UNDÉCIMO', 'DUODÉCIMO'][i - 1]}. {esc(t.upper())}.</b>", "cl"))
        for p in ps:
            st.append(J(p))
    st.append(J("<b>DISPOSICIONES TRANSITORIAS.</b> Los socios resuelven: (I) Fijar la sede social en la calle Thames 1820, "
                "3° piso, departamento B, de la Ciudad Autónoma de Buenos Aires. (II) Designar gerente a la socia Valeria "
                "Ponce, quien acepta el cargo, constituye domicilio especial en la sede social y declara bajo juramento no "
                "encontrarse comprendida en las prohibiciones e incompatibilidades del artículo 157 y concordantes de la Ley "
                "General de Sociedades, ni ser persona expuesta políticamente. (III) Autorizar a la Dra. Paula Ibarguren, "
                "abogada, T° 98 F° 412 C.P.A.C.F., para realizar todos los trámites de inscripción ante la Inspección "
                "General de Justicia, con facultad de aceptar las observaciones que formule el organismo."))
    st.append(J("En prueba de conformidad, se firman tres (3) ejemplares de un mismo tenor, en el lugar y la fecha indicados."))
    parties = [party("Socia", "Valeria Ponce", dni_=VALERIA_DNI, color="#1F2F6B"),
               party("Socio", "Tomás Ledesma", dni_=TOMAS_DNI, color="#202020")]
    st.append(sig_block(parties, "cs2016"))
    st += [PageBreak(), J("CERTIFICACIÓN DE FIRMAS", "tit"), Spacer(1, 3 * mm),
           J("Libro de Requerimientos N° 38 — Acta N° 211. En la Ciudad Autónoma de Buenos Aires, a los dieciocho días del mes "
             "de abril de dos mil dieciséis, en mi carácter de Escribana titular del Registro Notarial N° 1.871 de esta "
             f"ciudad, CERTIFICO: que las firmas que obran en el documento adjunto, que consta de cuatro fojas, son auténticas "
             f"y han sido puestas en mi presencia por las personas cuya identidad justifico conforme el artículo 306, inciso "
             f"b), del Código Civil y Comercial de la Nación: Valeria PONCE, DNI {VALERIA_DNI}, y Tomás LEDESMA, DNI "
             f"{TOMAS_DNI}, por derecho propio. El requerimiento respectivo ha quedado formalizado simultáneamente por "
             "acta en el libro de requerimientos de mi Registro."),
           Spacer(1, 10 * mm), D.Signature("arregui", w=40 * mm, h_=12 * mm, color="#202020"),
           J("Silvia N. Arregui<br/>Escribana — Registro Notarial N° 1.871<br/>Ciudad Autónoma de Buenos Aires", "t"),
           Spacer(1, 12 * mm),
           J("<b>Constancia de inscripción (transcripción):</b> Inscripto en la Inspección General de Justicia el 12 de mayo de "
             "2016, bajo el N° 4.218 del Libro 148, Tomo — de Sociedades de Responsabilidad Limitada. Trámite N° 7.512.904.",
             "t"),
           Spacer(1, 6 * mm),
           J("<b>Nota marginal (agregada en 2024):</b> Cambio de sede social a Gorriti 4870, 2° piso, CABA, resuelto por "
             "reunión de socios del 29 de febrero de 2024 e inscripto en la IGJ el 18 de junio de 2024 bajo el N° 10.734 del "
             "Libro 176 de S.R.L.", "t")]
    return st, parties


def build_contrato_social(base=None):
    st, parties = contrato_social_story()
    on = page_fn("Contrato social — Brote Sur Comunicación S.R.L.", "Copia certificada",
                 initials=initials_for(parties, "cs2016"))
    return emit(os.path.join(base or SOC, "Contrato social Brote Sur SRL 2016 (copia escaneada).pdf"), st, mode="scan",
                when=dt.date(2024, 6, 20), on_page=on,
                meta=dict(tipo="Contrato social S.R.L.", proveedor="", contraparte="Socios: Valeria Ponce / Tomás Ledesma",
                          fecha="2016-04-18", inicio="2016-05-12 (inscripción IGJ)", fin="99 años", precio="capital $100.000 (10.000 cuotas de $10)",
                          ajuste="", plazo_pago="", iva="", firmado_por="ambos socios con certificación notarial", trampa=""))


# ================================================================== partners' meeting minutes
from . import fin as F  # noqa: E402

_C = F.cierre_2025()                       # final figures, approved by Acta 25 (from the books after year-end entries)
_AMORT = F.BU["1.2.1.01"][2] + F.BU["1.2.1.02"][2]
# Acta 23 (20/01/2026) sees the preliminary close: before the accountant's year-end entries (depreciation, income tax)
COLPPY_2025 = dict(ventas=_C["ventas"], otros=_C["otros"], gastos=_C["gastos"] - _AMORT, pre=_C["pre"] + _AMORT)
GAN_2025 = q0(COLPPY_2025["pre"] * Decimal("0.25") * 100) / 100           # first bracket of the 2025 corporate scale
NET_2025 = COLPPY_2025["pre"] - GAN_2025
RNA_2024 = _C["rna_2024"]
DIST = _C["dist"]


def acta_story(n):
    head = {22: (dt.date(2025, 4, 24), "18:00", 50), 23: (dt.date(2026, 1, 20), "10:00", 52), 24: (dt.date(2026, 3, 20), "11:30", 54), 25: (dt.date(2026, 4, 27), "18:00", 56)}
    d, hora, folio = head[n]
    st = [J(f"ACTA DE REUNIÓN DE SOCIOS N° {n}", "tit"), J(esc(LIBRO), "sub")]
    st.append(J(f"En la Ciudad Autónoma de Buenos Aires, {en_dias(d)}, siendo las {hora} horas, se reúnen en la sede social de "
                "<b>BROTE SUR COMUNICACIÓN S.R.L.</b>, sita en Gorriti 4870, 2° piso, los socios Valeria Ponce, titular de "
                "cinco mil (5.000) cuotas, y Tomás Ledesma, titular de cinco mil (5.000) cuotas, que representan el cien por "
                "ciento (100%) del capital social y de los votos. La reunión se celebra sin convocatoria previa, en los "
                "términos del artículo 158 del Código Civil y Comercial de la Nación, por encontrarse presente la totalidad "
                "de los socios, quienes aprueban por unanimidad el orden del día. Preside la reunión la socia gerente, "
                "Valeria Ponce." + (" Asiste también el Cdor. Martín E. Sarmiento, del estudio contable de la sociedad, quien no "
                                     "vota." if n != 24 else " Asiste la Dra. Paula Ibarguren, asesora legal, quien no vota.")))
    if n == 23:
        od = ["Designación de socios para firmar el acta.",
              "Consideración del estado de resultados especial del ejercicio 2025 (cierre preliminar al 31 de diciembre de "
              "2025) preparado por el estudio contable.",
              "Distribución de utilidades a cuenta del resultado del ejercicio 2025.", "Autorizaciones."]
    elif n == 24:
        od = ["Designación de socios para firmar el acta.",
              "Reforma del Artículo Sexto del contrato social (administración y representación) y designación de un segundo "
              "gerente.", "Aprobación del acuerdo de socios.", "Autorizaciones para la inscripción."]
    elif n == 22:
        od = ["Designación de socios para firmar el acta.",
              "Consideración de los estados contables por el ejercicio económico N° 9 finalizado el 31 de diciembre de "
              "2024 (estado de situación patrimonial, estado de resultados, estado de evolución del patrimonio neto, estado "
              "de flujo de efectivo, notas y anexos) y del informe del auditor.",
              "Tratamiento del resultado del ejercicio.", "Consideración de la gestión de la gerente y de su remuneración.",
              "Autorizaciones."]
    else:
        od = ["Designación de socios para firmar el acta.",
              "Consideración de los estados contables por el ejercicio económico N° 10 finalizado el 31 de diciembre de "
              "2025 (estado de situación patrimonial, estado de resultados, estado de evolución del patrimonio neto, estado "
              "de flujo de efectivo, notas y anexos) y del informe del auditor.",
              "Tratamiento del resultado del ejercicio y ratificación de la distribución de utilidades resuelta por Acta N° 23.",
              "Consideración de la gestión de la gerencia y de su remuneración.", "Autorizaciones."]
    st.append(J("<b>ORDEN DEL DÍA:</b>"))
    for i, x in enumerate(od, 1):
        st.append(J(f"{i}) {x}", "li"))
    st.append(J("<b>Punto 1)</b> Se resuelve por unanimidad que firmen el acta ambos socios presentes."))
    if n == 23:
        st.append(J("<b>Punto 2)</b> La socia gerente pone a consideración el estado de resultados especial del ejercicio 2025 "
                    "elaborado por el estudio contable sobre la base de los registros de la sociedad al cierre de diciembre, "
                    "con las siguientes cifras principales:"))
        st.append(grid([["Concepto", "Importe ($)"],
                        ["Ventas netas de servicios", D.num(COLPPY_2025["ventas"])],
                        ["Otros ingresos (rendimientos y diferencias de cambio)", D.num(COLPPY_2025["otros"])],
                        ["Costos de los servicios y gastos de administración", "(" + D.num(COLPPY_2025["gastos"]) + ")"],
                        ["Resultado antes del impuesto a las ganancias", D.num(COLPPY_2025["pre"])],
                        ["Impuesto a las ganancias estimado", "(" + D.num(GAN_2025) + ")"],
                        ["<b>Resultado neto estimado del ejercicio 2025</b>", f"<b>{D.num(NET_2025)}</b>"],
                        ["Resultados no asignados de ejercicios anteriores", D.num(RNA_2024)],
                        ["<b>Resultados distribuibles</b>", f"<b>{D.num(NET_2025 + RNA_2024)}</b>"]],
                       [120 * mm, 46 * mm]))
        st.append(J("El Cdor. Sarmiento informa que las cifras son preliminares, que la reserva legal se encuentra integrada en "
                    "su totalidad (veinte por ciento del capital social) y que la sociedad cuenta con fondos líquidos "
                    "suficientes. Luego de un breve intercambio, se aprueba por unanimidad el estado de resultados especial."))
        st.append(J(f"<b>Punto 3)</b> La socia gerente propone distribuir a los socios, a cuenta del resultado del ejercicio "
                    f"2025 y con imputación a la cuenta Resultados no asignados, la suma de {pesos(DIST)}, en proporción a "
                    "sus tenencias: PESOS CUARENTA Y OCHO MILLONES ($ 48.000.000) a la socia Valeria Ponce y PESOS CUARENTA Y "
                    "OCHO MILLONES ($ 48.000.000) al socio Tomás Ledesma. El pago se realizará en el día de la fecha mediante "
                    f"transferencia desde la cuenta corriente de la sociedad en {BANCO}. El socio Tomás Ledesma "
                    "propone retener una parte para la compra de equipamiento; la socia gerente señala que el presupuesto "
                    "2026 contempla esa inversión con fondos del giro. Puesta a votación, la propuesta se aprueba por "
                    "unanimidad. La distribución será sometida a ratificación de la reunión que apruebe los estados "
                    "contables del ejercicio."))
        st.append(J("<b>Punto 4)</b> Se autoriza a la socia gerente y a la Sra. Carolina Méndez, responsable de administración, "
                    "a instrumentar las transferencias y registrar la operación."))
    elif n == 24:
        st.append(J("<b>Punto 2)</b> El socio Tomás Ledesma propone que, atento el crecimiento de la sociedad, la "
                    "representación pueda ser ejercida por más de un gerente en forma indistinta, y que se lo designe gerente. "
                    "Se resuelve por unanimidad reformar el Artículo Sexto del contrato social, que queda redactado así: "
                    "\"<i>ARTÍCULO SEXTO. ADMINISTRACIÓN Y REPRESENTACIÓN. La administración, representación legal y uso de la "
                    "firma social estarán a cargo de uno a tres gerentes, socios o no, quienes actuarán en forma individual e "
                    "indistinta, por el plazo de duración de la sociedad. Para la constitución de gravámenes sobre bienes "
                    "registrables, la toma de préstamos por montos superiores al equivalente a cien mil dólares "
                    "estadounidenses (USD 100.000) y la venta de activos esenciales se requerirá la firma conjunta de dos "
                    "gerentes o la previa aprobación de la reunión de socios.</i>\" Se designa gerente al socio Tomás "
                    f"Ledesma, DNI {TOMAS_DNI}, quien acepta el cargo, constituye domicilio especial en la sede social y "
                    "declara no estar comprendido en las prohibiciones del artículo 157 de la Ley General de Sociedades ni "
                    "ser persona expuesta políticamente. Se ratifica la designación de la gerente Valeria Ponce."))
        st.append(J("<b>Punto 3)</b> Se pone a consideración el acuerdo de socios redactado por la Dra. Ibarguren, que regula la "
                    "política de distribución de utilidades, las decisiones reservadas, la transferencia de cuotas y la "
                    "resolución de desacuerdos. Se aprueba por unanimidad y se firma en este acto en instrumento separado."))
        st.append(J("<b>Punto 4)</b> Se autoriza a la Dra. Paula Ibarguren, T° 98 F° 412 C.P.A.C.F., a realizar los trámites "
                    "de inscripción de la reforma y de la designación ante la Inspección General de Justicia."))
    elif n == 22:
        from . import eecc as EE
        a = EE.bal24()
        st.append(J("<b>Punto 2)</b> Se ponen a consideración los estados contables del ejercicio N° 9, que fueron puestos a "
                    "disposición de los socios el 4 de abril de 2025, junto con el informe del auditor, Cdor. Martín E. "
                    "Sarmiento, que contiene una opinión con salvedad por no haberse reexpresado los estados contables en moneda "
                    "homogénea (Resolución Técnica N° 6). Las cifras principales son:"))
        st.append(grid([["Concepto", "Importe ($)"],
                        ["Total del activo", D.num(a["activo"])], ["Total del pasivo", D.num(a["pasivo"])],
                        ["Patrimonio neto", D.num(a["pn"])], ["Ventas netas de servicios", D.num(F.PL_2024["ventas"])],
                        ["Resultado antes del impuesto a las ganancias", D.num(F.PL_2024["pre"])],
                        ["Impuesto a las ganancias", "(" + D.num(F.GAN_2024) + ")"],
                        ["<b>Resultado neto del ejercicio — ganancia</b>", f"<b>{D.num(F.NET_2024)}</b>"]],
                       [120 * mm, 46 * mm]))
        st.append(J("El Cdor. Sarmiento comenta que el impuesto a las ganancias del ejercicio superó el del año anterior por el "
                    "cambio de tramo de la escala, y que los anticipos del ejercicio 2025 se calcularán sobre esa base. Se "
                    "aprueban por unanimidad los estados contables y el informe del auditor."))
        st.append(J(f"<b>Punto 3)</b> El resultado del ejercicio, de {pesos(q0(F.NET_2024))} (cifra redondeada; exactamente $ "
                    f"{D.num(F.NET_2024)}), se destina íntegramente a Resultados no asignados, por encontrarse completa la "
                    "reserva legal. La socia gerente propone no distribuir utilidades en esta oportunidad, atento las "
                    "necesidades de capital de trabajo derivadas de los plazos de cobro de los clientes, y evaluar una "
                    "distribución cuando se conozca el resultado del ejercicio 2025. El socio Tomás Ledesma presta "
                    f"conformidad. El saldo de Resultados no asignados asciende a $ {D.num(F.RNA_2024)}."))
        st.append(J("<b>Punto 4)</b> Se aprueba la gestión de la gerente durante el ejercicio. La gerente manifiesta que no "
                    "percibirá honorarios por el ejercicio 2024, lo que se aprueba por unanimidad."))
        st.append(J("<b>Punto 5)</b> Se autoriza al Cdor. Martín E. Sarmiento a presentar los estados contables ante la "
                    "Inspección General de Justicia."))
    else:
        from . import eecc as EE
        z = EE.bal25()
        pasivo, pn = z["pasivo"], z["pn"]
        st.append(J("<b>Punto 2)</b> Se ponen a consideración los estados contables del ejercicio N° 10, que fueron puestos a "
                    "disposición de los socios el 10 de abril de 2026, junto con el informe del auditor, Cdor. Martín E. "
                    "Sarmiento, que contiene una opinión con salvedad por no haberse reexpresado los estados contables en moneda "
                    "homogénea (Resolución Técnica N° 6), criterio que la gerencia adoptó por razones de costo. Las cifras "
                    "principales son:"))
        st.append(grid([["Concepto", "Importe ($)"],
                        ["Total del activo", D.num(pasivo + pn)], ["Total del pasivo", D.num(pasivo)],
                        ["Patrimonio neto", D.num(pn)], ["Ventas netas de servicios", D.num(_C["ventas"])],
                        ["Resultado antes del impuesto a las ganancias", D.num(_C["pre"])],
                        ["Impuesto a las ganancias", "(" + D.num(_C["gan"]) + ")"],
                        ["<b>Resultado neto del ejercicio — ganancia</b>", f"<b>{D.num(_C['net'])}</b>"]],
                       [120 * mm, 46 * mm]))
        st.append(J("El Cdor. Sarmiento explica que el resultado definitivo es menor que el informado en forma preliminar en "
                    "la reunión del 20 de enero de 2026, por las amortizaciones del ejercicio y el ajuste de la provisión del "
                    "impuesto a las ganancias. Tras un intercambio sobre la evolución de los costos de personal y el atraso "
                    "en las cobranzas de algunos clientes, se aprueban por unanimidad los estados contables y el informe del "
                    "auditor."))
        st.append(J(f"<b>Punto 3)</b> El resultado del ejercicio, de {pesos(q0(_C['net']))} (cifra redondeada; exactamente $ "
                    f"{D.num(_C['net'])}), se destina íntegramente a Resultados no asignados, por encontrarse completa la "
                    f"reserva legal. Se ratifica la distribución de {pesos(DIST)} resuelta por Acta N° 23 del 20 de enero de "
                    f"2026 y abonada en esa fecha, que se imputa a Resultados no asignados, cuyo saldo luego de la "
                    f"distribución asciende a $ {D.num(_C['rna_after'])}."))
        st.append(J("<b>Punto 4)</b> Se aprueba la gestión de los gerentes durante el ejercicio. Los gerentes manifiestan que "
                    "no percibirán honorarios por el ejercicio 2025 y que su retribución consiste en la participación en las "
                    "utilidades, lo que se aprueba por unanimidad."))
        st.append(J("<b>Punto 5)</b> Se autoriza al Cdor. Martín E. Sarmiento a presentar los estados contables ante la "
                    "Inspección General de Justicia."))
    st.append(J(f"No habiendo más asuntos que tratar, se levanta la sesión siendo las "
                f"{int(hora[:2]) + 1}:{hora[3:]} horas, previa lectura y ratificación de la presente."))
    parties = [party("Socia gerente", "Valeria Ponce", dni_=VALERIA_DNI), party("Socio" + (" gerente" if n == 25 else ""),
                                                                               "Tomás Ledesma", dni_=TOMAS_DNI, color="#202020")]
    st.append(sig_block(parties, f"acta{n}"))
    return st, d, folio


ACTA_FILES = {22: "Acta 22 - aprobacion balance 2024 (abr-2025).pdf",
              23: "Acta 23 reunion socios 20-01-2026 distribucion utilidades.pdf",
              24: "Acta 24 - reforma art 6 y designacion gerente (mar-2026).pdf",
              25: "Acta 25 aprobacion balance 2025 - firmada.pdf"}


def build_acta(n, base=None):
    st, d, folio = acta_story(n)
    on = acta_style_page("Brote Sur Comunicación S.R.L. — " + LIBRO.split(",")[0], folio)
    meta = {22: dict(precio=f"resultado neto 2024 {F.NET_2024} ARS", trampa="", tipo="Acta de reunión de socios: aprobación de balance"),
            23: dict(precio="96000000 ARS (48M por socio)", trampa="", tipo="Acta de reunión de socios: distribución de utilidades"),
            24: dict(precio="", trampa="", tipo="Acta de reunión de socios: reforma y designación de gerente"),
            25: dict(precio=f"resultado neto 2025 {_C['net']} ARS", trampa="", tipo="Acta de reunión de socios: aprobación de balance")}[n]
    return emit(os.path.join(base or SOC, ACTA_FILES[n]), st, mode="scan", when=d + dt.timedelta(days=2), on_page=on,
                numbers=None, margins=(25, 22, 22, 26),
                meta=dict(meta, proveedor="", contraparte="Socios", fecha=d.isoformat(), inicio="", fin="", ajuste="",
                          plazo_pago="", iva="", firmado_por="ambos socios"))


# ================================================================== partners' agreement (March 2026)
def acuerdo_socios_story():
    d = dt.date(2026, 3, 20)
    intro = (f"En la Ciudad Autónoma de Buenos Aires, {en_dias(d)}, entre <b>VALERIA PONCE</b>, DNI {VALERIA_DNI}, y "
             f"<b>TOMÁS LEDESMA</b>, DNI {TOMAS_DNI} (cada uno, un \"Socio\", y juntos, los \"Socios\"), titulares en partes "
             "iguales del cien por ciento (100%) del capital social de BROTE SUR COMUNICACIÓN S.R.L., CUIT " + CUIT +
             " (la \"Sociedad\"), celebran el presente acuerdo de socios (el \"Acuerdo\"):")
    cons = ["Que los Socios fundaron la Sociedad en 2016 y desean ordenar por escrito las reglas que han aplicado en la "
            "práctica y las que regirán su relación en adelante;",
            "Que en la reunión de socios del día de la fecha se reformó el contrato social y se designó gerente al Socio Tomás "
            "Ledesma, y se aprobó la celebración del presente;"]
    C = [
        ("Objeto y prelación", ["El Acuerdo regula los derechos y obligaciones de los Socios entre sí y respecto de la "
                                "Sociedad. Ante cualquier contradicción con el contrato social, los Socios votarán y "
                                "actuarán de modo de dar cumplimiento al Acuerdo, en la medida permitida por la ley."]),
        ("Roles", ["Valeria Ponce ejercerá la dirección general, comercial y administrativo-financiera. Tomás Ledesma ejercerá "
                   "la dirección creativa y de producción. Ambos dedicarán a la Sociedad su actividad profesional principal."]),
        ("Política de distribución de utilidades", [
            "Salvo decisión unánime en contrario, la Sociedad distribuirá anualmente no menos del sesenta por ciento (60%) del "
            "resultado neto del ejercicio, una vez cubiertas la reserva legal y una reserva de liquidez equivalente a tres (3) "
            "meses de costos fijos.",
            "Los Socios podrán resolver en el mes de enero una distribución a cuenta, sobre la base de un estado de resultados "
            "especial preparado por el estudio contable, que será ratificada por la reunión que apruebe los estados contables, "
            "tal como se hizo en enero de 2026."]),
        ("Decisiones reservadas", ["Requerirán el voto favorable de ambos Socios: (a) la incorporación de nuevos socios o el "
                                   "aumento de capital; (b) el endeudamiento por encima del equivalente a cincuenta mil "
                                   "dólares estadounidenses (USD 50.000); (c) la contratación de personal con una "
                                   "remuneración superior a la de la directora de cuentas; (d) la celebración de contratos "
                                   "con partes relacionadas de cualquiera de los Socios; (e) el cambio de sede social; y "
                                   "(f) la venta o cesión de la marca \"Brote Sur\" o de la cartera de clientes."]),
        ("Transferencia de cuotas", ["Ningún Socio podrá transferir sus cuotas durante los primeros tres (3) años de vigencia "
                                     "del Acuerdo sin el consentimiento del otro. Vencido ese plazo, regirá el derecho de "
                                     "preferencia del contrato social, a igual precio y condiciones que la oferta de un "
                                     "tercero de buena fe.",
                                     "Si un Socio recibiera una oferta de un tercero por el cien por ciento (100%) de las "
                                     "cuotas, el otro Socio podrá exigir vender sus cuotas en las mismas condiciones "
                                     "(derecho de acompañamiento)."]),
        ("Desacuerdos", ["Si los Socios no lograran acuerdo sobre una decisión reservada durante treinta (30) días, se "
                         "someterán a una mediación privada. Si la mediación fracasara, cualquiera de ellos podrá ofrecer al "
                         "otro la compra de sus cuotas a un precio determinado; el otro deberá, dentro de los treinta (30) "
                         "días, vender a ese precio o comprar al oferente al mismo precio."]),
        ("No competencia y no captación", ["Mientras sean socios y durante dos (2) años posteriores, los Socios no "
                                           "participarán en negocios que compitan con la Sociedad en la Ciudad y la Provincia "
                                           "de Buenos Aires, ni captarán a sus clientes o empleados."]),
        ("Salida, fallecimiento o incapacidad", ["Ante el fallecimiento o la incapacidad de un Socio, el otro tendrá la opción "
                                                 "de adquirir las cuotas a su valor razonable, determinado por un perito "
                                                 "contador independiente sobre la base de un múltiplo de cinco (5) veces el "
                                                 "resultado neto promedio de los dos últimos ejercicios, pagadero en doce (12) "
                                                 "cuotas mensuales."]),
        ("Remuneración de los Socios", ["Cada Socio percibirá una remuneración mensual por sus tareas, de igual monto para "
                                        "ambos, que se fijará anualmente por unanimidad junto con el presupuesto."]),
        ("Confidencialidad", ["Los Socios mantendrán en reserva el contenido del Acuerdo y la información de la Sociedad."]),
        ("Plazo", ["El Acuerdo tendrá una vigencia de diez (10) años y se renovará por períodos de cinco (5) años, salvo "
                   "denuncia de cualquiera de los Socios con seis (6) meses de anticipación."]),
        ("Ley aplicable y jurisdicción", ["Rige la ley argentina. Los Socios se someten a los Tribunales Nacionales Ordinarios "
                                          "en lo Comercial de la Ciudad Autónoma de Buenos Aires."]),
    ]
    parties = [party("Socia", "Valeria Ponce", dni_=VALERIA_DNI), party("Socio", "Tomás Ledesma", dni_=TOMAS_DNI, color="#202020")]
    st = contract_story(title="ACUERDO DE SOCIOS", subtitle="Brote Sur Comunicación S.R.L.", intro=intro, considerandos=cons,
                        preamble_end="POR ELLO, los Socios acuerdan:", clauses=C,
                        closing="Se firman dos (2) ejemplares de un mismo tenor y a un solo efecto.", parties=parties,
                        seed="acuerdo-socios")
    return st, parties


def build_acuerdo_socios(base=None):
    st, parties = acuerdo_socios_story()
    on = page_fn("Acuerdo de socios — Brote Sur Comunicación S.R.L.", "Confidencial",
                 initials=initials_for(parties, "acuerdo-socios"))
    return emit(os.path.join(base or SOC, "Acuerdo de socios 2026 FIRMADO - confidencial.pdf"), st, mode="scan",
                when=dt.date(2026, 3, 23), on_page=on,
                meta=dict(tipo="Acuerdo de socios", proveedor="S23", contraparte="Socios (redactado por Dra. Paula Ibarguren)",
                          fecha="2026-03-20", inicio="2026-03-20", fin="2036-03-20", precio="", ajuste="", plazo_pago="",
                          iva="", firmado_por="ambos socios", trampa="", referencia="Factura S23 del 2026-03-18"))


# ================================================================== special power of attorney (Julieta Sosa)
def poder_story():
    jd = dni("Julieta Sosa")
    txt = (
        "PRIMER TESTIMONIO. ESCRITURA NÚMERO CUARENTA Y CINCO. PODER ESPECIAL: BROTE SUR COMUNICACIÓN S.R.L. a favor de "
        "Julieta SOSA. En la Ciudad Autónoma de Buenos Aires, Capital de la República Argentina, a tres de febrero de dos mil "
        "veintitrés, ante mí, Escribano autorizante, COMPARECE: Valeria PONCE, argentina, nacida el catorce de septiembre de "
        f"mil novecientos setenta y siete, con Documento Nacional de Identidad número {VALERIA_DNI}, casada, con domicilio "
        "especial en Thames 1820, tercer piso, departamento B, de esta ciudad; persona capaz, de mi conocimiento, doy fe. "
        "INTERVIENE en nombre y representación y en su carácter de Gerente de \"BROTE SUR COMUNICACIÓN S.R.L.\", CUIT "
        f"{CUIT}, con domicilio legal en esta ciudad, justificando la existencia de la sociedad y la personería invocada con: "
        "a) Contrato social otorgado por instrumento privado el dieciocho de abril de dos mil dieciséis, inscripto en la "
        "Inspección General de Justicia el doce de mayo de dos mil dieciséis bajo el número 4.218 del Libro 148 de Sociedades "
        "de Responsabilidad Limitada, en cuyas disposiciones transitorias consta su designación como gerente por el plazo de "
        "duración de la sociedad; documentación que en sus originales tengo a la vista para este acto, doy fe. Y la "
        "compareciente, en el carácter invocado, DICE: Que confiere PODER ESPECIAL a favor de Julieta SOSA, Documento "
        f"Nacional de Identidad número {jd}, para que, en nombre y representación de la sociedad, actuando en forma "
        "individual, realice los siguientes actos: PRIMERO: Suscribir acuerdos de confidencialidad y no divulgación con "
        "clientes, potenciales clientes, proveedores y colaboradores, sin limitación de monto. SEGUNDO: Firmar propuestas "
        "comerciales, presupuestos, órdenes de servicio y aceptaciones de órdenes de compra de clientes, por un importe "
        "que no exceda el equivalente a CINCUENTA MIL DÓLARES ESTADOUNIDENSES (USD 50.000) neto de impuestos por operación, "
        "calculado al tipo de cambio vendedor del Banco Central de la República Argentina del día anterior a la firma. "
        "TERCERO: Suscribir notas de ajuste de honorarios que resulten de la aplicación de cláusulas de actualización "
        "pactadas en contratos vigentes, notas de renovación en iguales condiciones y comunicaciones comerciales. CUARTO: "
        "Representar a la sociedad en reuniones con clientes y en licitaciones y concursos privados, presentando ofertas "
        "dentro del límite indicado. QUEDAN EXCLUIDOS de este mandato: la celebración de contratos de abono o de servicios "
        "por plazos superiores a doce meses, la contratación de personal, la toma de préstamos, el otorgamiento de "
        "garantías, la disposición de bienes registrables, la apertura o el manejo de cuentas bancarias y el otorgamiento de "
        "sustituciones. El presente poder se otorga por tiempo indeterminado y subsistirá hasta su revocación expresa "
        "notificada a la apoderada. LEO a la compareciente, quien se ratifica en su contenido y firma ante mí, doy fe. "
        "Valeria PONCE. Ante mí: Gustavo A. FERRER LANÚS. Está mi sello. CONCUERDA con su escritura matriz que pasó ante mí "
        "al folio 146 del Registro Notarial número 2.118 a mi cargo, doy fe. Para la apoderada expido el presente PRIMER "
        "TESTIMONIO en dos fojas, que sello y firmo en el lugar y la fecha de su otorgamiento.")
    st0 = ParagraphStyle("not", parent=S["j"], fontName="Courier", fontSize=9.4, leading=17.5, alignment=0)
    words = txt.split(" ")
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + 1 > 74:
            lines.append(cur + "-" * max(0, 76 - len(cur)))
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur + "-" * max(0, 76 - len(cur)))
    st = [D.P(esc(l).replace("&amp;", "&amp;"), st0) for l in lines]
    st += [Spacer(1, 10 * mm), D.Signature("ferrer", w=40 * mm, h_=12 * mm, color="#202020"),
           D.P("Gustavo A. Ferrer Lanús — Escribano — Registro Notarial N° 2.118 — CABA", "t", S)]
    return st


def build_poder(base=None):
    def on_page(c, doc):
        w, h = D.A4
        c.setFont("Courier-Bold", 9)
        c.drawString(25 * mm, h - 14 * mm, f"Foja {'A' if doc.page == 1 else 'B'} 004.571.{20 + doc.page}")
        c.setFont("Courier", 8)
        c.drawRightString(w - 22 * mm, h - 14 * mm, "Escritura N° 45 - 03/02/2023")
        c.setStrokeColor(colors.HexColor("#999999"))
        c.setLineWidth(0.4)
        c.line(22 * mm, 20 * mm, 22 * mm, h - 20 * mm)
    return emit(os.path.join(base or SOC, "Poder especial Julieta Sosa - escritura 45 (2023).pdf"), poder_story(), mode="scan",
                when=dt.date(2023, 2, 6), on_page=on_page, numbers=None, margins=(28, 20, 22, 22),
                meta=dict(tipo="Poder especial (escritura pública)", proveedor="", contraparte="Apoderada: Julieta Sosa",
                          fecha="2023-02-03", inicio="2023-02-03", fin="hasta revocación",
                          precio="límite USD 50.000 por operación (presupuestos y propuestas)", ajuste="", plazo_pago="",
                          iva="", firmado_por="poderdante ante escribano", trampa=""))


# ================================================================== staff: offer letters
OFFERS = {
    "bs04": dict(date=dt.date(2026, 2, 16), start=dt.date(2026, 3, 2), gross=q0(Decimal(1300000) * Decimal("1.065") ** 4 * 100) / 100,
                 cat="Administrativo B", mode="esign", file="Carta oferta Luciano Ferreyra - firmada (FirmaClara).pdf"),
    "bs14": dict(date=dt.date(2024, 7, 22), start=dt.date(2024, 8, 5), gross=Decimal(1576000), cat="Vendedor B (asimilado: "
                 "planificación de medios)", mode="scan", file="Oferta Florencia Gimenez 2024 firmada.pdf"),
    "bs10": dict(date=dt.date(2024, 9, 16), start=dt.date(2024, 10, 1), gross=Decimal(1396000), cat="Administrativo C "
                 "(asimilado: diseño gráfico)", mode="scan", file="Camila Ortiz - carta oferta y aceptacion.pdf"),
}


def oferta_story(pid):
    o = OFFERS[pid]
    p = PEOPLE[pid]
    boss = PEOPLE[ORG[pid]["reports_to"]]
    d = o["date"]
    st = [Spacer(1, 4 * mm), J(f"Buenos Aires, {d.day} de {MESES[d.month - 1]} de {d.year}"), Spacer(1, 2 * mm),
          J(f"Sr{'a' if pid in ('bs14', 'bs10') else ''}. {esc(p['name'])}<br/>Presente"), Spacer(1, 2 * mm),
          J("<b>Ref.: Propuesta de incorporación</b>"),
          J(f"Nos complace ofrecerte incorporarte a Brote Sur Comunicación S.R.L. en el puesto de <b>{esc(ORG[pid]['title_local'])}</b>, "
            f"en las condiciones que se detallan a continuación. Esta carta resume lo conversado con {esc(boss['name'])} y con "
            "Valeria Ponce durante el proceso de selección.")]
    rows = [["Concepto", "Condición"],
            ["Empleador", f"Brote Sur Comunicación S.R.L. — CUIT {CUIT}"],
            ["Puesto y reporte", f"{esc(ORG[pid]['title_local'])} — reporta a {esc(boss['name'])} ({esc(ORG[boss['id']]['title_local'])})"],
            ["Fecha de ingreso", dnum(o["start"])],
            ["Modalidad", "Contrato de trabajo por tiempo indeterminado (art. 90 LCT). Período de prueba de seis (6) meses "
                          "(art. 92 bis LCT)."],
            ["Convenio y categoría", f"CCT 130/75 (empleados de comercio) — categoría {esc(o['cat'])}"],
            ["Jornada", "Lunes a viernes de 9 a 18 h, con una hora para almorzar. Modalidad híbrida: martes, miércoles y "
                        "jueves en la oficina de Gorriti 4870; lunes y viernes remoto (acuerdo de teletrabajo por separado)."],
            ["Remuneración bruta mensual", f"<b>{ars(o['gross'])}</b>, que incluye el básico de convenio de la categoría y un "
                                           "adicional por función. Se actualiza con las paritarias del CCT y la política "
                                           "salarial de la empresa (revisión trimestral)."],
            ["Pago", "Mensual, hasta el cuarto día hábil del mes siguiente, por transferencia a la cuenta sueldo."],
            ["Vacaciones", "Según la LCT (14 días corridos hasta 5 años de antigüedad), más la semana entre Navidad y Año "
                           "Nuevo, que otorga la empresa a todo el equipo."],
            ["Equipamiento", "Notebook y accesorios provistos por la empresa, conforme el acuerdo de uso de equipos."],
            ["Otros", "Capacitación anual de hasta el equivalente a medio sueldo, a acordar con tu responsable."]]
    st.append(grid(rows, [44 * mm, 122 * mm], bold_first_col=True))
    st.append(Spacer(1, 3 * mm))
    st.append(J("La incorporación queda sujeta a la presentación de la documentación de ingreso (DNI, CUIL, constancia de "
                "domicilio, título y datos de la cuenta sueldo) y a la firma del acuerdo de confidencialidad y uso de equipos. "
                "Los datos personales que nos brindes se utilizarán exclusivamente para la relación laboral, conforme la Ley "
                "25.326."))
    st.append(J("Si estás de acuerdo, te pedimos que nos devuelvas esta carta firmada dentro de los cinco (5) días. ¡Esperamos "
                "trabajar juntos!"))
    vp = dict(BS_VALERIA, label="Por Brote Sur Comunicación S.R.L.")
    emp = party("Aceptación", p["name"], dni_=staff_dni(pid), caracter=f"CUIL {staff_cuil(pid)}", color="#202020")
    if o["mode"] == "esign":
        vp = dict(vp, esign=f"Valeria Ponce · {dnum(d)} 11:02 h")
        emp = dict(emp, esign=f"{p['name']} · {dnum(d + dt.timedelta(days=1))} 20:47 h")
    st.append(sig_block([vp, emp], f"oferta-{pid}"))
    if o["mode"] == "esign":
        st += esign_record(f"Carta oferta — {p['name']}", [
            ("Valeria Ponce", "valeria@brotesur.com.ar", f"Firmó {dnum(d)} 11:02 h", "198.51.100.23"),
            (p["name"], "luciano.ferreyra.ok@gmail.com", f"Firmó {dnum(d + dt.timedelta(days=1))} 20:47 h", "203.0.113.118")],
            dnum(d + dt.timedelta(days=1)), f"oferta-{pid}")
    return st


def build_oferta(pid, base=None):
    o = OFFERS[pid]
    p = PEOPLE[pid]
    folder = os.path.join(base or RRHH, "Legajos", D.fname(p["name"]))
    return emit(os.path.join(folder, o["file"]), oferta_story(pid), mode=o["mode"],
                when=o["date"] + dt.timedelta(days=2), on_page=bs_letterhead, numbers="Página {p} de {n}",
                margins=(22, 22, 18, 22), title="Carta oferta", author="Brote Sur Comunicación", creator="Google Docs",
                meta=dict(tipo="Carta oferta laboral", proveedor="", contraparte=p["name"], fecha=o["date"].isoformat(),
                          inicio=o["start"].isoformat(), fin="indeterminado", precio=f"{o['gross']} ARS brutos/mes",
                          ajuste="paritarias CCT 130/75 y revisión trimestral", plazo_pago="4° día hábil", iva="",
                          firmado_por="ambas partes", trampa=""))


# ================================================================== internship (Ley 26.427)
UNI = "Universidad Tres Fuentes"
UNI_DIR = None
BRUNO_START, BRUNO_END, BRUNO_EXT = dt.date(2025, 1, 6), dt.date(2025, 12, 31), dt.date(2026, 6, 30)


def pas_marco_story():
    d = dt.date(2024, 11, 28)
    intro = (f"En la Ciudad Autónoma de Buenos Aires, {en_dias(d)}, entre la <b>{UNI.upper()}</b>, con domicilio en Av. "
             "Directorio 2245, CABA, representada por su Secretaria de Extensión y Vinculación, Lic. Mónica Haedo (\"LA "
             f"UNIVERSIDAD\"), y {BS_HEAD}, representada por su socia gerente, Valeria Ponce (\"LA EMPRESA\"), se celebra el "
             "presente convenio marco de pasantías educativas en los términos de la Ley N° 26.427:")
    C = [
        ("Objeto", ["LAS PARTES acuerdan implementar un sistema de pasantías educativas para estudiantes de las carreras de "
                    "Comunicación, Diseño y Publicidad de LA UNIVERSIDAD, en el ámbito de LA EMPRESA, como extensión orgánica "
                    "del sistema educativo, conforme la Ley N° 26.427 y sus normas complementarias."]),
        ("Naturaleza", ["La pasantía no genera relación laboral entre el pasante y LA EMPRESA. Su incumplimiento o su "
                        "desnaturalización, en particular el exceso de los plazos o de la carga horaria legal, podrá dar "
                        "lugar a que la relación sea considerada un contrato de trabajo por tiempo indeterminado (art. 19 de "
                        "la Ley N° 26.427)."]),
        ("Acuerdos individuales", ["Cada pasantía se formalizará mediante un acuerdo individual suscripto por LA UNIVERSIDAD, "
                                   "LA EMPRESA y el pasante, que contendrá los datos del pasante, el plan de actividades, "
                                   "los tutores, la duración, el horario y la asignación estímulo."]),
        ("Duración y carga horaria", ["La duración de cada pasantía será de un mínimo de dos (2) meses y un máximo de doce (12) "
                                      "meses, con una carga horaria de hasta veinte (20) horas semanales. Cumplido el plazo, "
                                      "podrá renovarse por hasta seis (6) meses adicionales mediante un nuevo acuerdo "
                                      "individual. En ningún caso la pasantía podrá exceder los dieciocho (18) meses."]),
        ("Asignación estímulo", ["LA EMPRESA abonará al pasante una asignación estímulo mensual calculada sobre el salario "
                                 "básico del convenio colectivo aplicable a la actividad, proporcional a la carga horaria, y "
                                 "le otorgará los beneficios del personal (vacaciones proporcionales y licencias)."]),
        ("Coberturas", ["LA EMPRESA incorporará al pasante a la cobertura de una Aseguradora de Riesgos del Trabajo y le "
                        "brindará cobertura de salud conforme la Ley N° 23.660."]),
        ("Tutorías", ["LA UNIVERSIDAD designará un docente guía y LA EMPRESA un tutor, quienes elaborarán el plan de "
                      "actividades y evaluarán su cumplimiento. LA EMPRESA no podrá tener simultáneamente un número de "
                      "pasantes superior al establecido en la reglamentación según su planta de personal."]),
        ("Gastos administrativos", ["LA EMPRESA abonará a LA UNIVERSIDAD, en concepto de gastos administrativos, un monto "
                                    "equivalente al cinco por ciento (5%) de la asignación estímulo de cada pasante."]),
        ("Vigencia", ["El convenio tendrá una vigencia de dos (2) años, renovable automáticamente por períodos iguales, salvo "
                      "denuncia con sesenta (60) días de anticipación, sin afectar las pasantías en curso."]),
    ]
    parties = [party("Por LA UNIVERSIDAD", "Mónica Haedo", caracter="Secretaria de Extensión y Vinculación",
                     company="UNIVERSIDAD TRES FUENTES", color="#202020",
                     stamp=["UNIVERSIDAD TRES FUENTES", "Secretaría de Extensión", "y Vinculación"]),
               dict(BS_VALERIA, label="Por LA EMPRESA")]
    st = contract_story(title="CONVENIO MARCO DE PASANTÍAS EDUCATIVAS<br/>LEY N° 26.427", subtitle=f"{UNI} — Brote Sur "
                        "Comunicación S.R.L.", intro=intro, clauses=C, closing="Se firman dos ejemplares de un mismo tenor.",
                        parties=parties, seed="pas-marco")
    return st, parties


def pas_ind_story(ext=False):
    p = PEOPLE["bs15"]
    d = dt.date(2025, 12, 15) if ext else dt.date(2024, 12, 20)
    start, end = (dt.date(2026, 1, 1), BRUNO_EXT) if ext else (BRUNO_START, BRUNO_END)
    tit = "ACUERDO INDIVIDUAL DE PASANTÍA — RENOVACIÓN" if ext else "ACUERDO INDIVIDUAL DE PASANTÍA"
    intro = (f"En la Ciudad Autónoma de Buenos Aires, {en_dias(d)}, en el marco del convenio marco de pasantías educativas "
             f"celebrado el 28 de noviembre de 2024 entre la {UNI} (\"LA UNIVERSIDAD\") y Brote Sur Comunicación S.R.L. (\"LA "
             f"EMPRESA\"), se suscribe el presente acuerdo individual con el/la estudiante <b>{esc(p['name'].upper())}</b>, DNI "
             f"{staff_dni('bs15')}, CUIL {staff_cuil('bs15')}, alumno regular de la Licenciatura en Comunicación Digital, "
             "legajo N° 51.384 (\"EL PASANTE\"):")
    C = [("Plazo", [f"La pasantía se desarrollará desde el {dnum(start)} hasta el {dnum(end)}" +
                    (", como renovación por seis (6) meses del acuerdo individual del 20 de diciembre de 2024, cuyo plazo "
                     "vence el 31 de diciembre de 2025. LAS PARTES dejan constancia de que con esta renovación se alcanza el "
                     "plazo máximo de dieciocho (18) meses previsto en el artículo 13 de la Ley N° 26.427, por lo que no "
                     "podrá ser objeto de nuevas renovaciones." if ext else ".")]),
         ("Horario", ["Lunes a viernes de 14 a 18 h (veinte horas semanales), en la sede de LA EMPRESA o en forma remota "
                      "los días que indique el tutor."]),
         ("Plan de actividades", ["Asistencia al equipo de redes sociales en: (a) investigación de tendencias y relevamiento "
                                  "de competencia; (b) redacción de borradores de textos para publicaciones; (c) armado de "
                                  "calendarios de contenido; (d) carga de datos y preparación de reportes mensuales de "
                                  "métricas; y (e) participación como observador en reuniones de planificación."]),
         ("Tutores", [f"Tutora de LA EMPRESA: {esc(PEOPLE['bs12']['name'])} (Community manager). Docente guía de LA "
                      "UNIVERSIDAD: Lic. Ana Beltrame."]),
         ("Asignación estímulo", [f"LA EMPRESA abonará a EL PASANTE una asignación estímulo mensual de " +
                                  (pesos_c(BRUNO_2026) if ext else pesos(Decimal(700000))) +
                                  ", que se actualizará en la misma proporción que los aumentos del CCT 130/75."]),
         ("Coberturas", ["EL PASANTE estará cubierto por la ART de LA EMPRESA y por la obra social que corresponda, conforme "
                         "el convenio marco."]),
         ("Obligaciones de EL PASANTE", ["Cumplir el plan de actividades y el horario, mantener la condición de alumno "
                                         "regular, respetar las normas internas y guardar confidencialidad sobre la "
                                         "información de LA EMPRESA y de sus clientes."]),
         ("Certificado", ["Al finalizar, LA EMPRESA extenderá un certificado con las actividades realizadas y su evaluación."])]
    parties = [party("Por LA UNIVERSIDAD", "Mónica Haedo", caracter="Secretaria de Extensión", company="UNIVERSIDAD TRES FUENTES",
                     color="#202020"), dict(BS_VALERIA, label="Por LA EMPRESA"),
               party("EL PASANTE", p["name"], dni_=staff_dni("bs15"), color="#3A3A3A")]
    st = contract_story(title=tit, subtitle="Ley N° 26.427 — Pasantías educativas", intro=intro, clauses=C,
                        closing="Se firman tres ejemplares de un mismo tenor.", parties=parties,
                        seed=f"pas-ind-{int(ext)}")
    return st, parties, d, start, end


def build_pasantia(which, base=None):
    folder = os.path.join(base or RRHH, "Pasantias")
    if which == "marco":
        st, parties = pas_marco_story()
        return emit(os.path.join(folder, "Convenio marco pasantias Univ Tres Fuentes 2024.pdf"), st, mode="scan",
                    when=dt.date(2024, 12, 2), on_page=page_fn("Convenio marco de pasantías", UNI,
                                                                initials=initials_for(parties, "pas-marco")),
                    meta=dict(tipo="Convenio marco de pasantías (Ley 26.427)", proveedor="", contraparte=UNI,
                              fecha="2024-11-28", inicio="2024-11-28", fin="2026-11-28 (renovación automática)", precio="",
                              ajuste="", plazo_pago="", iva="", firmado_por="ambas partes", trampa=""))
    ext = which == "prorroga"
    st, parties, d, start, end = pas_ind_story(ext)
    nm = "Bruno Castro - renovacion pasantia ene-jun 2026.pdf" if ext else "Acuerdo individual pasantia Bruno Castro 2025.pdf"
    return emit(os.path.join(folder, nm), st, mode="scan", when=d + dt.timedelta(days=3),
                on_page=page_fn("Acuerdo individual de pasantía — Bruno Castro", UNI,
                                initials=initials_for(parties, f"pas-ind-{int(ext)}")),
                meta=dict(tipo="Acuerdo individual de pasantía" + (" (renovación)" if ext else ""), proveedor="",
                          contraparte="Bruno Castro / " + UNI, fecha=d.isoformat(), inicio=start.isoformat(),
                          fin=end.isoformat(), precio=("asignación estímulo " + (f"{BRUNO_2026} ARS/mes" if ext else "700000 ARS/mes")),
                          ajuste="paritarias CCT 130/75", plazo_pago="mensual", iva="", firmado_por="las tres partes",
                          trampa=("TRAMPA: el pasante sigue en la nómina de Colppy de julio a noviembre de 2026, después del "
                                  "máximo legal de 18 meses y sin acuerdo vigente" if ext else "")))


# ================================================================== staff: NDA and equipment use
NDA_ROLLOUT = dt.date(2025, 3, 10)
STAFF = ["bs03", "bs04", "bs05", "bs06", "bs07", "bs08", "bs09", "bs10", "bs11", "bs12", "bs13", "bs14", "bs15"]


def equipo(pid):
    rr = R("equipo", pid)
    note = f"NB-{rr.randint(100, 199)}"
    rows = [["Equipo", "Identificación", "Estado"],
            ["Notebook 14\" — 16 GB RAM / 512 GB SSD, con cargador", f"Inventario {note} — S/N {D.h('sn', pid, n=10).upper()}",
             "Bueno"]]
    if pid in ("bs08", "bs09", "bs10", "bs13"):
        rows.append(["Monitor 27\" 4K calibrado", f"Inventario MON-{rr.randint(10, 40)}", "Bueno"])
    if pid in ("bs13",):
        rows.append(["Cámara mirrorless de la agencia (préstamo para rodajes)", "Inventario CAM-02", "Bueno"])
    rows.append(["Auriculares con micrófono", f"Inventario AUR-{rr.randint(10, 60)}", "Nuevo"])
    return rows


def nda_emp_story(pid):
    p = PEOPLE[pid]
    d = dt.date(2026, 3, 2) if pid == "bs04" else NDA_ROLLOUT
    intro = (f"En la Ciudad Autónoma de Buenos Aires, {en_dias(d)}, entre {BS_HEAD}, representada por su socia gerente, "
             f"Valeria Ponce (\"LA EMPRESA\"), y <b>{esc(p['name'].upper())}</b>, DNI {staff_dni(pid)}, CUIL {staff_cuil(pid)}, "
             f"quien se desempeña como {esc(ORG[pid]['title_local'])} (\"EL/LA COLABORADOR/A\"), se celebra el presente "
             "acuerdo de confidencialidad y uso de equipos, complementario del contrato de trabajo:")
    C = [
        ("Información confidencial", ["Se considera confidencial toda información de LA EMPRESA y de sus clientes a la que "
                                      "EL/LA COLABORADOR/A acceda con motivo de su trabajo, incluyendo briefs, estrategias, "
                                      "lanzamientos, precios, propuestas, datos de facturación, métricas, credenciales de "
                                      "acceso y datos personales de usuarios y clientes."]),
        ("Deber de reserva", ["EL/LA COLABORADOR/A se obliga a no divulgar la información confidencial y a utilizarla "
                              "exclusivamente para sus tareas, durante la relación laboral y por tres (3) años posteriores a "
                              "su extinción (arts. 85 y 88 LCT). No publicará material de clientes en redes o portfolio "
                              "personal sin autorización escrita de LA EMPRESA y del cliente."]),
        ("Accesos y contraseñas", ["Las cuentas de clientes y las herramientas de LA EMPRESA se utilizarán solo con los "
                                   "usuarios asignados, con verificación en dos pasos. Está prohibido compartir contraseñas o "
                                   "guardarlas fuera del gestor de contraseñas de LA EMPRESA."]),
        ("Equipos asignados", ["LA EMPRESA entrega a EL/LA COLABORADOR/A, en carácter de herramienta de trabajo, los equipos "
                               "detallados en el Anexo, que siguen siendo de propiedad de LA EMPRESA. Deberán utilizarse "
                               "con diligencia, principalmente para tareas laborales, y devolverse al finalizar la relación "
                               "o cuando LA EMPRESA lo requiera.",
                               "En caso de pérdida, robo o daño, EL/LA COLABORADOR/A deberá informarlo dentro de las "
                               "veinticuatro (24) horas. LA EMPRESA podrá instalar en los equipos software de seguridad y "
                               "gestión remota, que no se utilizará para controlar el contenido de comunicaciones personales."]),
        ("Propiedad intelectual", ["Las obras, piezas y desarrollos realizados en cumplimiento de las tareas pertenecen a LA "
                                   "EMPRESA (art. 82 LCT y Ley 11.723)."]),
        ("Datos personales", ["EL/LA COLABORADOR/A tratará los datos personales de terceros conforme la Ley 25.326 y las "
                              "instrucciones de LA EMPRESA."]),
        ("Incumplimiento", ["El incumplimiento de este acuerdo podrá considerarse falta grave, sin perjuicio de las acciones "
                            "por daños que correspondan."]),
    ]
    parties = [dict(BS_VALERIA, label="Por LA EMPRESA"),
               party("EL/LA COLABORADOR/A", p["name"], dni_=staff_dni(pid), color="#202020")]
    st = contract_story(title="ACUERDO DE CONFIDENCIALIDAD Y USO DE EQUIPOS", subtitle="Personal en relación de dependencia",
                        intro=intro, clauses=C, closing="Se firman dos ejemplares de un mismo tenor.", parties=parties,
                        seed=f"nda-emp-{pid}",
                        anexos=[("ANEXO<br/>EQUIPOS ENTREGADOS", [grid(equipo(pid), [80 * mm, 60 * mm, 26 * mm]),
                                                                  Spacer(1, 4 * mm),
                                                                  J(f"Recibí los equipos detallados el {dnum(d)}."),
                                                                  D.Signature(f"nda-emp-eq-{pid}", w=36 * mm, h_=10 * mm,
                                                                              color="#202020"),
                                                                  J(esc(p["name"]), "t")])])
    return st, parties, d


def build_nda_emp(pid, base=None):
    p = PEOPLE[pid]
    st, parties, d = nda_emp_story(pid)
    folder = os.path.join(base or RRHH, "Legajos", D.fname(p["name"]))
    nm = f"Confidencialidad y equipos - {p['name']}" + (" (firmado)" if R("ndae", pid).random() < 0.5 else "")
    return emit(os.path.join(folder, D.fname(nm) + ".pdf"), st, mode="scan", when=d + dt.timedelta(days=1),
                on_page=page_fn("Acuerdo de confidencialidad y uso de equipos", p["name"],
                                initials=initials_for(parties, f"nda-emp-{pid}")),
                meta=dict(tipo="Acuerdo de confidencialidad y uso de equipos (empleado)", proveedor="", contraparte=p["name"],
                          fecha=d.isoformat(), inicio=d.isoformat(), fin="3 años después del egreso", precio="", ajuste="",
                          plazo_pago="", iva="", firmado_por="ambas partes", trampa=""))


# ================================================================== onboarding form (Luciano)
def alta_luciano_story():
    pid = "bs04"
    p = PEOPLE[pid]
    o = OFFERS[pid]
    st = [H("FORMULARIO DE ALTA DE PERSONAL", HVT), H("Brote Sur Comunicación S.R.L. · Administración · RRHH-F01 rev. 3"),
          Spacer(1, 3 * mm), H("<b>A. Datos del trabajador</b>", HVB),
          hv_grid([["Apellido y nombre", esc(p["name"])], ["CUIL", staff_cuil(pid)], ["DNI", staff_dni(pid)],
                   ["Correo laboral", p["email"] + " (casilla compartida de administración)"],
                   ["Domicilio", "Declarado en el legajo (no se transcribe)"],
                   ["Cuenta sueldo", "Cuenta sueldo a abrir en " + BANCO + " (pendiente de CBU)"]],
                  [52 * mm, 114 * mm], header=False), Spacer(1, 3 * mm),
          H("<b>B. Datos de la relación laboral</b>", HVB),
          hv_grid([["Fecha de ingreso", dnum(o["start"])], ["Puesto", esc(ORG[pid]["title_local"])],
                   ["Reporta a", "Carolina Méndez — Responsable de administración y finanzas"],
                   ["Convenio / categoría", f"CCT 130/75 — {o['cat']}"], ["Jornada", "Completa — 9 a 18 h — híbrida (3 días en oficina)"],
                   ["Remuneración bruta", ars(o["gross"])],
                   ["Liquida", "Estudio Contable Sarmiento & Galván (dentro del tope de 16 empleados de la Adenda N° 1)"],
                   ["ART", "Cobertura de la ART de la empresa — incorporar a la nómina"],
                   ["Obra social", "Opción del trabajador (formulario de opción a cargo del trabajador)"]],
                  [52 * mm, 114 * mm], header=False), Spacer(1, 3 * mm),
          H("<b>C. Checklist de ingreso</b>", HVB),
          hv_grid([["Tarea", "Responsable", "Estado"],
                   ["Alta temprana en Simplificación Registral (ARCA)", "Estudio contable", f"Hecho {dnum(o['start'] - dt.timedelta(days=3))}"],
                   ["Carta oferta firmada", "Valeria Ponce", f"Hecho {dnum(o['date'] + dt.timedelta(days=1))}"],
                   ["Acuerdo de confidencialidad y uso de equipos", "Carolina Méndez", f"Hecho {dnum(o['start'])}"],
                   ["Entrega de notebook y accesos (correo, Colppy perfil consulta, Drive Administración)", "Tomás Ledesma",
                    f"Hecho {dnum(o['start'])}"],
                   ["Alta en planilla Cobranzas 2026 (nueva, a cargo de Luciano)", "Carolina Méndez", "Hecho 03/03/2026"],
                   ["Alta en la nómina de la ART", "Estudio contable", "Pendiente de constancia"]],
                  [96 * mm, 38 * mm, 32 * mm]), Spacer(1, 8 * mm)]
    a = [D.Signature("alta-lf", w=36 * mm, h_=10 * mm, color="#202020"), H("____________________________"),
         H(f"Firma del trabajador — {esc(p['name'])}")]
    b = [D.Signature("alta-cm", w=36 * mm, h_=10 * mm), H("____________________________"), H("Carolina Méndez — Administración")]
    t = Table([[a, b]], colWidths=[83 * mm, 83 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    st.append(t)
    return st


def build_alta_luciano(base=None):
    folder = os.path.join(base or RRHH, "Legajos", D.fname(PEOPLE["bs04"]["name"]))
    return emit(os.path.join(folder, "Alta de personal - Luciano Ferreyra mar-2026.pdf"), alta_luciano_story(),
                mode="digital", when=dt.date(2026, 3, 3), on_page=bs_letterhead, numbers=None, margins=(20, 20, 16, 20),
                title="Alta de personal", author="Carolina Méndez", creator="Google Docs",
                meta=dict(tipo="Formulario de alta de personal", proveedor="", contraparte="Luciano Ferreyra",
                          fecha="2026-03-02", inicio="2026-03-02", fin="", precio=f"{OFFERS['bs04']['gross']} ARS brutos/mes",
                          ajuste="", plazo_pago="", iva="", firmado_por="trabajador y administración", trampa=""))
