# 10 · Almacenes Garbí Distribución S.L. — Ground truth (`verdad`)

> **Never uploaded to Talonic.** This folder is the answer key: what really happened in the company, from which every document in `DATOS` is generated and against which Talonic's answers are checked.
> Spec: `../ficha.md`. Org chart and personas: `../organigrama_y_personas.md`.

## How it is made

- Generator: `_COMUN/generadores/verdad_10_garbi.py` (helpers in `comun.py`). Python 3, standard library only. Fixed seed: running it again gives byte-identical files.
- The period is a parameter (`P0`, `P1` at the top of the generator): 1 Jun – 30 Nov 2026. Export date 7 Dec 2026.
- Regenerate from the `EMPRESAS` folder: `python3 _COMUN/generadores/verdad_10_garbi.py`, then `python3 _COMUN/generadores/datos_10_garbi.py --clean` for `DATOS`.
- `organigrama.csv` / `organigrama.json` come from `_COMUN/generar_organigramas.py`, not from this generator.

## Conventions

- CSV in UTF-8 with BOM, comma separator, dot as decimal mark, dates `YYYY-MM-DD`. Lists inside a cell are joined with `|`.
- Money in EUR. `base` = taxable base (net), `vat` = 21% VAT, `re` = equivalence surcharge 5.2%, `total` = base + vat + re. Simplified invoices (`F2`, `R5`) are priced VAT included; their base is the total / 1.21 line by line.
- Codes: shops `C001`–`C150`, chains `K01`–`K03`, outlet buyer `C900`, Amazon consumers `AMAZON`, Amazon business buyers `AMZB-<order id>`. Suppliers `P01`–`P13` (goods and packaging), `S01`–`S07` (services), `T01`–`T03` (carriers). People use the org-chart IDs (`ga01`…); `personas_extra.csv` names five team members who appear in mail.
- `trap` / `trampa` columns carry the trap code explained in `../trampas_*.md`.

## Key answers

All recomputed on every run in `_resumen.json`.

| Question | Answer (key in `_resumen.json`) |
|---|---|
| Net sales Jun–Nov 2026 (invoices minus credit notes, F3 not counted twice) | `ventas_netas_periodo`: EUR 2,564,766.88 — B2B 2,441,391.86, Amazon 123,375.02 |
| Amazon orders shipped but never paid (sample question, part 1) | `amazon_enviados_sin_cobro`: 7 orders, auto-cancelled by Amazon because the shipment was never confirmed; each has a simplified invoice and a tracking number |
| Amazon orders invoiced twice (part 2) | `amazon_facturados_dos_veces`: 4 orders, two `FS` invoices each (connector re-sync on 14 Sep) |
| Amazon orders shipped and not yet paid, but legitimately | `amazon_pendientes_liquidacion_abierta`: 302, in the open settlement 27 Nov – 11 Dec |
| Amazon refunds without credit note | `amazon_reembolsos_sin_rectificativa`: 9 refunds, EUR 348.98 |
| Carrier invoices charging for shipments never sent or twice | `transportistas_cobros_indebidos`: MesetaPack August (4 voided labels), TransVallès October (one shipment twice), Xpress Llevant November (3 parcels of another customer) |
| Card-terminal commission above the contract (0.60% vs 0.40%, Sep–Nov) | `tpv_comision_cobrada_de_mas`: EUR 1,209.53 |
| Suppliers that raised prices | `subidas_precio.csv`: Ceràmica Bisbal +6% (announced), Menaje Ibérica +4.5% (announced), Tèxtils Ribes +8% on sheets and duvet covers (silent), Plàstics Montcada +4% (silent) |
| VAT returns | `iva` and `impuestos.csv`: 303 2T and 3T with every box used |

## Tables

| File | Rows | What it holds |
|---|---|---|
| `empresa.json` | — | Identifiers, bank account, card terminal, Verifactu system, period |
| `clientes.csv` | 154 | Shops, chains and the outlet buyer: trade name (PrestaShop), legal name and Holded name, NIF/NIE, autonomo or company, equivalence surcharge, payment method, PrestaShop and Holded ids, ledger account, who pays from a personal account |
| `amazon_compradores_empresa.csv` | 26 | Amazon business buyers who asked for a complete invoice (F3) |
| `productos.csv` | 88 | Catalogue: reference, EAN-13, names in Spanish and Catalan, supplier and supplier reference, 2026 cost, wholesale price, pack size, weight, Amazon SKU, ASIN and retail price |
| `proveedores.csv` | 23 | Suppliers: NIF, language of their documents, kind, payment terms and method, IBAN, Holded id |
| `tarifas_proveedores.csv` | 108 | Price lists Garbí holds: 2026 (January) and the two new lists sent in the period (`2026-B`) |
| `subidas_precio.csv` | 4 | Every price increase in the period, announced or not |
| `pedidos_b2b.csv` / `_lineas.csv` | 925 / 20,347 | PrestaShop orders: reference, customer, payment, every state change with its time, shipping, carrier, tracking, invoices |
| `pedidos_amazon.csv` | 5,460 | Amazon orders: items, prices (VAT included), status, ship date, carrier, tracking, settlement, invoices, refund |
| `facturas_emitidas.csv` / `_lineas.csv` | 6,437 / 27,702 | Every invoice issued (F1, F2, F3, R1, R5) with origin (connector or manual), amounts, Verifactu hash and previous record |
| `verifactu_registros.csv` | 6,437 | The Verifactu chain: generation timestamp, CuotaTotal, ImporteTotal, previous record and hash, AEAT status |
| `envios.csv` | 6,247 | Every label: carrier, tracking, order, pickup date, parcels, kg, destination, contract price and fuel surcharge, manifest; 4 voided labels (`picked_up = false`) |
| `facturas_transportistas.csv` / `_lineas.csv` | 15 / 6,251 | Monthly carrier invoices and their line per shipment, with the wrong lines marked |
| `pedidos_compra.csv` / `_lineas.csv` | 83 / 569 | Purchase orders from Holded |
| `facturas_recibidas.csv` / `_lineas.csv` | 83 / 569 | Goods invoices: supplier reference, description in the supplier's language, price invoiced vs price ordered, VAT rate |
| `facturas_servicios.csv` | 48 | Monthly service and packaging invoices (rent with IRPF withholding) |
| `saldos_iniciales.csv` | 78 | Receivables and payables open at 31 May 2026 and the May Amazon settlement |
| `amazon_liquidaciones.csv` / `_lineas.csv` | 13 / 19,469 | Settlements (14 days): deposit date and total; every line of the flat file |
| `tpv_operaciones.csv` / `tpv_liquidaciones.csv` | 388 / 125 | Card payments of web orders and the daily settlements (commission applied vs contract) |
| `cobros.csv` | 493 | Every collection from shops: payer as the bank shows it, concept typed, documents settled |
| `pagos.csv` | 136 | Payments to suppliers, carriers and refunds to shops |
| `banco_movimientos.csv` | 797 | The bank account (source of the Norma 43 files): common and own concept codes, references, running balance |
| `nominas_resumen.csv` | 6 | Payroll totals per month (sensitive) |
| `impuestos.csv` | 12 | Modelos 303, 111, 115, 202 and Social Security payments |
| `eventos.csv` | 47 | Timeline and traps |
| `hechos_correo.csv` | 8 | Facts that live only in email |
| `documentos.csv` | 2,904 | Every file in `DATOS`: system, type, the record it holds (invoice number, delivery slip, settlement id…) and its trap |
| `correos.csv` | 2,835 | Every email message: thread, date, from, to, cc, subject, attachments, mailboxes that hold it, type, reference, fact |
| `_resumen.json` | — | Totals and answers |

Traps: `../trampas_amazon_verifactu.md`, `../trampas_web_cobros_tpv.md`, `../trampas_proveedores_transportistas.md`. Questions: `../preguntas_y_respuestas.md` (all generated by `d10/trampas.py`).
