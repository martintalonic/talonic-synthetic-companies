# 07 · Medivalle Forniture Medicali S.r.l. — Ground truth (`verdad`)

> **Never uploaded to Talonic.** This folder is the answer key: what really happened in the company, from which every document in `DATOS` is generated and against which Talonic's answers are checked.
> Spec: `../ficha.md`. Org chart and personas: `../organigrama_y_personas.md`.

## How it is made

- Generator: `_COMUN/generadores/verdad_07_medivalle.py` (helpers in `comun.py`). Python 3, standard library only, fixed seed: running it again gives byte-identical files.
- Regenerate from the `EMPRESAS` folder: `python3 _COMUN/generadores/verdad_07_medivalle.py`, then `python3 _COMUN/generadores/datos_07_medivalle.py --clean` for `DATOS`.
- The period is a parameter (`PERIOD_START`, `PERIOD_END`): 1 Jun – 30 Nov 2026. Export date 7 Dec 2026.
- The simulation: customer orders (NSO for hospitals, email/phone for clinics) → goods receipts from the manufacturers sized on the next month's demand, each with its production lot → DDT with **FEFO** lot allocation (two passes: the second blocks the FSCA lots from 13/10 and the recalled lot from 09/11) → invoices (one per order for hospitals, deferred monthly `TD24` for clinics) → SdI notifications → collections. Purchases: one invoice per delivery for Italian manufacturers (SdI), a monthly PDF + `TD18` integration for EU manufacturers, monthly service invoices.
- `organigrama.csv` / `organigrama.json` come from `_COMUN/generar_organigramas.py`, not from this generator.

## Conventions

- CSV in UTF-8 with BOM, comma separator, dot as decimal mark, dates `YYYY-MM-DD`. Lists inside a cell are joined with `|`.
- Money in EUR, net of VAT unless the column says `totale` or `iva`. Prices under EUR 1 carry 4 decimals, as on the invoices.
- Codes: customers `P01–P09` (public) and `C01–C17` (private); suppliers `M01–M08` (manufacturers) and `S01–S09` (services); items `MV-…`; certificates `CRT-01…10`; tenders `G1–G8`; contracts `CT-…`. People use the org-chart IDs (`mv01`…).
- Invoice ids are `FT-<register>-<number>` (`FT-PA-269` = invoice 269/PA). DDT ids are `DDT-<number>`.

## Key answers

| Question | Answer |
|---|---|
| Sales Jun–Nov 2026 (net, invoices minus credit notes, excluding the SdI-rejected and the hospital-rejected invoice) | EUR 8,456,833.40: public bodies 5,790,511.16, private 2,721,956.22, minus credit notes. Stated revenue 2025 ≈ EUR 16.4 M (`empresa.json`) |
| Sample question: lots sold to hospitals with an expired or expiring CE/MDR certificate | `lotti_certificato_critico.csv` (one row per DDT line). **Expired**: Orthelia bone screws (CRT-03, expired 30/09/2026): 11 lots in 50 deliveries after 30/09 to P05, C01, C13, C15 (all hospitals); lots OR-2609-109 and OR-2609-371 were even received after expiry. **≤ 60 days**: Haverford staplers (CRT-08, 31/01/2027): 15 lots. **61–90 days**: Valtrebbia central catheters (CRT-01, 28/02/2027): 11 lots. Not in the answer: Arnoldi (MDD certificate formally expired 26/05/2024 but extended to 31/12/2028 by Reg. 2023/607), Nordhavn (old MDD certificate expired 15/08/2026, replaced by MDR CRT-10), Lindauer gloves (class I, no certificate needed) |
| FSCA not passed to a customer | FSCA-VT-2026-07 (13/10/2026, MV-CVC-0715 lots VT26D8997 and VT26F3330): received by C04, C05, C08, C09, P02; **C09 Villa Fiorita was not notified** because its invoice FT-FV-665 shows lot VT25K8345 while DDT 3183 shipped VT26D8997 (`fsca_clienti.csv`, `differenze_lotto_fattura_ddt.csv`) |
| SdI rejection and re-issue | 269/PA to Policlinico Felsineo sent 07/07/2026 with office code GWMW08 (right one GWMWM8): NS 00311; re-issued as 272/PA on 10/07/2026 |
| Invoiced price above the adjudicated price | G4 lot 1 (AUSL Pianura Estense, staplers and reloads): +3% from 01/09/2026, revision requested 18/06 and rejected by PEC 22/09. Over-billed EUR 11,430.00 (`differenze_prezzo_gara.csv`) |
| Supplier invoices that don't match the DDT / goods receipt | 5 lines in 4 invoices (`differenze_fatture_passive.csv`): Valtrebbia +500 cannulas, Arnoldi price +9% on 10 ml syringes, Orthelia two lines with a DDT never received, Steriltex 30 kits back-ordered and invoiced twice |
| Open receivables at 30/11/2026 | EUR 4,762,406.34 in `scadenzario_clienti_30_11.csv` (public bodies net of VAT); the recall credit notes (EUR 58,363.23) are still open as credits in TeamSystem and not yet offset |
| Recall | Kessler RICH-KW-2026-03 (09/11/2026) on MV-MED-SC10 lot KW2658453: 13 customers returned part of the stock, 13 credit notes (`resi_clienti.csv`) |

More totals in `_resumen.json`. Traps: `../trampas_*.md`. Questions: `../preguntas_y_respuestas.md`.

## Tables

| File | What it holds |
|---|---|
| `empresa.json` | Company identifiers (P.IVA, REA, banks with IBAN, PEC, mailboxes, people's emails), period |
| `clienti.csv` | 26 customers: TeamSystem code and name, nickname, public/private, type of facility and whether it is a hospital, P.IVA/C.F., SdI recipient code or IPA office code, PEC, split payment, payment terms, discount on the price list, delivery point |
| `fornitori.csv` | 17 suppliers: 8 manufacturers (country, language, invoicing channel) and 9 service providers |
| `organismi_notificati.csv` | 3 notified bodies (fictional) |
| `articoli.csv` | 50 items: manufacturer, REF, class, CND, register number (RDM), UDI-DI (GTIN-14), VAT rate, unit, pack, list and purchase price, shelf life, certificate in force at 7 Dec 2026 |
| `certificati.csv` | 10 certificates: number, notified body, regulation (MDR / MDD), items, issue, expiry, extension (Reg. 2023/607), status at 7 Dec 2026, superseded by |
| `dichiarazioni_conformita.csv` | 17 EU declarations of conformity; DOC-17 (Steriltex knee kit) is missing from the server |
| `lotti.csv` | Every lot: production date, expiry, first receipt, quantity received and sold, stock at 30/11, certificate, FSCA or recall, status |
| `gare.csv`, `gare_lotti.csv` | 8 tenders (6 awarded, 2 open) and their lots with CIG, base amount, outcome and adjudicated amount |
| `gare_documenti_richiesti.csv` | Documents required by the open tenders G7 and G8 and their status (ready / missing / in preparation) |
| `contratti_pa.csv`, `prezzi_contratto.csv` | 21 contracts with public bodies (tender lots and direct awards), each with its own CIG; adjudicated price per item and the price invoiced from 01/09/2026 |
| `ordini_clienti.csv`, `ordini_righe.csv` | Customer orders: channel (NSO, email, phone, sales agent), the customer's reference, contract and CIG |
| `ddt.csv`, `ddt_righe.csv` | Delivery notes with lot and expiry per line |
| `fatture_attive.csv`, `fatture_attive_righe.csv` | Issued invoices and credit notes: register, document type, recipient code, CIG, DDT, SdI file name, SdI outcome; `lotto_ddt` is set where the invoice shows another lot than the DDT |
| `sdi_notifiche.csv` | SdI receipts: RC, NS, MC, NE (EC01/EC02), DT |
| `fatture_attive_ante_periodo.csv` | Invoices issued before June 2026 that were still open at 31/05/2026 |
| `incassi.csv`, `incassi_applicazioni.csv` | Collections (hospital payment orders net of VAT for split payment, Ri.Ba., transfers) and the invoices they settle; one Ri.Ba. returned unpaid |
| `scadenzario_clienti_30_11.csv` | Open receivables at 30/11/2026 |
| `carichi.csv`, `carichi_righe.csv` | Goods receipts with the supplier's DDT and the lots received |
| `fatture_passive.csv`, `fatture_passive_righe.csv` | Supplier invoices: channel (`sdi_p7m`, `sdi_xml`, `pdf_ue`), the TD18 integration for EU purchases, courtesy PDF |
| `differenze_fatture_passive.csv` | Supplier invoice lines that don't match the goods received or the agreed price |
| `pagamenti_fornitori.csv` | Payments to suppliers (the four mismatching invoices are on hold) |
| `movimenti_magazzino.csv` | Stock movements: CAR receipt, SCA shipment (DDT), RES customer return, RFO return to supplier |
| `fsca.csv`, `fsca_clienti.csv` | The FSCA and the recall; every customer that received the lots, quantity, DDT, notified or not |
| `resi_clienti.csv` | Returns of the recalled lot and their credit notes |
| `lotti_certificato_critico.csv` | The sample question's answer, one row per DDT line |
| `differenze_lotto_fattura_ddt.csv` | Invoice lines whose lot differs from the DDT |
| `differenze_prezzo_gara.csv` | Invoice lines above the adjudicated price |
| `validita_residua_insufficiente.csv` | Deliveries under contracts requiring 2/3 residual shelf life that did not meet it |
| `costo_personale.csv` | Monthly payroll cost by department (HR only) |
| `hechos_correo.csv` | Facts that live only in email or PEC |
| `eventos.csv` | Timeline of the story |
| `_resumen.json` | Totals and answers, recomputed on every run |
