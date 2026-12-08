"""Content bank - Clínica Sonrisa Norte (R6). CT-R6-2023: social media, 10 pieces a month, quarterly report. July 2025: two
pieces were never approved and moved to August (trap in cli_banks.TRAPS). See cli_banks for the API.

The clinic (Clínica Sonrisa Norte S.R.L., Av. Maipú 1840, Florida, Vicente López): Dr. Andrés Villar (Director, socio
gerente; rehabilitación oral, approves the grilla), Romina Aguilar (coordinadora de recepción: turnos, WhatsApp, patient
consents), Silvia Arce (administración). Professionals: Dra. Paula Echagüe (ortodoncia y alineadores), Dr. Lucas Bianchi
(implantes y cirugía), Dra. Valentina Russo (odontopediatría), Dra. Carolina Méndez (odontología general), Dra. Mariana
Quintana (periodoncia, joined April 2026). Assistants Belén and Sofía.
Timeline used by the content: digital panoramic X-ray from April 2025; kids' room renewed June 2025; waiting room renewed
August 2025; talk at Jardín Los Ceibos (Florida) September 2025; intraoral scanner from February 2026; Saturday mornings
(9 to 13) from March 2026; WhatsApp reminders for check-ups from February 2026.
Health advertising rules applied everywhere: no prices or promotions, no promised results, no before/after photos with
faces, testimonials only with the patient's written consent (Romina keeps the forms).
"""
import datetime as dt

CFG = {
    "grilla_name": "Grilla Sonrisa Norte {mm}-{y}",
    "reporte_name": "Reporte trimestral Sonrisa Norte Q{q} {y}",
    "redes_txt": "Instagram, Facebook",
    "short": "la clínica",
    "nets": {"Carrusel": "IG + FB", "Post": "IG + FB", "Historias": "IG + FB Stories"},
    "soc": {"IG": (4800, 1.2), "FB": (7900, 0.3)},
    "boost": {"2026-03": 0.8},
    "stories": 2, "carruseles": 3,
    "hours": {"Post": ["12:00", "19:00"], "Carrusel": ["19:00"], "Historias": ["10:00"]},
    "cm": "bs12", "contact": "Dr. Villar",
    "blackout": [(1, 1), (12, 25)],                     # closed: no publications on New Year's Day and Christmas
    "report": "quarterly",
    "dm": (70, 140), "comments": (40, 110), "resp_h": (1.5, 3.5),
    "comment_rate": 0.15,
}

PILARES = {"Prevención": 4, "Tratamientos": 3, "Equipo": 2, "Pacientes": 2, "Fechas": 1}

TAGS = {"Prevención": "#SonrisaNorte #SaludBucal #Prevención",
        "Tratamientos": "#SonrisaNorte #Odontología #VicenteLópez",
        "Equipo": "#SonrisaNorte #EquipoSonrisaNorte #Florida",
        "Pacientes": "#SonrisaNorte #Pacientes #Florida",
        "Fechas": "#SonrisaNorte #SaludBucal"}
CONS = "Testimonio con consentimiento firmado (lo tiene Romina)."

ITEMS = []


def _i(f, p, tema, copy, visual, tags=None, **kw):
    t = TAGS[p] if tags is None else "#SonrisaNorte " + tags
    ITEMS.append(dict(f=f, p=p, tema=tema, copy=copy, tags=t, visual=visual, **kw))


def P(*a, **k):
    _i("P", *a, **k)


def C(*a, **k):
    _i("C", *a, **k)


def H(*a, **k):
    _i("H", *a, **k)


# ======================================================================= PREVENCIÓN · posts (evergreen)
P("Prevención", "Cada cuánto cambiar el cepillo de dientes",
  "Cada tres meses, o antes si las cerdas se abren. También después de una gripe o una angina. Un cepillo gastado limpia "
  "hasta un 30 % menos. ¿Cuándo cambiaste el tuyo?",
  "Foto de dos cepillos lado a lado: uno nuevo y uno con cerdas abiertas. Fondo celeste clínica.", "#Cepillado #SaludBucal")
P("Prevención", "Hilo dental: una vez por día, antes de dormir",
  "El cepillo no llega entre los dientes. El hilo, sí. Una vez por día alcanza, y el mejor momento es a la noche, antes del "
  "último cepillado. Si te sangra al principio, no lo dejes: consultanos.",
  "Foto macro de hilo dental entre dos dedos, fondo blanco.", "#HiloDental #Prevención")
P("Prevención", "Encías que sangran al cepillarte: no es normal",
  "Que sangren las encías es la señal más común de gingivitis. Se trata y se revierte si se detecta a tiempo. Pedí un "
  "control y no cambies a un cepillo más duro: eso empeora las cosas.",
  "Ilustración simple de encía sana y encía inflamada, sin imágenes clínicas crudas.", "#Encías #Gingivitis")
P("Prevención", "Control cada seis meses: no esperes a que duela",
  "Una caries chica no duele. Cuando duele, el tratamiento ya es más largo. Por eso el control semestral: revisión, "
  "limpieza y, si hace falta, una radiografía. Pedí tu turno por WhatsApp.",
  "Foto del consultorio con el sillón vacío y luz natural de la ventana.", "#ControlOdontológico #Prevención")
P("Prevención", "Mate, café y té: qué pasa con el color de los dientes",
  "No hace falta dejarlos. Tomar agua después, no picar azúcar con el mate y cepillarse dos veces por día ayuda a que las "
  "manchas no se fijen. Si ya están, en la consulta vemos qué opciones hay.",
  "Foto de un mate y una taza de café sobre mesa de madera, con un vaso de agua al lado.", "#Mate #SaludBucal")
P("Prevención", "Pasta con flúor: cuánta poner según la edad",
  "Menores de 3 años: lo que entra en un grano de arroz. De 3 a 6: una arveja. Adultos: un centímetro alcanza. Más pasta no "
  "limpia mejor. Y no hace falta enjuagarse con mucha agua después.",
  "Foto de tres cepillos con las tres cantidades de pasta, de chico a grande.", "#Flúor #Odontopediatría")
P("Prevención", "Bruxismo: si te levantás con dolor de mandíbula, consultá",
  "Apretar o rechinar los dientes de noche gasta el esmalte y carga la articulación. Muchas veces no te das cuenta: te "
  "avisa el dolor al despertar o quien duerme al lado. Tiene tratamiento.",
  "Foto de una persona tocándose la mandíbula al despertar, luz suave de mañana.", "#Bruxismo")
P("Prevención", "Sensibilidad con el frío: por qué pasa y qué hacer",
  "Si te duele tomar algo frío o respirar aire helado, puede haber esmalte gastado o encía retraída. Una pasta para dientes "
  "sensibles ayuda, pero lo primero es saber la causa. Consultá antes de acostumbrarte.",
  "Foto de un vaso con hielo y vapor de aliento en el aire frío.", "#Sensibilidad #Invierno", months={5, 6, 7, 8})
P("Prevención", "Mal aliento: de dónde viene",
  "En la mayoría de los casos viene de la boca: lengua sin limpiar, encías inflamadas o caries. Cepillar la lengua cada "
  "noche ayuda mucho. Si sigue, consultá: tiene solución.",
  "Ilustración de una lengua con el limpiador lingual, en paleta celeste.", "#MalAliento #Higiene")
P("Prevención", "Cepillo eléctrico o manual: los dos sirven",
  "Lo que importa es la técnica y los dos minutos. El eléctrico puede ayudar a quien tiene poca destreza o a los chicos. "
  "Si tenés dudas, traelo a la consulta y te mostramos cómo usarlo.",
  "Foto de un cepillo eléctrico y uno manual cruzados sobre fondo blanco.", "#Cepillado")
P("Prevención", "Primera visita al odontólogo: antes del primer año",
  "La primera consulta de un bebé es antes de cumplir el año, o cuando sale el primer diente. Es una charla con la familia, "
  "una revisión rápida y consejos de higiene. La Dra. Russo los espera.",
  "Foto de un bebé sentado en la falda de su mamá en el consultorio infantil (autorización de la familia).",
  "#Odontopediatría #PrimeraConsulta")
P("Prevención", "Selladores: una capa que protege las muelas de los chicos",
  "Las muelas definitivas tienen surcos donde se acumula la placa. Los selladores los cubren y previenen caries. Es rápido, "
  "no duele y se hace en la consulta de control.",
  "Ilustración de muela con surcos sellados, estilo plano.", "#Selladores #Odontopediatría")
P("Prevención", "Deportes de contacto: protector bucal a medida",
  "Rugby, hockey, fútbol o artes marciales: un golpe puede fracturar un diente. El protector a medida se hace con una "
  "impresión y protege mejor que el de farmacia. Consultá antes de la temporada.",
  "Foto de un protector bucal transparente sobre un palo de hockey.", "#ProtectorBucal #Deporte",
  months={2, 3, 4, 8, 9})
P("Prevención", "Embarazo y salud bucal: el control también es parte",
  "Los cambios hormonales del embarazo inflaman las encías. Un control en el segundo trimestre es seguro y recomendable. "
  "Contanos que estás embarazada cuando pidas el turno.",
  "Foto de una mujer embarazada sonriendo en la sala de espera (autorización).", "#Embarazo #SaludBucal")
P("Prevención", "Fumar y encías: el humo esconde el sangrado",
  "En quien fuma, las encías sangran menos aunque estén enfermas: el tabaco esconde la señal de alarma. Por eso el control "
  "periódico es todavía más importante.", "Ilustración de un cigarrillo apagado y una encía, paleta sobria.",
  "#Encías #Tabaco")
P("Prevención", "Golosinas: no es cuánto, es cuántas veces",
  "Una golosina después del almuerzo hace menos daño que tres caramelos a lo largo de la tarde. Cada vez que comés azúcar, "
  "la boca tarda media hora en recuperarse. Mejor de una vez y después agua.",
  "Foto de un reloj y caramelos distribuidos a lo largo de la esfera.", "#Alimentación #Caries")
P("Prevención", "El cepillado de la noche es el más importante",
  "Mientras dormís se produce menos saliva y las bacterias trabajan tranquilas. Si un día no te cepillás a la mañana, que no "
  "sea a la noche. Dos minutos, hilo y a dormir.", "Foto de un baño con luz cálida de noche y el cepillo en el vaso.",
  "#Cepillado #Hábitos")
P("Prevención", "La lengua también se limpia",
  "En la lengua se acumulan bacterias que causan mal aliento. Con el cepillo o con un limpiador lingual, de atrás hacia "
  "adelante, dos o tres pasadas. Lleva diez segundos.", "Foto del limpiador lingual sobre una toalla blanca.",
  "#Higiene #MalAliento")

# ======================================================================= PREVENCIÓN · carruseles (evergreen)
C("Prevención", "Técnica de cepillado en cinco pasos",
  "Cepillo a 45° hacia la encía, movimientos cortos, todas las caras, la lengua y dos minutos. Guardalo y mostráselo a los "
  "chicos.", "Carrusel 6 placas con ilustraciones simples de cada paso. Paleta celeste y blanco.", "#Cepillado #PasoAPaso")
C("Prevención", "Hilo dental paso a paso",
  "Cuánto hilo cortar, cómo enrollarlo y cómo pasarlo sin lastimar la encía. Pasá las placas y practicá esta noche.",
  "Carrusel 5 placas con fotos de manos usando el hilo frente al espejo.", "#HiloDental")
C("Prevención", "Qué cepillo elegir: cerdas, cabezal y mango",
  "Cerdas suaves, cabezal chico y mango cómodo. Pasá para ver por qué el cepillo duro no limpia mejor.",
  "Carrusel 5 placas con fotos macro de cerdas y cabezales.", "#Cepillado")
C("Prevención", "Alimentos amigos y enemigos de los dientes",
  "Queso, manzana y agua de un lado; bebidas azucaradas y caramelos masticables del otro. Pasá para ver por qué.",
  "Carrusel 6 placas con fotos de alimentos sobre fondos de color.", "#Alimentación #SaludBucal")
C("Prevención", "Seis señales para pedir turno",
  "Sangrado de encías, sensibilidad, mal aliento persistente, dolor al masticar, dientes que se mueven y llagas que no se "
  "curan. Si tenés alguna, no esperes al control.", "Carrusel 7 placas: una señal por placa con ícono.",
  "#SeñalesDeAlerta")
C("Prevención", "Salud bucal en cada edad",
  "Chicos, adolescentes, adultos y mayores: qué cuidar en cada etapa y cada cuánto hacer el control.",
  "Carrusel 5 placas con fotos de pacientes de distintas edades (autorizaciones).", "#SaludBucal #Familia")
C("Prevención", "Prótesis removibles: cómo limpiarlas",
  "Cepillo propio, jabón neutro, sacarlas a la noche y guardarlas en agua. Lo que hay que hacer y lo que no.",
  "Carrusel 5 placas con fotos de la prótesis y los elementos de limpieza.", "#Prótesis")
C("Prevención", "Mitos de la salud bucal: verdadero o falso",
  "¿El embarazo te hace perder dientes? ¿El limón blanquea? ¿Si no duele, está todo bien? Pasá y descubrí las respuestas.",
  "Carrusel 6 placas tipo quiz con respuesta en la placa siguiente.", "#Mitos #SaludBucal")
C("Prevención", "Cepillado de los chicos: hasta qué edad ayudarlos",
  "Hasta los 7 u 8 años los chicos necesitan que un adulto repase el cepillado. Pasá para ver cómo hacerlo sin pelea.",
  "Carrusel 5 placas con ilustración de adulto y chico frente al espejo.", "#Odontopediatría #Cepillado")
C("Prevención", "Bruxismo: causas, señales y placa de descanso",
  "Estrés, mala postura y sueño interrumpido. Cómo darte cuenta y qué hacemos en la consulta.",
  "Carrusel 6 placas con ilustraciones y foto de una placa miorrelajante.", "#Bruxismo")
C("Prevención", "Qué llevar a tu primera consulta",
  "Documento, credencial de la obra social o prepaga, estudios anteriores si tenés y la lista de medicamentos que tomás.",
  "Carrusel 5 placas tipo checklist.", "#PrimeraConsulta")
C("Prevención", "Diente golpeado: qué hacer en los primeros 30 minutos",
  "Si se sale un diente definitivo, agarralo por la corona, no lo limpies con cepillo, ponelo en leche y vení a la clínica "
  "ya. El tiempo es clave.", "Carrusel 5 placas con pasos ilustrados y teléfono de urgencias.", "#Urgencias #Deporte")

# ======================================================================= PREVENCIÓN · historias (evergreen)
H("Prevención", "Encuesta: ¿cada cuánto cambiás el cepillo?",
  "Set de 3: encuesta (1, 3 o 6 meses), resultado y respuesta correcta con un tip.",
  "Stories con sticker de encuesta, fondo celeste y emoji de cepillo.")
H("Prevención", "Quiz: verdadero o falso sobre el flúor",
  "Set de 3: «¿El flúor es peligroso?», respuesta y dato de la cantidad de pasta según la edad.",
  "Stories con sticker de quiz y tipografía grande.")
H("Prevención", "Recordatorio: ¿cuándo fue tu último control?",
  "Set de 3: pregunta con slider, «si pasaron más de 6 meses…» y botón al WhatsApp de recepción.",
  "Stories con foto del sillón y sticker de enlace al WhatsApp.")
H("Prevención", "Preguntas a la Dra. Russo: los chicos y los dientes",
  "Set de 3: caja de preguntas abierta el lunes y respuestas de la Dra. Russo el jueves.",
  "Stories con retrato de la Dra. Russo y respuestas en placas.")
H("Prevención", "Encuesta: ¿usás hilo dental todos los días?",
  "Set de 3: encuesta, resultado y video corto de 10 segundos con la técnica.",
  "Stories con encuesta y video vertical grabado en el consultorio.")
H("Prevención", "Desafío de los dos minutos de cepillado",
  "Set de 3: temporizador de dos minutos, la canción que dura dos minutos y «etiquetá a quien se cepilla en 30 segundos».",
  "Stories con sticker de cuenta regresiva y música.")
H("Prevención", "Encuesta: ¿te sangran las encías al cepillarte?",
  "Set de 3: encuesta sí/no, «no es normal» y botón para pedir turno.", "Stories con ilustración de encía y encuesta.")
H("Prevención", "Tip de la semana: el vaso de agua después del mate",
  "Set de 3: foto de mate, el tip y una encuesta «¿lo hacés?».", "Stories con foto de mate en la recepción.")

# ======================================================================= PREVENCIÓN · 2025
P("Prevención", "Panorámica digital: menos radiación y la imagen en el momento",
  "Desde abril tenemos equipo de radiografía panorámica digital en la clínica. Menos radiación que el equipo anterior, la "
  "imagen en pantalla en segundos y sin tener que ir a otro centro.",
  "Foto del equipo nuevo en la sala de rayos, con la Dra. Méndez al lado.", "#RadiografíaDigital #Diagnóstico",
  desde="2025-04", hasta="2025-07")
P("Prevención", "Control de otoño: antes del frío, la revisión",
  "Con el otoño vuelve la rutina. Es buen momento para el control que quedó pendiente del verano. Revisión, limpieza y, si "
  "hace falta, panorámica en la misma visita.", "Foto de hojas secas en la vereda de la clínica sobre Av. Maipú.",
  "#ControlOdontológico #Otoño", months={4, 5}, hasta="2025-12")
P("Prevención", "Ola polar: sensibilidad dental y aire frío",
  "Con estas temperaturas muchos pacientes nos consultan por dolor al respirar aire frío. Puede ser sensibilidad o algo que "
  "conviene revisar. No lo dejes pasar.", "Foto de una bufanda cubriendo la boca en la calle.", "#Sensibilidad #Invierno",
  months={6, 7}, hasta="2025-12")
P("Prevención", "El control que dejaste para marzo",
  "Pasaron las vacaciones, empezó la rutina y el control quedó para «cuando pueda». Pedilo ahora: en marzo y abril los "
  "turnos de la tarde se llenan rápido.", "Foto de una agenda abierta con un turno marcado en celeste.",
  "#ControlOdontológico", months={3, 4}, hasta="2025-12")
P("Prevención", "Diabetes y encías: una relación de ida y vuelta",
  "La diabetes aumenta el riesgo de enfermedad de las encías, y la enfermedad de las encías dificulta el control de la "
  "glucemia. Si tenés diabetes, contanos en la consulta y hacé el control cada seis meses.",
  "Ilustración simple de un glucómetro y una sonrisa, paleta azul.", "#Diabetes #Encías", months={11}, hasta="2025-12")

C("Prevención", "Panorámica digital: qué es y cuándo se pide",
  "Una sola imagen muestra todos los dientes, las raíces y los huesos de la mandíbula. Pasá para ver cuándo la pedimos y "
  "cómo es el estudio.", "Carrusel 5 placas con foto del equipo y una panorámica de ejemplo anonimizada.",
  "#RadiografíaDigital", desde="2025-05", hasta="2025-12")
C("Prevención", "Las cinco consultas más frecuentes de 2025",
  "Sangrado de encías, sensibilidad, caries entre dientes, bruxismo y muelas de juicio. Lo que más vimos este año y cómo "
  "prevenirlo.", "Carrusel 6 placas con ícono y dato por consulta.", "#SaludBucal", months={12}, hasta="2025-12")
C("Prevención", "Lo que preguntaron los chicos del Jardín Los Ceibos",
  "«¿Los dientes tienen raíces como las plantas?», «¿Por qué se caen?». Las mejores preguntas de la sala de 5 y las "
  "respuestas de la Dra. Russo.", "Carrusel 6 placas con dibujos de los chicos (autorización del jardín).",
  "#Odontopediatría", desde="2025-10", hasta="2025-12")

H("Prevención", "Quiz de invierno: ¿el frío te da sensibilidad?",
  "Set de 3: encuesta, explicación corta y botón para pedir turno.", "Stories con foto de ventana empañada.",
  months={6, 7, 8}, hasta="2025-12")

# ======================================================================= PREVENCIÓN · 2026
P("Prevención", "Periodontitis: la Dra. Quintana explica qué es",
  "Cuando la gingivitis no se trata, la inflamación avanza al hueso que sostiene los dientes. Eso es la periodontitis. "
  "Se detecta en el control y tiene tratamiento. La Dra. Quintana te explica cómo.",
  "Retrato de la Dra. Quintana en el consultorio, con un modelo de encía.", "#Periodoncia #Encías", desde="2026-05")
P("Prevención", "Ahora te recordamos el control por WhatsApp",
  "Desde febrero, cuando se cumplen seis meses de tu último control, recepción te escribe por WhatsApp para coordinar el "
  "turno. Si cambiaste de número, avisanos.", "Mockup de un mensaje de WhatsApp de la clínica en un celular.",
  "#ControlOdontológico #Turnos", desde="2026-02", hasta="2026-06")
P("Prevención", "Sábados de control: la familia en un mismo turno",
  "Con los sábados de 9 a 13 se pueden coordinar los controles de toda la familia el mismo día. Pedilo en recepción.",
  "Foto de una familia en la sala de espera un sábado a la mañana (autorización).", "#ControlOdontológico #Familia", desde="2026-04")
P("Prevención", "Ola polar 2026: si te duele el frío, consultá",
  "Llegaron los días bajo cero y con ellos las consultas por sensibilidad. Una pasta especial ayuda, pero primero hay que "
  "saber la causa. Ahora también atendemos los sábados.", "Foto de la vereda de Av. Maipú con escarcha a la mañana.",
  "#Sensibilidad #Invierno", desde="2026-06", months={6, 7})
P("Prevención", "Aftas: cuándo consultar",
  "La mayoría se van solas en una o dos semanas. Si una llaga no se cura en 15 días, duele mucho o aparece seguido, "
  "consultá. Es parte del control que hacemos.", "Ilustración simple de la boca con una llaga marcada en celeste.",
  "#Aftas #SaludBucal", desde="2026-01")
P("Prevención", "Caries en el borde de las coronas y arreglos viejos",
  "Las restauraciones también se desgastan. En el borde de una corona o de un arreglo viejo puede empezar una caries que no "
  "se ve. En el control lo revisamos con la panorámica.", "Ilustración de muela con corona y borde marcado.",
  "#Caries #Control", desde="2026-01")

C("Prevención", "Periodontitis en cinco placas",
  "Qué es, cómo empieza, cómo se detecta, cómo se trata y cómo se mantiene. Con la Dra. Mariana Quintana, nuestra "
  "periodoncista.", "Carrusel 6 placas con ilustraciones y retrato de la Dra. Quintana al cierre.",
  "#Periodoncia", desde="2026-04")
C("Prevención", "Recordatorios por WhatsApp: cómo funcionan",
  "Cuándo te escribimos, qué te pedimos y cómo confirmar o cambiar el turno. Pasá para ver el mensaje tipo.",
  "Carrusel 5 placas con capturas simuladas del chat.", "#Turnos", desde="2026-02", hasta="2026-07")
C("Prevención", "Salud bucal después de los 65",
  "Boca seca por medicamentos, prótesis y encías: qué cambia con la edad y cómo cuidarse.",
  "Carrusel 6 placas con fotos de pacientes mayores (autorizaciones).", "#AdultosMayores", desde="2026-01")

H("Prevención", "Preguntas a la Dra. Quintana sobre encías",
  "Set de 3: caja de preguntas, tres respuestas en video corto y botón para pedir turno.",
  "Stories con video vertical de la Dra. Quintana.", desde="2026-05")
H("Prevención", "Encuesta 2026: ¿qué horario te queda mejor para el control?",
  "Set de 3: encuesta (mañana, tarde, sábado), resultados y «lo estamos pensando».",
  "Stories con encuesta y foto de la agenda.", desde="2026-01", hasta="2026-02")

# ======================================================================= TRATAMIENTOS · posts (evergreen)
P("Tratamientos", "Alineadores transparentes: cómo funcionan",
  "Son placas transparentes que se cambian cada una o dos semanas y mueven los dientes de a poco. Se sacan para comer y "
  "cepillarse. La Dra. Echagüe evalúa en la primera consulta si sos candidato.",
  "Foto de un alineador sobre la palma de una mano, fondo blanco.", "#OrtodonciaInvisible #Alineadores")
P("Tratamientos", "Implante dental: qué es y quién puede hacerlo",
  "Un implante reemplaza la raíz de un diente perdido y sobre él se coloca una corona. Antes de indicarlo evaluamos el "
  "hueso con estudios. El Dr. Bianchi te explica cada paso en la consulta.",
  "Ilustración de corte de un implante con corona, estilo limpio.", "#Implantes")
P("Tratamientos", "Blanqueamiento en consultorio: lo que tenés que saber",
  "Antes del blanqueamiento hacemos un control: si hay caries o sensibilidad, primero se tratan. El resultado depende de "
  "cada persona y no aplica a coronas ni arreglos. Consultá si es para vos.",
  "Foto de una escala de colores dentales sobre la bandeja del consultorio.", "#Blanqueamiento")
P("Tratamientos", "Tratamiento de conducto: con anestesia, sin dolor",
  "La endodoncia tiene mala fama, pero hoy se hace con anestesia local y en una o dos sesiones. Salva un diente que de otra "
  "forma habría que sacar.", "Foto del instrumental de endodoncia ordenado en la bandeja.", "#Endodoncia")
P("Tratamientos", "Ortodoncia en adultos: nunca es tarde",
  "Uno de cada tres pacientes de ortodoncia de la clínica es adulto. Brackets o alineadores, según el caso. La consulta de "
  "evaluación incluye fotos y estudios.", "Foto de una paciente adulta con brackets estéticos (autorización).",
  "#Ortodoncia #Adultos")
P("Tratamientos", "Coronas de cerámica: cuándo se indican",
  "Cuando un diente está muy destruido o tuvo un tratamiento de conducto, una corona lo protege y le devuelve la forma. "
  "Se hacen en el color de tus dientes.", "Foto macro de una corona de cerámica sobre modelo de yeso.", "#Coronas")
P("Tratamientos", "Carillas: cuándo sí y cuándo no",
  "Las carillas corrigen forma y color, pero no son para todos: hace falta una buena base de esmalte y encías sanas. En la "
  "consulta lo evaluamos con fotos y modelos.", "Foto de modelos de yeso con carillas de prueba.", "#Carillas")
P("Tratamientos", "Muelas de juicio: no siempre hay que sacarlas",
  "Se sacan cuando no tienen lugar, se infectan o dañan la muela de al lado. Con una panorámica decidimos si conviene y "
  "cuándo. La extracción la hace el Dr. Bianchi.", "Ilustración de panorámica con muelas de juicio marcadas.",
  "#MuelasDeJuicio #Cirugía")
P("Tratamientos", "Placa de descanso para el bruxismo",
  "Es una placa a medida que se usa de noche y protege los dientes del desgaste. Se hace con una impresión y se controla "
  "a las pocas semanas.", "Foto de una placa transparente en su estuche.", "#Bruxismo #PlacaDeDescanso")
P("Tratamientos", "Prótesis sobre implantes: dientes fijos",
  "Para quien perdió varios dientes, una prótesis fija sobre implantes evita la removible. Requiere estudios y varias "
  "etapas; te explicamos los tiempos en la primera consulta.", "Ilustración de prótesis fija sobre cuatro implantes.",
  "#Implantes #Prótesis")
P("Tratamientos", "Limpieza profesional: qué se hace y por qué",
  "Sacamos el sarro que el cepillo no puede sacar, pulimos y revisamos las encías. Se recomienda cada seis meses, junto "
  "con el control.", "Foto del instrumental de limpieza y el sillón.", "#Limpieza #Prevención")
P("Tratamientos", "Flúor en consultorio para chicos",
  "Una aplicación de barniz de flúor en el control refuerza el esmalte de los chicos con más riesgo de caries. Lleva dos "
  "minutos y no tiene gusto feo.", "Foto de la Dra. Russo aplicando barniz a un nene (autorización).",
  "#Odontopediatría #Flúor")

# ======================================================================= TRATAMIENTOS · carruseles (evergreen)
C("Tratamientos", "Alineadores o brackets: diferencias",
  "Estética, higiene, comodidad, controles y casos en los que conviene cada uno. Pasá y anotá tus dudas para la consulta.",
  "Carrusel 6 placas tipo comparación con fotos de ambos.", "#Ortodoncia #Alineadores")
C("Tratamientos", "Implante paso a paso: de la evaluación a la corona",
  "Estudios, colocación, integración, impresión y corona. Cuánto lleva cada etapa y qué cuidados tiene.",
  "Carrusel 6 placas con ilustraciones de cada etapa.", "#Implantes")
C("Tratamientos", "Blanqueamiento: mitos y verdades",
  "¿Debilita el esmalte? ¿Sirve el bicarbonato? ¿Dura para siempre? Las respuestas en cinco placas.",
  "Carrusel 6 placas tipo mito/verdad.", "#Blanqueamiento #Mitos")
C("Tratamientos", "Tratamiento de conducto en cuatro pasos",
  "Anestesia, limpieza del conducto, relleno y restauración. Pasá para entender qué pasa en cada sesión.",
  "Carrusel 5 placas con ilustraciones de corte del diente.", "#Endodoncia")
C("Tratamientos", "Ortodoncia en chicos: la primera consulta a los 7 años",
  "A esa edad se ven problemas de mordida que conviene corregir mientras crecen. Pasá para ver qué evaluamos.",
  "Carrusel 5 placas con ilustraciones y foto de la Dra. Echagüe.", "#Ortodoncia #Odontopediatría")
C("Tratamientos", "Diente roto: qué hacer hasta llegar a la clínica",
  "Guardá el pedazo, enjuagate con agua, frío si hay hinchazón y llamanos. Las urgencias se atienden en el día.",
  "Carrusel 5 placas con pasos e ícono de teléfono.", "#Urgencias")
C("Tratamientos", "Después de una extracción: cuidados de las primeras 24 horas",
  "Gasa, frío, comida blanda y nada de buches fuertes ni bombilla. Pasá para ver la lista completa.",
  "Carrusel 6 placas tipo checklist.", "#Cirugía #Cuidados")
C("Tratamientos", "Prótesis: fija, removible o sobre implantes",
  "Las tres opciones para reemplazar dientes perdidos, con ventajas y cuidados de cada una.",
  "Carrusel 5 placas con ilustraciones.", "#Prótesis")
C("Tratamientos", "Caries: de la mancha blanca al conducto",
  "Cómo avanza una caries y qué tratamiento corresponde en cada etapa. Por eso el control a tiempo.",
  "Carrusel 6 placas con ilustraciones de corte del diente por etapa.", "#Caries")

# ======================================================================= TRATAMIENTOS · historias (evergreen)
H("Tratamientos", "Preguntas y respuestas: ortodoncia invisible",
  "Set de 3: caja de preguntas, respuestas de la Dra. Echagüe y botón para pedir evaluación.",
  "Stories con retrato de la Dra. Echagüe y placas de respuesta.")
H("Tratamientos", "Encuesta: ¿brackets o alineadores?",
  "Set de 3: encuesta, resultado y «en la consulta te decimos cuál conviene».", "Stories con encuesta y fotos de ambos.")
H("Tratamientos", "Antes de tu cirugía: checklist",
  "Set de 3: comer liviano, venir acompañado y traer los estudios.", "Stories tipo lista con tildes.")
H("Tratamientos", "Tres reglas para usar alineadores",
  "Set de 3: 22 horas por día, sacarlos para comer y cepillarse antes de ponerlos.", "Stories con fotos del alineador.")
H("Tratamientos", "Detrás de escena: así se hace una placa de descanso",
  "Set de 3: impresión, modelo de yeso y placa terminada.", "Stories con fotos del laboratorio.")

# ======================================================================= TRATAMIENTOS · 2025
P("Tratamientos", "Ortodoncia invisible: turnos de evaluación de otoño",
  "La Dra. Echagüe abrió turnos de evaluación para alineadores los martes y jueves a la tarde. Fotos, escaneo de la "
  "sonrisa y plan de tratamiento en la misma consulta.", "Foto de la Dra. Echagüe con un alineador en la mano.",
  "#OrtodonciaInvisible", months={3, 4, 5}, hasta="2025-12")
P("Tratamientos", "Implantes con panorámica digital: estudio en la clínica",
  "Desde abril el estudio previo a un implante se hace acá: panorámica digital en el momento y planificación con el Dr. "
  "Bianchi en la misma visita.", "Foto del Dr. Bianchi revisando la panorámica en pantalla.", "#Implantes",
  desde="2025-05", hasta="2025-12")
P("Tratamientos", "El Dr. Bianchi en las Jornadas de Implantología del Norte",
  "El Dr. Lucas Bianchi participó de las Jornadas de Implantología del Norte en Rosario, con cursos de cirugía guiada. Lo "
  "que aprendió ya lo aplica en la clínica.", "Foto del Dr. Bianchi con el certificado.", "#Implantes #Capacitación",
  desde="2025-06", hasta="2025-09")
P("Tratamientos", "Blanqueamiento antes de las fiestas: cuándo hacerlo",
  "Si pensás hacerlo para fin de año, conviene en noviembre: primero el control y después las sesiones. En diciembre la "
  "agenda se llena.", "Foto de la escala de colores y un calendario de noviembre.", "#Blanqueamiento",
  months={10, 11}, hasta="2025-12")
P("Tratamientos", "Renovamos el consultorio de odontopediatría",
  "Paredes nuevas, sillón a la altura de los chicos y un rincón de juegos para esperar. El consultorio de la Dra. Russo "
  "quedó listo para las vacaciones de invierno.", "Foto del consultorio infantil renovado con murales de animales.",
  "#Odontopediatría", desde="2025-06", hasta="2025-09")

C("Tratamientos", "El consultorio infantil por dentro",
  "Cómo pensamos el consultorio de la Dra. Russo para que los chicos lleguen tranquilos: colores, juegos y un sillón a su "
  "medida.", "Carrusel 6 placas con fotos del consultorio renovado.", "#Odontopediatría",
  desde="2025-06", hasta="2025-12")
C("Tratamientos", "Ortodoncia invisible: las cinco preguntas de 2025",
  "¿Duele? ¿Se nota? ¿Cuánto dura? ¿Se puede comer? ¿Sirve para todos? Las respuestas de la Dra. Echagüe.",
  "Carrusel 6 placas tipo pregunta y respuesta.", "#OrtodonciaInvisible", hasta="2025-12")
C("Tratamientos", "Implantes: qué cambia con la panorámica digital",
  "Menos traslados, menos radiación y la planificación en la misma consulta. Pasá para ver el recorrido del paciente.",
  "Carrusel 5 placas con fotos de la sala de rayos y el consultorio.", "#Implantes #RadiografíaDigital",
  desde="2025-05", hasta="2025-12")

H("Tratamientos", "Recorrida por el consultorio infantil",
  "Set de 3: video corto del consultorio, el rincón de juegos y la Dra. Russo saludando.",
  "Stories en video vertical.", desde="2025-06", hasta="2025-09")
H("Tratamientos", "Preguntas sobre blanqueamiento",
  "Set de 3: caja de preguntas, respuestas y aclaración: siempre después de un control.",
  "Stories con placas de respuesta.", months={10, 11, 12}, hasta="2025-12")

# ======================================================================= TRATAMIENTOS · 2026
P("Tratamientos", "Alineadores con escaneo digital: ves el plan en pantalla",
  "Con el escáner intraoral la Dra. Echagüe te muestra en la consulta cómo se van a mover los dientes etapa por etapa. "
  "Sin impresiones con pasta.", "Foto de la pantalla con la simulación 3D (sin cara del paciente).",
  "#OrtodonciaInvisible #EscánerIntraoral", desde="2026-03")
P("Tratamientos", "Carillas de resina en una sesión",
  "Para corregir formas o pequeñas fracturas, las carillas de resina se hacen en una sola sesión y sin desgastar el "
  "diente. En la consulta evaluamos si es tu caso.", "Foto de la bandeja de resinas con la escala de color.",
  "#Carillas", desde="2026-01")
P("Tratamientos", "Tratamiento de encías: raspaje y alisado",
  "Cuando hay bolsas en las encías, el tratamiento es limpiar en profundidad las raíces, con anestesia local. La Dra. "
  "Quintana lo hace en dos o cuatro sesiones según el caso.", "Ilustración de raíz con sarro y raíz limpia.",
  "#Periodoncia", desde="2026-05")
P("Tratamientos", "Ortodoncia para adultos: evaluación los sábados",
  "Si trabajás en la semana, ahora podés hacer la evaluación de ortodoncia un sábado a la mañana. Pedí el turno por "
  "WhatsApp.", "Foto de la Dra. Echagüe en el consultorio con luz de sábado.", "#Ortodoncia #Adultos", desde="2026-04")

C("Tratamientos", "Cómo es una impresión digital",
  "Escaneo, modelo 3D, diseño y envío al laboratorio. Pasá para ver el recorrido de una corona sin pasta.",
  "Carrusel 6 placas con capturas del modelo 3D.", "#EscánerIntraoral", desde="2026-03")
C("Tratamientos", "Tratamiento de periodontitis paso a paso",
  "Diagnóstico, raspaje, control a las seis semanas y mantenimiento. Con la Dra. Quintana.",
  "Carrusel 6 placas con ilustraciones.", "#Periodoncia", desde="2026-05")
C("Tratamientos", "Ortodoncia invisible: las preguntas de 2026",
  "Escaneo digital, controles, refinamientos y contención. Lo que más nos preguntan este año.",
  "Carrusel 6 placas tipo pregunta y respuesta.", "#OrtodonciaInvisible", desde="2026-01")
C("Tratamientos", "Urgencias odontológicas: cuándo venir en el día",
  "Dolor que no cede, hinchazón, golpe o fractura: te atendemos en el día. Pasá para ver cómo pedirlo y qué hacer "
  "mientras tanto.", "Carrusel 5 placas con íconos y el número de WhatsApp.", "#Urgencias", desde="2026-03")

H("Tratamientos", "Probamos el escáner intraoral",
  "Set de 3: video del escaneo, el modelo girando en pantalla y la reacción del paciente (autorización).",
  "Stories en video vertical.", desde="2026-03", hasta="2026-05")
H("Tratamientos", "Lo que vas a sentir en un raspaje",
  "Set de 3: anestesia, cuánto dura y cuidados de ese día, con la Dra. Quintana.", "Stories con placas y retrato.",
  desde="2026-05")

# ======================================================================= EQUIPO · posts (evergreen)
P("Equipo", "Dr. Andrés Villar, director de la clínica",
  "Odontólogo especialista en rehabilitación oral, atiende en Florida hace más de 20 años. Fundó Sonrisa Norte con una idea "
  "simple: que la gente vuelva al control sin miedo.", "Retrato del Dr. Villar en su consultorio, luz natural.",
  "#EquipoSonrisaNorte")
P("Equipo", "Dra. Paula Echagüe, ortodoncista",
  "Brackets, alineadores y ortodoncia para chicos y adultos. La Dra. Echagüe atiende martes, jueves y viernes.",
  "Retrato de la Dra. Echagüe con modelos de ortodoncia.", "#EquipoSonrisaNorte #Ortodoncia")
P("Equipo", "Dr. Lucas Bianchi, implantes y cirugía",
  "Implantes, extracciones y cirugía oral. El Dr. Bianchi te explica cada paso antes de empezar.",
  "Retrato del Dr. Bianchi en la sala de cirugía.", "#EquipoSonrisaNorte #Implantes")
P("Equipo", "Dra. Valentina Russo, odontopediatra",
  "Atiende a bebés, chicos y adolescentes. Su regla: la primera visita es para conocerse, no para tratar.",
  "Retrato de la Dra. Russo en el consultorio infantil.", "#EquipoSonrisaNorte #Odontopediatría")
P("Equipo", "Dra. Carolina Méndez, odontología general",
  "Controles, limpiezas, arreglos y la panorámica digital. La Dra. Méndez es la primera consulta de muchos pacientes.",
  "Retrato de la Dra. Méndez junto al sillón.", "#EquipoSonrisaNorte")
P("Equipo", "Romina, la voz del WhatsApp de recepción",
  "Si alguna vez pediste turno por WhatsApp, te respondió Romina. Coordina la agenda de todo el equipo y conoce a "
  "cada paciente por su nombre.", "Retrato de Romina en recepción con el celular de la clínica.", "#EquipoSonrisaNorte")
P("Equipo", "Belén y Sofía, asistentes dentales",
  "Preparan cada consultorio, esterilizan el instrumental y acompañan a los profesionales en cada atención. Sin ellas, no "
  "funciona nada.", "Foto de Belén y Sofía armando bandejas.", "#EquipoSonrisaNorte")
P("Equipo", "Esterilización: el trabajo que no se ve",
  "Cada instrumento se lava, se embolsa, se esteriliza en autoclave y se abre delante tuyo. Es el protocolo de todos los "
  "días.", "Foto del autoclave con bolsas de instrumental selladas.", "#Bioseguridad")

# ======================================================================= EQUIPO · carruseles (evergreen)
C("Equipo", "Conocé al equipo en siete fotos",
  "Cinco profesionales, dos asistentes y recepción. Pasá para ponerle cara a cada nombre.",
  "Carrusel 8 placas con retratos y especialidad.", "#EquipoSonrisaNorte", hasta="2025-12")
C("Equipo", "Un día en la clínica",
  "8:30 se preparan los consultorios, 9 primer paciente, 13 esterilización, 20 último turno. Así es un día en Sonrisa Norte.",
  "Carrusel 6 placas con foto y hora.", "#UnDíaEnLaClínica")
C("Equipo", "Del sillón al autoclave: cómo esterilizamos",
  "Lavado, secado, embolsado, autoclave y control. El protocolo completo en cinco pasos.",
  "Carrusel 6 placas con fotos del área de esterilización.", "#Bioseguridad")
C("Equipo", "La clínica y el barrio: por qué Florida",
  "Av. Maipú, la estación, el colegio de enfrente. Por qué elegimos este barrio y cómo llegar.",
  "Carrusel 5 placas con fotos de la fachada y la cuadra.", "#Florida #VicenteLópez")
C("Equipo", "Cómo trabajamos en equipo los casos complejos",
  "Un implante con ortodoncia previa o un tratamiento de encías antes de una corona: los casos se ven entre varios "
  "profesionales. Pasá para ver cómo.", "Carrusel 5 placas con foto de una reunión de casos (sin pacientes).",
  "#EquipoSonrisaNorte")

# ======================================================================= EQUIPO · historias (evergreen)
H("Equipo", "Detrás de escena: armado de bandejas",
  "Set de 3: Belén arma la bandeja, la cierra y la etiqueta.", "Stories en video corto.")
H("Equipo", "Pregunta al equipo: ¿por qué odontología?",
  "Set de 3: tres profesionales responden en una frase.", "Stories con retratos y frase.")
H("Equipo", "Un día con Romina en recepción",
  "Set de 3: la agenda de la mañana, el WhatsApp y el cierre del día.", "Stories con fotos de recepción.")

# ======================================================================= EQUIPO · 2025
P("Equipo", "El equipo se capacitó en radiología digital",
  "Antes de usar el equipo nuevo, todo el equipo hizo la capacitación del fabricante y el curso de radioprotección.",
  "Foto del equipo con el técnico en la sala de rayos.", "#Capacitación", desde="2025-04", hasta="2025-07")
P("Equipo", "La Dra. Russo terminó su posgrado en odontopediatría",
  "Dos años de cursada y la tesis sobre miedo en la consulta infantil. Felicitaciones, Valentina.",
  "Foto de la Dra. Russo con su diploma.", "#Odontopediatría", desde="2025-06", hasta="2025-10")
P("Equipo", "Belén cumple diez años en la clínica",
  "Entró como asistente en 2015 y hoy coordina la esterilización. ¡Gracias por estos diez años, Belén!",
  "Foto de Belén con el equipo y una torta.", "#EquipoSonrisaNorte", desde="2025-09", hasta="2025-12")

C("Equipo", "Capacitaciones 2025 del equipo",
  "Radiología digital, cirugía guiada, posgrado en odontopediatría y primeros auxilios. Lo que estudió el equipo este año.",
  "Carrusel 5 placas con fotos de cada capacitación.", "#Capacitación", months={11, 12}, hasta="2025-12")
C("Equipo", "Renovamos la sala de espera",
  "Sillas nuevas, más luz, un rincón para chicos y agua fresca. La sala de espera quedó lista en agosto.",
  "Carrusel 5 placas con fotos de la sala nueva.", "#SonrisaNorte", desde="2025-08", hasta="2025-12")

H("Equipo", "Detrás de escena: la obra de la sala de espera",
  "Set de 3: el antes, la pintura y la sala terminada.", "Stories con fotos de obra.", desde="2025-08", hasta="2025-09")

# ======================================================================= EQUIPO · 2026
P("Equipo", "Sábados de 9 a 13: quién te atiende",
  "Desde marzo abrimos los sábados a la mañana. Atienden la Dra. Méndez, la Dra. Echagüe y la Dra. Quintana (desde "
  "abril), con Romina en recepción.", "Foto del equipo del sábado en la puerta de la clínica.", "#Sábados", desde="2026-04", hasta="2026-06")
P("Equipo", "Micaela se suma a recepción",
  "Con los sábados y más turnos, Romina tiene compañera: Micaela se suma a recepción y al WhatsApp de la clínica.",
  "Foto de Romina y Micaela en recepción.", "#EquipoSonrisaNorte", desde="2026-04", hasta="2026-07")

C("Equipo", "El equipo 2026 completo",
  "Seis profesionales, dos asistentes y dos personas en recepción. Pasá para conocer a todos.",
  "Carrusel 9 placas con retratos.", "#EquipoSonrisaNorte", desde="2026-05")
C("Equipo", "Cómo aprendimos a usar el escáner intraoral",
  "Capacitación, práctica entre colegas y primeros pacientes. Así incorporamos la impresión digital.",
  "Carrusel 5 placas con fotos de la capacitación.", "#EscánerIntraoral", desde="2026-02", hasta="2026-06")

H("Equipo", "Un sábado en la clínica",
  "Set de 3: apertura a las 9, la sala de espera y el cierre a las 13.", "Stories con fotos del sábado.",
  desde="2026-03")

# ======================================================================= PACIENTES · posts (evergreen)
P("Pacientes", "Testimonio de Marta, 68: «Volví a comer de todo»",
  "Marta usaba una prótesis removible que se le movía. Con el Dr. Bianchi hizo una prótesis fija sobre implantes. «Volví a "
  "comer asado con mis nietos», nos dijo. Gracias, Marta.",
  "Retrato de Marta en la sala de espera, sin imágenes clínicas. " + CONS, "#Testimonios #Implantes")
P("Pacientes", "Testimonio de Julián, 29: alineadores en el trabajo",
  "«Nadie en la oficina se dio cuenta de que estaba en tratamiento», cuenta Julián, que terminó su ortodoncia con "
  "alineadores con la Dra. Echagüe.", "Retrato de Julián sonriendo con fondo de oficina. " + CONS,
  "#Testimonios #OrtodonciaInvisible")
P("Pacientes", "La familia Rinaldi: tres hermanos con la Dra. Russo",
  "Los tres hermanos Rinaldi vienen a la clínica desde bebés. «Lo que más nos gusta es que no le tienen miedo al "
  "dentista», cuenta su mamá, Florencia.", "Foto de los tres chicos con la Dra. Russo (autorización de los padres). " + CONS,
  "#Testimonios #Odontopediatría")
P("Pacientes", "Gracias por las reseñas",
  "Cada reseña nos ayuda a que más vecinos de Vicente López nos conozcan. Leemos todas y respondemos todas. Gracias por "
  "tomarse el tiempo.", "Placa con tres reseñas reales anonimizadas (solo iniciales).", "#Reseñas")
P("Pacientes", "¿Atienden obras sociales y prepagas?",
  "Sí: trabajamos con varias prepagas y obras sociales. Como las coberturas cambian, consultá la tuya por WhatsApp antes "
  "del turno y Romina te confirma qué cubre.", "Placa de pregunta frecuente con foto de recepción.",
  "#PreguntasFrecuentes")
P("Pacientes", "¿Qué hago si tengo una urgencia?",
  "Escribinos por WhatsApp contando qué te pasa: las urgencias (dolor fuerte, hinchazón, golpe o fractura) se atienden en "
  "el día. Fuera de horario, te respondemos a primera hora.", "Placa de pregunta frecuente con ícono de reloj.",
  "#Urgencias #PreguntasFrecuentes")
P("Pacientes", "Testimonio de Sergio: «Le tenía terror al dentista»",
  "Sergio pasó diez años sin ir al odontólogo por miedo. Empezamos con una consulta sin tratamiento, solo para conversar. "
  "Hoy hace sus controles cada seis meses.", "Retrato de Sergio en la puerta de la clínica. " + CONS, "#Testimonios")
P("Pacientes", "¿Puedo venir con mis hijos al mismo turno?",
  "Sí. Coordinamos turnos seguidos para la familia, con la Dra. Russo para los chicos y la Dra. Méndez para los adultos. "
  "Pedilo así por WhatsApp.", "Placa de pregunta frecuente con foto de la sala de espera.", "#PreguntasFrecuentes #Familia")

# ======================================================================= PACIENTES · carruseles (evergreen)
C("Pacientes", "Cinco preguntas que nos hacen siempre en recepción",
  "Coberturas, formas de pago, urgencias, estacionamiento y cuánto dura la primera consulta. Las respuestas de Romina.",
  "Carrusel 6 placas tipo pregunta y respuesta.", "#PreguntasFrecuentes")
C("Pacientes", "El tratamiento de Julián, en fotos",
  "Dieciocho meses de alineadores contados por Julián: el primer día, los controles y el final. Sin fotos clínicas.",
  "Carrusel 6 placas con fotos de Julián y frases suyas. " + CONS, "#Testimonios #OrtodonciaInvisible")
C("Pacientes", "Tu primera consulta, paso a paso",
  "Recepción, ficha, conversación con el profesional, revisión y plan. Qué pasa y cuánto dura.",
  "Carrusel 6 placas con fotos de cada paso.", "#PrimeraConsulta")
C("Pacientes", "Cómo pedir turno: WhatsApp, teléfono o recepción",
  "Los horarios de cada canal, qué datos tener a mano y cómo cancelar si no podés venir.",
  "Carrusel 5 placas con íconos.", "#Turnos")
C("Pacientes", "Lo que nos dicen en las reseñas",
  "Cinco reseñas de pacientes y lo que aprendimos de cada una. Gracias por escribirnos.",
  "Carrusel 6 placas con reseñas anonimizadas.", "#Reseñas")

# ======================================================================= PACIENTES · historias (evergreen)
H("Pacientes", "Caja de preguntas: respondemos todo",
  "Set de 3: caja abierta, respuestas y recordatorio de que no damos diagnósticos por redes.",
  "Stories con sticker de preguntas.")
H("Pacientes", "Reseñas de la semana",
  "Set de 3: tres reseñas de pacientes con un gracias.", "Stories con capturas anonimizadas.")
H("Pacientes", "Encuesta: ¿qué querés ver en nuestras redes?",
  "Set de 3: encuesta (consejos, equipo, tratamientos), resultado y «tomamos nota».", "Stories con encuesta.")

# ======================================================================= PACIENTES · 2025
P("Pacientes", "Testimonio de Graciela: la panorámica en la misma consulta",
  "«Antes tenía que ir a otro lado para la radiografía y volver otro día. Ahora en media hora estaba todo», cuenta "
  "Graciela, paciente desde 2019.", "Retrato de Graciela en la sala de espera. " + CONS, "#Testimonios",
  desde="2025-05", hasta="2025-12")
P("Pacientes", "Llegamos a 300 reseñas",
  "Trescientas reseñas de pacientes, con un promedio de 4,8. Gracias a cada uno por recomendarnos.",
  "Placa con el número 300 y estrellas, en celeste.", "#Reseñas", desde="2025-09", hasta="2025-12")
P("Pacientes", "Testimonio de Tomás, 12, y su mamá",
  "Tomás empezó con brackets a los 11. «Al principio le daba vergüenza, ahora elige el color de las gomitas», cuenta su "
  "mamá, Laura.", "Foto de Tomás con su mamá en la puerta (autorización de los padres). " + CONS,
  "#Testimonios #Ortodoncia", hasta="2025-12")

C("Pacientes", "2025 en palabras de nuestros pacientes",
  "Seis frases de pacientes que nos acompañaron este año. Gracias por la confianza.",
  "Carrusel 7 placas con frases y retratos (consentimientos firmados).", "#Testimonios", months={12}, hasta="2025-12")
C("Pacientes", "La primera visita de los chicos: la familia Lombardi",
  "Mía (3) y Bruno (5) vinieron por primera vez. Su papá nos contó cómo los preparó en casa.",
  "Carrusel 5 placas con fotos de la visita (autorización de los padres). " + CONS, "#Odontopediatría #Testimonios",
  hasta="2025-12")

H("Pacientes", "¿Qué te pareció la sala de espera nueva?",
  "Set de 3: fotos de la sala, encuesta con emojis y gracias.", "Stories con encuesta.", desde="2025-09", hasta="2025-11")

# ======================================================================= PACIENTES · 2026
P("Pacientes", "Lo que dicen los pacientes de los sábados",
  "«Por fin puedo venir sin pedir el día en el trabajo.» En dos meses, más de 180 pacientes se atendieron los sábados. "
  "Gracias por la respuesta.", "Placa con frase de paciente y foto de la sala un sábado.", "#Sábados #Testimonios",
  desde="2026-05")
P("Pacientes", "Testimonio de Ana: tratamiento de encías con la Dra. Quintana",
  "«Me sangraban las encías hace años y pensaba que era normal», cuenta Ana. Hizo el tratamiento con la Dra. Quintana y "
  "ahora sigue con controles cada tres meses.", "Retrato de Ana en la sala de espera. " + CONS,
  "#Testimonios #Periodoncia", desde="2026-07")
P("Pacientes", "Testimonio de Pablo: la impresión digital",
  "«Me daban náuseas las impresiones con pasta. Con el escáner fueron dos minutos», cuenta Pablo, que hizo una corona con "
  "el Dr. Villar.", "Retrato de Pablo en el consultorio. " + CONS, "#Testimonios #EscánerIntraoral", desde="2026-03")

C("Pacientes", "Encuesta de satisfacción 2026: resultados",
  "Respondieron 240 pacientes. Lo mejor valorado: el trato y la puntualidad. Lo que pidieron: más turnos a la tarde. Lo "
  "que estamos haciendo.", "Carrusel 6 placas con gráficos simples.", "#Pacientes", desde="2026-05")

H("Pacientes", "Caja de preguntas sobre los sábados",
  "Set de 3: preguntas sobre los turnos de sábado y respuestas de Romina.", "Stories con caja de preguntas.", desde="2026-04", hasta="2026-06")

# ======================================================================= SECOND HALF OF 2026
P("Prevención", "Higiene con brackets: el cepillo de interdentales",
  "Con brackets la placa se esconde alrededor de cada pieza metálica. Cepillo de ortodoncia, cepillos interdentales y "
  "enjuague sin alcohol. La Dra. Echagüe te enseña la técnica en el primer control.",
  "Foto macro de un cepillo interdental pasando entre brackets (modelo, no paciente).", "#Ortodoncia #Higiene",
  desde="2026-07")
P("Prevención", "Boca seca: por qué pasa y qué hacer",
  "Muchos medicamentos reducen la saliva, y sin saliva las caries avanzan más rápido. Agua seguido, chicles sin azúcar y "
  "control más frecuente. Contanos qué medicación tomás.", "Foto de un vaso de agua y un pastillero sobre la mesa de luz.",
  "#BocaSeca #AdultosMayores", desde="2026-07")
P("Prevención", "Salud bucal y corazón: por qué preguntamos por tu presión",
  "Las encías inflamadas y las enfermedades del corazón están relacionadas. Por eso en la ficha te preguntamos por tu "
  "presión y tu medicación: es parte del cuidado.", "Ilustración de corazón y sonrisa, paleta celeste y rojo suave.",
  "#SaludGeneral #Encías", desde="2026-09")
P("Prevención", "Mitad de año: ¿hiciste el control de 2026?",
  "Si el último control fue antes de febrero, ya pasaron seis meses. Recepción te escribe por WhatsApp, pero también "
  "podés adelantarte y pedir el turno.", "Foto de un calendario con julio marcado en celeste.", "#ControlOdontológico",
  desde="2026-07", hasta="2026-09")
P("Tratamientos", "Contención: lo que viene después de la ortodoncia",
  "Terminar la ortodoncia no es el final: los dientes tienden a volver. La contención (fija o removible) mantiene el "
  "resultado. Usala como te indique la Dra. Echagüe.", "Foto de una placa de contención transparente en su estuche.",
  "#Ortodoncia #Contención", desde="2026-07")
P("Tratamientos", "Implantes: el control anual también cuenta",
  "Un implante bien cuidado dura muchos años, pero necesita controles. Una vez por año revisamos el tejido alrededor y "
  "hacemos una radiografía. El Dr. Bianchi te espera.", "Ilustración de implante con encía sana.", "#Implantes",
  desde="2026-08")
P("Tratamientos", "Blanqueamiento antes de las fiestas 2026: primero la evaluación",
  "Si pensás blanquearte para las fiestas, pedí ya la evaluación: primero el control, después las sesiones. En "
  "diciembre la agenda se complica.", "Foto de la escala de colores con un calendario de octubre.", "#Blanqueamiento",
  desde="2026-10", months={10, 11})
P("Equipo", "La Dra. Echagüe en las Jornadas Rioplatenses de Ortodoncia",
  "La Dra. Paula Echagüe presentó un caso de alineadores en adultos en las Jornadas Rioplatenses de Ortodoncia, en "
  "Montevideo. ¡Felicitaciones, Paula!", "Foto de la Dra. Echagüe presentando, con la diapositiva desenfocada.",
  "#Ortodoncia #Capacitación", desde="2026-09")
P("Equipo", "Seis meses con la Dra. Quintana",
  "En abril se sumó la Dra. Mariana Quintana y ya atendió a más de 150 pacientes de periodoncia. Gracias, Mariana, por "
  "sumarte al equipo.", "Retrato de la Dra. Quintana con Romina en recepción.", "#EquipoSonrisaNorte",
  desde="2026-10")
P("Pacientes", "Testimonio de Ricardo, 74: «Me animé a la prótesis nueva»",
  "Ricardo usaba la misma prótesis hace 15 años. Con el Dr. Villar hizo una nueva, tomada con escáner. «Ahora no se mueve "
  "cuando hablo», cuenta.", "Retrato de Ricardo con su nieta en la sala de espera. " + CONS, "#Testimonios #Prótesis",
  desde="2026-07")
P("Pacientes", "Testimonio de Camila, 16: brackets y hockey",
  "Camila juega al hockey en su club y tiene brackets. Con un protector bucal adaptado sigue jugando sin problemas. «Lo "
  "llevo en el bolso con los botines», dice.", "Foto de Camila con palo de hockey (autorización de los padres). " + CONS,
  "#Testimonios #ProtectorBucal", desde="2026-08")

C("Prevención", "Cómo limpiar con brackets, paso a paso",
  "Cepillo de ortodoncia, interdentales, hilo con enhebrador y espejo. Pasá para ver la rutina completa.",
  "Carrusel 6 placas con fotos sobre modelo de ortodoncia.", "#Ortodoncia #Higiene", desde="2026-07")
C("Prevención", "Boca seca: causas y consejos",
  "Medicamentos, edad, respiración bucal y estrés. Pasá para ver qué hacer y cuándo consultar.",
  "Carrusel 5 placas con ilustraciones.", "#BocaSeca", desde="2026-08")
C("Tratamientos", "Contención: fija o removible",
  "Cómo es cada una, cuánto tiempo se usa y cómo se limpia. Con la Dra. Echagüe.",
  "Carrusel 5 placas con fotos de ambas contenciones.", "#Contención", desde="2026-07")
C("Tratamientos", "Mantenimiento de implantes en cuatro puntos",
  "Cepillo, interdentales, control anual y señales de alerta. Para que el implante dure.",
  "Carrusel 5 placas con ilustraciones.", "#Implantes", desde="2026-09")
C("Pacientes", "Seis meses de sábados, en números",
  "Más de 600 pacientes atendidos los sábados desde marzo, la mitad en controles. Lo que nos dijeron y lo que vamos a "
  "mejorar.", "Carrusel 5 placas con números grandes.", "#Sábados", desde="2026-09")
C("Equipo", "Un día con la Dra. Quintana",
  "De la primera consulta de la mañana al último raspaje de la tarde. Así trabaja nuestra periodoncista.",
  "Carrusel 6 placas con fotos del día (sin caras de pacientes).", "#Periodoncia", desde="2026-07")

H("Pacientes", "Encuesta: ¿sabías que atendemos los sábados?",
  "Set de 3: encuesta sí/no, horario de sábados y botón al WhatsApp.", "Stories con foto de la puerta un sábado.",
  desde="2026-06")
H("Tratamientos", "Preguntas sobre la contención",
  "Set de 3: caja de preguntas, respuestas de la Dra. Echagüe y recordatorio de traerla al control.",
  "Stories con placas de respuesta.", desde="2026-07")
H("Prevención", "Quiz de primavera: alergias y boca seca",
  "Set de 3: quiz, respuesta y tip de hidratación.", "Stories con flores de jacarandá.", desde="2026-09", months={9, 10, 11})
H("Tratamientos", "Detrás de escena: escaneo para alineadores",
  "Set de 3: escaneo, simulación del movimiento y la Dra. Echagüe explicando.", "Stories en video vertical.",
  desde="2026-06")
H("Tratamientos", "Caja de preguntas: implantes",
  "Set de 3: preguntas, respuestas del Dr. Bianchi y aclaración: cada caso se evalúa en consulta.",
  "Stories con retrato del Dr. Bianchi.", desde="2026-08")

# ======================================================================= FECHAS (evergreen, seasonal)
P("Fechas", "Fiestas: turrones, garrapiñadas y dientes",
  "Las fiestas traen comidas duras y pegajosas. Cuidado con los turrones y el maní con chocolate si tenés arreglos o "
  "coronas. Y el cepillo, también en vacaciones.", "Foto de una mesa navideña con turrones, en tonos cálidos.",
  "#Fiestas", months={12})
P("Fechas", "Verano: los labios también necesitan protector",
  "El sol del verano quema los labios. Protector labial con filtro y agua todo el día. Si aparece una lastimadura que no "
  "cura, consultá.", "Foto de un protector labial en la arena.", "#Verano", months={1, 2})
P("Fechas", "Día de la Mujer: cambios hormonales y encías",
  "Embarazo, anticonceptivos y menopausia cambian las encías. En el Día Internacional de la Mujer, un recordatorio: el "
  "control también es salud.", "Ilustración con flores y una sonrisa, paleta violeta y celeste.", "#DíaDeLaMujer",
  months={3})
P("Fechas", "Día del Padre: el control que siempre posterga",
  "Este domingo regalale el turno que viene postergando hace años. En serio: los hombres van menos al odontólogo y "
  "llegan más tarde.", "Foto de un papá y su hijo frente al espejo cepillándose.", "#DíaDelPadre", months={6})
P("Fechas", "Primavera: alergias y boca seca",
  "Los antialérgicos de primavera pueden secar la boca. Tomá agua seguido y no te olvides del hilo: con menos saliva, las "
  "caries avanzan más rápido.", "Foto de flores de jacarandá en la vereda de Av. Maipú.", "#Primavera", months={9, 10})
H("Fechas", "Feriado largo: cómo pedir turno",
  "Set de 3: la clínica cierra el feriado, WhatsApp con respuesta al día hábil siguiente y teléfono de urgencias.",
  "Stories con calendario y horarios.", months={5, 8, 11})
H("Fechas", "Vacaciones: el cepillo va en la valija",
  "Set de 3: checklist de la valija con cepillo, hilo y protector labial.", "Stories con foto de valija armada.",
  months={1, 2, 7})

# ======================================================================= DATED
DATED = [
    dict(fecha=(2025, 2, 27), f="P", p="Fechas", tema="Vuelta a clases 2025: el control antes de empezar",
         copy="La semana que viene empiezan las clases. Si los chicos no tuvieron el control del año, todavía hay turnos con "
              "la Dra. Russo a la tarde. También para adolescentes con brackets que necesitan ajuste.",
         tags="#SonrisaNorte #VueltaAClases #Odontopediatría", visual="Foto de mochilas y cepillos de colores sobre una mesa.",
         ocasion="Vuelta a clases (5/3)", que="Post con turnos de control para chicos."),
    dict(fecha=(2025, 3, 20), f="P", p="Fechas", tema="Día Mundial de la Salud Bucal 2025",
         copy="Hoy es el Día Mundial de la Salud Bucal. Un recordatorio simple: dos cepillados por día, hilo a la noche y un "
              "control cada seis meses. La salud empieza por la boca.",
         tags="#SonrisaNorte #DíaMundialDeLaSaludBucal", visual="Placa ilustrada con una sonrisa y el globo terráqueo.",
         ocasion="Día Mundial de la Salud Bucal", que="Post de prevención."),
    dict(fecha=(2025, 7, 18), f="P", p="Fechas", tema="Vacaciones de invierno 2025: turnos para chicos",
         copy="Arrancan las vacaciones de invierno: el mejor momento para el control de los chicos sin faltar al colegio. "
              "La Dra. Russo suma turnos a la mañana del 21 de julio al 1 de agosto.",
         tags="#SonrisaNorte #VacacionesDeInvierno #Odontopediatría",
         visual="Foto del consultorio infantil con juguetes y luz de mañana.",
         ocasion="Vacaciones de invierno (21/7 al 1/8)", que="Post con turnos de mañana para chicos."),
    dict(fecha=(2025, 8, 15), f="P", p="Fechas", tema="Día del Niño 2025: ¡feliz día a los más valientes!",
         copy="A todos los chicos que se sientan en el sillón aunque les dé un poquito de miedo: ¡feliz día! El domingo es "
              "su día. Gracias por cepillarse (casi) siempre.",
         tags="#SonrisaNorte #DíaDelNiño", visual="Ilustración de chicos sonriendo con cepillos de colores.",
         ocasion="Día del Niño (17/8)", que="Saludo. Sin promociones."),
    dict(fecha=(2025, 4, 15), f="H", p="Prevención", tema="Detrás de escena: llegó el panorámico digital",
         copy="Set de 3: el equipo llegando en caja, la instalación con el técnico y la primera prueba.",
         tags="", visual="Stories con fotos y video corto de la instalación.",
         ocasion="Instalación del panorámico digital", que="Historias de detrás de escena."),
    dict(fecha=(2025, 9, 18), f="P", p="Prevención", tema="Charla de salud bucal en el Jardín Los Ceibos de Florida",
         copy="La Dra. Russo visitó la sala de 5 del Jardín Los Ceibos para enseñar a cepillarse con un muñeco gigante. "
              "Gracias a las seños y a las familias por recibirnos.",
         tags="#SonrisaNorte #Odontopediatría #Florida",
         visual="Foto de la Dra. Russo con el muñeco y los chicos de espaldas (autorización del jardín).",
         ocasion="Charla en el Jardín Los Ceibos (16/9)", que="Post con fotos de la charla."),
    dict(fecha=(2025, 10, 3), f="P", p="Fechas", tema="Día del Odontólogo 2025: gracias, equipo",
         copy="Hoy es el Día del Odontólogo en Argentina. Gracias al Dr. Villar, a la Dra. Echagüe, al Dr. Bianchi, a la Dra. "
              "Russo y a la Dra. Méndez por cuidar la salud de tantas familias de Vicente López.",
         tags="#SonrisaNorte #DíaDelOdontólogo", visual="Foto grupal de los profesionales con ambo en la puerta de la clínica.",
         ocasion="Día del Odontólogo", que="Post institucional con el equipo."),
    dict(fecha=(2025, 10, 17), f="C", p="Fechas", tema="Día de la Madre 2025: las mamás también van al control",
         copy="Las mamás llevan a todos al dentista y se olvidan de ellas. Este domingo es su día: pasá las placas y "
              "mandáselo a la tuya.",
         tags="#SonrisaNorte #DíaDeLaMadre", visual="Carrusel 5 placas con frases de mamás pacientes (consentimiento).",
         ocasion="Día de la Madre (19/10)", que="Carrusel con frases de pacientes."),
    dict(fecha=(2025, 12, 23), f="H", p="Fechas", tema="Horarios de fiestas 2025",
         copy="Set de 3: 24 y 31 atendemos de 9 a 13; 25 y 1 cerrado; urgencias por WhatsApp. ¡Felices fiestas!",
         tags="", visual="Stories con calendario y foto del equipo con gorros.",
         ocasion="Fiestas", que="Historias con horarios."),
    dict(fecha=(2026, 2, 4), f="P", p="Tratamientos", tema="Escáner intraoral: impresiones sin pasta",
         copy="Desde esta semana tomamos las impresiones con un escáner intraoral: sin pasta, sin náuseas y con el modelo en "
              "3D en la pantalla. Lo usamos para coronas, placas y alineadores.",
         tags="#SonrisaNorte #EscánerIntraoral #Tecnología",
         visual="Foto del escáner en uso con la pantalla mostrando el modelo 3D (sin cara del paciente).",
         ocasion="Escáner intraoral en uso", que="Post de presentación."),
    dict(fecha=(2026, 2, 26), f="P", p="Fechas", tema="Vuelta a clases 2026: control y protector bucal",
         copy="El lunes 2 de marzo empiezan las clases. Control de los chicos con la Dra. Russo y, para los que hacen "
              "deporte, protector bucal a medida antes de la temporada.",
         tags="#SonrisaNorte #VueltaAClases", visual="Foto de mochila con protector bucal y botines.",
         ocasion="Vuelta a clases (2/3)", que="Post de control y protector bucal."),
    dict(fecha=(2026, 3, 3), f="P", p="Pacientes", tema="Desde este sábado, atendemos de 9 a 13",
         copy="Desde el sábado 7 de marzo la clínica abre también los sábados de 9 a 13, con turno previo. Controles, "
              "ortodoncia y odontología general para quienes no pueden venir en la semana. Pedí tu turno por WhatsApp.",
         tags="#SonrisaNorte #Sábados #Florida", visual="Foto de la puerta de la clínica con el cartel de horarios nuevo.",
         ocasion="Atención los sábados desde el 7/3", que="Post de anuncio."),
    dict(fecha=(2026, 3, 20), f="P", p="Fechas", tema="Día Mundial de la Salud Bucal 2026",
         copy="En el Día Mundial de la Salud Bucal, lo básico: dos cepillados por día, hilo a la noche y un control cada "
              "seis meses. Y si en la semana no llegás, ahora también atendemos los sábados de 9 a 13.",
         tags="#SonrisaNorte #DíaMundialDeLaSaludBucal", visual="Placa con sonrisa ilustrada y el horario de sábados.",
         ocasion="Día Mundial de la Salud Bucal", que="Post de prevención con recordatorio de los sábados."),
    dict(fecha=(2026, 4, 7), f="P", p="Equipo", tema="Bienvenida a la Dra. Mariana Quintana, periodoncista",
         copy="Se suma al equipo la Dra. Mariana Quintana, especialista en periodoncia. Atiende lunes y miércoles a la tarde y "
              "sábados a la mañana. Bienvenida, Mariana.",
         tags="#SonrisaNorte #EquipoSonrisaNorte #Periodoncia", visual="Retrato de la Dra. Quintana en el consultorio.",
         ocasion="Ingreso de la Dra. Quintana (6/4)", que="Post de bienvenida."),
    dict(fecha=(2026, 7, 17), f="P", p="Fechas", tema="Vacaciones de invierno 2026: turnos de mañana para chicos",
         copy="Del 20 al 31 de julio los chicos están de vacaciones. La Dra. Russo atiende a la mañana y también el sábado "
              "25. Pedí el turno por WhatsApp.",
         tags="#SonrisaNorte #VacacionesDeInvierno", visual="Foto de un nene con gorro de lana en la sala de espera.",
         ocasion="Vacaciones de invierno (20/7 al 31/7)", que="Post con turnos para chicos."),
    dict(fecha=(2026, 8, 14), f="P", p="Fechas", tema="Día del Niño 2026: dibujos de nuestros pacientes",
         copy="Este domingo es el Día del Niño. Lo festejamos con los dibujos que los chicos dejaron en la sala de espera "
              "este año. ¡Feliz día!",
         tags="#SonrisaNorte #DíaDelNiño", visual="Collage de dibujos de chicos (sin nombres completos).",
         ocasion="Día del Niño (16/8)", que="Post con dibujos de pacientes."),
    dict(fecha=(2026, 10, 3), f="P", p="Fechas", tema="Día del Odontólogo 2026: seis profesionales, un equipo",
         copy="Hoy, Día del Odontólogo, saludamos a los seis profesionales de Sonrisa Norte, con la Dra. Quintana "
              "celebrando su primer 3 de octubre con nosotros.",
         tags="#SonrisaNorte #DíaDelOdontólogo", visual="Foto grupal del equipo 2026 en la sala de espera.",
         ocasion="Día del Odontólogo", que="Post institucional (es sábado: sale a las 12)."),
    dict(fecha=(2026, 10, 16), f="C", p="Fechas", tema="Día de la Madre 2026: mamá y su sonrisa",
         copy="Este domingo es el Día de la Madre. Pasá para ver lo que nos contaron cinco mamás pacientes sobre cuidar la "
              "sonrisa de toda la familia.",
         tags="#SonrisaNorte #DíaDeLaMadre", visual="Carrusel 6 placas con retratos y frases (consentimiento).",
         ocasion="Día de la Madre (18/10)", que="Carrusel con testimonios."),
]

CAMPAIGN = {}

COMMENTS = [
    "Andrés: ok. Sin precios ni la palabra «promo», por favor.",
    "Andrés: aprobado. Que no se vea la cara del paciente en la foto clínica.",
    "Andrés: bien. Cambiá «indoloro» por «con anestesia local».",
    "Andrés: ok, pero aclará que cada caso se evalúa en consulta.",
    "Andrés: aprobado. Revisá la tilde en «odontólogo».",
    "Andrés: dale. Si nombra a un profesional, que lo lea antes de publicar.",
    "Andrés: ok. No pongamos «el mejor» ni «garantizado».",
    "Andrés: bien. La foto del consultorio que sea la nueva, no la de 2023.",
    "Andrés: aprobado. Sumá el WhatsApp de recepción al final.",
    "Andrés: ok. En los textos de la clínica, «odontólogo» y no «dentista».",
    "Andrés: me gusta. Esto podría ir también impreso en la sala de espera.",
    "Andrés: aprobado. El horario de la tarde es hasta las 20.",
    "Andrés: ok. Que no aparezca ningún dato de pacientes en las fotos.",
    "Andrés: perfecto así.",
    "Andrés: aprobado. Que salga a la tarde, a la mañana nadie lo ve.",
    "Andrés: ok. Sacá «sin dolor», poné «cómodo».",
    "Andrés: bien. Consultá con Romina si la paciente firmó el consentimiento.",
    "Andrés: aprobado. Cuidado con la palabra «cura».",
    "Romina: el consentimiento ya está firmado, lo escaneo y se los mando.",
    "Romina: ok. Si sale a la tarde, aviso en recepción para responder el WhatsApp.",
    "Romina: el número de WhatsApp correcto termina en 4418.",
    "Romina: confirmo que tenemos turnos esa semana, publiquen tranquilos.",
    "Romina: los pacientes preguntan mucho esto, buenísimo.",
    "Romina: chequeo las fotos con el archivo de consentimientos y les confirmo.",
    "Romina: ¿podemos sumar el enlace para pedir turno en la historia?",
    "Romina: si sale el lunes, aviso en recepción porque van a escribir.",
    "Romina: perfecto, lo comparto en el estado de WhatsApp de la clínica.",
    "Romina: ok de mi parte; falta el del doctor.",
    "Andrés: ok. Las fotos con chicos solo con autorización de los padres, como siempre.",
    "Andrés: aprobado. Nada de antes y después, como siempre.",
]


def _fechas():
    """'Fechas clave' tab: dated pieces, health days and holidays (the clinic closes, urgencies by WhatsApp)."""
    from .cli_banks import HOLIDAYS, dated
    extra = {
        dt.date(2025, 4, 7): ("Día Mundial de la Salud", "Sin pieza propia: se suma en historias."),
        dt.date(2025, 4, 14): ("Llega el panorámico digital", "Historias de detrás de escena el 15/4."),
        dt.date(2025, 8, 4): ("Sala de espera renovada", "Historias de la obra el 8/8."),
        dt.date(2025, 11, 14): ("Día Mundial de la Diabetes", "Post de diabetes y encías si entra en la grilla."),
        dt.date(2026, 3, 7): ("Primer sábado de atención (9 a 13)", "Historias desde recepción."),
        dt.date(2025, 9, 16): ("Charla en el Jardín Los Ceibos (sala de 5)", "Fotos para el post del 18/9."),
    }
    out = {}
    y, m = 2025, 1
    while (y, m) <= (2026, 11):
        rows = {}
        for d, it in dated("R6", y, m):
            rows[d] = (d, it.get("ocasion") or it["tema"], it.get("que") or it["tema"])
        for d, (a, b) in extra.items():
            if (d.year, d.month) == (y, m):
                rows.setdefault(d, (d, a, b))
        for h, name in HOLIDAYS.items():
            if (h.year, h.month) == (y, m) and h not in rows:
                nopub = (h.month, h.day) in ((3, 24), (4, 2))
                rows[h] = (h, name, "No se publica." if nopub else
                           "Feriado: la clínica cierra. Mensajes respondidos al día hábil siguiente; urgencias por WhatsApp.")
        out[(y, m)] = [rows[k] for k in sorted(rows)]
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


FECHAS = _fechas()

REPORT = {
    "redes_txt": "Instagram y Facebook",
    "derivados_title": "Turnos derivados a recepción",
    "der_range": (45, 85),
    "status_txt": "Reunión mensual por videollamada con el Dr. Villar y Romina.",
    "atencion": [("Turnos y disponibilidad", 0.38), ("Obras sociales y prepagas", 0.22), ("Precios de tratamientos", 0.16),
                 ("Urgencias", 0.10), ("Ortodoncia invisible", 0.08), ("Otros (CV, proveedores)", 0.06)],
    "why": {"Prevención": "Los consejos cortos y concretos (cantidades, tiempos, señales de alerta) se guardan y se comparten "
                          "por mensaje entre familiares.",
            "Tratamientos": "Las piezas que explican un tratamiento paso a paso generan preguntas y pedidos de turno por "
                            "WhatsApp.",
            "Equipo": "Ponerle cara a los profesionales genera confianza: los retratos reciben más comentarios que el "
                      "promedio de la cuenta.",
            "Pacientes": "Los testimonios con nombre y foto (siempre con consentimiento firmado) son los que más se "
                         "comparten.",
            "Fechas": "Las fechas con algo propio de la clínica para contar funcionan mejor que los saludos genéricos."},
    "lect": {"Carrusel": "Los paso a paso se guardan para consultarlos después: conviene sostener tres por mes.",
             "Post": "Los posts con una sola idea y una foto propia rinden más que las placas con mucho texto.",
             "Historias": "Las encuestas y cajas de preguntas suman respuestas y derivan turnos al WhatsApp.",
             "Reel": "El video corto funciona, pero no está en el abono."},
    "derivados_pool": ["{der} pedidos de turno derivados al WhatsApp de recepción con nombre y motivo, como acordamos con "
                       "Romina. {a} eran urgencias y se atendieron en el día. Ninguna consulta clínica se respondió por "
                       "redes."],
    "months": {
        (2025, 3): {
            "community": "Instagram crece más rápido que Facebook, empujado por los carruseles de prevención. Facebook "
                         "conserva un público de más de 50 años que es el que más pregunta por prótesis y coberturas por "
                         "mensaje directo.",
            "derivados": "{der} pedidos de turno derivados al WhatsApp de recepción con nombre y motivo, como acordamos con "
                         "Romina. {a} eran urgencias (dolor o golpe) y se atendieron en el día. Ninguna consulta clínica se "
                         "respondió por redes.",
            "learn": [("La vuelta a clases convoca", "El post del 27/2 sobre el control antes de clases trajo consultas de "
                       "familias nuevas. Proponemos repetir el aviso en las vacaciones de invierno, con turnos de mañana de "
                       "la Dra. Russo."),
                      ("Precios: explicar por qué no", "Un 16 % de los mensajes pregunta precios. Respondemos con la "
                       "plantilla acordada (se informan en la consulta). Proponemos una pieza que explique por qué cada "
                       "tratamiento se presupuesta después de evaluar.")],
            "next": ["Panorámica digital: historias de la instalación (15/4) y post de presentación cuando esté en uso.",
                     "Retratos del equipo: la Dra. Méndez, el Dr. Bianchi y las asistentes, Belén y Sofía.",
                     "Odontopediatría: primera visita antes del año y el consultorio infantil renovado en junio.",
                     "Día del Padre (20/6): post para que los papás hagan su control.",
                     "Grilla de abril aprobada el 28/03; el 2/4 no se publicó, como siempre."],
            "needs": ["Fecha de instalación del panorámico para las fotos.", "Consentimientos de los testimonios de abril.",
                      "Aprobación de cada grilla dentro de las 72 h."],
        },
        (2025, 6): {
            "community": "El anuncio de la panorámica digital trajo seguidores nuevos de Florida y Olivos. Facebook sigue "
                         "estable; los comentarios de pacientes mayores se concentran ahí, sobre todo en las piezas de "
                         "prótesis e implantes.",
            "derivados": "{der} pedidos de turno derivados a recepción. Desde que anunciamos el panorámico subieron los "
                         "pedidos de radiografía sola: los derivamos a la Dra. Méndez para control. {a} urgencias se "
                         "atendieron en el día.",
            "learn": [("La tecnología, contada para el paciente", "La panorámica funcionó mejor cuando contamos qué cambia "
                       "para el paciente (menos traslados, menos radiación) que cuando mostramos el equipo. Vamos a usar el "
                       "mismo enfoque con el consultorio infantil."),
                      ("Retratos del equipo", "Los posts con profesionales tienen más comentarios que el promedio. "
                       "Proponemos un retrato por mes hasta presentar a todo el equipo, con Romina incluida.")],
            "next": ["Vacaciones de invierno (18/7): turnos de mañana de la Dra. Russo del 21/7 al 1/8.",
                     "Día del Niño (15/8): saludo, sin promociones.",
                     "Consultorio infantil renovado: carrusel con fotos (falta la autorización de los padres).",
                     "Obras sociales y prepagas: post de preguntas frecuentes (falta definir qué coberturas nombrar).",
                     "Sala de espera nueva en agosto (historias de la obra) y charla en el Jardín Los Ceibos en septiembre."],
            "needs": ["Autorizaciones de los padres para las fotos del consultorio infantil.",
                      "Definir con Romina qué decimos sobre coberturas.", "Fotos de la sala de espera terminada."],
        },
        (2025, 9): {
            "resumen_extra": "En julio, el carrusel «El consultorio infantil por dentro» y el post «¿Atienden obras sociales "
                             "y prepagas?» no se aprobaron a tiempo: esperaban las autorizaciones de los padres y la revisión "
                             "de coberturas. Salieron el 5 y el 7 de agosto.",
            "community": "Facebook volvió a sumar seguidores en vacaciones de invierno: las familias comparten las piezas de "
                         "odontopediatría. En Instagram crecen los guardados de carruseles de cuidados.",
            "derivados": "{der} pedidos de turno derivados a recepción, con un pico en vacaciones de invierno por los turnos "
                         "de mañana para chicos. {a} urgencias se atendieron en el día. Ninguna consulta clínica se "
                         "respondió por redes.",
            "learn": [("Aprobaciones a tiempo", "Dos piezas de julio esperaban autorizaciones y la revisión de coberturas y "
                       "pasaron a agosto. Desde octubre marcamos en la grilla las piezas que necesitan consentimiento o "
                       "revisión, para que Romina las pida con tiempo."),
                      ("Odontopediatría convoca", "Las piezas de la Dra. Russo, la charla en el Jardín Los Ceibos y las "
                       "vacaciones de invierno trajeron familias nuevas. Proponemos sostener una pieza de chicos por mes.")],
            "next": ["Día del Odontólogo (3/10): ya publicado, con la foto de los profesionales.",
                     "Día de la Madre (17/10): carrusel con frases de mamás pacientes, con consentimiento.",
                     "Noviembre: diabetes y encías (Día Mundial de la Diabetes) y preguntas sobre blanqueamiento en historias.",
                     "Fiestas (23/12): historias con los horarios del 24 y el 31.",
                     "Grilla de octubre aprobada el 29/09, con las piezas que necesitan firma marcadas."],
            "needs": ["Consentimientos de las mamás para el 17/10.", "Horarios de fiestas confirmados.",
                      "Aprobación de cada grilla dentro de las 72 h."],
        },
        (2025, 12): {
            "community": "Instagram cerró el año con su mejor trimestre de crecimiento; Facebook se mantiene. Las fechas "
                         "propias (Día del Odontólogo, Día de la Madre con frases de pacientes) sumaron comentarios de "
                         "pacientes de muchos años.",
            "derivados": "{der} pedidos de turno derivados a recepción. En noviembre subieron las consultas por blanqueamiento "
                         "para las fiestas: todas se derivaron a evaluación previa. {a} urgencias, atendidas en el día.",
            "learn": [("Fechas propias, no saludos", "El Día del Odontólogo con la foto del equipo rindió más que los saludos "
                       "genéricos. Para 2026 proponemos menos saludos y más fechas con algo de la clínica para contar."),
                      ("Consentimientos ordenados", "Desde octubre las piezas con pacientes llegan marcadas en la grilla y "
                       "Romina pide las firmas con tiempo: en el trimestre no quedó ninguna pieza sin aprobar.")],
            "next": ["Febrero: llega el escáner intraoral; post e historias de la impresión digital.",
                     "Vuelta a clases (26/2): control de chicos y protector bucal para el deporte.",
                     "Sábados de 9 a 13 desde el 7/3: anuncio el 3/3 y recordatorio en el Día Mundial de la Salud Bucal (20/3).",
                     "Recordatorios de control por WhatsApp desde febrero: carrusel explicativo.",
                     "Grilla de enero aprobada el 30/12."],
            "needs": ["Fecha de llegada del escáner para las fotos.", "Horario de sábados y profesionales que atienden.",
                      "Texto del recordatorio de WhatsApp aprobado."],
        },
        (2026, 3): {
            "community": "Marzo fue el mes de más crecimiento del trimestre: el anuncio de los sábados se compartió entre "
                         "vecinos de Florida y Munro. El escáner intraoral generó preguntas de pacientes con prótesis en "
                         "Facebook.",
            "derivados": "{der} pedidos de turno derivados a recepción, muchos para los nuevos sábados. {a} urgencias se "
                         "atendieron en el día. Las consultas por coberturas se responden con la plantilla: depende de "
                         "cada plan.",
            "learn": [("Los sábados, la noticia", "El anuncio del 3/3 trajo la mayor cantidad de pedidos de turno por "
                       "WhatsApp del trimestre y el primer sábado se llenó. Conviene repetirlo en abril contando quién "
                       "atiende cada sábado."),
                      ("Tecnología con paciente", "El escáner se entendió mejor en las historias del 9/3 y en el testimonio "
                       "de Pablo (28/3) que en el post de presentación. Proponemos contar la tecnología siempre desde el "
                       "paciente.")],
            "next": ["Abril: se sumó la Dra. Mariana Quintana (periodoncia); bienvenida el 7/4 y serie de encías en mayo.",
                     "Sábados: caja de preguntas en historias y post para coordinar los controles de toda la familia.",
                     "Encuesta de satisfacción a pacientes en abril; resultados en mayo.",
                     "Junio: sensibilidad dental con el frío. Grilla de abril aprobada el 31/03."],
            "needs": ["Fotos de un sábado de atención para historias.", "Consentimientos para los testimonios de periodoncia.",
                      "Preguntas de la encuesta de satisfacción aprobadas."],
        },
        (2026, 6): {
            "community": "La llegada de la Dra. Quintana y los sábados sostuvieron el crecimiento de Instagram. Facebook "
                         "sigue estable y es donde más se comparten los testimonios de pacientes mayores.",
            "derivados": "{der} pedidos de turno derivados a recepción, que ahora atienden Romina y Micaela. Crecieron las "
                         "consultas de periodoncia por la Dra. Quintana. {a} urgencias se atendieron en el día.",
            "learn": [("La encuesta habló", "Respondieron 240 pacientes: lo mejor valorado es el trato y la puntualidad, y "
                       "lo más pedido, más turnos a la tarde. Proponemos contar en redes qué se hace con cada pedido."),
                      ("Periodoncia, tema nuevo", "Las piezas de encías de la Dra. Quintana tienen muchas preguntas en "
                       "historias. Proponemos una serie de tres piezas en el próximo trimestre con su testimonio de paciente.")],
            "next": ["Vacaciones de invierno (17/7): turnos de mañana para chicos del 20 al 31/7 y el sábado 25.",
                     "Día del Niño (14/8): dibujos de los chicos de la sala de espera.",
                     "Contención y higiene con brackets: serie con la Dra. Echagüe.",
                     "Testimonios de Ana (periodoncia) y Ricardo (prótesis), con consentimiento.",
                     "Grilla de julio aprobada el 26/06."],
            "needs": ["Dibujos de los chicos con autorización de los padres.", "Consentimientos de Ana y Ricardo.",
                      "Fotos de la Dra. Echagüe para la serie de contención."],
        },
        (2026, 9): {
            "community": "Las vacaciones de invierno y el Día del Niño trajeron seguidores nuevos de familias jóvenes. "
                         "Instagram ya duplica el ritmo de crecimiento de Facebook, que sigue siendo la red de los pacientes "
                         "de más de 60.",
            "derivados": "{der} pedidos de turno derivados a recepción; los sábados ya son un tercio de los pedidos. {a} "
                         "urgencias se atendieron en el día. Ninguna consulta clínica se respondió por redes.",
            "learn": [("Testimonios con historia", "Los testimonios de Ana, Ricardo y Camila, con nombre, edad y una frase "
                       "propia, fueron de lo más compartido. Conviene sumar uno por mes, siempre con la firma previa."),
                      ("Seis meses de sábados", "Más de 600 pacientes se atendieron los sábados desde marzo. Proponemos "
                       "contarlo en un carrusel y definir con la clínica si en 2027 se suma un sábado a la tarde.")],
            "next": ["Día del Odontólogo (3/10): publicado el sábado, con los seis profesionales.",
                     "Día de la Madre (16/10): carrusel con testimonios de mamás pacientes.",
                     "Blanqueamiento antes de las fiestas: post en noviembre, siempre con evaluación previa.",
                     "Noviembre: propuesta de calendario 2027 para revisar en la reunión mensual.",
                     "Grilla de octubre aprobada el 29/09."],
            "needs": ["Consentimientos de las mamás para el 16/10.", "Definir los horarios de diciembre.",
                      "Comentarios sobre el calendario 2027."],
        },
    },
}
