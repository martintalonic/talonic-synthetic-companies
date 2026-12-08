"""Brote Sur proposals - reference briefs (one campaign deck, one document with three versions)."""
from .prop_tpl import group, It


# ======================================================================= Bodega Cuesta Alta – Vendimia 2025 (deck, prospect)
@group("PROP-25-02-v1", "PROP-25-02-v2")
def vendimia_2025(v):
    items = [It("Concepto creativo de campaña y key visual", 1, "concepto", detail="Idea, KV, manifiesto y guía de aplicación", tag="concepto"),
             It("Producción de fotos en viñedo y bodega (jornada)", 2, "foto", detail="Cosecha, equipo, productos y enoturismo", tag="foto"),
             It("Reels de cosecha (guion, edición, subtítulos)", 6 if v == 1 else 4, "reel", tag="reel"),
             It("Piezas estáticas", 20 if v == 1 else 14, "pieza", detail="Redes, bodega y vinotecas", tag="pieza"),
             It("Landing de Vendimia con reservas de visitas", 1, "landing", detail="Turnos de degustación y almuerzos de cosecha", tag="landing"),
             It("Dirección de arte en las jornadas de fotos", 16, "h_arte", tag="arte"),
             It("Material para la bodega y adaptaciones (diseño senior)", 1, "h_sr", flex=True, detail="Cartelería, menú de degustación, etiqueta collar", tag="adapt")]
    if v == 1:
        phases = [("Aprobación de concepto y KV", 1, 1, None), ("Preproducción de fotos", 1, 2, None), ("Jornadas de fotos en Perdriel", 3, 1, None),
                  ("Landing de reservas", 2, 3, None), ("Reels y piezas para redes", 3, 4, None), ("Material bodega y vinotecas", 4, 2, None),
                  ("Campaña al aire", 4, 6, "hasta el 31/3"), ("Cierre y archivos finales", 9, 1, "31/3")]
        weeks, note = 9, "Semana 1 = semana del 27/1/2025 (con aprobación hasta el 24/1). Al aire desde el 17/2, en plena cosecha; cierre el 31/3."
    else:
        phases = [("Aprobación de concepto y KV", 1, 1, None), ("Jornadas de fotos en Perdriel", 1, 1, None), ("Landing de reservas", 1, 2, None),
                  ("Reels y piezas para redes", 1, 4, None), ("Material bodega y vinotecas", 2, 2, None),
                  ("Campaña al aire", 2, 6, "hasta el 31/3"), ("Cierre y archivos finales", 7, 1, "31/3")]
        weeks, note = 7, "Semana 1 = semana del 17/2/2025 (con aprobación hasta el 14/2). Fotos durante la cosecha; campaña hasta el 31/3."
    slides = [
        {"t": "bullets", "kicker": "El brief", "title": "Lo que nos contaron",
         "items": ["Bodega Cuesta Alta elabora en Perdriel, Luján de Cuyo, desde 2004: tres líneas (Cuesta Alta Reserva, Altura y un rosado de malbec) "
                   "y un programa de visitas con degustaciones y almuerzos.",
                   "Quieren aprovechar la Vendimia para llenar las visitas de marzo y vender más en vinotecas de Mendoza y CABA.",
                   "Las redes las maneja Ramiro desde la bodega, sin calendario fijo; es la primera vez que trabajan con una agencia.",
                   "Ventana: de mediados de febrero al 31 de marzo, con la cosecha en marcha."],
         "aside": {"title": "Primera reunión",
                   "text": "Jueves 16/1/2025, por videollamada. Por la bodega: Ramiro Lucero (Brand Manager) y Elena Godoy (Enoturismo). "
                           "Por Brote Sur: Agustina Paz y Rocío Benítez."}},
        {"t": "chart", "kicker": "Contexto", "title": "Marzo es el mes que más visitas recibe la bodega",
         "chart_title": "Visitas a la bodega por mes, 2024 (personas)",
         "labels": ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"],
         "values": [620, 780, 1450, 980, 540, 380, 610, 420, 470, 690, 720, 560], "emph": {2}, "label_idx": {2, 5},
         "fmt": lambda x: f"{x:,.0f}".replace(",", "."),
         "side": [("1.450 visitas en marzo", "Casi el doble del promedio mensual. Pero los sábados se llenan y los días de semana quedan a la mitad."),
                  ("6 de cada 10 llegan por recomendación", "Según la encuesta de salida de la bodega. Las redes casi no aparecen como origen."),
                  ("9.800 seguidores", "Las fotos de viñedo son las que más interacción tienen; el producto solo, las que menos.")],
         "source": "Fuente: Bodega Cuesta Alta, registro de reservas y encuesta de salida 2024, compartidos el 16/1/2025."},
        {"t": "numbered", "cols": 3, "kicker": "Objetivos", "title": "Qué queremos lograr",
         "items": [("Llenar la semana", "Ocupación de 80% en las visitas de lunes a viernes de marzo (en 2024 fue de 48%)."),
                   ("Más vinotecas", "Material de Vendimia en 25 vinotecas de Mendoza y CABA."),
                   ("Una comunidad propia", "Sumar 3.000 seguidores en el período y que las reservas por la web lleguen al 30% del total.")],
         "measure": ("Cómo lo medimos", ["Reservas y ocupación: sistema de turnos de la landing y registro de la bodega.",
                                         "Vinotecas: relevamiento del equipo comercial de la bodega.",
                                         "Redes: seguidores, alcance y clics a reservas, en el reporte de cierre."])},
        {"t": "insight", "kicker": "Insight", "quote": "En Vendimia todos hablan de vino. Pocos te invitan a ver de dónde sale.",
         "sub": "El visitante de marzo ya decidió venir a Mendoza; lo que todavía no eligió es qué bodega visitar. La cosecha a 1.000 metros, "
                "con el equipo trabajando entre las hileras, es algo que Cuesta Alta puede mostrar y otras no."},
        {"t": "idea", "kicker": "La idea", "name": "Subí a la cosecha",
         "text": ["Invitamos a la gente a la cosecha: no a una foto de viñedo, sino a las mañanas de marzo en Perdriel, con el equipo de la bodega "
                  "y las gamelas llenas.",
                  "En redes, una serie de reels contados por quienes cosechan. En la bodega y en vinotecas, la misma invitación: subí, mirá, probá.",
                  "La landing convierte la invitación en reserva: degustaciones de semana y almuerzos de cosecha, con cupos."],
         "tagline": "Firma de campaña: «Cuesta Alta. Subí a la cosecha.»",
         "kv": {"kind": "wine", "bg": "#7A2E3B", "sun": "#F2B84B", "cap": "#4A1A25", "label": "#F3EDE2", "brand_short": "CUESTA\nALTA",
                "headline": "Subí a la cosecha.", "footer": "Vendimia 2025 · Perdriel, Luján de Cuyo"}},
        {"t": "cards", "kicker": "Canales", "title": "Dónde vive la campaña",
         "cards": [("Redes", f"Serie de {6 if v == 1 else 4} reels «Manos de cosecha» y {12 if v == 1 else 8} piezas. Publicación coordinada con el calendario de Ramiro.",
                    f"{6 if v == 1 else 4} reels · {12 if v == 1 else 8} piezas"),
                   ("Landing de reservas", "Página de Vendimia con turnos de degustación y almuerzos, cupos por día y confirmación por mail.", "1 landing"),
                   ("En la bodega", "Cartelería de recorrido, menú de degustación y etiqueta collar para las botellas de Vendimia.", "Material incluido en horas"),
                   ("Vinotecas", "Kit con afiche, cenefa y tarjeta de nota de cata, en Mendoza" + (" y CABA." if v == 1 else "."),
                    f"{8 if v == 1 else 6} piezas")]},
        {"t": "table", "kicker": "Alcance", "title": "Entregables",
         "rows": [["Entregable", "Detalle", "Cantidad"],
                  ["Concepto y key visual", "Idea, KV, manifiesto y guía de aplicación", "1"],
                  ["Fotos", "Dos jornadas en Perdriel: cosecha, equipo, productos, enoturismo", "2 jornadas"],
                  ["Reels", "Guion, edición y subtítulos", "6" if v == 1 else "4"],
                  ["Piezas estáticas", "Redes y vinotecas", "20" if v == 1 else "14"],
                  ["Landing", "Página de Vendimia con reservas", "1"],
                  ["Material para la bodega", "Cartelería, menú de degustación, etiqueta collar", "según necesidad"],
                  ["Archivos finales", "Originales abiertos y banco de fotos editadas", "—"]],
         "widths": [160, 370, 118], "tsize": 9.5,
         "note": "Las fotos quedan para uso de la bodega en sus canales propios sin límite de tiempo."},
        {"t": "gantt", "kicker": "Cronograma", "title": "Plan de trabajo", "phases": phases, "weeks": weeks, "note": note},
        {"t": "team", "kicker": "Equipo", "title": "Quiénes trabajan con la bodega",
         "people": [("Tomás Ledesma", "Dirección creativa", "Concepto y supervisión"), ("Rocío Benítez", "Dirección de arte", "KV y jornadas de fotos"),
                    ("Santiago Aguirre", "Redacción creativa", "Manifiesto y guiones de reels"), ("Agustina Paz", "Cuentas", "Contacto diario con la bodega"),
                    ("Nicolás Herrera", "Producción audiovisual", "Reels de cosecha"), ("Camila Ortiz", "Diseño", "Piezas, landing y material de bodega")],
         "note": "Las dos jornadas de fotos incluyen viáticos del equipo a Mendoza (fotógrafo, asistente y dirección de arte)."},
    ]
    return {"kind": "deck", "contact": ("Ramiro Lucero", "Brand Manager"), "title": "Subí a la cosecha", "short": "Vendimia 2025",
            "sub": "Campaña Vendimia 2025 · Bodega Cuesta Alta", "vlabel": None if v == 1 else "ajustada",
            "file": "Propuesta Bodega Cuesta Alta Vendimia 2025 - v1.pdf" if v == 1 else "Propuesta Cuesta Alta Vendimia 2025 v2.pdf",
            "creds_tags": ["campaign"], "items": items, "p0": 0.10 if v == 1 else 0.12, "slides": slides,
            "changes": ("Después de la llamada con Ramiro del lunes 3/2 ajustamos el alcance al presupuesto de la bodega:",
                        {"reel": "La bodega mantiene su contenido semanal; bajamos de 6 a 4 reels.",
                         "pieza": "Las vinotecas quedan solo en Mendoza en esta etapa: de 20 a 14 piezas.",
                         "adapt": "Menos adaptaciones por el nuevo número de piezas."}),
            "terms_extra": ["<b>Derechos:</b> fotos y reels para uso de la bodega en canales propios sin límite de tiempo; en pauta, 12 meses."],
            "not_included": "pauta (si la gestiona Brote Sur, fee de 10% sobre la inversión), impresión de cartelería y material de vinotecas, envíos.",
            "next": [("Comentarios", "Antes del viernes " + ("24/1." if v == 1 else "14/2.")),
                     ("Aprobación", "Por mail; con la aprobación emitimos la factura de anticipo."),
                     ("Kick-off en Perdriel", "Recorrida por la bodega y el viñedo, y plan de las jornadas de fotos."),
                     ("Salida al aire", "Mediados de febrero, con la cosecha en marcha.")]}


# ======================================================================= Andina Farma – packaging OTC (doc, 3 versions)
SKUS = [("Andigesic 500", "Analgésico", "Comprimidos x 10 / x 20"), ("Andigesic Forte", "Analgésico", "Comprimidos x 10"),
        ("Andigesic Junior", "Analgésico pediátrico", "Suspensión 90 ml"), ("Gastrandi", "Antiácido", "Comprimidos masticables x 12"),
        ("Gastrandi Plus", "Antiácido", "Suspensión 200 ml"), ("Andigrip Día", "Antigripal", "Cápsulas x 10"),
        ("Andigrip Noche", "Antigripal", "Cápsulas x 10"), ("Andigrip Caliente", "Antigripal", "Sobres x 5"),
        ("Toscalm", "Antitusivo", "Jarabe 120 ml"), ("Alergandi", "Antialérgico", "Comprimidos x 10"),
        ("Andiflex Gel", "Antiinflamatorio tópico", "Gel 60 g"), ("Andiflex Spray", "Antiinflamatorio tópico", "Spray 100 ml"),
        ("Sueñandi", "Inductor del sueño (herbal)", "Comprimidos x 20"), ("Andivit C", "Vitamina C", "Efervescentes x 10")]


@group("PROP-25-03-v1", "PROP-25-03-v2", "PROP-25-03-v3")
def andina_otc(v):
    n = {1: 14, 2: 13, 3: 11}[v]
    skus = SKUS[:n] if v < 3 else [s for s in SKUS if s[0] not in ("Sueñandi", "Andivit C", "Andiflex Spray")]
    items = [It("Rediseño de packaging por SKU (estuche y etiqueta)", n, "pack", detail="Desarrollo sobre la ruta elegida y arte final", tag="pack"),
             It("Sistema gráfico de la línea (dirección de arte)", 40, "h_arte", detail="Arquitectura de marca, código de color por necesidad", tag="sistema"),
             It("Mockups 3D para presentación y e-commerce (diseño senior)", 30, "h_sr", tag="mock"),
             It("Supervisión de pruebas de color en imprenta (dirección de arte)", 8, "h_arte", tag="color"),
             It("Adaptación de textos regulatorios y prospectos (diseño junior)", 97, "h_jr", tag="reg")]
    if v == 3:
        items.append(It("Guía de aplicación del sistema (dirección de arte)", 16, "h_arte",
                        detail="Para extender la línea a los productos de la segunda etapa", tag="guia"))
    p0 = None  # no flex item: the management line absorbs the difference
    sku_rows = [["Producto", "Categoría", "Presentación"]] + [list(s) for s in skus]
    blocks = [
        ("h1", "Lo que entendimos"),
        ("p", "Andina Farma vende su línea de venta libre en farmacias de todo el país con un packaging que creció producto por producto: "
              "cada estuche tiene su propia tipografía, el logo cambia de tamaño y de lugar, y en la góndola la línea no se lee como una familia."),
        ("p", "Para 2025 el laboratorio quiere ordenar la línea antes de la temporada de invierno, sin perder el reconocimiento de los productos que más venden "
              "(Andigesic y Andigrip) y cumpliendo los textos aprobados por el área regulatoria."),
        ("bul", ["Que la línea se reconozca como familia en la góndola y en la farmacia online.",
                 "Que el consumidor encuentre su necesidad (dolor, estómago, gripe, alergia) por color y por ícono.",
                 "Que los textos obligatorios se lean y el diseño no se rehaga con cada cambio regulatorio.",
                 "Llegar a imprenta con los primeros estuches antes de fin de mayo."]),
        ("small", "Reunión en la planta de Munro con Silvina Roldán (Jefa de Producto OTC) y el área de Asuntos Regulatorios, martes 11 de febrero de 2025."),
        ("h1", "Alcance"),
        ("p", f"La propuesta cubre {n} productos de la línea" + (" (los tres restantes pasan a una segunda etapa, en el segundo semestre)." if v == 3 else ".")),
        ("table", sku_rows, [52, 52, 62], {"size": 8.4, "zebra": True}),
        ("p", "Por cada producto entregamos el estuche y, cuando corresponde, la etiqueta del envase primario y el diseño del prospecto, "
              "con los textos que nos pasa Asuntos Regulatorios ya aprobados."),
        ("h1", "Cómo trabajamos"),
        ("num", ["<b>Relevamiento:</b> visita a farmacias y a la planta, revisión de troqueles y especificaciones de imprenta.",
                 "<b>Exploración:</b> tres rutas de diseño aplicadas a tres productos testigo (Andigesic 500, Gastrandi y Andigrip Día).",
                 "<b>Desarrollo:</b> la ruta elegida se extiende a toda la línea, con el sistema de color por necesidad y la grilla de textos.",
                 "<b>Artes finales:</b> archivos listos para imprenta según los troqueles de cada proveedor.",
                 "<b>Pruebas de color:</b> acompañamos las pruebas en imprenta de los primeros estuches."]),
        ("h2", "Lo regulatorio"),
        ("p", "Diseñamos sobre una grilla que reserva el espacio de los textos obligatorios (nombre genérico, concentración, condición de venta, "
              "lote y vencimiento) en el mismo lugar en todos los estuches. Las versiones finales las aprueba Asuntos Regulatorios de Andina Farma antes de imprenta."),
        ("h1", "Cronograma"),
        ("p", "14 semanas desde la aprobación. Los tres productos testigo llegan a imprenta en la semana 11; el resto, escalonado hasta la semana 14."),
        ("gantt", [("Relevamiento", 1, 2, None), ("Exploración: 3 rutas", 2, 3, None), ("Presentación y elección de ruta", 5, 1, None),
                   ("Desarrollo de la línea", 6, 5, None), ("Revisión regulatoria", 8, 4, None), ("Artes finales", 10, 4, None),
                   ("Pruebas de color", 11, 3, None), ("Entrega final", 14, 1, "x")], 14),
        ("h1", "Equipo"),
        ("table", [["Rol", "Persona", "Qué hace"],
                   ["Cuenta", "Julieta Sosa", "Contacto con Producto y Regulatorios, cronograma"],
                   ["Dirección creativa", "Tomás Ledesma", "Rutas de diseño y supervisión"],
                   ["Dirección de arte", "Rocío Benítez", "Sistema gráfico y pruebas de color"],
                   ["Diseño senior", "Ignacio Vera", "Desarrollo de estuches y mockups"],
                   ["Diseño", "Camila Ortiz", "Artes finales, textos y prospectos"]], [34, 38, 94]),
    ]
    return {"kind": "doc", "contact": ("Silvina Roldán", "Jefa de Producto OTC"), "org_line": "Laboratorios Andina Farma S.A.",
            "title": "Propuesta: rediseño de packaging", "sub": "Línea de venta libre (OTC) · Andina Farma", "short_title": "Packaging OTC",
            "vlabel": {1: None, 2: None, 3: "final"}[v],
            "file": {1: "Andina Farma - Packaging OTC propuesta v1.pdf", 2: "Andina Farma - Packaging OTC propuesta v2.pdf",
                     3: "Andina Farma_Packaging OTC_v3 final.pdf"}[v],
            "creds_tags": ["packaging", "branding"], "items": items, "p0": p0, "blocks": blocks,
            "changes": ({2: "Después de la reunión del 21 de febrero con Silvina Roldán ajustamos el alcance:",
                         3: "Con la definición de Compras del 28 de febrero cerramos el alcance de esta primera etapa:"}.get(v, ""),
                        {2: {"pack": "Se discontinúa Andivit C: de 14 a 13 productos."},
                         3: {"pack": "Sueñandi y Andiflex Spray pasan a una segunda etapa: 11 productos.",
                             "guia": "Nueva: una guía para que el equipo de Andina pueda extender el sistema a los productos de la segunda etapa."}}.get(v, {})),
            "terms_extra": ["<b>Propiedad:</b> los diseños y artes finales son de Andina Farma una vez cancelado el total.",
                            "<b>Textos regulatorios:</b> los provee y aprueba Andina Farma; Brote Sur no es responsable de su contenido."],
            "not_included": "impresión, troqueles, pruebas de imprenta (costo del proveedor), fotografía de producto, registro de marcas.",
            "accept": "Si están de acuerdo, nos envían la orden de compra o esta propuesta firmada y coordinamos la visita a la planta."}
