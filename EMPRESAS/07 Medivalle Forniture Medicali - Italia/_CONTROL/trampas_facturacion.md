# Trampas · Facturación, cobros y proveedores · Medivalle

> Clave de respuestas. No se sube a Talonic. Generado por `d07/trampas.py` desde `_CONTROL/verdad` (`fatture_attive*.csv`, `sdi_notifiche.csv`, `incassi*.csv`, `fatture_passive*.csv`, `differenze_*.csv`, `scadenzario_clienti_30_11.csv`).

## 1. Factura rechazada por el SdI y reemitida con otro número

- La 269/PA del 07/07/2026 al Policlinico Felsineo se mandó el 07/07/2026 con código de oficina **GWMW08**. El correcto es **GWMWM8**.
- El SdI la rechazó con una NS (error 00311). Se reemitió como **272/PA** el 10/07/2026, con las mismas líneas: EUR 14.682,70 netos.
- **Dónde se ve.** `Facturacion - FatturaPA SdI/Fatture attive/2026-07/`: `IT04182730376_010GE.xml` + `_NS_001.xml` y `IT04182730376_010RY.xml` + RC/DT. El vencimiento de TeamSystem solo tiene la 272/PA.
- **Lectura ingenua.** Sumar las dos (doble facturación) o creer que hay un hueco en la numeración.

## 2. Factura rechazada por el hospital (EC02) y su reemplazo

- La 313/PA del 04/09/2026 a Santa Viviana salió sin la referencia a la orden NSO. El hospital la rechazó con NE EC02 y además por PEC el 14/09/2026.
- Medivalle emitió la nota de crédito **14/NC** y la nueva factura **324/PA** el 16/09/2026, por EUR 34.746,68 netos.
- Para el cobro cuenta solo la 324/PA.

## 3. Precio facturado por encima del adjudicado (G4, AUSL Pianura Estense)

- Desde el 01/09/2026 las facturas del lote 1 de suturadoras (CIG en `contratti_pa.csv`) llevan **+3 %** (aumento de Haverford).
- La revisión de precios se pidió por PEC el 18/06/2026 y fue **rechazada** por PEC el 22/09/2026: variación ISTAT por debajo del umbral del 5 %.
- Medivalle siguió facturando el precio revisado. Sobrefacturado: **EUR 11.430,00** en 4 facturas:

  - 322/PA del 10/09/2026: EUR 4.749,60
  - 354/PA del 21/10/2026: EUR 1.749,00
  - 366/PA del 13/11/2026: EUR 2.578,20
  - 375/PA del 19/11/2026: EUR 2.353,20

- **Por qué nadie lo corrigió.** El 01/09 Chiara le dice a Giulia por mail que aplique los precios nuevos, porque la instancia "è partita a giugno". El rechazo llega después y nadie actualiza TeamSystem.
- **Lectura ingenua.** Comparar contra la lista de precios 2026 o contra la instancia de revisión, en lugar de contra la oferta adjudicada y la determina.

## 4. Facturas de proveedores que no cuadran con el DDT o el precio pactado

| Proveedor | Factura | Artículo | Facturado | Recibido (DDT) | Precio fact. | Precio pactado | Diferencia | Qué pasa |
|---|---|---|---:|---:|---:|---:|---:|---|
| M01 | 4475/E | MV-AGC-2025 | 30.850 | 30.350 | 0.3712 | 0.3712 | EUR 185,60 | quantità fatturata > quantità consegnata |
| M03 | 2368 | MV-SIR-1000 | 249.800 | 249.800 | 0.0518 | 0.0475 | EUR 1.074,14 | prezzo fatturato > prezzo del listino acquisti 2026 |
| M02 | FT981 | MV-PLC-3508 | 10 | 0 | 141.3600 | 141.3600 | EUR 1.413,60 | riga fatturata con un DDT mai ricevuto (merce non consegnata) |
| M02 | FT981 | MV-VSP-6545 | 20 | 0 | 35.8400 | 35.8400 | EUR 716,80 | riga fatturata con un DDT mai ricevuto (merce non consegnata) |
| M04 | RE-260448 | MV-TEL-KIT2 | 30 | 0 | 18.4440 | 18.4440 | EUR 553,32 | riga fatturata ma non presente nel DDT (back-order, consegnata e fatturata di nuovo a ottobre) |

- Total en disputa: **EUR 3.943,46**. Las cuatro facturas están retenidas en el vencimiento de proveedores ("SI - IN VERIFICA").
- **Dónde se ve.**
  - Valtrebbia, Arnoldi y Orthelia: XML/p7m en `Fatture passive/`.
  - Steriltex: PDF en `Fornitori UE (PDF via e-mail)/Steriltex/` y su TD18.
  - Los DDT del proveedor: `Archivos - Server/Logistica/DDT fornitori (scansioni)/`.
  - Las cantidades recibidas: `Movimenti di magazzino` (causal CAR).
  - Los precios pactados: `Listino acquisti 2026.xlsx`.
- Orthelia cita un DDT que nunca llegó. Steriltex factura en septiembre 30 kits que mandó y volvió a facturar en octubre.

## 5. Split payment: los hospitales pagan "menos"

- Los entes públicos pagan solo el imponible: el IVA lo ingresan al Estado (art. 17-ter DPR 633/72).
- IVA de facturas a entes públicos en el período (neto de notas de crédito): **EUR 1.020.871,71**, que Medivalle nunca cobra.
- Lectura ingenua: ver cada cobro de hospital como pago parcial.

## 6. Ri.Ba. impagada y cliente que dejó de pagar (RSA Il Glicine)

- La Ri.Ba. de la factura 688/FV (EUR 7.556,66, vence 30/09/2026) volvió impagada.
  - Mail del banco a `amministrazione@` del 05/10.
  - PEC de Medivalle del 07/10.
  - Respuesta de la RSA, que espera el pago de la Región.
- Desde agosto la RSA no pagó nada. Deuda al 30/11: **EUR 36.720,26**.

## 7. Facturas que el SdI no pudo entregar (San Vitale)

- La Fondazione San Vitale tiene código 0000000 y no tiene PEC. Las 7 facturas y notas de crédito del período terminan en **MC** (mancata consegna).
- Medivalle le manda copia por mail desde `amministrazione@`. No es un error de envío: la factura existe y es válida.

## 8. Cuentas por cobrar vencidas hace más de 60 días al 30/11/2026

- P03 AUSL Pianura Estense: EUR 64.917,12
- C07 RSA Il Glicine: EUR 7.556,66
- Total: **EUR 72.473,78** en 2 facturas (`scadenzario_clienti_30_11.csv`). Los entes públicos se miden sobre el imponible (split payment).
