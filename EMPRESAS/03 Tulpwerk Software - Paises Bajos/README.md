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

## Where the data comes from

- **CRM:** HubSpot
- **Bank / payments:** Stripe
- **Accounting:** Exact Online
- **Other:** DocuSign
- **Email:** Gmail
- **Files:** Google Drive
- **Messaging:** Slack
- **Meetings:** Sales calls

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

[Project dashboard](https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x) · [All ten companies](../../README.md)
