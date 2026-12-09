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
| Documents in `DATOS` | 2,308 files |

## Sources

Each folder in [`DATOS/`](DATOS) is one system, holding what that system exports. To rebuild this company in a Talonic workspace, connect each folder as the connector in the last column; **Upload** means Talonic has no connector for that system, so its files are uploaded. Full details per source: [`_CONTROL/ficha.md`](_CONTROL/ficha.md).

| Source | System | Files | Talonic connector |
|---|---|---|---|
| [Archivos - Serwer plików](DATOS/Archivos%20-%20Serwer%20plik%C3%B3w) | Windows file server | 134 (PDF, XLSX, DOCX) | Upload |
| [Combustible y peajes](DATOS/Combustible%20y%20peajes) | PaliwoNet fuel cards, EuroMyto / e-TOLL | 12 (CSV) | Upload |
| [Correo - Outlook](DATOS/Correo%20-%20Outlook) | Microsoft 365 | 716 (EML) | Outlook |
| [ERP - Comarch Optima](DATOS/ERP%20-%20Comarch%20Optima) | Comarch ERP Optima | 20 (XLSX) | Upload |
| [Escaneos - CMR POD](DATOS/Escaneos%20-%20CMR%20POD) | Office scanner and drivers' phones | 614 (PDF, JPEG, JPG) | Upload |
| [Facturacion - KSeF](DATOS/Facturacion%20-%20KSeF) | KSeF (national e-invoicing) | 793 (XML) | Upload |
| [GPS - Lokator](DATOS/GPS%20-%20Lokator) | Lokator GPS telematics | 12 (CSV) | Upload |
| [TMS - KursPlan](DATOS/TMS%20-%20KursPlan) | KursPlan TMS (SaaS) | 7 (CSV) | Upload |

### What each source holds

- **Archivos - Serwer plików** — *Contracts, rate cards, claims.* `Umowy` (framework contracts and addenda, PDF/DOCX), `Cenniki` (rate card per client and year, XLSX), `Reklamacje` (claim files and register)
- **Combustible y peajes** — *Fuel and tolls per vehicle.* Monthly CSV of card transactions; monthly toll report per vehicle, day and country
- **Correo - Outlook** — *Orders, POD, invoices, disputes, management.* One `.eml` per message in each mailbox (Outlook export)
- **ERP - Comarch Optima** — *Accounting, VAT registers, receivables.* Excel exports: Rejestr VAT sprzedaży / zakupów per month, Kontrahenci, Dziennik księgowań, Rozrachunki at 30.11.2026
- **Escaneos - CMR POD** — *Proof of delivery for international trips.* One scanned PDF per driver envelope (all CMRs handed in together), one per subcontractor envelope (originals posted with its invoice), and phone photos (JPG) sent from abroad
- **Facturacion - KSeF** — *Every sales and purchase invoice.* FA(3) XML per invoice (sales, corrections, purchases) and the UPO of each sending session
- **GPS - Lokator** — *Positions, stops, waiting.* Monthly CSV of stops (start, end, minutes, place, coordinates, type) and daily mileage per vehicle
- **TMS - KursPlan** — *Orders, trip planning, surcharges, ePOD.* CSV exports (`;`, UTF-8): zlecenia, kursy, pojazdy, naczepy, kierowcy, dopłaty, klienci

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
- [`onboarding/05-wislotrans-logistyka.md`](../../onboarding/05-wislotrans-logistyka.md) — onboarding card in English: who signs up, where each source lives and how to connect it, what ingesting it costs, and the test questions with their expected answers.

[Project dashboard](https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x) · [All ten companies](../../README.md)
