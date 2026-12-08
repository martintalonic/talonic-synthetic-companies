"""Brote Sur (01): key threads, proposals of 2026 (briefs that came by mail, Valeria's OK for every proposal over
ARS 10 million, the send with the Drive PDF attached and the client's answer). Dates: propuestas.csv, proyectos.csv,
the project trackers and the proposals themselves (meetings and deadlines they quote)."""
from .correo_k_base import (AGUS, AND_COMPRAS, BRUNO_S, CARO, CSANZ, ELENA, ERNESTO, EZEQUIEL, FACU, FARIAS, FIBANEZ,
                            GABI, GOCAMPO, GONZALO, HECTOR, JULI, JULI_EN, LAURA, LBASSI, LESCANO, LORENA, LVIDAL,
                            MALENA, MARTA_C, MARTIN_E, MARTINA, MEGAN_S, MOCAMPO, MONICA, NAHUEL, P, PAU, PILAR,
                            PIRIARTE, PVICENTE, RAMIRO, SILVIA, SILVINA, SOFIA_K, TYLER, VALE, Thread, approval, at,
                            drive, lab, prop_pdf)
from .correo_k_prop25 import BT, PT

ROBERTO = P("Roberto Vicente", "roberto@pastasdonvicente.com.ar", "gmail", "es",
            "Roberto Vicente\nGerente General | Pastas Don Vicente S.A.")
CARLA_M = P("Carla Michel", "cmichel@bodegaloscardos.com.ar", "outlook", "es", "Carla Michel\nEnoturismo | Bodega Los Cardos")
MABAL = P("Martín Abal", "mabal@estudioferrari.com.ar", "gmail", "es",
          "Cdor. Martín Abal\nSocio | Estudio Ferrari & Asociados")
JORDI = P("Jordi Sanchis", "jordi@bitlletapps.es", "gmail", "es", "Jordi Sanchis\nBitllet Apps · València")
MATIAS_F = P("Matías Ferrero", "matias@gimnasiospulso.com.ar", "gmail", "es", "Matías Ferrero\nGerente de Operaciones | Gimnasios Pulso")
PITURBE = P("Pablo Iturbe", "pablo@opticamirada.com.ar", "outlook", "es", "Pablo Iturbe\nSocio | Óptica Mirada")
DMONTES = P("Diego Montes", "dmontes@ferreteriaombu.com.ar", "outlook", "es",
            "Diego Montes\nSistemas y e-commerce\nFerretería Industrial Ombú S.A.")
PITURRALDE = P("Patricia Iturralde", "administracion@losaromos.edu.ar", "outlook", "es",
               "Patricia Iturralde\nAdministradora\nColegio Bilingüe Los Aromos")
FOYOLA = P("Federico Oyola", "administracion@patasveterinaria.com.ar", "gmail", "es")
ABRIL = P("Abril Sández", "abril@maleva.com.ar", "gmail", "es")

B26 = {
    "P-26-01": "Clientes/Colegio Los Aromos/Sitio web 2026/Requerimientos nuevo sitio web - Colegio Los Aromos (ene 2026).docx",
    "P-26-02": "Clientes/Bodega Cuesta Alta/Vendimia 2026/Brief Vendimia 2026 - Bodega Cuesta Alta.pdf",
    "P-26-03": "Clientes/Grupo Ribera/RIBERA SUR - Lanzamiento/RS_Brief lanzamiento comercial_feb26.pdf",
    "P-26-06": "Clientes/Northfield Outdoor (USA)/2026 Summer social/NF_SU26_Agency brief_BroteSur.pdf",
    "P-26-08": "Clientes/Kunan Tech/App launch 2026/Kunan_Brief agencia_lanzamiento app v1.2.docx",
    "P-26-09": "Clientes/Lácteos del Plata/Día del Niño 2026/BRIEF DIA DEL NIÑO 2026_LDP.pdf",
    "P-26-10": "Clientes/Cooperativa La Unión/Memoria 2025/Pedido de presupuesto - Memoria y Balance 2025.docx",
    "P-26-11": "Clientes/Mar Abierto Estudio (Valencia)/Obra Abierta - kit app/Brief kit de marca Obra Abierta.docx",
    "P-26-13": "Clientes/Andina Farma/Dermandi - packaging/Brief Packaging Línea Dermocosmética DERMANDI.pdf",
    "P-26-15": "Clientes/Northfield Outdoor (USA)/Holiday 2026/Northfield Holiday 2026 - creative brief.pdf",
    "P-26-16": "Clientes/Gimnasios Pulso/Verano 2027/Brief Campaña Verano 2027 - PULSO.docx",
}


def brief(pid):
    return drive(B26[pid])


def firmado(rel):
    return drive("Contratos/Clientes/" + rel)


# =================================================================== P-26-02 · Cuesta Alta, Vendimia 2026
def p26_02():
    b = BT("CORREO-BRIEF-P-26-02", "Brief Vendimia 2026", "P-26-02",
           nota="Brief de Ramiro por mail (PDF). Reunión en la bodega el jueves 8/1/2026.")
    b.add(RAMIRO, [AGUS], at("2026-01-05", "17:32"), cc=[ELENA, JULI], att=[brief("P-26-02")], body="""
Hola Agustina, feliz año!

Te mando el brief de la Vendimia 2026. Este año suman dos cosas: los almuerzos de cosecha de los viernes y el Primer Corte, el malbec de cosecha temprana (2.400 botellas numeradas).

¿Pueden venir a la bodega el jueves 8? Elena quiere mostrarles la parcela 2, que es donde arrancamos la cosecha.

Saludos,
Ramiro
""")
    b.add(AGUS, [RAMIRO], at("2026-01-05", "18:10"), cc=[ELENA, JULI], body="""
Feliz año, Ramiro!

Gracias. El jueves 8 estamos en la bodega a las 10 con Rocío. La propuesta te la mandamos el miércoles 14.

Agustina
""")
    a1 = approval("PROP-26-02-v1", AGUS, at("2026-01-13", "18:44"), at("2026-01-14", "09:12"), """
Vale, te paso para tu OK la propuesta de Vendimia 2026 para Cuesta Alta. Es la segunda temporada de «Subí a la cosecha», ahora con los viernes de cosecha y el Primer Corte.

2 jornadas de fotos, 6 reels de «Manos de cosecha», 16 piezas (con vía pública en Mendoza), la landing de reservas y el material de bodega. Total: $ 23.069.000 + IVA.

Ramiro no nos dio un tope, pero el año pasado cerramos en 16,8 M. Puede que pidan ajustar.

Agus
""", """
OK. Si piden bajar, la vía pública es lo primero que sale: con la pauta en Meta y Google les rinde más.

V.
""", subject="OK propuesta Vendimia 2026 Cuesta Alta")
    a2 = approval("PROP-26-02-v2", AGUS, at("2026-01-26", "19:02"), at("2026-01-27", "08:51"), """
Vale, va la v2 de Cuesta Alta después de la llamada con Ramiro del jueves:

- Sale la vía pública.
- Reels: de 6 a 4. El quinto va por el abono, con la adenda del 15/1.
- Piezas: de 16 a 14.

Queda en $ 21.000.000 + IVA, que es el número que tiene Ramiro. La mando hoy a la mañana.

Agus
""", """
OK, mandala.

V.
""", subject="OK v2 Vendimia 2026")
    t = PT("CORREO-P-26-02", "Propuesta Vendimia 2026 - Cuesta Alta", "PROP-26-02-v1;PROP-26-02-v2;P-26-02",
           nota="v1 23.069.000 (14/1/2026) reemplazada por v2 21.000.000 (27/1). La v2 pide aprobación «hasta el lunes "
                "9/2, por mail»; Ramiro aprueba el martes 10/2 a la tarde.")
    t.add(AGUS, [RAMIRO], at("2026-01-14", "11:05"), cc=[ELENA, JULI], att=[prop_pdf("PROP-26-02-v1")], body="""
Hola Ramiro, ¿cómo estás?

Gracias por la recorrida del jueves, y a Elena por el almuerzo. Te mando la propuesta de Vendimia 2026.

Seguimos con «Subí a la cosecha» y la llevamos a los viernes: dos jornadas de fotos (cosecha de Primer Corte, almuerzo y equipo), 6 reels de «Manos de cosecha», 16 piezas para redes, vinotecas y vía pública en Mendoza, la actualización de la landing con los turnos de los viernes y la preventa de Primer Corte, y el material para la bodega.

La inversión es de $ 23.069.000 + IVA. La pauta en Meta y Google va aparte, como el año pasado; Florencia les arma el plan.

Para salir al aire el 23/2 necesitaríamos la aprobación la semana del 26/1.

Saludos,
Agustina
""")
    t.add(RAMIRO, [AGUS], at("2026-01-21", "13:26"), cc=[ELENA, JULI], body="""
Agustina, buen día.

La vio el directorio ayer. Les encantó, pero el número no entra: tengo aprobados 21 M para la campaña. ¿Podemos hablar mañana y vemos qué sacar?

Saludos,
Ramiro
""")
    t.add(AGUS, [RAMIRO], at("2026-01-27", "10:14"), cc=[ELENA, JULI], att=[prop_pdf("PROP-26-02-v2")], body="""
Hola Ramiro,

Como hablamos el jueves, te mando la versión 2:

- Sale la vía pública. La pauta digital cubre Mendoza.
- Reels: de 6 a 4. El quinto episodio lo hacemos dentro del abono, como quedó en la adenda del 15/1.
- Piezas: de 16 a 14, para redes y vinotecas.

El total queda en $ 21.000.000 + IVA. Necesitaríamos la aprobación hasta el lunes 9/2, por mail, para llegar con la primera jornada de fotos a la cosecha de la parcela 2.

Saludos,
Agustina
""")
    t.add(RAMIRO, [AGUS], at("2026-02-10", "18:40"), cc=[ELENA, JULI], body="""
Agustina, perdón la demora: el directorio se juntó recién hoy.

Aprobamos la versión 2 por $ 21.000.000 + IVA. Arranquemos.

Ramón dice que la parcela 2 se cosecha el martes 17, aunque sea Carnaval. ¿Llegan?

Saludos,
Ramiro
""")
    t.add(AGUS, [RAMIRO], at("2026-02-10", "19:05"), cc=[ELENA, JULI], body="""
Buenísimo, Ramiro, gracias!

El martes 17 estamos en Perdriel con Gastón, Rocío y Nicolás. Mañana te llega la factura del anticipo.

Agustina
""")
    return [b, a1, a2, t]


# =================================================================== P-26-01 · Colegio Los Aromos, sitio web
def p26_01():
    b = BT("CORREO-BRIEF-P-26-01", "Invitación a cotizar: nuevo sitio web del Colegio Los Aromos", "P-26-01",
           nota="Documento de requerimientos para proveedores invitados (Word). Propuestas hasta el martes 20/1/2026.")
    b.add(MONICA, [JULI], at("2026-01-12", "18:40"), att=[brief("P-26-01")], body="""
Estimada Julieta:

Como le adelanté por teléfono, el Colegio está renovando su sitio web institucional. Adjunto el documento de requerimientos que estamos enviando a las agencias invitadas.

Recibimos las propuestas hasta el martes 20 de enero. La Comisión Directiva las evalúa en su reunión del 27.

Cualquier consulta, quedo a disposición.

Saludos cordiales,
Mónica Duarte
""")
    b.add(JULI, [MONICA], at("2026-01-13", "09:22"), cc=[FACU], body="""
Mónica, buen día. Muchas gracias por la invitación.

La propuesta la arma Facundo Romero, que está en copia. Si les parece, el jueves 15 pasa por el colegio para ver con usted el formulario de admisión.

Saludos,
Julieta
""")
    a1 = approval("PROP-26-01-v1", FACU, at("2026-01-19", "17:36"), at("2026-01-19", "18:02"), """
Vale, para tu OK: propuesta del sitio web para el Colegio Los Aromos. Es la licitación de la que te habló Julieta (cierra mañana).

Sitio institucional con CMS, versión completa en inglés, formulario de admisión con agenda de visitas y la carga inicial de contenidos. $ 14.615.000 + IVA, con la bonificación por institución educativa ya aplicada (1.125.000).

Facundo
""", """
OK. Que la bonificación se vea en la tabla, no solo en el total.

V.
""", subject="OK propuesta web Los Aromos")
    a2 = approval("PROP-26-01-v2", FACU, at("2026-01-29", "18:20"), at("2026-01-30", "09:05"), """
Vale, la v2 de Los Aromos, después de lo que pidió la Comisión Directiva:

- Inglés solo en Home y Admisiones (de 30 a 10 horas).
- Sale la carga inicial: la hacen ellos, y sumamos dos encuentros de capacitación.

Queda en $ 13.300.000 + IVA, con la bonificación.

Facundo
""", """
OK.

V.
""", subject="OK v2 web Los Aromos")
    t = PT("CORREO-P-26-01", "Propuesta nuevo sitio web - Colegio Bilingüe Los Aromos", "PROP-26-01-v1;PROP-26-01-v2;P-26-01",
           nota="v1 14.615.000 (20/1/2026) reemplazada por v2 13.300.000 (30/1), aprobada el 9/2. Las dos con "
                "bonificación por institución educativa.")
    t.add(FACU, [MONICA], at("2026-01-20", "12:48"), cc=[JULI], att=[prop_pdf("PROP-26-01-v1")], body="""
Estimada Mónica:

Le envío nuestra propuesta para el nuevo sitio web del Colegio, según el documento de requerimientos.

Incluye el sitio institucional en un gestor de contenidos, la versión completa en inglés, el formulario de admisión con agenda de visitas y la carga inicial de los contenidos. La inversión es de $ 14.615.000 + IVA, con la bonificación para instituciones educativas ya aplicada.

Quedo a disposición para presentarla a la Comisión Directiva si lo consideran útil.

Saludos cordiales,
Facundo Romero
""")
    t.add(MONICA, [FACU], at("2026-01-27", "20:12"), cc=[JULI], body="""
Facundo, buenas noches.

La Comisión Directiva vio hoy las propuestas y la de ustedes quedó entre las dos finalistas. Antes de decidir nos piden dos ajustes:

1. El inglés, solo para Home y Admisiones. El resto del sitio lo traduciremos nosotros más adelante.
2. La carga de contenidos la hacemos con la secretaría, pero necesitamos que nos capaciten.

¿Podrían enviarnos una versión ajustada esta semana?

Saludos cordiales,
Mónica
""")
    t.add(FACU, [MONICA], at("2026-01-30", "11:30"), cc=[JULI], att=[prop_pdf("PROP-26-01-v2")], body="""
Estimada Mónica:

Le envío la versión 2 con los dos ajustes:

- Versión en inglés de Home y Admisiones.
- Sin la carga inicial; sumamos dos encuentros de capacitación para la secretaría.

El total queda en $ 13.300.000 + IVA, con la bonificación. Si la aprueban la semana que viene, el sitio estaría en línea a fines de abril, antes de la apertura de las inscripciones.

Saludos cordiales,
Facundo Romero
""")
    t.add(MONICA, [FACU], at("2026-02-09", "13:02"), cc=[JULI, PITURRALDE], body="""
Facundo:

Le confirmo que la Comisión Directiva aprobó su propuesta (versión 2) por $ 13.300.000 + IVA. Patricia Iturralde, nuestra administradora, está en copia por la facturación: la Asociación Civil es exenta de IVA.

¿Podemos coordinar la primera reunión de trabajo para la semana próxima?

Saludos cordiales,
Mónica Duarte
""")
    return [b, a1, a2, t]



# =================================================================== Pastas Don Vicente: four proposals, none accepted
def don_vicente():
    a9 = approval("PROP-X-09", FACU, at("2026-01-20", "18:15"), at("2026-01-21", "08:40"), """
Vale, para tu OK: sitio web para Pastas Don Vicente (fábrica en Villa Urquiza y tres locales). Fuimos a la fábrica el 14 con Paula y Roberto Vicente.

Sitio de 7 secciones con catálogo de 45 productos, jornada de fotos, textos y SEO. $ 11.500.000 + IVA.

Facundo
""", """
OK. Preguntales si piensan vender online: si es así, que no lo armen dos veces.

V.
""", subject="OK propuesta web Don Vicente")
    t9 = PT("CORREO-PROP-X-09", "Propuesta sitio web - Pastas Don Vicente", "PROP-X-09",
            nota="PROP-X-09 rechazada el 3/2/2026: Paula quiere vender online y ordenar las redes antes que un sitio "
                 "institucional. Siguen PROP-X-21 (redes) y PROP-X-01 (sitio con tienda): no son versiones de esta.")
    t9.add(FACU, [PVICENTE], at("2026-01-21", "12:20"), cc=[ROBERTO, JULI], att=[prop_pdf("PROP-X-09")], body="""
Hola Paula, ¿cómo estás?

Gracias por recibirnos en la fábrica. Como quedamos, te mando la propuesta para el sitio web de Don Vicente: siete secciones, el catálogo con los 45 productos, una jornada de fotos en la fábrica y en el local, y los textos con SEO para que los encuentren por «pastas frescas en Villa Urquiza».

La inversión es de $ 11.500.000 + IVA.

Saludos,
Facundo
""")
    t9.add(PVICENTE, [FACU], at("2026-02-03", "10:48"), cc=[ROBERTO, JULI], body="""
Hola Facundo,

Gracias por la propuesta. Lo hablamos con Roberto y por ahora no vamos con un sitio así: lo que nos piden los clientes es comprar online, y un catálogo solo no nos cambia nada. Además, primero queremos ordenar las redes, que las manejamos nosotros como podemos.

¿Puede venir alguien a la fábrica a charlarlo? Mañana miércoles estamos los dos.

Saludos,
Paula
""")
    t9.add(FACU, [PVICENTE], at("2026-02-03", "11:15"), cc=[ROBERTO, JULI], body="""
Paula, entendido. Mañana a las 15 va Julieta, que está en copia, para hablar de redes. Lo de la tienda online lo ve Agustina, que les escribe para pasar el jueves.

Saludos,
Facundo
""")
    a21 = approval("PROP-X-21", JULI, at("2026-02-09", "19:30"), at("2026-02-10", "08:55"), """
Vale, va para tu OK la propuesta de redes para Don Vicente, de la reunión del miércoles en la fábrica: 5 meses de abono estándar (marzo a julio), 6 reels de recetas, estrategia, una jornada de fotos y plantillas para los locales. $ 29.500.000 + IVA.

Agus les cotiza aparte el sitio con tienda online.

Julieta
""", """
OK. Es mucho junto para una pyme familiar: ofreceles arrancar con menos meses si les parece alto.

V.
""", subject="OK propuesta redes Don Vicente")
    t21 = PT("CORREO-PROP-X-21", "Propuesta gestión de redes - Pastas Don Vicente", "PROP-X-21",
             nota="PROP-X-21 rechazada el 20/2/2026 por precio. No es versión de PROP-X-09 ni de PROP-X-01.")
    t21.add(JULI, [PVICENTE], at("2026-02-10", "11:40"), cc=[ROBERTO], att=[prop_pdf("PROP-X-21")], body="""
Hola Paula y Roberto,

Gracias por la reunión del miércoles. Les mando la propuesta para la gestión de las redes de Don Vicente: estrategia y calendario, cinco meses de abono de marzo a julio (12 a 16 piezas por mes, Instagram y Facebook), 6 reels de recetas grabados en la fábrica, una jornada de fotos y plantillas para que cada local publique sus avisos.

La idea de fondo es la que salió en la charla: que el fin de semana se piense el jueves. La inversión total es de $ 29.500.000 + IVA. Si les resulta alto, podemos arrancar con menos meses.

El sitio con tienda online se los cotiza Agustina por separado.

Saludos,
Julieta
""")
    t21.add(PVICENTE, [JULI], at("2026-02-20", "16:32"), cc=[ROBERTO], body="""
Hola Julieta,

Lo estuvimos mirando con Roberto y con los números de la fábrica. Es más de lo que podemos poner este año en marketing, sobre todo si después sumamos la tienda.

Por ahora lo seguimos haciendo nosotros. Gracias por el tiempo, de verdad.

Saludos,
Paula
""")
    t21.add(JULI, [PVICENTE], at("2026-02-20", "17:05"), cc=[ROBERTO], body="""
Gracias, Paula, entendido. Si más adelante quieren retomarlo con un alcance más chico, me escriben.

Saludos,
Julieta
""")
    a1 = approval("PROP-X-01", AGUS, at("2026-02-11", "18:25"), at("2026-02-11", "19:10"), """
Vale, para tu OK: sitio con tienda online para Don Vicente. Fui ayer a la fábrica con Paula y Roberto: toman los pedidos por mensajes al celular de cada local y quieren vender por internet.

Sitio y tienda (catálogo de 45 productos, carrito, pago, zonas de envío y retiro en local), dos jornadas de fotos, textos y fichas, carga de los productos y capacitación. $ 23.200.000 + IVA.

Agus
""", """
OK. Julieta ya les mandó la de redes: aclarales que son dos cosas separadas y que pueden empezar por una.

V.
""", subject="OK propuesta tienda online Don Vicente")
    t1 = PT("CORREO-PROP-X-01", "Propuesta sitio web + tienda online - Pastas Don Vicente", "PROP-X-01",
            nota="PROP-X-01 sin respuesta: dos seguimientos de Agustina (26/2 y 12/3/2026). No es versión de PROP-X-09.")
    t1.add(AGUS, [PVICENTE], at("2026-02-12", "12:35"), cc=[ROBERTO, JULI], att=[prop_pdf("PROP-X-01")], body="""
Hola Paula y Roberto,

Gracias por recibirme el jueves. Les mando la propuesta para el sitio con tienda online: catálogo de los 45 productos, carrito, medios de pago, zonas de envío y retiro en el local, dos jornadas de fotos, fichas de producto y SEO, la carga inicial y dos encuentros de capacitación para el equipo.

La inversión es de $ 23.200.000 + IVA. Es independiente de la propuesta de redes que les mandó Julieta: pueden empezar por una de las dos.

Si pueden, mándenme comentarios antes del viernes 20.

Saludos,
Agustina
""")
    t1.add(AGUS, [PVICENTE], at("2026-02-26", "10:12"), cc=[ROBERTO, JULI], body="""
Hola Paula, ¿pudieron ver la propuesta de la tienda online? Si les sirve, la repasamos en una llamada corta.

Saludos,
Agustina
""")
    t1.add(AGUS, [PVICENTE], at("2026-03-12", "11:48"), cc=[ROBERTO, JULI], body="""
Hola Paula, te escribo de nuevo por la tienda online. Si por ahora no avanzan, avisame así la cierro de nuestro lado.

Saludos,
Agustina
""")
    a22 = approval("PROP-X-22", JULI, at("2026-05-22", "18:50"), at("2026-05-22", "19:32"), """
Vale, Roberto Vicente me llamó el lunes: quieren retomar las redes para el invierno. Le armé una propuesta reducida: 5 meses de abono (junio a octubre) y una jornada de fotos de productos de invierno, sin reels. $ 23.300.000 + IVA.

La mando mañana.

Julieta
""", """
OK. Es su tercera propuesta en el año: si esta tampoco, no insistamos más.

V.
""", subject="OK propuesta redes Don Vicente (mayo)")
    t22 = PT("CORREO-PROP-X-22", "Propuesta redes junio a octubre - Pastas Don Vicente", "PROP-X-22",
             nota="PROP-X-22 rechazada el 3/6/2026. Es la cuarta propuesta a Don Vicente en el año; no es versión de PROP-X-21.")
    t22.add(JULI, [ROBERTO], at("2026-05-23", "10:15"), cc=[PVICENTE], att=[prop_pdf("PROP-X-22")], body="""
Hola Roberto,

Gracias por el llamado del lunes. Como hablamos, te mando una propuesta más acotada para las redes: cinco meses de abono, de junio a octubre, y una jornada de fotos con los productos de invierno. Dejamos afuera los reels y las plantillas.

Para el Día del Padre armamos «la pasta del domingo», con reservas de rellenas por mensaje. La inversión es de $ 23.300.000 + IVA. Si les cierra, confírmennos por mail antes del viernes 29 y arrancamos el 1 de junio.

Saludos,
Julieta
""")
    t22.add(ROBERTO, [JULI], at("2026-06-03", "09:20"), cc=[PVICENTE], body="""
Julieta, buen día.

Gracias por la propuesta. Lo hablé con mi hermana y con el contador: con las ventas como están este año no podemos tomar un abono fijo. Lo vamos a hacer con un sobrino que estudia diseño.

Te pido disculpas por la demora en contestar.

Roberto
""")
    return [a9, t9, a21, t21, a1, t1, a22, t22]


# =================================================================== PROP-X-16 · Bodega Los Cardos (rejected)
def x16():
    a = approval("PROP-X-16", FACU, at("2026-02-13", "17:40"), at("2026-02-13", "18:22"), """
Vale, para tu OK: sitio con tienda y reservas para Bodega Los Cardos (Cafayate). La videollamada fue el jueves 5 con Federico Arias y Carla Michel.

Sitio institucional, tienda de vinos con control de edad, reservas de visitas, versión en inglés, una jornada de fotos y las fichas de 18 etiquetas. $ 25.400.000 + IVA. La mando el lunes.

Facundo
""", """
OK. El lunes es Carnaval: mandala igual, pero no esperes respuesta hasta el miércoles.

V.
""", subject="OK propuesta web Los Cardos")
    t = PT("CORREO-PROP-X-16", "Propuesta sitio web, reservas y tienda online - Bodega Los Cardos", "PROP-X-16",
           nota="PROP-X-16 (lunes de Carnaval 16/2/2026) rechazada el 27/2: el grupo dueño de la bodega definió un "
                "proveedor único de tiendas online para todas sus marcas.")
    t.add(FACU, [FARIAS], at("2026-02-16", "10:30"), cc=[CARLA_M, JULI], att=[prop_pdf("PROP-X-16")], body="""
Federico, buen día.

Como quedamos en la videollamada, te mando la propuesta para el nuevo sitio de la bodega: sitio institucional, tienda online de vinos con control de edad, reservas de visitas y degustaciones con cupos, versión completa en inglés, una jornada de fotos en el viñedo y las fichas técnicas de las 18 etiquetas.

La inversión es de $ 25.400.000 + IVA. Sé que hoy es feriado: la vemos cuando puedan.

Saludos,
Facundo Romero
""")
    t.add(FARIAS, [FACU], at("2026-02-27", "12:14"), cc=[CARLA_M, JULI], body="""
Facundo, buenas tardes.

Te agradezco la propuesta, muy completa. Te cuento que el grupo al que pertenece la bodega definió esta semana un único proveedor para las tiendas online de todas sus marcas, así que el sitio lo vamos a hacer con ellos.

Quedamos en contacto para lo de enoturismo, que Carla sigue manejando por su cuenta.

Saludos,
Federico Arias
""")
    return [a, t]


# =================================================================== P-26-03 · Grupo Ribera, lanzamiento Ribera Sur
def p26_03():
    b = BT("CORREO-BRIEF-P-26-03", "Brief lanzamiento Ribera Sur", "P-26-03",
           nota="Brief de Lorena (PDF). Reunión en Nordelta el jueves 19/2/2026.")
    b.add(LORENA, [FACU], at("2026-02-13", "12:18"), cc=[MOCAMPO, JULI], att=[brief("P-26-03")], body="""
Facundo, buen día:

Te adjunto el brief del lanzamiento comercial de Ribera Sur, el desarrollo sobre la costanera de Quilmes. La preventa va de abril a junio y la sala de ventas abre en el lote a principios de mayo.

Lo repasamos el jueves 19 a las 10 en Nordelta, con Martín y con Paula Iriarte, que trae los planos y las tipologías.

Saludos,
Lorena
""")
    b.add(FACU, [LORENA], at("2026-02-13", "12:40"), cc=[MOCAMPO, JULI], body="""
Lorena, recibido. El jueves 19 a las 10 estamos con Tomás. Florencia les prepara aparte el plan de pauta.

Saludos,
Facundo
""")
    a1 = approval("PROP-26-03-v1", FACU, at("2026-02-26", "17:55"), at("2026-02-26", "19:12"), """
Vale, para tu OK: lanzamiento de Ribera Sur. Mismo esquema que Torre 2: identidad del desarrollo, gráfica de sala, KV, dirección de 14 renders (los paga Ribera a Vértice), recorrido 360°, cartel de obra, video de sala, dron, landing, 6 reels, 30 piezas y brochure.

$ 43.193.000 + IVA. Es alto; espero que Lorena pida ajustar.

Facundo
""", """
OK. Que quede claro en el mail que los renders de Vértice no están en nuestro número.

V.
""", subject="OK propuesta Ribera Sur")
    a2 = approval("PROP-26-03-v2", FACU, at("2026-03-05", "18:30"), at("2026-03-05", "18:47"), """
Vale, v2 de Ribera Sur con lo de la reunión del martes: renders de 14 a 12 y sale el recorrido 360°. $ 39.378.000 + IVA.

Facundo
""", """
OK.

V.
""", subject="OK v2 Ribera Sur")
    a3 = approval("PROP-26-03-v3", FACU, at("2026-03-12", "18:05"), at("2026-03-12", "20:40"), """
Vale, el directorio de Ribera recortó: reels de 6 a 4 y piezas de 30 a 22. La v3 queda en $ 36.400.000 + IVA. Lorena la quiere mañana con «FINAL» en el nombre para que no circule otra.

Facundo
""", """
OK. Pediles la OC antes de arrancar; en Torre 2 llegó tarde.

V.
""", subject="OK v3 Ribera Sur")
    t = PT("CORREO-P-26-03", "Propuesta lanzamiento Ribera Sur", "PROP-26-03-v1;PROP-26-03-v2;PROP-26-03-v3;P-26-03",
           nota="v1 43.193.000 (27/2/2026) → v2 39.378.000 (6/3) → v3 FINAL 36.400.000 (13/3), aprobada el viernes 20/3 "
                "con el presupuesto firmado. La OC 2026-00231 llega el 26/3 (hilo de OC aparte).")
    t.add(FACU, [LORENA], at("2026-02-27", "11:20"), cc=[MOCAMPO, PIRIARTE, JULI], att=[prop_pdf("PROP-26-03-v1")], body="""
Lorena, buen día:

Te mando la propuesta para el lanzamiento de Ribera Sur: la identidad del desarrollo y la gráfica de la sala de ventas, el concepto y KV, la dirección de arte de 14 renders, el guion y la dirección del recorrido 360°, el cartel de obra, el video de sala con dron, la landing con agenda de visitas, 6 reels, 30 piezas y el brochure.

La inversión es de $ 43.193.000 + IVA. Los renders los contratan ustedes a Estudio Vértice, como en Torre 2: en nuestro número está solo la dirección de arte. La pauta va aparte.

Si nos mandan comentarios antes del miércoles 4/3, llegamos cómodos a la apertura de la sala el sábado 2/5.

Saludos,
Facundo
""")
    t.add(LORENA, [FACU], at("2026-03-03", "17:48"), cc=[MOCAMPO, PIRIARTE, JULI], body="""
Facundo:

Gracias por la reunión de hoy. Te resumo lo que quedó, así lo tenés por escrito:

- Renders: con 12 alcanza. Paula ya sacó dos vistas que se repetían.
- El recorrido 360° lo sacamos: con el departamento modelo terminado en mayo no lo necesitamos.

Con eso mandame una versión nueva esta semana. Necesito llevarla al directorio el miércoles 11.

Saludos,
Lorena
""")
    t.add(FACU, [LORENA], at("2026-03-06", "12:02"), cc=[MOCAMPO, PIRIARTE, JULI], att=[prop_pdf("PROP-26-03-v2")], body="""
Lorena, va la versión 2:

- Dirección de arte de 12 renders.
- Sin el recorrido 360°.

Queda en $ 39.378.000 + IVA. El resto del alcance y el calendario no cambian.

Saludos,
Facundo
""")
    t.add(LORENA, [FACU], at("2026-03-11", "19:36"), cc=[MOCAMPO, JULI], body="""
Facundo:

Salimos del directorio. Aprueban avanzar, pero recortan: reels de 6 a 4 y piezas de 30 a 22. El resto queda como está.

Mandame la versión final con esos números. Ponele «FINAL» en el nombre, por favor, que acá circulan muchas versiones.

Lorena
""")
    t.add(FACU, [LORENA], at("2026-03-13", "10:44"), cc=[MOCAMPO, PIRIARTE, JULI], att=[prop_pdf("PROP-26-03-v3")], body="""
Lorena, te mando la versión 3 FINAL, con 4 reels y 22 piezas.

El total queda en $ 36.400.000 + IVA. Con la aprobación hasta el viernes 20/3 arrancamos la semana del 23 y emitimos la factura del anticipo con la OC.

Saludos,
Facundo
""")
    t.add(LORENA, [FACU], at("2026-03-20", "16:22"), cc=[MOCAMPO, JULI],
          att=[firmado("Grupo Ribera/Presupuestos aceptados/P-26-03 Presupuesto aceptado - Lanzamiento Ribera Sur FIRMADO.pdf")],
          body="""
Facundo:

Te mando el presupuesto de la versión 3 firmado por Martín. La orden de compra la emite Compras la semana que viene; Gisela te la manda directo.

El miércoles 25 hacemos el kick-off en el lote. ¿Puede venir Florencia con el plan de pauta?

Saludos,
Lorena
""")
    t.add(FACU, [LORENA], at("2026-03-20", "16:50"), cc=[MOCAMPO, JULI], body="""
Gracias, Lorena! El miércoles 25 estamos en el lote con Tomás y Florencia, que lleva el plan.

Saludos,
Facundo
""")
    return [b, a1, a2, a3, t]


# =================================================================== P-26-04 · Estudio Ferrari, identidad y sitio
def p26_04():
    a = approval("PROP-26-04-v1", JULI, at("2026-03-18", "18:40"), at("2026-03-19", "08:30"), """
Vale, para tu OK: identidad y sitio para el Estudio Ferrari (estudio contable, 22 personas). Fuimos el viernes con Laura Ferrari y Martín Abal.

Logo, paleta y tipografías, papelería y plantillas de informes, sitio de 5 secciones con textos. $ 10.100.000 + IVA.

Julieta
""", """
OK.

V.
""", subject="OK propuesta Estudio Ferrari")
    t = PT("CORREO-P-26-04", "Propuesta identidad y sitio web - Estudio Ferrari & Asociados", "PROP-26-04-v1;P-26-04",
           nota="Aceptada el lunes 6/4/2026 por mail de Laura Ferrari.")
    t.add(JULI, [LAURA], at("2026-03-19", "11:25"), cc=[MABAL], att=[prop_pdf("PROP-26-04-v1")], body="""
Laura, buen día.

Gracias por recibirnos el viernes en el estudio. Te mando la propuesta: identidad (logotipo, paleta y tipografías), las aplicaciones (papelería, firma de mail y plantillas de informes y presentaciones) y el sitio de 5 secciones, con los textos y la puesta en línea.

La inversión es de $ 10.100.000 + IVA. Arrancamos con una reunión de 90 minutos con los socios para revisar las piezas que usa cada área.

Saludos,
Julieta
""")
    t.add(LAURA, [JULI], at("2026-04-06", "10:52"), cc=[MABAL], body="""
Julieta, buen día.

Perdón la demora, con los vencimientos de marzo no llegamos a verla antes. Aprobamos la propuesta. ¿Podemos hacer la reunión con los socios el jueves 9 a las 18?

Martín les pasa los datos para la factura.

Saludos,
Laura
""")
    t.add(JULI, [LAURA], at("2026-04-06", "11:20"), cc=[MABAL], body="""
Buenísimo, Laura, gracias. El jueves 9 a las 18 estamos en el estudio.

Saludos,
Julieta
""")
    return [a, t]


# =================================================================== P-26-06 · Northfield, Summer 2026 social (USD)
def p26_06():
    b = BT("CORREO-BRIEF-P-26-06", "Summer 2026 social content - agency brief", "P-26-06",
           nota="Brief de Megan (PDF). Calls 19/3 y 24/3; propuesta pedida para el viernes 27/3.")
    b.add(MEGAN_S, [JULI_EN], at("2026-03-17", "16:20"), cc=[TYLER], att=[brief("P-26-06")], body="""
Hi Julieta,

Attached is the brief for our Summer collection social content. The collection drops Monday, June 1.

Can we do a call on Thursday the 19th at 10am MT with Tyler and me? I'd also like you to meet Jordan Ellis, who runs our ambassador program, early next week.

Proposal due Friday, March 27.

Best,
Megan
""")
    b.add(JULI_EN, [MEGAN_S], at("2026-03-17", "17:02"), cc=[TYLER], body="""
Hi Megan,

Thanks! Thursday the 19th at 10am MT works (1pm here). Happy to meet Jordan on Tuesday the 24th, same time.

Best,
Julieta
""")
    t = PT("CORREO-P-26-06", "Northfield - Summer 2026 social content proposal", "PROP-26-06-v1;P-26-06",
           nota="USD 16.000, sin OK de Valeria (dólares). Enviada el jueves 26/3/2026; aprobada el 15/4 (SOW 3 del MSA). "
                "Cobro: H17.")
    t.add(JULI_EN, [MEGAN_S], at("2026-03-26", "15:40"), cc=[TYLER], att=[prop_pdf("PROP-26-06-v1")], body="""
Hi Megan,

A day early: attached is our proposal for the Summer 2026 social content.

Art direction and the summer look, 46 social stills (18 feed posts, 4 carousels and 24 stories), 6 reels from the Moab and Front Range footage, a creator kit for the ambassadors (built on what Jordan told us), 4 launch email headers, and the paid social resizes.

Total: USD 16,000, fixed price, invoiced on delivery. To have all final files by May 29, ready for the June 1 launch, we'd need your approval by Friday, April 10 and the Moab and Front Range footage by April 24.

Best,
Julieta
""")
    t.add(MEGAN_S, [JULI_EN], at("2026-04-15", "11:18"), cc=[TYLER], body="""
Hi Julieta,

Sorry for the delay, finance took a while with Q2 budgets. We're approved at USD 16,000. Legal will send SOW 3 under the MSA this week.

Can we still make May 29?

Megan
""")
    t.add(JULI_EN, [MEGAN_S], at("2026-04-15", "12:05"), cc=[TYLER], body="""
Hi Megan,

Great news, thank you! Yes, May 29 still works as long as the footage gets here by April 24. I'll sign the SOW as soon as it arrives.

Best,
Julieta
""")
    return [b, t]


# =================================================================== P-26-05 · Turismo Glaciar, invierno 2026
def p26_05():
    a = approval("PROP-26-05-v1", FACU, at("2026-03-27", "17:20"), at("2026-03-27", "18:05"), """
Vale, para tu OK: invierno 2026 de Turismo Glaciar, de la reunión del martes con Facundo Ibáñez y Lorena Vidal.

KV 2026, dos jornadas de fotos y video en el glaciar y la estancia, 8 reels del combo con subtítulos en tres idiomas, 12 piezas en español y portugués y el kit bilingüe para agencias. $ 15.400.000 + IVA, viáticos incluidos.

La mando el lunes.

Facundo
""", """
OK. Que la fecha de las jornadas diga «sujeta al clima».

V.
""", subject="OK propuesta invierno Turismo Glaciar")
    t = PT("CORREO-P-26-05", "Propuesta campaña invierno 2026 - Turismo Glaciar", "PROP-26-05-v1;P-26-05",
           nota="Enviada el 30/3/2026. Comentarios de Lorena Vidal el 9/4; Facundo Ibáñez aprueba el lunes 13/4.")
    t.add(FACU, [FIBANEZ], at("2026-03-30", "10:40"), cc=[LVIDAL, JULI], att=[prop_pdf("PROP-26-05-v1")], body="""
Facundo, buen día.

Gracias por la reunión del martes, aunque fuera feriado. Les mando la propuesta para el invierno 2026, con el foco en el combo de tres días:

- Actualización del concepto y KV.
- Dos jornadas de fotos y video en el glaciar y en la estancia, la semana del 27/4, sujetas al clima.
- 8 reels del combo con subtítulos en español, portugués e inglés.
- 12 piezas en español y portugués.
- El kit bilingüe para agencias: piezas editables, flyer de tarifas y presentación.

La inversión es de $ 15.400.000 + IVA, con los viáticos incluidos. Con la aprobación antes del viernes 10/4 entregamos todo el miércoles 10/6.

Saludos,
Facundo Romero
""")
    t.add(LVIDAL, [FACU], at("2026-04-09", "18:12"), cc=[FIBANEZ, JULI], body="""
Hola Facundo,

Dos pedidos para el kit de agencias, que es lo que más me importa:

1. Las tarifas del combo también en reales. El 40% de lo que vendemos en invierno viene de agencias de Brasil.
2. Una presentación para vendedores que dure menos de 10 minutos. Las de siempre no las mira nadie.

Facundo la aprueba cuando vuelva de Río Gallegos.

Lorena
""")
    t.add(FACU, [LVIDAL], at("2026-04-09", "18:40"), cc=[FIBANEZ, JULI], body="""
Lorena, anotado: flyer con tarifas en pesos y en reales, y presentación de menos de 10 minutos. Entra en el kit sin cambiar el presupuesto.

Saludos,
Facundo
""")
    t.add(FIBANEZ, [FACU], at("2026-04-13", "09:33"), cc=[LVIDAL, JULI], body="""
Facundo, buen día.

Aprobado, con lo que pidió Lorena. El permiso de filmación del Parque lo gestionamos nosotros. Pasame las fechas exactas del viaje así reservo la estancia.

Facundo Ibáñez
""")
    return [a, t]


# =================================================================== P-26-07 · Martín Echeverría (particular, < 10 M)
def p26_07():
    t = PT("CORREO-P-26-07", "Presupuesto sesión de fotos y kit para redes", "PROP-26-07-v1;P-26-07",
           nota="Cliente particular. $ 2.600.000 + IVA, sin OK de Valeria (menos de 10 M). Aceptado el 4/5/2026.")
    t.add(FACU, [MARTIN_E], at("2026-04-10", "13:15"), cc=[JULI], att=[prop_pdf("PROP-26-07-v1")], body="""
Hola Martín, ¿cómo estás?

Gracias por la charla del martes. Te mando el presupuesto: media jornada de fotos (exteriores en Palermo y el gimnasio), retoque de 25 fotos, un kit de plantillas para redes (6 posteos, 4 historias y 3 carruseles), la bio y las portadas de los destacados.

Son $ 2.600.000 + IVA. Si te sirve, lo hacemos con factura B.

Saludos,
Facundo
""")
    t.add(MARTIN_E, [FACU], at("2026-04-21", "22:04"), cc=[JULI], body="""
Facu! Perdón, me pasaron mil cosas.

Me interesa pero lo tengo que pensar por el número. Te confirmo después del finde largo de mayo.

Martín
""")
    t.add(MARTIN_E, [FACU], at("2026-05-04", "08:12"), cc=[JULI], body="""
Facu, buen día. Dale, vamos con todo. ¿Podemos hacer las fotos un sábado a la mañana, en el grupo de running?

Martín
""")
    t.add(FACU, [MARTIN_E], at("2026-05-04", "09:40"), cc=[JULI], body="""
Genial, Martín! El sábado 16 a las 8 en el Rosedal. Carolina, de administración, te pide los datos para la factura.

Facundo
""")
    return [t]


# =================================================================== P-26-10 · Coop. La Unión, Memoria 2025
def p26_10():
    b = BT("CORREO-BRIEF-P-26-10", "Pedido de presupuesto - Memoria y Balance 2025", "P-26-10",
           nota="Pedido de presupuesto de Ernesto (Word). Reunión en Pergamino el jueves 7/5/2026.")
    b.add(ERNESTO, [AGUS], at("2026-05-04", "12:25"), cc=[JULI], att=[brief("P-26-10")], body="""
Estimada Agustina:

Como el año pasado, el Consejo de Administración me pidió presupuesto para la Memoria y Balance 2025. Adjunto el pedido: este año suma una sección de sustentabilidad y quieren una versión web.

La Jornada Anual de Asociados es el viernes 7 de agosto.

¿Podrían venir a Pergamino el jueves 7 de mayo para verlo personalmente?

Saludos cordiales,
Ernesto Bianchi
""")
    b.add(AGUS, [ERNESTO], at("2026-05-04", "13:02"), cc=[JULI], body="""
Ernesto, buenas tardes. El jueves 7 estoy en Pergamino; llego a eso de las 11.

Saludos,
Agustina
""")
    a = approval("PROP-26-10-v1", AGUS, at("2026-05-13", "18:30"), at("2026-05-13", "19:25"), """
Vale, para tu OK: Memoria y Balance 2025 de La Unión. Diseño sobre la grilla del año pasado (con la bonificación por reutilizarla, 1.300.000), la sección nueva de sustentabilidad (4 páginas más) y la versión web.

$ 11.500.000 + IVA. Entrega el 24/7 para imprimir antes de la Jornada del 7/8.

Agus
""", """
OK. Ojo que el año pasado el balance llegó tarde del contador: poné en el mail que la fecha depende de eso.

V.
""", subject="OK propuesta Memoria 2025 La Unión")
    t = PT("CORREO-P-26-10", "Propuesta Memoria y Balance 2025 - Cooperativa La Unión", "PROP-26-10-v1;P-26-10",
           nota="Enviada el 14/5/2026; aprobada el lunes 8/6 después del Consejo.")
    t.add(AGUS, [ERNESTO], at("2026-05-14", "10:50"), cc=[JULI], att=[prop_pdf("PROP-26-10-v1")], body="""
Estimado Ernesto:

Gracias por recibirme el jueves. Le envío la propuesta para la Memoria y Balance 2025: diseño sobre la grilla de la edición 2024 (con la bonificación por reutilizarla), la sección nueva «Sustentabilidad y comunidad», que suma cuatro páginas, y la versión web con indicadores, infografías y el PDF descargable.

La inversión es de $ 11.500.000 + IVA. Son siete semanas desde la aprobación, con entrega el viernes 24 de julio para imprimir antes de la Jornada Anual. Para eso necesitamos los estados contables definitivos antes del 3 de julio.

Saludos cordiales,
Agustina Paz
""")
    t.add(ERNESTO, [AGUS], at("2026-06-08", "11:40"), cc=[JULI], body="""
Estimada Agustina:

El Consejo de Administración aprobó la propuesta en su reunión del sábado. El contador se comprometió a entregar el balance el 30 de junio.

Saludos cordiales,
Ernesto Bianchi
""")
    t.add(AGUS, [ERNESTO], at("2026-06-08", "12:10"), cc=[JULI], body="""
Excelente, Ernesto, gracias. Le mando esta semana el índice con lo que necesitamos de cada área.

Saludos,
Agustina
""")
    return [b, a, t]


# =================================================================== P-26-08 · Kunan Tech, lanzamiento de app
def p26_08():
    b = BT("CORREO-BRIEF-P-26-08", "Brief agencia - lanzamiento app Kunan", "P-26-08",
           nota="Brief de Sofía (Word, v1.2). Reunión en Córdoba el martes 12/5/2026; propuesta pedida para el lunes 18/5.")
    b.add(SOFIA_K, [JULI], at("2026-05-07", "19:12"), cc=[BRUNO_S, EZEQUIEL], att=[brief("P-26-08")], body="""
Hola Julieta!

Te paso el brief del lanzamiento de la app (v1.2, la que cerramos con Eze). Necesitamos marca de producto, sistema visual y la campaña de lanzamiento para el segundo semestre.

¿Pueden venir a Córdoba el martes 12? Estamos los tres en la oficina. Ideal tener la propuesta el lunes 18.

Sofi
""")
    b.add(JULI, [SOFIA_K], at("2026-05-07", "19:40"), cc=[BRUNO_S, EZEQUIEL], body="""
Hola Sofía, gracias! El martes 12 estamos en Córdoba con Tomás, llegamos tipo 11. El lunes 18 tienen la propuesta.

Julieta
""")
    a1 = approval("PROP-26-08-v1", JULI, at("2026-05-15", "18:10"), at("2026-05-16", "10:22"), """
Vale, para tu OK: Kunan Tech. Marca de producto, sistema visual de la app, campaña de lanzamiento con fotos de usuarios de la beta, 5 reels y 16 piezas, y las adaptaciones. $ 32.315.000 + IVA.

En la reunión Bruno (el CFO) preguntó mucho por el número; puede que pidan bajar.

Julieta
""", """
OK. Si piden bajar, que no sea la marca: eso es lo que les queda.

V.
""", subject="OK propuesta Kunan Tech")
    a2 = approval("PROP-26-08-v2", JULI, at("2026-05-22", "17:45"), at("2026-05-22", "18:30"), """
Vale, Kunan v2: después de la llamada con Bruno del miércoles, el directorio fijó un tope de 30 M + IVA. Bajamos reels de 5 a 4, piezas de 16 a 12 y la jornada de fotos a media. Queda en $ 29.400.000 + IVA.

Julieta
""", """
OK. La marca y el UI kit quedan enteros, bien.

V.
""", subject="OK v2 Kunan")
    t = PT("CORREO-P-26-08", "Propuesta lanzamiento de app - Kunan Tech", "PROP-26-08-v1;PROP-26-08-v2;P-26-08",
           nota="v1 32.315.000 (domingo 17/5/2026) reemplazada por v2 FINAL 29.400.000 (domingo 24/5) tras el tope de "
                "30 M del directorio (llamada con Bruno Salvatierra del 20/5). Aprobada el 1/6 con el presupuesto firmado "
                "y el acuerdo de confidencialidad (DOC-039, completo el 2/6).")
    t.add(JULI, [BRUNO_S], at("2026-05-17", "21:35"), cc=[SOFIA_K, EZEQUIEL], att=[prop_pdf("PROP-26-08-v1")], body="""
Hola Bruno, Sofía y Ezequiel,

Gracias por la reunión del martes. Les mando la propuesta, un día antes de lo pedido:

- Marca de producto: dos rutas, desarrollo de la elegida y manual.
- Sistema visual de la app: UI kit con componentes, ilustraciones, íconos y pantallas clave.
- Campaña de lanzamiento: concepto y KV, una jornada de fotos con usuarios de la beta en Córdoba, 5 reels y 16 piezas para redes, tiendas de apps y comercios.
- Adaptaciones: fichas de tiendas, mails y panel.

La inversión es de $ 32.315.000 + IVA. Con la aprobación antes del viernes 29/5 arrancamos el 1/6 y llegamos al lanzamiento del 8/9.

Saludos,
Julieta
""")
    t.add(BRUNO_S, [JULI], at("2026-05-20", "16:48"), cc=[SOFIA_K, EZEQUIEL], body="""
Julieta, como te adelanté por teléfono: el directorio fijó un tope de $ 30 M + IVA para esta etapa. La marca y el sistema visual son prioridad; la campaña puede ser más chica.

Mandame una versión ajustada y la cerramos.

Bruno
""")
    t.add(JULI, [BRUNO_S], at("2026-05-24", "20:10"), cc=[SOFIA_K, EZEQUIEL], att=[prop_pdf("PROP-26-08-v2")], body="""
Bruno, te mando la versión 2 FINAL, ajustada después de la llamada del miércoles:

- Marca y sistema visual, sin cambios.
- Fotos con usuarios: media jornada.
- Reels: de 5 a 4. Piezas: de 16 a 12.

El total queda en $ 29.400.000 + IVA, abajo del tope. Seguimos con la aprobación antes del viernes 29/5.

Saludos,
Julieta
""")
    t.add(BRUNO_S, [JULI], at("2026-06-01", "12:30"), cc=[SOFIA_K, EZEQUIEL],
          att=[firmado("Kunan Tech/Presupuestos aceptados/P-26-08 Presupuesto aceptado - Lanzamiento de app branding y campaña FIRMADO.pdf")],
          body="""
Julieta, perdón el atraso de unos días: te mando el presupuesto de la v2 firmado.

Antes de pasarles el prototipo y las métricas de la beta necesitamos el acuerdo de confidencialidad. Ya lo firmé como apoderado; te lo mandé por el sistema de firma. Firmalo y arrancamos.

Bruno
""")
    t.add(JULI, [BRUNO_S], at("2026-06-02", "10:05"), cc=[SOFIA_K, EZEQUIEL],
          att=[firmado("Kunan Tech/Kunan Tech - acuerdo de confidencialidad (firmado).pdf")], body="""
Bruno, firmado. Te adjunto el acuerdo completo con las dos firmas.

Hoy les llega la factura del anticipo. ¿Hacemos el kick-off el jueves 4 en Córdoba?

Julieta
""")
    t.add(SOFIA_K, [JULI], at("2026-06-02", "10:31"), cc=[BRUNO_S, EZEQUIEL], body="""
Jueves 4 a las 10, perfecto. Les preparo el prototipo y las métricas.

Sofi
""")
    return [b, a1, a2, t]


# =================================================================== P-26-11 · Mar Abierto, kit de marca de la app (EUR)
def p26_11():
    b = BT("CORREO-BRIEF-P-26-11", "Brief kit de marca Obra Abierta", "P-26-11",
           nota="Brief de Pau (Word). Videollamada el miércoles 3/6/2026 con Marta Climent y Jordi Sanchis (Bitllet Apps).")
    b.add(PAU, [JULI], at("2026-06-01", "10:47"), cc=[MARTA_C], att=[brief("P-26-11")], body="""
Hola Julieta:

Os paso el brief de Obra Abierta, la app que estamos desarrollando para que los clientes sigan sus reformas. Necesitamos el kit de marca de la app: sistema visual, iconos, ilustraciones y una guía.

¿Podemos hacer una videollamada el miércoles 3? A las 16 h de aquí (las 11 de allí). Se conecta también Jordi, que lleva el desarrollo.

Un abrazo,
Pau
""")
    b.add(JULI, [PAU], at("2026-06-01", "11:20"), cc=[MARTA_C], body="""
Hola Pau, qué lindo proyecto. El miércoles 3 a las 11 de acá, perfecto. Mandame el enlace o lo mando yo, como prefieras.

Un abrazo,
Julieta
""")
    t = PT("CORREO-P-26-11", "Propuesta kit de marca Obra Abierta", "PROP-26-11-v1;PROP-26-11-v2;P-26-11",
           nota="EUR, sin OK de Valeria. v1 EUR 10.000 (12/6/2026) → v2 EUR 9.000 (24/6): iconos de 48 a 36 "
                "(de 64 a 48 horas). Aprobada el 6/7.")
    t.add(JULI, [PAU], at("2026-06-12", "11:05"), cc=[MARTA_C, JORDI], att=[prop_pdf("PROP-26-11-v1")], body="""
Hola Pau,

Te mando la propuesta para el kit de marca de Obra Abierta: el sistema visual de la app (color, tipografía y componentes base), el set de 48 iconos de interfaz en dos tamaños y dos grosores, el icono de la app con la pantalla de inicio animada, 6 ilustraciones para la incorporación y los estados vacíos, y la guía de marca en castellano e inglés.

El total es de EUR 10.000. Son 9 semanas desde la aprobación; tuvimos en cuenta que el estudio cierra del 10 al 21 de agosto.

Un abrazo,
Julieta
""")
    t.add(PAU, [JULI], at("2026-06-19", "09:58"), cc=[MARTA_C, JORDI], body="""
Hola Julieta:

Lo hemos visto con Jordi. Con 36 iconos nos llega: los del módulo de presupuestos los dejamos para la versión 2 de la app. Y el presupuesto que tenemos aprobado es de 9.000 euros.

¿Podéis ajustarlo a eso?

Un abrazo,
Pau
""")
    t.add(JULI, [PAU], at("2026-06-24", "10:20"), cc=[MARTA_C, JORDI], att=[prop_pdf("PROP-26-11-v2")], body="""
Hola Pau,

Va la versión 2: el set baja a 36 iconos y el total queda en EUR 9.000. El resto del alcance y el calendario no cambian.

Un abrazo,
Julieta
""")
    t.add(PAU, [JULI], at("2026-07-06", "08:44"), cc=[MARTA_C, JORDI], body="""
Hola Julieta:

Aprobada la versión 2. Como con las ilustraciones, la factura al final, a administracion@marabiertoestudio.es.

¿Arrancamos el lunes 13?

Pau
""")
    t.add(JULI, [PAU], at("2026-07-06", "09:15"), cc=[MARTA_C, JORDI], body="""
Genial, Pau, gracias! Lunes 13 arrancamos, con la primera revisión de sistema visual el viernes 24.

Un abrazo,
Julieta
""")
    return [b, t]


# =================================================================== P-26-09 · Lácteos, Día del Niño 2026
def p26_09():
    b = BT("CORREO-BRIEF-P-26-09", "Brief campaña Día del Niño 2026", "P-26-09",
           nota="Brief de Gabi (PDF). Reunión el jueves 4/6/2026 con Legales; propuesta pedida para el viernes 12/6.")
    b.add(GABI, [AGUS], at("2026-06-02", "11:52"), cc=[SILVIA, JULI], att=[brief("P-26-09")], body="""
Hola Agus,

Te paso el brief de Día del Niño. Es una campaña de marca, al aire del 27/7 al 16/8. Este año Silvia tiene que estar desde el principio por la ley de etiquetado: nada de personajes ni nada que le hable directo a los chicos.

¿Hacemos una videollamada el jueves 4 a las 11? Necesitaría la propuesta para el viernes 12.

Saludos,
Gabi
""")
    b.add(AGUS, [GABI], at("2026-06-02", "12:20"), cc=[SILVIA, JULI], body="""
Hola Gabi, recibido. Jueves 4 a las 11, mando la invitación. Me sumo con Tomás.

Agustina
""")
    a = approval("PROP-26-09-v1", AGUS, at("2026-06-12", "18:52"), at("2026-06-12", "21:14"), """
Vale, perdón la hora: Día del Niño de Lácteos. «La merienda más larga»: spot de 30" con cortes, una jornada de fotos en la locación, 3 reels y 12 piezas (redes, vía pública y súper). $ 22.400.000 + IVA. La pauta (M-06) la arma Flor aparte.

Gabi la quería hoy. Si me das el OK la mando mañana temprano.

Agus
""", """
OK. Mandala mañana a primera hora y avisale a Gabi hoy que llega el sábado.

V.
""", subject="OK propuesta Día del Niño Lácteos")
    t = PT("CORREO-P-26-09", "Propuesta campaña Día del Niño 2026 - La merienda más larga", "PROP-26-09-v1;P-26-09",
           nota="Pedida para el viernes 12/6/2026; enviada el sábado 13/6. Pide comentarios antes del 17/6 y la OC hasta "
                "el 19/6. Gabi aprueba el martes 23/6 con el presupuesto firmado; la OC-4500123524 (27/6) llega el 29/6.")
    t.add(AGUS, [GABI], at("2026-06-12", "21:30"), cc=[SILVIA, JULI], body="""
Gabi, perdón: la propuesta te llega mañana a primera hora. Estamos cerrando los números de la producción.

Agustina
""")
    t.add(AGUS, [GABI], at("2026-06-13", "09:20"), cc=[SILVIA, JULI], att=[prop_pdf("PROP-26-09-v1")], body="""
Hola Gabi, buen día.

Te mando la propuesta de Día del Niño: «La merienda más larga». Invitamos a las familias a estirar la merienda del domingo 16/8, sin pantallas y sin apuro.

- Concepto y KV.
- Spot de 30" con cortes de 15" y 6", música original y una ronda de revisión con Legales.
- Una jornada de fotos en la misma locación del rodaje.
- 3 reels y 12 piezas (8 para redes, 2 de vía pública y 2 para supermercados).

La inversión es de $ 22.400.000 + IVA. El spot le habla a los adultos y el producto aparece siempre con los sellos visibles, como pidió Silvia.

Para llegar al 27/7 necesitaríamos comentarios antes del miércoles 17/6 y la OC hasta el viernes 19/6.

Saludos,
Agustina
""")
    t.add(GABI, [AGUS], at("2026-06-17", "17:05"), cc=[SILVIA, JULI], body="""
Hola Agus,

El concepto nos encanta. Silvia pide ver el guion antes del casting, y que no haya torta de cumpleaños ni nada que parezca una fiesta de chicos.

La paso a Dirección esta semana. La OC no va a llegar el 19: supera los 20 M y la firma la Gerencia General.

Gabi
""")
    t.add(GABI, [AGUS], at("2026-06-23", "15:40"), cc=[SILVIA, JULI],
          att=[firmado("Lácteos del Plata/Presupuestos aceptados/P-26-09 Presupuesto aceptado - Campaña Día del Niño 2026 FIRMADO.pdf")],
          body="""
Agus, aprobado. Te adjunto el presupuesto firmado. La OC está en firma; Compras te la manda en cuanto vuelva.

Hagamos el kick-off con Silvia el jueves 25.

Gabi
""")
    t.add(AGUS, [GABI], at("2026-06-23", "16:02"), cc=[SILVIA, JULI], body="""
Gracias, Gabi! Jueves 25 a las 11, con Silvia. El guion se lo mandamos el lunes 29.

Caro les manda mañana la factura del anticipo.

Agustina
""")
    return [b, a, t]


# =================================================================== PROP-X-19 · Los Aromos, portal de familias (rejected)
def x19():
    a = approval("PROP-X-19", FACU, at("2026-07-08", "18:30"), at("2026-07-08", "19:05"), """
Vale, para tu OK: portal de familias para Los Aromos (etapa 2 del sitio). Reunión del martes 30/6 con Mónica, la administradora y el de Sistemas.

Ingreso, perfiles, comunicados y autorizaciones, integración con la plataforma educativa, estado de cuenta y pago online, reinscripción 2027, piloto, capacitación y un mes de soporte. $ 36.500.000 + IVA con la bonificación educativa.

La mando mañana aunque sea feriado: Mónica la quiere para la Comisión de julio.

Facundo
""", """
OK. Es un desarrollo grande para nosotros: que el soporte después del primer mes quede afuera y por escrito.

V.
""", subject="OK propuesta portal Los Aromos")
    t = PT("CORREO-PROP-X-19", "Propuesta portal de familias (etapa 2) - Colegio Los Aromos", "PROP-X-19",
           nota="PROP-X-19 (jueves 9/7/2026, feriado) rechazada el 30/7: el colegio activa el módulo de familias de su "
                "plataforma educativa. No es versión de P-26-01.")
    t.add(FACU, [MONICA], at("2026-07-09", "11:10"), cc=[PITURRALDE, JULI], att=[prop_pdf("PROP-X-19")], body="""
Estimada Mónica:

Le envío la propuesta para el portal de familias, la etapa 2 que conversamos el 30 de junio con Patricia y Hernán: ingreso con perfiles, comunicados y autorizaciones, integración con la plataforma educativa (calificaciones, asistencia y calendario), estado de cuenta y pago online de aranceles, la reinscripción online del ciclo 2027, una prueba piloto con familias, capacitación y el soporte del primer mes.

La inversión es de $ 36.500.000 + IVA, con la bonificación para instituciones educativas. Con gusto la presentamos en la reunión de julio de la Comisión Directiva.

Saludos cordiales,
Facundo Romero
""")
    t.add(MONICA, [FACU], at("2026-07-30", "19:22"), cc=[PITURRALDE, JULI], body="""
Facundo:

Gracias por la propuesta y por la presentación. La Comisión Directiva decidió activar el módulo de familias de la plataforma educativa que ya usamos: cubre comunicados, autorizaciones y el estado de cuenta, y viene incluido en el abono.

Quedamos muy conformes con el sitio. Seguramente los volvamos a convocar.

Saludos cordiales,
Mónica Duarte
""")
    return [a, t]


# =================================================================== PROP-X-20 · Clínica Veterinaria Patas (rejected)
def x20():
    a = approval("PROP-X-20", JULI, at("2026-07-13", "18:05"), at("2026-07-14", "08:48"), """
Vale, para tu OK: lanzamiento del hospital veterinario de Patas (Belgrano), de la reunión del lunes 6 con la Dra. Lescano.

Concepto y KV, video de apertura de 30", una jornada de fotos, 4 reels, 12 piezas, landing del hospital y señalética. $ 31.400.000 + IVA. El rodaje depende del fin de obra (31/8).

Julieta
""", """
OK. Pedí anticipo antes de que termine la obra: si se atrasa, no quiero el equipo parado.

V.
""", subject="OK propuesta Patas")
    t = PT("CORREO-PROP-X-20", "Propuesta lanzamiento hospital veterinario - Patas", "PROP-X-20",
           nota="PROP-X-20 rechazada el 28/7/2026: la obra se atrasa y los socios no comprometen el gasto sin fecha de apertura.")
    t.add(JULI, [LESCANO], at("2026-07-14", "12:30"), cc=[FOYOLA], att=[prop_pdf("PROP-X-20")], body="""
Hola Mariana, ¿cómo estás?

Gracias por mostrarnos la obra el lunes. Te mando la propuesta para el lanzamiento del hospital: concepto y KV, un video de apertura de 30 segundos rodado con el equipo médico, una jornada de fotos, 4 reels, 12 piezas (redes, mails a pacientes y vía pública del barrio), la landing con la guardia 24 h y los turnos, y la señalética del recorrido interior.

La inversión es de $ 31.400.000 + IVA. Si nos confirman antes del viernes 24/7, llegamos a la apertura del lunes 5/10.

Saludos,
Julieta
""")
    t.add(LESCANO, [JULI], at("2026-07-28", "21:15"), cc=[FOYOLA], body="""
Julieta, perdón la demora.

La constructora nos avisó que el fin de obra se corre a noviembre, con suerte. Con mis socios decidimos no comprometer ningún gasto de lanzamiento hasta tener fecha de habilitación.

Cuando la tengamos te escribo. Gracias por la propuesta, nos gustó mucho.

Mariana
""")
    return [a, t]


# =================================================================== P-26-12 · Hotel Alameda, temporada alta
def p26_12():
    a = approval("PROP-26-12-v1", JULI, at("2026-07-23", "18:20"), at("2026-07-23", "19:00"), """
Vale, para tu OK: temporada alta del Hotel Alameda (septiembre a noviembre). Dos jornadas de fotos en Salta, 4 reels, 12 piezas, dirección de arte y el kit para agencias. $ 12.300.000 + IVA, viáticos incluidos (el hotel nos aloja).

Julieta
""", """
OK.

V.
""", subject="OK propuesta Alameda temporada alta")
    t = PT("CORREO-P-26-12", "Propuesta temporada alta 2026 - Hotel Alameda", "PROP-26-12-v1;P-26-12",
           nota="Enviada el 24/7/2026. Gonzalo pide sumar la tarifa de semana al mail a huéspedes (30/7); Pilar aprueba el lunes 3/8.")
    t.add(JULI, [PILAR], at("2026-07-24", "11:35"), cc=[GONZALO], att=[prop_pdf("PROP-26-12-v1")], body="""
Hola Pilar, ¿cómo estás?

Gracias por la videollamada del jueves. Te mando la propuesta para la temporada alta: dos jornadas de fotos en el hotel y en la ciudad (habitaciones renovadas, patio, desayuno y recorridos), 4 reels, 12 piezas para redes, mail a huéspedes y sitio de reservas, y el kit para agencias con la ficha del hotel, el tarifario y la tarjeta de bienvenida.

La inversión es de $ 12.300.000 + IVA, con los viáticos a Salta incluidos. Las jornadas serían el martes 18 y el miércoles 19 de agosto. Necesitaríamos la aprobación antes del viernes 31/7.

Saludos,
Julieta
""")
    t.add(GONZALO, [JULI], at("2026-07-30", "10:18"), cc=[PILAR], body="""
Julieta, buen día.

Una sola cosa: en el mail a huéspedes queremos destacar la tarifa de semana (domingo a jueves). Es la ocupación que más nos cuesta.

Pilar la aprueba el lunes, que vuelve de Cafayate.

Saludos,
Gonzalo
""")
    t.add(JULI, [GONZALO], at("2026-07-30", "10:42"), cc=[PILAR], body="""
Gonzalo, anotado: el mail va con la tarifa de semana destacada, sin cambio de presupuesto.

Julieta
""")
    t.add(PILAR, [JULI], at("2026-08-03", "09:15"), cc=[GONZALO], body="""
Julieta, aprobado. Los esperamos el 18; el equipo se aloja en el hotel las dos noches.

Pilar
""")
    return [a, t]


# =================================================================== P-26-13 · Andina Farma, packaging Dermandi
def p26_13():
    b = BT("CORREO-BRIEF-P-26-13", "Brief packaging línea dermocosmética Dermandi", "P-26-13",
           nota="Brief de Silvina (PDF). Reunión en Munro el jueves 23/7/2026; propuesta pedida para el jueves 30/7.")
    b.add(SILVINA, [JULI], at("2026-07-20", "16:40"), cc=[GOCAMPO], att=[brief("P-26-13")], body="""
Julieta, buenas tardes:

Te envío el brief de packaging de la línea dermocosmética Dermandi: 11 productos, lanzamiento en marzo de 2027 en farmacias y farmacias online.

Lo vemos el jueves 23 a las 10 en la planta de Munro, con Gabriel y con Asuntos Regulatorios. Necesitaríamos la propuesta para el jueves 30.

Saludos,
Silvina
""")
    b.add(JULI, [SILVINA], at("2026-07-20", "17:15"), cc=[GOCAMPO], body="""
Silvina, gracias. El jueves 23 a las 10 estamos en Munro con Tomás y Rocío. El 30 tienen la propuesta.

Saludos,
Julieta
""")
    a1 = approval("PROP-26-13-v1", JULI, at("2026-07-29", "18:35"), at("2026-07-29", "19:10"), """
Vale, para tu OK: packaging de Dermandi, la línea dermo de Andina. 11 productos (estuche y envase primario), sistema gráfico de la línea, jornada de fotos y video de texturas, landing y fichas para farmacias online, 30 juegos de maquetas para el panel de farmacéuticos y supervisión de pruebas de color.

$ 37.546.000 + IVA. Entrega en la segunda quincena de noviembre.

Julieta
""", """
OK. Recordá que pagan a 45 días: que el anticipo salga apenas aprueban.

V.
""", subject="OK propuesta Dermandi")
    a2 = approval("PROP-26-13-v2", JULI, at("2026-08-10", "18:12"), at("2026-08-10", "18:40"), """
Vale, Dermandi v2: Marketing y Compras pasan el agua micelar y el contorno de ojos a 2027. Quedan 9 productos y la entrega pasa a fines de noviembre. $ 33.600.000 + IVA.

Julieta
""", """
OK.

V.
""", subject="OK v2 Dermandi")
    t = PT("CORREO-P-26-13", "Propuesta packaging línea Dermandi - Andina Farma", "PROP-26-13-v1;PROP-26-13-v2;P-26-13",
           nota="v1 37.546.000 (30/7/2026, 11 productos) → v2 33.600.000 (11/8, 9 productos). Aprobada el 24/8 con el "
                "presupuesto firmado y la OC de Compras (Ariel Domínguez).")
    t.add(JULI, [SILVINA], at("2026-07-30", "12:10"), cc=[GOCAMPO], att=[prop_pdf("PROP-26-13-v1")], body="""
Silvina, buen día:

Te envío la propuesta para el packaging de Dermandi:

- Estuche y envase primario de los 11 productos, con los textos aprobados por Asuntos Regulatorios.
- Sistema gráfico de la línea: arquitectura de marca, color por necesidad y textura.
- Jornada de fotos y video de texturas.
- Landing de la línea y fichas para farmacias online, con renders 3D de cada producto.
- 30 juegos de maquetas impresas para el panel de farmacéuticos.
- Supervisión de las pruebas de color en imprenta.

La inversión es de $ 37.546.000 + IVA, con entrega de artes finales en la segunda quincena de noviembre.

Saludos,
Julieta
""")
    t.add(GOCAMPO, [JULI], at("2026-08-07", "13:28"), cc=[SILVINA], body="""
Julieta:

Lo revisamos con Compras. El agua micelar y el contorno de ojos pasan a una segunda etapa en 2027: los envases primarios todavía no están homologados. Quedan 9 productos.

Mandanos la propuesta ajustada para aprobarla este mes.

Gabriel Ocampo
""")
    t.add(JULI, [SILVINA], at("2026-08-11", "11:05"), cc=[GOCAMPO], att=[prop_pdf("PROP-26-13-v2")], body="""
Silvina, Gabriel:

Va la versión 2, con 9 productos. El total queda en $ 33.600.000 + IVA y la entrega de artes finales pasa a fines de noviembre. El resto del alcance no cambia.

Saludos,
Julieta
""")
    t.add(SILVINA, [JULI], at("2026-08-24", "15:12"), cc=[GOCAMPO],
          att=[firmado("Andina Farma/Presupuestos aceptados/P-26-13 Presupuesto aceptado - Packaging línea dermocosmética FIRMADO.pdf")],
          body="""
Julieta:

Te adjunto el presupuesto de la versión 2 firmado por Gabriel. Ariel Domínguez, de Compras, te manda hoy la orden de compra.

¿Hacemos el kick-off el jueves 27 en Munro, con Regulatorios y Compras?

Saludos,
Silvina
""")
    t.add(JULI, [SILVINA], at("2026-08-24", "15:40"), cc=[GOCAMPO], body="""
Gracias, Silvina! Jueves 27 a las 10 en Munro.

Saludos,
Julieta
""")
    oc = Thread("CORREO-OC-P-26-13", "Orden de compra 4100-2026-0362 - Brote Sur Comunicación S.R.L.",
                labels=lab(JULI, "Propuestas", CARO, "Clientes/Andina Farma"), tipo="oc", ref="P-26-13;A-1461",
                nota="OC 4100-2026-0362 (número inventado en el correo; no hay PDF de la OC en Drive). Julieta la pasa a "
                     "Carolina para el anticipo A-1461 (pago a 45 días).")
    oc.add(AND_COMPRAS, [JULI], at("2026-08-24", "17:02"), body="""
Estimados:

Les informamos que se emitió la orden de compra N° 4100-2026-0362 por $ 33.600.000 + IVA, correspondiente a «Packaging línea dermocosmética Dermandi», según presupuesto aceptado del 24/08/2026.

Condición de pago: 45 días fecha de factura. La factura debe citar el número de OC y enviarse a facturas@andinafarma.com.ar. La OC está disponible en el portal de proveedores.

Saludos,
""")
    oc.add(JULI, [CARO], at("2026-08-24", "17:20"), kind="fwd", subject="Fwd: Orden de compra 4100-2026-0362 - Brote Sur Comunicación S.R.L.", body="""
Caro, aprobaron Dermandi (P-26-13). Anticipo del 50% sobre $ 33.600.000 + IVA, citando la OC 4100-2026-0362. Pagan a 45 días.
""")
    oc.add(CARO, [JULI], at("2026-08-25", "09:48"), body="""
Juli, sale hoy la A-1461 con la OC. Te aviso cuando la carguen en el portal.

Caro
""")
    return [b, a1, a2, t, oc]


# =================================================================== P-26-14 · Lupular, cerveza de temporada (< 10 M)
def p26_14():
    t = PT("CORREO-P-26-14", "Mosqueta - propuesta lanzamiento cerveza de temporada", "PROP-26-14-v1;P-26-14",
           nota="Pedido de Nahuel después de la videollamada del 18/8/2026 (tope «8 palos»). $ 7.600.000 + IVA, sin OK de "
                "Valeria (menos de 10 M). Aprobada el lunes 7/9; pedía aprobación antes del viernes 4/9.")
    t.add(NAHUEL, [AGUS], at("2026-08-18", "19:22"), cc=[MALENA, JULI], body="""
Agus, gracias por la de hoy. Como charlamos: la Mosqueta sale en lata de 473 y en barril, la presentamos en el taproom el viernes 30/10 y la queremos en la carta de verano de los bares.

Etiqueta, fotos, unos reels más aparte de los del abono y el material para los bares. Con Male te pedimos que no pase de 8 palos, que la cocción piloto ya nos comió el margen.

Male te manda las fichas de la receta.

Nahuel
""")
    t.add(AGUS, [NAHUEL], at("2026-08-23", "18:40"), cc=[MALENA, JULI], att=[prop_pdf("PROP-26-14-v1")], body="""
Hola Nahuel y Male,

Les mando la propuesta para el lanzamiento de la Mosqueta:

- Etiqueta para la lata de 473 ml y el barril: dos rutas, arte final y adaptación.
- Media jornada de fotos de producto en estudio, con las latas de la cocción piloto.
- 3 reels de lanzamiento, aparte de los 3 mensuales del abono.
- 8 piezas para bares y vía pública de Bariloche.
- Material para bares y taproom: posavasos, pizarra, afiche A3 y el menú de maridaje.

Son $ 7.600.000 + IVA. Para llegar con la etiqueta a imprenta el 25/9 necesitaríamos el OK antes del viernes 4/9.

Abrazo,
Agustina
""")
    t.add(MALENA, [AGUS], at("2026-08-24", "10:05"), cc=[NAHUEL, JULI], body="""
Agus, buenísimo. En el menú de maridaje quiero revisar yo los platos antes de que lo diseñen: trucha ahumada, queso de cabra y algo con frutos rojos.

Male
""")
    t.add(NAHUEL, [AGUS], at("2026-09-07", "12:48"), cc=[MALENA, JULI], body="""
Agus, perdón, se me pasó el viernes. Aprobado. Arranquemos ya, que la imprenta de latas nos pidió el arte para fin de mes.

Nahuel
""")
    t.add(AGUS, [NAHUEL], at("2026-09-07", "13:10"), cc=[MALENA, JULI], body="""
Genial, Nahuel! Esta semana les mostramos las dos rutas de etiqueta. Caro les manda la factura del anticipo.

Agustina
""")
    return [t]


# =================================================================== P-26-15 · Northfield, Holiday 2026 (USD)
def p26_15():
    b = BT("CORREO-BRIEF-P-26-15", "Holiday 2026 - agency brief", "P-26-15",
           nota="Brief de Megan (PDF). Calls 10/9 y 14/9/2026; propuesta pedida para el miércoles 16/9.")
    b.add(MEGAN_S, [JULI_EN], at("2026-09-08", "14:05"), cc=[TYLER], att=[brief("P-26-15")], body="""
Hi Julieta,

Here's the Holiday 2026 brief. Black Friday drop on November 27, last ship date December 21. We shoot in Breckenridge in October.

Let's do the Holiday debrief and walk through this on Thursday the 10th, 10am MT. I'll confirm scope on Monday the 14th after I meet with merchandising.

Proposal due Wednesday, September 16.

Megan
""")
    b.add(JULI_EN, [MEGAN_S], at("2026-09-08", "14:31"), cc=[TYLER], body="""
Hi Megan,

Thanks! Thursday at 10am MT works. We'll bring the Holiday 2025 numbers.

Julieta
""")
    t = PT("CORREO-P-26-15", "Northfield - Holiday 2026 content proposal", "PROP-26-15-v1;P-26-15",
           nota="USD 14.000, sin OK de Valeria (dólares). Enviada el 16/9/2026; pedía aprobación hasta el 25/9 y Megan "
                "aprueba el lunes 28/9 (SOW 4 del MSA).")
    t.add(JULI_EN, [MEGAN_S], at("2026-09-16", "13:20"), cc=[TYLER], att=[prop_pdf("PROP-26-15-v1")], body="""
Hi Megan,

Attached is our proposal for Holiday 2026, with the scope you confirmed on Monday:

- Holiday 2026 art direction, building on the 2025 system.
- 36 social stills (16 feed posts and 20 stories).
- 6 reels from the Breckenridge footage.
- 4 trip carousels and the gift-guide modules for the site.
- Paid social resizes and variants.

Total: USD 14,000, fixed price. To have all files approved and delivered by November 20, we'd need your approval by Friday, September 25, the product lists by October 9 and the footage by October 16.

Best,
Julieta
""")
    t.add(MEGAN_S, [JULI_EN], at("2026-09-28", "10:42"), cc=[TYLER], body="""
Hi Julieta,

Approved at USD 14,000, sorry it slipped past Friday. SOW 4 is on its way from Legal.

Megan
""")
    t.add(JULI_EN, [MEGAN_S], at("2026-09-28", "11:15"), cc=[TYLER], body="""
Thanks, Megan! No problem, November 20 still holds. I'll sign the SOW as soon as it arrives.

Julieta
""")
    return [b, t]


# =================================================================== P-26-16 · Gimnasios Pulso, verano 2027
def p26_16():
    b = BT("CORREO-BRIEF-P-26-16", "Brief campaña Verano 2027 - Pulso", "P-26-16",
           nota="Brief de Carolina Sanz (Word). Videollamada el martes 29/9/2026.")
    b.add(CSANZ, [FACU], at("2026-09-25", "18:05"), cc=[MATIAS_F, JULI], att=[brief("P-26-16")], body="""
Hola Facundo!

Te paso el brief del verano 2027. Este año el foco no son solo las altas: queremos que los que se anotan en diciembre sigan viniendo en marzo.

¿Podemos hacer una videollamada el martes 29? Se suma Matías, que tiene los números de permanencia por sede.

Caro
""")
    b.add(FACU, [CSANZ], at("2026-09-25", "18:32"), cc=[MATIAS_F, JULI], body="""
Hola Carolina, gracias! Martes 29 a las 10 por videollamada. Me sumo con Tomás.

Facundo
""")
    a = approval("PROP-26-16-v1", FACU, at("2026-10-02", "17:48"), at("2026-10-02", "18:20"), """
Vale, para tu OK: verano 2027 de Pulso. «Entrená para marzo»: evolución del KV, una jornada de fotos y video en la sede Centro, 5 reels, 18 piezas (tres por sede) y el material para las sedes.

$ 13.400.000 + IVA. Al aire desde el 1/12. La mando el finde.

Facundo
""", """
OK. Buena idea la de la permanencia.

V.
""", subject="OK propuesta verano 2027 Pulso")
    t = PT("CORREO-P-26-16", "Propuesta campaña Verano 2027 - Entrená para marzo", "PROP-26-16-v1;P-26-16",
           nota="Enviada el domingo 4/10/2026; pedía aprobación antes del viernes 16/10; Carolina aprueba el lunes 19/10.")
    t.add(FACU, [CSANZ], at("2026-10-04", "19:12"), cc=[MATIAS_F, JULI], att=[prop_pdf("PROP-26-16-v1")], body="""
Hola Carolina y Matías,

Les mando la propuesta para el verano 2027: «Entrená para marzo». Los datos que nos pasó Matías son claros: las altas llegan en verano y en marzo la mitad ya no viene. La campaña invita a anotarse pensando en marzo, no en enero.

- Evolución del concepto y KV, sobre la línea de «Pulso 2026».
- Una jornada de fotos y video en la sede Centro, con socios, profesores y salas.
- 5 reels y 18 piezas: tres por sede, para redes, mensajería y pantallas.
- Material para las sedes: vinilos, banners, pantallas de recepción y volantes.

La inversión es de $ 13.400.000 + IVA. Con la aprobación antes del viernes 16/10, la jornada es el 4/11 y la campaña sale el martes 1/12.

Saludos,
Facundo
""")
    t.add(CSANZ, [FACU], at("2026-10-19", "11:26"), cc=[MATIAS_F, JULI], body="""
Facundo, perdón, la semana pasada tuvimos auditoría en dos sedes. Aprobada! Matías les propone los socios y profes para la jornada del 4/11.

Caro
""")
    t.add(FACU, [CSANZ], at("2026-10-19", "11:50"), cc=[MATIAS_F, JULI], body="""
Buenísimo, Carolina, gracias! Seguimos con el 4/11 y el 1/12. Les llega la factura del anticipo.

Facundo
""")
    return [b, a, t]


# =================================================================== PROP-X-18 · Tienda Maleva, cápsula de playa (rejected)
def x18():
    a = approval("PROP-X-18", FACU, at("2026-10-08", "18:15"), at("2026-10-08", "18:58"), """
Vale, para tu OK: Maleva me pidió una propuesta para la cápsula de playa (18 prendas, preventa desde el 26/11). Concepto y KV, una jornada de fotos con modelos, 3 reels además de los del abono y adaptaciones para la tienda. $ 10.600.000 + IVA.

Facundo
""", """
OK, pero Maleva nos debe julio, agosto y septiembre. Esto solo arranca con el 50% de anticipo pagado y con un plan para lo atrasado: ponelo en el mail.

V.
""", subject="OK propuesta Maleva Playa")
    t = PT("CORREO-PROP-X-18", "Propuesta campaña lanzamiento Maleva Playa", "PROP-X-18",
           nota="PROP-X-18 rechazada el 16/10/2026, dos días después de la intimación de pago (H20). Valeria la aprobó "
                "condicionada al anticipo y a un plan de pagos por las facturas impagas de julio a septiembre.")
    t.add(FACU, [MARTINA], at("2026-10-09", "12:30"), cc=[ABRIL, JULI], att=[prop_pdf("PROP-X-18")], body="""
Hola Martina, ¿cómo estás?

Gracias por recibirnos en el showroom. Te mando la propuesta para el lanzamiento de Maleva Playa: concepto y KV de la cápsula, una jornada de fotos con modelos en estudio (lookbook de las 18 prendas y fotos para la tienda), 3 reels además de los 4 del abono y las adaptaciones para la tienda online y los mails.

La inversión es de $ 10.600.000 + IVA. Para llegar a la preventa del jueves 26/11 necesitaríamos la aprobación y el anticipo del 50% antes del viernes 16/10.

Una cosa más: para arrancar este trabajo necesitamos acordar un plan de pago de las facturas de julio, agosto y septiembre, que siguen pendientes. Carolina te escribe por eso.

Saludos,
Facundo
""")
    t.add(MARTINA, [FACU], at("2026-10-16", "20:44"), cc=[ABRIL, JULI], body="""
Facundo:

Después de la carta documento de su abogada no me parece que sigamos sumando trabajos. La cápsula la vamos a sacar con lo que hay en el abono y con fotos nuestras.

Lo de las facturas lo estoy viendo con Carolina.

Martina
""")
    return [a, t]


# =================================================================== PROP-X-10 · Óptica Mirada, contenido audiovisual (no answer)
def x10():
    a = approval("PROP-X-10", FACU, at("2026-10-09", "17:30"), at("2026-10-09", "18:05"), """
Vale, para tu OK: Óptica Mirada. La nueva gerente de marketing, Lorena Bassi, nos llamó por la propuesta del año pasado. Fuimos el martes al local de Cabildo.

Dos spots de 30" («Sol recetado» para diciembre y «Vuelta al cole» para febrero), la serie «Mirá bien» de 12 reels con los ópticos, una jornada de fotos y dirección de arte. $ 32.100.000 + IVA. La mando el martes, después del feriado.

Facundo
""", """
OK. El año pasado no contestaron: si en dos semanas no hay respuesta, un seguimiento y listo.

V.
""", subject="OK propuesta audiovisual Óptica Mirada")
    t = PT("CORREO-PROP-X-10", "Propuesta contenido audiovisual - Óptica Mirada", "PROP-X-10",
           nota="PROP-X-10 sin respuesta: seguimientos de Facundo el 27/10 y el 10/11/2026. Óptica Mirada ya había "
                "recibido una propuesta en 2025 que tampoco avanzó.")
    t.add(FACU, [LBASSI], at("2026-10-13", "10:50"), cc=[PITURBE, JULI], att=[prop_pdf("PROP-X-10")], body="""
Lorena, buen día.

Gracias por la reunión del martes en Cabildo. Te mando la propuesta: dos spots de 30 segundos, «Sol recetado» para diciembre y «Vuelta al cole» para febrero, la serie «Mirá bien» con 12 reels grabados con los ópticos de Mirada en los locales, una jornada de fotos de armazones y del equipo, y la dirección de arte y los guiones de la serie.

La inversión es de $ 32.100.000 + IVA. Con la aprobación antes del viernes 23/10, el primer spot sale el 7/12.

Saludos,
Facundo Romero
""")
    t.add(FACU, [LBASSI], at("2026-10-27", "11:15"), cc=[PITURBE, JULI], body="""
Lorena, ¿cómo va? ¿Pudieron verla con Pablo? Para llegar a diciembre con «Sol recetado» tendríamos que rodar a mediados de noviembre.

Saludos,
Facundo
""")
    t.add(FACU, [LBASSI], at("2026-11-10", "12:02"), cc=[PITURBE, JULI], body="""
Lorena, te escribo de nuevo por la propuesta. Si para este verano no llegan, la podemos reformular para marzo, con «Vuelta al cole» solo. Avisame.

Saludos,
Facundo
""")
    return [a, t]


# =================================================================== PROP-X-14 · Ombú Directo (rejected)
def x14():
    a = approval("PROP-X-14", FACU, at("2026-11-04", "17:40"), at("2026-11-04", "18:15"), """
Vale, la de Ombú Directo, de la reunión del 28 en Avellaneda: concepto y KV, spot de 30", dos jornadas de fotos, 6 reels «Cómo pedir», 24 piezas, landing de registro anticipado y material para el local y los vendedores. $ 35.900.000 + IVA. Lanzamiento el 1/3/2027.

Facundo
""", """
OK, mandala. Es para recuperar la cuenta: mencioná que desde marzo podemos retomar el abono de redes y newsletter.

V.
""", subject="OK propuesta Ombú Directo")
    t = PT("CORREO-PROP-X-14", "Propuesta lanzamiento Ombú Directo", "PROP-X-14",
           nota="PROP-X-14 rechazada el 18/11/2026: Ombú toma el paquete de lanzamiento de la plataforma de e-commerce y "
                "no tiene presupuesto de agencia para 2027. El abono había terminado el 31/7/2026 (H16).")
    t.add(FACU, [HECTOR], at("2026-11-05", "11:30"), cc=[DMONTES, VALE, JULI], att=[prop_pdf("PROP-X-14")], body="""
Héctor, buen día.

Gracias por recibirnos con Valeria el 28. Te mando la propuesta para el lanzamiento de Ombú Directo:

- Concepto y KV.
- Spot de 30 segundos rodado en el depósito y en una obra, con el equipo de Ombú.
- Dos jornadas de fotos: depósito, flota, mostrador y clientes en obra.
- 6 reels «Cómo pedir», 24 piezas (redes, mails a cuentas corrientes y mostrador).
- Landing de registro anticipado para las cuentas corrientes.
- Material para el local y los vendedores, con la credencial con QR.

La inversión es de $ 35.900.000 + IVA. Con la aprobación antes del viernes 20/11 llegamos al lanzamiento del lunes 1/3/2027, con el rodaje el 16 y 17 de diciembre. Desde marzo podemos retomar el abono de redes y newsletter para acompañar el canal.

Saludos,
Facundo
""")
    t.add(HECTOR, [FACU], at("2026-11-18", "16:10"), cc=[DMONTES, VALE, JULI], body="""
Facundo, buenas tardes.

Gracias por la propuesta, la idea de «Cómo pedir» nos gustó mucho. Pero el directorio eligió el paquete de lanzamiento que ofrece la plataforma de e-commerce, que ya incluye la landing y las piezas, y para 2027 no aprobó presupuesto de agencia.

Diego va a seguir con ellos. Si algo cambia a mitad de año, te aviso.

Saludos,
Héctor
""")
    t.add(VALE, [HECTOR], at("2026-11-18", "17:02"), cc=[FACU, DMONTES, JULI], body="""
Héctor, gracias por avisar. Mucha suerte con el lanzamiento; si en algún momento quieren retomar las redes, acá estamos.

Saludos,
Valeria
""")
    return [a, t]


def threads():
    out = []
    for f in (p26_02, p26_01, don_vicente, x16, p26_03, p26_04, p26_06, p26_05, p26_07, p26_10, p26_08, p26_11, p26_09,
              x19, x20, p26_12, p26_13, p26_14, p26_15, p26_16, x18, x10, x14):
        out += f()
    return out
