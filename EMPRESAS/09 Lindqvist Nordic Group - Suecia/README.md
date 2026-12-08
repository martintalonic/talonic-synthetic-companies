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

## Where the data comes from

- **ERP / ops:** Fortnox (SE), SAP (DE)
- **Other:** Consolidation Excel (SE), Intercompany
- **Email:** Outlook (SE), Outlook (DE)
- **Files:** SharePoint (SE), PDFs only (ES), OneDrive (UK)
- **Accounting:** Sage (UK)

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

[Project dashboard](https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x) · [All ten companies](../../README.md)
