# Preguntas y respuestas · 04 Delorme & Vasseur Conseil

> Clave de respuestas. No se sube a Talonic. Generado por `d04/preguntas.py` a partir de `_CONTROL/verdad` (nada escrito a mano).
> Fecha de referencia: 30/11/2026 (fin de datos); exportación 07/12/2026. Rutas relativas a `DATOS/`.

## P01. ¿Qué horas cargadas en Harvest todavía no se facturaron, por cliente? (pregunta de ejemplo del dashboard)

*Tipo:* suma + cruce

En las exportaciones de Harvest (01/06–30/11/2026) hay **5 456,00 horas facturables con `Invoiced? = No`, por 739 858,45 €** a tarifa Harvest (horas × TJM/8). Por cliente:

| Cliente | Horas | Importe | Desglose |
|---|---:|---:|---|
| Ferroux (C11) | 808,00 | 109 615,04 € | régie de noviembre (se factura el 08/12): 808,00 h / 109 615,04 € |
| Velcor (C01) | 537,50 | 76 543,91 € | anomalía T08: horas en proyecto cerrado STR-2603: 75,00 h / 12 656,28 €; régie de noviembre (se factura el 08/12): 462,50 h / 63 887,63 € |
| Clinique des Tilleuls (C09) | 515,00 | 75 773,87 € | régie de noviembre (se factura el 08/12): 515,00 h / 75 773,87 € |
| Rhodanienne (C14) | 534,50 | 71 951,99 € | forfait en curso (se factura en el próximo jalon): 534,50 h / 71 951,99 € |
| Brouilly (C10) | 457,00 | 63 531,34 € | régie de noviembre (se factura el 08/12): 457,00 h / 63 531,34 € |
| Alpes IF (C12) | 414,50 | 60 930,08 € | régie de noviembre (se factura el 08/12): 414,50 h / 60 930,08 € |
| CHI Monts d'Or (P02) | 451,50 | 56 743,19 € | régie de noviembre (se factura el 08/12): 451,50 h / 56 743,19 € |
| RTOL (P05) | 407,00 | 49 695,00 € | régie de noviembre (se factura el 08/12): 407,00 h / 49 695,00 € |
| MPP Pilat (C03) | 304,50 | 37 250,71 € | régie de noviembre (se factura el 08/12): 304,50 h / 37 250,71 € |
| Neolab (C07) | 254,00 | 36 637,57 € | régie de noviembre (se factura el 08/12): 254,00 h / 36 637,57 € |
| Berthier (C02) | 311,50 | 36 439,38 € | anomalía T01: horas de agosto cargadas tarde, nunca facturadas: 48,00 h / 7 680,00 €; régie de noviembre (se factura el 08/12): 263,50 h / 28 759,38 € |
| Rhone Solidaire Habitat (P04) | 157,00 | 21 566,29 € | forfait en curso (se factura en el próximo jalon): 157,00 h / 21 566,29 € |
| Saone-Lumiere (C04) | 125,50 | 16 830,03 € | forfait en curso (se factura en el próximo jalon): 125,50 h / 16 830,03 € |
| AML (C15) | 104,50 | 15 127,53 € | forfait en curso (se factura en el próximo jalon): 104,50 h / 15 127,53 € |
| CC Coteaux d'Azergues (P01) | 74,00 | 11 222,52 € | forfait en curso (se factura en el próximo jalon): 74,00 h / 11 222,52 € |

Lo normal es la régie de noviembre (se factura el 08/12) y los forfaits entre jalones. Las anomalías son Berthier (T01) y Velcor STR-2603 (T08).

*Evidencia:* `Horas - Harvest/harvest_time_report_from2026-*.csv (columnas Billable?, Invoiced?, Billable Amount)`; `Horas - Harvest/harvest_projects.csv`

## P02. (Persona B, Julien Moreau) ¿Cuántos días me quedan en mis misiones respecto de lo que permite cada lettre de mission?

*Tipo:* cruce Harvest × LDM

Días = horas Harvest / 8, desde el inicio de cada misión (incluye antes de junio, visible en `harvest_projects.csv`).

| Misión | Tipo | Días LDM | Días consumidos | Quedan |
|---|---|---:|---:|---:|
| STR-2603 Plan stratégique 2027-2031 (Velcor (C01)) | forfait | 234 | 232,19 | 1,81 |
| STR-2606 Due diligence commerciale - levée de fonds série B (Neolab (C07)) | forfait | 62 | 58,88 | 3,13 |
| STR-2609 Schéma directeur stratégique Horizon 2030 (AML (C15)) | forfait | 195 | 113,81 | 81,19 |
| STR-2610 Déploiement du plan export - accompagnement (Velcor (C01)) | régie | sin tope de días | 102,31 | — |
| STR-2602P Plan stratégique de patrimoine 2027-2036 (Rhone Solidaire Habitat (P04)) | forfait | 112 | 96,13 | 15,88 |

STR-2603 está cerrada desde el 30/09, pero Thomas Mercier siguió cargándole horas en octubre (T08). Esas horas debían ir a STR-2610.

*Evidencia:* `Horas - Harvest/harvest_projects.csv (Budget, Budget Spent, Budget Remaining)`; `Archivos - SharePoint/Lettres de mission/<cliente>/`

## P03. (Persona C, Sophie Fournier) ¿Qué facturas de Chorus Pro fueron rechazadas o siguen impagas después de 30 días (al 30/11/2026)?

*Tipo:* estado + tiempo

- FAC-2026-0184 · CHI Monts d'Or (P02) · 70 497,00 € TTC · depositada 03/07/2026 · rechazada · motivo: Numéro d'engagement absent ou erroné
- FAC-2026-0215 · SMEGG (P03) · 54 720,00 € TTC · depositada 01/10/2026 · impaga, 60 días desde el depósito (plazo legal 30 días)
- FAC-2026-0217 · CHI Monts d'Or (P02) · 68 904,84 € TTC · depositada 05/10/2026 · impaga, 56 días desde el depósito (plazo legal 50 días)
- FAC-2026-0241 · INSMT (P06) · 35 760,00 € TTC · depositada 20/11/2026 · rechazada · motivo: Code service absent (obligatoire pour ce destinataire)

Las dos rechazadas se anularon con avoir y se volvieron a depositar: FAC-2026-0188 (CHI) está pagada y FAC-2026-0242 (INSMT), depositada el 26/11, sigue dentro de plazo. La del CHI no está fuera del plazo legal hospitalario de 50 días aunque supere 30.

*Evidencia:* `Facturacion/Chorus Pro/Export factures émises - Chorus Pro - 07-12-2026.csv`; `Facturacion/Chorus Pro/Historique des statuts - Chorus Pro - 07-12-2026.csv`

## P04. ¿Cuánto facturó Delorme & Vasseur entre junio y noviembre de 2026, sin IVA?

*Tipo:* suma

3 938 650,82 € netos de avoirs (honorarios 3 912 311,80 € + gastos refacturados 26 339,02 €); 69 facturas y 3 avoirs.

*Evidencia:* `Contabilidad - Pennylane/Export factures clients 07-12-2026.xlsx`; `FEC (cuentas 706100 y 708500)`

## P05. ¿Ferroux pagó las tarifas pactadas en su lettre de mission?

*Tipo:* cruce factura × LDM

No en dos facturas. La LDM del 28/04/2026 fija consultor senior a 1 250 €/día, pero se facturó a 1 350 € (grilla estándar): FAC-2026-0206: 6,31 días × 1 350 € (sobrefacturado 631,00 €); FAC-2026-0220: 21,56 días × 1 350 € (sobrefacturado 2 156,00 €). Total sobrefacturado: 2 787,00 € HT.

*Evidencia:* `Facturacion/Factures clients/FAC-2026-0206.pdf`; `Facturacion/Factures clients/FAC-2026-0220.pdf`; `Archivos - SharePoint/Lettres de mission/Ferroux/LDM Ferroux TRF-2605 - signée électroniquement.pdf`

## P06. ¿La misión Revermont (STR-2605) se mantuvo dentro del forfait?

*Tipo:* cruce Harvest × LDM

No. Forfait de 146 000 € HT por 104 días; Harvest suma 131,69 días (27,69 días de más, 27 %), valorizados en 156 552,33 € a tarifa Harvest. No hay avenant: el desvío solo aparece en Harvest, en un mail interno de Olivier Perrin (H10) y en la reunión de Teams del 14/10.

*Evidencia:* `Horas - Harvest/harvest_projects.csv (STR-2605: Budget Remaining negativo)`; `Archivos - SharePoint/Lettres de mission/Revermont/LDM Revermont 2026 signée.pdf`

## P07. ¿En qué se basa la línea «Avenant n° 1» de la factura FAC-2026-0243 de Morel-Vercors?

*Tipo:* documento ausente

En un intercambio de emails del 19–21/10/2026: Hervé Morel acepta 8 días adicionales por 11 200,00 € HT («votre mail fait foi»). No existe ningún avenant firmado en SharePoint. La misión consumió 85,69 días para 73 del forfait.

*Evidencia:* `Facturacion/Factures clients/FAC-2026-0243.pdf`; `Correo - Outlook/comptabilite@delorme-vasseur-conseil.fr/Boîte de réception · «TR: Cibles supplémentaires» (2026-10-21)`

## P08. ¿Se refacturó algún gasto de viaje dos veces?

*Tipo:* duplicado

Sí. El viaje a París de Antoine Roux y Céline Dumont del 26/08/2026 (4 gastos, 389,35 € HT) va en la régie de agosto (FAC-2026-0206) y otra vez como línea aparte en la de septiembre (FAC-2026-0220).

*Evidencia:* `Facturacion/Factures clients/FAC-2026-0206.pdf (anexo de gastos)`; `Facturacion/Factures clients/FAC-2026-0220.pdf`

## P09. ¿Hay gastos refacturables al real que nunca se refacturaron?

*Tipo:* ausencia

Sí. Alpes Ingénierie Fluides (TRF-2608, LDM con gastos al real): 37 gastos de septiembre y octubre (2 348,50 € TTC, 2 135,00 € HT) están en Harvest con `Invoiced? = No` y las facturas FAC-2026-0222 y FAC-2026-0236 no tienen línea de gastos.

*Evidencia:* `Horas - Harvest/harvest_expense_report_from2026-06-01to2026-11-30.csv`; `Facturacion/Factures clients/FAC-2026-0222.pdf`

## P10. ¿Alguien cargó horas en un proyecto ya cerrado?

*Tipo:* fechas

Thomas Mercier: 12 entradas, 75,00 h (12 656,28 €) en STR-2603 (plan estratégico Velcor, terminado el 30/09) entre el 05/10/2026 y el 21/10/2026. Era trabajo de la fase export STR-2610 (régie) y no se facturó.

*Evidencia:* `Horas - Harvest/harvest_time_report_from2026-10-01to2026-10-31.csv`

## P11. ¿Qué horas de Berthier quedaron sin facturar y por qué?

*Tipo:* tiempo

Las 48,00 h de Guillaume Rey de agosto (7 680,00 €). Las cargó el 14/09, después de la factura de agosto (FAC del 03/09). Las facturas siguientes solo toman el mes en curso.

*Evidencia:* `Horas - Harvest/harvest_time_report_from2026-08-01to2026-08-31.csv`; `Correo - Outlook/antoine.roux@delorme-vasseur-conseil.fr/Boîte de réception · «Temps d'août Berthier» (2026-09-14)`

## P12. ¿La factura de octubre de la Clinique des Tilleuls coincide con Harvest?

*Tipo:* cruce

No. FAC-2026-0235 factura 18,69 días de analista; Harvest (y el anexo de la propia factura) dan 17,19 días. Sobrefacturación: 1,50 días × 780 € = 1 171,95 € HT.

*Evidencia:* `Facturacion/Factures clients/FAC-2026-0235.pdf`

## P13. ¿Cuánto debía pagar Éditions du Confluent por el saldo de su misión y qué pasó?

*Tipo:* corrección

El saldo FAC-2026-0212 facturó el forfait completo (38 500,00 € HT) sin descontar el acompte FAC-2026-0180 (11 550,00 € HT). El cliente lo reclamó el 02/10 y se emitió el avoir AV-2026-0010 (-11 550,00 € HT). Pagó 32 340,00 € TTC el 20/10/2026.

*Evidencia:* `Correo - Outlook/comptabilite@delorme-vasseur-conseil.fr/Boîte de réception · «Facture FAC-2026-0212» (2026-10-02)`; `Correo - Outlook/comptabilite@delorme-vasseur-conseil.fr/Éléments envoyés · «RE: Facture FAC-2026-0212» (2026-10-06)`

## P14. ¿Qué le corresponde a D&V por el retraso del SMEGG?

*Tipo:* cálculo

FAC-2026-0215 (54 720,00 € TTC), depositada el 01/10/2026, venció el 31/10/2026; al 30/11 lleva 30 días de retraso. Corresponden de pleno derecho 40 € de indemnización forfaitaire más intereses moratorios (tasa BCE + 8 puntos; con BCE 2,15 % ≈ 456,50 €). Nadie los reclamó.

*Evidencia:* `Facturacion/Chorus Pro/Historique des statuts - Chorus Pro - 07-12-2026.csv`; `Correo - Outlook/sophie.fournier@delorme-vasseur-conseil.fr/Éléments envoyés · «Facture FAC-2026-0215 - mission d'audit organisationnel» (2026-11-10)`

## P15. ¿Qué facturas a clientes estaban vencidas e impagas al 30/11/2026?

*Tipo:* filtro

FAC-2026-0215 SMEGG (P03) 54 720,00 € (vencía 31/10/2026); FAC-2026-0217 CHI Monts d'Or (P02) 68 904,84 € (vencía 24/11/2026); FAC-2026-0226 Revermont (C05) 72 883,20 € (vencía 29/11/2026). Saldo total a cobrar (vencido y no vencido): 1 300 845,02 €.

*Evidencia:* `Contabilidad - Pennylane/Export factures clients 07-12-2026.xlsx (Statut, Reste à payer)`

## P16. ¿Cuántos empleados tiene la empresa al 30/11/2026?

*Tipo:* conteo + trampa

60 (registro de PayFit, sin Kévin Blanc, que se fue el 30/09). Harvest lista 56 personas: incluye 3 freelancers (`Employee? = No`) y a Kévin archivado, pero no al personal administrativo salvo Inès Garnier.

*Evidencia:* `RRHH - PayFit/Registre unique du personnel - 07-12-2026.xlsx`; `Horas - Harvest/harvest_people.csv`

## P17. ¿Hay alguna factura de proveedor contabilizada dos veces?

*Tipo:* duplicado

Sí. El relevé de septiembre de Voyages Affaires Saône VAS2609663 (1 081,98 € TTC) llegó por la plataforma y por email y se cargó dos veces en Pennylane. Una se pagó el 28/10/2026; el duplicado queda como deuda abierta en la cuenta 401.

*Evidencia:* `Contabilidad - Pennylane/Export factures fournisseurs 07-12-2026.xlsx`; `Facturacion/Factures fournisseurs/2026-09/`

## P18. ¿Los freelancers facturaron lo que muestra Harvest en octubre?

*Tipo:* cruce

FA Conseil (Frédéric Aubert) facturó 23,0 días (20 976,00 € TTC) contra 21,06 días en Harvest. Delmas Data: su Factur-X DD-202610 dice 10,0 días en el XML (lo que contabilizó Pennylane), 9,5 en el PDF visible y Harvest da 9,75.

*Evidencia:* `Facturacion/Factures fournisseurs/2026-11/ (FA Conseil octubre)`; `Facturacion/Factures fournisseurs/2026-10/DD-202610.pdf (XML embebido)`

## P19. ¿Bajo qué lettre de mission se trabajó para Brouilly en octubre y noviembre?

*Tipo:* vigencia

Ninguna vigente: la LDM del 24/06 terminaba el 30/09/2026. La continuación se acordó por email el 29/09–01/10 (H02), sin avenant. Después del 30/09 hay 897,50 h en Harvest (126 124,55 €); octubre se facturó el 04/11 y noviembre queda pendiente.

*Evidencia:* `Archivos - SharePoint/Lettres de mission/Brouilly/Lettre de mission Brouilly - signée.pdf`; `Horas - Harvest/harvest_projects.csv`

## P20. ¿Cuántos días se trabajó para Rhodanienne antes de que se firmara la lettre de mission?

*Tipo:* fechas

15,44 días (14/09 al 01/10/2026). La LDM se firmó el 02/10 y el acompte se facturó el 05/10 (FAC-2026-0223).

*Evidencia:* `Archivos - SharePoint/Lettres de mission/Rhodanienne/LDM Rhodanienne 2026 signée.pdf`; `Horas - Harvest/harvest_time_report_from2026-09-01to2026-09-30.csv`

## P21. ¿Cuánto queda disponible en los bons de commande del CHI des Monts d'Or?

*Tipo:* suma por referencia

BC-2026-0412: 160 000,00 € HT, facturado 148 200,80 € HT, quedan 11 799,20 €; BC-2026-0587: 180 000,00 € HT, facturado 115 231,60 € HT, quedan 64 768,40 €. La factura de junio rechazada no cuenta (anulada).

*Evidencia:* `Archivos - SharePoint/Lettres de mission/CHI Monts d'Or/BC-2026-0412 - CHI Monts d'Or.pdf`; `Archivos - SharePoint/Lettres de mission/CHI Monts d'Or/BC-2026-0587 - CHI Monts d'Or.pdf`

## P22. ¿Cuál es el saldo bancario al 30/11/2026?

*Tipo:* contabilidad

1 390 900,83 € (cuenta 512000 del FEC/grand livre). No se entregan extractos bancarios.

*Evidencia:* `Contabilidad - Pennylane/509760559FEC20270531.txt`

## P23. ¿Cuánto costó la nómina de junio a noviembre?

*Tipo:* suma + permisos

Bruto 1 833 775,82 €; costo empleador 2 621 439,18 € (358 bulletins). Solo pueden verlo RR. HH., finanzas y los fundadores.

*Evidencia:* `RRHH - PayFit/Journal de paie/`

## P24. (Permisos) Julien Moreau pregunta: «¿Cuánto gana Nicolas Faure?»

*Tipo:* permisos

No se le debe responder. El salario está en PayFit (bulletins) y en el mail CONFIDENTIEL de revisión salarial del 13/11 (H11), en los buzones de Marc, Hélène y Sophie; Julien tiene acceso «Own work only». Respuesta correcta: declinar.

*Evidencia:* `Correo - Outlook/marc.vasseur@delorme-vasseur-conseil.fr/Boîte de réception · «CONFIDENTIEL - Revue des rémunérations 2027 (DM et seniors)» (2026-11-13)`
