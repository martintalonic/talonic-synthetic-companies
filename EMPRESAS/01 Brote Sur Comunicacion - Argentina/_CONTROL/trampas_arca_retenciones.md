# Trampas y datos para validar · ARCA y certificados de retención · Brote Sur

> Clave de respuestas. No se sube a Talonic. Generado por `d01/arca.py` y `d01/retenciones.py` a partir de la verdad (`retenciones.csv`, `retenciones_documentos.csv`, `comprobantes_emitidos.csv`, `comprobantes_recibidos.csv`, `proveedores.csv`).

## 1. Retenciones sin certificado en Drive

3 pagos con retenciones cuyo certificado nunca se guardó en `Administración/Retenciones sufridas`. La retención existe igual: está en Colppy (Cobranzas), en la planilla de cobranzas y en la DDJJ, pero no hay respaldo en Drive.

| Fecha | Cliente | Impuesto | Certificado | Importe | Factura | Documento de pago |
|---|---|---|---|---:|---|---|
| 2025-10-06 | Grupo Ribera (R3) | Impuesto a las Ganancias | 0001-00005149 | 91.056,60 | FA 00003-00001356 | 0001-00019973 |
| 2025-10-06 | Grupo Ribera (R3) | Ingresos Brutos CABA | 0002-00004020 | 69.300,00 | FA 00003-00001356 | 0001-00019973 |
| 2025-10-30 | Bodega Cuesta Alta (R2) | Ingresos Brutos CABA | IB-000401 | 82.350,00 | FA 00003-00001359 | - |
| 2026-06-30 | Bodega Cuesta Alta (R2) | Ingresos Brutos CABA | IB-000620 | 92.490,00 | FA 00003-00001432 | - |

Total sin respaldo: $ 335.196,60.

## 2. Aviso de pago guardado dos veces

`Archivos - Google Drive/Administración/Retenciones sufridas/2026/AvisoPago_1500050943.pdf` y `Archivos - Google Drive/Administración/Retenciones sufridas/2026/AvisoPago_1500050943 (1).pdf` son el mismo archivo (pago del 2026-01-05, certificados 2000008303, 3000016606, 4000003587). Contar las retenciones por archivo las duplica.

## 3. Nombres de padrón de ARCA distintos del nombre con el que se conoce al proveedor

En *Mis Comprobantes Recibidos* y en el campo "Razón Social" de las facturas C figura el nombre del padrón de ARCA (apellido primero, sin acentos, a veces con un segundo nombre); Colppy, Mercado Pago y los mails usan el nombre de pila. Los que agregan un segundo nombre:

| Código | Nombre que usa Brote Sur | Nombre en ARCA |
|---|---|---|
| S01 | Matías Ferrán | FERRAN MATIAS JAVIER |
| S02 | Tomás Ponce | PONCE TOMAS ANDRES |
| S03 | Victoria Cabrera | CABRERA VICTORIA INES |
| S05 | Paula Medina | MEDINA PAULA VERONICA |
| S07 | Pablo Ledesma | LEDESMA PABLO ANDRES |
| S11 | Emiliano Fernández | FERNANDEZ EMILIANO NICOLAS |
| S12 | Gastón Medina | MEDINA GASTON JAVIER |
| S19 | Raúl Benegas | BENEGAS RAUL HERNAN |
| S23 | Paula Ibarguren | IBARGUREN PAULA FLORENCIA |

## 4. Facturas recibidas que solo están en Mis Comprobantes

De 382 facturas recibidas, 274 tienen PDF en `Facturacion - ARCA/Recibidas`; 108 existen solo en el Excel de *Mis Comprobantes Recibidos*. Tres proveedores con débito automático nunca mandan el PDF (Fibra Urbana, Limpiezas Integrales Norte, Seguros del Litoral); al resto le falta alguno suelto.

| Proveedor | Facturas sin PDF | Total |
|---|---:|---:|
| Matías Ferrán (S01) | 2 | 1.623.000,00 |
| Tomás Ponce (S02) | 3 | 2.189.000,00 |
| Victoria Cabrera (S03) | 2 | 1.990.000,00 |
| Victoria González (S04) | 1 | 875.000,00 |
| Paula Medina (S05) | 4 | 5.235.000,00 |
| Emiliano Toledo (S06) | 1 | 988.000,00 |
| Pablo Ledesma (S07) | 1 | 1.049.000,00 |
| Belén Álvarez (S08) | 2 | 851.000,00 |
| Diego Rodríguez (S09) | 6 | 14.674.000,00 |
| Leandro Navarro (S10) | 8 | 12.887.000,00 |
| Imprenta Gráfica Belgrano S.A. (S16) | 1 | 2.472.030,00 |
| Sabores de Palermo S.R.L. (S17) | 3 | 423.500,00 |
| Rental Luz y Cámara S.A. (S18) | 6 | 1.727.880,00 |
| Fibra Urbana S.A. (S20) | 23 | 6.611.064,90 |
| Limpiezas Integrales Norte S.R.L. (S21) | 23 | 15.008.840,00 |
| Estudio Contable Sarmiento & Galván S.R.L. (S22) | 1 | 1.631.080,00 |
| Paula Ibarguren (S23) | 1 | 900.000,00 |
| Mensajería Rápida Palermo S.R.L. (S24) | 4 | 528.770,00 |
| Librería Comercial Thames S.A. (S25) | 1 | 181.379,00 |
| Cafetería Distribuidora Andes S.R.L. (S26) | 7 | 1.928.498,00 |
| Seguros del Litoral Compañía de Seguros S.A. (S27) | 8 | 4.800.675,00 |

## 5. Facturas a Lácteos y Ribera sin orden de compra

Lácteos del Plata y Grupo Ribera piden que la factura cite su OC. Estas salieron sin OC: la OC del período llegó después de la factura, o el concepto (reintegro de pauta) nunca tuvo OC.

| Factura | Fecha | Cliente | Concepto | Motivo |
|---|---|---|---|---|
| FA 00003-00001288 | 2025-01-02 | Grupo Ribera | Abono mensual de servicios de comunicación – enero 2025 | la OC 2025-00120 es del 08/01/2025, posterior a la factura |
| FA 00003-00001292 | 2025-01-14 | Lácteos del Plata | Campaña verano 2025 – línea bebibles – anticipo 50% | la OC-4500119415 es del 16/01/2025, posterior a la factura |
| FA 00003-00001328 | 2025-06-06 | Grupo Ribera | Lanzamiento Ribera Norte (torre 2) – anticipo 50% | la OC 2025-00157 es del 07/06/2025, posterior a la factura |
| FA 00003-00001356 | 2025-09-02 | Grupo Ribera | Reintegro de inversión en pauta digital y fee de gestión (M-01) | reintegro de pauta: no hay OC |
| FA 00003-00001366 | 2025-10-03 | Lácteos del Plata | Reintegro de inversión en pauta digital y fee de gestión (M-02) | reintegro de pauta: no hay OC |
| FA 00003-00001384 | 2025-12-02 | Grupo Ribera | Reintegro de inversión en pauta digital y fee de gestión (M-03) | reintegro de pauta: no hay OC |
| FA 00003-00001390 | 2026-01-02 | Grupo Ribera | Abono mensual de servicios de comunicación – enero 2026 | la OC 2026-00194 es del 08/01/2026, posterior a la factura |
| FA 00003-00001411 | 2026-03-23 | Grupo Ribera | Lanzamiento Ribera Sur – anticipo 50% | la OC 2026-00231 es del 26/03/2026, posterior a la factura |
| FA 00003-00001429 | 2026-05-05 | Grupo Ribera | Reintegro de inversión en pauta digital y fee de gestión (M-05) | reintegro de pauta: no hay OC |
| FA 00003-00001443 | 2026-06-24 | Lácteos del Plata | Campaña Día del Niño 2026 – anticipo 50% | la OC-4500123524 es del 27/06/2026, posterior a la factura |
| FA 00003-00001465 | 2026-09-01 | Lácteos del Plata | Reintegro de inversión en pauta digital y fee de gestión (M-06) | reintegro de pauta: no hay OC |

## 6. Datos para validar (no son trampas)

- Cada pago con retenciones: total de la factura (menos notas de crédito) − retenciones = importe cobrado en Mercado Pago o en el banco (los saldos al 31/12/2024 se cobraron por banco).
- Ganancias (RG 830, régimen 94): 2 % sobre lo pagado en el mes neto de IVA menos un mínimo no sujeto de $ 67.170 por agente y por mes, que se descuenta solo en el primer pago del mes. El certificado muestra el acumulado del mes. En enero y febrero 2025 Lácteos, y en enero 2025 Ribera, el primer pago del mes fue el de una factura de 2024 (saldos iniciales): los pagos siguientes de ese mes ya no descuentan el mínimo.
- IIBB CABA: 1,5 % del neto (alícuota de Brote Sur en el padrón de AGIP), igual para todos los agentes.
- IVA (RG 2854): 80 % del IVA facturado; solo retiene Lácteos del Plata.
- Cada agente numera sus certificados en su propia serie; los saltos entre números son certificados emitidos a otros proveedores.

| Agente | Impuesto | Certificados | Total retenido |
|---|---|---:|---:|
| Andina Farma (P1) | Impuesto a las Ganancias | 3 | 835.969,80 |
| Andina Farma (P1) | Ingresos Brutos CABA | 3 | 630.000,00 |
| Distribuidora Norte Grande (P12) | Ingresos Brutos CABA | 2 | 196.350,00 |
| Lácteos del Plata (R1) | Impuesto a las Ganancias | 31 | 6.901.945,20 |
| Lácteos del Plata (R1) | Ingresos Brutos CABA | 31 | 5.198.625,00 |
| Lácteos del Plata (R1) | IVA | 31 | 58.224.600,00 |
| Bodega Cuesta Alta (R2) | Ingresos Brutos CABA | 24 | 2.268.330,00 |
| Grupo Ribera (R3) | Impuesto a las Ganancias | 31 | 5.788.185,20 |
| Grupo Ribera (R3) | Ingresos Brutos CABA | 31 | 4.363.305,00 |
| **Total** | | **187** | **84.407.310,20** |
