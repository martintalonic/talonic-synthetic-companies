# 03 · Tulpwerk Software B.V.

> Fictional company, built to test [Talonic](https://talonic.com). Every company, person and figure in this folder is invented.

Utrecht software company founded by Sanne de Vries and Joost Bakker. It sells a subscription platform for staff and shift planning to mid-sized companies. Contracts are annual or multi-year, signed in DocuSign and renew automatically; customers are billed per user through Stripe and the books are kept in Exact Online. Sales, customer success and support work in HubSpot and Slack, in Dutch and English.

| | |
|---|---|
| Industry | B2B planning SaaS |
| Location | Utrecht, Netherlands |
| Founded | 2017 |
| Employees | 120 |
| Revenue | ≈ EUR 6.7M (ARR EUR 7.5M) |
| Customers | 108 (102 active) |
| Suppliers | 16 |
| Currency | EUR |
| Document languages | Dutch, English |
| Period covered | Jun – Nov 2026 |
| Documents in `DATOS` | 2,584 files |

## Sources

Each folder in [`DATOS/`](DATOS) is one system, holding what that system exports. To rebuild this company in a Talonic workspace, connect each folder as the connector in the last column; **Upload** means Talonic has no connector for that system, so its files are uploaded. Full details per source: [`_CONTROL/ficha.md`](_CONTROL/ficha.md).

| Source | System | Files | Talonic connector |
|---|---|---|---|
| [Archivos - Google Drive](DATOS/Archivos%20-%20Google%20Drive) | Google Drive | 89 (PDF, DOCX, XLSX) | Google Drive |
| [CRM - HubSpot](DATOS/CRM%20-%20HubSpot) | HubSpot Sales and Service Hub | 6 (CSV) | HubSpot |
| [Cobros - Stripe](DATOS/Cobros%20-%20Stripe) | Stripe Billing | 226 (PDF, CSV) | Upload |
| [Contabilidad - Exact Online](DATOS/Contabilidad%20-%20Exact%20Online) | Exact Online | 15 (XLSX, PDF) | Upload |
| [Contratos - DocuSign](DATOS/Contratos%20-%20DocuSign) | DocuSign | 471 (PDF) | Upload |
| [Correo - Gmail](DATOS/Correo%20-%20Gmail) | Google Workspace | 540 (EML, MBOX) | Gmail |
| [Llamadas de venta - Zoom](DATOS/Llamadas%20de%20venta%20-%20Zoom) | Zoom cloud recordings | 34 (VTT, DOCX) | Upload |
| [Mensajería - Slack](DATOS/Mensajer%C3%ADa%20-%20Slack) | Slack (Business+) | 1,203 (JSON) | Slack |

### What each source holds

- **Archivos - Google Drive** — *Customer folders (implementation plans, QBRs), quotes, finance sheets, board and HR (restricted).* Docs (.docx), Sheets (.xlsx), Slides exported to PDF
- **CRM - HubSpot** — *Pipeline (New Business, Renewals, Expansion), accounts, tickets.* CSV exports with HubSpot's column names: companies, contacts, deals, line items, tickets, activities
- **Cobros - Stripe** — *Subscriptions, invoices, SEPA/card/bank-transfer payments, dunning, refunds, payouts.* CSV exports (customers, subscriptions, invoices, invoice line items, charges, refunds, credit notes, payouts, itemised balance change) and the invoice and credit-note PDFs of the period as Stripe renders them (`XXXXXXXX-0001`)
- **Contabilidad - Exact Online** — *Ledger, receivables, payables, VAT.* Grootboekmutaties 2026 (with the opening balance), debiteuren, crediteuren, verkoopboek and inkoopboek 2026, openstaande posten at each month end (Jun–Nov), BTW returns Q2 and Q3 2026 (PDF)
- **Contratos - DocuSign** — *Signing.* One folder per completed envelope: the signed documents (Subscription Agreement, Order Form, Verwerkersovereenkomst / DPA) and the Certificate of Completion (`Summary.pdf`); one declined envelope
- **Correo - Gmail** — *Customer mail, notices, invoices from suppliers, Stripe notifications, legal.* Four mailboxes in Google Takeout format (.mbox) plus one .eml per message
- **Llamadas de venta - Zoom** — *Renewal, upsell and churn calls.* Transcripts (`.vtt`) and the call notes written afterwards (`.docx`)
- **Mensajería - Slack** — *Day-to-day: deals won, escalations, billing questions, renewals.* Workspace export: `channels.json`, `users.json`, `dms.json`, one folder per channel with one JSON per day (`ts`, `user`, `text`, threads, reactions, mentions, edits, shared files, bot messages from HubSpot, Stripe, DocuSign and the deploy bot)

## Why it is in the test set

- **What it tests:** Whether contracts, renewals and payments match.
- **What makes it hard:** The same customer lives in CRM, billing and accounting under different IDs.
- **Sample question:** “Which customers renewed in HubSpot but have no matching charge in Stripe?”

## What is in this folder

- [`DATOS/`](DATOS) — the documents, one folder per system, as each system exports them.
- [`_CONTROL/ficha.md`](_CONTROL/ficha.md) — full company profile.
- [`_CONTROL/verdad/`](_CONTROL/verdad) — the ground truth: what really happened, as CSV tables (its README explains each one).
- [`_CONTROL/trampas_comunicacion_y_permisos.md`](_CONTROL/trampas_comunicacion_y_permisos.md), [`_CONTROL/trampas_contabilidad.md`](_CONTROL/trampas_contabilidad.md), [`_CONTROL/trampas_facturacion.md`](_CONTROL/trampas_facturacion.md) — the traps hidden in the data (in Spanish).
- [`_CONTROL/preguntas_y_respuestas.md`](_CONTROL/preguntas_y_respuestas.md) — test questions with their exact answers (in Spanish).
- [`_CONTROL/organigrama_y_personas.md`](_CONTROL/organigrama_y_personas.md) — org chart and the people who work there.
- [`onboarding/03-tulpwerk-software.md`](../../onboarding/03-tulpwerk-software.md) — onboarding card in English: who signs up, where each source lives and how to connect it, what ingesting it costs, and the test questions with their expected answers.

[Project dashboard](https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x) · [All ten companies](../../README.md)
