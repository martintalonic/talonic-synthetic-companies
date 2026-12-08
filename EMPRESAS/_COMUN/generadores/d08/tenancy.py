"""Calderbrook (08): tenancy documents in OneDrive. Written statement of terms (assured periodic tenancy), Section 13
notices (Form 4A) with covering letter, deposit protection certificates and prescribed information, landlord Terms of
Business."""
import datetime as dt
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Spacer, KeepTogether

from .base import (CERTS, D, DEPO, EMP, LL, ONEDRIVE, P_END, P_START, PROP, PROPS_BY_LL, R, RR, STAFF, TEN, TNC, UNIT, cb_letterhead,
                   d_long, d_ord, d_uk, dd, dec, gbp, prop_addr, short_addr, abbrev, tname, tenants_of)

S = D.styles(10.4, "Times")
SH = D.styles(8.6)


def P(t, s="j", st=None, **k):
    return D.P(t, s, st or S, **k)


def clause(num, title, paras, st=None):
    out = [P(f"{num}. {title}", "h3", st)]
    for i, t in enumerate(paras):
        out.append(P(f"{num}.{i + 1}  {t}", "j", st))
    return out


# ------------------------------------------------------------------ tenancy agreement (written statement of terms)
def agreement_story(tn):
    p = PROP[tn["property"]]
    u = UNIT[tn["unit"]]
    l = LL[p["landlord"]]
    start = dd(tn["start"])
    rent = dec(tn["agreement_rent"])
    dep = dec(tn["deposit"])
    ts = tenants_of(tn, True)
    hmo = p["hmo"] == "true"
    room = u["name"]
    neg = STAFF[tn["negotiator"]]
    due = int(tn["due_day"])
    story = [P("ASSURED PERIODIC TENANCY", "h1"), P("Written statement of terms", "h2"),
             P("This agreement is made under Part I of the Housing Act 1988 as amended by the Renters' Rights Act 2025. It creates an "
               "assured periodic tenancy. There is no fixed term: the tenancy continues from month to month until it is ended in one "
               "of the ways set out in clause 15. Please read it carefully before signing.", "j"), Spacer(1, 2 * mm)]
    rows = [["Agreement date", d_uk(start - dt.timedelta(days=R("agd", tn["id"]).randint(5, 16)))],
            ["Landlord", l["display_name"] + (f" (Company No. {l['company_number']})" if l["company_number"] else "")],
            ["Landlord's address for service", "c/o Calderbrook Lettings & Estates Ltd, Calder House, 14 Brookfield Row, Leeds LS1 4PQ"],
            ["Agent", "Calderbrook Lettings & Estates Ltd (managing agent)" if l["service"] == "Fully managed" else "Calderbrook Lettings & Estates Ltd (rent collection)"],
            ["Tenant(s)", "\n".join(ts)],
            ["Property", (f"{room} (bedroom) with shared use of the kitchen, bathroom and communal areas at " if hmo else "") + prop_addr(tn["property"])],
            ["Furnishing", p["furnished"] + " (see inventory)"], ["Start date", d_long(start)],
            ["Rent", f"{gbp(rent)} per calendar month, payable in advance on the {due}{'st' if due in (1, 21) else 'nd' if due in (2, 22) else 'rd' if due in (3, 23) else 'th'} day of each month"],
            ["Rent period", f"Monthly, beginning on the {due}{'st' if due in (1, 21) else 'nd' if due in (2, 22) else 'rd' if due in (3, 23) else 'th'} of each month"],
            ["Deposit", f"{gbp(dep)} (no more than five weeks' rent), protected with SafeHold Deposit Protection (custodial scheme)"],
            ["Bills included" if hmo else "Bills", "Gas, electricity, water, broadband and council tax are included in the rent" if hmo
             else "The tenant pays council tax, gas, electricity, water and broadband"],
            ["Permitted occupiers", "None" if len(ts) > 1 or hmo else "None, unless agreed in writing"],
            ["Rent paid to", f"{EMP['client_account']['name']}, sort code {EMP['client_account']['sort_code']}, account {EMP['client_account']['account']}, reference {tn['id']}"]]
    story += [D.table(rows, [46 * mm, 128 * mm], header=False, font_size=8.6, S=S), Spacer(1, 3 * mm)]
    story += clause(1, "Definitions and interpretation", [
        "\"Landlord\" includes anyone who later owns the landlord's interest. \"Tenant\" means each person named as tenant; where there is more "
        "than one, their obligations are joint and several, which means each of them is responsible for the whole rent and for complying with "
        "all of the tenant's obligations.",
        "\"Property\" means the premises described above, with the fixtures, fittings and contents listed in the inventory." + (
            " The tenant has exclusive use of the room and shares the kitchen, bathrooms and communal areas with other occupiers." if hmo else ""),
        "\"Agent\" means Calderbrook Lettings & Estates Ltd or any other agent the landlord appoints and notifies in writing.",
        "References to legislation include later amendments. Headings do not affect interpretation."])
    story += clause(2, "The tenancy", [
        "The landlord lets the property to the tenant on an assured periodic tenancy from the start date. Each period is one month.",
        "The tenant may stay in the property for as long as they wish, subject to their right to end the tenancy and to the landlord's right "
        "to seek possession on a ground in Schedule 2 to the Housing Act 1988 (clause 15).",
        "This written statement contains the terms of the tenancy required by section 16D of the Housing Act 1988. The landlord has given the "
        "tenant the government's information about the tenancy on or before the date of this agreement."])
    story += clause(3, "Rent", [
        f"The tenant must pay the rent of {gbp(rent)} per month in advance on the rent day without deduction, except where the law allows. "
        "The first payment is due on or before the start date.",
        "The landlord will not require any rent to be paid before this agreement is signed or more than the first month's rent in advance.",
        "Rent must be paid by bank transfer to the client account shown above quoting the tenancy reference. Payment by standing order is "
        "recommended. Cash is not accepted at the agent's office.",
        "If rent is more than 14 days late the landlord may charge interest at 3% a year above the Bank of England base rate from the due "
        "date until payment, as permitted by the Tenant Fees Act 2019. No other default fee applies.",
        "If housing costs are paid by Universal Credit, the tenant remains responsible for any shortfall."])
    story += clause(4, "Rent increases", [
        "The rent may only be increased by the landlord serving a notice under section 13 of the Housing Act 1988 in the prescribed form "
        "(Form 4A), giving at least two months' notice. The new rent takes effect at the start of a rent period.",
        "The rent may not be increased more than once in any period of 52 weeks, and not within the first 52 weeks of the tenancy.",
        "The tenant may refer a section 13 notice to the First-tier Tribunal (Property Chamber) before the new rent takes effect. The tribunal "
        "will decide the open market rent, and the new rent cannot exceed the rent proposed in the notice.",
        "Rent can also be changed if both parties agree in writing."])
    story += clause(5, "Deposit", [
        f"The tenant has paid a deposit of {gbp(dep)}. Within 30 days of receiving it the landlord, through the agent, will protect it with "
        "SafeHold Deposit Protection, a custodial scheme, and give the tenant the prescribed information required by section 213 of the Housing "
        "Act 2004 and the Housing (Tenancy Deposits) (Prescribed Information) Order 2007.",
        "At the end of the tenancy the deposit is returned within 10 days of the amount being agreed, less any deductions for unpaid rent or "
        "bills the tenant is liable for, damage beyond fair wear and tear, missing items, and cleaning needed to restore the property to the "
        "standard recorded in the check-in inventory.",
        "If the parties cannot agree, either may refer the dispute to the scheme's free alternative dispute resolution service.",
        "The deposit may not be used by the tenant as payment of the last month's rent."])
    story += clause(6, "Utilities and council tax", ([
        "The rent includes gas, electricity, water and sewerage, broadband and council tax for the property, subject to the fair use policy "
        "in the house rules (Schedule 2).",
        "The tenant must not change the supplier of any utility."] if hmo else [
        "The tenant is responsible for council tax and for all charges for gas, electricity, water and sewerage, telephone, broadband and the "
        "television licence for the property during the tenancy.",
        "The tenant must give meter readings to the agent at the start and end of the tenancy and must not change the meters.",
        "The tenant may change the energy supplier, but must tell the agent and leave the account in credit or settled when the tenancy ends."]))
    story += clause(7, "Use of the property", [
        "The tenant must use the property as a private home for the tenant" + (" alone" if hmo else " and the household named in this agreement") +
        " and must not run a business from it that brings customers to the property.",
        "The tenant must not do anything that is a nuisance or annoyance to neighbours, and must not use the property for anything illegal or immoral.",
        "The tenant must not smoke or vape inside the property.",
        "The tenant must not sublet, take in lodgers or part with possession of the whole or any part of the property without the landlord's "
        "written consent, which will not be unreasonably withheld."])
    story += clause(8, "Pets", [
        "The tenant may ask in writing for consent to keep a pet. The landlord must reply within 28 days and may not unreasonably refuse.",
        "The landlord may make consent conditional on the tenant keeping pet damage insurance or reimbursing the cost of such insurance.",
        "The tenant is responsible for any damage, fouling or nuisance caused by a pet beyond fair wear and tear."])
    story += clause(9, "Condition, cleaning and repairs", [
        "The tenant must keep the interior of the property clean and in the same condition as at the start of the tenancy, fair wear and tear excepted.",
        "The tenant must report any repair or defect promptly through the agent's online repair system (Fixflo) or, in an emergency, by "
        "telephone on 0113 496 0412 (out of hours: option 2).",
        "The tenant must ventilate the property, use extractor fans and heat it reasonably to prevent condensation and mould, and must report any damp or mould.",
        "The tenant must replace light bulbs, fuses and batteries in smoke and carbon monoxide alarms, test the alarms monthly and report any fault.",
        "The tenant must not make alterations, redecorate, or fix anything to the walls beyond small picture hooks without written consent.",
        "The tenant must take reasonable steps to prevent frozen pipes when the property is empty in cold weather."])
    story += clause(10, "Landlord's obligations", [
        "The landlord will allow the tenant quiet enjoyment of the property without interruption by the landlord or the agent.",
        "The landlord will keep in repair the structure and exterior and the installations for the supply of water, gas, electricity, sanitation, "
        "space heating and hot water, as required by section 11 of the Landlord and Tenant Act 1985.",
        "The landlord will ensure the property is fit for human habitation and free of category 1 hazards.",
        "The landlord will arrange an annual gas safety check by a Gas Safe registered engineer for every gas appliance and flue and give the "
        "tenant a copy of the record within 28 days of the check (and before the tenant moves in).",
        "The landlord will have the electrical installation inspected and tested at least every five years and give the tenant a copy of the report.",
        "The landlord will provide a valid Energy Performance Certificate and working smoke alarms on every storey and carbon monoxide "
        "alarms in any room with a fixed combustion appliance.",
        "The landlord will insure the building and the landlord's contents. The tenant is advised to insure their own belongings."])
    story += clause(11, "Access", [
        "The landlord or agent may enter at reasonable times, with at least 24 hours' written notice, to inspect the property or carry out "
        "repairs, safety checks and works the landlord is required to do.",
        "In an emergency the landlord or agent may enter without notice.",
        "The tenant must allow access for the annual gas safety check and the electrical inspection; refusing access may put the tenant's safety at risk."])
    story += clause(12, "Keys and security", [
        f"The tenant has received {2 if not hmo else 1} set(s) of keys. Lost keys and replacement locks are at the tenant's cost where the "
        "loss is the tenant's fault.",
        "The tenant must lock all doors and windows when the property is empty and tell the agent if it will be empty for more than 21 days."])
    story += clause(13, "Data protection", [
        "The landlord and the agent will process the tenant's personal data to manage the tenancy, collect rent, protect the deposit, "
        "comply with the law (including right to rent checks), and share it with contractors, utility companies, the local authority and "
        "the deposit scheme where necessary. The agent's privacy notice is available on request."])
    story += clause(14, "Notices", [
        "Notices to the landlord may be served at the address for service above, or by email to lettings@" + EMP["email_domain"] + ".",
        "Notices to the tenant may be served at the property, or by email to the address the tenant has given, which the tenant agrees to "
        "accept for service of notices."])
    story += clause(15, "Ending the tenancy", [
        "The tenant may end the tenancy by giving the landlord at least two months' written notice, ending at the end of a rent period. "
        "Joint tenants: a notice given by one ends the tenancy for all.",
        "The landlord may only end the tenancy by obtaining a possession order from the court on one or more of the grounds in Schedule 2 "
        "to the Housing Act 1988, after serving notice in the prescribed form (Form 3) giving the notice period required for that ground.",
        "At the end of the tenancy the tenant must leave the property clean and in the condition recorded at check-in, return all keys, "
        "remove their belongings and give a forwarding address."])
    story += clause(16, "Inventory and check-out", [
        "An independent inventory clerk will check the tenant out at the end of the tenancy against the check-in inventory. The tenant is "
        "invited to attend. The cost of the check-out is paid by the landlord.",
        "Items listed in the inventory must not be removed from the property or stored in the loft, garage or shed without consent.",
        "The tenant must return the property with all keys, fobs and parking permits, and must not leave rubbish, food or personal items behind."])
    story += clause(17, "Outside areas, refuse and parking", ([
        "Communal areas, corridors and stairwells must be kept clear of bicycles, prams and belongings at all times (fire safety).",
        "Refuse and recycling must be placed in the bin store provided. Bulky items must be removed by the tenant at their own cost.",
        "Parking is only permitted in the space allocated to the property, if any, using the permit provided."] if not p["type"].endswith("house") else [
        "The tenant must keep the garden tidy, cut the grass regularly in the growing season and keep paths clear, but is not required to "
        "carry out tree surgery or structural garden work.",
        "The tenant must put the wheelie bins out for collection on the scheduled days and keep them clean, and must not allow rubbish to accumulate.",
        "The tenant must not keep a caravan, boat or untaxed vehicle at the property."]))
    story += clause(18, "Insurance", [
        "The landlord insures the building and the landlord's contents. The tenant must not do anything that would invalidate that insurance "
        "or increase the premium, and must tell the agent of any damage that might give rise to a claim.",
        "The tenant's own belongings are not covered by the landlord's insurance. The tenant is strongly advised to take out contents and "
        "accidental damage insurance."])
    story += clause(19, "Right to rent", [
        "The tenant confirms that the information given for the right to rent check is true. Where a tenant has a time-limited right to rent, "
        "the agent will carry out a follow-up check before it expires and the tenant must co-operate with it."])
    if any(TEN[t]["student"] == "true" for t in tn["tenant_ids"]):
        story += clause(20, "Guarantor", [
            "Each tenant who is a full-time student has provided a guarantor who has signed a separate deed of guarantee. The guarantee "
            "covers the rent and the tenant's other obligations for the duration of this tenancy, limited to the tenant's share of the rent.",
            "The guarantor will be given a copy of any section 13 notice served under clause 4."])
    story += clause(21, "Other terms", [
        "No fees, charges or payments may be required from the tenant other than those permitted by Schedule 1 to the Tenant Fees Act 2019.",
        "If any term is found to be unfair or unenforceable, the rest of the agreement remains in force.",
        "This agreement is governed by the law of England.",
        "The landlord's address in England for the service of notices (section 48 Landlord and Tenant Act 1987) is the address for service "
        "shown at the start of this agreement.",
        "If the tenant has a complaint about the agent, it should be made in writing to the Lettings Director. If it is not resolved within "
        "eight weeks, the tenant may refer it to " + EMP["redress"] + "."])
    if hmo:
        story += [P("Schedule 2 - House rules", "h3"), P("Quiet hours 23:00-07:00 · Kitchen left clean after use · Bins out on Tuesday night · "
                                                         "Fire doors kept closed · No candles · Bicycles only in the rear yard.", "j")]
    comp = [["Document", "Reference / result", "Date", "Valid until"]]
    for kind in ("Gas Safety Record", "EICR", "EPC"):
        cs = [c for c in CERTS if c["type"] == kind and c["property"] == tn["property"] and c["unit"] in ("", tn["unit"])
              and dd(c["issued"]) <= start]
        cs.sort(key=lambda c: c["issued"])
        if kind == "Gas Safety Record" and p["gas"] != "true":
            comp.append([kind, "No gas supply at the property", "", ""])
            continue
        if cs:
            c = cs[-1]
            res = f"Rating {c['rating']} ({c['score']})" if kind == "EPC" else c["result"]
            comp.append([kind, f"{c['serial']} - {res}", d_uk(dd(c["issued"])), d_uk(dd(c["expiry"]))])
    comp.append(["Smoke and CO alarms", "Tested at check-in", d_uk(start - dt.timedelta(days=1)), ""])
    comp.append(["How to Rent guide / information sheet", "Provided by email", d_uk(start - dt.timedelta(days=3)), ""])
    story += [P("Schedule 3 - Safety and compliance documents given to the tenant", "h3"),
              D.table(comp, [52 * mm, 62 * mm, 28 * mm, 28 * mm], font_size=8.6, S=S)]
    story += [P("Schedule 1 - Inventory", "h3"),
              P(f"The inventory and schedule of condition prepared by Inventory Hub Leeds on {d_uk(start - dt.timedelta(days=1))} forms part of "
                "this agreement. The tenant has 7 days from the start date to return any comments.", "j"),
              P("Information provided with this agreement: gas safety record, EICR, EPC, smoke and CO alarm test record, deposit protection "
                "prescribed information (within 30 days), the government's How to Rent guide and tenancy information sheet.", "j"),
              Spacer(1, 4 * mm), P("Signatures", "h2")]
    sig = []
    for i, t in enumerate(ts):
        sig.append([P(f"Tenant: {t}", "n"), D.Signature(f"sig{tn['id']}{i}", w=40 * mm, h_=11 * mm),
                    P(f"Signed electronically {d_uk(start - dt.timedelta(days=R('sg', tn['id'], i).randint(2, 9)))} 1{i}:{R('m', tn['id'], i).randint(10, 59)}", "s")])
    sig.append([P(f"For the landlord: {neg['name']}, {neg['title']}, Calderbrook Lettings & Estates Ltd, as agent", "n"),
                D.Signature(f"signeg{tn['id']}", w=40 * mm, h_=11 * mm), P(f"Signed electronically {d_uk(start - dt.timedelta(days=2))}", "s")])
    story.append(D.table(sig, [80 * mm, 48 * mm, 46 * mm], header=False, grid=False))
    story.append(P(f"Signing certificate: envelope {D.h('env', tn['id'], n=8).upper()}-{D.h('env2', tn['id'], n=4).upper()}. All signers "
                   "authenticated by email link and SMS code.", "xs"))
    env = D.h("env", tn["id"], n=8).upper()
    trail = [["Event", "Signer", "Date and time (UK)", "IP address"]]
    k = 0
    for i, t in enumerate(ts):
        d0 = start - dt.timedelta(days=R("sg", tn["id"], i).randint(2, 9))
        trail.append(["Sent", t, f"{d_uk(d0 - dt.timedelta(days=1))} 16:{10 + i:02d}", ""])
        trail.append(["Viewed", t, f"{d_uk(d0)} 1{i}:{R('m', tn['id'], i).randint(0, 9):02d}", f"86.{R('ip', tn['id'], i).randint(1, 250)}.{R('ip2', tn['id'], i).randint(1, 250)}.{R('ip3', tn['id'], i).randint(1, 250)}"])
        trail.append(["Signed", t, f"{d_uk(d0)} 1{i}:{R('m', tn['id'], i).randint(10, 59)}", f"86.{R('ip', tn['id'], i).randint(1, 250)}.{R('ip2', tn['id'], i).randint(1, 250)}.{R('ip3', tn['id'], i).randint(1, 250)}"])
    trail.append(["Signed", f"{neg['name']} (agent)", f"{d_uk(start - dt.timedelta(days=2))} 09:4{k}", "81.144.20.17"])
    trail.append(["Completed", "-", f"{d_uk(start - dt.timedelta(days=2))} 09:4{k + 1}", ""])
    story += [PageBreak(), P("Signing certificate", "h2"), P(f"Envelope {env} · Document: Assured Periodic Tenancy - {short_addr(tn['property'], tn['unit'])} · "
                                                                  f"{len(ts) + 1} signers · Status: Completed", "s"), Spacer(1, 3 * mm),
              D.table(trail, [24 * mm, 60 * mm, 46 * mm, 40 * mm], font_size=8.2, S=S)]
    return story


def agreement_name(tn):
    a = abbrev(short_addr(tn["property"], tn["unit"]))
    lead = TEN[tn["lead"]]["last_name"]
    start = dd(tn["start"])
    r = R("agname", tn["id"]).random()
    neg = tn["negotiator"]
    if neg == "cb03":
        return f"Tenancy Agreement - {a} - {lead} (signed).pdf"
    if r < 0.3:
        return f"TA {a} {start:%d.%m.%y}.pdf"
    if r < 0.55:
        return f"{a} - {lead} - Written Statement SIGNED.pdf"
    if r < 0.8:
        return f"Assured Periodic Tenancy {a} {lead}.pdf"
    return f"{lead}_{a.replace(' ', '_')}_tenancy_{start:%Y%m%d}.pdf"


def agreement_pdf(target, tn):
    start = dd(tn["start"])
    fn = D.fname(agreement_name(tn))
    p = (target.path(ONEDRIVE, "Tenancy Agreements", str(start.year), f"{start.month:02d} {start:%B}", fn) if not target.sample
         else target.path(f"OneDrive - Tenancy Agreements - {fn}"))
    D.build_pdf(p, agreement_story(tn), title=f"Tenancy agreement {tn['id']}", author="Calderbrook Lettings & Estates Ltd",
                creator="Calderbrook eSign", on_page=cb_letterhead(ref=f"Tenancy ref {tn['id']}"), margins=(20, 20, 33, 22),
                page_numbers="Page {p} of {n}")
    return p, fn


# ------------------------------------------------------------------ Section 13 notice (Form 4A)
def s13_story(rv):
    tn = TNC[rv["tenancy"]]
    p = PROP[tn["property"]]
    l = LL[p["landlord"]]
    served = dd(rv["served"])
    eff = dd(rv["effective"])
    ts = tenants_of(tn, True)
    pm = STAFF["cb05" if p["portfolio"] == "North Leeds" else "cb06"]
    cover = [Spacer(1, 4 * mm), P("\n".join(ts + prop_addr(tn["property"], tn["unit"], lines=True)), "n", SH), Spacer(1, 4 * mm),
             P(d_long(served), "n", SH), Spacer(1, 3 * mm), P(f"Our ref: {tn['id']} / {rv['id']}", "n", SH), Spacer(1, 3 * mm),
             P(f"Dear {' and '.join(t.split()[0] + ' ' + t.split()[-1] for t in ts) if len(ts) < 3 else 'Tenants'},", "n", SH),
             P("Proposed new rent - notice under section 13 of the Housing Act 1988", "h3", SH),
             P(f"We write on behalf of your landlord, {l['display_name']}, following our annual review of the rent for "
               f"{short_addr(tn['property'], tn['unit'])}. Please find enclosed a notice in the prescribed form (Form 4A) proposing a new rent of "
               f"{gbp(rv['new_rent'])} per month, starting on {d_long(eff)}. Your current rent is {gbp(rv['old_rent'])} per month.", "j", SH),
             P("The proposed rent reflects current rents for similar homes in the area. You do not need to do anything if you accept it: from the "
               f"starting date simply pay the new amount. If you pay by standing order, please amend it before {d_uk(eff)}.", "j", SH),
             P("If you think the proposed rent is more than the market rent, you can apply to the First-tier Tribunal (Property Chamber) before "
               "the starting date. Guidance is included in the notes to the form. You are also welcome to contact us to discuss it.", "j", SH),
             Spacer(1, 3 * mm), P("Yours sincerely,", "n", SH), D.Signature(f"s13cov{rv['id']}", w=38 * mm, h_=11 * mm),
             P(f"{pm['name']}\n{pm['title']}\nfor Calderbrook Lettings & Estates Ltd, agent for the landlord", "n", SH), PageBreak()]
    F = D.styles(8.6)
    Pf = lambda t, s="j": D.P(t, s, F)  # noqa: E731
    form = [Pf("Form 4A", "h3"), Pf("Housing Act 1988 section 13(2) as amended by the Renters' Rights Act 2025", "s"),
            Pf("Landlord's notice proposing a new rent under an assured periodic tenancy", "h2"),
            Pf("Please write clearly in black ink. Please tick boxes where appropriate.", "xs"), Spacer(1, 2 * mm),
            Pf("This form should be used to propose a new rent under an assured periodic tenancy, including an assured agricultural occupancy. "
               "It should not be used where there is a current rent review clause in the tenancy agreement which allows for rent increases.", "s"),
            Spacer(1, 2 * mm)]
    box = lambda label, val: [Pf(label, "b"), Pf(val, "n")]  # noqa: E731
    rows = [box("1. To the tenant(s):", "\n".join(ts)),
            box("2. Address of premises:", prop_addr(tn["property"], tn["unit"])),
            box("3. This is to give notice that as from:", f"{d_uk(eff)}  your landlord proposes to charge a new rent."),
            box("4. (a) The new rent will be:", f"{gbp(rv['new_rent'])} per calendar month (in place of the existing rent of {gbp(rv['old_rent'])} per calendar month)"),
            box("(b) Does the rent include council tax?", "No"),
            box("(c) Does the rent include charges for water and sewerage?", "Yes - included" if p["hmo"] == "true" else "No"),
            box("(d) Does the rent include fixed service charges?", "No"),
            box("5. Name and address of landlord:", f"{l['display_name']}\nc/o Calderbrook Lettings & Estates Ltd, Calder House, 14 Brookfield Row, Leeds LS1 4PQ"),
            box("6. Signed by the landlord's agent:", ""), ]
    form.append(D.table(rows, [62 * mm, 112 * mm], header=False, font_size=8.4, S=F))
    form += [D.table([[D.Signature(f"s13{rv['id']}", w=42 * mm, h_=11 * mm), Pf(f"{pm['name']} for Calderbrook Lettings & Estates Ltd (agent)\n"
                                                                                 f"Telephone: {EMP['phone']}\nDate: {d_uk(served)}", "n")]],
                     [62 * mm, 112 * mm], header=False, grid=False), Spacer(1, 3 * mm),
             Pf("Notes for guidance", "h3")]
    notes = [
        "This notice proposes a new rent. If you agree with the new rent proposed, do nothing. If you do not agree and you are unable to reach "
        "agreement with your landlord, or do not wish to discuss it with them, you may refer the matter to the First-tier Tribunal (Property "
        "Chamber) prior to the date in paragraph 3.",
        "The notice must give at least two months' notice of the proposed new rent, and the new rent must start at the beginning of a period of the tenancy.",
        "The landlord may not propose a new rent to take effect earlier than 52 weeks after the date on which the rent was last increased "
        "using this procedure, or within the first 52 weeks of the tenancy.",
        "The tribunal will determine the rent at which it considers the property might reasonably be let on the open market under an assured "
        "periodic tenancy. The rent determined cannot be higher than the rent proposed in this notice. Any increase will normally take effect "
        "from the date the tribunal decides.",
        "If you need help or advice about this notice, you should take it immediately to a citizens' advice bureau, a housing advice centre, a "
        "law centre or a solicitor.",
    ]
    for i, n in enumerate(notes):
        form.append(Pf(f"{i + 1}. {n}", "s"))
    return cover + form


def s13_name(rv):
    tn = TNC[rv["tenancy"]]
    a = abbrev(short_addr(tn["property"], tn["unit"]))
    served = dd(rv["served"])
    r = R("s13n", rv["id"]).random()
    if r < 0.35:
        return f"S13 notice - {a}.pdf"
    if r < 0.6:
        return f"Form 4A {a} {served:%d-%m-%y}.pdf"
    if r < 0.8:
        return f"Rent increase {a} {TEN[tn['lead']]['last_name']} from {dd(rv['effective']):%b %Y}.pdf"
    return f"{rv['id']} {a}.pdf"


def s13_pdf(target, rv):
    fn = D.fname(s13_name(rv))
    p = (target.path(ONEDRIVE, "Rent Reviews", "Section 13 notices 2026", fn) if not target.sample
         else target.path(f"OneDrive - Rent Reviews - {fn}"))
    D.build_pdf(p, s13_story(rv), title="Section 13 notice", author=STAFF["cb05"]["name"], creator="Microsoft Word",
                on_page=cb_letterhead(first_only=True), margins=(20, 20, 33, 22))
    return p, fn


# ------------------------------------------------------------------ deposit certificate and prescribed information
def dep_cert_story(dep):
    tn = TNC[dep["tenancy"]]
    p = PROP[tn["property"]]
    l = LL[p["landlord"]]
    Sx = D.styles(9)
    Pd = lambda t, s="n": D.P(t, s, Sx)  # noqa: E731
    prot = dd(dep["protected"])
    story = [Spacer(1, 8 * mm), Pd("Deposit Protection Certificate", "h1"), Pd("Custodial scheme - the deposit is held by SafeHold", "s"),
             Spacer(1, 4 * mm),
             D.table([["Deposit ID", dep["scheme_ref"]], ["Date deposit received by scheme", d_uk(prot)],
                      ["Amount protected", gbp(dep["certificate_amount"])], ["Tenancy start date", d_uk(dd(tn["start"]))],
                      ["Property address", prop_addr(tn["property"], tn["unit"])],
                      ["Lead tenant", tname(tn["lead"], True)], ["Other tenants", ", ".join(tenants_of(tn)[1:]) or "-"],
                      ["Landlord", l["display_name"]], ["Agent", "Calderbrook Lettings & Estates Ltd (member SH-AG-004417)"]],
                     [60 * mm, 110 * mm], header=False, font_size=9, S=Sx),
             Spacer(1, 5 * mm),
             Pd("What this means", "h3"),
             Pd("The deposit is held by SafeHold Deposit Protection in a designated account for the duration of the tenancy. At the end of the "
                "tenancy the landlord (or agent) and the tenant should agree how much of the deposit is to be returned. Either party can then "
                "request repayment online using the Deposit ID above. If you cannot agree, the disputed amount is decided by our free "
                "independent adjudication service.", "j"),
             Pd("Keep this certificate safe. You will need the Deposit ID to request repayment or raise a dispute.", "j"),
             Spacer(1, 10 * mm),
             Pd("SafeHold Deposit Protection (fictional), Unit 7, Harbour Exchange, Bristol BS1 4QA · 0330 088 1460 · An authorised tenancy deposit "
                "scheme under the Housing Act 2004 (fictional for test data).", "xs")]
    return story


def pi_story(dep):
    tn = TNC[dep["tenancy"]]
    p = PROP[tn["property"]]
    l = LL[p["landlord"]]
    prot = dd(dep["protected"])
    Pp = lambda t, s="j": D.P(t, s, SH)  # noqa: E731
    items = [
        ("Scheme administrator", "SafeHold Deposit Protection, Unit 7, Harbour Exchange, Bristol BS1 4QA. Tel 0330 088 1460. Custodial scheme."),
        ("Information on the scheme", "The scheme's leaflet 'What is tenancy deposit protection?' is enclosed with this notice."),
        ("Dispute resolution", "If there is a dispute at the end of the tenancy, the scheme provides free alternative dispute resolution. "
                               "Its procedures are explained in the enclosed leaflet."),
        ("Amount of the deposit", gbp(dep["certificate_amount"])),
        ("Address of the property", prop_addr(tn["property"], tn["unit"])),
        ("Landlord", f"{l['display_name']}, c/o Calderbrook Lettings & Estates Ltd, Calder House, 14 Brookfield Row, Leeds LS1 4PQ, "
                     f"tel {EMP['phone']}, lettings@{EMP['email_domain']}"),
        ("Tenant(s)", "; ".join(tenants_of(tn, True))),
        ("Relevant person (anyone who paid the deposit on the tenant's behalf)", "None"),
        ("Circumstances in which all or part of the deposit may be retained", "Unpaid rent; damage beyond fair wear and tear; missing items; "
         "cleaning to restore the property to its check-in condition; unpaid bills the tenant is liable for, as set out in clause 5 of the tenancy agreement."),
        ("Agreeing deductions", "At the end of the tenancy the agent will send a proposed deduction schedule within 10 days of check-out. "
                                "Repayment is made within 10 days of agreement."),
        ("If the landlord cannot be contacted", "The tenant may apply to the scheme for repayment by statutory declaration."),
        ("Deposit ID", dep["scheme_ref"]),
        ("Date protected", d_uk(prot)),
    ]
    story = [Spacer(1, 2 * mm), Pp("Prescribed Information", "h1"),
             Pp("Housing Act 2004, section 213 - Housing (Tenancy Deposits) (Prescribed Information) Order 2007", "s"), Spacer(1, 3 * mm)]
    story.append(D.table([[k, v] for k, v in items], [58 * mm, 114 * mm], header=False, font_size=8.4, S=SH))
    story += [Spacer(1, 4 * mm),
              Pp("Certification", "h3"),
              Pp("The landlord certifies that the information provided in this notice is accurate to the best of their knowledge and belief, "
                 "and that the tenant has had the opportunity to sign this document to confirm the information is accurate to the best of their "
                 "knowledge and belief.", "j"),
              D.table([[Pp("Signed for the landlord", "n"), D.Signature(f"pi{dep['tenancy']}", w=38 * mm, h_=10 * mm),
                        Pp(f"{STAFF['cb10']['name']}, Client Accounts Administrator\nDate: {d_uk(dd(dep['pi_served']))}", "n")]],
                      [44 * mm, 46 * mm, 82 * mm], header=False, grid=False)]
    return story


def dep_cert_pdf(target, dep):
    fn = D.fname(f"Deposit Certificate {dep['scheme_ref']}.pdf")
    tn = TNC[dep["tenancy"]]

    def on_page(c, doc):
        c.setFillColor(colors.HexColor("#4B2E83"))
        c.rect(0, 272 * mm, 210 * mm, 25 * mm, stroke=0, fill=1)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 16)
        c.drawString(18 * mm, 284 * mm, "SafeHold")
        c.setFont("Helvetica", 8)
        c.drawString(18 * mm, 279 * mm, "Deposit Protection")
        c.setFillColor(colors.HexColor("#4B2E83"))
        c.setFont("Helvetica", 6.5)
        c.drawString(18 * mm, 14 * mm, f"Certificate generated {d_uk(dd(dep['protected']))} · verify at safehold-deposits.example (test data)")
    p = target.path(ONEDRIVE, "Deposit Protection", "2026", fn) if not target.sample else target.path(f"OneDrive - Deposit Protection - {fn}")
    D.build_pdf(p, dep_cert_story(dep), title=f"Deposit {dep['scheme_ref']}", author="SafeHold Deposit Protection", creator="SafeHold",
                on_page=on_page, margins=(20, 20, 30, 20))
    return p, fn


def pi_pdf(target, dep):
    tn = TNC[dep["tenancy"]]
    fn = D.fname(f"Prescribed Information - {abbrev(short_addr(tn['property'], tn['unit']))}.pdf")
    p = target.path(ONEDRIVE, "Deposit Protection", "2026", fn) if not target.sample else target.path(f"OneDrive - Deposit Protection - {fn}")
    D.build_pdf(p, pi_story(dep), title="Prescribed information", author="Calderbrook Lettings & Estates Ltd", creator="Microsoft Word",
                on_page=cb_letterhead(ref=f"{tn['id']}"), margins=(20, 20, 33, 22))
    return p, fn


# ------------------------------------------------------------------ landlord Terms of Business
def tob_story(code):
    l = LL[code]
    rate = Decimal(l["commission_rate"]) * 100
    if code == "L002":
        rate = Decimal("14")
    fm = l["service"] == "Fully managed"
    since = dd(l["since"])
    props = PROPS_BY_LL[code]
    st = [P("Landlord Terms of Business", "h1"), P(f"{'Fully Managed' if fm else 'Rent Collection'} Service", "h2"),
          D.table([["Landlord", l["display_name"]], ["Correspondence address", l["address"]], ["Email", l["email"]],
                   ["Property / properties", "\n".join(prop_addr(p) for p in sorted(props)[:12]) + (f"\n(and {len(props) - 12} further properties, schedule attached)" if len(props) > 12 else "")],
                   ["Management fee", f"{rate:.0f}% of rent received plus VAT ({rate * Decimal('1.2'):.1f}% inc. VAT)"],
                   ["Letting fee", "60% of the first month's rent plus VAT, minimum £495 plus VAT, per new tenancy"],
                   ["Deposit registration", "£30 plus VAT per tenancy"], ["Rent review (Section 13 notice)", "£50 plus VAT per notice"],
                   ["Repair authority", "Up to £300 plus VAT per job without prior approval (emergencies excepted)" if fm else "Not applicable"],
                   ["Statements", "Monthly, on the first working day of the month, with payment by Faster Payment the same day"],
                   ["Float", f"{gbp(l['reserve'])} retained on account" if Decimal(l["reserve"]) else "None"]],
                  [52 * mm, 122 * mm], header=False, font_size=8.6, S=S), Spacer(1, 3 * mm)]
    st += clause(1, "Appointment", ["You appoint Calderbrook Lettings & Estates Ltd (\"we\", \"us\") as your agent to let and "
                                    + ("manage" if fm else "collect the rent for") + " the property on these terms, which start on the date you sign below and continue "
                                    "until ended by either party giving two months' written notice.",
                                    "You confirm you are the sole or joint owner of the property, that you have any consent needed from a mortgage lender, "
                                    "freeholder or insurer to let it, and that the property may lawfully be let."])
    st += clause(2, "Our services", ["Marketing, viewings, referencing and right to rent checks; preparation of the written statement of terms; "
                                     "check-in inventory (at your cost); protecting the deposit with SafeHold and serving the prescribed information.",
                                     "Collecting rent into our client account and paying it to you monthly with a statement, less our fees and any costs paid on your behalf.",
                                     ("Arranging repairs and maintenance through our approved contractors, routine inspections twice a year, and "
                                      "arranging the annual gas safety check, five-yearly EICR and EPC renewals." if fm else
                                      "You are responsible for repairs. We will remind you of gas safety, EICR and EPC renewals and may arrange them at your cost if you do not."),
                                     "Serving rent review notices under section 13 of the Housing Act 1988 on your instructions."])
    st += clause(3, "Client money", ["All rent and deposits are held in a designated client account with Aire Valley Bank plc, separate from our own money. "
                                     "We are members of a client money protection scheme (" + EMP["cmp_scheme"] + ") and of " + EMP["redress"] + ".",
                                     "Interest is not paid on client money.",
                                     "If your account has insufficient funds to pay for works or certificates, you agree to transfer the shortfall within 7 days."])
    st += clause(4, "Your obligations", ["To keep the property insured and in repair as required by law and to provide gas, electrical and "
                                         "energy certificates as required; to tell us immediately of any change in ownership or address; to pay our fees.",
                                         "Non-resident landlords must give us HMRC approval to receive rent without deduction; otherwise we must deduct basic rate tax."])
    st += clause(5, "Termination and fees", ["If you end this agreement while a tenant we introduced remains in occupation, no further letting fee is "
                                             "due but we may charge a handover fee of £150 plus VAT for transferring the deposit and records.",
                                             "These terms are governed by English law. Complaints: please write to our Managing Director; if unresolved you may refer "
                                             "the matter to " + EMP["redress"] + "."])
    st += [Spacer(1, 4 * mm), D.table([[P("Signed by the landlord", "n"), D.Signature(f"tob{code}", w=40 * mm, h_=11 * mm), P(f"Date: {d_uk(since)}", "n")],
                                      [P("Signed for Calderbrook", "n"), D.Signature(f"tobcb{code}", w=40 * mm, h_=11 * mm),
                                       P(f"Emma Walsh, Lettings Director\nDate: {d_uk(since)}", "n")]], [50 * mm, 52 * mm, 72 * mm], header=False, grid=False)]
    return st


def tob_pdf(target, code, scan=False):
    l = LL[code]
    name = l["display_name"].replace("Mr & Mrs ", "").replace("Mr ", "").replace("Mrs ", "").replace("Ms ", "").replace("Miss ", "").replace("Dr ", "")
    fn = D.fname(f"ToB - {name} ({dd(l['since']).year}) signed.pdf")
    p = (target.path(ONEDRIVE, "Landlords", "Terms of Business", fn) if not target.sample
         else target.path(f"OneDrive - Landlords - Terms of Business - {fn}"))
    story = tob_story(code)
    if scan:
        D.scan_story(p, story, seed=f"tob{code}", when=dd(l["since"]), on_page=cb_letterhead(), margins=(20, 20, 33, 22))
    else:
        D.build_pdf(p, story, title="Terms of Business", author="Calderbrook Lettings & Estates Ltd", creator="Microsoft Word",
                    on_page=cb_letterhead(), margins=(20, 20, 33, 22), page_numbers="Page {p}")
    return p, fn


def side_letter_pdf(target):
    """Kestrel's 2023 side letter: 10% + VAT."""
    l = LL["L001"]
    st = [Spacer(1, 4 * mm), P(f"{l['display_name']}\nFAO {l['contact_name']}\n{l['address'].replace(', ', chr(10))}", "n", SH), Spacer(1, 4 * mm),
          P("14 March 2023", "n", SH), Spacer(1, 3 * mm), P("Calder Mill Apartments and associated properties - management fee", "h3", SH),
          P(f"Dear {l['contact_name'].split()[0]},", "n", SH),
          P("Further to our meeting, this letter varies our Terms of Business dated 6 February 2015 for all properties we manage for Kestrel "
            "Residential Ltd. With effect from 1 April 2023 our management fee will be 10% of rent received plus VAT, in place of 12% plus VAT, "
            "in recognition of the size of the portfolio. All other terms are unchanged.", "j", SH),
          P("Please sign and return a copy of this letter to confirm your agreement.", "j", SH), Spacer(1, 3 * mm),
          P("Yours sincerely,", "n", SH), D.Signature("side1"), P("Richard Hale\nManaging Director", "n", SH), Spacer(1, 6 * mm),
          P("Agreed on behalf of Kestrel Residential Ltd:", "n", SH), D.Signature("side2"), P(f"{l['contact_name']}, Director  ·  16/03/2023", "n", SH)]
    fn = "Kestrel side letter fee 10pc Mar 2023 (countersigned).pdf"
    p = (target.path(ONEDRIVE, "Landlords", "Terms of Business", fn) if not target.sample
         else target.path(f"OneDrive - Landlords - Terms of Business - {fn}"))
    D.scan_story(p, st, seed="side", when=dt.date(2023, 3, 16), on_page=cb_letterhead(), margins=(20, 20, 33, 22))
    return p, fn


# ------------------------------------------------------------------ run
def in_period(d):
    return d and P_START <= d <= P_END


def run(target, log):
    n = 0
    for tid in sorted(TNC):
        tn = TNC[tid]
        if in_period(dd(tn["start"])):
            p, fn = agreement_pdf(target, tn)
            log("agreement", tid, p)
            n += 1
    for rv in RR:
        if in_period(dd(rv["served"])):
            p, fn = s13_pdf(target, rv)
            log("s13", rv["id"], p)
            n += 1
    for tid, dep in sorted(DEPO.items()):
        if not in_period(dd(dep["received"])):
            continue
        if dep["protected"] and dd(dep["protected"]) <= P_END:
            p, fn = dep_cert_pdf(target, dep)
            log("deposit_certificate", tid, p)
            n += 1
            if dep["pi_served"] and dd(dep["pi_served"]) <= P_END:
                p, fn = pi_pdf(target, dep)
                log("prescribed_information", tid, p)
                n += 1
    # Terms of Business: landlords who joined in the period or matter for the story
    for code in sorted(LL):
        l = LL[code]
        if not PROPS_BY_LL[code]:
            continue
        if code in ("L002", "L004", "L005", "L007") or dd(l["since"]) >= dt.date(2025, 6, 1):
            p, fn = tob_pdf(target, code, scan=R("tobscan", code).random() < 0.4)
            log("terms_of_business", code, p)
            n += 1
    p, fn = side_letter_pdf(target)
    log("side_letter", "L001", p)
    return n + 1


def samples(target):
    from .base import TRAPS
    tn = sorted([t for t in TNC.values() if in_period(dd(t["start"])) and PROP[t["property"]]["hmo"] != "true"], key=lambda t: t["id"])[3]
    agreement_pdf(target, tn)
    rv = next(r for r in RR if r["id"] == "S13-0010")
    s13_pdf(target, rv)
    dep = sorted([d for d in DEPO.values() if in_period(dd(d["received"])) and d["pi_served"]], key=lambda d: d["tenancy"])[5]
    dep_cert_pdf(target, dep)
    pi_pdf(target, dep)
    tob_pdf(target, "L002")
    side_letter_pdf(target)
