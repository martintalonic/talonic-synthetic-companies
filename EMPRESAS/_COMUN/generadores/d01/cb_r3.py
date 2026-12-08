"""Content bank - Grupo Ribera (R3). CT-R3-2024: institutional communication, social media and launch support, 24 pieces
a month (no reels in the retainer), monthly report. Launch campaigns Ribera Norte torre 2 (P-25-07, Jul-Aug 2025, pauta
M-01) and Ribera Sur (P-26-03, Apr-May 2026, pauta M-05) are billed apart and appear as campaign rows. M-03 (Oct-Nov
2025) is account-level ad spend for the remaining units of torre 2: it shows in the reports, not as a campaign.
LinkedIn carries the institutional pieces (item-level "red"). See cli_banks for the API.

Timeline used by the content (ties to the proposals in prop_b1.py):
- Ribera Norte (Tigre, frente al río Luján). Torre 1: 64 units, 10 floors, delivered Dec 2024; last units sold mid 2025.
  The 3 units left in May 2025 were 3-room ground-floor units (brief COM-BR-2025-04).
  Torre 2: 72 units (14 of 1 room, floors 1-5; 34 of 2 rooms; 20 of 3 rooms; 4 of 3 rooms with terrace on floor 14), cowork on
  floor 1, heated pool and solarium on the roof, kayak dock. Owners' pre-sale from 14/7/2025, open launch 4/8/2025; 30 sold at
  15/10/2025, 47 of 72 by Jan 2026. Works: fence and site office May 2025, branded hoarding Jul 2025, soil works Aug-Sep,
  formal start and piles Oct-Nov 2025 (tower crane in Nov), foundation raft Dec 2025, slabs from Jan 2026 (ground floor) to
  the 12th floor in Nov 2026 (floor 10 in Sep 2026). Possession estimated 2nd half 2027.
- Ribera Sur (Quilmes, costanera): 120 units of 1 to 4 rooms in two 8-floor buildings, 64 facing the river. Landing and
  first ad wave 20/4/2026, sales room opened Saturday 2/5/2026, pre-sale weekend 30-31/5, works started June 2026.
  From June 2026 the construction-progress videos are part of the retainer's 24 pieces (v3 of the proposal, 11/3/2026).
"""
CFG = {
    "grilla_name": "Grilla Ribera - {Mes} {y}",
    "reporte_name": "Ribera - Reporte de redes {mes} {y}",
    "redes_txt": "Instagram, Facebook, LinkedIn",
    "short": "Ribera",
    "nets": {"Carrusel": "IG + FB", "Post": "IG + FB", "Historias": "IG + FB Stories"},
    "soc": {"IG": (14200, 1.1), "FB": (21500, 0.3), "LI": (3900, 2.0)},
    "boost": {"2025-08": 1.5, "2025-10": 0.6, "2025-11": 0.6, "2026-04": 1.8, "2026-05": 2.0},
    "stories": 4, "carruseles": 6,
    "hours": {"Post": ["12:00", "18:30"], "Carrusel": ["12:00"], "Historias": ["10:30"]},
    "cm": "bs12", "contact": "Lorena",
    "blackout": [(1, 1), (12, 25)],                     # no publications on New Year's Day and Christmas
    "report": "monthly",
    "dm": (90, 180), "comments": (140, 280), "resp_h": (1.4, 3.0),
}

PILARES = {"Obras": 3, "Vivir en Ribera": 3, "Producto": 4, "Institucional": 2, "Barrio": 3, "Fechas": 1}

TAGS = {"Obras": "#AvanceDeObra #RiberaNorte #GrupoRibera",
        "Vivir en Ribera": "#VivirEnRibera #RiberaNorte #Tigre",
        "Producto": "#RiberaNorte #DepartamentosEnTigre #GrupoRibera",
        "Institucional": "#GrupoRibera #DesarrolloInmobiliario",
        "Barrio": "#Tigre #Delta #VivirEnRibera"}
SUR = "#RiberaSur #Quilmes #GrupoRibera"
LI = "IG + LI"
LI3 = "LI + IG + FB"
SUMMER, WINTER, AUTUMN, SPRING = {12, 1, 2, 3}, {6, 7, 8}, {4, 5, 6}, {9, 10, 11}

ITEMS = []


def _i(f, p, tema, copy, visual, tags=None, **kw):
    ITEMS.append(dict(f=f, p=p, tema=tema, copy=copy, tags=TAGS.get(p, "") if tags is None else tags, visual=visual, **kw))


def P(*a, **k):
    _i("P", *a, **k)


def C(*a, **k):
    _i("C", *a, **k)


def H(p, tema, copy, visual, **k):
    _i("H", p, tema, copy, visual, tags="", **k)


# ======================================================================= POSTS · Vivir en Ribera
P("Vivir en Ribera", "Mate en el muelle a las 8",
  "Ocho de la mañana, mate y el río quieto. Así arrancan el día los vecinos de la torre 1. ¿Vos cómo arrancás el tuyo? 🧉",
  "Foto muelle de la torre 1 con luz de mañana, termo y mate en primer plano. Sin personas de frente.")
P("Vivir en Ribera", "La parrilla del SUM, un domingo cualquiera",
  "Domingo de asado en el SUM de la torre 1: parrilla, mesa larga y el río de fondo. Los vecinos lo reservan con una semana de "
  "anticipación (y se entiende).", "Foto parrilla del SUM con humo suave, mesa armada. Material de la sesión de marzo.")
P("Vivir en Ribera", "Atardecer desde el 9° piso",
  "Esta foto la sacó Mariano desde su balcón del 9° piso de la torre 1. Sin filtro. Gracias por compartirla 🧡",
  "Foto de usuario (permiso por DM), atardecer sobre el río Luján. Crédito en el copy.", com="Lorena: pedir permiso por escrito y guardar la captura.")
P("Vivir en Ribera", "Kayak antes de trabajar",
  "Remar 40 minutos antes de abrir la compu. En Ribera Norte el río no es una vista: es parte de la rutina. 🛶",
  "Foto kayak en el río a la altura del parque ribereño, persona de espaldas.", months=SUMMER | SPRING)
P("Vivir en Ribera", "El gimnasio con ventanal al río",
  "Cinta, bici y el río del otro lado del vidrio. El gimnasio de la torre 1 abre de 6 a 23 h para todos los propietarios.",
  "Foto interior gimnasio torre 1, ventanal, luz natural. Sin logos de marcas de equipamiento.")
P("Vivir en Ribera", "Teletrabajo con vista",
  "La reunión de las 10 se toma mejor con esta vista. Muchos vecinos de la torre 1 trabajan desde casa tres días por semana.",
  "Foto escritorio frente a ventana, notebook genérica, río de fondo desenfocado.")
P("Vivir en Ribera", "Bicicletero cubierto y con cargador",
  "Un detalle que piden todos: bicicletero cubierto en planta baja, con lugar para 60 bicis y tomas para las eléctricas.",
  "Foto bicicletero torre 1 con 4-5 bicis, luz de tarde.")
P("Vivir en Ribera", "Los chicos en el parque ribereño",
  "Sábado en el parque ribereño: pelota, bici y nadie apurado. El parque es de uso exclusivo de los propietarios.",
  "Foto parque torre 1 con chicos de espaldas o a distancia (sin caras reconocibles).", com="Lorena: nada de caras de chicos, ni de lejos si se reconocen.")
P("Vivir en Ribera", "Lluvia sobre el río",
  "Hay días grises que también son lindos. Lluvia sobre el río Luján, desde el hall de la torre 1. ☔",
  "Foto hall de entrada con vidrio mojado y el río de fondo.", months=AUTUMN | WINTER)
P("Vivir en Ribera", "La pileta abre la temporada",
  "Se abrió la pileta de la torre 1 🏊 Horario de temporada: todos los días de 9 a 21 h. Reglamento en la app de propietarios.",
  "Foto pileta descubierta con reposeras, cielo despejado.", months={11, 12, 1})
P("Vivir en Ribera", "Mudanza nueva en el 4° C",
  "Bienvenidos, Paula y Joaquín, nuevos vecinos del 4° C de la torre 1. Les deseamos muchos atardeceres. 📦",
  "Foto cajas de mudanza en living vacío con ventana al río. Con autorización de los propietarios.", hasta="2025-09")
P("Vivir en Ribera", "Una noche de verano en la terraza",
  "Noche de verano, terraza del último piso y el río iluminado por las lanchas que vuelven. Tigre en enero.",
  "Foto nocturna terraza torre 1, luces del río.", months={12, 1, 2})
P("Vivir en Ribera", "Desayuno en el balcón",
  "Medialunas, café y el balcón de 2 metros de profundidad. Entra la mesa, entran las sillas, entra el río.",
  "Foto balcón torre 1, mesa chica, desayuno. Producción propia.")
P("Vivir en Ribera", "Perros bienvenidos",
  "En Ribera Norte las mascotas son vecinos más. Hay sector de paseo junto al parque y bebedero en la entrada. 🐶",
  "Foto perro mediano con su dueña (de espaldas) en el sendero del parque.")
P("Vivir en Ribera", "Lo que dicen los vecinos: Silvia, 6° B",
  "«Nos mudamos por el río y nos quedamos por los vecinos.» Silvia vive en el 6° B de la torre 1 desde enero de 2025.",
  "Retrato de Silvia en su balcón (sesión con autorización firmada). Placa con la cita.", hasta="2025-12",
  com="Lorena: OK la cita, la aprobó Silvia por mail.")
P("Vivir en Ribera", "Lo que dicen los vecinos: Mariano, 8° A",
  "«Trabajo desde casa y el cowork de la torre 2 me va a cambiar la vida.» Mariano compró en la torre 1 y ya reservó en la "
  "torre 2 para su hija.", "Retrato de Mariano en el SUM. Placa con la cita.", desde="2025-09")
P("Vivir en Ribera", "Ruidos de la mañana",
  "Lo primero que se escucha a las 7 en Ribera Norte: pájaros, una lancha colectiva y el mate que se ceba. Nada de bocinas.",
  "Foto amanecer con niebla sobre el río desde planta baja.")
P("Vivir en Ribera", "La huerta de los vecinos",
  "En la torre 1 un grupo de vecinos armó una huerta en los canteros del fondo: tomates, albahaca y mucha charla.",
  "Foto canteros con plantines, manos de vecina regando. Producción propia.", months=SPRING | {12})
P("Vivir en Ribera", "Seguridad 24 h y acceso con app",
  "Ingreso con app, cámaras en espacios comunes y vigilancia las 24 h. Para salir a remar tranquilo y volver tranquilo.",
  "Foto acceso principal torre 1 con lector de QR, sin mostrar pantallas de cámaras.")
P("Vivir en Ribera", "Cumpleaños en el SUM",
  "¿Cumpleaños con 30 invitados? El SUM de la torre 1 tiene cocina, parrilla y salida al parque. Se reserva desde la app.",
  "Foto SUM decorado con guirnaldas, sin caras de chicos.")
P("Vivir en Ribera", "Domingo de lectura junto al río",
  "Una reposera, un libro y el ruido del agua. Hay domingos que no necesitan plan.",
  "Foto reposera en el solarium con libro abierto, sin título visible.", months=SPRING | SUMMER)
P("Vivir en Ribera", "Así llegan las compras",
  "Paquetería con lockers en planta baja: tus compras te esperan aunque no estés. Un detalle chico que suma mucho.",
  "Foto lockers de paquetería en hall de torre 1.")
P("Vivir en Ribera", "Invierno con estufa y ventanal",
  "En invierno el río se pone plateado. Lo mirás desde adentro, con calefacción por losa radiante en todos los ambientes.",
  "Foto living torre 1 en invierno, manta en el sillón, ventanal con río gris.", months=WINTER)
P("Vivir en Ribera", "Mañana de remo con el club vecino",
  "Los sábados, un grupo de vecinos sale a remar con el club náutico que está a 600 metros. Hay lugar para principiantes.",
  "Foto grupo de remo en el río (de lejos).", months=SUMMER | SPRING)
P("Vivir en Ribera", "Cinco minutos a la estación fluvial",
  "Lancha colectiva a cinco minutos caminando: el Delta empieza en la puerta de casa.",
  "Foto muelle de lanchas colectivas cercano, sin cartelería de empresas.")
P("Vivir en Ribera", "Primera nevada en el balcón (no, mentira)",
  "No nieva en Tigre, pero esta mañana de helada el parque amaneció blanco. ❄️ Abriguen bien a los perros.",
  "Foto pasto con escarcha y el río humeando al fondo.", months={6, 7})
P("Vivir en Ribera", "El ascensor que no se hace esperar",
  "Dos ascensores por núcleo y uno de servicio en la torre 1. En la torre 2, tres por núcleo. Las mudanzas no traban a nadie.",
  "Foto hall de ascensores con terminaciones en madera.")
P("Vivir en Ribera", "Cena con amigos y vista",
  "Viernes, amigos y el living abierto al balcón. Las plantas integradas de 2 y 3 ambientes están pensadas para recibir.",
  "Foto living-comedor con mesa servida para 6, puesta de sol.")
P("Vivir en Ribera", "Bajante del río",
  "Hoy el río bajó y se ven las piedras de la orilla. Los que viven acá ya saben leer el río como el pronóstico. 🌊",
  "Foto orilla con bajante, sendero del parque.", months=WINTER)
P("Vivir en Ribera", "Cowork: así va a ser",
  "En la torre 2 el cowork tiene 18 puestos, dos salas de reunión y cabinas para llamadas. Con el río del otro lado del vidrio.",
  "Render del cowork (Estudio Vértice 3D). Leyenda «Imágenes ilustrativas, no contractuales».", desde="2025-08",
  com="Sofía (Legales): agregar «Imágenes ilustrativas, no contractuales».")
P("Vivir en Ribera", "Pileta climatizada para todo el año",
  "Nadar en julio con el río al lado: la pileta climatizada de la torre 2 funciona los 12 meses.",
  "Render pileta climatizada con ventanales. Leyenda «Imágenes ilustrativas, no contractuales».", desde="2025-08")
P("Vivir en Ribera", "Muelle de kayaks propio",
  "La torre 2 suma un muelle con guardería para 20 kayaks y tablas. Bajás, sacás el kayak y estás en el río.",
  "Render muelle de kayaks. Leyenda «Imágenes ilustrativas, no contractuales».", desde="2025-08")
P("Vivir en Ribera", "Vecinos que se conocen",
  "En la torre 1 hay un grupo de vecinos que organiza una feria de usados cada tres meses en el parque. Así se arma un barrio.",
  "Foto feria de vecinos en el parque (de lejos, mesas con objetos).", desde="2025-03")
P("Vivir en Ribera", "Atardecer de otoño",
  "Los atardeceres de abril en Tigre tienen ese naranja que dura poco. Desde la torre 1, 18:47 h.",
  "Foto atardecer naranja sobre el río, silueta de la torre 1.", months={4, 5})
P("Vivir en Ribera", "La sala de reuniones del SUM",
  "Además de la parrilla: el SUM tiene una sala con pantalla para reuniones de consorcio y videollamadas. Se reserva por hora.",
  "Foto sala de reuniones SUM, mesa para 8.")
P("Vivir en Ribera", "Correr junto al río",
  "4 km de sendero costero desde la torre 1 hasta el puerto. El circuito preferido de los que salen a correr a la mañana.",
  "Foto sendero costero con corredora a contraluz.")
P("Vivir en Ribera", "Vivir en el piso 14, con terraza propia",
  "Las 4 unidades del piso 14 de la torre 2 tienen terraza propia mirando al Delta. Para los que no quieren elegir entre casa y depto.",
  "Render terraza propia piso 14 torre 2. Leyenda «Imágenes ilustrativas, no contractuales».", desde="2025-09")
P("Vivir en Ribera", "Llegar a casa por el río",
  "Hay vecinos que vuelven del trabajo en lancha y bajan en el muelle de enfrente. Tigre tiene esas cosas.",
  "Foto lancha llegando al muelle al atardecer.")
P("Vivir en Ribera", "Navidad en el hall",
  "Armamos el árbol en el hall de la torre 1 con los adornos que trajeron los vecinos. Cada uno puso uno. 🎄",
  "Foto árbol de Navidad en el hall con adornos variados.", months={12})
P("Vivir en Ribera", "Expensas claras",
  "Las expensas de la torre 1 se consultan en la app de propietarios, con el detalle de cada gasto. Sin sorpresas.",
  "Placa simple con mockup de app genérica (sin marca real).", com="Lorena: no mostrar montos de expensas.")
P("Vivir en Ribera", "Ventilación cruzada",
  "En las unidades de 3 ambientes de la torre 2 entra el aire del río por un lado y sale por el otro. En verano se nota.",
  "Plano simplificado con flechas de ventilación sobre tipología 3 amb.", desde="2025-08")
P("Vivir en Ribera", "Las plantas del parque, una por una",
  "El paisajismo del parque ribereño usa especies nativas: ceibos, sauces criollos y pastos del Delta. Menos riego, más pájaros.",
  "Foto detalle ceibo en flor en el parque.", months={10, 11, 12})
P("Vivir en Ribera", "Movimiento a las 18 h",
  "A las 18 h el parque se llena: gente que vuelve, perros, bicis, chicos. Es la mejor hora para conocer Ribera Norte.",
  "Foto plano general del parque al atardecer con movimiento.")
P("Vivir en Ribera", "El kayak de la familia Ortiz",
  "La familia Ortiz guarda dos kayaks en la guardería de la torre 1. Los domingos salen los cuatro. 🛶",
  "Foto familia de espaldas cargando kayaks al muelle (autorización firmada).", months=SUMMER | SPRING)
P("Vivir en Ribera", "Vivir sin auto (casi)",
  "Tren, lancha y bici: muchos vecinos usan el auto solo los fines de semana. Ribera Norte está a 7 cuadras de la estación.",
  "Foto bici apoyada en baranda frente al río.")
P("Vivir en Ribera", "Lo que dicen los vecinos: Ana y Diego, 3° D",
  "«Buscábamos un lugar para criar a Tomi cerca del agua y sin perder la ciudad.» Ana y Diego viven en la torre 1 desde 2025.",
  "Retrato de la pareja en el parque con cochecito (bebé no visible). Placa con la cita.", desde="2025-06")
P("Vivir en Ribera", "Ruido cero: doble vidriado",
  "Todas las aberturas de Ribera Norte tienen doble vidriado hermético (DVH). El río se ve; las lanchas, casi no se escuchan.",
  "Foto detalle de carpintería con DVH y el río detrás.")
P("Vivir en Ribera", "Primavera en el solarium",
  "Volvió el sol al solarium de la torre 1. Septiembre en Tigre es de reposera. 🌞",
  "Foto solarium con reposeras y sombrillas cerradas.", months={9, 10})
P("Vivir en Ribera", "Un vecino de 4 patas: Ramona",
  "Ramona es la gata del 7° A y cada tarde mira las lanchas desde la ventana. Vecina ilustre de la torre 1. 🐈",
  "Foto gata en ventana con el río (enviada por la propietaria, permiso por DM).", com="Lorena: jaja sí, va.")


# ======================================================================= POSTS · Producto
# torre 1: last units (61 of 64 sold in May 2025, sold out by August)
P("Producto", "Últimas 3 unidades de la torre 1",
  "Quedan 3 unidades en la torre 1 de Ribera Norte, con entrega inmediata: tres 3 ambientes en planta baja con patio propio. "
  "Coordiná tu visita por mensaje directo.", "Foto fachada torre 1 terminada + placa «Últimas 3 unidades».", hasta="2025-06",
  com="Martín (Comercial): no poner precios ni «oportunidad». Solo «últimas unidades».")
P("Producto", "Entrega inmediata en Tigre",
  "Mudarte este mes: la torre 1 está terminada y tiene unidades con escritura inmediata. Te mostramos cuáles en el showroom.",
  "Foto living amoblado del departamento modelo torre 1.", hasta="2025-07")
P("Producto", "El 3 ambientes de planta baja",
  "84 m² totales, patio propio de 30 m² y salida directa al parque. Uno de los últimos 3 ambientes de la torre 1, listo para mudarte.",
  "Foto interior unidad PB B + plano simplificado.", hasta="2025-05", com="Martín (Comercial): superficie «84 m² totales», no cubiertos.")
# torre 2 (pre-sale July, open launch 4/8/2025)
P("Producto", "Torre 2: tipologías de 1 a 3 ambientes",
  "72 unidades de 1 a 3 ambientes en 14 pisos. Desde el piso 5, la vista al río no tiene obstáculos. Conocelas en la landing (link en bio).",
  "Render fachada torre 2 + placa con tipologías. Leyenda «Imágenes ilustrativas, no contractuales».", desde="2025-08")
P("Producto", "Cuotas en pesos",
  "La torre 2 se compra en pozo con anticipo y cuotas en pesos ajustadas por el índice de la construcción. Simulá la tuya en la landing.",
  "Placa con ícono calculadora y frase «Simulá tus cuotas». Sin montos.", desde="2025-08",
  com="Sofía (Legales): «ajustadas por índice CAC», sin prometer cuotas fijas.")
P("Producto", "El 1 ambiente con balcón",
  "Para el primer depto o para invertir: 1 ambiente de 38 m² totales con balcón al río. En la torre 2 hay 14 unidades así, entre el 1° y el 5° piso.",
  "Render 1 ambiente torre 2 con balcón. Leyenda «Imágenes ilustrativas, no contractuales».", desde="2025-08")
P("Producto", "3 ambientes en esquina",
  "Las unidades de esquina tienen doble orientación: río al norte y parque al este. Son las más pedidas de la torre 2.",
  "Plano de planta tipo con unidades de esquina resaltadas.", desde="2025-08")
P("Producto", "Cocheras y bauleras",
  "Cocheras en subsuelo con opción de carga para auto eléctrico y bauleras de 3 a 5 m². Se reservan con la unidad.",
  "Render subsuelo con cochera y cargador. Leyenda «Imágenes ilustrativas, no contractuales».", desde="2025-09")
P("Producto", "La vista desde el piso 13",
  "Esta no es un render: es la vista real desde la altura del piso 13 de la torre 2, tomada con dron en julio de 2025. 🚁",
  "Foto dron vista piso 13 hacia el río. Sello «Foto real».", desde="2025-08")
P("Producto", "Terminaciones: pisos de madera",
  "Pisos de madera de eucalipto en livings y dormitorios, porcelanato en cocina y baños. Mostramos las muestras en el showroom.",
  "Foto detalle de muestras de piso sobre mesa del showroom.", desde="2025-08")
P("Producto", "Cocinas integradas con isla",
  "En los 3 ambientes de la torre 2 la cocina se integra al living con una isla de 1,80 m. Para cocinar mirando el río.",
  "Render cocina con isla. Leyenda «Imágenes ilustrativas, no contractuales».", desde="2025-08")
P("Producto", "Visitá el showroom",
  "El showroom de Ribera Norte abre de lunes a sábado de 10 a 18 h. Te mostramos planos, muestras y la obra desde el mirador.",
  "Foto showroom con maqueta de la torre 2 y asesora de espaldas.", desde="2025-08")
P("Producto", "Precio de preventa hasta septiembre",
  "Hasta el 30 de septiembre, la torre 2 mantiene el precio de preventa. Consultá disponibilidad por mensaje directo.",
  "Placa con fecha límite, fondo azul río.", desde="2025-08", hasta="2025-09", com="Lorena: OK, Martín confirmó la fecha.")
P("Producto", "Quedan unidades con vista total",
  "En la torre 2 todavía hay unidades de 2 y 3 ambientes del piso 9 para arriba. Las de vista total son las primeras en irse.",
  "Render vista desde piso alto. Leyenda «Imágenes ilustrativas, no contractuales».", desde="2025-10")
P("Producto", "Balcones de 2 metros",
  "Todos los balcones de la torre 2 tienen 2 metros de profundidad: entra una mesa para cuatro. No es un detalle, es un ambiente más.",
  "Render balcón con mesa y 4 sillas. Leyenda «Imágenes ilustrativas, no contractuales».", desde="2025-08")
P("Producto", "Unidad modelo de 2 ambientes",
  "Armamos una unidad modelo de 2 ambientes en el showroom para que veas las terminaciones reales de la torre 2.",
  "Foto interior unidad modelo en showroom, luz cálida.", desde="2025-11")
P("Producto", "Planos para descargar",
  "¿Querés ver los planos con tranquilidad? En la landing podés descargar las plantas de cada tipología de la torre 2.",
  "Placa con plano de tipología y botón «Descargá los planos».", desde="2025-08")
P("Producto", "Amenities en la terraza",
  "La terraza de la torre 2 es de todos: pileta climatizada, solárium y parrillas con vista 360° al Delta.",
  "Render terraza con pileta. Leyenda «Imágenes ilustrativas, no contractuales».", desde="2025-09")
P("Producto", "Inversión en Tigre",
  "Una unidad de 1 ambiente frente al río tiene demanda de alquiler todo el año en Tigre. Consultá en el showroom.",
  "Foto 1 ambiente amoblado (unidad modelo).", desde="2025-10", com="Sofía (Legales): sin hablar de rentabilidad ni porcentajes.")
P("Producto", "Fecha estimada de entrega",
  "Torre 2 de Ribera Norte: fecha estimada de posesión, segundo semestre de 2027. Seguí el avance de obra todos los meses acá.",
  "Placa simple con render y «Posesión estimada: 2° semestre 2027».", desde="2025-11",
  com="Sofía (Legales): «fecha estimada», nunca «garantizada».")
P("Producto", "Seguí tu unidad por la app",
  "Los compradores de la torre 2 siguen el avance de obra, los pagos y los documentos desde la app de propietarios.",
  "Mockup app genérica con foto de obra.", desde="2026-02")
P("Producto", "Lavadero independiente",
  "Las unidades de 2 y 3 ambientes de la torre 2 tienen lavadero independiente con ventilación. Nada de lavarropas en la cocina.",
  "Render lavadero. Leyenda «Imágenes ilustrativas, no contractuales».", desde="2025-09")
P("Producto", "Calefacción por losa radiante",
  "Losa radiante en todos los ambientes y aire acondicionado frío-calor en living y dormitorios, incluido en la entrega. Confort los 12 meses.",
  "Foto detalle instalación de losa radiante en obra torre 1 (archivo).", desde="2025-08")
P("Producto", "3 ambientes con terraza",
  "Solo 4 unidades de la torre 2 tienen terraza propia, todas en el piso 14: de 105 a 118 m² totales. Quedan 2.",
  "Render terraza propia piso 14. Leyenda «Imágenes ilustrativas, no contractuales».", desde="2026-03", hasta="2026-08",
  com="Martín (Comercial): confirmo que quedan 2 al 1/3.")
P("Producto", "Torre 2: últimas de 3 ambientes",
  "Quedan 6 unidades de 3 ambientes en la torre 2. Las de esquina ya se vendieron todas.",
  "Placa con planta tipo y unidades disponibles marcadas.", desde="2026-06",
  com="Martín (Comercial): el número cambia rápido, actualizar el día antes.")
P("Producto", "Visitas guiadas a la obra",
  "Un sábado por mes hacemos visitas guiadas a la obra de la torre 2 para compradores. Casco y chaleco incluidos. 👷",
  "Foto grupo de compradores con cascos en el obrador.", desde="2026-03")
# Ribera Sur (Quilmes): maintenance pieces from the retainer from April 2026
P("Producto", "Ribera Sur: 64 unidades miran al río",
  "En Ribera Sur, 64 de las 120 unidades tienen vista directa a la costanera de Quilmes. Primera fila al río. 🌊",
  "Render fachada Ribera Sur desde la costanera. Leyenda «Imágenes ilustrativas, no contractuales».", tags=SUR, desde="2026-05")
P("Producto", "Ribera Sur: de 1 a 4 ambientes",
  "Dos edificios de 8 pisos, unidades de 1 a 4 ambientes y amenities frente al río. Conocé las tipologías en la landing.",
  "Placa con las 4 tipologías e íconos. Fondo terracota de Ribera Sur.", tags=SUR, desde="2026-05")
P("Producto", "Ribera Sur: horario de la sala",
  "La sala de ventas de Ribera Sur abre de martes a domingo de 11 a 19 h, en el lote frente a la costanera. Sacá turno en la landing.",
  "Foto exterior sala de ventas con tótem de marca.", tags=SUR, desde="2026-06")
P("Producto", "Departamento modelo en la sala",
  "En la sala de Ribera Sur armamos un 3 ambientes modelo, con las terminaciones reales. Vení a recorrerlo.",
  "Foto interior depto modelo en la sala.", tags=SUR, desde="2026-06")
P("Producto", "Ribera Sur: 4 ambientes con dos balcones",
  "Las unidades de 4 ambientes de Ribera Sur tienen dos balcones: uno al río y otro al parque interno.",
  "Render 4 ambientes. Leyenda «Imágenes ilustrativas, no contractuales».", tags=SUR, desde="2026-06")
P("Producto", "Ribera Sur en pozo, en pesos",
  "Ribera Sur se compra en pozo con anticipo y cuotas en pesos. Te asesoramos en la sala o por WhatsApp.",
  "Placa con KV de Ribera Sur y «Cuotas en pesos».", tags=SUR, desde="2026-06",
  com="Sofía (Legales): mismo legal que Ribera Norte (índice CAC).")
P("Producto", "Amenities de Ribera Sur",
  "Pileta, gimnasio, SUM con parrillas y un deck sobre la costanera. Todo en planta baja, con el río a 50 metros.",
  "Render deck y pileta. Leyenda «Imágenes ilustrativas, no contractuales».", tags=SUR, desde="2026-06")
P("Producto", "Ribera Sur: la vista desde el 8° piso",
  "Así se ve la costanera desde la altura del 8° piso de Ribera Sur. Foto real, con dron.",
  "Foto dron vista piso 8. Sello «Foto real».", tags=SUR, desde="2026-06")
P("Producto", "Ribera Sur: cocheras para todos",
  "Cada unidad de 3 y 4 ambientes de Ribera Sur tiene cochera. Para 1 y 2 ambientes, cocheras opcionales en subsuelo.",
  "Render acceso a cocheras. Leyenda «Imágenes ilustrativas, no contractuales».", tags=SUR, desde="2026-07")
P("Producto", "Ribera Sur: posesión estimada",
  "Ribera Sur: inicio de obra junio 2026, posesión estimada primer semestre de 2029. Seguí el avance acá todos los meses.",
  "Placa con línea de tiempo simple.", tags=SUR, desde="2026-07", com="Sofía (Legales): «estimada».")
P("Producto", "Torre 2: llave en mano",
  "Comprar en la torre 2 es comprar terminado: entregamos con cocina equipada, placares y aire acondicionado instalado.",
  "Render dormitorio con placard. Leyenda «Imágenes ilustrativas, no contractuales».", desde="2025-10")
P("Producto", "¿Qué incluye la cochera?",
  "Cochera cubierta con portón automático, iluminación LED con sensor y preinstalación para cargador eléctrico.",
  "Foto cocheras subsuelo torre 1 (archivo).")
P("Producto", "Showroom de Ribera Norte: horario de verano",
  "En enero y febrero el showroom de Ribera Norte abre de martes a domingo de 10 a 19 h.",
  "Foto showroom con luz de verano.", months={1, 2})
P("Producto", "Unidades accesibles",
  "La torre 2 tiene 4 unidades adaptadas para personas con movilidad reducida, con baños y circulaciones accesibles.",
  "Render baño accesible. Leyenda «Imágenes ilustrativas, no contractuales».", desde="2025-10")
P("Producto", "Reservá con un anticipo",
  "Con la reserva congelás el precio de la unidad por 15 días mientras revisás el boleto con tu escribano.",
  "Placa con pasos «Reservá · Revisá · Firmá».", desde="2025-08", com="Sofía (Legales): «15 días corridos».")
P("Producto", "Cómo se firma el boleto",
  "Boleto de compraventa con escribanía designada, en el showroom o en nuestras oficinas de Nordelta. Te acompañamos en cada paso.",
  "Foto mesa de firma con lapicera y carpeta con logo Ribera.", desde="2025-09")


# ======================================================================= POSTS · Barrio (Tigre y Delta; Quilmes desde abril 2026)
P("Barrio", "El Puerto de Frutos a 10 minutos",
  "Plantas, mimbre y dulces del Delta: el Puerto de Frutos queda a 10 minutos en bici de Ribera Norte. Plan de sábado asegurado.",
  "Foto puesto de mimbre y plantas (sin carteles de comercios).")
P("Barrio", "Regatas en el río Luján",
  "Domingo de regatas frente a Ribera Norte. Desde el parque ribereño se ven las largadas. 🚣",
  "Foto botes de remo en competencia, desde la orilla.", months={3, 4, 5, 9, 10, 11})
P("Barrio", "Paseo Victorica al atardecer",
  "Caminar el Paseo Victorica al atardecer, con los clubes de remo de un lado y el río del otro. Tigre de toda la vida.",
  "Foto paseo costero con faroles encendidos.")
P("Barrio", "Una isla a 20 minutos",
  "Lancha colectiva desde la estación fluvial y en 20 minutos estás en una isla del Delta. Vivir en Tigre tiene estas escapadas.",
  "Foto muelle de isla con casa sobre pilotes.")
P("Barrio", "Dónde comer en Tigre: parrilla junto al río",
  "Los vecinos de la torre 1 tienen su parrilla favorita a 5 cuadras, con mesas en la vereda frente al río. ¿Adivinan cuál es? 😉",
  "Foto mesa de parrilla con vista al río (sin nombre de local).")
P("Barrio", "Mercado de productores los sábados",
  "Los sábados hay mercado de productores del Delta a 8 cuadras: miel, quesos, verduras de las islas.",
  "Foto puesto con frascos de miel y verduras.")
P("Barrio", "Tigre en otoño",
  "Los plátanos de las calles de Tigre se ponen amarillos en mayo. Una de las mejores épocas para caminar el barrio. 🍂",
  "Foto calle arbolada con hojas amarillas.", months={4, 5})
P("Barrio", "Museo de Arte de Tigre",
  "El museo de arte del viejo Tigre Club, frente al río, es una visita obligada. Y queda a 15 minutos caminando.",
  "Foto fachada del edificio histórico desde el río (encuadre general).")
P("Barrio", "Escuelas cerca",
  "Hay 6 escuelas primarias y secundarias en un radio de 15 cuadras de Ribera Norte. Una pregunta que nos hacen mucho.",
  "Mapa simple con radio de 15 cuadras y puntos (sin nombres de escuelas).", com="Lorena: no nombrar escuelas.")
P("Barrio", "Del Delta a la ciudad en tren",
  "El tren te deja en Retiro en 55 minutos. La estación está a 7 cuadras de Ribera Norte.",
  "Foto andén con tren llegando (sin logo de la empresa).")
P("Barrio", "La costanera de Tigre en verano",
  "Enero en la costanera: helado, bici y el río lleno de lanchas. Tigre se pone de fiesta en verano.",
  "Foto costanera con gente paseando en verano.", months={12, 1, 2})
P("Barrio", "Remar en el arroyo",
  "Los arroyos del Delta son el mejor lugar para aprender a remar: poca corriente y mucho verde.",
  "Foto kayak en arroyo con vegetación densa.", months=SUMMER | SPRING)
P("Barrio", "Un clásico: el tren de la costa",
  "El tren de la costa une Tigre con Olivos pasando por estaciones que parecen de postal. Paseo de domingo.",
  "Foto estación antigua restaurada.")
P("Barrio", "Los clubes de remo centenarios",
  "Tigre tiene clubes de remo de más de 100 años. Muchos aceptan socios nuevos y tienen escuelita para chicos.",
  "Foto galpón de botes de un club histórico (sin escudos).")
P("Barrio", "Delta en invierno",
  "El Delta en invierno tiene otra luz: niebla a la mañana, sauces pelados y el río tranquilo. Lo vemos todos los días desde acá.",
  "Foto niebla sobre el río con sauces.", months=WINTER)
P("Barrio", "Café de especialidad a 4 cuadras",
  "Abrió un café de especialidad a 4 cuadras de Ribera Norte. Los del cowork ya lo adoptaron. ☕",
  "Foto taza de café en mesa de madera, sin logo.", desde="2025-06")
P("Barrio", "Mercado de Tigre de noche",
  "Los viernes a la noche el centro de Tigre se llena de gente que sale a comer cerca del río.",
  "Foto calle peatonal con luces cálidas.")
P("Barrio", "Plaza seca frente al río",
  "La plaza frente a la estación fluvial tiene ferias de artesanos los fines de semana. Plan corto, con chicos.",
  "Foto plaza con puestos de artesanías.")
P("Barrio", "Pesca de orilla",
  "Hay vecinos que salen a pescar a la orilla del parque ribereño. Lo más común: bagres y alguna boga. 🎣",
  "Foto caña de pescar apoyada en baranda frente al río.")
P("Barrio", "Bici por el Delta",
  "Ciclovía de Tigre a San Isidro: 12 km junto al río. Desde Ribera Norte salís directo.",
  "Foto ciclovía con bicis a contraluz.")
P("Barrio", "Tigre, capital del remo",
  "Cada semana se entrenan en el río Luján remeros de todo el país. Desde el parque los vemos pasar a las 7 de la mañana.",
  "Foto bote de 8 remeros entrenando.")
P("Barrio", "Supermercados y farmacias a mano",
  "Supermercado a 3 cuadras, farmacia a 2 y un centro comercial a 10 minutos en auto. Lo práctico también cuenta.",
  "Mapa simple con íconos de servicios (sin marcas).")
P("Barrio", "Atardecer en la Vuelta de Badano",
  "Un clásico de los fines de semana en lancha: ir a ver el atardecer a la Vuelta de Badano.",
  "Foto atardecer sobre el río con lancha.")
P("Barrio", "Delta en primavera",
  "Septiembre: florecen los ceibos y el Delta se llena de colores. Temporada de lancha y picnic en las islas.",
  "Foto ceibo en flor sobre el río.", months={9, 10})
P("Barrio", "Teatro a 15 minutos",
  "Hay un teatro histórico a 15 minutos de Ribera Norte con funciones los fines de semana. Cultura sin cruzar la General Paz.",
  "Foto sala de teatro antigua (vista general).")
P("Barrio", "La isla de los artistas",
  "En una de las islas más cercanas hay talleres de artistas que abren al público los domingos. Lancha y 15 minutos.",
  "Foto taller con cerámicas en isla.")
P("Barrio", "Tigre en 3 números",
  "55 minutos a Retiro en tren, 10 minutos al Puerto de Frutos, 0 metros al río. Así se vive en Ribera Norte.",
  "Placa tipográfica con los 3 números sobre foto del río.")
P("Barrio", "Veterinaria y paseadores",
  "Para los vecinos de 4 patas: veterinaria a 5 cuadras y paseadores que pasan todos los días por el parque. 🐕",
  "Foto paseador con 3 perros en el sendero.")
P("Barrio", "Navidad en el río",
  "En diciembre las lanchas del Delta se iluminan y el 24 a la noche se ven las luces desde el parque.",
  "Foto lanchas iluminadas de noche.", months={12})
P("Barrio", "Clases de kayak para principiantes",
  "Escuelita de kayak a 6 cuadras, con clases de 1 hora los sábados. Ideal para animarse antes de usar el muelle de la torre 2.",
  "Foto instructor con alumna en kayak doble.", months=SUMMER | SPRING, desde="2025-09")
# Quilmes (Ribera Sur), from April 2026
P("Barrio", "Quilmes: 25 minutos a Constitución",
  "Tren a Constitución en 25 minutos y autopista a 10. Ribera Sur combina río y conexión con la ciudad.",
  "Mapa simple con tiempos de viaje.", tags=SUR, desde="2026-05")
P("Barrio", "Bernal y Quilmes, barrios de siempre",
  "Calles arboladas, clubes de barrio y panaderías de toda la vida. La zona sur tiene identidad propia y la queremos cuidar.",
  "Foto calle arbolada de Bernal con casas bajas.", tags=SUR, desde="2026-05")
P("Barrio", "Atardecer en la costanera sur",
  "Desde la costanera de Quilmes el sol cae sobre el río. Una de las vistas que vas a tener desde Ribera Sur.",
  "Foto atardecer costanera sur.", tags=SUR, desde="2026-05")
P("Barrio", "Pescadores del muelle de Quilmes",
  "Los pescadores del muelle de Quilmes llegan antes del amanecer. Vecinos que vamos a tener enfrente.",
  "Foto muelle con pescadores de espaldas al amanecer.", tags=SUR, desde="2026-05")
P("Barrio", "Ciclovía de la costanera sur",
  "Ciclovía de la costanera: 7 km junto al río desde Quilmes hasta Bernal. Ribera Sur queda justo en el medio.",
  "Foto ciclovía de la costanera con bicis.", tags=SUR, desde="2026-05")
P("Barrio", "Los clubes de la costanera",
  "Clubes náuticos, de pesca y de remo a lo largo de la costanera de Quilmes. Hay deporte en el río todo el año.",
  "Foto club náutico desde la costanera (sin escudos).", tags=SUR, desde="2026-06")
P("Barrio", "Fin de semana largo en la costanera",
  "Los fines de semana largos la costanera de Quilmes se llena de familias. Ribera Sur está a 50 metros.",
  "Foto plano general de la costanera con gente.", tags=SUR, desde="2026-06")
P("Barrio", "Escuelas y universidades en la zona",
  "Quilmes y Bernal tienen escuelas, institutos y una universidad nacional a minutos. Lo preguntan mucho en la sala.",
  "Mapa simple con radio y puntos genéricos.", tags=SUR, desde="2026-06")
P("Barrio", "Zona sur en invierno",
  "En invierno la costanera de Quilmes es de los que salen a caminar temprano. Río gris, mate caliente.",
  "Foto costanera con niebla y caminante.", tags=SUR, desde="2026-06", months=WINTER)
P("Barrio", "Parque de la Ribera de Quilmes",
  "Pasto, árboles y el río. El parque costero que va a quedar enfrente de Ribera Sur.",
  "Foto parque costero con árboles.", tags=SUR, desde="2026-07")
P("Barrio", "Gastronomía en la costanera sur",
  "Parrillas, cervecerías y carritos sobre la costanera. Lo mejor del fin de semana en Quilmes, a pasos de Ribera Sur.",
  "Foto mesa al aire libre frente al río (sin marcas).", tags=SUR, desde="2026-07")
P("Barrio", "Primavera en Quilmes",
  "Septiembre en la costanera de Quilmes: picnic, bici y los primeros días de remera. 🌞",
  "Foto picnic en el parque costero.", tags=SUR, desde="2026-09", months={9, 10})
P("Barrio", "Quilmes, de cerca",
  "Te contamos la zona sur desde adentro: esta semana, la plaza principal y la peatonal de Quilmes.",
  "Foto peatonal con vidrieras (sin marcas).", tags=SUR, desde="2026-08")


# ======================================================================= POSTS · Obras (evergreen; the monthly progress posts are DATED)
P("Obras", "Quién es quién en la obra",
  "Ingeniera Carolina Duarte, jefa de obra de la torre 2: 18 años en obra y una regla, «la seguridad no se negocia».",
  "Retrato de la Ing. Duarte con casco en el obrador.", tags=TAGS["Obras"], desde="2025-10", red=LI3)
P("Obras", "Seguridad en obra",
  "Casco, arnés y capacitación semanal. En la obra de la torre 2 llevamos 180 días sin accidentes con días perdidos.",
  "Foto operarios con arnés en borde de losa (sin caras de frente).", desde="2026-04", red=LI3,
  com="Lorena: confirmar el número con Paula antes de publicar.")
P("Obras", "La grúa torre llegó",
  "Llegó la grúa torre a la obra de la torre 2: 48 metros de altura y 50 metros de pluma. Desde acá se va a ver todo el avance.",
  "Foto grúa torre recién montada al atardecer.", desde="2025-11", hasta="2025-12")
P("Obras", "Hormigón de calidad controlada",
  "Cada camión de hormigón que llega a la obra se prueba: tomamos probetas y las ensaya un laboratorio externo.",
  "Foto técnica tomando probetas junto al mixer.", desde="2025-10", red=LI3)
P("Obras", "Así se arma una losa",
  "Encofrado, armaduras, instalaciones embutidas y recién ahí el hormigón. Una losa de la torre 2 lleva 10 días de trabajo.",
  "Foto vista cenital de losa con armadura lista para hormigonar.", desde="2026-01")
P("Obras", "El obrador por dentro",
  "Oficina técnica, pañol, vestuarios y comedor: el obrador de la torre 2 es una pequeña ciudad.",
  "Foto obrador con contenedores y cartel de seguridad.", desde="2025-06")
P("Obras", "Trabajamos con proveedores de la zona",
  "El 70 % de los proveedores de la obra de la torre 2 son de Tigre, San Fernando y Escobar. Desarrollo que queda en la zona.",
  "Foto camión de materiales descargando (sin logos).", red=LI3, desde="2025-11")
P("Obras", "Cuidamos el río durante la obra",
  "Barreras de sedimentos, lavado de mixers en batea cerrada y control de ruidos: la obra convive con el río y con los vecinos.",
  "Foto batea de lavado y barrera de sedimentos.", red=LI3, desde="2025-08")
P("Obras", "Mirador de obra en el showroom",
  "Desde el mirador del showroom se ve la obra de la torre 2 sin entrar. Pasá cuando quieras en horario de atención.",
  "Foto desde el mirador hacia la obra con grúa.", desde="2025-12")
P("Obras", "Lluvias y obra",
  "Cuando llueve fuerte no se hormigona. Este mes perdimos 4 días por lluvia y el cronograma ya los tiene en cuenta.",
  "Foto obra bajo la lluvia con lonas.", desde="2025-11", months={3, 4, 5, 10, 11})
P("Obras", "El equipo de la mañana",
  "7 de la mañana, charla de seguridad de 5 minutos y a trabajar. Así arranca cada día en la obra de Ribera Norte.",
  "Foto ronda de operarios con capataz (de espaldas).", desde="2025-10")
P("Obras", "Instalaciones que no se ven",
  "Cañerías de termofusión, cableado por cañería y tableros por unidad: lo que no se ve también se controla.",
  "Foto detalle cañería en losa antes de hormigonar.", desde="2026-02")
P("Obras", "96 pilotes bajo la torre 2",
  "En suelos ribereños la fundación es clave: la torre 2 se apoya en 96 pilotes de hormigón a 22 metros de profundidad.",
  "Infografía simple de pilotes bajo la torre.", desde="2025-12", red=LI3)
P("Obras", "Visitamos la obra con propietarios",
  "El sábado recorrimos la obra con 22 compradores de la torre 2. Gracias por venir y por las preguntas.",
  "Foto grupo con cascos en planta baja de la torre 2.", desde="2026-04")
P("Obras", "Ladrillos que aíslan",
  "Mampostería de bloques cerámicos con cámara de aire: mejor aislación térmica y acústica entre unidades.",
  "Foto pila de bloques cerámicos en obra.", desde="2026-08")
P("Obras", "Así se mide el avance",
  "Cada mes la Dirección de Proyecto certifica el avance de obra. Ese informe es el que te contamos acá.",
  "Foto plano con marcas de avance y casco sobre la mesa.", desde="2025-11", red=LI3)
P("Obras", "Ribera Sur: el cerco de obra",
  "Ya está el cerco de obra de Ribera Sur sobre la costanera, con la gráfica del proyecto. ¿Lo viste?",
  "Foto vallado con gráfica de Ribera Sur.", tags=SUR, desde="2026-06", hasta="2026-08")
P("Obras", "Ribera Sur: estudio de suelos",
  "Antes de los pilotes, el estudio de suelos: 8 perforaciones de 30 metros en el lote de Ribera Sur.",
  "Foto máquina de perforación en el lote.", tags=SUR, desde="2026-06", hasta="2026-08")
P("Obras", "Trabajo en altura",
  "Por encima del piso 6 todo trabajo en altura se hace con red perimetral y línea de vida. Sin excepciones.",
  "Foto red perimetral de seguridad en la torre 2.", desde="2026-06", red=LI3)
P("Obras", "Descargas temprano",
  "Para no cortar el tránsito, los camiones grandes descargan entre las 6 y las 8 de la mañana. Gracias, vecinos, por la paciencia.",
  "Foto camión al amanecer frente al obrador.", desde="2025-10")
P("Obras", "Prueba de carpinterías",
  "Antes de encargar las 400 aberturas de la torre 2 probamos dos muestras en obra: estanqueidad al agua y al viento.",
  "Foto prueba de ventana con manguera en obra.", desde="2026-07")
P("Obras", "Preguntas de compradores: ¿cuándo se ve mi piso?",
  "Si compraste en el piso 10 de la torre 2, la losa de tu piso está prevista para septiembre de 2026. Te avisamos cuando se hormigone.",
  "Placa con línea de tiempo de losas por piso.", desde="2026-05", hasta="2026-08", com="Paula: ok la fecha, es estimada.")
P("Obras", "Cuidado del arbolado",
  "Los 14 árboles del lote de la torre 2 se protegieron durante toda la obra. Los sauces de la orilla no se tocan.",
  "Foto árbol con protección de tablas en el obrador.", desde="2025-09")


# ======================================================================= POSTS · Institucional (LinkedIn)
P("Institucional", "Más de 20 años desarrollando en el norte",
  "Desde 2004 Grupo Ribera desarrolla viviendas en Tigre y Nordelta. 9 edificios entregados y más de 600 familias que viven en ellos.",
  "Collage de fachadas de edificios entregados.", red=LI3)
P("Institucional", "Nuestro equipo: Dirección de Proyecto",
  "Paula Iriarte dirige los proyectos del grupo desde 2015. Arquitecta, docente y fanática del río. Conocé al equipo.",
  "Retrato de Paula Iriarte en la oficina de Nordelta.", red=LI, com="Lorena: Paula aprobó la foto.")
P("Institucional", "Nuestro equipo: Comercial",
  "Martín Ocampo lidera el equipo comercial: 8 asesores que acompañan cada compra desde la primera visita hasta la escritura.",
  "Retrato de Martín Ocampo en el showroom.", red=LI)
P("Institucional", "Buscamos asesor/a comercial",
  "Sumamos un/a asesor/a comercial para el showroom de Ribera Norte. Experiencia en desarrollos en pozo. Postulaciones por LinkedIn.",
  "Placa «Sumate al equipo» con foto del showroom.", red=LI, desde="2025-08", hasta="2025-10")
P("Institucional", "Buscamos jefe/a de obra para zona sur",
  "Para el inicio de obra de nuestro nuevo desarrollo en zona sur buscamos jefe/a de obra con 10 años de experiencia.",
  "Placa «Sumate al equipo».", red=LI, desde="2026-03", hasta="2026-05")
P("Institucional", "Certificación de gestión de calidad",
  "Renovamos la certificación de nuestro sistema de gestión de calidad en proyecto y obra. Un trabajo de todo el equipo.",
  "Placa con texto y foto de equipo en oficina (sin logos de certificadoras).", red=LI, desde="2025-05", hasta="2025-07")
P("Institucional", "Construir con eficiencia energética",
  "Aberturas con DVH, aislación en fachadas y agua caliente con apoyo solar en espacios comunes: así reducimos el consumo de nuestros edificios.",
  "Infografía de eficiencia energética.", red=LI3)
P("Institucional", "Gestión de residuos de obra",
  "En la obra de la torre 2 separamos madera, metal y escombro. El 60 % de los residuos se reutiliza o se recicla.",
  "Foto contenedores separados en el obrador.", red=LI, desde="2025-12")
P("Institucional", "Capacitamos a nuestros operarios",
  "Este mes 40 operarios de la torre 2 completaron el curso de trabajo en altura. Gracias al equipo de Higiene y Seguridad.",
  "Foto aula de capacitación en el obrador.", red=LI, desde="2026-01")
P("Institucional", "Grupo Ribera en números 2025",
  "2025 en números: torre 1 100 % vendida, 72 unidades lanzadas en la torre 2, más de 40 vendidas en pozo y un nuevo desarrollo en camino.",
  "Placa con 4 números grandes.", red=LI3, desde="2026-01", hasta="2026-02",
  com="Lorena: «nuevo desarrollo en camino» sin decir dónde (todavía no es público).")
P("Institucional", "Por qué el río",
  "Todos nuestros desarrollos están frente al agua. No es casualidad: creemos que vivir cerca del río cambia la forma de vivir.",
  "Foto aérea Ribera Norte con el río.", red=LI3)
P("Institucional", "Aliados: Estudio Vértice 3D",
  "Los renders de Ribera Norte y de Ribera Sur los hace Estudio Vértice 3D, nuestros aliados en visualización desde 2022.",
  "Render destacado con crédito al estudio.", red=LI, desde="2025-09")
P("Institucional", "Trabajamos con escribanías y bancos de la zona",
  "Boletos, escrituras y créditos: trabajamos con escribanías y bancos de la zona para que cada compra sea simple.",
  "Foto firma de escritura (manos).", red=LI)
P("Institucional", "Posventa: estamos después de la entrega",
  "La posventa de Grupo Ribera atiende reclamos de las unidades entregadas durante 3 años. 412 consultas resueltas en 2025.",
  "Foto técnico de posventa en unidad de la torre 1.", red=LI3, desde="2026-02")
P("Institucional", "Reunión anual con propietarios",
  "Hicimos la reunión anual con los propietarios de la torre 1: rendición de la administración, mejoras del parque y lo que viene.",
  "Foto SUM con propietarios sentados (de espaldas).", red=LI3, desde="2025-04", hasta="2025-05")
P("Institucional", "Inversores: Ribera Sur en fideicomiso",
  "Ribera Sur se desarrolla bajo un fideicomiso al costo con administración de Grupo Ribera. Más información para inversores en nuestras oficinas.",
  "Placa institucional sobria con KV de Ribera Sur.", tags=SUR, red=LI, desde="2026-05",
  com="Sofía (Legales): revisar el texto con el fiduciario antes de publicar. Aprobado 12/5.")
P("Institucional", "Empleo local en Quilmes",
  "En la obra de Ribera Sur el 65 % del personal es de Quilmes, Bernal y Berazategui.",
  "Foto operarios en el obrador de Ribera Sur (de espaldas).", tags=SUR, red=LI3, desde="2026-08")
P("Institucional", "Mujeres en la construcción",
  "En el equipo técnico de Grupo Ribera, 6 de cada 10 profesionales son mujeres. Arquitectas, ingenieras y técnicas en obra.",
  "Foto equipo técnico en obra con cascos.", red=LI3)
P("Institucional", "Transparencia: informes de avance",
  "Cada comprador recibe un informe de avance certificado por mes. Es nuestra forma de rendir cuentas.",
  "Foto informe impreso con fotos de obra sobre escritorio.", red=LI, desde="2025-10")
P("Institucional", "Gracias a los proveedores",
  "Cerramos el año con más de 120 proveedores trabajando en nuestras obras. Gracias por construir con nosotros.",
  "Foto obra al atardecer con grúa.", red=LI, months={12})
P("Institucional", "Nuestras oficinas en Nordelta",
  "Nuestras oficinas de Nordelta atienden de lunes a viernes de 9 a 18 h. Ahí se firman los boletos y las escrituras.",
  "Foto recepción de las oficinas con logo Ribera.", red=LI3)
P("Institucional", "Charla en la facultad",
  "Paula Iriarte dio una charla sobre arquitectura ribereña para estudiantes de último año. Compartir lo aprendido también es construir.",
  "Foto aula con proyección (sin logos de la facultad).", red=LI, desde="2025-09", months={9, 10, 11, 4, 5})
P("Institucional", "Donamos materiales a una escuela de islas",
  "Donamos materiales sobrantes de obra para el nuevo muelle de una escuela de islas del Delta. Gracias al equipo de obra por armarlo.",
  "Foto muelle nuevo con docentes de la escuela (sin chicos).", red=LI3, desde="2026-02", hasta="2026-04")
P("Institucional", "Cómo elegimos un terreno",
  "Antes de comprar un lote miramos tres cosas: el río, la conectividad y el barrio. Así llegamos a Quilmes.",
  "Foto Paula y Martín recorriendo un lote con planos.", red=LI, desde="2026-05")


# ======================================================================= CARRUSELES
# Vivir en Ribera
C("Vivir en Ribera", "5 planes para un sábado en Ribera Norte",
  "Kayak, parrilla, parque, pileta y atardecer. Cinco planes sin salir de casa. Deslizá y elegí el tuyo 👉",
  "Carrusel 6 placas: portada tipográfica + 5 fotos de vecinos (con autorización), una actividad por placa.")
C("Vivir en Ribera", "Un día en Ribera Norte, hora por hora",
  "7:00 mate en el muelle. 9:00 primera reunión. 13:00 almuerzo en el balcón. 18:00 parque. 20:00 atardecer. Así es un martes cualquiera.",
  "Carrusel 6 placas con hora grande arriba y foto real de cada momento.")
C("Vivir en Ribera", "Guía de amenities de la torre 1",
  "SUM con parrilla, gimnasio, pileta, guardería de kayaks, bicicletero y lockers. Todo lo que comparten los vecinos de la torre 1, placa por placa.",
  "Carrusel 7 placas: foto de cada amenity + horario en la esquina.")
C("Vivir en Ribera", "Amenities de la torre 2",
  "Cowork en el piso 1, pileta climatizada y solárium en la terraza, muelle de kayaks y guardería náutica. Así van a ser los amenities de la torre 2.",
  "Carrusel 6 renders de Estudio Vértice 3D con leyenda «Imágenes ilustrativas, no contractuales» en cada placa.", desde="2025-08")
C("Vivir en Ribera", "Cómo reservar el SUM desde la app",
  "Propietarios de la torre 1: reservar el SUM lleva menos de un minuto. Te lo mostramos paso a paso.",
  "Carrusel 5 placas con capturas de la app de propietarios (datos de prueba) y flechas.")
C("Vivir en Ribera", "Reglamento de pileta en 5 placas",
  "Horarios, invitados, menores y uso de reposeras. El reglamento de la pileta de la torre 1, en simple.",
  "Carrusel 5 placas ilustradas, fondo celeste.", months={11, 12, 1})
C("Vivir en Ribera", "Fotos de los vecinos: verano",
  "Las fotos que nos mandaron los vecinos este verano. Gracias por etiquetarnos en #VivirEnRibera 📸",
  "Carrusel 8 fotos de vecinos (con autorización por DM), crédito en cada placa.", months={1, 2})
C("Vivir en Ribera", "Fotos de los vecinos: otoño",
  "Otoño en Ribera Norte, visto por quienes viven acá. Seguí etiquetándonos en #VivirEnRibera 🍂",
  "Carrusel 8 fotos de vecinos con crédito.", months={4, 5})
C("Vivir en Ribera", "Fotos de los vecinos: invierno",
  "Niebla, estufa y río plateado. El invierno de Ribera Norte en las fotos de los vecinos.",
  "Carrusel 8 fotos de vecinos con crédito.", months={7, 8})
C("Vivir en Ribera", "Fotos de los vecinos: primavera",
  "Volvieron el sol, los kayaks y las reposeras. Gracias por compartir la primavera con nosotros 🌼",
  "Carrusel 8 fotos de vecinos con crédito.", months={10, 11})
C("Vivir en Ribera", "Las mascotas de Ribera Norte",
  "Ramona, Toto, Lola, Pancho y Simón. Te presentamos a algunos de los vecinos más queridos de la torre 1 🐾",
  "Carrusel 6 fotos de mascotas de vecinos con su nombre y piso.")
C("Vivir en Ribera", "Plantas para un balcón frente al río",
  "Viento, sol norte y humedad: no cualquier planta aguanta un balcón ribereño. 6 especies que sí, recomendadas por la paisajista del parque.",
  "Carrusel 7 placas con foto de cada planta y cuidado básico.")
C("Vivir en Ribera", "Ideas para un balcón de 2 metros",
  "Mesa plegable, banco con guardado, huerta vertical. 5 ideas para aprovechar los 2 metros de balcón de Ribera Norte.",
  "Carrusel 6 fotos de balcones de vecinos (con autorización) + 1 placa de cierre.")
C("Vivir en Ribera", "Qué llevar para remar en el Delta",
  "Chaleco, agua, protector, celular en bolsa estanca y mirar la marea antes de salir. La checklist de los vecinos que reman.",
  "Carrusel 6 placas ilustradas, estilo checklist.", months=SUMMER | SPRING)
C("Vivir en Ribera", "Cómo es mudarse a Ribera Norte",
  "Turno de ascensor de servicio, alta en la app, llaves y bienvenida. Así acompañamos cada mudanza, paso a paso.",
  "Carrusel 6 placas numeradas con fotos del hall y del ascensor de servicio.", hasta="2025-12")
C("Vivir en Ribera", "Preguntas frecuentes de propietarios",
  "¿Puedo tener mascotas? ¿Cómo consulto las expensas? ¿Cuántos invitados al SUM? Las respuestas a lo que más nos preguntan los vecinos.",
  "Carrusel 7 placas pregunta/respuesta, fondo arena.")
C("Vivir en Ribera", "4 vecinos, 4 razones",
  "Silvia por el río, Mariano por el cowork, Ana y Diego por el parque, Jorge por la lancha. ¿Cuál sería la tuya?",
  "Carrusel 5 placas con retrato + cita corta (sesiones con autorización firmada).", desde="2025-09")
C("Vivir en Ribera", "El parque ribereño: de obra a jardín",
  "Así estaba el parque en 2023 y así está hoy. Dos años de paisajismo con especies nativas, deslizá para ver el antes y el después.",
  "Carrusel 6 placas antes/después en pantalla dividida.", desde="2025-03")
C("Vivir en Ribera", "Teletrabajo con río: 5 tips de vecinos",
  "Escritorio mirando al agua, pausa para caminar el sendero, auriculares para las lanchas de la tarde. Tips de vecinos que trabajan desde casa.",
  "Carrusel 6 fotos de escritorios de vecinos con vista.")
C("Vivir en Ribera", "Verano en Ribera Norte: agenda",
  "Pileta todos los días, cine al aire libre los viernes de enero y torneo de truco en el SUM. La agenda de verano de los vecinos.",
  "Carrusel 5 placas con fechas y fotos del verano anterior.", months={12, 1})
C("Vivir en Ribera", "Invierno bajo techo: 5 planes",
  "Gimnasio con ventanal, SUM con estufa, tarde de juegos en la sala de reuniones, sopa en el balcón cerrado y película. El invierno también se disfruta.",
  "Carrusel 6 placas con fotos de amenities en invierno.", months=WINTER)
C("Vivir en Ribera", "El cowork de la torre 2 por dentro",
  "18 puestos, 2 salas de reunión, 4 cabinas para llamadas y café de especialidad. Te mostramos cómo va a ser el cowork de la torre 2.",
  "Carrusel 6 renders del cowork. Leyenda «Imágenes ilustrativas, no contractuales».", desde="2025-09")
C("Vivir en Ribera", "Seguridad en Ribera Norte, cómo funciona",
  "Guardia 24 h, ingreso con app, cámaras en espacios comunes y protocolo para visitas y deliveries. Cómo cuidamos a los vecinos.",
  "Carrusel 5 placas ilustradas con íconos.")
C("Vivir en Ribera", "Lo que hay en planta baja",
  "Hall con doble altura, lockers para paquetes, bicicletero, sala de mascotas y salida directa al parque. La planta baja de la torre 1, recorrida.",
  "Carrusel 6 fotos de la planta baja con texto corto.")

# Producto
C("Producto", "Tipologías de la torre 2, una por una",
  "1 ambiente de 38 m², 2 ambientes de 54 m², 3 ambientes de 78 m² y esquinas de 86 m² (m² totales). Deslizá para ver las plantas.",
  "Carrusel 5 placas: plano de cada tipología + render. Superficies totales.", desde="2025-08",
  com="Martín (Comercial): siempre m² totales, nunca cubiertos.")
C("Producto", "Comprar en pozo en 5 pasos",
  "Visitás, elegís tu unidad, reservás, firmás el boleto y seguís la obra hasta la posesión. Así se compra en pozo con Grupo Ribera.",
  "Carrusel 6 placas numeradas con íconos.", desde="2025-08")
C("Producto", "Glosario del comprador",
  "Boleto, índice CAC, posesión, escritura, expensas. Las palabras que vas a escuchar cuando compres en pozo, explicadas en simple.",
  "Carrusel 6 placas tipo diccionario.", desde="2025-08", com="Sofía (Legales): revisado. Agregar «información orientativa» al pie.")
C("Producto", "Torre 1 y torre 2: qué cambia",
  "La torre 2 suma cowork, pileta climatizada y muelle de kayaks; las unidades crecen en balcón y en altura. Comparamos las dos, placa por placa.",
  "Carrusel 6 placas comparativas en dos columnas.", desde="2025-08")
C("Producto", "Las terminaciones de la torre 2",
  "Pisos de madera, aberturas de aluminio con DVH, griferías monocomando y placares completos. Te mostramos las muestras reales.",
  "Carrusel 6 fotos macro de muestras del showroom.", desde="2025-09")
C("Producto", "Recorrido por la unidad modelo",
  "Entrá con nosotros a la unidad modelo de 2 ambientes del showroom: living, cocina, dormitorio, baño y balcón.",
  "Carrusel 7 fotos de la unidad modelo, luz natural.", desde="2025-10")
C("Producto", "Cocheras: preguntas frecuentes",
  "¿Cuántas hay? ¿Se compran aparte? ¿Tienen carga eléctrica? Todo sobre las cocheras de la torre 2.",
  "Carrusel 5 placas pregunta/respuesta.", desde="2025-09")
C("Producto", "Guía de orientaciones",
  "Norte al río, este al parque, oeste al atardecer. Cada unidad de la torre 2 tiene su luz: te contamos cuál es cuál.",
  "Carrusel 5 placas con plano de planta tipo y flechas de orientación.", desde="2025-08")
C("Producto", "5 preguntas antes de comprar en pozo",
  "¿Quién construye? ¿Cómo se ajustan las cuotas? ¿Qué pasa si me atraso? ¿Cuándo es la posesión? ¿Qué incluye la unidad? Respondemos todo.",
  "Carrusel 6 placas pregunta/respuesta.", desde="2025-08", com="Sofía (Legales): ok, con la aclaración de fecha estimada.")
C("Producto", "Invertir en un 1 ambiente frente al río",
  "Demanda de alquiler todo el año, expensas bajas y amenities que suman valor. Por qué el 1 ambiente de la torre 2 es la elección de los inversores.",
  "Carrusel 5 placas con render del 1 ambiente y datos del barrio (sin rentabilidades).", desde="2025-09",
  com="Martín (Comercial): no poner rentabilidad estimada.")
C("Producto", "Torre 1: entrega inmediata",
  "Tres 3 ambientes en planta baja, terminados y listos para escriturar, con patio propio y salida al parque. Deslizá para conocerlos.",
  "Carrusel 4 placas: foto real de cada unidad + plano.", hasta="2025-06")
C("Producto", "Recorré el 3 ambientes de la torre 1",
  "Living de 6 metros, dormitorio en suite y patio propio con salida al parque. Uno de los últimos 3 ambientes de la torre 1, en fotos reales.",
  "Carrusel 7 fotos reales de la unidad PB C.", hasta="2025-07")
C("Producto", "La terraza de la torre 2",
  "Pileta climatizada, solárium, parrillas y vista 360° al Delta. La terraza es de todos los propietarios.",
  "Carrusel 5 renders de la terraza. Leyenda «Imágenes ilustrativas, no contractuales».", desde="2025-09")
C("Producto", "Qué unidades quedan en la torre 2",
  "Quedan unidades de 1 y 2 ambientes en pisos medios y altos, y las últimas con terraza en el piso 14. Te mostramos el mapa de disponibilidad.",
  "Carrusel 4 placas con corte de la torre y unidades disponibles en color (sin precios).", desde="2026-02",
  com="Martín (Comercial): actualizar el corte el mismo día de publicar.")
C("Producto", "La torre 2 en renders",
  "Fachada, hall, balcones y amenities. Así va a ser la torre 2 de Ribera Norte, en los renders de Estudio Vértice 3D.",
  "Carrusel 8 renders con leyenda «Imágenes ilustrativas, no contractuales».", desde="2025-08")
C("Producto", "Eficiencia energética en la torre 2",
  "DVH, aislación en fachadas, iluminación LED con sensores y agua caliente con apoyo solar en amenities. Gastás menos y el edificio también.",
  "Carrusel 6 placas infográficas.", desde="2025-09")
C("Producto", "La app de propietarios",
  "Avance de obra, cuotas, documentos y reservas de amenities: todo en la app de propietarios de Grupo Ribera.",
  "Carrusel 5 capturas de la app (datos de prueba) en mockup de celular.", desde="2025-10")
C("Producto", "Qué incluye tu unidad",
  "Cocina equipada, placares, aire acondicionado, losa radiante, DVH y cochera opcional. Lo que recibís el día de la posesión.",
  "Carrusel 6 placas con ícono y foto de cada ítem.", desde="2025-09")
C("Producto", "Ribera Sur: tipologías de 1 a 4 ambientes",
  "Desde 1 ambiente de 36 m² hasta 4 ambientes de 112 m² (m² totales), en dos edificios frente a la costanera. Deslizá para ver los planos.",
  "Carrusel 5 placas con plano + render por tipología.", tags=SUR, desde="2026-06",
  com="Martín (Comercial): m² totales y sin precios.")
C("Producto", "Ribera Sur: los dos edificios",
  "Edificio A, con 64 unidades mirando al río, y edificio B, con vista al parque interno. Así se organiza Ribera Sur.",
  "Carrusel 5 placas con implantación y renders. Leyenda «Imágenes ilustrativas, no contractuales».", tags=SUR, desde="2026-06")
C("Producto", "Ribera Sur: amenities frente al río",
  "Pileta, gimnasio, SUM con parrillas y deck sobre la costanera. Te mostramos los amenities de Ribera Sur, uno por uno.",
  "Carrusel 6 renders con leyenda «Imágenes ilustrativas, no contractuales».", tags=SUR, desde="2026-06")
C("Producto", "Ribera Sur: cómo comprar en pozo",
  "Reserva, boleto, anticipo y cuotas en pesos ajustadas por CAC. El camino para comprar en Ribera Sur, en 5 pasos.",
  "Carrusel 6 placas numeradas.", tags=SUR, desde="2026-06")
C("Producto", "Ribera Sur: lo que más preguntan en la sala",
  "¿Cuándo empieza la obra? ¿Hay cocheras? ¿Se puede pagar en pesos? Las 6 preguntas que más escuchamos en la sala de ventas.",
  "Carrusel 7 placas pregunta/respuesta.", tags=SUR, desde="2026-06")
C("Producto", "Ribera Sur: un domingo en la sala",
  "Familias recorriendo el modelo, chicos con la maqueta y mate en el deck. Así es un domingo en la sala de Ribera Sur.",
  "Carrusel 7 fotos de visitantes en la sala (de espaldas o con autorización).", tags=SUR, desde="2026-06")
C("Producto", "Ribera Sur: la vista piso por piso",
  "Piso 3, piso 5, piso 8: así cambia la vista a la costanera en el edificio A. Fotos con dron a la altura de cada piso.",
  "Carrusel 4 placas: portada + 3 fotos de dron con número de piso. Sello «Foto real».", tags=SUR, desde="2026-07")
C("Producto", "Ribera Sur: terminaciones",
  "Porcelanato símil madera, aberturas con DVH, cocina con mesada de cuarzo y losa radiante. Las muestras, en detalle.",
  "Carrusel 6 fotos macro de muestras de la sala.", tags=SUR, desde="2026-07")
C("Producto", "Ribera Norte y Ribera Sur, mismo ADN",
  "Frente al río, con amenities pensados para vivir el agua y la misma forma de construir. Dos proyectos, una forma de hacer.",
  "Carrusel 5 placas en pantalla dividida Norte/Sur.", tags="#GrupoRibera #RiberaNorte #RiberaSur", desde="2026-06")

# Barrio
C("Barrio", "6 planes en Tigre para este finde",
  "Puerto de Frutos, lancha a las islas, museo, regatas, parrilla junto al río y atardecer en el Paseo Victorica. Guardalo 📌",
  "Carrusel 7 placas con foto y distancia desde Ribera Norte.")
C("Barrio", "Guía del Delta para recién llegados",
  "Lancha colectiva, horarios, mareas y las islas más cercanas. Todo lo que tenés que saber si te mudaste a Tigre.",
  "Carrusel 7 placas ilustradas con mapa simple.")
C("Barrio", "5 lugares para comer junto al río",
  "Bodegón La Lancha, Café Sauce, la parrilla de Don Ceferino, Pizzería del Puerto y Heladería Delta Norte. Las recomendaciones de los vecinos.",
  "Carrusel 6 fotos de platos y fachadas, con distancia en cuadras.", com="Lorena: ok, son todos de la zona y nos dieron permiso para las fotos.")
C("Barrio", "Cómo moverse desde Ribera Norte",
  "Tren a Retiro en 55 minutos, lancha al Delta en 5, Panamericana en 12. Las opciones para ir y volver, una por una.",
  "Carrusel 5 placas con íconos y tiempos.")
C("Barrio", "Calendario de regatas",
  "Las fechas de regatas de esta temporada en el río Luján. Desde el parque ribereño se ven las largadas.",
  "Carrusel 4 placas con fechas (fuente: clubes de la zona) y fotos de archivo.", months={3, 4, 9, 10})
C("Barrio", "Las islas más cercanas en lancha",
  "Cuatro destinos a menos de 40 minutos de la estación fluvial: recreos, senderos y un almacén de isla. Guardalo para el próximo domingo.",
  "Carrusel 5 fotos de islas con tiempo de viaje.")
C("Barrio", "Remo para principiantes en Tigre",
  "Clubes con escuelita, cuánto cuesta empezar y qué necesitás. La guía para animarte a remar el río Luján.",
  "Carrusel 6 placas con fotos de botes y texto corto (sin escudos de clubes).")
C("Barrio", "Tigre con chicos: 6 planes",
  "Granja educativa, paseo en lancha, plaza del puerto, bici por el sendero, museo naval y helado en la costanera.",
  "Carrusel 7 placas con fotos de actividades (sin caras de chicos).")
C("Barrio", "Tigre de noche",
  "Cena junto al río, teatro, cervecería en el puerto y caminata por la costanera iluminada. Tigre no se apaga a las 19.",
  "Carrusel 5 fotos nocturnas.")
C("Barrio", "Ferias del barrio",
  "Mercado de productores los sábados, feria de artesanos los domingos y feria de vecinos cada tres meses en el parque. Agendalas.",
  "Carrusel 4 placas con día, horario y foto.")
C("Barrio", "El sendero costero en 4 km",
  "Desde la torre 1 hasta el puerto por el sendero costero: los 6 puntos que no te podés perder.",
  "Carrusel 7 placas con mapa del recorrido y fotos de cada punto.")
C("Barrio", "Tigre en fotos de archivo",
  "El puerto en 1920, los recreos de las islas, el viejo club de remo. Un poco de la historia del lugar donde vivimos.",
  "Carrusel 6 fotos de archivo en blanco y negro (dominio público) con año.")
C("Barrio", "Delta en otoño: 5 paseos",
  "Hojas amarillas, río quieto y menos gente. Cinco paseos para hacer en mayo antes de que llegue el frío.",
  "Carrusel 6 fotos de otoño en el Delta.", months={4, 5})
C("Barrio", "Quilmes en 6 planes",
  "Costanera, ciclovía, cervecerías, la peatonal, el club de pesca y el atardecer sobre el río. Zona sur, desde adentro.",
  "Carrusel 7 placas con fotos y distancia a Ribera Sur.", tags=SUR, desde="2026-06")
C("Barrio", "Cómo llegar a Ribera Sur",
  "Tren a Constitución en 25 minutos, autopista a 10 y colectivos que paran en la costanera. Todas las formas de llegar a la sala.",
  "Carrusel 5 placas con mapa y tiempos.", tags=SUR, desde="2026-05")
C("Barrio", "La costanera de Quilmes de punta a punta",
  "7 km de costanera: el muelle de pescadores, los clubes náuticos, el parque y Ribera Sur en el medio.",
  "Carrusel 6 fotos de la costanera con mapa de ubicación.", tags=SUR, desde="2026-06")
C("Barrio", "Zona sur con chicos: 5 planes",
  "Plaza de la costanera, bici, pesca en el muelle, granja y helado. Planes para hacer en familia a minutos de Ribera Sur.",
  "Carrusel 6 placas con fotos de actividades (sin caras de chicos).", tags=SUR, desde="2026-07")

# Obras (the monthly progress carousels are DATED)
C("Obras", "Cómo se construye un edificio en 8 etapas",
  "Cerco, pilotes, platea, estructura, mampostería, instalaciones, terminaciones y entrega. Así vamos a contar la torre 2, etapa por etapa.",
  "Carrusel 9 placas ilustradas, una por etapa.", desde="2025-05")
C("Obras", "Glosario de obra",
  "Pilote, platea, encofrado, losa, hormigonado. Las palabras de los informes de avance, explicadas en simple.",
  "Carrusel 6 placas tipo diccionario con foto de obra.", desde="2025-08")
C("Obras", "Las máquinas de la obra",
  "Piloteadora, retroexcavadora, mixer, bomba de hormigón y grúa torre. Te presentamos a las protagonistas de la torre 2.",
  "Carrusel 6 fotos de máquinas en obra.", desde="2025-11")
C("Obras", "Un día en la obra",
  "Charla de seguridad a las 7, hormigonado a las 9, almuerzo a las 12, control de calidad a las 15. Un día en la torre 2.",
  "Carrusel 6 fotos con hora.", desde="2025-10")
C("Obras", "Los oficios de la torre 2",
  "Armadores, encofradores, albañiles, electricistas, plomeros. 140 personas trabajan hoy en la obra. Les ponemos cara.",
  "Carrusel 6 retratos de operarios con casco (con autorización).", desde="2026-02", red=LI3)
C("Obras", "Cómo controlamos la calidad",
  "Probetas de hormigón, control de armaduras, ensayos de estanqueidad y auditoría externa. Lo que no se ve también se mide.",
  "Carrusel 6 placas con fotos técnicas.", desde="2025-10", red=LI3)
C("Obras", "Seguridad e higiene en 6 placas",
  "Capacitación, elementos de protección, redes perimetrales, orden y limpieza, señalización y simulacros. Así cuidamos a quienes construyen.",
  "Carrusel 6 placas con fotos de obra.", desde="2025-09", red=LI3)
C("Obras", "Del render a la obra",
  "El render de la fachada y la foto de hoy, uno al lado del otro. Cada mes la torre 2 se parece más a la imagen que te mostramos.",
  "Carrusel 4 placas render vs. foto real en pantalla dividida.", desde="2026-06")
C("Obras", "Así se construyó la torre 1",
  "De la platea a la entrega de llaves en diciembre de 2024: la torre 1 en 8 fotos de archivo.",
  "Carrusel 8 fotos de archivo con fecha.", hasta="2025-07")
C("Obras", "Preguntas de compradores sobre la obra",
  "¿Cuándo se hormigona mi piso? ¿Se puede visitar? ¿Qué pasa si llueve? Respondemos lo que más nos preguntan los compradores de la torre 2.",
  "Carrusel 6 placas pregunta/respuesta.", desde="2025-12")
C("Obras", "Visita de propietarios a la obra",
  "El sábado recorrimos la torre 2 con compradores: casco, chaleco y muchas preguntas. Algunas fotos de la visita.",
  "Carrusel 7 fotos de la visita (de espaldas o con autorización).", desde="2026-01")
C("Obras", "Cuidado ambiental en obra",
  "Barreras de sedimentos, separación de residuos, control de ruido y riego para el polvo. La obra convive con el río.",
  "Carrusel 5 fotos de medidas ambientales.", desde="2025-09")
C("Obras", "Ribera Sur: cómo empieza una obra",
  "Cerco, obrador, estudio de suelos y replanteo. Los primeros pasos de la obra de Ribera Sur, explicados.",
  "Carrusel 6 placas ilustradas + fotos del lote.", tags=SUR, desde="2026-06")
C("Obras", "Ribera Sur: el lote antes de la obra",
  "Así está hoy el lote de Ribera Sur sobre la costanera de Quilmes. Guardá estas fotos: en dos años no lo vas a reconocer.",
  "Carrusel 5 fotos del lote vacío desde el dron y desde la costanera.", tags=SUR, desde="2026-05", hasta="2026-07")

# Institucional (LinkedIn)
C("Institucional", "20 años de Grupo Ribera en 8 hitos",
  "2004 primer edificio en Tigre, 2012 llegamos a Nordelta, 2024 entregamos la torre 1 de Ribera Norte. 20 años de historia en 8 placas.",
  "Carrusel 9 placas, línea de tiempo con fotos de archivo.", red=LI3)
C("Institucional", "Nuestros 9 edificios",
  "Nueve edificios entregados, más de 600 familias. Un repaso por todo lo que construimos frente al agua.",
  "Carrusel 10 placas con foto de fachada, año y cantidad de unidades.", red=LI3)
C("Institucional", "Del terreno a la escritura",
  "Elegir el lote, diseñar, aprobar, construir, entregar y escriturar. Cómo trabajamos en cada desarrollo.",
  "Carrusel 7 placas numeradas con íconos.", red=LI3)
C("Institucional", "El equipo detrás de Ribera Norte",
  "Proyecto, obra, comercial, legales y posventa. Las personas que hacen posible la torre 2.",
  "Carrusel 6 retratos del equipo con nombre y rol.", red=LI3, desde="2025-08")
C("Institucional", "5 compromisos de sustentabilidad",
  "Eficiencia energética, gestión de residuos, especies nativas, empleo local y cuidado del río. Cinco compromisos que medimos todos los años.",
  "Carrusel 6 placas con ícono y dato por compromiso.", red=LI3)
C("Institucional", "Posventa: cómo hacer un reclamo",
  "Desde la app o por mail, con fotos, y con respuesta en 48 h hábiles. Así funciona la posventa para propietarios de la torre 1.",
  "Carrusel 5 placas paso a paso.", red=LI3)
C("Institucional", "Resultados 2025",
  "Torre 1 vendida, torre 2 con las fundaciones terminadas y más de 40 unidades vendidas, 140 puestos de trabajo en obra y un nuevo desarrollo en preparación.",
  "Carrusel 6 placas con un número grande por placa.", red=LI, desde="2026-01", hasta="2026-03",
  com="Lorena: no nombrar Quilmes todavía.")
C("Institucional", "Fideicomiso al costo, cómo funciona",
  "Quién aporta, quién administra, cómo se ajustan las cuotas y qué recibís al final. El esquema de Ribera Sur, explicado.",
  "Carrusel 6 placas con esquema simple.", tags=SUR, red=LI3, desde="2026-05",
  com="Sofía (Legales): agregar «La presente información no constituye oferta» en la última placa.")
C("Institucional", "Por qué Quilmes",
  "Río, conectividad y un barrio con identidad. Las tres razones por las que Grupo Ribera eligió la costanera de Quilmes para su primer desarrollo en zona sur.",
  "Carrusel 5 placas con fotos de la costanera y del lote.", tags=SUR, red=LI3, desde="2026-05")
C("Institucional", "Mujeres en obra: 4 historias",
  "Carolina, jefa de obra. Valeria, técnica en higiene y seguridad. Romina, arquitecta. Juli, armadora. Cuatro historias de la torre 2.",
  "Carrusel 5 retratos en obra con cita (con autorización).", red=LI3, desde="2025-10")
C("Institucional", "Proveedores locales: 5 historias",
  "Un corralón de San Fernando, una carpintería de Tigre, un taller de herrería de Escobar. Los proveedores que construyen con nosotros.",
  "Carrusel 6 fotos de talleres (sin marcas visibles).", red=LI, desde="2025-11")
C("Institucional", "Lo que aprendimos entregando la torre 1",
  "64 entregas en 6 semanas, un protocolo de posventa nuevo y la app de propietarios. Lo que aprendimos y lo que cambiamos para la torre 2.",
  "Carrusel 6 placas con fotos de la entrega de llaves.", red=LI, hasta="2025-12")
C("Institucional", "Capacitaciones en obra 2025",
  "1.200 horas de capacitación, 85 operarios capacitados y 0 accidentes con días perdidos. El año en números.",
  "Carrusel 5 placas con un número por placa.", red=LI, desde="2025-12", hasta="2026-02",
  com="Lorena: Paula confirmó los números el 10/12.")
C("Institucional", "Arquitectura ribereña: 5 decisiones de diseño",
  "Planta baja elevada, balcones profundos, ventilación cruzada, especies nativas y vistas sin obstáculos. Cómo se diseña frente al río.",
  "Carrusel 6 placas con croquis y fotos.", red=LI3)
C("Institucional", "Trabajar en Grupo Ribera",
  "Equipos chicos, proyectos largos y mucha obra. Qué buscamos en las personas que se suman y cómo es trabajar con nosotros.",
  "Carrusel 5 fotos del equipo en oficina y en obra.", red=LI)


# ======================================================================= HISTORIAS (sets de 3)
H("Vivir en Ribera", "Encuesta: ¿mate o café en el balcón?",
  "¿Cómo arrancás la mañana frente al río? 🧉☕",
  "Set de 3: 1) foto balcón al amanecer 2) sticker encuesta «Mate / Café» 3) resultado + repost de un vecino.")
H("Vivir en Ribera", "Caja de preguntas: vivir en Ribera Norte",
  "Preguntales a los vecinos cómo es vivir acá. Esta semana responde Silvia, del 6° B.",
  "Set de 3: 1) caja de preguntas 2) y 3) respuestas en video selfie de Silvia (texto en pantalla).")
H("Vivir en Ribera", "Reposts de vecinos",
  "Las historias en las que nos etiquetaron esta semana 💛",
  "Set de 3 reposts de vecinos (con permiso), sticker #VivirEnRibera.")
H("Vivir en Ribera", "Agenda del SUM",
  "Lo que viene en el SUM: torneo de truco, clase de yoga y reunión de consorcio.",
  "Set de 3: 1) agenda semanal 2) foto SUM 3) sticker «Recordarme».")
H("Vivir en Ribera", "Recordatorio: reservas de parrilla",
  "¿Asado el finde? Las parrillas del SUM se reservan por la app hasta el jueves.",
  "Set de 3: 1) foto parrilla 2) captura app 3) sticker cuenta regresiva al jueves.")
H("Vivir en Ribera", "Pileta: horario de temporada",
  "La pileta de la torre 1 abre todos los días de 9 a 21 h. Recordá llevar el carnet de pileta 🏊",
  "Set de 3: 1) foto pileta 2) horario 3) reglamento resumido.", months={12, 1, 2})
H("Vivir en Ribera", "Atardecer en vivo desde el muelle",
  "18:52 en el muelle de Ribera Norte. Sin filtro.",
  "Set de 3 videos cortos del atardecer, con hora en pantalla.")
H("Vivir en Ribera", "Quiz: ¿cuántos kayaks entran en la guardería?",
  "Adiviná: ¿cuántos kayaks entran en la guardería de la torre 2?",
  "Set de 3: 1) render guardería 2) sticker quiz (12 / 20 / 30) 3) respuesta: 20.", desde="2025-08")
H("Vivir en Ribera", "Un día de lluvia en Ribera Norte",
  "Lluvia, río gris y mate adentro. ¿Qué hacés vos un día así?",
  "Set de 3: 1) video lluvia sobre el río 2) sticker pregunta 3) respuestas.", months={3, 4, 5, 6, 7, 8})
H("Vivir en Ribera", "Mascotas del mes",
  "Esta semana conocemos a Toto, el labrador del 2° A, que nada mejor que todos 🐕",
  "Set de 3 fotos de Toto (con permiso del vecino), sticker corazón.")
H("Vivir en Ribera", "Encuesta: ¿qué amenity usás más?",
  "Vecinos de la torre 1: ¿qué amenity usan más?",
  "Set de 3: 1) encuesta SUM / Gimnasio 2) encuesta Pileta / Muelle 3) resultados.")
H("Vivir en Ribera", "Detrás de escena: sesión de fotos con vecinos",
  "Así hicimos las fotos de «Lo que dicen los vecinos». Gracias por prestarnos sus casas 🙌",
  "Set de 3 behind the scenes de la sesión.", desde="2025-06")
H("Vivir en Ribera", "Cine en el parque",
  "Este viernes: cine al aire libre en el parque. Llevá reposera y abrigo.",
  "Set de 3: 1) flyer 2) foto del año anterior 3) sticker «Voy».", months={1, 2, 11, 12})
H("Vivir en Ribera", "Encuesta: ¿pileta o río?",
  "Verano en Ribera Norte: ¿pileta o kayak? 🏊🛶",
  "Set de 3: 1) foto pileta 2) foto kayak 3) encuesta y resultados.", months=SUMMER)

H("Producto", "Showroom abierto hoy",
  "Hoy el showroom de Ribera Norte abre de 10 a 18 h. Vení a ver la unidad modelo y la obra desde el mirador.",
  "Set de 3: 1) video entrada showroom 2) unidad modelo 3) sticker ubicación.", desde="2025-08")
H("Producto", "Tipología de la semana",
  "Esta semana: el 2 ambientes con balcón al río de la torre 2. Deslizá y pedí el plano por DM.",
  "Set de 3: 1) render 2) plano 3) sticker «Pedí el plano» (respuesta por DM).", desde="2025-08")
H("Producto", "Preguntas frecuentes torre 2",
  "Las preguntas que más nos hacen por DM sobre la torre 2, respondidas.",
  "Set de 3 placas pregunta/respuesta: cuotas en pesos, posesión estimada, cocheras.", desde="2025-08",
  com="Sofía (Legales): «posesión estimada», siempre.")
H("Producto", "Encuesta: ¿qué tipología buscás?",
  "Si buscaras en la torre 2, ¿qué tipología elegirías?",
  "Set de 3: 1) encuesta 1 amb / 2 amb 2) encuesta 3 amb / esquina 3) link a WhatsApp.", desde="2025-08")
H("Producto", "Cuenta regresiva: precio de preventa",
  "Quedan pocos días con precio de preventa en la torre 2. Consultá antes del 30/9.",
  "Set de 3: 1) sticker cuenta regresiva al 30/9 2) render fachada 3) link a WhatsApp.", desde="2025-09", hasta="2025-09")
H("Producto", "La torre 1 en 15 segundos",
  "Últimas unidades con entrega inmediata en la torre 1. Pasá a verlas.",
  "Set de 3 videos cortos de la unidad PB B y del parque.", hasta="2025-06")
H("Producto", "Muestras de terminaciones",
  "Tocá, mirá, compará: las muestras de pisos, griferías y aberturas de la torre 2 están en el showroom.",
  "Set de 3 videos macro de muestras.", desde="2025-09")
H("Producto", "La vista real desde tu piso",
  "¿Querés ver la vista real desde la altura de tu unidad? Pedinos el video de dron por DM.",
  "Set de 3: 1) video dron piso 6 2) piso 10 3) piso 13 con sticker «Pedí el tuyo».", desde="2025-08")
H("Producto", "Ribera Sur: vení a la sala",
  "La sala de ventas de Ribera Sur abre de martes a domingo de 11 a 19 h, frente a la costanera.",
  "Set de 3: 1) video llegada a la sala 2) departamento modelo 3) sticker ubicación.", desde="2026-06")
H("Producto", "Ribera Sur: encuesta de tipologías",
  "Ribera Sur: ¿qué tipología te gustaría conocer en detalle?",
  "Set de 3: encuesta 1-2 amb / 3-4 amb, resultado y plano de la más votada.", desde="2026-06")
H("Producto", "Ribera Sur: preguntas de la semana",
  "Respondemos las preguntas que nos dejaron en la caja sobre Ribera Sur.",
  "Set de 3 placas pregunta/respuesta.", desde="2026-06")
H("Producto", "Ribera Sur: la sala también abre los lunes",
  "Desde septiembre la sala de Ribera Sur abre los lunes de 14 a 19 h.",
  "Set de 3: 1) foto sala 2) horario nuevo 3) sticker «Recordarme».", desde="2026-09", hasta="2026-10")
H("Producto", "La unidad modelo en 45 segundos",
  "Te llevamos por la unidad modelo de la torre 2 en 45 segundos.",
  "Set de 3 videos del recorrido: living, cocina, dormitorio.", desde="2025-10")
H("Producto", "Ribera Sur: el 4 ambientes por dentro",
  "Así es el 4 ambientes de Ribera Sur, con dos balcones. Pedí el plano por DM.",
  "Set de 3: 1) render living 2) plano 3) render balcón al río.", desde="2026-07")

H("Obras", "Detrás de escena de la obra",
  "Hoy fuimos a la obra de la torre 2 con la jefa de obra. Esto es lo que vimos.",
  "Set de 3 videos cortos de obra (operarios de espaldas, con casco).", desde="2025-08")
H("Obras", "Encuesta: ¿qué querés ver de la obra?",
  "Compradores: ¿qué parte de la obra quieren ver en el próximo informe?",
  "Set de 3: encuesta estructura / instalaciones, resultado y adelanto.", desde="2025-10")
H("Obras", "Hoy hormigonamos",
  "Hoy se hormigona una losa de la torre 2. Seguinos en vivo desde la obra 🏗️",
  "Set de 3 videos: llegada del mixer, bomba, losa terminada.", desde="2026-01")
H("Obras", "La grúa, desde arriba",
  "Subimos con el gruista a la cabina de la grúa torre. Vista al Delta desde 48 metros.",
  "Set de 3 videos desde la cabina (filmados por el gruista, con arnés).", desde="2026-01")
H("Obras", "Preguntale a la jefa de obra",
  "Dejá tu pregunta para la Ing. Carolina Duarte. Responde el jueves.",
  "Set de 3: caja de preguntas + 2 respuestas en video.", desde="2025-11")
H("Obras", "Así llegan los pilotes",
  "Mirá cómo se perforan y hormigonan los pilotes de la torre 2: 22 metros bajo tierra.",
  "Set de 3 videos de la piloteadora.", desde="2025-10", hasta="2025-11")
H("Obras", "Antes y después del mes",
  "Así estaba la obra el mes pasado y así está hoy. Deslizá 👉",
  "Set de 3: 1) foto mes anterior 2) foto hoy 3) sticker «¿Notaste la diferencia?».", desde="2025-11")
H("Obras", "Visita de propietarios en stories",
  "Recorrimos la obra con compradores de la torre 2. Gracias por venir 🙌",
  "Set de 3 fotos de la visita (de espaldas o con autorización).", desde="2026-02")
H("Obras", "Ribera Sur: la obra en stories",
  "Así arranca la obra de Ribera Sur sobre la costanera de Quilmes.",
  "Set de 3 videos del lote: cerco, obrador y perforadora.", desde="2026-06")
H("Obras", "Ribera Sur: quiz de obra",
  "¿Cuántas perforaciones tuvo el estudio de suelos de Ribera Sur?",
  "Set de 3: quiz (4 / 8 / 12), respuesta 8, foto de la perforadora.", desde="2026-07")
H("Obras", "El mirador del showroom",
  "Desde el mirador del showroom se ve la obra sin casco. Pasá cuando quieras.",
  "Set de 3: video panorámico desde el mirador.", desde="2025-12")
H("Obras", "Un minuto con el capataz",
  "Raúl lleva 30 años en obra. Le preguntamos qué es lo que más le gusta de la torre 2.",
  "Set de 3: video entrevista corta con subtítulos.", desde="2026-03")

H("Barrio", "Alerta de crecida",
  "Hoy se espera crecida del río por sudestada. Vecinos: no dejen kayaks en el muelle.",
  "Set de 3: 1) aviso 2) altura prevista (fuente: servicio de hidrografía) 3) recomendaciones.", months={4, 5, 6, 7, 8, 9, 10})
H("Barrio", "Plan de finde en Tigre",
  "Nuestra recomendación para este finde: lancha a las islas y almuerzo en un recreo.",
  "Set de 3 fotos del plan + sticker ubicación de la estación fluvial.")
H("Barrio", "Encuesta: ¿lancha o bici?",
  "Para el domingo: ¿lancha al Delta o bici por el sendero costero?",
  "Set de 3: encuesta, resultado y foto del plan ganador.")
H("Barrio", "Recomendación de vecinos",
  "Le preguntamos a los vecinos su lugar favorito del barrio. Ganó la heladería de la costanera 🍦",
  "Set de 3: pregunta, respuestas, foto del lugar.")
H("Barrio", "Feria de productores este sábado",
  "Este sábado hay feria de productores del Delta a 8 cuadras. Miel, quesos y verduras de las islas.",
  "Set de 3 fotos de la feria + sticker ubicación.")
H("Barrio", "Regatas en vivo",
  "Hoy hay regatas en el río Luján. Las vemos desde el parque.",
  "Set de 3 videos de la largada desde el parque ribereño.", months={3, 4, 5, 9, 10, 11})
H("Barrio", "Tigre en otoño, en vivo",
  "Caminamos el barrio y las hojas amarillas no nos dejaron de sorprender.",
  "Set de 3 videos de calles arboladas.", months={4, 5})
H("Barrio", "Quilmes: planes del finde",
  "Este finde en la costanera de Quilmes: feria, bici y atardecer. Y la sala de Ribera Sur abierta.",
  "Set de 3 fotos de la costanera + sticker ubicación de la sala.", desde="2026-06")
H("Barrio", "Encuesta zona sur: ¿costanera o peatonal?",
  "Vecinos de zona sur: ¿plan de costanera o de peatonal?",
  "Set de 3: encuesta, resultado y foto.", desde="2026-07")
H("Barrio", "La lancha colectiva, por dentro",
  "Subimos a la lancha colectiva desde la estación fluvial. 20 minutos y estás en otro mundo.",
  "Set de 3 videos desde la lancha.")
H("Barrio", "El Delta en invierno, en vivo",
  "Niebla de la mañana sobre el río. Así amaneció hoy Tigre.",
  "Set de 3 videos de niebla sobre el río.", months=WINTER)

H("Institucional", "Un día en las oficinas de Nordelta",
  "Así es un día en las oficinas de Grupo Ribera: reuniones de proyecto, firmas y mucho café.",
  "Set de 3 videos cortos del equipo trabajando.")
H("Institucional", "Buscamos asesor/a comercial (stories)",
  "Estamos buscando asesor/a comercial para el showroom de Ribera Norte. Postulate por LinkedIn.",
  "Set de 3: placa búsqueda, foto showroom, link a LinkedIn.", desde="2025-08", hasta="2025-10")
H("Institucional", "Charla de Paula en la facultad",
  "Paula Iriarte habló de arquitectura ribereña con estudiantes de último año. Algunas imágenes.",
  "Set de 3 fotos de la charla.", desde="2025-09", months={9, 10, 11, 4, 5})
H("Institucional", "Posventa desde la app",
  "Propietarios de la torre 1: los reclamos de posventa se cargan en la app, con fotos.",
  "Set de 3 capturas de la app paso a paso.")
H("Institucional", "Quiz: ¿cuántos edificios entregamos?",
  "¿Cuántos edificios entregó Grupo Ribera desde 2004?",
  "Set de 3: quiz (5 / 9 / 12), respuesta 9, collage de fachadas.")
H("Institucional", "Grupo Ribera en zona sur",
  "Por primera vez construimos en zona sur. Te contamos por qué elegimos Quilmes.",
  "Set de 3: video corto de Paula en el lote, foto aérea, sticker link a la landing.", desde="2026-06")


# ======================================================================= CONTENT OF EACH YEAR (2025 only / 2026 only)
# 2025: first year of torre 1 lived in, last units, torre 2 before the launch
P("Vivir en Ribera", "Primer verano en la torre 1",
  "Primer verano con la torre 1 habitada: pileta abierta, parque verde y el río lleno de lanchas. Gracias, vecinos, por estrenarlo con nosotros. ☀️",
  "Foto pileta de la torre 1 con vecinos (de espaldas) y el río de fondo.", months={1, 2}, hasta="2025-03")
P("Vivir en Ribera", "Bienvenida a los vecinos de enero",
  "Este mes se mudaron 9 familias más a la torre 1. Bienvenidos: el muelle los espera. 📦",
  "Foto hall con cajas de mudanza y carrito, sin caras.", hasta="2025-02")
P("Vivir en Ribera", "Primera asamblea de propietarios",
  "Se hizo la primera asamblea de la torre 1: reglamento de amenities, horarios de la pileta y el plan de la huerta. Gracias a los 48 propietarios que vinieron.",
  "Foto SUM con sillas ocupadas, de espaldas.", hasta="2025-04")
P("Vivir en Ribera", "La app de propietarios ya funciona",
  "Expensas, reservas del SUM y avisos del consorcio: la app de propietarios de la torre 1 ya está en marcha. Bajala desde el link del mail.",
  "Mockup de celular con la pantalla de inicio de la app.", hasta="2025-05")
P("Vivir en Ribera", "Los primeros tomates de la huerta",
  "La huerta de la torre 1 dio su primera cosecha: tomates, albahaca y zapallitos. Repartieron entre los 14 vecinos que la cuidan. 🍅",
  "Foto canasta con verduras en el cantero.", months={1, 2, 3}, hasta="2025-04")
P("Vivir en Ribera", "Los primeros kayaks en la guardería",
  "Ya hay 11 kayaks y 3 tablas en la guardería de la torre 1. ¿El tuyo cuándo llega? 🛶",
  "Foto guardería con kayaks de colores en los racks.", hasta="2025-06")
P("Vivir en Ribera", "Primer cumpleaños en el SUM",
  "Globos, torta y río: el primer cumpleaños de 15 que se festejó en el SUM de la torre 1. ¡Feliz cumple, Martina! 🎉",
  "Foto SUM decorado, sin caras.", hasta="2025-06")
P("Vivir en Ribera", "61 familias ya viven acá",
  "61 familias ya viven en la torre 1. Seis meses después de la entrega, Ribera Norte es un barrio. Gracias por elegirnos.",
  "Foto aérea de la torre 1 al atardecer con luces encendidas.", desde="2025-05", hasta="2025-07")
P("Producto", "Torre 1: escriturá y mudate",
  "Las últimas unidades de la torre 1 se escrituran en el momento: firmás y te mudás. Coordiná tu visita en el showroom.",
  "Foto llaves sobre la mesada de una unidad terminada.", hasta="2025-06", com="Martín (Comercial): ok, sin precios.")
P("Producto", "Se viene la torre 2",
  "Estamos preparando la segunda torre de Ribera Norte. Si querés enterarte antes que nadie, anotate en la lista de espera (link en la bio).",
  "Foto del lote de la torre 2 desde el balcón de la torre 1, con el río.", desde="2025-03", hasta="2025-06",
  com="Lorena: sin render todavía. Solo la foto del lote.")
P("Producto", "Lista de espera de la torre 2",
  "Ya hay más de 300 personas en la lista de espera de la torre 2. Los propietarios de la torre 1 tienen prioridad. ¿Te anotaste?",
  "Placa con el número 300 sobre foto del río.", desde="2025-05", hasta="2025-07",
  com="Martín (Comercial): dato del CRM al 20/5: 312. Ok «más de 300».")
P("Producto", "Torre 1: unidad terminada abierta el sábado",
  "Este sábado abrimos una de las últimas unidades de la torre 1 para que la recorras: 3 ambientes en planta baja con patio propio. De 10 a 14 h.",
  "Foto patio de la unidad PB B con plantas.", hasta="2025-06")
P("Barrio", "Verano 2025 en el Delta",
  "Lancha, recreos y picnic en las islas. La agenda de verano del Delta arranca en enero. ¿Ya elegiste tu isla?",
  "Foto lancha colectiva llena en verano.", months={1, 2}, hasta="2025-02")
P("Barrio", "Carnaval en Tigre",
  "Comparsas en la costanera y murga en las plazas: Tigre festeja el carnaval el 3 y 4 de marzo. 🎭",
  "Foto murga en la costanera (de lejos).", months={2, 3}, hasta="2025-03")
P("Barrio", "Semana Santa en el Delta",
  "Fin de semana largo de Semana Santa: el Delta se llena de lanchas. Si salís a remar, mirá el pronóstico de mareas.",
  "Foto río con lanchas y kayaks.", months={4}, hasta="2025-04")
P("Barrio", "Vacaciones de invierno en Tigre",
  "Vacaciones de invierno: paseos en lancha, museo naval y la granja educativa de las islas. Planes con chicos a minutos de Ribera Norte.",
  "Foto familia en lancha con abrigo (de espaldas).", months={7}, hasta="2025-07")
P("Barrio", "Nuevo tramo de la ciclovía costera",
  "El municipio abrió un nuevo tramo de la ciclovía costera: ahora se puede ir en bici desde Ribera Norte hasta el puerto sin bajar a la calle.",
  "Foto ciclovía nueva con señalización.", desde="2025-03", hasta="2025-08")
P("Barrio", "Regata de otoño",
  "Este domingo se corre la regata de otoño en el río Luján. Desde el parque ribereño se ve la llegada.",
  "Foto botes de 8 remeros en la llegada.", months={4, 5}, hasta="2025-05")
P("Institucional", "Balance 2024: entregamos la torre 1",
  "2024 fue el año de la torre 1: 64 unidades, 10 pisos y la entrega de llaves en diciembre. Gracias a cada familia y a cada persona que la construyó.",
  "Foto de la entrega de llaves en el hall, diciembre 2024.", red=LI3, hasta="2025-02")
P("Institucional", "Grupo Ribera en Expo Vivienda Norte",
  "Estamos en Expo Vivienda Norte con Ribera Norte. Pasá por el stand 14 a conocer la torre 1 y lo que se viene.",
  "Foto del stand con maqueta de la torre 1.", red=LI, desde="2025-04", hasta="2025-05")
P("Institucional", "Posventa: los primeros seis meses",
  "En los primeros seis meses de la torre 1 resolvimos 180 consultas de posventa, el 92 % dentro del plazo. Seguimos mejorando.",
  "Placa con los dos números sobre foto del hall.", red=LI3, desde="2025-06", hasta="2025-08")
P("Obras", "Torre 1: así quedó el hall",
  "El hall de doble altura de la torre 1, terminado: piso de piedra, madera y una ventana de 6 metros al parque.",
  "Foto hall terminado con luz natural.", hasta="2025-04")
P("Obras", "Antes de la primera pala",
  "Estudio de suelos, proyecto ejecutivo y permisos: antes de que se vea una máquina, la torre 2 ya lleva meses de trabajo. Te contamos en qué estamos.",
  "Placa con línea de tiempo de los trabajos previos.", desde="2025-03", hasta="2025-07")
P("Obras", "El cartel de obra de la torre 2",
  "Nuevo cartel frontal de la torre 2 sobre la calle, con la identidad de Ribera Norte. ¿Ya lo viste?",
  "Foto del cartel de obra con el vallado nuevo.", desde="2025-08", hasta="2025-10")

H("Vivir en Ribera", "Encuesta: ¿qué amenity sumarías?",
  "Vecinos de la torre 1: ¿qué amenity les gustaría que tenga la torre 2?",
  "Set de 3: encuesta cowork / pileta climatizada, encuesta muelle / gimnasio, resultados.", hasta="2025-05")
H("Vivir en Ribera", "Primer verano: la pileta en vivo",
  "Así está hoy la pileta de la torre 1. 32 °C y el río al lado. ☀️",
  "Set de 3 videos cortos de la pileta.", months={1, 2}, hasta="2025-02")
H("Producto", "Lista de espera de la torre 2 (stories)",
  "¿Querés enterarte primero de la torre 2? Anotate en la lista de espera. 👆",
  "Set de 3: foto del lote, placa «Lista de espera», sticker link.", desde="2025-04", hasta="2025-07")
H("Producto", "Unidad terminada de la torre 1 en vivo",
  "Recorremos en vivo una de las últimas unidades de la torre 1: 3 ambientes con patio.",
  "Set de 3 videos de la unidad PB C.", hasta="2025-06")
H("Producto", "Caja de preguntas: entrega inmediata",
  "¿Tenés dudas sobre las unidades con entrega inmediata de la torre 1? Preguntanos.",
  "Set de 3: caja de preguntas + 2 respuestas.", hasta="2025-06")
H("Barrio", "Carnaval en Tigre (stories)",
  "Hoy hay corso en la costanera de Tigre. ¿Vas? 🎭",
  "Set de 3: video de la murga, sticker encuesta «Voy / Lo miro desde casa», ubicación.", months={2, 3}, hasta="2025-03")
H("Barrio", "Vacaciones de invierno: planes",
  "Tres planes para las vacaciones de invierno en Tigre, a minutos de casa.",
  "Set de 3 fotos con un plan por historia.", months={7}, hasta="2025-07")
H("Obras", "Detrás de escena: jornada de dron",
  "Hoy fotografiamos las vistas reales de la torre 2 con dron. Spoiler: desde el piso 13 se ve todo el Delta. 🚁",
  "Set de 3 videos del dron despegando y de la pantalla del piloto.", desde="2025-06", hasta="2025-07")
H("Producto", "Encuesta: ¿te imaginás en la torre 2?",
  "Si la torre 2 estuviera lista hoy, ¿te mudarías?",
  "Set de 3: foto del lote con el río, encuesta «Sí / Lo pienso», sticker lista de espera.", desde="2025-05", hasta="2025-07")
H("Vivir en Ribera", "Quiz: ¿cuántos árboles tiene el parque?",
  "¿Cuántos árboles y arbustos nativos tiene el parque de Ribera Norte?",
  "Set de 3: quiz (120 / 320 / 500), respuesta 320, foto del parque.", hasta="2025-12")
H("Vivir en Ribera", "Feria de vecinos en vivo",
  "Hoy hay feria de usados en el parque de la torre 1. Pasen hasta las 18 h.",
  "Set de 3 videos de la feria.", hasta="2025-12")

# 2026: torre 2 rising, Ribera Sur on sale and under construction
P("Vivir en Ribera", "Verano 2026 en el parque",
  "Segundo verano en Ribera Norte: pileta, huerta a full y la grúa de la torre 2 de fondo. Este año, más vecinos que nunca. ☀️",
  "Foto parque con reposeras y la grúa de la torre 2 a lo lejos.", months={1, 2}, desde="2026-01")
P("Vivir en Ribera", "Vecinos dos veces",
  "18 propietarios de la torre 1 compraron también en la torre 2: para un hijo, para invertir o para mudarse más arriba. Vecinos dos veces. 🧡",
  "Foto de dos llaveros con los logos de las dos torres.", desde="2026-01", com="Martín (Comercial): 18 al 31/12, confirmado.")
P("Vivir en Ribera", "Yoga en el parque",
  "Martes y jueves a las 8, clase de yoga en el parque con una vecina profesora. Llevá tu mat. 🧘",
  "Foto clase de yoga en el pasto con el río.", desde="2026-02", months={2, 3, 4, 10, 11})
P("Vivir en Ribera", "Torneo de truco en el SUM",
  "Arranca el torneo de truco de la torre 1: 16 parejas, mate libre y una copa que hizo un vecino carpintero. 🃏",
  "Foto mesa con cartas y mate en el SUM.", desde="2026-04", months={4, 5, 6, 7, 8})
P("Vivir en Ribera", "Nueva plaza de juegos en el parque",
  "Los chicos de la torre 1 ya tienen su plaza: juegos de madera, arenero y sombra de sauces. La votaron los vecinos en asamblea.",
  "Foto plaza de juegos nueva, sin chicos.", desde="2026-03", hasta="2026-06")
P("Vivir en Ribera", "La huerta, segundo otoño",
  "Segundo otoño de la huerta: acelga, rúcula y habas. Ya son 22 los vecinos que la cuidan. 🌱",
  "Foto canteros con verduras de hoja.", desde="2026-04", months={4, 5})
P("Vivir en Ribera", "Cine en el parque, segunda temporada",
  "Vuelve el cine en el parque: viernes de enero y febrero, 21 h, con pantalla inflable. La película la eligen los vecinos.",
  "Foto pantalla inflable en el parque al anochecer.", desde="2026-01", months={1, 2})
P("Vivir en Ribera", "Lo que dicen los vecinos: Jorge, 2° B",
  "«Vuelvo de la oficina en lancha y bajo enfrente de casa.» Jorge vive en la torre 1 desde 2024 y trabaja en San Isidro.",
  "Retrato de Jorge en el muelle con la lancha colectiva de fondo (con autorización).", desde="2026-02")
P("Vivir en Ribera", "Lo que dicen los compradores: Clara, torre 2",
  "«Compré en pozo y vengo a ver la obra todos los meses desde el mirador.» Clara compró un 2 ambientes en el piso 11 de la torre 2.",
  "Retrato de Clara en el mirador del showroom con la torre de fondo (con autorización).", desde="2026-05")
P("Vivir en Ribera", "Club de kayak de vecinos",
  "Los vecinos armaron un club de kayak: salidas los sábados a las 9 y una travesía por mes. Ya son 25 socios. 🛶",
  "Foto 6 kayaks saliendo del muelle.", desde="2026-03", months=SUMMER | SPRING | AUTUMN)
P("Vivir en Ribera", "El parque cumple un año",
  "Hace un año terminamos el parque ribereño. Hoy los ceibos están el doble de altos y los vecinos lo usan todos los días. 🌳",
  "Foto comparación del parque en enero 2025 y hoy.", desde="2026-01", hasta="2026-02")
P("Vivir en Ribera", "Colecta de abrigo de los vecinos",
  "Los vecinos de la torre 1 juntaron 140 prendas de abrigo para una escuela de islas. Las llevamos en lancha el sábado. 🧥",
  "Foto bolsas de ropa en el muelle listas para cargar.", desde="2026-06", months={6, 7})
P("Vivir en Ribera", "Mate en el muelle, versión invierno",
  "Mismo muelle, mismo mate, 6 °C. Los vecinos más fieles del río no faltan ni en julio. 🧉",
  "Foto vecino abrigado en el muelle con niebla.", desde="2026-06", months=WINTER)
P("Producto", "Torre 2: quedan 25 unidades",
  "Quedan 25 unidades en la torre 2: de 1 a 3 ambientes, entre el 2° y el 14° piso. Se compran en pozo, con cuotas en pesos.",
  "Corte de la torre con las unidades disponibles marcadas (sin precios).", desde="2026-02", hasta="2026-04",
  com="Martín (Comercial): ok al 31/1. Actualizar si cambia antes de publicar.")
P("Producto", "Torre 2: el 2 ambientes, el más elegido",
  "De las 47 unidades vendidas de la torre 2, 26 son de 2 ambientes. Balcón de 2 metros, cocina integrada y vista al río.",
  "Render 2 ambientes con balcón. Leyenda «Imágenes ilustrativas, no contractuales».", desde="2026-03", hasta="2026-05")
P("Producto", "Torre 2: comprá viendo tu piso",
  "La estructura de la torre 2 ya pasó el 7° piso: si comprás hoy, podés ver tu losa hormigonada desde el mirador del showroom.",
  "Foto de la torre en obra desde el mirador.", desde="2026-07")
P("Producto", "Ribera Sur: buscá tu unidad por vista",
  "En la landing de Ribera Sur podés filtrar las 120 unidades por vista, piso y ambientes. Encontrá la tuya (link en la bio).",
  "Captura del buscador de unidades en mockup de celular.", tags=SUR, desde="2026-06")
P("Producto", "Ribera Sur: 1 ambiente desde 36 m²",
  "El 1 ambiente de Ribera Sur tiene desde 36 m² totales, con balcón. Para tu primer departamento o para invertir en zona sur.",
  "Render 1 ambiente. Leyenda «Imágenes ilustrativas, no contractuales».", tags=SUR, desde="2026-06",
  com="Martín (Comercial): «desde 36 m² totales», ok.")
P("Producto", "Ribera Sur: 3 ambientes con vista al parque",
  "En el edificio B, los 3 ambientes miran al parque interno: más silencio, más verde y la costanera a 50 metros.",
  "Render 3 ambientes con vista al parque interno. Leyenda legal.", tags=SUR, desde="2026-07")
P("Producto", "Ribera Sur: el deck sobre la costanera",
  "Un deck de madera de 40 metros, con reposeras y parrillas, mirando al río. El amenity más pedido en la sala.",
  "Render del deck al atardecer. Leyenda «Imágenes ilustrativas, no contractuales».", tags=SUR, desde="2026-07")
P("Producto", "Ribera Sur: turnos online para la sala",
  "Sacá turno para la sala de Ribera Sur desde la landing y te esperamos con tu unidad preseleccionada.",
  "Captura de la agenda de turnos en mockup de celular.", tags=SUR, desde="2026-06")
P("Producto", "Showroom de Ribera Norte: horario de otoño",
  "Desde marzo el showroom de Ribera Norte atiende de lunes a sábado de 10 a 18 h y los domingos con turno.",
  "Foto del showroom con la torre en obra de fondo.", desde="2026-03", hasta="2026-05")
P("Barrio", "Verano 2026 en el Delta",
  "Este verano hay lanchas nocturnas a las islas los sábados. Un plan nuevo para las noches de calor. 🌙",
  "Foto lancha iluminada de noche.", months={1, 2}, desde="2026-01")
P("Barrio", "Carnaval 2026 en Tigre",
  "El 16 y 17 de febrero hay carnaval en la costanera de Tigre, con comparsas de todo el partido. 🎭",
  "Foto comparsa con trajes de colores (de lejos).", months={2}, desde="2026-02")
P("Barrio", "Regatas de otoño 2026",
  "Temporada de regatas en el río Luján: este año se suman botes de clubes de todo el país. Calendario en las historias.",
  "Foto largada de regata desde el parque.", months={4, 5}, desde="2026-04")
P("Barrio", "Vacaciones de invierno 2026 en Tigre",
  "Vacaciones de invierno: este año vuelve el festival de títeres de las islas. Lancha, títeres y chocolate caliente.",
  "Foto teatro de títeres al aire libre en una isla.", months={7}, desde="2026-07")
P("Barrio", "Quilmes: la feria de la costanera",
  "Los domingos la costanera de Quilmes tiene feria de artesanos y productores. Pasá y de paso conocé la sala de Ribera Sur.",
  "Foto puestos de feria en la costanera.", tags=SUR, desde="2026-06")
P("Barrio", "Quilmes: remo en la costanera",
  "En la costanera de Quilmes hay clubes de remo con más de 100 años de historia y escuelita para principiantes.",
  "Foto botes de remo en la rampa de un club (sin escudos).", tags=SUR, desde="2026-07")
P("Barrio", "Bernal: la peatonal y sus cafés",
  "A 10 minutos de Ribera Sur, la peatonal de Bernal: cafés de barrio, librerías y la estación de tren de 1880.",
  "Foto peatonal de Bernal con mesas en la vereda.", tags=SUR, desde="2026-08")
P("Barrio", "Quilmes: la reserva natural costera",
  "Senderos, juncales y más de 150 especies de aves: la reserva natural costera queda a 15 minutos de Ribera Sur.",
  "Foto sendero entre juncos con garza.", tags=SUR, desde="2026-09")
P("Institucional", "Dos obras en marcha",
  "Por primera vez Grupo Ribera tiene dos obras en marcha al mismo tiempo: la torre 2 en Tigre y Ribera Sur en Quilmes. 190 personas trabajan en ellas.",
  "Pantalla dividida con las dos obras desde el dron.", red=LI3, desde="2026-07")
P("Institucional", "Nuevo equipo de obra en Quilmes",
  "Sumamos un equipo de obra para Ribera Sur: jefe de obra, dos técnicos y una responsable de higiene y seguridad. Bienvenidos.",
  "Foto del equipo con cascos en el obrador de Quilmes.", red=LI, desde="2026-06", hasta="2026-08")
P("Institucional", "Paula Iriarte en el Congreso de Desarrollo Urbano",
  "Paula Iriarte presentó el caso Ribera Norte en el Congreso de Desarrollo Urbano Sustentable: cómo diseñar frente al río sin darle la espalda.",
  "Foto de Paula en el escenario (sin logos del evento).", red=LI, desde="2026-05", hasta="2026-07")
P("Institucional", "Pasantías en obra",
  "Abrimos 4 pasantías para estudiantes de arquitectura e ingeniería en las obras de la torre 2 y Ribera Sur. Postulaciones por LinkedIn.",
  "Placa «Pasantías 2026» con foto de obra.", red=LI, desde="2026-03", hasta="2026-05")
P("Institucional", "Un año sin accidentes con días perdidos",
  "Un año de obra en la torre 2 sin accidentes con días perdidos. Gracias a cada persona que se pone el casco y el arnés todos los días.",
  "Foto del equipo de obra en la losa con la grúa de fondo.", red=LI3, desde="2026-10", hasta="2026-11",
  com="Lorena: Paula confirma el dato al 30/9.")
P("Obras", "La mampostería por dentro",
  "Ya se ven las paredes: así quedan los ambientes de la torre 2 cuando llega la mampostería. Este es un 2 ambientes del 2° piso.",
  "Foto interior con paredes de bloque y vano de ventana al río.", desde="2026-06")
P("Obras", "Llegaron las primeras ventanas",
  "Llegaron las primeras carpinterías de la torre 2: aluminio con DVH, fabricadas en San Fernando. Se colocan desde el 1° piso.",
  "Foto ventanas embaladas en el acopio y operario colocando una.", desde="2026-09")
P("Obras", "Así se coloca la fachada",
  "Andamio, anclajes y placas de revestimiento: la fachada de la torre 2 empieza a tomar la forma del render.",
  "Foto operarios en andamio colocando revestimiento.", desde="2026-10")
P("Obras", "Ribera Sur: el obrador por dentro",
  "Oficina técnica, pañol, comedor y vestuarios para 60 personas: así es el obrador de Ribera Sur, frente a la costanera.",
  "Foto del obrador de Ribera Sur con la costanera de fondo.", tags=SUR, desde="2026-07")

H("Vivir en Ribera", "Verano 2026: pileta en vivo",
  "Así está la pileta de la torre 1 hoy. ¿Quién viene? 🏊",
  "Set de 3 videos de la pileta con vecinos de espaldas.", months={1, 2}, desde="2026-01")
H("Vivir en Ribera", "Yoga en el parque (stories)",
  "Clase de yoga en el parque, hoy a las 8. Llevá tu mat.",
  "Set de 3: video de la clase, sticker horario, foto del parque.", desde="2026-02", months={2, 3, 4, 10, 11})
H("Vivir en Ribera", "Torneo de truco en vivo",
  "Final del torneo de truco en el SUM. ¿Quién gana? 🃏",
  "Set de 3: encuesta con las dos parejas finalistas, video de la mano final, foto con la copa.", desde="2026-04", months={4, 5, 6, 7, 8})
H("Barrio", "Vacaciones de invierno 2026",
  "Festival de títeres en las islas: horarios de lanchas y funciones. 🎭",
  "Set de 3 placas con horarios y foto del festival.", months={7}, desde="2026-07")
H("Producto", "Showroom: quedan 25 unidades",
  "Quedan 25 unidades en la torre 2. Pasá por el showroom y te mostramos cuáles.",
  "Set de 3: corte de la torre, unidad modelo, sticker ubicación.", desde="2026-02", hasta="2026-04")
H("Obras", "Torre 2 en vivo: losa del mes",
  "Hoy se hormigona otra losa de la torre 2. Seguinos desde arriba. 🏗️",
  "Set de 3 videos desde la losa (filmados con arnés y casco).", desde="2026-02")
H("Obras", "La vista desde la obra hoy",
  "Subimos a la última losa de la torre 2. Esta es la vista que van a tener los compradores de ese piso.",
  "Set de 3 videos panorámicos desde la losa más alta.", desde="2026-07")
H("Producto", "Ribera Sur: sacá turno para la sala",
  "Sacá turno para la sala de Ribera Sur en 30 segundos. 👆",
  "Set de 3: video de la sala, captura de la agenda, sticker link.", desde="2026-06")
H("Obras", "Ribera Sur: detrás de escena del video de obra",
  "Así filmamos el video mensual de avance de Ribera Sur: dron, casco y mucho viento de la costanera.",
  "Set de 3 videos de backstage del rodaje.", desde="2026-07")
H("Barrio", "Quilmes: atardecer en vivo",
  "Atardecer en la costanera de Quilmes, desde la sala de Ribera Sur. 🌅",
  "Set de 3 videos del atardecer con hora en pantalla.", desde="2026-06")
H("Producto", "Encuesta: ¿Norte o Sur?",
  "Si tuvieras que elegir: ¿Ribera Norte en Tigre o Ribera Sur en Quilmes?",
  "Set de 3: encuesta, resultados y placa con las dos landings.", desde="2026-06")
H("Obras", "Ribera Sur: preguntas sobre la obra",
  "¿Qué querés saber de la obra de Ribera Sur? Responde el jefe de obra.",
  "Set de 3: caja de preguntas + 2 respuestas en video.", desde="2026-08")

C("Obras", "Torre 2: un año de obra en 10 fotos",
  "Octubre de 2025: primeros pilotes. Octubre de 2026: 11 pisos y la fachada en marcha. Un año de obra de la torre 2, foto por foto.",
  "Carrusel 10 fotos, una por mes, mismo encuadre desde el mirador.", desde="2026-10")
C("Producto", "Ribera Sur: 6 meses de preventa",
  "Abril: landing y sala. Mayo: preventa. Junio: arranca la obra. Septiembre: 2 ambientes agotados en el edificio A. Seis meses de Ribera Sur.",
  "Carrusel 6 placas con un hito por placa y foto.", tags=SUR, desde="2026-10")
C("Producto", "Lo que preguntan los compradores de la torre 2",
  "¿Puedo cambiar terminaciones? ¿Cuándo se escritura? ¿Cómo se actualiza la cuota? Respondemos lo que más nos preguntan este año.",
  "Carrusel 6 placas pregunta/respuesta.", desde="2026-02", com="Sofía (Legales): ok, revisado.")
C("Producto", "Ribera Sur: quiénes ya eligieron la costanera",
  "Una pareja de Bernal, un inversor de Lanús, una familia que vuelve a Quilmes. Los compradores de Ribera Sur, en primera persona.",
  "Carrusel 5 retratos con cita corta (con autorización).", tags=SUR, desde="2026-08")
C("Producto", "Del boleto a la posesión",
  "Boleto, cuotas, informes de avance, preentrega y posesión. Qué pasa en cada etapa después de comprar en pozo.",
  "Carrusel 6 placas numeradas con línea de tiempo.", desde="2026-03", com="Sofía (Legales): «posesión estimada», ok.")
C("Vivir en Ribera", "Ribera Norte desde el agua",
  "Las fotos que sacan los vecinos desde el kayak: la torre 1, el parque y la torre 2 creciendo. Gracias por compartirlas. 🛶",
  "Carrusel 7 fotos de vecinos desde el río con crédito.", desde="2026-01")
C("Vivir en Ribera", "Lo mejor del verano 2026",
  "Cine en el parque, la huerta, el club de kayak y muchos atardeceres. El verano de Ribera Norte en 8 fotos.",
  "Carrusel 8 fotos de vecinos y amenities.", desde="2026-03", hasta="2026-04")
C("Barrio", "Quilmes: 5 cafés cerca de la sala",
  "Para el antes o el después de la visita: cinco cafés de barrio a menos de 10 minutos de la sala de Ribera Sur.",
  "Carrusel 6 fotos de cafés (con permiso de los locales) y distancia.", tags=SUR, desde="2026-07")
C("Obras", "Torre 2: seis meses de losas",
  "De la planta baja en enero al 7° piso en junio: así creció la torre 2 en seis meses.",
  "Carrusel 6 fotos de la torre desde el mismo punto, una por mes.", desde="2026-07", hasta="2026-09")
C("Institucional", "2026, el año de las dos riberas",
  "La torre 2 llega a la mitad de su altura y Ribera Sur arranca su obra. Lo que estamos construyendo este año, en 6 placas.",
  "Carrusel 6 placas con fotos de las dos obras.", red=LI3, desde="2026-09")


# ======================================================================= DATED
# Monthly construction progress (carousel, certified by Dirección de Proyecto) + Ribera Sur progress video from June 2026
# + calendar dates with a different copy each year. One dated item per day.
DATED = []
OB = TAGS["Obras"]
FE = "#GrupoRibera #RiberaNorte"
FE_S = "#GrupoRibera #RiberaNorte #RiberaSur"
NOTA_AV = "Fotos de la visita de obra mensual con Paula Iriarte. Porcentajes del certificado de avance de Dirección de Proyecto."
NOTA_RS = ("Video de avance de obra: se publica en el feed como reel y cuenta como pieza del abono (acuerdo del 11/3/2026, "
           "propuesta v3).")


def _d(fecha, f, p, tema, copy, visual, tags="", **kw):
    DATED.append(dict(fecha=fecha, f=f, p=p, tema=tema, copy=copy, visual=visual, tags=tags, **kw))


def AV(fecha, tema, copy, visual, **kw):
    kw.setdefault("nota", NOTA_AV)
    kw.setdefault("ocasion", "Informe mensual de avance de obra (torre 2)")
    kw.setdefault("que", "Carrusel con las fotos de la visita de obra y el avance certificado: " + tema.split(": ", 1)[-1] + ".")
    _d(fecha, "C", "Obras", tema, copy, visual, tags=OB, **kw)


AV((2025, 1, 14), "Avance de obra enero: terminamos el parque de la torre 1",
   "Plantamos los últimos 40 ceibos y sauces criollos y quedó listo el sendero costero. Con esto cerramos la obra de la torre 1. "
   "Lo que viene: la torre 2. 👉",
   "Carrusel 6 fotos: parque terminado, sendero, plantines, cuadrilla de paisajismo, vista aérea y placa «Próximo: torre 2».",
   nota="Fotos de Rocío en la recorrida del 9/1. Primer informe del año.",
   ocasion="Informe mensual de obra (cierre de la torre 1)")
AV((2025, 2, 13), "Avance de obra febrero: estudio de suelos de la torre 2",
   "Arrancó el estudio de suelos del lote de la torre 2: 6 perforaciones de 30 metros para definir las fundaciones. "
   "Lo hace un laboratorio independiente.",
   "Carrusel 5 fotos: perforadora, muestras de suelo en cajas, técnico tomando notas, lote desde el río, placa resumen.")
AV((2025, 3, 13), "Avance de obra marzo: proyecto ejecutivo de la torre 2",
   "Mientras esperamos el permiso de obra, el equipo de Paula Iriarte cierra el proyecto ejecutivo: estructura, instalaciones y "
   "detalles de fachada. 300 planos para 72 unidades.",
   "Carrusel 5 placas: Paula en la mesa de planos, detalle de fachada, corte del edificio, maqueta de estudio, placa resumen.",
   com="Lorena: Paula aprobó las fotos.")
AV((2025, 4, 10), "Avance de obra abril: limpieza del lote",
   "Empezamos a preparar el lote de la torre 2: limpieza, nivelación y protección de los árboles que se quedan. "
   "Los sauces de la orilla no se tocan.",
   "Carrusel 5 fotos: lote antes, máquina nivelando, árboles protegidos, cuadrilla, placa resumen.")
AV((2025, 5, 15), "Avance de obra mayo: cerco y obrador de la torre 2",
   "Ya está el cerco perimetral y el obrador de la torre 2: oficina técnica, pañol, vestuarios y comedor. "
   "En julio lo vestimos con la nueva gráfica.",
   "Carrusel 6 fotos: cerco, contenedores del obrador, cartel de seguridad, oficina técnica, vista desde el showroom, placa resumen.")
AV((2025, 6, 12), "Avance de obra junio: replanteo de la torre 2",
   "Topógrafos en el lote: marcamos en el terreno los ejes de la torre 2 y la posición de cada pilote. "
   "Y a fin de mes, jornada de dron para fotografiar las vistas reales de los pisos 5, 9 y 13.",
   "Carrusel 5 fotos: topógrafo con estación total, estacas con cinta, plano de replanteo, dron despegando, placa resumen.")
AV((2025, 7, 10), "Avance de obra julio: el vallado con la identidad de Ribera Norte",
   "Nuevo vallado sobre la calle con la identidad de Ribera Norte, y movimiento de suelos en el lote. "
   "Si pasás por la esquina, sacale una foto y etiquetanos. 📸",
   "Carrusel 5 fotos: vallado nuevo de día, detalle de la gráfica, retroexcavadora, camiones, placa resumen.",
   com="Martín (Comercial): ok, no menciona fechas de preventa.")
AV((2025, 8, 14), "Avance de obra agosto: pilote de prueba",
   "Hicimos el pilote de prueba de la torre 2: 22 metros de profundidad y un ensayo de carga para confirmar el cálculo de las "
   "fundaciones. Resultado: aprobado ✅",
   "Carrusel 6 fotos: piloteadora, armadura del pilote bajando, hormigonado, ensayo de carga, ingenieros con planilla, placa resumen.")
AV((2025, 9, 11), "Avance de obra septiembre: todo listo para arrancar",
   "Terminamos el movimiento de suelos y llegaron los equipos para los pilotes. En octubre empieza formalmente la obra de la "
   "torre 2.",
   "Carrusel 5 fotos: lote nivelado, equipos llegando, acopio de hierro, obrador, placa «Octubre: inicio de obra».")
AV((2025, 10, 16), "Avance de obra octubre: inicio de obra y primeros pilotes",
   "Arrancó la obra de la torre 2 🏗️ Ya hicimos 38 de los 96 pilotes. Avance certificado: 4 %.",
   "Carrusel 6 fotos: acto simbólico con el equipo, piloteadora trabajando, armaduras, hormigonado, vista aérea, placa 4 %.",
   com="Paula (Proyecto): ok el 4 %, es el certificado de octubre.")
AV((2025, 11, 13), "Avance de obra noviembre: 96 pilotes y llegó la grúa",
   "Terminamos los 96 pilotes y montamos la grúa torre: 48 metros de altura. Empezamos la excavación para la platea. "
   "Avance certificado: 7 %.",
   "Carrusel 6 fotos: último pilote, grúa montándose, grúa terminada al atardecer, excavación, vista aérea, placa 7 %.")
AV((2025, 12, 11), "Avance de obra diciembre: hormigonamos la platea",
   "Hormigonamos la platea de fundación de la torre 2: 820 m³ de hormigón en dos jornadas. Avance certificado: 11 %.",
   "Carrusel 7 fotos: armadura de platea, fila de mixers, bombeo, platea terminada, equipo festejando, vista aérea, placa 11 %.")
AV((2026, 1, 15), "Avance de obra enero: losa de planta baja",
   "Primera losa de la torre 2: hormigonamos la planta baja. Desde ahora, una losa cada tres o cuatro semanas. "
   "Avance certificado: 14 %.",
   "Carrusel 6 fotos: encofrado, armadura, hormigonado, losa terminada, grúa, placa 14 %.")
AV((2026, 2, 12), "Avance de obra febrero: losa del 1° piso",
   "Losa del 1° piso hormigonada: es el piso del cowork y de las primeras unidades de 1 ambiente. Avance certificado: 17 %.",
   "Carrusel 6 fotos: columnas de PB, encofrado del 1°, hormigonado, vista desde el showroom, operario, placa 17 %.")
AV((2026, 3, 12), "Avance de obra marzo: losas del 2° y 3° piso",
   "Dos losas en un mes: hormigonamos el 2° y el 3° piso de la torre 2. Ya se empieza a ver la altura. Avance certificado: 21 %.",
   "Carrusel 7 fotos: torre desde el río, losa del 3°, armadores, bomba, vista del río desde el 3°, comparación con febrero, placa 21 %.")
AV((2026, 4, 16), "Avance de obra abril: losa del 4° piso",
   "Losa del 4° piso terminada. Desde acá arrancan los 3 ambientes de la torre 2. Avance certificado: 24 %.",
   "Carrusel 6 fotos: losa del 4°, columnas, encofradores, vista desde la grúa, operario con arnés, placa 24 %.")
AV((2026, 5, 14), "Avance de obra mayo: losas del 5° y 6° piso",
   "Hormigonamos el 5° y el 6° piso y empezó la mampostería en planta baja. Desde el 5° la vista al río ya no tiene obstáculos. "
   "Avance certificado: 28 %.",
   "Carrusel 7 fotos: vista al río desde el 5°, losa del 6°, bloques cerámicos, albañiles, red perimetral, torre desde el río, placa 28 %.")
AV((2026, 6, 11), "Avance de obra junio: losa del 7° piso",
   "Losa del 7° piso hormigonada: la torre 2 ya está a mitad de altura. Mampostería hasta el 2° piso. Avance certificado: 31 %.",
   "Carrusel 6 fotos: torre con la grúa, losa del 7°, mampostería, render vs. foto, operarios, placa 31 %.")
AV((2026, 7, 16), "Avance de obra julio: losa del 8° piso",
   "Losa del 8° piso terminada y probamos las primeras muestras de carpinterías. Avance certificado: 34 %.",
   "Carrusel 6 fotos: losa del 8°, prueba de estanqueidad de ventana, instalaciones en el 1°, vista al Delta, equipo, placa 34 %.")
AV((2026, 8, 13), "Avance de obra agosto: losa del 9° piso",
   "Hormigonamos el 9° piso. Abajo avanzan la mampostería y las instalaciones hasta el 4°. Avance certificado: 37 %.",
   "Carrusel 6 fotos: losa del 9°, cañerías de termofusión, tableros, mampostería, torre desde el río, placa 37 %.")
AV((2026, 9, 10), "Avance de obra septiembre: losa del 10° piso",
   "Losa del 10° piso hormigonada, como estaba previsto. Empezó la colocación de carpinterías en el 1° piso. "
   "Avance certificado: 40 %.",
   "Carrusel 7 fotos: losa del 10°, primeras ventanas colocadas, torre con la grúa, interior del 1°, vista desde el 10°, placa 40 %.",
   com="Paula (Proyecto): ok, decir «como estaba previsto».")
AV((2026, 10, 15), "Avance de obra octubre: losa del 11° piso y fachada",
   "Losa del 11° piso terminada y arrancó la fachada: revestimiento y carpinterías en los primeros tres pisos. "
   "Avance certificado: 43 %.",
   "Carrusel 7 fotos: fachada con revestimiento en PB-3°, andamio, losa del 11°, detalle de carpintería, torre desde el río, placa 43 %.")
AV((2026, 11, 12), "Avance de obra noviembre: losa del 12° piso",
   "Hormigonamos el 12° piso: faltan dos losas y la terraza. La fachada ya cubre hasta el 5° piso. Avance certificado: 46 %.",
   "Carrusel 7 fotos: losa del 12°, fachada hasta el 5°, torre al atardecer, interiores con mampostería, grúa, equipo, placa 46 %.")


def RS(fecha, tema, copy, visual, **kw):
    kw.setdefault("nota", NOTA_RS)
    kw.setdefault("ocasion", "Video mensual de avance de obra (Ribera Sur)")
    kw.setdefault("que", "Video de avance en el feed (cuenta como pieza del abono): " + tema.split(": ", 1)[-1] + ".")
    _d(fecha, "P", "Obras", tema, copy, visual, tags=SUR + " #AvanceDeObra", **kw)


RS((2026, 6, 25), "Ribera Sur, avance de junio: arrancó la obra",
   "Arrancó la obra de Ribera Sur 🎥 Cerco sobre la costanera, obrador y la primera visita del equipo. La vamos a contar en "
   "video todos los meses.",
   "Video vertical 40 s: dron sobre el lote, cerco con la gráfica, Paula Iriarte recorriendo el obrador. Subtítulos.")
RS((2026, 7, 28), "Ribera Sur, avance de julio: estudio de suelos y replanteo",
   "8 perforaciones de 30 metros y el replanteo de los dos edificios. Así avanza Ribera Sur en julio. Avance certificado: 2 %.",
   "Video vertical 45 s: perforadora, topógrafos, vista aérea con los ejes marcados. Subtítulos.")
RS((2026, 8, 27), "Ribera Sur, avance de agosto: pilotes del edificio A",
   "Llegó la piloteadora a Ribera Sur y empezamos los pilotes del edificio A, el que mira al río. Avance certificado: 4 %.",
   "Video vertical 40 s: piloteadora, armaduras, hormigonado del primer pilote, dron. Subtítulos.")
RS((2026, 9, 24), "Ribera Sur, avance de septiembre: edificio A, pilotes terminados",
   "Terminamos los 64 pilotes del edificio A y arrancamos los del edificio B. Avance certificado: 6 %.",
   "Video vertical 45 s: último pilote del A, máquina moviéndose al B, vista aérea con la costanera. Subtítulos.")
RS((2026, 10, 27), "Ribera Sur, avance de octubre: excavación de la platea del A",
   "Excavación para la platea del edificio A y 30 pilotes del B. Avance certificado: 8 %.",
   "Video vertical 40 s: retroexcavadoras, pilotes del B, time-lapse del mes. Subtítulos.")
RS((2026, 11, 26), "Ribera Sur, avance de noviembre: platea del edificio A",
   "Hormigonamos la platea del edificio A de Ribera Sur: la fundación del edificio que mira al río. Avance certificado: 10 %.",
   "Video vertical 45 s: fila de mixers en la costanera, bombeo, platea terminada desde el dron. Subtítulos.")

# Calendar dates
_d((2025, 2, 14), "P", "Fechas", "San Valentín 2025: se mudaron juntos",
   "Hace un año se mudaron juntos al 4° C de la torre 1. Hoy, primer San Valentín con vista al río. Feliz día a todas las parejas "
   "que eligieron Ribera Norte. 💙", "Foto pareja de espaldas en el balcón al atardecer (vecinos, con autorización).",
   tags="#SanValentín #VivirEnRibera", ocasion="San Valentín")
_d((2026, 2, 14), "P", "Fechas", "San Valentín 2026: primer depto juntos",
   "Lucía y Germán reservaron su primer departamento juntos en la torre 2: un 2 ambientes en el piso 9. Feliz San Valentín a los "
   "que planean el futuro de a dos. 💙", "Foto pareja frente a la maqueta del showroom (con autorización).",
   tags="#SanValentín #RiberaNorte", ocasion="San Valentín", com="Martín (Comercial): ok, firmaron la autorización de imagen.")
_d((2025, 3, 8), "P", "Fechas", "8M 2025: mujeres que construyen",
   "En Grupo Ribera, 6 de cada 10 profesionales del equipo técnico son mujeres. Hoy las nombramos: Paula, Carolina, Valeria, "
   "Romina y muchas más. #8M", "Collage de retratos del equipo técnico en obra y en oficina.", tags="#8M #GrupoRibera",
   red=LI3, ocasion="Día Internacional de la Mujer")
_d((2026, 3, 8), "P", "Fechas", "8M 2026: la jefa de obra de la torre 2",
   "Carolina Duarte dirige la obra de la torre 2: 140 personas, 14 pisos y una regla que no se negocia, la seguridad. "
   "Hoy, en el #8M, su historia.", "Retrato de la Ing. Duarte en la losa del 3° piso con la grúa de fondo.",
   tags="#8M #GrupoRibera", red=LI3, ocasion="Día Internacional de la Mujer")
_d((2025, 3, 22), "P", "Fechas", "Día Mundial del Agua 2025",
   "Vivimos frente al río y lo cuidamos: riego con agua de lluvia en el parque y especies nativas que no necesitan riego extra. "
   "#DíaMundialDelAgua", "Foto del río Luján al amanecer con el parque en primer plano.", tags="#DíaMundialDelAgua #RiberaNorte",
   ocasion="Día Mundial del Agua")
_d((2026, 3, 22), "P", "Fechas", "Día Mundial del Agua 2026",
   "En la obra de la torre 2 el agua de lavado de mixers se trata en batea cerrada y nunca llega al río. Cuidar el agua también "
   "es parte de construir. #DíaMundialDelAgua", "Foto batea de lavado con el río de fondo.", tags="#DíaMundialDelAgua #GrupoRibera",
   red=LI3, ocasion="Día Mundial del Agua")
_d((2025, 5, 1), "P", "Fechas", "Día del Trabajador 2025",
   "A las cuadrillas de paisajismo, mantenimiento y seguridad que cuidan Ribera Norte todos los días: feliz día. 🧡",
   "Foto del equipo de mantenimiento de la torre 1 en el parque.", tags="#DíaDelTrabajador #GrupoRibera",
   ocasion="Día del Trabajador")
_d((2026, 5, 1), "P", "Fechas", "Día del Trabajador 2026",
   "140 personas construyen hoy la torre 2 y en junio arranca Ribera Sur. Feliz día a todos los que hacen posible cada edificio. 🧡",
   "Foto grupal del equipo de obra en la planta baja de la torre 2.", tags="#DíaDelTrabajador #GrupoRibera", red=LI3,
   ocasion="Día del Trabajador")
_d((2025, 6, 5), "P", "Fechas", "Día del Medio Ambiente 2025",
   "El parque de Ribera Norte tiene 320 árboles y arbustos nativos del Delta. Menos riego, más pájaros. "
   "#DíaMundialDelMedioAmbiente", "Foto ceibos y sauces del parque con pájaros.", tags="#MedioAmbiente #VivirEnRibera",
   ocasion="Día Mundial del Medio Ambiente")
_d((2026, 6, 5), "P", "Fechas", "Día del Medio Ambiente 2026",
   "En la obra de la torre 2 reciclamos o reutilizamos el 60 % de los residuos. Y en Ribera Sur vamos por más. "
   "#DíaMundialDelMedioAmbiente", "Foto contenedores de separación de residuos en el obrador.", tags="#MedioAmbiente #GrupoRibera",
   red=LI3, ocasion="Día Mundial del Medio Ambiente")
_d((2025, 6, 15), "P", "Fechas", "Día del Padre 2025: asado en el SUM",
   "El SUM de la torre 1 está reservado de punta a punta para hoy. Feliz día a todos los papás de Ribera Norte. 🔥",
   "Foto parrilla encendida en el SUM con el río de fondo.", tags="#DíaDelPadre #VivirEnRibera", ocasion="Día del Padre")
_d((2026, 6, 21), "P", "Fechas", "Día del Padre 2026: primera vez de remo",
   "Federico y su hijo Benja salieron a remar juntos por primera vez desde el muelle de la torre 1. Feliz día, papás. 🛶",
   "Foto padre e hijo de espaldas en kayak doble (con autorización).", tags="#DíaDelPadre #VivirEnRibera", ocasion="Día del Padre")
_d((2025, 7, 1), "P", "Fechas", "Día del Arquitecto 2025",
   "Feliz día a los arquitectos y arquitectas que diseñan pensando en el río. En especial a Paula Iriarte y a su equipo.",
   "Foto de Paula y el equipo de proyecto con planos de la torre 2.", tags="#DíaDelArquitecto #GrupoRibera", red=LI,
   ocasion="Día del Arquitecto")
_d((2026, 7, 1), "P", "Fechas", "Día del Arquitecto 2026",
   "Dos proyectos, un mismo equipo: la torre 2 en Tigre y Ribera Sur en Quilmes. Feliz día a los arquitectos que los hacen posibles.",
   "Pantalla dividida: plano de la torre 2 y plano de Ribera Sur.", tags="#DíaDelArquitecto #GrupoRibera", red=LI,
   ocasion="Día del Arquitecto")
_d((2025, 7, 20), "H", "Fechas", "Día del Amigo 2025: etiquetá a tu vecino",
   "Feliz Día del Amigo 🧉 ¿Con qué vecino compartís el mate en el muelle?",
   "Set de 3: 1) foto vecinos con mate 2) sticker «Etiquetá a tu amigo» 3) reposts.", ocasion="Día del Amigo")
_d((2026, 7, 20), "H", "Fechas", "Día del Amigo 2026: amigos que se hicieron vecinos",
   "Se conocieron en la feria del parque y hoy son vecinos de piso. Feliz Día del Amigo 🧡",
   "Set de 3: 1) foto de las dos familias 2) cita corta 3) sticker pregunta «¿Tu vecino es tu amigo?».", ocasion="Día del Amigo")
_d((2025, 7, 22), "P", "Fechas", "Día del Trabajador de la Construcción 2025",
   "Hoy es el Día del Trabajador de la Construcción. Gracias a quienes levantaron la torre 1 y a los que en unos meses empiezan la "
   "torre 2. 👷", "Foto de archivo de la cuadrilla de la torre 1 en la losa del último piso.",
   tags="#DíaDeLaConstrucción #GrupoRibera", red=LI3, ocasion="Día del Trabajador de la Construcción (22/7)")
_d((2026, 7, 22), "P", "Fechas", "Día del Trabajador de la Construcción 2026",
   "En la torre 2 ya vamos por el 8° piso y en Ribera Sur arrancaron los trabajos. Feliz día a las 190 personas que construyen con "
   "nosotros. 👷", "Foto grupal en la losa del 8° piso con la grúa de fondo.", tags="#DíaDeLaConstrucción #GrupoRibera", red=LI3,
   ocasion="Día del Trabajador de la Construcción (22/7)", com="Lorena: confirmar el 190 con Paula. Paula: ok, 140 + 50 en Quilmes.")
_d((2025, 8, 17), "P", "Fechas", "Día del Niño 2025: el parque es de ellos",
   "Hoy el parque ribereño es de los chicos: pelota, bici y meriendas en el SUM. Feliz día. 🎈",
   "Foto chicos jugando en el parque, de espaldas y a lo lejos.", tags="#DíaDelNiño #VivirEnRibera", ocasion="Día del Niño")
_d((2026, 8, 16), "P", "Fechas", "Día del Niño 2026: dibujos de la torre 2",
   "Les pedimos a los hijos de los compradores de la torre 2 que dibujaran su casa nueva. Mirá lo que hicieron. 🎨 Feliz día.",
   "Foto collage de 6 dibujos de chicos con la torre y el río (sin nombres).", tags="#DíaDelNiño #RiberaNorte", ocasion="Día del Niño")
_d((2025, 9, 21), "P", "Fechas", "Primavera 2025: volvieron las reposeras",
   "Llegó la primavera y volvieron las reposeras al parque. ¿Ya sacaste la tuya? 🌼",
   "Foto reposeras en el parque con el río y ceibos en flor.", tags="#Primavera #VivirEnRibera", ocasion="Día de la Primavera")
_d((2026, 9, 21), "P", "Fechas", "Primavera 2026: norte y sur",
   "Primavera en las dos riberas: ceibos en flor en Tigre y la costanera de Quilmes llena de bicis. 🌼",
   "Pantalla dividida: parque de Ribera Norte / costanera de Quilmes.", tags="#Primavera " + FE_S, ocasion="Día de la Primavera")
_d((2025, 10, 19), "P", "Fechas", "Día de la Madre 2025",
   "A las mamás que eligieron criar cerca del río: feliz día. 💐",
   "Foto madre e hija de espaldas caminando por el sendero costero (con autorización).", tags="#DíaDeLaMadre #VivirEnRibera",
   ocasion="Día de la Madre")
_d((2026, 10, 18), "P", "Fechas", "Día de la Madre 2026: tres generaciones",
   "Abuela en la torre 1, hija en la torre 2 y nieta en camino. Feliz Día de la Madre a la familia Peralta y a todas las mamás. 💐",
   "Foto de tres mujeres en el parque, de perfil (con autorización).", tags="#DíaDeLaMadre #VivirEnRibera", ocasion="Día de la Madre",
   com="Martín (Comercial): ok, la familia firmó la autorización.")
_d((2025, 12, 24), "P", "Fechas", "Navidad 2025",
   "Un año de la torre 1 habitada y la torre 2 creciendo. Gracias por elegirnos. Feliz Navidad de parte de todo Grupo Ribera. 🎄",
   "Foto árbol del hall de la torre 1 con la grúa iluminada de fondo.", tags="#Navidad " + FE, ocasion="Nochebuena")
_d((2025, 12, 31), "H", "Fechas", "Fin de año 2025",
   "Brindamos por lo que construimos juntos este año. ¡Feliz 2026! 🥂",
   "Set de 3: 1) video atardecer del 31 2) resumen del año en 3 números 3) placa de saludo.", ocasion="Fin de año")


# Ribera Sur in the retainer right after the 20/4 launch
_d((2026, 4, 27), "P", 'Barrio', 'La costanera de Quilmes',
   'Bici, mate y río: la costanera de Quilmes es el patio de fin de semana de toda la zona sur. Ribera Sur está en primera fila.',
   'Foto costanera de Quilmes con gente en bici.', tags='#RiberaSur #Quilmes #GrupoRibera')
_d((2026, 4, 22), "P", 'Institucional', 'Grupo Ribera llega a zona sur',
   'Después de 20 años en el norte, Grupo Ribera desarrolla por primera vez en zona sur: Ribera Sur, frente a la costanera de Quilmes.',
   'Foto aérea del lote de Ribera Sur.', tags='#RiberaSur #Quilmes #GrupoRibera', red='LI + IG + FB')

# Sales milestones and anniversaries, pinned to the day they were confirmed (moved from the evergreen bank)
_d((2025, 9, 4), "P", 'Producto', 'Torre 1: vendida',
   'La torre 1 de Ribera Norte está 100 % vendida. Gracias a las 64 familias que eligieron vivir frente al río. Lo que viene, en breve. 😉',
   'Foto fachada torre 1 con sello «Vendida».', tags='#RiberaNorte #DepartamentosEnTigre #GrupoRibera')
_d((2025, 10, 21), "P", 'Producto', 'Ya se vendieron 30 unidades',
   'La torre 2 ya tiene 30 de sus 72 unidades vendidas. Gracias por la confianza. Seguimos con precio de pozo.',
   'Placa con número grande «30/72».', tags='#RiberaNorte #DepartamentosEnTigre #GrupoRibera', com='Martín (Comercial): confirmado, 30 al 15/10.')
_d((2025, 12, 16), "P", 'Vivir en Ribera', 'Un año en la torre 1',
   'Hace un año entregamos las primeras llaves de la torre 1. Hoy viven 61 familias. Gracias por elegirnos para vivir. 🧡',
   'Collage de 6 fotos de la entrega de llaves (dic. 2024) y del parque hoy.', tags='#VivirEnRibera #RiberaNorte #Tigre')
_d((2026, 2, 5), "P", 'Producto', '47 de 72',
   'Cerramos enero con 47 unidades vendidas en la torre 2. Quedan 25 unidades de 1 a 3 ambientes. Seguimos en pozo, con cuotas en pesos.',
   'Placa con número grande «47/72» y foto de la obra.', tags='#RiberaNorte #DepartamentosEnTigre #GrupoRibera', com='Martín (Comercial): el dato es al 31/1. Ok publicarlo.', nota='Placa también para el informe a propietarios de febrero.')
_d((2026, 6, 18), "P", 'Producto', 'Ribera Sur: ya reservaron 34 familias',
   'Gracias a las 34 familias que reservaron en la preventa de Ribera Sur. Seguimos con precio de lanzamiento hasta agosto.',
   'Placa con número grande «34» y foto de la sala.', tags='#RiberaSur #Quilmes #GrupoRibera', com='Martín (Comercial): dato al 15/6, ok.')
_d((2026, 9, 1), "P", 'Producto', 'Ribera Sur: horario de primavera de la sala',
   'Desde septiembre la sala de Ribera Sur abre también los lunes. Martes a domingo de 11 a 19 h, lunes de 14 a 19 h.',
   'Foto sala de ventas con luz de primavera.', tags='#RiberaSur #Quilmes #GrupoRibera')
_d((2026, 9, 3), "P", 'Producto', 'Ribera Sur: tipologías de 2 ambientes agotadas en el edificio A',
   'Se vendieron todos los 2 ambientes del edificio A de Ribera Sur. Quedan en el edificio B, con vista al parque y al río.',
   'Placa con plano del edificio B.', tags='#RiberaSur #Quilmes #GrupoRibera', com='Martín (Comercial): ok, confirmado el 1/9.')
_d((2026, 10, 6), "P", 'Producto', 'Ribera Sur: 56 unidades reservadas',
   '56 de 120. Gracias, zona sur. Seguimos en pozo, con cuotas en pesos.',
   'Placa con número grande «56/120».', tags='#RiberaSur #Quilmes #GrupoRibera', com='Martín (Comercial): dato al 30/9.')


# ======================================================================= CAMPAIGN (billed apart)
# P-25-07 (PROP-25-07 v2, accepted 5/6/2025): 3 reels + 18 static pieces (social, ads and owners); owners' pre-sale from
# Mon 14/7, open launch Mon 4/8 with ad spend M-01 (August), close 29/8. Renders: Estudio Vértice 3D (8). Drone: week of 30/6.
# P-26-03 (PROP-26-03 v3, accepted 20/3/2026): 4 reels + 22 static pieces (social, ads and mailing); landing and wave T1 of
# M-05 from 20/4, sales room opens Sat 2/5, wave T2 27-31/5 for the pre-sale weekend 30-31/5, close 29/5.
RN = "#RiberaNorte #MásRío #Torre2"
RSU = "#RiberaSur #PrimeraFilaAlRío #Quilmes"
N25 = "Campaña Lanzamiento Ribera Norte torre 2 (P-25-07) - se factura aparte"
N26 = "Campaña Lanzamiento Ribera Sur (P-26-03) - se factura aparte"
REEL = "IG + FB"
ST = "IG + FB Stories"


def _r(fecha, hora, f, p, tema, copy, visual, tags, nota, **kw):
    return dict(fecha=fecha, hora=hora, f=f, p=p, tema=tema, copy=copy, visual=visual, tags=tags, nota=nota,
                resp=kw.pop("resp", "bs13" if f == "R" else "bs10" if f in "PC" else "bs15"), **kw)


CAMPAIGN = {
    (2025, 7): {"project": "P-25-07", "name": "Lanzamiento Ribera Norte torre 2", "rows": [
        _r((2025, 7, 14), "09:30", "H", "Producto", "Preventa para propietarios de la torre 1",
           "Propietarios de la torre 1: hoy empieza la preventa de la torre 2, primero para ustedes. Revisen el mail que les mandamos.",
           "Set de 3: 1) placa «Preventa propietarios» con la nueva identidad 2) render fachada 3) sticker «Escribile a tu asesor».",
           "", N25 + ". Pieza para propietarios: Comercial la reenvía por WhatsApp.", red=ST, apr="10/07", resp="bs12"),
        _r((2025, 7, 17), "12:00", "P", "Producto", "Teaser: algo nuevo frente al río",
           "Algo nuevo se asoma frente al río Luján. Muy pronto. 🌊", "Foto del río con la línea del horizonte, sin logo. Fondo azul río.",
           RN, N25, apr="10/07"),
        _r((2025, 7, 21), "18:30", "P", "Producto", "Teaser: Más río. 04.08",
           "Más río. 04.08", "KV parcial: torre recortada contra el sol, claim «Más río.» y fecha. Firma «Un desarrollo de Grupo Ribera».",
           RN, N25, apr="16/07", com="Lorena: ok, que la firma del grupo se lea."),
        _r((2025, 7, 24), "10:30", "H", "Producto", "Cuenta regresiva al lanzamiento",
           "Faltan 11 días. ¿Te avisamos? ⏳", "Set de 3: 1) video del río en cámara lenta 2) sticker cuenta regresiva al 4/8 3) KV parcial.",
           "", N25, red=ST, apr="16/07", resp="bs15"),
        _r((2025, 7, 28), "19:00", "C", "Institucional", "La nueva identidad de Ribera Norte",
           "Ribera Norte tiene identidad propia: el azul del agua, la línea del horizonte y una tipografía de navegación. "
           "Una marca para las dos torres. Deslizá 👉",
           "Carrusel 6 placas: logo, paleta, tipografía, isotipo, aplicación en el vallado de obra y en la sala.", RN + " #GrupoRibera",
           N25, red=LI3, apr="23/07"),
        _r((2025, 7, 30), "12:00", "P", "Vivir en Ribera", "Propietarios: invitá a un amigo a la preventa",
           "Propietarios de la torre 1: si un amigo reserva en la preventa de la torre 2, los dos tienen un beneficio. "
           "Consultá las condiciones con tu asesor.", "Placa con dos llaves y el río de fondo, identidad nueva.", RN,
           N25 + ". Pieza para propietarios (programa de referidos).", apr="25/07",
           com="Martín (Comercial): no detallar el beneficio en la pieza, solo «consultá con tu asesor»."),
        _r((2025, 7, 31), "18:30", "P", "Producto", "El lunes 4/8 conocé la torre 2",
           "El lunes conocés la torre 2 de Ribera Norte: 72 unidades de 1 a 3 ambientes, frente al río. Activá las notificaciones. 🔔",
           "Foto de dron desde la altura del piso 13 con el claim «Más río.» Sello «Foto real».", RN, N25, apr="25/07"),
    ]},
    (2025, 8): {"project": "P-25-07", "name": "Lanzamiento Ribera Norte torre 2", "rows": [
        _r((2025, 8, 4), "12:00", "P", "Producto", "Ribera Norte · Torre 2. Más río.",
           "Llegó la torre 2 de Ribera Norte. 72 unidades en pozo frente al río Luján, con muelle de kayaks, cowork y pileta "
           "climatizada. Más río. Conocela en la landing (link en la bio).",
           "KV completo: torre con el sol y el río, claim «Más río.», firma «Un desarrollo de Grupo Ribera». Leyenda «Imágenes "
           "ilustrativas, no contractuales».", RN, N25 + ". También como anuncio en M-01.", apr="30/07"),
        _r((2025, 8, 4), "20:00", "R", "Producto", "Más río: el lanzamiento en video",
           "Cada unidad de la torre 2 se presenta con su vista. 🎥 Subí con nosotros a los pisos 5, 9 y 13.",
           "Reel 30 s: dron subiendo a la altura de los pisos 5, 9 y 13 + renders de cada tipología. Subtítulos y leyenda legal.",
           RN, N25 + ". También como anuncio en M-01.", red=REEL, apr="30/07"),
        _r((2025, 8, 4), "10:30", "H", "Producto", "Ya está la landing de la torre 2",
           "Ya podés ver tipologías, planos y simular tus cuotas en pesos. 👆", "Set de 3: 1) video del KV 2) captura de la landing "
           "3) sticker link a la landing.", "", N25, red=ST, apr="30/07"),
        _r((2025, 8, 6), "19:00", "C", "Producto", "Cada unidad con su vista",
           "El 1 ambiente del piso 5, el 2 ambientes del piso 9 y el 3 ambientes del piso 13: cada uno con la vista real desde su "
           "altura. Deslizá 👉", "Carrusel 7 placas: render de cada tipología + foto de dron a su altura. Sello «Foto real» en las vistas.",
           RN, N25, apr="30/07", com="Martín (Comercial): superficies en m² totales, ok como está."),
        _r((2025, 8, 8), "18:30", "P", "Producto", "La vista real desde el piso 5",
           "Desde el piso 5 de la torre 2 la vista al río ya no tiene obstáculos. Foto real, tomada con dron a esa altura.",
           "Foto de dron a la altura del piso 5. Sello «Foto real».", RN, N25 + ". También como anuncio en M-01.", apr="30/07"),
        _r((2025, 8, 11), "19:00", "P", "Producto", "La vista real desde el piso 9",
           "Piso 9: el río, las islas y el atardecer. Así se ve desde la torre 2, sin render.",
           "Foto de dron a la altura del piso 9 al atardecer. Sello «Foto real».", RN, N25, apr="30/07"),
        _r((2025, 8, 12), "20:00", "R", "Producto", "Subí al piso 13",
           "Un viaje de 40 metros en 20 segundos: así se ve el Delta desde el piso 13 de la torre 2. 🚁",
           "Reel 20 s: plano secuencia de dron desde el muelle hasta la altura del piso 13. Música original, sin voz.",
           RN, N25 + ". También como anuncio en M-01.", red=REEL, apr="06/08"),
        _r((2025, 8, 18), "10:30", "H", "Producto", "Showroom abierto: agendá tu visita",
           "El showroom de Ribera Norte te espera de lunes a sábado de 10 a 18 h. Agendá tu visita desde la landing.",
           "Set de 3: 1) video de la maqueta 2) unidad modelo de la torre 1 3) sticker link a la agenda.", "", N25, red=ST, apr="06/08"),
        _r((2025, 8, 19), "12:00", "C", "Producto", "Cuotas en pesos, paso a paso",
           "Anticipo, cuotas en pesos ajustadas por el índice de la construcción (CAC) y posesión estimada en el segundo semestre de 2027. "
           "Simulá tus cuotas en la landing.", "Carrusel 5 placas con íconos y captura del simulador (sin montos).", RN, N25,
           apr="13/08", com="Sofía (Legales): agregar «Información orientativa. Las condiciones finales surgen del boleto.»"),
        _r((2025, 8, 21), "12:00", "C", "Vivir en Ribera", "Amenities de la torre 2: muelle, cowork y pileta",
           "Muelle propio con guardería náutica, cowork en el piso 1 y pileta climatizada con solárium en la terraza. Así se va a vivir "
           "en la torre 2.", "Carrusel 6 renders de Estudio Vértice 3D. Leyenda «Imágenes ilustrativas, no contractuales».", RN, N25,
           apr="13/08"),
        _r((2025, 8, 22), "18:30", "P", "Producto", "Descargá el folleto digital",
           "Tipologías, planos, terminaciones y amenities: el folleto digital de la torre 2 está en la landing. Descargalo y compartilo.",
           "Mockup del folleto abierto sobre una mesa con vista al río.", RN, N25, apr="13/08"),
        _r((2025, 8, 26), "20:00", "R", "Vivir en Ribera", "Un día en la torre 2",
           "Mate en el muelle, cowork, pileta y atardecer. Un día en la torre 2, contado por los que ya viven en la torre 1. 🎥",
           "Reel 35 s: renders de la torre 2 intercalados con voces de vecinos de la torre 1 (con autorización). Subtítulos.",
           RN, N25 + ". También como anuncio en M-01.", red=REEL, apr="20/08"),
        _r((2025, 8, 27), "12:00", "P", "Vivir en Ribera", "Propietarios que vuelven a elegir",
           "12 propietarios de la torre 1 ya reservaron en la torre 2. No hay mejor recomendación que la de quien ya vive acá. 🧡",
           "Placa con el número 12 y foto del parque. Identidad nueva.", RN, N25 + ". Pieza para propietarios: se reenvía por WhatsApp.",
           apr="20/08", com="Martín (Comercial): confirmo 12 al 26/8."),
        _r((2025, 8, 29), "18:30", "P", "Producto", "26 familias ya eligieron la torre 2",
           "Cerramos agosto con 26 unidades reservadas en la torre 2. Gracias. El precio de preventa sigue hasta el 30/9.",
           "Placa con el número 26 sobre foto de dron del río.", RN, N25, apr="27/08",
           com="Martín (Comercial): ok 26, es el número del CRM al 28/8. No poner precio."),
    ]},
    (2026, 4): {"project": "P-26-03", "name": "Lanzamiento Ribera Sur", "rows": [
        _r((2026, 4, 20), "11:00", "P", "Producto", "Ribera Sur. Primera fila al río.",
           "Llega Ribera Sur: 120 unidades de 1 a 4 ambientes frente a la costanera de Quilmes. 64 miran al río. Primera fila al río. "
           "Conocelo en la landing (link en la bio).",
           "KV «Primera fila al río.»: edificios contra el sol sobre la costanera, firma «Un desarrollo de Grupo Ribera». Leyenda "
           "«Imágenes ilustrativas, no contractuales».", RSU, N26 + ". También como anuncio en la tanda T1 (M-05).", apr="15/04"),
        _r((2026, 4, 20), "20:00", "R", "Producto", "Primera fila al río, en video",
           "La costanera de Quilmes como nunca la viste: desde la altura de tu futuro balcón. 🎥",
           "Reel 30 s: dron sobre el lote y la costanera a la altura de los pisos 3, 5 y 8 + renders de fachada. Subtítulos y leyenda legal.",
           RSU, N26 + ". Corte del video de sala; también como anuncio en la tanda T1 (M-05).", red=REEL, apr="15/04"),
        _r((2026, 4, 20), "09:00", "H", "Producto", "Ya está la landing de Ribera Sur",
           "Las 120 unidades ordenadas por vista y por ambientes, con planos y agenda de visitas. 👆",
           "Set de 3: 1) video del KV 2) captura del buscador de unidades 3) sticker link a la landing.", "", N26, red=ST, apr="15/04"),
        _r((2026, 4, 21), "12:00", "C", "Institucional", "Quiénes somos: 20 años frente al río",
           "Somos Grupo Ribera: 9 edificios entregados en Tigre y Nordelta, la torre 1 de Ribera Norte vendida y la torre 2 con 47 de "
           "72 unidades vendidas en pozo. Ahora, Quilmes.",
           "Carrusel 6 placas: fotos reales de edificios entregados y de la obra de la torre 2, una cifra por placa.",
           "#GrupoRibera #RiberaSur", N26, red=LI3, apr="15/04"),
        _r((2026, 4, 22), "10:30", "H", "Producto", "Preguntas sobre Ribera Sur",
           "¿Qué querés saber de Ribera Sur? Dejanos tu pregunta y la respondemos esta semana.",
           "Set de 3: 1) caja de preguntas 2) y 3) respuestas en placas (cuotas en pesos, posesión estimada).", "", N26, red=ST,
           apr="15/04"),
        _r((2026, 4, 23), "19:00", "C", "Producto", "120 unidades, dos edificios",
           "Edificio A, 64 unidades mirando al río. Edificio B, 56 unidades al parque interno. De 1 a 4 ambientes, en 8 pisos.",
           "Carrusel 6 placas: implantación, cortes y renders de cada edificio. Leyenda legal.", RSU, N26, apr="15/04",
           com="Martín (Comercial): ok, sin superficies en esta pieza."),
        _r((2026, 4, 25), "10:30", "H", "Producto", "Cuenta regresiva: la sala abre el 2/5",
           "El sábado 2/5 abrimos la sala de ventas de Ribera Sur, en el lote frente a la costanera. ⏳",
           "Set de 3: 1) video del armado de la sala 2) sticker cuenta regresiva al 2/5 3) sticker ubicación.", "", N26, red=ST,
           apr="22/04"),
        _r((2026, 4, 28), "19:00", "C", "Producto", "Cómo reservar en la preventa",
           "Agendás la visita, elegís tu unidad en la sala, reservás y firmás el boleto con la escribanía. Así funciona la preventa de "
           "Ribera Sur.", "Carrusel 5 placas numeradas con íconos.", RSU, N26, apr="22/04",
           com="Sofía (Legales): «la reserva se formaliza con el boleto», agregarlo en la placa 4."),
        _r((2026, 4, 30), "19:30", "P", "Producto", "El sábado abre la sala",
           "Este sábado 2/5 abre la sala de ventas de Ribera Sur, con el 3 ambientes modelo. De 11 a 19 h, frente a la costanera.",
           "Foto de la sala terminada de noche, iluminada.", RSU, N26 + ". También como anuncio en la tanda T1 (M-05).", apr="22/04"),
    ]},
    (2026, 5): {"project": "P-26-03", "name": "Lanzamiento Ribera Sur", "rows": [
        _r((2026, 5, 2), "11:00", "P", "Producto", "Hoy abrimos la sala de Ribera Sur",
           "Abrimos la sala de ventas de Ribera Sur 🎉 Te esperamos hoy hasta las 19 h, frente a la costanera de Quilmes.",
           "Foto de la fachada de la sala con el cartel de obra y la costanera.", RSU, N26, apr="28/04"),
        _r((2026, 5, 2), "20:00", "R", "Producto", "Así fue la apertura de la sala",
           "Así fue la apertura de la sala de Ribera Sur: familias, mate en el deck y la costanera de fondo. Gracias por venir. 🎥",
           "Reel 30 s del día de apertura (visitantes de espaldas o con autorización). Subtítulos.", RSU, N26, red=REEL, apr="02/05",
           com="Lorena: aprobado por WhatsApp el mismo sábado."),
        _r((2026, 5, 2), "10:30", "H", "Producto", "En vivo desde la apertura",
           "Estamos en la sala de Ribera Sur. Vení hasta las 19 h. 📍",
           "Set de 3 videos en vivo: llegada, departamento modelo, deck sobre la costanera.", "", N26, red=ST, apr="28/04"),
        _r((2026, 5, 5), "12:00", "C", "Producto", "Recorré el departamento modelo",
           "Living, cocina con isla, dos dormitorios y balcón a la costanera. El 3 ambientes modelo de Ribera Sur, en fotos reales.",
           "Carrusel 7 fotos reales del departamento modelo. Sello «Foto real».", RSU, N26 + ". También como anuncio en la tanda T1 (M-05).",
           apr="30/04"),
        _r((2026, 5, 7), "18:30", "P", "Producto", "El 2 ambientes con vista al río",
           "El 2 ambientes del edificio A: balcón al río, cocina integrada y lavadero independiente. Pedí el plano por mensaje directo.",
           "Render living con vista a la costanera. Leyenda «Imágenes ilustrativas, no contractuales».", RSU, N26, apr="30/04"),
        _r((2026, 5, 9), "10:30", "H", "Producto", "Agendá tu visita del finde",
           "La sala abre sábado y domingo de 11 a 19 h. Agendá tu turno y te esperamos con el modelo listo.",
           "Set de 3: 1) video de la sala 2) sticker link a la agenda 3) sticker ubicación.", "", N26, red=ST, apr="06/05"),
        _r((2026, 5, 12), "12:00", "C", "Institucional", "Ribera Norte, con hechos",
           "Torre 1 entregada y vendida. Torre 2 con la estructura en el 5° piso y 47 de 72 unidades vendidas. Lo que hicimos en Tigre "
           "es lo que vamos a hacer en Quilmes.",
           "Carrusel 6 placas con fotos reales de Ribera Norte y una cifra por placa.", "#GrupoRibera #RiberaNorte #RiberaSur", N26,
           red=LI3, apr="06/05", com="Paula (Proyecto): el 5° piso se hormigona esta semana, ok."),
        _r((2026, 5, 15), "20:00", "R", "Barrio", "Vecinos de la costanera",
           "Le preguntamos a vecinos de la costanera de Quilmes qué es lo que más les gusta del río. 🎥",
           "Reel 40 s: entrevistas cortas en la costanera (autorizaciones firmadas), cierre con el KV.", RSU, N26, red=REEL, apr="12/05"),
        _r((2026, 5, 19), "12:00", "P", "Producto", "El 1 ambiente para invertir en zona sur",
           "Primera fila al río y a 25 minutos de Constitución: el 1 ambiente de Ribera Sur es para vivir o para alquilar.",
           "Render 1 ambiente con balcón. Leyenda «Imágenes ilustrativas, no contractuales».", RSU, N26, apr="12/05",
           com="Martín (Comercial): sin rentabilidad estimada, como en Ribera Norte."),
        _r((2026, 5, 21), "18:30", "P", "Producto", "Preventa: 30 y 31 de mayo",
           "Fin de semana de preventa en la sala de Ribera Sur: sábado 30 y domingo 31 de mayo. Agendá tu turno en la landing.",
           "Placa con las fechas sobre foto de la costanera. Identidad Ribera Sur.", RSU, N26, apr="19/05"),
        _r((2026, 5, 26), "12:00", "C", "Producto", "Cómo funciona el fin de semana de preventa",
           "Turno, recorrida del modelo, elección de la unidad y reserva. Lo que tenés que llevar y cómo sigue después.",
           "Carrusel 5 placas numeradas.", RSU, N26 + ". También como anuncio en la tanda T2 (M-05).", apr="19/05"),
        _r((2026, 5, 27), "20:00", "R", "Producto", "Preventa este finde",
           "Este sábado y domingo, preventa en la sala de Ribera Sur. Primera fila al río. 🎥",
           "Reel 20 s: KV animado + vistas de dron + fechas. Subtítulos.", RSU, N26 + ". Anuncio de la tanda T2 (M-05).", red=REEL,
           apr="22/05"),
        _r((2026, 5, 28), "09:30", "H", "Producto", "Cuenta regresiva a la preventa",
           "Faltan 2 días para la preventa de Ribera Sur. ¿Ya tenés turno? ⏳",
           "Set de 3: 1) sticker cuenta regresiva 2) foto del modelo 3) sticker link a la agenda.", "", N26, red=ST, apr="22/05"),
        _r((2026, 5, 29), "12:00", "P", "Producto", "Mañana: preventa en la sala",
           "Mañana arranca la preventa de Ribera Sur. Sábado y domingo de 11 a 19 h, frente a la costanera.",
           "Foto de la sala con luz de tarde y la costanera.", RSU, N26, apr="22/05"),
        _r((2026, 5, 30), "10:30", "H", "Producto", "En vivo desde la preventa",
           "Primer día de preventa en Ribera Sur. ¡Gracias por venir! 📍",
           "Set de 3 videos en vivo de la sala (visitantes de espaldas).", "", N26, red=ST, apr="28/05"),
        _r((2026, 5, 31), "18:30", "P", "Producto", "Gracias, zona sur",
           "Cerramos el fin de semana de preventa con 27 familias que ya eligieron Ribera Sur. Gracias. La sala sigue abierta de martes "
           "a domingo.", "Placa con el número 27 sobre foto de la costanera al atardecer.", RSU, N26, apr="31/05",
           com="Martín (Comercial): 27 reservas firmadas, ok para publicar."),
    ]},
}


# ======================================================================= COMMENTS (generic client comments)
COMMENTS = [
    "Lorena: ok, aprobado.",
    "Lorena: aprobado. Que la firma «Un desarrollo de Grupo Ribera» se lea bien.",
    "Lorena: ok, pero cambiemos «depto» por «departamento» en el copy.",
    "Lorena: ok. Sumen el link de la landing en las historias de ese día.",
    "Lorena: aprobada. Publiquen antes del mediodía, que a la tarde sale el mail a propietarios.",
    "Lorena: ¿podemos usar otra foto? Esa ya salió en el folleto.",
    "Lorena: ok. Si va a LinkedIn, sin emojis.",
    "Lorena: perfecto, me encanta esta.",
    "Lorena: ok. Que se vea el río en la primera imagen.",
    "Lorena: ok, sin nombrar marcas de terceros.",
    "Lorena: aprobado con el cambio de foto que hablamos por WhatsApp.",
    "Lorena: ok. Revisen que el logo vaya en blanco sobre la foto.",
    "Lorena: ok, pero acortemos el copy a dos líneas.",
    "Lorena: ok. Si alguien pregunta precio en comentarios, derivar al WhatsApp de ventas.",
    "Lorena: aprobado. Etiqueten a la página del grupo si sale en LinkedIn.",
    "Lorena: ok. Ojo con caras de vecinos sin autorización.",
    "Lorena: dale, pero bajemos un poco el tono, que suena a aviso.",
    "Lorena: ok. Paula pide que la obra se vea ordenada en las fotos.",
    "Lorena: aprobado. Cambien el hashtag por #GrupoRibera.",
    "Lorena: ok, pero corramos el horario a la tarde.",
    "Lorena: buenísimo. Mandame el archivo en alta para la pantalla del showroom.",
    "Lorena: ok, la paso a Martín por las dudas y te confirmo.",
    "Lorena: aprobado. Guardala también para el informe a propietarios.",
    "Lorena: ok. ¿La foto es nuestra o del banco de imágenes? Si es del banco, cambiala.",
    "Martín (Comercial): ok de mi parte.",
    "Martín (Comercial): si preguntan precio, los precios en USD no se publican: derivar al WhatsApp de ventas.",
    "Martín (Comercial): ok. Que las consultas que entren por esta pieza lleguen con nombre y teléfono.",
    "Martín (Comercial): ok, sin «oportunidad» ni «imperdible».",
    "Sofía (Legales): ok, sin observaciones.",
    "Sofía (Legales): ok. Si aparece un render, va la leyenda «Imágenes ilustrativas, no contractuales».",
    "Sofía (Legales): ok. Si se menciona la entrega, siempre «fecha estimada».",
    "Paula (Proyecto): ok.",
]


# ======================================================================= REPORT (monthly, Jan 2025 - Oct 2026)
_AT_PRE = [("Torre 1: últimas unidades", 0.27), ("Expensas y servicios (torre 1)", 0.22), ("Torre 2: cuándo sale", 0.19),
           ("Posventa (propietarios)", 0.14), ("Visitas al showroom", 0.10), ("Otros (empleo, proveedores)", 0.08)]
_AT_LAN = [("Precios y formas de pago", 0.31), ("Disponibilidad de unidades", 0.22), ("Visitas al showroom", 0.17),
           ("Cuotas en pesos y CAC", 0.12), ("Expensas y posventa (torre 1)", 0.10), ("Otros (empleo, proveedores)", 0.08)]
_AT_T2 = [("Precios y formas de pago", 0.27), ("Disponibilidad de unidades", 0.20), ("Avance de obra (compradores)", 0.18),
          ("Visitas al showroom", 0.14), ("Expensas y posventa (torre 1)", 0.12), ("Otros (empleo, proveedores)", 0.09)]
_AT_RS = [("Ribera Sur: precios y formas de pago", 0.30), ("Visitas a la sala de Ribera Sur", 0.22),
          ("Ribera Sur: tipologías y m²", 0.18), ("Torre 2: disponibilidad", 0.12), ("Avance de obra (compradores)", 0.10),
          ("Otros (empleo, proveedores)", 0.08)]
_AT_2P = [("Ribera Sur: precios y formas de pago", 0.25), ("Avance de obra (compradores)", 0.20),
          ("Visitas a la sala de Ribera Sur", 0.17), ("Torre 2: disponibilidad", 0.16), ("Expensas y posventa (torre 1)", 0.12),
          ("Otros (empleo, proveedores)", 0.10)]
_DER_PRE = ("{der} consultas derivadas por WhatsApp con nombre y teléfono: {b} a Ventas (últimas unidades de la torre 1 y lista "
            "de espera de la torre 2), {a} a la administración por posventa y 1 a Compras (un proveedor). Ninguna escaló.")
_DER_T2 = ("{der} consultas derivadas a Ventas con nombre, teléfono y tipología: {b} por unidades de la torre 2, {a} de compradores "
           "por avance de obra (a Proyecto) y 1 por posventa de la torre 1. Las consultas de la landing van directo al CRM.")
_DER_RS = ("{der} consultas derivadas al WhatsApp de la sala de Ribera Sur y al showroom de Tigre: {b} por Ribera Sur, {a} por la "
           "torre 2 y 1 de un proveedor. Los turnos de la landing no pasan por redes.")

REPORT = {
    "redes_txt": "Instagram, Facebook y LinkedIn",
    "derivados_title": "Derivados a Ventas",
    "der_range": (14, 38),
    "atencion": _AT_T2,
    "why": {"Obras": "El avance de obra mes a mes es lo que más guardan y comparten los compradores: es la prueba de que la "
                     "torre crece.",
            "Vivir en Ribera": "Las fotos y testimonios de vecinos reales rinden más que los renders: muestran la vida que se "
                               "compra.",
            "Producto": "Las piezas con datos concretos (tipologías, m², vistas reales) generan preguntas y mensajes a Ventas.",
            "Institucional": "En LinkedIn las piezas del equipo y de la obra son las que más se comparten entre colegas y "
                             "proveedores.",
            "Barrio": "Los planes del barrio se guardan y se comparten: acercan Ribera a quien todavía no vive acá.",
            "Fechas": "Las fechas funcionan cuando cuentan una historia de vecinos; los saludos genéricos rinden poco."},
    "lect": {"Carrusel": "El informe de avance en carrusel se guarda: los compradores vuelven a mirarlo.",
             "Post": "Los posts con foto real y un dato concreto superan a los renders.",
             "Historias": "Las encuestas y preguntas sostienen la respuesta y traen mensajes directos.",
             "Reel": "Las vistas con dron son el contenido que más se comparte por mensaje directo."},
    "community_pool": ["LinkedIn es la red que más crece en proporción, con las piezas institucionales y de obra. Instagram "
                       "sostiene el crecimiento con vecinos y avance de obra; Facebook se mantiene estable."],
    "derivados_pool": [_DER_T2],
    "learn_pool": [("La foto real gana", "Las piezas con fotos reales (obra, vecinos, vistas de dron) tuvieron más interacción "
                    "que las de renders. Proponemos que cada render salga acompañado de una foto real del lugar."),
                   ("Responder rápido vende", "Las consultas respondidas en menos de dos horas tienen más chances de agendar visita. "
                    "Sostenemos el horario extendido de respuesta los sábados.")],
    "needs_pool": ["Aprobación de la grilla del mes próximo.", "Fotos de la visita de obra mensual en alta."],
    "months": {
        (2025, 1): {
            "community": "Enero de mudanzas: Instagram creció con las fotos de vecinos de la torre 1 y LinkedIn con el balance de "
                         "2024. Facebook, estable, sigue siendo la red de los propietarios de más de 50 años.",
            "atencion": _AT_PRE, "derivados": _DER_PRE,
            "learn": [("Los vecinos son el mejor contenido", "Las fotos del muelle y del parque tomadas por vecinos superaron a las "
                       "piezas institucionales. Proponemos pedir autorización de imagen a cinco familias para una serie de "
                       "testimonios."),
                      ("Expensas por mensaje directo", "Uno de cada cinco mensajes fue por expensas o servicios de la torre 1. "
                       "Proponemos un carrusel de preguntas frecuentes y derivar a la administración con un mensaje modelo.")],
            "next": ["Avance de obra (13/2): estudio de suelos de la torre 2.", "San Valentín (14/2): post de una pareja de "
                     "vecinos del 4° C.", "Status con Lorena el miércoles 12/2: calendario y aprobaciones pendientes.",
                     "Grilla de febrero enviada para aprobación el 28/01."],
            "needs": ["Fotos de la entrega de llaves en alta.", "Autorizaciones de imagen de vecinos."],
        },
        (2025, 2): {
            "community": "Mes tranquilo y de verano: Instagram sumó con la pileta y el parque, y LinkedIn sigue creciendo más que "
                         "las otras redes en proporción. Facebook casi sin cambios.",
            "atencion": _AT_PRE, "derivados": _DER_PRE,
            "learn": [("El verano se comparte", "Las piezas de pileta, kayak y atardecer se compartieron el doble que el resto. "
                       "Para marzo sumamos contenido de otoño en el Delta para no depender del verano."),
                      ("Aprobaciones en 48 horas", "Con el status del 12/2 las aprobaciones bajaron a dos días hábiles. Pedimos "
                       "sostenerlo para publicar el avance de obra con fotos de la semana.")],
            "next": ["8M (8/3): mujeres del equipo técnico, también en LinkedIn.", "Avance de obra (13/3): proyecto ejecutivo de "
                     "la torre 2, con Paula Iriarte.", "Día Mundial del Agua (22/3): el parque y el río.",
                     "Primer post de la lista de espera de la torre 2.", "Grilla de marzo enviada para aprobación el 25/02."],
            "needs": ["Aprobación de Paula para las fotos del estudio.", "Link de la lista de espera de la torre 2."],
        },
        (2025, 3): {
            "community": "Instagram creció con el teaser de la lista de espera de la torre 2, que trajo seguidores nuevos de "
                         "zona norte. LinkedIn sumó con el 8M. Facebook estable.",
            "atencion": _AT_PRE, "derivados": _DER_PRE,
            "learn": [("La torre 2 ya genera interés", "El post «Se viene la torre 2» fue el más comentado del mes sin mostrar un "
                       "render. Hay demanda acumulada: conviene sostener la lista de espera hasta el lanzamiento."),
                      ("El 8M funcionó en LinkedIn", "La pieza del equipo técnico fue la más compartida en LinkedIn. Las historias "
                       "del equipo funcionan mejor que los saludos de fecha.")],
            "next": ["Avance de obra (10/4): limpieza del lote de la torre 2.", "Expo Vivienda Norte: post y LinkedIn desde el stand.",
                     "Semana Santa: piezas del Delta; el 2/4 no se publica.", "Grilla de abril enviada para aprobación el 26/03."],
            "needs": ["Número de stand y horarios de la expo.", "Fotos del lote antes de la limpieza."],
        },
        (2025, 4): {
            "community": "Abril con la expo y el otoño en el Delta: LinkedIn creció más que Instagram en proporción. Las preguntas por la "
                         "torre 2 ya superan a las de la torre 1 en mensajes directos.",
            "atencion": _AT_PRE, "derivados": _DER_PRE,
            "learn": [("La expo se ve en LinkedIn", "Las piezas desde el stand rindieron en LinkedIn y casi nada en Facebook. "
                       "Para eventos, LinkedIn e historias de Instagram; no hace falta post en Facebook."),
                      ("El remo convoca", "Las piezas de clubes de remo y regatas igualaron a las de verano. El pilar Barrio se "
                       "sostiene todo el año.")],
            "next": ["Día del Trabajador (1/5): equipo de mantenimiento de la torre 1.", "Avance de obra (15/5): cerco y obrador "
                     "de la torre 2.", "Brief de lanzamiento de la torre 2: reunión el martes 6/5 en el showroom (proyecto aparte).",
                     "Grilla de mayo enviada para aprobación el 25/04."],
            "needs": ["Fotos del cerco y del obrador.", "Confirmar asistentes a la reunión del 6/5."],
        },
        (2025, 5): {
            "community": "Mayo fue el mejor mes del año en interacciones, con las historias de la lista de espera de la torre 2. LinkedIn pasó los "
                         "4.300 seguidores. Facebook estable.",
            "atencion": _AT_PRE, "derivados": _DER_PRE,
            "learn": [("La lista de espera funciona", "Más de 300 personas se anotaron antes del lanzamiento (dato de Martín). Las "
                       "historias con link de abril y el post de mayo trajeron la mayoría de las inscripciones."),
                      ("Fotos de obra con contexto", "El avance del cerco tuvo más interacción cuando mostramos el río de fondo. "
                       "Proponemos que cada informe de obra incluya una foto con el río.")],
            "next": ["Lanzamiento de la torre 2 (P-25-07), aprobado el 5/6: kick-off el lunes 9/6 en el showroom.",
                     "Jornada de dron en la semana del 30/6 para las vistas de los pisos 5, 9 y 13.",
                     "Día del Medio Ambiente (5/6) y Día del Padre (15/6).", "Avance de obra (12/6): replanteo.",
                     "Grilla de junio enviada para aprobación el 27/05."],
            "needs": ["Fecha del kick-off con Martín.", "Permiso de acceso a la obra para el dron."],
        },
        (2025, 6): {
            "community": "Junio previo al lanzamiento: menos interacciones que mayo, con un calendario más institucional. "
                         "LinkedIn sigue creciendo con el equipo y la posventa.",
            "atencion": _AT_PRE, "derivados": _DER_PRE,
            "learn": [("Menos producto antes del lanzamiento", "Sin novedades de producto el alcance bajó. Es esperable: en julio "
                       "arranca la preventa y el calendario se carga de torre 2."),
                      ("El Día del Padre fue de vecinos", "El post del SUM reservado para el Día del Padre fue el más comentado. "
                       "Las fechas rinden cuando las protagonizan los vecinos.")],
            "next": ["Preventa a propietarios de la torre 1 desde el lunes 14/7: 7 publicaciones de campaña fuera del abono.",
                     "Teasers «Más río» y nueva identidad de Ribera Norte (28/7).", "Avance de obra (10/7): vallado con la "
                     "identidad nueva.", "Día del Amigo (20/7) y de la Construcción (22/7).",
                     "Grilla de julio enviada el 25/06."],
            "needs": ["Aprobación de la identidad antes del 11/7.", "Base de propietarios para el mailing."],
        },
        (2025, 7): {
            "community": "Julio de teasers: Instagram sumó seguidores con «Más río» y la nueva identidad. Los propietarios de la "
                         "torre 1 compartieron la preventa en sus historias.",
            "atencion": _AT_LAN, "derivados": _DER_T2,
            "learn": [("Los teasers generan expectativa", "Los teasers sin render tuvieron más comentarios que cualquier pieza "
                       "del semestre. El público de la torre 2 ya nos sigue antes del lanzamiento."),
                      ("Propietarios, primer canal", "La preventa por mail y WhatsApp trajo las primeras reservas antes del 4/8. "
                       "Las piezas para propietarios conviene reforzarlas en historias.")],
            "next": ["Lanzamiento abierto el lunes 4/8 con pauta digital en Meta y Google (M-01, agosto).",
                     "Campaña: 3 reels y 11 piezas fuera del abono, con las vistas de dron de los pisos 5, 9 y 13.",
                     "Avance de obra (14/8): pilote de prueba.", "Día del Niño (17/8).",
                     "Grilla de agosto enviada el 28/07."],
            "needs": ["Landing online el 1/8.", "Disponibilidad actualizada para el 4/8."],
        },
        (2025, 8): {
            "community": "El mes del lanzamiento: las tres redes tuvieron su mejor mes del año, con la campaña y la pauta. "
                         "Instagram sumó cerca de 400 seguidores y Facebook volvió a crecer.",
            "atencion": _AT_LAN, "derivados": _DER_T2,
            "resumen_extra": "La pauta del lanzamiento (M-01, Meta y Google) corrió del 4 al 31/8; sus resultados van en el "
                             "reporte de cierre del proyecto. En agosto entraron 312 consultas al CRM (dato de Ventas).",
            "reels_note": "Los 3 reels del mes son de la campaña de lanzamiento (P-25-07), fuera del abono: el abono de Ribera no "
                          "incluye reels.",
            "learn": [("Más río funcionó", "Las vistas reales con dron fueron lo más compartido del mes. La meta de preventa (25 "
                       "reservas al 31/8) se superó: 26 al 28/8."),
                      ("Picos de mensajes", "Con la pauta, los mensajes se triplicaron los fines de semana. Sumamos respuesta los "
                       "sábados de 10 a 14 h hasta fin de septiembre.")],
            "next": ["Torre 1 vendida (4/9): post de agradecimiento.", "Cuenta regresiva del precio de preventa (hasta el 30/9).",
                     "Avance de obra (11/9) y Primavera (21/9).", "Charla de Paula Iriarte en la facultad (LinkedIn).",
                     "Grilla de septiembre enviada el 26/08."],
            "needs": ["Reservas al 31/8 para el reporte de cierre.", "Fotos de la unidad modelo."],
        },
        (2025, 9): {
            "community": "Después del lanzamiento, septiembre volvió al ritmo habitual: Instagram creció menos que en agosto pero "
                         "retuvo a los seguidores nuevos. LinkedIn sumó con la charla de Paula en la facultad y la pieza de seguridad e higiene.",
            "atencion": _AT_LAN, "derivados": _DER_T2,
            "learn": [("Sin pauta, la mitad de consultas", "En septiembre entraron 154 consultas al CRM, contra 312 en agosto. "
                       "Las redes sostienen el interés, pero la pauta multiplica las consultas."),
                      ("La torre 1 vendida es un argumento", "El post de la torre 1 vendida fue el más comentado del mes. Lo "
                       "usamos como prueba de confianza en las piezas de la torre 2.")],
            "next": ["Inicio de obra de la torre 2 y primeros pilotes: avance del 16/10.", "Pauta de la cuenta para las unidades "
                     "disponibles de la torre 2 en octubre y noviembre (M-03).", "Post de las 30 unidades vendidas.",
                     "Día de la Madre (19/10).", "Grilla de octubre enviada el 25/09."],
            "needs": ["Cifra de ventas al 15/10.", "Fotos del acto de inicio de obra."],
        },
        (2025, 10): {
            "community": "Octubre con pauta de la cuenta: Instagram y Facebook crecieron más que en septiembre y LinkedIn pasó los "
                         "4.800 seguidores con el inicio de obra.",
            "atencion": _AT_T2, "derivados": _DER_T2,
            "resumen_extra": "Este mes corrió la pauta de la cuenta (M-03) para las unidades disponibles de la torre 2, sin "
                             "proyecto asociado. En octubre entraron 238 consultas al CRM.",
            "learn": [("El inicio de obra da confianza", "El carrusel del inicio de obra fue el más guardado. Los compradores "
                       "quieren ver que la obra avanza: sostenemos el informe mensual con porcentaje certificado."),
                      ("30 de 72 se comparte", "El post de las 30 unidades vendidas tuvo el doble de compartidos que el promedio. "
                       "Los hitos de ventas funcionan como prueba social.")],
            "next": ["Avance de obra (13/11): 96 pilotes y la grúa torre.", "Sigue la pauta M-03 en noviembre.",
                     "Proveedores locales: 5 historias, en LinkedIn.", "Grilla de noviembre enviada el 28/10."],
            "needs": ["Fotos de la grúa montándose.", "Disponibilidad actualizada a mitad de mes."],
        },
        (2025, 11): {
            "community": "Noviembre con la grúa: la foto de la grúa al atardecer fue de lo más compartido. Las tres redes crecieron "
                         "con la pauta de la cuenta, que cerró el 30/11.",
            "atencion": _AT_T2, "derivados": _DER_T2,
            "resumen_extra": "Segundo y último mes de la pauta de la cuenta (M-03). Entraron 221 consultas al CRM.",
            "learn": [("La grúa es un símbolo", "La grúa torre se volvió la imagen de la obra: los vecinos la fotografían y nos "
                       "etiquetan. La sumamos como fondo de las piezas de producto."),
                      ("Pauta corta, efecto largo", "Con dos meses de pauta las consultas se mantuvieron arriba de 200 por mes. "
                       "Para 2026 proponemos pauta en los meses de hitos de obra.")],
            "next": ["Avance de obra (11/12): hormigonado de la platea.", "Un año de la torre 1 (16/12).", "Navidad (24/12) y "
                     "saludo de fin de año (31/12).", "Grilla de diciembre enviada el 25/11."],
            "needs": ["Fotos de la platea en alta.", "Saludo de fin de año del directorio (opcional)."],
        },
        (2025, 12): {
            "community": "Diciembre más tranquilo en consultas (97 en el CRM), pero con buena interacción en el aniversario de la "
                         "torre 1 y en Navidad. Instagram y LinkedIn crecieron parejo.",
            "atencion": _AT_T2, "derivados": _DER_T2,
            "learn": [("El aniversario emocionó", "El post del primer año de la torre 1 fue el más comentado del mes, con mensajes "
                       "de vecinos. Las historias de vecinos siguen siendo el mejor contenido."),
                      ("Diciembre baja consultas", "Sin pauta y con fiestas, las consultas cayeron a menos de la mitad. Es "
                       "estacional: enero suele seguir bajo.")],
            "next": ["Avance de obra (15/1): losa de planta baja.", "Verano en Ribera Norte: pileta, cine en el parque y "
                     "huerta.", "«Grupo Ribera en números 2025» en LinkedIn.", "Grilla de enero enviada el 26/12."],
            "needs": ["Cifra de ventas al 31/12.", "Fotos de la primera losa."],
        },
        (2026, 1): {
            "community": "Enero de verano: Instagram creció con la pileta y el cine en el parque. LinkedIn sumó con el balance "
                         "2025. Facebook estable.",
            "atencion": _AT_T2, "derivados": _DER_T2,
            "learn": [("La primera losa se celebra", "El avance de la losa de planta baja tuvo más guardados que cualquier informe "
                       "anterior. Los compradores ya ven el edificio."),
                      ("Verano sin pauta", "Con 64 consultas en el CRM, enero fue el mes más bajo desde el lanzamiento. El "
                       "contenido de vecinos sostuvo el alcance sin pauta.")],
            "next": ["Post «47 de 72» (5/2).", "Avance de obra (12/2): losa del 1° piso.", "San Valentín (14/2): pareja "
                     "compradora de la torre 2.", "Brief del nuevo desarrollo el jueves 19/2 en Nordelta (proyecto aparte).",
                     "Grilla de febrero enviada el 27/01."],
            "needs": ["Autorización de imagen de la pareja.", "Cifra de ventas al 31/1."],
        },
        (2026, 2): {
            "community": "Febrero con buen alcance de los hitos de ventas: el «47 de 72» se compartió entre compradores. LinkedIn "
                         "superó los 5.200 seguidores.",
            "atencion": _AT_T2, "derivados": _DER_T2,
            "learn": [("Los números convencen", "El post de las 47 unidades vendidas tuvo el mejor alcance del mes. Los hitos "
                       "de ventas, con dato confirmado por Martín, son el contenido que más compartidos trae."),
                      ("Preguntas de compradores", "Crecen los mensajes de compradores sobre la obra. Proponemos un carrusel "
                       "trimestral de preguntas frecuentes y derivarlos a Proyecto.")],
            "next": ["8M (8/3): la jefa de obra de la torre 2.", "Avance de obra (12/3): losas del 2° y 3° piso.",
                     "Día Mundial del Agua (22/3). El 24/3 no se publica.", "Ribera Sur: versión final de la propuesta al "
                     "directorio el 11/3.", "Grilla de marzo enviada el 24/02."],
            "needs": ["Fotos de Carolina Duarte en obra.", "Definir si los videos de obra de Ribera Sur entran al abono."],
        },
        (2026, 3): {
            "community": "Marzo con la torre 2 en el 3° piso y el 8M de Carolina Duarte, la pieza más compartida en LinkedIn. "
                         "Instagram creció en línea con febrero.",
            "atencion": _AT_T2, "derivados": _DER_T2,
            "learn": [("Personas de la obra", "La historia de la jefa de obra superó a cualquier pieza institucional. La obra "
                       "contada por su gente rinde más que los datos técnicos."),
                      ("Lo que viene en abril", "Desde el 20/4 conviven el abono y la campaña de Ribera Sur. Separamos las "
                       "piezas de campaña en la grilla para que se vean y se reporten aparte.")],
            "next": ["Lanzamiento de Ribera Sur el 20/4: landing, reel y primera tanda de pauta (M-05, del 20/4 al 3/5).",
                     "Campaña: 9 publicaciones en abril, fuera del abono.", "Avance de obra (16/4): losa del 4° piso.",
                     "El 2/4 no se publica.", "Grilla de abril enviada el 26/03."],
            "needs": ["Renders finales de Ribera Sur.", "Landing aprobada antes del 15/4."],
        },
        (2026, 4): {
            "community": "Abril con el lanzamiento de Ribera Sur: Instagram tuvo su mejor mes del abono y Facebook "
                         "sumó más de 500 seguidores, en buena parte de zona sur.",
            "atencion": _AT_RS, "derivados": _DER_RS,
            "resumen_extra": "La primera tanda de pauta de Ribera Sur (M-05, Meta y Google) corrió desde el 20/4 y cierra el 3/5.",
            "reels_note": "El reel del mes es de la campaña de lanzamiento de Ribera Sur (P-26-03), fuera del abono.",
            "learn": [("Zona sur no nos conocía", "Uno de cada tres seguidores nuevos es de Quilmes, Bernal o Berazategui. La "
                       "pieza «Quiénes somos» fue clave para presentar al grupo."),
                      ("Dos proyectos, una grilla", "Separar Ribera Norte y Ribera Sur por pilar evitó mezclar mensajes. "
                       "Sostenemos el informe de la torre 2 aunque la campaña tenga más alcance.")],
            "next": ["Apertura de la sala de Ribera Sur el sábado 2/5, con reel y vivo en historias.",
                     "Preventa 30 y 31/5, con la segunda tanda de pauta (M-05) del 27 al 31/5.",
                     "Campaña: 16 publicaciones en mayo.", "Avance de obra (14/5): losas del 5° y 6° piso.",
                     "Grilla de mayo enviada el 27/04."],
            "needs": ["Horarios de la sala confirmados.", "Autorizaciones para filmar la apertura."],
        },
        (2026, 5): {
            "community": "El mejor mes en interacciones del abono: apertura de la sala, preventa y pauta. Instagram sumó cerca "
                         "de 470 seguidores y Facebook más de 500.",
            "atencion": _AT_RS, "derivados": _DER_RS,
            "resumen_extra": "La segunda tanda de pauta (M-05) se activó el 27/5 para la preventa. Al 31/5, 27 familias "
                             "reservaron en Ribera Sur.",
            "reels_note": "Los 3 reels del mes son de la campaña de Ribera Sur (P-26-03), fuera del abono.",
            "learn": [("La sala se llena desde redes", "Las historias en vivo de la apertura y la preventa trajeron turnos el "
                       "mismo día. Para la sala, historias en vivo antes que posts."),
                      ("Vecinos de la costanera", "El reel con vecinos de Quilmes fue el más compartido de la campaña. En "
                       "zona sur funciona la gente del lugar más que el producto.")],
            "next": ["Arranca la obra de Ribera Sur: primer video de avance el 25/6, dentro del abono.",
                     "Post con las reservas de Ribera Sur a mitad de junio.", "Avance de obra (11/6): losa del 7° piso.",
                     "Medio Ambiente (5/6) y Día del Padre (21/6).", "Grilla de junio enviada el 26/05."],
            "needs": ["Cifra de reservas al 15/6.", "Acceso al lote para el dron."],
        },
        (2026, 6): {
            "community": "Junio volvió al ritmo del abono después de la campaña: Instagram retuvo a los seguidores de zona sur y "
                         "LinkedIn creció con el inicio de obra de Ribera Sur.",
            "atencion": _AT_2P, "derivados": _DER_RS,
            "piezas_det": "Incluye el video de avance de Ribera Sur (25/6), que se publica como reel.",
            "learn": [("34 reservas, meta cumplida", "Con 34 reservas al 15/6, Ribera Sur superó la meta de 30 al 30/6. El post "
                       "del número se llenó de felicitaciones de compradores."),
                      ("Video de obra en el abono", "El primer video de avance de Ribera Sur rindió como un reel de campaña. "
                       "Sostenemos un video por mes, como se acordó el 11/3.")],
            "next": ["Día del Arquitecto (1/7), Día del Amigo (20/7) y de la Construcción (22/7).", "Avance de obra (16/7): "
                     "losa del 8° piso.", "Ribera Sur: video de avance (28/7).", "Grilla de julio enviada el 25/06."],
            "needs": ["Fotos de la losa del 8° piso.", "Dato de personal en obra para el 22/7."],
        },
        (2026, 7): {
            "community": "Julio de invierno: Instagram creció con las fechas y el avance de obra. LinkedIn sumó con «Dos obras en "
                         "marcha». Facebook estable.",
            "atencion": _AT_2P, "derivados": _DER_RS,
            "piezas_det": "Incluye el video de avance de Ribera Sur (28/7).",
            "learn": [("La Construcción, en LinkedIn", "El post del 22/7 con 190 personas en obra fue el más compartido en "
                       "LinkedIn del año. Las cifras del equipo funcionan mejor que los saludos."),
                      ("Vacaciones con menos consultas", "Las consultas bajaron en vacaciones de invierno. Reforzamos el "
                       "contenido de Barrio y de vecinos, que no depende de la decisión de compra.")],
            "next": ["Día del Niño (16/8): dibujos de hijos de compradores.", "Avance de obra (13/8): losa del 9° piso.",
                     "Ribera Sur: video de avance (27/8).", "Grilla de agosto enviada el 28/07."],
            "needs": ["Dibujos escaneados de los chicos.", "Autorizaciones de las familias."],
        },
        (2026, 8): {
            "community": "Agosto con buen alcance del Día del Niño y del avance de obra. Las tres redes crecieron en línea con el "
                         "promedio del año.",
            "atencion": _AT_2P, "derivados": _DER_RS,
            "piezas_det": "Incluye el video de avance de Ribera Sur (27/8).",
            "learn": [("Familias que compran", "Los dibujos del Día del Niño fueron la pieza más comentada. Muestran a quién "
                       "le estamos construyendo la casa."),
                      ("Ribera Sur crece en pozo", "Las preguntas por Ribera Sur ya superan a las de la torre 2 en mensajes. "
                       "Sumamos historias de la sala para septiembre.")],
            "next": ["La sala de Ribera Sur abre también los lunes desde el 1/9.", "2 ambientes agotados en el edificio A "
                     "(post del 3/9).", "Avance de obra (10/9): losa del 10° piso.", "Primavera (21/9) y video de Ribera "
                     "Sur (24/9).", "Grilla de septiembre enviada el 26/08."],
            "needs": ["Confirmar horario de los lunes.", "Disponibilidad del edificio A al 1/9."],
        },
        (2026, 9): {
            "community": "Septiembre con la torre 2 en el 10° piso y los 2 ambientes del edificio A agotados. LinkedIn pasó los "
                         "6.200 seguidores; Instagram, cerca de 19.000.",
            "atencion": _AT_2P, "derivados": _DER_RS,
            "piezas_det": "Incluye el video de avance de Ribera Sur (24/9).",
            "learn": [("Agotado es noticia", "El post de los 2 ambientes agotados en el edificio A generó consultas por el "
                       "edificio B. Las piezas de escasez funcionan cuando el dato es real."),
                      ("Primavera de las dos riberas", "La pieza de Primavera en pantalla dividida Norte/Sur tuvo buen alcance "
                       "en los dos públicos. Repetimos el formato en fechas clave.")],
            "next": ["Post de las 56 reservas de Ribera Sur (6/10).", "Avance de obra (15/10): losa del 11° piso y fachada.",
                     "Día de la Madre (18/10): tres generaciones.", "Status con Lorena el 9/10.",
                     "Grilla de octubre enviada el 25/09."],
            "needs": ["Cifra de reservas al 30/9.", "Autorización de la familia Peralta."],
        },
        (2026, 10): {
            "community": "Octubre con la fachada de la torre 2 y el Día de la Madre, la pieza más comentada del mes. Las tres "
                         "redes crecieron; LinkedIn, otra vez la que más en proporción.",
            "atencion": _AT_2P, "derivados": _DER_RS,
            "piezas_det": "Incluye el video de avance de Ribera Sur (27/10).",
            "learn": [("La fachada cambia la conversación", "Con la fachada en marcha bajaron las preguntas sobre plazos y "
                       "subieron las de terminaciones. Proponemos un carrusel de terminaciones para noviembre."),
                      ("Un año de obra", "El carrusel «Un año de obra» fue el más guardado del mes: los compradores siguen la "
                       "obra desde el primer pilote.")],
            "next": ["Avance de obra (12/11): losa del 12° piso.", "Ribera Sur: platea del edificio A (26/11).",
                     "El obrador de Ribera Sur por dentro y la fachada de la torre 2.", "Grilla de noviembre enviada el 27/10."],
            "needs": ["Disponibilidad de Ribera Sur al 31/10.", "Fotos de la fachada en alta."],
        },
    },
}
