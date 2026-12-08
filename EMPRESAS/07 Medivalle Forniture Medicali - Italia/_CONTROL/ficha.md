# 07 · Medivalle Forniture Medicali S.r.l. — Company profile (ficha)

> Fictional company for Talonic's synthetic test bench. Batch 1, light scope (see `PLAYBOOK.md` §3).
> This file lives in `_CONTROL` and is **never uploaded to Talonic**. It is the spec that the ground truth (`_CONTROL/verdad`) and everything in `DATOS` are generated from.
> Owner: Martin · Version 1.1 · 8 Dec 2026 · figures match the generated truth in `verdad/`
> Org chart and onboarding personas: `_CONTROL/organigrama_y_personas.md`

## 1. At a glance

| | |
|---|---|
| Legal name | Medivalle Forniture Medicali S.r.l. (sole shareholder: Bianchi Holding S.r.l.) |
| VAT number / tax code (P.IVA = C.F.) | 04182730376 (fictional; valid check digit; office code 037 = Bologna) |
| Company register | REA BO-361204 · share capital EUR 520,000.00 fully paid |
| Registered office and offices | Via Ferruccio Parri 14, 40128 Bologna (BO) |
| Warehouse | Via dell'Artigianato 22, 40057 Granarolo dell'Emilia (BO): controlled temperature, 2,400 m² |
| Founded | 1996 by Giorgio Bianchi; run since 2015 by his son Alessandro Bianchi (CEO) |
| Sector | Distribution of medical devices (wholesale), mainly to public hospitals (tenders) and private clinics in Emilia-Romagna |
| Quality system | ISO 9001:2015 and ISO 13485:2016 (distribution and storage), certified by CertiMed Europa S.r.l. (fictional) |
| Employees | 90 (12 named in the org chart, the rest in teams; 31 in the warehouse) |
| Revenue 2025 | ≈ EUR 16.4 million net of VAT (stated in `empresa.json`; only Jun–Nov 2026 is generated: EUR 8,456,833.40) |
| Currency | EUR |
| Fiscal year | Calendar year |
| Language | Italian. Foreign manufacturers write in English (UK, Ireland, Denmark) or German (Germany) |
| Formats | Dates `gg/mm/aaaa` · numbers `1.234.567,89` · VAT 22% (4% for osteosynthesis implants, Tab. A parte II n. 30) |
| Data period | 1 Jun – 30 Nov 2026 (6 months). Export date 7 Dec 2026. Open items from before June exist when still open |

## 2. What the company does

- **Distributor, not manufacturer.** Medivalle buys finished medical devices from eight manufacturers (Italian, German, British, Irish and Danish) under distribution agreements, stores them in its warehouse and resells them. Under the MDR (Reg. EU 2017/745, art. 14) it must check, before making a device available, that it carries the CE mark, that the manufacturer has a valid certificate from a notified body (for classes Is, IIa, IIb and III) and a declaration of conformity, and it must keep **lot traceability** to the customer.
- **50 active items** in eleven families: central and peripheral venous catheters, infusion sets, syringes and needles, mechanical staplers and clips, osteosynthesis screws and plates, advanced wound dressings, surgical drapes and gowns, anaesthesia circuits and HME filters, examination gloves. Each item has a Medivalle code (`MV-…`), the manufacturer's REF, risk class (I, IIa, IIb, III), CND code, Italian medical-device register number (*numero di repertorio*, RDM) and UDI-DI (GTIN-14).
- **Two kinds of customers.**
  - **Public health bodies** (ASL/AUSL, hospital trusts, one IRCCS). They buy through **public tenders** (*gare d'appalto*, D.Lgs. 36/2023): a contract per tender lot with a CIG, a fixed adjudicated price and a duration. Orders come through the regional order system (NSO), one invoice per order, FatturaPA `FPA12` to a 6-character office code, **split payment** (*scissione dei pagamenti*: the hospital pays VAT to the State, Medivalle collects only the taxable amount), payment at 60 days that in practice is 75–120.
  - **Private clinics** (*case di cura*, outpatient centres, nursing homes). They order by email from Medivalle's price list with a negotiated discount. Deferred monthly invoice (`TD24`, one invoice per month listing every DDT), FatturaPA `FPR12` to a 7-character recipient code, paid by bank transfer or Ri.Ba. at 60 days end of month.
- **Every delivery has a DDT** (*documento di trasporto*) with lot and expiry per line. The invoice repeats the lot (in `AltriDatiGestionali`) and the register number (`CodiceArticolo` type `DM1`).
- **Safety notices.** When a manufacturer issues a Field Safety Notice (FSCA) or a recall, the PRRC (Elena Marino) must find every customer that received the affected lots and notify it, by PEC for hospitals.

## 3. Customers (26 active: 9 public, 17 private)

| Code | Customer (fictional) | Type | Notes for the story |
|---|---|---|---|
| P01 | Azienda USL Valle del Reno (Casalecchio di Reno) | Public | Advanced dressings tender G3 (from Mar 2026). |
| P02 | Azienda Ospedaliero-Universitaria Policlinico Felsineo (Bologna) | Public | Largest customer. Catheter tender G1. Invoice rejected by the SdI (wrong office code) and re-issued under a new number. |
| P03 | Azienda USL Pianura Estense (Ferrara) | Public | Staplers tender G4. Invoiced at a revised price that the hospital never approved. |
| P04 | Azienda USL Terre del Panaro (Modena) | Public | Syringes and needles tender G6 (joint tender with P08). |
| P05 | IRCCS Istituto Ortopedico Villa Aldrovandi (Bologna) | Public | Osteosynthesis tender G2. Receives Orthelia lots after the certificate expired. |
| P06 | Azienda USL Romagna Costiera (Rimini) | Public | Open tender G7 (drapes and gowns), due 18 Dec 2026, incomplete. |
| P07 | Azienda Ospedaliera Santa Viviana (Parma) | Public | Anaesthesia circuits tender G5. |
| P08 | Azienda USL Val d'Enza (Reggio Emilia) | Public | Joint tender G6 with P04. Open tender G8 (peripheral catheters), due 12 Jan 2027. |
| P09 | Azienda Ospedaliera di Rilievo Regionale "Ospedale dei Colli Bolognesi" | Public | Small, direct awards with CIG. |
| C01–C17 | Private clinics, outpatient centres and nursing homes (Bologna, Modena, Imola, Ferrara, Ravenna, Reggio Emilia) | Private | One of them pays late; one is not told about the FSCA; one receives a lot that differs from its invoice. |

## 4. Suppliers (17: 8 manufacturers, 9 services)

| Group | Suppliers (fictional) | Notes |
|---|---|---|
| Manufacturers (8) | Valtrebbia Biomedica S.p.A. (IT, catheters and infusion), Orthelia Implants S.r.l. (IT, Mirandola, osteosynthesis), Arnoldi Dispositivi S.r.l. (IT, Mirandola, syringes and needles), Steriltex Medical GmbH (DE, drapes and gowns), Kessler Wundversorgung GmbH (DE, dressings), Lindauer Handschuhwerk GmbH (DE, gloves, class I), Haverford Surgical Ltd (UK, staplers, EU representative in Ireland), Nordhavn Respiratory ApS (DK, anaesthesia circuits) | Distribution agreements on the server. Italian manufacturers invoice through the SdI; foreign ones send a PDF invoice and Medivalle self-bills a `TD18` integration document for intra-EU purchases. |
| Notified bodies (3) | CertiMed Europa S.r.l. (NB 2981, Milan), Prüfstelle Medizinprodukte Nord GmbH (NB 2874, Hamburg), Shannon Notified Body Ltd (NB 2917, Limerick) | Only as issuers of certificates. |
| Services (9) | Courier for hospitals, waste disposal, warehouse lease, insurance, the payroll consultant, the TeamSystem reseller, cleaning, utilities, forklift rental | Invoices through the SdI. |

## 5. Systems and what each one hands over

There is **no CRM**: customer knowledge lives in Outlook, PEC and the server. Two mailboxes receive legal and commercial mail, and the same message often arrives in both.

| Folder in `DATOS` | System | Used for | Main users | What is handed over | How a customer is identified |
|---|---|---|---|---|---|
| `ERP - TeamSystem` | TeamSystem (ERP, warehouse, invoicing) | Master data, customer orders, DDT, stock with lots, open items | Everyone in operations and administration | Excel exports: customers, suppliers, items and lots, stock movements, customer orders, open items (*scadenzario*) | TeamSystem code (`C00123`), legal name in capitals, P.IVA |
| `Facturacion - FatturaPA SdI` | SdI through the TeamSystem e-invoicing hub | Issued and received e-invoices | Giulia Romano, Francesca Colombo | Issued `IT04182730376_xxxxx.xml` (FPA12/FPR12) with every SdI receipt (RC, NS, MC, NE, DT); received `.xml.p7m` (signed) or `.xml`, with some courtesy PDFs | P.IVA / C.F., IPA office code or SdI recipient code |
| `Correo - PEC` | Certified email (PEC) | Legal mail: tender communications, award notices, contracts, payment reminders, FSCA notices to hospitals | Giulia Romano, Chiara Greco, Elena Marino | One PEC mailbox, one `.eml` per message as the provider stores it: `POSTA CERTIFICATA:` envelopes with `daticert.xml`, `postacert.eml` and `smime.p7s`, plus acceptance and delivery receipts of what Medivalle sent | Sender's PEC address and the entity's letterhead |
| `Correo - Outlook` | Microsoft Outlook (Exchange) | Day-to-day mail: private clinics' orders, quotes, manufacturers, complaints, internal | Sales, quality, administration, tenders office | Four shared mailboxes (`commerciale@`, `qualita@`, `amministrazione@`, `gare@`), one `.eml` per message in `Posta in arrivo` and `Posta inviata` | Email domain and signature; nicknames ("il Felsineo", "Aldrovandi") |
| `Archivos - Server` | Company file server (Windows share) | Quality and regulatory files, tenders, logistics, purchasing, product data, administration | All departments, each in its own folder | Certificates and declarations of conformity, FSCA files, one folder per tender, DDT, supplier delivery-note scans, distribution agreements, technical data sheets, price lists, payroll cost summaries | Folder names use nicknames and CIG |

## 6. Who does what

1. **Tenders.** Chiara Greco's office downloads the tender documents from the e-procurement platform, prepares the technical and economic offers (Luca Ricci signs), tracks deadlines in a checklist and receives the award by PEC.
2. **Orders and delivery.** Hospitals order through NSO; clinics by email to `commerciale@`. Sara Gallo's customer service enters the order in TeamSystem. Davide Bruno's warehouse picks the lots (first expiry, first out), prints the DDT and ships with the courier.
3. **Regulatory.** Elena Marino (PRRC) keeps the certificate register, checks every new lot against it, files declarations of conformity and handles FSCA and recalls.
4. **Invoicing and collections.** Giulia Romano's team issues invoices from TeamSystem (hospitals per order, clinics monthly), watches the SdI receipts and chases late payers by PEC.
5. **Purchasing and payables.** Roberto Conti orders from manufacturers. Francesca Colombo checks every received invoice against the goods receipt and the supplier's DDT before it is paid.
6. **Sales.** Luca Ricci (sales director) and Marco Esposito (area manager) manage the clinics and the hospital relationships.

## 7. The story of the period (ground truth events)

| Date | Event |
|---|---|
| Before Jun 2026 | Tenders G1–G6 awarded and running; distribution agreements signed; open invoices from April–May 2026 still unpaid by some hospitals. |
| Jun 2026 | Haverford asks for a 3% price increase; Medivalle asks P03 for a price revision (art. 60 D.Lgs. 36/2023). |
| Jul 2026 | Invoice to P02 rejected by the SdI (office code typo), re-issued with a new number. |
| Sep 2026 | P03 rejects the price revision by PEC; Medivalle keeps invoicing the revised price. |
| 30 Sep 2026 | Orthelia's MDR certificate for osteosynthesis screws expires: renewal not concluded. Lots keep being shipped to hospitals. |
| Oct 2026 | Valtrebbia issues an FSCA on two central-catheter lots; Elena notifies the hospitals by PEC, but one clinic that received the lots is not notified. |
| Nov 2026 | Kessler recalls one dressing lot; customers return stock. Open tenders G7 and G8 are being prepared. |
| 30 Nov 2026 | End of data. Haverford's stapler certificate expires on 31 Jan 2027 and Valtrebbia's catheter certificate on 28 Feb 2027. |

**Seeds for traps** (detailed in `trampas_*.md`): lots sold after the certificate expired and lots whose certificate expires within 60 / 90 days; a legacy MDD certificate that looks expired but is extended by Reg. (EU) 2023/607; the same message received by PEC and Outlook with a different attachment; an SdI rejection and re-issue; an invoiced price above the adjudicated one; an FSCA not passed to one customer; a DDT whose lot differs from the invoice; supplier invoices that don't match the goods received; open tenders with missing documents.

## 8. Volumes generated

Status at 8 Dec 2026: everything below is **done** (`datos_07_medivalle.py --clean`, about 30 s, byte-identical on reruns).

| Item | Generated |
|---|---|
| TeamSystem exports | 7 workbooks (customers, suppliers, items and lots, 2,499 stock movements, 1,929 order lines, receivables and payables open items) |
| Issued e-invoices | 266 XML (150 `TD01` to public bodies, 102 `TD24` deferred to clinics, 14 `TD04` credit notes) + 405 SdI notifications (258 RC, 1 NS, 7 MC, 25 NE, 114 DT) |
| Received e-invoices | 88 through the SdI (34 signed `.xml.p7m`, 54 `.xml`) with their 88 metadata files and 32 courtesy PDFs; 25 PDF invoices of EU manufacturers with 25 `TD18` integrations and their RC |
| PEC | 79 `.eml`: 23 sent, 56 in the inbox (envelopes and acceptance/delivery receipts) |
| Outlook | 334 `.eml` in four shared mailboxes (a message to two mailboxes is in both) |
| Server: DDT issued | 314 PDF (31 of them scans of the signed copy) |
| Server: supplier DDT scans | 6 monthly scans, one page per goods receipt |
| Server: quality and regulatory | 10 certificates, 16 declarations of conformity, 1 extension letter (Reg. 2023/607), FSCA and recall files with 17 letters to customers, 2 registers |
| Server: tenders | 8 folders, 62 files (tender rules, specifications, signed offers `.p7m`, awards, contracts, clarifications, DGUE, checklists, price revision) |
| Server: purchasing, sales, administration, data sheets | 8 distribution agreements, purchase and sales price lists, private-customer conditions, 6 payroll cost summaries, 16 data sheets |
| **Total** | **1,839 files** (≈ 580 of them are SdI notifications and metadata) |

## 9. What it tests in Talonic

- **Lot traceability and certificates.** Joining DDT and invoices (lot), the item master (certificate) and the certificate register (expiry) to answer the PRRC's question.
- **The duplicate inbox.** PEC and Outlook carry the same messages; Talonic must deduplicate and notice when the copies differ.
- **Tender compliance.** Adjudicated price vs invoiced price; open tenders with missing documents.
- **Payables matching.** Received e-invoices against goods receipts and supplier DDT.
- **Permissions.** Tender pricing and payroll costs must not be visible to the PRRC; HR files and tender documents not to accounts payable.
- **Sample question.** "Which lots sold to hospitals have a CE/MDR certificate that is expired or about to expire?" The exact answer goes in the answer key.

## 10. Open points

- **Notified-body numbers** are fictional four-digit numbers; they may coincide with real ones by chance.
- **NSO orders** are represented by their ID in TeamSystem and in the invoices; the order XML files are not handed over.
- **Signed files** (`.p7m`, PEC `smime.p7s`, SdI receipts) are real CMS/XML-DSig structures signed with fictional certificates generated for this test (`d07/pki/`, keys included on purpose); they will not validate against a trusted list.
- **Volume** is above the 800–1,500 guideline (1,839) because every e-invoice comes with its SdI notifications and metadata files, as the e-invoicing hub stores them. They can be left out of ingestion if cost matters.
- **Mail after 30 Nov.** The mailboxes are exported on 7 Dec 2026, so a few messages of 1–7 Dec are included (tender G8 clarifications of 2 Dec).
- **SDI rejection re-issue.** The rejected invoice keeps its number in the register (269/PA) and the re-issue takes the next free number at its date (272/PA), as the brief asks; Italian practice also allows re-sending with the same number.
