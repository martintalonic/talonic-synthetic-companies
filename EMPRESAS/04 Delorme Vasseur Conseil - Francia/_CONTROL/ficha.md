# 04 · Delorme & Vasseur Conseil SAS — Company profile (ficha)

> Fictional company for Talonic's synthetic test bench. Batch 1, light scope (June – November 2026).
> This file lives in `_CONTROL` and is **never uploaded to Talonic**. It is the spec that the ground truth (`_CONTROL/verdad`) and everything in `DATOS` are generated from.
> Owner: Martin · Version 1.1 · 8 Dec 2026 · figures match the generated truth in `verdad/` (`_resumen.json`)
> Org chart and onboarding personas: `_CONTROL/organigrama_y_personas.md`

## 1. At a glance

| | |
|---|---|
| Legal name | Delorme & Vasseur Conseil SAS, share capital EUR 150,000 |
| Identifiers | SIREN 509 760 559 · SIRET (head office) 509 760 559 00021 · VAT FR59 509 760 559 · RCS Lyon 509 760 559 · NAF 70.22Z (fictional; Luhn and VAT keys valid) |
| Address | 27 rue de la Charité, 69002 Lyon |
| Founded | 2009, by Hélène Delorme (president) and Marc Vasseur (managing director). Capital: 45 % / 45 %, Claire Lefebvre and Camille Girard 5 % each |
| Sector | Management consulting: strategy and transformation, for mid-sized companies and public bodies in Auvergne-Rhône-Alpes |
| Employees | 60 at 30 Nov 2026 (59 on 1 June: two analysts join on 1 Sept, one consultant leaves on 30 Sept). Plus 3 freelance consultants who log time in Harvest |
| Revenue | FY 2025-26 (to 31 May 2026): EUR 7.42 M net of VAT, net income EUR 628,900. H1 FY 2026-27 (Jun – Nov 2026): **EUR 3,938,651** invoiced net of VAT (fees 3,912,312 + re-billed expenses 26,339) |
| Currency | EUR only |
| Fiscal year | **1 June – 31 May**. The period of the data is the first half of FY 2026-27, so the ledger opens with à-nouveaux on 1 June 2026 |
| VAT | Réel normal, monthly return (CA3); option for VAT on debits (the invoices say so). 20 % on fees and re-billed expenses |
| Collective agreement | Syntec (IDCC 1486); consultants are cadres on a 218-day annual forfait |
| Bank | Banque Rhodanienne de Crédit (fictional), IBAN FR76 1726 9004 3104 2187 3412 059. **No bank statements are handed over**: cash is only visible through the Pennylane ledger |
| Language | French everywhere. Emails in the tone of a Lyon consultancy: "vous" with clients, "tu" inside the firm |
| Formats | Dates jj/mm/aaaa · numbers 1 234 567,89 (space for thousands, comma for decimals) · "€" after the amount. System exports keep their own formats (Harvest: ISO dates and dot decimals; FEC: AAAAMMJJ and comma decimals) |
| Data period | 1 Jun – 30 Nov 2026. Export date 7 Dec 2026. Missions still running in June keep their history from their start (February – May 2026: time, lettres de mission, invoices) |

## 2. What the company does

- **Two practices.**
  - *Stratégie* (Claire Lefebvre): strategic plans, diversification, external growth, due diligence, public "projet de territoire" and asset strategies.
  - *Transformation* (Camille Girard): procurement, lean, supply chain, PMO, change management, hospital and public-sector organisation.
- **Every engagement is a lettre de mission** (LDM): scope, team, duration, fee basis, expenses, invoicing schedule, payment terms, general conditions. Changes go through an *avenant*. Public bodies sign a purchase order (bon de commande / engagement juridique) instead and must be invoiced through Chorus Pro.
- **Two fee bases.**
  - **Forfait** (fixed fee, 17 missions, ≈ 39 % of H1 revenue): an *acompte* (30 % to 50 %) when the LDM is signed, milestone invoices (*jalons*), and a final invoice (*solde*) that deducts what was already invoiced. Budgeted days are in the LDM; days over budget are lost unless an avenant is signed.
  - **Régie** (time and materials, 12 missions): monthly invoice on the 3rd business day of the next month, days × daily rate by grade (1 day = 8 hours logged in Harvest, two decimals). November 2026 régie is invoiced on 8 December, after the export.
- **Daily rates (TJM, EUR excl. VAT).** Standard grid 2026: Associé 2,200 · Directeur de mission 1,650 · Consultant senior 1,350 · Consultant 1,050 · Analyste 780. Negotiated grids: Ferroux (2,100 / 1,600 / 1,250 / 980 / 740), Berthier (2,100 / 1,570 / 1,280 / 1,000 / 740), public price schedules for CHI des Monts d'Or (1,900 / 1,450 / 1,150 / 900 / 680) and RTOL (1,950 / 1,500 / 1,180 / 920 / 700).
- **Expenses (frais).** Per LDM: included in the fee, a flat 4 % or 5 % of fees, or re-billed at cost net of VAT ("au réel", with a detail sheet). Consultants log expenses in Harvest; train and hotels are booked through a travel agency (monthly statement), the rest is reimbursed through expense reports.
- **Freelancers.** Three freelance consultants (FA Conseil, Ricard Public Conseil, Delmas Data) work inside D&V teams, log time in Harvest and invoice D&V monthly. Clients are billed for them at the senior consultant or consultant rate.

## 3. Customers (22)

There is **no CRM**: clients exist only in SharePoint (one *fiche client* per client), Harvest, Pennylane and the invoices, each with its own spelling.

| Code | Client (Pennylane name) | Harvest | Type | H1 revenue (EUR HT) | Missions in the period |
|---|---|---|---|---:|---|
| C11 | GROUPE FERROUX DISTRIBUTION SA, Grenoble | Ferroux | Retail (64 stores) | 770,439 | TRF-2605 PMO logistique (régie, negotiated rates), TRF-2611 magasins (forfait). Pays at 45 days end of month |
| C02 | TRANSPORTS BERTHIER & FILS SAS, Vénissieux | Berthier Transports | Transport | 425,783 | TRF-2603 achats (régie), TRF-2613 vague 2 (régie, from Nov) |
| C04 | GROUPE HÔTELIER SAÔNE-LUMIÈRE SAS, Lyon | Saône-Lumière Hôtels | Hotels | 311,887 | STR-2604 portefeuille (régie, to Jul), STR-2613 repositionnement (forfait). Late payer |
| P02 | Centre hospitalier intercommunal des Monts d'Or, Limonest | CHI Monts d'Or | Public hospital | 263,432 | TRF-2601P admissions (régie on purchase orders). Chorus Pro, 50-day legal payment term |
| C09 | CLINIQUE DES TILLEULS SAS, Lyon | Clinique Tilleuls | Private clinic | 227,629 | TRF-2607 parcours patient (régie) |
| C10 | VIGNOBLES COTEAUX DE BROUILLY RÉUNIS, Saint-Lager | Brouilly Réunis | Wine co-op | 225,382 | STR-2607 export Asie (régie; LDM expired 30 Sep) |
| C12 | ALPES INGÉNIERIE FLUIDES SAS, Annecy | Alpes Ingénierie Fluides | Engineering | 214,375 | TRF-2608 PMO (régie, expenses at cost) |
| C15 | ASSURANCES MUTUELLES DU LYONNAIS | AML Mutuelle | Mutual insurer | 214,200 | STR-2614 étude de marché (forfait), STR-2609 schéma directeur (forfait) |
| C03 | MÉCANIQUE DE PRÉCISION DU PILAT SAS, Saint-Chamond | MPP | Precision machining | 189,359 | TRF-2604 lean (forfait), TRF-2612 assemblage (régie) |
| C01 | LABORATOIRES VELCOR SA, Villeurbanne | Velcor Labs | Pharma | 175,800 | STR-2603 plan stratégique (forfait, closed 30 Sep), STR-2610 plan export (régie) |
| C13 | CHOCOLATERIE MOREL-VERCORS SAS, Romans-sur-Isère | Morel Vercors | Food | 115,997 | STR-2608 croissance externe (forfait + "avenant" by email) |
| P04 | Rhône Solidaire Habitat (OPH), Lyon | RSH (OPH) | Social housing | 107,100 | STR-2602P plan stratégique de patrimoine (forfait). Chorus Pro |
| C05 | COOPÉRATIVE LAITIÈRE DU REVERMONT, Bourg-en-Bresse | Coop Revermont | Dairy co-op | 106,288 | STR-2605 diversification (forfait, over budget) |
| C07 | NÉOLAB SOFTWARE SAS, Lyon | Néolab | SaaS | 94,000 | STR-2606 due diligence (forfait), TRF-2610 scale-up (régie, from Nov) |
| C06 | TEXTILES CROIX-PAQUET SAS, Lyon | Croix-Paquet Textiles | Textiles | 93,345 | TRF-2606 supply chain (forfait, 5 % flat expenses) |
| P05 | Régie des transports de l'Ouest lyonnais (EPIC) | RTOL | Public transport | 93,234 | TRF-2603P conduite du changement (régie on purchase order). Chorus Pro |
| P01 | Communauté de communes des Coteaux d'Azergues | CC Coteaux d'Azergues | Inter-municipality | 87,500 | STR-2601P projet de territoire (forfait). Chorus Pro |
| P03 | Syndicat mixte des eaux du Garon et du Gier | SMEGG | Water syndicate | 76,000 | TRF-2602P audit organisationnel (forfait). Chorus Pro |
| C14 | RHODANIENNE DE PLASTURGIE SAS, Oyonnax | Rhodanienne Plasturgie | Plastics | 60,000 | TRF-2609 performance industrielle (forfait; LDM signed after the start) |
| C08 | ÉDITIONS DU CONFLUENT SAS, Lyon | Ed. Confluent | Publishing | 38,500 | STR-2611 diagnostic + business plan (forfait) |
| P06 | Institut national supérieur des métiers du textile, Roanne | INSMT Roanne | Public higher education | 29,800 | TRF-2604P diagnostic fonctions support (forfait). Chorus Pro, service code required |
| P07 | Commune de Saint-Vérand-les-Monts | Mairie St-Vérand | Municipality | 18,600 | STR-2612P analyse financière (forfait). Chorus Pro |

Public bodies (7) account for 17 % of H1 revenue. Every public client has a SIREN starting with 2.

## 4. Suppliers (16, plus platforms)

- **Freelance consultants (3)**: FA Conseil (Frédéric Aubert, EI, EUR 760/day), Ricard Public Conseil (Isabelle Ricard, SASU, EUR 820/day), Delmas Data (Bruno Delmas, SASU, EUR 690/day). Monthly invoices of the days worked.
- **Office (6)**: the landlord SCI Grenette Patrimoine (quarterly rent call in advance: rent EUR 28,650 + service charges + property-tax provision), cleaning, IT outsourcing, coffee machines, office supplies, insurance broker (professional liability, annual).
- **Professional services (3)**: chartered accountant Cabinet Ravier & Associés (monthly bookkeeping review, payroll control, annual accounts), a lawyer, translations.
- **Travel and events (4)**: travel agency Voyages Affaires Saône (monthly statement of train and hotel bookings), caterer and seminar venue for the September firm seminar, printer.
- **E-invoicing reform.** From 1 Sept 2026 every French company must be able to receive e-invoices. Five suppliers (accountant, travel agency, cleaning, IT, two freelancers) switch to Factur-X sent through the Pennylane e-invoicing platform from September; the rest keep sending PDFs by email.
- **Platforms** (Harvest, Pennylane, PayFit, Microsoft 365, the telecom operator) are paid by direct debit and appear **only as names in ledger lines**. No document imitates a real company's invoice.

## 5. Systems and what each one hands over

| Folder in `DATOS` | System | Used for | Main users | What is handed over | How clients are identified |
|---|---|---|---|---|---|
| `Correo - Outlook/<mailbox>` | Microsoft 365 / Outlook | Everything with clients and inside the firm: proposals, LDMs, invoices to private clients, reminders, supplier invoices before September, staffing | Partners, admin, managers | Six mailboxes exported as one `.eml` per message, in Outlook folders (`Boîte de réception`, `Éléments envoyés`, `Courrier indésirable`): Marc Vasseur, Hélène Delorme, Sophie Fournier, comptabilite@ (shared: Nathalie, Laetitia), Julien Moreau, Antoine Roux | Email domain and signature |
| `Archivos - SharePoint/Clients` | SharePoint | The only client register: one *fiche client* per client (Word) | Inès Garnier, partners | 22 `.docx` | Short name, SIRET, billing address, Chorus service code |
| `Archivos - SharePoint/Propositions commerciales` | SharePoint | Proposals, with versions; lost ones too | Partners, managers, Inès, Morgane | PDF (and some Word drafts) | Client name as written by the author |
| `Archivos - SharePoint/Lettres de mission` | SharePoint | Signed LDMs, avenants, public purchase orders | Partners, Sophie | Signed scans, e-signed PDFs, unsigned drafts next to signed ones | Full legal name and SIREN |
| `Archivos - SharePoint/Livrables` | SharePoint | Reports and steering-committee decks (*comités de pilotage*) | Managers | PDF | Client short name |
| `Horas - Harvest` | Harvest | Time and expenses | Every consultant | CSV exports with Harvest's real columns: detailed time report (one file per month), expenses, projects (with budget and invoiced amounts since the start of each project), clients, people (including contractors and archived users) | Harvest client name ("Velcor Labs", "Berthier Transports") and project code (`STR-2603`) |
| `Contabilidad - Pennylane` | Pennylane | Bookkeeping | Nathalie, Sophie, external accountant | Grand livre and balance (Excel), customer and supplier invoice lists (Excel), **FEC** `509760559FEC20270531.txt` (18 columns, tab-separated, à-nouveaux on 1 Jun) | Pennylane third-party accounts (`411VELCOR`), names in capitals |
| `Facturacion/Factures clients` | Pennylane invoicing | Customer invoices and credit notes | Laetitia Fabre | One Factur-X PDF per document (PDF/A-3 with the embedded CII XML `factur-x.xml`) | Legal name, SIREN, VAT number |
| `Facturacion/Factures fournisseurs` | Email / Pennylane e-invoicing | Supplier invoices | Nathalie Bonnet | Each supplier's own PDF; Factur-X from September for five suppliers | Supplier's own name |
| `Facturacion/Chorus Pro` | Chorus Pro (public e-invoicing portal) | Invoices to public bodies | Laetitia, Sophie | Export of invoices issued with status history (déposée, mise à disposition, rejetée, mandatée, mise en paiement), engagement number and service code; the deposit receipt of each invoice | Public body's SIRET and service code |
| `RRHH - PayFit` | PayFit | Payroll | Élodie Lambert, Sandrine Jacquet | Payslips (one PDF per employee per month, **sensitive**), monthly payroll journal (Excel), staff register (*registre unique du personnel*) | Employee number (*matricule*) |
| `Reuniones - Teams` | Microsoft Teams | Steering committees, staffing meetings, monthly billing review | Partners, managers, Sophie | `.vtt` transcripts and Word minutes (*comptes rendus*) | Names said aloud and attendee list |

## 6. Who does what

1. **Selling.** Inès Garnier (business development) and Morgane Leclerc (public tenders) prepare proposals with the partners; the engagement manager writes the method and planning. Proposals go out from Outlook; the client accepts by signing the LDM (private) or notifying the contract and sending a purchase order (public).
2. **Staffing.** Every two weeks the two practice partners and the engagement managers meet on Teams (*point staffing*).
3. **Time.** Consultants log time and expenses in Harvest, project by project (code `STR-…` or `TRF-…`). Internal time goes to internal projects (pre-sales, training, firm life, between-missions, leave).
4. **Billing.** Laetitia Fabre invoices in Pennylane from Harvest: régie on the 3rd business day of the month, forfaits on the LDM schedule. Private invoices are emailed from comptabilite@; public invoices are deposited in Chorus Pro with the engagement number and service code. She then marks the Harvest hours as invoiced. Sophie Fournier chairs a monthly *revue de facturation* on Teams with Marc Vasseur and Karim Benhamou (management control).
5. **Collections.** Bank transfers only. Laetitia sends reminders; Sophie follows Chorus Pro statuses.
6. **Purchasing and payables.** Nathalie Bonnet books supplier invoices in Pennylane and pays them by transfer.
7. **Payroll.** Sandrine Jacquet runs PayFit; Élodie Lambert approves; salaries are paid on the last business day before the 28th; social charges (DSN) on the 5th of the next month.
8. **Accounting.** Nathalie keeps the books in Pennylane; the external accountant (Cabinet Ravier) reviews monthly and produced the 2025-26 annual accounts (approved by the AGO on 17 Nov 2026).

## 7. The story of the period (ground truth events)

| Date | Event |
|---|---|
| Feb – May 2026 | LDMs signed for Velcor (strategic plan, forfait EUR 322,000), Berthier (procurement, régie), MPP (lean, forfait), Ferroux (PMO, régie at negotiated rates), Revermont (forfait EUR 146,000 for 104 days), Saône-Lumière (régie) and the first public contracts (RSH, CC Coteaux d'Azergues, CHI des Monts d'Or) |
| 1 Jun 2026 | FY 2026-27 starts. Croix-Paquet, CHI and CC Coteaux d'Azergues start |
| Jun – Jul | Néolab due diligence (6 weeks), Confluent, AML market study, SMEGG audit; Brouilly (régie, LDM until 30 Sep), Tilleuls, Alpes IF and Ferroux stores start |
| 9 – 10 Jul | Chorus Pro rejects the CHI's June invoice (no engagement number); credit note and new invoice |
| Aug | Summer holidays; the Ferroux team goes to Paris on 26 Aug |
| 1 Sep | Two analysts join. Suppliers start sending Factur-X. AML strategic plan, RTOL, INSMT and Rhodanienne (without a signed LDM until 2 Oct) start. Firm seminar on 10 Sep |
| 14 Sep | Guillaume Rey enters his August Berthier time after the August invoice |
| 30 Sep | Velcor strategic plan delivered (STR-2603 closed); Kévin Blanc leaves; Brouilly's LDM expires; MPP lean ends |
| Oct | Velcor export phase (STR-2610) starts, but Thomas Mercier logs on STR-2603 until 23 Oct. Confluent contests its final invoice. Revermont ends far over budget. Morel-Vercors accepts 8 extra days by email |
| 17 Nov | AGO approves the 2025-26 accounts; profit to reserves |
| 25 – 26 Nov | Chorus Pro rejects the INSMT invoice (no service code); credit note and new invoice |
| 30 Nov | End of data. November régie to be invoiced on 8 Dec |

**Seeds for traps** (detailed in `trampas_*.md`): billable Harvest hours never invoiced; a negotiated rate replaced by the standard grid on two invoices; a forfait 27 % over budget with no avenant; an avenant that exists only in an email; two Chorus Pro rejections; travel expenses re-billed twice and never; time logged on a closed project; an LDM signed after the work started and another that expired; a final invoice that forgets the acompte; a public invoice unpaid for 60 days; a Factur-X whose PDF and XML disagree; a supplier statement booked twice; a freelancer billing more days than Harvest shows; the same client under different names in every system; payslips and a salary review that most people must not see.

## 8. Volumes generated

Status at 8 Dec 2026: everything **done** (`datos_04_delorme_vasseur.py --clean`, about 30 s; two runs give byte-identical files). One row per file in `verdad/documentos.csv`, one row per email in `verdad/correos.csv`.

| Item | Files | Content |
|---|---:|---|
| Harvest | 11 | 6 monthly detailed time reports (10,816 entries Jun – Nov), expenses (Jun – Nov), projects (29 missions + 6 internal, totals since each project's start), clients, people (54, incl. 3 freelancers and 1 archived user), tasks |
| Pennylane | 5 | FEC (1,018 lines, 18 columns), grand livre, balance, customer and supplier invoice lists |
| Customer invoices | 72 | Factur-X PDFs: 69 invoices and 3 credit notes in the period; régie invoices carry the time and expense detail |
| Supplier invoices | 61 | Each supplier's own layout; Factur-X from September for 5 suppliers; the rent call and the insurance premium are paper scans; one statement received twice |
| Chorus Pro | 19 | Export of invoices issued, status history, 17 deposit summaries (2 rejected) |
| PayFit | 365 | 358 payslips (one per employee and month), 6 payroll journals, staff register |
| SharePoint | 144 | 22 client files, 42 proposals (with versions, 6 lost or pending) and 4 Word drafts, 22 lettres de mission (16 signed scans, 6 e-signed) + 5 unsigned drafts, 3 avenants, 8 public purchase orders, 28 reports and 10 steering-committee decks |
| Outlook | 342 | `.eml` in 6 mailboxes (261 distinct messages, 32 of them noise ≈ 12 %; a message sent to two exported mailboxes is in both) |
| Teams | 44 | 22 meetings: `.vtt` transcript + Word minutes |
| **Total** | **1,063** | |

## 9. What it tests in Talonic

- **Hours against invoices against lettres de mission.** Harvest is the only place where work is measured; Pennylane and the Factur-X PDFs say what was billed; the LDMs (scans) say what was agreed. Every trap needs at least two of the three.
- **The missing CRM.** Clients have different names in SharePoint, Harvest, Pennylane and the invoices; public bodies add a SIRET and a service code.
- **Public-sector e-invoicing.** Chorus Pro statuses, engagement numbers, legal payment terms (30 days, 50 for a public hospital) and late-payment interest that nobody claims.
- **Sample question (persona A).** "¿Qué horas cargadas en Harvest todavía no se facturaron, por cliente?" — exact answer in `preguntas_y_respuestas.md`.
- **Permissions.** Payslips, the payroll journal, the cost rates in Harvest and the salary review email are for HR, finance and the founders only; engagement managers see their own missions.

## 10. Open points

- **Ingestion format for Outlook**: one `.eml` per message (as 01's alternative format). A `.pst` is not produced.
- **Factur-X**: PDF/A-3 conformance is structural (embedded `factur-x.xml`, XMP metadata, AF relationship), not validated against the official validator.
- **Chorus Pro**: the export columns follow the portal's "Factures émises" search; there is no public sample of the exact CSV, so names are the ones shown on screen.
- **FEC**: generated for the current fiscal year to date (exercise closing 31 May 2027, hence the date in the file name), as an auditor or the tax office would request it mid-year.
