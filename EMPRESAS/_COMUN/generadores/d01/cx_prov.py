"""Supplier agreements I: freelancers (framework contracts, monthly service contracts, work orders, NDAs) and the
external accounting firm (proposal, draft, signed fee letter, amendment)."""
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal

from reportlab.platypus import Spacer, PageBreak

from .base import D, SUP, SUP_DOM, REC, PROY, CLI, PEOPLE, dd, money, MESES, CUIT
from .contratos import J, esc, grid, letras, pesos, dni, VALERIA_DNI, STAMP_BS
from .cx_base import (CX, BS_HEAD, BS_VALERIA, party, contract_story, initials_for, page_fn, emit, esign_record, ars,
                      fl, dnum, dni_from_cuit, en_dias, letterhead, q0, bs_letterhead, sig_block)

mm = D.mm
PROV = os.path.join(CX, "Proveedores")
FREE_DIR = os.path.join(PROV, "Freelancers")

# ------------------------------------------------------------------ freelancer plan (decided against the truth)
# code: (doc kind, signed date, mode, note)
FREELANCERS = {
    "S01": ("marco", dt.date(2025, 6, 30), "scan", ""),
    "S02": ("marco", dt.date(2025, 5, 2), "digital", "TRAMPA: firmado solo por Brote Sur"),
    "S03": ("marco", dt.date(2025, 2, 10), "esign", ""),
    "S04": ("marco", dt.date(2025, 11, 10), "esign", ""),
    "S05": ("mensual", dt.date(2024, 12, 20), "scan", "TRAMPA: vencido el 31/12/2025 y se sigue pagando"),
    "S06": ("marco", dt.date(2025, 4, 28), "scan", ""),
    "S07": ("marco", dt.date(2025, 6, 2), "esign", ""),
    "S08": ("marco", dt.date(2025, 3, 3), "scan", ""),
    "S09": ("mensual", dt.date(2024, 12, 18), "scan", "TRAMPA: aumento de septiembre 2025 fuera de las ventanas de revisión"),
    "S11": ("marco", dt.date(2025, 1, 13), "esign", ""),
    "S12": ("marco", dt.date(2025, 2, 3), "scan", ""),
    "S14": ("marco", dt.date(2025, 4, 14), "esign", ""),
}
NO_CONTRACT = {"S10": "TRAMPA: freelancer con 28 facturas y sin contrato firmado"}
NDAS = {"S07": (dt.date(2025, 5, 21), "scan", "X1", "P-25-06"), "S14": (dt.date(2026, 6, 3), "esign", "P9", "P-26-08")}
OT_MIN = Decimal(800000)

SPECIALTY_SCOPE = {
    "Fotografía": "producción y toma de fotografías (campañas, retratos, producto y backstage), selección, revelado digital "
                  "y entrega de archivos en alta resolución",
    "Ilustración": "creación de ilustraciones originales, personajes, íconos y piezas gráficas ilustradas, en formato vectorial "
                   "o de mapa de bits según cada encargo",
    "Motion design": "animación de piezas gráficas (motion graphics), animación de logotipos, transiciones y piezas de video "
                     "corto para redes sociales y pantallas",
    "Desarrollo web": "maquetación, desarrollo y puesta en producción de sitios web y landing pages sobre gestores de contenido, "
                      "con su documentación técnica",
    "Locución": "locución e interpretación de voz para piezas audiovisuales, spots, tutoriales y contenidos para redes, en "
                "estudio propio o en el estudio que LA AGENCIA indique",
    "Traducción EN": "traducción y adaptación (transcreación) de textos publicitarios, catálogos y contenidos entre el español y "
                     "el inglés",
    "Redacción": "redacción creativa de textos publicitarios, guiones, contenidos para redes, newsletters y piezas "
                 "institucionales",
    "Diseño UX/UI": "diseño de experiencia e interfaz de usuario (investigación, flujos, wireframes, prototipos y diseño visual "
                    "de pantallas)",
    "Fotografía de producto": "fotografía de producto en estudio y still life, con retoque básico y entrega de archivos para "
                              "uso digital e impreso",
    "Animación 3D": "modelado, texturizado, iluminación y animación 3D de productos, packaging y escenas, con su render final",
}
SUP_NAMES_FEM = {"S03", "S04", "S05", "S08"}


def fem(code):
    return code in SUP_NAMES_FEM


def prof_label(code):
    return "LA PROFESIONAL" if fem(code) else "EL PROFESIONAL"


def cvu_of(code):
    s = SUP[code]
    n = s["cuit"].replace("-", "")
    return f"0000003100{n[:10]}{int(n[-2:]) % 89 + 10:02d}"


def ot_rows():
    """Work orders: one per relevant freelance job (net >= 800,000) of a freelancer with a framework contract."""
    out = []
    for r in sorted(REC, key=lambda x: (x["fecha"], x["id"])):
        c = r["proveedor"]
        if c not in FREELANCERS or FREELANCERS[c][0] != "marco" or not r["project"]:
            continue
        if money(r["neto"]) < OT_MIN:
            continue
        p = PROY[r["project"]]
        acc = dd(p["accepted"])
        d = max(acc + dt.timedelta(days=R_days(r["id"])), FREELANCERS[c][1] + dt.timedelta(days=1))
        d = min(d, dd(r["fecha"]) - dt.timedelta(days=3))
        out.append(dict(rec=r, sup=c, project=p, date=d))
    out.sort(key=lambda x: (x["date"], x["rec"]["id"]))
    seq = defaultdict(int)
    for o in out:
        seq[o["date"].year] += 1
        o["num"] = f"OT-{o['date'].year}-{seq[o['date'].year]:03d}"
    return out


def R_days(key):
    from .base import R
    return R("otd", key).randint(2, 9)


# ------------------------------------------------------------------ framework contract (locación de obra + cesión)
def _prof_party(code, signed=True, esign=None):
    s = SUP[code]
    return party(f"Por {prof_label(code)}", s["name"], dni_=dni_from_cuit(s["cuit"]), caracter="Por derecho propio",
                 color="#202020", signed=signed, esign=esign)


def marco_story(code):
    s = SUP[code]
    kind, signed, mode, note = FREELANCERS[code]
    P = prof_label(code)
    spec = s["specialty"]
    scope = SPECIALTY_SCOPE[spec]
    the = "la Sra." if fem(code) else "el Sr."
    intro = (f"En la Ciudad Autónoma de Buenos Aires, {en_dias(signed)}, entre {BS_HEAD}, representada en este acto por su "
             f"socia gerente, Valeria Ponce, DNI {VALERIA_DNI} (en adelante, \"LA AGENCIA\"), por una parte; y por la otra, "
             f"{the} <b>{esc(s['name'].upper())}</b>, DNI {dni_from_cuit(s['cuit'])}, CUIT {s['cuit']}, inscripto/a en el "
             f"Régimen Simplificado para Pequeños Contribuyentes (Monotributo), con domicilio en {esc(SUP_DOM[code])}, por "
             f"derecho propio (en adelante, \"{P}\"; y junto con LA AGENCIA, \"LAS PARTES\"), se celebra el presente contrato "
             "marco (el \"Contrato\"), sujeto a las siguientes cláusulas:")
    cons = [f"Que LA AGENCIA presta servicios de comunicación, branding y producción de contenidos a terceros y requiere, en "
            f"forma no permanente y según la demanda de sus proyectos, servicios profesionales de {esc(spec.lower())};",
            f"Que {P} es un/a profesional independiente que ofrece dichos servicios al público en general, con su propia "
            "organización, equipamiento y clientela, y desea prestarlos a LA AGENCIA en los términos del presente;",
            "Que LAS PARTES desean establecer un marco único que regule cada encargo que LA AGENCIA formule en el futuro, sin "
            "que ello implique obligación alguna de encargar o de aceptar un volumen mínimo de trabajo;"]
    C = [
        ("Objeto", [
            f"El presente Contrato establece las condiciones generales que regirán los encargos de {esc(scope)} (los "
            f"\"Trabajos\") que LA AGENCIA formule a {P} y que éste/a acepte, en el marco de los proyectos que LA AGENCIA "
            "desarrolle para sus clientes (los \"Clientes Finales\").",
            "El Contrato no genera para LA AGENCIA obligación de encargar Trabajos ni para " + P + " obligación de aceptarlos. "
            "Ninguna de LAS PARTES tiene exclusividad respecto de la otra."]),
        ("Órdenes de Trabajo", [
            "Cada encargo se formalizará mediante una Orden de Trabajo (\"OT\") emitida por LA AGENCIA, conforme el modelo del "
            "Anexo I, que indicará como mínimo: (a) el proyecto y el Cliente Final; (b) la descripción de los Trabajos y de "
            "los entregables; (c) las fechas de entrega; (d) el honorario cerrado; y (e) cualquier condición particular.",
            f"La OT se considerará aceptada con la firma de {P} o con su conformidad por correo electrónico. Los encargos "
            "menores a $ 800.000 podrán formalizarse directamente por correo electrónico, sin necesidad de OT.",
            "En caso de discrepancia entre una OT y el presente Contrato, prevalecerá la OT únicamente respecto del encargo al "
            "que se refiere."]),
        ("Autonomía e inexistencia de relación laboral", [
            f"{P} prestará los Trabajos en forma independiente, con plena autonomía técnica, organizativa y económica, "
            "utilizando sus propios equipos, software y lugar de trabajo, y organizando libremente sus horarios, sin otra "
            "sujeción que la de cumplir con las especificaciones y los plazos de cada OT.",
            "LAS PARTES dejan expresamente establecido que entre ellas no existe ni existirá relación de dependencia, "
            "sociedad, agencia ni mandato alguno. La relación es de naturaleza civil y comercial, regida por los artículos "
            "1251 y siguientes del Código Civil y Comercial de la Nación, y no le es aplicable la Ley de Contrato de Trabajo "
            "N° 20.744.",
            f"{P} declara contar con otros clientes, ofrecer sus servicios al público en general y asumir el riesgo económico "
            "de su actividad. Será exclusivamente responsable del pago de sus obligaciones impositivas y previsionales, "
            "incluido el Monotributo, y del cumplimiento de las obligaciones respecto de sus eventuales colaboradores, "
            "manteniendo indemne a LA AGENCIA frente a cualquier reclamo en tal sentido.",
            f"{P} se obliga a mantener vigente su inscripción en el Monotributo y a entregar a LA AGENCIA, a su "
            "requerimiento, la constancia de inscripción y los comprobantes de pago de los últimos tres (3) meses."]),
        ("Obligaciones de " + P, [
            "Sin perjuicio de lo previsto en cada OT, " + P + " se obliga a: (a) realizar los Trabajos con la calidad y el "
            "profesionalismo propios de su especialidad, conforme el brief, el manual de marca y las indicaciones de LA "
            "AGENCIA; (b) cumplir los plazos de entrega e informar de inmediato cualquier circunstancia que pudiera "
            "afectarlos; (c) participar de las reuniones de trabajo que razonablemente se le requieran; y (d) no contactar ni "
            "negociar directamente con el Cliente Final sin autorización expresa de LA AGENCIA."]),
        ("Honorarios", [
            "Por cada OT, LA AGENCIA abonará a " + P + " el honorario cerrado allí indicado, que incluye la totalidad de los "
            "Trabajos, la cesión de derechos prevista en la cláusula Octava y los gastos propios de " + P + " (equipos, "
            "software, traslados dentro del AMBA y comunicaciones), salvo que la OT disponga otra cosa.",
            "Los honorarios no estarán sujetos a ajuste ni actualización, salvo pacto expreso en la OT. Los trabajos "
            "adicionales a los previstos en una OT deberán ser previamente aprobados por escrito por LA AGENCIA; caso "
            "contrario, no serán exigibles."]),
        ("Facturación y pago", [
            f"Una vez aprobada la entrega final de cada OT, {P} emitirá una Factura \"C\" electrónica a nombre de Brote Sur "
            f"Comunicación S.R.L., CUIT {CUIT}, consignando el número de OT y el proyecto, y la enviará a "
            "administracion@brotesur.com.ar.",
            "LA AGENCIA abonará cada factura dentro de los quince (15) días corridos de recibida, mediante transferencia a la "
            f"cuenta informada por {P} en su formulario de alta de proveedor. LA AGENCIA realiza sus pagos a proveedores los "
            "días viernes.",
            "LA AGENCIA no practicará retenciones mientras " + P + " revista la condición de monotributista y no supere los "
            "parámetros de su categoría. Si " + P + " fuera excluido/a del régimen, deberá informarlo de inmediato."]),
        ("Entregas y aprobación", [
            "LA AGENCIA revisará cada entrega dentro de los cinco (5) días hábiles de recibida y podrá solicitar hasta dos (2) "
            "rondas de cambios por entregable, sin costo adicional. Los cambios que respondan a modificaciones del brief "
            "solicitadas por el Cliente Final se cotizarán por separado.",
            "Las entregas se realizarán en los formatos indicados en la OT, incluyendo los archivos abiertos o editables "
            "cuando así se indique."]),
        ("Cesión de derechos de propiedad intelectual", [
            f"{P} cede y transfiere a LA AGENCIA, en forma total, exclusiva, irrevocable y sin limitación temporal ni "
            "territorial, la totalidad de los derechos patrimoniales de autor sobre las obras, fotografías, ilustraciones, "
            "textos, animaciones, grabaciones y demás creaciones que produzca en cumplimiento de cada OT (las \"Obras\"), "
            "incluyendo los derechos de reproducción, distribución, comunicación pública, puesta a disposición, "
            "transformación, adaptación y traducción, en cualquier medio o formato, conocido o por conocerse, en los términos "
            "de la Ley 11.723 de Propiedad Intelectual.",
            "La cesión se perfecciona con el pago del honorario de la OT respectiva, que incluye la contraprestación por la "
            "cesión. LA AGENCIA podrá a su vez ceder los derechos al Cliente Final sin necesidad de autorización adicional.",
            f"{P} conserva los derechos morales sobre las Obras. LAS PARTES acuerdan que la mención del nombre de {P} no "
            "será obligatoria en las piezas publicitarias, por ser ello contrario a los usos del sector.",
            f"{P} garantiza que las Obras son originales, que no infringen derechos de terceros y que, cuando incluyan la "
            "imagen o la voz de personas, cuenta con las autorizaciones escritas exigidas por el artículo 53 del Código Civil "
            "y Comercial de la Nación, que entregará a LA AGENCIA junto con la entrega final."]),
        ("Portfolio", [
            f"{P} podrá exhibir las Obras en su portfolio personal una vez que hayan sido publicadas por el Cliente Final y "
            "con la previa conformidad escrita de LA AGENCIA, sin revelar información confidencial."]),
        ("Confidencialidad", [
            f"{P} mantendrá en estricta reserva toda la información de LA AGENCIA y de los Clientes Finales a la que acceda "
            "con motivo del presente (briefs, lanzamientos, precios, datos de ventas, materiales no publicados y "
            "credenciales), no la utilizará para otro fin que la ejecución de los Trabajos y no la divulgará a terceros.",
            "Esta obligación subsistirá durante la vigencia del Contrato y por cinco (5) años posteriores a su extinción. Su "
            "incumplimiento facultará a LA AGENCIA a resolver el Contrato y a reclamar los daños y perjuicios."]),
        ("Datos personales", [
            f"Si en el marco de los Trabajos {P} accediera a datos personales, los tratará únicamente según las instrucciones "
            "de LA AGENCIA y conforme la Ley 25.326, y los destruirá al finalizar cada encargo."]),
        ("No captación de clientes", [
            f"Durante la vigencia del Contrato y por doce (12) meses posteriores, {P} no prestará en forma directa, a los "
            "Clientes Finales que haya conocido a través de LA AGENCIA, servicios iguales o similares a los encargados, sin "
            "la conformidad escrita de LA AGENCIA."]),
        ("Responsabilidad", [
            f"{P} será responsable por los daños que cause a LA AGENCIA o a terceros por dolo o culpa en la ejecución de "
            "los Trabajos, y mantendrá indemne a LA AGENCIA frente a reclamos por infracción de derechos de terceros sobre las "
            "Obras."]),
        ("Plazo y rescisión", [
            "El Contrato tendrá una vigencia de dos (2) años contados desde su firma, y podrá prorrogarse por acuerdo escrito "
            "de LAS PARTES.",
            "Cualquiera de LAS PARTES podrá rescindirlo sin causa con un preaviso de quince (15) días por correo electrónico, "
            "sin derecho a indemnización. Las OT en curso a la fecha de rescisión se completarán y abonarán conforme sus "
            "términos, salvo acuerdo en contrario."]),
        ("Cesión del Contrato", [
            f"{P} no podrá ceder el Contrato ni subcontratar los Trabajos sin autorización escrita de LA AGENCIA."]),
        ("Notificaciones", [
            f"LAS PARTES aceptan como válidas las comunicaciones cursadas a los correos electrónicos {esc(s['email'])} "
            f"({P}) y administracion@brotesur.com.ar (LA AGENCIA), y constituyen domicilio en los indicados en el "
            "encabezamiento."]),
        ("Ley aplicable y jurisdicción", [
            "El Contrato se rige por las leyes de la República Argentina. LAS PARTES se someten a los Tribunales Nacionales "
            "Ordinarios de la Ciudad Autónoma de Buenos Aires."]),
    ]
    anexo = [J("Modelo de Orden de Trabajo (contenido mínimo):"),
             grid([["Campo", "Contenido"], ["N° de OT", "OT-AAAA-NNN"], ["Proyecto y Cliente Final", "—"],
                   ["Descripción de los Trabajos", "—"], ["Entregables y formatos", "—"], ["Fechas de entrega", "—"],
                   ["Honorario cerrado", "$ — (no incluye IVA por tratarse de un monotributista)"],
                   ["Condiciones particulares", "—"], ["Firmas", "LA AGENCIA / " + P]], [55 * mm, 111 * mm]),
             Spacer(1, 4 * mm),
             J(f"<b>Datos para el pago declarados por {P}:</b> CVU {cvu_of(code)} — titular {esc(s['name'])} — CUIT {s['cuit']}.")]
    signed_prof = code != "S02"
    esign = None
    bs = dict(BS_VALERIA)
    if mode == "esign":
        bs = dict(bs, esign=f"Valeria Ponce · {dnum(signed)} 10:{12 + int(code[1:]) % 40:02d} h")
        esign = f"{s['name']} · {dnum(signed)} 1{4 + int(code[1:]) % 4}:{int(code[1:]) * 7 % 60:02d} h"
    parties = [bs, _prof_party(code, signed=signed_prof, esign=esign)]
    st = contract_story(
        title=f"CONTRATO MARCO DE LOCACIÓN DE OBRA Y SERVICIOS PROFESIONALES<br/>CON CESIÓN DE DERECHOS",
        subtitle=f"{esc(spec)} — {esc(s['name'])}", intro=intro, considerandos=cons,
        preamble_end="POR ELLO, LAS PARTES acuerdan:", clauses=C,
        closing="En prueba de conformidad, se firman dos (2) ejemplares de un mismo tenor y a un solo efecto, en el lugar y "
                "la fecha indicados en el encabezamiento.",
        parties=parties, seed=f"marco-{code}", anexos=[("ANEXO I<br/>MODELO DE ORDEN DE TRABAJO Y DATOS DE PAGO", anexo)])
    if mode == "esign":
        st += esign_record(f"Contrato marco — {s['name']}", [
            ("Valeria Ponce", "valeria@brotesur.com.ar", f"Firmó {dnum(signed)} 10:{12 + int(code[1:]) % 40:02d} h", "198.51.100.23"),
            (s["name"], s["email"], f"Firmó {dnum(signed)} 1{4 + int(code[1:]) % 4}:{int(code[1:]) * 7 % 60:02d} h",
             f"203.0.113.{40 + int(code[1:])}")], f"{dnum(signed)}", f"marco-{code}")
    return st, parties


MARCO_FILES = {
    "S01": "Contrato marco - Matias Ferran (foto) - firmado.pdf",
    "S02": "Tomás Ponce - contrato marco ilustración FIRMADO.pdf",
    "S03": "Contrato marco Victoria Cabrera motion - FirmaClara.pdf",
    "S04": "Contrato marco - Victoria Gonzalez dev web (firmado).pdf",
    "S06": "Contrato locución Emiliano Toledo + cesión de voz firmado.pdf",
    "S07": "Contrato marco Pablo Ledesma traducciones - firmado.pdf",
    "S08": "Belén Álvarez - contrato marco redacción 2025 firmado.pdf",
    "S11": "Contrato marco UX - Emiliano Fernandez (firmado).pdf",
    "S12": "Contrato marco Gaston Medina foto producto escaneado.pdf",
    "S14": "Contrato marco Marcos Cabrera 3D - firmado.pdf",
}


def sup_folder(code):
    return os.path.join(FREE_DIR, D.fname(SUP[code]["name"]))


def build_marco(code, base=None):
    s = SUP[code]
    kind, signed, mode, note = FREELANCERS[code]
    st, parties = marco_story(code)
    path = os.path.join(base or sup_folder(code), MARCO_FILES[code])
    on = page_fn(f"Contrato marco — {s['name']}", "Brote Sur Comunicación S.R.L.",
                 initials=initials_for(parties, f"marco-{code}") if mode == "scan" else ())
    return emit(path, st, mode=mode, when=signed + dt.timedelta(days=2), on_page=on,
                title="" if mode == "scan" else f"Contrato marco {s['name']}", author="Brote Sur Comunicación",
                meta=dict(tipo="Contrato marco freelancer", proveedor=code, contraparte=s["name"], fecha=signed.isoformat(),
                          inicio=signed.isoformat(), fin=(signed.replace(year=signed.year + 2)).isoformat(),
                          precio="según cada OT", ajuste="sin ajuste (precio cerrado por OT)",
                          plazo_pago="15 días de recibida la factura (viernes)", iva="Monotributo - Factura C",
                          firmado_por="solo Brote Sur" if code == "S02" else "ambas partes", trampa=note))


# ------------------------------------------------------------------ monthly service contracts (S05, S09)
MONTHLY = {
    "S09": dict(start=dt.date(2025, 1, 1), end=None, fee=Decimal(1652000), file="Contrato CM apoyo - Diego Rodriguez 2025 firmado.pdf",
                scope=["moderación y respuesta de comentarios y mensajes directos de las cuentas de clientes que LA AGENCIA le "
                       "asigne, los días hábiles de 18 a 22 h y los sábados, domingos y feriados de 10 a 20 h",
                       "programación de publicaciones aprobadas fuera del horario de la oficina",
                       "registro diario de incidencias y derivación de consultas comerciales y reclamos al equipo de cuentas",
                       "aviso inmediato al community manager de LA AGENCIA ante comentarios críticos o situaciones de crisis"],
                review="El honorario mensual se revisará exclusivamente en los meses de enero, abril, julio y octubre de cada "
                       "año, considerando la variación del IPC del trimestre anterior y la cantidad de cuentas asignadas. Las "
                       "variaciones en la cantidad de cuentas que se produzcan entre dos revisiones se considerarán en la "
                       "revisión siguiente. El nuevo honorario se acordará por correo electrónico antes de la emisión de la "
                       "factura del mes de revisión.",
                plazo="El presente Contrato entrará en vigencia el 1 de enero de 2025 y se celebra por tiempo indeterminado. "
                      "Cualquiera de LAS PARTES podrá rescindirlo sin causa con un preaviso de treinta (30) días."),
    "S05": dict(start=dt.date(2025, 1, 1), end=dt.date(2025, 12, 31), fee=Decimal(964000),
                file="Paula Medina - contrato retoque mensual 2025.pdf",
                scope=["retoque, limpieza, corrección de color y recorte de las fotografías de producto y de campaña que "
                       "LA AGENCIA le envíe para las piezas mensuales de sus clientes",
                       "adaptación de las imágenes a los formatos de cada red social y a las especificaciones de impresión",
                       "entrega de los archivos dentro de las cuarenta y ocho (48) horas hábiles de recibido cada lote"],
                review="El honorario mensual se ajustará por acuerdo de LAS PARTES cuando varíe en forma significativa el "
                       "volumen de piezas o la cantidad de clientes asignados y, en todo caso, en los meses de enero, abril, "
                       "julio y octubre, según la variación del IPC. Los ajustes se acordarán por correo electrónico.",
                plazo="El presente Contrato tendrá vigencia desde el 1 de enero de 2025 hasta el 31 de diciembre de 2025. No se "
                      "renovará en forma automática: la continuidad de la relación con posterioridad a su vencimiento "
                      "requerirá la firma de un nuevo contrato. Cualquiera de LAS PARTES podrá rescindirlo anticipadamente sin "
                      "causa con un preaviso de treinta (30) días."),
}


def mensual_story(code):
    s = SUP[code]
    m = MONTHLY[code]
    kind, signed, mode, note = FREELANCERS[code]
    P = prof_label(code)
    the = "la Sra." if fem(code) else "el Sr."
    intro = (f"En la Ciudad Autónoma de Buenos Aires, {en_dias(signed)}, entre {BS_HEAD}, representada por su socia gerente, "
             f"Valeria Ponce, DNI {VALERIA_DNI} (\"LA AGENCIA\"), y {the} <b>{esc(s['name'].upper())}</b>, DNI "
             f"{dni_from_cuit(s['cuit'])}, CUIT {s['cuit']}, monotributista, con domicilio en {esc(SUP_DOM[code])} (\"{P}\"), "
             "se celebra el presente contrato de locación de servicios, que se regirá por las cláusulas siguientes:")
    scope = [f"({chr(97 + i)}) {esc(x)};" for i, x in enumerate(m["scope"])]
    C = [
        ("Objeto", [f"LA AGENCIA encomienda a {P}, y éste/a acepta, la prestación en forma independiente de servicios "
                    f"profesionales de {esc(s['specialty'].lower())} como soporte mensual de los equipos de LA AGENCIA, "
                    "con el siguiente alcance:"] + [("li", x) for x in scope] +
                   ["LA AGENCIA comunicará por correo electrónico las cuentas o clientes asignados y sus modificaciones."]),
        ("Modalidad de prestación", [
            f"{P} prestará los servicios en forma remota, con sus propios equipos y conexión, organizando libremente su "
            "trabajo dentro de las franjas y los plazos indicados. No está sujeto/a a horario de oficina ni a control "
            "disciplinario, y podrá prestar servicios a otros clientes, siempre que no sean competidores directos de los "
            "clientes asignados.",
            "LAS PARTES dejan constancia de que la relación es de naturaleza civil y no laboral. " + P + " asume el pago de sus "
            "obligaciones impositivas y previsionales, y declara que el presente no constituye su única fuente de ingresos."]),
        ("Honorario mensual", [
            f"LA AGENCIA abonará a {P} un honorario mensual de {pesos(m['fee'])}, que se devengará por mes calendario "
            f"vencido a partir de {MESES[m['start'].month - 1]} de {m['start'].year}. Por tratarse de un monotributista, el "
            "honorario no incluye IVA.",
            m["review"],
            "El honorario incluye todos los gastos de " + P + ". No se reconocerán horas extraordinarias ni trabajos "
            "adicionales que no hayan sido previamente aprobados por escrito."]),
        ("Facturación y pago", [
            f"{P} emitirá una Factura \"C\" electrónica por cada mes, el último día hábil del mes, y la enviará a "
            "administracion@brotesur.com.ar. LA AGENCIA la abonará dentro de los quince (15) días corridos de recibida, por "
            f"transferencia al CVU {cvu_of(code)}, los días viernes."]),
        ("Confidencialidad y accesos", [
            f"{P} accederá a las cuentas de los clientes únicamente con los usuarios y permisos que LA AGENCIA le otorgue, "
            "utilizará autenticación en dos pasos y no compartirá credenciales. Mantendrá en reserva toda la información "
            "de LA AGENCIA y de sus clientes durante la vigencia del Contrato y por cinco (5) años posteriores.",
            "Al finalizar el Contrato, " + P + " devolverá o eliminará la información y LA AGENCIA removerá sus accesos."]),
        ("Propiedad intelectual", [
            f"Los textos, respuestas, piezas y archivos que {P} produzca en ejecución del Contrato pertenecen a LA AGENCIA "
            "y/o a sus clientes, a quienes se ceden la totalidad de los derechos patrimoniales en los términos de la Ley "
            "11.723, cesión que se considera retribuida con el honorario mensual."]),
        ("Datos personales", [
            f"{P} tratará los datos personales de usuarios a los que acceda conforme la Ley 25.326 y las instrucciones de LA "
            "AGENCIA, sin conservarlos ni utilizarlos para fines propios."]),
        ("No captación", [
            f"Durante la vigencia y por doce (12) meses posteriores, {P} no ofrecerá sus servicios en forma directa a los "
            "clientes de LA AGENCIA que haya atendido en virtud del presente."]),
        ("Plazo", [m["plazo"]]),
        ("Rescisión por incumplimiento", [
            "Cualquiera de LAS PARTES podrá resolver el Contrato en forma inmediata ante el incumplimiento grave de la otra, "
            "en particular la violación de la confidencialidad o el uso indebido de las cuentas de los clientes."]),
        ("Notificaciones y jurisdicción", [
            f"Son válidas las comunicaciones a {esc(s['email'])} y a administracion@brotesur.com.ar. Para cualquier "
            "controversia LAS PARTES se someten a los Tribunales Nacionales Ordinarios de la Ciudad Autónoma de Buenos Aires."]),
    ]
    parties = [BS_VALERIA, _prof_party(code)]
    st = contract_story(title="CONTRATO DE LOCACIÓN DE SERVICIOS PROFESIONALES<br/>(SOPORTE MENSUAL)",
                        subtitle=f"{esc(s['specialty'])} — {esc(s['name'])}", intro=intro, clauses=C,
                        closing="Se firman dos (2) ejemplares de un mismo tenor y a un solo efecto, en el lugar y la fecha "
                                "indicados en el encabezamiento.", parties=parties, seed=f"mens-{code}")
    return st, parties


def build_mensual(code, base=None):
    s = SUP[code]
    m = MONTHLY[code]
    kind, signed, mode, note = FREELANCERS[code]
    st, parties = mensual_story(code)
    path = os.path.join(base or sup_folder(code), m["file"])
    on = page_fn(f"Locación de servicios — {s['name']}", "Brote Sur Comunicación S.R.L.",
                 initials=initials_for(parties, f"mens-{code}"))
    return emit(path, st, mode="scan", when=signed + dt.timedelta(days=3), on_page=on,
                meta=dict(tipo="Contrato de locación de servicios mensual (freelancer)", proveedor=code, contraparte=s["name"],
                          fecha=signed.isoformat(), inicio=m["start"].isoformat(), fin=m["end"].isoformat() if m["end"] else "",
                          precio=f"{m['fee']} ARS/mes (enero 2025)", ajuste="revisión ene/abr/jul/oct" if code == "S09"
                          else "por volumen y trimestral IPC", plazo_pago="15 días de recibida la factura (viernes)",
                          iva="Monotributo - Factura C", firmado_por="ambas partes", trampa=note))


# ------------------------------------------------------------------ work orders
def ot_story(o):
    r, code, p = o["rec"], o["sup"], o["project"]
    s = SUP[code]
    cl = CLI[p["client"]]
    net = money(r["neto"])
    owner = PEOPLE[p["owner"]]
    deliv = dd(r["fecha"]) - dt.timedelta(days=2)
    spec = s["specialty"]
    items = {
        "Fotografía": [("Jornada de toma fotográfica (hasta 10 h) con equipo propio", "1"), ("Selección y revelado digital", "40 fotos"),
                       ("Entrega en alta resolución (TIFF/JPG) y versión web", "1 set")],
        "Ilustración": [("Bocetos de exploración", "2 rutas"), ("Ilustraciones finales", "6"), ("Archivos vectoriales editables", "1 set")],
        "Motion design": [("Animación de piezas para redes (hasta 15 s)", "6"), ("Animación de logotipo / cierre", "1"),
                          ("Exportaciones por formato (1:1, 4:5, 9:16)", "3 por pieza")],
        "Desarrollo web": [("Maquetación responsive de páginas", "6"), ("Configuración del gestor de contenidos", "1"),
                           ("Puesta en producción y documentación", "1")],
        "Locución": [("Grabación en estudio (hasta 2 h)", "1"), ("Edición y limpieza de tomas", "1"),
                     ("Cesión de derechos de voz para medios digitales por 24 meses", "1")],
        "Traducción EN": [("Traducción y transcreación ES-EN", "≈ 9.000 palabras"), ("Revisión de pruebas en diseño", "2 rondas")],
        "Redacción": [("Concepto y línea de textos", "1"), ("Textos para piezas de campaña", "24"), ("Guiones de video corto", "4")],
        "Diseño UX/UI": [("Wireframes de flujos principales", "8 pantallas"), ("Diseño visual de pantallas", "12"),
                         ("Prototipo navegable", "1")],
        "Fotografía de producto": [("Fotografía still life en estudio", "hasta 30 SKU"), ("Retoque y recorte", "60 imágenes"),
                                   ("Entrega por formato", "1 set")],
        "Animación 3D": [("Modelado y texturizado de producto", "3 modelos"), ("Animación y render", "2 clips de 10 s"),
                         ("Stills renderizados", "8")],
    }[spec]
    st = [J("ORDEN DE TRABAJO", "tit"), J(f"N° {o['num']} — Contrato marco de fecha {dnum(FREELANCERS[code][1])}", "sub")]
    st.append(grid([["Campo", "Detalle"],
                    ["Fecha de emisión", dnum(o["date"])],
                    ["Proveedor", f"{esc(s['name'])} — CUIT {s['cuit']} — Monotributo"],
                    ["Proyecto", f"{esc(p['name'])} ({p['id']})"],
                    ["Cliente final", esc(cl["trade_name"])],
                    ["Responsable en Brote Sur", f"{esc(owner['name'])} — {owner['email']}"],
                    ["Especialidad", esc(spec)],
                    ["Entrega final", dnum(deliv)]], [48 * mm, 118 * mm], bold_first_col=True))
    st.append(Spacer(1, 4 * mm))
    st.append(J("<b>Descripción y entregables</b>"))
    st.append(grid([["Entregable", "Cantidad"]] + [[esc(a), esc(b)] for a, b in items], [128 * mm, 38 * mm]))
    st.append(Spacer(1, 4 * mm))
    st.append(grid([["Honorario cerrado", f"<b>{ars(net)}</b> ({esc(letras(int(net)))} pesos)"],
                    ["IVA", "No corresponde (Factura C — monotributo)"],
                    ["Forma de pago", "100% contra entrega final aprobada, dentro de los 15 días de recibida la factura"],
                    ["Facturar a", f"Brote Sur Comunicación S.R.L. — CUIT {CUIT} — indicar N° de OT"],
                    ["Cesión de derechos", "Conforme cláusula Octava del contrato marco (incluida en el honorario)"]],
                   [48 * mm, 118 * mm], header=False, bold_first_col=True))
    st.append(Spacer(1, 3 * mm))
    st.append(J("Condiciones particulares: hasta dos (2) rondas de cambios por entregable. El material del cliente es "
                "confidencial y no podrá publicarse antes del lanzamiento. Toda modificación del alcance deberá acordarse por "
                "escrito antes de su ejecución."))
    signer = PEOPLE["bs13"] if spec in ("Fotografía", "Fotografía de producto", "Locución", "Animación 3D", "Motion design") \
        else PEOPLE["bs08"] if spec in ("Ilustración", "Diseño UX/UI", "Desarrollo web") else PEOPLE["bs05"]
    parties = [party("Por Brote Sur Comunicación S.R.L.", signer["name"], caracter=signer["title"]),
               party("Conformidad del proveedor", s["name"], dni_=dni_from_cuit(s["cuit"]), color="#202020")]
    st.append(sig_block(parties, f"ot-{o['num']}"))
    return st


def build_ot(o, base=None):
    s = SUP[o["sup"]]
    path = os.path.join(base or sup_folder(o["sup"]), D.fname(f"{o['num']} {s['name']} - {o['project']['name']}") + ".pdf")
    return emit(path, ot_story(o), mode="digital", when=o["date"], on_page=bs_letterhead, numbers=None,
                margins=(20, 20, 18, 20), title=f"Orden de trabajo {o['num']}", author="Brote Sur Comunicación",
                creator="Google Docs",
                meta=dict(tipo="Orden de trabajo", proveedor=o["sup"], contraparte=s["name"], fecha=o["date"].isoformat(),
                          inicio=o["date"].isoformat(), fin="", precio=f"{o['rec']['neto']} ARS",
                          ajuste="no", plazo_pago="15 días de recibida la factura", iva="Factura C",
                          firmado_por="ambas partes", trampa="", referencia=f"{o['rec']['id']} · {o['project']['id']}"))


# ------------------------------------------------------------------ stand-alone NDAs with freelancers
def nda_free_story(code):
    s = SUP[code]
    d, mode, cl_code, pid = NDAS[code]
    P = prof_label(code)
    cl = CLI[cl_code]
    p = PROY[pid] if pid in PROY else None
    proj = p["name"] if p else pid
    intro = (f"En la Ciudad Autónoma de Buenos Aires, {en_dias(d)}, entre {BS_HEAD}, representada por Julieta Sosa, DNI "
             f"{dni('Julieta Sosa')}, en su carácter de apoderada conforme poder especial otorgado por escritura N° 45 de "
             f"fecha 3 de febrero de 2023 (\"LA AGENCIA\"), y {esc(s['name'])}, DNI {dni_from_cuit(s['cuit'])}, CUIT "
             f"{s['cuit']}, con domicilio en {esc(SUP_DOM[code])} (\"{P}\"), se celebra el presente acuerdo de "
             "confidencialidad:")
    C = [
        ("Objeto", [f"{P} participará en el proyecto \"{esc(proj)}\" que LA AGENCIA desarrolla para un cliente (el "
                    "\"Cliente\"), cuya identidad, productos, planes de lanzamiento y materiales constituyen información "
                    "estrictamente confidencial (la \"Información Confidencial\")."]),
        ("Obligaciones", [f"{P} se obliga a: (a) utilizar la Información Confidencial únicamente para ejecutar los "
                          "trabajos encargados; (b) no divulgarla a terceros, incluidos otros clientes; (c) no publicar ni "
                          "exhibir los materiales del proyecto en redes, portfolio ni concursos hasta que el Cliente los "
                          "haga públicos y LA AGENCIA lo autorice por escrito; (d) almacenar los archivos en dispositivos "
                          "protegidos con contraseña; y (e) eliminar la información al finalizar el trabajo."]),
        ("Excepciones", ["No será confidencial la información que sea de dominio público sin culpa de " + P + ", o que deba "
                         "revelarse por orden judicial, en cuyo caso " + P + " lo comunicará de inmediato a LA AGENCIA."]),
        ("Vigencia", ["Las obligaciones de este acuerdo rigen desde su firma y por tres (3) años, o hasta que la información "
                      "se vuelva pública, lo que ocurra primero."]),
        ("Incumplimiento", [f"El incumplimiento facultará a LA AGENCIA a reclamar a {P} los daños y perjuicios que el "
                            "incumplimiento le ocasione, incluidos los que le reclame el Cliente."]),
        ("Jurisdicción", ["Para cualquier controversia, LAS PARTES se someten a los Tribunales Nacionales Ordinarios de la "
                          "Ciudad Autónoma de Buenos Aires."]),
    ]
    jul = party("Por LA AGENCIA", "Julieta Sosa", dni_=dni("Julieta Sosa"), caracter="Apoderada",
                company="BROTE SUR COMUNICACIÓN S.R.L.")
    esign = None
    if mode == "esign":
        jul = dict(jul, esign=f"Julieta Sosa · {dnum(d)} 09:41 h")
        esign = f"{s['name']} · {dnum(d)} 12:07 h"
    parties = [jul, _prof_party(code, esign=esign)]
    st = contract_story(title="ACUERDO DE CONFIDENCIALIDAD", subtitle=f"Proyecto confidencial — {esc(s['name'])}",
                        intro=intro, clauses=C, closing="Se firman dos ejemplares de un mismo tenor.", parties=parties,
                        seed=f"nda-{code}")
    if mode == "esign":
        st += esign_record(f"Acuerdo de confidencialidad — {s['name']}", [
            ("Julieta Sosa", "julieta@brotesur.com.ar", f"Firmó {dnum(d)} 09:41 h", "198.51.100.23"),
            (s["name"], s["email"], f"Firmó {dnum(d)} 12:07 h", "203.0.113.77")], dnum(d), f"nda-{code}")
    return st, parties


NDA_FILES = {"S07": "NDA Pablo Ledesma - Northfield (firmado).pdf", "S14": "Acuerdo confidencialidad M. Cabrera - proyecto app.pdf"}


def build_nda_free(code, base=None):
    s = SUP[code]
    d, mode, cl_code, pid = NDAS[code]
    st, parties = nda_free_story(code)
    path = os.path.join(base or sup_folder(code), NDA_FILES[code])
    on = page_fn(f"Acuerdo de confidencialidad — {s['name']}", "Brote Sur Comunicación S.R.L.",
                 initials=initials_for(parties, f"nda-{code}") if mode == "scan" else ())
    return emit(path, st, mode=mode, when=d + dt.timedelta(days=1), on_page=on,
                meta=dict(tipo="Acuerdo de confidencialidad (freelancer)", proveedor=code, contraparte=s["name"],
                          fecha=d.isoformat(), inicio=d.isoformat(), fin=d.replace(year=d.year + 3).isoformat(), precio="",
                          ajuste="", plazo_pago="", iva="", firmado_por="ambas partes", trampa="", referencia=pid))


# ------------------------------------------------------------------ accounting firm (S22)
EST = SUP["S22"]
EST_LH = letterhead("SARMIENTO & GALVÁN", "Estudio Contable · Contadores Públicos · Av. Callao 1046, 5° · C1023 CABA · "
                    "Tel. (011) 4815-2290 · estudio@estudiocontable.com.ar", color="#1D3B5C")
EST_PARTNERS = ("Cdor. Martín E. Sarmiento", "Cdra. Lucía Galván")
EST_DIR = os.path.join(PROV, "Estudio contable Sarmiento & Galvan")
EST_FEE = Decimal(950000)
EST_FEE_DRAFT = Decimal(900000)
EST_FEE_2026 = Decimal(1248000)


def _est_scope(draft=False):
    emp = "doce (12)" if draft else "quince (15)"
    return [
        "<b>Área impositiva:</b> liquidación y presentación mensual de las declaraciones juradas de IVA y de Ingresos Brutos "
        "(contribuyente local de la Ciudad Autónoma de Buenos Aires); control de retenciones y percepciones sufridas; "
        "liquidación de anticipos y declaración jurada anual del Impuesto a las Ganancias de la sociedad; regímenes de "
        "información; atención de requerimientos de ARCA y de AGIP.",
        f"<b>Área laboral:</b> liquidación mensual de sueldos y jornales de hasta {emp} empleados bajo el CCT 130/75 y de "
        "pasantes (Ley 26.427); confección de recibos, libro de sueldos digital, declaración jurada F.931 y liquidación de "
        "cargas sociales y sindicales; altas y bajas de personal.",
        "<b>Área contable y societaria:</b> revisión mensual de la contabilidad que la sociedad registra en su sistema de "
        "gestión; preparación de los estados contables anuales y su informe de auditoría; actas de aprobación; "
        "presentaciones ante la Inspección General de Justicia; certificaciones contables que se requieran.",
        "<b>Asesoramiento:</b> hasta cuatro (4) horas mensuales de consultas impositivas, laborales y societarias, y una "
        "reunión trimestral de revisión con la gerencia.",
    ]


def est_propuesta_story():
    st = [Spacer(1, 6 * mm), J("Buenos Aires, 20 de noviembre de 2024"),
          J("Señores<br/>BROTE SUR COMUNICACIÓN S.R.L.<br/>At. Valeria Ponce y Carolina Méndez<br/>Presente"),
          J("<b>Ref.: Propuesta de servicios profesionales para el año 2025</b>"),
          J("De nuestra consideración:"),
          J("Atento a la reunión mantenida el pasado 12 de noviembre, y en función del crecimiento de la sociedad durante 2024 "
            "(incorporación de personal, nuevos clientes del exterior y mayor volumen de comprobantes), tenemos el agrado de "
            "presentarles nuestra propuesta de servicios profesionales para el ejercicio 2025, que reemplazará la carta de "
            "honorarios vigente."),
          J("<b>1. Alcance de los servicios</b>")]
    for x in _est_scope():
        st.append(J("• " + x, "li"))
    st += [J("<b>2. Servicios no incluidos</b>"),
           J("No se encuentran incluidos: la registración contable de comprobantes (que realiza la sociedad en su sistema), "
             "las inspecciones y fiscalizaciones de los organismos de control, los recursos y litigios, las certificaciones de "
             "ingresos de los socios, las declaraciones juradas personales de los socios (que podrán cotizarse por separado) y "
             "cualquier otra tarea no enumerada en el punto 1."),
           J("<b>3. Equipo asignado</b>"),
           grid([["Rol", "Profesional"], ["Socio a cargo", EST_PARTNERS[0]], ["Socia del área laboral", EST_PARTNERS[1]],
                 ["Responsable de la cuenta", "Cdra. Agustina Ferraro"], ["Liquidación de sueldos", "Sr. Pablo Iturbe"]],
                [70 * mm, 96 * mm]),
           Spacer(1, 3 * mm),
           J("<b>4. Honorarios</b>"),
           J(f"Por la totalidad de los servicios descriptos proponemos un honorario mensual de {pesos(EST_FEE)} más IVA, a "
             "partir de enero de 2025. Atento el contexto inflacionario, el honorario se actualizará mensualmente según la "
             "variación del Índice de Precios al Consumidor (IPC) publicada por el INDEC, redondeando a la unidad de mil."),
           J("La preparación de los estados contables anuales y de la declaración jurada de Ganancias de la sociedad se "
             "encuentra incluida en el honorario mensual. Las tareas no incluidas se cotizarán en forma previa."),
           J("<b>5. Facturación y pago</b>"),
           J("Emitiremos Factura A durante los primeros días hábiles de cada mes. El pago se realizará dentro de los quince (15) "
             "días de recibida la factura, por transferencia a la cuenta de Mercado Pago de la sociedad."),
           J("<b>6. Vigencia</b>"),
           J("La presente propuesta tiene una validez de treinta (30) días. De resultar aceptada, les enviaremos la carta de "
             "honorarios para su firma."),
           J("Sin otro particular, y agradeciendo la confianza de estos años, los saludamos muy atentamente."),
           Spacer(1, 8 * mm), D.Signature("est-prop", w=46 * mm, h_=13 * mm, color="#14325A"),
           J(f"{EST_PARTNERS[0]}<br/>Socio<br/>Contador Público (UBA) — C.P.C.E.C.A.B.A. T° 198 F° 77")]
    return st


def est_carta_blocks(draft):
    fee = EST_FEE_DRAFT if draft else EST_FEE
    adj = ("trimestralmente, en los meses de abril, julio, octubre y enero, según la variación del IPC del trimestre anterior"
           if draft else "mensualmente según la variación mensual del IPC publicada por el INDEC, redondeando a la unidad de mil")
    pay = "diez (10)" if draft else "quince (15)"
    return dict(fee=fee, adj=adj, pay=pay)


def est_carta_story(draft=False):
    b = est_carta_blocks(draft)
    d = dt.date(2024, 12, 2) if draft else dt.date(2024, 12, 10)
    intro = (f"En la Ciudad Autónoma de Buenos Aires, {en_dias(d)}, entre {esc(EST['name'].upper())}, CUIT {EST['cuit']}, con "
             f"domicilio en Av. Callao 1046, 5° piso, CABA, representada por su socio {EST_PARTNERS[0]}, Contador Público, "
             "C.P.C.E.C.A.B.A. T° 198 F° 77 (\"EL ESTUDIO\"), y " + BS_HEAD + ", representada por su socia gerente, Valeria "
             f"Ponce, DNI {VALERIA_DNI} (\"LA SOCIEDAD\"), se acuerda la siguiente carta de honorarios:")
    C = [
        ("Objeto y alcance", ["EL ESTUDIO prestará a LA SOCIEDAD los siguientes servicios profesionales:"] +
         [("li", f"({chr(97 + i)}) {x}") for i, x in enumerate(_est_scope(draft))]),
        ("Información a cargo de LA SOCIEDAD", [
            "LA SOCIEDAD registrará sus comprobantes de compras y ventas, cobranzas y pagos en su sistema de gestión hasta el "
            "día cinco (5) de cada mes, y remitirá a EL ESTUDIO las novedades de personal hasta el día veinticinco (25). Las "
            "demoras en la entrega de información liberarán a EL ESTUDIO de responsabilidad por los vencimientos afectados."]),
        ("Honorarios", [
            f"LA SOCIEDAD abonará a EL ESTUDIO un honorario mensual de {pesos(b['fee'])} más IVA, a partir de enero de 2025.",
            f"El honorario se actualizará {b['adj']}.",
            "Los servicios no incluidos en la cláusula Primera se cotizarán en forma previa y por escrito."]),
        ("Facturación y pago", [
            f"EL ESTUDIO emitirá una Factura A durante los primeros cinco (5) días hábiles de cada mes. LA SOCIEDAD la abonará "
            f"dentro de los {b['pay']} días de recibida, por transferencia a la cuenta que EL ESTUDIO indique."]),
        ("Responsabilidad", [
            "EL ESTUDIO actuará con la diligencia profesional debida y será responsable por las multas e intereses originados "
            "en errores u omisiones que le sean imputables, con exclusión de los que deriven de información inexacta o tardía "
            "de LA SOCIEDAD."]),
        ("Confidencialidad y documentación", [
            "EL ESTUDIO guardará secreto profesional sobre la información de LA SOCIEDAD. Las claves fiscales que LA SOCIEDAD "
            "delegue se utilizarán exclusivamente para los servicios contratados y se revocarán al finalizar la relación."]),
        ("Vigencia y rescisión", [
            "La presente carta rige desde el 1 de enero de 2025 por tiempo indeterminado. Cualquiera de las partes podrá "
            "rescindirla con un preaviso de sesenta (60) días, debiendo EL ESTUDIO completar las presentaciones del período en "
            "curso y entregar la documentación de LA SOCIEDAD."]),
        ("Jurisdicción", ["Las partes se someten a los Tribunales Nacionales Ordinarios de la Ciudad Autónoma de Buenos Aires."]),
    ]
    parties = [party("Por EL ESTUDIO", EST_PARTNERS[0].replace("Cdor. ", ""), caracter="Socio",
                     company="SARMIENTO & GALVÁN S.R.L.", color="#14325A",
                     stamp=["SARMIENTO & GALVÁN S.R.L.", "Estudio Contable", "Martín E. Sarmiento - Socio"]),
               dict(BS_VALERIA, label="Por LA SOCIEDAD")]
    st = contract_story(title="CARTA DE HONORARIOS PROFESIONALES", subtitle="Ejercicio 2025 y siguientes", intro=intro,
                        clauses=C, closing="Se firman dos ejemplares de un mismo tenor y a un solo efecto.", parties=parties,
                        seed="est-carta")
    return st, parties


def est_borrador_docx(path):
    b = est_carta_blocks(True)
    blocks = [("meta", "BORRADOR v1 — 02/12/2024 — para revisión de Brote Sur (no firmar)"),
              ("h1", "CARTA DE HONORARIOS PROFESIONALES"),
              ("p", "Ejercicio 2025 y siguientes"),
              ("p", f"En la Ciudad Autónoma de Buenos Aires, a los __ días del mes de diciembre de 2024, entre ESTUDIO CONTABLE "
                    f"SARMIENTO & GALVÁN S.R.L., CUIT {EST['cuit']}, representada por su socio Martín E. Sarmiento (\"EL "
                    f"ESTUDIO\"), y BROTE SUR COMUNICACIÓN S.R.L., CUIT {CUIT}, representada por su socia gerente Valeria "
                    "Ponce (\"LA SOCIEDAD\"), se acuerda la siguiente carta de honorarios:"),
              ("h3", "PRIMERA. OBJETO Y ALCANCE"),
              ("bullets", [x.replace("<b>", "").replace("</b>", "") for x in _est_scope(True)]),
              ("h3", "SEGUNDA. INFORMACIÓN A CARGO DE LA SOCIEDAD"),
              ("p", "LA SOCIEDAD registrará sus comprobantes en su sistema de gestión hasta el día cinco (5) de cada mes [A "
                    "CONFIRMAR: ¿Carolina llega con el día 5 o pasamos al 7?]."),
              ("h3", "TERCERA. HONORARIOS"),
              ("p", f"LA SOCIEDAD abonará a EL ESTUDIO un honorario mensual de PESOS NOVECIENTOS MIL ($ 900.000) más IVA, a "
                    "partir de enero de 2025."),
              ("p", f"El honorario se actualizará {b['adj']}."),
              ("p", "[Nota MS: Valeria pidió revisar el monto si se suman empleados en 2025. Ver con Lucía el tope de "
                    "liquidaciones.]"),
              ("h3", "CUARTA. FACTURACIÓN Y PAGO"),
              ("p", f"EL ESTUDIO emitirá una Factura A durante los primeros cinco (5) días hábiles de cada mes. LA SOCIEDAD la "
                    f"abonará dentro de los {b['pay']} días de recibida."),
              ("h3", "QUINTA. RESPONSABILIDAD"),
              ("p", "EL ESTUDIO actuará con la diligencia profesional debida y será responsable por las multas e intereses "
                    "originados en errores u omisiones que le sean imputables."),
              ("h3", "SEXTA. VIGENCIA Y RESCISIÓN"),
              ("p", "Rige desde el 1 de enero de 2025 por tiempo indeterminado, con preaviso de treinta (30) días [¿60?]."),
              ("p", "Firmas: ____________________ (EL ESTUDIO)        ____________________ (LA SOCIEDAD)")]
    return D.docx(path, blocks, title="Carta de honorarios 2025 - BORRADOR", author="Agustina Ferraro",
                  when=dt.datetime(2024, 12, 2, 17, 48))


def est_adenda_story():
    d = dt.date(2025, 12, 22)
    intro = (f"En la Ciudad Autónoma de Buenos Aires, {en_dias(d)}, entre {esc(EST['name'].upper())}, representada por su "
             f"socio {EST_PARTNERS[0]} (\"EL ESTUDIO\"), y BROTE SUR COMUNICACIÓN S.R.L., representada por su socia gerente "
             f"Valeria Ponce, DNI {VALERIA_DNI} (\"LA SOCIEDAD\"), en relación con la carta de honorarios suscripta el 10 de "
             "diciembre de 2024 (la \"Carta\"), acuerdan la siguiente adenda:")
    C = [
        ("Honorario vigente", [
            f"LAS PARTES dejan constancia de que, por aplicación de la actualización mensual prevista en la cláusula Tercera de "
            f"la Carta, el honorario mensual a partir de enero de 2026 asciende a {pesos(EST_FEE_2026)} más IVA, y continuará "
            "actualizándose mensualmente según la variación del IPC."]),
        ("Ampliación del alcance", [
            "A partir de enero de 2026, el servicio de liquidación de sueldos comprenderá hasta dieciséis (16) empleados, en "
            "previsión de la incorporación de un asistente administrativo en el primer trimestre del año, sin modificación del "
            "honorario.",
            "EL ESTUDIO asistirá a LA SOCIEDAD en la preparación del acta de distribución de utilidades y del balance especial "
            "que la sustente, tareas que se consideran incluidas en el honorario."]),
        ("Ratificación", ["En todo lo que no se modifica por la presente, rigen las cláusulas de la Carta."]),
    ]
    parties = [party("Por EL ESTUDIO", "Martín E. Sarmiento", caracter="Socio", company="SARMIENTO & GALVÁN S.R.L.",
                     color="#14325A", stamp=["SARMIENTO & GALVÁN S.R.L.", "Estudio Contable", "Martín E. Sarmiento - Socio"]),
               dict(BS_VALERIA, label="Por LA SOCIEDAD")]
    st = contract_story(title="ADENDA N° 1 A LA CARTA DE HONORARIOS", subtitle="Vigencia: enero de 2026", intro=intro,
                        clauses=C, closing="Se firman dos ejemplares de un mismo tenor.", parties=parties, seed="est-adenda")
    return st, parties


EST_FILES = {"propuesta": "Propuesta honorarios 2025 - Sarmiento Galvan.pdf",
             "borrador": "Carta honorarios 2025 BORRADOR v1 (para revisar).docx",
             "carta": "Carta de honorarios 2025 FIRMADA - Sarmiento & Galvan.pdf",
             "adenda": "Adenda 1 carta honorarios - enero 2026 firmada.pdf"}


def build_estudio(which, base=None):
    base = base or EST_DIR
    common = dict(proveedor="S22", contraparte=EST["name"], iva="RI - Factura A", ajuste="mensual IPC",
                  plazo_pago="15 días de recibida la factura")
    if which == "propuesta":
        return emit(os.path.join(base, EST_FILES[which]), est_propuesta_story(), mode="digital", when=dt.date(2024, 11, 20),
                    on_page=EST_LH, numbers="Página {p} de {n}", margins=(22, 22, 30, 22), title="Propuesta de servicios 2025",
                    author="Sarmiento & Galván", creator="Microsoft Word",
                    meta=dict(common, tipo="Propuesta de honorarios (estudio contable)", fecha="2024-11-20", inicio="2025-01-01",
                              fin="", precio="950000 ARS/mes + IVA", firmado_por="emitida por el estudio", trampa=""))
    if which == "borrador":
        p = os.path.join(base, EST_FILES[which])
        D.ensure_dir(p)
        est_borrador_docx(p)
        from .cx_base import REGISTRY
        REGISTRY.append(dict(common, tipo="Carta de honorarios - BORRADOR", fecha="2024-12-02", inicio="2025-01-01", fin="",
                             precio="900000 ARS/mes + IVA", ajuste="trimestral IPC", plazo_pago="10 días",
                             firmado_por="sin firmar (borrador)", formato="Word (.docx)",
                             trampa="TRAMPA: borrador con diferencias frente a la carta firmada",
                             ruta=os.path.relpath(p, os.path.dirname(os.path.dirname(DRIVE_ROOT())))))
        return p
    if which == "carta":
        st, parties = est_carta_story(False)
        return emit(os.path.join(base, EST_FILES[which]), st, mode="scan", when=dt.date(2024, 12, 12),
                    on_page=page_fn("Carta de honorarios — Sarmiento & Galván / Brote Sur", "",
                                    initials=initials_for(parties, "est-carta")),
                    meta=dict(common, tipo="Carta de honorarios firmada (estudio contable)", fecha="2024-12-10",
                              inicio="2025-01-01", fin="", precio="950000 ARS/mes + IVA", firmado_por="ambas partes",
                              trampa="TRAMPA: la versión final difiere del borrador (monto, ajuste, plazo de pago, tope de "
                                     "empleados)"))
    if which == "adenda":
        st, parties = est_adenda_story()
        return emit(os.path.join(base, EST_FILES[which]), st, mode="scan", when=dt.date(2025, 12, 23),
                    on_page=page_fn("Adenda N° 1 — Sarmiento & Galván / Brote Sur", "",
                                    initials=initials_for(parties, "est-adenda")),
                    meta=dict(common, tipo="Adenda a la carta de honorarios", fecha="2025-12-22", inicio="2026-01-01", fin="",
                              precio="1248000 ARS/mes + IVA (enero 2026)", firmado_por="ambas partes", trampa=""))


def DRIVE_ROOT():
    from .base import DRIVE
    return DRIVE
