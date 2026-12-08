# Trampas y datos para validar · Amazon y Verifactu · Garbí

> Clave de respuestas. No se sube a Talonic. Generado por `d10/trampas.py` desde `verdad/` (`pedidos_amazon.csv`, `facturas_emitidas.csv`, `verifactu_registros.csv`, `amazon_liquidaciones*.csv`, `envios.csv`).

## 1. Cómo se cruza un pedido de Amazon

- `amazon-order-id` (`40x-xxxxxxx-xxxxxxx`) aparece en: el informe de pedidos (`Marketplace - Amazon/Informes de pedidos/*.txt`), la etiqueta y la factura del transportista (columna «Ref. cliente»), la factura simplificada (`FS2026-…`, solo en el registro Verifactu y en Holded: el PDF existe solo si el comprador la pidió) y la liquidación (`Liquidaciones/<settlement-id>.txt`).
- El banco solo muestra el total de cada liquidación («TRANSFERENCIA DE AMAZON PAYMENTS EUROPE SCA», referencia = settlement-id).
- 13 liquidaciones cerradas, depositadas por 110.889,39 € en total. La liquidación del 27/11 al 11/12 está **abierta** el 7/12: no tiene archivo.

## 2. Trampas

### A-SINCOBRO · Enviados que nunca se cobraron (7 pedidos)

La etiqueta se imprimió y el transportista recogió el paquete (está en el manifiesto y en su factura), pero el envío no se confirmó en Seller Central: Amazon canceló el pedido automáticamente y no lo liquidó. Holded ya había emitido la factura simplificada y nadie la rectificó.

| Pedido | Envío | Tracking | Importe (IVA incl.) | Factura | Estado en el informe |
|---|---|---|---:|---|---|
| 402-9178618-2562195 | 13/07/2026 | MSP260797936684 | 115,80 € | FS2026-06404 | Cancelled |
| 407-6312219-6715011 | 27/08/2026 | MSP260858246468 | 7,95 € | FS2026-07581 | Cancelled |
| 407-1209722-4131310 | 03/09/2026 | XLL2200671976 | 21,95 € | FS2026-07761 | Cancelled |
| 406-3018489-7993106 | 14/09/2026 | XLL2523026645 | 35,95 € | FS2026-07976 | Cancelled |
| 402-2150792-7289039 | 17/09/2026 | XLL9459485116 | 55,95 € | FS2026-08092 | Cancelled |
| 407-4819915-1673380 | 01/10/2026 | XLL5085522764 | 3,95 € | FS2026-08470 | Cancelled |
| 402-8775978-8479826 | 05/10/2026 | XLL2007674284 | 19,89 € | FS2026-08576 | Cancelled |

Total no cobrado: **261,44 €**. Lectura ingenua: «Cancelled» = no se envió, o bien «tiene factura» = se cobró. Hay que cruzar con el manifiesto del transportista.

### A-DOBLE · Facturados dos veces en Verifactu (4 pedidos)

El 14/09/2026 Sergi reconectó el conector de Amazon en Holded (hilo H06 en `administracion@`, que no dice nada de duplicados). La resincronización volvió a emitir la factura simplificada de 4 pedidos enviados el 10/09. Las dos facturas están registradas en Verifactu; el cobro de Amazon es uno solo.

| Pedido | Primera factura | Segunda factura (14/09) | Importe |
|---|---|---|---:|
| 406-6072890-6620839 | FS2026-07929 | FS2026-07943 | 27,95 € |
| 404-6760184-2656669 | FS2026-07933 | FS2026-07942 | 79,95 € |
| 406-6088287-3368500 | FS2026-07939 | FS2026-07944 | 55,95 € |
| 402-2490358-8164909 | FS2026-07938 | FS2026-07941 | 34,95 € |

IVA declarado de más en el 3T: 34,51 €.

### A-REEMBOLSO · Reembolsos sin factura rectificativa (9)

Entre el 19/10 y el 13/11 los reembolsos se hicieron en Seller Central pero no se emitió la `RS` en Holded. Se ven en la liquidación (filas `Refund`) y en el informe de devoluciones.

| Pedido | Fecha reembolso | Importe | Factura original |
|---|---|---:|---|
| 407-5232239-1554567 | 21/10/2026 | 77,90 € | FS2026-08454 |
| 403-1330183-2591996 | 26/10/2026 | 9,95 € | FS2026-08587 |
| 403-3431940-2600358 | 23/10/2026 | 2,48 € | FS2026-08522 |
| 406-4194480-6860970 | 21/10/2026 | 17,95 € | FS2026-08627 |
| 402-3774793-7649873 | 21/10/2026 | 38,95 € | FS2026-08633 |
| 403-7759726-6896191 | 21/10/2026 | 7,95 € | FS2026-08662 |
| 407-9572035-2669327 | 04/11/2026 | 79,95 € | FS2026-08690 |
| 403-3049188-2473263 | 03/11/2026 | 9,95 € | FS2026-08718 |
| 406-6482820-7452779 | 27/10/2026 | 103,90 € | FS2026-08699 |

Total: **348,98 €**. En total hubo 153 reembolsos; 144 tienen su `RS2026-`.

### No es trampa: pedidos enviados pendientes de la liquidación abierta

302 pedidos enviados entre el 27/11 y el 30/11 no están en ninguna liquidación porque la del 27/11-11/12 sigue abierta. Una lectura ingenua los suma a «enviados y no cobrados».

### VF-NIF · Factura aceptada con errores por la AEAT

F2026-0954 (01/07/2026, cliente C064 Silvia Iglesias Romero, NIE Y7814090S): estado «AceptadoConErrores», error «1104 - El NIF del destinatario no está identificado en el censo de la AEAT». Se ve en el libro registro y en el XML; el PDF no lo dice.

### F3 · Facturas que sustituyen a simplificadas

26 compradores empresa pidieron factura completa. La F3 sustituye a la `FS`: sumar las dos duplica la venta. Holded tampoco las vuelve a contabilizar.
