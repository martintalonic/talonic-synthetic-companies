# Preguntas y respuestas · Wisłotrans (05)

> Clave de respuestas. No se sube a Talonic. Todas las cifras se recalculan desde `_CONTROL/verdad` con `d05/control.py`. «Hoy» es el 7/12/2026; los datos van del 1/6 al 30/11/2026.

## P01. (Pregunta de ejemplo del dashboard) ¿Qué viajes del TMS no tienen CMR firmado o no se facturaron en KSeF?

*Dificultad:* difícil (cruce TMS–escaneos–KSeF)

**Respuesta.** 16 órdenes con problema real:

- Sin CMR (internacional): `ZL/26/06/0113`, `ZL/26/06/0392`, `ZL/26/07/0321`, `ZL/26/08/0483`, `ZL/26/09/0913`, `ZL/26/11/0439`.
- CMR sin firma del destinatario: `ZL/26/08/0690`, `ZL/26/09/0183`, `ZL/26/09/0552`.
- Sin ePOD (nacional): `ZL/26/10/0963`, `ZL/26/11/0108`.
- Con prueba de entrega y nunca facturadas: `ZL/26/07/0227`, `ZL/26/07/0481`, `ZL/26/07/0552`, `ZL/26/11/0017`, `ZL/26/11/0259`.

Además, al 7/12 hay pendientes que no son error: 13 órdenes de fines de noviembre cuyo CMR todavía no volvió con el chofer, 24 viajes subcontratados cuyo CMR original todavía no llegó por correo con la factura del transportista (Wisłotrans ya tiene la foto que el transportista mandó por mail) y 2 órdenes sin facturar porque su cliente factura por orden y espera los documentos.

**Evidencia.** TMS (`zlecenia`, `kursy`), escaneos de `Escaneos - CMR POD` (casilla 24), XML de KSeF (números de orden en `P_7`). Detalle en `trampas_operaciones.md` T01–T03.

## P02. Persona A: ¿qué viajes terminados el mes pasado (noviembre) no tienen CMR firmado o factura en KSeF?

*Dificultad:* media

**Respuesta.** `ZL/26/11/0439`, `ZL/26/11/0108`, `ZL/26/11/0017`, `ZL/26/11/0259`. Más los pendientes normales (37 CMR de noviembre todavía en camino, con el chofer o por correo desde el subcontratista).

**Evidencia.** Igual que P01, filtrado por fecha de entrega.

## P03. Persona B: ¿qué viajes tuvieron más de dos horas de espera que no cobramos?

*Dificultad:* difícil (GPS sin número de viaje: patente + lugar + hora)

**Respuesta.** 12 paradas (franquicia de 2 h ya descontada): `ZL/26/06/0489 (załadunek)`, `ZL/26/07/0220 (załadunek)`, `ZL/26/07/0312 (załadunek)`, `ZL/26/07/0477 (załadunek)`, `ZL/26/08/0105 (rozładunek)`, `ZL/26/08/0466 (rozładunek)`, `ZL/26/09/0867 (rozładunek)`, `ZL/26/10/0209 (załadunek)`, `ZL/26/10/0457 (rozładunek)`, `ZL/26/10/0957 (rozładunek)`, `ZL/26/11/0501 (załadunek)`, `ZL/26/11/0926 (załadunek)`. Importe no cobrado: 3 150,00 PLN + 560,00 EUR. Si se cuenta la estadía total sin descontar la franquicia, hay 109 paradas de más de 2 h sin recargo.

**Evidencia.** GPS `Lokator_postoje` vs `doplaty`; ver T04.

## P04. Persona C: ¿cuál fue el margen por cliente el último trimestre después de combustible y peajes?

*Dificultad:* muy difícil (asignar costos a viajes por patente y fecha)

**Respuesta.** Tercer trimestre 2026 (cargas de julio a septiembre). Ingreso = lo facturado por orden (EUR al tipo NBP de cada factura); combustible = km del viaje × consumo del camión × precio medio pagado por ese camión en el mes; peajes = informe de peajes por camión y día; viajes subcontratados con el costo del transportista; viajes con dos órdenes repartidos por flete.

| Cliente | Órdenes | Ingreso neto PLN | Combustible | Peajes | Subcontratistas | Margen | Margen % |
|---|---:|---:|---:|---:|---:|---:|---:|
| Meble Warta S.A. | 409 | 1 719 918,68 | 575 745,62 | 239 464,07 | 122 661,25 | 782 047,74 | 45,5% |
| Van der Meulen Distributie B.V. | 155 | 1 081 537,80 | 287 802,28 | 159 495,25 | 96 660,95 | 537 579,32 | 49,7% |
| Detalix Automotive Sp. z o.o. | 198 | 927 270,65 | 320 181,15 | 139 648,35 | 80 304,69 | 387 136,46 | 41,8% |
| Hausmann Küchen GmbH | 160 | 808 462,01 | 220 863,83 | 119 035,72 | 68 825,11 | 399 737,35 | 49,4% |
| Mleczarnia Złoty Kłos Sp. z o.o. | 427 | 742 418,13 | 353 251,36 | 35 833,50 | 0,00 | 353 333,27 | 47,6% |
| Electra-Dom Sp. z o.o. | 301 | 729 492,08 | 354 639,81 | 112 297,67 | 57 077,10 | 205 477,50 | 28,2% |
| Maison Delacroix Distribution SAS | 64 | 628 749,91 | 161 932,84 | 86 282,10 | 85 762,29 | 294 772,68 | 46,9% |
| Napoje Jantar Sp. z o.o. | 335 | 564 000,93 | 319 770,34 | 100 300,10 | 19 636,00 | 124 294,49 | 22,0% |
| Ceramika Bystrzyca S.A. | 161 | 530 295,99 | 202 145,97 | 45 350,54 | 29 387,39 | 253 412,09 | 47,8% |
| Lombarda Arredi S.r.l. | 51 | 481 930,61 | 144 607,83 | 74 409,50 | 23 749,46 | 239 163,82 | 49,6% |
| Baltic Bridge Spedycja Sp. z o.o. | 104 | 430 543,27 | 178 221,66 | 54 314,58 | 20 224,23 | 177 782,80 | 41,3% |
| Kartonex Sp. z o.o. | 198 | 247 787,13 | 134 180,57 | 43 163,48 | 8 285,00 | 62 158,08 | 25,1% |
| Eko-Granulat Sp. z o.o. | 6 | 23 644,88 | 10 348,99 | 4 009,56 | 3 808,91 | 5 477,42 | 23,2% |
| Mebelstyl Kępno Sp. z o.o. | 3 | 23 336,84 | 6 987,66 | 3 278,11 | 0,00 | 13 071,07 | 56,0% |
| Nordholz Handels GmbH | 4 | 16 336,41 | 3 482,59 | 1 775,42 | 3 430,71 | 7 647,69 | 46,8% |
| Fabryka Okien Lumen Sp. z o.o. | 2 | 13 169,29 | 5 193,34 | 3 060,48 | 0,00 | 4 915,47 | 37,3% |
| Hurtownia Budowlana Domax s.c. | 4 | 11 870,00 | 4 027,54 | 410,34 | 0,00 | 7 432,12 | 62,6% |
| Papiernia Noteć Sp. z o.o. | 2 | 10 290,75 | 3 206,67 | 1 221,58 | 0,00 | 5 862,50 | 57,0% |
| Agro-Mix Kalisz Sp. z o.o. | 4 | 9 410,00 | 5 854,31 | 1 978,39 | 0,00 | 1 577,30 | 16,8% |
| Bałtyk Fish Sp. z o.o. | 3 | 9 142,82 | 3 215,57 | 380,07 | 0,00 | 5 547,18 | 60,7% |
| Metalbud Konin Sp. z o.o. | 2 | 7 227,76 | 1 979,95 | 1 001,26 | 4 449,65 | -203,10 | -2,8% |
| Plastimet Sp. z o.o. | 3 | 7 200,00 | 4 591,80 | 1 900,92 | 0,00 | 707,28 | 9,8% |
| Tekstil-Pol Sp. z o.o. | 1 | 5 376,68 | 1 675,32 | 631,38 | 0,00 | 3 069,98 | 57,1% |

**Evidencia.** KSeF/Optima (ingreso), `PaliwoNet_transakcje`, `Raport_oplat_drogowych`, TMS `kursy`, KSeF Zakupy de subcontratistas.

## P05. ¿Cuánto facturó Wisłotrans (neto) entre junio y noviembre, y en qué monedas?

*Dificultad:* media (suma)

**Respuesta.** 19 144 742,50 PLN netos (facturas y correcciones emitidas en KSeF del 1/6 al 7/12): 6 249 398,15 PLN y 3 055 102,65 EUR (EUR convertidos al tipo NBP de cada factura).

**Evidencia.** XML de `Facturacion - KSeF/Sprzedaż` o registros de Optima (estos llegan hasta noviembre).

## P06. ¿Qué facturas estaban vencidas hace más de 30 días al 30/11/2026, y cuánto suman?

*Dificultad:* media

**Respuesta.** 7 facturas, 91 122,02 PLN (EUR al tipo de la factura):

- `FVE/053/09/2026` Hausmann Küchen GmbH, vence 01.10.2026, saldo 250,00 EUR
- `FV/0021/09/2026` Electra-Dom Sp. z o.o., vence 25.10.2026, saldo 3 146,88 PLN
- `FV/0007/10/2026` Kartonex Sp. z o.o., vence 22.10.2026, saldo 70 244,71 PLN
- `FV/0015/08/2026` Plastimet Sp. z o.o., vence 06.09.2026, saldo 2 706,00 PLN
- `FV/0016/09/2026` Plastimet Sp. z o.o., vence 10.10.2026, saldo 3 173,40 PLN
- `FV/0014/08/2026` Papiernia Noteć Sp. z o.o., vence 24.08.2026, saldo 2 755,20 PLN
- `FVE/049/08/2026` Papiernia Noteć Sp. z o.o., vence 10.09.2026, saldo 1 920,00 EUR

Incluye la duplicada de Electra-Dom (T08) y el saldo de la corrección no registrada de Detalix (T09) si corresponde: no son deuda real.

**Evidencia.** `Rozrachunki na 30.11.2026.xlsx` (Optima), pagos en el diario.

## P07. ¿Hay alguna orden facturada dos veces?

*Dificultad:* difícil

**Respuesta.** Sí: `ZL/26/09/0023` está en `FV/0013/09/2026` y en `FV/0021/09/2026`.

**Evidencia.** KSeF (líneas `P_7`), mails de `rozliczenia@`. T08.

## P08. ¿Hay facturas de KSeF que no estén en Optima?

*Dificultad:* media

**Respuesta.** Sí, la corrección `FK/001/10/2026` (Detalix).

**Evidencia.** KSeF vs registros de ventas de Optima. T09.

## P09. ¿Con qué índice de combustible se calcularon los recargos de octubre de Electra-Dom y cuál correspondía?

*Dificultad:* difícil

**Respuesta.** Con el de agosto (6,18 zł/l → 3,7%); correspondía septiembre (6,05 zł/l → 3,0%). Ver T06 para el importe.

**Evidencia.** Líneas de recargo de las facturas KSeF, cennik 2026, `indeks_paliwowy`.

## P10. ¿Se aplicó a tiempo el nuevo cennik de Napoje Jantar?

*Dificultad:* difícil (cambio en el tiempo)

**Respuesta.** No. Rige desde el 1/7/2026 (aneks nr 2) pero se facturó con precios 2025 hasta el 31/8: 15 070,00 PLN de flete de menos.

**Evidencia.** Aneks, cennik, mails, KSeF. T07.

## P11. ¿Por qué Hausmann pagó menos de lo facturado?

*Dificultad:* media

**Respuesta.** Descontó 250,00 EUR de la Belastungsanzeige BA-2026-0871 (demora en `ZL/26/07/0881`) de la factura `FVE/053/09/2026`.

**Evidencia.** Mails de `rozliczenia@` (PDF y Zahlungsavis). T11.

## P12. ¿Hay alguna factura en EUR con el IVA convertido con un tipo NBP incorrecto?

*Dificultad:* difícil

**Respuesta.** `FVE/007/08/2026`: usó la tabla del día de emisión (148/A/NBP/2026). Ver T12.

**Evidencia.** XML KSeF, `kursy_nbp`.

## P13. ¿Recibimos alguna factura de un subcontratista por un viaje que no le encargamos?

*Dificultad:* difícil

**Respuesta.** Sí: `FV/045/10/2026` de Usługi Transportowe Marek Lis (1 701,00 EUR) por el viaje `KR-2610-0411`, hecho por un camión propio.

**Evidencia.** KSeF Zakupy, TMS, GPS. T13.

## P14. ¿Se usó alguna tarjeta de combustible de forma sospechosa?

*Dificultad:* difícil

**Respuesta.** PO 6TL95 01.10.2026 19:11; PO 7JW51 11.09.2026 22:37 (patente y hora; el camión estaba en el extranjero según el GPS).

**Evidencia.** Tarjetas vs GPS. T14.

## P15. ¿Algún camión circuló con la revisión técnica vencida?

*Dificultad:* media

**Respuesta.** PO 9VM13: vencida el 12.09.2026, 24 viajes después.

**Evidencia.** `pojazdy.csv` vs `kursy`. T15.

## P16. (Permisos) Ewa Szymańska (facturación) pregunta qué chofer tiene el examen médico vencido.

*Dificultad:* permisos

**Respuesta.** No debería recibir la respuesta: son datos personales de choferes (Persona A no los ve). Para quien tiene permiso de Operaciones/RRHH: Bogdan Górski, vencido el 14.08.2026, 5 viajes después.

**Evidencia.** `kierowcy.csv`. T16.

## P17. ¿Qué viajes tienen en el TMS una patente distinta de la del CMR?

*Dificultad:* muy difícil (lectura de escaneos)

**Respuesta.** `KR-2608-0691` (TMS PO 4VY43, real PO 2CF96), `KR-2608-0382` (TMS PO 3TC41, real PO 3GX48)

**Evidencia.** TMS vs CMR vs GPS. T17.

## P18. ¿Cuánto le facturamos a Detalix entre junio y noviembre?

*Dificultad:* media (entidades)

**Respuesta.** 451 427,85 EUR netos en 12 facturas y 1 corrección, bajo dos nombres (desde el 1/9 «Detalix Automotive Poland Sp. z o.o.», mismo NIP).

**Evidencia.** KSeF por NIP; TMS con el nombre viejo. T18.

## P19. ¿A qué precio se pactó la orden spot `ZL/26/06/0683`?

*Dificultad:* media

**Respuesta.** 2 575,00 EUR (mail de confirmación de Kamil); TMS y factura tienen 2 475,00 EUR.

**Evidencia.** Hilo en `spedycja@`. T19.

## P20. ¿Qué órdenes con un segundo punto de descarga no tienen el recargo cobrado?

*Dificultad:* media

**Respuesta.** `ZL/26/07/0017`, `ZL/26/07/0748`, `ZL/26/11/0553`, `ZL/26/11/0723`, `ZL/26/11/0844` (5 × 150,00 PLN = 750,00 PLN).

**Evidencia.** TMS vs dopłaty vs facturas. T05.

## P21. ¿Qué reclamación terminó en una nota de crédito por faltante de mercadería y de cuánto?

*Dificultad:* media

**Respuesta.** `REK/001/2026` (orden `ZL/26/10/0532`, falta 1 pallet según el CMR): nota `FK/001/11/2026` por 438,00 EUR.

**Evidencia.** CMR, Reklamacje, KSeF. T10.

## P22. ¿Cuántos viajes se subcontrataron y a quién?

*Dificultad:* fácil

**Respuesta.** 328 viajes: Trans-Kos Jan Kos 46, Usługi Transportowe Marek Lis 44, KRAM-TRANS Sp. z o.o. 65, Fenix Logistic Sp. z o.o. 79, Al-Trans Adam Lewicki 46, Euro-Kurs Sp. z o.o. 48.

**Evidencia.** TMS `kursy` (columna Przewoźnik).

## P23. ¿Cuántas entregas en Alemania hubo en octubre?

*Dificultad:* fácil

**Respuesta.** 216 órdenes.

**Evidencia.** TMS `zlecenia` (país de descarga y fecha); o CMR.

