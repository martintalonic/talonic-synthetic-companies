"""Exact Online exports: grootboekmutaties 2026, debiteuren, crediteuren, verkoopboek, inkoopboek, openstaande posten
per month end (Jun-Nov 2026), btw-aangifte and ICP-opgaaf Q2 and Q3 2026 (PDF)."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal

from reportlab.lib.units import mm
from reportlab.platypus import Spacer

from .base import (D, CUST, DEBTORS, CREDITORS, SALES, PURCH, JOURNAL, OPEN_ITEMS, BTW, EMP, R, dd, money, out,
                   d_nl, MAAND, pname)

FOLDER = "Contabilidad - Exact Online"
JOURNALS = {"20": "Domstad Bank", "21": "Stripe", "60": "Inkoopboek", "70": "Verkoopboek", "90": "Memoriaal"}
COUNTRY = {"NL": "Nederland", "BE": "België", "DE": "Duitsland", "AT": "Oostenrijk", "IE": "Ierland",
           "AU": "Australië", "US": "Verenigde Staten"}
VATCODE = {"1": "Verkopen hoog 21%", "5": "Diensten binnen EU (verlegd)", "2": "Inkopen hoog 21%",
           "6": "Diensten uit EU (verlegd)", "7": "Diensten buiten EU (verlegd)", "0": "Geen btw"}
WHEN = dt.datetime(2026, 12, 7, 10, 12)
CREATOR = "Ruben Janssen"


def D2(x):
    return money(x)


def grootboek():
    hdr = ["Dagboek", "Omschrijving dagboek", "Boekstuknummer", "Datum", "Boekjaar", "Periode", "Grootboekrekening",
           "Omschrijving grootboekrekening", "Relatiecode", "Relatie", "Omschrijving", "Onze ref.", "Uw ref.",
           "Debet", "Credit", "Btw-code", "Valuta"]
    rows = [hdr]
    for j in JOURNAL:
        rows.append([j["journal"], "Beginbalans" if j["entry"] == "26900000" else JOURNALS[j["journal"]],
                     j["entry"], dd(j["date"]), 2026, int(j["period"]), j["gl"], j["gl_name"], j["relation"] or None,
                     j["relation_name"] or None, j["description"], j["invoice"] or None, j["your_ref"] or None,
                     D2(j["debit"]) if D2(j["debit"]) else None, D2(j["credit"]) if D2(j["credit"]) else None,
                     j["vat_code"] or None, "EUR"])
    path = out(FOLDER, "Grootboekmutaties 2026 (t-m nov).xlsx")
    D.xlsx(path, [dict(name="Grootboekmutaties", rows=rows, autofilter=True)], creator=CREATOR, when=WHEN,
           date_fmt="DD-MM-YYYY", num_fmt="#,##0.00")
    return path


def debiteuren():
    hdr = ["Code", "Naam", "Adres", "Postcode", "Plaats", "Land", "E-mail", "Btw-nummer", "KvK-nummer", "IBAN",
           "Betalingsconditie", "Aangemaakt op", "Status"]
    rows = [hdr]
    for d in DEBTORS:
        rows.append([int(d["code"]), d["name"], d["street"], d["postcode"], d["city"], COUNTRY[d["country"]], d["email"],
                     d["vat_id"], d["kvk"] or None, d["iban"], d["terms"], dd(d["created"]),
                     "Actief" if not d["blocked"] or d["blocked"] == "false" else "Geblokkeerd"])
    path = out(FOLDER, "Debiteuren export 07-12-2026.xlsx")
    D.xlsx(path, [dict(name="Debiteuren", rows=rows, autofilter=True)], creator=CREATOR, when=WHEN, date_fmt="DD-MM-YYYY")
    return path


def crediteuren():
    hdr = ["Code", "Naam", "Land", "Btw-situatie", "Standaard grootboekrekening", "Omschrijving"]
    rows = [hdr]
    for c in CREDITORS:
        rows.append([int(c["code"]), c["name"], COUNTRY[c["country"]],
                     {"nl21": "Binnenland", "eu": "Binnen EU (verlegd)", "non-eu": "Buiten EU (verlegd)",
                      "none": "Vrijgesteld"}[c["vat_mode"]], int(c["gl"]), c["description"]])
    path = out(FOLDER, "Crediteuren export 07-12-2026.xlsx")
    D.xlsx(path, [dict(name="Crediteuren", rows=rows, autofilter=True)], creator=CREATOR, when=WHEN)
    return path


def verkoopboek():
    hdr = ["Factuurnummer", "Factuurdatum", "Debiteur", "Naam", "Omschrijving", "Uw ref.", "Bedrag excl. btw", "Btw",
           "Bedrag incl. btw", "Btw-code", "Vervaldatum"]
    rows = [hdr]
    for s in SALES:
        if not s["date"].startswith("2026"):
            continue
        rows.append([int(s["exact_no"]), dd(s["date"]), int(s["debtor"]), s["debtor_name"], s["description"],
                     s["stripe_number"], D2(s["net"]), D2(s["vat"]), D2(s["total"]), s["vat_code"], dd(s["due"])])
    tot = [None, None, None, "Totaal", None, None, sum((r[6] for r in rows[1:]), Decimal(0)),
           sum((r[7] for r in rows[1:]), Decimal(0)), sum((r[8] for r in rows[1:]), Decimal(0)), None, None]
    rows.append(tot)
    path = out(FOLDER, "Verkoopboek 2026.xlsx")
    D.xlsx(path, [dict(name="Verkoopboek 2026", rows=rows, autofilter=True, bold_rows=[0, len(rows) - 1])],
           creator=CREATOR, when=WHEN, date_fmt="DD-MM-YYYY")
    return path


def inkoopboek():
    hdr = ["Boekstuknummer", "Factuurdatum", "Crediteur", "Naam", "Factuurnummer leverancier", "Omschrijving",
           "Grootboekrekening", "Bedrag excl. btw", "Btw", "Btw verlegd", "Bedrag incl. btw", "Btw-code",
           "Vervaldatum", "Betaald op"]
    rows = [hdr]
    for p in PURCH:
        if not p["date"].startswith("2026"):
            continue
        vc = {"nl21": "2", "eu": "6", "non-eu": "7", "none": "0"}[p["vat_mode"]]
        rows.append([p["exact_entry"], dd(p["date"]), int(p["supplier"]), p["supplier_name"], p["invoice_no"],
                     p["description"], int(p["gl"]), D2(p["net"]), D2(p["vat"]), D2(p["reverse_charge_vat"]),
                     D2(p["total"]), vc, dd(p["due"]), dd(p["paid"]) if p["paid"] else None])
    path = out(FOLDER, "Inkoopboek 2026.xlsx")
    D.xlsx(path, [dict(name="Inkoopboek", rows=rows, autofilter=True)], creator=CREATOR, when=WHEN,
           date_fmt="DD-MM-YYYY")
    return path


OP_NAMES = {"2026-06": "Openstaande posten debiteuren 30-06-2026.xlsx",
            "2026-07": "OP debiteuren per 31-07-2026.xlsx",
            "2026-08": "Openstaande posten debiteuren 31-08-2026.xlsx",
            "2026-09": "Openstaande posten debiteuren 30-09-2026 (na Waalhaven).xlsx",
            "2026-10": "OP debiteuren 31-10-2026.xlsx",
            "2026-11": "Openstaande posten debiteuren 30-11-2026.xlsx"}


def openstaande_posten():
    paths = []
    for month, name in OP_NAMES.items():
        y, m = map(int, month.split("-"))
        items = [o for o in OPEN_ITEMS if o["month"] == month]
        rows = [[f"Openstaande posten debiteuren per {d_nl(dt.date(y, m, 1) + dt.timedelta(days=31) - dt.timedelta(days=(dt.date(y, m, 1) + dt.timedelta(days=31)).day))}"],
                [f"{EMP['legal_name']} - administratie 1"], [],
                ["Debiteur", "Naam", "Factuurnummer", "Factuurdatum", "Vervaldatum", "Uw ref.", "Bedrag",
                 "Openstaand", "Niet vervallen", "0-30", "31-60", "61-90", "> 90"]]
        by = defaultdict(list)
        for o in items:
            by[o["debtor"]].append(o)
        grand = Decimal(0)
        bold = [0, 3]
        for deb in sorted(by, key=int):
            sub = Decimal(0)
            for o in by[deb]:
                op = D2(o["open"])
                days = int(o["days_overdue"])
                buckets = [None] * 5
                k = 0 if days == 0 else 1 if days <= 30 else 2 if days <= 60 else 3 if days <= 90 else 4
                buckets[k] = op
                rows.append([int(deb), o["debtor_name"], o["exact_no"] if not o["exact_no"].startswith("BET") else
                             "Betaling", dd(o["date"]), dd(o["due"]), o["stripe"] or None,
                             D2(o["amount"]) if not o["exact_no"].startswith("BET") else None, op] + buckets)
                sub += op
            rows.append([None, f"Totaal {by[deb][0]['debtor_name']}", None, None, None, None, None, sub] + [None] * 5)
            bold.append(len(rows) - 1)
            grand += sub
        rows.append([None, "Totaal", None, None, None, None, None, grand] + [None] * 5)
        bold.append(len(rows) - 1)
        path = out(FOLDER, "Openstaande posten", name)
        D.xlsx(path, [dict(name="Openstaande posten", rows=rows, bold_rows=bold, header_fill="D9E1F2", freeze="A5")],
               creator=CREATOR if month != "2026-07" else "Sophie Brouwer", when=dt.datetime(y, m, 1) + dt.timedelta(days=33),
               date_fmt="DD-MM-YYYY")
        paths.append(path)
    return paths


# ---------------------------------------------------------------- VAT return (Exact print) and ICP
def btw_pdf(b):
    S = D.ST
    y = int(b["quarter"][:4])
    q = int(b["quarter"][-1])
    qs, qe = dd(b["period_start"]), dd(b["period_end"])
    eur = lambda x: D.num(int(x), 0)  # noqa: E731
    story = [D.P("Btw-aangifte", "h1"),
             D.P(f"{EMP['legal_name']} · administratie 1 · Btw-nummer {EMP['vat_id']}", "n"),
             D.P(f"Tijdvak: {q}e kwartaal {y} ({d_nl(qs)} t/m {d_nl(qe)})", "n"), Spacer(1, 4 * mm)]
    rows = [["Rubriek", "Omschrijving", "Omzet", "Omzetbelasting"],
            ["", "1. Prestaties binnenland", "", ""],
            ["1a", "Leveringen/diensten belast met hoog tarief", eur(b["r1a_turnover"]), eur(b["r1a_vat"])],
            ["1b", "Leveringen/diensten belast met laag tarief", "0", "0"],
            ["1c", "Leveringen/diensten belast met overige tarieven, behalve 0%", "0", "0"],
            ["1d", "Privégebruik", "0", "0"],
            ["1e", "Leveringen/diensten belast met 0% of niet bij u belast", "0", ""],
            ["", "2. Verleggingsregelingen binnenland", "", ""],
            ["2a", "Leveringen/diensten waarbij de omzetbelasting naar u is verlegd", "0", "0"],
            ["", "3. Prestaties naar of in het buitenland", "", ""],
            ["3a", "Leveringen naar landen buiten de EU (uitvoer)", "0", ""],
            ["3b", "Leveringen naar of diensten in landen binnen de EU", eur(b["r3b_turnover"]), ""],
            ["3c", "Installatie/afstandsverkopen binnen de EU", "0", ""],
            ["", "4. Prestaties vanuit het buitenland aan u verricht", "", ""],
            ["4a", "Leveringen/diensten uit landen buiten de EU", eur(b["r4a_turnover"]), eur(b["r4a_vat"])],
            ["4b", "Leveringen/diensten uit landen binnen de EU", eur(b["r4b_turnover"]), eur(b["r4b_vat"])],
            ["", "5. Voorbelasting, kleineondernemersregeling, schatting en totaal", "", ""],
            ["5a", "Verschuldigde omzetbelasting (rubrieken 1a t/m 4b)", "", eur(b["r5a"])],
            ["5b", "Voorbelasting", "", eur(b["r5b"])],
            ["5c", "Subtotaal (rubriek 5a min 5b)", "", eur(b["r5g"])],
            ["5d", "Vermindering volgens de kleineondernemersregeling", "", "0"],
            ["5e", "Schatting vorige tijdvak(ken)", "", "0"],
            ["5f", "Schatting deze aangifte", "", "0"],
            ["5g", "Totaal te betalen", "", eur(b["r5g"])]]
    bold = [0, 1, 7, 9, 13, 16, len(rows) - 1]
    story.append(D.table(rows, [16 * mm, 104 * mm, 26 * mm, 28 * mm], right=(2, 3), bold_rows=bold, font_size=8.2))
    story += [Spacer(1, 6 * mm),
              D.kv_table([("Te betalen", f"€ {D.num(int(b['r5g']), 0)}"),
                          ("Betalingskenmerk", b["kenmerk"].replace(".", " ")),
                          ("Uiterste betaaldatum", d_nl(dd(b["paid"]))),
                          ("Ingediend op", f"{d_nl(dd(b['filed']))} 16:{R('btwt', b['quarter']).randint(10, 59)} door R. Janssen"),
                          ("Status", "Verwerkt door Belastingdienst (ontvangstbevestiging ontvangen)"),
                          ("Gecontroleerd door", "Van Houten & Brink Accountants, mr. drs. P.A. Brink RB")],
                         [45 * mm, 120 * mm], font_size=8.5),
              Spacer(1, 6 * mm),
              D.P("Bedragen in hele euro's. De omzetbelasting op de rubrieken 1 t/m 4 is naar beneden afgerond, de "
                  "voorbelasting naar boven. Dit overzicht is afgedrukt vanuit Exact Online (Btw-aangifte > Ingediend).",
                  "s")]
    path = out(FOLDER, "Btw", f"Btw-aangifte {y} Q{q}.pdf")
    D.build_pdf(path, story, title=f"Btw-aangifte {y} Q{q}", author="Ruben Janssen", creator="Exact Online",
                page_numbers="Pagina {p} van {n}")
    return path


def icp_pdf(b):
    y = int(b["quarter"][:4])
    q = int(b["quarter"][-1])
    qs, qe = dd(b["period_start"]), dd(b["period_end"])
    deb = {d["code"]: d for d in DEBTORS}
    tot = defaultdict(lambda: Decimal(0))
    for s in SALES:
        if s["vat_code"] == "5" and qs <= dd(s["date"]) <= qe:
            tot[s["debtor"]] += Decimal(s["net"])
    rows = [["Land", "Btw-identificatienummer", "Naam", "Bedrag diensten"]]
    for code in sorted(tot, key=lambda c: (deb[c]["country"], deb[c]["vat_id"])):
        d = deb[code]
        rows.append([d["country"], d["vat_id"][2:], d["name"], D.num(int(tot[code]), 0)])
    rows.append(["", "", "Totaal", D.num(sum(int(v) for v in tot.values()), 0)])
    story = [D.P("Opgaaf intracommunautaire prestaties (ICP)", "h1"),
             D.P(f"{EMP['legal_name']} · {EMP['vat_id']} · {q}e kwartaal {y} ({d_nl(qs)} t/m {d_nl(qe)})", "n"),
             Spacer(1, 4 * mm),
             D.table(rows, [16 * mm, 45 * mm, 85 * mm, 28 * mm], right=(3,), bold_rows=[len(rows) - 1]),
             Spacer(1, 4 * mm),
             D.P(f"Ingediend op {d_nl(dd(b['filed']))} samen met de btw-aangifte. Alleen diensten (rubriek 3b).", "s")]
    path = out(FOLDER, "Btw", f"ICP-opgaaf {y} Q{q}.pdf")
    D.build_pdf(path, story, title=f"ICP-opgaaf {y} Q{q}", author="Ruben Janssen", creator="Exact Online",
                page_numbers="Pagina {p} van {n}")
    return path


def run():
    paths = [grootboek(), debiteuren(), crediteuren(), verkoopboek(), inkoopboek()] + openstaande_posten()
    for b in BTW:
        if b["quarter"] in ("2026-Q2", "2026-Q3"):
            paths += [btw_pdf(b), icp_pdf(b)]
    return paths
