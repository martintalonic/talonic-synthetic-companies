"""Calderbrook (08): compliance certificates in OneDrive: Gas Safety Record (CP12), EICR and EPC.

Each certificate is filed by Rachel in Compliance Certificates/<address>/ with the contractor's own file name. The
sole-trader gas engineer (C05) fills in a paper record that is scanned. One CP12 is also saved a second time in a
'to file' folder (duplicate)."""
import datetime as dt
import json
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import Flowable, PageBreak, Spacer

from .base import CERTS, CON, D, ONEDRIVE, P_END, P_START, PROP, R, TNC, UNIT, UNITS_BY_PROP, abbrev, d_long, d_uk, dd, lead_tenancy_at, prop_addr, short_addr, tname

S = D.styles(7.6)


def P(t, s="n", st=None):
    return D.P(t, s, st or S)


def folder(pid, uid=""):
    a = short_addr(pid, uid or None)
    return D.fname(abbrev(a) + " " + PROP[pid]["postcode"].split()[0])


def occupier(c):
    """Occupier named on a gas record: lead tenant at the inspection date, or 'Vacant'."""
    for u in UNITS_BY_PROP[c["property"]]:
        tn = lead_tenancy_at(u["id"], dd(c["issued"]))
        if tn:
            return tname(tn["lead"], True) + (" (HMO - " + str(len(UNITS_BY_PROP[c["property"]])) + " rooms)" if PROP[c["property"]]["hmo"] == "true" else "")
    return "Vacant property"


# ------------------------------------------------------------------ CP12
def cp12_story(c):
    con = CON[c["contractor"]]
    eng, eid = c["engineer"].rsplit(" (", 1)
    eid = eid.strip(")")
    p = PROP[c["property"]]
    app = json.loads(c["appliances"])
    issued = dd(c["issued"])
    rng = R("cp12", c["id"])
    story = [Spacer(1, 2 * mm),
             D.table([[P(f"<b>{con['name']}</b><br/>{con['address']}<br/>Tel {con['phone']} · {con['email']}<br/>Gas Safe Register business no. {con['gas_safe_business']}", "n", None),
                       P(f"<b>LANDLORD / HOMEOWNER GAS SAFETY RECORD</b><br/>Gas Safety (Installation and Use) Regulations 1998, Reg. 36<br/>"
                         f"Record no. <b>{c['serial']}</b>", "n", None)]],
                     [95 * mm, 79 * mm], header=False, grid=False)]
    story[-1] = D.table([[D.P(f"<b>{D.safe(con['name'])}</b><br/>{D.safe(con['address'])}<br/>Tel {con['phone']} · {con['email']}<br/>Gas Safe Register business no. {con['gas_safe_business']}", "n", S, markup=True),
                          D.P(f"<b>LANDLORD GAS SAFETY RECORD (CP12)</b><br/>Gas Safety (Installation and Use) Regulations 1998, Reg. 36<br/>"
                              f"Record no. <b>{c['serial']}</b>", "n", S, markup=True)]], [95 * mm, 79 * mm], header=False, grid=False)
    story += [Spacer(1, 2 * mm),
              D.table([["Engineer", eng, "Gas Safe licence no.", eid],
                       ["Installation address", prop_addr(c["property"]), "Inspection date", d_uk(issued)],
                       ["Landlord / agent", "Calderbrook Lettings & Estates Ltd (agent), Calder House, 14 Brookfield Row, Leeds LS1 4PQ", "Next inspection due by", d_uk(dd(c["expiry"]))],
                       ["Occupier", occupier(c), "Job ref", c.get("works_order", "") or f"Calderbrook WO"]],
                      [28 * mm, 78 * mm, 32 * mm, 36 * mm], header=False, font_size=7.6, S=S), Spacer(1, 2 * mm),
              P("Appliance details", "h3")]
    rows = [["#", "Location", "Appliance type", "Make / model", "Flue type", "Landlord's appliance", "Inspected"]]
    for i, a in enumerate(app):
        rows.append([str(i + 1), a[2], a[0], a[1], a[3], "Yes", "Yes"])
    story.append(D.table(rows, [7 * mm, 26 * mm, 22 * mm, 60 * mm, 22 * mm, 20 * mm, 17 * mm], font_size=7.2, S=S))
    story.append(P("Inspection details", "h3"))
    rows = [["#", "Operating pressure (mbar) / heat input (kW)", "Safety device(s) correct", "Ventilation satisfactory", "Flue visual / spillage / termination",
             "Combustion analyser reading (CO ppm / CO2 % / ratio)", "Appliance serviced", "Appliance safe to use"]]
    for i, a in enumerate(app):
        at_risk = a[4].startswith("AR")
        if a[0] == "Boiler":
            reading = f"{rng.randint(4, 38)} / {rng.uniform(8.4, 9.6):.1f} / 0.000{rng.randint(4, 9)}"
            press = f"{rng.uniform(19.6, 21.4):.1f} mbar"
        else:
            reading = "N/A"
            press = f"{rng.uniform(19.8, 21.0):.1f} mbar"
        flue = "N/A" if a[3] == "Flueless" else ("Fail / Fail / Pass" if at_risk else "Pass / Pass / Pass")
        rows.append([str(i + 1), press, "Yes", "Yes" if not at_risk else "Yes", flue, reading, "Yes" if a[0] == "Boiler" else "No",
                     "NO" if at_risk else "Yes"])
    story.append(D.table(rows, [7 * mm, 26 * mm, 20 * mm, 20 * mm, 30 * mm, 34 * mm, 17 * mm, 20 * mm], font_size=6.8, S=S))
    story.append(P("Gas installation pipework and safety checks", "h3"))
    checks = [["Visual inspection of pipework", "Pass"], ["Emergency control valve accessible", "Yes"], ["Gas tightness test", "Pass (no drop over 2 min)"],
              ["Protective equipotential bonding", "Satisfactory"], ["Smoke alarm fitted and tested", "Yes"],
              ["Carbon monoxide alarm(s) fitted and tested", "Yes" if not rng.random() < 0.05 else "Yes - replaced (expired unit)"]]
    story.append(D.table(checks, [80 * mm, 94 * mm], header=False, font_size=7.4, S=S))
    story.append(P("Defects identified / remedial action / warning notices", "h3"))
    defects = [a for a in app if a[4].startswith("AR")]
    if defects:
        a = defects[0]
        story.append(D.table([["Defect", f"{a[1]} ({a[2]}): {a[4]}"],
                              ["Classification", "AT RISK (AR). Appliance turned off and labelled with the responsible person's permission."],
                              ["Warning notice issued", f"Yes - notice no. WN-{rng.randint(10000, 99999)} left with occupier"],
                              ["Remedial action required", "Gas fire to be repaired by a competent engineer or disconnected and capped. Quote to follow via agent."]],
                             [40 * mm, 134 * mm], header=False, font_size=7.4, S=S))
    else:
        story.append(P("No defects identified. " + ("Advisory: boiler condensate pipe not lagged externally - recommend insulation before winter."
                                                     if rng.random() < 0.15 else "")))
    story += [Spacer(1, 3 * mm),
              D.table([[P("Signed (engineer)"), D.Signature(f"cp12{c['id']}", w=36 * mm, h_=10 * mm), P(f"{eng}\nDate {d_uk(issued)}")],
                       [P("Received by (landlord / agent / tenant)"), P("Copy emailed to agent; tenant copy left on site"), P("")]],
                      [52 * mm, 60 * mm, 62 * mm], header=False, grid=False),
              Spacer(1, 2 * mm),
              P("This record must be retained for two years. A copy must be given to each existing tenant within 28 days of the check and to any "
                "new tenant before they move in. The next check is due by the date shown above: a check made up to two months early keeps "
                "the same due date.", "xs")]
    return story


def cp12_name(c):
    con = c["contractor"]
    a = abbrev(short_addr(c["property"]))
    i = dd(c["issued"])
    if con == "C01":
        return f"CP12_{c['serial']}.pdf"
    if con == "C06":
        return f"WHS Landlord Gas Safety Record {a} {i:%d-%m-%Y}.pdf"
    return f"Scan_{i:%Y%m%d}_{R('scn', c['id']).randint(100, 999)}.pdf"


def cp12_pdf(target, c, dup=False):
    fn = D.fname(cp12_name(c))
    if target.sample:
        p = target.path(f"OneDrive - Compliance - {fn}")
    elif dup:
        p = target.path(ONEDRIVE, "Compliance Certificates", "_Gas certs - to file", D.fname(f"Gas cert {abbrev(short_addr(c['property']))}.pdf"))
    else:
        p = target.path(ONEDRIVE, "Compliance Certificates", folder(c["property"]), fn)
    story = cp12_story(c)
    if c["contractor"] == "C05":
        D.scan_story(p, story, seed=f"cp12{c['id']}", when=dd(c["issued"]), margins=(14, 14, 14, 16))
    else:
        D.build_pdf(p, story, title=f"Gas Safety Record {c['serial']}", author=CON[c["contractor"]]["name"],
                    creator={"C01": "GasCert Pro 5.2", "C06": "Gas Engineer Software"}.get(c["contractor"], "Scanner"), margins=(14, 14, 14, 16))
    return p, fn


# ------------------------------------------------------------------ EICR
def eicr_story(c):
    con = CON[c["contractor"]]
    p = PROP[c["property"]]
    issued = dd(c["issued"])
    rng = R("eicr", c["id"])
    unsat = c["result"] == "Unsatisfactory"
    uid = c["unit"]
    n_circ = 6 if p["type"] in ("Flat", "Apartment", "Studio") or uid else (9 if p["hmo"] != "true" else 14)
    hdr = D.P(f"<b>ELECTRICAL INSTALLATION CONDITION REPORT</b><br/>Requirements for Electrical Installations BS 7671:2018+A2:2022<br/>"
              f"Report no. <b>{c['serial']}</b>", "n", S, markup=True)
    story = [D.table([[D.P(f"<b>{D.safe(con['name'])}</b><br/>{D.safe(con['address'])}<br/>{con['phone']} · {con['email']}<br/>"
                           "Registered with NorthSafe Electrical Certification (fictional) no. NSE/" + str(rng.randint(10000, 99999)), "n", S, markup=True), hdr]],
                     [90 * mm, 84 * mm], header=False, grid=False), Spacer(1, 2 * mm)]
    secA = [["A. Person ordering the report", "Calderbrook Lettings & Estates Ltd (agent), Calder House, 14 Brookfield Row, Leeds LS1 4PQ"],
            ["B. Reason for producing the report", "Periodic inspection - private rented sector (Electrical Safety Standards in the PRS (England) Regulations 2020)"],
            ["C. Installation address", prop_addr(c["property"], uid or None)],
            ["Occupier", occupier(c)],
            ["Description of premises", "Domestic - " + p["type"].lower()], ["Estimated age of wiring system", f"{rng.choice([8, 12, 15, 18, 22, 25, 30])} years"],
            ["Evidence of additions or alterations", rng.choice(["No", "Yes - kitchen circuit (estimated 6 years)", "Not apparent"])],
            ["Records of previous inspections available", "Yes - previous EICR held by agent"],
            ["Date of last inspection", d_uk(dd(c["issued"]) - dt.timedelta(days=365 * 5 + rng.randint(-30, 30)))],
            ["D. Extent and limitations", "Whole installation. 20% of accessories opened for inspection. Concealed cables, cables under floors and in "
                                         "the loft not inspected. Furniture not moved."],
            ["Date(s) of inspection", d_uk(issued)]]
    story.append(D.table(secA, [52 * mm, 122 * mm], header=False, font_size=7.4, S=S))
    story += [Spacer(1, 2 * mm), P("E. Summary of the condition of the installation", "h3"),
              P("General condition: " + ("The installation has deficiencies that are potentially dangerous (C2) and require urgent remedial action. "
                                         if unsat else "The installation is in a reasonable condition for its age and type, with minor items noted for improvement.")),
              D.table([["Overall assessment of the installation in terms of its suitability for continued use", c["result"].upper()]],
                      [130 * mm, 44 * mm], header=False, font_size=8, S=S, bold_rows=(0,)),
              P("An unsatisfactory assessment indicates that dangerous (code C1) and/or potentially dangerous (code C2) conditions have been identified."
                if unsat else "", "xs"),
              P("F. Recommendations", "h3"),
              P(f"Where the overall assessment is unsatisfactory, remedial action for C1 and C2 items is required within 28 days. "
                f"Subject to that, the installation should be further inspected and tested by: {d_uk(dd(c['expiry']))}.")]
    story.append(P("K. Observations and recommendations", "h3"))
    obs = [["Item", "Observation", "Code"]]
    if unsat:
        if "RCD" in c["observations"]:
            obs += [["1", "Socket outlet circuits not provided with 30mA RCD protection (Reg 411.3.3)", "C2"],
                    ["2", "Kitchen double socket outlet cracked, live parts accessible with test finger", "C2"],
                    ["3", "No surge protection device fitted (Reg 443.4)", "C3"]]
        else:
            obs += [["1", "Main protective bonding to incoming gas pipework absent (Reg 411.3.1.2)", "C2"],
                    ["2", "Consumer unit is not of non-combustible construction", "C3"], ["3", "No surge protection device fitted", "C3"]]
    else:
        pool = ["No surge protection device fitted (Reg 443.4)", "Consumer unit not of non-combustible construction (Reg 421.1.201)",
                "Bathroom light fitting IP rating not confirmed", "Labelling at consumer unit incomplete", "Outdoor socket without RCD label"]
        k = 0 if c["observations"] in ("None", "") else int(c["observations"].split("x")[1].split(",")[0]) if "x" in c["observations"] else 1
        for i in range(k):
            obs.append([str(i + 1), pool[(i + rng.randint(0, 3)) % len(pool)], "C3"])
        if k == 0:
            obs.append(["-", "No remedial action required", "-"])
    story.append(D.table(obs, [12 * mm, 146 * mm, 16 * mm], font_size=7.4, S=S))
    story.append(P("Supply characteristics and earthing arrangements", "h3"))
    earthing = rng.choice(["TN-C-S (PME)", "TN-S", "TN-C-S (PME)"])
    story.append(D.table([["Earthing arrangement", earthing, "Nominal voltage", "230 V", "Frequency", "50 Hz"],
                          ["Prospective fault current", f"{rng.uniform(0.9, 2.6):.2f} kA", "External loop impedance Ze", f"{rng.uniform(0.12, 0.38):.2f} Ω".replace("Ω", "ohm"),
                           "Main switch", f"{rng.choice([80, 100])} A, BS EN 60947-3"],
                          ["Main earthing conductor", "16 mm² Cu".replace("²", "2"), "Main bonding", "10 mm2 Cu - water " + ("NO - gas" if "bonding" in c["observations"] else "and gas"),
                           "RCD (main)", rng.choice(["Dual RCD board 30 mA", "RCBOs 30 mA", "None"]) if not unsat else "None on sockets"]],
                         [32 * mm, 26 * mm, 34 * mm, 26 * mm, 24 * mm, 32 * mm], header=False, font_size=6.8, S=S))
    story.append(PageBreak())
    story.append(P("Schedule of circuit details and test results", "h3"))
    rows = [["Cct", "Description", "Type of wiring", "Ref method", "Points", "Live / cpc (mm2)", "OCPD BS EN", "Rating (A)", "Max Zs", "R1+R2", "IR L-E (MΩ)".replace("Ω", "ohm"), "Zs", "RCD ms"]]
    names = ["Lighting up", "Lighting down", "Ring final sockets up", "Ring final sockets down", "Kitchen sockets", "Cooker", "Shower", "Immersion",
             "Smoke/heat alarms", "Boiler spur", "Outdoor socket", "Lighting loft", "Room sockets 1", "Room sockets 2"]
    for i in range(n_circ):
        nm = names[i]
        rating = 6 if "Lighting" in nm or "alarms" in nm or "Boiler" in nm else 32 if "Ring" in nm or "Kitchen" in nm or "Cooker" in nm else 40 if "Shower" in nm else 16
        r12 = rng.uniform(0.12, 0.95)
        rows.append([str(i + 1), nm, "A (T+E)", "C", str(rng.randint(2, 12)), "1.0/1.0" if rating == 6 else "2.5/1.5" if rating < 40 else "10/4",
                     "60898 B", str(rating), f"{(7.28 if rating == 6 else 1.37 if rating == 32 else 1.09 if rating == 40 else 2.73):.2f}",
                     f"{r12:.2f}", ">200" if rng.random() < 0.8 else f"{rng.randint(80, 199)}", f"{r12 + rng.uniform(0.15, 0.32):.2f}",
                     "N/A" if (unsat and "socket" in nm.lower()) else f"{rng.randint(14, 29)}"])
    story.append(D.table(rows, [8 * mm, 32 * mm, 16 * mm, 11 * mm, 10 * mm, 16 * mm, 15 * mm, 11 * mm, 11 * mm, 11 * mm, 14 * mm, 9 * mm, 10 * mm],
                         font_size=6.2, S=S))
    story.append(P("Test instrument: Megger MFT1741+ serial " + str(rng.randint(100000000, 999999999)) + " (calibrated " + d_uk(issued - dt.timedelta(days=rng.randint(40, 300))) + ")", "xs"))
    story.append(P("Schedule of inspections (summary)", "h3"))
    insp = [["Item", "Outcome"]] + [[t, "✓".replace("✓", "Pass") if not (unsat and ("RCD" in t or "bonding" in t)) else "C2"] for t in
                                    ["Condition of service position equipment", "Presence of RCD for socket outlets ≤32 A".replace("≤", "up to "),
                                     "Main protective bonding to gas and water", "Condition of consumer unit / enclosure", "Cable routes and concealed cables",
                                     "Accessories and switchgear", "Special locations: bath / shower rooms", "Presence of fire barriers and seals"]]
    story.append(D.table(insp, [130 * mm, 44 * mm], font_size=7.2, S=S))
    story += [Spacer(1, 4 * mm),
              D.table([[P("Inspected and tested by"), D.Signature(f"eicr{c['id']}", w=36 * mm, h_=10 * mm), P(f"{c['engineer'] or con['contact']}\n{d_uk(issued)}")],
                       [P("Report authorised by (QS)"), D.Signature(f"eicrqs{c['id']}", w=36 * mm, h_=10 * mm), P(f"{con['contact']}, Qualified Supervisor\n{d_uk(issued)}")]],
                      [52 * mm, 50 * mm, 72 * mm], header=False, grid=False),
              P("A copy of this report must be given to each existing tenant within 28 days of the inspection and to the local housing "
                "authority within 7 days of a request.", "xs")]
    return story


def eicr_pdf(target, c):
    con = c["contractor"]
    a = abbrev(short_addr(c["property"], c["unit"] or None))
    fn = D.fname(f"EICR {a} {dd(c['issued']):%d.%m.%Y}.pdf" if con == "C03" else f"{c['serial']}.pdf")
    p = (target.path(f"OneDrive - Compliance - {fn}") if target.sample else
         target.path(ONEDRIVE, "Compliance Certificates", folder(c["property"], c["unit"]), fn))
    D.build_pdf(p, eicr_story(c), title=f"EICR {c['serial']}", author=CON[con]["name"], creator="Electrical Certificate Software",
                margins=(14, 14, 14, 16), page_numbers="Page {p} of {n}")
    return p, fn


# ------------------------------------------------------------------ EPC
BANDS = [("A", 92, 200, "#008054"), ("B", 81, 91, "#19B459"), ("C", 69, 80, "#8DCE46"), ("D", 55, 68, "#FFD500"),
         ("E", 39, 54, "#FCAA65"), ("F", 21, 38, "#EF8023"), ("G", 1, 20, "#E9153B")]


class Bands(Flowable):
    def __init__(self, cur, cur_score, pot, pot_score):
        super().__init__()
        self.cur, self.cs, self.pot, self.ps = cur, cur_score, pot, pot_score

    def wrap(self, aw, ah):
        return 170 * mm, 62 * mm

    def draw(self):
        c = self.canv
        for i, (b, lo, hi, col) in enumerate(BANDS):
            y = 62 * mm - (i + 1) * 8.4 * mm
            w = (40 + i * 10) * mm
            c.setFillColor(colors.HexColor(col))
            c.rect(0, y, w, 7.4 * mm, stroke=0, fill=1)
            c.setFillColor(colors.white if b in "ABFG" else colors.black)
            c.setFont("Helvetica-Bold", 9)
            c.drawString(2 * mm, y + 2.4 * mm, f"{lo}+" if b == "A" else f"{lo}-{hi}")
            c.drawRightString(w - 2 * mm, y + 2.4 * mm, b)
            for val, band, x in ((self.cs, self.cur, 120 * mm), (self.ps, self.pot, 146 * mm)):
                if band == b:
                    c.setFillColor(colors.HexColor(col))
                    c.rect(x, y, 22 * mm, 7.4 * mm, stroke=0, fill=1)
                    c.setFillColor(colors.black)
                    c.drawCentredString(x + 11 * mm, y + 2.4 * mm, f"{val} {band}")
        c.setFont("Helvetica-Bold", 8)
        c.setFillColor(colors.black)
        c.drawCentredString(131 * mm, 60 * mm, "Current")
        c.drawCentredString(157 * mm, 60 * mm, "Potential")


def epc_story(c):
    p = PROP[c["property"]]
    rng = R("epc", c["id"])
    issued = dd(c["issued"])
    cur, score = c["rating"], int(c["score"] or 60)
    pot = c["potential"] or "C"
    ps = {"B": 84, "C": 74, "A": 93}.get(pot, 72)
    floor = {0: 34, 1: 46, 2: 64, 3: 84, 4: 108, 5: 120, 6: 135, 7: 150}[min(int(p["bedrooms"] or 1), 7)] + rng.randint(-6, 12)
    S2 = D.styles(8.6)
    Pp = lambda t, s="n": D.P(t, s, S2)  # noqa: E731
    story = [Pp("Energy performance certificate (EPC)", "h1"),
             D.table([[Pp(prop_addr(c["property"], c["unit"] or None).replace(", ", "\n")),
                       D.kv_table([("Energy rating", cur), ("Valid until", d_uk(dd(c["expiry"]))), ("Certificate number", c["serial"])],
                                  [34 * mm, 44 * mm], font_size=8.6, S=S2)]], [92 * mm, 82 * mm], header=False, grid=True),
             Spacer(1, 2 * mm),
             D.table([["Property type", ("Mid-floor flat" if p["type"] in ("Flat", "Apartment", "Studio") or c["unit"] else
                                         {"Terraced house": "Mid-terrace house", "Semi-detached house": "Semi-detached house", "Detached house": "Detached house",
                                          "Back-to-back terrace": "Mid-terrace house (back-to-back)"}.get(p["type"], "House"))],
                      ["Total floor area", f"{floor} square metres"]], [60 * mm, 114 * mm], header=False, font_size=8.6, S=S2),
             Pp("Rules on letting this property", "h2"),
             Pp("Properties can be let if they have an energy rating from A to E. If the property is rated F or G, it cannot be let, unless an "
                "exemption has been registered. You can read guidance for landlords on the regulations and exemptions.", "j"),
             Pp("Energy rating and score", "h2"),
             Pp(f"This property's energy rating is {cur}. It has the potential to be {pot}.", "j"), Bands(cur, score, pot, ps),
             Pp("The graph shows this property's current and potential energy rating. Properties get a rating from A (best) to G (worst) and a "
                "score. The better the rating and score, the lower your energy bills are likely to be. For properties in England and Wales the "
                "average energy rating is D and the average energy score is 60.", "s"), PageBreak(),
             Pp("Breakdown of property's energy performance", "h2")]
    feats = [["Feature", "Description", "Rating"],
             ["Wall", rng.choice(["Cavity wall, filled cavity", "Solid brick, as built, no insulation (assumed)", "Cavity wall, as built, insulated (assumed)",
                                  "System built, with internal insulation"]) if cur not in "FG" else "Solid brick, as built, no insulation (assumed)",
              "Good" if cur in "BC" else "Average" if cur == "D" else "Very poor"],
             ["Roof", rng.choice(["Pitched, 270 mm loft insulation", "Pitched, 150 mm loft insulation", "(another dwelling above)"]) if cur not in "FG" else "Pitched, 25 mm loft insulation",
              "Very good" if cur in "BC" else "Good" if cur == "D" else "Poor"],
             ["Window", "Fully double glazed" if cur not in "FG" else "Partial double glazing", "Average" if cur not in "FG" else "Poor"],
             ["Main heating", "Boiler and radiators, mains gas" if p["gas"] == "true" else "Electric storage heaters" if rng.random() < 0.5 else "Air source heat pump, radiators, electric",
              "Good" if p["gas"] == "true" else "Average"],
             ["Main heating control", "Programmer, room thermostat and TRVs", "Good"],
             ["Hot water", "From main system", "Good"], ["Lighting", f"Low energy lighting in {rng.choice([60, 80, 100])}% of fixed outlets", "Good"],
             ["Floor", rng.choice(["Suspended, no insulation (assumed)", "Solid, no insulation (assumed)", "(another dwelling below)"]), "N/A"],
             ["Secondary heating", "None", "N/A"]]
    story.append(D.table(feats, [36 * mm, 104 * mm, 34 * mm], font_size=8.2, S=S2))
    story += [Pp("Primary energy use", "h3"), Pp(f"The primary energy use for this property per year is {rng.randint(150, 260) if cur in 'BCD' else rng.randint(330, 480)} "
                                                 "kilowatt hours per square metre (kWh/m2).", "j"),
              Pp("Environmental impact of this property", "h3"),
              Pp(f"This property produces {rng.uniform(1.2, 2.8) if cur in 'BC' else rng.uniform(2.8, 4.6) if cur in 'DE' else rng.uniform(6.0, 8.5):.1f} tonnes "
                 "of CO2 per year. An average household produces 6 tonnes of CO2.", "j"),
              Pp("Improve this property's energy rating", "h2")]
    recs = [["Step", "Typical installation cost", "Typical yearly saving", "Rating after"]]
    if cur in "FG":
        recs += [["Internal or external wall insulation", "£7,500 - £11,000", "£412", "E 47"], ["Increase loft insulation to 270 mm", "£100 - £350", "£86", "D 56"],
                 ["Replace boiler with new condensing boiler", "£2,200 - £3,000", "£138", "C 71"]]
    else:
        recs += [["Floor insulation (suspended floor)", "£800 - £1,200", "£64", f"{cur} {score + 3}"],
                 ["Solar water heating", "£4,000 - £6,000", "£41", f"{pot} {ps - 4}"], ["Solar photovoltaic panels, 2.5 kWp", "£3,500 - £5,500", "£318", f"{pot} {ps}"]]
    story.append(D.table(recs, [70 * mm, 38 * mm, 34 * mm, 32 * mm], font_size=8.2, S=S2))
    story += [Pp("Who to contact about this certificate", "h2"),
              D.table([["Assessor's name", rng.choice(["Hannah Greenleaf", "Stuart Ramsden"])], ["Telephone", CON["C13"]["phone"]],
                       ["Email", CON["C13"]["email"]], ["Accreditation scheme", "Northern Energy Assessors Scheme (fictional)"],
                       ["Assessor's ID", f"NEAS{rng.randint(100000, 999999)}"], ["Assessor's declaration", "No related party"],
                       ["Date of assessment", d_uk(issued - dt.timedelta(days=rng.randint(1, 4)))], ["Date of certificate", d_uk(issued)],
                       ["Type of assessment", "RdSAP"]], [60 * mm, 114 * mm], header=False, font_size=8.2, S=S2)]
    return story


def epc_pdf(target, c):
    a = abbrev(short_addr(c["property"], c["unit"] or None))
    fn = D.fname(f"EPC {a}.pdf" if R("epcn", c["id"]).random() < 0.6 else f"Energy Performance Certificate - {a} ({dd(c['issued']).year}).pdf")
    p = (target.path(f"OneDrive - Compliance - {fn}") if target.sample else
         target.path(ONEDRIVE, "Compliance Certificates", folder(c["property"], c["unit"]), fn))
    D.build_pdf(p, epc_story(c), title="Energy performance certificate", author="EPC Register (test data)", creator="EPC Register",
                margins=(18, 18, 16, 18), page_numbers="Page {p} of {n}")
    return p, fn


# ------------------------------------------------------------------ run
def needed_prior():
    """Certificates issued before the period that the traps and questions need on file (the current ones of trap properties)."""
    from .base import TRAPS
    out = set()
    for c in CERTS:
        if c["in_period"] == "true":
            continue
        if c["property"] in TRAP_PROPS:
            later = [x for x in CERTS if x["type"] == c["type"] and x["property"] == c["property"] and x["unit"] == c["unit"] and x["issued"] > c["issued"]]
            if not later:
                out.add(c["id"])
    return out


TRAP_PROPS = set()


def _trap_props():
    from .base import rows
    j = __import__("json").load(open(__import__("os").path.join(__import__("d08.base", fromlist=["V"]).V, "_resumen.json")))
    for x in j["gas_expired_at_2026_12_07"] + j["gas_expiring_2026_12_07_to_2027_01_06"]:
        TRAP_PROPS.add(x["property"])
    for r in rows("trampas.csv"):
        for pid in PROP:
            pass
    for c in CERTS:
        if c["note"]:
            TRAP_PROPS.add(c["property"])


def run(target, log):
    _trap_props()
    prior = needed_prior()
    n = 0
    dup_done = False
    for c in CERTS:
        if not (c["in_period"] == "true" or c["id"] in prior):
            continue
        if c["type"] == "Gas Safety Record":
            p, fn = cp12_pdf(target, c)
            log("cp12", c["id"], p)
            if "Saved twice" in c["note"] and not dup_done:
                p2, _ = cp12_pdf(target, c, dup=True)
                log("cp12_duplicate", c["id"], p2)
                dup_done = True
                n += 1
        elif c["type"] == "EICR":
            p, fn = eicr_pdf(target, c)
            log("eicr", c["id"], p)
        else:
            p, fn = epc_pdf(target, c)
            log("epc", c["id"], p)
        n += 1
    return n


def samples(target):
    gas = [c for c in CERTS if c["type"] == "Gas Safety Record" and c["in_period"] == "true"]
    cp12_pdf(target, next(c for c in gas if c["note"].startswith("Gas fire")))
    cp12_pdf(target, next(c for c in gas if c["contractor"] == "C05"))
    eicr_pdf(target, next(c for c in CERTS if c["type"] == "EICR" and c["result"] == "Unsatisfactory" and "28 days" in c["note"]))
    epc_pdf(target, next(c for c in CERTS if c["type"] == "EPC" and c["rating"] == "F"))
