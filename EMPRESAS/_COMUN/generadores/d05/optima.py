"""Comarch ERP Optima exports (XLSX): VAT registers (sales, purchases) per month, Kontrahenci, Dziennik księgowań
(sales, purchases and bank only: the accountant filtered the journal), Rozrachunki at each month end.

Optima books what KSeF delivers, re-keyed by the accounting team: the credit note FK of trap T09 was never booked."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from . import base as B
from .base import D, dd, dec, ZERO, Q2

FOLDER = "ERP - Comarch Optima"
MONTHS = ["2026-06", "2026-07", "2026-08", "2026-09", "2026-10", "2026-11"]
NUM = "#,##0.00"
DATE = "DD.MM.YYYY"


def rate_before(d):
    k = d - dt.timedelta(days=1)
    while k.isoformat() not in B.NBP:
        k -= dt.timedelta(days=1)
    return k, B.NBP[k.isoformat()][1]


def akr(code):
    if code in B.CUS:
        return B.CUS[code]["optima_akronim"]
    s = B.SUP[code]
    return s["name"].upper().replace(" SP. Z O.O.", "").replace(" S.A.", "").replace(" S.C.", "")[:20]


def konto(code):
    return (B.CUS.get(code) or B.SUP.get(code))["optima_konto"]


def booked_sales():
    return [i for i in B.INV if i["in_optima"] == "true" and i["issue"][:7] <= "2026-11"]


def rev_account(inv, l):
    if l["kind"] in ("składowanie", "przyjęcie", "wydanie"):
        return "700-03"
    if l["vat"] == "23":
        return "700-01"
    return "700-02"


def run():
    n = 0
    sales = booked_sales()
    months = MONTHS[:1] if B.SAMPLE else MONTHS
    # ---------------- VAT register, sales
    for m in months:
        rows = [["Lp.", "Data wystawienia", "Data sprzedaży", "Numer dokumentu", "Numer KSeF", "Kontrahent", "NIP",
                 "Kraj", "Netto 23%", "VAT 23%", "Netto 0%", "Netto NP", "Razem netto", "Razem VAT", "Brutto",
                 "Waluta", "Kurs", "Brutto w walucie", "Kategoria"]]
        k = 0
        for i in sales:
            if i["issue"][:7] != m:
                continue
            k += 1
            lines = B.INVL[i["id"]]
            rate = dec(i["nbp_rate"]) if i["currency"] == "EUR" else Decimal("1")
            b23 = sum((dec(l["net"]) for l in lines if l["vat"] == "23"), ZERO)
            b0 = sum((dec(l["net"]) for l in lines if l["vat"] == "0 KR"), ZERO)
            bnp = sum((dec(l["net"]) for l in lines if l["vat"] == "np II"), ZERO)
            n23, n0, nnp = [(x * rate).quantize(Q2, ROUND_HALF_UP) for x in (b23, b0, bnp)]
            vat = dec(i["optima_vat_pln"])
            sd = max((l["service_date"] for l in lines if l["service_date"]), default=i["issue"])
            c = B.CUS[i["client"]]
            rows.append([k, dd(i["issue"]), dd(sd), i["id"], i["ksef_no"], akr(i["client"]),
                         c["nip"] or c["vat_id"], c["country"], n23, vat, n0, nnp, n23 + n0 + nnp, vat,
                         n23 + n0 + nnp + vat, i["currency"], rate if i["currency"] == "EUR" else None,
                         dec(i["gross"]) if i["currency"] == "EUR" else None,
                         "KOREKTA SPRZEDAŻY" if i["kind"] == "FK" else ("MAGAZYN" if "magazyn" in i["period"] else
                                                                          ("TRANSPORT MIĘDZYNAR." if (b0 or bnp) else "TRANSPORT KRAJOWY"))])
        tot = ["", "", "", "RAZEM", "", "", "", ""] + [sum((r[j] or ZERO) for r in rows[1:]) for j in range(8, 15)] + ["", "", "", ""]
        rows.append(tot)
        B.D.xlsx(B.out(FOLDER, f"Rejestr VAT sprzedaży {m}.xlsx"),
                 [{"name": f"Sprzedaż {m}", "rows": rows, "freeze": "A2", "autofilter": True, "bold_rows": [0, len(rows) - 1],
                   "formats": {16: "0.0000"}}], creator="Comarch ERP Optima", when=dt.datetime(2026, 12, 7, 10, 12),
                 date_fmt=DATE, num_fmt=NUM)
        n += 1
    # ---------------- VAT register, purchases
    for m in months:
        rows = [["Lp.", "Data wpływu", "Data wystawienia", "Numer dokumentu", "Numer KSeF", "Kontrahent", "NIP",
                 "Netto 23%", "VAT 23%", "Netto 0%", "Netto NP", "Razem netto", "Razem VAT", "Brutto", "Waluta",
                 "Kategoria", "Odliczenie"]]
        k = 0
        for p in B.PUR:
            if p["issue"][:7] != m:
                continue
            k += 1
            lines = B.PURL[p["id"]]
            rate = rate_before(dd(p["issue"]))[1] if p["currency"] == "EUR" else Decimal("1")
            g = lambda kind: (sum((dec(l["net"]) for l in lines if l["vat"] == kind), ZERO) * rate).quantize(Q2, ROUND_HALF_UP)
            n23, n0, nnp = g("23"), g("0"), g("np")
            vat = (dec(p["vat"]) * rate).quantize(Q2, ROUND_HALF_UP)
            s = B.SUP[p["supplier"]]
            recv = dd(p["issue"]) + dt.timedelta(days=B.R("recv", p["id"]).choice([0, 0, 1, 1, 2, 3]))
            rows.append([k, recv, dd(p["issue"]), p["number"], p["ksef_no"], akr(p["supplier"]), s["nip"], n23, vat, n0,
                         nnp, n23 + n0 + nnp, vat, n23 + n0 + nnp + vat, p["currency"], s["kind"].upper(),
                         "TAK" if vat else ""])
        tot = ["", "", "", "RAZEM", "", "", ""] + [sum((r[j] or ZERO) for r in rows[1:]) for j in range(7, 14)] + ["", "", ""]
        rows.append(tot)
        B.D.xlsx(B.out(FOLDER, f"Rejestr VAT zakupów {m}.xlsx"),
                 [{"name": f"Zakupy {m}", "rows": rows, "autofilter": True, "bold_rows": [0, len(rows) - 1]}],
                 creator="Comarch ERP Optima", when=dt.datetime(2026, 12, 7, 10, 14), date_fmt=DATE, num_fmt=NUM)
        n += 1
    # ---------------- Kontrahenci
    rows = [["Akronim", "Nazwa", "NIP", "Kraj", "Ulica", "Kod pocztowy", "Miasto", "Grupa", "Konto", "Termin [dni]",
             "Rachunek bankowy", "E-mail"]]
    for c in B.CUS.values():
        name = c["legal_name"] if c["code"] != "K04" else "Detalix Automotive Poland Sp. z o.o."
        rows.append([c["optima_akronim"], name, c["nip"] or c["vat_id"], c["country"], c["street"], c["postal"], c["city"],
                     "ODBIORCY" if c["kind"] == "contract" else "ODBIORCY SPOT", c["optima_konto"], int(c["pay_days"]), "",
                     c["contact_email"]])
    for s in B.SUP.values():
        rows.append([akr(s["code"]), s["name"], s["nip"], "PL", s["street"], s["postal"], s["city"],
                     "PRZEWOŹNICY" if s["code"].startswith("P") else "DOSTAWCY", s["optima_konto"], int(s["pay_days"]),
                     B.fmt_iban(s["iban"]), s["email"]])
    B.D.xlsx(B.out(FOLDER, "Kontrahenci.xlsx"), [{"name": "Kontrahenci", "rows": rows, "autofilter": True}],
             creator="Comarch ERP Optima", when=dt.datetime(2026, 12, 7, 10, 2), date_fmt=DATE, num_fmt=NUM)
    n += 1
    # ---------------- journal and open items
    entries = []   # (date, doc, description, wn, ma, amount, kontrahent)
    open_ar = defaultdict(lambda: [ZERO, ZERO])   # (code, doc) -> [currency amount, PLN amount]
    ar_meta = {}
    for x in B.OPEN_AR:
        open_ar[(x["client"], x["invoice"])] = [dec(x["gross"]), ZERO]
        rate = Decimal("4.2480") if x["currency"] == "EUR" else Decimal("1")
        pln_amt = (dec(x["gross"]) * rate).quantize(Q2)
        open_ar[(x["client"], x["invoice"])][1] = pln_amt
        ar_meta[(x["client"], x["invoice"])] = (dd(x["issue"]), dd(x["due"]), x["currency"], rate)
        entries.append((dt.date(2026, 6, 1), "BO", f"Bilans otwarcia – {x['invoice']}", konto(x["client"]), "BO", pln_amt,
                        x["client"]))
    for i in sales:
        rate = dec(i["nbp_rate"]) if i["currency"] == "EUR" else Decimal("1")
        gross_pln = (dec(i["gross"]) * rate).quantize(Q2, ROUND_HALF_UP)
        vat_pln = dec(i["optima_vat_pln"])
        net_pln = gross_pln - vat_pln
        doc = i["id"]
        d0 = dd(i["issue"])
        entries.append((d0, doc, f"Sprzedaż – {akr(i['client'])}", konto(i["client"]), "", gross_pln, i["client"]))
        by_acc = defaultdict(lambda: ZERO)
        for l in B.INVL[i["id"]]:
            by_acc[rev_account(i, l)] += (dec(l["net"]) * rate).quantize(Q2, ROUND_HALF_UP)
        diff = net_pln - sum(by_acc.values())
        first = sorted(by_acc)[0]
        by_acc[first] += diff
        for acc, v in sorted(by_acc.items()):
            entries.append((d0, doc, f"Sprzedaż – {akr(i['client'])}", "", acc, v, i["client"]))
        if vat_pln:
            entries.append((d0, doc, "VAT należny", "", "221-01", vat_pln, i["client"]))
        key = (i["client"], doc if i["kind"] == "FV" else i["corrects"])
        if i["kind"] == "FV":
            open_ar[key] = [dec(i["gross"]), gross_pln]
            ar_meta[key] = (d0, dd(i["due"]), i["currency"], rate)
        else:
            a = open_ar[key]
            a[0] += dec(i["gross"])
            a[1] += gross_pln
    for p in B.PAY:
        d0 = dd(p["date"])
        amt = dec(p["amount"])
        inv_id = p["invoices"]
        key = (p["client"], inv_id)
        meta = ar_meta.get(key)
        cur = p["currency"]
        if cur == "EUR":
            _, prate = rate_before(d0)
            pay_pln = (amt * prate).quantize(Q2, ROUND_HALF_UP)
            book_pln = (amt * (meta[3] if meta else prate)).quantize(Q2, ROUND_HALF_UP)
        else:
            pay_pln = book_pln = amt
        bank = "132" if cur == "EUR" else "130"
        entries.append((d0, p["id"], f"Wpłata – {p['title']}", bank, "", pay_pln, p["client"]))
        entries.append((d0, p["id"], f"Wpłata – {p['title']}", "", konto(p["client"]), book_pln, p["client"]))
        if pay_pln != book_pln:
            if pay_pln > book_pln:
                entries.append((d0, p["id"], "Różnice kursowe zrealizowane", "", "750-01", pay_pln - book_pln, p["client"]))
            else:
                entries.append((d0, p["id"], "Różnice kursowe zrealizowane", "751-01", "", book_pln - pay_pln, p["client"]))
        if key in open_ar:
            open_ar[key][0] -= amt
            open_ar[key][1] -= book_pln
    open_ap = {}
    for p in B.PUR:
        d0 = dd(p["issue"])
        rate = rate_before(d0)[1] if p["currency"] == "EUR" else Decimal("1")
        gross = (dec(p["gross"]) * rate).quantize(Q2, ROUND_HALF_UP)
        vat = (dec(p["vat"]) * rate).quantize(Q2, ROUND_HALF_UP)
        acc = {"D01": "401-01", "D02": "402-02", "D03": "402-04", "D04": "402-04", "D05": "402-03", "D06": "402-03",
               "D07": "402-05", "D08": "402-05", "D09": "402-05", "D10": "401-02", "D11": "402-06", "D12": "402-03",
               "D13": "402-05"}.get(p["supplier"], "402-01")
        entries.append((d0, p["number"], f"Zakup – {akr(p['supplier'])}", acc, "", gross - vat, p["supplier"]))
        if vat:
            entries.append((d0, p["number"], "VAT naliczony", "221-02", "", vat, p["supplier"]))
        entries.append((d0, p["number"], f"Zakup – {akr(p['supplier'])}", "", konto(p["supplier"]), gross, p["supplier"]))
        open_ap[p["id"]] = [dec(p["gross"]), gross, p]
    for x in B.PAYOUT:
        p = B.PUR_BY[x["purchase"]]
        d0 = dd(x["date"])
        a = open_ap[p["id"]]
        entries.append((d0, x["id"], x["title"], konto(p["supplier"]), "", a[1], p["supplier"]))
        entries.append((d0, x["id"], x["title"], "", "132" if p["currency"] == "EUR" else "130", a[1], p["supplier"]))
        a[0] -= dec(x["amount"])
        a[1] = ZERO
    entries.sort(key=lambda e: (e[0], e[1], e[4] != ""))
    rows = [["Lp.", "Data księgowania", "Nr dokumentu", "Numer w dzienniku", "Opis", "Konto Wn", "Konto Ma", "Kwota [PLN]",
             "Kontrahent"]]
    lp, docno, last = 0, 0, None
    for e in entries:
        if B.SAMPLE and e[0].isoformat()[:7] != "2026-06":
            continue
        lp += 1
        if e[1] != last:
            docno += 1
            last = e[1]
        rows.append([lp, e[0], e[1], f"{e[0].month:02d}/{docno:05d}", e[2], e[3], e[4], e[5], akr(e[6])])
    B.D.xlsx(B.out(FOLDER, "Dziennik księgowań 06-11.2026 (sprzedaż, zakupy, bank).xlsx"),
             [{"name": "Dziennik", "rows": rows, "autofilter": True}], creator="Comarch ERP Optima",
             when=dt.datetime(2026, 12, 7, 10, 20), date_fmt=DATE, num_fmt=NUM)
    n += 1
    # ---------------- Rozrachunki at each month end (rebuilt from documents up to that date)
    for m in months:
        y, mo = int(m[:4]), int(m[5:])
        end = (dt.date(y + (mo == 12), mo % 12 + 1, 1) - dt.timedelta(days=1))
        ar = defaultdict(lambda: [ZERO, ZERO])
        meta = {}
        for x in B.OPEN_AR:
            k_ = (x["client"], x["invoice"])
            rate = Decimal("4.2480") if x["currency"] == "EUR" else Decimal("1")
            ar[k_] = [dec(x["gross"]), (dec(x["gross"]) * rate).quantize(Q2)]
            meta[k_] = (dd(x["issue"]), dd(x["due"]), x["currency"], rate)
        for i in sales:
            if dd(i["issue"]) > end:
                continue
            rate = dec(i["nbp_rate"]) if i["currency"] == "EUR" else Decimal("1")
            gp = (dec(i["gross"]) * rate).quantize(Q2, ROUND_HALF_UP)
            if i["kind"] == "FV":
                ar[(i["client"], i["id"])] = [dec(i["gross"]), gp]
                meta[(i["client"], i["id"])] = (dd(i["issue"]), dd(i["due"]), i["currency"], rate)
            else:
                a = ar[(i["client"], i["corrects"])]
                a[0] += dec(i["gross"])
                a[1] += gp
        for p in B.PAY:
            if dd(p["date"]) > end:
                continue
            k_ = (p["client"], p["invoices"])
            if k_ in ar:
                rate = meta[k_][3]
                ar[k_][0] -= dec(p["amount"])
                ar[k_][1] -= (dec(p["amount"]) * rate).quantize(Q2, ROUND_HALF_UP)
        rows = [["Konto", "Kontrahent", "Dokument", "Data dokumentu", "Termin płatności", "Waluta", "Pozostało [waluta]",
                 "Pozostało [PLN]", "Dni po terminie"]]
        for (code, doc), (cur_amt, pln_amt) in sorted(ar.items(), key=lambda kv_: (konto(kv_[0][0]), meta[kv_[0]][0], kv_[0][1])):
            if abs(cur_amt) < Decimal("0.005"):
                continue
            iss, due, cur, rate = meta[(code, doc)]
            rows.append([konto(code), akr(code), doc, iss, due, cur, cur_amt, pln_amt, max(0, (end - due).days)])
        tot = ["", "RAZEM", "", "", "", "", "", sum((r[7] for r in rows[1:]), ZERO), ""]
        rows.append(tot)
        ap_rows = [["Konto", "Kontrahent", "Dokument", "Data dokumentu", "Termin płatności", "Waluta", "Pozostało [waluta]",
                    "Dni po terminie"]]
        for p in B.PUR:
            if dd(p["issue"]) > end:
                continue
            paid = [x for x in B.PAYOUT if x["purchase"] == p["id"] and dd(x["date"]) <= end]
            if paid:
                continue
            ap_rows.append([konto(p["supplier"]), akr(p["supplier"]), p["number"], dd(p["issue"]), dd(p["due"]),
                            p["currency"], dec(p["gross"]), max(0, (end - dd(p["due"])).days)])
        B.D.xlsx(B.out(FOLDER, f"Rozrachunki na {end.strftime('%d.%m.%Y')}.xlsx"),
                 [{"name": "Należności", "rows": rows, "autofilter": True, "bold_rows": [0, len(rows) - 1]},
                  {"name": "Zobowiązania", "rows": ap_rows, "autofilter": True}],
                 creator="Comarch ERP Optima", when=dt.datetime(end.year, end.month, end.day, 16, 5) if end < B.TODAY
                 else dt.datetime(2026, 12, 7, 10, 30), date_fmt=DATE, num_fmt=NUM)
        n += 1
    return n
