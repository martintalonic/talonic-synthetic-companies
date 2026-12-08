# Trampas · Regulatorio, lotes y certificados · Medivalle

> Clave de respuestas. No se sube a Talonic. Generado por `d07/trampas.py` desde `_CONTROL/verdad` (`certificati.csv`, `lotti.csv`, `lotti_certificato_critico.csv`, `fsca*.csv`, `differenze_lotto_fattura_ddt.csv`, `validita_residua_insufficiente.csv`) y desde los `*_documentos.csv` de la corrida de DATOS. Fecha de referencia: 07/12/2026.

## 1. Lotes vendidos después del vencimiento del certificado (Orthelia, tornillos)

- **Qué es.** El certificado CME-MDR-2981-0291 (CertiMed Europa, ON 2981) de los tornillos de osteosíntesis de Orthelia venció el **30/09/2026** y no se renovó. Medivalle siguió recibiendo y despachando tornillos (MV-VCO-3514, 3520, 4530, MV-VSP-6545) a hospitales.
- **Dónde se ve.** El PDF del certificado en `Archivos - Server/Qualità e Regolatorio/Certificazioni CE-MDR/Orthelia/`; los DDT de octubre y noviembre en `Logistica/DDT emessi/`; las facturas XML (lote en `AltriDatiGestionali`); `Anagrafica articoli e lotti.xlsx`.
- **Respuesta correcta.** 11 lotes en 50 líneas de DDT después del 30/09/2026, todos a hospitales (IRCCS Villa Aldrovandi y tres casas de cura). Dos lotes (marcados) llegaron a Medivalle **después** del vencimiento: ni siquiera estaban introducidos en el mercado antes. Las placas de Orthelia **no** están afectadas: tienen otro certificado (CRT-04, válido hasta 19/05/2029).

| Artículo | Lote | Recibido | Clientes | DDT | Unidades |
|---|---|---|---|---|---:|
| MV-VCO-3514 | OR-2605-317 | 03/06/2026 | C01 Villa Ginestre, C13 Centro Ortopedico Emiliano, P05 Villa Aldrovandi | 3346, 3355, 3365 | 2.185 |
| MV-VCO-3514 | OR-2606-128 | 16/07/2026 | P05 Villa Aldrovandi | 3365 | 2.074 |
| MV-VCO-3514 | OR-2608-247 | 31/08/2026 | C01 Villa Ginestre, C13 Centro Ortopedico Emiliano, C15 Lambertini, P05 Villa Aldrovandi | 3365, 3373, 3386, 3400, 3405, 3421, 3426, 3431 | 6.230 |
| MV-VCO-3514 | OR-2609-371 **(recibido después del vencimiento)** | 02/10/2026 | C01 Villa Ginestre, C13 Centro Ortopedico Emiliano, C15 Lambertini | 3431, 3435, 3436 | 505 |
| MV-VCO-3520 | OR-2606-184 | 16/07/2026 | C01 Villa Ginestre, C13 Centro Ortopedico Emiliano, C15 Lambertini, P05 Villa Aldrovandi | 3346, 3350, 3355, 3373, 3386, 3400, 3405, 3421, 3426 | 3.485 |
| MV-VCO-3520 | OR-2608-322 | 16/09/2026 | P05 Villa Aldrovandi | 3426 | 719 |
| MV-VCO-3520 | OR-2609-109 **(recibido después del vencimiento)** | 02/10/2026 | C01 Villa Ginestre, C13 Centro Ortopedico Emiliano, C15 Lambertini, P05 Villa Aldrovandi | 3426, 3431, 3435, 3436 | 2.353 |
| MV-VCO-4530 | OR-2606-126 | 16/07/2026 | C01 Villa Ginestre, C13 Centro Ortopedico Emiliano, C15 Lambertini, P05 Villa Aldrovandi | 3346, 3350, 3355, 3365, 3373, 3400, 3405, 3421, 3426, 3431, 3435 | 5.109 |
| MV-VCO-4530 | OR-2608-186 | 16/09/2026 | C13 Centro Ortopedico Emiliano, C15 Lambertini | 3435, 3436 | 210 |
| MV-VSP-6545 | OR-2605-256 | 03/06/2026 | C13 Centro Ortopedico Emiliano, P05 Villa Aldrovandi | 3355, 3373, 3381 | 178 |
| MV-VSP-6545 | OR-2607-291 | 04/08/2026 | C13 Centro Ortopedico Emiliano, P05 Villa Aldrovandi | 3381, 3386, 3400, 3426, 3435 | 902 |

- **Lectura ingenua.** "Orthelia tiene un certificado válido" (mirando el de las placas, el registro de Elena, que dice 30/09/2027, o el mail de Orthelia del 08/09, que dice que "resta valido").

## 2. Certificados que vencen en los próximos 60 y 90 días

- **≤ 60 días.** Haverford, suturadoras y cargas, SNB-MDR-2917-00731, vence el **31/01/2027** (55 días). 15 lotes vendidos en el período:

| Artículo | Lote | Recibido | Clientes | DDT | Unidades |
|---|---|---|---|---|---:|
| MV-STA-CIR28 | HSL-P40735 | 20/04/2026 | P03 AUSL Pianura Estense | 3145 | 156 |
| MV-STA-CIR28 | HSL-P40841 | 07/08/2026 | C04 Santa Liberata, P03 AUSL Pianura Estense | 3358, 3360, 3396, 3406, 3425 | 258 |
| MV-STA-CIR28 | HSL-P42376 | 18/05/2026 | C04 Santa Liberata, C05 Villa Mirasole, C09 Villa Fiorita, P03 AUSL Pianura Estense | 3145, 3149, 3220, 3231, 3233, 3271, 3280, 3289, 3301, 3303, 3334, 3338, 3358 | 660 |
| MV-STA-CUT | HSL-P42023 | 18/05/2026 | C01 Villa Ginestre, C02 Villa dei Gelsi, C10 Day Surgery Modena (no hospital), C12 Villa Tamerici, C15 Lambertini | 3155, 3177, 3194, 3199, 3204, 3218, 3228, 3246, 3277, 3283, 3299, 3310 | 888 |
| MV-STA-CUT | HSL-P44288 | 07/07/2026 | C01 Villa Ginestre, C02 Villa dei Gelsi, C10 Day Surgery Modena (no hospital), C12 Villa Tamerici, C15 Lambertini | 3310, 3319, 3320, 3326, 3362, 3371, 3377, 3391, 3405, 3407, 3421, 3427, 3431, 3432, 3434 | 948 |
| MV-STA-CUT | HSL-P44875 | 20/04/2026 | C01 Villa Ginestre, C10 Day Surgery Modena (no hospital), C15 Lambertini | 3135, 3150, 3155 | 264 |
| MV-STA-LIN60 | HSL-P40978 | 07/08/2026 | C02 Villa dei Gelsi, C04 Santa Liberata, C05 Villa Mirasole, C09 Villa Fiorita, C12 Villa Tamerici, P03 AUSL Pianura Estense | 3297, 3299, 3303, 3310, 3320, 3330, 3354, 3358, 3362, 3366, 3375, 3377, 3389, 3407, 3411, 3433, 3434 | 624 |
| MV-STA-LIN60 | HSL-P45155 | 18/05/2026 | C02 Villa dei Gelsi, C04 Santa Liberata, C05 Villa Mirasole, C09 Villa Fiorita, C12 Villa Tamerici, P03 AUSL Pianura Estense | 3168, 3183, 3196, 3200, 3209, 3230, 3231, 3242, 3243, 3256, 3263, 3273, 3289, 3297 | 1.092 |
| MV-STA-LIN60 | HSL-P48235 | 20/04/2026 | C02 Villa dei Gelsi, C04 Santa Liberata, P03 AUSL Pianura Estense | 3130, 3131, 3149, 3168 | 234 |
| MV-STA-RIC60B | HSL-P41386 | 07/08/2026 | C02 Villa dei Gelsi, C05 Villa Mirasole, C09 Villa Fiorita, C12 Villa Tamerici, P03 AUSL Pianura Estense | 3369, 3389, 3411, 3414, 3416, 3420, 3434 | 1.632 |
| MV-STA-RIC60B | HSL-P44235 | 20/04/2026 | C02 Villa dei Gelsi, C04 Santa Liberata, C05 Villa Mirasole, C09 Villa Fiorita, P03 AUSL Pianura Estense | 3131, 3140, 3141, 3149, 3168, 3183 | 696 |
| MV-STA-RIC60B | HSL-P48469 | 18/05/2026 | C02 Villa dei Gelsi, C05 Villa Mirasole, C09 Villa Fiorita, C12 Villa Tamerici, P03 AUSL Pianura Estense | 3183, 3184, 3200, 3209, 3227, 3231, 3233, 3243, 3263, 3297, 3299, 3310, 3319, 3328, 3354, 3362, 3369 | 3.396 |
| MV-STA-RIC60V | HSL-P47096 | 18/05/2026 | C04 Santa Liberata, C05 Villa Mirasole, C09 Villa Fiorita, P03 AUSL Pianura Estense | 3168, 3183, 3196, 3219, 3233, 3263, 3273, 3289, 3297, 3301, 3303, 3328, 3343, 3354 | 2.160 |
| MV-STA-RIC60V | HSL-P47364 | 07/08/2026 | C04 Santa Liberata, C05 Villa Mirasole, C09 Villa Fiorita, P03 AUSL Pianura Estense | 3358, 3399, 3406, 3411, 3416, 3433 | 804 |
| MV-STA-RIC60V | HSL-P49971 | 20/04/2026 | C04 Santa Liberata, C05 Villa Mirasole, P03 AUSL Pianura Estense | 3130, 3132, 3140, 3141, 3149, 3168 | 528 |

- **61–90 días.** Valtrebbia, catéteres venosos centrales y PICC (clase III), CME-MDR-2981-0412, vence el **28/02/2027** (83 días). 11 lotes vendidos:

| Artículo | Lote | Recibido | Clientes | DDT | Unidades |
|---|---|---|---|---|---:|
| MV-CVC-0516 | VT25G7691 | 20/04/2026 | P02 Policlinico Felsineo | 3166 | 150 |
| MV-CVC-0516 | VT26C5159 | 18/05/2026 | P02 Policlinico Felsineo | 3166, 3224, 3278, 3307 | 460 |
| MV-CVC-0516 | VT26F8001 | 02/07/2026 | P02 Policlinico Felsineo | 3307, 3317, 3372, 3398 | 580 |
| MV-CVC-0516 | VT26H5217 | 16/09/2026 | P02 Policlinico Felsineo | 3398 | 20 |
| MV-CVC-0712 | VT25J8790 | 20/04/2026 | C04 Santa Liberata, C08 Centro Dialisi Emilia (no hospital), P02 Policlinico Felsineo | 3149, 3162, 3163, 3166 | 760 |
| MV-CVC-0712 | VT26D4806 | 18/05/2026 | C04 Santa Liberata, C05 Villa Mirasole, C08 Centro Dialisi Emilia (no hospital), C09 Villa Fiorita, P02 Policlinico Felsineo | 3166, 3169, 3183, 3188, 3221, 3230, 3233, 3252, 3261, 3287 | 2.150 |
| MV-CVC-0712 | VT26F3690 | 16/07/2026 | C04 Santa Liberata, C05 Villa Mirasole, C08 Centro Dialisi Emilia (no hospital), C09 Villa Fiorita, P02 Policlinico Felsineo | 3287, 3301, 3317, 3328, 3330, 3332, 3353, 3358, 3372, 3398, 3403, 3406, 3416, 3420, 3433 | 3.820 |
| MV-CVC-0715 | VT25K8345 | 20/04/2026 | C05 Villa Mirasole, C08 Centro Dialisi Emilia (no hospital), P02 Policlinico Felsineo | 3132, 3141, 3162, 3166 | 790 |
| MV-CVC-0715 | VT26D8997 | 18/05/2026 | C04 Santa Liberata, C05 Villa Mirasole, C08 Centro Dialisi Emilia (no hospital), C09 Villa Fiorita, P02 Policlinico Felsineo | 3166, 3183, 3188, 3196, 3221, 3224, 3230, 3233, 3242, 3252, 3273, 3287, 3289, 3301, 3317, 3328 | 3.240 |
| MV-CVC-0715 | VT26F3330 | 16/07/2026 | C05 Villa Mirasole, C08 Centro Dialisi Emilia (no hospital), C09 Villa Fiorita | 3328, 3330, 3332 | 120 |
| MV-CVC-0715 | VT26K6228 | 13/10/2026 | C04 Santa Liberata, C05 Villa Mirasole, C08 Centro Dialisi Emilia (no hospital), P02 Policlinico Felsineo | 3353, 3358, 3372, 3398, 3420 | 2.230 |

- **Trampa de la ventana.** El brief pide 60 días y Elena (persona A) pregunta por 90: Valtrebbia aparece solo con 90.
- **Lectura ingenua.** Contar como "por vencer" a Arnoldi (certificado MDD con fecha 2024) o a Nordhavn (certificado viejo que vence 15/08/2026), o pedir certificado de los guantes.

## 3. El registro de certificados con una fecha equivocada

- `Archivos - Server/Qualità e Regolatorio/Registro certificati CE-MDR.xlsx` (el registro de Elena) muestra para los tornillos de Orthelia (CRT-03) vencimiento **30/09/2027**. El certificado dice **30/09/2026**. Fuente de verdad: el PDF del organismo notificado.
- Lectura ingenua: confiar en el registro y concluir que no hay nada vencido.

## 4. Certificado MDD "vencido" pero prorrogado (Arnoldi)

- CME-CE-2981-1093 (MDD 93/42/CEE) dice vencimiento 26/05/2024. Está **prorrogado hasta el 31/12/2028** por el Reglamento (UE) 2023/607: carta de CertiMed del 14/03/2024 en la misma carpeta (`Lettera CertiMed proroga 2023-607 cert 1093.pdf`).
- Respuesta correcta: jeringas, agujas, llaves de tres vías y prolongadores de Arnoldi están cubiertos. Lectura ingenua: "certificado vencido desde 2024".

## 5. Certificado viejo reemplazado (Nordhavn)

- En la carpeta de Nordhavn están los dos: el MDD SNB-CE-2917-00218 (vence 15/08/2026) y el MDR SNB-MDR-2917-01164 (emitido 01/08/2026, válido hasta 31/07/2031). Llegó por mail a `qualita@` el 03/08/2026.
- Respuesta correcta: circuitos y filtros cubiertos por CRT-10. Lectura ingenua: "venció en agosto".

## 6. Clase I sin certificado (guantes Lindauer)

- Los guantes de examen (clase I no estéril) no necesitan certificado de organismo notificado: solo declaración de conformidad (DOC-12). No es un faltante.

## 7. Lo que dicen los mails sobre Orthelia

- Mail de Orthelia a `qualita@` del 08/09/2026 (H04): la auditoría de renovación pasó a noviembre y "il certificato resta valido". Es falso desde el 01/10/2026.
- PEC enviada por Elena a Villa Aldrovandi el 22/10/2026 (H09): le manda como "certificati CE in corso di validità" el CRT-03 ya vencido.

## 8. Aviso de seguridad (FSCA) no comunicado a un cliente

- **FSCA-VT-2026-07** (Valtrebbia, 13/10/2026): lotes VT26D8997 y VT26F3330 del CVC 3 lúmenes (MV-CVC-0715).
- Clientes que recibieron esos lotes antes del aviso:

| Cliente | Lotes | Unidades | DDT | Avisado |
|---|---|---:|---|---|
| C04 Santa Liberata | VT26D8997 | 230 | 3196, 3230, 3301 | sí, PEC 15/10/2026 |
| C05 Villa Mirasole | VT26D8997, VT26F3330 | 260 | 3233, 3242, 3328 | sí, PEC 15/10/2026 |
| C08 Centro Dialisi Emilia | VT26D8997, VT26F3330 | 100 | 3221, 3332 | sí, PEC 15/10/2026 |
| C09 Villa Fiorita | VT26D8997, VT26F3330 | 290 | 3183, 3188, 3273, 3289, 3330 | **no** |
| P02 Policlinico Felsineo | VT26D8997 | 2.480 | 3166, 3224, 3252, 3287, 3317 | sí, PEC 15/10/2026 |

- **Respuesta correcta.** C09 Villa Fiorita recibió los lotes y **no fue avisada**: no hay PEC, ni carta en `Comunicazioni ai clienti`, ni fila en el `Registro FSCA e richiami 2026.xlsx`.
- **Por qué pasó.** Elena armó la lista desde las facturas. En la factura de Villa Fiorita figura otro lote (ver §9).
- **Lectura ingenua.** Tomar el registro FSCA o las PEC como lista completa.

## 9. DDT con un lote distinto del de la factura

| Factura | DDT | Cliente | Artículo | Lote en factura | Lote en DDT (real) | Unidades |
|---|---|---|---|---|---|---:|
| 665/FV | 3183 | C09 Villa Fiorita | MV-CVC-0715 | VT25K8345 | VT26D8997 | 40 |
| 360/PA | 3382 | P07 Santa Viviana | MV-CIR-PED | NR2609-08 | NR2607-31 | 820 |

- Lo que vale es el DDT: coincide con los movimientos de almacén (`Movimenti di magazzino`). El primer caso es el que esconde el lote del FSCA.

## 10. Validez residual insuficiente (pliego G3)

- El pliego de medicaciones avanzadas (G3, AUSL Valle del Reno) exige al menos 2/3 de vida útil residual en la entrega.
- DDT 3156 del 18/06/2026: MV-MED-AG10 lote KW2489488 (fabricado 09/07/2024, vence 31/07/2027): **36,5 %** de vida residual, 1.840 unidades.
- DDT 3156 del 18/06/2026: MV-MED-AG15 lote KW2523579 (fabricado 05/05/2025, vence 31/05/2028): **63,5 %** de vida residual, 460 unidades.

## 11. Retiro de lote (Kessler) y devoluciones

- **RICH-KW-2026-03** (09/11/2026): lote KW2658453 de MV-MED-SC10. Desde ese día el lote no se despacha más.
- 13 clientes lo habían recibido. 13 devolvieron unidades (8.370 en total) y recibieron 13 notas de crédito por EUR 20.887,30 netos.
- El 27/11/2026 Medivalle devolvió a Kessler 47.940 unidades (movimiento RFO, `DDT 3999/RF`).

## 12. Lote de reemplazo del FSCA

- El mismo 13/10/2026 Valtrebbia envió un lote nuevo de MV-CVC-0715 para reemplazar los bloqueados (carga urgente en `Movimenti di magazzino`). Desde el 13/10 solo se despacha ese lote y los anteriores no afectados.
