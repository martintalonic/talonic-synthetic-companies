# Trampas y datos para validar · Intercompany · Lindqvist Nordic Group

> Clave de respuestas. No se sube a Talonic. Generado por `d09/control.py` desde la verdad (`intercompany.csv`, `conciliacion_ic.csv`, `libro_diario.csv`, `management_fees.csv`, `prestamos_intragrupo.csv`). Importes en la moneda del documento; diferencias en SEK al cambio de cierre del mes.

## Resumen al 30/11/2026

| Par | Diferencia SEK | Documentos |
|---|---:|---|
| SE-DE | 853.831,30 | T15 49559 (goods): EUR 3250.00 | T03 49821 (goods): EUR -314255.12 | T02 50219 (goods): EUR 388105.37 |
| SE-ES | 3.138.799,72 | T06 49181 (goods): SEK 11150.50 | T05 49660 (goods): EUR -630.00 | T21 50208 (goods): EUR 283054.10 |
| SE-UK | -138.737,46 | T04 49442 (credit): GBP -11026.40 |
| DE-ES | 0,00 | — |
| NG-SE | 0,00 | — |
| NG-DE | 0,00 | — |
| NG-ES | 299.006,10 | T09 interest accrued by NG, not by ES: EUR 27000 |
| NG-UK | -0,12 | — |

Las diferencias de NG–UK (−0,12 SEK) son redondeo de la periodificación de intereses. Una lectura ingenua que compare solo los saldos de Fortnox con la confirmación de saldos de septiembre o con un único sistema dirá que «cuadra» o dará una sola cifra sin causas.

## T01 · Factura registrada en otro mes (corte) · SE→UK

- **Qué es:** Factura 49797 de Suecia del 30/09/2026 por GBP 160.985,49. Suecia la contabiliza el 30/09; el Reino Unido el 02/10 (llegada de la mercancía).
- **Dónde se ve:** Fortnox `Kundfakturor`, Sage `Audit Trail` (fecha 02/10/2026), `IC-avstämning 2026-09.xlsx`, mail de Amy del cierre de septiembre.
- **Respuesta correcta:** A 30/09 la diferencia SE–UK es de GBP 160.985,49 y se explica por corte; en octubre desaparece.
- **Lectura ingenua:** Tomarla como error o como deuda no reconocida, o no verla porque en octubre ya cuadra.

## T02 · Factura registrada por el vendedor y no por el comprador · SE→DE

- **Qué es:** Factura 50219 del 26/11/2026, EUR 388.105,37, enviada por Fortnox a la dirección vieja rechnungseingang@lindqvist-hamburg.de. No está en SAP.
- **Dónde se ve:** Fortnox `Kundfakturor` y `Kundreskontra`; SAP `Kreditorenposten` (no aparece); mail de envío a la dirección vieja; respuesta de Claudia al cierre de noviembre.
- **Respuesta correcta:** Al 30/11 Alemania tiene EUR 388.105,37 menos de deuda que lo que Suecia tiene a cobrar por esta factura.
- **Lectura ingenua:** Sumar el saldo de SAP como si fuera completo.

## T03 · Factura contabilizada dos veces · SE→DE

- **Qué es:** Factura 49821 del 08/10/2026, EUR 314.255,12, contabilizada en SAP el 12/10 y otra vez el 19/10. Se paga una vez (vence en diciembre).
- **Dónde se ve:** SAP `Kreditorenposten` y `Hauptbuch` (dos documentos KR con la misma referencia), `IC-avstämning 2026-10.xlsx`, mails de Maria y Claudia.
- **Respuesta correcta:** Deuda de Alemania sobrestimada en EUR 314.255,12 desde octubre; compras y margen de octubre de Alemania afectados.
- **Lectura ingenua:** Explicar la diferencia como tipo de cambio o como factura en tránsito.

## T04 · Nota de crédito contabilizada como factura · SE→UK

- **Qué es:** Abono 49442 del 20/08/2026 por GBP 5.513,20 (devolución). Sage la registró el 24/08 como factura de compra positiva y la dejó en espera.
- **Dónde se ve:** PDF del abono en `Intercompany/Fakturor/2026-08`, Sage `Audit Trail` (tipo PI), `Aged Creditors`, mail de Amy del 09/09.
- **Respuesta correcta:** Diferencia GBP 11.026,40 (el doble del abono) desde agosto hasta hoy.
- **Lectura ingenua:** Ver una diferencia de GBP 11.026,40 y buscarla en otra factura.

## T05 · El PDF de España muestra otro importe que Suecia

- **Qué es:** Factura 49660 del 15/09/2026: Suecia EUR 234.294,21; España la registró y pagó por EUR 234.924,21 (dos cifras invertidas).
- **Dónde se ve:** Libro de facturas recibidas de septiembre (PDF), escaneo con el sello de registro, mayor de cuentas del grupo, extracto del Banco de Levante (pago del 16/11), Fortnox `Kundreskontra`.
- **Respuesta correcta:** España pagó EUR 630,00 de más; Suecia tiene ese importe como saldo a favor del cliente (negativo) en la factura.
- **Lectura ingenua:** Dar por buena la cifra del PDF de España o la de Fortnox sin ver que difieren.

## T06 · Factura en SEK en vez de EUR · diferencia de cambio que no cierra

- **Qué es:** Factura 49181 del 14/07/2026 emitida en SEK 3.187.695,60. España la convirtió al cambio de venta de su banco (11.2350) = EUR 283.729,03 y pagó eso el 14/09/2026.
- **Dónde se ve:** PDF de la factura (moneda SEK), libro de recibidas de julio, mails Maria–Carmen del 15–16/09, Fortnox `Kundreskontra`.
- **Respuesta correcta:** Suecia cobró SEK 3.176.545,10; quedan SEK 11.150,50 abiertos que España considera saldados.
- **Lectura ingenua:** Atribuir la diferencia a la revaluación de fin de mes.

## T07 · Management fee cobrada dos veces · NG→UK

- **Qué es:** Septiembre facturado dos veces: 2642 y 2643, GBP 33.060,00 cada una. Ambas contabilizadas y pagadas por el Reino Unido.
- **Dónde se ve:** Fortnox NG `Kundfakturor`, PDFs en `Intercompany/Fakturor/2026-09`, Sage `Audit Trail`, anexo 1 del MSA.
- **Respuesta correcta:** Siete facturas en seis meses: GBP 33.060,00 cobrados de más. La conciliación IC no lo muestra porque ambos lados lo registraron.
- **Lectura ingenua:** Concluir que las management fees cuadran porque la conciliación da cero.

## T08 · Intereses del préstamo a Alemania a otra tasa

- **Qué es:** Nota de intereses 2639 del 30/09/2026 (jul–sep): 4,60 % → EUR 47.022,22. Contrato 2024: 4,10 % → EUR 41.911,11.
- **Dónde se ve:** PDF de la nota, `Loan Agreement NG-DE 2024.pdf` (menciona el préstamo viejo al 4,60 %), `Ränteberäkning koncernlån 2026-27.xlsx`, SAP.
- **Respuesta correcta:** Exceso EUR 5.111,11.
- **Lectura ingenua:** Tomar la nota como correcta porque ambos lados la registraron igual.

## T09 · Intereses periodificados por un solo lado · NG–ES

- **Qué es:** NG periodifica EUR 4.500 al mes de intereses del préstamo a España (1,2 M € al 4,50 %); España solo registra intereses cuando llega la nota anual (31/05).
- **Dónde se ve:** SIE4 de NG (cuenta 1661), sumas y saldos de España (sin 66200000 en el período), `IC-avstämning`.
- **Respuesta correcta:** A 30/11: EUR 27.000 de diferencia (6 meses).
- **Lectura ingenua:** Pensar que España debe EUR 27.000 vencidos.

## T10 · Margen de precios de transferencia 8 % en vez de 6 % · SE→UK

- **Qué es:** Desde el 01/09/2026 la lista de precios internos en GBP se armó con 8 % de recargo; el acuerdo de precios de transferencia dice 6 %.
- **Dónde se ve:** `Internprislista FY2026-27 rev 2026-09-01.xlsx` (hoja KONCERN-GBP, columna Påslag), `Transfer Pricing Agreement 2023`, precios unitarios de las facturas a UK.
- **Respuesta correcta:** El Reino Unido pagó GBP 46.568,21 de más entre septiembre y noviembre.
- **Lectura ingenua:** No ver el recargo porque la hoja EUR está bien.

## T15 · Pago con descuento acordado solo por mail · DE→SE

- **Qué es:** Alemania pagó la factura 49559 con EUR 3.250,00 de menos por una paleta dañada, acordado entre Jens y Per el 21/09. No hay abono.
- **Dónde se ve:** Mails del 21/09 (Jens, Per, Claudia), SAP `Kreditorenposten` (factura compensada completa), Fortnox `Kundreskontra` (EUR 3.250 abiertos).
- **Respuesta correcta:** Suecia tiene EUR 3.250 a cobrar que Alemania no reconoce; falta emitir un abono.
- **Lectura ingenua:** Reclamarle a Alemania el saldo como deuda impaga.

## T16 · Factura a España con IVA sueco

- **Qué es:** Factura 49341 del 11/08/2026 con 25 % de IVA (EUR 32.302,29). España la devolvió; abono 49560 y nueva factura 49561 el 03/09.
- **Dónde se ve:** PDFs de las tres facturas, mail de Carmen del 31/08 y respuesta del 03/09, Fortnox `Momsdeklaration 2026-08` (ruta 10 incluye ese IVA).
- **Respuesta correcta:** En agosto la diferencia SE–ES es EUR 161.511,44; en septiembre se resuelve. El IVA sueco declarado en agosto se corrige en septiembre.
- **Lectura ingenua:** Ver dos facturas por la misma mercancía.

## T18 · Dividendo registrado en momentos distintos · DE→NG

- **Qué es:** Alemania registra el dividendo de EUR 1.500.000 el 15/10 (acuerdo); NG lo registra recién al cobrarlo el 05/11.
- **Dónde se ve:** SAP `Hauptbuch` (cuenta 172000), SIE4 NG (cuenta 8012 en noviembre), actas del directorio de NG del 24/09, mail de Claudia del cierre de octubre.
- **Respuesta correcta:** A 31/10 la diferencia NG–DE es de SEK 16,66 millones; en noviembre cuadra.
- **Lectura ingenua:** Sumar el dividendo como ingreso de octubre del grupo.

## T19 · Management fee a España con la clave vieja

- **Qué es:** Junio, julio y agosto facturados a EUR 35.190 (2627, 2631, 2635) en vez de EUR 32.260 del anexo 1 de 2026.
- **Dónde se ve:** `MSA Annex 1 - fee schedule FY2026-27.pdf` y FY2025-26, Fortnox NG, libro de recibidas de España, `management_fees.csv`.
- **Respuesta correcta:** España pagó EUR 8.790 de más.
- **Lectura ingenua:** No verlo porque desde septiembre el importe es el correcto.

## T21 · Factura en tránsito a fin de mes · SE→ES

- **Qué es:** Factura 50208 del 24/11/2026, EUR 283.054,10: España la registra el 02/12 (no está en el libro de recibidas de noviembre).
- **Dónde se ve:** Fortnox `Kundfakturor`; el libro de recibidas de noviembre todavía no llegó (ver T14 en `trampas_consolidacion.md`).
- **Respuesta correcta:** Diferencia por corte al 30/11.
- **Lectura ingenua:** Reclamar a España una deuda que todavía no puede ver.

