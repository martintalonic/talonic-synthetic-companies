"""Brote Sur (01): noise in the three exported mailboxes (about 10% of each): newsletters, event invitations, vendor
promotions, courses and spam, December 2024 to November 2026. Every sender is fictional (fictional organisations, and
the reserved .example domain for spam); none of it touches verdad. Most of it is unread and part of it sits in Spam."""
import datetime as dt

from .base import ADMIN, DOMAIN, MESES, R
from .correo import Party, Thread, at, staff

START, END = dt.date(2024, 12, 1), dt.date(2026, 11, 30)
BOX = {"val": ("valeria@" + DOMAIN, staff("bs01")), "adm": (ADMIN, staff("bs03")),
       "jul": ("julieta@" + DOMAIN, staff("bs05"))}


def _p(name, email, style="plain"):
    return Party(name, email, style)


CIRCULO = _p("Círculo Creativo del Sur", "novedades@circulocreativosur.org.ar")
PAUTA = _p("Pauta Clara", "hola@pautaclara.com.ar")
GALPON = _p("Galpón Creativo Villa Crespo", "eventos@galponcreativo.com.ar")
IMPRENTA = _p("Imprenta Express Chacarita", "ventas@imprentaexpresschacarita.com.ar", "outlook")
LUMBRE = _p("Lumbre Imágenes", "noticias@lumbreimagenes.com")
HOSTING = _p("Hostería Digital - Soporte", "soporte@hosteriadigital.com.ar")
ICTR = _p("Instituto de Capacitación Tributaria Rioplatense", "cursos@ictr.com.ar")
FISCAL = _p("Consultora Fiscal Norte", "boletin@consultorafiscalnorte.com.ar")
PRISMA = _p("Marcelo Ortiz - Prisma Seguros", "comercial@prismaseguros.com.ar", "outlook")
INSUMOS = _p("Insumos Oficina Sur", "promos@insumosoficinasur.com.ar")
MENSAJ = _p("Mensajería Rápida Palermo", "encuestas@mensajeriarapida.com.ar")
BANKMK = _p("Plata Austral Empresas", "novedades@plataaustral.com.ar")
PREMIOS = _p("Premios Faro Creativo", "convocatoria@premiosfarocreativo.org.ar")
TALENTO = _p("Sofía Benítez - Talento Creativo", "sofia@talentocreativo.com.ar", "gmail")
RADIO = _p("Radio Del Sur 98.3 - Comercial", "comercial@radiodelsur983.com.ar", "outlook")
CAMARA = _p("Cámara de Agencias Independientes", "secretaria@camaraagenciasind.org.ar")
UNIV = _p("Graduados Universidad Tres Fuentes", "graduados@utresfuentes.edu.ar")
OFICIO = _p("Revista Oficio Creativo", "newsletter@oficiocreativo.com.ar")

SP_CASILLA = _p("Soporte de correo", "no-reply@casilla-verificacion.example")
SP_FACT = _p("Departamento de Cobranzas", "facturacion@cobros-pendientes.example")
SP_PREST = _p("Préstamos Ya PyME", "ofertas@prestamosya-pyme.example")
SP_SEG = _p("Seguidores Pro", "info@seguidores-pro.example")
SP_NEG = _p("Lic. Roberto Achával", "r.achaval@consultoria-internacional.example", "gmail")
SP_CRIPTO = _p("Inversiones Digitales", "contacto@rendimiento-usdt.example")
SP_SEO = _p("Posicionamiento Web Garantizado", "ventas@seo-primera-pagina.example")

TOPICS_PAUTA = ["cómo leer el costo por resultado sin engañarse", "audiencias similares: qué cambió este año",
                "presupuesto de pauta en meses de inflación alta", "creatividades para video vertical que retienen",
                "medición de campañas con conversiones offline", "frecuencia: cuándo una campaña empieza a cansar",
                "pauta local para comercios de barrio", "qué mirar en un reporte mensual de redes",
                "estacionalidad: el calendario comercial del semestre", "pruebas A/B que valen la pena"]
EVENTS = ["Charla abierta: dirección de arte para marcas chicas", "Taller de escritura creativa para redes",
          "Mesa redonda: agencias independientes y clientes del interior", "After office de socios y amigos",
          "Workshop: presupuestar proyectos en contextos inflacionarios", "Encuentro de productores audiovisuales",
          "Clínica de portfolios para diseñadores junior", "Charla: inteligencia artificial en el flujo creativo"]
COURSES = ["Novedades de facturación electrónica y regímenes de información",
           "Liquidación de sueldos: casos prácticos de convenio de comercio",
           "Retenciones y percepciones de Ingresos Brutos en CABA y Provincia",
           "Cierre de ejercicio para sociedades de servicios", "Cómo armar un flujo de fondos mensual",
           "Ganancias sociedades: anticipos y declaración jurada"]


def _mes(d):
    return f"{MESES[d.month - 1]} {d.year}"


def _fd(d):
    return f"{d.day}/{d.month}"


# each generator: (rr, d, me) -> (sender, subject, body, spam)
def g_circulo(rr, d, me):
    evs = rr.sample(EVENTS, 3)
    e = [d + dt.timedelta(days=rr.randint(5, 25)) for _ in evs]
    lines = [f"- {x}: {_fd(f)}, 19 h." for x, f in sorted(zip(evs, e), key=lambda z: z[1])]
    return CIRCULO, f"Agenda de {MESES[d.month - 1]}: charlas, talleres y encuentros", "\n".join(
        [f"Hola {me.name.split()[0]},", "", f"Estas son las actividades de {_mes(d)} para socios y amigos del Círculo:", "",
         *lines, "", "Las actividades son gratuitas para socios; la inscripción se hace desde la web del Círculo.", "",
         "¡Te esperamos!", "Círculo Creativo del Sur", "",
         "Recibís este correo porque te suscribiste a nuestras novedades. Para darte de baja, respondé con la "
         "palabra BAJA."]), False


def g_pauta(rr, d, me):
    n = (d.year - 2024) * 52 + d.isocalendar()[1]
    t = rr.choice(TOPICS_PAUTA)
    return PAUTA, f"Pauta Clara #{n}: {t}", "\n".join(
        [f"Pauta Clara · edición #{n}", "", f"Esta semana: {t}.", "",
         "Tres ideas para llevarte:", "1. Mirá la tendencia de cuatro semanas antes de cortar una campaña.",
         "2. Separá el presupuesto de prueba del presupuesto de escala.",
         "3. Documentá cada cambio de segmentación: dentro de un mes nadie se acuerda.", "",
         "Además: el caso de una cadena de heladerías que duplicó las consultas con el mismo presupuesto, y "
         "nuestra planilla gratuita para planificar el trimestre.", "", "Hasta la próxima,", "El equipo de Pauta Clara",
         "", "Cancelar suscripción · Preferencias"]), False


def g_galpon(rr, d, me):
    ev = rr.choice(EVENTS)
    f = d + dt.timedelta(days=rr.randint(6, 18))
    return GALPON, f"Invitación: {ev}", "\n".join(
        [f"Hola {me.name.split()[0]}!", "", f"Te invitamos a «{ev}», el {_fd(f)} a las 19 h en el Galpón "
         "(Thames 1100, Villa Crespo).", "", "Cupos limitados. Confirmá tu lugar respondiendo este correo.", "",
         "Saludos,", "Galpón Creativo Villa Crespo"]), False


def g_imprenta(rr, d, me):
    off = rr.choice(["20% off en tarjetas personales y papelería", "Lonas y banners con entrega en 48 h",
                     "Promo catálogos: 500 unidades con terminación laca sectorizada",
                     "Calendarios y agendas corporativas para fin de año"])
    return IMPRENTA, f"Promo del mes: {off}", "\n".join(
        ["Estimados:", "", f"Les acercamos la promoción de {_mes(d)}: {off.lower()}.", "",
         "Pedidos por mail o WhatsApp. Retiro en el local o envío a domicilio en CABA.", "",
         "Saludos cordiales,", "Imprenta Express Chacarita", "",
         "Si no desea recibir más promociones, responda este correo."]), False


def g_lumbre(rr, d, me):
    col = rr.choice(["Patagonia en invierno", "Cocinas de barrio", "Oficios", "Retratos naturales",
                     "Texturas urbanas", "Verano en la costa"])
    return LUMBRE, f"Nueva colección: {col}", "\n".join(
        ["Nueva colección en Lumbre", "", f"Sumamos «{col}»: más de 300 fotos de autores argentinos, con licencia "
         "comercial incluida.", "", "Este mes, 15% de descuento en packs de 25 imágenes.", "", "Lumbre Imágenes",
         "Darte de baja"]), False


def g_hosting(rr, d, me):
    f = d + dt.timedelta(days=rr.randint(2, 6))
    return HOSTING, f"Mantenimiento programado - {_fd(f)}", "\n".join(
        ["Estimado cliente:", "", f"El {_fd(f)} entre las 2 y las 4 h realizaremos tareas de mantenimiento en los "
         "servidores del plan que tiene contratado. El sitio puede no estar disponible durante algunos minutos.", "",
         "No es necesario que realice ninguna acción.", "", "Hostería Digital - Soporte técnico"]), False


def g_ictr(rr, d, me):
    c = rr.choice(COURSES)
    f = d + dt.timedelta(days=rr.randint(8, 25))
    return ICTR, f"Curso: {c}", "\n".join(
        ["Estimado/a:", "", f"Lo invitamos al curso «{c}», que se dicta en modalidad virtual el {_fd(f)} de 18 a 21 h.",
         "", "Docentes: contadores públicos con experiencia en estudios y empresas.",
         "Incluye material y certificado de asistencia.", "",
         "Inscripción con 10% de descuento hasta una semana antes.", "",
         "Instituto de Capacitación Tributaria Rioplatense"]), False


def g_fiscal(rr, d, me):
    return FISCAL, f"Boletín fiscal - {_mes(d)}", "\n".join(
        [f"Boletín fiscal de {_mes(d)}", "", "En esta edición:",
         "- Agenda de vencimientos del mes por terminación de CUIT.",
         "- Cambios en los regímenes de retención de Ingresos Brutos.",
         "- Preguntas frecuentes sobre facturación a clientes del exterior.", "",
         "Encontrá las notas completas en nuestra web.", "", "Consultora Fiscal Norte",
         "Para dejar de recibir el boletín, respondé este correo."]), False


def g_prisma(rr, d, me):
    what = rr.choice(["seguro de caución para alquileres", "ART para su nómina", "seguro de equipos electrónicos",
                      "responsabilidad civil profesional"])
    return PRISMA, f"Cotización sin cargo - {what}", "\n".join(
        ["Buenas tardes,", "", f"Mi nombre es Marcelo Ortiz, productor asesor de seguros. Les escribo para ofrecerles "
         f"una cotización sin cargo de {what}, comparando cinco compañías.", "",
         "Si les interesa, me pasan los datos básicos y en 48 h les envío las opciones.", "",
         "Saludos cordiales,", "Marcelo Ortiz", "Prisma Seguros - Productor asesor"]), False


def g_insumos(rr, d, me):
    return INSUMOS, rr.choice(["Ofertas de la semana en tóner y papel", "Vuelta a la oficina: combos de insumos",
                               "Envío gratis en compras mayores"]), "\n".join(
        ["Ofertas para tu oficina", "", "- Resma A4 75 g, caja x 10.", "- Tóner alternativo para las impresoras más "
         "usadas.", "- Café, vasos y artículos de limpieza.", "", "Pedidos online con entrega en 24 h en CABA.", "",
         "Insumos Oficina Sur"]), False


def g_mensaj(rr, d, me):
    return MENSAJ, "¿Cómo fue tu experiencia con nuestros envíos?", "\n".join(
        ["Hola,", "", "Queremos saber cómo fue el servicio en tus últimos envíos. Responder la encuesta lleva menos de "
         "un minuto.", "", "Del 1 al 10, ¿qué tan probable es que nos recomiendes?", "", "¡Gracias!",
         "Mensajería Rápida Palermo"]), False


def g_bank(rr, d, me):
    what = rr.choice(["una línea de crédito para capital de trabajo", "plazo fijo para empresas con tasa preferencial",
                      "el nuevo paquete de cuentas para PyMEs", "la tarjeta Visa Business con más cuotas sin interés"])
    return BANKMK, f"Conocé {what}", "\n".join(
        [f"Hola,", "", f"En Plata Austral Empresas tenemos {what}. Consultá las condiciones con tu oficial de cuenta o "
         "desde la banca por internet.", "", "Banco del Plata Austral S.A.",
         "Este es un mensaje publicitario. Para dejar de recibirlo, ingresá a Preferencias de comunicación."]), False


def g_premios(rr, d, me):
    return PREMIOS, f"Premios Faro Creativo {d.year if d.month < 9 else d.year + 1}: convocatoria abierta", "\n".join(
        ["Se abrió la convocatoria de los Premios Faro Creativo.", "",
         "Categorías: campañas integradas, redes sociales, diseño, audiovisual, agencia independiente del año.",
         f"Cierre de inscripción: {_fd(d + dt.timedelta(days=rr.randint(20, 40)))}.", "",
         "Bases, aranceles y jurado en la web de los premios.", "", "Premios Faro Creativo"]), False


def g_talento(rr, d, me):
    perf = rr.choice(["diseñadores gráficos senior", "community managers con experiencia en marcas de consumo",
                      "editores de video", "ejecutivos de cuentas"])
    return TALENTO, f"Perfiles disponibles: {perf}", "\n".join(
        [f"Hola {me.name.split()[0]}, ¿cómo estás?", "",
         f"Te escribo desde Talento Creativo, consultora de selección para agencias. Esta semana tenemos {perf} "
         "disponibles, con entrevistas ya hechas.", "",
         "Si en algún momento necesitan sumar gente, te paso los perfiles sin compromiso.", "",
         "Saludos,", "Sofía Benítez", "Talento Creativo"]), False


def g_radio(rr, d, me):
    return RADIO, f"Tarifario {d.year if d.month < 11 else d.year + 1} y paquetes especiales", "\n".join(
        ["Estimados:", "", "Les acercamos el tarifario vigente de Radio Del Sur y los paquetes especiales de la "
         "temporada para anunciantes de la agencia.", "",
         "Bonificamos un 15% en contrataciones de más de tres meses.", "", "Saludos,", "Departamento Comercial",
         "Radio Del Sur 98.3"]), False


def g_camara(rr, d, me):
    what = rr.choice(["Encuesta anual de honorarios de agencias", "Convocatoria a asamblea ordinaria",
                      "Ciclo de desayunos de socios", "Relevamiento de salarios del sector"])
    return CAMARA, what, "\n".join(
        ["Estimada socia:", "", f"{what}: les pedimos que completen el formulario o confirmen asistencia antes del "
         f"{_fd(d + dt.timedelta(days=rr.randint(7, 15)))}.", "",
         "Los resultados se comparten solo de forma agregada.", "", "Secretaría",
         "Cámara de Agencias Independientes"]), False


def g_univ(rr, d, me):
    return UNIV, f"Novedades para graduados - {_mes(d)}", "\n".join(
        ["Novedades para graduados", "", "- Ciclo de charlas de egresados emprendedores.",
         "- Descuentos en posgrados y cursos de extensión.", "- Bolsa de trabajo: publicá tus búsquedas sin cargo.", "",
         "Universidad Tres Fuentes - Área de Graduados"]), False


def g_oficio(rr, d, me):
    return OFICIO, rr.choice(["Las agencias que crecieron este año", "Entrevista: cómo se arma una agencia de 20 "
                              "personas", "Informe: inversión publicitaria del semestre",
                              "Diez campañas locales para mirar"]), "\n".join(
        ["Revista Oficio Creativo · newsletter", "", "Lo más leído de la semana, entrevistas y el informe del mes "
         "sobre el mercado de agencias.", "", "Leer la edición completa en la web.", "", "Darte de baja"]), False


def s_casilla(rr, d, me):
    return SP_CASILLA, "Su casilla de correo alcanzó el 98% de su capacidad", "\n".join(
        ["Estimado usuario,", "", f"Su casilla {me.email} alcanzó el 98% del espacio disponible. Los mensajes nuevos "
         "serán rechazados en 24 horas.", "", "Para ampliar el espacio sin cargo, valide su cuenta en el siguiente "
         "enlace: http://casilla-verificacion.example/validar", "", "Equipo de soporte"]), True


def s_fact(rr, d, me):
    n = rr.randint(10000, 99999)
    return SP_FACT, f"Factura N° 0003-000{n} pendiente de pago", "\n".join(
        ["Buenos días,", "", f"Le informamos que la factura N° 0003-000{n} se encuentra vencida. Descargue el "
         "comprobante y regularice su situación para evitar recargos.", "",
         "Descargar factura: http://cobros-pendientes.example/descarga", "", "Departamento de Cobranzas"]), True


def s_prest(rr, d, me):
    return SP_PREST, "Préstamo preaprobado de $ 15.000.000 para su empresa", "\n".join(
        ["¡Felicitaciones!", "", "Su empresa tiene un préstamo preaprobado sin garantía, con acreditación en 24 h.",
         "Solo necesitamos sus datos y una foto del DNI del titular.", "", "Préstamos Ya PyME"]), True


def s_seg(rr, d, me):
    return SP_SEG, "Aumentá 10.000 seguidores reales en 7 días", "\n".join(
        ["¿Tus cuentas no crecen?", "", "Paquetes de seguidores reales, likes y comentarios para Instagram y TikTok.",
         "Resultados garantizados o te devolvemos el dinero.", "", "Seguidores Pro"]), True


def s_neg(rr, d, me):
    return SP_NEG, "Propuesta de negocio confidencial", "\n".join(
        ["Estimado/a,", "", "Me comunico con usted por recomendación de un colega. Represento a un inversor del "
         "exterior interesado en canalizar fondos a través de una empresa argentina del rubro servicios.",
         "Su participación sería del 15% del monto total.", "",
         "Le ruego responder a la brevedad para enviarle los detalles.", "", "Lic. Roberto Achával"]), True


def s_cripto(rr, d, me):
    return SP_CRIPTO, "Rendimientos del 12% mensual en USDT", "\n".join(
        ["Invertí desde USD 500 y cobrá rendimientos mensuales en USDT.", "Cupos limitados para empresas.", "",
         "Hablá hoy con un asesor.", "", "Inversiones Digitales"]), True


def s_seo(rr, d, me):
    return SP_SEO, "Primera página garantizada para brotesur.com.ar", "\n".join(
        ["Hola,", "", "Revisamos su sitio web y encontramos 37 errores que le impiden aparecer en los primeros "
         "resultados de búsqueda.", "Le ofrecemos una auditoría gratuita y posicionamiento garantizado en 30 días.", "",
         "Posicionamiento Web Garantizado"]), True


POOLS = {
    "val": [g_circulo, g_pauta, g_camara, g_univ, g_oficio, g_bank, g_premios, g_galpon, g_talento],
    "adm": [g_ictr, g_fiscal, g_prisma, g_insumos, g_mensaj, g_hosting, g_bank, g_imprenta, g_ictr, g_fiscal],
    "jul": [g_circulo, g_pauta, g_premios, g_talento, g_radio, g_lumbre, g_galpon, g_imprenta, g_oficio],
}
SPAM = {"val": [s_prest, s_neg, s_cripto, s_seo, s_fact], "adm": [s_casilla, s_fact, s_prest, s_cripto, s_neg],
        "jul": [s_casilla, s_seg, s_seo, s_cripto]}


def _date(rr):
    span = (END - START).days
    d = START + dt.timedelta(days=rr.randint(0, span))
    if d.weekday() >= 5 and rr.random() < 0.7:
        d -= dt.timedelta(days=d.weekday() - 4)
    return max(d, START)


def noise_threads(n_valeria=30, n_admin=140, n_julieta=35):
    """About 10% of each mailbox. Counts are parameters: the share depends on how many key threads each mailbox gets."""
    out = []
    for box, n in (("val", n_valeria), ("adm", n_admin), ("jul", n_julieta)):
        mb, me = BOX[box]
        for i in range(n):
            rr = R("ruido", box, i)
            spam = rr.random() < 0.15
            d = _date(rr)
            gen = rr.choice(SPAM[box] if spam else POOLS[box])
            frm, subj, body, is_spam = gen(rr, d, me)
            hm = f"{rr.randint(0, 23) if is_spam else rr.randint(6, 21):02d}:{rr.randint(0, 59):02d}"
            t = Thread(f"CORREO-N-{box.upper()}-{i + 1:03d}", subj, important=False, tipo="ruido", ref="",
                       folder="Spam" if is_spam else None, unread=is_spam or rr.random() < 0.7)
            t.add(frm, [me], at(d, hm), body, sig=False)
            out.append(t)
    out.sort(key=lambda t: (t.msgs[0]["at"], t.key))
    return out
