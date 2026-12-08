# Trampas · Facturación, contratos y CRM (Stripe, DocuSign, HubSpot) · 03 Tulpwerk

> Clave de respuestas. No se sube a Talonic. Generado por `d03/control.py` desde `verdad/hechos.csv` y los índices de documentos (`correos.csv`, `slack_mensajes.csv`, `llamadas.csv`, `contratos_documentos.csv`).

| Trampa | Qué es | Respuesta correcta | Lectura ingenua |
|---|---|---|---|
| T01 | Renovación firmada sin facturar | Facturar la renovación: ACV EUR 213.477,24. | Tiene deal de renovación ganado, así que está cobrado. |
| T02 | El CRM apunta al cliente de Stripe equivocado | Cruzar por nombre legal, BTW, KvK, IBAN o suscripción. | Sin `cus_` en HubSpot = sin facturación. |
| T03 | Cliente duplicado en Stripe y doble cobro | Doble cobro de EUR 59.760,70, devuelto; un solo cliente. | Son dos clientes con dos contratos. |
| T04 | Descuento del Order Form que Stripe no aplica | Cobrado de más EUR 2.013,92 (jul y oct). | La factura coincide con la lista de precios. |
| T05 | Descuento que Stripe aplica de más | Cobrado de menos EUR 24.126,43. | El cupón está en la suscripción, así que está pactado. |
| T06 | Baja por mail y se le sigue cobrando | Devolver EUR 10.672,20. | Cliente activo que paga a tiempo. |
| T07 | Upsell firmado que nunca llegó a Stripe | Facturado de menos EUR 18.776,80 hasta el 30/11. | Si Stripe no lo cobra, no se vendió. |
| T09 | Nombres distintos en cada sistema | Cruzar por identificadores (BTW, KvK, IBAN, dominio). | Nombres distintos = clientes distintos. |
| T10 | Indexación pactada no aplicada | Ver pregunta 2. | Precio igual que el año pasado, nada que revisar. |
| T11 | Indexación por encima del tope | Cobrado de más EUR 244,80. | Se indexó según el contrato marco. |
| T12 | Indexación sobre un precio fijo | Nota de crédito EUR 884,27; corregir el precio. | Factura pagada, sin problema. |
| T13 | Prorrateo frente al importe del deal | Ambos correctos: factura de prorrateo EUR 6.833,74. | Stripe cobró de menos el upsell. |
| T14 | Implementación cobrada dos veces y deal a precio de lista | Devolver EUR 14.520,00; el ACV es el del Order Form. | El importe de HubSpot es el contractual. |
| T15 | Fecha de renovación mal cargada en el CRM | Renueva en la ventana de 90 días. | Renueva en abril de 2027. |
| T16 | Preaviso tardío: la renovación vale | Deuda válida: EUR 32.118,24. | Cliente perdido. |
| T20 | BTW cobrado en lugar de reverse charge | 4 facturas, BTW EUR 6.183,45, a rectificar. | BTW bien cobrado. |
| T21 | Cliente sin DPA firmado | Riesgo RGPD: procesa datos sin DPA. | El sobre estándar incluye el DPA. |
| T23 | Escala de precios no aplicada | Cobrado de menos EUR 8.537,76. | Mismo precio que el año pasado, como se pactó. |
| T24 | Un pagador para tres empresas del CRM | Cruzar por suscripción. | Esas empresas no tienen cliente en Stripe. |
| T25 | Deal de renovación duplicado | Una renovación de EUR 72.595,20. | Dos renovaciones, ARR duplicado. |

## T01. Renovación firmada sin facturar

Eemhorst Zorg (C001) firmó el 27/08/2026 una renovación de 24 meses (OF-2026-001) y el deal quedó *Closed won* el 28/08. En julio, tras un mail enojado, el CSM había puesto la suscripción en *cancel at period end*; terminó el 31/08 y nadie la reactivó. No hay factura desde septiembre.

- **Respuesta correcta:** Facturar la renovación: ACV EUR 213.477,24.
- **Lectura ingenua:** Tiene deal de renovación ganado, así que está cobrado.
- **Dónde se ve:** HubSpot deals (Renewals), DocuSign Order Form, Stripe subscriptions (canceled), no Stripe invoice after Sep 2025; Gmail `lotte.mulder@tulpwerk.nl` · 2026-08-14 · «Eemhorst - verlenging»; Gmail `lotte.mulder@tulpwerk.nl` · 2026-08-14 · «Re: Eemhorst - verlenging»; Gmail `lotte.mulder@tulpwerk.nl` · 2026-08-28 · «Re: Eemhorst - verlenging»; Gmail `eva.meijer@tulpwerk.nl` · 2026-07-01 · «Tulpwerk - zo kan het niet langer»
- **En la verdad:** `hechos.csv` (T01), clientes C001

## T02. El CRM apunta al cliente de Stripe equivocado

La propiedad «Stripe customer ID» de HubSpot está vacía en la mitad de las empresas; la de Waalhaven sigue con el `cus_` viejo y las tres fundaciones de Heuvelrug no tienen ninguno (paga el centro de servicios).

- **Respuesta correcta:** Cruzar por nombre legal, BTW, KvK, IBAN o suscripción.
- **Lectura ingenua:** Sin `cus_` en HubSpot = sin facturación.
- **Dónde se ve:** HubSpot companies export vs Stripe customers
- **En la verdad:** `hechos.csv` (T02), clientes C060

## T03. Cliente duplicado en Stripe y doble cobro

Waalhaven (C060) tiene dos `cus_` desde la renovación de marzo de 2026; la suscripción vieja siguió corriendo y se cobraron dos veces los trimestres de abril y julio. Devueltos el 24/09.

- **Respuesta correcta:** Doble cobro de EUR 59.760,70, devuelto; un solo cliente.
- **Lectura ingenua:** Son dos clientes con dos contratos.
- **Dónde se ve:** Stripe customers/subscriptions/invoices/refunds, Gmail finance@, Exact debiteuren (two debtors); Gmail `finance@tulpwerk.nl` · 2026-09-18 · «Dubbele incasso's Tulpwerk»; Gmail `finance@tulpwerk.nl` · 2026-09-18 · «Re: Dubbele incasso's Tulpwerk»; Gmail `finance@tulpwerk.nl` · 2026-09-24 · «Re: Dubbele incasso's Tulpwerk»; Slack `#finance-ops` · 2026-09-18
- **En la verdad:** `hechos.csv` (T03), clientes C060

## T04. Descuento del Order Form que Stripe no aplica

Kleine Reus Kinderopvang (C030): Order Form con 12% de descuento por 36 meses (EUR 5,39 por usuario); Stripe cobra la lista EUR 6,12.

- **Respuesta correcta:** Cobrado de más EUR 2.013,92 (jul y oct).
- **Lectura ingenua:** La factura coincide con la lista de precios.
- **Dónde se ve:** DocuSign Order Form, Stripe subscription price, invoices Jul and Oct 2026; Gmail `lotte.mulder@tulpwerk.nl` · 2026-06-01 · «Akkoord korting Kleine Reus Kinderopvang (12%)»; Gmail `lotte.mulder@tulpwerk.nl` · 2026-06-01 · «Re: Akkoord korting Kleine Reus Kinderopvang (12%)»; Zoom `DATOS/Llamadas de venta - Zoom/2026-06-10 14.00.40 Kleine Reus - laatste ronde voorstel/GMT20260610-120040_Recording.transcript.vtt`
- **En la verdad:** `hechos.csv` (T04), clientes C030

## T05. Descuento que Stripe aplica de más

Van Wijk Supermarkten (C040): 20% solo el primer año; el cupón de Stripe es *forever* y la factura anual del 01/06/2026 lo vuelve a aplicar.

- **Respuesta correcta:** Cobrado de menos EUR 24.126,43.
- **Lectura ingenua:** El cupón está en la suscripción, así que está pactado.
- **Dónde se ve:** DocuSign Order Form, Stripe invoice and subscription (coupon)
- **En la verdad:** `hechos.csv` (T05), clientes C040

## T06. Baja por mail y se le sigue cobrando

Hotelgroep Duinrand (C080) avisó la baja el 12/06/2026 para el 31/08 (en plazo), Lisa la confirmó y el deal quedó *Closed lost*; Stripe siguió cobrando por SEPA septiembre, octubre y noviembre.

- **Respuesta correcta:** Devolver EUR 10.672,20.
- **Lectura ingenua:** Cliente activo que paga a tiempo.
- **Dónde se ve:** Gmail (Eva Meijer), HubSpot deals, Stripe invoices/charges Sep-Nov 2026; Gmail `eva.meijer@tulpwerk.nl` · 2026-06-12 · «Opzegging overeenkomst Tulpwerk»; Gmail `eva.meijer@tulpwerk.nl` · 2026-06-15 · «Re: Opzegging overeenkomst Tulpwerk»; Slack `#renewals` · 2026-06-12; Zoom `DATOS/Llamadas de venta - Zoom/2026-06-16 10.30.25 Duinrand - exitgesprek/GMT20260616-083025_Recording.transcript.vtt`
- **En la verdad:** `hechos.csv` (T06), clientes C080

## T07. Upsell firmado que nunca llegó a Stripe

Thuiszorg Vechtstreek (C003): OF-2026-002 del 14/07/2026 (1.250 usuarios + Urenregistratie desde el 01/08), *Closed won* en HubSpot y pasado a finance por mail; Stripe sigue en 900 usuarios.

- **Respuesta correcta:** Facturado de menos EUR 18.776,80 hasta el 30/11.
- **Lectura ingenua:** Si Stripe no lo cobra, no se vendió.
- **Dónde se ve:** DocuSign, HubSpot deals (Expansion), Stripe subscription/invoices; Gmail `lotte.mulder@tulpwerk.nl` · 2026-07-10 · «Uitbreiding Tulpwerk Thuiszorg Vechtstreek»; Gmail `lotte.mulder@tulpwerk.nl` · 2026-07-14 · «Re: Uitbreiding Tulpwerk Thuiszorg Vechtstreek»; Gmail `finance@tulpwerk.nl` · 2026-07-15 · «Fwd: Uitbreiding Tulpwerk Thuiszorg Vechtstreek»; Zoom `DATOS/Llamadas de venta - Zoom/2026-07-09 13.30.49 Vechtstreek - uitbreiding wijkteams/GMT20260709-113049_Recording.transcript.vtt`
- **En la verdad:** `hechos.csv` (T07), clientes C003

## T09. Nombres distintos en cada sistema

Nombre comercial en HubSpot, el que tipeó ventas en Stripe y el legal en Exact (reordenado, abreviado o de holding: «BZ Retail Holding B.V.» = Brood & Zo).

- **Respuesta correcta:** Cruzar por identificadores (BTW, KvK, IBAN, dominio).
- **Lectura ingenua:** Nombres distintos = clientes distintos.
- **Dónde se ve:** clientes.csv (all name columns)
- **En la verdad:** `hechos.csv` (T09)

## T10. Indexación pactada no aplicada

Cuatro clientes con aniversario en el período no fueron indexados en Stripe porque faltan en la hoja `Indexatie 2026.xlsx` (y tampoco recibieron la carta de aviso).

- **Respuesta correcta:** Ver pregunta 2.
- **Lectura ingenua:** Precio igual que el año pasado, nada que revisar.
- **Dónde se ve:** DocuSign agreement, Drive 'Indexatie 2026', Stripe prices
- **En la verdad:** `hechos.csv` (T10), clientes C002, C041, C090, C130

## T11. Indexación por encima del tope

Seniorenresidenz Traunsee (C140): el Order Form limita la indexación al 3,0%; se aplicó el CAO completo (4,1%).

- **Respuesta correcta:** Cobrado de más EUR 244,80.
- **Lectura ingenua:** Se indexó según el contrato marco.
- **Dónde se ve:** DocuSign Order Form, Stripe invoice Jun 2026; Gmail `finance@tulpwerk.nl` · 2026-04-27 · «Price indexation as of 1 June 2026»; Gmail `milan.vandijk@tulpwerk.nl` · 2026-09-14 · «Re: Price indexation as of 1 June 2026»; Gmail `milan.vandijk@tulpwerk.nl` · 2026-09-15 · «Re: Price indexation as of 1 June 2026»
- **En la verdad:** `hechos.csv` (T11), clientes C140

## T12. Indexación sobre un precio fijo

Theater De Kroon (C100): precio fijo 36 meses (hasta el 01/10/2027); Stripe indexó la factura del 01/10/2026; reclamo el 14/10, nota de crédito el 20/10 a saldo; la suscripción sigue con el precio indexado.

- **Respuesta correcta:** Nota de crédito EUR 884,27; corregir el precio.
- **Lectura ingenua:** Factura pagada, sin problema.
- **Dónde se ve:** DocuSign Order Form, Stripe invoice + credit note, Gmail; Gmail `finance@tulpwerk.nl` · 2026-11-09 · «Herinnering factuur 2569E535-0003»; Gmail `finance@tulpwerk.nl` · 2026-08-27 · «Aankondiging indexatie per 01-10-2026»; Gmail `finance@tulpwerk.nl` · 2026-10-14 · «Factuur 2569E535-0003 - prijsverhoging?»; Gmail `finance@tulpwerk.nl` · 2026-10-16 · «Re: Factuur 2569E535-0003 - prijsverhoging?»
- **En la verdad:** `hechos.csv` (T12), clientes C100

## T13. Prorrateo frente al importe del deal

Fietsenhuis Brandsma (C044): +120 usuarios el 15/09/2026; Stripe prorratea hasta el 31/03/2027; HubSpot muestra el aumento anual completo.

- **Respuesta correcta:** Ambos correctos: factura de prorrateo EUR 6.833,74.
- **Lectura ingenua:** Stripe cobró de menos el upsell.
- **Dónde se ve:** HubSpot Expansion deal, Stripe invoice (subscription_update); Gmail `lotte.mulder@tulpwerk.nl` · 2026-09-07 · «Uitbreiding Tulpwerk Fietsenhuis Brandsma»; Gmail `lotte.mulder@tulpwerk.nl` · 2026-09-11 · «Re: Uitbreiding Tulpwerk Fietsenhuis Brandsma»; Zoom `DATOS/Llamadas de venta - Zoom/2026-09-08 11.00.34 Brandsma - nieuwe vestigingen/GMT20260908-090034_Recording.transcript.vtt`
- **En la verdad:** `hechos.csv` (T13), clientes C044

## T14. Implementación cobrada dos veces y deal a precio de lista

DC Moerdijk-Zuid (C062): implementación EUR 12.000 en factura manual (25/08) y otra vez en la primera factura de la suscripción (01/09); el deal de HubSpot no tiene el 8% de descuento.

- **Respuesta correcta:** Devolver EUR 14.520,00; el ACV es el del Order Form.
- **Lectura ingenua:** El importe de HubSpot es el contractual.
- **Dónde se ve:** Stripe invoices, DocuSign Order Form, HubSpot deal; Slack `#finance-ops` · 2026-08-25; Zoom `DATOS/Llamadas de venta - Zoom/2026-08-12 10.00.40 DC Moerdijk-Zuid - onderhandeling/GMT20260812-080040_Recording.transcript.vtt`
- **En la verdad:** `hechos.csv` (T14), clientes C062

## T15. Fecha de renovación mal cargada en el CRM

Wachtpost Beveiliging (C091): contrato hasta el 31/12/2026, HubSpot dice 31/03/2027; tiene una escalada abierta.

- **Respuesta correcta:** Renueva en la ventana de 90 días.
- **Lectura ingenua:** Renueva en abril de 2027.
- **Dónde se ve:** DocuSign agreement (start 1 Jan 2024, 36 months), HubSpot deal; Gmail `eva.meijer@tulpwerk.nl` · 2026-11-23 · «Einddatum contract»; Gmail `eva.meijer@tulpwerk.nl` · 2026-11-24 · «Re: Einddatum contract»; Slack `#cs-escalaties` · 2026-11-12; Zoom `DATOS/Llamadas de venta - Zoom/2026-11-19 11.00.20 Wachtpost - QBR Q4/GMT20261119-100020_Recording.transcript.vtt`
- **En la verdad:** `hechos.csv` (T15), clientes C091

## T16. Preaviso tardío: la renovación vale

Modehuis Verbeek (C043) avisó el 20/08 para el 30/09; el plazo vencía el 31/07; el contrato se renovó hasta el 30/09/2027; HubSpot *Closed lost*; factura del 01/10 impaga y disputada.

- **Respuesta correcta:** Deuda válida: EUR 32.118,24.
- **Lectura ingenua:** Cliente perdido.
- **Dónde se ve:** Gmail (Milan van Dijk), DocuSign agreement, HubSpot, Stripe; Gmail `finance@tulpwerk.nl` · 2026-11-09 · «Herinnering factuur A56F1AEB-0004»; Gmail `finance@tulpwerk.nl` · 2026-11-23 · «Re: Herinnering factuur A56F1AEB-0004»; Gmail `finance@tulpwerk.nl` · 2026-11-24 · «Re: Herinnering factuur A56F1AEB-0004»; Gmail `eva.meijer@tulpwerk.nl` · 2026-08-20 · «Opzegging Tulpwerk»
- **En la verdad:** `hechos.csv` (T16), clientes C043

## T20. BTW cobrado en lugar de reverse charge

Logistiek Antwerpen Haven (C110, Bélgica) se dio de alta en Stripe sin número de BTW: may–ago con 21% NL.

- **Respuesta correcta:** 4 facturas, BTW EUR 6.183,45, a rectificar.
- **Lectura ingenua:** BTW bien cobrado.
- **Dónde se ve:** Stripe invoices, Gmail finance@, BTW-aangifte; Gmail `finance@tulpwerk.nl` · 2026-09-03 · «BTW op uw facturen»; Gmail `finance@tulpwerk.nl` · 2026-09-04 · «Re: BTW op uw facturen»; Gmail `finance@tulpwerk.nl` · 2026-09-07 · «Correctie btw Belgische klant»; Gmail `finance@tulpwerk.nl` · 2026-09-08 · «Re: BTW op uw facturen»
- **En la verdad:** `hechos.csv` (T20), clientes C110

## T21. Cliente sin DPA firmado

Hotel Am Stadtpark Münster (C131) rechazó el DPA en DocuSign (pide AVV en alemán) y no se firmó ninguno.

- **Respuesta correcta:** Riesgo RGPD: procesa datos sin DPA.
- **Lectura ingenua:** El sobre estándar incluye el DPA.
- **Dónde se ve:** DocuSign (declined envelope certificate), Gmail (Milan); Gmail `milan.vandijk@tulpwerk.nl` · 2026-07-22 · «Data Processing Agreement Tulpwerk»; Gmail `milan.vandijk@tulpwerk.nl` · 2026-07-24 · «Re: Data Processing Agreement Tulpwerk»; Gmail `milan.vandijk@tulpwerk.nl` · 2026-07-27 · «Re: Data Processing Agreement Tulpwerk»; Zoom `DATOS/Llamadas de venta - Zoom/2026-07-21 15.00.47 Hotel Am Stadtpark Münster - kick-off/GMT20260721-130047_Recording.transcript.vtt`
- **En la verdad:** `hechos.csv` (T21), clientes C131

## T23. Escala de precios no aplicada

Drogisterij Lindeboom (C042): Order Form con precio EUR 5,80 el año 1 y EUR 6,40 el año 2; Stripe siguió en 5,80 el 01/07/2026.

- **Respuesta correcta:** Cobrado de menos EUR 8.537,76.
- **Lectura ingenua:** Mismo precio que el año pasado, como se pactó.
- **Dónde se ve:** DocuSign Order Form, Stripe invoice
- **En la verdad:** `hechos.csv` (T23), clientes C042

## T24. Un pagador para tres empresas del CRM

De Bremhorst, Zonnehof Leersum y Thuiszorg Heuvelrug facturan a Zorgadministratie Utrechtse Heuvelrug B.V. (un `cus_`, un deudor).

- **Respuesta correcta:** Cruzar por suscripción.
- **Lectura ingenua:** Esas empresas no tienen cliente en Stripe.
- **Dónde se ve:** HubSpot companies, Stripe customer with three subscriptions, Exact debtor
- **En la verdad:** `hechos.csv` (T24), clientes C007|C008|C009

## T25. Deal de renovación duplicado

Rijnstreek Zorg (C005) tiene dos deals *Closed won* para la renovación de 2026 (workflow y manual).

- **Respuesta correcta:** Una renovación de EUR 72.595,20.
- **Lectura ingenua:** Dos renovaciones, ARR duplicado.
- **Dónde se ve:** HubSpot deals; Slack `#renewals` · 2026-06-30
- **En la verdad:** `hechos.csv` (T25), clientes C005
