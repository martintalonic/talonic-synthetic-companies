"""Brote Sur (01): what is particular to each status call (meet_status builds the rest from the grilla).

Roles: A is the organizer (account executive), B the second person from Brote Sur, C the client's main contact and D the
second contact when 'd' is True. 'pos' says where the block goes: 'early' (after last week), 'mid' (after this week) or
'end' (before closing, the default). 'details' anchor on the first words of a turn. Facts used here are in verdad or in
the client banks; the few that are new are minor and listed in the fork report."""

SPEC = {
    # ------------------------------------------------------------ 2025
    "MEET-13": dict(
        pos="mid",
        open=[("A", "Buen día. Feliz año. ¿Me escuchan?"),
              ("C", "Hola, Facu. Feliz año para ustedes también. Sí, te escucho."),
              ("A", "¿Cómo arrancaron? ¿Volvieron todos?"),
              ("C", "Más o menos. La mitad del equipo vuelve la semana que viene, así que estamos a media máquina. Pero "
                    "los voluntarios no paran, el sábado hay jornada en la huerta de Lugano."),
              ("B", "Hola, feliz año. Perdón, se me cortó el wifi justo cuando entraba.")],
        turns=[
            ("C", "Una cosa sobre las historias de Socios Verdes del sábado, que les dejé el comentario. En la foto que "
                  "habían puesto se ven caras de chicos de la huerta de Lugano. No tenemos la autorización de todos los "
                  "padres, así que esa no puede salir."),
            ("A", "Sí, lo vimos. Santiago, ¿la cambiaron?"),
            ("B", "Sí. Pusimos una de las manos con los plantines, de cerca, donde no se ve a nadie. Y en la última "
                  "historia va la del cartel de la huerta con el link para sumarse."),
            ("C", "Perfecto. Y les pido que de ahora en más sea una regla: si aparecen chicos, de espaldas o que no se "
                  "los reconozca. Aunque la foto sea hermosa. Las únicas autorizaciones firmadas que tenemos son de "
                  "algunas escuelas de Escuelas Verdes, y ni siquiera de todas."),
            ("A", "Anotado. Lo sumamos a la guía de la cuenta, así lo tiene todo el equipo, Lucía también, que a veces "
                  "repostea fotos de voluntarios."),
            ("C", "Sí, sobre todo en los reposteos. La gente sube fotos con sus hijos y nos etiqueta, y está bien que "
                  "lo hagan, pero nosotros no lo compartimos."),
            ("A", "Clarísimo. Y otra cosa para este año: ¿hay algo que Carmen quiera empujar más?"),
            ("C", "Sí, Arroyo Vivo. Es el proyecto grande de este año y del que viene. La idea es plantar cinco mil "
                  "árboles nativos en la orilla del arroyo Las Piedras entre 2025 y 2026, con los cuatro viveros "
                  "comunitarios. Carmen quiere que cada jornada se vea."),
            ("A", "Buenísimo. Para eso lo mejor es tener fotos de cada jornada en el momento. ¿Las pueden subir a la "
                  "carpeta compartida el mismo día?"),
            ("C", "Sí, las sube el coordinador de voluntarios. Le digo que lo haga el domingo a la mañana, como mucho."),
            ("B", "Y si alguien graba algún video corto, mejor. Aunque sea con el celular, vertical."),
            ("C", "Dale, se los pido."),
        ],
        details=[("Fotos con menores", "La Fundación pidió que no aparezcan caras de chicos: solo de espaldas o sin que "
                  "se los reconozca. Las historias de Socios Verdes del 11/1 salen con otra foto (manos con plantines).",
                  "Una cosa sobre las historias"),
                 ("Arroyo Vivo en 2025", "Es el proyecto prioritario: 5.000 árboles nativos entre 2025 y 2026 en el "
                  "arroyo Las Piedras. La Fundación sube a la carpeta compartida las fotos de cada jornada.",
                  "Sí, Arroyo Vivo")],
        steps=[("A", "Sumar a la guía de la cuenta la regla de fotos con menores (solo de espaldas o sin que se los "
                     "reconozca, también en reposteos)."),
               ("C", "Pedir al coordinador de voluntarios que suba las fotos de cada jornada a la carpeta compartida.")],
        summary="La Fundación pidió no mostrar caras de chicos en ninguna pieza y priorizar Arroyo Vivo durante 2025.",
    ),
    "MEET-14": dict(
        d=True, pos="early",
        turns=[
            ("A", "Antes de seguir, lo de la campaña, que es lo más importante de la semana. Verano a sorbos está al "
                  "aire desde el lunes: salió el post de lanzamiento, el primer reel, las historias y ayer el carrusel "
                  "de los tres sabores. En redes viene muy bien, ya lo vieron con el reel de la pileta."),
            ("D", "De nuestro lado, la tele en Córdoba arrancó el lunes también y la vía pública está desde el 29. La "
                  "central de medios nos pasa el primer informe la semana que viene."),
            ("C", "Lo que les pido es que en los comentarios estemos muy atentos a los kiosqueros. Hay varios "
                  "preguntando cómo conseguir el producto para vender, y no quiero que queden sin respuesta."),
            ("A", "Sí, Lucía los está derivando al cero ochocientos, como acordamos, y si es un distribuidor le pide "
                  "que escriba por privado. Hasta ahora fueron cuatro o cinco."),
            ("D", "Perfecto. La meta son mil doscientos kioscos con el doscientos mililitros, así que cada kiosquero "
                  "que pregunta es un kiosco más."),
            ("A", "Otra cosa: el sábado 15 y el sábado 22 tenemos las historias del sampling, la de Carlos Paz y la de "
                  "la costanera de Rosario. Necesitamos que la agencia de BTL nos mande fotos y videos en el momento, "
                  "porque las historias salen ese mismo día."),
            ("D", "Les pido que les manden todo por WhatsApp. ¿A quién?"),
            ("A", "A mí y a Ignacio. Con eso Ignacio arma las historias en el momento y Lucía las sube."),
            ("B", "Si pueden, que graben vertical y que haya alguna toma de la heladera con los tres sabores. Con dos o "
                  "tres clips de diez segundos nos alcanza."),
            ("D", "Dale, se los paso tal cual."),
            ("C", "Y ojo con las fotos del sampling: si hay chicos tomando el bebible, no van. El de frutilla tiene "
                  "sellos."),
            ("A", "Sí, solo adultos. Ya lo hablamos con la agencia en el brief."),
        ],
        details=[("Campaña Verano a sorbos", "Al aire desde el 3/2 en redes; la TV regional de Córdoba también desde "
                  "el 3/2 y la vía pública desde el 29/1. Las consultas de kiosqueros se derivan al 0800. La meta es "
                  "llegar a 1.200 kioscos con el 200 ml.", "Antes de seguir, lo de la campaña"),
                 ("Sampling", "Historias del sampling en Villa Carlos Paz (15/2) y en la costanera de Rosario (22/2). "
                  "La agencia de BTL envía fotos y videos por WhatsApp el mismo día; en las fotos solo aparecen "
                  "adultos.", "Otra cosa: el sábado 15")],
        steps=[("D", "Pedir a la agencia de BTL que envíe fotos y videos del sampling por WhatsApp el mismo día."),
               ("B", "Armar las historias del sampling con el material del día (15/2 y 22/2).")],
        summary="Repasaron la primera semana de la campaña Verano a sorbos y coordinaron el material del sampling de "
                "Carlos Paz (15/2) y Rosario (22/2).",
    ),
    "MEET-15": dict(
        pos="mid",
        turns=[
            ("A", "Mañana sale el avance de obra de febrero. Ignacio, contá cómo quedó, que este mes es raro porque "
                  "no hay mucho para mostrar."),
            ("B", "Sí. Lo de este mes es el estudio de suelos de la torre 2: seis perforaciones de treinta metros, lo "
                  "hace un laboratorio independiente. Elegimos cinco fotos: la perforadora, las muestras de suelo en "
                  "las cajas, el técnico tomando notas, el lote desde el río y una placa de resumen."),
            ("C", "Está bien. Paula quiere que se entienda para qué sirve el estudio, porque la gente ve el lote y cree "
                  "que la obra está parada."),
            ("B", "El copy arranca justamente con eso: que con el estudio se definen las fundaciones. Si querés le "
                  "sumamos una línea más en la placa final."),
            ("C", "No, si el copy lo dice, está bien. No lo carguemos."),
            ("A", "Y una consulta, Lorena: en las historias de mañana, las de la torre uno en quince segundos, mostramos "
                  "la planta baja B. ¿Sigue disponible?"),
            ("C", "Sí, sigue. De la torre uno quedan pocas y Martín quiere empujar las de planta baja con jardín, que "
                  "son las que más cuestan. Así que perfecto que salga esa."),
            ("A", "Buenísimo. Si después Comercial nos pasa qué unidades quedan cada mes, armamos las historias con "
                  "esas."),
            ("C", "Le digo a Martín que te lo mande el primer lunes de cada mes."),
        ],
        details=[("Avance de obra de febrero", "Carrusel del 13/2 sobre el estudio de suelos de la torre 2 (seis "
                  "perforaciones de 30 metros, laboratorio independiente). El copy explica para qué sirve el estudio.",
                  "Sí. Lo de este mes"),
                 ("Torre 1", "Quedan pocas unidades; Comercial quiere empujar las de planta baja con jardín. Martín "
                  "enviará las unidades disponibles el primer lunes de cada mes.", "Sí, sigue")],
        steps=[("C", "Pedir a Martín (Comercial) que envíe las unidades disponibles de la torre 1 el primer lunes de "
                     "cada mes.")],
        summary="Revisaron el avance de obra de febrero (estudio de suelos de la torre 2) y acordaron recibir de "
                "Comercial las unidades disponibles de la torre 1 cada mes.",
    ),
    "MEET-16": dict(
        pos="end",
        turns=[
            ("C", "Facu, una consulta antes de cerrar: ¿la propuesta del lanzamiento de la torre dos me llega hoy?"),
            ("A", "Sí, hoy a la tarde te la mando. La terminamos ayer con Valeria. Va con las dos etapas que hablamos: "
                  "primero la preventa para propietarios de la torre uno y después el lanzamiento abierto, con pauta."),
            ("C", "Perfecto. El directorio quiere arrancar en julio, así que si la podemos aprobar a fin de mes, mejor."),
            ("A", "Dale. Cualquier cosa que quieras ajustar, la vemos la semana que viene y te mando una versión nueva."),
            ("C", "Genial. Y lo de la obra: el avance de mayo, el del cerco y el obrador, quedó muy bien. Paula me dijo "
                  "que le gustó. Para el carrusel del 23, el de lo que aprendimos entregando la torre uno, pide que la "
                  "obra se vea ordenada en las fotos."),
            ("B", "Sí, lo vi en la grilla. Elegimos fotos del final, con todo limpio. Y para junio, en la visita, saco "
                  "las fotos después de que acomoden el obrador. Le pido a Paula que me avise a qué hora conviene."),
            ("C", "Dale, ella está todos los martes y jueves a la mañana."),
        ],
        details=[("Propuesta torre 2", "Brote Sur envía hoy la propuesta del lanzamiento de Ribera Norte torre 2: "
                  "preventa para propietarios de la torre 1 y lanzamiento abierto con pauta. Ribera quiere arrancar en "
                  "julio y aprobarla a fin de mes.", "Sí, hoy a la tarde te la mando"),
                 ("Fotos de obra", "Paula Iriarte pide que la obra se vea ordenada en las fotos del avance mensual.",
                  "Genial. Y lo de la obra")],
        steps=[("A", "Enviar hoy la propuesta del lanzamiento de la torre 2."),
               ("B", "Coordinar con Paula Iriarte el horario de las fotos de la visita de obra de junio.")],
        summary="Brote Sur envía hoy la propuesta del lanzamiento de la torre 2 de Ribera Norte; Ribera quiere "
                "arrancar en julio.",
    ),
    "MEET-17": dict(
        d=True, pos="mid",
        turns=[
            ("C", "Antes de agosto, quiero hablar de lo del Sin Lactosa, que es lo que nos tiene a todos corriendo."),
            ("A", "Sí, dale. Para los que no estuvieron: el martes fuimos con Tomás a planta, con Diego, y vimos la "
                  "línea completa. Son cuatro productos: leche entera y descremada de un litro, el yogur bebible de "
                  "vainilla de novecientos gramos y el queso cremoso. Sale a góndola el 1 de septiembre."),
            ("D", "Sí, y el teaser lo queremos a partir del 25 de agosto, una semana antes."),
            ("A", "Exacto. Lo que propongo es adelantar el armado de la grilla de agosto: la cerramos pensando en el "
                  "lanzamiento, con el teaser adentro. La propuesta de la campaña, que va aparte, se las mando la "
                  "semana que viene, y la grilla completa sale el 28 de julio, como siempre."),
            ("C", "Me parece bien. Que agosto ya venga preparando el terreno, nada de mostrar el producto antes del 25."),
            ("D", "Y todo lo que diga sin lactosa tiene que pasar por Calidad y por Legales. El ingeniero Ferrero y "
                  "Silvia ya están avisados."),
            ("B", "Para el teaser pensábamos algo sin marca de línea: una taza de café con leche vacía, fondo celeste, "
                  "y una frase tipo hay cosas que dejaste sin querer."),
            ("C", "Me encanta. Celeste es el color de la línea, así que va perfecto."),
            ("D", "Las muestras para las fotos de producto las tienen la semana del 18, ¿les sirve?"),
            ("A", "Sí, perfecto. Las fotos las hacemos en el estudio esa misma semana."),
        ],
        details=[("Lanzamiento Sin Lactosa", "La línea (leche entera y descremada 1 L, yogur bebible de vainilla 900 g "
                  "y queso cremoso) sale a góndola el 1/9, con teaser desde el 25/8. La grilla de agosto se arma "
                  "pensando en el lanzamiento y se envía el 28/7; la propuesta de la campaña va aparte, la semana "
                  "próxima. Todo pasa por Calidad y Legales.", "Sí, dale. Para los que no estuvieron"),
                 ("Teaser y fotos", "Teaser sin marca de línea (taza vacía, fondo celeste). Diego entrega muestras la "
                  "semana del 18/8 para las fotos de producto.", "Para el teaser pensábamos")],
        steps=[("A", "Enviar la propuesta de la campaña de lanzamiento Sin Lactosa la semana próxima."),
               ("D", "Entregar muestras de la línea Sin Lactosa la semana del 18/8."),
               ("B", "Preparar el teaser sin marca de línea para el 25/8.")],
        summary="Acordaron armar la grilla de agosto pensando en el lanzamiento de la línea Sin Lactosa (1/9, teaser "
                "desde el 25/8); la propuesta de la campaña se envía la semana próxima.",
    ),
    "MEET-19": dict(
        d=True, pos="mid", hora="13:30",
        turns=[
            ("A", "Ahora, lo que más me preocupa: tenemos dos piezas de fin de mes que todavía no están aprobadas. El "
                  "carrusel del consultorio infantil, que sale el 24, y el post de obras sociales y prepagas, del 29."),
            ("C", "Sí, las dos están frenadas de nuestro lado. El del consultorio infantil tiene fotos con chicos y "
                  "no tenemos todas las autorizaciones de los padres."),
            ("D", "Tengo dos de cuatro firmadas. Las otras dos familias vienen después de las vacaciones de invierno, "
                  "así que no llego antes del 24."),
            ("A", "¿Y si usamos solo las fotos de los chicos que tienen la autorización?"),
            ("C", "Prefiero que no. Si sale el carrusel, que salga completo, con el consultorio como es. Lo esperamos."),
            ("A", "Dale. ¿Y el de obras sociales?"),
            ("C", "Ese es otro tema. Todavía no definimos con qué prepagas seguimos el segundo semestre. Hay dos que "
                  "estamos renegociando y no quiero publicar una lista que después cambia, porque la gente viene con "
                  "la captura."),
            ("A", "Entendido. Entonces hagamos así: si para el lunes 21 no tenemos el OK de las dos, no las "
                  "programamos y las pasamos a agosto. En julio salen las demás piezas como están."),
            ("C", "Me parece bien. Es mejor que salgan bien que a tiempo."),
            ("D", "Yo te aviso apenas tenga las autorizaciones, Agus."),
            ("B", "Y el carrusel ya está diseñado, así que cuando llegue el OK lo podemos programar en un día."),
        ],
        details=[("Piezas sin aprobar", "El carrusel del consultorio infantil (24/7) espera las autorizaciones de los "
                  "padres (Romina Aguilar tiene 2 de 4) y el post de obras sociales y prepagas (29/7) espera que la "
                  "clínica defina las coberturas del segundo semestre. Si no hay aprobación el 21/7, pasan a agosto.",
                  "Ahora, lo que más me preocupa")],
        steps=[("D", "Completar las autorizaciones de los padres para el carrusel del consultorio infantil."),
               ("C", "Definir la lista de obras sociales y prepagas del segundo semestre."),
               ("A", "Si no hay aprobación el 21/7, pasar las dos piezas a la grilla de agosto.")],
        summary="Dos piezas de julio quedan sin aprobar (consultorio infantil y obras sociales) y pasan a agosto si no "
                "hay OK el 21/7.",
    ),
    "MEET-18": dict(
        pos="mid",
        turns=[
            ("C", "Agus, de agosto te quería adelantar algo. La añada 2024 del Reserva Malbec llega a las vinotecas la "
                  "primera semana de agosto, y queremos que se note."),
            ("A", "Sí, lo tenemos: el 5 va un reel con Sofía presentando la añada en la sala de barricas, y el 7 las "
                  "historias del unboxing, con la caja llegando a la bodega y la primera copa."),
            ("C", "Perfecto. Sofía está encantada, aunque le da un poco de vergüenza la cámara."),
            ("B", "Lo hacemos simple: ella con la botella, dos o tres frases y planos de la sala. Si se traba, cortamos. "
                  "Lo importante es que se escuche que es un año fresco, que se nota en la fruta, que es como ella lo "
                  "describe."),
            ("C", "Sí, eso lo dice siempre. El material lo grabamos acá y se los mando la semana que viene."),
            ("A", "Buenísimo. Que sea horizontal y vertical, si puede, así tenemos para las dos cosas."),
            ("C", "Le digo. Y otra cosa: para el Día del Cabernet Sauvignon, el 28, no quiero solo una placa. Si "
                  "podemos, algo con el Reserva Cabernet."),
            ("A", "Lo vemos en la grilla de agosto, que se las mando el 28 de julio. Te propongo un post con la botella "
                  "del Reserva Cabernet sobre una barrica, y en el copy los doce meses en roble."),
            ("C", "Dale."),
        ],
        details=[("Añada 2024 del Reserva Malbec", "Llega a vinotecas la primera semana de agosto: reel con Sofía "
                  "Arrieta en la sala de barricas (5/8) e historias del unboxing (7/8). La bodega envía el material "
                  "la semana próxima.", "Agus, de agosto"),
                 ("Día del Cabernet Sauvignon", "Para el 28/8 la bodega pide una pieza con el Reserva Cabernet; se "
                  "define en la grilla de agosto.", "Le digo. Y otra cosa")],
        steps=[("C", "Enviar el material de Sofía Arrieta con la añada 2024 (horizontal y vertical)."),
               ("A", "Proponer en la grilla de agosto una pieza del Reserva Cabernet para el 28/8.")],
        summary="La bodega adelantó la llegada de la añada 2024 del Reserva Malbec (primera semana de agosto) y pidió "
                "una pieza del Reserva Cabernet para el 28/8.",
    ),
    "MEET-20": dict(
        pos="end", hora="15:30",
        turns=[
            ("A", "Y antes de cerrar, octubre. El Día de la Madre es el 19 y lo vamos a trabajar toda esa semana: la "
                  "guía de regalos el 13, el reel de madre e hija en el probador el 15 y el post del retiro en el "
                  "showroom el 17."),
            ("C", "Me encanta. Para el del probador tengo una clienta que viene siempre con su mamá, les pregunto si "
                  "quieren participar."),
            ("B", "Sería ideal, es mucho mejor que con modelos. Si dicen que sí, lo grabamos en el showroom un día de "
                  "semana a la mañana."),
            ("C", "Dale. Y en la guía de regalos pongan las tres cuotas sin interés bien grande, que es lo que más "
                  "vende en esa fecha."),
            ("A", "Anotado. Lo de las cuotas va en la portada."),
            ("C", "Ah, y Facu, una cosa: ¿mañana tengo la llamada con Carolina por lo de las facturas, no?"),
            ("A", "Sí, mañana a la tarde. Ella te explica todo, yo de eso no sé mucho."),
            ("C", "Dale, perfecto."),
        ],
        details=[("Día de la Madre", "Semana del 13 al 19/10: guía de regalos (13/10), reel de madre e hija en el "
                  "probador (15/10) y retiro en el showroom (17/10). Maleva propone una clienta y su mamá para el reel; "
                  "las cuotas sin interés van en la portada de la guía.", "Y antes de cerrar, octubre")],
        steps=[("C", "Consultar a la clienta y a su mamá si quieren participar del reel del probador (con autorización "
                     "firmada)."),
               ("B", "Coordinar la grabación del reel en el showroom.")],
        summary="Planificaron la semana del Día de la Madre (13 al 19/10).",
    ),
    "MEET-21": dict(
        d=True, pos="mid",
        turns=[
            ("A", "Nahuel, como es el primer mes del abono, quería preguntarte cómo lo ven ustedes. Más allá de los "
                  "números."),
            ("C", "Bien, muy bien. Lo que más me gusta es que ya no tenemos que pensar qué subir. Antes lo hacía yo a "
                  "la noche, cuando cerraba el taproom, y salía cualquier cosa."),
            ("D", "Y lo técnico está bien. Me pasaron todo antes y lo corregí, que era lo que más me preocupaba."),
            ("A", "Esa es la idea: todo lo que tenga un dato de cerveza, graduación, lúpulo, temperatura, pasa por vos "
                  "antes de salir."),
            ("C", "Una duda: la leyenda legal, la de beber con moderación, ¿va en todo?"),
            ("A", "En todos los posts, carruseles y reels va al final del copy. En las historias va en la última. Es "
                  "obligatoria, y además Meta a veces frena la pauta si no está."),
            ("C", "Perfecto. Ahora lo importante de octubre: el Encuentro Cervecero del Nahuel Huapi. Vamos a estar en "
                  "el stand catorce, de viernes a domingo, de cuatro de la tarde a una de la mañana."),
            ("D", "Llevamos las cinco de siempre y una experimental que estoy probando. Todavía no tiene nombre."),
            ("A", "Ya lo tenemos en la grilla: las historias del 9, el post del 10 con el stand y el reel del 13 con "
                  "cómo fue. Para el reel necesitamos que alguien grabe en el stand."),
            ("C", "Lo grabamos nosotros con el celular. ¿Qué necesitan?"),
            ("B", "Clips cortos, verticales: la canilla sirviendo, gente brindando, el stand con el banderín de noche. "
                  "Con diez o doce clips de cinco segundos armamos el reel. Y que no se vea a nadie que parezca menor."),
            ("C", "Dale. Te lo mando el domingo a la noche."),
        ],
        details=[("Primer mes del abono", "Lupular está conforme con el primer mes. Todo dato técnico (graduación, "
                  "lúpulo, temperatura) pasa por Malena Quintana antes de publicar. La leyenda legal va en todos los "
                  "copys y en la última historia.", "Nahuel, como es el primer mes"),
                 ("Encuentro Cervecero del Nahuel Huapi", "Lupular estará en el stand 14, de viernes a domingo de 16 a "
                  "1, con las cinco cervezas y una experimental. Historias (9/10), post (10/10) y reel (13/10) con "
                  "clips grabados por Lupular en el stand.", "Perfecto. Ahora lo importante de octubre")],
        steps=[("C", "Grabar clips verticales en el stand del Encuentro Cervecero y enviarlos el domingo."),
               ("B", "Armar el reel del Encuentro Cervecero para el 13/10.")],
        summary="Lupular está conforme con el primer mes del abono. Planificaron la cobertura del Encuentro Cervecero "
                "del Nahuel Huapi (stand 14).",
    ),
    "MEET-22": dict(
        d=True, pos="early", hora="09:00",
        turns=[
            ("C", "Del newsletter, ¿cuántos lo abrieron? Porque a mí me llamaron dos clientes por la membrana."),
            ("A", "Va bien, más de ochocientas aperturas en tres días, y va camino a estar entre los mejores del año. "
                  "El tema ayudó: impermeabilizar antes de las lluvias es justo lo que la gente está buscando."),
            ("C", "Bien. Y el post de hoy de la Fibrada Plus, el que dice que rinde quince por ciento más, ese lo "
                  "chequeó Marta con el fabricante."),
            ("D", "Sí, el quince por ciento es el dato de Ceibo, lo tengo por escrito. Si alguien pregunta, que lo "
                  "deriven al mostrador, que Gustavo lo explica mejor."),
            ("A", "Perfecto. Ya pasamos al número cuarenta y tres, que sale el 11 de noviembre. La idea es cierre de "
                  "obras y el cronograma de entregas de diciembre."),
            ("C", "Sí. Ese es el más importante del año para nosotros, porque los clientes tienen que saber hasta qué "
                  "día les entregamos antes del receso."),
            ("D", "El cronograma lo arma Raúl a fin de mes. Te lo paso apenas lo tenga, Facu."),
            ("A", "Dale. Además pensamos una sección con los productos que sumaron este año, con foto y código."),
            ("D", "Son ocho. Te los mando con código y foto, así no hay errores."),
            ("C", "Y la obra del mes que sea la de la Administración Ferreyra, las fachadas. Están contentos y "
                  "aceptaron salir."),
            ("B", "Buenísimo. ¿Tienen fotos del antes y después?"),
            ("C", "Las tiene el vendedor de la zona. Te las pido."),
        ],
        details=[("Newsletter N° 42", "Enviado el 14/10 (Impermeabilizar antes de las lluvias): más de 800 aperturas "
                  "al día de la reunión. El dato de rendimiento de Ceibo Membrana Fibrada Plus (15%) está confirmado "
                  "por el fabricante.", "Va bien, más de ochocientas"),
                 ("Newsletter N° 43", "Sale el 11/11: cronograma de reparto de diciembre (lo arma Raúl Sequeira a fin "
                  "de mes), los ocho productos sumados en 2025 (Marta Quiroga envía códigos y fotos) y la obra del mes: "
                  "fachadas de la Administración Ferreyra.", "Perfecto. Ya pasamos al número cuarenta y tres")],
        steps=[("D", "Enviar el cronograma de reparto de diciembre y los ocho productos nuevos con código y foto."),
               ("C", "Pedir al vendedor de la zona las fotos de antes y después de las fachadas de la Administración "
                     "Ferreyra."),
               ("A", "Armar el newsletter N° 43 para el 11/11.")],
        summary="El newsletter N° 42 va por más de 800 aperturas. Definieron el contenido del N° 43 (11/11): "
                "cronograma de entregas de diciembre, productos nuevos y la obra de la Administración Ferreyra.",
    ),
    "MEET-23": dict(
        d=True, pos="mid", hora="13:30",
        turns=[
            ("A", "Mañana sale el testimonio de Marta, la paciente de sesenta y ocho años. Romina, ¿está todo bien "
                  "con el consentimiento?"),
            ("D", "Sí, firmó el consentimiento cuando vino a la última consulta. Lo tengo en el archivo. Y la foto la "
                  "sacamos en la sala de espera, sin nada clínico."),
            ("C", "Y el doctor Bianchi leyó el texto, que es el que hizo el caso. Es la regla: si nombramos a un "
                  "profesional, lo lee antes."),
            ("A", "Perfecto. El texto es corto: que usaba una prótesis removible que se le movía, que le hicieron una "
                  "fija sobre implantes y la frase de ella, volví a comer asado con mis nietos."),
            ("C", "Esa frase la dijo tal cual, en la consulta. Está contentísima. Me preguntó si lo puede compartir."),
            ("A", "Claro, que lo comparta. Y si deja un comentario, Lucía le responde."),
            ("C", "Otra cosa. Para noviembre, ¿podemos hacer algo de implantes? Es lo que más nos consultan y casi no "
                  "lo mostramos."),
            ("B", "Sí. Podemos hacer un carrusel paso a paso, con ilustraciones, sin fotos clínicas, como el de "
                  "conducto que anduvo bien."),
            ("C", "Me gusta. Sin precios, como siempre."),
            ("A", "Sin precios. Lo vemos con la grilla de noviembre."),
        ],
        details=[("Testimonio del 21/10", "La paciente firmó el consentimiento (lo guarda Romina Aguilar) y el Dr. "
                  "Bianchi revisó el texto. La foto es en la sala de espera, sin imágenes clínicas.",
                  "Mañana sale el testimonio"),
                 ("Implantes", "La clínica pide más contenido de implantes; Brote Sur propone un carrusel ilustrado "
                  "paso a paso, sin fotos clínicas ni precios.", "Otra cosa. Para noviembre")],
        steps=[("B", "Proponer un carrusel ilustrado de implantes (sin fotos clínicas ni precios).")],
        summary="Confirmaron el consentimiento del testimonio del 21/10 y la clínica pidió más contenido sobre "
                "implantes.",
    ),
    "MEET-25": dict(
        d=True, pos="mid",
        turns=[
            ("A", "El viernes 14 es el cumpleaños: Lupular cumple ocho años. Camila, ¿contás cómo lo pensamos?"),
            ("B", "Sí. La idea es una foto de la primera olla, la de cincuenta litros, al lado de uno de los "
                  "fermentadores de ahora. Y el copy cuenta la historia: que empezaron en un garage de Melipal y hoy "
                  "están en el taproom y en catorce bares."),
            ("C", "Me encanta. La olla la tengo en mi casa, la traigo el lunes a la fábrica para la foto."),
            ("D", "Y la foto sáquenla con el fermentador tres, que está limpio. El cuatro está en limpieza esta semana."),
            ("B", "Anotado, el tres."),
            ("C", "Ese sábado hacemos happy hour todo el día. ¿Lo podemos poner en el post?"),
            ("A", "Sí, ya está en el copy: este sábado, happy hour todo el día. Y ese mismo viernes salen historias del "
                  "taproom en vivo, así que si hay movimiento, mejor."),
            ("D", "Las historias las vi, están bien desde lo técnico."),
            ("A", "Y diciembre: les adelanto que vamos con las cajas de regalo el 19 y los horarios de fiestas el 24. "
                  "La grilla se las mando el 25 de noviembre."),
            ("C", "Para los horarios todavía no sabemos si abrimos el 24. Te confirmo a mitad de diciembre."),
        ],
        details=[("Lupular cumple 8 años", "Post del 14/11 con la primera olla de 50 litros al lado de un fermentador "
                  "actual (el 3; el 4 está en limpieza) y la historia desde el garage de Melipal. Happy hour todo el día "
                  "el sábado.", "El viernes 14 es el cumpleaños"),
                 ("Diciembre", "Cajas de regalo (19/12) y horarios de fiestas (24/12); Lupular confirma a mitad de "
                  "diciembre si abre el 24.", "Y diciembre: les adelanto")],
        steps=[("C", "Llevar la primera olla a la fábrica para la foto del aniversario."),
               ("C", "Confirmar a mitad de diciembre los horarios de fiestas.")],
        summary="Prepararon el post del octavo aniversario de Lupular (14/11).",
    ),
    "MEET-24": dict(
        d=True, pos="mid",
        turns=[
            ("A", "Lo más importante de este mes es la sesión en el tambo de Marta, en Las Varillas. Rocío, contá cómo "
                  "lo tenemos."),
            ("B", "Sí. Vamos con Nicolás la semana que viene, si no llueve. La idea es llegar para el primer ordeñe, "
                  "que es a las cuatro y media, y quedarnos hasta el mediodía. Fotos y video: la manga de ordeñe de "
                  "madrugada, Marta con las vacas, la cocina, el mate."),
            ("C", "Marta está encantada. Lleva treinta y un años en el tambo y nunca nadie le pidió una foto. Ya firmó "
                  "la autorización de imagen con nosotros."),
            ("D", "Y el tambo está en regla, lo visitó Calidad el mes pasado. Que no se vea ningún equipo que no sea el "
                  "de ordeñe, nada más."),
            ("B", "Perfecto. Con ese material tenemos para varios meses: el post de presentación de Marta, historias "
                  "del detrás de escena y un reel más largo para el verano."),
            ("C", "Y no lo usen todo de golpe. Quiero que Marta aparezca varias veces en el año, que la gente la "
                  "conozca."),
            ("A", "Esa es la idea. Lo primero sale en diciembre: el detrás de escena en historias y el post de Marta."),
            ("D", "Otra cosa, de producto: la ricota de quinientos gramos sigue sin stock y no vuelve este año. "
                  "Sáquenla de todo lo de diciembre."),
            ("A", "Anotado, nada de ricota de quinientos hasta que nos avises."),
        ],
        details=[("Sesión en el tambo", "Rocío Benítez y Nicolás Herrera viajan la semana próxima a Las Varillas para "
                  "la sesión con Marta (31 años en el tambo; firmó la autorización de imagen). El material se usa en "
                  "varias piezas a lo largo del año; lo primero sale en diciembre.", "Lo más importante de este mes"),
                 ("Ricota de 500 g", "Sigue sin stock y no vuelve en 2025: no se incluye en la grilla de diciembre.",
                  "Otra cosa, de producto")],
        steps=[("B", "Hacer la sesión de fotos y video en el tambo de Marta (Las Varillas) con Nicolás Herrera."),
               ("A", "Sacar la ricota de 500 g de la grilla de diciembre.")],
        summary="Planificaron la sesión en el tambo de Marta (Las Varillas) y Lácteos confirmó que la ricota de 500 g "
                "no vuelve en 2025.",
    ),
    "MEET-28": dict(
        pos="mid",
        turns=[
            ("C", "Che, una cosa: ya estamos pensando en el verano. Desde enero viene mucha gente al taproom, y la "
                  "terraza a la tarde explota."),
            ("A", "Lo tenemos: el 2 de enero arranca la temporada de verano con un post de la terraza. Necesitaríamos "
                  "fotos nuevas, porque las que tenemos son del verano pasado."),
            ("C", "Sí, lo vi en el comentario. La semana que viene hay un día lindo y sacamos con gente, a la tarde."),
            ("B", "Si pueden, que se vean las canillas y el lago de fondo. Y gente adulta, claramente adulta."),
            ("C", "Dale. Y para las fiestas, las cajas de regalo salen el 19, ¿no? Son tres: cuatro latas con vaso, "
                  "seis latas con vaso y la caja Male, con las cinco y una experimental."),
            ("A", "Sí, el 19. ¿Hasta cuándo hacen envíos?"),
            ("C", "Hasta el 23, solo dentro de Bariloche. Y retiro en el taproom."),
            ("A", "Anotado. Y los horarios de fiestas, el 24, ¿ya los tienen?"),
            ("C", "Sí: el 24 y el 31 abrimos hasta las seis de la tarde, el 25 y el 1 cerrado."),
        ],
        details=[("Temporada de verano", "El 2/1 sale el post de inicio de temporada; Lupular envía fotos nuevas de la "
                  "terraza con gente la semana próxima.", "Che, una cosa: ya estamos pensando en el verano"),
                 ("Fiestas", "Cajas de regalo (19/12): cuatro latas y vaso, seis latas y vaso, y la caja Male; retiro "
                  "en el taproom o envío dentro de Bariloche hasta el 23/12. Horarios: 24 y 31/12 hasta las 18; 25/12 "
                  "y 1/1 cerrado.",
                  "Dale. Y para las fiestas")],
        steps=[("C", "Enviar fotos nuevas de la terraza con gente."),
               ("A", "Incluir en las historias del 24/12 los horarios de fiestas confirmados.")],
        summary="Lupular envía fotos nuevas para la temporada de verano y confirmó los horarios de fiestas.",
    ),
    "MEET-27": dict(
        d=True, pos="early",
        turns=[
            ("A", "Elena, ya que estás: el reel del jueves, el de un día con vos en Enoturismo, es el que mejor anduvo "
                  "de la semana, por lejos."),
            ("D", "Me lo mandó media bodega. Mi mamá lo compartió en todos los grupos."),
            ("C", "Y se notó en las reservas. El fin de semana tuvimos más consultas de visitas que nunca."),
            ("D", "Por eso les pedí en la grilla que en todo lo de visitas pongan el WhatsApp de reservas. La gente no "
                  "lee el link de la bio, escribe al WhatsApp."),
            ("A", "Sí, ya lo sumamos en el post del sábado y lo vamos a poner en todo lo de Enoturismo de acá en "
                  "adelante."),
            ("C", "Y otra cosa: el granizo. El carrusel de qué hacemos cuando cae anduvo muy bien, y mañana sale el "
                  "reel de las mallas. Ramón está contento porque nadie entiende para qué son."),
            ("B", "En el reel lo explica él mismo, en treinta segundos. Quedó muy claro."),
            ("C", "Ah, y en enero tenemos que hablar de Vendimia. Queremos algo más grande que el año pasado, con la "
                  "cosecha y la gente de la finca."),
            ("A", "Dale. A mediados de enero les mandamos una propuesta y la vemos juntos."),
        ],
        details=[("Reel de Enoturismo", "El reel «Un día con Elena, de Enoturismo» (4/12) fue lo mejor de la semana y "
                  "trajo consultas de visitas. El WhatsApp de reservas va en todas las piezas de Enoturismo.",
                  "Elena, ya que estás"),
                 ("Vendimia 2026", "La bodega quiere una campaña más grande que la de 2025, con la cosecha y la gente "
                  "de la finca. Brote Sur envía una propuesta a mediados de enero.", "Ah, y en enero")],
        steps=[("A", "Sumar el WhatsApp de reservas a todas las piezas de Enoturismo."),
               ("A", "Enviar a mediados de enero la propuesta de Vendimia 2026.")],
        summary="El reel de Enoturismo con Elena Godoy trajo consultas de visitas; la bodega pidió una propuesta para "
                "Vendimia 2026 a mediados de enero.",
    ),
    # ------------------------------------------------------------ 2026
    "MEET-30": dict(
        pos="mid",
        open=[("A", "Buen día, feliz año. ¿Me escuchan?"),
              ("C", "Hola, Facu. Feliz año. Sí, te escucho perfecto. ¿Descansaron algo?"),
              ("A", "Algo, unos días. ¿Ustedes?"),
              ("C", "Poco. Entre las jornadas de verano en la huerta y el riego, enero es de los meses más movidos."),
              ("B", "Hola, feliz año.")],
        turns=[
            ("C", "Les dejé varios comentarios en la grilla de enero. El más importante: el número de árboles cambió. "
                  "Ya son dos mil ciento cincuenta plantados, actualícenlo donde aparezca."),
            ("A", "Sí, lo vimos. Lo cambiamos en todo lo que viene. Lo que ya salió queda como estaba."),
            ("C", "Está bien. Y cuando publiquen el de voluntariado avísenme, que lo compartimos en el grupo de "
                  "voluntarios. Ahí son como cuatrocientos."),
            ("A", "Dale, te aviso por WhatsApp el mismo día."),
            ("B", "Y en el balance de Arroyo Vivo, el carrusel del 22, la frase de Marta va en la última placa, como "
                  "pediste."),
            ("C", "Genial. Se va a emocionar."),
            ("A", "Una consulta, Inés: lo de los quince años, la propuesta que les mandamos en diciembre, ¿lo pudo ver "
                  "Carmen?"),
            ("C", "Sí, lo vio. Lo lleva a la comisión directiva de este mes, como te había dicho. Te aviso apenas "
                  "tenga respuesta. Igual, pase lo que pase, en abril vamos a querer algo en redes."),
            ("A", "Perfecto. Eso lo podemos hacer dentro del abono, en la grilla de abril."),
            ("C", "Y febrero: el 2 es el Día de los Humedales. El arroyo es un humedal, así que vamos con Arroyo Vivo."),
            ("A", "Ya está en la grilla de febrero, que se las mando el 27."),
        ],
        details=[("Comentarios de la grilla", "Actualizar el número de árboles plantados (2.150) en todo lo que viene; "
                  "avisar a la Fundación cuando sale la pieza de voluntariado para compartirla en el grupo; la frase de "
                  "Marta va en la última placa del balance de Arroyo Vivo (22/1).", "Les dejé varios comentarios"),
                 ("15 años", "Carmen Lozano lleva la propuesta de diciembre a la comisión directiva de enero. En "
                  "cualquier caso, en abril habrá contenido en redes dentro del abono.",
                  "Una consulta, Inés")],
        steps=[("A", "Avisar a la Fundación por WhatsApp cuando se publique la pieza de voluntariado."),
               ("C", "Informar la respuesta de la comisión directiva sobre la propuesta de los 15 años.")],
        summary="La Fundación actualizó a 2.150 los árboles plantados. La propuesta de los 15 años se trata en la "
                "comisión directiva de enero.",
    ),
    "MEET-29": dict(
        d=True, pos="mid", hora="13:30",
        turns=[
            ("C", "Les quiero contar tres novedades de los próximos meses, así las tienen en la grilla."),
            ("A", "Dale."),
            ("C", "La primera: en febrero llega el escáner intraoral. Las impresiones dejan de ser con pasta. Es una "
                  "inversión grande y quiero que se comunique bien, sin precios."),
            ("A", "Ya lo pusimos en la grilla de febrero: el 4 sale el post del escáner, con una foto en uso y el "
                  "modelo en 3D en la pantalla. Sin la cara del paciente."),
            ("C", "Perfecto. La segunda: desde marzo atendemos los sábados, de nueve a una. Arrancamos el 7."),
            ("D", "Y la tercera es mía: desde marzo mandamos recordatorios de turnos por WhatsApp. Hoy se pierden "
                  "muchos turnos porque la gente se olvida."),
            ("B", "Para eso podemos hacer un carrusel explicando cómo funciona: qué mensaje te llega, cuándo, y qué "
                  "tenés que responder para confirmar."),
            ("D", "Sí, eso. Que la gente sepa que es de la clínica y no un mensaje trucho."),
            ("A", "Lo de los sábados y los recordatorios va en la grilla de marzo, la primera semana. ¿Les parece?"),
            ("C", "Sí. Y una cosa del copy: en todo lo de tratamientos no usen indoloro. Con anestesia local. Es lo "
                  "que corresponde."),
            ("B", "Anotado. Lo tengo en cuenta desde la grilla de febrero."),
        ],
        details=[("Novedades de la clínica", "Escáner intraoral desde febrero (post el 4/2, sin precios ni cara del "
                  "paciente); atención los sábados de 9 a 13 desde el 7/3; recordatorios de turnos por WhatsApp desde "
                  "marzo, con un carrusel que explica cómo funcionan.", "Les quiero contar tres novedades"),
                 ("Copy de tratamientos", "No usar «indoloro»: «con anestesia local».", "Sí. Y una cosa del copy")],
        steps=[("A", "Incluir los sábados y los recordatorios por WhatsApp en la primera semana de la grilla de marzo."),
               ("B", "Reemplazar «indoloro» por «con anestesia local» en las piezas de tratamientos.")],
        summary="La clínica adelantó el escáner intraoral (febrero), la atención de los sábados desde el 7/3 y los "
                "recordatorios por WhatsApp desde marzo.",
    ),
    "MEET-31": dict(
        d=True, pos="end",
        turns=[
            ("A", "Y lo último, que es lo que más queremos mostrarles. En el reporte de enero lo adelantamos: los posts "
                  "de Marta y de la familia Bustos fueron de lo más comentado. Con Rocío armamos una propuesta de "
                  "serie. Rocío, ¿contás?"),
            ("B", "Sí. La serie se llama Origen. Son capítulos mensuales sobre la gente que está detrás de la leche: "
                  "los tambos, la planta, el laboratorio. Cada capítulo es un reel de un minuto, con entrevista y "
                  "subtítulos, y alrededor van posts e historias."),
            ("C", "Me encanta el nombre."),
            ("B", "El primero ya lo tenemos casi hecho: el reel de un día en el tambo con Marta, con lo que filmó "
                  "Nicolás en noviembre. Sale el 13 de marzo. Para los siguientes necesitamos filmar: la idea es ir en "
                  "abril a Las Varillas, con la familia de Marta, y a Pozo del Molle, con los Bustos."),
            ("D", "Los Bustos van a decir que sí seguro. El abuelo está orgulloso de que su nieta se quedó en el tambo."),
            ("C", "¿Y esto entra en el abono o es aparte?"),
            ("A", "Entra en el abono. Cada capítulo es uno de los reels del mes, no suma piezas. Lo que sí necesitamos "
                  "es que nos ayuden con los permisos y con la logística en los tambos."),
            ("C", "Eso lo vemos con Diego. Mandame la propuesta por escrito, que la quiero mostrar en Dirección, pero "
                  "por mí es un sí."),
            ("A", "Te la mando esta semana. Y en la grilla de marzo ya va el primer capítulo."),
            ("D", "Y en la de marzo, el post de Marta del Día de la Mujer, ¿con qué foto va?"),
            ("B", "Con la de la sesión de noviembre, Marta en la manga con el sol de frente. Nada de stock."),
        ],
        details=[("Serie «Origen»", "Rocío Benítez presentó la serie: capítulos mensuales (reel de un minuto con "
                  "entrevista) sobre los tambos, la planta y el laboratorio. El primero es el reel con Marta del 13/3 "
                  "(material de noviembre); los rodajes en Las Varillas y Pozo del Molle serían en abril. Entra en el "
                  "abono (un reel del mes por capítulo). Gabriela Funes lo lleva a Dirección.",
                  "Y lo último, que es lo que más queremos"),
                 ("Día de la Mujer", "El post de Marta (8/3) usa la foto de la sesión de noviembre.",
                  "Y en la de marzo, el post de Marta")],
        steps=[("A", "Enviar por escrito la propuesta de la serie «Origen» esta semana."),
               ("D", "Coordinar con los tambos de Las Varillas y Pozo del Molle los permisos para los rodajes de abril.")],
        summary="Brote Sur presentó la serie «Origen» (capítulos mensuales sobre los tambos y la planta, dentro del "
                "abono); Lácteos la lleva a Dirección.",
    ),
    "MEET-32": dict(
        pos="mid", hora="15:30",
        turns=[
            ("C", "Facu, les quiero pedir dos cosas de proceso, porque esta semana me pasó algo con un precio."),
            ("A", "Dale."),
            ("C", "Las zapatillas de cuero de Brava aumentaron el lunes, y en la grilla estaba el precio viejo. Si eso "
                  "sale, después me reclaman en el chat. Entonces: el día antes de publicar algo con precio, "
                  "chequeen la web. Siempre."),
            ("B", "Hecho. Lo reviso yo el día anterior, cada vez, y si cambió te aviso antes de programar."),
            ("C", "Gracias. Y lo otro: los videos. Antes de subir un reel, mandame el video final. No quiero "
                  "sorpresas con un talle que no hay o una prenda que ya se agotó."),
            ("A", "Dale. Te lo mandamos por WhatsApp veinticuatro horas antes. Si no respondés, ¿lo subimos igual?"),
            ("C", "Si no respondo, súbanlo. Pero en general respondo."),
            ("A", "Perfecto. Y del carrusel del miércoles, el de un día en Maleva, la portada ya va sin la cara de la "
                  "modelo, como pediste."),
            ("C", "Genial. La sale de verano, la segunda etapa del 20, es hasta cincuenta por ciento en lino, mallas y "
                  "sandalias. Quedan pocos talles y no se reponen, que se entienda eso."),
            ("B", "Está en el copy, textual: quedan pocos talles y no se reponen."),
        ],
        details=[("Precios y videos", "Antes de publicar una pieza con precio, Brote Sur chequea la web el día "
                  "anterior. Los reels se envían por WhatsApp a Martina Quiroga 24 horas antes; si no responde, se "
                  "publican.", "Facu, les quiero pedir dos cosas"),
                 ("Sale de verano", "Segunda etapa el 20/2: hasta 50% en lino, mallas y sandalias, sin reposición de "
                  "talles.", "Genial. La sale de verano")],
        steps=[("B", "Chequear en la web el precio de cada pieza el día anterior a publicar."),
               ("A", "Enviar cada reel final por WhatsApp 24 horas antes de publicarlo.")],
        summary="Maleva pidió chequear los precios en la web el día anterior y ver cada reel antes de publicarlo.",
    ),
    "MEET-33": dict(
        pos="mid",
        turns=[
            ("C", "Les quiero adelantar lo de marzo y lo de abril, que vienen cargados."),
            ("A", "Dale. Marzo lo tenemos casi listo; la grilla sale el 24."),
            ("C", "En marzo arranca la segunda etapa de Arroyo Vivo, y Escuelas Verdes llega a sesenta escuelas. Son "
                  "las dos noticias del mes."),
            ("A", "Están las dos: Arroyo Vivo el 2 y las sesenta escuelas el 11. En el de escuelas sumamos el hashtag "
                  "de Arroyo Vivo, porque muchas escuelas plantan en el arroyo."),
            ("C", "Perfecto. Y para el Día de los Bosques, el 21, ¿podemos usar la foto de la garza que mandó Lucas? "
                  "Es la mejor foto que tenemos del arroyo."),
            ("B", "Sí, la vimos, es hermosa. Solo necesitamos que Lucas nos confirme que la podemos usar con su "
                  "nombre."),
            ("C", "Le escribo hoy. Lucas es el de los primeros cien árboles, se va a poner contento."),
            ("C", "Y abril: son los quince años de la Fundación. Carmen quiere algo simple en redes, nada "
                  "grandilocuente. Una línea de tiempo con fotos de archivo, desde la primera huerta."),
            ("B", "Un carrusel de seis o siete placas, de 2011 a hoy, puede funcionar muy bien. ¿Tienen fotos de los "
                  "primeros años?"),
            ("C", "Pocas, pero hay. En abril de 2011 eran seis vecinos con una huerta. Te las junto y las subo a la "
                  "carpeta."),
            ("A", "Dale. Y en el mismo mes, unas historias de agradecimiento a los Socios Verdes, con un video de "
                  "Carmen."),
            ("C", "A Carmen no le gusta la cámara, pero por los quince años lo hace."),
        ],
        details=[("Marzo", "Segunda etapa de Arroyo Vivo (2/3), Escuelas Verdes llega a 60 escuelas (11/3, con "
                  "#ArroyoVivo) y Día de los Bosques (21/3) con la foto de la garza de Lucas, si él autoriza el uso con "
                  "su nombre.", "En marzo arranca"),
                 ("15 años de la Fundación", "En abril, un carrusel con la línea de tiempo 2011-2026 y fotos de archivo "
                  "(la Fundación las sube a la carpeta) e historias de agradecimiento a los Socios Verdes con un video "
                  "de Carmen Lozano.", "Y abril: son los quince años")],
        steps=[("C", "Pedir a Lucas autorización para usar su foto de la garza con su nombre."),
               ("C", "Subir a la carpeta compartida las fotos de archivo desde 2011."),
               ("B", "Armar el carrusel de la línea de tiempo de los 15 años.")],
        summary="Adelantaron los contenidos de marzo (Arroyo Vivo, 60 escuelas, Día de los Bosques) y de abril (15 años "
                "de la Fundación).",
    ),
    "MEET-34": dict(
        d=True, pos="mid",
        turns=[
            ("A", "Hoy salieron las historias de que volvió la ricota. Diego, ¿ya está en todos lados?"),
            ("D", "Sí, ya está en todos lados, también en Buenos Aires."),
            ("C", "Quiero aprovechar para preguntar por la serie de treinta segundos: ¿sigue en mayo? Porque en "
                  "Dirección me preguntaron."),
            ("A", "Sí, sigue: los dos reels de la serie van en la grilla de mayo, como en marzo y abril. Uno es "
                  "justo con ricota, huevos revueltos con ricota, y el otro un mug cake de dulce de leche."),
            ("C", "Perfecto. Va muy bien la serie, la gente la espera."),
            ("D", "Y en mayo vuelve el doscientos de frutilla. Llega a góndola la semana del 11, así que nada antes "
                  "del 12."),
            ("B", "Lo tenemos así: el 8 salen historias con cuenta regresiva, sin mostrar el envase de frente, y el post "
                  "de que volvió sale el 13."),
            ("D", "Perfecto. Les mando muestras de los tres sabores para la foto."),
            ("A", "Y esta semana tenemos los rodajes de Origen. El miércoles estamos en Las Varillas con la familia de "
                  "Marta y el jueves en Pozo del Molle con los Bustos. Va Nicolás con Santiago, que arma las "
                  "entrevistas."),
            ("B", "Las preguntas ya se las mandé a Diego para que las vean."),
            ("D", "Las vi, están bien. Solo eviten preguntar por precios de la leche, que es un tema sensible con los "
                  "productores."),
            ("B", "Anotado. Nada de precios."),
        ],
        details=[("Ricota y frutilla", "La ricota de 500 g ya está en todas las plazas. El 200 ml de frutilla llega a góndola la semana del 11/5: cuenta regresiva el 8/5 y post el "
                  "13/5. Diego Arce envía muestras.", "Hoy salieron las historias"),
                 ("Serie «30 segundos»", "Sigue en mayo con dos reels (huevos revueltos con ricota y mug cake de dulce "
                  "de leche).", "Sí, sigue"),
                 ("Rodajes de «Origen»", "Miércoles 15/4 en Las Varillas y jueves 16/4 en Pozo del Molle (Nicolás "
                  "Herrera y Santiago Aguirre). En las entrevistas no se pregunta por el precio de la leche.",
                  "Y esta semana tenemos los rodajes")],
        steps=[("D", "Enviar muestras del 200 ml (tres sabores) para la foto de mayo."),
               ("B", "Hacer las entrevistas de «Origen» sin preguntas sobre el precio de la leche.")],
        summary="Confirmaron que la serie «30 segundos» sigue en mayo y repasaron la vuelta de la ricota y del 200 ml "
                "de frutilla; esta semana se filman los capítulos de «Origen» en Las Varillas y Pozo del Molle.",
    ),
    "MEET-36": dict(
        pos="early",
        turns=[
            ("C", "Antes de seguir: Comercial me confirmó el número. Al 15 de junio son treinta y cuatro reservas en "
                  "Ribera Sur."),
            ("A", "Excelente. El objetivo era treinta para fin de junio, así que ya está superado."),
            ("C", "Sí, en el directorio están contentos. La sala sigue llena los fines de semana."),
            ("A", "Por eso el jueves sale el post de las treinta y cuatro familias. Santiago, ¿cómo quedó el copy?"),
            ("B", "Corto: gracias a las treinta y cuatro familias que reservaron en la preventa de Ribera Sur, y que "
                  "seguimos con precio de lanzamiento hasta agosto. Nada más."),
            ("C", "Está bien. Martín ya lo vio, el dato es al 15. Si para el jueves hay alguna más, no importa, que "
                  "quede treinta y cuatro."),
            ("A", "Dale. Y los turnos online de la sala, que salen hoy, también van a ayudar."),
            ("C", "Sí, la gente llegaba sin turno y se armaba fila. Con la landing se ordena."),
        ],
        details=[("Reservas de Ribera Sur", "34 reservas al 15/6, por encima del objetivo de 30 para fin de junio. El "
                  "post del 18/6 usa el dato al 15/6 y menciona el precio de lanzamiento hasta agosto.",
                  "Antes de seguir: Comercial me confirmó")],
        steps=[],
        summary="Ribera Sur lleva 34 reservas al 15/6, por encima del objetivo de 30 para fin de junio.",
    ),
    "MEET-38": dict(
        d=True, pos="mid",
        turns=[
            ("D", "Una corrección importante en el de la temporada de nieve: la IPA tiene seis coma dos, no seis coma "
                  "cinco. Lo marqué en la grilla."),
            ("B", "Sí, ya está corregido. Perdón, lo tomamos de la ficha vieja."),
            ("D", "La ficha vieja es de la receta anterior. Les mando la nueva hoy, así no vuelve a pasar."),
            ("C", "Y el Mundial: el primer partido en el taproom anduvo muy bien. Estuvo lleno."),
            ("A", "Buenísimo. El post del 11 también anduvo bien. ¿Quieren que sumemos algo para los partidos que "
                  "vienen?"),
            ("C", "Sí, historias el día del partido, sin post. Y que salgan a la tarde, a la mañana acá nadie piensa "
                  "en cerveza."),
            ("A", "Dale, historias a la tarde los días de partido."),
            ("C", "Otra cosa, para adelantarte. Para la primavera queremos sacar una cerveza de temporada con rosa "
                  "mosqueta. La mosqueta la juntamos en abril y Male la está probando."),
            ("D", "Todavía estamos con las pruebas. Si sale como quiero, es una cerveza rosa, liviana."),
            ("C", "Cuando tengamos la fecha te pido una propuesta para el lanzamiento, porque va a ser algo más que "
                  "un post."),
            ("A", "Buenísimo. Avisanos con tiempo y la armamos."),
        ],
        details=[("Ficha técnica", "La IPA tiene 6,2% de graduación (no 6,5). Malena Quintana envía hoy la ficha "
                  "técnica actualizada.", "Una corrección importante"),
                 ("Mundial", "El primer partido en el taproom anduvo bien; siguen historias los días de partido, a la "
                  "tarde.", "Y el Mundial"),
                 ("Cerveza de temporada", "Lupular prepara para la primavera una cerveza de temporada con rosa "
                  "mosqueta (cosechada en abril). Pedirá una propuesta de lanzamiento cuando tenga fecha.",
                  "Otra cosa, para adelantarte")],
        steps=[("D", "Enviar la ficha técnica actualizada de las cervezas."),
               ("A", "Programar historias a la tarde los días de partido.")],
        summary="Corrigieron la graduación de la IPA (6,2%). Lupular adelantó una cerveza de temporada con rosa "
                "mosqueta para la primavera.",
    ),
    "MEET-35": dict(
        d=True, pos="end",
        turns=[
            ("A", "Y lo último: la propuesta del Día del Niño, la de la merienda más larga, que les mandamos el 13. "
                  "¿La pudieron ver?"),
            ("C", "Sí, la vi. Me encanta. La presenté en Dirección el jueves y les gustó mucho."),
            ("A", "Para que quede claro de nuestro lado: toda la campaña le habla a los adultos. Nada de chicos como "
                  "protagonistas, ni personajes, ni nada que apunte a ellos, por los sellos."),
            ("D", "Sí, es la ley de etiquetado. Silvia, de Legales, ya la leyó y está de acuerdo con el enfoque."),
            ("C", "Lo único que me falta es la firma de Compras. Mañana te confirmo, Agus. Pero está todo bien."),
            ("A", "Perfecto. Si mañana tenemos el OK, el arranque de producción es la semana que viene, y la campaña "
                  "sale a fines de julio, con el domingo 16 de agosto como día fuerte."),
            ("B", "La idea de la merienda que se estira toda la tarde funciona muy bien en copy. Ya tenemos el claim y "
                  "los primeros textos."),
            ("C", "Y del capítulo tres de Origen, el de los Bustos, me escribió la nieta. Lo compartió toda la familia."),
            ("A", "Sí, anduvo muy bien. El cuatro, el del veterinario de la cuenca, sale el 15 de julio."),
        ],
        details=[("Campaña Día del Niño", "Lácteos aprobó en Dirección la propuesta «La merienda más larga» (enviada el "
                  "13/6); falta la firma de Compras y Gabriela Funes confirma mañana. La campaña habla solo a adultos "
                  "(ley de etiquetado) y Legales está de acuerdo. Sale a fines de julio; el día fuerte es el 16/8.",
                  "Y lo último: la propuesta del Día del Niño"),
                 ("Serie «Origen»", "El capítulo 3 (familia Bustos) tuvo muy buena respuesta; el 4 (el veterinario de "
                  "la cuenca) sale el 15/7.", "Y del capítulo tres")],
        steps=[("C", "Confirmar mañana la aprobación de la campaña del Día del Niño."),
               ("A", "Arrancar la producción de «La merienda más larga» la semana próxima, con la aprobación.")],
        summary="Lácteos aprobó en Dirección la campaña del Día del Niño «La merienda más larga»; Gabriela Funes "
                "confirma mañana.",
    ),
    "MEET-37": dict(
        pos="mid", hora="15:30",
        turns=[
            ("C", "Una cosa de la semana que viene: el post del perchero de las devoluciones. El color de la foto no es "
                  "el real, el abrigo es más verde. ¿Se puede corregir?"),
            ("B", "Sí, lo corrijo con la foto del producto de la web al lado, para que quede igual."),
            ("C", "Gracias. Con la ropa el color es todo. Si no es el mismo, me lo devuelven."),
            ("A", "Y de lo que viene: la temporada de nieve. Mañana sale el carrusel de la valija para la nieve y el "
                  "sábado el reel de las botas de lluvia. ¿Hay stock para todo lo que mostramos?"),
            ("C", "De las botas sí. De la campera de la valija quedan pocos talles, así que si se agota, saco el link "
                  "de la bio."),
            ("A", "Dale. Y el calculador de talles que salió la semana pasada, ¿se nota en las consultas?"),
            ("C", "Sí, bajaron las preguntas de talles. Lucía me dijo que ahora mandan el link y listo."),
            ("A", "Para julio, el Día del Amigo va con los anillos para compartir, el 20."),
            ("C", "Perfecto. Esos son de una marca nueva, Piedra Negra. Les mando fotos de producto."),
        ],
        details=[("Color de la foto", "El post del perchero de las devoluciones (29/6) se corrige para que el color "
                  "coincida con la foto de la web.", "Una cosa de la semana que viene"),
                 ("Temporada de nieve", "Carrusel de la valija para la nieve (25/6) y reel de las botas de lluvia "
                  "(27/6); si se agota la campera, Maleva saca el link de la bio. El calculador de talles bajó las "
                  "consultas.", "Y de lo que viene: la temporada de nieve")],
        steps=[("B", "Corregir el color de la foto del post del 29/6."),
               ("C", "Enviar las fotos de producto de los anillos de Piedra Negra para el Día del Amigo.")],
        summary="Maleva pidió corregir el color de una foto y adelantó el Día del Amigo con los anillos de Piedra "
                "Negra.",
    ),
    "MEET-39": dict(
        d=True, pos="mid",
        turns=[
            ("C", "Les quiero contar algo de julio. El 14 sale el post del Reserva Malbec 2025 que sale de la barrica, "
                  "¿no?"),
            ("A", "Sí, el 14."),
            ("C", "Sofía marcó en la grilla que son doce meses en barrica, no catorce. Que no se escape."),
            ("B", "Ya está corregido en el copy, doce meses."),
            ("D", "Y para las vacaciones de invierno, el carrusel de los planes en la bodega: este año tenemos la "
                  "visita familiar con jugo de uva para los chicos, un taller de corte para los grandes y almuerzo al "
                  "horno de barro."),
            ("A", "Perfecto, lo sumamos. ¿Con el WhatsApp de reservas, como siempre?"),
            ("D", "Siempre. Es lo que más usa la gente."),
            ("C", "Y agosto: el 11 queremos mostrar la primera botella del Reserva 2025. Y el 4 lo de la energía solar, "
                  "que instalamos paneles en el techo del galpón. Van a cubrir el cuarenta por ciento de la energía en "
                  "verano."),
            ("A", "Están los dos en la grilla de agosto, que se las mando el 28."),
            ("C", "Y el Día del Niño, el 16, en la bodega. Pero ojo, nada de vino ahí: es la visita familiar."),
            ("B", "Claro, va con la visita y el jugo de uva. Ni copas en la foto."),
        ],
        details=[("Reserva Malbec 2025", "El post del 14/7 dice 12 meses en barrica (corrección de Sofía Arrieta).",
                  "Les quiero contar algo de julio"),
                 ("Vacaciones de invierno", "Visita familiar con jugo de uva, taller de corte y almuerzo al horno de "
                  "barro; el WhatsApp de reservas va en el copy.", "Y para las vacaciones de invierno"),
                 ("Agosto", "Energía solar (4/8), primera botella del Reserva 2025 (11/8) y Día del Niño en la bodega "
                  "(16/8) sin vino ni copas en las fotos.", "Y agosto: el 11")],
        steps=[("A", "Sumar el WhatsApp de reservas al carrusel de vacaciones de invierno (13/7).")],
        summary="Repasaron las piezas de julio (Reserva Malbec 2025, vacaciones de invierno) y adelantaron agosto.",
    ),
    "MEET-40": dict(
        d=True, pos="early",
        turns=[
            ("A", "Antes de seguir, el cierre de la merienda más larga. El domingo 16 fue el día fuerte y anduvo muy "
                  "bien: los tres reels de la campaña pasaron las veinte mil reproducciones y el post del domingo anduvo "
                  "muy bien."),
            ("C", "Sí, en Dirección están muy contentos. Y Legales no tuvo ni un comentario, que era mi miedo."),
            ("A", "En el reporte de agosto va el cierre completo de la campaña, con todos los números."),
            ("C", "Perfecto. Y ahora, la primavera. La grilla de septiembre me la mandás el miércoles, ¿no?"),
            ("A", "Sí, el miércoles 26. Te adelanto lo principal: el 1 de septiembre, el año de Sin Lactosa, con una "
                  "placa con los cuatro productos. El 16 sale el capítulo seis de Origen, el de Hugo, el quesero, que "
                  "filmamos en planta el 6 de agosto."),
            ("D", "Hugo está nervioso. Treinta años haciendo reggianito y es la primera vez que lo filman."),
            ("B", "Quedó hermoso. Dice que el queso le avisa cuándo está listo. Esa frase es el capítulo."),
            ("A", "Y el 21, primavera, historias de picnic en el Parque Sarmiento. Más los dos de treinta segundos del "
                  "mes, como siempre."),
            ("C", "Me gusta. El jueves te la apruebo, así no corremos."),
        ],
        details=[("Cierre de «La merienda más larga»", "El 16/8 fue el día fuerte: los tres reels de la campaña "
                  "superaron las 20.000 reproducciones. El cierre completo va en el reporte de agosto.",
                  "Antes de seguir, el cierre"),
                 ("Grilla de septiembre", "Se envía el 26/8 y se aprueba el 27/8: un año de Sin Lactosa (1/9), "
                  "capítulo 6 de «Origen» con Hugo (16/9, rodaje en planta del 6/8), historias de picnic (21/9) y los "
                  "dos reels de «30 segundos».", "Sí, el miércoles 26")],
        steps=[("A", "Incluir el cierre de la campaña del Día del Niño en el reporte de agosto.")],
        summary="Cerraron la campaña «La merienda más larga» y acordaron la grilla de primavera (envío 26/8, "
                "aprobación 27/8).",
    ),
    "MEET-42": dict(
        pos="early",
        turns=[
            ("C", "Antes de seguir: el post de las cincuenta y seis reservas quedó muy bien. Paula confirmó el dato al "
                  "30 de septiembre."),
            ("A", "Sí, y anduvo bien. ¿Comercial cómo lo ve?"),
            ("C", "Bien. Ahora quieren mostrar la obra, que la gente vea que avanza. En noviembre se hormigona la "
                  "platea del edificio A, eso es un hito."),
            ("A", "Ya está en la grilla de noviembre, el 26, con video de los mixers y el dron. Y el avance de obra de "
                  "Ribera Norte sigue con la losa del piso doce, el 12."),
            ("C", "Perfecto. Y en todo lo de posesión, Sofía insiste: posesión estimada, siempre. Que no se escape "
                  "nunca una fecha sin el estimada."),
            ("B", "Lo tenemos como regla. Lo revisamos en cada copy que habla de entrega."),
            ("C", "Y otra: en el de mascotas del mes, el logo en blanco sobre la foto. En el último se perdía."),
            ("B", "Dale, lo pongo en blanco."),
        ],
        details=[("Reservas de Ribera Sur", "56 reservas al 30/9 (dato confirmado por Paula Iriarte). Comercial quiere "
                  "mostrar el avance de obra: la platea del edificio A sale el 26/11.", "Antes de seguir: el post"),
                 ("Reglas de copy", "Siempre «posesión estimada»; el logo va en blanco sobre la foto.",
                  "Perfecto. Y en todo lo de posesión")],
        steps=[("B", "Revisar «posesión estimada» en todo copy que hable de entrega.")],
        summary="Ribera Sur llega a 56 reservas al 30/9; la grilla de noviembre muestra la platea del edificio A.",
    ),
    "MEET-43": dict(
        pos="mid",
        nogrilla=[("A", "Y diciembre lo estamos armando. Te mando la grilla en cuanto la tengamos.")],
        turns=[
            ("C", "Facu, lo más importante de lo que viene es el Día de Dar, el 1 de diciembre. Este año Carmen quiere "
                  "una meta: llegar a mil quinientos Socios Verdes."),
            ("A", "¿Y para qué es la plata? Que se entienda bien en las piezas."),
            ("C", "Para terminar Arroyo Vivo. Son los últimos árboles de los cinco mil, y con eso cerramos el "
                  "proyecto. Es el mejor argumento que tenemos."),
            ("B", "Entonces el mensaje es simple: con tu aporte terminamos Arroyo Vivo. Una barra de progreso hacia "
                  "los mil quinientos, que se pueda actualizar."),
            ("C", "Me encanta. ¿Cuándo empezamos a comunicarlo?"),
            ("A", "Una semana antes. El 24 de noviembre sale el post de se viene el Día de Dar, con la meta. Y el 1, "
                  "lo fuerte."),
            ("C", "Perfecto. Les paso el número de socios actualizado cada lunes, así la barra es real."),
            ("A", "Dale. Y otra cosa: las piezas de esta semana son casi todas de agradecimiento. Lo que logramos con "
                  "tus aportes y qué se compra con cada aporte. ¿Los números siguen bien?"),
            ("C", "Sí, los confirmé con administración."),
        ],
        details=[("Día de Dar 2026", "Meta: 1.500 Socios Verdes para terminar Arroyo Vivo. Post del 24/11 con la meta y "
                  "pieza principal el 1/12, con barra de progreso. La Fundación envía cada lunes el número de socios "
                  "actualizado.", "Facu, lo más importante")],
        steps=[("C", "Enviar cada lunes el número actualizado de Socios Verdes."),
               ("B", "Diseñar la barra de progreso hacia 1.500 socios.")],
        summary="Planificaron el Día de Dar 2026: meta de 1.500 Socios Verdes para terminar Arroyo Vivo.",
    ),
    "MEET-41": dict(
        pos="mid",
        turns=[
            ("C", "Agus, noviembre viene cargado: el Rosado 2026 llega a vinotecas el 10 y el 24 es el Día Nacional del "
                  "Vino. Y antes, el CyberMonday en la tienda online."),
            ("A", "Sí, la grilla de noviembre te la mando mañana. El 2 el CyberMonday, el 10 el Rosado y el 24 el Día "
                  "del Vino."),
            ("C", "En el CyberMonday van veinticinco por ciento en cajas de Reserva, veinte en Altura y el bag-in-box "
                  "con envío gratis. Hasta el miércoles."),
            ("B", "Lo ponemos en la placa, grande, con el bag-in-box adelante."),
            ("A", "Anotado. Y el Rosado: ¿la botella nueva ya la tienen para la foto?"),
            ("C", "Sí, ya está embotellado, el post del 21 lo dice. Te mando dos cajas a la agencia esta semana."),
            ("A", "Genial. La vertical del Cabernet, el reel del sábado, anduvo muy bien. A la gente le gusta ver las "
                  "tres añadas juntas."),
            ("C", "Sofía quiere repetirlo con el Malbec el año que viene."),
        ],
        details=[("Noviembre", "CyberMonday (2/11): 25% en cajas de Reserva, 20% en Altura y bag-in-box con envío gratis; Rosado 2026 en "
                  "vinotecas (10/11; la bodega envía dos cajas a la agencia); Día Nacional del Vino (24/11). La grilla "
                  "se envía mañana.", "Agus, noviembre viene cargado")],
        steps=[("C", "Enviar dos cajas del Rosado 2026 a la agencia para la foto.")],
        summary="Adelantaron noviembre: CyberMonday, el Rosado 2026 en vinotecas y el Día Nacional del Vino.",
    ),
    "MEET-45": dict(
        d=True, pos="early",
        nogrilla=[("A", "Y diciembre lo estamos armando, como siempre. Se las mando a fin de mes.")],
        turns=[
            ("A", "Antes de seguir, el cierre del lanzamiento de la Mosqueta. Los tres reels de la campaña salieron: el "
                  "de la mosqueta que juntaron en abril, el de la primera tirada en el taproom y el del viernes, el de "
                  "los dieciocho bares. Los tres van bien, el primero ya va por más de quince mil reproducciones."),
            ("C", "Se vendió todo el primer lote en el taproom. No esperábamos tanto."),
            ("D", "Y en los bares la están pidiendo. Esta semana sale en lata, la de cuatrocientos setenta y tres."),
            ("A", "El post de la lata sale el miércoles 11. ¿La lata ya está para la foto?"),
            ("D", "Sí, te la mando hoy. Es rosa, no se puede creer."),
            ("C", "Y el 14 cumplimos nueve años. Male marcó algo en la grilla."),
            ("D", "Sí: en el post dice que la Scotch se sirve a ocho grados y es de diez a doce. Corríjanlo."),
            ("B", "Ya está, diez a doce."),
            ("C", "Y en el reel de trivia, en vez de artesanal pongan de Bariloche. Nos gusta más."),
            ("B", "Hecho también."),
        ],
        details=[("Lanzamiento de Lupular Mosqueta", "Los tres reels de la campaña (27/10, 30/10 y 6/11) van bien; el "
                  "primero supera las 15.000 reproducciones. Se agotó el primer lote en el taproom. La lata de 473 ml "
                  "sale el 11/11.", "Antes de seguir, el cierre del lanzamiento"),
                 ("Correcciones", "Temperatura de servicio de la Scotch: 10 a 12 °C. En el reel de trivia, «de "
                  "Bariloche» en lugar de «artesanal».", "Sí: en el post dice")],
        steps=[("D", "Enviar la lata de Mosqueta para la foto del 11/11.")],
        summary="Cerraron el lanzamiento de Lupular Mosqueta (se agotó el primer lote) y corrigieron dos piezas de "
                "noviembre.",
    ),
    "MEET-44": dict(
        d=True, pos="end",
        nogrilla=[("A", "La grilla de diciembre la estamos terminando; te la mando en estos días.")],
        turns=[
            ("A", "Y lo último, que es más largo. Queremos empezar a hablar de 2027. Rocío armó una primera idea de "
                  "cómo seguir."),
            ("B", "Sí. Origen cierra la temporada mañana con el capítulo ocho, el de Marta conociendo la planta. "
                  "Proponemos una segunda temporada en 2027, con otra zona de la cuenca y con la gente de la planta."),
            ("C", "Ese capítulo de Marta es el mejor de la serie. Lo vi ayer y me emocioné."),
            ("D", "Marta lloró cuando vio la línea de envasado. Treinta y un años mandando leche y nunca la había "
                  "visto."),
            ("B", "Y la serie de treinta segundos: es lo que mejor anda del año en reproducciones. Para 2027 "
                  "proponemos seguir, pero hay que ver si sigue con los dos reels extra por mes."),
            ("C", "Eso lo tengo que hablar con Dirección, porque fue algo que agregamos sin tocar el fee. No te lo "
                  "puedo confirmar hoy."),
            ("A", "Entendido. Te mandamos la propuesta de 2027 por escrito y la vemos en diciembre, con tiempo."),
            ("C", "Dale. Y vi que el licuado de banana de la semana pasada anda por las cien mil reproducciones. Eso "
                  "me sirve para la reunión con Dirección."),
            ("A", "Sí, es de los reels más vistos del año. Lo sumamos a la propuesta."),
        ],
        details=[("Propuesta 2027", "Brote Sur propone una segunda temporada de «Origen» y seguir con «30 segundos». "
                  "Si la serie sigue con dos reels extra por mes lo define Dirección de Lácteos. Brote Sur envía la "
                  "propuesta de 2027 por escrito para verla en diciembre.", "Y lo último, que es más largo")],
        steps=[("A", "Enviar por escrito la propuesta de contenidos 2027."),
               ("C", "Consultar con Dirección si «30 segundos» sigue en 2027 con dos reels extra por mes.")],
        summary="Empezaron a hablar de 2027: segunda temporada de «Origen» y continuidad de «30 segundos», a definir "
                "por Dirección de Lácteos.",
    ),
}


# ------------------------------------------------------------------ extra blocks (low-volume clients)
# Grounded in the grilla rows of each month (copy, nota «Repost», comments); merged into SPEC below.
EXTRA = {
    "MEET-13": [dict(pos="end", turns=[
        ("C", "Ah, y una cosa del de Educación Ambiental, el del 26. Cuarenta y ocho escuelas es el número confirmado "
              "para este año. Si se suma alguna más, les aviso, pero por ahora va cuarenta y ocho."),
        ("A", "Dale, queda cuarenta y ocho. Es lo que tenemos en el copy."),
        ("C", "Y el del riego de la huerta me encanta. Es lo que más nos preguntan los vecinos en enero."),
        ("B", "Lo armamos con las fotos de la huerta de Lugano que nos pasaron en diciembre, de lejos, sin caras."),
        ("C", "Perfecto. Y en las historias de Socios Verdes, el link de la última es el de la web, ¿no?"),
        ("B", "Sí, el de la web, el de sumarte."),
    ], details=[("Escuelas Verdes", "El número confirmado para 2025 es 48 escuelas; la Fundación avisa si se suma "
                 "alguna.", "Ah, y una cosa del de Educación")])],
    "MEET-21": [dict(pos="early", turns=[
        ("C", "Una pregunta por la reseña de Julián, la del miércoles. ¿Le preguntaron si la podíamos usar?"),
        ("A", "Sí, Lucía le escribió por mensaje y dijo que sí. Va solo con el nombre y la ciudad, sin foto de él."),
        ("C", "Bien. Prefiero preguntar siempre."),
        ("D", "Y en el reel del viernes, el del mosto: está bien que diga agua caliente y no hirviendo. El macerado "
              "es a sesenta y siete grados, más o menos."),
        ("B", "Perfecto, lo dejamos así. En pantalla no ponemos la temperatura."),
        ("D", "Mejor. Cada receta tiene la suya."),
    ], details=[("Reseña de Julián", "El autor autorizó por mensaje el uso de su reseña; se publica con nombre y "
                 "ciudad, sin foto.", "Una pregunta por la reseña")])],
    "MEET-23": [dict(pos="end", turns=[
        ("D", "Una consulta del recordatorio del viernes, las historias de cuándo fue tu último control: el botón "
              "lleva al WhatsApp de recepción, ¿no?"),
        ("A", "Sí, al WhatsApp de recepción, como todos los pedidos de turno."),
        ("C", "Y el miércoles 29 sale lo de Belén, los diez años. No le digan nada, que es sorpresa."),
        ("A", "Tranquilo, por nosotros no se entera."),
        ("D", "La foto la saqué yo. Ella no sabe nada."),
    ], details=[("Belén, diez años", "El post del 29/10 es sorpresa para Belén; la foto la tomó Romina Aguilar.",
                 "Y el miércoles 29")])],
    "MEET-25": [dict(pos="end", turns=[
        ("C", "Y la encuesta del sábado, la de qué estilo querés que hagamos. ¿Después hay que hacerlo de verdad?"),
        ("D", "La que gane la hago, como experimental. Si gana la Barleywine, me va a llevar meses."),
        ("A", "Eso también es contenido: el resultado y después el proceso."),
        ("D", "Y el reel del 15, el de por qué es turbia, ¿cuándo lo grabamos?"),
        ("B", "El lunes, cuando vengamos por la foto de la olla. Son diez minutos."),
        ("D", "Dale. Que no me agarre con la cara de cocción."),
    ], details=[("Encuesta de estilos", "Malena Quintana hará como experimental el estilo que gane la encuesta del "
                 "8/11. El reel del 15/11 se graba el lunes, junto con la foto de la olla.",
                 "Y la encuesta del sábado")])],
    "MEET-28": [dict(pos="early", turns=[
        ("C", "En el de las diez canillas, el del sábado: las dos experimentales cambian seguido, así que no las "
              "nombren. Pongan dos experimentales y listo."),
        ("B", "Así está: dice dos experimentales, sin nombre."),
        ("C", "Y el reel de la enlatadora, lo de las seiscientas latas por hora. Es a todo lo que da, no siempre. "
              "Pero está bien, es lo que da."),
        ("A", "Lo dejamos así entonces. Es el dato de la máquina."),
        ("C", "Sí, sí. Es para que no me pregunten después por qué no enlatamos todos los días."),
    ], details=[("Diez canillas", "Las experimentales no se nombran en las piezas (cambian seguido).",
                 "En el de las diez canillas")])],
    "MEET-30": [dict(pos="early", turns=[
        ("C", "Una cosa que vi en la grilla: el del riego de la huerta, el del 17, ¿no es el mismo del año pasado?"),
        ("A", "Sí, es el mismo, a propósito. Fue de los que mejor anduvieron en enero del año pasado y el tema no "
              "cambia. Lo actualizamos con una foto de este verano."),
        ("C", "Está bien, mientras no sea todo repetido."),
        ("A", "No, en enero es ese solo. La idea es reciclar lo que funcionó, actualizado, y que la mayoría sea "
              "nuevo."),
        ("C", "Y el del lunes, el de cuántos Socios Verdes somos: mil doscientos cincuenta es el número que me pasó "
              "administración. Está bien."),
        ("B", "Perfecto. Está en la placa, grande."),
        ("B", "Otra pregunta, Inés: en las historias de la jornada corporativa del 22, ¿nombramos a la empresa?"),
        ("C", "No, genérico. Hay empresas que prefieren que no se las nombre. Si alguna quiere, que nos etiquete y "
              "la reposteamos."),
        ("C", "Y en el de Educación Ambiental, el del 26: sesenta escuelas es la meta de este año. ¿Se entiende que "
              "es meta?"),
        ("B", "Sí, dice que Escuelas Verdes va por sesenta. No dice que ya son sesenta."),
        ("C", "Perfecto, así."),
    ], details=[("Reposteo", "El post del riego (17/1) es un reposteo del 17/1/2025, actualizado con foto nueva; en "
                 "enero es el único.", "Una cosa que vi en la grilla"),
                ("Jornada corporativa", "Las historias del 22/1 no nombran a la empresa; si la empresa etiqueta a la "
                 "Fundación, se repostea.", "Otra pregunta, Inés")])],
    "MEET-33": [dict(pos="early", turns=[
        ("C", "El de los cumpleaños, el del lunes, gustó mucho. Ya nos escribieron para armar páginas."),
        ("A", "Buenísimo. Si alguien lo hace, podemos mostrarlo en historias, con permiso."),
        ("C", "Sí, yo les pregunto."),
        ("C", "Y el del 25, el de cómo estaba la orilla antes: ¿no es el mismo del año pasado?"),
        ("A", "Sí, es el mismo, a propósito: arranca la segunda etapa en marzo y el 2 sale la noticia. Antes, "
              "conviene recordar de dónde venimos. Lo actualizamos con la foto de hoy al final."),
        ("C", "Ah, me gusta. El antes y el después."),
        ("B", "Exacto. La última placa es la misma orilla, ahora."),
    ], details=[("Orilla antes y después", "El post del 25/2 repostea el del 1/1/2025 sobre la orilla antes de Arroyo "
                 "Vivo, actualizado con una foto actual en la última placa.", "Y el del 25")])],
    "MEET-38": [dict(pos="early", turns=[
        ("C", "Mañana sale el de los platos nuevos. La carta nueva ya está en el taproom."),
        ("D", "Y los maridajes los elegí yo. Ya los revisé en la grilla."),
        ("B", "Va con las fotos que sacamos en el taproom. Quedaron muy bien."),
        ("C", "Y el reel del recorrido por Villa La Angostura, el del 26: etiqueten a los cinco bares, son clientes "
              "nuestros."),
        ("A", "Sí, van los cinco etiquetados, como en el carrusel del 8."),
    ], details=[("Villa La Angostura", "En el reel del 26/6 se etiqueta a los cinco bares de Villa La Angostura que "
                 "tienen Lupular.", "Y el reel del recorrido")])],
    "MEET-43": [dict(pos="early", turns=[
        ("C", "Facu, algo que me preguntó Carmen. Vio que varias piezas de octubre ya habían salido el año pasado."),
        ("A", "Sí. Reciclamos las que mejor anduvieron, con fotos y números actualizados. Mucha gente que nos sigue "
              "hoy no las vio."),
        ("C", "Lo entiendo, y a mí no me molesta. Pero a Carmen le llamó la atención. ¿En noviembre también?"),
        ("A", "Noviembre tiene varias también, sí. Lo del Día de Dar es todo nuevo, eso seguro."),
        ("C", "Bueno. Si se puede, que haya alguna nueva más. Se lo digo así a Carmen."),
        ("A", "Dale, lo miramos con Santiago antes de mandarte la grilla."),
        ("B", "Podemos cambiar alguna de las de noviembre por algo del vivero de Soldati, que tenemos fotos nuevas."),
        ("C", "Me parece bien."),
    ], details=[("Reposteos", "La Fundación (Carmen Lozano) notó que varias piezas de octubre son reposteos de 2025. "
                 "Brote Sur revisa si puede sumar alguna pieza nueva en noviembre.", "Facu, algo que me preguntó"),
    ], steps=[("A", "Revisar con Santiago si se puede reemplazar algún reposteo de noviembre por una pieza nueva.")]),
        dict(pos="end", turns=[
            ("B", "Una pregunta por la barra del Día de Dar: los mil quinientos, ¿son socios totales o nuevos?"),
            ("C", "Totales. El número de hoy te lo paso el lunes, con el primero."),
            ("B", "Perfecto. Entonces la barra arranca desde ese número."),
            ("C", "Y les pido que la barra no tenga plata, solo socios. Carmen no quiere montos."),
            ("A", "Dale, solo socios. El año pasado el post del Día de Dar llegó a unas quinientas cincuenta cuentas, "
                  "que para un post está bien. Este año, con la meta y la barra, tendría que andar bastante mejor."),
            ("C", "Ojalá. El año pasado fue un post solo, sin preparación."),
        ], details=[("Barra del Día de Dar", "La meta de 1.500 es de Socios Verdes totales; la barra muestra socios, "
                     "nunca montos.", "Una pregunta por la barra")])],
    "MEET-45": [dict(pos="end", turns=[
        ("D", "Y el 28 cocinamos el lote cien. Quiero que salga."),
        ("B", "Está en la grilla: historias del 28, con la foto de la planilla."),
        ("D", "La planilla del lote uno la tengo guardada. La de papel, la de Melipal. Les mando foto de las dos."),
        ("C", "Y el finde largo abrimos de viernes a lunes, con música el sábado. Eso está bien como está en la "
              "grilla."),
        ("A", "Perfecto. Sale el viernes 20."),
    ], details=[("Lote 100", "Las historias del 28/11 muestran la planilla del lote 100; Malena Quintana envía foto "
                 "de la planilla del lote 1 y la del lote 100.", "Y el 28 cocinamos")],
        steps=[("D", "Enviar fotos de las planillas del lote 1 y del lote 100.")])],
}
EXTRA2 = {
    "MEET-21": [dict(pos="end", turns=[
        ("C", "Y una cosa que quiero que se muestre: los miércoles de trivia. Es lo que más gente trae entre semana."),
        ("A", "Está en octubre: el 6 sale un reel de la trivia, de treinta segundos, cámara en mano."),
        ("B", "Lo grabamos el miércoles 1, si les parece. Vamos dos y nos quedamos un rato."),
        ("C", "Dale. Aviso en la barra que van. Y que no se vea a nadie que no quiera salir; algunos vienen con la "
              "novia y no con la esposa."),
        ("A", "Jaja. Tranquilo, pedimos permiso a cada mesa antes de filmar."),
    ], details=[("Trivia", "El reel de la trivia (6/10) se graba en el taproom el miércoles 1/10, pidiendo permiso a "
                 "cada mesa.", "Y una cosa que quiero")],
        steps=[("B", "Grabar en el taproom el reel de la trivia (miércoles 1/10).")])],
    "MEET-23": [dict(pos="mid", turns=[
        ("D", "Para los testimonios que vengan, mándenme antes el nombre del paciente y chequeo el consentimiento en "
              "el archivo. Así no hay sorpresas."),
        ("A", "Dale. Para noviembre hay uno, te lo mando con la grilla."),
        ("C", "Y otra cosa: el doctor Bianchi preguntó si se puede hacer algo de alineadores. Es lo que más está "
              "creciendo."),
        ("A", "En noviembre van unas historias con las tres reglas para usar alineadores: veintidós horas por día, "
              "sacarlos para comer y cepillarse antes de ponerlos."),
        ("C", "Perfecto. Eso es lo que más les cuesta a los pacientes."),
    ], details=[("Consentimientos", "Romina Aguilar chequea en el archivo el consentimiento de cada testimonio antes "
                 "de que salga; Brote Sur le envía los nombres con la grilla.", "Para los testimonios que vengan")])],
    "MEET-30": [dict(pos="end", turns=[
        ("C", "Ah, y en el carrusel del 6, el de lo que aprendés siendo voluntario, salió con residuos y no con "
              "basura, ¿no?"),
        ("B", "Sí, salió con residuos, como pediste."),
        ("C", "Bien. Es por los recuperadores de la cooperativa; basura les suena mal, y tienen razón."),
        ("A", "Lo sumamos a la guía de la cuenta, así queda para todo el año."),
    ])],
    "MEET-33": [dict(pos="mid", turns=[
        ("C", "El de Silvia, la docente, lo compartió su escuela. Está feliz."),
        ("A", "Qué bueno. Tuvo lindos comentarios, varios de otros docentes."),
        ("C", "Y la compostera de Barracas ya está funcionando. Los vecinos la están llenando, así que las historias "
              "del viernes llegan justo."),
        ("B", "Las fotos las tenemos: la compostera armada y los vecinos. La tercera historia explica cómo se usa."),
        ("C", "Perfecto. Y el carrusel de voluntariado corporativo, que también sale el viernes: ¿dice lo del "
              "informe al final?"),
        ("B", "Sí, en el copy: al final les mandamos un informe con lo que lograron."),
        ("C", "Bien, eso a las empresas les importa mucho. Lo usan para sus reportes."),
    ])],
    "MEET-38": [dict(pos="end", turns=[
        ("C", "Para julio, el after ski arranca el sábado 4. De cinco a ocho, pinta y papas."),
        ("A", "Lo tenemos: el 26 sale el post de la temporada con la fecha, y el 1 de julio el del after ski, con el "
              "precio."),
        ("D", "Y para julio quería que hablemos del lúpulo de El Bolsón. Casi todo lo que usamos viene de ahí."),
        ("A", "Está en la grilla: el 3 de julio, un post. La foto es con los conos de lúpulo en tu mano."),
        ("D", "Ah, bueno. Me lavo las manos antes, entonces."),
    ])],
    "MEET-43": [dict(pos="mid", turns=[
        ("C", "Ah, y el de voluntariado en familia, el del 12: bien que la nena saliera de espaldas. Sigue la regla."),
        ("B", "Sí, siempre. Ni en los reposteos."),
        ("C", "Y el de las plantas nativas lo pidieron mucho en el vivero. La gente venía con la captura en el "
              "celular."),
        ("A", "Qué bueno. Es de los que más se guardan."),
        ("C", "Y las historias de la cooperativa, las del 12, las compartieron los recuperadores. Eso nos ayuda mucho "
              "con ellos."),
        ("A", "Buenísimo. La próxima vez que haya que grabar en el galpón, les avisamos con tiempo."),
        ("C", "Y en noviembre, en el de Empresas Amigas: de diez a cuarenta personas por jornada. Eso sigue igual."),
        ("A", "Perfecto, así está."),
    ])],
}
for _k, _v in EXTRA2.items():
    EXTRA.setdefault(_k, []).extend(_v)
for _k, _v in EXTRA.items():
    SPEC[_k].setdefault("extra", []).extend(_v)
