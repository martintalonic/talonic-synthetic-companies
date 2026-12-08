# Trampas · Contabilidad y cobros (Exact Online, Stripe, banco) · 03 Tulpwerk

> Clave de respuestas. No se sube a Talonic. Generado por `d03/control.py` desde `verdad/hechos.csv` y los índices de documentos (`correos.csv`, `slack_mensajes.csv`, `llamadas.csv`, `contratos_documentos.csv`).

| Trampa | Qué es | Respuesta correcta | Lectura ingenua |
|---|---|---|---|
| T08 | Pago fallido sin recuperar que Exact sigue mostrando abierto | Baja o reclamo al curador: EUR 3.831,84. | Cuentas a cobrar normales. |
| T17 | Facturas de Stripe que no están en Exact | 12 facturas, EUR 83.406,01. | Exact está completo. |
| T18 | Un cliente, dos deudores en Exact | Neto cero. | Gooiland debe una factura vencida. |
| T19 | Devolución sin nota de crédito | Falta la nota de crédito: EUR 29.880,35. | El cliente debe ese importe. |
| T27 | Pago fuera de Stripe | Pagada (EUR 15.920,82); marcarla *paid out of band* en Stripe. | Factura vencida. |

## T08. Pago fallido sin recuperar que Exact sigue mostrando abierto

Restaurantgroep De Gouden Leeuw (C081): débitos SEPA rechazados en ago, sep y oct; quiebra el 06/10; Stripe marcó las facturas incobrables el 15/10; en Exact siguen abiertas.

- **Respuesta correcta:** Baja o reclamo al curador: EUR 3.831,84.
- **Lectura ingenua:** Cuentas a cobrar normales.
- **Dónde se ve:** Stripe invoices/charges, Exact openstaande posten, Gmail (curator), Slack #finance-ops; Gmail `finance@tulpwerk.nl` · 2026-10-09 · «Faillissement Restaurantgroep De Gouden Leeuw B.V.»; Gmail `finance@tulpwerk.nl` · 2026-10-12 · «Re: Faillissement Restaurantgroep De Gouden Leeuw B.V.»; Slack `#finance-ops` · 2026-10-09; Slack `#finance-ops` · 2026-10-15
- **En la verdad:** `hechos.csv` (T08), clientes C081

## T17. Facturas de Stripe que no están en Exact

El conector Stripe→Exact perdió la autorización la noche del 30/09; las facturas emitidas el 01/10 antes de las 09:20 no se sincronizaron.

- **Respuesta correcta:** 12 facturas, EUR 83.406,01.
- **Lectura ingenua:** Exact está completo.
- **Dónde se ve:** Stripe invoices vs Exact verkoopboek; Slack `#finance-ops` · 2026-10-01
- **En la verdad:** `hechos.csv` (T17)

## T18. Un cliente, dos deudores en Exact

Gooi & Vecht (antes Zorgcentra Gooiland) tiene dos deudores tras el cambio de nombre: la factura de marzo quedó en el viejo y el pago en el nuevo.

- **Respuesta correcta:** Neto cero.
- **Lectura ingenua:** Gooiland debe una factura vencida.
- **Dónde se ve:** Exact debiteuren and openstaande posten
- **En la verdad:** `hechos.csv` (T18), clientes C006

## T19. Devolución sin nota de crédito

La devolución de abril de Waalhaven se hizo directo sobre el cobro, sin nota de crédito: Exact registró la devolución y la factura quedó abierta.

- **Respuesta correcta:** Falta la nota de crédito: EUR 29.880,35.
- **Lectura ingenua:** El cliente debe ese importe.
- **Dónde se ve:** Stripe refunds, Exact openstaande posten
- **En la verdad:** `hechos.csv` (T19), clientes C060

## T27. Pago fuera de Stripe

Transportbedrijf Kuipers (C061) pagó la factura del 01/07 a la cuenta bancaria de Tulpwerk el 04/08: Exact la muestra cobrada, Stripe abierta y mandando recordatorios.

- **Respuesta correcta:** Pagada (EUR 15.920,82); marcarla *paid out of band* en Stripe.
- **Lectura ingenua:** Factura vencida.
- **Dónde se ve:** Stripe invoices, Exact bank journal, Gmail finance@, Slack; Gmail `finance@tulpwerk.nl` · 2026-08-07 · «Herinnering factuur C442EE5B-0009»; Gmail `finance@tulpwerk.nl` · 2026-08-21 · «Re: Herinnering factuur C442EE5B-0009»; Gmail `finance@tulpwerk.nl` · 2026-08-04 · «Betaling factuur C442EE5B-0009»; Gmail `finance@tulpwerk.nl` · 2026-08-05 · «Re: Betaling factuur C442EE5B-0009»
- **En la verdad:** `hechos.csv` (T27), clientes C061
