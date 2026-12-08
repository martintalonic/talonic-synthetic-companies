# 04 · Delorme & Vasseur Conseil

> Fictional company, built to test [Talonic](https://talonic.com). Every company, person and figure in this folder is invented.

Lyon management consultancy founded by Hélène Delorme and Marc Vasseur, with two practices: strategy and transformation. It advises mid-sized companies and public bodies. Every engagement is set out in an engagement letter (lettre de mission) at a fixed fee or day rates, and consultants log their hours in Harvest. Public-sector clients are invoiced through Chorus Pro, the French state’s e-invoicing portal.

| | |
|---|---|
| Industry | Management consultancy |
| Location | Lyon, France |
| Founded | 2009 |
| Employees | 60 |
| Revenue | ≈ EUR 7.4M |
| Customers | 22 |
| Suppliers | 16 |
| Currency | EUR |
| Document languages | French |
| Period covered | Jun – Nov 2026 |
| Documents in `DATOS` | 1,063 files |

## Where the data comes from

- **Email:** Outlook
- **Files:** SharePoint
- **Other:** Harvest (time)
- **Accounting:** Pennylane
- **E-invoicing:** Invoices + Chorus Pro
- **HR:** PayFit
- **Meetings:** Teams

## Why it is in the test set

- **What it tests:** Hours worked vs. invoiced vs. agreed in each engagement letter.
- **What makes it hard:** No CRM: clients only exist in folders and invoices.
- **Sample question:** “Which hours logged in Harvest haven’t been invoiced yet, by client?”

## What is in this folder

- [`DATOS/`](DATOS) — the documents, one folder per system, as each system exports them.
- [`_CONTROL/ficha.md`](_CONTROL/ficha.md) — full company profile.
- [`_CONTROL/verdad/`](_CONTROL/verdad) — the ground truth: what really happened, as CSV tables (its README explains each one).
- [`_CONTROL/trampas_chorus_proveedores_rrhh.md`](_CONTROL/trampas_chorus_proveedores_rrhh.md), [`_CONTROL/trampas_horas_y_facturacion.md`](_CONTROL/trampas_horas_y_facturacion.md) — the traps hidden in the data (in Spanish).
- [`_CONTROL/preguntas_y_respuestas.md`](_CONTROL/preguntas_y_respuestas.md) — test questions with their exact answers (in Spanish).
- [`_CONTROL/organigrama_y_personas.md`](_CONTROL/organigrama_y_personas.md) — org chart and the people who work there.

[Project dashboard](https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x) · [All ten companies](../../README.md)
