"""Calderbrook (08): contractors' invoices (OneDrive/Contractor Invoices/<contractor>) and memoranda of sale (OneDrive/Sales).

The six large contractors send one invoice a month with a schedule of jobs; the rest invoice job by job, each in its own
layout. Sole traders are not VAT registered. Memoranda of sale go to both solicitors when a sale is agreed."""
import datetime as dt
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import Spacer

from .base import (CINV, CINVL, CON, D, EMP, ISS, LL, ONEDRIVE, P_END, P_START, PROP, R, SALES, STAFF, WO, abbrev, d_long, d_uk, dd, dec,
                   gbp, prop_addr, short_addr)

STYLE = {"C01": ("Helvetica", "#C0392B"), "C02": ("Times", "#2C3E50"), "C03": ("Helvetica", "#1565C0"), "C04": ("Courier", "#333333"),
         "C05": ("Helvetica", "#2E7D32"), "C06": ("Helvetica", "#E67E22"), "C07": ("Helvetica", "#6A1B9A"), "C08": ("Courier", "#000000"),
         "C09": ("Times", "#5D4037"), "C10": ("Helvetica", "#0097A7"), "C11": ("Helvetica", "#558B2F"), "C12": ("Helvetica", "#37474F"),
         "C13": ("Helvetica", "#2E7D32"), "C14": ("Helvetica", "#00796B")}


def inv_story(inv):
    c = CON[inv["contractor"]]
    font, col = STYLE[c["code"]]
    S = D.styles(8.6, font)
    P = lambda t, s="n": D.P(t, s, S)  # noqa: E731
    lines = CINVL[inv["id"]]
    vatreg = c["vat_registered"] == "true"
    date = dd(inv["date"])
    head = [P(f"{c['address']}\nTel {c['phone']}\n{c['email']}" + (f"\nVAT Reg No: {c['vat_number'][2:5]} {c['vat_number'][5:9]} {c['vat_number'][9:]}" if vatreg else "")
              + (f"\nCompany No. {c['company_number']}" if c["company_number"] else "") + (f"\nGas Safe Reg. {c['gas_safe_business']}" if c["gas_safe_business"] else "")),
            D.kv_table([("INVOICE" if vatreg else "INVOICE", inv["number"]), ("Date / tax point" if vatreg else "Date", d_uk(date)),
                        ("Terms", "14 days" if inv["kind"] == "monthly" else "7 days"), ("Account", "CALDERBROOK")], [30 * mm, 40 * mm], font_size=8.6, S=S)]
    story = [Spacer(1, 8 * mm), D.table([head], [104 * mm, 70 * mm], header=False, grid=False), Spacer(1, 4 * mm),
             P("Invoice to: Calderbrook Lettings & Estates Ltd (as managing agent for the landlord), Calder House, 14 Brookfield Row, Leeds LS1 4PQ"),
             Spacer(1, 3 * mm)]
    if inv["kind"] == "monthly":
        story.append(P(inv["description"], "h3"))
        rows = [["Date", "Job ref", "Property", "Work", "Net"] + (["VAT"] if vatreg else [])]
        for l in sorted(lines, key=lambda x: (x["completed"], x["wo"])):
            uid = ISS[WO[l["wo"]]["issue"]]["unit"] if PROP[l["property"]]["units"] != "1" else None
            rows.append([d_uk(dd(l["completed"])), l["wo"], abbrev(short_addr(l["property"], uid)) + " " + PROP[l["property"]]["postcode"], l["title"][:48],
                         gbp(l["net"], False)] + ([gbp(l["vat"], False)] if vatreg else []))
        w = [17 * mm, 19 * mm, 52 * mm, 58 * mm, 16 * mm] + ([12 * mm] if vatreg else [])
        story.append(D.table(rows, w, right=(4, 5), font_size=7, S=S, zebra=True))
    else:
        l = lines[0]
        w = WO[l["wo"]]
        uid = ISS[w["issue"]]["unit"] if PROP[l["property"]]["units"] != "1" else None
        story += [P(f"Site: {prop_addr(l['property'], uid)}"), P(f"Your ref: Fixflo {l['wo']} ({w['issue']})", "s"), Spacer(1, 2 * mm)]
        rng = R("invl", inv["id"])
        net = dec(inv["net"])
        if net > 120 and inv["contractor"] not in ("C12", "C13"):
            mat = (net * Decimal(str(rng.uniform(0.2, 0.45)))).quantize(Decimal("1"))
            hrs = Decimal(rng.choice([1, 1.5, 2, 3, 4]))
            lab = net - mat
            rows = [["Description", "Qty", "Rate", "Amount"], [f"Labour: {l['title']}", f"{hrs}", gbp(lab / hrs), gbp(lab)],
                    ["Materials and parts", "1", gbp(mat), gbp(mat)]]
        else:
            rows = [["Description", "Qty", "Rate", "Amount"], [l["title"], "1", gbp(net), gbp(net)]]
        story.append(D.table(rows, [104 * mm, 16 * mm, 26 * mm, 28 * mm], right=(1, 2, 3), font_size=8.4, S=S))
    vat = dec(inv["vat"])
    tot = [["Net", gbp(inv["net"])]] + ([["VAT @ 20%", gbp(vat)]] if vatreg else [["VAT", "Not VAT registered"]]) + [["Total due", gbp(inv["gross"])]]
    story += [Spacer(1, 3 * mm), D.table(tot, [140 * mm, 34 * mm], header=False, right=(1,), font_size=9, S=S, bold_rows=(-1,)), Spacer(1, 5 * mm),
              P(f"Please pay by bank transfer to {c['name']}, sort code {c['sort_code']}, account {c['account']}, quoting invoice {inv['number']}.", "s"),
              P("Thank you for your business.", "s")]
    return story, font, col


def inv_name(inv):
    c = inv["contractor"]
    d = dd(inv["date"])
    l = CINVL[inv["id"]][0]
    a = abbrev(short_addr(l["property"])) if l["property"] else ""
    if inv["kind"] == "monthly" and c in ("C04", "C07"):
        return f"Moorside inv {inv['number']} {d:%B %Y}.pdf" if c == "C04" else f"Invoice {inv['number']} - {d:%B %Y} schedule.pdf"
    return {"C01": f"AHG Invoice {inv['number']} {d:%B %Y}.pdf", "C02": f"KPM {inv['number']} monthly schedule {d:%m-%Y}.pdf",
            "C03": f"BW-Invoice-{inv['number'].replace('BW-', '')}.pdf", "C04": f"Moorside inv {inv['number']} {a}.pdf",
            "C05": f"HBC invoice {inv['number']}.pdf", "C06": f"{inv['number']}.pdf", "C07": f"Invoice {inv['number']} - {a}.pdf",
            "C08": f"A1 Locks {inv['number']}.pdf", "C09": f"Ridgeline Roofing Invoice {inv['number']}.pdf", "C10": f"{inv['number']} Sparkle Clean.pdf",
            "C11": f"PestAway Invoice {inv['number']} {a}.pdf", "C12": f"Inventory Hub - {inv['number']} - {d:%b %y}.pdf",
            "C13": f"GEA{inv['number'][3:]} EPC {a}.pdf", "C14": f"DDN Invoice {inv['number']}.pdf"}[c]


def inv_pdf(target, inv):
    c = CON[inv["contractor"]]
    story, font, col = inv_story(inv)
    fn = D.fname(inv_name(inv))

    def on_page(cv, doc):
        cv.setFillColor(colors.HexColor(col))
        cv.setFont(("Times-Bold" if font == "Times" else font + "-Bold"), 16)
        cv.drawString(18 * mm, 282 * mm, D.safe(c["name"]))
        cv.setStrokeColor(colors.HexColor(col))
        cv.setLineWidth(1.2)
        cv.line(18 * mm, 279 * mm, 192 * mm, 279 * mm)
    folder = c["name"].replace(" Ltd", "").replace(" (Yorkshire)", "")
    p = (target.path(ONEDRIVE, "Contractor Invoices", D.fname(folder), fn) if not target.sample
         else target.path(f"OneDrive - Contractor Invoices - {fn}"))
    if c["code"] in ("C08", "C04") and R("scan", inv["id"]).random() < 0.5:
        D.scan_story(p, story, seed=f"inv{inv['id']}", when=dd(inv["date"]), on_page=on_page, margins=(18, 18, 22, 18))
    else:
        D.build_pdf(p, story, title=f"Invoice {inv['number']}", author=c["name"], creator={"C01": "Xero", "C02": "QuickBooks", "C03": "Sage Accounting",
                                                                                           "C06": "Xero", "C12": "FreeAgent", "C14": "Xero"}.get(c["code"], "Microsoft Word"),
                    on_page=on_page, margins=(18, 18, 22, 18), page_numbers="Page {p} of {n}" if inv["kind"] == "monthly" else None)
    return p, fn


# ------------------------------------------------------------------ memorandum of sale
def mos_story(s):
    S = D.styles(9)
    P = lambda t, st="n": D.P(t, st, S)  # noqa: E731
    neg = STAFF[s["negotiator"]]
    rng = R("mos", s["id"])
    story = [Spacer(1, 3 * mm), P("MEMORANDUM OF SALE", "h1"), P(f"Date: {d_uk(dd(s['mos_date']))}  ·  Our ref: {s['id']}", "n"), Spacer(1, 3 * mm),
             D.table([["Property", s["address"]], ["Property type", f"{s['property_type']}, {s['bedrooms']} bedroom(s)"], ["Tenure", rng.choice(["Freehold", "Freehold", "Leasehold (999 years from 1998)"]) if s["property_type"] != "Flat" else f"Leasehold ({rng.choice([125, 150, 999])} years from {rng.randint(1998, 2015)})"],
                      ["Agreed price", gbp0(s["price"])], ["Fixtures and fittings", "Carpets, curtains and blinds, integrated appliances as listed in TA10"],
                      ["Seller(s)", f"{s['vendor']}\nEmail: {s['vendor_email']}"], ["Seller's solicitor", s["vendor_solicitor"]],
                      ["Buyer(s)", s["buyer"]], ["Buyer's solicitor", s["buyer_solicitor"]],
                      ["Buyer's position", rng.choice(["First-time buyer, mortgage agreed in principle", "Cash buyer (proof of funds seen)",
                                                       "Sale agreed on own property, chain of 2", "Mortgage agreed in principle, nothing to sell"])],
                      ["Mortgage broker", rng.choice(["Not applicable", "Aire Mortgage Services (fictional)", "Own bank"])],
                      ["Target exchange / completion", f"Exchange within {rng.choice([8, 10, 12])} weeks; completion by agreement"],
                      ["Special conditions", rng.choice(["None", "Sale subject to survey", "Seller to remove shed before completion", "Vacant possession on completion"])]],
                     [52 * mm, 122 * mm], header=False, font_size=8.8, S=S), Spacer(1, 4 * mm),
             P("This sale is subject to contract. Calderbrook will monitor the progress of the sale and keep all parties informed. Our fee is "
               f"payable by the seller on completion in accordance with our terms ({Decimal(s['fee_rate']) * 100:.2f}% of the sale price plus VAT, minimum £2,250 plus VAT).", "j"),
             Spacer(1, 6 * mm), P(f"{neg['name']}\n{neg['title']}\nsales@{EMP['email_domain']}  ·  {EMP['phone']}", "n")]
    return story


def gbp0(x):
    return f"£{Decimal(x):,.0f}"


def mos_pdf(target, s):
    a = s["address"].split(",")[0] if not s["address"].startswith("Flat") else ", ".join(s["address"].split(",")[:2])
    fn = D.fname(f"MOS {a}.pdf" if R("mosn", s["id"]).random() < 0.6 else f"Memorandum of Sale - {a} - {s['id']}.pdf")
    p = target.path(ONEDRIVE, "Sales", "Memoranda of Sale", fn) if not target.sample else target.path(f"OneDrive - Sales - {fn}")
    from .base import cb_letterhead
    D.build_pdf(p, mos_story(s), title="Memorandum of Sale", author=STAFF[s["negotiator"]]["name"], creator="Microsoft Word",
                on_page=cb_letterhead(ref=s["id"]), margins=(20, 20, 33, 22))
    return p, fn


def run(target, log):
    n = 0
    for inv in CINV:
        if P_START <= dd(inv["date"]) <= P_END:
            p, fn = inv_pdf(target, inv)
            log("contractor_invoice", inv["id"], p)
            n += 1
    for s in SALES:
        if P_START <= dd(s["mos_date"]) <= P_END or (s["completion"] and P_START <= dd(s["completion"]) <= P_END):
            p, fn = mos_pdf(target, s)
            log("memorandum_of_sale", s["id"], p)
            n += 1
    return n


def samples(target):
    inv_pdf(target, next(i for i in CINV if i["kind"] == "monthly" and i["contractor"] == "C01" and i["date"].startswith("2026-10")))
    inv_pdf(target, next(i for i in CINV if i["trap"].startswith("C1")))
    inv_pdf(target, next(i for i in CINV if i["contractor"] == "C04" and R("scan", i["id"]).random() < 0.5 and dd(i["date"]) >= P_START))
    mos_pdf(target, next(s for s in SALES if s["trap"].startswith("SL1")))
