"""Garbí (10): Amazon Seller Central (Amazon.es, merchant-fulfilled). All Orders reports (tab-separated .txt, one per
month), Settlement reports Flat File V2 (tab-separated, one per settlement), the seller-fulfilled returns report, and the
invoices downloaded for buyers who asked for one."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal

from .base import AMZ, AMZD, D, INVD, PROD, PROD_BY_SKU, R, SETTLE, SROWS, Out, dd, dtm, lst, money, path
from . import verifactu

STATUS_ITEM = {"Shipped": "Shipped", "Cancelled": "Cancelled", "Unshipped": "Unshipped"}


def tsv(rows):
    return "\r\n".join("\t".join("" if v is None else str(v) for v in r) for r in rows) + "\r\n"


def utc(t):
    """Local Madrid time (CEST/CET) -> ISO UTC as Amazon writes it."""
    off = 2 if dt.date(2026, 3, 29) <= t.date() < dt.date(2026, 10, 25) else 1
    return (t - dt.timedelta(hours=off)).strftime("%Y-%m-%dT%H:%M:%S+00:00")


def eu_amount(x):
    return f"{money(x):.2f}".replace(".", ",")


def items(o):
    out = []
    for s in lst(o["items"]):
        ref, rest = s.split("x", 1)
        q, price = rest.split("@")
        out.append((PROD[ref], int(q), Decimal(price)))
    return out


def orders_reports(sample=False):
    hdr = ["amazon-order-id", "merchant-order-id", "purchase-date", "last-updated-date", "order-status", "fulfillment-channel",
           "sales-channel", "order-channel", "ship-service-level", "product-name", "sku", "asin", "item-status", "quantity",
           "currency", "item-price", "item-tax", "shipping-price", "shipping-tax", "gift-wrap-price", "gift-wrap-tax",
           "item-promotion-discount", "ship-promotion-discount", "ship-city", "ship-state", "ship-postal-code", "ship-country",
           "promotion-ids", "is-business-order", "purchase-order-number", "price-designation", "is-iba", "order-invoice-type"]
    by = defaultdict(list)
    for o in AMZ:
        by[o["purchase"][:7]].append(o)
    out = []
    for k, (month, os_) in enumerate(sorted(by.items())):
        rows = [hdr]
        for o in (os_[:120] if sample else os_):
            pt = dtm(o["purchase"])
            last = pt
            if o["shipped"]:
                last = dt.datetime.combine(dd(o["shipped"]), dt.time(18, 40)) + dt.timedelta(minutes=R("lu", o["order_id"]).randint(0, 200))
            if o["refund_date"]:
                last = dt.datetime.combine(dd(o["refund_date"]), dt.time(11, 5))
            if o["trap"] == "A-SINCOBRO":
                last = pt + dt.timedelta(days=R("ac", o["order_id"]).choice([7, 8]), hours=3)
            ship = money(o["shipping_price"])
            for i, (p, q, price) in enumerate(items(o)):
                gross = price * q
                tax = gross - (gross / Decimal("1.21")).quantize(Decimal("0.01"))
                sp = ship if i == 0 else Decimal("0")
                st = sp - (sp / Decimal("1.21")).quantize(Decimal("0.01"))
                rows.append([o["order_id"], "", utc(pt), utc(last), o["status"], "Merchant", "Amazon.es", "", "Standard",
                             p["name_es"] + " - Garbí Home", p["amazon_sku"], p["asin"], STATUS_ITEM[o["status"]], q, "EUR",
                             f"{gross:.2f}", f"{tax:.2f}", f"{sp:.2f}" if sp else "", f"{st:.2f}" if sp else "", "", "", "", "",
                             o["city"].upper(), o["province"], o["postcode"], "ES", "", "true" if o["business"] == "true" else "false",
                             "", "BusinessPrice" if o["business"] == "true" else "", "false", "Standard"])
        rid = 51734000000 + k * 1871 + 5
        p = path("Marketplace - Amazon", "Informes de pedidos", f"{rid}.txt")
        D.write_text(p, tsv(rows))
        out.append(p)
        if sample:
            break
    return out


def settlement_files(sample=False):
    hdr = ["settlement-id", "settlement-start-date", "settlement-end-date", "deposit-date", "total-amount", "currency",
           "transaction-type", "order-id", "merchant-order-id", "adjustment-id", "shipment-id", "marketplace-name", "amount-type",
           "amount-description", "amount", "fulfillment-id", "posted-date", "posted-date-time", "order-item-code",
           "merchant-order-item-id", "merchant-adjustment-item-id", "sku", "quantity-purchased", "promotion-id"]
    by = defaultdict(list)
    for r in SROWS:
        by[r["settlement-id"]].append(r)
    out = []
    for s in SETTLE:
        st, en, dep = dd(s["start"]), dd(s["end"]), dd(s["deposit_date"])
        f = lambda d: d.strftime("%d.%m.%Y") + " 00:00:00 UTC"  # noqa: E731
        rows = [hdr, [s["settlement_id"], f(st), f(en), f(dep), eu_amount(s["total"]), "EUR"] + [""] * 18]
        rs = by[s["settlement_id"]]
        if sample:
            rs = rs[:60] + [r for r in rs if r["transaction-type"] != "Order"][:20]
        for r in rs:
            t = dt.datetime.fromisoformat(r["posted"])
            t -= dt.timedelta(hours=2 if dt.date(2026, 3, 29) <= t.date() < dt.date(2026, 10, 25) else 1)
            rows.append([s["settlement_id"], "", "", "", "", "", r["transaction-type"], r["order-id"], "", r["adjustment-id"],
                         r["shipment-id"], "Amazon.es" if r["order-id"] else "", r["amount-type"], r["amount-description"],
                         eu_amount(r["amount"]), "MFN" if r["order-id"] else "", t.strftime("%d.%m.%Y"),
                         t.strftime("%d.%m.%Y %H:%M:%S UTC"), r["order-item-code"], "", "", r["sku"], r["qty"], ""])
        p = path("Marketplace - Amazon", "Liquidaciones", f"{s['settlement_id']}.txt")
        D.write_text(p, tsv(rows))
        out.append(p)
        if sample:
            break
    return out


def returns_reports(sample=False):
    hdr = ["Order ID", "Order date", "Return request date", "Return request status", "Amazon RMA ID", "Merchant RMA ID",
           "Label type", "Label cost", "Currency code", "Return carrier", "Tracking ID", "Label to be paid by", "A-to-z claim",
           "Is prime", "ASIN", "Merchant SKU", "Item Name", "Return quantity", "Return Reason", "In policy", "Return type",
           "Resolution", "Invoice number", "Return delivery date", "Order Amount", "Order quantity", "Refunded Amount"]
    reasons = {"CustomerReturn": "NO_LONGER_NEEDED", "Damaged": "DAMAGED_BY_CARRIER", "NotAsDescribed": "NOT_AS_DESCRIBED",
               "A-to-z Guarantee Claim": "UNDELIVERABLE_UNKNOWN"}
    by = defaultdict(list)
    for o in AMZ:
        if o["refund_date"]:
            by[o["refund_date"][:7]].append(o)
    out = []
    for month, os_ in sorted(by.items()):
        rows = [hdr]
        for o in os_:
            r = R("ret", o["order_id"])
            p, q, price = items(o)[0]
            req = dd(o["refund_date"]) - dt.timedelta(days=r.randint(3, 9))
            atoz = o["refund_reason"] == "A-to-z Guarantee Claim"
            partial = money(o["refund_amount"]) < price * q
            rows.append([o["order_id"], dd(o["purchase"]).strftime("%d/%m/%Y"), req.strftime("%d/%m/%Y"),
                         "Closed" if not atoz else "Claim granted", f"D{r.randint(10**9, 10**10 - 1)}rRMA", "",
                         "" if partial or atoz else "AmazonUnPaidLabel", "" if partial or atoz else "4,35", "EUR",
                         "" if partial or atoz else "Correos", "" if partial or atoz else f"PQ4{r.randint(10**12, 10**13 - 1)}",
                         "" if partial or atoz else "Seller", "Y" if atoz else "N", "N", p["asin"], p["amazon_sku"], p["name_es"], q,
                         reasons[o["refund_reason"]], "Y", "C-Returns", "StandardRefund" if not partial else "PartialRefund",
                         "", "" if partial or atoz else (req + dt.timedelta(days=r.randint(2, 5))).strftime("%d/%m/%Y"),
                         f"{price * q + money(o['shipping_price']):.2f}".replace(".", ","), q, eu_amount(o["refund_amount"])])
        p = path("Marketplace - Amazon", "Devoluciones", f"Devoluciones gestionadas por el vendedor {month}.csv")
        D.write_text(p, D.csv_text(rows, sep=",", lineterm="\r\n"))
        out.append(p)
        if sample:
            break
    return out


def buyer_invoices(sample=False):
    """Simplified invoices downloaded from Holded and uploaded for buyers who asked for one via Seller Central."""
    out = []
    for o in AMZ:
        invs = lst(o["invoices"])
        if not invs or o["trap"]:
            continue
        if R("req", o["order_id"]).random() < 0.012 or (sample and not out):
            inv = INVD[invs[0]]
            p = path("Marketplace - Amazon", "Facturas a compradores", f"Factura_{o['order_id']}.pdf")
            verifactu.invoice_pdf(inv, p)
            out.append(p)
            if sample:
                break
    return out


def run(sample=False):
    return sum(len(f(sample)) for f in (orders_reports, settlement_files, returns_reports, buyer_invoices))
