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

## Sources

Each folder in [`DATOS/`](DATOS) is one system, holding what that system exports. To rebuild this company in a Talonic workspace, connect each folder as the connector in the last column; **Upload** means Talonic has no connector for that system, so its files are uploaded. Full details per source: [`_CONTROL/ficha.md`](_CONTROL/ficha.md).

| Source | System | Files | Talonic connector |
|---|---|---|---|
| [Archivos - SharePoint](DATOS/Archivos%20-%20SharePoint) | SharePoint | 144 (PDF, DOCX) | SharePoint |
| [Contabilidad - Pennylane](DATOS/Contabilidad%20-%20Pennylane) | Pennylane | 5 (XLSX, TXT) | Upload |
| [Correo - Outlook](DATOS/Correo%20-%20Outlook) | Microsoft 365 / Outlook | 342 (EML) | Outlook |
| [Facturacion](DATOS/Facturacion) | Pennylane invoicing / Email / Pennylane e-invoicing / Chorus Pro (public e-invoicing portal) | 152 (PDF, CSV) | Upload |
| [Horas - Harvest](DATOS/Horas%20-%20Harvest) | Harvest | 11 (CSV) | Upload |
| [RRHH - PayFit](DATOS/RRHH%20-%20PayFit) | PayFit | 365 (PDF, XLSX) | Upload |
| [Reuniones - Teams](DATOS/Reuniones%20-%20Teams) | Microsoft Teams | 44 (DOCX, VTT) | Microsoft Teams |

### What each source holds

- **Archivos - SharePoint**
  - `Clients` — *The only client register: one *fiche client* per client (Word).* 22 `.docx`
  - `Propositions commerciales` — *Proposals, with versions; lost ones too.* PDF (and some Word drafts)
  - `Lettres de mission` — *Signed LDMs, avenants, public purchase orders.* Signed scans, e-signed PDFs, unsigned drafts next to signed ones
  - `Livrables` — *Reports and steering-committee decks (*comités de pilotage*).* PDF
- **Contabilidad - Pennylane** — *Bookkeeping.* Grand livre and balance (Excel), customer and supplier invoice lists (Excel), **FEC** `509760559FEC20270531.txt` (18 columns, tab-separated, à-nouveaux on 1 Jun)
- **Correo - Outlook** — *Everything with clients and inside the firm: proposals, LDMs, invoices to private clients, reminders, supplier invoices before September, staffing.* Six mailboxes exported as one `.eml` per message, in Outlook folders (`Boîte de réception`, `Éléments envoyés`, `Courrier indésirable`): Marc Vasseur, Hélène Delorme, Sophie Fournier, comptabilite@ (shared: Nathalie, Laetitia), Julien Moreau, Antoine Roux
- **Facturacion**
  - `Factures clients` — *Customer invoices and credit notes.* One Factur-X PDF per document (PDF/A-3 with the embedded CII XML `factur-x.xml`)
  - `Factures fournisseurs` — *Supplier invoices.* Each supplier's own PDF; Factur-X from September for five suppliers
  - `Chorus Pro` — *Invoices to public bodies.* Export of invoices issued with status history (déposée, mise à disposition, rejetée, mandatée, mise en paiement), engagement number and service code; the deposit receipt of each invoice
- **Horas - Harvest** — *Time and expenses.* CSV exports with Harvest's real columns: detailed time report (one file per month), expenses, projects (with budget and invoiced amounts since the start of each project), clients, people (including contractors and archived users)
- **RRHH - PayFit** — *Payroll.* Payslips (one PDF per employee per month, **sensitive**), monthly payroll journal (Excel), staff register (*registre unique du personnel*)
- **Reuniones - Teams** — *Steering committees, staffing meetings, monthly billing review.* `.vtt` transcripts and Word minutes (*comptes rendus*)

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
- [`onboarding/04-delorme-vasseur-conseil.md`](../../onboarding/04-delorme-vasseur-conseil.md) — onboarding card in English: who signs up, where each source lives and how to connect it, what ingesting it costs, and the test questions with their expected answers.

[Project dashboard](https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x) · [All ten companies](../../README.md)
