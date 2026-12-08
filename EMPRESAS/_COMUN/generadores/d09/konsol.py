"""Erik Johansson's monthly consolidation workbook (Excel on SharePoint): rates, each company's trial balance mapped to
the group chart, translation to SEK, IC matrix, eliminations, consolidated P&L and balance sheet. Values, not formulas.
October uses September's GBP closing rate (T11); November eliminates Germany's IC payable with October's figure (T12)."""
import datetime as dt
from decimal import Decimal

from .base import D, V, CO, Out, F_SE, q, Z, PERIOD, MAN_SV, reg, ic_name, n_sv

G = V.GROUP


def folder(*p):
    return Out.p(F_SE, "Konsolidering - Excel", *p)


def _f(x):
    return float(q(x)) if isinstance(x, Decimal) else x


def workbook(y, m, version=""):
    key = f"{y}-{m:02d}"
    gbp_over = V.m_close(2026, 9, "GBP") if (y, m) == (2026, 10) else None
    stale = V.consolidate(2026, 10)["ent"]["DE"][1].get(("2460", "SE"), Z) if (y, m) == (2026, 11) else None
    c = V.consolidate(y, m, gbp_close_override=gbp_over, stale_de_ic=stale)
    sheets = []
    status = [["Koncernkonsolidering Lindqvist Nordic Group", ""], ["Period", key], ["Räkenskapsår", "2026-06-01 – 2027-05-31"],
              ["Upprättad av", "Erik Johansson"], ["Status", "Utkast – inväntar ES" if (y, m) == (2026, 11) else "Klar, skickad till KA"],
              ["Senast uppdaterad", (dt.date(*V.add_months(y, m, 1), 10) if (y, m) != (2026, 11) else dt.date(2026, 12, 7)).isoformat()], [],
              ["Underlag", ""], ["NG, SE", "Fortnox, balansrapport per bolag (SIE-import)"], ["DE", "SAP Saldenliste från Claudia"],
              ["UK", "Sage trial balance + management accounts (Amy)"], ["ES", "Sumas y saldos (PDF från Carmen), inmatad manuellt"]]
    sheets.append(dict(name="Status", rows=status, bold_rows=[0]))
    eur_c, gbp_c = V.m_close(y, m, "EUR"), (gbp_over or V.m_close(y, m, "GBP"))
    kurser = [["Valuta", "Snittkurs " + key, "Balansdagskurs " + key, "Källa"],
              ["EUR", _f(V.m_avg(y, m, "EUR")), float(eur_c), "Kattegatt Bank fixing"], ["GBP", _f(V.m_avg(y, m, "GBP")), float(gbp_c), "Kattegatt Bank fixing"], [],
              ["Snittkurser hittills under räkenskapsåret"], ["Månad", "EUR", "GBP"]]
    for (yy, mm) in PERIOD:
        if (yy, mm) <= (y, m):
            kurser.append([f"{yy}-{mm:02d}", float(V.m_avg(yy, mm, "EUR")), float(V.m_avg(yy, mm, "GBP"))])
    sheets.append(dict(name="Kurser", rows=kurser, formats={1: "0.0000", 2: "0.0000"}))
    for co in ("NG", "SE", "DE", "ES", "UK"):
        loc, sek = c["ent"][co]
        rows = [[f"{ic_name(co)} – rapporteringspaket {key}", "", "", "", ""], [],
                ["Koncernkonto", "Benämning", "Motpart", f"Belopp {CO[co]['ccy']}", "Belopp SEK"]]
        keys = sorted(set(loc) | set(sek), key=lambda k: (k[0], k[1]))
        for k in keys:
            g, p = k
            if not (loc.get(k) or sek.get(k)):
                continue
            label = V.GROUP_NAME[g][1] + (" (förvärvat eget kapital)" if p == "pre" else "")
            rows.append([g, label, p if p not in ("pre",) else "", _f(loc.get(k, "")) if k in loc else "", _f(sek.get(k, Z))])
        sheets.append(dict(name=co, rows=rows, bold_rows=[0, 2]))
    # IC matrix of receivables (rows) against payables (columns) in SEK
    mat = [["Fordran \\ Skuld (SEK)", "NG", "SE", "DE", "ES", "UK"]]
    for a in ("NG", "SE", "DE", "ES", "UK"):
        r = [a]
        for b in ("NG", "SE", "DE", "ES", "UK"):
            if a == b:
                r.append("")
                continue
            ra = sum((v_ for (g, p), v_ in c["ent"][a][1].items() if p == b and g in ("1560", "1680", "1320")), Z)
            pb = -sum((v_ for (g, p), v_ in c["ent"][b][1].items() if p == a and g in ("2460", "2860", "2360")), Z)
            if (a, b) == ("SE", "DE") and stale is not None:
                pb = -stale
            r.append(f"{n_sv(ra)} / {n_sv(pb)}" if (ra or pb) else "")
        mat.append(r)
    sheets.append(dict(name="IC-matris", rows=mat, bold_rows=[0]))
    el = [["Elimineringar " + key, "", ""], ["Koncernkonto", "Typ", "Belopp SEK"]]
    lab = {"E-IC": "Koncerninterna mellanhavanden", "E-IC-diff": "Ej avstämd koncernintern differens", "E-DIV": "Utdelning dotterbolag",
           "E-SHARES": "Andelar mot förvärvat eget kapital", "E-STOCK": "Internvinst i lager"}
    for (g, l), v_ in sorted(c["elim"].items()):
        if v_:
            el.append([g + " " + V.GROUP_NAME[g][1], lab[l], _f(v_)])
    sheets.append(dict(name="Elimineringar", rows=el, bold_rows=[0, 1]))
    rr = [["Koncernens resultaträkning " + key + " (ack. sedan 2026-06-01)", "", "", "", "", "", "", "", ""],
          ["Konto", "Benämning", "NG", "SE", "DE", "ES", "UK", "Elim.", "Koncern"]]
    br = [["Koncernens balansräkning " + V.month_end(y, m).isoformat(), "", "", "", "", "", "", "", ""],
          ["Konto", "Benämning", "NG", "SE", "DE", "ES", "UK", "Elim.", "Koncern"]]
    for g, sv, en, stm in G:
        row = [g, sv] + [_f(sum((v_ for (gg, p), v_ in c["ent"][co][1].items() if gg == g), Z)) for co in ("NG", "SE", "DE", "ES", "UK")]
        row += [_f(sum((v_ for (gg, l), v_ in c["elim"].items() if gg == g), Z)), _f(c["cons"].get(g, Z))]
        if any(row[2:]):
            (rr if stm == "RR" else br).append(row)
    rr.append(["", "Resultat före skatt", "", "", "", "", "", "", _f(c["result"])])
    sheets.append(dict(name="Koncern RR", rows=rr, bold_rows=[0, 1, len(rr) - 1]))
    sheets.append(dict(name="Koncern BR", rows=br, bold_rows=[0, 1]))
    name = f"Koncernkonsolidering {key}{version}.xlsx"
    p = folder(name)
    when = dt.datetime(*V.add_months(y, m, 1), 12, 17, 5) if (y, m) != (2026, 11) else dt.datetime(2026, 12, 7, 10, 48)
    D.xlsx(p, sheets, creator="Erik Johansson", when=when, num_fmt="# ##0;-# ##0")
    return reg(p, "consolidation_workbook", "NG", date=V.month_end(y, m), trap={(2026, 10): "T11", (2026, 11): "T12"}.get((y, m), ""))


def mapping():
    rows = [["Bolag", "Lokalt konto", "Benämning", "Koncernkonto", "Koncernkonto benämning"]]
    for co in ("NG", "SE", "DE", "ES", "UK"):
        for a, (n, g) in sorted(V.ACCOUNT[co].items()):
            rows.append([co, a, n, g, V.GROUP_NAME[g][1]])
    rows2 = [["Koncernkonto", "Benämning (sv)", "Name (en)", "RR/BR"]] + [list(g) for g in G]
    p = folder("Koncernkontoplan och mappning.xlsx")
    D.xlsx(p, [dict(name="Mappning", rows=rows, autofilter=True), dict(name="Koncernkontoplan", rows=rows2)], creator="Erik Johansson",
           when=dt.datetime(2026, 6, 3, 9, 40))
    return reg(p, "consolidation_mapping", "NG")


def run(sample=False):
    mapping()
    for (y, m) in ([(2026, 10), (2026, 11)] if sample else PERIOD):
        workbook(y, m)
    if not sample:
        workbook(2026, 9, version=" v1")   # an earlier version, before Spain's September figures were in
    return True
