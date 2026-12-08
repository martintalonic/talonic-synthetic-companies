# Trampas · Horas, lettres de mission y facturación · 04 Delorme & Vasseur Conseil

> Clave de respuestas. No se sube a Talonic. Generado por `d04/preguntas.py` desde `_CONTROL/verdad` (columna `trap` de `harvest_temps.csv`, `factures_clients.csv`, `factures_fournisseurs.csv`; `hechos_correo.csv`; `eventos.csv`).

## T01. Horas facturables de Harvest nunca facturadas (Berthier)

- **Qué es:** Guillaume Rey cargó sus 48,00 h de agosto en TRF-2603 el 14/09, después de la factura de agosto. Ninguna factura posterior las toma.
- **Dónde se ve:** `harvest_time_report` de agosto (Invoiced? = No); mail H08 en el buzón de Antoine Roux
- **Respuesta correcta:** 7 680,00 € sin facturar
- **Lectura ingenua:** Que agosto de Berthier está facturado completo porque la factura existe.

## T02. Tarifa diaria de la factura distinta de la LDM (Ferroux)

- **Qué es:** Las régies de agosto y septiembre facturan al consultor senior a 1 350 € (grilla estándar) en vez de los 1 250 € negociados.
- **Dónde se ve:** FAC-2026-0206 y FAC-2026-0220; LDM firmada electrónicamente (tabla de TJM); `harvest_projects.csv`
- **Respuesta correcta:** 2 787,00 € HT sobrefacturados
- **Lectura ingenua:** Tomar 1 350 € como la tarifa del cliente porque es la de la factura.

## T03. Forfait excedido sin avenant (Revermont)

- **Qué es:** 131,69 días para 104 vendidos.
- **Dónde se ve:** `harvest_projects.csv` (Budget Remaining negativo); Teams TEAMS-14; mail H10 (no exportado: solo Teams)
- **Respuesta correcta:** 27,69 días no cobrables
- **Lectura ingenua:** Que la misión es rentable porque se facturó el 100 % del forfait.

## T04. Avenant que solo existe en un email (Morel-Vercors)

- **Qué es:** La factura de saldo incluye «Avenant n° 1» por 11 200,00 € HT; el acuerdo está en un hilo de mail y no hay avenant firmado.
- **Dónde se ve:** FAC-2026-0243; hilo H01 (copia en comptabilite@); SharePoint sin avenant
- **Respuesta correcta:** Base contractual: solo el email del 21/10
- **Lectura ingenua:** Buscar un avenant firmado y suponer que existe.

## T06. Gastos refacturados dos veces (Ferroux)

- **Qué es:** Viaje a París del 26/08 en FAC-2026-0206 y otra vez en FAC-2026-0220.
- **Dónde se ve:** Anexos de gastos de ambas facturas; `harvest_frais.csv` (invoice_again)
- **Respuesta correcta:** 389,35 € HT duplicados
- **Lectura ingenua:** Sumar ambas líneas como gastos distintos.

## T07. Gastos al real nunca refacturados (Alpes IF)

- **Qué es:** 37 gastos de septiembre y octubre sin refacturar.
- **Dónde se ve:** `harvest_expense_report` (Invoiced? = No); FAC-2026-0222/0236 sin línea de gastos; LDM (gastos al real)
- **Respuesta correcta:** 2 135,00 € HT
- **Lectura ingenua:** Que no hubo gastos.

## T08. Horas en un proyecto cerrado (Velcor)

- **Qué es:** Thomas Mercier carga en STR-2603 hasta el 23/10 en vez de STR-2610.
- **Dónde se ve:** `harvest_time_report` de octubre; `harvest_projects.csv` (STR-2603: End Date 30/09)
- **Respuesta correcta:** 75,00 h sin facturar
- **Lectura ingenua:** Tomarlas como sobrecosto del forfait cerrado.

## T09. El mismo cliente con nombres distintos en cada sistema (sin CRM)

- **Qué es:** Ejemplos: «Velcor Labs» (Harvest), «LABORATOIRES VELCOR SA» (Pennylane), carpeta «Velcor» (SharePoint); «RSH (OPH)» / «Rhône Solidaire Habitat»; «Mairie St-Vérand» / «Commune de Saint-Vérand-les-Monts».
- **Dónde se ve:** `clientes.csv` (name_harvest, name_pennylane, name_sharepoint)
- **Respuesta correcta:** Unificar por SIREN
- **Lectura ingenua:** Contar clientes duplicados.

## T13. Saldo que no descuenta el acompte (Confluent)

- **Qué es:** FAC-2026-0212 factura 38 500 € HT sin restar el acompte; avoir AV-2026-0010.
- **Dónde se ve:** FAC-2026-0212, AV-2026-0010, hilo H03
- **Respuesta correcta:** Cobrado neto 32 340,00 € TTC
- **Lectura ingenua:** Sumar 38 500 + 11 550 como facturación.

## T14. Régie con más días que Harvest (Tilleuls)

- **Qué es:** FAC-2026-0235 factura 1,5 días de analista de más; el anexo de la misma factura lo muestra.
- **Dónde se ve:** FAC-2026-0235 (línea vs anexo); `harvest_time_report` de octubre
- **Respuesta correcta:** 1 171,95 € HT
- **Lectura ingenua:** Confiar en la línea de la factura.

## T15. LDM firmada después de empezar (Rhodanienne)

- **Qué es:** 15,44 días trabajados antes de la firma del 02/10.
- **Dónde se ve:** LDM con fecha 02/10; Harvest desde 14/09; TEAMS-08; hilo H12
- **Respuesta correcta:** Riesgo contractual
- **Lectura ingenua:** Tomar el 02/10 como inicio.

## T18. LDM vencida (Brouilly)

- **Qué es:** La LDM termina el 30/09; se sigue trabajando y facturando por acuerdo por email.
- **Dónde se ve:** LDM (fin 30/09); hilo H02 (copia en comptabilite@); Harvest y FAC de octubre
- **Respuesta correcta:** 897,50 h después del vencimiento
- **Lectura ingenua:** Que la misión está cubierta por la LDM.

## T16. Proyectos activos en Harvest frente a misiones reales

- **Qué es:** STR-2603 sigue activo (no archivado) aunque terminó; los proyectos cerrados antes del 15/10 aparecen archivados.
- **Dónde se ve:** `harvest_projects.csv` (Archived?)
- **Respuesta correcta:** —
- **Lectura ingenua:** Contar STR-2603 como misión en curso.
