# 09 · Lindqvist Nordic Group AB — Ground truth (`verdad`)

> **Never uploaded to Talonic.** This folder is the answer key: what really happened in the five companies of the group, from which every document in `DATOS` is generated and against which Talonic's answers are checked.
> Spec: `../ficha.md`. Org chart and personas: `../organigrama_y_personas.md`.

## How it is made

- Generator: `_COMUN/generadores/verdad_09_lindqvist.py` (helpers in `comun.py`). Python 3, standard library only. Deterministic: fixed seed, two runs give byte-identical files.
- Regenerate from the `EMPRESAS` folder: `python3 _COMUN/generadores/verdad_09_lindqvist.py`, then `python3 _COMUN/generadores/datos_09_lindqvist.py --clean` for `DATOS`.
- The period is a parameter (`PERIOD`, `PRE` at the top of the generator). The engine starts on 1 Mar 2026 so that every item open at the opening date (31 May 2026) has its real invoice; only 1 Jun – 30 Nov 2026 is handed over.
- **One set of books per company**, each in its own chart (BAS for NG and SE in Fortnox, an SAP chart for DE, the Spanish PGC kept by the gestoría for ES, Sage 50 nominal codes for the UK), its own currency and its own voucher series. Every document in `DATOS` posts from these books: the Fortnox SIE4 file, the SAP and Sage exports, Spain's PDFs and the consolidation workbook all show the same amounts.
- `organigrama.csv` / `organigrama.json` come from `_COMUN/generar_organigramas.py`, not from this generator.

## Conventions

- CSV in UTF-8 with BOM, comma separator, dot as decimal mark, dates `YYYY-MM-DD`. Lists inside a cell are joined with `|`.
- Amounts in the company's own currency unless a `currency` column says otherwise. In journal tables a positive amount is a debit.
- Company codes: `NG` Lindqvist Nordic Group AB (parent), `SE` Lindqvist Sverige AB, `DE` Lindqvist Deutschland GmbH, `ES` Lindqvist Ibérica S.L., `UK` Lindqvist UK Ltd. People use the org-chart IDs (`lq01`…).
- Fiscal year 1 Jun – 31 May. Q1 FY 2026/27 = Jun–Aug 2026, Q2 = Sep–Nov 2026. "Today" in the fiction is 7 Dec 2026.
- Exchange rates: Kattegatt Bank AB's daily mid fixing (fictional). Sweden books foreign invoices at the rate of the invoice date and revalues open items at the last fixing of each month; the consolidation translates the P&L at each month's average and the balance sheet at the month's last fixing.

## Key answers

| Question | Answer |
|---|---|
| Do intercompany balances tie at 30 Nov 2026? (sample question) | **No.** Differences in SEK at the 30 Nov closing rate (`conciliacion_ic.csv`): **SE–DE 853,831.30** (invoice 50219 not in SAP, EUR 388,105.37, T02; invoice 49821 booked twice, EUR −314,255.12, T03; invoice 49559 paid EUR 3,250.00 short, T15) · **SE–ES 3,138,799.72** (invoice 50208 in transit, EUR 283,054.10, T21; invoice 49181 issued in SEK, residual SEK 11,150.50, T06; invoice 49660 typed by Spain EUR 630.00 higher, T05) · **SE–UK −138,737.46** (credit note 49442 posted by the UK as an invoice: GBP −11,026.40, T04) · **NG–ES 299,006.10** (interest accrued by the parent and not by Spain, EUR 27,000, T09) · DE–ES, NG–SE, NG–DE tie; NG–UK differs by −0.12 SEK (rounding) |
| Unreconciled IC difference in the correct November consolidation | SEK 4,152,899.53 (balance sheet) and −4,217,515.08 (P&L), shown as *Ej avstämd koncernintern differens* |
| Which subsidiary's gross margin dropped most in Q2 FY 2026/27, and why? | **UK**: 24.98% (Q1) → 22.26% (Q2), −2.72 points (`margenes_trimestrales.csv`). Causes: Sweden's transfer prices rose with the manufacturers' ≈4% increase of 1 Sep, which the UK could not pass on to Ashworth Food Systems (fixed-price framework agreement until 31 Mar 2027); and the GBP price list used **cost + 8%** instead of the agreed 6% (T10): GBP 46,568.21 overcharged Sep–Nov. Hollins Packaging also left in September. Spain −0.63 points; Germany +0.13; Sweden +0.47 |
| Management fees charged in excess of the annex (Jun–Nov) | Spain: Jun, Jul, Aug invoiced at the old EUR 35,190 instead of EUR 32,260 → **EUR 8,790.00** (T19). UK: September invoiced twice (2642 and 2643) → **GBP 33,060.00** (T07). Both sides booked them, so the IC reconciliation does not show them |
| Interest on the German loan, Q3 2026 | Note of 30 Sep at 4.60%: EUR 47,022.22. Agreement: 4.10% → EUR 41,911.11. **Excess EUR 5,111.11** (T08) |
| The October and November consolidation workbooks | October uses September's GBP closing rate 12.6388 instead of 12.6255 (T11): translation reserve SEK −15,336,050.75 instead of −15,288,481.84. November eliminates Germany's IC payable to Sweden with October's figure SEK 38,194,355.41 while SAP shows SEK 30,382,772.62 at 30 Nov (T12) |
| Group external revenue Jun–Nov 2026 | SEK 1,178,746,213.38 consolidated (SE SEK 566.9 M, DE EUR 29.87 M, ES EUR 11.68 M, UK GBP 11.84 M) |
| Consolidated result before tax Jun–Nov 2026 | SEK 44,874,437.71 (`consolidacion.csv`, November, version `correct`) |
| Dividend from Germany | EUR 1,500,000.00 resolved 15 Oct 2026, paid 5 Nov 2026; the parent booked it only on 5 Nov (T18), so at 31 Oct Germany shows a liability the parent does not have |

More totals in `_resumen.json`. Traps: `../trampas_intercompany.md` and `../trampas_consolidacion.md`; questions: `../preguntas_y_respuestas.md`.

## Tables

| File | What it holds |
|---|---|
| `empresa.json` | Group facts: the five companies with every identifier (org.nr, VAT, HRB, NIF, Companies House, bankgiro, IBAN), FX source, budget rates, headcount |
| `sociedades.csv` | One row per company |
| `tipos_cambio_diarios.csv` | Daily fixings EUR/SEK, GBP/SEK and the EUR/GBP cross (Feb – Dec 2026) |
| `tipos_cambio_mensuales.csv` | Monthly average and closing rates used by the consolidation (May – Nov 2026) |
| `clientes.csv` | ≈ 360 customers of SE, DE, ES and UK: system ID, name, country, VAT number with check digit, tier, weight, terms, payment behaviour (`ontime`/`late`, Spain: `remesa`/`transfer`), contact, address. `group_key` marks Nordvik (three IDs in three systems), Ashworth and Hollins |
| `proveedores.csv` | Suppliers per company: ID in the company's system, currency, kind (goods or expense type), frequency, amount or share |
| `productos.csv` | The 41 articles that appear on intercompany invoices, with Sweden's cost in SEK |
| `facturas_venta.csv` | Every external customer invoice and credit note in or open during the period: number, dates, currency, net, VAT, VAT code, payment date, open at 30 Nov |
| `facturas_compra.csv` | Every external supplier invoice in or open during the period, with Spanish rent withholdings |
| `intercompany.csv` | Every intercompany document (goods, credit notes, management fees, interest notes, the dividend): seller's number and booking date, the buyer's booking(s) and amount, payments, VAT treatment, price basis, trap |
| `intercompany_lineas.csv` | Lines of the goods invoices and credit notes: SKU, quantity, unit price, Sweden's unit cost |
| `prestamos_intragrupo.csv` | The three loans from the parent: principal, rate, day count, interest schedule |
| `management_fees.csv` | Agreed vs invoiced management fee per company and month |
| `libro_diario.csv` | Every journal line of the five companies, 1 Jun – 30 Nov 2026: series and voucher number as each system numbers them, local account and its group account, amount, transaction currency and amount, IC partner, customer/supplier, text, source document |
| `saldos_apertura.csv` | Opening balance of every account at 31 May 2026 (after closing FY 2025/26) |
| `balances_mensuales.csv` | Balance of every account at each month end (P&L accounts from 1 Jun) |
| `plan_de_cuentas.csv`, `plan_grupo.csv` | Local charts and the group chart (*koncernkontoplan*) they map to |
| `consolidacion.csv` | Consolidation per month end in SEK: each company translated, eliminations, consolidated. `version = correct`, plus the October and November figures **as in the workbooks** (with T11 and T12) |
| `conciliacion_ic.csv` | IC reconciliation per pair and month: seller's receivable and buyer's payable (local and SEK), difference and the documents behind it |
| `margenes_trimestrales.csv` | Gross margin per operating company, Q1 and Q2 FY 2026/27 |
| `iva_declaraciones.csv` | VAT returns per company: period, output, input, payable, due and paid dates |
| `nominas_resumen.csv` | Monthly payroll totals per company (**HR-sensitive**: only Sofia Lindberg, the CFO and the CEO should see it) |
| `eventos.csv` | Timeline of the story and the traps |
| `documentos.csv` | Every file in `DATOS` (1,524): path, type, company, the record it shows (`ref`), date, note, trap. Written by `datos_09_lindqvist.py` |
| `correos.csv` | Every e-mail message (737): date, sender, recipients, subject, attachments, the exported mailboxes that hold it, Message-ID, kind (`ic_invoice`, `close_request`, `close_reply`, `fact`, `remittance`, `reminder`, `supplier_invoice`, `noise`…), related record and fact |
| `organigrama.csv`, `organigrama.json` | People, titles, reporting line and access level |
| `_resumen.json` | Totals and key answers, recomputed on every run |
