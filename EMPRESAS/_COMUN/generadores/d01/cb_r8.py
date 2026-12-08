"""Content bank - Fundación Puentes Verdes (R8). CT-R8-2025 and CT-R8-2026: institutional communication at the social rate
(50% off), 8 pieces a month (4 posts, 2 carousels, 2 sets of stories) on Instagram and Facebook, no report. See cli_banks
for the API.

The foundation (fictional facts used across the bank): environmental NGO founded in April 2011 in CABA (15 years in April
2026), director Carmen Lozano, communication coordinator Inés Saravia. Programs: Huertas de Barrio (community gardens in
Lugano, Soldati, Pompeya and Barracas: 20 in 2025, 23 in 2026), Escuelas Verdes (school gardens and environmental
workshops: 48 schools in 2025, 60 in 2026), Arroyo Vivo (native reforestation on the banks of the arroyo Las Piedras,
5.000 trees between 2025 and 2026, with 4 community nurseries), Reciclá en tu Barrio (ecopuntos run with the recyclers'
cooperative Nuevo Ciclo: 10 in 2025, 12 in 2026). About 900 volunteers, monthly donors («Socios Verdes») and companies
that do corporate volunteering («Empresas Amigas»).
"""
import datetime as dt

CFG = {
    "grilla_name": "Puentes Verdes - grilla {mes} {y}",
    "redes_txt": "Instagram, Facebook",
    "short": "la Fundación",
    "nets": {"Carrusel": "IG + FB", "Post": "IG + FB", "Historias": "IG + FB Stories"},
    "soc": {"IG": (5600, 1.0), "FB": (8200, 0.2)},
    "boost": {"2025-06": 0.6, "2025-08": 0.4, "2026-04": 0.8, "2026-06": 0.5},
    "stories": 2, "carruseles": 2,
    "hours": {"Post": ["11:00", "18:00"], "Carrusel": ["18:00"], "Historias": ["10:00"]},
    "cm": "bs12", "contact": "Inés",
    "dm": (20, 60), "comments": (30, 90), "resp_h": (3.0, 7.0),
    "comment_rate": 0.16,
}

PILARES = {"Proyectos": 4, "Voluntariado": 3, "Educación ambiental": 2, "Donaciones": 2, "Fechas": 1}

ITEMS = []
H = "#PuentesVerdes"


def _i(f, p, tema, copy, tags="", visual="", **kw):
    ITEMS.append(dict(f=f, p=p, tema=tema, copy=copy, tags=tags, visual=visual, **kw))


def _h(p, tema, s1, s2, s3, visual, **kw):
    _i("H", p, tema, f"Story 1: {s1} Story 2: {s2} Story 3: {s3}", "", visual, **kw)


Y25, Y26 = {"hasta": "2025-12"}, {"desde": "2026-01"}

# ------------------------------------------------------------------ posts
# Proyectos
_i("P", "Proyectos", "La huerta de Lugano, un sábado cualquiera",
   "Acelga, lechuga y vecinas que se conocen desde hace años. Así es un sábado en la huerta comunitaria de Villa Lugano. 🌱",
   f"{H} #HuertasDeBarrio", "Foto de vecinas cosechando en canteros, luz de mañana.")
_i("P", "Proyectos", "Lo que se cosecha en una huerta de barrio",
   "En un año, una huerta de barrio cosecha unos 600 kilos de verdura que se reparten entre las familias que la trabajan.",
   f"{H} #HuertasDeBarrio #SoberaníaAlimentaria", "Cajón de verduras recién cosechadas, plano cenital.")
_i("P", "Proyectos", "Arroyo Vivo: así estaba la orilla antes",
   "Basura, pastizal y nada de sombra. Así estaba esta orilla del arroyo Las Piedras antes de que empezáramos a plantar.",
   f"{H} #ArroyoVivo", "Foto de archivo de la orilla degradada, tono documental.")
_i("P", "Proyectos", "Un tala, un ceibo, un sauce criollo",
   "Plantamos solo especies nativas: tala, ceibo, sauce criollo, coronillo. Son las que vuelven a traer aves y sombra al arroyo.",
   f"{H} #ArroyoVivo #ÁrbolesNativos", "Tres plantines etiquetados en el vivero.")
_i("P", "Proyectos", "El vivero comunitario de Soldati",
   "En el vivero de Soldati germinan los árboles que después plantamos en el arroyo. Lo cuidan vecinos y vecinas del barrio.",
   f"{H} #ViverosComunitarios", "Bandejas de plantines bajo media sombra.")
_i("P", "Proyectos", "Ecopunto de Pompeya: qué se recibe",
   "Cartón, papel, plástico limpio, vidrio y latas. En el ecopunto de Pompeya lo separás vos y lo recupera la cooperativa Nuevo Ciclo.",
   f"{H} #RecicláEnTuBarrio", "Contenedores de colores con cartelería del ecopunto.")
_i("P", "Proyectos", "La cooperativa Nuevo Ciclo",
   "Detrás de cada ecopunto hay 14 recuperadores de la cooperativa Nuevo Ciclo. Su trabajo es ambiental y también es trabajo digno. ♻️",
   f"{H} #ReciclajeConInclusión", "Retrato grupal de la cooperativa frente al galpón.")
_i("P", "Proyectos", "Compost en la huerta de Barracas",
   "La huerta de Barracas no compra abono: lo hace con los restos de verdura del barrio. Tres composteras, cero desperdicio.",
   f"{H} #Compost #HuertasDeBarrio", "Composteras de madera con vecino dando vuelta la pila.")
_i("P", "Proyectos", "Semillas que se guardan de un año para el otro",
   "En las huertas guardamos semillas de tomate, zapallo y poroto para la próxima temporada. Así la huerta no depende de comprar.",
   f"{H} #BancoDeSemillas", "Frascos con semillas etiquetadas a mano.")
_i("P", "Proyectos", "Una huerta en una terraza de Pompeya",
   "No hay tierra, pero hay terraza. En Pompeya armamos una huerta en cajones sobre el techo del comedor del barrio.",
   f"{H} #HuertasDeBarrio #HuertaUrbana", "Cajones con plantas sobre una terraza con tanques de agua.")
_i("P", "Proyectos", "Llegamos a 23 huertas de barrio",
   "Con las nuevas huertas de Barracas y Lugano ya son 23 las huertas comunitarias que acompañamos. 🌱",
   f"{H} #HuertasDeBarrio", "Mapa ilustrado con 23 puntos verdes.", desde="2026-05", hasta="2026-09")
_i("P", "Proyectos", "Arroyo Vivo: primera etapa terminada",
   "Terminamos la primera etapa de Arroyo Vivo: 2.000 árboles nativos plantados en 1,5 km de orilla. Gracias a cada mano.",
   f"{H} #ArroyoVivo", "Vista de la orilla con plantines protegidos.", desde="2025-10", hasta="2025-12")
_i("P", "Proyectos", "Arroyo Vivo: arranca la segunda etapa",
   "Arranca la segunda etapa de Arroyo Vivo: 3.000 árboles más hasta fin de año, con cuatro viveros comunitarios.",
   f"{H} #ArroyoVivo", "Voluntarios con palas al borde del arroyo.", desde="2026-03", hasta="2026-05")
_i("P", "Proyectos", "Volvieron las garzas al arroyo",
   "Este mes vimos garzas blancas en el tramo que reforestamos en 2025. Es la mejor señal de que el arroyo se recupera. 🕊️",
   f"{H} #ArroyoVivo #Biodiversidad", "Garza blanca en la orilla entre árboles jóvenes.", **Y26)
_i("P", "Proyectos", "Diez ecopuntos en los barrios",
   "Con el de Barracas ya son diez los ecopuntos de Reciclá en tu Barrio. Buscá el más cercano en el link de la bio.",
   f"{H} #RecicláEnTuBarrio", "Mapa de los diez ecopuntos.", desde="2025-07", hasta="2025-11")
_i("P", "Proyectos", "Doce ecopuntos y 40 toneladas recuperadas",
   "Doce ecopuntos y 40 toneladas de materiales recuperados en un año, que se convierten en trabajo para la cooperativa.",
   f"{H} #RecicláEnTuBarrio", "Gráfica con los dos números grandes.", desde="2026-06")
_i("P", "Proyectos", "El riego de la huerta en verano",
   "En verano las huertas se riegan temprano o al atardecer, nunca al mediodía. Cada gota cuenta. 💧",
   f"{H} #HuertasDeBarrio #Verano", "Vecino regando con manguera al atardecer.", months={12, 1, 2})
_i("P", "Proyectos", "Siembra de otoño en las huertas",
   "Habas, arvejas, ajo y lechuga: arranca la siembra de otoño en las 20 huertas de barrio.",
   f"{H} #HuertasDeBarrio #Otoño", "Manos sembrando en surco.", months={3, 4}, **Y25)
_i("P", "Proyectos", "Siembra de primavera en las huertas",
   "Tomate, zapallo, choclo y albahaca: la siembra de primavera ya empezó en las huertas. ¿Te sumás un sábado?",
   f"{H} #HuertasDeBarrio #Primavera", "Plantines de tomate en bandeja.", months={9, 10})
# Voluntariado
_i("P", "Voluntariado", "Cómo sumarte como voluntario",
   "Completás el formulario, venís a una charla de bienvenida y elegís el proyecto. Así de simple. Link en la bio. 🙌",
   f"{H} #Voluntariado", "Gráfica de tres pasos sobre foto de voluntarios.")
_i("P", "Voluntariado", "Voluntariado de fin de semana",
   "La mayoría de nuestras jornadas son sábados de 9 a 13. Si trabajás en la semana, igual podés sumarte.",
   f"{H} #Voluntariado", "Voluntarios con guantes y palas, mañana de sábado.")
_i("P", "Voluntariado", "Marta, voluntaria desde 2013",
   "Marta llegó a una jornada en 2013 «por un ratito» y nunca se fue. Hoy coordina la huerta de Barracas.",
   f"{H} #Voluntariado #HistoriasVerdes", "Retrato de Marta en la huerta.")
_i("P", "Voluntariado", "Lucas y sus primeros 100 árboles",
   "Lucas tiene 19 años y ya plantó 100 árboles en el arroyo. «Vengo con amigos y nos vamos cansados y contentos».",
   f"{H} #Voluntariado #ArroyoVivo", "Retrato de Lucas con un plantín.")
_i("P", "Voluntariado", "Empresas Amigas: voluntariado corporativo",
   "¿Tu empresa quiere hacer voluntariado? Armamos jornadas para equipos de 10 a 40 personas en huertas o en el arroyo.",
   f"{H} #EmpresasAmigas #Voluntariado", "Equipo corporativo con remeras iguales plantando.")
_i("P", "Voluntariado", "Qué llevar a una jornada en el arroyo",
   "Ropa cómoda, botas o zapatillas que se puedan embarrar, gorra, agua y protector solar. Las herramientas las ponemos nosotros.",
   f"{H} #Voluntariado", "Flat lay de botas, gorra, botella y guantes.")
_i("P", "Voluntariado", "Gracias a los voluntarios de este mes",
   "Este mes 180 personas pusieron manos en huertas, arroyo y ecopuntos. Gracias por tanto. 💚",
   f"{H} #Voluntariado #Gracias", "Mosaico de fotos de las jornadas del mes.")
_i("P", "Voluntariado", "Voluntariado en familia",
   "Hay jornadas aptas para ir con chicos: siembra en huertas y armado de bombas de semillas. Avisanos cuántos van.",
   f"{H} #VoluntariadoEnFamilia", "Padre e hija sembrando en una huerta.")
_i("P", "Voluntariado", "900 voluntarios activos",
   "Ya somos más de 900 voluntarios activos. Cada uno da lo que puede: una mañana, un mes o años. 💚",
   f"{H} #Voluntariado", "Gráfica «900» sobre foto de jornada masiva.", **Y26)
_i("P", "Voluntariado", "Charla de bienvenida para nuevos voluntarios",
   "Este mes hacemos la charla de bienvenida para quienes quieren sumarse. Es virtual, dura una hora y no hace falta saber nada.",
   f"{H} #Voluntariado", "Captura estilizada de una videollamada con muchas caras.", **Y25)
_i("P", "Voluntariado", "Voluntarios con oficio",
   "¿Sabés de carpintería, plomería o diseño? También necesitamos manos con oficio para armar canteros, riego y cartelería.",
   f"{H} #Voluntariado", "Voluntario armando un cantero de madera.", **Y26)
_i("P", "Voluntariado", "Voluntariado en verano",
   "En enero y febrero las jornadas son temprano, de 8 a 11, para esquivar el calor. Traé agua y gorra. ☀️",
   f"{H} #Voluntariado #Verano", "Voluntarios con gorras al amanecer en el arroyo.", months={1, 2})
# Educación ambiental
_i("P", "Educación ambiental", "Escuelas Verdes: qué es",
   "Escuelas Verdes lleva huertas y talleres ambientales a escuelas públicas. Las chicas y los chicos siembran, cosechan y aprenden.",
   f"{H} #EscuelasVerdes #EducaciónAmbiental", "Chicos de primaria con guardapolvo en una huerta escolar.")
_i("P", "Educación ambiental", "Separar residuos en casa: lo básico",
   "Dos bolsas alcanzan: secos (limpios) y húmedos (restos de comida). El resto lo hacen los ecopuntos y la cooperativa.",
   f"{H} #ReciclajeEnCasa #EducaciónAmbiental", "Ilustración de dos bolsas con íconos.")
_i("P", "Educación ambiental", "Cuánto tarda en degradarse una botella",
   "Una botella de plástico tarda cientos de años en degradarse. Reciclada, vuelve a ser botella en semanas.",
   f"{H} #EducaciónAmbiental", "Gráfica comparativa con línea de tiempo.")
_i("P", "Educación ambiental", "Por qué plantamos especies nativas",
   "Las nativas necesitan menos riego, resisten mejor y alimentan a las aves y mariposas de acá. Por eso plantamos solo nativas.",
   f"{H} #ÁrbolesNativos #EducaciónAmbiental", "Mariposa sobre flor de una planta nativa.")
_i("P", "Educación ambiental", "Compost en un balcón",
   "No hace falta patio: con un balde con tapa, tierra y restos de verdura podés hacer compost en el balcón. Te contamos cómo.",
   f"{H} #Compost #EducaciónAmbiental", "Balde compostero en un balcón con plantas.")
_i("P", "Educación ambiental", "Qué es un humedal y por qué importa",
   "Los humedales absorben agua de lluvia, frenan inundaciones y son casa de cientos de especies. El arroyo es parte de uno.",
   f"{H} #Humedales #EducaciónAmbiental", "Vista del humedal con juncos y cielo.")
_i("P", "Educación ambiental", "La huerta escolar en vacaciones",
   "¿Qué pasa con la huerta de la escuela en vacaciones? La cuidan familias y voluntarios por turnos. Nadie se queda sin riego.",
   f"{H} #EscuelasVerdes", "Mamá y nene regando la huerta escolar vacía.", months={1, 2, 7})
_i("P", "Educación ambiental", "Escuelas Verdes llega a 60 escuelas",
   "Con el inicio de clases, Escuelas Verdes suma 12 escuelas nuevas: ya son 60. Bienvenidas. 🎒",
   f"{H} #EscuelasVerdes", "Collage de fachadas de escuelas.", desde="2026-03", hasta="2026-06")
_i("P", "Educación ambiental", "Docentes que hacen Escuelas Verdes",
   "Silvia es maestra de 5° grado en Lugano y lleva la huerta de su escuela desde 2019. «Los chicos aprenden más que matemática».",
   f"{H} #EscuelasVerdes #Docentes", "Retrato de la docente con sus alumnos.", **Y26)
# Donaciones
_i("P", "Donaciones", "Sumate como Socio Verde",
   "Con un aporte mensual sostenés huertas, árboles y ecopuntos todo el año. Elegís el monto y lo cambiás cuando quieras. 💚",
   f"{H} #SociosVerdes #Donaciones", "Gráfica con corazón verde y link.")
_i("P", "Donaciones", "En qué usamos tu donación",
   "De cada $100 que donás, $82 van directo a los proyectos, $11 a la gestión y $7 a la comunicación. Rendimos cuentas.",
   f"{H} #Transparencia #Donaciones", "Gráfico de torta simple con tres porciones.")
_i("P", "Donaciones", "Lo que hace una donación mensual",
   "Con un aporte mensual pequeño se compran semillas para una huerta durante un año. Lo pequeño, sostenido, es enorme.",
   f"{H} #SociosVerdes", "Manos con un sobre de semillas.")
_i("P", "Donaciones", "Donaciones en especie que necesitamos",
   "Palas, rastrillos, mangueras, guantes y bidones. Si tenés herramientas que no usás, pueden tener una segunda vida en una huerta.",
   f"{H} #DonacionesEnEspecie", "Herramientas de jardín apoyadas en una pared.")
_i("P", "Donaciones", "Desgravá tu donación",
   "La Fundación tiene exención de Ganancias: si tributás, podés deducir lo que donás, con los topes que fija la ley.",
   f"{H} #Donaciones", "Gráfica informativa sobria.")
_i("P", "Donaciones", "Empresas que nos acompañan",
   "Gracias a las Empresas Amigas que este año aportaron fondos, plantines y horas de voluntariado. Sin ustedes no llegamos.",
   f"{H} #EmpresasAmigas", "Grilla de logos ficticios de empresas amigas.", **Y25)
_i("P", "Donaciones", "Cuántos Socios Verdes somos",
   "Ya somos 1.250 Socios Verdes. Cada aporte mensual sostiene una parte de este trabajo. ¡Gracias!",
   f"{H} #SociosVerdes", "Gráfica con el número y foto de jornada.", **Y26)
_i("P", "Donaciones", "Tu cumpleaños puede plantar árboles",
   "En lugar de regalos, pedí donaciones para Arroyo Vivo. Te armamos la página para compartir con tus amigos. 🎂",
   f"{H} #CumpleañosSolidario", "Torta con una vela y un plantín al lado.", **Y26)
_i("P", "Donaciones", "Balance 2025: lo que hicimos con tus aportes",
   "Publicamos el balance 2025: ingresos, gastos y qué se hizo con cada peso. Está en la web para quien quiera verlo.",
   f"{H} #Transparencia", "Portada del informe anual sobre mesa.", desde="2026-04", hasta="2026-06")

# ------------------------------------------------------------------ carruseles
_i("C", "Proyectos", "Los cuatro programas de la Fundación",
   "Huertas de Barrio, Escuelas Verdes, Arroyo Vivo y Reciclá en tu Barrio. Te contamos qué hace cada uno. 👉",
   f"{H}", "Carrusel 5 placas, una por programa con foto e ícono.")
_i("C", "Proyectos", "Cómo se arma una huerta comunitaria",
   "Un terreno, vecinos con ganas, tierra, compost y semillas. Los pasos para armar una huerta de barrio, de cero.",
   f"{H} #HuertasDeBarrio", "Carrusel 6 placas con fotos de la huerta de Soldati.")
_i("C", "Proyectos", "Del vivero al arroyo: el camino de un árbol",
   "Semilla, germinación, vivero, plantación y cuidado. Un árbol nativo tarda un año en estar listo para el arroyo.",
   f"{H} #ArroyoVivo #ViverosComunitarios", "Carrusel 6 placas, una etapa por placa.")
_i("C", "Proyectos", "Qué pasa con lo que dejás en el ecopunto",
   "Del ecopunto al galpón de la cooperativa, de ahí a la industria. Seguimos el recorrido de una botella de plástico.",
   f"{H} #RecicláEnTuBarrio", "Carrusel 6 placas con fotos del galpón.")
_i("C", "Proyectos", "Las especies nativas del arroyo",
   "Tala, ceibo, sauce criollo, coronillo, espinillo y anacahuita. Las seis especies que más plantamos.",
   f"{H} #ÁrbolesNativos #ArroyoVivo", "Carrusel 7 placas, hoja y flor de cada especie.")
_i("C", "Proyectos", "Calendario de siembra de la huerta",
   "Qué sembrar en cada estación en una huerta de Buenos Aires. Guardalo para tu huerta o tu balcón. 🌱",
   f"{H} #HuertaEnCasa", "Carrusel 5 placas, una estación por placa.")
_i("C", "Proyectos", "Balance 2025 de Arroyo Vivo",
   "2.000 árboles, 1,5 km de orilla, 640 voluntarios y 85% de supervivencia. El primer año de Arroyo Vivo en números.",
   f"{H} #ArroyoVivo", "Carrusel 5 placas con números grandes y fotos.", desde="2026-01", hasta="2026-03")
_i("C", "Proyectos", "Las huertas en números",
   "20 huertas, 400 familias, 12 toneladas de verdura por año. Lo que producen las huertas de barrio.",
   f"{H} #HuertasDeBarrio", "Carrusel 5 placas con números.", **Y25)
_i("C", "Proyectos", "Un año de Reciclá en tu Barrio",
   "Doce ecopuntos, 40 toneladas recuperadas y 14 puestos de trabajo en la cooperativa. El balance del programa.",
   f"{H} #RecicláEnTuBarrio", "Carrusel 5 placas.", desde="2026-07")
_i("C", "Proyectos", "Plagas de la huerta y cómo controlarlas sin químicos",
   "Pulgones, caracoles y hormigas. Remedios caseros y plantas aliadas para cuidar la huerta sin venenos.",
   f"{H} #HuertaAgroecológica", "Carrusel 6 placas ilustradas.", **Y26)
_i("C", "Voluntariado", "Cinco formas de ser voluntario",
   "En la huerta, en el arroyo, en un ecopunto, en una escuela o desde tu casa (sí, también). Elegí la tuya. 👉",
   f"{H} #Voluntariado", "Carrusel 6 placas, una forma por placa.")
_i("C", "Voluntariado", "Preguntas frecuentes del voluntariado",
   "¿Hay edad mínima? ¿Tengo que ir todas las semanas? ¿Dan certificado? Respondemos lo que más nos preguntan.",
   f"{H} #Voluntariado", "Carrusel 6 placas pregunta/respuesta.")
_i("C", "Voluntariado", "Un sábado de jornada en el arroyo, hora por hora",
   "9:00 llegada y mate. 9:30 herramientas. 10 a 12:30 plantación. 13:00 foto grupal. Así es una jornada de Arroyo Vivo.",
   f"{H} #ArroyoVivo #Voluntariado", "Carrusel 5 placas con hora y foto.")
_i("C", "Voluntariado", "Voluntariado corporativo: cómo funciona",
   "Coordinamos fecha, proyecto y logística; tu equipo pone las manos. Al final les mandamos un informe con lo que lograron.",
   f"{H} #EmpresasAmigas", "Carrusel 5 placas.", **Y26)
_i("C", "Voluntariado", "Historias de voluntarios",
   "Marta, Lucas, Rosa y Ezequiel: cuatro voluntarios cuentan por qué vienen cada sábado.",
   f"{H} #HistoriasVerdes", "Carrusel 5 placas con retrato y frase.", **Y25)
_i("C", "Voluntariado", "Lo que aprendés siendo voluntario",
   "A sembrar, a usar una pala de punta, a trabajar en equipo y a conocer tu ciudad desde otro lado. Lo cuentan los voluntarios.",
   f"{H} #Voluntariado", "Carrusel 5 placas con frases de voluntarios.", **Y26)
_i("C", "Educación ambiental", "Guía para separar residuos",
   "Qué va en secos, qué va en húmedos y qué no se recicla. La guía para pegar en la heladera. 👉",
   f"{H} #ReciclajeEnCasa", "Carrusel 6 placas ilustradas.")
_i("C", "Educación ambiental", "Compost casero paso a paso",
   "Recipiente, capas, humedad y paciencia. En tres meses tenés abono para tus plantas. Te explicamos cómo.",
   f"{H} #Compost", "Carrusel 6 placas con fotos del proceso.")
_i("C", "Educación ambiental", "Mitos del reciclaje",
   "¿Hay que lavar los envases? ¿El vidrio roto se recicla? ¿Las servilletas van en secos? Desarmamos cinco mitos.",
   f"{H} #Reciclaje", "Carrusel 6 placas mito/verdad.")
_i("C", "Educación ambiental", "Huerta en el balcón: qué plantar",
   "Lechuga, rúcula, perejil, albahaca y frutillas. Cinco cultivos que andan bien en macetas.",
   f"{H} #HuertaEnCasa", "Carrusel 6 placas, una planta por placa.")
_i("C", "Educación ambiental", "Cómo ahorrar agua en casa",
   "Ducha más corta, canilla cerrada al lavarte los dientes y lavarropas lleno. Pequeños cambios que suman litros.",
   f"{H} #AhorroDeAgua", "Carrusel 5 placas con datos.", **Y25)
_i("C", "Educación ambiental", "Aves que volvieron al arroyo",
   "Garza blanca, benteveo, hornero y martín pescador. Las aves que vemos desde que hay árboles en la orilla.",
   f"{H} #Biodiversidad #ArroyoVivo", "Carrusel 5 placas con fotos de aves.", **Y26)
_i("C", "Educación ambiental", "Un taller de Escuelas Verdes por dentro",
   "Primero se observa, después se siembra y al final se registra en el cuaderno de huerta. Así es un taller en una escuela.",
   f"{H} #EscuelasVerdes", "Carrusel 5 placas con fotos de un taller.")
_i("C", "Educación ambiental", "Cinco plantas nativas para tu casa",
   "Salvia azul, verbena, cola de zorro, mburucuyá y lantana. Nativas que atraen mariposas y casi no piden riego.",
   f"{H} #PlantasNativas", "Carrusel 6 placas.", **Y26)
_i("C", "Donaciones", "Cómo ayudar sin poner plata",
   "Compartiendo nuestras publicaciones, donando herramientas, sumándote a una jornada o haciendo compost. Todo suma.",
   f"{H} #Ayudar", "Carrusel 5 placas.")
_i("C", "Donaciones", "Socios Verdes: preguntas frecuentes",
   "¿Puedo cambiar el monto? ¿Cómo me doy de baja? ¿Recibo comprobante? Lo que tenés que saber antes de sumarte.",
   f"{H} #SociosVerdes", "Carrusel 6 placas pregunta/respuesta.")
_i("C", "Donaciones", "Qué se compra con tu aporte",
   "Semillas para una huerta, un plantín nativo, un par de guantes, un contenedor para un ecopunto. Lo que hace tu aporte.",
   f"{H} #Donaciones", "Carrusel 5 placas con objeto y cifra.")
_i("C", "Donaciones", "Así rendimos cuentas",
   "Balance anual en la web, informes a Empresas Amigas y fotos de cada jornada. Así mostramos qué se hace con cada aporte.",
   f"{H} #Transparencia", "Carrusel 4 placas.", **Y25)
_i("C", "Donaciones", "Empresas Amigas 2026",
   "Las empresas que este año eligieron acompañar a la Fundación con fondos, voluntariado o insumos. Gracias. 💚",
   f"{H} #EmpresasAmigas", "Carrusel 5 placas con logos ficticios y foto de jornada.", desde="2026-05")
_i("C", "Donaciones", "Donar en especie: lo que sirve y lo que no",
   "Sirven herramientas en buen estado, mangueras y semillas. No sirven agroquímicos ni plantas exóticas invasoras.",
   f"{H} #DonacionesEnEspecie", "Carrusel 5 placas con íconos de sí/no.", **Y26)

# ------------------------------------------------------------------ historias (sets of 2-3)
_h("Proyectos", "Un día en la huerta de Lugano", "llegada a la huerta.", "cosecha de acelga.", "reparto entre las familias.",
   "3 stories, video vertical.")
_h("Proyectos", "El vivero de Soldati en 3 stories", "bandejas de plantines.", "riego con regadera.", "pregunta «¿Sabés qué árbol es?».",
   "3 stories, sticker de pregunta.")
_h("Proyectos", "Así está el arroyo hoy", "la orilla con árboles jóvenes.", "una garza a lo lejos.", "antes/después con slider.",
   "3 stories, fotos y slider.")
_h("Proyectos", "Ecopunto: qué sí y qué no", "lo que sí se recibe.", "lo que no.", "dirección del ecopunto más cercano.",
   "3 stories, gráfica.")
_h("Proyectos", "Cosecha de la semana", "encuesta: «¿Qué verdura es?».", "respuesta.", "receta de la vecina.",
   "3 stories, sticker encuesta.")
_h("Proyectos", "Compostera nueva en Barracas", "la compostera armada.", "vecinos llenándola.", "cómo se usa.",
   "3 stories, fotos.", **Y26)
_h("Proyectos", "Siembra en vivo", "voluntarios sembrando.", "detalle de semillas.", "sticker «¿Te sumás el sábado?».",
   "3 stories, video.", months={3, 4, 9, 10})
_h("Proyectos", "La cooperativa por dentro", "el galpón.", "la prensa de cartón.", "testimonio de un recuperador.",
   "3 stories, video.")
_h("Proyectos", "Plantación del sábado en el arroyo", "llegada de los voluntarios.", "plantación.", "foto grupal.",
   "3 stories, video.", **Y25)
_h("Voluntariado", "Agenda de jornadas del mes", "jornadas en huertas.", "jornadas en el arroyo.", "link de inscripción.",
   "3 stories, gráfica de agenda.")
_h("Voluntariado", "Preguntale a un voluntario", "caja de preguntas.", "respuesta de Marta.", "respuesta de Lucas.",
   "3 stories, caja de preguntas.")
_h("Voluntariado", "Inscripción abierta a la charla de bienvenida", "qué es la charla.", "fecha y horario.", "link para anotarse.",
   "3 stories, gráfica.")
_h("Voluntariado", "Repost de voluntarios", "repost 1.", "repost 2.", "gracias por compartir.", "3 stories, reposts con permiso.")
_h("Voluntariado", "Encuesta: ¿huerta o arroyo?", "encuesta.", "resultado.", "link para sumarse.", "3 stories, sticker encuesta.")
_h("Voluntariado", "Jornada corporativa de una Empresa Amiga", "el equipo llegando.", "trabajo en la huerta.", "foto final.",
   "3 stories, video.", **Y26)
_h("Voluntariado", "Qué llevar a la jornada", "botas.", "gorra y agua.", "protector solar.", "3 stories, flat lay.")
_h("Voluntariado", "Voluntarios del mes", "foto 1 con nombre.", "foto 2 con nombre.", "gracias.", "3 stories, fotos.", **Y25)
_h("Educación ambiental", "Quiz: ¿se recicla o no?", "pregunta 1: caja de pizza.", "pregunta 2: vaso de telgopor.", "respuestas.",
   "3 stories, sticker quiz.")
_h("Educación ambiental", "Taller en una escuela", "los chicos en la huerta.", "el cuaderno de huerta.", "lo que aprendieron.",
   "3 stories, video.", months={4, 5, 6, 8, 9, 10, 11})
_h("Educación ambiental", "Tip de la semana: compost", "qué va.", "qué no va.", "pregunta «¿Hacés compost?».",
   "3 stories, gráfica.")
_h("Educación ambiental", "Mito o verdad del reciclaje", "afirmación.", "encuesta mito/verdad.", "respuesta.",
   "3 stories, sticker encuesta.")
_h("Educación ambiental", "Plantas nativas para balcón", "salvia azul.", "verbena.", "dónde conseguirlas.",
   "3 stories, fotos.", **Y26)
_h("Educación ambiental", "Ahorro de agua: tu desafío", "desafío de la semana.", "slider «¿Cuánto te cuesta?».", "tip extra.",
   "3 stories, sticker slider.", **Y25)
_h("Educación ambiental", "Aves del arroyo: ¿cuál es?", "foto de un benteveo.", "quiz.", "respuesta.",
   "3 stories, sticker quiz.", **Y26)
_h("Donaciones", "Socios Verdes en 3 stories", "qué hace tu aporte.", "cómo se hace.", "link para sumarte.",
   "3 stories, gráfica.")
_h("Donaciones", "Lo que logramos con tus aportes este mes", "huertas.", "árboles.", "ecopuntos.", "3 stories, números.")
_h("Donaciones", "Herramientas que necesitamos", "palas.", "mangueras.", "dónde dejarlas.", "3 stories, fotos.")
_h("Donaciones", "Adoptá un árbol en 3 pasos", "elegí el árbol.", "doná.", "recibí la foto.", "3 stories, gráfica.", desde="2025-09")
_h("Donaciones", "Gracias, Socios Verdes", "mensaje de Carmen.", "foto de jornada.", "link para sumar a un amigo.",
   "3 stories, video selfie de Carmen.", **Y26)
_h("Donaciones", "Cumpleaños solidario", "cómo funciona.", "ejemplo de una página.", "link.", "3 stories, gráfica.", **Y26)

# ------------------------------------------------------------------ dated (one per day, copy of its own year)
DATED = []


def _d(fecha, f, p, tema, copy, tags, visual, ocasion="", que="", **kw):
    DATED.append(dict(fecha=fecha, f=f, p=p, tema=tema, copy=copy, tags=tags, visual=visual,
                      **({"ocasion": ocasion} if ocasion else {}), **({"que": que} if que else {}), **kw))


# 2025
_d((2025, 1, 26), "P", "Fechas", "Día Mundial de la Educación Ambiental 2025",
   "Hoy es el Día de la Educación Ambiental. En 2025 vamos a estar en 48 escuelas con huertas y talleres. ¿La tuya se suma?",
   f"{H} #EducaciónAmbiental #EscuelasVerdes", "Chicos con guardapolvo en una huerta escolar.", ocasion="Día Mundial de la Educación Ambiental")
_d((2025, 2, 2), "P", "Fechas", "Día Mundial de los Humedales 2025",
   "Día de los Humedales. El arroyo Las Piedras es parte de uno, y este año empezamos a reforestar su orilla con Arroyo Vivo.",
   f"{H} #Humedales #ArroyoVivo", "Vista del humedal con juncos.", ocasion="Día Mundial de los Humedales")
_d((2025, 3, 8), "P", "Fechas", "8M: las mujeres de las huertas",
   "Ocho de cada diez personas que sostienen las huertas de barrio son mujeres. Hoy y siempre, gracias. 💜",
   f"{H} #8M #HuertasDeBarrio", "Retrato grupal de mujeres en una huerta.", ocasion="Día Internacional de la Mujer")
_d((2025, 3, 21), "P", "Fechas", "Día Internacional de los Bosques 2025",
   "Día de los Bosques. Un bosque también se empieza: este año plantamos los primeros 2.000 árboles nativos de Arroyo Vivo.",
   f"{H} #DíaDeLosBosques #ArroyoVivo", "Plantines nativos en fila en el vivero.", ocasion="Día Internacional de los Bosques")
_d((2025, 3, 22), "H", "Fechas", "Hora del Planeta 2025",
   "Story 1: «Hoy de 20.30 a 21.30 apagamos la luz». Story 2: qué es la Hora del Planeta. Story 3: sticker «Yo me sumo».", "",
   "3 stories, fondo oscuro con tipografía.", ocasion="Hora del Planeta (sábado 22/3, 20.30 h)")
_d((2025, 4, 22), "P", "Fechas", "Día de la Tierra 2025",
   "Día de la Tierra. Este año la celebramos con las manos en la tierra: jornada de siembra en las huertas de Lugano y Soldati.",
   f"{H} #DíaDeLaTierra", "Manos con tierra y un plantín.", ocasion="Día de la Tierra")
_d((2025, 5, 17), "P", "Fechas", "Día Mundial del Reciclaje 2025",
   "Día del Reciclaje. En nuestros ecopuntos se recuperaron 32 toneladas en el último año gracias a la cooperativa Nuevo Ciclo.",
   f"{H} #DíaDelReciclaje #RecicláEnTuBarrio", "Recuperadores clasificando materiales.", ocasion="Día Mundial del Reciclaje")
_d((2025, 6, 5), "C", "Fechas", "Día Mundial del Medio Ambiente 2025",
   "Día del Medio Ambiente: cinco cosas que podés hacer esta semana. Separar, compostar, plantar, donar y sumarte. 👉",
   f"{H} #DíaDelMedioAmbiente", "Carrusel 6 placas, una acción por placa.", ocasion="Día Mundial del Medio Ambiente",
   que="Carrusel de acciones + jornada abierta el sábado 7/6.")
_d((2025, 6, 12), "P", "Proyectos", "La huerta número 20, en Soldati",
   "Inauguramos la huerta comunitaria número 20, en Soldati. Gracias a las 30 familias que la armaron en tres fines de semana. 🎉",
   f"{H} #HuertasDeBarrio", "Foto grupal con el cartel de la huerta nueva.", ocasion="Inauguración de la huerta 20 (Soldati)")
_d((2025, 7, 3), "P", "Fechas", "Día Libre de Bolsas de Plástico 2025",
   "Hoy es el Día Libre de Bolsas de Plástico. Llevá la tuya al súper y, si tenés de más, traelas al ecopunto. 🛍️",
   f"{H} #SinBolsas", "Bolsa de tela con verduras de la huerta.", ocasion="Día Internacional Libre de Bolsas de Plástico")
_d((2025, 8, 17), "P", "Fechas", "Día del Niño 2025 en las huertas",
   "Feliz día a los chicos y las chicas que siembran, riegan y cosechan en las huertas de sus escuelas. 🌱",
   f"{H} #DíaDelNiño #EscuelasVerdes", "Nenes mostrando zanahorias recién cosechadas.", ocasion="Día del Niño")
_d((2025, 8, 29), "P", "Fechas", "Día del Árbol 2025",
   "Día del Árbol. Este sábado plantamos 300 árboles nativos en el arroyo Las Piedras. Quedan lugares para voluntarios.",
   f"{H} #DíaDelÁrbol #ArroyoVivo", "Voluntarios plantando un ceibo.", ocasion="Día del Árbol",
   que="Post + jornada de plantación el sábado 30/8.")
_d((2025, 9, 9), "P", "Donaciones", "Adoptá un árbol del arroyo",
   "Nuevo: con una donación única adoptás un árbol de Arroyo Vivo. Te mandamos su ubicación y una foto cuando crezca. 🌳",
   f"{H} #AdoptáUnÁrbol #ArroyoVivo", "Plantín con cartelito con nombre.", ocasion="Lanzamiento de «Adoptá un árbol»")
_d((2025, 9, 20), "P", "Fechas", "Jornada de limpieza del arroyo 2025",
   "Hoy es el Día Mundial de la Limpieza y estamos en el arroyo: 120 voluntarios, 2 km de orilla y muchas bolsas. 💪",
   f"{H} #DíaMundialDeLaLimpieza #ArroyoVivo", "Voluntarios con bolsas en la orilla.", ocasion="Día Mundial de la Limpieza")
_d((2025, 9, 27), "P", "Fechas", "Día Nacional de la Conciencia Ambiental 2025",
   "Día de la Conciencia Ambiental. La conciencia se entrena: separar, compostar y cuidar el agua todos los días.",
   f"{H} #ConcienciaAmbiental", "Ilustración de tres hábitos.", ocasion="Día Nacional de la Conciencia Ambiental")
_d((2025, 10, 16), "P", "Fechas", "Día Mundial de la Alimentación 2025",
   "Día de la Alimentación. Las 20 huertas de barrio producen verdura fresca para 400 familias. Comer bien también es un derecho.",
   f"{H} #DíaDeLaAlimentación #HuertasDeBarrio", "Mesa con verduras de la huerta.", ocasion="Día Mundial de la Alimentación")
_d((2025, 11, 13), "P", "Educación ambiental", "48 escuelas en Escuelas Verdes",
   "Este año Escuelas Verdes llegó a 48 escuelas de CABA y el conurbano. Para 2026 vamos por 60. Gracias, docentes. 🎒",
   f"{H} #EscuelasVerdes", "Mapa con escuelas marcadas.", ocasion="Cierre del año escolar de Escuelas Verdes")
_d((2025, 12, 2), "P", "Donaciones", "Día de Dar 2025",
   "Hoy es el Día de Dar. Si este año te sumaste a una jornada, gracias. Si querés hacer más, sumate como Socio Verde. 💚",
   f"{H} #DíaDeDar #SociosVerdes", "Gráfica con corazón verde y link.", ocasion="Día de Dar (GivingTuesday)")
_d((2025, 12, 5), "P", "Fechas", "Día Internacional del Voluntariado 2025",
   "Día del Voluntariado. En 2025, más de 850 personas pusieron manos, tiempo y ganas. Esta Fundación son ustedes.",
   f"{H} #DíaDelVoluntariado", "Mosaico de fotos de voluntarios del año.", ocasion="Día Internacional del Voluntariado")
_d((2025, 12, 22), "C", "Proyectos", "Lo que logramos en 2025",
   "2.000 árboles, 20 huertas, 48 escuelas, 10 ecopuntos y 850 voluntarios. El 2025 de Puentes Verdes en números. 👉",
   f"{H} #Balance2025", "Carrusel 6 placas con números grandes y fotos.", ocasion="Cierre de año")
_d((2025, 12, 30), "H", "Fechas", "Gracias 2025",
   "Story 1: video de Carmen agradeciendo. Story 2: fotos del año. Story 3: «Nos vemos en 2026».", "",
   "3 stories, video selfie de Carmen + collage.", ocasion="Fin de año")
# 2026
_d((2026, 1, 26), "P", "Fechas", "Día Mundial de la Educación Ambiental 2026",
   "Día de la Educación Ambiental. Este año Escuelas Verdes va por 60 escuelas. Si sos docente y querés sumarte, escribinos.",
   f"{H} #EducaciónAmbiental #EscuelasVerdes", "Docente con alumnos en una huerta escolar.", ocasion="Día Mundial de la Educación Ambiental")
_d((2026, 2, 2), "P", "Fechas", "Día Mundial de los Humedales 2026",
   "Día de los Humedales. Un año después, la orilla del arroyo tiene 2.000 árboles nuevos y volvieron las garzas. 🕊️",
   f"{H} #Humedales #ArroyoVivo", "Garza en la orilla reforestada.", ocasion="Día Mundial de los Humedales")
_d((2026, 3, 21), "P", "Fechas", "Día Internacional de los Bosques 2026",
   "Día de los Bosques. En marzo arranca la segunda etapa de Arroyo Vivo: 3.000 árboles más hasta fin de año.",
   f"{H} #DíaDeLosBosques #ArroyoVivo", "Voluntarios con plantines en la orilla.", ocasion="Día Internacional de los Bosques")
_d((2026, 3, 28), "H", "Fechas", "Hora del Planeta 2026",
   "Story 1: «Este sábado de 20.30 a 21.30, luces apagadas». Story 2: por qué lo hacemos. Story 3: sticker «Yo apago».", "",
   "3 stories, fondo oscuro.", ocasion="Hora del Planeta (sábado 28/3, 20.30 h)")
_d((2026, 4, 14), "C", "Proyectos", "15 años de Puentes Verdes",
   "En abril de 2011 éramos seis vecinos con una huerta. Hoy somos 900 voluntarios y cuatro programas. 15 años, gracias. 👉",
   f"{H} #15AñosPuentesVerdes", "Carrusel 7 placas, línea de tiempo 2011-2026 con fotos de archivo.", ocasion="15 años de la Fundación",
   que="Carrusel aniversario + stories con fotos de archivo.")
_d((2026, 4, 22), "P", "Fechas", "Día de la Tierra 2026",
   "Día de la Tierra, en nuestro año 15. Lo festejamos plantando 500 árboles en el arroyo con voluntarios de siempre y nuevos.",
   f"{H} #DíaDeLaTierra #ArroyoVivo", "Jornada masiva de plantación.", ocasion="Día de la Tierra")
_d((2026, 5, 17), "P", "Fechas", "Día Mundial del Reciclaje 2026",
   "Día del Reciclaje. Ya son 12 ecopuntos y la cooperativa Nuevo Ciclo sumó dos puestos de trabajo este año. ♻️",
   f"{H} #DíaDelReciclaje #ReciclajeConInclusión", "Recuperadores frente al galpón nuevo.", ocasion="Día Mundial del Reciclaje")
_d((2026, 6, 5), "C", "Fechas", "Día Mundial del Medio Ambiente 2026",
   "Día del Medio Ambiente. Este año te proponemos un desafío de 7 días: un hábito nuevo por día. ¿Te animás? 👉",
   f"{H} #DíaDelMedioAmbiente #Desafío7Días", "Carrusel 8 placas, un día por placa.", ocasion="Día Mundial del Medio Ambiente")
_d((2026, 7, 3), "P", "Fechas", "Día Libre de Bolsas de Plástico 2026",
   "Día Libre de Bolsas. Las vecinas de la huerta de Barracas cosen bolsas de tela con lonas recuperadas. Mirá cómo quedaron.",
   f"{H} #SinBolsas", "Bolsas de tela hechas con lona, colgadas en la huerta.", ocasion="Día Internacional Libre de Bolsas de Plástico")
_d((2026, 8, 16), "P", "Fechas", "Día del Niño 2026 en las huertas",
   "Feliz día a las 60 escuelas que siembran con nosotros. Este mes regalamos kits de semillas a cada grado. 🎒",
   f"{H} #DíaDelNiño #EscuelasVerdes", "Chicos abriendo kits de semillas.", ocasion="Día del Niño")
_d((2026, 8, 29), "P", "Fechas", "Día del Árbol 2026",
   "Día del Árbol: llegamos a 4.000 árboles nativos en el arroyo. Faltan 1.000 para la meta. ¿Nos ayudás a plantarlos?",
   f"{H} #DíaDelÁrbol #ArroyoVivo", "Plantín de tala en primer plano, orilla verde detrás.", ocasion="Día del Árbol")
_d((2026, 9, 19), "P", "Fechas", "Jornada de limpieza del arroyo 2026",
   "Día Mundial de la Limpieza: segundo año en el arroyo Las Piedras. Esta vez, con dos Empresas Amigas y 150 voluntarios.",
   f"{H} #DíaMundialDeLaLimpieza #ArroyoVivo", "Foto grupal con bolsas de residuos juntados.", ocasion="Día Mundial de la Limpieza")
_d((2026, 9, 27), "P", "Fechas", "Día Nacional de la Conciencia Ambiental 2026",
   "Día de la Conciencia Ambiental. Te dejamos tres preguntas para hacerte antes de tirar algo. Guardalo. 🧠",
   f"{H} #ConcienciaAmbiental", "Gráfica con tres preguntas.", ocasion="Día Nacional de la Conciencia Ambiental")
_d((2026, 10, 16), "P", "Fechas", "Día Mundial de la Alimentación 2026",
   "Día de la Alimentación. Las 23 huertas de barrio ya alimentan a 460 familias con verdura agroecológica.",
   f"{H} #DíaDeLaAlimentación #HuertasDeBarrio", "Vecina con un cajón de verduras.", ocasion="Día Mundial de la Alimentación")
_d((2026, 11, 24), "P", "Donaciones", "Se viene el Día de Dar 2026",
   "El 1/12 es el Día de Dar. Este año queremos llegar a 1.500 Socios Verdes para terminar Arroyo Vivo. ¿Te sumás antes? 💚",
   f"{H} #DíaDeDar #SociosVerdes", "Gráfica con barra de progreso hacia 1.500.", ocasion="Previa del Día de Dar (1/12)")

CAMPAIGN = {}

COMMENTS = [
    "Inés: Aprobado, gracias.",
    "Inés: Ok. Sumemos el link de voluntariado en la bio para esta semana.",
    "Inés: Cambiar «chicos» por «chicas y chicos».",
    "Inés: La foto tiene caras de menores: usar una donde no se los reconozca.",
    "Inés: Ok, pero Carmen pidió que no se mencione el monto de la donación.",
    "Inés: Aprobado. Etiqueten a la cooperativa Nuevo Ciclo.",
    "Inés: El número de árboles cambió, ahora son 2.150. Actualizar.",
    "Inés: Perfecto, que salga a la tarde que hay más gente conectada.",
    "Inés: Me gusta. ¿Podemos sumar la frase de Marta en la última placa?",
    "Inés: Ojo, la huerta de Pompeya no se llama así, es «Huerta La Terraza».",
    "Inés: Aprobado. Agregar #ArroyoVivo.",
    "Inés: Lo pasaría a la semana que viene, esta semana tenemos jornada y no damos abasto con mensajes.",
    "Inés: Carmen pide revisar el copy: que suene menos a pedido y más a invitación.",
    "Inés: Ok. Las fotos están en la carpeta compartida, subcarpeta «Jornada sábado».",
    "Inés: Cambiar «basura» por «residuos».",
    "Inés: Aprobado, sin cambios.",
    "Inés: No pongamos la dirección exacta de la huerta, mejor «barrio Lugano».",
    "Inés: El ecopunto de Barracas abre los sábados de 9 a 13, corregir.",
    "Inés: ¿Podemos usar la foto de la garza que mandó Lucas?",
    "Inés: Aprobado. Mencionar a la escuela solo con el número, no con el nombre.",
    "Inés: Que el texto de la placa sea más corto, en el celular no se lee.",
    "Inés: Sumar que la jornada se suspende si llueve.",
    "Inés: Ok desde la Fundación. Carmen también lo vio.",
    "Inés: Agregar que el certificado de voluntariado se pide por mail.",
    "Inés: Cambiar la foto, esa es de otra organización.",
    "Inés: Perfecto. Avisen cuando esté publicado que lo compartimos en el grupo de voluntarios.",
]

FECHAS = {}
REPORT = {}
