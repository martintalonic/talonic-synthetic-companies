"""Harvest exports: detailed time report (one CSV per month), expenses, projects, clients, people, tasks.

Column names, value formats (ISO dates, dot decimals, Yes/No) and file names follow Harvest's own CSV exports."""
import os
from collections import defaultdict
from decimal import Decimal

from . import base as B
from .base import D

INTERNAL = {"INT-AV": "Avant-vente et propositions", "INT-FOR": "Formation", "INT-VIE": "Vie du cabinet",
            "INT-DIR": "Direction du cabinet", "INT-IC": "Intercontrat", "INT-ABS": "Absences"}
INTERNAL_CLIENT = "Delorme & Vasseur Conseil"
CUR = "Euro - EUR"


def _yn(b):
    return "Yes" if b in (True, "true", "True") else "No"


def _hrs(x):
    return f"{Decimal(x):.2f}"


def proj_name(code):
    return B.MIS[code]["harvest_name"] if code in B.MIS else INTERNAL[code]


def client_name(code):
    return B.CLI[B.MIS[code]["client"]]["name_harvest"] if code in B.MIS else INTERNAL_CLIENT


def role(pid):
    p = B.PEO[pid]
    if p["employee"] != "true":
        return "Consultant externe"
    return {"ASS": "Associés", "DM": "Directeurs de mission", "CS": "Consultants seniors", "C": "Consultants",
            "A": "Analystes", "SUP": "Développement commercial"}[p["grade"]]


TIME_COLS = ["Date", "Client", "Project", "Project Code", "Task", "Notes", "Hours", "Hours Rounded", "Billable?",
             "Invoiced?", "Approved?", "First Name", "Last Name", "Roles", "Employee?", "Billable Rate", "Billable Amount",
             "Cost Rate", "Cost Amount", "Currency", "External Reference URL"]


def time_rows(entries):
    out = [TIME_COLS]
    for e in entries:
        p = B.PEO[e["person"]]
        fn, ln = p["name"].split(" ", 1)
        d = B.dd(e["date"])
        approved = d <= B.dt.date(2026, 11, 22)
        out.append([e["date"], client_name(e["project"]), proj_name(e["project"]), e["project"], e["task"], e["notes"],
                    _hrs(e["hours"]), _hrs(e["hours"]), _yn(e["billable"]), _yn(e["invoiced"]), _yn(approved), fn, ln,
                    role(e["person"]), _yn(p["employee"]), f"{Decimal(e['rate_hour']):.2f}", f"{Decimal(e['amount']):.2f}",
                    f"{Decimal(e['cost_hour']):.2f}", f"{Decimal(e['cost']):.2f}", CUR, ""])
    return out


def run():
    base = B.out("Horas - Harvest")
    n = 0
    by_month = defaultdict(list)
    for e in B.TE:
        if e["in_export"] == "true":
            by_month[e["date"][:7]].append(e)
    months = sorted(by_month)
    if B.sample():
        months = months[-1:]
    for ym in months:
        y, m = map(int, ym.split("-"))
        last = B.dt.date(y, m, 28)
        while (last + B.dt.timedelta(days=1)).month == m:
            last += B.dt.timedelta(days=1)
        fn = f"harvest_time_report_from{ym}-01to{last.isoformat()}.csv"
        p = os.path.join(base, fn)
        D.write_text(p, D.csv_text(time_rows(by_month[ym]), sep=",", lineterm="\n"))
        B.reg(p, "Harvest", "export_temps", ym, fecha=last, nota=f"{len(by_month[ym])} entrées")
        n += 1
    # expenses
    cols = ["Date", "Client", "Project", "Project Code", "Expense Category", "Notes", "Amount", "Billable?", "Invoiced?",
            "Approved?", "Has Receipt?", "First Name", "Last Name", "Roles", "Employee?", "Currency"]
    rows = [cols]
    for x in B.EXP:
        if x["date"] < "2026-06-01":
            continue
        p = B.PEO[x["person"]]
        fn, ln = p["name"].split(" ", 1)
        rows.append([x["date"], client_name(x["mission"]), proj_name(x["mission"]), x["mission"], x["category"], x["notes"],
                     f"{Decimal(x['amount_ttc']):.2f}", "Yes", _yn(x["invoiced"]), "Yes",
                     "No" if x["category"] == "Indemnités kilométriques" else "Yes", fn, ln, role(x["person"]),
                     _yn(p["employee"]), CUR])
    p = os.path.join(base, "harvest_expense_report_from2026-06-01to2026-11-30.csv")
    D.write_text(p, D.csv_text(rows, sep=",", lineterm="\n"))
    B.reg(p, "Harvest", "export_frais", fecha=B.END, nota=f"{len(rows) - 1} dépenses")
    n += 1
    # projects (totals since the start of each project)
    agg = defaultdict(lambda: dict(total=Decimal(0), billable=Decimal(0), amount=Decimal(0), cost=Decimal(0),
                                   inv=Decimal(0), uninv=Decimal(0)))
    for e in B.TE:
        a = agg[e["project"]]
        h = Decimal(e["hours"])
        a["total"] += h
        a["cost"] += Decimal(e["cost"])
        if e["billable"] == "true":
            a["billable"] += h
            a["amount"] += Decimal(e["amount"])
            if e["invoiced"] == "true":
                a["inv"] += Decimal(e["amount"])
            else:
                a["uninv"] += Decimal(e["amount"])
    expn = defaultdict(Decimal)
    for x in B.EXP:
        expn[x["mission"]] += Decimal(x["amount_ttc"])
    cols = ["Client", "Project", "Project Code", "Start Date", "End Date", "Project Notes", "Billable", "Bill By",
            "Fixed Fee", "Budget By", "Budget", "Total Hours", "Billable Hours", "Billable Amount", "Budget Spent",
            "Budget Remaining", "Team Costs", "Expenses", "Invoiced Amount", "Uninvoiced Amount", "Currency", "Archived?"]
    rows = [cols]
    for code, m in B.MIS.items():
        a = agg[code]
        forfait = m["kind"] == "forfait"
        budget = Decimal(m["budget_days"]) * 8 if forfait else Decimal(0)
        archived = m["closed"] == "true" and code not in ("STR-2603",) and B.dd(m["work_end"]) < B.dt.date(2026, 10, 15)
        if forfait:
            note = f"Forfait {B.nfr_plain(Decimal(m['forfait_ht']), 0)} € HT - LDM du {B.fd(B.dd(m['ldm_signed']))}"
        else:
            note = f"Régie - LDM du {B.fd(B.dd(m['ldm_signed']))}"
        if m["engagement"]:
            note += f" - engagement {m['engagement']}"
        rows.append([B.CLI[m["client"]]["name_harvest"], m["harvest_name"], code, m["start"], m["end_ldm"], note, "Yes",
                     "Project" if forfait else "People", f"{Decimal(m['forfait_ht']):.2f}" if forfait else "",
                     "Total project hours" if forfait else "No budget", f"{budget:.2f}" if forfait else "",
                     _hrs(a["total"]), _hrs(a["billable"]), f"{a['amount']:.2f}", _hrs(a["total"]) if forfait else "",
                     f"{budget - a['billable']:.2f}" if forfait else "", f"{a['cost']:.2f}", f"{expn[code]:.2f}",
                     f"{a['inv']:.2f}", f"{a['uninv']:.2f}", CUR, _yn(archived)])
    for code, name in INTERNAL.items():
        a = agg[code]
        rows.append([INTERNAL_CLIENT, name, code, "2024-06-01", "", "Projet interne (non facturable)", "No", "none", "",
                     "No budget", "", _hrs(a["total"]), "0.00", "0.00", "", "", f"{a['cost']:.2f}", "0.00", "0.00", "0.00",
                     CUR, "No"])
    p = os.path.join(base, "harvest_projects.csv")
    D.write_text(p, D.csv_text(rows, sep=",", lineterm="\n"))
    B.reg(p, "Harvest", "export_projets", nota=f"{len(rows) - 1} projets")
    n += 1
    # clients
    rows = [["Client Name", "Address", "Currency", "Archived?"]]
    for c in B.CLI.values():
        rows.append([c["name_harvest"], f"{c['address']}\n{c['cp']} {c['city']}", CUR, "No"])
    rows.append([INTERNAL_CLIENT, B.ADDR, CUR, "No"])
    p = os.path.join(base, "harvest_clients.csv")
    D.write_text(p, D.csv_text(rows, sep=",", lineterm="\n"))
    B.reg(p, "Harvest", "export_clients")
    n += 1
    # people (team)
    rows = [["First Name", "Last Name", "Email", "Employee?", "Roles", "Default Billable Rate", "Cost Rate",
             "Weekly Capacity", "Archived?"]]
    std = {"ASS": 2200, "DM": 1650, "CS": 1350, "C": 1050, "A": 780}
    for pid, p_ in B.PEO.items():
        if p_["in_harvest"] != "true":
            continue
        fn, ln = p_["name"].split(" ", 1)
        g = p_["grade"]
        rate = Decimal(std.get(g, 0)) / 8
        cost = {"ASS": 1150, "DM": 640, "CS": 470, "C": 360, "A": 290}.get(g, 300) if p_["employee"] == "true" else int(p_["daily_price"])
        rows.append([fn, ln, p_["email"], _yn(p_["employee"]), role(pid), f"{rate:.2f}", f"{Decimal(cost) / 8:.2f}",
                     "35.00" if p_["employee"] == "true" else "", _yn(bool(p_["exit"]))])
    p = os.path.join(base, "harvest_people.csv")
    D.write_text(p, D.csv_text(rows, sep=",", lineterm="\n"))
    B.reg(p, "Harvest", "export_personnes", nota=f"{len(rows) - 1} personnes")
    n += 1
    # tasks
    tasks = sorted({e["task"] for e in B.TE})
    rows = [["Task", "Billable by default", "Default Hourly Rate", "Common", "Archived?"]]
    nonbill = {"Congés payés", "Jours de repos (forfait jours)", "Intercontrat", "Formation suivie", "Formation dispensée",
               "Réunion interne", "Recrutement", "Capitalisation", "Direction", "Développement commercial",
               "Proposition commerciale", "Réponse à appel d'offres", "Soutenance"}
    for t in tasks:
        rows.append([t, "No" if t in nonbill else "Yes", "0.00", "Yes" if t in ("Gestion de mission", "Comité de pilotage") else "No",
                     "No"])
    p = os.path.join(base, "harvest_tasks.csv")
    D.write_text(p, D.csv_text(rows, sep=",", lineterm="\n"))
    B.reg(p, "Harvest", "export_taches")
    n += 1
    return n
