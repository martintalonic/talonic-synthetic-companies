"""Calderbrook (08): Xero exports. Office books plus client money kept on separate accounts (091 client bank, 830 client
monies held, 831 tenant deposits pending protection, 832 unallocated client receipts). Client money is posted as monthly
summary journals from Arthur's client ledger (Gareth's routine), not from the bank feed."""
import calendar
import datetime as dt
from collections import defaultdict
from decimal import Decimal

from .base import (BILLS, CBANK, CINV, D, DEPO, LL, OBANK, P_END, P_START, PAYROLL, RTX, SALES, STL, STMT, VATR, XERO, XINV,
                   XINVL, d_uk, dd, dec)

ACC = {"090": "Office Current Account (Pennine Mutual)", "091": "Client Account (Aire Valley Bank)", "200": "Management Fees",
       "201": "Letting Fees", "202": "Landlord Admin Fees", "205": "Sales Fees - Estate Agency", "404": "Bank Fees",
       "410": "Advertising & Portals", "412": "Accountancy Fees", "433": "Insurance & Memberships", "445": "Light, Power, Heating",
       "449": "Motor Vehicle Leasing", "463": "IT Software and Consumables", "469": "Rent - Office", "477": "Wages and Salaries",
       "478": "Employer's NIC", "479": "Employer's Pension", "485": "Subscriptions", "610": "Accounts Receivable",
       "800": "Accounts Payable", "820": "VAT", "825": "PAYE & NIC Payable", "826": "Pension Payable",
       "830": "Client Monies Held - Landlords", "831": "Tenant Deposits Pending Protection", "832": "Unallocated Client Receipts (Suspense)"}
OPEN = {"090": Decimal("148320.55"), "091": None, "610": Decimal("6318.00"), "800": Decimal("-9421.80"), "820": Decimal("-18466.40"),
        "825": Decimal("-34905.12"), "826": Decimal("-8114.50"), "830": None, "831": None, "832": Decimal("0")}
MONTHS = [(2026, m) for m in range(6, 12)]
FEE_ACC = {"Management fee": "200", "Letting fee": "201", "Deposit registration fee": "202", "Rent review fee": "202", "Sales fee": "205"}


def journal():
    """GL lines for the period: (date, account, source, description, reference, debit, credit, contact)."""
    J = []

    def add(d, acc, src, desc, ref, amt, contact=""):
        amt = Decimal(amt)
        if amt == 0:
            return
        J.append((d, acc, src, desc, ref, amt if amt > 0 else Decimal("0"), -amt if amt < 0 else Decimal("0"), contact))
    for x in XINV:
        d = dd(x["date"])
        if x["paid_date"] and P_START <= dd(x["paid_date"]) <= P_END and dec(x["paid"]) > 0 and d < P_START:
            add(dd(x["paid_date"]), "610", "Receivable Payment", f"Payment: {x['contact']}", x["number"], -dec(x["paid"]), x["contact"])
            add(dd(x["paid_date"]), "090", "Receivable Payment", f"Payment: {x['contact']}", x["number"], dec(x["paid"]), x["contact"])
        if not (P_START <= d <= P_END):
            continue
        add(d, "610", "Receivable Invoice", f"{x['contact']} - {x['reference']}", x["number"], dec(x["total"]), x["contact"])
        for l in XINVL[x["number"]]:
            add(d, FEE_ACC[l["kind"]], "Receivable Invoice", l["description"][:90], x["number"], -dec(l["net"]), x["contact"])
        add(d, "820", "Receivable Invoice", f"VAT on {x['number']}", x["number"], -dec(x["vat"]), x["contact"])
        if x["paid_date"] and P_START <= dd(x["paid_date"]) <= P_END and dec(x["paid"]) > 0:
            acc = "090"
            add(dd(x["paid_date"]), "610", "Receivable Payment", f"Payment: {x['contact']}", x["number"], -dec(x["paid"]), x["contact"])
            add(dd(x["paid_date"]), acc, "Receivable Payment", f"Payment: {x['contact']}", x["number"], dec(x["paid"]), x["contact"])
    for b in BILLS:
        d = dd(b["date"])
        add(d, b["account"], "Payable Invoice", f"{b['supplier']} - {b['description']}", b["reference"], dec(b["net"]), b["supplier"])
        add(d, "820", "Payable Invoice", f"VAT on {b['reference']}", b["reference"], dec(b["vat"]), b["supplier"])
        add(d, "800", "Payable Invoice", f"{b['supplier']}", b["reference"], -dec(b["total"]), b["supplier"])
        if P_START <= dd(b["paid_date"]) <= P_END:
            add(dd(b["paid_date"]), "800", "Payable Payment", f"Payment: {b['supplier']}", b["reference"], dec(b["total"]), b["supplier"])
            add(dd(b["paid_date"]), "090", "Payable Payment", f"Payment: {b['supplier']}", b["reference"], -dec(b["total"]), b["supplier"])
    for pr in PAYROLL:
        y, m = int(pr["month"][:4]), int(pr["month"][5:])
        pd = dd(pr["pay_date"])
        if P_START <= pd <= P_END:
            ref = f"Payroll {calendar.month_abbr[m]} {y}"
            add(pd, "477", "Manual Journal", "Gross pay (payroll bureau summary)", ref, dec(pr["gross"]))
            add(pd, "478", "Manual Journal", "Employer's NIC", ref, dec(pr["er_ni"]))
            add(pd, "479", "Manual Journal", "Employer's pension contribution", ref, dec(pr["er_pension"]))
            add(pd, "825", "Manual Journal", "PAYE, employee and employer NIC", ref, -(dec(pr["paye"]) + dec(pr["ee_ni"]) + dec(pr["er_ni"])))
            add(pd, "826", "Manual Journal", "Pension contributions due", ref, -(dec(pr["ee_pension"]) + dec(pr["er_pension"])))
            add(pd, "090", "Spend Money", "BACS net pay", ref, -dec(pr["net"]))
    for b in OBANK:
        d = dd(b["date"])
        if b["counterparty"] == "HMRC PAYE":
            add(d, "825", "Spend Money", "HMRC PAYE/NIC payment", b["link"], -dec(b["amount"]), "HMRC")
            add(d, "090", "Spend Money", "HMRC PAYE/NIC payment", b["link"], dec(b["amount"]), "HMRC")
        elif b["counterparty"] == "Northgate Workplace Pensions":
            add(d, "826", "Spend Money", "Pension contributions", b["link"], -dec(b["amount"]), "Northgate Workplace Pensions")
            add(d, "090", "Spend Money", "Pension contributions", b["link"], dec(b["amount"]), "Northgate Workplace Pensions")
        elif b["counterparty"] == "HMRC VAT":
            add(d, "820", "Spend Money", f"VAT return {b['link']}", b["link"], -dec(b["amount"]), "HMRC")
            add(d, "090", "Spend Money", f"VAT return {b['link']}", b["link"], dec(b["amount"]), "HMRC")
    # client money: monthly summaries from Arthur's client ledger
    for (y, m) in MONTHS:
        last = dt.date(y, m, calendar.monthrange(y, m)[1])
        ms = f"{y}-{m:02d}"
        ref = f"CM {m:02d}/{y}"
        rec = sum(-dec(t["amount"]) for t in RTX if t["type"] == "Payment received" and t["date"][:7] == ms)
        dep_in = sum(-dec(t["amount"]) for t in RTX if t["type"] == "Deposit received" and t["date"][:7] == ms)
        dep_out = sum(-dec(b["amount"]) for b in CBANK if b["counterparty"] == "SafeHold Deposit Protection" and b["date"][:7] == ms)
        payouts = sum(dec(s["paid"]) for s in STMT if s["pay_date"] and s["pay_date"][:7] == ms)
        fees = sum(dec(s["fees"]) for s in STMT if s["run_date"][:7] == ms)
        con = sum(-dec(l["amount"]) for s in STMT if s["month"] == ms for l in STL[s["id"]] if l["kind"] == "Contractor invoice")
        top = sum(dec(l["amount"]) for s in STMT if s["month"] == ms for l in STL[s["id"]] if l["kind"] == "Funds from landlord")
        unal = sum(dec(b["amount"]) for b in CBANK if b["note"].startswith("S5") and b["date"][:7] == ms)
        for acc, amt, desc in (("091", rec, "Rent and other receipts allocated (Arthur client ledger)"), ("830", -rec, "Rent and other receipts allocated (Arthur client ledger)"),
                               ("091", top, "Funds received from landlords"), ("830", -top, "Funds received from landlords"),
                               ("091", dep_in, "Tenant deposits received with move-in monies"), ("831", -dep_in, "Tenant deposits received with move-in monies"),
                               ("831", dep_out, "Deposits paid to SafeHold"), ("091", -dep_out, "Deposits paid to SafeHold"),
                               ("830", con, "Contractor invoices paid on behalf of landlords"), ("091", -con, "Contractor invoices paid on behalf of landlords"),
                               ("091", unal, "Receipts not allocated in Arthur - suspense"), ("832", -unal, "Receipts not allocated in Arthur - suspense")):
            add(last, acc, "Manual Journal", desc, ref, amt)
        for d_, a_, desc in ((None, payouts, "Payments to landlords (statement run)"), (None, fees, "Fees transferred to office account")):
            run = [s["run_date"] for s in STMT if s["run_date"][:7] == ms]
            day = dd(run[0]) if run else last
            add(day, "830", "Manual Journal", desc, ref, a_)
            add(day, "091", "Manual Journal", desc, ref, -a_)
    return J


def opening_client():
    first = next(b for b in CBANK if dd(b["date"]) >= P_START)
    bank_open = dec(first["balance"]) - dec(first["amount"])
    dep_open = sum(dec(d["amount"]) for d in DEPO.values() if d["received"] >= "2026-05-01" and d["received"] < "2026-06-01"
                   and (not d["protected"] or d["protected"] >= "2026-06-01"))
    unal = sum(dec(b["amount"]) for b in CBANK if b["note"].startswith("S5") and b["date"] < "2026-06-01")
    return bank_open, dep_open, unal


def gl_xlsx(target):
    J = journal()
    bank_open, dep_open, unal = opening_client()
    opens = dict(OPEN)
    opens["610"] = sum(dec(x["total"]) for x in XINV if dd(x["date"]) < P_START and (not x["paid_date"] or dd(x["paid_date"]) >= P_START))
    may = next(p for p in PAYROLL if p["month"] == "2026-05")
    opens["825"] = -dec(may["hmrc_total"])
    opens["826"] = -dec(may["pension_total"])
    opens["820"] = -dec(next(v for v in VATR if v["period"].startswith("Mar"))["net_due"])
    opens["800"] = Decimal("0")
    first_o = next(b for b in OBANK if dd(b["date"]) >= P_START)
    opens["090"] = dec(first_o["balance"]) - dec(first_o["amount"])
    opens["091"] = bank_open
    opens["831"] = -dep_open
    opens["832"] = -unal
    opens["830"] = -(bank_open - dep_open - unal)
    rows = [["General Ledger Detail"], ["Calderbrook Lettings & Estates Ltd"], ["For the period 1 June 2026 to 30 November 2026"], [],
            ["Date", "Source", "Description", "Reference", "Contact", "Debit (GBP)", "Credit (GBP)", "Running Balance (GBP)", "Account Code"]]
    by_acc = defaultdict(list)
    for j in J:
        by_acc[j[1]].append(j)
    bold = [0, 4]
    for acc in sorted(set(by_acc) | {k for k, v in opens.items() if v}):
        rows.append([f"{acc} - {ACC[acc]}"])
        bold.append(len(rows) - 1)
        bal = opens.get(acc) or Decimal("0")
        rows.append(["", "", "Opening Balance", "", "", bal if bal > 0 else None, -bal if bal < 0 else None, bal, acc])
        td = tc = Decimal("0")
        for d, a, src, desc, ref, dr, cr, contact in sorted(by_acc[acc], key=lambda x: (x[0], x[4], x[3])):
            bal += dr - cr
            td += dr
            tc += cr
            rows.append([d, src, desc, ref, contact, dr or None, cr or None, bal, acc])
        rows.append([f"Total {acc} - {ACC[acc]}", "", "", "", "", td, tc, None, ""])
        bold.append(len(rows) - 1)
        rows.append(["", "", "Closing Balance", "", "", None, None, bal, acc])
        rows.append([])
    p = target.path(XERO, "General Ledger Detail Jun-Nov 2026.xlsx") if not target.sample else target.path("Xero - General Ledger Detail Jun-Nov 2026.xlsx")
    D.xlsx(p, [{"name": "General Ledger Detail", "rows": rows, "bold_rows": bold, "freeze": "A6", "header_fill": None,
                "widths": {"C": 60, "E": 34}}], creator="Xero", when=dt.datetime(2026, 12, 7, 10, 12))
    return p


def aged_receivables(target, y, m):
    last = dt.date(y, m, calendar.monthrange(y, m)[1])
    rows = [["Aged Receivables Detail"], ["Calderbrook Lettings & Estates Ltd"], [f"As at {last.day} {calendar.month_name[m]} {y}"], [],
            ["Invoice Date", "Invoice Number", "Contact", "Due Date", "Reference", "Current", "< 1 Month", "1 Month", "2 Months",
             "3 Months", "Older", "Total"]]
    tot = [Decimal("0")] * 7
    for x in sorted(XINV, key=lambda x: (x["contact"], x["date"])):
        d = dd(x["date"])
        if d > last:
            continue
        paid = dec(x["paid"]) if x["paid_date"] and dd(x["paid_date"]) <= last else Decimal("0")
        due_amt = dec(x["total"]) - paid
        if due_amt <= 0:
            continue
        due = dd(x["due"])
        days = (last - due).days
        b = [Decimal("0")] * 6
        idx = 0 if days <= 0 else 1 if days < 30 else 2 if days < 60 else 3 if days < 90 else 4 if days < 120 else 5
        b[idx] = due_amt
        rows.append([d, x["number"], x["contact"], due, x["reference"]] + [v or None for v in b] + [due_amt])
        for k in range(6):
            tot[k] += b[k]
        tot[6] += due_amt
    rows.append(["Total", "", "", "", ""] + tot)
    p = (target.path(XERO, "Aged Receivables", f"Aged Receivables Detail {last:%d-%m-%Y}.xlsx") if not target.sample
         else target.path(f"Xero - Aged Receivables Detail {last:%d-%m-%Y}.xlsx"))
    D.xlsx(p, [{"name": "Aged Receivables Detail", "rows": rows, "bold_rows": [0, 4, len(rows) - 1], "freeze": "A6", "header_fill": None}],
           creator="Xero", when=dt.datetime(*(dt.date(y, m, last.day) + dt.timedelta(days=1)).timetuple()[:3], 9, 5))
    return p


XHDR = ["ContactName", "EmailAddress", "POAddressLine1", "POAddressLine2", "POAddressLine3", "POAddressLine4", "POCity", "PORegion",
        "POPostalCode", "POCountry", "InvoiceNumber", "Reference", "InvoiceDate", "DueDate", "Total", "TaxTotal", "InvoiceAmountPaid",
        "InvoiceAmountDue", "InventoryItemCode", "Description", "Quantity", "UnitAmount", "Discount", "LineAmount", "AccountCode",
        "TaxType", "TaxAmount", "TrackingName1", "TrackingOption1", "TrackingName2", "TrackingOption2", "Currency", "Type", "Sent", "Status"]


def invoices_csv(target):
    out = [XHDR]
    for x in sorted(XINV, key=lambda x: x["number"]):
        d = dd(x["date"])
        if not (P_START <= d <= P_END):
            continue
        paid = dec(x["paid"]) if x["paid_date"] and dd(x["paid_date"]) <= P_END else Decimal("0")
        due = dec(x["total"]) - paid
        email = LL[x["landlord"]]["email"] if x["landlord"] else next((s["vendor_email"] for s in SALES if s["invoice"] == x["number"]), "")
        addr = (LL[x["landlord"]]["address"] if x["landlord"] else "").split(", ")
        city_pc = addr[-1].rsplit(" ", 2) if addr and addr[0] else ["", "", ""]
        for l in XINVL[x["number"]]:
            portfolio = ""
            if l["property"]:
                from .base import PROP
                portfolio = PROP[l["property"]]["portfolio"]
            out.append([x["contact"], email, addr[0] if addr else "", "", "", "", city_pc[0] if len(city_pc) == 3 else "", "",
                        " ".join(city_pc[1:]) if len(city_pc) == 3 else "", "United Kingdom" if addr and addr[0] else "", x["number"],
                        x["reference"], d_uk(d), d_uk(dd(x["due"])), x["total"], x["vat"], f"{paid:.2f}", f"{due:.2f}",
                        {"Management fee": "MGT", "Letting fee": "LET", "Deposit registration fee": "DEPREG", "Rent review fee": "S13",
                         "Sales fee": "SALE"}[l["kind"]], l["description"], "1.0000", l["net"], "", l["net"], FEE_ACC[l["kind"]],
                        "20% (VAT on Income)", l["vat"], "Department", "Lettings" if l["kind"] != "Sales fee" else "Sales", "Portfolio",
                        portfolio, "GBP", "Sales invoice", "Sent" if x["landlord"] else "Sent", "PAID" if due == 0 else "AUTHORISED"])
    p = target.path(XERO, "Invoices Export Jun-Nov 2026.csv") if not target.sample else target.path("Xero - Invoices Export Jun-Nov 2026.csv")
    D.write_text(p, D.csv_text(out, sep=",", lineterm="\r\n", quote_all=True), encoding="utf-8")
    return p


def bills_csv(target):
    out = [XHDR]
    for b in sorted(BILLS, key=lambda x: (x["date"], x["id"])):
        paid = dec(b["total"]) if dd(b["paid_date"]) <= P_END else Decimal("0")
        out.append([b["supplier"], "", "", "", "", "", "", "", "", "", b["reference"], b["description"], d_uk(dd(b["date"])), d_uk(dd(b["due"])),
                    b["total"], b["vat"], f"{paid:.2f}", f"{dec(b['total']) - paid:.2f}", "", b["description"], "1.0000", b["net"], "", b["net"],
                    b["account"], "20% (VAT on Expenses)" if dec(b["vat"]) else "No VAT", b["vat"], "Department", "Office", "", "", "GBP",
                    "Purchase invoice", "", "PAID" if paid else "AUTHORISED"])
    p = target.path(XERO, "Bills Export Jun-Nov 2026.csv") if not target.sample else target.path("Xero - Bills Export Jun-Nov 2026.csv")
    D.write_text(p, D.csv_text(out, sep=",", lineterm="\r\n", quote_all=True), encoding="utf-8")
    return p


def run(target):
    gl_xlsx(target)
    invoices_csv(target)
    bills_csv(target)
    for y, m in MONTHS:
        aged_receivables(target, y, m)
    return 3 + len(MONTHS)


def samples(target):
    gl_xlsx(target)
    invoices_csv(target)
    bills_csv(target)
    aged_receivables(target, 2026, 11)
