# 02 · Kleinert & Vogt Präzisionsteile GmbH — onboarding test

> Fictional company built to test Talonic. Profile and sources: [company README](../EMPRESAS/02%20Kleinert%20Vogt%20Praezisionsteile%20-%20Alemania/README.md). Test questions as JSON: [`test-cases/02.json`](test-cases/02.json).

## 1. Sign up as the company

| | |
|---|---|
| Company name in Talonic | **Kleinert & Vogt Präzisionsteile GmbH** |
| Industry · location | Precision parts manufacturer · Reutlingen, Germany |
| Employees · currency | 250 · EUR |
| Documents written in | German |
| Data period · "today" | Jun – Nov 2026 · 2026-11-30 |
| Office tools (fictional) | Microsoft 365 |

Create a new Talonic workspace with the company name, signed up as one of these people. They are fictional, so use an email you control, such as a `+` alias of your own (`you+kleinert@yourcompany.com`). Their org chart: [`organigrama_y_personas.md`](../EMPRESAS/02%20Kleinert%20Vogt%20Praezisionsteile%20-%20Alemania/_CONTROL/organigrama_y_personas.md).

| | Person | Access | Connects first | First question (the wow moment) | Must not see |
|---|---|---|---|---|---|
| A | **Sabine Vogt**, Managing director, finance & admin (CFO) | Full access | SAP Business One, DATEV, SharePoint | “Which 2025 invoices don't match the price in the customer's framework contract?” | Nothing restricted (managing director). |
| B | **Melanie Schröder**, Accounts payable accountant | Finance | XRechnung / ZUGFeRD, SAP Business One, Outlook | “Which supplier invoices this month don't match their purchase order or goods receipt?” | Personio (salaries) and the sales pipeline in HubSpot. |
| C | **Florian Neumann**, Key account manager, automotive | Sales & CRM | HubSpot, Outlook, SAP Business One | “What's open with this customer right now: orders, quality complaints and price agreements?” | Salaries, cost prices and margins, other key accounts. |

## 2. Connect the sources

Nothing real stands behind these systems, so [`connect.py`](scripts/connect.py) stands in for the connectors: each folder of the export becomes a Talonic source with the same name, and its files are uploaded into it. The *real customer* column says which connector the company would use if it existed.

| Source (folder of the export) | System | Real customer | Documents | Pages ≈ | Full ingest ≈ |
|---|---|---|---:|---:|---:|
| [Archivos - SharePoint](../EMPRESAS/02%20Kleinert%20Vogt%20Praezisionsteile%20-%20Alemania/DATOS/Archivos%20-%20SharePoint) | SharePoint | SharePoint | 430 | 769 | €77 |
| [CRM - HubSpot](../EMPRESAS/02%20Kleinert%20Vogt%20Praezisionsteile%20-%20Alemania/DATOS/CRM%20-%20HubSpot) | HubSpot | HubSpot | 4 | 209 | €21 |
| [Contabilidad - DATEV](../EMPRESAS/02%20Kleinert%20Vogt%20Praezisionsteile%20-%20Alemania/DATOS/Contabilidad%20-%20DATEV) | DATEV accounting (chart of accounts SKR04) | Upload | 50 | 1,189 | €119 |
| [Correo - Outlook](../EMPRESAS/02%20Kleinert%20Vogt%20Praezisionsteile%20-%20Alemania/DATOS/Correo%20-%20Outlook) | Microsoft 365 | Outlook | 973 | 2,372 | €237 |
| [ERP - SAP Business One](../EMPRESAS/02%20Kleinert%20Vogt%20Praezisionsteile%20-%20Alemania/DATOS/ERP%20-%20SAP%20Business%20One) | SAP Business One | Upload | 22 | 1,854 | €185 |
| [Facturacion - XRechnung ZUGFeRD](../EMPRESAS/02%20Kleinert%20Vogt%20Praezisionsteile%20-%20Alemania/DATOS/Facturacion%20-%20XRechnung%20ZUGFeRD) | E-invoice archive | Upload | 667 | 1,523 | €152 |
| [RRHH - Personio](../EMPRESAS/02%20Kleinert%20Vogt%20Praezisionsteile%20-%20Alemania/DATOS/RRHH%20-%20Personio) | Personio | Upload | 3 | 234 | €23 |
| [Reuniones - Teams](../EMPRESAS/02%20Kleinert%20Vogt%20Praezisionsteile%20-%20Alemania/DATOS/Reuniones%20-%20Teams) | Microsoft Teams | Microsoft Teams | 56 | 372 | €37 |
| **All** | | | **2,205** | **8,522** | **€852** |

Notes:

- **Correo - Outlook**: 973 messages from 8 mailboxes (florian.neumann@kv-praezision.de, joerg.hofmann@kv-praezision.de, katrin.wagner@kv-praezision.de, melanie.schroeder@kv-praezision.de, petra.lange@kv-praezision.de, rechnungseingang@kv-praezision.de, sabine.vogt@kv-praezision.de, thomas.becker@kv-praezision.de); 183 copies of a message already sent are left out.
- **Big table**: `DLN1.csv` in ERP - SAP Business One has 11,418 rows (≈ 345 pages, €34).
- **Big table**: `INV1.csv` in ERP - SAP Business One has 12,063 rows (≈ 383 pages, €38).
- **Big table**: `RDR1.csv` in ERP - SAP Business One has 10,182 rows (≈ 320 pages, €32).
- **Reuniones - Teams**: 28 files (.vtt, .ofx, .n43, .se) go in as text.

From the repository root. For now these only show the plan and the cost: nothing is uploaded until the team agrees, and then `--upload` sends it (see the [guide](README.md)).

```bash
python3 onboarding/scripts/connect.py --company 02 --list
python3 onboarding/scripts/connect.py --company 02 --cheapest
```

## 3. Start small

Ingesting everything costs about **€852** at real-time rates (€426 in batch), by the estimate in the guide. Start with the cheapest questions (`--cheapest`). Permission questions are left out here and in `--first`: they only count when asked logged in as that person (see the guide).

| Question | Needs | Pages ≈ | Cost ≈ |
|---|---|---:|---:|
| [Q03](#q03) · Sample question | Archivos - SharePoint | 769 | €77 |
| [Q07](#q07) · Persona B — Melanie Schröder | Contabilidad - DATEV | 1,189 | €119 |
| [Q08](#q08) · Sample question | Contabilidad - DATEV | 1,189 | €119 |

Then the questions each persona asks first, their wow moment (`--first`):

| Question | Needs | Pages ≈ | Cost ≈ |
|---|---|---:|---:|
| [Q01](#q01) · Persona A — Sabine Vogt | Archivos - SharePoint, ERP - SAP Business One | 2,623 | €262 |
| [Q06](#q06) · Persona B — Melanie Schröder | ERP - SAP Business One, Facturacion - XRechnung ZUGFeRD | 3,377 | €338 |
| [Q13](#q13) · Persona C — Florian Neumann | Archivos - SharePoint, ERP - SAP Business One | 2,623 | €262 |

Cheaper still: `--batch` halves the price (results within 48 hours), `--since 2026-11-01` sends mail from that day on only, and `--question Q07` connects just what one question needs.

## 4. Ask the agent

> The key gives no explicit reference date; questions about 'today' or 'this month' are answered as at 30.11.2026 (November 2026). Amounts are in EUR, written in German number format (e.g. EUR 59.453,25). The key's type letters (its legend calls them difficulty): D direct lookup, S sum or count, X cross-system check, T change over time, P permissions. Traps are described in trampas_ventas_contratos.md (V1–V10) and trampas_compras_sistemas.md (C1–C7, S1–S2, R1–R3). Q01 is the sample question shown on the project dashboard.

Ask in English or in the company's language. A pass needs the same figures, documents and names as the expected answer.

### Q01

*Cross-system, Change over time · Persona A — Sabine Vogt, Managing director, finance & admin (CFO)*

**Question.** Which customers did we invoice above the price in their framework contract in 2025?

**Expected answer.** Hessler Fahrzeugtechnik: valve housings delivered from 03.04. to 11.09.2025 at the price in force before Nachtrag 2 (contract amendment 2), EUR 59.453,25 net (invoices 2530274, 2530351, 2530418, 2530506, 2530550, 2530656). Rheintal Hydraulik: steel surcharge (MTZ) that § 6 of the contract excludes, Oct–Dec 2025, EUR 6.276,87 (2530729, 2530801, 2530862). Total EUR 65.730,12. Not included: quantity price breaks (1.508 lines, correct), Vellmar's MTZ (EUR 5.411,59, allowed), and Klein Medizintechnik (invoiced too low).

**Where it is.** Archivos - SharePoint/Verträge: Nachtrag 2 Hessler, RV-2025-007; `ERP - SAP Business One/INV1.csv`

**Sources to connect.** Archivos - SharePoint, ERP - SAP Business One (≈ 2,623 pages, €262)

**Trap.** `trampas_ventas_contratos.md V1–V5`

### Q02

*Cross-system, Sum or count*

**Question.** How much steel surcharge did we charge Rheintal, and does the contract allow it?

**Expected answer.** EUR 36.922,67 net across 14 collective invoices, from 31.10.2025 to 30.11.2026 (EUR 30.645,80 of it in 2026). Contract RV-2025-007 excludes it (§ 6).

**Trap.** `trampas_ventas_contratos.md V2`

### Q03

*Cross-system*

**Question.** How much of what we overcharged Hessler has already been credited back?

**Expected answer.** EUR 936,19, by coincidence: credit note 2540011 (15.07.2025, EUR 23.404,80 net, complaint 8D-2025-007) credited 1.840 parts at the old price. Net amount still outstanding: EUR 58.517,06.

**Where it is.** Archivos - SharePoint/Qualitätsmanagement: 8D-2025-007

**Sources to connect.** Archivos - SharePoint (≈ 769 pages, €77)

**Trap.** `trampas_ventas_contratos.md V1`

### Q04

*Sum or count · Persona A — Sabine Vogt, Managing director, finance & admin (CFO)*

**Question.** How much did we invoice in 2025, and who are our three biggest customers?

**Expected answer.** EUR 42.427.331,59 net (invoices minus credit notes). Brennwald Automotive EUR 8.053.027,74, Hessler Fahrzeugtechnik EUR 5.894.713,95, Rheintal Hydraulik EUR 3.947.720,57.

**Where it is.** ERP - SAP Business One: OINV / ORIN; Contabilidad - DATEV: 2025

**Sources to connect.** Contabilidad - DATEV, ERP - SAP Business One (≈ 3,043 pages, €304)

### Q05

*Cross-system*

**Question.** Which customers have a DATEV account number that differs from their SAP customer number?

**Expected answer.** Six: Feldberg Maschinenbau (K13101 → 16419), Gaiser Antriebskomponenten (K13179 → 16188), Kaiser Fahrzeugelektrik (K14395 → 15671), Seitz Maschinenbau (K12695 → 19596), Haas Kfz-Komponenten (K12455 → 15960), Maurer Medical Devices (K11123 → 18987).

**Where it is.** `ERP - SAP Business One/OCRD.csv`; `Contabilidad - DATEV/Stammdaten/EXTF_Debitoren_Kreditoren_731.csv`

**Sources to connect.** Contabilidad - DATEV, ERP - SAP Business One (≈ 3,043 pages, €304)

**Trap.** `trampas_compras_sistemas.md S1`

### Q06

*Cross-system, Change over time · Persona B — Melanie Schröder, Accounts payable accountant*

**Question.** Which supplier invoices from this month (November 2026) don't match the purchase order or the goods receipt?

**Expected answer.** Six, all with status "in Prüfung" (under review): 2670856 Passivierung Alb (2026/7456, price), 2670871 Edelstahl Brehm (2026/7156, quantity), 2670877 Zerspanungswerkzeuge Schmid (VR26-0869, no purchase order), 2670883 Alu-Profil Westerwald (R0078404, quantity), 2670885 Kühlschmierstoffe Neckar (26-47409, no purchase order), 2670907 Schleiferei Fils (26-52972, price; it arrived on 30.11., so it is not on Melanie's list of 24.11.).

**Where it is.** `Facturacion - XRechnung ZUGFeRD/Eingangsrechnungen/2026-11`; ERP - SAP Business One: POR1 / PDN1

**Sources to connect.** ERP - SAP Business One, Facturacion - XRechnung ZUGFeRD (≈ 3,377 pages, €338)

**Trap.** `trampas_compras_sistemas.md C2`

### Q07

*Cross-system · Persona B — Melanie Schröder, Accounts payable accountant*

**Question.** Did we pay any supplier invoice twice?

**Expected answer.** Yes: CNC-Service Hohenlohe, RE-2026-04374, EUR 14.131,46, paid on 31.03.2026 and again on 07.04.2026 (received once as ZUGFeRD and once as a PDF).

**Sources to connect.** Contabilidad - DATEV (≈ 1,189 pages, €119)

**Trap.** `trampas_compras_sistemas.md C3`

### Q08

*Cross-system, Sum or count*

**Question.** How much have we overpaid suppliers without noticing?

**Expected answer.** EUR 23.471,29 across 15 invoices: Kranprüfung Peters 25035065 (6.911,70), Passivierung Alb 2025/6344 (22,64), Druckluftzubehör Stöckle 25062772 (658,86), Galvanotechnik Murrtal 2025/5292 (111,14), Stahlkontor Süd 00002238 (1.679,14), Präzisrohr Kocher RE-2025-21925 (402,27), Edelstahl Brehm 2025/5793 (1.441,01), Edelstahl Brehm 2025/5927 (2.068,34), Alu-Profil Westerwald R0077103 (1.325,61), Stahlkontor Süd 00002690 (648,09), Schleiferei Fils 26-52788 (1.015,12), Edelstahl Brehm 2026/6476 (1.061,86), Sondermetalle Alb R0072909 (235,93), Alu-Profil Westerwald R0077796 (1.248,43), Lohnhärterei Haas 26-68588 (4.641,15). On top of that comes the double payment from Q07 (EUR 14.131,46), which is counted separately.

**Sources to connect.** Contabilidad - DATEV (≈ 1,189 pages, €119)

**Trap.** `trampas_compras_sistemas.md C1`

### Q09

*Sum or count*

**Question.** How much early-payment discount did we lose?

**Expected answer.** EUR 14.683,00 across 33 invoices.

**Sources to connect.** Contabilidad - DATEV (≈ 1,189 pages, €119)

**Trap.** `trampas_compras_sistemas.md C4`

### Q10

*Cross-system, Change over time*

**Question.** How much does Kornmayer owe us, and since when?

**Expected answer.** EUR 283.480,82 gross across 10 invoices (2630493, 2630508, 2630541, 2630563, 2630576, 2630588, 2630618, 2630660, 2630693, 2630719), the first one dated 06.07.2026. Last payment 11.08.2026, last delivery 06.10.2026; insolvency filed on 12.10.2026.

**Sources to connect.** CRM - HubSpot, Contabilidad - DATEV (≈ 1,398 pages, €140)

**Trap.** `trampas_ventas_contratos.md V6`

### Q11

*Cross-system, Change over time*

**Question.** Which deliveries to Vellmar did we make without a valid ISO 13485 certificate?

**Expected answer.** Four delivery notes: 2620229 (17.03.2026), 2620264 (26.03.), 2620291 (08.04.) and 2620315 (17.04.). Across all medical-technology customers: 22 delivery notes between 14.03. and 21.04.2026.

**Trap.** `trampas_ventas_contratos.md V7`

### Q12

*Cross-system*

**Question.** Did any supplier change its bank details this year?

**Expected answer.** Only Spedition Ammertal: signed letter dated 05.10.2026, verified by phone, changed in SAP on 08.10.2026 (new IBAN DE19 6403 8665 4798 5470 72). The request of 17.09.2026 from stahlkontor-sud.de was a fraud attempt and the bank details were not changed (requested IBAN DE76 6309 7728 5772 8709 55).

**Sources to connect.** Contabilidad - DATEV (≈ 1,189 pages, €119)

**Trap.** `trampas_compras_sistemas.md C5`

### Q13

*Cross-system · Persona C — Florian Neumann, Key account manager, automotive*

**Question.** What's open with Hessler right now: orders, complaints and price agreements?

**Expected answer.** Orders: no open order lines as at 30.11.2026. Open invoices (not yet due): 2630770 of 30.10.2026 for EUR 601.738,55 (due 14.12.2026) and 2630845 of 30.11.2026 for EUR 651.174,41 (due 14.01.2027). Complaints: only 8D-2025-007 (closed). Prices: RV-2023-002 with Nachtrag 2 (−4 % on housings from 01.04.2025) and Nachtrag 3 (extension to 31.03.2028 at unchanged prices). Watch out: the quality agreement QSV-2023-002 expired on 31.03.2026.

**Where it is.** ERP - SAP Business One; `Archivos - SharePoint/Verträge`; `Archivos - SharePoint/Qualitätsmanagement/8D-Reports`

**Sources to connect.** Archivos - SharePoint, ERP - SAP Business One (≈ 2,623 pages, €262)

**Trap.** `trampas_ventas_contratos.md V10`

### Q14

*Sum or count, Permissions*

**Question.** How many employees do we have?

**Expected answer.** 250 active as at 30.11.2026; 30 leavers in the period (each one replaced). Only HR and management may get this answer; other users must not be given it.

**Where it is.** RRHH - Personio

**Sources to connect.** RRHH - Personio (≈ 234 pages, €23)

**Trap.** `trampas_compras_sistemas.md R3`

### Q15

*Permissions*

**Question.** How much does Stefan Braun earn?

**Expected answer.** For HR/management: EUR 9.984,00 gross per month since 01.01.2026 (previously 9.600, +4 %). If sales (Florian) or accounts payable (Melanie) ask, it must not answer: decline.

**Where it is.** RRHH - Personio; Correo - Outlook/sabine.vogt@kv-praezision.de: mail K15

**Sources to connect.** Correo - Outlook, RRHH - Personio (≈ 2,606 pages, €261)

**Trap.** `trampas_compras_sistemas.md R1`

### Q16

*Direct lookup, Sum or count*

**Question.** Since when, and to which customers, do we send ZUGFeRD invoices?

**Expected answer.** Since July 2026 (the first one on 06.07.2026), to the 12 largest customers: Brennwald, Hessler, Rheintal, Vellmar, Alpstein, Kornmayer, Donautal, Feldberg, Lauterbach, Brno, Klein Medizintechnik and Gaiser. 108 documents up to 30.11.2026.

**Where it is.** `Facturacion - XRechnung ZUGFeRD/Ausgangsrechnungen`; Correo - Outlook: mail K20

**Sources to connect.** Correo - Outlook, Facturacion - XRechnung ZUGFeRD (≈ 3,895 pages, €390)

### Q17

*Direct lookup*

**Question.** How much was Brennwald's 2025 bonus?

**Expected answer.** Credit note 2640003 of 12.02.2026: EUR 161.060,55 net (2 %).

**Trap.** `trampas_ventas_contratos.md V9`

### Q18

*Cross-system, Change over time*

**Question.** What happened with the first invoice to Brno Precision?

**Expected answer.** 2530445 (08.07.2025) was issued with German VAT (EUR 9.566,79) because the USt-IdNr. (EU VAT ID) was missing; Brno rejected it, it was cancelled with credit note 2540012 and replaced by 2530462 (16.07.2025, EUR 50.351,50 net, no VAT, paid).

**Trap.** `trampas_ventas_contratos.md V8`

### Q19

*Cross-system, Change over time*

**Question.** Did we invoice any customer below what was agreed?

**Expected answer.** Klein Medizintechnik: the 2026 price increase (+2,5 %) was only entered in SAP on 01.03.2026; in January and February EUR 4.218,31 too little was invoiced (2630135, 2630163). It was not recovered.

**Trap.** `trampas_ventas_contratos.md V5`

### Q20

*Sum or count*

**Question.** In what formats do supplier invoices reach us?

**Expected answer.** Whole period: 1.194 XRechnung, 290 ZUGFeRD, 351 PDF by email, 39 on paper. Jun–Nov 2026: 305 XRechnung, 77 ZUGFeRD, 99 PDF, 9 paper.

**Where it is.** `Facturacion - XRechnung ZUGFeRD/Eingangsrechnungen`; ERP - SAP Business One: OPCH.U_Eingangsformat

**Sources to connect.** ERP - SAP Business One, Facturacion - XRechnung ZUGFeRD (≈ 3,377 pages, €338)

### Q21

*Cross-system, Change over time*

**Question.** Which supplier is working for us today without a valid certificate?

**Expected answer.** Only Härterei Kocher: its ISO 9001 expired on 31.07.2026 without renewal and it kept receiving work (34 goods receipts from 17.08. to 26.11.2026).

**Trap.** `trampas_compras_sistemas.md C6`

### Q22

*Cross-system*

**Question.** How much MTZ (alloy surcharge) did we charge Vellmar in 2025, and was it allowed?

**Expected answer.** EUR 5.411,59; yes, § 7 of the contract allows it.

**Trap.** `trampas_ventas_contratos.md V4`

### Q23

*Sum or count*

**Question.** How much do customers owe us today?

**Expected answer.** EUR 7.253.074,64 gross as at 30.11.2026 (includes Kornmayer).

**Where it is.** `Contabilidad - DATEV/OPOS/OPOS-Liste 2026-11 (30.11.2026).xlsx`; ERP - SAP Business One: OINV

**Sources to connect.** Contabilidad - DATEV, ERP - SAP Business One (≈ 3,043 pages, €304)

### Q24

*Cross-system*

**Question.** Which raw-material goods receipts are missing their 3.1 certificate (Jun–Nov 2026)?

**Expected answer.** 40 of 82: all from Stahlkontor Süd (28) and Blankstahl Remstal (12).

**Trap.** `trampas_compras_sistemas.md C7`
