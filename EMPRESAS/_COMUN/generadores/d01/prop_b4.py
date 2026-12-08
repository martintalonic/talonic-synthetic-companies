"""Brote Sur proposals - briefs (part 4): websites, branding, packaging, POP and the two export clients in euros (all A4 documents)."""
from .prop_tpl import group, It

TEAM_HDR = ["Rol", "Persona", "Qué hace"]
TEAM_W = [32, 44, 90]


def _team(*rows):
    return ("table", [TEAM_HDR] + [list(r) for r in rows], TEAM_W)


def _eur(desc, qty, rate, tag, detail=None):
    return It(desc, qty, unit="hora", unit_price=rate, tag=tag, detail=detail)


# ======================================================================= Coop. La Unión – sitio web (Feb 2025, sin respuesta)
@group("PROP-X-13")
def coop_web(v):
    items = [It("Sitio institucional (hasta 8 secciones, CMS)", 1, "sitio", detail="Arquitectura, diseño, desarrollo y puesta en línea", tag="sitio"),
             It("Área de asociados con acceso por usuario (diseño senior)", 1, "h_sr", flex=True,
                detail="Descarga de liquidaciones, resúmenes y circulares", tag="asoc"),
             It("Pizarra de precios con carga diaria (diseño senior)", 30, "h_sr", detail="Soja, maíz, trigo y girasol; histórico de 30 días", tag="pizarra"),
             It("Jornada de fotos en Pergamino y una sucursal", 1, "foto", detail="Planta de acopio, laboratorio, equipo y asociados", tag="foto"),
             It("Textos del sitio a partir de entrevistas (redacción)", 16, "h_sr", tag="tx")]
    blocks = [
        ("h1", "Lo que entendimos"),
        ("p", "La Cooperativa Agrícola La Unión trabaja desde 1952 en Pergamino y la zona: acopio de granos, venta de insumos (semillas, fertilizantes "
              "y agroquímicos), asesoramiento agronómico y una estación de servicio para asociados. Tiene casa central en Pergamino y cuatro sucursales "
              "(Mariano Benítez, Guerrico, Manuel Ocampo y Rancagua), y unos 1.100 asociados activos."),
        ("p", "El sitio actual se armó en 2014, no se ve bien en el celular y la información que más consultan los asociados (la pizarra de precios del día "
              "y los horarios de las plantas en cosecha) se publica en mensajes y en un PDF que se actualiza a mano. Las liquidaciones de granos y los "
              "resúmenes de cuenta se entregan en papel en la administración o se mandan por mail uno por uno."),
        ("p", "Para esta etapa la Cooperativa nos pidió:"),
        ("bul", ["Un sitio nuevo que muestre quiénes son, qué servicios dan y dónde están, pensado para el asociado que entra desde el celular en el campo.",
                 "Una pizarra de precios que el equipo comercial actualice todos los días en dos minutos.",
                 "Un área privada donde cada asociado descargue sus liquidaciones, resúmenes y circulares.",
                 "Que la administración pueda publicar novedades, avisos de cosecha y búsquedas laborales sin depender de un proveedor."]),
        ("small", "Videollamada con Ernesto Bianchi (Gerente Administrativo) y Graciela Rossi (secretaria del Consejo de Administración), "
                  "miércoles 19 de febrero de 2025."),
        ("h1", "Objetivos del sitio"),
        ("num", ["Que el asociado encuentre la pizarra del día y los horarios de recepción en menos de diez segundos desde el celular.",
                 "Bajar las consultas telefónicas a la administración por liquidaciones y resúmenes: que el 60% de los asociados use el área privada al cierre de la cosecha gruesa.",
                 "Presentar a la Cooperativa ante productores jóvenes y nuevos asociados de la zona.",
                 "Que la Cooperativa actualice el sitio por su cuenta."]),
        ("h1", "Propuesta"),
        ("h2", "Mapa del sitio"),
        ("table", [["Sección", "Contenido"],
                   ["Inicio", "Pizarra del día, avisos de cosecha, accesos a servicios y al área de asociados"],
                   ["La Cooperativa", "Historia desde 1952, Consejo de Administración, memoria y balance, compromiso con la comunidad"],
                   ["Servicios", "Acopio, insumos, asesoramiento agronómico, estación de servicio y seguros"],
                   ["Pizarra", "Precios de referencia del día por grano y por planta, con histórico de 30 días"],
                   ["Sucursales", "Casa central y cuatro sucursales con mapa, horarios y teléfonos"],
                   ["Novedades", "Noticias, jornadas técnicas y circulares"],
                   ["Asociados", "Ingreso al área privada y cómo asociarse"],
                   ["Contacto", "Formulario general y búsquedas laborales"]], [36, 130]),
        ("h2", "Funcionalidades"),
        ("table", [["Funcionalidad", "Detalle"],
                   ["Administrador de contenidos", "Novedades, circulares, avisos de cosecha y búsquedas laborales; dos perfiles (administración y comercial)"],
                   ["Pizarra de precios", "Carga diaria por grano y planta desde una pantalla simple; destacado en la home y archivo de 30 días"],
                   ["Área de asociados", "Ingreso con CUIT y clave; la administración sube los PDF de liquidaciones y resúmenes y el asociado recibe un aviso por mail"],
                   ["Sucursales con mapa", "Mapa embebido, horarios de recepción en cosecha y botón para llamar"],
                   ["Diseño adaptable", "Pensado primero para el celular y para conexiones rurales lentas"],
                   ["SEO y medición", "Metadatos, sitemap, datos de organización local y etiquetas de analítica"]], [44, 122]),
        ("p", "El área de asociados no se conecta con el sistema de gestión de la Cooperativa: la administración exporta los PDF como lo hace hoy y los sube "
              "en lote. Si más adelante quieren que los datos se vean en línea, lo cotizamos como una segunda etapa."),
        ("h2", "Fotos y textos"),
        ("p", "Incluimos una jornada de fotos en la planta de acopio de Pergamino y en una sucursal a definir: instalaciones, laboratorio de calidad, "
              "el equipo y dos o tres asociados que quieran participar. Los textos los escribe nuestro redactor a partir de entrevistas con la gerencia y el Consejo."),
        ("h1", "Cómo trabajamos y plazos"),
        ("p", "Estimamos 12 semanas desde la aprobación. Con la aprobación a mediados de marzo, el sitio queda en línea a mediados de junio, "
              "antes de la asamblea anual y con la cosecha gruesa en marcha."),
        ("gantt", [("Relevamiento y arquitectura", 1, 2, None), ("Wireframes", 2, 2, None), ("Jornada de fotos en Pergamino", 3, 1, None),
                   ("Textos y entrevistas", 3, 3, None), ("Diseño de interfaz", 4, 3, None), ("Desarrollo en CMS", 6, 4, None),
                   ("Pizarra y área de asociados", 8, 3, None), ("Carga de contenidos y pruebas", 10, 2, None),
                   ("Capacitación y puesta en línea", 12, 1, "x")], 12),
        ("p", "Cada etapa cierra con una aprobación por mail de la gerencia. Hacemos un seguimiento quincenal por videollamada y una visita a Pergamino para la jornada de fotos."),
        ("h1", "Equipo"),
        _team(("Cuenta", "Julieta Sosa", "Contacto con la gerencia, cronograma y aprobaciones"),
              ("Dirección de arte", "Rocío Benítez", "Línea visual, diseño de interfaz y jornada de fotos"),
              ("Diseño", "Ignacio Vera", "Wireframes, pantallas y maquetación"),
              ("Redacción", "Santiago Aguirre", "Entrevistas, textos y SEO"),
              ("Desarrollo", "Desarrolladora asociada", "CMS, pizarra, área de asociados y puesta en línea")),
    ]
    return {"kind": "doc", "contact": ("Ernesto Bianchi", "Gerente Administrativo"), "org_line": "Cooperativa Agrícola La Unión Ltda.",
            "org_label": "Entidad", "title": "Propuesta: nuevo sitio web", "sub": "Cooperativa Agrícola La Unión · Pergamino",
            "short_title": "Propuesta sitio web", "file": "Coop La Union_Propuesta sitio web_feb25.pdf",
            "closing": [("pb",), ("h1", "Próximos pasos"),
                        ("num", ["<b>Consultas:</b> nos pueden escribir o llamar con dudas hasta el viernes 14 de marzo.",
                                 "<b>Aprobación:</b> firma de la gerencia o mail con la aprobación del Consejo; con eso emitimos la factura del anticipo.",
                                 "<b>Relevamiento:</b> reunión en Pergamino con la administración y el área comercial para definir la pizarra y el área de asociados.",
                                 "<b>Jornada de fotos:</b> la coordinamos para la semana 3, antes del pico de recepción de la cosecha gruesa."])],
            "creds_tags": ["web", "editorial"], "items": items, "p0": 0.12, "blocks": blocks,
            "terms_extra": ["<b>Hosting y dominio:</b> a cargo de la Cooperativa; recomendamos un plan y lo configuramos sin cargo.",
                            "<b>Garantía:</b> 60 días de corrección de errores desde la puesta en línea.",
                            "<b>Propiedad:</b> el sitio, el diseño y las fotos son de la Cooperativa una vez cancelado el total."],
            "not_included": "integración con el sistema de gestión, viáticos fuera de la jornada de fotos, mantenimiento mensual (opcional, desde el segundo mes).",
            "accept": "Si están de acuerdo, nos envían esta propuesta firmada por la gerencia o la aprobación del Consejo por mail, y coordinamos el relevamiento."}


# ======================================================================= Pastas Don Vicente – web + tienda online (Feb 2026, sin respuesta)
@group("PROP-X-01")
def don_vicente_tienda(v):
    items = [It("Relevamiento, arquitectura y wireframes (dirección de arte)", 36, "h_arte", tag="wire"),
             It("Jornadas de fotos en fábrica y local", 2, "foto", detail="Packshots de 45 productos, platos y proceso", tag="foto"),
             It("Diseño de interfaz: sitio y tienda (diseño senior)", 100, "h_sr", detail="Celular y escritorio", tag="ui"),
             It("Desarrollo de la tienda online, medios de pago y envíos (diseño senior)", 1, "h_sr", flex=True,
                detail="Catálogo, carrito, pago, zonas de envío y retiro en local", tag="dev"),
             It("Redacción de textos, fichas de producto y SEO", 20, "h_sr", tag="tx"),
             It("Carga inicial de 45 productos (diseño junior)", 24, "h_jr", tag="carga"),
             It("Capacitación al equipo (2 encuentros)", 4, "h_sr", tag="cap")]
    blocks = [
        ("h1", "Lo que entendimos"),
        ("p", "Pastas Don Vicente fabrica pastas frescas y secas desde 1978 en Villa Urquiza. Vende en tres locales propios (Villa Urquiza, Saavedra y "
              "Vicente López) y abastece a más de 120 restaurantes y almacenes de CABA y zona norte."),
        ("p", "En enero recibieron una propuesta nuestra para un sitio institucional con catálogo, sin venta online. En la reunión del 5 de febrero nos contaron "
              "por qué no avanzaron: lo que necesitan es vender por internet. Hoy toman pedidos por mensajes al celular de cada local, sobre todo los fines de "
              "semana, y no tienen forma de cobrar por adelantado ni de ordenar los repartos."),
        ("p", "Para esta etapa nos pidieron:"),
        ("bul", ["Una tienda online para el público con las pastas frescas, secas, salsas y combos, con pago al hacer el pedido.",
                 "Envíos propios a CABA y zona norte en franjas horarias, y retiro sin costo en cualquiera de los tres locales.",
                 "Un canal ordenado para mayoristas: alta de clientes, lista de precios mayorista y pedido mínimo.",
                 "Mantener lo que ya les gustaba de la propuesta de enero: la historia de la familia, la fábrica y las recetas."]),
        ("small", "Reunión en la fábrica con Paula Vicente (Marketing y ventas) y Roberto Vicente (Gerente General), jueves 5 de febrero de 2026."),
        ("h1", "Objetivos"),
        ("num", ["Llegar a 300 pedidos online por mes al sexto mes, con un ticket promedio de $ 28.000.",
                 "Que el 80% de los pedidos de fin de semana entren por la tienda y no por mensajes.",
                 "Ordenar el canal mayorista: alta, lista de precios y pedidos en un solo lugar.",
                 "Que el equipo cargue productos, precios y stock sin ayuda."]),
        ("h1", "Propuesta"),
        ("h2", "Mapa del sitio"),
        ("table", [["Sección", "Contenido"],
                   ["Inicio", "Productos de la semana, combos, envíos y acceso a la tienda"],
                   ["Tienda", "Catálogo por categoría (frescas, rellenas, secas, salsas, combos) con carrito y pago"],
                   ["Nuestra historia", "Desde 1978: la familia, la fábrica y cómo hacemos las pastas"],
                   ["Locales", "Tres locales con mapa, horarios y retiro de pedidos"],
                   ["Mayoristas", "Condiciones, alta de cliente y acceso a la lista mayorista"],
                   ["Recetas", "Notas cortas con recetas (las carga el equipo)"],
                   ["Ayuda", "Zonas y costos de envío, cambios, preguntas frecuentes y contacto"]], [36, 130]),
        ("h2", "Cómo funciona la tienda"),
        ("table", [["Funcionalidad", "Detalle"],
                   ["Catálogo con stock", "Variantes por peso y presentación; stock por local; productos sin stock se ocultan solos"],
                   ["Carrito y pago", "Tarjeta de crédito y débito, transferencia y link de pago; confirmación por mail y mensaje"],
                   ["Envíos y retiro", "Zonas con costo y pedido mínimo; franjas horarias de reparto; retiro en el local elegido"],
                   ["Pastas frescas", "Corte de pedidos a las 18 h para el reparto del día siguiente; aviso de cadena de frío"],
                   ["Mayoristas", "Usuario con lista de precios propia, pedido mínimo y pago a 15 días para cuentas aprobadas"],
                   ["Panel de pedidos", "Estados (recibido, en preparación, en reparto, entregado) y planilla diaria de repartos por zona"],
                   ["Promociones y medición", "Cupones y combos de fin de semana; analítica de ventas y carritos abandonados"]], [40, 126]),
        ("p", "La tienda se arma sobre una plataforma de comercio electrónico con abono mensual a cargo de Pastas Don Vicente (les recomendamos un plan "
              "según el volumen de pedidos). La facturación electrónica sigue en el sistema que ya usan en los locales; la integración entre ambos no está incluida."),
        ("h2", "Fotos y textos"),
        ("p", "Dos jornadas de fotos: una de packshots de los 45 productos sobre fondo neutro (lo que pide una tienda), y otra de platos, proceso y "
              "equipo en la fábrica y el local de Villa Urquiza. Los textos y las fichas de producto los escribe nuestro redactor; las recetas las aporta la familia."),
        ("h1", "Cómo trabajamos y plazos"),
        ("p", "14 semanas desde la aprobación. La tienda sale primero en modo de prueba con un grupo de clientes de los locales durante dos semanas, "
              "y después se abre al público."),
        ("gantt", [("Relevamiento y arquitectura", 1, 2, None), ("Wireframes de sitio y tienda", 2, 2, None), ("Jornadas de fotos", 3, 2, None),
                   ("Diseño de interfaz", 4, 3, None), ("Textos y fichas de producto", 4, 4, None), ("Desarrollo de tienda y pagos", 6, 5, None),
                   ("Carga de productos", 9, 2, None), ("Prueba con clientes de los locales", 11, 2, None), ("Ajustes y capacitación", 13, 1, None),
                   ("Apertura al público", 14, 1, "x")], 14),
        ("h1", "Equipo"),
        _team(("Cuenta", "Agustina Paz", "Contacto diario, cronograma y aprobaciones"),
              ("Dirección de arte", "Rocío Benítez", "Diseño de interfaz y dirección de las jornadas de fotos"),
              ("Diseño", "Ignacio Vera", "Wireframes y pantallas de sitio y tienda"),
              ("Diseño", "Camila Ortiz", "Carga de productos, banners y combos"),
              ("Redacción", "Santiago Aguirre", "Historia, fichas de producto y SEO"),
              ("Desarrollo", "Desarrolladora asociada", "Tienda, pagos, envíos y puesta en línea")),
    ]
    return {"kind": "doc", "contact": ("Paula Vicente", "Marketing y ventas"), "org_line": "Pastas Don Vicente S.A.",
            "title": "Propuesta: sitio web y tienda online", "sub": "Pastas Don Vicente S.A.", "short_title": "Sitio y tienda online",
            "file": "Propuesta Pastas Don Vicente web + tienda online.pdf", "creds_tags": ["web", "branding"], "items": items, "p0": 0.12,
            "closing": [("h1", "Próximos pasos"),
                        ("num", ["<b>Comentarios:</b> antes del viernes 20 de febrero.",
                                 "<b>Plataforma:</b> elegimos juntos la plataforma de comercio electrónico y el plan, según el volumen de pedidos que esperan.",
                                 "<b>Relevamiento en la fábrica:</b> con Paula, Roberto y el encargado de reparto, para definir zonas, franjas y pedido mínimo.",
                                 "<b>Jornadas de fotos:</b> las coordinamos para la semana 3, con la producción de un día normal de fábrica."])],
            "blocks": blocks,
            "terms_extra": ["<b>Plataforma y comisiones:</b> el abono de la plataforma, el dominio y las comisiones de los medios de pago están a cargo de Pastas Don Vicente.",
                            "<b>Garantía:</b> 60 días de corrección de errores desde la apertura al público.",
                            "<b>Propiedad:</b> el sitio, el diseño y las fotos son de Pastas Don Vicente una vez cancelado el total."],
            "not_included": "integración con el sistema de facturación, logística de reparto, pauta para el lanzamiento (la cotizamos aparte si la necesitan).",
            "accept": "Si están de acuerdo, nos confirman por mail o nos devuelven esta propuesta firmada y arrancamos con el relevamiento en la fábrica."}


# ======================================================================= Bodega Los Cardos – sitio web (Feb 2026, rechazada)
@group("PROP-X-16")
def cardos_web(v):
    items = [It("Sitio institucional (hasta 8 secciones, CMS)", 1, "sitio", detail="Arquitectura, diseño, desarrollo y puesta en línea", tag="sitio"),
             It("Tienda online de vinos (diseño senior)", 1, "h_sr", flex=True, detail="Catálogo, carrito, pagos, envíos y control de edad", tag="tienda"),
             It("Reservas de visitas y degustaciones (diseño senior)", 30, "h_sr", detail="Turnos, cupos y confirmación por mail", tag="reservas"),
             It("Versión completa en inglés (diseño senior)", 40, "h_sr", detail="Traducción, carga y revisión", tag="en"),
             It("Jornada de fotos en viñedo y bodega", 1, "foto", tag="foto"),
             It("Fichas técnicas de 18 etiquetas (diseño junior)", 20, "h_jr", tag="fichas")]
    blocks = [
        ("h1", "Lo que entendimos"),
        ("p", "Bodega Los Cardos elabora en Cafayate desde 1998, con 45 hectáreas propias a 1.700 metros. Tiene cuatro líneas (Los Cardos, Cardón Reserva, "
              "Quebrada y una línea de espumantes) y 18 etiquetas, con el torrontés y el malbec como protagonistas. La bodega recibe unas 1.500 visitas por mes "
              "en temporada alta, la mitad de turistas extranjeros."),
        ("p", "El sitio actual no permite reservar visitas ni comprar: las reservas llegan por mail y por mensajes, y quien quiere comprar vino desde otra "
              "provincia tiene que escribir y esperar un presupuesto de envío. Además está solo en castellano."),
        ("bul", ["Un sitio nuevo, bilingüe, que transmita el paisaje de los Valles Calchaquíes y la historia de la bodega.",
                 "Reservas de visitas y degustaciones con cupos por turno.",
                 "Venta online de vinos con envío a todo el país.",
                 "Fichas técnicas de cada etiqueta para distribuidores, vinotecas y prensa."]),
        ("small", "Videollamada con Federico Arias (Gerente Comercial) y Carla Michel (Enoturismo), jueves 5 de febrero de 2026."),
        ("h1", "Objetivos"),
        ("num", ["Que el 50% de las visitas se reserven por el sitio en la temporada de invierno.",
                 "Vender online 400 cajas por año, sobre todo a clientes que ya visitaron la bodega.",
                 "Que el turista extranjero encuentre todo en inglés, desde la reserva hasta el pago.",
                 "Que el equipo de la bodega actualice precios, stock y novedades sin ayuda."]),
        ("h1", "Propuesta"),
        ("h2", "Mapa del sitio"),
        ("table", [["Sección", "Contenido"],
                   ["Inicio", "Paisaje, próximas experiencias, vinos destacados y accesos a reservas y tienda"],
                   ["La bodega", "Historia, viñedos en altura, equipo enológico y sustentabilidad"],
                   ["Vinos", "Cuatro líneas y 18 etiquetas con ficha técnica descargable"],
                   ["Visitas", "Recorridos, degustaciones y almuerzos; reserva con cupos"],
                   ["Tienda", "Vinos, cajas surtidas y regalos empresariales"],
                   ["Novedades", "Prensa, premios y vendimia"],
                   ["Distribuidores", "Dónde comprar en el país y contacto comercial"],
                   ["Contacto", "Formulario, mapa y cómo llegar desde Salta"]], [36, 130]),
        ("h2", "Funcionalidades"),
        ("table", [["Funcionalidad", "Detalle"],
                   ["Reservas", "Turnos por experiencia con cupos, pago de seña opcional, confirmación y recordatorio por mail"],
                   ["Tienda online", "Catálogo con stock, cajas por 6, carrito, pago con tarjeta y transferencia, envíos por zona"],
                   ["Control de edad", "Confirmación de mayoría de edad al ingresar y en el pago (Ley 24.788)"],
                   ["Bilingüe", "Todo el sitio en castellano e inglés, con selector de idioma"],
                   ["Fichas técnicas", "Una ficha por etiqueta en PDF, generada desde el administrador"],
                   ["Administrador", "Precios, stock, cupos de visitas, novedades y fichas"],
                   ["Medición", "Analítica de reservas, ventas y origen del tráfico"]], [40, 126]),
        ("h2", "Fotos"),
        ("p", "Una jornada de fotos en la bodega y el viñedo, con luz de la mañana y del atardecer: paisaje, sala de barricas, equipo, experiencias de visita "
              "y las 18 botellas sobre fondo neutro. El equipo viaja a Cafayate el día anterior."),
        ("h1", "Cómo trabajamos y plazos"),
        ("p", "12 semanas desde la aprobación, para tener el sitio en línea antes de las vacaciones de invierno."),
        ("gantt", [("Relevamiento y arquitectura", 1, 2, None), ("Wireframes", 2, 2, None), ("Jornada de fotos en Cafayate", 3, 1, None),
                   ("Diseño de interfaz", 3, 3, None), ("Desarrollo del sitio", 5, 4, None), ("Tienda y reservas", 6, 4, None),
                   ("Versión en inglés", 8, 2, None), ("Fichas técnicas", 8, 2, None), ("Pruebas y capacitación", 10, 2, None),
                   ("Puesta en línea", 12, 1, "x")], 12),
        ("h1", "Equipo"),
        _team(("Cuenta", "Facundo Romero", "Contacto diario, cronograma y aprobaciones"),
              ("Dirección creativa", "Tomás Ledesma", "Supervisión creativa"),
              ("Dirección de arte", "Rocío Benítez", "Diseño de interfaz y jornada de fotos"),
              ("Diseño", "Ignacio Vera", "Pantallas, tienda y fichas técnicas"),
              ("Redacción", "Santiago Aguirre", "Textos en castellano y SEO"),
              ("Desarrollo", "Desarrolladora asociada", "Sitio, tienda, reservas e idiomas")),
    ]
    return {"kind": "doc", "contact": ("Federico Arias", "Gerente Comercial"), "org_line": "Bodega Los Cardos S.A.",
            "title": "Propuesta: sitio web, reservas y tienda online", "sub": "Bodega Los Cardos · Cafayate, Salta", "short_title": "Propuesta sitio web",
            "file": "Bodega Los Cardos - propuesta sitio web y tienda.pdf", "creds_tags": ["web", "campaign"], "items": items, "p0": 0.10,
            "blocks": blocks,
            "terms_extra": ["<b>Plataforma:</b> el abono de la tienda, el dominio y las comisiones de los medios de pago están a cargo de la bodega.",
                            "<b>Garantía:</b> 60 días de corrección de errores desde la puesta en línea."],
            "not_included": "viáticos del equipo a Cafayate (pasajes y traslados, al costo), logística de envíos, traducción a otros idiomas, pauta.",
            "accept": "Si están de acuerdo, nos devuelven esta propuesta firmada o nos confirman por mail y coordinamos el viaje a la bodega."}


# ======================================================================= Estudio Ferrari – identidad y sitio (Mar 2026, aceptada)
@group("PROP-26-04-v1")
def ferrari(v):
    items = [It("Identidad: logotipo, paleta y tipografías (dirección de arte)", 32, "h_arte", tag="id"),
             It("Aplicaciones: papelería, firma de mail y plantillas (diseño senior)", 24, "h_sr",
                detail="Plantillas de informes y de presentaciones", tag="apl"),
             It("Diseño de interfaz del sitio, 5 secciones (diseño senior)", 40, "h_sr", tag="ui"),
             It("Desarrollo en CMS, formulario y puesta en línea (diseño senior)", 1, "h_sr", flex=True, tag="dev"),
             It("Textos del sitio (redacción)", 12, "h_sr", tag="tx")]
    blocks = [
        ("h1", "Lo que entendimos"),
        ("p", "Estudio Ferrari & Asociados es un estudio contable fundado en 1984 en el centro porteño. Hoy lo dirigen tres socios y trabajan 22 personas "
              "en impuestos, contabilidad, liquidación de sueldos y asesoramiento societario para unas 180 pymes y profesionales."),
        ("p", "La marca no cambió desde los noventa: el logo es un monograma que no se lee en pantalla, cada área usa sus propias plantillas y el sitio "
              "es una página única sin información de servicios. Laura nos contó que en las reuniones con clientes nuevos, sobre todo empresas jóvenes, "
              "el estudio se ve más antiguo de lo que es."),
        ("p", "No buscan una identidad de manual completo: quieren una marca actualizada, aplicada a lo que usan todos los días, y un sitio simple que presente al estudio."),
        ("small", "Reunión en el estudio (Tucumán 1455, piso 8) con Laura Ferrari (Socia) y Martín Abal (Socio, área impuestos), viernes 13 de marzo de 2026."),
        ("h1", "Alcance"),
        ("h2", "Identidad"),
        ("bul", ["Logotipo actualizado: dos rutas de diseño, una de evolución del monograma y otra nueva, y desarrollo de la elegida.",
                 "Paleta, tipografías (con alternativas gratuitas para Word y presentaciones) y una guía de uso de 12 páginas.",
                 "Papelería: tarjetas, hoja membretada y sobre; firma de mail para las 22 personas.",
                 "Plantillas de informe mensual al cliente (Word) y de presentación, con ejemplos armados."]),
        ("h2", "Sitio web"),
        ("table", [["Sección", "Contenido"],
                   ["Inicio", "Quiénes son, para quién trabajan y acceso a contacto"],
                   ["Servicios", "Impuestos, contabilidad, sueldos y societario, con preguntas frecuentes"],
                   ["El estudio", "Historia, socios y equipo"],
                   ["Novedades", "Vencimientos del mes y notas cortas que carga el estudio"],
                   ["Contacto", "Formulario, mapa y teléfonos; aviso por mail al socio de cada área"]], [36, 130]),
        ("p", "El sitio se arma en un administrador de contenidos simple para que el estudio publique el calendario de vencimientos y novedades. "
              "Las fotos del equipo las aporta el estudio; si hace falta, cotizamos una jornada de retratos aparte."),
        ("h1", "Cómo trabajamos y plazos"),
        ("p", "10 semanas desde la aprobación. Con la aprobación a principios de abril, la marca nueva y el sitio quedan listos a mediados de junio, "
              "antes del vencimiento de ganancias y bienes personales de las personas humanas."),
        ("gantt", [("Relevamiento", 1, 1, None), ("Dos rutas de logotipo", 2, 2, None), ("Presentación y elección", 4, 1, None),
                   ("Guía y aplicaciones", 5, 2, None), ("Plantillas de informe y presentación", 6, 2, None), ("Diseño del sitio", 5, 2, None),
                   ("Desarrollo y textos", 7, 3, None), ("Puesta en línea", 10, 1, "x")], 10),
        ("h1", "Equipo"),
        _team(("Cuenta", "Julieta Sosa", "Contacto con los socios, cronograma y aprobaciones"),
              ("Dirección de arte", "Rocío Benítez", "Rutas de logotipo y guía de uso"),
              ("Diseño", "Ignacio Vera", "Aplicaciones y plantillas"),
              ("Redacción", "Santiago Aguirre", "Textos del sitio"),
              ("UX/UI", "Emiliano Fernández (asociado)", "Diseño de pantallas del sitio"),
              ("Desarrollo", "Victoria González (asociada)", "CMS, formulario y puesta en línea")),
    ]
    return {"kind": "doc", "contact": ("Laura Ferrari", "Socia"), "org_line": "Estudio Ferrari & Asociados S.C.",
            "title": "Propuesta: identidad y sitio web", "sub": "Estudio Ferrari & Asociados", "short_title": "Identidad y sitio",
            "file": "Estudio Ferrari_Identidad y sitio web_propuesta.pdf", "creds_tags": ["branding", "web"], "items": items, "p0": 0.11,
            "closing": [("h1", "Próximos pasos"),
                        ("num", ["<b>Aprobación:</b> por mail o con esta propuesta firmada; con eso emitimos la factura del anticipo.",
                                 "<b>Relevamiento con los socios:</b> una reunión de 90 minutos en el estudio para revisar las piezas actuales y cómo las usa cada área.",
                                 "<b>Accesos:</b> nos pasan los datos del dominio y del sitio actual para preparar la migración.",
                                 "<b>Presentación de rutas:</b> en la semana 4, en el estudio."])],
            "blocks": blocks,
            "terms_extra": ["<b>Hosting y dominio:</b> a cargo del estudio; migramos el dominio actual sin cargo.",
                            "<b>Propiedad:</b> la marca, las plantillas y el sitio son del estudio una vez cancelado el total."],
            "not_included": "registro de marca, impresión de papelería, jornada de retratos, mantenimiento mensual del sitio.",
            "accept": "Si están de acuerdo, nos confirman por mail o nos devuelven esta propuesta firmada y agendamos el relevamiento con los socios."}


# ======================================================================= Colegio Los Aromos – portal de familias (Jul 2026, rechazada)
@group("PROP-X-19")
def aromos_portal(v):
    items = [It("Relevamiento funcional y especificación (diseño senior)", 40, "h_sr", tag="esp"),
             It("Diseño UX/UI: flujos, prototipo navegable y pantallas", 110, "h_sr", tag="ux"),
             It("Desarrollo del portal: ingreso, perfiles, comunicados y autorizaciones", 1, "h_sr", flex=True, tag="dev"),
             It("Integración con la plataforma educativa", 120, "h_sr", detail="Calificaciones, asistencia y calendario por curso", tag="int"),
             It("Estado de cuenta y pago online de aranceles", 100, "h_sr", detail="Pasarela de pagos y conciliación para Administración", tag="pagos"),
             It("Reinscripción online del ciclo 2027", 60, "h_sr", tag="reins"),
             It("Prueba piloto con familias y ajustes (diseño junior)", 60, "h_jr", tag="piloto"),
             It("Capacitación a Administración y secretarías", 8, "h_sr", tag="cap"),
             It("Soporte del primer mes (diseño junior)", 40, "h_jr", tag="soporte")]
    req = [("PF-01", "Ingreso único", "Usuario por familia con acceso de ambos responsables; recuperación de clave por mail."),
           ("PF-02", "Perfiles", "Familia, docente (solo lectura de autorizaciones), secretaría de nivel y Administración."),
           ("PF-03", "Inicio de la familia", "Resumen por hijo: comunicados sin leer, próximas fechas, saldo y autorizaciones pendientes."),
           ("PF-04", "Calificaciones y asistencia", "Lectura desde la plataforma educativa; el portal no guarda copias."),
           ("PF-05", "Calendario", "Calendario por curso y por nivel, sincronizado con la plataforma educativa."),
           ("PF-06", "Comunicados", "Envío por nivel, curso o familia; confirmación de lectura."),
           ("PF-07", "Autorizaciones", "Salidas educativas y actividades: firma digital de un responsable y planilla para el docente."),
           ("PF-08", "Estado de cuenta", "Cuotas, matrícula y actividades por hijo; descarga de facturas."),
           ("PF-09", "Pago online", "Tarjeta, débito y transferencia por la pasarela que contrate el colegio; comprobante automático."),
           ("PF-10", "Conciliación", "Reporte diario de cobros para Administración, listo para importar en su sistema."),
           ("PF-11", "Reinscripción 2027", "Formulario por hijo, aceptación del reglamento y pago de matrícula."),
           ("PF-12", "Privacidad", "Datos de menores tratados según la Ley 25.326; registro de accesos.")]
    blocks = [
        ("h1", "Resumen"),
        ("p", "El sitio institucional que pusimos en línea en abril resolvió la comunicación hacia afuera del colegio. En la propuesta de enero dejamos "
              "fuera de alcance dos cosas que las familias siguen pidiendo: ver en un solo lugar lo que pasa con sus hijos y pagar los aranceles online. "
              "Esta propuesta es esa segunda etapa: un portal de familias integrado a la plataforma educativa que ya usa el colegio y al cobro de aranceles."),
        ("p", "Plazo: 18 semanas, con una prueba piloto en octubre y la reinscripción del ciclo 2027 ya dentro del portal. Inversión: $ 36.500.000 + IVA."),
        ("h1", "Lo que entendimos"),
        ("p", "Los Aromos tiene unos 1.050 alumnos en Inicial, Primaria y Secundaria, de unas 720 familias. Hoy una familia usa la plataforma educativa para "
              "calificaciones, el mail para comunicados, papel para autorizaciones de salidas y transferencia bancaria para la cuota, con el comprobante "
              "enviado por mail a Administración."),
        ("bul", ["Administración concilia a mano unas 700 transferencias por mes y responde cada semana decenas de consultas de saldo.",
                 "Las autorizaciones en papel se pierden; las salidas educativas se demoran por firmas faltantes.",
                 "La reinscripción de noviembre se hace con formularios impresos y genera filas en secretaría.",
                 "Las familias con más de un hijo reciben comunicados repetidos y no tienen una vista conjunta."]),
        ("small", "Reunión en el colegio con Mónica Duarte (Directora de Admisiones), Patricia Iturralde (Administradora) y Hernán Vázquez "
                  "(responsable de Sistemas), martes 30 de junio de 2026."),
        ("h1", "Objetivos"),
        ("num", ["Que el 70% de las cuotas se paguen por el portal al cierre del primer trimestre de 2027.",
                 "Eliminar la conciliación manual: un reporte diario de cobros listo para el sistema de Administración.",
                 "Autorizaciones 100% digitales desde el inicio del ciclo 2027.",
                 "Reinscripción del ciclo 2027 completa online, sin formularios en papel."]),
        ("h1", "Alcance funcional"),
        ("table", [["ID", "Requerimiento", "Detalle"]] + [list(r) for r in req], [16, 40, 110], {"size": 8.3, "zebra": True}),
        ("h2", "Requerimientos no funcionales"),
        ("bul", ["Portal web adaptable, pensado primero para el celular; no incluye una app nativa.",
                 "Seguridad: SSL, contraseñas cifradas, bloqueo por intentos fallidos y registro de accesos.",
                 "Los datos académicos se leen desde la plataforma educativa a través de la interfaz que ofrece su proveedor; si no la habilita, este punto se revisa.",
                 "Los datos de pago no pasan por el portal: los procesa la pasarela.",
                 "Disponibilidad: hosting con copias de seguridad diarias, a cargo del colegio."]),
        ("h2", "Fuera de alcance"),
        ("bul", ["Contratación de la pasarela de pagos y sus comisiones.",
                 "Cambios en la plataforma educativa o en el sistema contable de Administración.",
                 "Carga histórica de deudas anteriores a 2026.",
                 "Aplicación nativa para iOS o Android."]),
        ("h1", "Cronograma"),
        ("p", "18 semanas desde la aprobación. Con la aprobación antes del 24 de julio, la prueba piloto con 40 familias se hace en la segunda quincena "
              "de octubre y el portal se abre a todas las familias el 16 de noviembre, con la reinscripción 2027."),
        ("gantt", [("Relevamiento y especificación", 1, 3, None), ("Prototipo navegable", 3, 3, None), ("Validación con Dirección", 6, 1, None),
                   ("Desarrollo del portal", 6, 7, None), ("Integración plataforma educativa", 7, 6, None), ("Pagos y conciliación", 9, 5, None),
                   ("Reinscripción 2027", 11, 3, None), ("Piloto con 40 familias", 13, 3, None), ("Capacitación", 15, 1, None),
                   ("Apertura a todas las familias", 17, 1, "x"), ("Soporte", 17, 2, None)], 18),
        ("h1", "Equipo"),
        _team(("Cuenta", "Facundo Romero", "Contacto con Dirección y Administración, cronograma"),
              ("Dirección de arte", "Rocío Benítez", "Experiencia de uso y diseño de pantallas"),
              ("UX/UI", "Emiliano Fernández (asociado)", "Flujos, prototipo y pruebas con familias"),
              ("Desarrollo", "Victoria González (asociada)", "Portal, integraciones y pagos"),
              ("Diseño", "Camila Ortiz", "Pantallas, comunicados y material para familias"),
              ("Redacción", "Santiago Aguirre", "Textos del portal e instructivos")),
    ]
    return {"kind": "doc", "contact": ("Mónica Duarte", "Directora de Admisiones"), "org_line": "Asociación Civil Colegio Bilingüe Los Aromos",
            "org_label": "Institución", "title": "Propuesta: portal de familias (etapa 2)", "sub": "Colegio Bilingüe Los Aromos",
            "short_title": "Portal de familias", "file": "Los Aromos - Portal de familias (etapa 2) propuesta.pdf",
            "closing": [("h1", "Próximos pasos"),
                        ("num", ["<b>Comisión Directiva:</b> nos ofrecemos a presentar la propuesta en su reunión de julio.",
                                 "<b>Plataforma educativa:</b> antes de firmar confirmamos con Sistemas y con el proveedor de la plataforma el acceso a su interfaz de datos.",
                                 "<b>Pasarela de pagos:</b> el Colegio elige el proveedor; los acompañamos en la comparación de comisiones y plazos de acreditación.",
                                 "<b>Aprobación:</b> antes del 24 de julio, para llegar con la reinscripción 2027 dentro del portal."])],
            "items": items, "mode": "bonif", "p0": 0.04, "adj_label": "Bonificación institución educativa", "blocks": blocks,
            "billing_es": "<b>Facturación:</b> 30% de anticipo a la aprobación, 40% al inicio de la prueba piloto y 30% a la apertura a todas las familias.",
            "invest_extra": "Por la condición de exento del Colegio emitimos factura B.",
            "terms_extra": ["<b>Garantía:</b> 90 días de corrección de errores desde la apertura.",
                            "<b>Mantenimiento:</b> desde el segundo mes, abono mensual que cotizamos al cerrar el piloto.",
                            "<b>Datos personales:</b> los datos de familias y alumnos quedan en el hosting del Colegio; Brote Sur no los conserva."],
            "accept": "Para avanzar necesitamos la conformidad de la Comisión Directiva firmada por la representación legal del Colegio."}


# ======================================================================= Frigorífico Pampa Sur – actualización de marca (Mar 2025, rechazada)
@group("PROP-X-05")
def pampa_sur(v):
    items = [It("Diagnóstico y actualización del isologo (dirección de arte)", 40, "h_arte", tag="logo"),
             It("Guía básica de uso, 12 páginas (diseño senior)", 24, "h_sr", tag="guia"),
             It("Papelería y firma de mail (diseño senior)", 16, "h_sr", tag="pap"),
             It("Ploteo de flota: 3 modelos de camión (diseño senior)", 1, "h_sr", flex=True, tag="flota"),
             It("Adaptación de rótulos de caja master (diseño junior)", 20, "h_jr", tag="cajas")]
    blocks = [
        ("h1", "Lo que entendimos"),
        ("p", "Frigorífico Pampa Sur faena y despostada en su planta de Azul y vende cortes vacunos a carnicerías, supermercados regionales y exportación. "
              "El isologo tiene más de 25 años: se dibujó para un sello de goma y hoy aparece en camiones, cajas y papelería con proporciones y colores distintos."),
        ("p", "No buscan una marca nueva sino ordenarla: que se reconozca igual en todos lados, que funcione chico en un rótulo y grande en un camión, "
              "y que el equipo tenga una guía para aplicarla. Con la renovación de la flota en mayo, quieren llegar con los ploteos nuevos."),
        ("small", "Videollamada con Gustavo Etchart (Gerente Comercial) y Lorena Iriarte (Administración), martes 25 de febrero de 2025."),
        ("h1", "Alcance"),
        ("table", [["Entregable", "Detalle"],
                   ["Isologo actualizado", "Redibujo, versiones horizontal y vertical, versión monocroma y para fondo oscuro"],
                   ["Guía de uso", "12 páginas: construcción, colores, tipografías, usos incorrectos"],
                   ["Papelería", "Tarjeta, hoja membretada, remito y firma de mail"],
                   ["Flota", "Ploteo para chasis con caja térmica, semirremolque y utilitario de reparto"],
                   ["Cajas master", "Rótulo de caja para mercado interno y exportación, sobre la información que provee Calidad"]], [40, 126]),
        ("p", "Trabajamos sobre la marca actual: presentamos una ruta de actualización con dos variantes y desarrollamos la elegida. "
              "Los textos legales de los rótulos los provee el área de Calidad del frigorífico."),
        ("h1", "Plazos"),
        ("p", "6 semanas desde la aprobación: con la aprobación a mediados de marzo, los archivos de ploteo quedan listos a fines de abril."),
        ("gantt", [("Diagnóstico", 1, 1, None), ("Actualización del isologo", 1, 2, None), ("Presentación y ajustes", 3, 1, None),
                   ("Guía y papelería", 4, 2, None), ("Ploteo de flota y rótulos", 4, 2, None), ("Entrega de archivos", 6, 1, "x")], 6),
    ]
    return {"kind": "doc", "short": True, "creds": True, "contact": ("Gustavo Etchart", "Gerente Comercial"), "org_line": "Frigorífico Pampa Sur S.A.",
            "title": "Presupuesto: actualización de marca", "sub": "Frigorífico Pampa Sur S.A. · Azul, Buenos Aires", "short_title": "Presupuesto marca",
            "file": "Presupuesto Frigorifico Pampa Sur - actualizacion de marca.pdf", "creds_tags": ["branding"], "items": items, "p0": 0.10,
            "blocks": blocks,
            "terms_extra": ["<b>Propiedad:</b> los archivos finales son del frigorífico una vez cancelado el total."],
            "not_included": "ploteo e instalación en los camiones, impresión de papelería y cajas, registro de marca."}


# ======================================================================= Hotel Alameda – rebranding (2 versions)
def _alameda_items(v):
    return [It("Identidad visual completa (manual de marca)", 1, "identidad", detail="Nombre se mantiene; logotipo, sistema y manual", tag="id"),
            It("Señalética interior y exterior (dirección de arte)", 48 if v == 1 else 32, "h_arte", tag="senal"),
            It("Papelería y kit de habitación (diseño senior)", 32, "h_sr", detail="Tarjetas, llaves, menú de desayuno, amenities", tag="pap"),
            It("Impresión de papelería y kit de habitación (tirada inicial)", 1, unit_price=1560000, detail="Imprenta asociada; envío a Salta incluido", tag="imp"),
            It("Jornada de fotos y video en el hotel", 1, "foto", tag="foto"),
            It("Videos cortos del hotel para sitio y redes", 3 if v == 1 else 2, "reel", tag="reel"),
            It("Sitio del hotel con motor de reservas (diseño senior)", 1, "h_sr", flex=True,
               detail="Diseño, desarrollo e integración del motor de reservas", tag="web")]


@group("PROP-25-04-v1", "PROP-25-04-v2")
def alameda(v):
    secs = 8 if v == 1 else 6
    blocks = [
        ("h1", "Lo que entendimos"),
        ("p", "Hotel Alameda es un hotel boutique de 18 habitaciones en una casona de 1890 sobre calle Caseros, a dos cuadras de la plaza 9 de Julio de Salta. "
              "Abrió en 2009; en 2024 terminó una remodelación de habitaciones y patio, y la marca quedó atrás: el logo es una tipografía ornamental "
              "que no se lee en los portales de reservas y cada pieza se fue haciendo por separado."),
        ("p", "El 70% de las reservas llega por agencias y portales, con comisiones de entre 15% y 18%. Pilar quiere que el sitio propio vuelva a ser un canal de venta, "
              "y llegar a la temporada de invierno con la marca nueva aplicada en todo el hotel."),
        ("bul", ["Una identidad que transmita la casona, el patio y la hospitalidad salteña sin caer en el folclore de postal.",
                 "Señalética nueva: fachada, recepción, circulaciones y numeración de habitaciones.",
                 "Papelería y kit de habitación con la marca nueva.",
                 "Un sitio propio con reservas directas y fotos actuales del hotel remodelado."]),
        ("small", "Reunión en el hotel con Pilar Cornejo (Gerente General) y Esteban Arancibia (propietario), jueves 27 de febrero de 2025."),
        ("h1", "Objetivos"),
        ("num", ["Que las reservas directas pasen de 30% a 45% del total en los doce meses siguientes al lanzamiento.",
                 "Una marca reconocible en los portales, en la fachada y en cada detalle de la habitación.",
                 "Tener la marca aplicada antes de las vacaciones de invierno."]),
        ("h1", "Alcance"),
        ("h2", "Identidad"),
        ("p", "Exploramos tres rutas a partir de la casona y del patio de los naranjos, y desarrollamos la elegida: logotipo, paleta, tipografías, "
              "patrones y fotografía, con un manual de marca para el equipo del hotel y los proveedores."),
        ("h2", "Aplicaciones"),
        ("table", [["Pieza", "Detalle"],
                   ["Señalética", "Fachada (placa y cartel de bandera), recepción, circulaciones y numeración de habitaciones" if v == 1 else
                    "Placa de fachada (se mantiene la estructura del cartel), recepción, circulaciones y numeración de habitaciones"],
                   ["Papelería", "Tarjetas, hoja membretada, sobre, factura y voucher"],
                   ["Kit de habitación", "Tarjeta llave, menú de desayuno, carta de bienvenida, etiquetas de amenities y cartel de no molestar"],
                   ["Tirada inicial", "Papelería y kit de habitación impresos para la apertura de temporada, con envío a Salta"]], [36, 130]),
        ("h2", "Fotos y video"),
        ("p", "Una jornada en el hotel con fotógrafo y equipo de video: habitaciones, patio, desayuno, detalles y la ciudad desde la terraza. "
              + ("Con el material editamos tres videos cortos para el sitio y las redes." if v == 1 else
                 "Con el material editamos dos videos cortos: uno para la home del sitio y otro para redes.")),
        ("h2", "Sitio y reservas"),
        ("p", f"Sitio de {secs} secciones en castellano e inglés, con el motor de reservas que ya usa el hotel integrado en cada página de habitación, "
              "para que la reserva no salga del sitio. El equipo del hotel podrá cambiar tarifas, promociones y fotos sin ayuda."),
        ("table", [["Sección", "Contenido"],
                   ["Inicio", "Video, reservas y experiencias destacadas"],
                   ["Habitaciones", "Cinco categorías con fotos, servicios y reserva directa"],
                   ["La casona", "Historia, patio y remodelación"],
                   ["Desayuno", "La propuesta de cocina regional"],
                   ["Salta", "Qué hacer cerca: recomendaciones del equipo del hotel"],
                   ["Contacto", "Cómo llegar, mapa y consultas"]] + ([["Eventos", "Patio para eventos pequeños"], ["Blog", "Notas de viaje y agenda cultural"]] if v == 1 else []),
         [36, 130]),
        ("h1", "Cómo trabajamos y plazos"),
        ("p", "14 semanas desde la aprobación. Con la aprobación a principios de abril, la marca, el sitio y las piezas impresas quedan listos "
              "en la primera quincena de julio, para las vacaciones de invierno."),
        ("gantt", [("Relevamiento en el hotel", 1, 1, None), ("Tres rutas de identidad", 2, 3, None), ("Elección y desarrollo", 5, 2, None),
                   ("Manual de marca", 7, 2, None), ("Señalética y papelería", 7, 4, None), ("Jornada de fotos y video", 6, 1, None),
                   ("Sitio y reservas", 7, 6, None), ("Impresión y envío a Salta", 11, 2, None), ("Entrega final", 14, 1, "x")], 14),
        ("h1", "Equipo"),
        _team(("Cuenta", "Julieta Sosa", "Contacto con el hotel, cronograma y aprobaciones"),
              ("Dirección creativa", "Tomás Ledesma", "Rutas de identidad y supervisión"),
              ("Dirección de arte", "Rocío Benítez", "Identidad, señalética y jornada de fotos"),
              ("Diseño", "Ignacio Vera", "Manual, papelería y kit de habitación"),
              ("Producción audiovisual", "Nicolás Herrera", "Jornada de video y edición"),
              ("UX/UI", "Emiliano Fernández (asociado)", "Diseño del sitio y del recorrido de reserva")),
    ]
    return {"kind": "doc", "contact": ("Pilar Cornejo", "Gerente General"), "org_line": "Hotel Boutique Alameda S.A.",
            "title": "Propuesta: rebranding integral", "sub": "Hotel Alameda · Salta", "short_title": "Rebranding",
            "vlabel": None if v == 1 else "ajustada",
            "file": "Hotel Alameda_Rebranding_propuesta v1.pdf" if v == 1 else "Hotel Alameda_Rebranding_propuesta v2 ajustada.pdf",
            "creds_tags": ["branding", "campaign"], "items": _alameda_items(v), "p0": 0.12 if v == 1 else 0.11, "blocks": blocks,
            "closing": [("pb",), ("h1", "Próximos pasos"),
                        ("num", [f"<b>Comentarios:</b> antes del {'viernes 14 de marzo' if v == 1 else 'jueves 27 de marzo'}.",
                                 "<b>Aprobación:</b> por mail o con esta propuesta firmada; con eso emitimos la factura del anticipo.",
                                 "<b>Viaje a Salta:</b> dos días de relevamiento en el hotel con Rocío Benítez y Julieta Sosa, la semana siguiente a la aprobación.",
                                 "<b>Presentación de rutas:</b> en la semana 4, en el hotel o por videollamada."])],
            "changes": ("Después de la videollamada del martes 18 de marzo con Pilar Cornejo y Esteban Arancibia ajustamos el alcance:",
                        {"senal": "Se mantiene la estructura del cartel de fachada: solo cambia la placa. Menos horas de dirección de arte.",
                         "reel": "Dos videos en lugar de tres: uno para la home del sitio y otro para redes.",
                         "web": "El sitio pasa de 8 a 6 secciones: Eventos y Blog quedan para más adelante."}),
            "terms_extra": ["<b>Derechos:</b> fotos y videos para uso del hotel en canales propios y portales de reserva, sin límite de tiempo.",
                            "<b>Propiedad:</b> la marca y los archivos finales son del hotel una vez cancelado el total."],
            "not_included": "fabricación e instalación de la señalética, viáticos del equipo a Salta (al costo), motor de reservas (abono del hotel), registro de marca.",
            "accept": "Si están de acuerdo, nos devuelven esta propuesta firmada o nos confirman por mail y coordinamos el viaje a Salta para el relevamiento."}


# ======================================================================= Óptica Mirada – rediseño de marca (Abr 2025, rechazada)
@group("PROP-X-08")
def optica_mirada(v):
    items = [It("Identidad visual completa (manual de marca)", 1, "identidad", tag="id"),
             It("Aplicación en fachadas y señalética de 9 locales (dirección de arte)", 36, "h_arte", tag="fach"),
             It("Relevamiento y planos de fachada de los locales (diseño junior)", 1, "h_jr", flex=True, tag="relev"),
             It("Estuche, paño y bolsa (diseño senior)", 30, "h_sr", tag="estuche"),
             It("Papelería, recetario y tarjeta de control (diseño junior)", 30, "h_jr", tag="pap"),
             It("Piezas de lanzamiento para redes y vidrieras", 12, "pieza", tag="pieza")]
    blocks = [
        ("h1", "Lo que entendimos"),
        ("p", "Óptica Mirada nació en 1986 en el centro de Córdoba y hoy tiene nueve locales: seis en la ciudad (Centro, Nueva Córdoba, Cerro de las Rosas, "
              "General Paz, Alta Córdoba y Argüello) y tres en Villa Carlos Paz, Río Cuarto y Villa María. Hace anteojos recetados, de sol y lentes de contacto, "
              "con laboratorio propio y convenios con obras sociales."),
        ("p", "La marca convive con cadenas nacionales que llegaron a los centros comerciales con locales luminosos y precios agresivos. Mirada compite "
              "con atención y con el laboratorio, pero los locales no se parecen entre sí y el logo cambia de un cartel a otro."),
        ("bul", ["Una marca que se vea actual sin perder los casi 40 años de confianza.",
                 "Los nueve locales reconocibles desde la vereda, con un criterio común de fachada y vidriera.",
                 "Estuche, paño y bolsa nuevos, que el cliente se lleva a su casa.",
                 "Llegar con la marca nueva a la apertura del décimo local, en Nueva Córdoba, en agosto."]),
        ("small", "Reunión en la casa central con Verónica Gallardo (Socia gerente) y Diego Bustos (Comercial), jueves 27 de marzo de 2025."),
        ("h1", "Objetivos"),
        ("num", ["Una identidad completa con manual, lista para que los proveedores la apliquen bien.",
                 "Un sistema de fachada que se adapte a locales a la calle y en galerías.",
                 "Renovar el punto de contacto con el cliente: estuche, paño, bolsa, recetario y tarjeta de control."]),
        ("h1", "Alcance"),
        ("table", [["Entregable", "Detalle"],
                   ["Identidad", "Tres rutas, desarrollo de la elegida, manual de marca"],
                   ["Fachadas", "Sistema para locales a la calle y en galería; aplicación en los 9 locales con planos para el fabricante"],
                   ["Relevamiento", "Fotos y medidas de cada fachada y vidriera (visita a los 9 locales)"],
                   ["Objetos", "Estuche rígido, estuche blando, paño y bolsa"],
                   ["Papelería", "Recetario, tarjeta de control de lentes de contacto, tarjetas y hoja membretada"],
                   ["Lanzamiento", "12 piezas para redes y vidrieras"]], [36, 130]),
        ("h1", "Cómo trabajamos y plazos"),
        ("p", "16 semanas desde la aprobación, para llegar a la apertura de Nueva Córdoba con la marca aplicada."),
        ("gantt", [("Relevamiento de locales", 1, 2, None), ("Tres rutas de identidad", 2, 3, None), ("Elección y desarrollo", 5, 3, None),
                   ("Manual de marca", 8, 2, None), ("Sistema de fachadas", 8, 4, None), ("Estuche, paño y bolsa", 9, 3, None),
                   ("Papelería", 10, 2, None), ("Piezas de lanzamiento", 13, 2, None), ("Entrega final", 16, 1, "x")], 16),
        ("h1", "Equipo"),
        _team(("Cuenta", "Agustina Paz", "Contacto diario, cronograma y aprobaciones"),
              ("Dirección creativa", "Tomás Ledesma", "Rutas de identidad"),
              ("Dirección de arte", "Rocío Benítez", "Identidad, manual y fachadas"),
              ("Diseño", "Ignacio Vera", "Objetos y papelería"),
              ("Diseño", "Camila Ortiz", "Relevamiento, planos y piezas de lanzamiento")),
    ]
    return {"kind": "doc", "contact": ("Verónica Gallardo", "Socia gerente"), "org_line": "Óptica Mirada S.R.L.",
            "title": "Propuesta: rediseño de marca", "sub": "Óptica Mirada · Córdoba", "short_title": "Rediseño de marca",
            "file": "Propuesta Optica Mirada rediseño de marca.pdf", "creds_tags": ["branding"], "items": items, "p0": 0.12, "blocks": blocks,
            "closing": [("pb",), ("h1", "Próximos pasos"),
                        ("num", ["<b>Comentarios:</b> antes del viernes 18 de abril.",
                                 "<b>Aprobación:</b> por mail o con esta propuesta firmada; con eso emitimos la factura del anticipo.",
                                 "<b>Recorrido de locales:</b> dos días en Córdoba con Camila Ortiz; Río Cuarto y Villa María, con fotos y medidas que nos envían los encargados.",
                                 "<b>Presentación de rutas:</b> en la semana 5, en la casa central."])],
            "terms_extra": ["<b>Propiedad:</b> la marca y los archivos finales son de Óptica Mirada una vez cancelado el total."],
            "not_included": "fabricación e instalación de carteles, producción de estuches y bolsas, viáticos a Río Cuarto y Villa María (al costo), registro de marca.",
            "accept": "Si están de acuerdo, nos devuelven esta propuesta firmada o nos confirman por mail y armamos el recorrido por los locales."}


# ======================================================================= Café Alfaro – marca y packaging (2 versions)
def _alfaro_items(v):
    return [It("Marca: isologo, paleta, tipografías y guía de uso (dirección de arte)", 36, "h_arte", tag="marca"),
            It("Packaging por formato (bolsa con válvula y etiqueta)", 3 if v == 1 else 2, "pack",
               detail=("Bolsas de 250 g y 1 kg y lata de regalo" if v == 1 else "Bolsas de 250 g y 1 kg") + "; incluye ilustración de origen", tag="pack"),
            It("Etiquetas por origen y sticker de tueste (diseño senior)", 20 if v == 1 else 24, "h_sr",
               detail="6 orígenes" if v == 1 else "6 orígenes y 2 microlotes", tag="etiq"),
            It("Jornada de fotos de producto y tostadero", 1, "foto", tag="foto"),
            It("Video de presentación de marca (30\", animación y locución)", 1, unit_price=1250000, tag="video"),
            It("Primera tirada de etiquetas y stickers (imprenta asociada)", 1, unit_price=900000, tag="imp")]


ORIGENES = [("Colombia", "Huila", "Lavado", "Chocolate, mandarina"), ("Etiopía", "Yirgacheffe", "Lavado", "Jazmín, limón"),
            ("Brasil", "Cerrado Mineiro", "Natural", "Maní, caramelo"), ("Guatemala", "Huehuetenango", "Lavado", "Cacao, manzana roja"),
            ("Perú", "Cajamarca", "Lavado", "Panela, nuez"), ("Blend Alfaro", "Brasil y Colombia", "—", "Para espresso y con leche")]


@group("PROP-25-10-v1", "PROP-25-10-v2")
def alfaro(v):
    orig = [["Origen", "Región", "Proceso", "Notas"]] + [list(o) for o in ORIGENES]
    if v == 2:
        orig += [["Microlote 1", "A definir por temporada", "—", "Edición limitada"], ["Microlote 2", "A definir por temporada", "—", "Edición limitada"]]
    blocks = [
        ("h1", "Lo que entendimos"),
        ("p", "Café Alfaro tuesta café de especialidad desde 2019 en su local de Gorriti al 5900, en Palermo. Vende por kilo y en bolsas de 250 g en el local "
              "y abastece a unas 35 cafeterías de CABA, que hoy reciben el café en bolsas sin marca con una etiqueta impresa en la oficina."),
        ("p", "La marca se hizo al abrir, con un logo que Joaquín diseñó con un amigo. Ahora que el negocio con cafeterías crece y empiezan a vender en "
              "almacenes gourmet, necesitan una marca y un packaging a la altura del café, que se distinga en góndola y en la barra de una cafetería."),
        ("bul", ["Una marca que hable de tueste y origen, sin los clichés del café.",
                 "Un packaging que sirva para el local, para las cafeterías y para la góndola, con etiquetas por origen fáciles de actualizar.",
                 "Fotos de producto y del tostadero para el local, las redes y la presentación a nuevos clientes."]
                + (["Una lata de regalo para fin de año y para empresas."] if v == 1 else [])),
        ("small", "Reunión en el tostadero con Joaquín Alfaro (Fundador) y Sofía Alfaro (ventas a cafeterías), martes 22 de julio de 2025."),
        ("h1", "Alcance"),
        ("h2", "Marca"),
        ("p", "Dos rutas de diseño y desarrollo de la elegida: isologo, paleta, tipografías y una guía de uso de 10 páginas para el local, "
              "las cafeterías clientes y los proveedores."),
        ("h2", "Packaging"),
        ("p", ("Tres formatos: bolsa de 250 g para el público, bolsa de 1 kg para cafeterías y una lata de regalo. " if v == 1 else
               "Dos formatos: bolsa de 250 g para el público y bolsa de 1 kg para cafeterías. ")
              + "Cada formato lleva una ilustración del paisaje de origen (ilustrador asociado) y una etiqueta intercambiable por origen, "
                "con fecha de tueste, proceso y notas de cata."),
        ("table", orig, [30, 42, 24, 70], {"size": 8.4, "zebra": True}),
        ("h2", "Fotos y video"),
        ("p", "Una jornada en el tostadero: producto, proceso de tueste, barra y equipo. Con la marca nueva hacemos un video animado de 30 segundos "
              "con locución para presentar la marca en redes y a nuevas cafeterías."),
        ("h2", "Impresión"),
        ("p", "Incluimos la primera tirada de etiquetas por origen y stickers de fecha de tueste, para que la marca nueva salga a la calle completa. "
              "Las bolsas con válvula se compran al proveedor habitual de Café Alfaro con nuestros archivos."),
        ("h1", "Cómo trabajamos y plazos"),
        ("p", "10 semanas desde la aprobación. Con la aprobación a mediados de agosto, el café sale con la marca nueva a fines de octubre."),
        ("gantt", [("Relevamiento en el tostadero", 1, 1, None), ("Dos rutas de marca", 2, 2, None), ("Elección y guía de uso", 4, 2, None),
                   ("Packaging e ilustraciones", 4, 4, None), ("Etiquetas por origen", 6, 2, None), ("Jornada de fotos", 6, 1, None),
                   ("Video de presentación", 7, 3, None), ("Impresión de etiquetas", 8, 2, None), ("Entrega final", 10, 1, "x")], 10),
        ("h1", "Equipo"),
        _team(("Cuenta", "Agustina Paz", "Contacto diario, cronograma y aprobaciones"),
              ("Dirección de arte", "Rocío Benítez", "Marca, packaging y jornada de fotos"),
              ("Diseño", "Ignacio Vera", "Etiquetas, guía de uso y artes finales"),
              ("Ilustración", "Tomás Ponce (asociado)", "Ilustraciones de origen"),
              ("Animación", "Victoria Cabrera (asociada)", "Video de presentación"),
              ("Producción", "Nicolás Herrera", "Fotos y locución del video")),
    ]
    return {"kind": "doc", "contact": ("Joaquín Alfaro", "Fundador"), "org_line": "Café Tostadero Alfaro S.A.S.",
            "title": "Propuesta: marca y packaging", "sub": "Café Alfaro · tostadero de especialidad", "short_title": "Marca y packaging",
            "file": "Propuesta Cafe Alfaro marca y packaging v1.pdf" if v == 1 else "Propuesta Café Alfaro - marca y packaging v2 FINAL.pdf",
            "creds_tags": ["branding", "packaging"], "items": _alfaro_items(v), "p0": None, "blocks": blocks,
            "closing": [("pb",), ("h1", "Próximos pasos"),
                        ("num", ["<b>Aprobación:</b> por mail; les mandamos la factura del anticipo con el link de pago.",
                                 "<b>Relevamiento:</b> una mañana en el tostadero para ver bolsas, proveedores y las etiquetas que usan hoy.",
                                 "<b>Rutas de marca:</b> las presentamos en el tostadero en la semana 3.",
                                 "<b>Salida a la calle:</b> marca nueva en el local y en las cafeterías a fines de octubre."])],
            "changes": ("Después de la charla con Joaquín del jueves 7 de agosto cerramos el alcance:",
                        {"pack": "La lata de regalo queda para fin de año: de 3 a 2 formatos.",
                         "etiq": "Sumamos dos etiquetas para los microlotes de temporada."}),
            "terms_extra": ["<b>Link de pago:</b> con cada factura enviamos también un link de pago, por si les resulta más cómodo.",
                            "<b>Derechos:</b> fotos y video para uso de Café Alfaro en todos sus canales, sin límite de tiempo."],
            "not_included": "bolsas con válvula y latas (proveedor de Café Alfaro), registro de marca, pauta.",
            "accept": "Si están de acuerdo, nos confirman por mail y les mandamos la factura del anticipo con el link de pago."}


# ======================================================================= Fundación Puentes Verdes – rediseño de marca (Dic 2025, rechazada)
@group("PROP-X-11")
def puentes_verdes(v):
    items = [It("Identidad visual completa (manual de marca)", 1, "identidad", tag="id"),
             It("Plantillas para redes y campañas de donación", 12, "pieza", tag="pieza"),
             It("Aplicación en informe anual y presentaciones (diseño senior)", 30, "h_sr", tag="inf"),
             It("Carteles para huertas y viveros comunitarios (diseño senior)", 16, "h_sr", tag="cart")]
    blocks = [
        ("h1", "Lo que entendimos"),
        ("p", "En 2026 la Fundación cumple 15 años. Empezó con una huerta comunitaria en Barracas y hoy sostiene 23 huertas y 4 viveros en CABA y el conurbano, "
              "programas de educación ambiental en 60 escuelas y una red de unos 900 voluntarios."),
        ("p", "Desde marzo de 2024 trabajamos juntos en las redes y en las campañas de donación, y vimos de cerca lo que nos contaron en la reunión: "
              "el logo actual (una hoja con un puente dibujado a mano) no funciona en tamaños chicos ni en un fondo de foto, cada programa armó su propia "
              "versión y los donantes corporativos piden materiales más prolijos para sus informes de sustentabilidad."),
        ("bul", ["Una marca que muestre lo que la Fundación es hoy: territorio, comunidad y datos.",
                 "Un sistema que puedan usar los coordinadores de cada programa sin pedir ayuda.",
                 "Aplicarla en el informe anual de los 15 años y en la presentación a empresas.",
                 "Carteles para las huertas y viveros que identifiquen a la Fundación en el barrio."]),
        ("small", "Reunión en la Fundación con Inés Saravia (Coordinadora de Comunicación) y Carmen Lozano (Directora ejecutiva), martes 9 de diciembre de 2025."),
        ("h1", "Alcance"),
        ("table", [["Entregable", "Detalle"],
                   ["Identidad", "Tres rutas, desarrollo de la elegida y manual de marca; versión para cada programa"],
                   ["Redes y donaciones", "12 plantillas editables en la app de diseño que ya usan: posteos, historias y piezas de campaña"],
                   ["Informe anual", "Aplicación en la grilla del informe de los 15 años y en la presentación para empresas"],
                   ["Huertas y viveros", "Cartel de identificación, cartel de normas y señal de cultivo, para imprimir en chapa o lona"]], [36, 130]),
        ("p", "El abono mensual de redes sigue como hasta ahora; cuando la marca nueva esté aprobada, la aplicamos en el calendario de contenidos sin costo adicional."),
        ("h1", "Cómo trabajamos y plazos"),
        ("p", "12 semanas desde la aprobación, para presentar la marca nueva en el aniversario, en abril de 2026."),
        ("gantt", [("Talleres con el equipo", 1, 2, None), ("Tres rutas de identidad", 3, 3, None), ("Presentación al Consejo", 6, 1, None),
                   ("Desarrollo y manual", 7, 3, None), ("Plantillas y carteles", 8, 3, None), ("Informe y presentación", 9, 3, None),
                   ("Lanzamiento en el aniversario", 12, 1, "x")], 12),
        ("h1", "Equipo"),
        _team(("Cuenta", "Facundo Romero", "Contacto con Comunicación y la Dirección"),
              ("Dirección creativa", "Tomás Ledesma", "Rutas de identidad"),
              ("Dirección de arte", "Rocío Benítez", "Desarrollo de la marca y manual"),
              ("Diseño", "Camila Ortiz", "Plantillas, carteles e informe"),
              ("Redacción", "Santiago Aguirre", "Talleres y tono de voz")),
    ]
    return {"kind": "doc", "contact": ("Inés Saravia", "Coordinadora de Comunicación"), "org_line": "Fundación Puentes Verdes",
            "org_label": "Organización", "title": "Propuesta: rediseño de marca", "sub": "Fundación Puentes Verdes · 15 años",
            "short_title": "Rediseño de marca", "file": "Puentes Verdes - propuesta rediseño de marca 15 años.pdf",
            "items": items, "mode": "bonif", "adj_label": "Bonificación para organizaciones sin fines de lucro", "blocks": blocks,
            "invest_extra": "Por la condición de exenta de la Fundación emitimos factura B.",
            "terms_extra": ["<b>Propiedad:</b> la marca y los archivos finales son de la Fundación una vez cancelado el total."],
            "not_included": "impresión de carteles e informe, registro de marca, pauta.",
            "accept": "Si el Consejo de Administración aprueba la propuesta, nos la devuelven firmada y agendamos los talleres para la primera semana de enero."}


# ======================================================================= Andina Farma – packaging dermocosmética (2 versions)
DERMO = [("Dermandi Gel de limpieza facial", "Limpieza", "Pomo 200 ml", 1), ("Dermandi Agua micelar", "Limpieza", "Frasco 400 ml", 2),
         ("Dermandi Sérum ácido hialurónico", "Hidratación", "Gotero 30 ml", 1), ("Dermandi Crema hidratante FPS 30", "Hidratación", "Airless 50 g", 1),
         ("Dermandi Crema de noche reparadora", "Reparación", "Pote 50 g", 1), ("Dermandi Contorno de ojos", "Hidratación", "Pomo 15 ml", 2),
         ("Dermandi Solar FPS 50 toque seco", "Protección solar", "Pomo 60 ml", 1), ("Dermandi Solar FPS 50 con color", "Protección solar", "Pomo 50 ml", 1),
         ("Dermandi Emulsión corporal reparadora", "Reparación", "Frasco con válvula 400 ml", 1), ("Dermandi Crema de manos", "Reparación", "Pomo 75 ml", 1),
         ("Dermandi Bálsamo labial FPS 15", "Protección solar", "Stick 4 g", 1)]


def _dermo_items(v):
    return [It("Packaging por producto: estuche y envase primario", 11 if v == 1 else 9, "pack",
               detail="Incluye adaptación de los textos aprobados por Asuntos Regulatorios", tag="pack"),
            It("Sistema gráfico de la línea (dirección de arte)", 36, "h_arte", detail="Arquitectura de marca, color por necesidad y textura", tag="sistema"),
            It("Jornada de fotos y video de texturas", 1, "foto", tag="foto"),
            It("Landing de la línea y fichas para farmacias online", 1, "landing", detail="Incluye renders 3D de cada producto", tag="landing"),
            It("Maquetas impresas para el panel de farmacéuticos (30 juegos)", 1, unit_price=2950000, detail="Imprenta asociada", tag="maq"),
            It("Supervisión de pruebas de color en imprenta (dirección de arte)", 10, "h_arte", tag="color")]


@group("PROP-26-13-v1", "PROP-26-13-v2")
def dermo(v):
    rows = [["Producto", "Necesidad", "Envase"]] + [[n, c, e] for n, c, e, st in DERMO if v == 1 or st == 1]
    n = len(rows) - 1
    blocks = [
        ("h1", "Lo que entendimos"),
        ("p", "Andina Farma lanza en marzo de 2027 su primera línea dermocosmética, Dermandi, para venta en farmacias y farmacias online. "
              "Es una categoría nueva para el laboratorio: compite en la góndola de dermocosmética con marcas que el consumidor ya conoce, y se apoya "
              "en la recomendación del farmacéutico."),
        ("p", "En 2025 rediseñamos juntos el packaging de la línea de venta libre, con un sistema de color por necesidad y una grilla que reserva los "
              "textos obligatorios en el mismo lugar. Para Dermandi queremos usar la misma lógica de sistema, con un código visual propio de la categoría: "
              "menos farmacia y más cuidado de la piel."),
        ("bul", ["Que la línea se lea como familia y que cada producto se encuentre por necesidad: limpieza, hidratación, reparación y protección solar.",
                 "Que el estuche explique en pocas palabras para qué tipo de piel es cada producto.",
                 "Que la información de rotulado cumpla la normativa de ANMAT para productos cosméticos y se actualice sin rehacer el diseño.",
                 "Llegar a la convención de visitadores médicos de diciembre con maquetas y material para la fuerza de venta."]),
        ("small", "Reunión en la planta de Munro con Silvina Roldán (Jefa de Producto), Gabriel Ocampo (Gerente de Marketing) y el área de Asuntos Regulatorios, "
                  "jueves 23 de julio de 2026."),
        ("h1", "Alcance"),
        ("p", f"La propuesta cubre {n} productos de la línea" + (", que salen juntos en el lanzamiento." if v == 1 else
                                                                  ". Agua micelar y Contorno de ojos pasan a una segunda etapa, en 2027.")),
        ("table", rows, [70, 40, 56], {"size": 8.4, "zebra": True}),
        ("p", "Por cada producto entregamos el estuche y el envase primario (pomo, frasco, airless, gotero o stick) con los textos que nos pasa "
              "Asuntos Regulatorios ya aprobados, listos para imprenta según el troquel de cada proveedor."),
        ("h2", "Fotos, landing y maquetas"),
        ("bul", ["Una jornada de fotos y video de texturas (cremas, geles y sérum) para el lanzamiento, la landing y el material de la fuerza de venta.",
                 "La landing de Dermandi dentro del sitio de Andina, con una ficha por producto y renders 3D para las farmacias online.",
                 "30 juegos de maquetas impresas para el panel con farmacéuticos y la convención de visitadores."]),
        ("h1", "Cómo trabajamos"),
        ("num", ["<b>Relevamiento:</b> recorrida por farmacias, revisión de troqueles y de los envases primarios elegidos por Compras.",
                 "<b>Exploración:</b> tres rutas aplicadas a tres productos testigo (Gel de limpieza, Crema hidratante FPS 30 y Solar FPS 50 toque seco).",
                 "<b>Panel con farmacéuticos:</b> mostramos las maquetas de la ruta elegida a ocho farmacéuticos antes de cerrar el sistema.",
                 "<b>Desarrollo:</b> extensión a toda la línea, con la grilla de rotulado y el color por necesidad.",
                 "<b>Artes finales y pruebas de color:</b> archivos para imprenta y acompañamiento de las primeras pruebas."]),
        ("h1", "Cronograma"),
        ("p", "14 semanas desde la aprobación. " + ("Con la aprobación a mediados de agosto, las artes finales quedan entregadas en la segunda quincena de noviembre."
                                                   if v == 1 else "Con la aprobación antes del 24 de agosto, las artes finales de los 9 productos quedan entregadas a fines de noviembre.")),
        ("gantt", [("Relevamiento", 1, 2, None), ("Exploración: 3 rutas", 2, 3, None), ("Elección de ruta", 5, 1, None),
                   ("Maquetas y panel de farmacéuticos", 6, 2, None), ("Desarrollo de la línea", 7, 4, None), ("Revisión regulatoria", 9, 3, None),
                   ("Fotos y video de texturas", 9, 1, None), ("Landing y renders", 10, 3, None), ("Artes finales y pruebas de color", 11, 3, None),
                   ("Entrega final", 14, 1, "x")], 14),
        ("h1", "Equipo"),
        _team(("Cuenta", "Julieta Sosa", "Contacto con Producto y Regulatorios, cronograma"),
              ("Dirección creativa", "Tomás Ledesma", "Rutas de diseño y supervisión"),
              ("Dirección de arte", "Rocío Benítez", "Sistema gráfico, maquetas y pruebas de color"),
              ("Diseño senior", "Ignacio Vera", "Desarrollo de estuches y envases"),
              ("Diseño", "Camila Ortiz", "Artes finales y textos"),
              ("Producción audiovisual", "Nicolás Herrera", "Fotos y video de texturas"),
              ("UX/UI", "Emiliano Fernández (asociado)", "Landing y fichas de producto")),
    ]
    return {"kind": "doc", "contact": ("Silvina Roldán", "Jefa de Producto"), "org_line": "Laboratorios Andina Farma S.A.",
            "title": "Propuesta: packaging línea dermocosmética", "sub": "Dermandi · Andina Farma", "short_title": "Packaging Dermandi",
            "file": "Andina Farma_Packaging Dermo_propuesta v1.pdf" if v == 1 else "Andina Farma_Packaging Dermo_v2.pdf",
            "items": _dermo_items(v), "p0": None, "blocks": blocks,
            "closing": [("h1", "Próximos pasos"),
                        ("num", ["<b>Aprobación:</b> orden de compra o propuesta firmada" + (" antes del 24 de agosto." if v == 2 else "."),
                                 "<b>Kick-off en Munro:</b> con Producto, Asuntos Regulatorios y Compras, para revisar troqueles, proveedores de envases y textos aprobados.",
                                 "<b>Recorrida por farmacias:</b> dos días en CABA y zona norte con Rocío Benítez.",
                                 "<b>Panel con farmacéuticos:</b> en la semana 6, en la planta."])], "changes_after_first": False,
            "changes": ("Con la definición de Marketing y Compras del 7 de agosto ajustamos el alcance del lanzamiento:",
                        {"pack": "Agua micelar y Contorno de ojos pasan a una segunda etapa, en 2027: de 11 a 9 productos."}),
            "terms_extra": ["<b>Propiedad:</b> los diseños y artes finales son de Andina Farma una vez cancelado el total.",
                            "<b>Textos regulatorios:</b> los provee y aprueba Andina Farma; Brote Sur no es responsable de su contenido."],
            "not_included": "impresión de estuches y envases, troqueles, pruebas de imprenta del proveedor de Andina, registro de marca, pauta.",
            "accept": "Si están de acuerdo, nos envían la orden de compra o esta propuesta firmada y coordinamos la recorrida por farmacias."}


# ======================================================================= Mar Abierto Estudio – kit de marca para app (2 versions, EUR)
def _kit_items(v):
    r = 45
    return [_eur("Sistema visual de la app: color, tipografía y componentes base", 60, r, "sistema"),
            _eur("Set de iconos de interfaz (2 tamaños, 2 grosores)", 64 if v == 1 else 48, r, "iconos",
                 detail="48 iconos" if v == 1 else "36 iconos"),
            _eur("Icono de la app y pantalla de inicio animada", 20, r, "app"),
            _eur("Ilustraciones para incorporación y estados vacíos (6)", 30, r, "ilus"),
            _eur("Guía de marca de la app, en castellano e inglés", 24, r, "guia")]


@group("PROP-26-11-v1", "PROP-26-11-v2")
def kit_app(v):
    n_ic = 48 if v == 1 else 36
    blocks = [
        ("h1", "Lo que entendimos"),
        ("p", "Mar Abierto Estudio lanza en otoño Obra Abierta, una aplicación para que sus clientes sigan la reforma o la obra de su vivienda: "
              "avance semanal con fotos, decisiones pendientes, documentos y presupuesto. La desarrolla un equipo externo en València, que ya tiene "
              "los flujos definidos y necesita el sistema visual para empezar a maquetar en septiembre."),
        ("p", "Las ilustraciones que hicimos en 2025 para la web del estudio son el punto de partida: la app tiene que sentirse parte de la misma familia, "
              "pero funcionar en pantallas pequeñas y con mucha información."),
        ("bul", ["Un sistema visual que el equipo de desarrollo pueda aplicar sin nosotros: color, tipografía, espaciado y componentes base.",
                 f"Un set de {n_ic} iconos de interfaz, coherente con las ilustraciones de la web.",
                 "El icono de la app y una pantalla de inicio animada.",
                 "Ilustraciones para la incorporación de usuarios y para los estados vacíos.",
                 "Una guía en castellano y en inglés, porque parte del equipo de desarrollo y algunos clientes no hablan castellano."]),
        ("small", "Videollamada con Pau Benlloch (Socio), Marta Climent (Arquitecta) y Jordi Sanchis (jefe del equipo de desarrollo), "
                  "miércoles 3 de junio de 2026."),
        ("h1", "Alcance"),
        ("table", [["Entregable", "Detalle", "Formato"],
                   ["Sistema visual", "Paleta con modo claro y oscuro, escala tipográfica, espaciado, 14 componentes base", "Biblioteca en la herramienta de diseño del equipo"],
                   ["Iconos", f"{n_ic} iconos de interfaz en 24 y 32 px, línea de 1,5 y 2 px", "SVG y biblioteca"],
                   ["Icono de la app", "Icono para iOS y Android con sus variantes", "PNG y SVG"],
                   ["Pantalla de inicio", "Animación de 2 segundos", "Archivo de animación para la app"],
                   ["Ilustraciones", "3 de incorporación y 3 de estados vacíos", "SVG"],
                   ["Guía de marca", "24 páginas, castellano e inglés", "PDF"]], [30, 82, 54], {"size": 8.6}),
        ("h1", "Cómo trabajamos y plazos"),
        ("p", "9 semanas desde la aprobación. Hemos tenido en cuenta que el estudio cierra del 10 al 21 de agosto: en esas dos semanas avanzamos con la "
              "producción de iconos e ilustraciones, sin revisiones pendientes por su parte. Las revisiones se hacen por videollamada, en horario de mañana en Buenos Aires."),
        ("gantt", [("Revisión de flujos y pantallas", 1, 1, None), ("Sistema visual: propuesta", 2, 2, None), ("Validación con desarrollo", 4, 1, None),
                   ("Iconos de interfaz", 4, 3, None), ("Icono de la app e inicio animado", 5, 2, None), ("Ilustraciones", 6, 2, None),
                   ("Guía de marca y traducción", 7, 2, None), ("Entrega de archivos", 9, 1, "x")], 9),
        ("h1", "Equipo"),
        _team(("Cuenta", "Julieta Sosa", "Contacto con el estudio y cronograma"),
              ("Dirección de arte", "Rocío Benítez", "Sistema visual y supervisión"),
              ("Diseño", "Ignacio Vera", "Iconos y componentes"),
              ("Ilustración", "Tomás Ponce (asociado)", "Ilustraciones, en la línea de las de la web"),
              ("Animación", "Victoria Cabrera (asociada)", "Pantalla de inicio animada"),
              ("Traducción", "Pablo Ledesma (asociado)", "Versión en inglés de la guía")),
    ]
    return {"kind": "doc", "contact": ("Pau Benlloch", "Socio"), "org_line": "Mar Abierto Estudio S.L.",
            "title": "Propuesta: kit de marca para la app Obra Abierta", "sub": "Mar Abierto Estudio · València", "short_title": "Kit de marca app",
            "vlabel": None if v == 1 else "revisada",
            "file": "Mar Abierto_Kit de marca app_propuesta v1.pdf" if v == 1 else "Mar Abierto_Kit de marca app_v2 (revisada).pdf",
            "items": _kit_items(v), "p0": None, "blocks": blocks,
            "changes": ("Tras la revisión del 22 de junio con Pau Benlloch y Jordi Sanchis ajustamos el alcance:",
                        {"iconos": "Los 12 iconos del módulo de presupuestos ya los tiene el equipo de desarrollo: de 48 a 36 iconos."}),
            "invest_extra": "Tarifa: 45 € por hora de diseño (tarifa 2026 para clientes en euros).",
            "terms_extra": ["<b>Revisiones:</b> dos rondas por entregable; el trabajo adicional se presupuesta antes a 45 €/hora.",
                            "<b>Propiedad:</b> todos los derechos sobre los archivos finales pasan a Mar Abierto Estudio una vez pagada la factura."],
            "not_included": "desarrollo y maquetación de la app, fuentes tipográficas de pago (si se eligen, las licencia el estudio), traducción a otros idiomas.",
            "accept": "Si están de acuerdo, nos devuelven esta propuesta firmada o nos lo confirman por correo electrónico y empezamos la semana siguiente."}


# ======================================================================= Mar Abierto Estudio – ilustraciones para web (Sep 2025, EUR)
@group("PROP-25-13-v1")
def mar_abierto_ilus(v):
    r = 42
    items = [_eur("Definición de estilo: 3 pruebas sobre un proyecto testigo", 16, r, "estilo"),
             _eur("Ilustraciones de obras para el portafolio (10)", 70, r, "obras", detail="Axonometrías a color, unas 7 horas cada una"),
             _eur("Ilustraciones de cabecera para secciones (5)", 20, r, "cabeceras"),
             _eur("Iconos de servicios (8)", 12, r, "iconos"),
             _eur("Animación ligera de 4 ilustraciones para la web", 16, r, "anim"),
             _eur("Exportación y adaptación a la maqueta de la web", 8, r, "export")]
    obras = [["Obra", "Tipo", "Barrio / municipio"],
             ["Casa Patraix", "Rehabilitación de vivienda unifamiliar", "Patraix, València"],
             ["Edificio Cádis 41", "Rehabilitación de fachada y cubierta", "Russafa, València"],
             ["Alquería del Palmar", "Rehabilitación de alquería", "El Palmar"],
             ["Pisos Benimaclet", "Reforma de 6 viviendas", "Benimaclet, València"],
             ["Taller Cabanyal", "Cambio de uso: taller a vivienda", "El Cabanyal, València"],
             ["Escuela infantil Godella", "Obra nueva", "Godella"],
             ["Casa Montroy", "Vivienda unifamiliar de obra nueva", "Montroy"],
             ["Local Mercat Central", "Reforma de local comercial", "Ciutat Vella, València"],
             ["Ático Ruzafa", "Reforma interior", "Russafa, València"],
             ["Bajo Mestalla", "Reforma de bajo comercial a vivienda", "Mestalla, València"]]
    blocks = [
        ("h1", "Lo que hemos entendido"),
        ("p", "Mar Abierto Estudio es un estudio de arquitectura de València especializado en rehabilitación y reforma de vivienda, con algunas obras nuevas "
              "de pequeña escala. Está rehaciendo su web y no quiere mostrar sus proyectos solo con fotografías: busca una serie de ilustraciones propias "
              "que explique cada obra (qué había, qué se hizo, cómo se vive ahora) y que dé personalidad a la web frente a otros estudios."),
        ("p", "La web la maqueta un diseñador de interfaces del equipo del estudio; nosotros entregamos las ilustraciones listas para usar, con "
              "versiones adaptadas a cada formato y una animación ligera en las cuatro principales."),
        ("bul", ["Una serie coherente de 10 ilustraciones de obras, en axonometría y a color.",
                 "Cinco cabeceras para las secciones de la web y ocho iconos de servicios.",
                 "Un estilo que el estudio pueda seguir usando en presentaciones a clientes y en redes."]),
        ("small", "Videollamada con Pau Benlloch (Socio) y Marta Climent (Arquitecta, responsable de la web), martes 2 de septiembre de 2025."),
        ("h1", "Alcance"),
        ("h2", "Obras a ilustrar"),
        ("table", obras, [44, 70, 52], {"size": 8.4, "zebra": True}),
        ("p", "El estudio nos facilita planos, fotografías y una breve memoria de cada obra. Si alguna de las diez cambia antes de empezar su ilustración, la sustituimos sin coste."),
        ("h2", "Entregables"),
        ("table", [["Entregable", "Formato"],
                   ["10 ilustraciones de obras", "SVG y PNG en 3 tamaños; versión horizontal para cabecera de proyecto"],
                   ["5 cabeceras de sección", "SVG y PNG, versión para escritorio y para móvil"],
                   ["8 iconos de servicios", "SVG"],
                   ["4 animaciones ligeras", "Archivo de animación para web y vídeo MP4 para redes"],
                   ["Guía breve de estilo", "PDF de 6 páginas: paleta, grosores, encuadres"]], [56, 110]),
        ("h1", "Cómo trabajamos y plazos"),
        ("p", "Siete semanas desde la aprobación. Primero definimos el estilo con tres pruebas sobre una obra testigo (Casa Patraix); con el estilo aprobado, "
              "entregamos las ilustraciones en tres tandas para que el estudio pueda ir maquetando."),
        ("gantt", [("Estudio de materiales", 1, 1, None), ("Tres pruebas de estilo", 1, 2, None), ("Tanda 1: 4 obras", 3, 2, None),
                   ("Tanda 2: 6 obras", 4, 2, None), ("Cabeceras e iconos", 5, 2, None), ("Animaciones", 6, 1, None),
                   ("Exportación y entrega", 7, 1, "x")], 7),
        ("h1", "Equipo"),
        _team(("Cuenta", "Julieta Sosa", "Contacto con el estudio y cronograma"),
              ("Dirección de arte", "Rocío Benítez", "Estilo y supervisión de la serie"),
              ("Ilustración", "Tomás Ponce (asociado)", "Ilustraciones de obras y cabeceras"),
              ("UX/UI", "Emiliano Fernández (asociado)", "Adaptación a la maqueta de la web"),
              ("Desarrollo", "Victoria González (asociada)", "Animación ligera y exportación para web")),
    ]
    return {"kind": "doc", "contact": ("Pau Benlloch", "Socio"), "org_line": "Mar Abierto Estudio S.L.",
            "title": "Propuesta: ilustraciones para la web", "sub": "Mar Abierto Estudio · València", "short_title": "Ilustraciones web",
            "file": "Mar Abierto Estudio_Ilustraciones web_propuesta.pdf", "creds_tags": ["editorial", "branding"], "items": items, "p0": None,
            "blocks": blocks,
            "invest_extra": "Tarifa: 42 € por hora de diseño (tarifa 2025 para clientes en euros).",
            "terms_extra": ["<b>Revisiones:</b> dos rondas por ilustración; el trabajo adicional se presupuesta antes a 42 €/hora.",
                            "<b>Propiedad:</b> todos los derechos sobre las ilustraciones pasan a Mar Abierto Estudio una vez pagada la factura; "
                            "Brote Sur podrá mostrarlas en su portafolio."],
            "not_included": "maquetación de la web, fotografía de obras, impresión.",
            "accept": "Si están de acuerdo, nos devuelven esta propuesta firmada o nos lo confirman por correo electrónico y empezamos con las pruebas de estilo."}


# ======================================================================= Distribuidora Norte Grande – POP Q4 2025 (aceptada; promised 15/10)
@group("PROP-25-11-v1")
def norte_grande_pop(v):
    items = [It("Concepto creativo de la campaña de trade", 1, "concepto", detail="Idea, key visual y guía de aplicación", tag="concepto"),
             It("Diseño de piezas POP (originales)", 18, "pieza", detail="Ver tabla de piezas", tag="pieza"),
             It("Adaptaciones por formato y canal (diseño junior)", 60, "h_jr", tag="adapt"),
             It("Artes finales y preimpresión (diseño senior)", 30, "h_sr", tag="af"),
             It("Fotografía de producto (jornada)", 1, "foto", detail="40 productos Cosecha del Norte y canasta navideña", tag="foto"),
             It("Videos cortos para pantallas de salón y vendedores", 3, "reel", tag="reel"),
             It("Kit de vendedores: catálogo digital y argumentario (diseño senior)", 24, "h_sr", tag="kit"),
             It("Impresión y envío de 40 kits POP a Tucumán (imprenta asociada)", 1, unit_price=1100000,
                detail="Imprenta Gráfica Belgrano S.A.; flete al depósito incluido", tag="imp")]
    piezas = [["Pieza", "Uso", "Originales"],
              ["Afiche 50 × 70", "Mayoristas y autoservicios", "2"],
              ["Exhibidor de mostrador", "Canasta navideña y sidras", "2"],
              ["Cenefa de góndola", "Almacén y bebidas", "3"],
              ["Stopper", "Ofertas de la semana", "3"],
              ["Hablador de precio", "Cosecha del Norte", "2"],
              ["Punta de góndola", "Fiestas y verano", "2"],
              ["Vinilo de vidriera", "Almacenes de barrio", "2"],
              ["Pieza digital para mensajería", "Vendedores a clientes", "2"]]
    blocks = [
        ("h1", "Lo que entendimos"),
        ("p", "Distribuidora Norte Grande abastece a unos 2.400 comercios de Tucumán, Salta, Jujuy y Santiago del Estero: almacenes, autoservicios y "
              "mayoristas. Además de las marcas que distribuye, vende su propia línea de almacén, Cosecha del Norte (yerba, arroz, legumbres, aceite y conservas), "
              "y arma cada año la canasta navideña para comercios."),
        ("p", "El cuarto trimestre es el más importante del año: entre octubre y diciembre se vende el 40% de la canasta navideña y empieza la temporada "
              "de bebidas. Hasta ahora el material de punto de venta lo hacía cada proveedor por su cuenta, y Cosecha del Norte no tenía presencia propia en góndola."),
        ("bul", ["Una campaña de trade para el cuarto trimestre que ordene el punto de venta: canasta navideña, Cosecha del Norte y bebidas de verano.",
                 "Material POP para los 40 puntos de venta clave (autoservicios y mayoristas) y artes finales para que Norte Grande imprima el resto de la red.",
                 "Fotos de producto propias, videos cortos para las pantallas de los salones mayoristas y un kit para los 35 vendedores.",
                 "Que el material impreso esté en el depósito de Tucumán antes de la reposición de Fiestas, que arranca el 20 de octubre."]),
        ("small", "Reunión en Tucumán con Sergio Albarracín (Gerente de Trade Marketing) y Mariela Juárez (Jefa de Ventas), jueves 24 de julio de 2025."),
        ("h1", "Objetivos"),
        ("num", ["Que Cosecha del Norte tenga presencia propia en góndola en los 40 puntos de venta clave.",
                 "Subir 15% las ventas de la canasta navideña frente al cuarto trimestre de 2024.",
                 "Darle a los vendedores un catálogo y piezas para mandar a sus clientes por mensajería."]),
        ("h1", "Propuesta"),
        ("h2", "Piezas"),
        ("table", piezas, [50, 76, 40], {"size": 8.6, "zebra": True}),
        ("p", "Las 18 piezas originales se adaptan a los formatos de cada cadena y a las medidas de góndola que nos pase el equipo de ventas. "
              "Para los 40 puntos de venta clave imprimimos y enviamos un kit completo por local; para el resto de la red (unos 650 comercios) entregamos "
              "los artes finales para que Norte Grande imprima en Tucumán con su proveedor."),
        ("h2", "Fotos y videos"),
        ("p", "Una jornada de fotografía de producto en Buenos Aires con los 40 productos de Cosecha del Norte y la canasta navideña, y tres videos "
              "cortos para las pantallas de los salones mayoristas, que también usan los vendedores."),
        ("h1", "Cronograma y fecha de entrega"),
        ("p", "Siete semanas desde la aprobación. Con la aprobación el lunes 1 de septiembre de 2025, el material impreso queda entregado en el depósito "
              "de Norte Grande (Av. Gral. Roca 2850, San Miguel de Tucumán) a más tardar el miércoles 15 de octubre de 2025."),
        ("gantt", [("Concepto y key visual", 1, 2, None), ("Fotografía de producto", 2, 1, None), ("Diseño de piezas", 3, 2, None),
                   ("Adaptaciones y artes finales", 4, 2, None), ("Videos y kit de vendedores", 3, 3, None), ("Impresión", 5, 2, None),
                   ("Envío a Tucumán", 6, 1, None), ("Entrega en depósito: 15/10", 7, 1, "x")], 7),
        ("small", "Semana 1 = semana del 1/9/2025. Aprobación de artes finales hasta el viernes 26/9 para cumplir con la fecha de entrega."),
        ("h1", "Equipo"),
        _team(("Cuenta", "Julieta Sosa", "Contacto con Trade Marketing, cronograma y entrega"),
              ("Dirección creativa", "Tomás Ledesma", "Concepto y supervisión"),
              ("Dirección de arte", "Rocío Benítez", "Key visual y piezas"),
              ("Diseño", "Ignacio Vera", "Artes finales y preimpresión"),
              ("Diseño", "Camila Ortiz", "Adaptaciones y kit de vendedores"),
              ("Fotografía", "Gastón Medina (asociado)", "Fotografía de producto"),
              ("Animación", "Victoria Cabrera (asociada)", "Videos para pantallas")),
    ]
    return {"kind": "doc", "contact": ("Sergio Albarracín", "Gerente de Trade Marketing"), "org_line": "Distribuidora Norte Grande S.A.",
            "title": "Propuesta: trade marketing Q4 2025", "sub": "Material POP · Distribuidora Norte Grande", "short_title": "POP Q4 2025",
            "file": "Norte Grande_POP Q4 2025_propuesta.pdf", "creds_tags": ["campaign"], "items": items, "p0": None, "blocks": blocks,
            "closing": [("h1", "Próximos pasos"),
                        ("num", ["<b>Aprobación:</b> orden de compra o propuesta firmada antes del lunes 1 de septiembre.",
                                 "<b>Kick-off:</b> videollamada el martes 2 de septiembre con Trade Marketing y Ventas: listado de los 40 puntos de venta, medidas de góndola y productos para la foto.",
                                 "<b>Muestras:</b> Norte Grande envía a Buenos Aires los productos para la jornada de fotografía antes del 8 de septiembre.",
                                 "<b>Artes finales:</b> aprobación hasta el viernes 26 de septiembre.",
                                 "<b>Entrega:</b> material impreso en el depósito de Tucumán el miércoles 15 de octubre de 2025."])],
            "terms_extra": ["<b>Fecha de entrega:</b> material impreso entregado en el depósito de Norte Grande en San Miguel de Tucumán "
                            "a más tardar el 15 de octubre de 2025, con la aprobación de artes finales hasta el 26 de septiembre.",
                            "<b>Derechos:</b> fotos y videos para uso de Norte Grande en todos sus canales, sin límite de tiempo."],
            "not_included": "impresión para el resto de la red (unos 650 comercios), colocación del material en los locales, pauta.",
            "accept": "Si están de acuerdo, nos envían la orden de compra o esta propuesta firmada antes del 1 de septiembre para cumplir con la fecha de entrega."}
