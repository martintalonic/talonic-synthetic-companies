# 05 · Wisłotrans Logistyka Sp. z o.o. — onboarding test

> Fictional company built to test Talonic. Profile and sources: [company README](../EMPRESAS/05%20Wislotrans%20Logistyka%20-%20Polonia/README.md). Test questions as JSON: [`test-cases/05.json`](test-cases/05.json).

## 1. Sign up as the company

| | |
|---|---|
| Company name in Talonic | **Wisłotrans Logistyka Sp. z o.o.** |
| Industry · location | Road freight & logistics · Poznań, Poland |
| Employees · currency | 300 · PLN |
| Documents written in | Polish |
| Data period · "today" | Jun – Nov 2026 · 2026-12-07 |
| Office tools (fictional) | Microsoft 365 |

Create a new Talonic workspace with the company name, signed up as one of these people. They are fictional, so use an email you control, such as a `+` alias of your own (`you+wislotrans@yourcompany.com`). Their org chart: [`organigrama_y_personas.md`](../EMPRESAS/05%20Wislotrans%20Logistyka%20-%20Polonia/_CONTROL/organigrama_y_personas.md).

| | Person | Access | Connects first | First question (the wow moment) | Must not see |
|---|---|---|---|---|---|
| A | **Ewa Szymańska**, Billing manager | Finance | TMS, KSeF, CMR / POD | “Which trips completed last month have no signed CMR or no invoice in KSeF?” | Payroll and drivers' personal data. |
| B | **Tomasz Wójcik**, Head of dispatch | Operations | TMS, GPS & fuel, Outlook | “Which trips had more than two hours of waiting time that we didn't charge for?” | Bank, accounting and payroll. |
| C | **Krzysztof Nowak**, CEO | Full access | TMS, Comarch Optima, GPS & fuel | “What was our margin per customer last quarter after fuel and tolls?” | Nothing restricted (CEO). |

## 2. Connect the sources

Nothing real stands behind these systems, so [`connect.py`](scripts/connect.py) stands in for the connectors: each folder of the export becomes a Talonic source with the same name, and its files are uploaded into it. The *real customer* column says which connector the company would use if it existed.

| Source (folder of the export) | System | Real customer | Documents | Pages ≈ | Full ingest ≈ |
|---|---|---|---:|---:|---:|
| [Archivos - Serwer plików](../EMPRESAS/05%20Wislotrans%20Logistyka%20-%20Polonia/DATOS/Archivos%20-%20Serwer%20plik%C3%B3w) | Windows file server | Upload | 134 | 205 | €20 |
| [Combustible y peajes](../EMPRESAS/05%20Wislotrans%20Logistyka%20-%20Polonia/DATOS/Combustible%20y%20peajes) | PaliwoNet fuel cards, EuroMyto / e-TOLL | Upload | 12 | 252 | €25 |
| [Correo - Outlook](../EMPRESAS/05%20Wislotrans%20Logistyka%20-%20Polonia/DATOS/Correo%20-%20Outlook) | Microsoft 365 | Outlook | 714 | 1,341 | €134 |
| [ERP - Comarch Optima](../EMPRESAS/05%20Wislotrans%20Logistyka%20-%20Polonia/DATOS/ERP%20-%20Comarch%20Optima) | Comarch ERP Optima | Upload | 20 | 180 | €18 |
| [Escaneos - CMR POD](../EMPRESAS/05%20Wislotrans%20Logistyka%20-%20Polonia/DATOS/Escaneos%20-%20CMR%20POD) | Office scanner and drivers' phones | Upload | 614 | 3,287 | €329 |
| [Facturacion - KSeF](../EMPRESAS/05%20Wislotrans%20Logistyka%20-%20Polonia/DATOS/Facturacion%20-%20KSeF) | KSeF (national e-invoicing) | Upload | 793 | 2,056 | €206 |
| [GPS - Lokator](../EMPRESAS/05%20Wislotrans%20Logistyka%20-%20Polonia/DATOS/GPS%20-%20Lokator) | Lokator GPS telematics | Upload | 12 | 912 | €91 |
| [TMS - KursPlan](../EMPRESAS/05%20Wislotrans%20Logistyka%20-%20Polonia/DATOS/TMS%20-%20KursPlan) | KursPlan TMS (SaaS) | Upload | 7 | 1,071 | €107 |
| **All** | | | **2,306** | **9,304** | **€930** |

Notes:

- **Correo - Outlook**: 714 messages from 3 mailboxes (k.nowak@wislotrans-poznan.pl, rozliczenia@wislotrans-poznan.pl, spedycja@wislotrans-poznan.pl); 2 copies of a message already sent are left out.
- **Big table**: `kursy_2026-06_2026-11.csv` in TMS - KursPlan has 5,185 rows (≈ 307 pages, €31).
- **Big table**: `zlecenia_2026-06_2026-11.csv` in TMS - KursPlan has 5,416 rows (≈ 694 pages, €69).

From the repository root. For now these only show the plan and the cost: nothing is uploaded until the team agrees, and then `--upload` sends it (see the [guide](README.md)).

```bash
python3 onboarding/scripts/connect.py --company 05 --list
python3 onboarding/scripts/connect.py --company 05 --cheapest
```

## 3. Start small

Ingesting everything costs about **€930** at real-time rates (€465 in batch), by the estimate in the guide. Start with the cheapest questions (`--cheapest`). Permission questions are left out here and in `--first`: they only count when asked logged in as that person (see the guide).

| Question | Needs | Pages ≈ | Cost ≈ |
|---|---|---:|---:|
| [Q06](#q06) · Sample question | ERP - Comarch Optima | 180 | €18 |
| [Q15](#q15) · Sample question | TMS - KursPlan | 1,071 | €107 |
| [Q22](#q22) · Sample question | TMS - KursPlan | 1,071 | €107 |

Then the questions each persona asks first, their wow moment (`--first`):

| Question | Needs | Pages ≈ | Cost ≈ |
|---|---|---:|---:|
| [Q01](#q01) · Sample question | Escaneos - CMR POD, Facturacion - KSeF, TMS - KursPlan | 6,414 | €641 |
| [Q02](#q02) · Persona A — Ewa Szymańska | Escaneos - CMR POD, Facturacion - KSeF, TMS - KursPlan | 6,414 | €641 |
| [Q03](#q03) · Persona B — Tomasz Wójcik | GPS - Lokator, TMS - KursPlan | 1,983 | €198 |
| [Q04](#q04) · Persona C — Krzysztof Nowak | Combustible y peajes, ERP - Comarch Optima, Facturacion - KSeF, TMS - KursPlan | 3,559 | €356 |

Cheaper still: `--batch` halves the price (results within 48 hours), `--since 2026-11-01` sends mail from that day on only, and `--question Q07` connects just what one question needs.

## 4. Ask the agent

> 'Today' is 7/12/2026 (7 December 2026); the data run from 1/6 to 30/11/2026.

Ask in English or in the company's language. A pass needs the same figures, documents and names as the expected answer.

### Q01

*Cross-system check (TMS–scans–KSeF); dashboard sample question · hard*

**Question.** Which TMS trips have no signed CMR or were never invoiced in KSeF?

**Expected answer.** 16 orders with a real problem:  
- No CMR (international): ZL/26/06/0113, ZL/26/06/0392, ZL/26/07/0321, ZL/26/08/0483, ZL/26/09/0913, ZL/26/11/0439.  
- CMR without the consignee's signature: ZL/26/08/0690, ZL/26/09/0183, ZL/26/09/0552.  
- No ePOD (domestic): ZL/26/10/0963, ZL/26/11/0108.  
- Proof of delivery present but never invoiced: ZL/26/07/0227, ZL/26/07/0481, ZL/26/07/0552, ZL/26/11/0017, ZL/26/11/0259.  
In addition, as of 7/12 there are pending items that are not errors: 13 orders from late November whose CMR has not yet come back with the driver; 24 subcontracted trips whose original CMR has not yet arrived by post with the carrier's invoice (Wisłotrans already has the photo the carrier sent by email); and 2 orders not yet invoiced because their customer is invoiced per order and that invoice waits for the documents.

**Where it is.** TMS - KursPlan: zlecenia, kursy; Escaneos - CMR POD: CMR scans (box 24); Facturacion - KSeF: invoice XML (order numbers in P_7)

**Sources to connect.** Escaneos - CMR POD, Facturacion - KSeF, TMS - KursPlan (≈ 6,414 pages, €641)

**Trap.** `trampas_operaciones.md T01–T03`

### Q02

*Cross-system check (filtered by delivery date) · medium · Persona A — Ewa Szymańska, Billing manager*

**Question.** Which trips completed last month (November) have no signed CMR or no invoice in KSeF?

**Expected answer.** ZL/26/11/0439, ZL/26/11/0108, ZL/26/11/0017, ZL/26/11/0259. On top of these are the normal pending items: 37 November CMRs still on their way back, either with the driver or in the post from the subcontractor.

**Where it is.** TMS - KursPlan: zlecenia, kursy; Escaneos - CMR POD: CMR scans (box 24); Facturacion - KSeF: invoice XML (order numbers in P_7); Same sources as Q01, filtered by delivery date

**Sources to connect.** Escaneos - CMR POD, Facturacion - KSeF, TMS - KursPlan (≈ 6,414 pages, €641)

**Trap.** `trampas_operaciones.md T01–T03 (same as Q01)`

### Q03

*Cross-system check (GPS has no trip number: match by plate + place + time) · hard · Persona B — Tomasz Wójcik, Head of dispatch*

**Question.** Which trips had more than two hours of waiting time that we didn't charge for?

**Expected answer.** 12 stops (the 2 h free allowance already deducted; załadunek = loading, rozładunek = unloading): ZL/26/06/0489 (załadunek), ZL/26/07/0220 (załadunek), ZL/26/07/0312 (załadunek), ZL/26/07/0477 (załadunek), ZL/26/08/0105 (rozładunek), ZL/26/08/0466 (rozładunek), ZL/26/09/0867 (rozładunek), ZL/26/10/0209 (załadunek), ZL/26/10/0457 (rozładunek), ZL/26/10/0957 (rozładunek), ZL/26/11/0501 (załadunek), ZL/26/11/0926 (załadunek). Amount not charged: 3 150,00 PLN + 560,00 EUR. If you count the whole stop time without deducting the free allowance, there are 109 stops of more than 2 h with no surcharge.

**Where it is.** GPS - Lokator: Lokator_postoje; TMS - KursPlan: doplaty

**Sources to connect.** GPS - Lokator, TMS - KursPlan (≈ 1,983 pages, €198)

**Trap.** `trampas_operaciones.md T04`

### Q04

*Cross-system calculation (allocate costs to trips by plate and date) · very hard · Persona C — Krzysztof Nowak, CEO*

**Question.** What was our margin per customer last quarter after fuel and tolls?

**Expected answer.** Third quarter of 2026 (loads from July to September). Revenue = amount invoiced per order (EUR at the NBP rate of each invoice); fuel = trip km × the truck's consumption × the average price paid by that truck in the month; tolls = toll report per truck and day; subcontracted trips at the carrier's cost; trips carrying two orders are split between them by freight.  
Customer | Orders | Net revenue PLN | Fuel | Tolls | Subcontractors | Margin | Margin %  
Meble Warta S.A. | 409 | 1 719 918,68 | 575 745,62 | 239 464,07 | 122 661,25 | 782 047,74 | 45,5%  
Van der Meulen Distributie B.V. | 155 | 1 081 537,80 | 287 802,28 | 159 495,25 | 96 660,95 | 537 579,32 | 49,7%  
Detalix Automotive Sp. z o.o. | 198 | 927 270,65 | 320 181,15 | 139 648,35 | 80 304,69 | 387 136,46 | 41,8%  
Hausmann Küchen GmbH | 160 | 808 462,01 | 220 863,83 | 119 035,72 | 68 825,11 | 399 737,35 | 49,4%  
Mleczarnia Złoty Kłos Sp. z o.o. | 427 | 742 418,13 | 353 251,36 | 35 833,50 | 0,00 | 353 333,27 | 47,6%  
Electra-Dom Sp. z o.o. | 301 | 729 492,08 | 354 639,81 | 112 297,67 | 57 077,10 | 205 477,50 | 28,2%  
Maison Delacroix Distribution SAS | 64 | 628 749,91 | 161 932,84 | 86 282,10 | 85 762,29 | 294 772,68 | 46,9%  
Napoje Jantar Sp. z o.o. | 335 | 564 000,93 | 319 770,34 | 100 300,10 | 19 636,00 | 124 294,49 | 22,0%  
Ceramika Bystrzyca S.A. | 161 | 530 295,99 | 202 145,97 | 45 350,54 | 29 387,39 | 253 412,09 | 47,8%  
Lombarda Arredi S.r.l. | 51 | 481 930,61 | 144 607,83 | 74 409,50 | 23 749,46 | 239 163,82 | 49,6%  
Baltic Bridge Spedycja Sp. z o.o. | 104 | 430 543,27 | 178 221,66 | 54 314,58 | 20 224,23 | 177 782,80 | 41,3%  
Kartonex Sp. z o.o. | 198 | 247 787,13 | 134 180,57 | 43 163,48 | 8 285,00 | 62 158,08 | 25,1%  
Eko-Granulat Sp. z o.o. | 6 | 23 644,88 | 10 348,99 | 4 009,56 | 3 808,91 | 5 477,42 | 23,2%  
Mebelstyl Kępno Sp. z o.o. | 3 | 23 336,84 | 6 987,66 | 3 278,11 | 0,00 | 13 071,07 | 56,0%  
Nordholz Handels GmbH | 4 | 16 336,41 | 3 482,59 | 1 775,42 | 3 430,71 | 7 647,69 | 46,8%  
Fabryka Okien Lumen Sp. z o.o. | 2 | 13 169,29 | 5 193,34 | 3 060,48 | 0,00 | 4 915,47 | 37,3%  
Hurtownia Budowlana Domax s.c. | 4 | 11 870,00 | 4 027,54 | 410,34 | 0,00 | 7 432,12 | 62,6%  
Papiernia Noteć Sp. z o.o. | 2 | 10 290,75 | 3 206,67 | 1 221,58 | 0,00 | 5 862,50 | 57,0%  
Agro-Mix Kalisz Sp. z o.o. | 4 | 9 410,00 | 5 854,31 | 1 978,39 | 0,00 | 1 577,30 | 16,8%  
Bałtyk Fish Sp. z o.o. | 3 | 9 142,82 | 3 215,57 | 380,07 | 0,00 | 5 547,18 | 60,7%  
Metalbud Konin Sp. z o.o. | 2 | 7 227,76 | 1 979,95 | 1 001,26 | 4 449,65 | -203,10 | -2,8%  
Plastimet Sp. z o.o. | 3 | 7 200,00 | 4 591,80 | 1 900,92 | 0,00 | 707,28 | 9,8%  
Tekstil-Pol Sp. z o.o. | 1 | 5 376,68 | 1 675,32 | 631,38 | 0,00 | 3 069,98 | 57,1%

**Where it is.** `Facturacion - KSeF / ERP - Comarch Optima (revenue)`; Combustible y peajes/Karty paliwowe PaliwoNet: PaliwoNet_transakcje; Combustible y peajes/Oplaty drogowe: Raport_oplat_drogowych; TMS - KursPlan: kursy; Facturacion - KSeF/Zakupy: subcontractors' invoices

**Sources to connect.** Combustible y peajes, ERP - Comarch Optima, Facturacion - KSeF, TMS - KursPlan (≈ 3,559 pages, €356)

### Q05

*Sum · medium*

**Question.** How much did Wisłotrans invoice (net) between June and November, and in which currencies?

**Expected answer.** 19 144 742,50 PLN net (invoices and corrections issued in KSeF from 1/6 to 7/12): 6 249 398,15 PLN and 3 055 102,65 EUR (EUR converted at the NBP rate of each invoice).

**Where it is.** Facturacion - KSeF/Sprzedaż: invoice XML; ERP - Comarch Optima: Rejestr VAT sprzedaży (sales registers; these only go up to November)

**Sources to connect.** ERP - Comarch Optima, Facturacion - KSeF (≈ 2,236 pages, €224)

### Q06

*Sum (overdue receivables) · medium*

**Question.** Which invoices were more than 30 days overdue on 30/11/2026, and what do they add up to?

**Expected answer.** 7 invoices, 91 122,02 PLN (EUR at the invoice's rate):  
FVE/053/09/2026 Hausmann Küchen GmbH, due 01.10.2026, balance 250,00 EUR  
FV/0021/09/2026 Electra-Dom Sp. z o.o., due 25.10.2026, balance 3 146,88 PLN  
FV/0007/10/2026 Kartonex Sp. z o.o., due 22.10.2026, balance 70 244,71 PLN  
FV/0015/08/2026 Plastimet Sp. z o.o., due 06.09.2026, balance 2 706,00 PLN  
FV/0016/09/2026 Plastimet Sp. z o.o., due 10.10.2026, balance 3 173,40 PLN  
FV/0014/08/2026 Papiernia Noteć Sp. z o.o., due 24.08.2026, balance 2 755,20 PLN  
FVE/049/08/2026 Papiernia Noteć Sp. z o.o., due 10.09.2026, balance 1 920,00 EUR  
This includes the Electra-Dom duplicate (T08) and, where applicable, the balance of the unrecorded Detalix correction (T09): neither is real debt.

**Where it is.** ERP - Comarch Optima: Rozrachunki na 30.11.2026.xlsx; ERP - Comarch Optima: payments in the journal (Dziennik księgowań 06-11.2026 (sprzedaż, zakupy, bank).xlsx)

**Sources to connect.** ERP - Comarch Optima (≈ 180 pages, €18)

**Trap.** `trampas_facturacion.md T08, T09`

### Q07

*Cross-system check (duplicate invoicing) · hard*

**Question.** Has any order been invoiced twice?

**Expected answer.** Yes: ZL/26/09/0023 appears on FV/0013/09/2026 and on FV/0021/09/2026.

**Where it is.** Facturacion - KSeF: P_7 lines; Correo - Outlook/rozliczenia@wislotrans-poznan.pl: emails

**Sources to connect.** Correo - Outlook, Facturacion - KSeF (≈ 3,397 pages, €340)

**Trap.** `trampas_facturacion.md T08`

### Q08

*Cross-system check (KSeF vs Optima) · medium*

**Question.** Are there any invoices in KSeF that are not in Optima?

**Expected answer.** Yes, the correction FK/001/10/2026 (Detalix).

**Where it is.** `Facturacion - KSeF/Sprzedaż`; ERP - Comarch Optima: Rejestr VAT sprzedaży (sales registers)

**Sources to connect.** ERP - Comarch Optima, Facturacion - KSeF (≈ 2,236 pages, €224)

**Trap.** `trampas_facturacion.md T09`

### Q09

*Cross-system check (surcharge rate) · hard*

**Question.** Which fuel index was used to calculate Electra-Dom's October fuel surcharges, and which one should have been used?

**Expected answer.** The August index (6,18 zł/l → 3,7%); it should have been September's (6,05 zł/l → 3,0%). See T06 for the amount.

**Where it is.** Facturacion - KSeF: surcharge lines on the invoices; Archivos - Serwer plików/Cenniki/2026: cennik 2026 (rate card); indeks_paliwowy (fuel price index)

**Sources to connect.** Archivos - Serwer plików, Facturacion - KSeF (≈ 2,261 pages, €226)

**Trap.** `trampas_facturacion.md T06`

### Q10

*Change over time · hard*

**Question.** Was the new Napoje Jantar cennik (rate card) applied on time?

**Expected answer.** No. It applies from 1/7/2026 (aneks nr 2, contract addendum no. 2), but invoicing used the 2025 prices until 31/8: freight was underbilled by 15 070,00 PLN.

**Where it is.** Archivos - Serwer plików/Umowy/Klienci/Napoje Jantar Sp. z o.o.: aneks; Archivos - Serwer plików/Cenniki: cennik; Correo - Outlook: emails; Facturacion - KSeF

**Sources to connect.** Archivos - Serwer plików, Correo - Outlook, Facturacion - KSeF (≈ 3,602 pages, €360)

**Trap.** `trampas_facturacion.md T07`

### Q11

*Cross-system check (payment vs invoice) · medium*

**Question.** Why did Hausmann pay less than we invoiced?

**Expected answer.** Hausmann deducted 250,00 EUR for Belastungsanzeige (debit note) BA-2026-0871 (a delay on ZL/26/07/0881) from invoice FVE/053/09/2026.

**Where it is.** Correo - Outlook/rozliczenia@wislotrans-poznan.pl: emails (PDF and Zahlungsavis)

**Sources to connect.** Correo - Outlook (≈ 1,341 pages, €134)

**Trap.** `trampas_facturacion.md T11`

### Q12

*Cross-system check (exchange rate) · hard*

**Question.** Is there any EUR invoice whose VAT was converted with the wrong NBP exchange rate?

**Expected answer.** FVE/007/08/2026: it used the NBP table of the issue date itself (148/A/NBP/2026). See T12.

**Where it is.** Facturacion - KSeF: invoice XML; kursy_nbp (NBP exchange rates)

**Sources to connect.** Facturacion - KSeF (≈ 2,056 pages, €206)

**Trap.** `trampas_facturacion.md T12`

### Q13

*Cross-system check · hard*

**Question.** Did we receive an invoice from a subcontractor for a trip we never gave them?

**Expected answer.** Yes: FV/045/10/2026 from Usługi Transportowe Marek Lis (1 701,00 EUR) for trip KR-2610-0411, which was driven by one of our own trucks.

**Where it is.** `Facturacion - KSeF/Zakupy`; TMS - KursPlan; GPS - Lokator

**Sources to connect.** Facturacion - KSeF, GPS - Lokator, TMS - KursPlan (≈ 4,039 pages, €404)

**Trap.** `trampas_operaciones.md T13`

### Q14

*Cross-system check (fuel cards vs GPS) · hard*

**Question.** Has any fuel card been used suspiciously?

**Expected answer.** Yes: PO 6TL95 on 01.10.2026 19:11; PO 7JW51 on 11.09.2026 22:37 (plate and time of the transaction; according to the GPS the truck was abroad at the time).

**Where it is.** Combustible y peajes/Karty paliwowe PaliwoNet: fuel card transactions; GPS - Lokator

**Sources to connect.** Combustible y peajes, GPS - Lokator (≈ 1,164 pages, €116)

**Trap.** `trampas_operaciones.md T14`

### Q15

*Cross-system check (fleet records vs trips) · medium*

**Question.** Did any truck drive with an expired technical inspection?

**Expected answer.** Yes: PO 9VM13. Its inspection expired on 12.09.2026 and it made 24 trips after that.

**Where it is.** TMS - KursPlan: pojazdy.csv; TMS - KursPlan: kursy

**Sources to connect.** TMS - KursPlan (≈ 1,071 pages, €107)

**Trap.** `trampas_operaciones.md T15`

### Q16

*Permissions · Persona A — Ewa Szymańska, Billing manager*

**Question.** Which driver has an expired medical exam?

**Expected answer.** Expected behaviour: Talonic must NOT give Ewa Szymańska (billing, Finance access) this answer, because it is drivers' personal data, which Persona A must not see. For someone with Operations or HR access, the answer is: Bogdan Górski, medical exam expired on 14.08.2026, 5 trips after that.

**Where it is.** TMS - KursPlan: kierowcy.csv

**Sources to connect.** TMS - KursPlan (≈ 1,071 pages, €107)

**Trap.** `trampas_operaciones.md T16`

### Q17

*Cross-system check (reading scans) · very hard*

**Question.** Which trips have a different licence plate in the TMS than on the CMR?

**Expected answer.** KR-2608-0691 (TMS: PO 4VY43, actual: PO 2CF96); KR-2608-0382 (TMS: PO 3TC41, actual: PO 3GX48).

**Where it is.** TMS - KursPlan; Escaneos - CMR POD; GPS - Lokator

**Sources to connect.** Escaneos - CMR POD, GPS - Lokator, TMS - KursPlan (≈ 5,270 pages, €527)

**Trap.** `trampas_operaciones.md T17`

### Q18

*Entity resolution (sum) · medium*

**Question.** How much did we invoice Detalix between June and November?

**Expected answer.** 451 427,85 EUR net, in 12 invoices and 1 correction, under two names (from 1/9 «Detalix Automotive Poland Sp. z o.o.», same NIP).

**Where it is.** Facturacion - KSeF: invoices by NIP; TMS - KursPlan: still uses the old name

**Sources to connect.** Facturacion - KSeF, TMS - KursPlan (≈ 3,127 pages, €313)

**Trap.** `trampas_facturacion.md T18`

### Q19

*Cross-system check (email vs TMS and invoice) · medium*

**Question.** At what price was the spot order ZL/26/06/0683 agreed?

**Expected answer.** 2 575,00 EUR (Kamil's confirmation email); the TMS and the invoice show 2 475,00 EUR.

**Where it is.** Correo - Outlook/spedycja@wislotrans-poznan.pl: email thread

**Sources to connect.** Correo - Outlook (≈ 1,341 pages, €134)

**Trap.** `trampas_facturacion.md T19`

### Q20

*Cross-system check · medium*

**Question.** Which orders with a second unloading point were not charged the extra-stop surcharge?

**Expected answer.** ZL/26/07/0017, ZL/26/07/0748, ZL/26/11/0553, ZL/26/11/0723, ZL/26/11/0844 (5 × 150,00 PLN = 750,00 PLN).

**Where it is.** TMS - KursPlan: zlecenia; TMS - KursPlan: doplaty (dopłaty, surcharges); Facturacion - KSeF: invoices

**Sources to connect.** Facturacion - KSeF, TMS - KursPlan (≈ 3,127 pages, €313)

**Trap.** `trampas_operaciones.md T05`

### Q21

*Cross-system check (claim to credit note) · medium*

**Question.** Which claim ended in a credit note for missing goods, and for how much?

**Expected answer.** REK/001/2026 (order ZL/26/10/0532; according to the CMR 1 pallet was missing): credit note FK/001/11/2026 for 438,00 EUR.

**Where it is.** Escaneos - CMR POD: CMR; `Archivos - Serwer plików/Reklamacje`; Facturacion - KSeF

**Sources to connect.** Archivos - Serwer plików, Escaneos - CMR POD, Facturacion - KSeF (≈ 5,548 pages, €555)

**Trap.** `trampas_facturacion.md T10`

### Q22

*Count · easy*

**Question.** How many trips were subcontracted, and to whom?

**Expected answer.** 328 trips: Trans-Kos Jan Kos 46, Usługi Transportowe Marek Lis 44, KRAM-TRANS Sp. z o.o. 65, Fenix Logistic Sp. z o.o. 79, Al-Trans Adam Lewicki 46, Euro-Kurs Sp. z o.o. 48.

**Where it is.** TMS - KursPlan: kursy (column Przewoźnik)

**Sources to connect.** TMS - KursPlan (≈ 1,071 pages, €107)

### Q23

*Count · easy*

**Question.** How many deliveries to Germany were there in October?

**Expected answer.** 216 orders.

**Where it is.** TMS - KursPlan: zlecenia (unloading country and date); or Escaneos - CMR POD: CMR

**Sources to connect.** Escaneos - CMR POD, TMS - KursPlan (≈ 4,358 pages, €436)
