# 03 · Tulpwerk Software B.V. — Ground truth (`verdad`)

> **Never uploaded to Talonic.** This folder is the answer key: what really happened in the company, from which every document in `DATOS` is generated and against which Talonic's answers are checked.
> Spec: `../ficha.md`. Org chart and personas: `../organigrama_y_personas.md`.

## How it is made

- Generator: `_COMUN/generadores/verdad_03_tulpwerk.py` (helpers in `comun.py`). Python 3, standard library only, fixed seed: running it again gives byte-identical files (about 1 second).
- Regenerate from the `EMPRESAS` folder: `python3 _COMUN/generadores/verdad_03_tulpwerk.py`, then the documents: `python3 _COMUN/generadores/datos_03_tulpwerk.py --clean`.
- `organigrama.csv` / `organigrama.json` come from `_COMUN/generar_organigramas.py`, not from this generator.
- The subscription book is simulated from each customer's first contract (from March 2019): every anniversary applies the indexation and the users true-up, every billing period gives a Stripe invoice, every invoice a payment (or a failure), every payment a weekly payout, and the Stripe→Exact connector books all of it. The tables keep 2025–2026 (invoices, charges, payouts) or the full 2026 ledger (Exact), and the documents in `DATOS` cover June–November 2026.
- Two views of every amount: **contract** (what the signed documents and agreements say should be billed) and **Stripe** (what was billed). They differ only where a trap says so (`hechos.csv`).

## Conventions

- CSV in UTF-8 with BOM, comma separator, dot as decimal mark, dates `YYYY-MM-DD`. Lists inside a cell are joined with `|`.
- Money in EUR. `net` excludes VAT, `total` includes it. In `stripe_facturas.csv`, `diff_total = total − expected_total` (negative = underbilled).
- Customer codes `C001`–`C142` (gaps are on purpose: blocks per sector). People use the org-chart IDs (`tw01`…) and `tx01`–`tx08` for named team members outside the org chart.
- Period documented: 1 Jun – 30 Nov 2026. Export day: 7 Dec 2026.

## Key answers

| Question | Answer |
|---|---|
| Customers | 108 in the books; 97 active at 31 May 2026; 8 new and 3 lost in the period; 102 active at 30 Nov 2026 |
| ARR at 30 Nov 2026 | Contracted EUR 7,547,914.68 (MRR 628,992.89); billed by Stripe EUR 7,293,981.84 a year (MRR 607,831.82) |
| Invoiced 2025 (net) | EUR 6,669,709.52 |
| Renewed in HubSpot without a Stripe charge (sample question) | See `_resumen.json` → `sample_question_renewed_without_charge`: Eemhorst (no invoice at all, ACV EUR 213,477.24), Kuipers (open in Stripe, paid to the bank), Hoge Veluwe (overdue, unpaid) and three 1 Nov renewals not yet due (De Boomhut, Glansrijk, Rivierenland) |
| Indexation not applied (Persona C) | Lindewaerde (1 Jul), Bouwmarkt Hoekstra (1 Sep), Pflegedienst Rheinaue (1 Oct), Glansrijk (1 Nov) — `hechos.csv` T10 |
| Renewing in 90 days with escalations or unpaid invoices (Persona B, from 8 Dec 2026) | Hotel De Domtoren, Wachtpost Beveiliging (HubSpot shows the wrong date), Speelwijs, Venlo Fulfilment, Zorghuis Veluwezoom — `_resumen.json` → `persona_b_renewing_90d_with_issues` |
| Stripe invoices not in Exact | 12 invoices of 1 Oct 2026 finalised before 09:20 (connector down), EUR 83,406.01 — `stripe_facturas.csv` `exact_synced = false` |
| Exact open receivables at 30 Nov 2026 | `exact_openstaande_posten.csv` (month `2026-11`) |
| BTW 2026 | `btw_aangifte.csv`: rubrieken as filed for Q1, Q2 and Q3 2026 |

All totals are recomputed on every run in `_resumen.json`.

## Tables

| File | What it holds |
|---|---|
| `empresa.json` | Company identifiers, bank, Stripe account, people outside the org chart, the Heuvelrug shared service centre |
| `personas.csv` | Every person who writes or signs, with e-mail; `in_org_chart = false` for the 8 extra team members |
| `indices.csv` | Fictional CBS series: CPI and CAO wages, year-on-year %, Jan 2019 – Oct 2026 |
| `precios.csv` | Price lists 2019–2026 per plan and tier, add-ons, SKU and Stripe product id |
| `clientes.csv` | 108 customers with every name they go by (HubSpot, legal, Stripe, Exact, former name), identifiers (VAT, KvK/register, IBAN), contract basics, owner and CSM, status, HubSpot company id, Stripe customer ids, Exact debtor codes, invoice prefix, contracted and billed MRR in Nov 2026 |
| `contactos.csv` | Customer contacts: signatory, finance (often a shared mailbox), application admin |
| `contratos.csv` | 127 contract documents: 108 initial (Subscription Agreement + Order Form + DPA), 12 upsell and 7 negotiated renewal Order Forms; price, discount, add-ons, indexation basis and cap, notice, fixed-price clauses, special terms |
| `indexaciones.csv` | Every anniversary from 2025: index used, cap, % applied by contract and by Stripe, users before and after, unit price contract vs Stripe, trap |
| `stripe_suscripciones.csv` | Subscriptions: status, cancel at period end, items and monthly amount as Stripe has them, coupon |
| `stripe_facturas.csv` | Every Stripe invoice from 2025: period, billing reason, amounts billed and expected, status, payment, Exact number and whether it reached Exact, trap |
| `stripe_facturas_lineas.csv` | Invoice lines (including prorations) |
| `stripe_cobros.csv` | Payment attempts (charges): card `ch_`, SEPA and bank transfer `py_`, failures with SEPA reason codes, fee, payout |
| `stripe_reembolsos.csv` / `stripe_notas_credito.csv` | Refunds and credit notes |
| `stripe_payouts.csv` / `stripe_balance.csv` | Weekly payouts and every balance transaction that makes them up |
| `hubspot_deals.csv` | Deals in the three pipelines (New Business, Renewals, Expansion) with stage, amount as HubSpot shows it, close date, renewal date, trap |
| `hubspot_line_items.csv` | Deal line items |
| `hubspot_tickets.csv` | Service tickets (escalations and routine) |
| `hubspot_prospects.csv` | Prospects in the pipeline that are not customers |
| `exact_deudores.csv` / `exact_acreedores.csv` | Debtors (one per Stripe customer, plus the second Gooi & Vecht debtor) and creditors |
| `exact_ventas.csv` / `exact_compras.csv` | Sales journal (2025–2026) and purchase invoices (Oct 2025 – Nov 2026) |
| `exact_diario_2026.csv` | Every ledger line of 2026, starting with the opening balance of 1 Jan 2026 |
| `exact_openstaande_posten.csv` | Open receivables at each month end, Jun–Nov 2026 (unapplied payments have numbers `BET-…`) |
| `btw_aangifte.csv` | VAT returns 2026 Q1–Q3 (rubrieken 1a, 3b, 4a, 4b, 5a, 5b, 5g), filing and payment |
| `nominas.csv` | Monthly payroll totals (no individual data) |
| `mrr_mensual.csv` | MRR per customer and month, contract vs Stripe |
| `hechos.csv` | The 28 traps (T01–T28): what happened, where it shows, the correct answer, the naive answer and the amount |
| `eventos.csv` | Timeline of the period |
| `_resumen.json` | Totals and key answers |

Written by the DATOS generator (`datos_03_tulpwerk.py`), one row per document:

| File | What it holds |
|---|---|
| `contratos_documentos.csv` | 471 DocuSign PDFs: envelope id and subject, contract, customer, document type, language, version of the terms, signing timestamps and signers, pages; the declined Münster envelope has `status = declined` |
| `stripe_documentos.csv` | 217 Stripe PDFs (215 invoices of the period, 2 credit notes) and their path |
| `drive_documentos.csv` | 89 Drive files with their kind and customer; `note` marks the restricted ones and the gaps of the indexation sheet |
| `correos.csv` | 457 messages: thread, position, date, sender, recipients, subject, attachments, the exported mailboxes that hold each one (`mailboxes`; empty for 3 originals seen only quoted in a reply or forward), kind, customer, trap |
| `slack_mensajes.csv` | 12,999 Slack messages (13 channels and 4 DMs) with `ts`, author, thread and trap |
| `llamadas.csv` | 17 Zoom calls: date, customer, kind, participants, language, minutes, cues, transcript and notes paths, trap |

`_CONTROL/trampas_*.md` and `_CONTROL/preguntas_y_respuestas.md` are generated from these tables by `d03/control.py`; `d03/verificar.py` runs the checks of the playbook §9.
