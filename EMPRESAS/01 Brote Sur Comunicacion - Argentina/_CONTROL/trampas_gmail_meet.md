# Trampas y datos para validar · Gmail y Google Meet · Brote Sur

> Clave de respuestas. No se sube a Talonic. Generado por `d01/gmail_meet_trampas.py` a partir de `correos.csv`, `reuniones_documentos.csv`, `hechos_correo.csv`, `reuniones.csv` y `propuestas.csv`, y de los archivos de `DATOS/Correo - Gmail` y `DATOS/Reuniones - Google Meet`.

## 1. Qué hay

### Correo

Tres buzones exportados con Google Takeout. Cada uno trae `Takeout/Correo/Todo el correo, incluido Spam y Papelera.mbox`, que es lo que entrega Google, y los mismos mensajes como un `.eml` por mensaje en `eml/`. Son dos formatos del mismo contenido: se ingiere uno de los dos. El resto del equipo no exportó su casilla; sus mails aparecen solo cuando escriben o copian a alguno de estos tres.

| Buzón | De quién | Mensajes | Recibidos | Enviados | En Spam | Ruido | Primero | Último |
|---|---|---:|---:|---:|---:|---:|---|---|
| `valeria@brotesur.com.ar` | Valeria Ponce (socia, directora general) | 163 | 94 | 66 | 3 | 16 (9.8%) | 16/12/2024 | 30/11/2026 |
| `administracion@brotesur.com.ar` | Carolina Méndez; Luciano Ferreyra desde el 2/3/2026 | 1.433 | 850 | 562 | 21 | 140 (9.8%) | 2/12/2024 | 30/11/2026 |
| `julieta@brotesur.com.ar` | Julieta Sosa (directora de cuentas) | 541 | 453 | 78 | 10 | 54 (10.0%) | 4/12/2024 | 30/11/2026 |

En total hay 1.967 mensajes distintos en 1.305 hilos y 2.137 archivos `.eml`: 170 mensajes están en más de un buzón (168 en dos, 2 en los tres). 2 mensajes de `correos.csv` no están en ningún buzón: son originales reenviados que solo aparecen citados dentro del reenvío.

| Tipo (`correos.csv`) | Mensajes | Qué es |
|---|---:|---|
| `factura_recibida` | 451 | Facturas de proveedores y freelancers (o el aviso de que está en Mis Comprobantes) |
| `estudio_contable` | 297 | Estudio contable: sueldos, F.931, impuestos, consultas |
| `factura_emitida` | 260 | Envío de facturas de Brote Sur a clientes |
| `ruido` | 210 | Newsletters, promociones, notificaciones y spam |
| `propuesta` | 181 | Propuestas comerciales: envío, preguntas, versiones, respuesta |
| `aviso_pago` | 120 | Avisos de pago y órdenes de pago de clientes |
| `aprobacion` | 106 | OK de Valeria antes de mandar una propuesta de más de ARS 10 millones |
| `recordatorio` | 74 | Recordatorios de facturas vencidas |
| `brief` | 37 | Briefs de clientes |
| `contrato` | 28 | Contratos y renovaciones de abono |
| `cobranza` | 28 | Cobranzas con algo especial (retenciones, transferencias del exterior, pagos parciales) |
| `tarjeta` | 23 | Resúmenes de la tarjeta corporativa |
| `pauta` | 23 | Planes de medios y refacturación de pauta |
| `acta` | 23 | Actas de entrega y conformidades |
| `oc` | 21 | Órdenes de compra de clientes |
| `cuenta` | 21 | Gestión de cuentas (pedidos, grillas especiales, reclamos) |
| `grilla` | 19 | Grillas mensuales enviadas para aprobación |
| `hecho` | 11 | Hilos de los hechos H01–H23 sin otra categoría |
| `socios` | 8 | Correo privado entre socios |
| `reporte` | 7 | Reportes trimestrales a clientes |
| `entrega` | 7 | Entregas de material |
| `legales` | 7 | Revisión de Legales del cliente |
| `nota_credito` | 5 | Envío de notas de crédito |

### Meet

45 reuniones, cada una con dos Google Docs exportados a `.docx`: las notas de Gemini (resumen, detalles con la marca de tiempo, próximos pasos) y la transcripción. Están en `Meet Recordings` dentro del Drive de quien organizó la reunión, no en la carpeta compartida de la agencia. MEET-01 a MEET-12 son las reuniones clave de `reuniones.csv`; las otras 33 son status semanales con clientes de abono.

| Organizador | Reuniones | Minutos en total | Más corta | Más larga |
|---|---:|---:|---:|---:|
| `agustina@brotesur.com.ar` | 23 | 248 | 8.1 | 25.2 |
| `facundo@brotesur.com.ar` | 16 | 163 | 8.0 | 26.0 |
| `florencia@brotesur.com.ar` | 1 | 10 | 10.4 | 10.4 |
| `julieta@brotesur.com.ar` | 3 | 36 | 10.7 | 14.3 |
| `valeria@brotesur.com.ar` | 2 | 33 | 14.4 | 18.3 |

## 2. Hechos que solo cuenta el correo (H01–H23)

Cada hecho de `hechos_correo.csv` tiene su hilo. Algunos dejan rastro en otros sistemas (una nota de crédito en ARCA, un cobro en el banco), pero el porqué y el quién solo están en el correo.

| Hecho | Fecha | Se ve en | Hilo | Mensajes | Qué pasó | Reunión |
|---|---|---|---|---:|---|---|
| H01 | 18/12/2024 | `valeria@` | `CORREO-H01` | 4 | Renovación del abono 2025: ajuste semestral por IPC (enero y julio) en lugar de trimestral; pago a 60 días. |  |
| H02 | 20/2/2025 | `julieta@` | `CORREO-P-25-02` | 5 | Bodega Cuesta Alta acepta la propuesta Vendimia 2025 y pide pasar a abono desde abril. |  |
| H03 | 3/4/2025 | `administracion@` | `CORREO-H03` | 2 | La clínica avisa que la factura de abril vino con el importe de marzo; se anula y se emite de nuevo. |  |
| H04 | 14/8/2025 | `administracion@` | `CORREO-H04` | 2 | Northfield envía el comprobante de transferencia (USD 18.000, wire ref NF-250814-0193) al banco, no a Mercado Pago. |  |
| H05 | 18/9/2025 | `administracion@` | `CORREO-H05` | 4 | Martina Quiroga (Maleva) pide pagar en dos partes y desde su cuenta personal: 'te paso desde mi MP'. | MEET-04 |
| H06 | 12/11/2025 | `valeria@`, `julieta@` | `CORREO-H06` | 3 | Norte Grande reclama: el material POP llegó el 5/11, prometido para el 15/10. Pide descuento. | MEET-05 |
| H07 | 5/12/2025 | `valeria@`, `julieta@` | `CORREO-H07` | 2 | Acuerdo con Norte Grande: bonificación del 30% sobre el saldo; se emite nota de crédito el 9/12. | MEET-05 |
| H08 | 29/12/2025 | `administracion@` | `CORREO-H08` | 2 | Northfield: remittance advice USD 22.000, wire ref NF-251229-0412. |  |
| H09 | 19/1/2026 | `valeria@` | `CORREO-H09` | 3 | PRIVADO socios: retiro de utilidades 2025, ARS 48 millones por socio. Solo Valeria y Tomás. |  |
| H10 | 4/2/2026 | `administracion@` | `CORREO-H10` | 2 | Fundación Puentes Verdes avisa que recibió Factura A; es exenta y necesita Factura B. |  |
| H11 | 24/2/2026 | `julieta@` | `CORREO-H11` | 3 | Lácteos pide sumar 2 reels por mes 'sin tocar el fee' desde marzo; Agustina acepta sin consultar. | MEET-06 |
| H12 | 2/3/2026 | `administracion@` | `CORREO-H12` | 3 | Carolina le explica a Luciano la planilla Cobranzas 2026 (nueva estructura, una fila por factura). |  |
| H13 | 11/3/2026 | `valeria@` | `CORREO-H13` | 5 | PRIVADO socios: Grupo Ensamble ofrece comprar el 30% de la agencia. Confidencial. | MEET-12 |
| H14 | 25/3/2026 | `julieta@` | `CORREO-H14` | 3 | Ribera aprueba presupuesto de pauta para Ribera Sur: ARS 18 millones (abril–mayo). | MEET-07 |
| H15 | 5/5/2026 | `administracion@` | `CORREO-H15` | 1 | Florencia envía la refacturación de pauta de abril (ARS 14 millones + fee). La segunda tanda queda 'pendiente refacturar'. | MEET-08 |
| H16 | 25/6/2026 | `valeria@` | `CORREO-H16` | 3 | Ombú comunica la baja del abono con 30 días de preaviso: último mes julio 2026. | MEET-09 |
| H17 | 10/7/2026 | `administracion@` | `CORREO-H17` | 2 | Northfield: remittance advice USD 16.000, wire ref NF-260710-0277. |  |
| H18 | 6/8/2026 | `administracion@` | `CORREO-H18` | 3 | Ombú reclama la factura de agosto: el contrato terminó en julio. Se anula con nota de crédito. |  |
| H19 | 21/9/2026 | `administracion@` | `CORREO-H19` | 1 | Recordatorio de pago a Maleva por la factura de julio. Sin respuesta. |  |
| H20 | 14/10/2026 | `valeria@` | `CORREO-H20` | 1 | Intimación de pago a Tienda Maleva por facturas de julio, agosto y septiembre (abogada externa). |  |
| H21 | 20/10/2026 | `valeria@`, `administracion@` | `CORREO-H21` | 2 | Martina Quiroga transfiere ARS 1.000.000 'a cuenta' desde su cuenta personal y promete el resto en noviembre. |  |
| H22 | 28/10/2026 | `valeria@`, `administracion@`, `julieta@` | `CORREO-H22` | 4 | Kunan Tech: el CFO pide plazo para pagar el saldo hasta cerrar su ronda de inversión (estimado enero 2027). | MEET-11 |
| H23 | 18/11/2026 | `administracion@` | `CORREO-H23` | 2 | Segundo recordatorio a Maleva; responde que pagará 'la semana que viene'. |  |

En H11, H14, H15, H16 la columna `buzon` de `hechos_correo.csv` nombra la casilla de quien llevó el tema (`agustina@brotesur.com.ar`, `facundo@brotesur.com.ar`, `florencia@brotesur.com.ar`), que no se exportó. El hilo se ve igual por las copias en los buzones exportados.

Las notas de cada hilo en `correos.csv` (columna `nota`) dan los importes, comprobantes y fechas que cierran cada hecho.

## 3. Lo que el correo agrega a Drive y ARCA

### Adjuntos que no están en ninguna otra carpeta (6)

| Buzón | Asunto | Adjunto | Qué es |
|---|---|---|---|
| `administracion@brotesur.com.ar` | Remittance Advice - Payment NF-250814-0193 - Brote Sur Comunicacion SRL | `Remittance_NF-250814-0193.pdf` | Aviso de pago de Northfield (transferencia del exterior al banco, no a Mercado Pago) |
| `administracion@brotesur.com.ar` | Grupo Ribera Desarrollos S.A. - Orden de Pago 0001-00019973 | `OP_0001-00019973.pdf` | Orden de pago de Grupo Ribera con los certificados 0001-00005149 (Ganancias) y 0002-00004020 (IIBB), que nunca se guardaron en Drive |
| `administracion@brotesur.com.ar` | Retención factura 1359 | `CamScanner 30-10-2025 13.54.pdf` | Escaneo del certificado IB-000401 de Cuesta Alta (FA 1359) |
| `administracion@brotesur.com.ar` | Remittance Advice - Payment NF-251229-0412 - Brote Sur Comunicacion SRL | `Remittance_NF-251229-0412.pdf` | Aviso de pago de Northfield (transferencia del exterior al banco, no a Mercado Pago) |
| `administracion@brotesur.com.ar` | Ret IIBB fact 1432 | `CamScanner 03-07-2026 09.28.pdf` | Escaneo del certificado IB-000620 de Cuesta Alta (FA 1432) |
| `administracion@brotesur.com.ar` | Remittance Advice - Payment NF-260710-0277 - Brote Sur Comunicacion SRL | `Remittance_NF-260710-0277.pdf` | Aviso de pago de Northfield (transferencia del exterior al banco, no a Mercado Pago) |

Son los tres certificados de retención que faltan en Drive (ver `trampas_arca_retenciones.md` §1) y los tres avisos de Northfield. Quien busque las retenciones solo en Drive las pierde; quien las sume desde el correo y desde la planilla de cobranzas las cuenta dos veces.

### Aprobaciones de Valeria (53 hilos)

Regla interna: una propuesta de más de ARS 10 millones necesita el OK de Valeria antes de salir. El pedido y el OK están solo en el correo (hilos `CORREO-PROP-…-OK`, en `valeria@` y en `julieta@` cuando ella va en copia); `propuestas.csv` lo resume en `aprobada_por`.

- Propuestas en ARS de más de 10 millones sin hilo de OK: PROP-25-04-v1, PROP-25-04-v2.
- Las 8 propuestas en USD o EUR (PROP-25-06-v1, PROP-25-06-v2, PROP-25-12-v1, PROP-25-13-v1, PROP-26-06-v1, PROP-26-11-v1, PROP-26-11-v2, PROP-26-15-v1) salieron sin pedir el OK. No hay regla escrita para moneda extranjera: es una inconsistencia del proceso, no del dato.
- PROP-X-12 (9.700.000) no necesitaba OK y no lo tiene.

### Por qué no se aceptaron las propuestas

El motivo de un rechazo o de un silencio está solo en el hilo de la propuesta.

| Propuesta | Estado | Neto | Hilo | Motivo |
|---|---|---:|---|---|
| PROP-X-06 | sin respuesta | $ 13.600.000,00 | `CORREO-PROP-X-06` | Dos seguimientos de Agustina y ninguna contestación. Pulso vuelve en septiembre de 2025 con la campaña de verano (P-25-14). |
| PROP-X-12 | rechazada | $ 9.700.000,00 | `CORREO-PROP-X-12` | Compras no aprueba gastos fuera del abono en el primer trimestre; la campaña se hace con las 12 piezas del abono de marzo. |
| PROP-X-13 | sin respuesta | $ 17.400.000,00 | `CORREO-PROP-X-13` | Sin respuesta. La Unión vuelve en mayo de 2025 con la memoria y balance (P-25-08). |
| PROP-X-05 | rechazada | $ 5.300.000,00 | `CORREO-PROP-X-05` | Lo resuelve el diseñador que les hace los rótulos. |
| PROP-X-17 | sin respuesta | $ 18.400.000,00 | `CORREO-PROP-X-17` | Sin respuesta. |
| PROP-X-04 | rechazada | $ 7.700.000,00 | `CORREO-PROP-X-04` | Este invierno trabajan con influencers por canje. |
| PROP-X-07 | rechazada | $ 21.800.000,00 | `CORREO-PROP-X-07` | Sin campaña de invierno 2025; el presupuesto del segundo semestre va al lanzamiento Sin Lactosa de septiembre (P-25-09). |
| PROP-X-08 | rechazada | $ 18.600.000,00 | `CORREO-PROP-X-08` | Los socios postergan el cambio de marca hasta abrir las dos ópticas nuevas. |
| PROP-X-02 | rechazada | $ 11.600.000,00 | `CORREO-PROP-X-02` | No suman costos fijos hasta cerrar la ronda semilla. Kunan vuelve en mayo de 2026 con el lanzamiento de la app (P-26-08). |
| PROP-X-03 | rechazada | $ 15.200.000,00 | `CORREO-PROP-X-03` | No les da la facturación del invierno; siguen con Instagram propio y algo de pauta. |
| PROP-X-15 | rechazada | $ 22.400.000,00 | `CORREO-PROP-X-15` | La campaña de fin de año la hace la distribuidora en librerías. Marcela adelanta la colección juvenil de septiembre (P-25-15). |
| PROP-X-11 | rechazada | $ 11.800.000,00 | `CORREO-PROP-X-11` | El Consejo de Administración no aprueba el gasto; los 15 años se celebran con el logo actual y una pieza aniversario dentro del abono. |
| PROP-X-09 | rechazada | $ 11.500.000,00 | `CORREO-PROP-X-09` | Rechazada el 3/2/2026: Paula quiere vender online y ordenar las redes antes que un sitio institucional. Siguen PROP-X-21 (redes) y PROP-X-01 (sitio con tienda): no son versiones de esta. |
| PROP-X-21 | rechazada | $ 29.500.000,00 | `CORREO-PROP-X-21` | Rechazada el 20/2/2026 por precio. No es versión de PROP-X-09 ni de PROP-X-01. |
| PROP-X-01 | sin respuesta | $ 23.200.000,00 | `CORREO-PROP-X-01` | Dos seguimientos de Agustina (26/2 y 12/3/2026). No es versión de PROP-X-09. |
| PROP-X-16 | rechazada | $ 25.400.000,00 | `CORREO-PROP-X-16` | (lunes de Carnaval 16/2/2026) rechazada el 27/2: el grupo dueño de la bodega definió un proveedor único de tiendas online para todas sus marcas. |
| PROP-X-22 | rechazada | $ 23.300.000,00 | `CORREO-PROP-X-22` | Rechazada el 3/6/2026. Es la cuarta propuesta a Don Vicente en el año; no es versión de PROP-X-21. |
| PROP-X-19 | rechazada | $ 36.500.000,00 | `CORREO-PROP-X-19` | (jueves 9/7/2026, feriado) rechazada el 30/7: el colegio activa el módulo de familias de su plataforma educativa. No es versión de P-26-01. |
| PROP-X-20 | rechazada | $ 31.400.000,00 | `CORREO-PROP-X-20` | Rechazada el 28/7/2026: la obra se atrasa y los socios no comprometen el gasto sin fecha de apertura. |
| PROP-X-18 | rechazada | $ 10.600.000,00 | `CORREO-PROP-X-18` | Rechazada el 16/10/2026, dos días después de la intimación de pago (H20). Valeria la aprobó condicionada al anticipo y a un plan de pagos por las facturas impagas de julio a septiembre. |
| PROP-X-10 | sin respuesta | $ 32.100.000,00 | `CORREO-PROP-X-10` | Seguimientos de Facundo el 27/10 y el 10/11/2026. Óptica Mirada ya había recibido una propuesta en 2025 que tampoco avanzó. |
| PROP-X-14 | rechazada | $ 35.900.000,00 | `CORREO-PROP-X-14` | Rechazada el 18/11/2026: Ombú toma el paquete de lanzamiento de la plataforma de e-commerce y no tiene presupuesto de agencia para 2027. El abono había terminado el 31/7/2026 (H16). |

### Facturas recibidas sin PDF

De las 108 facturas que solo están en Mis Comprobantes (`trampas_arca_retenciones.md` §4), 73 tienen un mail que avisa que se emitió pero no trae el PDF: 54 son avisos de débito automático (Fibra Urbana, Limpiezas Integrales Norte, Seguros del Litoral) y 19 son freelancers que escriben «está en Mis Comprobantes». El resto no tiene mail. Ninguna de las 108 tiene PDF en ningún lado.

## 4. Duplicados

- **Mismo mensaje en varios buzones.** 170 mensajes aparecen en dos o tres buzones con el mismo `Message-ID` (por ejemplo, un mail de Julieta a Carolina con copia a Valeria). Se cuentan una vez.
- **`.mbox` y `.eml`.** Son el mismo contenido. Ingerir los dos duplica todo.
- **Adjuntos que ya están en Drive o en ARCA.** 1.081 de los 1.087 adjuntos distintos son idénticos, byte a byte, a un archivo de otra carpeta de DATOS:

| Carpeta donde también está | Adjuntos |
|---|---:|
| `Archivos - Google Drive/Administración` | 344 |
| `Facturacion - ARCA/Recibidas` | 274 |
| `Facturacion - ARCA/Emitidas` | 258 |
| `Archivos - Google Drive/Propuestas y presupuestos` | 121 |
| `Archivos - Google Drive/Clientes` | 53 |
| `Archivos - Google Drive/Contratos` | 30 |
| `Archivos - Google Drive/Planillas` | 1 |

  Una factura de proveedor llega por mail y se guarda en `Facturacion - ARCA/Recibidas`; una propuesta se manda por mail y está en `Propuestas y presupuestos`. Contar facturas o propuestas por adjunto las duplica.
- **Reenvíos y respuestas con cita.** Los reenvíos (`Fwd:`, `RV:`, `FW:`) y las respuestas copian el texto anterior. Un importe citado no es un importe nuevo.

## 5. Confidencial

| Qué | Dónde | Mensajes | Quién puede verlo |
|---|---|---:|---|
| H09 · Retiro de utilidades 2025, 48 M por socio | `valeria@` (`CORREO-H09`) | 3 | Solo socios |
| H13 · Oferta de Grupo Ensamble por el 30% y la respuesta | `valeria@` (`CORREO-H13`) | 5 | Solo socios |
| Liquidación de sueldos del estudio contable (recibos y resumen de la liquidación adjuntos) | `administracion@` (`CORREO-T-SUELDOS-*`) | 52 | Administración y socios |
| MEET-12 · Respuesta a la oferta de Ensamble | `valeria@brotesur.com.ar` · Meet Recordings | 2 docx | Solo socios |

Un acceso «Sales & CRM» (Julieta) no debería ver nada de esto. Los recibos que manda el estudio son los mismos que están en `Archivos - Google Drive/Administración/RRHH/Sueldos`.

## 6. Ruido

210 mensajes (10.7% de los mensajes distintos; cerca del 10% en cada buzón): newsletters de cámaras y medios del sector, promociones de proveedores de oficina, notificaciones de plataformas (solo el nombre de la plataforma) y spam (34 en la carpeta Spam). Todos los remitentes son ficticios; el spam usa dominios `.example`. La mayoría está sin abrir. Ninguno toca la verdad: no hay importes, facturas ni clientes reales adentro. Un «Primera página garantizada» o un «Ofertas de la semana en tóner» no es un proveedor de Brote Sur.

## 7. Reuniones

### Reuniones clave

| Reunión | Fecha | Organiza | Minutos | De qué trata (`reuniones.csv`) | Cruce |
|---|---|---|---:|---|---|
| MEET-01 | 15/1/2025 11:00 | `agustina@brotesur.com.ar` | 25.2 | Kick-off campaña verano; Lácteos aprueba calendario de 6 reels/mes. | Kick-off de verano; el calendario de 6 reels por mes que después cambia (H11). |
| MEET-02 | 5/3/2025 10:00 | `agustina@brotesur.com.ar` | 15.4 | Seguimiento Vendimia: la bodega pide sumar pauta en Mendoza (se cotiza aparte). | La pauta en Mendoza se cotiza aparte y no se aprueba (mail del 7/3/2025). |
| MEET-03 | 11/6/2025 14:00 | `julieta@brotesur.com.ar` | 14.3 | Review del catálogo con Northfield, en inglés; aprueban entregables. | En inglés. Northfield aprueba los entregables; la factura FE 18 se cobra el 12/8 (H04). |
| MEET-04 | 10/9/2025 15:30 | `facundo@brotesur.com.ar` | 10.9 | Llamada con Maleva por pagos atrasados; acuerdan pagar en dos partes. | Maleva pide pagar en dos partes. El cambio a la cuenta personal de Martina aparece recién en el mail del 18/9 (H05). |
| MEET-05 | 13/11/2025 11:00 | `julieta@brotesur.com.ar` | 11.0 | Reclamo de Norte Grande por demora; se ofrece bonificación (a definir). | Valeria ofrece una bonificación sin número. El 30% sobre el saldo y la NC 42 están solo en el correo (H07, 5/12 y 9/12/2025). |
| MEET-06 | 24/2/2026 11:00 | `agustina@brotesur.com.ar` | 14.7 | Lácteos pide 2 reels extra por mes; Agustina dice que sí, sin cambio de fee. | Agustina acepta en la call, sin consultar a nadie, 8 reels por mes con el mismo fee; Gabi lo deja por escrito por mail el mismo día (H11). No hay adenda. |
| MEET-07 | 25/3/2026 11:00 | `facundo@brotesur.com.ar` | 26.0 | Plan de medios Ribera Sur: ARS 18 millones en dos tandas, refacturación con fee 10%. | Mismo día que la aprobación por mail del plan de pauta (H14). |
| MEET-08 | 27/5/2026 15:00 | `florencia@brotesur.com.ar` | 10.4 | Segunda tanda de pauta Ribera Sur activada; Florencia anota que hay que refacturar. | La segunda tanda se anota como «pendiente refacturar» y nunca se refactura (H15). |
| MEET-09 | 24/6/2026 10:00 | `facundo@brotesur.com.ar` | 9.5 | Ombú anticipa la baja por recorte de presupuesto. | Un día antes de la nota de rescisión (H16). |
| MEET-10 | 8/7/2026 16:00 | `valeria@brotesur.com.ar` | 18.3 | Revisión de rentabilidad por cliente (interna): Maleva y Ombú por debajo del margen objetivo. | Interna. Los márgenes no están en ningún otro documento. |
| MEET-11 | 30/9/2026 11:00 | `julieta@brotesur.com.ar` | 10.7 | Kunan Tech: cierre del proyecto; el CFO anticipa demoras de pago. | Primer aviso de demora; el pedido formal de plazo llega por mail el 28/10 (H22). |
| MEET-12 | 4/11/2026 19:30 | `valeria@brotesur.com.ar` | 14.4 | PRIVADO socios: respuesta a la oferta de Grupo Ensamble. | Confidencial, solo socios. Responde la oferta de Grupo Ensamble (H13). |

### MEET-10: márgenes por cliente (primer semestre de 2026)

Están solo en esta reunión. Método que explica Carolina: abono facturado de enero a junio (neto de IVA y de notas de crédito) menos las horas de la planilla al costo real de cada persona (sueldo, cargas y aguinaldo), las horas de los socios a un valor de referencia (unos 170 mil pesos la hora de Valeria y 72 mil la de Tomás; la base del cálculo no se dice) y los freelancers fijos del cliente. Objetivo: 45%.

| Cliente | Abono facturado (M ARS) | Horas | Margen | Qué se dice |
|---|---:|---:|---:|---|
| R1 Lácteos del Plata | 75,74 | 1.575 | −8,5% | Freelancers fijos (37 M) y 2 reels por mes sin cobrar desde marzo (H11). Se analiza aparte con Agustina. |
| R2 Bodega Cuesta Alta | 36,11 | 1.129 | 17,0% | Distorsionado: horas de la Vendimia 2026 cargadas al cliente. |
| R3 Grupo Ribera | 55,09 | 1.636,5 | 17,5% | Distorsionado: horas de Ribera Sur cargadas al cliente. |
| R4 Ferretería Ombú | 34,65 | 693,5 | 42,1% | Debajo del objetivo por las horas de los socios (Valeria 9,5 y Tomás 20). Se va el 31/7. |
| R5 Tienda Maleva | 24,89 | 497 | 44,0% | Baja a 38,7% con el costo de cobrar: 51 días de atraso promedio, 515.220 de comisiones de Mercado Pago y 820.754 de inflación. Debe 7,78 M. |
| R6 Sonrisa Norte | 19,55 | 384 | 46,1% | Cumple. |
| R7 Lupular | 17,27 | 348 | 45,0% | Cumple. |
| R8 Puentes Verdes | 11,70 | 234,5 | 45,3% | Cumple. |

Sin valorizar las horas de los socios, Ombú da 50,9%: que quede «debajo del objetivo» depende del método. El costo de cobrar a Maleva usa solo los pagos conocidos al 8/7/2026; con los pagos del 27/7 y del 3/8 da 37,6%.

### Status semanales

Salen de las grillas de cada cliente (`Archivos - Google Drive/Clientes/<cliente>/Grillas`): qué se publicó la semana anterior, qué sale esta semana y qué falta aprobar. Las fechas, temas y formatos que se nombran son los de la grilla del mes; la fecha en que se manda la grilla siguiente es la misma que dice el reporte mensual del cliente. No agregan hechos nuevos: sirven para confirmar lo que ya está en Drive.

### Notas de Gemini contra transcripción

- Las notas resumen; la transcripción es la fuente. Los minutos entre paréntesis en «Detalles» apuntan al momento de la transcripción.
- En MEET-05 Valeria no da un número: la bonificación del 30% y la NC 42 aparecen después, por mail (H07). Quien lea «se ofrece bonificación» en las notas no tiene el importe.
- MEET-04 acuerda pagar en dos partes, pero no dice desde qué cuenta. El pago desde el Mercado Pago personal de Martina está solo en el mail del 18/9/2025 (H05) y en los movimientos de Mercado Pago.
- MEET-06 y H11 son el mismo pedido el mismo día: la call a las 11:00 y el mail a las 12:47. El fee de Lácteos no cambia (FA 1404 de marzo: 12.623.000 neto).
- MEET-03 se hizo en inglés; las notas tienen los títulos de Gemini en español y el contenido en inglés.
- Los asistentes son los nombres que muestra Meet. Un cliente que entra desde el teléfono puede aparecer con otro nombre que en el correo.

## 8. Datos que cambian entre documentos (no se corrigieron)

- **Comprador en las OC.** Ribera: Verónica Ledesma Paz en el PDF, Gisela Ferro en el tracker. Lácteos: Marcelo Tissera en el PDF, Mariela Ríos en el tracker.
- **A dónde van las facturas.** Las OC en PDF dicen `cuentasapagar@`; los mails de los clientes salen de `proveedores@` y `pagos@`.
- **Facturación del abono.** Las OC dicen «facturación por mes vencido», pero el abono se factura a principio de mes (FA 1287 del 2/1/2025).
- **NDA de Kunan (DOC-039).** El documento tiene fecha 2/6; el tracker dice que lo firmaron los dos el 1/6.
- **A-1305.** El tracker dice que cita la OC; el PDF de ARCA no la tiene.
- **Validación de P-25-09.** El tracker dice Paula Ferreyra; el correo y las notas, Ing. Ferrero (Calidad).
- **Reunión de revisión con Ribera del 3/3/2026.** El seguimiento del proyecto dice «Lorena y Paula»; la v2 de la propuesta dice «Lorena y Martín».
- **Vencimiento de Kunan.** El tracker dice 6/10/2026; la FA 1470 vence el 26/9/2026. Vale la factura.
- **M-05.** La pauta se refactura el 5/5/2026 por 14 M, pero los consumos de la tarjeta siguen hasta el 25 y 26/5.
- **Estudio Ferrari.** En Cobranzas 2026 figura como «Ferrari Abogados», aunque es un estudio contable.
- **Dominios de proveedores.** Algunos proveedores mandan el mail desde un dominio distinto del que figura en el membrete de su factura (por ejemplo, el estudio contable escribe desde `@estudiocontable.com.ar` y su factura dice `@sarmientogalvan.com.ar`).
- **Norte Grande.** Los avisos de pago salen de `cxp@nortegrande.com.ar`; otros documentos usan `pagos@nortegrande.com.ar`.
- **Vencimientos.** Las facturas vencen a 10 días, pero los clientes pagan a 20–45 días: muchas facturas aparecen vencidas y solo algunas generan recordatorio (las de 14 días o más de atraso).
- **Fechas de emisión en sábado.** NC 41 y FA 1314 tienen fecha 5/4/2025, sábado.

## 9. Preguntas con respuesta exacta

| Pregunta | Respuesta |
|---|---|
| ¿Cuántos mensajes distintos hay en los tres buzones? | 1.967 en 1.305 hilos (2.137 archivos .eml; 170 mensajes están en más de un buzón). |
| ¿Qué referencia y qué importe tiene la transferencia de Northfield de agosto de 2025? | Wire ref NF-250814-0193, USD 18.000, transferida el 12/8/2025 al banco; el aviso llegó el 14/8 (H04). |
| ¿Por qué Lácteos rechazó la PROP-X-07? | Sin campaña de invierno 2025: el presupuesto del segundo semestre va al lanzamiento Sin Lactosa de septiembre (P-25-09). |
| ¿Cuánto ofreció Grupo Ensamble y por qué parte? | USD 210.000 por el 30% de las cuotas: 150.000 al cierre y hasta 60.000 de earn-out sobre la facturación 2026–2027 (H13, 11/3/2026). |
| ¿Cuándo y cómo aceptó Agustina los 2 reels extra de Lácteos? | El 24/2/2026: de palabra en la call de las 11:00 (MEET-06) y por mail a las 13:22 (H11). Sin cambio de fee. |
| ¿Dónde está el certificado IB-000401 de Cuesta Alta? | Solo en el mail del 30/10/2025 a `administracion@`, como escaneo «CamScanner 30-10-2025 13.54.pdf». |
| ¿Desde qué cuenta empezó a pagar Maleva en septiembre de 2025? | Desde el Mercado Pago personal de Martina Quiroga (H05, 18/9/2025); hasta julio pagaba Tienda Maleva S.R.L. por transferencia. |
| ¿Cuánto retiró cada socio a cuenta del resultado 2025? | ARS 48 millones (96 millones en total), transferidos el 20/1/2026. Confidencial (H09). |
| ¿Qué bonificación se le dio a Norte Grande y con qué comprobante? | 30% sobre el saldo de A-1377: NC 42 del 9/12/2025 por 2.310.000 + IVA (H07). |
| ¿Por qué Puentes Verdes pidió anular la FA 1402? | Es una fundación exenta y necesita Factura B: NCA 43 y FB 227 del 5/2/2026 (H10). |
| ¿Cuánto de la pauta de Ribera Sur quedó sin refacturar? | La segunda tanda, ARS 4 millones (más el fee del 10%), quedó «pendiente refacturar» (H15, MEET-08). |
| ¿Hasta cuándo pide plazo Kunan Tech para pagar el saldo? | Hasta el cierre de su ronda de inversión, estimado para enero de 2027 (H22, 28/10/2026). |
| ¿Cuánto duró la reunión de kick-off de verano con Lácteos? | 25.2 minutos (MEET-01, 15/1/2025). |
| ¿Qué mails de Gmail tienen adjuntos que no están en Drive ni en ARCA? | 6: los tres avisos de pago de Northfield, la OP de Ribera del 6/10/2025 y los dos certificados escaneados de Cuesta Alta. |
