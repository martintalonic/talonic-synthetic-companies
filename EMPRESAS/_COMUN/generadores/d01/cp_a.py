"""Brote Sur - project documents of the 2025 projects (P-25-01 to P-25-15) for d01/cli_docs.py: the brief of every project
(the client's own when the client is a company with a marketing area, Brote Sur's internal one otherwise), the trackers of
seven projects and four signed delivery certificates. Everything ties to proyectos.csv, the issued and received invoices,
the accepted proposals (prop_b0..prop_b4) and _CONTROL/trampas_propuestas.md. Fixed dates only: no random, no today."""
import datetime as dt

from .contratos import dni

d = dt.date
T = dt.datetime


# ======================================================================= letterheads of the clients that write their own brief
def lh_ldp(rev):
    return {"name": "LÁCTEOS DEL PLATA", "sub": "Gerencia de Marketing", "code": f"MKT-F-07 · Brief de campaña · rev. {rev}",
            "footer": "Lácteos del Plata S.A. · Av. Circunvalación Agustín Tosco 3450, Córdoba · Uso interno y de agencias - Confidencial",
            "color": "#1D4E89", "mark": "drop"}


LH_ANDINA = {"name": "LABORATORIOS ANDINA FARMA", "sub": "Consumer Health · Marketing OTC",
             "code": "FOR-MKT-012 · Brief de desarrollo de packaging · v1.2",
             "footer": "Laboratorios Andina Farma S.A. · Av. Bartolomé Mitre 3690, Munro (B1605) · Documento confidencial - Copia no controlada",
             "color": "#00707A", "mark": "square", "line": "#9CC7C9", "head_bg": "#D5EBEC", "first_bg": "#EAF4F4"}
LH_RIBERA = {"name": "GRUPO RIBERA", "sub": "Desarrollos inmobiliarios · Comunicación y Marketing",
             "code": "COM-BR-2025-04 · Brief de lanzamiento",
             "footer": "Grupo Ribera Desarrollos S.A. · Av. de los Lagos 7008, Of. 12, Nordelta, Tigre · gruporibera.com.ar",
             "color": "#1F3A4D", "mark": "bar", "line": "#A9B8C4", "head_bg": "#DDE5EB", "first_bg": "#EEF2F5"}
LH_NG = {"name": "DISTRIBUIDORA NORTE GRANDE S.A.", "sub": "Gerencia de Trade Marketing", "code": "TM · Solicitud de propuesta N° 07/2025",
         "footer": "Distribuidora Norte Grande S.A. · Av. Gral. Roca 2850 · T4000 San Miguel de Tucumán · Tel. (0381) 436-2200",
         "color": "#A61E22", "mark": "circle", "line": "#D9A9AA", "head_bg": "#F3DEDE", "first_bg": "#F9EEEE"}


def lh_nf(code):
    return {"name": "NORTHFIELD OUTDOOR CO.", "sub": "Brand Creative", "code": f"Creative Brief · {code}",
            "footer": "Northfield Outdoor Co. · 1650 Wynkoop St, Suite 300 · Denver, CO 80202 · Confidential - for agency use only",
            "color": "#2F4F3A", "mark": "leaf", "line": "#A7B8AC", "head_bg": "#DFE8E1", "first_bg": "#EFF4F0"}


LH_ALAMEDA = {"name": "HOTEL ALAMEDA", "sub": "Hotel boutique · Salta",
              "footer": "Hotel Boutique Alameda S.A. · Caseros 765 · A4400 Salta · +54 387 421-6630 · hotelalameda.com.ar",
              "color": "#7A4A2A", "head_bg": "#EFE3D6", "first_bg": "#F7F0E8"}
LH_CUESTA = {"name": "BODEGA CUESTA ALTA", "sub": "Perdriel · Luján de Cuyo · Mendoza",
             "footer": "Bodega Cuesta Alta S.A. · Ruta Provincial 15 km 23,5, Perdriel (M5509) · cuestaalta.com.ar",
             "color": "#6B1F3A", "head_bg": "#EEDDE3", "first_bg": "#F7EEF1"}
LH_MAR = {"name": "MAR ABIERTO ESTUDIO", "sub": "arquitectura",
          "footer": "Mar Abierto Estudio S.L. · Carrer de Cádis 41, bajo · 46006 València · marabiertoestudio.es",
          "color": "#1F6F8B", "head_bg": "#DCEBF0", "first_bg": "#EEF5F8"}
LH_COMETA = {"name": "EDITORIAL COMETA", "sub": "Dirección Editorial",
             "footer": "Editorial Cometa S.R.L. · Venezuela 1240 · C1095AAB Ciudad Autónoma de Buenos Aires · editorialcometa.com.ar",
             "color": "#3B2A6B", "head_bg": "#E3DFF0", "first_bg": "#F1EFF7"}

LEY = ("Para productos con sellos: sin personajes, dibujos animados, celebridades, deportistas ni mascotas; sin juegos, concursos, "
       "regalos ni elementos interactivos dirigidos a chicos (Ley 27.642).")


# ======================================================================= briefs
B01 = {  # P-25-01 · Lácteos verano 2025: their brief, two days before the kick-off at the plant
    "kind": "brief_pdf", "client": "R1", "project": "P-25-01", "folder": "Verano 2025 bebibles",
    "file": "BRIEF VERANO 2025 BEBIBLES_LDP", "when": T(2024, 12, 4, 17, 42), "author": "Gabriela Funes",
    "lh": lh_ldp("02"), "pdf_title": "Brief de campaña",
    "title": "Brief de campaña: Verano 2025 – línea bebibles",
    "subtitle": "Yogur bebible 1 L y nuevo formato 200 ml · Córdoba, Rosario y AMBA",
    "body": [
        ("kv", [("Marca", "Lácteos del Plata – línea Bebibles (yogur bebible)"),
                ("Proyecto", "Campaña verano 2025 (enero y febrero)"),
                ("Código interno", "MKT-2024-031"),
                ("Solicita", "Gabriela Funes, Gerente de Marketing"),
                ("Agencia", "Brote Sur Comunicación, at. Agustina Paz (cuentas)"),
                ("Fecha del brief", "04/12/2024"),
                ("Propuesta de la agencia", "Hasta el viernes 20/12/2024, por mail a Gabriela Funes con copia a Diego Arce")]),
        ("h", "1. Antecedentes"),
        ("p", "Enero y febrero son los meses más flojos de la línea bebibles. En la temporada pasada (enero y febrero de 2024) las "
              "ventas en unidades quedaron un 17% por debajo del promedio anual: el 1 L se compra en el súper y se toma en casa, en el "
              "desayuno, y en verano la familia se va de vacaciones o desayuna menos."),
        ("p", "En enero de 2025 lanzamos el <b>yogur bebible de 200 ml</b> en tres sabores (frutilla, vainilla y durazno), envasado en "
              "la línea nueva de la planta de Córdoba que arrancó en noviembre. Es el primer formato de la marca pensado para el kiosco y "
              "para tomar en el momento, frío, en la calle. La distribución en kioscos la hacen nuestros distribuidores propios en Córdoba "
              "y Rosario y un mayorista en el AMBA; el objetivo comercial es llegar a 1.200 kioscos antes de fin de febrero."),
        ("p", "En verano de 2024 no hubo campaña de la línea: solo precio en góndola con dos cadenas y la grilla habitual de redes. Las "
              "redes las sigue manejando Brote Sur dentro del abono; esta campaña se presupuesta aparte."),
        ("h", "2. Objetivos"),
        ("bl", ["<b>De negocio:</b> que la caída de enero y febrero no supere el 8% contra el promedio anual (en la última temporada fue "
                "del 17%), sumando las ventas del 200 ml.",
                "<b>De distribución:</b> el 200 ml con material de punto de venta en 1.200 kioscos de Córdoba, Rosario y AMBA durante "
                "febrero.",
                "<b>De comunicación:</b> bajar la edad de la marca. Llegar a jóvenes de 18 a 30 en redes, con 2,5 millones de "
                "reproducciones de los reels de la campaña en el período."]),
        ("h", "3. A quién le hablamos"),
        ("p", "Jóvenes y adultos de 18 a 35 años de Córdoba, Rosario y el AMBA, NSE C2-C3, que compran en kioscos y autoservicios de "
              "cercanía y buscan algo frío para tomar en el momento: estudiantes, gente que trabaja en la calle, quienes van a la pileta "
              "o al río. Secundario: madres y padres que compran el 1 L en el súper. <b>La campaña no le habla a chicos</b> (ver punto 6)."),
        ("h", "4. Qué queremos decir"),
        ("bl", ["<b>Mensaje:</b> el yogur bebible también es del verano: frío, rico y en un formato para llevar.",
                "<b>Por qué creernos:</b> más de 55 años de Lácteos del Plata; leche de tambos de la cuenca de Villa María; tres sabores "
                "que ya conocen del 1 L.",
                "<b>Tono:</b> fresco, cercano, con humor. Nada de dietas ni de \"culpa\": es un gusto que te das en el día."]),
        ("h", "5. Productos"),
        ("grid", [["Producto", "Sellos", "Rol en la campaña"],
                  ["Yogur bebible 200 ml (frutilla, vainilla, durazno)", "Exceso en azúcares", "Foco. Formato nuevo, canal kiosco."],
                  ["Yogur bebible 1 L (frutilla, vainilla, durazno)", "Exceso en azúcares", "Secundario. Packshots del banco de imágenes "
                                                                                             "de Lácteos (sesión 2024)."]],
         [64, 38, 64]),
        ("note", "Las fotos de producto del 200 ml no existen todavía: las primeras unidades de producción salen el 6/1/2025. Para el "
                 "rodaje podemos mandar 20 cajas de cada sabor a Buenos Aires."),
        ("h", "6. Mandatorios y restricciones"),
        ("bl", [LEY,
                "Los envases aparecen con los sellos de advertencia visibles y legibles; no se tapan ni se recortan.",
                "La pauta digital (la maneja Lácteos con su central de medios) se segmenta a mayores de 18.",
                "Asuntos Legales (Silvia Correa) aprueba guion, key visual y cada pieza antes de publicar. Plazo de revisión: 3 días "
                "hábiles por ronda.",
                "Logo, colores y tipografía según el Manual de Marca 2024. El 200 ml tiene su propio código de color por sabor: lo "
                "pasamos con los originales del envase."]),
        ("h", "7. Entregables que esperamos"),
        ("bl", ["Concepto de campaña y key visual, con guía de aplicación.",
                "Spot de 30\" con cortes de 15\" y 6\" para TV regional (Córdoba) y digital.",
                "Fotos del 200 ml: producto y lifestyle en situaciones de verano.",
                "Reels de campaña (entre 4 y 6) y piezas para redes, aparte del calendario del abono.",
                "Vía pública: pantallas y carteles en Córdoba capital y Rosario (las medidas salen del plan que arma Compras).",
                "Kit de kiosco: afiche, stopper, cartel de heladera y exhibidor de mostrador. La impresión la compra Lácteos con su "
                "proveedor.",
                "Sampling en Villa Carlos Paz y en la costanera de Rosario (enero y febrero): lo produce nuestra agencia de BTL; de la "
                "agencia solo necesitamos las piezas para el stand."]),
        ("h", "8. Medios"),
        ("p", "TV regional y vía pública los compra Lácteos directo con los medios (Compras). La pauta digital de esta campaña la maneja "
              "Lácteos con su central de medios; para el segundo semestre evaluamos pasarla a la agencia."),
        ("h", "9. Presupuesto"),
        ("grid", [["Concepto", "Monto (sin IVA)", "Observaciones"],
                  ["Producción (agencia y productora)", "Hasta ARS 20.500.000", "Concepto, spot, fotos, reels, piezas y adaptaciones"],
                  ["Medios (TV regional, vía pública y digital)", "—", "Presupuesto de Lácteos, fuera de este brief"],
                  ["Impresión del kit de kiosco y sampling", "—", "Lo compra Lácteos con sus proveedores"]],
         [62, 40, 64]),
        ("p", "Por política de compras, montos superiores a ARS 20.000.000 requieren orden de compra firmada por la Gerencia General. "
              "Pago a 60 días de la fecha de factura, con las retenciones de ley."),
        ("h", "10. Tiempos"),
        ("grid", [["Hito", "Fecha"],
                  ["Reunión de arranque en la planta de Córdoba", "Martes 10/12/2024"],
                  ["Propuesta de la agencia", "Viernes 20/12/2024"],
                  ["Aprobación y orden de compra", "Miércoles 08/01/2025"],
                  ["Rodaje y fotos", "Semana del 20/01 (a confirmar)"],
                  ["Kit de kiosco en los distribuidores", "Lunes 27/01"],
                  ["Salida al aire", "Lunes 03/02"],
                  ["Entrega de originales y cierre", "Viernes 28/02"]], [100, 66]),
        ("note", "Compras está de vacaciones del 23/12 al 10/01 con guardia mínima: si la propuesta llega después del 20/12, la orden de "
                 "compra sale recién a mediados de enero."),
        ("h", "11. Aprobaciones y contactos"),
        ("grid", [["Rol", "Nombre", "Contacto"],
                  ["Responsable del brief y aprobación final", "Gabriela Funes, Gerente de Marketing", "gabriela@lacteosdelplata.com.ar"],
                  ["Producto (bebibles)", "Diego Arce, Jefe de Producto Bebibles", "darce@lacteosdelplata.com.ar"],
                  ["Revisión legal (Ley 27.642)", "Silvia Correa, Asuntos Legales", "scorrea@lacteosdelplata.com.ar"],
                  ["Orden de compra", "Compras (Mariela Ríos)", "compras@lacteosdelplata.com.ar"]], [56, 58, 52]),
    ],
    "signoff": "Aprobó: Gabriela Funes · 04/12/2024",
}

B09 = {  # P-25-09 · Lácteos sin lactosa: their brief, six days before the meeting at the plant
    "kind": "brief_pdf", "client": "R1", "project": "P-25-09", "folder": "Lanzamiento Sin Lactosa 2025",
    "file": "BRIEF SIN LACTOSA_LDP rev1", "when": T(2025, 7, 2, 11, 18), "author": "Natalia Prieto",
    "lh": lh_ldp("03"), "pdf_title": "Brief de lanzamiento",
    "title": "Brief de lanzamiento: Del Plata Sin Lactosa",
    "subtitle": "Leches, yogur bebible y queso cremoso sin lactosa · Córdoba, Rosario, Mendoza y AMBA",
    "body": [
        ("kv", [("Marca", "Del Plata Sin Lactosa (línea nueva de Lácteos del Plata)"),
                ("Proyecto", "Lanzamiento primavera 2025"),
                ("Código interno", "MKT-2025-019"),
                ("Solicita", "Gabriela Funes, Gerente de Marketing"),
                ("Redacta", "Natalia Prieto, Jefa de Producto Leches"),
                ("Agencia", "Brote Sur Comunicación, at. Agustina Paz (cuentas)"),
                ("Fecha del brief", "02/07/2025 (rev. 1: suma el queso cremoso y el plan de pauta)"),
                ("Propuesta de la agencia", "Hasta el lunes 21/07/2025, por mail a Gabriela Funes con copia a Natalia Prieto")]),
        ("h", "1. Antecedentes"),
        ("p", "En septiembre lanzamos <b>Del Plata Sin Lactosa</b>, la primera línea funcional de la marca: leche entera y descremada "
              "de 1 L, yogur bebible de vainilla de 900 g y queso cremoso. Se elabora en la planta de Córdoba con leche de la cuenca de "
              "Villa María; la lactosa se hidroliza con lactasa y el producto final queda con el mismo sabor de la leche común."),
        ("p", "La categoría crece todos los años en supermercados. Hoy la lideran dos marcas nacionales que tienen sin lactosa desde hace "
              "años, y las segundas marcas de las cadenas compiten por precio. Nuestra ventaja es la marca: en el interior Lácteos del "
              "Plata es la leche de la casa."),
        ("p", "En mayo de 2025 hicimos un estudio de consumo con una consultora externa (600 casos en Córdoba, Rosario y AMBA). Lo "
              "presentamos completo en la reunión del 8/7; adelanto: el 38% de los adultos que dejaron la leche dice que \"le cae "
              "pesada\", y 4 de cada 10 no sabían que existe leche sin lactosa de una marca que conocen."),
        ("h", "2. Objetivos"),
        ("bl", ["<b>Distribución:</b> la línea con material de lanzamiento en 1.800 supermercados y autoservicios al 30/9.",
                "<b>Prueba:</b> 150.000 litros vendidos en septiembre (leches entera y descremada), según el plan comercial.",
                "<b>Conocimiento:</b> 3 millones de personas alcanzadas en las cuatro plazas y 40.000 visitas a la landing de la línea."]),
        ("h", "3. A quién le hablamos"),
        ("p", "Adultos de 30 a 60 años de Córdoba, Rosario, Mendoza y el AMBA que dejaron la leche porque les cae pesada, o que compran "
              "sin lactosa de otra marca. Siguen con el café con leche y el yogur, pero lo toman \"con miedo\". Secundario: nutricionistas "
              "y gastroenterólogos, que recomiendan la categoría en el consultorio."),
        ("h", "4. Qué queremos decir"),
        ("bl", ["<b>Mensaje:</b> volvé a la leche de siempre, sin la pesadez.",
                "<b>Por qué creernos:</b> la misma leche de Lácteos del Plata, de la cuenca de Villa María, con la lactosa ya digerida.",
                "<b>Tono:</b> cálido y cotidiano. Hablamos de bienestar, no de enfermedad: nada de \"intolerantes\" en los títulos."]),
        ("h", "5. Productos"),
        ("grid", [["Producto", "Formato", "Sellos", "Rol"],
                  ["Leche entera sin lactosa", "1 L larga vida", "Sin sellos", "Foco"],
                  ["Leche descremada sin lactosa", "1 L larga vida", "Sin sellos", "Foco"],
                  ["Yogur bebible sin lactosa vainilla", "900 g", "Exceso en azúcares", "Secundario"],
                  ["Queso cremoso sin lactosa", "Horma de 4 kg (fiambrería) y pieza de 500 g", "Exceso en grasas saturadas", "Secundario"]],
         [50, 44, 40, 32]),
        ("h", "6. Mandatorios y restricciones"),
        ("bl", ["Todo texto sobre lactosa, digestión o bienestar lo valida <b>Calidad</b> (Paula Ferreyra, Aseguramiento de Calidad) "
                "antes de Legales. Claim aprobado: \"Sin lactosa\". No usar \"0% lactosa\", \"cura\", \"previene\" ni \"ideal para "
                "intolerantes\".",
                "Asuntos Legales (Silvia Correa) aprueba guion, key visual y cada pieza. Plazo: 3 días hábiles por ronda, después de "
                "Calidad.",
                LEY + " Aplica al yogur bebible y al queso cremoso.",
                "Recetas: usamos el banco de imágenes de recetas de Lácteos (sesión 2024); no hace falta producir comida nueva.",
                "Logo de la línea y colores según el anexo \"Sin Lactosa\" del Manual de Marca (lo mandamos con los originales del "
                "envase)."]),
        ("h", "7. Entregables que esperamos"),
        ("bl", ["Concepto de lanzamiento y key visual, con guía de aplicación.",
                "Spot de 30\" con cortes de 15\" y 6\" para TV regional (Córdoba y Mendoza) y digital.",
                "Fotos de producto y lifestyle de la línea.",
                "Una serie de reels y piezas para redes, aparte del calendario del abono.",
                "Material de góndola (cenefa, stopper, afiche de isla) adaptado a las medidas de cada cadena.",
                "Islas de degustación en supermercados de las cuatro plazas, con promotoras (las contrata Trade Marketing).",
                "Landing de la línea con buscador de puntos de venta.",
                "Kit para consultorios de nutricionistas: folleto y muestra.",
                "Un video con una nutricionista que explique qué es la lactosa, para redes y prensa."]),
        ("h", "8. Medios"),
        ("p", "TV regional la compra Lácteos directo (Compras). <b>La pauta digital (Meta y Google/YouTube) esta vez la compra la agencia</b>: "
              "hasta ARS 6.000.000 entre el 25/8 y el 30/9, refacturada al costo con un fee de gestión del 10% en una factura aparte. "
              "Pedimos el plan de medios con la propuesta o en la semana siguiente."),
        ("h", "9. Presupuesto"),
        ("grid", [["Concepto", "Monto (sin IVA)", "Observaciones"],
                  ["Producción (agencia y productora)", "Hasta ARS 27.000.000", "Concepto, spot, fotos, reels, piezas, landing y "
                                                                                 "adaptaciones"],
                  ["Pauta digital", "Hasta ARS 6.000.000", "Más fee de gestión del 10%, se factura aparte"],
                  ["TV regional, impresión de góndola, promotoras", "—", "Presupuesto de Lácteos, fuera de este brief"]],
         [62, 40, 64]),
        ("p", "Montos superiores a ARS 20.000.000 requieren orden de compra firmada por la Gerencia General. Pago a 60 días de la fecha "
              "de factura."),
        ("h", "10. Tiempos"),
        ("grid", [["Hito", "Fecha"],
                  ["Reunión de arranque en la planta de Córdoba", "Martes 08/07"],
                  ["Propuesta de la agencia", "Lunes 21/07"],
                  ["Aprobación y orden de compra", "Viernes 01/08"],
                  ["Rodaje y fotos", "Semana del 11/08"],
                  ["Producto en góndola (distribución)", "Desde el lunes 25/08"],
                  ["Teaser en redes", "Lunes 25/08"],
                  ["Lanzamiento", "Lunes 01/09"],
                  ["Cierre de campaña y entrega de originales", "Martes 30/09"]], [100, 66]),
        ("h", "11. Aprobaciones y contactos"),
        ("grid", [["Rol", "Nombre", "Contacto"],
                  ["Aprobación final", "Gabriela Funes, Gerente de Marketing", "gabriela@lacteosdelplata.com.ar"],
                  ["Responsable del brief y producto", "Natalia Prieto, Jefa de Producto Leches", "nprieto@lacteosdelplata.com.ar"],
                  ["Validación técnica de textos", "Paula Ferreyra, Aseguramiento de Calidad", "pferreyra@lacteosdelplata.com.ar"],
                  ["Revisión legal", "Silvia Correa, Asuntos Legales", "scorrea@lacteosdelplata.com.ar"],
                  ["Orden de compra", "Compras (Mariela Ríos)", "compras@lacteosdelplata.com.ar"]], [56, 58, 52]),
    ],
    "signoff": "Aprobó: Gabriela Funes · 02/07/2025",
}

B02 = {  # P-25-02 · Cuesta Alta: Ramiro's Word brief, three days before the first video call
    "kind": "brief_docx", "client": "R2", "project": "P-25-02", "folder": "Vendimia 2025",
    "file": "Brief Vendimia 2025 - Cuesta Alta (para agencia)", "when": T(2025, 1, 13, 19, 6), "author": "Ramiro Lucero",
    "edit_hours": 26, "revision": 7, "lh": LH_CUESTA,
    "title": "Brief Vendimia 2025",
    "subtitle": "Para Brote Sur · lo charlamos el jueves 16/1 por videollamada",
    "body": [
        ("kv", [("Quién lo pide", "Ramiro Lucero, Brand Manager (ramiro@cuestaalta.com.ar · +54 9 261 455-2718)"),
                ("Con", "Elena Godoy, Enoturismo y visitas (elena@cuestaalta.com.ar)"),
                ("Fecha", "13/01/2025"),
                ("Propuesta", "Si puede ser, antes del 24/1; la tengo que llevar al directorio el martes 28/1")]),
        ("h", "La bodega"),
        ("p", "Bodega Cuesta Alta elabora en Perdriel, Luján de Cuyo, desde 2004. Tenemos 42 hectáreas propias (malbec, cabernet "
              "franc, chardonnay y un poco de semillón viejo) y tres líneas: <b>Cuesta Alta Reserva</b>, <b>Altura</b> (nuestro alta gama, "
              "malbec y cabernet franc de viñedo único) y un <b>rosado de malbec</b> que salió en 2023 y anda muy bien en verano."),
        ("p", "Además del vino, tenemos un programa de visitas: degustaciones guiadas de martes a domingo y almuerzo de pasos en la galería "
              "los viernes, sábados y domingos. Lo maneja Elena con dos guías. En temporada de cosecha sumamos la experiencia "
              "\"Cosechá con nosotros\": los visitantes cortan uva en el cuartel 4 a la mañana y después hacen la degustación."),
        ("h", "El problema"),
        ("bl", ["Marzo es el mes que más visitas recibimos (1.450 personas en marzo de 2024), pero se llenan los sábados y los días de "
                "semana quedan a la mitad: el año pasado la ocupación de lunes a viernes fue del 48%.",
                "6 de cada 10 visitantes llegan por recomendación (encuesta de salida). Las redes casi no aparecen como origen.",
                "Las redes las manejo yo desde la bodega, cuando puedo, sin calendario. Tenemos 9.800 seguidores en Instagram. Las fotos "
                "de viñedo funcionan; el producto solo, no.",
                "En vinotecas estamos en pocas y sin material: el vendedor recomienda lo que le dejan exhibido.",
                "Las reservas hoy entran por WhatsApp y por mail. Elena las anota en una planilla. Perdemos muchas."]),
        ("h", "Lo que queremos"),
        ("nl", ["Llenar las visitas de lunes a viernes de marzo: si llegamos al 80% de ocupación sería un golazo.",
                "Estar con material de Vendimia en 25 vinotecas de Mendoza y CABA (la lista la arma nuestro comercial, Javier Suárez).",
                "Sumar seguidores (unos 3.000 en la temporada) y que una parte de las reservas entre por la web: ojalá un 30%.",
                "Que la cosecha se vea. Es lo más lindo que tenemos y nunca lo contamos bien."]),
        ("h", "Qué nos imaginamos (abierto a lo que propongan)"),
        ("bl", ["Una idea de campaña para la Vendimia que podamos usar también el año que viene.",
                "Fotos profesionales de la cosecha, del equipo y de los vinos. No tenemos un banco de fotos propio: lo que hay en la web "
                "es de 2019.",
                "Reels (¿6?) con la gente que trabaja en la cosecha. Tenemos cosechadores que vienen hace 20 años.",
                "Piezas para redes y para las vinotecas.",
                "Una página para reservar visitas y almuerzos de cosecha online, con turnos.",
                "Material para la bodega: cartelería de la galería, carta de la degustación y una etiqueta collar para las botellas que "
                "se venden en la tienda durante marzo."]),
        ("h", "Fechas"),
        ("grid", [["Qué", "Cuándo"],
                  ["Videollamada con Brote Sur", "Jueves 16/1, 11 h"],
                  ["Propuesta", "Viernes 24/1"],
                  ["Directorio", "Martes 28/1"],
                  ["Cosecha temprana (chardonnay y uva para el rosado)", "Desde la segunda semana de febrero"],
                  ["Cosecha de malbec", "Desde la primera semana de marzo"],
                  ["Campaña en el aire", "Mediados de febrero al 31 de marzo"]], [110, 56]),
        ("h", "Presupuesto"),
        ("p", "Pensamos en algo de entre 15 y 17 millones + IVA para todo. Si hay pauta, aparte (en eso no tenemos experiencia y nos "
              "gustaría que nos asesoren). La impresión del material para vinotecas y bodega la pagamos nosotros con nuestra imprenta de "
              "Mendoza."),
        ("h", "Otras cosas"),
        ("bl", ["Es la primera vez que trabajamos con una agencia. Si sale bien, nos gustaría seguir con las redes todo el año.",
                "Las fotos de los cosechadores necesitan autorización de cada uno: Elena se encarga.",
                "Las botellas que aparezcan tienen que tener la etiqueta 2024 (cambió el diseño del Reserva en noviembre)."]),
    ],
    "signoff": "Ramiro Lucero · Brand Manager · Bodega Cuesta Alta",
}

B03 = {  # P-25-03 · Andina Farma: their packaging brief, a week before the meeting at the Munro plant
    "kind": "brief_pdf", "client": "P1", "project": "P-25-03", "folder": "Packaging OTC 2025",
    "file": "BRIEF OTC rev2 FINAL", "when": T(2025, 2, 4, 16, 3), "author": "Silvina Roldán", "font": "sans",
    "lh": LH_ANDINA, "pdf_title": "Brief de desarrollo de packaging - Línea OTC",
    "title": "Brief de desarrollo de packaging – Línea OTC",
    "subtitle": "Rediseño integral de la línea de venta libre · Primera etapa 2025",
    "body": [
        ("kv", [("Área solicitante", "Marketing OTC · Consumer Health"),
                ("Responsable", "Silvina Roldán, Jefa de Producto OTC"),
                ("Áreas involucradas", "Asuntos Regulatorios, Calidad (artes de material de empaque), Compras, Planeamiento"),
                ("Agencia", "Brote Sur Comunicación S.R.L. (at. Julieta Sosa)"),
                ("Fecha de emisión", "04/02/2025 · revisión 2 (incorpora comentarios de Asuntos Regulatorios del 03/02)"),
                ("Confidencialidad", "Sujeto al acuerdo de confidencialidad firmado con la agencia")], [48, 118]),
        ("h", "1. Contexto"),
        ("p", "La línea de venta libre de Laboratorios Andina Farma se vende en farmacias de todo el país y en las principales farmacias "
              "online. El packaging creció producto por producto a lo largo de quince años: cada estuche tiene su propia tipografía, el "
              "logo de la compañía cambia de tamaño y de lugar, y en la góndola la línea no se percibe como una familia."),
        ("p", "En la auditoría de góndola de noviembre de 2024 (42 farmacias de AMBA, Córdoba y Rosario) el 61% de los consumidores "
              "consultados no asoció Gastrandi ni Toscalm con Andina Farma, y el personal de mostrador mencionó dificultades para "
              "distinguir Andigrip Día de Andigrip Noche."),
        ("h", "2. Objetivo del proyecto"),
        ("bl", ["Que la línea se reconozca como familia en la góndola y en la farmacia online, sin perder el reconocimiento de las "
                "marcas que más venden (Andigesic y Andigrip).",
                "Que el consumidor encuentre su necesidad (dolor, estómago, gripe, tos, alergia, golpes) por color y por ícono.",
                "Que los textos obligatorios se lean y que el diseño soporte cambios regulatorios sin rehacer el estuche.",
                "Tener los primeros estuches en imprenta antes de fin de mayo, para que lleguen a farmacia con la temporada de invierno."]),
        ("h", "3. Alcance: productos"),
        ("p", "El alcance inicial son los 14 productos de venta libre que hoy tienen estuche propio. Los envases primarios "
              "(frascos, pomos, sobres) se incluyen cuando llevan etiqueta impresa."),
        ("grid", [["Producto", "Categoría", "Presentación", "Observaciones"],
                  ["Andigesic 500", "Analgésico", "Comprimidos x 10 / x 20", "Producto más vendido de la línea"],
                  ["Andigesic Forte", "Analgésico", "Comprimidos x 10", ""],
                  ["Andigesic Junior", "Analgésico pediátrico", "Suspensión 90 ml", "Estuche + etiqueta de frasco + vasito dosificador"],
                  ["Gastrandi", "Antiácido", "Comprimidos masticables x 12", ""],
                  ["Gastrandi Plus", "Antiácido", "Suspensión 200 ml", "Estuche + etiqueta"],
                  ["Andigrip Día", "Antigripal", "Cápsulas x 10", "Diferenciar claramente de Noche"],
                  ["Andigrip Noche", "Antigripal", "Cápsulas x 10", "Leyenda de somnolencia en cara principal"],
                  ["Andigrip Caliente", "Antigripal", "Sobres x 5", "Estuche + sobre"],
                  ["Toscalm", "Antitusivo", "Jarabe 120 ml", "Estuche + etiqueta"],
                  ["Alergandi", "Antialérgico", "Comprimidos x 10", ""],
                  ["Andiflex Gel", "Antiinflamatorio tópico", "Gel 60 g", "Estuche + pomo"],
                  ["Andiflex Spray", "Antiinflamatorio tópico", "Spray 100 ml", "Etiqueta termocontraíble (proveedor nuevo)"],
                  ["Sueñandi", "Inductor del sueño (herbal)", "Comprimidos x 20", "Fitoterápico: rótulo propio"],
                  ["Andivit C", "Vitamina C", "Efervescentes x 10", "Suplemento dietario: continuidad en revisión"]],
         [34, 38, 40, 54], {"size": 8.8}),
        ("note", "14 productos. Planeamiento confirma a fin de febrero la continuidad de Andivit C. Los prospectos se incluyen solo en "
                 "su diagramación (los textos no cambian)."),
        ("h", "4. Público"),
        ("p", "Adultos de 25 a 65 años que compran medicamentos de venta libre en farmacia, muchas veces por recomendación del "
              "farmacéutico; madres y padres en el caso de Andigesic Junior. Segundo público: farmacéuticos y auxiliares de mostrador, "
              "que recomiendan y reponen."),
        ("h", "5. Requisitos regulatorios (obligatorios)"),
        ("bl", ["Los textos de rótulo y prospecto son los aprobados por ANMAT para cada certificado. <b>No se modifican</b>: cualquier "
                "cambio de texto, por mínimo que sea, pasa por Asuntos Regulatorios antes de salir de la agencia.",
                "En cara principal: nombre comercial, nombre genérico y concentración, forma farmacéutica, contenido y condición de "
                "venta (\"Venta libre\"), con la jerarquía y el tamaño mínimo de letra que indica Regulatorios.",
                "Espacio reservado para lote, vencimiento y código de barras en la misma posición en todos los estuches (lo pide "
                "Planeamiento para la codificadora de la línea de empaque).",
                "Andigesic Junior: sin personajes ni dibujos infantiles. Indicación de dosis por peso visible en el estuche.",
                "Leyendas \"Lea atentamente el prospecto\" y \"Ante cualquier duda consulte a su médico y/o farmacéutico\" en todos los "
                "productos.",
                "Calidad firma la aprobación final de cada arte antes de enviarlo a imprenta (formulario FOR-CAL-031)."]),
        ("h", "6. Requisitos técnicos"),
        ("bl", ["Se mantienen los troqueles actuales de cada estuche (no hay presupuesto para troqueles nuevos en 2025). Los planos los "
                "entrega Planeamiento.",
                "Impresión en offset, cartulina 300 g, hasta 5 colores + barniz. Los proveedores de estuches y etiquetas son los "
                "actuales de Andina; las pruebas de color se hacen en sus plantas.",
                "Archivos finales en el formato de nuestros proveedores (PDF/X-1a con troquel en capa separada).",
                "Mockups 3D de cada producto para la presentación interna y para la farmacia online."]),
        ("h", "7. Entregables esperados"),
        ("nl", ["Exploración de rutas de diseño aplicadas a productos testigo.",
                "Sistema gráfico de la línea: arquitectura de marca, código de color por necesidad, iconografía y grilla de textos.",
                "Arte final de estuche y etiqueta de cada producto del alcance.",
                "Adaptación de los textos regulatorios y diagramación de prospectos.",
                "Mockups 3D para presentación y e-commerce.",
                "Acompañamiento de las pruebas de color en imprenta de los primeros productos."]),
        ("h", "8. Cronograma esperado"),
        ("grid", [["Hito", "Fecha"],
                  ["Reunión de arranque en planta Munro (con Asuntos Regulatorios)", "Martes 11/02/2025, 10 h"],
                  ["Propuesta de la agencia", "Miércoles 19/02/2025"],
                  ["Aprobación interna y orden de compra", "Primera semana de marzo"],
                  ["Presentación de rutas", "Principios de abril"],
                  ["Primeros estuches en imprenta", "Antes del 30/05/2025"],
                  ["Entrega final de artes de toda la línea", "Mediados de junio"]], [110, 56]),
        ("h", "9. Presupuesto y condiciones"),
        ("p", "El presupuesto lo define Compras con la propuesta de la agencia. Requerimos el detalle por producto para poder pasar "
              "productos a una segunda etapa si fuera necesario. Facturación según política de proveedores: pago a 45 días de fecha de "
              "factura, contra orden de compra. Los artes y archivos son propiedad de Andina Farma."),
        ("h", "10. Contactos"),
        ("grid", [["Área", "Nombre", "Contacto"],
                  ["Marketing OTC (responsable)", "Silvina Roldán, Jefa de Producto OTC", "silvina@andinafarma.com.ar"],
                  ["Asuntos Regulatorios", "Farm. Graciela Ottone, Jefa de Asuntos Regulatorios", "gottone@andinafarma.com.ar"],
                  ["Calidad (material de empaque)", "Lic. Damián Ferraro, Analista de Calidad", "dferraro@andinafarma.com.ar"],
                  ["Compras", "Hernán Sciarra, Comprador de servicios", "hsciarra@andinafarma.com.ar"]], [48, 64, 54]),
    ],
    "signoff": "Elaboró: Silvina Roldán (Marketing OTC) · Revisó: Farm. Graciela Ottone (Asuntos Regulatorios) · 04/02/2025",
}

B04 = {  # P-25-04 · Hotel Alameda: Pilar's Word brief, a week before the meeting at the hotel
    "kind": "brief_docx", "client": "P2", "project": "P-25-04", "folder": "Rebranding Alameda 2025",
    "file": "Brief rebranding Hotel Alameda - feb 2025", "when": T(2025, 2, 19, 22, 47), "author": "Pilar Cornejo",
    "edit_hours": 50, "revision": 11, "lh": LH_ALAMEDA, "docx_font": "Cambria",
    "title": "Rebranding del Hotel Alameda",
    "subtitle": "Brief para la agencia · Salta, 19 de febrero de 2025",
    "body": [
        ("p", "Julieta: como quedamos por teléfono, te paso por escrito lo que necesitamos, así lo leen con el equipo antes de venir. "
              "Esteban lo leyó y está de acuerdo. Cualquier duda me llamás."),
        ("h", "Quiénes somos"),
        ("p", "El Alameda es un hotel boutique de 18 habitaciones en una casona de 1890 sobre calle Caseros, a dos cuadras de la plaza 9 "
              "de Julio. Abrimos en 2009. La casa tiene dos patios: el de los naranjos, donde servimos el desayuno, y el del aljibe, al "
              "fondo. En 2024 terminamos la remodelación de las habitaciones (baños nuevos, aire acondicionado, ventanas) y del patio de "
              "los naranjos."),
        ("p", "Somos 14 personas en el equipo. Nuestros huéspedes son parejas de 35 a 60 años, la mitad argentinos (Buenos Aires, "
              "Córdoba, Rosario) y la mitad extranjeros (Europa y Brasil, sobre todo). Tenemos 5 categorías de habitación: Clásica, "
              "Superior, Patio, Suite del Aljibe y Familiar."),
        ("h", "Por qué queremos cambiar"),
        ("bl", ["El logo es una tipografía ornamental de 2009 que en los portales de reservas no se lee, y en la fachada tampoco.",
                "Cada pieza se hizo por separado y con distintos proveedores: la tarjeta, el menú, el cartel, el sitio. No parecemos el "
                "mismo hotel.",
                "El sitio es de 2015, no se ve bien en el celular y no tiene reservas: manda a un formulario y lo contestamos a mano.",
                "El 70% de las reservas entra por agencias y portales, que se quedan con entre el 15% y el 18% de comisión. El 30% "
                "restante es directo (teléfono, mail y huéspedes que vuelven).",
                "Las fotos que usamos son de antes de la remodelación."]),
        ("h", "Qué queremos lograr"),
        ("nl", ["Que las reservas directas pasen del 30% al 45% en el año siguiente al lanzamiento.",
                "Una marca que transmita la casona, los patios y la hospitalidad salteña, sin caer en el poncho y la vasija.",
                "Tener todo aplicado antes de las vacaciones de invierno (julio es nuestro mejor mes)."]),
        ("h", "Qué necesitamos"),
        ("grid", [["Tema", "Detalle"],
                  ["Marca", "Mantener el nombre \"Alameda\". Logo nuevo, colores, tipografías y un manual para el equipo y los "
                            "proveedores."],
                  ["Señalética", "Fachada (placa y cartel de bandera), recepción, pasillos, patios y numeración de las 18 habitaciones. "
                                 "La fabricación la hacemos con nuestro herrero y un carpintero de acá."],
                  ["Papelería", "Tarjetas, hoja membretada, sobre, factura y voucher."],
                  ["Habitación", "Tarjeta llave, menú de desayuno, carta de bienvenida, etiquetas de amenities, cartel de no molestar."],
                  ["Fotos y video", "Fotos nuevas del hotel remodelado y algunos videos cortos para el sitio y las redes."],
                  ["Sitio", "Sitio nuevo en castellano e inglés con reservas directas. Ya pagamos un motor de reservas (abono mensual) que "
                            "hoy no usamos bien: la idea es integrarlo."]], [32, 134]),
        ("h", "Lo que nos importa"),
        ("bl", ["Que el equipo pueda cambiar tarifas, promociones y fotos del sitio sin depender de nadie.",
                "Que la papelería se pueda reimprimir en Salta.",
                "Respetar la casona: la fachada está catalogada por el municipio, cualquier cartel nuevo tiene que pasar por Patrimonio. "
                "La estructura del cartel de bandera actual ya está aprobada.",
                "Esteban quiere ver más de una opción de logo."]),
        ("h", "Tiempos y presupuesto"),
        ("p", "Nos gustaría que vengan al hotel el <b>jueves 27 de febrero</b> para conocer la casa (los esperamos a almorzar). Con la "
              "propuesta en la primera quincena de marzo podemos decidir antes de fin de mes. Todo listo para la primera quincena de julio."),
        ("p", "No tenemos un número cerrado. Esteban habló de unos 20 a 22 millones + IVA para todo, incluida una primera tirada de "
              "papelería y kit de habitación impresa. Preferimos que nos digan qué se puede hacer bien con eso y qué dejaríamos para más "
              "adelante."),
        ("h", "Contactos"),
        ("bl", ["Pilar Cornejo, Gerente General · pilar@hotelalameda.com.ar · +54 9 387 504-1182",
                "Esteban Arancibia, propietario (decide sobre marca y presupuesto) · esteban@hotelalameda.com.ar",
                "Mónica Guaymás, Jefa de Recepción (sitio y reservas) · recepcion@hotelalameda.com.ar"]),
    ],
    "signoff": "Pilar Cornejo · Gerente General · Hotel Alameda",
}

B05 = {  # P-25-05 · Turismo Glaciar: internal brief by Facundo after the video call
    "kind": "brief_gdoc", "client": "P5", "project": "P-25-05", "folder": "Invierno 2025 - campaña temporada baja",
    "file": "Brief interno Turismo Glaciar invierno 25", "when": T(2025, 4, 3, 18, 25), "author": "bs07",
    "title": "Brief interno · Turismo Glaciar · Invierno 2025",
    "subtitle": "Notas de la videollamada del jueves 3/4/2025, para armar la propuesta",
    "meta": [("Cliente", "Turismo Glaciar S.R.L. (El Calafate). Cliente nuevo: llegó por recomendación de Lorena Báez (Ribera)."),
             ("Por el cliente", "Facundo Ibáñez (socio gerente, decide) · Lorena Vidal (ventas y agencias)"),
             ("Por Brote Sur", "Facundo Romero (cuenta) · Tomás Ledesma"),
             ("Propuesta", "Viernes 11/4. Arma Facundo, revisa Valeria."),
             ("Presupuesto", "No dijeron número. Facundo I. habló de \"lo que sale una temporada de folletos\"; calculo 12-13 M."),
             ("Carpeta", "Drive > Clientes > Turismo Glaciar")],
    "body": [
        ("h", "Qué nos contaron"),
        ("bl", ["Operan excursiones en El Calafate desde 2011: navegación frente al Perito Moreno, pasarelas, día de estancia y "
                "caminatas sobre hielo (esta última solo de octubre a abril).",
                "De junio a septiembre los pasajeros caen a menos de un tercio del verano, pero el barco, los guías y los traslados siguen "
                "operando: el costo fijo es el mismo.",
                "Venden sobre todo por agencias y operadores de Buenos Aires, Córdoba y Rosario. La venta por la web es chica.",
                "No tienen material de invierno. Hoy usan fotos de verano: cielo azul, gente en remera. Lorena dice que las agencias se "
                "lo marcan."]),
        ("h", "Números que pasaron (sistema de reservas 2024)"),
        ("grid", [["Dato", "2024"],
                  ["Pasajeros en junio", "640 (el peor mes del año)"],
                  ["Pasajeros en julio", "1.580 (vacaciones de invierno)"],
                  ["Pasajeros en agosto", "890"],
                  ["Pasajeros de invierno que llegan por agencia", "62%"],
                  ["Venta directa por la web (invierno)", "9%"]], [96, 70]),
        ("h", "Qué quieren lograr"),
        ("bl", ["Llenar junio y agosto: pasar de 640 a 1.000 pasajeros en junio y de 890 a 1.300 en agosto. Julio se llena solo.",
                "Que unas 40 agencias usen material de invierno en sus redes y vidrieras.",
                "Subir la venta por la web al 15% de los pasajeros de invierno.",
                "A mediano plazo: que el invierno deje de depender solo de las vacaciones de julio (Facundo I. lo repitió dos veces)."]),
        ("h", "Lo que pensamos proponer (borrador)"),
        ("bl", ["Concepto de invierno propio. Tomás tiró en la llamada algo sobre el silencio: en invierno no hay fila, se escucha el "
                "hielo. A Facundo I. le encantó.",
                "Dos jornadas de fotos y video allá, con nieve en la costa del lago. Tiene que ser a mediados de mayo: después los días son "
                "muy cortos. Ojo pasajes y alojamiento (no incluidos, al costo).",
                "Reels con el sonido real del hielo (locución corta, sin música de stock) y piezas para redes.",
                "Kit para agencias: piezas editables + fotos + textos cortos. Que Lorena lo pueda mandar por mail.",
                "Banco de fotos de invierno para que usen todo el año (unas 80 editadas)."]),
        ("h", "Ojo con"),
        ("bl", ["Clima: si en mayo no hay nieve, plan B con el lago y la estancia. Facundo I. nos manda el pronóstico la semana anterior.",
                "Ellos no tienen community manager: publica Lorena. Las piezas tienen que salir listas, con textos.",
                "Pagan con transferencia, pero quieren 30 días. Anticipo 50% sin problema.",
                "Entrega antes del 20/6, que es cuando las agencias arman las vidrieras de vacaciones de invierno."]),
        ("h", "Próximos pasos"),
        ("nl", ["Facundo R.: propuesta para el viernes 11/4 (Valeria revisa el jueves 10).",
                "Lorena nos manda la lista de agencias y el manual de marca que tengan (creo que es un PDF de un logo y dos colores).",
                "Nicolás: averiguar fechas de vuelo y alojamiento para 4 personas la semana del 12/5."]),
    ],
}

B06 = {  # P-25-06 · Northfield spring catalog: their creative brief, before the intro call of April 29
    "kind": "brief_pdf", "client": "X1", "project": "P-25-06", "folder": "Spring 2026 catalog",
    "file": "NF_CreativeBrief_Spring26_DealerCatalog", "when": T(2025, 4, 24, 12, 31), "author": "Megan Holloway",
    "font": "sans", "lh": lh_nf("CB-25-014"), "page_numbers": "Page {p} of {n}", "creator": "Microsoft® Word for Microsoft 365",
    "pdf_title": "Creative Brief - Spring 2026 Dealer Catalog",
    "title": "Creative Brief: Spring 2026 Dealer Catalog",
    "subtitle": "Print and interactive catalog for retail partners + social launch kit",
    "body": [
        ("kv", [("Brand", "Northfield Outdoor Co."),
                ("Project", "Spring 2026 Dealer Catalog (SP26)"),
                ("Brief owner", "Megan Holloway, Creative Director"),
                ("Agency", "Brote Sur Comunicación (Buenos Aires) – Julieta Sosa, Account Director"),
                ("Date", "April 24, 2025"),
                ("Agency response", "Intro call Tuesday, April 29 · proposal by Monday, May 5")], [42, 124]),
        ("h", "1. Background"),
        ("p", "Northfield designs technical apparel and gear for hiking, camping and backcountry travel. We sell through about 350 "
              "specialty retailers in the US and Canada and through our own e-commerce. Every season our dealer catalog is the main sales "
              "tool for our reps: they walk store buyers through it page by page at pre-season appointments in August and September."),
        ("p", "Our in-house creative team is fully booked with the Fall '25 launch through July, so we are looking for a design partner "
              "for the Spring 2026 catalog. Photography is already shot (product on white and lifestyle from our March shoot in Moab); "
              "we need selects, retouching, layout and prepress."),
        ("h", "2. Objectives"),
        ("bl", ["Give reps and buyers a catalog that is fast to navigate: one family per section, consistent SKU modules, clear "
                "pricing and colorways.",
                "Make the new <b>Ridgeline</b> shell system the hero of the season without burying the core collections.",
                "Deliver an interactive version where every SKU links to the dealer portal, so buyers can place pre-orders directly.",
                "Extend the catalog look into a social launch kit our team can use from January."]),
        ("h", "3. Scope"),
        ("grid", [["Deliverable", "Details", "Qty"],
                  ["Catalog layout", "48 pages + cover, six product families, about 120 SKUs", "48 pp"],
                  ["Interactive PDF", "Clickable SKUs to the dealer portal; bookmarks by family", "1"],
                  ["Retouching", "Selects, color correction, clipping paths, CMYK conversion", "up to 160 images"],
                  ["Social launch kit", "Feed posts, stories and carousel templates; Pinterest pins", "about 45 assets"],
                  ["Final files", "Print-ready PDF/X-4, packaged open files", "—"]], [40, 96, 30]),
        ("h", "Product families"),
        ("grid", [["Family", "SKUs", "Notes"],
                  ["Shells & Rainwear", "24", "Ridgeline system (new): hero spread"],
                  ["Insulation", "18", ""],
                  ["Fleece & Midlayers", "22", "Carry-over colors marked as such"],
                  ["Base Layers", "16", "Merino and synthetic, separate pages"],
                  ["Packs", "21", "Technical callouts required (volume, weight, fit)"],
                  ["Camp & Sleep", "19", "Tents, sleeping bags and pads"]], [52, 20, 94]),
        ("note", "Accessories (hats, gloves, gaiters) may move to the website only; we will confirm before kickoff."),
        ("h", "4. Audience"),
        ("p", "Store owners and buyers at independent outdoor retailers, many of them long-time partners. They know the product; they "
              "want to see what is new, what is carry-over and what sells. Secondary: our own sales reps, who present the catalog."),
        ("h", "5. Mandatories"),
        ("bl", ["Northfield Brand Guidelines (2024 edition): logo, type (our licensed families), color palette, photo treatment.",
                "Product data comes from our PIM export (Excel): names, SKUs, wholesale and MSRP prices, colorways, sizes. No retyping.",
                "Copy in US English, written by our product team. The agency proposes headlines for family openers.",
                "Sustainability claims only as approved by our Materials team (certification references stay exactly as provided).",
                "Megan approves each product family before it goes to prepress."]),
        ("h", "6. Print specs (from our printer)"),
        ("bl", ["Trim 8.5 × 11 in, saddle-stitched, 48 pages + cover.",
                "Cover 100 lb gloss cover; inside 80 lb matte text. PDF/X-4 with 0.125 in bleed and crop marks.",
                "Print run: 4,500 copies. Printer contact will be shared at kickoff."]),
        ("h", "7. Timeline"),
        ("grid", [["Milestone", "Date"],
                  ["Intro call", "Tuesday, April 29, 10am MT"],
                  ["Proposal", "Monday, May 5"],
                  ["Approval / PO", "by Friday, May 9"],
                  ["Kickoff and art direction session", "Week of May 12"],
                  ["Files to the printer", "Monday, June 30"],
                  ["Catalogs at reps' homes", "Week of July 28"]], [100, 66]),
        ("h", "8. Budget and terms"),
        ("p", "Budget range: USD 18,000–22,000 for the full scope, all-in. Paid on delivery of final files by wire transfer, net 45, "
              "against an invoice in USD. Please quote by line item so we can adjust scope if needed."),
        ("h", "9. Contacts"),
        ("grid", [["Role", "Name", "Email"],
                  ["Creative Director (approvals)", "Megan Holloway", "megan@northfieldoutdoor.com"],
                  ["Social Media Manager (social kit)", "Tyler Brandt", "tyler@northfieldoutdoor.com"],
                  ["Print Production", "Dana Whitfield", "dana@northfieldoutdoor.com"],
                  ["Accounts Payable", "AP team", "ap@northfieldoutdoor.com"]], [62, 46, 58]),
    ],
    "signoff": "Prepared by Megan Holloway, Creative Director · April 24, 2025",
}

B07 = {  # P-25-07 · Grupo Ribera, tower 2: their brief, a week before the meeting at the showroom
    "kind": "brief_pdf", "client": "R3", "project": "P-25-07", "folder": "Lanzamiento Ribera Norte T2",
    "file": "Brief lanzamiento Ribera Norte Torre 2 - COM-BR-2025-04", "when": T(2025, 4, 29, 18, 12), "author": "Lorena Báez",
    "lh": LH_RIBERA, "pdf_title": "Brief de lanzamiento Ribera Norte - Torre 2",
    "title": "Brief de lanzamiento: Ribera Norte – Torre 2",
    "subtitle": "Identidad del proyecto, preventa y lanzamiento comercial · julio a septiembre de 2025",
    "body": [
        ("kv", [("Proyecto", "Ribera Norte (Tigre, frente al río Luján) · Torre 2"),
                ("Código", "COM-BR-2025-04"),
                ("Solicita", "Lorena Báez, Jefa de Comunicación"),
                ("Con", "Martín Ocampo, Gerente Comercial"),
                ("Agencia", "Brote Sur Comunicación (Facundo Romero, cuentas)"),
                ("Fecha", "29/04/2025"),
                ("Propuesta", "Viernes 16/05/2025")]),
        ("h", "1. El proyecto"),
        ("p", "Ribera Norte es el desarrollo del grupo frente al río Luján, en Tigre. La <b>torre 1</b> (64 unidades, 10 pisos) se terminó "
              "en diciembre de 2024 y tiene 61 unidades vendidas; las tres que quedan son de 3 ambientes en planta baja."),
        ("p", "La <b>torre 2</b> suma 72 unidades de 1 a 3 ambientes en 14 pisos, con amenities nuevos: muelle propio de kayaks y "
              "guardería náutica, cowork en el piso 1 y pileta climatizada con solárium en la terraza. Se lanza en pozo, con precio de "
              "preventa hasta septiembre; el inicio de obra está previsto para octubre y la posesión para el segundo semestre de 2027."),
        ("grid", [["Tipología", "Unidades", "Superficie", "Pisos"],
                  ["1 ambiente con balcón", "14", "38 a 42 m²", "1 a 5"],
                  ["2 ambientes", "34", "52 a 61 m²", "1 a 14"],
                  ["3 ambientes", "20", "78 a 92 m²", "4 a 14"],
                  ["3 ambientes con terraza", "4", "105 a 118 m²", "14"]], [60, 26, 44, 36]),
        ("h", "2. Lo que aprendimos con la torre 1"),
        ("bl", ["Entre enero de 2023 y abril de 2025 recibimos 1.140 consultas y cerramos 61 ventas: una conversión del 5,4%.",
                "La torre 1 se vendió con la marca del grupo y carteles de obra. El cartel de obra y los referidos trajeron la mayoría de "
                "las consultas; redes y web del grupo, una de cada cinco.",
                "Los referidos convierten casi el doble que los portales.",
                "En las entrevistas de venta, la vista al río es el motivo de compra más mencionado."]),
        ("h", "3. Objetivos"),
        ("nl", ["Reservar 25 unidades de la torre 2 al 31/8 (35% de la torre) con precio de preventa.",
                "600 consultas calificadas desde canales propios (landing y redes) entre julio y septiembre.",
                "Una identidad propia de <b>Ribera Norte</b>, que sirva para las dos torres y para la comunicación con propietarios. El "
                "directorio no quiere seguir vendiendo con la marca del grupo."]),
        ("h", "4. Público"),
        ("bl", ["Parejas jóvenes y profesionales de 28 a 45 años de zona norte (Tigre, San Fernando, San Isidro) que buscan su primera "
                "vivienda o pasar de alquilar a comprar en pozo.",
                "Inversores que compran 1 y 2 ambientes para renta.",
                "Propietarios de la torre 1 y sus referidos: primer público de la preventa."]),
        ("h", "5. Plan comercial"),
        ("grid", [["Etapa", "Fecha", "Quiénes"],
                  ["Preventa a propietarios de la torre 1 y base de consultas", "Desde el lunes 14/07", "Ventas directas, sin pauta"],
                  ["Lanzamiento abierto", "Lunes 04/08", "Con pauta digital"],
                  ["Cierre de precio de preventa", "Septiembre", ""]], [80, 40, 46]),
        ("h", "6. Qué necesitamos"),
        ("bl", ["Identidad de Ribera Norte (nombre ya definido): logo, sistema y un manual breve para obra, sala de ventas y "
                "comunicación.",
                "Concepto de lanzamiento y key visual.",
                "<b>Renders:</b> los produce Estudio Vértice 3D, como en la torre 1. Grupo Ribera los contrata y se los paga directo al "
                "estudio. De la agencia necesitamos el brief de cada render, los encuadres y la revisión de cada entrega.",
                "Fotos con dron de las vistas reales desde los pisos 5, 9 y 13 (la grúa está disponible desde junio).",
                "Landing del proyecto con formulario conectado a nuestro CRM comercial.",
                "Reels y piezas para redes y pauta.",
                "Gráfica de obra: cartel frontal y vallado perimetral (lo imprime y lo coloca nuestro proveedor de obra).",
                "Mailing a propietarios de la torre 1: invitación a la preventa, recordatorio y programa de referidos.",
                "Folleto de venta (impreso y digital) para la sala de ventas."]),
        ("h", "7. Medios"),
        ("p", "La pauta digital del lanzamiento la compra la agencia con el fee habitual del 10%. Inversión estimada para agosto: "
              "ARS 4.000.000 a 4.500.000. Plan de medios con la propuesta o la semana siguiente."),
        ("h", "8. Presupuesto"),
        ("p", "Presupuesto de agencia para todo el lanzamiento: hasta ARS 31.000.000 + IVA, sin pauta y sin renders. Facturación 50% "
              "a la aprobación y 50% a la entrega, pago a 35 días. Se requiere orden de compra de Administración."),
        ("h", "9. Mandatorios"),
        ("bl", ["Leyenda legal de imágenes en todas las piezas con renders: \"Imágenes ilustrativas, no contractuales\".",
                "Los precios no se publican: solo \"precio de preventa\" y el formulario.",
                "La palabra \"Ribera\" siempre con el isotipo del grupo en la firma (\"Un desarrollo de Grupo Ribera\").",
                "Aprobaciones: Lorena para comunicación, Martín para todo lo que diga superficies, plazos o condiciones."]),
        ("h", "10. Contactos"),
        ("grid", [["Rol", "Nombre", "Contacto"],
                  ["Comunicación (responsable del brief)", "Lorena Báez", "lorena@gruporibera.com.ar"],
                  ["Comercial", "Martín Ocampo", "mocampo@gruporibera.com.ar"],
                  ["Renders", "Estudio Vértice 3D (Pablo Iturralde)", "Coordina Lorena"],
                  ["Órdenes de compra", "Administración", "compras@gruporibera.com.ar"]], [60, 52, 54]),
    ],
    "signoff": "Lorena Báez · Jefa de Comunicación · 29/04/2025",
}

B08 = {  # P-25-08 · Coop. La Unión: Agustina's internal brief after the meeting in Pergamino
    "kind": "brief_gdoc", "client": "P3", "project": "P-25-08", "folder": "Memoria y balance 2024",
    "file": "brief memoria 2024 coop (notas reunión Pergamino)", "when": T(2025, 5, 21, 10, 40), "author": "bs06",
    "title": "Brief interno · Coop. La Unión · Memoria y balance 2024",
    "subtitle": "Reunión en la sede de Pergamino, martes 20/5/2025",
    "meta": [("Cliente", "Cooperativa Agrícola La Unión Ltda. (Pergamino). Primer proyecto con ellos."),
             ("Por el cliente", "Ernesto Bianchi (Gerente Administrativo, nuestro contacto) · Silvia Carrizo (Secretaria del Consejo)"),
             ("Por Brote Sur", "Agustina Paz"),
             ("Propuesta", "Lunes 26/5 (Ernesto la lleva a la reunión de Consejo del jueves 29/5)"),
             ("Presupuesto", "El Consejo aprobó \"hasta 9 millones y algo\" para diseño. La impresión va aparte, con su imprenta."),
             ("Entrega", "Archivos finales el jueves 31/7. La Jornada Anual de Asociados es el viernes 8/8.")],
    "body": [
        ("h", "Qué son y qué necesitan"),
        ("p", "Cooperativa de 1.380 asociados productores de Pergamino, Rojas, Colón y Salto. Acopian y venden granos, venden insumos, "
              "tienen planta de silos y un supermercado cooperativo en Pergamino. La memoria y el balance del ejercicio 2024 se aprobaron "
              "en la Asamblea del 25/4, en la versión de siempre: 72 páginas de Word con tablas pegadas del sistema contable."),
        ("p", "Para la Jornada Anual de Asociados del 8/8 el Consejo quiere una <b>edición institucional</b>: la misma memoria y los mismos "
              "estados contables, pero legibles, con infografías, y un PDF liviano para mandar por mail a asociados, bancos y proveedores. "
              "Silvia insistió en que \"sin cambiar una coma de lo aprobado\"."),
        ("h", "Lo que nos dieron / nos van a mandar"),
        ("grid", [["Material", "Quién", "Cuándo"],
                  ["Memoria 2024 aprobada (Word) y carta del presidente", "Silvia", "Nos la dio en la reunión (pendrive)"],
                  ["Estados contables firmados por el auditor (PDF) y planilla con las cifras", "Ernesto", "Viernes 23/5"],
                  ["Datos para infografías: asociados, toneladas por grano y por planta, empleo", "Ernesto", "Primera semana de junio"],
                  ["Fotos de archivo (Jornada de Campo 2024, plantas, supermercado)", "Silvia", "Con el material, hay unas 300"],
                  ["Especificaciones de la imprenta (Gráfica Pampa, Pergamino)", "Ernesto", "Cuando confirmen la tirada"]],
         [82, 26, 58]),
        ("h", "Estructura que charlamos (a cerrar en la propuesta)"),
        ("bl", ["Bajar de 72 a unas 56 páginas: memoria más corta, estados contables completos.",
                "Arranque con \"La cooperativa en números\": una doble página de infografías para que el asociado entienda en dos minutos "
                "cómo les fue.",
                "Secciones por área (acopio, insumos y servicios, asociados y comunidad, gestión y personas).",
                "Estados contables, notas, anexos e informes del auditor y del síndico al final, con una grilla limpia. Se diagraman desde "
                "el archivo firmado: no retipeamos cifras.",
                "Hasta 8 infografías. La grilla tiene que servir para las memorias de los próximos años."]),
        ("h", "Aprobaciones y revisión"),
        ("bl", ["Textos: Silvia (Secretaría del Consejo). No hacen corrección de estilo: los textos van como están.",
                "Números: cada página con cifras la revisa el estudio contable de la cooperativa (Estudio Marchetti y Asoc., contadora "
                "Laura Marchetti) antes de imprenta.",
                "Aprobación final: el Consejo, con firma de Ernesto en la conformidad de entrega."]),
        ("h", "Impresión"),
        ("p", "Imprimen <b>1.500 ejemplares</b> con su imprenta de siempre en Pergamino. Necesitan los archivos el 31/7 para tenerlos el "
              "7/8. Ernesto preguntó si podemos mandar pruebas de color de la tapa y de las infografías para que la imprenta tenga "
              "referencia: lo resolvemos con Gráfica Belgrano (a nuestro cargo, es poco)."),
        ("h", "Para la propuesta"),
        ("nl", ["Un proyecto cerrado de diseño (56 págs. + 8 infografías) y la versión digital aparte, en horas.",
                "Pago 50/50, a 30 días (lo pidió Ernesto: pagan los viernes, por transferencia).",
                "Dejar claro que no incluye impresión, fotos nuevas ni corrección de estilo.",
                "Cronograma de 8 semanas: semana 1 = 9/6 si el Consejo aprueba el 29/5."]),
    ],
}

B10 = {  # P-25-10 · Café Alfaro: Agustina's internal brief after the visit to the roastery
    "kind": "brief_gdoc", "client": "P6", "project": "P-25-10", "folder": "Marca y packaging 2025",
    "file": "Brief Café Alfaro - notas visita tostadero", "when": T(2025, 7, 23, 9, 55), "author": "bs06",
    "title": "Brief interno · Café Alfaro · Marca y packaging",
    "subtitle": "Visita al tostadero (Gorriti 5911), martes 22/7/2025",
    "meta": [("Cliente", "Café Tostadero Alfaro S.A.S. Llegó por Rocío (toma su café en el local)."),
             ("Por el cliente", "Joaquín Alfaro (fundador, decide) · Sofía Alfaro (ventas a cafeterías)"),
             ("Por Brote Sur", "Agustina Paz · Rocío Benítez"),
             ("Propuesta", "Viernes 1/8"),
             ("Presupuesto", "Joaquín: \"no más de 11 o 12 palos\". Sin IVA, preguntar si están en el régimen general (sí, R.I.)."),
             ("Fecha clave", "Marca nueva en la calle a fines de octubre, antes de la temporada de regalos de fin de año")],
    "body": [
        ("h", "El negocio"),
        ("bl", ["Tuestan café de especialidad desde 2019 en el local de Gorriti. Tostadora de 15 kg; tuestan martes y jueves.",
                "Venden por kilo y en bolsas de 250 g en el local, y abastecen a unas 35 cafeterías de CABA (Sofía las atiende).",
                "Las cafeterías reciben el café en bolsas sin marca con una etiqueta impresa en la oficina. Dos cafeterías les pidieron "
                "bolsas con marca para revender en la barra.",
                "Desde septiembre entran en 6 almacenes gourmet de Palermo, Colegiales y Villa Crespo: necesitan estar en góndola."]),
        ("h", "La marca hoy"),
        ("p", "El logo lo hizo Joaquín con un amigo cuando abrió: una taza con humo y \"ALFARO\" en una tipografía de máquina de escribir. "
              "No lo quieren tirar del todo (\"la gente del barrio lo conoce\"), pero saben que no da para góndola. No hay paleta ni "
              "tipografías definidas; cada etiqueta se hace en Word."),
        ("h", "Qué necesitan"),
        ("grid", [["Tema", "Lo que dijeron"],
                  ["Marca", "Que hable de tueste y origen, sin granos, tazas ni cliché de café. Guía de uso simple para el local, las "
                            "cafeterías clientes y los proveedores."],
                  ["Packaging", "Tres formatos: bolsa de 250 g (público), bolsa de 1 kg (cafeterías) y una lata de regalo para fin de "
                                "año. Las bolsas con válvula se las compran a su proveedor de siempre: nosotros damos los archivos."],
                  ["Etiquetas", "Una por origen, intercambiable, con fecha de tueste, proceso y notas de cata. Hoy tienen 5 orígenes y un "
                                "blend; quieren sumar microlotes de temporada."],
                  ["Fotos", "Producto, tostadero, barra y equipo. Para el local, Instagram y para presentar a cafeterías nuevas."],
                  ["Video", "Sofía pidió algo corto para mandar a cafeterías nuevas. Joaquín no estaba muy convencido."]], [30, 136]),
        ("h", "Orígenes actuales"),
        ("p", "Colombia (Huila), Etiopía (Yirgacheffe), Brasil (Cerrado Mineiro), Guatemala (Huehuetenango), Perú (Cajamarca) y el "
              "Blend Alfaro (Brasil y Colombia) para espresso. Joaquín nos manda las fichas de cata."),
        ("h", "Ideas para la propuesta"),
        ("bl", ["Dos rutas de marca (no tres: es un cliente chico, que decida rápido).",
                "Ilustración de paisaje de origen en cada bolsa: pensamos en Tomás Ponce.",
                "Video animado de 30\" con locución, a partir de las fotos (Victoria Cabrera): más barato que filmar.",
                "Incluir la primera tirada de etiquetas y stickers de fecha de tueste (Gráfica Belgrano), para que la marca salga completa.",
                "La lata de regalo probablemente quede afuera por presupuesto; cotizarla igual en la v1."]),
        ("h", "Próximos pasos"),
        ("nl", ["Agustina: propuesta el viernes 1/8.",
                "Joaquín: fichas de cata y muestras de las bolsas actuales (nos dejó dos).",
                "Rocío: moodboard de referencias para la primera reunión."]),
    ],
}

B11 = {  # P-25-11 · Norte Grande: their request for proposal, a week before the meeting in Tucumán
    "kind": "brief_pdf", "client": "P12", "project": "P-25-11", "folder": "POP Q4 2025",
    "file": "Solicitud propuesta Trade Q4 - NG 07-2025", "when": T(2025, 7, 16, 12, 8), "author": "Sergio Albarracín",
    "font": "sans", "lh": LH_NG, "pdf_title": "Solicitud de propuesta - Campaña de trade Q4 2025",
    "title": "Solicitud de propuesta: campaña de trade Q4 2025",
    "subtitle": "Material POP para la red de clientes · Canasta navideña, Cosecha del Norte y bebidas",
    "body": [
        ("kv", [("Solicita", "Sergio Albarracín, Gerente de Trade Marketing"),
                ("Con", "Mariela Juárez, Jefa de Ventas"),
                ("Dirigida a", "Brote Sur Comunicación (at. Julieta Sosa)"),
                ("Fecha", "16/07/2025"),
                ("Reunión", "Jueves 24/07, 10 h, en nuestras oficinas de Av. Gral. Roca 2850"),
                ("Propuesta", "Hasta el lunes 04/08/2025")]),
        ("h", "1. Quiénes somos"),
        ("p", "Distribuidora Norte Grande abastece a unos 2.400 comercios de Tucumán, Salta, Jujuy y Santiago del Estero: almacenes, "
              "autoservicios y mayoristas. Además de las marcas que distribuimos, vendemos nuestra propia línea de almacén, <b>Cosecha "
              "del Norte</b> (yerba, arroz, legumbres, aceite y conservas: 40 productos), y armamos cada año la canasta navideña para "
              "comercios."),
        ("h", "2. Situación"),
        ("bl", ["El cuarto trimestre es el más importante del año: entre octubre y diciembre vendemos el 40% de la canasta navideña y "
                "arranca la temporada de bebidas.",
                "Hasta ahora el material de punto de venta lo hacía cada proveedor por su cuenta. En el local no se ve una campaña: se ven "
                "diez marcas peleando por la misma pared.",
                "Cosecha del Norte no tiene presencia propia en góndola. Los vendedores la ofrecen con una lista de precios en PDF.",
                "Los 35 vendedores mandan ofertas a sus clientes por mensajería con fotos sacadas con el celular."]),
        ("h", "3. Objetivos"),
        ("nl", ["Presencia propia de Cosecha del Norte en góndola en los 40 puntos de venta clave (autoservicios y mayoristas).",
                "Subir 15% las ventas de la canasta navideña frente al cuarto trimestre de 2024.",
                "Darles a los vendedores un catálogo y piezas para mandar a sus clientes."]),
        ("h", "4. Qué pedimos"),
        ("p", "Buscamos una agencia que se haga cargo de todo, de la idea al material en el depósito. Lo que necesitamos, en orden de "
              "prioridad:"),
        ("grid", [["Necesidad", "Detalle"],
                  ["Campaña", "Un concepto de trade para el cuarto trimestre que ordene el punto de venta: canasta navideña, Cosecha "
                              "del Norte y bebidas de verano."],
                  ["Material POP (40 PDV clave)", "Kit completo por local, impreso y enviado a nuestro depósito: exhibidores de "
                                                  "mostrador, afiches, stoppers. Cantidades a definir con la propuesta."],
                  ["Resto de la red (unos 650 comercios)", "Artes finales de cenefas, habladores, puntas de góndola y vinilos para "
                                                          "imprimir en Tucumán con nuestro proveedor."],
                  ["Fotos", "Fotos de producto propias de Cosecha del Norte y de la canasta. Hoy usamos las que mandan los "
                            "proveedores."],
                  ["Videos", "Videos cortos para las pantallas de los salones mayoristas (tres salones, pantallas verticales)."],
                  ["Vendedores", "Catálogo digital y piezas para mensajería."]], [48, 118]),
        ("h", "5. Fecha de entrega (crítica)"),
        ("p", "La reposición de Fiestas en los comercios arranca el <b>lunes 20 de octubre</b>. El material impreso tiene que estar en "
              "nuestro depósito de Tucumán (Av. Gral. Roca 2850) antes de esa fecha, para poder repartirlo con el camión de reparto. Les "
              "pedimos que la propuesta diga la fecha de entrega en depósito y qué necesitan de nosotros para cumplirla."),
        ("h", "6. Lo que aportamos"),
        ("bl", ["Listado de los 40 puntos de venta clave con medidas de góndola y fotos de cada local (lo arma Mariela con los "
                "supervisores).",
                "Muestras de los productos de Cosecha del Norte y de la canasta, enviadas a Buenos Aires la primera semana de septiembre.",
                "Logos y manuales de las marcas que distribuimos (los pedimos a cada proveedor).",
                "Imprenta en Tucumán para el resto de la red."]),
        ("h", "7. Presupuesto"),
        ("p", "Tenemos aprobado por Dirección hasta ARS 16.000.000 + IVA, incluida la impresión y el envío de los 40 kits. La "
              "impresión del resto de la red la pagamos aparte. Pago a 35 días de la fecha de factura, con orden de compra firmada."),
        ("h", "8. Contactos"),
        ("grid", [["Rol", "Nombre", "Contacto"],
                  ["Trade Marketing (aprobaciones)", "Sergio Albarracín", "sergio@nortegrande.com.ar · +54 9 381 512-6604"],
                  ["Ventas (listado de PDV y vendedores)", "Mariela Juárez", "mjuarez@nortegrande.com.ar"],
                  ["Depósito (recepción de material)", "Ramón Díaz, Jefe de Depósito", "deposito@nortegrande.com.ar · L a V de 8 a 16 h"]],
         [56, 42, 68]),
    ],
    "signoff": "Sergio Albarracín · Gerente de Trade Marketing · Distribuidora Norte Grande S.A.",
}

B12 = {  # P-25-12 · Northfield holiday: Megan's Word brief, before the kickoff call of Sep 3
    "kind": "brief_docx", "client": "X1", "project": "P-25-12", "folder": "Holiday 2025",
    "file": "Northfield_Holiday25_Creative Brief_v2", "when": T(2025, 8, 28, 16, 20), "author": "Megan Holloway",
    "edit_hours": 30, "revision": 9, "lh": lh_nf("CB-25-031"), "docx_font": "Arial",
    "title": "Creative Brief: Holiday 2025",
    "subtitle": "Concept, social, gift guide and email assets · Nov 20 – Dec 22",
    "body": [
        ("kv", [("Brand", "Northfield Outdoor Co."),
                ("Project", "Holiday 2025 (HOL25)"),
                ("Brief owner", "Megan Holloway, Creative Director"),
                ("Agency", "Brote Sur – Julieta Sosa"),
                ("Date", "August 28, 2025 (v2: adds paid social and the email count)"),
                ("Next", "Kickoff with Tyler on Sep 3 · email requirements with Hannah on Sep 5 · proposal by Sep 10")]),
        ("h", "Background"),
        ("p", "Great work on the Spring 2026 catalog: reps are already using it in pre-season appointments. We'd like the same team on "
              "Holiday. Last year Holiday was built piece by piece by three different people and it showed: the gift guide, the emails "
              "and social each looked like a different brand."),
        ("p", "Our holiday season runs from the pre-Black Friday drop on <b>November 20</b> to <b>December 22</b>, the last ship date for "
              "Christmas delivery. Our in-house team shoots the holiday product and lifestyle footage in Colorado in early October; you "
              "take it from there."),
        ("h", "Objectives"),
        ("bl", ["One holiday look across social, the online gift guide and email, so every touchpoint reads as Northfield Holiday.",
                "A gift guide that sells: six curated collections, each linked to a shoppable page on our site.",
                "Everything approved and delivered by <b>November 14</b>, sized for every placement, so Tyler's team can schedule before "
                "launch."]),
        ("h", "What we need"),
        ("grid", [["Deliverable", "Details", "Qty"],
                  ["Holiday concept & key visual", "Look, type treatment, color, a graphic motif we can reuse", "1"],
                  ["Gift guide", "Six collections; web modules + carousel + PDF for retail partners", "6"],
                  ["Feed posts", "Product and lifestyle, from our photography", "about 24"],
                  ["Stories", "Countdown, gift guide links, last ship dates", "about 30"],
                  ["Reels", "15–30 s, edited from our Colorado footage", "6–8"],
                  ["Email assets", "Headers and product modules, built in our email templates", "8 emails"],
                  ["Paid social", "1:1, 4:5 and 9:16 resizes with copy variations", "as needed"]], [42, 96, 28]),
        ("h", "Mandatories"),
        ("bl", ["Brand Guidelines 2024. Holiday is the only season where we use the red accent; no other new colors.",
                "Copy in US English. The agency writes it; Tyler (social) and Hannah (email) review.",
                "No Santa, no reindeer, no snowflake clip art. No discount language in organic posts (\"sale\", \"% off\").",
                "Pricing and promo details only in emails and paid, as provided by Hannah's team.",
                "Footage and stills from the October shoot only; music from our licensed library."]),
        ("h", "Timeline"),
        ("grid", [["Milestone", "Date"],
                  ["Kickoff call (Megan, Tyler)", "Wed, Sep 3, 10am MT"],
                  ["Email requirements call (Hannah)", "Fri, Sep 5, 10am MT"],
                  ["Proposal", "Wed, Sep 10"],
                  ["Approval", "by Fri, Sep 19"],
                  ["Footage and product list to the agency", "by Fri, Oct 10"],
                  ["Final delivery", "Fri, Nov 14"],
                  ["Launch", "Thu, Nov 20"]], [100, 66]),
        ("h", "Budget & terms"),
        ("p", "USD 20,000–24,000 all-in for the agency scope. Same terms as Spring: invoice on delivery, wire transfer, net 45."),
        ("h", "Contacts"),
        ("bl", ["Megan Holloway, Creative Director – megan@northfieldoutdoor.com (approvals)",
                "Tyler Brandt, Social Media Manager – tyler@northfieldoutdoor.com",
                "Hannah Price, Email & CRM – hannah@northfieldoutdoor.com"]),
    ],
    "signoff": "Megan Holloway · Creative Director · Northfield Outdoor Co.",
}

B13 = {  # P-25-13 · Mar Abierto: Marta's Word brief (Spain Spanish), before the video call of Sep 2
    "kind": "brief_docx", "client": "X2", "project": "P-25-13", "folder": "Ilustraciones web 2025",
    "file": "Encargo ilustraciones web - Mar Abierto (brief)", "when": T(2025, 8, 29, 13, 37), "author": "Marta Climent",
    "edit_hours": 20, "revision": 5, "lh": LH_MAR, "docx_font": "Arial",
    "title": "Encargo: ilustraciones para la nueva web",
    "subtitle": "Mar Abierto Estudio · València, 29 de agosto de 2025",
    "body": [
        ("p", "Hola, Julieta: os paso el encargo por escrito antes de la videollamada del martes, para que lo podáis mirar con calma. "
              "Nos llegó vuestro contacto a través de un amigo del estudio que vive en Buenos Aires y hemos estado mirando vuestro "
              "trabajo de ilustración: nos encaja mucho."),
        ("h", "Quiénes somos"),
        ("p", "Somos un estudio de arquitectura de València (dos socios y cinco personas) especializado en rehabilitación y reforma de "
              "vivienda, con alguna obra nueva de pequeña escala. Trabajamos sobre todo en la ciudad y en l'Horta: casas antiguas, "
              "fincas de los años 20 y 30, bajos comerciales que pasan a vivienda."),
        ("h", "Qué necesitamos"),
        ("p", "Estamos rehaciendo la web. No queremos enseñar los proyectos solo con fotografías: todos los estudios lo hacen igual. "
              "Buscamos una serie de ilustraciones propias que explique cada obra (qué había, qué se hizo, cómo se vive ahora) y que dé "
              "personalidad a la web. La maqueta la hace nuestro diseñador de interfaces, Àlex; vosotros nos entregaríais las "
              "ilustraciones listas para usar."),
        ("grid", [["Pieza", "Cantidad", "Notas"],
                  ["Ilustraciones de obras", "10", "Una por proyecto destacado; nos gusta la axonometría a color"],
                  ["Cabeceras de sección", "5", "Estudio, Proyectos, Rehabilitación, Obra nueva, Contacto"],
                  ["Iconos de servicios", "8", "Estilo coherente con las ilustraciones"],
                  ["Animación", "Algunas", "Algo ligero en las principales, sin que pese la web"]], [50, 24, 92]),
        ("h", "Las obras (orden provisional)"),
        ("grid", [["Obra", "Tipo", "Dónde"],
                  ["Casa Patraix", "Rehabilitación de vivienda unifamiliar", "Patraix, València"],
                  ["Edificio Cádis 41", "Rehabilitación de fachada y cubierta", "Russafa (nuestra sede)"],
                  ["Alquería del Palmar", "Rehabilitación de alquería", "El Palmar"],
                  ["Pisos Benimaclet", "Reforma de 6 viviendas", "Benimaclet"],
                  ["Taller Cabanyal", "Cambio de uso: taller a vivienda", "El Cabanyal"],
                  ["Escuela infantil Godella", "Obra nueva", "Godella"],
                  ["Casa Montroy", "Vivienda unifamiliar de obra nueva", "Montroy"],
                  ["Local Mercat Central", "Reforma de local comercial", "Ciutat Vella"],
                  ["Ático Ruzafa", "Reforma interior", "Russafa"],
                  ["Bajo Mestalla", "Reforma de bajo comercial a vivienda", "Mestalla"]], [50, 70, 46]),
        ("p", "De cada obra os pasamos planos, fotografías y una memoria breve. Puede que cambiemos alguna antes de empezar."),
        ("h", "Lo que nos importa"),
        ("bl", ["Que se entienda la intervención: lo existente y lo nuevo, sin que parezca un plano técnico.",
                "Una paleta cálida, mediterránea, pero no de postal (nada de naranjas y barracas).",
                "Poder seguir usando el estilo en presentaciones a clientes y en redes. Nos vendría bien una guía corta.",
                "Formatos: vectoriales para la web y versiones para móvil."]),
        ("h", "Plazos y presupuesto"),
        ("p", "Queremos publicar la web a finales de noviembre. Àlex necesita ir maquetando, así que nos iría bien recibir las "
              "ilustraciones por tandas. Tenemos previsto un presupuesto de entre 6.000 y 7.000 € (sin IVA) para todo el encargo. "
              "Pagamos por transferencia; si facturáis desde Argentina, nuestra gestoría nos dice que el IVA lo liquidamos nosotros "
              "(inversión del sujeto pasivo)."),
        ("h", "Contacto"),
        ("bl", ["Marta Climent, arquitecta, responsable de la web · marta@marabiertoestudio.es · +34 963 41 27 58",
                "Pau Benlloch, socio (aprueba el presupuesto) · pau@marabiertoestudio.es"]),
        ("p", "La videollamada, el martes 2 de septiembre a las 16:00 h de aquí (11:00 h en Buenos Aires). ¡Hablamos!"),
    ],
    "signoff": "Marta Climent · Mar Abierto Estudio",
}

B14 = {  # P-25-14 · Gimnasios Pulso: Facundo's internal brief after the meeting in Rosario
    "kind": "brief_gdoc", "client": "P7", "project": "P-25-14", "folder": "Pulso 2026 - campaña verano",
    "file": "Brief interno Pulso verano 2026", "when": T(2025, 9, 30, 21, 12), "author": "bs07",
    "title": "Brief interno · Gimnasios Pulso · Verano «Pulso 2026»",
    "subtitle": "Reunión en la sede Centro (Bv. Oroño 1255, Rosario), martes 30/9/2025",
    "meta": [("Cliente", "Gimnasios Pulso S.A. Vuelve después de la propuesta de redes de enero, que quedó sin respuesta."),
             ("Por el cliente", "Carolina Sanz (Responsable de Marketing) · Germán Ruiz (Director de operaciones)"),
             ("Por Brote Sur", "Facundo Romero · Tomás Ledesma"),
             ("Propuesta", "Domingo 5/10 a la noche (Carolina la presenta al directorio el martes 7)"),
             ("Presupuesto", "Carolina: \"unos 13 millones, pero lo tiene que aprobar el directorio\". Puede haber recorte."),
             ("Entrega", "Todo listo el 12/12. Preventa del pase de verano desde el 1/12.")],
    "body": [
        ("h", "La situación"),
        ("bl", ["Seis sedes en Rosario: Centro, Pichincha, Abasto, Echesortu, Fisherton y Alberdi. Unos 7.400 socios activos.",
                "Diciembre es el peor mes de altas del año (360 en dic-2024, contra 1.140 en marzo).",
                "En enero se va casi el 15% de los socios \"por vacaciones\" y muchos no vuelven. 4 de cada 10 altas se dan de baja antes "
                "del tercer mes.",
                "El año arranca de verdad en marzo. Germán: \"en diciembre tenemos los profes y las sedes vacías\"."]),
        ("h", "Qué quieren"),
        ("nl", ["Duplicar las altas de diciembre: de 360 a 720.",
                "Vender 1.500 pases de verano (diciembre a febrero) entre socios actuales y nuevos.",
                "Bajar las bajas de enero del 15% al 10% de los socios activos."]),
        ("h", "Cómo funcionan hoy"),
        ("bl", ["Cada sede tiene cartelería y una pantalla en recepción. Las medidas no son iguales: Germán nos pasa un relevamiento.",
                "Las redes las maneja Carolina con un community manager freelance (Juan). Publican ellos.",
                "Mandan mail y mensaje a socios desde el sistema de socios.",
                "Tienen fotos viejas de stock. Quieren profes y socios reales."]),
        ("h", "Primeras ideas (de la reunión)"),
        ("bl", ["Tomás tiró \"No esperes a marzo\": el año nuevo empieza el día que volvés a entrenar. Gustó mucho.",
                "Reels con profes y socios: entrenamientos cortos para días de calor y de vacaciones.",
                "Pase de verano como regalo de fin de año (para vos, tu pareja, un amigo) + beneficio \"traé a un amigo\".",
                "Un código por sede para medir qué sede vende más (lo pidió Germán).",
                "Una jornada de fotos en la sede Centro con gente de todas las sedes."]),
        ("h", "Ojo con"),
        ("bl", ["Autorizaciones de imagen de profes y socios: las gestionamos nosotros.",
                "El directorio aprueba todo gasto de más de 10 M. Carolina va a pelear el número, pero armemos una v1 que se pueda recortar "
                "(reels y piezas por unidad).",
                "Nada de cuerpos \"perfectos\" ni antes/después: Pulso es un gimnasio de barrio."]),
        ("h", "Próximos pasos"),
        ("nl", ["Facundo: propuesta v1 el domingo 5/10.",
                "Carolina: altas y bajas por sede 2024 (ya las mandó por WhatsApp, pasarlas a la carpeta).",
                "Germán: medidas de cartelería, vidrieras y pantallas de las seis sedes."]),
    ],
}

B15 = {  # P-25-15 · Editorial Cometa: Marcela's Word brief, before the meeting at the publisher
    "kind": "brief_docx", "client": "P8", "project": "P-25-15", "folder": "Colección Órbita",
    "file": "Brief Orbita - para Brote Sur", "when": T(2025, 9, 24, 18, 44), "author": "Marcela Ortúzar",
    "edit_hours": 6, "revision": 3, "lh": LH_COMETA, "docx_font": "Georgia",
    "title": "Colección Órbita: brief de lanzamiento",
    "subtitle": "Editorial Cometa · septiembre de 2025",
    "body": [
        ("p", "Agustina: después de la propuesta de fin de año de julio, que este año no pudimos encarar, tenemos algo más acotado y que "
              "nos importa mucho. Te lo paso antes de la reunión del martes 30."),
        ("h", "La colección"),
        ("p", "En diciembre lanzamos <b>Órbita</b>, nuestra primera colección juvenil (lectores de 13 a 17 años): cuatro novelas de "
              "autores argentinos y dos títulos más en 2026. Formato 14 × 21 cm, rústica con solapas, tirada inicial de 2.500 ejemplares "
              "por título. Llegada a librerías el miércoles 10 de diciembre."),
        ("grid", [["Título", "Autor/a", "Págs."],
                  ["La ciudad de los relojes parados", "Tamara Rivas", "224"],
                  ["Ruta 40 y otras mentiras", "Mateo Quintana", "256"],
                  ["Ocho minutos de luz", "Lara Benedetti", "192"],
                  ["El verano que inundamos la escuela", "Nahuel Correa", "208"]], [86, 50, 30]),
        ("p", "Las tapas las ilustra Sofía Garay, ilustradora de la casa; tiene las cuatro en boceto avanzado."),
        ("h", "Qué nos falta"),
        ("bl", ["La identidad de la colección: un logo de \"Órbita\" que funcione en lomo, tapa y redes.",
                "Un sistema de tapas y lomos que respete cada ilustración y las una como familia. Nos encantaría que los lomos, juntos en "
                "el estante, formen una sola imagen.",
                "Una guía para que nuestro equipo de diseño sume los títulos de 2026 sin depender de la agencia.",
                "Cómo llegar a los lectores: a los quince nadie lee lo que le recomienda un adulto. Pensamos en booktrailers y en piezas "
                "para redes, con lectores reales si se puede.",
                "Material de exhibición para la mesa de novedades de diciembre."]),
        ("h", "Objetivos"),
        ("bl", ["Que Órbita se lea como colección en la mesa de novedades.",
                "Vender 6.000 ejemplares de los cuatro títulos entre diciembre y febrero.",
                "Que los booktrailers circulen: si pasamos las 50.000 reproducciones sería un éxito."]),
        ("h", "Fechas"),
        ("grid", [["Qué", "Cuándo"],
                  ["Reunión en la editorial (Venezuela 1240)", "Martes 30/9, 15 h"],
                  ["Propuesta", "Primera semana de octubre"],
                  ["Tapas a imprenta", "Viernes 14/11 (fecha de la imprenta, no se mueve)"],
                  ["Material de librerías a imprenta", "Fines de noviembre"],
                  ["Llegada a librerías", "Miércoles 10/12"]], [100, 66]),
        ("h", "Presupuesto"),
        ("p", "Entre 8 y 9 millones + IVA para la agencia. No incluye ilustración de tapas (Sofía), corrección, ni impresión de libros y "
              "de material para librerías: eso lo compramos nosotros. Facturación 50 y 50, pago a 30 días."),
        ("h", "Equipo de Cometa"),
        ("bl", ["Marcela Ortúzar, Directora Editorial (aprueba) · marcela@editorialcometa.com.ar",
                "Joaquín Bustos, Comercial (librerías y exhibición) · jbustos@editorialcometa.com.ar",
                "Inés Cabral, Prensa y redes · icabral@editorialcometa.com.ar",
                "Sofía Garay, ilustradora · tapas"]),
    ],
    "signoff": "Marcela Ortúzar · Directora Editorial",
}


# ======================================================================= trackers (Google Sheets look, one per account owner style)
FILL = {"bs05": "B45F06", "bs06": "0B5394", "bs07": "38761D"}
EST = {"Aprobado": "D9EAD3", "Entregado": "D9EAD3", "Impreso": "D9EAD3", "Online": "D9EAD3", "En curso": "FFF2CC",
       "Cancelado": "EFEFEF"}
ENT_HEAD = ["Entregable", "Detalle", "Cant.", "Responsable", "Entregado", "Estado", "Comentario"]
ENT_W = {0: 34, 1: 44, 2: 8, 3: 18, 4: 12, 5: 11, 6: 34}


def ent(rows, subtitle, name="Entregables", header=None, widths=None, date_col=4, status_col=5):
    return {"name": name, "subtitle": subtitle, "header": header or ENT_HEAD, "rows": rows, "widths": widths or ENT_W,
            "formats": {date_col: "DD/MM/YYYY"}, "wrap": (1, len(header or ENT_HEAD) - 1), "status": (status_col, EST),
            "validation": (status_col, ["En curso", "Aprobado", "Entregado", "Impreso", "Online", "Cancelado"])}


S01 = {  # P-25-01 · Verano a sorbos (Agustina)
    "kind": "seguimiento", "client": "R1", "project": "P-25-01", "folder": "Verano 2025 bebibles",
    "file": "Seguimiento Verano a sorbos LDP", "when": T(2025, 3, 5, 15, 12), "owner": "bs06", "fill": FILL["bs06"],
    "title": "Seguimiento campaña «Verano a sorbos» – Lácteos del Plata",
    "subtitle": "P-25-01 · Campaña verano 2025, línea bebibles · Propuesta v2 aprobada el 13/01/2025 (OC-4500119415 del 16/01) · Cierre 28/02/2025 · AP",
    "hitos": [
        ("Brief de Lácteos (MKT-F-07)", "Lácteos", d(2024, 12, 4), d(2024, 12, 4), "Gabi lo mandó por mail con copia a Diego Arce."),
        ("Reunión de brief en la planta de Córdoba", "bs06", d(2024, 12, 10), d(2024, 12, 10), "Gabi y Diego Arce. Fui con Tomás."),
        ("Propuesta v1", "bs06", d(2024, 12, 20), d(2024, 12, 19), "$ 22.426.000 + IVA. Se pasa del tope del brief (20,5 M)."),
        ("Llamada con Gabi por el presupuesto", "bs06", None, d(2024, 12, 27),
         "Fotos de 2 jornadas a 1, adaptaciones de 31 a 25 h, vía pública solo Córdoba."),
        ("Propuesta v2", "bs06", d(2024, 12, 30), d(2024, 12, 31), "$ 20.300.000 + IVA. Mandada el 31 a la mañana."),
        ("Aprobación y orden de compra", "Lácteos", d(2025, 1, 8), d(2025, 1, 16),
         "Gabi aprobó la v2 por mail el 13/1. La OC-4500119415 (más de 20 M, firma Gerencia General) llegó el 16/1: Compras "
         "volvía de vacaciones."),
        ("Factura anticipo 50% (A-1292)", "bs03", d(2025, 1, 13), d(2025, 1, 14),
         "Salió el 14/1, antes que la OC. Mariela (Compras) pidió que el saldo cite el número."),
        ("Kick-off con Lácteos (videollamada)", "bs06", d(2025, 1, 15), d(2025, 1, 15),
         "Con Gabi y Diego. En la misma llamada aprobaron el calendario de 6 reels/mes del abono."),
        ("Concepto «Verano a sorbos» y KV", "bs02", d(2025, 1, 16), d(2025, 1, 17), ""),
        ("Aprobación de concepto y KV (con Legales)", "Lácteos", d(2025, 1, 20), d(2025, 1, 22),
         "Silvia Correa pidió agrandar el sello de advertencia en el KV del 200 ml."),
        ("Rodaje spot 30\" (Faro Films)", "bs13", d(2025, 1, 23), d(2025, 1, 23), "Exteriores en Costanera Norte y estudio en Palermo."),
        ("Jornada de fotos lifestyle 200 ml (Gastón Medina)", "bs08", d(2025, 1, 24), d(2025, 1, 24),
         "Packshots del 1 L: banco de imágenes de Lácteos."),
        ("Kit kiosco: artes finales a la imprenta de Lácteos", "bs09", d(2025, 1, 24), d(2025, 1, 27),
         "Afiche y cartel de heladera + adaptación a stopper y exhibidor."),
        ("Vía pública Córdoba: 4 piezas", "bs09", d(2025, 1, 29), d(2025, 1, 29), "Medidas del plan de Compras."),
        ("Spot y cortes 15\"/6\" aprobados", "Lácteos", d(2025, 1, 30), d(2025, 1, 31), "Diego pidió el cierre con los tres sabores."),
        ("Salida al aire", "Lácteos", d(2025, 2, 3), d(2025, 2, 3), "TV regional Córdoba y digital (central de medios de Lácteos)."),
        ("Reels «Momentos a sorbos» 1 y 2", "bs13", d(2025, 2, 3), d(2025, 2, 5), ""),
        ("Piezas estáticas para redes (12)", "bs10", d(2025, 2, 7), d(2025, 2, 7), ""),
        ("Piezas para el stand de sampling (Carlos Paz y Rosario)", "bs10", d(2025, 2, 7), d(2025, 2, 6),
         "Las produce la agencia de BTL de Lácteos. Salen de las horas de adaptaciones."),
        ("Reels 3 y 4", "bs13", d(2025, 2, 14), d(2025, 2, 18), "Cambio de música del reel 4 por derechos (pedido de Legales)."),
        ("Adaptaciones (25 h)", "bs10", d(2025, 2, 21), d(2025, 2, 26), "Usamos 24 h."),
        ("Entrega final de originales", "bs06", d(2025, 2, 28), d(2025, 2, 28), "Carpeta compartida: abiertos, spot y cortes en todos los formatos."),
        ("Factura saldo 50% (A-1301)", "bs03", d(2025, 2, 28), d(2025, 3, 5), "Compras pidió fecha de marzo: febrero ya estaba cerrado."),
    ],
    "notes": [("H10", "Agustina: la OC tiene que ir en las dos facturas, si no Compras las rechaza.")],
    "entregables": ent([
        ["Concepto y key visual «Verano a sorbos»", "Idea, KV, manifiesto y guía de aplicación", 1, "Tomás Ledesma", d(2025, 1, 17), "Aprobado", ""],
        ["Spot 30\"", "Guion, rodaje (1 jornada), post y música original", 1, "Nicolás Herrera", d(2025, 1, 31), "Aprobado", "Faro Films"],
        ["Cortes 15\" y 6\"", "16:9 TV y digital; 9:16 y 1:1 redes", 2, "Nicolás Herrera", d(2025, 1, 31), "Aprobado", ""],
        ["Fotos lifestyle 200 ml", "1 jornada; 64 fotos editadas", 1, "Rocío Benítez", d(2025, 1, 29), "Aprobado", "Gastón Medina"],
        ["Reels «Momentos a sorbos»", "Pileta, oficina, bici, río", 4, "Nicolás Herrera", d(2025, 2, 18), "Aprobado", ""],
        ["Piezas estáticas redes", "1080×1350 y 1080×1920", 12, "Camila Ortiz", d(2025, 2, 7), "Aprobado", ""],
        ["Vía pública Córdoba", "Pantallas y carteles", 4, "Ignacio Vera", d(2025, 1, 29), "Aprobado", ""],
        ["PDV kiosco", "Afiche 50×70 y cartel de heladera (originales)", 2, "Ignacio Vera", d(2025, 1, 27), "Aprobado", "Imprime Lácteos"],
        ["Adaptaciones vía pública y PDV", "Stopper, exhibidor, stand de sampling", "25 h", "Camila Ortiz", d(2025, 2, 26), "Aprobado", "Usadas 24 h"],
        ["Archivos finales", "Originales abiertos, versiones para imprenta y digitales", 1, "Agustina Paz", d(2025, 2, 28), "Entregado", ""],
    ], "Propuesta v2 del 31/12/2024: 18 piezas estáticas (12 redes, 4 vía pública, 2 PDV)."),
    "costos": {"notas": {"S11": "Banners de la home y de la sección Bebibles de la web de Lácteos (sale de adaptaciones)",
                         "S17": "Catering del rodaje del 23/1 (factura de febrero)", "S18": "Luces y cámara, jornada de fotos del 24/1",
                         "S12": "Jornada lifestyle 200 ml, 24/1", "S15": "Producción del spot: equipo técnico, rodaje y post",
                         "S03": "Motion de los 4 reels y supers del spot"}},
}

S02 = {  # P-25-02 · Vendimia Cuesta Alta (Agustina)
    "kind": "seguimiento", "client": "R2", "project": "P-25-02", "folder": "Vendimia 2025",
    "file": "Seguimiento Vendimia 25 Cuesta Alta", "when": T(2025, 4, 2, 10, 31), "owner": "bs06", "fill": FILL["bs06"],
    "title": "Seguimiento Vendimia 2025 «Subí a la cosecha» – Bodega Cuesta Alta",
    "subtitle": "P-25-02 · Propuesta v2 aprobada por mail el 20/02/2025 · Campaña hasta el 31/03/2025 · AP",
    "hitos": [
        ("Brief de Ramiro (Word)", "Cuesta Alta", d(2025, 1, 13), d(2025, 1, 13), ""),
        ("Videollamada de arranque (Ramiro y Elena)", "bs06", d(2025, 1, 16), d(2025, 1, 16), "Con Rocío. Primera vez que trabajan con agencia."),
        ("Propuesta v1", "bs06", d(2025, 1, 24), d(2025, 1, 21), "$ 18.350.000 + IVA."),
        ("Directorio de la bodega", "Cuesta Alta", d(2025, 1, 28), d(2025, 1, 28), "Les pareció alta. Ramiro pide bajar."),
        ("Llamada con Ramiro: ajuste de alcance", "bs06", None, d(2025, 2, 3), "Reels de 6 a 4, piezas de 20 a 14, vinotecas solo de Mendoza."),
        ("Propuesta v2", "bs06", d(2025, 2, 5), d(2025, 2, 5), "$ 16.800.000 + IVA."),
        ("Aprobación por mail", "Cuesta Alta", d(2025, 2, 14), d(2025, 2, 20),
         "Ramiro aprueba y pide pasar a abono de redes desde abril. Se corre todo una semana."),
        ("Factura anticipo 50% (A-1298)", "bs03", d(2025, 2, 20), d(2025, 2, 21), ""),
        ("Concepto «Subí a la cosecha» y KV", "bs02", d(2025, 2, 21), d(2025, 2, 24), ""),
        ("Aprobación de concepto", "Cuesta Alta", d(2025, 2, 25), d(2025, 2, 26), ""),
        ("Jornadas en Perdriel: fotos (Gastón Medina) y reels (Faro Films)", "bs08", d(2025, 2, 27), d(2025, 2, 27),
         "27 y 28/2, con la cosecha para el rosado. Elena consiguió las autorizaciones de los cosechadores."),
        ("Landing de Vendimia con reservas", "bs09", d(2025, 3, 3), d(2025, 3, 6), "La bodega definió las tarifas de los almuerzos de cosecha el 5/3."),
        ("Reunión de seguimiento (videollamada)", "bs06", d(2025, 3, 5), d(2025, 3, 5), "Ramiro pide sumar pauta en Mendoza. Se cotiza aparte."),
        ("Cotización de pauta en Mendoza", "bs14", None, d(2025, 3, 7),
         "ARS 1.500.000 + fee 10%. No avanzó: con la landing ya estaban llenando la semana."),
        ("Reels «Manos de cosecha» 1 y 2", "bs13", d(2025, 3, 7), d(2025, 3, 7), "Don Ernesto (22 cosechas) y las chicas del cuartel 4."),
        ("Material para la bodega (cartelería, carta de degustación, etiqueta collar)", "bs09", d(2025, 3, 7), d(2025, 3, 10),
         "Imprime la bodega en Mendoza."),
        ("Packshots en estudio de las tres líneas", "bs08", None, d(2025, 3, 12),
         "No estaba previsto: las botellas con etiqueta 2024 no llegaron a Perdriel a tiempo. Estudio en Palermo."),
        ("Piezas para vinotecas de Mendoza", "bs10", d(2025, 3, 10), d(2025, 3, 12), "Lista de Javier Suárez: 18 vinotecas."),
        ("Reels 3 y 4", "bs13", d(2025, 3, 21), d(2025, 3, 24), ""),
        ("Cierre de campaña y banco de fotos editadas", "bs06", d(2025, 3, 31), d(2025, 3, 31), "212 fotos editadas en la carpeta compartida."),
        ("Factura saldo 50% (A-1309)", "bs03", d(2025, 3, 31), d(2025, 4, 1), ""),
    ],
    "entregables": ent([
        ["Concepto y KV «Subí a la cosecha»", "Idea, KV, manifiesto y guía de aplicación", 1, "Tomás Ledesma", d(2025, 2, 24), "Aprobado", ""],
        ["Fotos en Perdriel", "Cosecha, equipo, productos y enoturismo", "2 jorn.", "Rocío Benítez", d(2025, 3, 4), "Aprobado",
         "212 fotos editadas + packshots"],
        ["Reels «Manos de cosecha»", "Guion, edición y subtítulos", 4, "Nicolás Herrera", d(2025, 3, 24), "Aprobado", ""],
        ["Piezas estáticas", "8 redes, 4 vinotecas de Mendoza, 2 bodega", 14, "Camila Ortiz", d(2025, 3, 12), "Aprobado", ""],
        ["Landing de Vendimia con reservas", "Turnos de degustación y almuerzos de cosecha", 1, "Ignacio Vera", d(2025, 3, 6), "Online", ""],
        ["Material para la bodega", "Cartelería de galería, carta de degustación, etiqueta collar", "24 h", "Ignacio Vera", d(2025, 3, 10),
         "Aprobado", "Imprime la bodega"],
        ["Archivos finales y banco de fotos", "Originales abiertos", 1, "Agustina Paz", d(2025, 3, 31), "Entregado", ""],
    ], "Propuesta v2 del 05/02/2025."),
    "costos": {"notas": {"S12": "2 jornadas en Perdriel (27 y 28/2), con viáticos",
                         "S17": "Catering de la jornada de packshots en estudio (Palermo, 12/3)",
                         "S18": "Luces para packshots en estudio, 12/3",
                         "S15": "Cámara y edición de los 4 reels (rodaje en Perdriel 27-28/2)",
                         "S08": "Textos de la landing, carta de degustación y piezas"}},
}

S03 = {  # P-25-03 · Packaging OTC Andina (Julieta)
    "kind": "seguimiento", "client": "P1", "project": "P-25-03", "folder": "Packaging OTC 2025",
    "file": "Seguimiento packaging OTC Andina", "when": T(2025, 6, 17, 12, 4), "owner": "bs05", "fill": FILL["bs05"],
    "title": "SEGUIMIENTO · REDISEÑO DE PACKAGING LÍNEA OTC · ANDINA FARMA",
    "subtitle": "Proyecto P-25-03 · Propuesta v3 aceptada el 10/03/2025 (OC 4100-2025-0187) · Entrega comprometida: 13/06/2025 · "
                "Cuenta: Julieta Sosa",
    "hitos": [
        ("Brief de Andina (FOR-MKT-012, rev. 2)", "Andina Farma", d(2025, 2, 4), d(2025, 2, 4), ""),
        ("Reunión en planta Munro con Asuntos Regulatorios", "bs05", d(2025, 2, 11), d(2025, 2, 11),
         "Silvina Roldán y Graciela Ottone. Fui con Rocío. Nos dieron los planos de troquel de 9 estuches."),
        ("Propuesta v1 (14 SKU)", "bs05", d(2025, 2, 19), d(2025, 2, 19), "$ 29.418.000 + IVA."),
        ("Reunión con Silvina: se discontinúa Andivit C", "bs05", None, d(2025, 2, 21), ""),
        ("Propuesta v2 (13 SKU)", "bs05", d(2025, 2, 25), d(2025, 2, 25), "$ 27.833.000 + IVA."),
        ("Compras define el alcance de la primera etapa", "Andina Farma", None, d(2025, 2, 28),
         "Sueñandi y Andiflex Spray pasan al segundo semestre. Hernán Sciarra pide v3 con guía de aplicación."),
        ("Propuesta v3 (11 SKU)", "bs05", d(2025, 3, 3), d(2025, 3, 3), "$ 25.200.000 + IVA. Salió el lunes de Carnaval."),
        ("Aprobación y orden de compra", "Andina Farma", d(2025, 3, 7), d(2025, 3, 10), "OC 4100-2025-0187."),
        ("Factura anticipo 50% (A-1305)", "bs03", d(2025, 3, 10), d(2025, 3, 11), "Con número de OC."),
        ("Textos de rótulo y prospectos aprobados (Regulatorios)", "Andina Farma", d(2025, 3, 14), d(2025, 3, 21),
         "9 SKU el 18/3; Toscalm y Alergandi el 21/3."),
        ("Tres rutas sobre productos testigo", "bs08", d(2025, 3, 28), d(2025, 3, 28), "Andigesic 500, Gastrandi y Andigrip Día."),
        ("Presentación de rutas en Munro", "bs05", d(2025, 4, 1), d(2025, 4, 1), "Con Tomás y Rocío."),
        ("Elección de ruta (B, «Código por necesidad»)", "Andina Farma", d(2025, 4, 4), d(2025, 4, 9),
         "Silvina la probó con el mostrador de dos farmacias de Munro."),
        ("Video para la convención de ventas (pedido de Silvina)", "bs13", None, d(2025, 6, 3),
         "Pedido el 15/4. 3D de los packs (Marcos Cabrera), locución (Emiliano Toledo) y rodaje en una farmacia de Munro el "
         "27/5 (Faro). Sin cargo: lo aprobó Valeria."),
        ("Sistema gráfico y código de color por necesidad", "bs08", d(2025, 4, 16), d(2025, 4, 22), "Semana Santa en el medio."),
        ("Artes finales tanda 1 (Andigesic, Gastrandi, Andigrip)", "bs09", d(2025, 5, 2), d(2025, 5, 6), "8 SKU."),
        ("Revisión de Regulatorios y Calidad, tanda 1", "Andina Farma", d(2025, 5, 9), d(2025, 5, 14),
         "Andigrip Noche: más grande la leyenda de somnolencia (aprobado el 21/5)."),
        ("Artes finales tanda 2 (Toscalm, Alergandi, Andiflex Gel)", "bs09", d(2025, 5, 16), d(2025, 5, 20), ""),
        ("Pruebas de color en la imprenta de estuches de Andina", "bs08", d(2025, 5, 22), d(2025, 5, 22),
         "Rocío en máquina con los 3 testigo. Primeros estuches a imprenta antes del 30/5, como pedía el brief."),
        ("Maquetas impresas de los 11 estuches (Gráfica Belgrano)", "bs08", d(2025, 5, 30), d(2025, 6, 4), "Llegaron justo para la convención."),
        ("Convención de ventas OTC: presentación de la línea", "Andina Farma", d(2025, 6, 5), d(2025, 6, 5), ""),
        ("Guía de aplicación para la segunda etapa", "bs08", d(2025, 6, 6), d(2025, 6, 11), "32 páginas."),
        ("Entrega final y acta de conformidad", "bs05", d(2025, 6, 13), d(2025, 6, 13), "Acta firmada por Silvina en Munro."),
        ("Factura saldo 50% (A-1330)", "bs03", d(2025, 6, 13), d(2025, 6, 17),
         "Andina pide en la factura el número de OC y el de recepción: llegó el 16/6."),
    ],
    "notes": [("H18", "Julieta: Valeria OK para absorberlo. Hay segunda etapa (Sueñandi y Andiflex Spray) en el segundo semestre.")],
    "entregables": ent([
        ["Andigesic 500", "Comprimidos x 10 / x 20", "Dolor · rojo", "2 estuches", 1, d(2025, 5, 6), d(2025, 5, 14), "Aprobado"],
        ["Andigesic Forte", "Comprimidos x 10", "Dolor · rojo", "Estuche", 1, d(2025, 5, 6), d(2025, 5, 14), "Aprobado"],
        ["Andigesic Junior", "Suspensión 90 ml", "Dolor · rojo claro", "Estuche, etiqueta y vasito", 1, d(2025, 5, 6), d(2025, 5, 16), "Aprobado"],
        ["Gastrandi", "Comprimidos masticables x 12", "Estómago · verde", "Estuche", 1, d(2025, 5, 6), d(2025, 5, 14), "Aprobado"],
        ["Gastrandi Plus", "Suspensión 200 ml", "Estómago · verde", "Estuche y etiqueta", 1, d(2025, 5, 6), d(2025, 5, 14), "Aprobado"],
        ["Andigrip Día", "Cápsulas x 10", "Gripe · naranja", "Estuche", 1, d(2025, 5, 6), d(2025, 5, 14), "Aprobado"],
        ["Andigrip Noche", "Cápsulas x 10", "Gripe · azul noche", "Estuche", 1, d(2025, 5, 6), d(2025, 5, 21), "Aprobado"],
        ["Andigrip Caliente", "Sobres x 5", "Gripe · naranja", "Estuche y sobre", 1, d(2025, 5, 6), d(2025, 5, 14), "Aprobado"],
        ["Toscalm", "Jarabe 120 ml", "Tos · violeta", "Estuche y etiqueta", 2, d(2025, 5, 20), d(2025, 5, 28), "Aprobado"],
        ["Alergandi", "Comprimidos x 10", "Alergia · celeste", "Estuche", 2, d(2025, 5, 20), d(2025, 5, 28), "Aprobado"],
        ["Andiflex Gel", "Gel 60 g", "Golpes y dolor muscular · amarillo", "Estuche y pomo", 2, d(2025, 5, 20), d(2025, 6, 6), "Aprobado"],
    ], "11 SKU de la primera etapa (propuesta v3). Sueñandi y Andiflex Spray: segunda etapa. Andivit C: discontinuado.", name="SKU",
        header=["Producto", "Presentación", "Necesidad · color", "Piezas", "Tanda", "Arte final", "OK Regulatorios", "Estado"],
        widths={0: 20, 1: 26, 2: 28, 3: 24, 4: 7, 5: 12, 6: 15, 7: 11}, date_col=5, status_col=7),
    "costos": {"notas": {"S14": "Animación 3D de los packs: video de la convención y e-commerce (mockups 3D)",
                         "S06": "Locución del video de la convención",
                         "S08": "Textos de beneficios por producto para la farmacia online",
                         "S02": "Íconos de necesidad (6) e ilustración de Andigesic Junior (sin personajes)",
                         "S17": "Catering del rodaje en farmacia de Munro, 27/5", "S18": "Equipos del rodaje del 27/5",
                         "S15": "Video de la convención (rodaje 27/5 y post). Sin cargo para Andina",
                         "S16": "Maquetas impresas de los 11 estuches + pruebas de los 3 testigo (presup. 7512)"}},
}
S03["entregables"]["formats"] = {5: "DD/MM/YYYY", 6: "DD/MM/YYYY"}

S04 = {  # P-25-04 · Rebranding Alameda (Julieta)
    "kind": "seguimiento", "client": "P2", "project": "P-25-04", "folder": "Rebranding Alameda 2025",
    "file": "Seguimiento rebranding Alameda", "when": T(2025, 7, 11, 11, 48), "owner": "bs05", "fill": FILL["bs05"],
    "title": "SEGUIMIENTO · REBRANDING INTEGRAL · HOTEL ALAMEDA",
    "subtitle": "Proyecto P-25-04 · Propuesta v2 aceptada el 02/04/2025 · Entrega comprometida: 10/07/2025 (antes de vacaciones de "
                "invierno) · Cuenta: Julieta Sosa",
    "hitos": [
        ("Brief de Pilar (Word)", "Hotel Alameda", d(2025, 2, 19), d(2025, 2, 19), "Lo mandó a la noche, después de hablar por teléfono."),
        ("Reunión en el hotel (Pilar y Esteban)", "bs05", d(2025, 2, 27), d(2025, 2, 27), "Fui con Rocío. Almuerzo en el patio de los naranjos."),
        ("Propuesta v1", "bs05", d(2025, 3, 10), d(2025, 3, 9), "$ 24.880.000 + IVA. Tres rutas de logo, como pidió Esteban."),
        ("Videollamada con Pilar y Esteban", "bs05", None, d(2025, 3, 18),
         "Señalética de 48 a 32 h (solo placa nueva en el cartel de bandera), videos de 3 a 2, sitio de 8 a 6 secciones "
         "(Eventos y Blog más adelante)."),
        ("Propuesta v2", "bs05", d(2025, 3, 21), d(2025, 3, 21), "$ 22.400.000 + IVA."),
        ("Aprobación por mail de Pilar", "Hotel Alameda", d(2025, 3, 27), d(2025, 4, 2), "Esperaban la firma de Esteban."),
        ("Factura anticipo 50% (A-1313)", "bs03", d(2025, 4, 2), d(2025, 4, 3), ""),
        ("Viaje de relevamiento a Salta (Rocío y Julieta)", "bs05", d(2025, 4, 9), d(2025, 4, 10),
         "Dos días (10 y 11/4). Pasajes a cargo del hotel; alojamiento en el Alameda."),
        ("Presentación de tres rutas de identidad (videollamada)", "bs08", d(2025, 4, 24), d(2025, 4, 29), ""),
        ("Ruta elegida: ruta 2 «Patio»", "Hotel Alameda", d(2025, 5, 2), d(2025, 5, 6),
         "Esteban pidió sumar a la paleta el verde de la puerta original de la casona."),
        ("Video «La casona» (edición Leandro Navarro)", "bs13", d(2025, 5, 16), d(2025, 5, 16),
         "Con el material de la remodelación que filmó el hotel en 2024."),
        ("Manual de marca", "bs08", d(2025, 5, 23), d(2025, 5, 27), "48 páginas."),
        ("Papelería y kit de habitación: artes finales", "bs09", d(2025, 6, 6), d(2025, 6, 6), ""),
        ("Señalética: planos y artes para el herrero y el carpintero", "bs09", d(2025, 6, 6), d(2025, 6, 10),
         "Placa nueva sobre la estructura del cartel de bandera (ya aprobada por Patrimonio)."),
        ("Sitio: diseño de las 6 secciones ES/EN (Emiliano Fernández)", "bs05", d(2025, 6, 20), d(2025, 6, 23),
         "Inicio, Habitaciones (5 categorías), La casona, Desayuno, Salta y Contacto."),
        ("Jornada de fotos y video en el hotel (Faro Films)", "bs13", d(2025, 6, 24), d(2025, 6, 24),
         "Habitaciones, patios, desayuno y la ciudad desde la terraza."),
        ("Impresión de la tirada inicial (Gráfica Belgrano) y envío a Salta", "bs05", d(2025, 7, 1), d(2025, 7, 4),
         "Llegó al hotel el 4/7 por expreso. Mónica controló cantidades."),
        ("Video «Un día en el Alameda»", "bs13", d(2025, 7, 4), d(2025, 7, 7), ""),
        ("Integración del motor de reservas y carga de tarifas", "bs05", d(2025, 7, 4), d(2025, 7, 8),
         "El motor es abono del hotel; Emiliano lo integró con el soporte del proveedor. Capacitación a Mónica el 8/7."),
        ("Sitio online", "bs05", d(2025, 7, 10), d(2025, 7, 10), ""),
        ("Entrega final y acta de conformidad", "bs05", d(2025, 7, 10), d(2025, 7, 10), "Acta firmada por Pilar en el hotel, escaneada."),
        ("Factura saldo 50% (A-1338)", "bs03", d(2025, 7, 10), d(2025, 7, 11), ""),
    ],
    "entregables": ent([
        ["Identidad visual", "Logotipo, paleta, tipografías y patrones", None, "Rocío Benítez", d(2025, 5, 6), "Aprobado", "Ruta 2 «Patio»"],
        ["Manual de marca", "48 páginas, PDF", None, "Rocío Benítez", d(2025, 5, 27), "Aprobado", ""],
        ["Señalética exterior", "Placa del cartel de bandera y placa de acceso", None, "Ignacio Vera", d(2025, 6, 10), "Aprobado", "Fabrica el hotel"],
        ["Señalética interior", "Recepción, circulaciones, patios, numeración de 18 habitaciones", None, "Ignacio Vera", d(2025, 6, 10),
         "Aprobado", "Fabrica el hotel"],
        ["Tarjetas personales", "6 nombres × 200", 1200, "Ignacio Vera", d(2025, 7, 4), "Impreso", ""],
        ["Hoja membretada", "A4", 1000, "Ignacio Vera", d(2025, 7, 4), "Impreso", ""],
        ["Sobre", "Americano con ventana", 500, "Ignacio Vera", d(2025, 7, 4), "Impreso", ""],
        ["Factura y voucher", "Diseño para el sistema del hotel; voucher en talonario", 500, "Ignacio Vera", d(2025, 7, 4), "Impreso",
         "La factura sale del sistema; se imprime el voucher"],
        ["Tarjeta llave", "Tarjeta y porta-tarjeta", 300, "Camila Ortiz", d(2025, 7, 4), "Impreso", ""],
        ["Menú de desayuno", "Bilingüe, laminado", 60, "Camila Ortiz", d(2025, 7, 4), "Impreso", ""],
        ["Carta de bienvenida", "Bilingüe", 300, "Camila Ortiz", d(2025, 7, 4), "Impreso", ""],
        ["Etiquetas de amenities", "Shampoo, acondicionador, jabón y crema", 2000, "Camila Ortiz", d(2025, 7, 4), "Impreso", ""],
        ["Cartel de no molestar", "Doble faz", 40, "Camila Ortiz", d(2025, 7, 4), "Impreso", ""],
        ["Fotos", "Jornada del 24/6", 96, "Nicolás Herrera", d(2025, 6, 30), "Entregado", "Editadas"],
        ["Videos", "«La casona» y «Un día en el Alameda»", 2, "Nicolás Herrera", d(2025, 7, 7), "Aprobado", ""],
        ["Sitio ES/EN con motor de reservas", "6 secciones", None, "Julieta Sosa", d(2025, 7, 10), "Online", ""],
    ], "Propuesta v2 del 21/03/2025. Tirada inicial impresa por Gráfica Belgrano y enviada a Salta.", name="Piezas",
        header=["Pieza", "Detalle", "Cant. / tirada", "Responsable", "Entregado", "Estado", "Comentario"]),
    "costos": {"notas": {"S10": "Video «La casona» con material de la remodelación que tenía el hotel",
                         "S15": "Jornada de fotos y video del 24/6 + edición de «Un día en el Alameda»",
                         "S18": "Equipos de la jornada del 24/6",
                         "S11": "Diseño y armado del sitio ES/EN + integración del motor de reservas",
                         "S16": "Tirada inicial de papelería y kit de habitación (presup. 7559), con envío a Salta"}},
}
S04["entregables"]["formats"] = {2: "#,##0", 4: "DD/MM/YYYY"}

S07 = {  # P-25-07 · Ribera Norte torre 2 (Facundo)
    "kind": "seguimiento", "client": "R3", "project": "P-25-07", "folder": "Lanzamiento Ribera Norte T2",
    "file": "SEGUIMIENTO RIBERA NORTE T2", "when": T(2025, 9, 2, 17, 40), "owner": "bs07", "fill": FILL["bs07"],
    "title": "RIBERA NORTE · TORRE 2 · LANZAMIENTO",
    "subtitle": "P-25-07 · Grupo Ribera · aprobado 05/06/2025 · preventa propietarios 14/07 · lanzamiento abierto 04/08 · cierre 29/08 · "
                "FR",
    "hitos": [
        ("Brief de Ribera (COM-BR-2025-04)", "Grupo Ribera", d(2025, 4, 29), d(2025, 4, 29), ""),
        ("Reunión de brief en el showroom de Ribera Norte", "bs07", d(2025, 5, 6), d(2025, 5, 6), "Lorena Báez y Martín Ocampo. Fui con Tomás."),
        ("Propuesta v1", "bs07", d(2025, 5, 16), d(2025, 5, 16), "$ 33.514.000 + IVA."),
        ("Llamada con Lorena y Martín: ajuste", "bs07", None, d(2025, 5, 22),
         "Renders de 10 a 8, reels de 4 a 3, piezas de 24 a 18, folleto solo digital."),
        ("Propuesta v2", "bs07", d(2025, 5, 26), d(2025, 5, 26), "$ 30.800.000 + IVA."),
        ("Aprobación y orden de compra", "Grupo Ribera", d(2025, 6, 6), d(2025, 6, 7),
         "Lorena aprobó la v2 el 5/6. La OC 2025-00157 de Administración llegó por mail el sábado 7/6."),
        ("Factura anticipo 50% (A-1328)", "bs03", d(2025, 6, 6), d(2025, 6, 6), "Salió el viernes 6/6, sin número de OC."),
        ("Kick-off en Nordelta", "bs07", d(2025, 6, 10), d(2025, 6, 10), ""),
        ("Brief y encuadres de los 8 renders a Estudio Vértice 3D", "bs08", d(2025, 6, 13), d(2025, 6, 16),
         "Los contrata y los paga Ribera directo ($ 480.000 + IVA c/u). No pasan por nuestra facturación ni por costos."),
        ("Identidad Ribera Norte: presentación de rutas", "bs08", d(2025, 6, 20), d(2025, 6, 20), ""),
        ("Identidad aprobada", "Grupo Ribera", d(2025, 6, 25), d(2025, 6, 30), "Martín pidió sumar el muelle al isotipo."),
        ("Jornada de dron (pisos 5, 9 y 13)", "bs08", d(2025, 6, 26), d(2025, 7, 3),
         "Viento el 26/6. Piloto con habilitación ANAC, subcontratado por Gastón Medina."),
        ("Concepto de lanzamiento y KV", "bs02", d(2025, 7, 4), d(2025, 7, 4), ""),
        ("Revisión y aprobación de renders (2 tandas)", "bs08", d(2025, 7, 11), d(2025, 7, 18),
         "Tanda 1 el 4/7, tanda 2 el 16/7. El living del piso 9 llevó 3 rondas."),
        ("Mailing 1 a propietarios de la torre 1: invitación a la preventa", "bs11", d(2025, 7, 14), d(2025, 7, 14), ""),
        ("Landing con formulario al CRM", "bs07", d(2025, 7, 14), d(2025, 7, 21),
         "El proveedor del CRM de Ribera terminó la integración el 21/7; hasta ahí el formulario llegaba por mail."),
        ("Gráfica de obra: cartel frontal y vallado", "bs09", d(2025, 7, 18), d(2025, 7, 23), "Imprime y coloca el proveedor de obra de Ribera."),
        ("Mailing 2: recordatorio", "bs11", d(2025, 7, 28), d(2025, 7, 28), ""),
        ("Folleto de venta digital", "bs09", d(2025, 7, 25), d(2025, 7, 29), ""),
        ("Rodaje de reels en el showroom y el muelle (Faro Films)", "bs13", d(2025, 7, 29), d(2025, 7, 29), ""),
        ("Reels de lanzamiento (3)", "bs13", d(2025, 8, 1), d(2025, 8, 1), "Edición de Faro."),
        ("Lanzamiento abierto con pauta (plan M-01)", "bs14", d(2025, 8, 4), d(2025, 8, 4),
         "Meta y Google, agosto: ARS 4.200.000. Refacturada el 2/9 con el fee (A-1356)."),
        ("Mailing 3: programa de referidos", "bs11", d(2025, 8, 18), d(2025, 8, 18), ""),
        ("Cierre y archivos finales", "bs07", d(2025, 8, 29), d(2025, 8, 29), ""),
        ("Factura saldo 50% (A-1351)", "bs03", d(2025, 8, 29), d(2025, 9, 1), "Se emitió el lunes."),
    ],
    "entregables": ent([
        ["Identidad Ribera Norte", "Marca y manual breve (obra, sala de ventas, comunicación)", 1, "Rocío Benítez", d(2025, 6, 30), "Aprobado", ""],
        ["Concepto y KV", "", 1, "Tomás Ledesma", d(2025, 7, 4), "Aprobado", ""],
        ["Renders: brief, encuadres y revisión", "Producción de Estudio Vértice 3D (paga Ribera)", 8, "Rocío Benítez", d(2025, 7, 18), "Aprobado",
         "Ver pestaña Renders"],
        ["Fotos con dron", "Vistas reales desde pisos 5, 9 y 13", "1 jorn.", "Rocío Benítez", d(2025, 7, 8), "Aprobado", "Gastón Medina"],
        ["Landing con formulario al CRM", "", 1, "Facundo Romero", d(2025, 7, 21), "Online", ""],
        ["Reels de lanzamiento", "Showroom, muelle de kayaks, vistas", 3, "Nicolás Herrera", d(2025, 8, 1), "Aprobado", ""],
        ["Piezas estáticas", "Redes, pauta y propietarios", 18, "Camila Ortiz", d(2025, 8, 8), "Aprobado", ""],
        ["Gráfica de obra", "Cartel frontal y vallado perimetral", 1, "Ignacio Vera", d(2025, 7, 23), "Aprobado", "Imprime Ribera"],
        ["Mailing a propietarios de la torre 1", "Invitación, recordatorio, referidos", 3, "Santiago Aguirre", d(2025, 8, 18), "Entregado", ""],
        ["Folleto de venta digital", "PDF interactivo, 16 págs.", 1, "Ignacio Vera", d(2025, 7, 29), "Aprobado", ""],
        ["Archivos finales", "", 1, "Facundo Romero", d(2025, 8, 29), "Entregado", ""],
    ], "Propuesta v2 del 26/05/2025."),
    "tabs": [{"name": "Renders", "title": "RENDERS · los contrata y paga Grupo Ribera a Estudio Vértice 3D · nosotros: brief, encuadres y revisión",
              "header": ["N°", "Render", "Encuadre", "Entrega Vértice", "Rondas", "Aprobado", "Uso"],
              "rows": [[1, "Fachada desde el río al atardecer", "Desde el muelle, 35 mm", d(2025, 7, 4), 2, d(2025, 7, 11), "KV, landing, cartel de obra"],
                       [2, "Acceso y hall", "Peatonal, eje del acceso", d(2025, 7, 4), 2, d(2025, 7, 11), "Folleto"],
                       [3, "Living 2 ambientes, piso 9", "Hacia el balcón y el río", d(2025, 7, 4), 3, d(2025, 7, 16), "Landing, pauta"],
                       [4, "Dormitorio 3 ambientes", "Desde la puerta", d(2025, 7, 4), 1, d(2025, 7, 9), "Folleto"],
                       [5, "Pileta climatizada y solárium", "Terraza, vista al río", d(2025, 7, 16), 2, d(2025, 7, 18), "Landing, reels"],
                       [6, "Cowork piso 1", "Diagonal hacia el ventanal", d(2025, 7, 16), 1, d(2025, 7, 18), "Mailing, folleto"],
                       [7, "Muelle de kayaks y guardería náutica", "Desde el agua", d(2025, 7, 16), 2, d(2025, 7, 18), "Pauta, reels"],
                       [8, "Terraza 3 ambientes piso 14", "Atardecer, hacia el delta", d(2025, 7, 16), 1, d(2025, 7, 18), "Mailing propietarios"]],
              "widths": {0: 5, 1: 34, 2: 28, 3: 14, 4: 8, 5: 12, 6: 28}, "formats": {3: "DD/MM/YYYY", 5: "DD/MM/YYYY"}, "wrap": (1, 6)}],
    "costos": {"notas": {"S12": "Jornada de dron (3/7, piloto ANAC) y fotos de la sala de ventas",
                         "S10": "Edición del video de vistas del dron para la landing y el teaser de preventa",
                         "S17": "Catering del rodaje del 29/7", "S18": "Equipos del rodaje del 29/7",
                         "S15": "Rodaje y edición de los 3 reels (showroom y muelle)",
                         "S11": "UX/UI de la landing y formulario al CRM"}},
}

S09 = {  # P-25-09 · Sin lactosa (Agustina)
    "kind": "seguimiento", "client": "R1", "project": "P-25-09", "folder": "Lanzamiento Sin Lactosa 2025",
    "file": "Seguimiento Sin Lactosa - Volvé a la leche", "when": T(2025, 10, 3, 16, 22), "owner": "bs06", "fill": FILL["bs06"],
    "title": "Seguimiento lanzamiento «Volvé a la leche» – Del Plata Sin Lactosa",
    "subtitle": "P-25-09 · Propuesta v2 aprobada el 01/08/2025 · Lanzamiento 01/09 · Cierre 30/09/2025 · Pauta M-02 · AP",
    "hitos": [
        ("Brief de Lácteos (MKT-2025-019, rev. 1)", "Lácteos", d(2025, 7, 2), d(2025, 7, 2), "Lo mandó Natalia Prieto."),
        ("Reunión de brief en la planta de Córdoba", "bs06", d(2025, 7, 8), d(2025, 7, 8),
         "Gabi y Natalia. Fui con Tomás. Presentaron el estudio de mayo (600 casos)."),
        ("Propuesta v1", "bs06", d(2025, 7, 21), d(2025, 7, 20), "$ 29.455.000 + IVA. Mandada el domingo a la noche."),
        ("Llamada con Gabi y Natalia: ajuste", "bs06", None, d(2025, 7, 24),
         "El reel con nutricionista lo hace prensa de Lácteos; el kit para consultorios pasa a octubre; islas solo en 80 súper de "
         "Córdoba y Rosario."),
        ("Propuesta v2", "bs06", d(2025, 7, 26), d(2025, 7, 26), "$ 26.600.000 + IVA."),
        ("Aprobación y OC (Gerencia General)", "Lácteos", d(2025, 8, 1), d(2025, 8, 4),
         "Gabi aprobó el viernes 1/8. La OC-4500120791 tiene fecha domingo 3/8 y llegó el lunes 4/8."),
        ("Factura anticipo 50% (A-1346)", "bs03", d(2025, 8, 1), d(2025, 8, 4), ""),
        ("Kick-off y plan de medios (M-02)", "bs06", d(2025, 8, 4), d(2025, 8, 4),
         "Florencia presentó el plan: ARS 6.000.000 en Meta y Google del 25/8 al 30/9."),
        ("Concepto «Volvé a la leche» y KV", "bs02", d(2025, 8, 6), d(2025, 8, 7), ""),
        ("Validación de Calidad y Legales", "Lácteos", d(2025, 8, 11), d(2025, 8, 13),
         "Paula Ferreyra: nada de «0% lactosa», el claim es «Sin lactosa»."),
        ("Rodaje spot 30\" (Faro Films)", "bs13", d(2025, 8, 14), d(2025, 8, 14), ""),
        ("Jornada de fotos producto y lifestyle (Matías Ferrán)", "bs08", d(2025, 8, 15), d(2025, 8, 15), "Recetas: banco de imágenes de Lácteos."),
        ("Material de góndola a la imprenta de Lácteos", "bs09", d(2025, 8, 20), d(2025, 8, 21), "Cenefa, stopper y afiche de isla, adaptados a 5 cadenas."),
        ("Landing con buscador de puntos de venta", "bs06", d(2025, 8, 22), d(2025, 8, 25),
         "Emiliano Fernández. Los puntos de venta los carga Trade de Lácteos en una planilla."),
        ("Teaser en redes y pauta al aire", "bs14", d(2025, 8, 25), d(2025, 8, 25), ""),
        ("Spot y cortes aprobados", "Lácteos", d(2025, 8, 27), d(2025, 8, 28), ""),
        ("Lanzamiento", "Lácteos", d(2025, 9, 1), d(2025, 9, 1), ""),
        ("Reels «Primeras veces» 1 a 3", "bs13", d(2025, 9, 5), d(2025, 9, 8), ""),
        ("Islas de degustación (80 súper de Córdoba y Rosario)", "Lácteos", d(2025, 9, 6), d(2025, 9, 6),
         "Promotoras de Trade de Lácteos. Nosotros: afiche de isla y bandeja."),
        ("Reels 4 y 5", "bs13", d(2025, 9, 19), d(2025, 9, 19), ""),
        ("Kit para consultorios de nutricionistas", "Lácteos", None, None, "Pasó a octubre en la v2: fuera de este proyecto.", "Cancelado"),
        ("Cierre de campaña y archivos finales", "bs06", d(2025, 9, 30), d(2025, 9, 30), ""),
        ("Factura saldo 50% (A-1361)", "bs03", d(2025, 9, 30), d(2025, 10, 1), ""),
        ("Refacturación de pauta M-02 (A-1366)", "bs03", d(2025, 10, 3), d(2025, 10, 3), "ARS 6.000.000 al costo + fee 10%."),
    ],
    "entregables": ent([
        ["Concepto y KV «Volvé a la leche»", "Idea, KV, manifiesto y guía", 1, "Tomás Ledesma", d(2025, 8, 13), "Aprobado", "Validado por Calidad"],
        ["Spot 30\"", "Rodaje (1 jornada) y post", 1, "Nicolás Herrera", d(2025, 8, 28), "Aprobado", "Faro Films"],
        ["Cortes 15\" y 6\"", "TV regional y digital", 2, "Nicolás Herrera", d(2025, 8, 28), "Aprobado", ""],
        ["Fotos producto y lifestyle", "1 jornada; 80 fotos editadas", 1, "Rocío Benítez", d(2025, 8, 20), "Aprobado", "Matías Ferrán"],
        ["Reels «Primeras veces»", "Café con leche, flan, licuado, mate cocido, chocolatada", 5, "Nicolás Herrera", d(2025, 9, 19), "Aprobado", ""],
        ["Piezas estáticas redes", "", 16, "Camila Ortiz", d(2025, 9, 12), "Aprobado", ""],
        ["Piezas de góndola", "Cenefa, stopper, afiche de isla", 8, "Ignacio Vera", d(2025, 8, 21), "Aprobado", "Imprime Lácteos"],
        ["Landing «Sin lactosa»", "Con buscador de puntos de venta", 1, "Agustina Paz", d(2025, 8, 25), "Online", "Emiliano Fernández"],
        ["Adaptaciones de góndola por cadena", "5 cadenas", "61 h", "Camila Ortiz", d(2025, 9, 10), "Aprobado", "Usadas 58 h"],
        ["Kit para consultorios", "Folleto y muestra", None, "", None, "Cancelado", "Pasó a octubre (v2)"],
        ["Archivos finales", "", 1, "Agustina Paz", d(2025, 9, 30), "Entregado", ""],
    ], "Propuesta v2 del 26/07/2025: 24 piezas estáticas (16 redes, 8 góndola)."),
    "costos": {"notas": {"S11": "Landing «Sin lactosa» con buscador de puntos de venta",
                         "S01": "Jornada de fotos producto y lifestyle, 15/8",
                         "S03": "Motion de los reels «Primeras veces» y supers del spot",
                         "S17": "Catering del rodaje del 14/8", "S18": "Equipos del rodaje del 14/8",
                         "S15": "Producción del spot y cortes (rodaje 14/8)"}},
}

S14 = {  # P-25-14 · Pulso 2026 (Facundo)
    "kind": "seguimiento", "client": "P7", "project": "P-25-14", "folder": "Pulso 2026 - campaña verano",
    "file": "Seguimiento Pulso 2026", "when": T(2025, 12, 15, 12, 30), "owner": "bs07", "fill": FILL["bs07"],
    "title": "PULSO 2026 · NO ESPERES A MARZO",
    "subtitle": "P-25-14 · Gimnasios Pulso · aprobado 20/10/2025 · preventa pase de verano 01/12 · entrega 12/12 · FR",
    "hitos": [
        ("Reunión en la sede Centro (Carolina y Germán)", "bs07", d(2025, 9, 30), d(2025, 9, 30), "Fui con Tomás."),
        ("Brief interno", "bs07", d(2025, 9, 30), d(2025, 9, 30), ""),
        ("Propuesta v1", "bs07", d(2025, 10, 5), d(2025, 10, 5), "$ 13.101.000 + IVA."),
        ("Directorio de Pulso", "Gimnasios Pulso", d(2025, 10, 7), d(2025, 10, 7), "Pone un tope: hay que bajar."),
        ("Reunión con Carolina y Germán: tope del directorio", "bs07", None, d(2025, 10, 8),
         "Reels de 6 a 4 (uno cada dos sedes), piezas de 18 a 16."),
        ("Propuesta v2", "bs07", d(2025, 10, 12), d(2025, 10, 12), "$ 11.800.000 + IVA."),
        ("Aprobación", "Gimnasios Pulso", d(2025, 10, 17), d(2025, 10, 20), ""),
        ("Factura anticipo 50% (A-1367)", "bs03", d(2025, 10, 20), d(2025, 10, 21), ""),
        ("Relevamiento de medidas de las seis sedes", "Gimnasios Pulso", d(2025, 10, 24), d(2025, 10, 29),
         "Fisherton y Alberdi mandaron fotos con medidas el 29/10."),
        ("Concepto «No esperes a marzo» y KV", "bs02", d(2025, 10, 27), d(2025, 10, 28), ""),
        ("Aprobación de concepto", "Gimnasios Pulso", d(2025, 10, 31), d(2025, 10, 31), ""),
        ("Autorizaciones de uso de imagen (profes y socios)", "bs13", d(2025, 11, 5), d(2025, 11, 6), "14 autorizaciones firmadas."),
        ("Jornada de fotos y reels en la sede Centro", "bs13", d(2025, 11, 7), d(2025, 11, 7),
         "Nicolás con equipo propio. Profes y socios de las seis sedes."),
        ("Reels 1 y 2 (edición Leandro Navarro)", "bs13", d(2025, 11, 14), d(2025, 11, 13), ""),
        ("Piezas para redes, mail y mensaje a socios (16)", "bs10", d(2025, 11, 21), d(2025, 11, 21),
         "Textos con Belén Álvarez (refuerzo de redacción)."),
        ("Adaptaciones por sede: cartelería, vinilos y pantallas", "bs09", d(2025, 11, 21), d(2025, 11, 26), "Las imprime Pulso en Rosario."),
        ("Reels 3 y 4 con locución (Emiliano Toledo)", "bs13", d(2025, 11, 25), d(2025, 11, 27), ""),
        ("Formulario del pase de verano con códigos por sede", "bs07", d(2025, 11, 26), d(2025, 11, 28), "Emiliano Fernández."),
        ("Preventa del pase de verano", "Gimnasios Pulso", d(2025, 12, 1), d(2025, 12, 1), ""),
        ("Entrega final", "bs07", d(2025, 12, 12), d(2025, 12, 12), ""),
        ("Factura saldo 50% (A-1387)", "bs03", d(2025, 12, 12), d(2025, 12, 15), ""),
    ],
    "entregables": ent([
        ["Concepto y KV «Pulso 2026. No esperes a marzo.»", "Idea, KV, manifiesto y guía", 1, "Tomás Ledesma", d(2025, 10, 31), "Aprobado", ""],
        ["Jornada de fotos en la sede Centro", "Profes y socios reales", "1 jorn.", "Rocío Benítez", d(2025, 11, 12), "Aprobado", "112 fotos editadas"],
        ["Reels con profes y socios", "Entrenamientos cortos para días de calor", 4, "Nicolás Herrera", d(2025, 11, 27), "Aprobado", ""],
        ["Piezas estáticas", "Redes (12), mail (2) y mensaje a socios (2)", 16, "Camila Ortiz", d(2025, 11, 21), "Aprobado", ""],
        ["Adaptaciones por sede", "Cartelería, vinilos y pantallas de 6 sedes", "30 h", "Ignacio Vera", d(2025, 11, 26), "Aprobado", "Imprime Pulso"],
        ["Archivos finales", "Originales abiertos, fotos editadas, archivos para imprenta", 1, "Facundo Romero", d(2025, 12, 12), "Entregado", ""],
    ], "Propuesta v2 del 12/10/2025."),
    "tabs": [{"name": "Sedes", "title": "SEDES · códigos del pase de verano y formatos",
              "header": ["Sede", "Código pase", "Cartelería y vinilo", "Pantalla de recepción", "Medidas recibidas"],
              "rows": [["Centro", "PULSO-CEN", "Cartel 70×100 + vinilo 180×120", "Vertical 1080×1920", d(2025, 10, 24)],
                       ["Pichincha", "PULSO-PCH", "Cartel 70×100 + vinilo 150×100", "Horizontal 1920×1080", d(2025, 10, 24)],
                       ["Abasto", "PULSO-ABA", "Cartel 50×70 + vinilo 120×90", "Vertical 1080×1920", d(2025, 10, 27)],
                       ["Echesortu", "PULSO-ECH", "Cartel 70×100", "Horizontal 1920×1080", d(2025, 10, 27)],
                       ["Fisherton", "PULSO-FIS", "Cartel 70×100 + vinilo 200×120", "Vertical 1080×1920", d(2025, 10, 29)],
                       ["Alberdi", "PULSO-ALB", "Cartel 50×70 + vinilo 100×80", "No tiene", d(2025, 10, 29)]],
              "widths": {0: 14, 1: 14, 2: 34, 3: 22, 4: 16}, "formats": {4: "DD/MM/YYYY"}}],
    "costos": {"notas": {"S10": "Edición de los 4 reels (Nicolás filmó con equipo propio)",
                         "S08": "Refuerzo de redacción: mail y mensajes a socios",
                         "S06": "Locución de los reels 3 y 4",
                         "S11": "Formulario del pase de verano con códigos por sede"}},
}


# ======================================================================= signed delivery certificates (scanned)
def brote_firma(pid, fecha):
    who = {"bs05": "Julieta Sosa", "bs06": "Agustina Paz", "bs07": "Facundo Romero"}[pid]
    return {"rol": "Por Brote Sur Comunicación S.R.L.", "nombre": who, "dni": dni(who), "fecha": fecha, "color": "#1F2F8B"}


A03 = {  # P-25-03 · Andina Farma, Munro, 13/6/2025
    "kind": "acta", "client": "P1", "project": "P-25-03", "folder": "Packaging OTC 2025",
    "file": "acta conformidad entrega firmada OTC 13-06", "fecha": d(2025, 6, 13), "lugar": "Munro, Pcia. de Buenos Aires",
    "numero": "AE-0006/2025", "doc_label": "ACTA DE ENTREGA", "scan_when": T(2025, 6, 13, 17, 34),
    "title": "ACTA DE ENTREGA Y CONFORMIDAD<br/>REDISEÑO DE PACKAGING LÍNEA OTC – PRIMERA ETAPA",
    "intro": "En Munro, a los 13 días del mes de junio de 2025, Brote Sur Comunicación S.R.L. (en adelante, la Agencia) entrega a "
             "Laboratorios Andina Farma S.A. (en adelante, Andina Farma), en el marco de la propuesta «Rediseño de packaging – Línea OTC» "
             "versión 3 del 03/03/2025 y de la orden de compra N° 4100-2025-0187, los materiales que se detallan a continuación. Los "
             "archivos se entregan por enlace de descarga (carpeta «ANDINA_OTC_ENTREGA_FINAL_130625») y en un disco externo que queda "
             "en poder de Marketing OTC.",
    "partes": [("Entrega", "Julieta Sosa, Directora de cuentas · Brote Sur Comunicación S.R.L. · CUIT 30-71584236-6"),
               ("Recibe", "Silvina Roldán, Jefa de Producto OTC · Laboratorios Andina Farma S.A. · CUIT 30-97110825-4"),
               ("Proyecto", "P-25-03 · Ruta B «Código por necesidad» · 11 productos")],
    "items": [(2, "Andigesic 500 comprimidos x 10 y x 20 – estuches", "PDF/X-1a + troquel; AI"),
              (1, "Andigesic Forte comprimidos x 10 – estuche", "PDF/X-1a + troquel; AI"),
              (3, "Andigesic Junior suspensión 90 ml – estuche, etiqueta de frasco y vasito dosificador", "PDF/X-1a + troquel; AI"),
              (1, "Gastrandi comprimidos masticables x 12 – estuche", "PDF/X-1a + troquel; AI"),
              (2, "Gastrandi Plus suspensión 200 ml – estuche y etiqueta", "PDF/X-1a + troquel; AI"),
              (1, "Andigrip Día cápsulas x 10 – estuche", "PDF/X-1a + troquel; AI"),
              (1, "Andigrip Noche cápsulas x 10 – estuche", "PDF/X-1a + troquel; AI"),
              (2, "Andigrip Caliente sobres x 5 – estuche y sobre", "PDF/X-1a + troquel; AI"),
              (2, "Toscalm jarabe 120 ml – estuche y etiqueta", "PDF/X-1a + troquel; AI"),
              (1, "Alergandi comprimidos x 10 – estuche", "PDF/X-1a + troquel; AI"),
              (2, "Andiflex Gel 60 g – estuche y pomo", "PDF/X-1a + troquel; AI"),
              (11, "Prospectos diagramados con los textos aprobados por Asuntos Regulatorios", "PDF + InDesign"),
              (1, "Sistema gráfico de la línea y guía de aplicación para la segunda etapa (32 págs.)", "PDF"),
              (11, "Mockups 3D por producto (frente, 3/4 y dorso) para presentación y farmacia online", "PNG 3000 px + PSD"),
              (3, "Pruebas de color aprobadas en máquina: Andigesic 500, Gastrandi y Andigrip Día (22/05/2025)", "Firmadas en imprenta"),
              (11, "Maquetas impresas (dummies) de los estuches para presentación", "Entregadas el 04/06")],
    "obs": ["Los textos de cada arte fueron aprobados por Asuntos Regulatorios y Calidad (formularios FOR-CAL-031 firmados entre el "
            "14/05 y el 06/06/2025). Esta acta deja constancia de la entrega de los materiales; la aprobación técnica de cada arte "
            "queda registrada en esos formularios.",
            "Sueñandi y Andiflex Spray no forman parte de esta etapa. Con la firma de esta acta la Agencia emite la factura del saldo "
            "(50%), con pago a 45 días."],
    "firmas": [brote_firma("bs05", "13/06/2025"),
               {"rol": "Por Laboratorios Andina Farma S.A.", "nombre": "Silvina Roldán", "dni": dni("Silvina Roldán"), "fecha": "13/06/2025",
                "hand": "Recibí conforme 11 SKU + guía. S.R.", "color": "#1B1B6E",
                "stamp": ["LABORATORIOS ANDINA FARMA S.A.", "MARKETING OTC", "RECIBIDO 13 JUN 2025"], "stamp_color": "#1E5C8A"}],
}

A04 = {  # P-25-04 · Hotel Alameda, Salta, 10/7/2025
    "kind": "acta", "client": "P2", "project": "P-25-04", "folder": "Rebranding Alameda 2025",
    "file": "Acta entrega Alameda firmada (escaneo)", "fecha": d(2025, 7, 10), "lugar": "Salta", "numero": "AE-0008/2025",
    "doc_label": "ACTA DE CONFORMIDAD", "scan_when": T(2025, 7, 10, 18, 6),
    "title": "ACTA DE ENTREGA Y CONFORMIDAD<br/>REBRANDING INTEGRAL – HOTEL ALAMEDA",
    "intro": "En la ciudad de Salta, a los 10 días del mes de julio de 2025, Brote Sur Comunicación S.R.L. entrega a Hotel Boutique "
             "Alameda S.A. los trabajos del proyecto «Rebranding integral», según la propuesta versión 2 del 21/03/2025, aprobada por "
             "mail el 02/04/2025. Los archivos digitales se entregan en la carpeta compartida «ALAMEDA_ENTREGA_FINAL» y el sitio queda "
             "publicado en hotelalameda.com.ar.",
    "partes": [("Entrega", "Julieta Sosa, Directora de cuentas · Brote Sur Comunicación S.R.L. · CUIT 30-71584236-6"),
               ("Recibe", "Pilar Cornejo, Gerente General · Hotel Boutique Alameda S.A. · CUIT 30-63811197-3"),
               ("Proyecto", "P-25-04 · Identidad ruta 2 «Patio»")],
    "items": [(1, "Identidad visual: logotipo, paleta, tipografías y patrones", "AI, PDF, PNG"),
              (1, "Manual de marca (48 págs.)", "PDF"),
              (1, "Señalética exterior e interior: planos y artes para fabricación (placa del cartel de bandera, recepción, "
                  "circulaciones, patios y numeración de 18 habitaciones)", "PDF con cotas + AI"),
              (1, "Papelería: tarjetas, hoja membretada, sobre, factura y voucher", "Artes finales"),
              (1, "Kit de habitación: tarjeta llave, menú de desayuno, carta de bienvenida, etiquetas de amenities y cartel de no "
                  "molestar", "Artes finales"),
              (1, "Tirada inicial de papelería y kit de habitación (Imprenta Gráfica Belgrano), recibida en el hotel el 04/07/2025",
               "Impresos, 14 bultos"),
              (96, "Fotos editadas de la jornada del 24/06/2025", "JPG alta y web"),
              (2, "Videos: «La casona» y «Un día en el Alameda»", "MP4 16:9 y 9:16"),
              (1, "Sitio web en castellano e inglés (6 secciones) con el motor de reservas del hotel integrado", "Online + accesos")],
    "obs": ["El motor de reservas es un servicio que contrata el hotel; la Agencia realizó la integración y la carga inicial de "
            "tarifas de julio. La carga de tarifas siguientes queda a cargo del hotel (capacitación a Mónica Guaymás el 08/07/2025).",
            "La fabricación e instalación de la señalética no forman parte de este proyecto. Con la firma de esta acta se emite la "
            "factura del saldo (50%), con pago a 25 días."],
    "firmas": [brote_firma("bs05", "09/07/2025"),
               {"rol": "Por Hotel Boutique Alameda S.A.", "nombre": "Pilar Cornejo", "dni": dni("Pilar Cornejo"), "fecha": "10/07/2025",
                "hand": "Recibido conforme. ¡Gracias! Pilar", "color": "#202020",
                "stamp": ["HOTEL BOUTIQUE ALAMEDA S.A.", "Caseros 765 - Salta", "GERENCIA"], "stamp_color": "#6B2D5C"}],
}

A08 = {  # P-25-08 · Coop. La Unión, Pergamino, 31/7/2025 (constancia issued by the cooperative)
    "kind": "acta", "client": "P3", "project": "P-25-08", "folder": "Memoria y balance 2024",
    "file": "constancia recepcion memoria 2024 (firmada)", "fecha": d(2025, 7, 31), "lugar": "Pergamino", "numero": "0112",
    "doc_label": "CONSTANCIA DE RECEPCIÓN", "scan_when": T(2025, 8, 1, 9, 47),
    "issuer": {"name": "COOPERATIVA AGRÍCOLA LA UNIÓN LTDA.",
               "lines": ["Av. Colón 1150 · B2700 Pergamino · Pcia. de Buenos Aires", "Gerencia Administrativa · Tel. (02477) 42-3310"],
               "cuit": "30-36720253-6"},
    "title": "CONSTANCIA DE RECEPCIÓN DE TRABAJOS<br/>MEMORIA Y BALANCE 2024 – EDICIÓN INSTITUCIONAL",
    "intro": "La Cooperativa Agrícola La Unión Ltda. deja constancia de que en el día de la fecha recibió de Brote Sur Comunicación "
             "S.R.L. (CUIT 30-71584236-6) los trabajos que se detallan, correspondientes a la propuesta del 26/05/2025, aceptada el "
             "10/06/2025. Los archivos se recibieron por enlace de descarga y en un pendrive; las pruebas y los ejemplares, en mano.",
    "partes": [("Entregó", "Agustina Paz, Ejecutiva de cuentas · Brote Sur Comunicación S.R.L."),
               ("Recibió", "Ernesto Bianchi, Gerente Administrativo"),
               ("Destino", "Jornada Anual de Asociados del 08/08/2025 · impresión: Gráfica Pampa (Pergamino)")],
    "items": [(1, "Memoria y balance 2024, edición institucional: 56 páginas + tapas, con 8 infografías", "PDF/X-1a según specs de Gráfica Pampa"),
              (1, "Versión digital navegable, con índice y enlaces", "PDF interactivo"),
              (1, "Versión liviana para envío por mail a asociados, bancos y proveedores", "PDF 4 MB"),
              (1, "Archivos abiertos y grilla editorial para los próximos ejercicios", "InDesign empaquetado"),
              (6, "Pruebas de color certificadas de tapa e infografías (Gráfica Belgrano), como referencia para la imprenta", "Pliegos A3"),
              (25, "Ejemplares de presentación impresos en digital para el Consejo de Administración", "Entregados en mano")],
    "obs": ["Las cifras de los estados contables fueron verificadas por el Estudio Marchetti y Asoc. (conformidad por mail del "
            "29/07/2025). La impresión de los 1.500 ejemplares queda a cargo de la Cooperativa.",
            "Las pruebas de color y los 25 ejemplares de presentación fueron sin cargo para la Cooperativa."],
    "firmas": [{"rol": "Entregó (Brote Sur)", "nombre": "Agustina Paz", "dni": dni("Agustina Paz"), "fecha": "31/07/2025", "color": "#1F2F8B"},
               {"rol": "Recibió (Cooperativa)", "nombre": "Ernesto Bianchi", "dni": dni("Ernesto Bianchi"), "fecha": "31/07/2025",
                "hand": "Recibido de conformidad.", "color": "#1A1A1A",
                "stamp": ["COOP. AGRÍCOLA LA UNIÓN LTDA.", "GERENCIA ADMINISTRATIVA", "PERGAMINO (B.A.)"], "stamp_color": "#2E6B2E"}],
}

A10 = {  # P-25-10 · Café Alfaro, at the roastery, 31/10/2025
    "kind": "acta", "client": "P6", "project": "P-25-10", "folder": "Marca y packaging 2025",
    "file": "constancia entrega Cafe Alfaro 31-10 firmada", "fecha": d(2025, 10, 31), "numero": "CE-0014/2025",
    "doc_label": "CONSTANCIA DE ENTREGA", "scan_when": T(2025, 11, 3, 10, 21),
    "title": "CONSTANCIA DE ENTREGA Y CONFORMIDAD<br/>MARCA Y PACKAGING – CAFÉ ALFARO",
    "intro": "En la Ciudad Autónoma de Buenos Aires, a los 31 días del mes de octubre de 2025, en el local de Gorriti 5911, Brote Sur "
             "Comunicación S.R.L. entrega a Café Tostadero Alfaro S.A.S. los trabajos de la propuesta «Marca y packaging» versión 2 del "
             "09/08/2025, aceptada el 18/08/2025. Los archivos digitales se entregan en la carpeta compartida «ALFARO_MARCA_FINAL».",
    "partes": [("Entrega", "Agustina Paz, Ejecutiva de cuentas · Brote Sur Comunicación S.R.L. · CUIT 30-71584236-6"),
               ("Recibe", "Joaquín Alfaro, Fundador · Café Tostadero Alfaro S.A.S. · CUIT 30-14112252-1")],
    "items": [(1, "Marca: isologo, paleta, tipografías y guía de uso (10 págs.)", "PDF + AI"),
              (2, "Packaging: bolsa con válvula de 250 g y de 1 kg, con ilustración del paisaje de origen", "Artes finales para el proveedor de bolsas"),
              (8, "Etiquetas por origen: Colombia, Etiopía, Brasil, Guatemala, Perú, Blend Alfaro, Microlote 1 y Microlote 2", "Artes finales + plantilla editable"),
              (1, "Sticker de fecha de tueste", "Arte final"),
              (4200, "Etiquetas por origen impresas (Imprenta Gráfica Belgrano): 6 orígenes × 600 y 2 microlotes × 300", "6 cajas"),
              (3000, "Stickers de fecha de tueste impresos", "3 rollos"),
              (72, "Fotos editadas de producto y del tostadero (jornada del 23/09/2025)", "JPG alta y web"),
              (1, "Video de presentación de marca, 30\", animación y locución", "MP4 16:9, 9:16 y 1:1")],
    "obs": ["La lata de regalo para fin de año no forma parte de esta entrega: quedó fuera del alcance en la versión 2 de la propuesta.",
            "Con esta constancia se emite la factura del saldo (50%), con pago a 15 días."],
    "firmas": [brote_firma("bs06", "31/10/2025"),
               {"rol": "Por Café Tostadero Alfaro S.A.S.", "nombre": "Joaquín Alfaro", "dni": dni("Joaquín Alfaro"), "fecha": "31/10/2025",
                "hand": "Recibí conforme. ¡Gracias equipo!", "color": "#3A2A1A",
                "stamp": ["CAFÉ TOSTADERO ALFARO S.A.S.", "CUIT 30-14112252-1"], "stamp_color": "#5A3A22"}],
}


DOCS = [B01, B02, B03, B04, B05, B06, B07, B08, B09, B10, B11, B12, B13, B14, B15,
        S01, S02, S03, S04, S07, S09, S14,
        A03, A04, A08, A10]
