# 02 · Kleinert & Vogt Präzisionsteile GmbH

> Fictional company, built to test [Talonic](https://talonic.com). Every company, person and figure in this folder is invented.

Reutlingen manufacturer founded in 1979 by Helmut Kleinert and Rolf Vogt, now run by the second generation. It makes CNC-turned and milled precision parts to order in steel, stainless steel, aluminium and brass: sensor housings, valve bodies, shafts and pins, components for medical instruments and fittings (≈650 part numbers). Its customers are automotive suppliers (≈55%), hydraulics and mechanical engineering (≈30%) and medical technology (≈15%). It sells series parts under one- to three-year framework contracts with quantity-scaled prices, a yearly price review and, in some contracts, an alloy surcharge; customers order through monthly call-off schedules in Excel.

| | |
|---|---|
| Industry | Precision parts manufacturer |
| Location | Reutlingen, Germany |
| Founded | 1979 |
| Employees | 250 |
| Revenue | ≈ EUR 42.4M (2025) |
| Customers | 85 |
| Suppliers | 140 |
| Currency | EUR |
| Document languages | German |
| Period covered | Jun – Nov 2026 |
| Documents in `DATOS` | 2,388 files |

## Sources

Each folder in [`DATOS/`](DATOS) is one system, holding what that system exports. To rebuild this company in a Talonic workspace, connect each folder as the connector in the last column; **Upload** means Talonic has no connector for that system, so its files are uploaded. Full details per source: [`_CONTROL/ficha.md`](_CONTROL/ficha.md).

| Source | System | Files | Talonic connector |
|---|---|---|---|
| [Archivos - SharePoint](DATOS/Archivos%20-%20SharePoint) | SharePoint | 430 (PDF, XLSX, DOCX) | SharePoint |
| [CRM - HubSpot](DATOS/CRM%20-%20HubSpot) | HubSpot | 4 (CSV) | HubSpot |
| [Contabilidad - DATEV](DATOS/Contabilidad%20-%20DATEV) | DATEV accounting (chart of accounts SKR04) | 50 (XLSX, CSV) | Upload |
| [Correo - Outlook](DATOS/Correo%20-%20Outlook) | Microsoft 365 | 1,156 (EML) | Outlook |
| [ERP - SAP Business One](DATOS/ERP%20-%20SAP%20Business%20One) | SAP Business One | 22 (CSV) | Upload |
| [Facturacion - XRechnung ZUGFeRD](DATOS/Facturacion%20-%20XRechnung%20ZUGFeRD) | E-invoice archive | 667 (XML, PDF) | Upload |
| [RRHH - Personio](DATOS/RRHH%20-%20Personio) | Personio | 3 (XLSX, CSV) | Upload |
| [Reuniones - Teams](DATOS/Reuniones%20-%20Teams) | Microsoft Teams | 56 (VTT, DOCX) | Microsoft Teams |

### What each source holds

- **Archivos - SharePoint**
  - `Verträge` — *Framework contracts and amendments, quality agreements, yearly price sheets.* Signed PDFs
  - `Zertifikate` — *Own certificates (IATF, ISO) and suppliers' material certificates (EN 10204 type 3.1).* PDFs, with expiry dates
  - `Qualitätsmanagement` — *Complaint reports (8D), first-article inspection reports.* PDF and Word
  - `Einkauf` — *Supplier price agreements, alloy-surcharge tables.* PDF and Excel
  - `Vertrieb` — *Quotes, price calculations, call-off schedules.* PDF and Excel
- **CRM - HubSpot** — *Quotes and enquiries pipeline, contacts, logged emails and calls.* CSV exports: companies, contacts, deals, activities
- **Contabilidad - DATEV** — *Bookkeeping, tax, month-end.* Monthly journal batches in DATEV's own CSV format, master data for customer and supplier accounts, open-item lists at each month-end, trial balance
- **Correo - Outlook** — *Customers, suppliers, call-off schedules, complaints, internal coordination.* One folder per mailbox with .eml files and attachments
- **ERP - SAP Business One** — *Master data, sales, purchasing, production orders, invoicing.* Table exports as CSV, named after the SAP tables
- **Facturacion - XRechnung ZUGFeRD**
  - `Eingangsrechnungen` — *Supplier invoices.* XRechnung (XML), ZUGFeRD (PDF with XML embedded), plain PDFs and a few paper scans
  - `Ausgangsrechnungen` — *Customer invoices sent as ZUGFeRD from July 2026 (earlier invoices exist only in SAP).* ZUGFeRD PDFs
- **RRHH - Personio** — *Employees, absences, salaries.* CSV and Excel exports
- **Reuniones - Teams** — *Weekly production meeting, monthly management meeting, customer reviews and price negotiations, the quality complaint meeting with Hessler.* Transcripts (.vtt) and meeting notes (.docx)

## Why it is in the test set

- **What it tests:** Joining SAP, DATEV and HubSpot (Kundennummer vs. Account ID).
- **What makes it hard:** The most complete one. Personio adds sensitive HR data to test permissions.
- **Sample question:** “Which customers were invoiced above their framework-contract price in 2025?”

## What is in this folder

- [`DATOS/`](DATOS) — the documents, one folder per system, as each system exports them.
- [`_CONTROL/ficha.md`](_CONTROL/ficha.md) — full company profile.
- [`_CONTROL/verdad/`](_CONTROL/verdad) — the ground truth: what really happened, as CSV tables (its README explains each one).
- [`_CONTROL/trampas_compras_sistemas.md`](_CONTROL/trampas_compras_sistemas.md), [`_CONTROL/trampas_ventas_contratos.md`](_CONTROL/trampas_ventas_contratos.md) — the traps hidden in the data (in Spanish).
- [`_CONTROL/preguntas_y_respuestas.md`](_CONTROL/preguntas_y_respuestas.md) — test questions with their exact answers (in Spanish).
- [`_CONTROL/organigrama_y_personas.md`](_CONTROL/organigrama_y_personas.md) — org chart and the people who work there.
- [`onboarding/02-kleinert-vogt-praezisionsteile.md`](../../onboarding/02-kleinert-vogt-praezisionsteile.md) — onboarding card in English: who signs up, where each source lives and how to connect it, what ingesting it costs, and the test questions with their expected answers.

[Project dashboard](https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x) · [All ten companies](../../README.md)
