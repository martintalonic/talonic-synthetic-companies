# 06 · Construtora Serra do Ipê Ltda. — Ground truth (`verdad`)

> **Never uploaded to Talonic.** This folder is the answer key: what really happened, from which every document in `DATOS` is generated and against which Talonic's answers are checked.
> Spec: `../ficha.md`. Org chart and personas: `../organigrama_y_personas.md`. Traps: `../trampas_obra_y_fiscal.md`. Questions: `../preguntas_y_respuestas.md`.

## How it is made

- Truth: `_COMUN/generadores/verdad_06_serra_do_ipe.py` (standard library + `comun.py`, fixed seed, byte-identical reruns). Period = `PERIOD_START`/`PERIOD_END` (Jun–Nov 2026); the measurement model runs from the start of every contract.
- Documents: `_COMUN/generadores/datos_06_serra_do_ipe.py --clean` (≈ 2 minutes; two runs give the same md5 on all 1,637 files; about 4 minutes). `--muestras` writes one of each type to `MUESTRAS/06`.
- The `*_documentos.csv` tables and `correos.csv` are written by the DATOS run (package `d06`, module `indices.py`).
- Answer key: `python3 -m d06.clave` (from `_COMUN/generadores`) recomputes the traps and the questions from these tables.

## Conventions

- CSV in UTF-8 with BOM, comma separator, dot decimal, dates `YYYY-MM-DD`; lists inside a cell joined with `|`.
- Money in BRL. "PI" = initial prices (before the INCC adjustment).
- Sites: `OB-198` Alto Buritis, `OB-201` Mirante da Pampulha, `OB-202` Savassi Corporate, `OB-203` Vita Mater. Clients `C1–C4`, suppliers `F01–F21`, people `si01–si13` (org chart) and `x01–x09` (`pessoas_extra.csv`).
- Boletins: `BM-<site>-<nn>` (e.g. `BM-201-20` = Pampulha, measurement 20). Changes: `ALT-01…11`. Addenda: `AD-<site>-<nn>`.

## Key answers

| Question | Answer |
|---|---|
| WhatsApp-agreed changes not in any BM or NFS-e (sample question) | ALT-02 (112,640.00), ALT-05 (64,200.00), ALT-06 (91,500.00), ALT-08 (27,400.00) = **R$ 295,740.00**. Decoys: ALT-10 refused, ALT-11 unanswered; ALT-03 measured (without addendum) |
| NFS-e invoiced Jun–Nov 2026 | R$ 25,866,744.52 in 19 NFS-e (Buritis 1,297,195.15; Pampulha 14,901,546.54; Savassi 7,774,473.60; Vita Mater 1,893,529.23) |
| Measured, not invoiced at 30/11 | BM-202-15 (approved 03/12) and BM-203-06 (awaiting approval) |
| Invoiced, not collected at 30/11 | NFS-e 1242 (glosa 23,450.00), 1245 (overdue), 1246 and 1247 (not yet due) — `_resumen.json` → `open_receivables_at_end` |
| INCC adjustment missing in BM-202-15 | R$ 138,400.34 |
| INSS withheld on the gross (NFS-e 1237) | 60,903.51 too much |
| ISS not withheld and never paid (NFS-e 1238) | 6,183.92 |
| Subcontractor NFS-e without INSS withholding | NFS-e 742, Pinturas Ouro Preto, 1,960.75 |
| Masonry above contract (Pampulha 4.1) | 994 m², 87,859.66 PI |
| Screed measured twice (Savassi 5.2, 5th floor) | BM-202-12 and BM-202-13, 28,696.86 PI |
| Suppressed item measured (Pampulha 13.2) | 40% in BM-201-21, 62,393.57 PI |
| NF-e paid twice | Tintas Gameleira 6500 (cancelled) and 6523, 53,920.00 each |
| Buritis caução | 985,583.96 total; 900,583.96 returned on 20/10; 85,000.00 kept (email only) |
| Bank | 2,184,620.37 at 31/05 → 3,532,377.94 at 30/11 |

More totals in `_resumen.json`.

## Tables

| File | Rows | What it holds |
|---|---:|---|
| `empresa.json` | — | Identifiers (CNPJ, IM), regime, bank, period |
| `clientes.csv` | 4 | Clients: legal name, CNPJ, IM, Sienge code and name, payer name on the bank statement, contacts |
| `obras.csv` | 4 | Sites: contract, dates, value, addenda, contract type, materials share, INSS/caução flags, INCC base, engineer, master, Sienge code |
| `pessoas_extra.csv` | 9 | Named team members outside the org chart |
| `aditivos.csv` | 6 | Addenda with value and the change they formalise |
| `alteracoes.csv` | 11 | Every change discussed on site: who asked, who approved, channel (WhatsApp, audio, email), value, executed, addendum, BMs where measured, invoiced, situation |
| `incc.csv` | 35 | Fictional monthly INCC-DI index |
| `orcamento_itens.csv` | 99 | Contract bill of quantities per site (+ addendum items and the extra EX-01), with the planned window and floor-by-floor flag |
| `medicoes.csv` | 69 | Every BM since the start of each contract (`no_periodo` marks Jun–Nov 2026): PI value, INCC factor due and applied, gross, accumulated, % physical, approval, NFS-e, status, error |
| `medicoes_itens.csv` | 1,786 | Item lines of every BM: contracted, previous, period, accumulated quantity, PI value, **executed** quantity (the truth on site), floors (`locais`), note |
| `nfse_emitidas.csv` | 67 | Serra do Ipê's NFS-e: gross, materials deduction, ISS (withheld or not), INSS, caução, net, due date, received, balance, status, error |
| `recebimentos.csv` | 20 | Payments received in the period (payer name as on the statement) |
| `fornecedores.csv` | 21 | Suppliers with CNPJ, IE/IM, tax regime (CRT), terms, Sienge creditor code |
| `insumos.csv` | 43 | Sienge materials catalogue with the agreed price |
| `pedidos_compra.csv` / `pedidos_itens.csv` | 126 / 283 | Purchase orders and their lines |
| `nfe_recebidas.csv` / `nfe_itens.csv` | 160 / 288 | Supplier NF-e (key, PO, site of the order vs delivery site, status, `trap`) and lines |
| `nfse_recebidas.csv` | 69 | Subcontractors' NFS-e with INSS due vs withheld |
| `contas_pagar.csv` | 338 | Sienge payables and their payment (opening titles of 31/05 included) |
| `impostos.csv` | 51 | PIS, COFINS, DCTFWeb, FGTS, IRRF, ISS withheld, IRPJ/CSLL |
| `folha_resumo.csv` | 7 | Monthly payroll totals (HR-sensitive) |
| `banco_movimentos.csv` | 379 | Bank statement lines with running balance |
| `diario_obra.csv` | 441 | Site diary days: weather, practicable, workforce, items in progress, incidents, change being executed |
| `eventos.csv` | 20 | Story of the period |
| `nfse_documentos.csv` | 88 | NFS-e XML and DANFSe paths (issued and received) |
| `nfe_documentos.csv` | 160 | NF-e XML, DANFE (or none), cancellation event, scanned or not |
| `medicoes_documentos.csv` | 117 | BM PDF, memória xlsx, signed scans, subcontractor measurements |
| `drive_documentos.csv` | 160 | Contracts, addenda, acceptance terms, subcontracts, schedules, budgets, photos, photo reports |
| `whatsapp_documentos.csv` | 680 | Chat exports, photos and voice notes per group, and whose phone exported them |
| `diario_documentos.csv` | 189 | Diary files and the days each one holds |
| `banco_documentos.csv` | 12 | Statement PDF and OFX per month |
| `correos.csv` | 677 | Every email: Message-ID, date, from, to, cc, subject, mailboxes that hold it, attachments, type, related record |
| `organigrama.csv/.json` | 13 | From `_COMUN/generar_organigramas.py` |

Files in `DATOS` not listed in a `*_documentos.csv`: the 6 Sienge exports and the 4 `.mbox` (their messages are in `correos.csv`).
