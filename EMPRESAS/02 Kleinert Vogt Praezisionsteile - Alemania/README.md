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

## Where the data comes from

- **ERP / ops:** SAP Business One
- **Accounting:** DATEV
- **CRM:** HubSpot
- **Email:** Outlook
- **Files:** SharePoint
- **E-invoicing:** XRechnung / ZUGFeRD
- **HR:** Personio
- **Meetings:** Teams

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

[Project dashboard](https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x) · [All ten companies](../../README.md)
