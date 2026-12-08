"""Calderbrook (08): client account statements (Aire Valley Bank, PDF) and office account downloads (Pennine Mutual, CSV)."""
import calendar
from collections import defaultdict
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import Spacer

from .base import BANK, CBANK, D, EMP, OBANK, P_START, d_uk, dd, dec

PMONTHS = [(2026, m) for m in range(6, 12)]


def client_pdf(target, y, m):
    lines = [b for b in CBANK if dd(b["date"]).year == y and dd(b["date"]).month == m]
    first = lines[0]
    opening = dec(first["balance"]) - dec(first["amount"])
    closing = dec(lines[-1]["balance"])
    S = D.styles(7.6)
    ca = EMP["client_account"]
    last_day = calendar.monthrange(y, m)[1]

    def on_page(c, doc):
        c.setFillColor(colors.HexColor("#0B3C5D"))
        c.rect(18 * mm, 279 * mm, 9 * mm, 9 * mm, stroke=0, fill=1)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 9)
        c.drawCentredString(22.5 * mm, 282 * mm, "AV")
        c.setFillColor(colors.HexColor("#0B3C5D"))
        c.setFont("Helvetica-Bold", 13)
        c.drawString(30 * mm, 283.5 * mm, "Aire Valley Bank")
        c.setFont("Helvetica", 7)
        c.drawString(30 * mm, 280 * mm, "Business Banking  ·  Park Row, Leeds LS1 5HD  ·  0345 600 0412")
        c.setFont("Helvetica", 7)
        c.setFillColor(colors.black)
        c.drawRightString(192 * mm, 285 * mm, D.safe(f"{ca['name']}"))
        c.drawRightString(192 * mm, 281.5 * mm, f"Sort code {ca['sort_code']}  ·  Account {ca['account']}")
        c.drawRightString(192 * mm, 278 * mm, f"Statement 01/{m:02d}/{y} to {last_day:02d}/{m:02d}/{y}")
        c.setFont("Helvetica", 5.8)
        c.setFillColor(colors.HexColor("#555555"))
        c.drawString(18 * mm, 12 * mm, "Aire Valley Bank plc (fictional). Client account: funds held by the account holder on behalf of its clients "
                                       "(designated client account, interest-free).")
    story = [Spacer(1, 2 * mm), D.P("Client Account Statement", "h2", S),
             D.table([["Account name", ca["name"]], ["Account type", "Designated Client Account (Business)"],
                      ["Opening balance", f"£{opening:,.2f}"], ["Payments in", f"£{sum(dec(b['amount']) for b in lines if dec(b['amount']) > 0):,.2f}"],
                      ["Payments out", f"£{-sum(dec(b['amount']) for b in lines if dec(b['amount']) < 0):,.2f}"], ["Closing balance", f"£{closing:,.2f}"]],
                     [40 * mm, 80 * mm], header=False, font_size=7.8, S=S), Spacer(1, 4 * mm)]
    rows = [["Date", "Type", "Description", "Paid out", "Paid in", "Balance"]]
    rows.append(["", "", "BALANCE BROUGHT FORWARD", "", "", f"{opening:,.2f}"])
    by_day = defaultdict(list)
    for b in lines:
        by_day[b["date"]].append(b)
    for day in sorted(by_day):
        bs = by_day[day]
        for k, b in enumerate(bs):
            a = dec(b["amount"])
            typ = {"FPS CREDIT": "FPI", "FPS DEBIT": "FPO", "BACS CREDIT": "BGC", "TFR DEBIT": "TFR"}.get(b["type"], b["type"])
            rows.append([d_uk(dd(day)) if k == 0 else "", typ, b["description"], f"{-a:,.2f}" if a < 0 else "", f"{a:,.2f}" if a > 0 else "",
                         f"{dec(b['balance']):,.2f}" if k == len(bs) - 1 else ""])
    rows.append(["", "", "BALANCE CARRIED FORWARD", "", "", f"{closing:,.2f}"])
    story.append(D.table(rows, [17 * mm, 10 * mm, 90 * mm, 19 * mm, 19 * mm, 21 * mm], right=(3, 4, 5), font_size=6.6, S=S, grid=False,
                         pad=1.3, bold_rows=(1, -1)))
    fn = f"Client account {calendar.month_name[m]} {y}.pdf" if m % 2 else f"AVB_Client_Statement_{y}{m:02d}.pdf"
    p = target.path(BANK, "Client account - Aire Valley Bank", fn) if not target.sample else target.path(f"Banco - {fn}")
    D.build_pdf(p, story, title=f"Statement {m:02d}/{y}", author="Aire Valley Bank plc", creator="AVB Statements", on_page=on_page,
                margins=(18, 18, 22, 18), page_numbers="Page {p} of {n}")
    return p


def office_csv(target, y, m):
    oa = EMP["office_account"]
    lines = [b for b in OBANK if dd(b["date"]).year == y and dd(b["date"]).month == m]
    out = [["Transaction Date", "Transaction Type", "Sort Code", "Account Number", "Transaction Description", "Debit Amount", "Credit Amount", "Balance"]]
    # downloads list newest first
    for b in sorted(lines, key=lambda x: (x["date"], x["id"]), reverse=True):
        a = dec(b["amount"])
        typ = {"Transfer": "TFR", "Faster Payment": "FPO" if a < 0 else "FPI", "Direct Debit": "DD", "BACS": "BAC"}.get(b["type"], b["type"])
        out.append([d_uk(dd(b["date"])), typ, f"'{oa['sort_code']}", oa["account"], b["description"], f"{-a:.2f}" if a < 0 else "",
                    f"{a:.2f}" if a > 0 else "", f"{dec(b['balance']):.2f}"])
    fn = f"{oa['account']}_{y}{m:02d}{calendar.monthrange(y, m)[1]:02d}.csv"
    p = target.path(BANK, "Office account - Pennine Mutual", fn) if not target.sample else target.path(f"Banco - Office - {fn}")
    D.write_text(p, D.csv_text(out, sep=",", lineterm="\r\n"), encoding="utf-8")
    return p


def run(target):
    for y, m in PMONTHS:
        client_pdf(target, y, m)
        office_csv(target, y, m)
    return 2 * len(PMONTHS)


def samples(target):
    client_pdf(target, 2026, 10)
    office_csv(target, 2026, 10)
