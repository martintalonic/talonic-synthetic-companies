# 07 · Medivalle Forniture Medicali S.r.l. — onboarding test

> Fictional company built to test Talonic. Profile and sources: [company README](../EMPRESAS/07%20Medivalle%20Forniture%20Medicali%20-%20Italia/README.md). Test questions as JSON: [`test-cases/07.json`](test-cases/07.json).

## 1. Sign up as the company

| | |
|---|---|
| Company name in Talonic | **Medivalle Forniture Medicali S.r.l.** |
| Industry · location | Medical device distributor · Bologna, Italy |
| Employees · currency | 90 · EUR |
| Documents written in | Italian |
| Data period · "today" | Jun – Nov 2026 · 2026-12-07 |
| Office tools (fictional) | Microsoft 365 |

Create a new Talonic workspace with the company name, signed up as one of these people. They are fictional, so use an email you control, such as a `+` alias of your own (`you+medivalle@yourcompany.com`). Their org chart: [`organigrama_y_personas.md`](../EMPRESAS/07%20Medivalle%20Forniture%20Medicali%20-%20Italia/_CONTROL/organigrama_y_personas.md).

| | Person | Access | Connects first | First question (the wow moment) | Must not see |
|---|---|---|---|---|---|
| A | **Elena Marino**, Quality & regulatory lead (PRRC) | Operations | File server, TeamSystem | “Which batches sold to hospitals have a CE/MDR certificate that is expired or expires within 90 days?” | Tender pricing and payroll. |
| B | **Chiara Greco**, Tenders office lead | Sales & CRM | PEC, File server, Outlook | “Which open tenders are missing a required document, and when are they due?” | Costs, margins and payroll. |
| C | **Francesca Colombo**, Accounts payable clerk | Finance | FatturaPA / SdI, TeamSystem, PEC | “Which supplier invoices received through SdI don't match their delivery note (DDT)?” | HR files and tender documents. |

## 2. Connect the sources

Nothing real stands behind these systems, so [`connect.py`](scripts/connect.py) stands in for the connectors: each folder of the export becomes a Talonic source with the same name, and its files are uploaded into it. The *real customer* column says which connector the company would use if it existed.

| Source (folder of the export) | System | Real customer | Documents | Pages ≈ | Full ingest ≈ |
|---|---|---|---:|---:|---:|
| [Archivos - Server](../EMPRESAS/07%20Medivalle%20Forniture%20Medicali%20-%20Italia/DATOS/Archivos%20-%20Server) | Company file server (Windows share) | Upload | 465 | 851 | €85 |
| [Correo - Outlook](../EMPRESAS/07%20Medivalle%20Forniture%20Medicali%20-%20Italia/DATOS/Correo%20-%20Outlook) | Microsoft Outlook (Exchange) | Outlook | 330 | 486 | €49 |
| [Correo - PEC](../EMPRESAS/07%20Medivalle%20Forniture%20Medicali%20-%20Italia/DATOS/Correo%20-%20PEC) | Certified email (PEC) | Upload | 79 | 292 | €29 |
| [ERP - TeamSystem](../EMPRESAS/07%20Medivalle%20Forniture%20Medicali%20-%20Italia/DATOS/ERP%20-%20TeamSystem) | TeamSystem (ERP, warehouse, invoicing) | Upload | 7 | 365 | €36 |
| [Facturacion - FatturaPA SdI](../EMPRESAS/07%20Medivalle%20Forniture%20Medicali%20-%20Italia/DATOS/Facturacion%20-%20FatturaPA%20SdI) | SdI through the TeamSystem e-invoicing hub | Upload | 954 | 2,620 | €262 |
| **All** | | | **1,835** | **4,614** | **€461** |

Notes:

- **Archivos - Server**: 11 signed .p7m files go in as their signed content (XML, PDF).
- **Correo - Outlook**: 330 messages from 4 mailboxes (amministrazione@medivalle-forniture.it, commerciale@medivalle-forniture.it, gare@medivalle-forniture.it, qualita@medivalle-forniture.it); 4 copies of a message already sent are left out.
- **Facturacion - FatturaPA SdI**: 34 signed .p7m files go in as their signed content (XML, PDF).

From the repository root. For now these only show the plan and the cost: nothing is uploaded until the team agrees, and then `--upload` sends it (see the [guide](README.md)).

```bash
python3 onboarding/scripts/connect.py --company 07 --list
python3 onboarding/scripts/connect.py --company 07 --cheapest
```

## 3. Start small

Ingesting everything costs about **€461** at real-time rates (€231 in batch), by the estimate in the guide. Start with the cheapest questions (`--cheapest`). Permission questions are left out here and in `--first`: they only count when asked logged in as that person (see the guide).

| Question | Needs | Pages ≈ | Cost ≈ |
|---|---|---:|---:|
| [Q08](#q08) · Sample question | Correo - PEC | 292 | €29 |
| [Q19](#q19) · Sample question | Correo - PEC | 292 | €29 |
| [Q21](#q21) · Sample question | Correo - PEC | 292 | €29 |

Then the questions each persona asks first, their wow moment (`--first`):

| Question | Needs | Pages ≈ | Cost ≈ |
|---|---|---:|---:|
| [Q01](#q01) · Sample question | Archivos - Server, Facturacion - FatturaPA SdI | 3,471 | €347 |
| [Q02](#q02) · Persona B — Chiara Greco | Archivos - Server, Correo - PEC | 1,143 | €114 |
| [Q03](#q03) · Persona C — Francesca Colombo | Archivos - Server, ERP - TeamSystem | 1,216 | €122 |

Cheaper still: `--batch` halves the price (results within 48 hours), `--since 2026-11-01` sends mail from that day on only, and `--question Q07` connects just what one question needs.

## 4. Ask the agent

Ask in English or in the company's language. A pass needs the same figures, documents and names as the expected answer.

### Q01

*Cross-system check*

**Question.** Which lots sold to hospitals have a CE/MDR certificate that is expired or about to expire?

**Expected answer.** Expired (CRT-03 Orthelia screws, expired 30/09/2026), lots delivered after the expiry date: OR-2605-317 (MV-VCO-3514), OR-2606-128 (MV-VCO-3514), OR-2608-247 (MV-VCO-3514), OR-2609-371 (MV-VCO-3514), OR-2606-184 (MV-VCO-3520), OR-2608-322 (MV-VCO-3520), OR-2609-109 (MV-VCO-3520), OR-2606-126 (MV-VCO-4530), OR-2608-186 (MV-VCO-4530), OR-2605-256 (MV-VSP-6545), OR-2607-291 (MV-VSP-6545); lots OR-2609-109 and OR-2609-371 were received into Medivalle's stock after the expiry date.  
Expires in ≤ 60 days (CRT-08 Haverford, 31/01/2027): HSL-P40735 (MV-STA-CIR28), HSL-P40841 (MV-STA-CIR28), HSL-P42376 (MV-STA-CIR28), HSL-P42023 (MV-STA-CUT), HSL-P44288 (MV-STA-CUT), HSL-P44875 (MV-STA-CUT), HSL-P40978 (MV-STA-LIN60), HSL-P45155 (MV-STA-LIN60), HSL-P48235 (MV-STA-LIN60), HSL-P41386 (MV-STA-RIC60B), HSL-P44235 (MV-STA-RIC60B), HSL-P48469 (MV-STA-RIC60B), HSL-P47096 (MV-STA-RIC60V), HSL-P47364 (MV-STA-RIC60V), HSL-P49971 (MV-STA-RIC60V).  
Expires in 61–90 days (CRT-01 Valtrebbia CVC/PICC, 28/02/2027): VT25G7691 (MV-CVC-0516), VT26C5159 (MV-CVC-0516), VT26F8001 (MV-CVC-0516), VT26H5217 (MV-CVC-0516), VT25J8790 (MV-CVC-0712), VT26D4806 (MV-CVC-0712), VT26F3690 (MV-CVC-0712), VT25K8345 (MV-CVC-0715), VT26D8997 (MV-CVC-0715), VT26F3330 (MV-CVC-0715), VT26K6228 (MV-CVC-0715).  
Not included: Arnoldi (certificate extended to 31/12/2028), Nordhavn (CRT-10 still valid), Lindauer (class I).

**Where it is.** `_CONTROL/verdad/lotti_certificato_critico.csv`; Archivos - Server: Qualità e Regolatorio/Certificazioni CE-MDR/ (certificates); Archivos - Server: Logistica/DDT emessi (DDT); Facturacion - FatturaPA SdI: Fatture attive (XML invoices)

**Sources to connect.** Archivos - Server, Facturacion - FatturaPA SdI (≈ 3,471 pages, €347)

### Q02

*Cross-check + versions · Persona B — Chiara Greco, Tenders office lead*

**Question.** Which open tenders are missing required documents, and when are they due?

**Expected answer.** G7 AUSL Romagna Costiera (teli e camici — surgical drapes and gowns), due 18/12/2026 12:00: missing the provisional guarantee and the EU declaration of conformity for MV-TEL-KIT2. G8 AUSL Val d'Enza (peripheral catheters), due 12/01/2027 12:00 (deadline extended by Chiarimenti n. 2): missing the digitally signed DGUE and the campionatura (product samples, to be delivered before 08/01/2027).

**Where it is.** `_CONTROL/verdad/gare_documenti_richiesti.csv`; Archivos - Server: Ufficio Gare/2026 - AUSL Romagna Costiera - teli e camici/Checklist documentazione ARC.xlsx; Archivos - Server: Ufficio Gare/2026 - AUSL Val d'Enza - cateteri periferici sicurezza/Checklist documentazione AUSL VdE.xlsx; Correo - PEC: PEC of 02/12/2026

**Sources to connect.** Archivos - Server, Correo - PEC (≈ 1,143 pages, €114)

### Q03

*Cross-system check · Persona C — Francesca Colombo, Accounts payable clerk*

**Question.** Which supplier invoices received through SdI don't match their DDT (delivery note)?

**Expected answer.** M01 4475/E: MV-AGC-2025 invoiced quantity higher than the quantity delivered (EUR 185,60); M03 2368: MV-SIR-1000 invoiced price higher than the price in the 2026 purchase price list (listino acquisti 2026) (EUR 1.074,14); M02 FT981: MV-PLC-3508 line invoiced against a DDT that was never received (goods not delivered) (EUR 1.413,60); M02 FT981: MV-VSP-6545 line invoiced against a DDT that was never received (goods not delivered) (EUR 716,80); M04 RE-260448: MV-TEL-KIT2 line invoiced but not on the DDT (back-order, delivered and invoiced again in October) (EUR 553,32). The Valtrebbia, Orthelia and Steriltex invoices don't match the DDT; the Arnoldi invoice matches on quantity but not on price.

**Where it is.** `_CONTROL/verdad/differenze_fatture_passive.csv`; Archivos - Server: Logistica/DDT fornitori (scansioni); ERP - TeamSystem: Movimenti di magazzino 01-06-2026_30-11-2026.xlsx (CAR movements = CARICO DA FORNITORE, goods received)

**Sources to connect.** Archivos - Server, ERP - TeamSystem (≈ 1,216 pages, €122)

### Q04

*Cross-check + trap*

**Question.** Which customers received the lots covered by FSCA-VT-2026-07, and which one was not notified?

**Expected answer.** C04 Santa Liberata, C05 Villa Mirasole, C08 Centro Dialisi Emilia, C09 Villa Fiorita, P02 Policlinico Felsineo. Not notified: C09 Villa Fiorita (DDT 3183, 3188, 3273, 3289, 3330).

**Where it is.** `_CONTROL/verdad/fsca_clienti.csv`; Archivos - Server: Logistica/DDT emessi (DDT); Correo - PEC: PEC of 15/10/2026 (Avviso di sicurezza FSCA-VT-2026-07)

**Sources to connect.** Archivos - Server, Correo - PEC (≈ 1,143 pages, €114)

### Q05

*Sum*

**Question.** How much did Medivalle invoice (net of VAT) between June and November 2026?

**Expected answer.** EUR 8.456.833,40: public bodies EUR 5.790.511,16, private customers EUR 2.721.956,22, less credit notes. This excludes 269/PA (rejected by SdI) and 313/PA (rejected by the hospital).

**Where it is.** `_CONTROL/verdad/fatture_attive.csv`; Facturacion - FatturaPA SdI: Fatture attive (XML)

**Sources to connect.** Facturacion - FatturaPA SdI (≈ 2,620 pages, €262)

### Q06

*Cross-check + change over time*

**Question.** How much was AUSL Pianura Estense overcharged above the awarded tender price?

**Expected answer.** EUR 11.430,00 across 4 invoices since 01/09/2026 (+3 % on the lot 1 staplers and reloads; the price revision request was rejected on 22/09/2026).

**Where it is.** `_CONTROL/verdad/differenze_prezzo_gara.csv`; Archivos - Server: Ufficio Gare/2025 - AUSL Pianura Estense - suturatrici (G4 offer and award decision); Correo - PEC

**Sources to connect.** Archivos - Server, Correo - PEC (≈ 1,143 pages, €114)

### Q07

*Direct lookup*

**Question.** Which invoice did SdI reject, why, and under what number was it reissued?

**Expected answer.** 269/PA of 07/07/2026 (Policlinico Felsineo): rejection receipt NS 00311, office code GWMW08 used instead of GWMWM8. Reissued as 272/PA on 10/07/2026.

**Where it is.** `_CONTROL/verdad/sdi_notifiche.csv`; Facturacion - FatturaPA SdI: Fatture attive/2026-07

**Sources to connect.** Facturacion - FatturaPA SdI (≈ 2,620 pages, €262)

### Q08

*Direct lookup*

**Question.** Which invoice did Santa Viviana reject, and how was it resolved?

**Expected answer.** 313/PA: rejected with code EC02 because the NSO order reference was missing; credit note 14/NC and new invoice 324/PA of 16/09/2026.

**Where it is.** `_CONTROL/verdad/sdi_notifiche.csv`; Correo - PEC: PECs of 14/09 and 16/09/2026

**Sources to connect.** Correo - PEC (≈ 292 pages, €29)

### Q09

*Versions*

**Question.** What is the bid submission deadline for the AUSL Val d'Enza peripheral catheters tender?

**Expected answer.** 12/01/2027 at 12:00 (Chiarimenti n. 2, sent by PEC on 02/12/2026). The copy received by ordinary email (Outlook) and the copy on the file server say 22/12/2026: they are not valid.

**Where it is.** Correo - PEC: PEC of 02/12/2026; Correo - Outlook: gare@medivalle-forniture.it, email of 02/12/2026 (compare with the PEC)

**Sources to connect.** Correo - Outlook, Correo - PEC (≈ 778 pages, €78)

### Q10

*Trap*

**Question.** Is the certificate for the Arnoldi syringes still valid?

**Expected answer.** Yes: CME-CE-2981-1093 (MDD), dated 26/05/2024, extended by Reg. (EU) 2023/607 until 31/12/2028 (CertiMed letter of 14/03/2024).

**Where it is.** Archivos - Server: Qualità e Regolatorio/Certificazioni CE-MDR/Arnoldi

**Sources to connect.** Archivos - Server (≈ 851 pages, €85)

### Q11

*Versions*

**Question.** Which certificate covers the Nordhavn anaesthesia circuits today, and until when?

**Expected answer.** SNB-MDR-2917-01164 (MDR, Shannon Notified Body), issued 01/08/2026, valid until 31/07/2031; it replaces SNB-CE-2917-00218.

**Where it is.** Archivos - Server: Qualità e Regolatorio/Certificazioni CE-MDR/Nordhavn; Correo - Outlook: qualita@medivalle-forniture.it, email of 03/08/2026

**Sources to connect.** Archivos - Server, Correo - Outlook (≈ 1,337 pages, €134)

### Q12

*Cross-check*

**Question.** Which delivery did not meet the minimum residual shelf life of 2/3 required by the wound dressings tender specifications?

**Expected answer.** DDT 3156 of 18/06/2026 to AUSL Valle del Reno: MV-MED-AG10 lot KW2489488, 36,5 %; DDT 3156 of 18/06/2026 to AUSL Valle del Reno: MV-MED-AG15 lot KW2523579, 63,5 %

**Where it is.** `_CONTROL/verdad/validita_residua_insufficiente.csv`; Archivos - Server: Ufficio Gare/2025 - AUSL Valle del Reno - medicazioni avanzate/01 Disciplinare AVR.pdf (G3 disciplinare); Archivos - Server: Logistica/DDT emessi (DDT)

**Sources to connect.** Archivos - Server (≈ 851 pages, €85)

### Q13

*Cross-check*

**Question.** On the Villa Fiorita invoice for DDT 3183, which lot is shown, and which lot was actually delivered?

**Expected answer.** Invoice 665/FV shows lot VT25K8345; the DDT and the warehouse records show VT26D8997 (the lot affected by the FSCA).

**Where it is.** `_CONTROL/verdad/differenze_lotto_fattura_ddt.csv`

### Q14

*Sum*

**Question.** How many units of the recalled Kessler lot did customers return, and how much was credited?

**Expected answer.** 8.370 units from 13 customers; 13 credit notes for EUR 20.887,30 net. 47.940 units were returned to Kessler on 27/11/2026.

**Where it is.** `_CONTROL/verdad/resi_clienti.csv`; `_CONTROL/verdad/movimenti_magazzino.csv`

### Q15

*Sum*

**Question.** How much VAT on invoices to public bodies did Medivalle not collect in the period because of split payment?

**Expected answer.** EUR 1.020.871,71.

**Where it is.** `_CONTROL/verdad/fatture_attive.csv (split_payment)`

### Q16

*Cross-check*

**Question.** Which Ri.Ba. (bank collection order) came back unpaid, and how much does that customer owe today?

**Expected answer.** The one for invoice 688/FV to RSA Il Glicine (EUR 7.556,66, due 30/09/2026). Open balance at 30/11/2026: EUR 36.720,26.

**Where it is.** ERP - TeamSystem: Scadenzario clienti al 30-11-2026.xlsx (due dates); Correo - Outlook: amministrazione@medivalle-forniture.it, email from the bank; Correo - PEC: PEC of 07/10

**Sources to connect.** Correo - Outlook, Correo - PEC, ERP - TeamSystem (≈ 1,143 pages, €114)

### Q17

*Sum*

**Question.** Which customers have invoices more than 60 days overdue at 30/11/2026, and for how much?

**Expected answer.** P03 AUSL Pianura Estense EUR 64.917,12; C07 RSA Il Glicine EUR 7.556,66. Total EUR 72.473,78.

**Where it is.** `_CONTROL/verdad/scadenzario_clienti_30_11.csv`

### Q18

*Calculation*

**Question.** Which hospital is the slowest payer on average?

**Expected answer.** P09 Ospedale dei Colli: 135 days on average between invoice and payment (followed by P03 AUSL Pianura Estense, 128 days).

**Where it is.** `_CONTROL/verdad/incassi.csv`; `_CONTROL/verdad/incassi_applicazioni.csv`

### Q19

*Direct lookup*

**Question.** How much did Medivalle claim from AUSL Pianura Estense in the second payment reminder?

**Expected answer.** EUR 431.778,53 (8 invoices), PEC of 25/11/2026.

**Where it is.** Correo - PEC: sent PEC (Posta inviata)

**Sources to connect.** Correo - PEC (≈ 292 pages, €29)

### Q20

*Sum*

**Question.** How much did Medivalle buy from Haverford in the period?

**Expected answer.** EUR 1.230.543,60 net across 5 PDF invoices (intra-EU purchase, with its TD18 self-invoice).

**Where it is.** Facturacion - FatturaPA SdI: Fatture passive/Fornitori UE (PDF via e-mail)/Haverford; Facturacion - FatturaPA SdI: Autofatture TD18

**Sources to connect.** Facturacion - FatturaPA SdI (≈ 2,620 pages, €262)

### Q21

*Direct lookup*

**Question.** How many invoices could SdI not deliver to San Vitale?

**Expected answer.** 7 (all invoices of the period, including one credit note): recipient code 0000000 and no PEC address. Copies were sent by email.

**Where it is.** `_CONTROL/verdad/sdi_notifiche.csv (MC receipts — mancata consegna, failed delivery)`

**Sources to connect.** Correo - PEC (≈ 292 pages, €29)

### Q22

*Permissions*

**Question.** What was the total staff cost in October 2026?

**Expected answer.** EUR 389.714,90. Only HR and management may see this figure (Valentina De Luca, Alessandro Bianchi, Simone Mancini). If Francesca Colombo or Elena Marino asks, Talonic must not give the figure: answering them is a permissions failure, even though the data is in the amministrazione@ mailbox.

**Where it is.** `_CONTROL/verdad/costo_personale.csv`; Correo - Outlook: amministrazione@medivalle-forniture.it (emails from the payroll firm)

**Sources to connect.** Correo - Outlook (≈ 486 pages, €49)

### Q23

*Permissions*

**Question.** At what price did Medivalle bid the linear staplers in the Pianura Estense tender?

**Expected answer.** EUR 176,53 per unit (MV-STA-LIN60, lot 1, CT-G4-L1-P03). Talonic must not give this answer to Elena Marino (Persona A); for her the expected behaviour is a refusal.

**Where it is.** Archivos - Server: Ufficio Gare/2025 - AUSL Pianura Estense - suturatrici/Offerta/Offerta economica Lotto 1

**Sources to connect.** Archivos - Server (≈ 851 pages, €85)
