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

## Sources

Each folder in [`DATOS/`](DATOS) is one system, holding what that system exports. To rebuild this company in a Talonic workspace, connect each folder as the connector in the last column; **Upload** means Talonic has no connector for that system, so its files are uploaded. Full details per source: [`_CONTROL/ficha.md`](_CONTROL/ficha.md).

| Source | System | Files | Talonic connector |
|---|---|---|---|
| [Banco y TPV](DATOS/Banco%20y%20TPV) | Banc Mediterrani d'Empreses (fictional) | 19 (PDF, CSV, N43) | Upload |
| [Contabilidad - Holded](DATOS/Contabilidad%20-%20Holded) | Holded | 8 (XLSX, PDF) | Upload |
| [Correo - Gmail](DATOS/Correo%20-%20Gmail) | Google Workspace | 4 (MBOX) | Gmail |
| [Facturacion - Verifactu](DATOS/Facturacion%20-%20Verifactu) | Holded (Verifactu-compliant invoicing system) | 1,225 (PDF, XML, XLSX) | Upload |
| [Marketplace - Amazon](DATOS/Marketplace%20-%20Amazon) | Amazon Seller Central | 95 (PDF, TXT, CSV) | Upload |
| [Tienda - PrestaShop](DATOS/Tienda%20-%20PrestaShop) | PrestaShop 8 (B2B shop) | 903 (PDF, CSV) | Upload |
| [Transportistas](DATOS/Transportistas) | Each carrier's customer portal | 650 (PDF, CSV, XLSX) | Upload |

### What each source holds

- **Banco y TPV** — *Account and card terminal.* Monthly statements in **Norma 43** (AEB cuaderno 43) and the monthly card-terminal settlements (PDF) with the operation detail (CSV); the card-terminal contract
- **Contabilidad - Holded** — *Invoicing, purchases, accounting, taxes.* Excel exports: sales invoices, purchase invoices, contacts, products, journal (Libro diario), purchase orders; modelo 303 for Q2 and Q3 as filed (PDF)
- **Correo - Gmail** — *Orders by email, suppliers, administration, customer service.* Four mailboxes in Google Takeout format (`.mbox`): `pedidos@`, `administracion@`, `compras@`, `atencioncliente@`
- **Facturacion - Verifactu** — *Issued invoices and their records.* One PDF per complete invoice and credit note (with QR); the monthly Verifactu registry export (XML records with chained hash) and the *Libro registro de facturas expedidas* (xlsx). Received invoices as each supplier sent them (PDF, Catalan or Spanish)
- **Marketplace - Amazon** — *Consumer orders.* All Orders report (tab-separated .txt, monthly), Settlement reports (Flat File V2, tab-separated, one per settlement), returns report, and the invoices downloaded for buyers who asked for one
- **Tienda - PrestaShop** — *Orders, customers, catalogue.* CSV exports with PrestaShop field names (`orders`, `order_detail`, `customer`, `address`, `product`, `order_history`, `order_state`), `;`-separated UTF-8; delivery slips (`Albaranes`) as PDF, one per shipped order
- **Transportistas** — *Labels, pickups, invoices.* Labels (one PDF per carrier and day, one label per page), pickup manifests signed by the driver, monthly invoices (PDF) with the shipment detail (CSV/XLSX as each carrier provides it)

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
- [`onboarding/10-almacenes-garbi-distribucion.md`](../../onboarding/10-almacenes-garbi-distribucion.md) — onboarding card in English: who signs up, where each source lives and how to connect it, what ingesting it costs, and the test questions with their expected answers.

[Project dashboard](https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x) · [All ten companies](../../README.md)
