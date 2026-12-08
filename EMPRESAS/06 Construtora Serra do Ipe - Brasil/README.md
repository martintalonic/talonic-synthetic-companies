# 06 · Construtora Serra do Ipê Ltda.

> Fictional company, built to test [Talonic](https://talonic.com). Every company, person and figure in this folder is invented.

Belo Horizonte builder that delivers residential and commercial projects under construction contracts (empreitada), such as Residencial Pampulha and Comercial Savassi. It bills monthly progress measurements with NFS-e service invoices and runs purchasing, costs and accounts in Sienge. On site, engineers, the foreman and suppliers coordinate on WhatsApp and keep the site diary on paper.

| | |
|---|---|
| Industry | Construction & installations |
| Location | Belo Horizonte, Brazil |
| Founded | 2004 |
| Employees | 150 |
| Revenue | ≈ BRL 50M |
| Customers | 4 |
| Suppliers | 21 |
| Currency | BRL |
| Document languages | Portuguese |
| Period covered | Jun – Nov 2026 |
| Documents in `DATOS` | 1,691 files |

## Where the data comes from

- **ERP / ops:** Sienge
- **E-invoicing:** NF-e / NFS-e
- **Messaging:** WhatsApp
- **Scans:** Site diary
- **Files:** Google Drive
- **Email:** Gmail
- **Bank / payments:** Bank statements

## Why it is in the test set

- **What it tests:** Key information living in WhatsApp and on paper.
- **What makes it hard:** Change orders get agreed on WhatsApp and never reach the system.
- **Sample question:** “Which changes agreed on WhatsApp are missing from progress measurements and invoices?”

## What is in this folder

- [`DATOS/`](DATOS) — the documents, one folder per system, as each system exports them.
- [`_CONTROL/ficha.md`](_CONTROL/ficha.md) — full company profile.
- [`_CONTROL/verdad/`](_CONTROL/verdad) — the ground truth: what really happened, as CSV tables (its README explains each one).
- [`_CONTROL/trampas_obra_y_fiscal.md`](_CONTROL/trampas_obra_y_fiscal.md) — the traps hidden in the data (in Spanish).
- [`_CONTROL/preguntas_y_respuestas.md`](_CONTROL/preguntas_y_respuestas.md) — test questions with their exact answers (in Spanish).
- [`_CONTROL/organigrama_y_personas.md`](_CONTROL/organigrama_y_personas.md) — org chart and the people who work there.

[Project dashboard](https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x) · [All ten companies](../../README.md)
