# 02 · Kleinert & Vogt Präzisionsteile GmbH — Ground truth (`verdad`)

> **Never uploaded to Talonic.** This folder is the answer key: what really happened in the company, from which every document and system export in `DATOS` is generated and against which Talonic's answers are checked.
> Spec: `../ficha.md` (v1.1). Org chart and personas: `../organigrama_y_personas.md`.

## How it is made

- Generator: `_COMUN/generadores/verdad_02_kleinert_vogt.py` (helpers in `comun.py`). Python 3, standard library only.
- Deterministic: fixed seed, so running it again gives byte-identical files.
- Regenerate from the `EMPRESAS` folder: `python3 _COMUN/generadores/verdad_02_kleinert_vogt.py`
- `organigrama.csv` / `organigrama.json` come from `_COMUN/generar_organigramas.py`, not from this generator.

## Conventions

- CSV in UTF-8 with BOM, comma separator, dot as decimal mark, dates `YYYY-MM-DD`. Lists inside a cell are joined with `|`.
  (The SAP and DATEV exports generated later for `DATOS` will use the German format: `;` and `1.234,56`.)
- Money in EUR. Customer documents carry positive amounts; `art` says whether it is an invoice (`RE`) or a credit note (`GU`).
- Customer codes `C1–C85` (C1–C10 as in the ficha, C11–C85 ordered by size). Supplier codes `S001–S140`. Named people use the org-chart IDs (`kv01`…); everyone else is `P` + Personio number.
- SAP document numbers: two-digit year + series digit + counter. Series: 1 sales order, 2 delivery, 3 invoice, 4 credit note, 5 purchase order, 6 goods receipt, 7 supplier invoice. Example: `2530445` is the 445th customer invoice of 2025.
- `facturas_compra.sap_beleg` is the number in the incoming-invoice log; rejected and duplicate documents get one too, although they are never posted.
- Shutdowns (no shipping, no payment runs): 4–15 Aug 2025, 22 Dec 2025 – 2 Jan 2026, 3–14 Aug 2026.
- Period: 1 Jan 2025 – 30 Nov 2026. "Today" in the fiction is 7 Dec 2026.

## Key answers

| Question | Answer |
|---|---|
| Revenue 2025 (net, invoices minus credit notes) | EUR 42,427,332. Automotive 23.2M, hydraulics 6.4M, mechanical 6.4M, medical 6.4M. Top 10 = 71% |
| Customers invoiced above the framework-contract price in 2025 (sample question) | **Hessler (C2)**: valve-body deliveries 1 Apr – 14 Sep 2025 at the pre-amendment price, EUR 59,453.25 net (EUR 936.19 of it refunded by the complaint credit note). **Rheintal (C3)**: steel-surcharge lines the contract excludes, Oct–Dec 2025, EUR 6,276.87 net. Total EUR 65,730.12. Line by line in `diferencias_precio_contrato.csv` |
| … must not include | ≈ 1,500 lines priced higher by the quantity scale (allowed); the Vellmar steel surcharge (allowed, EUR 5.4k in 2025); Klein Medizintechnik (C11), which was underbilled in Jan–Feb 2026 (EUR 4,218.31) |
| Rheintal steel surcharge, whole period | EUR 36,922.67 net (Oct 2025 – Nov 2026), never noticed |
| Kornmayer (C6) unpaid at insolvency | EUR 283,480.82 gross, 10 invoices from 6 Jul 2026; last payment 11 Aug 2026, last delivery 6 Oct 2026 |
| Deliveries to medical customers without a valid ISO 13485 certificate (14 Mar – 21 Apr 2026) | 22 delivery notes, 4 of them to Vellmar (C4); list in `_resumen.json` |
| Supplier invoices this month that don't match PO or goods receipt (November 2026) | 6 invoices, all "in Prüfung": 2 quantity, 2 price, 2 without PO number; list in `_resumen.json` |
| Supplier overcharges paid without noticing | 15 invoices, EUR 23,471.29 |
| Invoice paid twice | CNC-Service Hohenlohe, RE-2026-04374 (EUR 14,131.46), received again as PDF in March 2026 |
| Early-payment discounts missed | 33 invoices, EUR 14,683.00 |
| Bank-details change requests | Fraud attempt from stahlkontor-sud.de (17 Sep 2026, rejected); Spedition Ammertal (legitimate, changed 8 Oct 2026) |

More totals in `_resumen.json`.

## Tables

**Company and people**

| File | Rows | What it holds |
|---|---|---|
| `empresa.json` | — | Identifiers, bank, systems, numbering, shutdowns, period |
| `empleados.csv` | 280 | Personio: 250 active + 30 leavers (each replaced), department, team, position, manager, entry/exit, shift, pay grade, cost centre. **Sensitive** |
| `gehaelter.csv` | 764 | Salary history (monthly gross): starting point, tariff increases, promotions, individual changes. **Sensitive** |
| `gehaltsanpassungen_2026.csv` | 12 | Contents of the *Gehaltsanpassungen 2026.xlsx* attachment (non-tariff salaries, old and new). **Sensitive** |
| `abwesenheiten.csv` | ≈ 4,900 | Holidays (incl. shutdowns), sickness, child sick days, training, parental leave |
| `organigrama.csv` | 15 | Named people, titles, reporting line and access level |

**Customers, contracts and prices**

| File | Rows | What it holds |
|---|---|---|
| `clientes.csv` | 85 | SAP code, DATEV account (6 differ), HubSpot ID and short name, "SAP Kundennummer" field (filled for 53), VAT treatment, key account, terms, collective invoicing, steel surcharge allowed, quantity scales, rebate, ZUGFeRD from, 2025 revenue |
| `contratos.csv` | 52 | Framework contracts, amendments, quality agreements: validity, steel-surcharge clause, scales, rebate, content |
| `articulos.csv` | 650 | Items: K&V number, customer part number and drawing revision, material, weight, 2025 base price, cost |
| `precios.csv` | 2,638 | Price periods per customer and item, twice: what the contract says (`Vertrag`) and what SAP's special prices say (`SAP`). They differ only for Hessler valve bodies and C11 |
| `mtz_tarifas.csv` | 23 | Monthly supplier alloy and steel surcharges, and the steel surcharge (MTZ) rate passed on to customers |
| `diferencias_precio_contrato.csv` | 160 | Every invoice line billed differently from the contract (Hessler, Rheintal MTZ, C11) |

**Sales (SAP: ORDR, ODLN, OINV, ORIN)**

| File | Rows | What it holds |
|---|---|---|
| `lieferabrufe.csv` | ≈ 5,700 | Monthly call-off schedules of the top 10 customers (the Excel files they email): firm month and two forecast months |
| `pedidos_venta.csv` / `_lineas.csv` | ≈ 1,400 / 10,200 | Sales orders (call-offs, orders, sample orders, free replacements) |
| `entregas.csv` / `_lineas.csv` | ≈ 1,900 / 11,400 | Delivery notes |
| `facturas_venta.csv` | ≈ 1,740 | Invoices and credit notes with status at 30 Nov 2026: paid, discount taken, open, error |
| `facturas_venta_lineas.csv` | ≈ 12,100 | Invoice lines, each with the contract price next to the invoiced price |
| `cobros.csv` / `cobros_aplicaciones.csv` | ≈ 1,560 / 1,660 | Customer payments as they arrive at the bank (payer, IBAN, reference text) and what each one settles, incl. credit notes deducted |
| `reclamaciones_8d.csv` | 30 | Complaints (8D): defect, quantity, outcome (credit note, replacement, rejected) |
| `informes_primera_muestra.csv` | 31 | First-article inspection reports for new parts |

**Purchasing and payables (SAP: OPOR, OPDN, OPCH)**

| File | Rows | What it holds |
|---|---|---|
| `proveedores.csv` | 140 | Suppliers: group, IBAN, terms, discount, direct debit, invoice format, whether they quote K&V's PO number |
| `pedidos_compra.csv` | ≈ 2,660 lines | Purchase orders (≈ 1,720 documents) |
| `recepciones.csv` | ≈ 2,880 lines | Goods receipts (≈ 1,940 documents) |
| `facturas_compra.csv` / `_lineas.csv` | ≈ 1,870 / 3,700 | Incoming invoices: format, PO and receipt links, mismatch type and detail, status, posting and payment, discount taken or lost |
| `pagos.csv` | ≈ 1,700 | Payment runs (Tue/Fri), direct debits, and the recycler's incoming payments |
| `cambios_bancarios.csv` | 2 | Bank-detail change requests: the fraud attempt and the legitimate change |
| `software_abos.csv` | 92 | Subscriptions that appear only as accounting lines (Microsoft 365, HubSpot, Personio, DATEV) |

**Quality, CRM, communication**

| File | Rows | What it holds |
|---|---|---|
| `certificados.csv` | 41 | K&V's own certificates (incl. the ISO 13485 gap) and suppliers' certificates with their renewals; only Härterei Kocher's (S009) expires on 31.07.2026 without a successor |
| `certificados_material.csv` | 291 | EN 10204 3.1 certificates per raw-material receipt; `abgelegt` says whether the PDF is filed |
| `datev_konten.csv` | 225 | SAP code ↔ DATEV account for every customer and supplier |
| `hubspot_empresas.csv` | 300 | HubSpot companies: 85 customers, 3 duplicates, 212 prospects |
| `hubspot_contactos.csv` | 700 | HubSpot contacts |
| `hubspot_deals.csv` | 260 | Deals in the "Anfragen & Angebote" pipeline |
| `ofertas.csv` | 150 | Quotes sent (PDF from SAP) and their outcome |
| `hechos_correo.csv` | 30 | Facts that live only in email (the key threads to hand-write); `confidencial` marks HR and management mail |
| `reuniones.csv` | 72 | Teams meetings and what each records; management meetings are confidential |
| `eventos.csv` | 24 | Timeline of the story |
| `_resumen.json` | — | Totals and answers, recomputed on every run |

**Files in `DATOS` ↔ records** (written by `datos_02_kleinert_vogt.py` on a full run; `ruta` is relative to the company folder)

| File | Rows | What it holds |
|---|---|---|
| `contratos_documentos.csv` | 110 | Contracts, amendments, QSVs and yearly price sheets: contract no., document kind, pages, scanned or not |
| `certificados_documentos.csv` | 41 | Own and supplier certificates |
| `certificados_material_documentos.csv` | 42 | EN 10204 3.1 certificates filed in SharePoint (Jun – Nov 2026) |
| `reclamaciones_8d_documentos.csv` | 30 | 8D reports (PDF or Word) |
| `informes_primera_muestra_documentos.csv` | 35 | First-article reports; `vorlage` 2 = resubmission after rejection |
| `ofertas_documentos.csv` | 72 | Quotes (PDF) and their internal calculation workbooks (`art`) |
| `lieferabrufe_documentos.csv` | 59 | Customers' call-off schedules (Excel) for delivery months Jun – Nov 2026 |
| `einkauf_documentos.csv` | 41 | Supplier price agreements, monthly alloy-surcharge sheets, supplier evaluation |
| `facturas_compra_documentos.csv` | 559 | Incoming e-invoices: format as archived (XRechnung UBL/CII, ZUGFeRD, PDF, scan), mismatch, duplicate, correction |
| `facturas_venta_documentos.csv` | 108 | Outgoing ZUGFeRD invoices and credit notes (Jul – Nov 2026) |
| `correos_documentos.csv` | 1,156 | One row per .eml file: thread, mailbox and folder, sender, recipients, attachments, type, fact (`hecho` = K01–K30), confidential |
| `reuniones_documentos.csv` | 28 | Teams meetings: organiser, participants, minutes, words, transcript and notes paths, confidential |
