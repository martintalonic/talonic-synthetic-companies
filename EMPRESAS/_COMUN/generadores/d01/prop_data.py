"""Content of Brote Sur proposals (one spec per proposal row of propuestas.csv)."""
from .propuestas import It, TEL, fm
from .base import PEOPLE, CUIT

AGUS, JULI, FACU = PEOPLE["bs06"], PEOPLE["bs05"], PEOPLE["bs07"]


# ======================================================================= Lácteos del Plata – verano 2025 (deck)
def _lac_items(v):
    return [
        It("Concepto creativo de campaña y key visual", 1, "concepto", detail="Idea, KV, manifiesto y guía de aplicación", tag="concepto"),
        It("Producción de fotos (jornada, sin locación)", 2 if v == 1 else 1, "foto",
           detail="Producto 1 L y 200 ml + lifestyle" if v == 1 else "Lifestyle con el 200 ml", tag="foto"),
        It("Producción audiovisual: spot 30\"", 1, "spot", detail="Incluye cortes de 15\" y 6\", música original", tag="spot"),
        It("Reels «Momentos a sorbos»", 4, "reel", detail="Guion, edición y subtítulos", tag="reel"),
        It("Piezas estáticas", 18, "pieza", detail="12 redes · 4 vía pública · 2 PDV", tag="pieza"),
        It("Dirección de arte en rodaje y fotos", 16, "h_arte", tag="arte"),
        It("Adaptaciones de vía pública y PDV (diseño senior)", 1, "h_sr", flex=True, tag="adapt"),
    ]


def lacteos_verano(v):
    pid = f"PROP-25-01-v{v}"
    items = _lac_items(v)
    via = ("Adaptación del KV a chupetes y pantallas en Córdoba capital y Rosario: corredores universitarios y zonas de kioscos."
           if v == 1 else
           "Adaptación del KV a chupetes y pantallas en Córdoba capital (corredor universitario y centro). En Rosario el foco pasa a PDV.")
    fotos = ("Jornadas de producto (1 L y 200 ml) y lifestyle", "2 jornadas") if v == 1 else \
        ("Jornada lifestyle con el 200 ml (packshots del 1 L: banco de imágenes de Lácteos)", "1 jornada")
    if v == 1:
        phases = [("Aprobación de concepto y KV", 1, 1, None), ("Preproducción: guion, casting, locaciones", 1, 2, None),
                  ("Rodaje del spot y jornadas de fotos", 3, 1, None), ("Postproducción del spot y cortes", 3, 2, None),
                  ("Reels y piezas para redes", 3, 3, None), ("Vía pública y kit PDV", 4, 2, None),
                  ("Campaña al aire", 5, 4, "desde el 3/2"), ("Entrega final de archivos", 8, 1, "28/2")]
        weeks, gnote = 8, "Semana 1 = semana del 6/1/2025 (inicio estimado, sujeto a aprobación antes del 23/12). Salida al aire: lunes 3/2. Cierre y entrega de originales: viernes 28/2."
    else:
        phases = [("Aprobación de concepto y KV", 1, 1, None), ("Preproducción: guion, casting, locación", 1, 1, None),
                  ("Rodaje del spot y jornada de fotos", 2, 1, None), ("Postproducción del spot y cortes", 2, 2, None),
                  ("Reels y piezas para redes", 2, 3, None), ("Vía pública y kit PDV", 3, 2, None),
                  ("Campaña al aire", 4, 4, "desde el 3/2"), ("Entrega final de archivos", 7, 1, "28/2")]
        weeks, gnote = 7, "Semana 1 = semana del 13/1/2025 (con aprobación hasta el 8/1). Salida al aire: lunes 3/2. Cierre y entrega de originales: viernes 28/2."
    fecha = "19 de diciembre de 2024 · Versión 1" if v == 1 else "31 de diciembre de 2024 · Versión 2 (ajustada)"
    slides = [
        {"t": "cover", "eyebrow": "Propuesta · Lácteos del Plata", "title": "Verano a sorbos",
         "sub": "Campaña verano 2025 · Línea bebibles (1 L y nuevo 200 ml)", "date_line": fecha,
         "small": "Preparado por Agustina Paz para Gabriela Funes, Gerente de Marketing"},
        {"t": "bullets", "kicker": "El brief", "title": "Lo que nos pidieron",
         "items": ["Sostener las ventas del yogur bebible en enero y febrero, los meses más flojos de la línea.",
                   "Presentar el nuevo formato de 200 ml, pensado para kioscos y para tomar en el momento.",
                   "Plazas prioritarias: Córdoba (plaza fuerte de la marca), Rosario y AMBA.",
                   "Campaña al aire en febrero; material de punto de venta en kioscos desde fines de enero.",
                   "La pauta de medios no forma parte de esta propuesta. Si la gestiona Brote Sur, aplica el fee del 10% sobre la inversión."],
         "aside": {"title": "Reunión de brief",
                   "text": "Martes 10/12/2024, en la planta de Córdoba. Por Lácteos: Gabriela Funes y Diego Arce (Jefe de Producto Bebibles). "
                           "Por Brote Sur: Tomás Ledesma y Agustina Paz."}},
        {"t": "chart", "kicker": "Contexto", "title": "El verano es el valle de la línea bebibles",
         "chart_title": "Ventas en unidades, índice mensual (promedio dic-23 a nov-24 = 100)",
         "labels": ["Dic", "Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov"],
         "values": [92, 84, 82, 96, 104, 108, 106, 110, 109, 104, 101, 104], "emph": {0, 1, 2}, "label_idx": {1, 2, 7},
         "fmt": lambda x: f"{x:.0f}",
         "side": [("−18 puntos en febrero", "Enero y febrero quedan entre 16 y 18 puntos debajo del promedio; julio es el mejor mes del año."),
                  ("El 1 L se toma en casa", "Explica el 74% del volumen: se compra en el súper y se consume en el desayuno."),
                  ("El kiosco es terreno nuevo", "El 200 ml abre un canal donde hoy la marca no está: consumo inmediato, frío, en la calle.")],
         "source": "Fuente: Lácteos del Plata, ventas internas en unidades compartidas en la reunión del 10/12/2024. Índice elaborado por Brote Sur."},
        {"t": "numbered", "cols": 3, "kicker": "Objetivos", "title": "Qué queremos lograr",
         "items": [("Sostener el verano", "Que la caída de ventas de enero y febrero no supere el 8% contra el promedio anual (en la última temporada fue de 17%)."),
                   ("Instalar el 200 ml", "Presencia con material en 1.200 kioscos de Córdoba, Rosario y AMBA durante febrero."),
                   ("Bajar la edad de la marca", "Llegar a 18–30 años en redes: 2,5 millones de reproducciones de los reels en el período.")],
         "measure": ("Cómo lo medimos", ["Ventas: datos internos de Lácteos del Plata, corte semanal desde el 3/2.",
                                         "Distribución del 200 ml: relevamiento de la fuerza de ventas de Lácteos en kioscos.",
                                         "Redes: alcance y reproducciones de los reels, en el reporte de cierre de Brote Sur."])},
        {"t": "insight", "kicker": "Insight",
         "quote": "En verano nadie sale a buscar un yogur. Sale a buscar algo frío para tomar ya.",
         "sub": "El bebible no compite con otros yogures: compite con la gaseosa y el agua saborizada. Para ganar ese momento tiene que estar frío, "
                "a mano y en el lugar donde se decide la compra: la heladera del kiosco."},
        {"t": "idea", "kicker": "La idea", "name": "Verano a sorbos",
         "text": ["Contamos el verano como una sucesión de momentos chicos —la vuelta de la pileta, la siesta, la parada en el kiosco antes del colectivo— "
                  "y al bebible como la forma más rica de tomarlos.",
                  "El 200 ml es el protagonista: entra en la mano, en la mochila y en la heladera del kiosco. El 1 L acompaña en casa, en la mesa familiar.",
                  "El concepto entra en una línea, se adapta a cada pieza y permite una serie de reels con situaciones reales de Córdoba, Rosario y Buenos Aires."],
         "tagline": "Firma de campaña: «Lácteos del Plata. Verano a sorbos.»",
         "kv": {"bg": "#3E8FC8", "sun": "#F6C343", "cap": "#1D4E89", "label": "#1D4E89", "brand_short": "LÁCTEOS\nDEL PLATA",
                "headline": "Verano a sorbos.", "footer": "Nuevo 200 ml · Frutilla, vainilla y durazno"}},
        {"t": "cards", "kicker": "Canales", "title": "Cómo baja a cada canal",
         "cards": [("Redes", "Serie de 4 reels «Momentos a sorbos» y 12 piezas para Instagram y TikTok. Tono cercano, situaciones reales, música original.", "4 reels · 12 piezas"),
                   ("Vía pública", via, "4 piezas + adaptaciones"),
                   ("Punto de venta", "Kit para kioscos: afiche, stopper, cartel de heladera y exhibidor de mostrador para el 200 ml.", "2 piezas madre + adaptaciones"),
                   ("Sampling", "Piezas para la acción de sampling en Villa Carlos Paz y en la costanera de Rosario. La acción la produce la agencia de BTL de Lácteos.", "Diseño de piezas incluido")]},
        {"t": "table", "kicker": "Alcance", "title": "Entregables",
         "rows": [["Entregable", "Detalle", "Cantidad"],
                  ["Concepto y key visual", "Idea, KV, manifiesto y guía de aplicación", "1"],
                  ["Spot 30\"", "Guion, rodaje (1 jornada), postproducción, cortes de 15\" y 6\"", "1 + 2 cortes"],
                  ["Fotos", fotos[0], fotos[1]],
                  ["Reels", "Guion, edición y subtítulos", "4"],
                  ["Piezas estáticas", "Redes (12), vía pública (4) y PDV (2)", "18"],
                  ["Adaptaciones", "Medidas del plan de vía pública y del kit PDV", "según plan"],
                  ["Archivos finales", "Originales abiertos, versiones para imprenta y digitales", "—"]],
         "widths": [150, 380, 118], "tsize": 9.5,
         "note": "Dos rondas de cambios por pieza incluidas. Cambios de concepto una vez aprobado el KV se cotizan aparte.",
         "after": ("Formatos", ["Redes: 1080×1350 (feed), 1080×1920 (historias y reels).", "Vía pública: medidas según el plan de medios aprobado.",
                                "PDV: afiche 50×70, stopper, cartel de heladera y exhibidor de mostrador.", "Spot: 16:9 para TV y digital; 9:16 y 1:1 para redes."]),
         "after_cols": 2},
        {"t": "gantt", "kicker": "Cronograma", "title": "Plan de trabajo", "phases": phases, "weeks": weeks, "note": gnote},
        {"t": "team", "kicker": "Equipo", "title": "Quiénes trabajan en la campaña",
         "people": [("Tomás Ledesma", "Dirección creativa", "Concepto y supervisión creativa"),
                    ("Rocío Benítez", "Dirección de arte", "KV, fotos y rodaje"),
                    ("Santiago Aguirre", "Redacción creativa", "Manifiesto, guion y textos"),
                    ("Agustina Paz", "Cuentas", "Contacto diario con Lácteos"),
                    ("Nicolás Herrera", "Producción audiovisual", "Spot y reels"),
                    ("Ignacio Vera", "Diseño senior", "Piezas y adaptaciones"),
                    ("Lucía Morales", "Community manager", "Publicación de reels (abono vigente)"),
                    ("Florencia Giménez", "Planificación de medios", "Plan de pauta (fee aparte)")],
         "note": "El spot se produce con una productora asociada: equipo técnico, casting y locación están incluidos en el valor del spot."},
    ]
    if v == 2:
        slides.append({"t": "changes", "kicker": "Versión 2", "title": "Qué cambió respecto de la v1",
                       "intro": "Después de la llamada con Gabriela del viernes 27/12 ajustamos el alcance para llegar al presupuesto aprobado para la campaña:",
                       "why": {"foto": "Lácteos aporta packshots del 1 L de su banco de imágenes; hacemos una sola jornada lifestyle con el 200 ml.",
                               "adapt": "La vía pública queda solo en Córdoba; Rosario se trabaja en punto de venta.",
                               "__adj__": "Se recalcula sobre el nuevo alcance."}})
    slides += [
        {"t": "invest", "kicker": "Inversión", "title": "Inversión",
         "note": "Valores en pesos argentinos, netos de IVA, según tarifario 2025. No incluye pauta de medios (fee de gestión: 10% sobre la inversión), "
                 "impresión de materiales ni producción de la acción de sampling."},
        {"t": "terms", "kicker": "Condiciones", "title": "Condiciones comerciales",
         "cols": [["<b>Facturación:</b> 50% de anticipo a la aprobación y 50% a la entrega final.",
                   "<b>Pago:</b> transferencia bancaria a 60 días de la fecha de factura, según las condiciones vigentes con Lácteos del Plata.",
                   "<b>Validez de la propuesta:</b> 15 días corridos.",
                   "<b>Cambios:</b> dos rondas de ajustes por pieza. Rondas adicionales: hora de diseño senior $ 38.000 + IVA."],
                  ["<b>Derechos:</b> uso de imágenes y spot por 12 meses en Argentina, en todos los medios. La renovación se cotiza con la productora.",
                   "<b>Talentos:</b> casting con modelos no reconocidos; derechos de imagen incluidos por 12 meses.",
                   "<b>Música:</b> original, compuesta para la campaña (incluida en el spot).",
                   "<b>No incluye:</b> pauta, impresión, producción del sampling (promotoras y logística) ni envíos."]],
         "foot": "<b>Datos de facturación:</b> Lácteos del Plata S.A. · CUIT 30-17868679-4 · Responsable inscripto · Factura A. "
                 "Emite Brote Sur Comunicación S.R.L., CUIT " + CUIT + "."},
        {"t": "numbered", "kicker": "Próximos pasos", "title": "Cómo seguimos", "w": 560,
         "items": ([("Feedback de esta propuesta", "Antes del lunes 23/12, para llegar con los ajustes antes de las fiestas."),
                    ("Aprobación y orden de compra", "Con la OC emitimos la factura de anticipo."),
                    ("Kick-off", "Semana del 6/1, en Córdoba o por videollamada: cronograma fino, casting y locaciones."),
                    ("Salida al aire", "Lunes 3/2.")] if v == 1 else
                   [("Aprobación", "Hasta el miércoles 8/1, por mail o con la orden de compra."),
                    ("Factura de anticipo", "La emitimos con la OC (50%)."),
                    ("Kick-off", "Semana del 13/1, por videollamada: cronograma fino, casting y locación."),
                    ("Salida al aire", "Lunes 3/2.")])},
        {"t": "thanks", "title": "Gracias.", "lines": ["Agustina Paz", "Ejecutiva de cuentas · Brote Sur", AGUS["email"], TEL]},
    ]
    return {"id": pid, "format": "deck", "lang": "es", "folder": "2025",
            "file": "Propuesta Lacteos verano 2025 - v1.pdf" if v == 1 else "Propuesta Lácteos Verano 2025 v2 FINAL.pdf",
            "doc_title": f"Propuesta Lácteos verano 2025 - v{v}",
            "footer": f"Lácteos del Plata · Campaña verano 2025 · Propuesta v{v} · Confidencial",
            "items": items, "mode": "mgmt", "p0": 0.12, "slides": slides,
            "prev": {"id": "PROP-25-01-v1", "items": _lac_items(1), "p0": 0.12} if v == 2 else None}


# ======================================================================= Northfield – spring catalog (deck, English)
def _nf_items(v):
    U = dict(unit="hour", unit_price=45)
    return [It("Art direction", 40, detail="Grid, typography and photo treatment", tag="ad", **U),
            It(f"Catalog layout ({48 if v == 1 else 44} pages)", 1, detail="Three review rounds", flex=True, tag="cat", **U),
            It("Social assets", 90 if v == 1 else 60,
               detail="Feed posts, stories, carousels and Pinterest pins" if v == 1 else "Feed posts, stories and carousel templates", tag="soc", **U),
            It("Retouching", 40, detail="Up to 160 images, prepress", tag="ret", **U),
            It("Final files and handoff", 16, detail="Print-ready and interactive PDFs, open files", tag="fin", **U)]


def northfield_spring(v=2):
    slides = [
        {"t": "cover", "eyebrow": "Proposal · Northfield Outdoor Co.", "title": "Spring 2026 Catalog & Social Assets", "size": 34,
         "sub": "Catalog design, retouching and a social launch kit", "date_line": f"{'May 5' if v == 1 else 'May 12'}, 2025 · Version {v}",
         "small": "Prepared by Julieta Sosa for Megan Holloway, Creative Director"},
        {"t": "bullets", "kicker": "The brief", "title": "What we heard",
         "items": ["Northfield's in-house team is fully booked with the Fall '25 launch and needs a design partner for the Spring 2026 dealer catalog.",
                   f"Catalog: {48 if v == 1 else 44} pages, six product families, about 120 SKUs. Print run plus an interactive PDF for retail partners.",
                   "Photography is already shot (product and lifestyle). We handle selects, retouching and layout.",
                   "A social launch kit built on the same system: feed posts, stories and carousel templates.",
                   "Files to the printer by June 30, 2025."],
         "aside": {"title": "Calls",
                   "text": ("Intro call with Megan Holloway on April 29 (video call, 10am MT / 1pm in Buenos Aires)." if v == 1 else
                           "Intro call with Megan Holloway on April 29 and scope review on May 8 (video call, 10am MT / 1pm in Buenos Aires).")}},
        {"t": "cards", "kicker": "Process", "title": "How we'll work",
         "cards": [("Kickoff & art direction", "One working session to lock the grid, typography and photo treatment, based on the Northfield brand guidelines.", "Week 1"),
                   ("Layout", "Family by family, in three review rounds. You comment directly on shared PDFs; we consolidate and turn around in 48 hours.", "Weeks 2–5"),
                   ("Retouching & prepress", "Color-corrected selects, clipping paths and CMYK conversion to your printer's specs.", "Weeks 3–6"),
                   ("Social kit & handoff", "Feed, stories and carousel templates, plus open files and a short usage guide.", "Weeks 4–7")],
         "after": ("Reviews and communication", ["Weekly 30-minute call, Tuesdays at 10am MT.",
                                                  "One consolidated round of comments from Northfield per review; we turn it around in 48 hours.",
                                                  "Shared folder with dated versions of every file, so nobody works on an old PDF.",
                                                  "Megan approves each product family before it goes to prepress."]), "after_cols": 2},
        {"t": "table", "kicker": "Scope", "title": "Deliverables",
         "rows": [["Deliverable", "Details", "Qty"],
                  ["Art direction", "Grid, typography and photo treatment for the season", "—"],
                  ["Catalog layout", f"{48 if v == 1 else 44} pages, 6 product families, ~120 SKUs; print and interactive PDF", f"{48 if v == 1 else 44} pp"],
                  ["Retouching", "Product and lifestyle selects, color correction, clipping paths", "up to 160"],
                  (["Social assets", "18 feed posts, 12 stories, 5 carousel templates, 10 Pinterest pins", "45"] if v == 1 else
                   ["Social assets", "12 feed posts, 8 stories, 3 carousel templates", "23"]),
                  ["Final files", "Print-ready PDF/X-4, interactive PDF, packaged open files", "—"]],
         "widths": [140, 400, 108], "tsize": 9.5,
         "note": "Three layout rounds for the catalog and two rounds per social asset are included.",
         "after": ("Print specs (from your printer)", [f"Trim size 8.5 × 11 in, saddle-stitched, {48 if v == 1 else 44} pages + cover.",
                                                       "Cover 100 lb gloss cover, inside 80 lb matte text.",
                                                       "Delivery as PDF/X-4 with 0.125 in bleed and crop marks.",
                                                       "Interactive PDF with clickable SKUs linking to the dealer portal."]), "after_cols": 2},
        {"t": "gantt", "kicker": "Timeline", "title": "Seven weeks to print", "weeks": 7, "week_label": "Wk",
         "phases": [("Kickoff & art direction", 1, 1, None), ("Catalog grid & templates", 1, 2, None), ("Layout (3 rounds)", 2, 4, None),
                    ("Retouching", 3, 3, None), ("Social assets", 4, 3, None), ("Prepress & final files", 6, 2, None),
                    ("Files to printer", 7, 1, "Jun 30")],
         "note": ("Week 1 = week of May 12, 2025, subject to approval by May 9." if v == 1 else "Week 1 = week of May 19, 2025, subject to approval by May 16.")},
        {"t": "team", "kicker": "Team", "title": "Who you'll work with",
         "people": [("Julieta Sosa", "Account Director", "Your main contact"), ("Rocío Benítez", "Art Director", "Grid, type and photo treatment"),
                    ("Ignacio Vera", "Senior Designer", "Catalog layout"), ("Camila Ortiz", "Designer", "Retouching and social kit")],
         "after": ("Selected work", "Lácteos del Plata (brand partner since 2019) · Andina Farma, OTC packaging line (2025) · Hotel Alameda, "
                                    "full rebrand (2025) · Grupo Ribera, real estate launches · Bodega Cuesta Alta, Vendimia 2025."),
         "note": "We work on Argentina time (UTC−3), three hours ahead of Denver in summer: our hours overlap from 7am to 3pm MT."},
    ]
    if v == 2:
        slides.append({"t": "changes", "kicker": "Version 2", "title": "What changed from v1",
                       "intro": "After our call on May 8 we adjusted the scope:",
                       "why": {"cat": "Catalog down from 48 to 44 pages (the accessories spread moves to the website).",
                               "soc": "Pinterest pins dropped and fewer feed posts and stories; email headers stay in-house.",
                               "__adj__": "Recalculated on the new scope."}})
    slides += [
        {"t": "invest", "kicker": "Investment", "title": "Investment",
         "note": "Rate: USD 45 per design hour (2025 rate for international clients). Prices in US dollars. "
                 "Export of services: invoice type E, no VAT or sales tax charged."},
        {"t": "terms", "kicker": "Terms", "title": "Terms",
         "cols": [["<b>Billing:</b> 100% on delivery of final files.",
                   "<b>Payment:</b> wire transfer, net 45. Banco del Plata Austral S.A., SWIFT BPAUARBAXXX (full details on the invoice).",
                   "<b>Invoice:</b> type E (export of services), issued by Brote Sur Comunicación S.R.L., Buenos Aires, Argentina.",
                   "<b>Validity:</b> 15 days."],
                  ["<b>Revisions:</b> three layout rounds and two rounds per social asset. Extra work at USD 45/hour, always quoted first.",
                   "<b>Ownership:</b> all rights to the final files transfer to Northfield upon payment.",
                   "<b>Not included:</b> photography, printing, font and stock licenses, translation."]],
         "foot": "<b>Bill to:</b> Northfield Outdoor Co. · 1650 Wynkoop St, Suite 300, Denver, CO 80202, USA · EIN 84-3176502."},
        {"t": "thanks", "title": "Thank you.", "lines": ["Julieta Sosa", "Account Director · Brote Sur", JULI["email"], TEL],
         "foot": "Buenos Aires, Argentina  ·  www.brotesur.com.ar"},
    ]
    return {"id": f"PROP-25-06-v{v}", "format": "deck", "lang": "en", "folder": "2025",
            "file": f"Northfield_Spring Catalog_proposal_v{v}.pdf", "doc_title": f"Northfield - Spring Catalog proposal v{v}",
            "footer": f"Northfield Outdoor Co. · Spring 2026 Catalog · Proposal v{v}",
            "items": _nf_items(v), "mode": "mgmt", "p0": 0.11, "adj_label": "Project management & coordination",
            "slides": slides, "prev": {"id": "PROP-25-06-v1", "items": _nf_items(1), "p0": 0.11} if v == 2 else None}


# ======================================================================= Martín Echeverría – marca personal (doc, 2 pp)
def echeverria():
    items = [It("Sesión de fotos (media jornada, sin locación)", 0.5, "foto", detail="Fotógrafo, asistente y luz; exteriores y gimnasio", tag="foto"),
             It("Retoque y edición (diseño junior)", 10, "h_jr", detail="25 fotos elegidas", tag="ret"),
             It("Kit de plantillas para redes (diseño senior)", 1, "h_sr", flex=True, detail="6 posteos, 4 historias, 3 carruseles", tag="kit"),
             It("Bio y portadas de destacados (dirección de arte)", 4, "h_arte", tag="bio"),
             It("Dirección de arte de la sesión", 4, "h_arte", tag="da")]
    blocks = [
        ("title", "Presupuesto: marca personal", "Sesión de fotos y kit para redes"),
        ("meta", [("Para", "Martín Echeverría · Coach deportivo"), ("Fecha", "10 de abril de 2026"),
                  ("Preparado por", "Facundo Romero, Ejecutivo de cuentas"), ("Validez", "15 días")]),
        ("h1", "Qué buscás"),
        ("p", "Martín, gracias por la charla del martes. Por lo que nos contaste, querés que tu Instagram muestre lo que hacés de verdad "
              "—los grupos de running en Palermo y el entrenamiento funcional— y que se vea profesional sin depender de nadie para publicar."),
        ("p", "La idea es resolverlo en dos partes: una sesión de fotos que te dé material para varios meses y un kit de plantillas que puedas editar vos desde el celular."),
        ("h1", "Qué incluye"),
        ("bul", ["<b>Sesión de fotos (media jornada, 4 horas):</b> en exteriores y en el gimnasio donde das clases, con dirección de arte. "
                 "Te entregamos 25 fotos editadas, en alta y en formato para redes.",
                 "<b>Retoque:</b> color, piel y limpieza de fondo de las 25 fotos elegidas.",
                 "<b>Kit de plantillas:</b> 6 plantillas de posteo, 4 de historias y 3 de carrusel, con tu tipografía y tus colores, "
                 "editables en la app de diseño que ya usás.",
                 "<b>Bio y destacados:</b> texto de bio y 6 portadas para las historias destacadas.",
                 "<b>Guía de uso:</b> un PDF corto con cómo usar el kit y una videollamada de 30 minutos para probarlo juntos."]),
        ("h1", "Inversión"),
        ("invest", "Valores en pesos. Como sos monotributista te facturamos con factura B: el total con IVA es el importe final a pagar."),
        ("h1", "Forma de pago y plazos"),
        ("bul", ["50% al confirmar ($ 1.573.000 con IVA) y 50% a la entrega ($ 1.573.000).",
                 "Pago por link de pago o por transferencia bancaria, como te quede más cómodo.",
                 "La sesión la coordinamos dentro de las dos semanas posteriores a la confirmación, según el clima.",
                 "Entrega de fotos y kit: tres semanas después de la sesión."]),
        ("h1", "No incluye"),
        ("bul", ["Maquillaje, vestuario o alquiler de locación (si hace falta, lo cotizamos aparte).",
                 "Gestión mensual de la cuenta ni publicación de contenidos.",
                 "Pauta publicitaria."]),
        ("p", "Incluye dos rondas de cambios en el kit. Cualquier duda, escribime o llamame."),
        ("sp", 6),
        ("p", f"Facundo Romero\nEjecutivo de cuentas · Brote Sur\n{FACU['email']} · {TEL}"),
    ]
    return {"id": "PROP-26-07-v1", "format": "doc", "lang": "es", "folder": "2026",
            "file": "Presupuesto Martin Echeverria - marca personal.pdf",
            "doc_title": "Presupuesto Martín Echeverría - marca personal", "header_right": "Presupuesto · Martín Echeverría · abril 2026",
            "items": items, "mode": "mgmt", "p0": 0.11, "adj_label": "Coordinación y producción", "blocks": blocks}


# ======================================================================= Pastas Don Vicente – sitio web (doc, rejected)
def don_vicente_web():
    items = [It("Relevamiento, arquitectura y wireframes (dirección de arte)", 24, "h_arte", tag="wire"),
             It("Jornada de fotos en fábrica y local", 1, "foto", detail="Packshots de 45 productos y fotos de proceso", tag="foto"),
             It("Diseño de interfaz (diseño senior)", 70, "h_sr", detail="7 secciones, versión celular y escritorio", tag="ui"),
             It("Redacción de textos y SEO", 16, "h_sr", tag="tx"),
             It("Desarrollo en CMS, formularios y puesta en línea", 1, "h_sr", flex=True, tag="dev")]
    blocks = [
        ("title", "Propuesta: nuevo sitio web", "Pastas Don Vicente S.A."),
        ("meta", [("Para", "Paula Vicente · Marketing y ventas"), ("Fecha", "21 de enero de 2026"),
                  ("Preparado por", "Facundo Romero, Ejecutivo de cuentas"), ("Validez", "15 días")]),
        ("h1", "1. Quiénes somos"),
        ("p", "Brote Sur es una agencia de comunicación con base en Palermo, Buenos Aires, fundada en 2016. Somos un equipo de 15 personas entre "
              "estrategia, diseño, redacción, producción audiovisual y medios digitales, y trabajamos con marcas de consumo masivo, turismo, salud y educación de todo el país."),
        ("p", "Hacemos sitios institucionales y de producto de punta a punta: definimos la estructura con el cliente, diseñamos cada pantalla, producimos las fotos y los textos "
              "y entregamos un sitio que el equipo del cliente puede actualizar sin depender de nosotros."),
        ("h2", "Algunos clientes"),
        ("p", "Lácteos del Plata · Bodega Cuesta Alta · Grupo Ribera · Clínica Sonrisa Norte · Cervecería Lupular · Hotel Alameda · Café Alfaro · "
              "Andina Farma · Gimnasios Pulso · Editorial Cometa"),
        ("h2", "Dos proyectos cercanos"),
        ("bul", ["<b>Café Alfaro (CABA, 2025).</b> Marca, packaging y fotos de producto para una tostadora de especialidad que vende en su local y a cafeterías.",
                 "<b>Hotel Alameda (Salta, 2025).</b> Rebranding integral y aplicación de la nueva identidad en todas las piezas del hotel, incluido el sitio de reservas."]),
        ("h1", "2. Lo que entendimos"),
        ("p", "Pastas Don Vicente fabrica pastas frescas y secas desde 1978 en Villa Urquiza. Hoy vende en tres locales propios (Villa Urquiza, Saavedra y "
              "Vicente López) y abastece a más de 120 restaurantes y almacenes de CABA y zona norte."),
        ("p", "El sitio actual tiene más de diez años: no se ve bien en el celular, no se puede actualizar desde la empresa y no muestra el catálogo. "
              "Los pedidos mayoristas llegan por teléfono y por mensajes al celular de la fábrica, sin un registro ordenado."),
        ("p", "Para esta etapa nos pidieron:"),
        ("bul", ["Un sitio nuevo que cuente la historia de la familia y de la fábrica.",
                 "El catálogo de productos con fotos, ingredientes y presentaciones (sin venta online por ahora).",
                 "La información de los tres locales: dirección, horarios y cómo llegar.",
                 "Un formulario para clientes mayoristas que ordene las consultas y los pedidos de cotización.",
                 "Que el equipo pueda cargar novedades y cambiar precios de referencia sin ayuda."]),
        ("small", "Reunión en la fábrica con Paula y Roberto Vicente, miércoles 14 de enero de 2026."),
        ("h1", "3. Objetivos del sitio"),
        ("num", ["Ordenar el canal mayorista: que todas las consultas nuevas entren por el formulario y lleguen a ventas con los datos completos.",
                 "Mostrar el catálogo completo (unos 45 productos) con fotos propias.",
                 "Aparecer en las búsquedas locales: «pastas frescas Villa Urquiza», «fábrica de pastas mayorista».",
                 "Que el sitio se actualice desde la empresa."]),
        ("h1", "4. Propuesta"),
        ("h2", "Mapa del sitio"),
        ("table", [["Sección", "Contenido"],
                   ["Inicio", "La historia en una línea, productos destacados, locales y acceso mayorista"],
                   ["Nuestra historia", "Desde 1978: la familia, la fábrica y cómo hacemos las pastas"],
                   ["Productos", "Catálogo por categoría (frescas, rellenas, secas, salsas); ficha con ingredientes y presentaciones"],
                   ["Locales", "Tres locales con mapa, horarios y teléfono"],
                   ["Mayoristas", "Beneficios, condiciones, formulario de alta y pedido de cotización"],
                   ["Recetas", "Notas cortas con recetas y maridajes (las carga el equipo)"],
                   ["Contacto", "Formulario general, redes y datos de la fábrica"]], [40, 126]),
        ("h2", "Funcionalidades"),
        ("table", [["Funcionalidad", "Detalle"],
                   ["Administrador de contenidos", "Carga de productos, recetas y novedades; cambio de precios de referencia"],
                   ["Catálogo filtrable", "Por categoría y por tipo (fresca o seca)"],
                   ["Formulario mayorista", "CUIT, rubro, zona y volumen estimado; aviso por mail a ventas y copia al cliente"],
                   ["Locales con mapa", "Mapa embebido y botón «Cómo llegar»"],
                   ["Botón de mensajería", "Botón flotante de contacto directo con cada local"],
                   ["SEO local", "Estructura, metadatos, datos de negocio local y sitemap"],
                   ["Medición", "Etiquetas de analítica y eventos (formularios, clics al teléfono)"],
                   ["Diseño adaptable", "Pensado primero para el celular"]], [48, 118]),
        ("h2", "Fotos y textos"),
        ("p", "Incluimos una jornada de fotos en la fábrica y en el local de Villa Urquiza: producto (packshots de los 45 productos sobre fondo neutro) y proceso "
              "(amasado, corte, el equipo). Los textos los escribe nuestro redactor a partir de una entrevista con la familia; las recetas las aporta Pastas Don Vicente."),
        ("h1", "5. Cómo trabajamos y plazos"),
        ("p", "Estimamos 10 semanas desde la aprobación. La jornada de fotos se hace en la semana 3, para que el diseño trabaje con material real."),
        ("gantt", [("Relevamiento y arquitectura", 1, 2, None), ("Wireframes", 2, 2, None), ("Jornada de fotos", 3, 1, None),
                   ("Diseño de interfaz", 3, 3, None), ("Textos", 3, 3, None), ("Desarrollo en CMS", 5, 4, None),
                   ("Carga de contenidos y pruebas", 8, 2, None), ("Capacitación y puesta en línea", 10, 1, "x")], 10),
        ("p", "Cada etapa cierra con una aprobación por mail. Hacemos una reunión de seguimiento semanal de 30 minutos por videollamada y compartimos un tablero con el avance."),
        ("h1", "6. Equipo"),
        ("table", [["Rol", "Persona", "Qué hace"],
                   ["Cuenta", "Facundo Romero", "Contacto diario, cronograma y aprobaciones"],
                   ["Dirección creativa", "Tomás Ledesma", "Supervisión creativa"],
                   ["Dirección de arte", "Rocío Benítez", "Diseño de interfaz y dirección de la jornada de fotos"],
                   ["Diseño", "Ignacio Vera", "Wireframes, diseño de pantallas y maquetación"],
                   ["Redacción", "Santiago Aguirre", "Textos del sitio y SEO"],
                   ["Desarrollo", "Desarrollador asociado", "CMS, formularios, integración y puesta en línea"]], [36, 40, 90]),
        ("h1", "7. Inversión"),
        ("invest", "Valores en pesos argentinos, netos de IVA, según tarifario 2026. Las horas son estimadas; si el alcance cambia, lo conversamos antes de avanzar."),
        ("h1", "8. Forma de pago y condiciones"),
        ("bul", ["<b>Pago:</b> 50% de anticipo al aprobar la propuesta y 50% contra la puesta en línea. Transferencia a 15 días de la factura.",
                 "<b>Validez:</b> 15 días corridos.",
                 "<b>Cambios:</b> dos rondas por etapa. Los cambios de alcance se cotizan aparte (hora senior $ 50.000 + IVA).",
                 "<b>Hosting y dominio:</b> a cargo de Pastas Don Vicente. Les recomendamos un plan y lo configuramos sin cargo.",
                 "<b>Mantenimiento:</b> opcional, a partir del segundo mes; lo cotizamos al cerrar el proyecto.",
                 "<b>Propiedad:</b> el sitio, el diseño y las fotos son de Pastas Don Vicente una vez cancelado el total.",
                 "<b>Garantía:</b> 60 días de corrección de errores sin cargo desde la puesta en línea.",
                 "<b>No incluye:</b> tienda online ni pasarela de pagos, integración con el sistema de facturación, pauta."]),
        ("h1", "9. Aceptación"),
        ("p", "Si están de acuerdo, nos devuelven esta página firmada o nos confirman por mail y arrancamos con el relevamiento."),
        ("sign", ("Por Pastas Don Vicente S.A.", "Por Brote Sur Comunicación S.R.L.")),
    ]
    return {"id": "PROP-X-09", "format": "doc", "lang": "es", "folder": "2026", "file": "Pastas Don Vicente - propuesta web.pdf",
            "doc_title": "Pastas Don Vicente - propuesta web", "header_right": "Propuesta sitio web · Pastas Don Vicente · enero 2026",
            "items": items, "mode": "mgmt", "p0": 0.12, "adj_label": "Dirección de proyecto y gestión", "blocks": blocks}


# ======================================================================= Colegio Los Aromos – sitio web v2 (doc)
def _aromos_items(v):
    it = [It("Sitio institucional (hasta 8 secciones, CMS)", 1, "sitio", detail="Arquitectura, diseño, desarrollo y puesta en línea", tag="sitio"),
          It("Versión en inglés completa" if v == 1 else "Versión en inglés: Home y Admisiones", 30 if v == 1 else 10, "h_sr", tag="en"),
          It("Formulario de admisión y agenda de visitas", 14, "h_sr", tag="form")]
    if v == 1:
        it.append(It("Carga inicial de contenidos (diseño junior)", 20, "h_jr", tag="carga"))
    else:
        it.append(It("Capacitación para la carga de contenidos (2 encuentros)", 4, "h_sr", tag="cap"))
    return it


def aromos_web(v=2):
    req = [("RF-01", "Administrador de contenidos", "Edición de textos, imágenes y documentos de todas las secciones por usuarios del colegio."),
           ("RF-02", "Roles de usuario", "Dos perfiles: administrador (Dirección) y editor (secretarías de nivel)."),
           ("RF-03", "Home", "Imagen o video corto de portada, accesos a niveles, admisiones y novedades."),
           ("RF-04", "Páginas de nivel", "Una página por nivel: propuesta, horarios, equipo directivo y galería."),
           ("RF-05", "Recorrido de admisiones", "Paso a paso del proceso, fechas del ciclo, requisitos y preguntas frecuentes."),
           ("RF-06", "Formulario de admisión", "Datos del aspirante y de la familia, nivel y año de ingreso; aviso por mail a Admisiones."),
           ("RF-07", "Agenda de visitas", "Elección de turno según los cupos que carga el colegio; confirmación y recordatorio por mail."),
           ("RF-08", "Exportación de consultas", "Descarga de consultas y visitas agendadas en planilla."),
           ("RF-09", "Novedades", "Noticias con categorías por nivel y destacado en la home."),
           ("RF-10", "Calendario", "Calendario escolar con eventos por nivel."),
           ("RF-11", "Documentos", "Sección de descargas: listas de útiles, reglamentos, formularios."),
           ("RF-12", "Galerías", "Galerías de fotos por nivel y por evento."),
           ("RF-13", "Versión en inglés", "Home y Admisiones en inglés, con selector de idioma."),
           ("RF-14", "Accesos externos", "Enlaces a la plataforma educativa y al sistema de pagos que ya usa el colegio."),
           ("RF-15", "Contacto", "Formulario general, mapa y teléfonos por nivel."),
           ("RF-16", "SEO", "Metadatos, URLs amigables, sitemap y datos estructurados de institución educativa."),
           ("RF-17", "Analítica", "Medición de visitas y eventos: formularios, agenda y descargas."),
           ("RF-18", "Privacidad", "Política de privacidad y consentimiento en los formularios (Ley 25.326).")]
    blocks = [
        ("title", "Propuesta: nuevo sitio web institucional", "Colegio Bilingüe Los Aromos · Versión 2 (ajustada)"),
        ("meta", [("Para", "Mónica Duarte · Directora de Admisiones"), ("Institución", "Asociación Civil Colegio Bilingüe Los Aromos"),
                  ("Fecha", "30 de enero de 2026"), ("Reemplaza a", "Propuesta versión 1 del 20 de enero de 2026"),
                  ("Preparado por", "Facundo Romero, Ejecutivo de cuentas"), ("Validez", "15 días")]),
        ("h1", "1. Resumen"),
        ("p", "El Colegio Los Aromos necesita un sitio nuevo antes de la apertura del ciclo de admisiones 2027, en mayo. El sitio actual no se puede actualizar "
              "desde el colegio, no funciona bien en el celular y la información de admisiones está repartida en varios PDF."),
        ("p", "Proponemos un sitio institucional de 8 secciones con administrador de contenidos, un recorrido de admisiones con formulario y agenda de visitas, "
              "y la home y admisiones también en inglés. Plazo: 11 semanas. Inversión: $ 13.300.000 + IVA."),
        ("h1", "2. Qué cambió respecto de la versión 1"),
        ("p", "Después de la reunión con la Comisión Directiva del martes 27 de enero ajustamos el alcance:"),
        ("changes", {"en": "Solo Home y Admisiones en inglés; el resto del sitio queda en castellano.",
                     "carga": "La carga de contenidos la hace el equipo del colegio.",
                     "cap": "Dos encuentros para el equipo que va a cargar contenidos.",
                     "__adj__": "Bonificación institucional recalculada sobre el nuevo alcance."}),
        ("h1", "3. Objetivos"),
        ("num", ["Que una familia interesada encuentre en dos clics cómo es el colegio, cómo es el proceso de admisión y cómo pedir una visita.",
                 "Ordenar las consultas de admisión: que lleguen por formulario a la Dirección de Admisiones, con los datos completos.",
                 "Mostrar la propuesta bilingüe y los tres niveles con fotos y textos actualizados.",
                 "Que el colegio publique novedades y calendario sin depender de un proveedor."]),
        ("h1", "4. Mapa del sitio"),
        ("table", [["Sección", "Contenido"],
                   ["Inicio", "Portada, accesos a niveles, admisiones y novedades"],
                   ["El colegio", "Historia, proyecto educativo, bilingüismo, instalaciones"],
                   ["Niveles", "Inicial, Primaria y Secundaria (una página por nivel)"],
                   ["Admisiones", "Proceso, fechas, requisitos, preguntas frecuentes, formulario y agenda de visitas"],
                   ["Vida escolar", "Deportes, arte, salidas educativas, comedor"],
                   ["Novedades", "Noticias y calendario escolar"],
                   ["Familias", "Accesos a la plataforma, uniforme, transporte y documentos"],
                   ["Contacto", "Formulario, mapa y teléfonos por nivel"]], [36, 130]),
        ("h1", "5. Alcance funcional"),
        ("p", "Los requerimientos que siguen definen qué entra en el precio. Lo que no figura acá se cotiza aparte."),
        ("table", [["ID", "Requerimiento", "Detalle"]] + [list(r) for r in req], [16, 44, 106], {"size": 8.3, "zebra": True}),
        ("h2", "Requerimientos no funcionales"),
        ("bul", ["Diseño adaptable: celular, tablet y escritorio.",
                 "Accesibilidad: contraste, textos alternativos y navegación por teclado, siguiendo las pautas WCAG 2.1 nivel AA en lo que dependa del diseño y el desarrollo.",
                 "Velocidad: la home carga en menos de 3 segundos en una conexión 4G, con imágenes optimizadas.",
                 "Seguridad: certificado SSL, CMS actualizado a la fecha de entrega y copias de seguridad semanales configuradas en el hosting.",
                 "Compatibilidad: últimas dos versiones de los navegadores principales."]),
        ("h2", "Fuera de alcance"),
        ("bul", ["Hosting y dominio: los contrata el colegio; ayudamos a elegir el plan.",
                 "Integración con la plataforma educativa o con el sistema de cobro de cuotas (solo enlaces).",
                 "Pago online de matrícula o aranceles.",
                 "Traducción al inglés del resto del sitio.",
                 "Carga de contenidos: la hace el colegio (ver capacitación).",
                 "Producción de fotos o video: el colegio aporta el material. Si hace falta, cotizamos una jornada de fotos aparte."]),
        ("h1", "6. Cronograma"),
        ("p", "11 semanas desde la aprobación. Con la aprobación en la primera semana de febrero, el sitio queda en línea a fines de abril, antes de que abran las admisiones."),
        ("gantt", [("Kick-off y relevamiento", 1, 1, None), ("Arquitectura y wireframes", 1, 2, None), ("Diseño de interfaz", 3, 3, None),
                   ("Desarrollo en CMS", 5, 4, None), ("Formulario y agenda de visitas", 7, 2, None), ("Versión en inglés", 8, 1, None),
                   ("Capacitación (2 encuentros)", 8, 2, None), ("Carga de contenidos (colegio)", 8, 3, None), ("Pruebas y ajustes", 10, 1, None),
                   ("Puesta en línea", 11, 1, "x")], 11),
        ("h1", "7. Equipo"),
        ("table", [["Rol", "Persona", "Qué hace"],
                   ["Cuenta", "Facundo Romero", "Contacto diario, cronograma y aprobaciones"],
                   ["Dirección de arte", "Rocío Benítez", "Línea visual y diseño de interfaz"],
                   ["Diseño", "Ignacio Vera", "Wireframes, pantallas y maquetación"],
                   ["Diseño", "Camila Ortiz", "Adaptaciones, galerías y piezas de lanzamiento"],
                   ["Redacción", "Santiago Aguirre", "Microtextos, admisiones y SEO"],
                   ["Desarrollo", "Desarrollador asociado", "CMS, formulario, agenda e integración"]], [32, 42, 92]),
        ("h1", "8. Inversión"),
        ("invest", "Valores en pesos argentinos, netos de IVA, según tarifario 2026. Por la condición de exento del Colegio emitimos factura B, con el IVA incluido en el total."),
        ("h1", "9. Forma de pago y condiciones"),
        ("bul", ["<b>Pago:</b> 50% de anticipo al aprobar ($ 8.046.500 con IVA) y 50% a la puesta en línea ($ 8.046.500).",
                 "<b>Plazo de pago:</b> 30 días de la fecha de factura, por transferencia.",
                 "<b>Validez:</b> 15 días.",
                 "<b>Cambios:</b> dos rondas por etapa (wireframes, diseño y sitio en prueba). Cambios de alcance: hora senior $ 50.000 + IVA.",
                 "<b>Garantía:</b> 60 días de corrección de errores desde la puesta en línea.",
                 "<b>Mantenimiento:</b> opcional desde el segundo mes.",
                 "<b>Propiedad:</b> el sitio y el diseño son del Colegio una vez cancelado el total.",
                 "<b>Datos personales:</b> los datos de los formularios quedan en el hosting del Colegio; Brote Sur no los usa ni los conserva."]),
        ("h1", "10. Aceptación"),
        ("p", "Para avanzar necesitamos la conformidad firmada por la representación legal del Colegio o un mail de aprobación de la Dirección."),
        ("sign", ("Por Asociación Civil Colegio Bilingüe Los Aromos", "Por Brote Sur Comunicación S.R.L.")),
    ]
    if v == 1:
        blocks = _aromos_v1(blocks)
    fn = "Los Aromos - Propuesta sitio web v2 (ajustada).pdf" if v == 2 else "Propuesta sitio web Colegio Los Aromos v1.pdf"
    return {"id": f"PROP-26-01-v{v}", "format": "doc", "lang": "es", "folder": "2026",
            "file": fn, "doc_title": fn[:-4],
            "header_right": f"Propuesta sitio web · Colegio Los Aromos · v{v}", "items": _aromos_items(v), "mode": "bonif",
            "adj_label": "Bonificación institución educativa", "blocks": blocks,
            "prev": {"id": "PROP-26-01-v1", "items": _aromos_items(1), "mode": "bonif"} if v == 2 else None}


def _aromos_v1(blocks):
    """The first version (20/01/2026): whole site in English and content loading by Brote Sur."""
    from decimal import Decimal
    half = fm(Decimal("14615000") * Decimal("1.21") / 2)
    out, k = [], 0
    skip = False
    for b in blocks:
        if b[0] == "h1" and "Qué cambió" in b[1]:
            skip = True
            continue
        if skip:
            if b[0] == "h1":
                skip = False
            else:
                continue
        if b[0] == "title":
            b = ("title", b[1], "Colegio Bilingüe Los Aromos · Versión 1")
        elif b[0] == "meta":
            b = ("meta", [x if x[0] != "Fecha" else ("Fecha", "20 de enero de 2026") for x in b[1] if x[0] != "Reemplaza a"])
        elif b[0] == "p" and "Proponemos un sitio" in b[1]:
            b = ("p", "Proponemos un sitio institucional de 8 secciones con administrador de contenidos, un recorrido de admisiones con formulario "
                      "y agenda de visitas, todo el sitio también en inglés y la carga inicial de contenidos a cargo de Brote Sur. "
                      "Plazo: 11 semanas. Inversión: $ 14.615.000 + IVA.")
        elif b[0] == "table" and b[1][0][0] == "ID":
            b = (b[0], [r if r[0] != "RF-13" else ["RF-13", "Versión en inglés", "Todo el sitio en inglés, con selector de idioma."] for r in b[1]]) + tuple(b[2:])
        elif b[0] == "bul" and any("Traducción al inglés" in x for x in b[1]):
            b = ("bul", [x for x in b[1] if "Traducción al inglés" not in x and "Carga de contenidos" not in x])
        elif b[0] == "gantt":
            b = ("gantt", [("Kick-off y relevamiento", 1, 1, None), ("Arquitectura y wireframes", 1, 2, None), ("Diseño de interfaz", 3, 3, None),
                           ("Desarrollo en CMS", 5, 4, None), ("Formulario y agenda de visitas", 7, 2, None), ("Versión en inglés", 8, 2, None),
                           ("Carga de contenidos (Brote Sur)", 8, 2, None), ("Pruebas y ajustes", 10, 1, None), ("Puesta en línea", 11, 1, "x")], 11)
        elif b[0] == "bul" and b[1][0].startswith("<b>Pago:</b>"):
            b = ("bul", [f"<b>Pago:</b> 50% de anticipo al aprobar ({half} con IVA) y 50% a la puesta en línea ({half})."] + b[1][1:])
        elif b[0] == "h1":
            k += 1
            b = ("h1", f"{k}. " + b[1].split(". ", 1)[1])
        out.append(b)
    return out


SAMPLES = [lambda: lacteos_verano(1), lambda: lacteos_verano(2), lambda: northfield_spring(2), echeverria, don_vicente_web,
           lambda: aromos_web(2)]
