# Trampas y datos para validar · Propuestas y presupuestos · Brote Sur

> Clave de respuestas. No se sube a Talonic. Generado por `d01/prop_all.py` (plantillas en `d01/propuestas.py` y `d01/prop_tpl.py`, contenido de cada propuesta en `d01/prop_data.py` y `d01/prop_b0.py` … `prop_b4.py`) a partir de la verdad (`propuestas.csv`, `proyectos.csv`, `clientes.csv`). La relación propuesta → archivo está en `verdad/propuestas_documentos.csv`.

## 1. Qué hay

70 PDF en `Archivos - Google Drive/Propuestas y presupuestos/2025` y `/2026` (las dos de diciembre de 2024 van en la carpeta 2025, porque son de la campaña de verano 2025). Son una por fila de `propuestas.csv`, versiones incluidas.

| | Cantidad |
|---|---:|
| Presentaciones (Google Slides exportado a PDF, 13 a 16 páginas) | 39 (34 en castellano, 5 en inglés para Northfield) |
| Documentos (Google Docs exportado a PDF, 2 a 5 páginas) | 31 |
| Páginas en total | 682 |
| En pesos / dólares / euros | 62 / 5 / 3 |
| Aceptadas / reemplazadas por otra versión / rechazadas / sin respuesta | 31 / 17 / 17 / 5 |

Las escribieron Julieta Sosa (26), Facundo Romero (23) y Agustina Paz (21). Las 55 de más de ARS 10 millones las aprobó Valeria Ponce antes de enviarlas, pero esa aprobación no figura en ningún PDF: queda solo en el correo, que todavía no se generó.

## 2. Qué importe es "el importe"

- `importe_neto` de la verdad es el **Total neto** de la propuesta. En las de pesos, debajo vienen "IVA 21%" y "TOTAL CON IVA": quien lea el número más grande de la página toma un importe 21% más alto.
- Las de USD y EUR (Northfield, Mar Abierto) son exportación, sin IVA. Tienen una sola fila de total, "Total" o "Total (USD)".
- Cada propuesta tiene una línea "Dirección de proyecto y gestión" (o "Project management & coordination" en inglés), sin cantidad ni precio unitario, solo con el subtotal. Es una línea real del presupuesto y suma en el total.
- Cinco propuestas tienen una línea de **bonificación negativa** que resta en el total:

| Propuesta | Línea | Importe | Estado |
|---|---|---:|---|
| PROP-26-01-v1 · Colegio Los Aromos, sitio web | Bonificación institución educativa | −1.125.000 | reemplazada |
| PROP-26-01-v2 · Colegio Los Aromos, sitio web | Bonificación institución educativa | −1.040.000 | aceptada |
| PROP-X-19 · Los Aromos, portal de familias | Bonificación institución educativa | −1.550.000 | rechazada |
| PROP-X-11 · Fundación Puentes Verdes, marca 15 años | Bonificación para organizaciones sin fines de lucro | −1.068.000 | rechazada |
| PROP-26-10-v1 · Coop. La Unión, Memoria 2025 | Bonificación por reutilización de la grilla 2024 | −1.300.000 | aceptada |

  Una extracción que sume solo las líneas positivas da un total más alto que el de la verdad.

## 3. Versiones: qué cambió y cuál vale

15 proyectos tienen más de una versión. La que vale es la última, y es la única "aceptada". Las versiones 2 y 3 traen una tabla o slide "Qué cambió respecto de la v1" (o "de la v2") con la diferencia en pesos y en porcentaje.

| Proyecto | Versiones (fecha · neto) | Archivo de la versión aceptada |
|---|---|---|
| P-25-01 Lácteos, verano 2025 | v1 19/12/24 · 22.426.000 → v2 31/12/24 · 20.300.000 | `Propuesta Lácteos Verano 2025 v2 FINAL.pdf` |
| P-25-02 Cuesta Alta, Vendimia 2025 | v1 21/1 · 18.350.000 → v2 5/2 · 16.800.000 | `Propuesta Cuesta Alta Vendimia 2025 v2.pdf` |
| P-25-03 Andina Farma, packaging OTC | v1 19/2 · 29.418.000 → v2 25/2 · 27.833.000 → v3 3/3 · 25.200.000 | `Andina Farma_Packaging OTC_v3 final.pdf` |
| P-25-04 Hotel Alameda, rebranding | v1 9/3 · 24.880.000 → v2 21/3 · 22.400.000 | `Hotel Alameda_Rebranding_propuesta v2 ajustada.pdf` |
| P-25-06 Northfield, Spring catalog | v1 5/5 · USD 20.000 → v2 12/5 · USD 18.000 | `Northfield_Spring Catalog_proposal_v2.pdf` |
| P-25-07 Ribera Norte, torre 2 | v1 16/5 · 33.514.000 → v2 26/5 · 30.800.000 | `Propuesta Ribera Norte T2 v2 (revisada).pdf` |
| P-25-09 Lácteos, sin lactosa | v1 20/7 · 29.455.000 → v2 26/7 · 26.600.000 | `Propuesta Lácteos Sin Lactosa v2 final.pdf` |
| P-25-10 Café Alfaro, marca y packaging | v1 1/8 · 12.207.000 → v2 9/8 · 10.900.000 | `Propuesta Café Alfaro - marca y packaging v2 FINAL.pdf` |
| P-25-14 Gimnasios Pulso, verano 2026 | v1 5/10 · 13.101.000 → v2 12/10 · 11.800.000 | `Propuesta Pulso 2026 - v2 (ajustada).pdf` |
| P-26-01 Colegio Los Aromos, sitio web | v1 20/1 · 14.615.000 → v2 30/1 · 13.300.000 | `Los Aromos - Propuesta sitio web v2 (ajustada).pdf` |
| P-26-02 Cuesta Alta, Vendimia 2026 | v1 14/1 · 23.069.000 → v2 27/1 · 21.000.000 | `Propuesta Vendimia 2026 Cuesta Alta v2 ok.pdf` |
| P-26-03 Ribera Sur, lanzamiento | v1 27/2 · 43.193.000 → v2 6/3 · 39.378.000 → v3 13/3 · 36.400.000 | `Ribera Sur - propuesta lanzamiento v3 FINAL.pdf` |
| P-26-08 Kunan Tech, lanzamiento de app | v1 17/5 · 32.315.000 → v2 24/5 · 29.400.000 | `Kunan_lanzamiento app_propuesta v2 FINAL.pdf` |
| P-26-11 Mar Abierto, kit de marca de la app | v1 12/6 · EUR 10.000 → v2 24/6 · EUR 9.000 | `Mar Abierto_Kit de marca app_v2 (revisada).pdf` |
| P-26-13 Andina Farma, packaging Dermo | v1 30/7 · 37.546.000 → v2 11/8 · 33.600.000 | `Andina Farma_Packaging Dermo_v2.pdf` |

Los nombres de archivo no siguen ninguna regla: "v2 FINAL", "v3 final", "v2 ok", "v2 (ajustada)", "v2 (revisada)", con y sin tilde ("Lacteos" en la v1, "Lácteos" en la v2). La v1 del verano 2025 de Lácteos se llama `Propuesta Lacteos verano 2025 - v1.pdf` y la v2 `Propuesta Lácteos Verano 2025 v2 FINAL.pdf`.

Qué recorta cada v2, para validar extracciones de líneas:

- **P-25-07 y P-26-03 (Grupo Ribera).** Los renders los hace Estudio Vértice 3D, pero Grupo Ribera los contrata y se los paga directo al estudio: no pasan por Brote Sur. Brote Sur cobra por render solo la dirección de arte ("Brief, encuadres y revisión de renders"): $ 185.000 en 2025 (10 en la v1, 8 en la v2) y $ 240.000 en 2026 (14 en la v1, 12 en la v2 y en la v3). El precio del estudio aparece solo en "No incluye": $ 480.000 + IVA por render en 2025 y $ 620.000 + IVA en 2026 (+29%). Estudio Vértice no está en *Mis Comprobantes Recibidos* ni en Colppy; quien sume esos importes al costo del proyecto infla el costo de Brote Sur. La v1 de Ribera Sur tiene además el guion y la dirección del recorrido 360° ($ 1.200.000), que sale en la v2.
- **P-25-10 Café Alfaro.** "Packaging por formato" pasa de 3 SKU a 2: la lata de regalo sale de la v2 ("queda para fin de año").
- **P-26-08 Kunan.** La v2 dice: "Después de la llamada con Bruno del miércoles 20/5: el directorio fijó un tope de $ 30 millones + IVA para esta etapa". La v2 queda en 29.400.000. Bruno Salvatierra es el CFO de Kunan, no el pasante de Brote Sur, que también se llama Bruno (Bruno Castro).
- **P-26-11 Mar Abierto (EUR).** El set de iconos pasa de 48 a 36 y de 64 a 48 horas.
- **P-26-13 Andina Farma Dermo.** "Packaging por producto" pasa de 11 SKU a 9 (agua micelar y contorno de ojos salen) y la entrega final, de la segunda quincena de noviembre a fines de noviembre.

## 4. Propuestas que parecen versiones y no lo son

Pastas Don Vicente recibió cuatro propuestas en 2026 y no aceptó ninguna. Cada una tiene su propio id; ninguna es versión de otra:

| Id | Fecha | Archivo | Neto | Estado |
|---|---|---|---:|---|
| PROP-X-09 | 21/1 | `Pastas Don Vicente - propuesta web.pdf` | 11.500.000 | rechazada |
| PROP-X-21 | 10/2 | `Don Vicente redes - propuesta.pdf` | 29.500.000 | rechazada |
| PROP-X-01 | 12/2 | `Propuesta Pastas Don Vicente web + tienda online.pdf` | 23.200.000 | sin respuesta |
| PROP-X-22 | 23/5 | `Don Vicente - redes propuesta reducida mayo.pdf` | 23.300.000 | rechazada |

"Propuesta reducida" y "web + tienda online" invitan a tratarlas como v2 de la anterior.

Lo mismo con clientes que ya tenían un proyecto:

- **Editorial Cometa.** `PROP-X-15` (campaña de fiestas 2025, 10/7/2025, 22.400.000) fue rechazada. La que se aceptó es `PROP-25-15-v1` (colección juvenil «Órbita», 4/10/2025, 8.300.000), un proyecto distinto. Su archivo se llama "… FINAL" sin haber tenido versiones: `Propuesta Cometa coleccion juvenil FINAL.pdf`.
- **Colegio Los Aromos.** `PROP-X-19` (portal de familias, etapa 2) no es una versión del sitio web P-26-01, aunque trae la misma bonificación por institución educativa.

## 5. Rechazadas y sin respuesta a clientes actuales

Siete propuestas a clientes con abono o con proyectos anteriores no se aceptaron. El motivo no está en ningún documento de Drive: queda en el correo.

- **Lácteos del Plata, `PROP-X-07`** (5/4/2025, chocolatada de invierno, 21.800.000). Es la única propuesta a Lácteos que no firma Agustina Paz, la ejecutiva de la cuenta: la firma Facundo Romero.
- **Ferretería Ombú, `PROP-X-12`** (6/2/2025, campaña "vuelta a la obra", 9.700.000). Va por fuera del abono de 12 piezas por mes, y lo dice en la propuesta.
- **Ferretería Ombú, `PROP-X-14`** (5/11/2026, lanzamiento de Ombú Directo, 35.900.000). El abono de Ombú terminó el 31/7/2026 (`contratos_abono.csv`, CT-R4-2022); la propuesta lo cuenta ("En julio el abono terminó por el recorte de presupuesto del segundo semestre"). Es un intento de recuperar la cuenta, no un cliente activo.
- **Tienda Maleva, `PROP-X-18`** (9/10/2026, cápsula Maleva Playa, 10.600.000).
- **Fundación Puentes Verdes, `PROP-X-11`** (17/12/2025, marca por los 15 años, 11.800.000, con bonificación).
- **Colegio Los Aromos, `PROP-X-19`** (9/7/2026, portal de familias, 36.500.000).
- **Gimnasios Pulso, `PROP-X-06`** (21/1/2025, redes, 13.600.000) y **Coop. La Unión, `PROP-X-13`** (28/2/2025, sitio web, 17.400.000), sin respuesta.

## 6. Fechas

- **22 propuestas tienen fecha de sábado, domingo o feriado.** Es la fecha que figura en la portada y en `propuestas.csv`: así las mandaron. Por ejemplo: `PROP-25-11-v1` (domingo 3/8/2025), `PROP-25-03-v3` (lunes 3/3/2025, Carnaval), `PROP-X-19` (jueves 9/7/2026, Día de la Independencia) y `PROP-26-09-v1` (sábado 13/6/2026). Validar contra días hábiles marca falsos errores.
- **Día del Niño 2026 (`PROP-26-09-v1`).** El brief de Lácteos (carpeta del cliente) pedía la propuesta para el viernes 12/6; se mandó el sábado 13/6. La propuesta pide comentarios antes del miércoles 17/6 y la OC hasta el viernes 19/6. Lácteos aprobó el 23/6 (`proyectos.csv`).
- **Vendimia 2026 (`PROP-26-02-v2`).** Pide la aprobación "hasta el lunes 9/2, por mail"; Cuesta Alta aprobó el martes 10/2.
- **Norte Grande POP Q4 (`PROP-25-11-v1`).** Promete el material impreso en el depósito de Tucumán "a más tardar el miércoles 15 de octubre de 2025", siempre que los artes finales estén aprobados hasta el viernes 26/9 y las muestras lleguen antes del 8/9. Llegó el 5/11 (`proyectos.csv`: `promised_delivery` 2025-10-15, `delivered` 2025-11-05). La historia del atraso está en la carpeta del cliente.
- Las dos propuestas de diciembre de 2024 (verano 2025 de Lácteos) están en la carpeta `2025`.

## 7. Datos que la propuesta comparte con otros documentos

- **Norte Grande, `PROP-25-11-v1`.** La línea "Impresión y envío de 40 kits POP a Tucumán (imprenta asociada)", $ 1.100.000 global, nombra a Imprenta Gráfica Belgrano S.A. (S16) y dice "flete al depósito incluido". El costo real fue de $ 871.000 + IVA de la imprenta, más $ 186.300 de flete pagados en efectivo.
- **Kunan.** El tope de $ 30 millones + IVA solo aparece en la v2; el proyecto se facturó por 29.400.000 (`proyectos.csv`).
- **Monedas.** Las propuestas en USD y EUR no tienen tipo de cambio. La conversión a pesos aparece recién en la factura E, con el tipo de cambio del día de emisión (`tipo_cambio.csv`).
- **Lista de clientes y proyectos recientes.** La lista de clientes de "Quiénes somos" (o "Brote Sur en una slide") depende de la fecha de la propuesta: muestra los clientes activos ese día (`clientes.csv`, `client_since` y `client_until`), sin el destinatario. Ombú no figura desde agosto de 2026, y los prospectos que nunca firmaron no figuran nunca. En "Proyectos recientes" solo aparecen proyectos entregados antes de esa fecha. En varias propuestas de 2025 Lácteos aparece dos veces: por la campaña "Verano a sorbos" y por el abono de redes ("marca y redes desde 2019"). No es un error.

## 8. Preguntas para validar

| Pregunta | Respuesta |
|---|---|
| ¿Cuántas propuestas se mandaron y cuántas se aceptaron? | 70 documentos; 31 aceptadas (una por proyecto). |
| ¿Cuál es el importe neto aceptado de Ribera Sur? | ARS 36.400.000 (v3 del 13/3/2026). La v1 pedía 43.193.000. |
| ¿Cuánto bajó Ribera Sur de la v1 a la v3? | ARS 6.793.000 (−15,7%). |
| ¿Qué propuestas tienen descuentos o bonificaciones? | Las 5 de la tabla del punto 2. |
| ¿Cuánto se cotizaron las propuestas en dólares que aceptó Northfield? | USD 18.000 (Spring catalog v2), USD 22.000 (Holiday 2025), USD 16.000 (Summer 26) y USD 14.000 (Holiday 2026). |
| ¿Cuántas propuestas recibió Pastas Don Vicente y cuántas aceptó? | 4, ninguna. |
| ¿Qué fecha de entrega se le prometió a Norte Grande? | 15/10/2025 en el depósito de Tucumán, con artes aprobados hasta el 26/9. |
