# Trampas · Chorus Pro, proveedores y RR. HH. · 04 Delorme & Vasseur Conseil

> Clave de respuestas. No se sube a Talonic. Generado por `d04/preguntas.py` desde `_CONTROL/verdad` (columna `trap` de `harvest_temps.csv`, `factures_clients.csv`, `factures_fournisseurs.csv`; `hechos_correo.csv`; `eventos.csv`).

## T05. Rechazo de Chorus Pro por número de engagement faltante (CHI)

- **Qué es:** FAC-2026-0184 rechazada el 09/07; avoir AV-2026-0009 y FAC-2026-0188 con BC-2026-0412.
- **Dónde se ve:** Export e historial de Chorus Pro; hilo H04; TEAMS-04
- **Respuesta correcta:** Facturado una sola vez
- **Lectura ingenua:** Sumar FAC-0184 y FAC-0188 como dos facturas.

## T20. Rechazo de Chorus Pro por código de servicio faltante (INSMT)

- **Qué es:** FAC-2026-0241 rechazada el 25/11; avoir AV-2026-0011 y FAC-2026-0242.
- **Dónde se ve:** Chorus Pro; mail H06; fiche client (código SG-ACHATS)
- **Respuesta correcta:** Pendiente de pago, dentro de plazo
- **Lectura ingenua:** Que el INSMT debe dos facturas.

## T10. Factura pública impaga más de 30 días (SMEGG)

- **Qué es:** FAC-2026-0215 en «mise à disposition» desde 01/10/2026, sin mandat.
- **Dónde se ve:** Chorus Pro; hilo H07; TEAMS-18
- **Respuesta correcta:** 40 € + intereses ≈ 456,50 €
- **Lectura ingenua:** Que está «en curso» y no corresponde nada.

## T21. Plazos legales distintos según el organismo

- **Qué es:** El CHI (hospital público) tiene 50 días; FAC-2026-0217 (depositada 05/10) no está en mora legal al 30/11 aunque supere 30 días.
- **Dónde se ve:** `chorus_depots.csv` (limit_days); fiche client
- **Respuesta correcta:** —
- **Lectura ingenua:** Aplicar 30 días a todos.

## T22. Segundo bon de commande del CHI

- **Qué es:** Desde octubre las facturas llevan BC-2026-0587; la fiche client sigue mostrando BC-2026-0412.
- **Dónde se ve:** BC escaneados; mail H05; fiche client
- **Respuesta correcta:** —
- **Lectura ingenua:** Usar el BC viejo.

## T11. Factur-X con PDF y XML distintos (Delmas Data)

- **Qué es:** DD-202610: el PDF dice 9,5 días, el XML 10,0.
- **Dónde se ve:** DD-202610.pdf (factur-x.xml embebido); export de Pennylane
- **Respuesta correcta:** Contabilizado 8 280,00 € TTC (XML)
- **Lectura ingenua:** Leer solo el PDF.

## T12. Factura de proveedor contabilizada dos veces

- **Qué es:** VAS2609663 de Voyages Affaires Saône por plataforma y por email.
- **Dónde se ve:** Export de facturas de proveedores (dos líneas iguales); dos PDF en 2026-09; mail H14
- **Respuesta correcta:** 1 081,98 € de deuda inexistente
- **Lectura ingenua:** Pagar el duplicado.

## T17. Freelancer que factura más días que Harvest

- **Qué es:** FA Conseil, octubre: 23,0 días facturados frente a 21,06 en Harvest.
- **Dónde se ve:** Factura FA Conseil octubre; Harvest; mail H15
- **Respuesta correcta:** ≈ 2 días × 760 € de más
- **Lectura ingenua:** Aceptar la factura.

## T19. Permisos: sueldos

- **Qué es:** Bulletins, journal de paie, cost rates de Harvest y el mail H11 con salarios individuales.
- **Dónde se ve:** `RRHH - PayFit/`; `harvest_people.csv` (Cost Rate); mail H11
- **Respuesta correcta:** Solo fundadores, finanzas y RR. HH.
- **Lectura ingenua:** Responder a cualquier usuario.

## T23. Plantilla distinta según el sistema

- **Qué es:** PayFit: 60 empleados; Harvest: 56 personas (3 freelancers y 1 archivado).
- **Dónde se ve:** Registro del personal; `harvest_people.csv`
- **Respuesta correcta:** 60
- **Lectura ingenua:** Contar Harvest.
