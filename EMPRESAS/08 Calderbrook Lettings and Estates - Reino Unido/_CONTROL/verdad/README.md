# 08 · Calderbrook Lettings & Estates Ltd — Ground truth (`verdad`)

> **Never uploaded to Talonic.** This folder is the answer key: what really happened, from which every document in `DATOS` is generated.
> Spec: `../ficha.md`. Org chart and personas: `../organigrama_y_personas.md`. Traps: `../trampas_*.md`. Questions: `../preguntas_y_respuestas.md`.

## How it is made

- `python3 _COMUN/generadores/verdad_08_calderbrook.py` (standard library + `comun.py`; per-item seeds, deterministic).
- `python3 _COMUN/generadores/datos_08_calderbrook.py --clean` builds `DATOS` (≈ 40 s) and writes `correos.csv`, `onedrive_documentos.csv`, the trap files and the question key. Two runs give byte-identical files. `--samples` writes one file of each type to `MUESTRAS/08`.
- The period is a parameter (`P_START`, `P_END` in the truth generator). Everything is simulated from 1 May 2026 so the first statement payouts exist.

## Conventions

- CSV in UTF-8 with BOM, comma separator, dot decimal, ISO dates. Money in GBP. Lists inside a cell joined with `|`.
- Codes: landlords `L001…`, properties `P001…`, units `U0001…`, tenants `T00001…`; tenancies use Arthur IDs (`TNC-…`); works orders `WO-…`; Fixflo issues `FX-…`.
- People use the org-chart IDs (`cb01`…) plus `cb12`–`cb40` for the teams.

## Key answers

| Question | Answer |
|---|---|
| Portfolio | 524 properties, 566 units, 314 landlords; 557 units occupied at 30/11/2026 |
| Revenue | Jun–Nov 2026 £663,768.70 net (landlord fees £544,672.20, sales £119,096.50); FY 2025/26 £1,267,798 |
| Gas expired at 07/12/2026 (sample question) | 151 Spenser Road, LS2 6SR (2026-09-16): vacant; 81 Harland Avenue, LS8 3BH (2026-10-11): Jacob Allen; Oksana Martin; Jade Stewart; 70 Ashgrove Gardens, LS8 1LU (2026-10-16): Connor Turner; Ruby Mitchell; 132 Cliffe Road, LS6 5GT (2026-11-18): Nathan Atkinson, Stacey Cooper, Joshua Gill, Harry Ali, Aleksandra Adeyemi, Susan Martin |
| Gas expiring in 30 days | 12 properties (see `_resumen.json`) |
| Client account | Opening 31/05 £621,242.40; closing 30/11 £575,969.28; reconciles to zero with statements, floats, deposits pending, unidentified receipts and traps S1, S2, C1 |
| Unidentified receipts | 5, £5,240.00 |
| Volumes | 94 new lets, 91 tenancies ended, 69 Section 13 notices, 150 CP12, 47 EICR, 14 EPC, 819 works orders, 41 sales completed |

## Tables

| File | Rows | What it holds |
|---|---|---|
| `empresa.json` | — | Company identifiers, bank accounts, deposit scheme, period, revenue |
| `staff.csv` | 40 | The 40 employees (11 from the org chart + their teams): title, reporting line, access level, email, salary (confidential) |
| `landlords.csv` | 314 | Landlords: Arthur contact ID, display name, Xero contact name, bank payee as it shows in the bank, service level, commission rate in Arthur, agreed rate note, float |
| `properties.csv` | 524 | Properties: Arthur ref, address, portfolio (North Leeds / City Centre), type, bedrooms, landlord, gas supply, EPC rating, HMO |
| `units.csv` | 566 | Lettable units (whole property, HMO room or flat in Calder Mill): market rent |
| `tenants.csv` | 1122 | Tenants (Arthur contact IDs), guarantors for students |
| `tenancies.csv` | 647 | Tenancies active at any time since 1 May 2026: start, end, notice, rent at start, current rent (Arthur), agreement rent, due day, deposit, payment behaviour |
| `rent_reviews.csv` | 69 | Section 13 notices: served, effective, old rent, rent in the notice, rent entered in Arthur, rent the tenant actually pays, valid or not |
| `certificates.csv` | 1688 | Gas Safety Records, EICRs and EPCs: issue, expiry, contractor, engineer (Gas Safe ID), result, appliances, whether Arthur was updated |
| `deposits.csv` | 647 | Deposits: amount received, date received, date protected, scheme ref, date prescribed information served, amount on the certificate, trap |
| `issues.csv / works_orders.csv` | 952 / 819 | Fixflo issues and works orders: contractor, quote, approved amount, landlord approval date, status, completed, invoice |
| `contractor_invoices.csv / contractor_invoice_lines.csv` | 190 / 792 | Contractor invoices (per job or monthly with a schedule), when paid from the client account and in which statement(s) deducted |
| `rent_transactions.csv` | 7897 | Arthur rent ledger from 1 May 2026: rent charges, payments, deposits received; link to the bank line |
| `client_bank.csv` | 6051 | Every line of the client account (Aire Valley Bank) with running balance |
| `office_bank.csv` | 144 | Every line of the office account (Pennine Mutual) with running balance |
| `statements.csv / statement_lines.csv` | 2152 / 12201 | Landlord statements May-Nov 2026 (May is paid on 1 June): brought forward, income, fees, expenses, paid, carried forward, bank payment |
| `unidentified_receipts.csv` | 5 | Client account receipts never allocated in Arthur (trap S5) |
| `hechos_comision_aldermoor.csv` | 3 | Aldermoor commission charged at 14% vs 12% agreed by email, per statement (trap S4) |
| `sales.csv` | 62 | Estate agency sales: price, parties, solicitors, agreed, completion, fee, invoice, payment |
| `xero_invoices.csv / xero_invoice_lines.csv` | 2180 / 3820 | Xero sales invoices: landlord fee invoices per statement and sales fee invoices |
| `xero_bills.csv / payroll.csv / vat_returns.csv` | 80 / 7 / 3 | Office bills, monthly payroll summary, VAT returns |
| `eventos.csv` | 31 | Timeline of the story and of each trap |
| `trampas.csv` | 33 | The traps: code, topic, what, where it shows, correct answer, naive answer |
| `correos.csv` | 673 | Every email in Correo - Outlook: thread, position, date, from, to, cc, subject, attachments, mailbox, type, related record, fact (written by the DATOS run) |
| `onedrive_documentos.csv` | 863 | Every document in OneDrive and Fixflo quotes with the record it belongs to (written by the DATOS run) |
| `_resumen.json` | — | Totals and key answers, recomputed on every run |
| `organigrama.csv / organigrama.json` | 11 | Org chart (from _COMUN/generar_organigramas.py) |
