"""Brote Sur (01): Meet calls written by hand. What is said about pieces, dates and numbers follows the client's grilla
(metrics are partial on the day of the call, so they are below the month-end values in the grilla)."""
from .correo import at
from .meet import Meeting

AG, IV, GF, DA = "Agustina Paz", "Ignacio Vera", "Gabriela Funes", "Diego Arce"
FR, CO, IS = "Facundo Romero", "Camila Ortiz", "Inés Saravia"


def meet_06():
    """MEET-06 · Tuesday 24/2/2026 · Lácteos del Plata weekly status. Gabi asks for the «30 segundos» series (+2 reels a
    month from March) inside the same fee; Agustina says yes on the call (H11 is the mail that follows)."""
    turns = [
        (AG, "Hola, hola. ¿Me escuchan?"),
        (GF, "Sí, te escucho bien. Ahí está entrando Diego, que estaba en otra reunión con planta."),
        (AG, "Dale, lo esperamos un minuto. ¿Qué tal el finde largo? ¿Pudieron descansar algo?"),
        (GF, "Algo, sí. Nos fuimos a Calamuchita con los chicos, pero llovió dos de los cuatro días, así que mucho mate y "
             "mucha película. ¿Ustedes?"),
        (AG, "Yo me quedé en Buenos Aires. Hizo un calor terrible. Ignacio se fue a la costa, ¿no?"),
        (IV, "Sí, a Mar de Ajó. Volví el miércoles y todavía tengo arena en la mochila."),
        (DA, "Hola, perdón, perdón. Venía de una reunión con calidad que se estiró."),
        (AG, "Hola Diego, no pasa nada, recién arrancamos. Bueno, si les parece hacemos como siempre: un repaso rápido de "
             "lo que salió la semana pasada, lo que sale esta semana y después marzo, que les mandamos la grilla y "
             "necesitamos el OK el jueves. ¿Les sirve?"),
        (GF, "Perfecto. Y al final quiero comentarles algo de reels, así que dejame cinco minutos."),
        (AG, "Dale, anotado. Arranco con la semana pasada. Lo que mejor anduvo, lejos, fueron los dos reels. El helado de "
             "dulce de leche sin máquina, que salió el miércoles 18, va por arriba de las cincuenta mil reproducciones "
             "entre Instagram y Tik Tok. Y el del desayuno del lunes contra el del domingo, que salió el sábado, ya pasó "
             "las sesenta mil en tres días, que es el mejor arranque que tuvimos en el año."),
        (GF, "Ese del desayuno me lo mandaron por WhatsApp tres personas de la empresa. Es el de la pantalla dividida, "
             "¿no?"),
        (AG, "Ese. Y tiene muchísimos comentarios etiquetando gente, que es lo que más mueve el alcance. Es un formato que "
             "ya habíamos usado el año pasado, con otro desayuno, y volvió a funcionar."),
        (IV, "Sí, el del año pasado lo rehicimos con la tipografía nueva y otra música. La estructura es la misma, el "
             "remate cambia."),
        (GF, "Bien. Me parece perfecto reciclar lo que funcionó, mientras no sea exactamente lo mismo. La gente se da "
             "cuenta."),
        (AG, "Y en Tik Tok el del desayuno tiene más del doble de reproducciones que en Instagram. Ahí el público es más "
             "joven y comparte más, así que los reels de humor van primero en Tik Tok."),
        (GF, "Me sirve ese dato para la reunión de Dirección. Después pasámelo en el reporte, separado por red."),
        (AG, "Sí, en el reporte va separado por red, como siempre."),
        (AG, "Totalmente. Después, el carrusel de mitos y verdades del viernes 20 anduvo bien en guardados, que es lo que "
             "buscábamos con ese tipo de pieza. Diego, agradecele al ingeniero Ferrero por la corrección de la leche de "
             "caja, porque nos habíamos equivocado y en los comentarios justo preguntaron por los conservantes."),
        (DA, "Sí, me contó. Él está contento de que se lo pasen antes, la verdad. Prefiere ver todo lo que tenga un dato "
             "nutricional o de proceso, aunque sea una coma."),
        (AG, "Una cosa de comunidad. El jueves entró un comentario en el post de la planta de una señora de Río Cuarto "
             "que dice que no podía leer la fecha de vencimiento de la caja, que estaba borrosa. Lucía le respondió con el "
             "mensaje de siempre y le pidió que escriba al cero ochocientos con el número de lote. ¿Les llegó?"),
        (DA, "Sí, llegó el viernes. Calidad ya lo tiene, es un tema del troquel de fecha en una de las líneas. Ya lo "
             "están viendo con mantenimiento."),
        (GF, "Si vuelve a aparecer un comentario así, avísennos por WhatsApp además del cero ochocientos, por favor. No "
             "quiero enterarme por otro lado."),
        (AG, "Dale, lo hablo con Lucía. Cualquier comentario sobre calidad o un producto en mal estado, mensaje directo a "
             "vos y a Diego en el momento."),
        (AG, "Y lo vamos a seguir haciendo así. Las historias del quiz, las de de dónde viene la leche, tuvieron buena "
             "participación: más de doscientas respuestas en el primer sticker, que para historias está muy bien. Y el "
             "post de la planta en números estuvo en la media, cinco mil y pico de alcance. Nada para destacar."),
        (GF, "¿Y el de la siesta y el licuado? Ese a mí me gustaba."),
        (AG, "Anduvo bien, arriba de seis mil de alcance. Para un post estático está por encima del promedio del mes. "
             "Bueno, eso de la semana pasada. Esta semana: hoy a la noche sale el tiramisú con crema de leche, mañana al "
             "mediodía el omelette de queso, el jueves a la mañana las historias de la línea de quesos y al mediodía el "
             "carrusel de pizzas de sartén. El viernes a la noche el reel de la previa del partido y el sábado el post "
             "de completá la frase."),
        (GF, "Ahí, sobre el reel del viernes, te había dejado un comentario en la grilla."),
        (AG, "Sí, lo vimos, lo de la foto con más luz. Ignacio, ¿querés contar?"),
        (IV, "Sí. La portada que habíamos elegido era la del living con la pared celeste, y tenés razón que en el celular "
             "se ve oscura, sobre todo con el brillo bajo. Te armé dos opciones. Una es el mismo cuadro pero corregido de "
             "color, más cálido y levantando las sombras. La otra es un plano más cerrado de la mesa, con la pizza y el "
             "queso estirándose, que tiene mucha más luz porque está al lado de la ventana. Te las paso ahora por el "
             "chat."),
        (GF, "Dale. A ver... Ah, sí, la segunda me gusta mucho más. Además se ve el producto, que en la otra casi no se "
             "veía la horma."),
        (DA, "Coincido, la segunda. Se ve el cremoso y se lee el envase."),
        (IV, "Perfecto, va con la segunda entonces. La cambio hoy en el programador."),
        (AG, "Genial. Lo demás de la semana ya está aprobado desde el 28 de enero, así que no hay pendientes. Pasamos a "
             "marzo. La grilla la tenemos lista: hoy a la tarde se la mando a Gabi y a Diego, y necesitaríamos la "
             "aprobación el jueves para programar con tiempo. Les cuento por arriba lo más importante, así no es una "
             "sorpresa."),
        (GF, "Dale."),
        (AG, "El lunes 2 arrancamos con la vuelta a la rutina, el desayuno antes del cole, con una mesa familiar."),
        (GF, "Ojo ahí con el bebible de frutilla, que no aparezca. Tiene sellos, y si hay chicos en la foto no lo podemos "
             "mostrar. Además no hay frutilla hasta mayo."),
        (AG, "Anotado: con leche entera y el yogur, entonces. Después, el miércoles 4 sale el reel de la prueba a ciegas, "
             "sin lactosa contra leche común, que lo grabamos con gente de ustedes en la oficina."),
        (DA, "Sí. Los cuatro que aparecen firmaron la autorización de imagen, la tiene Recursos Humanos. Si la necesitan "
             "se la pido."),
        (AG, "No hace falta por ahora, con que esté en recursos humanos alcanza. El 8 de marzo va el post de Marta, la "
             "tambera de Las Varillas, por el Día de la Mujer. Usamos la foto de la sesión de noviembre."),
        (GF, "Sí, por favor la de la sesión, no una de stock. La de Marta en la manga, con el sol de frente, es hermosa."),
        (IV, "Esa es la que tenemos elegida. Y el viernes 13 sale el reel largo, el de un día en el tambo con Marta, con "
             "el material que filmó Nicolás en noviembre. Ese dura cuarenta y cinco segundos, es el más largo del mes."),
        (AG, "El lunes 9 tenemos la guía de quesos, un carrusel con cremoso, port salut, reggianito y ricota..."),
        (DA, "El reggianito es el de ciento ochenta gramos, ¿no? Porque en el carrusel de febrero se había escapado un "
             "doscientos."),
        (AG, "Sí, ciento ochenta. Lo chequeo igual contra el rótulo. El martes 10 va el bebible de doscientos mililitros, "
             "el de la mochila, para público adulto."),
        (DA, "Ahí aclaren los sabores que hay: vainilla y durazno. La frutilla vuelve en mayo."),
        (AG, "Perfecto. Y el jueves 12 van las historias de dónde conseguir el sin lactosa, con el link al buscador de la "
             "web."),
        (GF, "El buscador se actualiza el 10, así que publíquenlo después de esa fecha. El 12 está bien."),
        (AG, "Genial. Lo demás es más de lo mismo: recetas, el otoño a partir del 20, Pascua y Semana Santa a fin de mes. "
             "Ah, y el 26 vuelve la ricota de quinientos gramos, que estuvo sin stock desde octubre."),
        (DA, "Sí, confirmado. Planta la empieza a despachar la semana del 16, así que el 26 ya está en góndola en Córdoba "
             "y Rosario. En Buenos Aires puede tardar unos días más."),
        (AG, "Lo aclaramos en el copy entonces: que ya está en Córdoba y Rosario, y en los próximos días en Buenos Aires. "
             "¿Puede ser?"),
        (DA, "Sí, mejor así."),
        (GF, "Y el post del reciclaje de las cajas, el del 25, ¿de dónde sacaron la lista de Puntos Verdes?"),
        (AG, "De la página de la Municipalidad de Córdoba. La bajamos la semana pasada."),
        (GF, "Chequéenla antes de publicar, porque la cambiaron hace poco y no quiero mandar a nadie a un punto que ya no "
             "existe."),
        (AG, "Anotado, la chequeamos antes de programarlo. Y en la rosca de Pascua, el carrusel del 28, la idea es "
             "mostrar el paso a paso completo."),
        (GF, "Sumale una placa final con los productos que se usan, la leche y la crema. Que se vea qué es nuestro."),
        (IV, "Dale, la sumamos al final."),
        (AG, "Bueno, eso es marzo: veinte piezas y seis reels, como siempre. Gabi, ¿lo de los reels?"),
        (GF, "Sí. Mirá, les cuento. La semana pasada tuvimos la reunión de planificación con Dirección, y lo que más "
             "funcionó en 2025, lejos, fueron los reels de recetas cortas. Los que se resuelven en treinta segundos. Y "
             "queremos convertir eso en una serie fija."),
        (AG, "Me encanta."),
        (GF, "La idea es una serie que se llame «30 segundos», con una cortina de marca y siempre el mismo formato: una "
             "receta o un truco que se hace en medio minuto, con producto nuestro. Y la queremos sumar desde marzo, dos "
             "por mes."),
        (IV, "La cortina la podemos hacer con la tipografía de la marca y un contador, tipo cronómetro, que arranca en "
             "treinta y termina en cero con el plato listo. Tengo un boceto que hice para otra cosa y les puedo mostrar "
             "algo así ya. Ahí lo comparto. Algo de este estilo."),
        (GF, "Ay, sí, eso es. Es exactamente lo que imaginaba."),
        (DA, "Muy bueno. Y que el número quede abajo a la derecha, así no tapa el producto."),
        (IV, "Sí, lo acomodo, es un boceto."),
        (AG, "¿Y los dos de la serie serían en reemplazo de dos de los seis de siempre, o se suman?"),
        (GF, "Se suman. Pasaríamos a ocho reels por mes. Y acá viene lo difícil, Agus, te soy sincera: el presupuesto de "
             "redes para este año ya está cerrado con Compras. No tengo cómo aumentar el fee. Lo necesitaríamos dentro del "
             "abono."),
        (AG, "Mmm... Entiendo."),
        (GF, "Ya sé que es pedir. Pero son reels cortos, con un formato fijo, sin locación. Se graban en una tarde."),
        (AG, "Sí, sí. Mirá, son cortos y con la cortina armada salen rápido. Dale, lo hacemos. Desde marzo van ocho reels "
             "por mes, los seis de siempre más los dos de la serie, con el mismo fee."),
        (GF, "¡Genial! Muchas gracias, Agus, de verdad. Te lo mando por mail así queda por escrito y se lo paso a "
             "Dirección."),
        (AG, "Dale. Los de la serie los dejo afuera de la grilla de hoy, así no se demora la aprobación del resto, y te "
             "los paso aparte la semana que viene, cuando Ignacio tenga la cortina cerrada. Arrancaríamos en la segunda "
             "quincena."),
        (DA, "Para los temas tengo una lista de las consultas que más llegan al cero ochocientos: cómo espumar la leche sin "
             "máquina, qué hacer con la crema que sobra, cómo hacer manteca saborizada. Eso es oro para la serie."),
        (AG, "Buenísimo, pasámela y elegimos juntos. La del café con leche espumado sin máquina me parece perfecta para "
             "arrancar."),
        (IV, "Y la crema pastelera en el microondas. Esa la probé en casa y sale."),
        (GF, "Bueno, ya tenemos los dos primeros."),
        (AG, "Por último, el reporte de febrero se los mando el miércoles 4, como siempre a principio de mes. ¿Algo más de "
             "su lado?"),
        (GF, "Nada más. Solo que la semana que viene el martes no voy a poder, tengo comité. ¿Podemos pasarla al miércoles "
             "a la misma hora? Así vemos el reporte ahí."),
        (AG, "Sí, el miércoles 4 a las once. Les mando la invitación nueva."),
        (DA, "Perfecto. Gracias, chicos."),
        (GF, "Gracias, Agus. Gracias, Ignacio. Buena semana."),
        (IV, "Chau, buena semana."),
        (AG, "Chau, chau."),
    ]

    def i_of(prefix):
        return next(i for i, (_, t) in enumerate(turns) if t.startswith(prefix))

    return Meeting(
        "MEET-06", "Brote Sur x Lácteos del Plata - Status semanal", at("2026-02-24", "11:00"),
        (AG, "agustina@brotesur.com.ar"), [AG, DA, GF, IV], turns,
        summary=("Agustina Paz, Gabriela Funes, Diego Arce e Ignacio Vera repasaron los resultados de la semana "
                 "anterior, eligieron una nueva portada para el reel del viernes 27 y revisaron la grilla de marzo, que "
                 "Lácteos tiene que aprobar el jueves 26. Gabriela Funes pidió sumar desde marzo la serie «30 segundos»: "
                 "dos reels por mes además de los seis del abono, sin cambiar el fee, porque el presupuesto de redes de "
                 "2026 ya está cerrado con Compras. Agustina Paz aceptó: desde marzo son ocho reels por mes con el mismo "
                 "fee."),
        details=[
            ("Resultados de la semana anterior", "Los reels del helado sin máquina (18/2) y del desayuno del lunes contra "
             "el del domingo (21/2) fueron lo mejor de la semana: más de 50.000 y más de 60.000 reproducciones. El "
             "carrusel de mitos y verdades funcionó en guardados, con la corrección del Ing. Ferrero sobre la leche de "
             "caja. El quiz de historias superó las 200 respuestas.", i_of("Dale, anotado")),
            ("Reel del viernes 27/2", "Gabriela Funes había pedido una portada con más luz. Ignacio Vera mostró dos "
             "opciones y eligieron el plano cerrado de la mesa, donde se ven el cremoso y el envase.", i_of("Sí. La portada")),
            ("Grilla de marzo", "Agustina Paz envía la grilla hoy martes 24 por la tarde para aprobar el jueves 26. Pedidos: sin el "
             "bebible de frutilla (vuelve en mayo), reggianito de 180 g, sabores vainilla y durazno en el bebible de "
             "200 ml, historias del buscador después del 10/3 y la ricota de 500 g «ya en Córdoba y Rosario» desde el 26.",
             i_of("Genial. Lo demás de la semana")),
            ("Serie «30 segundos»", "Lácteos quiere una serie fija de recetas de medio minuto, con cortina de marca y "
             "contador. Son dos reels por mes que se suman a los seis del abono (ocho en total) y van dentro del fee "
             "actual. Agustina Paz lo aceptó. Las primeras ideas: café con leche espumado sin máquina y crema pastelera "
             "en el microondas.", i_of("Sí. Mirá, les cuento")),
            ("Reporte y próxima reunión", "El reporte de febrero sale el miércoles 4/3. La reunión de la semana próxima "
             "pasa al miércoles 4/3 a las 11.", i_of("Por último")),
        ],
        steps=[
            (AG, "Enviar la grilla de marzo hoy 24/2 por la tarde para aprobación el jueves 26/2."),
            (IV, "Cambiar la portada del reel del 27/2 por el plano cerrado de la mesa."),
            (IV, "Cerrar la cortina de la serie «30 segundos», con el contador abajo a la derecha."),
            (DA, "Enviar la lista de consultas del 0800 para elegir los temas de la serie."),
            (AG, "Enviar aparte los dos reels de la serie para aprobación la semana próxima."),
            (GF, "Confirmar por mail el pedido de la serie «30 segundos»."),
            (AG, "Mover la reunión de la semana próxima al miércoles 4/3 a las 11."),
        ])


def meet_26():
    """MEET-26 · Monday 17/11/2025 · Fundación Puentes Verdes weekly status. Inés had asked in the grilla to move the
    13/11 stories; they went out anyway. December grilla is planned (approved 28/11). Carmen asks for something for the
    15 years (PROP-X-11, 17/12/2025, rejected)."""
    turns = [
        (FR, "Buen día. ¿Inés está entrando?"),
        (CO, "Me escribió que llega en dos minutos, estaba terminando con los voluntarios."),
        (FR, "Dale. Mientras, ¿tenés abiertas las métricas de la semana?"),
        (CO, "Sí, las tengo acá."),
        (IS, "Hola, hola, perdón la demora. Tuvimos una mañana de locos con lo de la jornada del sábado, estamos "
             "devolviendo herramientas."),
        (FR, "No pasa nada, Inés. ¿Cómo salió la jornada?"),
        (IS, "Muy bien. Vinieron más de ochenta voluntarios al arroyo y plantamos casi trescientos árboles. Tenemos "
             "muchísimas fotos, después se las paso por si sirven para diciembre."),
        (FR, "Sí, por favor. Justamente para diciembre teníamos pensado algo de las jornadas, después lo vemos. Arranco "
             "con la semana pasada. El jueves salió el post de las cuarenta y ocho escuelas, que anduvo bien: casi "
             "cuatrocientas cuentas alcanzadas, y lo compartieron varias escuelas desde sus perfiles."),
        (IS, "Sí, lo vi. Las directoras estaban felices."),
        (FR, "Y te debo una disculpa por las historias de adoptá un árbol. Vos habías pedido en la grilla pasarlas a esta "
             "semana y salieron igual el jueves. Se nos pasó el comentario cuando programamos."),
        (IS, "Sí, me di cuenta. Ese día estábamos con la jornada y nos entraron un montón de mensajes de gente preguntando "
             "por la adopción. Tardamos como dos días en contestar todo."),
        (FR, "Lo sé. Lucía ayudó a responder lo básico desde la cuenta, con la respuesta que tenemos armada, pero lo de "
             "pagos y certificados lo derivó a ustedes. Desde ahora, cualquier cambio de fecha que pidan en la grilla lo "
             "confirmamos por WhatsApp antes de programar, así no pasa otra vez."),
        (IS, "Dale, gracias. Igual lo bueno es que se adoptaron árboles, eh. Creo que fueron once ese fin de semana."),
        (FR, "¡Buenísimo! El sábado 15 salió el post de la charla de bienvenida para voluntarios, que fue el que mejor "
             "anduvo de la semana, arriba de seiscientos de alcance."),
        (IS, "Y se anotaron treinta y cinco para la charla, que es el récord del año."),
        (FR, "En general el mes viene bien. Estamos arriba de octubre en alcance, sobre todo por Instagram. Facebook se "
             "mantiene: es un público más grande de edad, que comparte mucho pero comenta poco."),
        (IS, "Sí, en Facebook están los socios de siempre. Los que donan todos los meses son más de Facebook que de "
             "Instagram."),
        (FR, "Lo tenemos en cuenta para diciembre. Y una consulta: en el post de las huertas de principio de mes alguien "
             "preguntó si la huerta de Soldati sigue abierta los sábados. Lucía no estaba segura y lo dejamos sin "
             "responder, para no decir algo equivocado."),
        (IS, "Sigue abierta, sí, de nueve a doce. Te lo paso por escrito para que lo tenga Lucía."),
        (FR, "Genial, gracias. Así le responde hoy."),
        (FR, "Excelente. Esta semana: el viernes 21, que es feriado puente, salen dos cosas. A la mañana las historias del "
             "desafío de ahorro de agua, con el sticker de slider, y a la tarde el carrusel de cómo es un taller de "
             "Escuelas Verdes por dentro. Como es feriado, queda programado y Lucía responde en horario reducido."),
        (IS, "Está bien. Para el carrusel del taller, ¿qué fotos usaron al final?"),
        (CO, "Las de la escuela de Lugano que nos mandaste en octubre. Son cinco placas: la observación, la siembra, el "
             "cuaderno de huerta y dos de los chicos con los plantines. Donde se ven caras usamos solo las que tenían "
             "autorización, como nos dijiste."),
        (IS, "Perfecto, gracias. Es importante lo de las autorizaciones, la escuela es muy estricta con eso."),
        (FR, "Y el miércoles 26 sale el post del ecopunto de Pompeya, qué se recibe. Ahí te quería pedir que confirmes con "
             "la cooperativa la lista de materiales. Pusimos cartón, papel, plástico limpio, vidrio y latas, y no "
             "estamos seguros de si reciben aceite usado."),
        (IS, "No, aceite no. El aceite lo reciben solo en el de Barracas, y los sábados. Lo de Pompeya está bien así. "
             "Igual se lo confirmo hoy a la gente de Nuevo Ciclo y te aviso."),
        (FR, "Perfecto. Con eso cerramos noviembre: ocho piezas, todas publicadas o programadas. Pasamos a diciembre. La "
             "idea es mandarte la grilla el lunes 24 para que la puedan aprobar antes del viernes 28. ¿Qué tienen ustedes "
             "en el calendario?"),
        (IS, "Tenemos el Día de Dar, el martes 2, que para nosotros es importante porque es cuando más donaciones entran en "
             "el año. Después el Día del Voluntariado, que es el sábado 6... no, pará, es el viernes 5. Bueno, el 5. Y "
             "queremos cerrar el año con un balance de lo que se hizo en 2025."),
        (FR, "Genial, encaja con lo que pensamos. Para el Día de Dar, un post con el pedido de donación y el link. Para el "
             "5, un post por el día del voluntariado y un carrusel de la jornada en el arroyo, hora por hora, con las "
             "fotos del sábado."),
        (IS, "Para el Día de Dar queremos empujar Socios Verdes, la donación mensual, más que la donación única. Es lo "
             "que nos sostiene el año."),
        (FR, "Dale. Entonces el post va con el link al formulario de Socios Verdes y el copy apunta a la donación "
             "mensual. Camila, ¿lo armás con la gráfica de la campaña de mitad de año?"),
        (CO, "Sí, tengo los archivos. La adapto."),
        (IS, "Me encanta lo de hora por hora."),
        (CO, "Para eso necesitaría las fotos en buena calidad, las originales, no las que se mandaron por WhatsApp."),
        (IS, "Sí, te las subo hoy a la tarde a la carpeta compartida."),
        (FR, "Y para cerrar el año, un carrusel de lo que lograron en 2025: las huertas, las escuelas, los árboles, los "
             "ecopuntos. ¿Nos podrás pasar los números finales?"),
        (IS, "Sí, los tiene Carmen. Te adelanto: veinte huertas, cuarenta y ocho escuelas y diez ecopuntos. Los árboles "
             "los estamos contando todavía, te los confirmo la semana que viene."),
        (FR, "Perfecto. Y si les parece, una pieza con la historia de algún voluntario. ¿Hay alguien que se preste?"),
        (IS, "Sí, Lucas. Es un chico de diecinueve años que este año plantó sus primeros cien árboles. Ya le pregunté y le "
             "encanta la idea."),
        (FR, "Genial. Con eso tenemos casi toda la grilla. La armamos y te la mandamos el lunes."),
        (IS, "Dale. Una cosa más: Carmen me preguntó si podemos hacer algo especial por los quince años de la Fundación, "
             "que son en abril. Quiere empezar a pensarlo."),
        (FR, "Sí, claro. Lo hablo con Julieta y con Tomás y les armamos una propuesta. Puede ser algo de identidad, un "
             "rediseño de marca para los quince años. ¿Para cuándo la necesitarían?"),
        (IS, "Antes de fin de año estaría bien, así Carmen la presenta en la reunión de comisión directiva de enero."),
        (FR, "Dale, apuntamos a mediados de diciembre."),
        (IS, "Genial. Bueno, me tengo que ir que tengo otra reunión. Gracias, chicos."),
        (CO, "Chau, Inés, gracias."),
        (FR, "Chau, buena semana."),
    ]

    def i_of(prefix):
        return next(i for i, (_, t) in enumerate(turns) if t.startswith(prefix))

    return Meeting(
        "MEET-26", "Brote Sur x Puentes Verdes - Status semanal", at("2025-11-17", "10:00"),
        (FR, "facundo@brotesur.com.ar"), [CO, FR, IS], turns,
        summary=("Facundo Romero, Camila Ortiz e Inés Saravia repasaron la semana anterior y lo que se publica hasta fin "
                 "de mes, y planificaron la grilla de diciembre. Las historias de «Adoptá un árbol» salieron el 13/11 "
                 "aunque la Fundación había pedido moverlas; Brote Sur va a confirmar por WhatsApp los cambios de fecha "
                 "antes de programar. La grilla de diciembre se envía el lunes 24/11 para aprobar antes del 28/11. La "
                 "Fundación pidió una propuesta por sus 15 años (abril de 2026) para mediados de diciembre."),
        details=[
            ("Semana anterior", "El post de las 48 escuelas de Escuelas Verdes (13/11) llegó a casi 400 cuentas. El de la "
             "charla de bienvenida para voluntarios (15/11) superó las 600 y sumó 35 inscriptos.", i_of("Sí, por favor")),
            ("Historias del 13/11", "Inés Saravia había pedido pasarlas a esta semana por la jornada de voluntariado; "
             "salieron igual y generaron muchos mensajes. Se adoptaron 11 árboles ese fin de semana.",
             i_of("Y te debo una disculpa")),
            ("Esta semana y el 26/11", "El viernes 21 (feriado) salen las historias de ahorro de agua y el carrusel del "
             "taller de Escuelas Verdes, con fotos autorizadas de la escuela de Lugano. El ecopunto de Pompeya no recibe "
             "aceite; solo el de Barracas, los sábados.", i_of("Excelente. Esta semana")),
            ("Grilla de diciembre", "Día de Dar (2/12), Día del Voluntariado (5/12) con un carrusel de la jornada en el "
             "arroyo, balance 2025 (20 huertas, 48 escuelas, 10 ecopuntos; árboles a confirmar) y la historia de Lucas y "
             "sus primeros 100 árboles.", i_of("Perfecto. Con eso cerramos")),
            ("15 años de la Fundación", "Carmen Lozano quiere una acción especial por los 15 años (abril de 2026). Brote "
             "Sur enviará una propuesta a mediados de diciembre.", i_of("Dale. Una cosa más")),
        ],
        steps=[
            (IS, "Confirmar con la cooperativa Nuevo Ciclo la lista de materiales del ecopunto de Pompeya."),
            (IS, "Subir a la carpeta compartida las fotos originales de la jornada en el arroyo."),
            (IS, "Enviar el número final de árboles plantados en 2025."),
            (FR, "Enviar la grilla de diciembre el lunes 24/11 para aprobar antes del viernes 28/11."),
            (FR, "Preparar con Julieta Sosa y Tomás Ledesma una propuesta para los 15 años de la Fundación."),
            (FR, "Confirmar por WhatsApp los cambios de fecha pedidos en la grilla antes de programar."),
        ])


def sample_meetings():
    return [meet_06(), meet_26()]


# =================================================================== key meetings (MEET-01..12, except 06)
# Facts follow verdad (reuniones, proyectos, propuestas, pauta, hechos_correo) and the project follow-up sheets of the
# client folders (cp_a/cp_b). What is not there is kept small and listed in the build report.
TL, VP, CM, JS = "Tomás Ledesma", "Valeria Ponce", "Carolina Méndez", "Julieta Sosa"
RB, FG = "Rocío Benítez", "Florencia Giménez"
RL, EG = "Ramiro Lucero", "Elena Godoy"
MH, TB = "Megan Holloway", "Tyler Brandt"
MQ = "Martina Quiroga"
SA = "Sergio Albarracín"
LB, MO = "Lorena Báez", "Martín Ocampo"
HG = "Héctor Gaitán"
BS, EB, SAR = "Bruno Salvatierra", "Ezequiel Barros", "Sofía Arguello"


def _mk(mid, title, when, org, guests, turns, summary, details, steps, client="", confidencial=False):
    """details: [(title, text, prefix of the turn it anchors to)]."""
    def i_of(prefix):
        return next(i for i, (_, t) in enumerate(turns) if t.startswith(prefix))
    m = Meeting(mid, title, when, org, sorted(guests), turns, summary,
                [(a, b, i_of(c)) for a, b, c in details], steps)
    m.client, m.confidencial = client, confidencial
    return m


def meet_01():
    """MEET-01 · Wednesday 15/1/2025 11:00 · kick-off of «Verano a sorbos» (P-25-01, v2 20.300.000 approved 13/1) and,
    on the same call, the calendar of the 6 retainer reels a month (CT-R1-2025)."""
    turns = [
        (AG, "Hola, buen día. ¿Me escuchan?"),
        (GF, "Hola, Agus. Sí, perfecto. Estoy con Diego acá en la sala de reuniones, pero entramos cada uno desde su "
             "compu, así no nos pisamos con el audio."),
        (DA, "Hola, hola. Buen día."),
        (TL, "Buen día a todos. Tomás, de Brote Sur. Con Diego ya nos conocemos de la reunión en la planta."),
        (DA, "Sí, claro. Qué tal, Tomás."),
        (AG, "¿Cómo están por allá? Acá en Buenos Aires ayer hizo treinta y cinco grados."),
        (GF, "Acá parecido. Medio Córdoba está en las sierras y la otra mitad está acá derritiéndose. Y Compras volvió el "
             "lunes de vacaciones, así que imaginate cómo está la bandeja de entrada."),
        (AG, "Me imagino. Justamente, arranco por lo administrativo así lo sacamos de encima. Gabi, gracias por la "
             "aprobación del lunes. Carolina les mandó ayer la factura del anticipo del cincuenta por ciento, para no "
             "frenar la producción."),
        (GF, "Sí, la vi. Ojo con eso: la orden de compra todavía no salió. Como pasa los veinte millones, la tiene que "
             "firmar la Gerencia General, y con la vuelta de las vacaciones puede tardar unos días. Esta semana sale "
             "seguro."),
        (AG, "Perfecto. ¿Hay algo que tengamos que hacer con la factura del anticipo?"),
        (GF, "Por ahora no. Pero Compras seguro les va a pedir que la del saldo cite el número de la orden y la "
             "posición. Son muy estrictos con eso. Te lo aviso para que Carolina lo tenga en cuenta."),
        (AG, "Anotado. Le digo a Caro que la factura del saldo salga con la OC. Bueno, vamos a lo lindo. La idea de hoy "
             "es repasar el cronograma, que Tomás les cuente cómo vamos a bajar la idea, y al final cerrar el calendario "
             "de reels del abono, que les debo desde diciembre."),
        (GF, "Dale. Tenemos hasta las doce menos cuarto, después Diego tiene planta."),
        (AG, "Llegamos. Les comparto pantalla con el cronograma. ¿Lo ven?"),
        (DA, "Sí, se ve."),
        (AG, "Bien. Lo importante es una fecha: salimos al aire el lunes 3 de febrero, con el lanzamiento del 200 ml en "
             "los kioscos. Todo está armado para llegar a eso con un poco de aire. Esta semana, el viernes 17, les "
             "presentamos el concepto y el key visual terminados. Ahí necesitamos que lo vea Legales, porque el 200 ml "
             "lleva sello."),
        (DA, "Sí, lleva el de exceso en azúcares. Silvia va a querer ver el tamaño del sello en todo, en el KV y en cada "
             "pieza. No es negociable."),
        (TL, "Lo tenemos en cuenta desde el boceto. El sello va en el tamaño que pide la norma y en el lugar que "
             "corresponde. Si Silvia nos pasa la guía que usan internamente, mejor todavía."),
        (DA, "Te la mando. La tenemos en un PDF, con ejemplos de lo que sí y lo que no."),
        (AG, "Genial. Entonces, concepto el viernes 17 y la aprobación, con Legales incluido, la necesitamos para el "
             "miércoles 22. Si se demora, nos come el rodaje."),
        (GF, "El 22 está bien. Le aviso hoy a Silvia que el viernes le llega algo, así se lo reserva."),
        (AG, "Gracias. El rodaje del spot es el jueves 23, con Faro Films. Exteriores en la Costanera Norte, temprano a "
             "la mañana por la luz, y a la tarde estudio en Palermo para los planos de producto. Y el viernes 24 es la "
             "jornada de fotos lifestyle con el 200 ml, con Gastón Medina, el fotógrafo con el que trabajamos siempre."),
        (DA, "¿Y los packshots del litro? En la propuesta decía que salían del banco nuestro."),
        (AG, "Exacto, eso fue lo que sacamos en la versión dos. Las fotos de producto del litro las tomamos del banco de "
             "imágenes de ustedes. Diego, ¿nos podés dar acceso a la carpeta?"),
        (DA, "Sí, hoy te doy acceso. Están las del litro de frutilla, vainilla y durazno, en fondo blanco y en "
             "situación. Algunas son de 2023, pero el envase no cambió."),
        (AG, "Perfecto. Sigo: el kit para kioscos, el afiche y el cartel de heladera con la adaptación a stopper y a "
             "exhibidor, va a la imprenta de ustedes el lunes 27. Necesitamos las medidas exactas de la imprenta, porque "
             "la última vez que hicimos un exhibidor, en otra marca, nos pasaron una medida y después era otra."),
        (GF, "Te las paso yo. La imprenta es la de siempre, la de Alta Córdoba. Les pido que manden el PDF con sangrado "
             "y marcas de corte, porque si no lo rebotan."),
        (DA, "Del kit, lo que más me importa es el cartel de heladera. El kiosquero pone lo que le dan, pero si el cartel "
             "es grande, tapa la heladera y lo saca. Tiene que ser angosto."),
        (TL, "Lo pensamos como una tira vertical, al costado de la puerta, con los tres sabores uno abajo del otro. El "
             "afiche es para la vidriera y el stopper va en el estante. ¿Tienen fotos de heladeras de kioscos reales? "
             "Así probamos cómo queda."),
        (DA, "Tengo un montón, de los vendedores. Te mando una carpeta con fotos de heladeras de Córdoba y de Rosario."),
        (AG, "Hecho. Después, vía pública: son cuatro piezas para Córdoba capital, con las medidas del plan que armó "
             "Compras. Esas salen el miércoles 29."),
        (GF, "En Rosario no va vía pública, ¿no? Lo hablamos así."),
        (AG, "No, en Rosario todo va al punto de venta, como quedó en la versión dos. Y el spot con los cortes de "
             "quince y de seis segundos los necesitamos aprobados el viernes 31, para entregarle los archivos a la "
             "central de medios ese mismo día."),
        (GF, "La central ya tiene la pauta cerrada: tele regional en Córdoba y digital. Ustedes solo les entregan los "
             "archivos en los formatos que piden. Te paso el contacto de la planificadora."),
        (DA, "¿Y la jornada de fotos dónde es?"),
        (AG, "En Buenos Aires también, en una casa con pileta en zona norte que alquila Gastón, y una esquina de kiosco "
             "en Vicente López. Rocío, nuestra directora de arte, arma la lista de tomas: el 200 ml en la mano, en la "
             "heladera del kiosco, en la conservadora, en la mesa de la pileta. De cada sabor."),
        (DA, "Que haya fotos del 200 ml solo, sin gente, para los distribuidores. Las piden siempre para los catálogos."),
        (AG, "Dale, sumamos packshots del 200 ml en situación, sin gente. Los de fondo blanco no, porque esos los tienen "
             "del envase."),
        (GF, "¿Y la vía pública qué va a decir? Son cuatro piezas nada más, que se entiendan de lejos."),
        (TL, "Muy simple: el envase grande, transpirado, el sabor y «Verano a sorbos». Una por sabor y una con los tres. "
             "Casi sin texto. En vía pública, si tenés que leer más de cinco palabras, perdiste."),
        (GF, "Me gusta. Y el sello, que se vea. En la vía pública es donde más nos controlan."),
        (TL, "Se ve, del tamaño que corresponde. No lo vamos a esconder."),
        (AG, "Buenísimo. Y en redes: los cuatro reels de «Momentos a sorbos» salen los lunes, uno por semana, del 3 al "
             "24 de febrero, y las doce piezas estáticas quedan listas el viernes 7. La entrega final de originales, con "
             "todo abierto, es el 28 de febrero."),
        (GF, "¿Los reels se filman el mismo día del spot?"),
        (AG, "Se aprovecha el mismo día y la misma gente: Nicolás, nuestro productor, está en el rodaje y filma en "
             "vertical en paralelo. Así no pagamos dos jornadas. Los dos primeros reels los tienen para aprobar el 31 y "
             "los otros dos a mediados de febrero."),
        (GF, "Perfecto. ¿Y en redes qué más hay, además de los reels?"),
        (AG, "Las doce piezas: el lanzamiento del 200 ml, un carrusel con los tres sabores, un post por sabor, dónde "
             "conseguirlo, uno del litro para la mesa de la casa, para que no quede afuera, y a fin de mes un carrusel "
             "con los momentos a sorbos que nos manden los seguidores."),
        (GF, "¿Eso es un concurso? Porque si es concurso necesito bases y Legales."),
        (AG, "No, no es concurso. Les pedimos que nos etiqueten y repostemos los que nos gusten, con permiso de cada "
             "uno. Sin premio, para no tener que hacer bases."),
        (GF, "Ah, bien. Así sí."),
        (DA, "Y si comentan por el azúcar, por el sello, ¿qué contestan? Porque va a pasar."),
        (AG, "Lo tenemos previsto: una respuesta tipo que nos tiene que aprobar Legales, corta y sin discutir. Algo como "
             "que es una bebida para disfrutar en el momento y que la información nutricional está en el envase. Te la "
             "mando junto con el concepto, así Silvia ve las dos cosas juntas."),
        (GF, "Buenísimo. Que sea corta. Si nos ponemos a explicar, es peor."),
        (DA, "Una pregunta con las piezas: ¿el precio va en algún lado?"),
        (GF, "No, sin precio. Varía mucho por zona y por kiosco, y si ponemos un precio sugerido nos llaman los "
             "distribuidores. En ninguna pieza."),
        (AG, "Sin precio en ninguna pieza. Lo anoto como regla de la campaña. Tomás, ¿contás la idea?"),
        (TL, "Sí. La idea ya la vieron en la propuesta, así que les cuento cómo la vamos a bajar. «Verano a sorbos» "
             "habla de esos momentos chiquitos del verano en los que querés algo frío, ya, en la mano. No es el "
             "desayuno ni la mesa familiar, que es donde está el litro. Es la calle, el después de algo."),
        (GF, "Eso me gusta mucho. Es lo que siempre nos faltó."),
        (TL, "Por eso el 200 ml es el protagonista: entra en la mano, se toma en el momento. Los cuatro reels son cuatro "
             "momentos: la vuelta de la pileta, la siesta, la parada antes del colectivo y la vuelta del río. Cada uno "
             "arranca con una situación que cualquiera reconoce y cierra con el sorbo."),
        (DA, "¿Y los sabores? Para nosotros es clave que se vean los tres. Frutilla, vainilla y durazno."),
        (TL, "Cada momento tiene un sabor, para que se los aprendan. La pileta con frutilla, la siesta con vainilla, el "
             "colectivo con durazno. Y el de la vuelta del río cierra con los tres juntos, en la conservadora."),
        (DA, "Bien. Y en el spot, que el cierre sea con los tres sabores. Es lo que más nos piden los distribuidores: "
             "que el kiosquero sepa que hay tres."),
        (TL, "Dale, el cierre del spot va con los tres, en fila. Lo sumo al guion que le paso hoy a Faro."),
        (GF, "¿Nos contás el spot? El de treinta, digo. Lo vi en la propuesta pero en dibujitos."),
        (TL, "Sí. Arranca en silencio, con el sonido de la calle en verano: una chicharra, un colectivo que frena. Plano "
             "de una mano que abre la heladera de un kiosco y saca un 200 ml. Corte. Las dos amigas de la pileta, el "
             "pibe que se despierta de la siesta, la señora en la parada del colectivo. Cada uno con su sorbo, en un "
             "plano cerrado, casi sin diálogo."),
        (GF, "¿Sin locución?"),
        (TL, "Con una locución corta al final, nada más: «Verano a sorbos. Nuevo 200 ml de Lácteos del Plata». Y el "
             "cierre con los tres sabores en fila sobre el mostrador. El de quince segundos es la parada del colectivo y "
             "el cierre, y el de seis es solo el sorbo y la marca, para digital."),
        (DA, "¿La música?"),
        (TL, "Original, la hace un músico con el que trabaja Faro. No queremos un tema conocido, porque los derechos para "
             "tele regional y digital salen una fortuna y además nos ata a un plazo."),
        (GF, "Mejor así. El año pasado tuvimos un problema con eso en otra campaña y Legales no se olvida."),
        (TL, "Y un detalle: el envase siempre transpirado, con gotitas. Para eso lo de tener producto frío todo el día."),
        (GF, "Otra cosa con el casting. Por la ley de etiquetado, como el 200 ml tiene sello, no puede haber chicos "
             "tomándolo. Ni chicos ni nada que parezca dirigido a chicos. Adultos y adolescentes grandes, y aun así "
             "Silvia prefiere adultos."),
        (TL, "Sí, lo sabemos. El casting es de veinticinco a treinta y cinco años. En la pileta, por ejemplo, son dos "
             "amigas que vuelven caminando con las ojotas en la mano. Nada de familias con nenes."),
        (GF, "Perfecto. Y nada de personajes animados, que también es un tema con la ley."),
        (TL, "No hay. Todo es gente real, filmada."),
        (DA, "Una consulta sobre el durazno. En Rosario es el que más sale, por lejos. ¿Podemos hacer algo con eso?"),
        (TL, "Podemos hacer un post del durazno pensado para Rosario, con un guiño a los kiosqueros. Algo como «el más "
             "pedido en Rosario, lo dicen ellos, no nosotros». Lo vemos en las piezas estáticas."),
        (DA, "Me encanta. Los kiosqueros de Rosario son muy de opinar."),
        (GF, "Mientras sea verdad. ¿Diego, eso lo tenemos medido?"),
        (DA, "Sí, por los pedidos de la distribuidora. Durazno es casi la mitad de lo que piden en Rosario."),
        (AG, "Buenísimo. Ahora, el sampling. Gabi, ¿el sampling lo sigue haciendo la agencia de BTL de ustedes?"),
        (GF, "Sí, como siempre. Son dos: el sábado 15 de febrero en la costanera de Villa Carlos Paz y el sábado 22 en "
             "la costanera de Rosario. En Rosario calculan tres mil muestras en una tarde."),
        (AG, "Para el stand nos pidieron piezas: la lona de fondo, el mostrador y una bandera. Lo hacemos con las horas "
             "de adaptaciones que están en la propuesta, son veinticinco horas. Lo que no hacemos es producción ni "
             "impresión del stand, eso es de la agencia de BTL."),
        (GF, "Sí, sí. Ellos imprimen y arman. Ustedes les mandan los archivos. Les paso el contacto de Lorena, la de "
             "BTL. Bueno, Lorena no, Luciana. Siempre me confundo."),
        (AG, "Jaja. Pasame el mail y yo la busco. Y Lucía, nuestra community manager, puede hacer historias en vivo "
             "desde los dos samplings, si la agencia de BTL le manda fotos y videos en el momento. No viajamos, pero las "
             "historias salen igual."),
        (GF, "Eso me encanta. Que se vea la gente probando."),
        (DA, "Y que se vean los tres sabores en la heladera del stand, por favor."),
        (AG, "Anotado. Le pido a la agencia de BTL que la heladera del stand tenga los tres sabores al frente. Sigo con "
             "los kioscos: ¿en cuántos va a estar el 200 ml el 3 de febrero?"),
        (DA, "En mil doscientos kioscos de Córdoba, Rosario y el AMBA. La distribución arranca la semana del 27 de enero, "
             "así que el 3 ya está en heladera."),
        (AG, "Perfecto. Hacemos un carrusel con las zonas donde se consigue, así la gente no pregunta por mensaje. Lucía "
             "ya sabe que si preguntan dónde comprar, deriva al cero ochocientos."),
        (DA, "Te paso el listado por zona. No es por kiosco, es por barrio, porque cambia todas las semanas."),
        (AG, "Por barrio está perfecto. Bueno, una más de la campaña: aprobaciones. Para no trabarnos, propongo que el "
             "circuito sea así: les mandamos todo a Gabi y a Diego juntos, Gabi responde con el OK final, y lo que tenga "
             "sello o un claim lo ve Silvia antes. ¿Les sirve?"),
        (GF, "Sí. Y lo que tenga un dato de proceso o nutricional, lo ve el ingeniero Ferrero, de Calidad. Le gusta ver "
             "todo, aunque sea una coma."),
        (DA, "Es así. Mejor que lo vea antes y no después, en los comentarios."),
        (AG, "Perfecto. Entonces: Gabi da el OK final, Silvia ve lo que tiene sello o claim y Ferrero lo que tenga dato "
             "de proceso o nutricional. Tiempos de respuesta: necesitamos cuarenta y ocho horas, como máximo, para "
             "llegar."),
        (GF, "Cuarenta y ocho horas está bien. Si algo se traba, me escribís por WhatsApp."),
        (TL, "Una cosa más mía. Para el rodaje necesitamos producto: unas cuarenta unidades de cada sabor del 200 ml, "
             "porque se calientan rápido con las luces y hay que ir cambiando. ¿Llegan a Buenos Aires para el 22?"),
        (DA, "Sí, te los mando por el transporte que usamos con los distribuidores de AMBA. Pasame la dirección de la "
             "productora. Y que tengan una heladera, porque si no, a la tarde están tibios."),
        (TL, "La productora tiene heladera, pero se lo recuerdo. Gracias."),
        (AG, "Bueno, con eso cerramos la campaña. Lo último: el calendario de reels del abono. Como está en el contrato "
             "nuevo, son seis reels por mes. La idea es fijar un calendario para que no sea cada mes una discusión de "
             "qué sale y cuándo."),
        (GF, "Sí, eso lo quiero cerrar hoy. En diciembre hubo meses de cuatro y meses de ocho y la Dirección no "
             "entiende por qué."),
        (AG, "Totalmente. La propuesta es esta: seis por mes, más o menos uno cada cinco días, siempre a las ocho de la "
             "noche, que es cuando mejor rinden. Y la mezcla, siempre parecida: dos o tres de recetas, dos o tres de "
             "humor, y uno de la planta o de Calidad."),
        (GF, "¿Uno de la planta por mes? Me parece bien. El de ayer, el de un día en la planta, quedó muy lindo."),
        (AG, "Gracias. Ya está pasando las veinticinco mil reproducciones en un día."),
        (GF, "Mandame la versión vertical para historias la semana que viene, que la quiero subir en la cuenta de "
             "recursos humanos."),
        (AG, "Dale, la semana que viene te la paso. Y lo de la campaña: los cuatro de «Momentos a sorbos» son de la "
             "campaña, no cuentan en los seis del abono. En febrero van a ver diez reels: seis del abono y cuatro de la "
             "campaña."),
        (GF, "Eso está bien que lo digas, porque si no el mes que viene me preguntan por qué bajaron."),
        (DA, "¿Y en las recetas podemos meter los bebibles? Si no, siempre es dulce de leche y queso."),
        (AG, "Sí, una por mes puede ser con bebibles: un licuado, un helado, algo así. Siempre que no sea el 200 ml con "
             "sello dirigido a chicos, obvio."),
        (DA, "Obvio. Bien."),
        (GF, "Una pregunta más del calendario: ¿qué pasa con los feriados? Si un reel cae un feriado largo, ¿se mueve?"),
        (AG, "No se mueve: en los feriados la gente está más en el celular, así que si cae un feriado, mejor. Lo que sí "
             "cambiamos es el tema: en un finde largo va una receta para hacer con tiempo, no algo de oficina."),
        (GF, "Tiene sentido. ¿Y si un mes hay algo de la empresa, un lanzamiento, una fecha?"),
        (AG, "Ese reel reemplaza a uno del mes, no se suma. Para sumar uno más, lo tenemos que cotizar aparte, porque el "
             "abono son seis. Te lo digo ahora para que quede claro desde el principio."),
        (GF, "Sí, está bien. Seis son seis. Si un mes necesitamos más, lo hablamos y lo cotizan."),
        (DA, "¿Y quién elige las recetas? Porque Calidad a veces nos pide que no mostremos ciertas cosas, como leche "
             "cruda o huevos crudos."),
        (AG, "Las propone Ignacio, nuestro diseñador senior, que además cocina muy bien, y van en la grilla del mes con "
             "el texto. Si algo no va por Calidad, lo marcan en la grilla y lo cambiamos antes de filmar."),
        (DA, "Perfecto. Le aviso a Ferrero que en la grilla va a ver las recetas con tiempo."),
        (TL, "Y los de humor los escribe Santiago, el redactor. Si alguno les parece demasiado, también se marca en la "
             "grilla. Preferimos que nos frenen antes y no después de publicar."),
        (GF, "Me parece bien. La Dirección es bastante conservadora con el humor, así que mejor ir de a poco."),
        (AG, "De a poco, sí. Y si algún reel de humor no funciona, lo vemos en el reporte del mes y ajustamos la mezcla. "
             "La idea es que el calendario sea fijo pero no rígido."),
        (GF, "Fijo pero no rígido. Me gusta, se lo voy a decir así a la Dirección."),
        (GF, "Entonces aprobado el calendario: seis reels por mes, uno cada cinco días más o menos, a las ocho de la "
             "noche, con esa mezcla. Y los de campaña, aparte."),
        (AG, "Perfecto. Les mando el calendario de febrero a marzo por mail, con las fechas de los seis de cada mes, y "
             "los de campaña marcados en otro color."),
        (GF, "Genial. ¿Algo más?"),
        (AG, "Una sola cosa más: cómo medimos. Para el cierre, en marzo, les armamos un informe de la campaña con lo de "
             "redes: alcance, reproducciones de los cuatro reels, guardados y comentarios, y las historias de los "
             "samplings. Lo de tele y digital lo mide la central, así que si nos pasan su informe lo sumamos en un solo "
             "documento."),
        (GF, "Sí, eso me sirve mucho para la Dirección. Y si pueden, separado por red: Instagram, Tik Tok y Facebook."),
        (AG, "Separado por red, como el reporte mensual."),
        (DA, "Y las ventas las pongo yo. Tengo los pedidos de los distribuidores por semana."),
        (AG, "Buenísimo. Entonces es un informe de cierre con las tres patas: redes, medios y ventas."),
        (AG, "Repaso rápido lo que quedó, así lo tenemos todos. Concepto y key visual el viernes 17. Aprobación con "
             "Legales el miércoles 22. Rodaje el 23 y fotos el 24. Kit de kioscos a la imprenta el 27, vía pública el "
             "29, spot y cortes aprobados el 31 y salida al aire el lunes 3. Final de originales, el 28 de febrero."),
        (TL, "Y de mi lado: el cierre del spot con los tres sabores, casting de adultos y nada que parezca para chicos."),
        (GF, "Perfecto. De nuestro lado: la orden de compra esta semana, la guía de Legales, el acceso al banco de "
             "imágenes, las medidas de la imprenta y el contacto de la central de medios y de la agencia de BTL."),
        (DA, "Y los doscientos ml para el rodaje, ciento veinte en total. Les escribo hoy."),
        (AG, "Buenísimo. Muchas gracias a los dos. Que tengan buena semana."),
        (GF, "Gracias, chicos. Vamos con todo."),
        (TL, "Gracias. Chau."),
        (DA, "Chau, chau."),
    ]
    return _mk(
        "MEET-01", "Kick-off Verano a sorbos - Lácteos del Plata x Brote Sur", at("2025-01-15", "11:00"),
        (AG, "agustina@brotesur.com.ar"), [AG, TL, GF, DA], turns,
        summary=("Agustina Paz, Tomás Ledesma, Gabriela Funes y Diego Arce hicieron el kick-off de la campaña «Verano a "
                 "sorbos» del bebible de 200 ml, aprobada el 13/1 (versión 2). Repasaron el cronograma hasta la salida "
                 "al aire del lunes 3/2 y la entrega final del 28/2, las reglas de la campaña (sello de advertencia, "
                 "casting adulto, sin precio en ninguna pieza) y el circuito de aprobaciones con Legales y Calidad. En "
                 "la misma reunión, Lácteos aprobó el calendario de reels del abono: seis por mes, a las 20 h, con "
                 "recetas, humor y planta; los cuatro reels de la campaña van aparte."),
        details=[
            ("Administración", "La orden de compra de la campaña la firma la Gerencia General (supera los 20 millones) "
             "y sale esta semana. La factura del anticipo salió el 14/1 sin orden de compra; la del saldo tiene que "
             "citar la OC y la posición.", "Sí, la vi. Ojo con eso"),
            ("Cronograma", "Concepto y KV el 17/1; aprobación con Legales el 22/1; rodaje del spot con Faro Films el "
             "23/1 (Costanera Norte y estudio en Palermo); fotos lifestyle del 200 ml con Gastón Medina el 24/1; kit de "
             "kioscos a la imprenta de Lácteos el 27/1; vía pública de Córdoba (4 piezas) el 29/1; spot y cortes de "
             "15 y 6 segundos aprobados el 31/1; salida al aire el lunes 3/2; entrega de originales el 28/2.",
             "Bien. Lo importante es una fecha"),
            ("La idea", "Cuatro reels «Momentos a sorbos», uno por semana desde el 3/2: la vuelta de la pileta "
             "(frutilla), la siesta (vainilla), antes del colectivo (durazno) y la vuelta del río (los tres). El spot "
             "cierra con los tres sabores.", "Por eso el 200 ml es el protagonista"),
            ("Reglas de la campaña", "El 200 ml lleva sello de advertencia: Legales revisa el tamaño en cada pieza. "
             "Casting de 25 a 35 años, sin chicos ni personajes animados. Sin precio en ninguna pieza.",
             "Otra cosa con el casting"),
            ("Sampling y kioscos", "La agencia de BTL de Lácteos hace los samplings del 15/2 (Villa Carlos Paz) y del "
             "22/2 (Rosario, 3.000 muestras); Brote Sur envía los archivos del stand con las horas de adaptaciones. "
             "El 200 ml llega a 1.200 kioscos de Córdoba, Rosario y AMBA.", "Sí, como siempre. Son dos"),
            ("Calendario de reels del abono", "Lácteos aprobó seis reels por mes, uno cada cinco días aproximadamente, a "
             "las 20 h: dos o tres de recetas, dos o tres de humor y uno de la planta o de Calidad. Los reels de "
             "campaña no cuentan dentro de los seis.", "Bueno, con eso cerramos la campaña"),
        ],
        steps=[
            (GF, "Enviar la orden de compra de la campaña cuando la firme la Gerencia General."),
            (DA, "Enviar la guía de Legales sobre el sello de advertencia y dar acceso al banco de imágenes del 1 L."),
            (GF, "Pasar las medidas de la imprenta y los contactos de la central de medios y de la agencia de BTL."),
            (DA, "Enviar 40 unidades de cada sabor del 200 ml a la productora para el 22/1."),
            (TL, "Sumar al guion del spot el cierre con los tres sabores."),
            (AG, "Avisar a Carolina Méndez que la factura del saldo cite la orden de compra."),
            (AG, "Enviar el calendario de reels de febrero y marzo, con los de campaña marcados aparte."),
            (AG, "Enviar a Gabriela Funes la versión vertical del reel de la planta para historias."),
        ], client="R1")


def meet_02():
    """MEET-02 · Wednesday 5/3/2025 10:00 · Vendimia 2025 «Subí a la cosecha» (P-25-02) follow-up after the Perdriel
    shoot (27-28/2). Ramiro asks to add paid media in Mendoza for April; it is quoted apart (Florencia, 7/3)."""
    turns = [
        (AG, "Hola, buen día. ¿Me escuchan bien?"),
        (RL, "Hola, Agustina. Sí, perfecto. Elena está entrando, estaba con un grupo en la galería."),
        (RB, "Hola, Ramiro. Buen día."),
        (RL, "Hola, Rocío. ¿Cómo volvieron? Las jornadas fueron intensas."),
        (RB, "Muertos, pero contentos. Volvimos el sábado a la noche. Gastón no paraba de mostrar fotos en el avión."),
        (EG, "Hola, perdón. Tenía un grupo de brasileros que no se quería ir de la degustación."),
        (AG, "Hola, Elena. No pasa nada. Bueno, ¿arrancamos? Les propongo esto: primero cómo quedaron las fotos y los "
             "reels, después la landing, que es lo más urgente, y al final el material para la bodega y las vinotecas. "
             "Ramiro, me dijiste que querías plantear algo, ¿lo dejamos para el final?"),
        (RL, "Sí, al final. Es una idea, nada grave."),
        (AG, "Dale. Rocío, ¿contás lo de las jornadas?"),
        (RB, "Sí. De las dos jornadas salieron más de mil cuatrocientas fotos en bruto. Ahora estamos en la selección: "
             "la idea es llegar a unas doscientas editadas, que quedan como banco de fotos de la bodega. Ya tenemos la "
             "primera tanda de cuarenta para redes y para la landing. Se las subí ayer a la carpeta compartida."),
        (RL, "Las vi anoche. Son increíbles. La de las manos con el racimo y la tijera es la mejor foto que tuvimos en "
             "veinte años."),
        (RB, "Esa es de Don Ernesto. Le pedimos que repitiera el corte como cinco veces y no se quejó ni una."),
        (EG, "Don Ernesto lleva veintidós cosechas con nosotros. Está feliz, le mostré las fotos en el celular y se las "
             "mandó a toda la familia."),
        (AG, "Eso es lo que queremos que se vea en la campaña. Elena, gracias por las autorizaciones, sin eso no "
             "podíamos usar ni una cara."),
        (EG, "No, por favor. Los cosechadores firmaron todos, menos dos que no quisieron salir. Esos van de espaldas o "
             "no van."),
        (RB, "Ya están marcados en la selección. No aparecen de frente en ninguna."),
        (RL, "Y las fotos, ¿quedan para nosotros? Digo, para usarlas en la web, en prensa, en lo que sea."),
        (AG, "Sí, el banco de fotos editadas es para la bodega. Lo único que les pedimos es que cuando salga alguna en "
             "prensa pongan el crédito de Gastón."),
        (RL, "Obvio. Ya me pidieron fotos de una revista de vinos para un artículo de abril, así que les van a venir "
             "bárbaro."),
        (AG, "¿Y cómo viene la cosecha, Ramiro? ¿Ya arrancaron con el malbec?"),
        (RL, "El chardonnay ya está todo adentro. El malbec arrancó esta semana y viene bien, sin piedra, que es lo "
             "único que pedimos."),
        (EG, "Y con mucha gente. El fin de semana de las jornadas tuvimos la galería llena, y eso que todavía no había "
             "salido nada."),
        (RB, "Elena, una pregunta para los copys. A las chicas del cuartel cuatro, ¿las nombramos? ¿Les preguntaste?"),
        (EG, "Les pregunté. Quieren que vaya el nombre de pila, nada más. Te paso los nombres por WhatsApp."),
        (RB, "Perfecto. Y a Don Ernesto lo nombramos así, Don Ernesto."),
        (EG, "Así le dicen todos. Si le ponés el apellido no lo reconoce nadie."),
        (AG, "Perfecto. Los reels: los dos primeros de «Manos de cosecha» están en edición con Nicolás. El de Don Ernesto "
             "y el de las chicas del cuartel cuatro. Los tienen el viernes 7 para aprobar."),
        (RL, "¿El de las chicas es el que estaban cantando mientras cortaban?"),
        (RB, "Ese. Es lo mejor que grabamos. El audio es directo, no le vamos a poner música encima, solo un poco al "
             "final."),
        (RL, "Me encanta. Que se escuche."),
        (EG, "¿Y cuánto duran los reels?"),
        (AG, "Entre cuarenta y cinco segundos y un minuto. Y de cada uno sale una versión corta, de quince segundos, "
             "para historias."),
        (EG, "Las historias son lo que más mira la gente que ya nos sigue. Bien."),
        (AG, "Los otros dos reels son de la bodega, y salen en la segunda mitad de marzo. Uno de la recepción de la uva "
             "y otro de la degustación. Esos los terminamos con el material de las jornadas, no hay que volver a "
             "grabar."),
        (RB, "Un tema que les quiero plantear: las botellas. Para los packshots de las tres líneas nos llevamos las que "
             "había en la bodega, pero tienen la etiqueta vieja, la de 2023. Las de etiqueta 2024 no llegaron a Perdriel "
             "a tiempo."),
        (RL, "Uf, es verdad. La imprenta de etiquetas se atrasó. Llegaron recién el lunes."),
        (RB, "Las fotos de producto con la etiqueta vieja no las podemos usar en las vinotecas ni en la landing. Lo que "
             "proponemos es hacerlas en estudio, acá en Buenos Aires, en Palermo. Es medio día de estudio. Si nos "
             "mandan dos botellas de cada vino con la etiqueta nueva, las hacemos la semana que viene."),
        (RL, "¿Eso tiene costo extra?"),
        (AG, "No estaba previsto, pero es medio día y lo absorbemos nosotros. Lo que sí necesitamos es que las botellas "
             "lleguen el lunes o el martes, porque las piezas para vinotecas salen el miércoles 12."),
        (RL, "Te las mando hoy mismo por el expreso. Dos del Reserva Malbec, dos del Altura Malbec, dos del Altura "
             "Cabernet Franc, dos de Chardonnay y dos del rosado. ¿Está bien?"),
        (RB, "Perfecto. Y si pueden, una caja de cartón de la bodega, para alguna foto de la caja abierta."),
        (RL, "Va con la caja."),
        (RB, "Y si hay alguna copa de las que usan en la degustación, mejor. Que se vea que es la de la bodega."),
        (RL, "Te mando dos copas con el logo. Cuidámelas, que son de las últimas que quedan de esa tanda."),
        (RB, "Vuelven envueltas en algodón, te lo prometo."),
        (AG, "Genial. Ahora la landing, que es lo urgente. Ignacio la tiene casi lista: la página de Vendimia con la "
             "agenda de turnos para las degustaciones y los almuerzos de cosecha. Lo que nos falta para publicarla son "
             "las tarifas."),
        (EG, "Las definimos hoy a la mañana con el directorio. Te las mando por mail después de la reunión, con los "
             "cupos por día. Los almuerzos son viernes, sábado y domingo, y la degustación de martes a domingo."),
        (AG, "Buenísimo. Con eso Ignacio la publica mañana. Y una cosa importante, Elena: las reservas que entren por la "
             "landing te llegan por mail, cada una, con nombre, teléfono, día y cantidad de personas. ¿Te sirve así o "
             "preferís otra cosa?"),
        (EG, "Por mail está perfecto. Hoy anoto todo en una planilla y se me pierden reservas de WhatsApp. Si la landing "
             "me ordena eso, ya es un golazo."),
        (AG, "La planilla la podemos conectar para que se carguen solas. Ignacio te lo muestra el viernes."),
        (EG, "Eso sería un sueño."),
        (RL, "¿Y los días de semana? Ese es el problema de marzo. Los sábados se llenan solos."),
        (AG, "La landing muestra primero los turnos de lunes a viernes, y en redes empujamos la semana: «subí a la "
             "cosecha un martes». Lucía arma historias con los cupos disponibles de la semana, todos los lunes."),
        (EG, "Me gusta. Y la experiencia de cosecha, la de cortar uva en el cuartel cuatro, es solo a la mañana. Eso que "
             "quede claro, porque la gente aparece a las tres de la tarde queriendo cortar."),
        (AG, "Anotado: la cosecha es solo a la mañana. Lo ponemos en la landing y en los copys."),
        (RL, "Una cosa que me va a preguntar el directorio el martes: ¿cómo vamos a saber si funcionó?"),
        (AG, "Con lo que pusimos en la propuesta. Primero, las reservas que entren por la landing, que las contamos "
             "todas. Segundo, las visitas de marzo contra marzo del año pasado: ustedes tuvieron mil cuatrocientas "
             "cincuenta. Y tercero, lo que más nos importa: la ocupación de lunes a viernes. Hoy está en cuarenta y ocho "
             "por ciento y la meta es llegar a ochenta."),
        (RL, "Ochenta es ambicioso."),
        (AG, "Es la meta que nos pusieron ustedes en el brief, Ramiro."),
        (RL, "Jaja, sí, es verdad. Fui yo."),
        (EG, "La ocupación la puedo sacar de mi planilla, día por día. Lo que no tengo es de dónde viene la gente."),
        (AG, "Para eso te queríamos pedir algo. En el brief decían que seis de cada diez visitantes vienen por "
             "recomendación. Si en la recepción preguntan «¿cómo nos conociste?» y lo anotan, en abril sabemos cuántos "
             "vinieron por la campaña."),
        (EG, "Lo puedo agregar en la planilla, una columna más. Les explico a las chicas de recepción."),
        (AG, "Genial. Y la landing ya trae eso: cada reserva dice de qué publicación o de qué anuncio vino."),
        (RL, "¿Y los seguidores? Estamos en nueve mil ochocientos."),
        (AG, "Los miramos, pero no son el objetivo. Si suben, mejor. El objetivo es que venga gente un martes."),
        (RL, "Un martes. Me lo voy a tatuar."),
        (EG, "¿Y hasta cuándo hay cosecha? Porque el malbec termina a principios de abril, más o menos."),
        (AG, "La campaña es hasta el 31 de marzo. Si la cosecha sigue en abril, lo vemos, pero el alcance de la "
             "propuesta termina el 31."),
        (RL, "Está bien. Sigo: material para la bodega."),
        (AG, "Sí. La cartelería de la galería, la carta de la degustación y la etiqueta collar para las botellas que "
             "se venden en la tienda en marzo. Están en diseño y los tienen el viernes. Lo imprimen ustedes en Mendoza, "
             "¿no?"),
        (RL, "Sí, con la imprenta de siempre, la de Godoy Cruz. Pasame las medidas finales y el PDF con sangrado."),
        (AG, "Hecho. Y las vinotecas: Javier nos pasó la lista, son dieciocho vinotecas de Mendoza. Las piezas son de "
             "mostrador y un cartel chico para la góndola. Salen el miércoles 12, con los packshots nuevos."),
        (RL, "Javier las reparte en mano la semana del 17. Le avisé que vienen."),
        (AG, "Y en redes, además de los reels, son ocho piezas hasta el 31. Lucía armó el calendario: dos por semana. "
             "Los reels de «Manos de cosecha» salen apenas los aprueben, y los dos de la bodega, después del 20."),
        (RL, "¿Las publicaciones las ve Elena antes?"),
        (AG, "Las ven los dos. El calendario está en la planilla compartida, con el copy y la imagen de cada una. Si no "
             "hay comentarios en cuarenta y ocho horas, sale."),
        (EG, "Cuarenta y ocho horas está bien. Si estoy con grupos no miro el mail hasta la noche."),
        (AG, "Por eso: si es algo urgente, mandame un WhatsApp y lo frenamos."),
        (AG, "Perfecto. Bueno, Ramiro, tu tema."),
        (RL, "Sí. Mirá, viendo todo esto pensé que para abril nos vendría bien sumar pauta en redes en Mendoza. Abril "
             "tiene Semana Santa y dos fines de semana largos, y es cuando la gente de Mendoza sale a recorrer bodegas. "
             "Si ponemos un poco de plata en anuncios de las visitas, creo que llenamos."),
        (AG, "Tiene mucho sentido. Te aclaro una cosa: la pauta no está en la propuesta de Vendimia, que termina el 31 "
             "de marzo. Se cotiza aparte."),
        (RL, "Sí, sí, lo imaginaba. ¿Cómo funciona?"),
        (AG, "La inversión en Meta y en Google la pagamos nosotros y se la refacturamos al costo al cierre del mes, más "
             "un fee por la gestión. Florencia, nuestra planner de medios, te arma una cotización con un monto "
             "sugerido y la segmentación. ¿Para cuándo la necesitás?"),
        (RL, "Para el lunes, si puede ser. El martes tengo reunión con el directorio y lo quiero llevar."),
        (AG, "Florencia te la manda el viernes. ¿Algún monto en mente?"),
        (RL, "No, la verdad que no. Algo razonable. Que no sea más que lo que gastamos en la campaña, obviamente."),
        (AG, "Jaja. No, ni cerca. Para Mendoza, con anuncios de las visitas y búsquedas en Google, es bastante menos. Te "
             "lo manda con dos o tres alternativas."),
        (EG, "Y que los anuncios lleven al WhatsApp de reservas o a la landing, no a la web general, que ahí la gente se "
             "pierde."),
        (AG, "A la landing, con el botón de WhatsApp. Lo sumo al pedido para Florencia."),
        (RL, "Perfecto. Y otra cosa, ya que estamos. Para abril, como te dije en el mail, queremos pasar a un abono de "
             "redes. Que no se corte todo esto el 31."),
        (AG, "Sí, Julieta lo está armando. Te manda la propuesta de abono y el contrato para que arranque el 1 de abril."),
        (RL, "Buenísimo. El directorio ya dijo que sí, así que es un trámite."),
        (AG, "Genial. Repaso lo que quedó. Ustedes: hoy las tarifas y los cupos de la landing, Elena, y hoy las "
             "botellas con etiqueta nueva y la caja, Ramiro, para el estudio. Nosotros: el viernes 7 los dos primeros "
             "reels, el material para la bodega y la cotización de pauta en Mendoza. La landing se publica cuando "
             "lleguen las tarifas. Las piezas de vinotecas, el miércoles 12."),
        (RB, "Y la segunda tanda de fotos editadas, el lunes."),
        (EG, "Perfecto. Les mando las tarifas en un rato."),
        (RL, "Gracias, chicos. Muy bien todo."),
        (AG, "Gracias a ustedes. Chau, buen día."),
        (RB, "Chau."),
    ]
    return _mk(
        "MEET-02", "Seguimiento Vendimia 2025 - Cuesta Alta x Brote Sur", at("2025-03-05", "10:00"),
        (AG, "agustina@brotesur.com.ar"), [AG, RB, RL, EG], turns,
        summary=("Agustina Paz, Rocío Benítez, Ramiro Lucero y Elena Godoy repasaron la campaña «Subí a la cosecha» "
                 "después de las jornadas en Perdriel: selección de fotos, reels «Manos de cosecha», landing de reservas, "
                 "material para la bodega y piezas para vinotecas. Los packshots se rehacen en estudio porque las "
                 "botellas con la etiqueta 2024 no llegaron a tiempo. Ramiro pidió sumar pauta en redes en Mendoza para "
                 "abril; no está en la propuesta y se cotiza aparte."),
        details=[
            ("Fotos y reels", "Más de 1.400 fotos en bruto; la meta es un banco de unas 200 editadas (40 ya en la "
             "carpeta). Dos cosechadores no firmaron la autorización y no aparecen de frente. Reels «Manos de cosecha» 1 "
             "(Don Ernesto) y 2 (cuartel 4) para aprobar el viernes 7/3.", "Sí. De las dos jornadas"),
            ("Packshots", "Las botellas de Perdriel tenían la etiqueta 2023. Se hacen en estudio en Palermo (medio día, "
             "sin costo para la bodega) con dos botellas de cada vino que Ramiro envía hoy.", "Un tema que les quiero"),
            ("Landing de reservas", "Falta la tarifa de los almuerzos de cosecha, que la bodega definió hoy. Las "
             "reservas llegan a Elena por mail. La experiencia de cosecha es solo a la mañana.", "Genial. Ahora la landing"),
            ("Bodega y vinotecas", "Cartelería, carta de degustación y etiqueta collar el viernes 7/3 (imprime la "
             "bodega en Godoy Cruz). Piezas para 18 vinotecas de Mendoza el miércoles 12/3.", "Sí. La cartelería"),
            ("Medición", "Reservas por la landing, visitas de marzo contra marzo 2024 (1.450) y ocupación de lunes a "
             "viernes (hoy 48%, meta 80%). Elena suma en su planilla una columna «¿cómo nos conociste?».",
             "Una cosa que me va a preguntar"),
            ("Pauta en Mendoza", "Ramiro pidió pauta en redes para abril (Semana Santa y fines de semana largos). No "
             "está en la propuesta: se cotiza aparte, inversión refacturada al costo más fee de gestión. Florencia "
             "Giménez envía la cotización el viernes 7/3.", "Sí. Mirá, viendo todo esto"),
        ],
        steps=[
            (EG, "Enviar las tarifas y los cupos de degustaciones y almuerzos de cosecha para la landing."),
            (RL, "Enviar dos botellas de cada vino con la etiqueta 2024 y una caja de la bodega para los packshots."),
            (AG, "Enviar el viernes 7/3 los reels 1 y 2 y el material para la bodega para aprobación."),
            (FG, "Enviar el viernes 7/3 la cotización de pauta en Mendoza para abril, con anuncios a la landing."),
            (RB, "Subir el lunes la segunda tanda de fotos editadas a la carpeta compartida."),
            (AG, "Pedir a Julieta Sosa la propuesta de abono de redes desde el 1/4."),
        ], client="R2")


def meet_03():
    """MEET-03 · Wednesday 11/6/2025 14:00 (11 am Denver) · Northfield Outdoor, Spring 2026 dealer catalog review in
    English (P-25-06, USD 18,000: 44-page catalog, 60 social assets). They approve the deliverables with small fixes."""
    turns = [
        (JS, "Hi Megan, hi Tyler. Can you hear us okay?"),
        (MH, "Hi Julieta! Yes, loud and clear. Tyler's joining from the warehouse, he might be a minute."),
        (RB, "Hi Megan. Good morning, or good afternoon for us."),
        (MH, "Hi Rocío. Good morning here. It's already hot in Denver, which is weird for June."),
        (JS, "Here it's the opposite, it's getting cold. We're starting winter."),
        (MH, "I always forget that. Upside-down seasons."),
        (TB, "Hey everyone, sorry. I was on the dock, we had a truck come in early."),
        (JS, "No worries, Tyler. So, the plan for today: we go through the catalog page by page, at least the spreads "
             "that changed since last week, then the social assets, and at the end we confirm the handoff for June 30. "
             "We have forty-five minutes, but I think we'll need less."),
        (MH, "Sounds good. We did our comments on the PDF, I think you got them on Monday."),
        (JS, "Yes, thank you. Rocío went through all of them. Most are already fixed. I'll share my screen."),
        (MH, "Okay, I see it."),
        (RB, "So, this is version three of the layout. Forty-four pages, like we agreed in the proposal. The main change "
             "from version two is the hydration section: we merged the two spreads into one, as you asked, and moved "
             "the reservoir comparison chart to the right page so it reads before the product cards."),
        (MH, "Oh, that's much better. The chart was getting lost before."),
        (TB, "The chart is the most important thing for the dealers, honestly. They use it on the floor when a "
             "customer asks which pack to buy."),
        (RB, "We made it bigger and we used the same icons as the product cards, so the capacity and the weight read "
             "the same way everywhere."),
        (TB, "Love that. One thing: the two liter reservoir says three hundred and ten grams. It's two hundred and ninety "
             "now. We changed the hose."),
        (RB, "Okay, two hundred and ninety. I'll fix it in the chart and in the product card."),
        (MH, "Can you double check all the weights against the spec sheet Tyler sent last week? I don't want a dealer "
             "calling us about ten grams."),
        (RB, "Yes. We'll check every weight and every price against the last spec sheet, the one from June fourth."),
        (TB, "That's the right one. Anything older, ignore it."),
        (MH, "While we're on that: the interactive PDF. Did you get the list of product URLs?"),
        (RB, "We got the first list, but some products link to pages that don't exist yet on the website. I guess they "
             "go live with the spring launch."),
        (TB, "Right, the spring pages aren't published. The web team is building them. Can you use the final URLs even "
             "if they're broken today?"),
        (RB, "Yes, if the web team confirms them. If a URL changes after the handoff it's a quick fix, but it's better "
             "to have them right from the start."),
        (MH, "I'll ask the web team for the final list this week. Tyler, remind me, please."),
        (TB, "Will do."),
        (JS, "In the interactive version the product names are clickable, and the dealer QR is also a link. The print "
             "PDF is the same layout without links, with crop marks and bleed."),
        (JS, "Speaking of prices: the MSRP table at the end. You asked to keep it as a separate insert, so you can update "
             "it without reprinting the catalog. We built it like that: four pages, same design, separate file."),
        (MH, "Perfect. Prices always change in January, so that saves us a reprint."),
        (TB, "When do the printed catalogs need to be at the dealers, Megan? I keep hearing different dates."),
        (MH, "The printer has the files in July, and the catalogs ship with the fall pre-order kits. The spring "
             "pre-order window opens in the fall, that's why we're doing this now."),
        (JS, "That's why June 30 is a hard date for us. We have it in red in our calendar."),
        (MH, "Good. Our printer is very strict with the slot. If we miss it, we go to the back of the line."),
        (RB, "Next, the cover. You had two options and you picked the one with the ridge and the two hikers. We did "
             "the color correction on the sky, it was too cyan, and we cleaned the logo on the backpack strap, which "
             "was the old one."),
        (MH, "Good catch on the logo. I didn't see that."),
        (TB, "Neither did I, and that's my job. Thanks."),
        (RB, "Then the apparel spreads. The jacket on page twenty-two looked more orange than the real color, which you "
             "call rust. We matched it to the swatch you mailed us. It arrived on Friday, by the way, thank you."),
        (MH, "Oh good, I was worried it would get stuck in customs."),
        (JS, "It took nine days, but it arrived."),
        (MH, "Can you zoom in on the jacket? Yes. That's the color. That's exactly rust."),
        (RB, "Good. We also checked it in print. We did a proof here with the printer we use, on coated paper, and it "
             "holds. But the final print is on your side, with your printer in Colorado, so I recommend they do a "
             "press proof before the full run."),
        (MH, "Yes, we always do. I'll tell them to check that page in particular."),
        (TB, "Question on the camp kitchen pages. The stove photo is the old model. Do we have the new one?"),
        (RB, "The new one wasn't in the photo folder. We only have the product shot on white you sent, not the "
             "lifestyle one. So we used the white one in the card and kept the old lifestyle photo as background."),
        (TB, "Hmm. The old one has the red valve, the new one is black. Dealers will notice."),
        (MH, "Tyler, did the photographer deliver the new stove pictures?"),
        (TB, "I think they're on the shared drive since yesterday. Let me check. Yes, here. Stove underscore lifestyle, "
             "three photos."),
        (RB, "Perfect, I'll swap it today. If it needs retouching, it's inside the retouching hours, no problem."),
        (JS, "We have retouching hours left, yes. We've used about half."),
        (MH, "What did the retouching go to, mostly?"),
        (RB, "Mostly the product shots on white: consistent shadows, dust on the black fabrics, and the color of the "
             "bottles, which changed between the two photo sessions. And a bit on the cover."),
        (MH, "The bottles were a nightmare in the last catalog. They looked like three different greens."),
        (RB, "Now they're all the same green as the swatch. We checked them side by side."),
        (MH, "And the fonts in the package: you used our licensed ones?"),
        (RB, "Yes, the two brand families you sent us at the kickoff. The package includes them so your printer can "
             "open the files, under your license."),
        (MH, "Great. What else is in the catalog?"),
        (RB, "The last change is the dealer pages at the back: the order form, the warranty and the contact page. You "
             "asked to add the QR to the dealer portal. It's there now, and we tested it, it goes to the login page."),
        (TB, "It should go to the spring order page, not the login. I'll send you the right link."),
        (RB, "Okay, send me the link and I'll update the QR."),
        (MH, "So, overall, I'm very happy with the catalog. With these changes, the weights, the stove photo and the "
             "QR, I think we can approve it. Tyler?"),
        (TB, "Yes, approved on my side with those fixes."),
        (JS, "Great. We'll send you the final PDF on Monday with those three changes, just for a last look, not a full "
             "round."),
        (MH, "Perfect. Now the social assets."),
        (RB, "Sixty assets, as in version two of the proposal. Twenty for the launch, twenty for the product lines and "
             "twenty for the dealers to use on their own accounts. All in three formats: square, four by five and "
             "vertical for stories."),
        (MH, "The dealer ones are the ones I care about most. Most of our dealers are small stores, they don't have a "
             "designer."),
        (RB, "That's why they have an empty space at the bottom for the dealer's logo, and we're delivering them as "
             "Canva templates too, so they can add the logo without Photoshop."),
        (TB, "That's huge. Half of them will never open Photoshop."),
        (JS, "We'll share the templates with your team's Canva account, so you control who gets access. Do you have "
             "a team account?"),
        (TB, "We do. I'll send you the email of the admin."),
        (MH, "And we send the dealers a link to the templates, not the files. That way, if we fix something, everybody "
             "has the new version."),
        (RB, "Exactly. That's how we set them up."),
        (MH, "Can I see the launch ones?"),
        (RB, "Sure. Here. The concept is the same as the catalog cover: the ridge, the light, very little text. The "
             "headline is «Built for the first warm weekend», like you approved in the copy deck."),
        (MH, "I love these. The vertical ones look great."),
        (TB, "One question. Some of them say «available in stores March 2026». Is that still true, Megan? I heard the "
             "hydration line could ship in February."),
        (MH, "Let's not put a month. Just «Spring 2026». If it ships early, nobody complains."),
        (RB, "Okay, «Spring 2026» everywhere, no month. I'll change the ones that have March."),
        (JS, "How many are they?"),
        (RB, "Eight, I think. Quick fix."),
        (MH, "Good. Then I'm approving the social assets too, with that change."),
        (MH, "Wait, one more thing on social. The captions. Are they in the delivery?"),
        (JS, "Yes. They're in the copy deck, as a spreadsheet: one row per asset, with the file name, the caption, the "
             "hashtags and the alt text. The dealer captions have a placeholder for the store name."),
        (MH, "Alt text, great. We got complaints last year that our posts weren't accessible."),
        (RB, "And the alt text describes the product and the scene, not just «backpack»."),
        (TB, "Can the dealer captions be shorter? A lot of our dealers only post on Facebook, and nobody there reads "
             "long text."),
        (JS, "We can add a short version of each dealer caption, two lines. It's a new column in the same spreadsheet."),
        (TB, "Perfect. That's exactly what they need."),
        (JS, "Great. So, to confirm the handoff. On June thirtieth we deliver everything: the packaged InDesign files "
             "with fonts and links, the print PDF, the interactive PDF for the website, the price insert as a separate "
             "file, the sixty social assets in the three formats and the Canva templates, and the retouched images "
             "in a separate folder."),
        (MH, "Can you send it by a shared drive and not by email? Our email blocks big files."),
        (JS, "Yes, a shared drive folder, with a short read-me that explains each folder."),
        (TB, "The read-me is a great idea. Our printer always asks which file is which."),
        (JS, "And on the same day we send the invoice, one hundred percent on delivery, as in the SOW, to the accounts "
             "payable email."),
        (MH, "Yes, ap at northfield. Payment terms are net forty-five, so it would be mid-August. By wire."),
        (JS, "Perfect. Carolina, from our admin team, sends it. It's an export invoice, in dollars."),
        (MH, "Oh, and our AP team asked me: you're already set up as a vendor, right? They had your bank details from "
             "the MSA."),
        (JS, "Yes, Carolina sent the bank details and the W-8BEN-E form after we signed the MSA in May. If they need "
             "anything else, they can write to her directly."),
        (MH, "Perfect, I'll tell them."),
        (MH, "Great. Honestly, this has been one of the easiest projects we've had with an agency. The time zone helps, "
             "we're only three hours apart."),
        (JS, "Thank you, Megan. It's been great for us too."),
        (MH, "And we're already thinking about holiday. We'll need content for the holiday campaign, social mostly. "
             "Can we talk about it in July? I'll send a brief."),
        (JS, "Of course. Send the brief whenever it's ready and we'll set up a call."),
        (TB, "I'll send the stove photos and the QR link right after this."),
        (RB, "Thank you, Tyler."),
        (MH, "Thanks, everyone. Have a good afternoon."),
        (JS, "Thank you. Bye!"),
    ]
    return _mk(
        "MEET-03", "Northfield x Brote Sur - Spring 2026 catalog review", at("2025-06-11", "14:00"),
        (JS, "julieta@brotesur.com.ar"), [JS, RB, MH, TB], turns,
        summary=("Julieta Sosa and Rocío Benítez reviewed with Megan Holloway and Tyler Brandt version 3 of the Spring "
                 "2026 dealer catalog (44 pages) and the 60 social assets. Northfield approved both with small fixes: "
                 "the weight of the 2-liter reservoir, the new stove lifestyle photo, the QR to the spring order page "
                 "and «Spring 2026» instead of a month in the social assets. Handoff and invoice (100% on delivery, "
                 "net 45) on June 30."),
        details=[
            ("Catalog, version 3", "Hydration spreads merged into one, with the reservoir comparison chart before the "
             "product cards. Cover sky color-corrected and old strap logo cleaned. Jacket on page 22 matched to the "
             "rust swatch. MSRP table kept as a separate four-page insert.", "So, this is version three"),
            ("Fixes before approval", "2-liter reservoir weight is 290 g (all weights and prices to be checked against "
             "the June 4 spec sheet); stove lifestyle photo replaced with the new model; dealer QR to point to the "
             "spring order page.", "Love that. One thing"),
            ("Social assets", "60 assets (20 launch, 20 product lines, 20 for dealers) in square, 4:5 and vertical; "
             "dealer assets also as Canva templates. «Spring 2026» instead of «March 2026».", "Sixty assets"),
            ("Captions and links", "Captions, hashtags and alt text in the copy deck, one row per asset; a short "
             "two-line version of each dealer caption will be added. The interactive PDF links product names to the "
             "spring product pages; Northfield's web team confirms the final URLs.", "Wait, one more thing on social"),
            ("Handoff", "June 30 through a shared drive: packaged InDesign files, print and interactive PDFs, price "
             "insert, social assets, Canva templates and retouched images, with a read-me. Invoice the same day, "
             "100% on delivery, net 45, by wire.", "Great. So, to confirm the handoff"),
        ],
        steps=[
            (RB, "Fix the reservoir weight and check all weights and prices against the June 4 spec sheet."),
            (TB, "Send the new stove lifestyle photos and the spring order page link."),
            (RB, "Swap the stove photo, update the QR and change «March 2026» to «Spring 2026»."),
            (JS, "Send the final catalog PDF on Monday for a last look."),
            (JS, "Deliver all files on June 30 by shared drive, with a read-me, and send the invoice."),
            (MH, "Send the brief for the holiday campaign."),
        ], client="X1")


def meet_04():
    """MEET-04 · Wednesday 10/9/2025 15:30 · Tienda Maleva, overdue retainer invoices (August FA 1344, due 14/8;
    September FA 1353, due 12/9). Martina proposes paying in two parts and will send the dates by mail (she does not:
    Carolina follows up on 18/9, CORREO-H05)."""
    turns = [
        (FR, "Hola, Martina. ¿Me escuchás?"),
        (MQ, "Hola, Facu. Sí, te escucho. Estoy en el depósito, si se escucha un ruido es la cinta de embalar."),
        (FR, "Jaja, no pasa nada. Está Caro también."),
        (CM, "Hola, Martina, ¿cómo estás?"),
        (MQ, "Hola, Caro. Bien, a full. Estamos preparando los envíos de hoy, que el correo pasa a las cinco."),
        (FR, "Te robamos poquito. Ayer en el status quedó todo bien con lo de Día de la Madre, ¿no? ¿Te llegó la "
             "grilla corregida?"),
        (MQ, "Sí, me llegó. La miro hoy a la noche, cuando cierro, te prometo."),
        (FR, "Dale. Bueno, hoy te pedí este rato por otro tema, por eso está Caro. Es por las facturas."),
        (MQ, "Sí, ya me imaginaba. Perdón, ya sé que estoy atrasada."),
        (CM, "Te cuento cómo estamos, así lo vemos juntas. La factura del abono de agosto, la 1344, por cuatro millones "
             "doscientos ochenta y nueve mil cuatrocientos cincuenta, venció el 14 de agosto. Ya van casi cuatro "
             "semanas. Y la de septiembre, la 1353, por el mismo monto, salió el 2 y vence este viernes, el 12."),
        (MQ, "Sí, sí. La de agosto la tengo anotada, no es que me olvidé."),
        (CM, "No, ya sé. Y te lo digo sin drama: junio y julio también se pagaron unos diez días después del "
             "vencimiento. Entonces cuando miro la cuenta, venimos corriendo atrás desde hace unos meses, y ahora con "
             "dos facturas juntas se nos hace pesado a nosotros también."),
        (MQ, "Te entiendo perfecto. Te soy sincera: agosto fue malísimo. El peor mes del año. Liquidamos invierno con "
             "márgenes muy bajos, porque nos había quedado mucho stock, y en julio le pagamos al taller por adelantado "
             "toda la primera entrega de primavera. Así que la plata está toda en mercadería y la cuenta de la empresa "
             "está muy justa."),
        (FR, "¿Y septiembre cómo viene?"),
        (MQ, "Mejor. La primavera arrancó bien, la primera semana vendimos más que en las dos últimas de agosto. Pero lo "
             "fuerte es octubre, con Día de la Madre. Ahí se acomoda todo. Y encima en agosto los bancos cortaron las "
             "cuotas sin interés en un montón de tarjetas, y la gente sin cuotas no compra ropa online. Compra, pero "
             "piensa mucho más."),
        (CM, "Sí, lo escuchamos de varios clientes. Lo de las cuotas pegó en todos lados."),
        (MQ, "Es que nuestro ticket promedio sin cuotas no se sostiene. Un vestido de los nuestros en una sola cuota "
             "es mucha plata para la mayoría."),
        (CM, "Bien. Entonces, ¿qué te parece que podemos hacer? Yo lo que necesito es saber cuándo, para poder "
             "planificar. Nosotros pagamos sueldos la primera semana del mes, y si no sé cuándo entra, se me complica "
             "todo lo demás."),
        (MQ, "Lo que te propongo es pagar en dos partes. Una factura ahora, en estos días, y la otra en unas semanas, "
             "cuando entre la plata de primavera. Las dos juntas ahora no puedo, te mentiría si te digo que sí."),
        (MQ, "¿Y si te pago una parte de cada una? Como la mitad de agosto ahora y..."),
        (CM, "Prefiero facturas enteras, Martina. Una factura completa por vez. Si pagás pedazos de cada una me quedan "
             "saldos colgados en las dos, y después es un lío conciliar, para vos y para mí."),
        (MQ, "No, tenés razón. Mejor enteras."),
        (CM, "Dos partes me sirve. La primera sería la de agosto, que es la más vieja, ¿no?"),
        (MQ, "Sí, agosto primero."),
        (CM, "¿Y fechas? Aunque sea aproximadas."),
        (MQ, "Dejame hablar con la contadora, que ella tiene los números de la semana. Te mando las fechas por mail. "
             "Prefiero no decirte un día ahora y después fallarte."),
        (CM, "Está bien. Pero mandámelas, Martina, porque si no esto se va estirando y es peor para las dos."),
        (MQ, "Te las mando. En serio."),
        (CM, "Y te digo por qué me importa el cuándo, además de los sueldos. Con la inflación, cada mes que una factura "
             "queda sin pagar, para nosotros vale menos. No te cobramos intereses, pero lo perdemos igual."),
        (MQ, "Sí, ya sé. Por eso tampoco lo quiero estirar. No es que me convenga a mí, eh. Es que no llego."),
        (MQ, "¿A todos los clientes les pasa? Digo, ¿estoy muy sola en esto?"),
        (CM, "De otros clientes no te puedo hablar, pero no sos la única, te lo aseguro. Este año está difícil para "
             "todos."),
        (CM, "Lo sé. ¿Y seguís pagando por transferencia desde la cuenta de la empresa, como siempre?"),
        (MQ, "Sí, por ahora sí. Desde la cuenta de la SRL."),
        (CM, "Perfecto. Cuando transfieras, avisame por mail o por WhatsApp así lo imputo enseguida."),
        (FR, "Martina, te quiero decir algo yo, porque es importante. Nosotros con ustedes estamos muy contentos. "
             "Llevamos más de dos años y medio juntos y la cuenta funciona muy bien. Esto no cambia nada del trabajo: "
             "octubre sigue como lo armamos, con todo lo de Día de la Madre."),
        (MQ, "Gracias, Facu. De verdad. Me daba un poco de vergüenza esta llamada, la estuve pateando."),
        (FR, "No, por favor. Para eso hablamos. Es mucho peor no hablar."),
        (CM, "Lo que sí te pido, y te lo digo para que no haya sorpresas más adelante: si se llegan a juntar tres "
             "facturas sin pagar, ahí lo tenemos que hablar de otra manera. No es una amenaza, es que no lo podemos "
             "sostener. Somos una agencia chica."),
        (MQ, "Entiendo. No va a pasar."),
        (MQ, "Y les pregunto otra cosa, ya que estamos. ¿Se podría bajar el abono un tiempo? Menos piezas, digo. Hasta "
             "que pase el verano."),
        (FR, "Se puede ver, pero te diría que ahora no. Octubre es tu mes más fuerte. Bajar piezas justo antes del Día "
             "de la Madre es lo peor que podemos hacer. Si querés, lo hablamos en diciembre, viendo cómo cerró la "
             "temporada."),
        (MQ, "Tenés razón. Octubre no lo toco."),
        (FR, "En octubre vamos con las dieciséis piezas y los cuatro reels, como siempre, y además empujamos más las "
             "historias con link a la tienda en los lanzamientos, que es lo que más te vende."),
        (MQ, "Las historias con link funcionan muchísimo. Lo veo en la tienda: el día que suben una historia de un "
             "producto, ese producto se vende."),
        (FR, "Por eso. Para Día de la Madre te vamos a proponer una historia por día la última semana, con los regalos "
             "por rango de precio. Lo vemos el martes en el status."),
        (MQ, "Me encanta lo del rango de precio. La gente busca eso: «algo para mi vieja hasta tanta plata»."),
        (FR, "Y otra cosa que te quería proponer, que tiene que ver con todo esto. Si tenés productos con mucho stock, "
             "pasame la lista y los ponemos adelante en las piezas de octubre. Que lo que empujamos en redes sea lo que "
             "más necesitás vender."),
        (MQ, "Eso me sirve muchísimo. Tengo camperas de entretiempo que me sobraron y que con el regalo de Día de la "
             "Madre salen bárbaro. Y una línea de pañuelos que trajimos en agosto y no movió."),
        (FR, "Perfecto. Mandame la lista con lo que tengas, aunque sea una foto del Excel, y lo metemos en la grilla."),
        (MQ, "Te la mando mañana. Y otra cosa: el último día para comprar con envío antes del domingo. El año pasado "
             "nos pasó que la gente compraba el jueves y no le llegaba."),
        (FR, "El Día de la Madre es el domingo 19. ¿Cuál es tu último día con el correo?"),
        (MQ, "Para CABA y GBA, el miércoles 15. Para el interior, el lunes 13, y aun así no te garantizo nada."),
        (FR, "Entonces hacemos una pieza de «último día para recibirlo a tiempo» para cada fecha, y el jueves y el "
             "viernes empujamos el retiro en el depósito, si lo hacés."),
        (MQ, "Sí, se puede retirar acá, con turno. Buenísimo, no lo había pensado."),
        (CM, "Otra cosa, Martina, para que la tengas en cuenta: en octubre viene el ajuste trimestral del abono por "
             "IPC, como dice el contrato. La factura de octubre sale con el monto nuevo. Te lo aviso ahora para que no "
             "te sorprenda."),
        (MQ, "Uf. ¿Cuánto es, más o menos?"),
        (CM, "Depende del IPC del trimestre. Te paso el número exacto antes de facturar. En julio fue un poco más de "
             "ocho por ciento, y esta vez debería ser menos, porque la inflación vino bajando."),
        (MQ, "Bueno. Lo tengo en cuenta. ¿Me lo mandás por mail cuando lo tengas, así se lo paso a la contadora?"),
        (CM, "Sí, te lo mando con el detalle del cálculo."),
        (FR, "Y Martina, una cosa práctica: la factura de agosto ya tiene más de un mes. ¿La tenés a mano o te la "
             "reenviamos, por si se perdió en algún mail?"),
        (MQ, "Creo que la tiene la contadora, pero si me las mandás de nuevo, mejor. Las dos juntas, en un mismo mail."),
        (CM, "Si la semana que viene no tengo tus fechas, te escribo yo y te reenvío las dos facturas en un solo mail."),
        (MQ, "Dale. Y perdón de nuevo, chicos."),
        (FR, "Nada de perdón. Repaso lo que quedó: pagás en dos partes, primero agosto y después septiembre; nos mandás "
             "las fechas por mail después de hablar con la contadora; octubre sigue igual, con Día de la Madre; Caro te "
             "avisa el ajuste antes de facturar octubre; y en diciembre, si querés, vemos lo del abono para el verano."),
        (MQ, "Perfecto. Gracias, de verdad."),
        (CM, "Gracias a vos, Martina. Suerte con los envíos."),
        (FR, "Chau, Martina. Nos vemos el martes."),
        (MQ, "Chau, chicos."),
    ]
    return _mk(
        "MEET-04", "Maleva - facturas pendientes", at("2025-09-10", "15:30"),
        (FR, "facundo@brotesur.com.ar"), [FR, CM, MQ], turns,
        summary=("Facundo Romero y Carolina Méndez hablaron con Martina Quiroga por las facturas del abono: la de agosto "
                 "(1344) está vencida desde el 14/8 y la de septiembre (1353) vence el viernes 12/9. Martina explicó que "
                 "agosto fue un mes muy malo y propuso pagar en dos partes, primero agosto y después septiembre; va a "
                 "mandar las fechas por mail. El trabajo de octubre sigue sin cambios y el pedido de bajar el abono se "
                 "deja para diciembre."),
        details=[
            ("Facturas pendientes", "Agosto: factura 1344 por $ 4.289.450, vencida el 14/8. Septiembre: factura 1353 "
             "por el mismo monto, emitida el 2/9, vence el 12/9. Junio y julio se pagaron unos diez días después del "
             "vencimiento.", "Te cuento cómo estamos"),
            ("Pago en dos partes", "Martina propuso pagar una factura ahora y la otra en unas semanas, empezando por "
             "agosto. Confirma las fechas por mail después de hablar con la contadora. Paga por transferencia desde la "
             "cuenta de Tienda Maleva S.R.L.", "Lo que te propongo es pagar"),
            ("Continuidad del servicio", "Octubre sigue con 16 piezas y 4 reels y la campaña de Día de la Madre. Si se "
             "juntan tres facturas sin pagar hay que replantear el servicio. La propuesta de bajar el abono se revisa "
             "en diciembre.", "Martina, te quiero decir algo yo"),
            ("Ajuste por IPC", "En octubre corresponde el ajuste trimestral del abono por IPC. Carolina envía el monto "
             "y el cálculo antes de facturar.", "Otra cosa, Martina, para que"),
        ],
        steps=[
            (MQ, "Confirmar por mail las fechas de pago de las facturas de agosto y septiembre."),
            (CM, "Si no llegan las fechas la semana próxima, reenviar las dos facturas en un mismo mail."),
            (CM, "Enviar a Martina el ajuste trimestral por IPC antes de facturar octubre."),
            (FR, "Llevar al status del martes las historias de Día de la Madre por rango de precio."),
            (FR, "Agendar en diciembre la revisión del abono para el verano."),
        ], client="R5")


def meet_05():
    """MEET-05 · Thursday 13/11/2025 11:00 · Distribuidora Norte Grande, complaint about the late POP material
    (P-25-11: promised 15/10, delivered 5/11). Valeria offers a bonification on the balance invoice (A-1377), amount
    to be defined; it ends up as 30% (NC 42, 9/12, CORREO-H07)."""
    turns = [
        (JS, "Hola, Sergio, buen día. ¿Me escuchás?"),
        (SA, "Buen día, Julieta. Sí, te escucho."),
        (VP, "Hola, Sergio. Soy Valeria Ponce. Gracias por hacerte el tiempo hoy."),
        (SA, "Hola, Valeria. Buen día."),
        (JS, "¿Cómo está el calor por allá?"),
        (SA, "Ya empezó. Ayer hizo treinta y cinco. Y terminó la zafra, así que la ciudad está más tranquila."),
        (VP, "Acá todavía está fresco a la mañana. Bueno, Sergio."),
        (VP, "Antes que nada te quiero decir algo: leí tu mail y tenés razón. El material tenía que estar en el "
             "depósito el 15 de octubre y llegó el 5 de noviembre. Eso no se discute. Por eso quise estar yo en la "
             "llamada."),
        (SA, "Te lo agradezco. Igual te quiero contar lo que pasó de nuestro lado, porque desde Buenos Aires capaz no "
             "se dimensiona."),
        (VP, "Por favor."),
        (SA, "Nosotros en octubre hacemos la carga de la canasta navideña. Es el momento del año en que los almacenes y "
             "los autoservicios arman el pedido grande. Los vendedores salen con la lista y con el material, y el "
             "exhibidor de la canasta es lo que hace que el cliente te dé el lugar en el salón. Si llegás sin "
             "exhibidor, el lugar se lo da a otro."),
        (VP, "Claro."),
        (SA, "Perdimos tres semanas de exhibición. Tres semanas. Tuve cuarenta clientes a los que les habíamos "
             "prometido el exhibidor y la cartelería, y les tuvimos que explicar por qué no estaba. Y algunos ya habían "
             "puesto el material de la competencia, que llegó en tiempo."),
        (JS, "Lo sé, Sergio. Lo hablamos por teléfono."),
        (SA, "Sí, lo hablamos. Y a mí me tocó explicárselo a mi gerente sin un papel. La fecha nueva me la diste por "
             "teléfono, Julieta, y yo no tenía nada por escrito para mostrar."),
        (JS, "Es verdad. Te la tendría que haber mandado por mail ese mismo día. Fue un error mío."),
        (VP, "Julieta, ¿contás cómo fue la secuencia? Así estamos todos con la misma información."),
        (JS, "Sí. En la propuesta los artes finales estaban para el 26 de septiembre. Los mandamos el 7 de octubre, "
             "once días tarde. Ahí empezó el atraso, y fue de nuestro lado: el exhibidor nos llevó más vueltas de las "
             "que pensábamos para que entrara en las medidas que nos pasó el depósito."),
        (SA, "En tu mail decías que parte del atraso fue por los tiempos de aprobación. Eso no lo comparto. Los artes "
             "los aprobé al día siguiente: por WhatsApp el 8 y por mail el 9."),
        (JS, "Tenés razón, los aprobaste en un día. Lo dije por las medidas del exhibidor, que nos llegaron cuando ya "
             "estábamos diseñando."),
        (VP, "Sergio, no vamos a discutir de quién fue cada día. El compromiso de la fecha era nuestro, y no lo "
             "cumplimos. Seguí, Julieta."),
        (JS, "Después vino la imprenta: cuarenta kits, con el exhibidor, los afiches, los stoppers de Cosecha del "
             "Norte, los carteles de heladera y las tarjetas de precio. La impresión y el armado de los kits llevaron "
             "más de lo previsto, y después el envío por expreso. Llegaron el 5 al depósito, diez bultos, y Walter "
             "firmó el remito."),
        (SA, "Llegaron bien, eso sí. El equipo de trade revisó los kits al otro día y estaban completos. El material "
             "está muy bien, Valeria. Eso no está en discusión. El problema es cuándo llegó."),
        (VP, "Te agradezco que lo digas. ¿Y ya lo están colocando?"),
        (SA, "Desde el lunes. Los vendedores salieron con los kits esta semana. Pero la mitad de los pedidos de canasta "
             "ya estaba cerrada, y en esos clientes el exhibidor llega para la reposición, no para la carga."),
        (VP, "¿Y en los que llegó, cómo anda?"),
        (SA, "Anda bien. El exhibidor llama la atención, y los vendedores me dicen que los almaceneros lo piden. El "
             "cartel de heladera también. Lo que más se perdió fue el arranque, que es cuando el almacén decide cuántas "
             "canastas arma."),
        (VP, "Entiendo. Te pido disculpas en nombre de la agencia. Ahora, vamos a lo concreto."),
        (SA, "Sí. Lo que les pedí en el mail: antes de pagar el saldo quiero un descuento por la demora. Nos llegó la "
             "factura del cincuenta por ciento, la de siete millones setecientos mil más IVA, y no la vamos a pagar "
             "hasta que esto esté resuelto."),
        (VP, "Me parece justo. Te confirmo desde ya que vamos a hacer una bonificación sobre el saldo."),
        (SA, "¿De cuánto?"),
        (VP, "Eso es lo que no te quiero contestar hoy, Sergio, y te explico por qué. Me quiero sentar con mi socio y "
             "con administración, ver bien los números del proyecto y darte una cifra en serio, que sea razonable para "
             "los dos. No te quiero tirar un número al aire en una llamada."),
        (SA, "Mirá, yo le tengo que llevar algo a mi gerente. ¿Estamos hablando de un diez, de un veinte?"),
        (VP, "Te entiendo. Lo que te puedo decir es que no va a ser un gesto simbólico. Va a ser un número que refleje "
             "las tres semanas que perdieron."),
        (SA, "¿Y sobre qué? ¿Sobre el saldo o sobre el total de la campaña?"),
        (VP, "Sobre el saldo. El anticipo pagó el concepto, los artes y una parte de la producción, que se hicieron. "
             "La demora pegó en la entrega, que es lo que factura el saldo."),
        (SA, "Mi gerente va a decir que la campaña entera llegó tarde, no la mitad."),
        (VP, "Y yo lo entiendo. Por eso te digo que el número va a ser serio. Pero la base es el saldo."),
        (SA, "Bueno. Se lo planteo así."),
        (SA, "Está bien. Pero que no se estire. Administración ya me preguntó por la factura y les tengo que dar una "
             "respuesta."),
        (VP, "Te contesto yo directamente. Y la forma va a ser una nota de crédito sobre la factura del saldo: ustedes "
             "pagan la factura neta de la nota, así administración no tiene que rehacer nada."),
        (SA, "Eso me sirve. Que sea con nota de crédito, porque administración no acepta descuentos de palabra."),
        (VP, "Por supuesto. Todo por escrito."),
        (SA, "Todo por escrito. Esa es la otra cosa que les quería decir."),
        (SA, "Para el primer trimestre nosotros pensábamos hacer una campaña de verano, con bebidas y con la vuelta a "
             "clases. Te soy sincero, Valeria: después de esto, mi gerente no está muy convencido de seguir con "
             "ustedes."),
        (VP, "Lo entiendo, y tiene sus razones. Lo que te propongo es esto: si hacemos la del primer trimestre, "
             "armamos el calendario de aprobaciones con fechas fijas, por escrito, desde el primer día. Cada etapa con "
             "su fecha: concepto, artes, aprobación, imprenta y entrega. Y con un margen de dos semanas antes de la "
             "fecha de entrega, para que si algo se atrasa no les llegue tarde a ustedes."),
        (SA, "Dos semanas de margen."),
        (VP, "Dos semanas. Y si en alguna etapa nos atrasamos nosotros, te avisamos por mail ese mismo día, con la "
             "fecha nueva. No más fechas por teléfono."),
        (JS, "Y te mando un estado cada viernes por mail, con lo que está hecho y lo que falta."),
        (SA, "Eso es lo que necesito. Si lo tengo así, lo puedo defender adentro."),
        (VP, "Y otra cosa que vamos a cambiar: esta vez reservamos la imprenta cuando ya teníamos los artes aprobados. "
             "La próxima, el turno de imprenta lo reservamos al principio, con la fecha de la propuesta. Si los artes "
             "se mueven, se mueve el turno, pero no arrancamos de cero."),
        (JS, "Y algo más de nuestro lado: las medidas, las cantidades y las direcciones de entrega las pedimos todas "
             "en el brief, antes de arrancar. Esta vez las medidas del exhibidor llegaron con el diseño empezado, y eso "
             "nos costó vueltas."),
        (SA, "Eso lo puedo resolver. Le pido a Walter que mande las medidas de todos los exhibidores que usamos, y "
             "quedan para cualquier campaña."),
        (JS, "Eso nos ahorraría una semana, mínimo."),
        (SA, "Tiene sentido. La imprenta es la misma, ¿no? Gráfica Belgrano."),
        (JS, "Sí, la misma. El material salió bien, el problema fue el tiempo."),
        (SA, "Bien. Lo hablo con mi gerente. No te prometo nada, pero lo hablo."),
        (VP, "Es todo lo que te pido. Y te digo una cosa más: con o sin campaña del primer trimestre, lo de la "
             "bonificación lo resolvemos igual."),
        (SA, "Te lo agradezco."),
        (SA, "Ah, y los videos. Los tres videos para los salones los estamos pasando en las pantallas de los "
             "autoservicios que tienen. Esos sí llegaron a tiempo, porque los mandaron por mail."),
        (JS, "Sí, los videos salieron por la carpeta compartida apenas los aprobaste. ¿Funcionan bien en las "
             "pantallas?"),
        (SA, "En algunas se ven cortados arriba y abajo. Son pantallas viejas, más cuadradas. No es culpa de ustedes."),
        (JS, "Si me pasás el modelo o una foto de cómo se ve, te los exporto en ese formato. Es un rato."),
        (SA, "Te mando una foto. Gracias."),
        (VP, "Bueno, Sergio. Repaso: te confirmo yo el monto de la bonificación sobre el saldo, que va como nota de "
             "crédito sobre la factura; ustedes retienen el pago hasta tenerla; si hacemos la campaña del primer "
             "trimestre, el calendario va con fechas fijas, por escrito y con dos semanas de margen; y Julieta te "
             "adapta los videos para las pantallas viejas."),
        (SA, "Perfecto. Quedo a la espera."),
        (JS, "Gracias, Sergio. Y perdón de nuevo."),
        (VP, "Gracias, Sergio. Hablamos pronto."),
        (SA, "Gracias. Hasta luego."),
    ]
    return _mk(
        "MEET-05", "Norte Grande - material POP Q4", at("2025-11-13", "11:00"),
        (JS, "julieta@brotesur.com.ar"), [JS, VP, SA], turns,
        summary=("Valeria Ponce y Julieta Sosa hablaron con Sergio Albarracín por la demora del material POP del cuarto "
                 "trimestre: estaba prometido para el 15/10 y llegó al depósito de Tucumán el 5/11. Norte Grande perdió "
                 "tres semanas de exhibición durante la carga de la canasta navideña. Valeria ofreció una bonificación "
                 "sobre el saldo, con monto a definir, como nota de crédito sobre la factura; Norte Grande retiene el "
                 "pago hasta tenerla. Para una eventual campaña del primer trimestre se propone un calendario de "
                 "aprobaciones con fechas fijas y dos semanas de margen."),
        details=[
            ("Reclamo", "Tres semanas de exhibición perdidas en plena carga de la canasta navideña; 40 clientes sin el "
             "material prometido. La nueva fecha se había dado por teléfono, sin nada por escrito.",
             "Perdimos tres semanas de exhibición"),
            ("Secuencia del atraso", "Artes previstos para el 26/9 y enviados el 7/10; aprobados por WhatsApp el 8/10 "
             "y por mail el 9/10. Impresión y armado de 40 kits más envío por expreso; llegada el 5/11 (10 bultos, "
             "remito firmado). Los kits llegaron completos.", "Sí. En la propuesta los artes"),
            ("Bonificación", "Se hará una bonificación sobre el saldo (factura de $ 7.700.000 + IVA), con monto a "
             "definir por Valeria, emitida como nota de crédito. Norte Grande no paga el saldo hasta recibirla.",
             "Me parece justo. Te confirmo"),
            ("Campaña del primer trimestre", "Si se hace: calendario de aprobaciones por etapa con fechas fijas por "
             "escrito, dos semanas de margen antes de la entrega, aviso por mail de cualquier cambio el mismo día, "
             "estado semanal los viernes y turno de imprenta reservado desde el inicio.", "Lo entiendo, y tiene sus"),
        ],
        steps=[
            (VP, "Definir el monto de la bonificación sobre el saldo y confirmárselo a Sergio."),
            (CM, "Emitir la nota de crédito por la bonificación sobre la factura del saldo."),
            (SA, "Hablar con su gerente sobre la campaña del primer trimestre."),
            (SA, "Enviar una foto de las pantallas de los autoservicios."),
            (JS, "Exportar los tres videos en el formato de las pantallas viejas."),
        ], client="P12")
