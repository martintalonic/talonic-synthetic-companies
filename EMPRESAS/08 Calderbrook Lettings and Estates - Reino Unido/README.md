# 08 · Calderbrook Lettings & Estates Ltd

> Fictional company, built to test [Talonic](https://talonic.com). Every company, person and figure in this folder is invented.

Leeds letting agent that lets and manages homes for private landlords, and also sells property. It collects rent into a client account, deducts its fees and maintenance, and sends each landlord a monthly statement. It has to keep every property’s mandatory certificates current (gas safety, electrical, energy performance) and protect tenants’ deposits.

| | |
|---|---|
| Industry | Lettings & property management |
| Location | Leeds, United Kingdom |
| Founded | 2009 |
| Employees | 40 |
| Revenue | ≈ £1.3M |
| Customers | 314 landlords · 566 units |
| Suppliers | 14 contractors |
| Currency | GBP |
| Document languages | English |
| Period covered | Jun – Nov 2026 |
| Documents in `DATOS` | 1,565 files |

## Sources

Each folder in [`DATOS/`](DATOS) is one system, holding what that system exports. To rebuild this company in a Talonic workspace, connect each folder as the connector in the last column; **Upload** means Talonic has no connector for that system, so its files are uploaded. Full details per source: [`_CONTROL/ficha.md`](_CONTROL/ficha.md).

| Source | System | Files | Talonic connector |
|---|---|---|---|
| [Archivos - OneDrive](DATOS/Archivos%20-%20OneDrive) | OneDrive (company library) | 829 (PDF) | OneDrive |
| [Banco - Aire Valley y Pennine Mutual](DATOS/Banco%20-%20Aire%20Valley%20y%20Pennine%20Mutual) | Two fictional banks | 12 (CSV, PDF) | Upload |
| [Contabilidad - Xero](DATOS/Contabilidad%20-%20Xero) | Xero | 9 (XLSX, CSV) | Upload |
| [Correo - Outlook](DATOS/Correo%20-%20Outlook) | Microsoft 365 shared mailboxes | 672 (EML) | Outlook |
| [Gestion - Arthur Online](DATOS/Gestion%20-%20Arthur%20Online) | Arthur Online | 6 (CSV) | Upload |
| [Mantenimiento - Fixflo](DATOS/Mantenimiento%20-%20Fixflo) | Fixflo | 37 (PDF, CSV) | Upload |

### What each source holds

- **Archivos - OneDrive** — *Document filing.* Tenancy Agreements, Rent Reviews (Section 13 notices), Compliance Certificates (CP12, EICR, EPC), Deposit Protection (certificate and prescribed information), Landlord Statements (monthly statement runs per portfolio), Contractor Invoices, Landlord Terms of Business, Sales (memoranda of sale)
- **Banco - Aire Valley y Pennine Mutual** — *Client account and office account.* Client account: monthly statements in PDF. Office account: monthly CSV downloads
- **Contabilidad - Xero** — *Office books: fee invoices, sales invoices, office bills, payroll and VAT; client money kept on separate accounts (client bank, client monies held, deposits pending protection).* General Ledger detail (xlsx), Aged Receivables at each month end (xlsx), Invoices and Bills (Xero CSV)
- **Correo - Outlook** — *Everything with tenants, landlords, contractors and solicitors.* Four shared mailboxes as `.eml`: lettings@, propertymanagement@, accounts@, sales@
- **Gestion - Arthur Online** — *Property management and client accounting: properties, units, tenancies, contacts, rent charges and receipts, landlord statements.* CSV exports at 07/12/2026: properties, units, tenancies, tenants, landlords, rent transactions (Jun–Nov 2026)
- **Mantenimiento - Fixflo** — *Repairs: tenants report issues, Calderbrook raises works orders to contractors.* CSV exports: issues and works orders; contractors' quotes (PDF)

## Why it is in the test set

- **What it tests:** Deadlines and changes over time (rent reviews, certificates).
- **What makes it hard:** No classic ERP: everything revolves around properties and tenants.
- **Sample question:** “Which properties have an expired gas safety certificate, and which tenants are affected?”

## What is in this folder

- [`DATOS/`](DATOS) — the documents, one folder per system, as each system exports them.
- [`_CONTROL/ficha.md`](_CONTROL/ficha.md) — full company profile.
- [`_CONTROL/verdad/`](_CONTROL/verdad) — the ground truth: what really happened, as CSV tables (its README explains each one).
- [`_CONTROL/trampas_alquileres_y_depositos.md`](_CONTROL/trampas_alquileres_y_depositos.md), [`_CONTROL/trampas_cumplimiento.md`](_CONTROL/trampas_cumplimiento.md), [`_CONTROL/trampas_dinero_y_mantenimiento.md`](_CONTROL/trampas_dinero_y_mantenimiento.md) — the traps hidden in the data (in Spanish).
- [`_CONTROL/preguntas_y_respuestas.md`](_CONTROL/preguntas_y_respuestas.md) — test questions with their exact answers (in Spanish).
- [`_CONTROL/organigrama_y_personas.md`](_CONTROL/organigrama_y_personas.md) — org chart and the people who work there.
- [`onboarding/08-calderbrook-lettings-and-estates.md`](../../onboarding/08-calderbrook-lettings-and-estates.md) — onboarding card in English: who signs up, where each source lives and how to connect it, what ingesting it costs, and the test questions with their expected answers.

[Project dashboard](https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x) · [All ten companies](../../README.md)
