# Trampas · Facturación, KSeF, Optima y clientes · Wisłotrans (05)

> Clave de respuestas. No se sube a Talonic. Generado por `d05/control.py` desde `faktury_sprzedazy*.csv`, `wplaty.csv`, `cenniki.csv`, `indeks_paliwowy.csv`, `kursy_nbp.csv`, `reklamacje.csv` y `correos.csv`.

## T06. Recargo de combustible de octubre con el índice de agosto (Electra-Dom)

**Qué es.** Para las cargas de octubre corresponde el índice de septiembre (6,05 zł/l → 3,0%); las facturas de Electra-Dom usaron el de agosto (6,18 zł/l → 3,7%). La línea de la factura dice «indeks ON 08/2026».

**Dónde se ve.** Líneas *Dopłata paliwowa* de las facturas KSeF de Electra-Dom de octubre (y primera quincena de noviembre si incluye cargas de octubre), el cennik 2026 (hoja *Dopłata paliwowa*) y `indeks_paliwowy`.

**Respuesta correcta.** 
- `FV/0009/11/2026`: 3.7% sobre 105 480,00 PLN; correcto 3.0% → cobrado de más 738,36 PLN
- `FV/0010/10/2026`: 3.7% sobre 105 190,00 PLN; correcto 3.0% → cobrado de más 736,33 PLN
- `FVE/031/11/2026`: 3.7% sobre 6 855,00 EUR; correcto 3.0% → cobrado de más 47,99 EUR
- `FVE/040/10/2026`: 3.7% sobre 10 325,00 EUR; correcto 3.0% → cobrado de más 72,28 EUR

**Lectura ingenua.** Ver que hay recargo y que el porcentaje está en el rango habitual.

## T07. Precios 2025 facturados con el cennik 2026 vigente (Napoje Jantar)

**Qué es.** El aneks nr 2 fija el cennik 2026 desde el 1/7/2026; el TMS se actualizó el 1/9. Julio y agosto se facturaron con las tarifas 2025.

**Dónde se ve.** Aneks en `Archivos - Serwer plików/Umowy/Klienci/Napoje Jantar Sp. z o.o./`, cennik 2026 en `Cenniki/2026`, mails de Michał (junio) y Kamil (1/9) en `rozliczenia@`/`spedycja@`, y las facturas: `FV/0001/08/2026`, `FV/0001/09/2026`, `FV/0002/07/2026`, `FV/0002/08/2026`.

**Respuesta correcta.** 210 órdenes de julio-agosto subfacturadas en 15 070,00 PLN de flete (más el recargo de combustible proporcional).

**Lectura ingenua.** Comparar con el cennik 2025, que está en la misma carpeta.

## T08. Factura duplicada: la misma orden en dos números KSeF

**Qué es.** La orden `ZL/26/09/0023` de Electra-Dom está en la factura colectiva `FV/0013/09/2026` y además en `FV/0021/09/2026`, emitida aparte a pedido del cliente.

**Dónde se ve.** Dos XML de KSeF con la misma orden en `P_7` (7798067992-20260910-3785D68306A2-2E y el de la colectiva), el mail del pedido y la respuesta con la factura adjunta. El cliente pagó solo la colectiva.

**Respuesta correcta.** `FV/0021/09/2026` (3 146,88 PLN) debe anularse con una corrección; hoy figura como deuda vencida en las *Rozrachunki* de noviembre.

**Lectura ingenua.** Reclamarle el pago al cliente.

## T09. Corrección emitida en KSeF y no registrada en Optima

**Qué es.** La nota de crédito `FK/001/10/2026` (-1 240,00 EUR, reclamación por daño en la orden `ZL/26/09/0422`) está en KSeF pero no en el registro de ventas de Optima.

**Dónde se ve.** `Facturacion - KSeF/Sprzedaż/2026-10/7798067992-20261006-7E52CA4E0DBB-05.xml` contra `Rejestr VAT sprzedaży 2026-10.xlsx` y las *Rozrachunki*.

**Respuesta correcta.** La factura `FVE/002/09/2026` aparece con un saldo abierto igual a la corrección: no es deuda, el cliente ya descontó la nota.

**Lectura ingenua.** Tratar el saldo como impago de Detalix.

## T10. CMR con pallets distintos de la orden → reclamación → nota de crédito

**Qué es.** La orden `ZL/26/10/0532` (Meble Warta S.A.) salió con 31 pallets; el destinatario anotó en el CMR que faltaba uno.

**Dónde se ve.** CMR (`Escaneos - CMR POD/Koperty kierowców/2026-10/20261029172013_KM-C3550i.pdf`), reclamación `REK/001/2026` en `Reklamacje/2026/`, nota de crédito `FK/001/11/2026` y su mail.

**Respuesta correcta.** Faltó 1 pallet; se reconoció 438,00 EUR con `FK/001/11/2026`.

**Lectura ingenua.** Leer los pallets solo del TMS o de la factura.

## T11. Pago menor por nota de débito del cliente (Hausmann)

**Qué es.** Hausmann pagó `FVE/053/09/2026` con 250,00 EUR menos: descontó su Belastungsanzeige BA-2026-0871 por demora en la orden `ZL/26/07/0881`.

**Dónde se ve.** Mail con la Belastungsanzeige (PDF) y el *Zahlungsavis* en `rozliczenia@`; registro de reclamaciones; Optima.

**Respuesta correcta.** Factura 58 148,89 EUR, pagado 57 898,89 EUR el 05.10.2026; la diferencia es la penalidad aceptada, no una deuda.

**Lectura ingenua.** Reclamar 250 EUR como impago.

## T12. IVA en PLN de una factura en EUR con el tipo NBP de la fecha equivocada

**Qué es.** `FVE/007/08/2026` (Baltic Bridge, tramos nacionales al 23%) convirtió el IVA con la tabla NBP del mismo día de emisión (148/A/NBP/2026, 4.1666) en vez del último día hábil anterior (147/A/NBP/2026, 4.1752).

**Dónde se ve.** `Facturacion - KSeF/Sprzedaż/2026-08/7798067992-20260803-D9E658D31A07-59.xml` (`P_14_1W`, `KursWaluty`, `DodatkowyOpis`) y el registro de ventas de Optima.

**Respuesta correcta.** IVA en PLN correcto 7 334,20; facturado 7 319,09; diferencia -15,11 PLN.

**Lectura ingenua.** No verificar la fecha de la tabla NBP.

## T18. El mismo cliente con nombres distintos

**Qué es.** Detalix Automotive Sp. z o.o. pasó a llamarse Detalix Automotive Poland Sp. z o.o. el 1/9/2026 (mismo NIP). Van der Meulen figura en el TMS como «VDM VENLO».

**Dónde se ve.** TMS (`klienci.csv`, `zlecenia_…csv`: nombre viejo), KSeF (nombre nuevo desde septiembre), Optima (*akronim* DETALIX / VAN DER MEULEN, nombre nuevo en *Kontrahenci*), mail del 24/8 en `rozliczenia@`.

**Respuesta correcta.** Es un solo cliente en cada caso; ventas y deuda deben sumarse bajo el mismo NIP/VAT.

**Lectura ingenua.** Tratarlos como dos clientes distintos.

## T19. Precio pactado por e-mail distinto del TMS y la factura

**Qué es.** Orden spot `ZL/26/06/0683` (Mebelstyl Kępno Sp. z o.o.): Kamil confirmó por mail 2 575,00 EUR; TMS y factura dicen 2 475,00 EUR. Orden `ZL/26/09/0089` (Agro-Mix Kalisz Sp. z o.o.): se aceptó por mail 1 850,00 PLN, se facturó 2 050,00 PLN y el cliente lo reclamó (corrección).

**Dónde se ve.** Hilos de `spedycja@` (pedido y confirmación) y de `rozliczenia@` (reclamo), TMS y KSeF.

**Respuesta correcta.** `ZL/26/06/0683`: se dejó de cobrar 100,00 EUR. `ZL/26/09/0089`: ya corregido con la nota de crédito.

**Lectura ingenua.** Creer que el TMS refleja siempre lo pactado.

