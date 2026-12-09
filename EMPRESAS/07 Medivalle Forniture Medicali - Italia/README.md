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

## Sources

Each folder in [`DATOS/`](DATOS) is one system, holding what that system exports. To rebuild this company in a Talonic workspace, connect each folder as the connector in the last column; **Upload** means Talonic has no connector for that system, so its files are uploaded. Full details per source: [`_CONTROL/ficha.md`](_CONTROL/ficha.md).

| Source | System | Files | Talonic connector |
|---|---|---|---|
| [Archivos - Server](DATOS/Archivos%20-%20Server) | Company file server (Windows share) | 465 (PDF, XLSX, P7M) | Upload |
| [Correo - Outlook](DATOS/Correo%20-%20Outlook) | Microsoft Outlook (Exchange) | 334 (EML) | Outlook |
| [Correo - PEC](DATOS/Correo%20-%20PEC) | Certified email (PEC) | 79 (EML) | Upload |
| [ERP - TeamSystem](DATOS/ERP%20-%20TeamSystem) | TeamSystem (ERP, warehouse, invoicing) | 7 (XLSX) | Upload |
| [Facturacion - FatturaPA SdI](DATOS/Facturacion%20-%20FatturaPA%20SdI) | SdI through the TeamSystem e-invoicing hub | 954 (XML, PDF, XML.P7M) | Upload |

### What each source holds

- **Archivos - Server** — *Quality and regulatory files, tenders, logistics, purchasing, product data, administration.* Certificates and declarations of conformity, FSCA files, one folder per tender, DDT, supplier delivery-note scans, distribution agreements, technical data sheets, price lists, payroll cost summaries
- **Correo - Outlook** — *Day-to-day mail: private clinics' orders, quotes, manufacturers, complaints, internal.* Four shared mailboxes (`commerciale@`, `qualita@`, `amministrazione@`, `gare@`), one `.eml` per message in `Posta in arrivo` and `Posta inviata`
- **Correo - PEC** — *Legal mail: tender communications, award notices, contracts, payment reminders, FSCA notices to hospitals.* One PEC mailbox, one `.eml` per message as the provider stores it: `POSTA CERTIFICATA:` envelopes with `daticert.xml`, `postacert.eml` and `smime.p7s`, plus acceptance and delivery receipts of what Medivalle sent
- **ERP - TeamSystem** — *Master data, customer orders, DDT, stock with lots, open items.* Excel exports: customers, suppliers, items and lots, stock movements, customer orders, open items (*scadenzario*)
- **Facturacion - FatturaPA SdI** — *Issued and received e-invoices.* Issued `IT04182730376_xxxxx.xml` (FPA12/FPR12) with every SdI receipt (RC, NS, MC, NE, DT); received `.xml.p7m` (signed) or `.xml`, with some courtesy PDFs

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
- [`onboarding/07-medivalle-forniture-medicali.md`](../../onboarding/07-medivalle-forniture-medicali.md) — onboarding card in English: who signs up, where each source lives and how to connect it, what ingesting it costs, and the test questions with their expected answers.

[Project dashboard](https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x) · [All ten companies](../../README.md)
