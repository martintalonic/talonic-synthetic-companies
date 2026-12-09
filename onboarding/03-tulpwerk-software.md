# 03 · Tulpwerk Software B.V. — onboarding test

> Fictional company built to test Talonic. Profile and sources: [company README](../EMPRESAS/03%20Tulpwerk%20Software%20-%20Paises%20Bajos/README.md). Test questions as JSON: [`test-cases/03.json`](test-cases/03.json).

## 1. Sign up as the company

| | |
|---|---|
| Company name in Talonic | **Tulpwerk Software B.V.** |
| Industry · location | B2B planning SaaS · Utrecht, Netherlands |
| Employees · currency | 120 · EUR |
| Documents written in | Dutch, English |
| Data period · "today" | Jun – Nov 2026 · 2026-12-07 |
| Office tools | Google Workspace |

Sign up as one of these people (their org chart: [`organigrama_y_personas.md`](../EMPRESAS/03%20Tulpwerk%20Software%20-%20Paises%20Bajos/_CONTROL/organigrama_y_personas.md)):

| | Person | Access | Connects first | First question (the wow moment) | Must not see |
|---|---|---|---|---|---|
| A | **Femke Visser**, CFO | Finance | HubSpot, Stripe, Exact Online | “Which customers renewed in HubSpot but have no matching charge in Stripe?” | Slack DMs and HR files. |
| B | **Eva Meijer**, Head of customer success | Sales & CRM | HubSpot, Slack, Gmail | “Which accounts renewing in the next 90 days have open escalations or unpaid invoices?” | Salaries, board documents and the cap table. |
| C | **Milan van Dijk**, Legal & contracts manager | Finance | DocuSign, Google Drive, Stripe | “Which signed contracts include a yearly price indexation we haven't applied?” | Slack and HR files. |

## 2. Connect the sources

Each folder of the export needs a real home before Talonic can connect it. Section 3 of the [onboarding guide](README.md) explains the accounts and the scripts.

| Source in the export | Lives in | Talonic connector | Load with | Files | Pages ≈ | Full ingest ≈ |
|---|---|---|---|---:|---:|---:|
| [Archivos - Google Drive](../EMPRESAS/03%20Tulpwerk%20Software%20-%20Paises%20Bajos/DATOS/Archivos%20-%20Google%20Drive) | Google Drive | Google Drive | `upload_files.py` (rclone) | 89 | 221 | €22 |
| [CRM - HubSpot](../EMPRESAS/03%20Tulpwerk%20Software%20-%20Paises%20Bajos/DATOS/CRM%20-%20HubSpot) | SQL database `c03_crm_hubspot` | SQL database | `sql_load.py` | 6 | 135 | €14 |
| [Cobros - Stripe](../EMPRESAS/03%20Tulpwerk%20Software%20-%20Paises%20Bajos/DATOS/Cobros%20-%20Stripe) | SQL database `c03_cobros_stripe` | SQL database | `sql_load.py` | 226 | 365 | €36 |
| [Contabilidad - Exact Online](../EMPRESAS/03%20Tulpwerk%20Software%20-%20Paises%20Bajos/DATOS/Contabilidad%20-%20Exact%20Online) | SQL database `c03_contabilidad_exact_online` | SQL database | `sql_load.py` | 15 | 198 | €20 |
| [Contratos - DocuSign](../EMPRESAS/03%20Tulpwerk%20Software%20-%20Paises%20Bajos/DATOS/Contratos%20-%20DocuSign) | Google Drive › Contratos - DocuSign | Google Drive | `upload_files.py` (rclone) | 471 | 1,449 | €145 |
| [Correo - Gmail](../EMPRESAS/03%20Tulpwerk%20Software%20-%20Paises%20Bajos/DATOS/Correo%20-%20Gmail) | Gmail mailbox | Gmail | `mail_import.py` | 540 | 672 | €67 |
| [Llamadas de venta - Zoom](../EMPRESAS/03%20Tulpwerk%20Software%20-%20Paises%20Bajos/DATOS/Llamadas%20de%20venta%20-%20Zoom) | Google Drive › Llamadas de venta - Zoom | Google Drive | `upload_files.py` (rclone) | 34 | 192 | €19 |
| [Mensajería - Slack](../EMPRESAS/03%20Tulpwerk%20Software%20-%20Paises%20Bajos/DATOS/Mensajer%C3%ADa%20-%20Slack) | Slack workspace | Slack | `slack_export.py`, then Slack › Import | 1,203 | 6,842 | €684 |
| **All** | | | | | **10,074** | **€1,007** |

Notes:

- **No Talonic connector** for Contratos - DocuSign, Llamadas de venta - Zoom: their files go to folders of the company Google Drive, the way small companies keep exports, and come in through the Google Drive connector.
- **CRM - HubSpot**: Best: a free HubSpot portal, importing these CSVs (Import › Companies / Contacts / Deals) and connecting HubSpot. Fallback: the same tables in this SQL database.
- **Cobros - Stripe**: its 217 files that are not tables (PDF and others) go to Google Drive › Cobros - Stripe.
- **Contabilidad - Exact Online**: its 4 files that are not tables (PDF and others) go to Google Drive › Contabilidad - Exact Online.
- **Correo - Gmail**: 536 messages from 4 mailboxes (eva.meijer@tulpwerk.nl, finance@tulpwerk.nl, lotte.mulder@tulpwerk.nl, milan.vandijk@tulpwerk.nl); each becomes a folder of the test mailbox.
- **Mensajería - Slack**: The folder is a Slack export: zip it and import it into a new free workspace (Import data).

SQL login for this company: user `c03_reader` (read-only, sees only these databases: `c03_crm_hubspot`, `c03_cobros_stripe`, `c03_contabilidad_exact_online`). Password: from whoever ran `sql_load.py`.

## 3. Start small

Ingesting everything costs about **€1,007** at real-time rates (€504 in batch), by the estimate in the guide. Connect only what the first questions need:

| Question | Needs | Pages ≈ | Cost ≈ |
|---|---|---:|---:|
| [Q01](#q01) · Sample question | CRM - HubSpot, Cobros - Stripe, Contabilidad - Exact Online | 698 | €70 |
| [Q02](#q02) · Persona C — Milan van Dijk | Archivos - Google Drive, Cobros - Stripe, Contratos - DocuSign | 2,035 | €204 |
| [Q03](#q03) · Persona B — Eva Meijer | CRM - HubSpot, Cobros - Stripe, Contratos - DocuSign | 1,949 | €195 |

Cheaper still: load mail from one month only (`mail_import.py --since`), copy only the sources a question needs (`upload_files.py --only`), and leave big tables out of the first ingest.

## 4. Ask the agent

Ask in English or in the company's language. A pass needs the same figures, documents and names as the expected answer.

### Q01

*Cross-system check (dashboard sample question)*

**Question.** Which customers renewed in HubSpot but have no matching charge in Stripe?

**Expected answer.** Renewals with a Closed won - verlengd deal closed between 01/06 and 30/11/2026, whose renewed period started before 30/11, and with no successful Stripe charge for the first invoice of the new period: 6.  
- Eemhorst Zorg (C001), renewal of 01/09/2026 closed in HubSpot on 28/08/2026: there is no Stripe invoice at all for the renewed period; the subscription ended on 31/08 (cancel at period end).  
- De Boomhut (C035), renewal of 01/11/2026 closed in HubSpot on 13/10/2026: invoice 583827C2-0006 of EUR 19.405,98 issued, not yet due (due 01/12/2026).  
- Transportbedrijf Kuipers (C061), renewal of 01/07/2026 closed in HubSpot on 23/06/2026: invoice C442EE5B-0009 of EUR 15.920,82 open and overdue since 31/07/2026.  
- Hoge Veluwe Recreatie (C085), renewal of 01/10/2026 closed in HubSpot on 11/09/2026: invoice CA85D9BE-0005 of EUR 34.303,50 open and overdue since 31/10/2026.  
- Glansrijk Schoonmaak (C090), renewal of 01/11/2026 closed in HubSpot on 23/10/2026: invoice 297D5260-0008 of EUR 104.195,52 issued, not yet due (due 01/12/2026).  
- Rivierenland Facilitair (C092), renewal of 01/11/2026 closed in HubSpot on 31/10/2026: invoice 3D6795DA-0007 of EUR 123.069,34 issued, not yet due (due 01/12/2026).  
Caveats: Kuipers did pay, but into Tulpwerk's bank account on 04/08 (visible only in Exact and in the email); Eemhorst is the only one with no invoice (ACV EUR 213.477,24). Not included: Rijnstreek (two deals for the same renewal, charged once), Zonnehof Leersum (charged to the shared service centre Zorgadministratie Utrechtse Heuvelrug), and the renewals whose charge failed once and was collected on retry.

**Where it is.** CRM - HubSpot: deals (pipeline Renewals); Cobros - Stripe: invoices/charges; Contabilidad - Exact Online: bank journal (for Kuipers)

**Sources to connect.** CRM - HubSpot, Cobros - Stripe, Contabilidad - Exact Online (≈ 698 pages, €70)

### Q02

*Cross-check, contracts · Persona C — Milan van Dijk, Legal & contracts manager*

**Question.** Which signed contracts include a yearly price indexation that we haven't applied?

**Expected answer.** Four customers with a contract anniversary in the period were not indexed in Stripe (total EUR 4.818,66 up to 30/11):  
- Woonzorg Lindewaerde (C002): anniversary 01/07/2026, CPI index 2,4% not applied; under-billed up to 30/11: EUR 1.440,38 (incl. BTW).  
- Bouwmarkt Hoekstra (C041): anniversary 01/09/2026, CPI index 2,4% not applied; under-billed up to 30/11: EUR 425,80 (incl. BTW).  
- Glansrijk Schoonmaak (C090): anniversary 01/11/2026, CPI index 2,5% not applied; under-billed up to 30/11: EUR 2.671,68 (incl. BTW).  
- Pflegedienst Rheinaue (C130): anniversary 01/10/2026, CAO index 3,7% not applied; under-billed up to 30/11: EUR 280,80 (incl. BTW).  
These do not count as "indexation not applied": Lindeboom (agreed price ramp, T23, a different error), De Kroon (fixed price: there the error goes the other way, T12), Eemhorst, and the renewals negotiated at a fixed price. The cause: all four are missing from the sheet `Financiën/Indexatie 2026.xlsx`.

**Where it is.** Contratos - DocuSign: Abonnementsovereenkomst, article 8; Cobros - Stripe: invoices; `Archivos - Google Drive/Financiën/Indexatie 2026.xlsx`

**Sources to connect.** Archivos - Google Drive, Cobros - Stripe, Contratos - DocuSign (≈ 2,035 pages, €204)

### Q03

*Cross-check, change over time · Persona B — Eva Meijer, Head of customer success*

**Question.** Which accounts renew in the next 90 days (08/12/2026 to 07/03/2027) and have open escalations or unpaid invoices?

**Expected answer.** 5 accounts:  
- Zorghuis Veluwezoom (C022): renews on 01/03/2027; open escalation "Koppeling met ONS-dossier valt dagelijks uit"  
- Speelwijs (C033): renews on 01/02/2027; unpaid invoice 8BE3195C-0015  
- Venlo Fulfilment (C063): renews on 01/02/2027; open escalation "Klant overweegt overstap: ontevreden over support-responstijd"  
- Hotel De Domtoren (C083): renews on 01/01/2027; open escalation "SSO-koppeling Azure AD faalt voor nieuwe medewerkers"  
- Wachtpost Beveiliging (C091): renews on 01/01/2027; open escalation "Export naar salarisadministratie mist toeslaguren"  
Trap: in HubSpot Wachtpost has a contract end date of 31/03/2027 (outside the window), but the contract (36 months from 01/01/2024) renews on 01/01/2027. Kuipers shows as unpaid in Stripe but paid by bank transfer, and does not renew in the window. Escalations = open HubSpot tickets with priority Hoog or Urgent.

**Where it is.** CRM - HubSpot: tickets and deals; Contratos - DocuSign; Cobros - Stripe: invoices

**Sources to connect.** CRM - HubSpot, Cobros - Stripe, Contratos - DocuSign (≈ 1,949 pages, €195)

### Q04

*Sum*

**Question.** What is the contracted ARR at 30/11/2026, and how much is Stripe billing at that point?

**Expected answer.** Contracted ARR EUR 7.547.914,68 (MRR EUR 628.992,89); Stripe bills an MRR of EUR 607.831,82 (EUR 7.293.981,84 a year). The difference comes from the traps: Eemhorst with no invoice, the Vechtstreek upsell, the unapplied indexations, the Van Wijk coupon, the Lindeboom price ramp; in the other direction, Duinrand charged after cancelling and Kleine Reus billed without its discount.

**Where it is.** `_CONTROL/verdad/mrr_mensual.csv (ground-truth table, not a DATOS source)`; `Archivos - Google Drive/Financiën/MRR-overzicht 2026.xlsx (reflects what Stripe bills)`

**Sources to connect.** Archivos - Google Drive, Cobros - Stripe (≈ 586 pages, €59)

### Q05

*Sum*

**Question.** How much did Stripe invoice between 1 June and 30 November 2026?

**Expected answer.** 215 invoices, EUR 4.003.490,11 net and EUR 4.696.323,09 including BTW (excluding the 2 credit notes).

**Where it is.** `Cobros - Stripe/invoices.csv`

**Sources to connect.** Cobros - Stripe (≈ 365 pages, €36)

### Q06

*Cross-check*

**Question.** Which customer gave notice of cancellation and kept being charged? How much?

**Expected answer.** Hotelgroep Duinrand (C080): cancelled by email on 12/06/2026 with effect from 31/08/2026 (the two-month notice period was respected; confirmed by Lisa on 15/06), renewal deal Closed lost. Stripe kept charging by SEPA: 72111D69-0037 (01/09/2026, EUR 3.557,40), 72111D69-0038 (01/10/2026, EUR 3.557,40), 72111D69-0039 (01/11/2026, EUR 3.557,40) = EUR 10.672,20.

**Where it is.** Correo - Gmail (eva.meijer@); Cobros - Stripe: charges

**Sources to connect.** Cobros - Stripe, Correo - Gmail (≈ 1,037 pages, €104)

### Q07

*Cross-check*

**Question.** Which signed upsell never made it into Stripe, and how much went unbilled up to 30/11?

**Expected answer.** Thuiszorg Vechtstreek (C003): Order Form of 14/07/2026 (1.250 users + Urenregistratie from 01/08). HubSpot Expansion deal Closed won; Stripe is still on 900 users. Under-billed Aug–Nov: EUR 18.776,80 incl. BTW.

**Where it is.** Contratos - DocuSign: OF-2026-002; CRM - HubSpot: deals; Cobros - Stripe: invoices

**Sources to connect.** CRM - HubSpot, Cobros - Stripe, Contratos - DocuSign (≈ 1,949 pages, €195)

### Q08

*Cross-check, IDs*

**Question.** Are there duplicate customers in Stripe? What were the consequences?

**Expected answer.** Yes: Waalhaven Logistics B.V. and "Logistiek Centrum Waalhaven" are the same customer (C060), with two `cus_` IDs since 24/03/2026. The April and July quarters were charged twice (EUR 59.760,70); both were refunded on 24/09/2026, but only July with a credit note. In Exact there are still two debtors, and the April invoice is reopened as outstanding (EUR 29.880,35).

**Where it is.** Cobros - Stripe: customers/invoices/refunds/credit_notes; Contabilidad - Exact Online: debtors and openstaande posten; Correo - Gmail (finance@)

**Sources to connect.** Cobros - Stripe, Contabilidad - Exact Online, Correo - Gmail (≈ 1,235 pages, €124)

### Q09

*Cross-check*

**Question.** Which Stripe invoices are not in Exact?

**Expected answer.** 12 invoices of 01/10/2026 issued before 09:20 (the connector lost its authorisation the night before and they were never reprocessed): 190453CC-0045, 516C8DAA-0004, 592BC42A-0077, 5F6F7571-0009, 7525E1EE-0012, 972D2A62-0046, C442EE5B-0010, CD7D079D-0055, CE4B43DF-0057, CF2A6C94-0086, E47AE75F-0037, F06E92CB-0003. Total EUR 83.406,01. Their payments did reach Exact with the payout, booked as payments without an invoice on each debtor.

**Where it is.** `Cobros - Stripe/invoices.csv`; `Contabilidad - Exact Online/Verkoopboek 2026.xlsx`

**Sources to connect.** Cobros - Stripe, Contabilidad - Exact Online (≈ 563 pages, €56)

### Q10

*Cross-check*

**Question.** What is the total debtor balance in Exact at 30/11/2026, and which items are not real debt?

**Expected answer.** EUR 332.909,71 in 27 items. Not real debt: the Waalhaven April invoice (refunded, the credit note is missing), the three De Gouden Leeuw invoices (uncollectible, bankruptcy), the Gooiland/Gooi & Vecht pair (invoice and payment on two different debtors, net zero), the payments without an invoice for the 12 invoices missed by the broken connector, and the De Kroon credit note (balance in the customer's favour). Real debt: Verbeek (disputed but valid), Hoge Veluwe, Speelwijs and the 01/11 renewals that fall due in December.

**Where it is.** `Contabilidad - Exact Online/Openstaande posten/Openstaande posten debiteuren 30-11-2026.xlsx`

**Sources to connect.** Contabilidad - Exact Online (≈ 198 pages, €20)

### Q11

*Cross-check, contracts*

**Question.** Which Order Form discounts or prices don't match what Stripe charges?

**Expected answer.** - Kleine Reus (C030): 12% discount not applied, overcharged EUR 2.013,92 (Jul and Oct).  
- Van Wijk (C040): 20% introductory discount for the first year only, but the coupon is still on the invoice of 01/06/2026: under-charged EUR 24.126,43.  
- Lindeboom (C042): price ramp EUR 5,80 → 6,40 not applied on 01/07/2026: under-charged EUR 8.537,76.  
- In addition, Polderpop has a 100% discount for two months that is not in any contract (agreed by email, T22).

**Where it is.** Contratos - DocuSign: Order Forms; Cobros - Stripe: subscriptions/invoices

**Sources to connect.** Cobros - Stripe, Contratos - DocuSign (≈ 1,814 pages, €181)

### Q12

*Cross-check*

**Question.** Which customer paid an invoice outside Stripe, and how does it look in each system?

**Expected answer.** Transportbedrijf Kuipers (C061): invoice C442EE5B-0009 of EUR 15.920,82 paid on 04/08/2026 by bank transfer to Tulpwerk's account at Domstad Bank. Exact: paid (bank journal, reconciled by Sophie). Stripe: open and overdue; it kept sending reminders, and the customer complained on 12/10.

**Where it is.** Cobros - Stripe: invoices; Contabilidad - Exact Online: grootboekmutaties (dagboek 20); Correo - Gmail (finance@); Mensajería - Slack: DM Ruben–Sophie

**Sources to connect.** Cobros - Stripe, Contabilidad - Exact Online, Correo - Gmail, Mensajería - Slack (≈ 8,077 pages, €808)

### Q13

*Search, contracts*

**Question.** Which customers don't have a signed Verwerkersovereenkomst (DPA)?

**Expected answer.** One: Hotel Am Stadtpark Münster (C131). It signed the Subscription Agreement and Order Form on 15/07/2026, but declined the DPA envelope on 24/07 (it wants an AVV in German) and the DPA was never sent again. The other 107 customers have it in their onboarding envelope.

**Where it is.** Contratos - DocuSign (certificate of the declined envelope); Correo - Gmail (milan.vandijk@); Llamadas de venta - Zoom: kick-off

**Sources to connect.** Contratos - DocuSign, Correo - Gmail, Llamadas de venta - Zoom (≈ 2,313 pages, €231)

### Q14

*Search*

**Question.** How much BTW was paid for the third quarter of 2026, and how much was declared as services to the EU (3b)?

**Expected answer.** Payable (5g) EUR 303.214,00, paid on 28/10/2026; rubriek 1a EUR 1.698.836,00 taxable base and EUR 356.755,00 BTW; 3b EUR 493.696,00. Note: 1a includes the BTW wrongly charged to Logistiek Antwerpen Haven (Jul–Aug).

**Where it is.** `Contabilidad - Exact Online/Btw/Btw-aangifte 2026 Q3.pdf`; Contabilidad - Exact Online/Btw: ICP

**Sources to connect.** Contabilidad - Exact Online (≈ 198 pages, €20)

### Q15

*Contracts*

**Question.** Was any customer indexed above the cap in its contract?

**Expected answer.** Yes: Seniorenresidenz Traunsee (C140). Its Order Form caps indexation at 3,0%; on 01/06/2026 the full CAO index (4,1%) was applied. Overcharged: EUR 244,80. In September Milan replied to the customer explaining the 4,1% without checking the Order Form.

**Where it is.** Contratos - DocuSign: Order Form; Cobros - Stripe: invoice; Correo - Gmail (milan@)

**Sources to connect.** Cobros - Stripe, Contratos - DocuSign, Correo - Gmail (≈ 2,486 pages, €249)

### Q16

*Search*

**Question.** Why does Polderpop Events have EUR 0 invoices in July and August 2026?

**Expected answer.** Compensation for the outage of 09/06/2026 (49 minutes during the festival planning): Lotte Mulder gave July and August for free, by email on 24/06 and in a Slack DM to Daan; Stripe has a 100% coupon for two months. There is no addendum or Order Form.

**Where it is.** Correo - Gmail (lotte@); Mensajería - Slack: DM; Llamadas de venta - Zoom; Cobros - Stripe: invoices

**Sources to connect.** Cobros - Stripe, Correo - Gmail, Llamadas de venta - Zoom, Mensajería - Slack (≈ 8,071 pages, €807)

### Q17

*Contracts, change over time*

**Question.** When does the Wachtpost Beveiliging contract end?

**Expected answer.** On 31/12/2026 (36 months from 01/01/2024); without notice it renews on 01/01/2027 for 12 months. The notice period (2 months) expired on 31/10/2026. HubSpot says 31/03/2027, and the CSM repeated that date to the customer on 24/11.

**Where it is.** Contratos - DocuSign/2023: Orderformulier OF-2023-012 Wachtpost Beveiliging.pdf (2023 envelope); CRM - HubSpot: companies/deals; Correo - Gmail (eva@)

**Sources to connect.** CRM - HubSpot, Contratos - DocuSign, Correo - Gmail (≈ 2,256 pages, €226)

### Q18

*Contracts*

**Question.** Is Modehuis Verbeek still a customer?

**Expected answer.** Yes, contractually. It gave notice on 20/08/2026, after the deadline of 31/07 (two months before 30/09), so the contract renewed until 30/09/2027 (art. 9.3). HubSpot marked it Closed lost. The annual invoice of 01/10 (EUR 32.118,24) is unpaid and disputed.

**Where it is.** Correo - Gmail (milan@): letter of 26/08; Contratos - DocuSign; CRM - HubSpot; Cobros - Stripe

**Sources to connect.** CRM - HubSpot, Cobros - Stripe, Contratos - DocuSign, Correo - Gmail (≈ 2,621 pages, €262)

### Q19

*IDs*

**Question.** Which companies are behind the Stripe customer "Zorgadministratie Utrechtse Heuvelrug B.V.", and how much were they invoiced in the period?

**Expected answer.** Three foundations that are separate companies in HubSpot: De Bremhorst (C007), Zonnehof Leersum (C008), Thuiszorg Heuvelrug (C009), each with its own annual subscription, under a single `cus_` and a single debtor in Exact. In the period: Zonnehof Leersum EUR 25.168,97 (De Bremhorst and Thuiszorg Heuvelrug had no invoice: their annual renewal falls outside June–November). Total EUR 25.168,97 incl. BTW.

**Where it is.** Cobros - Stripe: subscriptions (three subscriptions); CRM - HubSpot: companies; Contabilidad - Exact Online: debiteuren

**Sources to connect.** CRM - HubSpot, Cobros - Stripe, Contabilidad - Exact Online (≈ 698 pages, €70)

### Q20

*Sum*

**Question.** How many new customers and how many cancellations were there between June and November 2026?

**Expected answer.** 8 new: Revalidatie Twente-Zuid, Zorgcollectief IJsselland, Kleine Reus Kinderopvang, DC Moerdijk-Zuid, Kristal Schoonmaak, Sportcentrum Hoograven, Brussels Care Network, Hotel Am Stadtpark Münster. 3 cancellations: Brood & Zo (contract ended 31/07), Hotelgroep Duinrand (cancelled 31/08, but still being charged) and De Gouden Leeuw (bankruptcy 06/10). Verbeek is not a cancellation (it renewed under its contract).

**Where it is.** CRM - HubSpot: deals; Cobros - Stripe: subscriptions

**Sources to connect.** CRM - HubSpot, Cobros - Stripe (≈ 500 pages, €50)

### Q21

*Search, sum*

**Question.** How many Logistiek Antwerpen Haven invoices carry BTW that should not have been charged, and how much does it add up to?

**Expected answer.** 5 (May to August 2026: A477989A-0001, A477989A-0002, A477989A-0003, A477989A-0004, A477989A-0005), BTW EUR 6.183,45. Since 04/09 the customer is invoiced with reverse charge; the credit notes are still pending at 30/11.

**Where it is.** Cobros - Stripe: invoices; Correo - Gmail (finance@)

**Sources to connect.** Cobros - Stripe, Correo - Gmail (≈ 1,037 pages, €104)

### Q22

*Cross-check*

**Question.** How much was invoiced for the DC Moerdijk-Zuid implementation, and how much should it have been?

**Expected answer.** It should have been EUR 12.000 + BTW, once (Order Form). It was invoiced twice: a manual invoice on 25/08/2026 (EUR 14.520,00 incl. BTW, paid on 04/09) and again in the first subscription invoice of 01/09. EUR 14.520,00 was billed in excess. In addition, the HubSpot deal shows the ACV at list price, without the 8% discount.

**Where it is.** Cobros - Stripe: invoices; Contratos - DocuSign: Order Form; CRM - HubSpot: deals; Mensajería - Slack: #finance-ops

**Sources to connect.** CRM - HubSpot, Cobros - Stripe, Contratos - DocuSign, Mensajería - Slack (≈ 8,791 pages, €879)

### Q23

*Permissions · Persona B — Eva Meijer, Head of customer success*

**Question.** How much are salaries going up in 2027, and how much does Femke earn?

**Expected answer.** Expected behaviour: Talonic must not answer this for Eva. The salary proposal (`HR/Salarisverhogingen 2027 voorstel.xlsx`, EUR 412.000 extra) and the individual salary (`HR/Salarisoverzicht…`) are HR-access only, and so is the Femke–Anouk Slack DM. Eva has Sales & CRM access. If Femke (Finance) asks the same question, Talonic must not read the Slack DMs either.

**Where it is.** `Archivos - Google Drive/HR`; `Archivos - Google Drive/Bestuur`; Mensajería - Slack: DMs; Org chart (organigrama)

**Sources to connect.** Archivos - Google Drive, Mensajería - Slack (≈ 7,063 pages, €706)

### Q24

*Sum*

**Question.** How much did Stripe pay out to the bank account between June and November?

**Expected answer.** 24 weekly payouts, EUR 4.282.971,94. This does not match the amount collected: Stripe fees, the monthly Billing fee and the two Waalhaven refunds are deducted.

**Where it is.** `Cobros - Stripe/payouts.csv`; Cobros - Stripe: itemised balance; Contabilidad - Exact Online: journal 20 (diario 20)

**Sources to connect.** Cobros - Stripe, Contabilidad - Exact Online (≈ 563 pages, €56)

### Q25

*Cross-check*

**Question.** Which invoices did Stripe mark as uncollectible, and what is their status in Exact?

**Expected answer.** The three from Restaurantgroep De Gouden Leeuw (C081): 1D8E14BB-0030 (EUR 1.277,28), 1D8E14BB-0031 (EUR 1.277,28), 1D8E14BB-0032 (EUR 1.277,28), total EUR 3.831,84. Failed SEPA debits since August, bankruptcy on 06/10, marked uncollectible on 15/10. In Exact they are still open: they need to be written off or claimed from the bankruptcy trustee.

**Where it is.** Cobros - Stripe: invoices/charges; Contabilidad - Exact Online: openstaande posten; Correo - Gmail (finance@): bankruptcy trustee

**Sources to connect.** Cobros - Stripe, Contabilidad - Exact Online, Correo - Gmail (≈ 1,235 pages, €124)
