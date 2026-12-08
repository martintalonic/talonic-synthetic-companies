# Brote Sur — trampas y hallazgos en sueldos, impuestos, balance y constancias

Generado por `d01/extras.py`. Cada monto sale de los libros (`fin.py` / `sistemas.journal`), así que se puede verificar contra los documentos de `DATOS`.

## 1. Diego Rodríguez no se recategorizó en el monotributo (constancia de septiembre 2026)

- Constancia `DATOS/Archivos - Google Drive/Contratos/Proveedores/Freelancers/Diego Rodríguez/Constancia monotributo - Diego Rodríguez (sep-2026).pdf` (emitida 2026-09-14): categoría **D**, tope anual $ 29.390.242,97.
- Brote Sur sola le pagó **$ 30.684.000,00** en el período 2025-07-01/2026-06-30 (facturas C en ARCA y pagos de Colppy/Mercado Pago). Debió pasar a la categoría E en la recategorización de julio 2026; además trabaja casi en exclusiva para Brote Sur (abono mensual), lo que suma riesgo laboral.

## 2. La DDJJ de IVA se armó con el subdiario de Colppy, no con lo emitido en ARCA

El estudio importa el Libro IVA Digital desde Colppy. Donde Colppy tiene errores de tipeo o facturas sin cargar, el débito fiscal declarado difiere del de los comprobantes emitidos:

| Período | Débito declarado | Débito según ARCA | Diferencia | Comprobantes |
|---|---:|---:|---:|---|
| 08/2025 | 12.636.330,00 | 12.657.330,00 | 21.000,00 | FA 00003-00001345 (importe distinto: neto tipeado con $ 100.000 de menos) |
| 06/2026 | 22.979.670,00 | 23.252.670,00 | 273.000,00 | FB 00003-00000234 (no cargada: la factura existe en ARCA pero nunca se cargó en Colppy; el cobro quedó como anticipo) |
| 07/2026 | 12.081.617,10 | 11.793.600,00 | -288.017,10 | FA 00003-00001445 (importe distinto: se tipeó el total como si fuera el neto) |
| 10/2026 | 12.900.930,00 | 13.052.130,00 | 151.200,00 | FA 00003-00001479 (importe distinto: dígitos invertidos al tipear el neto) |

La base de Ingresos Brutos, en cambio, se tomó de *Mis Comprobantes* (ARCA): en esos meses la base de IIBB no coincide con el débito de IVA / 21 %.

## 3. Saldo a favor de Ganancias 2025 sin usar

- La DDJJ 2025 (F.713, presentada 13/05/2026) da un **saldo a favor de $ 6.019.684,89**: los anticipos se calcularon sobre el impuesto 2024 (escala 2024, tramo del 30 %) y el de 2025 quedó en el primer tramo.
- Igual se pagaron en efectivo los anticipos 2026 de junio a noviembre ($ 3.713.511,74); el saldo a favor podía compensarse o pedirse la reducción de anticipos.

## 4. Pasante con la pasantía vencida

- Bruno Castro (legajo 23) sigue cobrando la asignación estímulo después de junio 2026 (recibos en `Administración/RRHH/Sueldos/2026/…`) después del vencimiento de la renovación (ver `trampas_contratos.md`).

## 5. Datos para validar (no son trampas)

- F.931: 23 períodos (dic-2024 a oct-2026); el total de cada VEP = aportes + contribuciones de los recibos del mes (incluye el SAC en junio y diciembre).
- Deuda con el SIPA al 31/12/2025 según el informe del auditor: $ 16.786.876,00 = F.931 de diciembre 2025 (pagado el 12/01/2026).
- Balance 2025: el activo y el pasivo exponen la provisión de Ganancias neta de anticipos, retenciones e impuesto al cheque (saldo a favor en *Otros créditos*); el Acta 25 usa las mismas cifras.
- Saldos al 31/12/2024: deudores $ 41.718.380,00 (6 facturas de nov/dic 2024) y proveedores $ 7.277.700,00 (4 facturas), cancelados por banco en enero/febrero 2025 (`saldos_iniciales_2024.csv`).
