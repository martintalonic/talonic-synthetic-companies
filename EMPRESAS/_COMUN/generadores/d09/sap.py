"""SAP S/4HANA exports of Lindqvist Deutschland GmbH (company code LQDE): customer and vendor line items (FBL5N/FBL1N
layouts), G/L journal (FAGLL03), monthly G/L balances (FS10N), master data, UStVA and ZM transmission protocols."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal

from .base import D, V, CO, CUST, SUPP, IC, Out, F_DE, n_de, d_de, q, Z, START, END, TODAY, PERIOD, MONATE, reg, ic_name
from . import ledger as L

S = D.styles(8, "Helvetica")


def V_fmt(s):
    return " ".join(s[i:i + 4] for i in range(0, len(s), 4))
IC_VENDOR = {"SE": "900010", "NG": "900001"}
IC_CUST = {"ES": "900030"}
TP = {"SE": "SE01", "NG": "NG01", "ES": "ES01", "UK": "UK01"}


def folder(*p):
    return Out.p(F_DE, "ERP - SAP", *p)


def _num(x):
    return float(x)


def _items(kind):
    """Customer (D) or vendor (K) line items from the journal: one row per line on the reconciliation accounts."""
    recon = {"D": ("140000", "141000"), "K": ("160000", "161000")}[kind]
    rows = []
    for v in L.vouchers("DE"):
        for l in v["lines"]:
            if l["account"] in recon:
                acc = l["cp"] or (IC_CUST.get(l["partner"]) if kind == "D" else IC_VENDOR.get(l["partner"]))
                rows.append(dict(v=v, l=l, acc=acc))
    return rows


def _clearing(rows):
    """Assign clearing documents: an invoice line and its payment share the payment's document number."""
    by_ref = defaultdict(list)
    for r in rows:
        by_ref[(r["acc"], r["v"]["ref"])].append(r)
    for k, rs in by_ref.items():
        if sum(r["l"]["amount"] for r in rs) == 0 and len(rs) > 1:
            pay = max(rs, key=lambda r: r["v"]["date"])
            for r in rs:
                r["clr"], r["clr_date"] = pay["v"]["number"], pay["v"]["date"]
    return rows


def posten(kind):
    rows = _clearing(_items(kind))
    rows.sort(key=lambda r: (r["acc"], r["v"]["date"], r["v"]["number"]))
    names = {}
    for c in V.CUSTOMERS:
        if c["company"] == "DE":
            names[c["id"]] = c["name"]
    for s in V.SUPPLIERS:
        if s["company"] == "DE":
            names[s["id"]] = s["name"]
    names.update({"900010": "Lindqvist Sverige AB", "900001": "Lindqvist Nordic Group AB", "900030": "Lindqvist Ibérica S.L."})
    hdr = ["Buchungskreis", "Konto", "Name 1", "Partnergesellschaft", "Zuordnung", "Belegnummer", "Belegart", "Belegdatum",
           "Buchungsdatum", "Nettofälligkeit", "Betrag in Hauswährung", "Hauswährung", "Betrag in Belegwährung", "Belegwährung",
           "Ausgleichsbeleg", "Ausgleichsdatum", "Referenz", "Text"]
    out = [hdr]
    for r in rows:
        v, l = r["v"], r["l"]
        x = next((i for i in IC if i["id"] == v["ref"]), None)
        refno = x["number"] if x else v["ref"]
        due = ""
        if v["series"] in ("DR", "KR", "DG", "KG"):
            if x:
                due = x["due"]
            else:
                due = v["date"] + dt.timedelta(days=30)
        out.append(["LQDE", r["acc"], names.get(r["acc"], ""), TP.get(l["partner"], ""), refno, v["number"], v["series"],
                    x["date"] if x and v["series"] in ("KR", "KG") else v["date"], v["date"], due, _num(l["amount"]), "EUR",
                    _num(l["amount"]), "EUR", r.get("clr", ""), r.get("clr_date", ""), refno, v["text"][:50]])
    name = "Debitorenposten FBL5N LQDE 01.06.2026-30.11.2026.xlsx" if kind == "D" else "Kreditorenposten FBL1N LQDE 01.06.2026-30.11.2026.xlsx"
    p = folder(name)
    D.xlsx(p, [dict(name="Posten", rows=out, autofilter=True)], creator="SAP", when=dt.datetime(2026, 12, 7, 9, 5),
           date_fmt="DD.MM.YYYY", num_fmt="#,##0.00")
    return reg(p, "sap_" + ("debitorenposten" if kind == "D" else "kreditorenposten"), "DE", note=f"{len(out) - 1} items")


def hauptbuch():
    hdr = ["Buchungskreis", "Sachkonto", "Kurztext Sachkonto", "Belegnummer", "Belegart", "Buchungsdatum", "Belegdatum",
           "Position", "Soll/Haben", "Betrag in Hauswährung", "Hauswährung", "Partnergesellschaft", "Debitor", "Kreditor",
           "Steuerkennzeichen", "Text", "Referenz", "Geschäftsjahr", "Periode"]
    out = [hdr]
    for v in sorted(L.vouchers("DE"), key=lambda v: (v["date"], v["series"], v["number"])):
        per = (v["date"].month - 6) % 12 + 1
        for i, l in enumerate(v["lines"], 1):
            sk = {"800000": "A1", "800100": "A0", "800500": "A0", "540000": "V1", "540100": "VE", "540500": "VE", "476000": "VR"}.get(l["account"], "")
            deb = l["cp"] if l["account"] == "140000" else (IC_CUST.get(l["partner"], "") if l["account"] == "141000" else "")
            kre = l["cp"] if l["account"] == "160000" else (IC_VENDOR.get(l["partner"], "") if l["account"] == "161000" else "")
            out.append(["LQDE", l["account"], V.ACCOUNT["DE"][l["account"]][0][:20], v["number"], v["series"], v["date"], v["date"],
                        f"{i:03d}", "S" if l["amount"] > 0 else "H", _num(l["amount"]), "EUR", TP.get(l["partner"], ""), deb, kre, sk,
                        v["text"][:50], v["ref"] if not v["ref"].startswith("IC") else next(x["number"] for x in IC if x["id"] == v["ref"]),
                        "2026", per])
    p = folder("Hauptbuch Einzelposten FAGLL03 LQDE GJ2026 Periode 01-06.xlsx")
    D.xlsx(p, [dict(name="Hauptbuch", rows=out, autofilter=True)], creator="SAP", when=dt.datetime(2026, 12, 7, 9, 12),
           date_fmt="DD.MM.YYYY", num_fmt="#,##0.00")
    return reg(p, "sap_hauptbuch", "DE", note=f"{len(out) - 1} lines")


def salden(y, m):
    me = V.month_end(y, m)
    per = (m - 6) % 12 + 1
    ob = L.opening("DE")
    mov = L.movements("DE", dt.date(y, m, 1), me)
    ytd = L.movements("DE", START, me)
    out = [["Sachkontensalden – Buchungskreis LQDE – Geschäftsjahr 2026 (01.06.2026–31.05.2027) – Periode %02d (%s %d)" % (per, MONATE[m], y)],
           [], ["Sachkonto", "Bezeichnung", "Saldovortrag", "Soll Periode", "Haben Periode", "Saldo Periode", "Kumulierter Saldo"]]
    for a in sorted(V.ACCOUNT["DE"]):
        o = Z if L.is_pl("DE", a) else ob.get(a, Z)
        deb = sum((l["amount"] for v in L.vouchers("DE") if dt.date(y, m, 1) <= v["date"] <= me for l in v["lines"]
                   if l["account"] == a and l["amount"] > 0), Z)
        cre = mov.get(a, Z) - deb
        cum = o + ytd.get(a, Z)
        if o or mov.get(a) or cum:
            out.append([a, V.ACCOUNT["DE"][a][0], _num(o), _num(deb), _num(-cre), _num(mov.get(a, Z)), _num(cum)])
    out.append([])
    out.append(["", "Summe", 0.0, 0.0, 0.0, _num(sum(mov.values())), _num(sum(ob.get(a, Z) if not L.is_pl("DE", a) else Z for a in ob) + sum(ytd.values()))])
    p = folder("Sachkontensalden", f"Saldenliste LQDE {y}-{m:02d}.xlsx")
    D.xlsx(p, [dict(name=f"Periode {per:02d}", rows=out, bold_rows=[0, 2, len(out) - 1])], creator="SAP",
           when=dt.datetime(*V.add_months(y, m, 1), 8, 9, 30) if (y, m) != (2026, 11) else dt.datetime(2026, 12, 7, 9, 20), date_fmt="DD.MM.YYYY")
    return reg(p, "sap_saldenliste", "DE", date=me)


def stammdaten():
    out = [["Debitor", "Name 1", "Straße", "Postleitzahl", "Ort", "Land", "USt-IdNr.", "Zahlungsbedingung", "Abstimmkonto",
            "Partnergesellschaft", "E-Mail", "Ansprechpartner"]]
    for c in sorted([c for c in V.CUSTOMERS if c["company"] == "DE"], key=lambda c: c["id"]):
        out.append([c["id"], c["name"], c["street"], c["zip"], c["city"], c["country"].replace("GB", "UK"), c["vat"], "ZB30",
                    "140000", "", c["ap_email"], c["contact"]])
    out.append(["900030", "Lindqvist Ibérica S.L.", CO["ES"]["street"], CO["ES"]["zip"], CO["ES"]["city"], "ES", CO["ES"]["vat"],
                "ZB60", "141000", "ES01", "administracion@lindqvist.es", "Carmen Ruiz"])
    p = folder("Stammdaten", "Debitoren Stammdaten LQDE.xlsx")
    D.xlsx(p, [dict(name="KNA1", rows=out, autofilter=True)], creator="SAP", when=dt.datetime(2026, 12, 7, 9, 25))
    reg(p, "sap_debitoren_stamm", "DE")
    out = [["Kreditor", "Name 1", "Land", "USt-IdNr.", "Währung", "Zahlungsbedingung", "Abstimmkonto", "Partnergesellschaft",
            "IBAN", "Zahlweg"]]
    for s in [s for s in V.SUPPLIERS if s["company"] == "DE"]:
        r = V.R("ibande", s["name"])
        out.append([s["id"], s["name"], s["country"], s["vat"], s["ccy"], "ZB30" if s["terms_days"] == 30 else "ZB45", "160000", "",
                    V_fmt(V.iban("DE", f"{r.randint(20000000, 29999999)}{r.randint(10 ** 9, 10 ** 10 - 1)}")), "U"])
    out.append(["900010", "Lindqvist Sverige AB", "SE", CO["SE"]["vat"], "EUR", "ZB60", "161000", "SE01", CO["SE"]["iban"], "U"])
    out.append(["900001", "Lindqvist Nordic Group AB", "SE", CO["NG"]["vat"], "EUR", "ZB30", "161000", "NG01", CO["NG"]["iban"], "U"])
    # the old address Sweden still uses for one invoice (trap T02) is in the vendor's contact data
    p = folder("Stammdaten", "Kreditoren Stammdaten LQDE.xlsx")
    D.xlsx(p, [dict(name="LFA1", rows=out, autofilter=True)], creator="SAP", when=dt.datetime(2026, 12, 7, 9, 26))
    return reg(p, "sap_kreditoren_stamm", "DE")


def ustva(y, m):
    """Umsatzsteuer-Voranmeldung (ELSTER transmission protocol) from the posted VAT accounts."""
    me = V.month_end(y, m)
    mv = L.movements("DE", dt.date(y, m, 1), me, skip=("VAT",))
    k81 = -mv.get("800000", Z)
    k41 = -mv.get("800100", Z) - mv.get("800500", Z)
    k43 = -mv.get("800200", Z)
    ige = sum((l["amount"] for v in L.vouchers("DE") if dt.date(y, m, 1) <= v["date"] <= me for l in v["lines"]
               if l["account"] in ("540100", "540500")), Z)
    p13b = sum((l["amount"] for v in L.vouchers("DE") if dt.date(y, m, 1) <= v["date"] <= me for l in v["lines"]
                if l["account"] == "476000"), Z)
    rows = [["Kz.", "Bezeichnung", "Bemessungsgrundlage", "Steuer"],
            ["81", "Steuerpflichtige Umsätze zum Steuersatz von 19 %", n_de(q(k81, 0), 0), n_de(-mv.get("175000", Z))],
            ["41", "Innergemeinschaftliche Lieferungen an Abnehmer mit USt-IdNr.", n_de(q(k41, 0), 0), ""],
            ["43", "Weitere steuerfreie Umsätze mit Vorsteuerabzug (Ausfuhr)", n_de(q(k43, 0), 0), ""],
            ["89", "Steuerpflichtige innergemeinschaftliche Erwerbe 19 %", n_de(q(ige, 0), 0), n_de(q(ige * Decimal("0.19")))],
            ["46", "Sonstige Leistungen eines im übrigen Gemeinschaftsgebiet ansässigen Unternehmers (§ 13b Abs. 1 UStG)", n_de(q(p13b, 0), 0), n_de(q(p13b * Decimal("0.19")))],
            ["66", "Vorsteuerbeträge aus Rechnungen von anderen Unternehmern", "", n_de(mv.get("154000", Z))],
            ["61", "Vorsteuerbeträge aus dem innergemeinschaftlichen Erwerb", "", n_de(q(ige * Decimal("0.19")))],
            ["67", "Vorsteuerbeträge aus Leistungen im Sinne des § 13b UStG", "", n_de(q(p13b * Decimal("0.19")))]]
    zahl = -(mv.get("175000", Z) + mv.get("175100", Z) + mv.get("154000", Z) + mv.get("154100", Z))
    rows.append(["83", "Verbleibende Umsatzsteuer-Vorauszahlung", "", n_de(zahl)])
    st = [D.P("ELSTER – Übertragungsprotokoll", "h1", S), D.P(f"Umsatzsteuer-Voranmeldung {MONATE[m]} {y}", "h2", S),
          D.kv_table([("Steuernummer", CO["DE"]["stnr"]), ("Finanzamt", "Hamburg-Mitte"), ("Unternehmer", CO["DE"]["name"]),
                      ("Dauerfristverlängerung", "ja"), ("Übermittelt am", d_de(V.next_bd(dt.date(*V.add_months(y, m, 2), 8), "DE"))),
                      ("Transferticket", f"et{V.R('elster', y, m).randint(10 ** 15, 10 ** 16 - 1)}")], [50 * D.mm, 90 * D.mm], S=S),
          D.Spacer(1, 6), D.table(rows, [12 * D.mm, 108 * D.mm, 26 * D.mm, 26 * D.mm], right=(2, 3), font_size=7.6, S=S),
          D.Spacer(1, 6), D.P("Die Vorauszahlung wird per SEPA-Lastschrift eingezogen.", "s", S)]
    p = folder("Umsatzsteuer", f"UStVA {y}-{m:02d} Übertragungsprotokoll.pdf")
    D.build_pdf(p, st, title=f"UStVA {m:02d}/{y}", author="ELSTER", creator="SAP Advanced Compliance Reporting")
    return reg(p, "ustva", "DE", date=me, note=f"Kz 83 = {zahl}")


def zm(y, m):
    me = V.month_end(y, m)
    per = defaultdict(lambda: [Z, Z])
    for v in L.vouchers("DE"):
        if dt.date(y, m, 1) <= v["date"] <= me:
            for l in v["lines"]:
                if l["account"] in ("800100", "800500"):
                    vat = CO[l["partner"]]["vat"] if l["partner"] else CUST[("DE", v["cp"])]["vat"]
                    per[vat][0] -= l["amount"]
    rows = [["Lfd. Nr.", "USt-IdNr. des Erwerbers", "Summe der Bemessungsgrundlagen (EUR)", "Art der Leistung"]]
    for i, vat in enumerate(sorted(per), 1):
        rows.append([str(i), vat, n_de(q(per[vat][0], 0), 0), "L (Lieferung)"])
    st = [D.P("Bundeszentralamt für Steuern – Zusammenfassende Meldung", "h2", S),
          D.P(f"Meldezeitraum {MONATE[m]} {y} · {CO['DE']['name']} · {CO['DE']['vat']}", "n", S), D.Spacer(1, 6),
          D.table(rows, [16 * D.mm, 48 * D.mm, 56 * D.mm, 40 * D.mm], right=(2,), font_size=8, S=S)]
    p = folder("Umsatzsteuer", f"ZM {y}-{m:02d}.pdf")
    D.build_pdf(p, st, title=f"ZM {m:02d}/{y}", author="BZSt", creator="SAP Advanced Compliance Reporting")
    return reg(p, "zm", "DE", date=me)


def run(sample=False):
    posten("D")
    posten("K")
    hauptbuch()
    stammdaten()
    for (y, m) in (PERIOD[-1:] if sample else PERIOD):
        salden(y, m)
    for (y, m) in (PERIOD[3:4] if sample else PERIOD[:-2]):   # Dauerfristverlängerung: October is filed on 10 Dec
        ustva(y, m)
        zm(y, m)
    return True
