# 01 · Brote Sur Comunicación S.R.L. — Company profile (ficha)

> Fictional company for Talonic's synthetic test bench. Batch 1 ("The extremes").
> This file lives in `_CONTROL` and is **never uploaded to Talonic**. It is the spec that the ground truth (`_CONTROL/verdad`) and everything in `DATOS` are generated from.
> Owner: Martin · Version 1.2 · 8 Dec 2026 (extended plan §11 generated) · figures match the generated truth in `verdad/`
> Org chart and onboarding personas: `_CONTROL/organigrama_y_personas.md`

## 1. At a glance

| | |
|---|---|
| Legal name | Brote Sur Comunicación S.R.L. |
| Tax ID (CUIT) | 30-71584236-6 (fictional; valid check digit) |
| VAT status | Responsable Inscripto (IVA). Ingresos Brutos: CABA, local taxpayer |
| Address | Gorriti 4870, 2° piso, C1414 Ciudad Autónoma de Buenos Aires |
| Founded | 2016, by Valeria Ponce and Tomás Ledesma (50/50 partners) |
| Sector | Communications agency: branding, social media, campaigns, content production |
| Employees | 15 (all named in the org chart) |
| Revenue 2025 | ARS 708.9 million net of VAT (≈ USD 566k at the average 2025 rate) |
| Currency | ARS. Export work billed in USD and EUR |
| Fiscal year | Calendar year (1 Jan – 31 Dec) |
| Language | Spanish (Rioplatense: "vos", informal email tone). Two foreign clients write in English |
| Formats | Dates DD/MM/YYYY · numbers 1.234.567,89 · "$" means ARS, "US$" or "USD" means dollars |
| Data period | 1 Jan 2025 – 30 Nov 2026 (23 months). "Today" in the fiction is 7 Dec 2026 |

## 2. What the company does

- **Retainers (≈ 59% of revenue).** A fixed monthly fee for social media management, creative support and reporting. Signed contract, billed in the first 5 business days of each month.
- **Projects (≈ 30%).** Rebrandings, campaigns, packaging and websites. Quoted with a proposal (Google Docs exported to PDF). Billed 50% up front and 50% on delivery. Most clients accept by email; there is no signed contract.
- **Export work (≈ 9%).** Design and content for two foreign clients, billed with Factura E in USD or EUR. Paid by wire to the bank account.
- **Media pass-through (≈ 2%).** For some campaigns Brote Sur pays the ad platforms with its own card and re-bills the spend to the client plus a 10% fee.
- **Indexation.** Argentina has monthly inflation, so retainer contracts adjust by CPI (IPC, INDEC):
  - Most retainers adjust every quarter (January, April, July, October).
  - Lácteos del Plata adjusts every six months (January, July).
  - Fundación Puentes Verdes has a fixed annual fee.
  - The CPI series is fictional, close to the real trend: 2–3% a month in 2025, 1.5–2% in 2026.
- **Seasonality.** Peaks in March (wine harvest campaign), August (spring/summer launches) and November–December (end-of-year campaigns). January is quiet.

## 3. Customers (22)

Invoice letter depends on the client's tax status: **A** to VAT-registered companies, **B** to VAT-exempt entities or individuals, **E** for exports.

| Code | Client | Type | Invoice | Notes for the story |
|---|---|---|---|---|
| R1 | Lácteos del Plata S.A. (Córdoba) | Retainer | A | Largest client, ≈ 25% of revenue. Pays at 60 days. Withholding agent: deducts VAT, income-tax and gross-income-tax withholdings, so it pays **less than the invoice** and emails withholding certificates (PDF). Indexes every six months. |
| R2 | Bodega Cuesta Alta S.A. (Mendoza) | Retainer from Mar 2025 | A | Won with the 2025 wine harvest campaign. |
| R3 | Grupo Ribera Desarrollos S.A. | Retainer + launches | A | Real estate. Heavy media pass-through. |
| R4 | Ferretería Industrial Ombú S.A. | Retainer until Jul 2026 | A | Gives 30 days' notice in June 2026. |
| R5 | Tienda Maleva S.R.L. | Retainer | A | Fashion e-commerce. Late payer. Often pays through a Mercado Pago link from the owner's personal account (Martina Quiroga), not the company's. |
| R6 | Clínica Sonrisa Norte S.R.L. | Retainer | A | Small, always on time. |
| R7 | Cervecería Lupular S.R.L. | Retainer from Sep 2025 | A | Craft brewery. |
| R8 | Fundación Puentes Verdes | Retainer | B | NGO, VAT-exempt. 50% discount, fixed annual fee. |
| X1 | Northfield Outdoor Co. (Denver, USA) | Export projects | E (USD) | English. Pays by wire to the bank; the payment is **not in Mercado Pago**. |
| X2 | Mar Abierto Estudio S.L. (Valencia, Spain) | Export projects | E (EUR) | Small, two projects. |
| P1–P12 | Project clients | Projects | A or B | Laboratorios Andina Farma S.A., Hotel Boutique Alameda S.A., Cooperativa Agrícola La Unión Ltda., Estudio Ferrari & Asociados, Turismo Glaciar S.R.L., Café Tostadero Alfaro S.A.S., Gimnasios Pulso S.A., Editorial Cometa S.R.L., Kunan Tech S.A.S., Colegio Bilingüe Los Aromos (B), Martín Echeverría (individual, B), Distribuidora Norte Grande S.A. (disputes an invoice, see section 7). |

## 4. Suppliers (≈ 35)

- **Freelancers (≈ 14).** Photographer, illustrator, motion designer, web developer, retoucher, voice-over and translator. Small taxpayers ("monotributistas") who send a Factura C by email and are paid by Mercado Pago transfer on Fridays.
- **Production (≈ 4).** A video production company (Factura A), a print shop and catering for shoots.
- **Office (≈ 5).**
  - Landlord: an individual who issues Factura C.
  - Building expenses.
  - Internet provider.
  - Cleaning.
- **Professional services (2).** An external accountant who files the monthly VAT and gross-income-tax returns from Colppy, plus an occasional lawyer.
- **Platforms (≈ 10).** Workspace, design software, ad platforms and the like.
  - They are paid with the company card.
  - They appear **only as names in card and accounting lines**.
  - No document imitates a real company's invoice.

## 5. Systems and what each one hands over

The company hands over only what is listed here, in `DATOS`. It has a bank account, used for foreign wires and taxes, but **does not hand over bank statements**. There is no CRM: client knowledge lives in email, Drive and spreadsheets.

| Folder in `DATOS` | System | Used for | Main users | What is handed over | How clients are identified |
|---|---|---|---|---|---|
| `Facturacion - ARCA/Emitidas` and `Recibidas` | ARCA, the tax agency's online invoicing service (*Comprobantes en línea*) | Issuing and receiving e-invoices | Carolina, Luciano | One PDF per invoice (CAE number and QR code): issued ones from ARCA, freelancers' from ARCA, companies' from their own systems; ≈ 28% of received invoices have no PDF. Plus the *Mis Comprobantes* export (Excel) for issued and received invoices | CUIT and the full legal name as registered, in capitals (e.g. "LACTEOS DEL PLATA SOCIEDAD ANONIMA") |
| `Contabilidad - Colppy` | Colppy | Bookkeeping; invoices are **re-typed by hand** from ARCA | Carolina, external accountant | Excel exports: clients, suppliers, sales, purchases, collections, payments, journal, and the trial balances at 31 Dec 2025 and 30 Nov 2026 | Colppy client code (CLI-001…) and a short trade name ("Lácteos del Plata") |
| `Pagos - Mercado Pago` | Mercado Pago | Collecting (transfers to the company's CVU, payment links) and paying freelancers | Carolina, Luciano | Monthly account statements (CSV): date, operation ID, type, counterparty, gross amount, fee, net amount | Payer name as the payer's account shows it: sometimes the company, sometimes a person. CUIT only on some transfers |
| `Correo - Gmail` | Google Workspace mail | Everything: proposals, approvals, invoices from freelancers, withholding certificates, disputes | Valeria, Carolina (administracion@), Julieta | Three mailboxes in Google Takeout format (.mbox), plus individual .eml files if ingestion prefers | Email domain and signature (e.g. @lacteosdelplata.com.ar) |
| `Archivos - Google Drive/Clientes` | Drive | One folder per client: briefs, deliverables, reports | Account team | Docs, Slides and PDFs | Nicknames ("Lácteos", "Ribera", "Maleva") |
| `Archivos - Google Drive/Propuestas y presupuestos` | Drive | Proposals and quotes | Julieta, Agustina, Facundo | Google Docs exported to PDF, some with v2 and v3 versions | Client name as written by the salesperson |
| `Archivos - Google Drive/Contratos` | Drive | Company records, client contracts and purchase orders, supplier and freelance agreements, office lease, insurance | Valeria, Carolina | Signed scans, digitally signed PDFs, drafts in .docx, unsigned versions next to signed ones | Full legal name and CUIT; folder names use nicknames |
| `Archivos - Google Drive/Administración` | Drive | Payroll (payslips, F.931 and its VEP), tax returns and payment slips (VAT, gross income, SICORE, income tax), signed 2024 and 2025 financial statements with the auditor's report, fixed-asset register, HR files (ART, group life, income tax on wages F.572/F.1357, holidays, medical certificates), withholding certificates, card statements, bank documents, office services, petty cash, registrations and internal policies | Carolina, Luciano, the external accountant (Sarmiento & Galván) | PDFs: digital from the payroll software, the tax portal and the providers, scans for anything signed, phone photos of receipts | CUIT, CUIL and payroll number (*legajo*) |
| `Archivos - Google Drive/Planillas` | Google Sheets | The real control panel of the business | Carolina, Luciano, Valeria | Excel exports (see below) | Nicknames that differ from sheet to sheet |
| `Archivos - Google Drive/Comercial` | Drive | Agency credentials and case studies | Julieta | PDFs (deck and documents) | Trade names |
| `Reuniones - Google Meet` | Google Meet | Weekly status calls with retainer clients, internal meetings | Account team, partners | Automatic meeting notes and transcripts (Docs exported to .docx) | Names said aloud and the attendee list |

**Spreadsheets (`Planillas`):**
- **Cobranzas 2025.** Kept by Carolina: one tab per month, one row per client.
- **Cobranzas 2026.** Kept by Luciano from March 2026: one row per invoice, with different column names and nicknames.
- **Horas por cliente.** A weekly time log. Filled in unevenly: some weeks are missing.
- **Ajustes IPC.** The CPI indexation calculation for each retainer.
- **Tarifario 2025 and 2026.** Rate cards.
- **Media pass-through.** Ad spend to re-bill.
- **Presupuesto 2026.** The 2026 budget.
- **Aportes sindicales.** Union dues (FAECYS and union fee) per month and employee.
- **Gestión.** Valeria's monthly management report (budget vs actual, collections, cash, overdue invoices); partners only.

## 6. Who does what

Names refer to the org chart.

1. **Selling.**
   - Julieta Sosa and her account executives write proposals and send them from Gmail.
   - Valeria Ponce approves any proposal over ARS 10 million.
   - The client accepts by replying to the email ("dale, avancemos").
2. **Billing.**
   - Carolina Méndez issues the invoice in ARCA.
   - She then types it into Colppy by hand.
   - Retainers are billed in the first 5 business days; projects 50/50.
3. **Collections.**
   - Most clients transfer to the Mercado Pago CVU; small clients pay with a payment link and the fee is deducted.
   - Big clients withhold taxes and email the certificates.
   - Luciano Ferreyra (from March 2026) tracks what is collected in *Cobranzas 2026*.
4. **Paying suppliers.**
   - Freelancers email a Factura C.
   - Carolina pays by Mercado Pago transfer on Fridays.
   - Platforms are charged to the card.
5. **Accounting and taxes.** Each month Carolina sends Colppy reports to the external accountant, who files VAT and gross-income tax.
6. **Delivery.**
   - Tomás Ledesma's creative team produces the work.
   - The team logs hours in *Horas por cliente*.
   - Weekly Meet calls with each retainer client.

## 7. The story of the period (ground truth events)

| Date | Event |
|---|---|
| Jan 2025 | Quarterly CPI indexation for retainers. Lácteos del Plata renews with **six-monthly** indexation. |
| Mar 2025 | Wins Bodega Cuesta Alta (wine harvest campaign, then a retainer from April). |
| Jun 2025 | First Northfield Outdoor project (USD, Factura E), paid by wire after 45 days. |
| Aug 2025 | Tienda Maleva starts paying late, part of it from the owner's personal account. |
| Sep 2025 | Cervecería Lupular signs a retainer. |
| Nov 2025 | Distribuidora Norte Grande disputes a project invoice (late delivery). Partial credit note in December. |
| Mar 2026 | Luciano Ferreyra joins and starts *Cobranzas 2026* with a new structure. |
| Apr 2026 | Grupo Ribera launch campaign with heavy ad spend paid by Brote Sur, to be re-billed with a 10% fee. |
| Jun 2026 | Ferretería Ombú gives notice; its last retainer month is July 2026. |
| Sep–Nov 2026 | Tienda Maleva stops paying: three invoices over 60 days. |
| 30 Nov 2026 | End of data. |

**Seeds for traps (detailed in step 5, *Traps and questions*):**
- **Withholdings that look like partial payments.** Lácteos del Plata pays less than the invoice; the difference is covered by withholding certificates in Gmail and Drive.
- **A payment that is not in Mercado Pago.** Northfield pays by wire. The only evidence is an email and the Colppy entry.
- **A payer that doesn't match the client.** Tienda Maleva pays from Martina Quiroga's personal account.
- **Re-typing errors.** A few invoices typed into Colppy with a different amount, or never typed at all.
- **An invoice issued by mistake.** Ombú is billed for August 2026, then a credit note is issued.
- **Ad spend not re-billed.** Ribera Sur's media plan was ARS 18 million in two waves (April–May 2026). Only the first ARS 14 million is re-billed; the second wave (late May, ARS 4 million) never is.
- **Different nicknames.** The same client goes by different names in *Cobranzas 2025*, *Cobranzas 2026*, Colppy and ARCA.
- **Extended plan (`trampas_extendido.md`).** A card charge billed twice (Figma, September 2026); the office electricity still in the landlord's name (no VAT credit, not in *Mis Comprobantes*); the 2025 holiday schedule with 14 days for Ignacio Vera where the law and his signed notice say 21; and Norte Grande's supplier form with the office address Brote Sur left in 2024.

## 8. Volumes to generate

Status at 7 Dec 2026: **done** = generated in `DATOS` and checked against the books; **pending** = still to generate.

| Item | Target | Status |
|---|---|---|
| Issued documents in ARCA (invoices A, B and E, plus 4 credit notes) | 237 PDFs (original, duplicate and triplicate in one file) + *Mis Comprobantes Emitidos* 2025 and 2026 | done |
| Received invoices | 382 in *Mis Comprobantes Recibidos* 2025 and 2026; 274 PDFs (72%): freelancers from ARCA, companies in their own invoice design | done |
| Colppy exports | 9 files: 7 exports (journal ≈ 4,400 lines) and 2 trial balances | done |
| Mercado Pago | 23 monthly statements, ≈ 600 transactions | done |
| Spreadsheets (`Planillas`) | 8 workbooks | done |
| Contractual documents (`Contratos` + HR files) | 238 documents: company records, 10 retainers with addenda, POs and indexation notes, 27 suppliers, lease, insurance, HR | done |
| Payroll | 98 files: 23 months of payslips (two copies per page) and payroll summaries, 23 F.931 with their VEP | done |
| Tax returns and payments | 155 files: VAT (22 returns + filing receipts + VEP), gross income (22 + slips), SICORE (23), income tax 2024 and 2025 returns + 20 advances | done |
| 2025 financial statements | 2 files: the final digital version and the signed scan with the auditor's report | done |
| Freelancers' monotributo certificates | 28 | done |
| Withholding certificates received | 190 certificates in 92 files, each client in its own format (3 payments never saved, 1 saved twice) | done |
| Gmail | 1,967 messages in 1,305 threads, 3 mailboxes exported with Takeout: one .mbox per mailbox plus one .eml per message (2,137 .eml, because a message copied to two mailboxes is in both). 208 hand-written key threads (H01–H23, proposals and Valeria's approvals, briefs, contracts, POs, media plans, accounts), the administrative flow from templates (invoices sent and received, payment advices, the accountant, card statements, reminders) and ≈ 10% noise per mailbox | done |
| Drive: proposals | 70 PDFs, every version: 39 decks (Google Slides) and 31 documents (Google Docs), 682 pages; net totals equal `propuestas.csv` | done |
| Drive: client folders | 301 files: 169 content calendars (8 retainers, Jan 2025 – Nov 2026), 70 reports (63 monthly + 7 quarterly), 6 media plans, 31 briefs, 15 project trackers and 10 signed delivery notes; 958 PDF pages | done |
| Google Meet | 45 meetings, 90 .docx (Gemini notes + transcript) in each organizer's `Meet Recordings`: 12 key meetings (9–26 min) and 33 weekly status calls built from the content calendars (8–13 min) | done |
| Extended plan (§11) | 427 files (row 15 was done with the client folders) | done |
| **Total** | **4,194 files** | done |

## 9. What it tests in Talonic

- **First "wow" on informal data.** How fast Talonic gets there with no CRM, no bank data and everything in spreadsheets.
- **Collections without a bank.** Matching ARCA invoices to Mercado Pago payments, with tax withholdings, payment fees and payers who aren't the client.
- **Consistency between Gmail, Drive, Meet and ARCA.** What was promised against what was billed.
- **Permissions.**
  - The partners' private email (profit withdrawals, the partners' agreement) must not be visible to account executives.
  - Each account executive sees only their own clients.
- **Sample question.** "Which clients have invoices unpaid for over 60 days, and what do they add up to?" The exact answer goes in the answer key.

## 10. Open points

- **Extended plan, deviations from the first draft.** The ART premium is paid inside the F.931, so the monthly ART documents are premium statements, not invoices. Fibra Urbana and the cleaning company never send their invoice PDFs (ARCA trap §4), so `Servicios` holds their usage summaries and signed service sheets instead.

- **Ingestion formats, to confirm with Saurabh and Nastassia.** Takeout .mbox or individual .eml for Gmail, and Excel or CSV for the system exports.
- **One Talonic workspace per company,** to confirm.
- **Volume.** If ingestion cost is a concern, generate a light version first (Jul–Nov 2026 only) and then the full period.

## 11. Extended plan: what a real agency would also have

Added on 7 Dec 2026, after the contract samples were approved; **generated on 8 Dec 2026 (427 files)**. Rule for every row: amounts come from `fin.py` (the same books as Colppy, payroll and the statements), every third party is fictional, and real platforms, unions and agencies appear only as names in lines and sheets, never as a copy of their documents.

| # | Item | Where in `DATOS` | Volume | Ties to | What it adds for Talonic |
|---|---|---|---|---|---|
| 1 | Company card statements, monthly (fictional bank) | `Administración/Tarjeta` + Gmail | 23 PDFs | `gastos_tarjeta.csv`, the card payments in the journal | USD software at the card's rate plus the 30 % perception; the media spend to re-bill; a charge billed twice (trap) |
| 2 | Overdraft agreement and the bank's balance confirmation for the auditor | `Administración/Banco` | 3 PDFs | overdraft limit, current account at 31 Dec 2024 and 2025 | Proves the balance-sheet cash without handing over statements (statements stay out, by design) |
| 3 | Workers' compensation (ART): policy renewals, monthly premium statements (the premium is paid inside the F.931, code 312), coverage certificates with a waiver for clients' shoots; mandatory group life insurance | `Administración/RRHH/ART y seguro de vida` | 39 PDFs | `art_cuotas.csv`, the F.931 | Certificates asked for by clients before shoots and site visits |
| 4 | Income tax on wages: F.572 web (SiRADIG) and the 2025 annual settlement (F.1357) | `Administración/RRHH/Ganancias 4ta` | 18 F.572 + 11 F.1357 | `ganancias_4ta.csv`, the payslips | The annual tax equals what was withheld; the deductions explain why most staff pay nothing |
| 5 | Leave: holiday schedules 2025 and 2026, signed holiday notices (45 days, LCT), medical certificates | `Administración/RRHH/Vacaciones` | 2 + 18 + 12 | `vacaciones.csv`, `licencias_medicas.csv` | Days on the schedule vs the law and the signed notice (one mismatch as a trap) |
| 6 | Union dues, monthly summary sheet only | `Planillas` | 1 workbook | the union payments in the journal | Real unions appear only as names |
| 7 | Office services: rent (copies of the landlord's Factura C), building fees, electricity (still in the landlord's name: trap), internet usage summaries and cleaning service sheets | `Administración/Servicios` | 90 PDFs | received invoices, `expensas.csv`, `luz.csv`, payments | The internet and cleaning invoices themselves stay only in *Mis Comprobantes* (ARCA trap §4 unchanged) |
| 8 | Petty cash: monthly reports with phone photos of the receipts (taxis, couriers, catering) | `Administración/Caja chica` | 23 workbooks + 128 receipts | `caja_chica.csv`, the cash entries in the journal | Small, messy, handwritten amounts; two vouchers without receipt |
| 9 | Fixed-asset register and the 2019–2023 equipment invoices (no purchases in 2024–2026: the cash-flow statements show none) | `Administración/Contabilidad/Bienes de uso` | 1 workbook + 13 PDFs | `bienes_de_uso.csv`, Anexo I: 7.27M → 3.48M | Depreciation that ties to the balance sheet |
| 10 | Signed 2024 financial statements and Colppy trial balances (31 Dec 2025 and 30 Nov 2026) | `Administración/Contabilidad`, `Contabilidad - Colppy` | 3 files | `balance.csv`, Acta 22 | Comparatives that tie year on year |
| 11 | Brote Sur's own registrations: ARCA registration, MiPyME certificate, CABA gross-income registration, bank account certificate (CBU), CUIT with fiscal address, supplier form template | `Administración/Inscripciones` | 6 PDFs | `empresa.json` | Attached to every supplier onboarding at clients |
| 12 | Supplier onboarding at large clients (forms that Brote Sur filled in) | `Contratos/Clientes/<client>/Alta proveedor` | 5 | Lácteos, Ribera, Norte Grande, Kunan, Northfield | The same data typed by others; Norte Grande's has the old office address (trap) |
| 13 | Internal policies: expenses and petty cash, use of equipment, remote work, approval limits (the ARS 10M rule), purchasing | `Administración/Políticas` | 5 docs (3–4 pages) | §6 who does what | A written rule that some emails break |
| 14 | Agency credentials deck and two case studies | `Comercial` | 3 PDFs | real projects in `proyectos.csv`, client reports | Claims (results, clients) that can be checked |
| 15 | Monthly content calendars per retainer client (**done** with the client folders, §8) | `Clientes/<client>/Grillas` | 169 workbooks | the scope of each retainer | Deliverables promised vs produced vs billed |
| 16 | Monthly management report (budget vs actual), by Valeria for the partners | `Planillas/Gestión` | 23 workbooks | `Presupuesto 2026`, the journal | A partners-only document (permissions test) |
| 17 | Bank statements | — | — | — | **Still not handed over**: this is part of the test design (§9) |

**What changed in the books:** the building fees (paid by transfer), the electricity (direct debit) and the petty cash (imprest fund of ARS 185,000, raised to 300,000 in January 2026) are now posted in the Colppy journal, so the 2025 statements changed: pre-tax profit 53.4M, income tax 13.4M, net profit 40.1M, and the unused income-tax credit is now 6.02M. The 2024 comparative did not change. One card charge (Figma, September 2026) was added to `gastos_tarjeta.csv` as a trap.
