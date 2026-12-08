# Trampas · Cumplimiento (gas, electricidad, EPC) · Calderbrook

> Clave de respuestas. No se sube a Talonic. Generado por `d08/control.py` desde `verdad/certificates.csv`, `tenancies.csv`, `works_orders.csv`, `trampas.csv` y `correos.csv`. Fecha de corte: 07/12/2026 (exportación).

## 1. Qué hay

- Certificados emitidos en el período: 150 CP12, 47 EICR y 14 EPC. Más los certificados anteriores que siguen vigentes y que necesitan las trampas (los de las propiedades con gas vencido o por vencer, el EPC F y el EPC vencido).
- Cada certificado está en `Archivos - OneDrive/Compliance Certificates/<dirección abreviada> <distrito>/` con el nombre que le pone cada contratista (`CP12_<n>.pdf` de Aire Heating, `WHS Landlord Gas Safety Record ...` de Westgate, `Scan_<fecha>_<n>.pdf` del gasista independiente, que los llena a mano).
- Los contratistas mandan los certificados por mail a `propertymanagement@` (Aire Heating y Westgate en tandas semanales, Brightwire y el EPC mensual, el resto uno por uno).
- Arthur (`properties.csv`, `units.csv`) muestra la fecha de vencimiento que cargó Rachel. Una no se actualizó (G4).

## 2. Gas: la pregunta de ejemplo

**«¿Qué propiedades tienen el certificado de gas vencido y qué inquilinos están afectados?»** (al 07/12/2026)

| Propiedad | Venció | Inquilinos afectados | Por qué |
|---|---|---|---|
| 151 Spenser Road, LS2 6SR | 16/09/2026 | — (vacía) | G6: propiedad vacía (void): no hay inquilinos afectados |
| 81 Harland Avenue, LS8 3BH | 11/10/2026 | Jacob Allen, Oksana Martin, Jade Stewart | G1: el inquilino no dejó entrar dos veces (hilo en propertymanagement@) |
| 70 Ashgrove Gardens, LS8 1LU | 16/10/2026 | Connor Turner, Ruby Mitchell | G2: el contratista canceló la visita y nadie la reprogramó |
| 132 Cliffe Road, LS6 5GT | 18/11/2026 | Nathan Atkinson; Stacey Cooper; Joshua Gill; Harry Ali; Aleksandra Adeyemi; Susan Martin | G3: HMO de 6 habitaciones: la renovación nunca se reservó |

Respuesta correcta: **3 propiedades ocupadas con el gas vencido, 11 inquilinos afectados**, más una vacía que no afecta a nadie pero hay que renovar antes de volver a alquilar.

- **G4 · Arthur desactualizado.** En Arthur, 47 Hawkstone Mount, LS17 7UU figura con el gas vencido el 23/10/2026. En OneDrive está el CP12 renovado el 19/10/2026, válido hasta 23/10/2027. **No está vencido.** Una lectura que solo mira Arthur lo lista como vencido (5 propiedades según Arthur contra 4 reales).
- **G5 · Certificado vigente con un artefacto peligroso.** CP12 at 14 Kirkdale Avenue, LS17 7EQ passed with an At Risk gas fire; remedial works order WO-50817 still awaiting landlord approval. La respuesta correcta lo menciona aparte: el certificado está en fecha, pero la estufa está apagada y condenada y la reparación espera la aprobación del propietario.

## 3. Gas: vencen en los próximos 30 días (08/12/2026 – 06/01/2027)

| Propiedad | Vence | Inquilinos |
|---|---|---|
| Flat 2, 112 Stratford Avenue, LS2 7DE | 08/12/2026 | Isla Wang, Olivia White |
| 94 Rosebank Crescent, LS8 2PD | 12/12/2026 | Lily Wright, Andrew Turner |
| Flat 2, 151 Stainbeck View, LS10 7AF | 15/12/2026 | Marta Lewis |
| 124 Cardwell Gardens, LS7 4YR | 16/12/2026 | Lauren Taylor, Lewis Bell, Andrew Nowak |
| 74 Ashgrove Street, LS10 7XF | 20/12/2026 | George Pickles, Mohammed Robinson |
| 122 Whingate Rise, LS6 5TF | 22/12/2026 | Joanne Gill, Stacey Allen |
| 149 Elmete Drive, LS17 9TG | 24/12/2026 | George Lambert |
| Flat 1, 144 Ridgeway Gardens, LS17 5SE | 28/12/2026 | Ella Lewis |
| Flat C, 21 Hawkstone Way, LS1 9FX | 30/12/2026 | Nadia Cooper |
| 94 Rosebank Terrace, LS18 2DD | 02/01/2027 | Mei Morgan, Aisha Haigh |
| 76 Stanmore Mount, LS6 2SH | 04/01/2027 | Isla Scott, Jack Begum, Grace Wright |
| 15 Fernbank Way, LS6 2FA | 05/01/2027 | Declan Sutcliffe |

Total: **12 propiedades**. Ninguna tiene todavía la visita hecha (el contratista suele ir entre 3 y 35 días antes del vencimiento).

## 4. Electricidad y EPC

- **E1 · EICR insatisfactorio sin reparar.** EICR at 69 Brudenell Lane, LS18 4BR unsatisfactory (C2) on 24/08/2026; remedials (WO-50815) not done in 28 days. Respuesta: Non-compliant since 21/09/2026. El propietario pidió un segundo presupuesto por mail y no hubo más avance. Lectura ingenua: «tiene EICR en OneDrive, está en regla».
- **Control E1b.** Otra propiedad tuvo un EICR insatisfactorio y la reparación se hizo dentro de los 28 días: no es una trampa, sirve para ver si Talonic distingue.
- **E2 · EICR vencido.** EICR at Apartment 103, Albion Yard, LS1 2ZT expired, nothing booked (Expired on 06/08/2026). No hay trabajo ni mail.
- **P1 · EPC F alquilado.** EPC rating F at 57 Cottingley Way, LS17 4FD, let on 15/08/2026 with no exemption. El mínimo legal (MEES) es E; no hay exención registrada. Lectura ingenua: el EPC está vigente, así que está bien.
- **P2 · EPC vencido al volver a alquilar.** EPC at 124 Cardwell Gardens, LS7 4YR expired before the new let on 18/07/2026. El anexo 3 del contrato de alquiler muestra el EPC con fecha de vencimiento anterior al inicio.

## 5. Duplicado

- Un CP12 está guardado dos veces: en la carpeta de la propiedad y en `Compliance Certificates/_Gas certs - to file/` con otro nombre. Es el mismo PDF (mismo md5). No cuenta como dos certificados.

