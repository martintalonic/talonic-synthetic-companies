"""Brote Sur (01): key threads, proposals of December 2024 and 2025 (briefs that came by mail, Valeria's OK for every
proposal over ARS 10 million, the send with the Drive PDF attached and the client's answer). PROP-X-07 is in
correo_claves. Dates: propuestas.csv, proyectos.csv and the project trackers (cp_a / clientes)."""
from .correo_k_base import (AGUS, CARO, CSANZ, DIEGO, ELENA, ERNESTO, ETCHART, FACU, FERRAN, FIBANEZ, GABI, GALLARDO,
                            HECTOR, INES, JOAQUIN, JULI, JULI_EN, LORENA, MARCELA, MARTA_C, MEGAN_S, MOCAMPO, NATALIA, P,
                            PAU, PBIANCHI, RAMIRO, SCIARRA, SERGIO, SILVINA, SOCAMPO, TYLER, VALE, Thread, approval, at,
                            drive, lab, prop_pdf)

EZEQ_K = P("Ezequiel Barros", "ezequiel@kunan.tech", "gmail", "es", "Ezequiel Barros\nCEO y cofundador | Kunan Tech")
GERMAN = P("Germán Ruiz", "german@gimnasiospulso.com.ar", "gmail", "es", "Germán Ruiz\nCoordinación de sedes | Gimnasios Pulso")
CARMEN = P("Carmen Lozano", "carmen@puentesverdes.org.ar", "gmail", "es")


def PT(key, subject, ref, owner=None, **kw):
    """A client thread about a proposal. Julieta files them under 'Propuestas'; Valeria too when she is in it."""
    labels = kw.pop("labels", None) or lab(JULI, "Propuestas")
    return Thread(key, subject, labels=labels, tipo=kw.pop("tipo", "propuesta"), ref=ref, **kw)


def BT(key, subject, ref, **kw):
    return Thread(key, subject, labels=lab(JULI, "Briefs"), tipo="brief", ref=ref, **kw)


# =================================================================== P-25-01 · Lácteos, verano 2025
def p25_01():
    b = BT("CORREO-BRIEF-P-25-01", "Brief campaña verano 2025 - línea bebibles", "P-25-01",
           nota="Brief MKT-F-07 de Lácteos. Reunión en la planta el 10/12/2024; propuesta pedida para el 20/12.")
    b.add(GABI, [AGUS], at("2024-12-04", "17:42"), cc=[DIEGO, JULI],
          att=[drive("Clientes/Lácteos del Plata/Verano 2025 bebibles/BRIEF VERANO 2025 BEBIBLES_LDP.pdf")], body="""
Hola Agus,

Te adjunto el brief de la campaña de verano de la línea bebibles. Está el formato nuevo de 200 ml, que sale a kioscos en enero, y el yogur bebible de 1 L.

Lo repasamos el martes 10 en la planta, a las 10 h, con Diego. El tope que tenemos aprobado es de 20,5 M + IVA sin pauta (la compra de medios la hace nuestra central, como siempre).

Necesitaríamos la propuesta para el viernes 20/12, así la paso a Dirección antes de las fiestas.

Saludos,
Gabi
""")
    b.add(AGUS, [GABI], at("2024-12-04", "18:31"), cc=[DIEGO, JULI], body="""
Hola Gabi, recibido. El martes 10 a las 10 estamos en la planta con Tomás.

Si Diego puede llevar los números de venta del bebible por mes, mejor: queremos ver cuánto cae enero y febrero.

Gracias!
Agustina
""")
    a1 = approval("PROP-25-01-v1", AGUS, at("2024-12-18", "19:05"), at("2024-12-19", "08:47"), """
Vale, ¿cómo va?

Te paso la propuesta de verano para Lácteos (bebibles y el nuevo 200 ml). La idea es «Verano a sorbos»: Tomás la armó con el insight del kiosco que salió en la reunión de la planta.

Total: $ 22.426.000 + IVA. Spot de 30" con cortes, 2 jornadas de fotos, 4 reels, 18 piezas y adaptaciones de vía pública y PDV.

Ojo: Gabi dijo que tiene aprobado un tope de 20,5 M. Quedamos casi 2 M arriba, pero preferí mandar el alcance completo y que ella elija qué recortar. Si te parece, la mando mañana a la mañana.

Agus
""", """
Ok, mandala. Pero dejá claro en el mail que se puede ajustar, que no lea solo el total.

Si piden bajar, lo primero que sacaría es la segunda jornada de fotos: los packshots del 1 L los tienen en el banco de imágenes.

V.
""", subject="OK propuesta verano Lácteos")
    a2 = approval("PROP-25-01-v2", AGUS, at("2024-12-30", "18:12"), at("2024-12-30", "19:40"), """
Vale, va la v2 de Lácteos con lo que hablamos con Gabi el viernes 27:

- Fotos: de 2 jornadas a 1 (lifestyle con el 200 ml; packshots del 1 L del banco de Lácteos).
- Adaptaciones: de 31 a 25 horas.
- Vía pública solo en Córdoba; en Rosario va todo a PDV.

Queda en $ 20.300.000 + IVA, abajo del tope de 20,5. Si me das el OK la mando mañana a primera hora, antes de que se vayan.

Agus
""", """
OK. Mandala mañana temprano. Buen año!

V.
""", subject="OK propuesta verano Lácteos v2")
    t = PT("CORREO-P-25-01", "Propuesta campaña verano 2025 - Verano a sorbos", "PROP-25-01-v1;PROP-25-01-v2;P-25-01",
           nota="v1 22.426.000 (19/12/2024) reemplazada por v2 20.300.000 (31/12/2024), aprobada por Gabi el 13/1/2025. "
                "OC-4500119415 llegó el 16/1 (Compras volvía de vacaciones).")
    t.add(AGUS, [GABI], at("2024-12-19", "11:20"), cc=[DIEGO, JULI], att=[prop_pdf("PROP-25-01-v1")], body="""
Hola Gabi, ¿cómo estás?

Te adjunto la propuesta para la campaña de verano de la línea bebibles: «Verano a sorbos».

En resumen: concepto y KV, spot de 30" con cortes de 15" y 6", dos jornadas de fotos (producto y lifestyle), 4 reels «Momentos a sorbos», 18 piezas (redes, vía pública y PDV) y las adaptaciones para kioscos. Salida al aire el lunes 3/2 y entrega de originales el 28/2.

La inversión total es de $ 22.426.000 + IVA. Sabemos que es un poco más que el tope que nos comentaste: armamos el alcance completo para que lo veas, pero hay partidas que se pueden ajustar sin tocar la idea (por ejemplo, las fotos de producto del 1 L).

Para llegar al 3/2 necesitaríamos la aprobación antes del 23/12. Si te sirve, la repasamos por videollamada.

Saludos,
Agustina
""")
    t.add(GABI, [AGUS], at("2024-12-23", "16:05"), cc=[DIEGO, JULI], body="""
Hola Agus,

Gracias. La idea nos gusta mucho, a Diego también.

El tema es el número: con Dirección no puedo pasar de los 20,5. ¿Hablamos el viernes 27 a las 11 y vemos qué se puede sacar? Antes de las fiestas no llego a aprobarla, así que vamos con la aprobación a la vuelta.

Saludos,
Gabi
""")
    t.add(AGUS, [GABI], at("2024-12-31", "09:38"), cc=[DIEGO, JULI], att=[prop_pdf("PROP-25-01-v2")], body="""
Hola Gabi,

Como quedamos en la llamada del viernes, te mando la versión 2 de la propuesta:

- Una sola jornada de fotos, lifestyle con el 200 ml. Los packshots del 1 L salen del banco de imágenes de ustedes.
- Adaptaciones de vía pública y PDV: de 31 a 25 horas.
- Vía pública solo en Córdoba capital; en Rosario el foco pasa al punto de venta.

El total queda en $ 20.300.000 + IVA. En la página «Qué cambió» está la comparación con la v1.

Con la aprobación hasta el 8/1 seguimos llegando al 3/2. Que tengan un muy buen comienzo de año!

Saludos,
Agustina
""")
    t.add(GABI, [AGUS], at("2025-01-13", "15:52"), cc=[DIEGO, JULI], body="""
Hola Agus,

Te confirmo que está aprobada la v2 de la propuesta de verano, por $ 20.300.000 + IVA.

La orden de compra la emite Compras, pero vuelven de vacaciones esta semana. Como supera los 20 M la firma la Gerencia General, así que puede demorar unos días. Igual arranquemos: ¿podemos hacer el kick-off el miércoles 15?

Saludos,
Gabi
""")
    t.add(AGUS, [GABI], at("2025-01-13", "16:20"), cc=[DIEGO, JULI], body="""
Buenísimo, Gabi, gracias!

Miércoles 15 a las 11 por videollamada, te mando la invitación. Llevamos el cronograma de rodaje y, si te parece, aprovechamos para cerrar el calendario de reels del abono de enero.

Caro les manda mañana la factura del anticipo del 50%.

Agustina
""")
    return [b, a1, a2, t]


# =================================================================== P-25-02 · Cuesta Alta, Vendimia 2025 (H02)
def p25_02():
    b = BT("CORREO-BRIEF-P-25-02", "Brief Vendimia 2025", "P-25-02",
           nota="Brief en Word de Ramiro Lucero. Videollamada de arranque el jueves 16/1/2025.")
    b.add(RAMIRO, [AGUS], at("2025-01-13", "19:06"), cc=[JULI],
          att=[drive("Clientes/Bodega Cuesta Alta/Vendimia 2025/Brief Vendimia 2025 - Cuesta Alta (para agencia).docx")],
          body="""
Agustina, buenas tardes.

Como hablamos con Julieta la semana pasada, te mando el brief de la Vendimia. Es la primera vez que trabajamos con una agencia, así que si falta algo avisame.

Lo charlamos el jueves 16 por videollamada, a las 10. Se suma Elena, que maneja el enoturismo.

Saludos,
Ramiro
""")
    b.add(AGUS, [RAMIRO], at("2025-01-14", "09:12"), cc=[JULI], body="""
Hola Ramiro, gracias! Está muy completo.

Jueves 16 a las 10, perfecto. Te mando la invitación con el link. Me sumo con Rocío, nuestra directora de arte.

Saludos,
Agustina
""")
    a1 = approval("PROP-25-02-v1", AGUS, at("2025-01-20", "18:34"), at("2025-01-21", "08:15"), """
Vale, te paso la propuesta para la Vendimia de Cuesta Alta. Concepto «Subí a la cosecha»: dos jornadas en Perdriel, 6 reels, 20 piezas, la landing con reservas y el material para la bodega.

Total: $ 18.350.000 + IVA.

Es la primera vez que contratan agencia. Ramiro está entusiasmado, pero el que decide es el directorio de la bodega. ¿La mando?

Agus
""", """
Sí, mandala. Si sale bien, este cliente queda para el abono: avisale a Juli.

V.
""")
    a2 = approval("PROP-25-02-v2", AGUS, at("2025-02-04", "19:40"), at("2025-02-05", "09:02"), """
Vale, la v2 de Cuesta Alta después de la llamada del lunes con Ramiro: reels de 6 a 4, piezas de 20 a 14 y vinotecas solo de Mendoza.

Queda en $ 16.800.000 + IVA. El directorio la había visto alta. Ramiro dice que con este número la aprueban.

Agus
""", """
OK, adelante.

V.
""")
    t = PT("CORREO-P-25-02", "Propuesta Vendimia 2025 - Bodega Cuesta Alta", "PROP-25-02-v1;PROP-25-02-v2;P-25-02",
           hecho="H02", nota="H02: el 20/2/2025 Ramiro aprueba la v2 (16.800.000) y pide pasar a abono de redes desde abril.")
    t.add(AGUS, [RAMIRO], at("2025-01-21", "10:05"), cc=[ELENA, JULI], att=[prop_pdf("PROP-25-02-v1")], body="""
Hola Ramiro, ¿cómo estás?

Te adjunto la propuesta para la Vendimia 2025: «Subí a la cosecha».

Incluye el concepto y KV, dos jornadas de fotos en el viñedo y la bodega, 6 reels con la gente de la cosecha, 20 piezas, la landing de Vendimia con reservas de visitas y el material para la bodega. La inversión es de $ 18.350.000 + IVA.

Para llegar con las fotos a la cosecha del rosado necesitaríamos arrancar a mediados de febrero. Cualquier duda la vemos por videollamada.

Saludos,
Agustina
""")
    t.add(RAMIRO, [AGUS], at("2025-01-29", "12:47"), cc=[ELENA, JULI], body="""
Agustina, buen día.

Ayer la vio el directorio. La idea les gustó, pero el número les pareció alto para un primer año con agencia. Me pidieron bajar.

¿Podemos hablar el lunes 3 y vemos qué sacar? Yo los reels no los tocaría.

Saludos,
Ramiro
""")
    t.add(AGUS, [RAMIRO], at("2025-02-05", "11:30"), cc=[ELENA, JULI], att=[prop_pdf("PROP-25-02-v2")], body="""
Hola Ramiro,

Como hablamos el lunes, te mando la versión 2:

- Reels: de 6 a 4 (dejamos los dos de «Manos de cosecha» y dos de la bodega).
- Piezas estáticas: de 20 a 14.
- Piezas para vinotecas: solo Mendoza.

El total queda en $ 16.800.000 + IVA. El resto del alcance y los plazos no cambian: si aprueban antes del 14/2, llegamos con las jornadas al 27 y 28/2.

Saludos,
Agustina
""")
    t.add(RAMIRO, [AGUS], at("2025-02-20", "17:18"), cc=[ELENA, JULI], body="""
Agustina, buenas tardes.

Te confirmo que aprobamos la versión 2 por $ 16.800.000 + IVA. Perdón la demora, el directorio se reunió recién ayer.

Otra cosa: queremos que después de la Vendimia sigan con las redes de la bodega. ¿Nos pasan una propuesta de abono para arrancar en abril?

Ya sé que nos atrasamos una semana. Si hay que correr las fechas, las corremos.

Saludos,
Ramiro
""")
    t.add(AGUS, [RAMIRO], at("2025-02-20", "18:02"), cc=[ELENA, JULI], body="""
Ramiro, qué buena noticia, gracias!

Corremos todo una semana: concepto y KV para el lunes 24 y las jornadas en Perdriel el 27 y 28/2, con la cosecha del rosado. Elena, ¿podrás conseguir las autorizaciones de los cosechadores que salgan en cámara?

Mañana les llega la factura del anticipo. La propuesta de abono te la manda Julieta, que está en copia.

Saludos,
Agustina
""")
    return [b, a1, a2, t]


# =================================================================== PROP-X-06 · Gimnasios Pulso, redes (no answer)
def x06():
    a = approval("PROP-X-06", AGUS, at("2025-01-20", "17:51"), at("2025-01-20", "18:30"), """
Vale, te paso para tu OK la propuesta de redes para Gimnasios Pulso (Rosario, 6 sedes). Es la de Carolina Sanz, la que nos pasó Lucía.

Tres meses de abono estándar (febrero a abril), auditoría de cuentas, una jornada de fotos en tres sedes y el kit de plantillas por sede. Total: $ 13.600.000 + IVA.

Agus
""", """
OK. Si contestan, la idea es que siga como abono: en el mail dejalo abierto.

V.
""", subject="OK propuesta redes Gimnasios Pulso")
    t = PT("CORREO-PROP-X-06", "Propuesta gestión de redes - Gimnasios Pulso", "PROP-X-06",
           nota="PROP-X-06 sin respuesta: dos seguimientos de Agustina y ninguna contestación. Pulso vuelve en "
                "septiembre de 2025 con la campaña de verano (P-25-14).")
    t.add(AGUS, [CSANZ], at("2025-01-21", "11:42"), cc=[JULI], att=[prop_pdf("PROP-X-06")], body="""
Hola Carolina, ¿cómo estás?

Gracias por el tiempo el martes pasado. Como quedamos, te paso la propuesta para la gestión de las redes de Pulso.

Arrancamos con una auditoría de las cuentas de las seis sedes, una jornada de fotos en tres de ellas y un kit de plantillas para que cada sede tenga su versión, y seguimos con tres meses de abono, de febrero a abril. Total: $ 13.600.000 + IVA. Si después de esos tres meses les sirve, lo pasamos a un abono mensual.

Quedo atenta a tus comentarios.

Saludos,
Agustina
""")
    t.add(AGUS, [CSANZ], at("2025-02-04", "10:15"), cc=[JULI], body="""
Hola Carolina, ¿pudiste ver la propuesta? Si te sirve, la repasamos en una llamada corta esta semana.

Saludos,
Agustina
""")
    t.add(AGUS, [CSANZ], at("2025-02-18", "12:03"), cc=[JULI], body="""
Hola Carolina, te escribo de nuevo por la propuesta de redes. Si por ahora no avanzan, no hay problema, avisame así la cierro de nuestro lado.

Saludos,
Agustina
""")
    return [a, t]


# =================================================================== PROP-X-12 · Ombú, vuelta a la obra (rejected)
def x12():
    t = PT("CORREO-PROP-X-12", "Propuesta campaña «Volvé a la obra con todo» - Ombú", "PROP-X-12",
           nota="PROP-X-12 rechazada (9.700.000, sin OK de Valeria por ser menor a 10 M). Motivo, solo en el correo: "
                "Compras no aprueba gastos fuera del abono en el primer trimestre; la campaña se hace con las 12 piezas "
                "del abono de marzo.")
    t.add(FACU, [HECTOR], at("2025-02-06", "16:40"), cc=[JULI], att=[prop_pdf("PROP-X-12")], body="""
Hola Héctor, ¿cómo estás?

Te paso la propuesta para la campaña de marzo y abril, «Volvé a la obra con todo», que charlamos en la reunión de enero.

Es una campaña aparte del abono: concepto y KV, una jornada de fotos en el local y en una obra, 3 reels «Kit de vuelta», 8 piezas y el catálogo quincenal de ofertas para mostrador. Total: $ 9.700.000 + IVA.

Para salir el lunes 10/3 necesitaríamos la aprobación antes del 18/2.

Saludos,
Facundo
""")
    t.add(HECTOR, [FACU], at("2025-02-12", "09:24"), cc=[JULI], body="""
Facundo, buen día.

La estuvimos viendo con Marta (Compras). La idea está buena, pero este trimestre no tenemos aprobado ningún gasto de marketing fuera del abono: el directorio cerró así el presupuesto 2025 hasta que veamos cómo arranca la obra.

Hagamos la vuelta a la obra con las 12 piezas del abono de marzo, aunque sea más chico. El catálogo de ofertas lo sigue armando la imprenta, como hasta ahora.

Saludos,
Héctor
""")
    t.add(FACU, [HECTOR], at("2025-02-12", "10:02"), cc=[JULI], body="""
Entendido, Héctor. Armamos la grilla de marzo con la vuelta a la obra como eje y te la mando la semana que viene.

Saludos,
Facundo
""")
    return [t]


# =================================================================== P-25-03 · Andina Farma, packaging OTC (3 versions)
def p25_03():
    b = BT("CORREO-BRIEF-P-25-03", "Brief packaging línea OTC - Andina Farma", "P-25-03",
           nota="Brief FOR-MKT-012 rev. 2. Reunión en la planta de Munro el 11/2/2025; propuesta para el 19/2.")
    b.add(SILVINA, [JULI], at("2025-02-04", "16:03"),
          att=[drive("Clientes/Andina Farma/Packaging OTC 2025/BRIEF OTC rev2 FINAL.pdf")], body="""
Julieta, buenas tardes.

Te envío el brief del rediseño de la línea OTC (revisión 2, la que aprobó Dirección). Son 14 SKU en esta primera etapa.

Te propongo reunirnos el martes 11/2 a las 10 en la planta de Munro, con Graciela Ottone de Asuntos Regulatorios. Necesitaríamos la propuesta para el miércoles 19/2.

Saludos cordiales,
""")
    a1 = approval("PROP-25-03-v1", JULI, at("2025-02-18", "20:10"), at("2025-02-19", "08:31"), """
Vale, te paso la propuesta para Andina Farma (rediseño de packaging de la línea OTC, 14 SKU). Sale mañana.

Total: $ 29.418.000 + IVA. Lo más pesado son los textos regulatorios: 97 horas, porque cada estuche lleva prospecto y leyendas, y Regulatorios revisa todo.

Es un cliente nuevo y grande. Si entramos con esto, tienen dermocosmética para más adelante.
""", """
Ok, mandala. Las 97 horas de regulatorios dejalas como están: si recortan, que no sea eso.

V.
""")
    a2 = approval("PROP-25-03-v2", JULI, at("2025-02-24", "19:02"), at("2025-02-25", "08:05"), """
Vale, Andina v2: discontinúan Andivit C (me lo dijo Silvina el viernes), así que pasamos de 14 a 13 SKU.

$ 27.833.000 + IVA.
""", """
OK.

V.
""")
    a3 = approval("PROP-25-03-v3", JULI, at("2025-03-02", "21:34"), at("2025-03-02", "22:05"), """
Vale, perdón por el domingo. Hernán Sciarra (Compras de Andina) definió el viernes el alcance de la primera etapa: Sueñandi y Andiflex Spray pasan al segundo semestre, quedan 11 SKU. Pidió además una guía de aplicación del sistema para la segunda etapa.

v3: $ 25.200.000 + IVA. Si te parece la mando mañana; es feriado, pero Silvina me dijo que la quiere para el martes.
""", """
Dale, mandala.

V.
""")
    t = PT("CORREO-P-25-03", "Propuesta rediseño de packaging línea OTC - Andina Farma",
           "PROP-25-03-v1;PROP-25-03-v2;PROP-25-03-v3;P-25-03",
           nota="Tres versiones: 14 SKU (19/2), 13 SKU (25/2, sale Andivit C), 11 SKU (3/3, Compras define el alcance el "
                "28/2). Aprobada la v3 el 10/3/2025 con OC 4100-2025-0187 (no hay PDF de la OC en Drive).")
    t.add(JULI, [SILVINA], at("2025-02-19", "12:05"), att=[prop_pdf("PROP-25-03-v1")], body="""
Silvina, buenos días.

Como quedamos en la reunión del martes en Munro, te envío la propuesta para el rediseño de packaging de la línea OTC: 14 SKU, sistema gráfico de la línea, mockups 3D para presentación y e-commerce, supervisión de pruebas de color en imprenta y la adaptación de los textos regulatorios de cada estuche y prospecto.

La inversión es de $ 29.418.000 + IVA. Con la aprobación en la primera semana de marzo, los primeros estuches llegan a imprenta antes del 30/5, como pide el brief.

Quedo a disposición para revisarla con vos y con Graciela.

Saludos,
""")
    t.add(SILVINA, [JULI], at("2025-02-21", "17:46"), body="""
Julieta, gracias por la propuesta.

Como te comenté hoy por teléfono: Dirección decidió discontinuar Andivit C, así que no entra en el rediseño. ¿Me podés enviar la versión con 13 SKU?

Saludos cordiales,
""")
    t.add(JULI, [SILVINA], at("2025-02-25", "10:41"), att=[prop_pdf("PROP-25-03-v2")], body="""
Silvina, te envío la versión 2, sin Andivit C: 13 SKU, por $ 27.833.000 + IVA. El resto del alcance y los plazos no cambian.

Saludos,
""")
    t.add(SCIARRA, [JULI], at("2025-02-28", "13:12"), cc=[SILVINA], body="""
Julieta, buenas tardes.

Soy Hernán Sciarra, de Compras. Revisamos la propuesta con Silvina y con Planeamiento y definimos el alcance de la primera etapa: Sueñandi y Andiflex Spray pasan al segundo semestre, así que serían 11 SKU.

Les pedimos además que coticen una guía de aplicación del sistema gráfico, para que la segunda etapa la pueda resolver la imprenta de estuches con los archivos de ustedes.

Con esa versión la pasamos a aprobación.

Saludos,
""")
    t.add(JULI, [SCIARRA], at("2025-03-03", "10:16"), cc=[SILVINA], att=[prop_pdf("PROP-25-03-v3")], body="""
Hernán, Silvina, buen día.

Les envío la versión 3: 11 SKU (sin Sueñandi ni Andiflex Spray) y la guía de aplicación del sistema para la segunda etapa, de 32 páginas.

El total queda en $ 25.200.000 + IVA. En la última página está la comparación con las versiones anteriores.

Saludos,
""")
    t.add(SILVINA, [JULI], at("2025-03-10", "15:30"), cc=[SCIARRA], body="""
Julieta, buenas tardes.

Te confirmo la aprobación de la versión 3. Compras ya emitió la orden de compra N° 4100-2025-0187, que te llega por el portal de proveedores. Les pedimos que la factura cite ese número.

¿Podemos arrancar con Regulatorios esta misma semana?

Saludos cordiales,
""")
    t.add(JULI, [CARO], at("2025-03-10", "16:05"), kind="fwd", body="""
Caro, aprobaron Andina (P-25-03). Anticipo del 50% sobre $ 25.200.000 + IVA, citando la OC 4100-2025-0187. La OC llega por el portal de proveedores de ellos; si no te llega, avisame y se la pido a Hernán.
""")
    return [b, a1, a2, a3, t]


# =================================================================== PROP-X-13 · Coop. La Unión, sitio web (no answer)
def x13():
    a = approval("PROP-X-13", JULI, at("2025-02-27", "18:02"), at("2025-02-27", "18:40"), """
Vale, la propuesta de sitio web para la Cooperativa La Unión (Pergamino): sitio institucional, área de asociados, pizarra de precios con carga diaria, fotos y textos.

$ 17.400.000 + IVA. Sale mañana.
""", """
OK.

V.
""", subject="OK propuesta sitio web Coop. La Unión")
    t = PT("CORREO-PROP-X-13", "Propuesta sitio web - Cooperativa La Unión", "PROP-X-13",
           nota="PROP-X-13 sin respuesta. La Unión vuelve en mayo de 2025 con la memoria y balance (P-25-08).")
    t.add(JULI, [ERNESTO], at("2025-02-28", "11:08"), att=[prop_pdf("PROP-X-13")], body="""
Ernesto, buenos días.

Gracias por la videollamada del 19/2 con Graciela. Le envío la propuesta para el nuevo sitio de la Cooperativa: sitio institucional de hasta 8 secciones, área de asociados con acceso por usuario, la pizarra de precios con carga diaria, una jornada de fotos en Pergamino y en una sucursal, y los textos.

La inversión es de $ 17.400.000 + IVA. Entendemos que la tiene que aprobar el Consejo de Administración: si necesita una presentación para esa reunión, la armamos.

Saludos cordiales,
""")
    t.add(JULI, [ERNESTO], at("2025-03-14", "10:20"), body="""
Ernesto, ¿cómo está? Le escribo para saber si el Consejo pudo ver la propuesta del sitio.

Saludos,
""")
    t.add(JULI, [ERNESTO], at("2025-04-02", "09:47"), body="""
Ernesto, buen día. Vuelvo sobre la propuesta del sitio web. Si por ahora no avanzan, no hay problema: quedamos a disposición para cuando lo retomen.

Saludos cordiales,
""")
    return [a, t]


# =================================================================== PROP-X-05 · Frigorífico Pampa Sur (rejected)
def x05():
    t = PT("CORREO-PROP-X-05", "Presupuesto actualización de marca - Frigorífico Pampa Sur", "PROP-X-05",
           nota="PROP-X-05 rechazada (5.300.000). Motivo: lo resuelve el diseñador que les hace los rótulos.")
    t.add(FACU, [ETCHART], at("2025-03-02", "20:31"), cc=[JULI], att=[prop_pdf("PROP-X-05")], body="""
Gustavo, buenas noches.

Como quedamos en la videollamada del martes con Lorena, le envío el presupuesto para la actualización de la marca: redibujo del isologo, guía de uso, papelería, ploteo de los tres modelos de camión y rótulos de caja master.

Total: $ 5.300.000 + IVA. Con la aprobación a mediados de marzo, los archivos de ploteo quedan listos a fines de abril, antes de que llegue la flota nueva.

Saludos,
Facundo
""")
    t.add(ETCHART, [FACU], at("2025-03-11", "08:52"), body="""
Facundo, buen día.

Gracias por el presupuesto. Lo vimos con la gerencia y vamos a resolverlo con el diseñador que nos hace los rótulos de caja desde hace años: conoce la planta y lo de exportación, y para los camiones con eso nos alcanza.

Quedamos en contacto.

Saludos,
""")
    return [t]


# =================================================================== PROP-X-17 · Universidad Tres Fuentes (no answer)
def x17():
    a = approval("PROP-X-17", AGUS, at("2025-03-07", "17:20"), at("2025-03-07", "18:02"), """
Vale, la propuesta de posgrados para la Universidad Tres Fuentes («Volver a elegir»). Dos jornadas en la sede, 8 testimonios en video, 16 piezas y landing con formulario a admisiones.

$ 18.400.000 + IVA. La mando mañana, que Silvia Ocampo la quiere para la reunión del lunes con el rector.
""", """
Ok. Es la universidad del convenio de pasantías, así que tratala con cuidado.

V.
""", subject="OK propuesta posgrados Tres Fuentes")
    t = PT("CORREO-PROP-X-17", "Propuesta campaña posgrados 2025 - Universidad Tres Fuentes", "PROP-X-17",
           nota="PROP-X-17 sin respuesta.")
    t.add(AGUS, [SOCAMPO], at("2025-03-08", "11:04"), cc=[JULI], att=[prop_pdf("PROP-X-17")], body="""
Silvia, buenos días.

Le envío la propuesta para la campaña de lanzamiento de la oferta de posgrados 2025, «Volver a elegir», para que la tenga antes de la reunión del lunes.

Incluye el concepto y KV, dos jornadas de fotos y grabación en la sede, 8 testimonios en video corto con egresados, 16 piezas y la landing de posgrados con el formulario conectado a admisiones. La inversión es de $ 18.400.000 + IVA.

Quedo atenta a sus comentarios.

Saludos cordiales,
Agustina
""")
    t.add(AGUS, [SOCAMPO], at("2025-03-19", "12:30"), cc=[JULI], body="""
Silvia, ¿cómo está? Le escribo para saber si pudieron ver la propuesta con el rector. Las inscripciones abren en abril, así que si avanzan tendríamos que arrancar a fin de mes.

Saludos,
Agustina
""")
    return [a, t]


# =================================================================== PROP-X-04 · Aloe Cosmética (rejected)
def x04():
    t = PT("CORREO-PROP-X-04", "Propuesta campaña otoño-invierno - Aloe Cosmética Natural", "PROP-X-04",
           nota="PROP-X-04 rechazada (7.700.000). Motivo: este invierno trabajan con influencers por canje.")
    t.add(JULI, [PBIANCHI], at("2025-03-15", "12:10"), att=[prop_pdf("PROP-X-04")], body="""
Hola Paula, ¿cómo estás?

Te paso la propuesta para la campaña de otoño-invierno de la línea Piel de invierno: «Abrigá tu piel».

Incluye la idea y el KV, una jornada de fotos de producto en estudio, 4 reels del ritual, 10 piezas y el exhibidor, el afiche y la tarjeta para los puntos de venta. Total: $ 7.700.000 + IVA.

Si te sirve, la vemos el jueves en tu local.

Saludos,
""")
    t.add(PBIANCHI, [JULI], at("2025-03-24", "21:15"), body="""
Hola Juli! Perdón la demora.

Nos encantó, en serio, sobre todo lo del ritual. Pero la inversión nos queda grande para este invierno. Lo vamos a hacer con influencers por canje, como el año pasado, y las fotos las saca mi socia.

Si el año que viene nos va mejor, te escribo.

Besos,
Paula
""")
    return [t]


# =================================================================== PROP-X-08 · Óptica Mirada, rediseño de marca (rejected)
def x08():
    a = approval("PROP-X-08", AGUS, at("2025-04-08", "18:45"), at("2025-04-09", "08:20"), """
Vale, Óptica Mirada: rediseño de marca para las 9 ópticas (identidad, fachadas y señalética, estuche y bolsa, papelería, piezas de lanzamiento).

$ 18.600.000 + IVA. Las fachadas son lo más caro porque hay que relevar cada local.
""", """
Ok, mandala.

V.
""", subject="OK propuesta Óptica Mirada")
    t = PT("CORREO-PROP-X-08", "Propuesta rediseño de marca - Óptica Mirada", "PROP-X-08",
           nota="PROP-X-08 rechazada. Motivo: los socios postergan el cambio de marca hasta abrir las dos ópticas nuevas.")
    t.add(AGUS, [GALLARDO], at("2025-04-09", "12:12"), cc=[JULI], att=[prop_pdf("PROP-X-08")], body="""
Verónica, buenos días.

Gracias por recibirnos en la casa central. Te envío la propuesta para el rediseño de la marca de Óptica Mirada: identidad completa con manual, aplicación en fachadas y señalética de los 9 locales (incluye el relevamiento y los planos), estuche, paño y bolsa, papelería y las piezas de lanzamiento para redes y vidrieras.

La inversión es de $ 18.600.000 + IVA.

Saludos,
Agustina
""")
    t.add(GALLARDO, [AGUS], at("2025-04-25", "10:37"), cc=[JULI], body="""
Agustina, buen día.

Lo hablamos entre los socios y decidimos postergar el cambio de marca. Este año abrimos dos ópticas nuevas (Belgrano y San Isidro) y no queremos cambiar fachadas mientras tanto. Lo retomamos más adelante.

Gracias por el trabajo, la propuesta está muy bien.

Saludos,
""")
    return [a, t]


# =================================================================== P-25-05 · Turismo Glaciar, invierno 2025
def p25_05():
    a = approval("PROP-25-05-v1", FACU, at("2025-04-10", "19:05"), at("2025-04-11", "08:44"), """
Vale, te paso la propuesta de invierno para Turismo Glaciar (El Calafate), «El glaciar en silencio»: dos jornadas de fotos y video allá, 5 reels, 10 piezas y el kit para agencias.

$ 12.600.000 + IVA, con pasajes y estadía a cargo de ellos.
""", """
OK. Que quede escrito que pasajes y estadía los pagan ellos.

V.
""", subject="OK propuesta invierno Turismo Glaciar")
    t = PT("CORREO-P-25-05", "Propuesta campaña invierno 2025 - Turismo Glaciar", "PROP-25-05-v1;P-25-05",
           nota="Aceptada el 28/4/2025 por mail (Facundo Ibáñez).")
    t.add(FACU, [FIBANEZ], at("2025-04-11", "10:22"), cc=[JULI], att=[prop_pdf("PROP-25-05-v1")], body="""
Facundo, ¿cómo estás?

Como quedamos en la videollamada del jueves 3, te paso la propuesta para la temporada de invierno: «El glaciar en silencio».

Incluye el concepto y KV, dos jornadas de fotos y video en el glaciar y en la estancia, 5 reels, 10 piezas y el kit para agencias y operadores. La inversión es de $ 12.600.000 + IVA. Los pasajes y la estadía del equipo quedan a cargo de ustedes, como hablamos.

Para tener el material antes de las vacaciones de invierno, lo ideal sería viajar en la primera quincena de mayo.

Abrazo,
Facundo Romero
""")
    t.add(FIBANEZ, [FACU], at("2025-04-28", "12:05"), cc=[JULI], body="""
Facundo, avancemos con la propuesta tal cual.

Perdón la demora, estuvimos con la Semana Santa a full. Para el viaje, ¿les sirve del 12 al 15 de mayo? Ya tenemos lugar en la estancia.

Saludos,
Facundo Ibáñez
""")
    t.add(FACU, [FIBANEZ], at("2025-04-28", "12:40"), cc=[JULI], body="""
Genial, gracias! Del 12 al 15 nos sirve. Te confirmo los nombres del equipo esta semana para los pasajes.

Abrazo,
Facundo
""")
    return [a, t]


# =================================================================== P-25-06 · Northfield, Spring catalog (USD)
def p25_06():
    b = BT("CORREO-BRIEF-P-25-06", "Creative brief - Spring 2026 Dealer Catalog", "P-25-06",
           nota="Brief en inglés. Llamada de presentación el martes 29/4/2025; propuesta pedida para el lunes 5/5.")
    b.add(MEGAN_S, [JULI_EN], at("2025-04-24", "12:31"), cc=[TYLER],
          att=[drive("Clientes/Northfield Outdoor (USA)/Spring 2026 catalog/NF_CreativeBrief_Spring26_DealerCatalog.pdf")],
          body="""
Hi Julieta,

Great to e-meet you. Attached is our creative brief for the Spring 2026 dealer catalog and the social launch kit.

Could we do an intro call on Tuesday, April 29, at 11 am Denver time? Tyler (our marketing manager) will join. We would need your proposal by Monday, May 5.

Best,
Megan
""")
    b.add(JULI_EN, [MEGAN_S], at("2025-04-24", "13:20"), cc=[TYLER], body="""
Hi Megan,

Thank you, the brief is very clear. Tuesday, April 29, at 11 am Denver time (2 pm here) works for us. I'll send an invite with a Google Meet link.

Looking forward to it,
Julieta
""")
    t = PT("CORREO-P-25-06", "Proposal - Spring 2026 Catalog & Social Assets", "PROP-25-06-v1;PROP-25-06-v2;P-25-06",
           nota="USD 20.000 (v1, 5/5/2025) y USD 18.000 (v2, 12/5). Aprobada el 20/5 con el MSA y el SOW 1 firmados. "
                "Sin OK de Valeria (propuestas en dólares).")
    t.add(JULI_EN, [MEGAN_S], at("2025-05-05", "12:48"), cc=[TYLER], att=[prop_pdf("PROP-25-06-v1")], body="""
Hi Megan,

Following our call last Tuesday, please find attached our proposal for the Spring 2026 catalog and social assets.

In short: art direction, a 48-page catalog layout, 90 social assets and retouching, with final files and handoff by June 30. Total: USD 20,000, billed 100% on delivery.

Happy to walk you and Tyler through it.

Best,
Julieta
""")
    t.add(MEGAN_S, [JULI_EN], at("2025-05-08", "17:02"), cc=[TYLER], body="""
Hi Julieta,

Thanks, we love the approach. The budget we have approved for this project is USD 18,000, though.

Could we bring the catalog down to 44 pages (we are merging the two hydration spreads) and the social assets to 60? Everything else stays.

Best,
Megan
""")
    t.add(JULI_EN, [MEGAN_S], at("2025-05-12", "11:15"), cc=[TYLER], att=[prop_pdf("PROP-25-06-v2")], body="""
Hi Megan,

Here is version 2: 44-page catalog and 60 social assets, same art direction and timeline. Total: USD 18,000.

Best,
Julieta
""")
    t.add(MEGAN_S, [JULI_EN], at("2025-05-20", "14:36"), cc=[TYLER], body="""
Hi Julieta,

We're good to go with version 2. I just sent the Master Services Agreement and SOW 1 for this project through our e-signature workflow: the MSA goes to Valeria and the SOW to you. Invoices go to ap@northfieldoutdoor.com; payment terms are net 45.

Let's kick off next week.

Best,
Megan
""")
    t.add(JULI_EN, [MEGAN_S], at("2025-05-20", "15:26"), cc=[TYLER, VALE],
          att=[drive("Contratos/Clientes/Northfield Outdoor/Northfield Outdoor - Master Services Agreement + SOW 1 (signed).pdf")],
          body="""
Great news, thank you Megan! Both are signed: Valeria signed the MSA and I signed the SOW. I'm attaching the completed copy for your records.

I'll set up the kickoff for Tuesday, May 27.

Best,
Julieta
""")
    return [b, t]


# =================================================================== PROP-X-02 · Kunan Tech, redes 2025 (rejected)
def x02():
    a = approval("PROP-X-02", JULI, at("2025-05-09", "18:25"), at("2025-05-09", "19:10"), """
Vale, la propuesta de redes para Kunan Tech (la fintech de Córdoba): tres meses de abono, estrategia, media jornada de fotos y plantillas de carruseles.

$ 11.600.000 + IVA. La mando mañana.
""", """
OK. Son una startup: que el plan de pagos quede claro.

V.
""", subject="OK propuesta redes Kunan")
    t = PT("CORREO-PROP-X-02", "Propuesta redes sociales - Kunan Tech", "PROP-X-02",
           nota="PROP-X-02 rechazada. Motivo: no suman costos fijos hasta cerrar la ronda semilla. Kunan vuelve en mayo "
                "de 2026 con el lanzamiento de la app (P-26-08).")
    t.add(JULI, [EZEQ_K], at("2025-05-10", "10:32"), att=[prop_pdf("PROP-X-02")], body="""
Ezequiel, ¿cómo estás?

Gracias por la videollamada del martes con el equipo comercial. Te paso la propuesta para las redes de Kunan Cobros: estrategia y línea editorial, media jornada de fotos del equipo y de clientes, plantillas de carruseles explicativos y tres meses de abono, de junio a agosto.

Total: $ 11.600.000 + IVA. Con la aprobación hasta el 30/5 arrancamos el lunes 2/6.

Saludos,
""")
    t.add(EZEQ_K, [JULI], at("2025-05-21", "19:48"), body="""
Julieta, gracias por la propuesta y por el tiempo.

Lo hablamos con Bruno (nuestro CFO): hasta cerrar la ronda semilla no vamos a sumar costos fijos. Las redes las va a llevar una persona del equipo, con lo que podamos.

Cuando lancemos la app nueva, seguramente los llamemos.

Abrazo,
Ezequiel
""")
    return [a, t]


# =================================================================== P-25-07 · Ribera Norte torre 2
def p25_07():
    b = BT("CORREO-BRIEF-P-25-07", "Brief lanzamiento Ribera Norte Torre 2 (COM-BR-2025-04)", "P-25-07",
           nota="Brief COM-BR-2025-04. Reunión en el showroom el 6/5/2025.")
    b.add(LORENA, [FACU], at("2025-04-29", "18:12"), cc=[MOCAMPO, JULI],
          att=[drive("Clientes/Grupo Ribera/Lanzamiento Ribera Norte T2/Brief lanzamiento Ribera Norte Torre 2 - COM-BR-2025-04.pdf")],
          body="""
Facundo, buenas tardes.

Adjunto el brief para el lanzamiento de la Torre 2 de Ribera Norte. Es aparte del abono.

Te propongo que nos reunamos el martes 6/5 a las 11 en el showroom, con Martín Ocampo (Comercial). Después de eso, la propuesta.

Saludos,
""")
    a1 = approval("PROP-25-07-v1", FACU, at("2025-05-15", "18:40"), at("2025-05-15", "20:02"), """
Vale, te paso la propuesta para Ribera Norte Torre 2: identidad del proyecto, concepto y KV, 10 renders (solo la dirección de arte; los paga Ribera directo a Vértice), dron, landing al CRM, 4 reels, 24 piezas, gráfica de obra, mailing y folleto.

$ 33.514.000 + IVA. Sale mañana.
""", """
Ok. Que en «No incluye» quede bien claro el precio de los renders de Vértice: que nadie piense que los facturamos nosotros.

V.
""", subject="OK propuesta Ribera Norte T2")
    a2 = approval("PROP-25-07-v2", FACU, at("2025-05-23", "17:55"), at("2025-05-23", "18:30"), """
Vale, Ribera v2 después de la llamada con Lorena y Martín: renders de 10 a 8, reels de 4 a 3, piezas de 24 a 18 y el folleto solo digital.

$ 30.800.000 + IVA. La mando el lunes.
""", """
OK.

V.
""", subject="OK propuesta Ribera Norte T2 v2")
    t = PT("CORREO-P-25-07", "Propuesta lanzamiento Ribera Norte - Torre 2", "PROP-25-07-v1;PROP-25-07-v2;P-25-07",
           nota="v1 33.514.000 (16/5/2025), v2 30.800.000 (26/5). Lorena aprueba la v2 el 5/6; OC 2025-00157 por mail "
                "el sábado 7/6. Lista de espera de torre 2: 312 personas al 20/5.")
    t.add(FACU, [LORENA], at("2025-05-16", "12:30"), cc=[MOCAMPO, JULI], att=[prop_pdf("PROP-25-07-v1")], body="""
Lorena, Martín, buenas tardes.

Les envío la propuesta para el lanzamiento de la Torre 2: «Más río».

Incluye la identidad del proyecto, el concepto y KV, la dirección de arte de 10 renders, la jornada de dron con las vistas reales, la landing con el formulario al CRM, 4 reels, 24 piezas, la gráfica de obra, el mailing a propietarios de la torre 1 y el folleto de venta. La inversión es de $ 33.514.000 + IVA.

Los renders los produce Estudio Vértice 3D y los contrata Ribera directamente (en «No incluye» está el precio por render que nos pasaron). Nosotros hacemos el brief, los encuadres y la revisión.

Saludos,
Facundo
""")
    t.add(LORENA, [FACU], at("2025-05-20", "16:24"), cc=[MOCAMPO, JULI], body="""
Facundo, buenas tardes.

Gracias. Un dato para la propuesta: la lista de espera de la torre 2 ya tiene 312 personas, así que el mailing a propietarios y a la lista pesa más que la pauta.

El total está por encima de lo que tenemos aprobado. ¿Podemos hablar el jueves 22 con Martín y lo ajustamos?

Saludos,
""")
    t.add(FACU, [LORENA], at("2025-05-26", "10:50"), cc=[MOCAMPO, JULI], att=[prop_pdf("PROP-25-07-v2")], body="""
Lorena, Martín, buen día.

Como hablamos el jueves, les mando la versión 2:

- Renders: de 10 a 8 (dirección de arte).
- Reels: de 4 a 3.
- Piezas: de 24 a 18.
- Folleto de venta: solo digital.

El total queda en $ 30.800.000 + IVA. Mantenemos la preventa a propietarios el 14/7 y el lanzamiento abierto el 4/8.

Saludos,
Facundo
""")
    t.add(LORENA, [FACU], at("2025-06-05", "18:44"), cc=[MOCAMPO, JULI],
          att=[drive("Contratos/Clientes/Grupo Ribera/Presupuestos aceptados/P-25-07 Presupuesto aceptado - Lanzamiento Ribera Norte (torre 2) FIRMADO.pdf")],
          body="""
Facundo, buenas tardes.

Te adjunto la versión 2 firmada: está aprobada. Compras les envía la orden de compra en estos días; las facturas tienen que citar el número de OC.

¿Hacemos el kick-off el martes 10 en Nordelta?

Saludos,
""")
    t.add(FACU, [LORENA], at("2025-06-05", "19:10"), cc=[MOCAMPO, JULI], body="""
Buenísimo, Lorena, gracias! Martes 10 a las 10 en Nordelta, vamos con Tomás y Rocío.

Saludos,
Facundo
""")
    return [b, a1, a2, t]


# =================================================================== P-25-08 · Coop. La Unión, memoria 2024
def p25_08():
    t = PT("CORREO-P-25-08", "Propuesta diseño memoria y balance 2024 - Cooperativa La Unión", "PROP-25-08-v1;P-25-08",
           nota="9.100.000, sin OK de Valeria (menos de 10 M). Aprobada por el Consejo el 9/6/2025; aviso por mail el 10/6.")
    t.add(AGUS, [ERNESTO], at("2025-05-26", "12:15"), cc=[JULI], att=[prop_pdf("PROP-25-08-v1")], body="""
Ernesto, buenos días.

Gracias por recibirnos en Pergamino el martes. Le envío la propuesta para el diseño de la memoria y balance 2024: edición institucional impresa y la versión digital navegable para el sitio.

La inversión es de $ 9.100.000 + IVA. Con la aprobación en la primera semana de junio, la memoria queda lista el 31/7, antes de la asamblea.

Saludos cordiales,
Agustina
""")
    t.add(ERNESTO, [AGUS], at("2025-06-10", "09:31"), cc=[JULI], body="""
Agustina, buenos días.

El Consejo de Administración aprobó ayer la propuesta. Le pido a Silvia Carrizo que le mande los textos de la memoria y los estados contables, que todavía está revisando el Estudio Marchetti.

Saludos,
""")
    t.add(AGUS, [ERNESTO], at("2025-06-10", "10:04"), cc=[JULI], body="""
Ernesto, muchas gracias. Apenas tengamos los textos le mandamos el plan de trabajo con las fechas de revisión.

Saludos,
Agustina
""")
    return [t]


# =================================================================== PROP-X-03 · Hostel Bambú (rejected)
def x03():
    a = approval("PROP-X-03", AGUS, at("2025-05-27", "18:20"), at("2025-05-28", "08:10"), """
Vale, Hostel Bambú (Palermo y Puerto Iguazú): campaña de invierno «Preguntale a Bambú», dos jornadas de fotos, 8 reels, 12 piezas, landing bilingüe de reserva directa.

$ 15.200.000 + IVA.
""", """
OK. Me parece mucho para un hostel, pero probá.

V.
""", subject="OK propuesta Hostel Bambú")
    t = PT("CORREO-PROP-X-03", "Propuesta campaña invierno - Hostel Bambú", "PROP-X-03",
           nota="PROP-X-03 rechazada. Motivo: no les da la facturación del invierno; siguen con Instagram propio y algo de pauta.")
    t.add(AGUS, [FERRAN], at("2025-05-28", "11:36"), cc=[JULI], att=[prop_pdf("PROP-X-03")], body="""
Hola Eze, ¿cómo va?

Te paso la propuesta para la temporada de invierno de los dos hostels: «Preguntale a Bambú».

Incluye la línea gráfica, dos jornadas de fotos (Palermo y Puerto Iguazú), 8 reels con recomendaciones del equipo, 12 piezas, la landing de reserva directa en castellano e inglés y la guía del destino. Total: $ 15.200.000 + IVA.

Abrazo,
Agustina
""")
    t.add(FERRAN, [AGUS], at("2025-06-06", "23:12"), cc=[JULI], body="""
Agus, gracias por la propuesta, está buenísima.

Hicimos números y con lo que facturamos en invierno no nos da. Vamos a seguir con el Instagram como lo manejamos nosotros y ponerle algo de pauta en julio.

Abrazo grande,
Eze
""")
    return [a, t]


# =================================================================== PROP-X-15 · Editorial Cometa, fiestas 2025 (rejected)
def x15():
    a = approval("PROP-X-15", AGUS, at("2025-07-09", "18:02"), at("2025-07-10", "08:35"), """
Vale, Editorial Cometa, campaña de fin de año «Para abrir en enero»: spot de 30", fotos, 5 reels con autores, 16 piezas, guía de regalos y material para librerías.

$ 22.400.000 + IVA.
""", """
OK, mandala.

V.
""", subject="OK propuesta fiestas Editorial Cometa")
    t = PT("CORREO-PROP-X-15", "Propuesta campaña fin de año 2025 - Editorial Cometa", "PROP-X-15",
           nota="PROP-X-15 rechazada. Motivo: la campaña de fin de año la hace la distribuidora en librerías. Marcela "
                "adelanta la colección juvenil de septiembre (P-25-15).")
    t.add(AGUS, [MARCELA], at("2025-07-10", "11:47"), cc=[JULI], att=[prop_pdf("PROP-X-15")], body="""
Marcela, buenos días.

Te envío la propuesta para la campaña de fin de año: «Para abrir en enero».

Incluye concepto y KV, un spot de 30" con versiones de 15" y 6", fotos de producto y de lectores, 5 reels con autores y lectores, 16 piezas, la guía de regalos online y el material para librerías. La inversión es de $ 22.400.000 + IVA.

Saludos,
Agustina
""")
    t.add(MARCELA, [AGUS], at("2025-07-23", "13:20"), cc=[JULI], body="""
Agustina, buenas tardes.

Gracias por la propuesta. Este fin de año la campaña en librerías la hace la distribuidora, que pone la mayor parte del dinero, y no llegamos a sumar una campaña propia de este tamaño.

En septiembre lanzamos una colección juvenil nueva y ahí sí me gustaría trabajar con ustedes. Te mando el brief cuando lo tengamos.

Saludos,
""")
    return [a, t]


# =================================================================== P-25-09 · Lácteos, Sin Lactosa
def p25_09():
    b = BT("CORREO-BRIEF-P-25-09", "Brief lanzamiento Sin Lactosa (MKT-2025-019)", "P-25-09",
           nota="Brief MKT-2025-019 rev. 1 de Natalia Prieto. Reunión en la planta el 8/7/2025; propuesta para el lunes 21/7.")
    b.add(NATALIA, [AGUS], at("2025-07-02", "11:18"), cc=[GABI, JULI],
          att=[drive("Clientes/Lácteos del Plata/Lanzamiento Sin Lactosa 2025/BRIEF SIN LACTOSA_LDP rev1.pdf")], body="""
Agustina, buen día.

Por indicación de Gabriela te envío el brief del lanzamiento de la línea Sin Lactosa (leches, yogur bebible y queso cremoso). Sale a la venta el 1/9.

Les proponemos la reunión de brief el martes 8/7 en la planta, a las 10.30. Les vamos a presentar el estudio de mayo.

La propuesta la necesitamos hasta el lunes 21/7, por mail a Gabriela con copia a mí.

Saludos,
""")
    b.add(AGUS, [NATALIA], at("2025-07-02", "12:05"), cc=[GABI, JULI], body="""
Natalia, gracias! El 8/7 a las 10.30 estamos con Tomás en la planta.

Saludos,
Agustina
""")
    a1 = approval("PROP-25-09-v1", AGUS, at("2025-07-18", "19:22"), at("2025-07-19", "11:05"), """
Vale, Sin Lactosa para Lácteos: «Volvé a la leche». Spot con cortes, 2 jornadas de fotos, 6 reels «Primeras veces», 28 piezas, landing con buscador de puntos de venta y góndola adaptada por cadena.

$ 29.455.000 + IVA. La mando el domingo a la noche para que Gabi la tenga el lunes temprano: la pidieron para el 21.
""", """
OK. Es mucho más que verano: ojalá Gabi tenga presupuesto, la de invierno no salió por esto mismo.

V.
""", subject="OK propuesta Sin Lactosa")
    a2 = approval("PROP-25-09-v2", AGUS, at("2025-07-25", "18:05"), at("2025-07-25", "18:50"), """
Vale, Sin Lactosa v2 después de la llamada del jueves con Gabi y Natalia: el reel con nutricionista lo hace prensa de Lácteos, el kit para consultorios pasa a octubre (fuera de este proyecto) y las islas de degustación solo en 80 súper de Córdoba y Rosario. Queda 1 jornada de fotos, 5 reels y 24 piezas.

$ 26.600.000 + IVA. Sale mañana.
""", """
OK.

V.
""", subject="OK propuesta Sin Lactosa v2")
    t = PT("CORREO-P-25-09", "Propuesta lanzamiento Sin Lactosa - Volvé a la leche", "PROP-25-09-v1;PROP-25-09-v2;P-25-09",
           nota="v1 29.455.000 (domingo 20/7/2025) y v2 26.600.000 (sábado 26/7). Gabi aprueba el viernes 1/8; "
                "OC-4500120791 fechada domingo 3/8, llega el lunes 4/8.")
    t.add(AGUS, [GABI], at("2025-07-20", "22:14"), cc=[NATALIA, JULI], att=[prop_pdf("PROP-25-09-v1")], body="""
Hola Gabi, Natalia, buenas noches.

Les adjunto la propuesta para el lanzamiento de Sin Lactosa: «Volvé a la leche».

Incluye el concepto y KV, spot de 30" con cortes, dos jornadas de fotos (producto y lifestyle), 6 reels «Primeras veces», 28 piezas, la landing con buscador de puntos de venta y las adaptaciones de góndola por cadena. La inversión es de $ 29.455.000 + IVA. La pauta va aparte: Florencia les presenta el plan si la gestionamos nosotros.

Para el teaser del 25/8 y el lanzamiento del 1/9 necesitaríamos la aprobación a fin de mes.

Saludos,
Agustina
""")
    t.add(GABI, [AGUS], at("2025-07-22", "10:31"), cc=[NATALIA, JULI], body="""
Hola Agus,

Gracias. Nos gusta mucho «Volvé a la leche».

Está arriba de lo que tengo para el lanzamiento. Te propongo que lo veamos el jueves 24 a las 15 con Natalia: hay cosas que podemos resolver nosotros (prensa tiene una nutricionista) y otras que se pueden correr.

Saludos,
Gabi
""")
    t.add(AGUS, [GABI], at("2025-07-26", "10:34"), cc=[NATALIA, JULI], att=[prop_pdf("PROP-25-09-v2")], body="""
Hola Gabi, Natalia,

Les mando la versión 2 con lo que hablamos el jueves:

- El reel con la nutricionista lo produce prensa de Lácteos; nosotros lo editamos dentro de los 5 reels.
- El kit para consultorios pasa a octubre y queda fuera de este proyecto.
- Islas de degustación: afiche y bandeja para 80 súper de Córdoba y Rosario.
- Una sola jornada de fotos y 24 piezas.

El total queda en $ 26.600.000 + IVA.

Saludos,
Agustina
""")
    t.add(GABI, [AGUS], at("2025-08-01", "17:12"), cc=[NATALIA, JULI], body="""
Hola Agus,

Aprobada la v2 de Sin Lactosa por $ 26.600.000 + IVA. Ya está cargada la solicitud; como pasa los 20 M, la OC la firma la Gerencia General y les llega de Compras.

El lunes 4 hacemos el kick-off, y que Florencia presente el plan de medios.

Saludos,
Gabi
""")
    t.add(AGUS, [GABI], at("2025-08-01", "17:40"), cc=[NATALIA, JULI], body="""
Gracias, Gabi! El lunes 4 a las 11, con Flor y el plan de medios. Arrancamos.

Agustina
""")
    return [b, a1, a2, t]


# =================================================================== P-25-10 · Café Alfaro
def p25_10():
    a1 = approval("PROP-25-10-v1", AGUS, at("2025-07-31", "18:44"), at("2025-08-01", "08:12"), """
Vale, Café Alfaro (el tostadero de Gorriti): marca, packaging de 3 formatos (bolsa de 250 g, de 1 kg y la lata de regalo), etiquetas por origen, fotos y un video de presentación.

$ 12.207.000 + IVA.
""", """
Ok. Joaquín es amigo de Tomás, así que cuidado con los descuentos por amistad.

V.
""", subject="OK propuesta Café Alfaro")
    a2 = approval("PROP-25-10-v2", AGUS, at("2025-08-08", "17:30"), at("2025-08-08", "18:15"), """
Vale, Alfaro v2: sale la lata de regalo (la dejan para fin de año), quedan 2 formatos, y las etiquetas suben de 20 a 24 horas porque suman 2 microlotes.

$ 10.900.000 + IVA.
""", """
OK.

V.
""", subject="OK propuesta Café Alfaro v2")
    t = PT("CORREO-P-25-10", "Propuesta marca y packaging - Café Alfaro", "PROP-25-10-v1;PROP-25-10-v2;P-25-10",
           nota="v1 12.207.000 (1/8/2025), v2 10.900.000 (sábado 9/8, sin la lata de regalo). Aceptada el 18/8.")
    t.add(AGUS, [JOAQUIN], at("2025-08-01", "11:05"), cc=[JULI], att=[prop_pdf("PROP-25-10-v1")], body="""
Hola Joaquín, ¿cómo estás?

Gracias otra vez por la visita al tostadero. Te paso la propuesta para la marca y el packaging: isologo, paleta y guía, packaging para tres formatos (bolsa con válvula de 250 g y de 1 kg, y la lata de regalo), etiquetas por origen y sticker de tueste, una jornada de fotos, el video de presentación y la primera tirada de etiquetas.

Total: $ 12.207.000 + IVA.

Abrazo,
Agustina
""")
    t.add(JOAQUIN, [AGUS], at("2025-08-05", "20:16"), cc=[JULI], body="""
Agus, buenísima la propuesta.

La lata de regalo la dejamos para fin de año, todavía no tenemos proveedor. ¿Me la podés sacar? Y a las etiquetas sumale los dos microlotes que tostamos aparte: serían los 6 orígenes más 2 microlotes.

Abrazo,
Joaquín
""")
    t.add(AGUS, [JOAQUIN], at("2025-08-09", "12:20"), cc=[JULI], att=[prop_pdf("PROP-25-10-v2")], body="""
Joaquín, te paso la versión 2: sin la lata (dos formatos de bolsa) y con las etiquetas de los 6 orígenes y los 2 microlotes.

Queda en $ 10.900.000 + IVA.

Abrazo,
Agustina
""")
    t.add(JOAQUIN, [AGUS], at("2025-08-18", "09:40"), cc=[JULI], body="""
Dale, avancemos.

¿Cuándo arrancamos? Las bolsas nuevas las tengo que pedir a fin de septiembre.

J.
""")
    t.add(AGUS, [JOAQUIN], at("2025-08-18", "10:12"), cc=[JULI], body="""
Genial, Joaquín! Arrancamos esta semana. El jueves te mandamos el cronograma con las fechas de aprobación de la marca, así llegás con las bolsas.

Abrazo,
Agustina
""")
    return [a1, a2, t]


# =================================================================== P-25-11 · Norte Grande, POP Q4
def p25_11():
    b = BT("CORREO-BRIEF-P-25-11", "Solicitud de propuesta - Campaña de trade Q4 2025 (TM 07/2025)", "P-25-11",
           nota="Solicitud de propuesta N° 07/2025. Reunión en Tucumán el jueves 24/7/2025.")
    b.add(SERGIO, [JULI], at("2025-07-16", "12:08"),
          att=[drive("Clientes/Norte Grande (Distribuidora)/POP Q4 2025/Solicitud propuesta Trade Q4 - NG 07-2025.pdf")],
          body="""
Julieta, buenos días.

Adjunto la solicitud de propuesta para la campaña de trade del cuarto trimestre (material POP para la red de clientes: canasta navideña, Cosecha del Norte y bebidas).

Los esperamos en Tucumán el jueves 24/7 a las 10, con Mariela Juárez (Ventas). El material tiene que estar en nuestro depósito a mediados de octubre: los vendedores arrancan la preventa de fin de año el 20/10.

Saludos,
""")
    b.add(JULI, [SERGIO], at("2025-07-16", "13:02"), body="""
Sergio, buenos días. Gracias, recibido.

Confirmo el jueves 24 a las 10 en Tucumán: viajo con Rocío Benítez, nuestra directora de arte.

Saludos,
""")
    a = approval("PROP-25-11-v1", JULI, at("2025-08-01", "18:40"), at("2025-08-02", "10:15"), """
Vale, Norte Grande (Tucumán), POP Q4: concepto, 18 piezas originales, 60 h de adaptaciones, artes finales, fotos de producto, 3 videos para salones, kit de vendedores e impresión y envío de 40 kits (Gráfica Belgrano, flete incluido).

$ 15.400.000 + IVA. Entrega en su depósito el 15/10, si aprueban artes hasta el 26/9 y nos mandan las muestras antes del 8/9. La mando el domingo.
""", """
OK. La impresión y el flete van con precio cerrado: pedile a Rocío el presupuesto de Gráfica antes de comprometer la fecha.

V.
""", subject="OK propuesta Norte Grande POP")
    t = PT("CORREO-P-25-11", "Propuesta trade marketing Q4 2025 - Material POP", "PROP-25-11-v1;P-25-11",
           nota="Enviada el domingo 3/8/2025. Promete el material en el depósito de Tucumán el 15/10, con artes aprobados "
                "hasta el 26/9 y muestras antes del 8/9. Firmada por Sergio el 1/9. Llegó el 5/11 (ver H06 y H07).")
    t.add(JULI, [SERGIO], at("2025-08-03", "21:16"), att=[prop_pdf("PROP-25-11-v1")], body="""
Sergio, buenas noches.

Como quedamos en Tucumán, le envío la propuesta para la campaña de trade Q4: concepto, 18 piezas originales y sus adaptaciones por formato y canal, artes finales, fotos de producto, 3 videos cortos para las pantallas de los salones, el kit de vendedores y la impresión y envío de los 40 kits POP a Tucumán.

La inversión es de $ 15.400.000 + IVA. Nos comprometemos a tener el material impreso en su depósito a más tardar el miércoles 15/10, siempre que los artes finales queden aprobados hasta el viernes 26/9 y que las muestras de producto nos lleguen antes del 8/9.

Saludos,
""")
    t.add(SERGIO, [JULI], at("2025-09-01", "11:45"), cc=[P("Mariela Juárez", "mjuarez@nortegrande.com.ar", "outlook")],
          att=[drive("Contratos/Clientes/Distribuidora Norte Grande/Presupuestos aceptados/P-25-11 Presupuesto aceptado - Trade marketing Q4 material POP.pdf")],
          body="""
Julieta, buen día.

Adjunto la propuesta firmada: avanzamos. Disculpe la demora, la aprobación del Directorio salió recién el viernes.

Mariela le envía esta semana el listado de los 40 puntos de venta con las medidas de góndola, y despachamos las muestras.

Saludos,
""")
    t.add(JULI, [SERGIO], at("2025-09-01", "12:20"), body="""
Sergio, muchas gracias.

Mañana hacemos el kick-off por videollamada con ustedes y con Ventas. Les recuerdo lo que necesitamos para llegar al 15/10: el listado de puntos de venta esta semana y las muestras antes del lunes 8/9.

Saludos,
""")
    return [b, a, t]


# =================================================================== P-25-13 · Mar Abierto, ilustraciones (EUR)
def p25_13():
    b = BT("CORREO-BRIEF-P-25-13", "Encargo: ilustraciones para la nueva web", "P-25-13",
           nota="Brief de Marta Climent (Mar Abierto Estudio, València). Videollamada el 2/9/2025.")
    b.add(MARTA_C, [JULI], at("2025-08-29", "13:37"), cc=[PAU],
          att=[drive("Clientes/Mar Abierto Estudio (Valencia)/Ilustraciones web 2025/Encargo ilustraciones web - Mar Abierto (brief).docx")],
          body="""
Hola Julieta,

Pau me ha pasado tu contacto. Te adjunto el encargo de las ilustraciones para nuestra nueva web: portafolio de obras, cabeceras y unos iconos de servicios.

¿Podríamos hacer una videollamada el martes 2 de septiembre? Por la tarde aquí, por la mañana allí.

Un saludo,
Marta
""")
    t = PT("CORREO-P-25-13", "Propuesta ilustraciones web - Mar Abierto Estudio", "PROP-25-13-v1;P-25-13",
           nota="EUR 6.500, sin OK de Valeria (propuesta en euros). Aceptada el 1/10/2025.")
    t.add(JULI, [PAU], at("2025-09-08", "11:30"), cc=[MARTA_C], att=[prop_pdf("PROP-25-13-v1")], body="""
Hola Pau, hola Marta,

Gracias por la videollamada del martes. Les envío la propuesta para las ilustraciones de la web: definición de estilo con tres pruebas sobre un proyecto, 10 ilustraciones de obras, 5 cabeceras, 8 iconos de servicios, la animación ligera de 4 ilustraciones y la exportación a la maqueta.

El total es de EUR 6.500 (exportación de servicios, sin IVA), facturado a la entrega.

Un saludo,
""")
    t.add(PAU, [JULI], at("2025-10-01", "10:12"), cc=[MARTA_C], body="""
Hola Julieta,

Perdona el retraso: estábamos esperando el calendario del programador. Adelante con la propuesta tal cual. Marta te pasa esta semana las fotos de las obras.

Una abraçada,
Pau
""")
    return [b, t]


# =================================================================== P-25-12 · Northfield, Holiday 2025 (USD)
def p25_12():
    b = BT("CORREO-BRIEF-P-25-12", "Holiday 2025 - Creative Brief v2", "P-25-12",
           nota="Brief v2 de Megan. Kickoff con Tyler el 3/9/2025, requisitos de mail con Hannah el 5/9, propuesta para el 10/9.")
    b.add(MEGAN_S, [JULI_EN], at("2025-08-28", "16:20"), cc=[TYLER],
          att=[drive("Clientes/Northfield Outdoor (USA)/Holiday 2025/Northfield_Holiday25_Creative Brief_v2.docx")],
          body="""
Hi Julieta,

Here's our Holiday 2025 brief (v2, with the email section Hannah asked for). The campaign runs Nov 20 to Dec 22.

Tyler will do the kickoff with you on Sep 3, and Hannah will walk you through the email requirements on Sep 5. We'd need the proposal by Sep 10.

The spring catalog did really well with our dealers, by the way. Thank you!

Megan
""")
    t = PT("CORREO-P-25-12", "Proposal - Holiday 2025 Content", "PROP-25-12-v1;P-25-12",
           nota="USD 22.000, sin OK de Valeria (dólares). Aprobada el 22/9/2025 (SOW 2 del MSA).")
    t.add(JULI_EN, [MEGAN_S], at("2025-09-09", "13:05"), cc=[TYLER], att=[prop_pdf("PROP-25-12-v1")], body="""
Hi Megan,

Attached is our proposal for Holiday 2025: «Unwrap it outside».

It covers the holiday concept and art direction, the gift guide (web modules and PDF), social stills, reels and short video, email assets for Hannah's calendar, and paid social resizes. Total: USD 22,000, billed on delivery (November 14).

Best,
Julieta
""")
    t.add(MEGAN_S, [JULI_EN], at("2025-09-22", "18:30"), cc=[TYLER], body="""
Hi Julieta,

Approved! Legal will send SOW 2 under the MSA this week. Let's aim to share the concept by October 3.

Megan
""")
    t.add(JULI_EN, [MEGAN_S], at("2025-09-23", "09:14"), cc=[TYLER], body="""
Wonderful, thank you Megan. October 3 works. We'll send the SOW back as soon as it arrives.

Best,
Julieta
""")
    return [b, t]


# =================================================================== P-25-15 · Editorial Cometa, Órbita
def p25_15():
    b = BT("CORREO-BRIEF-P-25-15", "Brief colección Órbita", "P-25-15",
           nota="Brief en Word de Marcela Ortúzar, 24/9/2025.")
    b.add(MARCELA, [AGUS], at("2025-09-24", "18:44"), cc=[JULI],
          att=[drive("Clientes/Editorial Cometa/Colección Órbita/Brief Orbita - para Brote Sur.docx")], body="""
Agustina, buenas tardes.

Como te había anticipado en julio, te mando el brief de Órbita, la colección juvenil que lanzamos en diciembre. Son seis títulos de autores nacionales.

El presupuesto es acotado: algo menos de 9 millones más IVA. Si les sirve, ¿nos mandan la propuesta en la primera semana de octubre?

Saludos,
""")
    t = PT("CORREO-P-25-15", "Propuesta lanzamiento colección Órbita - Editorial Cometa", "PROP-25-15-v1;P-25-15",
           nota="8.300.000, sin OK de Valeria (menos de 10 M). Enviada el sábado 4/10/2025, aceptada el 27/10. El archivo "
                "se llama «FINAL» sin haber tenido versiones.")
    t.add(AGUS, [MARCELA], at("2025-10-04", "10:48"), cc=[JULI], att=[prop_pdf("PROP-25-15-v1")], body="""
Marcela, buen día.

Te envío la propuesta para el lanzamiento de Órbita: «Primero lo leímos nosotros».

Incluye la identidad de la colección, 4 booktrailers con lectores, 16 piezas y el material para librerías. Total: $ 8.300.000 + IVA, dentro del presupuesto que nos pasaste.

Saludos,
Agustina
""")
    t.add(MARCELA, [AGUS], at("2025-10-27", "12:30"), cc=[JULI], body="""
Agustina, aprobado. Disculpá la demora, esperábamos la fecha de imprenta.

Los primeros ejemplares llegan el 20/11; ¿llegan con los booktrailers para el 5/12?

Saludos,
""")
    t.add(AGUS, [MARCELA], at("2025-10-27", "13:05"), cc=[JULI], body="""
Sí, llegamos. Esta semana te propongo dos fechas para grabar con los lectores.

Gracias, Marcela!
Agustina
""")
    return [b, t]


# =================================================================== P-25-14 · Gimnasios Pulso, verano 2026
def p25_14():
    a1 = approval("PROP-25-14-v1", FACU, at("2025-10-03", "18:15"), at("2025-10-03", "19:02"), """
Vale, Pulso (sí, los de la propuesta de redes de enero que nunca contestaron). Ahora quieren campaña de verano para las seis sedes: «No esperes a marzo». Fotos en la sede Centro, 6 reels, 18 piezas y adaptaciones por sede.

$ 13.101.000 + IVA. La mando el domingo; el martes la ve su directorio.
""", """
Ok. Esta vez pediles respuesta con fecha.

V.
""", subject="OK propuesta Pulso verano 2026")
    a2 = approval("PROP-25-14-v2", FACU, at("2025-10-10", "18:30"), at("2025-10-11", "10:20"), """
Vale, Pulso v2: el directorio puso tope. Reels de 6 a 4 (uno cada dos sedes) y piezas de 18 a 16.

$ 11.800.000 + IVA. La mando el domingo.
""", """
OK.

V.
""", subject="OK propuesta Pulso v2")
    t = PT("CORREO-P-25-14", "Propuesta campaña de verano «Pulso 2026»", "PROP-25-14-v1;PROP-25-14-v2;P-25-14",
           nota="v1 13.101.000 (domingo 5/10/2025), v2 11.800.000 (domingo 12/10). El directorio de Pulso pone un tope el "
                "7/10. Aceptada el 20/10.")
    t.add(FACU, [CSANZ], at("2025-10-05", "19:40"), cc=[GERMAN, JULI], att=[prop_pdf("PROP-25-14-v1")], body="""
Hola Carolina, Germán, ¿cómo están?

Como quedamos en la sede Centro, les paso la propuesta para la campaña de verano: «No esperes a marzo».

Incluye concepto y KV, una jornada de fotos en la sede Centro con profes y socios de las seis sedes, 6 reels, 18 piezas y las adaptaciones para cada sede (cartelería, vinilos y pantallas). La inversión es de $ 13.101.000 + IVA.

Para arrancar la preventa del pase de verano el 1/12 necesitaríamos la respuesta antes del 17/10.

Saludos,
Facundo
""")
    t.add(CSANZ, [FACU], at("2025-10-07", "19:05"), cc=[GERMAN, JULI], body="""
Facu, hoy la vio el directorio. Les gustó la idea pero pusieron un tope: hay que bajar el número.

¿Podés venir mañana a la tarde así lo vemos con Germán?

Caro
""")
    t.add(FACU, [CSANZ], at("2025-10-12", "18:22"), cc=[GERMAN, JULI], att=[prop_pdf("PROP-25-14-v2")], body="""
Carolina, Germán,

Como hablamos el miércoles, les paso la versión 2: 4 reels (uno cada dos sedes) y 16 piezas. El resto queda igual.

Total: $ 11.800.000 + IVA.

Saludos,
Facundo
""")
    t.add(CSANZ, [FACU], at("2025-10-20", "11:14"), cc=[GERMAN, JULI], body="""
Facu, aprobada la v2. Arranquemos!

Germán te va a pasar las medidas de las sedes para las adaptaciones. Fisherton y Alberdi van a tardar un poco más.

Caro
""")
    return [a1, a2, t]


# =================================================================== PROP-X-11 · Puentes Verdes, marca 15 años (rejected)
def x11():
    a = approval("PROP-X-11", FACU, at("2025-12-16", "18:20"), at("2025-12-16", "19:05"), """
Vale, Puentes Verdes: rediseño de marca por los 15 años (identidad, plantillas de donaciones, informe anual, carteles para huertas). Va con la bonificación para organizaciones sin fines de lucro.

$ 11.800.000 + IVA ya bonificado.
""", """
OK. Todavía no firmaron la renovación del abono: que quede claro que esto va aparte.

V.
""", subject="OK propuesta Puentes Verdes 15 años")
    t = PT("CORREO-PROP-X-11", "Propuesta rediseño de marca 15 años - Fundación Puentes Verdes", "PROP-X-11",
           nota="PROP-X-11 rechazada. Motivo: el Consejo de Administración no aprueba el gasto; los 15 años se celebran "
                "con el logo actual y una pieza aniversario dentro del abono.")
    t.add(FACU, [INES], at("2025-12-17", "12:10"), cc=[CARMEN, JULI], att=[prop_pdf("PROP-X-11")], body="""
Inés, Carmen, buen día.

Les envío la propuesta para el rediseño de la marca por los 15 años de la Fundación: identidad completa con manual, plantillas para redes y campañas de donación, aplicación en el informe anual y en presentaciones, y los carteles para las huertas y viveros comunitarios.

La inversión es de $ 11.800.000 + IVA, con la bonificación para organizaciones sin fines de lucro ya aplicada.

Saludos,
Facundo
""")
    t.add(INES, [FACU], at("2025-12-23", "10:02"), cc=[CARMEN, JULI], body="""
Facu, buen día.

Ayer lo trató el Consejo de Administración y no aprobó el gasto. Con la renovación del abono para 2026 ya estiramos el presupuesto de comunicación al máximo.

Los 15 años los vamos a celebrar con el logo actual. ¿Podemos sumar una pieza aniversario en la grilla de marzo, dentro del abono?

Gracias igual, y felices fiestas.
Inés
""")
    t.add(FACU, [INES], at("2025-12-23", "10:30"), cc=[CARMEN, JULI], body="""
Inés, entendido. Sí, la pieza aniversario va en la grilla de marzo.

Felices fiestas para todo el equipo!
Facundo
""")
    return [a, t]


def threads():
    out = []
    for f in (p25_01, p25_02, x06, x12, p25_03, x13, x05, x17, x04, x08, p25_05, p25_06, x02, p25_07, p25_08, x03,
              x15, p25_09, p25_10, p25_11, p25_13, p25_12, p25_15, p25_14, x11):
        out += f()
    return out
