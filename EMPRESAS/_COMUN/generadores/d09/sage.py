"""Sage 50 Accounts exports of Lindqvist UK Ltd (CSV as Sage writes them: UK dates, comma separator), the MTD VAT
return receipts, and Amy Collins's monthly management accounts in OneDrive."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal

from .base import D, V, CO, CUST, SUPP, IC, Out, F_UK, n_en, d_uk, q, Z, START, END, TODAY, PERIOD, MONTHS_EN, reg, ic_name
from . import ledger as L

S = D.styles(8, "Helvetica")
IC_SUP = {"SE": "LQSE0001", "NG": "LQNG0001"}
TC = {"dom": "T1", "exp": "T0"}


def folder(*p):
    return Out.p(F_UK, "Contabilidad - Sage", *p)


def onedrive(*p):
    return Out.p(F_UK, "Archivos - OneDrive", *p)


def _acc(v, l):
    if l["account"] == "1100":
        return l["cp"] or v["cp"]
    if l["account"] == "2100":
        return l["cp"] or IC_SUP.get(l["partner"], v["cp"])
    return ""


def audit_trail():
    """One row per Sage transaction split, numbered as Sage numbers them (transaction numbers are global)."""
    hdr = ["No", "Type", "Account", "Nominal", "Dept", "Details", "Date", "Ref", "Ex.Ref", "Net", "Tax", "T/C", "Paid",
           "Amount Paid", "Bank", "Deleted"]
    out = [hdr]
    n = 0
    for v in sorted(L.vouchers("UK"), key=lambda v: int(v["number"])):
        ty = v["series"]
        ref = v["ref"]
        x = next((i for i in IC if i["id"] == ref), None)
        refno = x["number"] if x else ref
        lines = v["lines"]
        if ty in ("SI", "SC", "PI", "PC"):
            ctl = [l for l in lines if l["account"] in ("1100", "2100")][0]
            tax = sum((l["amount"] for l in lines if l["account"] in ("2200", "2201")), Z)
            for l in lines:
                if l["account"] in ("1100", "2100", "2200", "2201"):
                    continue
                n += 1
                net = abs(l["amount"])
                pva = x is not None and x["kind"] in ("goods", "credit", "fee")
                tc = "T1" if tax else ("T4" if pva else "T0")
                out.append([n, ty, _acc(v, ctl), l["account"], "0", v["text"][:60], d_uk(v["date"]), refno,
                            "PVA" if x and x["kind"] in ("goods", "credit") else "", f"{net:.2f}",
                            f"{abs(tax) if tax and ty in ('SI', 'SC', 'PI', 'PC') and not pva else Z:.2f}", tc,
                            "Y" if ref in PAID else "N", "", "", "N"])
        elif ty in ("SR", "PP"):
            ctl = [l for l in lines if l["account"] in ("1100", "2100")]
            bank = [l for l in lines if l["account"] == "1200"]
            if not ctl or not bank:
                continue
            n += 1
            amt = bank[0]["amount"] if ty == "SR" else -bank[0]["amount"]
            out.append([n, ty, _acc(v, ctl[0]), "1200", "0", v["text"][:60], d_uk(v["date"]), refno, "", f"{amt:.2f}",
                        "0.00", "T9", "Y", f"{amt:.2f}", "1200", "N"])
        else:
            bank = [l for l in lines if l["account"] == "1200"]
            if bank and len(lines) == 2:
                other = [l for l in lines if l["account"] != "1200"][0]
                n += 1
                out.append([n, "BP" if bank[0]["amount"] < 0 else "BR", "1200", other["account"], "0", v["text"][:60], d_uk(v["date"]),
                            v["src"][:8], "", f"{abs(bank[0]['amount']):.2f}", "0.00", "T9", "Y", f"{abs(bank[0]['amount']):.2f}", "1200", "N"])
            else:
                for l in lines:
                    n += 1
                    out.append([n, "JD" if l["amount"] > 0 else "JC", "", l["account"], "0", v["text"][:60], d_uk(v["date"]),
                                v["src"][:8], "", f"{abs(l['amount']):.2f}", "0.00", "T9", "Y", "", "", "N"])
    p = folder("Audit Trail 01062026-30112026.csv")
    D.write_text(p, D.csv_text(out, sep=",", quote_all=True), encoding="cp1252")
    return reg(p, "sage_audit_trail", "UK", note=f"{len(out) - 1} splits")


PAID = set()


def _mark_paid():
    for v in L.vouchers("UK"):
        if v["series"] in ("SR", "PP"):
            PAID.add(v["ref"])


def lists():
    out = [["A/C", "Name", "Street1", "Town", "Post Code", "Country", "Contact Name", "Telephone", "E-Mail", "VAT Number",
            "Credit Limit", "Payment Due Days", "Terms", "Balance"]]
    bal = defaultdict(lambda: Z)
    for v in L.vouchers("UK"):
        for l in v["lines"]:
            if l["account"] == "1100":
                bal[l["cp"] or v["cp"]] += l["amount"]
    for c in sorted([c for c in V.CUSTOMERS if c["company"] == "UK"], key=lambda c: c["id"]):
        op = sum((s["open_at_end"] for s in V.SALES if s["company"] == "UK" and s["customer"] == c["id"]), Z)
        r = V.R("uktel", c["id"])
        out.append([c["id"], c["name"], c["street"], c["city"], c["zip"], "GB" if c["country"] == "GB" else "IE", c["contact"],
                    f"0{r.randint(1200, 1700)} {r.randint(100000, 999999)}", c["ap_email"], c["vat"], f"{(int(c['weight'] * 9_000_000) // 5000 + 2) * 5000:.2f}",
                    "30", "30 days EOM" if c["tier"] == "A" else "30 days", f"{op:.2f}"])
    p = folder("Customer List.csv")
    D.write_text(p, D.csv_text(out, sep=",", quote_all=True), encoding="cp1252")
    reg(p, "sage_customers", "UK")
    out = [["A/C", "Name", "Country", "VAT Number", "Payment Due Days", "Sort Code", "Account Number", "IBAN", "Default Nominal"]]
    for s in [s for s in V.SUPPLIERS if s["company"] == "UK"]:
        r = V.R("ukbank", s["name"])
        out.append([s["id"], s["name"], "GB", s["vat"], str(s["terms_days"]), f"{r.randint(10, 99)}-{r.randint(10, 99)}-{r.randint(10, 99)}",
                    f"{r.randint(10 ** 7, 10 ** 8 - 1)}", "", V.acct("UK", "purch_dom" if s["kind"] == "goods" else s["kind"])])
    out.append(["LQSE0001", "Lindqvist Sverige AB", "SE", CO["SE"]["vat"], "60", "", "", CO["SE"]["iban"], "5001"])
    out.append(["LQNG0001", "Lindqvist Nordic Group AB", "SE", CO["NG"]["vat"], "30", "", "", CO["NG"]["iban"], "7605"])
    p = folder("Supplier List.csv")
    D.write_text(p, D.csv_text(out, sep=",", quote_all=True), encoding="cp1252")
    return reg(p, "sage_suppliers", "UK")


def aged(kind, y, m):
    """Aged debtors / creditors at a month end, from the open items of the books."""
    me = V.month_end(y, m)
    rows = defaultdict(lambda: [Z] * 5)
    names = {c["id"]: c["name"] for c in V.CUSTOMERS if c["company"] == "UK"}
    names.update({s["id"]: s["name"] for s in V.SUPPLIERS if s["company"] == "UK"})
    names.update({"LQSE0001": "Lindqvist Sverige AB", "LQNG0001": "Lindqvist Nordic Group AB"})
    if kind == "debtors":
        for s in V.SALES:
            if s["company"] != "UK" or s["date"] > me:
                continue
            paid = sum((a for d, a in s["payments"] if d <= me), Z)
            o = s["total"] - paid
            if o:
                age = (me - s["date"]).days
                rows[s["customer"]][0 if age <= 30 else 1 if age <= 60 else 2 if age <= 90 else 3] += o
    else:
        for p in V.PURCH:
            if p["company"] != "UK" or p["date"] > me:
                continue
            o = p["total"] - sum((a for d, a in p["payments"] if d <= me), Z)
            if o:
                age = (me - p["date"]).days
                rows[p["supplier"]][0 if age <= 30 else 1 if age <= 60 else 2 if age <= 90 else 3] += o
        for x in IC:
            if x["buyer"] != "UK":
                continue
            for bd, amt in x["buyer_books"]:
                if bd <= me and not [p for p in x["payments"] if p["date"] <= me]:
                    age = (me - x["date"]).days
                    rows[IC_SUP[x["seller"]]][0 if age <= 30 else 1 if age <= 60 else 2 if age <= 90 else 3] += amt
    out = [["A/C", "Name", "Balance", "Current", "Period 1", "Period 2", "Period 3", "Older"]]
    for a in sorted(rows):
        r = rows[a]
        out.append([a, names.get(a, a), f"{sum(r):.2f}", f"{r[0]:.2f}", f"{r[1]:.2f}", f"{r[2]:.2f}", f"{r[3]:.2f}", "0.00"])
    out.append(["", "Totals", f"{sum(sum(r) for r in rows.values()):.2f}", "", "", "", "", ""])
    p = folder("Aged " + kind.title(), f"Aged {kind.title()} {me.strftime('%d%m%Y')}.csv")
    D.write_text(p, D.csv_text(out, sep=",", quote_all=True), encoding="cp1252")
    return reg(p, "sage_aged_" + kind, "UK", date=me)


def trial_balance(y, m):
    me = V.month_end(y, m)
    bal = L.balance("UK", me)
    out = [["N/C", "Name", "Debit", "Credit"]]
    td = tc = Z
    for a in sorted(V.ACCOUNT["UK"]):
        x = bal.get(a, Z)
        if x:
            out.append([a, V.ACCOUNT["UK"][a][0], f"{x:.2f}" if x > 0 else "", f"{-x:.2f}" if x < 0 else ""])
            td += max(x, Z)
            tc += max(-x, Z)
    out.append(["", "Totals:", f"{td:.2f}", f"{tc:.2f}"])
    p = folder("Trial Balance", f"Trial Balance {MONTHS_EN[m]} {y}.csv")
    D.write_text(p, D.csv_text(out, sep=",", quote_all=True), encoding="cp1252")
    return reg(p, "sage_trial_balance", "UK", date=me)


def vat_return(r):
    """MTD submission receipt for one quarter."""
    a, b = r["period"].split("..")
    y0, m0 = map(int, a.split("-"))
    y1, m1 = map(int, b.split("-"))
    d0, d1 = dt.date(y0, m0, 1), V.month_end(y1, m1)
    mv = L.movements("UK", d0, d1, skip=("VAT",))
    box1 = -mv.get("2200", Z)
    box4 = mv.get("2201", Z)
    box6 = -(mv.get("4000", Z) + mv.get("4001", Z))
    box7 = sum((x for a_, x in mv.items() if a_ in ("5000", "5001", "5002", "5100", "7005", "7100", "7200", "7502", "7505",
                                                    "7600", "7605", "7700", "7801", "1103")), Z)
    boxes = [("1", "VAT due on sales and other outputs", box1), ("2", "VAT due on acquisitions from EU member states (NI only)", Z),
             ("3", "Total VAT due", box1), ("4", "VAT reclaimed on purchases and other inputs (including PVA)", box4),
             ("5", "Net VAT to pay to HMRC", box1 - box4), ("6", "Total value of sales excluding VAT", q(box6, 0)),
             ("7", "Total value of purchases excluding VAT", q(box7, 0)), ("8", "Total value of supplies to EU member states (NI only)", Z),
             ("9", "Total value of acquisitions from EU member states (NI only)", Z)]
    sub = {"2026-07": dt.date(2026, 9, 3), "2026-10": dt.date(2026, 12, 4), "2026-04": dt.date(2026, 6, 3)}[b]
    st = [D.P("VAT Return – Submission Receipt (Making Tax Digital)", "h1", S),
          D.kv_table([("Business", CO["UK"]["name"]), ("VAT registration number", CO["UK"]["vat"][2:]),
                      ("Period", f"{d_uk(d0)} to {d_uk(d1)}"), ("Submitted", f"{d_uk(sub)} 11:{V.R('mtd', b).randint(10, 59)} by Amy Collins via Sage 50 Accounts"),
                      ("HMRC receipt ID", f"{V.R('mtd', b).randint(10 ** 11, 10 ** 12 - 1)}"),
                      ("Payment due", d_uk(V.next_bd(dt.date(*V.add_months(y1, m1, 2), 7), 'UK')))], [55 * D.mm, 105 * D.mm], S=S),
          D.Spacer(1, 6),
          D.table([["Box", "Description", "£"]] + [[k, t, n_en(v_, 2 if k in "12345" else 0)] for k, t, v_ in boxes],
                  [14 * D.mm, 120 * D.mm, 32 * D.mm], right=(2,), font_size=8, S=S),
          D.Spacer(1, 6), D.P("Postponed VAT accounting: import VAT on goods from Lindqvist Sverige AB included in boxes 1 and 4 "
                              "(monthly PVA statements downloaded from the CDS portal).", "s", S)]
    p = onedrive("VAT", f"VAT Return {MONTHS_EN[m0][:3]}-{MONTHS_EN[m1][:3]} {y1} - submission receipt.pdf")
    D.build_pdf(p, st, title="VAT return receipt", author=CO["UK"]["name"], creator="Sage 50 Accounts")
    reg(p, "uk_vat_return", "UK", date=d1, note=f"box 5 = {box1 - box4}")
    rows = [["Box", "Value"]] + [[k, f"{v_:.2f}"] for k, _, v_ in boxes]
    p2 = folder("VAT Returns", f"VAT Return {d1.strftime('%m%Y')}.csv")
    D.write_text(p2, D.csv_text(rows, sep=",", quote_all=True), encoding="cp1252")
    return reg(p2, "sage_vat_return", "UK", date=d1)


def management_accounts(y, m):
    """Amy's monthly pack: P&L month and YTD vs budget, balance sheet, IC schedule."""
    me = V.month_end(y, m)
    mv = L.movements("UK", dt.date(y, m, 1), me)
    ytd = L.movements("UK", START, me)
    bal = L.balance("UK", me)

    def g(d, accs):
        return -sum((d.get(a, Z) for a in accs), Z)
    sales = ["4000", "4001"]
    cos = ["5000", "5001", "5201"]
    over = ["5002", "5100", "7005", "7100", "7200", "7502", "7505", "7600", "7605", "7700", "7801", "7901"]
    staff = ["7000", "7006", "7007"]
    fin = ["7903", "8000", "7906"]
    bud_gm = Decimal("0.252")
    rows = [["", f"{MONTHS_EN[m]} {y}", "Budget", "Var", "YTD", "YTD Budget", "Var"]]

    def line(label, accs, sign=1):
        a_, b_ = g(mv, accs) * sign, g(ytd, accs) * sign
        r = V.R("budget", label, y, m)
        bm = q(a_ * Decimal(str(round(r.uniform(0.95, 1.06), 3))), 0)
        by = q(b_ * Decimal(str(round(r.uniform(0.97, 1.04), 3))), 0)
        return [label, q(a_, 0), bm, q(a_ - bm, 0), q(b_, 0), by, q(b_ - by, 0)]
    rows.append(line("Sales", sales))
    rows.append(line("Cost of sales", cos))
    gp_m = g(mv, sales) + g(mv, cos)
    gp_y = g(ytd, sales) + g(ytd, cos)
    rows.append(["Gross profit", q(gp_m, 0), "", "", q(gp_y, 0), "", ""])
    rows.append(["Gross margin %", q(gp_m / g(mv, sales) * 100, 1), q(bud_gm * 100, 1), "", q(gp_y / g(ytd, sales) * 100, 1), q(bud_gm * 100, 1), ""])
    rows.append(line("Staff costs", staff))
    rows.append(line("Overheads (incl. group management charge)", over))
    rows.append(line("Depreciation, IC loan interest, FX", fin))
    np_m = -sum((x for a_, x in mv.items() if L.is_pl("UK", a_)), Z)
    np_y = -sum((x for a_, x in ytd.items() if L.is_pl("UK", a_)), Z)
    rows.append(["Net profit before tax", q(np_m, 0), "", "", q(np_y, 0), "", ""])
    comm = [["Commentary"], [""]]
    if (y, m) >= (2026, 9):
        comm += [["Margin below budget since September: the IC price list from Gothenburg went up on 1 Sep; Ashworth is on fixed"],
                 ["prices until 31 March 2027, so we cannot pass the increase on. Hollins Packaging moved to a competitor in September."]]
    if (y, m) == (2026, 10):
        comm += [["October purchases include Sweden's invoice dated 30 Sep (goods received 2 Oct)."]]
    bs = [["Balance sheet", f"{d_uk(me)}"]]
    for lab, accs in (("Fixed assets", ["0030", "0031"]), ("Stock", ["1001"]), ("Trade debtors", ["1100"]), ("Prepayments", ["1103"]),
                      ("Bank", ["1200"]), ("Trade creditors (incl. intercompany)", ["2100"]), ("VAT", ["2200", "2201", "2202"]),
                      ("PAYE/NI/pension/net wages", ["2210", "2211", "2220", "2230"]), ("Intercompany loan", ["2310"]),
                      ("Accrued IC interest", ["2320"]), ("Share capital", ["3000"]), ("Reserves", ["3200"])):
        bs.append([lab, q(sum((bal.get(a_, Z) for a_ in accs), Z), 0)])
    ic = [["Intercompany schedule", "GBP"]]
    lqse = sum((amt for x in IC if x["buyer"] == "UK" and x["seller"] == "SE" for bd, amt in x["buyer_books"] if bd <= me), Z) - \
        sum((p["paid_amount"] for x in IC if x["buyer"] == "UK" and x["seller"] == "SE" for p in x["payments"] if p["date"] <= me), Z)
    lqng = sum((amt for x in IC if x["buyer"] == "UK" and x["seller"] == "NG" for bd, amt in x["buyer_books"] if bd <= me), Z) - \
        sum((p["paid_amount"] for x in IC if x["buyer"] == "UK" and x["seller"] == "NG" for p in x["payments"] if p["date"] <= me), Z)
    ic += [["Payable to Lindqvist Sverige AB (LQSE0001)", lqse], ["Payable to Lindqvist Nordic Group AB (LQNG0001)", lqng],
           ["Loan from Lindqvist Nordic Group AB", -bal.get("2310", Z)], ["Accrued loan interest", -bal.get("2320", Z)]]
    p = onedrive("Management Accounts", f"Lindqvist UK - Management Accounts {MONTHS_EN[m]} {y}.xlsx")
    D.xlsx(p, [dict(name="P&L", rows=rows + [[]] + comm, num_fmt="#,##0;(#,##0)"), dict(name="Balance Sheet", rows=bs, num_fmt="#,##0;(#,##0)"),
               dict(name="IC", rows=ic)], creator="Amy Collins", when=dt.datetime(*V.add_months(y, m, 1), 6, 16, 10) if (y, m) != (2026, 11) else dt.datetime(2026, 12, 7, 8, 30),
           date_fmt="DD/MM/YYYY")
    return reg(p, "uk_management_accounts", "UK", date=me)


def run(sample=False):
    _mark_paid()
    audit_trail()
    lists()
    for (y, m) in (PERIOD[-1:] if sample else PERIOD):
        aged("debtors", y, m)
        aged("creditors", y, m)
        trial_balance(y, m)
        management_accounts(y, m)
    for r in V.VAT_RETURNS:
        if r["company"] == "UK" and r["due"] >= START and (not sample or r["period"].endswith("2026-10")):
            vat_return(r)
    return True
