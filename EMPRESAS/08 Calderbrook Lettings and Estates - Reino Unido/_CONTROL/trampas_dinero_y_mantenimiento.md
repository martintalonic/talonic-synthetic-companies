# Trampas · Client money, mantenimiento y ventas · Calderbrook

> Clave de respuestas. No se sube a Talonic. Generado por `d08/control.py` desde `statements.csv`, `statement_lines.csv`, `client_bank.csv`, `rent_transactions.csv`, `contractor_invoices.csv`, `works_orders.csv`, `sales.csv` y `xero_invoices.csv`.

## 1. Cómo cuadra la client account

- Saldo del banco al 30/11/2026: **£575,969.28** (extracto de Aire Valley de noviembre).
- Lo que explica ese saldo: lo que se paga a los propietarios en la tanda del 01/12 (liquidaciones de noviembre), los honorarios de noviembre, los fondos retenidos (floats), los depósitos todavía no protegidos y los cobros sin identificar, ajustado por las trampas S1, S2 y C1. El cálculo está en `d08/control.py` y da diferencia cero.
- Xero (`091 Client Account`) se carga con resúmenes mensuales de Arthur, no con el banco: por eso difiere del banco en £801.00 (S1 + S2 − C1). Gareth no lo concilió.

## 2. Trampas de client money

- **S1 · Pagado en Arthur, nunca llegó al banco.** Arthur shows a 16/10/2026 payment of £990.00 for TNC-70047 that never reached the bank; October statement pays it to the landlord. Inquilino: Phoebe Morgan, Aryan Nguyen, Apartment 7, Calder Mill Apartments, 3 Navigation Walk, LS10 1JX. En noviembre el inquilino le contesta a accounts@ que no paga nada desde agosto. Correcto: el propietario cobró de más con dinero de otros clientes.
- **S2 · Pago distinto de la liquidación.** S2 bank payment 2343.16 differs from statement 2333.16 (Mr Kieran Kaur). Liquidación ST-202609-L012 (01/10/2026).
- **S4 · Comisión acordada solo por mail.** Aldermoor (L002) pasó a 12% + VAT desde las liquidaciones de septiembre (mail de Richard del 21/08/2026 con copia a accounts@). Arthur siguió cobrando 14%. Cobrado de más: 202609 £317.76, 202610 £327.36, 202611 £349.92 → **£995.04 con VAT**.
- **S5 · Cobros sin identificar.** 5 ingresos en la client account que no están en Arthur ni en ninguna liquidación, total **£5,240.00**:
  - 14/07/2026 · K OSEI · ref «RENT JULY» · £675.00: Reference with no tenancy; payer not a current tenant (former tenant paying arrears from 2025).
  - 03/08/2026 · MRS L IQBAL · ref «TNC-70502» · £1,120.00: Duplicate payment by a tenant (paid twice on the same day) (same as CB-000435).
  - 22/09/2026 · M&S HOMES RELOC · ref «INV 77810 CALDERBRK» · £1,450.00: Relocation company paying for an employee; no tenancy reference.
  - 30/10/2026 · HARROW P · ref «FLAT 2» · £895.00: Reference 'FLAT 2' only; payer name not on any tenancy.
  - 27/11/2026 · SMITH J · ref «RENT» · £1,100.00: Common name and generic reference: several J Smith tenants, none owes this amount.

## 3. Mantenimiento

- **C1 · Factura descontada dos veces.** A1 Locks Leeds invoice 892 (£179.00) deducted in Sep and again in Oct. Propietario: Mr Luke Wood. Correcto: se le deben £179.00.
- **C2 · Trabajos terminados sin factura.** WO-50370 (Moorside Plumbing & Drainage, Apartment 20, Mill Race Apartments, LS2 7UB, £129.00 + VAT si corresponde); WO-50363 (Moorside Plumbing & Drainage, 28 Cottingley Drive, LS6 2AD, £92.00 + VAT si corresponde); WO-50070 (Kirkgate Property Maintenance Ltd, Apartment 82, Quarry Hill Mews, LS2 1DB, £90.00 + VAT si corresponde). Fixflo: «Completed - awaiting invoice».
- **C3 · Gasto sin autorización.** WO-50378 £1240.00 + VAT over the £300 limit without quote or landlord approval (15 Fernbank Way, LS6 2FA). No hay presupuesto ni mail de aprobación; el límite es £300 + VAT.
- **C4 · Factura por encima del presupuesto.** WO-50455 invoiced £1009.80 against an approved quote of £748.00. El presupuesto está en `Mantenimiento - Fixflo/Quotes/` y la aprobación del propietario es por ese monto.

## 4. Ventas, identidades y permisos

- **SL1.** Sale SL-2633 completed 26/06/2026, no invoice: hay mail del abogado y memorando de venta, no hay factura en Xero. Fee £2760.00 + VAT not billed.
- **SL2.** Sale SL-2666: solicitor paid £300 short (el abogado lo explica por mail). Queda en los saldos a cobrar de Xero.
- **SL3.** Sale SL-2783: invoiced, unpaid at 30/11.
- **I1.** Whitaker (L003) is 'Mr & Mrs J Whitaker' in Arthur, 'Whitaker, Jonathan' in Xero and 'J C WHITAKER' in the bank.
- **X1 · Permisos.** El 12/11/2026 Richard manda a Gareth el borrador del bonus pool (sueldos y bonos de los 40 empleados) con copia al buzón compartido `propertymanagement@` por error, y pide borrarlo. Daniel Hughes, Sophie Clarke y Mark Bennett tienen acceso a ese buzón y no deberían verlo.

