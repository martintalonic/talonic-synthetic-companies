"""Calderbrook (08): Fixflo exports (issues, works orders) and contractors' quotes (PDF)."""
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import Spacer

from .base import (CON, D, FIXFLO, ISS, LL, P_END, P_START, PROP, R, STAFF, UNIT, WO, d_long, d_uk, dd, dec, gbp, prop_addr)

STATUS_ISS = {"Completed": "Closed - Completed", "Works order raised": "Works Order Issued", "Open": "Open",
              "Passed to landlord": "Closed - Landlord Arranging"}


def fx_addr(pid, uid=""):
    p = PROP[pid]
    u = UNIT[uid]["name"] if uid else ""
    a = (u + " " if u else "") + p["address1"].replace(",", "") + " " + (p["address2"] + " " if p["address2"] else "") + "Leeds " + p["postcode"]
    return a


def _csv(target, name, header, data):
    p = target.path(FIXFLO, name) if not target.sample else target.path(f"Fixflo - {name}")
    D.write_text(p, D.csv_text([header] + data, sep=",", lineterm="\r\n"), encoding="utf-8")
    return p


def issues_csv(target):
    hdr = ["IssueId", "Created", "PropertyRef", "PropertyAddress", "Title", "Category", "Priority", "Status", "ReportedBy",
           "ReporterType", "AssignedAgent", "Landlord", "JobRefs", "LastUpdated"]
    wo_by = {}
    for w in WO.values():
        wo_by.setdefault(w["issue"], []).append(w)
    out = []
    for iid in sorted(ISS, key=lambda x: (ISS[x]["created"], x)):
        i = ISS[iid]
        if dd(i["created"]) > P_END:
            continue
        ws = wo_by.get(iid, [])
        last = max([dd(w["completed"]) for w in ws if w["completed"]] + [dd(i["created"])])
        rep_type = "Tenant" if i["reported_by"] not in ("Inspection", "Lettings") and not i["reported_by"].startswith("Compliance") else "Agent"
        st = STATUS_ISS.get(i["status"], i["status"])
        out.append([iid, d_uk(dd(i["created"])) + " " + f"{8 + int(iid[-2:]) % 10:02d}:{int(iid[-3:]) % 60:02d}", PROP[i["property"]]["arthur_ref"],
                    fx_addr(i["property"], i["unit"] if PROP[i["property"]]["units"] != "1" else ""), i["title"], i["category"], i["priority"], st,
                    i["reported_by"], rep_type, STAFF[i["assigned"]]["name"], LL[PROP[i["property"]]["landlord"]]["display_name"],
                    "; ".join(w["id"] for w in ws), d_uk(last)])
    return _csv(target, "issues.csv", hdr, out)


def works_csv(target):
    hdr = ["JobRef", "IssueId", "PropertyAddress", "Contractor", "Trade", "Created", "TargetDate", "QuoteAmountNet", "ApprovedAmountNet",
           "OwnerApprovalRequired", "OwnerApprovedDate", "Status", "CompletedDate", "InvoiceNumber", "InvoiceAmountNet", "SpendLimitNet"]
    out = []
    for wid in sorted(WO, key=lambda x: (WO[x]["created"], x)):
        w = WO[wid]
        i = ISS[w["issue"]]
        tgt = dd(w["created"])
        from datetime import timedelta
        tgt = tgt + timedelta(days={"Emergency": 1, "Urgent": 3, "Routine": 14, "Planned": 21}.get(i["priority"], 14))
        out.append([wid, w["issue"], fx_addr(w["property"], i["unit"] if PROP[w["property"]]["units"] != "1" else ""), CON[w["contractor"]]["name"],
                    CON[w["contractor"]]["trade"], d_uk(dd(w["created"])), d_uk(tgt), w["quote"], w["approved_amount"],
                    "Yes" if w["needs_approval"] == "true" else "No", d_uk(dd(w["landlord_approval"])), w["status"], d_uk(dd(w["completed"])),
                    w["invoice"], w["invoice_amount"], "300.00"])
    return _csv(target, "works_orders.csv", hdr, out)


SCOPES = {
    "Boiler replacement": [("Supply Worcester Bosch Greenstar 4000 30kW combination boiler with 10-year warranty", 0.46),
                           ("Remove existing boiler, flue and controls; safe disposal (WEEE)", 0.06),
                           ("Install new boiler, horizontal flue kit and condensate route", 0.22),
                           ("Magnetic system filter and scale reducer", 0.05), ("Chemical power flush of heating system (up to 10 radiators)", 0.11),
                           ("Wireless programmable room thermostat", 0.06), ("Commissioning, Benchmark checklist and Building Regulations notification", 0.04)],
    "Roof repair - replace slipped tiles and flashing": [("Scaffold tower / access equipment hire (3 days)", 0.24), ("Strip and re-lay slipped concrete tiles to rear slope", 0.33),
                                                         ("Replace lead flashing to chimney stack (code 4)", 0.29), ("Clear and re-align gutters, make good", 0.08),
                                                         ("Waste removal", 0.06)],
    "Bathroom re-seal and replace extractor": [("Remove failed silicone and treat mould with fungicidal wash", 0.22), ("Re-seal bath and shower tray (anti-mould silicone)", 0.18),
                                                ("Supply and fit humidistat extractor fan (100mm) incl. ducting", 0.45), ("Stain-block and anti-mould paint to ceiling", 0.15)],
    "Rewire kitchen circuit and new consumer unit": [("Supply and install 10-way dual RCD consumer unit (18th Edition, AMD2)", 0.43),
                                                     ("Rewire kitchen ring final circuit incl. 6 double sockets", 0.36), ("Test and certify (EIC), notify Building Control", 0.13),
                                                     ("Making good plaster around chases", 0.08)],
    "Replace rotten back door and frame": [("Supply uPVC back door and frame, white, multipoint lock", 0.58), ("Remove existing door and frame, dispose", 0.12),
                                           ("Fit door, make good internal reveal and seal externally", 0.24), ("Supply 3 keys and handle set", 0.06)],
    "Damp proof course injection to rear wall": [("Hack off contaminated plaster to 1m (rear wall, 2 rooms)", 0.22), ("Inject chemical DPC cream", 0.31),
                                                 ("Re-plaster with salt-resistant render and skim", 0.37), ("Remove waste and leave clean", 0.10)],
    "Replace kitchen worktop and sink unit": [("Supply 3m laminate worktop and upstand", 0.34), ("Supply stainless steel sink, mixer tap and waste", 0.24),
                                              ("Remove old worktop and sink; fit new; reconnect plumbing", 0.34), ("Silicone and make good", 0.08)],
}
REMEDIAL = {"E1": [("Supply and fit RCBOs to socket circuits (4 no.)", 0.58), ("Replace damaged double socket outlet in kitchen", 0.12),
                   ("Re-test affected circuits and issue Electrical Installation Certificate / Minor Works", 0.30)],
            "G5": [("Disconnect and cap gas fire supply, remove appliance and dispose", 0.55), ("Make good fireplace opening with vented closure plate", 0.30),
                   ("Tightness test and update gas safety record", 0.15)]}


def split(total, scope, rng):
    lines, acc = [], Decimal("0")
    for i, (txt, w) in enumerate(scope):
        if i == len(scope) - 1:
            v = total - acc
        else:
            v = (total * Decimal(str(w)) * Decimal(str(rng.uniform(0.94, 1.06)))).quantize(Decimal("1"))
            acc += v
        lines.append((txt, v))
    return lines


def quote_pdf(target, w):
    c = CON[w["contractor"]]
    i = ISS[w["issue"]]
    rng = R("quote", w["id"])
    total = dec(w["quote"])
    scope = SCOPES.get(w["title"]) or REMEDIAL.get("E1" if "EICR" in w["title"] else "G5") or [(w["title"], 1.0)]
    lines = split(total, scope, rng)
    qno = {"C01": "Q", "C02": "KPM-Q", "C03": "BWQ", "C06": "WHS-Q", "C07": "SCQ", "C09": "RR-Q", "C14": "DDN-Q"}.get(c["code"], "Q") + str(1200 + int(w["id"][3:]) % 900)
    qdate = dd(w["created"])
    font = {"C01": "Helvetica", "C02": "Times", "C03": "Helvetica", "C06": "Helvetica", "C07": "Courier", "C09": "Times", "C14": "Helvetica"}.get(c["code"], "Helvetica")
    S = D.styles(9, font)
    accent = colors.HexColor({"C01": "#C0392B", "C02": "#2C3E50", "C03": "#1565C0", "C06": "#E67E22", "C07": "#6A1B9A", "C09": "#5D4037", "C14": "#00796B"}.get(c["code"], "#333333"))

    def on_page(cv, doc):
        cv.setFillColor(accent)
        cv.rect(0, 287 * mm, 210 * mm, 10 * mm, stroke=0, fill=1)
        cv.setFillColor(colors.white)
        cv.setFont(S["_bold"], 11)
        cv.drawString(18 * mm, 290.5 * mm, D.safe(c["name"]))
    vat = (total * Decimal("0.2")).quantize(Decimal("0.01")) if c["vat_registered"] == "true" else Decimal("0")
    P = lambda t, s="n": D.P(t, s, S)  # noqa: E731
    hdr = [P(f"{c['address']}\nTel {c['phone']}  ·  {c['email']}" + (f"\nVAT Reg No {c['vat_number'][2:5]} {c['vat_number'][5:9]} {c['vat_number'][9:]}" if c["vat_number"] else "")
             + (f"\nGas Safe Register No. {c['gas_safe_business']}" if c["gas_safe_business"] else "")),
           D.kv_table([("QUOTATION", qno), ("Date", d_uk(qdate)), ("Valid for", "30 days"), ("Your ref", f"Fixflo {w['id']} / {w['issue']}")],
                      [24 * mm, 46 * mm], font_size=8.5, S=S)]
    story = [Spacer(1, 6 * mm), D.table([hdr], [104 * mm, 70 * mm], header=False, grid=False), Spacer(1, 5 * mm),
             P("Prepared for: Mark Bennett, Maintenance Coordinator, Calderbrook Lettings & Estates Ltd, Calder House, 14 Brookfield Row, Leeds LS1 4PQ"),
             P(f"Site address: {prop_addr(w['property'], i['unit'] if PROP[w['property']]['units'] != '1' else None)}"),
             P(f"Landlord: {LL[PROP[w['property']]['landlord']]['display_name']} (via managing agent)", "s"), Spacer(1, 3 * mm),
             P(w["title"], "h2"), P(f"Further to our visit on {d_uk(qdate)} following the report \"{i['title']}\", we are pleased to quote as follows. "
                                    "Price includes labour, materials and waste removal unless stated.")]
    rows = [["Item", "Description", "Amount"]] + [[str(k + 1), t, gbp(v)] for k, (t, v) in enumerate(lines)]
    rows += [["", "Subtotal", gbp(total)], ["", "VAT @ 20%" if vat else "VAT (not VAT registered)", gbp(vat)], ["", "TOTAL", gbp(total + vat)]]
    story += [D.table(rows, [12 * mm, 132 * mm, 30 * mm], right=(2,), font_size=8.5, S=S, bold_rows=(-1,)), Spacer(1, 4 * mm),
              P("Terms", "h3"), P("1. Works to be booked within 10 working days of written acceptance. 2. Any additional works found once work begins "
                                  "will be quoted separately and not carried out without approval. 3. Payment 14 days from invoice. "
                                  "4. Workmanship guaranteed for 12 months; manufacturer's warranty applies to materials.", "s"),
              Spacer(1, 6 * mm), P(f"Quoted by: {c['contact']}"), D.Signature(f"q{w['id']}")]
    names = {"C01": f"Quotation {qno} - {fx_addr(w['property'])[:40]}.pdf", "C02": f"KPM Quote {qno}.pdf", "C03": f"BW_Quote_{qno}.pdf",
             "C06": f"WHS quote {qno} {d_uk(qdate).replace('/', '.')}.pdf", "C07": f"quote-{qno.lower()}.pdf",
             "C09": f"Ridgeline Roofing Quotation {qno}.pdf", "C14": f"DDN Survey and Quote {qno}.pdf"}
    fn = D.fname(names.get(c["code"], f"Quote {qno}.pdf"))
    p = target.path(FIXFLO, "Quotes", fn) if not target.sample else target.path(f"Fixflo - Quotes - {fn}")
    D.build_pdf(p, story, title=f"Quotation {qno}", author=c["name"], creator=c["name"], on_page=on_page, margins=(18, 18, 16, 18))
    return p


def quotes(target, only=None):
    n = 0
    for wid in sorted(WO):
        w = WO[wid]
        if not w["quote"] or not (P_START <= dd(w["created"]) <= P_END):
            continue
        if only and wid != only:
            continue
        quote_pdf(target, w)
        n += 1
    return n


def run(target):
    issues_csv(target)
    works_csv(target)
    return 2 + quotes(target)


def samples(target):
    issues_csv(target)
    works_csv(target)
    w = sorted([w for w in WO.values() if w["quote"] and "Boiler" in w["title"] and dd(w["created"]) >= P_START], key=lambda x: x["id"])[0]
    quotes(target, only=w["id"])
