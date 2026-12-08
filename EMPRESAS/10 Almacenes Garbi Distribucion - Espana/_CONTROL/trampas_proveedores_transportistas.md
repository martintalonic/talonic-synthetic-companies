# Trampas y datos para validar · Proveedores y transportistas · Garbí

> Clave de respuestas. No se sube a Talonic. Generado por `d10/trampas.py` desde `verdad/`.

## 1. Subidas de precio (la pregunta de Xavier)

| Proveedor | Desde | Subida | ¿Avisó con tarifa nueva? | Dónde se ve |
|---|---|---|---|---|
| Tèxtils Ribes del Ter, S.L. | 15/09/2026 | 8.0% (sábanas y fundas nórdicas) | no | solo en las facturas: 15 líneas, 7.765,36 € de sobrecoste |
| Ceràmica Bisbal Artesana, S.L. | 01/09/2026 | 6.0% (toda la tarifa) | sí | mail con tarifa 2026-B en `compras@` |
| Plàstics Montcada, S.A. | 01/10/2026 | 4.0% (toda la tarifa) | no | solo en las facturas: 28 líneas, 2.999,40 € de sobrecoste |
| Fundiciones Menaje Ibérica, S.A. | 01/10/2026 | 4.5% (toda la tarifa) | sí | mail con tarifa 2026-B en `compras@` |

Lectura ingenua: comparar solo tarifas da 2 proveedores; los otros 2 subieron sin tarifa nueva y solo se detectan comparando el precio de la factura (en catalán) con el del pedido de compra o la tarifa 2026.

## 2. Facturas de proveedores

- **S-IVA10** · Vidres del Maresme, S.L. factura V-6188 (28/09/2026): dos líneas al 10% de IVA en vez del 21%: IVA de menos 1.126,75 €. Archivo `Facturacion - Verifactu/Recibidas/Vidres del Maresme SL/Vidres Maresme factura V-6188.pdf`.
- **S-CANTIDAD** · Teixits de Cuina Bages, S.L. factura T2026-0200 (20/10/2026): factura 942 uds. de Estovalles antitaques 140x140; el pedido PC-2026-0476 pide 930: 66,96 € de más. Archivo `Facturacion - Verifactu/Recibidas/Teixits de Cuina Bages SL/factura T2026-0200.pdf`.
- **S-PRECIO-PEDIDO** · Cistelleria i Ordre Empordà, S.L. factura 20260081 (03/07/2026): dos líneas un 12% por encima del pedido PC-2026-0479: 361,92 € de más (no hay tarifa nueva). Archivo `Facturacion - Verifactu/Recibidas/Cistelleria i Ordre Empordà SL/DOC20260703_0067.pdf`.
- **S-DUPLICADA** · Plàstics Montcada, S.A. factura 26.1446 de 45.393,80 €: llegó dos veces (la segunda como «RECORDATORI»), se registró dos veces en Holded y se pagó dos veces (26/10/2026).

## 3. Transportistas (la pregunta de Marc)

- **C-DUPLICADO** · TransVallès Express, S.L. factura FV-26/01877 (2026-10): 1 líneas, la misma expedición facturada dos veces: TV26040652. Importe sin IVA 39,52 € (47,82 € con IVA).
- **C-ANULADA** · MesetaPack Envíos Urgentes, S.A. factura MP20260061291 (2026-08): 4 líneas, etiquetas de pedidos de Amazon cancelados antes de la recogida (no están en ningún manifiesto): MSP260891501944, MSP260847548022, MSP260852227922, MSP260816476032. Importe sin IVA 22,18 € (26,84 € con IVA).
- **C-AJENO** · Xpress Llevant Paqueteria, S.L. factura XL-2026-09915 (2026-11): 3 líneas, envíos de otro cliente (trackings que Garbí nunca generó): XLL1446320391, XLL4268540438, XLL3863190451. Importe sin IVA 13,56 € (16,41 € con IVA).

Pista en el correo: Marc lo intuye en H08 para MesetaPack, sin cifras.
