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

## Where the data comes from

- **ERP / ops:** Arthur Online
- **Other:** Fixflo
- **Accounting:** Xero
- **Bank / payments:** Bank statements
- **Email:** Outlook
- **Files:** OneDrive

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

[Project dashboard](https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x) · [All ten companies](../../README.md)
