# 05 · Wisłotrans Logistyka Sp. z o.o. — Ground truth (`verdad`)

> **Never uploaded to Talonic.** This folder is the answer key: what really happened in the company, from which every document in `DATOS` is generated and against which Talonic's answers are checked.
> Spec: `../ficha.md`. Org chart and personas: `../organigrama_y_personas.md`. Traps: `../trampas_operaciones.md`, `../trampas_facturacion.md`. Questions: `../preguntas_y_respuestas.md`.

## How it is made

- Generator: `_COMUN/generadores/verdad_05_wislotrans.py` (helpers in `comun.py`). Python 3, standard library only. Fixed seed: running it again gives byte-identical files. The period is a parameter (`P_START`, `P_END`).
- Documents: `_COMUN/generadores/datos_05_wislotrans.py --clean` (package `d05/`, about 4 minutes; two runs give byte-identical files). The same run writes the document indexes `cmr_documentos.csv`, `serwer_documentos.csv` and `correos.csv` here, and the answer key in `_CONTROL` (`d05/control.py`).
- Samples: `datos_05_wislotrans.py --samples` writes one file of each type to `MUESTRAS/05`.
- `organigrama.csv` / `organigrama.json` come from `_COMUN/generar_organigramas.py`.

## Conventions

- CSV in UTF-8 with BOM, comma separator, dot as decimal mark, dates `YYYY-MM-DD`, times `YYYY-MM-DD HH:MM` (local Polish time). Lists inside a cell are joined with `|`. Booleans `true` / `false`.
- Money in the currency of the row (`currency`); `_pln` columns are converted at the NBP rate of the document. Amounts are net of VAT unless the column says `gross` or `vat`.
- Codes: clients `K01–K12` (contract) and `S01–S12` (spot); suppliers `P01–P06` (subcontracted carriers) and `D01–D13`; tractors `C001–C104`, trailers `N001–N118`, drivers `KIE-001…`; orders `ZL/26/MM/nnnn`, trips `KR-26MM-nnnn`; people use the org-chart IDs (`wt01`…).
- POD received (`pod_received`): ePOD on the delivery day. A CMR from an own truck comes back in the driver's envelope, together with the other CMRs of the trips he loaded in the same two weeks (up to 6 per envelope), so all of them share the day the envelope is handed in, which is the date written on its cover sheet in `Escaneos - CMR POD/Koperty kierowców`. Clients invoiced per order get their invoice 0–2 business days after `pod_received`.
- Subcontracted trips: the carrier's office e-mails a photo or scan of the signed CMR to `spedycja@` (one message per order, category `pod_podwykonawca` in `correos.csv`); that day is `pod_received`, so billing invoices on the photo. The original comes later by post with the carrier's invoice (one envelope per trip for carriers that invoice per order, one per month for the others) and is scanned the day it arrives into `Escaneos - CMR POD/Podwykonawcy`: `cmr_orig_received`. For own trucks `cmr_orig_received` = `pod_received`. Originals not in the office by 7 Dec have no scan yet.
- Clients that pay against the original CMR (K09 Maison Delacroix, K12 Lombarda Arredi): `docs_received` is 6–11 business days after the invoice and, when the trip was subcontracted, at least 5–8 business days after `cmr_orig_received` (the original has to reach Wisłotrans before it can be sent on); `due` = `docs_received` + payment days. Carrier invoices for trips: `due` = `cmr_orig_received` + 45 days, as the transport order (PZ) says.
- Period: 1 Jun – 30 Nov 2026. Export (and "today"): 7 Dec 2026. Invoices issued 1–7 Dec for November services are included (they are in KSeF on the export date); Optima is booked up to November.

## Tables

| Table | One row per | Key columns |
|---|---|---|
| `empresa.json` | — | NIP, REGON, KRS, bank accounts, systems |
| `klienci.csv` | client | `code`, `tms_code` (TMS), `optima_akronim` (Optima), `ksef_name`, `vat_id`, `invoicing` (half_month, month, order), `term_basis` (invoice / documents), `pay_days` |
| `lokalizacje.csv` | loading or unloading site | `id`, name, address, coordinates |
| `relacje.csv` | lane of a client | `lane_id`, origin, destination, `km`, `currency`, `price_2025`, `price_2026`, `intl` |
| `cenniki.csv` | rate card version | `valid_from`, `valid_to`, `fuel_base`, `fuel_share`, `free_hours`, waiting and extra-stop rates |
| `umowy.csv` | contract or addendum | framework contracts, rate-card addenda (*aneks*), the storage contract |
| `indeks_paliwowy.csv` | month | average wholesale diesel price used by the fuel surcharge |
| `kursy_nbp.csv` | business day | NBP table A number and EUR rate (fictional, coherent) |
| `pojazdy.csv`, `naczepy.csv`, `kierowcy.csv` | tractor / trailer / driver | plates, VIN, lessor, inspection; drivers' licence, card, qualification, medical (personal data) |
| `dostawcy.csv` | supplier | NIP, IBAN, invoicing |
| `zlecenia.csv` | order | lane, slots (`load_slot`, `unload_slot`), real times (`load_arrive`, …), minutes on site, `kurs`, `vehicle` (real) and `tms_vehicle` (as keyed), POD (`pod_type` CMR/ePOD, `cmr_status`, `epod_status`, `pod_received`, `cmr_orig_received`), CMR pallets/weight and remarks, `freight_due` vs `freight_billed`, `fuel_pct_due` vs `fuel_pct_billed`, `invoiced`, `revenue_pln` |
| `kursy.csv` | trip | orders, own or subcontracted, tractor/trailer/driver, km loaded and empty, `fuel_l`, `fuel_pln`, `toll_pln`, `sub_cost_pln` |
| `postoje_gps.csv` | GPS stop | vehicle, start, end, minutes, kind (loading, unloading, pause, daily rest, fuel), place, country, `kurs` (truth only: the GPS export has no trip) |
| `doplaty.csv` | surcharge due | waiting (`excess_min` over the 2 free hours, full `hours`) and extra stops; `charged` says whether dispatch entered it |
| `faktury_sprzedazy.csv` / `_pozycje.csv` | sales invoice / line | number, KSeF number and session, currency, NBP table and rate, net/VAT/gross (and in PLN), due date, `docs_received`, orders; `in_optima`, `dup_of`, `corrects` |
| `sesje_ksef.csv` | KSeF sending session | one UPO per session |
| `wplaty.csv` | payment received | client, date, amount, invoice, note (deductions) |
| `saldo_otwarcia_naleznosci.csv` | open receivable at 31 May 2026 | invoice, due, paid on |
| `faktury_zakupu.csv` / `_pozycje.csv` | purchase invoice / line | supplier, KSeF number, lines (fuel, tolls with the EUR amount, leasing per vehicle, subcontracted trips with `kurs`) |
| `platnosci_dostawcy.csv` | payment to a supplier | |
| `paliwo_transakcje.csv` | fuel card transaction | card, plate, station, country, litres, prices, `flag` (T14) |
| `oplaty_drogowe.csv` | toll row | date, vehicle, country, system, km, amount, `kurs` |
| `reklamacje.csv` | claim | order, kind, amount, status, settlement, credit note |
| `magazyn_k06.csv` | month | Electra-Dom storage: average pallets, in, out |
| `trampas.csv` | trap | `T01…T19` with the records involved |
| `eventos.csv` | event | the story of the period |
| `cmr_documentos.csv` | scanned file / photo | file in `DATOS`, kind (envelope, batch, subcontractor, photo), orders on it, date, pages |
| `serwer_documentos.csv` | file-server document | contracts, addenda, rate cards, claim files |
| `correos.csv` | e-mail | mailboxes, date, sender, recipients, subject, category, records referred to, attachments |

## Key answers

Exact lists and amounts are in `../preguntas_y_respuestas.md` (recomputed by `d05/control.py`). Headline figures (`_resumen.json`):

| | |
|---|---|
| Orders / completed / international | 5,416 / 5,391 / 2,156 |
| Trips | 5,185: 4,857 own trucks, 328 subcontracted |
| Sales Jun–Nov (KSeF, net) | PLN 19,144,742.50 = PLN 6,249,398.15 + EUR 3,055,102.65 (at each invoice's NBP rate); 452 invoices + 3 credit notes in 117 sessions |
| Purchases | 221 invoices in KSeF |
| Diesel bought by card | 1,072,601 litres; own trucks drove 3,937,564 km (37.5% empty) |
| Claims | 25 |
| Sample question (TMS trips without signed CMR or KSeF invoice) | 16 orders with a real problem (T01, T02, T01B, T03) plus documents still on their way at the export date (P01) |
