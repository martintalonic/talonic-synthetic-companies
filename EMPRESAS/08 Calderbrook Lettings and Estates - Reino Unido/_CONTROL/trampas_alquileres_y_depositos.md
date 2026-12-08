# Trampas · Alquileres y depósitos · Calderbrook

> Clave de respuestas. No se sube a Talonic. Generado por `d08/control.py` desde `rent_reviews.csv`, `tenancies.csv`, `deposits.csv`, `rent_transactions.csv`, `client_bank.csv` y `correos.csv`.

## 1. Qué hay

- 69 avisos de Section 13 (Form 4A) servidos entre junio y noviembre, en `Archivos - OneDrive/Rent Reviews/Section 13 notices 2026/`. El 60% se mandó por mail desde `propertymanagement@`; el resto por correo postal (solo queda la copia en OneDrive).
- Desde el 01/05/2026 (Renters' Rights Act) todos los contratos son periódicos: el aumento exige Form 4A con al menos dos meses de aviso, empieza el día de pago y no puede repetirse antes de 52 semanas.
- 94 alquileres nuevos en el período: cada uno con su contrato firmado (OneDrive) y el mail de bienvenida con el contrato adjunto.
- Los depósitos se protegen en SafeHold (esquema custodial ficticio): certificado y prescribed information en `Deposit Protection/2026/`.

## 2. Aumentos de alquiler

- **R1 · S13-0010 · 53 Rosebank Close, LS6 4ZT (Karen Harrison, Karen Wood, Adam Campbell, Fatima Mahmood).** notice £1710 from 16/09/2026; Arthur £1735; tenant pays £1710; Arthur updated with a different figure from the notice served.
  - Correcto: la renta es £1,710.00 desde 16/09/2026 (el aviso y la aprobación del propietario por mail lo dicen). Arthur carga £1,735.00, así que muestra un atraso falso de £25.00 por mes.
- **R2 · S13-0017 · 124 Moorfield Street, LS2 3UY (Bilal Sharma, Ioana Stewart).** notice £1435 from 05/08/2026; Arthur £1435; tenant pays £1340; invalid: Less than two months' notice (51 days).
  - Correcto: el aviso es inválido (servido el 15/06/2026, efectivo el 05/08/2026); la renta sigue en £1,340.00. El inquilino sigue pagando eso y Arthur lo muestra como atraso.
- **R3 · S13-0027 · Apartment 68, Tower Works Lofts, LS11 5ER (Nadia Martin).** notice £565 from 08/09/2026; Arthur £565; tenant pays £565; invalid: Previous increase took effect on 08/01/2026: less than 52 weeks.
  - Correcto: inválido, porque el aumento anterior fue el 08/01/2026. El inquilino paga igual el nuevo monto: le están cobrando de más desde la fecha efectiva.
- **R4 · S13-0039 · 7 Ridgeway Terrace, LS8 6AF (Jack Hall, Phoebe Cooper).** notice £1000 from 15/08/2026; Arthur £1000; tenant pays £970; Tenant objected; landlord agreed £970 by email; Arthur not updated.
  - Correcto: £970.00 desde 15/08/2026, acordado por mail (hilo en `propertymanagement@`). Arthur sigue con £1,000.00 y muestra un atraso de £30.00 por mes.

- **A1 · Contrato vs Arthur.** Tenancy agreement TNC-74047 says £840 a month; Arthur charges £795 (Apartment 74, Bridgewater Place West, LS11 5FU). El mail de bienvenida dice lo mismo que el contrato. Correcto: la renta pactada es £840.00.

## 3. Depósitos

- **D1 · TNC-74302 · Flat B, 57 Hollin Grove, LS18 7WB (Joanne Phillips):** recibido el 25/06/2026, protegido el 05/08/2026 (día 41). Fuera del plazo legal de 30 días.
- **D2 · TNC-74170 · 105 Coniston Gardens, LS4 1JE (Oliver Kaur, Graham Zielinski):** recibido el 20/07/2026 con el primer mes (£1,740.00); nunca se pagó a SafeHold: el dinero sigue en la client account y no hay certificado.
- **D3 · TNC-74018 · 121 Hanover Rise, LS6 5WD (Owen Dobson, Aryan Mahmood, Matthew O'Brien):** hay certificado, pero nunca se entregó la prescribed information: el mail de accounts@ solo adjunta el certificado.
- **D4 · TNC-74392 · Flat 3, 122 Ashgrove Street, LS10 7XF (Adam Sharma):** depósito de £1,585.00, por encima del tope de cinco semanas de renta.
- **D5 · TNC-74311 · 51 Silverdale Road, LS6 9GE (Harry Kaur, Susan Kowalska):** se recibieron £1,770.00 pero el certificado protege £1,670.00: £100 sin proteger, que siguen en la client account.

Lectura ingenua: «todos los depósitos del período están protegidos» (Arthur muestra fecha de registro para todos salvo D2).

