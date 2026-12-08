# 08 · Calderbrook Lettings & Estates Ltd — Company profile (ficha)

> Fictional company for Talonic's synthetic test bench. Batch 1, light scope (Jun – Nov 2026).
> This file lives in `_CONTROL` and is **never uploaded to Talonic**. It is the spec that the ground truth (`_CONTROL/verdad`) and everything in `DATOS` are generated from.
> Owner: Martin · Version 1.1 · 8 Dec 2026 · figures match the generated truth in `verdad/` (`_resumen.json`, `empresa.json`).
> Org chart and onboarding personas: `_CONTROL/organigrama_y_personas.md`

## 1. At a glance

| | |
|---|---|
| Legal name | Calderbrook Lettings & Estates Ltd |
| Company number | 06847215 (Companies House, England and Wales; fictional) |
| VAT number | GB 284 6153 43 (fictional; valid mod-97 check) |
| Registered office and branch | Calder House, 14 Brookfield Row, Leeds LS1 4PQ (fictional street) |
| Founded | 2009, by Richard Hale (sole shareholder since 2018) |
| Sector | Residential lettings and property management; estate agency (sales) |
| Employees | 40 (11 named in the org chart, 29 in their teams) |
| Managed portfolio | 566 lettable units in 524 properties for 314 landlords, in two portfolios: North Leeds and City Centre. 557 units let at 30/11/2026 |
| Revenue | FY 2025/26 (year to 31 Mar 2026): £1,267,798 net of VAT. Jun–Nov 2026: £663,768.70 (landlord fees £548,681.45, sales fees £119,096.50) |
| Currency | GBP |
| Financial year | 1 April – 31 March. VAT quarters end in February, May, August and November |
| Language | British English |
| Formats | Dates dd/mm/yyyy · £1,234.56 · UK postcodes · sort code 00-00-00 + 8-digit account number |
| Client money | Client account at a fictional bank (Aire Valley Bank plc), separate from the office account (Pennine Mutual Bank). Member of a client money protection scheme (fictional) |
| Data period | 1 Jun 2026 – 30 Nov 2026 (6 months). Export date ("today" in the fiction): 7 Dec 2026. Opening balances at 31 May 2026 |

## 2. What the company does

- **Property management (≈ 68% of revenue).** Landlords sign Calderbrook's Terms of Business. Two service levels:
  - *Fully managed*: 14% of rent received + VAT (16.8%). Calderbrook collects rent, arranges repairs, keeps the safety certificates up to date, protects the deposit and handles check-in and check-out. Repairs up to £300 + VAT are ordered without asking the landlord; above that, a quote and the landlord's written approval.
  - *Rent collection*: 9% + VAT. Calderbrook collects rent and pays the landlord; the landlord arranges repairs, but Calderbrook still chases the gas and electrical certificates.
  - Some portfolio landlords have a negotiated rate (10–13%), agreed in their Terms of Business, a side letter or by email.
- **Letting fees.** For each new tenancy the landlord pays 60% of the first month's rent + VAT (minimum £495 + VAT). Tenants pay no fees (Tenant Fees Act 2019).
- **Other landlord fees.** Deposit registration £30 + VAT per tenancy; rent review (Section 13 notice) £50 + VAT. Contractors' costs (repairs, gas checks, EICRs, EPCs, inventories) are passed through at cost and deducted from the landlord's statement.
- **Sales.** Estate agency: 1.2% of the sale price + VAT (1.25% for some instructions), minimum £2,250 + VAT, invoiced on completion and paid by the seller's solicitor.
- **Client money.** Rent comes into the client account. Once a month (first working day of the next month) Arthur runs the landlord statements: rent received in the month, less commission and VAT, less contractor invoices paid in the month, less other fees; the net is paid to each landlord by Faster Payment the same day, and the fees go to the office account in one transfer. Contractor invoices are paid from the client account every Friday. Deposits are taken into the client account with the first month's rent and paid to the (custodial) deposit scheme.
- **Statutory compliance** for every let unit: Gas Safety Record (CP12) every 12 months where there is a gas supply; Electrical Installation Condition Report (EICR) at least every 5 years; Energy Performance Certificate (EPC) valid for 10 years, rating E or better (MEES); smoke and CO alarms; deposit protected and the prescribed information served within 30 days of receipt.
- **Renters' Rights Act 2025.** From 1 May 2026 every assured shorthold tenancy became an assured periodic tenancy: no fixed terms, no Section 21, and rent can only be increased once a year with a Section 13 notice (Form 4A) giving at least two months' notice, to take effect at the start of a rent period. New lets from 1 May 2026 are periodic from day one, with a written statement of terms. Tenants end a tenancy with two months' notice.

## 3. Landlords (customers)

≈ 300 landlords, most owning one or two units. The portfolio landlords matter for the story:

| Code | Landlord | Units | Terms | Notes for the story |
|---|---|---|---|---|
| L001 | Kestrel Residential Ltd | 28 flats at Calder Mill Apartments (LS10) + 6 properties | Fully managed, 10% + VAT (side letter 2023) | Largest client. |
| L002 | Aldermoor Property Holdings Ltd | 14 | Fully managed, 14% → **12% from 1 Sep 2026, agreed only by email** | Arthur still charges 14% (trap S4). |
| L003 | Mr Jonathan & Mrs Claire Whitaker | 9 | Fully managed 14% | Known under three names: Arthur "Mr & Mrs J Whitaker", Xero "Whitaker, Jonathan", bank payee "J C WHITAKER". |
| L004 | Headingley Student Homes LLP | 3 HMOs (18 rooms) | Fully managed 14% | Room-by-room tenancies; one HMO has the gas record expired (G3). |
| L005–L010 | Brookvale Lettings Ltd (12%), Margaret Pickles, Northern Oak Estates Ltd (13%), Imran & Sadia Iqbal (rent collection 9%), Philip Greenwood, Ravenscar Homes Ltd | 4–8 each | | |
| others | 304 individual landlords and small companies | 1–3 each | ≈ 85% fully managed | Accidental landlords, retirees, a few overseas (NRL, see Open points). |

## 4. Suppliers

- **Contractors (≈ 14), paid from the client account and recharged to landlords.**
  - Gas and heating (3), with their engineers' Gas Safe registration numbers (fictional). The largest does the annual gas safety checks.
  - Electrical (2): EICRs and remedials.
  - General maintenance (2), plumbing and drainage (1), locksmith (1), roofing (1), cleaning (1), pest control (1), inventory clerk (1), EPC assessor (1).
  - The three largest send one monthly invoice with a schedule of jobs; the rest invoice job by job. Some are VAT-registered, some not.
- **Office suppliers (office account):** office lease, utilities, IT and software (Arthur Online, Fixflo, Xero, Microsoft 365, property portals — names only), accountants, insurance, client money protection scheme, redress scheme, payroll (BACS), HMRC (PAYE, VAT, corporation tax).

## 5. Systems and what each one hands over

| Folder in `DATOS` | System | Used for | Main users | What is handed over | How things are identified |
|---|---|---|---|---|---|
| `Gestion - Arthur Online` | Arthur Online | Property management and client accounting: properties, units, tenancies, contacts, rent charges and receipts, landlord statements | Lettings, property managers, client accounts | CSV exports at 07/12/2026: properties, units, tenancies, tenants, landlords, rent transactions (Jun–Nov 2026) | Arthur IDs (`PRP-`, `UNT-`, `TNC-`, contact IDs); landlord display names as typed |
| `Mantenimiento - Fixflo` | Fixflo | Repairs: tenants report issues, Calderbrook raises works orders to contractors | Mark Bennett, property managers | CSV exports: issues and works orders; contractors' quotes (PDF) | Fixflo issue and job numbers; property by address text |
| `Contabilidad - Xero` | Xero | Office books: fee invoices, sales invoices, office bills, payroll and VAT; client money kept on separate accounts (client bank, client monies held, deposits pending protection) | Gareth Lloyd, Hannah Price | General Ledger detail (xlsx), Aged Receivables at each month end (xlsx), Invoices and Bills (Xero CSV) | Xero contact names (often different from Arthur) and invoice numbers `INV-` |
| `Banco - Aire Valley and Pennine Mutual` | Two fictional banks | Client account and office account | Hannah, Gareth | Client account: monthly statements in PDF. Office account: monthly CSV downloads | Payer name and the reference the tenant typed |
| `Correo - Outlook` | Microsoft 365 shared mailboxes | Everything with tenants, landlords, contractors and solicitors | Everyone | Four shared mailboxes as `.eml`: lettings@, propertymanagement@, accounts@, sales@ | Email address and signature |
| `Archivos - OneDrive` | OneDrive (company library) | Document filing | Everyone | Tenancy Agreements, Rent Reviews (Section 13 notices), Compliance Certificates (CP12, EICR, EPC), Deposit Protection (certificate and prescribed information), Landlord Statements (monthly statement runs per portfolio), Contractor Invoices, Landlord Terms of Business, Sales (memoranda of sale) | Folder per property address, file names as each person saves them |

## 6. Who does what

1. **Letting.** James Thornton's negotiators list, view and agree new lets; Emma Walsh signs off. The tenancy agreement (written statement of terms) is signed electronically; the PDF is filed in OneDrive.
2. **Move-in.** Hannah Price receives the first month's rent and the deposit in the client account; the deposit is paid to the scheme and the certificate and prescribed information are sent to the tenant and filed.
3. **Rent reviews.** The property manager proposes, the landlord agrees by email, lettings serves the Section 13 notice (Form 4A) by email; the new rent is entered in Arthur.
4. **Maintenance.** Tenants report issues in Fixflo; Mark Bennett raises works orders; contractors send quotes above £300 + VAT; the property manager gets the landlord's approval; contractors invoice; Hannah pays on Friday and the invoice is deducted from the landlord's next statement.
5. **Compliance.** Rachel Moore books gas checks about 4–6 weeks before expiry and EICRs before their due date; certificates arrive by email and are filed in OneDrive, and Rachel updates the expiry dates in Arthur.
6. **Client accounting.** Hannah matches receipts in Arthur, runs the statements on the first working day of the month, pays landlords and transfers fees; Gareth reconciles the client account to Arthur and posts the client money summaries and the office books in Xero.
7. **Sales.** Oliver Grant's team lists, agrees the sale (memorandum of sale to both solicitors) and invoices on completion.

## 7. The story of the period

| Date | Event |
|---|---|
| 1 May 2026 | Renters' Rights Act in force: every AST becomes an assured periodic tenancy. Calderbrook sends the government information sheet to existing tenants in May |
| Jun 2026 | First wave of Section 13 rent reviews (notices served from May, effective from July) |
| Jul 2026 | Gas contractor changes engineers; two checks booked late |
| Aug 2026 | Aldermoor agrees 12% + VAT from 1 Sep by email (21/08; never entered in Arthur) |
| Sep–Oct 2026 | Student HMO changeover in Headingley; peak of new lets |
| Oct 2026 | A contractor invoice deducted twice from a landlord |
| Nov 2026 | Gas Safety Records expired at occupied properties; arrears at several tenancies |
| 30 Nov 2026 | End of data. Statements for November are run on 1 Dec 2026 |

Seeds for traps (detailed in the trap files): expired gas records with tenants in place and others due within a month; a renewed certificate not updated in Arthur; an unsatisfactory EICR with remedials outstanding; an EPC below E; rent in Arthur different from the Section 13 notice; a notice with less than two months; a second increase within 12 months; a contractor invoice deducted twice; works orders with no invoice; a job over the approval limit with no landlord approval; deposits protected late or never; prescribed information not served; a deposit above the five-week cap; a statement that shows rent as received when it never reached the bank; a statement total that differs from the payment; unidentified receipts in the client account; a commission rate agreed only by email; the same landlord and tenant under different names; a sale completed with no invoice; a confidential email in the wrong mailbox.

## 8. Volumes to generate

All generated (`DATOS`, 1,565 files; two runs give identical bytes).

| Item | Generated |
|---|---|
| Arthur Online exports | 6 CSV (properties, units, tenancies, tenants, landlords, rent transactions Jun–Nov with balance b/f) |
| Fixflo | 2 CSV (952 issues, 819 works orders) + 35 contractors' quotes (PDF) |
| Xero | General Ledger Detail (xlsx), 6 Aged Receivables (xlsx), Invoices and Bills (Xero CSV) |
| Bank | 6 client account statements (PDF), 6 office account downloads (CSV) |
| Outlook | 672 .eml in 4 shared mailboxes (≈ 7% noise) |
| OneDrive: tenancy agreements | 94 |
| OneDrive: Section 13 notices | 69 |
| OneDrive: compliance certificates | 261 (CP12 166 + 1 duplicate, EICR 62, EPC 32; includes the earlier certificates still current at trap properties) |
| OneDrive: deposit protection | 177 (certificate 89, prescribed information 88) |
| OneDrive: landlord statements | 12 statement runs (6 months × 2 portfolios; 1846 statements) |
| OneDrive: contractor invoices | 162 |
| OneDrive: terms of business and side letter, memoranda of sale | 14, 51 |
| **Total** | **1,565 files** (slightly above the 1,500 guide; the 29 system exports included) |

## 9. What it tests in Talonic

- **Expiry dates and changes over time**: certificates that expire, rents that change with a Section 13 notice, deposits with a 30-day deadline.
- **No classic ERP**: everything revolves around properties, units and tenants; the same entity is named differently in Arthur, Xero, the bank and the documents.
- **Client money**: statements vs client account vs Arthur.
- **Sample question**: "Which properties have an expired gas safety certificate, and which tenants are affected?"
- **Permissions**: property managers see only their portfolio; compliance does not see client money; finance does not see tenants' ID documents (none are handed over).

## 10. Open points

- **Renters' Rights Act dates (assumed).** Main tenancy reforms in force on 1 May 2026; Form 4A remains the Section 13 notice; two months' minimum notice; tenant notice two months. Anything not certain (the database, the ombudsman, Decent Homes) is left out.
- **Deposit scheme, client money protection, electrical certification body and banks are fictional**, because a document imitating a real scheme's certificate would imitate a real organisation. Gas Safe registration numbers are fictional.
- **Non-resident landlords** (tax withheld at basic rate) are flagged in Arthur but not modelled in the statements.
- **Outlook export format**: one `.eml` per message per shared mailbox (a PST is not generated).
- **Volume**: the managed portfolio is smaller than a real 40-person agency would usually hold, so the number of certificates stays within the light scope. Revenue per head is low (≈ £32k) as a result.
- **Appliance makes** on gas records use real boiler brand names as plain text (as on any real CP12); no manufacturer document is imitated.
- **Client money in Xero** is posted as monthly summaries from Arthur's client ledger (common with Arthur), so Xero's client bank differs from the bank by the traps S1, S2 and C1.
