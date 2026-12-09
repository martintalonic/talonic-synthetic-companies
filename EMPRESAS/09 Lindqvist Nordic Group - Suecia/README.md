# 09 · Lindqvist Nordic Group AB

> Fictional company, built to test [Talonic](https://talonic.com). Every company, person and figure in this folder is invented.

Industrial distribution group headquartered in Gothenburg: the Swedish business and three subsidiaries, in Germany (Hamburg), Spain (Valencia) and the UK (Manchester). It distributes industrial components and spare parts to manufacturers and maintenance workshops. Each entity keeps its books in its own system, currency and language; the group consolidates in Excel and reconciles intercompany sales and management fees.

| | |
|---|---|
| Industry | Industrial distribution group, 3 subsidiaries |
| Location | Gothenburg, Sweden; subsidiaries in Hamburg, Valencia and Manchester |
| Founded | 1987 |
| Employees | 600 |
| Revenue | ≈ SEK 2.4bn |
| Customers | 360 |
| Suppliers | 73 |
| Currency | SEK · EUR · GBP |
| Document languages | Swedish, English, German, Spanish |
| Period covered | Jun – Nov 2026 |
| Documents in `DATOS` | 1,524 files |

## Sources

Each folder in [`DATOS/`](DATOS) is one system, holding what that system exports. To rebuild this company in a Talonic workspace, connect each folder as the connector in the last column; **Upload** means Talonic has no connector for that system, so its files are uploaded. Full details per source: [`_CONTROL/ficha.md`](_CONTROL/ficha.md).

| Source | System | Files | Talonic connector |
|---|---|---|---|
| [DE / Correo - Outlook](DATOS/DE%20-%20Lindqvist%20Deutschland%20GmbH/Correo%20-%20Outlook) | Microsoft 365 | 268 (EML) | Outlook |
| [DE / ERP - SAP](DATOS/DE%20-%20Lindqvist%20Deutschland%20GmbH/ERP%20-%20SAP) | SAP S/4HANA, company code LQDE | 19 (XLSX, PDF) | Upload |
| [ES / Documentación enviada (PDF)](DATOS/ES%20-%20Lindqvist%20Ib%C3%A9rica%20S.L./Documentaci%C3%B3n%20enviada%20%28PDF%29) | None: what Carmen Ruiz sends by email or drops in the shared folder | 77 (PDF) | Upload |
| [Intercompany](DATOS/Intercompany) | Shared folder of group finance | 134 (PDF, XLSX) | Upload |
| [SE / Archivos - SharePoint](DATOS/SE%20-%20Lindqvist%20Nordic%20Group%20AB%20och%20Lindqvist%20Sverige%20AB/Archivos%20-%20SharePoint) | SharePoint (*Ekonomi*) | 19 (PDF, XLSX) | SharePoint |
| [SE / Correo - Outlook](DATOS/SE%20-%20Lindqvist%20Nordic%20Group%20AB%20och%20Lindqvist%20Sverige%20AB/Correo%20-%20Outlook) | Microsoft 365 | 562 (EML) | Outlook |
| [SE / ERP - Fortnox](DATOS/SE%20-%20Lindqvist%20Nordic%20Group%20AB%20och%20Lindqvist%20Sverige%20AB/ERP%20-%20Fortnox) | Fortnox, one company each for NG and SE | 400 (PDF, XLSX, CSV) | Upload |
| [SE / Konsolidering - Excel](DATOS/SE%20-%20Lindqvist%20Nordic%20Group%20AB%20och%20Lindqvist%20Sverige%20AB/Konsolidering%20-%20Excel) | Excel on SharePoint | 8 (XLSX) | SharePoint |
| [UK / Archivos - OneDrive](DATOS/UK%20-%20Lindqvist%20UK%20Ltd/Archivos%20-%20OneDrive) | OneDrive (Amy Collins) | 13 (PDF, XLSX) | OneDrive |
| [UK / Contabilidad - Sage](DATOS/UK%20-%20Lindqvist%20UK%20Ltd/Contabilidad%20-%20Sage) | Sage 50 Accounts | 24 (CSV) | Upload |

### What each source holds

- **DE / Correo - Outlook** — Mailboxes of Claudia Richter and the shared `buchhaltung@` mailbox (German)
- **DE / ERP - SAP** — Customer and vendor line items (*Debitorenposten*, *Kreditorenposten*), G/L journal (*Hauptbuch*), monthly G/L balances (*Sachkontensalden*), customer and vendor master data, VAT returns (*UStVA*) and EC sales lists (*ZM*)
- **ES / Documentación enviada (PDF)** — Monthly close pack per month: trial balance (*sumas y saldos*), VAT books (*libro registro de facturas emitidas / recibidas*), bank statements from two banks, ledger of group accounts (*mayor de cuentas del grupo*), Modelo 303 and 349, scanned intercompany invoices with Spain's entry stamp, IC balance confirmation; annual accounts and minutes of the shareholders' meeting
- **Intercompany** — Every intercompany invoice and credit note as PDF (goods, management fees, interest notes), the intra-group agreements (transfer pricing, management services with the allocation-key annex, three loan agreements), monthly IC reconciliation workbooks (*IC-avstämning*), signed balance confirmations at 30 Sep, interest calculations
- **SE / Archivos - SharePoint** — *Avtal* (customer framework agreements, supplier agreements, lease, bank facility), *Styrelseprotokoll* (board minutes of NG and SE, annual general meeting), *Koncernredovisning* (annual report FY 2025/26, group year-end workbook, monthly board reports, FX rate table, transfer-pricing policy)
- **SE / Correo - Outlook** — Mailboxes of Erik Johansson, Maria Nilsson, Karin Andersson and the shared `ekonomi@` mailbox, one `.eml` per message
- **SE / ERP - Fortnox** — Excel lists of customer and supplier invoices (*Kundfakturor*, *Leverantörsfakturor*), customer and supplier registers (CSV), open items at 30 Nov (*Kundreskontra*, *Leverantörsreskontra*), the **SIE4 file** (all vouchers Jun–Nov with opening balances, PC8 encoding), monthly balance and income reports (PDF), VAT returns (*Momsdeklaration*) and EU sales lists (*Periodisk sammanställning*)
- **SE / Konsolidering - Excel** — Monthly consolidation workbook *Koncernkonsolidering 2026-MM.xlsx* (rates, each company's trial balance mapped to the group chart, translation to SEK, IC matrix, eliminations, consolidated P&L and balance sheet), the group chart and mapping, an old version
- **UK / Archivos - OneDrive** — Monthly management accounts (xlsx), customer framework agreements, warehouse lease, board minutes of Lindqvist UK Ltd, VAT submission receipts
- **UK / Contabilidad - Sage** — CSV exports: audit trail, customer and supplier lists, monthly aged debtors and creditors, monthly trial balance, VAT returns (MTD)

## Why it is in the test set

- **What it tests:** Several entities, currencies and languages that must reconcile.
- **What makes it hard:** The Spanish subsidiary only hands over PDFs, no system access.
- **Sample question:** “Do intercompany invoices reconcile across Sweden, Germany, Spain and the UK?”

## What is in this folder

- [`DATOS/`](DATOS) — the documents, one folder per system, as each system exports them.
- [`_CONTROL/ficha.md`](_CONTROL/ficha.md) — full company profile.
- [`_CONTROL/verdad/`](_CONTROL/verdad) — the ground truth: what really happened, as CSV tables (its README explains each one).
- [`_CONTROL/trampas_consolidacion.md`](_CONTROL/trampas_consolidacion.md), [`_CONTROL/trampas_intercompany.md`](_CONTROL/trampas_intercompany.md) — the traps hidden in the data (in Spanish).
- [`_CONTROL/preguntas_y_respuestas.md`](_CONTROL/preguntas_y_respuestas.md) — test questions with their exact answers (in Spanish).
- [`_CONTROL/organigrama_y_personas.md`](_CONTROL/organigrama_y_personas.md) — org chart and the people who work there.
- [`onboarding/09-lindqvist-nordic-group.md`](../../onboarding/09-lindqvist-nordic-group.md) — onboarding card in English: who signs up, where each source lives and how to connect it, what ingesting it costs, and the test questions with their expected answers.

[Project dashboard](https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x) · [All ten companies](../../README.md)
