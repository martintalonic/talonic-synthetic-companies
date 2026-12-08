# Trampas y datos para validar · Carpetas de clientes · Brote Sur

> Clave de respuestas. No se sube a Talonic. Generado por `d01/cli_all.py`: el motor está en `d01/clientes.py`, `d01/cli_banks.py` y `d01/cli_docs.py`; los contenidos de cada abono, en `d01/cb_r1.py` … `cb_r8.py`; los planes de medios, en `d01/cli_pauta.py` (M-05 en `clientes.py`); los documentos de proyecto, en `d01/cp_a.py` (2025) y `d01/cp_b.py` (2026). Todo sale de la verdad (`contratos_abono.csv`, `abonos_mensuales.csv`, `proyectos.csv`, `pauta.csv`, `comprobantes_emitidos.csv`, `comprobantes_recibidos.csv`, `reuniones.csv`, `hechos_correo.csv`).
>
> Dos tablas nuevas en `verdad/`: `clientes_documentos.csv` (una fila por archivo, con las cifras que muestra) y `entregables.csv` (una fila por pieza de cada grilla, 3.037 filas).

## 1. Qué hay

301 archivos en `Archivos - Google Drive/Clientes/<cliente>/`: 190 Excel, 101 PDF (958 páginas) y 10 Word.

| Tipo | Cantidad | Dónde |
|---|---:|---|
| Grillas de contenidos mensuales (xlsx: hoja del mes, Resumen, Fechas clave) | 169 | `<cliente>/Grillas/<año>/` |
| Reportes de redes (PDF de 12 a 14 páginas) | 70 | `<cliente>/Reportes/<año>/` |
| Planes de medios (xlsx: Plan, Resumen y refacturación, Flighting, Control tarjeta, Versiones) | 6 | `<cliente>/Pauta/` |
| Briefs, uno por proyecto | 31 | `<cliente>/<carpeta del proyecto>/` |
| Seguimientos de proyecto (xlsx: Cronograma, Entregables, Costos y pestañas propias) | 15 | ídem |
| Actas de entrega y remitos firmados (escaneados) | 10 | ídem |

| Cliente | Grillas | Período | Reportes |
|---|---:|---|---|
| R1 Lácteos del Plata | 23 | ene 2025 – nov 2026 | 22 mensuales (ene 2025 – oct 2026) |
| R2 Bodega Cuesta Alta | 20 | abr 2025 – nov 2026 | 19 mensuales (abr 2025 – oct 2026) |
| R3 Grupo Ribera | 23 | ene 2025 – nov 2026 | 22 mensuales |
| R4 Ferretería Ombú | 19 | ene 2025 – jul 2026 | no tiene (el contrato no lo incluye) |
| R5 Tienda Maleva | 23 | ene 2025 – nov 2026 | no tiene |
| R6 Clínica Sonrisa Norte | 23 | ene 2025 – nov 2026 | 7 trimestrales (Q1 2025 – Q3 2026) |
| R7 Cervecería Lupular | 15 | sep 2025 – nov 2026 | no tiene |
| R8 Fundación Puentes Verdes | 23 | ene 2025 – nov 2026 | no tiene |

- **Reportes que faltan a propósito.**
  - No hay reporte de noviembre 2026: se manda en los primeros días de diciembre y los datos terminan el 30/11.
  - Tampoco hay reporte Q4 2026 de Sonrisa Norte.
  - La fecha de envío de cada reporte está en la columna `nota` de `clientes_documentos.csv`.
- **Los nombres de archivo no siguen ninguna regla.** Cada cuenta nombra a su manera:
  - `Grilla Lácteos MARZO 2026.xlsx`
  - `CA_grilla_04-2025.xlsx`
  - `Grilla Ribera - Abril 2025.xlsx`
  - `OMBU grilla 01.2025.xlsx`
  - `Maleva - contenidos Noviembre 2026.xlsx`
  - `Grilla Sonrisa Norte 07-2025.xlsx`
  - `LUPULAR_grilla_DICIEMBRE2025.xlsx`
  - `Puentes Verdes - grilla abril 2025.xlsx`

  Con los reportes pasa lo mismo: `Reporte mensual Lácteos del Plata - marzo 2026.pdf`, `Ribera - Reporte de redes abril 2025.pdf`, `Reporte trimestral Sonrisa Norte Q3 2025.pdf`.
- **Carpetas por nombre de fantasía.** Las de los clientes usan el nombre de fantasía y las de los proyectos, el nombre que les puso el equipo, no el de `proyectos.csv`. Por ejemplo, P-26-13 está en `Andina Farma/Dermandi - packaging` y P-25-06 en `Northfield Outdoor (USA)/Spring 2026 catalog`.

## 2. Cómo leer una grilla

- **Una fila por pieza.**
  - Columnas: N°, Fecha, Día, Hora, Red, Formato, Pilar, Tema, Copy, Hashtags, Visual, Resp., Estado, Aprobación cliente, Comentarios del cliente, Alcance IG, Interacciones, Reproducciones (solo reels) y Notas.
  - "Historias" es un set de 3 stories y cuenta como **una** pieza.
  - Ombú tiene además un "Newsletter" por mes.
- **Las filas de campaña no son del abono.**
  - Siete proyectos ponen sus piezas en la misma grilla del mes (sección 4). Esas piezas se facturan con el proyecto, no con el abono.
  - Si se cuentan todas las filas del mes, Lácteos de febrero 2025 tiene 42 piezas, cuando el contrato dice 26. La hoja Resumen separa el abono (Piezas, Reels, Total) de la fila "Campaña Verano a sorbos (fuera del abono)".
- **Estados posibles: "Publicado", "Sin aprobación" y "Pausado".** Solo las piezas en "Publicado" tienen métricas.
- **Reposts.**
  - 501 filas repiten un tema que ya salió hace 11 meses o más. Llevan la nota "Repost: ya salió el dd/mm/aa (actualizar fecha y precios si aplica)" y en `entregables.csv` están marcadas con `repost = 1`.
  - Por cliente: R1 137, R3 86, R5 80, R2 73, R8 45, R6 42, R4 29 y R7 9.
  - Todos son de 2026, salvo cuatro de diciembre de 2025: tres de Ribera y uno de Puentes Verdes.
  - Son piezas nuevas en la grilla, aunque el tema se repita: no hay que descontarlas del alcance entregado.
- **Las métricas cuadran entre documentos.**
  - El alcance IG, las interacciones y los seguidores del Resumen de cada grilla son los mismos que muestra el reporte de ese mes, y los mismos de `clientes_documentos.csv`.
  - La columna `seguidores` suma todas las redes del cliente.

## 3. Lo prometido, lo entregado y lo facturado

| Cliente | Contrato (`contratos_abono.csv`) | Filas del abono por mes en la grilla | Lo que hay que ver |
|---|---|---|---|
| R1 Lácteos | 20 piezas + 6 reels | 26; **28 desde marzo 2026** | 8 reels por mes desde marzo 2026 (+2 de la serie «30 segundos»), con el mismo fee |
| R2 Cuesta Alta | CT-R2-2025: 16 + 4 reels · CT-R2-2026: 16 + 5 reels | 20; 21 en feb–mar 2026; 21 desde abr 2026 | Adenda 1 (DOC-032): +1 reel en feb–mar 2026 sin cambio de precio |
| R3 Ribera | 24 piezas | 24 | El abono no tiene reels: todos los reels de Ribera son de campaña |
| R4 Ombú | 12 piezas + newsletter | 13 | Newsletter N° 33 (ene 2025) a N° 51 (jul 2026). No hay grilla de agosto 2026 |
| R5 Maleva | 16 piezas + 4 reels | 20 | Noviembre 2026: 11 piezas pausadas |
| R6 Sonrisa Norte | 10 piezas | 10; 12 en agosto 2025 | 2 piezas de julio 2025 sin aprobación pasan a agosto |
| R7 Lupular | 12 piezas + 3 reels | 15 | Campaña P-26-14 aparte |
| R8 Puentes Verdes | 8 piezas | 8 | — |

En total hay 2.926 piezas del abono planificadas y 2.913 publicadas. Las 13 que faltan son las 11 pausadas de Maleva y las 2 sin aprobación de Sonrisa Norte en julio 2025; esas 2 salen igual en agosto, como piezas de agosto. Más 111 piezas de campaña.

### R1 Lácteos: 8 reels por el precio de 6

- **El acuerdo.** El 24/02/2026 Lácteos pide 2 reels más por mes y Agustina acepta sin cambiar el fee ni consultar (`reuniones.csv` MEET-06 y `hechos_correo.csv` H11). No hay adenda.
- **Desde marzo 2026:**
  - La grilla tiene 28 piezas: 20 + 8 reels.
  - Dos de los reels están marcados "Reel adicional" (serie «30 segundos»); en `entregables.csv` llevan `reel_adicional = 1`, 18 filas entre marzo y noviembre.
  - El reporte de marzo 2026 cuenta 8 reels.
- **La factura no cambia.** FA 1404 (2/3/2026) es de 12.623.000 neto, igual que febrero. En julio 2026 sube a 14.299.000 por el ajuste semestral IPC, no por el alcance.

### R2 Cuesta Alta: un reel extra con adenda

- **La adenda.** Adenda 1 a CT-R2-2025 (DOC-032, 15/01/2026): +1 reel en febrero y marzo 2026, a "precio sin cambio (5.872.000 ARS/mes + IVA)".
- **Qué muestran las grillas.** Febrero y marzo 2026 tienen 5 reels; el reel extra sale el 16/2 y el 16/3. Las facturas FA 1396 y FA 1405 son de 5.872.000 cada una.
- **Desde abril 2026.** Con la renovación CT-R2-2026 los 5 reels pasan a ser parte del contrato, con la tarifa +5% (6.166.000).

### R4 Ombú: fin del contrato y factura anulada

- **Fin del contrato.** CT-R4-2022 termina el 31/07/2026 por la nota de rescisión de junio. La última grilla es la de julio 2026 (newsletter N° 51) y no hay grilla de agosto.
- **La factura anulada.**
  - Igual se facturó agosto: FA 1457 del 4/8/2026, 6.322.000 neto.
  - Ombú la rechazó y se anuló con NC 44 del 10/8/2026.
  - La grilla que falta es la prueba de que no hubo servicio en agosto.

### R5 Maleva: pausa por falta de pago, factura completa

- **Fechas.** La grilla de noviembre 2026 tiene 20 piezas planificadas. Hasta el 13/11 salieron 9 (entre ellas el CyberMonday, del 2 al 4/11).
- **Las 11 piezas pausadas.** Del 16/11 en adelante están en "Pausado", con la nota "Pausado por falta de pago (aviso de Facundo a Martina, 13/11)". Incluyen:
  - la guía de regalos de Fiestas;
  - las 3 piezas de Black Friday (25, 27 y 28/11);
  - 2 de los 4 reels.
- **La factura.** Noviembre se facturó entero: FA 1483 del 3/11/2026, 4.771.000 neto, impaga. Una conciliación que compare lo facturado con lo publicado encuentra 11 piezas facturadas sin entregar.

### R6 Sonrisa Norte: aprobación tardía

- **Julio 2025.** La grilla tiene 10 piezas; 8 publicadas y 2 "Sin aprobación":
  - el carrusel "El consultorio infantil por dentro" (24/7);
  - el post "¿Atienden obras sociales y prepagas?" (29/7).
- **Agosto 2025.** Esas 2 salen el 5/8 y el 7/8, con la nota "Pasa de julio (no se aprobó a tiempo)". La grilla de agosto tiene 12 filas (10 + 2).
- **La factura.** Julio se facturó completo: FA 1337, 2.785.000.
- **El reporte.** El Q3 2025 (enviado el 8/10/2025) lo explica.

## 4. Campañas dentro de las grillas (se facturan aparte)

| Proyecto | Cliente | Filas | Reels | Fechas en la grilla | Facturas (anticipo + saldo, neto c/u) |
|---|---|---:|---:|---|---|
| P-25-01 Verano 2025 bebibles | R1 | 16 | 4 | 3/2 – 27/2/2025 | FA 1292 + FA 1301 · 10.150.000 |
| P-25-07 Ribera Norte torre 2 | R3 | 21 | 3 | 14/7 – 29/8/2025 | FA 1328 + FA 1351 · 15.400.000 |
| P-25-09 Sin Lactosa | R1 | 21 | 5 | 25/8 – 30/9/2025 | FA 1346 + FA 1361 · 13.300.000 |
| P-26-02 Vendimia 2026 | R2 | 14 | 4 | 23/2 – 30/3/2026 | FA 1403 + FA 1415 · 10.500.000 |
| P-26-03 Ribera Sur | R3 | 25 | 4 | 20/4 – 31/5/2026 | FA 1411 + FA 1434 · 18.200.000 |
| P-26-09 Día del Niño 2026 | R1 | 11 | 3 | 27/7 – 16/8/2026 | FA 1443 + FA 1460 · 11.200.000 |
| P-26-14 Lupular Mosqueta | R7 | 3 | 3 | 27/10 – 6/11/2026 | FA 1469 + FA 1479 · 3.800.000 |

- **Cómo distinguirlas.** Las filas de campaña llevan en Notas "Campaña <nombre> (P-xx-xx) - se factura aparte", y en `entregables.csv`, `campaña = P-xx-xx`.
- **Lupular Mosqueta.** Las 8 piezas para bares de P-26-14 no van en la grilla, porque no son de redes.

## 5. Planes de medios

| Plan | Archivo | Proyecto | Meta | Google | Inversión | Refacturado | Factura |
|---|---|---|---:|---:|---:|---:|---|
| M-01 | `Grupo Ribera/Pauta/Plan medios Ribera Norte T2 - agosto 25 (v3 OK Lorena).xlsx` | P-25-07 | 2.600.000 | 1.600.000 | 4.200.000 | 4.200.000 | FA 1356 (2/9/2025) · 4.620.000 |
| M-02 | `Lácteos del Plata/Pauta/PLAN DE MEDIOS SIN LACTOSA LDP M-02 v2 final.xlsx` | P-25-09 | 3.600.000 | 2.400.000 | 6.000.000 | 6.000.000 | FA 1366 (3/10/2025) · 6.600.000 |
| M-03 | `Grupo Ribera/Pauta/Ribera pauta oct-nov 2025 M-03.xlsx` | — (del abono) | 3.000.000 | 2.000.000 | 5.000.000 | 5.000.000 | FA 1384 (2/12/2025) · 5.500.000 |
| M-04 | `Bodega Cuesta Alta/Pauta/Plan pauta Mendoza Vendimia 2026 - Cuesta Alta v2.xlsx` | P-26-02 | 2.500.000 | 1.500.000 | 4.000.000 | 4.000.000 | FA 1419 (6/4/2026) · 4.400.000 |
| M-05 | `Grupo Ribera/Pauta/Plan de medios M-05 Ribera Sur v3 (aprobado).xlsx` | P-26-03 | 11.000.000 | 7.000.000 | 18.000.000 | **14.000.000** | FA 1429 (5/5/2026) · 15.400.000 |
| M-06 | `Lácteos del Plata/Pauta/Plan de medios Día del Niño LDP 2026 (M-06) v2 aprobado.xlsx` | P-26-09 | 4.500.000 | 3.000.000 | 7.500.000 | 7.500.000 | FA 1465 (1/9/2026) · 8.250.000 |

- **Cómo se arma cada factura.** El importe es lo refacturado + 10% de fee de gestión. La hoja "Resumen y refacturación" muestra la cuenta.
- **"Control tarjeta".** Tiene los cargos de la tarjeta de la empresa (Meta el 25 y Google el 26 de cada mes). Suman la inversión total.
- **M-05.** Se invirtieron 18.000.000 en dos tandas.
  - La T1 (14.000.000) se refacturó el 5/5/2026.
  - La T2 (4.000.000, activada el 27/5) figura en "Control tarjeta" como "Pendiente de refacturar", con la nota "Flor: armar factura T2 con el fee el 1/6". Nunca se facturó.
  - Es la pauta no refacturada de la ficha (§7).
- **M-02.** La tanda T1 tenía que facturarse el 1/9/2025, pero salió el 3/10 junto con la T2 ("Facturada 03/10 (junto con T2)"). Quien busque una factura de pauta de septiembre no la va a encontrar.
- **M-06.** Los cargos de la tarjeta son del 25 y 26/7/2026, antes de que salga la campaña (27/7).
- **M-03.** Es pauta del abono de Ribera, sin proyecto.

## 6. Documentos de proyecto

### Briefs (31, uno por proyecto)

Todos tienen fecha anterior a la primera propuesta de su proyecto (`propuestas.csv`).

| Formato | Cantidad | Detalle |
|---|---:|---|
| PDF en hoja membretada del cliente | 12 | Empresas con área de marketing |
| Word del cliente | 10 | Incluye Northfield en inglés y Mar Abierto en castellano de España |
| Brief interno de Brote Sur, exportado a PDF | 9 | Clientes chicos: lo escribe la cuenta después de la llamada |

**El monto del brief es el techo del cliente, no el del proyecto:**

| Proyecto | Lo que dice el brief | Neto aceptado (`proyectos.csv`) |
|---|---|---:|
| P-25-01 | Producción hasta ARS 20.500.000 | 20.300.000 |
| P-25-07 | hasta ARS 31.000.000 + IVA, sin pauta y sin renders | 30.800.000 |
| P-25-09 | Producción hasta ARS 27.000.000 + pauta hasta 6.000.000 | 26.600.000 + M-02 |
| P-25-11 | hasta ARS 16.000.000 + IVA, con impresión y envío | 15.400.000 |
| P-26-02 | Hasta ARS 21.000.000 + pauta 4.000.000 | 21.000.000 + M-04 |
| P-26-16 | hasta $ 14.000.000 + IVA | 13.400.000 (en curso) |
| P-25-06 · P-25-12 · P-26-06 · P-26-15 | USD 18–22k · USD 20–24k · hasta USD 16k · alrededor de USD 14k | USD 18.000 · 22.000 · 16.000 · 14.000 |

### Seguimientos (15)

Los proyectos con seguimiento son P-25-01, 02, 03, 04, 07, 09, 11 y 14, y P-26-02, 03, 05, 08, 09, 12 y 13. Cada uno tiene:
- la pestaña Cronograma, con 20 a 25 hitos con fecha planificada y real;
- la pestaña Entregables;
- la pestaña Costos. Ahí cada compra del proyecto (`comprobantes_recibidos.csv`) lleva una nota que la explica, y aparecen la facturación y el margen.

Algunos tienen pestañas propias:
- Andina: SKU;
- Alameda: Piezas;
- Ribera: Renders y Pauta;
- Pulso: Sedes.

### Actas y remitos (10)

Cada acta está firmada antes de la factura del saldo, como dicen sus observaciones:

| Proyecto | Firma del acta | Factura del saldo |
|---|---|---|
| P-25-03 Andina, packaging OTC | 13/06/2025 | FA 1330 · 17/06/2025 |
| P-25-04 Hotel Alameda, rebranding | 09 y 10/07/2025 | FA 1338 · 11/07/2025 |
| P-25-08 Coop. La Unión, Memoria 2024 | 31/07/2025 | FA 1342 · 01/08/2025 |
| P-25-10 Café Alfaro | 31/10/2025 | FA 1372 · 03/11/2025 |
| P-25-11 Norte Grande, POP (remito del expreso) | 05/11/2025 | ver ficha §7: entrega tarde y NC parcial |
| P-26-01 Colegio Los Aromos | 30/04/2026 | FB 231 · 04/05/2026 |
| P-26-04 Estudio Ferrari | 12/06/2026 | FA 1442 · 16/06/2026 |
| P-26-08 Kunan Tech | 15/09/2026 | FA 1470 · 16/09/2026 (**impaga**) |
| P-26-10 Coop. La Unión, Memoria 2025 | 24/07/2026 | FA 1451 · 27/07/2026 |
| P-26-13 Andina, Dermandi | 27/11/2026 | FA 1486 · 30/11/2026 (impaga) |

El DNI de cada firmante es el mismo en las actas y en los contratos.

## 7. Datos que cambian entre documentos (y cuál vale)

- **Fecha de aprobación vs. fecha de la OC.**
  - Los seguimientos separan el día en que el cliente aprobó la propuesta del día en que llegó la OC. La factura del anticipo salió entre las dos (trampa de `trampas_arca_retenciones.md` §5).
  - P-25-01: aprobación 13/1/2025, anticipo FA 1292 del 14/1, OC-4500119415 del 16/1.
  - P-26-03: aprobación 20/3/2026, anticipo FA 1411 del 23/3, OC 2026-00231 del 26/3.
  - P-26-09: aprobación 23/6/2026, anticipo FA 1443 del 24/6. La OC-4500123524 tiene fecha sábado 27/6 y llegó el 29/6.
  - La fecha que vale para `proyectos.csv` (`accepted`) es la de la aprobación.
- **Alcance recortado en las versiones.** La v2 o v3 aceptada recorta el alcance, y el seguimiento y el acta lo reflejan:
  - P-26-13 Dermandi pasa de 11 a 9 SKU (salen el agua micelar y el contorno de ojos). El acta lista 9.
  - P-26-03 Ribera Sur: renders de 14 a 12, reels de 6 a 4 y piezas de 30 a 22.
  - P-25-10 Café Alfaro: la lata de regalo queda fuera.
- **Renders de Ribera.** Los contrata y paga Grupo Ribera a Estudio Vértice 3D, así que no están en los costos de Brote Sur. La pestaña Renders lo aclara: Brote Sur cobra solo el brief, los encuadres y la revisión.
- **Trabajo sin cargo.** Hay costo en compras y ninguna línea en la facturación:
  - P-25-03: video para la convención de Andina (rodaje 27/5/2025);
  - P-25-08: pruebas de color y 25 ejemplares de presentación;
  - P-26-10: la impresión de la Memoria 2025, gestionada por Brote Sur.
- **Fechas de rodaje.** Coinciden en tres fuentes:
  - el seguimiento;
  - la fecha tentativa del presupuesto de Faro Films;
  - los remitos de Rental Luz y Cámara.

  Por ejemplo:
  - P-26-09: rodaje 14/7/2026 (FF-26-077) y remitos de Rental del 14 y 15/7.
  - P-25-02: dos jornadas en Perdriel el 27 y 28/2/2025, con viáticos de Faro incluidos. Los packshots en estudio fueron el 12/3, con remito de Rental del 12/3.
- **Imprenta de P-26-13.** El presupuesto 7902 de Gráfica Belgrano (2.524.000 neto) son 30 juegos de maquetas de 9 SKU, más pruebas de color. La tirada real la imprime el proveedor de envases de Andina.

## 8. Preguntas con respuesta exacta

| Pregunta | Respuesta |
|---|---|
| ¿Cuántos reels por mes del abono recibió Lácteos desde marzo de 2026 y cuántos dice el contrato? ¿Cambió el fee? | 8 contra 6. El fee no cambió por eso (12.623.000; 14.299.000 desde julio por IPC). |
| ¿Cuántas piezas del abono de Maleva no salieron en noviembre de 2026 y cuánto se facturó ese mes? | 11, pausadas desde el 16/11. FA 1483: 4.771.000 neto + IVA, impaga. |
| ¿Qué piezas de Sonrisa Norte de julio de 2025 se publicaron en agosto? | El carrusel "El consultorio infantil por dentro" (5/8) y el post "¿Atienden obras sociales y prepagas?" (7/8). |
| ¿Cuántas piezas de campaña hay en las grillas y de qué proyectos? | 111 piezas de 7 proyectos (tabla de la sección 4). |
| ¿Cuánto se invirtió en pauta para Ribera Sur y cuánto se refacturó? | 18.000.000 invertidos y 14.000.000 refacturados (FA 1429, 15.400.000 con fee). Quedaron 4.000.000 sin refacturar. |
| ¿Cuál fue el último newsletter que armó Brote Sur para Ombú? | El N° 51, de julio 2026. |
| ¿Hay grilla de Ombú para agosto de 2026? | No. El contrato terminó el 31/7/2026; FA 1457 se anuló con NC 44. |
| ¿Cuántos reportes trimestrales recibió Sonrisa Norte y cuándo se mandó el último? | 7. El Q3 2026 se mandó el 5/10/2026. |
| ¿Cuántas piezas del abono se publicaron en total entre enero de 2025 y noviembre de 2026? | 2.913 de 2.926 planificadas. |
| ¿Cuándo se filmó el spot del Día del Niño 2026? | El 14/7/2026 (fotos el 15/7). |
| ¿Cuántos SKU tiene el packaging Dermandi entregado? | 9. |
| ¿Qué reel extra tuvo Cuesta Alta y con qué documento? | 1 reel por mes en febrero y marzo 2026, con la Adenda 1 a CT-R2-2025 (15/01/2026), sin cambio de precio. |
| ¿Cuánto se le facturó a Lácteos por la pauta del Día del Niño 2026? | FA 1465 del 1/9/2026: 8.250.000 neto (7.500.000 + 10% de fee). |

## 9. Hechos que confirman Gmail y Meet

Los documentos de las carpetas mencionan estos hechos y el correo y las reuniones de Meet dicen lo mismo: cada hilo está en `verdad/correos.csv` y cada reunión en `verdad/reuniones_documentos.csv` (ver `trampas_gmail_meet.md`). Las fechas son de 2025 si no se aclara otra cosa.

- **Lácteos (R1):**
  - Llamada con Gabi el 27/12/2024.
  - Convención de vendedores el 24/1 y rodaje del spot de verano el 23/1, con fotos el 24/1.
  - Silvia Correa (Legales) pide agrandar el sello el 22/1.
  - Sampling en Villa Carlos Paz (15/2) y en Rosario (22/2). Expo Cuenca del 10 al 12/4.
  - Status MEET-17 el 10/7: se adelanta la grilla de agosto.
  - Brief de Sin Lactosa el 2/7 (Natalia Prieto); llamada el 24/7.
  - Gabi aprueba la v2 el 1/8; la OC-4500120791 llega el 4/8.
  - M-02: Gabi aprueba el 6/8 con un reparto 60/40; el Ing. Ferrero (Calidad) valida los textos.
  - Rodaje del 14/8 y fotos del 15/8. Sesión en los tambos el 12 y 13/11.
  - **2026:**
    - Pedido de 2 reels extra el 24/2 (H11, MEET-06).
    - Desde abril, la grilla va con copia al Ing. Ferrero.
    - Rodajes de «Origen» el 15 y 16/4 y el 6/8.
    - El 29/4 Gabi confirma que la serie «30 segundos» sigue.
    - La frutilla vuelve la semana del 11/5.
    - P-26-09:
      - reunión de arranque el 4/6;
      - propuesta el sábado 13/6;
      - M-06 v1 el 19/6;
      - aprobación el 23/6;
      - OC del 27/6 recibida el 29/6;
      - mail de Silvia Correa con la lista de exclusión el 30/6;
      - Gabi aprueba la M-06 el 3/7;
      - guion aprobado el 8/7;
      - rodaje el 14/7;
      - Legales aprueba el spot el 22/7.
- **Cuesta Alta (R2):**
  - Brief de Ramiro el 13/1; directorio el 28/1; llamada el 3/2.
  - El 7/3 Florencia cotiza pauta en Mendoza y no se aprueba. Packshots el 12/3.
  - IG pasa los 20.000 seguidores el 20/5.
  - Feria Vinos del Oeste del 12 al 14/9.
  - **2026:**
    - Llamada del 22/1 (bajar a 21 M, sale la vía pública, el quinto reel pasa al abono); aprobación el 10/2.
    - Adenda 1 firmada el 15/1.
    - Fotos el 17 y 20/2; M-04 aprobada por Ramiro el 19/2; rodaje el 13/3.
    - Propuesta de renovación enviada el 27/2.
- **Ribera (R3):**
  - Lista de espera de torre 2 (312 personas) el 20/5.
  - Llamada el 22/5; Lorena aprueba la v2 el 5/6 y la OC llega el 7/6.
  - Dron el 3/7 (el del 26/6 se suspendió por viento). Rodaje de reels el 29/7.
  - Lorena aprueba la M-01 v3 el 29/7 y la M-03 el 1/10.
  - 26 reservas el 28/8.
  - **2026:**
    - El 3/3 piden bajar de 14 a 12 renders; el directorio recorta el 11/3.
    - Aprobación el 20/3; OC el 26/3.
    - Dron el 14/4.
    - 34 reservas de Ribera Sur el 15/6.
    - Paula confirma 190 operarios en julio.
- **Ombú (R4):**
  - Compras es Marta Quiroga.
  - Charla de soldadura de Puelche el 25/9.
  - Comentario de Héctor en el newsletter N° 51 (julio 2026): el de agosto lo arman ellos con Marta.
- **Maleva (R5):**
  - Aviso de pausa de Facundo a Martina el 13/11/2026.
  - Promos de cada año:
    - Hot Sale del 12 al 14/5/2025 y del 11 al 13/5/2026;
    - CyberMonday del 3 al 5/11/2025 y del 2 al 4/11/2026;
    - Black Friday el 28/11/2025 y el 27/11/2026.
- **Sonrisa Norte (R6):**
  - Fechas de envío de los reportes (sección 1).
  - Aprobación de las grillas que siguen a cada reporte: 28/3, 27/6, 29/9 y 30/12/2025; 31/3, 26/6 y 29/9/2026.
  - Las 2 piezas de julio 2025 que no se aprobaron a tiempo.
- **Lupular (R7):**
  - El 18/8/2026 Nahuel y Malena piden "que no pase de 8 palos".
  - Prueba en el taproom el 20/10, entrega el 23/10 y aprobación de los reels el 22/10.
  - Encuentro Cervecero del 10 al 12/10/2025 y del 9 al 11/10/2026.
- **Proyectos de clientes no abonados:**
  - **Andina:**
    - P-25-03:
      - reunión el 21/2;
      - Compras (Hernán Sciarra) define el alcance el 28/2;
      - el 15/4 Silvina pide el video de la convención;
      - convención el 5/6.
    - P-26-13:
      - pasa a 9 SKU el 7/8/2026;
      - panel con farmacéuticos el 8/10;
      - Regulatorios revisa el 10/11;
      - pruebas de color el 18 y 19/11;
      - Silvina firma el 27/11.
  - **Alameda:**
    - Viaje a Salta el 10 y 11/4.
    - Ruta «Patio» elegida el 6/5.
    - Capacitación a Mónica Guaymás el 8/7.
    - P-26-12: Pilar aprueba el 3/8/2026 y hay viento en Salta el 19/8.
  - **Coop. La Unión:**
    - Conformidad del Estudio Marchetti el 29/7.
    - Entrega en Pergamino el 31/7.
    - P-26-10: Ernesto pide presupuesto el 4/5/2026.
  - **Kunan:** kick-off el 4/6/2026; fotos en Córdoba el 6/8; remito firmado el 15/9.
  - **Glaciar:** reunión el 24/3/2026 (feriado); viaje del 27/4 al 1/5; el kit se manda a 52 agencias el 16/6.
  - **Pulso:** directorio el 7/10 y rodaje en la sede Centro el 7/11.
  - **Northfield:**
    - llamada el 29/4 (Spring catalog);
    - llamadas el 10 y el 14/9/2026 (Holiday 2026).
