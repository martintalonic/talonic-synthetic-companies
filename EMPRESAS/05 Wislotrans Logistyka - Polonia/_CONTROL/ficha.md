# 05 · Wisłotrans Logistyka Sp. z o.o. — Company profile (ficha)

> Fictional company for Talonic's synthetic test bench. Batch 1, light scope (Jun – Nov 2026).
> This file lives in `_CONTROL` and is **never uploaded to Talonic**. It is the spec that the ground truth (`_CONTROL/verdad`) and everything in `DATOS` are generated from.
> Owner: Martin · Version 1.1 · 8 Dec 2026 · figures match the generated truth in `verdad/` (`_resumen.json`)
> Org chart and onboarding personas: `_CONTROL/organigrama_y_personas.md`

## 1. At a glance

| | |
|---|---|
| Legal name | Wisłotrans Logistyka Sp. z o.o. |
| Tax IDs | NIP, REGON and KRS in `verdad/empresa.json` (fictional, valid check digits); EU VAT `PL` + NIP |
| Address | ul. Starołęcka 214, 61-361 Poznań. Depot and yard: ul. Rolna 9, 62-080 Tarnowo Podgórne |
| Founded | 1998 by Krzysztof Nowak and his father; Krzysztof is *Prezes Zarządu*, Paweł Zieliński (COO) is the second board member |
| Sector | Road haulage: full and part loads (FTL/LTL) inside Poland and to the EU, plus a depot (storage for one client) |
| Employees | 300: 212 drivers, 29 workshop and fleet staff, 19 warehouse, 13 dispatch, 40 office (13 named in the org chart) |
| Fleet | 104 tractors (MAN, Scania, DAF, Volvo, Mercedes; 69 leased, 35 owned) and 118 semi-trailers (16 reefers for dairy); EURO 6 |
| Revenue | 2025 ≈ PLN 37 million (not in the data). Jun – Nov 2026: **PLN 19.14 million net** (KSeF), of which 63% invoiced in EUR |
| Currency | PLN; international trips and foreign clients billed in EUR (NBP table A rate of the business day before the invoice) |
| Fiscal year | Calendar year |
| Language | Polish. German client writes German, Dutch / French / Italian clients write English. CMR forms trilingual (PL/DE/EN) |
| Formats | Dates `dd.mm.rrrr` · numbers `1 234 567,89` · NIP `779-…` · IBAN `PL..` · KSeF numbers `NIP-RRRRMMDD-XXXXXXXXXXXX-CC` |
| Data period | 1 Jun – 30 Nov 2026 (6 months). Export done on 7 Dec 2026 (KSeF and mail include 1–7 Dec) |

## 2. What the company does

- **International FTL (≈ 63% of revenue, 2,156 orders).** Furniture, kitchen components, auto parts, appliances and tiles from Wielkopolska to Germany, the Netherlands, Belgium, France, Italy, Czechia, Slovakia and Austria, with return loads from Herford, Venlo, Ostrava and Lissone. Paper **CMR** travels with the truck and comes back with the driver.
- **Domestic FTL/LTL (≈ 34%, 3,260 orders).** Dairy in reefers (2–6 °C), drinks, appliances, packaging and furniture between Wielkopolska and the big Polish distribution hubs (Stryków, Błonie, Bielany Wrocławskie, Gdańsk, Sosnowiec). Proof of delivery is an **ePOD** in the TMS driver app (signature on the phone + photo of the delivery note).
- **Storage (≈ 3%).** Electra-Dom stores 1,450–1,980 pallets in the Tarnowo Podgórne depot: PLN 28.00 per pallet per month plus PLN 8.50 per pallet in and out.
- **Subcontracting.** About 6% of trips go to six small carriers (peak days, lanes without a return load). They invoice per order or monthly.
- **Pricing.** Each contract client has a rate card (*cennik*) per year: a price per lane (origin → destination) plus:
  - **Fuel surcharge** = (diesel index of the **previous month** − base) / base × fuel share, rounded to 0.1%; index = average wholesale diesel price, PLN/l net (`verdad/indeks_paliwowy.csv`). Base 5.50 (5.60 for foreign clients), share 30% (32% dairy, 28% Baltic Bridge). Lombarda Arredi has no fuel clause.
  - **Waiting time** (*postój*): 2 hours free at each loading and unloading point, then PLN 90 or EUR 40 per **full** hour.
  - **Extra unloading point**: PLN 150 or EUR 50.
- **VAT.** Domestic 23% (PLN, or EUR for Baltic Bridge); international transport for Polish clients 0% (art. 83 ust. 1 pkt 23); services to EU clients "np" with reverse charge (art. 28b).

## 3. Customers (24)

| Code | Client | Where | Lanes | Currency / invoicing | Terms | Notes for the story |
|---|---|---|---|---|---|---|
| K01 | Meble Warta S.A. | Września | PL + DE, NL, FR | PLN and EUR, twice a month | 45 days | Largest client (18.5%). 2026 cennik from 1 Jan. Claim for a missing pallet (CMR) → credit note |
| K02 | Hausmann Küchen GmbH | Herford, DE | PL ↔ Herford | EUR, monthly, reverse charge | 30 days | Writes German. Deducts a delay penalty with a *Belastungsanzeige* |
| K03 | Mleczarnia Złoty Kłos Sp. z o.o. | Koło | Domestic reefer (+ Praha) | PLN, twice a month | 30 days | Dairy, 2–6 °C. Most orders, lowest price per order |
| K04 | Detalix Automotive Sp. z o.o. | Swarzędz | → DE, CZ, SK; Ostrava → PL | EUR 0%, twice a month | 60 days | **Renamed** Detalix Automotive Poland Sp. z o.o. on 1 Sep 2026 (same NIP); TMS keeps the old name |
| K05 | Van der Meulen Distributie B.V. | Venlo, NL | PL ↔ Venlo | EUR, monthly, reverse charge | 30 days | English. "VDM VENLO" in the TMS |
| K06 | Electra-Dom Sp. z o.o. | Wronki | Domestic + DE, CZ, AT; storage | PLN and EUR, twice a month | 45 days | Storage contract. October fuel surcharge with the wrong index; one duplicate invoice |
| K07 | Napoje Jantar Sp. z o.o. | Grodzisk Wlkp. | Domestic | PLN, twice a month | 30 days | Aneks nr 2: 2026 cennik from 1 Jul 2026, but the TMS kept 2025 prices until 1 Sep |
| K08 | Ceramika Bystrzyca S.A. | Opoczno | Domestic + CZ, DE | PLN and EUR, monthly | 60 days | Slow payer |
| K09 | Maison Delacroix Distribution SAS | Saint-Priest, FR | PL → FR | EUR per order, reverse charge | 45 days **from receipt of the CMR** | English |
| K10 | Baltic Bridge Spedycja Sp. z o.o. | Gdynia | Gdynia port → PL, DE, CZ | **EUR also for domestic legs** (23% VAT in PLN at the NBP rate), twice a month | 30 days | A forwarder, not a shipper |
| K11 | Kartonex Sp. z o.o. | Luboń | Domestic, short | PLN, twice a month | 21 days | Pays ≈ 4 weeks late |
| K12 | Lombarda Arredi S.r.l. | Lissone, IT | PL ↔ IT | EUR per order, reverse charge | 60 days from receipt of the CMR | English. No fuel clause |
| S01–S12 | Spot clients (freight exchange, phone, e-mail) | PL, one DE | Various | Per order | 14–30 days | No contract and no cennik: price agreed by phone or e-mail |

## 4. Suppliers (19)

- **Fuel cards (D01 PaliwoNet).** 104 cards, one per tractor; invoice twice a month: Polish fills at 23%, foreign fills "np" converted at the NBP rate. Transactions file per month.
- **Tolls (D02 EuroMyto Serwis).** Foreign tolls (Toll Collect, Vrachtwagenheffing from Jul 2026, Viapass, Télépéage, Telepass, MYTO CZ, eMýto, GO-Maut) re-invoiced monthly with a fee. Polish e-TOLL is prepaid and appears only in the toll report.
- **Leasing (D03, D04).** Monthly instalments per tractor (69 leased).
- **Workshop and tyres (D05, D06).** 4–7 repair invoices and 1–3 tyre invoices a month.
- **Subcontracted carriers (P01–P06).** Three invoice per order, three monthly.
- **Running costs.** Telematics (D07 Lokator GPS), TMS subscription (D08 KursPlan), mobile phones (D09), electricity (D10), security (D11), truck wash (D12), IT and Optima support (D13).
- Not handed over: payroll, insurance policies, bank statements.

## 5. Systems and what each one hands over

| Folder in `DATOS` | System | Used for | Main users | What is handed over | How clients and trips are identified |
|---|---|---|---|---|---|
| `TMS - KursPlan` | KursPlan TMS (SaaS) | Orders, trip planning, surcharges, ePOD | Dispatch (Tomasz, Kamil), billing | CSV exports (`;`, UTF-8): zlecenia, kursy, pojazdy, naczepy, kierowcy, dopłaty, klienci | TMS client code (`MEBWAR`, `VDM VENLO`), order `ZL/26/06/0001`, trip `KR-2606-0001`, plates |
| `ERP - Comarch Optima` | Comarch ERP Optima | Accounting, VAT registers, receivables | Marta (chief accountant), Ewa | Excel exports: Rejestr VAT sprzedaży / zakupów per month, Kontrahenci, Dziennik księgowań, Rozrachunki at 30.11.2026 | Optima *akronim* (`MEBLE WARTA`, `ELEKTRA-DOM`), account 201-xxx, NIP |
| `Facturacion - KSeF` | KSeF (national e-invoicing) | Every sales and purchase invoice | Ewa's team | FA(3) XML per invoice (sales, corrections, purchases) and the UPO of each sending session | NIP, name as in the client's registration, KSeF number; orders only in line texts |
| `Escaneos - CMR POD` | Office scanner and drivers' phones | Proof of delivery for international trips | Billing, drivers | One scanned PDF per driver envelope (all CMRs handed in together), one per subcontractor envelope (originals posted with its invoice), and phone photos (JPG) sent from abroad | Handwritten and stamped: CMR number, plates, consignee; sometimes the order number |
| `GPS - Lokator` | Lokator GPS telematics | Positions, stops, waiting | Dispatch, fleet | Monthly CSV of stops (start, end, minutes, place, coordinates, type) and daily mileage per vehicle | Plate only: no order or trip number |
| `Combustible y peajes` | PaliwoNet fuel cards, EuroMyto / e-TOLL | Fuel and tolls per vehicle | Fleet, accounting | Monthly CSV of card transactions; monthly toll report per vehicle, day and country | Plate and card number |
| `Correo - Outlook` | Microsoft 365 | Orders, POD, invoices, disputes, management | `spedycja@`, `rozliczenia@`, `k.nowak@` | One `.eml` per message in each mailbox (Outlook export) | Signatures, domains, order numbers in subjects |
| `Archivos - Serwer plików` | Windows file server | Contracts, rate cards, claims | Sales, claims, management | `Umowy` (framework contracts and addenda, PDF/DOCX), `Cenniki` (rate card per client and year, XLSX), `Reklamacje` (claim files and register) | Client name as typed by whoever saved it |

## 6. Who does what

1. **Selling.** Michał Dąbrowski negotiates the framework contract and the yearly rate card (an *aneks* per year). Spot loads are agreed by phone or e-mail by dispatch.
2. **Orders.** Clients send orders by e-mail or EDI-like PDFs to `spedycja@`; Kamil Lewandowski and the dispatch team key them into the TMS (`ZL/…`) and plan the trip (`KR-…`) with tractor, trailer and driver. Tomasz Wójcik approves subcontracting.
3. **Delivery.** Drivers get a signed CMR (international) or an ePOD (domestic). Waiting time and extra stops are reported by the driver in the app; dispatch adds the surcharge in the TMS (*dopłaty*).
4. **Billing.** Ewa Szymańska's team invoices from the TMS: collective invoices twice a month or monthly for most contract clients, per order for Maison Delacroix, Lombarda and spot clients (when the CMR is back). Invoices are sent to KSeF in a batch session every evening; the PDF visualisation goes to the client by e-mail.
5. **Accounting.** Marta Kowalczyk's team books KSeF invoices into Optima, matches bank payments (*rozrachunki*), books purchases.
6. **Claims.** Joanna Kozłowska opens a claim (*reklamacja*) from the CMR remarks or the client's letter; settles by credit note, the client's debit note, or the carrier's liability insurer (OCP).

## 7. The story of the period (ground truth events)

| Date | Event |
|---|---|
| 1 Jan – 1 Mar 2026 | 2026 rate cards in force (Van der Meulen from 1 Feb, Kartonex from 1 Mar) |
| 1 Feb 2026 | KSeF mandatory for large taxpayers: all Wisłotrans invoices go through KSeF |
| 10 Jun 2026 | Napoje Jantar signs aneks nr 2: 2026 prices from 1 Jul. The TMS is updated only on 1 Sep |
| 1 Jul 2026 | The Netherlands start their truck toll: new toll lines on Venlo trips |
| 14 Aug 2026 | A driver's medical certificate expires; he keeps driving |
| 1 Sep 2026 | Detalix Automotive becomes Detalix Automotive Poland Sp. z o.o. (same NIP) |
| 10 Sep 2026 | Electra-Dom asks for a separate invoice for one order; it is also in the collective invoice |
| 12 Sep 2026 | Technical inspection of tractor C047 expires; it keeps running until October |
| Oct 2026 | Electra-Dom October surcharges computed with the August diesel index |
| Jun – Nov 2026 | 25 claims: damages, shortages, delays, one temperature claim |
| 30 Nov 2026 | End of data |

**Seeds for traps** (detailed in `trampas_*.md`, step 5; list in `verdad/trampas.csv`): international trips with no CMR scan or with an unsigned CMR, trips with POD but never invoiced, waiting > 2 h over the free time not charged, extra stops not charged, wrong fuel index month, 2025 prices after the new rate card, a duplicate invoice, a credit note not booked in Optima, pallets on the CMR different from the order → claim, a client's debit note deducted from a payment, VAT on a EUR invoice converted at the wrong NBP date, a subcontractor invoicing a trip our own truck made, a fuel card used in Poland while the truck is abroad, an expired inspection and an expired medical certificate, a TMS plate different from the CMR and GPS, the same client under different names, a spot price agreed by e-mail that differs from the invoice.

## 8. Volumes to generate

Status at 8 Dec 2026: generated with `datos_05_wislotrans.py --clean` (≈ 4 minutes, deterministic). Files in `DATOS`: **2,308** (298 MB).

| Item | Volume (truth) | Files in `DATOS` |
|---|---|---|
| Orders (*zlecenia*), trips (*kursy*), surcharges, fleet, drivers, clients | 5,416 orders (2,156 international), 5,185 trips (328 subcontracted) | 7 TMS CSV |
| GPS stops and daily mileage | 18,329 stops | 12 CSV (Windows-1250) |
| Fuel card transactions, tolls | 1,446 transactions (2 more on 1 Dec, outside the monthly exports), 13,706 toll rows | 12 CSV |
| Comarch Optima | VAT registers, contractors, journal, open items | 20 XLSX |
| Sales invoices | 452 invoices + 3 credit notes, 117 KSeF sessions | 455 FA(3) XML + 117 UPO |
| Purchase invoices | 221 | 221 FA(3) XML |
| CMR | 2,156 international orders; 3,194 scanned pages | 468 PDF of driver envelopes (one envelope, or the day's pile), 53 subcontractor PDF (originals posted with the carrier's invoice), 93 phone photos |
| Outlook | 714 messages (222 of them subcontractors' CMR photos and scans) | 716 .eml (`spedycja@` 595, `rozliczenia@` 97, `k.nowak@` 24) |
| File server | 13 contracts, 24 addenda, 24 rate cards, 6 subcontractor agreements, 25 claims | 134 PDF/DOCX/XLSX |
| **Total** | | **2,308 files** |

## 9. What it tests in Talonic

- **Volume and paper.** Thousands of trips in CSV against handwritten, skewed scans: matching a CMR (plate, CMR number, consignee, date) to a TMS trip with no shared ID.
- **Sample question (Persona A).** "Which TMS trips have no signed CMR or were not invoiced in KSeF?" Exact answer in `preguntas_y_respuestas.md`.
- **Waiting time from GPS (Persona B).** GPS stops (plate + place + minutes) against the TMS surcharges.
- **Margin per customer after fuel and tolls (Persona C).** Revenue from KSeF/Optima, fuel from card transactions, tolls from the toll report, allocated to trips through plate and date.
- **No CRM.** Client knowledge lives in the TMS, Optima, contracts and mail; each system names clients differently.
- **Permissions.** Drivers' personal data (phone, licence, medical) is in the TMS driver export: billing (Persona A) must not see it.

## 10. Open points

- **Volume.** 2,308 files, above the 1,200–1,800 in the brief, because every international trip has a CMR and every invoice is an XML with its UPO. Already reduced by scanning CMRs per driver envelope or per day (3,194 pages in 521 PDFs). If ingestion cost is a concern, a lighter run can keep only Sep – Nov 2026 (the period is a parameter).
- **Optima journal.** The exported journal holds sales, purchases and bank entries only (payroll, insurance and fixed assets are not handed over).
- **Bad payers.** Two spot clients (Papiernia Noteć, Plastimet) stop paying in August; Kartonex pays about four weeks late.
- **Empty running.** Own trucks drive 37.5% of their km empty (positioning and returns from abroad); kept as is because it matters for the CEO's margin question.
- **Domestic POD.** Domestic deliveries use the TMS ePOD (status and timestamp in the export), not paper, so they have no scan.
- **Subcontracted POD.** The carrier e-mails a photo or scan of the signed CMR after unloading; dispatch marks the POD in the TMS and billing invoices on it. The original comes later by post with the carrier's invoice (monthly carriers: early the next month). Maison Delacroix and Lombarda Arredi pay only against the original CMR, so their subcontracted trips are collected later, and Wisłotrans pays carriers 45 days after receiving invoice and original.
- **KSeF UPO.** One UPO per sending session (all invoices of the evening), as KSeF issues it.
- **GPS time zone.** Local Polish time in all exports (stated in the header), to keep matching to the TMS fair.
