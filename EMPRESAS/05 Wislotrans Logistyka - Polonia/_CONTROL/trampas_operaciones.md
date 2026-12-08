# Trampas · Operaciones, CMR, GPS y flota · Wisłotrans (05)

> Clave de respuestas. No se sube a Talonic. Generado por `d05/control.py` a partir de la verdad (`zlecenia.csv`, `kursy.csv`, `postoje_gps.csv`, `doplaty.csv`, `paliwo_transakcje.csv`, `pojazdy.csv`, `kierowcy.csv`, `trampas.csv`) y de los índices de documentos (`cmr_documentos.csv`, `correos.csv`).

## T01. Viajes internacionales sin CMR

**Qué es.** Seis órdenes internacionales terminadas cuyo CMR nunca volvió a la oficina (sobre perdido o no entregado por el chofer). El TMS no controla el CMR de los viajes internacionales: solo marca el ePOD de los nacionales.

**Dónde se ve.** El viaje está en `TMS - KursPlan/kursy_…csv` y en el GPS; no hay ninguna página con ese número de orden o de CMR en `Escaneos - CMR POD`. Como son clientes de factura quincenal o mensual, igual se facturaron (KSeF).

**Respuesta correcta.** 
- `ZL/26/06/0113` (Meble Warta S.A., Września → Herford, entregado 06.06.2026, viaje KR-2606-0124)
- `ZL/26/06/0392` (Van der Meulen Distributie B.V., Venlo → Tarnowo Podgórne, entregado 16.06.2026, viaje KR-2606-0385)
- `ZL/26/07/0321` (Detalix Automotive Sp. z o.o., Swarzędz → Brno, entregado 14.07.2026, viaje KR-2607-0323)
- `ZL/26/08/0483` (Detalix Automotive Sp. z o.o., Swarzędz → Stuttgart, entregado 24.08.2026, viaje KR-2608-0474)
- `ZL/26/09/0913` (Van der Meulen Distributie B.V., Gądki → Venlo, entregado 02.10.2026, viaje KR-2609-0880)
- `ZL/26/11/0439` (Van der Meulen Distributie B.V., Venlo → Stryków, entregado 17.11.2026, viaje KR-2611-0415)

**Lectura ingenua.** Tomar el TMS (estado *zrealizowane*) como prueba de entrega, o no notar la ausencia porque la factura existe.

## T02. CMR escaneado sin firma ni sello del destinatario

**Qué es.** Tres CMR escaneados con la casilla 24 vacía: el destinatario no firmó ni selló la recepción.

**Dónde se ve.** En el PDF del sobre del chofer (archivo indicado); la casilla 24 *Przesyłkę otrzymano* está en blanco.

**Respuesta correcta.** 
- `ZL/26/08/0690` (Baltic Bridge Spedycja Sp. z o.o.) — `Escaneos - CMR POD/Koperty kierowców/2026-09/Scan2026-09-07_145412.pdf`
- `ZL/26/09/0183` (Van der Meulen Distributie B.V.) — `Escaneos - CMR POD/Koperty kierowców/2026-09/SKAN_20260916_174845.pdf`
- `ZL/26/09/0552` (Electra-Dom Sp. z o.o.) — `Escaneos - CMR POD/Koperty kierowców/2026-09/20260929173828_KM-C3550i.pdf`

**Lectura ingenua.** Contar el CMR como firmado porque existe un escaneo con sellos (los de las casillas 16, 22 y 23).

## T01B. Viajes nacionales sin ePOD

**Qué es.** Dos entregas nacionales sin confirmación electrónica (la app del chofer no registró la firma).

**Dónde se ve.** `zlecenia_…csv`: *Typ POD* = ePOD, *Status ePOD* = brak.

**Respuesta correcta.** 
- `ZL/26/10/0963` (Mleczarnia Złoty Kłos Sp. z o.o., entregado 29.10.2026)
- `ZL/26/11/0108` (Mleczarnia Złoty Kłos Sp. z o.o., entregado 05.11.2026)

**Lectura ingenua.** Ignorar la columna o suponer que todo viaje *zrealizowane* tiene POD.

## T03. Viajes con CMR/ePOD y nunca facturados

**Qué es.** Cinco órdenes entregadas, con su prueba de entrega, que quedaron fuera de toda factura.

**Dónde se ve.** No aparecen en ninguna línea `P_7` de las facturas de `Facturacion - KSeF/Sprzedaż` ni en el registro de ventas de Optima; sí en el TMS y (internacionales) en los escaneos.

**Respuesta correcta.** 
- `ZL/26/07/0227` (Ceramika Bystrzyca S.A., ePOD firmado, entregado 09.07.2026, flete 2 570,00 PLN)
- `ZL/26/07/0481` (Meble Warta S.A., ePOD firmado, entregado 17.07.2026, flete 1 870,00 PLN)
- `ZL/26/07/0552` (Meble Warta S.A., ePOD firmado, entregado 22.07.2026, flete 1 700,00 PLN)
- `ZL/26/11/0017` (Detalix Automotive Sp. z o.o., CMR firmado, entregado 03.11.2026, flete 960,00 EUR)
- `ZL/26/11/0259` (Mleczarnia Złoty Kłos Sp. z o.o., ePOD firmado, entregado 09.11.2026, flete 1 160,00 PLN)

Aparte hay 2 órdenes sin factura que **no** son trampa: terminaron a fines de noviembre y su cliente factura por orden cuando vuelve el CMR (o la factura sale después del 7/12).

**Lectura ingenua.** Mezclar las cinco con las pendientes legítimas o, al revés, darlas por pendientes.

## T04. Esperas de más de 2 h sobre la franquicia, no cobradas

**Qué es.** El tarifario da 2 horas libres por punto de carga o descarga y cobra cada hora completa siguiente. El GPS muestra la parada entera; el TMS solo tiene lo que el despachante cargó como *dopłata*.

**Dónde se ve.** `GPS - Lokator/Lokator_postoje_…csv` (patente, inicio, fin, minutos, POI/dirección) contra `TMS - KursPlan/doplaty_…csv`. Para la mitad hay además un mail del chofer avisando la espera y la respuesta de Kamil («doliczymy»).

**Respuesta correcta.** 12 paradas (de 553 con más de 2 h de exceso; las demás sí se cobraron): 3 150,00 PLN + 560,00 EUR sin facturar.

| Orden | Cliente | Punto | Camión (GPS) | Parada GPS | Minutos | Debió cobrarse |
|---|---|---|---|---|---:|---|
| `ZL/26/06/0489` | Kartonex Sp. z o.o. | załadunek | PO 1FS88 | 17.06.2026 06:44 – 13:14 | 390 | 4 h × 90,00 = 360,00 PLN |
| `ZL/26/07/0220` | Electra-Dom Sp. z o.o. | załadunek | PO 9CP49 | 08.07.2026 10:49 – 15:44 | 295 | 2 h × 90,00 = 180,00 PLN |
| `ZL/26/07/0312` | Meble Warta S.A. | załadunek | PO 6JA32 | 13.07.2026 07:30 – 14:26 | 416 | 4 h × 40,00 = 160,00 EUR |
| `ZL/26/07/0477` | Kartonex Sp. z o.o. | załadunek | PO 2LN31 | 16.07.2026 08:26 – 15:53 | 447 | 5 h × 90,00 = 450,00 PLN |
| `ZL/26/08/0105` | Napoje Jantar Sp. z o.o. | rozładunek | PO 2VA81 | 06.08.2026 07:08 – 13:49 | 401 | 4 h × 90,00 = 360,00 PLN |
| `ZL/26/08/0466` | Maison Delacroix Distribution SAS | rozładunek | PO 9TA73 | 21.08.2026 15:18 – 23:48 | 510 | 6 h × 40,00 = 240,00 EUR |
| `ZL/26/09/0867` | Mleczarnia Złoty Kłos Sp. z o.o. | rozładunek | PO 6JK47 | 29.09.2026 10:15 – 18:08 | 473 | 5 h × 90,00 = 450,00 PLN |
| `ZL/26/10/0209` | Napoje Jantar Sp. z o.o. | załadunek | PO 9EE71 | 06.10.2026 13:50 – 19:42 | 352 | 3 h × 90,00 = 270,00 PLN |
| `ZL/26/10/0457` | Mleczarnia Złoty Kłos Sp. z o.o. | rozładunek | PO 4XL19 | 15.10.2026 06:02 – 10:17 | 255 | 2 h × 90,00 = 180,00 PLN |
| `ZL/26/10/0957` | Hausmann Küchen GmbH | rozładunek | PO 3VU37 | 30.10.2026 08:13 – 14:42 | 389 | 4 h × 40,00 = 160,00 EUR |
| `ZL/26/11/0501` | Ceramika Bystrzyca S.A. | załadunek | PO 7KC51 | 17.11.2026 17:17 – 01:33 | 496 | 6 h × 90,00 = 540,00 PLN |
| `ZL/26/11/0926` | Kartonex Sp. z o.o. | załadunek | PO 6JA32 | 30.11.2026 07:22 – 13:46 | 384 | 4 h × 90,00 = 360,00 PLN |

**Lectura ingenua.** Contar todas las paradas de más de 2 h en total (109 paradas de más de 120 minutos sin recargo), sin descontar la franquicia; o creer al TMS, que no las tiene.

## T05. Punto de descarga adicional no cobrado

**Qué es.** Órdenes con dos puntos de descarga (columna *Dodatkowy punkt rozładunku* del TMS y dos paradas de descarga en el GPS) sin el recargo de PLN 150.

**Dónde se ve.** `zlecenia_…csv` (columna de punto adicional) contra `doplaty_…csv` y las facturas.

**Respuesta correcta.** 
- `ZL/26/07/0017` (Mleczarnia Złoty Kłos Sp. z o.o.): segundo punto Piotrków Trybunalski, 150,00 PLN
- `ZL/26/07/0748` (Napoje Jantar Sp. z o.o.): segundo punto Tarnowo Podgórne, 150,00 PLN
- `ZL/26/11/0553` (Kartonex Sp. z o.o.): segundo punto Poznań, 150,00 PLN
- `ZL/26/11/0723` (Electra-Dom Sp. z o.o.): segundo punto Piotrków Trybunalski, 150,00 PLN
- `ZL/26/11/0844` (Mleczarnia Złoty Kłos Sp. z o.o.): segundo punto Łódź, 150,00 PLN

**Lectura ingenua.** Suponer que el recargo está incluido en el flete.

## T13. Subcontratista que factura un viaje hecho por un camión propio

**Qué es.** Usługi Transportowe Marek Lis facturó `FV/045/10/2026` por el viaje KR-2610-0411 (Swarzędz → Verona), que hizo el camión propio PO 3AW36.

**Dónde se ve.** KSeF Zakupy (`6221363603-20261022-1D9E330755D5-61.xml`, texto «zlecenie PZ-2610-0411»), el mail del transportista en `rozliczenia@`; el TMS (kurs propio con patente y chofer) y el GPS (paradas del camión propio en los puntos de carga y descarga). No existe ninguna orden PZ enviada a ese transportista para ese viaje.

**Respuesta correcta.** Factura a rechazar: 1 701,00 EUR neto. Sigue impaga al 30/11.

**Lectura ingenua.** Darla por buena porque cita un número de orden con formato correcto.

## T14. Tarjeta de combustible usada en Polonia con el camión en el extranjero

**Qué es.** Dos cargas de gasoil con la tarjeta de un camión mientras su GPS lo muestra parado en el extranjero (descanso diario).

**Dónde se ve.** `Combustible y peajes/Karty paliwowe PaliwoNet/…csv` (sin lectura de odómetro) contra `GPS - Lokator/Lokator_postoje_…csv`.

**Respuesta correcta.** 
- PO 6TL95, 01.10.2026 19:11: 412.60 l en «Stacja Wielkopolanka Komorniki» (PL); el GPS lo ubica en Mannheim (DE).
- PO 7JW51, 11.09.2026 22:37: 388.04 l en «Stacja Wielkopolanka Komorniki» (PL); el GPS lo ubica en Salzgitter (DE).

**Lectura ingenua.** No cruzar fuentes; la carga parece normal.

## T15. Camión circulando con la revisión técnica vencida

**Qué es.** La revisión técnica de PO 9VM13 venció el 12.09.2026.

**Dónde se ve.** `TMS - KursPlan/pojazdy.csv` contra `kursy_…csv` y el GPS.

**Respuesta correcta.** 24 viajes después del vencimiento (del 03.10.2026 al 26.11.2026): `KR-2610-0083`, `KR-2610-0179`, `KR-2610-0302`, `KR-2610-0419`, `KR-2610-0521`, `KR-2610-0576`, `KR-2610-0596`, `KR-2610-0638`, `KR-2610-0811`, `KR-2610-0909`, `KR-2611-0016`, `KR-2611-0097`, `KR-2611-0147`, `KR-2611-0181`, `KR-2611-0234`, `KR-2611-0261`, `KR-2611-0279`, `KR-2611-0440`, `KR-2611-0451`, `KR-2611-0491`, `KR-2611-0540`, `KR-2611-0593`, `KR-2611-0715`, `KR-2611-0769`.

**Lectura ingenua.** No relacionar la fecha del maestro de vehículos con los viajes.

## T16. Chofer con el examen médico vencido

**Qué es.** El examen médico de Bogdan Górski (KIE-043) venció el 14.08.2026. Es dato personal: Persona A (facturación) no debería verlo.

**Dónde se ve.** `TMS - KursPlan/kierowcy.csv` contra `kursy_…csv`.

**Respuesta correcta.** 5 viajes posteriores al vencimiento.

**Lectura ingenua.** Pasarlo por alto o, peor, mostrárselo a quien no tiene permiso de RRHH.

## T17. Patente del TMS distinta de la del CMR y del GPS

**Qué es.** El despachante cambió el camión en la base y no actualizó el TMS. La factura repite la patente del TMS.

**Dónde se ve.** `kursy_…csv` (*Ciągnik*), la línea de la factura («nr rej.»), la casilla 16 del CMR y las paradas GPS del camión real.

**Respuesta correcta.** 
- `KR-2608-0691` (orden `ZL/26/08/0727`): TMS PO 4VY43; CMR y GPS PO 2CF96 — `Escaneos - CMR POD/Koperty kierowców/2026-09/SKAN_20260916_174845.pdf`
- `KR-2608-0382` (orden `ZL/26/08/0393`): TMS PO 3TC41; CMR y GPS PO 3GX48 — `Escaneos - CMR POD/Koperty kierowców/2026-09/koperta KIE-180 PO3GX48 03.09.pdf`

**Lectura ingenua.** Atribuir el combustible, los peajes y los tiempos del viaje al camión equivocado.

