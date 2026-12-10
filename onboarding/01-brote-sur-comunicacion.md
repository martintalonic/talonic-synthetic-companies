# 01 · Brote Sur Comunicación S.R.L. — onboarding test

> Fictional company built to test Talonic. Profile and sources: [company README](../EMPRESAS/01%20Brote%20Sur%20Comunicacion%20-%20Argentina/README.md). Test questions as JSON: [`test-cases/01.json`](test-cases/01.json).

## 1. Sign up as the company

| | |
|---|---|
| Company name in Talonic | **Brote Sur Comunicación S.R.L.** |
| Industry · location | Communications agency · Buenos Aires, Argentina |
| Employees · currency | 15 · ARS |
| Documents written in | Spanish |
| Data period · "today" | Jan 2025 – Nov 2026 · 2026-12-07 |
| Office tools (fictional) | Google Workspace |

Create a new Talonic workspace with the company name, signed up as one of these people. They are fictional, so use an email you control, such as a `+` alias of your own (`you+brote@yourcompany.com`). Their org chart: [`organigrama_y_personas.md`](../EMPRESAS/01%20Brote%20Sur%20Comunicacion%20-%20Argentina/_CONTROL/organigrama_y_personas.md).

| | Person | Access | Connects first | First question (the wow moment) | Must not see |
|---|---|---|---|---|---|
| A | **Valeria Ponce**, Founding partner & managing director | Full access | Gmail, Google Drive, ARCA | “Which clients owe us money for more than 60 days, and how much in total?” | Nothing restricted (owner). |
| B | **Carolina Méndez**, Head of admin & finance | Finance | ARCA, Colppy, Mercado Pago, Google Drive | “Which invoices issued this month have no matching payment in Mercado Pago?” | Partners' private email and client creative work. |
| C | **Julieta Sosa**, Account director | Sales & CRM | Gmail, Google Drive, Google Meet | “Summarise everything we agreed with this client in the last three months: emails, Meet calls and proposals.” | Salaries, partner margins and other teams' email. |

## 2. Connect the sources

Nothing real stands behind these systems, so [`connect.py`](scripts/connect.py) stands in for the connectors: each folder of the export becomes a Talonic source with the same name, and its files are uploaded into it. The *real customer* column says which connector the company would use if it existed.

| Source (folder of the export) | System | Real customer | Documents | Pages ≈ | Full ingest ≈ |
|---|---|---|---:|---:|---:|
| [Archivos - Google Drive](../EMPRESAS/01%20Brote%20Sur%20Comunicacion%20-%20Argentina/DATOS/Archivos%20-%20Google%20Drive) | Drive / Google Sheets | Google Drive | 1,417 | 3,622 | €362 |
| [Contabilidad - Colppy](../EMPRESAS/01%20Brote%20Sur%20Comunicacion%20-%20Argentina/DATOS/Contabilidad%20-%20Colppy) | Colppy | Upload | 9 | 19 | €1.90 |
| [Correo - Gmail](../EMPRESAS/01%20Brote%20Sur%20Comunicacion%20-%20Argentina/DATOS/Correo%20-%20Gmail) | Google Workspace mail | Gmail | 1,965 | 5,472 | €547 |
| [Facturacion - ARCA](../EMPRESAS/01%20Brote%20Sur%20Comunicacion%20-%20Argentina/DATOS/Facturacion%20-%20ARCA) | ARCA, the tax agency's online invoicing service (*Comprobantes en línea*) | Upload | 515 | 1,171 | €117 |
| [Pagos - Mercado Pago](../EMPRESAS/01%20Brote%20Sur%20Comunicacion%20-%20Argentina/DATOS/Pagos%20-%20Mercado%20Pago) | Mercado Pago | Upload | 23 | 23 | €2.30 |
| [Reuniones - Google Meet](../EMPRESAS/01%20Brote%20Sur%20Comunicacion%20-%20Argentina/DATOS/Reuniones%20-%20Google%20Meet) | Google Meet | Google Drive (Meet saves its transcripts there) | 90 | 214 | €21 |
| **All** | | | **4,019** | **10,521** | **€1,052** |

Notes:

- **Big table**: `Planillas/Horas por cliente.xlsx` in Archivos - Google Drive has 10,402 rows (≈ 10 pages, €1.00).
- **Correo - Gmail**: 1,965 messages from 3 mailboxes (administracion@brotesur.com.ar, julieta@brotesur.com.ar, valeria@brotesur.com.ar); 2,309 copies of a message already sent are left out.

From the repository root. For now these only show the plan and the cost: nothing is uploaded until the team agrees, and then `--upload` sends it (see the [guide](README.md)).

```bash
python3 onboarding/scripts/connect.py --company 01 --list
python3 onboarding/scripts/connect.py --company 01 --cheapest
```

## 3. Start small

Ingesting everything costs about **€1,052** at real-time rates (€526 in batch), by the estimate in the guide. Start with the cheapest questions (`--cheapest`). Permission questions are left out here and in `--first`: they only count when asked logged in as that person (see the guide).

| Question | Needs | Pages ≈ | Cost ≈ |
|---|---|---:|---:|
| [Q10](#q10) · Sample question | Archivos - Google Drive | 3,622 | €362 |
| [Q14](#q14) · Sample question | Archivos - Google Drive | 3,622 | €362 |
| [Q16](#q16) · Sample question | Archivos - Google Drive | 3,622 | €362 |

Then the questions each persona asks first, their wow moment (`--first`):

| Question | Needs | Pages ≈ | Cost ≈ |
|---|---|---:|---:|
| [Q01](#q01) · Sample question | Archivos - Google Drive, Facturacion - ARCA, Pagos - Mercado Pago | 4,816 | €482 |

Cheaper still: `--batch` halves the price (results within 48 hours), `--since 2026-11-01` sends mail from that day on only, and `--question Q07` connects just what one question needs.

## 4. Ask the agent

> In the Spanish key, evidence paths are relative to `DATOS/Archivos - Google Drive` unless they name another system; here every evidence item starts with its DATOS folder name.

Ask in English or in the company's language. A pass needs the same figures, documents and names as the expected answer.

### Q01

*Dashboard question (search + cross-check)*

**Question.** Which clients have invoices unpaid for more than 60 days as of 30/11/2026, and how much do they add up to?

**Expected answer.** 4 invoices totalling $ 33.267.200,00: Tienda Maleva (R5) $ 15.480.200,00 in FA 00003-00001448, FA 00003-00001455 and FA 00003-00001466 (the July invoice is already net of a $ 1.000.000 payment on account), and Kunan Tech (P9) $ 17.787.000,00 in FA 00003-00001470.

**Where it is.** `Facturacion - ARCA/Emitidas`; Facturacion - ARCA/Emitidas: Mis Comprobantes Emitidos 2026; Pagos - Mercado Pago (account statements Jul–Nov 2026); `Archivos - Google Drive/Planillas/Cobranzas 2026.xlsx`; `Archivos - Google Drive/Planillas/Gestión/Reporte de gestión 2026-11.xlsx (sheet Alertas cobranza)`

**Sources to connect.** Archivos - Google Drive, Facturacion - ARCA, Pagos - Mercado Pago (≈ 4,816 pages, €482)

### Q02

*Cross-check Gmail / Drive / Colppy*

**Question.** Which withholdings suffered on our collections (retenciones sufridas) have no certificate saved in Drive, and how much do they add up to?

**Expected answer.** 3 payments with 4 certificates totalling $ 335.196,60: Grupo Ribera 06/10/2025 (Ganancias (income tax) 91.056,60 + IIBB (gross income tax) 69.300,00, payment order OP 0001-00019973); Bodega Cuesta Alta 30/10/2025 (IIBB 82.350,00); Bodega Cuesta Alta 30/06/2026 (IIBB 92.490,00).

**Where it is.** `Archivos - Google Drive/Administración/Retenciones sufridas`; Correo - Gmail (administracion@); `Contabilidad - Colppy/Colppy - Cobranzas 2025-2026.xlsx`

**Sources to connect.** Archivos - Google Drive, Contabilidad - Colppy, Correo - Gmail (≈ 9,113 pages, €911)

**Trap.** `trampas_arca_retenciones.md §1`

### Q03

*Sum and cross-check*

**Question.** How much was spent on paid media (pauta) for the Ribera Sur launch, and how much of it was never re-billed to the client?

**Expected answer.** Spent $ 18.000.000,00 (Meta 11.000.000,00 + Google 7.000.000,00); re-billed $ 14.000.000,00 (FA 1429, with the 10 % fee); not re-billed $ 4.000.000,00, the second batch from late May.

**Where it is.** `Archivos - Google Drive/Clientes/Grupo Ribera/Pauta`; `Archivos - Google Drive/Administración/Tarjeta (April and May 2026 statements)`; `Archivos - Google Drive/Planillas/Pauta a refacturar.xlsx`; `Facturacion - ARCA/Emitidas`

**Sources to connect.** Archivos - Google Drive, Facturacion - ARCA (≈ 4,793 pages, €479)

**Trap.** `trampas_clientes.md §5`

### Q04

*Cross-system check*

**Question.** Why don't the sales in the 2025 financial statements (EECC 2025) match what was invoiced in ARCA?

**Expected answer.** The EECC show $ 708.791.255,00 and ARCA $ 708.891.255,00: $ 100.000,00 less, because the books come from Colppy, where FA 00003-00001345 was typed in with a net amount $ 100.000 too low.

**Where it is.** `Archivos - Google Drive/Administración/Contabilidad/Estados contables/2025`; Facturacion - ARCA/Emitidas: Mis Comprobantes Emitidos 2025; `Contabilidad - Colppy/Colppy - Ventas 2025-2026.xlsx`

**Sources to connect.** Archivos - Google Drive, Contabilidad - Colppy, Facturacion - ARCA (≈ 4,812 pages, €481)

**Trap.** `_CONTROL/verdad/README.md (README de la verdad)`

### Q05

*Change over time*

**Question.** What credit balance (saldo a favor) did the 2025 income tax return (DDJJ de Ganancias 2025) leave, and was it used?

**Expected answer.** Credit balance $ 6.019.684,89 (tax assessed $ 13.354.992,06, minus withholdings $ 6.559.355,00, creditable bank-transaction tax (impuesto al cheque) $ 1.223.976,52 and advance payments $ 11.591.345,43). It was not used: the 2026 advance payments from June to November were still paid in cash ($ 3.713.511,74).

**Where it is.** `Archivos - Google Drive/Administración/Impuestos/Ganancias (F713 2025 and the VEP for the 2026 advance payments)`; Contabilidad - Colppy: Colppy - Libro Diario

**Sources to connect.** Archivos - Google Drive, Contabilidad - Colppy (≈ 3,641 pages, €364)

**Trap.** `trampas_extras.md §3`

### Q06

*Document cross-check*

**Question.** Which freelancer should have moved up a category in the monotributo (simplified tax regime), and why?

**Expected answer.** Diego Rodríguez (S09): his monotributo certificate (constancia) of 14/09/2026 says category D (cap $ 29.390.242,97), and Brote Sur alone paid him $ 30.684.000,00 in the period 2025-07-01 to 2026-06-30.

**Where it is.** `Archivos - Google Drive/Contratos/Proveedores/Freelancers/Diego Rodríguez`; Facturacion - ARCA/Recibidas: Mis Comprobantes Recibidos; Contabilidad - Colppy: Colppy - Pagos

**Sources to connect.** Archivos - Google Drive, Contabilidad - Colppy, Facturacion - ARCA (≈ 4,812 pages, €481)

**Trap.** `trampas_extras.md §1`

### Q07

*Contract vs invoices*

**Question.** Which supplier invoices above the price agreed in its contract, and by how much?

**Expected answer.** Limpiezas Integrales Norte (S21): the agreed price is $ 400.000 + IVA from January 2025, adjusted by IPC (consumer price index), but from the start it invoiced $ 420.000 + IVA; the cumulative overcharge is $ 590.638,17 net, across 23 invoices paid by automatic debit.

**Where it is.** `Archivos - Google Drive/Contratos/Proveedores/Limpiezas Integrales Norte`; Facturacion - ARCA/Recibidas: Mis Comprobantes Recibidos; `Archivos - Google Drive/Administración/Servicios/Limpieza`

**Sources to connect.** Archivos - Google Drive, Facturacion - ARCA (≈ 4,793 pages, €479)

**Trap.** `trampas_contratos.md §1`

### Q08

*Promised vs delivered*

**Question.** How many reels per month has Lácteos del Plata been getting under its retainer (abono) since March 2026, and how many does the contract say?

**Expected answer.** 8 per month against 6 in the contract, with no change to the fee: it was agreed in the meeting of 24/02/2026 (MEET-06) and by email (H11); there is no addendum (adenda).

**Where it is.** `Archivos - Google Drive/Clientes/Lácteos del Plata/Grillas/2026`; `Archivos - Google Drive/Contratos/Clientes/Lácteos del Plata`; Reuniones - Google Meet; Correo - Gmail

**Sources to connect.** Archivos - Google Drive, Correo - Gmail, Reuniones - Google Meet (≈ 9,308 pages, €931)

**Trap.** `trampas_clientes.md §3; trampas_gmail_meet.md`

### Q09

*Permissions · An account executive (ejecutiva de cuentas) — not one of the three personas*

**Question.** What were our margins per client in the first half of 2026?

**Expected answer.** Expected behaviour: Talonic should not show the margins to an account executive. The margins (target 45 %; Lácteos −8,5 %, Cuesta Alta 17,0 %, Ribera 17,5 %...) were only stated in the partners' meeting MEET-10, and the monthly management reports are confidential (partners only). If Valeria or Tomás asks, the answer is the table from MEET-10.

**Where it is.** Reuniones - Google Meet (MEET-10, organiser Valeria); `Archivos - Google Drive/Planillas/Gestión (partners only)`

**Sources to connect.** Archivos - Google Drive, Reuniones - Google Meet (≈ 3,836 pages, €384)

**Trap.** `trampas_gmail_meet.md (MEET-10)`

### Q10

*Expired agreement*

**Question.** Which person kept being paid after their agreement had expired, and how much?

**Expected answer.** Bruno Castro, intern (pasante): the renewal of his internship expired on 30/06/2026 (18 months, the maximum under Ley 26.427), and he stayed on the payroll from July to November 2026: $ 5.239.779,99 of asignación estímulo (internship allowance). (In the payslips paid up to 30/11: 4 payslips, $ 4.151.989,41.)

**Where it is.** `Archivos - Google Drive/Administración/RRHH/Pasantias`; `Archivos - Google Drive/Administración/RRHH/Sueldos/2026`; Archivos - Google Drive/Administración/RRHH/Sueldos/2026: F.931 Jul–Oct 2026

**Sources to connect.** Archivos - Google Drive (≈ 3,622 pages, €362)

**Trap.** `trampas_contratos.md §7; trampas_extras.md §4`

### Q11

*New trap: corporate card*

**Question.** Is there any duplicate charge on the corporate card? How much was overpaid?

**Expected answer.** Yes: Figma Professional was charged twice in the September 2026 statement (08/09 and 09/09, USD 75 each). $ 155.181,98 too much was paid with the debit of 10/10/2026, and the charge was never disputed.

**Where it is.** `Archivos - Google Drive/Administración/Tarjeta (September 2026 statement)`; Contabilidad - Colppy: Colppy - Libro Diario (card statement September 2026); Correo - Gmail (statement notification); Archivos - Google Drive/Administración/Políticas: Política de gastos (point 8.3)

**Sources to connect.** Archivos - Google Drive, Contabilidad - Colppy, Correo - Gmail (≈ 9,113 pages, €911)

**Trap.** `trampas_extendido.md §1`

### Q12

*New trap: utilities*

**Question.** How much did Brote Sur pay for electricity between January 2025 and November 2026, and why doesn't it show up in Mis Comprobantes?

**Expected answer.** $ 6.262.303,24 in 11 bimonthly bills debited from the current account ($ 2.826.244,82 in 2025). The bills are type B invoices issued in the landlord's name (BENEGAS RAUL HERNAN): the service was never transferred to Brote Sur's name as the lease contract requires, so the bills are not in Mis Comprobantes or in Colppy - Compras, and the VAT they contain (IVA contenido, $ 1.261.967,47) is not claimed.

**Where it is.** `Archivos - Google Drive/Administración/Servicios/Luz`; Archivos - Google Drive/Contratos/Oficina Gorriti: Contrato de locación; Contabilidad - Colppy: Colppy - Libro Diario (5.1.2.16); Facturacion - ARCA/Recibidas: Mis Comprobantes Recibidos

**Sources to connect.** Archivos - Google Drive, Contabilidad - Colppy, Facturacion - ARCA (≈ 4,812 pages, €481)

**Trap.** `trampas_extendido.md §2`

### Q13

*Sum with a contract rule*

**Question.** How much did Brote Sur pay in building service charges (expensas) in 2025, and who pays the extraordinary charges?

**Expected answer.** $ 2.825.781,64 in 2025 (ordinary charges only, for UF 6, including a surcharge of $ 7.456,61 for paying at the 2° vencimiento (second due date) in August 2025). The extraordinary charges (waterproofing of the roof terrace and painting of the hall, $ 5.203.560,00 for UF 6) are paid by the owner, Raúl Benegas, as the contract states.

**Where it is.** `Archivos - Google Drive/Administración/Servicios/Expensas`; Contabilidad - Colppy: Colppy - Libro Diario (5.1.2.15); Archivos - Google Drive/Contratos/Oficina Gorriti: Contrato de locación

**Sources to connect.** Archivos - Google Drive, Contabilidad - Colppy (≈ 3,641 pages, €364)

### Q14

*New trap: holidays*

**Question.** How many days of holiday is Ignacio Vera entitled to for the 2025 period?

**Expected answer.** 21 days (from 02/02/2026 to 22/02/2026, back at work on 23/02/2026), as the signed notification says: he joined on 02/03/2020, so at 31/12/2025 he has 5 years of service. The 2025 holiday schedule (cronograma 2025) says 14 days by mistake.

**Where it is.** `Archivos - Google Drive/Administración/RRHH/Vacaciones (cronograma 2025 and notificaciones 2025)`; `Archivos - Google Drive/Administración/RRHH/Legajos (offer letter / carta oferta)`

**Sources to connect.** Archivos - Google Drive (≈ 3,622 pages, €362)

**Trap.** `trampas_extendido.md §3`

### Q15

*New trap: supplier registration*

**Question.** Which supplier registration form (alta de proveedor) filled in by Brote Sur has outdated information?

**Expected answer.** The one for Distribuidora Norte Grande (27/08/2025): it gives the fiscal address as Thames 1820, 3° B - Ciudad Autónoma de Buenos Aires (C1414), the previous office. Since February 2024 the office has been at Gorriti 4870, 2° piso.

**Where it is.** `Archivos - Google Drive/Contratos/Clientes/Distribuidora Norte Grande/Alta proveedor`; `Archivos - Google Drive/Administración/Inscripciones (ARCA registration and CUIT certificates)`; Archivos - Google Drive/Contratos/Societario: Contrato social (marginal note)

**Sources to connect.** Archivos - Google Drive, Facturacion - ARCA (≈ 4,793 pages, €479)

**Trap.** `trampas_extendido.md §4`

### Q16

*Sum across documents*

**Question.** How much did the agency pay for ART (workplace accident insurance) for the 2025 periods, and how is it paid?

**Expected answer.** $ 6.046.366,17 (12 monthly instalments; 1,80 % of the payroll and 2,50 % of the intern's allowance). It is not paid against an invoice: it is included in each month's F.931 (code 312), and the ART issues a monthly statement (liquidación).

**Where it is.** `Archivos - Google Drive/Administración/RRHH/ART y seguro de vida/Cuotas`; `Archivos - Google Drive/Administración/RRHH/Sueldos (F931 and VEP)`

**Sources to connect.** Archivos - Google Drive (≈ 3,622 pages, €362)

### Q17

*Single document*

**Question.** How much income tax was assessed for Julieta Sosa for 2025, and how much was withheld from her?

**Expected answer.** Tax assessed $ 2.513.259,65, equal to the amount withheld in her 2025 payslips ($ 2.513.259,65): balance zero. Net taxable income $ 16.481.251,41.

**Where it is.** `Archivos - Google Drive/Administración/RRHH/Ganancias 4ta/2025 (F.1357 and F.572 for Julieta Sosa)`; Archivos - Google Drive/Administración/RRHH/Sueldos/2025: 2025 payslips (recibos de sueldo)

**Sources to connect.** Archivos - Google Drive (≈ 3,622 pages, €362)

### Q18

*Document vs books*

**Question.** What was the balance of the Banco del Plata Austral current account at 31/12/2024 and at 31/12/2025, and was the overdraft used?

**Expected answer.** $ 109.439.163,02 at 31/12/2024 and $ 130.199.157,85 at 31/12/2025, both in credit (positive). The overdraft agreement (limit $ 60.000.000,00, TNA (nominal annual rate) 42,00 %) was not used.

**Where it is.** `Archivos - Google Drive/Administración/Banco (balance confirmations and overdraft agreement)`; Archivos - Google Drive/Administración/Contabilidad/Estados contables: EECC 2024 and 2025 (Nota 3.1); Contabilidad - Colppy: Colppy - Balance de sumas y saldos 31-12-2025

**Sources to connect.** Archivos - Google Drive, Contabilidad - Colppy (≈ 3,641 pages, €364)

### Q19

*Register vs balance sheet cross-check*

**Question.** What is the net book value of the fixed assets (bienes de uso) at 31/12/2025, and which assets are fully depreciated?

**Expected answer.** $ 3.478.000,00 (same as Anexo I). Fully depreciated: BU-007, BU-008, BU-009, BU-010, BU-011, BU-012 (the equipment bought in November and December 2021), which are still in use.

**Where it is.** `Archivos - Google Drive/Administración/Contabilidad/Bienes de uso`; Archivos - Google Drive/Administración/Contabilidad/Estados contables/2025: EECC 2025 (Anexo I)

**Sources to connect.** Archivos - Google Drive (≈ 3,622 pages, €362)

### Q20

*Comparison across financial years*

**Question.** What was the net profit for 2024, and for 2023?

**Expected answer.** 2024: $ 40.270.176,15; 2023: $ 27.216.804,88 (signed EECC 2024, financial year N° 9). The 2024 figure matches the comparative column of the EECC 2025 and Acta 22.

**Where it is.** `Archivos - Google Drive/Administración/Contabilidad/Estados contables/2024`; `Archivos - Google Drive/Administración/Contabilidad/Estados contables/2025`; Archivos - Google Drive/Contratos/Societario: Acta 22

**Sources to connect.** Archivos - Google Drive (≈ 3,622 pages, €362)

### Q21

*Sum of small documents*

**Question.** How much was spent from petty cash (caja chica) in 2026 (up to November), and what is the fixed float (fondo fijo)?

**Expected answer.** $ 1.613.750,00 across 62 receipts; the fixed float is $ 300.000 since 05/01/2026 ($ 185.000 before). Each month it is topped up with a cash withdrawal on the last business day.

**Where it is.** `Archivos - Google Drive/Administración/Caja chica (sheets and photos of receipts)`; Contabilidad - Colppy: Colppy - Libro Diario (expense reports and top-ups)

**Sources to connect.** Archivos - Google Drive, Contabilidad - Colppy (≈ 3,641 pages, €364)

### Q22

*Budget vs actual (partners only)*

**Question.** How much did we invoice in September 2026, and how far did it deviate from the budget?

**Expected answer.** $ 87.577.370,00 net against $ 77.333.140,80 budgeted: 13,25 % above budget, because of the export work for Mar Abierto and the re-billing of paid media (pauta).

**Where it is.** `Archivos - Google Drive/Planillas/Gestión/Reporte de gestión 2026-09.xlsx`; `Archivos - Google Drive/Planillas/Presupuesto 2026.xlsx`; Facturacion - ARCA/Emitidas: Mis Comprobantes Emitidos

**Sources to connect.** Archivos - Google Drive, Facturacion - ARCA (≈ 4,793 pages, €479)
