"""SharePoint (Ekonomi) of the Swedish companies: agreements, board minutes, group reporting (annual report FY 2025/26,
group year-end workbook, monthly board reports, FX table)."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal

from .base import (D, V, CO, CUST, Out, F_SE, n_sv, d_sv, q, Z, START, END, PERIOD, MAN_SV, reg, ic_name, R,
                   JOHAN, KARIN, ERIK, MARIA, PER, ANDERS, SOFIA, EXTRA)
from . import contract
from .contract import SC

BOARD = [("Johan Lindqvist", "VD, ledamot"), ("Gunnar Lindqvist", "ordförande"), ("Eva Lindqvist Berg", "ledamot"),
         ("Thomas Ahlgren", "extern ledamot"), ("Ingrid Svedberg", "extern ledamot")]


def folder(*p):
    return Out.p(F_SE, "Archivos - SharePoint", "Ekonomi", *p)


def _cons_pl(months):
    out = defaultdict(lambda: Z)
    for (y, m) in months:
        c = V.consolidate(y, m)
        prev = V.consolidate(*V.add_months(y, m, -1)) if (y, m) != (2026, 6) else None
        for g, sv, en, st in V.GROUP:
            if st == "RR":
                out[g] += c["cons"].get(g, Z) - (prev["cons"].get(g, Z) if prev else Z)
    return out


# ------------------------------------------------------------------ board minutes
def minutes(path, co, date, nr, items, attendees, extra_present, confidential=False, scan=None):
    head = [f"Protokoll fört vid styrelsemöte i {ic_name(co)}, org.nr {CO[co]['orgnr']}",
            f"Datum: {d_sv(date)} · Plats: Exportgatan 46, Hisings Backa · Protokoll nr {nr}"]
    pres = [f"Närvarande ledamöter: {', '.join(a for a, _ in attendees)}.", f"Övriga närvarande: {', '.join(extra_present)}."]
    cl = [(f"§ {i}  {h}", ps) for i, (h, ps) in enumerate(items, 1)]
    signers = [("Vid protokollet", KARIN["name"], "Sekreterare", True), ("Justeras", attendees[1][0], "Ordförande", True),
               ("Justeras", attendees[0][0], "Ledamot", True)]
    title = "STYRELSEPROTOKOLL" + (" – KONFIDENTIELLT" if confidential else "")
    contract.render(path, title, head[1], [head[0]] + pres, cl, signers, place_date="", author=ic_name(co), scan=scan,
                    when=dt.datetime(date.year, date.month, date.day, 17, 0) + dt.timedelta(days=3), page_fmt="Sida {p} av {n}")
    return path


def board_minutes(sample=False):
    q1 = _cons_pl(PERIOD[:3])
    m = V.margins()
    mg = {(r["company"], r["quarter"][:2]): r["gross_margin_pct"] for r in m}
    std = [BOARD[0], BOARD[1], BOARD[2], BOARD[3], BOARD[4]]
    docs = []
    specs = [
        ("NG", dt.date(2026, 6, 18), 3, [
            ("Mötets öppnande", ["Ordföranden öppnade mötet och hälsade välkommen."]),
            ("Val av justeringsperson", ["Johan Lindqvist utsågs att jämte ordföranden justera protokollet."]),
            ("Budget räkenskapsåret 2026/27", ["Styrelsen fastställde koncernens budget för 2026/27 med en extern nettoomsättning om "
                                               "2 450 MSEK och ett rörelseresultat om 92 MSEK. Budgetkurser: EUR 11,10 och GBP 12,80."]),
            ("Management fees 2026/27", ["CFO redogjorde för ny fördelningsnyckel enligt MSA bilaga 1 per 2026-06-01: Sverige 48 %, Tyskland 28 %, "
                                         "Spanien 11 % och Storbritannien 13 %, baserad på extern nettoomsättning 2025/26. Kostnadspoolen uppgår till 37,2 MSEK "
                                         "med 5 % påslag. Styrelsen godkände bilagan."]),
            ("Bokslut 2025/26", ["Bokslutsarbetet pågår. Preliminärt resultat före skatt för koncernen 104 MSEK. Revisionen planeras till augusti."]),
            ("Mötets avslutande", ["Ordföranden förklarade mötet avslutat."])], False),
        ("NG", dt.date(2026, 9, 24), 5, [
            ("Mötets öppnande", ["Ordföranden öppnade mötet."]),
            ("Årsredovisning och koncernredovisning 2025/26", ["Styrelsen godkände årsredovisningen och koncernredovisningen för räkenskapsåret "
                                                              "2025-06-01 – 2026-05-31 och beslutade att framlägga den för årsstämman den 22 oktober 2026. "
                                                              "Revisorn Helena Kvarnström föredrog revisionsberättelsen utan anmärkning."]),
            ("Första kvartalet 2026/27", [f"Koncernens externa nettoomsättning för juni–augusti uppgick till {n_sv(-q1['3010'] / 1000000, 1)} MSEK. "
                                          f"Bruttomarginal per bolag: Sverige {mg[('SE', 'Q1')]} %, Tyskland {mg[('DE', 'Q1')]} %, Spanien {mg[('ES', 'Q1')]} %, "
                                          f"Storbritannien {mg[('UK', 'Q1')]} %."]),
            ("Prishöjning från leverantörer", ["VD informerade om att huvudleverantörerna höjt priserna med cirka 4 % från 1 september. "
                                              "Internpriserna justeras enligt Transfer Pricing Agreement. Dotterbolagen ska föra vidare höjningen till kund där avtalen tillåter."]),
            ("Utdelning från dotterbolag", ["Styrelsen föreslår att Lindqvist Deutschland GmbH lämnar en utdelning om EUR 1 500 000 till moderbolaget."]),
            ("Mötets avslutande", ["Ordföranden förklarade mötet avslutat."])], False),
        ("NG", dt.date(2026, 11, 26), 7, [
            ("Mötets öppnande", ["Ordföranden öppnade mötet."]),
            ("Rapport oktober", ["CFO redogjorde för månadsrapporten per oktober. Bruttomarginalen i Storbritannien har sjunkit sedan september; "
                                 "VD i Storbritannien har ombetts att återkomma med en åtgärdsplan till nästa möte."]),
            ("Strategisk översyn av Lindqvist Ibérica S.L.", ["Styrelsen diskuterade alternativ för den spanska verksamheten: fortsatt drift med nytt affärssystem, "
                                                            "samgående med en lokal distributör eller avyttring. Styrelsen uppdrog åt VD och CFO att ta in "
                                                            "indikativa bud via en rådgivare. Ärendet är konfidentiellt och ska inte kommuniceras till "
                                                            "medarbetare i Spanien."]),
            ("Månadsbokslut och system", ["IT-chefen Anders Berg presenterade en plan för att flytta Spaniens bokföring från extern byrå till koncernens system under 2027."]),
            ("Mötets avslutande", ["Ordföranden förklarade mötet avslutat."])], True),
    ]
    if not sample:
        specs.insert(1, ("NG", dt.date(2026, 8, 27), 4, [
            ("Mötets öppnande", ["Ordföranden öppnade mötet."]),
            ("Rapport juli", ["Industrisemestern gav väntat lägre försäljning i Sverige i juli. Rörelseresultatet följer budget efter två månader."]),
            ("Bankfinansiering", ["Amortering om 2,5 MSEK enligt kreditavtalet med Kattegatt Bank betalas 31 augusti."]),
            ("Mötets avslutande", ["Ordföranden förklarade mötet avslutat."])], False))
        for i, sp in enumerate(specs):
            pass
        specs.append(("SE", dt.date(2026, 9, 23), 2, [
            ("Mötets öppnande", ["Ordföranden Johan Lindqvist öppnade mötet."]),
            ("Årsredovisning 2025/26", ["Styrelsen godkände årsredovisningen för Lindqvist Sverige AB för räkenskapsåret 2025/26."]),
            ("Lagret i Hisings Backa", ["VD Per Eriksson redogjorde för plockautomationen som installeras under våren 2027."]),
            ("Mötets avslutande", ["Ordföranden förklarade mötet avslutat."])], False))
    for co, d, nr, items, conf in specs:
        att = std if co == "NG" else [(PER["name"], "VD, ledamot"), (JOHAN["name"], "ordförande"), (KARIN["name"], "ledamot")]
        extra = [KARIN["name"] + " (CFO, sekreterare)"] if co == "NG" else []
        if co == "NG" and d.month == 11:
            extra.append(ANDERS["name"] + " (§ 4)")
        nrs = f"{d.year}:{nr}"
        p = folder("Styrelseprotokoll", ic_name(co).replace(".", ""), f"Styrelseprotokoll {d_sv(d)}{' KONFIDENTIELLT' if conf else ''}.pdf")
        minutes(p, co, d, nrs, items, att, extra or ["-"], confidential=conf, scan=f"min{co}{d}")
        docs.append(reg(p, "board_minutes", co, date=d, trap="T17" if conf else ""))
    # annual general meeting of the parent
    p = folder("Styrelseprotokoll", "Lindqvist Nordic Group AB", "Protokoll årsstämma 2026-10-22.pdf")
    items = [("Stämmans öppnande", ["Stämman öppnades av styrelsens ordförande Gunnar Lindqvist."]),
             ("Röstlängd", ["Samtliga 100 000 aktier var företrädda: Lindqvist Familjeholding AB 82 000 aktier, Gunnar Lindqvist 18 000 aktier."]),
             ("Framläggande av årsredovisning och revisionsberättelse", ["Årsredovisningen och koncernredovisningen för 2025/26 samt revisionsberättelserna framlades."]),
             ("Beslut om fastställelse", ["Stämman fastställde resultaträkningen och balansräkningen samt koncernresultaträkningen och koncernbalansräkningen."]),
             ("Disposition av resultat", ["Stämman beslutade att ingen utdelning lämnas och att till förfogande stående vinstmedel balanseras i ny räkning."]),
             ("Ansvarsfrihet", ["Stämman beviljade styrelsens ledamöter och verkställande direktören ansvarsfrihet för räkenskapsåret."]),
             ("Val av styrelse och revisor", ["Styrelsen omvaldes. Revisionsbyrån Kvarnström & Åberg KB omvaldes med Helena Kvarnström som huvudansvarig revisor."]),
             ("Stämmans avslutande", ["Ordföranden förklarade stämman avslutad."])]
    contract.render(p, "PROTOKOLL FÖRT VID ÅRSSTÄMMA", "Lindqvist Nordic Group AB, org.nr 556352-1508 · 22 oktober 2026, Göteborg", [],
                    [(f"§ {i}  {h}", ps) for i, (h, ps) in enumerate(items, 1)],
                    [("Ordförande", "Gunnar Lindqvist", "", True), ("Protokollförare", KARIN["name"], "", True), ("Justerare", "Eva Lindqvist Berg", "", True)],
                    place_date="", author="Lindqvist Nordic Group AB", page_fmt="Sida {p} av {n}")
    docs.append(reg(p, "agm_minutes", "NG", date=dt.date(2026, 10, 22)))
    return docs


# ------------------------------------------------------------------ group reporting
def monthly_report(y, m):
    """Karin's monthly report to the board (PDF)."""
    c = V.consolidate(y, m)
    pm = _cons_pl([(y, m)])
    ytd = c["cons"]
    rows = [["MSEK", f"{MAN_SV[m].capitalize()} {y}", "Ack. 2026/27"]]
    for g, lab in (("3010", "Nettoomsättning"), ("4010", "Handelsvaror"), ("5010", "Lokalkostnader"), ("5020", "Frakt och logistik"),
                   ("5030", "Övriga externa kostnader"), ("7010", "Personalkostnader"), ("7810", "Avskrivningar"),
                   ("7960", "Valutakursdifferenser m.m."), ("8420", "Räntekostnader"), ("8430", "Finansiella kursdifferenser")):
        rows.append([lab, n_sv(-pm.get(g, Z) / 1000000, 1), n_sv(-ytd.get(g, Z) / 1000000, 1)])
    res_m = -sum((x for g, x in pm.items()), Z)
    rows.append(["Resultat före skatt", n_sv(res_m / 1000000, 1), n_sv(c["result"] / 1000000, 1)])
    per = [["Bolag", "Valuta", "Extern omsättning (månad)", "Bruttomarginal (månad)"]]
    for co in ("SE", "DE", "ES", "UK"):
        rev = goods = Z
        for v in V.VOUCHERS:
            if v["company"] == co and V.ym(v["date"]) == (y, m) and not v["pre"]:
                for l in v["lines"]:
                    g = V.group_of(co, l["account"], l["partner"])
                    if g in ("3010", "3020"):
                        rev -= l["amount"]
                    elif g in ("4010", "4020"):
                        goods += l["amount"]
        per.append([ic_name(co), CO[co]["ccy"], n_sv(rev / 1000, 0) + " t", n_sv((rev - goods) / rev * 100, 1) + " %"])
    st = [D.P("Lindqvist Nordic Group", "b", SC), D.P(f"Månadsrapport {MAN_SV[m]} {y}", "h1", SC),
          D.P(f"Till styrelsen · Från: {KARIN['name']}, CFO · Konsolidering: {ERIK['name']}", "s", SC), D.Spacer(1, 6),
          D.P("Koncernens resultat", "h2", SC), D.table(rows, [80 * D.mm, 40 * D.mm, 40 * D.mm], right=(1, 2), font_size=9, S=SC), D.Spacer(1, 6),
          D.P("Rörelsegrenar", "h2", SC), D.table(per, [60 * D.mm, 20 * D.mm, 45 * D.mm, 45 * D.mm], right=(2, 3), font_size=9, S=SC), D.Spacer(1, 6),
          D.P("Kommentarer", "h2", SC)]
    com = {7: "Industrisemester i Sverige; normal säsongsvariation.", 8: "Spanien semesterstängt i augusti. Internfakturering till Spanien med svensk moms har krediterats.",
           9: "Leverantörernas prishöjning från 1 september är införd i internpriserna. Storbritanniens marginal sjönk i september.",
           10: "Utdelning från Tyskland beslutad 15 oktober. Avstämning av koncernmellanhavanden pågår (Tyskland).",
           6: "Första månaden på det nya räkenskapsåret, ny fördelningsnyckel för management fees."}.get(m, "")
    st.append(D.P(com, "j", SC))
    p = folder("Koncernredovisning", "Månadsrapporter", f"Månadsrapport {y}-{m:02d}.pdf")
    D.build_pdf(p, st, title="Månadsrapport", author=KARIN["name"], creator="Microsoft Word", page_numbers="{p}")
    return reg(p, "monthly_board_report", "NG", date=V.month_end(y, m))


def annual_report():
    c = V.consolidate(2026, 5)
    cons = c["cons"]
    # FY 2025/26 income statement (the year before the data period), consistent with the annex's revenue
    rev = Decimal("2389412600")
    pl = [("Nettoomsättning", rev), ("Handelsvaror", -Decimal("1748120400")), ("Övriga externa kostnader", -Decimal("172410900")),
          ("Personalkostnader", -Decimal("336804500")), ("Avskrivningar", -Decimal("17611200"))]
    ebit = sum(x for _, x in pl)
    fin = -Decimal("9874300")
    pre = ebit + fin
    tax = -q(pre * Decimal("0.214"))
    net = pre + tax
    pl += [("Rörelseresultat", ebit), ("Finansiella poster", fin), ("Resultat efter finansiella poster", pre), ("Skatt på årets resultat", tax),
           ("Årets resultat", net)]
    bs = [(V.GROUP_NAME[g][1], cons.get(g, Z)) for g in ("1070", "1210", "1410", "1510", "1690", "1930")]
    eq = [("Aktiekapital", -cons["2081"]), ("Omräkningsreserv", -cons["2095"]), ("Balanserade vinstmedel", -cons["2090"] - net), ("Årets resultat", net)]
    li = [(V.GROUP_NAME[g][1], -cons.get(g, Z)) for g in ("2350", "2440", "2610", "2710", "2990")]
    st = [D.P("Årsredovisning och koncernredovisning", "h1", SC), D.P("för Lindqvist Nordic Group AB, org.nr 556352-1508", "h2", SC),
          D.P("Räkenskapsåret 2025-06-01 – 2026-05-31", "n", SC), D.Spacer(1, 10),
          D.P("Förvaltningsberättelse", "h2", SC),
          D.P("Styrelsen och verkställande direktören för Lindqvist Nordic Group AB får härmed avge årsredovisning och koncernredovisning för "
              "räkenskapsåret 2025-06-01 – 2026-05-31. Koncernen bedriver partihandel med industrikomponenter och reservdelar (lager, "
              "kraftöverföring, pneumatik, hydraulik, tätningar och förbrukningsmaterial) i Sverige, Tyskland, Spanien och Storbritannien "
              "genom de helägda dotterbolagen Lindqvist Sverige AB, Lindqvist Deutschland GmbH, Lindqvist Ibérica S.L. och Lindqvist UK Ltd. "
              "Moderbolaget utför koncerngemensamma tjänster som debiteras dotterbolagen enligt ett management services agreement.", "j", SC),
          D.P(f"Koncernens nettoomsättning uppgick till {n_sv(rev / 1000000, 1)} MSEK och resultatet efter finansiella poster till "
              f"{n_sv(pre / 1000000, 1)} MSEK. Antalet anställda vid räkenskapsårets slut var 600.", "j", SC),
          D.P("Koncernens resultaträkning (KSEK)", "h2", SC),
          D.table([["", "2025/26"]] + [[a, n_sv(b / 1000, 0)] for a, b in pl], [110 * D.mm, 40 * D.mm], right=(1,), font_size=9, S=SC),
          D.Spacer(1, 6), D.P("Koncernens balansräkning per 2026-05-31 (KSEK)", "h2", SC),
          D.table([["Tillgångar", ""]] + [[a, n_sv(b / 1000, 0)] for a, b in bs] + [["Summa tillgångar", n_sv(sum(b for _, b in bs) / 1000, 0)],
                                                                                  ["Eget kapital och skulder", ""]] +
                  [[a, n_sv(b / 1000, 0)] for a, b in eq + li] + [["Summa eget kapital och skulder", n_sv(sum(b for _, b in eq + li) / 1000, 0)]],
                  [110 * D.mm, 40 * D.mm], right=(1,), font_size=9, S=SC, header=True),
          D.Spacer(1, 6), D.P("Noter i urval", "h2", SC),
          D.P("Not 1 Redovisningsprinciper. Årsredovisningen är upprättad enligt årsredovisningslagen och BFNAR 2012:1 (K3). Utländska "
              "dotterbolag omräknas enligt dagskursmetoden: balansposter till balansdagens kurs, resultatposter till periodens genomsnittskurs. "
              "Omräkningsdifferenser redovisas i omräkningsreserven.", "j", SC),
          D.P("Not 2 Koncerninterna transaktioner. Varuförsäljning mellan koncernbolag sker till internpris (kostnad plus 6 %). Moderbolaget "
              "har lånat ut EUR 4,0 miljoner till Lindqvist Deutschland GmbH, GBP 1,5 miljoner till Lindqvist UK Ltd och EUR 1,2 miljoner "
              "till Lindqvist Ibérica S.L. Mellanhavanden elimineras i koncernredovisningen.", "j", SC),
          D.Spacer(1, 10), D.P("Göteborg den 24 september 2026", "n", SC)]
    for a, b in BOARD:
        st.append(D.P(f"{a}, {b}", "s", SC))
    st.append(D.P("Vår revisionsberättelse har lämnats den 24 september 2026. Revisionsbyrån Kvarnström & Åberg KB, Helena Kvarnström, auktoriserad revisor.", "s", SC))
    p = folder("Koncernredovisning", "Årsredovisning 2025-26 Lindqvist Nordic Group AB (koncern).pdf")
    D.build_pdf(p, st, title="Årsredovisning 2025/26", author="Lindqvist Nordic Group AB", creator="Microsoft Word", page_numbers="{p} ({n})")
    reg(p, "annual_report", "NG", date=dt.date(2026, 5, 31))
    rows = [["Koncernkonto", "Benämning", "Koncern 2026-05-31 (SEK)"]] + [[g, V.GROUP_NAME[g][1], float(cons.get(g, Z))] for g, *_ in V.GROUP
                                                                          if V.GROUP_NAME[g][3] == "BR" and cons.get(g)]
    p2 = folder("Koncernredovisning", "Koncernbokslut 2025-26 slutlig.xlsx")
    D.xlsx(p2, [dict(name="Koncern BR", rows=rows, num_fmt="# ##0")], creator="Erik Johansson", when=dt.datetime(2026, 9, 18, 15, 30))
    return reg(p2, "group_yearend_workbook", "NG", date=dt.date(2026, 5, 31))


def fx_table():
    rows = [["Datum", "EUR/SEK", "GBP/SEK", "EUR/GBP"]]
    for d, (e, g) in sorted(V.FX.items()):
        if dt.date(2026, 5, 29) <= d <= END:
            rows.append([d, float(e), float(g), float(q(e / g, 4))])
    mon = [["Månad", "EUR snitt", "EUR balansdag", "GBP snitt", "GBP balansdag"]]
    for (y, m) in [(2026, 5)] + PERIOD:
        mon.append([f"{y}-{m:02d}", float(V.m_avg(y, m, "EUR")), float(V.m_close(y, m, "EUR")), float(V.m_avg(y, m, "GBP")), float(V.m_close(y, m, "GBP"))])
    p = folder("Koncernredovisning", "Valutakurser 2026-27.xlsx")
    D.xlsx(p, [dict(name="Månadskurser", rows=mon, formats={i: "0.0000" for i in range(1, 5)}),
               dict(name="Dagliga fixingkurser", rows=rows, formats={i: "0.0000" for i in range(1, 4)}, date_fmt="YYYY-MM-DD"),
               dict(name="Källa", rows=[["Kattegatt Bank AB, daglig mittkurs (fixing kl. 16.00). Budgetkurser 2026/27: EUR 11,10 och GBP 12,80."]])],
           creator="Maria Nilsson", when=dt.datetime(2026, 12, 1, 8, 15))
    return reg(p, "fx_table", "NG")


# ------------------------------------------------------------------ agreements in SharePoint/Avtal
def agreements(sample=False):
    docs = []
    top = sorted([c for c in V.CUSTOMERS if c["company"] == "SE" and c["country"] == "SE"], key=lambda c: -c["weight"])[:4]
    top = [c for c in V.CUSTOMERS if c["company"] == "SE" and c["group_key"] == "NORDVIK"] + [c for c in top if c["group_key"] != "NORDVIK"][:2]
    for c in (top[:1] if sample else top):
        r = R("ramavtal", c["id"])
        start = dt.date(r.choice([2024, 2025]), r.choice([1, 4, 9]), 1)
        disc = r.choice([8, 10, 12, 15])
        cl = [("Avtalets omfattning", [f"Avtalet avser Lindqvist Sverige AB:s leveranser av lager, kraftöverföring, pneumatik, hydraulik, tätningar och "
                                       f"underhållsartiklar till {c['name']}:s anläggning i {c['city']}."]),
              ("Priser", [f"Kunden erhåller {disc} % rabatt på Lindqvists vid varje tid gällande bruttoprislista. Priserna kan justeras med 30 dagars "
                          "varsel vid ändrade inköpspriser från tillverkarna."]),
              ("Leverans", ["Lagerartiklar levereras inom 24 timmar från order mottagen före kl. 15.00, fritt kundens lager (DAP, Incoterms 2020) vid ordervärde över 3 000 kr."]),
              ("Fakturering och betalning", ["Leveranser faktureras med samlingsfaktura per vecka. Betalningsvillkor 30 dagar netto. Dröjsmålsränta enligt räntelagen."]),
              ("Konsignationslager", ["Lindqvist kan efter överenskommelse placera ett konsignationslager hos kunden för kritiska reservdelar."]),
              ("Avtalstid", [f"Avtalet gäller från {d_sv(start)} i två år och förlängs därefter med ett år i taget om det inte sägs upp tre månader före avtalstidens utgång."]),
              ("Allmänna villkor", ["I övrigt gäller NL 17 i tillämpliga delar."])]
        p = folder("Avtal", "Kunder", f"Ramavtal {c['name']} {start.year}.pdf")
        contract.render(p, "RAMAVTAL", f"mellan Lindqvist Sverige AB och {c['name']}", [f"Lindqvist Sverige AB, org.nr 559892-3323 (\"Lindqvist\") och {c['name']}, "
                                                                                        f"org.nr {c['vat'][2:8]}-{c['vat'][8:12]} (\"Kunden\") har träffat följande avtal."],
                        cl, [("Lindqvist Sverige AB", PER["name"], "VD", True), (c["name"], c["contact"], "Inköpschef", True)],
                        place_date=f"Göteborg den {d_sv(start - dt.timedelta(days=12))}", author="Lindqvist Sverige AB", scan=f"ram{c['id']}",
                        when=dt.datetime(start.year, start.month, 2, 10, 0), page_fmt="Sida {p} av {n}")
        docs.append(reg(p, "customer_framework_agreement", "SE", ref=c["id"], date=start))
    # warehouse lease and bank facility
    cl = [("Lokalen", ["Lager- och kontorsbyggnad om 24 600 kvm på fastigheten Göteborg Ringön 9:4, Exportgatan 46, med 40 lastportar."]),
          ("Hyra", ["Årshyran uppgår till 25 800 000 kr exklusive moms och indexeras årligen med KPI (oktober 2022 som bas). Hyresvärden är "
                    "frivilligt skattskyldig för moms. Hyran betalas månadsvis i förskott."]),
          ("Hyrestid", ["Hyrestiden löper från 2023-01-01 till 2032-12-31 med nio månaders uppsägningstid."]),
          ("Drift", ["Hyresgästen svarar för el, uppvärmning och snöröjning enligt bilaga 2 (gränsdragningslista)."])]
    if not sample:
        p = folder("Avtal", "Lokaler", "Hyresavtal Exportgatan 46 - Fastighets AB Ringön.pdf")
        contract.render(p, "HYRESAVTAL FÖR LOKAL", "Fastighets AB Ringön – Lindqvist Sverige AB", [], cl,
                        [("Fastighets AB Ringön", "Mats Fredholm", "Förvaltningschef", True), ("Lindqvist Sverige AB", PER["name"], "VD", True)],
                        place_date="Göteborg den 2022-10-14", author="Fastighets AB Ringön", scan="lease", when=dt.datetime(2022, 10, 20, 9, 0), page_fmt="Sida {p} av {n}")
        docs.append(reg(p, "lease", "SE", date=dt.date(2022, 10, 14)))
    cl = [("Kredit", ["Banken beviljar Lindqvist Nordic Group AB ett lån om 177 500 000 kr (låne-nr 4471-20) samt en checkräkningskredit om 40 000 000 kr."]),
          ("Ränta", ["Lånet löper med fast ränta 4,20 % per år (räntebas faktiskt antal dagar/360) till och med 2027-05-31. Ränta erläggs kvartalsvis i efterskott "
                     "den sista bankdagen i augusti, november, februari och maj."]),
          ("Amortering", ["Lånet amorteras med 2 500 000 kr per kvartal på räntedagarna."]),
          ("Kovenanter", ["Nettoskuld/EBITDA för koncernen ska understiga 3,0 och soliditeten överstiga 30 % vid varje kvartalsskifte."]),
          ("Säkerheter", ["Pantsättning av aktierna i Lindqvist Sverige AB samt företagsinteckningar om 60 000 000 kr i Lindqvist Sverige AB."])]
    p = folder("Avtal", "Bank", "Kreditavtal Kattegatt Bank 2024.pdf")
    contract.render(p, "KREDITAVTAL", "Kattegatt Bank AB – Lindqvist Nordic Group AB", [], cl,
                    [("Kattegatt Bank AB", "Per-Olof Dahl", "Företagsrådgivare", True), ("Lindqvist Nordic Group AB", JOHAN["name"], "VD", True),
                     ("Lindqvist Nordic Group AB", KARIN["name"], "CFO", True)],
                    place_date="Göteborg den 2024-05-28", author="Kattegatt Bank AB", page_fmt="Sida {p} av {n}")
    docs.append(reg(p, "bank_facility", "NG", date=dt.date(2024, 5, 28)))
    return docs


def run(sample=False):
    agreements(sample)
    board_minutes(sample)
    annual_report()
    fx_table()
    for (y, m) in ([(2026, 9)] if sample else PERIOD[:-1]):
        monthly_report(y, m)
    return True
