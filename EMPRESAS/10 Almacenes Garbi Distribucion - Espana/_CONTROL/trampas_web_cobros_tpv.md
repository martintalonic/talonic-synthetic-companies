# Trampas y datos para validar · Tienda web, cobros y TPV · Garbí

> Clave de respuestas. No se sube a Talonic. Generado por `d10/trampas.py` desde `verdad/`.

## 1. Nombres distintos en cada sistema

La misma tienda es el nombre comercial en PrestaShop (`company`), la razón social en Holded (en mayúsculas si es sociedad) y el ordenante en el banco (muchas veces el dueño como persona). Ejemplos:

| Código | PrestaShop | Holded | Banco |
|---|---|---|---|
| C017 | Drogueria Serra | DROGUERIA SERRA S.L.U. |  |
| C012 | Drogueria Planas | DROGUERIA PLANAS S.L. | DROGUERIA PLANAS S.L. |
| C007 | Drogueria Casas | Carme Casas Vidal | CARME CASAS VIDAL |
| K03 | Ferreterías del Ebro | FERRETERÍAS UNIDAS DEL EBRO, S. COOP. | FERRETERÍAS UNIDAS DEL EBRO, S. COOP. |

C017 (Drogueria Serra S.L.U.) paga siempre desde la cuenta personal del dueño.

## 2. Trampas

### B-DOBLE · Pedido web facturado dos veces

Pedido YGBONSSZT (Hogar y Cocina Zaragoza, C123), enviado el 03/08/2026: el conector emitió F2026-1152 y el 24/08 Núria emitió a mano F2026-1241 (hilo H04: Carla dice que el cliente «no encuentra la factura»). Importe duplicado: 2.091,51 €. La manual queda pendiente de cobro en Holded.

### B-SINFACTURA · Pedido enviado y entregado sin factura

Pedido XRKUMCWMX (Basar Vic, C086), 2.954,10 € netos, enviado el 02/10/2026. La tienda cambió su NIF a una S.L. (hilo H07) y el conector falló sin avisar. Está en PrestaShop (estado Entregado), en el albarán y en el manifiesto; no está en Verifactu ni en Holded.

### RE-1 · Recargo de equivalencia cobrado a una sociedad

Drogueria Planas S.L. (C012, NIF B17465865) es S.L. y no debería llevar recargo, pero está en el grupo «Mayorista RE» de PrestaShop: 5 facturas con recargo por 464,66 €.

### RE-2 · Autónomo sin recargo desde el 13/07

Carme Casas Vidal (Drogueria Casas, C007) es autónoma en recargo de equivalencia. El 13/07 cambió sus datos en la web (hilo H03) y quedó en el grupo «Mayorista» (`ps_customer.id_default_group = 4`, `date_upd` 13/07). 2 facturas anteriores llevan recargo; las 5 posteriores no: recargo no repercutido 515,86 €.

F2026-1106, F2026-1200, F2026-1366, F2026-1523, F2026-1620

### COB-IMPAGO · Clientes a crédito que dejan de pagar

| Cliente | Facturas impagas | Importe |
|---|---|---:|
| C029 Llar i Cuina Fàbregas | F2026-1256, F2026-1407, F2026-1530, F2026-1683 | 12.294,93 € |
| C039 Ferreteria Vic Ramos | F2026-1264, F2026-1457, F2026-1593, F2026-1702 | 11.482,30 € |
| C040 Parament de la Llar Manresa Rovira | F2026-1313, F2026-1469, F2026-1604 | 9.028,53 € |

Núria les reclama por mail (hilos REM-C029/C039/C040).

### TPV-COMISION · Comisión del TPV por encima del contrato

Contrato (escaneado en `Banco y TPV/TPV/Contrato TPV virtual firmado 2024.pdf`): 0,40% con mínimo 0,05 €, y cualquier cambio requiere aceptación expresa. El banco avisó el 2/7 (hilo H02) y desde el 1/9 liquida al 0,60%. Nadie aceptó.

| Mes | Cobrado de más |
|---|---:|
| 2026-09 | 350,24 € |
| 2026-10 | 424,44 € |
| 2026-11 | 434,85 € |
| **Total** | **1.209,53 €** |
