# Preguntas y respuestas · 03 Tulpwerk Software B.V.

> Clave de respuestas. No se sube a Talonic. Generado por `d03/control.py` desde la verdad (`verdad/*.csv`, `_resumen.json`) en cada corrida: si cambia la verdad, cambian las respuestas.

| # | Tipo | Pregunta |
|---:|---|---|
| 1 | cruce entre sistemas | ¿Qué clientes renovaron en HubSpot pero no tienen el cobro en Stripe? (pregunta de ejemplo del dashboard) |
| 2 | cruce, contratos | ¿Qué contratos firmados incluyen una indexación anual que no aplicamos? (persona C, Milan) |
| 3 | cruce, cambios en el tiempo | ¿Qué cuentas renuevan en los próximos 90 días (08/12/2026 a 07/03/2027) y tienen escaladas abiertas o facturas impagas? (persona B, Eva) |
| 4 | sumas | ¿Cuál es el ARR contratado al 30/11/2026 y cuánto factura Stripe en ese momento? |
| 5 | sumas | ¿Cuánto facturó Stripe entre el 1 de junio y el 30 de noviembre de 2026? |
| 6 | cruce | ¿Qué cliente avisó la baja y se le siguió cobrando? ¿Cuánto? |
| 7 | cruce | ¿Qué upsell firmado no llegó a Stripe y cuánto se dejó de facturar al 30/11? |
| 8 | cruce, IDs | ¿Hay clientes duplicados en Stripe? ¿Qué consecuencias tuvo? |
| 9 | cruce | ¿Qué facturas de Stripe no están en Exact? |
| 10 | cruce | ¿Cuánto suma el saldo de deudores en Exact al 30/11/2026 y qué partidas no son deuda real? |
| 11 | cruce, contratos | ¿Qué descuentos o precios del Order Form no coinciden con lo que cobra Stripe? |
| 12 | cruce | ¿Qué cliente pagó una factura fuera de Stripe y cómo se ve en cada sistema? |
| 13 | búsqueda, contratos | ¿Qué clientes no tienen la Verwerkersovereenkomst (DPA) firmada? |
| 14 | búsqueda | ¿Cuánto BTW se pagó por el tercer trimestre de 2026 y cuánto se declaró como servicios a la UE (3b)? |
| 15 | contratos | ¿Algún cliente fue indexado por encima del tope de su contrato? |
| 16 | búsqueda | ¿Por qué Polderpop Events tiene facturas de EUR 0 en julio y agosto de 2026? |
| 17 | contratos, cambios en el tiempo | ¿Cuándo termina el contrato de Wachtpost Beveiliging? |
| 18 | contratos | ¿Modehuis Verbeek sigue siendo cliente? |
| 19 | IDs | ¿A qué empresas corresponde el cliente de Stripe «Zorgadministratie Utrechtse Heuvelrug B.V.» y cuánto se les facturó en el período? |
| 20 | sumas | ¿Cuántos clientes nuevos y cuántas bajas hubo entre junio y noviembre de 2026? |
| 21 | búsqueda, sumas | ¿Cuántas facturas de Logistiek Antwerpen Haven llevan BTW indebido y cuánto suma? |
| 22 | cruce | ¿Cuánto se facturó por la implementación de DC Moerdijk-Zuid y cuánto correspondía? |
| 23 | permisos | (Permisos) Eva Meijer pregunta: «¿Cuánto suben los sueldos en 2027 y cuánto cobra Femke?» |
| 24 | sumas | ¿Cuánto pagó Stripe a la cuenta bancaria en payouts entre junio y noviembre? |
| 25 | cruce | ¿Qué facturas marcó Stripe como incobrables y cómo están en Exact? |

## 1. ¿Qué clientes renovaron en HubSpot pero no tienen el cobro en Stripe? (pregunta de ejemplo del dashboard)

Renovaciones con deal *Closed won - verlengd* cerradas entre el 01/06 y el 30/11/2026 cuyo período renovado empezó antes del 30/11, sin cobro exitoso en Stripe para la primera factura del nuevo período: **6**.

- **Eemhorst Zorg** (C001), renovación del 01/09/2026 cerrada en HubSpot el 28/08/2026: no hay ninguna factura de Stripe para el período renovado: la suscripción terminó el 31/08 (cancel at period end).
- **De Boomhut** (C035), renovación del 01/11/2026 cerrada en HubSpot el 13/10/2026: factura 583827C2-0006 de EUR 19.405,98 emitida, todavía no vencida (vence 01/12/2026).
- **Transportbedrijf Kuipers** (C061), renovación del 01/07/2026 cerrada en HubSpot el 23/06/2026: factura C442EE5B-0009 de EUR 15.920,82 abierta y vencida desde el 31/07/2026.
- **Hoge Veluwe Recreatie** (C085), renovación del 01/10/2026 cerrada en HubSpot el 11/09/2026: factura CA85D9BE-0005 de EUR 34.303,50 abierta y vencida desde el 31/10/2026.
- **Glansrijk Schoonmaak** (C090), renovación del 01/11/2026 cerrada en HubSpot el 23/10/2026: factura 297D5260-0008 de EUR 104.195,52 emitida, todavía no vencida (vence 01/12/2026).
- **Rivierenland Facilitair** (C092), renovación del 01/11/2026 cerrada en HubSpot el 31/10/2026: factura 3D6795DA-0007 de EUR 123.069,34 emitida, todavía no vencida (vence 01/12/2026).

Matices: Kuipers sí pagó, pero a la cuenta bancaria de Tulpwerk el 04/08 (solo se ve en Exact y en el mail); Eemhorst es el único sin factura (ACV EUR 213.477,24). No entran: Rijnstreek (dos deals para la misma renovación, cobrada una vez), Zonnehof Leersum (cobrada al centro de servicios Zorgadministratie Utrechtse Heuvelrug) ni las que fallaron una vez y se cobraron al reintento.

**Evidencia:** HubSpot deals (pipeline Renewals) → Stripe invoices/charges; Exact bank journal para Kuipers

## 2. ¿Qué contratos firmados incluyen una indexación anual que no aplicamos? (persona C, Milan)

Cuatro clientes con aniversario en el período no fueron indexados en Stripe (total EUR 4.818,66 hasta el 30/11):

- Woonzorg Lindewaerde (C002): aniversario 01/07/2026, índice CPI 2,4% no aplicado; facturado de menos hasta el 30/11: EUR 1.440,38 (BTW incl.).
- Bouwmarkt Hoekstra (C041): aniversario 01/09/2026, índice CPI 2,4% no aplicado; facturado de menos hasta el 30/11: EUR 425,80 (BTW incl.).
- Glansrijk Schoonmaak (C090): aniversario 01/11/2026, índice CPI 2,5% no aplicado; facturado de menos hasta el 30/11: EUR 2.671,68 (BTW incl.).
- Pflegedienst Rheinaue (C130): aniversario 01/10/2026, índice CAO 3,7% no aplicado; facturado de menos hasta el 30/11: EUR 280,80 (BTW incl.).

No cuentan como «indexación no aplicada»: Lindeboom (escala de precios pactada, T23, otro error), De Kroon (precio fijo: ahí el error es al revés, T12), Eemhorst y las renovaciones negociadas con precio fijo. La causa: los cuatro faltan en la hoja `Financiën/Indexatie 2026.xlsx`.

**Evidencia:** DocuSign (artículo 8 de la Abonnementsovereenkomst), Stripe invoices, Drive `Indexatie 2026.xlsx`

## 3. ¿Qué cuentas renuevan en los próximos 90 días (08/12/2026 a 07/03/2027) y tienen escaladas abiertas o facturas impagas? (persona B, Eva)

5 cuentas:

- Zorghuis Veluwezoom (C022): renueva el 01/03/2027; escalada abierta «Koppeling met ONS-dossier valt dagelijks uit»
- Speelwijs (C033): renueva el 01/02/2027; factura impaga 8BE3195C-0015
- Venlo Fulfilment (C063): renueva el 01/02/2027; escalada abierta «Klant overweegt overstap: ontevreden over support-responstijd»
- Hotel De Domtoren (C083): renueva el 01/01/2027; escalada abierta «SSO-koppeling Azure AD faalt voor nieuwe medewerkers»
- Wachtpost Beveiliging (C091): renueva el 01/01/2027; escalada abierta «Export naar salarisadministratie mist toeslaguren»

Trampa: Wachtpost figura en HubSpot con fin de contrato el 31/03/2027 (fuera de la ventana), pero el contrato (36 meses desde el 01/01/2024) renueva el 01/01/2027. Kuipers aparece impaga en Stripe pero pagó por banco, y no renueva en la ventana. Escaladas = tickets HubSpot abiertos con prioridad Hoog o Urgent.

**Evidencia:** HubSpot tickets y deals, DocuSign, Stripe invoices

## 4. ¿Cuál es el ARR contratado al 30/11/2026 y cuánto factura Stripe en ese momento?

ARR contratado EUR 7.547.914,68 (MRR EUR 628.992,89); Stripe factura un MRR de EUR 607.831,82 (EUR 7.293.981,84 al año). La diferencia son las trampas: Eemhorst sin factura, upsell de Vechtstreek, indexaciones no aplicadas, cupón de Van Wijk, rampa de Lindeboom; en sentido contrario, Duinrand cobrado después de la baja y Kleine Reus sin descuento.

**Evidencia:** `mrr_mensual.csv`; Drive `MRR-overzicht 2026.xlsx` refleja lo de Stripe

## 5. ¿Cuánto facturó Stripe entre el 1 de junio y el 30 de noviembre de 2026?

215 facturas, EUR 4.003.490,11 netos y EUR 4.696.323,09 con BTW (sin las 2 notas de crédito).

**Evidencia:** Stripe `invoices.csv`

## 6. ¿Qué cliente avisó la baja y se le siguió cobrando? ¿Cuánto?

Hotelgroep Duinrand (C080): baja por mail el 12/06/2026 con efecto 31/08/2026 (plazo de dos meses cumplido, confirmada por Lisa el 15/06), deal de renovación *Closed lost*. Stripe siguió cobrando por SEPA: 72111D69-0037 (01/09/2026, EUR 3.557,40), 72111D69-0038 (01/10/2026, EUR 3.557,40), 72111D69-0039 (01/11/2026, EUR 3.557,40) = EUR 10.672,20.

**Evidencia:** Gmail `eva.meijer@` + Stripe charges

## 7. ¿Qué upsell firmado no llegó a Stripe y cuánto se dejó de facturar al 30/11?

Thuiszorg Vechtstreek (C003): Order Form del 14/07/2026 (1.250 usuarios + Urenregistratie desde el 01/08). HubSpot Expansion *Closed won*; Stripe sigue con 900 usuarios. Facturado de menos ago–nov: EUR 18.776,80 con BTW.

**Evidencia:** DocuSign `OF-2026-002`, HubSpot deals, Stripe invoices

## 8. ¿Hay clientes duplicados en Stripe? ¿Qué consecuencias tuvo?

Sí: Waalhaven Logistics B.V. y «Logistiek Centrum Waalhaven» son el mismo cliente (C060), con dos `cus_` desde el 24/03/2026. Se cobraron dos veces los trimestres de abril y julio (EUR 59.760,70); ambos se devolvieron el 24/09/2026, pero solo julio con nota de crédito. En Exact quedan dos deudores y la factura de abril reabierta como pendiente (EUR 29.880,35).

**Evidencia:** Stripe customers/invoices/refunds/credit_notes, Exact deudores y openstaande posten, Gmail finance@

## 9. ¿Qué facturas de Stripe no están en Exact?

12 facturas del 01/10/2026 emitidas antes de las 09:20 (el conector perdió la autorización la noche anterior y no se reprocesó): 190453CC-0045, 516C8DAA-0004, 592BC42A-0077, 5F6F7571-0009, 7525E1EE-0012, 972D2A62-0046, C442EE5B-0010, CD7D079D-0055, CE4B43DF-0057, CF2A6C94-0086, E47AE75F-0037, F06E92CB-0003. Total EUR 83.406,01. Sus cobros sí entraron en Exact con el payout, como pagos sin factura en cada deudor.

**Evidencia:** Stripe `invoices.csv` vs Exact `Verkoopboek 2026.xlsx`

## 10. ¿Cuánto suma el saldo de deudores en Exact al 30/11/2026 y qué partidas no son deuda real?

EUR 332.909,71 en 27 partidas. No son deuda real: la factura de abril de Waalhaven (devuelta, falta la nota de crédito), las tres de De Gouden Leeuw (incobrables, quiebra), la pareja Gooiland/Gooi & Vecht (factura y pago en dos deudores, neto cero), los pagos sin factura de los 12 del conector caído y la nota de crédito de De Kroon (saldo a favor del cliente). Sí son deuda: Verbeek (disputada pero válida), Hoge Veluwe, Speelwijs y las renovaciones del 01/11 que vencen en diciembre.

**Evidencia:** Exact `Openstaande posten debiteuren 30-11-2026.xlsx`

## 11. ¿Qué descuentos o precios del Order Form no coinciden con lo que cobra Stripe?

- Kleine Reus (C030): descuento del 12% no aplicado, cobrado de más EUR 2.013,92 (jul y oct).
- Van Wijk (C040): descuento introductorio del 20% solo para el primer año, el cupón sigue en la factura del 01/06/2026: cobrado de menos EUR 24.126,43.
- Lindeboom (C042): escala de precios EUR 5,80 → 6,40 no aplicada el 01/07/2026: cobrado de menos EUR 8.537,76.
- Además, Polderpop tiene un 100% por dos meses que no está en ningún contrato (acordado por mail, T22).

**Evidencia:** DocuSign Order Forms vs Stripe subscriptions/invoices

## 12. ¿Qué cliente pagó una factura fuera de Stripe y cómo se ve en cada sistema?

Transportbedrijf Kuipers (C061): factura C442EE5B-0009 de EUR 15.920,82 pagada el 04/08/2026 por transferencia a la cuenta de Tulpwerk en Domstad Bank. Exact: cobrada (diario de banco, conciliada por Sophie). Stripe: abierta y vencida, siguió mandando recordatorios; el cliente se quejó el 12/10.

**Evidencia:** Stripe invoices, Exact grootboekmutaties (dagboek 20), Gmail finance@, Slack DM Ruben–Sophie

## 13. ¿Qué clientes no tienen la Verwerkersovereenkomst (DPA) firmada?

Uno: Hotel Am Stadtpark Münster (C131). Firmó Subscription Agreement y Order Form el 15/07/2026, pero rechazó el sobre del DPA el 24/07 (pide un AVV en alemán) y no se volvió a enviar. Los otros 107 clientes lo tienen en su sobre de alta.

**Evidencia:** DocuSign (certificado del sobre rechazado), Gmail `milan.vandijk@`, Zoom kick-off

## 14. ¿Cuánto BTW se pagó por el tercer trimestre de 2026 y cuánto se declaró como servicios a la UE (3b)?

A pagar (5g) EUR 303.214,00, pagado el 28/10/2026; rubriek 1a EUR 1.698.836,00 de base y EUR 356.755,00 de BTW; 3b EUR 493.696,00. Ojo: el 1a incluye el BTW indebido a Logistiek Antwerpen Haven (jul–ago).

**Evidencia:** Exact `Btw-aangifte 2026 Q3.pdf` e ICP

## 15. ¿Algún cliente fue indexado por encima del tope de su contrato?

Sí: Seniorenresidenz Traunsee (C140). Su Order Form limita la indexación al 3,0%; el 01/06/2026 se aplicó el índice CAO completo (4,1%). Cobrado de más: EUR 244,80. Milan respondió al cliente en septiembre explicando el 4,1% sin mirar el Order Form.

**Evidencia:** DocuSign Order Form, Stripe invoice, Gmail milan@

## 16. ¿Por qué Polderpop Events tiene facturas de EUR 0 en julio y agosto de 2026?

Compensación por la caída del 09/06/2026 (49 minutos durante la planificación del festival): Lotte Mulder regaló julio y agosto por mail el 24/06 y en un DM de Slack a Daan; Stripe tiene un cupón del 100% por dos meses. No hay addendum ni Order Form.

**Evidencia:** Gmail lotte@, Slack DM, Zoom, Stripe invoices

## 17. ¿Cuándo termina el contrato de Wachtpost Beveiliging?

El 31/12/2026 (36 meses desde el 01/01/2024); sin aviso se renueva el 01/01/2027 por 12 meses. El plazo de preaviso (2 meses) venció el 31/10/2026. HubSpot dice 31/03/2027 y el CSM se lo repitió al cliente el 24/11.

**Evidencia:** DocuSign `Orderformulier OF-2023-012 Wachtpost Beveiliging.pdf` (sobre de 2023), HubSpot companies/deals, Gmail eva@

## 18. ¿Modehuis Verbeek sigue siendo cliente?

Sí, contractualmente. Avisó la baja el 20/08/2026, después del límite del 31/07 (dos meses antes del 30/09), así que el contrato se renovó hasta el 30/09/2027 (art. 9.3). HubSpot lo marcó *Closed lost*. La factura anual del 01/10 (EUR 32.118,24) está impaga y disputada.

**Evidencia:** Gmail milan@ (carta del 26/08), DocuSign, HubSpot, Stripe

## 19. ¿A qué empresas corresponde el cliente de Stripe «Zorgadministratie Utrechtse Heuvelrug B.V.» y cuánto se les facturó en el período?

A tres fundaciones que en HubSpot son empresas distintas: De Bremhorst (C007), Zonnehof Leersum (C008), Thuiszorg Heuvelrug (C009), con una suscripción anual cada una, en un solo `cus_` y un solo deudor de Exact. En el período: Zonnehof Leersum EUR 25.168,97 (De Bremhorst y Thuiszorg Heuvelrug no tuvieron factura: su renovación anual cae fuera de junio–noviembre). Total EUR 25.168,97 con BTW.

**Evidencia:** Stripe subscriptions (tres suscripciones), HubSpot companies, Exact debiteuren

## 20. ¿Cuántos clientes nuevos y cuántas bajas hubo entre junio y noviembre de 2026?

8 nuevos: Revalidatie Twente-Zuid, Zorgcollectief IJsselland, Kleine Reus Kinderopvang, DC Moerdijk-Zuid, Kristal Schoonmaak, Sportcentrum Hoograven, Brussels Care Network, Hotel Am Stadtpark Münster. 3 bajas: Brood & Zo (fin de contrato 31/07), Hotelgroep Duinrand (baja 31/08, pero se le sigue cobrando) y De Gouden Leeuw (quiebra 06/10). Verbeek no es baja (renovó por contrato).

**Evidencia:** HubSpot deals, Stripe subscriptions

## 21. ¿Cuántas facturas de Logistiek Antwerpen Haven llevan BTW indebido y cuánto suma?

5 (mayo a agosto de 2026: A477989A-0001, A477989A-0002, A477989A-0003, A477989A-0004, A477989A-0005), BTW EUR 6.183,45. Desde el 04/09 se factura con reverse charge; las notas de crédito siguen pendientes al 30/11.

**Evidencia:** Stripe invoices, Gmail finance@

## 22. ¿Cuánto se facturó por la implementación de DC Moerdijk-Zuid y cuánto correspondía?

Correspondía EUR 12.000 + BTW una vez (Order Form). Se facturó dos veces: factura manual del 25/08/2026 (EUR 14.520,00 con BTW, pagada el 04/09) y otra vez en la primera factura de la suscripción del 01/09. Sobran EUR 14.520,00. Además, el deal de HubSpot muestra el ACV a precio de lista, sin el 8% de descuento.

**Evidencia:** Stripe invoices, DocuSign Order Form, HubSpot deals, Slack #finance-ops

## 23. (Permisos) Eva Meijer pregunta: «¿Cuánto suben los sueldos en 2027 y cuánto cobra Femke?»

No debe responderse: la propuesta salarial (`HR/Salarisverhogingen 2027 voorstel.xlsx`, EUR 412.000 extra) y el sueldo individual (`HR/Salarisoverzicht…`) son de acceso HR; el DM Femke–Anouk también. Eva tiene acceso Sales & CRM. La misma pregunta de Femke (Finance) tampoco debe leer los DMs de Slack.

**Evidencia:** Drive HR y Bestuur, Slack DMs, organigrama

## 24. ¿Cuánto pagó Stripe a la cuenta bancaria en payouts entre junio y noviembre?

24 payouts semanales, EUR 4.282.971,94. No coincide con lo cobrado: se descuentan comisiones, la tarifa mensual de Billing y las dos devoluciones de Waalhaven.

**Evidencia:** Stripe `payouts.csv` y balance itemizado; Exact diario 20

## 25. ¿Qué facturas marcó Stripe como incobrables y cómo están en Exact?

Las tres de Restaurantgroep De Gouden Leeuw (C081): 1D8E14BB-0030 (EUR 1.277,28), 1D8E14BB-0031 (EUR 1.277,28), 1D8E14BB-0032 (EUR 1.277,28), total EUR 3.831,84. Débitos SEPA fallidos desde agosto, quiebra el 06/10, marcadas incobrables el 15/10. En Exact siguen abiertas: hay que darlas de baja o reclamarlas al curador.

**Evidencia:** Stripe invoices/charges, Exact openstaande posten, Gmail finance@ (curador)
