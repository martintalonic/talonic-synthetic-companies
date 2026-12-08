"""Content bank - Bodega Cuesta Alta (R2). CT-R2-2025 (Apr 2025-Mar 2026): 16 pieces + 4 reels a month, monthly report.
Addendum 1 (15/01/2026): one extra reel a month in February and March 2026, dedicated to Vendimia, same fee. Renewal
CT-R2-2026 from Apr 2026: 16 pieces + 5 reels. The Vendimia 2026 campaign (P-26-02: 4 reels «Manos de cosecha» and 10
campaign pieces on social, on air from 23/02 to 31/03, ad spend M-04 in March) is billed apart. See cli_banks for the API.

The bodega: Perdriel, Luján de Cuyo, since 2004, vineyard at about 1.000 m with the Cordón del Plata in front. Lines:
Altura (young: Malbec, Cabernet Franc, Chardonnay), Cuesta Alta Reserva (Malbec, Cabernet Sauvignon and the Reserva Blend,
12 months in oak) and the Rosado de Malbec; from March 2026, Primer Corte (early-harvest malbec, 2.400 numbered bottles).
Visits, tastings and harvest lunches (Elena Godoy, Enoturismo); winemaker Sofía Arrieta; vineyard manager Ramón Quiroga.
"""
import datetime as dt

CFG = {
    "grilla_name": "CA_grilla_{mm}-{y}",
    "reporte_name": "Reporte {Mes} {y} - Bodega Cuesta Alta",
    "redes_txt": "Instagram, Facebook, TikTok",
    "short": "Cuesta Alta",
    "nets": {"Reel": "IG + TT", "Carrusel": "IG + FB", "Post": "IG + FB", "Historias": "IG Stories"},
    "soc": {"IG": (18900, 1.4), "FB": (24300, 0.2), "TT": (3100, 4.5)},
    "boost": {"2025-04": 0.6, "2025-12": 0.5, "2026-02": 1.0, "2026-03": 2.5, "2026-04": 0.8},
    "stories": 3, "carruseles": 4,
    "hours": {"Post": ["13:00", "20:30"], "Carrusel": ["13:00"], "Reel": ["21:00"], "Historias": ["11:00"]},
    "cm": "bs12", "contact": "Ramiro",
    "report": "monthly",
    "dm": (60, 120), "comments": (180, 340), "resp_h": (2.0, 4.2),
    "extra_txt": "Incluye 1 reel extra de Vendimia (adenda 1 del 15/01, sin cambio de abono)",
    "comment_rate": 0.14,
}

PILARES = {"Vinos": 4, "Viñedo": 3, "Maridaje": 3, "Enoturismo": 2, "Comunidad": 2, "Fechas": 1}

ITEMS = []
H = "#CuestaAlta #Perdriel #LujánDeCuyo"


def _i(f, p, tema, copy, tags="", visual="", **kw):
    ITEMS.append(dict(f=f, p=p, tema=tema, copy=copy, tags=tags, visual=visual, **kw))


Y25, Y26 = {"hasta": "2025-12"}, {"desde": "2026-01"}

# ------------------------------------------------------------------ reels
_i("R", "Vinos", "Cómo servir un malbec: la temperatura justa",
   "Ni de la heladera ni a temperatura de cocina en enero: el malbec va entre 16 y 18 °C. Si está tibio, 15 minutos en la "
   "heladera y listo. 🍷", f"{H} #Malbec #TipsDeVino", "Reel 25 s, termómetro de vino en la copa, mano de Sofía. Cierre con Altura Malbec.")
_i("R", "Vinos", "Descorchar sin romper el corcho",
   "Tres pasos y ningún pedacito de corcho en la copa: cortá la cápsula bajo el gollete, entrá con el tirabuzón al centro y sacá en "
   "dos tiempos. Practicá con un Altura. 😉", f"{H} #TipsDeVino", "Reel cenital 20 s, sacacorchos de dos tiempos, botella Altura Malbec.")
_i("R", "Vinos", "Altura Cabernet Franc en 30 segundos",
   "Pimiento asado, pimienta negra y fruta roja. Así huele el Altura Cabernet Franc, el que más preguntan en la degustación. ¿Lo "
   "probaste?", f"{H} #CabernetFranc #VinosDeMendoza", "Reel 30 s, Sofía describe nariz y boca. Primeros planos de copa a contraluz.")
_i("R", "Vinos", "Del tanque a la barrica: el camino del Reserva",
   "El Cuesta Alta Reserva pasa 12 meses en barricas de roble francés antes de llegar a tu mesa. Te mostramos el recorrido en 40 "
   "segundos.", f"{H} #CuestaAltaReserva #Malbec", "Reel 40 s, travelling por la sala de barricas, trasiego, cierre en botella.")
_i("R", "Vinos", "¿Por qué el rosado es rosado?",
   "Es malbec, pero la piel está pocas horas en contacto con el jugo. De ahí sale el color y esa frescura de frutilla y pomelo. "
   "Rosado de Malbec Cuesta Alta, para cualquier mediodía.", f"{H} #Rosado #RosadoDeMalbec", "Reel 30 s, prensa y mosto rosado en jarra de vidrio.")
_i("R", "Vinos", "Cata a ciegas en el equipo: Altura vs. Reserva",
   "Dos copas, un mismo malbec, dos líneas. ¿Adivinan cuál es el Reserva? El equipo de la bodega se animó. 👀", f"{H} #Malbec #CataACiegas",
   "Reel 45 s, 4 personas del equipo con antifaz. Autorizaciones de imagen en la carpeta.")
_i("R", "Vinos", "Decantar o no decantar",
   "¿Hace falta decantar? Al Reserva le sienta bien media hora. Al Altura, no hace falta. Te explicamos por qué.",
   f"{H} #TipsDeVino #Decantador", "Reel 30 s, decantador, luz de ventana, voz en off de Sofía.")
_i("R", "Vinos", "Lo que dice la etiqueta trasera",
   "Añada, altura del viñedo, crianza y graduación: la contraetiqueta te cuenta mucho si sabés leerla. Te la traducimos.",
   f"{H} #VinosDeMendoza", "Reel 35 s, zoom a contraetiqueta del Reserva Cabernet Sauvignon con textos sobreimpresos.")
_i("R", "Vinos", "Un día en la línea de embotellado",
   "Llenado, corcho, cápsula y etiqueta: así salen 1.800 botellas por hora los días de embotellado. 🎧 Con sonido.",
   f"{H} #DetrásDeEscena", "Reel 30 s con sonido ambiente de la línea. Sin música.")
_i("R", "Vinos", "Qué copa usar con cada vino",
   "Copa amplia para el Reserva, de boca más cerrada para el Chardonnay y la que tengas para el rosado. No te compliques. 😄",
   f"{H} #TipsDeVino", "Reel 25 s, tres copas sobre mesa de madera, mano sirviendo.")
_i("R", "Vinos", "El sonido de una barrica que se rellena",
   "Cerrá los ojos y subí el volumen. Así suena el relleno de barricas en la bodega. 🎧", f"{H} #Barricas #ASMR",
   "Reel 20 s, plano fijo en la sala de barricas, sonido directo.")
_i("R", "Vinos", "Altura Chardonnay: de la uva a la copa",
   "Cosecha de noche para que llegue fresca, prensa suave y nada de madera. Así hacemos el Altura Chardonnay. 🍋",
   f"{H} #Chardonnay #VinoBlanco", "Reel 40 s, material de archivo de la cosecha nocturna + copa servida.")
_i("R", "Vinos", "Cómo guardar un vino abierto",
   "Tapalo, a la heladera y tomalo en tres días. Sí, también el tinto: sacalo media hora antes. Listo, no se pierde nada.",
   f"{H} #TipsDeVino", "Reel 20 s humor: botella a medio terminar, tapón, heladera.")
_i("R", "Vinos", "Primer Corte, botella por botella",
   "Cada una de las 2.400 botellas de Primer Corte lleva su número escrito en el collarín. Te mostramos cómo se numeran.",
   f"{H} #PrimerCorte #Malbec", "Reel 30 s, manos numerando collarines, mesa del galpón.", desde="2026-04", hasta="2026-07")
_i("R", "Vinos", "Altura Malbec, el vino de todos los días",
   "Fruta, frescura y un precio para abrir un martes. Altura Malbec es el que más vendemos y te contamos por qué.",
   f"{H} #Malbec #VinosDeMendoza", "Reel 30 s, Altura en distintas mesas: asado, pizza, picada.")
_i("R", "Vinos", "La diferencia entre crianza y añejamiento",
   "Crianza es lo que pasa en la barrica; añejamiento, lo que pasa en la botella. El Reserva tiene las dos. Sofía lo explica en 30 segundos.",
   f"{H} #EscuelaDeVino", "Reel 30 s, Sofía a cámara entre barricas y estiba de botellas.", **Y26)
_i("R", "Vinos", "Reserva Blend: tres uvas, un vino",
   "Malbec, Cabernet Franc y Petit Verdot. Así armamos el Reserva Blend: probamos 14 cortes hasta dar con este.",
   f"{H} #Blend #CuestaAltaReserva", "Reel 40 s, mesa de corte con probetas y copas numeradas.", **Y26)
_i("R", "Viñedo", "Amanecer en Perdriel",
   "6:40 de la mañana, el sol pega primero en el Cordón del Plata y después baja a las hileras. Así empieza el día en la bodega. 🌄",
   f"{H} #Mendoza #Viñedo", "Reel 20 s timelapse del amanecer desde el viñedo.")
_i("R", "Viñedo", "Brotación: las primeras hojas del año",
   "Después de un invierno de ramas secas, aparecen los primeros brotes. Empieza la temporada 🌱", f"{H} #Brotación #Viñedo",
   "Reel 20 s macro de yemas abriéndose.", months={9, 10})
_i("R", "Viñedo", "Las mallas antigranizo",
   "En Mendoza el granizo puede llevarse una cosecha en diez minutos. Por eso cubrimos las hileras de malbec con mallas.",
   f"{H} #Viñedo #Granizo", "Reel 30 s, dron sobre el viñedo cubierto, detalle de la malla.", months={11, 12, 1})
_i("R", "Viñedo", "Riego por goteo: cuánta agua toma una planta",
   "Cada planta recibe el agua justa por goteo, con el agua de deshielo del río Mendoza. Ramón te cuenta cómo lo controla.",
   f"{H} #Viñedo #Agua", "Reel 35 s, gotero, sensor de humedad, Ramón a cámara.")
_i("R", "Viñedo", "Envero: cuando la uva cambia de color",
   "Un día está verde y a la semana es violeta. El envero avisa que falta poco para la cosecha. 🍇", f"{H} #Envero #Malbec",
   "Reel 20 s, timelapse de racimo en envero.", months={1, 2})
_i("R", "Viñedo", "La floración del malbec",
   "Dura apenas unos días y casi nadie la ve: la flor de la vid. Si hay viento o frío en estas semanas, la cosecha se resiente.",
   f"{H} #Viñedo", "Reel 20 s macro de flores de vid.", months={11})
_i("R", "Viñedo", "Las hileras después de la cosecha",
   "Se fueron las gamelas y quedan las hojas que se ponen amarillas y rojas. El otoño en Perdriel es otro viñedo. 🍂",
   f"{H} #Otoño #Viñedo", "Reel 25 s, dron lento sobre las hileras en otoño.", months={4, 5})
_i("R", "Viñedo", "Una noche en vela por la helada",
   "Septiembre, 3 de la mañana y -2 °C. El equipo prende los quemadores para que la helada no queme los brotes. 🔥",
   f"{H} #Heladas #Viñedo", "Reel 35 s nocturno, quemadores encendidos entre las hileras.", months={9, 10})
_i("R", "Viñedo", "Suelos de Perdriel: piedra y arena",
   "Metimos la pala para que veas de dónde sale el Reserva: piedra, arena y muy poca materia orgánica. La planta sufre un poco y el vino lo agradece.",
   f"{H} #Terroir #Viñedo", "Reel 30 s, calicata en el viñedo, Sofía explica.")
_i("R", "Viñedo", "Desbrote: sacar para que crezca mejor",
   "En noviembre sacamos los brotes que sobran para que la planta concentre la energía en los racimos. A mano, planta por planta.",
   f"{H} #Viñedo", "Reel 25 s, manos del equipo en el desbrote.", months={10, 11})
_i("R", "Viñedo", "El viñedo nevado",
   "Amaneció blanco en Perdriel. Para las plantas, que están dormidas, es una buena noticia. ❄️", f"{H} #Invierno #Mendoza",
   "Reel 15 s, plano general con nieve sobre las hileras (archivo jul. 2025).", desde="2026-06", months={6, 7, 8})
_i("R", "Viñedo", "Abril: la última uva entra a la bodega",
   "Cabernet Sauvignon, la última variedad en cosecharse. Cuando entra, la cosecha 2026 está cerrada.", f"{H} #Cosecha2026",
   "Reel 25 s, gamelas de cabernet en la tolva.", months={4}, **Y26)
_i("R", "Enoturismo", "Así es la visita guiada de las 11",
   "Viñedo, sala de tanques, sala de barricas y degustación de tres vinos. Una hora y media con Elena y su equipo. Reservá en la web.",
   f"{H} #Enoturismo #VisitasABodegas", "Reel 40 s POV del recorrido completo.")
_i("R", "Enoturismo", "La degustación de 4 pasos",
   "Altura Chardonnay, Rosado de Malbec, Altura Malbec y Reserva. Cuatro copas para conocer la bodega. 🍷",
   f"{H} #Degustación #Enoturismo", "Reel 30 s, las cuatro copas en la barra de la cava.")
_i("R", "Enoturismo", "Almuerzo en la bodega: de la cocina a la mesa",
   "Empanadas al horno de barro, ojo de bife y postre con dulce de membrillo. Así es el almuerzo de la bodega.",
   f"{H} #Enoturismo #Gastronomía", "Reel 35 s en la cocina y el salón. Platos del menú vigente.")
_i("R", "Enoturismo", "Cómo llegar desde Mendoza capital",
   "25 minutos por la ruta 15 hasta Perdriel, a la derecha en el cartel de la bodega. Te dejamos el camino en el reel.",
   f"{H} #Mendoza #Enoturismo", "Reel 25 s POV desde el auto, mapa simple sobreimpreso.")
_i("R", "Enoturismo", "Picnic entre hileras",
   "Manta, canasta, un Rosado de Malbec bien frío y las hileras de chardonnay de fondo. Los picnics vuelven en primavera. 🧺",
   f"{H} #Picnic #Enoturismo", "Reel 30 s, pareja adulta en picnic, luz de tarde.", months={10, 11, 12})
_i("R", "Enoturismo", "Atardecer en la terraza",
   "Una copa de Altura Malbec y el sol que se esconde detrás de la cordillera. Los sábados, terraza abierta hasta las 19.",
   f"{H} #Atardecer #Mendoza", "Reel 20 s timelapse en la terraza.", months={10, 11, 12, 1, 2})
_i("R", "Enoturismo", "La bodega en invierno: estufa y tinto",
   "Afuera hace 4 °C, adentro hay estufa a leña y una copa de Reserva. Las visitas de invierno tienen otro encanto. 🔥",
   f"{H} #Invierno #Enoturismo", "Reel 25 s, salón de degustación con estufa encendida.", months={6, 7, 8})
_i("R", "Enoturismo", "Un día con Elena, de Enoturismo",
   "Elena Godoy recibe a 60 personas en un sábado de marzo. La seguimos un día entero para ver cómo lo hace.",
   f"{H} #Enoturismo #EquipoCuestaAlta", "Reel 45 s, seguimiento a Elena de 9 a 18 h.", **Y25)
_i("R", "Enoturismo", "La cava por dentro",
   "Bajamos a la cava donde guardamos las añadas viejas del Reserva. Hay botellas de 2008.", f"{H} #Cava",
   "Reel 30 s, linterna y estantes de botellas con polvo.")
_i("R", "Maridaje", "Empanadas mendocinas y Altura Malbec",
   "Carne cortada a cuchillo, aceituna y huevo, al horno de barro. Con Altura Malbec, la combinación de la casa. 🥟",
   f"{H} #Maridaje #Empanadas", "Reel 30 s, receta de la cocinera de la bodega, cierre con la copa.")
_i("R", "Maridaje", "Asado y Reserva: el corte justo",
   "Vacío a la parrilla, punto jugoso y Cuesta Alta Reserva Malbec. No hace falta más.", f"{H} #Asado #Maridaje",
   "Reel 30 s, parrilla de la bodega, corte del vacío en tabla.")
_i("R", "Maridaje", "Rosado de Malbec con sushi",
   "¿Rosado con sushi? Sí. La acidez y la fruta del Rosado de Malbec van perfecto con el salmón. Probalo y contanos.",
   f"{H} #Rosado #Maridaje", "Reel 20 s, bandeja de sushi + copa de rosado.")
_i("R", "Maridaje", "Chardonnay y trucha a la manteca",
   "Trucha de Potrerillos a la manteca con almendras y una copa de Altura Chardonnay. Receta en 30 segundos.",
   f"{H} #Chardonnay #Maridaje", "Reel 30 s, receta cenital.")
_i("R", "Maridaje", "Tabla de quesos para el Cabernet Franc",
   "Queso de cabra, un sardo estacionado y membrillo. Con Altura Cabernet Franc, picada resuelta. 🧀",
   f"{H} #CabernetFranc #Maridaje", "Reel 25 s, armado de la tabla.")
_i("R", "Maridaje", "Locro y Reserva para el 25",
   "El locro pide un tinto con cuerpo. El Reserva Blend está a la altura. 🇦🇷", f"{H} #Locro #25DeMayo",
   "Reel 30 s, olla de locro, cucharón, copa de Reserva Blend.", months={5})
_i("R", "Maridaje", "Pizza casera y Altura Malbec",
   "Domingo de pizza a la piedra: muzzarella, tomate y orégano. Y un Altura Malbec abierto en la mesa. 🍕",
   f"{H} #Pizza #Maridaje", "Reel 25 s, pizza saliendo del horno.")
_i("R", "Maridaje", "Chocolate amargo y Reserva Cabernet Sauvignon",
   "Un cuadradito de chocolate 70% y un trago de Reserva Cabernet Sauvignon. Probalo en ese orden.",
   f"{H} #Maridaje #Chocolate", "Reel 20 s, macro de chocolate y copa.")
_i("R", "Maridaje", "Humita en chala y Chardonnay",
   "Humita en chala con un Altura Chardonnay bien frío: el maridaje del otoño mendocino. 🌽", f"{H} #Maridaje",
   "Reel 30 s, chalas sobre la mesa de la cocina.", months={3, 4, 5}, **Y26)
_i("R", "Maridaje", "Pastas del domingo con Reserva Malbec",
   "Tallarines caseros con salsa de tomate y albahaca, y una copa de Reserva Malbec. Así se ve un domingo en Mendoza.",
   f"{H} #Pastas #Maridaje", "Reel 30 s, amasado y servido, luz cálida.", **Y26)
_i("R", "Comunidad", "Responden ustedes: ¿el vino mejora con los años?",
   "Nos preguntaron si todos los vinos mejoran guardados. Sofía responde: no todos. El Altura se disfruta joven; el Reserva aguanta 6 a 8 años.",
   f"{H} #PreguntasYRespuestas", "Reel 35 s, Sofía responde una pregunta de la caja de preguntas.")
_i("R", "Comunidad", "Don Ramón y sus 30 vendimias",
   "Ramón Quiroga cosechó su primera uva a los 15. Lleva 30 vendimias y conoce cada hilera de la finca.",
   f"{H} #EquipoCuestaAlta", "Reel 45 s, entrevista a Ramón en el viñedo.")
_i("R", "Comunidad", "El equipo elige su vino favorito",
   "Le preguntamos al equipo cuál es su vino de la bodega. Spoiler: el Rosado ganó por un voto. 😅",
   f"{H} #EquipoCuestaAlta", "Reel 40 s, preguntas rápidas a 8 personas del equipo.")
_i("R", "Comunidad", "Detrás de cámara de la sesión de fotos",
   "Así se arma una foto de botella: luz, reflejos y mucha paciencia. Detrás de cámara de la sesión de producto.",
   f"{H} #DetrásDeEscena", "Reel 30 s del rodaje de producto (Brote Sur en la bodega).")
_i("R", "Comunidad", "Sus fotos en la bodega",
   "Juntamos las fotos que subieron de sus visitas este mes. ¡Gracias por etiquetarnos! 📸", f"{H} #TuVisita",
   "Reel 20 s con fotos de usuarios (permisos pedidos por DM).")
_i("R", "Comunidad", "Sofía responde: ¿qué son los sulfitos?",
   "¿Qué son los sulfitos y por qué figuran en la etiqueta? Sofía lo explica sin vueltas.", f"{H} #PreguntasYRespuestas",
   "Reel 30 s, Sofía a cámara en el laboratorio.", **Y26)
_i("R", "Vinos", "Sacarle la etiqueta a una botella (para guardarla)",
   "¿Querés guardar la etiqueta de un vino especial? Agua tibia, paciencia y un cuchillo sin filo. Así se hace.",
   f"{H} #TipsDeVino", "Reel 30 s, paso a paso con una botella de Reserva.", **Y26)
_i("R", "Viñedo", "Cómo se mide el azúcar de la uva",
   "Una gota en el refractómetro y Sofía sabe si el malbec está listo. Así decidimos el día de cosecha.",
   f"{H} #Cosecha #Malbec", "Reel 25 s, refractómetro al sol.", months={2, 3, 4})
_i("R", "Vinos", "Cómo enfriar un vino en diez minutos",
   "Balde, hielo, agua y un puñado de sal. En diez minutos tu Rosado de Malbec está listo. 🧊", f"{H} #TipsDeVino #Rosado",
   "Reel 20 s, cronómetro en pantalla.", months={11, 12, 1, 2, 3})

# R2 extra reel of Addendum 1 (February and March 2026, dedicated to Vendimia, inside the retainer)
_i("R", "Viñedo", "Vendimia en casa: el equipo cuenta su cosecha",
   "Antes de que arranque la cosecha, el equipo cuenta qué significa la Vendimia para cada uno. Primer capítulo de la serie de la casa.",
   f"{H} #Vendimia2026", "Reel 40 s, testimonios del equipo en el viñedo. Reel adicional (adenda 1).", extra=True, desde="2026-02",
   hasta="2026-02", nota="Reel adicional Vendimia - adenda 1 del 15/01")
_i("R", "Vinos", "Primer Corte: de la hilera a la botella numerada",
   "Cosecha temprana, fermentación corta y directo a botella. Así nace Primer Corte, el malbec que solo existe en marzo.",
   f"{H} #PrimerCorte #Vendimia2026", "Reel 45 s, proceso completo de Primer Corte. Reel adicional (adenda 1).", extra=True,
   desde="2026-03", hasta="2026-03", nota="Reel adicional Vendimia - adenda 1 del 15/01")
_i("R", "Enoturismo", "Los viernes de cosecha por dentro",
   "Mesa larga, el equipo de la bodega y la primera copa de Primer Corte. Así son los viernes de cosecha.",
   f"{H} #ViernesDeCosecha #Vendimia2026", "Reel 35 s del almuerzo del viernes. Reel adicional (adenda 1).", extra=True,
   desde="2026-03", hasta="2026-03", nota="Reel adicional Vendimia - adenda 1 del 15/01")

# ------------------------------------------------------------------ carruseles
_i("C", "Vinos", "Las tres líneas de la bodega, explicadas",
   "Altura, Reserva y Rosado de Malbec: qué tiene cada uno y para qué ocasión. Guardalo para la próxima compra. 👉",
   f"{H} #VinosDeMendoza", "Carrusel 5 placas: portada + una por línea + cierre con dónde comprar. Fotos de producto 2025.")
_i("C", "Vinos", "Guía para leer una ficha técnica",
   "Altura del viñedo, rendimiento, crianza, acidez. Te explicamos los datos de la ficha técnica del Reserva, uno por uno.",
   f"{H} #EscuelaDeVino", "Carrusel 6 placas con la ficha del Reserva Malbec anotada.")
_i("C", "Vinos", "5 mitos sobre el vino tinto",
   "¿El tinto va siempre a temperatura ambiente? ¿Más caro es mejor? Desarmamos 5 mitos con Sofía, nuestra enóloga.",
   f"{H} #MitosDelVino", "Carrusel 6 placas, mito/verdad, tipografía de marca.")
_i("C", "Vinos", "Cómo se hace un rosado, paso a paso",
   "Cosecha, maceración corta, prensado y fermentación en frío. El Rosado de Malbec, en 5 pasos.",
   f"{H} #Rosado", "Carrusel 6 placas con ilustraciones simples del proceso.")
_i("C", "Vinos", "Malbec, Cabernet Franc y Cabernet Sauvignon: diferencias",
   "Tres tintos, tres personalidades. Color, aroma y comida ideal para cada uno.", f"{H} #Malbec #CabernetFranc",
   "Carrusel 4 placas comparativas.")
_i("C", "Vinos", "Qué significa «12 meses en roble»",
   "Barrica nueva, de segundo y tercer uso, francés o americano. Qué le aporta la madera al Reserva y qué no.",
   f"{H} #CuestaAltaReserva #Barricas", "Carrusel 5 placas con fotos de la sala de barricas.")
_i("C", "Vinos", "Vocabulario de cata para no perderse",
   "Taninos, cuerpo, final, retrogusto. Un mini diccionario para tu próxima degustación. 📖",
   f"{H} #EscuelaDeVino", "Carrusel 7 placas, una palabra por placa con ilustración.")
_i("C", "Vinos", "Cuánto aguanta cada vino en tu casa",
   "Rosado: tomalo en el año. Altura: hasta 3 años. Reserva: 6 a 8 años bien guardado. Y cómo guardarlo.",
   f"{H} #TipsDeVino", "Carrusel 4 placas + placa de cómo estibar.")
_i("C", "Vinos", "Las añadas del Reserva, una por una",
   "2019 cálida, 2020 concentrada, 2021 fresca, 2022 equilibrada. Sofía repasa las últimas añadas del Reserva.",
   f"{H} #CuestaAltaReserva", "Carrusel 6 placas, una botella por placa.", **Y25)
_i("C", "Vinos", "Altura Chardonnay: 4 cosas que no sabías",
   "Se cosecha de noche, no pasa por madera, viene de la parcela más alta de la finca y es el preferido de Elena. 🍋",
   f"{H} #Chardonnay", "Carrusel 5 placas con fotos del viñedo de chardonnay.")
_i("C", "Vinos", "Primer Corte: preguntas frecuentes",
   "¿Cuántas botellas hay? ¿Dónde se consigue? ¿Cuánto se guarda? Las respuestas sobre Primer Corte, en un solo lugar.",
   f"{H} #PrimerCorte", "Carrusel 6 placas preguntas y respuestas.", desde="2026-04", hasta="2026-08")
_i("C", "Vinos", "Cómo armar una cava en casa (sin gastar de más)",
   "No hace falta un sótano: un rincón oscuro, sin cambios de temperatura y las botellas acostadas. Te mostramos cómo.",
   f"{H} #TipsDeVino", "Carrusel 5 placas, ejemplos de rincones y estantes.", **Y26)
_i("C", "Vinos", "El Reserva Blend, uva por uva",
   "60% Malbec, 25% Cabernet Franc, 15% Petit Verdot. Qué aporta cada uva al Reserva Blend.",
   f"{H} #Blend", "Carrusel 4 placas, porcentajes en gráfico de torta simple.")
_i("C", "Viñedo", "El año en el viñedo, mes por mes",
   "Poda en julio, brotación en septiembre, floración en noviembre, envero en enero y cosecha de febrero a abril.",
   f"{H} #Viñedo", "Carrusel 6 placas con fotos de cada etapa.")
_i("C", "Viñedo", "Por qué la altura importa",
   "A 1.000 metros, los días son calurosos y las noches frescas. Eso le da al malbec color, fruta y acidez.",
   f"{H} #Terroir #Mendoza", "Carrusel 5 placas con esquema de amplitud térmica.")
_i("C", "Viñedo", "Las 6 parcelas de la finca",
   "La finca tiene 32 hectáreas divididas en 6 parcelas, cada una con su suelo y su vino. Te las presentamos.",
   f"{H} #Terroir", "Carrusel 7 placas, mapa de la finca + una placa por parcela.")
_i("C", "Viñedo", "Cosecha manual vs. mecánica",
   "En Cuesta Alta cosechamos todo a mano, en gamelas de 18 kilos. Te contamos por qué.", f"{H} #Cosecha",
   "Carrusel 4 placas, fotos de cosecha 2025.", **Y25)
_i("C", "Viñedo", "El agua en el viñedo mendocino",
   "Deshielo, canales de riego, turnos de agua y goteo. Cómo llega el agua desde la cordillera hasta cada planta.",
   f"{H} #Agua #Viñedo", "Carrusel 6 placas con fotos del canal y el goteo.")
_i("C", "Viñedo", "Plagas y cuidados sin químicos de más",
   "Cobertura vegetal entre hileras, trampas de feromonas y monitoreo semanal. Así cuidamos el viñedo.",
   f"{H} #ViñedoSustentable", "Carrusel 5 placas.", **Y26)
_i("C", "Viñedo", "Las herramientas del viñedo",
   "Tijera de cosecha, gamela, tijera de poda, refractómetro. Las herramientas que más usamos en la finca.",
   f"{H} #Viñedo", "Carrusel 5 placas, foto still de cada herramienta.")
_i("C", "Viñedo", "Qué pasa en el viñedo en invierno",
   "Parece que no pasa nada, pero es cuando se poda, se arreglan espalderas y se preparan los suelos.",
   f"{H} #Invierno #Viñedo", "Carrusel 5 placas.", months={6, 7, 8})
_i("C", "Viñedo", "La espaldera: cómo se conduce una vid",
   "Alambres, postes y brazos. Te explicamos cómo se conduce una planta de malbec en espaldera.",
   f"{H} #Viñedo", "Carrusel 4 placas con esquema ilustrado.", **Y26)
_i("C", "Enoturismo", "Todo lo que podés hacer en la bodega",
   "Visita guiada, degustación de 4 pasos, almuerzo, picnic en primavera y taller de corte. Elegí tu plan. 👉",
   f"{H} #Enoturismo", "Carrusel 6 placas, una experiencia por placa con horario.")
_i("C", "Enoturismo", "Cómo reservar tu visita en 3 pasos",
   "Entrá a la web, elegí día y experiencia, y confirmá por mail. Los sábados se llenan: reservá con tiempo.",
   f"{H} #Enoturismo #Reservas", "Carrusel 4 placas con capturas de la landing de reservas.")
_i("C", "Enoturismo", "Preguntas frecuentes de la visita",
   "¿Se puede ir con chicos? ¿Hay opción sin alcohol? ¿Se puede ir con mascotas? Respondemos las más frecuentes.",
   f"{H} #Enoturismo", "Carrusel 6 placas preguntas y respuestas.")
_i("C", "Enoturismo", "Un día en Luján de Cuyo: bodega, almuerzo y atardecer",
   "Mañana en la bodega, almuerzo con vista a la cordillera y atardecer en Chacras de Coria. Un plan completo.",
   f"{H} #Mendoza #Escapada", "Carrusel 5 placas con mapa y horarios.")
_i("C", "Enoturismo", "El menú del almuerzo de primavera",
   "Burrata con tomates, trucha a la parrilla y helado de dulce de leche. Con Altura Chardonnay y Rosado.",
   f"{H} #Enoturismo #Gastronomía", "Carrusel 4 placas.", months={9, 10, 11})
_i("C", "Enoturismo", "Las reglas de la casa para tu visita",
   "Calzado cómodo, protector solar en verano, conductor designado y ganas de preguntar. Te esperamos. 😉",
   f"{H} #Enoturismo", "Carrusel 5 placas ilustradas.", **Y26)
_i("C", "Maridaje", "Qué vino llevar a cada comida",
   "Asado: Reserva Malbec. Pastas con salsa: Altura Malbec. Pescado: Chardonnay. Sushi: Rosado. Guardala. 👉",
   f"{H} #Maridaje", "Carrusel 5 placas, una comida por placa.")
_i("C", "Maridaje", "Picada perfecta para 4",
   "Quesos, fiambres, aceitunas y pan casero. Cantidades para 4 personas y el vino que va. 🧀",
   f"{H} #Picada #Maridaje", "Carrusel 5 placas cenitales.")
_i("C", "Maridaje", "Maridajes de verano",
   "Ensalada de sandía y queso, ceviche, pollo al limón. Tres platos frescos con Rosado y Chardonnay.",
   f"{H} #Verano #Maridaje", "Carrusel 4 placas.", months={12, 1, 2})
_i("C", "Maridaje", "Maridajes de invierno",
   "Guiso de lentejas, osobuco, pastel de papa. Platos de olla y los tintos que piden.", f"{H} #Invierno #Maridaje",
   "Carrusel 4 placas.", months={6, 7, 8})
_i("C", "Maridaje", "Vinos para la mesa de Navidad",
   "Entrada fría, vitel toné, carnes y postre. Qué vino servir en cada momento de la cena. 🎄",
   f"{H} #Navidad #Maridaje", "Carrusel 5 placas.", months={12})
_i("C", "Maridaje", "Recetas con vino: 3 salsas",
   "Salsa al malbec para carnes, risotto al chardonnay y peras al vino. Tres recetas para cocinar con lo que sobró.",
   f"{H} #RecetasConVino", "Carrusel 4 placas.")
_i("C", "Maridaje", "Quesos argentinos y sus vinos",
   "Sardo, reggianito, cremoso y de cabra. Qué vino va con cada queso, según Sofía.", f"{H} #Quesos #Maridaje",
   "Carrusel 5 placas.", **Y26)
_i("C", "Maridaje", "Comida al paso: empanadas, pizza y sándwich de milanesa",
   "No todo es alta cocina: qué vino abrir con la comida de todos los días. 🥪", f"{H} #Maridaje",
   "Carrusel 4 placas, estilo divertido.", **Y26)
_i("C", "Comunidad", "Las preguntas que más nos hicieron este año",
   "Juntamos las preguntas que más se repitieron en mensajes y comentarios. Acá están las respuestas.",
   f"{H} #PreguntasYRespuestas", "Carrusel 6 placas.", months={12})
_i("C", "Comunidad", "Conocé al equipo de la bodega",
   "Sofía (enología), Ramón (viñedo), Elena (enoturismo) y Mirta (cocina). Las caras detrás de cada copa.",
   f"{H} #EquipoCuestaAlta", "Carrusel 5 placas con retratos de la sesión 2025.")
_i("C", "Comunidad", "Sus mejores fotos del verano en la bodega",
   "Una selección de las fotos que nos etiquetaron. Gracias por venir y compartir. 📸", f"{H} #TuVisita",
   "Carrusel 8 placas con fotos de usuarios (permisos por DM).", months={2, 3, 4})
_i("C", "Comunidad", "Dónde encontrar nuestros vinos",
   "Tienda online, la bodega y 30 vinotecas de Mendoza y CABA. Te dejamos el listado completo. 🗺️",
   f"{H} #DóndeComprar", "Carrusel 5 placas con listado por zona.")
_i("C", "Vinos", "Cómo elegir un vino para regalar",
   "Para alguien que recién empieza, para el que sabe y para quedar bien con el jefe. Tres opciones y por qué. 🎁",
   f"{H} #RegalosConVino", "Carrusel 4 placas.")
_i("C", "Vinos", "Temperaturas de servicio, vino por vino",
   "Chardonnay a 9 °C, Rosado a 8 °C, Altura Malbec a 16 °C y Reserva a 18 °C. La tabla para la heladera. 🌡️",
   f"{H} #TipsDeVino", "Carrusel 4 placas + placa final para guardar.")
_i("C", "Viñedo", "Las variedades que plantamos",
   "Malbec, Cabernet Franc, Cabernet Sauvignon, Petit Verdot y Chardonnay. Cuántas hectáreas tiene cada una.",
   f"{H} #Viñedo", "Carrusel 6 placas con hoja y racimo de cada variedad.")
_i("C", "Viñedo", "Granizo: qué hacemos cuando cae",
   "Mallas, seguro agrícola y una revisión hilera por hilera al día siguiente. Lo que pasa después de una tormenta.",
   f"{H} #Granizo #Viñedo", "Carrusel 5 placas.", months={12, 1, 2})
_i("C", "Enoturismo", "La bodega para grupos y empresas",
   "Visitas para grupos de 10 a 40 personas, almuerzo de trabajo y degustación guiada. Escribinos para cotizar.",
   f"{H} #EventosCorporativos", "Carrusel 4 placas.", desde="2025-08")
_i("C", "Maridaje", "Cinco tapeos para el Rosado",
   "Bruschettas de tomate, langostinos, tortilla, hummus y frutos rojos. Cinco ideas para la previa. 🌸",
   f"{H} #Rosado #Maridaje", "Carrusel 6 placas.", months={10, 11, 12, 1, 2, 3})
_i("C", "Vinos", "El camino de una botella hasta tu casa",
   "Viñedo, bodega, embotellado, depósito, vinoteca o tienda online, y tu mesa. El viaje del Altura Malbec.",
   f"{H} #DetrásDeEscena", "Carrusel 6 placas.", **Y25)
_i("C", "Enoturismo", "Cinco razones para visitar una bodega en otoño",
   "Hojas de colores, menos gente, días templados, vino nuevo en tanque y mejores precios. ¿Te convencimos? 🍂",
   f"{H} #Otoño #Enoturismo", "Carrusel 6 placas.", months={4, 5})
_i("C", "Vinos", "Tintos para el frío: cuál abrir",
   "Reserva Blend para el guiso, Cabernet Franc para la picada y Altura Malbec para un martes. 🍷",
   f"{H} #Invierno", "Carrusel 4 placas.", months={5, 6, 7})

# ------------------------------------------------------------------ posts
_i("P", "Vinos", "Altura Malbec: ficha rápida",
   "Fruta roja, violetas y un final suave. Altura Malbec es el que abrís sin pensarlo dos veces. 🍷",
   f"{H} #Malbec #AlturaMalbec", "Foto de producto sobre piedra del viñedo, luz de tarde.")
_i("P", "Vinos", "Altura Cabernet Franc, el que más nos preguntan",
   "Pimiento asado, especias y una frescura que sorprende. Por algo es el que más nos preguntan en la tienda.",
   f"{H} #CabernetFranc", "Botella en primer plano con hojas de vid de fondo.")
_i("P", "Vinos", "Altura Chardonnay bien frío",
   "Cítrico, fresco y sin madera. El blanco para estas tardes de calor, a 9 °C. 🍋",
   f"{H} #Chardonnay #Verano", "Copa con gotas de condensación, fondo de hileras verdes.", months={11, 12, 1, 2})
_i("P", "Vinos", "Reserva Malbec: 12 meses en roble francés",
   "Ciruela madura, chocolate y un tostado sutil. Doce meses en barrica francesa y un año más en botella antes de salir.",
   f"{H} #CuestaAltaReserva #Malbec", "Botella sobre barrica, luz cálida de la cava.")
_i("P", "Vinos", "Reserva Cabernet Sauvignon, para guardar",
   "Taninos firmes, cassis y pimienta. Hoy está bien; en cinco años va a estar mejor. ¿Tenés paciencia? 😉",
   f"{H} #CabernetSauvignon #CuestaAltaReserva", "Botella acostada en la cava, plano detalle de etiqueta.")
_i("P", "Vinos", "Reserva Blend, el preferido de Sofía",
   "Malbec, Cabernet Franc y Petit Verdot. «Es el vino que me llevaría a una isla desierta», dice Sofía, nuestra enóloga.",
   f"{H} #Blend #CuestaAltaReserva", "Retrato de Sofía con la botella en la sala de barricas.")
_i("P", "Vinos", "Rosado de Malbec: frío y en copa grande",
   "Frutilla, pomelo rosado y mucha frescura. Servilo bien frío y en copa grande, que se lo merece. 🌸",
   f"{H} #Rosado #RosadoDeMalbec", "Botella en balde con hielo, mesa al aire libre.", months={10, 11, 12, 1, 2, 3})
_i("P", "Vinos", "Reserva Malbec 2022: 92 puntos",
   "La Guía de Vinos del Oeste le dio 92 puntos al Reserva Malbec 2022. Gracias a todo el equipo que lo hizo posible. 🏅",
   f"{H} #CuestaAltaReserva", "Botella con sticker de puntaje, fondo neutro.", desde="2025-05", hasta="2025-09")
_i("P", "Vinos", "Altura Malbec 2025, la nueva añada",
   "Ya está en vinotecas el Altura Malbec 2025: una cosecha fresca, con más fruta y la acidez de Perdriel.",
   f"{H} #AlturaMalbec #Añada2025", "Botella nueva junto a racimo, etiqueta con añada visible.", desde="2025-09", hasta="2026-02")
_i("P", "Vinos", "Por qué elegimos corcho natural",
   "Todos nuestros Reserva llevan corcho natural: deja respirar al vino y es reciclable. ¿Sabías que se puede compostar?",
   f"{H} #Sustentabilidad", "Macro de corcho con el sello de la bodega.")
_i("P", "Vinos", "El vino del mes de Sofía: Altura Cabernet Franc",
   "Sofía elige el Cabernet Franc para este mes: «Con el primer frío pide algo especiado, y este tiene la frescura justa».",
   f"{H} #CabernetFranc", "Sofía sirviendo una copa, fondo de la sala de degustación.", months={4, 5, 6})
_i("P", "Vinos", "Altura o Reserva: ¿cuál elijo?",
   "Altura para el día a día y para compartir; Reserva para una comida especial o para guardar. ¿Vos cuál abrís hoy?",
   f"{H} #Malbec", "Las dos botellas enfrentadas, gráfica simple.")
_i("P", "Vinos", "Caja mixta de 6 en la tienda online",
   "Dos Altura Malbec, dos Cabernet Franc, un Chardonnay y un Rosado. La caja mixta para probar toda la línea. 📦",
   f"{H} #TiendaOnline", "Caja abierta desde arriba con las seis botellas.")
_i("P", "Vinos", "Envío gratis en cajas de 6",
   "Envío sin cargo a CABA, GBA y Gran Mendoza en cajas de 6 botellas de la tienda online. 📦",
   f"{H} #TiendaOnline", "Caja de 6 sobre la mesa de despacho.", **Y26)
_i("P", "Vinos", "¿Cuántas copas salen de una botella?",
   "Una botella de 750 ml da 5 copas de 150 ml. Para una cena de 6, calculá una botella cada dos personas.",
   f"{H} #TipsDeVino", "Botella y cinco copas servidas en fila.")
_i("P", "Vinos", "El vino y el calor del auto",
   "El baúl en verano llega a 50 °C. Si compraste vino, llevalo en el habitáculo y guardalo apenas llegás.",
   f"{H} #TipsDeVino #Verano", "Ilustración de termómetro y botella.", months={12, 1, 2})
_i("P", "Vinos", "Reserva Cabernet Sauvignon: notas de cata",
   "Color rubí profundo, cassis, pimienta negra y un final largo. Las notas de cata de Sofía, para que lo pruebes con ella.",
   f"{H} #CabernetSauvignon #NotasDeCata", "Copa al trasluz contra la ventana de la cava.", **Y25)
_i("P", "Vinos", "Altura Chardonnay, el blanco que sorprende",
   "«No sabía que hacían blanco». Lo escuchamos en cada visita. Altura Chardonnay: fruta blanca, ananá y mucha frescura.",
   f"{H} #Chardonnay", "Botella en la mesa de la terraza, cordillera de fondo.", **Y26)
_i("P", "Vinos", "Por qué la etiqueta dice «Perdriel»",
   "Perdriel es el lugar: un distrito de Luján de Cuyo a orillas del río Mendoza. Por eso lo ponemos en cada etiqueta.",
   f"{H} #Terroir #Perdriel", "Mapa ilustrado de Luján de Cuyo con la finca marcada.")
_i("P", "Vinos", "Detrás de la etiqueta del Reserva",
   "El dibujo de la etiqueta del Reserva es la silueta del Cordón del Plata visto desde la finca. Lo dibujó una artista de Chacras.",
   f"{H} #DiseñoDeEtiqueta", "Boceto original junto a la etiqueta impresa.", **Y25)
_i("P", "Vinos", "Los vinos que eligen las vinotecas",
   "Las vinotecas nos cuentan qué sale más: Altura Malbec en primer lugar, Reserva Blend para regalar. ¿Coinciden?",
   f"{H} #DóndeComprar", "Estante de vinoteca con la línea completa.", **Y26)

_i("P", "Viñedo", "El malbec más viejo de la finca",
   "Hilera 14, parcela 3: plantas de malbec de 1998, de antes de que existiera la bodega. De acá sale parte del Reserva.",
   f"{H} #ViñasViejas #Malbec", "Tronco retorcido de vid vieja en primer plano.")
_i("P", "Viñedo", "Mañana sobre el Cordón del Plata",
   "7.40 en Perdriel. El sol aparece detrás de las hileras y la cordillera se pone rosada. Así empieza el día en la finca. ☀️",
   f"{H} #CordónDelPlata #Mendoza", "Foto amanecer, horizonte nevado.")
_i("P", "Viñedo", "Poda terminada",
   "Terminamos la poda de las 32 hectáreas. Ahora las plantas descansan hasta la brotación. Gracias, cuadrilla. ✂️",
   f"{H} #Poda", "Hileras podadas en perspectiva, cielo celeste.", months={8})
_i("P", "Viñedo", "La vid llora",
   "Cuando la planta despierta, la savia gotea por los cortes de la poda. Le decimos «el lloro»: la señal de que arranca el ciclo.",
   f"{H} #Viñedo #Primavera", "Macro de gota de savia en un corte de poda.", months={9})
_i("P", "Viñedo", "Primeros racimos",
   "Todavía son verdes y del tamaño de una uña, pero ya se ve lo que va a ser la cosecha. 🍇",
   f"{H} #Viñedo", "Macro de racimo pequeño entre hojas.", months={11, 12})
_i("P", "Viñedo", "Otoño en el viñedo",
   "Mayo pinta el viñedo de amarillo y rojo. El Cabernet Sauvignon es el último en perder las hojas. 🍂",
   f"{H} #Otoño #Mendoza", "Vista aérea de hileras amarillas y rojas.", months={5})
_i("P", "Viñedo", "Las rosas al pie de cada hilera",
   "No son decoración: las rosas avisan antes que la vid si llega el oídio. Un truco viejo que seguimos usando. 🌹",
   f"{H} #Viñedo", "Rosal en flor al comienzo de una hilera.")
_i("P", "Viñedo", "Día de zonda en la finca",
   "Viento caliente, cielo marrón y la cordillera que desaparece. El zonda llegó a Perdriel: hoy se trabaja adentro.",
   f"{H} #Zonda #Mendoza", "Hileras con polvo en suspensión, cielo ocre.", months={6, 7, 8, 9})
_i("P", "Viñedo", "Compost de orujo",
   "Los hollejos y las semillas de la cosecha vuelven al viñedo como compost. Nada se tira en Cuesta Alta.",
   f"{H} #Sustentabilidad #Compost", "Pila de compost humeante con pala, mañana fría.", months={5, 6})
_i("P", "Viñedo", "Lluvia en Perdriel",
   "Llovió en Perdriel. Para el viñedo, un poco viene bien; mucho, no tanto. Ramón ya está recorriendo las hileras. 🌧️",
   f"{H} #Viñedo #Lluvia", "Hojas con gotas, cielo gris.", months={1, 2})
_i("P", "Viñedo", "Ramón y el turno de riego",
   "Cada finca tiene su turno de agua del canal. Ramón lo mira en el reloj y abre la compuerta a la hora exacta.",
   f"{H} #Agua #Viñedo", "Ramón abriendo la compuerta del canal.")
_i("P", "Viñedo", "Muestreo antes de cosechar",
   "Sofía y Ramón recorren las hileras y prueban uvas todos los días. Cuando el azúcar y la acidez están bien, se cosecha.",
   f"{H} #Vendimia #Cosecha", "Sofía probando una uva con Ramón al lado.", months={2})
_i("P", "Viñedo", "¿Cuántos racimos tiene una planta?",
   "En Cuesta Alta dejamos entre 10 y 14 racimos por planta de malbec. Con eso sale, más o menos, una botella y media.",
   f"{H} #Viñedo", "Planta completa con racimos maduros, plano medio.")
_i("P", "Viñedo", "El viñedo en blanco y negro",
   "Sin hojas, sin uvas, sin color. Solo la estructura. Así se ve el viñedo en invierno.", f"{H} #Invierno",
   "Foto en blanco y negro de espalderas vacías.", months={6, 7})
_i("P", "Viñedo", "Atardecer entre hileras",
   "El sol se esconde detrás de la finca y el viñedo se pone dorado. Uno de esos momentos que no se pueden embotellar.",
   f"{H} #Atardecer #Mendoza", "Contraluz de atardecer entre hileras.")
_i("P", "Viñedo", "Las cuadrillas vuelven cada año",
   "Muchos de los cosechadores vuelven cada marzo desde hace 10 años. Algunos traen ya a sus hijos.",
   f"{H} #Cosecha #Vendimia", "Cuadrilla de cosecha sonriendo con gamelas al hombro.", months={3, 4}, **Y25)

_i("P", "Maridaje", "Milanesa a la napolitana y Altura Malbec",
   "Clásico de clásicos. Jamón, muzzarella, salsa y un Altura Malbec al lado. Así se hace un viernes. 🍽️",
   f"{H} #Maridaje #Milanesa", "Cenital de milanesa con papas fritas y copa.")
_i("P", "Maridaje", "Provoleta y Cabernet Franc",
   "La provoleta con orégano y ají molido pide un tinto con especias. El Altura Cabernet Franc no falla.",
   f"{H} #Maridaje #Asado", "Provoleta en parrilla con copa al costado.")
_i("P", "Maridaje", "Caprese y Rosado",
   "Tomate, muzzarella, albahaca y un hilo de oliva. Con el Rosado bien frío, almuerzo resuelto. 🌿",
   f"{H} #Maridaje #Rosado", "Plato de caprese en mesa al sol.", months={11, 12, 1, 2, 3})
_i("P", "Maridaje", "Matambre a la pizza y Reserva Malbec",
   "Si hay matambre a la pizza, hay Reserva Malbec. No es una regla, pero casi.", f"{H} #Maridaje #Asado",
   "Matambre en tabla de madera, botella al lado.")
_i("P", "Maridaje", "Ravioles de calabaza y Chardonnay",
   "Ravioles de calabaza con manteca y salvia. El Altura Chardonnay le suma frescura a la dulzura de la calabaza.",
   f"{H} #Maridaje #Pastas", "Plato hondo de ravioles, copa de blanco.", months={4, 5, 6})
_i("P", "Maridaje", "Carbonada y Reserva Blend",
   "Carbonada en zapallo para el primer frío. Con el Reserva Blend, se arma una noche larga. 🎃",
   f"{H} #Maridaje #Invierno", "Zapallo relleno humeando, mesa rústica.", months={5, 6, 7})
_i("P", "Maridaje", "Choripán y Altura Malbec",
   "El primero que sale de la parrilla siempre es el mejor. Choripán con chimichurri y una copa de Altura Malbec.",
   f"{H} #Maridaje #Choripán", "Choripán en pan francés, copa en la mesada de la parrilla.")
_i("P", "Maridaje", "Tacos de carne y Rosado",
   "Tacos con carne braseada, cebolla morada y lima. Un Rosado de Malbec bien frío acompaña el picante. 🌮",
   f"{H} #Maridaje #Rosado", "Tres tacos en tabla, copa rosada.", **Y26)
_i("P", "Maridaje", "Pollo al disco y Chardonnay",
   "Pollo al disco con verduras y un chorrito de Chardonnay en la cocción (y otro en la copa).",
   f"{H} #Maridaje #Disco", "Disco de arado humeando al aire libre.")
_i("P", "Maridaje", "Bife de chorizo y Reserva Malbec",
   "Jugoso, con sal gruesa y nada más. Para un bife de chorizo, el Reserva Malbec. Fin del debate. 🥩",
   f"{H} #Maridaje #Asado", "Bife cortado en tabla, copa de tinto.")
_i("P", "Maridaje", "Polenta con tuco y Altura Malbec",
   "Polenta cremosa con tuco de la abuela. Pide un tinto amable: el Altura Malbec.", f"{H} #Maridaje #Invierno",
   "Plato de polenta con tuco, mantel a cuadros.", months={6, 7, 8})
_i("P", "Maridaje", "Vitel toné y Rosado",
   "¿Vitel toné con tinto o con blanco? Nosotros proponemos Rosado de Malbec: tiene lo mejor de los dos. 🎄",
   f"{H} #Navidad #Maridaje", "Fuente de vitel toné en mesa navideña.", months={12})
_i("P", "Maridaje", "Cordero al asador y Reserva Cabernet Sauvignon",
   "Cordero patagónico, horas de fuego lento y un Cabernet Sauvignon con taninos que acompañan la grasa.",
   f"{H} #Maridaje #Cordero", "Cordero en cruz junto al fuego.", months={5, 6, 7, 8, 9})
_i("P", "Maridaje", "Ceviche y Chardonnay",
   "Pescado blanco, lima, cebolla morada y cilantro. El Altura Chardonnay acompaña la acidez sin taparla.",
   f"{H} #Maridaje #Verano", "Bowl de ceviche con copa de blanco.", months={12, 1, 2})
_i("P", "Maridaje", "Fugazzeta y Cabernet Franc",
   "Fugazzeta rellena y un Cabernet Franc: la cebolla dulce y las especias del vino se llevan bárbaro.",
   f"{H} #Maridaje #Pizza", "Porción de fugazzeta estirando queso.", **Y25)
_i("P", "Maridaje", "Mollejas al limón y Chardonnay",
   "Mollejas crocantes con limón. El Chardonnay limpia el paladar entre bocado y bocado.", f"{H} #Maridaje #Asado",
   "Mollejas en plato con medio limón.")
_i("P", "Maridaje", "Queso de cabra y Rosado",
   "Queso de cabra de Tupungato, miel y nueces. Con el Rosado de Malbec, entrada lista para recibir.",
   f"{H} #Maridaje #Quesos", "Tabla de quesos con miel, copa rosada.", **Y26)
_i("P", "Maridaje", "Hamburguesa casera y Altura Malbec",
   "Doble medallón, cheddar y cebolla caramelizada. Una hamburguesa casera también merece un buen malbec. 🍔",
   f"{H} #Maridaje", "Hamburguesa cortada al medio, copa de tinto.", **Y26)
_i("P", "Maridaje", "Risotto de hongos y Reserva Blend",
   "Hongos de pino, parmesano y un Reserva Blend. Otoño en un plato.", f"{H} #Maridaje #Otoño",
   "Risotto en plato hondo, hongos frescos alrededor.", months={4, 5, 6})
_i("P", "Maridaje", "Pastel de papas y Cabernet Franc",
   "Pastel de papas gratinado y un Altura Cabernet Franc. Comida de domingo de invierno.", f"{H} #Maridaje #Invierno",
   "Fuente de pastel de papas recién salida del horno.", months={6, 7, 8})
_i("P", "Maridaje", "Brochettes de verdura y Rosado",
   "Brochettes de zucchini, morrón y cebolla a la parrilla. Para los que no comen carne, también hay maridaje. 🌸",
   f"{H} #Maridaje #Veggie", "Brochettes coloridas en la parrilla.", months={10, 11, 12, 1, 2})
_i("P", "Maridaje", "Sándwich de bondiola y Malbec",
   "Bondiola braseada, cebolla y salsa criolla en pan casero. Altura Malbec al lado y listo el almuerzo.",
   f"{H} #Maridaje", "Sándwich en papel madera, copa de tinto.", **Y25)
_i("P", "Maridaje", "Trucha a la parrilla y Chardonnay",
   "Trucha entera a la parrilla con limón y hierbas. Un Chardonnay sin madera es su mejor compañero.",
   f"{H} #Maridaje #Pescado", "Trucha abierta en parrilla, rodajas de limón.", **Y25)
_i("P", "Maridaje", "Dulce de leche y vino: ¿se puede?",
   "Panqueques con dulce de leche y un Reserva Cabernet Sauvignon. Sí, se puede. Probalo y nos contás.",
   f"{H} #Maridaje #Postres", "Panqueques en plato, copa de tinto al lado.", **Y26)

_i("P", "Enoturismo", "Horarios de visita",
   "Visitas guiadas de lunes a sábado a las 11, 13 y 16. Almuerzos de martes a domingo. Reservas en el link de la bio.",
   f"{H} #Enoturismo #Mendoza", "Gráfica con horarios sobre foto de la entrada.")
_i("P", "Enoturismo", "Reservá tu almuerzo del sábado",
   "Los sábados el almuerzo se llena con una semana de anticipación. Reservá con tiempo y elegí mesa en la terraza.",
   f"{H} #Enoturismo", "Mesa puesta en la terraza con vista al viñedo.")
_i("P", "Enoturismo", "Visita familiar de vacaciones",
   "Vacaciones de invierno: los chicos hacen el recorrido con jugo de uva y una huerta para descubrir. 🍇",
   f"{H} #VacacionesDeInvierno #Enoturismo", "Chicos en el viñedo con vasos de jugo.", months={7})
_i("P", "Enoturismo", "Llegá en bici",
   "Alquilá una bici en Chacras de Coria y vení pedaleando por la ruta del vino: son 12 km llanos. 🚲",
   f"{H} #BiciYVino #Enoturismo", "Bicicletas apoyadas en la tranquera de la bodega.", months={9, 10, 11, 3, 4})
_i("P", "Enoturismo", "Degustación premium con Primer Corte",
   "La degustación premium suma Primer Corte, mientras haya botellas: cinco vinos, quesos y la visita a la cava.",
   f"{H} #PrimerCorte #Enoturismo", "Cinco copas en fila sobre la mesa de la cava.", desde="2026-04", hasta="2026-08")
_i("P", "Enoturismo", "Mesa larga para grupos de amigos",
   "¿Cumpleaños, despedida o reencuentro? Armamos mesas largas de hasta 20 personas en la galería.",
   f"{H} #Enoturismo", "Mesa larga en la galería, luces colgantes.")
_i("P", "Enoturismo", "La Ruta del Vino de Luján de Cuyo",
   "Estamos en la Ruta del Vino de Luján de Cuyo, a 25 minutos de Mendoza capital por Acceso Sur. Te esperamos.",
   f"{H} #RutaDelVino #Mendoza", "Mapa simple de la ruta con la bodega marcada.")
_i("P", "Enoturismo", "Accesibilidad en la bodega",
   "La visita es accesible en silla de ruedas: rampa en la entrada, ascensor a la cava y baño adaptado. Avisanos al reservar.",
   f"{H} #Accesibilidad #Enoturismo", "Rampa de la entrada con el viñedo de fondo.", **Y26)
_i("P", "Enoturismo", "Una mañana con Elena",
   "Elena recibe a más de 600 personas por mes. «Lo que más me gusta es cuando alguien prueba su primer Cabernet Franc».",
   f"{H} #EquipoCuestaAlta", "Retrato de Elena en la recepción.", **Y25)
_i("P", "Enoturismo", "Picnic de otoño",
   "Canasta con quesos, fiambres, pan casero y una botella de Altura. Picnic entre hileras amarillas, de jueves a domingo.",
   f"{H} #Picnic #Otoño", "Manta en el suelo entre hileras con hojas amarillas.", months={4, 5})

_i("P", "Comunidad", "¿Qué vino abrís un martes?",
   "Pregunta seria: ¿qué vino abrís un martes cualquiera? Te leemos en comentarios. 👇", f"{H} #Encuesta",
   "Gráfica con la pregunta sobre foto de copa.")
_i("P", "Comunidad", "Tu mejor recuerdo con un Cuesta Alta",
   "¿Con quién, dónde y qué vino? Contanos tu mejor recuerdo con un Cuesta Alta. Los más lindos van a stories. 💬",
   f"{H} #Comunidad", "Foto de dos copas brindando al atardecer.")
_i("P", "Comunidad", "Mirta, la cocinera de la bodega",
   "Mirta cocina en la bodega desde 2012. Su empanada es la que más fotos tiene en este perfil. ¡Gracias, Mirta!",
   f"{H} #EquipoCuestaAlta", "Retrato de Mirta en la cocina con la fuente de empanadas.")
_i("P", "Comunidad", "Malbec, el perro del viñedo",
   "Les presentamos a Malbec, el perro de Ramón. Recorre las hileras todos los días y saluda a cada visita. 🐕",
   f"{H} #MalbecElPerro", "Perro mestizo sentado entre hileras.")
_i("P", "Comunidad", "Decinos qué cocinás y te decimos el vino",
   "Dejá en comentarios qué vas a cocinar este finde y Sofía te recomienda el vino. 👇", f"{H} #Maridaje",
   "Gráfica tipo pregunta con fondo de cocina.")
_i("P", "Comunidad", "Vinoteca amiga: Vinoteca del Parque",
   "En Mendoza nos encontrás en Vinoteca del Parque (Av. Emilio Civit). Gracias, Marcelo, por recomendarnos siempre.",
   f"{H} #DóndeComprar #Mendoza", "Frente de la vinoteca con la línea en vidriera.", **Y25)
_i("P", "Comunidad", "Vinoteca amiga: La Cava de Colegiales",
   "En CABA, La Cava de Colegiales tiene toda la línea, incluido Primer Corte. Pasá y preguntá por Paula.",
   f"{H} #DóndeComprar #CABA", "Interior de la vinoteca con estante de la bodega.", **Y26)
_i("P", "Comunidad", "Encuesta: ¿tinto o blanco en verano?",
   "Con 35 °C afuera: ¿seguís con el tinto o te pasás al blanco y al rosado? Votá en stories y contanos acá.",
   f"{H} #Verano #Encuesta", "Gráfica dividida tinto/blanco.", months={12, 1, 2})
_i("P", "Comunidad", "Gracias por las fotos de este verano",
   "Cada foto que nos etiquetan la vemos. Gracias por elegirnos para su escapada de verano. 📸",
   f"{H} #TuVisita", "Mosaico de 4 fotos de usuarios.", months={2, 3}, **Y26)
_i("P", "Comunidad", "Brindamos por los que vuelven",
   "Hay visitantes que vienen todos los años. A ustedes, gracias por volver. 🥂", f"{H} #Comunidad",
   "Grupo brindando en la terraza.", **Y25)
_i("P", "Comunidad", "Preguntas de la semana",
   "Las tres preguntas que más llegaron esta semana: horarios, envíos y si se puede ir con mascotas (sí, con correa). 🐾",
   f"{H} #PreguntasYRespuestas", "Gráfica de tres preguntas con íconos.")

# ------------------------------------------------------------------ historias (sets of 3)
def _h(p, tema, s1, s2, s3, visual, **kw):
    _i("H", p, tema, f"Story 1: {s1} Story 2: {s2} Story 3: {s3}", "", visual, **kw)


_h("Vinos", "Encuesta: ¿Malbec o Cabernet Franc?", "foto de las dos botellas.", "sticker de encuesta «¿Cuál abrís hoy?».",
   "resultado + link a la tienda.", "3 stories, fotos de producto, sticker encuesta.")
_h("Vinos", "Quiz: cuántos meses de barrica tiene el Reserva", "pregunta con 3 opciones (6, 12 o 18 meses).",
   "respuesta: 12 meses en roble francés.", "video corto de la sala de barricas.", "3 stories, sticker quiz.")
_h("Vinos", "Preguntale a Sofía", "caja de preguntas «¿Qué querés saber del vino?».", "Sofía responde 2 preguntas en video.",
   "respuesta 3 con texto + link al carrusel de mitos.", "3 stories, video selfie de Sofía.")
_h("Vinos", "Embotellado del Altura en vivo", "video de la línea llenando botellas.", "detalle del encorchado.",
   "cajas listas para salir.", "3 stories, video vertical.")
_h("Vinos", "Caja mixta en la tienda", "unboxing de la caja mixta.", "las 6 botellas una por una.",
   "sticker de link a la tienda online.", "3 stories, cenital.")
_h("Vinos", "Primer Corte en vinotecas: mapa", "mapa con las vinotecas de Mendoza.", "mapa con las vinotecas de CABA.",
   "link a la lista completa.", "3 stories, gráfica de mapa.", desde="2026-04", hasta="2026-07")
_h("Vinos", "Termómetro de servicio", "slider «¿A qué temperatura servís el malbec?».", "respuesta: 16 a 18 °C.",
   "tip de 15 minutos en heladera.", "3 stories, sticker slider.")
_h("Vinos", "Quiz de añadas", "¿Qué añada fue más fresca: 2021 o 2022?", "respuesta con foto de las dos botellas.",
   "link al carrusel de añadas.", "3 stories, sticker quiz.", **Y26)
_h("Viñedo", "Una mañana con Ramón", "Ramón llega al viñedo a las 7.", "recorre las hileras con Malbec (el perro).",
   "mate en la tranquera.", "3 stories, video vertical.")
_h("Viñedo", "Brotación: antes y después", "foto de la planta en agosto.", "la misma planta hoy, con brotes.",
   "sticker emoji slider 🌱.", "3 stories, comparación.", months={9, 10})
_h("Viñedo", "Envero: ¿de qué color está la uva?", "racimo mitad verde mitad violeta.", "encuesta «¿Cuánto falta?».",
   "respuesta de Sofía.", "3 stories, sticker encuesta.", months={1, 2})
_h("Viñedo", "Clima en Perdriel hoy", "foto del cielo con temperatura.", "cómo afecta al viñedo.", "pregunta «¿Y en tu ciudad?».",
   "3 stories, foto + texto.")
_h("Viñedo", "Llega el camión de uva", "el camión entra a la bodega.", "la uva cae en la tolva.", "Sofía prueba el primer mosto.",
   "3 stories, video.", months={3, 4})
_h("Enoturismo", "Agenda de la semana", "visitas y horarios.", "almuerzo del sábado: menú.", "link a reservas.",
   "3 stories, gráfica de agenda.")
_h("Enoturismo", "El almuerzo del sábado", "la mesa puesta.", "el primer plato.", "brindis en la terraza.",
   "3 stories, video.")
_h("Enoturismo", "La cava en 3 stories", "la puerta de la cava.", "las barricas en fila.", "la copa de Reserva.",
   "3 stories, video con música suave.")
_h("Enoturismo", "Reservas en 3 pasos", "entrá al link.", "elegí día y experiencia.", "recibís el mail de confirmación.",
   "3 stories, capturas de la landing.")
_h("Enoturismo", "Book your tour", "tours in English at 11 am.", "what's included.", "link to book.",
   "3 stories, gráfica bilingüe.", desde="2025-10")
_h("Enoturismo", "Cómo es el taller de corte", "las probetas listas.", "un grupo armando su blend.", "la botella con etiqueta propia.",
   "3 stories, video.", desde="2026-04")
_h("Enoturismo", "Picnic de primavera: cupos", "la canasta.", "la manta entre hileras.", "link para reservar.",
   "3 stories, fotos.", months={9, 10, 11})
_h("Enoturismo", "Fin de semana largo en la bodega", "abrimos el feriado.", "horarios especiales.", "link a reservas.",
   "3 stories, gráfica.")
_h("Maridaje", "¿Qué cocinás hoy?", "caja de preguntas «¿Qué cocinás hoy?».", "respuestas con el vino recomendado.",
   "una más en video de Sofía.", "3 stories, caja de preguntas.")
_h("Maridaje", "Receta exprés: salsa al malbec", "ingredientes.", "reducción en la sartén.", "sobre el bife.",
   "3 stories, video cenital.")
_h("Maridaje", "Encuesta: ¿asado con Malbec o con Cabernet?", "foto del asado.", "encuesta.", "resultado y recomendación.",
   "3 stories, sticker encuesta.")
_h("Maridaje", "Picada del viernes", "la tabla.", "los quesos uno por uno.", "el vino que va.", "3 stories, cenital.")
_h("Maridaje", "La mesa navideña", "entrada fría con Rosado.", "carnes con Reserva.", "postre con Cabernet Sauvignon.",
   "3 stories, fotos de mesa.", months={12})
_h("Comunidad", "Reposts de visitas de la semana", "repost de visita 1.", "repost de visita 2.", "repost de visita 3 + gracias.",
   "3 stories, reposts con permiso.")
_h("Comunidad", "Preguntas frecuentes de la semana", "¿se puede ir con chicos?", "¿hay estacionamiento?", "¿se puede pagar con tarjeta?",
   "3 stories, gráfica de preguntas.")
_h("Comunidad", "Dónde encontrarnos", "tienda online.", "vinotecas de Mendoza.", "vinotecas de CABA.",
   "3 stories, gráfica con links.")
_h("Comunidad", "Conocé a Mirta", "Mirta en la cocina.", "su receta de empanadas.", "pregunta «¿Qué le preguntarías?».",
   "3 stories, video.")
_h("Comunidad", "Tu vino del año", "encuesta: Altura o Reserva.", "encuesta: Malbec o Blend.", "resultado final.",
   "3 stories, stickers encuesta.", months={12})
_h("Comunidad", "¿Cuándo visitarías la bodega?", "encuesta: semana o fin de semana.", "encuesta: almuerzo o visita.",
   "link a reservas.", "3 stories, stickers encuesta.")
_h("Comunidad", "Vinoteca amiga del mes", "frente de la vinoteca.", "el estante con la línea.", "dirección y horarios.",
   "3 stories, fotos.", **Y25)
_h("Vinos", "Detrás de cámara: fotos de producto", "el set armado en la cava.", "la botella en la luz.", "foto final.",
   "3 stories, video.", desde="2026-05", hasta="2026-07")
_h("Viñedo", "Cosecha nocturna del Chardonnay", "linternas en la hilera.", "gamelas a las 4 de la mañana.", "amanecer con la uva en bodega.",
   "3 stories, video nocturno.", months={2, 3})

# ------------------------------------------------------------------ second half of 2026 (Club, new vintages, sustainability)
_i("R", "Vinos", "Tres añadas, un Cabernet: la vertical",
   "2019, 2021 y 2022. Sofía abre tres añadas del Reserva Cabernet Sauvignon y cuenta qué cambió en cada una.",
   f"{H} #CabernetSauvignon #Vertical", "Reel 45 s, tres copas en fila en la cava, Sofía a cámara.", desde="2026-08")
_i("R", "Vinos", "Reserva 2025: primera cata en la cava",
   "Primera cata del Reserva Malbec 2025 recién embotellado. Sofía, Ramón y Elena dicen lo suyo. 🍷",
   f"{H} #CuestaAltaReserva #Añada2025", "Reel 35 s, tres personas del equipo catando.", desde="2026-07", hasta="2026-10")
_i("R", "Vinos", "El bag-in-box por dentro",
   "¿Cómo dura un mes abierto? La bolsa se achica a medida que servís y el vino no toca el aire. Te lo mostramos.",
   f"{H} #BagInBox", "Reel 25 s con caja cortada al medio para mostrar la bolsa.", desde="2026-10")
_i("R", "Vinos", "Probamos el Altura Malbec 2026 con el equipo",
   "Primera copa del Altura Malbec 2026 en la terraza. ¿El veredicto? Miren hasta el final. 😄",
   f"{H} #AlturaMalbec #Añada2026", "Reel 30 s, reacciones del equipo.", desde="2026-09")
_i("R", "Maridaje", "Lentejas en olla de hierro y Reserva Blend",
   "Lentejas con chorizo colorado y panceta, cocinadas en la olla de hierro de Mirta. Con Reserva Blend, invierno resuelto.",
   f"{H} #Maridaje #Invierno", "Reel 30 s, cocina de la bodega, cenital de olla.", months={6, 7, 8}, **Y26)
_i("R", "Maridaje", "Asado de primavera: vacío y Cabernet Franc",
   "Vacío a la parrilla con chimichurri de hierbas frescas. Primer asado de primavera, con Altura Cabernet Franc. 🔥",
   f"{H} #Maridaje #Asado", "Reel 30 s en la parrilla de la galería.", desde="2026-09")
_i("R", "Maridaje", "Wok de verduras y Rosado",
   "Wok de verduras con salsa de soja y jengibre. El Rosado de Malbec equilibra lo salado y lo picante.",
   f"{H} #Maridaje #Rosado", "Reel 25 s, wok en llama, copa rosada.", desde="2026-10")
_i("R", "Viñedo", "Las colmenas, con el apicultor",
   "Fuimos con Hugo, el apicultor de Agrelo, a ver cómo están las colmenas de la finca. Spoiler: hay miel. 🐝",
   f"{H} #Biodiversidad", "Reel 40 s, apicultor con traje entre colmenas.", desde="2026-09")
_i("R", "Viñedo", "Así se instalaron los paneles solares",
   "Dos días, 64 paneles y un techo de galpón. Así quedó la instalación solar de la bodega.",
   f"{H} #Sustentabilidad", "Reel 30 s, timelapse de la instalación.", desde="2026-08")
_i("R", "Comunidad", "Unboxing de la primera caja del Club",
   "Mariana, socia del Club desde junio, abre su primera caja. Gracias por mostrarnos tu reacción. 📦",
   f"{H} #ClubCuestaAlta", "Reel 30 s grabado por la socia (permiso firmado).", desde="2026-09", hasta="2026-11")
_i("C", "Vinos", "Qué trae la caja de primavera del Club",
   "Altura Malbec 2026, Reserva Malbec 2025, Rosado 2026 y una sorpresa. Te mostramos la caja de primavera. 👉",
   f"{H} #ClubCuestaAlta", "Carrusel 5 placas, una botella por placa.", desde="2026-09", hasta="2026-11")
_i("C", "Vinos", "Cinco datos de la añada 2026",
   "Cosecha del 18/2 al 9/4, marzo seco, 48 cosechadores, Primer Corte y rindes parejos. La añada 2026 en cinco datos.",
   f"{H} #Añada2026", "Carrusel 6 placas con datos y fotos de la vendimia.", desde="2026-07")
_i("C", "Vinos", "Guía para tu primera vertical",
   "Tres botellas del mismo vino, de distintos años, abiertas el mismo día. Te explicamos cómo hacerla en casa.",
   f"{H} #Vertical #EscuelaDeVino", "Carrusel 5 placas.", desde="2026-08")
_i("C", "Viñedo", "La bodega sustentable en números",
   "64 paneles solares, 12 colmenas, 100% del orujo compostado y botellas 20% más livianas. Lo que hicimos este año. ♻️",
   f"{H} #Sustentabilidad", "Carrusel 6 placas con un número grande por placa.", desde="2026-09")
_i("C", "Viñedo", "Cómo cuidamos la brotación de las heladas",
   "Calefactores, ventiladores y noches sin dormir. Así protegemos los brotes nuevos cuando la temperatura baja de cero.",
   f"{H} #Heladas #Viñedo", "Carrusel 5 placas con fotos nocturnas.", months={9, 10}, **Y26)
_i("C", "Maridaje", "Tres recetas para la caja del Club",
   "Una receta para cada vino de la caja de primavera: risotto, vacío y ensalada tibia. Recetas de Mirta. 👩‍🍳",
   f"{H} #ClubCuestaAlta #Maridaje", "Carrusel 4 placas, receta por placa.", desde="2026-09")
_i("C", "Comunidad", "Lo que más preguntaron sobre el Club",
   "¿Se puede pausar? ¿Hacen envíos a todo el país? ¿Se puede regalar? Las preguntas del Club, respondidas. 👉",
   f"{H} #ClubCuestaAlta", "Carrusel 6 placas preguntas y respuestas.", desde="2026-07")
_i("P", "Vinos", "Reserva Cabernet Sauvignon 2024 en vinotecas",
   "Nueva añada del Reserva Cabernet Sauvignon: cassis, pimienta y taninos que piden paciencia. Ya en vinotecas.",
   f"{H} #CabernetSauvignon #CuestaAltaReserva", "Botella nueva sobre barrica.", desde="2026-09")
_i("P", "Vinos", "Reserva Blend 2024, nueva añada",
   "El Reserva Blend 2024 ya está en la tienda online: más Cabernet Franc que nunca y un final largo. 🍷",
   f"{H} #Blend #CuestaAltaReserva", "Botella con las tres uvas de fondo.", desde="2026-10")
_i("P", "Vinos", "La primera caja del Club ya salió",
   "Salió la primera caja del Club Cuesta Alta. Socios: esta semana les llega a casa. 📦",
   f"{H} #ClubCuestaAlta", "Pila de cajas del club en el depósito.", desde="2026-09", hasta="2026-10")
_i("P", "Vinos", "Altura Chardonnay 2026",
   "Nueva añada del Altura Chardonnay: cosechado de noche, sin madera y con mucha fruta blanca. Ya en la tienda.",
   f"{H} #Chardonnay #Añada2026", "Botella con gotas sobre piedra del viñedo.", desde="2026-08")
_i("P", "Maridaje", "Empanadas de carne y Cabernet Franc",
   "Empanadas de carne cortada a cuchillo, al horno de barro. Con Altura Cabernet Franc, que tiene la especia justa.",
   f"{H} #Maridaje #Empanadas", "Fuente de empanadas recién horneadas.", desde="2026-07")
_i("P", "Maridaje", "Tortilla de papas y Chardonnay",
   "Tortilla de papas jugosa (sí, jugosa) y un Altura Chardonnay frío. Picada de domingo resuelta.",
   f"{H} #Maridaje", "Tortilla cortada en cuadrados, copa de blanco.", desde="2026-07")
_i("P", "Maridaje", "Pizza a la parrilla y Rosado",
   "Masa fina, tomates asados y albahaca, directo a la parrilla. Con el Rosado 2026, la primera noche de calor.",
   f"{H} #Maridaje #Rosado", "Pizza sobre la parrilla, copa rosada.", desde="2026-11")
_i("P", "Maridaje", "Lentejas con chorizo y Altura Malbec",
   "Guiso de lentejas con chorizo colorado. Un Altura Malbec al lado y no hace falta nada más.", f"{H} #Maridaje #Invierno",
   "Plato hondo humeante sobre mesa de madera.", months={6, 7, 8}, **Y26)
_i("P", "Viñedo", "Primeras flores de la primavera",
   "El viñedo florece y huele a uva aunque todavía no haya uvas. Dura apenas una semana. 🌼",
   f"{H} #Viñedo #Primavera", "Macro de flor de vid.", months={10, 11}, **Y26)
_i("P", "Viñedo", "El viñedo después de la poda 2026",
   "Terminó la poda 2026. Las hileras quedan prolijas, esperando la brotación de septiembre.",
   f"{H} #Poda", "Hileras podadas al amanecer con helada.", desde="2026-08", hasta="2026-09")
_i("P", "Comunidad", "Bienvenidos, primeros socios del Club",
   "Ya somos más de 300 socios en el Club Cuesta Alta. Gracias por sumarse desde el primer mes. 🥂",
   f"{H} #ClubCuestaAlta", "Gráfica «300 socios» sobre foto de cajas.", desde="2026-07", hasta="2026-08")
_h("Vinos", "Encuesta: ¿qué querés en la próxima caja del Club?", "encuesta: más tintos o más blancos.",
   "pregunta abierta: «¿Qué vino sumarías?».", "gracias + link al Club.", "3 stories, stickers.", desde="2026-07")
_h("Vinos", "Quiz del Altura 2026", "¿cuándo empezó la cosecha 2026?", "respuesta: el 18/2.", "link a la tienda.",
   "3 stories, sticker quiz.", desde="2026-09")
_h("Viñedo", "Las colmenas en 3 stories", "el apicultor llegando.", "el marco con miel.", "el viñedo de fondo con abejas.",
   "3 stories, video.", desde="2026-09")
_h("Viñedo", "Poda 2026: antes y después", "la hilera sin podar.", "la misma hilera podada.", "sticker emoji slider ✂️.",
   "3 stories, comparación.", desde="2026-07", hasta="2026-09")
_h("Maridaje", "¿Con qué comés el Rosado?", "encuesta: sushi o pizza.", "encuesta: picada o ensalada.", "resultado y receta.",
   "3 stories, stickers encuesta.", desde="2026-10")
_h("Maridaje", "Receta del Club: salsa criolla", "ingredientes.", "picado en la tabla.", "sobre el choripán.",
   "3 stories, video cenital.", desde="2026-08")

# ------------------------------------------------------------------ dated (one per day, copy of its own year)
DATED = []


def _d(fecha, f, p, tema, copy, tags, visual, ocasion="", que="", **kw):
    DATED.append(dict(fecha=fecha, f=f, p=p, tema=tema, copy=copy, tags=tags, visual=visual,
                      **({"ocasion": ocasion} if ocasion else {}), **({"que": que} if que else {}), **kw))


# 2025
_d((2025, 4, 17), "R", "Fechas", "Día Mundial del Malbec 2025: brindis en el viñedo",
   "Hoy es el Día Mundial del Malbec y lo festejamos donde nace: en el viñedo, con la cosecha recién terminada. ¡Salud! 🍷",
   f"{H} #MalbecWorldDay #DíaDelMalbec", "Reel 20 s: equipo brindando entre hileras, cierre con botella Altura Malbec.",
   ocasion="Día Mundial del Malbec", que="Reel del equipo brindando en el viñedo.")
_d((2025, 4, 20), "P", "Fechas", "Felices Pascuas 2025 desde Perdriel",
   "Felices Pascuas. Rosca, huevos de chocolate amargo y una copa de Reserva Cabernet Sauvignon para la sobremesa. 🐣",
   f"{H} #Pascuas", "Mesa de Pascua con rosca y copa de tinto.", ocasion="Pascua")
_d((2025, 5, 1), "P", "Fechas", "Día del Trabajador: gracias a la cuadrilla 2025",
   "Hoy, gracias a las 42 personas que cosecharon con nosotros esta vendimia. Sin ellas no hay vino. 🙌",
   f"{H} #DíaDelTrabajador", "Foto grupal de la cuadrilla de cosecha 2025.", ocasion="Día del Trabajador")
_d((2025, 5, 13), "P", "Vinos", "Hot Sale 2025 en la tienda online",
   "Hot Sale en la tienda online: 20% en cajas de 6 de Altura y 15% en Reserva, hasta el jueves. 🔥",
   f"{H} #HotSale #TiendaOnline", "Gráfica de promo sobre foto de caja de 6.", ocasion="Hot Sale (12 al 14/5)",
   que="Post de promo de la tienda online.")
_d((2025, 5, 20), "P", "Comunidad", "Somos 20 mil en Instagram",
   "¡Somos 20 mil! Gracias por acompañarnos desde el viñedo hasta la copa. Para festejar, esta semana sorteamos una visita para dos. 🥂",
   f"{H} #Gracias #Sorteo", "Gráfica «20 mil» sobre foto de la finca.", ocasion="20 mil seguidores en Instagram",
   que="Post de agradecimiento con sorteo de una visita.")
_d((2025, 5, 25), "P", "Fechas", "25 de Mayo 2025: locro en la bodega",
   "Feliz día de la Patria. En la bodega hay locro en la olla grande y Reserva Blend en la mesa. 🇦🇷",
   f"{H} #25DeMayo", "Olla de locro humeante con escarapela, copa de tinto.", ocasion="Revolución de Mayo")
_d((2025, 6, 9), "C", "Vinos", "Regalos para el Día del Padre 2025",
   "¿No sabés qué regalarle? Tres cajas para tres tipos de papá: el del asado, el que colecciona y el que recién empieza. 👉",
   f"{H} #DíaDelPadre #RegalosConVino", "Carrusel 4 placas, una caja por placa con precio y link.",
   ocasion="Previa Día del Padre", que="Carrusel de cajas regalo.")
_d((2025, 6, 15), "P", "Fechas", "Día del Padre 2025",
   "Feliz día a los papás que eligen el vino del domingo, prenden el fuego y siempre tienen una historia. 🍷",
   f"{H} #DíaDelPadre", "Padre e hijo en la parrilla con copas.", ocasion="Día del Padre")
_d((2025, 6, 27), "P", "Vinos", "Día Internacional del Rosado 2025",
   "Hoy es el día del Rosado y aunque haga frío, lo brindamos igual. ¿Quién dijo que el rosado es solo de verano? 🌸",
   f"{H} #DíaDelRosado #Rosado", "Botella de Rosado junto a la estufa.", ocasion="Día Internacional del Rosado")
_d((2025, 7, 9), "P", "Fechas", "9 de Julio 2025",
   "Feliz Día de la Independencia. Hoy la bodega abre con empanadas, pastelitos y visitas a las 11 y a las 13.",
   f"{H} #9DeJulio", "Empanadas y pastelitos en mesa de la galería.", ocasion="Día de la Independencia")
_d((2025, 7, 20), "P", "Fechas", "Día del Amigo 2025",
   "Feliz día a los amigos que se suman a cualquier plan si hay un buen vino de por medio. Etiquetá a tu compañero de copas. 🥂",
   f"{H} #DíaDelAmigo", "Cuatro copas brindando, vista desde abajo.", ocasion="Día del Amigo")
_d((2025, 8, 17), "P", "Enoturismo", "Día del Niño 2025 en la bodega",
   "Hoy los más chicos tienen visita propia: recorrido por el viñedo, jugo de uva de la casa y una sorpresa al final. 🍇",
   f"{H} #DíaDelNiño", "Chicos con vasos de jugo en el viñedo.", ocasion="Día del Niño")
_d((2025, 8, 28), "P", "Vinos", "Día del Cabernet Sauvignon 2025",
   "Hoy es el día del Cabernet Sauvignon. El nuestro pasa 12 meses en roble y pide un asado largo. ¿Lo probaste?",
   f"{H} #CabernetDay #CabernetSauvignon", "Botella del Reserva Cabernet Sauvignon sobre barrica.",
   ocasion="Día del Cabernet Sauvignon")
_d((2025, 9, 12), "P", "Comunidad", "Nos vemos en la Feria Vinos del Oeste",
   "Este finde estamos en la Feria Vinos del Oeste, en Palermo (CABA). Pasá por el stand 34 a probar la línea completa.",
   f"{H} #FeriaDeVinos #CABA", "Gráfica con fecha y número de stand sobre foto de copas.",
   ocasion="Feria Vinos del Oeste (CABA, 12 al 14/9)", que="Post de invitación al stand.")
_d((2025, 9, 21), "P", "Fechas", "Llega la primavera 2025",
   "Llegó la primavera y el viñedo ya brota. Vuelven los picnics entre hileras y la terraza al sol. 🌱",
   f"{H} #Primavera", "Brotes verdes en primer plano, cordillera de fondo.", ocasion="Día de la Primavera")
_d((2025, 9, 27), "P", "Enoturismo", "Día Mundial del Turismo 2025",
   "Hoy es el Día Mundial del Turismo. Gracias a las más de 8.000 personas que nos visitaron este año. ¿Cuándo venís?",
   f"{H} #DíaDelTurismo #Enoturismo", "Grupo de visitantes en la sala de barricas.", ocasion="Día Mundial del Turismo")
_d((2025, 10, 13), "C", "Vinos", "Regalos para el Día de la Madre 2025",
   "Tres regalos para mamá: la caja Rosado y Chardonnay, una visita con almuerzo para dos y el Reserva Blend. 👉",
   f"{H} #DíaDeLaMadre #RegalosConVino", "Carrusel 4 placas con precio y link.", ocasion="Previa Día de la Madre")
_d((2025, 10, 19), "P", "Fechas", "Día de la Madre 2025",
   "Feliz día a las mamás de nuestro equipo, a las que nos visitan y a las que brindan con nosotros desde lejos. 💐",
   f"{H} #DíaDeLaMadre", "Retrato de Elena y Sofía con sus madres en la terraza.", ocasion="Día de la Madre")
_d((2025, 11, 3), "P", "Vinos", "CyberMonday 2025 en la tienda online",
   "CyberMonday en la tienda online: 25% en la caja mixta y envío gratis en cajas de 6, hasta el miércoles. 💻",
   f"{H} #CyberMonday #TiendaOnline", "Gráfica de promo sobre caja mixta.", ocasion="CyberMonday (3 al 5/11)")
_d((2025, 11, 24), "R", "Fechas", "Día Nacional del Vino 2025",
   "El vino es nuestra bebida nacional y hoy es su día. Lo festejamos con quienes lo hacen posible, de la hilera a la copa. 🍷",
   f"{H} #DíaDelVino #VinoArgentino", "Reel 25 s: secuencia viñedo, bodega, cava y brindis del equipo.",
   ocasion="Día Nacional del Vino", que="Reel del equipo.")
_d((2025, 12, 4), "P", "Vinos", "Día del Cabernet Franc 2025",
   "Hoy es el día del Cabernet Franc, la uva que más creció en Mendoza en los últimos años. El nuestro es Altura. 🌶️",
   f"{H} #CabernetFrancDay #CabernetFranc", "Botella Altura Cabernet Franc con pimientos asados.",
   ocasion="Día Internacional del Cabernet Franc")
_d((2025, 12, 15), "C", "Vinos", "Guía de cajas para las fiestas 2025",
   "Cajas de 3 y de 6 para regalar o para la mesa de fin de año. Pedidos con envío hasta el 19/12. 🎁",
   f"{H} #RegalosConVino #Navidad", "Carrusel 5 placas, una caja por placa.", ocasion="Fiestas: último envío 19/12")
_d((2025, 12, 24), "P", "Fechas", "Feliz Navidad 2025",
   "Feliz Navidad de parte de todo el equipo de Cuesta Alta. Que la mesa esté llena y las copas también. 🎄",
   f"{H} #Navidad", "Mesa navideña en la galería al atardecer.", ocasion="Nochebuena")
_d((2025, 12, 31), "H", "Fechas", "Brindis de fin de año 2025",
   "Story 1: el equipo en la terraza. Story 2: brindis con Reserva Blend. Story 3: «Gracias por este 2025».", "",
   "3 stories, video del brindis.", ocasion="Fin de año")
# 2026
_d((2026, 1, 12), "P", "Enoturismo", "Enero 2026: la bodega abre todos los días",
   "Vacaciones en Mendoza: en enero abrimos todos los días, también los domingos. Visitas a las 11, 13 y 16. ☀️",
   f"{H} #VacacionesEnMendoza #Enoturismo", "Terraza al sol con gente almorzando.", ocasion="Temporada de verano")
_d((2026, 2, 14), "P", "Vinos", "San Valentín con Rosado",
   "Plan para hoy: dos copas, un Rosado de Malbec bien frío y el atardecer. ¿Con quién lo compartís? 💗",
   f"{H} #SanValentín #Rosado", "Dos copas de rosado al atardecer sobre la baranda.", ocasion="San Valentín")
_d((2026, 3, 8), "P", "Comunidad", "Día de la Mujer: las mujeres de Cuesta Alta",
   "Sofía en la enología, Elena en el enoturismo, Mirta en la cocina y 14 cosechadoras en la vendimia. Gracias.",
   f"{H} #8M", "Foto grupal de las mujeres del equipo en el viñedo.", ocasion="Día Internacional de la Mujer")
_d((2026, 4, 5), "P", "Fechas", "Felices Pascuas 2026",
   "Felices Pascuas. Este año la sobremesa es con Primer Corte, el malbec que solo existe en marzo. 🐣",
   f"{H} #Pascuas #PrimerCorte", "Mesa de Pascua con rosca y botella numerada.", ocasion="Pascua")
_d((2026, 4, 17), "R", "Fechas", "Día Mundial del Malbec 2026: Primer Corte",
   "Día Mundial del Malbec. Lo festejamos con el malbec más joven de la casa: Primer Corte, botella por botella. 🍷",
   f"{H} #MalbecWorldDay #PrimerCorte", "Reel 20 s: Sofía numera una botella y brinda con el equipo.",
   ocasion="Día Mundial del Malbec", que="Reel con Primer Corte.")
_d((2026, 5, 1), "P", "Fechas", "Día del Trabajador: la cuadrilla de cosecha 2026",
   "Gracias a las 48 personas que cosecharon la vendimia 2026, incluida la primera cosecha nocturna de Primer Corte. 🙌",
   f"{H} #DíaDelTrabajador", "Foto grupal de la cuadrilla 2026.", ocasion="Día del Trabajador")
_d((2026, 5, 11), "P", "Vinos", "Hot Sale 2026 en la tienda online",
   "Hot Sale: 20% en cajas de Altura, 15% en Reserva y envío gratis desde 6 botellas. Lunes a miércoles. 🔥",
   f"{H} #HotSale #TiendaOnline", "Gráfica de promo con cajas apiladas.", ocasion="Hot Sale (11 al 13/5)")
_d((2026, 5, 25), "P", "Fechas", "25 de Mayo 2026: pastelitos y tinto",
   "Feliz 25. Hoy en la bodega: pastelitos de membrillo, chocolate caliente y Altura Malbec para los grandes. 🇦🇷",
   f"{H} #25DeMayo", "Fuente de pastelitos con escarapela.", ocasion="Revolución de Mayo")
_d((2026, 6, 15), "C", "Vinos", "Regalos para el Día del Padre 2026",
   "Para el papá que tiene todo: una caja del Club, el taller de corte para dos o el Reserva en magnum. 👉",
   f"{H} #DíaDelPadre #RegalosConVino", "Carrusel 4 placas con precio y link.", ocasion="Previa Día del Padre")
_d((2026, 6, 21), "P", "Fechas", "Día del Padre 2026",
   "Feliz día a los papás que nos enseñaron que el asado se espera y el vino se comparte. 🍷",
   f"{H} #DíaDelPadre", "Manos de padre e hijo sirviendo vino junto al fuego.", ocasion="Día del Padre")
_d((2026, 6, 26), "P", "Vinos", "Día Internacional del Rosado 2026",
   "Día del Rosado. El 2026 ya está embotellado y descansa; mientras, brindamos con lo que queda del 2025. 🌸",
   f"{H} #DíaDelRosado #Rosado", "Copa de rosado sobre mesa de piedra con sol de invierno.", ocasion="Día Internacional del Rosado")
_d((2026, 7, 9), "P", "Fechas", "9 de Julio 2026",
   "Feliz Día de la Independencia. Fin de semana largo con visitas el jueves y el viernes: reservá por la web.",
   f"{H} #9DeJulio", "Bandera en la tranquera de la bodega.", ocasion="Día de la Independencia (fin de semana largo)")
_d((2026, 7, 20), "R", "Fechas", "Día del Amigo 2026",
   "Ese amigo que siempre trae el vino. Ese que nunca. Ese que pregunta si hay hielo para el tinto. Feliz día. 😂",
   f"{H} #DíaDelAmigo", "Reel 15 s de humor, tres personajes del equipo.", ocasion="Día del Amigo")
_d((2026, 8, 16), "P", "Enoturismo", "Día del Niño 2026 en la bodega",
   "Día del Niño en la bodega: búsqueda del tesoro en el viñedo, jugo de uva y pan casero en la galería. 🍇",
   f"{H} #DíaDelNiño", "Chicos corriendo entre hileras sin hojas.", ocasion="Día del Niño")
_d((2026, 8, 27), "P", "Vinos", "Día del Cabernet Sauvignon 2026",
   "Día del Cabernet Sauvignon. Este año lo festejamos con una vertical: 2019, 2021 y 2022 en la degustación premium.",
   f"{H} #CabernetDay #CabernetSauvignon", "Tres botellas de distintas añadas en fila.", ocasion="Día del Cabernet Sauvignon")
_d((2026, 9, 21), "C", "Enoturismo", "Primavera 2026: cinco planes en la bodega",
   "Picnic entre hileras, bici por la ruta del vino, taller de corte, almuerzo en la terraza y atardecer con Rosado. 👉",
   f"{H} #Primavera #Enoturismo", "Carrusel 6 placas, un plan por placa.", ocasion="Día de la Primavera")
_d((2026, 9, 27), "P", "Enoturismo", "Día Mundial del Turismo 2026",
   "Día Mundial del Turismo. Este año ya nos visitaron personas de 31 países. Gracias, thank you, obrigado. 🌎",
   f"{H} #DíaDelTurismo #Enoturismo", "Mapa con pines de países de origen.", ocasion="Día Mundial del Turismo")
_d((2026, 10, 13), "C", "Vinos", "Regalos para el Día de la Madre 2026",
   "Para mamá: el picnic de primavera para dos, la caja Rosado y Chardonnay o el Club Cuesta Alta. 👉",
   f"{H} #DíaDeLaMadre #RegalosConVino", "Carrusel 4 placas.", ocasion="Previa Día de la Madre")
_d((2026, 10, 18), "P", "Fechas", "Día de la Madre 2026",
   "Feliz día a todas las mamás. Hoy el almuerzo en la bodega tiene postre de regalo para ellas. 💐",
   f"{H} #DíaDeLaMadre", "Mesa con flores y postre en la terraza.", ocasion="Día de la Madre")
_d((2026, 11, 2), "P", "Vinos", "CyberMonday 2026 en la tienda online",
   "CyberMonday: 25% en cajas de Reserva, 20% en Altura y el bag-in-box con envío gratis. Hasta el miércoles. 💻",
   f"{H} #CyberMonday #TiendaOnline", "Gráfica de promo con bag-in-box y cajas.", ocasion="CyberMonday (2 al 4/11)")
_d((2026, 11, 24), "R", "Fechas", "Día Nacional del Vino 2026",
   "Día Nacional del Vino. Lo festejamos con las manos que lo hacen: poda, cosecha, bodega y mesa. ¡Salud! 🍷",
   f"{H} #DíaDelVino #VinoArgentino", "Reel 25 s: manos en cada etapa del año.", ocasion="Día Nacional del Vino")

# launches, news and changes of the brand (dated so the report's «lo que viene» matches the grilla)
_d((2025, 4, 8), "P", "Enoturismo", "Gracias por los almuerzos de cosecha",
   "Cerramos la temporada de almuerzos de cosecha con tres fines de semana agotados. ¡Gracias por subir a la cosecha!",
   f"{H} #SubíALaCosecha #Vendimia2025", "Mesa larga en el viñedo, gente brindando.")
_d((2025, 4, 10), "R", "Viñedo", "Cosecha 2025: el último racimo",
   "Se cortó el último racimo de malbec de la cosecha 2025. Gracias a todo el equipo por estas semanas. 🍇",
   f"{H} #Cosecha2025", "Reel 30 s, último racimo, aplausos del equipo.", ocasion="Fin de la cosecha 2025")
_d((2025, 5, 8), "C", "Viñedo", "Cómo fue la cosecha 2025",
   "Un año fresco, rindes un poco más bajos y uvas muy sanas. El balance de la cosecha 2025, por Sofía.",
   f"{H} #Cosecha2025", "Carrusel 5 placas con datos de la cosecha.")
_d((2025, 6, 3), "P", "Vinos", "Ahora enviamos a todo el país",
   "Desde hoy la tienda online llega a todo el país. Hacé tu pedido y lo recibís en 3 a 7 días hábiles. 🚚",
   f"{H} #TiendaOnline #EnvíosATodoElPaís", "Caja de envío con cinta de la bodega.", ocasion="Envíos a todo el país",
   que="Lanzamiento de envíos nacionales de la tienda online.")
_d((2025, 6, 5), "H", "Comunidad", "Envíos a todo el país",
   "Story 1: la caja lista. Story 2: mapa de envíos y plazos. Story 3: sticker de link a la tienda.", "",
   "3 stories, gráfica con mapa.")
_d((2025, 7, 14), "C", "Enoturismo", "Escapadas de invierno a la bodega",
   "Vacaciones de invierno en Mendoza: visitas con estufa, degustación de tintos y almuerzo al horno de barro.",
   f"{H} #VacacionesDeInvierno #Mendoza", "Carrusel 5 placas.", ocasion="Vacaciones de invierno (Mendoza)")
_d((2025, 8, 5), "R", "Vinos", "La añada 2024 del Reserva ya está en vinotecas",
   "Llegó la añada 2024 del Cuesta Alta Reserva Malbec: un año fresco que se nota en la fruta. Sofía te la presenta.",
   f"{H} #CuestaAltaReserva #NuevaAñada", "Reel 35 s, Sofía en la sala de barricas con la botella nueva.",
   ocasion="Reserva 2024 en vinotecas")
_d((2025, 8, 7), "H", "Vinos", "Unboxing de la nueva añada del Reserva",
   "Story 1: llega la caja a la bodega. Story 2: Sofía abre la primera botella. Story 3: primera copa y nota de cata.", "",
   "3 stories, video.")
_d((2025, 9, 9), "C", "Enoturismo", "Regalá una visita",
   "La visita con degustación ahora se puede regalar: comprás el voucher en la web y la otra persona elige el día. 🎁",
   f"{H} #RegalosConVino", "Carrusel 4 placas con el voucher.", ocasion="Lanzamiento del voucher de regalo")
_d((2025, 9, 16), "P", "Viñedo", "Plantamos 2 hectáreas de Cabernet Franc",
   "Esta semana plantamos 2 hectáreas nuevas de Cabernet Franc en la parcela 6. Su primera cosecha será en 2028.",
   f"{H} #CabernetFranc #Viñedo", "Plantines nuevos con protectores, cordillera de fondo.")
_d((2025, 10, 2), "R", "Enoturismo", "Visitas en inglés y portugués",
   "Desde octubre podés hacer la visita en inglés o en portugués, con reserva previa. Welcome! Bem-vindos! 🌎",
   f"{H} #Enoturismo", "Reel 20 s, Elena saludando en tres idiomas.", ocasion="Visitas en inglés y portugués")
_d((2025, 10, 9), "P", "Enoturismo", "4,8 estrellas: gracias por sus reseñas",
   "Llegamos a 4,8 estrellas con más de 900 reseñas. Gracias a cada persona que se tomó el tiempo de contarnos. ⭐",
   f"{H} #Gracias", "Captura estilizada de reseñas destacadas.")
_d((2025, 10, 16), "R", "Vinos", "La añada 2025 del Rosado de Malbec",
   "Nueva añada del Rosado de Malbec: más pálido, más fresco y con la misma frutilla de siempre. Ya en la tienda online. 🌸",
   f"{H} #Rosado", "Reel 25 s, botella en balde con hielo, terraza de la bodega.")
_d((2025, 10, 22), "C", "Comunidad", "Nuevas vinotecas en CABA",
   "Sumamos 6 vinotecas en Palermo, Colegiales, Caballito y Belgrano. Pasá y preguntá por Cuesta Alta.",
   f"{H} #DóndeComprar #CABA", "Carrusel 4 placas con direcciones.")
_d((2025, 10, 28), "P", "Viñedo", "Malla nueva en la parcela 4",
   "Cubrimos la parcela 4 con malla antigranizo nueva. El año pasado una tormenta se llevó el 15% de esa uva.",
   f"{H} #Granizo", "Malla blanca extendida sobre hileras.")
_d((2025, 10, 30), "P", "Vinos", "Altura Cabernet Franc 2025",
   "Nueva añada del Cabernet Franc: más especiado, con pimiento asado y frutos negros. Ya en la tienda online.",
   f"{H} #CabernetFranc #Añada2025", "Botella sobre mesa de madera con hojas de vid.")
_d((2025, 11, 11), "P", "Enoturismo", "Tours in English",
   "Visiting Mendoza? We offer guided tours in English every day at 11 am. Book through the link in bio. 🇬🇧",
   f"{H} #MendozaWineTours #Enoturismo", "Elena con un grupo de visitantes en la sala de barricas.")
_d((2025, 11, 18), "P", "Vinos", "Reserva en formato magnum",
   "El Reserva Malbec ahora también en magnum: 1,5 litros para mesas largas de fin de año. 🎄",
   f"{H} #Magnum #CuestaAltaReserva", "Magnum junto a botella estándar para comparar tamaño.")
_d((2025, 12, 17), "H", "Comunidad", "Cuenta regresiva: cajas regalo",
   "Story 1: caja Altura. Story 2: caja Reserva y magnum. Story 3: «Último día de envío para Navidad: 19/12».", "",
   "3 stories, gráfica con cuenta regresiva.")
_d((2025, 6, 11), "C", "Enoturismo", "El menú del almuerzo de invierno",
   "Empanadas, cazuela de cordero, Reserva Blend y flan casero. El menú de invierno ya está en la bodega.",
   f"{H} #Enoturismo #Gastronomía", "Carrusel 4 placas, una por paso del menú.", ocasion="Menú de invierno")
_d((2025, 6, 18), "H", "Enoturismo", "El menú de invierno",
   "Story 1: empanadas al horno de barro. Story 2: cazuela de cordero. Story 3: flan casero + link a reservas.", "",
   "3 stories, fotos de platos.")
_d((2025, 7, 16), "H", "Viñedo", "Poda en vivo",
   "Story 1: la cuadrilla arrancando la hilera. Story 2: detalle del corte. Story 3: sticker de pregunta «¿Sabías que…?».", "",
   "3 stories, video.", ocasion="Temporada de poda")
_d((2025, 7, 24), "R", "Viñedo", "Poda: el corte que define la próxima cosecha",
   "Cada corte de hoy decide cuántos racimos va a tener la planta en marzo. Ramón nos explica la poda en 30 segundos. ✂️",
   f"{H} #Poda #Viñedo", "Reel 30 s, Ramón podando con voz en off.")
_d((2025, 9, 13), "H", "Comunidad", "Desde el stand en la Feria Vinos del Oeste",
   "Story 1: el stand 34 armado. Story 2: Sofía sirviendo el Reserva. Story 3: «Hasta el domingo, te esperamos».", "",
   "3 stories en vivo desde la feria.", ocasion="Feria Vinos del Oeste (CABA)")
_d((2025, 9, 24), "H", "Viñedo", "La noche de la helada",
   "Story 1: termómetro a -2 °C. Story 2: calefactores encendidos en la hilera. Story 3: amanecer sin daño.", "",
   "3 stories, video grabado por Ramón con el celular.")
_d((2026, 1, 20), "P", "Viñedo", "Raleo 2026: sacar racimos para mejorar los que quedan",
   "En enero dejamos en el piso algunos racimos a propósito. Menos uva por planta, más concentración para el Reserva.",
   f"{H} #Raleo #Viñedo", "Racimos verdes en el suelo bajo la espaldera.")
_d((2026, 1, 27), "P", "Viñedo", "La parcela de Primer Corte",
   "La parcela 2 madura antes que el resto. De ahí va a salir algo nuevo este marzo. Atentos. 👀",
   f"{H} #Vendimia2026", "Hileras de la parcela 2 con racimos oscuros.")
_d((2026, 2, 10), "P", "Vinos", "Botella más liviana para el Altura",
   "Desde esta añada, Altura viene en una botella 20% más liviana. Menos vidrio, menos camiones, mismo vino. ♻️",
   f"{H} #Sustentabilidad #AlturaMalbec", "Comparación lado a lado de las dos botellas.")
_d((2026, 4, 9), "R", "Enoturismo", "Taller de corte: armá tu propio blend",
   "Nueva experiencia: tres varietales, probetas y una ficha. En el taller de corte armás tu blend y te lo llevás embotellado.",
   f"{H} #Enoturismo #TallerDeCorte", "Reel 40 s, grupo de visitantes en la mesa de corte.", ocasion="Lanzamiento del taller de corte")
_d((2026, 4, 14), "C", "Viñedo", "Balance de la cosecha 2026",
   "Cosecha temprana para Primer Corte, un marzo seco y un malbec con mucha fruta. El resumen de la vendimia 2026.",
   f"{H} #Cosecha2026", "Carrusel 6 placas con fotos de la campaña y datos de cosecha.")
_d((2026, 4, 21), "P", "Comunidad", "Ramón cumple 30 cosechas",
   "Ramón Quiroga llegó a esta finca cuando todavía era de otra familia. Esta fue su cosecha número 30. ¡Gracias, Ramón!",
   f"{H} #EquipoCuestaAlta", "Retrato de Ramón con tijera de cosecha.")
_d((2026, 4, 28), "R", "Comunidad", "Un año contando la bodega por acá",
   "Hace un año empezamos a contar la bodega por acá, todas las semanas. Gracias por cada comentario y cada visita. 🍷",
   f"{H} #Gracias", "Reel 30 s, resumen del año con material de archivo.")
_d((2026, 5, 7), "P", "Enoturismo", "Nuevo menú de pasos",
   "Cinco pasos con productos de la zona y un vino en cada uno. El nuevo menú de Mirta, desde este mes.",
   f"{H} #Enoturismo #Gastronomía", "Plato del menú emplatado, copa de Reserva.")
_d((2026, 5, 14), "P", "Vinos", "Primer Corte: dónde quedan botellas",
   "Quedan botellas numeradas de Primer Corte en la bodega y en estas vinotecas de Mendoza y CABA. Link en la bio.",
   f"{H} #PrimerCorte", "Botella numerada en mano, fondo de vinoteca.")
_d((2026, 5, 19), "P", "Enoturismo", "Taller de corte: nuevas fechas",
   "El taller de corte suma fechas: dos sábados por mes, grupos de hasta 12. Armás tu blend y te lo llevás. 🧪",
   f"{H} #TallerDeCorte #Enoturismo", "Probetas con vino sobre la mesa del taller.")
_d((2026, 5, 28), "P", "Comunidad", "Sofía en la radio",
   "Sofía estuvo en Radio Pedemonte hablando de la cosecha 2026 y de Primer Corte. Te dejamos la nota en la bio. 🎙️",
   f"{H} #Prensa", "Foto de Sofía en el estudio con auriculares.")
_d((2026, 6, 4), "P", "Vinos", "Club Cuesta Alta: cuatro envíos al año",
   "Llega el Club Cuesta Alta: cuatro cajas al año con vinos elegidos por Sofía, una visita para dos y preventas.",
   f"{H} #ClubCuestaAlta", "Caja del club con tarjeta de bienvenida.", ocasion="Lanzamiento del Club Cuesta Alta")
_d((2026, 6, 10), "H", "Comunidad", "Club Cuesta Alta: preguntas",
   "Story 1: ¿qué incluye? Story 2: ¿cada cuánto llega? Story 3: sticker de link para sumarse.", "",
   "3 stories, gráfica.")
_d((2026, 7, 7), "R", "Viñedo", "Cuadrilla de poda: diez personas, 32 hectáreas",
   "Diez personas, 32 hectáreas y un mes y medio. Así es la temporada de poda 2026 en la bodega.", f"{H} #Poda",
   "Reel 30 s, retratos de la cuadrilla con tijeras.")
_d((2026, 7, 13), "C", "Enoturismo", "Vacaciones de invierno 2026: planes en la bodega",
   "Visita familiar con jugo de uva, taller de corte para grandes y almuerzo al horno de barro. Planes para las vacaciones. 👉",
   f"{H} #VacacionesDeInvierno #Mendoza", "Carrusel 5 placas, un plan por placa.", ocasion="Vacaciones de invierno (Mendoza)")
_d((2026, 7, 14), "P", "Vinos", "Reserva Malbec 2025 sale de la barrica",
   "Después de 12 meses en roble, el Reserva Malbec 2025 descansa en botella. Llega a vinotecas en primavera.",
   f"{H} #CuestaAltaReserva #Añada2025", "Sofía tomando muestra con pipeta de una barrica.")
_d((2026, 8, 4), "P", "Viñedo", "Energía solar en la bodega",
   "Instalamos paneles solares en el techo del galpón: van a cubrir el 40% de la energía de la bodega en verano. ☀️",
   f"{H} #Sustentabilidad", "Paneles en el techo del galpón, viñedo debajo.")
_d((2026, 8, 11), "H", "Vinos", "Reserva 2025: la primera botella",
   "Story 1: caja nueva en la mesa de la cava. Story 2: Sofía la descorcha. Story 3: «Vale la espera»: link a la preventa.", "",
   "3 stories, video.")
_d((2026, 8, 20), "P", "Comunidad", "Un pedido de ustedes: vino sin alcohol",
   "Muchos nos preguntan por una opción sin alcohol para conductores. Estamos en eso. Mientras tanto: jugo de uva de la casa.",
   f"{H} #Comunidad", "Copa de jugo de uva con viñedo de fondo.")
_d((2026, 9, 8), "P", "Viñedo", "Colmenas en el borde de la finca",
   "Sumamos 12 colmenas en el borde de la finca, con un apicultor de Agrelo. Más abejas, más flores, más vida. 🐝",
   f"{H} #Biodiversidad", "Colmenas blancas entre jarillas, viñedo de fondo.")
_d((2026, 9, 15), "P", "Vinos", "Altura Malbec 2026 llega a vinotecas",
   "La cosecha 2026 ya está en botella. Altura Malbec 2026: fruta roja, violetas y la marca de un marzo seco.",
   f"{H} #AlturaMalbec #Añada2026", "Botella 2026 sobre gamela de cosecha.", ocasion="Altura Malbec 2026 en vinotecas")
_d((2026, 10, 6), "P", "Vinos", "Altura Malbec en bag-in-box",
   "Para el quincho y los eventos: Altura Malbec en bag-in-box de 3 litros. Dura un mes abierto. Por ahora, solo en la bodega.",
   f"{H} #BagInBox", "Bag-in-box en mesa de quincho con vasos.")
_d((2026, 10, 9), "H", "Enoturismo", "En bici por la ruta del vino",
   "Story 1: las bicis en la tranquera. Story 2: el camino entre viñedos. Story 3: llegada a la bodega y link a reservas.", "",
   "3 stories, video.")
_d((2026, 10, 15), "P", "Enoturismo", "Nueva visita al atardecer",
   "Nueva visita al atardecer: recorrido por el viñedo a las 18.30 y degustación en la terraza con la cordillera de frente. 🌅",
   f"{H} #Enoturismo #Atardecer", "Grupo en la terraza al atardecer.", ocasion="Nueva visita al atardecer")
_d((2026, 10, 21), "P", "Vinos", "Rosado 2026: embotellado y en camino",
   "El Rosado de Malbec 2026 ya está embotellado y sale de la bodega. En noviembre llega a vinotecas. 🌸",
   f"{H} #Rosado #Añada2026", "Línea de embotellado con botellas rosadas.")
_d((2026, 11, 10), "P", "Vinos", "Rosado 2026 llega a vinotecas",
   "Llegó el Rosado de Malbec 2026: pálido, fresco y con pomelo rosado. Ya en vinotecas y en la tienda online.",
   f"{H} #Rosado #Añada2026", "Botella 2026 en balde con hielo, mesa al sol.", ocasion="Rosado 2026 en vinotecas")

# ------------------------------------------------------------------ campaign P-26-02 (billed apart)
_VC = "#ViernesDeCosecha #SubíALaCosecha #CuestaAlta #Vendimia2026"
_M04 = ("Campaña Vendimia 2026 «Viernes de cosecha» (P-26-02) - se factura aparte · Pauta M-04 en Meta Ads: "
        "Gran Mendoza, 25-60 años")
CAMPAIGN = {
    (2026, 2): {"project": "P-26-02", "name": "Vendimia 2026 «Viernes de cosecha»", "rows": [
        dict(fecha=(2026, 2, 23), hora="12:00", f="P", p="Enoturismo", tema="Viernes de cosecha: lanzamiento",
             copy="Este marzo, los viernes se cosecha en Cuesta Alta. Almuerzo con el equipo, recorrido por el viñedo y la "
                  "primera copa de Primer Corte. Cupos en el link de la bio. 🍇", tags=_VC,
             visual="KV «Viernes de cosecha» adaptado a 1080x1350.", resp="bs10", apr="18/02"),
        dict(fecha=(2026, 2, 24), hora="21:00", f="R", p="Viñedo", tema="Manos de cosecha T2 · Ep. 1: la parcela 2",
             copy="Vuelve «Manos de cosecha». Primer capítulo: Ramón nos lleva a la parcela 2, la que madura primero. "
                  "De ahí sale Primer Corte.", tags=_VC, visual="Reel 45 s, jornada de fotos 1 (17/02).", resp="bs13", apr="20/02"),
        dict(fecha=(2026, 2, 26), hora="13:00", f="C", p="Vinos", tema="Primer Corte: qué es y por qué solo existe en marzo",
             copy="Un malbec de cosecha temprana, fresco y frutal, con 2.400 botellas numeradas. Te contamos todo en 5 placas. 👉",
             tags=f"{_VC} #PrimerCorte", visual="Carrusel 5 placas con KV y fotos de la parcela 2.", resp="bs10", apr="20/02"),
        dict(fecha=(2026, 2, 27), hora="11:00", f="H", p="Enoturismo", tema="Reservas abiertas: viernes de cosecha",
             copy="Story 1: KV. Story 2: qué incluye el almuerzo. Story 3: sticker de link a la landing de reservas.", tags="",
             visual="3 stories con KV y capturas de la landing.", resp="bs10", apr="20/02"),
    ]},
    (2026, 3): {"project": "P-26-02", "name": "Vendimia 2026 «Viernes de cosecha»", "rows": [
        dict(fecha=(2026, 3, 2), hora="13:00", f="P", p="Vinos", tema="Primer Corte: preventa en la bodega y en 30 vinotecas",
             copy="Primer Corte ya está en preventa: en la bodega, en la tienda online y en 30 vinotecas de Mendoza y CABA. "
                  "2.400 botellas, ni una más.", tags=f"{_VC} #PrimerCorte",
             visual="Botella numerada con collarín sobre gamela.", resp="bs10", apr="26/02", nota=_M04),
        dict(fecha=(2026, 3, 4), hora="11:00", f="H", p="Enoturismo", tema="Así es un viernes de cosecha",
             copy="Story 1: llegada a las 11. Story 2: cosecha en la hilera con el equipo. Story 3: almuerzo y Primer Corte.",
             tags="", visual="3 stories con fotos de la jornada 2.", resp="bs10", apr="26/02"),
        dict(fecha=(2026, 3, 9), hora="21:00", f="R", p="Viñedo", tema="Manos de cosecha T2 · Ep. 2: la cuadrilla",
             copy="Ep. 2: las manos que cosechan. Muchos vuelven cada marzo desde hace diez años. Esta es su vendimia.",
             tags=_VC, visual="Reel 50 s, entrevistas cortas en la hilera.", resp="bs13", apr="26/02", nota=_M04),
        dict(fecha=(2026, 3, 7), hora="20:30", f="P", p="Fechas", tema="Vendimia 2026: brindamos desde Perdriel",
             copy="Hoy Mendoza celebra la Vendimia y nosotros brindamos desde el viñedo, con la cosecha a mitad de camino. ¡Salud!",
             tags=f"{_VC} #FiestaDeLaVendimia", visual="Brindis del equipo al atardecer entre hileras.", resp="bs10", apr="04/03"),
        dict(fecha=(2026, 3, 11), hora="18:00", f="C", p="Maridaje", tema="El menú del almuerzo de cosecha",
             copy="Empanadas al horno de barro, chivito a la llama y peras al malbec. El menú de Mirta para los viernes de cosecha. 👉",
             tags=_VC, visual="Carrusel 5 placas, un paso por placa.", resp="bs10", apr="04/03"),
        dict(fecha=(2026, 3, 19), hora="21:00", f="R", p="Vinos", tema="Manos de cosecha T2 · Ep. 3: la primera fermentación",
             copy="Ep. 3: Sofía y el primer tanque de Primer Corte. Lo que pasa adentro en los diez días que siguen a la cosecha.",
             tags=_VC, visual="Reel 45 s en la sala de tanques.", resp="bs13", apr="11/03"),
        dict(fecha=(2026, 3, 18), hora="13:00", f="P", p="Enoturismo", tema="Mendoza, este viernes te esperamos",
             copy="Estás a 25 minutos. Este viernes, almuerzo de cosecha en Perdriel con el equipo de la bodega. Quedan cupos.",
             tags=_VC, visual="KV con mapa de Gran Mendoza a la bodega.", resp="bs10", apr="11/03", nota=_M04),
        dict(fecha=(2026, 3, 20), hora="11:00", f="H", p="Enoturismo", tema="Viernes de cosecha en vivo",
             copy="Story 1: la mesa larga en el viñedo. Story 2: video del brindis. Story 3: sticker «Reservá el 27/3».",
             tags="", visual="3 stories en vivo desde la bodega.", resp="bs12", apr="18/03"),
        dict(fecha=(2026, 3, 26), hora="21:00", f="R", p="Vinos", tema="Manos de cosecha T2 · Ep. 4: Primer Corte en botella",
             copy="Último capítulo: Primer Corte llega a la botella, una por una, numerada a mano. Gracias por cosechar con nosotros.",
             tags=f"{_VC} #PrimerCorte", visual="Reel 50 s, línea de embotellado y numerado.", resp="bs13", apr="20/03"),
        dict(fecha=(2026, 3, 30), hora="13:00", f="P", p="Comunidad", tema="Gracias por cosechar con nosotros",
             copy="Cuatro viernes, una vendimia y Primer Corte en la mesa. Gracias a cada persona que subió a la cosecha. 🍇",
             tags=_VC, visual="Mosaico de fotos de los cuatro viernes.", resp="bs10", apr="27/03"),
    ]},
}

# ------------------------------------------------------------------ client comments (generic, fit any piece)
COMMENTS = [
    "Ramiro: Ok. Sumemos el link de la tienda en el copy.",
    "Ramiro: Aprobado. Cambiar «vino» por «malbec» en la primera línea.",
    "Ramiro: Me gusta. ¿Podemos usar una foto de la sesión de octubre?",
    "Ramiro: Aprobado, pero sin precio: cambia la semana que viene.",
    "Ramiro: Ojo con el hashtag, es #CuestaAltaReserva todo junto.",
    "Ramiro: Va. Etiqueten a la vinoteca si la nombran.",
    "Ramiro: Bajemos un poco el tono, que suene menos a promo.",
    "Ramiro: Aprobado. Que salga a la tarde, a la mañana no lo ve nadie.",
    "Ramiro: Perfecto. Agregar «Beber con moderación» en la placa final.",
    "Ramiro: Lo pasaría a la semana siguiente, esta semana sale la nota en el diario.",
    "Ramiro: Cambiar la foto: en esa la etiqueta es la vieja.",
    "Ramiro: Ok, pero chequeen el precio con Elena antes de publicar.",
    "Ramiro: Me encanta. Que el texto de la placa sea más grande.",
    "Ramiro: Aprobado sin cambios.",
    "Ramiro: Usen la botella con la añada nueva.",
    "Ramiro: Sí, pero sin la palabra «exclusivo», que no nos gusta.",
    "Sofía: Corregir: son 12 meses en barrica, no 14.",
    "Sofía: El Chardonnay se sirve a 8-10 °C, ajustar el dato.",
    "Sofía: Ok desde enología.",
    "Sofía: Mejor «notas de frutos rojos» que «gusto a frutilla».",
    "Sofía: Cuidado con «sin sulfitos»: todos los vinos tienen. Sacar esa frase.",
    "Sofía: Puedo grabar el audio el martes a la tarde.",
    "Sofía: En esta añada el blend es 65/20/15, actualizar porcentajes.",
    "Elena: Los horarios de visita son 11, 13 y 16, revisar.",
    "Elena: Agregar que hay que reservar con 48 h de anticipación.",
    "Elena: El almuerzo del sábado está casi lleno, mejor empujar el domingo.",
    "Elena: Ok. Aclarar que la visita en inglés es solo a las 11.",
    "Elena: Sumen el WhatsApp de reservas, que es lo que más usa la gente.",
    "Elena: Aprobado. Mirta pidió que no se vea la cocina por dentro.",
    "Elena: Los grupos de más de 10 reservan por mail, aclararlo.",
    "Ramiro: Pregunta de Ramón: la foto de la poda es de otra finca, ¿hay una nuestra?",
]

FECHAS = {}

# ------------------------------------------------------------------ monthly report (Apr 2025 - Oct 2026)
REPORT = {
    "redes_txt": "Instagram, Facebook y TikTok",
    "status_txt": "Status semanal con Ramiro por videollamada.",
    "der_range": (8, 16),
    "extra_short_first": "reel extra de Vendimia, por la adenda del 15/01",
    "extra_short": "reel extra de Vendimia (adenda del 15/01)",
    "extra_txt": "Incluye 1 reel extra de Vendimia (adenda 1 del 15/01, sin cambio de abono)",
    "extra_note_first": "El reel extra de Vendimia ({fechas_extra}) se suma por la adenda 1 del 15/01: uno por mes en febrero y "
                        "marzo, sin cambio de abono. El reel «Manos de cosecha» es de la campaña Vendimia 2026 (P-26-02, fuera "
                        "del abono).",
    "extra_note": "Reel extra de Vendimia ({fechas_extra}): segundo y último mes de la adenda 1 del 15/01. Los reels «Manos de "
                  "cosecha» son de la campaña Vendimia 2026 (P-26-02, fuera del abono).",
    "atencion": [("Reservas y visitas", 0.34), ("Dónde comprar / tienda online", 0.22), ("Envíos y pedidos", 0.14),
                 ("Consultas sobre vinos", 0.13), ("Precios y promociones", 0.10), ("Otros (empleo, proveedores)", 0.07)],
    "derivados_title": "Derivados a Enoturismo y tienda online",
    "why": {"Vinos": "Las piezas que responden dudas concretas (temperatura, guarda, añadas) se guardan más que la foto de "
                     "producto sola.",
            "Viñedo": "El viñedo es lo que nadie más puede mostrar: las piezas con el equipo trabajando generan comentarios y "
                      "compartidos.",
            "Maridaje": "Los maridajes con comidas de todos los días se guardan y se comparten por mensaje más que los de alta "
                        "cocina.",
            "Enoturismo": "Las piezas con horarios, menús y link a reservas son las que más mensajes y clics generan.",
            "Comunidad": "Las preguntas abiertas y las caras del equipo generan conversación: conviene sumar una por semana.",
            "Fechas": "Las fechas con un plan concreto en la bodega funcionan; las institucionales suman comentarios pero "
                      "menos alcance."},
    "lect": {"Reel": "Los reels con alguien del equipo retienen más que los de paisaje.",
             "Carrusel": "Las guías y tablas se guardan y siguen sumando alcance días después.",
             "Post": "Una comida reconocible o una pregunta directa suman comentarios.",
             "Historias": "Las encuestas y el link a reservas generan respuestas y clics."},
    "community_pool": ["Instagram sigue creciendo parejo y TikTok, con menos seguidores, es la red que más crece en proporción. "
                       "Facebook se mantiene estable y concentra las consultas de visitas."],
    "derivados_pool": ["{der} consultas derivadas con el protocolo acordado: {a} a la tienda online por pedidos, 1 a Ramiro por "
                       "una consulta comercial y {b} a Enoturismo por reservas."],
    "learn_pool": [("El equipo vende", "Las piezas con Sofía, Ramón o Elena tienen más comentarios que las de producto solo."),
                   ("Reservas por mensaje", "Muchas reservas llegan por mensaje directo: el link en historias acorta el camino.")],
    "needs_pool": ["Aprobación de la grilla del mes próximo.", "Fotos nuevas de producto y del viñedo."],
    "months": {
        (2025, 4): {
            "community": "Primer mes del abono. Instagram llegó con el envión de «Subí a la cosecha» y siguió creciendo en "
                         "abril; TikTok, con pocos seguidores todavía, es la red que más crece en proporción. Facebook es "
                         "estable y concentra las consultas de visitas.",
            "derivados": "{der} consultas derivadas con el protocolo acordado en el arranque: {a} a la tienda online por "
                         "pedidos, 1 a Elena por un grupo de 25 personas y {b} a Enoturismo por reservas de almuerzo fuera de "
                         "la landing.",
            "learn": [("Malbec Day, la pieza del mes", "El reel del 17/4 en el viñedo fue de lo más visto del mes. Las piezas con "
                       "el equipo y el viñedo de fondo funcionan mejor que las fotos de producto solas: vamos a sumar una por "
                       "semana."),
                      ("Las reservas llegan por mensaje", "Un tercio de los mensajes directos fueron pedidos de reserva. "
                       "Proponemos un sticker de link a la landing en todas las historias de Enoturismo y una respuesta "
                       "guardada con los horarios.")],
            "next": ["Día del Trabajador (1/5): homenaje a la cuadrilla de cosecha 2025.",
                     "Hot Sale (12 al 14/5): post de promo de la tienda online.",
                     "25 de Mayo: locro en la bodega. El 20/5, post por los 20 mil seguidores con sorteo de una visita.",
                     "Carrusel con el balance de la cosecha 2025, con datos de Sofía.",
                     "Grilla de mayo enviada para aprobación; faltan los precios del Hot Sale."],
            "needs": ["Precios y descuentos del Hot Sale.", "Datos de la cosecha 2025 para el carrusel (Sofía).",
                      "Bases del sorteo de la visita para dos."],
        },
        (2025, 5): {
            "community": "Instagram pasó los 20 mil seguidores el 20/5 y el sorteo de la visita aportó casi la mitad del "
                         "crecimiento del mes. TikTok sigue en alza con los reels de viñedo. Facebook no crece, pero es donde "
                         "más se compartieron las promos del Hot Sale.",
            "derivados": "{der} casos derivados: {a} a la tienda online por pedidos del Hot Sale con demora de despacho, 1 a "
                         "Ramiro por un distribuidor de Córdoba y {b} a Enoturismo por reservas de grupos y almuerzos.",
            "learn": [("Sorteos: sí, pero pocos", "El sorteo trajo seguidores, pero bajó la tasa de interacción de las dos "
                       "semanas siguientes. Proponemos no más de dos sorteos por año, y siempre con una visita, no con "
                       "producto."),
                      ("Hot Sale: la caja de 6 vende", "Las consultas del Hot Sale fueron casi todas por cajas de 6. Para el "
                       "CyberMonday conviene comunicar las cajas con su precio final y no el porcentaje de descuento.")],
            "next": ["Envíos a todo el país desde la tienda online: post y stories de lanzamiento.",
                     "Día del Padre (15/6): carrusel de regalos el 9/6 y post el domingo.",
                     "Día Internacional del Rosado (27/6), aunque sea invierno.",
                     "Menú de invierno de la bodega: carrusel y stories.",
                     "Sesión de fotos de producto de la línea Altura, a coordinar."],
            "needs": ["Fecha de lanzamiento de los envíos nacionales y costos por zona.", "Precios de las cajas del Día del Padre.",
                      "Fotos del menú de invierno (Mirta)."],
        },
        (2025, 6): {
            "community": "Junio fue el mes de la tienda online: los envíos a todo el país trajeron seguidores de fuera de "
                         "Mendoza y CABA. Instagram crece parejo; TikTok desacelera con menos reels de viñedo en invierno.",
            "derivados": "{der} consultas derivadas: {a} a la tienda online por costos de envío a provincias, 1 a Elena por una "
                         "visita en silla de ruedas y {b} a Enoturismo por reservas del fin de semana largo.",
            "learn": [("Envíos: la pregunta del mes", "Desde el lanzamiento, una de cada cuatro consultas fue por envíos. "
                       "Sumamos una respuesta guardada con plazos por provincia y un destacado en el perfil."),
                      ("El invierno también vende visitas", "Las historias del menú de invierno tuvieron más toques en el link "
                       "que las de verano. En julio sostenemos una historia de Enoturismo por semana.")],
            "next": ["9 de Julio: empanadas y pastelitos en la bodega.", "Día del Amigo (20/7): post para etiquetar.",
                     "Vacaciones de invierno: visita familiar y escapadas, en carrusel y post.",
                     "Poda: stories en vivo con la cuadrilla.", "Status con Ramiro el 22/7."],
            "needs": ["Horarios de vacaciones de invierno.", "Fotos de la poda tomadas por Ramón.",
                      "Confirmar si la visita familiar tiene precio especial."],
        },
        (2025, 7): {
            "community": "Julio se movió con las vacaciones de invierno: el carrusel de escapadas fue el más guardado del mes. "
                         "Instagram crece; Facebook gana algo con el público familiar y TikTok repunta con la poda.",
            "derivados": "{der} consultas derivadas: {a} a Enoturismo por la visita familiar de vacaciones, 1 a la tienda "
                         "online por un envío a Neuquén demorado y {b} a Elena por reservas de grupos y cumpleaños.",
            "learn": [("La poda interesa", "Los contenidos de poda tuvieron más comentarios que los de producto. La gente "
                       "pregunta por qué se corta y cuánto: conviene un carrusel explicativo el próximo invierno."),
                      ("Respuestas más rápidas", "Con la respuesta guardada de horarios bajó el tiempo de respuesta. En el "
                       "status del 22/7 acordamos que Elena confirme en el día las reservas de grupos.")],
            "next": ["Llega la añada 2024 del Reserva a vinotecas: reel y unboxing en stories.",
                     "Día del Niño (17/8): visita para los más chicos.", "Día del Cabernet Sauvignon (28/8).",
                     "Fin de la poda: post de agradecimiento a la cuadrilla.",
                     "Destacado «Dónde comprar» con la lista de vinotecas actualizada."],
            "needs": ["Fecha de llegada del Reserva 2024 a vinotecas.", "Listado de vinotecas actualizado.",
                      "Fotos de la nueva añada."],
        },
        (2025, 8): {
            "community": "La llegada del Reserva 2024 movió Instagram y la tienda online. TikTok sostiene el crecimiento con "
                         "poco volumen. Facebook se mantiene y es donde más se comparten los posts de fechas.",
            "derivados": "{der} casos derivados: {a} a la tienda online por stock del Reserva 2024, 1 a Ramiro por una "
                         "vinoteca de Rosario que quiere la línea y {b} a Enoturismo por reservas del Día del Niño.",
            "learn": [("Lanzamientos con la enóloga", "El unboxing de Sofía fue el set de historias más visto del mes. Cuando "
                       "presenta ella hay más respuestas que con la botella sola."),
                      ("Vinotecas: el destacado funciona", "El destacado «Dónde comprar» fue de lo más visitado del perfil. "
                       "Hay que actualizarlo cada vez que se suma una vinoteca.")],
            "next": ["Feria Vinos del Oeste en Palermo (12 al 14/9): invitación y stories desde el stand.",
                     "Primavera (21/9) y Día Mundial del Turismo (27/9).", "Plantación de 2 hectáreas de Cabernet Franc.",
                     "Brotación y heladas: stories desde el viñedo.", "Regalá una visita: voucher en la web."],
            "needs": ["Número de stand y horarios de la feria.", "Fotos de la plantación (Ramón).", "Link del voucher de regalo."],
        },
        (2025, 9): {
            "community": "La feria de Palermo trajo seguidores de CABA: Instagram tuvo su mejor mes desde abril. TikTok "
                         "sigue con la brotación y las noches de helada. Facebook, estable.",
            "derivados": "{der} consultas derivadas: {a} a la tienda online por compras después de la feria, 1 a Ramiro por "
                         "una cadena de restaurantes y {b} a Enoturismo por el voucher de regalo.",
            "learn": [("La feria se cuenta en vivo", "Las historias desde el stand tuvieron el doble de respuestas que un set "
                       "promedio. Para la próxima feria conviene planificar tres sets por día."),
                      ("Helada: contenido real", "La noche de la helada, grabada con el celular de Ramón, fue de lo más "
                       "compartido. Lo espontáneo del viñedo funciona: pedimos que nos avisen cuando pase algo así.")],
            "next": ["Arrancan las visitas en inglés y portugués: reel y stories bilingües.",
                     "Día de la Madre (19/10): carrusel de regalos el 13/10 y post el domingo.",
                     "Altura Cabernet Franc 2025, nueva añada.", "Nuevas vinotecas en CABA: carrusel con direcciones.",
                     "Malla antigranizo nueva en la parcela 4."],
            "needs": ["Textos en inglés y portugués revisados por Elena.", "Direcciones de las vinotecas nuevas de CABA.",
                      "Precios de los regalos del Día de la Madre."],
        },
        (2025, 10): {
            "community": "Octubre sumó público de afuera: las visitas en inglés trajeron seguidores de Chile, Brasil y Estados "
                         "Unidos. Instagram crece, TikTok mantiene su ritmo y Facebook suma con el Día de la Madre.",
            "derivados": "{der} consultas derivadas: {a} a Enoturismo por visitas en inglés y portugués, 1 a la tienda online "
                         "por un regalo del Día de la Madre que llegó tarde y {b} a Elena por grupos de agencias de turismo.",
            "learn": [("El público de afuera pregunta distinto", "Las consultas en inglés son por traslados y horarios, no por "
                       "vinos. Proponemos un destacado bilingüe con cómo llegar y una respuesta guardada en inglés."),
                      ("Las reseñas suman confianza", "El post de las 4,8 estrellas tuvo muchos comentarios de visitantes. "
                       "Vale repetirlo una vez por año con reseñas nuevas.")],
            "next": ["CyberMonday (3 al 5/11): caja mixta con descuento y envío gratis en cajas de 6.",
                     "Día Nacional del Vino (24/11): reel con el equipo.", "Reserva en magnum para las fiestas.",
                     "Primeros racimos y floración en el viñedo.", "Tours in English: post para turistas."],
            "needs": ["Descuentos del CyberMonday.", "Fotos del magnum.", "Confirmar si la bodega abre el 24/11."],
        },
        (2025, 11): {
            "community": "El CyberMonday y el Día del Vino empujaron Instagram y la tienda online. TikTok creció con el reel "
                         "del 24/11. En Facebook, las promociones son lo que más se comparte.",
            "derivados": "{der} casos derivados: {a} a la tienda online por pedidos del CyberMonday, 1 a Ramiro por un pedido "
                         "corporativo de 60 cajas y {b} a Enoturismo por almuerzos de fin de año de empresas.",
            "learn": [("Promos claras, menos dudas", "Comunicar la caja con su precio final, y no el porcentaje, bajó las "
                       "consultas de precio del CyberMonday frente al Hot Sale."),
                      ("Pedidos de empresas", "Llegaron varios pedidos corporativos por mensaje. Proponemos un mail "
                       "específico para derivarlos y, el año que viene, un carrusel de regalos empresariales en noviembre.")],
            "next": ["Día del Cabernet Franc (4/12).", "Guía de cajas para las fiestas (15/12), con último envío el 19/12.",
                     "Navidad (24/12) y brindis de fin de año (31/12).", "Mesa navideña: maridajes en carrusel y stories.",
                     "Status con Ramiro el 11/12."],
            "needs": ["Último día de envío para Navidad.", "Horarios de la bodega en las fiestas.", "Fotos de las cajas de regalo."],
        },
        (2025, 12): {
            "community": "Diciembre cerró el año con el pico de la tienda online. Instagram creció con las guías de regalo y "
                         "TikTok con los reels de fin de año. Facebook, estable, sigue siendo la red de las fechas.",
            "derivados": "{der} consultas derivadas: {a} a la tienda online por envíos de Navidad, 1 a Elena por una reserva "
                         "de 30 personas para el 31 y {b} a Enoturismo por horarios de las fiestas y almuerzos de enero.",
            "learn": [("Las guías de regalo se guardan", "La guía de cajas fue la pieza más guardada del mes. Ya funcionó en el "
                       "Día del Padre y en el de la Madre: la sumamos también al Día del Amigo."),
                      ("Fin de año: menos es más", "Las dos últimas semanas el alcance por pieza fue más alto con menos "
                       "publicaciones. En diciembre conviene concentrar en fechas y regalos.")],
            "next": ["Enero: la bodega abre todos los días; post y stories de horarios.",
                     "Reunión de brief de la Vendimia 2026 en la bodega (8/1).", "Envero y raleo: contenidos del viñedo.",
                     "Avance de la parcela 2, de donde sale algo nuevo en marzo.", "Grilla de febrero pensada junto con la campaña."],
            "needs": ["Confirmar la reunión del 8/1 y quiénes van.", "Fotos de enero del viñedo.", "Horarios de enero."],
        },
        (2026, 1): {
            "community": "Enero, temporada alta: Instagram creció con los visitantes de verano y TikTok con los reels de "
                         "envero. Facebook se mantiene. Muchas consultas por horarios de domingo.",
            "derivados": "{der} consultas derivadas: {a} a Enoturismo por visitas de domingo, 1 a la tienda online por un envío "
                         "roto en tránsito y {b} a Elena por grupos de turistas brasileños.",
            "learn": [("El viñedo en verano", "Envero y raleo funcionaron mejor de lo esperado: la gente quiere ver el cambio "
                       "de color. En febrero sumamos el muestreo antes de cosechar."),
                      ("La Vendimia desde el abono", "En el brief del 8/1 acordamos que el abono acompañe la campaña sin "
                       "repetir temas: el abono cuenta el viñedo y la campaña, los viernes de cosecha.")],
            "next": ["San Valentín (14/2) con Rosado.",
                     "Desde febrero, un reel extra de Vendimia por mes (adenda del 15/1, sin cambio de abono).",
                     "Campaña «Viernes de cosecha» al aire desde el 23/2 (proyecto aparte): lanzamiento, primer reel y "
                     "reservas.", "Muestreo de uvas antes de cosechar.", "Botella más liviana del Altura."],
            "needs": ["Aprobación del KV de la campaña (hasta el 9/2).", "Fechas de las jornadas de fotos en Perdriel.",
                      "Datos de la botella nueva del Altura."],
        },
        (2026, 2): {
            "community": "Febrero arrancó la Vendimia: desde el 23/2 la campaña «Viernes de cosecha» suma alcance en Mendoza. "
                         "Instagram tuvo su mejor mes del año y TikTok creció con los reels de cosecha. Facebook, estable.",
            "derivados": "{der} consultas derivadas: {a} a Enoturismo por cupos de los viernes de cosecha, 1 a la tienda online "
                         "por la preventa de Primer Corte y {b} a Elena por almuerzos de grupos en marzo.",
            "learn": [("La campaña ordena el mes", "Con la campaña al aire, las piezas del abono sobre el viñedo tuvieron más "
                       "alcance que en enero. Abono y campaña se potencian si no compiten el mismo día."),
                      ("Primer Corte genera intriga", "El post de la parcela 2 tuvo muchos «¿qué es?» en comentarios. "
                       "Respondimos con la consigna de esperar al lanzamiento; la preventa ya tiene consultas.")],
            "next": ["Viernes de cosecha 6, 13, 20 y 27/3: stories en vivo y reels «Manos de cosecha» (campaña).",
                     "Vendimia (7/3) y Día de la Mujer (8/3).", "Pauta en Gran Mendoza (M-04) desde el 2/3.",
                     "Segundo reel extra de Vendimia del abono (adenda).", "El 24/3 no se publica."],
            "needs": ["Cupos actualizados de los almuerzos cada lunes.",
                      "Respuesta a la propuesta de renovación abr 26-mar 27 (enviada el 27/2).",
                      "Fotos de la cosecha de Primer Corte."],
        },
        (2026, 3): {
            "community": "Marzo fue el mes más grande del abono: Vendimia, campaña y pauta M-04 en Gran Mendoza. Instagram "
                         "creció como nunca y la mayoría de los nuevos seguidores son de Mendoza. TikTok sumó con «Manos de "
                         "cosecha».",
            "derivados": "{der} consultas derivadas: {a} a Enoturismo por cupos de los viernes, 1 a la tienda online por un "
                         "envío de Primer Corte a Rosario y {b} a Elena por reservas de grupos para abril.",
            "learn": [("Mendoza responde a la pauta", "Con la pauta en Gran Mendoza (M-04), las consultas desde la ciudad se "
                       "duplicaron frente a febrero. El público local pregunta por los viernes, no por los fines de semana."),
                      ("Los reels de cosecha se ven enteros", "Con {n_reel} reels el promedio fue de {reel_avg} reproducciones "
                       "({reel_delta} vs. {mes_ant}). Los capítulos con una persona del equipo retienen más que los de "
                       "paisaje.")],
            "next": ["Desde abril, 5 reels por mes (renovación 2026-27, firmada el 30/3).",
                     "Pascua (5/4) con Primer Corte; el 2/4 no se publica.",
                     "Día Mundial del Malbec (17/4): reel con Primer Corte.",
                     "Balance de la cosecha 2026 con Sofía y las 30 cosechas de Ramón.",
                     "Taller de corte: arranca la nueva experiencia."],
            "needs": ["Datos de ventas de Primer Corte para el reporte de abril.", "Fotos del taller de corte.",
                      "Datos de la cosecha 2026 (Sofía)."],
        },
        (2026, 4): {
            "community": "Primer mes de la renovación, con cinco reels. Instagram sigue creciendo después de la Vendimia, "
                         "aunque a menor ritmo que en marzo. TikTok gana con el reel del Malbec Day. Facebook, estable.",
            "derivados": "{der} consultas derivadas: {a} a la tienda online por stock de Primer Corte, 1 a Ramiro por una "
                         "vinoteca de Córdoba que quiere la línea y {b} a Enoturismo por el taller de corte.",
            "learn": [("Cinco reels, mismo rendimiento", "Con {n_reel} reels el promedio fue de {reel_avg} reproducciones "
                       "({reel_delta} vs. {mes_ant}). El quinto reel no le quitó alcance a los otros: lo sostenemos."),
                      ("Primer Corte, después de marzo", "Las consultas por Primer Corte siguieron en abril. En mayo conviene "
                       "un post de dónde quedan botellas, con las vinotecas que todavía tienen stock.")],
            "next": ["Día del Trabajador (1/5): la cuadrilla de cosecha 2026.", "Hot Sale (11 al 13/5) en la tienda online.",
                     "25 de Mayo: pastelitos y tinto.", "Nuevo menú de pasos de Mirta y nuevas fechas del taller de corte.",
                     "Sofía en Radio Pedemonte: nota sobre la cosecha 2026."],
            "needs": ["Precios del Hot Sale.", "Fotos del menú de pasos.", "Link de la nota de Radio Pedemonte."],
        },
        (2026, 5): {
            "community": "Mayo sostuvo el crecimiento con el Hot Sale y el otoño en el viñedo. Instagram crece parejo y TikTok "
                         "se apoya en los reels de hojas de otoño. Facebook sigue siendo la red de las promociones.",
            "derivados": "{der} consultas derivadas: {a} a la tienda online por pedidos del Hot Sale, 1 a Elena por un evento "
                         "de empresa de 40 personas y {b} a Enoturismo por el menú de pasos y el taller de corte.",
            "learn": [("El otoño es temporada", "Las piezas de temporada (menú de pasos, compost, tintos para el frío) tuvieron "
                       "más guardados que las de producto. En otoño conviene más Enoturismo y menos Vinos."),
                      ("Hot Sale: segundo año", "Con lo aprendido en 2025 comunicamos cajas y precio final, y bajaron las "
                       "consultas de precio. Lo más preguntado fue el envío gratis desde 6 botellas.")],
            "next": ["Lanzamiento del Club Cuesta Alta: post, stories de preguntas y destacado.",
                     "Día del Padre (21/6): carrusel de regalos el 15/6 y post el domingo.",
                     "Día Internacional del Rosado (26/6).", "Maridajes de invierno: guisos de olla y tintos para el frío.",
                     "Viñedo en invierno: espalderas en blanco y negro."],
            "needs": ["Condiciones y precio del Club Cuesta Alta.", "Fotos de la caja del Club.",
                      "Precios de los regalos del Día del Padre."],
        },
        (2026, 6): {
            "community": "El lanzamiento del Club Cuesta Alta trajo consultas y seguidores nuevos de CABA. Instagram sigue "
                         "creciendo; TikTok se frena un poco en invierno. Facebook, estable.",
            "derivados": "{der} consultas derivadas: {a} a la tienda online por altas en el Club, 1 a Ramiro por una consulta "
                         "de prensa y {b} a Enoturismo por almuerzos del Día del Padre y de vacaciones.",
            "learn": [("El Club se explica en historias", "El set de preguntas del Club tuvo más toques en el link que el post "
                       "de lanzamiento. Conviene repetirlo cada mes con una pregunta distinta."),
                      ("Regalos que son experiencias", "En el carrusel del Día del Padre, el taller de corte para dos fue la "
                       "opción más consultada, por encima de las cajas.")],
            "next": ["9 de Julio con fin de semana largo: horarios especiales.",
                     "Día del Amigo (20/7): reel de humor con el equipo.",
                     "Vacaciones de invierno: visita familiar y escapadas.", "Poda: reel con la cuadrilla 2026.",
                     "Status con Ramiro el 6/7."],
            "needs": ["Horarios de vacaciones y del fin de semana largo.", "Fotos de la poda.",
                      "Fecha de salida del Reserva 2025 de barrica."],
        },
        (2026, 7): {
            "community": "Julio fue de vacaciones y poda: el reel del Día del Amigo fue el más compartido del mes. Instagram "
                         "sigue creciendo, TikTok repunta con el humor y Facebook suma con las visitas familiares.",
            "derivados": "{der} consultas derivadas: {a} a Enoturismo por visitas de vacaciones, 1 a la tienda online por un "
                         "cambio de dirección de un envío del Club y {b} a Elena por grupos y cumpleaños.",
            "learn": [("El humor también es marca", "El reel del Día del Amigo tuvo más compartidos que cualquier otro del año. "
                       "Podemos sumar uno de humor cada dos meses sin perder el tono de la bodega."),
                      ("Vacaciones: planes concretos", "El carrusel de planes de vacaciones fue el más guardado del mes y "
                       "coincidió con más reservas por la landing. Repetimos el formato en septiembre para la primavera.")],
            "next": ["Día del Niño (16/8) en la bodega.",
                     "Día del Cabernet Sauvignon (27/8): vertical en la degustación premium.",
                     "Reserva 2025: primera botella y preventa.",
                     "Pregunta de la comunidad: vino sin alcohol (respondemos con el jugo de uva).",
                     "Energía solar en la bodega."],
            "needs": ["Precio de preventa del Reserva 2025.", "Fotos de los paneles solares.",
                      "Confirmar con Sofía la vertical del 27/8."],
        },
        (2026, 8): {
            "community": "Agosto se movió con la preventa del Reserva 2025 y el Día del Niño. Instagram crece, TikTok mantiene "
                         "el ritmo y Facebook es donde más se compartió la vertical de Cabernet Sauvignon.",
            "derivados": "{der} consultas derivadas: {a} a la tienda online por la preventa del Reserva 2025, 1 a Ramiro por "
                         "una distribuidora de Salta y {b} a Enoturismo por la degustación premium.",
            "learn": [("Preventas en historias", "La primera botella del Reserva 2025 en historias llevó más clics a la tienda "
                       "que el post. Para lanzamientos: historias primero, post después."),
                      ("La comunidad pide sin alcohol", "El post sobre vino sin alcohol tuvo muchos comentarios a favor. Se "
                       "lo pasamos a Ramiro como dato para el área comercial.")],
            "next": ["Primavera (21/9): carrusel de cinco planes en la bodega.", "Día Mundial del Turismo (27/9).",
                     "Colmenas en el borde de la finca.", "Altura Malbec 2026 llega a vinotecas.",
                     "Asado de primavera: vacío y Cabernet Franc (reel)."],
            "needs": ["Fotos de las colmenas.", "Ficha técnica del Altura Malbec 2026.", "Cupos del picnic de primavera."],
        },
        (2026, 9): {
            "community": "Septiembre fue de primavera y añadas nuevas: el Altura 2026 y las colmenas tuvieron muy buena "
                         "respuesta. Instagram crece parejo y TikTok suma con la brotación. Facebook, estable.",
            "derivados": "{der} consultas derivadas: {a} a Enoturismo por picnics y bicicletas, 1 a la tienda online por un "
                         "envío del Club que llegó incompleto y {b} a Elena por visitas en inglés de agencias.",
            "learn": [("Sustentabilidad con datos", "Las colmenas y los paneles solares tuvieron más comentarios cuando el post "
                       "traía un número concreto. Seguimos con datos simples en cada pieza de este tema."),
                      ("Primavera, temporada de planes", "El carrusel de cinco planes fue el más guardado del mes. Funciona "
                       "como guía: lo actualizamos en marzo para el otoño.")],
            "next": ["Día de la Madre (18/10): carrusel de regalos el 13/10 y post el domingo.",
                     "Bag-in-box de Altura Malbec, solo en la bodega.", "Nueva visita al atardecer y bici por la ruta del vino (stories).",
                     "Rosado 2026, embotellado y en camino.", "Status con Ramiro el 26/10."],
            "needs": ["Precio del bag-in-box.", "Fotos de los regalos del Día de la Madre.",
                      "Fecha de llegada del Rosado 2026 a vinotecas."],
        },
        (2026, 10): {
            "community": "Octubre cerró con el Día de la Madre y el bag-in-box como novedades. Instagram crece parejo y TikTok "
                         "mantiene su ritmo. Facebook suma con los regalos del Día de la Madre.",
            "derivados": "{der} consultas derivadas: {a} a la tienda online por regalos del Día de la Madre, 1 a Ramiro por el "
                         "bag-in-box para eventos y {b} a Enoturismo por almuerzos de fin de año de empresas.",
            "learn": [("Experiencias para regalar", "Igual que en el Día del Padre, la visita y el picnic para dos fueron más "
                       "consultados que las cajas. Para fin de año vamos a destacar las experiencias."),
                      ("El bag-in-box genera preguntas", "Muchos preguntaron si se puede comprar online. Si la bodega lo suma "
                       "a la tienda, lo comunicamos en noviembre con el CyberMonday.")],
            "next": ["CyberMonday (2 al 4/11): Reserva, Altura y bag-in-box con envío gratis.",
                     "Día Nacional del Vino (24/11): reel con las manos del año.", "Rosado 2026 llega a vinotecas.",
                     "Primeros racimos en el viñedo.", "Grilla de diciembre con fiestas y último día de envío."],
            "needs": ["Descuentos del CyberMonday.", "Confirmar si el bag-in-box se vende en la tienda online.",
                      "Último día de envío de diciembre."],
        },
    },
}
