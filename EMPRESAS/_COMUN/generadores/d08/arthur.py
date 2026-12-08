"""Calderbrook (08): Arthur Online exports (CSV) and the monthly landlord statement runs (PDF, one per portfolio)."""
import os
from collections import defaultdict
from decimal import Decimal

from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Spacer, KeepTogether

from .base import (ARTHUR, CBANK, CERTS, CON, D, DEPO, EMP, LL, ONEDRIVE, P_END, P_START, PROP, PROPS_BY_LL, RR, RTX,
                   STAFF, STL, STMT, TEN, TNC, TNC_BY_UNIT, TODAY, UNIT, UNITS_BY_PROP, cb_letterhead, d_long, d_uk, dd,
                   dec, gbp, prop_addr, short_addr, tname)

ENC = "utf-8-sig"


def _csv(target, name, header, data):
    p = target.path(ARTHUR, name) if not target.sample else target.path(f"Arthur - {name}")
    D.write_text(p, "﻿" + D.csv_text([header] + data, sep=",", lineterm="\r\n"), encoding="utf-8")
    return p


def arthur_cert_dates(pid):
    """What Arthur shows: the latest certificate dates that were entered (G4: not updated)."""
    out = {}
    for kind in ("Gas Safety Record", "EICR", "EPC"):
        cs = sorted([c for c in CERTS if c["type"] == kind and c["property"] == pid and c["unit"] == "" and c["arthur_updated"] == "true"],
                    key=lambda c: c["issued"])
        out[kind] = cs[-1] if cs else None
    return out


def current_rent(tn, on):
    rent = dec(tn["rent_at_start"])
    nxt = None
    for rv in RR:
        if rv["tenancy"] != tn["id"]:
            continue
        if dd(rv["effective"]) <= on:
            rent = dec(rv["arthur_new_rent"])
        elif dd(rv["served"]) <= on:
            nxt = rv
    return rent, nxt


def status_of(tn, on=TODAY):
    s, e = dd(tn["start"]), dd(tn["end"])
    if s > on:
        return "Future"
    if e and e < on:
        return "Ended"
    if tn["notice_given"] and dd(tn["notice_given"]) <= on:
        return "Notice Given"
    return "Current"


def properties_csv(target):
    hdr = ["Property ID", "Reference", "Address Line 1", "Address Line 2", "City", "County", "Postcode", "Property Type", "Bedrooms",
           "Units", "Owner", "Owner ID", "Manager", "Portfolio", "Management Type", "Status", "Gas Supply", "Gas Safety Expiry",
           "EICR Expiry", "EPC Rating", "EPC Expiry", "Council Tax Band", "HMO", "Furnishing", "Year Built"]
    out = []
    for pid in sorted(PROP, key=lambda x: PROP[x]["arthur_ref"]):
        p = PROP[pid]
        cd = arthur_cert_dates(pid)
        units = UNITS_BY_PROP[pid]
        let = sum(1 for u in units if any(status_of(t) in ("Current", "Notice Given") for t in TNC_BY_UNIT[u["id"]]))
        status = "Let" if let == len(units) else "Vacant" if let == 0 else "Partially Let"
        ll = LL[p["landlord"]]
        mgr = STAFF["cb05" if p["portfolio"] == "North Leeds" else "cb06"]["name"]
        if pid == "P001":
            epc, eicr = "", ""
        else:
            epc = cd["EPC"]
            eicr = cd["EICR"]
        out.append([p["arthur_ref"], pid.replace("P", "CB"), p["address1"], p["address2"], "Leeds", "West Yorkshire", p["postcode"],
                    p["type"], p["bedrooms"] if pid != "P001" else "", len(units), ll["display_name"], ll["arthur_id"], mgr, p["portfolio"],
                    ll["service"], status, "Yes" if p["gas"] == "true" else "No",
                    d_uk(dd(cd["Gas Safety Record"]["expiry"])) if cd["Gas Safety Record"] else "",
                    d_uk(dd(eicr["expiry"])) if eicr else "", epc["rating"] if epc else "", d_uk(dd(epc["expiry"])) if epc else "",
                    p["council_tax_band"], "Yes - mandatory licence" if p["hmo"] == "true" else "No", p["furnished"], p["built"]])
    return _csv(target, "properties.csv", hdr, out)


def units_csv(target):
    hdr = ["Unit ID", "Unit Reference", "Property ID", "Property", "Unit Name", "Bedrooms", "Market Rent", "Status", "Current Tenancy",
           "Gas Safety Expiry", "EICR Expiry", "EPC Rating", "EPC Expiry"]
    out = []
    for uid in sorted(UNIT, key=lambda x: UNIT[x]["arthur_ref"]):
        u = UNIT[uid]
        p = PROP[u["property"]]
        cur = [t for t in TNC_BY_UNIT[uid] if status_of(t) in ("Current", "Notice Given")]
        fut = [t for t in TNC_BY_UNIT[uid] if status_of(t) == "Future"]
        st = "Let" if cur else ("Let Agreed" if fut else "Vacant")
        if cur and cur[0]["notice_given"]:
            st = "Let - Notice Given"
        eicr = epc = gas = ""
        if p["id"] == "P001":
            e = sorted([c for c in CERTS if c["type"] == "EICR" and c["unit"] == uid], key=lambda c: c["issued"])
            ep = sorted([c for c in CERTS if c["type"] == "EPC" and c["unit"] == uid], key=lambda c: c["issued"])
            eicr = d_uk(dd(e[-1]["expiry"])) if e else ""
            epc = ep[-1] if ep else None
        else:
            cd = arthur_cert_dates(p["id"])
            gas = d_uk(dd(cd["Gas Safety Record"]["expiry"])) if cd["Gas Safety Record"] else ""
            eicr = d_uk(dd(cd["EICR"]["expiry"])) if cd["EICR"] else ""
            epc = cd["EPC"]
        out.append([u["arthur_ref"], f"{p['id'].replace('P', 'CB')}-{(u['name'] or 'Whole').replace(' ', '')}", p["arthur_ref"],
                    f"{p['address1']}, {p['postcode']}", u["name"] or "Whole property", u["bedrooms"], f"{dec(u['market_rent']):.2f}",
                    st, (cur or fut or [{"id": ""}])[0]["id"], gas, eicr, epc["rating"] if epc else "", d_uk(dd(epc["expiry"])) if epc else ""])
    return _csv(target, "units.csv", hdr, out)


def tenancies_csv(target):
    hdr = ["Tenancy ID", "Unit ID", "Property", "Lead Tenant", "Tenants", "Tenancy Type", "Start Date", "End Date", "Notice Received",
           "Status", "Rent", "Rent Frequency", "Rent Due Day", "Next Rent", "Next Rent From", "Last Rent Change", "Deposit Amount",
           "Deposit Scheme", "Deposit Reference", "Deposit Registered", "Prescribed Info Sent", "Negotiator"]
    out = []
    for tid in sorted(TNC):
        tn = TNC[tid]
        u = UNIT[tn["unit"]]
        rent, nxt = current_rent(tn, min(TODAY, dd(tn["end"]) or TODAY))
        dep = DEPO.get(tid, {})
        last = ""
        for rv in RR:
            if rv["tenancy"] == tid and dd(rv["effective"]) <= TODAY:
                last = d_uk(dd(rv["effective"]))
        out.append([tid, u["arthur_ref"], prop_addr(tn["property"], tn["unit"]), tname(tn["lead"], True), "; ".join(tname(t) for t in tn["tenant_ids"]),
                    "Assured Periodic" if dd(tn["start"]) >= dd("2026-05-01") else "Assured Periodic (converted from AST 01/05/2026)",
                    d_uk(dd(tn["start"])), d_uk(dd(tn["end"])), d_uk(dd(tn["notice_given"])), status_of(tn), f"{rent:.2f}", "Monthly",
                    tn["due_day"], f"{dec(nxt['arthur_new_rent']):.2f}" if nxt else "", d_uk(dd(nxt["effective"])) if nxt else "", last,
                    f"{dec(tn['deposit']):.2f}", "SafeHold (Custodial)" if dep.get("scheme_ref") else "",
                    dep.get("scheme_ref", ""), d_uk(dd(dep.get("protected"))), d_uk(dd(dep.get("pi_served"))),
                    STAFF[tn["negotiator"]]["name"]])
    return _csv(target, "tenancies.csv", hdr, out)


def tenants_csv(target):
    hdr = ["Contact ID", "Title", "First Name", "Last Name", "Email", "Mobile", "Tenancy ID", "Lead Tenant", "Guarantor",
           "Guarantor Email", "Right to Rent Checked", "Status"]
    out = []
    tmap = {}
    for tn in TNC.values():
        for t in tn["tenant_ids"]:
            tmap[t] = tn
    for tid in sorted(TEN, key=lambda x: TEN[x]["arthur_id"]):
        t = TEN[tid]
        tn = tmap[tid]
        r2r = dd(tn["start"]) - __import__("datetime").timedelta(days=7 + int(tid[-1]))
        out.append([t["arthur_id"], t["title"], t["first_name"], t["last_name"], t["email"], t["mobile"], tn["id"],
                    "Yes" if tn["lead"] == tid else "No", t["guarantor"], t["guarantor_email"], d_uk(r2r),
                    "Current" if status_of(tn) in ("Current", "Notice Given") else ("Future" if status_of(tn) == "Future" else "Former")])
    return _csv(target, "tenants.csv", hdr, out)


def landlords_csv(target):
    hdr = ["Contact ID", "Type", "Company Name", "Title", "First Name", "Last Name", "Display Name", "Email", "Phone",
           "Correspondence Address", "Bank Account Name", "Sort Code", "Account Number", "Management Type", "Commission %",
           "Float", "NRL Approval", "Properties", "Owner Since"]
    out = []
    for code in sorted(LL, key=lambda x: LL[x]["arthur_id"]):
        l = LL[code]
        if not PROPS_BY_LL[code]:
            continue
        if l["kind"] == "company":
            comp, title, first, last = l["display_name"], "", l["contact_name"].split()[0], l["contact_name"].split()[-1]
        else:
            parts = l["display_name"].split()
            comp = ""
            title = " ".join(parts[:3]) if l["kind"] == "couple" else parts[0]
            first = l["salutation"].split(" and ")[0]
            last = parts[-1]
            if l["kind"] == "couple":
                title = "Mr & Mrs"
        out.append([l["arthur_id"], "Company" if l["kind"] == "company" else "Individual", comp, title, first, last, l["display_name"],
                    l["email"], l["phone"], l["address"], l["bank_payee"].title() if l["kind"] != "company" else l["display_name"],
                    l["sort_code"], l["account"], l["service"], f"{Decimal(l['commission_rate']) * 100:.2f}", l["reserve"],
                    "Yes" if l["nrl"] == "Yes" else "", len(PROPS_BY_LL[code]), d_uk(dd(l["since"]))])
    return _csv(target, "landlords.csv", hdr, out)


def rent_transactions_csv(target):
    hdr = ["Transaction ID", "Date", "Tenancy ID", "Unit", "Property", "Lead Tenant", "Type", "Description", "Debit", "Credit",
           "Balance", "Bank Reference", "Payer", "Payment Method", "Reconciled", "Statement"]
    stl_by_ref = {}
    for st in STMT:
        for l in STL[st["id"]]:
            if l["ref"]:
                stl_by_ref[l["ref"]] = st["month"]
    by_t = defaultdict(list)
    for t in RTX:
        by_t[t["tenancy"]].append(t)
    out = []
    for tid in sorted(by_t):
        tn = TNC[tid]
        bal = Decimal("0")
        opened = False
        for t in sorted(by_t[tid], key=lambda x: (x["date"], x["id"])):
            d = dd(t["date"])
            if d < P_START:
                if t["type"] != "Deposit received":
                    bal += dec(t["amount"])
                continue
            if not opened:
                out.append(["", d_uk(P_START), tid, UNIT[tn["unit"]]["arthur_ref"], short_addr(tn["property"], tn["unit"]),
                            tname(tn["lead"]), "Balance b/f", "Balance brought forward at 31/05/2026", "", "", f"{bal:.2f}", "", "", "", "", ""])
                opened = True
            amt = dec(t["amount"])
            typ = t["type"]
            if typ == "Deposit received":
                out.append([t["id"], d_uk(d), tid, UNIT[tn["unit"]]["arthur_ref"], short_addr(tn["property"], tn["unit"]), tname(tn["lead"]),
                            "Deposit", t["description"], "", f"{-amt:.2f}", f"{bal:.2f}", t["bank_ref"], t["payer"], "Bank Transfer", "Yes", ""])
                continue
            bal += amt
            method = "" if typ == "Rent charge" else ("Universal Credit" if t["payer"] == "DWP UC" else "Bank Transfer")
            m = stl_by_ref.get(t["id"], "")
            stmt = f"{__import__('calendar').month_abbr[int(m[5:])]} {m[:4]}" if m else ""
            out.append([t["id"], d_uk(d), tid, UNIT[tn["unit"]]["arthur_ref"], short_addr(tn["property"], tn["unit"]), tname(tn["lead"]),
                        "Rent Charge" if typ == "Rent charge" else "Payment", t["description"],
                        f"{amt:.2f}" if amt > 0 else "", f"{-amt:.2f}" if amt < 0 else "", f"{bal:.2f}", t["bank_ref"], t["payer"], method,
                        "" if typ == "Rent charge" else "Yes", stmt])
    return _csv(target, "rent_transactions.csv", hdr, out)


# ------------------------------------------------------------------ landlord statements (Arthur PDF output)
KIND_IN = ("Rent received", "Funds from landlord")


def statement_story(st, S):
    l = LL[st["landlord"]]
    P = lambda t, s="n", **k: D.P(t, s, S, **k)  # noqa: E731
    story = []
    addr = [l["display_name"]] + ([f"FAO {l['contact_name']}"] if l["kind"] == "company" else []) + [x.strip() for x in l["address"].split(",")]
    head = D.table([[P("\n".join(addr)), D.kv_table([("Statement date", d_uk(dd(st["run_date"]))), ("Period", f"{d_uk(dd(st['period_from']))} - {d_uk(dd(st['period_to']))}"),
                                                         ("Owner ref", l["arthur_id"]), ("Statement no.", st["id"].replace("ST-", "S"))], [30 * mm, 40 * mm], font_size=8)]],
                   [100 * mm, 74 * mm], header=False, grid=False)
    story += [Spacer(1, 4 * mm), head, Spacer(1, 4 * mm), P("Landlord Statement", "h1"),
              P(f"Management type: {l['service']}  ·  Fee rate: {Decimal(l['commission_rate']) * 100:.0f}% + VAT", "s")]
    lines = STL[st["id"]]
    by_prop = defaultdict(list)
    for ln in lines:
        by_prop[ln["property"]].append(ln)
    tot_in = tot_out = Decimal("0")
    for pid in sorted(by_prop, key=lambda x: (x == "", x)):
        rows = [["Date", "Description", "Money in", "Money out"]]
        for ln in sorted(by_prop[pid], key=lambda x: (x["date"], int(x["line"]))):
            amt = dec(ln["amount"])
            desc = ln["description"]
            if ln["kind"] == "Rent received" and ln["tenancy"]:
                tn = TNC[ln["tenancy"]]
                u = UNIT[tn["unit"]]["name"]
                desc = f"Rent received - {tname(tn['lead'])}" + (f" ({u})" if u else "")
            rows.append([d_uk(dd(ln["date"])), desc, gbp(amt) if amt > 0 else "", gbp(-amt) if amt < 0 else ""])
            if amt > 0:
                tot_in += amt
            else:
                tot_out += -amt
        title = prop_addr(pid) if pid else "Account"
        story += [Spacer(1, 3 * mm), P(title, "h3"),
                  D.table(rows, [22 * mm, 106 * mm, 23 * mm, 23 * mm], right=(2, 3), font_size=7.6, zebra=True)]
    bf, bal, paid, cf = dec(st["brought_forward"]), dec(st["balance"]), dec(st["paid"]), dec(st["carried_forward"])
    summ = [["Summary", ""], ["Balance brought forward", gbp(bf)], ["Total money in", gbp(tot_in)], ["Total money out", gbp(-tot_out)],
            ["Balance", gbp(bal)]]
    if dec(st["reserve"]) > 0:
        summ.append(["Retained (float held on account)", gbp(-dec(st["reserve"]))])
    if paid > 0:
        summ.append([f"Paid to you on {d_uk(dd(st['pay_date']))} to sort code {l['sort_code']}, account ****{l['account'][-4:]}", gbp(-paid)])
    summ.append(["Balance carried forward", gbp(cf)])
    story += [Spacer(1, 4 * mm), KeepTogether([D.table(summ, [130 * mm, 44 * mm], right=(1,), font_size=8, bold_rows=(-1,))])]
    if cf < 0:
        story.append(P(f"Your account is overdrawn by {gbp(-cf)}. Please transfer this amount to our client account "
                       f"(sort code {EMP['client_account']['sort_code']}, account {EMP['client_account']['account']}, reference {l['arthur_id']}).", "s"))
    story += [Spacer(1, 3 * mm), P("Fees are invoiced separately; your VAT invoice for this period is available on request and in your owner portal. "
                                     "Contractor invoices are available in your owner portal. Please check this statement and contact accounts@"
                                     f"{EMP['email_domain']} within 14 days with any query.", "xs")]
    return story


def statement_runs(target, only=None):
    S = D.styles(8.2)
    groups = defaultdict(list)
    for st in STMT:
        if st["in_period"] != "true":
            continue
        groups[(st["month"], st["portfolio"])].append(st)
    n = 0
    for (month, port), sts in sorted(groups.items()):
        if only and (month, port) != only:
            continue
        story = []
        run = dd(sts[0]["run_date"])
        cover = [D.P(f"Statement run - {port} portfolio", "h1", S), D.P(f"Period {d_long(dd(month + '-01'))[2:]} · run on {d_uk(run)} · "
                                                                        f"{len(sts)} statements", "n", S), Spacer(1, 4 * mm)]
        rows = [["Owner", "Owner ref", "Income", "Fees inc VAT", "Expenses", "Paid", "C/f"]]
        for st in sorted(sts, key=lambda s: LL[s["landlord"]]["display_name"].lower()):
            l = LL[st["landlord"]]
            rows.append([l["display_name"], l["arthur_id"], gbp(st["income"], False), gbp(st["fees"], False), gbp(st["expenses"], False),
                         gbp(st["paid"], False), gbp(st["carried_forward"], False)])
        tot = lambda k: sum(dec(s[k]) for s in sts)  # noqa: E731
        rows.append(["Total", "", gbp(tot("income"), False), gbp(tot("fees"), False), gbp(tot("expenses"), False), gbp(tot("paid"), False),
                     gbp(tot("carried_forward"), False)])
        cover.append(D.table(rows, [52 * mm, 20 * mm, 21 * mm, 21 * mm, 20 * mm, 21 * mm, 19 * mm], right=(2, 3, 4, 5, 6), font_size=6.8,
                             zebra=True, bold_rows=(-1,)))
        story += cover
        for st in sorted(sts, key=lambda s: LL[s["landlord"]]["display_name"].lower()):
            story.append(PageBreak())
            story += statement_story(st, S)
        y, m = month.split("-")
        fn = f"Statement run {port} {m}-{y}.pdf"
        p = target.path(ONEDRIVE, "Landlord Statements", y, fn) if not target.sample else target.path(f"OneDrive - Landlord Statements - {fn}")
        D.build_pdf(p, story, title=f"Landlord statements {port} {m}/{y}", author="Arthur Online", creator="Arthur Online",
                    on_page=cb_letterhead(ref=f"Statement run {m}/{y} · {port}"), margins=(18, 18, 32, 22), page_numbers="Page {p} of {n}")
        n += 1
    return n


def run(target):
    out = [properties_csv(target), units_csv(target), tenancies_csv(target), tenants_csv(target), landlords_csv(target),
           rent_transactions_csv(target)]
    n = statement_runs(target)
    return len(out) + n


def samples(target):
    for f in (properties_csv, units_csv, tenancies_csv, tenants_csv, landlords_csv, rent_transactions_csv):
        f(target)
    statement_runs(target, only=("2026-10", "City Centre"))
