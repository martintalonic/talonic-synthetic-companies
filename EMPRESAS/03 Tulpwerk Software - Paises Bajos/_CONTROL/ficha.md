# 03 · Tulpwerk Software B.V. — Company profile (ficha)

> Fictional company for Talonic's synthetic test bench. Batch 1, light scope (June – November 2026).
> This file lives in `_CONTROL` and is **never uploaded to Talonic**. It is the spec that the ground truth (`_CONTROL/verdad`) and everything in `DATOS` are generated from.
> Owner: Martin · Version 1.0 · 8 Dec 2026 · figures match the generated truth in `verdad/` (`_resumen.json`)
> Org chart and onboarding personas: `_CONTROL/organigrama_y_personas.md`

## 1. At a glance

| | |
|---|---|
| Legal name | Tulpwerk Software B.V. |
| KvK | 71834526 · RSIN 858624163 · btw-id NL858624163B01 (fictional; valid check digit) |
| Address | Biltstraat 140, 3572 BK Utrecht |
| Bank | Domstad Bank N.V. (fictional), IBAN in `verdad/empresa.json` |
| Founded | 2017, by Sanne de Vries (CEO) and Joost Bakker (CTO) |
| Sector | B2B SaaS: shift and workforce planning for mid-sized organisations (care, retail, logistics, hospitality, facility services, childcare) |
| Employees | 120 (15 named in the org chart, 8 more named team members in `verdad/personas.csv`) |
| Customers | 108 in the books: 97 active at 31 May 2026, 8 new and 3 lost in the period, 102 active at 30 Nov 2026 |
| ARR | EUR 7.55 million contracted at 30 Nov 2026 (MRR 628,993); Stripe bills EUR 7.29 million a year at that date (MRR 607,832) (the gap is the traps) |
| Revenue 2025 | EUR 6.67 million invoiced, net of VAT |
| Currency | EUR. BTW 21%; reverse charge ("BTW verlegd") for EU customers |
| Fiscal year | Calendar year |
| Languages | Dutch internally and with Dutch and Flemish customers; English with German, Austrian and French-speaking Belgian customers. Slack mixes both |
| Formats | Dutch documents: dates `dd-mm-jjjj`, numbers `1.234,56`, "€ 1.234,56". English documents: "1 September 2026", "€1,234.56" |
| Data period | 1 Jun – 30 Nov 2026 (6 months). The subscription book is simulated from the first customer (March 2019), so prices, invoice numbers and opening balances are consistent. "Today" in the fiction is 7 Dec 2026 (export day) |

## 2. What the company does

- **Subscription per user.** The *Tulpwerk* platform (rostering, shift swaps, time registration, leave) is sold per active user per month in three plans, with volume tiers:

  | Plan, 2026 list price per user per month | 1–250 | 251–1,000 | 1,001–2,500 | 2,501+ |
  |---|---:|---:|---:|---:|
  | Essentials | € 4,40 | € 3,96 | € 3,61 | € 3,34 |
  | Professional | € 6,80 | € 6,12 | € 5,58 | € 5,17 |
  | Enterprise | € 9,30 | € 8,37 | € 7,63 | € 7,07 |

  Add-ons: Urenregistratie (time registration, € 1,25 per user), Verlofbeheer (leave, € 0,85 per user), Salariskoppeling (payroll integration, € 260 a month) and Premium Support (€ 420 a month). A one-off implementation fee is quoted in the Order Form. Price lists 2019–2026 in `verdad/precios.csv`; 2025 and 2026 are in Drive.
- **Contracts.** A Subscription Agreement (the general terms, in four versions: 2019, 2021, 2023.1 and 2025), an Order Form per purchase and a data processing agreement (*Verwerkersovereenkomst*), all signed in DocuSign. Initial term 12, 24 or 36 months, then tacit renewal for 12 months. Notice: 3 months (versions 2019 and 2021) or 2 months (2023.1 and 2025).
- **Indexation.** Prices are indexed on every contract anniversary by the CBS index of two months before: CPI (*consumentenprijsindex, alle huishoudens*) in versions 2019, 2021 and 2025 (capped at 4% in 2025), CAO wages (*cao-lonen per uur*) in 2023.1. Some Order Forms override it: a fixed price for the initial term, a lower cap, a price ramp. Series in `verdad/indices.csv`.
- **Users true-up.** On each anniversary the number of users is recounted and billed for the next year (contract clause); bigger mid-term increases need an upsell Order Form and are prorated.
- **Billing.** Stripe Billing: annual (57 customers), quarterly (24) or monthly (27) in advance; SEPA direct debit (46), card (10) or bank transfer to the customer's Stripe virtual IBAN with 30 days (52). Failed payments are retried (Smart Retries); after that, finance follows up by e-mail.
- **Accounting.** A Stripe→Exact Online connector books each finalised invoice, each payout (with the fees) and each refund or credit note. Invoices are recognised over their service period (monthly deferral entry). Purchases are entered from the supplier invoices; payroll comes as monthly totals from the payroll provider.

## 3. Customers (108)

By sector: care 33, retail 22, logistics 16, hospitality 14, facility services 10, childcare 8, culture and events 5. By country: NL 85, BE 12, DE 8, AT 3. Plans: Professional 58, Enterprise 27, Essentials 23. Median 615 users; 88,020 users under contract at 30 Nov 2026. Each customer has a different name in each system (`verdad/clientes.csv`): the trade name in HubSpot, the name typed at checkout in Stripe, the legal name in Exact (often reordered: "Zorggroep Eemhorst (Stichting)").

Customers with a role in the story:

| Code | HubSpot name | Legal name | Notes |
|---|---|---|---|
| C001 | Eemhorst Zorg | Stichting Zorggroep Eemhorst | Largest account (1,900 users, Enterprise). Escalation in June, renewal signed 27 Aug for 24 months; Stripe subscription had been set to cancel and ended 31 Aug |
| C002 | Woonzorg Lindewaerde | Stichting Woonzorg Lindewaerde | Indexation not applied on 1 Jul 2026 |
| C003 | Thuiszorg Vechtstreek | Stichting Thuiszorg Vechtstreek | Upsell signed 14 Jul (1,250 users + Urenregistratie), never set up in Stripe |
| C004 | Het Baken Ouderenzorg | Stichting Woonzorgcentrum Het Baken | Indexation promised away in a call, applied by contract |
| C005 | Rijnstreek Zorg | Stichting Zorggroep Rijnstreek-Oost | Two renewal deals in HubSpot for the same renewal |
| C006 | Gooi & Vecht Zorg | Zorgcoöperatie Gooi & Vecht U.A. | Formerly Zorgcentra Gooiland (renamed 1 Mar 2026); two Exact debtors |
| C007–C009 | De Bremhorst, Zonnehof Leersum, Thuiszorg Heuvelrug | three foundations | Billed together to Zorgadministratie Utrechtse Heuvelrug B.V. (one Stripe customer, one Exact debtor) |
| C030 | Kleine Reus Kinderopvang | Stichting Kinderopvang De Kleine Reus | New, 1 Jul 2026; 12% Order Form discount never applied in Stripe |
| C040 | Van Wijk Supermarkten | Van Wijk Supermarkten B.V. | 20% first-year discount still applied after the renewal of 1 Jun 2026 |
| C042 | Drogisterij Lindeboom | Lindeboom Drogisterijen B.V. | Price ramp (€ 5,80 → € 6,40) not applied on 1 Jul 2026 |
| C043 | Modehuis Verbeek | Verbeek Mode B.V. | Late notice; renewed by contract; disputes the invoice |
| C044 | Fietsenhuis Brandsma | Brandsma Tweewielers B.V. | Upsell on 15 Sep 2026, prorated |
| C060 | Logistiek Centrum Waalhaven | Waalhaven Logistics B.V. | Two Stripe customers; double billing in Q2 and Q3, refunded |
| C061 | Transportbedrijf Kuipers | Transportbedrijf Kuipers & Zn. B.V. | Paid an invoice to Tulpwerk's bank account instead of Stripe |
| C062 | DC Moerdijk-Zuid | Distributiecentrum Moerdijk-Zuid B.V. | New, 1 Sep 2026; implementation billed twice |
| C080 | Hotelgroep Duinrand | Duinrand Hotels B.V. | Gave notice by e-mail (end 31 Aug 2026), still charged every month |
| C081 | De Gouden Leeuw | Restaurantgroep De Gouden Leeuw B.V. | SEPA failures from August, bankrupt 6 Oct 2026 |
| C085 | Hoge Veluwe Recreatie | Hoge Veluwe Recreatie B.V. | Slow payer; renewal invoice of 1 Oct unpaid |
| C091 | Wachtpost Beveiliging | Wachtpost Beveiliging B.V. | Contract renews 1 Jan 2027; HubSpot says 31 Mar 2027 |
| C100 | Theater De Kroon | Theater- en Congrescentrum De Kroon B.V. | Fixed price for 36 months, indexed anyway; credit note |
| C101 | Polderpop Events | Polderpop Events B.V. | Two free months after an outage, agreed only by e-mail and Slack |
| C110 | Logistiek Antwerpen Haven | Logistiek Antwerpen Haven NV (BE) | Dutch VAT charged instead of reverse charge (May–Aug 2026) |
| C130 | Pflegedienst Rheinaue | Pflegedienst Rheinaue GmbH (DE) | Indexation not applied on 1 Oct 2026 |
| C131 | Hotel Am Stadtpark Münster | Hotel Am Stadtpark Münster GmbH (DE) | New, 1 Aug 2026; declined the DPA |
| C140 | Seniorenresidenz Traunsee | Seniorenresidenz Traunsee GmbH (AT) | Indexed above the 3% cap of its Order Form |

New in the period: C020 Revalidatie Twente-Zuid (Jun), C030 Kleine Reus and C103 Sportcentrum Hoograven (Jul), C131 Münster (Aug), C062 DC Moerdijk-Zuid and C118 Brussels Care Network (Sep), C024 Zorgcollectief IJsselland (Oct), C094 Kristal Schoonmaak (Nov). Lost in the period: C045 Brood & Zo (term end 31 Jul), C080 Duinrand (notice, 31 Aug), C081 De Gouden Leeuw (bankruptcy). Lost before: C049 Speelgoed Kwartel (Sep 2025), C120 Épiceries Lambert (Dec 2025), C087 Funcentrum De Kegel (Jan 2026).

## 4. Suppliers (16)

Booked in Exact (`verdad/exact_acreedores.csv`, `exact_compras.csv`):
- **Dutch suppliers with 21% BTW.**
  - Nordwolk Cloud B.V.: hosting, about € 40.000 a month.
  - Vastgoed Biltstraat C.V.: office rent, € 22.180 a month from January 2026.
  - Loonhuis Salarisadministratie B.V.: payroll.
  - Van Houten & Brink Accountants: audit and VAT returns.
  - Kroon Legal Advocaten.
  - TalentBrug Recruitment B.V.
  - Koffie & Co Kantoorservice and Schoonmaakdienst Domstad.
  - Exact Software (subscription).
- **Foreign software, reverse-charged.** Only as names in the purchase ledger, never as a copy of their invoices: HubSpot, Slack, Google Workspace and DocuSign (EU, rubriek 4b), Atlassian and Zoom (outside the EU, rubriek 4a).
- **Stripe fees.** Deducted from the payouts and booked by the connector, with no invoice.

## 5. Systems and what each one hands over

| Folder in `DATOS` | System | Used for | Main users | What is handed over | How customers are identified |
|---|---|---|---|---|---|
| `CRM - HubSpot` | HubSpot Sales and Service Hub | Pipeline (New Business, Renewals, Expansion), accounts, tickets | Lotte, Daan and the AEs; Eva and the CSMs; Sem (support) | CSV exports with HubSpot's column names: companies, contacts, deals, line items, tickets, activities | `Record ID` (10 digits) and the trade name; a custom "Stripe customer ID" property that is filled in for some companies only (and stale for one) |
| `Cobros - Stripe` | Stripe Billing | Subscriptions, invoices, SEPA/card/bank-transfer payments, dunning, refunds, payouts | Ruben, Sophie (AR) | CSV exports (customers, subscriptions, invoices, invoice line items, charges, refunds, credit notes, payouts, itemised balance change) and the invoice and credit-note PDFs of the period as Stripe renders them (`XXXXXXXX-0001`) | `cus_…` and the name typed at checkout; one customer pays for three CRM companies; one company has two `cus_` |
| `Contabilidad - Exact Online` | Exact Online | Ledger, receivables, payables, VAT | Ruben, Femke, the accountant | Grootboekmutaties 2026 (with the opening balance), debiteuren, crediteuren, verkoopboek and inkoopboek 2026, openstaande posten at each month end (Jun–Nov), BTW returns Q2 and Q3 2026 (PDF) | Exact debtor number (20001…) and the legal name |
| `Contratos - DocuSign` | DocuSign | Signing | Milan (legal), Lotte, Sanne | One folder per completed envelope: the signed documents (Subscription Agreement, Order Form, Verwerkersovereenkomst / DPA) and the Certificate of Completion (`Summary.pdf`); one declined envelope | Legal name, KvK/VAT number, envelope ID (GUID) |
| `Correo - Gmail` | Google Workspace | Customer mail, notices, invoices from suppliers, Stripe notifications, legal | finance@ (Ruben, Sophie), Lotte Mulder, Eva Meijer, Milan van Dijk | Four mailboxes in Google Takeout format (.mbox) plus one .eml per message | E-mail domain and signature |
| `Archivos - Google Drive` | Google Drive | Customer folders (implementation plans, QBRs), quotes, finance sheets, board and HR (restricted) | CS, sales, finance, management | Docs (.docx), Sheets (.xlsx), Slides exported to PDF | Trade names and nicknames |
| `Mensajería - Slack` | Slack (Business+) | Day-to-day: deals won, escalations, billing questions, renewals | Everyone | Workspace export: `channels.json`, `users.json`, `dms.json`, one folder per channel with one JSON per day (`ts`, `user`, `text`, threads, reactions, mentions, edits, shared files, bot messages from HubSpot, Stripe, DocuSign and the deploy bot) | Nicknames ("Eemhorst", "Waalhaven", "de Kroon") |
| `Llamadas de venta - Zoom` | Zoom cloud recordings | Renewal, upsell and churn calls | AEs and CSMs | Transcripts (`.vtt`) and the call notes written afterwards (`.docx`) | Names said aloud |

## 6. Who does what

1. **Selling.** Daan Smit's AEs (Kevin Bosman, Fleur van der Linden, Tim Verhoeven for DACH) send a quote from Drive, negotiate, and send the Order Form through DocuSign. Lotte Mulder approves discounts over 10% and signs Order Forms; Sanne de Vries signed the Subscription Agreements until 2022. Milan van Dijk owns the contract templates and signs the DPAs.
2. **Setting up billing.** The AE creates the customer and the subscription in Stripe (or asks finance to) after signature. Nothing checks the Order Form against Stripe.
3. **Renewals.** HubSpot creates a renewal deal 120 days before each term end; the CSM (Thijs de Boer, Mehmet Yildiz, Lisa van Leeuwen) runs the renewal call and closes the deal. Tacit renewals need no new Order Form.
4. **Indexation.** Every month Ruben Janssen updates the Stripe prices of the customers whose anniversary comes up, from the sheet *Indexatie 2026* in Drive.
5. **Collections.** Stripe retries failed payments and sends reminders; Sophie Brouwer chases the rest by e-mail and posts in `#finance-ops`.
6. **Accounting.** The connector books Stripe into Exact; Ruben books purchases, payroll, the deferral and the quarterly VAT return; the accountant reviews the return.

## 7. The story of the period (ground truth events)

| Date | Event |
|---|---|
| 1 Jun 2026 | Van Wijk renews with its 20% first-year coupon still on (T05). Traunsee indexed above its cap (T11). Revalidatie Twente-Zuid goes live |
| 4–18 Jun | Eemhorst escalations: rosters not published after a CAO rule change |
| 9 Jun | Outage while Polderpop sets up its festival; Lotte grants two free months on 24 Jun (T22) |
| 12 Jun | Hotelgroep Duinrand gives notice by e-mail (end 31 Aug); renewal closed lost, billing continues (T06) |
| 1 Jul | Kleine Reus goes live without its 12% discount (T04). Lindewaerde not indexed (T10). Lindeboom ramp not applied (T23) |
| 3 Jul | Eemhorst subscription set to cancel at period end after an angry e-mail |
| 14 Jul | Vechtstreek upsell signed; never reaches Stripe (T07) |
| 24 Jul | Hotel Am Stadtpark Münster declines the DPA envelope (T21) |
| 4 Aug | Kuipers pays the July invoice to the bank account, not to Stripe (T27) |
| 20 Aug | Verbeek gives notice after the deadline; Milan answers that the contract has renewed (T16) |
| 27–31 Aug | Eemhorst signs a 24-month renewal; the Stripe subscription ends on 31 Aug (T01) |
| 1 Sep | DC Moerdijk-Zuid goes live; implementation billed twice (T14). Hoekstra not indexed (T10) |
| 3 Sep | Logistiek Antwerpen Haven complains about Dutch VAT on its invoices (T20) |
| 15 Sep | Brandsma upsell, prorated (T13) |
| 18–24 Sep | Waalhaven reports double billing; two refunds, only one with a credit note (T03, T19) |
| 1 Oct | Stripe→Exact connector down from 30 Sep 23:40 to 1 Oct 09:20: 12 invoices never reach Exact (T17). Rheinaue not indexed (T10). De Kroon indexed on a fixed price (T12) |
| 6–15 Oct | De Gouden Leeuw bankrupt; invoices marked uncollectible in Stripe, still open in Exact (T08) |
| 1 Nov | Glansrijk not indexed (T10). Kristal Schoonmaak goes live |
| 12 Nov | Wachtpost escalation; renewal on 1 Jan 2027 but HubSpot says 31 Mar 2027 (T15) |
| 30 Nov | End of data |

The 28 traps are in `verdad/hechos.csv` and explained in `_CONTROL/trampas_*.md`.

## 8. Volumes to generate

| Item | Target |
|---|---|
| HubSpot exports | 6 CSV: 116 companies (108 customers + 8 prospects), 353 contacts, 297 deals, 337 line items, 142 tickets, 966 activities |
| Stripe exports | 9 CSV (period Jun–Nov 2026 for transactions; current state for customers and subscriptions) |
| Stripe PDFs | 215 invoices and 2 credit notes of the period (217 PDFs) |
| Exact Online | 5 workbooks, 6 month-end open-item lists, VAT return and ICP listing for Q2 and Q3 (4 PDFs): 15 files |
| DocuSign | 108 onboarding envelopes (Subscription Agreement + Order Form + DPA + certificate; Münster without DPA), 19 upsell and renewal Order Forms with their certificates, 1 declined envelope: 471 PDFs |
| Gmail | 457 messages in 4 mailboxes: 4 .mbox and 533 .eml (79 messages are in two mailboxes); 53 noise messages (11.6%) |
| Drive | 89 files: 9 implementation plans and 9 kick-off minutes (new customers), 22 QBR decks (11 accounts, Q2 and Q3), 34 quotes with versions, price lists 2025 and 2026, MRR sheet, budget 2026, indexation sheet, renewals tracker, board decks, minutes and cap table, salary files, contract templates |
| Slack | 13 channels and 4 DMs, 12,762 messages (≈ 94 per business day, 62–153), 1,199 day files + 4 workspace files; the story's messages sit among bots, engineering, support, sales, CS and off-topic chatter |
| Zoom | 17 calls (22–55 minutes, 4,331 cues; QBR/annual review 53–55, kick-off/uitbreiding 50–52, verlenging/onderhandeling 34–41, exit/opzegging/klacht/escalatie 22–29): transcript + notes (34 files) |
| **Total** | **2,581 files: ≈ 1,350 documents and ≈ 1,230 export files (mostly Slack day files)** |

## 9. What it tests in Talonic

- **Contracts vs renewals vs collections.** Every signed Order Form against the Stripe subscription, the renewal deal in HubSpot and the payment.
- **The identity gap.** The same customer has a HubSpot `Record ID`, one or two `cus_`, and one or two Exact debtor numbers, each with its own name; one Stripe customer pays for three HubSpot companies.
- **Sample question.** "¿Qué clientes renovaron en HubSpot pero no tienen el cobro en Stripe?" The exact answer (6 renewals: 3 overdue or never invoiced, 3 not yet due) is in `preguntas_y_respuestas.md`.
- **Personas.**
  - Femke (A): renewals and upsells that are signed but not billed or collected.
  - Eva (B): renewals in the next 90 days with escalations or unpaid invoices.
  - Milan (C): indexation clauses not applied.
- **Permissions.**
  - Salary data and the cap table must not reach Sales & CRM.
  - Slack DMs must not reach Finance.

## 10. Open points

- **Ingestion formats, to confirm.** .mbox or .eml for Gmail. Stripe PDFs: Stripe has no bulk download, so here they are the period's invoices only.
- **People outside the org chart.** Eight team members are named because they write mail and Slack (`verdad/personas.csv`, `in_org_chart = false`): AR clerk, three AEs, two CSMs, an implementation consultant and a support engineer.
- **Bank statements are not handed over.** The bank journal in Exact is the only view of the bank.
- **Volume.** Extending to 12 months needs only the period parameter; DocuSign stays the same size.
