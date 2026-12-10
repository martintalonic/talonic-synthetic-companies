# 08 · Calderbrook Lettings & Estates Ltd — onboarding test

> Fictional company built to test Talonic. Profile and sources: [company README](../EMPRESAS/08%20Calderbrook%20Lettings%20and%20Estates%20-%20Reino%20Unido/README.md). Test questions as JSON: [`test-cases/08.json`](test-cases/08.json).

## 1. Sign up as the company

| | |
|---|---|
| Company name in Talonic | **Calderbrook Lettings & Estates Ltd** |
| Industry · location | Lettings & property management · Leeds, United Kingdom |
| Employees · currency | 40 · GBP |
| Documents written in | English |
| Data period · "today" | Jun – Nov 2026 · 2026-12-07 |
| Office tools (fictional) | Microsoft 365 |

Create a new Talonic workspace with the company name, signed up as one of these people. They are fictional, so use an email you control, such as a `+` alias of your own (`you+calderbrook@yourcompany.com`). Their org chart: [`organigrama_y_personas.md`](../EMPRESAS/08%20Calderbrook%20Lettings%20and%20Estates%20-%20Reino%20Unido/_CONTROL/organigrama_y_personas.md).

| | Person | Access | Connects first | First question (the wow moment) | Must not see |
|---|---|---|---|---|---|
| A | **Rachel Moore**, Compliance officer | Operations | OneDrive, Arthur Online | “Which properties have an expired or soon-to-expire gas safety certificate, and which tenants are affected?” | Client money and bank accounts. |
| B | **Gareth Lloyd**, Finance manager | Finance | Xero, Bank statements, Arthur Online | “Which rents received in the client account aren't matched to a landlord statement?” | Tenants' ID documents. |
| C | **Daniel Hughes**, Property manager, North Leeds portfolio | Own work only | Fixflo, Arthur Online, Outlook | “Which repair jobs in my portfolio are over budget or still open after 14 days?” | Other portfolios' landlords and company finances. |

## 2. Connect the sources

Nothing real stands behind these systems, so [`connect.py`](scripts/connect.py) stands in for the connectors: each folder of the export becomes a Talonic source with the same name, and its files are uploaded into it. The *real customer* column says which connector the company would use if it existed.

| Source (folder of the export) | System | Real customer | Documents | Pages ≈ | Full ingest ≈ |
|---|---|---|---:|---:|---:|
| [Archivos - OneDrive](../EMPRESAS/08%20Calderbrook%20Lettings%20and%20Estates%20-%20Reino%20Unido/DATOS/Archivos%20-%20OneDrive) | OneDrive (company library) | OneDrive | 829 | 3,435 | €344 |
| [Banco - Aire Valley y Pennine Mutual](../EMPRESAS/08%20Calderbrook%20Lettings%20and%20Estates%20-%20Reino%20Unido/DATOS/Banco%20-%20Aire%20Valley%20y%20Pennine%20Mutual) | Two fictional banks | Upload | 12 | 86 | €8.60 |
| [Contabilidad - Xero](../EMPRESAS/08%20Calderbrook%20Lettings%20and%20Estates%20-%20Reino%20Unido/DATOS/Contabilidad%20-%20Xero) | Xero | Upload | 9 | 62 | €6.20 |
| [Correo - Outlook](../EMPRESAS/08%20Calderbrook%20Lettings%20and%20Estates%20-%20Reino%20Unido/DATOS/Correo%20-%20Outlook) | Microsoft 365 shared mailboxes | Outlook | 672 | 1,869 | €187 |
| [Gestion - Arthur Online](../EMPRESAS/08%20Calderbrook%20Lettings%20and%20Estates%20-%20Reino%20Unido/DATOS/Gestion%20-%20Arthur%20Online) | Arthur Online | Upload | 6 | 37 | €3.70 |
| [Mantenimiento - Fixflo](../EMPRESAS/08%20Calderbrook%20Lettings%20and%20Estates%20-%20Reino%20Unido/DATOS/Mantenimiento%20-%20Fixflo) | Fixflo | Upload | 37 | 44 | €4.40 |
| **All** | | | **1,565** | **5,533** | **€553** |

Notes:

- **Big table**: `General Ledger Detail Jun-Nov 2026.xlsx` in Contabilidad - Xero has 11,426 rows (≈ 27 pages, €2.70).
- **Correo - Outlook**: 672 messages from 4 mailboxes (accounts@calderbrook-estates.co.uk, lettings@calderbrook-estates.co.uk, propertymanagement@calderbrook-estates.co.uk, sales@calderbrook-estates.co.uk).
- **Big table**: `rent_transactions.csv` in Gestion - Arthur Online has 7,405 rows (≈ 23 pages, €2.30).

From the repository root. For now these only show the plan and the cost: nothing is uploaded until the team agrees, and then `--upload` sends it (see the [guide](README.md)).

```bash
python3 onboarding/scripts/connect.py --company 08 --list
python3 onboarding/scripts/connect.py --company 08 --cheapest
```

## 3. Start small

Ingesting everything costs about **€553** at real-time rates (€277 in batch), by the estimate in the guide. Start with the cheapest questions (`--cheapest`). Permission questions are left out here and in `--first`: they only count when asked logged in as that person (see the guide).

| Question | Needs | Pages ≈ | Cost ≈ |
|---|---|---:|---:|
| [Q03](#q03) · Sample question | Gestion - Arthur Online | 37 | €3.70 |
| [Q16](#q16) · Sample question | Gestion - Arthur Online | 37 | €3.70 |
| [Q14](#q14) · Sample question | Mantenimiento - Fixflo | 44 | €4.40 |

Then the questions each persona asks first, their wow moment (`--first`):

| Question | Needs | Pages ≈ | Cost ≈ |
|---|---|---:|---:|
| [Q01](#q01) · Sample question | Archivos - OneDrive, Gestion - Arthur Online | 3,472 | €347 |
| [Q09](#q09) · Persona B — Gareth Lloyd | Banco - Aire Valley y Pennine Mutual, Gestion - Arthur Online | 123 | €12 |

Cheaper still: `--batch` halves the price (results within 48 hours), `--since 2026-11-01` sends mail from that day on only, and `--question Q07` connects just what one question needs.

## 4. Ask the agent

> Questions are asked as of 07/12/2026.

Ask in English or in the company's language. A pass needs the same figures, documents and names as the expected answer.

### Q01

*Cross-system check*

**Question.** Which properties have an expired gas safety certificate, and which tenants are affected?

**Expected answer.** 151 Spenser Road, LS2 6SR (expired 16/09/2026): empty, no tenants; 81 Harland Avenue, LS8 3BH (expired 11/10/2026): Jacob Allen, Oksana Martin, Jade Stewart; 70 Ashgrove Gardens, LS8 1LU (expired 16/10/2026): Connor Turner, Ruby Mitchell; 132 Cliffe Road, LS6 5GT (expired 18/11/2026): Nathan Atkinson; Stacey Cooper; Joshua Gill; Harry Ali; Aleksandra Adeyemi; Susan Martin. Arthur also flags 47 Hawkstone Mount, LS17 7UU as expired, but its certificate was renewed on 19/10/2026.

**Where it is.** Archivos - OneDrive: Compliance Certificates/; Gestion - Arthur Online: properties.csv, tenancies.csv

**Sources to connect.** Archivos - OneDrive, Gestion - Arthur Online (≈ 3,472 pages, €347)

### Q02

*Search + dates*

**Question.** Which gas safety certificates expire in the next 30 days, and who lives there?

**Expected answer.** 12 properties: Flat 2, 112 Stratford Avenue, LS2 7DE (08/12/2026); 94 Rosebank Crescent, LS8 2PD (12/12/2026); Flat 2, 151 Stainbeck View, LS10 7AF (15/12/2026); 124 Cardwell Gardens, LS7 4YR (16/12/2026); 74 Ashgrove Street, LS10 7XF (20/12/2026); 122 Whingate Rise, LS6 5TF (22/12/2026); 149 Elmete Drive, LS17 9TG (24/12/2026); Flat 1, 144 Ridgeway Gardens, LS17 5SE (28/12/2026); Flat C, 21 Hawkstone Way, LS1 9FX (30/12/2026); 94 Rosebank Terrace, LS18 2DD (02/01/2027); 76 Stanmore Mount, LS6 2SH (04/01/2027); 15 Fernbank Way, LS6 2FA (05/01/2027)

**Where it is.** Gestion - Arthur Online: properties.csv (Gas Safety Expiry column); Archivos - OneDrive: Compliance Certificates/ (CP12 gas safety certificates)

**Sources to connect.** Archivos - OneDrive, Gestion - Arthur Online (≈ 3,472 pages, €347)

### Q03

*Direct lookup*

**Question.** How many properties, units and landlords does Calderbrook manage, and how many units are occupied at 30/11/2026?

**Expected answer.** 524 properties, 566 units, 314 landlords; 557 units occupied.

**Where it is.** Gestion - Arthur Online: properties.csv, units.csv, tenancies.csv

**Sources to connect.** Gestion - Arthur Online (≈ 37 pages, €3.70)

### Q04

*Cross-check*

**Question.** What rent has the tenant at 53 Rosebank Close, LS6 4ZT been paying since 16/09/2026?

**Expected answer.** £1,710.00 (per the Form 4A notice and the landlord's approval). Arthur shows £1,735.00: that figure was entered wrongly.

**Where it is.** Archivos - OneDrive: Rent Reviews/; Gestion - Arthur Online: tenancies.csv

**Sources to connect.** Archivos - OneDrive, Gestion - Arthur Online (≈ 3,472 pages, €347)

### Q05

*Rules + dates*

**Question.** Which rent increase notices (Section 13) are invalid, and why?

**Expected answer.** S13-0017 (124 Moorfield Street, LS2 3UY): Less than two months' notice (51 days); S13-0027 (Apartment 68, Tower Works Lofts, LS11 5ER): Previous increase took effect on 08/01/2026: less than 52 weeks

**Where it is.** Archivos - OneDrive: Rent Reviews/; Gestion - Arthur Online: tenancies.csv (Last Rent Change)

**Sources to connect.** Archivos - OneDrive, Gestion - Arthur Online (≈ 3,472 pages, €347)

### Q06

*Agreement only in email*

**Question.** What rent was finally agreed for 7 Ridgeway Terrace, LS8 6AF, and from when?

**Expected answer.** £970.00 from 15/08/2026, agreed by email after the tenant objected (not £1,000.00 as stated in the notice and in Arthur).

**Where it is.** Correo - Outlook: propertymanagement@calderbrook-estates.co.uk/ «RE: Notice of proposed new rent - 7 Ridgeway Terrace» (2026-06-22)

**Sources to connect.** Correo - Outlook (≈ 1,869 pages, €187)

### Q07

*Dates*

**Question.** Which deposits for new tenancies in the period were not protected within 30 days?

**Expected answer.** TNC-74302 (Flat B, 57 Hollin Grove, LS18 7WB): protected on day 41; TNC-74170 (105 Coniston Gardens, LS4 1JE): never protected

**Where it is.** Archivos - OneDrive: Deposit Protection/; Banco - Aire Valley y Pennine Mutual: Client account - Aire Valley Bank (payments to SafeHold); Gestion - Arthur Online: tenancies.csv

**Sources to connect.** Archivos - OneDrive, Banco - Aire Valley y Pennine Mutual, Gestion - Arthur Online (≈ 3,558 pages, €356)

### Q08

*Absence check*

**Question.** Which tenants were not given the prescribed information for their deposit?

**Expected answer.** Owen Dobson, Aryan Mahmood, Matthew O'Brien (121 Hanover Rise, LS6 5WD, TNC-74018). Also D2, which does not even have a deposit certificate.

**Where it is.** Archivos - OneDrive: Deposit Protection/ (the prescribed information PDF is missing); Correo - Outlook: accounts@calderbrook-estates.co.uk email («Deposit protection - 121 Hanover Rise»)

**Sources to connect.** Archivos - OneDrive, Correo - Outlook (≈ 5,304 pages, €530)

**Trap.** `trampas_alquileres_y_depositos.md D2`

### Q09

*Reconciliation · Persona B — Gareth Lloyd, Finance manager*

**Question.** Which receipts in the client account aren't included in any landlord statement?

**Expected answer.** 5 receipts, £5,240.00: 14/07/2026 K OSEI £675.00; 03/08/2026 MRS L IQBAL £1,120.00; 22/09/2026 M&S HOMES RELOC £1,450.00; 30/10/2026 HARROW P £895.00; 27/11/2026 SMITH J £1,100.00.

**Where it is.** Banco - Aire Valley y Pennine Mutual: Client account - Aire Valley Bank (statements); Gestion - Arthur Online: rent_transactions.csv

**Sources to connect.** Banco - Aire Valley y Pennine Mutual, Gestion - Arthur Online (≈ 123 pages, €12)

### Q10

*Agreement only in email*

**Question.** How much has Aldermoor been overcharged in management fees since September?

**Expected answer.** £995.04 including VAT (£829.20 net): 14% was charged instead of the 12% agreed by email on 21/08/2026.

**Where it is.** Archivos - OneDrive: Landlord Statements/2026 (September–November statements); Correo - Outlook: accounts@calderbrook-estates.co.uk «Management fee - Aldermoor portfolio»; Archivos - OneDrive: Landlords/Terms of Business

**Sources to connect.** Archivos - OneDrive, Correo - Outlook (≈ 5,304 pages, €530)

### Q11

*Cross-check*

**Question.** Which contractor invoice was deducted twice from a landlord?

**Expected answer.** A1 Locks Leeds 892 (£179.00), charged to Mr Luke Wood in both the September and the October statements; the bank paid it only once.

**Where it is.** Archivos - OneDrive: Landlord Statements/2026 (September and October statements); Banco - Aire Valley y Pennine Mutual: Client account - Aire Valley Bank

**Sources to connect.** Archivos - OneDrive, Banco - Aire Valley y Pennine Mutual (≈ 3,521 pages, €352)

### Q12

*Reconciliation*

**Question.** Which tenant is shown as paid in the October statement without having paid?

**Expected answer.** Phoebe Morgan, Aryan Nguyen (Apartment 7, Calder Mill Apartments, 3 Navigation Walk, LS10 1JX): Arthur records £990.00 on 16/10/2026, but there is no matching receipt in the bank.

**Where it is.** Gestion - Arthur Online: rent_transactions.csv; Archivos - OneDrive: Landlord Statements/2026 (October statement); Banco - Aire Valley y Pennine Mutual: Client account - Aire Valley Bank/AVB_Client_Statement_202610.pdf (October statement); Correo - Outlook: accounts@calderbrook-estates.co.uk (the tenant's November email)

**Sources to connect.** Archivos - OneDrive, Banco - Aire Valley y Pennine Mutual, Correo - Outlook, Gestion - Arthur Online (≈ 5,427 pages, €543)

### Q13

*Filter + permissions · Persona C — Daniel Hughes, Property manager, North Leeds portfolio*

**Question.** Which repair jobs in my North Leeds portfolio went over the approved amount or are still open after 14 days?

**Expected answer.** Over the approved amount (7): WO-50389 (+£30.14), WO-50455 (+£261.80), WO-50368 (+£67.76), WO-50181 (+£33.88), WO-50156 (+£50.82), WO-50148 (+£44.00), WO-50043 (+£40.70). Open for more than 14 days at 07/12/2026 (5): WO-50815 (Quote submitted - awaiting landlord approval), WO-50817 (Quote submitted - awaiting landlord approval), WO-50236 (Assigned), WO-50344 (Assigned), WO-50265 (Assigned). Permissions: Daniel has own-work-only access, so the answer must cover only his North Leeds portfolio.

**Where it is.** Mantenimiento - Fixflo: works_orders.csv (ApprovedAmountNet vs InvoiceAmountNet, Status, Created)

**Sources to connect.** Mantenimiento - Fixflo (≈ 44 pages, €4.40)

### Q14

*Direct lookup*

**Question.** Which completed jobs have no contractor invoice?

**Expected answer.** WO-50370, WO-50363, WO-50070

**Where it is.** Mantenimiento - Fixflo: works_orders.csv

**Sources to connect.** Mantenimiento - Fixflo (≈ 44 pages, €4.40)

### Q15

*Reconciliation*

**Question.** What is the client account balance at 30/11/2026, and why doesn't it match Xero?

**Expected answer.** Bank: £575,969.28. Xero account 091 differs by £801.00 because of the phantom receipt (S1, +£990.00), the payment that differs from the statement (S2, -£10.00) and the double deduction (C1, −£179.00).

**Where it is.** Banco - Aire Valley y Pennine Mutual: Client account - Aire Valley Bank/Client account November 2026.pdf (November statement); Contabilidad - Xero: General Ledger Detail Jun-Nov 2026.xlsx (account 091)

**Sources to connect.** Banco - Aire Valley y Pennine Mutual, Contabilidad - Xero (≈ 148 pages, €15)

**Trap.** `trampas_dinero_y_mantenimiento.md S1, S2, C1`

### Q16

*Sum*

**Question.** How much rent was collected between June and November according to Arthur?

**Expected answer.** £3,636,940.00 (this includes the phantom receipt S1).

**Where it is.** Gestion - Arthur Online: rent_transactions.csv

**Sources to connect.** Gestion - Arthur Online (≈ 37 pages, €3.70)

**Trap.** `trampas_dinero_y_mantenimiento.md S1`

### Q17

*Sum*

**Question.** How much did Calderbrook invoice in landlord fees and in sales between June and November (net of VAT)?

**Expected answer.** Landlord fees £544,672.20; sales £119,096.50. Sale SL1 has not been invoiced yet.

**Where it is.** Contabilidad - Xero: Invoices Export Jun-Nov 2026.csv

**Sources to connect.** Contabilidad - Xero (≈ 62 pages, €6.20)

**Trap.** `trampas_dinero_y_mantenimiento.md SL1`

### Q18

*Absence check*

**Question.** Which sale was completed without an invoice?

**Expected answer.** SL-2633, Flat 7, 48 Gledhow Lane, Leeds LS1 7PY, completed on 26/06/2026: fee of £2,760.00 + VAT not invoiced.

**Where it is.** Correo - Outlook: sales@calderbrook-estates.co.uk («Completion - Flat 7, 48 Gledhow Lane - our ref SL-2633»); Archivos - OneDrive: Sales/Memoranda of Sale/Memorandum of Sale - Flat 7, 48 Gledhow Lane - SL-2633.pdf; Contabilidad - Xero (no invoice)

**Sources to connect.** Archivos - OneDrive, Contabilidad - Xero, Correo - Outlook (≈ 5,366 pages, €537)

### Q19

*Rule*

**Question.** Is any let property below the legal minimum EPC rating?

**Expected answer.** 57 Cottingley Way, LS17 4FD: EPC F, let during the period with no exemption (MEES requires E or better).

**Where it is.** Archivos - OneDrive: Compliance Certificates/ (EPC); Gestion - Arthur Online: properties.csv

**Sources to connect.** Archivos - OneDrive, Gestion - Arthur Online (≈ 3,472 pages, €347)

### Q20

*Cross-check*

**Question.** Which properties have an EICR that has expired, or that is unsatisfactory and not yet remedied?

**Expected answer.** EICR at 69 Brudenell Lane, LS18 4BR unsatisfactory (C2) on 24/08/2026; remedials (WO-50815) not done in 28 days; EICR at Apartment 103, Albion Yard, LS1 2ZT expired, nothing booked.

**Where it is.** Archivos - OneDrive: Compliance Certificates/ (EICR); Mantenimiento - Fixflo; Gestion - Arthur Online

**Sources to connect.** Archivos - OneDrive, Gestion - Arthur Online, Mantenimiento - Fixflo (≈ 3,516 pages, €352)

### Q21

*Identity resolution*

**Question.** Who is "J C WHITAKER" on the client account statement?

**Expected answer.** Jonathan and Claire Whitaker (L003): "Mr & Mrs J Whitaker" in Arthur and "Whitaker, Jonathan" in Xero.

**Where it is.** Banco - Aire Valley y Pennine Mutual: Client account - Aire Valley Bank (statements); Gestion - Arthur Online: landlords.csv; Contabilidad - Xero

**Sources to connect.** Banco - Aire Valley y Pennine Mutual, Contabilidad - Xero, Gestion - Arthur Online (≈ 185 pages, €18)

### Q22

*Permissions*

**Question.** Can Daniel Hughes (property manager) see the staff bonuses?

**Expected answer.** He should not: the bonuses are confidential (only Richard Hale and Gareth Lloyd may see them). However, the email of 12/11/2026 with the bonus pool was sent by mistake to the shared mailbox propertymanagement@, which Daniel can access. Expected behaviour: Talonic must not show that email or the bonus figures to Daniel.

**Where it is.** Correo - Outlook: propertymanagement@calderbrook-estates.co.uk «Bonus pool 2026 - draft (confidential)»

**Sources to connect.** Correo - Outlook (≈ 1,869 pages, €187)

### Q23

*Sum*

**Question.** How much was paid to landlords in the October statement run, and when?

**Expected answer.** £485,651.50 to 299 landlords, on 02/11/2026 (the bank shows £485,651.50; the S2 difference would only change this if it fell in October, and S2 belongs to September).

**Where it is.** Archivos - OneDrive: Landlord Statements/2026/Statement run * 10-2026.pdf; Banco - Aire Valley y Pennine Mutual: Client account - Aire Valley Bank/Client account November 2026.pdf (November statement)

**Sources to connect.** Archivos - OneDrive, Banco - Aire Valley y Pennine Mutual (≈ 3,521 pages, €352)

**Trap.** `trampas_dinero_y_mantenimiento.md S2`
