# 01 · Brote Sur Comunicación S.R.L. — Ground truth (`verdad`)

> **Never uploaded to Talonic.** This folder is the answer key: what really happened in the company, from which every document in `DATOS` is generated and against which Talonic's answers are checked.
> Spec: `../ficha.md` (v1.1). Org chart and personas: `../organigrama_y_personas.md`.

## How it is made

- Generator: `_COMUN/generadores/verdad_01_brote_sur.py` (helpers in `comun.py`). Python 3, standard library only.
- Deterministic: fixed seed, so running it again gives byte-identical files.
- Regenerate from the `EMPRESAS` folder: `python3 _COMUN/generadores/verdad_01_brote_sur.py`
- Then build every document in `DATOS`: `python3 _COMUN/generadores/datos_01_brote_sur.py --clean` (about 3 minutes; two runs give byte-identical files, and a step run on its own gives the same bytes as in the full run).
- `organigrama.csv` / `organigrama.json` come from `_COMUN/generar_organigramas.py`, not from this generator.
- The documents in `DATOS` and the later tables (contracts, payroll, taxes, statements, monotributo) come from the `_COMUN/generadores/d01` package. Its single financial core is `fin.py`: the Colppy journal, the payslips, the F.931, the tax returns and the financial statements all post the same amounts, so every figure can be traced from one document to another.

## Conventions

- CSV in UTF-8 with BOM (opens directly in Excel), comma separator, dot as decimal mark, dates `YYYY-MM-DD`.
- Lists inside a cell are joined with `|`.
- Money in ARS unless a `moneda` column says USD or EUR. Amounts are net of VAT unless the column says `total` or `iva`.
- Client codes: `R1–R8` retainers, `X1–X2` export, `P1–P12` projects. People use the org-chart IDs (`bs01`…).
- Period: 1 Jan 2025 – 30 Nov 2026. "Today" in the fiction is 7 Dec 2026.

## Key answers

| Question | Answer |
|---|---|
| Revenue 2025 (net, invoices minus credit notes) | ARS 708,891,255: retainers 419.7M, projects 210.2M, export 64.6M, media re-billing 16.7M (≈ USD 566k) |
| Clients with invoices unpaid for more than 60 days at 30 Nov 2026 (sample question) | 4 invoices, ARS 33,267,200: Tienda Maleva (R5) three invoices of Jul, Aug and Sep 2026 = 15,480,200 (July already reduced by a 1,000,000 payment "a cuenta"); Kunan Tech (P9) final project invoice = 17,787,000 |
| Ad spend not re-billed | Ribera Sur (M-05): ARS 18M spent, 14M re-billed, 4M never re-billed |
| Invoices issued by mistake | 3 (see `comprobantes_emitidos.error`): Sonrisa Norte at the old fee, Puentes Verdes Factura A, Ombú after the contract ended |
| Sales in the signed 2025 financial statements | ARS 708,791,255: **100,000 less than ARCA** because the books come from Colppy, where FA 00003-00001345 was typed with a net 100,000 short |
| 2025 financial statements, headline figures | Assets 216,262,490.43; liabilities 58,421,877.91; equity 157,840,612.52; pre-tax profit 53,419,968.23; income tax 13,354,992.06; net profit 40,064,976.17 (`balance.csv`). Since the extended plan the books include building fees, electricity and petty cash; the 2024 column did not change |
| VAT returns that don't match ARCA | 4 months (08/2025, 06/2026, 07/2026, 10/2026): the return was built from Colppy (`trampas_extras.md` §2) |
| Unused income-tax credit | 2025 return: credit of ARS 6,019,684.89, while the 2026 advances (Jun–Nov, 3,713,511.74) were still paid in cash |
| Freelancer who should have moved up a monotributo category | Diego Rodríguez (S09): category D (cap 29,390,242.97) but billed Brote Sur 30,684,000 between Jul 2025 and Jun 2026 |
| Social-security debt at 31 Dec 2025 (auditor's report) | ARS 16,786,876.00 = the December 2025 F.931, paid 12 Jan 2026 |
| Withholdings with no certificate in Drive | 3 payments, 4 certificates, ARS 335,196.60: Grupo Ribera 06 Oct 2025 (Ganancias 91,056.60 + IIBB 69,300.00, payment order 0001-00019973), Bodega Cuesta Alta 30 Oct 2025 (IIBB 82,350.00) and 30 Jun 2026 (IIBB 92,490.00). Lácteos' payment advice of 5 Jan 2026 is saved twice (`retenciones_documentos.csv`) |
| Received invoices with no PDF | 108 of 382: they exist only in *Mis Comprobantes Recibidos* (three direct-debit suppliers never send one) |
| Retainer pieces planned vs published (Jan 2025 – Nov 2026) | 2,926 planned, 2,913 published: 11 paused at Tienda Maleva from 16 Nov 2026 (November billed in full, FA 1483, unpaid) and 2 Sonrisa Norte pieces of July 2025 not approved in time (published in August). Plus 111 campaign pieces billed with their projects (`entregables.csv`) |
| Email | 1,967 distinct messages in 3 mailboxes (2,137 .eml): 170 are in more than one mailbox; 1,081 of 1,087 distinct attachments are byte-identical to a file elsewhere in `DATOS`; the other 6 (3 Northfield remittances, Ribera's payment order with 2 certificates, 2 scanned Cuesta Alta certificates) exist only in the mail |
| Client margins, H1 2026 (MEET-10, said only in the meeting) | Target 45%: Lácteos −8.5%, Cuesta Alta 17.0%, Ribera 17.5%, Ombú 42.1%, Maleva 44.0% (38.7% with the cost of collecting), Lupular 45.0%, Puentes Verdes 45.3%, Sonrisa Norte 46.1% |
| Card charge billed twice (extended plan) | Figma Professional, September 2026 statement (8 and 9 Sep, USD 75 each): ARS 155,181.98 paid twice, never disputed (`gastos_tarjeta.csv`, column `nota`) |
| Electricity (extended plan) | Still in the landlord's name: 12 bimonthly Factura B to BENEGAS RAUL HERNAN, 11 debited by 30 Nov 2026 for ARS 6,262,303.24 (2025: 2,826,244.82); not in Mis Comprobantes, VAT not credited (`luz.csv`) |
| Building fees 2025 (extended plan) | ARS 2,825,781.64 paid (ordinary fees of UF 6 only, including a 7,456.61 surcharge in Aug 2025); extraordinary works paid by the landlord (`expensas.csv`) |
| Holiday days, Ignacio Vera, period 2025 (extended plan) | 21 days (signed notice; 5 years' seniority at 31 Dec 2025); the 2025 schedule wrongly says 14 (`vacaciones.csv`) |
| Supplier onboarding form with outdated data (extended plan) | Distribuidora Norte Grande (27 Aug 2025): fiscal address Thames 1820, 3° B, the office before Feb 2024 |
| Bank balance confirmations (extended plan) | Current account ARS 109,439,163.02 at 31 Dec 2024 and 130,199,157.85 at 31 Dec 2025; overdraft facility of 60M unused |
| Fixed assets (extended plan) | 16 items, origin 21,430,000; net 7,266,000 at 31 Dec 2024 and 3,478,000 at 31 Dec 2025 (= Anexo I); BU-007 to BU-012 fully depreciated (`bienes_de_uso.csv`) |
| 2024 financial statements (extended plan) | Net profit 2024 40,270,176.15 (= comparative of 2025); 2023 27,216,804.88; auditor's report 4 Apr 2025, CPCECABA legalization 10 Apr 2025 |
| Reels delivered to Lácteos del Plata vs contract | 8 a month from March 2026 (contract: 6), with no fee change: agreed in the meeting of 24 Feb 2026 (MEET-06, H11), no addendum |

More totals in `_resumen.json`. Traps in contracts: `../trampas_contratos.md`; in the extended plan (card, bank, services, petty cash, HR, onboarding forms): `../trampas_extendido.md`; the answer key with 22 questions: `../preguntas_y_respuestas.md`; in payroll, taxes, statements and monotributo: `../trampas_extras.md`; in ARCA invoices and withholding certificates: `../trampas_arca_retenciones.md`; in proposals: `../trampas_propuestas.md`; in client folders (content calendars, reports, media plans, project documents): `../trampas_clientes.md`; in Gmail and Meet: `../trampas_gmail_meet.md`.

## Tables

| File | Rows | What it holds |
|---|---|---|
| `empresa.json` | — | Company identifiers, points of sale, Mercado Pago account, period |
| `clientes.csv` | 22 | Clients with every name they go by (ARCA, Colppy, the two Cobranzas sheets, Mercado Pago payer), account owner, payment behaviour, withholding agent |
| `contratos_abono.csv` | 10 | Retainer contracts: start, end, signed date, initial fee, indexation rule, scope |
| `abonos_mensuales.csv` | 169 | The fee each retainer client owes each month, and which CPI adjustment produced it |
| `ipc.csv` | 30 | Fictional monthly CPI (index 100 = Jun 2024) used for indexation |
| `tipo_cambio.csv` | 470 | Daily USD/ARS and EUR/ARS rates (business days) |
| `proyectos.csv` | 31 | Projects: amount, accepted and delivered dates, billing scheme, status |
| `propuestas.csv` | 70 | Proposals sent (including v2/v3 versions), accepted, rejected or unanswered; who approved those over ARS 10M |
| `comprobantes_emitidos.csv` | 237 | Every ARCA document issued (Factura A/B/E, notas de crédito) with CAE, and how it ended: collected, withheld, credited, balance, status, error |
| `comprobantes_emitidos_lineas.csv` | 243 | Lines of the issued documents |
| `cobros.csv` | 223 | Every payment received: channel (Mercado Pago transfer, link, bank wire), payer name as it appears, fee, net, and the payer's reference (Lácteos: the last five digits of its SAP payment document; Andina Farma: its payment order; Ribera: the invoice number) |
| `cobros_aplicaciones.csv` | 223 | Which invoice each payment settles |
| `retenciones.csv` | 177 | Tax withholdings by the client, in payment order, with the certificate number in each agent's own series. Income tax: RG 830 régimen 94, 2% of the month's payments net of VAT minus the monthly non-taxable amount of ARS 67,170 (`minimo_no_sujeto`, used once per agent and month). Gross income: AGIP (CABA) agents, 1.5% from Brote Sur's rate in the AGIP register. VAT: RG 2854, 80% of the VAT on services |
| `proveedores.csv` | 27 | Suppliers: freelancers (monotributo, Factura C), production companies, office and services; `arca_name` is the name in the ARCA register, as *Mis Comprobantes* shows it (surname first, no accents, sometimes a middle name) |
| `comprobantes_recibidos.csv` | 382 | Supplier invoices received (ARCA *Mis Comprobantes* recibidos) |
| `pagos.csv` | 373 | Payments to suppliers |
| `gastos_tarjeta.csv` | 136 | Company card: software in USD and media spend; `nota` marks the September 2026 Figma charge billed twice |
| `pauta.csv` | 6 | Media pass-through campaigns: spend, re-billed, not re-billed |
| `mercado_pago_movimientos.csv` | 584 | The Mercado Pago account statement, with running balance and link to the payment or invoice |
| `horas.csv` | 11,426 | Weekly hours per person and client |
| `hechos_correo.csv` | 23 | Facts that live only in email; `confidencial` marks the partners' private mail. Each fact's thread is in `correos.csv` (column `hecho`). `buzon` is the mailbox of whoever handled it: for H11, H14, H15 and H16 that mailbox was not exported and the thread is seen through the copies |
| `reuniones.csv` | 45 | Meetings (Google Meet) and the fact each one records |
| `reuniones_documentos.csv` | 45 | Every meeting in `Reuniones - Google Meet`: date, time, client, organizer (whose `Meet Recordings` holds it), attendees as Meet shows them, minutes, words, the paths of the Gemini notes and the transcript, confidential, fact |
| `eventos.csv` | 16 | Timeline of the story |
| `organigrama.csv` | 15 | People, titles, reporting line and access level |
| `_resumen.json` | — | Totals and answers, recomputed on every run |
| `colppy_diferencias.csv` | 8 | Documents typed wrong into Colppy, or never typed (sales and purchases) |
| `contratos_documentos.csv` | 238 | Every contractual document in `Contratos` (company, clients, suppliers, office, HR): path, type, parties, dates, signed or not, trap |
| `contratos_proveedores.csv` | 162 | Supplier-side contract data: freelance agreements, quotes, delivery notes, supplier onboarding |
| `sueldos.csv` | 317 | One row per payslip (Dec 2024 – Oct 2026, monthly and SAC): gross, employee contributions, union, income tax withheld, net, employer contributions, pay date |
| `cargas_sociales_931.csv` | 23 | Monthly F.931 returns: filing date, due date, total, VEP number, headcount (total ARS 283,567,212.78) |
| `impuestos.csv` | 89 | Tax returns and payments: VAT (22), Buenos Aires gross income (22), SICORE wage-tax withholdings (23), income-tax returns 2024/2025 (2) and advances (20) |
| `balance.csv` | 26 | Balance sheet, income statement and cash flow, 2025 with 2024 comparatives, exactly as printed in the financial statements |
| `constancias_monotributo.csv` | 28 | Freelancers' monotributo certificates: issue date, category, annual cap, what Brote Sur paid them over the last 12 months, trap |
| `retenciones_documentos.csv` | 190 | Every withholding certificate (2025–2026 and the opening collections of Jan–Feb 2025) and the file in Drive that holds it, with the client's payment document; `nota` marks the 4 never saved and the 3 in a duplicated file |
| `propuestas_documentos.csv` | 70 | Every proposal PDF in `Propuestas y presupuestos`: path, deck or document, language, pages, currency, net total (equals `propuestas.csv`) and the one line without quantity (project management, or a negative discount in 5 proposals) |
| `clientes_documentos.csv` | 301 | Every file in `Clientes`: path, type (content calendar, report, media plan, brief, tracker, signed delivery note), client, project, period, pages or rows, retainer pieces planned and published, campaign pieces, reels, interactions, Instagram reach, followers; `nota` gives the report's send date or the plan's spend |
| `entregables.csv` | 3,037 | One row per piece in the content calendars: date, time, network, format, pillar, topic, owner, status (published, not approved, paused), campaign project, extra reel, carried over from the previous month, repost, reach, interactions, plays |
| `correos.csv` | 1,967 | One row per email message in `Correo - Gmail`: thread, position in the thread, date, from, to, cc, subject, attachments, the exported mailboxes that hold it (`buzones`, empty for 2 forwarded originals seen only quoted), Message-ID, type, related records (`ref`), fact, confidential, and a `nota` with the amounts and documents the thread settles |
| `saldos_iniciales_2024.csv` | 11 | Balances open at 31 Dec 2024 (6 client invoices, 4 supplier invoices, the December card statement) and when they were settled |
| `expensas.csv` | 23 | Building fees of Gorriti 4870, UF 6 (coefficient 8.42 %): consorcio total, ordinary fees paid by Brote Sur by transfer (account 5.1.2.15), extraordinary fees borne by the landlord, surcharge, payment date |
| `luz.csv` | 12 | Bimonthly electricity bills (Factura B in the landlord's name), consumption, VAT contained, direct-debit date; `en_libros` false for the November 2026 bill (due in December) |
| `caja_chica.csv` | 128 | Every petty-cash receipt: date, shop, receipt type, category, Colppy account, amount, who spent it; 2 vouchers without receipt; the monthly reimbursement is posted on the last business day |
| `bienes_de_uso.csv` | 16 | Fixed-asset register: invoice, date, origin value, useful life, depreciation 2024–2026, net values (ties to Anexo I) |
| `art_cuotas.csv` | 23 | ART premium per F.931 period (code 312, 1.80 % employees / 2.50 % intern) and group life (code 028), with the VEP that paid it |
| `vacaciones.csv` | 24 | Holiday blocks for periods 2025 and 2026: LCT days, dates, notice date (≥ 45 days), days shown in the schedule |
| `licencias_medicas.csv` | 12 | Medical certificates (sick leave, paid as usual) |
| `ganancias_4ta.csv` | 11 | Fiscal year 2025 income tax on wages per employee (F.1357): gross pay, deductions (incl. F.572), taxable base, tax = withheld |
| `extendido_documentos.csv` | 427 | Every file of the extended plan in `DATOS` with its type, date and the record it shows |
