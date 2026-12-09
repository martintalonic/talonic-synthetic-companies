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

## Sources

Each folder in [`DATOS/`](DATOS) is one system, holding what that system exports. To rebuild this company in a Talonic workspace, connect each folder as the connector in the last column; **Upload** means Talonic has no connector for that system, so its files are uploaded. Full details per source: [`_CONTROL/ficha.md`](_CONTROL/ficha.md).

| Source | System | Files | Talonic connector |
|---|---|---|---|
| [Archivos - Google Drive](DATOS/Archivos%20-%20Google%20Drive) | Google Drive | 277 (PDF, JPG, XLSX) | Google Drive |
| [Banco - Extratos](DATOS/Banco%20-%20Extratos) | Banco Inconfidência (fictional) | 12 (OFX, PDF) | Upload |
| [Correo - Gmail](DATOS/Correo%20-%20Gmail) | Google Workspace mail | 4 (MBOX) | Gmail |
| [ERP - Sienge](DATOS/ERP%20-%20Sienge) | Sienge (construction ERP) | 6 (XLSX) | Upload |
| [Escaneos - Diário de obra](DATOS/Escaneos%20-%20Di%C3%A1rio%20de%20obra) | Paper site diary (RDO) | 189 (JPEG, PDF) | Upload |
| [Facturacion - NF-e NFS-e](DATOS/Facturacion%20-%20NF-e%20NFS-e) | NFS-e (national standard, Belo Horizonte) / NF-e (SEFAZ-MG) and NFS-e from suppliers | 469 (XML, PDF) | Upload |
| [Mensajería - WhatsApp](DATOS/Mensajer%C3%ADa%20-%20WhatsApp) | WhatsApp groups | 734 (JPG, OPUS, TXT) | Upload |

### What each source holds

- **Archivos - Google Drive** — *`Obras` (physical-financial schedule per site with revisions, monthly photo reports, photos), `Contratos de empreitada` (contracts, addenda, acceptance terms, subcontracts), `Orçamentos` (budget revisions), `Medições` (BM PDF + memória de cálculo xlsx; subcontractor measurements).* PDF, xlsx, jpg
- **Banco - Extratos** — *The company's only current account.* Monthly statement PDF and OFX
- **Correo - Gmail** — *Measurements sent and approved, invoices, supplier NF-e, purchase orders, collections, contract discussions.* One Google Takeout `.mbox` per mailbox
- **ERP - Sienge** — *Receivables, payables, purchase orders, cost centres, budget per site, supplier invoices booked.* Excel reports as Sienge exports them (title block, filters, Sienge column names): *Títulos a receber*, *Títulos a pagar* (with payments), *Pedidos de compra* (one row per item), *Centros de custo*, *Orçamento por obra* (one sheet per site), *Notas fiscais de entrada*
- **Escaneos - Diário de obra** — *Weather, workforce, activities and incidents, every working day.* Weekly scanned PDFs (one page per day, handwritten), and photos of the pages for the clinic
- **Facturacion - NF-e NFS-e**
  - `Emitidas` — *Invoices for the measurements.* XML (`NFSe` with the `DPS`) and the DANFSe PDF with QR code
  - `Recebidas` — *Materials and subcontractors.* NF-e XML (`nfeProc`) + DANFE PDF; subcontractors' NFS-e XML + DANFSe. Not every XML has its PDF
- **Mensajería - WhatsApp** — *Daily coordination on site, and **changes agreed with the client's inspector**.* One folder per group: `Conversa do WhatsApp com ‹grupo›.txt` exported from the engineer's phone, with the photos (`IMG-aaaammdd-WAnnnn.jpg`); audio and video as `<Mídia oculta>`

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
- [`onboarding/06-construtora-serra-do-ipe.md`](../../onboarding/06-construtora-serra-do-ipe.md) — onboarding card in English: who signs up, where each source lives and how to connect it, what ingesting it costs, and the test questions with their expected answers.

[Project dashboard](https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x) · [All ten companies](../../README.md)
