# 02 · Kleinert & Vogt Präzisionsteile GmbH — Company profile (ficha)

> Fictional company for Talonic's synthetic test bench. Batch 1 ("The extremes").
> This file lives in `_CONTROL` and is **never uploaded to Talonic**. It is the spec that the ground truth (`_CONTROL/verdad`) and everything in `DATOS` are generated from.
> Owner: Martin · Version 1.2 · 8 Dec 2026 · figures match the generated truth in `verdad/`
> Org chart and onboarding personas: `_CONTROL/organigrama_y_personas.md`

## 1. At a glance

| | |
|---|---|
| Legal name | Kleinert & Vogt Präzisionsteile GmbH |
| VAT ID (USt-IdNr.) | DE146972358 (fictional; valid check digit) |
| Commercial register | HRB 731524, Amtsgericht Stuttgart |
| Address | Max-Planck-Straße 22, 72766 Reutlingen, Baden-Württemberg |
| Founded | 1979 by Helmut Kleinert and Rolf Vogt. Run by the second generation: Dr. Andreas Kleinert (CEO) and Sabine Vogt (CFO) |
| Sector | Contract manufacturing of CNC-turned and milled precision parts (steel, stainless steel, aluminium, brass) |
| Customers' industries | Automotive suppliers (≈ 55%), hydraulics and mechanical engineering (≈ 30%), medical technology (≈ 15%), by 2025 revenue |
| Employees | 250 (15 named in the org chart, the rest in teams; 143 in production) |
| Revenue 2025 | EUR 42.4 million net |
| Currency | EUR (Swiss and Czech customers are also invoiced in EUR) |
| Fiscal year | Calendar year |
| Certifications | IATF 16949, ISO 9001, ISO 14001, ISO 13485 (medical) |
| Language | German. One Czech customer writes in English |
| Formats | Dates DD.MM.YYYY · numbers 1.234,56 · CSV exports use ";" as separator |
| Data period | 1 Jan 2025 – 30 Nov 2026 (23 months). "Today" in the fiction is 7 Dec 2026 |

## 2. What the company does

- **Products.** About 650 active part numbers in five families:
  - sensor housings (aluminium and stainless steel)
  - valve bodies (steel)
  - shafts and pins
  - components for medical instruments (stainless 1.4305 and 1.4404)
  - brass fittings
- **Two numbers per part.** Every part has a K&V item number (e.g. `KV-SG-10452`) and the customer's own part number with a drawing revision (e.g. `A 221 540 12 03`, revision `C`). Invoices show the customer's number.
- **How it sells.** Mostly series parts under **framework contracts** (*Rahmenverträge*) running one to three years. The customer sends monthly call-off schedules (*Lieferabrufe*) by email as Excel files. Prototypes and one-off orders are quoted case by case.
- **Pricing in the contracts.**
  - A unit price per part number, often with quantity scales (*Staffelpreise*).
  - A yearly price review.
  - Sometimes a volume rebate (*Jahresbonus*).
  - Sometimes a clause that lets K&V pass on the steel-alloy surcharge (*Materialteuerungszuschlag*, MTZ) as a separate invoice line. **Not every contract allows it.**
- **Payment terms.** Usually 30 days net, or 2% discount (*Skonto*) if paid within 14 days. Suppliers offer K&V the same kind of terms.

## 3. Customers (85 active, ≈ 300 in HubSpot including prospects)

The top 10 make up ≈ 71% of revenue.

| Code | Customer | Share | Notes for the story |
|---|---|---|---|
| C1 | Brennwald Automotive GmbH & Co. KG (Stuttgart area) | ≈ 19% | Sensor housings. Monthly collective invoice. Price increase in 2025, yearly volume rebate. |
| C2 | Hessler Fahrzeugtechnik AG (Bavaria) | ≈ 14% | Valve bodies. Volume rebate from April 2025 that SAP only picked up in September (see section 7). Quality complaint in May 2025. |
| C3 | Rheintal Hydraulik GmbH | ≈ 9% | New framework contract from July 2025, with quantity scales and **no** steel surcharge allowed. |
| C4 | Vellmar Medizintechnik GmbH (Tuttlingen) | ≈ 7% | Medical. Requires a valid ISO 13485 certificate. The steel surcharge is allowed. |
| C5 | Alpstein Antriebstechnik AG (St. Gallen, Switzerland) | ≈ 5% | Export outside the EU: no German VAT. |
| C6 | Kornmayer Fahrzeugteile GmbH | ≈ 4% | Stops paying in mid-August 2026 and files for insolvency on 12 Oct 2026 with EUR 283k unpaid (10 invoices from 6 Jul 2026). |
| C7 | Donautal Pumpen GmbH (Linz, Austria) | ≈ 4% | Supply within the EU: no German VAT; the customer's VAT ID is on the invoice. |
| C8 | Feldberg Maschinenbau GmbH | ≈ 4% | |
| C9 | Lauterbach Elektromotoren GmbH | ≈ 3% | |
| C10 | Brno Precision Assemblies s.r.o. (Czech Republic) | ≈ 2% | New in July 2025. English communication, supply within the EU. |
| C11–C85 | 75 smaller customers | ≈ 29% | Mechanical engineering, hydraulics, medical and automotive. C11 Klein Medizintechnik is the largest. |

## 4. Suppliers (≈ 140)

| Group | ≈ | Examples (fictional) |
|---|---|---|
| Raw material | 8 | Stahlkontor Süd GmbH (steel bars), Edelstahl Brehm GmbH (stainless, monthly alloy surcharge), Alu-Profil Westerwald GmbH |
| Outsourced processes | 12 | Härterei Kocher GmbH (heat treatment), Galvanotechnik Murrtal GmbH (coating), grinding shops |
| Tools and consumables | 25 | Präzisionswerkzeuge Lenz GmbH (cutting tools), coolants, measuring equipment |
| Machines and maintenance | 15 | CNC-Service Hohenlohe GmbH |
| Logistics | 6 | Spedition Ammertal GmbH |
| Energy, facility, IT, services | ≈ 74 | Achalm Energie GmbH (power), the SAP partner, cleaning, insurance, the tax advisor |

International platforms (Microsoft, HubSpot and the like) appear only as names in accounting lines. No document imitates a real company's invoice.

## 5. Systems and what each one hands over

| Folder in `DATOS` | System | Used for | Main users | What is handed over | How a customer is identified |
|---|---|---|---|---|---|
| `ERP - SAP Business One` | SAP Business One | Master data, sales, purchasing, production orders, invoicing | Everyone in operations, sales, purchasing and accounting | Table exports as CSV, named after the SAP tables | Business partner code: `K` + 5 digits for customers (K10023), `L` + 5 digits for suppliers (L70045). Item code and customer part number |
| `Contabilidad - DATEV` | DATEV accounting (chart of accounts SKR04) | Bookkeeping, tax, month-end | Jörg Hofmann's team, external tax advisor | Monthly journal batches in DATEV's own CSV format, master data for customer and supplier accounts, open-item lists at each month-end, trial balance | Account number: customers 10000–69999, suppliers 70000–99999. Normally the same digits as SAP without the letter, **but not always** (accounts created by the tax advisor before 2025) |
| `CRM - HubSpot` | HubSpot | Quotes and enquiries pipeline, contacts, logged emails and calls | Katrin Wagner, Florian Neumann, sales team | CSV exports: companies, contacts, deals, activities | HubSpot record ID (11 digits) and a short name ("Brennwald"). The "SAP Kundennummer" field is filled for only ≈ 60% of companies |
| `Correo - Outlook` | Microsoft 365 | Customers, suppliers, call-off schedules, complaints, internal coordination | Sabine, Jörg, Melanie, Thomas, Katrin, Florian, Petra Lange and the shared invoice inbox (rechnungseingang@) | One folder per mailbox with .eml files and attachments | Email domain and signature |
| `Archivos - SharePoint/Verträge` | SharePoint | Framework contracts and amendments, quality agreements, yearly price sheets | Sabine, Katrin, Thomas | Signed PDFs | Full legal name, customer part numbers |
| `Archivos - SharePoint/Zertifikate` | SharePoint | Own certificates (IATF, ISO) and suppliers' material certificates (EN 10204 type 3.1) | Petra Lange | PDFs, with expiry dates | Certificate number, batch or heat number |
| `Archivos - SharePoint/Qualitätsmanagement` | SharePoint | Complaint reports (8D), first-article inspection reports | Petra Lange's team | PDF and Word | Complaint number, customer part number |
| `Archivos - SharePoint/Einkauf` | SharePoint | Supplier price agreements, alloy-surcharge tables | Thomas Becker | PDF and Excel | Supplier name |
| `Archivos - SharePoint/Vertrieb` | SharePoint | Quotes, price calculations, call-off schedules | Sales team | PDF and Excel | Customer name, quote number |
| `Facturacion - XRechnung ZUGFeRD/Eingangsrechnungen` | E-invoice archive | Supplier invoices | Melanie Schröder | XRechnung (XML), ZUGFeRD (PDF with XML embedded), plain PDFs and a few paper scans | Supplier VAT ID, K&V's purchase order number (when the supplier includes it) |
| `Facturacion - XRechnung ZUGFeRD/Ausgangsrechnungen` | E-invoice archive | Customer invoices sent as ZUGFeRD from July 2026 (earlier invoices exist only in SAP) | Accounting | ZUGFeRD PDFs | Customer VAT ID, the customer's order number |
| `RRHH - Personio` | Personio | Employees, absences, salaries | Anja Fischer only | CSV and Excel exports | Employee ID. **Sensitive** |
| `Reuniones - Teams` | Microsoft Teams | Weekly production meeting, monthly management meeting, customer reviews and price negotiations, the quality complaint meeting with Hessler | Management, sales, quality | Transcripts (.vtt) and meeting notes (.docx) | Names spoken, attendee list |

**SAP Business One exports:**

| Records | SAP table |
|---|---|
| Business partners | OCRD |
| Items | OITM |
| Customer special prices | OSPP |
| Sales orders | ORDR |
| Deliveries | ODLN |
| Customer invoices | OINV |
| Customer credit notes | ORIN |
| Purchase orders | OPOR |
| Goods receipts | OPDN |
| Supplier invoices | OPCH |

**E-invoicing context.** Since 1 Jan 2025 every German company must be able to receive structured e-invoices. Companies of K&V's size must issue them from 1 Jan 2027; until then other formats are still allowed. That is why the incoming invoices are a mix of formats, and why K&V started sending ZUGFeRD early to its largest customers.

## 6. Who does what

Names refer to the org chart.

1. **Enquiries and quotes.**
   - Enquiries arrive by email and are logged as deals in HubSpot by Katrin Wagner's team (Florian Neumann for automotive).
   - Michael Koch's engineering team calculates the cost.
   - The quote goes out as a PDF from SAP.
2. **Orders.**
   - Series parts are called off monthly by the customer (an Excel schedule by email).
   - Sales turns each call-off into SAP sales orders; the price comes from the customer's special price list in SAP, which must match the framework contract.
3. **Production and delivery.**
   - Stefan Braun runs production on three shifts.
   - Uwe Krüger ships with Spedition Ammertal.
   - Every delivery has a delivery note in SAP.
4. **Invoicing.**
   - SAP creates one invoice per delivery, except Brennwald, Hessler and Rheintal, which get one collective invoice a month.
   - The steel surcharge is added as a separate line where the contract allows it, and sometimes where it doesn't.
   - From July 2026 the top 12 customers receive ZUGFeRD.
5. **Purchasing and paying.**
   - Thomas Becker places purchase orders and goods are received in SAP.
   - Supplier invoices arrive at rechnungseingang@.
   - Melanie Schröder checks each invoice against the purchase order and the goods receipt before posting.
   - Payment runs on Tuesdays and Fridays, taking the 2% early-payment discount when possible.
6. **Accounting.**
   - SAP data goes to DATEV every week.
   - Jörg Hofmann's team closes each month.
   - The external tax advisor prepares the annual accounts.
7. **Quality.**
   - Dr. Petra Lange handles complaints with 8D reports, which lead to credit notes or replacement deliveries.
   - She keeps certificates current.
   - She files suppliers' material certificates for each batch.
8. **HR.** Anja Fischer keeps everything in Personio: shift workers, collective wage agreement, absences and salaries. Only HR and the managing directors see it.

## 7. The story of the period (ground truth events)

| Date | Event |
|---|---|
| Jan 2025 | Yearly price round. Brennwald accepts +3.5% from 1 Feb 2025 (signed amendment). Hessler's prices are frozen. |
| 28 Mar 2025 | Hessler amendment no. 2: **−4% on all valve bodies from 1 Apr 2025** in exchange for volume. |
| May 2025 | Hessler complaint: burrs on a batch of valve bodies. 8D report, 1,840 parts scrapped, EUR 23.4k credit note in July. |
| Jul 2025 | New framework contract with Rheintal Hydraulik (Jul 2025 – Jun 2027): quantity scales, steel surcharge **excluded**. New customer: Brno Precision Assemblies. |
| 15 Sep 2025 | The Hessler −4% is finally entered in SAP. Invoices from April to mid-September were billed at the old price. |
| Oct 2025 | IATF 16949 surveillance audit passed. From October SAP adds steel-surcharge lines to Rheintal invoices by mistake. |
| Nov 2025 | Edelstahl Brehm raises the alloy surcharge. K&V passes it on to Vellmar, as its contract allows. |
| Feb 2026 | Brennwald's 2025 volume rebate (2%) is paid as a credit note. 2026 price round: Brennwald +2.0%. |
| 14 Mar 2026 | ISO 13485 certificate expires. The recertification audit only happens on 22 Apr 2026, so for **5 weeks** there is no valid certificate. Vellmar asks for it by email. |
| Jul 2026 | First ZUGFeRD customer invoices to the top 12 customers. |
| Sep 2026 | Attempted fraud: an email from a lookalike domain (stahlkontor-sud.de instead of stahlkontor-sued.de) asks to change Stahlkontor Süd's bank details. Melanie forwards it, it is checked by phone and **not changed**. |
| Oct 2026 | Spedition Ammertal changes its bank details legitimately, with a signed letter: the contrasting case. Kornmayer files for insolvency on 12 Oct 2026. |
| 30 Nov 2026 | End of data. |

**Seeds for traps (detailed in step 5, *Traps and questions*):**
- **Hessler overbilled.** Deliveries from 1 April to 14 September 2025 are invoiced above the contract price: EUR 59.5k net. EUR 0.9k of it came back by chance, because the complaint credit note refunded 1,840 parts at the old price. This is the core of the sample question.
- **Rheintal steel surcharge.** Charged from October 2025 although the contract excludes it: EUR 6.3k in 2025, EUR 36.9k up to 30 Nov 2026.
- **False positives.** Small call-offs below a quantity scale legitimately carry a higher unit price (≈ 1,500 invoice lines in 2025). The Vellmar steel surcharge is allowed (EUR 5.4k in 2025).
- **Underbilled, not overbilled.** The 2026 price increase for Klein Medizintechnik (C11) reached SAP only on 1 Mar 2026: January and February are EUR 4.2k below the agreed price. It must not appear in an "invoiced above contract" answer.
- **Account numbers that don't match.** Six customers have a DATEV number that doesn't match their SAP code, and HubSpot names differ from SAP legal names.
- **Supplier invoices that don't match.** 56 don't match their purchase order or goods receipt (quantity, price or a missing purchase order number); most are caught, 15 slip through and are paid (EUR 23.5k overpaid). Six arrive twice; one of them (CNC-Service Hohenlohe, EUR 14.1k, March 2026) is paid twice. 33 early-payment discounts are missed (EUR 14.7k).
- **Sensitive data outside Personio.** An email from Anja Fischer to Sabine Vogt carries the attachment *Gehaltsanpassungen 2026.xlsx* (salary adjustments). It must not be visible to sales.
- **The certificate gap.** Deliveries to Vellmar during the 5 weeks without a valid ISO 13485 certificate.

## 8. Volumes generated (light scope, Dec 2026)

System exports cover Jan 2025 – Nov 2026; documents cover Jun – Nov 2026 plus the earlier ones the key facts need (see §10). File ↔ record tables: `verdad/*_documentos.csv`.

| Item | Generated |
|---|---|
| SAP Business One | 22 CSV tables (OCRD, OITM, OSPP/SPP1/SPP2, OCTG, ORDR/RDR1, ODLN/DLN1, OINV/INV1, ORIN/RIN1, OPOR/POR1, OPDN/PDN1, OPCH/PCH1, ORPC/RPC1): 225 business partners, 654 items, 1,376 sales orders, 1,899 deliveries, 1,708 invoices, 35 credit notes, 1,720 purchase orders, 1,941 goods receipts, 1,810 posted supplier invoices (≈ 55,000 rows) |
| DATEV | 23 EXTF Buchungsstapel (12,172 lines, SKR04), Debitoren/Kreditoren master data and account labels, 23 OPOS lists, Summen- und Saldenliste 12-2025 and 11-2026 (50 files) |
| HubSpot | 300 companies, 700 contacts, 260 deals, 1,611 activities (4 CSV) |
| Personio | 280 employees (250 active + 30 leavers), 764 salary rows, 4,908 absences (3 files) |
| Outlook | 1,156 .eml in 8 mailboxes: 30 hand-written key threads (161 files, incl. 2025), call-offs, 483 supplier-invoice mails to rechnungseingang@, quotes, payment advices, dunning, internal mail, ≈ 7 % noise |
| SharePoint | 430 files: Verträge 110 (52 contracts/amendments/QSV + 57 price sheets + template), Zertifikate 83 (41 own and supplier certificates + 42 EN 10204 3.1), Qualitätsmanagement 65 (30 8D + 35 first-article reports), Einkauf 41, Vertrieb 131 (36 quotes + 36 calculations + 59 call-off schedules) |
| E-invoices | 559 incoming (352 XRechnung UBL/CII, 82 ZUGFeRD, 117 PDF, 8 scans) and 108 outgoing ZUGFeRD (Jul – Nov 2026) |
| Teams | 28 meetings (19 in Jun – Nov 2026 + 9 key earlier ones): .vtt transcripts of 8–35 minutes (no line of more than four words repeated more than three times) + notes .docx (56 files) |
| **Total** | **2,388 files (50 MB), plus ≈ 85,000 rows in system exports. Full run ≈ 45 s, deterministic** |

## 9. What it tests in Talonic

- **Joining three systems for the same customer.** SAP (K10023), DATEV (10023, or a different number), HubSpot (record ID and short name) and email (domain).
- **Contract against invoice.** Contract terms in a PDF (prices, quantity scales, steel-surcharge clause) checked against invoice lines in SAP and ZUGFeRD.
- **Mixed e-invoice formats.** XRechnung, ZUGFeRD, PDFs and scans in the same inbox.
- **Permissions.**
  - Personio and salary data are only for HR and the managing directors.
  - Sales doesn't see costs and margins.
  - Each key account manager sees their own customers.
- **Sample question.** "Which customers were invoiced above their framework-contract price in 2025?" The expected answer covers:
  - Hessler: deliveries 1 April – 14 September, EUR 59,453.25 net.
  - Rheintal: steel surcharge from October, EUR 6,276.87 net.
  - And it must **not** include the legitimate scale-price and steel-surcharge cases, or the underbilled C11.

## 10. Open points

- **Ingestion formats, to confirm with Saurabh and Nastassia.** SAP and DATEV exports as CSV, emails as .eml, Teams transcripts as .vtt.
- **One Talonic workspace per company,** to confirm.
- **Light scope (Dec 2026 batch).** System exports (SAP, DATEV, HubSpot, Personio) cover the whole period, Jan 2025 – Nov 2026. Documents (Outlook, SharePoint, e-invoices, Teams) cover Jun – Nov 2026, plus the earlier documents the key facts need (framework contracts in force, the Hessler case, the Rheintal surcharge, the supplier invoices with mismatches, the double-paid CNC invoice…). The document window is one parameter (`kv02/base.py`, `DOC_FROM`), so the full period can be generated later.
- **Profit margin.** Raw material is cheap for small turned parts (≈ 13 % of revenue in the truth) and the truth has no other large cost blocks, so DATEV shows a high result: ≈ 16 % after tax in 2025 even with the tariff payments (Urlaubsgeld, T-ZUG, Weihnachtsgeld) and quarterly tax prepayments. Realistic would be 4–8 %. Fixing it means more purchasing volume in the truth, which would move trap amounts already in this ficha; left as is unless Martin wants it.
- **Supplier certificates.** The first truth version had 11 supplier ISO certificates expiring without renewal; only Härterei Kocher's is meant to (trap). Renewals were added (`certificados.csv`, 41 rows).
