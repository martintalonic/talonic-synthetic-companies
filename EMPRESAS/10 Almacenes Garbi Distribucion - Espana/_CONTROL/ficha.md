# 10 · Almacenes Garbí Distribución S.L. — Company profile (ficha)

> Fictional company for Talonic's synthetic test bench. Batch 5 (volume test).
> This file lives in `_CONTROL` and is **never uploaded to Talonic**. It is the spec that the ground truth (`_CONTROL/verdad`) and everything in `DATOS` are generated from.
> Owner: Martin · Version 1.1 · 8 Dec 2026 · figures match the generated truth in `verdad/` (`_resumen.json`)
> Org chart and onboarding personas: `_CONTROL/organigrama_y_personas.md`

## 1. At a glance

| | |
|---|---|
| Legal name | Almacenes Garbí Distribución S.L. (trade name on Amazon: *Garbí Home*) |
| Tax ID (NIF) | B65892283 (fictional; valid check digit). EU VAT ID ES B65892283 |
| Registry | Registre Mercantil de Barcelona, tom 41.226, foli 88, full B-387.512 |
| Address | Carrer del Teler 18, Polígon Industrial Can Roqueta, 08202 Sabadell (Barcelona). Office and a 6,500 m² warehouse |
| Founded | 2009, by Jordi Garbí Puig (sole director and majority owner) |
| Sector | Online wholesaler of homeware: kitchen, home textiles, storage and organisation |
| Employees | 50 (11 named in the org chart). 27 in the warehouse; seasonal staff in Oct–Nov (up to 56 on payroll) |
| Revenue 2025 | EUR 5.48 million net (annual accounts 2025). Period Jun–Nov 2026: EUR 2,564,767 net |
| Currency | EUR |
| Fiscal year | Calendar year. VAT returns quarterly (modelo 303) |
| Languages | Spanish with customers outside Catalonia and with Spanish suppliers; Catalan inside the company, with Catalan suppliers (who invoice in Catalan) and with Catalan shops that write in Catalan |
| Formats | Dates DD/MM/YYYY · numbers 1.234,56 · "€" after the amount |
| Data period | 1 Jun – 30 Nov 2026 (6 months). Systems exported on 7 Dec 2026 |

## 2. What the company does

- **B2B web shop (≈ 95% of revenue).** About 150 independent shops (hardware stores, *droguerias*, homeware and gift shops) and 3 regional chains order through `b2b.almacenesgarbi.com`, a PrestaShop store with wholesale prices. Orders are paid:
  - by card at checkout (Redsys virtual card terminal of the bank) — 65 shops;
  - by bank transfer before shipping — 41 shops;
  - on 30-day credit by transfer — 45 shops; the 3 chains on 60 days. The chains send their own purchase orders by email; Carla Riera types them into the PrestaShop back office.
- **Amazon (≈ 5%).** 55 of the 88 SKUs are sold to consumers on Amazon.es as *Garbí Home*, shipped from Garbí's own warehouse (merchant-fulfilled, not FBA). Amazon pays every 14 days.
- **Invoicing.** Holded's connectors issue the invoices: one **complete invoice** (series `F2026-`) per web order when it ships, and one **simplified invoice** (series `FS2026-`) per Amazon order. Credit notes: `R2026-` for complete invoices, `RS2026-` for simplified ones. Business buyers on Amazon can ask for a complete invoice that replaces the simplified one (type F3).
- **Verifactu.** Garbí adopted Verifactu voluntarily on 2 Jan 2026 (the general obligation starts in 2027): every invoice carries the QR code and the "VERI*FACTU" legend, and Holded sends each record to the AEAT with its chained hash.
- **Recargo de equivalencia.** Shops run by self-employed retailers (81 *autónomos*) are in the equivalence surcharge regime: their invoices add 5.2% on top of 21% VAT. Companies (S.L.) are not.
- **Shipping.** Three fictional carriers pick up at the warehouse every working day:
  - *TransVallès Express* (Barberà del Vallès): parcels and pallets to shops in Catalonia; invoices in Catalan.
  - *MesetaPack Envíos Urgentes* (Getafe): parcels to the rest of Spain, and Amazon orders until 31 Aug.
  - *Xpress Llevant Paqueteria* (Riba-roja de Túria): Amazon orders from 1 Sep (cheaper).
- **Seasonality.** August is quiet; October–November peak (Christmas stock for shops, Black Friday on Amazon on 27 Nov).

## 3. Customers

| Group | Count | Notes |
|---|---|---|
| Independent shops | 150 (`C001`–`C150`) | 101 in Catalonia, 17 Valencia region, 11 Aragón, 5 Balearic Islands, 5 Madrid, 15 rest of Spain. 81 *autónomos* (with RE), 69 companies |
| Regional chains | 3 (`K01`–`K03`) | Cadena Llar Plus (Granollers), Hogarama Bazares (Paterna), Ferreterías Unidas del Ebro (Zaragoza, cooperative). 5% discount, 60 days |
| Outlet buyer | 1 (`C900`) | Stocks i Oportunitats Vallès: one end-of-line sale in October, invoiced by hand |
| Amazon consumers | 5,460 orders | Simplified invoices; 26 business buyers asked for a complete invoice |

- The same shop goes by different names: trade name in PrestaShop (*Ferreteria Puig*), legal name in Holded (*JOAN PUIG SERRA* or *FERRETERIA PUIG S.L.*), and the payer's name in the bank (often the owner as a person).
- 3 shops stop ordering in August; 3 credit customers stop paying from 10 Aug (see §7).

## 4. Suppliers (23)

| Group | Suppliers | Language of their invoices |
|---|---|---|
| Goods (12) | Tèxtils Ribes del Ter (Ripoll), Ceràmica Bisbal Artesana, Tovalloles Pirineu, Vidres del Maresme, Plàstics Montcada, Teixits de Cuina Bages, Cistelleria i Ordre Empordà | Catalan |
| | Fundiciones Menaje Ibérica (Ibi), Cuchillería Albacete Tradición, Importaciones Zhongshan Europa (Badalona), Hogar Útil Distribuciones (Valencia), Metalúrgica Hogar Navarra | Spanish |
| Packaging (1) | Embalatges Ripollet | Catalan |
| Services (7) | Warehouse landlord (rent with 19% IRPF withholding, modelo 115), electricity, payroll advisor, forklift renting, cleaning (Catalan); fibre and alarm (Spanish) | |
| Carriers (3) | TransVallès (Catalan), MesetaPack and Xpress Llevant (Spanish) | |

- Xavier Bosch sends a purchase order (`PC-2026-nnnn`, from Holded) to each goods supplier every 3–5 weeks; the supplier invoices on delivery. Payment by transfer on the 10th and 25th, at 60 days (Zhongshan at 30). Services and two carriers are paid by direct debit.
- Each goods supplier has a **2026 price list** (January). Two sent a new list in the period (Ceràmica Bisbal +6% from 1 Sep, Menaje Ibérica +4.5% from 1 Oct). Two raised prices **without** a new list (§7).

## 5. Systems and what each one hands over

| Folder in `DATOS` | System | Used for | Main users | What is handed over | How customers are identified |
|---|---|---|---|---|---|
| `Tienda - PrestaShop` | PrestaShop 8 (B2B shop) | Orders, customers, catalogue | Pau, Carla | CSV exports with PrestaShop field names (`orders`, `order_detail`, `customer`, `address`, `product`, `order_history`, `order_state`), `;`-separated UTF-8; delivery slips (`Albaranes`) as PDF, one per shipped order | `id_customer`, company = trade name, 9-letter order `reference` |
| `Marketplace - Amazon` | Amazon Seller Central | Consumer orders | Laura, Txell | All Orders report (tab-separated .txt, monthly), Settlement reports (Flat File V2, tab-separated, one per settlement), returns report, and the invoices downloaded for buyers who asked for one | `amazon-order-id` (`40x-xxxxxxx-xxxxxxx`), SKU `GH-…`, ASIN |
| `Contabilidad - Holded` | Holded | Invoicing, purchases, accounting, taxes | Núria, Montserrat | Excel exports: sales invoices, purchase invoices, contacts, products, journal (Libro diario), purchase orders; modelo 303 for Q2 and Q3 as filed (PDF) | Holded contact name (legal name, sometimes in capitals) and NIF |
| `Facturacion - Verifactu` | Holded (Verifactu-compliant invoicing system) | Issued invoices and their records | Núria | One PDF per complete invoice and credit note (with QR); the monthly Verifactu registry export (XML records with chained hash) and the *Libro registro de facturas expedidas* (xlsx). Received invoices as each supplier sent them (PDF, Catalan or Spanish) | NIF of the buyer; simplified invoices have no buyer |
| `Transportistas` | Each carrier's customer portal | Labels, pickups, invoices | Marc | Labels (one PDF per carrier and day, one label per page), pickup manifests signed by the driver, monthly invoices (PDF) with the shipment detail (CSV/XLSX as each carrier provides it) | Tracking number and the order reference typed on the label |
| `Banco y TPV` | Banc Mediterrani d'Empreses (fictional) | Account and card terminal | Montserrat, Núria | Monthly statements in **Norma 43** (AEB cuaderno 43) and the monthly card-terminal settlements (PDF) with the operation detail (CSV); the card-terminal contract | Payer name as the bank shows it (often the shop owner), transfer concept typed by the shop |
| `Correo - Gmail` | Google Workspace | Orders by email, suppliers, administration, customer service | see below | Four mailboxes in Google Takeout format (`.mbox`): `pedidos@`, `administracion@`, `compras@`, `atencioncliente@` | Email domain and signature |

Not handed over: payroll and HR files (Elena Font's mailbox is not exported), the Seller Central buyer messages, the warehouse's internal stock system.

## 6. Who does what

1. **Selling.** Shops order on the web. The chains email their POs to `pedidos@`; Carla Riera (and Oriol Camps) type them into PrestaShop. Laura Serra runs the Amazon catalogue and ads.
2. **Shipping.** Marc Roca's team picks, packs and prints the labels in each carrier's portal. The driver signs the pickup manifest. PrestaShop moves to *Enviado* and the Holded connector issues the invoice.
3. **Amazon.** The shipment is confirmed in Seller Central with the tracking number; Holded imports the order and issues the simplified invoice. Refunds are made in Seller Central; Txell Grau then issues the `RS` credit note in Holded.
4. **Collections.** Card payments settle daily through the card terminal (D+1). Transfers arrive with whatever concept the shop types. Amazon deposits every 14 days. Núria Ferrer matches it all in Holded.
5. **Purchasing.** Xavier Bosch places purchase orders from Holded and checks supplier invoices against them; invoices arrive by email to `compras@`, in Catalan or Spanish.
6. **Accounting and taxes.** Núria books everything in Holded; Montserrat Vidal files the modelos 303, 111 and 115 every quarter and pays payroll (prepared by the external payroll advisor).

## 7. The story of the period (ground truth events)

| Date | Event |
|---|---|
| 1 Jun 2026 | Start of the generated period. Verifactu active since 2 Jan 2026. |
| 11 Jun | Ceràmica Bisbal announces (in Catalan) its new price list: +6% from 1 Sep. |
| 2 Jul | The bank notifies new card-terminal conditions (0.60% from 1 Sep); the signed contract says 0.40%. Nobody answers. |
| 13 Jul | A self-employed shop (C007) is moved to the wrong customer group in PrestaShop: from then on its invoices have no equivalence surcharge. |
| 1 Aug | Three shops stop ordering (C063, C098, C121). |
| 10 Aug | Three credit customers stop paying (C029, C039, C040). |
| Aug | Amazon orders cancelled after the label was printed: MesetaPack still bills those labels. |
| 24 Aug | Núria types by hand an invoice that the connector had already issued (order YGBONSSZT invoiced twice). |
| 1 Sep | Amazon parcels move from MesetaPack to Xpress Llevant. The card terminal starts charging 0.60%. |
| 3 Sep | Menaje Ibérica sends price list 2026-B: +4.5% from 1 Oct. |
| 14 Sep | Sergi reconnects the Amazon connector in Holded; 4 orders of 10–11 Sep get a second simplified invoice. |
| 15 Sep | Tèxtils Ribes del Ter raises its sheets and duvet covers by 8% with no new price list. |
| 1 Oct | Plàstics Montcada raises prices 4% with no new price list. Order XRKUMCWMX (1 Oct order, shipped 2 Oct) ships without an invoice. |
| 19 Oct – 13 Nov | Amazon refunds processed without a credit note while Txell is on leave. |
| 27 Nov | Black Friday. The Amazon settlement 27 Nov – 11 Dec is still open on 7 Dec. |
| 30 Nov | End of data. |

**Seeds for traps** (detailed in `trampas_*.md`): Amazon orders shipped but never paid; Amazon and web orders invoiced twice; refunds without credit note; a web order shipped and never invoiced; carrier invoices with voided labels, a duplicate line and another customer's parcels; supplier invoices with silent price increases, wrong VAT, wrong quantity, a price above the order and one invoice booked and paid twice; the card terminal's commission; equivalence surcharge charged to a company and missing for a self-employed shop; an invoice accepted with errors by the AEAT; credit customers that stop paying; shops with different names in every system.

## 8. Volumes to generate

| Item | Volume (truth) | Files in `DATOS` |
|---|---|---|
| Web orders (PrestaShop) | 925 orders, 896 shipped, 12 cancelled | 7 CSV exports + 896 delivery slips (PDF) |
| Amazon orders | 5,460 orders, 5,347 shipped | 6 monthly All Orders reports, 13 settlement reports, 6 returns reports, 70 simplified invoices downloaded for buyers |
| Issued invoices (Verifactu) | 900 F1, 5,351 F2, 26 F3, 16 R1, 144 R5 | 1,086 PDFs (F1, F3, R1, R5; simplified F2 only in the registry and Holded) + 6 monthly registry XML + 1 *Libro registro* |
| Received invoices | 83 goods (+1 resent duplicate), 48 services and packaging, 15 carrier invoices | 132 PDFs in `Recibidas` + 15 carrier invoices with their detail (30 files) |
| Purchase orders | 83 | in Holded export and as email attachments |
| Shipments | 6,243 picked up (+4 voided labels) | 310 daily label PDFs (6,247 labels), 310 manifests (125 TransVallès ones scanned) |
| Bank and card terminal | 797 bank movements, 388 card operations, 125 daily settlements | 6 Norma 43 files, 6 monthly terminal statements (PDF + CSV), 1 signed contract (scan) |
| Holded | — | 6 Excel exports + 2 modelo 303 |
| Gmail | 2,835 messages in 4 mailboxes (≈ 10% noise) | 4 `.mbox` (Google Takeout) |
| **Total** | | **2,904 files** (`verdad/documentos.csv` lists each one) |

## 9. What it tests in Talonic

- **Ingestion at volume.** Thousands of small, near-identical documents (delivery slips, invoices, labels) plus long tabular exports.
- **Cross-system matching without a shared key.** Amazon order id ↔ tracking number ↔ simplified invoice ↔ settlement line ↔ bank deposit. Web order reference ↔ invoice ↔ card-terminal operation or bank transfer concept.
- **Catalan and Spanish documents.** Supplier invoices in Catalan ("Base imposable", "Total a pagar", "Data de venciment") compared with purchase orders in Spanish.
- **Spanish tax detail.** Equivalence surcharge, simplified vs complete vs replacement invoices, Verifactu chain, modelo 303.
- **Permissions.** Marc (operations) must not see bank or finance data; Anna (own work only) sees only customer service mail; nobody but Elena sees payroll detail (only payroll totals appear in the bank and the journal).
- **Sample question.** "Which Amazon orders shipped but were never paid, or were invoiced twice?" Answer in `preguntas_y_respuestas.md`.

## 10. Open points

- Approved by Martin on 8 Dec 2026: simplified invoices for Amazon (5,351) exist in the Verifactu registry and in Holded's export, but only the ones downloaded for buyers are handed over as PDF; generating all of them would add 5,000 near-identical files. Easy to switch on if the volume test needs it.
- The modelo 303 for Q2 includes April and May, which are before the generated period: their totals are fixed aggregates in the truth (`verdad_10_garbi.py`, `PRE_Q2`).
- Amazon's own documents (fee invoices from Amazon EU) are not imitated; Amazon appears only as a system name and as the payer in the bank.
- The Verifactu registry needs the producer of the invoicing system (`SistemaInformatico`): it is named Holded with a fictional NIF (`B67081573`), not the real company's.
- The bank's card-terminal settlement of 30 Nov is credited on 1 Dec and is outside the bank data (ends 30 Nov).
