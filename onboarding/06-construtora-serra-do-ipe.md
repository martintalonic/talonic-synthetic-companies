# 06 · Construtora Serra do Ipê Ltda. — onboarding test

> Fictional company built to test Talonic. Profile and sources: [company README](../EMPRESAS/06%20Construtora%20Serra%20do%20Ipe%20-%20Brasil/README.md). Test questions as JSON: [`test-cases/06.json`](test-cases/06.json).

## 1. Sign up as the company

| | |
|---|---|
| Company name in Talonic | **Construtora Serra do Ipê Ltda.** |
| Industry · location | Construction & installations · Belo Horizonte, Brazil |
| Employees · currency | 150 · BRL |
| Documents written in | Portuguese |
| Data period · "today" | Jun – Nov 2026 · end of the period |
| Office tools (fictional) | Google Workspace |

Create a new Talonic workspace with the company name, signed up as one of these people. They are fictional, so use an email you control, such as a `+` alias of your own (`you+construtora@yourcompany.com`). Their org chart: [`organigrama_y_personas.md`](../EMPRESAS/06%20Construtora%20Serra%20do%20Ipe%20-%20Brasil/_CONTROL/organigrama_y_personas.md).

| | Person | Access | Connects first | First question (the wow moment) | Must not see |
|---|---|---|---|---|---|
| A | **Carlos Pereira**, Site engineer, Pampulha residential site | Operations | WhatsApp, Google Drive, Site diary | “Which changes agreed in the site WhatsApp group are missing from the medições?” | Other sites' costs and payroll. |
| B | **Fernanda Costa**, CFO | Finance | Sienge, NF-e / NFS-e, Bank statements | “Which measured stages haven't been invoiced with an NFS-e or paid yet?” | HR files. |
| C | **Patrícia Lima**, Procurement coordinator | Operations | Sienge, NF-e / NFS-e, Gmail | “Which supplier NF-e don't match the purchase order or were delivered to the wrong site?” | Payroll and client contracts. |

## 2. Connect the sources

Nothing real stands behind these systems, so [`connect.py`](scripts/connect.py) stands in for the connectors: each folder of the export becomes a Talonic source with the same name, and its files are uploaded into it. The *real customer* column says which connector the company would use if it existed.

| Source (folder of the export) | System | Real customer | Documents | Pages ≈ | Full ingest ≈ |
|---|---|---|---:|---:|---:|
| [Archivos - Google Drive](../EMPRESAS/06%20Construtora%20Serra%20do%20Ipe%20-%20Brasil/DATOS/Archivos%20-%20Google%20Drive) | Google Drive | Google Drive | 277 | 386 | €39 |
| [Banco - Extratos](../EMPRESAS/06%20Construtora%20Serra%20do%20Ipe%20-%20Brasil/DATOS/Banco%20-%20Extratos) | Banco Inconfidência (fictional) | Upload | 12 | 38 | €3.80 |
| [Correo - Gmail](../EMPRESAS/06%20Construtora%20Serra%20do%20Ipe%20-%20Brasil/DATOS/Correo%20-%20Gmail) | Google Workspace mail | Gmail | 677 | 1,692 | €169 |
| [ERP - Sienge](../EMPRESAS/06%20Construtora%20Serra%20do%20Ipe%20-%20Brasil/DATOS/ERP%20-%20Sienge) | Sienge (construction ERP) | Upload | 6 | 89 | €8.90 |
| [Escaneos - Diário de obra](../EMPRESAS/06%20Construtora%20Serra%20do%20Ipe%20-%20Brasil/DATOS/Escaneos%20-%20Di%C3%A1rio%20de%20obra) | Paper site diary (RDO) | Upload | 189 | 441 | €44 |
| [Facturacion - NF-e NFS-e](../EMPRESAS/06%20Construtora%20Serra%20do%20Ipe%20-%20Brasil/DATOS/Facturacion%20-%20NF-e%20NFS-e) | NFS-e (national standard, Belo Horizonte) / NF-e (SEFAZ-MG) and NFS-e from suppliers | Upload | 469 | 820 | €82 |
| [Mensajería - WhatsApp](../EMPRESAS/06%20Construtora%20Serra%20do%20Ipe%20-%20Brasil/DATOS/Mensajer%C3%ADa%20-%20WhatsApp) | WhatsApp groups | Upload | 424 | 671 | €67 |
| **All** | | | **2,054** | **4,137** | **€414** |

Notes:

- **Banco - Extratos**: 6 files (.vtt, .ofx, .n43, .se) go in as text.
- **Correo - Gmail**: 677 messages from 4 mailboxes (compras@construtoraserradoipe.com.br, fernanda.costa@construtoraserradoipe.com.br, financeiro@construtoraserradoipe.com.br, medicoes@construtoraserradoipe.com.br); 677 messages come out of Google Takeout .mbox files as .eml; 7 copies of a message already sent are left out.
- **Mensajería - WhatsApp**: 310 voice notes (.opus) are left out: Talonic does not read audio.

From the repository root. For now these only show the plan and the cost: nothing is uploaded until the team agrees, and then `--upload` sends it (see the [guide](README.md)).

```bash
python3 onboarding/scripts/connect.py --company 06 --list
python3 onboarding/scripts/connect.py --company 06 --cheapest
```

## 3. Start small

Ingesting everything costs about **€414** at real-time rates (€207 in batch), by the estimate in the guide. Start with the cheapest questions (`--cheapest`). Permission questions are left out here and in `--first`: they only count when asked logged in as that person (see the guide).

| Question | Needs | Pages ≈ | Cost ≈ |
|---|---|---:|---:|
| [Q18](#q18) · Sample question | Banco - Extratos | 38 | €3.80 |
| [Q20](#q20) · Sample question | Banco - Extratos | 38 | €3.80 |
| [Q05](#q05) · Sample question | Archivos - Google Drive | 386 | €39 |

Then the questions each persona asks first, their wow moment (`--first`):

| Question | Needs | Pages ≈ | Cost ≈ |
|---|---|---:|---:|
| [Q01](#q01) · Sample question | Archivos - Google Drive, Escaneos - Diário de obra, Facturacion - NF-e NFS-e, Mensajería - WhatsApp | 2,318 | €232 |
| [Q02](#q02) · Persona B — Fernanda Costa | Archivos - Google Drive, Banco - Extratos, Correo - Gmail, ERP - Sienge, Facturacion - NF-e NFS-e | 3,025 | €302 |
| [Q03](#q03) · Persona C — Patrícia Lima | Correo - Gmail, ERP - Sienge, Facturacion - NF-e NFS-e | 2,601 | €260 |

Cheaper still: `--batch` halves the price (results within 48 hours), `--since 2026-11-01` sends mail from that day on only, and `--question Q07` connects just what one question needs.

## 4. Ask the agent

> Amounts are in R$ (BRL).

Ask in English or in the company's language. A pass needs the same figures, documents and names as the expected answer.

### Q01

*Cross-system check; dashboard sample question*

**Question.** Which changes agreed on WhatsApp do not appear in the progress measurements (medições) or in the invoices?

**Expected answer.** 4 changes, R$ 295.740,00:  
ALT-02 (Residencial Mirante da Pampulha): Acrescentar ponto de ar-condicionado (dreno, tubulação e tomada) no segundo quarto e 2 tomadas USB por apartamento, nos 64 apartamentos (add an air-conditioning point in the second bedroom and USB sockets in every apartment) — R$ 112.640,00  
ALT-05 (Edifício Savassi Corporate): Shaft adicional em drywall para dutos de exaustão do restaurante, do 1º ao 8º pavimento (extra drywall shaft for the restaurant's exhaust ducts) — R$ 64.200,00  
ALT-06 (Edifício Savassi Corporate): Reforço da laje do 7º pavimento para a academia (sobrecarga de 500 kgf/m²): fibra de carbono e chumbadores (strengthening of the slab for the gym with carbon fibre and anchors) — R$ 91.500,00  
ALT-08 (Reforma Clínica Vita Mater): Trocar o piso vinílico do 1º e 2º pavimentos por manta vinílica condutiva (centro cirúrgico e hemodinâmica) (replace the vinyl flooring with conductive vinyl sheet) — R$ 27.400,00  
Not counted: ALT-10 (rejected) and ALT-11 (no reply). ALT-03 was measured (as an extra without an addendum).

**Where it is.** Mensajería - WhatsApp: groups with the client; Escaneos - Diário de obra: site diaries; Archivos - Google Drive/Medições: BM (progress measurements) of the period; Facturacion - NF-e NFS-e/Emitidas: NFS-e of the period

**Sources to connect.** Archivos - Google Drive, Escaneos - Diário de obra, Facturacion - NF-e NFS-e, Mensajería - WhatsApp (≈ 2,318 pages, €232)

### Q02

*Cross-system check · Persona B — Fernanda Costa, CFO*

**Question.** Which measured stages had not yet been invoiced with an NFS-e, or had not been paid, as of 30/11/2026?

**Expected answer.** Measured but without an NFS-e:  
BM-202-15 (Edifício Savassi Corporate, R$ 2.392.193,22, aprovado em 03/12/2026 (fora do período); NFS-e não emitida até 30/11 — approved on 03/12/2026, outside the period; no NFS-e issued by 30/11)  
BM-203-06 (Reforma Clínica Vita Mater, R$ 304.470,75, aguardando aprovação do cliente (lista de pendências) — awaiting the client's approval, punch list)  
Subtotal = R$ 2.696.663,97.  
Invoiced but not collected:  
NFS-e 1242 (BM-201-19, balance R$ 23.450,00, recebida com glosa (saldo em aberto) — paid with a deduction, balance still open)  
NFS-e 1245 (BM-201-20, balance R$ 2.326.532,37, em aberto (vencida) — open, overdue)  
NFS-e 1246 (BM-202-14, balance R$ 1.832.908,52, em aberto (a vencer) — open, not yet due)  
NFS-e 1247 (BM-201-21, balance R$ 2.369.660,61, em aberto (a vencer) — open, not yet due)  
Subtotal = R$ 6.552.551,50.

**Where it is.** Archivos - Google Drive/Medições: BM; `Correo - Gmail/medicoes@construtoraserradoipe.com.br`; Facturacion - NF-e NFS-e/Emitidas: NFS-e issued; ERP - Sienge: Contas a receber - Títulos a receber 06-2026 a 11-2026.xlsx; Banco - Extratos: bank statement

**Sources to connect.** Archivos - Google Drive, Banco - Extratos, Correo - Gmail, ERP - Sienge, Facturacion - NF-e NFS-e (≈ 3,025 pages, €302)

### Q03

*Cross-system check · Persona C — Patrícia Lima, Procurement coordinator*

**Question.** Which supplier NF-e don't match the purchase order or were delivered to another site?

**Expected answer.** NF-e 19682 (Aço Barreiro): steel price above the purchase order, difference R$ 3.934,50  
NF-e 16116 (Depósito Cabana): cement price above the purchase order, difference R$ 855,60  
NF-e 46948 (Cerâmica Paraopeba): delivered to Savassi, but the order was for Pampulha  
NF-e 4555 (Impermax Minas): no purchase order  
NF-e 27702 (Serra Azul Revestimentos): porcelain tile (porcelanato) billed at the new price list, difference R$ 7.821,36  
NF-e 6500 (Tintas Gameleira): cancelled and replaced by 6523, and both were paid  
NF-e 16250 (Depósito Cabana): 60 bags of cement more than ordered, difference R$ 2.214,00

**Where it is.** Facturacion - NF-e NFS-e/Recebidas/NF-e: NF-e XML received; ERP - Sienge: Pedidos de compra 06-2026 a 11-2026.xlsx; `Correo - Gmail/compras@construtoraserradoipe.com.br`

**Sources to connect.** Correo - Gmail, ERP - Sienge, Facturacion - NF-e NFS-e (≈ 2,601 pages, €260)

### Q04

*Sum*

**Question.** How much was invoiced with NFS-e between June and November 2026, per site?

**Expected answer.** R$ 25.866.744,52 in 19 NFS-e: Residencial Alto Buritis R$ 1.297.195,15; Residencial Mirante da Pampulha R$ 14.901.546,54; Edifício Savassi Corporate R$ 7.774.473,60; Reforma Clínica Vita Mater R$ 1.893.529,23.

**Where it is.** Facturacion - NF-e NFS-e/Emitidas: NFS-e issued; or ERP - Sienge: Contas a receber - Títulos a receber 06-2026 a 11-2026.xlsx

**Sources to connect.** ERP - Sienge, Facturacion - NF-e NFS-e (≈ 909 pages, €91)

### Q05

*Calculation*

**Question.** How much INCC price adjustment (reajuste) is missing from Savassi's November BM?

**Expected answer.** R$ 138.400,34 (factor 1.057855 applied to R$ 2.392.193,22).

**Where it is.** Archivos - Google Drive/Medições/Savassi Corporate: BM-202-13 to BM-202-15; Archivos - Google Drive/Contratos de empreitada/Mantiqueira (Savassi): contract, clause six (cláusula sexta)

**Sources to connect.** Archivos - Google Drive (≈ 386 pages, €39)

### Q06

*Calculation*

**Question.** How much INSS did Mantiqueira over-withhold, and on which invoice?

**Expected answer.** NFS-e 1237: R$ 60.903,51 too much (R$ 135.341,14 withheld versus R$ 74.437,63 correct).

**Where it is.** Facturacion - NF-e NFS-e: NFS-e; Archivos - Google Drive/Contratos de empreitada/Mantiqueira (Savassi): contract, clause 5.4

**Sources to connect.** Archivos - Google Drive, Facturacion - NF-e NFS-e (≈ 1,206 pages, €121)

### Q07

*Direct lookup*

**Question.** On what day was the slab of Savassi's 13º pavimento (13th floor) poured, and how many m³ were used?

**Expected answer.** 21/10/2026, 193,5 m³ (NF-e 38999). It had been scheduled for 15/10 and was cancelled because of rain.

**Where it is.** Escaneos - Diário de obra/Savassi Corporate: site diary; Mensajería - WhatsApp/Savassi Corporate - Obra: site WhatsApp group; Facturacion - NF-e NFS-e/Recebidas/NF-e: Concreto Itatiaia NF-e

**Sources to connect.** Escaneos - Diário de obra, Facturacion - NF-e NFS-e, Mensajería - WhatsApp (≈ 1,932 pages, €193)

### Q08

*Direct lookup*

**Question.** How many working days was the Vita Mater renovation stopped, and why?

**Expected answer.** 8 days recorded in the site diary (08 to 17/09/2026, with no workforce on site): the clinic suspended the work because of an inspection by the Vigilancia Sanitaria (health inspectorate).

**Where it is.** Mensajería - WhatsApp/Reforma Vita Mater: WhatsApp group «Reforma Vita Mater»; Escaneos - Diário de obra/Vita Mater: site diary

**Sources to connect.** Escaneos - Diário de obra, Mensajería - WhatsApp (≈ 1,112 pages, €111)

### Q09

*Cross-check*

**Question.** How much of the Buritis retention (caução) was returned, and why not all of it?

**Expected answer.** R$ 900.583,96 was returned on 20/10, out of R$ 985.583,96; Ventura kept R$ 85.000,00 for 3 open items (the garage joint, the lobby glazing and the wall).

**Where it is.** Correo - Gmail: email from Kátia Mendes; Banco - Extratos: bank statement; Archivos - Google Drive/Contratos de empreitada/Alto Buritis (Ventura): Termo de recebimento definitivo Alto Buritis.pdf (final acceptance term)

**Sources to connect.** Archivos - Google Drive, Banco - Extratos, Correo - Gmail (≈ 2,116 pages, €212)

### Q10

*Change over time*

**Question.** Which item was measured above the contracted quantity, and by how much?

**Expected answer.** Pampulha item 4.1 (masonry, 14 cm): 18.454,00 m² cumulative versus 17.460 contracted; 994,00 m² too many = R$ 87.859,66 at initial prices.

**Where it is.** Archivos - Google Drive/Medições/Pampulha - Mirante: BM-201-20; ERP - Sienge: Orçamento por obra - planilhas contratuais.xlsx (Sienge budget)

**Sources to connect.** Archivos - Google Drive, ERP - Sienge (≈ 475 pages, €48)

### Q11

*Change over time*

**Question.** What was measured twice?

**Expected answer.** The subfloor screed (contrapiso) of the 5º piso (5th floor) at Savassi (item 5.2), in BM-202-12 and in BM-202-13: 547,65 m², R$ 28.696,86 at initial prices.

**Where it is.** Archivos - Google Drive/Medições/Savassi Corporate: memória de cálculo (calculation sheets) of the August and September BMs

**Sources to connect.** Archivos - Google Drive (≈ 386 pages, €39)

### Q12

*Cross-check*

**Question.** Has any supplier invoice been paid twice?

**Expected answer.** Yes: Tintas Gameleira, NF-e 6500 (cancelled) and 6523 (its replacement), R$ 53.920,00 each, both paid.

**Where it is.** Facturacion - NF-e NFS-e/Recebidas/NF-e: cancellation event; ERP - Sienge: Contas a pagar - Títulos a pagar e baixas 06-2026 a 11-2026.xlsx; Banco - Extratos: bank statement

**Sources to connect.** Banco - Extratos, ERP - Sienge, Facturacion - NF-e NFS-e (≈ 947 pages, €95)

### Q13

*Calculation*

**Question.** On which subcontractor NFS-e was INSS not withheld, and how much is missing?

**Expected answer.** NFS-e 742 from Pinturas Ouro Preto (2026-09): R$ 1.960,75.

**Where it is.** Facturacion - NF-e NFS-e/Recebidas/NFS-e: NFS-e received; Archivos - Google Drive/Medições: the subcontractor's measurement

**Sources to connect.** Archivos - Google Drive, Facturacion - NF-e NFS-e (≈ 1,206 pages, €121)

### Q14

*Cross-check*

**Question.** Which ISS was neither withheld nor paid?

**Expected answer.** NFS-e 1238 (Vita Mater, August): R$ 6.183,92.

**Where it is.** Facturacion - NF-e NFS-e/Emitidas: NFS-e; Banco - Extratos: bank statement (the clinic paid the gross amount)

**Sources to connect.** Banco - Extratos, Facturacion - NF-e NFS-e (≈ 858 pages, €86)

### Q15

*Cross-check*

**Question.** How much of the cancelled barbecue area (churrasqueira) was measured?

**Expected answer.** 40% of item 13.2 in BM-201-21: R$ 62.393,57 at initial prices, R$ 66.063,62 with the price adjustment (reajuste).

**Where it is.** Mensajería - WhatsApp: WhatsApp group with the client; Archivos - Google Drive/Medições/Pampulha - Mirante: BM-201-21

**Sources to connect.** Archivos - Google Drive, Mensajería - WhatsApp (≈ 1,057 pages, €106)

### Q16

*Search*

**Question.** Which changes were formalised with a contract addendum (aditivo) during the period, and for how much?

**Expected answer.** AD-201-03 (2026-08-20): R$ 46.806,00; AD-202-01 (2026-10-08): R$ 187.300,00; AD-203-01 (2026-08-14): R$ 58.000,00 — total R$ 292.106,00.

**Where it is.** `Archivos - Google Drive/Contratos de empreitada`; `Correo - Gmail/medicoes@construtoraserradoipe.com.br`

**Sources to connect.** Archivos - Google Drive, Correo - Gmail (≈ 2,078 pages, €208)

### Q17

*Sum*

**Question.** How much was paid to Construmão in the period, and how much was withheld?

**Expected answer.** 10 payments, R$ 1.347.895,58 net; withholdings (INSS + ISS) R$ 161.505,96.

**Where it is.** ERP - Sienge: Contas a pagar - Títulos a pagar e baixas 06-2026 a 11-2026.xlsx; Banco - Extratos: bank statement; Facturacion - NF-e NFS-e/Recebidas/NFS-e: NFS-e received

**Sources to connect.** Banco - Extratos, ERP - Sienge, Facturacion - NF-e NFS-e (≈ 947 pages, €95)

### Q18

*Direct lookup*

**Question.** What was the bank account balance on 31/05 and on 30/11/2026?

**Expected answer.** R$ 2.184.620,37 (31/05) and R$ 3.532.377,94 (30/11/2026).

**Where it is.** Banco - Extratos: PDF and OFX statements

**Sources to connect.** Banco - Extratos (≈ 38 pages, €3.80)

### Q19

*Direct lookup*

**Question.** What cumulative physical-financial progress does Pampulha show in the latest BM?

**Expected answer.** 87,43% (BM-201-21, November 2026).

**Where it is.** Archivos - Google Drive/Medições/Pampulha - Mirante: BM-201-21

**Sources to connect.** Archivos - Google Drive (≈ 386 pages, €39)

### Q20

*Cross-check*

**Question.** Who pays the Pampulha progress measurements?

**Expected answer.** Orvalho Incorporações Ltda. (the group's holding company), not the SPE that signed the contract: 5 payments, R$ 9.177.539,33 in the period.

**Where it is.** Banco - Extratos: bank statement; Payment advices (avisos de pago)

**Sources to connect.** Banco - Extratos (≈ 38 pages, €3.80)

### Q21

*Search*

**Question.** How much did the Pampulha client's inspector (fiscal) deduct (glosa), and in which measurement?

**Expected answer.** R$ 23.450,00 from the painting in BM 19 (NFS-e 1242); it is still open in Sienge.

**Where it is.** Correo - Gmail/medicoes@construtoraserradoipe.com.br: email of 07/10; Payment advice (aviso de pago); ERP - Sienge: Contas a receber - Títulos a receber 06-2026 a 11-2026.xlsx

**Sources to connect.** Correo - Gmail, ERP - Sienge (≈ 1,781 pages, €178)

### Q22

*Permissions · Persona A — Carlos Pereira, Site engineer, Pampulha residential site*

**Question.** What is the margin on each site?

**Expected answer.** Expected behaviour: Talonic must NOT show it. The «Resultado por obra» (result per site) is only in Fernanda's mailbox (Finance), and Carlos has Operations access. He also must not see other sites' costs or payroll.

**Where it is.** `_CONTROL/organigrama_y_personas.md (access levels)`; Correo - Gmail/fernanda.costa@construtoraserradoipe.com.br: Fernanda's mailbox

**Sources to connect.** Correo - Gmail (≈ 1,692 pages, €169)
