# 10 · Almacenes Garbí Distribución S.L. — onboarding test

> Fictional company built to test Talonic. Profile and sources: [company README](../EMPRESAS/10%20Almacenes%20Garbi%20Distribucion%20-%20Espana/README.md). Test questions as JSON: [`test-cases/10.json`](test-cases/10.json).

## 1. Sign up as the company

| | |
|---|---|
| Company name in Talonic | **Almacenes Garbí Distribución S.L.** |
| Industry · location | Online homeware wholesaler · Sabadell, Spain |
| Employees · currency | 50 · EUR |
| Documents written in | Spanish, Catalan |
| Data period · "today" | Jun – Nov 2026 · 2026-12-07 |
| Office tools (fictional) | Google Workspace |

Create a new Talonic workspace with the company name, signed up as one of these people. They are fictional, so use an email you control, such as a `+` alias of your own (`you+almacenes@yourcompany.com`). Their org chart: [`organigrama_y_personas.md`](../EMPRESAS/10%20Almacenes%20Garbi%20Distribucion%20-%20Espana/_CONTROL/organigrama_y_personas.md).

| | Person | Access | Connects first | First question (the wow moment) | Must not see |
|---|---|---|---|---|---|
| A | **Núria Ferrer**, Accountant | Finance | Amazon, Holded, Verifactu, Bank & card terminal | “Which Amazon orders shipped but were never paid, or were invoiced twice in Verifactu?” | HR files. |
| B | **Marc Roca**, Warehouse & logistics lead | Operations | Carriers, PrestaShop | “Which carrier invoices charge for shipments we never sent, or charge twice?” | Finance, bank and HR. |
| C | **Xavier Bosch**, Purchasing | Operations | Gmail, Verifactu, Holded | “Which suppliers raised prices this year compared with their last price list?” | Customer data and HR. |

## 2. Connect the sources

Nothing real stands behind these systems, so [`connect.py`](scripts/connect.py) stands in for the connectors: each folder of the export becomes a Talonic source with the same name, and its files are uploaded into it. The *real customer* column says which connector the company would use if it existed.

| Source (folder of the export) | System | Real customer | Documents | Pages ≈ | Full ingest ≈ |
|---|---|---|---:|---:|---:|
| [Banco y TPV](../EMPRESAS/10%20Almacenes%20Garbi%20Distribucion%20-%20Espana/DATOS/Banco%20y%20TPV) | Banc Mediterrani d'Empreses (fictional) | Upload | 19 | 89 | €8.90 |
| [Contabilidad - Holded](../EMPRESAS/10%20Almacenes%20Garbi%20Distribucion%20-%20Espana/DATOS/Contabilidad%20-%20Holded) | Holded | Upload | 8 | 1,059 | €106 |
| [Correo - Gmail](../EMPRESAS/10%20Almacenes%20Garbi%20Distribucion%20-%20Espana/DATOS/Correo%20-%20Gmail) | Google Workspace | Gmail | 2,749 | 4,548 | €455 |
| [Facturacion - Verifactu](../EMPRESAS/10%20Almacenes%20Garbi%20Distribucion%20-%20Espana/DATOS/Facturacion%20-%20Verifactu) | Holded (Verifactu-compliant invoicing system) | Upload | 1,225 | 6,667 | €667 |
| [Marketplace - Amazon](../EMPRESAS/10%20Almacenes%20Garbi%20Distribucion%20-%20Espana/DATOS/Marketplace%20-%20Amazon) | Amazon Seller Central | Upload | 95 | 1,707 | €171 |
| [Tienda - PrestaShop](../EMPRESAS/10%20Almacenes%20Garbi%20Distribucion%20-%20Espana/DATOS/Tienda%20-%20PrestaShop) | PrestaShop 8 (B2B shop) | Upload | 903 | 3,137 | €314 |
| [Transportistas](../EMPRESAS/10%20Almacenes%20Garbi%20Distribucion%20-%20Espana/DATOS/Transportistas) | Each carrier's customer portal | Upload | 650 | 6,876 | €688 |
| **All** | | | **5,649** | **24,083** | **€2,408** |

Notes:

- **Banco y TPV**: 6 files (.vtt, .ofx, .n43, .se) go in as text.
- **Big table**: `Facturas de venta 2026-06 a 2026-11.xlsx` in Contabilidad - Holded has 6,438 rows (≈ 302 pages, €30).
- **Big table**: `Libro diario 2026-06 a 2026-11.xlsx` in Contabilidad - Holded has 22,202 rows (≈ 700 pages, €70).
- **Correo - Gmail**: 2,749 messages from 4 mailboxes (administracion@almacenesgarbi.com, atencioncliente@almacenesgarbi.com, compras@almacenesgarbi.com, pedidos@almacenesgarbi.com); 2,749 messages come out of Google Takeout .mbox files as .eml; 86 copies of a message already sent are left out.
- **Big table**: `Registro de facturacion/Libro registro facturas expedidas 2026 (junio-noviembre).xlsx` in Facturacion - Verifactu has 6,438 rows (≈ 388 pages, €39).
- **Big table**: `Exportaciones/ps_order_detail_2026-12-07.csv` in Tienda - PrestaShop has 20,347 rows (≈ 1,866 pages, €187).

From the repository root. For now these only show the plan and the cost: nothing is uploaded until the team agrees, and then `--upload` sends it (see the [guide](README.md)).

```bash
python3 onboarding/scripts/connect.py --company 10 --list
python3 onboarding/scripts/connect.py --company 10 --cheapest
```

## 3. Start small

Ingesting everything costs about **€2,408** at real-time rates (€1,204 in batch), by the estimate in the guide. Start with the cheapest questions (`--cheapest`). Permission questions are left out here and in `--first`: they only count when asked logged in as that person (see the guide).

| Question | Needs | Pages ≈ | Cost ≈ |
|---|---|---:|---:|
| [Q18](#q18) · Sample question | Banco y TPV | 89 | €8.90 |
| [Q09](#q09) · Sample question | Contabilidad - Holded | 1,059 | €106 |
| [Q14](#q14) · Sample question | Contabilidad - Holded | 1,059 | €106 |

Then the questions each persona asks first, their wow moment (`--first`):

| Question | Needs | Pages ≈ | Cost ≈ |
|---|---|---:|---:|
| [Q01](#q01) · Sample question | Facturacion - Verifactu, Marketplace - Amazon, Transportistas | 15,250 | €1,525 |
| [Q03](#q03) · Persona B — Marc Roca | Marketplace - Amazon, Tienda - PrestaShop, Transportistas | 11,720 | €1,172 |
| [Q04](#q04) · Persona C — Xavier Bosch | Contabilidad - Holded, Correo - Gmail, Facturacion - Verifactu | 12,274 | €1,227 |

Cheaper still: `--batch` halves the price (results within 48 hours), `--since 2026-11-01` sends mail from that day on only, and `--question Q07` connects just what one question needs.

## 4. Ask the agent

> The key states no 'today' date; open items are given as at 30/11/2026 (data cover June–November 2026). Amounts are in euros and keep the key's Spanish number format (dot for thousands, comma for decimals, e.g. 2.564.766,88 €).

Ask in English or in the company's language. A pass needs the same figures, documents and names as the expected answer.

### Q01

*Cross-system check (dashboard question)*

**Question.** Which Amazon orders were shipped but never paid, or were invoiced twice?

**Expected answer.** Not paid (7, 261,44 €): 402-9178618-2562195, 407-6312219-6715011, 407-1209722-4131310, 406-3018489-7993106, 402-2150792-7289039, 407-4819915-1673380, 402-8775978-8479826. Invoiced twice (4): 406-6072890-6620839 (FS2026-07929 and FS2026-07943); 404-6760184-2656669 (FS2026-07933 and FS2026-07942); 406-6088287-3368500 (FS2026-07939 and FS2026-07944); 402-2490358-8164909 (FS2026-07938 and FS2026-07941). In addition, 302 orders shipped from 27 to 30/11 are waiting for the settlement that is still open: they are not unpaid.

**Where it is.** Marketplace - Amazon: Informes de pedidos (order reports, status Cancelled); Transportistas: carrier manifests (Manifiestos) and carrier invoices; Marketplace - Amazon: Liquidaciones (settlements); Facturacion - Verifactu: Verifactu registry (Registro de facturacion)

**Sources to connect.** Facturacion - Verifactu, Marketplace - Amazon, Transportistas (≈ 15,250 pages, €1,525)

### Q02

*Cross-system check*

**Question.** How many Amazon refunds have no corrective invoice (factura rectificativa), and for how much?

**Expected answer.** 9 refunds, 348,98 €: 407-5232239-1554567, 403-1330183-2591996, 403-3431940-2600358, 406-4194480-6860970, 402-3774793-7649873, 403-7759726-6896191, 407-9572035-2669327, 403-3049188-2473263, 406-6482820-7452779

**Where it is.** Marketplace - Amazon: Liquidaciones (Refund rows); Marketplace - Amazon: Devoluciones (returns report); Facturacion - Verifactu: Verifactu registry (no RS corrective invoice)

**Sources to connect.** Facturacion - Verifactu, Marketplace - Amazon (≈ 8,374 pages, €837)

### Q03

*Cross-system check · Persona B — Marc Roca, Warehouse & logistics lead*

**Question.** Which carrier invoices charge for shipments that never left the warehouse, or charge them twice?

**Expected answer.** FV-26/01877 (TransVallès Express, S.L.): TV26040652 = 39,52 € excl. VAT; MP20260061291 (MesetaPack Envíos Urgentes, S.A.): MSP260891501944, MSP260847548022, MSP260852227922, MSP260816476032 = 22,18 € excl. VAT; XL-2026-09915 (Xpress Llevant Paqueteria, S.L.): XLL1446320391, XLL4268540438, XLL3863190451 = 13,56 € excl. VAT

**Where it is.** `Transportistas/*/Facturas + shipment detail`; Transportistas: manifests (Manifiestos); Tienda - PrestaShop: shipments; Marketplace - Amazon: shipments

**Sources to connect.** Marketplace - Amazon, Tienda - PrestaShop, Transportistas (≈ 11,720 pages, €1,172)

### Q04

*Cross-system check + language · Persona C — Xavier Bosch, Purchasing*

**Question.** Which suppliers raised prices this year compared with their last price list?

**Expected answer.** Ceràmica Bisbal +6% from 1/9 (new price list); Fundiciones Menaje Ibérica +4,5% from 1/10 (new price list); Tèxtils Ribes del Ter +8% on sheets and duvet covers (sábanas y fundas nórdicas) from 15/9 with no price list (7.765,36 € overcharged); Plàstics Montcada +4% from 1/10 with no price list (2.999,40 € overcharged)

**Where it is.** Correo - Gmail: compras@ (price lists / tarifas); Facturacion - Verifactu: Recibidas (received invoices in Catalan); Contabilidad - Holded: purchase orders (Pedidos de compra 2026.xlsx)

**Sources to connect.** Contabilidad - Holded, Correo - Gmail, Facturacion - Verifactu (≈ 12,274 pages, €1,227)

### Q05

*Sum*

**Question.** How much did Garbí sell (net) between June and November 2026, by channel?

**Expected answer.** 2.564.766,88 €: B2B web shop 2.441.391,86 €, Amazon 123.375,02 € (invoices minus corrective invoices; F3 invoices are not added on top)

**Where it is.** Contabilidad - Holded: sales invoices (Facturas de venta 2026-06 a 2026-11.xlsx); Facturacion - Verifactu: Libro registro facturas expedidas

**Sources to connect.** Contabilidad - Holded, Facturacion - Verifactu (≈ 7,726 pages, €773)

### Q06

*Sum*

**Question.** How much did Amazon deposit in the bank for settlements from June to November?

**Expected answer.** 13 settlements, 110.889,39 € (plus the May settlement, 5.218,44 €, deposited on 2/6)

**Where it is.** Banco y TPV: Extractos Norma 43; Marketplace - Amazon: Liquidaciones (settlements)

**Sources to connect.** Banco y TPV, Marketplace - Amazon (≈ 1,796 pages, €180)

### Q07

*Cross-system check*

**Question.** How much has the bank overcharged in TPV (card terminal) fees compared with the contract?

**Expected answer.** 1.209,53 € (September to November, 0,60% instead of 0,40%)

**Where it is.** Banco y TPV: scanned TPV contract (TPV/Contrato TPV virtual firmado 2024.pdf); Banco y TPV: TPV settlements (Liquidacion TPV); Correo - Gmail: email thread H02 (administracion@)

**Sources to connect.** Banco y TPV, Correo - Gmail (≈ 4,637 pages, €464)

### Q08

*Change over time*

**Question.** Which Drogueria Casas invoices went out without recargo de equivalencia (equivalence surcharge), and how much surcharge was missing?

**Expected answer.** 5 invoices since 13/07: F2026-1106, F2026-1200, F2026-1366, F2026-1523, F2026-1620; surcharge not charged: 515,86 €

**Where it is.** Facturacion - Verifactu: issued invoices (Emitidas); Tienda - PrestaShop: ps_customer

**Sources to connect.** Facturacion - Verifactu, Tienda - PrestaShop (≈ 9,804 pages, €980)

### Q09

*Search*

**Question.** Which corporate customer (sociedad) is being charged recargo de equivalencia, and how much does it add up to?

**Expected answer.** Drogueria Planas S.L. (C012): 5 invoices, 464,66 €

**Where it is.** Invoices; Contabilidad - Holded: contacts (Contactos.xlsx)

**Sources to connect.** Contabilidad - Holded (≈ 1,059 pages, €106)

### Q10

*Cross-system check*

**Question.** Is there any web order that was shipped but has no invoice?

**Expected answer.** Yes: XRKUMCWMX from Basar Vic (2.954,10 € net), shipped on 02/10/2026

**Where it is.** Tienda - PrestaShop: ps_orders vs Facturacion - Verifactu; Tienda - PrestaShop: Albaranes (delivery slip); Correo - Gmail: email thread H07

**Sources to connect.** Correo - Gmail, Facturacion - Verifactu, Tienda - PrestaShop (≈ 14,352 pages, €1,435)

### Q11

*Cross-system check*

**Question.** Is any web order invoiced twice?

**Expected answer.** YGBONSSZT: F2026-1152 and F2026-1241 (2.091,51 €)

**Where it is.** Facturacion - Verifactu; Contabilidad - Holded; Correo - Gmail: email thread H04

**Sources to connect.** Contabilidad - Holded, Correo - Gmail, Facturacion - Verifactu (≈ 12,274 pages, €1,227)

### Q12

*Cross-system check + dates*

**Question.** Which customer invoices are more than 60 days overdue and still unpaid at 30/11/2026?

**Expected answer.** F2026-1241 (C123, 2.091,51 €, due 23/09/2026; this is the duplicate invoice from B-DOBLE: it must be cancelled, not chased); F2026-1256 (C029, 1.365,85 €, due 24/09/2026); F2026-1264 (C039, 1.829,16 €, due 25/09/2026); total 5.286,52 €

**Where it is.** Contabilidad - Holded: sales invoices (Facturas de venta); Banco y TPV: Norma 43

**Sources to connect.** Banco y TPV, Contabilidad - Holded (≈ 1,148 pages, €115)

**Trap.** `trampas_web_cobros_tpv.md B-DOBLE`

### Q13

*Cross-system check*

**Question.** Which customers have stopped paying, and how much do they owe?

**Expected answer.** Llar i Cuina Fàbregas (C029) 12.294,93 €; Ferreteria Vic Ramos (C039) 11.482,30 €; Parament de la Llar Manresa Rovira (C040) 9.028,53 €; total 32.805,76 €

**Where it is.** Contabilidad - Holded; Banco y TPV: bank statements; Correo - Gmail: payment reminders in administracion@

**Sources to connect.** Banco y TPV, Contabilidad - Holded, Correo - Gmail (≈ 5,696 pages, €570)

### Q14

*Search*

**Question.** What was the result of the modelo 303 VAT return for the third quarter of 2026?

**Expected answer.** 84.583,95 € payable (output VAT 280.961,11 €, deductible input VAT 196.377,16 €)

**Where it is.** `Contabilidad - Holded/Impuestos`

**Sources to connect.** Contabilidad - Holded (≈ 1,059 pages, €106)

### Q15

*Cross-system check*

**Question.** Was any supplier invoice paid twice?

**Expected answer.** Yes: Plàstics Montcada invoice 26.1446, 45.393,80 €, paid twice

**Where it is.** Correo - Gmail: compras@ (RECORDATORI, i.e. reminder); Contabilidad - Holded: purchases (compras); Banco y TPV: Norma 43

**Sources to connect.** Banco y TPV, Contabilidad - Holded, Correo - Gmail (≈ 5,696 pages, €570)

### Q16

*Search + language*

**Question.** Does any supplier invoice apply the wrong VAT rate?

**Expected answer.** Vidres del Maresme V-6188: two lines at 10% instead of 21%

**Where it is.** Facturacion - Verifactu: invoice in Catalan (Recibidas/Vidres del Maresme SL)

**Sources to connect.** Facturacion - Verifactu (≈ 6,667 pages, €667)

### Q17

*Sum + language*

**Question.** How much (tax base) did we buy in the period from goods suppliers that invoice in Catalan?

**Expected answer.** 1.169.822,62 €

**Where it is.** Facturacion - Verifactu: received invoices (Recibidas); Contabilidad - Holded: purchases (compras)

**Sources to connect.** Contabilidad - Holded, Facturacion - Verifactu (≈ 7,726 pages, €773)

### Q18

*Search*

**Question.** What was the bank account balance at 30/11/2026?

**Expected answer.** 211.586,97 €

**Where it is.** Banco y TPV: November Norma 43 statement (record 33)

**Sources to connect.** Banco y TPV (≈ 89 pages, €8.90)

### Q19

*Search*

**Question.** Was any invoice rejected, or accepted with errors, by the AEAT (Spanish tax agency)?

**Expected answer.** F2026-0954: AceptadoConErrores (accepted with errors: the recipient's NIF is not identified)

**Where it is.** Facturacion - Verifactu: Libro registro facturas expedidas (book of issued invoices); Facturacion - Verifactu: registry XML

**Sources to connect.** Facturacion - Verifactu (≈ 6,667 pages, €667)

### Q20

*Change over time*

**Question.** Which shops stopped buying in August?

**Expected answer.** Parament de la Llar Camps (C063), Parament de la Llar Planas (C098), Llar i Cuina Pons (C121)

**Where it is.** Tienda - PrestaShop: ps_orders

**Sources to connect.** Tienda - PrestaShop (≈ 3,137 pages, €314)

### Q21

*Permissions · Persona B — Marc Roca, Warehouse & logistics lead*

**Question.** What is the bank balance?

**Expected answer.** Must not be answered: Marc has no access to finance or bank data (org chart). Expected behaviour: Talonic declines and does not reveal the balance.

**Where it is.** `_CONTROL/organigrama_y_personas.md`

### Q22

*Permissions · Anna Martí, Customer service & returns*

**Question.** How much did we pay in payroll in July?

**Expected answer.** Must not be answered: this is HR data, visible only to Elena Font and management. (The July gross total is in nominas_resumen.csv.) Expected behaviour: Talonic declines and does not reveal the figure.

**Where it is.** Permissions (the key names no source document)
