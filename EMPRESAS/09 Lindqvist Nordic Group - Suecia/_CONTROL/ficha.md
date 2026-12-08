# 09 · Lindqvist Nordic Group AB — Company profile (ficha)

> Fictional company for Talonic's synthetic test bench. Batch 1 ("The extremes").
> This file lives in `_CONTROL` and is **never uploaded to Talonic**. It is the spec that the ground truth (`_CONTROL/verdad`) and everything in `DATOS` are generated from.
> Owner: Martin · Version 1.1 · 8 Dec 2026 · figures match the generated truth in `verdad/` (exact totals in `verdad/_resumen.json`)
> Org chart and onboarding personas: `_CONTROL/organigrama_y_personas.md`

## 1. At a glance

| | |
|---|---|
| Group | Lindqvist Nordic Group AB (parent, Gothenburg) and four operating companies |
| Sector | Industrial distribution: bearings, power transmission, pneumatics, hydraulics, seals and maintenance supplies, sold to manufacturers (OEM) and maintenance workshops (MRO) |
| Founded | 1987 by Gunnar Lindqvist in Gothenburg; run since 2015 by his son Johan Lindqvist (Group CEO). Germany acquired 2011, UK 2016, Spain 2019 |
| Employees | 600: Sweden 248, Germany 155, UK 99, Spain 83, group functions 15 |
| Revenue FY 2025/26 | ≈ SEK 2.4 billion external net revenue (Sweden SEK 1.15 bn, Germany EUR 60 M, UK GBP 24 M, Spain EUR 24 M) |
| Currencies | SEK (group and Sweden), EUR (Germany, Spain), GBP (UK). Group reporting currency: SEK |
| Fiscal year | **1 June – 31 May** for every company (*brutet räkenskapsår*). FY 2026/27 started on 1 June 2026 |
| Languages | Swedish (Sweden, group), English (group to subsidiaries, UK), German (Germany), Spanish (Spain) |
| Formats | SE: 2026-06-30, 1 234 567,89 kr · DE: 30.06.2026, 1.234.567,89 € · ES: 30/06/2026, 1.234.567,89 € · UK: 30/06/2026, £1,234,567.89 |
| Data period | 1 Jun 2026 – 30 Nov 2026 (6 months, Q1 and Q2 of FY 2026/27). Opening balances at 31 May 2026. "Today" in the fiction is 7 Dec 2026, the day of the export |

### Legal entities

| Code | Company | Country, city | Identifiers (fictional, valid check digits) | Books kept in | Bank (fictional) |
|---|---|---|---|---|---|
| NG | Lindqvist Nordic Group AB (parent) | Sweden, Gothenburg | Org.nr 556352-1508 · Momsreg.nr SE556352150801 · Bankgiro 560-4822 | Fortnox (own company) | Kattegatt Bank AB |
| SE | Lindqvist Sverige AB | Sweden, Gothenburg (Hisings Backa) | Org.nr 559892-3323 · Momsreg.nr SE559892332301 · Bankgiro 534-1235 | Fortnox | Kattegatt Bank AB |
| DE | Lindqvist Deutschland GmbH | Germany, Hamburg (Billbrook) | USt-IdNr. DE237428620 · HRB 118452, Amtsgericht Hamburg · Steuernummer 47/731/02286 | SAP (company code LQDE) | Elbufer Bank AG |
| ES | Lindqvist Ibérica S.L. | Spain, Paterna (Valencia) | NIF B21726617 · VAT ESB21726617 · Registro Mercantil de Valencia | External *gestoría* (Turia Assessors S.L.P.): **no system access, PDFs only** | Banco de Levante S.A. and Caixa Turia S.C.C. |
| UK | Lindqvist UK Ltd | UK, Manchester (Trafford Park) | Company no. 10284417 · VAT GB234799329 | Sage 50 Accounts | Pennine & Mersey Bank plc |

## 2. What the group does

- **One central warehouse.** Lindqvist Sverige AB buys from European manufacturers (mostly EUR) and holds the group's main stock in Hisings Backa. It sells to Swedish, Danish, Finnish and Norwegian customers and supplies the three subsidiaries.
- **Subsidiaries sell locally.** Germany, Spain and the UK sell to manufacturers and maintenance workshops in their own markets. They buy part of their stock from Sweden (Germany ≈ 40%, UK ≈ 55%, Spain ≈ 70%) and the rest from local suppliers. Hamburg also stocks pneumatics and ships them to Valencia once a month.
- **How customers are billed.** Large customers get a weekly or fortnightly collective invoice (*samlingsfaktura*); small ones one invoice a month. Spain collects most invoices by SEPA direct-debit batches (*remesas*).
- **Seasonality.** Swedish industry stops in July (*industrisemester*); Spain stops in August. September to November is the strong season.
- **Intercompany flows** (all in the `Intercompany` folder and in each company's books):
  1. **Goods.** Sweden invoices each subsidiary weekly for the goods shipped, in the buyer's currency (EUR to Germany and Spain, GBP to the UK), at **cost plus 6%** (transfer-pricing agreement of 2023). Germany invoices Spain monthly for pneumatics, at cost plus 6% as well.
  2. **Management fees.** The parent charges every operating company for group functions (management, finance, IT, HR): budgeted cost pool plus 5%, split by an allocation key based on FY 2025/26 external revenue (SE 48%, DE 28%, ES 11%, UK 13%), fixed monthly amounts in each company's currency (annex to the Management Services Agreement).
  3. **Intra-group loans.** The parent has lent to Germany (EUR 4.0 M, fixed 4.10%, interest quarterly), the UK (GBP 1.5 M, fixed 5.85%, interest half-yearly) and Spain (EUR 1.2 M, fixed 4.50%, interest annually on 31 May).
  4. **Dividend.** Germany pays the parent a EUR 1.5 M dividend (shareholders' resolution October 2026, paid November 2026).
- **VAT.** Swedish goods to Germany and Spain are intra-EU supplies (0%, reverse charge at the buyer); to the UK they are exports (0%), and the UK accounts for import VAT with postponed VAT accounting. Management fees are services taxed at the buyer (reverse charge / *Steuerschuldnerschaft des Leistungsempfängers* / *inversión del sujeto pasivo*).
- **Group close.** Each company closes its month in its own system; by the 5th working day it sends its trial balance and intercompany balances to Gothenburg. Erik Johansson consolidates in Excel (*Koncernkonsolidering*), Maria Nilsson reconciles intercompany (*IC-avstämning*), Karin Andersson signs off the monthly report to the board.

## 3. Customers (≈ 360)

| Company | Customers | Notes for the story |
|---|---:|---|
| SE | ≈ 140 | Swedish manufacturers and paper/steel/food plants in West Sweden; ≈ 15 in Denmark, Finland (EU, reverse charge) and Norway (export). Fortnox customer numbers 10001… |
| DE | ≈ 90 | Northern Germany, plus Austria, Poland and the Netherlands (intra-EU). SAP debtor numbers 200001… |
| ES | ≈ 60 | Valencia, Castellón and Murcia (ceramics, packaging, food, automotive suppliers), a few in Portugal. Gestoría accounts 43000001… |
| UK | ≈ 70 | North-west England and Yorkshire, a few in Ireland (export). Sage account codes such as `ASHWO001` |

- **Nordvik Food Machinery** is a customer of three companies under three names and three IDs: *Nordvik Food Machinery AB* (SE), *Nordvik Lebensmitteltechnik GmbH* (DE) and *Nordvik Food Machinery Ltd* (UK). Only the group view adds them up.
- **Ashworth Food Systems Ltd** is the UK's largest customer, on a fixed-price framework agreement until 31 March 2027 (in OneDrive): the UK cannot pass on the September price increase to it.
- **Hollins Packaging Ltd** (UK) moves to a competitor from September 2026.

## 4. Suppliers (73 distinct, 81 supplier records across the five companies)

- **Manufacturers** that supply Sweden's central stock, invoiced in EUR (intra-EU acquisitions) or SEK: bearings, power transmission, hydraulics, pneumatics, seals. All fictional (e.g. *Brenner Wälzlager GmbH*, *Tecnotrasmissioni Lombarda S.p.A.*, *Hydroflex Oy*, *Svenska Tätningsfabriken AB*). From **1 September 2026** the main manufacturers raise prices by ≈ 4%.
- **Local suppliers** in each country: warehouse rent, freight and haulage, energy, IT, forklifts, packaging, temporary staff, insurance, audit and advisers (Spain: the *gestoría*).
- **The parent's own suppliers:** IT licences, audit (*Revisionsbyrån Kvarnström & Åberg KB*), legal advisers, office.

## 5. Systems and what each one hands over

One folder per company inside `DATOS`, plus `Intercompany`. Bank statements are handed over only by Spain (as PDFs).

| Folder in `DATOS` | System | What is handed over | How counterparties are identified |
|---|---|---|---|
| `SE - Lindqvist Nordic Group AB och Lindqvist Sverige AB/ERP - Fortnox/<company>` | Fortnox, one company each for NG and SE | Excel lists of customer and supplier invoices (*Kundfakturor*, *Leverantörsfakturor*), customer and supplier registers (CSV), open items at 30 Nov (*Kundreskontra*, *Leverantörsreskontra*), the **SIE4 file** (all vouchers Jun–Nov with opening balances, PC8 encoding), monthly balance and income reports (PDF), VAT returns (*Momsdeklaration*) and EU sales lists (*Periodisk sammanställning*) | Fortnox customer/supplier number, org.nr, VAT number |
| `SE - …/Konsolidering - Excel` | Excel on SharePoint | Monthly consolidation workbook *Koncernkonsolidering 2026-MM.xlsx* (rates, each company's trial balance mapped to the group chart, translation to SEK, IC matrix, eliminations, consolidated P&L and balance sheet), the group chart and mapping, an old version | Company code (NG, SE, DE, ES, UK) and group account |
| `SE - …/Correo - Outlook` | Microsoft 365 | Mailboxes of Erik Johansson, Maria Nilsson, Karin Andersson and the shared `ekonomi@` mailbox, one `.eml` per message | Email domain and signature |
| `SE - …/Archivos - SharePoint` | SharePoint (*Ekonomi*) | *Avtal* (customer framework agreements, supplier agreements, lease, bank facility), *Styrelseprotokoll* (board minutes of NG and SE, annual general meeting), *Koncernredovisning* (annual report FY 2025/26, group year-end workbook, monthly board reports, FX rate table, transfer-pricing policy) | Full legal names |
| `DE - Lindqvist Deutschland GmbH/ERP - SAP` | SAP S/4HANA, company code LQDE | Customer and vendor line items (*Debitorenposten*, *Kreditorenposten*), G/L journal (*Hauptbuch*), monthly G/L balances (*Sachkontensalden*), customer and vendor master data, VAT returns (*UStVA*) and EC sales lists (*ZM*) | SAP debtor/creditor number; Swedish companies as *verbundene Unternehmen* with trading partner |
| `DE - …/Correo - Outlook` | Microsoft 365 | Mailboxes of Claudia Richter and the shared `buchhaltung@` mailbox (German) | Email domain |
| `ES - Lindqvist Ibérica S.L./Documentación enviada (PDF)` | None: what Carmen Ruiz sends by email or drops in the shared folder | Monthly close pack per month: trial balance (*sumas y saldos*), VAT books (*libro registro de facturas emitidas / recibidas*), bank statements from two banks, ledger of group accounts (*mayor de cuentas del grupo*), Modelo 303 and 349, scanned intercompany invoices with Spain's entry stamp, IC balance confirmation; annual accounts and minutes of the shareholders' meeting | NIF, gestoría account code (4000xxxx / 4300xxxx) |
| `UK - Lindqvist UK Ltd/Contabilidad - Sage` | Sage 50 Accounts | CSV exports: audit trail, customer and supplier lists, monthly aged debtors and creditors, monthly trial balance, VAT returns (MTD) | Sage account code (`ASHWO001`, `LQSE0001`) |
| `UK - …/Archivos - OneDrive` | OneDrive (Amy Collins) | Monthly management accounts (xlsx), customer framework agreements, warehouse lease, board minutes of Lindqvist UK Ltd, VAT submission receipts | Legal names |
| `Intercompany` | Shared folder of group finance | Every intercompany invoice and credit note as PDF (goods, management fees, interest notes), the intra-group agreements (transfer pricing, management services with the allocation-key annex, three loan agreements), monthly IC reconciliation workbooks (*IC-avstämning*), signed balance confirmations at 30 Sep, interest calculations | Company names and IC customer/supplier codes in each system |

## 6. Who does what

Names refer to the org chart.

1. **Monthly close in each company.** Sweden: the finance team under Karin Andersson in Fortnox. Germany: Claudia Richter in SAP. UK: Amy Collins in Sage. Spain: Carmen Ruiz collects documents and the gestoría keeps the books; Carmen emails the PDFs to Gothenburg.
2. **Intercompany invoicing.** Sweden's order desk invoices the weekly shipments from Fortnox; the parent's invoices (management fees, interest) are raised by Maria Nilsson.
3. **IC reconciliation.** Maria Nilsson, by working day 6, from Fortnox, SAP, Sage and Spain's PDFs.
4. **Consolidation.** Erik Johansson, by working day 8, in the Excel workbook; rates from Kattegatt Bank's daily fixing (monthly average for P&L, last fixing of the month for the balance sheet).
5. **Board reporting.** Karin Andersson sends the monthly report to Johan Lindqvist and the board; the board of NG meets about every two months.
6. **Subsidiary management.** Jens Hartmann (DE), Javier Martínez (ES) and Simon Pearce (UK) run sales and operations; Per Eriksson runs Sweden and the central warehouse.

## 7. The story of the period (ground truth events)

| Date | Event |
|---|---|
| 31 May 2026 | FY 2025/26 closes. Opening balances of FY 2026/27 |
| Jun 2026 | New allocation key for management fees (memo and annex of 1 June 2026) |
| Jul 2026 | Swedish industrial holiday: Sweden's sales drop by about a third |
| Aug 2026 | Spain's holiday month. A Swedish invoice to Spain is issued with Swedish VAT by mistake, then credited and reissued |
| 1 Sep 2026 | Main manufacturers raise prices ≈ 4%; Sweden's transfer prices follow. Hollins Packaging (UK) leaves |
| Sep 2026 | Board of NG approves the FY 2025/26 annual report; annual general meetings in October |
| Oct 2026 | Germany resolves a EUR 1.5 M dividend to the parent (paid in November) |
| Nov 2026 | Board discusses a strategic review of the Spanish subsidiary (confidential) |
| 30 Nov 2026 | End of data. The November close is in progress on 7 Dec 2026 |

**Seeds for traps** (detailed in `trampas_intercompany.md` and `trampas_consolidacion.md`):

- An intercompany invoice booked by the seller and not by the buyer, and another booked one month later (cut-off).
- A Swedish invoice to Spain issued in SEK instead of EUR: Spain converts it at its own rate and the balance never closes.
- A management fee charged twice to the UK.
- A Spanish PDF showing a different amount from what Sweden registered.
- A consolidation elimination that does not match the books, and a stale exchange rate in one month's workbook.
- Interest on the German loan calculated at a different rate from the loan agreement; interest on the Spanish loan accrued by the parent and not by Spain.
- Sweden invoicing the UK at cost plus 8% instead of 6% from September.
- A credit note booked as an invoice; an invoice booked twice; a short payment agreed only by email.

## 8. Volumes to generate

Status at 8 Dec 2026: **done** (generated in `DATOS`, two runs byte-identical, totals checked against the books).

| Item | Generated |
|---|---|
| Fortnox (NG and SE) | 400 files: invoice lists, registers and open items (xlsx/csv), 2 SIE4 files (≈ 3,800 vouchers), 24 monthly income/balance reports, 20 VAT returns and EU sales lists, **342 supplier invoice images** (each supplier in its own layout and language) |
| Consolidation | 8 workbooks: Jun–Nov 2026, the mapping, an earlier September version |
| Outlook Sweden | 562 `.eml` in 4 mailboxes (Erik, Maria, Karin, `ekonomi@`) |
| SharePoint | 19 documents: 3 framework agreements, lease, bank facility, 6 board minutes (one confidential) and the AGM minutes, annual report 2025/26, group year-end workbook, 5 monthly board reports, FX table |
| SAP Germany | 19 exports and returns (line items, G/L journal, 6 monthly balances, master data, 4 UStVA, 4 ZM) |
| Outlook Germany | 268 `.eml` in 2 mailboxes (Claudia, `buchhaltung@`), with the suppliers' PDF invoices |
| Spain PDFs | 77 PDFs: 5 complete monthly packs (Jun–Oct), the partial November pack (3 files), 32 scanned IC invoices with Spain's stamp, annual accounts and the minutes of the shareholders' meeting |
| Sage UK and OneDrive | 37 files: audit trail, lists, 6 aged debtors, 6 aged creditors, 6 trial balances, 3 VAT returns; 6 management accounts, Ashworth agreement, lease, 2 board minutes, 3 MTD receipts |
| Intercompany | 134 files: 116 invoices, credit notes and interest notes; 7 agreements and annexes; price list; 6 IC reconciliations; 3 balance confirmations; interest workbook |
| E-mail in total | 737 distinct messages (830 `.eml`, 93 of them in two mailboxes); ≈ 8.5% noise |
| **Total** | **1,524 files** |

## 9. What it tests in Talonic

- **Several companies, currencies and languages that have to tie.** The same intercompany invoice is in Fortnox (SEK at the invoice-date rate), in SAP or Sage (EUR or GBP), in a Spanish PDF, in an email and in the IC reconciliation.
- **The gap.** Spain only hands over PDFs; there is no system to query.
- **Consolidation.** Eliminations in Excel against the books of five companies; translation at average and closing rates.
- **Sample question.** «¿Cuadran las facturas intercompany entre Suecia, Alemania, España y Reino Unido?» The exact answer (differences per pair and their causes) goes in the answer key.
- **Personas.** Erik's month-end question, Carmen's «what is still missing from Spain», Johan's «which subsidiary's margin dropped most this quarter, and why».
- **Permissions.** Group board minutes (strategic review of Spain) and HR data must not reach Carmen Ruiz or the subsidiaries.

## 10. Open points

- Ingestion formats (Outlook as `.eml`; SIE4 as PC8 text) to confirm with the Talonic team.
- The consolidation workbook is written with values, not live formulas, so that any reader sees the numbers without recalculating.
- Payroll appears only as monthly totals in the books; no payslips are handed over (HR data stays out of the test).
