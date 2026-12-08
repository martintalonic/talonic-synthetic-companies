"""Brote Sur (01): account threads that the client folders and the contracts point to. Abono contracts and renewals,
purchase orders (with the PDF that is in Drive), signed delivery records (actas), media plans M-01 to M-06, Legales
at Lácteos, Sonrisa Norte grilla approvals and quarterly reports, and the remaining facts of trampas_clientes §9.
Amounts and dates come from contratos_abono, abonos_mensuales, comprobantes, clientes_documentos and the PDFs."""
import csv
import os

from .base import D, V, money
from .correo_k_base import (AGUS, ANDRES, CARO, ELENA, ERNESTO, FACU, FERRERO, FIBANEZ, FLOR, GABI, HECTOR, INES,
                            JOAQUIN, JULI, LAC_COMPRAS, LAURA, LORENA, LVIDAL, MALENA, MOCAMPO, MONICA, NAHUEL, NATALIA, P, PILAR,
                            PIRIARTE, RAMIRO, RIB_COMPRAS, SCIARRA, SILVIA, SILVINA, SOFIA_K, BRUNO_S, GOCAMPO, VALE,
                            Thread, at, drive, lab, oc_pdf, staff)
from .correo_k_hechos import contrato, num

SANTI = staff("bs11")
MARCHETTI = P("Laura Marchetti", "lmarchetti@estudiomarchetti.com.ar", "outlook", "es",
              "Cra. Laura Marchetti\nSocia · Estudio Marchetti y Asoc.\nContadores Públicos · Pergamino")


def fa(n):
    return f"FA 00003-{n:08d}"


def nfa(n):
    """'A 0003-00001292' as people write it."""
    return num(fa(n))


def pz(x):
    return f"$ {D.num(money(x), 0)}"


# =================================================================== abono contracts and renewals
def ct_r8_2025():
    t = Thread("CORREO-CT-R8-2025", "Contrato 2025 - Fundación Puentes Verdes", labels=lab(JULI, "Contratos"),
               tipo="contrato", ref="CT-R8-2025",
               nota="CT-R8-2025 firmado el 20/12/2024 por Carlos Mainetti (presidente). Tarifa social: 50% de descuento, "
                    "1.500.000 + IVA fijo por el año, 8 piezas por mes.")
    t.add(FACU, [INES], at("2024-12-16", "12:05"), cc=[JULI], body="""
Hola Inés, ¿cómo estás?

Te cuento que hoy salieron por OCA los dos ejemplares del contrato 2025, ya firmados por Valeria. Las condiciones son las que charlamos:

- Tarifa social: 50% de descuento sobre nuestro tarifario.
- Honorario de $ 1.500.000 + IVA por mes, fijo durante todo 2025.
- 8 piezas por mes y la reunión mensual por videollamada.

Los tiene que firmar Carlos en todas las hojas. Si me mandan el escaneo antes del viernes 20, arrancamos enero sin papeles pendientes.

Abrazo,
Facundo
""")
    t.add(INES, [FACU], at("2024-12-20", "17:42"), cc=[JULI],
          att=[contrato("Fundación Puentes Verdes/CT-R8-2025 - Fundación Puentes Verdes - contrato de abono firmado.pdf")],
          body="""
Facu, ¡llegamos a tiempo! Te mando el contrato escaneado con la firma de Carlos. Tu ejemplar va el lunes por correo.

Gracias por sostener la tarifa social otro año. Felices fiestas a todo el equipo.

Inés
""")
    t.add(FACU, [INES], at("2024-12-20", "18:15"), cc=[JULI], sig=False, body="""
Gracias, Inés! Recibido. Felices fiestas para vos también; en la primera semana de enero te mando la grilla.

Facu
""")
    return t


def ct_r2_2025():
    t = Thread("CORREO-CT-R2-2025", "Contrato de abono Bodega Cuesta Alta", labels=lab(JULI, "Contratos"),
               tipo="contrato", ref="CT-R2-2025",
               nota="CT-R2-2025 (abril 2025 a marzo 2026) firmado el 27/3/2025 por Mariana Cabrera Lucero (gerente general). "
                    "4.800.000 + IVA por mes con ajuste trimestral por IPC; 16 piezas y 4 reels por mes.")
    t.add(JULI, [RAMIRO], at("2025-03-14", "11:20"), cc=[AGUS], body="""
Hola Ramiro, ¿cómo estás?

Hoy salen por Andreani los dos ejemplares del contrato de abono, ya firmados por Valeria. Resumen de lo que acordamos:

- Vigencia: del 1/4/2025 al 31/3/2026.
- Alcance: redes sociales y contenido de marca, 16 piezas y 4 reels por mes, con reporte mensual.
- Honorario: $ 4.800.000 + IVA por mes, con ajuste trimestral por IPC.
- Pago a 30 días de la fecha de factura.

Los firma Mariana Cabrera Lucero, según el acta de directorio que nos pasaron. Si nos mandás el escaneo antes de fin de mes, la primera factura sale el 1/4 como corresponde.

Saludos,
Julieta
""")
    t.add(RAMIRO, [JULI], at("2025-03-27", "16:48"), cc=[AGUS],
          att=[contrato("Bodega Cuesta Alta/CT-R2-2025 - Bodega Cuesta Alta S.A. - contrato de abono firmado.pdf")],
          body="""
Julieta, buenas tardes.

Te adjunto el contrato firmado por Mariana. Perdón la demora: estuvo de viaje. Su ejemplar sale mañana con el transporte de la bodega.

Saludos,
Ramiro
""")
    t.add(JULI, [RAMIRO], at("2025-03-27", "17:30"), cc=[AGUS], sig=False, body="""
¡Gracias, Ramiro! Recibido. Bienvenidos formalmente. Agus te escribe esta semana con la grilla de abril.

Julieta
""")
    return t


def ct_r7_2025():
    t = Thread("CORREO-CT-R7-2025", "Contrato Lupular - firmado", labels=lab(JULI, "Contratos"), tipo="contrato",
               ref="CT-R7-2025",
               nota="CT-R7-2025 firmado el 26/8/2025 por Nahuel Echeverry (socio gerente). Desde el 1/9/2025: 2.600.000 + IVA "
                    "por mes, ajuste trimestral; 12 piezas y 3 reels por mes.")
    t.add(AGUS, [NAHUEL], at("2025-08-21", "15:10"), cc=[JULI], body="""
Hola Nahuel,

Te mando por mail el contrato para que lo firmes; Valeria ya lo firmó. Es lo que charlamos en el taproom:

- Desde el 1/9: redes sociales y lanzamientos de temporada.
- 12 piezas y 3 reels por mes.
- $ 2.600.000 + IVA por mes, con ajuste trimestral por IPC.

Imprimilo, firmá todas las hojas y mandame el escaneo. El original lo podés despachar por encomienda cuando bajes a la terminal, sin apuro.

Abrazo,
Agus
""")
    t.add(NAHUEL, [AGUS], at("2025-08-26", "21:14"), cc=[JULI],
          att=[contrato("Cervecería Lupular/CT-R7-2025 - Cervecería Lupular S.R.L. - contrato de abono firmado.pdf")],
          body="""
Agus, ahí va firmado. Perdón la hora, recién termino la cocción.

¡Arrancamos! Male ya está juntando fotos de la fábrica para septiembre.

Nahuel
""")
    t.add(AGUS, [NAHUEL], at("2025-08-27", "09:05"), cc=[JULI], sig=False, body="""
¡Buenísimo, Nahuel! Recibido. Esta semana te mando la grilla de septiembre para que la vean con Male.

Agus
""")
    return t


def ct_r8_2026():
    t = Thread("CORREO-CT-R8-2026", "Renovación 2026 - Fundación Puentes Verdes", labels=lab(JULI, "Contratos"),
               tipo="contrato", ref="CT-R8-2025;CT-R8-2026",
               nota="Nota de renovación del 28/11/2025: 1.950.000 + IVA fijo para 2026, tarifa social, 8 piezas. "
                    "CT-R8-2026 firmado el 19/12/2025.")
    t.add(FACU, [INES], at("2025-11-28", "12:40"), cc=[JULI],
          att=[contrato("Fundación Puentes Verdes/Nota renovacion 2026 Puentes Verdes (tarifa social).pdf")],
          body="""
Hola Inés, ¿cómo va el cierre del año?

Te adjunto la nota de renovación del contrato para 2026. Mantenemos la tarifa social (50% de descuento) y las 8 piezas por mes. El honorario fijo pasa de $ 1.500.000 a $ 1.950.000 + IVA por mes: es lo que subió nuestro tarifario en el año, con el mismo descuento.

Si el Consejo la aprueba, les mando el contrato para la firma de Carlos.

Abrazo,
Facundo
""")
    t.add(INES, [FACU], at("2025-12-03", "18:22"), cc=[JULI], body="""
Facu, hola. El Consejo la aprobó ayer. Carlos me pidió que le hagamos llegar el contrato antes del 19, que después se va de viaje.

Gracias, de verdad. Con el presupuesto que tenemos no podríamos sostener la comunicación de otra manera.

Inés
""")
    t.add(FACU, [INES], at("2025-12-05", "10:30"), cc=[JULI], body="""
Inés, qué bueno. Hoy salen por OCA los dos ejemplares firmados por Valeria; deberían llegar el martes o el miércoles.

Facundo
""")
    t.add(INES, [FACU], at("2025-12-19", "13:05"), cc=[JULI],
          att=[contrato("Fundación Puentes Verdes/CT-R8-2026 - Fundación Puentes Verdes - contrato de abono firmado.pdf")],
          body="""
Facu, te mando el contrato 2026 firmado por Carlos, escaneado. Tu ejemplar te lo llevo en mano cuando nos veamos en enero.

¡Felices fiestas!
Inés
""")
    return t


def adenda_r2():
    t = Thread("CORREO-ADENDA-R2", "Adenda contrato - reel extra febrero y marzo", labels=lab(JULI, "Contratos"),
               tipo="contrato", ref="CT-R2-2025;Adenda 1",
               nota="Adenda N° 1 al CT-R2-2025, firmada el 15/1/2026: de 4 a 5 reels por mes en febrero y marzo de 2026, sin "
                    "cambio del honorario (5.872.000 + IVA). Escaneada y enviada el 19/1.")
    t.add(AGUS, [RAMIRO], at("2026-01-13", "16:25"), cc=[JULI], body="""
Hola Ramiro, ¿cómo va todo por Perdriel?

Como te adelanté en la reunión del 8, para acompañar Vendimia les sumamos un reel por mes en febrero y marzo dentro del abono: pasan de 4 a 5. No cambia el honorario, que sigue en $ 5.872.000 + IVA desde enero. Lo tomamos como una bonificación de cara a la renovación de abril.

Para dejarlo por escrito armamos una adenda al contrato. Te la mando firmada por Valeria; la tiene que firmar Mariana, igual que el contrato.

Saludos,
Agustina
""")
    t.add(RAMIRO, [AGUS], at("2026-01-19", "10:12"), cc=[JULI],
          att=[contrato("Bodega Cuesta Alta/Adenda 1 CT-R2-2025 reel extra - firmada.pdf")], body="""
Agustina, buen día.

Te mando la adenda firmada por Mariana el jueves 15. Perdón, recién hoy la pude escanear: la semana pasada estuvimos con la poda en la parcela 2.

Gracias por el reel extra, nos viene muy bien para la cosecha.

Saludos,
Ramiro
""")
    return t


def ct_r2_2026():
    t = Thread("CORREO-CT-R2-2026", "Renovación abono abril 2026 - marzo 2027", labels=lab(JULI, "Contratos"),
               tipo="contrato", ref="CT-R2-2025;CT-R2-2026",
               nota="Propuesta de renovación enviada el 27/2/2026: 6.166.000 + IVA (vigente 5.872.000 + 5%), 16 piezas y 5 "
                    "reels, ajuste trimestral. Aprobada el 9/3; CT-R2-2026 firmado el 30/3/2026.")
    t.add(JULI, [RAMIRO], at("2026-02-27", "12:15"), cc=[AGUS, VALE],
          att=[contrato("Bodega Cuesta Alta/Propuesta renovacion abono abr26-mar27 - Cuesta Alta.pdf")], body="""
Hola Ramiro, ¿cómo están? Me imagino que a full con la cosecha.

El contrato de abono vence el 31/3, así que te adjunto la propuesta de renovación por abril 2026 a marzo 2027:

- Alcance: 16 piezas y 5 reels por mes, con reporte mensual. El quinto reel es el que vienen recibiendo desde febrero por la adenda.
- Honorario: $ 6.166.000 + IVA por mes, que es el vigente más un 5%.
- Ajuste trimestral por IPC y pago a 30 días, como hasta ahora.

La propuesta tiene validez por 30 días. Si les sirve, lo charlamos en una videollamada con Mariana.

Saludos,
Julieta
""")
    t.add(RAMIRO, [JULI], at("2026-03-09", "17:40"), cc=[AGUS, VALE], body="""
Julieta, buenas tardes.

Mariana aprobó la renovación en esas condiciones. Mandanos el contrato y lo firmamos antes de fin de mes.

Saludos,
Ramiro
""")
    t.add(JULI, [RAMIRO], at("2026-03-10", "10:05"), cc=[AGUS, VALE], body="""
Ramiro, ¡qué buena noticia! Gracias. Esta semana sale el contrato por Andreani con la firma de Valeria; es igual al actual, con el alcance nuevo y el honorario de la propuesta.

Julieta
""")
    t.add(RAMIRO, [JULI], at("2026-03-30", "16:20"), cc=[AGUS],
          att=[contrato("Bodega Cuesta Alta/CT-R2-2026 - Bodega Cuesta Alta S.A. - contrato de abono firmado.pdf")],
          body="""
Julieta, te adjunto el contrato firmado. El original va mañana con el transporte.

Saludos,
Ramiro
""")
    return t


def renov_r1_2027():
    t = Thread("CORREO-RENOV-R1-2027", "Renovación del abono 2027-2028", labels=lab(VALE, "Clientes", JULI, "Contratos"),
               tipo="contrato", ref="CT-R1-2025",
               nota="Nota de renovación del 20/11/2026: enero 2027 a diciembre 2028, 16.015.000 + IVA (vigente 14.299.000 "
                    "+ 12%), ajuste semestral, pago a 60 días, tablero de métricas sin costo. Recordatorio el 30/11. Sin "
                    "respuesta de Lácteos al 8/12/2026.")
    t.add(VALE, [GABI], at("2026-11-20", "11:35"), cc=[AGUS, JULI],
          att=[contrato("Lácteos del Plata/Renovacion 2027 Lacteos del Plata - nota enviada (pendiente).pdf")], body="""
Gabi, ¿cómo estás?

El contrato vence el 31 de diciembre, así que te mando la nota con la propuesta de renovación por dos años, 2027 y 2028:

- Mismo alcance: 20 piezas, 6 reels y 20 horas de soporte creativo por mes.
- Sumamos un tablero de métricas en línea, sin costo, para que lo vean ustedes y Dirección cuando quieran.
- Honorario: $ 16.015.000 + IVA por mes, que es el vigente más un 12%. La diferencia es por el equipo: desde enero sumamos una diseñadora dedicada a la cuenta.
- Ajuste semestral por IPC y pago a 60 días, como ahora.

Me encantaría cerrarlo antes de las fiestas para que Compras pueda emitir la OC de 2027 a tiempo. ¿Te parece que lo charlemos la semana que viene?

Un abrazo,
Valeria
""")
    t.add(VALE, [GABI], at("2026-11-30", "09:50"), cc=[AGUS, JULI], body="""
Gabi, ¿pudiste ver la propuesta? Si hay algo que quieras ajustar, lo hablamos sin problema.

Te pregunto también por la OC: el año pasado llegó el 22/12 y este año estamos más justos con el cierre.

Vale
""")
    return t


# =================================================================== purchase orders
def _oc(key, subj, ocnum, frm, buyer_cc, sent, body, ack_at, ack, ref, nota, extra=()):
    t = Thread(key, subj, labels=lab(CARO, "Órdenes de compra"), tipo="oc", ref=ref, nota=nota)
    t.add(frm, [CARO], sent, body, cc=[buyer_cc], att=[oc_pdf(ocnum)])
    t.add(CARO, [frm], ack_at, ack, cc=[buyer_cc])
    for f, to, w, b in extra:
        t.add(f, to, w, b, cc=[buyer_cc])
    return t


def ocs():
    out = [_oc("CORREO-OC-4500118000", "Orden de compra OC-4500118000 - Abono 2025", "OC-4500118000", LAC_COMPRAS, AGUS,
               at("2024-12-27", "12:18"), """
Buenos días.

Adjuntamos la orden de compra abierta OC-4500118000 por el abono 2025 (enero a diciembre), por un total neto de $ 115.200.000 (12 meses de $ 9.600.000 + IVA).

Cada factura debe citar el número de OC. Los ajustes semestrales del contrato se incorporan con una revisión de la OC: cuando corresponda, envíennos la nota de ajuste a esta casilla.

Saludos cordiales,
""", at("2024-12-30", "10:02"), """
Mariela, buenos días. Recibida, muchas gracias. La cargamos para citarla en las facturas del abono desde enero.

Saludos,
Carolina
""", "CT-R1-2025", "OC abierta del abono 2025 de Lácteos: 115.200.000 neto (12 x 9.600.000), emitida el 27/12/2024."),
           _oc("CORREO-OC-2025-00120", "OC 2025-00120 - Abono 2025 Brote Sur", "OC 2025-00120", RIB_COMPRAS, FACU,
               at("2025-01-08", "15:30"), """
Buenas tardes,

Les enviamos la OC 2025-00120 por el abono 2025 (enero a diciembre), por $ 80.976.000 neto, a razón de $ 6.748.000 + IVA por mes. Es una OC abierta: los ajustes trimestrales se incorporan como revisión de la OC.

Por favor, citen el número en cada factura.

Saludos,
""", at("2025-01-08", "16:12"), """
Gisela, buenas tardes. Recibida, gracias. Desde la factura de enero va con el número de OC.

Saludos,
Carolina
""", "CT-R3-2024", "OC abierta del abono 2025 de Grupo Ribera: 80.976.000 neto (12 x 6.748.000)."),
           _oc("CORREO-OC-4500122193", "Orden de compra OC-4500122193 - Abono 2026", "OC-4500122193", LAC_COMPRAS, AGUS,
               at("2025-12-22", "09:14"), """
Buenos días.

Adjuntamos la orden de compra abierta OC-4500122193 por el abono 2026, por un total neto de $ 151.476.000 (12 meses de $ 12.623.000 + IVA). La OC tiene fecha del sábado 20: la liberó Gerencia General el fin de semana.

El ajuste de julio se incorpora con una revisión de la OC; envíennos la nota de ajuste a esta casilla cuando la tengan.

Saludos cordiales,
""", at("2025-12-22", "11:40"), """
Mariela, buen día. Recibida, gracias. La nota de ajuste de enero ya la tiene Gabi; la de julio te la mandamos a esta casilla.

Saludos,
Carolina
""", "CT-R1-2025", "OC abierta del abono 2026 de Lácteos: 151.476.000 neto (12 x 12.623.000). Fechada el sábado 20/12/2025, "
                   "llega por mail el lunes 22/12."),
           _oc("CORREO-OC-2026-00194", "OC 2026-00194 - Abono 2026 Brote Sur", "OC 2026-00194", RIB_COMPRAS, FACU,
               at("2026-01-08", "12:47"), """
Buenas tardes,

Les enviamos la OC 2026-00194 por el abono 2026, por $ 106.476.000 neto ($ 8.873.000 + IVA por mes). Como siempre, es una OC abierta y los ajustes trimestrales se incorporan por revisión.

Saludos,
""", at("2026-01-08", "13:20"), """
Gisela, recibida. ¡Gracias y feliz año!

Carolina
""", "CT-R3-2024", "OC abierta del abono 2026 de Grupo Ribera: 106.476.000 neto (12 x 8.873.000)."),
           _oc("CORREO-OC-4500119415", "OC-4500119415 - Campaña verano 2025 línea bebibles", "OC-4500119415",
               LAC_COMPRAS, AGUS, at("2025-01-16", "11:05"), f"""
Buenos días.

Adjuntamos la OC-4500119415 por la campaña de verano 2025 de la línea bebibles, por $ 20.300.000 neto en dos posiciones (anticipo y saldo del 50%).

La factura de anticipo {nfa(1292)} del 14/1 llegó antes que la OC y sin su número. Por esta vez la tomamos, pero la del saldo tiene que citar la OC-4500119415, posición 20. Disculpen la demora: Compras volvió de vacaciones el lunes.

Saludos cordiales,
""", at("2025-01-16", "11:48"), """
Mariela, buen día. Gracias, y perdón por el anticipo: Gabi aprobó el 13 y lo emitimos para no frenar la producción.

La factura del saldo sale con la OC-4500119415, posición 20.

Saludos,
Carolina
""", "P-25-01;PROP-25-01-v2", "OC-4500119415 del 16/1/2025 (20.300.000 neto). El anticipo A-1292 salió el 14/1 sin OC; "
                               "Compras pide que el saldo la cite."),
           _oc("CORREO-OC-2025-00157", "OC 2025-00157 - Lanzamiento Ribera Norte (torre 2)", "OC 2025-00157",
               RIB_COMPRAS, FACU, at("2025-06-07", "10:26"), f"""
Buenos días,

Les enviamos la OC 2025-00157 por el lanzamiento de Ribera Norte (torre 2), $ 30.800.000 neto en dos posiciones: anticipo y saldo del 50%.

Recibimos la factura {nfa(1328)} de ayer sin número de OC. Para no demorar el pago la vamos a procesar igual, pero la factura del saldo tiene que citar la OC y la posición 20.

Saludos,
""", at("2025-06-09", "09:15"), """
Gisela, buen día. Gracias por tomarla igual; salió el viernes antes de que tuviéramos la OC.

El saldo va con la OC 2025-00157, posición 20.

Saludos,
Carolina
""", "P-25-07;PROP-25-07-v2", "OC 2025-00157 (30.800.000 neto) llega por mail el sábado 7/6/2025; el anticipo A-1328 salió el "
                              "viernes 6/6 sin OC."),
           _oc("CORREO-OC-4500120791", "OC-4500120791 - Campaña lanzamiento sin lactosa", "OC-4500120791",
               LAC_COMPRAS, AGUS, at("2025-08-04", "08:52"), """
Buenos días.

Adjuntamos la OC-4500120791 por la campaña de primavera, lanzamiento sin lactosa: $ 26.600.000 neto, anticipo y saldo del 50%. La firmó Gerencia General el domingo, por eso la fecha.

Recuerden citar el número de OC y la posición en cada factura.

Saludos cordiales,
""", at("2025-08-04", "10:30"), f"""
Mariela, buen día. Recibida, gracias. Hoy sale la factura del anticipo, {nfa(1346)}, con la OC-4500120791, posición 10.

Saludos,
Carolina
""", "P-25-09;PROP-25-09-v2", "OC-4500120791 (26.600.000 neto), fechada el domingo 3/8/2025 y recibida el lunes 4/8. El "
                              "anticipo A-1346 sale el mismo 4/8 con la OC."),
           _oc("CORREO-OC-2026-00231", "OC 2026-00231 - Lanzamiento Ribera Sur", "OC 2026-00231", RIB_COMPRAS, FACU,
               at("2026-03-26", "14:35"), f"""
Buenas tardes,

Les enviamos la OC 2026-00231 por el lanzamiento de Ribera Sur, $ 36.400.000 neto en dos posiciones.

La factura de anticipo {nfa(1411)} del 23/3 nos llegó antes que la OC. La procesamos, pero la del saldo tiene que citar el número de OC y la posición 20, si no la tenemos que rechazar.

Saludos,
""", at("2026-03-26", "15:10"), """
Gisela, recibida. Tomamos nota: el saldo va con la OC 2026-00231, posición 20.

Saludos,
Carolina
""", "P-26-03;PROP-26-03-v3", "OC 2026-00231 del 26/3/2026 (36.400.000 neto). El anticipo A-1411 salió el 23/3 sin OC; Compras "
                              "pide que el saldo la cite."),
           _oc("CORREO-OC-4500123524", "OC-4500123524 - Campaña Día del Niño 2026", "OC-4500123524", LAC_COMPRAS, AGUS,
               at("2026-06-29", "09:22"), f"""
Buenos días.

Adjuntamos la OC-4500123524 por la campaña Día del Niño 2026, $ 22.400.000 neto en dos posiciones. Tiene fecha del sábado 27: la liberó Gerencia General.

Recibimos la factura de anticipo {nfa(1443)} del 24/6 sin número de OC. Por esta vez la procesamos; la del saldo tiene que citar la OC-4500123524, posición 20.

Saludos cordiales,
""", at("2026-06-29", "10:05"), """
Mariela, buen día. Recibida, gracias. El saldo sale con la OC-4500123524, posición 20.

Saludos,
Carolina
""", "P-26-09;PROP-26-09-v1", "OC-4500123524 (22.400.000 neto), fechada el sábado 27/6/2026 y recibida el lunes 29/6. El "
                              "anticipo A-1443 salió el 24/6 sin OC.")]
    return out


# =================================================================== signed delivery records (actas)
def _acta_path(rel):
    return drive("Clientes/" + rel)


def acta_p25_03():
    t = Thread("CORREO-ACTA-P-25-03", "Acta de entrega firmada - Packaging OTC primera etapa",
               labels=lab(JULI, "Clientes"), tipo="acta", ref="P-25-03;AE-0006/2025",
               nota="Acta AE-0006/2025 firmada por Silvina Roldán en Munro el 13/6/2025 (11 SKU + guía). Compras pide en la "
                    "factura la OC y el número de recepción, que llega el 16/6; el saldo A-1330 sale el 17/6.")
    t.add(JULI, [SILVINA], at("2025-06-13", "18:02"), cc=[CARO],
          att=[_acta_path("Andina Farma/Packaging OTC 2025/acta conformidad entrega firmada OTC 13-06.pdf")], body="""
Silvina, ¿cómo estás?

Gracias por la tarde de hoy. Te mando el acta de entrega escaneada, con tu firma y el sello de Marketing OTC. El disco con los archivos quedó con ustedes y el enlace de descarga sigue activo 30 días.

Con el acta, Caro emite la factura del saldo. ¿Compras necesita algún dato además de la OC 4100-2025-0187?

Saludos,
Julieta
""")
    t.add(SILVINA, [JULI], at("2025-06-13", "18:35"), cc=[CARO], body="""
Julieta, gracias a ustedes. Quedó hermosa la línea.

Sí: además de la OC, la factura tiene que citar el número de recepción del servicio. Lo genera Hernán cuando carga el acta en el sistema; el lunes se lo pido.

Saludos,
Silvina
""")
    t.add(SCIARRA, [JULI], at("2025-06-16", "12:20"), cc=[SILVINA, CARO], body="""
Julieta, buenas tardes.

El número de recepción del servicio es 5000-2025-01873. La factura del saldo debe citar la OC 4100-2025-0187 y esa recepción. Pago a 45 días de la fecha de factura.

Saludos,
""")
    t.add(CARO, [SCIARRA], at("2025-06-17", "10:10"), cc=[SILVINA, JULI], body=f"""
Hernán, buen día. Gracias. Hoy sale la factura del saldo, {nfa(1330)}, con la OC y la recepción 5000-2025-01873.

Saludos,
Carolina
""")
    return t


def acta_p25_04():
    t = Thread("CORREO-ACTA-P-25-04", "Acta de entrega firmada - Rebranding Alameda", labels=lab(JULI, "Clientes"),
               tipo="acta", ref="P-25-04;AE-0008/2025",
               nota="Acta AE-0008/2025: Julieta firma el 9/7, Pilar el 10/7/2025 en el hotel y la manda escaneada. "
                    "Capacitación a Mónica Guaymás en el motor de reservas el 8/7.")
    t.add(PILAR, [JULI], at("2025-07-10", "18:21"),
          att=[_acta_path("Hotel Alameda/Rebranding Alameda 2025/Acta entrega Alameda firmada (escaneo).pdf")], body="""
Julieta querida,

Te mando el acta firmada y sellada. Ya está todo en el hotel: la papelería, el kit de habitación y el sitio funcionando. Mónica cargó sola las tarifas de agosto en el motor de reservas después de la capacitación del martes, así que quedamos tranquilos.

Gracias a todo el equipo. Los huéspedes ya preguntan por las tarjetas llave.

Pilar
""")
    t.add(JULI, [PILAR], at("2025-07-10", "19:05"), cc=[CARO], body="""
Pilar, ¡qué lindo leer esto! Gracias a vos y a Esteban por la confianza.

Caro te manda mañana la factura del saldo, con pago a 25 días como dice el acta. Cuando tengan instalada la señalética, mandanos fotos.

Un abrazo,
Julieta
""")
    return t


def acta_p25_08():
    t = Thread("CORREO-ACTA-P-25-08", "Conformidad del Estudio Marchetti - memoria 2024",
               labels=lab(JULI, "Clientes"), tipo="acta", ref="P-25-08;Constancia 0112",
               nota="El Estudio Marchetti y Asoc. da conformidad a las cifras el 29/7/2025; entrega en Pergamino el 31/7 "
                    "(constancia 0112 firmada por Ernesto Bianchi, escaneada el 1/8). Saldo A-1342 del 1/8.")
    t.add(MARCHETTI, [ERNESTO], at("2025-07-29", "16:40"), body="""
Ernesto, buenas tardes.

Revisamos la versión final de la memoria y balance 2024 que nos mandó la agencia (PDF del 28/7). Las cifras de los estados contables, los cuadros de las infografías y la propuesta de distribución de excedentes coinciden con el balance certificado.

Damos conformidad para que pase a imprenta.

Saludos cordiales,
""")
    t.add(ERNESTO, [AGUS], at("2025-07-29", "17:05"), cc=[JULI], kind="fwd", body="""
Agustina, le reenvío la conformidad del Estudio. Puede pasar a imprenta.

Los esperamos el jueves en la Cooperativa para la entrega.

Ernesto
""")
    t.add(ERNESTO, [AGUS], at("2025-08-01", "09:55"), cc=[JULI], reply_to=1,
          att=[_acta_path("Cooperativa La Unión/Memoria y balance 2024/constancia recepcion memoria 2024 (firmada).pdf")],
          body="""
Agustina, buenos días.

Le adjunto la constancia de recepción firmada. Los 25 ejemplares de presentación ya están en manos del Consejo y gustaron mucho. Gráfica Pampa imprime los 1.500 la semana que viene, para la jornada del 8.

Saludos,
Ernesto
""")
    t.add(AGUS, [ERNESTO], at("2025-08-01", "10:30"), cc=[JULI], body=f"""
Ernesto, buen día. Muchas gracias. Hoy le llega la factura del saldo, {nfa(1342)}.

Si Gráfica Pampa tiene alguna duda con los archivos, que me escriban directo.

Saludos,
Agustina
""")
    return t


def acta_p25_10():
    t = Thread("CORREO-ACTA-P-25-10", "Constancia de entrega firmada - Café Alfaro", labels=lab(JULI, "Clientes"),
               tipo="acta", ref="P-25-10;CE-0014/2025",
               nota="Constancia CE-0014/2025 firmada por Joaquín Alfaro en el local el 31/10/2025, escaneada el 3/11. Saldo "
                    "A-1372 del 3/11, a 15 días.")
    t.add(AGUS, [JOAQUIN], at("2025-11-03", "10:35"), cc=[JULI],
          att=[_acta_path("Café Alfaro/Marca y packaging 2025/constancia entrega Cafe Alfaro 31-10 firmada.pdf")], body=f"""
Hola Joaquín, ¿cómo arrancó la semana?

Te mando escaneada la constancia de entrega que firmamos el viernes en Gorriti. Las 6 cajas de etiquetas y los 3 rollos de stickers quedaron en el depósito del local, y los archivos están en la carpeta «ALFARO_MARCA_FINAL».

Hoy te llega la factura del saldo, {nfa(1372)}, a 15 días.

Abrazo,
Agustina
""")
    t.add(JOAQUIN, [AGUS], at("2025-11-03", "12:48"), cc=[JULI], body="""
Agus, recibido. Ya pegamos las primeras etiquetas del Etiopía y quedaron bárbaras. Gracias a todos.

Joaquín
""")
    return t


def acta_p26_01():
    t = Thread("CORREO-ACTA-P-26-01", "Acta de conformidad sitio web - Colegio Los Aromos",
               labels=lab(JULI, "Clientes"), tipo="acta", ref="P-26-01;Acta 0002/2026",
               nota="Acta 0002/2026 del 30/4/2026, firmada por Ricardo Arana (representación legal del Colegio).")
    t.add(FACU, [MONICA], at("2026-04-30", "10:15"), cc=[JULI], body="""
Mónica, buen día.

Gracias por recibirnos hoy temprano. Les dejé en secretaría los dos ejemplares del acta de entrega del sitio. Los tiene que firmar Ricardo Arana, por la representación legal del Colegio. Cuando esté, ¿me mandan el escaneo? Uno de los ejemplares es para nosotros.

Facundo
""")
    t.add(MONICA, [FACU], at("2026-04-30", "15:42"), cc=[JULI],
          att=[_acta_path("Colegio Los Aromos/Sitio web 2026/Acta conformidad sitio web firmada.pdf")], body="""
Facundo, buenas tardes.

Te adjunto el acta firmada por Ricardo. El sitio ya tuvo las primeras consultas de admisión 2027 por el formulario nuevo.

Gracias a todo el equipo.
Mónica
""")
    return t


def acta_p26_04():
    t = Thread("CORREO-ACTA-P-26-04", "Acta de entrega - identidad y sitio web", labels=lab(JULI, "Clientes"),
               tipo="acta", ref="P-26-04",
               nota="Acta firmada por Laura Ferrari el 12/6/2026 con la nota «Falta la foto de Graciela (la mandamos "
                    "nosotros)». La foto llega el 18/6. Saldo A-1442 del 16/6.")
    t.add(JULI, [LAURA], at("2026-06-12", "17:30"),
          att=[_acta_path("Estudio Ferrari/Identidad + web 2026/Acta de entrega Estudio Ferrari 12-06 (firmada).pdf")],
          body="""
Laura, ¿cómo estás?

Te mando el acta de entrega escaneada, con tu firma de hoy. Queda anotado lo que escribiste: la foto de Graciela la mandan ustedes y la subimos al equipo del sitio apenas llegue.

Gracias por todo. Fue un gusto trabajar con el Estudio.

Julieta
""")
    t.add(LAURA, [JULI], at("2026-06-18", "11:12"), body="""
Julieta, hola. Graciela se sacó la foto ayer; te la mandé por WeTransfer al mail de ustedes. Que quede con el mismo fondo gris que las demás, por favor.

Laura
""")
    t.add(JULI, [LAURA], at("2026-06-18", "12:40"), sig=False, body="""
Recibida, Laura. Mañana la ves publicada en la página del equipo.

Julieta
""")
    return t


def acta_p26_08():
    t = Thread("CORREO-ACTA-P-26-08", "Remito de entrega firmado - Kunan", labels=lab(JULI, "Clientes"),
               tipo="acta", ref="P-26-08;Remito 0011/2026",
               nota="Remito 0011/2026 firmado por Sofía Arguello (Product Lead) en Córdoba el 15/9/2026. Saldo A-1470 del "
                    "16/9, vence el 26/9.")
    t.add(JULI, [BRUNO_S], at("2026-09-15", "18:40"), cc=[SOFIA_K, CARO],
          att=[_acta_path("Kunan Tech/App launch 2026/Remito-conformidad Kunan 15-9 firmado.pdf")], body="""
Bruno, ¿cómo estás?

Te mando el remito de entrega que firmó Sofía hoy en la oficina: marca, sistema visual, la campaña de lanzamiento y la papelería impresa para el equipo comercial.

Con esto, Caro emite mañana la factura del saldo del 50%.

Saludos,
Julieta
""")
    t.add(BRUNO_S, [JULI], at("2026-09-15", "19:20"), cc=[SOFIA_K, CARO], body="""
Julieta, gracias. Recibido.

Bruno
""")
    return t


def acta_p26_10():
    t = Thread("CORREO-ACTA-P-26-10", "Constancia de recepción - Memoria 2025", labels=lab(JULI, "Clientes"),
               tipo="acta", ref="P-26-10;GA-112/26",
               nota="Constancia GA-112/26 de la Cooperativa, firmada por Ernesto Bianchi el 24/7/2026. Saldo A-1451 del 27/7.")
    t.add(ERNESTO, [AGUS], at("2026-07-24", "16:05"), cc=[JULI],
          att=[_acta_path("Cooperativa La Unión/Memoria 2025/Constancia recepcion memoria 2025 - firmada.pdf")], body="""
Agustina, buenas tardes.

Le adjunto la constancia de recepción de la Memoria 2025. Llegaron a la sede los 250 ejemplares y las 250 separatas, con las correcciones del Consejo del martes.

Saludos,
Ernesto
""")
    t.add(AGUS, [ERNESTO], at("2026-07-24", "16:40"), cc=[JULI], body="""
Ernesto, muchas gracias. El lunes le llega la factura del saldo. ¡Que salga muy bien la asamblea!

Saludos,
Agustina
""")
    return t


def acta_p26_13():
    t = Thread("CORREO-ACTA-P-26-13", "Acta de entrega firmada - Packaging Dermandi", labels=lab(JULI, "Clientes"),
               tipo="acta", ref="P-26-13",
               nota="Acta firmada por Silvina Roldán en Munro el 27/11/2026: 9 productos (Agua micelar y Contorno de ojos "
                    "pasan a 2027). Saldo A-1486 del 30/11. Convención de visitadores el 10/12.")
    t.add(JULI, [SILVINA], at("2026-11-27", "17:50"), cc=[GOCAMPO],
          att=[_acta_path("Andina Farma/Dermandi - packaging/Acta de entrega y conformidad Dermandi (escaneada).pdf")],
          body="""
Silvina, ¿cómo estás?

Te mando el acta de hoy escaneada. Quedan entregados los artes finales de los 9 productos, la landing con las fichas para farmacias online y las 30 maquetas que Gráfica Belgrano dejó en planta el lunes. Agua micelar y Contorno de ojos quedan para 2027, como definieron en agosto.

El lunes Caro emite la factura del saldo con la OC.

Saludos,
Julieta
""")
    t.add(SILVINA, [JULI], at("2026-11-27", "18:30"), cc=[GOCAMPO], body="""
Julieta, gracias. Las maquetas quedaron perfectas para la convención del 10. Les cuento cómo nos fue.

Saludos,
Silvina
""")
    return t


# =================================================================== Lácteos: Legales, pauta and grilla
def lac_kv_2025():
    t = Thread("CORREO-LAC-KV-SELLO", "KV verano bebibles - versión para aprobación", labels=lab(JULI, "Clientes"),
               tipo="cuenta", ref="P-25-01",
               nota="Silvia Correa (Legales) pide agrandar el sello de advertencia en el KV del 200 ml el 22/1/2025, antes "
                    "del rodaje del 23/1 y la convención de vendedores del 24/1.")
    t.add(AGUS, [GABI], at("2025-01-21", "17:20"), cc=[SILVIA, NATALIA, JULI], body="""
Hola Gabi,

Te comparto el KV de verano para la línea bebibles en sus tres versiones: 1 L, 200 ml y el pack de 6. Está en la carpeta compartida, en «KV_v2».

Silvia, te sumo para la revisión de Legales. Los sellos están en el tamaño mínimo que pide la norma para cada superficie.

Necesitaríamos el OK antes del jueves 23: ese día filmamos el spot y el viernes se presenta en la convención de vendedores.

Saludos,
Agustina
""")
    t.add(SILVIA, [AGUS], at("2025-01-22", "10:40"), cc=[GABI, NATALIA, JULI], body="""
Agustina, buenos días.

El 1 L y el pack están bien. En el KV del 200 ml el sello de advertencia queda chico en relación con el envase: a la distancia en que se ve la vía pública no se lee. Por favor, agrándenlo y sepárenlo del borde del envase, con el fondo blanco completo.

Con ese cambio, de mi parte está aprobado.

Dra. Silvia Correa
""")
    t.add(AGUS, [SILVIA], at("2025-01-22", "16:05"), cc=[GABI, NATALIA, JULI], body="""
Silvia, gracias. Ya está la versión del 200 ml con el sello más grande y separado del borde, en la misma carpeta («KV_200_v3»).

Gabi, con eso vamos al rodaje mañana.

Agustina
""")
    t.add(GABI, [AGUS], at("2025-01-22", "16:30"), cc=[SILVIA, NATALIA, JULI], body="""
Aprobado. ¡Nos vemos mañana en el set!

Gabi
""")
    return t


def m02():
    t = Thread("CORREO-M-02", "Plan de medios Sin Lactosa - M-02 v2", labels=lab(JULI, "Pauta"), tipo="pauta",
               ref="M-02;P-25-09",
               nota="Plan M-02 v2: 6.000.000 del 25/8 al 30/9/2025 (Meta 3.600.000 y Google 2.400.000, 60/40). Gabi aprueba el "
                    "6/8; el Ing. Ferrero (Calidad) valida los textos el 13/8. Se refactura al costo + 10% (A-1366).")
    t.add(FLOR, [GABI], at("2025-08-05", "15:45"), cc=[AGUS, JULI],
          att=[drive("Clientes/Lácteos del Plata/Pauta/PLAN DE MEDIOS SIN LACTOSA LDP M-02 v2 final.xlsx")], body="""
Hola Gabi,

Te mando la v2 del plan de medios de Sin Lactosa con lo que charlamos ayer en el kick-off:

- Inversión total: $ 6.000.000, del 25/8 al 30/9.
- Reparto 60/40: Meta $ 3.600.000 y Google $ 2.400.000. Subimos Google porque las búsquedas de «leche sin lactosa» crecen mucho en el lanzamiento.
- Se refactura al costo, con nuestro fee del 10%, al cierre de la campaña.

En la pestaña «Flighting» está la distribución por semana. Si me das el OK, armo las campañas esta semana para tenerlas en revisión antes del 20.

Saludos,
Florencia
""")
    t.add(GABI, [FLOR], at("2025-08-06", "11:02"), cc=[AGUS, JULI], body="""
Flor, aprobado así, 60/40.

Los textos de los anuncios pasalos antes por el Ing. Ferrero (Calidad). Nada sale sin su OK.

Gabi
""")
    t.add(FLOR, [FERRERO], at("2025-08-11", "10:15"), cc=[GABI, AGUS, JULI], body="""
Ingeniero, buen día.

Le comparto los textos de los anuncios de Sin Lactosa para Meta y Google: están en la carpeta compartida, planilla «Textos». Son 18 avisos de Meta y 12 grupos de anuncios de Google.

¿Podría revisarlos antes del miércoles 13?

Saludos,
Florencia
""")
    t.add(FERRERO, [FLOR], at("2025-08-13", "17:28"), cc=[GABI, AGUS, JULI], body="""
Florencia, buenas tardes.

Revisados. Dos cambios en todos los avisos donde aparece:

1. No usar «0% lactosa». El claim aprobado es «Sin lactosa».
2. En los avisos de Google, «más fácil de digerir» se reemplaza por «para quienes no toleran la lactosa».

Con esos cambios, validados por Calidad.

Ing. Javier Ferrero
""")
    return t


def lac_grilla_2026_05():
    t = Thread("CORREO-LAC-GRILLA-2026-05", "Grilla Lácteos MAYO 2026", labels=lab(JULI, "Clientes"), tipo="grilla",
               ref="R1;2026-05",
               nota="Desde abril de 2026 la grilla va con copia al Ing. Ferrero. El 29/4 Gabi confirma que sigue la serie "
                    "«30 segundos» y que la frutilla vuelve la semana del 11/5.")
    t.add(AGUS, [GABI], at("2026-04-27", "16:40"), cc=[FERRERO, JULI],
          att=[drive("Clientes/Lácteos del Plata/Grillas/2026/Grilla Lácteos MAYO 2026.xlsx")], body="""
Hola Gabi,

Te mando la grilla de mayo: 28 piezas, 8 de ellas reels. Están marcadas en amarillo las que llevan datos nutricionales, para que las vea el Ing. Ferrero.

Dos preguntas antes de cerrar:
1. ¿Seguimos con la serie «30 segundos» en mayo? Tenemos dos episodios listos.
2. ¿Hay fecha para la vuelta del bebible de frutilla? Lo dejamos sin fecha en la grilla hasta que nos confirmes.

Saludos,
Agustina
""")
    t.add(GABI, [AGUS], at("2026-04-29", "12:15"), cc=[FERRERO, JULI], body="""
Agus, hola.

1. Sí, «30 segundos» sigue: es lo que mejor funciona en TikTok.
2. La frutilla vuelve a góndola la semana del 11/5. Pongan la pieza de regreso ese lunes o martes.

El resto, aprobado. Esperamos lo del Ingeniero para las marcadas.

Gabi
""")
    return t


def lac_legales_dn26():
    t = Thread("CORREO-LAC-LEGALES-DN26", "Día del Niño 2026 - guion para Legales", labels=lab(JULI, "Clientes"),
               tipo="legales", ref="P-26-09",
               nota="Guion a Legales el 29/6/2026; lista de exclusión de Silvia Correa el 30/6; comentarios de la ronda 1 el "
                    "3/7 (sin torta de cumpleaños, el yogur solo en manos de adultos); guion aprobado el 8/7; rodaje el 14/7; "
                    "spot aprobado el 22/7 con sellos más grandes en el plano final.")
    t.add(SANTI, [SILVIA], at("2026-06-29", "11:30"), cc=[GABI, AGUS, JULI], body="""
Dra. Correa, buen día.

Le comparto el guion del spot de 30" y de los tres reels de «La merienda más larga», para la primera ronda de Legales. Está en la carpeta compartida, «DDN26_guion_v1».

Como acordamos en el kick-off del jueves: el spot le habla a los adultos, no hay personajes y los productos aparecen siempre con los sellos visibles.

Saludos,
Santiago Aguirre
""")
    t.add(SILVIA, [SANTI], at("2026-06-30", "09:15"), cc=[GABI, AGUS, JULI], body="""
Santiago, buen día.

Antes de mis comentarios les mando la lista de exclusión que usamos para toda pieza de productos con sellos (Ley 27.642). No puede aparecer:

- Personajes, dibujos animados o mascotas.
- Celebridades, deportistas o influencers.
- Regalos, premios, juegos, concursos o coleccionables.
- Chicos consumiendo el producto o pidiéndolo.
- Frases dirigidas a chicos («para vos», «pedíselo a mamá»).

Los comentarios del guion se los mando esta semana.

Dra. Silvia Correa
""")
    t.add(SILVIA, [SANTI], at("2026-07-03", "16:40"), cc=[GABI, AGUS, JULI], body="""
Santiago, mis comentarios de la ronda 1:

1. Escena 3: sacar la torta de cumpleaños. Es la merienda de un domingo, no una fiesta de chicos.
2. El yogur bebible aparece solo en manos de adultos. Los chicos pueden estar en la mesa, pero no lo toman ni lo sostienen.
3. Plano final: el pack con los sellos completos, sin nada que los tape.

Con esos cambios lo vuelvo a revisar.

Dra. Silvia Correa
""")
    t.add(SANTI, [SILVIA], at("2026-07-06", "12:05"), cc=[GABI, AGUS, JULI], body="""
Dra. Correa, gracias. Subí la v2 con los tres cambios («DDN26_guion_v2»). La escena 3 ahora es la mesa con pan casero y la leche en jarra.

Santiago
""")
    t.add(SILVIA, [SANTI], at("2026-07-08", "10:20"), cc=[GABI, AGUS, JULI], body="""
Santiago, la v2 está aprobada por Legales.

Dra. Silvia Correa
""")
    t.add(AGUS, [SILVIA], at("2026-07-21", "18:10"), cc=[GABI, JULI], body="""
Silvia, Gabi,

Les comparto el spot de 30" y los cortes de 15" y 6", editados con lo que filmamos el 14. El link está en la carpeta de siempre («DDN26_spot_v1»).

La salida al aire es el lunes 27. ¿Podemos tener el OK de Legales antes del viernes?

Agustina
""")
    t.add(SILVIA, [AGUS], at("2026-07-22", "15:35"), cc=[GABI, JULI], body="""
Agustina, aprobado, con un pedido: en el plano final de las tres versiones, los sellos tienen que verse más grandes. En el corte de 6" casi no se leen.

Dra. Silvia Correa
""")
    return t


def m06():
    t = Thread("CORREO-M-06", "Plan de medios Día del Niño - M-06", labels=lab(JULI, "Pauta"), tipo="pauta",
               ref="M-06;P-26-09",
               nota="M-06 v1 el 19/6/2026 (link, sin archivo). v2 aprobada por Gabi el 3/7: 7.500.000 del 27/7 al 16/8 "
                    "(Meta 4.500.000 y Google 3.000.000). La TV regional la compra Lácteos.")
    t.add(FLOR, [GABI], at("2026-06-19", "17:20"), cc=[AGUS, JULI], body="""
Hola Gabi,

Te comparto la v1 del plan de medios digital para Día del Niño (link a la carpeta de Pauta). Es una primera versión para que la vean con Dirección junto con la propuesta: $ 8.000.000 del 27/7 al 16/8, con Meta, Google y YouTube.

Cuando la propuesta esté aprobada la ajustamos.

Saludos,
Florencia
""")
    t.add(GABI, [FLOR], at("2026-06-26", "12:40"), cc=[AGUS, JULI], body="""
Flor, gracias. Dos cosas para la v2:

- El tope es $ 7.500.000. La TV regional de Córdoba la compramos nosotros directo con la agencia de medios.
- YouTube sacalo; poné más peso en Google los últimos diez días antes del 16.

Gabi
""")
    t.add(FLOR, [GABI], at("2026-07-01", "16:05"), cc=[AGUS, JULI],
          att=[drive("Clientes/Lácteos del Plata/Pauta/Plan de medios Día del Niño LDP 2026 (M-06) v2 aprobado.xlsx")],
          body="""
Gabi, va la v2:

- Total $ 7.500.000, del 27/7 al 16/8.
- Meta $ 4.500.000 y Google $ 3.000.000. Sin YouTube.
- Google crece del 6/8 en adelante, como pediste.

Se refactura al costo con el fee del 10%, al cierre.

Florencia
""")
    t.add(GABI, [FLOR], at("2026-07-03", "10:30"), cc=[AGUS, JULI], body="""
Aprobado, Flor.

Gabi
""")
    return t


# =================================================================== Ribera and Cuesta Alta: pauta and other facts
def ca_pauta_mza_2025():
    t = Thread("CORREO-CA-PAUTA-MZA", "Pauta en Mendoza - cotización", labels=lab(JULI, "Pauta"), tipo="pauta",
               ref="R2",
               nota="El 7/3/2025 Florencia cotiza pauta en Gran Mendoza: 1.500.000 + 10% de fee. Ramiro no la aprueba.")
    t.add(FLOR, [RAMIRO], at("2025-03-07", "12:30"), cc=[AGUS, JULI], body="""
Hola Ramiro, ¿cómo estás?

Como pediste en la reunión, te paso una cotización de pauta en redes para Gran Mendoza durante abril, para empujar las visitas a la bodega en Semana Santa y los fines de semana largos:

- Meta (Instagram y Facebook), con anuncios de la visita guiada y la reserva por WhatsApp de Elena: $ 1.100.000.
- Google, búsquedas de «bodegas en Luján de Cuyo» y «visitas a bodegas»: $ 400.000.
- Total de inversión: $ 1.500.000, más nuestro fee del 10% por la gestión.

Se factura al costo al cierre del mes, aparte del abono.

Saludos,
Florencia
""")
    t.add(RAMIRO, [FLOR], at("2025-03-11", "09:40"), cc=[AGUS, JULI, ELENA], body="""
Florencia, gracias por la cotización.

Por ahora no. Este año el presupuesto de marketing está puesto en la feria y en el abono que arranca en abril. Lo volvemos a ver para la próxima Vendimia.

Saludos,
Ramiro
""")
    return t


def ca_20mil():
    t = Thread("CORREO-CA-20MIL", "¡20 mil en Instagram!", labels=lab(JULI, "Clientes"), tipo="cuenta", ref="R2",
               nota="El Instagram de Cuesta Alta pasa los 20.000 seguidores el 20/5/2025; ese día sale el post con el sorteo "
                    "de una visita para dos.")
    t.add(AGUS, [RAMIRO], at("2025-05-20", "09:20"), cc=[ELENA, JULI], body="""
¡Ramiro, Elena! Esta mañana pasamos los 20.000 seguidores en Instagram.

A las 19 sale el post de festejo con el sorteo de la visita para dos que ya tenían aprobado. Elena, ¿nos confirmás qué fechas de junio puede usar quien gane?

Agus
""")
    t.add(ELENA, [AGUS], at("2025-05-20", "10:05"), cc=[RAMIRO, JULI], body="""
¡Qué alegría! Cualquier sábado de junio menos el 21. La visita incluye la degustación de la línea Reserva.

Elena
""")
    return t


def m01():
    t = Thread("CORREO-M-01", "Plan de medios Ribera Norte T2 - agosto (v3)", labels=lab(JULI, "Pauta"), tipo="pauta",
               ref="M-01;P-25-07",
               nota="M-01 v3: 4.200.000 en agosto de 2025 (Meta y Google). Lorena la aprueba el 29/7; el 28/8 informa 26 "
                    "reservas de torre 2. Refacturada el 2/9 con el fee (A-1356).")
    t.add(FLOR, [LORENA], at("2025-07-28", "17:10"), cc=[FACU, JULI],
          att=[drive("Clientes/Grupo Ribera/Pauta/Plan medios Ribera Norte T2 - agosto 25 (v3 OK Lorena).xlsx")], body="""
Hola Lorena,

Te mando la v3 del plan de agosto para el lanzamiento abierto de torre 2, con los cambios de la reunión:

- $ 4.200.000 en agosto: Meta $ 2.700.000 y Google $ 1.500.000.
- Sacamos la segmentación por intereses de inversión y la reemplazamos por la lista de espera de 312 personas como público semilla.
- Formularios de Meta conectados al CRM de Ventas, como pidió Martín.

Arranca el lunes 4/8, con el lanzamiento.

Saludos,
Florencia
""")
    t.add(LORENA, [FLOR], at("2025-07-29", "11:25"), cc=[FACU, JULI], body="""
Flor, aprobada la v3. Avanzamos.

Lorena
""")
    t.add(LORENA, [FLOR], at("2025-08-28", "18:02"), cc=[FACU, JULI, MOCAMPO], body="""
Flor, Facu: les cuento que llevamos 26 reservas de torre 2 desde el lanzamiento. Martín dice que más de la mitad llegaron por los formularios.

¡Felicitaciones al equipo!

Lorena
""")
    return t


def m03():
    t = Thread("CORREO-M-03", "Pauta Ribera octubre-noviembre (M-03)", labels=lab(JULI, "Pauta"), tipo="pauta",
               ref="M-03",
               nota="M-03: 5.000.000 en octubre y noviembre de 2025. Lorena la aprueba el 1/10.")
    t.add(FLOR, [LORENA], at("2025-09-29", "16:30"), cc=[FACU, JULI],
          att=[drive("Clientes/Grupo Ribera/Pauta/Ribera pauta oct-nov 2025 M-03.xlsx")], body="""
Hola Lorena,

Te paso el plan de pauta para octubre y noviembre: $ 5.000.000 en total, repartidos entre Meta y Google, para sostener las consultas de torre 2 después del lanzamiento. Repetimos los formularios conectados al CRM.

Se refactura al costo con el fee del 10%.

Saludos,
Florencia
""")
    t.add(LORENA, [FLOR], at("2025-10-01", "10:12"), cc=[FACU, JULI], body="""
Flor, aprobada. Que arranque esta semana.

Lorena
""")
    return t


def m04():
    t = Thread("CORREO-M-04", "Plan de pauta Vendimia - Gran Mendoza (v2)", labels=lab(JULI, "Pauta"), tipo="pauta",
               ref="M-04;P-26-02",
               nota="M-04 v2: 4.000.000 del 2/3 al 31/3/2026 en Meta y Google, Gran Mendoza. Ramiro la aprueba el 19/2.")
    t.add(FLOR, [RAMIRO], at("2026-02-18", "15:20"), cc=[AGUS, JULI],
          att=[drive("Clientes/Bodega Cuesta Alta/Pauta/Plan pauta Mendoza Vendimia 2026 - Cuesta Alta v2.xlsx")],
          body="""
Hola Ramiro,

Te mando la v2 del plan de pauta para Vendimia: $ 4.000.000 en Meta y Google, del 2/3 al 31/3, en Gran Mendoza. Más peso en las visitas a la bodega y en el lanzamiento de Primer Corte.

Se factura aparte, al costo más el fee del 10%.

Saludos,
Florencia
""")
    t.add(RAMIRO, [FLOR], at("2026-02-19", "12:05"), cc=[AGUS, JULI], body="""
Florencia, aprobada. Esta vez sí.

Ramiro
""")
    return t


def ribera_190():
    t = Thread("CORREO-RIBERA-190", "Día del Trabajador de la Construcción - dato de personas en obra",
               labels=lab(JULI, "Clientes"), tipo="cuenta", ref="R3;2026-07",
               nota="Post del 22/7/2026: Paula Iriarte confirma 190 personas en obra (140 en torre 2 y 50 en Quilmes).")
    t.add(FACU, [LORENA], at("2026-07-15", "11:20"), cc=[JULI], body="""
Hola Lorena,

Para el post del Día del Trabajador de la Construcción (22/7) usamos el dato que nos pasaste: 190 personas trabajando en torre 2 y en Ribera Sur. ¿Lo podés confirmar con Paula antes de que lo programemos?

Facundo
""")
    t.add(LORENA, [PIRIARTE], at("2026-07-15", "12:02"), cc=[FACU, JULI], kind="fwd", body="""
Paula, ¿me confirmás el número? Va en un post.

Lorena
""")
    t.add(PIRIARTE, [LORENA], at("2026-07-16", "09:40"), cc=[FACU, JULI], body="""
Sí, ok: 140 en torre 2 y 50 en Quilmes. 190 en total, contando contratistas.

Paula
""")
    return t


def ombu_puelche():
    t = Thread("CORREO-OMBU-PUELCHE", "Charla de soldadura con Puelche", labels=lab(JULI, "Clientes"), tipo="cuenta",
               ref="R4",
               nota="Charla de soldadura de Electrodos Puelche en el depósito de Ombú el jueves 25/9/2025; va en el "
                    "newsletter de septiembre. Asisten 45 soldadores.")
    t.add(HECTOR, [FACU], at("2025-09-08", "10:15"), cc=[JULI], body="""
Facundo, buen día.

El jueves 25 a las 18 viene un técnico de Electrodos Puelche a dar una charla de soldadura en el depósito, para nuestros clientes de talleres. ¿Lo podemos meter en el newsletter de septiembre? Cupo de 50 personas, con inscripción por WhatsApp.

Si pueden mandar a alguien a sacar fotos, mejor.

Héctor
""")
    t.add(FACU, [HECTOR], at("2025-09-08", "11:30"), cc=[JULI], body="""
Héctor, buenísimo. Va en el newsletter de septiembre, junto con los discos Ombú Pro y el saludo del Día de la Industria. Ese jueves va Lucía a sacar fotos y hacer historias.

¿Puelche nos pasa la tabla de amperajes que van a usar? Da para un carrusel después.

Facundo
""")
    t.add(HECTOR, [FACU], at("2025-09-26", "09:05"), cc=[JULI], body="""
Facundo, vinieron 45 soldadores, un éxito. La tabla te la mando cuando me la pase el técnico.

Héctor
""")
    return t


# =================================================================== project deliveries (Glaciar, Lupular)
def glaciar_kit():
    t = Thread("CORREO-GLACIAR-KIT", "Entrega campaña invierno 2026 - material completo", labels=lab(JULI, "Clientes"),
               tipo="cuenta", ref="P-26-05",
               nota="Entrega del 10/6/2026 (reels, piezas ES/PT, kit bilingüe para agencias). Lorena Vidal manda el kit a 52 "
                    "agencias de Argentina y Brasil el martes 16/6 (el lunes 15 fue feriado).")
    t.add(FACU, [FIBANEZ, LVIDAL], at("2026-06-10", "16:45"), cc=[JULI], body="""
Hola Facundo y Lorena,

Les dejo en la carpeta compartida «TG_INVIERNO26_ENTREGA» todo el material de la campaña «Tres días de silencio»:

- 8 reels con subtítulos en español, portugués e inglés.
- 12 piezas estáticas en español y portugués.
- El kit para agencias: piezas editables, flyer de tarifas en pesos y en reales, el mapa ilustrado del combo y el video para vendedores de 6 minutos.
- Los banners y módulos del combo para el sitio, que ya tiene su proveedor web.

Mañana Caro les manda la factura del saldo. Fue un gusto, de verdad.

Facundo
""")
    t.add(LVIDAL, [FACU], at("2026-06-16", "18:30"), cc=[FIBANEZ, JULI], body="""
Facu, te cuento que hoy mandé el kit a 52 agencias de Argentina y Brasil (ayer era feriado, así que salió hoy). Ya me respondieron tres de São Paulo pidiendo tarifas de grupo.

¡Gracias!
Lorena
""")
    return t


def lupular_reels():
    t = Thread("CORREO-LUPULAR-REELS", "Mosqueta - reels de lanzamiento para aprobar", labels=lab(JULI, "Clientes"),
               tipo="cuenta", ref="P-26-14",
               nota="Prueba de la Mosqueta en el taproom el 20/10/2026 (se filma la primera tirada); Nahuel aprueba los 3 "
                    "reels el 22/10; entrega completa el 23/10. Reels programados para el 27/10, 30/10 y 6/11.")
    t.add(AGUS, [NAHUEL], at("2026-10-21", "17:30"), cc=[MALENA, JULI], body="""
Hola Nahuel y Male,

Les dejo los 3 reels de la Mosqueta para aprobar (link en la carpeta de siempre):

1. «La que juntamos en abril»: la cosecha en los faldeos con el material de ustedes y la fábrica. Sale el martes 27.
2. «Primera tirada en el taproom»: lo que filmamos ayer en la prueba, con Male en la canilla. Sale el viernes 30, el día de la presentación.
3. «Llega a los 18 bares»: latas y barriles saliendo de la fábrica. Sale el viernes 6/11.

Si nos dan el OK mañana, el viernes les entregamos todo.

Agus
""")
    t.add(NAHUEL, [AGUS], at("2026-10-22", "20:10"), cc=[MALENA, JULI], body="""
Aprobados los tres. El de la canilla quedó tremendo.

Nahuel
""")
    t.add(AGUS, [NAHUEL], at("2026-10-23", "16:15"), cc=[MALENA, JULI], body="""
Genial! Entonces les entrego todo en la carpeta «MOSQUETA_ENTREGA»: los 3 reels programados, las 8 piezas para bares y vía pública, posavasos, pizarra, afiche A3 y el menú de maridaje con los platos de Male. La etiqueta ya la tiene la imprenta de latas desde el 25/9.

¡Que salga bárbara la presentación del 30!

Agus
""")
    return t


# =================================================================== Clínica Sonrisa Norte: grillas and quarterly reports
_SN = "Clientes/Clínica Sonrisa Norte"
_CDOC = {}
with open(os.path.join(V, "clientes_documentos.csv"), encoding="utf-8-sig") as _f:
    for _r in csv.DictReader(_f):
        _CDOC[_r["archivo"]] = _r

# (grilla month, sent, approved, comment by Andrés)
_SN_GRILLAS = [
    ("2025-04", ("2025-03-25", "16:20"), ("2025-03-28", "12:40"),
     "Aprobada. Como siempre, el 2/4 no publiquen nada. Para los testimonios de abril, Romina ya tiene los consentimientos."),
    ("2025-07", ("2025-06-24", "17:05"), ("2025-06-27", "13:15"), None),
    ("2025-10", ("2025-09-25", "16:40"), ("2025-09-29", "11:50"),
     "Aprobada. Bien que marquen las que necesitan firma; Romina ya las está pidiendo para el 17/10."),
    ("2026-01", ("2025-12-26", "11:30"), ("2025-12-30", "10:20"),
     "Aprobada. Los sábados todavía no los anuncien: lo hacemos en marzo, cuando estén confirmados los profesionales."),
    ("2026-04", ("2026-03-27", "15:10"), ("2026-03-31", "12:30"),
     "Aprobada. La bienvenida de la Dra. Quintana, el 7/4 como proponen."),
    ("2026-07", ("2026-06-23", "16:35"), ("2026-06-26", "13:05"),
     "Aprobada. Turnos de mañana para chicos del 20 al 31/7 y el sábado 25. Los consentimientos de Ana y Ricardo ya están firmados."),
    ("2026-10", ("2026-09-24", "17:20"), ("2026-09-29", "12:10"),
     "Aprobada. El Día del Odontólogo con la foto de los seis, como el año pasado."),
]
_MES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre",
        "diciembre"]


def _sn_grilla(ym):
    y, mth = ym.split("-")
    return f"{_SN}/Grillas/{y}/Grilla Sonrisa Norte {mth}-{y}.xlsx"


def sonrisa_grillas():
    out = []
    for ym, sent, ok, comment in _SN_GRILLAS:
        y, mth = ym.split("-")
        mes = _MES[int(mth) - 1]
        rel = _sn_grilla(ym)
        n = int(_CDOC[rel]["planificadas"])
        t = Thread(f"CORREO-SONRISA-GRILLA-{ym}", f"Grilla Sonrisa Norte {mes} {y} - para aprobar",
                   labels=lab(JULI, "Clientes"), tipo="grilla", ref=f"R6;{ym}",
                   nota=f"Grilla de {mes} {y} ({n} piezas), aprobada por Andrés Villar el {D.pdate(ok[0]).strftime('%d/%m/%Y')}."
                   + (" Dos piezas quedan sin aprobar (carrusel «El consultorio infantil por dentro» del 24/7 y post "
                      "«¿Atienden obras sociales y prepagas?» del 29/7) y pasan al 5/8 y al 7/8." if ym == "2025-07" else ""))
        marked = "" if ym < "2025-10" else (" Como acordamos, marcamos en la columna de notas las piezas que necesitan "
                                             "consentimiento firmado o revisión de Romina.")
        t.add(AGUS, [ANDRES], at(*sent), cc=[JULI], att=[drive(rel)], body=f"""
Hola Andrés, ¿cómo estás?

Te mando la grilla de {mes}: {n} piezas entre posts, carruseles e historias.{marked}

¿Nos la aprobás antes de fin de mes? Así programamos con tiempo.

Saludos,
Agustina
""")
        if ym != "2025-07":
            t.add(ANDRES, [AGUS], at(*ok), cc=[JULI], body=comment)
        else:
            t.add(ANDRES, [AGUS], at(*ok), cc=[JULI], body="""
Agustina, aprobada salvo dos piezas:

- El carrusel «El consultorio infantil por dentro» (24/7): Romina todavía no tiene las autorizaciones de los padres para las fotos.
- El post «¿Atienden obras sociales y prepagas?» (29/7): tenemos que definir qué coberturas nombramos. Lo veo con Romina y te aviso.

El resto, ok.
""")
            t.add(AGUS, [ANDRES], at("2025-07-22", "10:30"), cc=[JULI], body="""
Andrés, ¿cómo vienen las autorizaciones y lo de las coberturas? El carrusel está programado para el jueves 24 y el post para el martes 29. Si no llegan, los pasamos a agosto.

Agustina
""")
            t.add(ANDRES, [AGUS], at("2025-07-31", "18:45"), cc=[JULI], body="""
Agustina, perdón, julio fue una locura con las vacaciones. Ya están las autorizaciones y la lista de coberturas que pasó Romina. Las dos aprobadas, pero ya se les pasó la fecha.
""")
            t.add(AGUS, [ANDRES], at("2025-08-01", "09:40"), cc=[JULI], body="""
No hay problema, Andrés. Las sumamos a la grilla de agosto: el carrusel sale el martes 5 y el post el jueves 7. La grilla de agosto queda con 12 piezas.

Agustina
""")
        out.append(t)
    return out


_SN_REP = [("Q1 2025", ("2025-04-04", "12:30")), ("Q2 2025", ("2025-07-04", "11:45")), ("Q3 2025", ("2025-10-08", "16:10")),
           ("Q4 2025", ("2026-01-09", "12:05")), ("Q1 2026", ("2026-04-09", "15:30")), ("Q2 2026", ("2026-07-06", "12:20")),
           ("Q3 2026", ("2026-10-05", "17:00"))]


def sonrisa_reportes():
    out = []
    for q, when in _SN_REP:
        y = q.split()[1]
        rel = f"{_SN}/Reportes/{y}/Reporte trimestral Sonrisa Norte {q}.pdf"
        r = _CDOC[rel]
        assert r["nota"].endswith(when[0]), (q, r["nota"])
        extra = ""
        if q == "Q3 2025":
            extra = ("\n\nEn la página 3 explicamos las dos piezas de julio que pasaron a agosto. Desde octubre marcamos en la "
                     "grilla las que necesitan consentimiento, para que Romina las pida con tiempo.")
        t = Thread(f"CORREO-SONRISA-REP-{q.replace(' ', '-')}", f"Reporte trimestral Sonrisa Norte {q}",
                   labels=lab(JULI, "Clientes"), tipo="reporte", ref=f"R6;{q}",
                   nota=f"Reporte trimestral {q}, enviado el {D.pdate(when[0]).strftime('%d/%m/%Y')}: {r['publicadas']} piezas "
                        f"publicadas de {r['planificadas']} planificadas, alcance {D.num(int(r['alcance']), 0)}, "
                        f"interacciones {D.num(int(r['interacciones']), 0)}, {D.num(int(r['seguidores']), 0)} seguidores.")
        t.add(AGUS, [ANDRES], at(*when), cc=[JULI], att=[drive(rel)], body=f"""
Hola Andrés,

Te mando el reporte del trimestre ({q}). Lo principal:

- {r['publicadas']} piezas publicadas de {r['planificadas']} planificadas.
- Alcance: {D.num(int(r['alcance']), 0)} cuentas.
- Interacciones: {D.num(int(r['interacciones']), 0)}.
- Seguidores al cierre: {D.num(int(r['seguidores']), 0)} entre Instagram y Facebook.{extra}

En la última página están las fechas del próximo trimestre y lo que necesitamos de la clínica. Lo repasamos en la reunión mensual.

Saludos,
Agustina
""")
        out.append(t)
    return out


# =================================================================== Andina: video for the sales convention (P-25-03)
def andina_video_conv():
    t = Thread("CORREO-AND-VIDEO-CONV", "Video para la convención de ventas", labels=lab(JULI, "Clientes", VALE, "Clientes"),
               tipo="cuenta", ref="P-25-03",
               nota="El 15/4/2025 Silvina pide un video para la convención de ventas OTC del 5/6. Valeria lo aprueba sin cargo "
                    "el 16/4. 3D de los packs, locución y rodaje en una farmacia de Munro el 27/5.")
    t.add(SILVINA, [JULI], at("2025-04-15", "12:10"), body="""
Julieta, buenas tardes.

Una consulta. El 5 de junio tenemos la convención de ventas OTC y Gabriel quiere presentar la línea nueva con un video de 2 o 3 minutos: los packs nuevos en 3D, cómo quedan en la góndola de una farmacia y el sistema de colores por necesidad.

Sé que no estaba en la propuesta. ¿Lo pueden hacer? ¿Qué costo tendría?

Saludos,
Silvina
""")
    t.add(JULI, [VALE], at("2025-04-15", "13:05"), kind="fwd", reply_to=0, body="""
Vale, mirá lo que pide Silvina. No está en la propuesta. Producción: el 3D de los packs (Marcos), una locución y media jornada de rodaje en una farmacia. Calculo unos 2,5 M de costo externo más nuestras horas.

Mi sugerencia: hacerlo sin cargo. La segunda etapa (Sueñandi y Andiflex Spray) se define después de la convención.

Juli
""")
    t.add(VALE, [JULI], at("2025-04-16", "08:40"), reply_to=1, sig=False, body="""
Ok, sin cargo. Que quede claro en el mail que es una excepción por la convención.

V.
""")
    t.add(JULI, [SILVINA], at("2025-04-16", "10:20"), reply_to=0, body="""
Silvina, buen día.

Lo hacemos, y sin cargo: lo tomamos como parte del lanzamiento de la línea, por única vez. Video de 2 a 3 minutos con los packs en 3D, locución y una escena en una farmacia de Munro, si nos consiguen una que nos deje filmar antes de abrir.

Para llegar al 5/6 necesitaríamos la farmacia confirmada para fines de mayo.

Saludos,
Julieta
""")
    return t


def threads():
    out = [ct_r8_2025(), ct_r2_2025(), ct_r7_2025(), ct_r8_2026(), adenda_r2(), ct_r2_2026(), renov_r1_2027()]
    out += ocs()
    out += [acta_p25_03(), acta_p25_04(), acta_p25_08(), acta_p25_10(), acta_p26_01(), acta_p26_04(), acta_p26_08(),
            acta_p26_10(), acta_p26_13()]
    out += [lac_kv_2025(), andina_video_conv(), m02(), lac_grilla_2026_05(), lac_legales_dn26(), m06(),
            ca_pauta_mza_2025(), ca_20mil(), m01(), m03(), m04(), ribera_190(), ombu_puelche(), glaciar_kit(),
            lupular_reels()]
    out += sonrisa_grillas()
    out += sonrisa_reportes()
    return out
