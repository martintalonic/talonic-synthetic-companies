# 01 · Brote Sur Comunicación S.R.L.

> Fictional company, built to test [Talonic](https://talonic.com). Every company, person and figure in this folder is invented.

Buenos Aires communications agency founded in 2016 by Valeria Ponce and Tomás Ledesma. It does branding, social media, campaigns and content production for 22 clients. Most of its revenue is monthly social-media retainers (≈59%); the rest is projects (rebrands, campaigns, packaging, websites), work for two foreign clients billed in USD and EUR, and ad spend it pays by card and re-bills to the client with a 10% fee. Retainers are indexed to inflation (CPI) every quarter or half-year.

| | |
|---|---|
| Industry | Communications agency |
| Location | Buenos Aires, Argentina |
| Founded | 2016 |
| Employees | 15 |
| Revenue | ≈ ARS 709M (≈ USD 566k) |
| Customers | 22 |
| Suppliers | ≈ 35 |
| Currency | ARS |
| Document languages | Spanish |
| Period covered | Jan 2025 – Nov 2026 |
| Documents in `DATOS` | 4,194 files |

## Sources

Each folder in [`DATOS/`](DATOS) is one system, holding what that system exports. To rebuild this company in a Talonic workspace, connect each folder as the connector in the last column; **Upload** means Talonic has no connector for that system, so its files are uploaded. Full details per source: [`_CONTROL/ficha.md`](_CONTROL/ficha.md).

| Source | System | Files | Talonic connector |
|---|---|---|---|
| [Archivos - Google Drive](DATOS/Archivos%20-%20Google%20Drive) | Drive / Google Sheets | 1,417 (PDF, XLSX, JPG) | Google Drive |
| [Contabilidad - Colppy](DATOS/Contabilidad%20-%20Colppy) | Colppy | 9 (XLSX) | Upload |
| [Correo - Gmail](DATOS/Correo%20-%20Gmail) | Google Workspace mail | 2,140 (EML, MBOX) | Gmail |
| [Facturacion - ARCA](DATOS/Facturacion%20-%20ARCA) | ARCA, the tax agency's online invoicing service (*Comprobantes en línea*) | 515 (PDF, XLSX) | Upload |
| [Pagos - Mercado Pago](DATOS/Pagos%20-%20Mercado%20Pago) | Mercado Pago | 23 (CSV) | Upload |
| [Reuniones - Google Meet](DATOS/Reuniones%20-%20Google%20Meet) | Google Meet | 90 (DOCX) | Google Drive (Meet saves its transcripts there) |

### What each source holds

- **Archivos - Google Drive**
  - `Clientes` — *One folder per client: briefs, deliverables, reports.* Docs, Slides and PDFs
  - `Propuestas y presupuestos` — *Proposals and quotes.* Google Docs exported to PDF, some with v2 and v3 versions
  - `Contratos` — *Company records, client contracts and purchase orders, supplier and freelance agreements, office lease, insurance.* Signed scans, digitally signed PDFs, drafts in .docx, unsigned versions next to signed ones
  - `Administración` — *Payroll (payslips, F.931 and its VEP), tax returns and payment slips (VAT, gross income, SICORE, income tax), signed 2024 and 2025 financial statements with the auditor's report, fixed-asset register, HR files (ART, group life, income tax on wages F.572/F.1357, holidays, medical certificates), withholding certificates, card statements, bank documents, office services, petty cash, registrations and internal policies.* PDFs: digital from the payroll software, the tax portal and the providers, scans for anything signed, phone photos of receipts
  - `Planillas` — *The real control panel of the business.* Excel exports (see below)
  - `Comercial` — *Agency credentials and case studies.* PDFs (deck and documents)
- **Contabilidad - Colppy** — *Bookkeeping; invoices are **re-typed by hand** from ARCA.* Excel exports: clients, suppliers, sales, purchases, collections, payments, journal, and the trial balances at 31 Dec 2025 and 30 Nov 2026
- **Correo - Gmail** — *Everything: proposals, approvals, invoices from freelancers, withholding certificates, disputes.* Three mailboxes in Google Takeout format (.mbox), plus individual .eml files if ingestion prefers
- **Facturacion - ARCA**
  - `Emitidas and Recibidas` — *Issuing and receiving e-invoices.* One PDF per invoice (CAE number and QR code): issued ones from ARCA, freelancers' from ARCA, companies' from their own systems; ≈ 28% of received invoices have no PDF. Plus the *Mis Comprobantes* export (Excel) for issued and received invoices
- **Pagos - Mercado Pago** — *Collecting (transfers to the company's CVU, payment links) and paying freelancers.* Monthly account statements (CSV): date, operation ID, type, counterparty, gross amount, fee, net amount
- **Reuniones - Google Meet** — *Weekly status calls with retainer clients, internal meetings.* Automatic meeting notes and transcripts (Docs exported to .docx)

## Why it is in the test set

- **What it tests:** How fast the first "wow" shows up on informal data.
- **What makes it hard:** No bank, no CRM: everything is informal and lives in spreadsheets.
- **Sample question:** “Which clients have invoices unpaid for over 60 days, and what do they add up to?”

## What is in this folder

- [`DATOS/`](DATOS) — the documents, one folder per system, as each system exports them.
- [`_CONTROL/ficha.md`](_CONTROL/ficha.md) — full company profile.
- [`_CONTROL/verdad/`](_CONTROL/verdad) — the ground truth: what really happened, as CSV tables (its README explains each one).
- [`_CONTROL/trampas_arca_retenciones.md`](_CONTROL/trampas_arca_retenciones.md), [`_CONTROL/trampas_clientes.md`](_CONTROL/trampas_clientes.md), [`_CONTROL/trampas_contratos.md`](_CONTROL/trampas_contratos.md), [`_CONTROL/trampas_extendido.md`](_CONTROL/trampas_extendido.md), [`_CONTROL/trampas_extras.md`](_CONTROL/trampas_extras.md), [`_CONTROL/trampas_gmail_meet.md`](_CONTROL/trampas_gmail_meet.md), [`_CONTROL/trampas_propuestas.md`](_CONTROL/trampas_propuestas.md) — the traps hidden in the data (in Spanish).
- [`_CONTROL/preguntas_y_respuestas.md`](_CONTROL/preguntas_y_respuestas.md) — test questions with their exact answers (in Spanish).
- [`_CONTROL/organigrama_y_personas.md`](_CONTROL/organigrama_y_personas.md) — org chart and the people who work there.
- [`onboarding/01-brote-sur-comunicacion.md`](../../onboarding/01-brote-sur-comunicacion.md) — onboarding card in English: who signs up, where each source lives and how to connect it, what ingesting it costs, and the test questions with their expected answers.

[Project dashboard](https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x) · [All ten companies](../../README.md)
