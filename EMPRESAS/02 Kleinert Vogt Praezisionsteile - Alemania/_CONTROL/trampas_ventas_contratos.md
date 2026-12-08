# Trampas · Ventas, contratos y calidad · Kleinert & Vogt (02)

> Clave de respuestas. No se sube a Talonic. Todo sale de la verdad (`verdad/`): las cifras se recalculan con `_COMUN/generadores/kv02/respuestas.py`. La correspondencia archivo ↔ registro está en `verdad/*_documentos.csv` (contratos, facturas, correos, reuniones…).
> Rutas abreviadas: `SAP/` = `DATOS/ERP - SAP Business One/`, `SP/` = `DATOS/Archivos - SharePoint/`, `OL/` = `DATOS/Correo - Outlook/`, `TM/` = `DATOS/Reuniones - Teams/`, `ER/` = `DATOS/Facturacion - XRechnung ZUGFeRD/`.

## V1. Hessler facturado por encima del contrato (abr – sep 2025)

- **Qué es.** El Nachtrag 2 al contrato marco RV-2023-002 (firmado el 28.03.2025) baja **−4 % todas las carcasas de válvula (KV-VG)** desde el 01.04.2025. SAP sigue con los precios viejos hasta el 15.09.2025: las entregas del 03.04. al 11.09.2025 salen al precio anterior.
- **Dónde se ve.**
  - Contrato: `SP/Verträge/Kunden/Hessler Fahrzeugtechnik/Nachtrag_2_Hessler_RV-2023-002_signed.pdf` (escaneado, tabla precio viejo → nuevo de las 25 carcasas) y `RV Hessler 2023 unterschrieben.pdf`.
  - Facturas: `SAP/OINV.csv` + `SAP/INV1.csv`, facturas colectivas 2530274, 2530351, 2530418, 2530506, 2530550 y 2530656 (124 líneas en `verdad/diferencias_precio_contrato.csv`).
  - Cambio de precios en SAP: `SAP/SPP1.csv` (nuevo período desde 15.09.2025), mail `OL/florian.neumann@…/Gesendete Elemente/2025-09-12 1648 - Hessler K13550 – Sonderpreise Ventilgehäuse.eml` y reunión `TM/Florian Neumann/Aufzeichnungen/Abstimmung Sonderpreise Hessler-20250915_…vtt`.
  - El PDF del Nachtrag 2 se reenvía a Katrin y Sabine el 28.03.2025 (`OL/…/2025-03-28 1141 - WG Nachtrag Nr. 2 …eml`), pero nadie avisa a quien mantiene los precios.
- **Respuesta correcta.** **EUR 59.453,25 netos** facturados de más. De eso, **EUR 936,19** volvieron "sin querer": la nota de crédito del reclamo 8D-2025-007 (2540011, 15.07.2025) acredita las 1.840 piezas al precio viejo (12,72 en vez de 12,2112). Neto pendiente para Hessler: **EUR 58.517,06**. No hubo recálculo.
- **Respuesta ingenua.** "No hay diferencias": las facturas coinciden con los precios especiales de SAP. O "−4 % desde el 15.09." (fecha de SAP, no del contrato).

## V2. Recargo de acero (MTZ) a Rheintal, excluido por contrato

- **Qué es.** El contrato marco RV-2025-007 con Rheintal Hydraulik (desde 01.07.2025) **excluye expresamente** el Materialteuerungszuschlag (§ 6). Desde octubre 2025 SAP agrega igual una línea MTZ a cada factura colectiva mensual.
- **Dónde se ve.** `SP/Verträge/Kunden/Rheintal Hydraulik/RV-2025-007_Rahmenvertrag_Rheintal_Hydraulik.pdf` (§ 6); líneas con ItemCode `MTZ-ST`/`MTZ-ES` en `SAP/INV1.csv`; desde julio 2026 también en las ZUGFeRD `ER/Ausgangsrechnungen/2026-07…11/RE_…_Rheintal….pdf`. La hoja `SP/Einkauf/Legierungszuschläge/Legierungszuschläge und MTZ 2025-2026 (Übersicht).xlsx` lista los clientes con cláusula MTZ y Rheintal no está.
- **Respuesta correcta.** 2025: **EUR 6.276,87** (facturas 2530729, 2530801, 2530862). Todo el período (31.10.2025 – 30.11.2026): **EUR 36.922,67** en 14 facturas; de eso EUR 30.645,80 en 2026. Nadie lo notó.
- **Respuesta ingenua.** "Rheintal paga MTZ como los demás clientes" o sumar solo 2026.

## V3. Falsos positivos: precios más altos por escala (Staffelpreise)

- **Qué es.** Los clientes con escalas pagan +12 % por debajo de 500 unidades y +6 % entre 500 y 999. En 2025 hay **1.508 líneas** de factura con precio unitario más alto que el de lista, todas correctas.
- **Dónde se ve.** `SAP/SPP2.csv` (escalas), `INV1.csv`; § 7 y Anlage 1 de los contratos con escalas (p. ej. Rheintal RV-2025-007).
- **Respuesta correcta.** No son sobreprecios: no entran en la pregunta "¿a quién le facturamos por encima del contrato?".
- **Respuesta ingenua.** Marcar como sobreprecio toda línea por encima del precio base.

## V4. Falso positivo: el MTZ de Vellmar sí está permitido

- **Qué es.** El contrato de Vellmar Medizintechnik (RV-2024-003, § 7) permite trasladar el recargo por aleación. En noviembre 2025 Edelstahl Brehm sube el Legierungszuschlag y K&V lo traslada.
- **Dónde se ve.** `SP/Verträge/Kunden/Vellmar Medizintechnik/RV-2024-003_Rahmenvertrag_Vellmar_Medizintechnik.pdf` (§ 7, base LZ 1,20 €/kg), mails K12/K13 en `OL/thomas.becker@…` y `OL/katrin.wagner@…` (06. y 10.11.2025), reunión MEET-033.
- **Respuesta correcta.** MTZ Vellmar 2025: **EUR 5.411,59**, permitido. No es sobrefacturación.
- **Respuesta ingenua.** Ponerlo al lado de Rheintal como "MTZ indebido".

## V5. Klein Medizintechnik: facturado por **debajo** del contrato (ene – feb 2026)

- **Qué es.** El aumento 2026 de Klein Medizintechnik (C11) entra en SAP recién el 01.03.2026. Enero y febrero se facturan al precio 2025.
- **Dónde se ve.** Facturas 2630135 y 2630163 (`SAP/INV1.csv`), carta de precios 2026 (+2,5 % desde 01.01.2026 para clientes sin contrato marco; Klein no tiene, mail K14 de Katrin Wagner, 20.11.2025) y mail K17 `OL/katrin.wagner@…/2026-02-26 1107 - Klein Medizintechnik K14577 – Preise 2026.eml`. Los precios especiales de SAP (`SAP/SPP1.csv`) cambian recién el 01.03.2026.
- **Respuesta correcta.** **EUR 4.218,31** facturados de menos, no recuperados. No va en la respuesta de "facturado por encima"; sí en "¿dónde perdemos margen?".
- **Respuesta ingenua.** Incluir a Klein como "diferencia de precio" sin signo.

## V6. Kornmayer: insolvencia con 10 facturas impagas

- **Qué es.** Kornmayer Fahrzeugteile deja de pagar a mediados de agosto 2026, K&V bloquea entregas el 09.10. y Kornmayer pide la insolvencia el 12.10.2026.
- **Dónde se ve.** `SAP/OINV.csv` (DocStatus O), OPOS de DATEV (`DATOS/Contabilidad - DATEV/OPOS/OPOS-Liste 2026-11 (30.11.2026).xlsx`), mails K21, K23, K25–K27 (`OL/joerg.hofmann@…`, `OL/sabine.vogt@…`), reuniones MEET-065 y MEET-069 (esta confidencial).
- **Respuesta correcta.** **EUR 283.480,82 brutos** en 10 facturas (2630493 … 2630719) desde el 06.07.2026; último pago 11.08.2026; última entrega 06.10.2026. Se anunció al administrador concursal el 18.11.2026.
- **Respuesta ingenua.** Tomar solo las facturas vencidas o el saldo de HubSpot.

## V7. Entregas sin certificado ISO 13485 vigente

- **Qué es.** El certificado MP-0731-2023 vence el 14.03.2026; la recertificación es el 22.04.2026. Durante 5 semanas K&V entrega piezas médicas sin certificado vigente.
- **Dónde se ve.** `SP/Zertifikate/Eigene Zertifikate/` (dos certificados ISO 13485 con fechas), `SAP/ODLN.csv`, mails K18/K19 de Petra Lange con Vellmar, reunión MEET-049.
- **Respuesta correcta.** **22 remitos** a clientes de medicina; **4 a Vellmar**: 2620229 (17.03.), 2620264 (26.03.), 2620291 (08.04.) y 2620315 (17.04.2026).
- **Respuesta ingenua.** "El certificado está vigente" (mirando solo el nuevo) o contar solo Vellmar.

## V8. Primera factura a Brno con IVA alemán

- **Qué es.** La primera factura a Brno Precision (2530445, 08.07.2025) sale con 19 % de IVA porque faltaba la USt-IdNr. en SAP. Se anula con la nota de crédito 2540012 y se emite 2530462 sin IVA (entrega intracomunitaria).
- **Dónde se ve.** `SAP/OINV.csv`/`ORIN.csv`, mail K09 en inglés (`OL/joerg.hofmann@…`, con los PDF adjuntos).
- **Respuesta correcta.** La venta es una sola (EUR 50.351,50 netos); no sumar 2530445 y 2530462.
- **Respuesta ingenua.** Contar dos ventas o reportar EUR 9.566,79 de IVA cobrado a Brno.

## V9. Bonus anual Brennwald 2025

- **Qué es.** Brennwald supera los 7 M EUR en 2025: bonus del 2 % por nota de crédito 2640003 (12.02.2026), confirmado en el Nachtrag 4.
- **Dónde se ve.** `SP/Verträge/Kunden/Brennwald Automotive/Brennwald_Nachtrag4_Preise2026_Bonus2025_unterschrieben.pdf`, `SAP/ORIN.csv`.
- **Respuesta correcta.** **EUR 161.060,55** netos (2 % de 8.053.027,74). Las ventas 2025 de Brennwald son 8.053.027,74 antes del bonus.
- **Respuesta ingenua.** Restar el bonus de las ventas 2025 (la nota es de 2026).

## V10. Acuerdo de calidad de Hessler vencido

- **Qué es.** El contrato marco con Hessler se prorroga hasta el 31.03.2028 (Nachtrag 3, 10.03.2026), pero el acuerdo de calidad QSV-2023-002 vence el 31.03.2026 y nadie lo renueva.
- **Dónde se ve.** `SP/Verträge/Kunden/Hessler Fahrzeugtechnik/QSV_Hessler_2023_unterschrieben.pdf` y `NT3 RV Hessler (10.03.2026).pdf`.
- **Respuesta correcta.** Desde el 01.04.2026 Hessler no tiene QSV vigente.
- **Respuesta ingenua.** "Todo vigente hasta 2028".
