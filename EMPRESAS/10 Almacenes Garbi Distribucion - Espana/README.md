# 10 · Almacenes Garbí Distribución S.L.

> Fictional company, built to test [Talonic](https://talonic.com). Every company, person and figure in this folder is invented.

Sabadell online wholesaler of homeware (kitchen, textiles and storage). It sells to shops through its B2B PrestaShop store and to consumers on Amazon, shipping from its own warehouse with several carriers. Many Catalan suppliers invoice it in Catalan; its own invoices follow the Spanish tax agency’s Verifactu system, and payments come in through the bank and card terminals.

| | |
|---|---|
| Industry | Online homeware wholesaler |
| Location | Sabadell, Spain |
| Founded | 2009 |
| Employees | 50 |
| Revenue | ≈ EUR 5.5M |
| Customers | 154 shops + Amazon |
| Suppliers | 23 |
| Currency | EUR |
| Document languages | Spanish, Catalan |
| Period covered | Jun – Nov 2026 |
| Documents in `DATOS` | 2,904 files |

## Where the data comes from

- **ERP / ops:** PrestaShop
- **Other:** Amazon, Carriers
- **Accounting:** Holded
- **E-invoicing:** Verifactu
- **Bank / payments:** Bank & card terminal
- **Email:** Gmail

## Why it is in the test set

- **What it tests:** How ingestion time scales with thousands of small documents.
- **What makes it hard:** Suppliers invoicing in Catalan, orders split between web shop and Amazon.
- **Sample question:** “Which Amazon orders shipped but were never paid, or were invoiced twice?”

## What is in this folder

- [`DATOS/`](DATOS) — the documents, one folder per system, as each system exports them.
- [`_CONTROL/ficha.md`](_CONTROL/ficha.md) — full company profile.
- [`_CONTROL/verdad/`](_CONTROL/verdad) — the ground truth: what really happened, as CSV tables (its README explains each one).
- [`_CONTROL/trampas_amazon_verifactu.md`](_CONTROL/trampas_amazon_verifactu.md), [`_CONTROL/trampas_proveedores_transportistas.md`](_CONTROL/trampas_proveedores_transportistas.md), [`_CONTROL/trampas_web_cobros_tpv.md`](_CONTROL/trampas_web_cobros_tpv.md) — the traps hidden in the data (in Spanish).
- [`_CONTROL/preguntas_y_respuestas.md`](_CONTROL/preguntas_y_respuestas.md) — test questions with their exact answers (in Spanish).
- [`_CONTROL/organigrama_y_personas.md`](_CONTROL/organigrama_y_personas.md) — org chart and the people who work there.

[Project dashboard](https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x) · [All ten companies](../../README.md)
