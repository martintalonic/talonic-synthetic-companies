"""Calderbrook (08): the four Outlook shared mailboxes (lettings@, propertymanagement@, accounts@, sales@).

Attachments are the same bytes as the files in OneDrive (tenancy agreements, Section 13 notices, deposit certificates,
certificates, quotes, contractor invoices) or documents that exist only in the mail (sales fee invoices, the bonus
spreadsheet). The truth table correos.csv lists every message."""
import datetime as dt
import os
import tempfile
from collections import defaultdict
from decimal import Decimal

from reportlab.lib.units import mm
from reportlab.platypus import Spacer

from . import compliance, contractors, fixflo, tenancy
from .base import (CERTS, CINV, CON, D, DEPO, DOM, EMP, ISS, LL, P_END, P_START, PROP, R, RR, SALES, STAFF, STMT, TEN, TNC,
                   TRAPS, UNIT, WO, XINV, abbrev, cb_letterhead, d_long, d_uk, dd, dec, gbp, prop_addr, short_addr, tname, tz_london)
from .mail import Export, Party, Thread

DOCREG = {}   # (kind, key) -> path, filled by the runner while OneDrive is generated


def att(kind, key, builder):
    """(filename, bytes) of a document: the OneDrive copy if it exists, else built in a temp dir (samples)."""
    p = DOCREG.get((kind, key))
    if p and os.path.exists(p):
        with open(p, "rb") as f:
            return os.path.basename(p), f.read()
    from .base import Target
    with tempfile.TemporaryDirectory() as td:
        t = Target(td, sample=True)
        p, fn = builder(t)
        with open(p, "rb") as f:
            return fn, f.read()


LET = f"lettings@{DOM}"
PMB = f"propertymanagement@{DOM}"
ACC = f"accounts@{DOM}"
SAL = f"sales@{DOM}"
BOXN = {LET: "Calderbrook Lettings", PMB: "Calderbrook Property Management", ACC: "Calderbrook Accounts", SAL: "Calderbrook Sales"}


def shared(box, sid):
    return Party(BOXN[box], box, "outlook", D_sig(sid, box))


def D_sig(sid, box=None):
    s = STAFF[sid]
    lines = ["Kind regards,", "", s["name"], s["title"], "Calderbrook Lettings & Estates", f"T: {EMP['phone']}"]
    if box:
        lines.append(f"E: {box}")
    lines.append(EMP["web"])
    lines += ["", "Calderbrook Lettings & Estates Ltd. Registered in England and Wales No. 06847215. Client money protection: "
              f"{EMP['cmp_scheme']}. Please beware of email fraud: we will never change our bank details by email."]
    return "\n".join(lines)


def person_staff(sid):
    s = STAFF[sid]
    return Party(s["name"], s["email"], "outlook", D_sig(sid))


def style_for(email):
    if email.endswith("gmail.com"):
        return "gmail" if R("sty", email).random() < 0.7 else "iphone"
    if email.endswith(("icloud.com",)):
        return "iphone"
    return "outlook"


def tenant_p(tid):
    t = TEN[tid]
    return Party(f"{t['first_name']} {t['last_name']}", t["email"], style_for(t["email"]), None)


def landlord_p(code):
    l = LL[code]
    nm = l["contact_name"] if l["kind"] == "company" else l["salutation"].split(" and ")[0] + " " + l["display_name"].split()[-1]
    sig = f"{l['contact_name']}\n{l['display_name']}" if l["kind"] == "company" else None
    return Party(nm, l["email"], style_for(l["email"]) if l["kind"] != "company" else "outlook", sig)


def contractor_p(code, who="accounts"):
    c = CON[code]
    nm = c["contact"] if who != "certs" else f"{c['name'].split(' Ltd')[0]} Certificates"
    return Party(nm, f"{who}@{c['domain']}", "outlook", f"{c['contact']}\n{c['name']}\n{c['phone']}")


def when(d, key, lo=9, hi=17):
    r = R("when", key)
    if isinstance(d, str):
        d = dd(d)
    return tz_london(d, f"{r.randint(lo, hi - 1):02d}:{r.randint(0, 59):02d}")


def wd(d):
    """Move a weekend date to Monday (for staff emails)."""
    while d.weekday() >= 5:
        d += dt.timedelta(days=1)
    return d


def pm_of(pid):
    return "cb05" if PROP[pid]["portfolio"] == "North Leeds" else "cb06"


def first_names(tn):
    names = [TEN[t]["first_name"] for t in tn["tenant_ids"]]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def in_p(d):
    return d and P_START <= d <= P_END


# ------------------------------------------------------------------ lettings
def move_in(tn):
    start = dd(tn["start"])
    neg = tn["negotiator"]
    sent = wd(start - dt.timedelta(days=R("mi", tn["id"]).randint(2, 5)))
    a = short_addr(tn["property"], tn["unit"])
    rent = dec(tn["agreement_rent"])
    th = Thread(f"MI-{tn['id']}", f"Your new home at {a} - signed tenancy agreement and move-in details", "move_in", tn["id"])
    fn_b = att("agreement", tn["id"], lambda t: tenancy.agreement_pdf(t, tn))
    body = (f"Dear {first_names(tn)},\n\nCongratulations - your tenancy at {prop_addr(tn['property'], tn['unit'])} is all signed. A copy of the "
            f"fully signed written statement of terms is attached for your records.\n\n"
            f"Move-in day: {d_long(start)}. Keys can be collected from our office at Calder House, 14 Brookfield Row from 10am. Please bring photo ID.\n\n"
            f"Rent: {gbp(rent)} per month, due on the {start.day if start.day <= 28 else 28}{'st' if start.day in (1, 21) else 'th'} of each month. Please set up a standing order to:\n"
            f"Account name: {EMP['client_account']['name']}\nSort code: {EMP['client_account']['sort_code']}\nAccount number: {EMP['client_account']['account']}\n"
            f"Reference: {tn['id']}\n\n"
            "Your deposit will be registered with SafeHold Deposit Protection and you will receive the certificate and prescribed information "
            "from our accounts team within 30 days.\n\n"
            "Please take meter readings on the day you move in and register with the utility suppliers and Leeds City Council for council tax. "
            "Repairs should be reported through Fixflo (link on our website) - for emergencies call the office.\n\n"
            "We also attach the government's How to Rent guide and the gas safety record, EICR and EPC for the property were sent with your offer pack.\n\nAny questions, just reply to this email.")
    th.add(shared(LET, neg), [tenant_p(t) for t in tn["tenant_ids"]], when(sent, ("mi", tn["id"])), body, att=[fn_b])
    if R("mir", tn["id"]).random() < 0.12:
        t0 = tn["lead"]
        th.add(tenant_p(t0), [Party(BOXN[LET], LET)], when(sent + dt.timedelta(days=1), ("mir", tn["id"]), 18, 22),
               R("mirt", tn["id"]).choice(["Thanks, see you Saturday!", "Brilliant, thank you. Standing order set up.",
                                           "Thanks James, is there parking near the office for key collection?",
                                           "Thank you. Can I confirm the bins go out on a Tuesday?"]))
    return th


def tenant_notice(tn):
    nd = dd(tn["notice_given"])
    end = dd(tn["end"])
    a = short_addr(tn["property"], tn["unit"])
    t0 = tn["lead"]
    neg = tn["negotiator"]
    th = Thread(f"TN-{tn['id']}", f"Notice to end tenancy - {a}", "tenant_notice", tn["id"])
    r = R("tn", tn["id"])
    reason = r.choice(["We've bought our first house", "I'm relocating to Manchester for work", "We need a bigger place now the baby has arrived",
                       "I'm moving back in with my parents for a while", "We are moving closer to the kids' school", "My contract in Leeds is ending"])
    th.add(tenant_p(t0), [Party(BOXN[LET], LET)], when(nd, ("tn", tn["id"]), 8, 22),
           f"Hi,\n\nPlease accept this email as {'our' if len(tn['tenant_ids']) > 1 else 'my'} two months' notice to end the tenancy at {prop_addr(tn['property'], tn['unit'])}. "
           f"{reason}.\n\nPlease let me know the date the tenancy will end and what we need to do for the check-out.\n\nThanks,\n{TEN[t0]['first_name']}")
    th.add(shared(LET, neg), [tenant_p(t0)], when(wd(nd + dt.timedelta(days=1)), ("tnr", tn["id"])),
           f"Dear {TEN[t0]['first_name']},\n\nThank you for your notice, received on {d_uk(nd)}. As your tenancy is periodic, the notice must end on the "
           f"last day of a rent period, so your tenancy will end on {d_long(end)}.\n\nWe will be in touch to book the check-out with our inventory clerk. "
           "Please continue to pay rent until the end date, and arrange access for viewings with 24 hours' notice. Your deposit will be returned "
           "through SafeHold once the check-out is complete and any deductions are agreed.")
    return th


def s13_mail(rv):
    tn = TNC[rv["tenancy"]]
    served = dd(rv["served"])
    pm = pm_of(tn["property"])
    a = short_addr(tn["property"], tn["unit"])
    fn_b = att("s13", rv["id"], lambda t: tenancy.s13_pdf(t, rv))
    th = Thread(f"S13-{rv['id']}", f"Notice of proposed new rent - {a}", "rent_review_notice", rv["id"],
                fact=rv["id"] if rv["id"] in [TRAPS[k]["what"].split()[0] for k in ("R1", "R2", "R3", "R4")] else "")
    th.add(shared(PMB, pm), [tenant_p(t) for t in tn["tenant_ids"]], when(served, ("s13", rv["id"])),
           f"Dear {first_names(tn)},\n\nPlease find attached a notice under section 13 of the Housing Act 1988 (Form 4A), served on behalf of your "
           f"landlord, proposing a new rent of {gbp(rv['new_rent'])} per month from {d_long(dd(rv['effective']))}. A covering letter explaining the "
           "notice and your options is included.\n\nPlease confirm receipt by replying to this email.", att=[fn_b])
    if TRAPS["R4"]["what"].startswith(rv["id"]):
        l = PROP[tn["property"]]["landlord"]
        agreed = dec(rv["tenant_pays"])
        t0 = tn["lead"]
        th.fact = "R4"
        th.add(tenant_p(t0), [Party(BOXN[PMB], PMB)], when(served + dt.timedelta(days=3), ("s13o", rv["id"]), 19, 23),
               f"Hello,\n\nWe've received the rent notice. An increase to {gbp(rv['new_rent'])} is a lot for us - similar houses on our street are advertised at "
               f"around {gbp(agreed - 15)} and the bathroom extractor still hasn't been fixed. We would be willing to pay {gbp(agreed)} from the same date. "
               "If that isn't acceptable we will apply to the tribunal.\n\nRegards,\n" + TEN[t0]["first_name"])
        th.add(shared(PMB, pm), [landlord_p(l)], when(wd(served + dt.timedelta(days=4)), ("s13f", rv["id"])),
               f"Hi {LL[l]['salutation'].split(' and ')[0]},\n\nPlease see below. Your tenants have come back on the proposed rent and offered {gbp(agreed)}. "
               "They have been good tenants and a tribunal application would take a few months. My recommendation would be to accept. Let me know how you'd like to proceed.",
               kind="fwd")
        th.add(landlord_p(l), [shared(PMB, pm)], when(served + dt.timedelta(days=5), ("s13l", rv["id"]), 18, 22),
               f"Hi,\n\nFine, let's accept {gbp(agreed)} from {d_uk(dd(rv['effective']))}. Not worth the hassle.\n\nThanks")
        th.add(shared(PMB, pm), [tenant_p(t0)], when(wd(served + dt.timedelta(days=6)), ("s13c", rv["id"])),
               f"Dear {TEN[t0]['first_name']},\n\nI'm pleased to confirm your landlord has agreed a rent of {gbp(agreed)} per month from "
               f"{d_long(dd(rv['effective']))}, instead of the amount in the notice. Please amend your standing order accordingly. I have also chased the extractor fan.",
               quote=False, subject=f"RE: Notice of proposed new rent - {a}")
    return th


def rent_review_proposal(rv):
    tn = TNC[rv["tenancy"]]
    l = PROP[tn["property"]]["landlord"]
    pm = pm_of(tn["property"])
    a = short_addr(tn["property"], tn["unit"])
    ap = dd(rv["landlord_approved"])
    th = Thread(f"RRP-{rv['id']}", f"Rent review - {a}", "rent_review_proposal", rv["id"])
    th.add(shared(PMB, pm), [landlord_p(l)], when(wd(ap - dt.timedelta(days=3)), ("rrp", rv["id"])),
           f"Dear {LL[l]['salutation'].split(' and ')[0]},\n\nThe rent at {a} has been {gbp(rv['old_rent'])} per month since "
           f"{d_uk(dd(rv['previous_increase']) if rv['previous_increase'] else dd(tn['start']))}. Comparable {UNIT[tn['unit']]['bedrooms']}-bed properties in "
           f"{PROP[tn['property']]['district'] or 'the area'} are now letting at {gbp(dec(rv['new_rent']) + 25)} to {gbp(dec(rv['new_rent']) + 75)}.\n\n"
           f"I'd recommend proposing {gbp(rv['new_rent'])} per month, which keeps the tenants below market and reduces the risk of a tribunal challenge. "
           "Under the new rules we serve a Section 13 notice (Form 4A) with at least two months' notice; our fee is £50 + VAT.\n\nShall we go ahead?")
    th.add(landlord_p(l), [shared(PMB, pm)], when(ap, ("rrpa", rv["id"]), 8, 21),
           R("rrpt", rv["id"]).choice([f"Yes please go ahead with {gbp(rv['new_rent'])}.", "Agreed, thanks.",
                                       f"OK with {gbp(rv['new_rent'])}. Please make sure it's done properly with the new form.",
                                       "Happy with that, thank you for keeping an eye on it."]))
    return th


# ------------------------------------------------------------------ accounts
def deposit_mail(dep):
    tn = TNC[dep["tenancy"]]
    prot = dd(dep["protected"])
    a = short_addr(tn["property"], tn["unit"])
    files = [att("deposit_certificate", dep["tenancy"], lambda t: tenancy.dep_cert_pdf(t, dep))]
    pi = bool(dep["pi_served"])
    if pi:
        files.append(att("prescribed_information", dep["tenancy"], lambda t: tenancy.pi_pdf(t, dep)))
    th = Thread(f"DEP-{dep['tenancy']}", f"Deposit protection - {a}", "deposit", dep["tenancy"], fact=dep["trap"][:2] if dep["trap"] else "")
    body = (f"Dear {first_names(tn)},\n\nYour deposit of {gbp(dep['certificate_amount'])} has been protected with SafeHold Deposit Protection "
            f"(custodial scheme). Your Deposit ID is {dep['scheme_ref']}.\n\nPlease find attached your deposit protection certificate"
            + (" and the prescribed information required by the Housing Act 2004. Please read it carefully and keep it safe." if pi else ".")
            + "\n\nAt the end of your tenancy you can request repayment online using the Deposit ID.")
    th.add(shared(ACC, "cb10"), [tenant_p(t) for t in tn["tenant_ids"]], when(wd(prot), ("dep", dep["tenancy"])), body, att=files)
    return th


def contractor_monthly(inv):
    c = CON[inv["contractor"]]
    d = dd(inv["date"])
    f = att("contractor_invoice", inv["id"], lambda t: contractors.inv_pdf(t, inv))
    th = Thread(f"CI-{inv['id']}", f"Invoice {inv['number']} - {d:%B %Y} - Calderbrook", "contractor_invoice", inv["id"])
    th.add(contractor_p(inv["contractor"]), [Party(BOXN[ACC], ACC)], when(wd(dd(inv["received"])), ("ci", inv["id"])),
           f"Hello,\n\nPlease find attached our invoice {inv['number']} for works completed in {d:%B %Y} ({len(contractors.CINVL[inv['id']])} jobs), "
           f"total {gbp(inv['gross'])}. The schedule of jobs with your Fixflo references is on the invoice.\n\nPayment within 14 days please.\n\nMany thanks", att=[f])
    return th


def contractor_job_invoice(inv):
    c = CON[inv["contractor"]]
    f = att("contractor_invoice", inv["id"], lambda t: contractors.inv_pdf(t, inv))
    l = contractors.CINVL[inv["id"]][0]
    th = Thread(f"CI-{inv['id']}", f"Invoice {inv['number']}", "contractor_invoice", inv["id"])
    th.add(contractor_p(inv["contractor"]), [Party(BOXN[ACC], ACC)], when(dd(inv["received"]), ("ci", inv["id"]), 7, 20),
           R("cjt", inv["id"]).choice([f"Hi, invoice attached for {abbrev(short_addr(l['property']))}, job {l['wo']}. Cheers",
                                       f"Please see attached invoice {inv['number']}. Thanks",
                                       f"Invoice for the job at {short_addr(l['property'])} attached. Bank details on the invoice."]),
           att=[f], sig=c["code"] not in ("C04", "C08"))
    return th


def arrears_mail(tn, d, owed, months_txt, reply=None):
    a = short_addr(tn["property"], tn["unit"])
    th = Thread(f"ARR-{tn['id']}-{d:%Y%m}", f"Rent arrears - {a} - {tn['id']}", "arrears", tn["id"])
    th.add(shared(ACC, "cb10"), [tenant_p(t) for t in tn["tenant_ids"]], when(wd(d), ("arr", tn["id"], d)),
           f"Dear {first_names(tn)},\n\nOur records show rent arrears of {gbp(owed)} on your account ({months_txt}). Please pay this amount to the "
           f"client account (sort code {EMP['client_account']['sort_code']}, account {EMP['client_account']['account']}, reference {tn['id']}) within "
           "7 days, or contact me to agree a repayment plan.\n\nIf you are having difficulty paying, Leeds City Council and Shelter can offer free advice.")
    if reply:
        th.add(tenant_p(tn["lead"]), [Party(BOXN[ACC], ACC)], when(d + dt.timedelta(days=2), ("arrr", tn["id"], d), 19, 23), reply)
    return th


# ------------------------------------------------------------------ property management
def quote_approval(w):
    i = ISS[w["issue"]]
    pid = w["property"]
    l = PROP[pid]["landlord"]
    pm = pm_of(pid)
    a = short_addr(pid, i["unit"] if PROP[pid]["units"] != "1" else None)
    f = att("quote", w["id"], lambda t: _quote(t, w))
    th = Thread(f"QA-{w['id']}", f"Approval needed: {w['title']} - {a}", "quote_approval", w["id"])
    con = CON[w["contractor"]]
    th.add(shared(PMB, pm), [landlord_p(l)], when(wd(dd(w["created"]) + dt.timedelta(days=1)), ("qa", w["id"])),
           f"Dear {LL[l]['salutation'].split(' and ')[0]},\n\nFollowing the tenant's report ({i['title'].lower()}) we asked {con['name']} to inspect. "
           f"Their quote for {w['title'].lower()} is {gbp(w['quote'])} + VAT" + (" (they are not VAT registered)" if con["vat_registered"] != "true" else "") +
           " and is attached. As this is above our £300 + VAT authority, we need your approval to proceed.\n\nPlease reply to confirm you are happy for us to instruct the works.",
           att=[f])
    if w["landlord_approval"]:
        th.add(landlord_p(l), [shared(PMB, pm)], when(dd(w["landlord_approval"]), ("qaa", w["id"]), 8, 21),
               R("qat", w["id"]).choice(["Yes, please go ahead.", "Approved - thanks for sorting.", f"OK, approved at {gbp(w['quote'])} + VAT.",
                                         "Go ahead. Please make sure they tidy up afterwards.", "Fine, please proceed."]))
    elif "E1" in w["note"]:
        th.fact = "E1"
        th.add(landlord_p(l), [shared(PMB, pm)], when(dd(w["created"]) + dt.timedelta(days=4), ("qaa", w["id"]), 8, 21),
               "That seems a lot for a few switches. Can you get a second quote please? I'll also ask a friend who is an electrician.")
    elif "G5" in w["note"]:
        th.fact = "G5"
    return th


def _quote(t, w):
    p = fixflo.quote_pdf(t, w)
    return p, os.path.basename(p)


def cert_batches():
    """Contractors send certificates by email: Aire Heating weekly, Brightwire monthly, the others one by one."""
    out = []
    gas = [c for c in CERTS if c["in_period"] == "true"]
    groups = defaultdict(list)
    for c in gas:
        d = dd(c["issued"])
        if c["contractor"] in ("C01", "C06") and c["type"] == "Gas Safety Record":
            fri = d + dt.timedelta(days=(4 - d.weekday()) % 7)
            groups[(c["contractor"], fri)].append(c)
        elif c["contractor"] == "C03":
            groups[("C03", dt.date(d.year, d.month, 28))].append(c)
        elif c["contractor"] == "C13":
            groups[("C13", dt.date(d.year, d.month, 27))].append(c)
        else:
            groups[(c["contractor"], d + dt.timedelta(days=1), c["id"])].append(c)
    for key, cs in sorted(groups.items(), key=lambda x: (x[0][1], x[0][0])):
        con, d = key[0], key[1]
        if d > P_END:
            d = P_END
        files = []
        for c in cs:
            if c["type"] == "Gas Safety Record":
                files.append(att("cp12", c["id"], lambda t, c=c: compliance.cp12_pdf(t, c)))
            elif c["type"] == "EICR":
                files.append(att("eicr", c["id"], lambda t, c=c: compliance.eicr_pdf(t, c)))
            else:
                files.append(att("epc", c["id"], lambda t, c=c: compliance.epc_pdf(t, c)))
        kind = cs[0]["type"]
        if con == "C06":
            subj = f"Westgate Heating - LGSRs completed w/e {d_uk(d)}"
            body = ("Hi Rachel,\n\nLandlord gas safety records attached for this week:\n\n" +
                    "\n".join(f"{short_addr(c['property'])} ({PROP[c['property']]['postcode']}) - {d_uk(dd(c['issued']))}" for c in cs) +
                    "\n\nAll appliances safe to use.\n\nThanks")
        elif con == "C01":
            subj = f"Gas safety records w/e {d_uk(d)} - Calderbrook ({len(cs)})"
            body = (f"Good afternoon,\n\nPlease find attached {len(cs)} landlord gas safety record(s) completed this week:\n\n" +
                    "\n".join(f"- {short_addr(c['property'])}, {PROP[c['property']]['postcode']} - {d_uk(dd(c['issued']))} - {c['result']}" for c in cs) +
                    "\n\nTenant copies were left on site. Any defects are noted on the records." +
                    "".join(f"\n\nNB {short_addr(c['property'])}: the gas fire in the living room failed the spillage test and is AT RISK. Turned off and "
                            "labelled with the tenant's consent, warning notice left. We will put a quote on Fixflo to remove or repair it."
                            for c in cs if c["result"].startswith("Pass with")) + "\n\nRegards,\nCertificates Team")
        elif con == "C03":
            subj = f"EICRs completed {d:%B %Y} - Brightwire"
            body = ("Hi Rachel,\n\nAttached are the EICRs completed this month:\n\n" + "\n".join(
                f"- {short_addr(c['property'], c['unit'] or None)} - {c['result']} - next due {d_uk(dd(c['expiry']))}" for c in cs) + "\n\nThanks")
        elif con == "C13":
            subj = f"EPCs lodged - {d:%B %Y}"
            body = "Hi,\n\nThe following EPCs have been lodged on the register this month:\n\n" + "\n".join(
                f"- {short_addr(c['property'], c['unit'] or None)}: {c['rating']} ({c['score']})" for c in cs) + "\n\nCertificates attached.\n\nThanks"
        else:
            c = cs[0]
            subj = {"Gas Safety Record": f"Gas Safety Record - {short_addr(c['property'])}", "EICR": f"EICR - {short_addr(c['property'], c['unit'] or None)}",
                    "EPC": f"EPC {short_addr(c['property'])}"}[kind]
            body = R("cb1", c["id"]).choice([f"Hi, please find attached the {kind.lower()} for {short_addr(c['property'])}. All passed.",
                                              f"Certificate attached for {short_addr(c['property'])}, done today.",
                                              f"Attached {kind} for {prop_addr(c['property'])}. Thanks"])
            if c["result"].startswith("Pass with"):
                body = (f"Hi Rachel,\n\nGas safety record for {short_addr(c['property'])} attached. The gas fire in the living room failed the spillage test and is "
                        "AT RISK - I've turned it off and labelled it with the tenant's permission and left a warning notice. Quote to follow for removal "
                        "or repair through Fixflo.\n\nBoiler and hob are fine.")
            if c["result"] == "Unsatisfactory":
                body = (f"Hi Rachel,\n\nEICR for {short_addr(c['property'])} attached - UNSATISFACTORY. Two C2 items (no RCD protection on the socket circuits and a "
                        "damaged kitchen socket). Remedials need doing within 28 days. I'll put a quote on Fixflo.\n\nThanks")
        sender = contractor_p(con, "certs" if con == "C01" else "accounts")
        th = Thread(f"CERT-{con}-{d}-{cs[0]['id']}", subj, "certificates", "|".join(c["id"] for c in cs))
        th.add(sender, [Party(BOXN[PMB], PMB)], when(d, ("cert", con, d, cs[0]["id"]), 12, 18), body, cc=[person_staff("cb08")], att=files,
               sig=con != "C01")
        out.append(th)
    return out


def gas_trap_threads():
    from .base import cert_current
    out = []
    res = __import__("json").load(open(os.path.join(__import__("d08.base", fromlist=["V"]).V, "_resumen.json")))
    exp = {x["property"]: x for x in res["gas_expired_at_2026_12_07"]}
    for code in ("G1", "G2"):
        line = TRAPS[code]["what"]
        pid = next(p for p in exp if exp[p]["address"].split(",")[0] in line)
        c0 = cert_current(pid, "Gas Safety Record")[-1]
        e = dd(c0["expiry"])
        tn = next(t for t in TNC.values() if t["property"] == pid and dd(t["start"]) <= e and (not t["end"] or dd(t["end"]) >= e))
        t0 = tn["lead"]
        a = short_addr(pid)
        rach = shared(PMB, "cb08")
        if code == "G1":
            th = Thread(f"G1-{pid}", f"Annual gas safety check - {a}", "gas_access", pid, fact="G1")
            d1 = wd(e - dt.timedelta(days=24))
            th.add(rach, [tenant_p(t0)], when(d1, ("g1a", pid)),
                   f"Dear {TEN[t0]['first_name']},\n\nThe annual gas safety check at {a} is due. Aire Heating & Gas Services will attend on "
                   f"{d_long(wd(d1 + dt.timedelta(days=7)))} between 8am and 12pm. The check is a legal requirement and takes about 30 minutes. "
                   "If this time is not convenient please reply with an alternative.")
            th.add(tenant_p(t0), [rach], when(d1 + dt.timedelta(days=2), ("g1b", pid), 20, 23),
                   "Hi, that doesn't work, I'm on nights all week and I'm not having someone in while I'm asleep. Can it wait until next month?")
            d2 = wd(d1 + dt.timedelta(days=9))
            th.add(rach, [tenant_p(t0)], when(d2, ("g1c", pid)),
                   f"Dear {TEN[t0]['first_name']},\n\nUnfortunately the check cannot wait: the current record expires on {d_uk(e)}. We can offer "
                   f"{d_long(wd(d2 + dt.timedelta(days=5)))} 1pm-5pm, or a Saturday morning. Under your tenancy agreement you must allow access for the "
                   "gas safety check with 24 hours' notice. Please confirm.")
            th.add(tenant_p(t0), [rach], when(d2 + dt.timedelta(days=3), ("g1d", pid), 21, 23),
                   "I've told you I'm not available. I'll let you know when suits me.")
            out.append(th)
        else:
            th = Thread(f"G2-{pid}", f"Cancelled appointment - gas safety check {a}", "gas_cancel", pid, fact="G2")
            d1 = wd(e - dt.timedelta(days=6))
            th.add(contractor_p("C01", "certs"), [Party(BOXN[PMB], PMB)], when(d1, ("g2a", pid), 7, 9),
                   f"Morning,\n\nApologies - our engineer is off sick today so we've had to cancel the gas safety check at {a} booked for this morning. "
                   "We've let the tenant know. We'll be in touch to rebook as soon as we can.\n\nRegards,\nCertificates Team", cc=[person_staff("cb08")], sig=False)
            th.add(shared(PMB, "cb08"), [contractor_p("C01", "certs")], when(d1, ("g2b", pid), 10, 12),
                   f"Thanks for letting us know. Please rebook before {d_uk(e)} - the current record expires then.")
            out.append(th)
    return out


def aldermoor_thread():
    l = LL["L002"]
    lp = landlord_p("L002")
    rh = person_staff("cb01")
    th = Thread("ALD-FEE", "Management fee - Aldermoor portfolio", "fee_agreement", "L002", fact="S4")
    th.add(lp, [rh], tz_london(dt.date(2026, 8, 19), "11:42"),
           "Dear Richard,\n\nFollowing our call, as we have now put three further properties under your management this year, we would like to revisit "
           "the management fee. Other agents have offered us 11%. Would you consider 12% + VAT across the portfolio?\n\nKind regards", cc=[person_staff("cb04")])
    th.add(rh, [lp], tz_london(dt.date(2026, 8, 21), "16:05"),
           f"Dear {l['contact_name'].split()[0]},\n\nThank you - we value the relationship. I'm happy to agree 12% + VAT on all Aldermoor properties with effect "
           "from the September statements (rent received from 1 September 2026). All other terms of business are unchanged.\n\n"
           "Hannah - please update the commission rate on the Aldermoor owner record in Arthur from 1 September.",
           cc=[person_staff("cb04"), Party(BOXN[ACC], ACC)])
    th.add(lp, [rh], tz_london(dt.date(2026, 8, 21), "17:20"), "Thank you Richard, much appreciated.", cc=[Party(BOXN[ACC], ACC)])
    return th


def bonus_thread():
    rows = [["Bonus pool 2026/27 - DRAFT - CONFIDENTIAL"], [], ["Name", "Role", "Salary", "Proposed bonus", "% of salary", "Notes"]]
    from .base import rows as vrows
    staff = vrows("staff.csv")
    tot = Decimal("0")
    for s in staff:
        sal = Decimal(s["salary"])
        pct = Decimal({"cb01": "0", "cb02": "8", "cb04": "8", "cb09": "8", "cb11": "10"}.get(s["id"], "4" if s["title"] in ("Sales Negotiator", "Lettings Negotiator") else "3"))
        b = (sal * pct / 100).quantize(Decimal("1"))
        tot += b
        rows.append([s["name"], s["title"], sal, b, pct / 100, "Target-linked" if "Negotiator" in s["title"] else ""])
    rows.append(["Total", "", None, tot, None, ""])
    from .base import Target
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "x.xlsx")
        D.xlsx(p, [{"name": "Bonus pool", "rows": rows, "bold_rows": [0, 2, len(rows) - 1], "formats": {4: "0%"}}], creator="Richard Hale",
               when=dt.datetime(2026, 11, 12, 18, 40))
        data = open(p, "rb").read()
    th = Thread("X1-BONUS", "Bonus pool 2026 - draft (confidential)", "internal_confidential", "staff", fact="X1", confidential=True)
    th.add(person_staff("cb01"), [person_staff("cb09")], tz_london(dt.date(2026, 11, 12), "18:44"),
           "Gareth,\n\nDraft bonus pool attached for the year to March. I've pencilled 8% for the heads of department and 3-4% for the teams. "
           "Can you check affordability against the forecast before I talk to Priya? Not for circulation.\n\nR",
           cc=[Party(BOXN[PMB], PMB)], att=[("Bonus pool 2026-27 DRAFT.xlsx", data)])
    th.add(person_staff("cb01"), [Party(BOXN[PMB], PMB)], tz_london(dt.date(2026, 11, 12), "19:02"),
           "Please delete my previous email - it was sent to this mailbox in error.", subject="Recall: Bonus pool 2026 - draft (confidential)", quote=False)
    return th


def sales_threads():
    out = []
    SOL = {}
    for s in SALES:
        for k in ("vendor_solicitor", "buyer_solicitor"):
            n = s[k]
            dom = "".join(ch for ch in n.lower().replace("&", "and").replace(" llp", "").replace(" ltd", "") if ch.isalnum()) + ".co.uk"
            SOL[n] = dom
    for s in SALES:
        if s["status"] != "Completed" or not in_p(dd(s["completion"])):
            continue
        comp = dd(s["completion"])
        vs = s["vendor_solicitor"]
        r = R("sol", s["id"])
        fn, ln = r.choice(["Joanna", "Mark", "Sunita", "Craig", "Helen", "Ravi", "Lucy"]), r.choice(["Ellis", "Booth", "Kaur", "Webster", "Pratt", "Dyson"])
        solp = Party(f"{fn} {ln}", f"{fn.lower()}.{ln.lower()}@{SOL[vs]}", "outlook", f"{fn} {ln}\nConveyancing Executive\n{vs}")
        neg = s["negotiator"]
        a = s["address"].split(", Leeds")[0]
        th = Thread(f"SALE-{s['id']}", f"Completion - {a} - our ref {s['id']}", "sale_completion", s["id"],
                    fact="SL1" if s["trap"].startswith("SL1") else "SL2" if s["trap"].startswith("SL2") else "")
        th.add(solp, [Party(BOXN[SAL], SAL)], when(comp, ("comp", s["id"]), 11, 15),
               f"Dear Sirs,\n\nWe confirm that completion of the sale of {s['address']} took place today. Please release the keys to the buyer.\n\n"
               "Please send your commission invoice to us and we will settle it from the sale proceeds.")
        if not s["trap"].startswith("SL1"):
            x = next(x for x in XINV if x["number"] == s["invoice"])
            data = sales_invoice_pdf(x, s)
            th.add(shared(SAL, neg), [solp], when(wd(comp), ("compr", s["id"]), 15, 17),
                   f"Dear {fn},\n\nThank you - keys released. Please find attached our invoice {x['number']} for {gbp(x['total'])} including VAT.",
                   att=[(f"Invoice {x['number']}.pdf", data)])
            if s["trap"].startswith("SL2"):
                th.add(solp, [shared(SAL, neg)], when(dd(s["paid"]), ("compp", s["id"]), 10, 16),
                       f"Dear Sirs,\n\nWe have today transferred {gbp(s['paid_amount'])} to your office account. Our client has asked us to deduct £300.00, "
                       "being the additional advertising charge which they say was not agreed. Please take this up with our client directly.")
        else:
            th.add(shared(SAL, neg), [solp], when(wd(comp), ("compr", s["id"]), 15, 17),
                   f"Thanks {fn}, keys released to the buyer. Great to get this one over the line.")
        out.append(th)
    return out


def sales_invoice_pdf(x, s):
    S = D.styles(9)
    P = lambda t, st="n": D.P(t, st, S)  # noqa: E731
    story = [Spacer(1, 4 * mm), P("TAX INVOICE", "h1"),
             D.table([[P(f"{s['vendor']}\nc/o {s['vendor_solicitor']}"), D.kv_table([("Invoice Date", d_uk(dd(x["date"]))), ("Invoice Number", x["number"]),
                                                                                       ("Reference", x["reference"]), ("VAT Number", EMP["vat_display"])],
                                                                                      [30 * mm, 50 * mm], font_size=8.6, S=S)]], [94 * mm, 80 * mm], header=False, grid=False),
             Spacer(1, 4 * mm),
             D.table([["Description", "Quantity", "Unit Price", "VAT", "Amount GBP"],
                      [f"Estate agency fee {Decimal(s['fee_rate']) * 100:.2f}% of £{dec(s['price']):,.0f} (min £2,250) - sale of {s['address']}", "1.00",
                       f"{dec(x['net']):,.2f}", "20%", f"{dec(x['net']):,.2f}"]], [92 * mm, 18 * mm, 22 * mm, 14 * mm, 28 * mm], right=(1, 2, 3, 4), font_size=8.4, S=S),
             D.table([["Subtotal", f"{dec(x['net']):,.2f}"], ["TOTAL VAT 20%", f"{dec(x['vat']):,.2f}"], ["TOTAL GBP", f"{dec(x['total']):,.2f}"]],
                     [146 * mm, 28 * mm], header=False, right=(1,), font_size=9, S=S, bold_rows=(-1,), grid=False),
             Spacer(1, 6 * mm), P(f"Due Date: {d_uk(dd(x['due']))}", "b"),
             P(f"Please pay to Calderbrook Lettings & Estates Ltd, {EMP['office_account']['bank']}, sort code {EMP['office_account']['sort_code']}, "
               f"account {EMP['office_account']['account']}, quoting {x['number']}.", "n")]
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "i.pdf")
        D.build_pdf(p, story, title=f"Invoice {x['number']}", author="Calderbrook Lettings & Estates Ltd", creator="Xero",
                    on_page=cb_letterhead(), margins=(20, 20, 33, 22))
        return open(p, "rb").read()


def noise():
    out = []
    items = []
    for k, d in enumerate([dt.date(2026, m, day) for m in range(6, 12) for day in (3, 10, 17, 24)]):
        items.append(("newsletter", LET, Party("Lettings Industry Weekly", "news@lettingsweekly-news.co.uk", "outlook"), d,
                      f"Lettings Industry Weekly: {['Renters Rights Act - your questions answered', 'Section 13 notices: what tribunals are deciding', 'Deposit disputes rise after reform', 'Leeds rents up 6.1% year on year', 'MEES: the 2030 EPC C proposal explained', 'Periodic tenancies: student lets one year on', 'Client money audits - top 5 failures', 'Smoke alarms and CO: enforcement update', 'Awaab law and damp: what agents must do', 'Portal fees: are agents getting value?', 'Rent arrears and Ground 8 thresholds', 'HMO licensing in Yorkshire', 'Winter maintenance checklist', 'Gas Safe week reminder', 'Section 21 is gone: what replaces it', 'Landlord exits: sales instructions rising', 'Tenant referencing and open banking', 'Inventory disputes and photos', 'EICR 5-year cycle reminders', 'VAT on agency fees explained', 'Building safety for small blocks', 'Holding deposits after reform', 'Christmas office closures and emergency cover', 'Year in review 2026'][k % 24]}",
                      "This week's top stories for letting agents and property managers. Read online. To unsubscribe click here."))
    for k, d in enumerate([dt.date(2026, 6, 9), dt.date(2026, 7, 22), dt.date(2026, 9, 2), dt.date(2026, 10, 14), dt.date(2026, 11, 19)]):
        items.append(("spam", [ACC, PMB, LET, SAL, ACC][k], Party("IT Support", f"admin@mail-securityportal{k}.com", "outlook"), d,
                      ["Your mailbox storage is full - action required", "Invoice payment overdue - immediate attention", "Microsoft 365: password expires today",
                       "HMRC: you are due a tax refund of £412.80", "DocuShare: you have received a secure document"][k],
                      "Dear user,\n\nClick the link below to verify your account within 24 hours or it will be suspended.\n\nhttps://verify-account-secure.example/login\n\nIT Department"))
    for k, d in enumerate([dt.date(2026, m, 6) for m in range(6, 12)]):
        items.append(("bank", ACC, Party("Aire Valley Bank Business", "noreply@alerts.airevalleybank.example", "outlook"), d,
                      "Your business statement is ready to view", "Your latest statement for account ending 3026 is ready in Online Banking. For your security we never include links to log in."))
    for k, d in enumerate([dt.date(2026, 6, 15), dt.date(2026, 7, 6), dt.date(2026, 7, 27), dt.date(2026, 8, 17), dt.date(2026, 9, 7), dt.date(2026, 9, 28),
                           dt.date(2026, 10, 19), dt.date(2026, 11, 9), dt.date(2026, 11, 23)]):
        r = R("lead", k)
        first = r.choice(["Ben", "Sophie", "Aisha", "Tom", "Lily", "Raj", "Ella", "Josh", "Zoe"])
        items.append(("portal_lead", LET, Party("Property Portal Leads", "leads@portal-enquiries.example", "outlook"), d,
                      f"New enquiry: {r.choice(['2 bed flat', '3 bed house', '1 bed apartment', 'studio'])} in {r.choice(['Headingley', 'Leeds City Centre', 'Chapel Allerton', 'Horsforth', 'Kirkstall'])}",
                      f"You have a new enquiry.\n\nName: {first}\nMessage: Hi, is this still available? I'd like to arrange a viewing this week. I work full time and have a guarantor if needed.\n\nReply from your portal account."))
    for k, d in enumerate([dt.date(2026, 6, 30), dt.date(2026, 8, 28), dt.date(2026, 10, 30)]):
        items.append(("internal", PMB, Party("Priya Shah", STAFF["cb04"]["email"], "outlook"), d,
                      ["Team meeting Monday 9am", "Bank holiday cover rota", "Office closed Friday afternoon - fire alarm test"][k],
                      ["Hi all, team meeting Monday 9am in the back office - inspections backlog and the winter checklist. Priya",
                       "Hi all, please put your names on the rota for the bank holiday emergency phone. Thanks, Priya",
                       "Reminder the fire alarm contractor is in on Friday from 2pm. Priya"][k]))
    for k, (kind, box, frm, d, subj, body) in enumerate(items):
        th = Thread(f"NOISE-{k:03d}", subj, "noise", kind)
        th.add(frm, [Party(BOXN[box], box)], when(d, ("noise", k), 6, 21), body, sig=False)
        out.append(th)
    return out


def landlord_queries():
    out = []
    sts = [s for s in STMT if s["in_period"] == "true" and Decimal(s["expenses"]) > 150 and not s["trap"]]
    for k, s in enumerate(sts[::97][:6]):
        l = s["landlord"]
        d = dd(s["run_date"]) + dt.timedelta(days=2)
        th = Thread(f"LLQ-{s['id']}", f"Query on statement {s['month'][5:]}/{s['month'][:4]}", "landlord_query", s["id"])
        th.add(landlord_p(l), [Party(BOXN[ACC], ACC)], when(d, ("llq", s["id"]), 8, 21),
               f"Hello,\n\nI've received my statement for {dd(s['period_from']):%B}. Could you tell me what the {gbp(s['expenses'])} of expenses relates to? "
               "I wasn't told about any repairs.\n\nThanks")
        from .base import STL
        lines = [x for x in STL[s["id"]] if x["kind"] == "Contractor invoice"]
        th.add(shared(ACC, "cb10"), [landlord_p(l)], when(wd(d + dt.timedelta(days=1)), ("llqr", s["id"])),
               f"Dear {LL[l]['salutation'].split(' and ')[0]},\n\nThe expenses on your statement are:\n\n" +
               "\n".join(f"- {x['description']}: {gbp(-dec(x['amount']))}" for x in lines) +
               "\n\nThese were within our £300 + VAT repair authority under your terms of business, so no approval was needed. Copies of the invoices "
               "are in your owner portal.")
        out.append(th)
    return out


def arrears_threads():
    out = []
    from .base import RTX
    by = defaultdict(list)
    for t in RTX:
        by[t["tenancy"]].append(t)
    s1 = TRAPS["S1"]["what"].split(" for ")[1].split(" ")[0]
    for tid, tn in sorted(TNC.items()):
        if tn["behaviour"] != "arrears":
            continue
        for m in (8, 9, 10, 11):
            d = dt.date(2026, m, 20)
            bal = sum(dec(t["amount"]) for t in by[tid] if dd(t["date"]) <= d and t["type"] != "Deposit received")
            if bal <= 0:
                continue
            reply = None
            if tid == s1 and m == 11:
                reply = ("Hi Hannah,\n\nI know I'm behind. I haven't been able to pay anything since August because my hours were cut - "
                         "I'm waiting for my Universal Credit claim to be sorted. Can we agree a plan once it comes through?\n\nSorry")
            out.append(arrears_mail(tn, d, bal, "rent unpaid as shown on your rent account", reply))
    return out


# ------------------------------------------------------------------ build all
def build_threads():
    th = []
    for tid in sorted(TNC):
        tn = TNC[tid]
        if in_p(dd(tn["start"])):
            th.append(move_in(tn))
        if tn["notice_given"] and in_p(dd(tn["notice_given"])) and R("tnsel", tid).random() < 0.3:
            th.append(tenant_notice(tn))
    for rv in RR:
        if in_p(dd(rv["served"])) and rv["served_by"] == "email":
            th.append(s13_mail(rv))
    rr_sel = [rv for rv in RR if in_p(dd(rv["landlord_approved"]))]
    for rv in rr_sel[::7] + [rv for rv in RR if any(TRAPS[k]["what"].startswith(rv["id"]) for k in ("R1",))]:
        th.append(rent_review_proposal(rv))
    for dep in sorted(DEPO.values(), key=lambda d: d["tenancy"]):
        if in_p(dd(dep["received"])) and dep["protected"] and dd(dep["protected"]) <= P_END and (dep["trap"] or R("depsel", dep["tenancy"]).random() < 0.62):
            th.append(deposit_mail(dep))
    for inv in CINV:
        if not in_p(dd(inv["received"])):
            continue
        if inv["kind"] == "monthly":
            th.append(contractor_monthly(inv))
        elif inv["contractor"] in ("C08", "C09", "C11", "C05") and R("cjsel", inv["id"]).random() < 0.35:
            th.append(contractor_job_invoice(inv))
    for wid in sorted(WO):
        w = WO[wid]
        if w["quote"] and in_p(dd(w["created"])):
            th.append(quote_approval(w))
    th += cert_batches()
    th += gas_trap_threads()
    th.append(aldermoor_thread())
    th.append(bonus_thread())
    th += sales_threads()
    th += landlord_queries()
    th += arrears_threads()
    th += noise()
    return th


def run(target):
    ex = Export()
    for t in build_threads():
        ex.add(t)
    n = ex.write(target)
    from .base import V
    D.write_text(os.path.join(V, "correos.csv"), "﻿" + D.csv_text([list(ex.rows[0].keys())] + [list(r.values()) for r in ex.rows], sep=",", lineterm="\n"), "utf-8")
    return n


def samples(target):
    ex = Export()
    picks = []
    tn = sorted([t for t in TNC.values() if in_p(dd(t["start"]))], key=lambda t: t["id"])[3]
    picks.append(move_in(tn))
    picks.append(s13_mail(next(r for r in RR if TRAPS["R4"]["what"].startswith(r["id"]))))
    picks.append(deposit_mail(sorted([d for d in DEPO.values() if in_p(dd(d["received"])) and d["pi_served"]], key=lambda d: d["tenancy"])[5]))
    picks.append(contractor_monthly(next(i for i in CINV if i["kind"] == "monthly" and i["contractor"] == "C01" and i["date"].startswith("2026-10"))))
    picks.append(quote_approval(sorted([w for w in WO.values() if w["quote"] and "Boiler" in w["title"] and dd(w["created"]) >= P_START], key=lambda x: x["id"])[0]))
    picks.append(next(t for t in cert_batches() if "AT RISK" in t.msgs[0]["body"]))
    picks += gas_trap_threads()[:1]
    picks.append(aldermoor_thread())
    picks.append(next(t for t in sales_threads() if t.fact == "SL2"))
    picks.append(noise()[0])
    for t in picks:
        ex.add(t)
    # in samples: one file per thread (the last message carries the whole quoted history)
    for t in picks:
        built = t.build()
        m = built[-1]
        from .mail import _eml
        box = next((b for b in (LET, PMB, ACC, SAL) if b in {p.email for p in m["to"] + m["cc"]} or m["frm"].email == b), ACC)
        name = f"Outlook - {box.split('@')[0]} - {m['at']:%Y-%m-%d %H%M} - {D.fname(m['subject'], 60)}.eml"
        D.write_bytes(target.path(name), _eml(m))
