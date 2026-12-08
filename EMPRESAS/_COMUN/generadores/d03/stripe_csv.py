"""Stripe exports (Dashboard CSV, Stripe's column names). Transactions created 1 Jun - 7 Dec 2026; customers and
subscriptions as they stand on the export day."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal

from .base import (D, CUST, SUBS, INV, LINES, CHARGES, REFUNDS, CNOTES, PAYOUTS, BAL, DEBTORS, EMP, PRICES, R, dd,
                   money, out, invoice_lines, P0, TODAY)

FOLDER = "Cobros - Stripe"
T0, T1 = P0, TODAY


def ts(d, rk, h0=None):
    """Stripe export timestamp (UTC): 2026-06-01 07:14:22"""
    if not d:
        return ""
    r = R("ts", rk)
    if h0:
        return f"{d.isoformat()} {h0}"
    return f"{d.isoformat()} {r.randint(6, 20):02d}:{r.randint(0, 59):02d}:{r.randint(0, 59):02d}"


def inv_ts(inv):
    return f"{inv['created']} {inv['time']}"


def plus_hour(inv, minutes=60):
    t = dt.datetime.fromisoformat(f"{inv['created']}T{inv['time']}") + dt.timedelta(minutes=minutes)
    return t.strftime("%Y-%m-%d %H:%M:%S")


# ---------------------------------------------------------------- Stripe customers
def stripe_customers():
    """One row per Stripe customer id (the Heuvelrug group shares one; Waalhaven has two)."""
    out_ = {}
    emails = {d["stripe_customer"]: d["email"] for d in DEBTORS}
    for code, c in sorted(CUST.items()):
        ids = c["stripe_customer_ids"].split("|")
        for k, sid in enumerate(ids):
            if sid in out_:
                out_[sid]["codes"].append(code)
                continue
            name = c["stripe_name"] if k == 0 else "Logistiek Centrum Waalhaven"
            out_[sid] = dict(id=sid, codes=[code], name=name, email=emails.get(sid, ""), country=c["country"],
                             city=c["city"], postcode=c["postcode"], street=c["street"], vat=c["vat_id"],
                             lang=c["language"], prefix=c["invoice_prefix"] if k == 0 else None)
            if c["billed_via"]:
                ssc = EMP["shared_service_centre"]
                out_[sid].update(street=ssc["street"], postcode=ssc["postcode"], city=ssc["city"], vat=ssc["vat_id"])
    return out_


SC = stripe_customers()
PREFIX_OF = {}
for inv in INV:
    PREFIX_OF.setdefault(inv["stripe_customer"], inv["number"].split("-")[0])


def price_id(product, unit):
    return "price_1" + D.h("price", product, unit, n=12) + "Tw7QpLk2Rm"[:6]


def customers():
    hdr = ["id", "Description", "Email", "Name", "Created (UTC)", "Delinquent", "Balance", "Currency",
           "Business Vat ID", "Tax Exempt", "Preferred Locales", "Invoice Prefix", "Address Line1", "Address City",
           "Address Postal Code", "Address Country", "Invoice Settings Default Payment Method",
           "hubspot_company_id (metadata)", "signed_by (metadata)"]
    rows = [hdr]
    open_by = defaultdict(list)
    for inv in INV:
        if inv["status"] in ("open",) and dd(inv["due"]) < TODAY:
            open_by[inv["stripe_customer"]].append(inv)
    for sid, s in sorted(SC.items(), key=lambda x: CUST[x[1]["codes"][0]]["customer_since"]):
        code = s["codes"][0]
        c = CUST[code]
        r = R("scus", sid)
        created = dd(c["customer_since"]) - dt.timedelta(days=r.randint(6, 25))
        if sid == c["stripe_customer_ids"].split("|")[-1] and "|" in c["stripe_customer_ids"]:
            created = dt.date(2026, 3, 24)
        bal = "0.00"
        if code == "C100":
            bal = f"{-sum(Decimal(cn['amount']) for cn in CNOTES if cn['customer'] == 'C100'):.2f}"
        exempt = "none" if s["country"] == "NL" else "reverse"
        vat = s["vat"]
        pm = {"sepa": "pm_sepa_debit", "card": "pm_card", "transfer": ""}[c["payment_method"]]
        pm = ("pm_1" + D.h("pm", sid, n=18)) if pm else ""
        meta = c["hubspot_company_id"] if r.random() < 0.4 and not c["billed_via"] else ""
        desc = "" if r.random() < 0.6 else (c["hubspot_name"] if not c["billed_via"] else "Heuvelrug (3 locaties)")
        rows.append([sid, desc, s["email"], s["name"], ts(created, sid), "true" if open_by.get(sid) else "false",
                     bal, "eur", vat, exempt, s["lang"] if s["lang"] == "nl" else "en", PREFIX_OF.get(sid, ""),
                     s["street"], s["city"], s["postcode"], s["country"], pm, meta,
                     "" if r.random() < 0.7 else r.choice(["Kevin Bosman", "Fleur van der Linden", "Daan Smit"])])
    path = out(FOLDER, "customers.csv")
    D.write_text(path, D.csv_text(rows, sep=",", lineterm="\n"), encoding="utf-8")
    return path


def subscriptions():
    hdr = ["id", "Customer ID", "Customer Name", "Customer Email", "Status", "Created (UTC)", "Start Date (UTC)",
           "Current Period Start (UTC)", "Current Period End (UTC)", "Collection Method", "Product", "Price ID",
           "Unit Amount", "Quantity", "Interval", "Interval Count", "Coupon", "Cancel At Period End",
           "Canceled At (UTC)", "Ended At (UTC)", "Tax Rate"]
    rows = [hdr]
    for s in SUBS:
        sc = SC[s["stripe_customer"]]
        c = CUST[s["customer"]]
        n = int(s["interval_months"])
        start = dd(s["start"])
        # current period at the export day
        ps = start
        while True:
            y, m = divmod(ps.month - 1 + n, 12)
            pe = dt.date(ps.year + y, m + 1, 1)
            if pe > TODAY:
                break
            ps = pe
        status = s["status"]
        if s["customer"] == "C033":
            status = "past_due"
        if s["status"] == "active" and s["customer"] in ("C043", "C085", "C061"):
            status = "past_due" if s["customer"] != "C085" else "active"
        if s["status"] == "canceled":
            pe = dd(s["ended_at"])
            ps = pe - dt.timedelta(days=1)
        for item in [x for x in s["items"].split("|") if x]:
            prod, rest = item.split(":")
            qty, unit = rest.split("x")
            iv = {1: ("month", 1), 3: ("month", 3), 12: ("year", 1)}[n]
            unit_amt = Decimal(unit) * n
            rows.append([s["id"], s["stripe_customer"], sc["name"], sc["email"], status, ts(dd(s["created"]), s["id"]),
                         ts(start, s["id"] + "s", "00:00:00"), "" if s["status"] == "canceled" else ts(ps, s["id"], "00:00:00"),
                         "" if s["status"] == "canceled" else ts(pe, s["id"], "00:00:00"), s["collection_method"],
                         f"Tulpwerk {prod}" if prod in ("Essentials", "Professional", "Enterprise") else prod,
                         price_id(prod, unit), f"{unit_amt:.2f}", qty, iv[0], iv[1], s["coupon"],
                         s["cancel_at_period_end"], ts(dd(s["canceled_at"]), s["id"] + "c") if s["canceled_at"] else "",
                         ts(dd(s["ended_at"]), s["id"] + "e", "00:00:00") if s["ended_at"] else "",
                         "BTW 21% (NL)" if c["country"] == "NL" else ""])
    path = out(FOLDER, "subscriptions.csv")
    D.write_text(path, D.csv_text(rows, sep=",", lineterm="\n"), encoding="utf-8")
    return path


def in_window(d):
    return d and T0 <= dd(d) <= T1


def invoice_status(inv):
    return {"paid": "paid", "open": "open", "uncollectible": "uncollectible"}[inv["status"]]


def invoices():
    hdr = ["id", "Number", "Customer", "Customer Name", "Customer Email", "Date (UTC)", "Due Date (UTC)", "Status",
           "Subscription", "Billing", "Billing Reason", "Currency", "Subtotal", "Total Discount Amount", "Coupons",
           "Tax", "Tax Percent", "Total", "Amount Due", "Amount Paid", "Amount Remaining", "Attempt Count",
           "Period Start (UTC)", "Period End (UTC)", "Charge", "Payment Intent", "Finalized At (UTC)",
           "Paid At (UTC)", "Marked Uncollectible At (UTC)", "Customer Tax Exempt", "Customer Tax IDs",
           "Hosted Invoice URL"]
    rows = [hdr]
    for inv in INV:
        if not in_window(inv["created"]):
            continue
        sc = SC[inv["stripe_customer"]]
        chs = [c for c in CHARGES if c["invoice"] == inv["id"]]
        paid = next((c for c in chs if c["status"] == "succeeded"), None)
        tot = money(inv["total"])
        ap = money(inv["amount_paid"])
        rem = tot - ap if inv["status"] in ("open", "uncollectible") else Decimal(0)
        exempt = "reverse" if Decimal(inv["tax_rate"]) == 0 else "none"
        rows.append([inv["id"], inv["number"], inv["stripe_customer"], sc["name"], sc["email"], inv_ts(inv),
                     ts(dd(inv["due"]), inv["id"] + "d", inv["time"]) if inv["collection"] == "send_invoice" else "",
                     invoice_status(inv), inv["subscription"],
                     inv["collection"], inv["billing_reason"], "eur", inv["subtotal"], inv["discount"],
                     inv["coupon"], inv["tax"], f"{Decimal(inv['tax_rate']) * 100:.0f}" if Decimal(inv["tax_rate"]) else "",
                     inv["total"], f"{tot:.2f}", f"{ap:.2f}", f"{rem:.2f}", len(chs),
                     ts(dd(LINES[inv["id"]][0]["period_start"]), "x", "00:00:00") if LINES[inv["id"]] else "",
                     ts(dd(LINES[inv["id"]][0]["period_end"]), "x", "00:00:00") if LINES[inv["id"]] else "",
                     paid["id"] if paid and paid["method"] == "card" else "",
                     chs[0]["payment_intent"] if chs else "", plus_hour(inv),
                     ts(dd(paid["succeeded_at"]), paid["id"]) if paid else ("" if Decimal(inv["total"]) else plus_hour(inv)),
                     "2026-10-15 13:42:10" if inv["status"] == "uncollectible" else "",
                     exempt if CUST[inv["customer"]]["country"] != "NL" else "none",
                     sc["vat"] if (CUST[inv["customer"]]["country"] != "NL" and not (inv["customer"] == "C110" and inv["created"] < "2026-09-04")) else "",
                     f"https://invoice.stripe.com/i/acct_1Tw7QpLk2RmNl/live_{D.h('hosted', inv['id'], n=40)}"])
    path = out(FOLDER, "invoices.csv")
    D.write_text(path, D.csv_text(rows, sep=",", lineterm="\n"), encoding="utf-8")
    return path


def unit_of(l):
    """Unit price for the line's period as Stripe shows it (prorations: blank)."""
    if l["proration"] == "true" or not int(l["qty"]):
        return ""
    return f"{Decimal(l['amount']) / Decimal(l['qty']):.2f}"


def invoice_line_items():
    hdr = ["invoice_id", "invoice_number", "line_item_id", "description", "quantity", "unit_amount", "amount",
           "currency", "period_start", "period_end", "proration", "price_id", "product_id", "tax_amount",
           "discount_amount"]
    rows = [hdr]
    prod_ids = {p["item"]: p["stripe_product"] for p in PRICES}
    for inv in INV:
        if not in_window(inv["created"]):
            continue
        sub = Decimal(inv["subtotal"])
        disc = Decimal(inv["discount"])
        rate = Decimal(inv["tax_rate"])
        for l in invoice_lines(inv):
            amt = Decimal(l["amount"])
            dshare = (disc * amt / sub).quantize(Decimal("0.01")) if sub and disc else Decimal(0)
            rows.append([inv["id"], inv["number"], "il_1" + D.h("il", inv["id"], l["line"], n=20), l["description"],
                         l["qty"], unit_of(l), l["amount"], "eur", l["period_start"], l["period_end"],
                         l["proration"], price_id(l["product"], l["unit_amount"]), prod_ids.get(l["product"], ""),
                         f"{((amt - dshare) * rate).quantize(Decimal('0.01')):.2f}", f"{dshare:.2f}"])
    path = out(FOLDER, "invoice_line_items.csv")
    D.write_text(path, D.csv_text(rows, sep=",", lineterm="\n"), encoding="utf-8")
    return path


def charge_time(ch):
    inv = next(i for i in INV if i["id"] == ch["invoice"])
    if ch["method"] == "transfer":
        return ts(dd(ch["created"]), ch["id"])
    if ch["created"] == inv["created"]:
        return plus_hour(inv, 62)
    return ts(dd(ch["created"]), ch["id"])


def charges():
    hdr = ["id", "Description", "Seller Message", "Created (UTC)", "Amount", "Amount Refunded", "Currency", "Captured",
           "Converted Amount", "Converted Amount Refunded", "Converted Currency", "Decline Reason", "Fee", "Mode",
           "Status", "Statement Descriptor", "Customer ID", "Customer Description", "Customer Email", "Invoice ID",
           "Payment Source Type", "Card Brand", "Card Last4", "Card Funding", "Card Issue Country", "Sepa Debit Last4",
           "Sepa Debit Mandate", "PaymentIntent ID", "Transfer"]
    rows = [hdr]
    for ch in CHARGES:
        if not in_window(ch["created"]):
            continue
        sc = SC[ch["stripe_customer"]]
        inv = next(i for i in INV if i["id"] == ch["invoice"])
        st = {"succeeded": "Paid", "failed": "Failed", "pending": "Pending"}[ch["status"]]
        seller = {"succeeded": "Payment complete.", "failed": ch["failure_message"] or "",
                  "pending": "Payment pending."}[ch["status"]]
        src = {"card": "card", "sepa": "sepa_debit", "transfer": "customer_balance"}[ch["method"]]
        rows.append([ch["id"], f"Invoice {inv['number']}" if ch["method"] != "transfer" else f"Payment for Invoice {inv['number']}",
                     seller, charge_time(ch), ch["amount"], ch["refunded"], "eur", "true" if ch["status"] != "failed" else "false",
                     ch["amount"], ch["refunded"], "eur", ch["failure_code"] if ch["status"] == "failed" else "",
                     ch["fee"], "Live", st, "TULPWERK", ch["stripe_customer"], "", sc["email"], ch["invoice"], src,
                     ch["card_brand"] if ch["method"] == "card" else "", ch["last4"] if ch["method"] == "card" else "",
                     "credit" if ch["method"] == "card" else "", sc["country"] if ch["method"] == "card" else "",
                     ch["last4"] if ch["method"] == "sepa" else "",
                     ("mandate_1" + D.h("mandate", ch["stripe_customer"], n=16)) if ch["method"] == "sepa" else "",
                     ch["payment_intent"], ""])
    path = out(FOLDER, "charges.csv")
    D.write_text(path, D.csv_text(rows, sep=",", lineterm="\n"), encoding="utf-8")
    return path


def refunds():
    hdr = ["id", "Amount", "Charge ID", "Charge Date (UTC)", "Created (UTC)", "Currency", "Description", "Reason",
           "Status", "Payment Intent", "Credit Note"]
    rows = [hdr]
    for rf in REFUNDS:
        ch = next(c for c in CHARGES if c["id"] == rf["charge"])
        rows.append([rf["id"], rf["amount"], rf["charge"], charge_time(ch), ts(dd(rf["created"]), rf["id"]), "eur",
                     f"Refund for Invoice {rf['number']}" if rf["credit_note"] else "", rf["reason"], rf["status"],
                     ch["payment_intent"], rf["credit_note"]])
    path = out(FOLDER, "refunds.csv")
    D.write_text(path, D.csv_text(rows, sep=",", lineterm="\n"), encoding="utf-8")
    return path


def credit_notes():
    hdr = ["id", "Number", "Invoice", "Invoice Number", "Customer", "Created (UTC)", "Amount", "Subtotal", "Tax",
           "Currency", "Reason", "Memo", "Status", "Refund", "Credit Balance Amount", "Out Of Band Amount"]
    rows = [hdr]
    for cn in CNOTES:
        rows.append([cn["id"], cn["number"], cn["invoice"], cn["invoice_number"], cn["stripe_customer"],
                     ts(dd(cn["created"]), cn["id"]), cn["amount"], cn["net"], cn["tax"], "eur", cn["reason"],
                     cn["memo"], "issued", cn["refund"], f"{-Decimal(cn['credit_balance']):.2f}"
                     if Decimal(cn["credit_balance"]) else "0.00", "0.00"])
    path = out(FOLDER, "credit_notes.csv")
    D.write_text(path, D.csv_text(rows, sep=",", lineterm="\n"), encoding="utf-8")
    return path


def payouts():
    hdr = ["id", "Amount", "Arrival Date (UTC)", "Created (UTC)", "Currency", "Description", "Destination", "Status",
           "Type", "Method", "Failure Code", "Statement Descriptor", "Balance Transaction"]
    rows = [hdr]
    for po in PAYOUTS:
        if not in_window(po["created"]):
            continue
        rows.append([po["id"], po["amount"], ts(dd(po["arrival"]), po["id"] + "a", "00:00:00"),
                     ts(dd(po["created"]), po["id"], "03:12:44"), "eur", "STRIPE PAYOUT",
                     "ba_1" + D.h("ba", "tulpwerk", n=20), "paid", "bank_account", "standard", "", "TULPWERK",
                     "txn_1" + D.h("potxn", po["id"], n=20)])
    path = out(FOLDER, "payouts.csv")
    D.write_text(path, D.csv_text(rows, sep=",", lineterm="\n"), encoding="utf-8")
    return path


def balance_itemized():
    hdr = ["balance_transaction_id", "created_utc", "available_on_utc", "currency", "gross", "fee", "net",
           "reporting_category", "source_id", "description", "customer_id", "customer_email", "customer_name",
           "invoice_id", "automatic_payout_id"]
    rows = [hdr]
    inv_by_no = {i["number"]: i for i in INV}
    for b in BAL:
        if not (P0 <= dd(b["created"]) <= dt.date(2026, 11, 30)):
            continue
        cat = {"charge": "charge", "payment": "charge", "refund": "refund", "stripe_fee": "fee"}[b["type"]]
        inv = inv_by_no.get(b["invoice"]) if b["invoice"] else None
        sc = SC[inv["stripe_customer"]] if inv else None
        rows.append([b["id"], ts(dd(b["created"]), b["id"]), ts(dd(b["available_on"]), b["id"], "00:00:00"), "eur",
                     b["amount"], b["fee"], b["net"], cat, b["source"], b["description"], sc["id"] if sc else "",
                     sc["email"] if sc else "", sc["name"] if sc else "", inv["id"] if inv else "", b["payout"]])
    path = out(FOLDER, "balance_change_from_activity_itemized_2026-06-01_to_2026-11-30.csv")
    D.write_text(path, D.csv_text(rows, sep=",", lineterm="\n"), encoding="utf-8")
    return path


def run():
    return [customers(), subscriptions(), invoices(), invoice_line_items(), charges(), refunds(), credit_notes(),
            payouts(), balance_itemized()]
