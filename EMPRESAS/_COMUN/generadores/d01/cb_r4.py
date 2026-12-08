"""Content bank - Ferretería Ombú (R4). CT-R4-2022: B2B social media and a monthly newsletter, 12 pieces a month. Ombú gave
notice on 25/06/2026: last month July 2026 (no grilla for August). See cli_banks for the API.

Who is who at Ombú (Ferretería Industrial Ombú S.A., Av. Mitre 2245, Avellaneda): Héctor Gaitán (Gerente Comercial, approves
the grilla), Marta Quiroga (Compras: stock, codes and supplier material), Raúl Sequeira (depósito y reparto), Gustavo
Ferrando (mostrador técnico), Diego Montes (Sistemas, from 2026). 9 street sellers, 3,100 current accounts, 12,400 items.
Fictional brands: Ombú Pro (own label: brocas, fijaciones, llaves; discos de corte from Aug 2025; EPP from Feb 2026),
Calden (power tools; 20V cordless line Mar 2025, brushless Mar 2026), Ceibo (paints and membranes), Litoral (PPR
termofusión), Conductores Riachuelo (cables), Grifería Andes, Seguridad Tandil (EPP), Adhesivos Nahuel, Fijaciones Tala,
Electrodos Puelche, Bombas Paraná, Tecnoeléctrica Bernal (protecciones). Fictional clients: Constructora Bermejo (Lanús),
La Tuerca de Wilde, Talleres Ferraro (Gerli), Electricidad Benítez Hnos. (Quilmes), Plomería Ramallo (Sarandí),
Envases del Sur (Avellaneda), Estructuras Maldonado (Dock Sud), Administración Ferreyra (consorcios).
Newsletter «Ombú al día»: monthly since May 2022 (N° 1); N° 33 in January 2025, N° 51 (the last one with Brote Sur) in
July 2026. Each issue is pinned to its month.
"""
import datetime as dt

CFG = {
    "grilla_name": "OMBU grilla {mm}.{y}",
    "redes_txt": "LinkedIn, Instagram, newsletter",
    "short": "Ombú",
    "primary": "LI",
    "nets": {"Carrusel": "LI + IG", "Post": "LI + IG", "Historias": "IG Stories"},
    "soc": {"LI": (2850, 1.6), "IG": (6400, 0.7)},
    "stories": 0, "carruseles": 4,
    "hours": {"Post": ["08:30", "13:00"], "Carrusel": ["10:00"]},
    "cm": "bs12", "contact": "Héctor",
    "blackout": [(1, 1), (12, 25)],                     # closed: no publications on New Year's Day and Christmas
    "resp": {"Carrusel": ["bs10", "bs09"], "Post": ["bs09", "bs10"], "Newsletter": ["bs11"]},
    "newsletter": {"subs": (2400, 3100), "weekday": 1, "week": 2, "hora": "09:00", "red": "Mail"},
    "dm": (15, 40), "comments": (20, 60), "resp_h": (3.0, 6.0),
    "comment_rate": 0.14,
}

PILARES = {"Producto": 4, "Obras y clientes": 3, "Técnico": 3, "Institucional": 2, "Fechas": 1}

TAGS = {"Producto": "#FerreteríaOmbú #FerreteríaIndustrial #Avellaneda",
        "Obras y clientes": "#FerreteríaOmbú #ObrasZonaSur #Construcción",
        "Técnico": "#FerreteríaOmbú #DatoTécnico #Instalaciones",
        "Institucional": "#FerreteríaOmbú #Avellaneda #EquipoOmbú",
        "Fechas": "#FerreteríaOmbú #ZonaSur"}
LI = "LI"
Y25 = dict(hasta="2025-12")
Y26 = dict(desde="2026-01")
SPRING, SUMMER, AUTUMN, WINTER = {9, 10, 11}, {12, 1, 2}, {3, 4, 5}, {6, 7, 8}

ITEMS = []


def _i(f, p, tema, copy, visual, tags=None, **kw):
    t = TAGS[p] if tags is None else (tags if tags.startswith("#FerreteríaOmbú") else TAGS[p].split(" ")[0] + " " + tags)
    ITEMS.append(dict(f=f, p=p, tema=tema, copy=copy, tags=t, visual=visual, **kw))


def P(*a, **k):
    _i("P", *a, **k)


def C(*a, **k):
    _i("C", *a, **k)


def PC(*a, **k):
    _i("PC", *a, **k)


# ======================================================================= PRODUCTO · posts (evergreen)
P("Producto", "Amoladora Calden 115 mm 850 W, la de todos los días",
  "La amoladora angular Calden de 115 mm y 850 W es la que más sale del mostrador. Traba de eje, empuñadura lateral en dos "
  "posiciones y escobillas de repuesto en stock. Con disco Ombú Pro de corte fino la llevás lista para trabajar. Pedila a tu "
  "vendedor o en Av. Mitre 2245.",
  "Foto producto sobre chapa galvanizada, fondo del depósito desenfocado. Disco y llave de traba al lado.",
  "#Calden #Amoladora #HerramientasEléctricas")
P("Producto", "Brocas Ombú Pro para hormigón: juego de 5 (6 a 12 mm)",
  "Punta de widia, cuerpo templado y estuche que no se abre en la caja de herramientas. El juego de brocas Ombú Pro para "
  "hormigón trae 6, 8, 10 y 12 mm, más una de 6 larga para pasar muros. Es nuestra marca: la elegimos y la probamos en obra "
  "antes de ponerla en el mostrador.",
  "Foto cenital del estuche abierto sobre un bloque de hormigón. Luz dura de costado.", "#OmbúPro #Brocas #Hormigón")
P("Producto", "Fijaciones Tala: tarugos de nylon del 5 al 12, por caja o a granel",
  "Tarugos Tala con aletas antigiro, en cajas de 100 y bolsas de 1.000 para obra. Del 5 al 12, con y sin tope. En el "
  "mostrador tenemos el exhibidor por medida para que lleves lo justo; para obra, pedilo por bolsa y sale con el reparto.",
  "Foto macro de tarugos de colores en el exhibidor de cajones del mostrador.", "#Fijaciones #Tarugos #Obra")
P("Producto", "Cable unipolar Conductores Riachuelo 2,5 mm² en rollo de 100 m",
  "Cable unipolar Riachuelo de 2,5 mm², norma IRAM NM 247-3, en rollos de 100 m y en los cinco colores. Para cuentas "
  "corrientes con obra en curso lo separamos por color y lo mandamos con el reparto. Consultá el precio de tu cuenta con tu "
  "vendedor.", "Foto rollos apilados por color en el nuevo rack del depósito. Etiqueta de norma visible.",
  "#ConductoresRiachuelo #Electricidad #Cables")
P("Producto", "Termofusora Litoral 800 W con boquillas de 20 a 63 mm",
  "La termofusora Litoral de 800 W viene en valija metálica con boquillas de 20, 25, 32, 40, 50 y 63 mm, soporte de banco y "
  "tijera corta caños. Termostato regulable y luz de temperatura lista. La usan la mayoría de los plomeros que compran en Ombú.",
  "Foto de la valija abierta sobre mesa de trabajo, con caño de PPR cortado al lado.", "#Litoral #Termofusión #Plomería")
P("Producto", "Guantes de vaqueta Seguridad Tandil: los que no se rompen en una semana",
  "Guante de vaqueta flor con puño de lona y costura reforzada en el pulgar. Talle 9 y 10, en paquetes de 12 pares para "
  "empresas. Si tenés que equipar una cuadrilla, pedí la planilla de EPP por oficio a tu vendedor.",
  "Foto de manos con guantes sosteniendo una chapa. Fondo de obra, sin caras.", "#EPP #SeguridadTandil #Guantes")
P("Producto", "Casco Seguridad Tandil con arnés de 6 puntos y ranura para protector auditivo",
  "Casco de polietileno de alta densidad con arnés de 6 puntos y ajuste a cremallera. Tiene ranuras para protectores "
  "auditivos y portalinterna. Blanco, amarillo, azul y rojo, para que en la obra se distinga cada cuadrilla.",
  "Foto de cascos de cuatro colores en fila sobre el mostrador.", "#EPP #Casco #SeguridadEnObra")
P("Producto", "Grifería Andes: monocomando de cocina con pico alto",
  "Cartucho cerámico de 35 mm, pico giratorio de 360° y flexibles incluidos. El monocomando Andes de pico alto es el que más "
  "piden las constructoras para departamentos. Repuestos de cartucho siempre en stock.",
  "Foto producto en una cocina terminada de obra (cliente Bermejo, con autorización).", "#GriferíaAndes #Sanitarios")
P("Producto", "Membrana líquida Ceibo 20 kg con fibras",
  "Membrana líquida Ceibo blanca, con fibras, en baldes de 20 kg. Rinde entre 1 y 1,5 kg por m² en tres o cuatro manos "
  "cruzadas. Antes de las lluvias es cuando más sale: si tenés techos para hacer, pedila con tiempo.",
  "Foto baldes apilados en el depósito, con una terraza pintada de blanco de fondo (foto de obra).",
  "#Ceibo #Impermeabilización #Techos", months={9, 10, 11, 2, 3})
P("Producto", "Látex exterior Ceibo 20 litros, blanco y colores de carta",
  "El látex exterior Ceibo viene en 4, 10 y 20 litros. Blanco y 24 colores de carta preparados en el momento con la "
  "tintométrica del mostrador. Para consorcios y fachadas armamos el pedido completo con fijador y enduido.",
  "Foto de la máquina tintométrica con un balde abierto. Carta de colores en primer plano.", "#Ceibo #Pintura #Fachadas",
  months={9, 10, 11, 12, 1, 2, 3})
P("Producto", "Taladro percutor Calden 13 mm 710 W con maletín",
  "Mandril de 13 mm con llave, velocidad variable, reversa y tope de profundidad. El percutor Calden de 710 W viene en "
  "maletín con juego de mechas. Garantía de un año con servicio técnico en Lanús.",
  "Foto del taladro en uso perforando ladrillo, polvo en el aire. Sin cara del operario.", "#Calden #Taladro")
P("Producto", "Electrodos Puelche E6013 de 2,5 mm en caja de 5 kg",
  "El electrodo de uso general para herrería y mantenimiento: arco estable, poca salpicadura y escoria que se saca fácil. "
  "Puelche E6013 en 2,0, 2,5 y 3,25 mm, cajas de 1 y 5 kg. Para talleres con consumo fijo, consultá el pedido mensual.",
  "Foto cajas de electrodos en el estante, una abierta con los electrodos en abanico.", "#ElectrodosPuelche #Soldadura")
P("Producto", "Sellador poliuretánico Adhesivos Nahuel para juntas de dilatación",
  "Sella juntas de hormigón, canaletas y uniones de chapa. Pintable, elástico y resistente a la intemperie. En cartuchos de "
  "300 ml y salchichas de 600 ml para pistola. Gris, blanco y negro.",
  "Foto de cartucho y pistola aplicadora sobre una junta de vereda.", "#AdhesivosNahuel #Selladores")
P("Producto", "Llaves combinadas Ombú Pro: juego de 12 piezas de 6 a 22 mm",
  "Acero cromo vanadio, boca estrella a 15° y estuche de lona que se cuelga. El juego de llaves combinadas Ombú Pro va de 6 a "
  "22 mm y tiene garantía de por vida contra rotura: si se rompe, la cambiamos en el mostrador.",
  "Foto del estuche de lona desenrollado sobre banco de taller con grasa y virutas.", "#OmbúPro #Herramientas")
P("Producto", "Escalera de aluminio tijera de 7 escalones con bandeja",
  "Escalera tijera de aluminio reforzado, 7 escalones, bandeja para herramientas y patas antideslizantes. Soporta 120 kg. "
  "Para obra y mantenimiento la tenemos también en 5 y 9 escalones.",
  "Foto de la escalera abierta en el pasillo del depósito, con persona subiendo de espaldas.", "#Escaleras #Mantenimiento")
P("Producto", "Bomba presurizadora Bombas Paraná para tanque elevado",
  "Presurizadora Paraná de 1/2 HP con presostato y control de flujo. Arranca sola cuando abrís una canilla y se apaga cuando "
  "la cerrás. Ideal para casas con poca presión en el piso de arriba.",
  "Foto de la bomba instalada en un lavadero con caños de PPR.", "#BombasParaná #Plomería", months={10, 11, 12, 1, 2})
P("Producto", "Interruptor diferencial Tecnoeléctrica Bernal 2x40 A 30 mA",
  "El diferencial es lo que corta cuando alguien toca un cable con corriente. Tecnoeléctrica Bernal 2x40 A, 30 mA, riel DIN. "
  "Tenemos también térmicas de 10, 16, 20 y 25 A de la misma línea para armar el tablero completo.",
  "Foto de un tablero abierto con diferencial y térmicas armadas, cableado prolijo.", "#Electricidad #TableroEléctrico")
P("Producto", "Semimáscara Seguridad Tandil con filtros para pintura y solventes",
  "Para pintar con soplete o trabajar con solventes no alcanza el barbijo. La semimáscara de silicona Seguridad Tandil lleva "
  "filtros para vapores orgánicos que se cambian por separado. Pedí los filtros de repuesto junto con la máscara.",
  "Foto de la semimáscara sobre una lata de esmalte abierta.", "#EPP #ProtecciónRespiratoria")
P("Producto", "Hidrolavadora Calden 1.800 W para mantenimiento de planta",
  "Presión máxima de 140 bar, manguera de 8 m y lanza con regulación. La hidrolavadora Calden de 1.800 W es la que llevan "
  "los jefes de mantenimiento para limpiar playas de carga, cámaras y maquinaria.",
  "Foto de la hidrolavadora limpiando un piso industrial (cliente Envases del Sur).", "#Calden #MantenimientoIndustrial")
P("Producto", "Silicona neutra Adhesivos Nahuel transparente en cartucho de 280 ml",
  "Sin olor a vinagre y sin manchar mármoles ni metales. La silicona neutra Nahuel es la que va en aberturas de aluminio, "
  "vidrios y mesadas de piedra. Caja de 24 cartuchos para obra.",
  "Foto de una junta de ventana sellada, cartucho apoyado en el marco.", "#AdhesivosNahuel #Aberturas")

# ======================================================================= PRODUCTO · carruseles (evergreen)
C("Producto", "Cinco discos para cinco trabajos: corte, desbaste, flap, diamantado y multimaterial",
  "No es lo mismo cortar un caño que desbastar una soldadura. Pasá las fotos: qué disco va en cada trabajo, en qué medida lo "
  "tenemos y qué error evitar con cada uno. Guardalo para la próxima vez que vengas al mostrador.",
  "Carrusel 6 placas: portada con los 5 discos en abanico + una placa por disco con foto, uso y medida.",
  "#Discos #Amoladora #OmbúPro")
C("Producto", "Brocas: widia, acero rápido, cobalto y SDS, para qué es cada una",
  "Gustavo, del mostrador técnico, responde todos los días la misma pregunta: ¿qué mecha llevo? Acá está la respuesta en cuatro "
  "placas: material, punta, uso y taladro que necesitás.",
  "Carrusel 5 placas con foto macro de cada punta sobre fondo negro. Cierre con Gustavo señalando el exhibidor.",
  "#Brocas #Mechas #DatoDeMostrador")
C("Producto", "EPP por oficio: electricista, soldador, pintor y albañil",
  "Qué tiene que tener cada uno de tu cuadrilla según lo que hace. Una placa por oficio con la lista completa de elementos de "
  "protección personal que tenemos en stock de Seguridad Tandil.",
  "Carrusel 5 placas: ilustración plana de cada oficio con los elementos señalados. Paleta Ombú (rojo óxido y gris).",
  "#EPP #SeguridadLaboral #SeguridadTandil")
C("Producto", "Línea Calden: las seis herramientas que más salen del mostrador",
  "Amoladora de 115, percutor de 13, atornillador, sierra circular, caladora y rotomartillo SDS. Pasá y mirá cuál conviene "
  "para cada trabajo y qué accesorios suman.",
  "Carrusel 7 placas con foto de producto recortada sobre fondo gris claro y dato clave en grande.",
  "#Calden #HerramientasEléctricas")
C("Producto", "Pinturas Ceibo: látex interior, exterior, membrana y esmalte, cuál usar",
  "Para no volver al mostrador a cambiar el balde: qué producto Ceibo va en cada superficie, cuántas manos lleva y cuánto rinde "
  "por litro.", "Carrusel 5 placas: muestra de color pintada sobre la superficie real (pared, chapa, terraza, reja).",
  "#Ceibo #Pintura")
C("Producto", "Adhesivos y selladores Nahuel: silicona, poliuretano y epoxi",
  "¿Pegar o sellar? ¿Interior o intemperie? Te ordenamos la línea Nahuel en cuatro placas para que elijas bien a la primera.",
  "Carrusel 5 placas: cartucho de cada producto con la superficie donde va. Tabla resumen al final.",
  "#AdhesivosNahuel #Selladores")
C("Producto", "Grifería Andes: cuatro líneas para obra nueva y reposición",
  "Línea Clásica, Urbana, Pico Alto y Institucional (con cierre automático). Pasá para ver modelos, terminaciones y en qué "
  "obras conviene cada una.", "Carrusel 5 placas con foto de producto instalado (cocina, baño, vestuario).",
  "#GriferíaAndes #Sanitarios")
C("Producto", "Termofusión Litoral en stock: caños, codos, tees, uniones dobles y llaves",
  "Todo el sistema Litoral de 20 a 63 mm, para agua fría y caliente. En estas placas, lo que más se pide para una obra de "
  "baño y cocina, con el código de cada pieza para que se lo pases a tu vendedor.",
  "Carrusel 6 placas: piezas sobre fondo blanco con código grande. Última placa con el plano de un baño tipo.",
  "#Litoral #Termofusión #Plomería")
C("Producto", "Kit de mantenimiento de planta: lo que pide el jefe de mantenimiento",
  "Lubricantes, abrazaderas, cintas, precintos, rulemanes y EPP. Armamos esta lista con los pedidos mensuales de las plantas "
  "de Avellaneda que compran en Ombú. Pasala a tu área de compras.",
  "Carrusel 6 placas: foto cenital de cada grupo de productos ordenado sobre mesa metálica.",
  "#MantenimientoIndustrial #Plantas")
C("Producto", "Protecciones eléctricas Tecnoeléctrica Bernal: térmicas, diferenciales y contactores",
  "Un tablero bien armado empieza por elegir bien. Pasá para ver cuál es la diferencia entre térmica, diferencial y "
  "contactor, y qué amperaje va en cada circuito de una vivienda.",
  "Carrusel 5 placas con foto de cada dispositivo y esquema simple del tablero.", "#Electricidad #TableroEléctrico")

# ======================================================================= PRODUCTO · 2025
P("Producto", "Llegó la línea Calden 20V sin cable",
  "Taladro atornillador, amoladora de 115 e impacto, todos con la misma batería de 20V. Ya están en el mostrador para probar en "
  "mano. Si tu cuadrilla trabaja donde no hay luz de obra todavía, esta línea es para vos.",
  "Foto de las tres herramientas con baterías en fila sobre tarima de obra. Etiqueta «Nuevo» en rojo Ombú.",
  "#Calden #SinCable #Novedad", desde="2025-03", hasta="2025-05")
P("Producto", "Calden 20V: una sola batería para taladro, amoladora y atornillador",
  "Una batería de 4 Ah, un cargador rápido de una hora y tres herramientas que la comparten. Comprás la batería una vez y "
  "sumás herramientas cuando las necesitás. Consultá los kits armados con tu vendedor.",
  "Foto de la batería en primer plano con las tres herramientas desenfocadas atrás.", "#Calden #SinCable",
  desde="2025-04", hasta="2025-12")
P("Producto", "Nuevo: discos de corte Ombú Pro de 115 x 1 mm",
  "Después de seis meses de pruebas con talleres clientes, sumamos discos de corte a la marca Ombú Pro. 115 x 1 mm para acero "
  "e inoxidable, en cajas de 25 y 50. Cortan rápido, sin quemar y sin vibrar.",
  "Foto de chispas de corte sobre un perfil de acero, disco Ombú Pro visible. Fondo oscuro de taller.",
  "#OmbúPro #DiscosDeCorte #Novedad", desde="2025-08", hasta="2025-10")
P("Producto", "Discos Ombú Pro ahora también en 180 y 230 mm",
  "Los discos Ombú Pro funcionaron tan bien en 115 que en septiembre sumamos 180 y 230 mm para las amoladoras grandes de "
  "herrería y estructura. Mismo precio por caja para cuentas corrientes.",
  "Foto de los tres tamaños apoyados uno encima del otro, de mayor a menor.", "#OmbúPro #Herrería", desde="2025-09", hasta="2025-11")
P("Producto", "Grifería Andes presentó la línea Patagonia",
  "Monocomandos de baño y cocina con cartucho de 40 mm y terminación negro mate y cromo. Ya tenemos los modelos en el "
  "exhibidor del mostrador. Para obras de departamentos, pedí la lista de precios por cantidad.",
  "Foto del exhibidor con la línea Patagonia, luz cálida.", "#GriferíaAndes #LíneaPatagonia", desde="2025-05", hasta="2025-08")
P("Producto", "Escaleras telescópicas de aluminio: llegaron al mostrador",
  "Se pliegan hasta 90 cm y se extienden hasta 3,8 m. Entran en el baúl de un auto y en el lugar más chico del depósito. "
  "Llegó la primera partida y viene rápido: preguntá a tu vendedor.",
  "Foto de la escalera plegada junto a la extendida, en la vereda del local.", "#Escaleras #Novedad", desde="2025-06", hasta="2025-09")
P("Producto", "Bombas Paraná: reponé antes del verano",
  "En diciembre y enero las presurizadoras se agotan en todo el conurbano. Este año Compras adelantó el pedido y tenemos stock "
  "de 1/2 y 3/4 HP. Si tenés instalaciones para hacer, separalas ahora.",
  "Foto de cajas de bombas apiladas en el depósito con Marta haciendo el conteo (de espaldas).", "#BombasParaná",
  months={10, 11, 12}, hasta="2025-12")
P("Producto", "Anteojos de seguridad con antiempaño de Seguridad Tandil",
  "Los anteojos que no se empañan cuando hace frío ni cuando transpirás. Lente de policarbonato, protección UV y patillas "
  "regulables. Nuevo en el mostrador desde este mes.",
  "Foto de los anteojos sobre un casco, con gotas de agua en la lente.", "#EPP #SeguridadTandil", desde="2025-05", hasta="2025-08")
P("Producto", "Cable Riachuelo: precio sostenido para cuentas corrientes hasta fin de mes",
  "Conductores Riachuelo nos sostuvo la lista de cables unipolares hasta el 30. Si tenés obra con instalación eléctrica en "
  "los próximos meses, es buen momento para comprar. Pedí el precio de tu cuenta a tu vendedor.",
  "Placa tipográfica con rollo de cable en un costado. Texto «Precio sostenido» en grande.", "#Cables #CuentaCorriente",
  desde="2025-02", hasta="2025-12")
P("Producto", "Ceibo Membrana Fibrada Plus: rinde un 15 % más que la anterior",
  "Ceibo renovó su membrana líquida: más fibras, mejor elongación y un rendimiento 15 % mayor por balde según el fabricante. "
  "Ya está en stock en 10 y 20 kg.",
  "Foto del balde nuevo junto al viejo, con flecha y dato del 15 %.", "#Ceibo #Impermeabilización",
  desde="2025-09", hasta="2025-12", months={9, 10, 11, 12})

C("Producto", "Calden 20V: la familia completa en seis herramientas",
  "Taladro, atornillador de impacto, amoladora, sierra circular, linterna y aspiradora: todas con la misma batería. Pasá para "
  "ver qué hace cada una y cuál conviene sumar primero.",
  "Carrusel 7 placas con foto de cada herramienta sobre fondo gris y la batería repetida en cada placa.",
  "#Calden #SinCable", desde="2025-04", hasta="2025-12")
C("Producto", "Ombú Pro: discos, brocas, llaves y fijaciones con nuestra marca",
  "Ombú Pro es la marca que elegimos y probamos con nuestros clientes antes de ponerla en el mostrador. En estas placas, todo "
  "lo que hoy lleva nuestro nombre, con la novedad de los discos de corte.",
  "Carrusel 6 placas con fotos de producto y logo Ombú Pro en cada una. Cierre con el exhibidor del mostrador.",
  "#OmbúPro", desde="2025-08", hasta="2025-12")
C("Producto", "Membranas Ceibo: cuál conviene según el techo",
  "Membrana líquida, membrana asfáltica con aluminio y pintura para techos de chapa. Pasá para ver cuál va en tu techo, "
  "cuánto rinde y cuánto dura.",
  "Carrusel 5 placas: foto de cada tipo de techo con el producto aplicado.", "#Ceibo #Techos",
  hasta="2025-12", months={9, 10, 11, 3})
C("Producto", "Ocho productos que sumamos al mostrador en 2025",
  "Calden 20V, discos Ombú Pro, línea Patagonia de Andes, escaleras telescópicas, anteojos antiempaño y más. Un repaso de lo "
  "que entró este año, para que nada se te pase.",
  "Carrusel 9 placas, una por producto, con fecha de llegada.", "#Novedades2025", months={11, 12}, hasta="2025-12")
C("Producto", "Línea Patagonia de Grifería Andes: modelos y medidas",
  "Cocina, lavatorio, bidet y ducha, en cromo y negro mate. Pasá para ver medidas de instalación y qué cartucho de repuesto "
  "lleva cada uno.", "Carrusel 5 placas con foto de producto y cota de instalación dibujada.",
  "#GriferíaAndes #LíneaPatagonia", desde="2025-05", hasta="2025-12")

# ======================================================================= PRODUCTO · 2026
P("Producto", "Calden Brushless: el nuevo taladro sin carbones",
  "Motor sin escobillas, 30 % más de autonomía y menos mantenimiento. Calden lanzó su línea Brushless 20V y ya la tenemos en "
  "el mostrador. Compatible con las baterías 20V que ya tenés.",
  "Foto del taladro nuevo en primer plano, con el viejo atrás desenfocado. Rótulo «Brushless».",
  "#Calden #Brushless #Novedad", desde="2026-03", hasta="2026-05")
P("Producto", "Guantes Ombú Pro: nuestra marca llega al EPP",
  "Empezamos con lo que más se gasta: guantes de nitrilo, de vaqueta y anticorte nivel 5, con la marca Ombú Pro. Los "
  "probaron durante dos meses tres cuadrillas de clientes. Ya están en el mostrador.",
  "Foto de los tres guantes sobre fondo rojo Ombú, con el logo Ombú Pro bordado visible.",
  "#OmbúPro #EPP #Novedad", desde="2026-02", hasta="2026-04")
P("Producto", "Ombú Pro también en anteojos y protectores auditivos",
  "Segunda tanda de la línea de EPP Ombú Pro: anteojos claros y oscuros con antiempaño y protectores auditivos de copa. "
  "Precio de lista más bajo que las marcas que reemplaza.",
  "Foto de anteojos y protector auditivo colgados de un casco blanco.", "#OmbúPro #EPP", desde="2026-04", hasta="2026-06")
P("Producto", "Termofusora Litoral Digital con control de temperatura",
  "Litoral presentó la termofusora con display: muestra la temperatura real de la placa y avisa cuando llega a 260 °C. "
  "Menos uniones mal hechas y menos tiempo de espera.",
  "Foto macro del display marcando 260 °C.", "#Litoral #Termofusión #Novedad", desde="2026-04")
P("Producto", "Catálogo Ombú 2026: 12.400 artículos en un PDF",
  "Lo pidieron los vendedores y los clientes: el catálogo completo, con código, foto y unidad de venta, ordenado por rubro. "
  "Pedíselo a tu vendedor o respondé el newsletter y te lo mandamos.",
  "Mockup del PDF abierto en un celular apoyado en el mostrador.", "#CatálogoOmbú", desde="2026-02", hasta="2026-05")
P("Producto", "Hidrorrepelente Ceibo para ladrillo visto",
  "Nuevo en el mostrador: hidrorrepelente incoloro Ceibo para ladrillo visto, piedra y hormigón. No cambia el color y deja "
  "respirar el muro. Viene en 4 y 20 litros.",
  "Foto de una pared de ladrillo visto con gotas que resbalan sobre la mitad tratada.", "#Ceibo #Impermeabilización",
  desde="2026-01", months={1, 2, 3, 4})
P("Producto", "Cable libre de halógenos Riachuelo para obras públicas y edificios",
  "Cada vez más pliegos lo piden: cable unipolar LSOH (libre de halógenos y baja emisión de humos). Riachuelo lo fabrica y lo "
  "tenemos en 1,5, 2,5 y 4 mm². Consultá stock para obras grandes.",
  "Foto del rollo con la etiqueta LSOH en primer plano.", "#ConductoresRiachuelo #ObraPública", desde="2026-01")

C("Producto", "EPP Ombú Pro: la línea completa",
  "Guantes, anteojos, protectores auditivos y chalecos reflectivos con nuestra marca. Pasá para ver cada producto, el talle y "
  "para qué trabajo está pensado.",
  "Carrusel 6 placas con fotos de producto sobre fondo rojo Ombú.", "#OmbúPro #EPP", desde="2026-04")
C("Producto", "Calden Brushless vs. con carbones: qué cambia",
  "Autonomía, mantenimiento, peso y precio. Comparamos el taladro Brushless con el clásico en cuatro placas para que decidas "
  "si conviene el cambio.", "Carrusel 5 placas tipo tabla comparativa, foto de ambos taladros arriba.",
  "#Calden #Brushless", desde="2026-03")
C("Producto", "Lo nuevo de 2026 en el mostrador",
  "Brushless de Calden, EPP Ombú Pro, termofusora digital, cable libre de halógenos e hidrorrepelente. Todo lo que sumamos en "
  "el primer semestre.", "Carrusel 6 placas con foto y mes de llegada de cada producto.", "#Novedades2026",
  desde="2026-05")

# ======================================================================= OBRAS Y CLIENTES · posts (evergreen)
P("Obras y clientes", "Constructora Bermejo: 48 departamentos en Lanús Oeste",
  "Constructora Bermejo compra en Ombú desde 2016. En su obra de Lanús Oeste, 48 departamentos en 8 pisos, toda la fijación, "
  "el cable y la termofusión salieron de nuestro depósito, en entregas semanales coordinadas con su capataz.",
  "Foto de la fachada en obra con andamios y la camioneta de Ombú descargando. Autorización de Bermejo.",
  "#ConstructoraBermejo #Lanús #Obras")
P("Obras y clientes", "La Tuerca de Wilde: 30 años de ferretería de barrio",
  "Don Osvaldo abrió La Tuerca en 1995 en Wilde y desde 2009 repone en Ombú. Ferretería de barrio que compra en ferretería "
  "industrial: así funciona la cadena en la zona sur.",
  "Foto de Osvaldo detrás de su mostrador, con estantería de madera llena. Autorización firmada.",
  "#Wilde #FerreteríaDeBarrio #Clientes")
P("Obras y clientes", "Talleres Ferraro (Gerli): la metalúrgica que reponemos cada semana",
  "Discos, electrodos, brocas y EPP: Talleres Ferraro hace estructuras metálicas en Gerli y tiene un pedido fijo los martes. "
  "Raúl lo arma el lunes a la tarde y sale primero en el reparto.",
  "Foto del taller con soldador trabajando (careta puesta) y chispas.", "#Gerli #Metalúrgica #Clientes")
P("Obras y clientes", "Electricidad Benítez Hnos. armó los tableros de un supermercado en Quilmes",
  "Los hermanos Benítez hicieron la instalación eléctrica completa de un supermercado de 900 m² en Quilmes Oeste: 2 tableros "
  "generales, 14 seccionales y 6 km de cable. Todo el material salió de Ombú.",
  "Foto del tablero general terminado, con los hermanos al costado (autorización).", "#Quilmes #Electricidad #Obras")
P("Obras y clientes", "Plomería Ramallo: termofusión en 12 unidades de un PH en Sarandí",
  "Fernando Ramallo hizo la instalación de agua de 12 unidades en un PH de Sarandí, con caños y accesorios Litoral. "
  "Nos contó que la clave fue tener todo el pedido en obra el primer día.",
  "Foto de caños de PPR instalados en pared abierta, con Fernando de espaldas.", "#Sarandí #Plomería #Litoral")
P("Obras y clientes", "Mantenimiento de planta en Envases del Sur",
  "El equipo de mantenimiento de Envases del Sur, en Avellaneda, compra en Ombú con orden de compra mensual. Rulemanes, "
  "lubricantes, EPP y herramientas, entregados en la planta el primer lunes de cada mes.",
  "Foto de la playa de carga de la planta con pallets de pedido Ombú. Sin logos de terceros.",
  "#Avellaneda #MantenimientoIndustrial")
P("Obras y clientes", "Galpón de 1.200 m² en Dock Sud: Estructuras Maldonado",
  "Estructuras Maldonado levantó un galpón de 1.200 m² en Dock Sud con perfiles, bulones y electrodos comprados en Ombú. "
  "Cuatro meses de obra y entregas cada 15 días.",
  "Foto aérea con dron del galpón terminado (gentileza Estructuras Maldonado).", "#DockSud #EstructurasMetálicas")
P("Obras y clientes", "Ramón, electricista de Lanús: «En Ombú me atienden como a una constructora»",
  "Ramón trabaja solo y compra en Ombú hace 11 años. «Tengo cuenta corriente, factura A y el mismo trato que una empresa "
  "grande», nos dijo. Gracias, Ramón.",
  "Retrato de Ramón con su caja de herramientas en la puerta del local. Autorización firmada.",
  "#Electricistas #CuentaCorriente #Lanús")
P("Obras y clientes", "3.000 metros de cable para la obra de Bermejo, en una sola entrega",
  "Cuando una obra pide 3.000 metros de cable en cinco colores, el depósito se organiza: Raúl separó el pedido el viernes y el "
  "lunes a las 8 estaba en Lanús. Así trabajamos los pedidos grandes.",
  "Foto de los rollos atados en el pallet antes de subir a la camioneta.", "#Logística #Obras")
P("Obras y clientes", "Cooperativa Unión Sur: herrería de obra hecha en Avellaneda",
  "La Cooperativa de Trabajo Unión Sur hace rejas, portones y escaleras para obras de la zona. Son 14 asociados y compran en "
  "Ombú desde que arrancaron, en 2018.", "Foto del grupo en el taller, con un portón terminado atrás.",
  "#Cooperativas #Herrería #Avellaneda")
P("Obras y clientes", "Un martes con Pablo, vendedor de calle en Quilmes y Bernal",
  "Pablo visita 22 clientes por semana entre Quilmes y Bernal. Lleva el catálogo, toma pedidos y resuelve reclamos en el "
  "momento. Es uno de los 9 vendedores que salen todos los días desde Ombú.",
  "Foto de Pablo con la tablet en el mostrador de un cliente (de perfil).", "#VendedoresOmbú #Quilmes")
P("Obras y clientes", "Administración Ferreyra: mantenimiento de 40 consorcios con un solo proveedor",
  "La Administración Ferreyra maneja 40 edificios en Avellaneda y Lanús. Pintura, iluminación, plomería y cerrajería salen de "
  "Ombú con una sola cuenta corriente y una factura por consorcio.",
  "Foto de un hall de edificio con mantenimiento en curso (escalera, latas de pintura).", "#Consorcios #Mantenimiento")
P("Obras y clientes", "Sociedad de Fomento Las Flores (Wilde): vestuarios nuevos",
  "La Sociedad de Fomento Las Flores renovó los vestuarios de su cancha con trabajo de los socios. Grifería institucional "
  "Andes, termofusión Litoral y cerámicos: el material lo armamos con su comisión directiva.",
  "Foto del vestuario terminado con duchas nuevas.", "#Wilde #Comunidad")
P("Obras y clientes", "Remodelación de un local sobre Av. Mitre: obra a 200 metros del depósito",
  "El vecino de la cuadra hizo su local nuevo con materiales de Ombú y la cuadrilla de Constructora Bermejo. A veces la obra "
  "está tan cerca que el pedido va en carretilla.", "Foto del local terminado con persiana abierta y vereda nueva.",
  "#Avellaneda #Obras")

# ======================================================================= OBRAS Y CLIENTES · carruseles (evergreen)
C("Obras y clientes", "Antes y después: el galpón de Dock Sud en cuatro fotos",
  "De la platea a la cubierta: así fue la obra de Estructuras Maldonado en Dock Sud. Pasá las fotos y mirá cada etapa.",
  "Carrusel 5 placas con fotos de avance (gentileza del cliente) y fecha en cada una.", "#DockSud #AntesYDespués")
C("Obras y clientes", "Una obra, un pedido: lo que llevó Bermejo para la estructura de Lanús",
  "Hierro no vendemos, pero todo lo demás sí: alambre, clavos, fijaciones, discos, EPP y herramientas. Pasá para ver el "
  "pedido de la etapa de estructura, con cantidades reales.",
  "Carrusel 6 placas con foto de cada grupo de materiales y la cantidad en grande.", "#ConstructoraBermejo #Obras")
C("Obras y clientes", "Tres clientes, tres oficios: un día en la zona sur",
  "Un electricista en Lanús, un taller en Gerli y una plomería en Sarandí. Acompañamos un día a tres clientes de Ombú para "
  "ver cómo trabajan.", "Carrusel 7 placas con fotos de cada cliente en su trabajo. Autorizaciones firmadas.",
  "#ClientesOmbú #ZonaSur")
C("Obras y clientes", "Del mail a la camioneta: cómo se arma un pedido de obra",
  "Entra el pedido, Compras confirma stock, el depósito arma, se factura y sale el reparto. Pasá para ver cada paso y por qué "
  "pedir antes de las 11 hace la diferencia.",
  "Carrusel 6 placas con fotos de cada sector del depósito y hora del paso.", "#Logística #Pedidos")
C("Obras y clientes", "Cinco preguntas a La Tuerca de Wilde",
  "¿Qué es lo que más se vende en una ferretería de barrio? ¿Qué le pide el vecino? Osvaldo nos respondió cinco preguntas "
  "sobre su negocio.", "Carrusel 6 placas: retrato de Osvaldo + una pregunta y respuesta por placa.",
  "#FerreteríaDeBarrio #Wilde")
C("Obras y clientes", "Talleres Ferraro: una escalera de emergencia paso a paso",
  "Corte, armado, soldadura, pintura y montaje. Talleres Ferraro hizo la escalera de emergencia de una escuela de Gerli y nos "
  "dejó registrar el proceso.", "Carrusel 6 placas con fotos del taller y de la obra.", "#Gerli #Herrería")
C("Obras y clientes", "Obras de verano: piletas, quinchos y pérgolas de nuestros clientes",
  "En verano la zona sur se llena de obras chicas: piletas, parrillas, quinchos y pérgolas. Pasá para ver cuatro trabajos de "
  "clientes de Ombú.", "Carrusel 5 placas con fotos de clientes (autorización) y materiales usados.",
  "#ObrasDeVerano", months={12, 1, 2})

# ======================================================================= OBRAS Y CLIENTES · 2025
P("Obras y clientes", "Bermejo terminó la estructura de Lanús Oeste",
  "La obra de 48 departamentos de Constructora Bermejo terminó la estructura y arranca con instalaciones. Para esta etapa ya "
  "tenemos separados los primeros 4.000 metros de cable.", "Foto de la losa del último piso con la bandera en lo alto.",
  "#ConstructoraBermejo #Lanús", desde="2025-05", hasta="2025-08")
P("Obras y clientes", "Envases del Sur: parada de planta de invierno",
  "Durante la parada de julio el equipo de mantenimiento de Envases del Sur cambió rulemanes, correas y protecciones de dos "
  "líneas. Ombú entregó el pedido completo dos días antes de la parada.",
  "Foto de la línea detenida con técnicos trabajando (sin caras, con EPP).", "#MantenimientoIndustrial",
  months={7, 8}, hasta="2025-12")
P("Obras y clientes", "Ampliación de un colegio en Gerli: dos aulas nuevas en vacaciones",
  "En el receso de verano la cooperativa Unión Sur y una cuadrilla de albañiles sumaron dos aulas a un colegio de Gerli. "
  "Material entregado en tres viajes, antes de que arranquen las clases.",
  "Foto de las aulas terminadas, con bancos todavía envueltos.", "#Gerli #Obras", months={2, 3}, hasta="2025-12")
P("Obras y clientes", "Benítez Hnos. suma una cuadrilla y un vehículo",
  "Electricidad Benítez Hnos. sumó una tercera cuadrilla y una utilitaria. Felicitaciones a los hermanos: desde Ombú les "
  "armamos el equipamiento completo de herramientas y EPP.", "Foto de la utilitaria nueva con los hermanos al lado.",
  "#Quilmes #Electricistas", desde="2025-06", hasta="2025-09")
P("Obras y clientes", "Plomería Ramallo cumplió 20 años",
  "Fernando Ramallo empezó con su padre en 2005 y hoy tiene cuatro plomeros a cargo. Veinte años de oficio en Sarandí y "
  "casi todos comprando en Ombú. ¡Feliz aniversario!", "Foto de Fernando con la foto vieja de su padre en el taller.",
  "#Sarandí #Plomería", desde="2025-04", hasta="2025-07")
P("Obras y clientes", "Administración Ferreyra pintó 6 fachadas este año",
  "Seis edificios de Avellaneda con fachada nueva en 2025, todos con látex exterior y fijador Ceibo. La Administración "
  "Ferreyra coordina las obras y nosotros las entregas.", "Collage de 2 fachadas antes y después.",
  "#Consorcios #Fachadas", months={10, 11, 12}, hasta="2025-12")
P("Obras y clientes", "Nuevo cliente: Montajes Industriales Iriarte (Lanús)",
  "Montajes Iriarte abrió cuenta corriente en Ombú en marzo. Hacen montaje de cañerías y estructuras para plantas de la zona "
  "sur. ¡Bienvenidos!", "Foto del equipo en el depósito, retirando el primer pedido.", "#NuevoCliente #Lanús", desde="2025-04", hasta="2025-06")
P("Obras y clientes", "Un año de pedidos de Talleres Ferraro, en números",
  "52 pedidos, 1.900 discos de corte, 480 kg de electrodos y 0 entregas tarde. Así fue 2025 con Talleres Ferraro, el cliente "
  "que más pidió por reparto este año.", "Placa con números grandes sobre foto del taller.", "#Gerli #Clientes",
  months={12}, hasta="2025-12")

C("Obras y clientes", "Lanús Oeste: la obra de Bermejo, de la excavación a la estructura",
  "Seis meses de obra en seis fotos. Así avanzó el edificio de Constructora Bermejo en Lanús Oeste, con materiales de Ombú.",
  "Carrusel 7 placas con fotos de avance mes a mes.", "#ConstructoraBermejo #AvanceDeObra",
  desde="2025-06", hasta="2025-12")
C("Obras y clientes", "Montajes Iriarte: así se monta una línea de vapor",
  "Montajes Industriales Iriarte nos mostró el montaje de una línea de vapor en una planta de Lanús: soportes, bridas, "
  "juntas y pruebas de presión.", "Carrusel 6 placas con fotos de obra industrial (con EPP, sin caras).",
  "#MontajeIndustrial", desde="2025-06", hasta="2025-12")
C("Obras y clientes", "Fachadas 2025 de la Administración Ferreyra",
  "Antes y después de tres fachadas de consorcios de Avellaneda, con cantidades de pintura usadas en cada una.",
  "Carrusel 7 placas, pares antes/después.", "#Fachadas #Consorcios", months={11, 12}, hasta="2025-12")
C("Obras y clientes", "2025 en obras de clientes",
  "Un galpón, un supermercado, 48 departamentos, un colegio y decenas de obras chicas. Un repaso por las obras de clientes "
  "que contamos este año.", "Carrusel 8 placas con una foto por obra.", "#Obras2025", months={12}, hasta="2025-12")

# ======================================================================= OBRAS Y CLIENTES · 2026
P("Obras y clientes", "Bermejo arrancó su segunda obra en Remedios de Escalada",
  "Constructora Bermejo empezó un edificio de 32 unidades en Remedios de Escalada. Ombú vuelve a estar en el pedido de "
  "fijaciones, cables y termofusión, con entregas cada martes.", "Foto del cartel de obra y el obrador.",
  "#ConstructoraBermejo #Escalada", desde="2026-02", hasta="2026-04")
P("Obras y clientes", "Lanús Oeste: Bermejo entregó los 48 departamentos",
  "La obra de Lanús Oeste terminó y las familias ya se mudaron. Fueron dos años de pedidos semanales. Gracias a Bermejo por "
  "la confianza.", "Foto del edificio terminado, con balcones con plantas.", "#ConstructoraBermejo #ObraTerminada", desde="2026-03", hasta="2026-05")
P("Obras y clientes", "La Tuerca de Wilde pasa a la segunda generación",
  "Osvaldo se jubila y La Tuerca queda a cargo de su hija Carla. Sigue el mismo mostrador de madera y siguen comprando en "
  "Ombú. ¡Éxitos, Carla!", "Foto de Osvaldo y Carla detrás del mostrador.", "#Wilde #FerreteríaDeBarrio", desde="2026-02", hasta="2026-05")
P("Obras y clientes", "Talleres Ferraro hizo la estructura de una nave en Avellaneda",
  "Una nave de 800 m² para una distribuidora de alimentos, con 22 toneladas de perfiles soldados en el taller de Gerli. "
  "Discos y electrodos, por reparto cada lunes.", "Foto de la nave con la estructura completa y una grúa.",
  "#Gerli #EstructurasMetálicas", desde="2026-01")
P("Obras y clientes", "Envases del Sur renovó la iluminación de la planta con LED",
  "120 artefactos LED, 3 km de cable y tableros nuevos. El equipo de mantenimiento de Envases del Sur hizo el cambio en tres "
  "fines de semana sin parar la producción.", "Foto nocturna de la nave iluminada.", "#Avellaneda #LED",
  desde="2026-03")
P("Obras y clientes", "Cooperativa Unión Sur cumple ocho años",
  "Empezaron 6, hoy son 14 asociados y hacen la herrería de obras en toda la zona sur. Felicitaciones a la Cooperativa Unión "
  "Sur por sus ocho años.", "Foto grupal en el taller con un cartel de cumpleaños hecho con chapa.",
  "#Cooperativas #Avellaneda", desde="2026-05")

C("Obras y clientes", "Remedios de Escalada: la nueva obra de Bermejo",
  "Excavación, pilotes y platea: los primeros tres meses de la obra de 32 unidades de Constructora Bermejo.",
  "Carrusel 5 placas con fotos de avance y fecha.", "#ConstructoraBermejo #AvanceDeObra", desde="2026-04")
C("Obras y clientes", "Nave de 800 m²: Talleres Ferraro, del plano al montaje",
  "Cómo una metalúrgica de Gerli fabricó y montó una nave completa: plano, corte, soldadura, pintura y montaje con grúa.",
  "Carrusel 6 placas con fotos del taller y de la obra.", "#Gerli #Metalúrgica", desde="2026-02")

# ======================================================================= TÉCNICO · posts (evergreen)
P("Técnico", "La térmica protege al cable: nunca pongas una más grande",
  "Si cambiás una térmica de 16 A por una de 25 «porque saltaba», el cable de 2,5 mm² queda sin protección. La térmica se "
  "elige por el cable, no por lo que querés enchufar. Ante la duda, consultá con un electricista matriculado.",
  "Placa con térmica de 16 A en verde y de 25 A tachada en rojo, cable al lado.", "#Electricidad #Seguridad")
P("Técnico", "Termofusión: tres errores que arruinan una unión",
  "1) Calentar de menos: la placa tiene que estar a 260 °C. 2) Girar el caño al encastrar: se empuja derecho. 3) Mover la "
  "unión antes de que enfríe. Gustavo lo explica en el mostrador cada vez que alguien pregunta.",
  "Foto macro de una unión bien hecha con el anillo de material parejo.", "#Termofusión #Plomería #DatoTécnico")
P("Técnico", "Disco de corte: siempre con protector y por debajo de las RPM del disco",
  "Cada disco tiene impresas las RPM máximas. Si la amoladora gira más rápido, el disco puede romperse. Y el protector no se "
  "saca nunca. Dos reglas que evitan la mayoría de los accidentes con amoladora.",
  "Foto macro de la etiqueta del disco con las RPM marcadas.", "#Amoladora #SeguridadLaboral")
P("Técnico", "Tarugo del 8, tornillo del 5: la cuenta que no falla",
  "Para que el tarugo agarre, el tornillo tiene que ser del diámetro justo. Tarugo del 6 con tornillo de 3,5 a 4; del 8 con "
  "4,5 a 5; del 10 con 6. Y el largo del tornillo, siempre más largo que el tarugo más lo que fijás.",
  "Placa tipo tabla con tarugos y tornillos en fila.", "#Fijaciones #DatoDeMostrador")
P("Técnico", "Membrana líquida: cuántos kilos por metro cuadrado",
  "Entre 1 y 1,5 kg por m² en total, en 3 o 4 manos cruzadas y con malla en las uniones. Si te sobra mucho balde, pusiste "
  "poco. Si te falta, revisá que la superficie estuviera limpia y seca.",
  "Foto de rodillo aplicando membrana blanca en una terraza.", "#Impermeabilización #Techos", months={9, 10, 11, 2, 3})
P("Técnico", "Electrodo 6013 o 7018: cuándo usar cada uno",
  "El 6013 es para herrería general y chapa fina: arco suave, fácil de usar. El 7018 es de bajo hidrógeno, para estructuras "
  "que van a soportar carga, y hay que guardarlo seco. ¿Dudas? Consultá en el mostrador técnico.",
  "Foto de las dos cajas de electrodos con un cordón de soldadura de cada uno.", "#Soldadura #ElectrodosPuelche")
P("Técnico", "Diferencial: apretá el botón de prueba una vez por mes",
  "Todos los diferenciales tienen un botón «T». Si lo apretás y no corta, el diferencial no te está protegiendo y hay que "
  "cambiarlo. Lleva un segundo y puede salvar una vida.", "Foto macro de un dedo apretando el botón de prueba.",
  "#Electricidad #Seguridad")
P("Técnico", "Pintar exteriores en verano: ni al sol del mediodía ni con lluvia a la vista",
  "El látex exterior necesita secar de a poco. Con más de 30 °C o sol directo se seca mal y queda marcado. Pintá temprano o "
  "a la tarde, y no si anuncian lluvia en las próximas seis horas.",
  "Foto de un pintor en andamio a primera hora, luz cálida.", "#Pintura #Fachadas", months={11, 12, 1, 2})
P("Técnico", "Gas: los materiales los vendemos; la instalación, solo gasista matriculado",
  "Antes del invierno se multiplican las consultas por calefactores y cañerías. Todo el material de gas que vendemos está "
  "aprobado, pero la instalación y la prueba la hace un gasista matriculado. Siempre.",
  "Foto de accesorios de gas aprobados sobre mesa, con la llave de paso amarilla en primer plano.",
  "#Gas #Seguridad #Invierno", months={4, 5, 6})
P("Técnico", "Cómo guardar los electrodos para que no tomen humedad",
  "Caja cerrada, lugar seco y lejos del piso. Los de bajo hidrógeno, una vez abiertos, en estufa o recipiente hermético. Un "
  "electrodo húmedo hace poros en la soldadura.", "Foto de electrodos en un recipiente hermético sobre estante del taller.",
  "#Soldadura #DatoTécnico")
P("Técnico", "Mecha para hormigón sin percutor no avanza",
  "Si la mecha patina y no entra, fijate dos cosas: que el taladro esté en modo percutor y que la mecha sea de widia. Para "
  "hormigón armado, rotomartillo SDS. No hace falta más fuerza, hace falta la herramienta justa.",
  "Foto del selector del taladro en la posición de martillo.", "#Taladro #Hormigón")
P("Técnico", "Silicona acética o neutra: en metales y mármoles, neutra",
  "La acética (la que huele a vinagre) es para vidrio y cerámica. En aluminio, metales, mármol o granito, neutra: la acética "
  "los mancha y los corroe.", "Foto de dos cartuchos, uno con una mancha sobre mármol al lado.", "#Selladores #DatoDeMostrador")
P("Técnico", "Escalera apoyada: la regla del uno a cuatro",
  "Por cada cuatro metros de altura, la base va a un metro de la pared. Y la escalera tiene que pasar un metro por encima del "
  "punto de apoyo si vas a subir a un techo.", "Ilustración simple con la escalera, la pared y las medidas.",
  "#SeguridadEnAltura #Escaleras")
P("Técnico", "Caño de PPR expuesto al sol: protegelo",
  "El polipropileno se degrada con los rayos UV. Si el caño queda a la intemperie, cubrilo con aislante o pintalo. Un caño "
  "al sol dura años menos.", "Foto de un caño de PPR con aislante en una terraza.", "#Termofusión #Plomería")

# ======================================================================= TÉCNICO · carruseles (evergreen)
C("Técnico", "Qué sección de cable va en cada circuito",
  "Iluminación, tomas, aire acondicionado y cocina eléctrica. Pasá para ver la sección mínima de cable para cada circuito de "
  "una vivienda y la térmica que corresponde. Siempre con un electricista matriculado.",
  "Carrusel 6 placas tipo tabla, con rollos de colores ilustrados.", "#Electricidad #Cables")
C("Técnico", "Termofusión paso a paso en seis fotos",
  "Cortar a escuadra, marcar la profundidad, calentar, encastrar sin girar, sostener y dejar enfriar. Así se hace una unión "
  "que no pierde.", "Carrusel 7 placas con fotos macro de cada paso y tiempo indicado.", "#Termofusión #PasoAPaso")
C("Técnico", "Impermeabilizar una terraza: preparación, imprimación, manos y malla",
  "La membrana dura lo que dura la preparación. Pasá para ver los cinco pasos para impermeabilizar una terraza antes de las "
  "lluvias.", "Carrusel 6 placas con fotos de obra de cada paso.", "#Impermeabilización #Techos",
  months={9, 10, 11, 2, 3})
C("Técnico", "Soldadura: el EPP completo del soldador",
  "Careta, guantes de puño largo, delantal de cuero, polainas y protección respiratoria si soldás en lugar cerrado. Una placa "
  "por elemento y por qué no se negocia.", "Carrusel 6 placas: soldador equipado y detalle de cada elemento.",
  "#Soldadura #EPP")
C("Técnico", "Anclaje químico: cuándo usarlo y cómo instalarlo",
  "Para cargas pesadas, bordes de losa o ladrillo hueco, el tarugo no alcanza. Pasá para ver cómo se instala un anclaje "
  "químico paso a paso: perforar, limpiar, inyectar, colocar y esperar.",
  "Carrusel 6 placas con fotos de cada paso y tiempos de curado.", "#Fijaciones #AnclajeQuímico")
C("Técnico", "Pintar una fachada: cuánto látex necesitás",
  "Rendimiento por litro, cantidad de manos y fijador. Con un ejemplo real: una fachada de 120 m² de un edificio de "
  "Avellaneda.", "Carrusel 5 placas con cálculo y foto de la fachada.", "#Pintura #Fachadas", months={9, 10, 11})
C("Técnico", "Mantenimiento de la amoladora: escobillas, ventilación y cable",
  "Una amoladora bien cuidada dura años. Pasá para ver qué revisar cada mes y cuándo llevarla al servicio técnico.",
  "Carrusel 5 placas con fotos de la amoladora desarmada y cada punto a revisar.", "#Herramientas #Mantenimiento")
C("Técnico", "El tablero de una casa: qué lleva y en qué orden",
  "Interruptor general, diferencial y térmicas por circuito. Pasá para entender cómo se arma un tablero domiciliario y "
  "por qué el diferencial va antes.", "Carrusel 5 placas con esquema del tablero y foto de uno real.",
  "#Electricidad #TableroEléctrico")
C("Técnico", "Bomba presurizadora: instalación correcta en cinco pasos",
  "Ubicación, válvula de retención, llaves de paso, conexión eléctrica con protección y primera puesta en marcha.",
  "Carrusel 6 placas con fotos de una instalación en un lavadero.", "#BombasParaná #Plomería",
  months={10, 11, 12, 1, 2})

# ======================================================================= TÉCNICO · 2025
P("Técnico", "Capacitación Litoral: lo que más preguntaron los instaladores",
  "En la capacitación de termofusión con Litoral, en el salón del depósito, 38 instaladores hicieron sus preguntas. Las tres "
  "más repetidas: temperatura en invierno, uniones con rosca y reparación de caños perforados.",
  "Foto del salón con instaladores alrededor de la mesa de práctica.", "#Capacitación #Litoral", desde="2025-07", hasta="2025-09")
P("Técnico", "Charla de soldadura con Puelche: 45 soldadores en el depósito",
  "En septiembre, un técnico de Electrodos Puelche explicó en el depósito cómo elegir el electrodo, el amperaje y la posición. "
  "Fueron 45 soldadores, hubo práctica con máquina y cierre con choripán. Ya estamos armando la próxima: si querés que te "
  "avisemos, dejá tu nombre en el mostrador.", "Foto de la práctica con careta y chispas (archivo de la charla del 25/9).",
  "#Soldadura #Capacitación", desde="2025-10", hasta="2025-12")
P("Técnico", "Calden 20V: cómo cuidar las baterías de litio",
  "No las dejes en la camioneta al sol, no las guardes descargadas y usá el cargador original. Así duran hasta tres veces "
  "más. Dato de Calden para la línea 20V.", "Foto de la batería en el cargador con la luz verde encendida.",
  "#Calden #SinCable", desde="2025-05", hasta="2025-12")
P("Técnico", "Discos Ombú Pro: cómo los probamos antes de venderlos",
  "Seis meses, tres talleres clientes y más de 2.000 cortes. Antes de poner el nombre Ombú Pro en un disco, medimos cortes "
  "por disco, desgaste y vibración contra las marcas que ya vendíamos.",
  "Foto de Gustavo midiendo un disco gastado con calibre.", "#OmbúPro #DiscosDeCorte",
  desde="2025-08", hasta="2025-12")
P("Técnico", "Ola polar: protegé los caños expuestos",
  "Con temperaturas bajo cero, el agua quieta en los caños expuestos puede congelarse y romperlos. Aislante de espuma, cinta "
  "y, si se puede, dejar correr un hilo de agua a la noche.", "Foto de caño con aislante de espuma en un patio con escarcha.",
  "#Invierno #Plomería", months={6, 7}, hasta="2025-12")
P("Técnico", "Membrana Ceibo Fibrada Plus: cómo se aplica",
  "La nueva membrana no necesita malla en paños grandes, pero sí en uniones y babetas. Primera mano diluida al 10 %, después "
  "dos manos puras cruzadas. Dato del técnico de Ceibo.", "Foto de la aplicación con pinceleta en una babeta.",
  "#Ceibo #Impermeabilización", desde="2025-09", hasta="2025-12", months={9, 10, 11, 12})

C("Técnico", "Capacitación Litoral: los cinco consejos que dio el técnico",
  "Resumen de la capacitación de termofusión de junio: temperatura, tiempos por diámetro, uniones con rosca, reparaciones y "
  "pruebas de presión.", "Carrusel 6 placas con fotos de la capacitación y un dato por placa.",
  "#Capacitación #Termofusión", desde="2025-07", hasta="2025-12")
C("Técnico", "Calden 20V: qué batería elegir para cada trabajo",
  "2 Ah para atornillar, 4 Ah para perforar todo el día, 6 Ah para amoladora. Pasá para ver cuánto dura cada una con cada "
  "herramienta.", "Carrusel 5 placas con tabla de autonomía y fotos de las baterías.", "#Calden #SinCable",
  desde="2025-05", hasta="2025-12")
C("Técnico", "Amperaje según el electrodo: la tabla de Puelche",
  "Para cada diámetro de electrodo, un rango de amperaje. Pasá para ver la tabla que entregó el técnico de Puelche en la "
  "charla de septiembre.", "Carrusel 5 placas tipo tabla con foto de máquina de soldar.", "#Soldadura #ElectrodosPuelche", desde="2025-10", hasta="2025-12")

# ======================================================================= TÉCNICO · 2026
P("Técnico", "Brushless: por qué un motor sin escobillas dura más",
  "Sin carbones no hay roce ni chispa: el motor calienta menos, pierde menos energía y no necesita cambio de escobillas. Por "
  "eso la línea Brushless de Calden rinde más por carga.", "Ilustración de corte de motor con y sin escobillas.",
  "#Calden #Brushless", desde="2026-03")
P("Técnico", "Guantes anticorte: qué significa el nivel 5",
  "La norma clasifica los guantes según la resistencia al corte. El nivel 5 es para chapa, vidrio y perfiles con rebaba. "
  "Los anticorte Ombú Pro son nivel 5 y siguen siendo finos para trabajar.",
  "Foto de guante anticorte sosteniendo una chapa con filo.", "#EPP #OmbúPro", desde="2026-02")
P("Técnico", "Cable libre de halógenos: por qué lo piden los pliegos",
  "En un incendio, el cable común larga humo negro y gases tóxicos. El LSOH casi no hace humo y no larga halógenos: por eso "
  "lo exigen escuelas, hospitales y edificios públicos.", "Foto del rollo LSOH y del rollo común lado a lado.",
  "#Cables #ObraPública", desde="2026-02")
P("Técnico", "Termofusora digital: cómo saber que la placa está lista",
  "La termofusora Litoral Digital muestra la temperatura real y da una señal sonora al llegar a 260 °C. En invierno tarda "
  "más: esperá la señal aunque el piloto ya esté encendido.", "Foto de la termofusora con el display encendido.",
  "#Litoral #Termofusión", desde="2026-05")
P("Técnico", "Capacitación de gas 2026: 52 instaladores en el depósito",
  "Con el frío llegan las consultas. Hicimos la capacitación anual de materiales de gas aprobados con un gasista matriculado "
  "invitado. Gracias a los 52 instaladores que vinieron.", "Foto del salón con la mesa de accesorios.",
  "#Gas #Capacitación", months={5, 6, 7}, desde="2026-06")

C("Técnico", "Guía de EPP 2026: qué cambió en la línea Ombú Pro",
  "Guantes, anteojos y auditivos Ombú Pro con su norma, uso recomendado y talle. Una placa por producto.",
  "Carrusel 6 placas sobre fondo rojo Ombú.", "#EPP #OmbúPro", desde="2026-03")
C("Técnico", "Instalación eléctrica en obra pública: lo que pide el pliego",
  "Cable LSOH, cañería metálica, tableros con protecciones y cartelería. Pasá para ver lo que piden los pliegos de "
  "escuelas y centros de salud de la provincia.", "Carrusel 6 placas con fotos de materiales.", "#ObraPública",
  desde="2026-03")
C("Técnico", "Baterías 20V: Brushless y clásica, cuánto rinde cada una",
  "Comparamos cuántos agujeros de 8 mm en hormigón hace cada taladro con una batería de 4 Ah. Spoiler: la diferencia es "
  "grande.", "Carrusel 5 placas con números grandes y foto de la prueba en el depósito.", "#Calden #Brushless",
  desde="2026-04")

# ======================================================================= INSTITUCIONAL · posts (evergreen)
P("Institucional", "El depósito de Ombú: 2.800 m² y 12.400 artículos",
  "Detrás del mostrador de Av. Mitre hay un depósito de 2.800 m² con 12.400 artículos codificados. Así podemos entregar en el "
  "día la mayoría de los pedidos de la zona sur.", "Foto gran angular del pasillo central del depósito con racks llenos.",
  "#DepósitoOmbú #Logística")
P("Institucional", "Gustavo Ferrando, mostrador técnico: 22 años resolviendo consultas",
  "Si alguna vez preguntaste qué mecha llevar o qué térmica poner, seguro te atendió Gustavo. Lleva 22 años en el mostrador "
  "técnico de Ombú.", "Retrato de Gustavo en el mostrador, con el exhibidor de brocas atrás.", "#EquipoOmbú")
P("Institucional", "Raúl Sequeira arma los pedidos de reparto desde las 6:30",
  "Antes de que abra el mostrador, Raúl y su equipo ya están armando los pedidos que salen a obra. Por eso los pedidos que "
  "entran antes de las 11 salen en el día en Avellaneda.", "Foto de Raúl con planilla y pallets, luz del amanecer.",
  "#EquipoOmbú #Logística")
P("Institucional", "Marta Quiroga, Compras: cómo elegimos a los proveedores",
  "Stock, plazo de entrega, garantía y que el producto aguante en obra. Marta lleva 15 años en Compras y es la que dice qué "
  "entra al mostrador y qué no.", "Retrato de Marta con muestras de producto sobre el escritorio.", "#EquipoOmbú #Compras")
P("Institucional", "Nueve vendedores en la calle todos los días",
  "Avellaneda, Lanús, Quilmes, Lomas, Berazategui y Florencio Varela. Nuestros 9 vendedores visitan a los clientes en su obra "
  "o en su taller, toman pedidos y resuelven reclamos.", "Foto grupal de los vendedores en la vereda del local a las 8.",
  "#VendedoresOmbú #ZonaSur")
P("Institucional", "Cuenta corriente Ombú: cómo abrirla",
  "Constancia de CUIT, inscripción en IVA, dos referencias comerciales y el formulario que te da tu vendedor. En una semana "
  "tenés tu cuenta corriente con factura A, plazo y precios de cuenta.",
  "Placa con los 4 requisitos en lista, foto del mostrador de fondo.", "#CuentaCorriente #Empresas")
P("Institucional", "Factura A en el momento, en el mostrador",
  "Llevás el material y te vas con la factura A. Sin esperar el mail. Para las empresas que necesitan el comprobante el "
  "mismo día para rendir la obra.", "Foto de la caja del mostrador con un cliente retirando la factura (de espaldas).",
  "#Facturación #Empresas")
P("Institucional", "Horarios del mostrador y del depósito",
  "Mostrador: lunes a viernes de 7:30 a 17 y sábados de 8 a 12:30. Retiro por depósito: lunes a viernes de 7 a 16. "
  "Reparto: pedidos antes de las 11 salen en el día en Avellaneda.", "Placa tipográfica con horarios y foto de la fachada.",
  "#Horarios")
P("Institucional", "Ombú busca vendedor/a de calle para zona Quilmes y Berazategui",
  "Buscamos vendedor/a con experiencia en ferretería industrial o materiales eléctricos, movilidad propia y ganas de "
  "trabajar con clientes de obra. Mandá tu CV a rrhh@ferreteriaombu.com.ar con el asunto «Vendedor Quilmes».",
  "Placa de búsqueda con foto de la fachada y el logo.", "#Empleo #Búsqueda #Ventas", red=LI)
P("Institucional", "Ombú busca auxiliar de depósito con carnet de autoelevador",
  "Buscamos auxiliar de depósito con carnet de autoelevador vigente, para turno mañana (6:30 a 15). Zona Avellaneda. "
  "CV a rrhh@ferreteriaombu.com.ar con el asunto «Depósito».", "Placa de búsqueda con foto del autoelevador en el depósito.",
  "#Empleo #Logística", red=LI)

# ======================================================================= INSTITUCIONAL · carruseles (evergreen)
C("Institucional", "Un día en Ombú en seis fotos",
  "6:30 arranca el depósito, 7:30 abre el mostrador, 8 salen los vendedores, 11 se cierra el reparto del día, 13 llegan los "
  "proveedores y 17 se baja la persiana. Así es un día en Ombú.", "Carrusel 7 placas con foto y hora en cada una.",
  "#UnDíaEnOmbú #EquipoOmbú")
C("Institucional", "Cómo pedir en Ombú: mostrador, vendedor, teléfono o mail",
  "Cuatro formas de hacer tu pedido y cuándo conviene cada una. Pasá para ver horarios de corte del reparto y qué datos "
  "tener a mano.", "Carrusel 5 placas con íconos y foto de cada canal.", "#Pedidos #CuentaCorriente")
C("Institucional", "El mostrador técnico: quiénes te atienden",
  "Gustavo, Lucas y Daniela atienden el mostrador técnico. Pasá para conocer a cada uno y en qué rubro es especialista.",
  "Carrusel 4 placas con retrato y especialidad de cada uno.", "#EquipoOmbú")

# ======================================================================= INSTITUCIONAL · 2025
P("Institucional", "Ampliamos el depósito: nuevo sector de cables",
  "Sumamos 400 m² al depósito para el sector de cables y conductores. Más racks, más stock de Riachuelo y despacho más "
  "rápido para obras grandes.", "Foto del nuevo sector con racks de rollos y piso pintado.", "#DepósitoOmbú", desde="2025-05", hasta="2025-07")
P("Institucional", "Nueva camioneta para el reparto de Quilmes y Berazategui",
  "Sumamos una camioneta más a la flota. Desde este mes Quilmes y Berazategui tienen reparto todos los días, no solo martes "
  "y jueves.", "Foto de la camioneta nueva ploteada con el logo, frente al local.", "#Reparto #Logística", desde="2025-06", hasta="2025-08")
P("Institucional", "Resumen de cuenta corriente por mail, todos los meses",
  "Desde agosto, cada cuenta corriente recibe el primer día hábil del mes el resumen con facturas, pagos y saldo. Si no te "
  "llegó, avisale a tu vendedor para actualizar el mail.", "Mockup del resumen en pantalla de celular.",
  "#CuentaCorriente", desde="2025-08", hasta="2025-10")
P("Institucional", "Ombú busca administrativo/a de cuentas corrientes",
  "Buscamos administrativo/a con experiencia en cobranzas y cuentas corrientes, manejo de planillas de cálculo y buena "
  "atención telefónica. Jornada completa en Avellaneda. CV a rrhh@ferreteriaombu.com.ar.",
  "Placa de búsqueda con foto de la oficina.", "#Empleo #Administración", red=LI, hasta="2025-12")
P("Institucional", "2025 en Ombú: lo que hicimos este año",
  "Ampliamos el depósito, sumamos una camioneta, lanzamos discos Ombú Pro y la línea Calden 20V, y dimos dos "
  "capacitaciones. Gracias a cada cliente por un año de trabajo.", "Placa resumen con 5 íconos y números.",
  "#Balance2025", months={12}, hasta="2025-12")
P("Institucional", "Raúl cumplió 25 años en Ombú",
  "Raúl Sequeira entró al depósito en 2000 como ayudante. Hoy coordina el reparto y el depósito completo. ¡Gracias por estos "
  "25 años, Raúl!", "Foto de Raúl con el equipo del depósito y una torta.", "#EquipoOmbú", desde="2025-03", hasta="2025-05")

C("Institucional", "El nuevo sector de cables, por dentro",
  "Racks, señalización por sección y color, y un puesto de corte a medida. Pasá para ver cómo quedó el sector nuevo del "
  "depósito.", "Carrusel 5 placas con fotos del sector.", "#DepósitoOmbú", desde="2025-05", hasta="2025-12")
C("Institucional", "Capacitaciones 2025: Litoral y Puelche",
  "Dos capacitaciones, más de 80 instaladores y soldadores. Un repaso por lo que pasó en el salón del depósito.",
  "Carrusel 6 placas con fotos de ambas jornadas.", "#Capacitación", desde="2025-10", hasta="2025-12")

# ======================================================================= INSTITUCIONAL · 2026
P("Institucional", "Diego Montes se suma a Ombú como responsable de Sistemas",
  "Diego viene a ordenar lo que no se ve: el sistema de gestión, el catálogo digital y la base de clientes. Bienvenido, "
  "Diego.", "Retrato de Diego en la oficina con dos monitores.", "#EquipoOmbú", desde="2026-02", hasta="2026-03")
P("Institucional", "Reparto por zonas: así organizamos las entregas en 2026",
  "Lunes y jueves Lanús y Lomas, martes y viernes Quilmes y Berazategui, todos los días Avellaneda. Con las zonas fijas, "
  "sabés qué día llega tu pedido antes de hacerlo.", "Mapa de la zona sur con las zonas pintadas en colores.",
  "#Reparto #Logística", desde="2026-03")
P("Institucional", "Nuevo sector de EPP en el mostrador",
  "Reorganizamos el mostrador: ahora el EPP tiene su sector, con probador de guantes y anteojos. Probá antes de llevar.",
  "Foto del sector nuevo con exhibidores de EPP.", "#EPP #Mostrador", desde="2026-03", hasta="2026-05")
P("Institucional", "Ombú busca técnico/a para el mostrador de electricidad",
  "Buscamos técnico/a electricista o estudiante avanzado/a para el mostrador técnico. Conocimiento de protecciones, cables y "
  "tableros. CV a rrhh@ferreteriaombu.com.ar con el asunto «Mostrador técnico».",
  "Placa de búsqueda con foto del mostrador.", "#Empleo #Electricidad", red=LI, desde="2026-04")

C("Institucional", "Reparto 2026: qué día llega tu pedido",
  "Una placa por zona con días de reparto, horario de corte y cómo pedir. Guardalo o pasáselo al que hace los pedidos en tu "
  "empresa.", "Carrusel 6 placas con mapa por zona.", "#Reparto", desde="2026-03")
C("Institucional", "El mostrador nuevo, por dentro",
  "Sector de EPP, exhibidor de Ombú Pro y mostrador técnico ampliado. Pasá para ver cómo quedó.",
  "Carrusel 5 placas con fotos del mostrador reorganizado.", "#Mostrador", desde="2026-04")

# ======================================================================= FECHAS (evergreen, seasonal)
P("Fechas", "Vuelta a la obra: qué conviene reponer en febrero",
  "Discos, mechas, guantes, cascos y fijaciones: lo que se gastó antes de las vacaciones y se nota recién el primer día de "
  "obra. Revisá la caja de herramientas y pedí antes del lunes.",
  "Foto de una caja de herramientas abierta, casi vacía, sobre la tarima.", "#VueltaALaObra", months={2})
P("Fechas", "Se viene el frío: revisá la instalación de gas antes de prender",
  "Antes de prender la estufa, que un gasista matriculado revise la instalación y la ventilación. Los materiales aprobados, "
  "en Ombú.", "Foto de una estufa de tiro balanceado con la llave de paso.", "#Invierno #Gas", months={5})
P("Fechas", "Primavera: arranca la temporada de fachadas",
  "Con días más largos y menos lluvia, los consorcios arrancan con las fachadas. Látex, fijador, enduido y andamios: "
  "armamos el pedido completo.", "Foto de una fachada con andamio y pintores en altura.", "#Primavera #Fachadas",
  months={9})
P("Fechas", "Cierre de obras de fin de año: pedí antes del receso",
  "En diciembre se terminan muchas obras a la vez y los proveedores cortan antes. Si tenés que cerrar una obra, adelantá el "
  "pedido en noviembre.", "Foto de pallets listos para despachar con un calendario de diciembre de fondo.",
  "#FinDeAño #Obras", months={11})
P("Fechas", "Feriados largos de abril: pedí con tiempo",
  "Este mes hay feriados que cortan la semana. El reparto no sale en los feriados: si tenés obra, adelantá el pedido un día.",
  "Placa con calendario y los feriados marcados en rojo.", "#Feriados", months={4}, hasta="2025-12")
P("Fechas", "Vacaciones de invierno: el depósito no para",
  "Mientras los chicos están de vacaciones, el mantenimiento de las escuelas y plantas no para. Trabajamos con horario "
  "normal toda la quincena.", "Foto de pallets saliendo hacia una escuela.", "#Invierno", months={7}, hasta="2025-12")
C("Fechas", "Checklist de fin de año para el taller",
  "Inventario, mantenimiento de herramientas, reposición de EPP y pedido de enero. Pasá la lista para cerrar el año "
  "ordenado.", "Carrusel 5 placas tipo checklist con tildes.", "#FinDeAño", months={12})

# ======================================================================= flexible (post or carousel)
PC("Producto", "Ombú Pro: llaves, brocas y fijaciones con garantía de mostrador",
   "Si un producto Ombú Pro falla, lo cambiás en el mostrador sin vueltas. Así de seguros estamos de lo que elegimos para "
   "nuestra marca.", "Foto de la línea Ombú Pro en el exhibidor con el cartel de garantía.", "#OmbúPro")
PC("Producto", "Pistolas de calor, sopletes y gas en cartucho",
   "Para soldar caños de cobre, retraer termocontraíble o despegar pisos vinílicos. Tenemos pistolas de calor Calden y "
   "sopletes de cartucho con repuestos.", "Foto de la pistola de calor en uso sobre termocontraíble.", "#Herramientas")
PC("Técnico", "Precintos, abrazaderas y cintas: el kit del electricista ordenado",
   "Precintos de nylon por largo, abrazaderas por diámetro y cintas aisladoras por color. Lo chico que siempre falta en obra.",
   "Foto cenital de una caja organizadora con todo ordenado por color.", "#Electricidad #Organización")
PC("Técnico", "Escuadra, nivel y cinta: la medición también es herramienta",
   "Un nivel descalibrado arruina una obra entera. Cómo controlar el nivel de burbuja contra una pared en dos minutos.",
   "Foto del nivel apoyado en una pared con la burbuja en el centro.", "#Medición #DatoTécnico")
PC("Obras y clientes", "Fotos de clientes: mandanos tu obra",
   "¿Hiciste una obra con materiales de Ombú? Mandanos fotos a tu vendedor y la contamos en nuestras redes, con tu "
   "autorización.", "Collage de 4 fotos de obras de clientes.", "#ClientesOmbú")
PC("Institucional", "Por qué Ombú: 3.100 cuentas corrientes en la zona sur",
   "Electricistas, plomeros, constructoras, talleres y plantas. 3.100 cuentas corrientes confían en Ombú para trabajar todos "
   "los días.", "Placa con el número 3.100 en grande y fotos de clientes en mosaico.", "#ClientesOmbú")

# ======================================================================= more evergreen and 2026
P("Producto", "Rodillos, pinceles y bandejas: el kit del pintor de obra",
  "Rodillo de lana de 22 cm para látex, de espuma para esmalte, pinceletas de 2 y 3 pulgadas, bandeja y extensor. Lo que "
  "lleva un pintor para arrancar una obra, armado en el mostrador en cinco minutos.",
  "Foto cenital del kit ordenado sobre un lienzo manchado de pintura.", "#Pintura #KitDeObra")
P("Producto", "Termocontraíble, borneras y cinta: lo chico que nunca falta",
  "Cinta aisladora en cinco colores, termocontraíble por diámetro y borneras de 2,5 a 10 mm². Tenemos el exhibidor por "
  "medida para que lleves lo justo y la caja cerrada para obra.",
  "Foto macro de borneras y tubos termocontraíbles de colores.", "#Electricidad #DatoDeMostrador")
P("Producto", "Carretilla reforzada: rueda maciza o neumática",
  "La de rueda maciza no se pincha y aguanta escombro; la neumática anda mejor en tierra y barro. Las dos con batea de 90 "
  "litros y chasis reforzado. Elegí según tu obra.", "Foto de las dos carretillas lado a lado en la vereda del depósito.",
  "#Obra #Herramientas")
P("Obras y clientes", "Panadería La Espiga (Sarandí): instalación eléctrica nueva en una semana",
  "Horno eléctrico nuevo, tablero nuevo y 400 metros de cable. Electricidad Benítez Hnos. hizo la instalación de La Espiga "
  "en una semana, con la panadería cerrada solo dos días.", "Foto del tablero nuevo junto al horno, con harina en el aire.",
  "#Sarandí #Electricidad")
P("Obras y clientes", "Urgencia de sábado: una pérdida de agua en un edificio de Avellaneda",
  "Un sábado a las 9, la Administración Ferreyra llamó por una pérdida en la montante de un edificio. A las 10 el plomero "
  "tenía caño, uniones y llaves Litoral en mano. Para eso abrimos los sábados.",
  "Foto de la montante reparada con caño nuevo de PPR.", "#Consorcios #Plomería")
P("Técnico", "Llave de paso: esférica o de compuerta",
  "La esférica corta con un cuarto de vuelta y casi no se traba; la de compuerta regula mejor pero con los años se endurece. "
  "Para cortes generales, esférica. Gustavo te explica cuál va en cada lugar.",
  "Foto de las dos llaves cortadas al medio para ver el mecanismo.", "#Plomería #DatoDeMostrador")
P("Técnico", "Disco diamantado: refrigerá y no lo fuerces",
  "Cortar porcelanato o hormigón con disco diamantado en seco y apurado lo recalienta y lo deja liso. Cortes cortos, dejalo "
  "enfriar y, si el disco es para corte húmedo, con agua.", "Foto de corte de porcelanato con chorro de agua.",
  "#Discos #DatoTécnico")
P("Institucional", "Preguntas del mostrador: ¿hacen envíos fuera de la zona sur?",
  "Sí, con flete a cargo del cliente para Capital y zona oeste, y con nuestro reparto en Avellaneda, Lanús, Lomas, Quilmes, "
  "Berazategui y Varela. Consultá a tu vendedor el costo para tu obra.",
  "Placa de pregunta y respuesta con mapa de la zona sur.", "#PreguntasFrecuentes #Reparto")

P("Producto", "Ceibo Tráfico: pintura para pisos de hormigón",
  "Para playas de estacionamiento, depósitos y talleres: Ceibo Tráfico resiste el paso de autoelevadores y la limpieza con "
  "hidrolavadora. Gris, amarillo demarcación y rojo óxido.", "Foto de un piso de depósito recién pintado con demarcación amarilla.",
  "#Ceibo #PisosIndustriales", desde="2026-02")
P("Producto", "Bulonería zincada: reorganizamos el sector por medida",
  "El sector de bulones, tuercas y arandelas tiene nueva estantería ordenada por diámetro y largo. Del 1/4 al 3/4 pulgada y "
  "de M6 a M20, por unidad o por caja.", "Foto del pasillo nuevo con cajones rotulados por medida.", "#Bulonería",
  desde="2026-04")
P("Obras y clientes", "Benítez Hnos. electrifica una escuela en Berazategui",
  "Electricidad Benítez Hnos. ganó la obra de instalación eléctrica de una escuela secundaria de Berazategui. Cable libre de "
  "halógenos, cañería metálica y tableros nuevos, todo desde Ombú.", "Foto de aula con bandejas portacables nuevas.",
  "#Berazategui #ObraPública", desde="2026-04")
P("Obras y clientes", "Plomería Ramallo cambió 30 termotanques en un complejo de Quilmes",
  "Treinta departamentos, treinta termotanques nuevos y la instalación de agua caliente revisada. Fernando Ramallo y su "
  "equipo lo hicieron en tres semanas.", "Foto de un pasillo técnico con termotanques nuevos alineados.",
  "#Quilmes #Plomería", desde="2026-03")
P("Técnico", "Guantes de nitrilo: cuándo sí y cuándo no",
  "Sirven para aceites, solventes y trabajos de precisión. No sirven para chapa con filo ni para calor. Para eso, anticorte "
  "o vaqueta. Elegir bien el guante es la mitad de la protección.", "Foto de tres guantes con un tilde o cruz según el trabajo.",
  "#EPP #OmbúPro", desde="2026-03")
P("Institucional", "Encuesta a clientes 2026: lo que nos pidieron",
  "Respondieron 412 clientes. Lo más pedido: días fijos de reparto (ya está), catálogo con fotos (ya está) y poder ver el "
  "saldo de la cuenta sin llamar (estamos trabajando). Gracias por responder.",
  "Placa con los tres pedidos y un tilde en los dos cumplidos.", "#Clientes #EncuestaOmbú", desde="2026-04")

P("Producto", "Lista de precios 2026: qué cambió en enero",
  "Calden y Ceibo actualizaron en enero; Riachuelo y Litoral sostienen la lista de diciembre hasta febrero. La lista nueva "
  "ya está en el mail de cada cuenta corriente. Si no te llegó, pedísela a tu vendedor.",
  "Placa tipográfica con las cuatro marcas y una flecha por cada una.", "#ListaDePrecios #CuentaCorriente",
  desde="2026-01", hasta="2026-02")
P("Técnico", "Calor en la obra: agua, sombra y pausas",
  "Con más de 32 °C el trabajo al sol se vuelve peligroso. Agua fresca a mano, pausas a la sombra, ropa clara y el trabajo "
  "pesado temprano. Las insolaciones en obra se previenen.", "Foto de un bidón de agua y vasos en la sombra de un obrador.",
  "#SeguridadLaboral #Verano", desde="2026-01", months={1, 2})
P("Obras y clientes", "Obras de vacaciones: lo que hicieron los clientes en enero",
  "Colegios, plantas paradas y oficinas vacías: enero es el mes de las obras que no se pueden hacer con gente adentro. Tres "
  "trabajos de clientes de Ombú en el receso.", "Collage de tres obras con fecha.", "#ObrasDeVerano",
  desde="2026-01", hasta="2026-02")
C("Técnico", "Aire acondicionado: la instalación eléctrica que necesita un split",
  "Circuito exclusivo, cable de la sección correcta, térmica y diferencial. Pasá para ver qué pide un split de 3.000 "
  "frigorías antes de enchufarlo.", "Carrusel 5 placas con esquema y foto de instalación prolija.",
  "#Electricidad #AireAcondicionado", desde="2026-01", months={12, 1, 2})
P("Técnico", "Heladas 2026: protegé tanques y caños exteriores",
  "Este invierno ya hubo tres heladas fuertes en la zona sur. Aislante de espuma en caños expuestos, tapa bien cerrada en el "
  "tanque y, en obras paradas, vaciar las cañerías de prueba.", "Foto de un tanque en una terraza con escarcha.",
  "#Invierno #Plomería", desde="2026-06", months={6, 7})
P("Producto", "Ropa de trabajo de invierno: camperas y buzos térmicos",
  "Camperas de trabajo con abrigo desmontable, buzos térmicos y chalecos reflectivos con forro. Talles del S al XXXL, con "
  "bordado del logo de tu empresa a pedido (mínimo 12 unidades).", "Foto de cuadrilla con ropa de invierno en obra, sin caras.",
  "#RopaDeTrabajo #Invierno", desde="2026-05", months={5, 6, 7})
P("Obras y clientes", "Remedios de Escalada: la obra de Bermejo va por el cuarto piso",
  "La obra de 32 unidades de Constructora Bermejo ya tiene cuatro de sus ocho losas. Las entregas de los martes siguen con "
  "fijaciones, alambre y EPP para la cuadrilla.", "Foto de la estructura con el cuarto piso hormigonado.",
  "#ConstructoraBermejo #AvanceDeObra", desde="2026-06")
C("Obras y clientes", "Primer semestre 2026 en obras de clientes",
  "Una escuela en Berazategui, una nave en Avellaneda, 30 termotanques en Quilmes y un edificio entregado en Lanús. Lo que "
  "construyeron nuestros clientes en la primera mitad del año.", "Carrusel 6 placas con una foto por obra.",
  "#Obras2026", desde="2026-06")
C("Técnico", "Pintar en invierno: tiempos de secado con frío y humedad",
  "Con menos de 10 °C o mucha humedad, el látex tarda el doble en secar. Pasá para ver cuándo pintar, cuánto esperar entre "
  "manos y qué producto conviene.", "Carrusel 5 placas con termómetro y tiempos por temperatura.", "#Pintura #Invierno",
  desde="2026-06", months={6, 7})

C("Técnico", "Bulones: cómo leer la medida y la clase",
  "Diámetro, paso, largo y clase de resistencia. Pasá para aprender a leer lo que dice la cabeza de un bulón y no volver al "
  "mostrador con la medida equivocada.", "Carrusel 5 placas con macro de cabezas de bulón y medidas.", "#Bulonería",
  desde="2026-04")
C("Institucional", "Encuesta 2026: los resultados completos",
  "Qué valoran los clientes de Ombú, qué mejorarían y qué cambiamos con sus respuestas. Una placa por pregunta.",
  "Carrusel 6 placas con gráficos simples en colores Ombú.", "#EncuestaOmbú", desde="2026-05")
C("Producto", "Pintar un piso de depósito con Ceibo Tráfico, paso a paso",
  "Limpieza, desengrasado, imprimación, dos manos y demarcación. Cómo pintó su depósito un cliente de Lanús en un fin de "
  "semana.", "Carrusel 6 placas con fotos de cada paso.", "#Ceibo #PisosIndustriales", desde="2026-03")

# ======================================================================= NEWSLETTER «Ombú al día» (one per month, pinned)
NL = [
    ("2025-01", "Producto", 33, "Horario de verano, receso del depósito y lista de enero",
     "Asunto: Ombú al día N° 33 · Horario de verano y lista de precios de enero. Secciones: horario de verano del mostrador "
     "(lunes a viernes 7 a 15, sábados cerrados hasta el 15/2); lista de precios de enero con los cambios de Calden y Ceibo; "
     "producto del mes: presurizadoras Bombas Paraná; dato técnico: pintar exteriores en verano.",
     "Header con foto del mostrador vacío a la mañana, luz de verano. Botón «Descargá la lista»."),
    ("2025-02", "Producto", 34, "Vuelta a la obra: stock de EPP y fijaciones",
     "Asunto: Ombú al día N° 34 · Volvé a la obra con stock. Secciones: lo que conviene reponer en febrero (discos, mechas, "
     "EPP); stock reforzado de fijaciones Tala; capacitación de termofusión en junio (preinscripción); cliente del mes: "
     "La Tuerca de Wilde.",
     "Header con foto de pallets de EPP en el depósito. Bloque de cliente con retrato de Osvaldo."),
    ("2025-03", "Producto", 35, "Llegó Calden 20V y lista de precios de marzo",
     "Asunto: Ombú al día N° 35 · Llegó la línea Calden 20V. Secciones: presentación de la línea sin cable (taladro, "
     "amoladora e impacto); kits con batería y cargador; lista de precios de marzo; dato técnico: la térmica protege al cable.",
     "Header con las tres herramientas Calden 20V en fila. Botón «Pedí tu kit»."),
    ("2025-04", "Institucional", 36, "Ampliación del depósito y feriados de Semana Santa",
     "Asunto: Ombú al día N° 36 · Más espacio, más cables. Secciones: obras de ampliación del depósito (nuevo sector de "
     "cables desde mayo); feriados del 17 y 18 de abril y reparto; producto del mes: escaleras tijera de aluminio; obra del "
     "mes: Constructora Bermejo en Lanús Oeste.",
     "Header con foto de la obra de ampliación del depósito. Bloque de feriados con calendario."),
    ("2025-05", "Técnico", 37, "Temporada de gas y calefacción",
     "Asunto: Ombú al día N° 37 · Antes del frío. Secciones: materiales de gas aprobados y la importancia del gasista "
     "matriculado; nuevo sector de cables inaugurado; producto del mes: anteojos antiempaño Seguridad Tandil; capacitación "
     "Litoral el jueves 26 de junio (inscripción abierta, cupo 40).",
     "Header con foto de accesorios de gas aprobados. Botón «Inscribite a la capacitación»."),
    ("2025-06", "Técnico", 38, "Capacitación Litoral y Día de la Ingeniería",
     "Asunto: Ombú al día N° 38 · Últimos lugares para la capacitación Litoral. Secciones: capacitación de termofusión del "
     "26/6 (quedan 6 lugares); saludo por el Día de la Ingeniería; nueva camioneta de reparto para Quilmes y Berazategui; "
     "dato técnico: proteger caños expuestos en la ola polar.",
     "Header con foto de la mesa de práctica de termofusión. Bloque de la camioneta nueva."),
    ("2025-07", "Institucional", 39, "Inventario de mitad de año y resumen de cuenta por mail",
     "Asunto: Ombú al día N° 39 · Sábado 12 de julio cerrado por inventario. Secciones: inventario de mitad de año (sábado "
     "12/7 sin mostrador); desde agosto, resumen de cuenta corriente por mail; resumen de la capacitación Litoral con fotos; "
     "lista de precios de julio.",
     "Header con foto del depósito con etiquetas de inventario. Galería de 3 fotos de la capacitación."),
    ("2025-08", "Producto", 40, "Lanzamiento discos de corte Ombú Pro",
     "Asunto: Ombú al día N° 40 · Discos Ombú Pro: nuestra marca corta. Secciones: lanzamiento de los discos de corte 115 x 1 "
     "mm; cómo los probamos con tres talleres; precio de lanzamiento para cuentas corrientes hasta el 31/8; cliente del mes: "
     "Talleres Ferraro.",
     "Header con chispas de corte y caja Ombú Pro. Bloque de cliente con foto del taller de Gerli."),
    ("2025-09", "Técnico", 41, "Primavera, fachadas y charla de soldadura",
     "Asunto: Ombú al día N° 41 · Temporada de fachadas. Secciones: pinturas Ceibo para fachadas y cálculo de látex; "
     "discos Ombú Pro ahora en 180 y 230 mm; charla de soldadura con Puelche el jueves 25/9; saludo por el Día de la Industria.",
     "Header con fachada con andamio. Botón «Anotate a la charla»."),
    ("2025-10", "Producto", 42, "Impermeabilizar antes de las lluvias",
     "Asunto: Ombú al día N° 42 · Techos listos antes de las tormentas. Secciones: Ceibo Membrana Fibrada Plus (rinde 15 % "
     "más); paso a paso para impermeabilizar una terraza; resumen de la charla de Puelche (45 soldadores); bombas "
     "presurizadoras: stock adelantado para el verano.",
     "Header con terraza recién impermeabilizada, cielo de tormenta. Galería de la charla."),
    ("2025-11", "Institucional", 43, "Cierre de obras y cronograma de entregas de diciembre",
     "Asunto: Ombú al día N° 43 · Planificá diciembre. Secciones: cronograma de reparto de diciembre y último día de "
     "entregas antes del receso; ocho productos que sumamos en 2025; obra del mes: fachadas de la Administración Ferreyra; "
     "lista de precios de noviembre.",
     "Header con calendario de diciembre y camioneta. Grilla de 8 productos."),
    ("2025-12", "Institucional", 44, "Balance 2025, fiestas y receso",
     "Asunto: Ombú al día N° 44 · Gracias por 2025. Secciones: carta de Héctor Gaitán con el balance del año; horarios de "
     "fiestas (24 y 31 hasta las 12) y receso del 29/12 al 2/1 con guardia de mostrador; 2025 en obras de clientes; "
     "felices fiestas del equipo Ombú.",
     "Header con foto del equipo completo en la vereda. Firma de Héctor escaneada."),
    ("2026-01", "Producto", 45, "Horario de verano y lista de precios de enero 2026",
     "Asunto: Ombú al día N° 45 · Arrancamos 2026. Secciones: horario de verano del mostrador; lista de precios de enero; "
     "hidrorrepelente Ceibo para ladrillo visto (nuevo); cable libre de halógenos Riachuelo para obra pública.",
     "Header con fachada del local a la mañana. Botón «Descargá la lista 2026»."),
    ("2026-02", "Producto", 46, "EPP Ombú Pro: nuestra marca llega a los guantes",
     "Asunto: Ombú al día N° 46 · Guantes Ombú Pro. Secciones: lanzamiento de guantes de nitrilo, vaqueta y anticorte Ombú "
     "Pro; catálogo 2026 en PDF (12.400 artículos); Diego Montes se suma como responsable de Sistemas; vuelta a la obra: "
     "qué reponer.",
     "Header con los tres guantes sobre fondo rojo Ombú. Bloque del catálogo con mockup."),
    ("2026-03", "Producto", 47, "Calden Brushless y nuevo sector de EPP",
     "Asunto: Ombú al día N° 47 · Llegó Calden Brushless. Secciones: presentación de la línea Brushless 20V; nuevo sector de "
     "EPP en el mostrador con probador; reparto por zonas fijas desde marzo; obra del mes: Bermejo entregó Lanús Oeste.",
     "Header con taladro Brushless. Mapa de reparto por zonas."),
    ("2026-04", "Técnico", 48, "Reparto por zonas y termofusora digital",
     "Asunto: Ombú al día N° 48 · Qué día llega tu pedido. Secciones: días de reparto por zona; termofusora Litoral Digital; "
     "EPP Ombú Pro: anteojos y auditivos; feriados de abril (2 y 3) y cortes de reparto.",
     "Header con mapa de zonas. Bloque de feriados."),
    ("2026-05", "Técnico", 49, "Capacitación de gas 2026",
     "Asunto: Ombú al día N° 49 · Capacitación de gas: inscripción abierta. Secciones: capacitación anual de materiales de gas "
     "el jueves 21/5 (cupo 50); lo nuevo de 2026 en el mostrador; cliente del mes: Cooperativa Unión Sur cumple ocho años; "
     "lista de precios de mayo.",
     "Header con accesorios de gas. Botón «Inscribite»."),
    ("2026-06", "Institucional", 50, "Mitad de año: cuenta corriente y Día de la Ingeniería",
     "Asunto: Ombú al día N° 50 · Edición 50. Secciones: cincuenta newsletters con nuestros clientes; resumen de la "
     "capacitación de gas (52 instaladores); saludo por el Día de la Ingeniería; recordatorio de inventario de julio.",
     "Header con collage de portadas de newsletters anteriores. Número 50 en grande."),
    ("2026-07", "Institucional", 51, "Inventario de julio y lista de precios",
     "Asunto: Ombú al día N° 51 · Inventario y lista de julio. Secciones: inventario de mitad de año (sábado 11/7 sin "
     "mostrador); lista de precios de julio; feriados del 9 y 10 de julio y reparto; obra del mes: Talleres Ferraro y la nave "
     "de 800 m².",
     "Header con foto del depósito con etiquetas de inventario."),
]
for _ym, _p, _n, _tema, _copy, _vis in NL:
    ITEMS.append(dict(f="N", p=_p, tema=f"Newsletter N° {_n}: {_tema}", copy=_copy, visual=_vis, desde=_ym, hasta=_ym,
                      tags="", **({"com": "Héctor: este es el último que mandamos con ustedes; el de agosto lo armamos "
                                         "internamente con Marta. Gracias por todos estos números."} if _n == 51 else {})))

# ======================================================================= DATED
DATED = [
    dict(fecha=(2025, 1, 6), f="P", p="Fechas", tema="Volvimos: horario de verano del mostrador 2025",
         copy="Después del receso, el mostrador vuelve con horario de verano: lunes a viernes de 7 a 15. Sábados cerrado hasta "
              "el 15 de febrero. El reparto sale normal.",
         tags="#FerreteríaOmbú #HorarioDeVerano", visual="Placa tipográfica con horarios y foto de la persiana subiendo.",
         ocasion="Vuelta del receso", que="Post con horario de verano."),
    dict(fecha=(2025, 5, 1), f="P", p="Fechas", tema="Día del Trabajador 2025: gracias a los que construyen",
         copy="Hoy no abrimos. Feliz día a cada electricista, plomero, soldador, albañil y a todo el equipo de Ombú. El "
              "viernes 2 tampoco hay mostrador: volvemos el sábado de 8 a 12:30.",
         tags="#FerreteríaOmbú #DíaDelTrabajador", visual="Foto en blanco y negro de manos trabajando con herramientas.",
         ocasion="Día del Trabajador", que="Saludo y aviso de feriado puente."),
    dict(fecha=(2025, 6, 6), f="P", p="Fechas", tema="Día de la Ingeniería 2025",
         copy="Feliz día a los ingenieros e ingenieras que calculan, dirigen y firman las obras de la zona sur. Gracias por "
              "elegir a Ombú para abastecerlas.",
         tags="#FerreteríaOmbú #DíaDeLaIngeniería", visual="Foto de planos sobre un capot con casco y cinta métrica.",
         ocasion="Día de la Ingeniería", que="Saludo en LinkedIn e Instagram."),
    dict(fecha=(2025, 6, 13), f="C", p="Fechas", tema="Día del Padre 2025: regalos para el que arregla todo",
         copy="Para el papá que tiene la caja de herramientas más ordenada (o más desordenada) de la familia. Pasá y elegí: "
              "atornillador Calden 20V, juego de llaves Ombú Pro, linterna recargable y más. El domingo es el día.",
         tags="#FerreteríaOmbú #DíaDelPadre", visual="Carrusel 6 placas con productos envueltos en papel kraft.",
         ocasion="Día del Padre (15/6)", que="Carrusel de regalos con productos de mostrador."),
    dict(fecha=(2025, 7, 1), f="P", p="Fechas", tema="Día del Arquitecto 2025",
         copy="Feliz día a los arquitectos y arquitectas que diseñan y dirigen las obras de nuestros clientes. Hoy y siempre, "
              "el mostrador técnico está para lo que necesiten especificar.",
         tags="#FerreteríaOmbú #DíaDelArquitecto", visual="Foto de un plano con escalímetro y lápiz sobre el mostrador.",
         ocasion="Día del Arquitecto", que="Saludo."),
    dict(fecha=(2025, 9, 2), f="P", p="Fechas", tema="Día de la Industria 2025: plantas que trabajan con Ombú",
         copy="Hoy es el Día de la Industria. Abastecemos a plantas de Avellaneda, Lanús y Quilmes que fabrican envases, "
              "alimentos y estructuras. Gracias por confiarnos su mantenimiento.",
         tags="#FerreteríaOmbú #DíaDeLaIndustria", visual="Foto de la playa de carga de Envases del Sur con pallets de Ombú.",
         ocasion="Día de la Industria", que="Post institucional con clientes industriales."),
    dict(fecha=(2025, 12, 22), f="P", p="Fechas", tema="Horarios de fiestas y receso 2025",
         copy="24 y 31 de diciembre: mostrador hasta las 12. Del 29/12 al 2/1, receso del depósito con guardia de mostrador "
              "de 8 a 13. El último reparto del año sale el viernes 26. ¡Felices fiestas!",
         tags="#FerreteríaOmbú #FelicesFiestas", visual="Placa con horarios sobre foto del local con guirnalda.",
         ocasion="Fiestas y receso", que="Horarios y saludo."),
    dict(fecha=(2026, 1, 5), f="P", p="Fechas", tema="Volvimos: horario de verano del mostrador 2026",
         copy="Arrancamos 2026. Hasta el 13 de febrero el mostrador abre de lunes a viernes de 7 a 15 y los sábados queda "
              "cerrado. El reparto por zonas sale normal desde hoy.",
         tags="#FerreteríaOmbú #HorarioDeVerano", visual="Foto del equipo del mostrador saludando a primera hora.",
         ocasion="Vuelta del receso", que="Post con horario de verano."),
    dict(fecha=(2026, 5, 1), f="P", p="Fechas", tema="Día del Trabajador 2026: el oficio se aprende trabajando",
         copy="Hoy no abrimos. A los que aprendieron el oficio mirando a otro y hoy lo enseñan en su cuadrilla: feliz día. "
              "Mañana sábado el mostrador abre de 8 a 12:30.",
         tags="#FerreteríaOmbú #DíaDelTrabajador", visual="Foto de un oficial enseñando a un ayudante a usar el nivel.",
         ocasion="Día del Trabajador", que="Saludo."),
    dict(fecha=(2026, 6, 5), f="P", p="Fechas", tema="Mañana es el Día de la Ingeniería",
         copy="Mañana, 6 de junio, es el Día de la Ingeniería. Lo adelantamos hoy para saludar a los ingenieros e ingenieras "
              "que trabajan en las obras de la zona sur con materiales de Ombú.",
         tags="#FerreteríaOmbú #DíaDeLaIngeniería", visual="Foto de una ingeniera en obra revisando una losa (de espaldas).",
         ocasion="Día de la Ingeniería (6/6)", que="Saludo anticipado (el 6 es sábado)."),
    dict(fecha=(2026, 6, 19), f="C", p="Fechas", tema="Día del Padre 2026: herramientas para regalar",
         copy="Este domingo es el Día del Padre. Ideas para regalar según el papá: el que hace todo en casa, el que tiene "
              "taller, el que arranca con el oficio. Pasá y elegí.",
         tags="#FerreteríaOmbú #DíaDelPadre", visual="Carrusel 5 placas con un perfil de papá y 3 productos por placa.",
         ocasion="Día del Padre (21/6)", que="Carrusel de regalos."),
    dict(fecha=(2026, 7, 1), f="P", p="Fechas", tema="Día del Arquitecto 2026",
         copy="Feliz día a quienes diseñan las obras que abastecemos. Si necesitás fichas técnicas o muestras para "
              "especificar, pedíselas al mostrador técnico.",
         tags="#FerreteríaOmbú #DíaDelArquitecto", visual="Foto de muestrario de grifería Andes sobre un plano.",
         ocasion="Día del Arquitecto", que="Saludo con oferta de fichas técnicas."),
]

CAMPAIGN = {}

COMMENTS = [
    "Héctor: ok. Sacá el precio, que cambia antes de que salga.",
    "Héctor: dale. Que la foto sea del depósito nuestro, no de internet.",
    "Héctor: aprobado. En LinkedIn etiquetá al cliente si tiene página.",
    "Héctor: ok, pero no digas «el mejor», que después nos reclaman.",
    "Héctor: bien. Poné el teléfono del mostrador al final.",
    "Héctor: ok. Esperá la confirmación de Marta antes de programarlo.",
    "Héctor: me gusta. Esto también va para los vendedores, mandámelo en PDF.",
    "Héctor: aprobado. Si aparece el horario, el sábado es hasta 12:30.",
    "Héctor: ok. Que no salga el lunes temprano, que es cuando más se llama al mostrador.",
    "Héctor: sí, pero cambiá «barato» por «precio de cuenta».",
    "Héctor: perfecto. Este repetilo en el newsletter.",
    "Héctor: ok. Avisale a Gustavo que lo van a nombrar.",
    "Héctor: dale. Si aparece un cliente, que el vendedor confirme que está de acuerdo.",
    "Héctor: aprobado. Sacá la marca de la camioneta del vecino que se ve atrás.",
    "Héctor: ok, sin el precio de lista.",
    "Héctor: bien. Que el texto de LinkedIn sea más corto, la gente no abre el «ver más».",
    "Héctor: aprobado, buenísima la foto.",
    "Héctor: ok, pero esto que lo revise Marta por los códigos.",
    "Marta: si nombran producto, confirmo stock antes de que salga.",
    "Marta: ojo con los códigos, este mes cambiaron varios.",
    "Marta: el proveedor mandó fotos nuevas, las paso por mail.",
    "Marta: ok, pero si es producto nuevo esperen a que llegue la partida.",
    "Marta: revisen las medidas contra la lista; si hay dudas me escriben.",
    "Marta: si va logo de marca, pido autorización al proveedor.",
    "Marta: stock justo, mejor no hacerlo tan llamativo.",
    "Marta: el precio de cuenta lo da cada vendedor, no lo pongan.",
    "Gustavo: el dato técnico está bien. Agregaría que siempre con matriculado.",
    "Gustavo: ok. Si hay foto de instalación, que se vea prolija; si no, la cambiamos.",
    "Raúl: recuerden que el corte del reparto es a las 11.",
    "Raúl: ok. Si la foto es del depósito, avísenme el día antes para ordenar el pasillo.",
]

REPORT = {}


EXTRA_FECHAS = [
    (dt.date(2025, 6, 26), "Capacitación de termofusión Litoral (salón del depósito, 18 h)", "Post de cierre y fotos para el newsletter de julio."),
    (dt.date(2025, 7, 12), "Inventario de mitad de año", "Mostrador cerrado. Aviso en el newsletter N° 39."),
    (dt.date(2025, 9, 25), "Charla de soldadura con Electrodos Puelche (18 h)", "Fotos para el post de octubre."),
    (dt.date(2026, 5, 21), "Capacitación anual de materiales de gas (18 h)", "Fotos para el post y el newsletter de junio."),
    (dt.date(2026, 7, 11), "Inventario de mitad de año", "Mostrador cerrado. Aviso en el newsletter N° 51."),
]


def _fechas():
    """'Fechas clave' tab: dated pieces, the newsletter send day and holidays (the store and the deliveries close)."""
    from .cli_banks import HOLIDAYS, dated, bd
    out = {}
    y, m = 2025, 1
    while (y, m) <= (2026, 7):
        rows = {}
        for d, it in dated("R4", y, m):
            rows[d] = (d, it.get("ocasion") or it["tema"], it.get("que") or it["tema"])
        d = dt.date(y, m, 1)
        while d.weekday() != 1:
            d += dt.timedelta(days=1)
        d += dt.timedelta(days=7)
        while not bd(d):
            d += dt.timedelta(days=1)
        n = next(x for x in NL if x[0] == f"{y}-{m:02d}")[2]
        rows.setdefault(d, (d, f"Envío del newsletter «Ombú al día» N° {n}", "Sale a las 9 a la base de cuentas corrientes."))
        for d, a, b in EXTRA_FECHAS:
            if (d.year, d.month) == (y, m):
                rows.setdefault(d, (d, a, b))
        for h, name in HOLIDAYS.items():
            if (h.year, h.month) == (y, m) and h not in rows:
                nopub = (h.month, h.day) in ((3, 24), (4, 2))
                rows[h] = (h, name, "No se publica." if nopub else
                           "Feriado: mostrador y reparto cerrados. Sin precios ni ofertas; consultas al día hábil siguiente.")
        out[(y, m)] = [rows[k] for k in sorted(rows)]
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


FECHAS = _fechas()
