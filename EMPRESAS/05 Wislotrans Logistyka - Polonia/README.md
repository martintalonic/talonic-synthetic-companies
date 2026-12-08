# 05 · Wisłotrans Logistyka Sp. z o.o.

> Fictional company, built to test [Talonic](https://talonic.com). Every company, person and figure in this folder is invented.

Poznań road haulier with its own truck fleet and a warehouse. It moves full and part loads within Poland and across the EU for manufacturers and retailers. Every trip is planned in the TMS; prices are agreed per route in each customer’s rate card, with surcharges for fuel, waiting time and extra stops. Drivers bring back the signed CMR (consignment note), and invoices go through KSeF, Poland’s national e-invoicing system.

| | |
|---|---|
| Industry | Road freight & logistics |
| Location | Poznań, Poland |
| Founded | 1998 |
| Employees | 300 |
| Revenue | ≈ PLN 37M |
| Customers | 24 |
| Suppliers | 19 |
| Currency | PLN |
| Document languages | Polish |
| Period covered | Jun – Nov 2026 |
| Documents in `DATOS` | 2,088 files |

## Where the data comes from

- **ERP / ops:** TMS, Comarch Optima
- **E-invoicing:** KSeF
- **Scans:** CMR / POD
- **Other:** GPS & fuel
- **Email:** Outlook
- **Files:** File server

## Why it is in the test set

- **What it tests:** High volume, scanned paperwork and per-trip surcharges.
- **What makes it hard:** No CRM. CMRs arrive scanned, skewed and sometimes handwritten.
- **Sample question:** “Which TMS trips lack a signed CMR or were never invoiced in KSeF?”

## What is in this folder

- [`DATOS/`](DATOS) — the documents, one folder per system, as each system exports them.
- [`_CONTROL/ficha.md`](_CONTROL/ficha.md) — full company profile.
- [`_CONTROL/verdad/`](_CONTROL/verdad) — the ground truth: what really happened, as CSV tables (its README explains each one).
- [`_CONTROL/trampas_facturacion.md`](_CONTROL/trampas_facturacion.md), [`_CONTROL/trampas_operaciones.md`](_CONTROL/trampas_operaciones.md) — the traps hidden in the data (in Spanish).
- [`_CONTROL/preguntas_y_respuestas.md`](_CONTROL/preguntas_y_respuestas.md) — test questions with their exact answers (in Spanish).
- [`_CONTROL/organigrama_y_personas.md`](_CONTROL/organigrama_y_personas.md) — org chart and the people who work there.

[Project dashboard](https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x) · [All ten companies](../../README.md)
