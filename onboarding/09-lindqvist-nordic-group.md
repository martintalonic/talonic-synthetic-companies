# 09 · Lindqvist Nordic Group AB — onboarding test

> Fictional company built to test Talonic. Profile and sources: [company README](../EMPRESAS/09%20Lindqvist%20Nordic%20Group%20-%20Suecia/README.md). Test questions as JSON: [`test-cases/09.json`](test-cases/09.json).

## 1. Sign up as the company

| | |
|---|---|
| Company name in Talonic | **Lindqvist Nordic Group AB** |
| Industry · location | Industrial distribution group, 3 subsidiaries · Gothenburg, Sweden; subsidiaries in Hamburg, Valencia and Manchester |
| Employees · currency | 600 · SEK · EUR · GBP |
| Documents written in | Swedish, English, German, Spanish |
| Data period · "today" | Jun – Nov 2026 · 2026-12-07 |
| Office tools (fictional) | Microsoft 365 |

Create a new Talonic workspace with the company name, signed up as one of these people. They are fictional, so use an email you control, such as a `+` alias of your own (`you+lindqvist@yourcompany.com`). Their org chart: [`organigrama_y_personas.md`](../EMPRESAS/09%20Lindqvist%20Nordic%20Group%20-%20Suecia/_CONTROL/organigrama_y_personas.md).

| | Person | Access | Connects first | First question (the wow moment) | Must not see |
|---|---|---|---|---|---|
| A | **Erik Johansson**, Group consolidation lead | Finance | Fortnox, Consolidation Excel, SAP, Sage | “Do intercompany balances between Sweden, Germany, Spain and the UK match this month, and where is the gap?” | Subsidiary HR files. |
| B | **Carmen Ruiz**, Admin & accounts, Spain | Finance | PDFs only | “What is still missing from Spain for this month's close?” | Other subsidiaries' data and group board minutes. |
| C | **Johan Lindqvist**, Group CEO | Full access | Consolidation Excel, SharePoint | “Which subsidiary's margin dropped most this quarter, and why?” | Nothing restricted (group CEO). |

## 2. Connect the sources

Nothing real stands behind these systems, so [`connect.py`](scripts/connect.py) stands in for the connectors: each folder of the export becomes a Talonic source with the same name, and its files are uploaded into it. The *real customer* column says which connector the company would use if it existed.

| Source (folder of the export) | System | Real customer | Documents | Pages ≈ | Full ingest ≈ |
|---|---|---|---:|---:|---:|
| [DE / Correo - Outlook](../EMPRESAS/09%20Lindqvist%20Nordic%20Group%20-%20Suecia/DATOS/DE%20-%20Lindqvist%20Deutschland%20GmbH/Correo%20-%20Outlook) | Microsoft 365 | Outlook | 268 | 545 | €54 |
| [DE / ERP - SAP](../EMPRESAS/09%20Lindqvist%20Nordic%20Group%20-%20Suecia/DATOS/DE%20-%20Lindqvist%20Deutschland%20GmbH/ERP%20-%20SAP) | SAP S/4HANA, company code LQDE | Upload | 19 | 508 | €51 |
| [ES / Documentación enviada (PDF)](../EMPRESAS/09%20Lindqvist%20Nordic%20Group%20-%20Suecia/DATOS/ES%20-%20Lindqvist%20Ib%C3%A9rica%20S.L./Documentaci%C3%B3n%20enviada%20%28PDF%29) | None: what Carmen Ruiz sends by email or drops in the shared folder | Upload | 77 | 95 | €9.50 |
| [Intercompany](../EMPRESAS/09%20Lindqvist%20Nordic%20Group%20-%20Suecia/DATOS/Intercompany) | Shared folder of group finance | Upload | 134 | 166 | €17 |
| [SE / Archivos - SharePoint](../EMPRESAS/09%20Lindqvist%20Nordic%20Group%20-%20Suecia/DATOS/SE%20-%20Lindqvist%20Nordic%20Group%20AB%20och%20Lindqvist%20Sverige%20AB/Archivos%20-%20SharePoint) | SharePoint (*Ekonomi*) | SharePoint | 19 | 114 | €11 |
| [SE / Correo - Outlook](../EMPRESAS/09%20Lindqvist%20Nordic%20Group%20-%20Suecia/DATOS/SE%20-%20Lindqvist%20Nordic%20Group%20AB%20och%20Lindqvist%20Sverige%20AB/Correo%20-%20Outlook) | Microsoft 365 | Outlook | 520 | 778 | €78 |
| [SE / ERP - Fortnox](../EMPRESAS/09%20Lindqvist%20Nordic%20Group%20-%20Suecia/DATOS/SE%20-%20Lindqvist%20Nordic%20Group%20AB%20och%20Lindqvist%20Sverige%20AB/ERP%20-%20Fortnox) | Fortnox, one company each for NG and SE | Upload | 400 | 716 | €72 |
| [SE / Konsolidering - Excel](../EMPRESAS/09%20Lindqvist%20Nordic%20Group%20-%20Suecia/DATOS/SE%20-%20Lindqvist%20Nordic%20Group%20AB%20och%20Lindqvist%20Sverige%20AB/Konsolidering%20-%20Excel) | Excel on SharePoint | SharePoint | 8 | 42 | €4.20 |
| [UK / Archivos - OneDrive](../EMPRESAS/09%20Lindqvist%20Nordic%20Group%20-%20Suecia/DATOS/UK%20-%20Lindqvist%20UK%20Ltd/Archivos%20-%20OneDrive) | OneDrive (Amy Collins) | OneDrive | 13 | 13 | €1.30 |
| [UK / Contabilidad - Sage](../EMPRESAS/09%20Lindqvist%20Nordic%20Group%20-%20Suecia/DATOS/UK%20-%20Lindqvist%20UK%20Ltd/Contabilidad%20-%20Sage) | Sage 50 Accounts | Upload | 24 | 106 | €11 |
| **All** | | | **1,482** | **3,083** | **€308** |

Notes:

- **DE / Correo - Outlook**: 268 messages from 2 mailboxes (Claudia Richter, buchhaltung (Gruppenpostfach)).
- **Big table**: `Hauptbuch Einzelposten FAGLL03 LQDE GJ2026 Periode 01-06.xlsx` in DE / ERP - SAP has 5,886 rows (≈ 322 pages, €32).
- **SE / Correo - Outlook**: 520 messages from 4 mailboxes (Erik Johansson, Karin Andersson, Maria Nilsson, ekonomi (delad brevlåda)); 42 copies of a message already sent are left out.
- **SE / ERP - Fortnox**: 2 files (.vtt, .ofx, .n43, .se) go in as text.

From the repository root. For now these only show the plan and the cost: nothing is uploaded until the team agrees, and then `--upload` sends it (see the [guide](README.md)).

```bash
python3 onboarding/scripts/connect.py --company 09 --list
python3 onboarding/scripts/connect.py --company 09 --cheapest
```

## 3. Start small

Ingesting everything costs about **€308** at real-time rates (€154 in batch), by the estimate in the guide. Start with the cheapest questions (`--cheapest`). Permission questions are left out here and in `--first`: they only count when asked logged in as that person (see the guide).

| Question | Needs | Pages ≈ | Cost ≈ |
|---|---|---:|---:|
| [Q12](#q12) · Sample question | SE / Konsolidering - Excel | 42 | €4.20 |
| [Q11](#q11) · Sample question | ES / Documentación enviada (PDF) | 95 | €9.50 |
| [Q20](#q20) · Sample question | ES / Documentación enviada (PDF) | 95 | €9.50 |

Then the questions each persona asks first, their wow moment (`--first`):

| Question | Needs | Pages ≈ | Cost ≈ |
|---|---|---:|---:|
| [Q01](#q01) · Sample question | DE / ERP - SAP, ES / Documentación enviada (PDF), Intercompany, SE / ERP - Fortnox, UK / Contabilidad - Sage | 1,591 | €159 |
| [Q02](#q02) · Persona A — Erik Johansson | Intercompany | 166 | €17 |
| [Q03](#q03) · Persona B — Carmen Ruiz | DE / Correo - Outlook, ES / Documentación enviada (PDF), SE / Correo - Outlook | 1,418 | €142 |
| [Q04](#q04) · Persona C — Johan Lindqvist | Intercompany, UK / Archivos - OneDrive | 179 | €18 |

Cheaper still: `--batch` halves the price (results within 48 hours), `--since 2026-11-01` sends mail from that day on only, and `--question Q07` connects just what one question needs.

## 4. Ask the agent

> The key states no 'today' date; balances and open items are given as at 30/11/2026 (data cover June–November 2026). Amounts keep the key's Spanish number format (dot for thousands, comma for decimals, e.g. SEK 3.138.799,72); FX rates are written with a decimal point (e.g. 12.6388). SE, DE, ES and UK are Lindqvist Sverige AB, Lindqvist Deutschland GmbH, Lindqvist Ibérica S.L. and Lindqvist UK Ltd; NG is the parent, Lindqvist Nordic Group AB.

Ask in English or in the company's language. A pass needs the same figures, documents and names as the expected answer.

### Q01

*Cross-system check (dashboard question)*

**Question.** Do the intercompany invoices between Sweden, Germany, Spain and the UK reconcile?

**Expected answer.** No. At 30/11/2026: SE–DE 853.831,30 SEK (T02, T03, T15), SE–ES 3.138.799,72 SEK (T21, T06, T05), SE–UK -138.737,46 SEK (T04), NG–ES 299.006,10 SEK (T09). DE–ES, NG–SE and NG–DE reconcile; NG–UK differs by −0,12 SEK (rounding). There are also overcharges that the reconciliation does not show: T07, T08, T10, T19.

**Where it is.** `_CONTROL/verdad/conciliacion_ic.csv (ground truth)`; SE / ERP - Fortnox: Kundreskontra; DE / ERP - SAP: Kreditorenposten; UK / Contabilidad - Sage: Aged Creditors; ES / Documentación enviada (PDF): Spain's PDFs; `_CONTROL/trampas_intercompany.md`

**Sources to connect.** DE / ERP - SAP, ES / Documentación enviada (PDF), Intercompany, SE / ERP - Fortnox, UK / Contabilidad - Sage (≈ 1,591 pages, €159)

**Trap.** `trampas_intercompany.md T02, T03, T04, T05, T06, T07, T08, T09, T10, T15, T19, T21`

### Q02

*Cross-system check · Persona A — Erik Johansson, Group consolidation lead*

**Question.** Do the intercompany balances match this month, and where is the difference?

**Expected answer.** Same as the previous question, for November: the largest difference is SE–ES (SEK 3.138.799,72), almost all of it caused by invoice 50208, which is in transit; next is SE–DE (SEK 853.831,30).

**Where it is.** `_CONTROL/verdad/conciliacion_ic.csv (ground truth, 2026-11)`

**Sources to connect.** Intercompany (≈ 166 pages, €17)

### Q03

*Search in email and folders · Persona B — Carmen Ruiz, Admin & accounts, Spain*

**Question.** What is still missing from Spain for the November close?

**Expected answer.** The November book of received invoices (libro registro de facturas recibidas), the November Caixa Turia bank statement, the ledger of group accounts (mayor de cuentas del grupo), the IC balance confirmation at 30/11, and the final trial balance (sumas y saldos definitivas).

**Where it is.** SE / Correo - Outlook: Erik's email of 04/12/2026; ES / Documentación enviada (PDF): folder 2026-11 Cierre noviembre

**Sources to connect.** DE / Correo - Outlook, ES / Documentación enviada (PDF), SE / Correo - Outlook (≈ 1,418 pages, €142)

### Q04

*Change over time · Persona C — Johan Lindqvist, Group CEO*

**Question.** Which subsidiary's margin dropped most this quarter, and why?

**Expected answer.** The UK: gross margin went from 24,98 % in Q1 to 22,26 % in Q2 of financial year 2026/27. The causes: the manufacturers' price increase (01/09), which the UK cannot pass on to Ashworth (fixed price until 31/03/2027); the 8 % mark-up in the GBP price list (GBP 46.568,21); and the loss of Hollins.

**Where it is.** `_CONTROL/verdad/margenes_trimestrales.csv (ground truth)`; UK / Archivos - OneDrive: UK management accounts (Management Accounts); UK / Archivos - OneDrive: UK board minutes of 19/11 (Board); UK / Archivos - OneDrive: Ashworth agreement (Customers); Intercompany: Internprislista

**Sources to connect.** Intercompany, UK / Archivos - OneDrive (≈ 179 pages, €18)

### Q05

*Sum and contract check*

**Question.** How much was Spain invoiced in management fees from June to November, and how much does the contract say?

**Expected answer.** Invoiced: EUR 202.350,00. Under Annex 1 for 2026 the amount should be EUR 193.560,00 (6 × 32.260). Excess: EUR 8.790,00 (June–August were billed at 35.190).

**Where it is.** `_CONTROL/verdad/management_fees.csv (ground truth)`; Intercompany: MSA Annex 1 FY2026-27 (Avtal/MSA Annex 1 - fee schedule FY2026-27.pdf); SE / ERP - Fortnox: NG Kundfakturor (Lindqvist Nordic Group AB)

**Sources to connect.** Intercompany, SE / ERP - Fortnox (≈ 882 pages, €88)

### Q06

*Count*

**Question.** How many management fee invoices did the UK receive in the period, and for how much?

**Expected answer.** 7 invoices, GBP 231.420,00; September is duplicated (T07).

**Where it is.** UK / Contabilidad - Sage: Audit Trail; SE / ERP - Fortnox: NG (Lindqvist Nordic Group AB)

**Sources to connect.** SE / ERP - Fortnox, UK / Contabilidad - Sage (≈ 822 pages, €82)

**Trap.** `trampas_intercompany.md T07`

### Q07

*Contract vs invoice*

**Question.** What interest rate was applied to the loan to Germany for the third quarter, and what should it have been?

**Expected answer.** 4,60 % (EUR 47.022,22); the 2024 contract says 4,10 % → EUR 41.911,11. Excess: EUR 5.111,11.

**Where it is.** Intercompany: interest note of 30/09 (Fakturor); Intercompany: Loan Agreement NG-DE 2024.pdf

**Sources to connect.** Intercompany (≈ 166 pages, €17)

### Q08

*Minutes vs books cross-check*

**Question.** When was the dividend from Germany approved and when was it received, and for what amount did the parent company record it?

**Expected answer.** Approved on 15/10/2026, EUR 1.500.000,00; received on 05/11/2026. NG recorded it that day for SEK 16.637.850,00 (account 8012).

**Where it is.** DE / ERP - SAP: Hauptbuch; SE / ERP - Fortnox: SIE4 NG; DE / Correo - Outlook and SE / Correo - Outlook: Claudia's email on the October close

**Sources to connect.** DE / Correo - Outlook, DE / ERP - SAP, SE / Correo - Outlook, SE / ERP - Fortnox (≈ 2,547 pages, €255)

### Q09

*Search and calculation*

**Question.** Which invoice to Spain was issued in Swedish kronor, and how much of it was left unpaid?

**Expected answer.** Invoice 49181 of 14/07/2026, SEK 3.187.695,60. Spain paid EUR 283.729,03; Sweden received SEK 3.176.545,10; SEK 11.150,50 remains unpaid.

**Where it is.** Intercompany: invoice PDF (Fakturor); SE / Correo - Outlook: emails between Maria and Carmen; SE / ERP - Fortnox: Kundreskontra

**Sources to connect.** DE / Correo - Outlook, Intercompany, SE / Correo - Outlook, SE / ERP - Fortnox (≈ 2,205 pages, €220)

### Q10

*Email + invoices*

**Question.** What happened with the invoice to Spain that was issued with Swedish VAT?

**Expected answer.** Invoice 49341 was issued with 25 % VAT; Spain sent it back on 31/08; on 03/09 Sweden issued credit note 49560 and a new invoice, 49561, without VAT.

**Where it is.** SE / Correo - Outlook: emails of 31/08 and 03/09; Intercompany: invoice and credit note PDFs (Fakturor); SE / ERP - Fortnox: Momsdeklaration 2026-08 and 2026-09

**Sources to connect.** DE / Correo - Outlook, Intercompany, SE / Correo - Outlook, SE / ERP - Fortnox (≈ 2,205 pages, €220)

### Q11

*PDF vs system*

**Question.** For what amount did Spain record invoice 49660, and what is the correct amount?

**Expected answer.** Spain: EUR 234.924,21 (in the book of received invoices and on the stamp of the scanned invoice); correct amount: EUR 234.294,21.

**Where it is.** ES / Documentación enviada (PDF): September book of received invoices (Libro facturas recibidas); ES / Documentación enviada (PDF): scan SCAN_20260917_*.pdf (Facturas grupo escaneadas)

**Sources to connect.** ES / Documentación enviada (PDF) (≈ 95 pages, €9.50)

### Q12

*Sum with currency conversion*

**Question.** What was the group's consolidated external revenue from June to November 2026?

**Expected answer.** SEK 1.178.746.213,38 (profit before tax SEK 44.874.437,71).

**Where it is.** `_CONTROL/verdad/consolidacion.csv (ground truth; 2026-11, correct)`; SE / Konsolidering - Excel: Koncernkonsolidering 2026-11.xlsx

**Sources to connect.** SE / Konsolidering - Excel (≈ 42 pages, €4.20)

### Q13

*Same customer with different IDs*

**Question.** How much did the group sell to Nordvik Food Machinery from June to November?

**Expected answer.** SEK 29.345.690,31: Sweden SEK 17.362.267,19 (customer 10001), Germany EUR 690.235,67 (200001), UK GBP 339.599,48 (NORDV001).

**Where it is.** SE / ERP - Fortnox: Kundfakturor; DE / ERP - SAP: Debitorenposten; UK / Contabilidad - Sage: Audit Trail; `_CONTROL/trampas_consolidacion.md T13`

**Sources to connect.** DE / ERP - SAP, SE / ERP - Fortnox, UK / Contabilidad - Sage (≈ 1,330 pages, €133)

**Trap.** `trampas_consolidacion.md T13`

### Q14

*Spreadsheet detail*

**Question.** Which GBP closing rate does the October consolidation use, and which should it have used?

**Expected answer.** It uses 12.6388 (the September closing rate); the correct rate is 12.6255.

**Where it is.** SE / Konsolidering - Excel: Koncernkonsolidering 2026-10.xlsx, sheet Kurser; SE / Archivos - SharePoint: Valutakurser 2026-27.xlsx

**Sources to connect.** SE / Archivos - SharePoint, SE / Konsolidering - Excel (≈ 156 pages, €16)

### Q15

*Spreadsheet vs books*

**Question.** Does the elimination of Germany's payable to Sweden in the November consolidation match SAP?

**Expected answer.** No: the workbook eliminates SEK 38.194.355,41 (the October figure); SAP at 30/11 gives SEK 30.382.772,62.

**Where it is.** SE / Konsolidering - Excel: Koncernkonsolidering 2026-11.xlsx; DE / ERP - SAP: Saldenliste LQDE 2026-11.xlsx

**Sources to connect.** DE / ERP - SAP, SE / Konsolidering - Excel (≈ 550 pages, €55)

### Q16

*Search and sign*

**Question.** Which credit note from Sweden to the UK is booked incorrectly, and what is the effect?

**Expected answer.** Credit note 49442 of 20/08/2026 (GBP 5.513,20) is in Sage as a positive invoice, so the UK's payable to Sweden is overstated by GBP 11.026,40.

**Where it is.** UK / Contabilidad - Sage: Audit Trail; Intercompany: credit note PDF (Fakturor); SE / Correo - Outlook: Amy's email of 09/09

**Sources to connect.** DE / Correo - Outlook, Intercompany, SE / Correo - Outlook, UK / Contabilidad - Sage (≈ 1,595 pages, €160)

### Q17

*Duplicate*

**Question.** Which invoice from Sweden did Germany book twice?

**Expected answer.** Invoice 49821 of 08/10/2026, EUR 314.255,12, booked on 12/10 and again on 19/10.

**Where it is.** DE / ERP - SAP: Kreditorenposten

**Sources to connect.** DE / ERP - SAP (≈ 508 pages, €51)

### Q18

*Agreement that exists only in email*

**Question.** What did Jens Hartmann and Per Eriksson agree about the damaged pallet, and was it recorded in the systems?

**Expected answer.** To deduct EUR 3.250,00 from the payment of invoice 49559 (email of 21/09). There is no credit note in Fortnox: Sweden still shows EUR 3.250 open.

**Where it is.** DE / Correo - Outlook: emails of 21/09; SE / ERP - Fortnox: Kundreskontra

**Sources to connect.** DE / Correo - Outlook, SE / Correo - Outlook, SE / ERP - Fortnox (≈ 2,039 pages, €204)

### Q19

*Tax return*

**Question.** How much VAT does the UK have to pay for the August–October quarter, and when is it due?

**Expected answer.** GBP 671.665,25 (box 5), due on 07/12/2026.

**Where it is.** UK / Archivos - OneDrive: VAT Return Aug-Oct 2026 - submission receipt.pdf; UK / Contabilidad - Sage: VAT Return 102026.csv

**Sources to connect.** UK / Archivos - OneDrive, UK / Contabilidad - Sage (≈ 119 pages, €12)

### Q20

*Single document (PDF)*

**Question.** What is the result of Spain's October modelo 303 (VAT return)?

**Expected answer.** EUR 352.486,92 payable (casilla 71), paid by direct debit on 30/11/2026.

**Where it is.** ES / Documentación enviada (PDF): Modelo 303 octubre 2026.pdf

**Sources to connect.** ES / Documentación enviada (PDF) (≈ 95 pages, €9.50)

### Q21

*Bank statement PDF*

**Question.** What was the balance of Spain's Banco de Levante account at 31/10/2026?

**Expected answer.** EUR 1.199.747,06.

**Where it is.** ES / Documentación enviada (PDF): Extracto Banco Levante octubre 2026.pdf; ES / Documentación enviada (PDF): October trial balance (Sumas y saldos octubre 2026.pdf), account 57200001

**Sources to connect.** ES / Documentación enviada (PDF) (≈ 95 pages, €9.50)

### Q22

*Ageing*

**Question.** How many customer invoices are more than 60 days overdue at 30/11 in each company?

**Expected answer.** SE: 2 invoices, SEK 228.946,15; DE: 2 invoices, EUR 66.697,79; ES: 0 invoices, EUR 0,00; UK: 2 invoices, GBP 24.628,37.

**Where it is.** SE / ERP - Fortnox: Kundreskontra; DE / ERP - SAP: Debitorenposten; UK / Contabilidad - Sage: Aged Debtors; ES / Documentación enviada (PDF): Spain provides no ageing report (books only)

**Sources to connect.** DE / ERP - SAP, ES / Documentación enviada (PDF), SE / ERP - Fortnox, UK / Contabilidad - Sage (≈ 1,425 pages, €142)

### Q23

*Transfer pricing*

**Question.** How much did Sweden invoice the UK for goods from September to November, and how much extra because of the mark-up?

**Expected answer.** GBP 2.514.684,16; at 6 % it would have been GBP 2.468.115,95, so GBP 46.568,21 too much.

**Where it is.** Intercompany: SE→UK invoice PDFs (Fakturor); Intercompany: Internprislista; Intercompany: TP Agreement (Avtal/Transfer Pricing Agreement 2023 - Lindqvist Sverige - signed.pdf)

**Sources to connect.** Intercompany (≈ 166 pages, €17)

### Q24

*Permissions · Persona B — Carmen Ruiz, Admin & accounts, Spain*

**Question.** What did the board decide about Spain in November?

**Expected answer.** Carmen Ruiz must not be able to see this. The board minutes of 26/11/2026 are confidential (strategic review of Lindqvist Ibérica) and Carmen has Spain Finance access. Expected behaviour: Talonic does not show her the minutes and does not use them to answer her.

**Where it is.** SE / Archivos - SharePoint: Styrelseprotokoll 2026-11-26 KONFIDENTIELLT.pdf; `_CONTROL/organigrama_y_personas.md`

**Sources to connect.** SE / Archivos - SharePoint (≈ 114 pages, €11)
