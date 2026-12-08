# 07 · Medivalle Forniture Medicali S.r.l.

> Fictional company, built to test [Talonic](https://talonic.com). Every company, person and figure in this folder is invented.

Bologna distributor of medical devices. It sells to public hospitals, which buy through tenders, and to private clinics, mostly in Emilia-Romagna. It has to trace every batch it sells and keep each product’s CE/MDR certificate valid, which its quality and regulatory lead (PRRC) oversees. It invoices through SdI (FatturaPA) and receives legal correspondence by PEC, Italy’s certified email.

| | |
|---|---|
| Industry | Medical device distributor |
| Location | Bologna, Italy |
| Founded | 1996 |
| Employees | 90 |
| Revenue | ≈ EUR 16.4M |
| Customers | 26 |
| Suppliers | 17 |
| Currency | EUR |
| Document languages | Italian |
| Period covered | Jun – Nov 2026 |
| Documents in `DATOS` | 1,839 files |

## Where the data comes from

- **ERP / ops:** TeamSystem
- **E-invoicing:** FatturaPA / SdI
- **Email:** PEC, Outlook
- **Files:** File server

## Why it is in the test set

- **What it tests:** Permissions, batch traceability and expiring certificates.
- **What makes it hard:** No CRM. Two mailboxes (PEC and Outlook): the same email arrives twice.
- **Sample question:** “Which batches sold to hospitals have an expired or expiring CE/MDR certificate?”

## What is in this folder

- [`DATOS/`](DATOS) — the documents, one folder per system, as each system exports them.
- [`_CONTROL/ficha.md`](_CONTROL/ficha.md) — full company profile.
- [`_CONTROL/verdad/`](_CONTROL/verdad) — the ground truth: what really happened, as CSV tables (its README explains each one).
- [`_CONTROL/trampas_correo_gare.md`](_CONTROL/trampas_correo_gare.md), [`_CONTROL/trampas_facturacion.md`](_CONTROL/trampas_facturacion.md), [`_CONTROL/trampas_regulatorio.md`](_CONTROL/trampas_regulatorio.md) — the traps hidden in the data (in Spanish).
- [`_CONTROL/preguntas_y_respuestas.md`](_CONTROL/preguntas_y_respuestas.md) — test questions with their exact answers (in Spanish).
- [`_CONTROL/organigrama_y_personas.md`](_CONTROL/organigrama_y_personas.md) — org chart and the people who work there.

[Project dashboard](https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x) · [All ten companies](../../README.md)
