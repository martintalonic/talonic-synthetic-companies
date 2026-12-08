"""Brote Sur proposals - briefs (part 1): campaigns for the retainer clients (Lácteos del Plata, Bodega Cuesta Alta,
Grupo Ribera). All are Spanish decks; totals tie to propuestas.csv through the items (tarifario of the year)."""
from .prop_tpl import group, It  # noqa: F401

# ------------------------------------------------------------------ people (Brote Sur team as it appears on team slides)
TOMAS = ("Tomás Ledesma", "Dirección creativa")
ROCIO = ("Rocío Benítez", "Dirección de arte")
SANTI = ("Santiago Aguirre", "Redacción creativa")
AGUS = ("Agustina Paz", "Cuentas")
FACU = ("Facundo Romero", "Cuentas")
NICO = ("Nicolás Herrera", "Producción audiovisual")
NACHO = ("Ignacio Vera", "Diseño senior")
CAMI = ("Camila Ortiz", "Diseño")
LUCIA = ("Lucía Morales", "Community manager")
FLOR = ("Florencia Giménez", "Planificación de medios")


def _p(who, line):
    return (who[0], who[1], line)


def _pct(x):
    return f"{x:.0f}%"


def _n(x):
    return f"{x:,.0f}".replace(",", ".")


# ======================================================================= Lácteos del Plata – invierno 2025 (Facundo, rejected)
@group("PROP-X-07")
def lacteos_invierno(v):
    items = [It("Concepto creativo de campaña y key visual", 1, "concepto", detail="Idea, KV, manifiesto y guía de aplicación", tag="concepto"),
             It("Producción audiovisual: spot 30\"", 1, "spot", detail="Cortes de 15\" y 6\", música original", tag="spot"),
             It("Producción de fotos (jornada, sin locación)", 1, "foto", detail="Producto y lifestyle en cocina", tag="foto"),
             It("Reels «Tazas de invierno» (guion, edición, subtítulos)", 5, "reel", tag="reel"),
             It("Piezas estáticas", 20, "pieza", detail="12 redes · 4 recetas · 4 góndola", tag="pieza"),
             It("Dirección de arte en rodaje y fotos", 12, "h_arte", tag="arte"),
             It("Adaptaciones de góndola y recetario web (diseño senior)", 1, "h_sr", flex=True, tag="adapt")]
    slides = [
        {"t": "bullets", "kicker": "El brief", "title": "Lo que nos pidieron",
         "items": ["La chocolatada es el producto de invierno de la marca: entre mayo y agosto vende más del doble que en verano, "
                   "pero nunca tuvo una campaña propia. La última acción fue una promo con taza de regalo, en 2021.",
                   "Para este invierno Lácteos reformuló la receta del envase de 1 L: más cacao, y no se corta al calentarla. "
                   "Quieren instalarla como «la chocolatada para calentar».",
                   "Plazas: Córdoba, Rosario, Mendoza y AMBA, con foco en supermercados y autoservicios.",
                   "Campaña al aire en junio y julio, con las vacaciones de invierno (del 7/7 al 1/8, según la provincia) como pico.",
                   "La pauta de medios no forma parte de esta propuesta. Si la gestiona Brote Sur, aplica el fee del 10% sobre la inversión."],
         "aside": {"title": "Reunión de brief",
                   "text": "Martes 1/4/2025, por videollamada. Por Lácteos: Gabriela Funes y Diego Arce (Jefe de Producto Bebibles). "
                           "Por Brote Sur: Facundo Romero y Tomás Ledesma."}},
        {"t": "chart", "kicker": "Contexto", "title": "Julio vende tres veces más chocolatada que febrero",
         "chart_title": "Ventas de chocolatada por mes, 2024 (miles de litros)",
         "labels": ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"],
         "values": [310, 290, 380, 520, 690, 840, 910, 760, 540, 430, 360, 330], "emph": {5, 6, 7}, "label_idx": {1, 6},
         "fmt": _n,
         "side": [("910 mil litros en julio", "El pico coincide con las vacaciones de invierno; agosto todavía vende 2,6 veces lo que vende febrero."),
                  ("Se toma en casa", "El envase de 1 L explica el 81% del volumen: se compra en el súper y se toma en la merienda."),
                  ("Sin campaña desde 2021", "La categoría crece sola con el frío; la marca no tiene un mensaje propio frente a las segundas marcas.")],
         "source": "Fuente: Lácteos del Plata, ventas internas en litros compartidas en la reunión del 1/4/2025."},
        {"t": "numbered", "cols": 3, "kicker": "Objetivos", "title": "Qué queremos lograr",
         "items": [("Crecer en la temporada", "+12% de litros de chocolatada entre junio y agosto, contra el mismo período de 2024."),
                   ("Ganar la góndola", "Material de campaña en 450 supermercados y autoservicios de las cuatro plazas durante junio y julio."),
                   ("Un mensaje propio", "Que la chocolatada de Lácteos sea «la de calentar»: 1,8 millones de reproducciones de los reels, 60% entre 25 y 45 años.")],
         "measure": ("Cómo lo medimos", ["Ventas: datos internos de Lácteos del Plata, corte quincenal desde el 2/6.",
                                         "Góndola: relevamiento de la fuerza de ventas de Lácteos (fotos por cadena).",
                                         "Redes: reproducciones y edad del público, en el reporte de cierre de Brote Sur."])},
        {"t": "insight", "kicker": "Insight",
         "quote": "En invierno, la taza caliente es la excusa para sentarse un rato.",
         "sub": "Con frío, la merienda vuelve a la mesa: alguien pone la leche a calentar y la casa se junta. La chocolatada no compite "
                "con otras chocolatadas; compite con el mate cocido, el té y el café con leche, y gana cuando la taza se comparte."},
        {"t": "idea", "kicker": "La idea", "name": "Tazas de invierno",
         "text": ["Contamos el invierno desde la taza: la vuelta del trabajo con las manos heladas, la tarde de lluvia, el domingo de sobremesa larga.",
                  "El spot y los reels muestran situaciones reales de adultos y familias; la chocolatada aparece caliente, en la mesa, "
                  "con el envase de 1 L a la vista.",
                  "La comunicación se dirige a adultos: sin personajes ni regalos, como pide la ley 27.642 para productos con sellos de advertencia."],
         "tagline": "Firma de campaña: «Chocolatada Del Plata. Para calentar el invierno.»",
         "kv": {"kind": "box", "bg": "#6B3E26", "cap": "#3B2014", "label": "#C98B4E", "brand_short": "DEL PLATA\nCHOCOLATADA",
                "headline": "Para calentar el invierno.", "footer": "Chocolatada Del Plata · 1 L"}},
        {"t": "cards", "kicker": "Canales", "title": "Cómo baja a cada canal",
         "cards": [("Spot", "Spot de 30\" con cortes de 15\" y 6\" para TV regional en Córdoba y digital. Una tarde de invierno, tres tazas.", "1 spot + 2 cortes"),
                   ("Redes", "Serie «Tazas de invierno»: 5 reels con situaciones reales y 12 piezas para Instagram y Facebook.", "5 reels · 12 piezas"),
                   ("Góndola", "Cenefa, stopper, afiche y cartel de punta de góndola para supermercados y autoservicios.", "4 piezas madre + adaptaciones"),
                   ("Recetas", "Cuatro recetas de invierno con chocolatada (submarino, budín, arroz con leche de chocolate, café moka) para la web de Lácteos.", "4 piezas + recetario web")]},
        {"t": "table", "kicker": "Alcance", "title": "Entregables",
         "rows": [["Entregable", "Detalle", "Cantidad"],
                  ["Concepto y key visual", "Idea, KV, manifiesto y guía de aplicación", "1"],
                  ["Spot 30\"", "Guion, rodaje (1 jornada), postproducción, cortes de 15\" y 6\"", "1 + 2 cortes"],
                  ["Fotos", "Producto y lifestyle en cocina, misma locación del rodaje", "1 jornada"],
                  ["Reels", "Guion, edición y subtítulos", "5"],
                  ["Piezas estáticas", "Redes (12), recetas (4) y góndola (4)", "20"],
                  ["Adaptaciones", "Medidas de góndola por cadena y recetario para la web", "según necesidad"],
                  ["Archivos finales", "Originales abiertos, versiones para imprenta y digitales", "—"]],
         "widths": [150, 380, 118], "tsize": 9.5,
         "note": "Dos rondas de cambios por pieza. La impresión del material de góndola la contrata Lácteos con su proveedor.",
         "after": ("Formatos", ["Redes: 1080×1350 (feed) y 1080×1920 (historias y reels).", "Spot: 16:9 para TV y digital; 9:16 y 1:1 para redes.",
                                "Góndola: medidas de cada cadena (Lácteos nos pasa el relevamiento).", "Recetario: módulos para el CMS del sitio de Lácteos."]),
         "after_cols": 2},
        {"t": "gantt", "kicker": "Cronograma", "title": "Plan de trabajo", "weeks": 15, "week_label": "S", "label_w": 186,
         "phases": [("Aprobación de concepto y KV", 1, 1, None), ("Preproducción: guion, casting, locación", 2, 2, None),
                    ("Rodaje y jornada de fotos", 4, 1, None), ("Postproducción del spot y cortes", 5, 2, None),
                    ("Reels, piezas y recetas", 4, 4, None), ("Material de góndola", 5, 3, None),
                    ("Campaña al aire", 7, 9, "2/6 al 1/8"), ("Entrega final de archivos", 15, 1, "1/8")],
         "note": "Semana 1 = semana del 21/4/2025 (con aprobación hasta el 11/4). Salida al aire: lunes 2/6. Cierre con el fin de las vacaciones de invierno en AMBA."},
        {"t": "team", "kicker": "Equipo", "title": "Quiénes trabajan en la campaña",
         "people": [_p(TOMAS, "Concepto y supervisión creativa"), _p(ROCIO, "KV, fotos y rodaje"), _p(SANTI, "Manifiesto, guion y recetas"),
                    _p(FACU, "Contacto para esta campaña"), _p(NICO, "Spot y reels"), _p(NACHO, "Góndola y adaptaciones"),
                    _p(LUCIA, "Publicación (abono vigente)"), _p(FLOR, "Plan de pauta (fee aparte)")],
         "note": "Agustina Paz sigue como contacto del abono mensual. El spot se produce con una productora asociada: equipo técnico, casting y locación incluidos."},
    ]
    return {"kind": "deck", "contact": ("Gabriela Funes", "Gerente de Marketing"), "title": "Tazas de invierno", "short": "Invierno 2025",
            "sub": "Campaña invierno 2025 · Chocolatada Del Plata", "file": "Propuesta invierno Lacteos del Plata - chocolatada.pdf",
            "items": items, "p0": 0.12, "slides": slides,
            "terms_extra": ["<b>Derechos:</b> spot y fotos por 12 meses en Argentina, en todos los medios. La renovación se cotiza con la productora.",
                            "<b>Talentos:</b> casting con modelos no reconocidos; derechos de imagen por 12 meses."],
            "not_included": "pauta de medios (fee de gestión: 10% sobre la inversión), impresión de material de góndola, envíos.",
            "next": [("Comentarios", "Antes del viernes 11/4, para llegar con la preproducción a fines de abril."),
                     ("Aprobación y orden de compra", "Con la OC emitimos la factura de anticipo."),
                     ("Kick-off", "Semana del 21/4, en Córdoba: casting, locación y calendario de góndola."),
                     ("Salida al aire", "Lunes 2/6.")]}


# ======================================================================= Grupo Ribera – Ribera Norte torre 2 (Facundo, 2 versions)
def _rn_items(v):
    return [It("Identidad del proyecto Ribera Norte (marca y manual breve)", 1, "identidad", tag="ident"),
            It("Concepto de lanzamiento y key visual", 1, "concepto", tag="concepto"),
            It("Brief, encuadres y revisión de renders (Estudio Vértice 3D)", 10 if v == 1 else 8, unit="unidad", unit_price=185000, tag="render"),
            It("Fotos con dron de las vistas reales (jornada)", 1, "foto", tag="foto"),
            It("Landing del proyecto con formulario al CRM", 1, "landing", tag="landing"),
            It("Reels de lanzamiento (guion, edición, subtítulos)", 4 if v == 1 else 3, "reel", tag="reel"),
            It("Piezas estáticas (redes, pauta y propietarios)", 24 if v == 1 else 18, "pieza", tag="pieza"),
            It("Dirección de arte de la jornada de dron y retoque de vistas", 20, "h_arte", tag="arte"),
            It("Gráfica de obra: cartel frontal y vallado (diseño y artes finales)", 1, unit="global", unit_price=1450000, tag="obra"),
            It("Mailing de preventa a propietarios de la torre 1 (diseño y textos)", 1, unit="global", unit_price=900000, tag="mailing"),
            It("Folleto de venta y adaptaciones (diseño senior)", 1, "h_sr", flex=True, tag="folleto")]


@group("PROP-25-07-v1", "PROP-25-07-v2")
def ribera_norte(v):
    if v == 1:
        phases = [("Identidad del proyecto", 1, 3, None), ("Concepto y KV", 3, 2, None), ("Renders (estudio 3D)", 3, 5, None),
                  ("Jornada de dron", 5, 1, None), ("Landing y conexión al CRM", 6, 3, None), ("Folleto y gráfica de sala", 6, 3, None),
                  ("Preventa a propietarios", 8, 3, "desde el 14/7"), ("Lanzamiento abierto", 11, 2, "agosto"),
                  ("Cierre y archivos finales", 13, 1, "22/8")]
        weeks, note = 13, "Semana 1 = semana del 26/5/2025 (con aprobación hasta el 23/5). Preventa desde el 14/7; lanzamiento abierto el 4/8."
    else:
        phases = [("Identidad del proyecto", 1, 3, None), ("Concepto y KV", 3, 2, None), ("Renders (estudio 3D)", 3, 4, None),
                  ("Jornada de dron", 4, 1, None), ("Landing y conexión al CRM", 5, 2, None), ("Folleto y gráfica de sala", 5, 2, None),
                  ("Preventa a propietarios", 6, 3, "desde el 14/7"), ("Lanzamiento abierto con pauta", 9, 3, "desde el 4/8"),
                  ("Cierre y archivos finales", 12, 1, "29/8")]
        weeks, note = 12, "Semana 1 = semana del 9/6/2025 (con aprobación hasta el 6/6). Preventa desde el 14/7; lanzamiento abierto el lunes 4/8; cierre el 29/8."
    slides = [
        {"t": "bullets", "kicker": "El brief", "title": "Lo que nos contaron",
         "items": ["Ribera Norte es el desarrollo del grupo frente al río Luján, en Tigre. La torre 1 (64 unidades, 10 pisos) se terminó "
                   "en diciembre de 2024 y tiene 61 unidades vendidas.",
                   "La torre 2 suma 72 unidades de 1 a 3 ambientes en 14 pisos, con amenities nuevos: muelle de kayaks, cowork y pileta climatizada. "
                   "Se lanza en pozo, con precio de preventa hasta septiembre.",
                   "La torre 1 se vendió con la marca del grupo y carteles de obra. Para la torre 2 el directorio quiere una identidad propia "
                   "de Ribera Norte, que sirva para las dos torres y para la comunicación con propietarios.",
                   "Preventa a propietarios de la torre 1 y a la base de consultas en julio; lanzamiento abierto en agosto, con pauta digital."],
         "aside": {"title": "Reunión de brief",
                   "text": "Martes 6/5/2025, en el showroom de Ribera Norte. Por Ribera: Lorena Báez y Martín Ocampo (Gerente Comercial). "
                           "Por Brote Sur: Facundo Romero y Tomás Ledesma."}},
        {"t": "chart", "kicker": "Contexto", "title": "La torre 1 se vendió en la calle, no en digital",
         "chart_title": "Origen de las consultas de la torre 1 (% del total)",
         "labels": ["Cartel de obra", "Referidos", "Portales", "Redes", "Web del grupo", "Otros"],
         "values": [31, 24, 22, 12, 8, 3], "emph": {3, 4}, "label_idx": {0, 1, 2, 3, 4, 5}, "fmt": _pct,
         "side": [("Redes y web: 20%", "Los canales propios del grupo trajeron una de cada cinco consultas. En la torre 2, con preventa en pozo, no hay cartel que mire nadie hasta que arranque la obra."),
                  ("1.140 consultas, 61 ventas", "Conversión de 5,4%; los referidos convierten casi el doble que los portales."),
                  ("El río vende", "En las entrevistas de venta, la vista al río es el motivo de compra más mencionado.")],
         "source": "Fuente: Grupo Ribera, CRM comercial (consultas de enero 2023 a abril 2025), compartido en la reunión del 6/5/2025."},
        {"t": "numbered", "cols": 3, "kicker": "Objetivos", "title": "Qué queremos lograr",
         "items": [("Preventa", "25 unidades de la torre 2 reservadas al 31/8 (35% de la torre)."),
                   ("Consultas propias", "600 consultas calificadas desde la landing y redes entre julio y septiembre."),
                   ("Una marca para el proyecto", "Identidad de Ribera Norte aplicada en obra, sala de ventas, landing y comunicación a propietarios.")],
         "measure": ("Cómo lo medimos", ["Reservas y origen de cada consulta: CRM comercial de Ribera, con UTM en la landing.",
                                         "Consultas calificadas: las que el equipo comercial marca como contactadas con interés real.",
                                         "Pauta y redes: alcance, clics y costo por consulta, en el reporte de cierre."])},
        {"t": "insight", "kicker": "Insight",
         "quote": "Nadie compra un departamento en pozo por el render. Lo compra por lo que va a ver por la ventana.",
         "sub": "Los compradores de la torre 1 eligieron Ribera Norte por el río, no por las terminaciones. La torre 2 es más alta: desde el "
                "piso 5 la vista no tiene obstáculos. Esa es la diferencia con los otros desarrollos de la zona, y se puede mostrar antes de que exista el edificio."},
        {"t": "idea", "kicker": "La idea", "name": "Más río",
         "text": ["Mostramos la torre 2 desde adentro hacia afuera: fotos con dron a la altura real de los pisos 5, 9 y 13, combinadas con los "
                  "renders de cada tipología. Cada unidad se presenta con su vista.",
                  "La nueva identidad de Ribera Norte toma el río como sistema: el azul del agua, la línea del horizonte y una tipografía de navegación.",
                  "La preventa empieza por casa: los propietarios de la torre 1 reciben la invitación antes que nadie, con un beneficio por referido."],
         "tagline": "Firma: «Ribera Norte · Torre 2. Más río.»",
         "kv": {"kind": "building", "bg": "#2E5E7E", "sun": "#F2C14E", "cap": "#1F3B4D", "headline": "Más río.",
                "footer": "Ribera Norte · Torre 2 · 72 unidades en pozo"}},
        {"t": "cards", "kicker": "Canales", "title": "Qué hacemos en cada frente",
         "cards": [("Identidad", "Marca Ribera Norte, sistema gráfico y manual breve. Aplicaciones a cartel de obra, sala de ventas y mails a propietarios.", "1 identidad"),
                   ("Renders y vistas", f"Dirección de arte de {10 if v == 1 else 8} renders de Estudio Vértice 3D (los contrata Ribera) y una jornada de dron con piloto habilitado para fotografiar las vistas reales.",
                    f"{10 if v == 1 else 8} renders · 1 jornada"),
                   ("Landing", "Tipologías, planos, avance de obra, simulador de cuotas en pesos y formulario conectado al CRM de Ribera.", "1 landing"),
                   ("Redes y pauta", f"{4 if v == 1 else 3} reels y {24 if v == 1 else 18} piezas para la preventa y el lanzamiento. "
                                     "Recomendamos ARS 4 a 5 millones de pauta en agosto (plan y fee aparte).",
                    f"{4 if v == 1 else 3} reels · {24 if v == 1 else 18} piezas")]},
        {"t": "table", "kicker": "Alcance", "title": "Entregables",
         "rows": [["Entregable", "Detalle", "Cantidad"],
                  ["Identidad Ribera Norte", "Logo, sistema gráfico, manual breve y aplicaciones", "1"],
                  ["Concepto y key visual", "Idea de lanzamiento, KV y guía de aplicación", "1"],
                  ["Renders (dirección de arte)", "Fachada, amenities e interiores" + (" de 1 a 3 ambientes" if v == 1 else " de 2 y 3 ambientes") + "; los produce Estudio Vértice 3D", str(10 if v == 1 else 8)],
                  ["Fotos con dron", "Vistas desde los pisos 5, 9 y 13, frente al río", "1 jornada"],
                  ["Landing", "Tipologías, planos, cuotas y formulario al CRM", "1"],
                  ["Reels", "Guion, edición y subtítulos", str(4 if v == 1 else 3)],
                  ["Piezas estáticas", "Redes, pauta y comunicación a propietarios" + ("" if v == 1 else " (sin portales)"), str(24 if v == 1 else 18)],
                  ["Gráfica de obra", "Cartel frontal y vallado perimetral, artes finales", "1"],
                  ["Mailing a propietarios", "Invitación a la preventa, recordatorio y referidos", "3 envíos"],
                  ["Folleto de venta", "Versión digital" + (" e impresa" if v == 1 else "; la impresa sale del mismo archivo"), "1"]],
         "widths": [150, 380, 118], "tsize": 8.8,
         "note": "Los renders se entregan en alta para cartelería de obra y en formatos para redes y portales."},
        {"t": "gantt", "kicker": "Cronograma", "title": "Plan de trabajo", "phases": phases, "weeks": weeks,
         "week_label": "S" if weeks > 12 else "Sem.", "note": note},
        {"t": "team", "kicker": "Equipo", "title": "Quiénes trabajan con Ribera",
         "people": [_p(TOMAS, "Concepto e identidad"), _p(ROCIO, "Identidad, renders y dron"), _p(NACHO, "Landing y folleto"),
                    _p(CAMI, "Piezas y adaptaciones"), _p(SANTI, "Textos y guiones"), _p(FACU, "Contacto diario con Ribera"),
                    _p(NICO, "Reels y jornada de dron"), _p(FLOR, "Plan de pauta (fee aparte)")],
         "note": "Renders: Estudio Vértice 3D, con quien trabajamos la torre 1. Ribera los contrata directo; nosotros damos el brief, elegimos los encuadres y revisamos cada render. El vuelo de dron lo hace un piloto con habilitación de ANAC."},
    ]
    return {"kind": "deck", "contact": ("Lorena Báez", "Jefa de Comunicación"), "title": "Ribera Norte. Torre 2.", "short": "Torre 2",
            "sub": "Identidad y lanzamiento de la segunda torre · Tigre", "vlabel": None if v == 1 else "revisada",
            "file": "Propuesta Ribera Norte torre 2 - v1.pdf" if v == 1 else "Propuesta Ribera Norte T2 v2 (revisada).pdf",
            "items": _rn_items(v), "p0": 0.12, "slides": slides,
            "changes": ("Después de la llamada con Lorena y Martín del jueves 22/5 ajustamos el alcance y corrimos el arranque al 9/6:",
                        {"render": "Los interiores de 1 ambiente se muestran con el departamento modelo de la torre 1 (misma tipología): de 10 a 8 renders.",
                         "reel": "La preventa a propietarios la comunica el área comercial por mail y WhatsApp: un reel menos.",
                         "pieza": "Sin piezas para portales: Ribera publica con las fotos y los renders. De 24 a 18 piezas.",
                         "folleto": "Folleto solo digital en esta etapa; la versión impresa sale del mismo archivo."}),
            "terms_extra": ["<b>Renders y fotos:</b> uso sin límite de tiempo para la comercialización de Ribera Norte, en todos los medios."],
            "not_included": "renders (los cotiza y factura Estudio Vértice 3D directo a Grupo Ribera: $ 480.000 + IVA por render), "
                            "pauta digital (fee de gestión: 10% sobre la inversión), impresión de folletos y cartelería de obra, permisos de vuelo en zonas restringidas.",
            "next": ([("Comentarios", "Antes del miércoles 21/5."),
                      ("Aprobación y orden de compra", "Con la OC de Compras emitimos la factura de anticipo."),
                      ("Kick-off en el showroom", "Semana del 26/5: recorrida de la obra y plan de la jornada de dron."),
                      ("Preventa", "Lunes 14/7, primero para propietarios de la torre 1.")] if v == 1 else
                     [("Aprobación y orden de compra", "Hasta el viernes 6/6; con la OC emitimos la factura de anticipo."),
                      ("Kick-off", "Lunes 9/6 en el showroom de Ribera Norte."),
                      ("Jornada de dron", "Semana del 30/6, sujeta al clima."),
                      ("Lanzamiento abierto", "Lunes 4/8, con el plan de pauta aprobado.")])}


# ======================================================================= Lácteos del Plata – lanzamiento sin lactosa (Agustina, 2 versions)
def _sl_items(v):
    return [It("Concepto creativo de lanzamiento y key visual", 1, "concepto", tag="concepto"),
            It("Producción audiovisual: spot 30\" (con cortes de 15\" y 6\")", 1, "spot", tag="spot"),
            It("Producción de fotos (jornada, sin locación)", 2 if v == 1 else 1, "foto",
               detail="Producto y recetas" if v == 1 else "Producto y lifestyle", tag="foto"),
            It("Reels «Primeras veces» (guion, edición, subtítulos)", 6 if v == 1 else 5, "reel", tag="reel"),
            It("Piezas estáticas", 28 if v == 1 else 24, "pieza",
               detail="16 redes · 8 góndola · 4 nutricionistas" if v == 1 else "16 redes · 8 góndola", tag="pieza"),
            It("Landing «Sin lactosa» con buscador de puntos de venta", 1, "landing", tag="landing"),
            It("Dirección de arte en rodaje y fotos", 16, "h_arte", tag="arte"),
            It("Adaptaciones de góndola por cadena (diseño senior)", 1, "h_sr", flex=True, tag="adapt")]


@group("PROP-25-09-v1", "PROP-25-09-v2")
def lacteos_sin_lactosa(v):
    if v == 1:
        phases = [("Aprobación de concepto y KV", 1, 1, None), ("Preproducción del spot y fotos", 1, 2, None),
                  ("Rodaje y jornadas de fotos", 3, 1, None), ("Postproducción del spot", 3, 2, None), ("Landing", 3, 3, None),
                  ("Reels y piezas", 3, 4, None), ("Material de góndola", 4, 2, None), ("Teaser en redes", 5, 1, "25/8"),
                  ("Lanzamiento al aire", 6, 4, "1/9 al 30/9"), ("Cierre y archivos finales", 10, 1, "30/9")]
        weeks, gnote = 10, "Semana 1 = semana del 28/7/2025 (con aprobación hasta el 25/7). Teaser desde el 25/8; lanzamiento el lunes 1/9; cierre el 30/9."
    else:
        phases = [("Aprobación de concepto y KV", 1, 1, None), ("Preproducción del spot y fotos", 1, 1, None),
                  ("Rodaje y jornada de fotos", 2, 1, None), ("Postproducción del spot", 2, 2, None), ("Landing", 2, 3, None),
                  ("Reels y piezas", 2, 4, None), ("Material de góndola", 3, 2, None), ("Teaser en redes", 4, 1, "25/8"),
                  ("Lanzamiento al aire", 5, 4, "1/9 al 30/9"), ("Cierre y archivos finales", 9, 1, "30/9")]
        weeks, gnote = 9, "Semana 1 = semana del 4/8/2025 (con aprobación hasta el 1/8). Rodaje la semana del 11/8; teaser desde el 25/8; lanzamiento el lunes 1/9; cierre el 30/9."
    slides = [
        {"t": "bullets", "kicker": "El brief", "title": "Lo que nos pidieron",
         "items": ["En septiembre Lácteos lanza Del Plata Sin Lactosa: leche entera y descremada de 1 L, yogur bebible de vainilla de 900 g "
                   "y queso cremoso. Es la primera línea funcional de la marca.",
                   "En góndola compite con dos marcas nacionales que tienen sin lactosa hace años y con las segundas marcas de las cadenas.",
                   "Plazas: Córdoba, Rosario, Mendoza y AMBA. Distribución desde el 25/8 en supermercados y autoservicios.",
                   "Lanzamiento el 1/9, con pauta digital gestionada por Brote Sur (se cotiza aparte, fee de 10%).",
                   "Los textos sobre lactosa y digestión los valida el área de Calidad de Lácteos antes de salir."],
         "aside": {"title": "Reunión de brief",
                   "text": "Martes 8/7/2025, en la planta de Córdoba. Por Lácteos: Gabriela Funes y Natalia Prieto (Jefa de Producto Leches). "
                           "Por Brote Sur: Agustina Paz y Tomás Ledesma."}},
        {"t": "chart", "kicker": "Contexto", "title": "La gente no dejó la leche por el sabor",
         "chart_title": "¿Por qué dejaste de tomar leche? Adultos que no la toman (% de respuestas)",
         "labels": ["Me cae pesada", "No me gusta", "Bebidas vegetales", "Precio", "Dieta", "Otro"],
         "values": [38, 21, 14, 12, 9, 6], "emph": {0}, "label_idx": {0, 1, 2, 3, 4, 5}, "fmt": _pct,
         "side": [("38%: «me cae pesada»", "Es el motivo número uno, y el que la línea resuelve. Le sigue el sabor, muy lejos."),
                  ("Tienen entre 30 y 55", "Dejaron la leche sola, pero siguen con el café con leche y el yogur: la extrañan."),
                  ("4 de cada 10 no sabían", "…que existe leche sin lactosa de una marca que conocen. Es una línea para presentar, no para explicar.")],
         "source": "Fuente: Lácteos del Plata, estudio de consumo con consultora externa (600 casos en Córdoba, Rosario y AMBA, mayo 2025), compartido el 8/7/2025."},
        {"t": "numbered", "cols": 3, "kicker": "Objetivos", "title": "Qué queremos lograr",
         "items": [("Distribución", "La línea con material de lanzamiento en 1.800 supermercados y autoservicios al 30/9."),
                   ("Prueba", "150.000 litros vendidos en septiembre, según el plan comercial de Lácteos."),
                   ("Conocimiento", "3 millones de personas alcanzadas en las cuatro plazas y 40.000 visitas a la landing.")],
         "measure": ("Cómo lo medimos", ["Distribución y ventas: datos internos de Lácteos, corte semanal desde el 25/8.",
                                         "Alcance y visitas: plataformas de pauta y analítica de la landing (con UTM por pieza).",
                                         "Reporte de cierre de Brote Sur, con aprendizajes para la segunda etapa."])},
        {"t": "insight", "kicker": "Insight",
         "quote": "Nadie dejó la leche porque no le gustara. La dejó porque le caía pesada.",
         "sub": "El café con leche de la mañana, el vaso antes de dormir, la leche en la torta: son costumbres que la gente abandonó a disgusto. "
                "El lanzamiento no tiene que explicar qué es la lactosa; tiene que invitar a volver."},
        {"t": "idea", "kicker": "La idea", "name": "Volvé a la leche",
         "text": ["Contamos «primeras veces»: el primer café con leche en años, el primer vaso con galletitas, la primera torta con leche de verdad. "
                  "Gente real, que vuelve a algo que extrañaba.",
                  "El spot presenta la línea completa; los reels toman una historia cada uno. La góndola repite la invitación en el lugar donde se decide.",
                  "La landing responde lo que la gente pregunta: qué es la lactosa, qué cambia en el producto y dónde comprarlo."],
         "tagline": "Firma: «Del Plata Sin Lactosa. Volvé a la leche.»",
         "kv": {"kind": "bottle", "bg": "#5BA4D6", "sun": "#F6C343", "cap": "#1D4E89", "label": "#1D4E89", "brand_short": "SIN\nLACTOSA",
                "headline": "Volvé a la leche.", "footer": "Del Plata Sin Lactosa · leche, yogur y queso cremoso"}},
        {"t": "cards", "kicker": "Canales", "title": "Cómo baja a cada canal",
         "cards": [("Spot y redes", f"Spot de 30\" para digital y TV regional. Serie «Primeras veces»: {6 if v == 1 else 5} reels y 16 piezas para Instagram, Facebook y TikTok.",
                    f"1 spot · {6 if v == 1 else 5} reels · 16 piezas"),
                   ("Góndola", "Cenefa, stopper, fleje y cartel de heladera" + (" para las islas de lanzamiento en 120 supermercados." if v == 1 else
                                                                                 " para las islas de lanzamiento en 80 supermercados de Córdoba y Rosario."),
                    "8 piezas + adaptaciones"),
                   ("Landing", "Qué es la intolerancia a la lactosa, la línea, recetas y buscador de puntos de venta.", "1 landing"),
                   (("Nutricionistas", "Kit para consultorios: folleto, recetario y afiche de sala de espera, que distribuye el equipo de visitadores de Lácteos.", "4 piezas")
                    if v == 1 else
                    ("Prensa y consultorios", "La nota con una nutricionista la produce prensa de Lácteos con nuestro KV; el kit para consultorios queda para octubre.", "Fuera de esta etapa"))]},
        {"t": "table", "kicker": "Alcance", "title": "Entregables",
         "rows": [["Entregable", "Detalle", "Cantidad"],
                  ["Concepto y key visual", "Idea, KV, manifiesto y guía de aplicación", "1"],
                  ["Spot 30\"", "Guion, rodaje (1 jornada), postproducción, cortes de 15\" y 6\"", "1 + 2 cortes"],
                  ["Fotos", "Producto y recetas" if v == 1 else "Producto y lifestyle (recetas: banco de imágenes de Lácteos)",
                   "2 jornadas" if v == 1 else "1 jornada"],
                  ["Reels", "Serie «Primeras veces»", str(6 if v == 1 else 5)],
                  ["Piezas estáticas", "Redes (16), góndola (8)" + (" y nutricionistas (4)" if v == 1 else ""), str(28 if v == 1 else 24)],
                  ["Landing", "Diseño y desarrollo, con buscador de puntos de venta", "1"],
                  ["Adaptaciones", "Medidas de góndola de cada cadena", "según necesidad"],
                  ["Archivos finales", "Originales abiertos, versiones para imprenta y digitales", "—"]],
         "widths": [150, 380, 118], "tsize": 9.3,
         "note": "Dos rondas de cambios por pieza; los textos sobre lactosa pasan además por Calidad de Lácteos."},
        {"t": "bullets", "kicker": "Pauta digital", "title": "La pauta, aparte pero coordinada",
         "items": ["Recomendamos una inversión de ARS 6 millones entre el teaser (25/8) y el 30/9, en Meta (Instagram y Facebook) y Google (búsqueda y YouTube).",
                   "Segmentación: adultos de 30 a 60 en las cuatro plazas, con un público aparte de personas que buscan «leche sin lactosa» o «intolerancia».",
                   "Brote Sur compra la pauta y la refactura con un fee de 10% sobre la inversión, en una factura aparte de esta propuesta.",
                   "Florencia Giménez presenta el plan detallado con la aprobación; el reporte de cierre suma resultados de pauta y de redes."],
         "aside": {"title": "Cómo se factura",
                   "text": "Con ARS 6 millones de inversión, el fee es de ARS 600.000 + IVA. La inversión se refactura al costo, con los comprobantes "
                           "de Meta y Google adjuntos, al cierre de cada mes."},
         "note": "Inversión sugerida; el monto final lo define Lácteos con el plan de medios."},
        {"t": "gantt", "kicker": "Cronograma", "title": "Plan de trabajo", "phases": phases, "weeks": weeks, "note": gnote},
        {"t": "team", "kicker": "Equipo", "title": "Quiénes trabajan en el lanzamiento",
         "people": [_p(TOMAS, "Concepto y supervisión creativa"), _p(ROCIO, "KV, fotos y rodaje"), _p(SANTI, "Manifiesto, guion y textos"),
                    _p(AGUS, "Contacto diario con Lácteos"), _p(NICO, "Spot y reels"), _p(NACHO, "Landing, góndola y adaptaciones"),
                    _p(LUCIA, "Publicación (abono vigente)"), _p(FLOR, "Plan y compra de pauta")],
         "note": "El spot se produce con una productora asociada: equipo técnico, casting y locación incluidos en el valor del spot."},
    ]
    return {"kind": "deck", "contact": ("Gabriela Funes", "Gerente de Marketing"), "title": "Volvé a la leche", "short": "Sin lactosa",
            "sub": "Lanzamiento Del Plata Sin Lactosa · Primavera 2025", "vlabel": None if v == 1 else "ajustada",
            "file": "Propuesta Lacteos sin lactosa primavera - v1.pdf" if v == 1 else "Propuesta Lácteos Sin Lactosa v2 final.pdf",
            "items": _sl_items(v), "p0": 0.13 if v == 1 else 0.14, "slides": slides,
            "changes": ("Después de la llamada con Gabriela y Natalia del jueves 24/7 ajustamos el alcance al presupuesto aprobado:",
                        {"foto": "Las fotos de recetas salen del banco de imágenes de Lácteos (producción 2024): una sola jornada de producto y lifestyle.",
                         "reel": "El reel con la nutricionista lo produce el equipo de prensa de Lácteos: de 6 a 5 reels.",
                         "pieza": "El kit para consultorios de nutrición pasa a octubre, a pedido del área médica: de 28 a 24 piezas.",
                         "adapt": "Islas de lanzamiento solo en 80 supermercados de Córdoba y Rosario: menos adaptaciones."}),
            "terms_extra": ["<b>Derechos:</b> spot y fotos por 12 meses en Argentina, en todos los medios. La renovación se cotiza con la productora.",
                            "<b>Textos sobre lactosa:</b> los valida Calidad de Lácteos del Plata; Brote Sur no es responsable de su contenido técnico."],
            "not_included": "pauta digital (fee de gestión: 10% sobre la inversión), impresión de material de góndola, hosting y dominio de la landing.",
            "next": ([("Comentarios", "Antes del miércoles 23/7."),
                      ("Aprobación y orden de compra", "Con la OC emitimos la factura de anticipo."),
                      ("Kick-off", "Semana del 28/7, en Córdoba: casting, locación y plan de góndola con el área comercial."),
                      ("Lanzamiento", "Lunes 1/9, con teaser desde el 25/8.")] if v == 1 else
                     [("Aprobación y orden de compra", "Hasta el viernes 1/8."),
                      ("Kick-off", "Lunes 4/8 por videollamada; rodaje y fotos la semana del 11/8."),
                      ("Plan de pauta", "Florencia lo presenta con la aprobación: ARS 6 millones sugeridos, fee aparte."),
                      ("Lanzamiento", "Teaser desde el 25/8; al aire el lunes 1/9.")])}


# ======================================================================= Bodega Cuesta Alta – Vendimia 2026 (Agustina, 2 versions)
def _vd_items(v):
    return [It("Concepto de campaña y key visual (sobre «Subí a la cosecha»)", 1, "concepto", detail="Idea, KV y guía de aplicación 2026", tag="concepto"),
            It("Producción de fotos en viñedo y bodega (jornada)", 2, "foto", detail="Cosecha de Primer Corte, almuerzos y equipo", tag="foto"),
            It("Reels «Manos de cosecha», segunda temporada", 6 if v == 1 else 4, "reel", tag="reel"),
            It("Piezas estáticas", 16 if v == 1 else 14, "pieza",
               detail="Redes, vinotecas y vía pública" if v == 1 else "Redes y vinotecas", tag="pieza"),
            It("Actualización de la landing de reservas (diseño senior)", 24, "h_sr", detail="Viernes de cosecha y venta de Primer Corte", tag="landing"),
            It("Dirección de arte en las jornadas de fotos", 16, "h_arte", tag="arte"),
            It("Material para la bodega y adaptaciones (diseño senior)", 1, "h_sr", flex=True,
               detail="Menú de almuerzo, collarín y tarjeta de cata de Primer Corte", tag="adapt")]


@group("PROP-26-02-v1", "PROP-26-02-v2")
def vendimia_2026(v):
    if v == 1:
        phases = [("Aprobación de concepto y KV", 1, 1, None), ("Jornadas de fotos en Perdriel", 2, 2, None), ("Landing de reservas", 2, 2, None),
                  ("Reels y piezas para redes", 2, 4, None), ("Material bodega y vinotecas", 3, 2, None), ("Vía pública en Mendoza capital", 3, 1, None),
                  ("Campaña al aire", 4, 5, "hasta el 31/3"), ("Cierre y archivos finales", 9, 1, "31/3")]
        weeks, note = 9, "Semana 1 = semana del 2/2/2026 (con aprobación hasta el 30/1). Al aire desde el 23/2; viernes de cosecha del 6/3 al 27/3; cierre el 31/3."
    else:
        phases = [("Aprobación de concepto y KV", 1, 1, None), ("Jornadas de fotos en Perdriel", 2, 2, None), ("Landing de reservas", 2, 1, None),
                  ("Reels y piezas para redes", 2, 3, None), ("Material bodega y vinotecas", 2, 2, None),
                  ("Campaña al aire", 3, 6, "hasta el 31/3"), ("Cierre y archivos finales", 8, 1, "31/3")]
        weeks, note = 8, "Semana 1 = semana del 9/2/2026 (con aprobación hasta el lunes 9/2). Al aire desde el 23/2; viernes de cosecha del 6/3 al 27/3; cierre el 31/3."
    nreel, npz = (6, 16) if v == 1 else (4, 14)
    slides = [
        {"t": "bullets", "kicker": "El brief", "title": "Segunda Vendimia juntos",
         "items": ["En 2025 «Subí a la cosecha» llevó las visitas de marzo a 1.720 (+19% contra 2024) y agotó los almuerzos de cosecha "
                   "tres fines de semana seguidos.",
                   "Para 2026 la bodega suma almuerzos de cosecha los viernes y lanza un malbec de cosecha temprana, Cuesta Alta Primer Corte "
                   "(2.400 botellas numeradas, venta en la bodega y en vinotecas).",
                   "Quieren llegar al público de Mendoza: en 2025 tres de cada cuatro visitas fueron de turistas.",
                   "Las redes ya las lleva Brote Sur con el abono desde abril de 2025; la campaña se suma a ese calendario.",
                   "La pauta en Mendoza que la bodega pidió sumar el año pasado (5/3/2025) esta vez se planifica desde el principio, aparte de esta propuesta."],
         "aside": {"title": "Reunión de brief",
                   "text": "Jueves 8/1/2026, en la bodega. Por Cuesta Alta: Ramiro Lucero (Brand Manager) y Elena Godoy (Enoturismo). "
                           "Por Brote Sur: Agustina Paz y Rocío Benítez."}},
        {"t": "chart", "kicker": "Contexto", "title": "Marzo creció, pero la semana todavía no se llena",
         "chart_title": "Visitas a la bodega por mes, 2025 (personas)",
         "labels": ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"],
         "values": [650, 860, 1720, 1050, 560, 400, 640, 450, 500, 720, 760, 610], "emph": {2}, "label_idx": {2, 5},
         "fmt": _n,
         "side": [("1.720 visitas en marzo", "19% más que en marzo de 2024. Los almuerzos de cosecha de sábado y domingo se agotaron."),
                  ("Semana al 71%", "La ocupación de lunes a viernes subió desde 48%, pero no llegó al 80% que nos habíamos propuesto."),
                  ("34% reserva por la web", "La landing de 2025 superó el objetivo de 30%. La actualizamos en lugar de hacer una nueva.")],
         "source": "Fuente: Bodega Cuesta Alta, registro de reservas y encuesta de salida 2025, compartidos el 8/1/2026."},
        {"t": "numbered", "cols": 3, "kicker": "Objetivos", "title": "Qué queremos lograr",
         "items": [("Llenar la semana", "80% de ocupación de lunes a viernes en marzo (2025: 71%), con los viernes de cosecha como ancla."),
                   ("Público de Mendoza", "Que las visitas de Mendoza pasen de 22% a 35% del total de marzo."),
                   ("Primer Corte", "2.400 botellas vendidas antes del 30/4, en la bodega y en 30 vinotecas de Mendoza y CABA.")],
         "measure": ("Cómo lo medimos", ["Ocupación y reservas: sistema de turnos de la landing y registro de la bodega.",
                                         "Origen de los visitantes: encuesta de salida que ya hace el equipo de Enoturismo.",
                                         "Primer Corte: ventas de la bodega y relevamiento del equipo comercial en vinotecas."])},
        {"t": "insight", "kicker": "Insight",
         "quote": "El mendocino no va a la Vendimia a conocer bodegas: ya tiene la suya. Hay que darle un motivo para subir.",
         "sub": "El público local visita Luján de Cuyo en otoño, cuando baja el turismo. Un almuerzo de viernes en plena cosecha, a 25 minutos "
                "de la ciudad y con un vino que solo existe en marzo, es un plan que hoy nadie le ofrece."},
        {"t": "idea", "kicker": "La idea", "name": "Viernes de cosecha",
         "text": ["Mantenemos «Subí a la cosecha» como paraguas y le sumamos una invitación concreta para Mendoza: los viernes de marzo, "
                  "almuerzo de cosecha con el equipo de la bodega y la primera copa de Primer Corte.",
                  "En redes vuelve «Manos de cosecha», ahora con la vendimia de Primer Corte de principio a fin.",
                  "En vinotecas, Primer Corte es el protagonista: collarín numerado, afiche y tarjeta de cata."],
         "tagline": "Firma de campaña: «Cuesta Alta. Viernes de cosecha.»",
         "kv": {"kind": "wine", "bg": "#7A2E3B", "sun": "#E9A23B", "cap": "#4A1A25", "label": "#F3EDE2", "brand_short": "PRIMER\nCORTE",
                "headline": "Viernes de cosecha.", "footer": "Vendimia 2026 · Perdriel, Luján de Cuyo"}},
        {"t": "cards", "kicker": "Canales", "title": "Dónde vive la campaña",
         "cards": [("Redes", f"{nreel} reels «Manos de cosecha» y piezas de campaña, sobre el calendario del abono. Lucía publica y modera.",
                    f"{nreel} reels · 10 piezas"),
                   ("Landing de reservas", "Actualizamos la de 2025: turnos de viernes, almuerzos con cupo y preventa de Primer Corte.", "24 h de diseño"),
                   ("En la bodega", "Menú del almuerzo de cosecha, cartelería del recorrido, collarín y tarjeta de cata de Primer Corte.", "Material incluido en horas"),
                   (("Vinotecas y ciudad", "Kit para 30 vinotecas de Mendoza y CABA, y dos piezas para pantallas del centro de Mendoza.", "4 piezas + vía pública")
                    if v == 1 else
                    ("Vinotecas", "Kit para 30 vinotecas de Mendoza y CABA: afiche, cenefa, collarín y tarjeta de cata.", "4 piezas"))]},
        {"t": "table", "kicker": "Alcance", "title": "Entregables",
         "rows": [["Entregable", "Detalle", "Cantidad"],
                  ["Concepto y key visual 2026", "«Viernes de cosecha» sobre el paraguas «Subí a la cosecha»", "1"],
                  ["Fotos", "Cosecha de Primer Corte, almuerzos y equipo, en Perdriel", "2 jornadas"],
                  ["Reels", "«Manos de cosecha», segunda temporada", str(nreel)],
                  ["Piezas estáticas", "Redes y vinotecas" + (" y vía pública en Mendoza capital" if v == 1 else ""), str(npz)],
                  ["Landing", "Actualización de la landing de reservas 2025", "1"],
                  ["Material para la bodega", "Menú, cartelería, collarín y tarjeta de cata", "según necesidad"],
                  ["Archivos finales", "Originales abiertos y banco de fotos editadas", "—"]],
         "widths": [160, 370, 118], "tsize": 9.5,
         "note": "Las fotos quedan para uso de la bodega en sus canales propios sin límite de tiempo."},
        {"t": "gantt", "kicker": "Cronograma", "title": "Plan de trabajo", "phases": phases, "weeks": weeks, "note": note},
        {"t": "team", "kicker": "Equipo", "title": "Quiénes trabajan con la bodega",
         "people": [_p(TOMAS, "Concepto y supervisión"), _p(ROCIO, "KV y jornadas de fotos"), _p(SANTI, "Textos y guiones de reels"),
                    _p(AGUS, "Contacto diario con la bodega"), _p(NICO, "Reels de cosecha"), _p(CAMI, "Piezas, landing y material de bodega"),
                    _p(LUCIA, "Publicación (abono vigente)"), _p(FLOR, "Pauta en Mendoza (fee aparte)")],
         "note": "Las dos jornadas de fotos incluyen viáticos del equipo a Mendoza (fotógrafo, asistente y dirección de arte)."},
    ]
    return {"kind": "deck", "contact": ("Ramiro Lucero", "Brand Manager"), "title": "Viernes de cosecha", "short": "Vendimia 2026",
            "sub": "Campaña Vendimia 2026 · Bodega Cuesta Alta", "vlabel": None if v == 1 else "ajustada",
            "file": "Propuesta Vendimia 2026 Cuesta Alta - v1.pdf" if v == 1 else "Propuesta Vendimia 2026 Cuesta Alta v2 ok.pdf",
            "items": _vd_items(v), "p0": 0.12, "slides": slides,
            "changes": ("Después de la llamada con Ramiro del jueves 22/1 ajustamos el alcance:",
                        {"reel": "Desde febrero el abono suma un quinto reel por mes dedicado a Vendimia (adenda del 15/1): de 6 a 4 reels de campaña.",
                         "pieza": "Sin vía pública en Mendoza capital: la bodega prefiere pasar ese dinero a pauta digital. De 16 a 14 piezas.",
                         "adapt": "Menos adaptaciones al no haber piezas de vía pública."}),
            "terms_extra": ["<b>Derechos:</b> fotos y reels para uso de la bodega en canales propios sin límite de tiempo; en pauta, 12 meses."],
            "not_included": "pauta en Mendoza (si la gestiona Brote Sur, fee de 10% sobre la inversión), impresión de material, envíos a vinotecas.",
            "next": ([("Comentarios", "Antes del miércoles 21/1."),
                      ("Aprobación", "Hasta el viernes 30/1, por mail; con la aprobación emitimos la factura de anticipo."),
                      ("Primera jornada de fotos", "Cosecha de Primer Corte, semana del 9/2."),
                      ("Salida al aire", "Lunes 23/2.")] if v == 1 else
                     [("Aprobación", "Hasta el lunes 9/2, por mail; con la aprobación emitimos la factura de anticipo."),
                      ("Pauta en Mendoza", "Florencia presenta el plan con la aprobación: ARS 4 millones sugeridos para marzo, fee aparte."),
                      ("Jornadas de fotos", "Semanas del 16/2 y del 23/2, según el avance de la cosecha."),
                      ("Salida al aire", "Lunes 23/2.")])}


# ======================================================================= Grupo Ribera – Ribera Sur (Facundo, 3 versions)
def _rs_items(v):
    it = [It("Identidad de Ribera Sur y gráfica de la sala de ventas (dir. de arte)", 100, "h_arte", tag="ident"),
          It("Concepto de lanzamiento y key visual", 1, "concepto", tag="concepto"),
          It("Brief, encuadres y revisión de renders (Estudio Vértice 3D)", {1: 14, 2: 12, 3: 12}[v], unit="unidad", unit_price=240000, tag="render")]
    if v == 1:
        it.append(It("Recorrido 360° del modelo: guion y dirección (Estudio Vértice 3D)", 1, unit="global", unit_price=1200000, tag="tour"))
    it += [It("Cartel de obra y vallado sobre la costanera (diseño y artes finales)", 1, unit="global", unit_price=1900000, tag="obra"),
           It("Video de lanzamiento para la sala de ventas (90 s, dron y renders)", 1, unit="global", unit_price=2200000, tag="video")]
    it += [It("Fotos con dron del lote y la costanera (jornada)", 1, "foto", tag="foto"),
           It("Landing del desarrollo con agenda de visitas", 1, "landing", tag="landing"),
           It("Reels de lanzamiento (guion, edición, subtítulos)", {1: 6, 2: 6, 3: 4}[v], "reel", tag="reel"),
           It("Piezas estáticas (redes, pauta y mailing)", {1: 30, 2: 30, 3: 22}[v], "pieza", tag="pieza"),
           It("Brochure y adaptaciones de pauta (diseño senior)", 1, "h_sr", flex=True, tag="adapt")]
    return it


@group("PROP-26-03-v1", "PROP-26-03-v2", "PROP-26-03-v3")
def ribera_sur(v):
    nren, nreel, npz = {1: (14, 6, 30), 2: (12, 6, 30), 3: (12, 4, 22)}[v]
    start = {1: "9/3", 2: "16/3", 3: "23/3"}[v]
    appr = {1: "6/3", 2: "13/3", 3: "20/3"}[v]
    weeks = {1: 12, 2: 11, 3: 10}[v]
    o = weeks - 10  # weeks before the v3 plan
    phases = [("Identidad de Ribera Sur", 1, 3, None), ("Concepto y KV", 2 + o, 2, None), ("Renders (estudio 3D)", 2 + o, 5, None),
              ("Dron y fotos de la costanera", 3 + o, 1, None), ("Landing del desarrollo", 4 + o, 3, None),
              ("Gráfica de la sala de ventas", 4 + o, 3, "abre el 2/5"), ("Reels y piezas", 5 + o, 4, None),
              ("Pauta digital (plan aparte)", 5 + o, 6, None), ("Cierre y archivos finales", weeks, 1, "29/5")]
    if v == 1:
        phases.insert(3, ("Recorrido 360° del modelo", 6, 3, None))
    gnote = (f"Semana 1 = semana del {start}/2026 (con aprobación hasta el {appr}). La sala de ventas abre el sábado 2/5 en el lote; "
             "la pauta va en dos tandas, abril y mayo; cierre y entrega de originales el viernes 29/5.")
    slides = [
        {"t": "bullets", "kicker": "El brief", "title": "Lo que nos contaron",
         "items": ["Ribera Sur es el primer desarrollo del grupo en zona sur: 120 unidades de 1 a 4 ambientes en dos edificios de 8 pisos, "
                   "frente a la costanera de Quilmes. 64 unidades tienen vista al río.",
                   "La obra empieza en junio. La sala de ventas, con departamento modelo, abre en el lote a principios de mayo.",
                   "En Tigre y Nordelta la marca Ribera vende sola; en Quilmes casi nadie la conoce. Hay que presentar al grupo además del proyecto.",
                   "Meta comercial: 30 unidades reservadas en preventa, entre abril y junio.",
                   "La pauta digital se planifica aparte, como en Ribera Norte (fee de 10% sobre la inversión)."],
         "aside": {"title": "Reunión de brief",
                   "text": "Jueves 19/2/2026, en las oficinas del grupo en Nordelta. Por Ribera: Lorena Báez, Martín Ocampo (Gerente Comercial) "
                           "y Paula Iriarte (Dirección de Proyecto). Por Brote Sur: Facundo Romero y Tomás Ledesma."}},
        {"t": "chart", "kicker": "Contexto", "title": "En Ribera Norte, la pauta triplicó las consultas",
         "chart_title": "Consultas por mes, Ribera Norte torre 2 (jun-25 a ene-26)",
         "labels": ["Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic", "Ene"],
         "values": [48, 96, 312, 154, 238, 221, 97, 64], "emph": {2, 4, 5}, "label_idx": {2, 4, 5, 7}, "fmt": _n,
         "side": [("Agosto, octubre y noviembre", "Los tres meses con pauta digital: entre 220 y 310 consultas, contra menos de 100 sin pauta."),
                  ("58% llegó por canales propios", "Landing y redes, contra 20% en la torre 1. El cartel de obra dejó de ser el primer canal."),
                  ("47 de 72 vendidas", "La torre 2 superó la meta de preventa (25 reservas al 31/8) y hoy tiene 47 unidades vendidas.")],
         "source": "Fuente: Grupo Ribera, CRM comercial (consultas de junio 2025 a enero 2026). Meses con pauta digital: agosto, octubre y noviembre."},
        {"t": "numbered", "cols": 3, "kicker": "Objetivos", "title": "Qué queremos lograr",
         "items": [("Preventa", "30 unidades reservadas al 30/6 (25% del desarrollo)."),
                   ("Visitas a la sala", "400 visitas agendadas en mayo y junio desde la landing y la pauta."),
                   ("Presentar al grupo", "2.000 consultas calificadas de zona sur entre abril y junio.")],
         "measure": ("Cómo lo medimos", ["Reservas, visitas y consultas: CRM comercial de Ribera, con UTM por pieza y por tanda de pauta.",
                                         "Agenda de la sala: turnos tomados desde la landing.",
                                         "Reporte quincenal durante la pauta y reporte de cierre al 29/5."])},
        {"t": "insight", "kicker": "Insight",
         "quote": "En Quilmes la costanera es de todos. Ribera Sur es la primera forma de vivir enfrente.",
         "sub": "Los vecinos de zona sur van a la costanera los fines de semana, pero los edificios nuevos de la zona miran a la avenida. "
                "Más de la mitad de las unidades de Ribera Sur miran al río: es una propuesta que hoy no existe en el sur."},
        {"t": "idea", "kicker": "La idea", "name": "Primera fila",
         "text": ["Presentamos Ribera Sur como la primera fila de la costanera: vistas reales desde el lote con dron, renders de las unidades "
                  "con vista al río y una sala de ventas que se siente como un balcón.",
                  "El grupo se presenta con hechos: en Ribera Norte (Tigre), la torre 1 entregada y vendida, y la torre 2 con 47 de 72 unidades vendidas en pozo.",
                  "La landing ordena las 120 unidades por vista y por ambientes, con planos y agenda de visitas a la sala."],
         "tagline": "Firma: «Ribera Sur. Primera fila al río.»",
         "kv": {"kind": "building", "bg": "#B5583A", "sun": "#F4C26B", "cap": "#5A2E22", "headline": "Primera fila al río.",
                "footer": "Ribera Sur · 120 unidades frente a la costanera de Quilmes"}},
        {"t": "cards", "kicker": "Alcance", "title": "Qué hacemos en cada frente",
         "cards": [("Identidad", "Marca Ribera Sur dentro del sistema del grupo: logo, paleta, tipografía y manual breve para obra y sala.", "Dirección de arte (100 h con la sala)"),
                   ("Renders" + (" y 360°" if v == 1 else ""),
                    f"Dirección de arte de {nren} renders de Estudio Vértice 3D (los contrata Ribera)" + (" y del recorrido 360° del departamento modelo." if v == 1 else ", sobre los planos de Paula Iriarte."),
                    f"{nren} renders" + (" · 1 recorrido" if v == 1 else "")),
                   ("Sala de ventas", "Gráfica de vidrieras, tótems, señalética y maqueta. Supervisamos el montaje; imprime y monta el proveedor de Ribera.", "Incluida en dirección de arte"),
                   ("Digital", f"Landing por vistas y ambientes, {nreel} reels y {npz} piezas para redes, pauta y mailing a la base del grupo.",
                    f"1 landing · {nreel} reels · {npz} piezas")]},
        {"t": "table", "kicker": "Alcance", "title": "Entregables",
         "rows": ([["Entregable", "Detalle", "Cantidad"],
                   ["Identidad Ribera Sur", "Logo, paleta, tipografía y manual breve", "1"],
                   ["Concepto y key visual", "Idea de lanzamiento, KV y guía de aplicación", "1"],
                   ["Renders (dirección de arte)", "Fachadas, amenities e interiores por tipología; los produce Estudio Vértice 3D", str(nren)]]
                  + ([["Recorrido 360°", "Departamento modelo de 3 ambientes", "1"]] if v == 1 else [])
                  + [["Fotos con dron", "Lote, costanera y vistas a la altura de los pisos 3, 5 y 8", "1 jornada"],
                     ["Landing", "120 unidades por vista y ambientes, planos y agenda de visitas", "1"],
                     ["Sala de ventas", "Gráfica de vidrieras, tótems, señalética y maqueta", "1"],
                     ["Gráfica de obra", "Cartel de obra y vallado sobre la costanera", "1"],
                     ["Video de sala", "90 segundos con vistas de dron y renders, para las pantallas de la sala", "1"],
                     ["Reels y piezas", "Redes, pauta y mailing", f"{nreel} + {npz}"],
                     ["Brochure", "Versión digital" + (" e impresa" if v == 1 else "; la impresa, para la apertura de la sala"), "1"]]),
         "widths": [150, 380, 118], "tsize": 8.6,
         "note": "Los renders se entregan en alta para la sala de ventas y la cartelería de obra, y en formatos para redes y portales."},
        {"t": "bullets", "kicker": "Pauta digital", "title": "La pauta, aparte y en dos tandas",
         "items": ["Recomendamos una inversión de ARS 16 a 20 millones en dos tandas: abril, con la landing y la apertura de la sala, "
                   "y fines de mayo, para empujar la preventa.",
                   "Meta (Instagram y Facebook) y Google (búsqueda y YouTube), segmentado a Quilmes, Bernal, Berazategui, Avellaneda y Lanús.",
                   "Brote Sur compra la pauta y la refactura con un fee de 10% sobre la inversión, en facturas aparte de esta propuesta.",
                   "Florencia Giménez presenta el plan de medios después de la aprobación, como hicimos en Ribera Norte."],
         "aside": {"title": "Cómo se factura",
                   "text": "Ejemplo: con ARS 18 millones de inversión, el fee es de ARS 1,8 millones + IVA. Cada tanda se refactura al costo "
                           "al cierre del mes, con los comprobantes de Meta y Google adjuntos."},
         "note": "Inversión sugerida; el monto final lo aprueba el grupo con el plan de medios."},
        {"t": "gantt", "kicker": "Cronograma", "title": "Plan de trabajo", "phases": phases, "weeks": weeks, "row_h": 20 if v == 1 else 21,
         "week_label": "S" if weeks > 11 else "Sem.", "note": gnote},
        {"t": "team", "kicker": "Equipo", "title": "Quiénes trabajan con Ribera",
         "people": [_p(TOMAS, "Concepto e identidad"), _p(ROCIO, "Identidad y sala de ventas"), _p(NACHO, "Landing y brochure"),
                    _p(CAMI, "Piezas y adaptaciones"), _p(SANTI, "Textos y guiones"), _p(FACU, "Contacto diario con Ribera"),
                    _p(NICO, "Reels, video de sala y dron"), _p(FLOR, "Plan de medios en dos tandas")],
         "note": "Renders: Estudio Vértice 3D (torres 1 y 2 de Ribera Norte), contratado directo por Ribera; nosotros damos el brief y revisamos cada render. El vuelo de dron lo hace un piloto con habilitación de ANAC."},
    ]
    changes = {2: ("Después de la reunión con Lorena y Martín del martes 3/3 ajustamos el alcance:",
                   {"render": "Los interiores de 1 y 2 ambientes parten de los renders que ya encargó el estudio de arquitectura: de 14 a 12 renders.",
                    "tour": "El recorrido 360° se hace con el departamento modelo terminado; lo resuelve el área comercial de Ribera.",
                    "adapt": "Brochure solo digital en esta etapa; la versión impresa sale del mismo archivo para la apertura de la sala."}),
               3: ("Con la definición del directorio del miércoles 11/3 cerramos el alcance:",
                   {"reel": "Los reels de avance de obra pasan al abono desde junio: quedan 4 reels de lanzamiento.",
                    "pieza": "Las piezas de mantenimiento en redes salen de las 24 piezas mensuales del abono: de 30 a 22 piezas de campaña.",
                    "adapt": "Menos adaptaciones por las piezas que pasan al abono."})}
    return {"kind": "deck", "contact": ("Lorena Báez", "Jefa de Comunicación"), "title": "Ribera Sur", "short": "Lanzamiento Ribera Sur",
            "sub": "Identidad, sala de ventas y lanzamiento · Quilmes", "vlabel": {1: None, 2: None, 3: "final"}[v],
            "file": {1: "Ribera Sur - propuesta lanzamiento v1.pdf", 2: "Ribera Sur - propuesta lanzamiento v2.pdf",
                     3: "Ribera Sur - propuesta lanzamiento v3 FINAL.pdf"}[v],
            "items": _rs_items(v), "p0": 0.12, "slides": slides, "changes": changes.get(v, ("", {})),
            "terms_extra": ["<b>Renders y fotos:</b> uso sin límite de tiempo para la comercialización de Ribera Sur, en todos los medios.",
                            "<b>Sala de ventas:</b> incluye diseño y supervisión del montaje; impresión y montaje los contrata Ribera."],
            "not_included": "renders y recorrido 360° (los cotiza y factura Estudio Vértice 3D directo a Grupo Ribera: $ 620.000 + IVA por render), "
                            "pauta digital (plan aparte; fee de 10% sobre la inversión), impresión y montaje de la sala, maqueta física, impresión del brochure.",
            "next": {1: [("Comentarios", "Antes del miércoles 4/3."),
                         ("Aprobación y orden de compra", "Con la OC de Compras emitimos la factura de anticipo."),
                         ("Kick-off en el lote", "Semana del 9/3, con Paula Iriarte: planos, tipologías y plan de vuelo del dron."),
                         ("Plan de medios", "Florencia lo presenta con la aprobación.")],
                     2: [("Comentarios", "Antes del miércoles 11/3, para llevar la versión final al directorio."),
                         ("Aprobación y orden de compra", "Con la OC de Compras emitimos la factura de anticipo."),
                         ("Kick-off en el lote", "Semana del 16/3."),
                         ("Plan de medios", "Florencia lo presenta con la aprobación: dos tandas, abril y mayo.")],
                     3: [("Aprobación y orden de compra", "Hasta el viernes 20/3; con la OC emitimos la factura de anticipo."),
                         ("Kick-off y plan de medios", "Semana del 23/3: kick-off en el lote y presentación del plan de pauta en dos tandas."),
                         ("Apertura de la sala", "Sábado 2/5, con la landing y la primera tanda de pauta al aire."),
                         ("Cierre", "Viernes 29/5: entrega de originales y reporte.")]}[v]}


# ======================================================================= Lácteos del Plata – Día del Niño 2026 (Agustina)
@group("PROP-26-09-v1")
def lacteos_dia_del_nino(v):
    items = [It("Concepto creativo de campaña y key visual", 1, "concepto", detail="Idea, KV, manifiesto y guía de aplicación", tag="concepto"),
             It("Producción audiovisual: spot 30\"", 1, "spot", detail="Cortes de 15\" y 6\", música original, una ronda de revisión legal", tag="spot"),
             It("Producción de fotos (jornada, en la locación del rodaje)", 1, "foto", detail="Meriendas familiares y producto", tag="foto"),
             It("Reels «La merienda más larga» (guion, edición, subtítulos)", 3, "reel", tag="reel"),
             It("Piezas estáticas", 12, "pieza", detail="8 redes · 2 vía pública · 2 supermercados", tag="pieza")]
    slides = [
        {"t": "bullets", "kicker": "El brief", "title": "Lo que nos pidieron",
         "items": ["Gabriela nos mandó el brief el 2/6: una campaña de marca para el Día del Niño, al aire del lunes 27/7 al domingo 16/8 "
                   "(el Día del Niño es el 16/8).",
                   "Desde la ley 27.642, los productos con al menos un sello de advertencia no pueden tener publicidad dirigida a chicos: "
                   "ni personajes, ni juegos, ni regalos. La campaña habla con madres y padres.",
                   "Presupuesto de producción: hasta ARS 23 millones. La pauta (Meta, Google y YouTube) va aparte, con el fee de 10%.",
                   "Plazas: Córdoba, Rosario, Mendoza y AMBA, con foco en supermercados.",
                   "El calendario del abono sigue en paralelo; la campaña tiene piezas y reels propios."],
         "aside": {"title": "Brief y reunión",
                   "text": "Brief por mail el martes 2/6/2026. Reunión el jueves 4/6 por videollamada: Gabriela Funes y Silvia Correa "
                           "(Asuntos Legales) por Lácteos; Agustina Paz y Tomás Ledesma por Brote Sur."}},
        {"t": "chart", "kicker": "Contexto", "title": "La compra la decide un adulto",
         "chart_title": "¿Quién decide la compra de yogures y postres para los chicos? (% de hogares)",
         "labels": ["Madre", "Ambos", "Padre", "Abuelos", "Otros"],
         "values": [52, 21, 19, 5, 3], "emph": {0, 1, 2}, "label_idx": {0, 1, 2, 3, 4}, "fmt": _pct,
         "side": [("9 de cada 10", "compras de yogures y postres para chicos las decide la madre, el padre o los dos juntos."),
                  ("La merienda manda", "64% de esos productos se consume entre las 16 y las 19 horas, en casa."),
                  ("La semana del Día del Niño", "vende 18% más que el promedio de agosto (ventas de Lácteos, 2025).")],
         "source": "Fuente: Lácteos del Plata, estudio de hábitos de compra con consultora externa (800 hogares con chicos de 3 a 12 años, marzo 2026), compartido el 4/6/2026."},
        {"t": "numbered", "cols": 3, "kicker": "Objetivos", "title": "Qué queremos lograr",
         "items": [("Vender la semana", "+12% de ventas en la semana del 10 al 16/8, contra la semana del Día del Niño de 2025."),
                   ("Llegar a los adultos", "4 millones de personas de 25 a 50 años alcanzadas en las cuatro plazas."),
                   ("Cero observaciones", "Todas las piezas aprobadas por Legales antes de salir, sin reclamos ni bajas por la ley de etiquetado.")],
         "measure": ("Cómo lo medimos", ["Ventas: datos internos de Lácteos, corte semanal.",
                                         "Alcance por edad: plataformas de pauta (segmentación 25–50 sin públicos infantiles).",
                                         "Aprobaciones: registro de Legales por pieza, en la carpeta compartida de la campaña."])},
        {"t": "insight", "kicker": "Insight",
         "quote": "Lo que los chicos recuerdan del Día del Niño no es el regalo. Es la tarde que pasaron con sus viejos.",
         "sub": "Los regalos se olvidan en una semana; la tarde en la plaza y la merienda en la cocina, no. Para madres y padres, el Día del Niño "
                "también tiene algo de culpa: la semana se los come y el tiempo con los chicos nunca alcanza."},
        {"t": "idea", "kicker": "La idea", "name": "La merienda más larga del año",
         "nsize": 26,
         "text": ["Invitamos a las familias a estirar la merienda del domingo 16/8: sin pantallas, sin apuro, la tarde entera.",
                  "El spot cuenta una merienda de domingo desde la mirada de una madre y un padre que, por una tarde, no miran el reloj.",
                  "Ninguna pieza le habla a los chicos: no hay personajes, juegos ni regalos, y los productos con sellos aparecen con sus sellos."],
         "tagline": "Firma: «Lácteos del Plata. Estirá la merienda.»",
         "kv": {"kind": "poster", "bg": "#E07A3F", "sun": "#F6C343", "cap": "#7A3B1E", "headline": "La merienda más larga del año.",
                "hsize": 22, "footer": "Domingo 16 de agosto · Lácteos del Plata"}},
        {"t": "cards", "kicker": "Ley 27.642", "title": "Cómo cuidamos la ley de etiquetado",
         "cards": [("A quién le hablamos", "Madres, padres y adultos de 25 a 50. La pauta excluye canales, programas y públicos infantiles."),
                   ("Qué no usamos", "Personajes infantiles, animaciones, celebridades, juegos, concursos ni regalos asociados a productos con sellos."),
                   ("Cómo aparece el producto", "Envases reales, con los sellos de advertencia visibles. La merienda es el momento; el producto no es un premio."),
                   ("Quién valida", "Asuntos Legales de Lácteos aprueba guion, KV y cada pieza antes de publicarse. Una ronda de revisión legal incluida.")],
         "note": "Ley 27.642 de Promoción de la Alimentación Saludable y su reglamentación (decreto 151/2022)."},
        {"t": "cards", "kicker": "Canales", "title": "Cómo baja a cada canal",
         "cards": [("Spot", "Spot de 30\" con cortes de 15\" y 6\" para TV regional en Córdoba y digital, en franjas para adultos.", "1 spot + 2 cortes"),
                   ("Redes", "3 reels «La merienda más larga» y 8 piezas para Instagram y Facebook, publicadas desde las cuentas de Lácteos.", "3 reels · 8 piezas"),
                   ("Vía pública", "Dos piezas para pantallas en Córdoba capital y Rosario, del 3 al 16/8.", "2 piezas"),
                   ("Supermercados", "Afiche y cartel de góndola para las cadenas de las cuatro plazas, sin elementos dirigidos a chicos.", "2 piezas + adaptaciones")]},
        {"t": "table", "kicker": "Alcance", "title": "Entregables",
         "rows": [["Entregable", "Detalle", "Cantidad"],
                  ["Concepto y key visual", "Idea, KV, manifiesto y guía de aplicación", "1"],
                  ["Spot 30\"", "Guion, rodaje (1 jornada), postproducción, cortes de 15\" y 6\"", "1 + 2 cortes"],
                  ["Fotos", "Meriendas familiares y producto, en la locación del rodaje", "1 jornada"],
                  ["Reels", "Serie «La merienda más larga»", "3"],
                  ["Piezas estáticas", "Redes (8), vía pública (2) y supermercados (2)", "12"],
                  ["Archivos finales", "Originales abiertos, versiones para imprenta y digitales", "—"]],
         "widths": [150, 380, 118], "tsize": 9.5,
         "note": "Dos rondas de cambios por pieza y una ronda de revisión de Legales. Cambios de concepto una vez aprobado el KV se cotizan aparte.",
         "after": ("Pauta recomendada (aparte)", "ARS 7,5 millones del 27/7 al 16/8 en Meta, Google y YouTube, segmentada a adultos de 25 a 50 en las cuatro plazas. "
                                                 "Brote Sur la compra y la refactura con fee de 10%; Florencia presenta el plan con la aprobación.")},
        {"t": "gantt", "kicker": "Cronograma", "title": "Plan de trabajo", "weeks": 8,
         "phases": [("Aprobación de concepto y guion", 1, 1, None), ("Revisión de Legales", 1, 2, None),
                    ("Preproducción: casting y locación", 2, 2, None), ("Rodaje y jornada de fotos", 4, 1, None),
                    ("Postproducción del spot y cortes", 4, 2, None), ("Reels y piezas", 4, 3, None),
                    ("Campaña al aire", 6, 3, "27/7 al 16/8"), ("Entrega final de archivos", 8, 1, "14/8")],
         "note": "Semana 1 = semana del 22/6/2026 (con aprobación hasta el 19/6). Rodaje la semana del 13/7. Al aire del lunes 27/7 al domingo 16/8; "
                 "entrega final de originales el viernes 14/8."},
        {"t": "team", "kicker": "Equipo", "title": "Quiénes trabajan en la campaña",
         "people": [_p(TOMAS, "Concepto y supervisión creativa"), _p(ROCIO, "KV, fotos y rodaje"), _p(SANTI, "Manifiesto y guion"),
                    _p(AGUS, "Contacto diario con Lácteos"), _p(NICO, "Spot y reels"), _p(NACHO, "Piezas y adaptaciones"),
                    _p(LUCIA, "Publicación (abono vigente)"), _p(FLOR, "Plan de pauta (fee aparte)")],
         "note": "El spot se produce con una productora asociada: equipo técnico, casting y locación incluidos en el valor del spot."},
    ]
    return {"kind": "deck", "contact": ("Gabriela Funes", "Gerente de Marketing"), "title": "La merienda más larga del año",
            "title_size": 34, "short": "Día del Niño 2026", "sub": "Campaña Día del Niño 2026 · Lácteos del Plata",
            "file": "Propuesta Dia del Niño 2026 - Lacteos del Plata.pdf", "items": items, "mode": "mgmt", "p0": None,
            "slides": slides,
            "terms_extra": ["<b>Derechos:</b> spot y fotos por 12 meses en Argentina, en todos los medios. La renovación se cotiza con la productora.",
                            "<b>Talentos:</b> familias de casting, no reconocidas; autorización de ambos padres para los menores; derechos por 12 meses."],
            "not_included": "pauta digital (fee de gestión: 10% sobre la inversión), impresión de piezas de supermercado, compra de espacios de vía pública.",
            "next": [("Comentarios", "Antes del miércoles 17/6."),
                     ("Aprobación y orden de compra", "Hasta el viernes 19/6; con la OC emitimos la factura de anticipo."),
                     ("Kick-off con Legales", "Semana del 22/6: guion, casting y criterios de revisión de cada pieza."),
                     ("Salida al aire", "Lunes 27/7.")]}
