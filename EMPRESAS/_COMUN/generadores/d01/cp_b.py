"""Brote Sur - project documents of the 2026 projects (P-26-01 to P-26-16), built by cli_docs.build():

  15 briefs (one per project; P-26-09 already has the approved Lácteos brief in clientes.py): the client's own brief on its
     letterhead (brief_pdf / brief_docx) for the larger clients, Brote Sur's internal brief (brief_gdoc) for small clients
     and people. Northfield writes in English; Mar Abierto in Spanish from Spain.
   7 trackers (seguimiento): P-26-02, 03, 05, 08, 09, 12, 13. Hitos tie to proyectos.csv, the invoices, the supplier
     invoices (Costos tab, read from comprobantes_recibidos.csv), the supplier quotes and remitos (cx_serv), the media plans
     M-04 / M-05 / M-06 and the campaign rows of the content banks (cb_r1, cb_r2).
   5 signed delivery certificates (acta): P-26-01, 04, 08, 10, 13, dated on the delivery date of proyectos.csv.
"""
import datetime as dt

from .base import CUIT
from .contratos import dni
from .cx_serv import faro_dates, imp_dates, recs

D_ = dt.date
T = dt.datetime


def d(day, month, year=2026):
    return D_(year, month, day)


def ok_faro(pid):
    """Date Nicolás signed Faro Films' quote for the project (same date as the signed quote in Proveedores/)."""
    return faro_dates(next(r for r in recs("S15") if r["project"] == pid))[1]


def ok_imp(pid):
    """Date Brote Sur signed Imprenta Gráfica Belgrano's quote for the project."""
    return imp_dates(next(r for r in recs("S16") if r["project"] == pid))[1]


def deliv_imp(pid):
    """Delivery date on Imprenta Gráfica Belgrano's quote and remito for the project."""
    return imp_dates(next(r for r in recs("S16") if r["project"] == pid))[2]


def ddmm(x):
    return x.strftime("%d/%m")


ST = {"Hecho": "D9EAD3", "En curso": "FFF2CC", "Pendiente": "FCE5CD", "Cancelado": "EFEFEF"}
VAL = ["Pendiente", "En curso", "Hecho", "Cancelado"]
DF = "DD/MM/YYYY"

# ====================================================================================================================
# BRIEFS
# ====================================================================================================================

# ---------------------------------------------------------------- P-26-01 Colegio Los Aromos (Word del colegio)
B_AROMOS = {
    "kind": "brief_docx", "client": "P10", "project": "P-26-01", "folder": "Sitio web 2026",
    "file": "Requerimientos nuevo sitio web - Colegio Los Aromos (ene 2026)",
    "when": T(2026, 1, 12, 18, 40), "author": "Mónica Duarte", "docx_font": "Calibri", "revision": 6, "edit_hours": 5,
    "lh": {"name": "Colegio Bilingüe Los Aromos", "sub": "Dirección de Admisiones", "code": "Ruta 25 km 2,5 · Pilar · (0230) 442-7810",
           "footer": "Asociación Civil Colegio Bilingüe Los Aromos · Ruta 25 km 2,5, Pilar (B1629) · admisiones@losaromos.edu.ar",
           "color": "#7A1F2E", "head_bg": "#EAD9DC", "first_bg": "#F5ECEE"},
    "title": "Nuevo sitio web institucional: requerimientos",
    "subtitle": "Documento para proveedores invitados · enero de 2026",
    "body": [
        ("kv", [("Institución", "Asociación Civil Colegio Bilingüe Los Aromos (Nivel Inicial, Primario y Secundario)"),
                ("Solicita", "Mónica Duarte, Directora de Admisiones"),
                ("Aprueba", "Comisión Directiva (reunión del martes 27/01/2026)"),
                ("Fecha", "12/01/2026"),
                ("Propuestas", "Hasta el martes 20/01/2026, por mail a monica@losaromos.edu.ar")]),
        ("h", "1. El colegio"),
        ("p", "Los Aromos es un colegio bilingüe (castellano–inglés) fundado en 1991 en Pilar. Este año tenemos 1.140 alumnos en "
              "tres niveles: Inicial (sala de 2 a sala de 5), Primaria y Secundaria con orientación en Economía y en Ciencias "
              "Naturales. Somos una asociación civil sin fines de lucro: las inversiones las decide la Comisión Directiva, que se "
              "reúne el último martes de cada mes."),
        ("p", "Cada año ingresan entre 160 y 190 alumnos nuevos, la mayoría en sala de 3, primer grado y primer año. El ciclo de "
              "admisiones para 2027 abre el lunes 4 de mayo de 2026 con la primera jornada de puertas abiertas."),
        ("h", "2. Por qué necesitamos un sitio nuevo"),
        ("bl", ["El sitio actual se hizo en 2017 y solo lo puede modificar el proveedor que lo armó, que ya no trabaja con nosotros. "
                "Las novedades se publican con semanas de atraso o no se publican.",
                "No se ve bien en el celular. Según las estadísticas del hosting, el 68% de las visitas de 2025 llegó desde un teléfono.",
                "La información de admisiones está repartida en cinco PDF (aranceles, requisitos, calendario, uniforme y transporte) "
                "que hay que actualizar a mano cada año.",
                "Las familias interesadas escriben por WhatsApp a cada secretaría de nivel o llaman por teléfono. En el ciclo 2026 "
                "registramos 412 consultas y no sabemos de dónde llegó cada una ni cuántas terminaron en una visita.",
                "La propuesta bilingüe, que es lo que más nos distingue, casi no aparece: el sitio está solo en castellano."]),
        ("h", "3. Qué esperamos del sitio nuevo"),
        ("nl", ["Que una familia interesada entienda en pocos minutos cómo es el colegio, cómo es el proceso de admisión y cómo "
                "pedir una visita.",
                "Que las consultas lleguen por un formulario a la Dirección de Admisiones, con los datos completos del aspirante y "
                "de la familia.",
                "Que las familias elijan el turno para la visita o la jornada de puertas abiertas según los cupos que cargamos nosotros.",
                "Que cada nivel publique novedades, calendario y documentos sin depender de un proveedor.",
                "Que se vea la propuesta bilingüe: idealmente todo el sitio en inglés; como mínimo, la portada y Admisiones."]),
        ("h", "4. Secciones que imaginamos"),
        ("grid", [["Sección", "Contenido", "Quién la actualiza"],
                  ["Inicio", "Imagen o video de portada, accesos a niveles, admisiones y novedades", "Comunicación"],
                  ["El colegio", "Historia, proyecto educativo, bilingüismo, instalaciones", "Rectoría"],
                  ["Niveles", "Una página por nivel: propuesta, horarios, equipo directivo, galería", "Secretaría de cada nivel"],
                  ["Admisiones", "Proceso paso a paso, fechas, requisitos, preguntas frecuentes, formulario y agenda de visitas", "Admisiones"],
                  ["Vida escolar", "Deportes, arte, salidas educativas, comedor", "Comunicación"],
                  ["Novedades", "Noticias y calendario escolar por nivel", "Secretarías"],
                  ["Familias", "Accesos a la plataforma educativa y al sistema de pagos, uniforme, transporte, documentos", "Administración"],
                  ["Contacto", "Formulario general, mapa y teléfonos por nivel", "Recepción"]], [30, 96, 40]),
        ("p", "El orden y los nombres de las secciones se pueden discutir. Lo importante es que Admisiones esté a un clic desde "
              "cualquier página."),
        ("h", "5. Requisitos"),
        ("bl", ["<b>Administrador de contenidos</b> con dos perfiles: administrador (Dirección y Comunicación) y editor "
                "(secretarías de nivel). Hoy serían 7 usuarios.",
                "<b>Formulario de admisión</b> con aviso por mail a Admisiones y descarga de las consultas en planilla.",
                "<b>Agenda de visitas</b> con cupos por fecha y por nivel, confirmación y recordatorio automático.",
                "<b>Enlaces</b> a la plataforma educativa y al sistema de cobro de cuotas que ya usamos. No hace falta integrarlos.",
                "<b>Privacidad:</b> los aspirantes son menores. Necesitamos consentimiento en los formularios y que los datos queden "
                "en nuestro hosting (Ley 25.326).",
                "<b>Velocidad:</b> muchas familias de Derqui y Villa Rosa tienen conexiones lentas; el sitio tiene que cargar rápido.",
                "<b>Contenidos:</b> nos interesa que coticen también la carga inicial de textos y fotos. Si conviene que la hagamos "
                "nosotros, necesitaríamos una capacitación."]),
        ("h", "6. Lo que aporta el colegio"),
        ("bl", ["Logo y manual de marca (actualizados para los 30 años, en 2021).",
                "Banco de fotos del colegio: unas 900 fotos de 2023 a 2025, con autorización de imagen de las familias.",
                "Textos institucionales del proyecto educativo y de cada nivel (hay que revisarlos y acortarlos).",
                "Dominio losaromos.edu.ar y hosting: los renovamos en marzo; podemos cambiar de plan si hace falta."]),
        ("h", "7. Plazos"),
        ("grid", [["Hito", "Fecha"],
                  ["Presentación de propuestas", "Martes 20/01/2026"],
                  ["Reunión de Comisión Directiva (evaluación)", "Martes 27/01/2026"],
                  ["Adjudicación", "Primera semana de febrero"],
                  ["Sitio en línea", "Jueves 30/04/2026, a más tardar"],
                  ["Apertura del ciclo de admisiones 2027", "Lunes 04/05/2026"]], [110, 56]),
        ("h", "8. Presupuesto y facturación"),
        ("p", "Pedimos una propuesta con el detalle por etapa y por requerimiento, para poder comparar. La Comisión Directiva "
              "evalúa las propuestas de tres proveedores en la reunión del 27 de enero."),
        ("bl", ["El colegio es exento en IVA: necesitamos <b>factura B</b>.",
                "Forma de pago habitual: 50% al adjudicar y 50% a la entrega, por transferencia a 30 días.",
                "La conformidad final se formaliza con un acta firmada por la representación legal de la Asociación."]),
        ("h", "9. Contactos"),
        ("grid", [["Rol", "Nombre", "Contacto"],
                  ["Responsable del proyecto", "Mónica Duarte, Directora de Admisiones", "monica@losaromos.edu.ar"],
                  ["Contenidos y comunicación", "Josefina Gurruchaga, Comunicación institucional", "comunicacion@losaromos.edu.ar"],
                  ["Pagos y facturación", "Gustavo Iturralde, Administrador", "administracion@losaromos.edu.ar"],
                  ["Hosting y accesos", "Diego Saavedra, soporte informático (externo)", "soporte@losaromos.edu.ar"],
                  ["Representación legal", "Ricardo Arana, Presidente de la Comisión Directiva", "presidencia@losaromos.edu.ar"]],
         [50, 66, 50]),
    ],
    "signoff": "Mónica Duarte · Directora de Admisiones · 12/01/2026",
}

# ---------------------------------------------------------------- P-26-02 Bodega Cuesta Alta (PDF de la bodega)
B_CUESTA = {
    "kind": "brief_pdf", "client": "R2", "project": "P-26-02", "folder": "Vendimia 2026",
    "file": "Brief Vendimia 2026 - Bodega Cuesta Alta", "when": T(2026, 1, 5, 17, 32), "author": "Ramiro Lucero",
    "font": "serif",
    "lh": {"name": "BODEGA CUESTA ALTA", "sub": "Marketing y Enoturismo · Perdriel, Luján de Cuyo", "code": "Brief MKT-ENO 01/2026",
           "footer": "Bodega Cuesta Alta S.A. · Ruta Provincial 15 km 23,5, Perdriel, Luján de Cuyo, Mendoza (M5509) · cuestaalta.com.ar",
           "color": "#6B1F3A", "mark": "leaf", "line": "#C9A9B4", "head_bg": "#F1E4E8", "first_bg": "#F8F0F2"},
    "title": "Brief: Vendimia 2026",
    "subtitle": "Campaña de cosecha, enoturismo y lanzamiento de Primer Corte",
    "body": [
        ("kv", [("Marca", "Bodega Cuesta Alta · Primer Corte (nuevo)"), ("Proyecto", "Vendimia 2026 (febrero y marzo)"),
                ("Solicita", "Ramiro Lucero, Brand Manager"), ("Con", "Elena Godoy, Jefa de Enoturismo"),
                ("Agencia", "Brote Sur Comunicación, at. Agustina Paz"), ("Fecha", "05/01/2026"),
                ("Reunión de brief", "Jueves 08/01, 10 h, en la bodega"), ("Propuesta", "Miércoles 14/01/2026")]),
        ("h", "1. Dónde estamos"),
        ("p", "La Vendimia 2025 con «Subí a la cosecha» fue la mejor temporada de enoturismo de la bodega: 1.720 visitas en marzo "
              "(+19% contra 2024) y los almuerzos de cosecha agotados tres fines de semana seguidos. Desde abril de 2025 Brote Sur "
              "lleva nuestras redes con el abono mensual."),
        ("p", "Lo que no funcionó: tres de cada cuatro visitas de marzo fueron de turistas y los días de semana quedaron flojos "
              "(71% de ocupación de lunes a viernes). La pauta en Mendoza la sumamos tarde, el 5 de marzo, y no llegó a mover las "
              "reservas de los mendocinos."),
        ("h", "2. Qué hay de nuevo en 2026"),
        ("bl", ["<b>Viernes de cosecha.</b> Además de los sábados, abrimos los viernes de marzo (6, 13, 20 y 27) con cosecha manual "
                "a la mañana y almuerzo bajo la parra. Cupo de 60 personas por viernes.",
                "<b>Primer Corte.</b> Un malbec de cosecha temprana de la parcela 2 de Perdriel, 2.400 botellas numeradas. Se vende "
                "en preventa desde marzo en la bodega, en la tienda online y en 30 vinotecas de Mendoza y CABA.",
                "<b>Reservas online</b> para turnos de viernes y almuerzos, sobre la landing de 2025."]),
        ("h", "3. Objetivos"),
        ("grid", [["Objetivo", "Indicador", "2025", "Meta 2026"],
                  ["Llenar la semana", "Ocupación de lunes a viernes en marzo", "71%", "80%"],
                  ["Público de Mendoza", "Visitas de residentes de Mendoza sobre el total de marzo", "22%", "35%"],
                  ["Primer Corte", "Botellas vendidas al 30/04 (bodega, tienda online y vinotecas)", "—", "2.400"]],
         [40, 78, 20, 28]),
        ("h", "4. A quién le hablamos"),
        ("bl", ["<b>Mendocinos de 28 a 55 años</b> que no visitan bodegas en su propia provincia «porque eso es para turistas». "
                "Gran Mendoza, Luján y Maipú.",
                "<b>Turistas nacionales</b> que ya nos eligen (CABA, Córdoba, Rosario): no hay que perderlos, pero no son el foco.",
                "<b>Vinotecas:</b> necesitan material para explicar Primer Corte en el mostrador."]),
        ("h", "5. Qué queremos decir"),
        ("p", "La cosecha es una fiesta que dura un mes y se puede vivir un viernes cualquiera, sin ser turista. Primer Corte es la "
              "cosecha embotellada: el primer vino del año, numerado a mano."),
        ("bl", ["Tono: cercano, de gente de la bodega. Los protagonistas son la cuadrilla y el equipo, no solo el paisaje.",
                "Mantener el paraguas «Subí a la cosecha» (la gente lo recuerda) y sumar la idea de los viernes.",
                "Mandatorios: logo y tipografías del manual 2023; «Beber con moderación. Prohibida su venta a menores de 18 años» "
                "en todas las piezas con producto."]),
        ("h", "6. Entregables que esperamos"),
        ("bl", ["Concepto de campaña y key visual 2026 dentro de «Subí a la cosecha», con guía de aplicación.",
                "Fotografía: cosecha de Primer Corte, almuerzos y equipo, en la finca de Perdriel (dos jornadas, con viáticos).",
                "Reels: segunda temporada de «Manos de cosecha» (en 2025 fueron 6).",
                "Piezas para redes, para vinotecas y para vía pública en Mendoza capital.",
                "Actualización de la landing de reservas: turnos de viernes, almuerzos con cupo y preventa de Primer Corte.",
                "Material para la bodega: menú del almuerzo, cartelería del recorrido, collarín y tarjeta de cata de Primer Corte. "
                "La impresión la hacemos nosotros con nuestro proveedor."]),
        ("p", "Las publicaciones de la campaña van sobre el calendario del abono; Lucía sigue publicando y moderando."),
        ("h", "7. Pauta"),
        ("p", "Esta vez la pauta en Mendoza la planificamos desde el principio: del 2 al 31 de marzo, con un presupuesto de "
              "referencia de ARS 4.000.000. La compra la agencia y se refactura aparte con el fee habitual del 10%. Pedimos el plan "
              "de medios junto con la propuesta."),
        ("h", "8. Presupuesto"),
        ("grid", [["Concepto", "Referencia (sin IVA)", "Observaciones"],
                  ["Campaña: agencia, fotos, reels, piezas y landing", "Hasta ARS 21.000.000", "Viáticos incluidos"],
                  ["Pauta digital en Mendoza", "ARS 4.000.000", "Más fee del 10%; se factura aparte"],
                  ["Impresión del material de bodega", "—", "La compra la bodega"]], [70, 40, 56]),
        ("p", "Facturación habitual: 50% de anticipo y 50% al cierre; pago a 30 días."),
        ("h", "9. Tiempos"),
        ("grid", [["Hito", "Fecha"],
                  ["Reunión de brief en la bodega", "Jueves 08/01, 10 h"],
                  ["Propuesta de la agencia", "Miércoles 14/01"],
                  ["Aprobación", "Fines de enero"],
                  ["Cosecha de la parcela 2 (fotos)", "Segunda quincena de febrero, según madurez"],
                  ["Salida al aire", "Lunes 23/02"],
                  ["Viernes de cosecha", "Del 06/03 al 27/03"],
                  ["Fiesta Nacional de la Vendimia (acto central)", "Sábado 07/03"],
                  ["Cierre de campaña", "Martes 31/03"]], [110, 56]),
        ("h", "10. Contactos"),
        ("grid", [["Rol", "Nombre", "Contacto"],
                  ["Brief y aprobación final", "Ramiro Lucero, Brand Manager", "ramiro@cuestaalta.com.ar"],
                  ["Enoturismo, almuerzos y reservas", "Elena Godoy, Jefa de Enoturismo", "elena@cuestaalta.com.ar"],
                  ["Primer Corte (fichas técnicas)", "Sofía Arrieta, Enóloga", "sofia@cuestaalta.com.ar"],
                  ["Viñedo y cosecha", "Ramón Quiroga, Jefe de Viñedo", "ramon@cuestaalta.com.ar"],
                  ["Facturas y órdenes de pago", "Administración (Hugo Salcedo)", "administracion@cuestaalta.com.ar"]],
         [56, 58, 52]),
    ],
    "signoff": "Aprobó: Ramiro Lucero · 05/01/2026",
}

# ---------------------------------------------------------------- P-26-03 Grupo Ribera (PDF del grupo)
B_RIBERA = {
    "kind": "brief_pdf", "client": "R3", "project": "P-26-03", "folder": "RIBERA SUR - Lanzamiento",
    "file": "RS_Brief lanzamiento comercial_feb26", "when": T(2026, 2, 13, 12, 18), "author": "Lorena Báez", "font": "sans",
    "lh": {"name": "GRUPO RIBERA", "sub": "Desarrollos inmobiliarios · Comunicación y Marketing", "code": "COM-BR-2026-02 · Ribera Sur",
           "footer": "Grupo Ribera Desarrollos S.A. · Av. de los Lagos 7008, Of. 12, Nordelta, Tigre · gruporibera.com.ar · Confidencial",
           "color": "#1F3A5F", "mark": "bar", "line": "#A7B6C8", "head_bg": "#DDE4EE", "first_bg": "#EEF2F7"},
    "title": "Brief de comunicación: lanzamiento Ribera Sur",
    "subtitle": "Costanera de Quilmes · Preventa de abril a junio de 2026",
    "body": [
        ("kv", [("Proyecto", "Ribera Sur (Quilmes)"), ("Etapa", "Lanzamiento comercial y preventa"),
                ("Solicita", "Lorena Báez, Jefa de Comunicación"),
                ("Participan", "Martín Ocampo (Gerente Comercial) y Paula Iriarte (Dirección de Proyecto)"),
                ("Agencia", "Brote Sur Comunicación, at. Facundo Romero"), ("Fecha", "13/02/2026"),
                ("Reunión de brief", "Jueves 19/02, 10 h, oficinas de Nordelta"), ("Propuesta", "Viernes 27/02")]),
        ("h", "1. El proyecto"),
        ("p", "Ribera Sur es el primer desarrollo del grupo en zona sur. Son 120 unidades de 1 a 4 ambientes en dos edificios de "
              "8 pisos sobre la costanera de Quilmes, en un lote de 4.300 m² frente al río. 64 unidades tienen vista directa al "
              "río; las demás miran al parque interno."),
        ("grid", [["Tipología", "Unidades", "Sup. cubierta", "Vista al río"],
                  ["Monoambiente", "16", "34 a 38 m²", "8"],
                  ["2 ambientes", "44", "48 a 56 m²", "22"],
                  ["3 ambientes", "40", "72 a 84 m²", "22"],
                  ["4 ambientes (dos balcones)", "20", "108 a 126 m²", "12"],
                  ["Total", "120", "", "64"]], [62, 30, 40, 34]),
        ("p", "Amenities: piscina con solárium, SUM con parrillas, gimnasio, bicicletero y cocheras en subsuelo. La obra empieza en "
              "junio de 2026 y la posesión se estima para el primer semestre de 2029. Se compra en pozo, con anticipo y cuotas "
              "en pesos ajustadas por índice CAC."),
        ("h", "2. Antecedentes"),
        ("p", "En Tigre y Nordelta la marca Ribera vende sola: la mayoría de los compradores de Ribera Norte llegó por "
              "recomendación. En Quilmes casi nadie nos conoce. Hay que presentar al grupo, su trayectoria y su forma de entregar, "
              "además del proyecto."),
        ("h", "3. Objetivos comerciales"),
        ("grid", [["Objetivo", "Meta", "Plazo"],
                  ["Unidades reservadas en preventa", "30 (25% del desarrollo)", "30/06/2026"],
                  ["Visitas agendadas a la sala de ventas", "400", "Mayo y junio"],
                  ["Consultas calificadas de zona sur", "2.000", "Abril a junio"]], [80, 50, 36]),
        ("h", "4. Público"),
        ("bl", ["Familias de Quilmes, Bernal, Berazategui, Avellaneda y Lanús que hoy alquilan o viven en casa y buscan su primer "
                "departamento con amenities (2 y 3 ambientes).",
                "Parejas de más de 55 que dejan la casa grande y quieren vista al río, cerca de sus hijos (3 y 4 ambientes).",
                "Pequeños inversores de zona sur y CABA sur, para monoambientes y 2 ambientes en pozo."]),
        ("h", "5. Lo que necesitamos de la agencia"),
        ("nl", ["<b>Identidad de Ribera Sur</b> dentro del sistema de marcas del grupo: logo, paleta, tipografía y un manual breve "
                "para obra y sala.",
                "<b>Concepto de lanzamiento y key visual.</b>",
                "<b>Dirección de arte de los renders</b> (fachadas, amenities e interiores por tipología) y del recorrido 360° del "
                "departamento modelo. Los renders los produce Estudio Vértice 3D, como en Ribera Norte; los contratamos y pagamos "
                "nosotros. Estimamos entre 12 y 14.",
                "<b>Fotos y video con dron</b> del lote y de las vistas a la altura de los pisos 3, 5 y 8 (piloto con habilitación "
                "de ANAC).",
                "<b>Landing</b> con las 120 unidades por vista y ambientes, planos y agenda de visitas a la sala.",
                "<b>Sala de ventas:</b> gráfica de vidrieras, tótems, señalética y maqueta. La impresión y el montaje los contrata "
                "Ribera; necesitamos los archivos y la supervisión.",
                "<b>Gráfica de obra:</b> cartel de obra y vallado sobre la costanera.",
                "<b>Video de sala</b> de 90 segundos para las pantallas.",
                "<b>Reels y piezas</b> para redes, pauta y mailing a la base de interesados.",
                "<b>Brochure</b> digital e impreso."]),
        ("h", "6. Pauta digital"),
        ("p", "Como en Ribera Norte, la pauta se planifica y se factura aparte: la agencia compra y refactura con un fee del 10% "
              "sobre la inversión. Pensamos en dos momentos: la apertura de la sala (fines de abril) y un empujón de preventa a "
              "fines de mayo. El monto se define con el plan de medios, una vez aprobada la propuesta."),
        ("h", "7. Fechas"),
        ("grid", [["Hito", "Fecha"],
                  ["Reunión de brief", "Jueves 19/02, 10 h, Nordelta"],
                  ["Propuesta de la agencia", "Viernes 27/02"],
                  ["Aprobación y orden de compra", "Primera quincena de marzo"],
                  ["Landing y primera tanda de pauta", "Segunda quincena de abril"],
                  ["Apertura de la sala de ventas en el lote", "Sábado 02/05"],
                  ["Cierre de la etapa de lanzamiento", "Viernes 29/05"],
                  ["Inicio de obra", "Junio de 2026"]], [110, 56]),
        ("h", "8. Presupuesto y condiciones"),
        ("bl", ["Pedimos la propuesta abierta por entregable: el directorio aprueba por partidas y puede pedir recortes.",
                "Las compras de más de ARS 15 millones requieren orden de compra de Compras (Gisela Ferro). Se factura contra OC.",
                "Pago a 35 días de la fecha de factura.",
                "Los renders de Estudio Vértice 3D y la pauta no forman parte del presupuesto de la agencia."]),
        ("h", "9. Equipo de Ribera"),
        ("grid", [["Rol", "Nombre", "Contacto"],
                  ["Brief, aprobaciones y comunicación", "Lorena Báez, Jefa de Comunicación", "lorena@gruporibera.com.ar"],
                  ["Metas, precios y sala de ventas", "Martín Ocampo, Gerente Comercial", "mocampo@gruporibera.com.ar"],
                  ["Planos, obra y renders", "Paula Iriarte, Dirección de Proyecto", "piriarte@gruporibera.com.ar"],
                  ["Órdenes de compra", "Gisela Ferro, Compras", "compras@gruporibera.com.ar"],
                  ["Renders (proveedor de Ribera)", "Estudio Vértice 3D, Arq. Diego Lamas", "por intermedio de Paula"]],
         [54, 62, 50]),
    ],
    "signoff": "Lorena Báez · Jefa de Comunicación · 13/02/2026",
}

# ---------------------------------------------------------------- P-26-04 Estudio Ferrari (brief interno)
B_FERRARI = {
    "kind": "brief_gdoc", "client": "P4", "project": "P-26-04", "folder": "Identidad + web 2026",
    "file": "Brief interno Estudio Ferrari", "when": T(2026, 3, 16, 9, 48), "author": "bs05",
    "title": "Brief interno · Estudio Ferrari & Asociados", "subtitle": "Identidad y sitio web",
    "meta": [("Cliente", "Estudio Ferrari & Asociados S.C. (contadores) · Tucumán 1455, piso 8 B, CABA"),
             ("Contacto", "Laura Ferrari, socia · laura@estudioferrari.com.ar"),
             ("Reunión", "Viernes 13/3/2026 en el estudio, 1 h 20 min. Laura Ferrari y Martín Abal (socio, impuestos). "
                         "Por Brote Sur: Julieta y Rocío."),
             ("Cómo llegó", "Por recomendación de un cliente del estudio que vio el sitio de Café Alfaro"),
             ("Cuenta", "Julieta Sosa"), ("Propuesta", "Jueves 19/3")],
    "body": [
        ("h", "Quiénes son"),
        ("p", "Estudio contable fundado en 1984 por Héctor Ferrari, el padre de Laura. Hoy lo dirigen tres socios: Laura Ferrari "
              "(contabilidad y societario), Martín Abal (impuestos) y Graciela Peña (sueldos). Son 22 personas y tienen unas 180 "
              "pymes y profesionales como clientes, la mayoría de CABA y zona norte."),
        ("h", "Qué nos contaron"),
        ("bl", ["El logo es un monograma «EF» de los noventa que en pantalla no se lee. Cada área arma sus informes en su propio "
                "Word: hay por lo menos cuatro versiones del membrete dando vueltas.",
                "El sitio es una página única de 2014, sin servicios y con un formulario que manda los mails a una casilla que "
                "nadie mira.",
                "Laura: «En las reuniones con empresas jóvenes parecemos más viejos de lo que somos». En 2025 perdieron dos clientes "
                "nuevos que eligieron estudios «más digitales».",
                "Martín quiere publicar el calendario de vencimientos todos los meses. Hoy lo manda por mail en un PDF que arma a mano.",
                "Quieren estrenar la marca antes de los vencimientos de ganancias y bienes personales de junio, cuando más clientes "
                "los contactan."]),
        ("h", "Lo que no quieren"),
        ("bl", ["Una «marca de agencia»: nada de colores estridentes ni ilustraciones. Sobrio y legible, que funcione en un "
                "informe impreso en blanco y negro.",
                "Un manual de 60 páginas que nadie va a leer. Prefieren plantillas listas para usar.",
                "Fotos de estudio con todo el equipo: por ahora no (dos socios no quieren aparecer). Las fotos para «El estudio» "
                "las ponen ellos."]),
        ("h", "Alcance a cotizar"),
        ("grid", [["Bloque", "Detalle", "Quién"],
                  ["Identidad", "Dos rutas (evolución del monograma y una nueva), paleta, tipografías con alternativa gratuita "
                                "para Word, guía de 12 páginas", "Rocío / Ignacio"],
                  ["Aplicaciones", "Tarjetas, hoja membretada y sobre; firma de mail para 22 personas", "Ignacio"],
                  ["Plantillas", "Informe mensual al cliente (Word) y presentación, con ejemplos armados", "Ignacio"],
                  ["Sitio", "5 secciones: Inicio, Servicios, El estudio, Novedades (vencimientos) y Contacto; CMS simple",
                   "Emiliano (UX) y Victoria (desarrollo)"],
                  ["Textos", "Textos del sitio y preguntas frecuentes por servicio", "Santiago"]], [26, 100, 40]),
        ("h", "Pendientes y riesgos"),
        ("bl", ["El dominio está a nombre de un ex empleado de sistemas. Laura lo está recuperando; sin eso no podemos migrar.",
                "Hosting: lo contratan ellos. Recomendarles uno con copias de seguridad diarias.",
                "Impresión de papelería: la hace el estudio con su imprenta de siempre (no cotizamos).",
                "Servicios: Santiago escribe los textos con una entrevista de 30 minutos con cada socio."]),
        ("h", "Próximos pasos"),
        ("nl", ["Propuesta el jueves 19/3 (Julieta). Plazo objetivo: 10 semanas, con entrega a mediados de junio.",
                "Si aprueban la primera semana de abril, relevamiento de 90 minutos con los tres socios en el estudio.",
                "Rocío arma un moodboard de estudios profesionales sobrios para la presentación de rutas."]),
    ],
}

# ---------------------------------------------------------------- P-26-05 Turismo Glaciar (brief interno)
B_GLACIAR = {
    "kind": "brief_gdoc", "client": "P5", "project": "P-26-05", "folder": "Invierno 2026",
    "file": "brief invierno 2026 TG (reunion 24-3)", "when": T(2026, 3, 25, 11, 5), "author": "bs07",
    "title": "Brief · Turismo Glaciar · Invierno 2026",
    "subtitle": "Notas de la reunión de balance y pedido para la temporada",
    "meta": [("Cliente", "Turismo Glaciar S.R.L. · Av. del Libertador 1215, El Calafate"),
             ("Reunión", "Martes 24/3/2026 (feriado acá; Facundo Ibáñez no tenía otro hueco antes de Semana Santa), "
                         "videollamada de 50 min. Facundo Ibáñez (socio gerente) y Lorena Vidal (ventas y agencias). "
                         "Por Brote Sur: Facundo Romero y Nicolás Herrera."),
             ("Antecedente", "Campaña de invierno 2025 «El glaciar en silencio» y kit para agencias"),
             ("Cuenta", "Facundo Romero"), ("Propuesta", "Lunes 30/3")],
    "body": [
        ("h", "Balance del invierno 2025"),
        ("bl", ["Cerraron el invierno con 29% más pasajeros que 2024. Facundo Ibáñez lo atribuye a la campaña y al kit de agencias.",
                "El kit lo usaron 46 agencias y operadores (Lorena tiene el detalle). Pidieron más piezas editables y tarifas en reales.",
                "Las fotos de 2025 se siguen usando y están bien. Los reels ya los vio todo el mundo: hacen falta nuevos.",
                "Lo que no anduvo: los reels sin subtítulos rindieron poco en Brasil."]),
        ("h", "Qué cambia en 2026"),
        ("bl", ["<b>Combo de tres excursiones en tres días:</b> navegación frente a las paredes del glaciar, pasarelas con nieve y "
                "un día de estancia con cabalgata y cordero. Precio en pesos y en reales.",
                "<b>Mercado brasileño:</b> Lorena va al workshop con agencias de São Paulo y Porto Alegre que se hace en Buenos "
                "Aires a fines de mayo. Quieren llegar con el material listo.",
                "El foco está en video y en el kit para agencias; fotos nuevas, solo las necesarias."]),
        ("h", "Objetivos (los que dijo Facundo Ibáñez)"),
        ("grid", [["Objetivo", "Meta"], ["Combos vendidos entre junio y septiembre", "600"],
                  ["Pasajeros de Brasil sobre el total del invierno", "Del 6% al 12%"],
                  ["Pasajeros de invierno contra 2025", "+15%"]], [110, 56]),
        ("h", "Qué piden"),
        ("bl", ["Actualizar el concepto «El glaciar en silencio» para el combo.",
                "Reels nuevos, uno por momento del combo, con subtítulos en español, portugués e inglés.",
                "Piezas para redes y banners para la web, en español y portugués.",
                "Kit bilingüe para agencias: piezas editables, flyer de tarifas del combo y una presentación para vendedores.",
                "Viaje a El Calafate con la primera nieve (fines de abril). Ellos resuelven alojamiento, traslados y el permiso de "
                "filmación del Parque Nacional."]),
        ("h", "Ideas que salieron en la llamada"),
        ("bl", ["Nicolás: grabar con poco texto y mucho sonido ambiente (hielo, viento, cascos) para que funcione en los tres idiomas.",
                "Lorena: los operadores brasileños quieren ver «cómo es el día» en un minuto, no fotos sueltas.",
                "Facundo Ibáñez va a estar en Buenos Aires a fines de mayo por el workshop. Se ofreció a grabar algo para los "
                "vendedores de agencias si sirve."]),
        ("h", "Para la propuesta"),
        ("bl", ["Plazo: todo entregado el miércoles 10/6, antes de la temporada.",
                "Equipo de viaje: 3 personas durante 4 días (fotografía, video y dirección de arte).",
                "Presupuesto: Facundo Ibáñez habló de «algo parecido a lo del año pasado, ajustado». No dio número.",
                "Mandar el lunes 30/3; comentarios antes del viernes 10/4."]),
    ],
}

# ---------------------------------------------------------------- Northfield (USA): two briefs in English
NF_LH = {"name": "NORTHFIELD OUTDOOR CO.", "sub": "Brand Creative · Denver, Colorado",
         "footer": "Northfield Outdoor Co. · 1650 Wynkoop St, Suite 300, Denver, CO 80202 · Confidential: for agency use only",
         "color": "#2E4A3B", "mark": "circle", "line": "#A9B8AE", "head_bg": "#E1E8E3", "first_bg": "#EFF3F0"}
NF_CONTACTS = ("grid", [["Role", "Name", "Email"],
                        ["Brief owner, final approval", "Megan Holloway, Creative Director", "megan@northfieldoutdoor.com"],
                        ["Social calendar and paid", "Tyler Brandt, Senior Social Media Manager", "tyler@northfieldoutdoor.com"],
                        ["Ambassadors and creators", "Jordan Ellis, Community Manager", "jordan@northfieldoutdoor.com"],
                        ["Email", "Hannah Price, CRM & Email Lead", "hannah@northfieldoutdoor.com"],
                        ["Invoices and payments", "Accounts Payable", "ap@northfieldoutdoor.com"]], [50, 66, 50])

B_NF_SUMMER = {
    "kind": "brief_pdf", "client": "X1", "project": "P-26-06", "folder": "2026 Summer social",
    "file": "NF_SU26_Agency brief_BroteSur", "when": T(2026, 3, 17, 16, 20), "author": "Megan Holloway", "font": "sans",
    "creator": "Microsoft® Word for Microsoft 365", "page_numbers": "Page {p} of {n}",
    "lh": dict(NF_LH, code="SU26 · Social agency brief · v2"),
    "title": "Agency brief: Summer 2026 social content",
    "subtitle": "Summer collection launch · Monday, June 1, 2026",
    "body": [
        ("kv", [("Brand", "Northfield Outdoor"), ("Campaign", "Summer 2026 collection launch (SU26)"),
                ("Brief owner", "Megan Holloway, Creative Director"), ("Agency", "Brote Sur (Buenos Aires), attn. Julieta Sosa"),
                ("Date", "March 17, 2026"), ("Briefing call", "Thursday, March 19, 10am MT / 1pm Buenos Aires"),
                ("Proposal due", "Friday, March 27")]),
        ("h", "1. Background"),
        ("p", "Summer 2026 is our biggest launch of the year. The collection drops on Monday, June 1 on our site, in our three "
              "Colorado stores and at 140 specialty retailers. It includes the new lightweight daypacks (18L and 24L), the sun "
              "hoodie in five colorways and our first trail-running line, Switchback: shoes, a hydration vest and shorts."),
        ("p", "Holiday 2025 was our first season with Brote Sur: 60 stills, 8 reels and 8 email sends, delivered on November 14 "
              "and live from November 20 to December 22. We want the same way of working for summer: one look across feed, "
              "stories, reels and paid social, produced remotely by your team."),
        ("h", "2. What we learned from Holiday 2025"),
        ("bl", ["Reels did the heavy lifting: 8 of the 68 assets brought most of the season's reach.",
                "Carousels organized by trip got the most saves; product grids got the fewest.",
                "Resizes slowed everyone down. This time we want assets designed for 9:16 first.",
                "One consolidated round of comments per week from Megan worked better than comments from five people."]),
        ("h", "3. Objectives"),
        ("nl", ["Launch Summer 2026 with one recognizable look on every social placement, organic and paid.",
                "Get our 25 ambassadors and creators posting on-brand content in the first two weeks of June.",
                "Have every asset approved and delivered by Friday, May 29."]),
        ("h", "4. Audience"),
        ("p", "Active adults 25–44 in the Mountain West and the Pacific Northwest who hike, trail-run and camp on weekends. They "
              "follow athletes and local creators more than brands, and they buy gear that lasts. Secondary: parents buying for "
              "family trips."),
        ("h", "5. What we need"),
        ("grid", [["Deliverable", "Details", "Est. qty"],
                  ["Summer look", "Key frames, type and color grade for the season", "—"],
                  ["Feed posts", "Product and lifestyle, from our photography", "~18"],
                  ["Carousels", "Trip-based: day hike, first trail run, lake weekend, desert overnight", "4"],
                  ["Stories", "Launch countdown, collection links, ambassador reposts", "~24"],
                  ["Reels", "15–30 s, edited from the April footage", "6"],
                  ["Creator kit", "Templates, LUT, type and filming prompts for 25 ambassadors, with a one-page guide", "1"],
                  ["Email headers", "Launch sequence (Hannah's team builds the emails)", "4"],
                  ["Paid social", "Resizes and variants of the hero assets: 9:16, 4:5 and 1:1", "as needed"]], [34, 106, 26]),
        ("h", "6. Footage and assets we provide"),
        ("bl", ["Lifestyle footage from our April shoots in Moab (April 6–9) and on the Front Range (April 15–16), shared "
                "through our asset portal by April 24.",
                "Product photography on white for every SU26 style, with final names and colorways.",
                "Brand guidelines 2025, fonts and tracks from our licensed music library."]),
        ("h", "7. Mandatories"),
        ("bl", ["Product names exactly as in the SU26 line sheet. Switchback is always one word.",
                "No AI-generated people or product images.",
                "Captions on every video; music only from our licensed library.",
                "Ambassador content follows our disclosure guidelines (#NorthfieldPartner)."]),
        ("h", "8. Timeline"),
        ("grid", [["Milestone", "Date"], ["Briefing call", "Thu, March 19"],
                  ["Ambassador program walkthrough (Jordan)", "Tue, March 24"], ["Agency proposal", "Fri, March 27"],
                  ["Feedback and approval", "By Fri, April 10"], ["Footage handoff", "By Fri, April 24"],
                  ["First round of assets", "Week of May 4"], ["Final files", "Fri, May 29"],
                  ["Collection launch", "Mon, June 1"]], [110, 56]),
        ("h", "9. Budget and terms"),
        ("bl", ["Budget: up to USD 16,000, fixed fee, including two rounds of revisions per asset.",
                "Same terms as Holiday 2025 under our master services agreement: one invoice on delivery, net 45, wire transfer."]),
        ("h", "10. Contacts"),
        NF_CONTACTS,
    ],
    "signoff": "Approved: Megan Holloway · 03/17/2026",
}

B_NF_HOLIDAY = {
    "kind": "brief_pdf", "client": "X1", "project": "P-26-15", "folder": "Holiday 2026",
    "file": "Northfield Holiday 2026 - creative brief", "when": T(2026, 9, 8, 14, 5), "author": "Megan Holloway", "font": "sans",
    "creator": "Microsoft® Word for Microsoft 365", "page_numbers": "Page {p} of {n}",
    "lh": dict(NF_LH, code="HO26 · Social agency brief · v1"),
    "title": "Agency brief: Holiday 2026",
    "subtitle": "Black Friday drop on November 27 · last ship date December 21",
    "body": [
        ("kv", [("Brand", "Northfield Outdoor"), ("Campaign", "Holiday 2026 (HO26)"),
                ("Brief owner", "Megan Holloway, Creative Director"), ("Agency", "Brote Sur (Buenos Aires), attn. Julieta Sosa"),
                ("Date", "September 8, 2026"), ("Debrief and briefing call", "Thursday, September 10, 10am MT / 1pm Buenos Aires"),
                ("Proposal due", "Wednesday, September 16")]),
        ("h", "1. Background"),
        ("p", "Holiday 2026 runs from the Black Friday drop on Friday, November 27 to the last ship date for Christmas, Monday, "
              "December 21. It is our second holiday season with Brote Sur and the third project together after Holiday 2025 and "
              "Summer 2026."),
        ("p", "We want to build on the 2025 system, the wrapping motif and the gift guide organized by trip, rather than start "
              "over. This year email stays in-house: Hannah's team designs and builds every send, so the agency scope is social, "
              "reels and gift-guide assets."),
        ("h", "2. What we learned this year"),
        ("bl", ["Holiday 2025: 68 assets were too many. The trip carousels and the reels did the work; product grids did not.",
                "Summer 2026: designing 9:16 first cut the resize work in half and the creator kit kept ambassador posts on brand.",
                "Weekly consolidated feedback from Megan stays. Tyler joins the Tuesday call for paid."]),
        ("h", "3. Objectives"),
        ("nl", ["Fewer, better assets: around 45, with more weight on reels and trip carousels.",
                "A gift guide by trip: four trips, each linked to a shoppable collection on our site.",
                "Everything approved and delivered by Friday, November 20, a week before the drop."]),
        ("h", "4. The four trips"),
        ("grid", [["Trip", "Hero products", "Notes"],
                  ["First snow hike", "Insulated jacket, microspikes, thermos, merino base layer", "The 2025 favorite comes back"],
                  ["Weekend at the hut", "Down booties, 30L pack, headlamp, camp blanket", "Cabin nights"],
                  ["Dawn patrol", "Shell, gloves, Switchback hydration vest", "Early laps before work"],
                  ["Little explorers", "Kids' line and family gear", "New for 2026"]], [38, 80, 48]),
        ("h", "5. What we need"),
        ("grid", [["Deliverable", "Details", "Est. qty"],
                  ["Holiday 2026 look", "Wrapping motif and trip system, updated for 2026", "—"],
                  ["Trip carousels", "One per trip, each linked to its collection; web modules for the gift-guide page", "4"],
                  ["Feed posts", "Product and lifestyle, from our photography", "~16"],
                  ["Stories", "Countdown, last ship date and gift-guide links", "~20"],
                  ["Reels", "15–30 s, from the Breckenridge footage", "6"],
                  ["Paid social", "Resizes and variants, 9:16 first", "as needed"],
                  ["Final files", "Open files, export presets and usage notes", "—"]], [34, 106, 26]),
        ("h", "6. Footage and assets we provide"),
        ("bl", ["Footage and stills from our October shoot in Breckenridge (October 5–8), shared by October 16.",
                "Product list with final names, prices and the collection links for each trip.",
                "The Holiday 2025 open files you delivered last year."]),
        ("h", "7. Timeline"),
        ("grid", [["Milestone", "Date"], ["Debrief and briefing call", "Thu, September 10"],
                  ["Scope confirmation (Megan)", "Mon, September 14"], ["Agency proposal", "Wed, September 16"],
                  ["Approval", "By Fri, September 25"], ["Breckenridge shoot", "October 5–8"],
                  ["Footage handoff", "By Fri, October 16"], ["Final files", "Fri, November 20"],
                  ["Black Friday drop", "Fri, November 27"], ["Last ship date", "Mon, December 21"]], [110, 56]),
        ("h", "8. Budget and terms"),
        ("bl", ["We are planning around USD 14,000 in agency fees this season (Summer was USD 16,000 with email headers and the "
                "creator kit, which are not needed now).",
                "Same terms under our master services agreement: one invoice on delivery, net 45, wire transfer."]),
        ("h", "9. Contacts"),
        NF_CONTACTS,
    ],
    "signoff": "Approved: Megan Holloway · 09/08/2026",
}

# ---------------------------------------------------------------- P-26-07 Martín Echeverría (brief interno)
B_ECHEVERRIA = {
    "kind": "brief_gdoc", "client": "P11", "project": "P-26-07", "folder": "Fotos + kit redes",
    "file": "Brief Martín E. - marca personal", "when": T(2026, 4, 8, 9, 40), "author": "bs07",
    "title": "Brief · Martín Echeverría (marca personal)",
    "subtitle": "Cliente particular · sesión de fotos y kit para redes",
    "meta": [("Cliente", "Martín Echeverría · coach deportivo · monotributista (factura B)"),
             ("Contacto", "martin.echeverria.coach@gmail.com · por WhatsApp"),
             ("Charla", "Martes 7/4/2026, café en Plaza Güemes, 45 min. Facundo Romero."),
             ("Cómo llegó", "Lo recomendó Lucía Morales, que corre en su grupo de los sábados"),
             ("Presupuesto", "Viernes 10/4 (Facundo)")],
    "body": [
        ("h", "Quién es"),
        ("p", "Martín tiene 36 años, es profesor de educación física y coach de running. Coordina dos grupos de running en los "
              "Bosques de Palermo (martes y jueves a las 7, sábados a las 8:30; unas 60 personas en total) y da clases de "
              "entrenamiento funcional en un gimnasio de Colegiales. También arma planes a distancia para corredores de 10 y 21 km."),
        ("h", "Qué quiere"),
        ("bl", ["Que su Instagram (3.400 seguidores) muestre lo que hace de verdad: los grupos, los entrenamientos, la gente. Hoy "
                "son fotos sueltas del celular, cada una con un filtro distinto.",
                "Verse profesional para vender planes a empresas (running corporativo): tiene reuniones con dos empresas de "
                "Palermo en junio.",
                "Publicar él solo desde el celular, sin depender de un diseñador."]),
        ("h", "Lo que vamos a cotizar"),
        ("grid", [["Qué", "Detalle"],
                  ["Sesión de fotos", "Media jornada (4 h) en los Bosques y en el gimnasio de Colegiales; 25 fotos editadas"],
                  ["Retoque", "Color, piel y limpieza de fondo de las 25 elegidas"],
                  ["Kit de plantillas", "6 posteos, 4 historias y 3 carruseles, editables en la app de diseño que usa en el celular"],
                  ["Bio y destacados", "Texto de bio y 6 portadas de historias destacadas con íconos ilustrados"],
                  ["Guía de uso", "PDF corto y una videollamada de 30 min para probar el kit"]], [36, 130]),
        ("h", "Notas"),
        ("bl", ["Colores: su grupo corre con remera naranja («Martín Echeverría Running»). Quiere mantener el naranja.",
                "Fotos con alumnos: hay que pedir autorización de imagen a cada uno. Se encarga Martín.",
                "Sesión: según el clima, dentro de las dos semanas de la confirmación. Mejor un sábado temprano, con el grupo.",
                "Pago: prefiere dos pagos (50 y 50). Como es monotributista va con factura B y el importe con IVA es el final: "
                "aclararlo en el presupuesto.",
                "Gestión mensual de redes: no por ahora. Si le va bien con el kit, volvemos a hablar en agosto."]),
        ("h", "Equipo"),
        ("p", "Fotografía: Matías Ferrán (freelance). Dirección de arte: Rocío. Kit y portadas: Camila; íconos de destacados: "
              "Tomás Ponce. Bio: Belén Álvarez (Santiago está con Ribera Sur)."),
    ],
}

# ---------------------------------------------------------------- P-26-08 Kunan Tech (Word de Kunan)
B_KUNAN = {
    "kind": "brief_docx", "client": "P9", "project": "P-26-08", "folder": "App launch 2026",
    "file": "Kunan_Brief agencia_lanzamiento app v1.2", "when": T(2026, 5, 7, 19, 12), "author": "Sofía Arguello",
    "docx_font": "Arial", "revision": 7, "edit_hours": 6,
    "lh": {"name": "kunan", "sub": "Kunan Tech S.A.S. · Producto", "code": "Brief de agencia · v1.2 · Confidencial",
           "footer": "Kunan Tech S.A.S. · Av. Hipólito Yrigoyen 146, piso 9, Córdoba · kunan.tech · No compartir fuera del equipo de la agencia",
           "color": "#4B2BB5", "head_bg": "#E4DEF7", "first_bg": "#F1EEFB"},
    "title": "Brief: lanzamiento de la app",
    "subtitle": "Marca de producto, sistema visual y campaña · segundo semestre de 2026",
    "body": [
        ("kv", [("Empresa", "Kunan Tech S.A.S. (Córdoba)"),
                ("Producto", "App para monotributistas y pequeños comercios (nombre en trámite; interno: «Proyecto Alcancía»)"),
                ("Autora", "Sofía Arguello, Product Lead"), ("Aprueban", "Ezequiel Barros (CEO) y Bruno Salvatierra (CFO)"),
                ("Fecha", "07/05/2026 (v1.2)"), ("Reunión de arranque", "Martes 12/05, 11 h, en nuestras oficinas"),
                ("Propuesta", "Hasta el lunes 18/05")]),
        ("h", "1. Quiénes somos"),
        ("p", "Kunan nació en Córdoba en 2022 con Kunan Cobros, una plataforma web de cobranzas para pymes: links de pago, "
              "recordatorios automáticos y conciliación con el banco. Hoy la usan 1.820 comercios de Córdoba, Rosario y Mendoza, "
              "y somos 34 personas."),
        ("h", "2. El producto"),
        ("p", "En el segundo semestre lanzamos una app para monotributistas y pequeños comercios que hoy cobran por transferencia "
              "y anotan en un cuaderno. La app permite:"),
        ("bl", ["Cobrar con QR y con link de pago, desde el celular.",
                "Separar automáticamente, en cada cobro, lo que corresponde a monotributo e Ingresos Brutos, en una subcuenta que "
                "no se muestra como saldo disponible.",
                "Ver lo que queda «libre» después de impuestos y recibir el aviso de vencimiento del monotributo con el monto ya "
                "apartado."]),
        ("p", "La beta está abierta en Córdoba desde febrero con un grupo cerrado de usuarios: almacenes, peluquerías, "
              "kinesiólogos y profesores particulares. Las métricas de la beta las compartimos después de firmar el acuerdo de "
              "confidencialidad."),
        ("h", "3. Qué necesitamos"),
        ("nl", ["<b>Marca de producto.</b> Logo, paleta, tipografía e íconos. Tiene que convivir con Kunan Cobros, pero no "
                "parecer «un sistema para contadores».",
                "<b>Sistema visual de la app.</b> Un UI kit que implementa nuestro equipo de producto: componentes, ilustraciones "
                "(bienvenida, estados vacíos, primer cobro), íconos y pantallas clave. Los archivos tienen que quedar en la app de "
                "diseño que usa el equipo.",
                "<b>Campaña de lanzamiento.</b> Concepto, key visual, fotos con usuarios reales de la beta, reels y piezas para "
                "redes, para las tiendas de apps y para los comercios de Kunan Cobros.",
                "<b>Fichas de tiendas.</b> Ícono, capturas y textos para las dos tiendas."]),
        ("h", "4. Objetivos del lanzamiento"),
        ("grid", [["Objetivo", "Meta"], ["Descargas en los primeros 90 días", "25.000"],
                  ["Usuarios que cobran al menos una vez en sus primeros 30 días", "40%"],
                  ["Comercios de Kunan Cobros que usan la app antes de fin de año", "30%"]], [120, 46]),
        ("h", "5. A quién le hablamos"),
        ("bl", ["Monotributistas de las categorías más bajas que cobran por transferencia: oficios, profesiones y comercios de barrio.",
                "Los 1.820 comercios de Kunan Cobros, que ya confían en nosotros.",
                "Plazas: Córdoba, Rosario y Mendoza primero; AMBA en 2027."]),
        ("h", "6. Lo que no queremos"),
        ("bl", ["Promesas que no podemos cumplir: la app no liquida impuestos ni reemplaza al contador.",
                "Lenguaje de banco o de fintech grande («potenciá tus finanzas»). Hablamos como el almacenero.",
                "Imágenes de stock."]),
        ("h", "7. Fechas"),
        ("grid", [["Hito", "Fecha"], ["Reunión de arranque en Córdoba", "Martes 12/05"], ["Propuesta de la agencia", "Lunes 18/05"],
                  ["Decisión del directorio", "Fines de mayo"], ["Kick-off con producto y marketing", "Primera semana de junio"],
                  ["UI kit listo para desarrollo", "Fines de julio"], ["Lanzamiento en tiendas", "Martes 08/09"]], [110, 56]),
        ("h", "8. Presupuesto y condiciones"),
        ("bl", ["El monto lo define el directorio con la propuesta. Bruno Salvatierra (CFO) es el interlocutor para presupuesto, "
                "órdenes de compra y facturación.",
                "Antes del kick-off firmamos nuestro acuerdo de confidencialidad (modelo Kunan).",
                "La pauta en redes y tiendas la decidimos más adelante. El desarrollo de la app y de la landing lo hace nuestro equipo.",
                "Pago a 20 días de la fecha de factura."]),
        ("h", "9. Contactos"),
        ("grid", [["Rol", "Nombre", "Mail"], ["Producto, brief y UI kit", "Sofía Arguello, Product Lead", "sofia@kunan.tech"],
                  ["Presupuesto, contrato y pagos", "Bruno Salvatierra, CFO", "bruno@kunan.tech"],
                  ["Dirección", "Ezequiel Barros, CEO y cofundador", "ezequiel@kunan.tech"],
                  ["Comunidad y redes", "Agustín Molina, Growth", "agustin@kunan.tech"]], [50, 64, 52]),
    ],
    "signoff": "Sofía Arguello · Product Lead · 07/05/2026",
}

# ---------------------------------------------------------------- P-26-10 Coop. La Unión (Word de la cooperativa)
B_UNION = {
    "kind": "brief_docx", "client": "P3", "project": "P-26-10", "folder": "Memoria 2025",
    "file": "Pedido de presupuesto - Memoria y Balance 2025", "when": T(2026, 5, 4, 12, 25), "author": "Ernesto Bianchi",
    "docx_font": "Times New Roman", "revision": 3, "edit_hours": 2,
    "lh": {"name": "COOPERATIVA AGRÍCOLA LA UNIÓN LTDA.", "sub": "Gerencia Administrativa", "code": "Matrícula INAES N° 4.817",
           "footer": "Av. Colón 1150 · (B2700) Pergamino · Buenos Aires · Tel. (02477) 42-3318 · coopnlaunion.com.ar",
           "color": "#2E6B30", "head_bg": "#DDEBDD", "first_bg": "#EEF5EE"},
    "title": "Pedido de presupuesto: Memoria y Balance 2025",
    "subtitle": "Edición institucional para la Jornada Anual de Asociados",
    "body": [
        ("p", "Pergamino, 4 de mayo de 2026"),
        ("p", "Señores<br/>Brote Sur Comunicación S.R.L.<br/>At. Agustina Paz"),
        ("p", "De nuestra consideración:"),
        ("p", "Como el año pasado, les pedimos presupuesto para el diseño de la edición institucional de la Memoria y Balance del "
              "ejercicio 2025, que presentamos en la Jornada Anual de Asociados. Les detallamos lo que necesitamos para "
              "conversarlo el jueves 7 en la cooperativa."),
        ("h", "1. Datos de la edición"),
        ("kv", [("Ejercicio", "N° 68, cerrado el 31/12/2025 (aprobado por la Asamblea del 24/04/2026)"),
                ("Presentación", "Jornada Anual de Asociados, viernes 7 de agosto de 2026, Pergamino"),
                ("Páginas", "Unas 60 (la edición 2024 tuvo 58), más una sección nueva"),
                ("Formato", "21 × 27 cm, como la edición 2024"),
                ("Base", "Grilla, tipografías e infografías de la edición 2024")]),
        ("h", "2. Lo que nos dejó la edición 2024"),
        ("bl", ["Las infografías fueron lo más leído; varias sucursales las imprimieron como afiche.",
                "El PDF que mandamos por mail se abrió poco desde el celular. Los asociados piden algo que se lea sin descargar.",
                "Los bancos pidieron los estados contables también en planilla."]),
        ("h", "3. Contenido del ejercicio 2025"),
        ("grid", [["Sección", "Novedades 2025", "Págs."],
                  ["Tapa y mensaje del Consejo", "Foto nueva de la Jornada de Campo de noviembre", "4"],
                  ["La cooperativa en números", "Mismas infografías, actualizadas", "6"],
                  ["Acopio y comercialización", "Campaña 2024/25", "8"],
                  ["Insumos y servicios", "Nuevo depósito de agroquímicos de Rojas", "6"],
                  ["Asociados y comunidad", "Sin cambios", "6"],
                  ["Gestión y personas", "Sin cambios", "4"],
                  ["Estados contables", "Mismo diseño de tablas", "20"],
                  ["Anexos e informes", "Informe del Síndico y del Auditor", "6"]], [56, 90, 20]),
        ("h", "4. Sección nueva: Sustentabilidad y comunidad"),
        ("p", "El Consejo pidió sumar unas 4 páginas sobre certificaciones (las piden los compradores de granos), buenas prácticas "
              "agrícolas, el programa de recupero de envases de fitosanitarios y las acciones con escuelas rurales del partido."),
        ("h", "5. Versión web"),
        ("p", "Queremos cotizar una versión que se lea desde el celular dentro de nuestro sitio, con los indicadores principales y "
              "la memoria completa para descargar. Los estados contables, además, en planilla. El sitio lo administra un "
              "proveedor local, que da los accesos."),
        ("h", "6. Impresión"),
        ("p", "Este año la impresión la cotizamos aparte: 250 ejemplares de la memoria y 250 separatas de estados contables. Si "
              "ustedes trabajan con una imprenta, pásennos también ese precio; si no, la cotiza nuestra imprenta de Pergamino."),
        ("h", "7. Plazos"),
        ("bl", ["Textos y cifras: los entregan la Gerencia y el estudio contable hasta el viernes 26 de junio.",
                "Corrección del Consejo: primera quincena de julio.",
                "Archivos finales: antes del 24 de julio, para imprimir con tiempo."]),
        ("h", "8. Condiciones"),
        ("bl", ["Facturación a Cooperativa Agrícola La Unión Ltda., CUIT 30-36720253-6, IVA responsable inscripto.",
                "Pago a 30 días por transferencia.",
                "Les pedimos el presupuesto antes del 15 de mayo para tratarlo en la reunión de Consejo del martes 19."]),
        ("p", "Sin otro particular, los saludamos atentamente."),
    ],
    "signoff": "Ernesto Bianchi<br/>Gerente Administrativo",
}

# ---------------------------------------------------------------- P-26-11 Mar Abierto (Word, castellano de España)
B_MARABIERTO = {
    "kind": "brief_docx", "client": "X2", "project": "P-26-11", "folder": "Obra Abierta - kit app",
    "file": "Brief kit de marca Obra Abierta", "when": T(2026, 6, 1, 10, 47), "author": "Pau Benlloch",
    "docx_font": "Arial", "revision": 4, "edit_hours": 3,
    "lh": {"name": "MAR ABIERTO ESTUDIO", "sub": "Arquitectura e interiorismo · València",
           "code": "Obra Abierta · Brief de marca · 01/06/2026",
           "footer": "Mar Abierto Estudio S.L. · Carrer de Cádis 41, 46006 València · marabiertoestudio.es",
           "color": "#1F6F8B", "head_bg": "#DCEBF0", "first_bg": "#EEF5F8"},
    "title": "Brief: kit de marca para la app Obra Abierta",
    "subtitle": "Sistema visual, iconos, ilustraciones y guía",
    "body": [
        ("kv", [("Cliente", "Mar Abierto Estudio S.L. (València)"), ("Proyecto", "Obra Abierta: app para clientes del estudio"),
                ("Responsable", "Pau Benlloch, socio"),
                ("Con", "Marta Climent (arquitecta) y Jordi Sanchis (jefe del equipo de desarrollo)"),
                ("Fecha", "1 de junio de 2026"),
                ("Videollamada", "Miércoles 3 de junio, 16:00 h en València / 11:00 h en Buenos Aires"),
                ("Propuesta", "Antes del viernes 12 de junio")]),
        ("h", "1. Contexto"),
        ("p", "En Mar Abierto llevamos doce años haciendo reformas integrales y obra nueva de vivienda en València y alrededores. "
              "Solemos tener unas 35 obras en marcha a la vez, y la queja más habitual de nuestros clientes no es el resultado, "
              "sino no saber en qué punto está su obra: llaman, escriben por WhatsApp, piden fotos."),
        ("p", "Por eso estamos desarrollando Obra Abierta, una aplicación para que cada cliente siga su reforma: el avance semanal "
              "con fotos, las decisiones pendientes (acabados, sanitarios, cambios), los documentos (planos, licencias, "
              "certificados) y el presupuesto con sus modificaciones. La desarrolla un equipo externo aquí en València, que ya "
              "tiene los flujos definidos y quiere empezar a maquetar en septiembre."),
        ("h", "2. Lo que os pedimos"),
        ("p", "Las ilustraciones que nos hicisteis en 2025 para la web del estudio han funcionado muy bien y queremos que la app "
              "sea de la misma familia, aunque tenga que funcionar en pantallas pequeñas y con mucha información. Necesitamos:"),
        ("bl", ["Un sistema visual que el equipo de desarrollo pueda aplicar sin vosotros: color (con modo claro y oscuro), "
                "tipografía, espaciado y componentes base.",
                "Un set de iconos de interfaz. Jordi calcula unos 48, contando los del módulo de presupuestos.",
                "El icono de la app y una pantalla de inicio animada, corta.",
                "Ilustraciones para la bienvenida y para los estados vacíos («todavía no hay fotos de esta semana»).",
                "Una guía de marca de la app en castellano y en inglés: parte del equipo de desarrollo y algunos clientes "
                "extranjeros no hablan castellano."]),
        ("h", "3. Lo que no entra"),
        ("bl", ["El desarrollo y la maquetación de la app (lo hace el equipo de Jordi).",
                "Los textos de la app: los escribe Marta con el equipo de desarrollo.",
                "Fuentes tipográficas de pago: si hacen falta, las licenciamos nosotros."]),
        ("h", "4. Plazos"),
        ("grid", [["Hito", "Fecha"], ["Videollamada de arranque", "Miércoles 3 de junio"], ["Propuesta", "Viernes 12 de junio"],
                  ["Inicio de los trabajos", "Principios de julio"], ["Cierre del estudio por vacaciones", "Del 10 al 21 de agosto"],
                  ["Entrega del kit al equipo de desarrollo", "Viernes 4 de septiembre"],
                  ["Lanzamiento de la app", "Otoño (octubre o noviembre)"]], [110, 56]),
        ("h", "5. Presupuesto"),
        ("p", "Tenemos reservado para este trabajo un presupuesto de entre 8.000 y 10.000 euros. Como el año pasado, preferimos "
              "pagarlo todo a la entrega, por transferencia, con vuestra factura de exportación."),
        ("h", "6. Contactos"),
        ("grid", [["Quién", "Para qué", "Correo"], ["Pau Benlloch", "Presupuesto, aprobaciones y facturación", "pau@marabiertoestudio.es"],
                  ["Marta Climent", "Contenidos y criterio de marca del estudio", "marta@marabiertoestudio.es"],
                  ["Jordi Sanchis", "Flujos, pantallas y entrega técnica", "jordi@bitlletapps.es"]], [40, 76, 50]),
        ("p", "Cualquier duda, nos escribís. Un abrazo desde València."),
    ],
    "signoff": "Pau Benlloch · Socio",
}

# ---------------------------------------------------------------- P-26-12 Hotel Alameda (brief interno)
B_ALAMEDA = {
    "kind": "brief_gdoc", "client": "P2", "project": "P-26-12", "folder": "Temporada alta 2026",
    "file": "Brief Alameda temporada primavera (interno)", "when": T(2026, 7, 17, 12, 30), "author": "bs05",
    "title": "Brief interno · Hotel Alameda · Temporada alta 2026",
    "subtitle": "Primavera en Salta: septiembre a noviembre",
    "meta": [("Cliente", "Hotel Boutique Alameda S.A. · Caseros 765, Salta · 24 habitaciones"),
             ("Reunión", "Jueves 16/7/2026, videollamada (1 h). Pilar Cornejo (Gerente General) y Gonzalo Arias (Reservas y "
                         "Comercial). Por Brote Sur: Julieta y Rocío."),
             ("Antecedente", "Rebranding 2025: marca, sitio y papelería"),
             ("Cuenta", "Julieta Sosa"), ("Propuesta", "Viernes 24/7")],
    "body": [
        ("h", "Situación"),
        ("bl", ["Un año después del rebranding, Pilar quiere usar la marca nueva para la temporada de primavera (septiembre a "
                "noviembre), la segunda más fuerte del año en Salta.",
                "Julio volvió a llenarse con las vacaciones de invierno. El problema son los días de semana de septiembre y "
                "noviembre: 63% de ocupación de lunes a jueves en 2025.",
                "Dependen mucho de las plataformas de reservas: Gonzalo calcula que el 78% de las reservas de 2025 entró por ahí, "
                "con comisiones de 15 a 18%.",
                "Las cuatro habitaciones del primer piso (las «Patio») se renovaron en junio y no tienen fotos. En el sitio siguen "
                "las de 2022.",
                "Las 12 agencias receptivas de Salta y Jujuy venden el hotel con fotos de 2022 y un tarifario en PDF desactualizado."]),
        ("h", "Objetivos"),
        ("grid", [["Objetivo", "Meta"], ["Ocupación de lunes a jueves, septiembre a noviembre", "75% (2025: 63%)"],
                  ["Reservas directas (sitio, teléfono, mail)", "30% de la temporada"],
                  ["Agencias receptivas con material nuevo", "Las 12, antes del 15/9"]], [110, 56]),
        ("h", "Qué pidieron"),
        ("bl", ["Fotos nuevas: habitaciones renovadas, patio, desayuno y recorridos por la ciudad, para redes, sitio y agencias.",
                "Reels para septiembre y octubre. Publica el equipo del hotel.",
                "Piezas para redes, un mail a huéspedes de los últimos dos años con una tarifa de semana y banners para el sitio de "
                "reservas.",
                "Kit para agencias: ficha del hotel, tarifario de temporada y banco de fotos.",
                "Tarjeta de bienvenida y menú del patio con la línea nueva."]),
        ("h", "Notas de la reunión"),
        ("bl", ["Pilar: «El patio es el hotel». Todo empieza ahí: el desayuno bajo el naranjo y el aljibe.",
                "Gonzalo propone hacer las fotos un martes y miércoles de poca ocupación: 18 y 19 de agosto. El hotel aloja al "
                "equipo (4 personas, 2 noches).",
                "Rocío propone ilustrar la tarjeta de bienvenida con un mapa a pie del centro desde el hotel.",
                "Pauta: la maneja el hotel con su community. Si quieren, cotizamos el fee aparte.",
                "Presupuesto: Pilar pidió que entre en «unos 12 millones más IVA», con viáticos incluidos."]),
        ("h", "Próximos pasos"),
        ("nl", ["Propuesta el viernes 24/7 (Julieta).", "Comentarios hasta el viernes 31/7; con la aprobación arrancamos la semana del 3/8.",
                "Plan de fotos con Gonzalo: lista de tomas y huéspedes que quieran participar."]),
    ],
}

# ---------------------------------------------------------------- P-26-13 Andina Farma (PDF del laboratorio)
B_ANDINA = {
    "kind": "brief_pdf", "client": "P1", "project": "P-26-13", "folder": "Dermandi - packaging",
    "file": "Brief Packaging Línea Dermocosmética DERMANDI", "when": T(2026, 7, 20, 16, 40), "author": "Silvina Roldán",
    "font": "cal",
    "lh": {"name": "LABORATORIOS ANDINA FARMA", "sub": "Gerencia de Marketing · Línea Dermocosmética",
           "code": "MKT-DER-BR-01 · rev. 02 · Confidencial",
           "footer": "Laboratorios Andina Farma S.A. · Av. Bartolomé Mitre 3690, Munro (B1605) · Buenos Aires · Documento confidencial",
           "color": "#00695C", "mark": "square", "line": "#9CC3BC", "head_bg": "#D8EBE8", "first_bg": "#EDF6F4"},
    "title": "Brief de packaging: línea dermocosmética Dermandi",
    "subtitle": "Lanzamiento en marzo de 2027 · farmacias y farmacias online",
    "body": [
        ("kv", [("Marca", "Dermandi (registro en trámite)"), ("Proyecto", "Packaging y materiales de lanzamiento"),
                ("Solicita", "Silvina Roldán, Jefa de Producto"), ("Aprueba", "Gabriel Ocampo, Gerente de Marketing"),
                ("Agencia", "Brote Sur Comunicación, at. Julieta Sosa"), ("Fecha", "20/07/2026"),
                ("Reunión de arranque", "Jueves 23/07, 10 h, planta de Munro"), ("Propuesta", "Jueves 30/07")]),
        ("h", "1. Antecedentes"),
        ("p", "En 2025 rediseñamos con Brote Sur el packaging de la línea de venta libre, con un sistema de color por necesidad y "
              "una grilla que reserva siempre el mismo lugar para los textos obligatorios. Desde entonces actualizamos rótulos "
              "sin rehacer diseños."),
        ("p", "Dermandi es nuestra primera línea dermocosmética. Es una categoría nueva para el laboratorio: compite en la góndola "
              "con marcas que el consumidor ya conoce y se apoya en la recomendación del farmacéutico. Queremos la misma lógica de "
              "sistema, con un código visual propio de la categoría: menos farmacia y más cuidado de la piel."),
        ("h", "2. La línea"),
        ("grid", [["Producto", "Necesidad", "Envase primario", "Fórmula"],
                  ["Dermandi Gel de limpieza facial", "Limpieza", "Pomo 200 ml", "Aprobada"],
                  ["Dermandi Agua micelar", "Limpieza", "Frasco 400 ml", "En estabilidad (resultado en agosto)"],
                  ["Dermandi Sérum ácido hialurónico", "Hidratación", "Gotero 30 ml", "Aprobada"],
                  ["Dermandi Crema hidratante FPS 30", "Hidratación", "Airless 50 g", "Aprobada"],
                  ["Dermandi Contorno de ojos", "Hidratación", "Pomo 15 ml", "En estabilidad (resultado en agosto)"],
                  ["Dermandi Crema de noche reparadora", "Reparación", "Pote 50 g", "Aprobada"],
                  ["Dermandi Solar FPS 50 toque seco", "Protección solar", "Pomo 60 ml", "Aprobada"],
                  ["Dermandi Solar FPS 50 con color", "Protección solar", "Pomo 50 ml", "Aprobada"],
                  ["Dermandi Emulsión corporal reparadora", "Reparación", "Frasco con válvula 400 ml", "Aprobada"],
                  ["Dermandi Crema de manos", "Reparación", "Pomo 75 ml", "Aprobada"],
                  ["Dermandi Bálsamo labial FPS 15", "Protección solar", "Stick 4 g", "Aprobada"]], [62, 30, 38, 36],
         {"size": 9}),
        ("p", "Son 11 productos que salen juntos en el lanzamiento, salvo que alguna fórmula no apruebe estabilidad."),
        ("h", "3. Objetivos"),
        ("bl", ["Que la línea se lea como familia y que cada producto se encuentre por necesidad: limpieza, hidratación, "
                "reparación y protección solar.",
                "Que el estuche explique en pocas palabras para qué tipo de piel es cada producto.",
                "Que los rótulos cumplan la normativa de ANMAT para productos cosméticos y se actualicen sin rehacer el diseño.",
                "Llegar a la convención de visitadores médicos de diciembre con maquetas y material para la fuerza de venta."]),
        ("h", "4. Consumidor y canal"),
        ("p", "Mujeres y varones de 25 a 55 años, NSE ABC1 y C2, que hoy compran dermocosmética importada en farmacia y buscan una "
              "alternativa nacional con respaldo de laboratorio. Canal: las farmacias de nuestra red comercial, cadenas e "
              "independientes, y farmacias online. Precio de góndola entre 15 y 20% por debajo de las líneas importadas."),
        ("h", "5. Requisitos técnicos y regulatorios"),
        ("bl", ["Los textos de rótulo los provee Asuntos Regulatorios ya aprobados. Ninguna pieza sale sin su visto bueno.",
                "Los troqueles los define Compras con cada proveedor de estuches: la agencia diseña sobre el troquel final.",
                "Envases primarios: pomos, airless, gotero, pote, frasco con válvula y stick. Algunos van en serigrafía (máximo dos "
                "colores) y otros con etiqueta.",
                "Código de barras, lote y vencimiento en zona reservada.",
                "Leyendas obligatorias en castellano. El estuche no puede sugerir propiedades terapéuticas."]),
        ("h", "6. Entregables"),
        ("bl", ["Sistema gráfico de la línea: arquitectura de marca, color por necesidad y textura.",
                "Estuche y envase primario de cada producto, con artes finales para imprenta.",
                "Fotos y video de texturas para el lanzamiento, la landing y la fuerza de venta.",
                "Landing de Dermandi dentro del sitio de Andina, con ficha por producto y renders 3D para farmacias online.",
                "Maquetas impresas para un panel con farmacéuticos y para la convención de visitadores (30 juegos).",
                "Acompañamiento de las primeras pruebas de color en imprenta."]),
        ("h", "7. Cronograma"),
        ("grid", [["Hito", "Fecha"], ["Reunión de arranque en planta", "Jueves 23/07"], ["Propuesta de la agencia", "Jueves 30/07"],
                  ["Aprobación y orden de compra", "Mediados de agosto"],
                  ["Panel con farmacéuticos", "Fines de septiembre o principios de octubre"],
                  ["Artes finales a los proveedores de envases", "Segunda quincena de noviembre"],
                  ["Convención de visitadores médicos", "Jueves 10/12"], ["Lanzamiento en farmacias", "Marzo de 2027"]], [110, 56]),
        ("h", "8. Presupuesto y condiciones"),
        ("bl", ["Pedimos la cotización abierta por producto, para decidir con Compras el alcance de la primera etapa.",
                "Pago a 45 días de la fecha de factura, contra orden de compra.",
                "Diseños y artes finales de propiedad de Andina Farma; confidencialidad sobre fórmulas y fechas de lanzamiento."]),
        ("h", "9. Contactos"),
        ("grid", [["Rol", "Nombre", "Mail"],
                  ["Brief, producto y aprobaciones diarias", "Silvina Roldán, Jefa de Producto", "silvina@andinafarma.com.ar"],
                  ["Aprobación final", "Gabriel Ocampo, Gerente de Marketing", "gocampo@andinafarma.com.ar"],
                  ["Rótulos y normativa", "Dra. Claudia Benavídez, Asuntos Regulatorios", "regulatorios@andinafarma.com.ar"],
                  ["Troqueles, envases y órdenes de compra", "Ariel Domínguez, Compras", "compras@andinafarma.com.ar"]],
         [56, 60, 50]),
    ],
    "signoff": "Aprobó: Gabriel Ocampo · 20/07/2026",
}

# ---------------------------------------------------------------- P-26-14 Cervecería Lupular (brief interno)
B_LUPULAR = {
    "kind": "brief_gdoc", "client": "R7", "project": "P-26-14", "folder": "Mosqueta - cerveza de temporada",
    "file": "Brief Mosqueta (interno)", "when": T(2026, 8, 19, 10, 15), "author": "bs06",
    "title": "Brief · Lupular Mosqueta (cerveza de temporada)",
    "subtitle": "Fuera del abono: etiqueta, material para bares y reels extra",
    "meta": [("Cliente", "Cervecería Lupular S.R.L. · Bariloche (abono de redes)"),
             ("Reunión", "Martes 18/8/2026, videollamada desde la planta, con degustación de la cocción piloto (nos mandaron "
                         "6 latas sin etiqueta). Nahuel Echeverry (socio) y Malena Quintana (maestra cervecera). Por Brote Sur: "
                         "Agustina y Lucía."),
             ("Cuenta", "Agustina Paz"), ("Propuesta", "Antes del lunes 24/8")],
    "body": [
        ("h", "La cerveza"),
        ("bl", ["Sour de trigo con rosa mosqueta cosechada en Dina Huapi y en Colonia Suiza. 4,8% de alcohol, rosada, ácida y "
                "fresca. Malena: «para tomar a la tarde en el lago».",
                "Primera cocción: 2.000 litros. Lata de 473 ml y barril para los 18 bares que venden Lupular en Bariloche, Dina "
                "Huapi y Villa La Angostura.",
                "Lanzamiento en el taproom el viernes 30/10, antes del fin de semana largo de noviembre."]),
        ("h", "Objetivos"),
        ("grid", [["Objetivo", "Meta"], ["Vender la primera cocción", "2.000 litros antes del 31/12"],
                  ["Entrar en las cartas de verano", "Los 18 bares"], ["Llevarla a casa", "30% del volumen en lata (taproom y almacenes)"]],
         [90, 76]),
        ("h", "Qué va por el abono y qué no"),
        ("grid", [["Dentro del abono (Lucía)", "Fuera del abono (esta propuesta)"],
                  ["Calendario de octubre y noviembre con el lanzamiento; publicación y respuestas",
                   "Etiqueta: lata de 473 ml y barril, dos rutas y arte final"],
                  ["Los 3 reels mensuales del abono", "3 reels de lanzamiento extra"],
                  ["", "Fotos de producto en estudio (media jornada, con latas ya impresas)"],
                  ["", "8 piezas para bares y vía pública de Bariloche"],
                  ["", "Material para bares y taproom: posavasos, pizarra, afiche A3 y menú de maridaje"]], [83, 83]),
        ("h", "Notas"),
        ("bl", ["Nombre: «Mosqueta», a secas. La línea de temporada se va a llamar «Lupular Temporada» (habrá una de otoño en 2027).",
                "Etiqueta: Nahuel quiere ilustración, no foto. Que la rosa mosqueta se reconozca sin ser una lámina de botánica.",
                "La imprenta de etiquetas es de ellos, en Bariloche: pide archivos con troquel y blanco de cobertura para lata de "
                "aluminio.",
                "Latas piloto: mandan 24 latas para las pruebas de etiqueta. Las fotos se hacen con latas ya impresas, a principios "
                "de octubre, en estudio en Buenos Aires.",
                "Malena quiere revisar el menú de maridaje (trucha ahumada, queso de cabra, frutos rojos)."]),
        ("h", "Para la propuesta"),
        ("bl", ["Presupuesto: Nahuel dijo «que no pase de 8 palos». Cotizar ajustado.",
                "Comentarios hasta el viernes 4/9; con la aprobación arrancamos el lunes 7/9.",
                "Equipo: ilustración de etiqueta, Tomás Ponce; motion para los reels, Victoria Cabrera; fotos, Matías Ferrán."]),
    ],
}

# ---------------------------------------------------------------- P-26-16 Gimnasios Pulso (Word de Pulso)
B_PULSO = {
    "kind": "brief_docx", "client": "P7", "project": "P-26-16", "folder": "Verano 2027",
    "file": "Brief Campaña Verano 2027 - PULSO", "when": T(2026, 9, 25, 18, 5), "author": "Carolina Sanz",
    "docx_font": "Calibri", "revision": 5, "edit_hours": 4,
    "lh": {"name": "PULSO", "sub": "Gimnasios Pulso S.A. · Marketing", "code": "Brief VERANO 2027",
           "footer": "Gimnasios Pulso S.A. · Bv. Oroño 1255, Rosario (S2000) · gimnasiospulso.com.ar · 6 sedes en Rosario y Funes",
           "color": "#E4572E", "head_bg": "#FBE0D7", "first_bg": "#FDF0EB"},
    "title": "Brief campaña Verano 2027",
    "subtitle": "Altas y permanencia · diciembre de 2026 a febrero de 2027",
    "body": [
        ("kv", [("Empresa", "Gimnasios Pulso S.A. · 6 sedes: Centro, Pichincha, Fisherton, Echesortu, Alberdi y Funes"),
                ("Responsable", "Carolina Sanz, Responsable de Marketing"), ("Participa", "Matías Ferrero, Gerente de Operaciones"),
                ("Agencia", "Brote Sur, at. Facundo Romero"), ("Fecha", "25/09/2026"),
                ("Reunión", "Martes 29/09, 10 h, por videollamada"), ("Propuesta", "Hasta el viernes 09/10")]),
        ("h", "1. Cómo nos fue con «Pulso 2026»"),
        ("bl", ["La campaña del verano pasado trajo más altas que el verano anterior en todas las sedes.",
                "Pero a fines de marzo la mitad de los socios nuevos ya no venía: el 52% de las altas de verano estaba de baja o "
                "inactivo a los 90 días.",
                "Las piezas para pantallas de recepción funcionaron; los volantes, casi nada."]),
        ("h", "2. Qué queremos para el verano 2027"),
        ("bl", ["Sumar socios y, sobre todo, que se queden.",
                "Lanzamos el <b>plan 90 días</b>: cuota congelada por tres meses con débito automático y una evaluación física al "
                "mes y a los dos meses.",
                "Que la campaña funcione en las seis sedes, con material que cada encargado pueda usar sin pedir diseño."]),
        ("h", "3. Objetivos"),
        ("grid", [["Objetivo", "Meta"], ["Altas entre diciembre y febrero (seis sedes)", "2.000"],
                  ["Altas de verano activas a los 90 días", "60%"], ["Altas que eligen el plan 90 días", "4 de cada 10"]], [110, 56]),
        ("h", "4. A quién le hablamos"),
        ("bl", ["Adultos de 20 a 45 que se anotan en diciembre «para el verano» y abandonan en marzo.",
                "Ex socios de los últimos 18 meses: tenemos una base de 4.800 contactos.",
                "Quienes hicieron una clase de prueba y no se anotaron."]),
        ("h", "5. Qué necesitamos"),
        ("bl", ["Evolución del concepto y del key visual de «Pulso 2026».",
                "Jornada de fotos y video en una sede, con socios reales y profesores.",
                "Reels de campaña y piezas para redes, mensajería y pantallas de recepción, adaptadas a cada sede.",
                "Material para las sedes: vinilos de vidriera, banner de recepción y volantes.",
                "Mensajes para ex socios y para quienes hicieron clase de prueba, con el plan 90 días."]),
        ("h", "6. Fechas"),
        ("grid", [["Hito", "Fecha"], ["Reunión por videollamada", "Martes 29/09"], ["Propuesta", "Viernes 09/10"],
                  ["Aprobación", "Mediados de octubre"], ["Jornada de fotos (sede Centro)", "Primera semana de noviembre"],
                  ["Material instalado en las sedes", "Lunes 30/11"], ["Salida al aire", "Martes 01/12"],
                  ["Fin de campaña", "Domingo 28/02/2027"]], [110, 56]),
        ("h", "7. Presupuesto"),
        ("bl", ["Producción: tenemos aprobado hasta $ 14.000.000 + IVA.",
                "La pauta en redes la manejamos nosotros.",
                "Impresión y colocación en sedes: con nuestro proveedor de Rosario.",
                "Pago a 20 días de la fecha de factura."]),
        ("h", "8. Contactos"),
        ("grid", [["Rol", "Nombre", "Mail"], ["Brief y aprobaciones", "Carolina Sanz, Marketing", "carolina@gimnasiospulso.com.ar"],
                  ["Sedes, horarios y encargados", "Matías Ferrero, Operaciones", "matias@gimnasiospulso.com.ar"],
                  ["Facturas y pagos", "Administración", "pagos@gimnasiospulso.com.ar"]], [50, 62, 54]),
    ],
    "signoff": "Carolina Sanz · Responsable de Marketing",
}

# ====================================================================================================================
# TRACKERS (seguimiento)
# ====================================================================================================================

# ---------------------------------------------------------------- P-26-02 Vendimia 2026 (Agustina)
S_VENDIMIA = {
    "kind": "seguimiento", "client": "R2", "project": "P-26-02", "folder": "Vendimia 2026", "file": "Seguimiento Vendimia 26",
    "owner": "bs06", "fill": "38761D", "when": T(2026, 4, 6, 18, 20),
    "title": "SEGUIMIENTO · CAMPAÑA VENDIMIA 2026 · BODEGA CUESTA ALTA",
    "subtitle": "Proyecto P-26-02 · Propuesta v2 aceptada el 10/02/2026 · Cierre: 31/03/2026 · Cuenta: Agustina Paz · "
                "Pauta M-04 aparte (Florencia)",
    "hitos": [
        ("Reunión de brief en la bodega (Perdriel)", "bs06", d(8, 1), d(8, 1),
         "Con Ramiro y Elena. Rocío recorrió la parcela 2 con Ramón."),
        ("Propuesta v1", "bs06", d(14, 1), d(14, 1), "$ 23.069.000 + IVA. 6 reels y 16 piezas, con vía pública."),
        ("Comentarios de Cuesta Alta", "Cuesta Alta", d(21, 1), d(22, 1),
         "Llamada con Ramiro: hay que llegar a 21 M. Sale la vía pública y quedan 4 reels; el quinto va por el abono "
         "(adenda del 15/1)."),
        ("Propuesta v2 (ajustada)", "bs06", d(26, 1), d(27, 1), "$ 21.000.000 + IVA. 4 reels y 14 piezas."),
        ("Aprobación por mail", "Cuesta Alta", d(9, 2), d(10, 2), "Ramiro aprobó el martes 10/2 a la tarde. Pedíamos hasta el lunes 9/2."),
        ("Factura anticipo 50% (A-1403)", "bs03", d(11, 2), d(11, 2), ""),
        ("Jornada de fotos 1: cosecha de la parcela 2 (Gastón Medina)", "bs08", d(17, 2), d(17, 2),
         "Martes de Carnaval: la cosecha no para. Viajaron Gastón, su asistente, Rocío y Nicolás."),
        ("KV «Viernes de cosecha» y guía de aplicación", "bs08", d(13, 2), d(18, 2), "Se corrió por Carnaval."),
        ("Aprobación de KV", "Cuesta Alta", d(18, 2), d(18, 2), "Elena pidió que el horario del almuerzo se lea más."),
        ("Presupuesto Faro Films (FF-26-066) aprobado", "bs13", ok_faro("P-26-02"), ok_faro("P-26-02"), "Una jornada: embotellado de Primer Corte y un viernes de cosecha."),
        ("Jornada de fotos 2: cuadrilla, almuerzo y equipo", "bs08", d(20, 2), d(20, 2), "Almuerzo de prueba con el equipo de la bodega."),
        ("Landing de reservas: turnos de viernes y preventa", "bs09", d(20, 2), d(20, 2), "Cupo de 60 por viernes."),
        ("Salida al aire de la campaña", "bs12", d(23, 2), d(23, 2), "Sobre el calendario del abono."),
        ("Material de bodega: archivos finales", "bs10", d(25, 2), d(26, 2),
         "Menú, cartelería del recorrido, collarín y tarjeta de cata. Imprime la bodega."),
        ("Pauta M-04 activa (Meta y Google, Gran Mendoza)", "bs14", d(2, 3), d(2, 3), "ARS 4.000.000 del 2/3 al 31/3. Se refactura aparte."),
        ("Packshot 3D de Primer Corte (Marcos Cabrera)", "bs09", d(27, 2), d(4, 3), "Para la landing y el post de preventa."),
        ("Primer viernes de cosecha", "Cuesta Alta", d(6, 3), d(6, 3), "54 reservas sobre 60."),
        ("Rodaje en la bodega (Faro Films)", "bs13", d(13, 3), d(13, 3),
         "Embotellado y numerado de Primer Corte para el episodio 4, más tomas del viernes. Luces de Rental Luz y Cámara."),
        ("Edición de los episodios 3 y 4 (Leandro Navarro)", "bs13", d(20, 3), d(25, 3), "El episodio 4 sale el 26/3."),
        ("Entrega de originales y banco de fotos editadas", "bs06", d(31, 3), d(31, 3), "Carpeta compartida con Ramiro y Elena."),
        ("Factura saldo 50% (A-1415)", "bs03", d(31, 3), d(1, 4), ""),
        ("Refacturación de la pauta de marzo (M-04)", "bs14", d(6, 4), d(6, 4), "ARS 4.000.000 + fee 10%."),
    ],
    "notes": [("H11", "Agustina: el episodio 1 sale de esta jornada")],
    "entregables": {
        "name": "Piezas", "subtitle": "14 piezas y 4 reels de campaña (propuesta v2). El quinto reel de «Manos de cosecha» "
                                      "va por el abono (adenda del 15/1). Material de bodega aparte.",
        "header": ["N°", "Pieza", "Formato", "Uso", "Salida", "Aprobó", "Estado", "Comentarios"],
        "rows": [
            ["R1", "Manos de cosecha T2 · Ep. 1: la parcela 2", "Reel 45 s", "IG + FB", d(24, 2), d(20, 2), "Hecho", "Jornada de fotos 1."],
            ["R2", "Manos de cosecha T2 · Ep. 2: la cuadrilla", "Reel 50 s", "IG + FB + pauta", d(5, 3), d(26, 2), "Hecho", ""],
            ["R3", "Manos de cosecha T2 · Ep. 3: la primera fermentación", "Reel 45 s", "IG + FB", d(16, 3), d(11, 3), "Hecho",
             "Sofía Arrieta en la sala de tanques."],
            ["R4", "Manos de cosecha T2 · Ep. 4: Primer Corte en botella", "Reel 50 s", "IG + FB", d(26, 3), d(20, 3), "Hecho",
             "Rodaje del 13/3."],
            [1, "Viernes de cosecha: lanzamiento", "Post", "IG + FB", d(23, 2), d(18, 2), "Hecho", ""],
            [2, "Primer Corte: qué es y por qué solo existe en marzo", "Carrusel 5 placas", "IG", d(26, 2), d(20, 2), "Hecho", ""],
            [3, "Reservas abiertas: viernes de cosecha", "Historias (3)", "IG", d(27, 2), d(20, 2), "Hecho", ""],
            [4, "Primer Corte: preventa en la bodega y en 30 vinotecas", "Post", "IG + FB + pauta", d(2, 3), d(26, 2), "Hecho",
             "Ramiro: «que se vea el número de la botella»."],
            [5, "Así es un viernes de cosecha", "Historias (3)", "IG", d(4, 3), d(26, 2), "Hecho", ""],
            [6, "Vendimia 2026: brindamos desde Perdriel", "Post", "IG + FB", d(7, 3), d(4, 3), "Hecho", "Sábado del acto central."],
            [7, "El menú del almuerzo de cosecha", "Carrusel 5 placas", "IG", d(11, 3), d(4, 3), "Hecho", "Menú de Mirta."],
            [8, "Mendoza, este viernes te esperamos", "Post", "IG + FB + pauta", d(18, 3), d(11, 3), "Hecho", "Con mapa de Gran Mendoza."],
            [9, "Viernes de cosecha en vivo", "Historias (3)", "IG", d(20, 3), d(18, 3), "Hecho", "Las subió Lucía desde la bodega."],
            [10, "Gracias por cosechar con nosotros", "Post", "IG + FB", d(30, 3), d(27, 3), "Hecho", ""],
            [11, "Afiche de mostrador Primer Corte", "PDF A3 para imprenta", "Vinotecas", d(27, 2), d(25, 2), "Hecho",
             "Imprime la bodega para las 30 vinotecas."],
            [12, "Placa Primer Corte para las redes de las vinotecas", "Post 1:1 + historia", "Vinotecas", d(2, 3), d(26, 2), "Hecho",
             "Elena la mandó a las 30 vinotecas."],
            [13, "Mail a clientes de la tienda online: preventa", "Mail", "Base de clientes", d(3, 3), d(26, 2), "Hecho", ""],
            [14, "Banner de la tienda online: Primer Corte", "Banner web", "Tienda online", d(2, 3), d(26, 2), "Hecho", ""],
            ["M1", "Menú del almuerzo de cosecha", "PDF imprenta", "Bodega", d(26, 2), d(25, 2), "Hecho", ""],
            ["M2", "Cartelería del recorrido (6 carteles)", "PDF imprenta", "Bodega", d(26, 2), d(25, 2), "Hecho", ""],
            ["M3", "Collarín numerado Primer Corte", "PDF imprenta", "Bodega", d(26, 2), d(25, 2), "Hecho", "Numeración a mano."],
            ["M4", "Tarjeta de cata Primer Corte", "PDF imprenta", "Bodega", d(26, 2), d(25, 2), "Hecho", "Textos de Sofía Arrieta."],
        ],
        "widths": {0: 6, 1: 46, 2: 18, 3: 16, 4: 12, 5: 12, 6: 10, 7: 44}, "formats": {4: DF, 5: DF}, "wrap": [1, 7],
        "status": (6, ST), "validation": (6, VAL),
    },
    "costos": {"notas": {"S12": "Dos jornadas en Perdriel (17 y 20/2), viáticos incluidos",
                         "S14": "Packshot 3D de la botella de Primer Corte", "S17": "Catering del rodaje del 13/3",
                         "S18": "Remito del 13/3, devolución el 16/3", "S15": "FF-26-066: 1 jornada + color",
                         "S10": "Edición de los 4 episodios y versiones 9:16"}},
}

# ---------------------------------------------------------------- P-26-03 Ribera Sur (Facundo)
S_RIBERA = {
    "kind": "seguimiento", "client": "R3", "project": "P-26-03", "folder": "RIBERA SUR - Lanzamiento",
    "file": "Ribera Sur - seguimiento proyecto", "owner": "bs07", "fill": "1155CC", "when": T(2026, 6, 3, 11, 40),
    "title": "SEGUIMIENTO · LANZAMIENTO RIBERA SUR · GRUPO RIBERA",
    "subtitle": "Proyecto P-26-03 · Propuesta v3 aceptada el 20/03/2026 (OC 2026-00231 del 26/03) · Cierre: 29/05/2026 · Cuenta: Facundo Romero · "
                "Pauta M-05 aparte (Florencia)",
    "hitos": [
        ("Reunión de brief en Nordelta", "bs07", d(19, 2), d(19, 2), "Lorena, Martín Ocampo y Paula Iriarte. Fui con Tomás."),
        ("Propuesta v1", "bs07", d(27, 2), d(27, 2), "$ 43.193.000 + IVA. 14 renders y recorrido 360°."),
        ("Reunión de revisión con Lorena y Paula", "bs07", None, d(3, 3), "Renders de 14 a 12; sale el recorrido 360°."),
        ("Propuesta v2", "bs07", d(6, 3), d(6, 3), "$ 39.378.000 + IVA."),
        ("El directorio de Ribera revisa partidas", "Grupo Ribera", None, d(11, 3), "Recorta reels de 6 a 4 y piezas de 30 a 22."),
        ("Propuesta v3 FINAL", "bs07", d(13, 3), d(13, 3), "$ 36.400.000 + IVA."),
        ("Aprobación y orden de compra", "Grupo Ribera", d(20, 3), d(26, 3),
         "Lorena aprobó la v3 el viernes 20/3. La OC 2026-00231 de Compras (Gisela Ferro) llegó el jueves 26/3."),
        ("Factura anticipo 50% (A-1411)", "bs03", d(23, 3), d(23, 3), "Salió antes que la OC; Gisela pidió que el saldo la cite."),
        ("Kick-off en el lote + plan de medios", "bs07", d(25, 3), d(25, 3),
         "Paula: planos y tipologías. Florencia presentó el plan de ARS 18 M en dos tandas; Lorena lo aprobó en el día."),
        ("Brief de renders a Estudio Vértice 3D", "bs02", d(27, 3), d(30, 3),
         "12 renders. Los contrata y paga Ribera ($ 620.000 + IVA cada uno): no pasan por nosotros."),
        ("Identidad Ribera Sur: presentación de rutas", "bs08", d(1, 4), d(1, 4), ""),
        ("Aprobación de identidad", "Grupo Ribera", d(8, 4), d(9, 4), "Lorena eligió la ruta B (terracota) con la tipografía de la A."),
        ("Jornada con dron (Gastón Medina + piloto ANAC)", "bs08", d(10, 4), d(14, 4), "Se pasó por viento. Vistas de los pisos 3, 5 y 8."),
        ("Renders: primera tanda (6)", "Estudio Vértice 3D", d(15, 4), d(17, 4), "Fachadas y amenities. Dos con correcciones de luz."),
        ("Landing online + tanda 1 de pauta", "bs09", d(20, 4), d(20, 4), "T1 del 20/4 al 3/5."),
        ("Renders: segunda tanda (6)", "Estudio Vértice 3D", d(28, 4), d(30, 4), "Interiores por tipología."),
        ("Sala de ventas: gráfica montada y video de sala v1", "bs13", d(30, 4), d(30, 4),
         "Imprime y monta el proveedor de Ribera; supervisó Camila. Video v1 con dron y renders."),
        ("Apertura de la sala de ventas", "Grupo Ribera", d(2, 5), d(2, 5), "Sábado."),
        ("Refacturación tanda 1 (ARS 14 M + fee)", "bs14", d(5, 5), d(5, 5), "La mandó Florencia."),
        ("Rodaje en el departamento modelo (Faro Films)", "bs13", d(13, 5), d(13, 5),
         "13 y 14/5: reels 3 y 4 y tomas para el video de sala v2."),
        ("Brochure digital e impreso: archivos finales", "bs10", d(15, 5), d(18, 5), "Imprime Ribera."),
        ("Tanda 2 de pauta activa (preventa 30 y 31/5)", "bs14", d(27, 5), d(27, 5), "ARS 4 M: Meta 2,5 M y Google 1,5 M."),
        ("Entrega de originales y cierre", "bs07", d(29, 5), d(29, 5), "Video de sala v2, brochure, reels, piezas y manual de identidad."),
        ("Factura saldo 50% (A-1434)", "bs03", d(29, 5), d(1, 6), "Salió el lunes 1/6."),
        ("Refacturación tanda 2 (ARS 4 M + fee)", "bs14", d(5, 6), None, "", "Pendiente"),
    ],
    "notes": [("G29", "Facundo: ¿Flor, salió la T2?")],
    "entregables": {
        "name": "Entregables", "subtitle": "Alcance de la propuesta v3 (13/03/2026).",
        "header": ["Entregable", "Detalle", "Cant.", "Responsable", "Entrega", "Estado"],
        "rows": [
            ["Identidad Ribera Sur", "Logo, paleta, tipografía y manual breve para obra y sala", 1, "Rocío Benítez", d(24, 4), "Hecho"],
            ["Concepto y key visual", "«Primera fila al río»: KV y guía de aplicación", 1, "Tomás Ledesma", d(9, 4), "Hecho"],
            ["Renders (dirección de arte)", "Fachadas, amenities e interiores; los produce Estudio Vértice 3D", 12, "Tomás Ledesma",
             d(30, 4), "Hecho"],
            ["Fotos y video con dron", "Lote, costanera y vistas de los pisos 3, 5 y 8", 1, "Rocío Benítez", d(14, 4), "Hecho"],
            ["Landing", "120 unidades por vista y ambientes, planos y agenda de visitas", 1, "Ignacio Vera", d(20, 4), "Hecho"],
            ["Sala de ventas", "Vidrieras, tótems, señalética y maqueta (imprime y monta Ribera)", 1, "Camila Ortiz", d(30, 4), "Hecho"],
            ["Gráfica de obra", "Cartel de obra y vallado sobre la costanera", 1, "Ignacio Vera", d(8, 5), "Hecho"],
            ["Video de sala", "90 s: v1 con dron y renders; v2 con el departamento modelo", 1, "Nicolás Herrera", d(22, 5), "Hecho"],
            ["Reels", "Redes y pauta", 4, "Nicolás Herrera", d(27, 5), "Hecho"],
            ["Piezas", "Redes, pauta y mailing a la base de interesados", 22, "Camila Ortiz", d(27, 5), "Hecho"],
            ["Brochure", "Digital (PDF) e impreso (imprime Ribera)", 1, "Camila Ortiz", d(18, 5), "Hecho"],
        ],
        "widths": {0: 28, 1: 58, 2: 7, 3: 18, 4: 12, 5: 10}, "formats": {4: DF}, "wrap": [1],
        "status": (5, ST), "validation": (5, VAL),
    },
    "costos": {"notas": {"S08": "Textos de la landing (120 unidades), brochure y mailing",
                         "S12": "Jornada con dron del 14/4 (incluye piloto ANAC)", "S17": "Catering del rodaje del 13 y 14/5",
                         "S18": "Remito del 13/5", "S15": "FF-26-073: video de sala + 2 jornadas en el departamento modelo"}},
    "tabs": [
        {"name": "Renders", "title": "RENDERS · ESTUDIO VÉRTICE 3D (contratados por Grupo Ribera)",
         "header": ["N°", "Render", "Tipo", "1ª entrega", "Correcciones", "Aprobado", "Uso"],
         "rows": [[1, "Fachada desde la costanera, atardecer", "Exterior", d(17, 4), "Luz más cálida", d(21, 4), "Cartel de obra, landing, sala"],
                  [2, "Fachada desde el parque interno", "Exterior", d(17, 4), "", d(20, 4), "Landing, brochure"],
                  [3, "Piscina y solárium", "Amenities", d(17, 4), "Sacar las sombrillas", d(22, 4), "Redes, brochure"],
                  [4, "SUM con parrillas", "Amenities", d(17, 4), "", d(20, 4), "Brochure"],
                  [5, "Gimnasio", "Amenities", d(17, 4), "", d(20, 4), "Brochure"],
                  [6, "Hall de acceso", "Amenities", d(17, 4), "Revestimiento según Paula", d(23, 4), "Sala"],
                  [7, "Monoambiente", "Interior", d(30, 4), "", d(4, 5), "Landing (ficha)"],
                  [8, "2 ambientes con vista al río", "Interior", d(30, 4), "", d(4, 5), "Landing, pauta"],
                  [9, "2 ambientes con vista al parque", "Interior", d(30, 4), "", d(4, 5), "Landing"],
                  [10, "3 ambientes: living y balcón al río", "Interior", d(30, 4), "Balcón según plano rev. C", d(6, 5),
                   "Landing, video de sala"],
                  [11, "3 ambientes: dormitorio principal", "Interior", d(30, 4), "", d(4, 5), "Brochure"],
                  [12, "4 ambientes: living comedor con dos balcones", "Interior", d(30, 4), "", d(4, 5), "Landing, brochure"],
                  ["", "Los factura Estudio Vértice 3D directo a Grupo Ribera ($ 620.000 + IVA por render). Brote Sur cobra solo "
                       "la dirección de arte (brief, encuadres y revisión).", "", None, "", None, ""]],
         "widths": {0: 5, 1: 44, 2: 12, 3: 12, 4: 28, 5: 12, 6: 30}, "formats": {3: DF, 5: DF}, "wrap": [1, 4, 6]},
        {"name": "Pauta", "title": "PAUTA M-05 · LANZAMIENTO RIBERA SUR (plan v3)",
         "header": ["Tanda", "Período", "Meta Ads $", "Google Ads $", "Total $", "Refacturado", "Comentario"],
         "rows": [["T1 · Landing y apertura de la sala (2/5)", "20/04 al 03/05", 8500000, 5500000, 14000000, "Sí · 05/05",
                   "Con comprobantes de Meta y Google + fee 10%."],
                  ["T2 · Fin de semana de preventa (30 y 31/5)", "27/05 al 31/05", 2500000, 1500000, 4000000, "",
                   "Activada el 27/5."],
                  ["Total", "", 11000000, 7000000, 18000000, "", "Aprobado por Lorena el 25/3."]],
         "widths": {0: 40, 1: 16, 2: 14, 3: 14, 4: 14, 5: 14, 6: 40}, "formats": {2: "#,##0", 3: "#,##0", 4: "#,##0"}, "wrap": [6]},
    ],
}

# ---------------------------------------------------------------- P-26-05 Turismo Glaciar (Facundo)
S_GLACIAR = {
    "kind": "seguimiento", "client": "P5", "project": "P-26-05", "folder": "Invierno 2026",
    "file": "Seguimiento campaña invierno 2026 - Turismo Glaciar", "owner": "bs07", "fill": "1155CC", "when": T(2026, 6, 16, 17, 5),
    "title": "SEGUIMIENTO · CAMPAÑA INVIERNO 2026 · TURISMO GLACIAR",
    "subtitle": "Proyecto P-26-05 · Propuesta del 30/03/2026 aceptada el 13/04/2026 · Entrega: 10/06/2026 · Cuenta: Facundo Romero",
    "hitos": [
        ("Reunión de balance del invierno 2025 (videollamada)", "bs07", d(24, 3), d(24, 3), "Facundo Ibáñez y Lorena Vidal. Con Nicolás."),
        ("Propuesta enviada", "bs07", d(30, 3), d(30, 3), "$ 15.400.000 + IVA."),
        ("Comentarios de Turismo Glaciar", "Turismo Glaciar", d(10, 4), d(9, 4),
         "Lorena: tarifas del kit también en reales y presentación para vendedores de menos de 10 minutos."),
        ("Aprobación por mail", "Turismo Glaciar", d(10, 4), d(13, 4), "Facundo Ibáñez aprobó el lunes 13/4."),
        ("Factura anticipo 50% (A-1422)", "bs03", d(14, 4), d(14, 4), ""),
        ("Logística del viaje y permiso de filmación", "bs13", d(17, 4), d(20, 4),
         "Permiso del Parque Nacional gestionado por Turismo Glaciar. Alojamiento en la estancia."),
        ("Concepto y KV «Tres días de silencio»", "bs08", d(22, 4), d(22, 4), ""),
        ("Aprobación de KV", "Turismo Glaciar", d(24, 4), d(24, 4), ""),
        ("Presupuesto Faro Films (FF-26-076) aprobado", "bs13", ok_faro("P-26-05"), ok_faro("P-26-05"),
         "Jornada en estudio para el video de vendedores, con Facundo Ibáñez."),
        ("Viaje a El Calafate", "bs13", d(27, 4), d(27, 4), "Nicolás, Rocío y Camila. Cuatro días."),
        ("Jornada 1: navegación y pasarelas con nieve", "bs13", d(28, 4), d(28, 4), "Nevó la noche anterior."),
        ("Jornada 2: día en la estancia", "bs13", d(29, 4), d(30, 4), "Viento fuerte el 29: se grabó el jueves 30 y se volvió el viernes 1/5."),
        ("Edición de los reels 1 a 4", "bs13", d(15, 5), d(15, 5), ""),
        ("Banners y módulos del combo para el sitio (Emiliano Fernández)", "bs07", d(15, 5), d(18, 5), "Los publica el proveedor web de Turismo Glaciar."),
        ("Grabación en estudio: Facundo Ibáñez presenta el combo (Faro Films)", "bs13", d(25, 5), d(25, 5),
         "Feriado. Facundo vino a Buenos Aires por el workshop con agencias de Brasil. Video de 6 min para vendedores."),
        ("Mapa ilustrado del combo (Tomás Ponce)", "bs08", d(22, 5), d(26, 5), "Para el flyer de tarifas y la presentación."),
        ("Piezas estáticas en español y portugués (12)", "bs10", d(29, 5), d(29, 5), ""),
        ("Reels 5 a 8 y subtítulos ES / PT / EN", "bs13", d(29, 5), d(3, 6),
         "Lorena revisó el portugués con un operador de São Paulo: dos correcciones."),
        ("Kit bilingüe para agencias", "bs09", d(5, 6), d(5, 6), "Piezas editables, flyer de tarifas en pesos y reales, mapa y video para vendedores."),
        ("Entrega de todo el material", "bs07", d(10, 6), d(10, 6), ""),
        ("Factura saldo 50% (A-1441)", "bs03", d(10, 6), d(11, 6), ""),
        ("Envío del kit a las agencias", "Turismo Glaciar", d(12, 6), d(16, 6),
         "Lo mandó Lorena el martes 16 (el lunes 15 fue feriado) a 52 agencias de Argentina y Brasil."),
    ],
    "entregables": {
        "name": "Material", "subtitle": "8 reels, 12 piezas y kit bilingüe (propuesta del 30/03/2026).",
        "header": ["N°", "Entregable", "Idiomas", "Formato", "Entrega", "Estado", "Comentarios"],
        "rows": [
            ["R1", "Día 1 · Amanecer en el canal", "ES / PT / EN", "Reel 9:16, 35 s", d(15, 5), "Hecho", ""],
            ["R2", "Día 1 · Navegación frente a la pared norte", "ES / PT / EN", "Reel 9:16, 40 s", d(15, 5), "Hecho", ""],
            ["R3", "Día 1 · El primer crujido", "ES / PT / EN", "Reel 9:16, 30 s", d(15, 5), "Hecho", "Solo sonido ambiente."],
            ["R4", "Día 2 · Pasarelas con nieve", "ES / PT / EN", "Reel 9:16, 40 s", d(15, 5), "Hecho", ""],
            ["R5", "Día 2 · Chocolate caliente en el mirador", "ES / PT / EN", "Reel 9:16, 30 s", d(3, 6), "Hecho", ""],
            ["R6", "Día 3 · Cabalgata en la estancia", "ES / PT / EN", "Reel 9:16, 40 s", d(3, 6), "Hecho", "Material del jueves 30/4."],
            ["R7", "Día 3 · Cordero al asador y fogón", "ES / PT / EN", "Reel 9:16, 35 s", d(3, 6), "Hecho", ""],
            ["R8", "El combo en un minuto", "ES / PT / EN", "Reel 9:16, 60 s", d(3, 6), "Hecho", "Lorena: «este es el que piden los operadores»."],
            [1, "Lanzamiento del combo «Tres días de silencio»", "ES / PT", "Post", d(29, 5), "Hecho", ""],
            [2, "Día 1: la navegación", "ES / PT", "Carrusel", d(29, 5), "Hecho", ""],
            [3, "Día 2: pasarelas con nieve", "ES / PT", "Carrusel", d(29, 5), "Hecho", ""],
            [4, "Día 3: la estancia", "ES / PT", "Carrusel", d(29, 5), "Hecho", ""],
            [5, "Tarifas del combo en pesos y en reales", "ES / PT", "Post", d(29, 5), "Hecho", "Tarifas de Lorena del 26/5."],
            [6, "Qué llevar al glaciar en invierno", "ES / PT", "Carrusel", d(29, 5), "Hecho", ""],
            [7, "Vacaciones de invierno: fechas con lugar", "ES / PT", "Historias (3)", d(29, 5), "Hecho", ""],
            [8, "Pasajeros 2025 cuentan su día", "ES / PT", "Post", d(29, 5), "Hecho", "Con autorización de los pasajeros."],
            [9, "Último cupo de julio", "ES / PT", "Historias (3)", d(29, 5), "Hecho", ""],
            [10, "Banner web: el combo (home)", "ES / PT", "Banner 1920 × 600", d(18, 5), "Hecho", ""],
            [11, "Banner web: tarifas de invierno", "ES / PT", "Banner 1920 × 600", d(18, 5), "Hecho", ""],
            [12, "Banner web: página para Brasil", "PT", "Banner 1920 × 600", d(18, 5), "Hecho", ""],
            ["K1", "Flyer de tarifas del combo", "ES / PT", "PDF editable", d(5, 6), "Hecho", ""],
            ["K2", "Piezas editables para agencias (6)", "ES / PT", "Plantillas", d(5, 6), "Hecho", ""],
            ["K3", "Video para vendedores con Facundo Ibáñez", "ES, subt. PT", "MP4 6 min", d(5, 6), "Hecho", "Reemplaza la presentación."],
            ["K4", "Mapa ilustrado del combo", "ES / PT", "PDF y PNG", d(5, 6), "Hecho", ""],
        ],
        "widths": {0: 6, 1: 44, 2: 14, 3: 18, 4: 12, 5: 10, 6: 40}, "formats": {4: DF}, "wrap": [1, 6],
        "status": (5, ST), "validation": (5, VAL),
    },
    "costos": {"notas": {"S11": "Banners y módulos del combo para el sitio", "S02": "Mapa ilustrado del combo",
                         "S17": "Catering de la grabación del 25/5", "S18": "Remito del 25/5, devolución el 26/5",
                         "S15": "FF-26-076: grabación en estudio + color y mezcla de los reels"}},
}

# ---------------------------------------------------------------- P-26-08 Kunan Tech (Julieta)
S_KUNAN = {
    "kind": "seguimiento", "client": "P9", "project": "P-26-08", "folder": "App launch 2026", "file": "Seguimiento Kunan app",
    "owner": "bs05", "fill": "B45F06", "when": T(2026, 10, 28, 16, 50),
    "title": "SEGUIMIENTO · LANZAMIENTO DE APP · KUNAN TECH",
    "subtitle": "Proyecto P-26-08 · Propuesta v2 aceptada el 01/06/2026 (tope del directorio: $ 30 M + IVA) · Entrega: 15/09/2026 · "
                "Cuenta: Julieta Sosa",
    "hitos": [
        ("Primera reunión en Córdoba", "bs05", d(12, 5), d(12, 5), "Bruno Salvatierra (CFO), Ezequiel Barros (CEO) y Sofía Arguello. Fui con Tomás."),
        ("Propuesta v1", "bs05", d(18, 5), d(17, 5), "$ 32.315.000 + IVA. Salió el domingo a la noche."),
        ("Llamada con Bruno Salvatierra (CFO)", "bs05", None, d(20, 5), "El directorio fija un tope de $ 30 M + IVA para esta etapa."),
        ("Propuesta v2 FINAL", "bs05", d(22, 5), d(24, 5), "$ 29.400.000 + IVA: 4 reels, 12 piezas y media jornada de fotos."),
        ("Aprobación y acuerdo de confidencialidad", "Kunan Tech", d(29, 5), d(1, 6), "NDA firmado el 1/6 por Bruno (apoderado) y por mí."),
        ("Factura anticipo 50% (A-1438)", "bs03", d(2, 6), d(2, 6), ""),
        ("Kick-off en Córdoba con producto y marketing", "bs05", d(4, 6), d(4, 6),
         "Recibimos el prototipo y las métricas de la beta. Ezequiel pide papelería con la marca nueva para el equipo comercial."),
        ("Presupuesto Faro Films (FF-26-080) aprobado", "bs13", ok_faro("P-26-08"), ok_faro("P-26-08"), "Rodaje en estudio para los reels."),
        ("Marca: presentación de dos rutas", "bs08", d(17, 6), d(17, 6), ""),
        ("Elección de ruta", "Kunan Tech", d(19, 6), d(23, 6), "Ezequiel quiso ver las dos rutas aplicadas al ícono. Eligen la ruta B."),
        ("Manual de marca", "bs08", d(13, 7), d(14, 7), ""),
        ("Concepto y KV «Lo tuyo, separado»", "bs02", d(17, 7), d(17, 7), ""),
        ("UI kit v1 para desarrollo", "bs09", d(31, 7), d(31, 7), "Revisión quincenal con Sofía y el equipo de producto."),
        ("Fotos con usuarios de la beta en Córdoba (Matías Ferrán)", "bs13", d(30, 7), d(6, 8),
         "Media jornada: almacén, peluquería y kinesióloga en barrio General Paz. Se movió por la agenda de los usuarios."),
        ("Fichas de tiendas: capturas y textos", "bs09", d(21, 8), d(21, 8), ""),
        ("Presupuesto Gráfica Belgrano 7838 aprobado", "bs08", ok_imp("P-26-08"), ok_imp("P-26-08"), "Papelería para el equipo comercial de Kunan."),
        ("Rodaje en estudio para los reels (Faro Films)", "bs13", d(28, 8), d(28, 8), "Manos, mostradores y pantallas. Remito de Rental del 28/8."),
        ("Animación 3D del ícono (Marcos Cabrera)", "bs09", d(2, 9), d(4, 9), "Pantalla de inicio y cierre de los reels."),
        ("Reels 1 a 4 y 12 piezas aprobados", "Kunan Tech", d(2, 9), d(4, 9), "Sofía y Agustín. Un cambio de texto en el reel 2."),
        ("Lanzamiento en tiendas", "Kunan Tech", d(8, 9), d(8, 9), ""),
        ("Entrega final de archivos (marca, UI kit, campaña)", "bs05", d(15, 9), d(15, 9), "Remito firmado por Sofía (en esta carpeta)."),
        ("Factura saldo 50% (A-1470)", "bs03", d(15, 9), d(16, 9), ""),
        ("Reunión de cierre", "bs05", None, d(30, 9), "Con Valeria. Bruno anticipa que pueden demorar el pago del saldo."),
        ("Cobro del saldo (A-1470)", "bs03", d(6, 10), None,
         "Vencida. El 28/10 Bruno pidió esperar al cierre de su ronda de inversión (estimado: enero 2027).", "Pendiente"),
    ],
    "entregables": {
        "name": "Entregables", "subtitle": "Alcance de la propuesta v2 (24/05/2026).",
        "header": ["Entregable", "Detalle", "Cant.", "Responsable", "Entrega", "Estado"],
        "rows": [
            ["Marca de producto", "Logo, paleta, tipografía e íconos (ruta B); manual de 28 páginas", "1", "Rocío Benítez", d(14, 7), "Hecho"],
            ["Sistema visual de la app", "UI kit: 84 componentes, 26 íconos, 9 ilustraciones y 14 pantallas clave", "40 h", "Ignacio Vera",
             d(31, 7), "Hecho"],
            ["Concepto y key visual", "«Lo tuyo, separado»: KV, manifiesto y guía de aplicación", "1", "Tomás Ledesma", d(17, 7), "Hecho"],
            ["Fotos con usuarios de la beta", "Media jornada en Córdoba, 40 fotos editadas", "1/2 jornada", "Nicolás Herrera", d(14, 8), "Hecho"],
            ["Reels de lanzamiento", "Guion, edición y subtítulos", "4", "Nicolás Herrera", d(4, 9), "Hecho"],
            ["Piezas estáticas", "Redes, tiendas de apps y comercios", "12", "Camila Ortiz", d(4, 9), "Hecho"],
            ["Fichas de tiendas", "Ícono, capturas y textos para las dos tiendas", "2", "Ignacio Vera", d(21, 8), "Hecho"],
            ["Kit para comercios de Kunan Cobros", "Mail, banner del panel y guía (las piezas adicionales las arma Kunan)", "1",
             "Ignacio Vera", d(4, 9), "Hecho"],
            ["Archivos finales", "Originales abiertos y UI kit en la app de diseño de Kunan", "—", "Julieta Sosa", d(15, 9), "Hecho"],
        ],
        "widths": {0: 30, 1: 60, 2: 10, 3: 18, 4: 12, 5: 10}, "formats": {4: DF}, "wrap": [1],
        "status": (5, ST), "validation": (5, VAL),
    },
    "costos": {"notas": {"S01": "Media jornada con usuarios de la beta (6/8, Córdoba)", "S17": "Catering del rodaje del 28/8",
                         "S18": "Remito del 28/8", "S14": "Animación 3D del ícono",
                         "S15": "FF-26-080: rodaje en estudio + post de los 4 reels",
                         "S16": "Presup. 7838: papelería para el equipo comercial (pedido de Ezequiel en el kick-off)"}},
}

# ---------------------------------------------------------------- P-26-09 Día del Niño 2026 (Agustina)
S_DDN = {
    "kind": "seguimiento", "client": "R1", "project": "P-26-09", "folder": "Día del Niño 2026", "file": "Seguimiento DDN 2026",
    "owner": "bs06", "fill": "38761D", "when": T(2026, 9, 1, 15, 10),
    "title": "SEGUIMIENTO · DÍA DEL NIÑO 2026 «LA MERIENDA MÁS LARGA» · LÁCTEOS DEL PLATA",
    "subtitle": "Proyecto P-26-09 · Propuesta del 13/06/2026 aprobada el 23/06/2026 · Cierre: 14/08/2026 · Cuenta: Agustina Paz · "
                "Pauta M-06 aparte (Florencia)",
    "hitos": [
        ("Brief de Lácteos por mail", "Lácteos del Plata", None, d(2, 6), "Gabriela Funes. Propuesta pedida para el viernes 12/6."),
        ("Reunión de arranque (videollamada)", "bs06", d(4, 6), d(4, 6), "Gabriela Funes y Silvia Correa (Legales). Por nosotros: Agustina y Tomás."),
        ("Propuesta enviada", "bs06", d(12, 6), d(13, 6), "Salió el sábado 13/6 a la mañana."),
        ("Comentarios de Lácteos", "Lácteos del Plata", d(17, 6), d(17, 6), "Gabi: OK al concepto. Silvia quiere ver el guion antes del casting."),
        ("Aprobación y orden de compra", "Lácteos del Plata", d(19, 6), d(29, 6),
         "Gabi aprobó el martes 23/6. La OC-4500123524 supera los $ 20 M y la firma la Gerencia General: tiene fecha "
         "sábado 27/6 y llegó el lunes 29/6."),
        ("Factura anticipo 50% (A-1443)", "bs03", d(24, 6), d(24, 6), "Salió el 24/6, antes que la OC."),
        ("Kick-off con Legales", "bs06", d(25, 6), d(25, 6),
         "Criterios de la Ley 27.642 con Silvia: le hablamos a adultos, envases con sellos visibles, sin personajes."),
        ("Guion del spot y de los reels a Legales", "bs11", d(29, 6), d(29, 6), "Ronda 1."),
        ("Presupuesto Faro Films (FF-26-077) aprobado", "bs13", ok_faro("P-26-09"), ok_faro("P-26-09"), "Una jornada de rodaje con casting de familias."),
        ("Guion aprobado por Legales", "Lácteos del Plata", d(3, 7), d(8, 7),
         "Dos rondas: Silvia pidió sacar la torta de cumpleaños y que el yogur aparezca solo en manos de adultos."),
        ("Rodaje del spot y de los reels (Faro Films)", "bs13", d(14, 7), d(14, 7), "Casa en Villa Urquiza. Familias de casting, adultos en primer plano."),
        ("Jornada de fotos de merienda y producto", "bs08", d(15, 7), d(15, 7), "Misma locación."),
        ("Locución del spot y de los reels (Emiliano Toledo)", "bs13", d(17, 7), d(17, 7), ""),
        ("Material de supermercado: afiche y cartel de góndola", "bs09", d(17, 7), d(17, 7), "Imprime Lácteos con su proveedor."),
        ("Spot 30\" y cortes de 15\" y 6\" aprobados por Legales", "Lácteos del Plata", d(22, 7), d(22, 7), "Silvia: sellos más grandes en el plano final."),
        ("Salida al aire: spot, redes y pauta M-06", "bs06", d(27, 7), d(27, 7), "TV regional en Córdoba (compra Lácteos) y digital. Pauta del 27/7 al 16/8."),
        ("Pantallas de vía pública en Córdoba y Rosario", "bs09", d(31, 7), d(31, 7), "Archivos a los medios de Lácteos. Al aire del 3 al 16/8."),
        ("Reel #2 «La tarde de la abuela»", "bs13", d(5, 8), d(5, 8), ""),
        ("Reel #3 «El domingo sin reloj»", "bs13", d(14, 8), d(14, 8), ""),
        ("Entrega de originales y cierre", "bs06", d(14, 8), d(14, 8), ""),
        ("Día del Niño", "Lácteos del Plata", d(16, 8), d(16, 8), "Domingo."),
        ("Factura saldo 50% (A-1460)", "bs03", d(14, 8), d(18, 8), "El lunes 17/8 fue feriado."),
        ("Refacturación de la pauta M-06", "bs14", d(1, 9), d(1, 9), "ARS 7.500.000 (Meta 4,5 M y Google 3 M) + fee 10%."),
    ],
    "entregables": {
        "name": "Piezas", "subtitle": "Spot 30\" con cortes, 3 reels y 12 piezas (8 redes, 2 vía pública, 2 supermercados). "
                                      "Todo con OK de Legales antes de salir.",
        "header": ["N°", "Pieza", "Formato", "Canal", "Salida", "OK Legales", "Estado", "Comentarios"],
        "rows": [
            ["S1", "Spot «La merienda más larga» 30\"", "Video 16:9", "TV regional Córdoba + YouTube", d(27, 7), d(22, 7), "Hecho", ""],
            ["S2", "Corte de 15\"", "Video 16:9 y 9:16", "YouTube + Meta", d(27, 7), d(22, 7), "Hecho", ""],
            ["S3", "Corte de 6\"", "Bumper", "YouTube", d(27, 7), d(22, 7), "Hecho", ""],
            ["R1", "La merienda más larga del año", "Reel 30 s", "IG + FB", d(27, 7), d(22, 7), "Hecho", "Corte vertical del spot."],
            ["R2", "La merienda más larga #2: la tarde de la abuela", "Reel 30 s", "IG + FB", d(5, 8), d(31, 7), "Hecho", ""],
            ["R3", "La merienda más larga #3: el domingo sin reloj", "Reel 30 s", "IG + FB", d(14, 8), d(10, 8), "Hecho", ""],
            [1, "Estirá la merienda: domingo 16 de agosto (KV)", "Post", "IG + FB", d(27, 7), d(22, 7), "Hecho", ""],
            [2, "5 ideas para estirar la merienda", "Carrusel 6 placas", "IG", d(29, 7), d(22, 7), "Hecho", "Fotos del 15/7."],
            [3, "¿Qué merendabas con tus viejos?", "Historias (3)", "IG", d(31, 7), d(24, 7), "Hecho", "Segmentado a adultos."],
            [4, "La merienda en familia, sin reloj", "Post", "IG + FB", d(3, 8), d(29, 7), "Hecho", ""],
            [5, "Recetas para la merienda del domingo 16", "Carrusel 4 placas", "IG", d(7, 8), d(31, 7), "Hecho",
             "Silvia: sin chicos en las placas de producto."],
            [6, "La merienda con yogur natural", "Post", "IG + FB", d(10, 8), d(5, 8), "Hecho", "Producto sin sellos."],
            [7, "La lista de la merienda del domingo", "Historias (3)", "IG", d(12, 8), d(7, 8), "Hecho", ""],
            [8, "Feliz Día del Niño: hoy, la merienda más larga", "Post", "IG + FB", d(16, 8), d(12, 8), "Hecho", "KV de cierre."],
            [9, "Pantalla Córdoba capital", "Video 10\" sin audio", "Vía pública", d(3, 8), d(29, 7), "Hecho", ""],
            [10, "Pantalla Rosario", "Video 10\" sin audio", "Vía pública", d(3, 8), d(29, 7), "Hecho", ""],
            [11, "Afiche 50 × 70", "PDF imprenta", "Supermercados", d(20, 7), d(17, 7), "Hecho", "Imprime Lácteos."],
            [12, "Cartel de góndola", "PDF imprenta", "Supermercados", d(20, 7), d(17, 7), "Hecho", "Imprime Lácteos."],
        ],
        "widths": {0: 6, 1: 44, 2: 18, 3: 24, 4: 12, 5: 12, 6: 10, 7: 36}, "formats": {4: DF, 5: DF}, "wrap": [1, 7],
        "status": (6, ST), "validation": (6, VAL),
    },
    "costos": {"notas": {"S06": "Locución del spot y de los reels (17/7)", "S17": "Catering del rodaje (14/7) y de las fotos (15/7)",
                         "S18": "Luces del rodaje del 14/7", "S15": "FF-26-077: spot 30\" + cortes, música original",
                         "S08": "Guiones de los reels y textos de piezas (rondas con Legales)"}},
}

# ---------------------------------------------------------------- P-26-12 Hotel Alameda (Julieta)
S_ALAMEDA = {
    "kind": "seguimiento", "client": "P2", "project": "P-26-12", "folder": "Temporada alta 2026",
    "file": "Alameda - seguimiento temporada alta", "owner": "bs05", "fill": "B45F06", "when": T(2026, 10, 13, 12, 15),
    "title": "SEGUIMIENTO · TEMPORADA ALTA 2026 · HOTEL ALAMEDA",
    "subtitle": "Proyecto P-26-12 · Propuesta del 24/07/2026 aceptada el 03/08/2026 · Entrega: 09/10/2026 · Cuenta: Julieta Sosa",
    "hitos": [
        ("Reunión con Pilar y Gonzalo (videollamada)", "bs05", d(16, 7), d(16, 7), "Con Rocío."),
        ("Propuesta enviada", "bs05", d(24, 7), d(24, 7), "$ 12.300.000 + IVA, viáticos a Salta incluidos."),
        ("Comentarios del hotel", "Hotel Alameda", d(31, 7), d(30, 7), "Gonzalo pide sumar la tarifa de semana al mail a huéspedes."),
        ("Aprobación por mail", "Hotel Alameda", d(31, 7), d(3, 8), "Pilar aprobó el lunes 3/8."),
        ("Factura anticipo 50% (A-1458)", "bs03", d(4, 8), d(4, 8), ""),
        ("Plan de fotos: lista de tomas y huéspedes", "bs08", d(7, 8), d(7, 8), "Con Gonzalo. Dos parejas de huéspedes aceptaron participar."),
        ("Presupuesto Faro Films (FF-26-083) aprobado", "bs13", ok_faro("P-26-12"), ok_faro("P-26-12"), "Inserts de mesa en estudio para los reels 3 y 4."),
        ("Jornada 1 en Salta: habitaciones Patio, desayuno y patio", "bs08", d(18, 8), d(18, 8),
         "Rocío, Nicolás, Camila y Bruno Castro. El hotel alojó al equipo dos noches."),
        ("Jornada 2 en Salta: ciudad y recorridos", "bs13", d(19, 8), d(19, 8), "Cerro San Bernardo, plaza 9 de Julio y mercado. Viento a la tarde."),
        ("Banco de fotos editado (60)", "bs08", d(28, 8), d(28, 8), ""),
        ("Reels 1 y 2 aprobados", "Hotel Alameda", d(4, 9), d(8, 9), ""),
        ("Ilustraciones: tarjeta de bienvenida y menú del patio (Tomás Ponce)", "bs08", d(4, 9), d(9, 9), "Mapa a pie del centro desde el hotel."),
        ("Mail a huéspedes 2024-2026 con tarifa de semana", "bs10", d(10, 9), d(10, 9), "Lo envía el hotel desde su sistema."),
        ("Kit para agencias: ficha, tarifario de temporada y presentación", "bs09", d(9, 9), d(11, 9), "Tarifas definitivas de Gonzalo el 9/9."),
        ("Plano animado del centro (Marcos Cabrera)", "bs13", d(11, 9), d(11, 9), "Para el reel 3 «A pie desde el patio»."),
        ("Envío del kit a las 12 agencias receptivas", "Hotel Alameda", d(15, 9), d(14, 9), "Lo mandó Gonzalo."),
        ("Rodaje de inserts en estudio (Faro Films)", "bs13", d(23, 9), d(23, 9),
         "Desayuno salteño, vinos de altura, tejidos y cerámica. Luces de Rental Luz y Cámara."),
        ("Locución de los reels 3 y 4 (Emiliano Toledo)", "bs13", d(30, 9), d(2, 10), ""),
        ("Piezas estáticas (12): redes, mail y banners", "bs10", d(2, 10), d(2, 10), ""),
        ("Reels 3 y 4 aprobados", "Hotel Alameda", d(2, 10), d(6, 10), "Pilar pidió cambiar la música del reel 4."),
        ("Entrega final de archivos", "bs05", d(9, 10), d(9, 10), ""),
        ("Factura saldo 50% (A-1477)", "bs03", d(9, 10), d(13, 10), "El lunes 12/10 fue feriado."),
    ],
    "entregables": {
        "name": "Piezas", "subtitle": "4 reels, 12 piezas, banco de 60 fotos, kit para agencias y material del hotel.",
        "header": ["N°", "Pieza", "Formato", "Uso", "Entrega", "Estado", "Comentarios"],
        "rows": [
            ["R1", "Salta empieza en el patio", "Reel 30 s", "Redes del hotel", d(8, 9), "Hecho", ""],
            ["R2", "Las habitaciones Patio", "Reel 30 s", "Redes del hotel", d(8, 9), "Hecho", ""],
            ["R3", "A pie desde el patio", "Reel 40 s", "Redes del hotel", d(6, 10), "Hecho", "Con el plano animado."],
            ["R4", "Desayuno salteño", "Reel 30 s", "Redes del hotel", d(6, 10), "Hecho", "Cambio de música (Pilar)."],
            [1, "Primavera en Salta: tarifa de semana", "Post", "Redes", d(10, 9), "Hecho", ""],
            [2, "Las habitaciones Patio, renovadas", "Carrusel", "Redes", d(10, 9), "Hecho", ""],
            [3, "El desayuno bajo el naranjo", "Post", "Redes", d(10, 9), "Hecho", ""],
            [4, "Tres caminatas desde el hotel", "Carrusel", "Redes", d(2, 10), "Hecho", ""],
            [5, "Reservá directo: mejor tarifa garantizada", "Historias (3)", "Redes", d(2, 10), "Hecho", "Gonzalo: link al motor de reservas."],
            [6, "Noviembre en Salta", "Post", "Redes", d(2, 10), "Hecho", ""],
            [7, "El aljibe y su historia", "Carrusel", "Redes", d(2, 10), "Hecho", ""],
            [8, "Fin de semana largo de noviembre", "Historias (3)", "Redes", d(2, 10), "Hecho", ""],
            [9, "Mail a huéspedes: tarifa de semana", "Mail", "Base de huéspedes", d(10, 9), "Hecho", ""],
            [10, "Banner home del sitio", "Banner web", "Sitio de reservas", d(2, 10), "Hecho", ""],
            [11, "Banner tarifa de semana", "Banner web", "Sitio de reservas", d(2, 10), "Hecho", ""],
            [12, "Banner habitaciones Patio", "Banner web", "Sitio de reservas", d(2, 10), "Hecho", ""],
            ["F", "Banco de fotos editadas (60)", "JPG alta + web", "Redes, sitio y agencias", d(28, 8), "Hecho", ""],
            ["K", "Kit para agencias: ficha, tarifario y presentación", "PDF + carpeta", "12 agencias receptivas", d(11, 9), "Hecho", ""],
            ["H1", "Tarjeta de bienvenida con mapa ilustrado", "PDF imprenta", "Hotel", d(9, 9), "Hecho", "Imprime el hotel."],
            ["H2", "Menú del patio", "PDF imprenta", "Hotel", d(9, 9), "Hecho", "Imprime el hotel."],
        ],
        "widths": {0: 6, 1: 44, 2: 16, 3: 22, 4: 12, 5: 10, 6: 36}, "formats": {4: DF}, "wrap": [1, 6],
        "status": (5, ST), "validation": (5, VAL),
    },
    "costos": {"notas": {"S02": "Ilustraciones de la tarjeta de bienvenida y del menú", "S14": "Plano animado del centro (reel 3)",
                         "S17": "Catering del rodaje del 23/9", "S18": "Remito del 23/9",
                         "S15": "FF-26-083: inserts en estudio + color de los 4 reels", "S06": "Locución de los reels 3 y 4"}},
}

# ---------------------------------------------------------------- P-26-13 Andina Farma Dermandi (Julieta)
DERM = [  # producto, necesidad, envase, regulatorios OK, arte final
    ("Dermandi Gel de limpieza facial", "Limpieza", "Pomo 200 ml", d(10, 11), d(20, 11)),
    ("Dermandi Sérum ácido hialurónico", "Hidratación", "Gotero 30 ml", d(10, 11), d(20, 11)),
    ("Dermandi Crema hidratante FPS 30", "Hidratación", "Airless 50 g", d(10, 11), d(24, 11)),
    ("Dermandi Crema de noche reparadora", "Reparación", "Pote 50 g", d(6, 11), d(20, 11)),
    ("Dermandi Solar FPS 50 toque seco", "Protección solar", "Pomo 60 ml", d(10, 11), d(24, 11)),
    ("Dermandi Solar FPS 50 con color", "Protección solar", "Pomo 50 ml", d(10, 11), d(25, 11)),
    ("Dermandi Emulsión corporal reparadora", "Reparación", "Frasco con válvula 400 ml", d(6, 11), d(20, 11)),
    ("Dermandi Crema de manos", "Reparación", "Pomo 75 ml", d(6, 11), d(20, 11)),
    ("Dermandi Bálsamo labial FPS 15", "Protección solar", "Stick 4 g", d(10, 11), d(25, 11)),
]

S_ANDINA = {
    "kind": "seguimiento", "client": "P1", "project": "P-26-13", "folder": "Dermandi - packaging", "file": "Seguimiento Dermandi pack",
    "owner": "bs05", "fill": "B45F06", "when": T(2026, 12, 1, 10, 5),
    "title": "SEGUIMIENTO · PACKAGING DERMANDI · ANDINA FARMA",
    "subtitle": "Proyecto P-26-13 · Propuesta v2 aceptada el 24/08/2026 con OC · Entrega: 27/11/2026 · Cuenta: Julieta Sosa · "
                "9 productos (Agua micelar y Contorno de ojos pasan a 2027)",
    "hitos": [
        ("Reunión de arranque en la planta de Munro", "bs05", d(23, 7), d(23, 7),
         "Silvina Roldán, Gabriel Ocampo y Asuntos Regulatorios. Fuimos con Tomás y Rocío."),
        ("Propuesta v1", "bs05", d(30, 7), d(30, 7), "$ 37.546.000 + IVA. 11 productos."),
        ("Definición de Marketing y Compras", "Andina Farma", None, d(7, 8),
         "Agua micelar y Contorno de ojos pasan a una segunda etapa en 2027: de 11 a 9 productos."),
        ("Propuesta v2", "bs05", d(11, 8), d(11, 8), "$ 33.600.000 + IVA. Entrega a fines de noviembre."),
        ("Orden de compra", "Andina Farma", d(24, 8), d(24, 8), "OC de Compras (Ariel Domínguez), autorizada por Gabriel Ocampo."),
        ("Factura anticipo 50% (A-1461)", "bs03", d(25, 8), d(25, 8), "Pago a 45 días."),
        ("Kick-off en Munro con Producto, Regulatorios y Compras", "bs05", d(27, 8), d(27, 8), "Troqueles y proveedores de envases."),
        ("Presupuesto Faro Films (FF-26-088) aprobado", "bs13", ok_faro("P-26-13"), ok_faro("P-26-13"), "Dos jornadas de fotos y video de texturas."),
        ("Recorrida por farmacias (CABA y zona norte)", "bs08", d(1, 9), d(2, 9), "Rocío con Silvina, dos días."),
        ("Exploración: 3 rutas sobre 3 productos testigo", "bs02", d(18, 9), d(18, 9),
         "Gel de limpieza, Crema hidratante FPS 30 y Solar FPS 50 toque seco."),
        ("Elección de ruta", "Andina Farma", d(25, 9), d(29, 9), "Ruta 2 «Piel en calma». Gabriel pide probar un verde más frío."),
        ("Panel con 8 farmacéuticos", "bs08", d(8, 10), d(8, 10),
         "En la planta, con maquetas de la ruta elegida. Cambios: nombre del producto más grande y tipo de piel en el frente."),
        ("Desarrollo de los 9 estuches y envases", "bs09", d(30, 10), d(30, 10), ""),
        ("Presupuesto Gráfica Belgrano 7902 aprobado", "bs08", ok_imp("P-26-13"), ok_imp("P-26-13"), "Maquetas para la convención y prueba de color certificada."),
        ("Animaciones de producto para la landing (Victoria Cabrera)", "bs09", d(6, 11), d(6, 11), ""),
        ("Revisión de Asuntos Regulatorios", "Andina Farma", d(6, 11), d(10, 11),
         "Dra. Benavídez: corregir leyendas del Solar con color, del Bálsamo labial y de los productos de hidratación."),
        ("Jornadas de fotos y video de texturas (Faro Films)", "bs13", d(22, 10), d(11, 11),
         "11 y 12/11. Se esperaron los envases primarios definitivos, que llegaron de Compras el 4/11."),
        ("Pruebas de color en imprenta", "bs08", d(18, 11), d(19, 11), "Rocío en la imprenta del proveedor de estuches, con Compras."),
        ("Landing Dermandi y fichas para farmacias online (Emiliano Fernández)", "bs09", d(20, 11), d(24, 11), "La publica el equipo web de Andina."),
        ("Maquetas impresas para la convención (30 juegos)", "bs08", deliv_imp("P-26-13"), deliv_imp("P-26-13"),
         "Gráfica Belgrano las entregó directo en la planta de Munro."),
        ("Entrega de artes finales de los 9 productos", "bs05", d(27, 11), d(27, 11), "Acta firmada por Silvina Roldán (en esta carpeta)."),
        ("Factura saldo 50% (A-1486)", "bs03", d(27, 11), d(30, 11), ""),
        ("Convención de visitadores médicos", "Andina Farma", d(10, 12), None, "Llevan las 30 maquetas y el video de texturas.", "Pendiente"),
    ],
    "entregables": {
        "name": "SKU", "subtitle": "Estuche y envase primario por producto. Textos regulatorios provistos por Andina Farma.",
        "header": ["N°", "Producto", "Necesidad", "Envase primario", "OK Regulatorios", "Arte final", "Estado", "Comentarios"],
        "rows": [[i, p, n, e, rg, af, "Hecho", ""] for i, (p, n, e, rg, af) in enumerate(DERM, 1)] + [
            [10, "Dermandi Agua micelar", "Limpieza", "Frasco 400 ml", None, None, "Cancelado", "Pasa a 2027 (definición del 7/8)."],
            [11, "Dermandi Contorno de ojos", "Hidratación", "Pomo 15 ml", None, None, "Cancelado", "Pasa a 2027 (definición del 7/8)."]],
        "widths": {0: 5, 1: 38, 2: 16, 3: 24, 4: 14, 5: 12, 6: 11, 7: 34}, "formats": {4: DF, 5: DF}, "wrap": [1, 7],
        "status": (6, ST), "validation": (6, VAL),
    },
    "costos": {"notas": {"S03": "Animaciones de producto para la landing", "S17": "Catering de las jornadas del 11 y 12/11",
                         "S18": "Remito del 11/11", "S15": "FF-26-088: 2 jornadas de texturas + post",
                         "S11": "Landing Dermandi y 9 fichas para farmacias online",
                         "S16": "Presup. 7902: maquetas para la convención y prueba de color certificada"}},
}

# ====================================================================================================================
# SIGNED DELIVERY CERTIFICATES (acta)
# ====================================================================================================================

A_AROMOS = {
    "kind": "acta", "client": "P10", "project": "P-26-01", "folder": "Sitio web 2026", "file": "Acta conformidad sitio web firmada",
    "issuer": "brote", "doc_label": "ACTA DE ENTREGA", "numero": "0002/2026", "fecha": d(30, 4),
    "lugar": "Pilar, Provincia de Buenos Aires", "scan_when": T(2026, 5, 4, 9, 12),
    "title": "ACTA DE ENTREGA Y CONFORMIDAD<br/>Sitio web institucional",
    "intro": "En Pilar, a los treinta días del mes de abril de 2026, BROTE SUR COMUNICACIÓN S.R.L. (la Agencia) entrega a la "
             "ASOCIACIÓN CIVIL COLEGIO BILINGÜE LOS AROMOS, CUIT 30-35171490-1 (el Colegio), el sitio web institucional "
             "desarrollado según la propuesta versión 2 del 30/01/2026, aceptada el 09/02/2026. El sitio quedó publicado en "
             "www.losaromos.edu.ar el 29/04/2026. Se detallan los entregables:",
    "partes": [("Cliente", "Asociación Civil Colegio Bilingüe Los Aromos · Ruta 25 km 2,5, Pilar"),
               ("Proyecto", "Nuevo sitio web institucional"),
               ("Referencia", "Propuesta v2 del 30/01/2026 · Factura B 00003-00000228 (anticipo 50%)"),
               ("Responsables", "Por el Colegio: Mónica Duarte (Admisiones) · Por la Agencia: Facundo Romero (cuentas)")],
    "items": [(1, "Sitio institucional de 8 secciones (Inicio, El colegio, Niveles, Admisiones, Vida escolar, Novedades, Familias "
                  "y Contacto) en administrador de contenidos", "En línea"),
              (1, "Versión en inglés de Inicio y Admisiones, con selector de idioma", "En línea"),
              (1, "Formulario de admisión con aviso a Admisiones y descarga de consultas en planilla", "En línea"),
              (1, "Agenda de visitas con cupos por fecha y nivel, confirmación y recordatorio por mail", "En línea"),
              (1, "Video de portada para la Home (40 s), rodado en el colegio el 14/04/2026", "MP4 + versión liviana web"),
              (2, "Encuentros de capacitación para la carga de contenidos (16/04 y 23/04)", "Realizados en el colegio"),
              (7, "Usuarios del administrador (2 perfiles: administrador y editor)", "Accesos entregados a Dirección"),
              (1, "Manual de uso del administrador (18 páginas)", "PDF"),
              (1, "Credenciales, respaldo inicial y documentación técnica", "Sobre cerrado a Administración")],
    "obs": ["1. El Colegio declara haber recibido los entregables detallados y presta conformidad con el sitio publicado. La "
            "presente habilita la facturación del saldo (50%).",
            "2. Garantía de corrección de errores: 60 días corridos desde la puesta en línea (hasta el 28/06/2026). No incluye "
            "cambios de diseño ni secciones nuevas.",
            "3. Hosting y dominio a cargo del Colegio. Los datos de los formularios quedan en el hosting del Colegio; la Agencia "
            "no conserva copias."],
    "firmas": [{"rol": "Por el Colegio (representación legal)", "nombre": "Ricardo Arana", "dni": dni("Ricardo Arana"),
                "fecha": "30/04/2026", "hand": "Recibido conforme. M. Duarte (Admisiones)",
                "stamp": ["ASOC. CIVIL COLEGIO BILINGÜE LOS AROMOS", "PRESIDENCIA", "Pilar - Bs. As."], "stamp_color": "#1F3F7A"},
               {"rol": "Por Brote Sur Comunicación S.R.L.", "nombre": "Facundo Romero", "dni": dni("Facundo Romero"),
                "fecha": "30/04/2026", "color": "#202020"}],
}

A_FERRARI = {
    "kind": "acta", "client": "P4", "project": "P-26-04", "folder": "Identidad + web 2026",
    "file": "Acta de entrega Estudio Ferrari 12-06 (firmada)", "issuer": "brote", "doc_label": "ACTA DE ENTREGA",
    "numero": "0006/2026", "fecha": d(12, 6), "scan_when": T(2026, 6, 15, 10, 40),
    "title": "ACTA DE ENTREGA Y CONFORMIDAD<br/>Identidad y sitio web",
    "intro": "En la Ciudad Autónoma de Buenos Aires, a los doce días del mes de junio de 2026, BROTE SUR COMUNICACIÓN S.R.L. "
             "entrega a ESTUDIO FERRARI & ASOCIADOS S.C., CUIT 30-91576603-6, los trabajos de identidad y sitio web de la "
             "propuesta del 19/03/2026, aceptada el 06/04/2026, según el siguiente detalle:",
    "partes": [("Cliente", "Estudio Ferrari & Asociados S.C. · Tucumán 1455, piso 8 B, CABA"),
               ("Proyecto", "Sitio web e identidad"), ("Referencia", "Propuesta del 19/03/2026 · Factura A 00003-00001421 (anticipo 50%)")],
    "items": [(1, "Logotipo (ruta elegida: evolución del monograma) en versiones color, negativo y monocromo", "AI, PDF, SVG y PNG"),
              (1, "Guía de uso de marca, 12 páginas, con paleta y tipografías (alternativas gratuitas para Word)", "PDF"),
              (3, "Papelería: tarjeta, hoja membretada y sobre", "PDF para imprenta"),
              (22, "Firmas de mail personalizadas", "HTML + instructivo"),
              (2, "Plantillas: informe mensual al cliente (Word) y presentación, con ejemplos armados", ".dotx y .potx"),
              (1, "Sitio web de 5 secciones (Inicio, Servicios, El estudio, Novedades y Contacto) en administrador de contenidos",
               "En línea desde el 11/06/2026"),
              (1, "Formulario de contacto con aviso al socio de cada área y calendario de vencimientos editable", "En línea"),
              (1, "Migración del dominio estudioferrari.com.ar y accesos al administrador", "Credenciales a Laura Ferrari")],
    "obs": ["El Estudio presta conformidad con los trabajos recibidos; la presente habilita la facturación del saldo (50%).",
            "Las fotos de la sección «El estudio» las aportó el Estudio. Impresión de papelería, registro de marca y hosting: a "
            "cargo del Estudio, no incluidos en la propuesta."],
    "firmas": [{"rol": "Por Estudio Ferrari & Asociados S.C.", "nombre": "Laura Ferrari", "dni": dni("Laura Ferrari"),
                "fecha": "12/06/2026", "hand": "Conforme. Falta la foto de Graciela (la mandamos nosotros).",
                "stamp": ["ESTUDIO FERRARI & ASOCIADOS S.C.", "CONTADORES PÚBLICOS", "Tucumán 1455 8° B - CABA"]},
               {"rol": "Por Brote Sur Comunicación S.R.L.", "nombre": "Julieta Sosa", "dni": dni("Julieta Sosa"),
                "fecha": "12/06/2026", "color": "#202020"}],
}

A_KUNAN = {
    "kind": "acta", "client": "P9", "project": "P-26-08", "folder": "App launch 2026", "file": "Remito-conformidad Kunan 15-9 firmado",
    "issuer": "brote", "doc_label": "REMITO DE ENTREGA", "numero": "0011/2026", "fecha": d(15, 9), "lugar": "Córdoba",
    "scan_when": T(2026, 9, 16, 9, 35),
    "title": "REMITO DE ENTREGA Y CONFORMIDAD<br/>Lanzamiento de app: marca, sistema visual y campaña",
    "intro": "En la ciudad de Córdoba, a los quince días del mes de septiembre de 2026, BROTE SUR COMUNICACIÓN S.R.L. entrega en "
             "las oficinas de KUNAN TECH S.A.S., CUIT 30-92252632-6, los trabajos de la propuesta versión 2 del 24/05/2026, "
             "aceptada el 01/06/2026:",
    "partes": [("Cliente", "Kunan Tech S.A.S. · Av. Hipólito Yrigoyen 146, piso 9, Córdoba"),
               ("Proyecto", "Lanzamiento de app: branding y campaña"),
               ("Referencia", "Propuesta v2 del 24/05/2026 · Factura A 00003-00001438 (anticipo 50%)")],
    "items": [(1, "Marca de producto: logo, paleta, tipografía e íconos (ruta B)", "AI, SVG y PNG"),
              (1, "Manual de marca, 28 páginas", "PDF"),
              (1, "UI kit: 84 componentes, 26 íconos, 9 ilustraciones y 14 pantallas clave", "Biblioteca en la app de diseño de Kunan"),
              (1, "Concepto «Lo tuyo, separado»: key visual, manifiesto y guía de aplicación", "PDF + originales"),
              (40, "Fotos editadas de la jornada con usuarios de la beta (Córdoba, 06/08)", "JPG alta + web"),
              (4, "Reels de lanzamiento con subtítulos", "MP4 9:16 + .srt"),
              (12, "Piezas estáticas: redes, tiendas de apps y comercios", "PNG + originales"),
              (2, "Fichas de tiendas: ícono, capturas y textos", "PNG + DOCX"),
              (1, "Kit para comercios de Kunan Cobros: mail, banner del panel y guía", "HTML, PNG y PDF"),
              (1, "Animación del ícono para la pantalla de inicio", "JSON de animación + MP4"),
              (1, "Papelería impresa para el equipo comercial: tarjetas (12 nombres × 200), 500 carpetas y 3.000 hojas",
               f"Enviada a Córdoba por encomienda (retirada de la imprenta el {ddmm(deliv_imp('P-26-08'))})")],
    "obs": ["Kunan Tech presta conformidad con los trabajos recibidos; la presente habilita la facturación del saldo (50%).",
            "Rige el acuerdo de confidencialidad del 01/06/2026. La Agencia puede mostrar las piezas publicadas desde el "
            "lanzamiento del 08/09/2026."],
    "firmas": [{"rol": "Por Kunan Tech S.A.S.", "nombre": "Sofía Arguello", "dni": dni("Sofía Arguello"), "fecha": "15/09/2026",
                "hand": "Recibido. Product Lead.", "color": "#3B2A8F"},
               {"rol": "Por Brote Sur Comunicación S.R.L.", "nombre": "Julieta Sosa", "dni": dni("Julieta Sosa"),
                "fecha": "15/09/2026", "color": "#202020"}],
}

A_UNION = {
    "kind": "acta", "client": "P3", "project": "P-26-10", "folder": "Memoria 2025", "file": "Constancia recepcion memoria 2025 - firmada",
    "issuer": {"name": "COOPERATIVA AGRÍCOLA LA UNIÓN LTDA.",
               "lines": ["Av. Colón 1150 · (B2700) Pergamino · Buenos Aires", "Tel. (02477) 42-3318 · Matrícula INAES N° 4.817"],
               "cuit": "30-36720253-6"},
    "doc_label": "CONSTANCIA DE RECEPCIÓN", "numero": "GA-112/26", "fecha": d(24, 7), "lugar": "Pergamino",
    "scan_when": T(2026, 7, 27, 8, 50),
    "title": "CONSTANCIA DE RECEPCIÓN DE TRABAJOS<br/>Memoria y Balance 2025",
    "intro": "En Pergamino, a los veinticuatro días del mes de julio de 2026, la Gerencia Administrativa de la Cooperativa "
             f"Agrícola La Unión Ltda. deja constancia de haber recibido de BROTE SUR COMUNICACIÓN S.R.L., CUIT {CUIT}, los "
             "trabajos de la edición institucional de la Memoria y Balance del Ejercicio N° 68 (2025), según su propuesta del "
             "14/05/2026, aceptada el 08/06/2026:",
    "items": [(1, "Memoria y Balance 2025, 64 páginas, con la sección nueva «Sustentabilidad y comunidad»",
               "PDF para imprenta y PDF liviano"),
              (250, "Ejemplares impresos de la Memoria, 21 × 27 cm, tapa laminada", "Recibidos en la sede"),
              (250, "Separatas de estados contables, 16 páginas", "Recibidas en la sede"),
              (1, "Versión web de la memoria con indicadores e infografías", "Publicada en el sitio de la Cooperativa"),
              (1, "Audio del mensaje del Consejo para la versión web (locución profesional)", "MP3"),
              (1, "Estados contables en planilla, para bancos", "XLSX"),
              (1, "Originales abiertos de la edición", "Carpeta compartida")],
    "obs": ["Correcciones del Consejo de Administración incorporadas el 21/07/2026.",
            "La impresión de los 250 ejemplares y las 250 separatas la gestionó Brote Sur con Imprenta Gráfica Belgrano "
            "(presupuesto N° 7801), a pedido de la Cooperativa.",
            "Se presta conformidad para la facturación del saldo."],
    "firmas": [{"rol": "Por la Cooperativa", "nombre": "Ernesto Bianchi", "dni": dni("Ernesto Bianchi"), "fecha": "24/07/2026",
                "hand": "Gerente Administrativo",
                "stamp": ["COOPERATIVA AGRÍCOLA LA UNIÓN LTDA.", "GERENCIA ADMINISTRATIVA", "Pergamino"], "stamp_color": "#2E5E2E"},
               {"rol": "Entregó, por Brote Sur Comunicación S.R.L.", "nombre": "Agustina Paz", "dni": dni("Agustina Paz"),
                "fecha": "24/07/2026", "color": "#202020"}],
}

A_ANDINA = {
    "kind": "acta", "client": "P1", "project": "P-26-13", "folder": "Dermandi - packaging",
    "file": "Acta de entrega y conformidad Dermandi (escaneada)", "issuer": "brote", "doc_label": "ACTA DE ENTREGA",
    "numero": "0016/2026", "fecha": d(27, 11), "lugar": "Munro, Provincia de Buenos Aires", "scan_when": T(2026, 11, 30, 9, 25),
    "title": "ACTA DE ENTREGA Y CONFORMIDAD<br/>Packaging línea dermocosmética Dermandi",
    "intro": "En Munro, a los veintisiete días del mes de noviembre de 2026, BROTE SUR COMUNICACIÓN S.R.L. entrega a LABORATORIOS "
             "ANDINA FARMA S.A., CUIT 30-97110825-4, las artes finales y los materiales del packaging de la línea Dermandi, según "
             "la propuesta versión 2 del 11/08/2026 (9 productos), aceptada con orden de compra el 24/08/2026:",
    "partes": [("Cliente", "Laboratorios Andina Farma S.A. · Av. Bartolomé Mitre 3690, Munro"),
               ("Proyecto", "Packaging línea dermocosmética"),
               ("Referencia", "Propuesta v2 del 11/08/2026 · Factura A 00003-00001461 (anticipo 50%)")],
    "items": [(9, "Estuches: artes finales sobre el troquel de cada proveedor (Gel de limpieza, Sérum ácido hialurónico, Crema "
                  "hidratante FPS 30, Crema de noche, Solar FPS 50 toque seco, Solar FPS 50 con color, Emulsión corporal, Crema "
                  "de manos y Bálsamo labial FPS 15)", "PDF/X-4 + originales"),
              (9, "Envases primarios (pomos, gotero, airless, pote, frasco con válvula y stick): artes finales", "PDF/X-4 + originales"),
              (1, "Sistema gráfico de la línea: arquitectura de marca, color por necesidad y grilla de rotulado", "Manual PDF, 20 págs."),
              (1, "Fotos y video de texturas (jornadas del 11 y 12/11)", "48 fotos + video de 60 s y cortes"),
              (1, "Landing Dermandi y 9 fichas para farmacias online, con renders 3D", "Entregada al equipo web de Andina"),
              (30, "Juegos de maquetas impresas (estuches y envases rotulados)", f"Entregados en planta el {ddmm(deliv_imp('P-26-13'))}"),
              (1, "Informe de las pruebas de color del 18 y 19/11", "PDF")],
    "obs": ["Agua micelar y Contorno de ojos quedan fuera de esta etapa (definición de Marketing y Compras del 07/08/2026).",
            "Los textos regulatorios fueron provistos y aprobados por Asuntos Regulatorios de Andina Farma (revisión final del "
            "10/11/2026).",
            "Andina Farma presta conformidad con los trabajos recibidos; la presente habilita la facturación del saldo (50%)."],
    "firmas": [{"rol": "Por Laboratorios Andina Farma S.A.", "nombre": "Silvina Roldán", "dni": dni("Silvina Roldán"),
                "fecha": "27/11/2026", "hand": "Recibí conforme.",
                "stamp": ["LABORATORIOS ANDINA FARMA S.A.", "GERENCIA DE MARKETING", "RECIBIDO 27 NOV 2026"], "stamp_color": "#1F4E79"},
               {"rol": "Por Brote Sur Comunicación S.R.L.", "nombre": "Julieta Sosa", "dni": dni("Julieta Sosa"),
                "fecha": "27/11/2026", "color": "#202020"}],
}

DOCS = [
    B_AROMOS, B_CUESTA, B_RIBERA, B_FERRARI, B_GLACIAR, B_NF_SUMMER, B_ECHEVERRIA, B_KUNAN, B_UNION, B_MARABIERTO,
    B_ALAMEDA, B_ANDINA, B_LUPULAR, B_NF_HOLIDAY, B_PULSO,
    S_VENDIMIA, S_RIBERA, S_GLACIAR, S_KUNAN, S_DDN, S_ALAMEDA, S_ANDINA,
    A_AROMOS, A_FERRARI, A_KUNAN, A_UNION, A_ANDINA,
]
