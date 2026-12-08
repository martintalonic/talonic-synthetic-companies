"""Brote Sur - media plans M-01 to M-04 and M-06 (Florencia Giménez's template, same keys as clientes.PLAN_M05).
Every plan ties to the truth: Meta and Google lines add up to pauta.csv, the card lines of gastos_tarjeta.csv (25 and 26
of each month) add up to gasto_total, and the re-billing invoice (origen pauta) is the billed investment plus the 10% fee.

- M-01 Grupo Ribera, launch of Ribera Norte torre 2 (P-25-07): open launch Mon 4/8/2025, ad spend 4 to 31/8.
- M-02 Lácteos del Plata, Del Plata Sin Lactosa (P-25-09): teaser 25/8/2025, launch 1/9, close 30/9. Plazas Córdoba,
  Rosario, Mendoza and AMBA; adults 30-60 plus a search audience («leche sin lactosa», «intolerancia»).
- M-03 Grupo Ribera, account-level ad spend for the units left in torre 2 (no project), October and November 2025.
- M-04 Bodega Cuesta Alta, Vendimia 2026 «Viernes de cosecha» (P-26-02): ad spend in Gran Mendoza from 2/3/2026.
- M-06 Lácteos del Plata, Día del Niño 2026 «La merienda más larga» (P-26-09): up to ARS 7.5 M from 27/7 to 16/8/2026,
  adults 25-50, children's channels, programs and audiences excluded (brief MKT-F-07, Ley 27.642).
"""
import datetime as dt

D_ = dt.date

# (id, tanda, plataforma, campaña, objetivo, ubicaciones, audiencia, inversión, modelo, costo unitario, resultado)
PLAN_M01 = {
    "titulo": "Lanzamiento Ribera Norte torre 2", "client": "R3", "version": "v3",
    "periodo": "04/08/2025 al 31/08/2025",
    "geo": "Tigre, San Fernando, San Isidro, Vicente López, Escobar y Pilar (+ CABA norte en búsqueda)",
    "tandas": [("T1", "Lanzamiento abierto: landing, video de dron y formulario", D_(2025, 8, 4), D_(2025, 8, 17)),
               ("T2", "Showroom (lun a sáb 10 a 18 h) y cuotas en pesos, precio de preventa", D_(2025, 8, 18), D_(2025, 8, 31))],
    "lineas": [
        ("M1", "T1", "Meta Ads", "Torre 2 - formulario de contacto", "Clientes potenciales", "Feed, Reels y Stories (IG + FB)",
         "30-65 años · zona norte · intereses: inversión inmobiliaria, departamentos, náutica · excluye propietarios torre 1",
         1100000, "CPL", 9500, "leads"),
        ("M2", "T1", "Meta Ads", "Video dron «Subí al piso 13»", "Alcance / ThruPlay", "Reels y Stories",
         "25-65 años · zona norte + CABA norte (Belgrano, Núñez, Saavedra)", 500000, "CPM", 2400, "impresiones"),
        ("M3", "T1", "Meta Ads", "Mensajes al WhatsApp del showroom", "Mensajes", "Feed y Stories (IG + FB)",
         "30-65 años · Tigre, San Fernando y San Isidro", 300000, "Costo por conversación", 3800, "conversaciones"),
        ("G1", "T1", "Google Ads", "Búsqueda - genéricas y marca", "Clientes potenciales (landing)", "Red de Búsqueda",
         "«departamentos en Tigre», «departamentos frente al río», «departamentos en pozo zona norte», marca Ribera",
         700000, "CPC", 420, "clics"),
        ("G2", "T1", "Google Ads", "YouTube in-stream 20\" (dron)", "Vistas de video", "YouTube in-stream omitible",
         "25-65 años · zona norte · intereses: bienes raíces, náutica", 300000, "CPV", 35, "vistas"),
        ("M4", "T2", "Meta Ads", "Agendá tu visita al showroom", "Clientes potenciales", "Feed, Reels y Stories (IG + FB)",
         "30-65 años · zona norte · excluye leads de T1", 500000, "CPL", 9000, "leads"),
        ("M5", "T2", "Meta Ads", "Remarketing simulador de cuotas", "Clientes potenciales", "Feed y Stories",
         "Visitantes de la landing y del simulador (30 d) + vistas del video al 50%", 200000, "CPL", 6500, "leads"),
        ("G3", "T2", "Google Ads", "Búsqueda - marca, Tigre y cuotas en pesos", "Clientes potenciales (landing)", "Red de Búsqueda",
         "Marca Ribera / Ribera Norte + «departamentos en cuotas en pesos», «departamentos Tigre»", 400000, "CPC", 440, "clics"),
        ("G4", "T2", "Google Ads", "YouTube bumper 6\"", "Alcance", "YouTube bumper",
         "25-65 años · zona norte", 200000, "CPM", 2000, "impresiones"),
    ],
    "versiones": [(D_(2025, 7, 21), "v1", "Borrador interno: ARS 5 millones, tres tandas (preventa a propietarios, lanzamiento y "
                                          "septiembre)."),
                  (D_(2025, 7, 25), "v2", "Enviado a Lorena Báez y Martín (Comercial): ARS 4,5 millones solo en agosto, en dos "
                                          "tandas. La preventa a propietarios va sin pauta (sale por WhatsApp)."),
                  (D_(2025, 7, 29), "v3", "Aprobado por Lorena por mail (29/7): ARS 4,2 millones. Se saca la línea de display y se "
                                          "suma WhatsApp del showroom en T1, a pedido de Comercial.")],
    "guardado": dt.datetime(2025, 9, 2, 12, 20),
    "name": "Plan medios Ribera Norte T2 - agosto 25 (v3 OK Lorena)", "aprobada": "aprobada 29/07/2025",
    "preparo": "bs14", "cuenta": "bs07",
    "refact": {"T1": True, "T2": True},
    "prev_fact": {"T1": D_(2025, 9, 1), "T2": D_(2025, 9, 1)},
    "tarjeta": lambda d: ("T1 / T2", "Saldo prepago: consumo de T1 y carga para T2 hasta el 31/8"),
    "pendiente_nota": "",
    "weeks": (D_(2025, 8, 4), 4),
    "notes": [("K6", "Facu: OK de Lorena por mail el 29/7 (RE: Plan de medios torre 2 - v3)"),
              ("G8", "Martín pidió que el WhatsApp lo atienda el showroom, no la recepción de la oficina")],
}

PLAN_M02 = {
    "titulo": "Lanzamiento Del Plata Sin Lactosa", "client": "R1", "version": "v2",
    "periodo": "25/08/2025 al 30/09/2025", "geo": "Córdoba, Rosario, Mendoza y AMBA",
    "tandas": [("T1", "Teaser sin marca (25 al 31/8)", D_(2025, 8, 25), D_(2025, 8, 31)),
               ("T2", "Lanzamiento: spot, reels «Primeras veces» y buscador de puntos de venta", D_(2025, 9, 1), D_(2025, 9, 30))],
    "lineas": [
        ("M1", "T1", "Meta Ads", "Teaser «Algo nuevo llega a la heladera»", "Alcance", "Feed, Reels y Stories (IG + FB)",
         "Adultos 30-60 · Córdoba, Rosario, Mendoza y AMBA", 600000, "CPM", 1800, "impresiones"),
        ("G1", "T1", "Google Ads", "YouTube bumper 6\" teaser", "Alcance", "YouTube bumper",
         "Adultos 30-60 · cuatro plazas", 400000, "CPM", 1900, "impresiones"),
        ("M2", "T2", "Meta Ads", "Spot 20\" Sin Lactosa", "Reproducciones de video (ThruPlay)", "Reels, Feed y Stories",
         "Adultos 30-60 · cuatro plazas", 1200000, "Costo por ThruPlay", 22, "ThruPlays"),
        ("M3", "T2", "Meta Ads", "Reels «Primeras veces» (5 recetas)", "Alcance", "Reels y Stories",
         "Adultos 30-60 · intereses: cocina, desayunos, vida saludable", 800000, "CPM", 1600, "impresiones"),
        ("M4", "T2", "Meta Ads", "Tráfico al buscador de puntos de venta", "Tráfico (landing)", "Feed y Stories",
         "Adultos 30-60 · público «intolerancia a la lactosa» (intereses y comportamiento)", 600000, "CPC", 95, "clics"),
        ("M5", "T2", "Meta Ads", "Remarketing video y landing", "Tráfico (landing)", "Feed y Stories",
         "Vistas del spot al 75% y visitantes de la landing (14 d)", 400000, "CPC", 80, "clics"),
        ("G2", "T2", "Google Ads", "YouTube in-stream 20\"", "Vistas de video", "YouTube in-stream omitible",
         "Adultos 30-60 · cuatro plazas · intereses: cocina y alimentación", 1000000, "CPV", 30, "vistas"),
        ("G3", "T2", "Google Ads", "Búsqueda - «leche sin lactosa» e intolerancia", "Tráfico (landing)", "Red de Búsqueda",
         "«leche sin lactosa», «yogur sin lactosa», «intolerancia a la lactosa», marca Del Plata", 600000, "CPC", 140, "clics"),
        ("G4", "T2", "Google Ads", "Display - recetas y bienestar", "Alcance", "Red de Display (sitios de cocina y salud)",
         "Adultos 30-60 · cuatro plazas · contextual: recetas, digestión", 400000, "CPM", 900, "impresiones"),
    ],
    "versiones": [(D_(2025, 7, 31), "v1", "Borrador: ARS 6 millones, 70% Meta / 30% Google, sin teaser pautado."),
                  (D_(2025, 8, 6), "v2", "Aprobado por Gabi por mail (6/8): 60/40 con YouTube, teaser pautado desde el 25/8. "
                                         "Los textos de búsqueda y de display los valida Calidad (Ing. Ferrero) antes de salir.")],
    "guardado": dt.datetime(2025, 10, 3, 10, 5),
    "name": "PLAN DE MEDIOS SIN LACTOSA LDP M-02 v2 final", "aprobada": "aprobada 06/08/2025",
    "preparo": "bs14", "cuenta": "bs06",
    "refact": {"T1": True, "T2": True},
    "prev_fact": {"T1": D_(2025, 9, 1), "T2": D_(2025, 10, 1)},
    "estado": {"T1": "Facturada 03/10 (junto con T2)"},
    "tarjeta": lambda d: (("T1 / T2", "Teaser y carga anticipada para el lanzamiento del 1/9") if d.month == 8
                          else ("T2", "Consumo de septiembre: lanzamiento hasta el cierre del 30/9")),
    "pendiente_nota": "",
    "weeks": (D_(2025, 8, 25), 6),
    "notes": [("K6", "Agus: OK de Gabi por mail el 6/8. Los textos de búsqueda pasan por Calidad (Ing. Ferrero)."),
              ("G13", "Público aparte: «leche sin lactosa» / «intolerancia», como en la propuesta")],
}

PLAN_M03 = {
    "titulo": "Ribera Norte torre 2 - unidades disponibles", "client": "R3", "version": "v2",
    "periodo": "06/10/2025 al 30/11/2025", "geo": "Tigre, San Fernando, San Isidro, Vicente López, Escobar y Pilar",
    "tandas": [("T1", "Unidades disponibles e inicio de obra", D_(2025, 10, 6), D_(2025, 11, 2)),
               ("T2", "Cuotas en pesos y la grúa en obra", D_(2025, 11, 3), D_(2025, 11, 30))],
    "lineas": [
        ("M1", "T1", "Meta Ads", "Unidades disponibles - formulario", "Clientes potenciales", "Feed, Reels y Stories (IG + FB)",
         "30-65 años · zona norte · prioridad 2 y 3 ambientes · excluye leads de agosto", 900000, "CPL", 9000, "leads"),
        ("M2", "T1", "Meta Ads", "Remarketing leads de agosto sin visita", "Clientes potenciales", "Feed y Stories",
         "Leads de M-01 sin visita al showroom + visitantes de la landing (60 d)", 300000, "CPL", 6000, "leads"),
        ("M3", "T1", "Meta Ads", "Video inicio de obra y pilotes", "Alcance / ThruPlay", "Reels y Stories",
         "25-65 años · zona norte", 300000, "CPM", 2300, "impresiones"),
        ("G1", "T1", "Google Ads", "Búsqueda - genéricas zona norte", "Clientes potenciales (landing)", "Red de Búsqueda",
         "«departamentos en Tigre», «departamentos en pozo», «2 ambientes frente al río», marca Ribera", 700000, "CPC", 430,
         "clics"),
        ("G2", "T1", "Google Ads", "Display remarketing", "Clientes potenciales (landing)", "Red de Display",
         "Visitantes de la landing (60 d) sin formulario", 300000, "CPM", 1200, "impresiones"),
        ("M4", "T2", "Meta Ads", "Cuotas en pesos - formulario", "Clientes potenciales", "Feed, Reels y Stories (IG + FB)",
         "30-65 años · zona norte + CABA norte · intereses: inversión, ahorro en ladrillos", 1000000, "CPL", 9200, "leads"),
        ("M5", "T2", "Meta Ads", "Mensajes al WhatsApp del showroom", "Mensajes", "Feed y Stories",
         "30-65 años · Tigre, San Fernando y San Isidro", 500000, "Costo por conversación", 3900, "conversaciones"),
        ("G3", "T2", "Google Ads", "Búsqueda - marca y cuotas", "Clientes potenciales (landing)", "Red de Búsqueda",
         "Marca Ribera / Ribera Norte + «departamentos en cuotas en pesos», «departamentos Tigre»", 700000, "CPC", 450, "clics"),
        ("G4", "T2", "Google Ads", "YouTube in-stream 20\" (grúa y avance)", "Vistas de video", "YouTube in-stream omitible",
         "25-65 años · zona norte", 300000, "CPV", 36, "vistas"),
    ],
    "versiones": [(D_(2025, 9, 26), "v1", "Propuesta a Lorena: ARS 5 millones en octubre y noviembre para las unidades que quedan "
                                          "de la torre 2. Sin proyecto: se factura como pauta de la cuenta."),
                  (D_(2025, 10, 1), "v2", "Aprobado por Lorena (1/10). Prioridad 2 y 3 ambientes; Comercial pide sumar WhatsApp "
                                          "en noviembre y bajar display.")],
    "guardado": dt.datetime(2025, 12, 2, 9, 30),
    "name": "Ribera pauta oct-nov 2025 M-03", "aprobada": "aprobada 01/10/2025",
    "preparo": "bs14", "cuenta": "bs07",
    "refact": {"T1": True, "T2": True},
    "prev_fact": {"T1": D_(2025, 12, 1), "T2": D_(2025, 12, 1)},
    "tarjeta": lambda d: ("T1", "") if d.month == 10 else ("T2", ""),
    "pendiente_nota": "",
    "weeks": (D_(2025, 10, 6), 8),
    "notes": [("K6", "Facu: Lorena aprobó el 1/10. Se refactura todo junto al cierre de noviembre.")],
}

PLAN_M04 = {
    "titulo": "Vendimia 2026 - Viernes de cosecha", "client": "R2", "version": "v2",
    "periodo": "02/03/2026 al 31/03/2026",
    "geo": "Gran Mendoza: Capital, Godoy Cruz, Guaymallén, Las Heras, Maipú y Luján de Cuyo",
    "tandas": [("T1", "Reservas de los viernes de cosecha y preventa de Primer Corte", D_(2026, 3, 2), D_(2026, 3, 15)),
               ("T2", "Últimos viernes (20 y 27/3) y Primer Corte en vinotecas", D_(2026, 3, 16), D_(2026, 3, 31))],
    "lineas": [
        ("M1", "T1", "Meta Ads", "Reservas viernes de cosecha", "Clientes potenciales (reserva)", "Feed, Reels y Stories (IG + FB)",
         "25-60 años · Gran Mendoza · intereses: vino, gastronomía, enoturismo", 800000, "Costo por reserva", 4500, "reservas"),
        ("M2", "T1", "Meta Ads", "Reels «Manos de cosecha»", "Alcance", "Reels y Stories",
         "25-60 años · Gran Mendoza", 500000, "CPM", 1400, "impresiones"),
        ("G1", "T1", "Google Ads", "Búsqueda - enoturismo y Vendimia", "Tráfico (web de reservas)", "Red de Búsqueda",
         "«bodegas Luján de Cuyo», «almuerzo en bodega», «Vendimia 2026», marca Cuesta Alta", 500000, "CPC", 210, "clics"),
        ("G2", "T1", "Google Ads", "YouTube bumper 6\"", "Alcance", "YouTube bumper",
         "25-60 años · Gran Mendoza", 200000, "CPM", 1500, "impresiones"),
        ("M3", "T2", "Meta Ads", "Primer Corte - dónde comprarlo", "Tráfico (tienda y vinotecas)", "Feed y Stories",
         "25-60 años · Gran Mendoza · intereses: vino", 600000, "CPC", 110, "clics"),
        ("M4", "T2", "Meta Ads", "Remarketing reservas", "Clientes potenciales (reserva)", "Feed y Stories",
         "Visitantes de la web de reservas (30 d) + interacción con reels", 400000, "Costo por reserva", 3800, "reservas"),
        ("M5", "T2", "Meta Ads", "WhatsApp de Enoturismo (grupos)", "Mensajes", "Feed y Stories",
         "30-60 años · Gran Mendoza · empresas y grupos", 200000, "Costo por conversación", 2600, "conversaciones"),
        ("G3", "T2", "Google Ads", "Búsqueda - Primer Corte y marca", "Tráfico (tienda online)", "Red de Búsqueda",
         "«Primer Corte», «vino de la cosecha 2026», marca Cuesta Alta", 500000, "CPC", 190, "clics"),
        ("G4", "T2", "Google Ads", "Display - mapa a la bodega", "Alcance", "Red de Display",
         "25-60 años · Gran Mendoza · contextual: turismo y gastronomía", 300000, "CPM", 1100, "impresiones"),
    ],
    "versiones": [(D_(2026, 2, 12), "v1", "Borrador: ARS 4 millones en Mendoza y Córdoba, con Google al 50%."),
                  (D_(2026, 2, 19), "v2", "Aprobado por Ramiro (19/2): solo Gran Mendoza, 25-60 años. Elena (Enoturismo) pide "
                                          "una línea de WhatsApp para grupos en la segunda quincena.")],
    "guardado": dt.datetime(2026, 4, 6, 10, 40),
    "name": "Plan pauta Mendoza Vendimia 2026 - Cuesta Alta v2", "aprobada": "aprobada 19/02/2026",
    "preparo": "bs14", "cuenta": "bs06",
    "refact": {"T1": True, "T2": True},
    "prev_fact": {"T1": D_(2026, 4, 1), "T2": D_(2026, 4, 1)},
    "tarjeta": lambda d: ("T1 / T2", "Consumo de marzo (saldo prepago hasta el 31/3)"),
    "pendiente_nota": "",
    "weeks": (D_(2026, 3, 2), 5),
    "notes": [("K6", "Agus: Ramiro aprobó el 19/2. Cupos de los almuerzos: Elena los actualiza cada lunes.")],
}

PLAN_M06 = {
    "titulo": "Día del Niño 2026 - La merienda más larga", "client": "R1", "version": "v2",
    "periodo": "27/07/2026 al 16/08/2026", "geo": "Córdoba, Rosario, Mendoza y AMBA",
    "tandas": [("T1", "Salida: spot, reels y receta de la merienda", D_(2026, 7, 27), D_(2026, 8, 9)),
               ("T2", "Semana del Día del Niño (domingo 16/8)", D_(2026, 8, 10), D_(2026, 8, 16))],
    "lineas": [
        ("M1", "T1", "Meta Ads", "Spot 30\" «La merienda más larga»", "Reproducciones de video (ThruPlay)", "Reels, Feed y Stories",
         "Adultos 25-50 con hijos de 3 a 12 · cuatro plazas · excluye públicos de menores", 1200000, "Costo por ThruPlay", 24,
         "ThruPlays"),
        ("M2", "T1", "Meta Ads", "Reels de la campaña (3)", "Alcance", "Reels y Stories",
         "Adultos 25-50 · padres y madres · cuatro plazas", 900000, "CPM", 1700, "impresiones"),
        ("M3", "T1", "Meta Ads", "Tráfico a recetas de merienda", "Tráfico (landing)", "Feed y Stories",
         "Adultos 25-50 · intereses: cocina, recetas, supermercados", 600000, "CPC", 105, "clics"),
        ("G1", "T1", "Google Ads", "YouTube in-stream 15\"", "Vistas de video", "YouTube in-stream omitible",
         "Adultos 25-50 · padres · excluye canales y contenido infantil (lista de exclusión)", 1000000, "CPV", 32, "vistas"),
        ("G2", "T1", "Google Ads", "YouTube bumper 6\"", "Alcance", "YouTube bumper",
         "Adultos 25-50 · padres · excluye canales y contenido infantil", 400000, "CPM", 1800, "impresiones"),
        ("G3", "T1", "Google Ads", "Búsqueda - meriendas y marca", "Tráfico (landing)", "Red de Búsqueda",
         "«ideas de merienda», «merienda Día del Niño», marca Del Plata", 400000, "CPC", 150, "clics"),
        ("M4", "T2", "Meta Ads", "Recordación semana del Día del Niño", "Alcance", "Feed, Reels y Stories",
         "Adultos 25-50 con hijos · cuatro plazas", 1000000, "CPM", 1600, "impresiones"),
        ("M5", "T2", "Meta Ads", "Remarketing spot y landing", "Tráfico (landing)", "Feed y Stories",
         "Vistas del spot al 50% y visitantes de la landing (14 d)", 800000, "CPC", 90, "clics"),
        ("G4", "T2", "Google Ads", "YouTube in-stream 15\" (cierre)", "Vistas de video", "YouTube in-stream omitible",
         "Adultos 25-50 · padres · excluye canales y contenido infantil", 800000, "CPV", 32, "vistas"),
        ("G5", "T2", "Google Ads", "Búsqueda - Día del Niño", "Tráfico (landing)", "Red de Búsqueda",
         "«qué regalar Día del Niño merienda», «merienda para chicos», marca Del Plata", 400000, "CPC", 155, "clics"),
    ],
    "versiones": [(D_(2026, 6, 19), "v1", "Enviado a Gabi la semana siguiente a la propuesta: ARS 7,5 millones, 55% Meta / 45% "
                                          "Google, del 27/7 al 16/8."),
                  (D_(2026, 6, 30), "v2", "Ajustes de Silvia Correa (Legales): lista de exclusión de canales y contenido infantil "
                                          "en YouTube y públicos de menores en Meta. Queda 60/40."),
                  (D_(2026, 7, 3), "v2", "Aprobado por Gabi por mail (3/7), con el OK de Legales.")],
    "guardado": dt.datetime(2026, 9, 1, 16, 10),
    "name": "Plan de medios Día del Niño LDP 2026 (M-06) v2 aprobado", "aprobada": "aprobada 03/07/2026",
    "preparo": "bs14", "cuenta": "bs06",
    "refact": {"T1": True, "T2": True},
    "prev_fact": {"T1": D_(2026, 9, 1), "T2": D_(2026, 9, 1)},
    "tarjeta": lambda d: (("T1", "Carga anticipada antes de la salida del lunes 27/7") if d.month == 7
                          else ("T1 / T2", "Consumo de agosto: cierre de T1 (al 9/8) y T2 completa")),
    "pendiente_nota": "",
    "weeks": (D_(2026, 7, 27), 3),
    "notes": [("K6", "Agus: OK de Gabi el 3/7. Exclusiones de públicos infantiles revisadas por Silvia Correa (Legales)."),
              ("G9", "Ley 27.642: nada de canales, programas ni públicos infantiles. Lista de exclusión adjunta en el mail del 30/6")],
}

PLANS = {"M-01": PLAN_M01, "M-02": PLAN_M02, "M-03": PLAN_M03, "M-04": PLAN_M04, "M-06": PLAN_M06}
