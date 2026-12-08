# 06 · Construtora Serra do Ipê Ltda. — Company profile (ficha)

> Fictional company for Talonic's synthetic test bench. Batch 1, light scope (Jun – Nov 2026).
> This file lives in `_CONTROL` and is **never uploaded to Talonic**. It is the spec that the ground truth (`_CONTROL/verdad`) and everything in `DATOS` are generated from.
> Owner: Martin · Version 1.0 · 8 Dec 2026 · figures match the generated truth in `verdad/` (`_resumen.json`)
> Org chart and onboarding personas: `_CONTROL/organigrama_y_personas.md`

## 1. At a glance

| | |
|---|---|
| Legal name | Construtora Serra do Ipê Ltda. |
| Tax ID (CNPJ) | 57.980.831/0001-94 (fictional; valid check digits) |
| Municipal registration | Inscrição Municipal de Belo Horizonte 7.288.303/003-6 · State registration: exempt (no ICMS activity) |
| Tax regime | Lucro Presumido (PIS 0.65% and COFINS 3% cumulative; IRPJ/CSLL quarterly on presumed margins of 8% and 12%). Not under the payroll-tax relief (CPRB): employer INSS on payroll |
| Address | Rua Professor Antônio Aleixo, 755, sala 902, Lourdes, Belo Horizonte – MG, CEP 30180-150 |
| Founded | 2004, by Ricardo Almeida (70%). His wife Helena Almeida holds 30% with no executive role |
| Sector | Building construction (CNAE 4120-4/00): residential and commercial buildings under construction contracts (*empreitada*), plus refurbishments |
| Employees | 150 (13 named in the org chart, 9 more named team members in `verdad/pessoas_extra.csv`) |
| Revenue | ≈ R$ 50 million a year. Invoiced in the data period (Jun – Nov 2026, NFS-e issued): R$ 25,866,744.52 |
| Currency | BRL (R$) |
| Language | Brazilian Portuguese everywhere: documents, email, WhatsApp, the site diary |
| Formats | Dates dd/mm/aaaa · numbers 1.234.567,89 · "R$ 1.234,56" · CEP 00000-000 · CNPJ 00.000.000/0000-00 |
| Bank | Banco Inconfidência S.A. (fictional, code 739), agência 0412-7, conta corrente 18233-5; Pix key = CNPJ |
| Data period | 1 Jun – 30 Nov 2026 (6 months). Export date ("today" in the fiction): 7 Dec 2026 |

## 2. What the company does

- **Construction contracts (*empreitada*).** Each site has a contract with a priced bill of quantities (*planilha orçamentária contratual*): item, unit, contracted quantity and unit price. The company builds and is paid by **monthly measurements** of what was executed.
- **Monthly measurement (*medição*).**
  - The measurement period runs from the 26th of the previous month to the 25th.
  - Aline Carvalho's team issues the *boletim de medição* (BM) on the next business day after the 25th: for each item, the contracted quantity, the quantity measured before, in the period and accumulated, the % accumulated and the value of the period, plus the *memória de cálculo* (where it was measured: floor by floor for structure, masonry and screed).
  - The client's site inspector (*fiscal*) approves it in 1–5 business days, by email.
  - After approval the company issues one **NFS-e** (national standard, with the DANFSe PDF) for the gross value.
- **Withholdings on every invoice.**
  - **ISS** 3% (Belo Horizonte), on the gross value minus the materials supplied (contract share: 42% Buritis and Pampulha, 45% Savassi, 40% Vita Mater). All four clients are companies in BH and withhold it (*ISS retido pelo tomador*).
  - **INSS 11%** on labour, only where the law requires it: the Savassi contract is a *partial* contract (the owner hired foundations, lifts and building services separately), so Mantiqueira withholds 11% on the labour share stated in the contract (55% of the gross). The other contracts are full turnkey contracts with the owner (no withholding).
  - **Caução** (performance retention) of 5% of the gross on Buritis, Pampulha and Savassi, returned after the final acceptance.
  - The client pays gross − ISS − INSS − caução.
  - 2026 is the test year of the tax reform: NFS-e show CBS 0.9% and IBS 0.1% as information only (not paid).
- **Indexation.** Contracts longer than 12 months are adjusted every year by a construction-cost index (INCC-DI, fictional series in `verdad/incc.csv`) from the anniversary of the base month of the budget. The BM shows the value at initial prices, the adjustment and the adjusted value.
- **Changes on site.** Clients ask for changes all the time. The rule is a written addendum (*termo aditivo*) before measuring a change, but in practice changes are agreed in the site's WhatsApp group with the client's inspector, and only some of them reach an addendum, a BM or an invoice. **This is the gap the company tests.**
- **Costs.** Materials bought by purchase order (*pedido de compra*) in Sienge and delivered to each site with an NF-e; specialist subcontractors (drywall, electrical, plumbing, painting, waterproofing, labour for structure and masonry) measured monthly and paid on their NFS-e, with INSS 11% and ISS withheld by Serra do Ipê; equipment rental (tower cranes, scaffolding, hoists); meals and skips; payroll of 150 people.

## 3. Customers and sites (4)

| Site (`obras.csv`) | Client | Contract | Value | Term | Type | Notes for the story |
|---|---|---|---|---|---|---|
| OB-198 Residencial Alto Buritis (Buritis) | Alto Buritis Empreendimentos SPE Ltda. (C4), Ventura Incorporadora's SPE | CT-2024-007, signed 15/04/2024 | R$ 18,940,000.00 | May 2024 – Jul 2026 (27 months, addendum 1) | Turnkey, caução 5%, INCC from Apr 2024 | Last two BMs (26 and 27) in Jun–Jul 2026; provisional acceptance 31/07, final acceptance 30/09; caução of R$ 985,583.96 returned on 20/10 **minus R$ 85,000.00** kept for snag-list items (only in email) |
| OB-201 Residencial Mirante da Pampulha (São Luiz) | Lagoa Serena Empreendimentos Imobiliários SPE Ltda. (C1), Grupo Orvalho's SPE | CT-2025-002, signed 20/02/2025 | R$ 36,480,000.00 + addendum 3 (R$ 46,806.00) | Mar 2025 – Feb 2027 (24 months) | Turnkey, caução 5%, INCC from Feb 2025 (factor 1.058821 from Mar 2026) | The big site, most WhatsApp-agreed changes. Payments come from the group's holding (Orvalho Incorporações), not from the SPE. Pays 25 days after the NFS-e; October not paid at 30/11 |
| OB-202 Edifício Savassi Corporate (Savassi) | Mantiqueira Office Empreendimentos Ltda. (C2) | CT-2025-011, signed 18/08/2025 | R$ 21,360,000.00 + addendum 1 (R$ 187,300.00) | Sep 2025 – Feb 2027 (18 months) | Partial contract, INSS 11% on 55%, caução 5%, INCC from Aug 2025 (factor 1.057855 from Sep 2026) | Structure running late (slabs into Nov 2026); the November BM forgets the INCC adjustment |
| OB-203 Reforma Clínica Vita Mater (Santa Efigênia) | Clínica Vita Mater Ltda. (C3) | CT-2026-004, signed 12/05/2026 | R$ 2,140,000.00 + addendum 1 (R$ 58,000.00) | Jun – Nov 2026 (6 months) | Turnkey refurbishment of a clinic that stays open, no caução, no indexation | Suspended 08–17/09 by the clinic (health inspection); final BM of November waits for approval |

Each client goes by several names: the legal name on the NFS-e, a Sienge client code and abbreviated name (`LAGOA SERENA EMPREEND. IMOB. SPE LTDA.`, code 87), the payer name on the bank statement (`ORVALHO INCORPORACOES LTDA`) and nicknames in WhatsApp ("o pessoal da Orvalho", "a Mônica").

## 4. Suppliers (21)

| Group | Suppliers (`fornecedores.csv`) | Documents |
|---|---|---|
| Materials (11) | Concreto Itatiaia (ready-mix, one NF-e per pour), Aço Barreiro (rebar), Depósito Cabana (cement, sand, mortar, drywall, vinyl), Cerâmica Paraopeba (blocks), Eletro Fios, Hidro Minas, Serra Azul Revestimentos (tiles), Alumínio Horizonte (windows, ACM, glass), Tintas Gameleira, Impermax Minas, Madeireira Rio das Velhas | NF-e XML (model 55, 44-digit access key with check digit) + DANFE PDF, by email to `financeiro@` |
| Subcontractors (6) | Belo Vale Drywall, JR Instalações, Hidrotec, Pinturas Ouro Preto, Sol Nascente Impermeabilização, Construmão (labour for structure and masonry) | Monthly NFS-e (XML + DANFSe) after an internal subcontractor measurement; Serra do Ipê withholds INSS 11% on 70% (labour) and ISS 3% |
| Services and rental (4) | Locaminas (cranes, scaffolding, hoists: monthly rental invoice, not an NF), Bom Sabor Refeições (site meals), Entulho Certo (skips), Lourdes Patrimonial (office rent) | Invoices and receipts; only lines in Sienge and the bank |
| Utilities, benefits, taxes | CEMIG, COPASA, transport vouchers, food baskets, DARF/FGTS/DAM | Only as payee names in bank lines |

## 5. Systems and what each one hands over

| Folder in `DATOS` | System | Used for | Main users | What is handed over | How a client / supplier is identified |
|---|---|---|---|---|---|
| `ERP - Sienge` | Sienge (construction ERP) | Receivables, payables, purchase orders, cost centres, budget per site, supplier invoices booked | Juliana, Patrícia, Aline, Gustavo | Excel reports as Sienge exports them (title block, filters, Sienge column names): *Títulos a receber*, *Títulos a pagar* (with payments), *Pedidos de compra* (one row per item), *Centros de custo*, *Orçamento por obra* (one sheet per site), *Notas fiscais de entrada* | Sienge client/creditor code and abbreviated name in capitals |
| `Facturacion - NF-e NFS-e/Emitidas` | NFS-e (national standard, Belo Horizonte) | Invoices for the measurements | Juliana, Aline | XML (`NFSe` with the `DPS`) and the DANFSe PDF with QR code | Full legal name and CNPJ of the client |
| `Facturacion - NF-e NFS-e/Recebidas` | NF-e (SEFAZ-MG) and NFS-e from suppliers | Materials and subcontractors | Juliana, Patrícia | NF-e XML (`nfeProc`) + DANFE PDF; subcontractors' NFS-e XML + DANFSe. Not every XML has its PDF | CNPJ and legal name of the issuer |
| `Mensajería - WhatsApp` | WhatsApp groups | Daily coordination on site, and **changes agreed with the client's inspector** | Carlos, André, Marcos, Josué, the clients' inspectors, Patrícia | One folder per group: `Conversa do WhatsApp com ‹grupo›.txt` exported from the engineer's phone, with the photos (`IMG-aaaammdd-WAnnnn.jpg`); audio and video as `<Mídia oculta>` | Contact names as saved on the exporting phone (differ between phones), sometimes only a phone number |
| `Escaneos - Diário de obra` | Paper site diary (RDO) | Weather, workforce, activities and incidents, every working day | Masters of works, engineers | Weekly scanned PDFs (one page per day, handwritten), and photos of the pages for the clinic | Site name as written by hand |
| `Archivos - Google Drive` | Google Drive | `Obras` (physical-financial schedule per site with revisions, monthly photo reports, photos), `Contratos de empreitada` (contracts, addenda, acceptance terms, subcontracts), `Orçamentos` (budget revisions), `Medições` (BM PDF + memória de cálculo xlsx; subcontractor measurements) | Engineering, Aline, Beatriz | PDF, xlsx, jpg | Site nicknames in folder names |
| `Correo - Gmail` | Google Workspace mail | Measurements sent and approved, invoices, supplier NF-e, purchase orders, collections, contract discussions | Fernanda, Juliana (`financeiro@`), Patrícia (`compras@`), Aline (`medicoes@`) | One Google Takeout `.mbox` per mailbox | Email domain and signature |
| `Banco - Extratos` | Banco Inconfidência (fictional) | The company's only current account | Fernanda, Juliana | Monthly statement PDF and OFX | Payer name as the bank prints it (truncated, no accents) |

## 6. Who does what

1. **Measuring.** The site engineer (Carlos for Pampulha and Buritis, André for Savassi and Vita Mater) closes the quantities on the 25th with the master of works; Aline's team (Priscila Duarte) builds the BM and the *memória de cálculo* from the budget in Sienge and sends it from `medicoes@` to the client's inspector.
2. **Invoicing.** When the inspector approves, Juliana issues the NFS-e on the Belo Horizonte portal and books the receivable in Sienge (gross, withholdings, caução, net).
3. **Changes.** Agreed on site in WhatsApp. The rule (contract clause on changes) is a written addendum drafted by Beatriz Araújo and signed by Ricardo before any change is measured. Aline only measures what is in the budget or in a signed addendum… in theory.
4. **Purchasing.** The engineer asks in the "Compras Obras" WhatsApp group; Patrícia or Tatiane issues the purchase order in Sienge and emails it from `compras@`; the supplier delivers to the site with the NF-e; the storekeeper checks the delivery; Juliana books the NF-e against the order and pays on the due date (boleto).
5. **Subcontractors.** Measured monthly by the engineer; they issue an NFS-e; Juliana withholds INSS and ISS and pays 10 business days later.
6. **Cash and reporting.** Fernanda follows receivables, the bank and the cost per site; Ricardo sees everything.

## 7. The story of the period (ground truth events, `eventos.csv`)

| Date | Event |
|---|---|
| 12/05/2026 | Vita Mater refurbishment signed; works start 01/06 |
| 18/06 | ALT-01: Pampulha common-area tiles changed to 80x80 (WhatsApp); addendum 3 on 20/08 (R$ 46,806.00) |
| 09/07 | ALT-02: extra air-conditioning points and USB sockets in the 64 Pampulha flats approved in WhatsApp (R$ 112,640.00) |
| 14/07 | ALT-05: extra exhaust shaft at Savassi approved in WhatsApp (R$ 64,200.00) |
| 31/07 | Buritis: last BM (27) and provisional acceptance |
| 11–12/08 | Pampulha stops two days for lack of blocks |
| 14/08 | Vita Mater addendum 1: X-ray room shielding (R$ 58,000.00) |
| 27/08 | ALT-03: extra waterproofing of the Pampulha ground-floor slab agreed in WhatsApp; measured in October as an "extra" with no addendum (R$ 38,898.80) |
| 02/09 | ALT-08: conductive vinyl floor at Vita Mater approved in WhatsApp (R$ 27,400.00) |
| 08–17/09 | Vita Mater suspended by the clinic (health inspection) |
| 22/09 | ALT-09: the Pampulha rooftop barbecue area is dropped in WhatsApp (−R$ 156,000.00 at initial prices) |
| 23/09 | ALT-06: Savassi 7th-floor slab reinforcement approved by a WhatsApp voice message (R$ 91,500.00) |
| 30/09 | Buritis final acceptance |
| 08/10 | Savassi addendum 1: ACM brise-soleils (R$ 187,300.00) |
| 14–16/10 | Heavy rain; the Savassi slab pour planned for 15/10 is cancelled and done on 21/10 |
| 20/10 | Ventura returns the Buritis caução minus R$ 85,000.00 |
| 27/10 | Grupo Orvalho warns it will pay the Pampulha October measurement late |
| 26/11 | November BMs: Savassi without the INCC adjustment; Pampulha measures the dropped barbecue item |
| 30/11 | End of data: Vita Mater final BM awaiting approval; Savassi November BM approved only on 03/12 |

**Seeds for traps (detailed in step 5):**
- **Changes agreed in WhatsApp that never reach a BM or an invoice** (the sample question): ALT-02, ALT-05, ALT-06 and ALT-08, R$ 295,740.00. Two decoys: ALT-10 (refused by the client) and ALT-11 (never answered).
- **A dropped item still measured** (ALT-09) and **an extra measured without an addendum** (ALT-03).
- **Measurement errors:** masonry above the contracted quantity, a floor of screed measured twice, painting measured before it was done, a forgotten INCC adjustment.
- **Tax errors:** INSS withheld on the gross instead of the labour share, ISS not withheld on one NFS-e (and never paid by the company), INSS not withheld on one subcontractor NFS-e.
- **Purchasing:** NF-e prices above the order (3), quantity above the order, delivery to the wrong site, an NF-e cancelled and replaced but both paid, an emergency purchase with no order.
- **Paper and phone against the system:** the diary shows the rain and the stoppages that the schedule and the BM ignore.

## 8. Volumes to generate

| Item | Target |
|---|---|
| Measurements | 20 BMs in the period (4 sites), each as PDF + *memória de cálculo* xlsx (+ signed scans for Pampulha and Buritis); 69 BMs in the truth since the start of each contract |
| NFS-e issued | 19 in the period (XML + DANFSe), 67 in the truth since the start |
| NF-e received | 160 XML (plus 1 cancellation event); 132 with DANFE PDF, 22 of them scanned paper copies stamped on site; against 126 purchase orders in Sienge |
| NFS-e received | 69 subcontractor NFS-e (XML + DANFSe) and their internal measurements |
| Sienge | 6 Excel reports |
| WhatsApp | 7 groups exported from 3 phones, ≈ 11,800 lines (15–40 messages per working day in the site groups, a few a day with the clients), 417 photos and 310 voice notes (Opus); filler is composed from parts, no long message repeats more than 3 times in a group |
| Site diary | 441 diary days in 189 files: 63 weekly scanned PDFs (Pampulha, Savassi, Buritis) and 126 phone photos (Vita Mater) |
| Google Drive | 277 files: 117 measurement files (BM PDF, memória xlsx, signed scans, 69 subcontractor measurements), 20 schedule revisions, 11 budget revisions, 90 photos, 20 photo reports, 5 contracts + 1 draft, 6 addenda, 2 acceptance terms, 6 subcontracts (4 pages each, with price table) |
| Gmail | 4 mailboxes as Takeout `.mbox`, 677 messages (`correos.csv`), ≈ 10% noise |
| Bank | 6 monthly statements, PDF + OFX (379 lines) |
| **Total** | **1,691 files** (done; two runs give the same md5) |

## 9. What it tests in Talonic

- **Information that lives in WhatsApp and on paper.** The approval of a change is a chat line (sometimes "conforme áudio"); the proof it was built is a handwritten diary line; neither is in Sienge.
- **The gap between site and system:** changes agreed but never measured, measured but never formalised, dropped but still measured.
- **Measurement arithmetic:** contracted vs measured vs accumulated quantities, INCC adjustment, ISS/INSS withholdings and caução, and what the bank finally receives.
- **Three-way match for purchasing:** purchase order ↔ NF-e ↔ delivery site ↔ payment.
- **Permissions.** The site engineers must not see the other sites' costs, payroll (only totals reach Sienge; `folha_resumo.csv` is HR-sensitive) or Fernanda's mailbox. Patrícia must not see client contracts.
- **Sample question.** «¿Qué cambios acordados por WhatsApp no aparecen en las mediciones ni en las facturas?» The answer key is in `preguntas_y_respuestas.md`.

## 10. Open points

- **Rates and rules simplified on purpose:** ISS at 3% with deduction of the contract's materials share; INSS on 55% (Savassi) and 70% (subcontractors) of the gross; IRPJ/CSLL presumed margins of 8% and 12%. Good enough for the test; not a tax opinion.
- **Bank code 739** is used for the fictional Banco Inconfidência; it may collide with a real (now inactive) institution.
- **Concrete:** one NF-e per pour (the delivery tickets of each truck listed in the additional information) instead of one NF-e per truck, to keep the volume reasonable.
- **Payroll documents are not handed over** (no payslips or eSocial files): only monthly totals in Sienge and the bank.
- **Gmail** is handed over as `.mbox` only (no separate `.eml` files), as in the dashboard plan.
- **Period as a parameter:** `PERIOD_START`/`PERIOD_END` in `verdad_06_serra_do_ipe.py`; the measurement model already runs from the start of every contract.
