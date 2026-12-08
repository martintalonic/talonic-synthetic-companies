"""Brote Sur (01): key Meet calls MEET-07 to MEET-12, written by hand (second half of the key meetings).

Facts follow verdad (reuniones, hechos_correo, pauta, proyectos, propuestas, comprobantes, cobros, horas, sueldos, ipc,
tipo_cambio) and the mail threads that tie to each call (correo_k_hechos: H14, H15, M05-T2, H16, H22 and the answer to
Grupo Ensamble; correo_claves: H13; correo_k_cuentas: OC 2026-00231 and the Kunan delivery note).

MEET-10 numbers (first half of 2026, retainer periods 2026-01..06; same base as fork A's table):
fee = retainer invoices net, minus credit notes; hours = horas.csv; staff cost per hour = (remunerativo +
contribuciones, SAC included) / hours logged, per person and month; partner hours at a notional rate (Valeria
169.912 $/h, Tomás 71.588 $/h; said as 170 and 72 thousand, base not said); freelancers billed to the client outside
projects (only Lácteos). Base: R1 -8,5%, R2 17,0%, R3 17,5%, R4 42,1%, R5 44,0%, R6 46,1%, R7 45,0%, R8 45,3%.
Cost of collection only with what was known on 8/7: Mercado Pago fees paid by then plus the delay (due date to
payment, or to 8/7 if unpaid) at the average monthly CPI of the half (1,95%): Maleva 38,7% (51 days, MP 515.220,
delay 820.754, owes 7.780.540), Ombú 41,2%. Target: 45% contribution per retainer."""
from .correo import at
from .meet_claves import (_mk, CM, FG, FR, JS, TL, VP, LB, MO, HG, BS, SAR)

PI = "Paula Iriarte"          # Grupo Ribera, Dirección de Proyecto (brief COM-BR-2026-02)
MQO = "Marta Quiroga"         # Ferretería Ombú, Compras
EZ = "Ezequiel Barros"        # Kunan Tech, CEO

VALE, TOMI, CARO, JULI = (VP, "valeria@brotesur.com.ar"), (TL, "tomas@brotesur.com.ar"), \
    (CM, "carolina@brotesur.com.ar"), (JS, "julieta@brotesur.com.ar")
FACU, FLOR = (FR, "facundo@brotesur.com.ar"), (FG, "florencia@brotesur.com.ar")


# =================================================================== MEET-07 · kick-off Ribera Sur (H14, M-05)
def meet_07():
    """MEET-07 · Wednesday 25/3/2026 11:00 · kick-off of Ribera Sur (P-26-03, v3 36.400.000 accepted 20/3) at the lot on
    the Quilmes waterfront, with the media plan M-05: ARS 18 M in two waves, re-billed with a 10% fee. Florencia sends v3
    of the plan at 15:48 and Lorena approves it by mail at 18:05 (CORREO-H14)."""
    turns = [
        (FR, "¿Ahí se escucha? Estamos en el obrador con Lorena, Paula y Flor. Entramos cada uno con su compu y tenemos los "
             "micrófonos de las compus en silencio salvo el que habla, así no acopla."),
        (TL, "Se escucha bien, Facu. Hola a todos. Yo estoy en la agencia, en Palermo."),
        (MO, "Buen día. Martín, desde Nordelta. Perdón que no fui, tenía firma de escrituras de la torre 1 a las nueve y "
             "media y no llegaba a Quilmes."),
        (LB, "Hola, Martín, no pasa nada. Acá está divino, eh. Se ve el río de punta a punta. Paula, ¿querés mostrarle?"),
        (PI, "Sí, giro la cámara. Eso que ven es el lote, la parte de atrás, donde va el edificio B. El obrador está sobre la "
             "calle de servicio. Y aquello es la costanera, con la bajada de los pescadores."),
        (TL, "Qué lindo. Se entiende enseguida por qué la vista vale lo que vale."),
        (MO, "Desde acá se ve mejor que en las fotos de Paula. ¿Ya está el obrador definitivo?"),
        (PI, "El definitivo, con baño y la oficina técnica. La semana que viene llega el estudio de suelos completo. "
             "Si da lo que esperamos, en junio arrancamos con los pilotes, como estaba previsto."),
        (FR, "¿Y el acceso? Hoy entramos por la calle de servicio y había un camión de la cooperativa de agua tapando "
             "todo."),
        (PI, "Están haciendo la conexión de agua para la obra. Termina el viernes. Para el 2 de mayo el acceso va a "
             "estar asfaltado y con estacionamiento para las visitas; eso está en el contrato de la constructora."),
        (LB, "Eso me importa mucho. La primera impresión de la sala es llegar. Si llegan entre camiones, perdimos. "
             "¿Cómo salió la firma, Martín?"),
        (MO, "Bien, cuatro escrituras de la torre 1. Ya quedan poquitas. La gente de la torre 1 es la mejor publicidad "
             "que tenemos: dos de los que firmaron hoy me preguntaron por Ribera Sur para los hijos."),
        (TL, "Eso hay que usarlo. Testimonios de propietarios de Ribera Norte, para presentar al grupo en zona sur."),
        (LB, "Lo hablamos en el brief: en Quilmes nadie nos conoce. Pero ojo, que los propietarios tienen que firmar "
             "la autorización de imagen, y Sofía es muy estricta."),
        (TL, "Lo sabemos. Lo pensamos para el segundo mes, no para el lanzamiento."),
        (FR, "Bueno, arranco así aprovechamos el tiempo, que Paula a las doce tiene a los de la constructora. La idea de hoy "
             "es repasar el cronograma completo de la propuesta tres, ver qué necesitamos de cada uno, y al final Flor "
             "presenta el plan de medios, que es lo que más cambió desde la semana pasada."),
        (LB, "Dale. Antes de que me olvide: la orden de compra sale mañana. Compras ya la tiene cargada, le faltaba la "
             "firma de Martín."),
        (MO, "La firmo hoy a la tarde cuando vuelvo a la oficina."),
        (FR, "Perfecto. Les cuento que Carolina les mandó el lunes la factura del anticipo del cincuenta por ciento. Salió "
             "antes de la orden porque el martes era feriado y no queríamos frenar los renders."),
        (LB, "Sí, la vi. Gisela de Compras me dijo que la procesan igual, pero que la del saldo tiene que citar la orden y la "
             "posición, si no la rebotan. Son muy estrictos con eso."),
        (FR, "Anotado. La del saldo sale con el número de orden y la posición. Se lo paso a Caro."),
        (FR, "Bien. Les comparto el cronograma. ¿Martín, Tomás, lo ven?"),
        (TL, "Sí."),
        (MO, "Sí, perfecto."),
        (FR, "Hay tres fechas que mandan sobre todo lo demás. El lunes 20 de abril sale la landing con la primera tanda de "
             "pauta. El sábado 2 de mayo abre la sala de ventas acá en el lote. Y el fin de semana del 30 y 31 de mayo es la "
             "preventa. Todo lo que les voy a mostrar está armado para llegar a esas tres fechas con unos días de margen."),
        (LB, "La del 2 de mayo no se mueve. Ya está la invitación a los brokers de zona sur y el catering contratado."),
        (FR, "Por eso la tomamos como fecha fija. Arrancamos por la identidad, que es lo primero que destraba todo. Tomás, "
             "¿contás vos?"),
        (TL, "Sí. Ayer les mandamos las dos rutas en PDF y Lorena nos dijo que se inclinaban por la segunda, la de la línea "
             "del horizonte. ¿Sigue así?"),
        (LB, "Sigue así. A Martín le gustó mucho, y a Paula también."),
        (PI, "A mí me gusta que no se parece a Ribera Norte pero se nota que es de la misma familia. La tipografía es la "
             "misma, ¿no?"),
        (TL, "La misma familia tipográfica, sí, y el isotipo del grupo va siempre en la firma. Lo que cambia es el color: "
             "Ribera Norte es azul río; para Ribera Sur proponemos el terracota, que es el color de los ladrillos de las "
             "casas de Bernal y de la costanera vieja. Y el concepto de lanzamiento es «Primera fila al río», que habla de "
             "lo que tiene este lote y ningún otro de la zona."),
        (MO, "«Primera fila al río» me encanta. Pero ojo: no todas las unidades tienen vista al río. Son 64 de 120. Si le "
             "prometemos el río a todos, en la sala me matan."),
        (TL, "Totalmente. Por eso el concepto se usa para el proyecto, no para cada unidad. En las piezas de producto "
             "separamos siempre las tipologías con vista al río de las que miran al parque. El parque interno también se "
             "vende bien si lo mostramos bien."),
        (PI, "Y el parque es mucho más grande de lo que parece en los planos. Son casi mil quinientos metros de verde."),
        (TL, "Eso lo queremos en los renders. Paula, ¿nos pasás el plano de paisajismo?"),
        (PI, "Te lo mando hoy. Está en la versión del paisajista del 10 de marzo."),
        (FR, "Justo eso es lo segundo: los renders. Son doce, los hace Estudio Vértice 3D como en Ribera Norte, y los "
             "contrata y los paga Ribera. Nosotros hacemos la dirección de arte. Lorena, ¿ya les confirmaste?"),
        (LB, "Sí, Vértice arrancó el modelado la semana pasada con los planos de Paula. Les falta la dirección de arte de "
             "ustedes: luz, hora del día, qué se ve por cada ventana."),
        (TL, "El brief de dirección de arte se los mandamos el viernes 27. Lo importante para nosotros: luz de atardecer en "
             "las fachadas al río, gente real y nada de cielos azules de catálogo. Y en los interiores, que por la ventana "
             "se vea la vista que corresponde a ese piso. Para eso es clave el dron."),
        (FR, "El dron es lo tercero. Vuela el martes 7 de abril a la mañana, si no hay viento. El piloto tiene la "
             "habilitación de ANAC y ya pidió la autorización para volar sobre la costanera. Hacemos fotos y video del lote "
             "y de la vista a la altura de los pisos tres, cinco y ocho."),
        (PI, "¿Necesitan que esté alguien de obra ese día?"),
        (FR, "Sí, alguien que nos abra el portón a las siete y media y que nos diga dónde podemos apoyar el equipo. Son dos "
             "horas, no más."),
        (PI, "Va el capataz, Rubén. Te paso el celular."),
        (FR, "Genial. Con el material del dron, Vértice compone las vistas reales en las ventanas de los renders. Los "
             "primeros seis renders, las fachadas y el living de dos ambientes, los necesitamos el 10 de abril para la "
             "landing. Los otros seis, el 17."),
        (LB, "Se lo digo a Vértice hoy. Son rápidos, no creo que haya problema."),
        (FR, "Bien. Cuarto: la landing. Va con las 120 unidades, filtradas por vista y por ambientes, los planos y la "
             "agenda de visitas a la sala. La queremos publicada el viernes 17 para probarla el fin de semana con el equipo "
             "de Martín antes de prender la pauta el lunes 20."),
        (MO, "Eso es clave. En Ribera Norte la agenda de visitas se trababa cuando entraban muchos a la vez. Que la prueben "
             "mis chicos, que la rompen en cinco minutos."),
        (FR, "Por eso el fin de semana de prueba. Martín, ¿las consultas de la landing a dónde van? ¿Al CRM de ustedes, como "
             "en Ribera Norte?"),
        (MO, "Al CRM y a un WhatsApp nuevo de Ribera Sur, que lo atienden cuatro asesores. Los mismos cuatro van a estar en "
             "la sala. Te paso el número cuando lo dé de alta la gente de sistemas."),
        (TL, "Sobre la landing, una pregunta para Martín y Paula: ¿mostramos disponibilidad? En Ribera Norte la "
             "landing mostraba todas las unidades como disponibles hasta el final, y nos escribían por unidades "
             "vendidas."),
        (MO, "Me acuerdo. Fue un lío. Pero tampoco quiero un tablero en tiempo real, que cualquiera vea cuántas "
             "vendimos. Eso lo miran los competidores."),
        (PI, "Y los planos todavía pueden cambiar en algún detalle. La tipología de cuatro ambientes del edificio B la "
             "estamos revisando con el estructural."),
        (FR, "Propuesta: la landing muestra las tipologías con su cantidad y la vista, no unidad por unidad. Dieciséis "
             "monoambientes, cuarenta y cuatro de dos ambientes, cuarenta de tres y veinte de cuatro, separados por "
             "vista al río o al parque. Y una vez por semana el equipo de Martín nos pasa una planilla y marcamos las "
             "tipologías que se agotan."),
        (MO, "Eso me sirve. «Últimas unidades con vista al río» vende mejor que un número."),
        (PI, "Y los planos con la leyenda de que pueden tener modificaciones. Te paso el texto que usa Legales."),
        (FR, "Perfecto. Y lo técnico: la landing va en un subdominio de ustedes, como la de Ribera Norte, ¿no? "
             "Necesitamos que sistemas nos dé acceso para instalar el píxel de Meta y la etiqueta de Google. Si no, "
             "Flor no puede medir nada."),
        (LB, "Sí, riberasur punto gruporibera punto com punto ar. Se lo pido a sistemas hoy."),
        (FR, "Perfecto. Quinto, la sala de ventas. Nosotros hacemos la gráfica de vidrieras, tótems, señalética y la gráfica "
             "de la maqueta. La impresión y el montaje los contrata Ribera; necesitamos los proveedores para pedirles las "
             "medidas y los formatos."),
        (LB, "La imprenta es la de siempre, la de Don Torcuato. Te paso el contacto de Gustavo. El montaje lo hace la "
             "misma empresa que armó el showroom de Nordelta."),
        (FR, "Los archivos van a la imprenta el lunes 20 de abril y el montaje es del 28 al 30. Uno de nosotros va a estar "
             "acá los tres días supervisando. Y el video de sala, el de noventa segundos para las pantallas, lo tenemos el "
             "jueves 30 de abril, así lo prueban en las pantallas de la sala antes de abrir."),
        (TL, "Del video les adelanto la idea, así no se sorprenden. Arranca de noche, con el río oscuro y las luces de "
             "la costanera. Amanece. El dron sube por el lote hasta la altura del piso ocho y ahí aparece el render "
             "del edificio, con la luz real de esa hora. Después los interiores, siempre con la ventana y la vista que "
             "corresponde. Y cierra en el parque, con gente, y la firma de Grupo Ribera. Sin locutor, con música y "
             "textos cortos, porque en la sala hay ruido."),
        (MO, "Sin locutor, sí. En Nordelta el video con locutor no lo escucha nadie."),
        (LB, "¿Y dura noventa segundos?"),
        (TL, "Noventa, y una versión de treinta para redes y para el anuncio de la primera tanda."),
        (PI, "Las pantallas llegan el 27. Las instala la empresa del montaje."),
        (FR, "Bárbaro. Sexto: el cartel de obra y el vallado sobre la costanera. Paula, ¿cómo vienen los permisos?"),
        (PI, "El municipio aprobó el cartel de seis por tres en la esquina. El vallado de la costanera es otro trámite, "
             "porque es espacio público. Lo presentamos la semana pasada y calculo que sale a fines de abril. Lo que sí: en "
             "el cartel de obra tienen que ir los datos de la dirección de obra, el número de expediente y el profesional "
             "responsable. Es obligatorio."),
        (TL, "Pasanos ese texto tal cual lo pide el municipio y lo integramos. Lo diseñamos para que no parezca un cartel "
             "de licitación."),
        (PI, "Hecho."),
        (FR, "Y séptimo, las piezas: cuatro reels y veintidós piezas para redes, pauta y mailing a la base de interesados, "
             "más el brochure digital e impreso. Los reels salen del material del dron y de los renders animados. El "
             "brochure lo tenemos para el 28 de abril, así llega impreso a la sala."),
        (MO, "¿Cuántos brochures impresos van?"),
        (LB, "Habíamos dicho quinientos para la apertura. Si se acaban, reimprimimos."),
        (MO, "Que sean quinientos, pero que el digital esté desde el primer día en el WhatsApp. La mayoría lo pide por ahí."),
        (FR, "Desde el lunes 20 está en la landing y en el WhatsApp. Una cosa más sobre las piezas: Legales tiene que ver "
             "todo lo que diga precio, financiación o rentabilidad. ¿Sigue siendo Sofía?"),
        (LB, "Sigue siendo Sofía, y sigue la regla de Ribera Norte: nada de rentabilidad estimada ni de porcentajes de "
             "revalorización. Y los renders siempre con la leyenda «Imágenes ilustrativas, no contractuales»."),
        (MO, "Y precios tampoco en redes. Los precios los da el asesor. Lo que sí podemos decir es «anticipo y cuotas en "
             "pesos ajustadas por CAC», que es lo que más pregunta la gente de zona sur."),
        (MO, "Una cosa que no está en el cronograma: los brokers. Para la apertura invitamos a doce inmobiliarias de "
             "zona sur. Necesitan algo para mandarles a sus clientes."),
        (FR, "El kit para brokers estaba en la versión uno y salió en la tres, cuando el directorio recortó las piezas "
             "de treinta a veintidós. Pero si es una adaptación del brochure digital y dos o tres placas sin el logo "
             "de cada inmobiliaria, entra dentro de las veintidós."),
        (LB, "Con eso alcanza. No quiero piezas con el logo de cada inmobiliaria; después cada una quiere la suya."),
        (MO, "De acuerdo. Lo que necesitan es el brochure y la ficha de cada tipología. Y que diga «comercializa Grupo "
             "Ribera», para que no haya dudas de quién vende."),
        (FR, "Lo anoto. Y el mailing a la base de interesados, Lorena, ¿lo mandan ustedes desde la plataforma del "
             "grupo, como en Ribera Norte?"),
        (LB, "Lo mandamos nosotros. Ustedes nos dan el diseño y los textos. La base de zona sur es chica: son las "
             "consultas que llegaron de Quilmes y de Avellaneda para Ribera Norte, unas mil doscientas personas. Pero "
             "es gente que ya nos conoce."),
        (FG, "Esa base también me sirve para la pauta, como público parecido. Pero eso lo vemos con Sofía, junto con "
             "lo de la exclusión."),
        (FR, "Anotado. Bueno, eso es todo el cronograma de producción. Ahora la pauta. Flor, ¿compartís vos?"),
        (FG, "Sí. A ver, ¿se ve la planilla?"),
        (TL, "Se ve."),
        (FG, "Bien. Les mandé el viernes la versión dos del plan. Hoy, charlando acá con Lorena antes de conectarnos, "
             "cambiamos varias cosas, así que les cuento cómo queda y esta tarde les mando la versión tres."),
        (FG, "La inversión total queda en dieciocho millones de pesos, entre Meta y Google. Eso no cambia. Lo que cambia es "
             "cómo se reparte. En la versión dos teníamos tres momentos: la landing, la apertura de la sala y la preventa. "
             "Ahora son dos tandas."),
        (FG, "La tanda uno va del 20 de abril al 3 de mayo, o sea la salida de la landing, la apertura de la sala y el "
             "primer fin de semana. Su objetivo es llenar la agenda de visitas. Le ponemos catorce millones."),
        (MO, "Catorce de dieciocho es mucho al principio, ¿no?"),
        (FG, "Es a propósito. En la versión dos la apertura de la sala quedaba con poca plata y la preventa con mucha. Pero "
             "la preventa vende a la gente que ya vino a la sala o que ya consultó. Para eso no hace falta tanta pauta "
             "nueva: hace falta llegar de nuevo a los que ya nos conocen. Lo que cuesta caro es que te conozcan."),
        (LB, "Eso es lo que hablamos recién. En Quilmes nadie nos conoce. La plata tiene que estar al principio."),
        (FG, "Exacto. Entonces la tanda dos es más chica y más precisa. Va a fines de mayo, la semana de la preventa del 30 "
             "y 31. Cuatro millones: dos millones y medio en Meta y un millón y medio en Google. En Meta es casi todo "
             "remarketing: los que visitaron la landing, los que escribieron al WhatsApp, los que vinieron a la sala. En "
             "Google, búsquedas de marca y de «departamentos en pozo en Quilmes»."),
        (MO, "¿Y los formularios de Meta? En Ribera Norte entraban un montón de consultas por el formulario y la mitad "
             "eran números equivocados."),
        (FG, "Por eso en esta campaña los anuncios llevan a la landing, no al formulario de Meta. Entra menos gente, "
             "pero más calificada, y llega con la agenda de visitas a mano. Es más caro por consulta y más barato por "
             "visita, que es lo que te importa."),
        (MO, "Exacto. Prefiero cien consultas buenas que mil malas. Los chicos pierden el día llamando a gente que no "
             "se acuerda de haber consultado."),
        (MO, "Me cierra. ¿Y el público?"),
        (FG, "Zona sur del Gran Buenos Aires y la zona sur de la Ciudad. Quilmes, Bernal, Berazategui, Avellaneda, Lanús y "
             "Lomas, y en la Ciudad, Barracas, La Boca, San Telmo y Constitución. En la versión dos íbamos de 25 a 65 años. "
             "Lo pasamos a 30 a 55."),
        (MO, "Bien. Los de veinticinco consultan un montón y no tienen el anticipo. Y los de más de sesenta vienen por "
             "recomendación o por el hijo. A esos los atendemos en la sala, no los vamos a buscar con pauta."),
        (FG, "Esa fue tu observación de la versión uno de Ribera Norte, Martín, la tenía anotada. Y lo otro que agregamos "
             "hoy es una exclusión: no le mostramos los anuncios a los compradores de Ribera Norte."),
        (LB, "Sí, porque les va a llegar el mailing de preventa para propietarios, como en la torre 2. No tiene sentido "
             "pagar para mostrarles el anuncio a ellos."),
        (FG, "Para eso necesito la base de compradores, para subirla a Meta como público de exclusión. Se sube cifrada, "
             "Meta no ve los datos."),
        (LB, "Se lo pido a Sofía, porque son datos personales. Seguro pide que le mandes cómo se hace el cifrado."),
        (FG, "Le mando la explicación de Meta y una nota mía. Sobre la facturación, que es lo que siempre pregunta Compras: "
             "la inversión la pagamos nosotros con la tarjeta de la agencia, como en Ribera Norte, y la refacturamos al "
             "cierre de cada tanda con el fee de gestión del diez por ciento. Van a ser dos facturas: una a principios de "
             "mayo por la tanda uno y otra a fines de mayo o principios de junio por la tanda dos."),
        (LB, "Perfecto. Mandámela a mí con copia a administración, que la carga Compras. Y con el detalle de consumos por "
             "plataforma, que Martín lo quiere ver."),
        (MO, "Lo quiero ver porque el directorio me pregunta cuánto nos cuesta cada consulta. En Ribera Norte no lo supe "
             "contestar."),
        (FG, "En el reporte de cierre de cada tanda va el costo por consulta, por visita agendada y, cuando ustedes me pasen "
             "las reservas, por reserva. Para eso necesito que el CRM marque de dónde vino cada consulta."),
        (MO, "Lo marca. Si viene de la landing, queda con el origen. Lo que entra por teléfono a la sala lo cargan a mano, "
             "eso puede fallar."),
        (FG, "Con eso alcanza. Entonces, para resumir: dieciocho millones, dos tandas, catorce en la primera del 20 de abril "
             "al 3 de mayo, cuatro en la segunda a fines de mayo, de 30 a 55 años, zona sur, sin los compradores de Ribera "
             "Norte. Esta tarde te mando la versión tres, Lorena."),
        (LB, "Mandámela y te la apruebo por mail hoy mismo. Compras me la pide por escrito, no le sirve que lo hayamos "
             "hablado en el lote."),
        (MO, "Yo estoy de acuerdo. Lorena, aprobala vos, no me esperes."),
        (FR, "Bien. Martín, una pregunta de ustedes que nos sirve para la pauta y para el reporte: ¿cuál es la meta "
             "comercial? En el brief decía treinta reservas al 30 de junio."),
        (MO, "Treinta reservas al 30 de junio, sí. Es el veinticinco por ciento del desarrollo. Con eso el directorio "
             "arranca la obra tranquilo. Y cuatrocientas visitas a la sala entre mayo y junio. Las consultas me importan "
             "menos; me importan las visitas."),
        (FG, "Entonces el objetivo de la tanda uno lo medimos en visitas agendadas, no en consultas. Lo cambio en el plan."),
        (LB, "Bien. ¿Algo más de pauta?"),
        (FG, "Una cosa: la tarjeta de la agencia tiene un límite. Catorce millones en dos semanas es mucho. Caro ya pidió "
             "una ampliación al banco, pero si no llega a tiempo, quizás pagamos Google con otra tarjeta. Para ustedes no "
             "cambia nada, se refactura igual."),
        (LB, "Mientras la factura sea una por tanda, a mí me da igual."),
        (FR, "Bien. Les repaso los pendientes de cada uno y los dejo ir. Nosotros: el brief de dirección de arte a Vértice "
             "el viernes, el texto de las piezas para Sofía la semana que viene, y la versión tres del plan hoy a la tarde."),
        (FR, "Ustedes: Lorena, la orden de compra mañana, la base de compradores para la exclusión y el contacto de la "
             "imprenta. Paula, el plano de paisajismo, el texto del municipio para el cartel y el celular de Rubén para el "
             "dron. Martín, el número de WhatsApp y que tu equipo pruebe la landing el fin de semana del 18."),
        (MO, "Anotado. ¿Me mandás todo eso por mail, Facu? Si no, se me pierde."),
        (FR, "Te lo mando hoy con la minuta. Tomás, ¿algo más de tu lado?"),
        (TL, "Solo una cosa. Para el video de sala me gustaría grabar un atardecer real desde la costanera, no solo dron. "
             "Paula, ¿hay algún lugar alto cerca, un balcón de algún vecino, desde donde se vea el lote?"),
        (PI, "Está el club de pescadores, que tiene una terraza. El presidente es amigo de Martín."),
        (MO, "Es amigo, sí. Le aviso. Le va a encantar que aparezca el club."),
        (TL, "Buenísimo. Lo coordino con Facu."),
        (LB, "Bueno, chicos, gracias. Muy contentos de arrancar. Martín, ¿nos vemos el viernes en la reunión de directorio?"),
        (MO, "Sí. Gracias a todos. Facundo, la orden te llega mañana."),
        (FR, "Gracias a ustedes. Flor y yo nos quedamos un rato más con Paula para ver dónde va el cartel. Chau, Tomi."),
        (TL, "Chau, buen día."),
    ]
    return _mk(
        "MEET-07", "Kick-off Ribera Sur - Grupo Ribera x Brote Sur", at("2026-03-25", "11:00"), FACU,
        [FR, FG, TL, LB, MO, PI], turns,
        summary=("Facundo Romero, Florencia Giménez y Tomás Ledesma hicieron con Lorena Báez, Martín Ocampo y Paula Iriarte el "
                 "kick-off del lanzamiento de Ribera Sur, desde el obrador del lote en la costanera de Quilmes. Repasaron el "
                 "cronograma de la propuesta tres con tres fechas fijas: la landing y la primera tanda de pauta el lunes 20 "
                 "de abril, la apertura de la sala de ventas el sábado 2 de mayo y la preventa del 30 y 31 de mayo. Tomás "
                 "presentó la identidad en terracota y el concepto «Primera fila al río», con el cuidado de no prometer vista "
                 "al río en las unidades que miran al parque. Florencia presentó los cambios al plan de medios: dieciocho "
                 "millones de pesos en Meta y Google, en dos tandas (catorce millones del 20 de abril al 3 de mayo y cuatro "
                 "millones a fines de mayo), público de 30 a 55 años de zona sur y exclusión de los compradores de Ribera "
                 "Norte. La inversión se paga con la tarjeta de la agencia y se refactura al cierre de cada tanda con un fee "
                 "del diez por ciento. Lorena aprobará la versión tres por mail en el día."),
        details=[
            ("Orden de compra y anticipo", "Lorena Báez avisó que la orden de compra sale el 26 de marzo con la firma de "
             "Martín Ocampo. La factura del anticipo del cincuenta por ciento salió antes que la orden; Compras la procesa, "
             "pero la del saldo tiene que citar la orden y la posición.", "Sí, la vi. Gisela de Compras"),
            ("Identidad y concepto", "Tomás Ledesma confirmó la ruta de la línea del horizonte, en terracota, con el "
             "concepto «Primera fila al río». Martín Ocampo pidió no prometer vista al río: son 64 unidades de 120.",
             "La misma familia tipográfica"),
            ("Renders y dron", "Estudio Vértice 3D hace los doce renders, contratados y pagados por Ribera; la agencia hace "
             "la dirección de arte. El dron vuela el martes 7 de abril; seis renders para el 10 de abril y seis para el "
             "17.", "Justo eso es lo segundo"),
            ("Landing y sala de ventas", "La landing se publica el viernes 17 de abril para que el equipo comercial la "
             "pruebe; la gráfica de la sala va a imprenta el 20 de abril y el montaje es del 28 al 30, con supervisión de "
             "la agencia.", "Bien. Cuarto: la landing"),
            ("Plan de medios v3", "Dieciocho millones en dos tandas: catorce millones del 20 de abril al 3 de mayo y cuatro "
             "millones a fines de mayo (Meta 2,5 M y Google 1,5 M), de 30 a 55 años, zona sur, sin compradores de Ribera "
             "Norte.", "La inversión total queda en dieciocho"),
            ("Refacturación de la pauta", "La agencia paga la inversión con su tarjeta y la refactura al cierre de cada "
             "tanda con un fee del diez por ciento: una factura por tanda, a Lorena con copia a administración y con el "
             "detalle de consumos por plataforma.", "Le mando la explicación de Meta"),
            ("Meta comercial", "Treinta reservas al 30 de junio y cuatrocientas visitas a la sala entre mayo y junio. La "
             "tanda uno se mide en visitas agendadas.", "Treinta reservas al 30 de junio"),
        ],
        steps=[
            (FG, "Enviar hoy la versión tres del plan de medios a Lorena Báez."),
            (LB, "Aprobar por mail el plan de medios y enviar la orden de compra el 26 de marzo."),
            (TL, "Enviar a Estudio Vértice 3D el brief de dirección de arte de los renders el viernes 27 de marzo."),
            (PI, "Enviar el plano de paisajismo, el texto municipal del cartel de obra y el contacto del capataz."),
            (LB, "Pedir a Legales la autorización para subir la base de compradores de Ribera Norte como exclusión."),
            (MO, "Pasar el número de WhatsApp de Ribera Sur y organizar la prueba de la landing el fin de semana del 18."),
            (FR, "Enviar la minuta con los pendientes y coordinar la filmación del atardecer en el club de pescadores."),
        ],
        client="R3")


# =================================================================== MEET-08 · Ribera Sur, wave 2 (H15, M05-T2)
def meet_08():
    """MEET-08 · Wednesday 27/5/2026 15:00 · close of wave 1 (re-billed 5/5 with FA 1429) and start of wave 2: ARS 4 M
    (Meta 2,5 M, Google 1,5 M) for the pre-sale of 30-31/5. Florencia notes that wave 2 has to be re-billed; she writes to
    Carolina at 17:02 (CORREO-M05-T2). The wave is never re-billed."""
    turns = [
        (FG, "Hola, ¿qué tal? ¿Me escuchan?"),
        (LB, "Hola, Flor. Sí. Estoy en la sala de ventas, así que si se escucha ruido es la gente que entra."),
        (FR, "Hola, Lorena. Buenas tardes, Flor. ¿Cómo viene la sala?"),
        (LB, "Muy bien. Hoy es miércoles y ya hay seis visitas agendadas para la tarde. Martín se conecta en un rato, está "
             "con un cliente."),
        (FG, "Dale, arrancamos igual. Es corto: les quiero mostrar el cierre de la tanda uno y contarles cómo sale la tanda "
             "dos, que si me dan el okey la prendo hoy después de esta llamada."),
        (LB, "Perfecto."),
        (FG, "Comparto pantalla. Este es el resumen de la tanda uno, del 20 de abril al 3 de mayo. Invertimos los catorce "
             "millones: ocho millones y medio en Meta y cinco y medio en Google. Tuvimos mil trescientas doce consultas, "
             "entre el formulario de la landing y el WhatsApp, y doscientas ochenta y seis visitas agendadas a la sala."),
        (LB, "¿Y eso cuánto da por visita?"),
        (FG, "Unos cuarenta y nueve mil pesos por visita agendada, y unos diez mil seiscientos por consulta. Para que "
             "tengan una referencia, en Ribera Norte la visita salió más barata, pero ahí la marca ya era conocida. Acá "
             "arrancamos de cero."),
        (FG, "Por plataforma, para que tengan una idea antes del reporte: Meta trajo ochocientas noventa consultas y "
             "Google cuatrocientas veintidós. Google es más caro por consulta, pero la gente que busca «departamentos "
             "en pozo en Quilmes» ya está decidida. De Google vino casi la mitad de las visitas agendadas."),
        (LB, "Interesante. ¿Y qué anuncio anduvo mejor?"),
        (FG, "El reel del tres ambientes con la vista al río, lejos. Y la placa de «Primera fila al río» con el render "
             "de la fachada al atardecer. Lo que anduvo peor fueron las placas de amenities: la gente no busca una "
             "pileta en zona sur, busca el río."),
        (LB, "Eso se lo cuento a Paula, que quería más amenities en la tanda dos."),
        (FR, "Y la meta era cuatrocientas visitas entre mayo y junio. Con la tanda uno ya van casi trescientas agendadas."),
        (LB, "Agendadas. Vinieron menos. Martín tiene el número exacto, pero de las agendadas viene más o menos el ochenta "
             "por ciento. El fin de semana de la apertura vino mucha gente sin agendar, eso sí."),
        (FG, "Eso es importante para el reporte. ¿Me pasás el export del CRM con el origen de cada consulta? Así cruzo "
             "cuántas de las visitas vinieron de la pauta y cuántas de otro lado."),
        (LB, "Se lo pido a Martín. Lo saca él."),
        (MO, "Hola, hola. Perdón, estaba con una familia de Bernal que se llevó un tres ambientes al río. Bueno, se lo "
             "lleva el sábado si sigue en pie."),
        (FR, "Hola, Martín. Buenísimo. Justo hablábamos de eso: ¿cuántas reservas llevan?"),
        (MO, "Once. Todas firmadas con la seña. Y tengo una lista de espera para la preventa del sábado de unas cuarenta "
             "familias que vinieron y quieren el precio de preventa. Si convierto la mitad, llegamos a la meta de treinta "
             "antes de junio."),
        (LB, "Once sin preventa está muy bien, Martín. En Ribera Norte a esta altura teníamos siete."),
        (MO, "Sí, pero Ribera Norte se vendía solo después. Acá todavía me preocupa la gente de Quilmes que dice «lindo, "
             "pero ¿quién es Ribera?»."),
        (FR, "¿Cómo fue la apertura? Yo me fui a las dos de la tarde y todavía había cola en el estacionamiento."),
        (MO, "Fue muy bien. Entre el sábado y el domingo vinieron ciento ochenta personas, la mitad sin agenda. Ese "
             "fin de semana salieron cuatro reservas. El problema fue el lunes: el WhatsApp explotó y los cuatro "
             "asesores no daban abasto. Hubo consultas que tardamos un día en contestar."),
        (FG, "Eso se nota en los números. La primera semana de mayo la visita agendada salió más cara, porque había "
             "consultas que no se convertían. ¿Cómo lo resolvieron?"),
        (MO, "Sumé un quinto asesor de Nordelta los lunes y los martes, y armamos respuestas rápidas en el WhatsApp. "
             "Ahora contestamos en menos de una hora."),
        (FG, "Bien. Para la tanda dos eso es clave: el remarketing trae gente que ya está decidida. Si espera un día, "
             "se enfría."),
        (MO, "Para el fin de semana de la preventa van a estar los cinco, más los dos que vienen de Nordelta."),
        (FG, "Para eso es la tanda dos. Les cuento. Son cuatro millones: dos millones y medio en Meta y un millón y medio "
             "en Google, como en el plan aprobado. Va de hoy a la tarde al domingo 31, cuando cierra la preventa."),
        (FG, "En Meta es casi todo remarketing. Hay unas veintiún mil personas que visitaron la landing, más los que "
             "escribieron al WhatsApp y los que fueron a la sala y quedaron cargados en el CRM. A esos les mostramos la "
             "preventa: «Sábado 30 y domingo 31, precio de preventa en la sala». Y un pedacito de público nuevo, parecido a "
             "los que ya reservaron."),
        (MO, "¿Sin precios?"),
        (FG, "Sin precios. Dice «precio de preventa», nada más, y el anticipo y cuotas ajustadas por CAC, como pidió "
             "Sofía. Las piezas ya las aprobó ella el lunes."),
        (LB, "Sí, me llegó la aprobación. Le pidió a Tomás que achicara el «exclusivo» del reel, que sonaba a inmobiliaria "
             "de Puerto Madero."),
        (FR, "Ya está cambiado. Ahora dice «Primera fila al río. Este fin de semana, en la sala»."),
        (FG, "Y en Google, un millón y medio en búsquedas: la marca, Ribera Sur y Grupo Ribera, y «departamentos en pozo en "
             "Quilmes», «en Bernal» y «en zona sur». Esas búsquedas en la tanda uno nos dieron las consultas más baratas."),
        (MO, "Me parece bien. Mientras me llenen la sala el sábado."),
        (LB, "Okey, aprobado. Prendela."),
        (FG, "La prendo apenas cortamos. Sobre la facturación, para que Compras no se sorprenda: la tanda uno ya se "
             "refacturó el 5 de mayo, catorce millones más el fee de un millón cuatrocientos, en la factura que te mandó "
             "Caro. Esta tanda dos la pagamos también con la tarjeta de la agencia, y la refacturamos con el fee del diez "
             "por ciento cuando cierre, a principios de junio."),
        (LB, "¿Me la mandás junto con el detalle de consumos por plataforma? Te lo había pedido en abril y me dijiste que "
             "venía con el cierre."),
        (FG, "Sí, te debo el detalle de la tanda uno. Va todo junto en el reporte de cierre: el detalle de las dos tandas "
             "por plataforma, el costo por consulta y por visita, y la factura de la tanda dos."),
        (LB, "Perfecto. Que la factura salga antes del 10 de junio, así entra en el cierre de Compras de junio. Si no, se "
             "pasa a julio."),
        (FG, "Me lo anoto. La tanda dos la cargo ahora en la planilla de pauta a refacturar como pendiente, y le aviso a "
             "Caro hoy, así sabe que viene."),
        (FR, "Y del proyecto: el viernes 29 cerramos las entregas. Falta el último reel, el del recorrido de la sala, y el "
             "brochure con la lista de unidades actualizada. Con eso Caro emite la factura del saldo, con la orden de "
             "compra y la posición 20, como pidió Gisela."),
        (LB, "Bien. Gisela me preguntó por eso justamente. Te lo agradece."),
        (MO, "Una cosa más: el sábado vienen dos asesores más de Nordelta para la preventa. ¿Pueden mandarme el brochure "
             "impreso que quedó? Nos quedan menos de cien."),
        (FR, "Le pido a la imprenta que reimprima doscientos. Lo paga Ribera, como el primero. Lorena, ¿te parece?"),
        (LB, "Sí, dale. Que me manden el presupuesto a mí."),
        (FR, "Para el abono: el sábado va Nico, nuestro productor, a grabar para las historias y un reel de la "
             "preventa. Lorena, ¿hay alguna restricción? ¿Caras de compradores, firma de reservas?"),
        (LB, "Nada de compradores firmando, y caras solo de gente del equipo. Sofía no quiere ni la mano con la "
             "birome."),
        (FR, "Anotado. Planos generales, la sala llena, el río. Y desde junio, como quedó en la propuesta, los videos "
             "de avance de obra entran en las veinticuatro piezas del abono. El primero lo grabamos cuando empiecen "
             "los pilotes."),
        (FG, "Una cosa más: el domingo pronostican lluvia. Si llueve, paso presupuesto de Meta del domingo al sábado, "
             "para que la gente vaya el sábado. ¿Les parece?"),
        (MO, "Sí, totalmente. Con lluvia la costanera es triste. El sábado, todo."),
        (LB, "Y si llueve, que el anuncio diga que hay estacionamiento techado. Ah, no, no hay."),
        (MO, "No hay. Que diga que en la sala hay café."),
        (FG, "Último tema, rápido: el lunes 1 les mando cómo fue el fin de semana en la pauta, y el reporte de cierre "
             "completo el viernes 5 de junio."),
        (MO, "Y yo te mando las reservas del fin de semana el lunes. Con origen, prometido."),
        (LB, "Genial, chicos. Gracias. Me voy que llegó la visita de las cuatro."),
        (FR, "Gracias, Lorena. Martín, suerte el sábado."),
        (MO, "Gracias. Crucen los dedos."),
        (FG, "Chau, gracias."),
    ]
    return _mk(
        "MEET-08", "Ribera Sur - pauta tanda 2 y preventa", at("2026-05-27", "15:00"), FLOR,
        [FG, FR, LB, MO], turns,
        summary=("Florencia Giménez y Facundo Romero revisaron con Lorena Báez y Martín Ocampo el cierre de la tanda uno de "
                 "pauta de Ribera Sur y activaron la tanda dos para la preventa del 30 y 31 de mayo. La tanda uno (catorce "
                 "millones, del 20 de abril al 3 de mayo) dejó 1.312 consultas y 286 visitas agendadas; Ribera lleva once "
                 "reservas. La tanda dos es de cuatro millones (2,5 millones en Meta, casi todo remarketing, y 1,5 millones "
                 "en búsquedas de Google), del 27 al 31 de mayo. Lorena la aprobó. Florencia aclaró que la tanda uno se "
                 "refacturó el 5 de mayo y que la tanda dos se paga con la tarjeta de la agencia y se refactura con el fee "
                 "del diez por ciento al cierre; la anota como pendiente en la planilla de pauta a refacturar. Lorena pidió "
                 "la factura antes del 10 de junio, con el detalle de consumos por plataforma."),
        details=[
            ("Resultados de la tanda uno", "Catorce millones invertidos (8,5 millones en Meta y 5,5 en Google): 1.312 "
             "consultas y 286 visitas agendadas, a unos 49 mil pesos por visita agendada.", "Comparto pantalla. Este es"),
            ("Reservas", "Martín Ocampo informó once reservas firmadas y una lista de unas cuarenta familias para la "
             "preventa del sábado.", "Once. Todas firmadas"),
            ("Tanda dos", "Cuatro millones del 27 al 31 de mayo: 2,5 millones en Meta (remarketing de unas 21 mil personas "
             "y público similar) y 1,5 millones en Google (marca y departamentos en pozo en zona sur). Sin precios.",
             "Para eso es la tanda dos"),
            ("Refacturación pendiente", "La tanda uno se refacturó el 5 de mayo. La tanda dos se refactura al cierre con el "
             "fee del diez por ciento; Florencia la anota como pendiente en la planilla de pauta a refacturar y avisa a "
             "Carolina. Lorena la pide antes del 10 de junio.", "La prendo apenas cortamos"),
            ("Cierre del proyecto", "Las entregas cierran el viernes 29 de mayo; la factura del saldo cita la orden de "
             "compra y la posición 20.", "Y del proyecto: el viernes 29"),
        ],
        steps=[
            (FG, "Activar hoy la tanda dos de pauta y anotarla como pendiente en la planilla de pauta a refacturar."),
            (FG, "Avisar a Carolina Méndez que la tanda dos se refactura con el fee al cierre, antes del 10 de junio."),
            (FG, "Enviar el viernes 5 de junio el reporte de cierre con el detalle de consumos de las dos tandas."),
            (MO, "Enviar el export del CRM con el origen de las consultas y las reservas del fin de semana."),
            (FR, "Pedir a la imprenta la reimpresión de 200 brochures, con presupuesto a Lorena Báez."),
            (FR, "Cerrar las entregas el 29 de mayo y pedir la factura del saldo con la orden de compra y la posición 20."),
        ],
        client="R3")


# =================================================================== MEET-09 · Ombú anticipates the cancellation (H16)
def meet_09():
    """MEET-09 · Wednesday 24/6/2026 10:00 · Héctor Gaitán anticipates that Ombú drops the retainer (CT-R4-2022) because of
    the board's budget cut for the second half. The formal note arrives on 25/6 (CORREO-H16): last month July 2026."""
    turns = [
        (FR, "Buen día, Héctor. ¿Cómo estás?"),
        (HG, "Buen día, Facundo. Bien, acá, con el inventario de julio encima. Está Marta conmigo."),
        (MQO, "Hola, buen día."),
        (FR, "Hola, Marta. Valeria se suma en un segundo, me dijo que estaba entrando."),
        (FR, "Mientras entra Valeria: vi que la capacitación de gas se llenó."),
        (HG, "Se llenó. Ochenta inscriptos, tuvimos que hacer dos turnos. Los matriculados vienen por la capacitación "
             "y se llevan materiales. Y la de Calden brushless de marzo también anduvo muy bien."),
        (MQO, "Vendimos todo el stock de amoladoras brushless en tres semanas. Tuvimos que volver a pedir."),
        (FR, "Y el post de la obra de Constructora Bermejo con los materiales de ustedes fue el que más se compartió "
             "en LinkedIn este año. Lo compartió la constructora."),
        (HG, "Los vendedores lo mandaron por WhatsApp a medio Avellaneda. Lo sé."),
        (VP, "Acá estoy. Hola, Héctor, hola, Marta. Tanto tiempo."),
        (HG, "Valeria, qué gusto. Gracias por hacerse el rato, sé que es medio de golpe."),
        (VP, "Para nada. Facundo me dijo que querías hablar del segundo semestre."),
        (HG, "Sí. Les voy a ser directo porque los aprecio y no me gusta dar vueltas. El lunes tuvimos directorio. Con la "
             "caída de ventas del primer semestre, sobre todo en obra, el directorio bajó un recorte de gastos para el "
             "segundo semestre. Y en comercialización, lo que no es vendedores ni folletería de mostrador, se corta."),
        (FR, "Entiendo."),
        (HG, "Así que vamos a dar de baja el abono. Me tocó a mí decírselos, y prefiero hacerlo por acá antes que por una "
             "nota sin aviso."),
        (VP, "Te lo agradezco, Héctor. De verdad. ¿Es por el presupuesto o hay algo del trabajo que no les cerró?"),
        (HG, "Es el presupuesto. Con el trabajo estamos contentos. El newsletter es lo que más extraña la gente: el de este "
             "mes, el número cincuenta, lo reenviaron un montón de clientes. Las constructoras lo leen, me lo dicen los "
             "vendedores."),
        (FR, "El cincuenta salió muy lindo. Ignacio armó la tapa con las cincuenta portadas."),
        (MQO, "Lo imprimimos y lo pegamos en el mostrador."),
        (VP, "¿Y qué más se corta, Héctor? Para entender el contexto."),
        (HG, "Las ferias, la revista de la cámara, el patrocinio del club de Wilde. Queda la folletería de mostrador y "
             "el catálogo impreso para los vendedores, que en parte lo pagan las marcas. Y los descuentos por volumen "
             "a las constructoras, que es donde está la pelea con las cadenas grandes."),
        (FR, "¿Las ventas a obra bajaron mucho?"),
        (HG, "En el primer semestre, bastante. Las constructoras chicas frenaron obras y las grandes compran directo a "
             "fábrica. El mostrador anda bien, los matriculados siguen viniendo. Pero el directorio mira el total."),
        (VP, "Héctor, antes de cerrarlo, déjame preguntarte: ¿hay algún formato más chico que les sirva? Por ejemplo, solo "
             "el newsletter, o el newsletter y LinkedIn, con menos piezas. Lo podemos armar por bastante menos de lo que "
             "pagan hoy."),
        (HG, "Lo pensé, Valeria, y lo planteé. El directorio fue claro: nada de servicios externos de marketing hasta fin "
             "de año. Si en diciembre la cosa mejora, el primero que los llama soy yo."),
        (VP, "Entendido. No te quiero poner en un compromiso."),
        (HG, "El newsletter lo vamos a seguir haciendo nosotros, por lo menos un tiempo. Marta se anima, con la plantilla "
             "que ustedes armaron. Y Diego, el chico nuevo de Sistemas, se ocupa del envío."),
        (MQO, "Me animo, pero voy a necesitar ayuda al principio. Los textos de producto los escribo yo siempre, eso no es "
             "problema. Lo que me da miedo es el diseño."),
        (FR, "Te dejamos todo armado, Marta. La plantilla abierta, las tipografías, los íconos de las secciones y una guía "
             "corta de cómo cambiar las fotos. Y si se traba algo, me escribís."),
        (MQO, "Gracias, Facundo."),
        (MQO, "Una pregunta técnica: el envío del newsletter, ¿desde dónde sale? ¿Desde una cuenta de ustedes?"),
        (FR, "Sale desde la cuenta de Ombú en la plataforma de mailing, la que abrió Héctor en 2022. Nosotros tenemos "
             "un usuario de editor. Las listas son de ustedes y la plantilla está guardada ahí. Diego solo tiene que "
             "quedar como administrador y sacarnos a nosotros."),
        (MQO, "Ah, mirá. Pensé que era de ustedes."),
        (HG, "La abrí yo con la tarjeta de la empresa, sí. Ahora me acuerdo."),
        (FR, "Héctor, pregunta de la parte formal, para hacerlo bien. El contrato tiene un preaviso de treinta días para la "
             "rescisión. ¿Cuándo pensás mandar la nota?"),
        (HG, "Mañana. La está terminando el abogado. Con treinta días de preaviso, el último mes sería julio, ¿no?"),
        (FR, "Si la nota llega mañana, sí: julio completo y el contrato termina el 31 de julio. En agosto ya no se presta "
             "servicio."),
        (HG, "¿Y hay alguna penalidad? El abogado me lo preguntó."),
        (FR, "No. Con el preaviso de treinta días no hay penalidad, es la cláusula de rescisión sin causa. Julio se "
             "factura normal, a principios de mes, como siempre, y ahí termina."),
        (HG, "Bien. Le digo."),
        (HG, "Perfecto. Julio lo queremos completo. Es el mes del inventario y sale la lista de precios nueva, y eso tiene "
             "que salir bien."),
        (FR, "Julio sale completo: las doce piezas y el newsletter número cincuenta y uno, con el inventario del sábado 11 "
             "y la lista de julio. La grilla de julio ya la tenés desde el viernes, Héctor. Te falta aprobarla."),
        (HG, "Recordame qué tiene la grilla de julio, que no la abrí."),
        (FR, "Son doce piezas. Las más importantes: el aviso del inventario, que el sábado 11 el local no atiende al "
             "público; la lista de precios de julio en LinkedIn y en el newsletter; la segunda fecha de la "
             "capacitación de gas; y dos posts de la línea de invierno de plomería. Y el newsletter cincuenta y uno, "
             "con el inventario y la lista."),
        (MQO, "La lista de julio la tengo recién el 6. Los proveedores mandan los aumentos la primera semana."),
        (FR, "No hay problema. El newsletter sale cuando tengas la lista, antes del inventario. Si la lista se atrasa, "
             "corremos la pieza y el newsletter un día."),
        (HG, "Bien. Y Facundo, el número cincuenta y uno que salga bien, que es el último que hacemos juntos."),
        (FR, "Va a salir bien. Lo hace Ignacio, como el cincuenta."),
        (HG, "La apruebo hoy. Tenía el tema del directorio en la cabeza."),
        (VP, "Y otra cosa para que quede claro: los accesos. Nosotros tenemos acceso de administración a la página de "
             "LinkedIn y a Instagram. A fin de julio les devolvemos todo: les pasamos los accesos, sacamos los nuestros y "
             "les mandamos los archivos abiertos de todo lo que hicimos este año."),
        (HG, "Eso me lo había preguntado Diego. Gracias, Valeria."),
        (VP, "Facu, encargate vos de la lista: accesos, plantillas, banco de fotos de producto y la guía para Marta."),
        (FR, "Hecho. Héctor, ¿a quién se lo mando? ¿A vos o a Diego?"),
        (HG, "A mí, con copia a Diego y a Marta."),
        (FR, "Perfecto."),
        (HG, "Una última cosa, que me da un poco de vergüenza preguntar: los de Calden quieren hacer en septiembre una "
             "capacitación de la línea brushless en el local, para los clientes. Si eso pasa, ¿les podría pedir una pieza "
             "suelta, pagándola aparte?"),
        (VP, "Por supuesto. Las piezas sueltas tienen precio de lista, te lo mando. Y si es con Calden, quizás lo paga la "
             "marca."),
        (HG, "Eso estaría bueno. Lo hablo con ellos."),
        (VP, "Héctor, de verdad, gracias por avisar así. Fueron cuatro años muy buenos. Arrancamos con el newsletter número "
             "uno, en mayo de 2022, ¿te acordás? Lo hicimos en una semana."),
        (HG, "Me acuerdo. Y el primero tenía un error en el teléfono de la sucursal."),
        (FR, "Eso no lo sabía."),
        (HG, "No se dio cuenta nadie. Bueno, nadie menos el dueño."),
        (VP, "Ahí está. Si a fin de año cambia el presupuesto, acá estamos."),
        (HG, "Lo sé. Gracias a los dos. Mañana les llega la nota."),
        (FR, "Gracias, Héctor. Marta, cualquier cosa me escribís."),
        (MQO, "Gracias. Chau."),
    ]
    return _mk(
        "MEET-09", "Ombú - abono segundo semestre", at("2026-06-24", "10:00"), FACU,
        [FR, VP, HG, MQO], turns,
        summary=("Héctor Gaitán, con Marta Quiroga, les anticipó a Facundo Romero y Valeria Ponce que Ferretería Ombú da de "
                 "baja el contrato de abono: el directorio recortó los gastos de comercialización del segundo semestre por "
                 "la caída de ventas. Aclaró que la decisión es por presupuesto y no por el trabajo. Valeria ofreció un "
                 "formato más chico y Héctor dijo que el directorio no aprueba servicios externos hasta fin de año. La nota "
                 "formal llega el 25 de junio; con los treinta días de preaviso del contrato, el último mes es julio, que "
                 "sale completo (doce piezas y el newsletter número 51). A fin de julio la agencia devuelve los accesos y "
                 "entrega los archivos abiertos y una guía para que Marta siga con el newsletter."),
        details=[
            ("Motivo de la baja", "El directorio de Ombú recortó para el segundo semestre los gastos de comercialización "
             "que no son vendedores ni folletería de mostrador.", "Sí. Les voy a ser directo"),
            ("Alternativa ofrecida", "Valeria Ponce ofreció un formato reducido (solo newsletter o newsletter y LinkedIn). "
             "El directorio no aprueba servicios externos de marketing hasta fin de año.", "Héctor, antes de cerrarlo"),
            ("Preaviso y último mes", "La nota formal llega el 25 de junio. Con los treinta días de preaviso, el contrato "
             "termina el 31 de julio y en agosto no se presta servicio.", "Héctor, pregunta de la parte formal"),
            ("Julio", "Julio sale completo: doce piezas y el newsletter 51 con el inventario del sábado 11 y la lista de "
             "precios de julio. Héctor aprueba hoy la grilla.", "Julio sale completo"),
            ("Traspaso", "A fin de julio la agencia devuelve los accesos de LinkedIn e Instagram y manda los archivos "
             "abiertos, el banco de fotos y una guía para el newsletter.", "Y otra cosa para que quede claro"),
        ],
        steps=[
            (HG, "Enviar la nota formal de rescisión el 25 de junio y aprobar hoy la grilla de julio."),
            (FR, "Preparar la lista de traspaso: accesos, plantillas abiertas, banco de fotos y guía del newsletter."),
            (FR, "Enviar el traspaso a fin de julio a Héctor Gaitán con copia a Diego Montes y Marta Quiroga."),
            (VP, "Enviar a Héctor Gaitán el precio de lista de una pieza suelta para la capacitación de Calden."),
            (FR, "Avisar a administración que el abono de Ombú termina el 31 de julio."),
        ],
        client="R4")


# =================================================================== MEET-10 · profitability review (internal)
def meet_10():
    """MEET-10 · Wednesday 8/7/2026 16:00 · internal: Carolina's review of the first half of 2026 by client. Maleva (44,0%;
    38,7% with the cost of collecting it) and Ombú (42,1%) are below the 45% target. Lácteos is negative because of the
    three fixed freelancers and the 2 extra reels a month accepted in February (H11): to be analysed apart with Agustina.
    Cuesta Alta and Ribera are distorted by campaign hours (P-26-02, P-26-03). Numbers: see the module docstring."""
    turns = [
        (VP, "Hola, Caro. ¿Me escuchás? Estoy en casa, el chico tenía fiebre."),
        (CM, "Te escucho. ¿Está bien?"),
        (VP, "Sí, es un resfrío. Bueno, contame. Me mandaste la planilla anoche pero no la abrí, perdón. Prefiero que me la "
             "cuentes."),
        (CM, "Mejor, porque tiene varias pestañas y hay cosas que hay que explicar. Comparto pantalla. Es la rentabilidad "
             "por cliente del primer semestre, de enero a junio. ¿Se ve?"),
        (VP, "Se ve. Agrandala un poco."),
        (CM, "Ahí va. Te explico cómo la armé, así sabés qué estás mirando. Para cada cliente pongo lo que facturamos de "
             "abono de enero a junio, neto de IVA y descontando las notas de crédito. Del otro lado, las horas que cargó "
             "cada uno en la planilla de horas, multiplicadas por lo que nos cuesta la hora de esa persona ese mes: sueldo "
             "bruto más cargas sociales, dividido las horas que cargó. Junio incluye el aguinaldo, por eso junio pesa más."),
        (VP, "Bien. ¿Y las horas de Tomás y mías?"),
        (CM, "Ustedes no tienen sueldo, así que la planilla los mostraría gratis, y no son gratis. Les puse un valor de "
             "referencia a la hora de cada uno. La tuya sale bastante más cara que la de Tomás, porque vos cargás muy pocas "
             "horas de cliente y él carga muchas. Ciento setenta mil la hora tuya, setenta y dos la de Tomás."),
        (VP, "Ciento setenta mil la hora. Qué cara que soy."),
        (CM, "Sos cara cuando estás en un cliente en vez de estar vendiendo. Esa es la idea."),
        (VP, "Me parece bien. ¿Y los freelancers?"),
        (CM, "Las facturas de los freelancers que vienen imputadas a un cliente, fuera de los proyectos, se las resto a ese "
             "cliente. Este semestre eso es solo Lácteos. Lo que sale de ahí es el margen de contribución: lo que deja cada "
             "abono para pagar la estructura, el alquiler, el software, mis horas, las de Lucho, y la ganancia. El objetivo "
             "que pusimos en diciembre, con el presupuesto, es cuarenta y cinco por ciento por abono."),
        (VP, "Cuarenta y cinco. Sí. Dale."),
        (VP, "Una pregunta antes de que sigas. ¿Por qué no usaste el tarifario para las horas? Tenemos el valor de la "
             "hora de diseño senior, de junior, de dirección de arte."),
        (CM, "Porque el tarifario es lo que cobramos, no lo que nos cuesta. Los abonos los cotizamos con esos valores, "
             "así que con el tarifario todos me darían más o menos lo mismo. Lo que quiero ver es cuánto nos cuesta de "
             "verdad cada cliente: los sueldos que pagamos por las horas que le dedicamos."),
        (VP, "Tiene sentido. ¿Y las horas internas? Las reuniones de equipo, las propuestas."),
        (CM, "Esas no se las cargo a nadie. Van a la estructura. Por eso el objetivo es cuarenta y cinco y no veinte."),
        (CM, "Arranco por los tres grandes, porque ahí hay que leer con cuidado. Cuesta Alta da diecisiete por ciento y "
             "Ribera diecisiete y medio."),
        (VP, "¿Diecisiete? ¿Ribera?"),
        (CM, "No te asustes. Es la planilla de horas. Los chicos cargan por cliente, no por proyecto. Entonces las horas de "
             "la Vendimia de Cuesta Alta y las del lanzamiento de Ribera Sur están mezcladas con las del abono, pero la "
             "facturación de los proyectos no está en esta columna. Mirá Ribera mes a mes: enero, ciento cincuenta y cuatro "
             "horas; marzo, abril y mayo, más de trescientas treinta. Eso es Ribera Sur."),
        (VP, "Claro. Y Cuesta Alta en febrero y marzo, la Vendimia."),
        (CM, "Exacto. Esos dos los veo con el cierre de cada proyecto, en la pestaña de costos de cada uno, sumando lo que "
             "facturamos del proyecto. Ahí van a dar bien, o eso espero. Lo que sí te pido es que a partir de julio carguen "
             "las horas de proyecto con el código del proyecto. Si no, esta planilla nunca va a servir para los grandes."),
        (VP, "Tenés razón. Lo digo en la reunión del lunes. ¿Y Lácteos?"),
        (CM, "Lácteos es el problema de verdad, y no es de la planilla. Facturamos setenta y cinco millones setecientos "
             "cuarenta mil de abono en el semestre. Las horas son mil quinientas setenta y cinco, cuarenta y cinco "
             "millones de costo con las de ustedes. Y los tres freelancers fijos, Paula, Diego y Leandro, treinta y siete "
             "millones. Da negativo: menos ocho y medio por ciento."),
        (VP, "Negativo. Pará. ¿Los freelancers no estaban en el precio cuando renovamos el contrato?"),
        (CM, "Estaban, con seis reels por mes. Pero desde marzo hacemos ocho. Lo vi en las grillas: dos reels adicionales "
             "por mes, marcados como adicionales, y ninguna factura de adicionales."),
        (VP, "¿Cómo ocho? ¿Quién dijo ocho?"),
        (CM, "Por lo que encontré, en febrero Gabriela le pidió a Agus sumar dos reels por mes sin tocar el fee, y Agus le "
             "dijo que sí. Es la serie «30 segundos». Hay un mail del 24 de febrero, con Juli en copia. A mí nadie me "
             "avisó, y creo que a vos tampoco."),
        (VP, "No, a mí no. Bueno. No lo quiero resolver acá sin hablar con ella. Agus seguro lo hizo para cuidar la cuenta, "
             "que es lo que le pedimos siempre. Pero dos reels por mes son más de un millón de pesos por mes al precio de "
             "lista."),
        (CM, "Un millón cien, con el tarifario de este año. En cuatro meses, cuatro millones cuatrocientos que regalamos."),
        (VP, "Lácteos lo analizamos aparte, con Agus. Armame una hoja solo de Lácteos con los reels, los freelancers y las "
             "horas, y la vemos con ella la semana que viene. Y en julio entra el ajuste semestral de Lácteos, que ayuda."),
        (CM, "Trece por ciento, ya facturado en la de julio. Pasa de doce millones seiscientos a catorce millones "
             "trescientos. Ayuda, pero no lo arregla."),
        (VP, "Ya sé. Sigamos. Los chicos."),
        (CM, "Los cinco abonos que no tuvieron proyectos ni freelancers en el semestre: Sonrisa, Lupular, Puentes Verdes, "
             "Maleva y Ombú. Estos son los que se pueden comparar limpio. Te los ordeno de mayor a menor."),
        (CM, "Sonrisa, cuarenta y seis coma uno. Puentes Verdes, cuarenta y cinco coma tres, y eso que es tarifa social. "
             "Lupular, cuarenta y cinco justo, en la raya. Maleva, cuarenta y cuatro. Y Ombú, cuarenta y dos coma uno."),
        (VP, "¿Puentes Verdes cumple? Con la tarifa social pensé que iba a estar abajo de todo."),
        (CM, "Cumple porque le dedicamos pocas horas: doscientas treinta y cuatro y media en el semestre, menos de "
             "cuarenta por mes. Facundo lo tiene muy ordenado, ocho piezas y listo. Lo que sí: paga veintidós días "
             "tarde en promedio, porque los pagos los aprueba el consejo una vez por mes. Hoy nos debe la de junio."),
        (VP, "Eso no me preocupa. La fundación paga siempre, aunque tarde."),
        (CM, "Paga siempre. Y Sonrisa paga el día del vencimiento, todos los meses. Es el cliente que cualquier "
             "agencia quiere."),
        (VP, "Ombú, el más bajo. Justo el que se va."),
        (CM, "Justo. Y lo llamativo es que Ombú es el que más paga de los chicos: treinta y cuatro millones seiscientos "
             "cincuenta mil en el semestre. Pero son seiscientas noventa y tres horas y media, casi ciento quince por mes, "
             "y es el abono donde más horas ponen ustedes dos. Vos nueve horas y media, Tomás veinte. Son tres millones de "
             "costo solo de ustedes. El costo total me da veinte millones cincuenta mil."),
        (VP, "Las reuniones con Héctor. Siempre quería que estuviera yo, y Tomás le escribía los editoriales del newsletter."),
        (CM, "Eso. Si no le pongo valor a las horas de ustedes, Ombú da arriba de cincuenta. Con las horas de ustedes, "
             "cuarenta y dos."),
        (VP, "O sea que Ombú era rentable para la agencia y caro para nosotros dos."),
        (CM, "Algo así. Ahora, se va el 31 de julio, así que más que corregirlo hay que ver qué hacemos con las horas que "
             "libera."),
        (VP, "¿Cuánta gente está en Ombú?"),
        (CM, "De todo el equipo, un poco cada uno. Facundo es el que más, unas veintitrés horas por mes. Después Santiago, "
             "Rocío, Camila, Lucía, Flor, Ignacio y Nico, entre diez y doce horas por mes cada uno. Bruno, unas seis. Son "
             "ciento quince horas por mes repartidas. No hay nadie que quede sin trabajo."),
        (VP, "Y en julio y agosto tenemos la campaña del Día del Niño de Lácteos y lo de Kunan. Eso se come las horas."),
        (CM, "Se come las horas de agosto, sí. El problema es septiembre en adelante. Lo que perdemos de margen con Ombú "
             "son unos dos millones seiscientos por mes, con el abono de julio. Los sueldos no bajan."),
        (VP, "Por eso hay que vender. Juli está armando dos propuestas que salen este mes. Seguí: Maleva."),
        (CM, "Maleva es otra historia. En horas da cuarenta y cuatro, uno por debajo del objetivo. Veinticuatro millones "
             "ochocientos ochenta y cinco mil de abono, cuatrocientas noventa y siete horas, trece millones novecientos "
             "treinta de costo. Si fuera por eso, no te lo marcaría. El problema es lo que nos cuesta cobrarle."),
        (VP, "Los pagos en dos partes."),
        (CM, "Los pagos en dos partes, tarde, y dos veces con link de Mercado Pago. Te muestro. Para cada factura del "
             "semestre calculé los días entre el vencimiento y el día que cobramos. Si todavía no cobramos, hasta hoy. En "
             "promedio, Maleva nos paga cincuenta y un días después del vencimiento. Ombú, quince. Sonrisa, al día."),
        (VP, "Cincuenta y un días."),
        (CM, "Con la inflación del semestre, que dio uno coma noventa y cinco por ciento por mes en promedio, esos días son "
             "plata. Me da ochocientos veinte mil pesos perdidos solo por cobrar tarde. Y en abril pagó febrero y marzo con "
             "link de Mercado Pago, con la tarjeta personal de Martina. La comisión del link nos costó quinientos quince mil "
             "pesos."),
        (VP, "Quinientos quince mil de comisión. ¿Por qué aceptamos el link?"),
        (CM, "Porque era eso o no cobrar. Facundo me dijo que Martina le pidió el link porque la cuenta de la empresa estaba "
             "en rojo. Sumando todo, Maleva baja de cuarenta y cuatro a treinta y ocho coma siete. Es el único que se mueve "
             "tanto con la cobranza. Ombú baja a cuarenta y uno, los demás casi no se mueven."),
        (VP, "¿Y hoy cuánto nos debe?"),
        (CM, "Siete millones setecientos ochenta mil. La segunda mitad de mayo y junio entero. Abril lo terminó de pagar el "
             "viernes 3. La de julio salió el 2 y vence el domingo 12."),
        (VP, "O sea que siempre estamos financiando dos meses."),
        (CM, "Dos meses, con un abono de cuatro millones y medio más IVA. Y en septiembre del año pasado ya hicimos la "
             "reunión con ella por lo mismo y acordamos los pagos en dos partes. Sigue pagando en dos "
             "partes, pero cada vez más tarde."),
        (VP, "Me acuerdo. Facundo la quiere mucho a Martina, y yo también. Pero así no."),
        (VP, "¿Vos sabés cómo le está yendo a Maleva? El año pasado Facundo me decía que la tienda online vendía bien."),
        (CM, "Por lo que veo en los pagos, le cuesta. Paga cuando le entra la plata de las ventas, por eso las dos "
             "partes. Y en abril pagó con su tarjeta personal. Eso me hace pensar que la cuenta de la empresa está "
             "justa."),
        (VP, "Pobre Martina. Bueno, no es nuestro problema resolverle la caja, pero sí es nuestro problema no "
             "financiarla."),
        (CM, "Te propongo tres cosas, y vos decidís. Una: desde agosto, el pago es por transferencia a la cuenta de la "
             "agencia. Si quiere pagar con link, la comisión la paga ella, y se lo facturamos. Dos: aplicar los intereses "
             "por mora que dice el contrato. Nunca los cobramos. Tres: si la de junio no está paga a fin de mes, hablar de "
             "pausar el abono."),
        (VP, "La uno, sí. La dos, la dejaría como amenaza, no la aplicaría todavía. La tres es fuerte. Prefiero que antes la "
             "llamemos con Facundo y le digamos los números: que no es un enojo, que nos está costando plata."),
        (CM, "Me parece bien. ¿Le mando yo la nota de lo del link?"),
        (VP, "Que salga de Facundo con copia a vos. Es su cliente. Y que diga lo de la transferencia, nada de intereses."),
        (CM, "Okey. Una cosa más de Maleva, para que la tengas en cuenta: los pagos de junio vinieron de la cuenta de la "
             "empresa, pero los links de abril los pagó con su tarjeta personal. Si un día hay que reclamar, la deuda es "
             "de la SRL, no de ella."),
        (VP, "Bien. Ojalá no lleguemos a eso. Bueno, ¿qué más hay en la planilla?"),
        (CM, "Lo de julio, que es lo que me preocupa para el segundo semestre. En julio los sueldos suben seis y medio por "
             "ciento por la paritaria, y los abonos ajustaron por IPC cinco coma nueve. Si no hacemos nada, todos los "
             "márgenes bajan medio punto. Sonrisa y Puentes Verdes aguantan. Lupular queda abajo del cuarenta y cinco."),
        (VP, "Medio punto no me preocupa. Me preocupa más que la gente cargue bien las horas. Si las horas están mal, todo "
             "esto está mal."),
        (CM, "Las horas de los chicos están razonables. Las que no sé si están bien son las tuyas. Cargaste ciento "
             "veintitrés horas en seis meses. ¿Es eso?"),
        (VP, "Es lo que cargué. Seguro trabajé más, pero mucho es venta y no lo cargo a ningún cliente."),
        (CM, "Está bien, la venta tiene que ir a interno. Pero si estuviste en reuniones de Ombú y no las cargaste, Ombú "
             "estaría todavía peor. Lo dejo como está."),
        (VP, "Dejalo como está. Ahora, Caro, ¿por qué cuarenta y cinco? Lo pusimos en diciembre casi de memoria."),
        (CM, "No tan de memoria. Lo calculé con el presupuesto: la estructura, el alquiler, el software, los honorarios, "
             "Ingresos Brutos, mis horas y las de Lucho, y las horas internas del equipo, que son casi el quince por "
             "ciento del total, se comen unos veinticinco puntos de la facturación. Si cada abono deja cuarenta y cinco, "
             "quedan veinte de ganancia antes de impuestos. Con cuarenta, quedan quince."),
        (VP, "Entonces abajo de cuarenta ya es un problema. Maleva está ahí, con la cobranza."),
        (CM, "Exacto. Y Lácteos, que es más de un cuarto de lo que facturamos de abonos, con margen negativo, se come lo que dejan los chicos. Por "
             "eso te digo que Lácteos es lo más importante de la planilla, aunque hoy hablamos de Maleva y de Ombú."),
        (VP, "Lo sé. Lo hablamos con Agus el martes. Mandame la hoja de Lácteos antes, así la leo."),
        (CM, "Te la mando el viernes."),
        (VP, "Caro, y en general, ¿cómo estamos? Sacando a Lácteos."),
        (CM, "Sacando a Lácteos, bien. Los abonos chicos están cerca del objetivo, los proyectos del semestre se "
             "facturaron en término y Kunan pagó el anticipo. El segundo semestre arranca con el Día del Niño, el "
             "saldo de Kunan en septiembre y los proyectos que cierre Juli. Lo que me preocupa es la combinación: "
             "perdemos Ombú, Maleva paga cada vez más tarde y Lácteos no deja margen. Si las tres cosas siguen así, a "
             "fin de año lo vamos a sentir."),
        (VP, "Lo sé. Por eso quería esta reunión."),
        (VP, "Bien. Resumamos, así lo anoto: Maleva y Ombú abajo del objetivo. Ombú se va, no se corrige, pero cuidamos las "
             "horas que libera. Maleva: nota de Facundo por la transferencia y llamada con Martina. Lácteos aparte con Agus. "
             "Cuesta Alta y Ribera, con el cierre de los proyectos. Y que desde julio carguen las horas de proyecto con "
             "código."),
        (CM, "Y las horas de ustedes dos, por favor, cárguenlas todas."),
        (VP, "Y las horas de nosotros dos. Le digo a Tomás. Gracias, Caro. Está muy bien hecha la planilla."),
        (CM, "Gracias. Me llevó dos noches. Que se mejore el nene."),
        (VP, "Gracias. Chau."),
    ]
    return _mk(
        "MEET-10", "Rentabilidad por cliente - primer semestre", at("2026-07-08", "16:00"), VALE,
        [VP, CM], turns,
        summary=("Valeria Ponce y Carolina Méndez revisaron la rentabilidad por cliente del primer semestre de 2026, sobre "
                 "la facturación de abonos y las horas cargadas a costo real, con un valor de referencia para las horas de "
                 "los socios y un objetivo del 45% de margen de contribución por abono. Maleva y Ombú quedaron por debajo "
                 "del objetivo: Ombú da 42,1%, por las horas de los socios, y Maleva 44,0%, que baja a 38,7% al sumar lo que "
                 "cuesta cobrarle (51 días de atraso promedio, comisiones de Mercado Pago por 515 mil pesos y 820 mil "
                 "pesos de inflación por el atraso). Sonrisa (46,1%), Puentes Verdes (45,3%) y Lupular (45,0%) cumplen. "
                 "Lácteos da negativo (−8,5%) por los tres freelancers fijos y los dos reels por mes que se suman sin "
                 "cobrar desde marzo; se analiza aparte con Agustina. Cuesta Alta y Ribera están distorsionados por las "
                 "horas de sus campañas y se revisan con el cierre de cada proyecto."),
        details=[
            ("Cómo se calculó", "Abono facturado de enero a junio, neto de IVA y de notas de crédito, contra las horas de la "
             "planilla al costo real de cada persona (sueldo más cargas, con aguinaldo) y un valor de referencia para las "
             "horas de los socios. Objetivo: 45%.", "Ahí va. Te explico cómo la armé"),
            ("Cuesta Alta y Ribera", "Dan 17,0% y 17,5% porque las horas de la Vendimia y de Ribera Sur están cargadas "
             "al cliente y la facturación de los proyectos no. Se revisan con el cierre de cada proyecto.",
             "No te asustes. Es la planilla de horas"),
            ("Lácteos", "Abono de 75,74 millones contra 45 millones de horas y 37 millones de freelancers fijos: −8,5%. "
             "Desde marzo se hacen ocho reels por mes en lugar de seis, sin facturar los adicionales.",
             "Lácteos es el problema de verdad"),
            ("Abonos chicos", "Sonrisa 46,1%, Puentes Verdes 45,3%, Lupular 45,0%, Maleva 44,0% y Ombú 42,1%.",
             "Sonrisa, cuarenta y seis coma uno"),
            ("Ombú", "Facturó 34,65 millones en 693,5 horas; las horas de los socios (9,5 de Valeria y 20 de Tomás) "
             "explican que quede por debajo del objetivo. Se va el 31 de julio y libera unas 115 horas por mes.",
             "Justo. Y lo llamativo es que Ombú"),
            ("Maleva y la cobranza", "Paga en promedio 51 días después del vencimiento; con las comisiones del link y la "
             "inflación por el atraso, el margen baja a 38,7%. Hoy debe 7,78 millones (mitad de mayo y junio).",
             "Con la inflación del semestre"),
            ("Segundo semestre", "En julio los sueldos suben 6,5% y los abonos 5,9%; los márgenes bajan medio punto.",
             "Lo de julio, que es lo que me preocupa"),
        ],
        steps=[
            (CM, "Enviar el viernes a Valeria Ponce una hoja de análisis solo de Lácteos (reels, freelancers y horas)."),
            (VP, "Revisar con Agustina Paz el abono de Lácteos y los dos reels por mes sin facturar."),
            (FR, "Enviar a Martina Quiroga la nota: desde agosto, pago por transferencia; el link, con la comisión a su "
                 "cargo."),
            (VP, "Llamar con Facundo Romero a Martina Quiroga para mostrarle los números de la cobranza."),
            (VP, "Pedir en la reunión del lunes que las horas de proyecto se carguen con el código del proyecto."),
            (CM, "Revisar Cuesta Alta y Ribera con el cierre de cada proyecto, en la pestaña de costos."),
        ])


# =================================================================== MEET-11 · Kunan Tech, project close (H22)
def meet_11():
    """MEET-11 · Wednesday 30/9/2026 11:00 · close of the app launch (P-26-08, 29.400.000; delivery note 0011/2026 signed on
    15/9; balance invoice FA 1470 of 16/9). Bruno Salvatierra warns that the balance will be paid late: they are closing an
    investment round. On 28/10 he asks to wait until January (CORREO-H22) and recalls this call."""
    turns = [
        (JS, "Hola, buen día. ¿Me escuchan desde Córdoba?"),
        (SAR, "Hola, Julieta. Sí, perfecto. Estoy en la sala chica con Bruno. Ezequiel entra en un ratito, está en otra "
              "llamada."),
        (BS, "Buen día."),
        (VP, "Hola a todos. Valeria. Sofía, por fin nos vemos las caras, aunque sea por acá."),
        (SAR, "¡Valeria! Sí, Juli me habla mucho de vos. Gracias por venir a la reunión de cierre."),
        (VP, "Quería estar. Fue un proyecto muy lindo para nosotros. El primero de una app, y con un equipo como el de "
             "ustedes, que sabe lo que quiere."),
        (JS, "Bueno, la idea de hoy es cerrar bien: ver cómo arrancó el lanzamiento, repasar que tengan todos los archivos y "
             "que no quede nada colgado, y charlar un poco de lo que viene. Sofía, ¿arrancás vos con los números?"),
        (SAR, "Sí. Comparto. Lanzamos en las tiendas el martes 8, como estaba previsto, que ya es un milagro en una app. Al "
              "lunes 28 llevamos nueve mil cuatrocientas descargas. La meta era veinticinco mil en noventa días, así que "
              "vamos bien, un poco arriba de la curva que habíamos proyectado."),
        (JS, "Muy bien."),
        (SAR, "Lo que más nos importa es lo segundo: cuántos cobran de verdad. De los que se registraron hasta el 15, el "
              "treinta y siete por ciento ya hizo al menos un cobro. La meta es cuarenta por ciento en los primeros treinta "
              "días, y todavía no se cumplieron los treinta días para la mayoría. Así que creemos que llegamos."),
        (VP, "¿Y los comercios de Kunan Cobros?"),
        (SAR, "Doscientos treinta de los mil ochocientos veinte. Ahí estamos más flojos: la meta es el treinta por ciento "
              "antes de fin de año. Pero la campaña dirigida a ellos arranca recién la semana que viene, con el mailing y "
              "las piezas para el local."),
        (JS, "Las piezas para el local están en la carpeta de entrega, en la subcarpeta «Comercios». Son las cuatro piezas "
             "para mostrador y el sticker del QR."),
        (SAR, "Sí, las vi. El sticker quedó muy lindo. Ya mandamos a imprimir dos mil."),
        (VP, "¿Y qué funcionó mejor en la campaña?"),
        (SAR, "Lejos, los reels con los usuarios de la beta. El de la almacenera de Alta Córdoba lo vieron más de "
              "trescientas mil personas, y nosotros no le pusimos un peso de pauta. Lo compartieron los mismos "
              "comerciantes. El de la kinesióloga también anduvo muy bien."),
        (JS, "Eso fue la media jornada de fotos que casi sacamos en la versión dos. Me alegra que haya quedado."),
        (BS, "Fue la discusión de los treinta millones. Me acuerdo."),
        (SAR, "Fue la mejor decisión. Bueno, en las tiendas tenemos cuatro coma seis de puntaje. Los comentarios hablan "
              "mucho de lo fácil que es apartar el monotributo. Nadie habla de la estética, que en una app es buena señal."),
        (VP, "Es la mejor señal."),
        (SAR, "Y un aprendizaje para la próxima: la tienda de Apple nos rechazó las primeras capturas. En una se veía "
              "el monto del monotributo apartado y lo interpretaron como una promesa financiera. Tuvimos que poner un "
              "número genérico y volver a mandar. Perdimos tres días."),
        (JS, "Me acuerdo del susto. Rocío rehízo las capturas un domingo."),
        (VP, "No lo sabía. Gracias por contarlo, Sofía, lo sumamos a nuestra lista de control para apps."),
        (SAR, "La de Google las aprobó en un día. Así que ojo con Apple."),
        (VP, "¿Y la prensa? Vi que salieron en un diario de Córdoba."),
        (SAR, "Salimos en dos diarios de Córdoba y en una radio de Rosario. Eso lo movió Agustín con su gente, pero "
              "usaron las fotos de la campaña. Agustín te manda saludos, Juli; hoy está en Mendoza con los comercios."),
        (JS, "Saludalo. Fue el que más nos ayudó con la beta."),
        (JS, "Repasemos la entrega, así cerramos. Según el remito que firmaste el 15, Sofía, entregamos la marca con su "
             "manual, el sistema visual de la app, la campaña de lanzamiento y la papelería impresa para el equipo "
             "comercial. El kit de la app quedó en el espacio de diseño de ustedes, ¿lo tienen todo?"),
        (SAR, "Lo tenemos. El equipo de producto ya está usando los componentes. Lo único: para la versión uno punto uno, "
              "que sale a fin de octubre, necesitamos dos capturas nuevas para las fichas de las tiendas, porque cambia la "
              "pantalla de inicio. ¿Eso lo pueden hacer ustedes o lo hacemos nosotros con las plantillas?"),
        (JS, "Con las plantillas lo pueden hacer, pero si quieren se las hacemos nosotros. Son dos capturas."),
        (VP, "Dos capturas, sí, las hacemos. Si después aparece algo más grande, lo presupuestamos, ¿está bien?"),
        (SAR, "Perfecto. Es justo."),
        (SAR, "Otra cosa que me preguntó el equipo: el modo oscuro. Los componentes no tienen versión oscura. ¿Eso "
              "estaba en la propuesta?"),
        (JS, "No estaba. Lo hablamos en junio y quedó para una segunda etapa, porque había que llegar al 8 de "
             "septiembre. Si lo quieren para el año que viene, lo cotizamos junto con lo que venga."),
        (SAR, "Sí, me acuerdo. Lo dejo anotado para 2027."),
        (JS, "Y para nuestro portfolio: ¿podemos publicar el caso? La marca, la app y la campaña. Lo armaríamos para "
             "fin de año."),
        (SAR, "Por mí sí, pero lo tiene que aprobar Bruno, por la confidencialidad."),
        (BS, "Después de que anunciemos la ronda, sí. Antes no, por favor. Los inversores son muy cuidadosos con lo "
             "que sale."),
        (JS, "Perfecto. Esperamos el anuncio."),
        (EZ, "Hola, perdón, perdón. Ezequiel. ¿Llego tarde a todo?"),
        (JS, "Hola, Ezequiel. Llegás justo. Sofía nos contó los números del lanzamiento."),
        (EZ, "Son buenos, ¿no? Estamos contentos. Quiero decirles algo antes de que me vuelva a escapar: la marca la elogió "
             "el fondo con el que estamos hablando. Nos dijeron que parece una app de un equipo mucho más grande."),
        (VP, "Eso es lo más lindo que nos pueden decir. Gracias, Ezequiel."),
        (EZ, "Y quiero seguir. En 2027 vamos a AMBA, y ahí sí vamos a necesitar pauta en serio y alguien que nos lleve las "
             "redes todo el año. Juli, ¿podemos hablarlo?"),
        (VP, "¿AMBA cuándo, Ezequiel?"),
        (EZ, "La idea es marzo o abril. Primero terminamos de consolidar Córdoba, Rosario y Mendoza. En AMBA hay mucha "
             "más competencia y vamos a necesitar otra escala de pauta. Y alguien en Buenos Aires que entienda al "
             "comerciante de barrio de acá, que no es igual al de Córdoba."),
        (VP, "No es igual. Acá el almacenero ya tiene tres QR pegados en el mostrador."),
        (EZ, "Exacto. Por eso queremos a alguien que lo conozca."),
        (JS, "Por supuesto. Les puedo armar una propuesta de abono de redes con pauta para el lanzamiento en AMBA. Si "
             "quieren, se la mando a mediados de octubre."),
        (BS, "Pará, pará. Antes de que armen nada, les quiero decir algo, para que no les caiga de sorpresa."),
        (EZ, "Sí, decilo, Bruno."),
        (BS, "Estamos cerrando una ronda de inversión. Es buena noticia, pero mientras tanto el directorio decidió cuidar "
             "la caja: hasta tener la ronda firmada, solo pagamos sueldos, impuestos y los proveedores críticos de la "
             "plataforma. Todo lo demás se demora."),
        (VP, "Entiendo. ¿Eso incluye nuestra factura del saldo?"),
        (BS, "Sí. La factura del saldo la tengo, la del 16. Está aprobada, el trabajo está recibido y no hay ninguna "
             "discusión. Pero se va a demorar. Prefiero decírtelo ahora, Valeria, y no que se enteren porque no llega la "
             "transferencia."),
        (VP, "Te lo agradezco. ¿De cuánto tiempo estamos hablando?"),
        (BS, "No te puedo dar una fecha hoy. Si la ronda se firma en octubre, pagamos en octubre. Si se estira, puede ser "
             "más. En octubre te escribo con algo más concreto."),
        (VP, "Bruno, te pido una cosa: que sea por escrito cuando tengas la fecha. Nosotros somos una agencia de quince "
             "personas, y diecisiete millones y pico para nosotros es mucho. No es una factura más."),
        (BS, "Lo sé. Por eso lo digo hoy. Lo que necesites para tu contador, lo firmo."),
        (EZ, "Valeria, no se preocupen. La deuda es de Kunan y Kunan paga. Esto es una cuestión de semanas."),
        (VP, "Confío en ustedes, Ezequiel. Igual Carolina les va a seguir escribiendo por la factura, porque es su trabajo, "
             "no lo tomen a mal."),
        (BS, "Para nada. Que me escriba a mí."),
        (JS, "Entonces la propuesta de AMBA la dejamos para después de la ronda."),
        (BS, "Mejor. Cualquier cosa nueva, después de la ronda. No quiero comprometer más plata de la que puedo pagar."),
        (EZ, "Pero la queremos, Juli. No te olvides de nosotros."),
        (JS, "No me olvido. Te escribo en diciembre."),
        (SAR, "Juli, una última cosa práctica: ¿quién nos manda las capturas? ¿Rocío?"),
        (JS, "Rocío, sí. Mandale la pantalla nueva cuando la tengan cerrada y en dos días las tenés."),
        (SAR, "Genial. Gracias a las dos. De verdad, fue muy fácil trabajar con ustedes."),
        (VP, "Gracias a ustedes. Y suerte con la ronda. En serio."),
        (EZ, "Gracias. Un abrazo a todo el equipo."),
        (BS, "Gracias. Hablamos en octubre."),
        (JS, "Chau, gracias."),
    ]
    return _mk(
        "MEET-11", "Kunan x Brote Sur - cierre lanzamiento app", at("2026-09-30", "11:00"), JULI,
        [JS, VP, BS, SAR, EZ], turns,
        summary=("Julieta Sosa y Valeria Ponce hicieron con Sofía Arguello, Bruno Salvatierra y Ezequiel Barros la reunión "
                 "de cierre del lanzamiento de la app de Kunan Tech. La app salió en las tiendas el 8 de septiembre: al 28 "
                 "llevaba 9.400 descargas, el 37% de los registrados ya había cobrado y 230 de los 1.820 comercios de Kunan "
                 "Cobros la usaban. Se repasó la entrega del remito del 15 de septiembre; la agencia hará sin cargo dos "
                 "capturas nuevas para las fichas de las tiendas. Ezequiel pidió hablar de redes y pauta para el "
                 "lanzamiento en AMBA en 2027. Bruno Salvatierra anticipó que, mientras cierran una ronda de inversión, el "
                 "directorio solo paga sueldos, impuestos y proveedores críticos: el pago de la factura del saldo se va a "
                 "demorar, sin fecha por ahora. Reconoció la deuda y se comprometió a dar una fecha por escrito en octubre."),
        details=[
            ("Resultados del lanzamiento", "9.400 descargas al 28 de septiembre (meta: 25.000 en 90 días); 37% de los "
             "registrados ya cobró al menos una vez (meta: 40% en 30 días); 230 de 1.820 comercios de Kunan Cobros.",
             "Sí. Comparto. Lanzamos en las tiendas"),
            ("Entrega", "Marca y manual, sistema visual, campaña y papelería impresa, según el remito del 15 de septiembre. "
             "La agencia hace dos capturas nuevas para la versión 1.1; si surge algo más grande, se presupuesta.",
             "Repasemos la entrega, así cerramos"),
            ("Próximo proyecto", "Ezequiel Barros quiere redes y pauta para el lanzamiento en AMBA en 2027. Se deja para "
             "después de la ronda de inversión.", "Y quiero seguir. En 2027 vamos a AMBA"),
            ("Demora en el pago del saldo", "Bruno Salvatierra anticipó que la factura del saldo, del 16 de septiembre, se "
             "va a pagar tarde: el directorio solo paga sueldos, impuestos y proveedores críticos hasta firmar la ronda. "
             "Reconoce la deuda y dará una fecha por escrito en octubre.", "Estamos cerrando una ronda de inversión"),
        ],
        steps=[
            (BS, "Confirmar por escrito en octubre la fecha de pago de la factura del saldo."),
            (CM, "Seguir el reclamo de la factura del saldo con Bruno Salvatierra."),
            (SAR, "Enviar a Rocío Benítez la pantalla de inicio de la versión 1.1."),
            (JS, "Hacer las dos capturas nuevas para las fichas de las tiendas, sin cargo."),
            (JS, "Retomar en diciembre la propuesta de redes y pauta para AMBA 2027."),
        ],
        client="P9")


# =================================================================== MEET-12 · partners: answer to Grupo Ensamble (H13)
def meet_12():
    """MEET-12 · Wednesday 4/11/2026 19:30 · private, the two partners only. They decide not to sell shares to Grupo
    Ensamble (30% for USD 210.000 = 150.000 + up to 60.000 earn-out; media buying to Ensamble Medios; option on 21% more in
    2028) and to offer a commercial alliance with Ensamble Medios without equity. Valeria answers Ricardo Lamas on 6/11
    (appended to CORREO-H13)."""
    turns = [
        (VP, "¿Ahora sí? Se me había ido el micrófono."),
        (TL, "Ahora sí. Hola. ¿Estás en tu casa?"),
        (VP, "Sí, en el escritorio. Los chicos están con el padre hasta las nueve. Tenemos una hora tranquila."),
        (TL, "Perfecto. Yo estoy en el balcón, así no me escucha nadie. Bueno, decime."),
        (VP, "Ricardo me mandó un WhatsApp la semana pasada. Muy amable, como siempre, pero preguntando si teníamos una "
             "respuesta. Quiere cerrarlo antes de fin de año, porque en marzo arranca el presupuesto de ellos."),
        (TL, "Era cuestión de tiempo. Lo dejamos dormir siete meses."),
        (VP, "Lo dejamos dormir porque no sabíamos qué responder. Pero creo que ya sé. Quiero que lo pensemos en voz alta, "
             "los dos, y si estamos de acuerdo le escribo el viernes."),
        (TL, "Dale. Repasemos la oferta, así no nos olvidamos de nada."),
        (VP, "¿Te acordás del café de marzo? Vos dijiste que no le dirías que no de entrada."),
        (TL, "Me acuerdo. Y que no le mandaría los balances. No se los mandamos y él tampoco insistió. Creo que "
             "entendió que necesitábamos tiempo."),
        (VP, "O estaba esperando a ver cómo nos iba este año."),
        (TL, "También puede ser. Un año malo nos hacía más baratos."),
        (VP, "La tengo abierta. Uno: compran el treinta por ciento de las cuotas por doscientos diez mil dólares. Ciento "
             "cincuenta mil al cierre y hasta sesenta mil de earn-out, atado a lo que facturemos en 2026 y 2027. Dos: "
             "seguimos nosotros al frente, con la marca y el equipo, pero ellos tienen un lugar en la gerencia con voto en "
             "las inversiones grandes. Tres: la compra de medios de nuestros clientes pasa a Ensamble Medios. Cuatro: "
             "opción de comprar un veintiuno por ciento más en 2028."),
        (TL, "Treinta más veintiuno, cincuenta y uno. Lo dije en marzo y lo sigo pensando: el punto cuatro es vender la "
             "agencia en dos cuotas."),
        (VP, "Sí. Y el tres es entregarles a Flor y la relación con los clientes que más pauta hacen."),
        (TL, "Ribera, Cuesta Alta y Lácteos. Este año Ribera solo hizo dieciocho millones de pauta en el lanzamiento de "
             "Ribera Sur."),
        (VP, "Igual, no mezclemos. Lo que te quiero decir es que el número no es malo. "
             "Con el dólar a mil seiscientos veinte, los ciento cincuenta mil son doscientos cuarenta y tres millones de "
             "pesos. Y nos valúan la agencia en setecientos mil dólares, que son más de mil cien millones."),
        (TL, "Es mucha plata. No lo discuto."),
        (VP, "Y pensá que en diez años de agencia nunca tuvimos una oferta así. Cuando arrancamos, en 2016, éramos "
             "vos, yo y una pasante en el living de tu departamento."),
        (TL, "Y la impresora que se trababa. Me acuerdo. Pero justamente: llegamos a quince personas sin socios de "
             "afuera y sin deuda. Lo que armamos lo armamos nosotros."),
        (VP, "Y este año la plata nos vendría bien. Te hago la lista, porque es la parte que me hace dudar. Ombú se fue en "
             "julio, eran seis millones trescientos por mes de abono. Maleva nos debe julio, agosto, septiembre y octubre; "
             "pagó un millón a cuenta y promete el resto en noviembre. Si no llega el plan de pagos, Facundo le pausa las "
             "publicaciones a mediados de mes. Y Kunan nos pidió esperar hasta enero por el saldo, diecisiete millones "
             "setecientos ochenta y siete mil."),
        (TL, "¿Y a Kunan qué le contestamos? Juli me dijo que estaba esperando que lo habláramos."),
        (VP, "Que sí a enero, pero con la nota firmada que reconozca la deuda y la fecha. Juli ya se la pidió. Bruno "
             "es serio; si firma, confío. Y Ezequiel me lo dijo en la reunión de cierre: la deuda es de Kunan y Kunan "
             "paga."),
        (TL, "¿Y Maleva?"),
        (VP, "Maleva me preocupa más. La intimación venció la semana pasada y lo único que llegó es el millón a "
             "cuenta. Martina le dijo a Facundo que en noviembre paga el resto, pero eso ya lo dijo antes."),
        (TL, "¿Cuánto es todo lo vencido?"),
        (VP, "Entre Maleva y Kunan, casi treinta y nueve millones. Más la de noviembre de Maleva, que todavía no venció."),
        (TL, "Es mucho. Pero no es para vender el treinta por ciento. Es para cobrar."),
        (VP, "Eso pensé yo también, cuando lo miré con Caro. Mirá los números del año completo: de enero a octubre "
             "facturamos setecientos treinta y cuatro millones netos. El año pasado, en el mismo período, quinientos "
             "cincuenta y ocho. Es un treinta y dos por ciento más. Con la inflación, que fue un veintiséis, crecimos un "
             "poco en serio."),
        (TL, "Crecimos sin ellos. Y con Northfield, que paga en dólares y al día."),
        (VP, "Northfield es el mejor ejemplo. Lo conseguimos solos. Con Ensamble en la gerencia, ¿hubiéramos tomado un "
             "cliente en dólares que nos pide horas de diseño a las once de la noche por la diferencia horaria?"),
        (TL, "Lo hubiéramos tenido que justificar. Y quizás nos decían que no, porque no es su negocio."),
        (VP, "Exacto. Entonces la pregunta no es si necesitamos la plata. La pregunta es qué queremos ser en cinco años."),
        (TL, "Yo no quiero tener un jefe. Lo digo así, sin vueltas. Ricardo me cae bien, pero un lugar en la gerencia con "
             "voto en las inversiones grandes es un jefe. Si mañana queremos contratar a dos diseñadores, o abrir algo en "
             "Córdoba, o no hacer algo, lo tenemos que consultar."),
        (VP, "Yo tampoco. Y hay algo más que me molesta: el earn-out. Sesenta mil dólares atados a la facturación de 2026 y "
             "2027. Eso nos empuja a facturar como sea, a tomar clientes que no queremos, a no decirle que no a nadie. Ya "
             "vimos este año lo que pasa cuando no decimos que no."),
        (TL, "Y además el earn-out, hecha la cuenta, es difícil de cobrar entero. Si es sobre la facturación en "
             "dólares, con el dólar quieto y la inflación en pesos, facturamos más pesos y casi los mismos dólares. "
             "Los sesenta mil son una zanahoria."),
        (VP, "Esa cuenta no la había hecho. Tenés razón. Y es peor: para llegar, tendríamos que decirle que sí a todo."),
        (TL, "Lo de los reels de Lácteos."),
        (VP, "Lo de Lácteos, y lo de Maleva, que la bancamos dos años pagando tarde. No quiero que un contrato nos obligue "
             "a hacer más de eso."),
        (TL, "¿Y si les decimos que no y compran otra agencia en Buenos Aires? Nos pueden competir por los mismos "
             "clientes."),
        (VP, "Lo pensé. Pueden. Pero la agencia que compren va a tener el problema que tendríamos nosotros: un socio "
             "que decide desde Córdoba. Nuestros clientes nos eligen porque los atendemos nosotros. Lorena me lo dijo "
             "más de una vez."),
        (TL, "Y si compran otra, mejor ser aliados que competidores. Eso suma para la alianza."),
        (TL, "Entonces estamos de acuerdo: no vendemos."),
        (VP, "No vendemos. Ni ahora ni con una opción. Pero no le quiero decir que no y cerrar la puerta. Ensamble tiene "
             "cosas que a nosotros nos sirven."),
        (TL, "Ensamble Medios, sobre todo. Ahí sí hay algo. Cuando Ribera nos pidió vía pública para la costanera, no "
             "teníamos a quién llamar. Y Lácteos compra tele en Córdoba con una central que ni conocemos."),
        (VP, "Por ahí iba. Te leo lo que escribí y lo corregimos juntos. Es una alianza comercial, sin participación "
             "societaria. Cuatro puntos."),
        (TL, "Dale."),
        (VP, "Uno: cuando un cliente nuestro necesite compra de medios fuera de lo digital, tele, radio, vía pública, la "
             "hace Ensamble Medios. La relación con el cliente sigue siendo nuestra, y también el fee de gestión de la "
             "pauta digital que ya hacemos."),
        (TL, "Eso es clave. Que quede escrito que la pauta digital es nuestra. Si no, en un año Flor no tiene trabajo."),
        (VP, "Está escrito así. Dos: derivaciones en los dos sentidos. Los clientes de Ensamble que necesiten creatividad, "
             "contenido o redes en Buenos Aires vienen a Brote Sur. Y nosotros les pasamos los que necesiten planificación "
             "de medios grande."),
        (TL, "¿Tienen clientes en Buenos Aires que necesiten eso?"),
        (VP, "Ricardo me dijo en el almuerzo de marzo que tienen tres o cuatro marcas de Córdoba que venden en Buenos Aires "
             "y no tienen quién les haga contenido acá. Es justo lo que nosotros hacemos."),
        (TL, "Bien. ¿Tres?"),
        (VP, "Tres: por cada derivación que se concrete, el que deriva cobra un porcentaje del fee del primer año. El "
             "número no lo pongo, lo definimos juntos."),
        (TL, "Bien que no pongas el número. Si ponés diez, te piden quince. Pero pensemos cuánto aceptaríamos nosotros, "
             "para no improvisar en el almuerzo."),
        (VP, "Yo diría entre cinco y diez. Diez si el cliente llega cerrado, cinco si solo es un contacto."),
        (TL, "Me parece bien. Y habría que definir qué es «concretada». Para mí, un contrato firmado o una orden de compra, "
             "no una reunión."),
        (VP, "Lo anoto para el borrador, no para el mail. Cuatro: un acuerdo de un año, renovable, con salida libre con "
             "sesenta días de aviso."),
        (TL, "Sesenta días está bien. Si no funciona, nadie queda atado."),
        (TL, "Una duda práctica con el punto uno. Si Ensamble Medios compra la tele de Lácteos en Córdoba, ¿quién le "
             "factura al cliente? ¿Ellos o nosotros?"),
        (VP, "Ellos, directo al cliente. No queremos intermediar medios tradicionales: son montos grandes, pagos a "
             "sesenta días y márgenes chicos. Con la pauta digital ya sabemos lo que cuesta financiar al cliente."),
        (TL, "Y lo que tarda en volver la plata."),
        (VP, "Eso. Por eso, que facturen ellos."),
        (TL, "¿Y Flor? Flor tiene que estar desde el principio. Si no, lo va a vivir como que le sacamos trabajo."),
        (VP, "Flor es la primera a la que se lo contamos si Ricardo dice que sí. Y le suma: Flor arma el plan completo "
             "con el cliente y Ensamble Medios ejecuta lo que no es digital. Ella sigue siendo la planner."),
        (VP, "Esa es la idea. ¿Qué le falta?"),
        (TL, "Que no mandamos balances. Si es una alianza comercial, no necesitan ver nuestros números. Ni el NDA."),
        (VP, "No los pide para una alianza. Pero si los pide, le decimos que no. Coincido."),
        (TL, "Y otra cosa. El tono. Que no suene a que nos ofendió la oferta. No nos ofendió, fue generosa. Que suene a que "
             "nos importa decidir solos."),
        (TL, "Pensemos qué hacemos si Ricardo vuelve con otra oferta. Por ejemplo, un diez por ciento sin opción y sin "
             "lugar en la gerencia."),
        (VP, "Lo pensé. Tampoco. Si entra con un diez, en dos años quiere más, y ya está adentro. Prefiero una alianza "
             "que se pueda cortar con sesenta días que un socio chico que no se va nunca."),
        (TL, "De acuerdo. Entonces en el mail no dejamos ninguna puerta abierta a las cuotas. Que se entienda que es "
             "un no, no un «ahora no»."),
        (VP, "Por eso «ni ahora ni con una opción a futuro». Te leo cómo arranca."),
        (VP, "Arranco así: «Les agradecemos mucho la propuesta y el interés, pero decidimos no vender cuotas de Brote Sur, "
             "ni ahora ni con una opción a futuro. Nos importa seguir decidiendo solos sobre el equipo, los clientes y "
             "hacia dónde va la agencia.»"),
        (TL, "Perfecto. Eso es exactamente lo que pienso. Y cerrá con algo concreto, así no queda en el aire."),
        (VP, "Le propongo armar un borrador y verlo en un almuerzo en diciembre."),
        (TL, "En diciembre, bien. Antes de las fiestas, que después se pierde enero."),
        (VP, "Le escribo el viernes a la mañana, en nombre de los dos, y vos vas en copia."),
        (TL, "Dale. ¿Y al equipo? ¿Juli, Caro?"),
        (VP, "Por ahora no. Si Ricardo dice que sí a la alianza, se lo contamos a Juli y a Flor, que son las que van a "
             "trabajar con Ensamble Medios. Lo de la oferta de las cuotas no hace falta que lo sepa nadie."),
        (TL, "De acuerdo. Que quede entre nosotros, como en marzo."),
        (VP, "Como en marzo."),
        (TL, "Qué año, Vale."),
        (VP, "Qué año. Pero lo vamos a cerrar bien. Y lo vamos a cerrar nosotros."),
        (TL, "Y para 2027 tenemos que hablar de lo que dijimos en el café: alguien comercial. Vos no podés seguir "
             "vendiendo, cobrando y atendiendo a Héctor, o a quien sea."),
        (VP, "Ya lo sé. En diciembre lo hablamos, con el presupuesto. Si lo de Ensamble anda, quizás nos trae clientes "
             "sin tener que salir a buscarlos."),
        (TL, "Eso. Mandame el mail antes de mandarlo, así lo leo."),
        (VP, "Te lo mando mañana a la noche. Chau, Tomi."),
        (TL, "Chau. Buenas noches."),
    ]
    return _mk(
        "MEET-12", "Vale y Tomi - charla socios", at("2026-11-04", "19:30"), VALE,
        [VP, TL], turns,
        summary=("Valeria Ponce y Tomás Ledesma decidieron cómo responder la propuesta de Grupo Ensamble, que ofrece comprar "
                 "el 30% de las cuotas de Brote Sur por USD 210.000 (150.000 al cierre y hasta 60.000 de earn-out atado a "
                 "la facturación de 2026 y 2027), con un lugar en la gerencia, la compra de medios a cargo de Ensamble Medios "
                 "y una opción por otro 21% en 2028. Repasaron el año: la baja de Ombú, la deuda de Maleva y la demora de "
                 "Kunan suman casi 39 millones vencidos, pero la facturación de enero a octubre creció 32% contra 2025. "
                 "Decidieron no vender cuotas, ni ahora ni con una opción, y proponer una alianza comercial con Ensamble "
                 "Medios sin participación societaria: medios fuera de lo digital a cargo de Ensamble Medios, sin perder la "
                 "relación con el cliente ni el fee de pauta digital; derivaciones en los dos sentidos; un porcentaje del "
                 "fee del primer año por cada derivación concretada; y un acuerdo de un año con salida libre con 60 días de "
                 "aviso. Valeria le escribe a Ricardo Lamas el viernes. El tema queda entre los dos socios."),
        details=[
            ("La oferta", "30% por USD 210.000 (150.000 al cierre y hasta 60.000 de earn-out), lugar en la gerencia con "
             "voto en inversiones grandes, medios a Ensamble Medios y opción por un 21% más en 2028.",
             "La tengo abierta. Uno: compran"),
            ("Los números del año", "Ombú se fue en julio; Maleva y Kunan deben casi 39 millones vencidos. La facturación "
             "de enero a octubre fue de 734 millones netos, 32% más que en 2025.", "Y este año la plata nos vendría bien"),
            ("La decisión", "No venden cuotas, ni ahora ni con una opción a futuro: quieren seguir decidiendo solos y no "
             "atarse a un earn-out de facturación.", "Entonces estamos de acuerdo: no vendemos"),
            ("Alianza con Ensamble Medios", "Cuatro puntos: medios fuera de lo digital por Ensamble Medios, con la relación "
             "y el fee digital para Brote Sur; derivaciones en los dos sentidos; porcentaje del fee del primer año por "
             "derivación concretada; un año renovable con salida con 60 días de aviso.", "Uno: cuando un cliente nuestro"),
        ],
        steps=[
            (VP, "Enviar a Tomás Ledesma el borrador del mail a Ricardo Lamas el jueves a la noche."),
            (VP, "Responder a Ricardo Lamas el viernes, en nombre de los dos socios, con Tomás en copia."),
            (VP, "Proponer un almuerzo en diciembre para ver el borrador de la alianza con Ensamble Medios."),
            (TL, "Definir antes del almuerzo el rango aceptable del porcentaje por derivación y qué cuenta como concretada."),
        ],
        confidencial=True)


def key_meetings_b():
    return [meet_07(), meet_08(), meet_09(), meet_10(), meet_11(), meet_12()]
