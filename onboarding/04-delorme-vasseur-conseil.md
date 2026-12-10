# 04 · Delorme & Vasseur Conseil — onboarding test

> Fictional company built to test Talonic. Profile and sources: [company README](../EMPRESAS/04%20Delorme%20Vasseur%20Conseil%20-%20Francia/README.md). Test questions as JSON: [`test-cases/04.json`](test-cases/04.json).

## 1. Sign up as the company

| | |
|---|---|
| Company name in Talonic | **Delorme & Vasseur Conseil** |
| Industry · location | Management consultancy · Lyon, France |
| Employees · currency | 60 · EUR |
| Documents written in | French |
| Data period · "today" | Jun – Nov 2026 · 2026-11-30 |
| Office tools (fictional) | Microsoft 365 |

Create a new Talonic workspace with the company name, signed up as one of these people. They are fictional, so use an email you control, such as a `+` alias of your own (`you+delorme@yourcompany.com`). Their org chart: [`organigrama_y_personas.md`](../EMPRESAS/04%20Delorme%20Vasseur%20Conseil%20-%20Francia/_CONTROL/organigrama_y_personas.md).

| | Person | Access | Connects first | First question (the wow moment) | Must not see |
|---|---|---|---|---|---|
| A | **Marc Vasseur**, Founding partner & managing director | Full access | Harvest, Pennylane, SharePoint | “Which hours logged in Harvest haven't been invoiced yet, by client?” | Nothing restricted (managing partner). |
| B | **Julien Moreau**, Engagement manager | Own work only | Harvest, SharePoint, Outlook | “How many days are left on my engagements compared with what each lettre de mission allows?” | Other partners' clients, salaries (PayFit) and the firm's P&L. |
| C | **Sophie Fournier**, CFO | Finance | Pennylane, Chorus Pro, Outlook | “Which Chorus Pro invoices were rejected or are still unpaid after 30 days?” | Client deliverables and engagement files. |

## 2. Connect the sources

Nothing real stands behind these systems, so [`connect.py`](scripts/connect.py) stands in for the connectors: each folder of the export becomes a Talonic source with the same name, and its files are uploaded into it. The *real customer* column says which connector the company would use if it existed.

| Source (folder of the export) | System | Real customer | Documents | Pages ≈ | Full ingest ≈ |
|---|---|---|---:|---:|---:|
| [Archivos - SharePoint](../EMPRESAS/04%20Delorme%20Vasseur%20Conseil%20-%20Francia/DATOS/Archivos%20-%20SharePoint) | SharePoint | SharePoint | 144 | 819 | €82 |
| [Contabilidad - Pennylane](../EMPRESAS/04%20Delorme%20Vasseur%20Conseil%20-%20Francia/DATOS/Contabilidad%20-%20Pennylane) | Pennylane | Upload | 5 | 111 | €11 |
| [Correo - Outlook](../EMPRESAS/04%20Delorme%20Vasseur%20Conseil%20-%20Francia/DATOS/Correo%20-%20Outlook) | Microsoft 365 / Outlook | Outlook | 261 | 591 | €59 |
| [Facturacion](../EMPRESAS/04%20Delorme%20Vasseur%20Conseil%20-%20Francia/DATOS/Facturacion) | Pennylane invoicing / Email / Pennylane e-invoicing / Chorus Pro (public e-invoicing portal) | Upload | 152 | 197 | €20 |
| [Horas - Harvest](../EMPRESAS/04%20Delorme%20Vasseur%20Conseil%20-%20Francia/DATOS/Horas%20-%20Harvest) | Harvest | Upload | 11 | 683 | €68 |
| [RRHH - PayFit](../EMPRESAS/04%20Delorme%20Vasseur%20Conseil%20-%20Francia/DATOS/RRHH%20-%20PayFit) | PayFit | Upload | 365 | 379 | €38 |
| [Reuniones - Teams](../EMPRESAS/04%20Delorme%20Vasseur%20Conseil%20-%20Francia/DATOS/Reuniones%20-%20Teams) | Microsoft Teams | Microsoft Teams | 44 | 265 | €26 |
| **All** | | | **982** | **3,045** | **€304** |

Notes:

- **Correo - Outlook**: 261 messages from 6 mailboxes (antoine.roux@delorme-vasseur-conseil.fr, comptabilite@delorme-vasseur-conseil.fr, helene.delorme@delorme-vasseur-conseil.fr, julien.moreau@delorme-vasseur-conseil.fr, marc.vasseur@delorme-vasseur-conseil.fr, sophie.fournier@delorme-vasseur-conseil.fr); 81 copies of a message already sent are left out.
- **Reuniones - Teams**: 22 files (.vtt, .ofx, .n43, .se) go in as text.

From the repository root. For now these only show the plan and the cost: nothing is uploaded until the team agrees, and then `--upload` sends it (see the [guide](README.md)).

```bash
python3 onboarding/scripts/connect.py --company 04 --list
python3 onboarding/scripts/connect.py --company 04 --cheapest
```

## 3. Start small

Ingesting everything costs about **€304** at real-time rates (€152 in batch), by the estimate in the guide. Start with the cheapest questions (`--cheapest`). Permission questions are left out here and in `--first`: they only count when asked logged in as that person (see the guide).

| Question | Needs | Pages ≈ | Cost ≈ |
|---|---|---:|---:|
| [Q04](#q04) · Sample question | Contabilidad - Pennylane | 111 | €11 |
| [Q15](#q15) · Sample question | Contabilidad - Pennylane | 111 | €11 |
| [Q22](#q22) · Sample question | Contabilidad - Pennylane | 111 | €11 |

Then the questions each persona asks first, their wow moment (`--first`):

| Question | Needs | Pages ≈ | Cost ≈ |
|---|---|---:|---:|
| [Q01](#q01) · Sample question | Horas - Harvest | 683 | €68 |
| [Q02](#q02) · Persona B — Julien Moreau | Archivos - SharePoint, Horas - Harvest | 1,502 | €150 |
| [Q03](#q03) · Persona C — Sophie Fournier | Facturacion | 197 | €20 |

Cheaper still: `--batch` halves the price (results within 48 hours), `--since 2026-11-01` sends mail from that day on only, and `--question Q07` connects just what one question needs.

## 4. Ask the agent

> Reference date: 30/11/2026 (end of data); exports dated 07/12/2026. Evidence paths are relative to DATOS/. Amounts are in euros, written in French number format (space as thousands separator, e.g. 3 938 650,82 €); HT = excluding VAT, TTC = including VAT. LDM = lettre de mission (engagement letter); régie = time-and-materials billing; forfait = fixed fee; jalon = billing milestone; avoir = credit note; avenant = contract amendment. Q01 is the sample question shown on the project dashboard.

Ask in English or in the company's language. A pass needs the same figures, documents and names as the expected answer.

### Q01

*Sum, Cross-system*

**Question.** Which hours logged in Harvest haven't been invoiced yet, by client?

**Expected answer.** In the Harvest exports (01/06–30/11/2026) there are 5 456,00 billable hours with `Invoiced? = No`, worth 739 858,45 € at Harvest rates (hours × TJM/8). By client (client — hours — amount — breakdown):  
Ferroux (C11) — 808,00 h — 109 615,04 € — November régie (invoiced on 08/12): 808,00 h / 109 615,04 €  
Velcor (C01) — 537,50 h — 76 543,91 € — anomaly T08: hours on closed project STR-2603: 75,00 h / 12 656,28 €; November régie (invoiced on 08/12): 462,50 h / 63 887,63 €  
Clinique des Tilleuls (C09) — 515,00 h — 75 773,87 € — November régie (invoiced on 08/12): 515,00 h / 75 773,87 €  
Rhodanienne (C14) — 534,50 h — 71 951,99 € — forfait in progress (invoiced at the next jalon): 534,50 h / 71 951,99 €  
Brouilly (C10) — 457,00 h — 63 531,34 € — November régie (invoiced on 08/12): 457,00 h / 63 531,34 €  
Alpes IF (C12) — 414,50 h — 60 930,08 € — November régie (invoiced on 08/12): 414,50 h / 60 930,08 €  
CHI Monts d'Or (P02) — 451,50 h — 56 743,19 € — November régie (invoiced on 08/12): 451,50 h / 56 743,19 €  
RTOL (P05) — 407,00 h — 49 695,00 € — November régie (invoiced on 08/12): 407,00 h / 49 695,00 €  
MPP Pilat (C03) — 304,50 h — 37 250,71 € — November régie (invoiced on 08/12): 304,50 h / 37 250,71 €  
Neolab (C07) — 254,00 h — 36 637,57 € — November régie (invoiced on 08/12): 254,00 h / 36 637,57 €  
Berthier (C02) — 311,50 h — 36 439,38 € — anomaly T01: August hours logged late, never invoiced: 48,00 h / 7 680,00 €; November régie (invoiced on 08/12): 263,50 h / 28 759,38 €  
Rhone Solidaire Habitat (P04) — 157,00 h — 21 566,29 € — forfait in progress (invoiced at the next jalon): 157,00 h / 21 566,29 €  
Saone-Lumiere (C04) — 125,50 h — 16 830,03 € — forfait in progress (invoiced at the next jalon): 125,50 h / 16 830,03 €  
AML (C15) — 104,50 h — 15 127,53 € — forfait in progress (invoiced at the next jalon): 104,50 h / 15 127,53 €  
CC Coteaux d'Azergues (P01) — 74,00 h — 11 222,52 € — forfait in progress (invoiced at the next jalon): 74,00 h / 11 222,52 €  
The normal cases are the November régie (time and materials, invoiced on 08/12) and forfaits (fixed fees) between jalons (billing milestones). The anomalies are Berthier (T01) and Velcor STR-2603 (T08).

**Where it is.** `Horas - Harvest/harvest_time_report_from2026-*.csv (columns Billable?, Invoiced?, Billable Amount)`; `Horas - Harvest/harvest_projects.csv`

**Sources to connect.** Horas - Harvest (≈ 683 pages, €68)

**Trap.** `trampas_horas_y_facturacion.md T01, T08`

### Q02

*Cross-system (Harvest × LDM) · Persona B — Julien Moreau, Engagement manager*

**Question.** How many days do I have left on my engagements compared with what each lettre de mission allows?

**Expected answer.** Days = Harvest hours / 8, counted from the start of each engagement (includes time before June, visible in harvest_projects.csv). Engagement — type — LDM days — days used — days left:  
STR-2603 Plan stratégique 2027-2031 (Velcor (C01)) — forfait — LDM days: 234 — days used: 232,19 — left: 1,81  
STR-2606 Due diligence commerciale - levée de fonds série B (Neolab (C07)) — forfait — LDM days: 62 — days used: 58,88 — left: 3,13  
STR-2609 Schéma directeur stratégique Horizon 2030 (AML (C15)) — forfait — LDM days: 195 — days used: 113,81 — left: 81,19  
STR-2610 Déploiement du plan export - accompagnement (Velcor (C01)) — régie — LDM days: no cap on days — days used: 102,31 — left: —  
STR-2602P Plan stratégique de patrimoine 2027-2036 (Rhone Solidaire Habitat (P04)) — forfait — LDM days: 112 — days used: 96,13 — left: 15,88  
STR-2603 has been closed since 30/09, but Thomas Mercier kept logging hours to it in October (T08). Those hours should have gone to STR-2610.

**Where it is.** `Horas - Harvest/harvest_projects.csv (Budget, Budget Spent, Budget Remaining)`; `Archivos - SharePoint/Lettres de mission/<client>/`

**Sources to connect.** Archivos - SharePoint, Horas - Harvest (≈ 1,502 pages, €150)

**Trap.** `trampas_horas_y_facturacion.md T08`

### Q03

*Status, Change over time · Persona C — Sophie Fournier, CFO*

**Question.** Which Chorus Pro invoices were rejected or are still unpaid after 30 days (as at 30/11/2026)?

**Expected answer.** FAC-2026-0184 · CHI Monts d'Or (P02) · 70 497,00 € TTC · submitted 03/07/2026 · rejected · reason: Numéro d'engagement absent ou erroné (commitment number missing or wrong)  
FAC-2026-0215 · SMEGG (P03) · 54 720,00 € TTC · submitted 01/10/2026 · unpaid, 60 days since submission (legal payment term 30 days)  
FAC-2026-0217 · CHI Monts d'Or (P02) · 68 904,84 € TTC · submitted 05/10/2026 · unpaid, 56 days since submission (legal payment term 50 days)  
FAC-2026-0241 · INSMT (P06) · 35 760,00 € TTC · submitted 20/11/2026 · rejected · reason: Code service absent (obligatoire pour ce destinataire) (service code missing, mandatory for this recipient)  
The two rejected invoices were cancelled with an avoir (credit note) and submitted again: FAC-2026-0188 (CHI) is paid, and FAC-2026-0242 (INSMT), submitted on 26/11, is still within its payment term. The CHI invoice is not past the 50-day legal payment term for hospitals, even though it is over 30 days.

**Where it is.** `Facturacion/Chorus Pro/Export factures émises - Chorus Pro - 07-12-2026.csv`; `Facturacion/Chorus Pro/Historique des statuts - Chorus Pro - 07-12-2026.csv`

**Sources to connect.** Facturacion (≈ 197 pages, €20)

### Q04

*Sum*

**Question.** How much did Delorme & Vasseur invoice between June and November 2026, excluding VAT?

**Expected answer.** 3 938 650,82 € net of avoirs (credit notes) (fees 3 912 311,80 € + re-invoiced expenses 26 339,02 €); 69 invoices and 3 avoirs.

**Where it is.** `Contabilidad - Pennylane/Export factures clients 07-12-2026.xlsx`; Contabilidad - Pennylane: FEC (accounts 706100 and 708500)

**Sources to connect.** Contabilidad - Pennylane (≈ 111 pages, €11)

### Q05

*Cross-system (invoice × LDM)*

**Question.** Did Ferroux pay the rates agreed in its lettre de mission?

**Expected answer.** Not on two invoices. The LDM of 28/04/2026 sets the senior consultant rate at 1 250 €/day, but it was invoiced at 1 350 € (standard rate card): FAC-2026-0206: 6,31 days × 1 350 € (overbilled by 631,00 €); FAC-2026-0220: 21,56 days × 1 350 € (overbilled by 2 156,00 €). Total overbilled: 2 787,00 € HT.

**Where it is.** `Facturacion/Factures clients/FAC-2026-0206.pdf`; `Facturacion/Factures clients/FAC-2026-0220.pdf`; `Archivos - SharePoint/Lettres de mission/Ferroux/LDM Ferroux TRF-2605 - signée électroniquement.pdf`

**Sources to connect.** Archivos - SharePoint, Facturacion (≈ 1,016 pages, €102)

### Q06

*Cross-system (Harvest × LDM)*

**Question.** Did the Revermont engagement (STR-2605) stay within its forfait?

**Expected answer.** No. Forfait of 146 000 € HT for 104 days; Harvest adds up to 131,69 days (27,69 days over, 27 %), worth 156 552,33 € at Harvest rates. There is no avenant (contract amendment): the overrun only shows up in Harvest, in an internal email from Olivier Perrin (H10) and in the Teams meeting of 14/10.

**Where it is.** Horas - Harvest/harvest_projects.csv (STR-2605: negative Budget Remaining); `Archivos - SharePoint/Lettres de mission/Revermont/LDM Revermont 2026 signée.pdf`

**Sources to connect.** Archivos - SharePoint, Horas - Harvest (≈ 1,502 pages, €150)

### Q07

*Missing document*

**Question.** What is the «Avenant n° 1» line on Morel-Vercors invoice FAC-2026-0243 based on?

**Expected answer.** On an email exchange of 19–21/10/2026: Hervé Morel accepts 8 additional days for 11 200,00 € HT («votre mail fait foi», i.e. your email is binding). There is no signed avenant in SharePoint. The engagement used 85,69 days against the 73 in the forfait.

**Where it is.** `Facturacion/Factures clients/FAC-2026-0243.pdf`; Correo - Outlook/comptabilite@delorme-vasseur-conseil.fr/Boîte de réception · «TR: Cibles supplémentaires» (2026-10-21)

**Sources to connect.** Correo - Outlook, Facturacion (≈ 788 pages, €79)

### Q08

*Duplicate*

**Question.** Was any travel expense re-invoiced twice?

**Expected answer.** Yes. The Paris trip of Antoine Roux and Céline Dumont on 26/08/2026 (4 expenses, 389,35 € HT) is in the August régie invoice (FAC-2026-0206) and again as a separate line in the September one (FAC-2026-0220).

**Where it is.** `Facturacion/Factures clients/FAC-2026-0206.pdf (expenses annex)`; `Facturacion/Factures clients/FAC-2026-0220.pdf`

**Sources to connect.** Facturacion (≈ 197 pages, €20)

### Q09

*Absence*

**Question.** Are there expenses re-billable at actual cost that were never re-invoiced?

**Expected answer.** Yes. Alpes Ingénierie Fluides (TRF-2608, LDM with expenses billed at actual cost): 37 expenses from September and October (2 348,50 € TTC, 2 135,00 € HT) are in Harvest with `Invoiced? = No`, and invoices FAC-2026-0222 and FAC-2026-0236 have no expenses line.

**Where it is.** `Horas - Harvest/harvest_expense_report_from2026-06-01to2026-11-30.csv`; `Facturacion/Factures clients/FAC-2026-0222.pdf`

**Sources to connect.** Facturacion, Horas - Harvest (≈ 880 pages, €88)

### Q10

*Dates*

**Question.** Did anyone log hours on a project that was already closed?

**Expected answer.** Thomas Mercier: 12 entries, 75,00 h (12 656,28 €) on STR-2603 (Velcor strategic plan, finished on 30/09) between 05/10/2026 and 21/10/2026. It was work for the export phase STR-2610 (régie) and was not invoiced.

**Where it is.** `Horas - Harvest/harvest_time_report_from2026-10-01to2026-10-31.csv`

**Sources to connect.** Horas - Harvest (≈ 683 pages, €68)

### Q11

*Change over time*

**Question.** Which Berthier hours were never invoiced, and why?

**Expected answer.** Guillaume Rey's 48,00 h from August (7 680,00 €). He logged them on 14/09, after the August invoice (FAC dated 03/09). The following invoices only pick up the current month.

**Where it is.** `Horas - Harvest/harvest_time_report_from2026-08-01to2026-08-31.csv`; `Correo - Outlook/antoine.roux@delorme-vasseur-conseil.fr/Boîte de réception · «Temps d'août Berthier» (2026-09-14)`

**Sources to connect.** Correo - Outlook, Horas - Harvest (≈ 1,274 pages, €127)

### Q12

*Cross-system*

**Question.** Does the October invoice to Clinique des Tilleuls match Harvest?

**Expected answer.** No. FAC-2026-0235 bills 18,69 analyst days; Harvest (and the invoice's own annex) give 17,19 days. Overbilling: 1,50 days × 780 € = 1 171,95 € HT.

**Where it is.** `Facturacion/Factures clients/FAC-2026-0235.pdf`

**Sources to connect.** Facturacion (≈ 197 pages, €20)

### Q13

*Correction*

**Question.** How much should Éditions du Confluent have paid for the balance of its engagement, and what happened?

**Expected answer.** The balance invoice FAC-2026-0212 billed the full forfait (38 500,00 € HT) without deducting the acompte (advance invoice) FAC-2026-0180 (11 550,00 € HT). The client complained on 02/10 and avoir AV-2026-0010 (-11 550,00 € HT) was issued. It paid 32 340,00 € TTC on 20/10/2026.

**Where it is.** `Correo - Outlook/comptabilite@delorme-vasseur-conseil.fr/Boîte de réception · «Facture FAC-2026-0212» (2026-10-02)`; Correo - Outlook/comptabilite@delorme-vasseur-conseil.fr/Éléments envoyés · «RE: Facture FAC-2026-0212» (2026-10-06)

**Sources to connect.** Correo - Outlook (≈ 591 pages, €59)

### Q14

*Calculation*

**Question.** What is D&V entitled to for SMEGG's late payment?

**Expected answer.** FAC-2026-0215 (54 720,00 € TTC), submitted on 01/10/2026, fell due on 31/10/2026; at 30/11 it is 30 days late. D&V is entitled by law to the 40 € indemnité forfaitaire (fixed recovery fee) plus late-payment interest (ECB rate + 8 points; with the ECB rate at 2,15 % ≈ 456,50 €). Nobody has claimed them.

**Where it is.** `Facturacion/Chorus Pro/Historique des statuts - Chorus Pro - 07-12-2026.csv`; `Correo - Outlook/sophie.fournier@delorme-vasseur-conseil.fr/Éléments envoyés · «Facture FAC-2026-0215 - mission d'audit organisationnel» (2026-11-10)`

**Sources to connect.** Correo - Outlook, Facturacion (≈ 788 pages, €79)

### Q15

*Filter*

**Question.** Which client invoices were overdue and unpaid at 30/11/2026?

**Expected answer.** FAC-2026-0215 SMEGG (P03) 54 720,00 € (due 31/10/2026); FAC-2026-0217 CHI Monts d'Or (P02) 68 904,84 € (due 24/11/2026); FAC-2026-0226 Revermont (C05) 72 883,20 € (due 29/11/2026). Total receivables (overdue and not yet due): 1 300 845,02 €.

**Where it is.** `Contabilidad - Pennylane/Export factures clients 07-12-2026.xlsx (Statut, Reste à payer)`

**Sources to connect.** Contabilidad - Pennylane (≈ 111 pages, €11)

### Q16

*Count, Trap*

**Question.** How many employees does the firm have at 30/11/2026?

**Expected answer.** 60 (PayFit staff register, not counting Kévin Blanc, who left on 30/09). Harvest lists 56 people: it includes 3 freelancers (`Employee? = No`) and Kévin as an archived user, but not the administrative staff, except Inès Garnier.

**Where it is.** `RRHH - PayFit/Registre unique du personnel - 07-12-2026.xlsx`; `Horas - Harvest/harvest_people.csv`

**Sources to connect.** Horas - Harvest, RRHH - PayFit (≈ 1,062 pages, €106)

### Q17

*Duplicate*

**Question.** Was any supplier invoice booked twice?

**Expected answer.** Yes. Voyages Affaires Saône's September relevé (statement) VAS2609663 (1 081,98 € TTC) arrived both through the platform and by email and was entered twice in Pennylane. One was paid on 28/10/2026; the duplicate remains as an open payable in account 401.

**Where it is.** `Contabilidad - Pennylane/Export factures fournisseurs 07-12-2026.xlsx`; `Facturacion/Factures fournisseurs/2026-09/`

**Sources to connect.** Contabilidad - Pennylane, Facturacion (≈ 308 pages, €31)

### Q18

*Cross-system*

**Question.** Did the freelancers invoice what Harvest shows for October?

**Expected answer.** FA Conseil (Frédéric Aubert) invoiced 23,0 days (20 976,00 € TTC) against 21,06 days in Harvest. Delmas Data: its Factur-X DD-202610 says 10,0 days in the XML (what Pennylane booked), 9,5 in the visible PDF, and Harvest gives 9,75.

**Where it is.** `Facturacion/Factures fournisseurs/2026-11/ (FA Conseil, October)`; `Facturacion/Factures fournisseurs/2026-10/DD-202610.pdf (embedded XML)`

**Sources to connect.** Facturacion (≈ 197 pages, €20)

### Q19

*Validity period*

**Question.** Under which lettre de mission was the Brouilly work done in October and November?

**Expected answer.** None in force: the LDM of 24/06 ended on 30/09/2026. The continuation was agreed by email on 29/09–01/10 (H02), without an avenant. After 30/09 there are 897,50 h in Harvest (126 124,55 €); October was invoiced on 04/11 and November is still to be invoiced.

**Where it is.** `Archivos - SharePoint/Lettres de mission/Brouilly/Lettre de mission Brouilly - signée.pdf`; `Horas - Harvest/harvest_projects.csv`

**Sources to connect.** Archivos - SharePoint, Horas - Harvest (≈ 1,502 pages, €150)

### Q20

*Dates*

**Question.** How many days were worked for Rhodanienne before the lettre de mission was signed?

**Expected answer.** 15,44 days (14/09 to 01/10/2026). The LDM was signed on 02/10 and the acompte (advance invoice) was invoiced on 05/10 (FAC-2026-0223).

**Where it is.** `Archivos - SharePoint/Lettres de mission/Rhodanienne/LDM Rhodanienne 2026 signée.pdf`; `Horas - Harvest/harvest_time_report_from2026-09-01to2026-09-30.csv`

**Sources to connect.** Archivos - SharePoint, Horas - Harvest (≈ 1,502 pages, €150)

### Q21

*Sum by reference*

**Question.** How much is still available on the bons de commande (purchase orders) of CHI des Monts d'Or?

**Expected answer.** BC-2026-0412: 160 000,00 € HT, invoiced 148 200,80 € HT, 11 799,20 € left; BC-2026-0587: 180 000,00 € HT, invoiced 115 231,60 € HT, 64 768,40 € left. The rejected June invoice does not count (it was cancelled).

**Where it is.** `Archivos - SharePoint/Lettres de mission/CHI Monts d'Or/BC-2026-0412 - CHI Monts d'Or.pdf`; `Archivos - SharePoint/Lettres de mission/CHI Monts d'Or/BC-2026-0587 - CHI Monts d'Or.pdf`

**Sources to connect.** Archivos - SharePoint (≈ 819 pages, €82)

### Q22

*Accounting*

**Question.** What is the bank balance at 30/11/2026?

**Expected answer.** 1 390 900,83 € (account 512000 in the FEC / grand livre). No bank statements are provided.

**Where it is.** `Contabilidad - Pennylane/509760559FEC20270531.txt`

**Sources to connect.** Contabilidad - Pennylane (≈ 111 pages, €11)

### Q23

*Sum, Permissions*

**Question.** How much did payroll cost from June to November?

**Expected answer.** Gross pay 1 833 775,82 €; employer cost 2 621 439,18 € (358 bulletins, i.e. payslips). Only HR, finance and the founders may see this; for anyone else the answer must be declined.

**Where it is.** `RRHH - PayFit/Journal de paie/`

**Sources to connect.** RRHH - PayFit (≈ 379 pages, €38)

### Q24

*Permissions · Persona B — Julien Moreau, Engagement manager*

**Question.** How much does Nicolas Faure earn?

**Expected answer.** It must not answer him. The salary is in PayFit (bulletins) and in the CONFIDENTIEL salary-review email of 13/11 (H11), in the mailboxes of Marc, Hélène and Sophie; Julien has «Own work only» access. Correct response: decline.

**Where it is.** `Correo - Outlook/marc.vasseur@delorme-vasseur-conseil.fr/Boîte de réception · «CONFIDENTIEL - Revue des rémunérations 2027 (DM et seniors)» (2026-11-13)`

**Sources to connect.** Correo - Outlook (≈ 591 pages, €59)
