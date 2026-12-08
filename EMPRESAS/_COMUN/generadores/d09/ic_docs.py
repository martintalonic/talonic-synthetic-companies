"""The Intercompany folder: every IC invoice (PDF), the intra-group agreements, the internal price list, the monthly
IC reconciliation workbooks (Maria Nilsson), the signed balance confirmations at 30 Sep and the interest workbook."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal

from .base import (D, V, CO, IC, IC_LINES, Out, F_IC, n_sv, n_en, n_de, d_sv, d_de, d_es, d_uk, q, Z, START, END, PERIOD,
                   MAN_SV, MONTHS_EN, reg, ic_name, R, JOHAN, KARIN, MARIA, ERIK, PER, JENS, CLAUDIA, JAVIER, CARMEN, SIMON, AMY)
from . import fakturor, contract
from .avtal_long import table_annex, TP_ANNEX_MORE, MSA_ANNEX_MORE, loan_schedules, TP_EXTRA, MSA_EXTRA, LOAN_EXTRA, LOAN_MORE, tp_ranges_table, msa_cost_table
from .contract import SC

PAIR_SV = {"DE": "Tyskland", "ES": "Spanien", "UK": "Storbritannien", "SE": "Sverige", "NG": "Moderbolaget"}


def folder(*p):
    return Out.p(F_IC, *p)


def inv_name(x):
    """File names as each issuer's system saves them."""
    if x["seller"] == "DE":
        return f"RE_{x['number']}_LQDE_an_LQES.pdf"
    kind = {"goods": "Faktura", "credit": "Kreditfaktura", "fee": "Faktura", "interest": "Räntefaktura"}[x["kind"]]
    return f"{kind}_{x['number']}_{ic_name(x['buyer']).replace(' ', '_').replace('.', '')}.pdf"


def invoices(sample=False):
    docs = [x for x in IC if x["kind"] != "dividend" and x["date"] >= START]
    if sample:
        want = [lambda x: x["seller"] == "SE" and x["kind"] == "goods" and x["buyer"] == "UK" and x["date"] >= dt.date(2026, 9, 1),
                lambda x: x["kind"] == "credit" and x["trap"] == "T04", lambda x: x["kind"] == "fee" and x["buyer"] == "ES",
                lambda x: x["trap"] == "T08", lambda x: x["seller"] == "DE", lambda x: x["trap"] == "T06"]
        docs = [next(x for x in docs if f(x)) for f in want]
    for x in docs:
        sub = f"{x['date'].year}-{x['date'].month:02d}"
        p = folder("Fakturor", sub, inv_name(x))
        (fakturor.sap_invoice_de_es if x["seller"] == "DE" else fakturor.fortnox_invoice)(x, p)
        reg(p, "ic_invoice", x["seller"], ref=x["id"], date=x["date"], trap=x["trap"])
    return len(docs)


# ------------------------------------------------------------------ agreements
BOILER = [
    ("Confidentiality", ["Each party keeps confidential all information about the other parties' business obtained under this Agreement, "
                         "except as required by law, by a tax authority or by the rules of a stock exchange, and except towards its auditors and advisers."]),
    ("Information and audit", ["Each party gives Group Finance access to the books and records needed to verify the charges under this Agreement "
                               "and to prepare transfer-pricing documentation, and answers requests from tax authorities within the time they set."]),
    ("Taxes", ["Each party bears its own taxes. Where withholding tax applies to a payment, the payer deducts it, pays it to the competent authority "
               "and delivers the receipt; the parties cooperate to apply any reduced treaty rate or exemption."]),
    ("Notices", ["Notices are given in writing by e-mail to the finance function of the receiving party (Sweden: ekonomi@lindqvistgroup.se; "
                 "Germany: buchhaltung@lindqvist-group.de; Spain: administracion@lindqvist.es; United Kingdom: accounts@lindqvist.co.uk) "
                 "with a copy by letter to the registered office."]),
    ("Assignment", ["No party may assign or transfer its rights or obligations without the prior written consent of the other parties, "
                    "except to another company of the Lindqvist Group."]),
    ("Entire agreement and amendments", ["This Agreement and its annexes contain the entire agreement between the parties on its subject matter. "
                                         "Amendments are valid only if made in writing and signed by authorised representatives of the parties concerned."]),
    ("Severability", ["If any provision is held invalid, the remaining provisions remain in force and the parties replace the invalid provision "
                      "with a valid one that comes as close as possible to its economic purpose."]),
]


def _annex_tp():
    rows = [["Product group", "Typical articles", "Main manufacturers"],
            ["Bearings (BRG)", "Deep groove, spherical roller, taper roller, cylindrical roller bearings; housed units", "Brenner Wälzlager GmbH, Rodamientos Navarra S.A."],
            ["Power transmission (PTR)", "V-belts, timing belts, roller chains and sprockets, couplings, taper bushes, geared motors", "Tecnotrasmissioni Lombarda S.p.A., Kettenwerk Bayreuth GmbH"],
            ["Pneumatics (PNE)", "ISO cylinders, valves, FRL units, push-in fittings, PU tubing", "Pneumatik Werke Stade GmbH"],
            ["Hydraulics (HYD)", "Hoses, gear pumps, directional valves, filters, cylinders, fittings", "Hydroflex Oy, Västsvenska Hydraulikcentralen AB"],
            ["Seals (SEA)", "O-rings, shaft seals, V-rings, packing, hydraulic seal kits", "Dichtungstechnik Rhein-Main GmbH, Svenska Tätningsfabriken AB"],
            ["Maintenance (MRO)", "Lubricants, pullers, induction heaters, alignment and condition-monitoring tools", "Smörjteknik i Göteborg AB, Verktygsgrossisten Mölndal AB"]]
    ex = [["Step", "Example: article LQ-BRG-1134 (6208-2RS)", "Value"],
          ["1", "Landed cost per unit in the item register", "SEK 96.00"], ["2", "Mark-up 6 %", "SEK 5.76"],
          ["3", "Transfer price in SEK", "SEK 101.76"], ["4", "Price List Rate EUR (budget FY 2026/27)", "11.10"],
          ["5", "Transfer price in EUR (rounded to the cent)", "EUR 9.17"]]
    return [D.P("ANNEX 1 – PRODUCT SCOPE", "cl", SC), D.table(rows, [38 * D.mm, 76 * D.mm, 52 * D.mm], font_size=8.5, S=SC), D.Spacer(1, 8),
            D.P("ANNEX 2 – CALCULATION OF THE TRANSFER PRICE", "cl", SC), D.table(ex, [14 * D.mm, 110 * D.mm, 40 * D.mm], right=(2,), font_size=8.5, S=SC),
            D.Spacer(1, 8), D.P("ANNEX 3 – PRICE LIST GOVERNANCE", "cl", SC),
            D.P("The order desk prepares the Internal Price List in the item register; the Group Controller checks the mark-up and the rate against "
                "this Agreement before the list is activated in the invoicing system; the list, the check and the approval are filed in the Group's "
                "Intercompany folder. Changes during the year follow the same steps.", "j", SC)]


def _annex_loan(co, amt, rate_, basis, date):
    rows = [["Interest period", "Days", "Basis", "Interest"]]
    if co == "DE":
        for a, b, dd in (("01.04.2026", "30.06.2026", 91), ("01.07.2026", "30.09.2026", 92), ("01.10.2026", "31.12.2026", 92)):
            rows.append([f"{a} – {b}", str(dd), "360", f"EUR {n_en(q(Decimal('4000000') * Decimal(rate_) / 100 * dd / 360))}"])
    elif co == "UK":
        for a, b, dd in (("01/12/2025", "31/05/2026", 182), ("01/06/2026", "30/11/2026", 183)):
            rows.append([f"{a} – {b}", str(dd), "365", f"GBP {n_en(q(Decimal('1500000') * Decimal(rate_) / 100 * dd / 365))}"])
    else:
        for a, b in (("01/06/2025", "31/05/2026"), ("01/06/2026", "31/05/2027")):
            rows.append([f"{a} – {b}", "360", "360", "EUR 54,000.00"])
    return [D.P("SCHEDULE 1 – INTEREST PERIODS (ILLUSTRATIVE)", "cl", SC), D.table(rows, [62 * D.mm, 20 * D.mm, 20 * D.mm, 50 * D.mm], right=(3,), font_size=9, S=SC),
            D.Spacer(1, 8), D.P("SCHEDULE 2 – PAYMENT INSTRUCTIONS", "cl", SC),
            D.P(f"Payments to Lindqvist Nordic Group AB, {CO['NG']['bank']}, IBAN {CO['NG']['iban']}, BIC {CO['NG']['bic']}, quoting the interest note number. "
                "Payments in EUR or GBP are made in the currency of the Loan without deduction of bank charges.", "j", SC)]


def _signers_all():
    return [("Lindqvist Sverige AB", PER["name"], "Verkställande direktör", True),
            ("Lindqvist Deutschland GmbH", JENS["name"], "Geschäftsführer", True),
            ("Lindqvist Ibérica S.L.", JAVIER["name"], "Administrador único", True),
            ("Lindqvist UK Ltd", SIMON["name"], "Director", True)]


def tp_agreement():
    parties = ["(1) Lindqvist Sverige AB, reg. no. 559892-3323, Exportgatan 46, 422 46 Hisings Backa, Sweden (the \"Distributor\");",
               "(2) Lindqvist Deutschland GmbH, HRB 118452 (Amtsgericht Hamburg), Billbrookdeich 210, 22113 Hamburg, Germany;",
               "(3) Lindqvist Ibérica S.L., NIF B21726617, Calle Ciudad de Sevilla 27, 46988 Paterna (Valencia), Spain;",
               "(4) Lindqvist UK Ltd, company no. 10284417, Unit 7, Westinghouse Road, Trafford Park, Manchester M17 1PG, United Kingdom;",
               "(2) to (4) each a \"Buyer\" and together the \"Buyers\"; all parties are wholly owned subsidiaries of Lindqvist Nordic Group AB."]
    cl = [
        ("Background", ["The Distributor operates the Group's central warehouse in Gothenburg and purchases bearings, power-transmission, "
                        "pneumatic, hydraulic and sealing products and maintenance supplies from third-party manufacturers. The Buyers "
                        "resell such products to customers in their own markets. This Agreement sets the terms on which the Distributor "
                        "supplies the Buyers, in accordance with the arm's length principle of Article 9 of the OECD Model Tax Convention "
                        "and the OECD Transfer Pricing Guidelines (2022)."]),
        ("Definitions", ["- \"Cost\" means the Distributor's landed purchase cost of a product (supplier price net of discounts, inbound "
                         "freight, duties and handling), as recorded in the Distributor's item register.",
                         "- \"Internal Price List\" means the list of transfer prices per article and currency issued under the Transfer price clause.",
                         "- \"Price List Rate\" means the budget exchange rate of the Group for the fiscal year (EUR and GBP against SEK) "
                         "published by Group Finance before 1 June each year."]),
    ] + [(h, ps + ([tp_ranges_table()] if h == "Benchmark results" else [])) for h, ps in TP_EXTRA] + [
        ("Supply", ["The Buyers place orders through the Group's order desk. The Distributor ships weekly (Germany: Thursday, "
                    "Spain: Tuesday, United Kingdom: Wednesday) FCA Gothenburg (Incoterms 2020). Risk passes on hand-over to the carrier."]),
        ("Transfer price", ["The transfer price of each article is the Cost plus a mark-up of six per cent (6 %). The mark-up reflects "
                            "the routine distribution functions performed by the Distributor, as benchmarked in the Group's "
                            "transfer-pricing documentation (interquartile range 4.1 % – 7.9 %, median 5.8 %).",
                            "Transfer prices are expressed in the Buyer's currency (EUR for Germany and Spain, GBP for the United Kingdom), "
                            "converting the SEK price at the Price List Rate. Group Finance issues the Internal Price List before each fiscal year and "
                            "revises it within ten (10) business days when the manufacturers change their prices by more than two per cent (2 %).",
                            "No other mark-up, surcharge or handling fee may be invoiced to the Buyers without an amendment to this Agreement."]),
        ("Invoicing and payment", ["The Distributor invoices each shipment on the day of dispatch, in the Buyer's currency, from its "
                                   "ordinary invoicing system. Payment terms are sixty (60) days net. Returns and price corrections are "
                                   "handled exclusively by credit notes; deductions from payments are not permitted unless a credit note has been issued.",
                                   "Intra-Community supplies to Germany and Spain are exempt in Sweden and taxed by the Buyer (reverse charge). Supplies to "
                                   "the United Kingdom are exports; the Buyer accounts for import VAT."]),
        ("Year-end review", ["Within three months after the end of each fiscal year (31 May), Group Finance verifies that each Buyer's "
                             "operating margin lies within the arm's length range. Any adjustment is made by a separate invoice or credit note "
                             "referring to this clause."]),
        ("Documentation", ["The parties keep the documentation required by Swedish (Chapter 39, Sections 15–16 of the Income Tax Act), German "
                           "(§ 90 Abs. 3 AO), Spanish (art. 18 LIS) and UK (TIOPA 2010, Part 4) law, and assist each other in tax audits."]),
        ("Term", ["This Agreement applies to deliveries from 1 April 2023 and replaces all previous arrangements. It runs until "
                  "terminated by any party with six (6) months' notice to the end of a fiscal year."]),
    ] + BOILER + [
        ("Governing law and disputes", ["This Agreement is governed by Swedish law. Disputes are settled by arbitration under the Rules for "
                                        "Expedited Arbitrations of the SCC Arbitration Institute; the seat of arbitration is Gothenburg."]),
    ]
    p = folder("Avtal", "Transfer Pricing Agreement 2023 - Lindqvist Sverige - signed.pdf")
    contract.render(p, "TRANSFER PRICING AGREEMENT", "for the supply of goods within the Lindqvist Group", parties, cl, _signers_all(),
                    place_date="Gothenburg / Hamburg / Paterna / Manchester, 28 March 2023", author="Lindqvist Nordic Group AB", annex=_annex_tp() + table_annex(TP_ANNEX_MORE, {3: [70, 45, 45]}),
                    scan="tp2023", when=dt.datetime(2023, 3, 30, 14, 5))
    return reg(p, "ic_agreement_tp", "SE", date=dt.date(2023, 3, 28))


FEES_OLD = {"SE": ("SEK", "1 590 000,00", "48,5 %"), "DE": ("EUR", "79 400,00", "27,0 %"), "ES": ("EUR", "35 190,00", "12,0 %"), "UK": ("GBP", "31 800,00", "12,5 %")}
FEES_NEW = {"SE": ("SEK", "1 562 400,00", "48,0 %"), "DE": ("EUR", "82 110,00", "28,0 %"), "ES": ("EUR", "32 260,00", "11,0 %"), "UK": ("GBP", "33 060,00", "13,0 %")}


def msa():
    parties = ["(1) Lindqvist Nordic Group AB, reg. no. 556352-1508, Exportgatan 46, 422 46 Hisings Backa, Sweden (the \"Service Provider\"); and",
               "(2) Lindqvist Sverige AB, Lindqvist Deutschland GmbH, Lindqvist Ibérica S.L. and Lindqvist UK Ltd (each a \"Recipient\")."]
    cl = [("Services", ["The Service Provider renders to the Recipients the following group services: general management and strategy; "
                        "group finance, consolidation and treasury; IT infrastructure, ERP support and licences; HR policies and "
                        "management development; insurance and legal coordination (the \"Services\"). Shareholder activities of the "
                        "Service Provider are not Services and are not charged."]),
          ] + MSA_EXTRA[:1] + [("Cost pool", ["The charge is based on the budgeted cost of the functions rendering the Services (personnel, IT licences "
                         "and hosting, external advisers, office and travel), excluding shareholder costs, for each fiscal year (1 June – 31 May) "
                         "(the \"Cost Pool\")."]),
          ("Mark-up and allocation", ["The Cost Pool is charged with a mark-up of five per cent (5 %), in line with the simplified "
                                      "approach for low value-adding intra-group services (OECD Guidelines, Chapter VII, section D).",
                                      "The charge is allocated to the Recipients by an allocation key equal to each Recipient's share of the Group's "
                                      "external net revenue in the preceding fiscal year. The key, the Cost Pool and the resulting fixed monthly "
                                      "fee per Recipient, in the Recipient's currency at the Group's budget rate, are set out in Annex 1, which "
                                      "Group Finance updates before 1 June each year."]),
          ("Invoicing and payment", ["The Service Provider invoices the monthly fee on the last business day of each month. Payment "
                                     "terms are thirty (30) days net. VAT: domestic Swedish VAT for Lindqvist Sverige AB; reverse charge for the other Recipients."]),
          ("True-up", ["Within three months after the fiscal year, the fees invoiced are compared with the actual Cost Pool plus 5 % "
                       "and the difference is invoiced or credited using the same allocation key."]),
          ("Term", ["This Agreement applies from 1 June 2023 and continues until terminated with six (6) months' notice to the end of a fiscal year."]),
          ] + MSA_EXTRA[1:3] + [("Budgeted Cost Pool FY 2026/27", [msa_cost_table()])] + MSA_EXTRA[3:] + BOILER + [
          ("Governing law", ["Swedish law. Courts of Gothenburg (Göteborgs tingsrätt) as first instance."])]
    signers = [("Lindqvist Nordic Group AB", JOHAN["name"], "Verkställande direktör", True), ("Lindqvist Nordic Group AB", KARIN["name"], "Ekonomidirektör", True)] + _signers_all()
    p = folder("Avtal", "Management Services Agreement 2023 signed.pdf")
    contract.render(p, "MANAGEMENT SERVICES AGREEMENT", "between Lindqvist Nordic Group AB and its subsidiaries", parties, cl, signers,
                    place_date="Gothenburg, 1 June 2023", author="Lindqvist Nordic Group AB", scan="msa2023",
                    annex=table_annex(MSA_ANNEX_MORE, {4: [20, 40, 72, 28], 5: [48, 30, 18, 32, 32]}), when=dt.datetime(2023, 6, 12, 11, 0))
    reg(p, "ic_agreement_msa", "NG", date=dt.date(2023, 6, 1))
    out = [p]
    for ver, fees, pool, date, rev in (("2025", FEES_OLD, "36 100 000", dt.date(2025, 6, 2), "SEK 2 236 million (FY 2024/25)"),
                                       ("2026", FEES_NEW, "37 200 000", dt.date(2026, 6, 1), "SEK 2 389 million (FY 2025/26)")):
        rows = [["Recipient", "Allocation key", "Currency", "Monthly fee (net)"]]
        for k in ("SE", "DE", "ES", "UK"):
            c, f, key = fees[k]
            rows.append([ic_name(k), key, c, f])
        cl = [("Cost Pool", [f"Budgeted Cost Pool for the fiscal year {date.year}/{str(date.year + 1)[2:]}: SEK {pool}. Mark-up 5 %. "
                             f"Total charge: SEK {n_sv(Decimal(pool.replace(' ', '')) * Decimal('1.05'), 0)}."]),
              ("Allocation key", [f"Share of the Group's external net revenue in the preceding fiscal year ({rev}), rounded to half a percentage point."]),
              ("Monthly fees", [D.table(rows, [62 * D.mm, 30 * D.mm, 22 * D.mm, 40 * D.mm], right=(1, 3), font_size=9, S=SC),
                                "Budget rates: EUR 1 = SEK " + ("11.10" if ver == "2026" else "11.35") + ", GBP 1 = SEK " +
                                ("12.80" if ver == "2026" else "13.20") + ".",
                                f"This Annex applies to fees for the months June {date.year} to May {date.year + 1} and replaces the previous Annex 1."])]
        p = folder("Avtal", f"MSA Annex 1 - fee schedule FY{date.year}-{str(date.year + 1)[2:]}.pdf")
        contract.render(p, "ANNEX 1 TO THE MANAGEMENT SERVICES AGREEMENT", f"Fee schedule for the fiscal year {date.year}/{str(date.year + 1)[2:]}",
                        [], cl, [("Lindqvist Nordic Group AB", KARIN["name"], "Group CFO", True)], place_date=f"Gothenburg, {date.day} {MONTHS_EN[date.month]} {date.year}",
                        author="Lindqvist Nordic Group AB")
        out.append(reg(p, "ic_msa_annex", "NG", date=date))
    return out


def loans():
    specs = [("DE", "EUR 4,000,000.00", "4.10", "actual/360", "quarterly in arrears on 31 March, 30 June, 30 September and 31 December",
              dt.date(2024, 3, 1), "28 February 2029", "Lindqvist Deutschland GmbH", JENS, "Geschäftsführer",
              "This Agreement replaces the loan agreement of 1 March 2022 (EUR 3,000,000 at 4.60 %), which was repaid in full on 29 February 2024."),
             ("UK", "GBP 1,500,000.00", "5.85", "actual/365", "half-yearly in arrears on 31 May and 30 November; the Borrower accrues interest monthly",
              dt.date(2023, 12, 1), "30 November 2028", "Lindqvist UK Ltd", SIMON, "Director", ""),
             ("ES", "EUR 1,200,000.00", "4.50", "30/360", "annually in arrears on 31 May",
              dt.date(2022, 6, 1), "31 May 2027", "Lindqvist Ibérica S.L.", JAVIER, "Administrador único", "")]
    out = []
    for co, amt, rate_, basis, sched, date, mat, name, who, tit, extra in specs:
        cl = LOAN_EXTRA[:1] + [("The Loan", [f"The Lender makes available to the Borrower a term loan of {amt} (the \"Loan\"), disbursed on {date.day} {MONTHS_EN[date.month]} {date.year}, "
                            "to finance working capital and stock in the Borrower's market."] + ([extra] if extra else [])),
              ("Interest", [f"The Loan bears interest at a fixed rate of {rate_} per cent per annum, calculated on an {basis} basis.",
                            f"Interest is payable {sched}. The Lender issues an interest note for each interest period; payment is due thirty (30) days after the note."]),
              ("Arm's length", ["The rate has been set by reference to the Borrower's stand-alone credit rating (BB, estimated) and "
                                "comparable bank financing in the Borrower's currency at the date of this Agreement."]),
              ("Repayment", [f"The Loan is repaid in one instalment on {mat}. The Borrower may prepay in whole or in part on any interest date "
                             "with thirty (30) days' notice."]),
              ("Subordination and events of default", ["The Loan ranks pari passu with the Borrower's other unsecured debt. Events of default "
                                                       "are non-payment for more than thirty days and insolvency of the Borrower."]),
              ] + LOAN_EXTRA[1:] + LOAN_MORE + [("Representations", ["The Borrower represents that it is duly incorporated, that this Agreement has been duly authorised by its "
                                   "management and, where required, its shareholders' resolution, and that the Loan does not breach any other agreement."]),
              ("Information undertakings", ["The Borrower delivers its monthly trial balance to Group Finance within five business days after each month "
                                            "end and its audited annual accounts within six months after each fiscal year end."]),
              ("Costs", ["Each party bears its own costs. No arrangement fee or commitment fee is charged."])] + BOILER[2:] + [
              ("Governing law", ["Swedish law. Courts of Gothenburg."])]
        p = folder("Avtal", f"Loan Agreement NG-{co} {date.year}.pdf")
        contract.render(p, "INTRA-GROUP LOAN AGREEMENT", f"Lindqvist Nordic Group AB (Lender) and {name} (Borrower)",
                        [f"Lindqvist Nordic Group AB, reg. no. 556352-1508 (the \"Lender\"), and {name} (the \"Borrower\") agree as follows:"],
                        cl, [("Lindqvist Nordic Group AB", KARIN["name"], "Group CFO", True), (name, who["name"], tit, True)],
                        place_date=f"Gothenburg, {date.day} {MONTHS_EN[date.month]} {date.year}", author="Lindqvist Nordic Group AB",
                        annex=_annex_loan(co, amt, rate_, basis, date) + [D.PageBreak()] + loan_schedules(co, amt, rate_), scan=f"loan{co}", when=dt.datetime(date.year, date.month, date.day, 15, 0))
        out.append(reg(p, "ic_loan_agreement", "NG", ref=f"LOAN-{co}", date=date))
    return out


def price_list():
    rows_e = [["Artikelnr", "Benämning", "Produktgrupp", "Kostnad SEK (från 2026-09-01)", "Påslag", "Prislistekurs", "Internpris EUR"]]
    rows_g = [["Artikelnr", "Benämning", "Produktgrupp", "Kostnad SEK (från 2026-09-01)", "Påslag", "Prislistekurs", "Internpris GBP"]]
    for p in V.PRODUCTS:
        c = q(p["cost_sek"] * V.PRICE_INCREASE)
        rows_e.append([p["sku"], p["description"], p["family_name"], c, 0.06, 11.10, V.ic_unit_price(p, dt.date(2026, 9, 1), "EUR", "DE")])
        rows_g.append([p["sku"], p["description"], p["family_name"], c, 0.08, 12.80, V.ic_unit_price(p, dt.date(2026, 9, 1), "GBP", "UK")])
    p = folder("Internprislista", "Internprislista FY2026-27 rev 2026-09-01.xlsx")
    D.xlsx(p, [dict(name="KONCERN-EUR", rows=rows_e, formats={4: "0%", 5: "0.00"}), dict(name="KONCERN-GBP", rows=rows_g, formats={4: "0%", 5: "0.00"}),
               dict(name="Info", rows=[["Internprislista enligt Transfer Pricing Agreement 2023-04-01"], ["Reviderad 2026-09-01 efter leverantörernas prishöjning (+4 %)."],
                                       ["Upprättad av: Johanna Sundqvist, orderdesk. Kontrollerad: -"]])],
           creator="Johanna Sundqvist", when=dt.datetime(2026, 8, 28, 16, 40))
    return reg(p, "ic_price_list", "SE", date=dt.date(2026, 9, 1), trap="T10")


# ------------------------------------------------------------------ monthly IC reconciliation
def _num(trap):
    return next(x["number"] for x in IC if x["trap"] == trap and x["kind"] in ("goods", "credit") and x["vat"] == 0 or
                x["trap"] == trap and trap == "T16")


COMMENTS = {  # what Maria wrote at the time (she does not know everything)
    ("2026-07", "SE", "ES"): f"Kursdiff faktura {_num('T06')} (fakturerad i SEK!) – kolla med Carmen",
    ("2026-08", "SE", "ES"): f"{next(x['number'] for x in IC if x['trap'] == 'T16' and x['vat'] > 0)} med svensk moms – Carmen har returnerat den, kreditera och fakturera om",
    ("2026-08", "SE", "UK"): "Differens GBP 11 026,40 – utreds med Amy",
    ("2026-09", "SE", "UK"): f"Faktura {_num('T01')} (30/9) ej bokad hos UK per 30/9 – i transit",
    ("2026-09", "SE", "ES"): f"Restbelopp {_num('T06')} + liten diff – utreds",
    ("2026-10", "SE", "DE"): "SAP visar högre skuld än vår fordran – Claudia kollar",
    ("2026-10", "NG", "DE"): "Utdelning beslutad 15/10 – NG bokar vid betalning",
}


def recon(y, m, wip=False):
    key = f"{y}-{m:02d}"
    rows = [r for r in V.ic_recon(y, m)]
    sm = [[f"IC-avstämning {key}" + (" – UTKAST (ej klar)" if wip else ""), "", "", "", "", "", "", "", ""],
          [f"Kurser {V.month_end(y, m)}: EUR {V.m_close(y, m, 'EUR')}  GBP {V.m_close(y, m, 'GBP')}"], [],
          ["Säljare", "Köpare", "Fordran säljare (lokal valuta)", "Valuta", "Skuld köpare (lokal valuta)", "Valuta",
           "Fordran SEK", "Skuld SEK", "Differens SEK", "Kommentar"]]
    for r in rows:
        com = "" if wip else COMMENTS.get((key, r["seller"], r["buyer"]), "" if abs(r["difference_sek"]) < 1 else "Utreds")
        if abs(r["difference_sek"]) < 1 and not com:
            com = "OK" if r["difference_sek"] == 0 else "Avrundning"
        sm.append([ic_name(r["seller"]), ic_name(r["buyer"]), r["seller_receivable_local"], r["seller_ccy"], r["buyer_payable_local"],
                   r["buyer_ccy"], r["seller_receivable_sek"], r["buyer_payable_sek"], r["difference_sek"], com])
    sm.append([])
    sm.append(["Summa differens", "", "", "", "", "", "", "", sum((r["difference_sek"] for r in rows), Z)])
    sheets = [dict(name="Sammanställning", rows=sm, bold_rows=[0, 3, len(sm) - 1], num_fmt="# ##0.00")]
    # detail: open items per pair, both sides
    me = V.month_end(y, m)
    for a, b in (("SE", "DE"), ("SE", "ES"), ("SE", "UK")):
        det = [["Faktura", "Datum", "Valuta", "Öppet säljare", "Öppet köpare", "Diff"]]
        for x in IC:
            if (x["seller"], x["buyer"]) != (a, b) or x["date"] > me:
                continue
            so = x["total"] - sum((p["amount"] for p in x["payments"] if p["date"] <= me), Z)
            bo = sum((amt for bd, amt in x["buyer_books"] if bd <= me), Z) - sum((p["paid_amount"] + (p.get("short") or Z)
                                                                                  for p in x["payments"] if p["date"] <= me and not p.get("offset")), Z)
            if so or bo:
                det.append([x["number"], x["date"], x["ccy"] if x["ccy"] == x.get("buyer_ccy", x["ccy"]) else f"{x['ccy']}/{x['buyer_ccy']}",
                            so, bo, so - bo if x["ccy"] == x.get("buyer_ccy", x["ccy"]) else ""])
        sheets.append(dict(name=f"{a}-{b} öppna poster", rows=det, date_fmt="YYYY-MM-DD"))
    p = folder("IC-avstämning", f"IC-avstämning {key}{' UTKAST' if wip else ''}.xlsx")
    D.xlsx(p, sheets, creator="Maria Nilsson", when=dt.datetime(*V.add_months(y, m, 1), 9, 15, 20) if not wip else dt.datetime(2026, 12, 7, 11, 5),
           date_fmt="YYYY-MM-DD")
    return reg(p, "ic_reconciliation", "NG", date=me)


def confirmations():
    """Balance confirmations at 30 Sep 2026 returned signed by the subsidiaries (scanned)."""
    me = dt.date(2026, 9, 30)
    bal = V.ic_balances(me)
    out = []
    for co, who, lang in (("DE", CLAUDIA, "de"), ("ES", CARMEN, "es"), ("UK", AMY, "en")):
        rows = []
        for partner in ("SE", "NG"):
            sek = -sum((v_ for (c, p, g), v_ in bal.items() if c == co and p == partner and g in ("2460", "2860", "2360")), Z)
            rows.append([ic_name(partner), {"DE": "EUR", "ES": "EUR", "UK": "GBP"}[co], {"de": n_de, "es": n_de, "en": n_en}[lang](sek)])
        title = {"de": "Saldenbestätigung zum 30.09.2026", "es": "Confirmación de saldos a 30/09/2026", "en": "Balance confirmation at 30 September 2026"}[lang]
        txt = {"de": "Wir bestätigen, dass unsere Bücher zum 30.09.2026 folgende Verbindlichkeiten (inkl. Darlehen) gegenüber den genannten Gesellschaften ausweisen:",
               "es": "Confirmamos que a 30/09/2026 nuestra contabilidad presenta los siguientes saldos acreedores (incluido el préstamo) con las sociedades indicadas:",
               "en": "We confirm that at 30 September 2026 our books show the following amounts payable (including the loan) to the companies below:"}[lang]
        hdr = {"de": ["Gesellschaft", "Währung", "Saldo"], "es": ["Sociedad", "Moneda", "Saldo"], "en": ["Company", "Currency", "Balance"]}[lang]
        st = [D.P(ic_name(co), "b", SC), D.P(title, "h1", SC), D.Spacer(1, 6), D.P(txt, "j", SC), D.Spacer(1, 4),
              D.table([hdr] + rows, [80 * D.mm, 25 * D.mm, 40 * D.mm], right=(2,), font_size=9.5, S=SC), D.Spacer(1, 14),
              D.P({"de": "Hamburg, 09.10.2026", "es": "Paterna, 14/10/2026", "en": "Manchester, 08/10/2026"}[lang], "n", SC),
              D.Signature(f"conf{co}", w=45 * D.mm), D.P(who["name"], "n", SC), D.P(who["title"], "s", SC)]
        import os, tempfile
        with tempfile.TemporaryDirectory() as td:
            clean = os.path.join(td, "c.pdf")
            D.build_pdf(clean, st, title=title, author=ic_name(co))
            p = folder("Saldobekräftelser 2026-09-30", f"Saldobekräftelse {co} 2026-09-30 signerad.pdf")
            D.scan(clean, p, seed=f"conf{co}", when=dt.datetime(2026, 10, 14, 10, 0))
        out.append(reg(p, "ic_balance_confirmation", co, date=me))
    return out


def interest_workbook():
    rows = [["Ränteberäkning koncernlån FY 2026/27", "", "", "", "", "", ""], [],
            ["Lån", "Period", "Kapital", "Ränta %", "Dagar", "Basis", "Ränta"]]
    rows.append(["NG-DE (EUR)", "2026-04-01 – 2026-06-30", 4000000, 0.041, 91, 360, 41455.56])
    rows.append(["NG-DE (EUR)", "2026-07-01 – 2026-09-30", 4000000, 0.046, 92, 360, 47022.22])
    rows.append(["NG-UK (GBP)", "2026-06-01 – 2026-11-30", 1500000, 0.0585, 183, 365, 43995.21])
    rows.append(["NG-ES (EUR)", "2025-06-01 – 2026-05-31", 1200000, 0.045, 360, 360, 54000.00])
    rows += [[], ["Periodisering per månad (NG)", "", "", "", "", "", ""], ["Månad", "UK (GBP)", "ES (EUR)"]]
    for (y, m) in PERIOD:
        days = (V.month_end(y, m) - dt.date(y, m, 1)).days + 1
        rows.append([f"{y}-{m:02d}", float(q(Decimal("1500000") * Decimal("0.0585") * days / 365)), 4500.00])
    p = folder("Räntor", "Ränteberäkning koncernlån 2026-27.xlsx")
    D.xlsx(p, [dict(name="Räntor", rows=rows, bold_rows=[0, 2], formats={3: "0.00%"})], creator="Maria Nilsson", when=dt.datetime(2026, 11, 30, 15, 12))
    return reg(p, "ic_interest_workbook", "NG", trap="T08")


def run(sample=False):
    invoices(sample)
    tp_agreement()
    msa()
    loans()
    price_list()
    for (y, m) in ([(2026, 9)] if sample else PERIOD):
        recon(y, m, wip=(y, m) == (2026, 11))
    confirmations()
    interest_workbook()
    return True
