# 04 · Delorme & Vasseur Conseil SAS — Ground truth (`verdad`)

> **Never uploaded to Talonic.** This folder is the answer key: what really happened in the firm, from which every document in `DATOS` is generated and against which Talonic's answers are checked.
> Spec: `../ficha.md`. Org chart and personas: `../organigrama_y_personas.md`. Traps: `../trampas_*.md`. Questions: `../preguntas_y_respuestas.md`.

## How it is made

- Generator: `_COMUN/generadores/verdad_04_delorme_vasseur.py` (helpers in `comun.py`). Python 3, standard library only. Fixed seed: two runs give byte-identical files.
- Regenerate from the `EMPRESAS` folder: `python3 _COMUN/generadores/verdad_04_delorme_vasseur.py`, then `python3 _COMUN/generadores/datos_04_delorme_vasseur.py --clean` for `DATOS`.
- The period (`START`, `END`) is a parameter at the top of the generator. Missions still running in June keep their history from their start (February – May 2026), so budgets, acomptes and balances are complete; documents are only produced for the period, except lettres de mission and proposals of running missions.
- `organigrama.csv` / `organigrama.json` come from `_COMUN/generar_organigramas.py`, not from this generator.
- The `*_documentos.csv` tables are written by the `DATOS` generator (`_COMUN/generadores/d04`): one row per file, with what it shows.

## Conventions

- CSV in UTF-8 with BOM, comma separator, dot as decimal mark, dates `YYYY-MM-DD`. Lists inside a cell are joined with `|`.
- Money in EUR. `ht` = net of VAT, `tva` = VAT, `ttc` = gross.
- People use the org-chart IDs (`dv01`…`dv60`); `dv61` is Kévin Blanc, who left on 30 Sep 2026; `ext1`–`ext3` are the freelancers. Clients `C01`–`C15` (private) and `P01`–`P07` (public). Suppliers `F01`–`F16`. Missions use their Harvest project code (`STR-2603`, `TRF-2601P`…; `P` = public).
- Fiscal year 1 June – 31 May. Period of the documents 1 Jun – 30 Nov 2026; export 7 Dec 2026.
- 1 billable day = 8 hours in Harvest. Régie invoices round days per grade to two decimals; Harvest amounts are hours × (daily rate / 8).

## Tables

| File | What it holds |
|---|---|
| `empresa.json` | Identifiers (SIREN, SIRET, VAT, RCS, NAF, IBAN), fiscal year, FY 2025-26 figures |
| `personas.csv` | 64 people: 61 employees (60 at the end + the leaver) and 3 freelancers; grade, practice, manager, entry and exit dates, monthly gross, PAS rate, whether they use Harvest |
| `clientes.csv` | 22 clients with every name they go by (Harvest, Pennylane, SharePoint folder), SIREN/SIRET/VAT, payment terms, Chorus Pro service code and whether an engagement number is required |
| `misiones.csv` | 29 missions: client, practice, partner, engagement manager, LDM signature date, start, LDM end, real end of work, forfait amount and budgeted days, expenses rule, acompte, milestones, daily rates by grade, team |
| `harvest_temps.csv` | Every time entry from Feb 2026 (`in_export` = in the Jun – Nov export), with the invoice that covers it (empty = not invoiced), the date it was entered and the trap it belongs to |
| `harvest_frais.csv` | Expenses logged in Harvest: amount incl. VAT, VAT rate, net, how it was paid (`agence` = travel agency statement, `ndf` = expense report), invoice that re-billed it and, for the double billing, the second invoice |
| `factures_clients.csv` / `_lignes.csv` | Every invoice and credit note (Feb – Nov), with lines, payments, balance and status at 30 Nov, Chorus fields and traps |
| `encaissements.csv` | Payments received (bank transfers; public bodies through the Treasury) |
| `chorus_depots.csv` / `chorus_statuts.csv` | Each Chorus Pro deposit (Chorus id, engagement, service code, legal payment term) and its status history |
| `engagements.csv` | Public purchase orders / legal commitments with their amount and what has been invoiced against them |
| `fournisseurs.csv` / `factures_fournisseurs.csv` | Suppliers and their invoices (channel: PDF by email or Factur-X through the platform; `booked_copy` = 2 is the duplicate booking) |
| `paie.csv` | One row per payslip: gross, employee and employer contributions, meal vouchers, net before tax, taxable net, PAS, net paid, employer cost |
| `ecritures.csv` | The Pennylane ledger (journals AN, VT, HA, PAIE, NDF, OD, BQ): the source of the grand livre, the balance and the FEC |
| `balance.csv` | Trial balance at 30 Nov 2026 |
| `tva.csv` | Monthly VAT returns (CA3): collected, deductible, due, payment date |
| `hechos_correo.csv` | Facts that live only in email (`H01`–`H16`) |
| `reuniones.csv` | Teams meetings (`TEAMS-01`–`TEAMS-22`) |
| `eventos.csv` | The story of the period |
| `propositions.csv` | Commercial proposals and their versions (won, lost, pending) |
| `documentos.csv` | Written by the DATOS run: one row per file in `DATOS` (system, type, reference, client, mission, date) |
| `correos.csv` | Written by the DATOS run: one row per email (thread, sender, recipients, attachments, mailboxes where it was exported, fact) |
| `_resumen.json` | Key totals: revenue, unbilled hours by client, mission days, utilisation, bank balance |

## Key answers

| Question | Answer |
|---|---|
| Invoiced Jun – Nov 2026 (net of credit notes, excl. VAT) | EUR 3,938,650.82 (fees 3,912,311.80 + re-billed expenses 26,339.02) |
| Billable Harvest hours not invoiced (Jun – Nov export) | 5,456 h, EUR 739,858.45 at Harvest rates: mostly November régie (invoiced on 8 Dec) and forfaits between milestones; anomalies Berthier (48 h, T01) and Velcor STR-2603 (75 h, T08) |
| Revermont forfait | 131.7 days for 104 sold, no avenant |
| Chorus Pro rejections | FAC-2026-0184 (CHI, no engagement number), FAC-2026-0241 (INSMT, no service code) |
| Bank balance at 30 Nov 2026 | EUR 1,390,900.83 (ledger only) |
| Headcount at 30 Nov 2026 | 60 (PayFit); Harvest lists 54 people |

All answers, with evidence paths: `../preguntas_y_respuestas.md` (recomputed from these tables by `d04/preguntas.py`).
