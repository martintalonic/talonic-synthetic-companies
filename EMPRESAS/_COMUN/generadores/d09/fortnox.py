"""Fortnox exports for Lindqvist Sverige AB and Lindqvist Nordic Group AB: invoice lists (xlsx), registers (csv),
open items, the SIE4 file (PC8), monthly balance/income reports and VAT returns (PDF)."""
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal

from .base import (D, V, CO, CUST, SUPP, SALES, PURCH, IC, Out, F_SE, n_sv, d_sv, q, Z, START, END, TODAY, PERIOD,
                   MAN_SV, reg, EXTRA, ic_name, person)
from . import ledger as L

DB = {"SE": "Lindqvist Sverige AB", "NG": "Lindqvist Nordic Group AB"}
IC_CUSTNO = {"DE": "90020", "ES": "90030", "UK": "90040", "SE": "90010"}
S = D.styles(8, "Helvetica")


def folder(co, *p):
    return Out.p(F_SE, "ERP - Fortnox", DB[co], *p)


def _sale_rows(co):
    rows = []
    for s in SALES:
        if s["company"] != co or s["date"] < START:
            continue
        c = CUST[(co, s["customer"])]
        paid = s["payments"][0][0] if s["payments"] else None
        rows.append(dict(no=int(s["number"]), cust=s["customer"], name=c["name"], date=s["date"], due=s["due"], ccy=s["ccy"],
                         rate=V.rate(s["date"], s["ccy"]) if s["ccy"] != "SEK" else Decimal(1), net=s["net"], vat=s["vat"],
                         total=s["total"], saldo=s["open_at_end"], credit=s["kind"] == "credit", ref=c["contact"], ours="",
                         paid=paid, orig=""))
    for x in IC:
        if x["seller"] != co or x["date"] < START or x["kind"] == "dividend":
            continue
        settled = sum((p["amount"] for p in x["payments"] if p["date"] <= END), Z)
        paid = max((p["date"] for p in x["payments"]), default=None) if settled == x["total"] else None
        orig = next((o["number"] for o in IC if o["id"] == x["ref"]), "") if x["kind"] == "credit" else ""
        rows.append(dict(no=int(x["number"]), cust=IC_CUSTNO[x["buyer"]], name=ic_name(x["buyer"]), date=x["date"], due=x["due"],
                         ccy=x["ccy"], rate=V.rate(x["date"], x["ccy"]) if x["ccy"] != "SEK" else Decimal(1), net=x["net"],
                         vat=x["vat"], total=x["total"], saldo=x["total"] - settled, credit=x["kind"] == "credit",
                         ref={"DE": "Claudia Richter", "ES": "Carmen Ruiz", "UK": "Amy Collins", "SE": "Per Eriksson"}[x["buyer"]],
                         ours="", paid=paid, orig=orig))
    rows.sort(key=lambda r: r["no"])
    return rows


def kundfakturor(co):
    rows = _sale_rows(co)
    hdr = ["Fakturanr", "Kundnr", "Kundnamn", "Fakturadatum", "Förfallodatum", "Valuta", "Valutakurs", "Exkl. moms",
           "Moms", "Totalt", "Saldo", "Kreditfaktura", "Avser faktura", "Slutbetald", "Bokförd", "Makulerad", "Er referens"]
    data = [[f"Kundfakturor – {DB[co]} – fakturadatum 2026-06-01 – 2026-11-30 (saldo per 2026-11-30)"], [], hdr]
    for r in rows:
        data.append([r["no"], r["cust"], r["name"], r["date"], r["due"], r["ccy"], float(r["rate"]), r["net"], r["vat"], r["total"],
                     r["saldo"], "Ja" if r["credit"] else "Nej", r["orig"], r["paid"] or "", "Ja", "Nej", r["ref"]])
    p = folder(co, f"Kundfakturor 2026-06-01--2026-11-30.xlsx")
    D.xlsx(p, [dict(name="Kundfakturor", rows=data, bold_rows=[0, 2], formats={6: "0.0000"}, autofilter=True)],
           creator="Fortnox", when=dt.datetime(2026, 12, 7, 8, 42), date_fmt="YYYY-MM-DD", num_fmt="# ##0.00")
    return reg(p, "fortnox_kundfakturor", co, note=f"{len(rows)} invoices")


def leverantorsfakturor(co):
    rows = [p for p in PURCH if p["company"] == co and p["date"] >= START]
    ic_in = [x for x in IC if x["buyer"] == co and x["buyer_books"] and x["buyer_books"][0][0] >= START and x["buyer_books"][0][0] <= END]
    hdr = ["Löpnr", "Leverantörsnr", "Leverantör", "Fakturanr", "Fakturadatum", "Förfallodatum", "Valuta", "Valutakurs",
           "Totalt", "Moms", "Saldo", "Bokförd", "Attesterad", "Betaldatum", "OCR/Referens"]
    data = [[f"Leverantörsfakturor – {DB[co]} – fakturadatum 2026-06-01 – 2026-11-30"], [], hdr]
    items = []
    for p in rows:
        sp = SUPP[(co, p["supplier"])]
        items.append((p["date"], sp["id"], sp["name"], p["number"], p["date"], p["due"], p["ccy"],
                      V.rate(p["date"], p["ccy"]) if p["ccy"] != "SEK" else Decimal(1), p["total"], p["vat"],
                      Z if p["payments"] else p["total"], p["payments"][0][0] if p["payments"] else ""))
    for x in ic_in:
        paid = x["payments"][0]["date"] if x["payments"] else ""
        items.append((x["buyer_books"][0][0], "9001", ic_name(x["seller"]), x["number"], x["date"], x["due"], x["ccy"], Decimal(1),
                      x["total"], x["vat"], Z if paid else x["total"], paid))
    items.sort(key=lambda t: (t[0], t[1], t[3]))
    lop = {"SE": 7310, "NG": 612}[co]
    for i, t in enumerate(items):
        r = V.R("ocr", co, t[3])
        data.append([lop + i, t[1], t[2], t[3], t[4], t[5], t[6], float(t[7]), t[8], t[9], t[10], "Ja", "Ja", t[11],
                     str(r.randint(10 ** 9, 10 ** 10 - 1)) if t[6] == "SEK" and r.random() < 0.6 else t[3]])
    p = folder(co, "Leverantörsfakturor 2026-06-01--2026-11-30.xlsx")
    D.xlsx(p, [dict(name="Leverantörsfakturor", rows=data, bold_rows=[0, 2], formats={7: "0.0000"}, autofilter=True)],
           creator="Fortnox", when=dt.datetime(2026, 12, 7, 8, 44), date_fmt="YYYY-MM-DD")
    return reg(p, "fortnox_leverantorsfakturor", co, note=f"{len(items)} invoices")


def kunder(co):
    hdr = ["Kundnummer", "Namn", "Organisationsnummer", "VAT-nummer", "Adress", "Postnummer", "Ort", "Land", "Valuta",
           "Betalningsvillkor", "Momstyp", "E-post faktura", "Telefon", "Er referens", "Prislista", "Aktiv"]
    out = [hdr]
    if co == "SE":
        for c in sorted([c for c in V.CUSTOMERS if c["company"] == "SE"], key=lambda c: int(c["id"])):
            land = {"SE": "Sverige", "DK": "Danmark", "FI": "Finland", "NO": "Norge"}[c["country"]]
            orgnr = c["vat"][2:8] + "-" + c["vat"][8:12] if c["country"] == "SE" else ""
            momstyp = {"SE": "SEVAT", "DK": "EUVAT", "FI": "EUVAT", "NO": "EXPORT"}[c["country"]]
            r = V.R("tel", c["id"])
            out.append([c["id"], c["name"], orgnr, c["vat"] if c["country"] != "SE" else c["vat"], c["street"], c["zip"], c["city"], land,
                        "SEK" if c["country"] == "SE" else "EUR", f"{c['terms_days']}", momstyp, c["ap_email"],
                        f"+46 {r.randint(31, 590)} {r.randint(100, 999)} {r.randint(10, 99)} {r.randint(10, 99)}" if c["country"] == "SE" else "",
                        c["contact"], "A" if c["tier"] == "A" else "STANDARD", "Ja"])
    for b in (["DE", "ES", "UK"] if co == "SE" else ["SE", "DE", "ES", "UK"]):
        c = CO[b]
        out.append([IC_CUSTNO[b], c["name"], "", c["vat"], c["street"], c["zip"], c["city"],
                    {"SE": "Sverige", "DE": "Tyskland", "ES": "Spanien", "UK": "Storbritannien"}[b], c["ccy"],
                    "60" if co == "SE" else "30", {"SE": "SEVAT", "DE": "EUREVERSEDVAT", "ES": "EUREVERSEDVAT", "UK": "EXPORT"}[b],
                    {"SE": "ekonomi@lindqvistgroup.se", "DE": "buchhaltung@lindqvist-group.de", "ES": "administracion@lindqvist.es",
                     "UK": "accounts@lindqvist.co.uk"}[b], c["phone"], "", "KONCERN-" + c["ccy"] if co == "SE" else "", "Ja"])
    p = folder(co, "Kunder.csv")
    D.write_text(p, D.csv_text(out, sep=";"), encoding="cp1252")
    return reg(p, "fortnox_kunder", co, note=f"{len(out) - 1} customers")


def leverantorer(co):
    hdr = ["Leverantörsnummer", "Namn", "Organisationsnummer", "VAT-nummer", "Adress", "Postnummer", "Ort", "Land", "Valuta",
           "Betalningsvillkor", "Bankgiro", "Plusgiro", "IBAN", "BIC", "Förvalt konto", "Aktiv"]
    out = [hdr]
    for sp in [s for s in V.SUPPLIERS if s["company"] == co]:
        r = V.R("supbank", sp["name"])
        land = {"SE": "Sverige", "DE": "Tyskland", "IT": "Italien", "FI": "Finland", "ES": "Spanien"}[sp["country"]]
        bg = f"{r.randint(100, 999)}-{r.randint(1000, 9999)}" if sp["country"] == "SE" else ""
        ib = "" if sp["country"] == "SE" else V.iban({"DE": "DE", "IT": "IT", "FI": "FI", "ES": "ES"}[sp["country"]],
                                                       {"DE": f"{r.randint(10000000, 99999999)}{r.randint(10 ** 9, 10 ** 10 - 1)}",
                                                        "IT": f"X0306909606100000{r.randint(100000, 999999)}",
                                                        "FI": f"{r.randint(10000000000000, 99999999999999)}",
                                                        "ES": f"2100{r.randint(1000, 9999)}{r.randint(10, 99)}{r.randint(10 ** 9, 10 ** 10 - 1)}"}[sp["country"]])
        acc = V.acct(co, "purch_dom" if sp["kind"] == "goods" and sp["country"] == "SE" else "purch_eu" if sp["kind"] == "goods" else sp["kind"])
        out.append([sp["id"], sp["name"], sp["vat"][2:8] + "-" + sp["vat"][8:12] if sp["country"] == "SE" else "", sp["vat"],
                    f"{['Industrigatan', 'Hamngatan', 'Via Torino', 'Teollisuuskatu', 'Polígono Landaben', 'Gewerbestraße'][r.randint(0, 5)]} {r.randint(1, 80)}",
                    "", "", land, sp["ccy"], str(sp["terms_days"]), bg, "", ib, "", acc, "Ja"])
    out.append(["9001", "Lindqvist Nordic Group AB", CO["NG"]["orgnr"], CO["NG"]["vat"], CO["NG"]["street"], CO["NG"]["zip"],
                CO["NG"]["city"], "Sverige", "SEK", "30", CO["NG"]["bankgiro"], "", "", "", "6992", "Ja"]) if co == "SE" else None
    p = folder(co, "Leverantörer.csv")
    D.write_text(p, D.csv_text(out, sep=";"), encoding="cp1252")
    return reg(p, "fortnox_leverantorer", co, note=f"{len(out) - 1} suppliers")


def reskontra(co):
    """Open customer and supplier items at 30 Nov 2026."""
    rows = [r for r in _sale_rows(co) if r["saldo"]]
    for s in SALES:   # open items invoiced before June
        if s["company"] == co and s["date"] < START and s["open_at_end"]:
            c = CUST[(co, s["customer"])]
            rows.append(dict(no=int(s["number"]), cust=s["customer"], name=c["name"], date=s["date"], due=s["due"], ccy=s["ccy"],
                             total=s["total"], saldo=s["open_at_end"]))
    for x in IC:
        if x["seller"] == co and x["date"] < START and x["kind"] != "dividend":
            settled = sum((p["amount"] for p in x["payments"] if p["date"] <= END), Z)
            if x["total"] - settled:
                rows.append(dict(no=int(x["number"]), cust=IC_CUSTNO[x["buyer"]], name=ic_name(x["buyer"]), date=x["date"],
                                 due=x["due"], ccy=x["ccy"], total=x["total"], saldo=x["total"] - settled))
    rows.sort(key=lambda r: (r["name"], r["no"]))
    me = END
    data = [[f"Kundreskontra per 2026-11-30 – {DB[co]}"], [],
            ["Kundnr", "Kund", "Fakturanr", "Fakturadatum", "Förfallodatum", "Dagar förfallen", "Valuta", "Fakturabelopp",
             "Saldo valuta", "Saldo SEK (kurs 2026-11-30)"]]
    for r in rows:
        sek = r["saldo"] if r["ccy"] == "SEK" else q(r["saldo"] * V.rate(me, r["ccy"]))
        data.append([r["cust"], r["name"], r["no"], r["date"], r["due"], max(0, (me - r["due"]).days), r["ccy"], r["total"], r["saldo"], sek])
    data.append([])
    data.append(["", "Summa", "", "", "", "", "", "", "", sum((x[9] for x in data[3:-1] if x), Z)])
    p = folder(co, "Kundreskontra 2026-11-30.xlsx")
    D.xlsx(p, [dict(name="Kundreskontra", rows=data, bold_rows=[0, 2, len(data) - 1], autofilter=True)],
           creator="Fortnox", when=dt.datetime(2026, 12, 7, 8, 50), date_fmt="YYYY-MM-DD")
    reg(p, "fortnox_kundreskontra", co)
    # suppliers
    sup = []
    for pch in PURCH:
        if pch["company"] == co and not pch["payments"] and pch["date"] <= END:
            sp = SUPP[(co, pch["supplier"])]
            sup.append([sp["id"], sp["name"], pch["number"], pch["date"], pch["due"], pch["ccy"], pch["total"],
                        pch["total"] if pch["ccy"] == "SEK" else q(pch["total"] * V.rate(me, pch["ccy"]))])
    for x in IC:
        if x["buyer"] == co and x["buyer_books"] and x["buyer_books"][0][0] <= END and not [p_ for p_ in x["payments"] if p_["date"] <= END]:
            sup.append(["9001", ic_name(x["seller"]), x["number"], x["date"], x["due"], x["ccy"], x["total"], x["total"]])
    sup.sort(key=lambda r: (r[1], r[3]))
    data = [[f"Leverantörsreskontra per 2026-11-30 – {DB[co]}"], [],
            ["Leverantörsnr", "Leverantör", "Fakturanr", "Fakturadatum", "Förfallodatum", "Valuta", "Saldo valuta", "Saldo SEK (kurs 2026-11-30)"]]
    data += sup + [[], ["", "Summa", "", "", "", "", "", sum((r[7] for r in sup), Z)]]
    p = folder(co, "Leverantörsreskontra 2026-11-30.xlsx")
    D.xlsx(p, [dict(name="Leverantörsreskontra", rows=data, bold_rows=[0, 2, len(data) - 1], autofilter=True)],
           creator="Fortnox", when=dt.datetime(2026, 12, 7, 8, 51), date_fmt="YYYY-MM-DD")
    return reg(p, "fortnox_leverantorsreskontra", co)


# ------------------------------------------------------------------ SIE4
def _sie_amt(x):
    return f"{x:.2f}"


def _sie_str(s):
    return '"' + str(s).replace('"', "'") + '"'


def sie4(co):
    c = CO[co]
    accts = sorted(V.ACCOUNT[co])
    ob = L.opening(co)
    lines = ["#FLAGGA 0", '#PROGRAM "Fortnox" 3.48.2', "#FORMAT PC8", f"#GEN {TODAY.strftime('%Y%m%d')} {_sie_str(person('lq03')['name'])}",
             "#SIETYP 4", f"#FNR {_sie_str(c['fortnox_db'] + '1987')}", f"#ORGNR {c['orgnr']}",
             f"#ADRESS {_sie_str('Ekonomiavdelningen')} {_sie_str(c['street'])} {_sie_str(c['zip'] + ' ' + c['city'])} {_sie_str(c['phone'])}",
             f"#FNAMN {_sie_str(c['name'])}", "#RAR 0 20260601 20270531", "#RAR -1 20250601 20260531", "#TAXAR 2027",
             "#OMFATTN 20261130", "#KPTYP BAS2024", "#VALUTA SEK"]
    for a in accts:
        lines.append(f"#KONTO {a} {_sie_str(V.ACCOUNT[co][a][0])}")
        lines.append(f"#KTYP {a} {'T' if a[0] == '1' else 'S' if a[0] == '2' else 'I' if a[0] == '3' or a.startswith('8') and False else 'K'}")
    for a in accts:
        if a[0] in "12":
            lines.append(f"#IB 0 {a} {_sie_amt(ob.get(a, Z))}")
    bal = L.balance(co, END)
    for a in accts:
        if a[0] in "12":
            lines.append(f"#UB 0 {a} {_sie_amt(bal.get(a, Z))}")
        elif bal.get(a):
            lines.append(f"#RES 0 {a} {_sie_amt(bal[a])}")
    vs = sorted(L.vouchers(co), key=lambda v: (v["series"], int(v["number"])))
    for v in vs:
        d = v["date"].strftime("%Y%m%d")
        lines.append(f"#VER {v['series']} {v['number']} {d} {_sie_str(v['text'][:80])} {d}")
        lines.append("{")
        for l in v["lines"]:
            lines.append(f"   #TRANS {l['account']} {{}} {_sie_amt(l['amount'])}")
        lines.append("}")
    p = folder(co, f"{c['fortnox_db']}_SIE4_20260601-20261130.se")
    D.write_text(p, "\r\n".join(lines) + "\r\n", encoding="cp437")
    return reg(p, "sie4", co, note=f"{len(vs)} vouchers")


# ------------------------------------------------------------------ monthly reports (PDF)
def _hdr(co, title, sub):
    return [D.P(f"{CO[co]['name']}", "b", S), D.P(f"Org.nr {CO[co]['orgnr']}", "s", S), D.Spacer(1, 3), D.P(title, "h1", S),
            D.P(sub, "s", S), D.Spacer(1, 6)]


def resultat_balans(co, y, m):
    me = V.month_end(y, m)
    m0 = dt.date(y, m, 1)
    mov = L.movements(co, m0, me)
    ytd = L.movements(co, START, me)
    ob = L.opening(co)
    # income statement
    rows = [["Konto", "Benämning", "Perioden", "Ackumulerat"]]
    for grp, rng in (("Rörelsens intäkter", "3"), ("Varuinköp", "4"), ("Övriga externa kostnader", "56"),
                     ("Personalkostnader, avskrivningar och kursdifferenser", "7"), ("Finansiella poster", "8")):
        accs = [a for a in sorted(set(mov) | set(ytd)) if a[0] in rng and L.is_pl(co, a) and (mov.get(a) or ytd.get(a))]
        if not accs:
            continue
        rows.append(["", grp.upper(), "", ""])
        for a in accs:
            rows.append([a, L.name(co, a), n_sv(-mov.get(a, Z)), n_sv(-ytd.get(a, Z))])
        rows.append(["", f"Summa {grp.lower()}", n_sv(-sum(mov.get(a, Z) for a in accs)), n_sv(-sum(ytd.get(a, Z) for a in accs))])
    res_m = -sum(x for a, x in mov.items() if L.is_pl(co, a))
    res_y = -sum(x for a, x in ytd.items() if L.is_pl(co, a))
    rows.append(["", "BERÄKNAT RESULTAT", n_sv(res_m), n_sv(res_y)])
    st = _hdr(co, "Resultatrapport", f"Räkenskapsår 2026-06-01 – 2027-05-31 · Period {m0} – {me} · Utskriven {TODAY}") + \
         [D.table(rows, [16 * D.mm, 92 * D.mm, 32 * D.mm, 32 * D.mm], right=(2, 3), font_size=7.4, S=S, grid=False)]
    p1 = folder(co, "Rapporter", f"Resultatrapport {y}-{m:02d}.pdf")
    D.build_pdf(p1, st, title="Resultatrapport", author=CO[co]["name"], creator="Fortnox", page_numbers="Sida {p}")
    reg(p1, "fortnox_resultatrapport", co, date=me)
    # balance sheet
    rows = [["Konto", "Benämning", "Ing. balans", "Perioden", "Utg. balans"]]
    for grp, rng in (("Tillgångar", "1"), ("Eget kapital och skulder", "2")):
        accs = [a for a in sorted(V.ACCOUNT[co]) if a[0] == rng and (ob.get(a) or ytd.get(a))]
        rows.append(["", grp.upper(), "", "", ""])
        for a in accs:
            rows.append([a, L.name(co, a), n_sv(ob.get(a, Z)), n_sv(ytd.get(a, Z)), n_sv(ob.get(a, Z) + ytd.get(a, Z))])
        rows.append(["", f"Summa {grp.lower()}", n_sv(sum(ob.get(a, Z) for a in accs)), n_sv(sum(ytd.get(a, Z) for a in accs)),
                     n_sv(sum(ob.get(a, Z) + ytd.get(a, Z) for a in accs))])
    rows.append(["", "BERÄKNAT RESULTAT", "", n_sv(-res_y), ""])
    st = _hdr(co, "Balansrapport", f"Räkenskapsår 2026-06-01 – 2027-05-31 · Period 2026-06-01 – {me} · Utskriven {TODAY}") + \
         [D.table(rows, [16 * D.mm, 76 * D.mm, 28 * D.mm, 28 * D.mm, 28 * D.mm], right=(2, 3, 4), font_size=7.2, S=S, grid=False)]
    p2 = folder(co, "Rapporter", f"Balansrapport {y}-{m:02d}.pdf")
    D.build_pdf(p2, st, title="Balansrapport", author=CO[co]["name"], creator="Fortnox", page_numbers="Sida {p}")
    return reg(p2, "fortnox_balansrapport", co, date=me)


def moms(co, y, m):
    """Momsdeklaration (the boxes of Skatteverket's form) and, for Sweden, the EU sales list."""
    me = V.month_end(y, m)
    mv = L.movements(co, dt.date(y, m, 1), me, skip=("VAT",))
    A = lambda r: V.acct(co, r)
    box = {}
    box["05"] = -mv.get(A("rev_dom"), Z) - (mv.get(A("mgmt_rev_dom"), Z) if co == "NG" else Z)
    box["10"] = -mv.get(A("vat_out"), Z)
    box["20"] = mv.get(A("purch_eu"), Z) if co == "SE" else Z
    box["30"] = -mv.get(A("vat_out_rc"), Z)
    box["35"] = -mv.get(A("rev_eu"), Z) - (mv.get(A("rev_ic"), Z) if co == "SE" else Z) + \
        sum(x for x in [] if x)
    box["36"] = -mv.get(A("rev_exp"), Z)
    box["39"] = -mv.get(A("mgmt_rev_eu"), Z) if co == "NG" else Z
    box["40"] = -mv.get(A("mgmt_rev_exp"), Z) if co == "NG" else Z
    if co == "SE":   # goods to the UK are exports, to DE/ES intra-EU supplies
        uk = sum((-l["amount"] for v in L.vouchers(co) if dt.date(y, m, 1) <= v["date"] <= me for l in v["lines"]
                  if l["account"] == A("rev_ic") and l["partner"] == "UK"), Z)
        box["35"] -= uk
        box["36"] += uk
    box["48"] = mv.get(A("vat_in"), Z) + mv.get(A("vat_in_rc"), Z)
    box["49"] = box["10"] + box["30"] - box["48"]
    rows = [["Ruta", "Beskrivning", "Belopp (kr)"]]
    labels = {"05": "Momspliktig försäljning som inte ingår i ruta 06, 07 eller 08", "10": "Utgående moms 25 %",
              "20": "Inköp av varor från ett annat EU-land", "30": "Utgående moms 25 % (på inköp i ruta 20–24)",
              "35": "Försäljning av varor till ett annat EU-land", "36": "Försäljning av varor utanför EU",
              "39": "Försäljning av tjänster till näringsidkare i annat EU-land enligt huvudregeln",
              "40": "Övrig försäljning av tjänster omsatta utanför Sverige", "48": "Ingående moms att dra av",
              "49": "Moms att betala eller få tillbaka"}
    for k in ("05", "10", "20", "30", "35", "36", "39", "40", "48", "49"):
        if box[k] or k in ("05", "10", "48", "49"):
            rows.append([k, labels[k], n_sv(q(box[k]), 0)])
    st = [D.P("Skatteverket", "b", S), D.P("Mervärdesskattedeklaration – kvittens", "h1", S),
          D.P(f"Redovisningsperiod {y}{m:02d} · {CO[co]['name']} · Momsreg.nr {CO[co]['vat']}", "n", S),
          D.P(f"Inlämnad via Fortnox {V.next_bd(dt.date(*V.add_months(y, m, 1), 12), 'SE')} · Underskriven av {person('lq02')['name']} (firmatecknare)", "s", S),
          D.Spacer(1, 8), D.table(rows, [14 * D.mm, 120 * D.mm, 34 * D.mm], right=(2,), font_size=8, S=S),
          D.Spacer(1, 6), D.P(f"Belopp att betala ska finnas på skattekontot senast {V.next_bd(dt.date(*V.add_months(y, m, 1), 26), 'SE')}.", "s", S)]
    p = folder(co, "Moms", f"Momsdeklaration {y}-{m:02d}.pdf")
    D.build_pdf(p, st, title=f"Momsdeklaration {y}{m:02d}", author="Skatteverket", creator="Fortnox")
    reg(p, "momsdeklaration", co, date=me, note=f"ruta 49 = {q(box['49'], 0)}")
    # EU sales list
    if co in ("SE", "NG"):
        per = defaultdict(lambda: [Z, Z])
        for v in L.vouchers(co):
            if dt.date(y, m, 1) <= v["date"] <= me:
                for l in v["lines"]:
                    if l["account"] in (A("rev_eu"), A("rev_ic"), A("mgmt_rev_eu")) and l["partner"] != "UK":
                        if l["partner"]:
                            vat = CO[l["partner"]]["vat"]
                        else:
                            vat = CUST[(co, v["cp"])]["vat"] if v["cp"] else ""
                        if not vat or vat.startswith("NO"):
                            continue
                        per[vat][0 if l["account"] != A("mgmt_rev_eu") else 1] -= l["amount"]
        rows = [["Köparens VAT-nummer", "Värde av varuleveranser", "Trepartshandel", "Värde av tjänster"]]
        for vat in sorted(per):
            g, t = per[vat]
            rows.append([vat, n_sv(q(g), 0) if g else "", "", n_sv(q(t), 0) if t else ""])
        st = [D.P("Skatteverket", "b", S), D.P("Periodisk sammanställning (SKV 5740)", "h1", S),
              D.P(f"Period {y}-{m:02d} · {CO[co]['name']} · {CO[co]['vat']}", "n", S), D.Spacer(1, 6),
              D.table(rows, [50 * D.mm, 42 * D.mm, 30 * D.mm, 40 * D.mm], right=(1, 3), font_size=8, S=S)]
        p = folder(co, "Moms", f"Periodisk sammanställning {y}-{m:02d}.pdf")
        D.build_pdf(p, st, title="Periodisk sammanställning", author="Skatteverket", creator="Fortnox")
        reg(p, "periodisk_sammanstallning", co, date=me)
    return p


def run(sample=False):
    n = 0
    for co in ("SE", "NG"):
        for f in (kundfakturor, leverantorsfakturor, kunder, leverantorer, reskontra, sie4):
            f(co)
            n += 1
        months = PERIOD[-1:] if sample else PERIOD
        for (y, m) in months:
            resultat_balans(co, y, m)
            n += 1
        for (y, m) in (PERIOD[-2:-1] if sample else PERIOD[:-1]):
            moms(co, y, m)
            n += 2
    return n
