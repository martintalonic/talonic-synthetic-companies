"""Full-length SharePoint documents: board minutes (2-5 pages), the monthly report to the board (5-12 pages) and the
annual report FY 2025/26 (group and parent, with notes and the auditor's report). Figures come from the ground truth."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal

from reportlab.platypus import PageBreak, Spacer

from .base import D, V, CO, q, Z, n_sv, d_sv, PERIOD, MAN_SV, R, ic_name, KARIN, ERIK, JOHAN, MARIA, PER, ANDERS, SOFIA
from .contract import SC

M = Decimal(1000000)
K = Decimal(1000)


def T(rows, widths, right=(), fs=8.4, bold=()):
    return D.table(rows, [w * D.mm for w in widths], right=right, font_size=fs, S=SC, bold_rows=bold)


def ms(x, d=1):
    return n_sv(x / M, d)


def ks(x):
    return n_sv(q(x / K, 0), 0)


# ------------------------------------------------------------------ figures from the truth
def company_month(co, y, m):
    """P&L lines of one company for one month in local currency (positive = income for revenue lines)."""
    out = defaultdict(lambda: Z)
    for v in V.VOUCHERS:
        if v["company"] == co and (v["date"].year, v["date"].month) == (y, m) and not v["pre"] and v["src"] not in ("IB", "YE"):
            for l in v["lines"]:
                g = V.group_of(co, l["account"], l["partner"])
                if V.GROUP_NAME[g][3] == "RR":
                    out[g] -= l["amount"]
    return out


def budget(co, y, m, g, actual):
    r = R("budget-board", co, y, m, g)
    return q(actual * Decimal(str(round(r.uniform(0.94, 1.05), 3))), 0)


def cons_month(y, m):
    c = V.consolidate(y, m)
    if (y, m) == PERIOD[0]:
        return {g: -x for g, x in c["cons"].items()}, c
    p = V.consolidate(*V.add_months(y, m, -1))
    return {g: -(c["cons"].get(g, Z) - p["cons"].get(g, Z)) for g, *_ in V.GROUP}, c


PL_LINES = [("3010", "Nettoomsättning"), ("4010", "Handelsvaror"), ("5010", "Lokalkostnader"), ("5020", "Frakt och logistik"),
            ("5030", "Övriga externa kostnader"), ("7010", "Personalkostnader"), ("7810", "Avskrivningar"),
            ("7960", "Kursdifferenser rörelse / IC-differens"), ("8420", "Räntekostnader externa"), ("8430", "Finansiella kursdifferenser")]


# ------------------------------------------------------------------ monthly report to the board
def monthly_report(y, m):
    pm, c = cons_month(y, m)
    ytd = {g: -x for g, x in c["cons"].items()}
    rev_m, rev_y = pm.get("3010", Z), ytd.get("3010", Z)
    gp_m, gp_y = rev_m + pm.get("4010", Z), rev_y + ytd.get("4010", Z)
    ebitda_m = sum((pm.get(g, Z) for g in ("3010", "4010", "5010", "5020", "5030", "7010")), Z)
    ebitda_y = sum((ytd.get(g, Z) for g in ("3010", "4010", "5010", "5020", "5030", "7010")), Z)
    res_m = sum((x for g, x in pm.items() if V.GROUP_NAME[g][3] == "RR"), Z)
    st = [D.P("Lindqvist Nordic Group", "b", SC), D.P(f"Månadsrapport {MAN_SV[m]} {y}", "h1", SC),
          D.P(f"Till styrelsen i Lindqvist Nordic Group AB · Upprättad av {KARIN['name']}, CFO, med {ERIK['name']} (konsolidering) och "
              f"{MARIA['name']} (controlling) · Räkenskapsåret 2026-06-01 – 2027-05-31", "s", SC), Spacer(1, 8),
          D.P("1. Sammanfattning", "h2", SC)]
    ga = {g: budget("G", y, m, g, pm.get(g, Z)) for g in ("3010", "4010", "7010")}
    st += [D.P(f"Koncernens externa nettoomsättning i {MAN_SV[m]} uppgick till {ms(rev_m)} MSEK (budget {ms(ga['3010'])} MSEK) och "
               f"ackumulerat sedan 1 juni till {ms(rev_y)} MSEK. Bruttomarginalen var {n_sv(gp_m / rev_m * 100, 1)} % i månaden och "
               f"{n_sv(gp_y / rev_y * 100, 1)} % ackumulerat. EBITDA blev {ms(ebitda_m)} MSEK i månaden ({ms(ebitda_y)} MSEK ackumulerat) "
               f"och resultatet före skatt {ms(res_m)} MSEK ({ms(c['result'])} MSEK ackumulerat).", "j", SC)]
    bullets = {6: ["Första månaden på räkenskapsåret 2026/27; ny fördelningsnyckel för management fees enligt MSA bilaga 1.",
                   "Normal försäljning i samtliga bolag; Spanien betalar sin paga extra i juni (dubbel lön)."],
               7: ["Industrisemester i Sverige: omsättningen i Sverige ca en tredjedel lägre än juni.",
                   "Internfaktura till Spanien utställd i SEK i stället för EUR; Spanien har bokat den i euro till sin banks kurs."],
               8: ["Spanien semesterstängt två veckor; lägre försäljning.", "Internfaktura till Spanien med svensk moms har returnerats av Spanien; kreditering pågår.",
                   "Leverantörerna aviserar prishöjningar om 3,5–4,5 % från 1 september."],
               9: ["Prishöjningen från 1 september är införd i internpriserna. Storbritanniens bruttomarginal sjönk i september.",
                   "Hollins Packaging (UK) har gått till en konkurrent.", "Styrelsen godkände årsredovisningen 2025/26 den 24 september."],
               10: ["Tyskland har beslutat utdelning om EUR 1,5 miljoner till moderbolaget (betalas i november).",
                    "Avstämningen av koncernmellanhavanden visar en differens mot Tyskland som utreds.", "Årsstämma i moderbolaget den 22 oktober."],
               11: ["Utdelningen från Tyskland har inbetalats den 5 november.", "Månadsbokslutet för november pågår; underlag från Spanien saknas delvis."]}[m]
    st += [D.P("- " + b if False else "•  " + b, "j", SC) for b in bullets]
    # group P&L
    rows = [["MSEK", "Månad", "Budget", "Avvikelse", "Ack. 2026/27", "Budget ack.", "Avvikelse"]]
    for g, lab in PL_LINES:
        a, ay = pm.get(g, Z), ytd.get(g, Z)
        b, by = budget("G", y, m, g, a), budget("Gy", y, m, g, ay)
        rows.append([lab, ms(a), ms(b), ms(a - b), ms(ay), ms(by), ms(ay - by)])
    rows.append(["Resultat före skatt", ms(res_m), "", "", ms(c["result"]), "", ""])
    st += [Spacer(1, 6), D.P("2. Koncernens resultaträkning", "h2", SC),
           T(rows, [50, 18, 18, 20, 22, 22, 20], right=(1, 2, 3, 4, 5, 6), bold=(-1,)),
           D.P("Budgetsiffrorna är periodiserade enligt koncernens budget 2026/27 (styrelsebeslut 2026-06-18).", "xs", SC), PageBreak()]
    # per company
    st.append(D.P("3. Resultat per bolag (lokal valuta, tusental)", "h2", SC))
    for co in ("SE", "DE", "ES", "UK", "NG"):
        lines = company_month(co, y, m)
        ccy = V.CCY[co]
        rev = lines.get("3010", Z) + lines.get("3020", Z) + lines.get("3030", Z)
        goods = -(lines.get("4010", Z) + lines.get("4020", Z))
        opex = -sum((lines.get(g, Z) for g in ("5010", "5020", "5030", "5040", "7010")), Z)
        dep = -lines.get("7810", Z)
        fin = sum((lines.get(g, Z) for g in ("7960", "8010", "8310", "8410", "8420", "8430")), Z)
        res = rev - goods - opex - dep + fin
        rr = [[f"{ic_name(co)} ({ccy} tusental)", "Utfall", "Budget", "Avvikelse"]]
        for lab, a in (("Intäkter", rev), ("Handelsvaror", -goods), ("Bruttoresultat", rev - goods), ("Rörelsekostnader", -opex),
                       ("Avskrivningar", -dep), ("Finansiella poster och kursdifferenser", fin), ("Resultat före skatt", res)):
            b = budget(co, y, m, lab, a)
            rr.append([lab, ks(a), ks(b), ks(a - b)])
        st += [T(rr, [80, 26, 26, 26], right=(1, 2, 3), bold=(3, 7)), Spacer(1, 3)]
        if co != "NG" and rev:
            st.append(D.P(f"Bruttomarginal {n_sv((rev - goods) / rev * 100, 1)} % (budget {n_sv({'SE': 21.0, 'DE': 24.5, 'ES': 22.0, 'UK': 25.2}[co], 1)} %).", "s", SC))
        st.append(Spacer(1, 6))
    st.append(PageBreak())
    # balance sheet and KPI
    br = [["MSEK", V.month_end(y, m).isoformat(), "2026-05-31"]]
    open_c = V.consolidate(2026, 5)["cons"]
    for g in ("1070", "1210", "1410", "1510", "1690", "1930", "2350", "2440", "2610", "2710", "2990"):
        br.append([V.GROUP_NAME[g][1], ms(c["cons"].get(g, Z)), ms(open_c.get(g, Z))])
    eq = -sum((c["cons"].get(g, Z) for g in ("2081", "2090", "2095", "2099")), Z)
    eq0 = -sum((open_c.get(g, Z) for g in ("2081", "2090", "2095", "2099")), Z)
    br.append(["Eget kapital", ms(eq), ms(eq0)])
    st += [D.P("4. Koncernens balansräkning i sammandrag", "h2", SC), T(br, [80, 36, 36], right=(1, 2), bold=(-1,)), Spacer(1, 8)]
    days = (V.month_end(y, m) - V.START).days + 1
    tot_assets = sum((c["cons"].get(g, Z) for g in ("1070", "1210", "1410", "1510", "1690", "1930")), Z)
    net_debt = -c["cons"].get("2350", Z) - c["cons"].get("1930", Z)
    kpi = [["Nyckeltal", "Värde", "Mål / kovenant"],
           ["Bruttomarginal ack.", f"{n_sv(gp_y / rev_y * 100, 1)} %", "≥ 25,0 %"],
           ["EBITDA-marginal ack.", f"{n_sv(ebitda_y / rev_y * 100, 1)} %", "≥ 4,5 %"],
           ["Kundfordringar, dagar (DSO)", n_sv(c["cons"].get("1510", Z) / rev_y * days, 0), "≤ 50"],
           ["Varulager, dagar", n_sv(c["cons"].get("1410", Z) / -ytd.get("4010", Z) * days, 0), "≤ 75"],
           ["Leverantörsskulder, dagar", n_sv(-c["cons"].get("2440", Z) / -ytd.get("4010", Z) * days, 0), "–"],
           ["Nettoskuld (MSEK)", ms(net_debt), "–"], ["Soliditet", f"{n_sv(eq / tot_assets * 100, 1)} %", "> 30 % (kovenant)"],
           ["Antal anställda", "600", "–"]]
    st += [D.P("5. Nyckeltal", "h2", SC), T(kpi, [70, 40, 46], right=(1,)), PageBreak()]
    # IC status
    rec = V.ic_recon(y, m)
    ic = [["Säljare", "Köpare", "Fordran SEK", "Skuld SEK", "Differens SEK"]]
    for r_ in rec:
        ic.append([r_["seller"], r_["buyer"], n_sv(r_["seller_receivable_sek"], 0), n_sv(r_["buyer_payable_sek"], 0), n_sv(r_["difference_sek"], 0)])
    st += [D.P("6. Koncernmellanhavanden", "h2", SC),
           D.P(f"Avstämning per {V.month_end(y, m).isoformat()} enligt IC-avstämningen ({MARIA['name']}). Differenser utreds med respektive dotterbolag; "
               "ej avstämda differenser redovisas på en separat rad i konsolideringen.", "j", SC), T(ic, [24, 24, 36, 36, 36], right=(2, 3, 4)),
           Spacer(1, 8), D.P("7. Valutakurser", "h2", SC),
           T([["", "Snitt", "Balansdag"], ["EUR/SEK", str(V.m_avg(y, m, "EUR")), str(V.m_close(y, m, "EUR"))], ["GBP/SEK", str(V.m_avg(y, m, "GBP")), str(V.m_close(y, m, "GBP"))]],
             [40, 36, 36], right=(1, 2)), Spacer(1, 8),
           D.P("8. Kommentarer per bolag", "h2", SC)]
    com = {"SE": "Sverige följer säsongsmönstret; lagret har byggts upp inför hösten. Kundförlusterna är fortsatt låga.",
           "DE": "Tyskland ligger nära budget i omsättning; marginalen påverkas av inköpspriser och av bokningar av internfakturor som utreds.",
           "ES": "Spanien har god orderingång från keramik- och livsmedelsindustrin. Underlagen till månadsbokslutet kommer som PDF från byrån och tar tid.",
           "UK": "Storbritannien har lägre marginal sedan september: internpriserna har höjts och den största kunden har fast pris till mars 2027.",
           "NG": "Moderbolagets kostnader följer budget. Räntekostnaden på banklånet minskar i takt med amorteringarna."}
    for co in ("SE", "DE", "ES", "UK", "NG"):
        st.append(D.P(f"{ic_name(co)}: {com[co]}", "j", SC))
    # balance sheet per company, liquidity and trend
    me = V.month_end(y, m)
    st += [PageBreak(), D.P("9. Balansräkning per bolag i sammandrag (lokal valuta, tusental)", "h2", SC)]
    rows = [["Post", "NG (SEK)", "SE (SEK)", "DE (EUR)", "ES (EUR)", "UK (GBP)"]]
    bal = {co: V.group_lines(co, y, m)[0] for co in ("NG", "SE", "DE", "ES", "UK")}
    for g in ("1210", "1310", "1320", "1410", "1510", "1560", "1680", "1690", "1930", "2350", "2360", "2440", "2460", "2610", "2710", "2860", "2990"):
        vals = [sum((x for (gg, p), x in bal[co].items() if gg == g), Z) for co in ("NG", "SE", "DE", "ES", "UK")]
        if any(vals):
            rows.append([V.GROUP_NAME[g][1]] + [ks(x) for x in vals])
    st += [T(rows, [60, 20, 22, 20, 20, 20], right=(1, 2, 3, 4, 5), fs=7.6), Spacer(1, 8),
           D.P("10. Likviditet", "h2", SC)]
    liq = [["Bolag", "Bank", "Saldo lokal valuta", "Saldo MSEK"]]
    for co, accs in (("NG", ["1930"]), ("SE", ["1930"]), ("DE", ["113100"]), ("ES", ["57200001", "57200002"]), ("UK", ["1200"])):
        for a in accs:
            b = sum((l["amount"] for v in V.VOUCHERS if v["company"] == co and v["date"] <= me for l in v["lines"] if l["account"] == a), Z)
            liq.append([ic_name(co), V.ACCOUNT[co][a][0], n_sv(b, 0), ms(b * V.m_close(y, m, V.CCY[co]))])
    st += [T(liq, [52, 50, 34, 26], right=(2, 3)), Spacer(1, 4),
           D.P("Outnyttjad checkräkningskredit hos Kattegatt Bank: 40,0 MSEK. Banklånet amorteras med 2,5 MSEK per kvartal.", "j", SC),
           PageBreak(), D.P("11. Utveckling per månad (extern nettoomsättning, lokal valuta, tusental)", "h2", SC)]
    hdr = ["Bolag"] + [f"{MAN_SV[mm][:3]}" for (yy, mm) in PERIOD if (yy, mm) <= (y, m)]
    tr = [hdr]
    for co in ("SE", "DE", "ES", "UK"):
        tr.append([ic_name(co)] + [ks(company_month(co, yy, mm).get("3010", Z)) for (yy, mm) in PERIOD if (yy, mm) <= (y, m)])
    st += [T(tr, [50] + [20] * (len(hdr) - 1), right=tuple(range(1, len(hdr))), fs=8), Spacer(1, 8),
           D.P("12. Personal", "h2", SC),
           T([["Bolag", "Anställda", "Personalkostnad månad (lokal valuta, tusental)"]] +
             [[ic_name(co), str(V.HEADCOUNT[co]), ks(-company_month(co, y, m).get("7010", Z))] for co in ("NG", "SE", "DE", "ES", "UK")],
             [60, 26, 70], right=(1, 2)),
           Spacer(1, 8), D.P("13. Beslut och uppföljning", "h2", SC),
           D.P("Inga beslut krävs av styrelsen med anledning av denna rapport. Åtgärdspunkter från tidigare möten följs upp i styrelsens "
               "åtgärdslista (bilaga till protokollet).", "j", SC)]
    return st


# ------------------------------------------------------------------ board minutes
def minutes_items(kind):
    """kind: 'jun', 'aug', 'sep', 'nov', 'se_sep'. Returns (agenda, [(heading, [paragraphs])], appendices)."""
    mg = {(r["company"], r["quarter"][:2]): r["gross_margin_pct"] for r in V.margins()}
    std_open = [("Mötets öppnande", ["Ordföranden förklarade mötet öppnat och hälsade de närvarande välkomna. Det konstaterades att kallelse "
                                     "skett i behörig ordning och att styrelsen var beslutför."]),
                ("Val av justerare", ["Till att jämte ordföranden justera protokollet utsågs Johan Lindqvist."]),
                ("Godkännande av dagordning", ["Det förslag till dagordning som skickats ut med kallelsen godkändes."]),
                ("Föregående protokoll", ["Protokollet från föregående möte gicks igenom och lades till handlingarna."])]
    close = [("Övriga frågor", ["Inga övriga frågor anmäldes."]), ("Nästa möte", []), ("Mötets avslutande", ["Ordföranden tackade de närvarande och förklarade mötet avslutat."])]
    if kind == "jun":
        items = [("VD:s rapport", ["VD redogjorde för läget i koncernen efter räkenskapsårets slut. Orderingången i maj var god i samtliga bolag. "
                                   "Lagernivån i Sverige är något hög efter att två större leveranser från Italien kom tidigare än planerat.",
                                   "VD informerade om att arbetet med plockautomation i Hisings Backa fortsätter enligt plan och att offerter "
                                   "begärts in från tre leverantörer."]),
                 ("Budget för räkenskapsåret 2026/27", ["CFO föredrog förslaget till budget (bilaga 1): extern nettoomsättning 2 450 MSEK, "
                                                        "bruttomarginal 25,0 %, rörelseresultat 92 MSEK och investeringar om 18 MSEK. Budgeten bygger på "
                                                        "budgetkurserna EUR 11,10 och GBP 12,80.", "Styrelsen diskuterade känsligheten för valutakurser och för "
                                                        "leverantörernas prishöjningar.", "Beslut: Styrelsen fastställde budgeten i enlighet med förslaget."]),
                 ("Management fees 2026/27", ["CFO redogjorde för den nya bilagan 1 till Management Services Agreement per 2026-06-01. Kostnadspoolen "
                                              "uppgår till 37,2 MSEK med 5 % påslag och fördelas efter extern nettoomsättning 2025/26: Sverige 48 %, "
                                              "Tyskland 28 %, Spanien 11 % och Storbritannien 13 %.", "Beslut: Styrelsen godkände bilagan (bilaga 2)."]),
                 ("Bokslut 2025/26", ["CFO rapporterade att bokslutsarbetet pågår. Preliminärt resultat efter finansiella poster för koncernen "
                                      "uppgår till cirka 104 MSEK. Revisionen genomförs i augusti med slutmöte i mitten av september."]),
                 ("Finansiering", ["Kreditavtalet med Kattegatt Bank löper med fast ränta till 2027-05-31. Kovenanterna per 2026-05-31 "
                                   "är uppfyllda med god marginal (bilaga 3)."])]
        nxt, app = "Nästa ordinarie möte hålls den 27 augusti 2026.", ["Bilaga 1: Budget 2026/27", "Bilaga 2: MSA bilaga 1 per 2026-06-01", "Bilaga 3: Kovenantintyg per 2026-05-31"]
    elif kind == "aug":
        items = [("Rapport juli", ["CFO föredrog månadsrapporten för juli. Industrisemestern i Sverige gav väntat lägre försäljning; "
                                   "resultatet efter två månader följer i stort budget."]),
                 ("Leverantörspriser", ["VD informerade om att huvudleverantörerna aviserat prishöjningar om 3,5–4,5 % från 1 september. "
                                        "Internpriserna ska justeras enligt Transfer Pricing Agreement och dotterbolagen ska planera kundprishöjningar."]),
                 ("Bankfinansiering", ["Amortering om 2,5 MSEK och kvartalsränta betalas till Kattegatt Bank den 31 augusti enligt kreditavtalet."]),
                 ("IT", ["IT-chefen presenterade läget i projektet för gemensam e-postplattform och behörighetsstyrning."])]
        nxt, app = "Nästa möte hålls den 24 september 2026 (bokslutsmöte).", ["Bilaga 1: Månadsrapport juli 2026"]
    elif kind == "sep":
        items = [("Årsredovisning och koncernredovisning 2025/26", ["CFO föredrog årsredovisningen och koncernredovisningen för räkenskapsåret "
                                                                   "2025-06-01 – 2026-05-31. Revisorn Helena Kvarnström redogjorde för revisionen och meddelade "
                                                                   "att revisionsberättelsen lämnas utan anmärkning.",
                                                                   "Beslut: Styrelsen godkände årsredovisningen och koncernredovisningen och beslutade att framlägga "
                                                                   "dem för årsstämman den 22 oktober 2026 med förslag att ingen utdelning lämnas."]),
                 ("Första kvartalet 2026/27", [f"Bruttomarginal per bolag i första kvartalet: Sverige {mg[('SE', 'Q1')]} %, Tyskland {mg[('DE', 'Q1')]} %, "
                                               f"Spanien {mg[('ES', 'Q1')]} %, Storbritannien {mg[('UK', 'Q1')]} %. Resultatet ligger något över budget."]),
                 ("Prishöjning från leverantörer", ["Prishöjningen från 1 september är införd i internprislistan. Dotterbolagen ska föra vidare "
                                                    "höjningen till kund där avtalen tillåter. Styrelsen noterade att större ramavtal med fasta priser "
                                                    "kan begränsa möjligheten."]),
                 ("Utdelning från dotterbolag", ["Styrelsen föreslår att Lindqvist Deutschland GmbH lämnar en utdelning om EUR 1 500 000 till "
                                                 "moderbolaget. Beslut fattas av bolagsstämman i Tyskland i oktober."]),
                 ("Internkontroll", ["Revisorn påpekade i sin rapport till styrelsen att avstämningen av koncernmellanhavanden bör formaliseras "
                                     "med månatliga saldobekräftelser. CFO återkommer med förslag."])]
        nxt, app = "Nästa möte hålls den 26 november 2026.", ["Bilaga 1: Årsredovisning 2025/26", "Bilaga 2: Revisorns rapport till styrelsen", "Bilaga 3: Kvartalsrapport Q1"]
    elif kind == "nov":
        items = [("Rapport oktober", ["CFO redogjorde för månadsrapporten per oktober. Bruttomarginalen i Storbritannien har sjunkit sedan september; "
                                      "VD i Storbritannien har ombetts att återkomma med en åtgärdsplan till nästa möte."]),
                 ("Strategisk översyn av Lindqvist Ibérica S.L.", ["VD presenterade alternativ för den spanska verksamheten: (a) fortsatt drift med "
                                                                  "nytt affärssystem och egen redovisning, (b) samgående med en lokal distributör i Valencia, "
                                                                  "(c) avyttring av aktierna. Lönsamheten i Spanien är svagare än i övriga bolag och "
                                                                  "rapporteringen sker med fördröjning via extern byrå.",
                                                                  "Styrelsen diskuterade alternativen ingående, bland annat effekten på personalen, kundrelationerna "
                                                                  "och koncernens inköpsvolymer.",
                                                                  "Beslut: Styrelsen uppdrog åt VD och CFO att genom en rådgivare inhämta indikativa bud och återkomma "
                                                                  "till styrelsen senast i februari 2027. Ärendet är konfidentiellt och ska inte kommuniceras till "
                                                                  "medarbetare i Spanien."]),
                 ("Månadsbokslut och system", ["IT-chefen Anders Berg presenterade en plan för att flytta Spaniens bokföring från extern byrå "
                                               "till koncernens system under 2027 (kostnad cirka 1,4 MSEK)."]),
                 ("Koncernmellanhavanden", ["CFO informerade om att avstämningen av mellanhavanden visar differenser mot Tyskland och Spanien som utreds."])]
        nxt, app = "Nästa möte hålls den 28 januari 2027.", ["Bilaga 1: Månadsrapport oktober 2026", "Bilaga 2: PM strategisk översyn Spanien (konfidentiellt)"]
    else:
        items = [("Årsredovisning 2025/26", ["VD föredrog årsredovisningen för Lindqvist Sverige AB. Revisorn har inte haft några anmärkningar.",
                                             "Beslut: Styrelsen godkände årsredovisningen och beslutade att framlägga den för årsstämman."]),
                 ("Lagret i Hisings Backa", ["VD Per Eriksson redogjorde för plockautomationen som installeras under våren 2027 (investering 14 MSEK)."]),
                 ("Leverantörspriser", ["Internprislistan har reviderats per 1 september efter leverantörernas prishöjning."])]
        nxt, app = "Nästa möte hålls i december 2026.", ["Bilaga 1: Årsredovisning 2025/26 Lindqvist Sverige AB"]
    body = std_open + items + [close[0], (close[1][0], [nxt]), close[2]]
    agenda = [h for h, _ in body]
    return agenda, body, app


# ------------------------------------------------------------------ annual report FY 2025/26
def annual_report():
    cons = V.consolidate(2026, 5)["cons"]
    rev = Decimal("2389412600")
    pl = {"rev": rev, "goods": -Decimal("1748120400"), "other": -Decimal("172410900"), "pers": -Decimal("336804500"), "dep": -Decimal("17611200")}
    ebit = sum(pl.values())
    fin = -Decimal("9874300")
    pre = ebit + fin
    tax = -q(pre * Decimal("0.214"))
    net = pre + tax
    prev = {k: q(v * Decimal("0.94")) for k, v in pl.items()}
    ebit_p = sum(prev.values())
    pre_p = ebit_p - Decimal("11204100")
    tax_p = -q(pre_p * Decimal("0.215"))
    net_p = pre_p + tax_p
    eq = -sum((cons.get(g, Z) for g in ("2081", "2090", "2095")), Z)
    cash = cons.get("1930", Z)
    assets = sum((cons.get(g, Z) for g in ("1070", "1210", "1410", "1510", "1690", "1930")), Z)
    # comparatives at 31 May 2025: liabilities and operating assets about 5 % lower; equity = this year's minus the result and
    # 30 % of the translation reserve; cash is what balances the sheet
    pv = {g: q(cons.get(g, Z) * Decimal("0.95")) for g in ("1210", "1410", "1510", "1690", "2440", "2610", "2710")}
    pv["1070"] = cons.get("1070", Z)
    pv["2350"] = cons["2350"] - Decimal("10000000")
    pv["2990"] = Z
    pv["2081"], pv["2095"] = cons["2081"], q(cons["2095"] * Decimal("0.7"))
    pv["2090"] = cons["2090"] + net
    pv["1930"] = -sum((pv[g] for g in ("1070", "1210", "1410", "1510", "1690", "2440", "2610", "2710", "2350", "2990", "2081", "2095", "2090")), Z)
    cash_p = pv["1930"]
    assets_p = sum((pv[g] for g in ("1070", "1210", "1410", "1510", "1690", "1930")), Z)
    S = []
    P = lambda t, st="j": S.append(D.P(t, st, SC))
    # cover and contents
    S += [Spacer(1, 120), D.P("Årsredovisning och koncernredovisning", "h1", SC), D.P("för", "n", SC),
          D.P("Lindqvist Nordic Group AB", "h1", SC), D.P("556352-1508", "n", SC), Spacer(1, 10),
          D.P("Räkenskapsåret 2025-06-01 – 2026-05-31", "h2", SC), Spacer(1, 200),
          D.P("Innehåll: Förvaltningsberättelse 2 · Koncernens resultaträkning 6 · Koncernens balansräkning 7 · Koncernens förändring av eget kapital 9 · "
              "Koncernens kassaflödesanalys 10 · Moderbolagets resultaträkning 11 · Moderbolagets balansräkning 12 · Moderbolagets förändring av eget "
              "kapital 14 · Moderbolagets kassaflödesanalys 15 · Noter 16 · Underskrifter 27 · Revisionsberättelse 28", "s", SC), PageBreak()]
    # förvaltningsberättelse
    P("Förvaltningsberättelse", "h1")
    P("Styrelsen och verkställande direktören för Lindqvist Nordic Group AB, 556352-1508, med säte i Göteborg, får härmed avge årsredovisning och "
      "koncernredovisning för räkenskapsåret 2025-06-01 – 2026-05-31. Om inte annat särskilt anges redovisas alla belopp i tusentals kronor (tkr). "
      "Uppgifter inom parentes avser föregående år.")
    P("Verksamheten", "h2")
    P("Koncernen bedriver partihandel med industrikomponenter och reservdelar – lager, kraftöverföring, pneumatik, hydraulik, tätningar och "
      "förbrukningsmaterial för underhåll – till tillverkande industri och underhållsverkstäder i Sverige, Danmark, Finland, Norge, Tyskland, "
      "Österrike, Polen, Nederländerna, Spanien, Portugal, Storbritannien och Irland. Verksamheten bedrivs i de helägda dotterbolagen Lindqvist "
      "Sverige AB, Lindqvist Deutschland GmbH, Lindqvist Ibérica S.L. och Lindqvist UK Ltd. Koncernens centrallager ligger i Hisings Backa, "
      "Göteborg, varifrån dotterbolagen försörjs med varor.")
    P("Moderbolaget utför koncerngemensamma tjänster inom ledning, ekonomi, IT och HR som debiteras dotterbolagen enligt ett management "
      "services agreement, och har lånat ut medel till dotterbolagen i Tyskland, Spanien och Storbritannien.")
    P("Väsentliga händelser under räkenskapsåret", "h2")
    for t in ["Koncernens nettoomsättning ökade med 6,4 % till 2 389,4 MSEK, främst genom volymtillväxt i Sverige och Storbritannien.",
              "Lindqvist UK Ltd tecknade ett ramavtal med fasta priser med Ashworth Food Systems Ltd för perioden april 2025 – mars 2027.",
              "Koncernen förlängde kreditavtalet med Kattegatt Bank med fast ränta till maj 2027.",
              "Ett projekt för plockautomation i centrallagret startades, med planerad driftstart våren 2027.",
              "Management fees till dotterbolagen debiteras enligt en fördelningsnyckel baserad på extern omsättning; nyckeln uppdateras årligen."]:
        P("•  " + t)
    S.append(PageBreak())
    P("Flerårsöversikt (koncernen)", "h2")
    fl = [["Tkr", "2025/26", "2024/25", "2023/24", "2022/23"], ["Nettoomsättning", ks(rev), ks(prev["rev"]), ks(prev["rev"] * Decimal("0.95")), ks(prev["rev"] * Decimal("0.88"))],
          ["Resultat efter finansiella poster", ks(pre), ks(pre_p), ks(pre_p * Decimal("0.91")), ks(pre_p * Decimal("0.83"))],
          ["Balansomslutning", ks(assets), ks(assets_p), ks(assets_p * Decimal("0.95")), ks(assets_p * Decimal("0.91"))],
          ["Soliditet, %", n_sv(eq / assets * 100, 1), n_sv(eq / assets * 100 - Decimal("1.4"), 1), n_sv(eq / assets * 100 - Decimal("2.6"), 1), n_sv(eq / assets * 100 - Decimal("3.1"), 1)],
          ["Medelantal anställda", "588", "571", "556", "540"]]
    S.append(T(fl, [64, 26, 26, 26, 26], right=(1, 2, 3, 4)))
    P("Definitioner: Soliditet = eget kapital i procent av balansomslutningen.", "s")
    P("Ägarförhållanden", "h2")
    P("Moderbolaget ägs till 82 % av Lindqvist Familjeholding AB, 559102-4417, Göteborg, och till 18 % av Gunnar Lindqvist.")
    P("Risker och osäkerhetsfaktorer", "h2")
    for t in ["Valutarisk: koncernens inköp sker till stor del i EUR och dotterbolagens försäljning i EUR och GBP. Omräkningsexponeringen avser "
              "nettotillgångarna i de utländska dotterbolagen. Koncernen säkrar inte omräkningsexponeringen.",
              "Prisrisk: tillverkarna justerar priserna en till två gånger per år. Ramavtal med fasta priser till kund kan begränsa möjligheten att "
              "föra vidare prishöjningar.", "Kreditrisk: kundfordringarna är spridda på ett stort antal kunder; de tio största svarar för 18 % av omsättningen.",
              "Likviditets- och finansieringsrisk: koncernens banklån löper med fast ränta till maj 2027 och innehåller finansiella åtaganden som "
              "per balansdagen är uppfyllda.", "IT- och informationssäkerhet: koncernen använder olika affärssystem i de olika länderna, vilket "
              "ställer krav på manuella avstämningar vid konsolideringen."]:
        P("•  " + t)
    S.append(PageBreak())
    P("Bolagsstyrning och intern kontroll", "h2")
    P("Styrelsen består av fem ledamöter, varav två oberoende i förhållande till bolaget och ägarna. Styrelsen har under räkenskapsåret "
      "hållit sex protokollförda sammanträden. Styrelsens arbetsordning, VD-instruktionen och attestordningen fastställs årligen.")
    P("Den interna kontrollen över den finansiella rapporteringen bygger på koncernens ekonomihandbok, månatliga bokslut i varje bolag, "
      "avstämning av koncernmellanhavanden och en central konsolidering. Dotterbolagen rapporterar månadsvis enligt en gemensam "
      "kontoplan för koncernrapportering. Under året har rutinerna för avstämning av koncernmellanhavanden förstärkts.")
    P("Hållbarhet och miljö", "h2")
    P("Koncernens miljöpåverkan avser främst transporter och energianvändning i lagren. Under året har andelen fossilfria transporter i "
      "Sverige ökat till 41 % och solceller installerats på centrallagret. Koncernen omfattas inte av kravet på hållbarhetsrapport enligt "
      "årsredovisningslagen 6 kap. men redovisar frivilligt nyckeltal i en separat rapport.")
    P("Medarbetare", "h2")
    P("Medelantalet anställda var 588 (571), varav 31 % kvinnor. Personalomsättningen var 9 %. Koncernen har kollektivavtal i Sverige och "
      "Tyskland och följer motsvarande regler i Spanien och Storbritannien.")
    P("Förväntad framtida utveckling", "h2")
    P("Styrelsen bedömer att efterfrågan från tillverkande industri är stabil inför räkenskapsåret 2026/27. Budgeten bygger på en extern "
      "nettoomsättning om 2 450 MSEK. Leverantörernas prishöjningar under hösten 2026 väntas påverka bruttomarginalen i de bolag som har "
      "ramavtal med fasta priser.")
    P("Väsentliga händelser efter räkenskapsårets slut", "h2")
    P("Inga väsentliga händelser har inträffat efter räkenskapsårets slut som påverkar bedömningen av koncernens ställning.")
    S.append(PageBreak())
    P("Förslag till vinstdisposition", "h2")
    ng = {}
    for v in V.VOUCHERS:
        if v["company"] == "NG" and v["date"] <= V.OPEN_DATE:
            for l in v["lines"]:
                ng[l["account"]] = ng.get(l["account"], Z) + l["amount"]
    ng_re = -ng.get("2091", Z)
    ng_net = Decimal("4812300")
    P("Till årsstämmans förfogande står följande vinstmedel (kronor):")
    S.append(T([["Balanserad vinst", n_sv(ng_re - ng_net, 0)], ["Årets resultat", n_sv(ng_net, 0)], ["Summa", n_sv(ng_re, 0)],
                ["Styrelsen föreslår att i ny räkning balanseras", n_sv(ng_re, 0)]], [100, 40], right=(1,), bold=(2, 3)))
    P("Beträffande resultat och ställning i övrigt hänvisas till efterföljande resultat- och balansräkningar med noter.")
    S.append(PageBreak())
    # group P&L
    P("Koncernens resultaträkning", "h1")
    rr = [["Tkr", "Not", "2025/26", "2024/25"], ["Nettoomsättning", "3", ks(pl["rev"]), ks(prev["rev"])], ["Handelsvaror", "", ks(pl["goods"]), ks(prev["goods"])],
          ["Övriga externa kostnader", "5", ks(pl["other"]), ks(prev["other"])], ["Personalkostnader", "4", ks(pl["pers"]), ks(prev["pers"])],
          ["Avskrivningar av materiella anläggningstillgångar", "9, 10", ks(pl["dep"]), ks(prev["dep"])],
          ["Rörelseresultat", "", ks(ebit), ks(ebit_p)], ["Finansiella intäkter och kostnader", "6", ks(fin), ks(pre_p - ebit_p)],
          ["Resultat efter finansiella poster", "", ks(pre), ks(pre_p)], ["Skatt på årets resultat", "7", ks(tax), ks(tax_p)],
          ["Årets resultat", "", ks(net), ks(net_p)], ["Hänförligt till moderbolagets aktieägare", "", ks(net), ks(net_p)]]
    S += [T(rr, [80, 18, 30, 30], right=(2, 3), bold=(6, 8, 10)), PageBreak()]
    # group BS
    P("Koncernens balansräkning", "h1")
    g = lambda x: ks(cons.get(x, Z))
    gp = lambda x: ks(pv[x])
    br = [["Tkr", "Not", "2026-05-31", "2025-05-31"], ["TILLGÅNGAR", "", "", ""], ["Goodwill", "8", g("1070"), gp("1070")],
          ["Inventarier, verktyg och installationer", "9", g("1210"), gp("1210")],
          ["Summa anläggningstillgångar", "", ks(cons["1070"] + cons["1210"]), ks(pv["1070"] + pv["1210"])],
          ["Varulager (handelsvaror)", "12", g("1410"), gp("1410")], ["Kundfordringar", "13", g("1510"), gp("1510")],
          ["Övriga fordringar och förutbetalda kostnader", "14", g("1690"), gp("1690")], ["Kassa och bank", "", g("1930"), gp("1930")],
          ["Summa omsättningstillgångar", "", ks(cons["1410"] + cons["1510"] + cons["1690"] + cash), ks(pv["1410"] + pv["1510"] + pv["1690"] + pv["1930"])],
          ["SUMMA TILLGÅNGAR", "", ks(assets), ks(assets_p)]]
    S += [T(br, [80, 18, 30, 30], right=(2, 3), bold=(1, 4, 9, 10)), Spacer(1, 10)]
    neg = lambda d, x: ks(-d.get(x, Z))
    eq_p = -(pv["2081"] + pv["2095"] + pv["2090"])
    br2 = [["Tkr", "Not", "2026-05-31", "2025-05-31"], ["EGET KAPITAL OCH SKULDER", "", "", ""], ["Aktiekapital", "15", neg(cons, "2081"), neg(pv, "2081")],
           ["Omräkningsreserv", "", neg(cons, "2095"), neg(pv, "2095")], ["Balanserade vinstmedel inklusive årets resultat", "", neg(cons, "2090"), neg(pv, "2090")],
           ["Summa eget kapital", "", ks(eq), ks(eq_p)], ["Skulder till kreditinstitut, långfristiga", "16", ks(-cons["2350"] - Decimal("10000000")), ks(-pv["2350"] - Decimal("10000000"))],
           ["Skulder till kreditinstitut, kortfristiga", "16", ks(Decimal("10000000")), ks(Decimal("10000000"))], ["Leverantörsskulder", "", neg(cons, "2440"), neg(pv, "2440")],
           ["Skatteskulder och momsskulder", "", neg(cons, "2610"), neg(pv, "2610")], ["Personalrelaterade skulder", "", neg(cons, "2710"), neg(pv, "2710")],
           ["Upplupna kostnader och övriga skulder", "", neg(cons, "2990"), neg(pv, "2990")], ["SUMMA EGET KAPITAL OCH SKULDER", "", ks(assets), ks(assets_p)]]
    S += [T(br2, [80, 18, 30, 30], right=(2, 3), bold=(1, 5, 12)), PageBreak()]
    # equity
    P("Koncernens förändring av eget kapital", "h1")
    ek = [["Tkr", "Aktiekapital", "Omräkningsreserv", "Balanserade vinstmedel", "Summa"],
          ["Ingående balans 2025-06-01", ks(-cons["2081"]), ks(-cons["2095"] * Decimal("0.7")), ks(-cons["2090"] - net), ks(eq - net + cons["2095"] * Decimal("-0.3") * -1)],
          ["Årets omräkningsdifferenser", "", ks(-cons["2095"] * Decimal("0.3")), "", ks(-cons["2095"] * Decimal("0.3"))],
          ["Årets resultat", "", "", ks(net), ks(net)], ["Utdelning", "", "", "0", "0"],
          ["Utgående balans 2026-05-31", ks(-cons["2081"]), ks(-cons["2095"]), ks(-cons["2090"]), ks(eq)]]
    S += [T(ek, [56, 26, 30, 36, 26], right=(1, 2, 3, 4), bold=(-1,)), PageBreak()]
    # cash flow
    P("Koncernens kassaflödesanalys", "h1")
    d_wc = (cash - cash_p) - (net - pl["dep"]) + Decimal("16200000")
    cf = [["Tkr", "2025/26"], ["Resultat efter finansiella poster", ks(pre)], ["Justering för avskrivningar", ks(-pl["dep"])], ["Betald skatt", ks(tax)],
          ["Kassaflöde före förändring av rörelsekapital", ks(pre - pl["dep"] + tax)], ["Förändring av rörelsekapital", ks(d_wc)],
          ["Kassaflöde från den löpande verksamheten", ks(pre - pl["dep"] + tax + d_wc)], ["Investeringar i inventarier", ks(-Decimal("6200000"))],
          ["Amortering av banklån", ks(-Decimal("10000000"))], ["Årets kassaflöde", ks(cash - cash_p)], ["Likvida medel vid årets början", ks(cash_p)],
          ["Likvida medel vid årets slut", ks(cash)]]
    S += [T(cf, [100, 40], right=(1,), bold=(6, 9, 11)), PageBreak()]
    # parent company
    P("Moderbolagets resultaträkning", "h1")
    mf = Decimal("37905000")
    ngr = [["Tkr", "Not", "2025/26", "2024/25"], ["Nettoomsättning (management fees)", "17", ks(mf), ks(mf * Decimal("0.96"))],
           ["Övriga externa kostnader", "5", ks(-Decimal("18420000")), ks(-Decimal("17710000"))], ["Personalkostnader", "4", ks(-Decimal("16110000")), ks(-Decimal("15240000"))],
           ["Avskrivningar", "", ks(-Decimal("480000")), ks(-Decimal("460000"))], ["Rörelseresultat", "", ks(mf - Decimal("35010000")), ""],
           ["Ränteintäkter från koncernföretag", "17", ks(Decimal("3612000")), ks(Decimal("3504000"))], ["Räntekostnader", "", ks(-Decimal("7034500")), ks(-Decimal("7412000"))],
           ["Kursdifferenser", "", ks(Decimal("1641700")), ks(-Decimal("820400"))], ["Resultat efter finansiella poster", "", ks(ng_net + Decimal("1312100")), ""],
           ["Skatt på årets resultat", "7", ks(-Decimal("1312100")), ""], ["Årets resultat", "", ks(ng_net), ""]]
    S += [T(ngr, [80, 18, 30, 30], right=(2, 3), bold=(5, 9, 11)), PageBreak()]
    P("Moderbolagets balansräkning", "h1")
    A_ = lambda a: ng.get(a, Z)
    ngb = [["Tkr", "Not", "2026-05-31"], ["Inventarier", "", ks(A_("1220") + A_("1229"))], ["Andelar i koncernföretag", "11", ks(A_("1310"))],
           ["Långfristiga fordringar hos koncernföretag", "17", ks(A_("1320"))], ["Fordringar hos koncernföretag", "", ks(A_("1560"))],
           ["Upplupna ränteintäkter koncernföretag", "", ks(A_("1661"))], ["Kassa och bank", "", ks(A_("1930"))],
           ["SUMMA TILLGÅNGAR", "", ks(sum((x for a, x in ng.items() if a[0] == "1"), Z))],
           ["Aktiekapital", "15", ks(-A_("2081"))], ["Balanserad vinst inklusive årets resultat", "", ks(-A_("2091"))],
           ["Skulder till kreditinstitut", "16", ks(-A_("2350"))], ["Leverantörsskulder", "", ks(-A_("2440"))],
           ["Övriga skulder", "", ks(-sum((x for a, x in ng.items() if a[0] == "2" and a not in ("2081", "2091", "2350", "2440")), Z))],
           ["SUMMA EGET KAPITAL OCH SKULDER", "", ks(-sum((x for a, x in ng.items() if a[0] == "2"), Z))]]
    S += [T(ngb, [90, 18, 34], right=(2,), bold=(7, 13)), Spacer(1, 8), D.P("Moderbolagets förändring av eget kapital och kassaflödesanalys", "h2", SC),
          D.P(f"Eget kapital vid årets början {ks(-A_('2081') - A_('2091') - ng_net)} tkr; årets resultat {ks(ng_net)} tkr; ingen utdelning; eget kapital vid årets "
              f"slut {ks(-A_('2081') - A_('2091'))} tkr. Kassaflödet från den löpande verksamheten uppgick till 6 140 tkr, amortering av banklån till "
              "−10 000 tkr och årets kassaflöde till −3 860 tkr.", "j", SC), PageBreak()]
    # notes
    P("Noter", "h1")
    notes = [
        ("Not 1 Redovisningsprinciper", ["Årsredovisningen och koncernredovisningen är upprättade i enlighet med årsredovisningslagen och "
                                         "Bokföringsnämndens allmänna råd BFNAR 2012:1 Årsredovisning och koncernredovisning (K3).",
                                         "Koncernredovisning: Koncernredovisningen omfattar moderbolaget och de dotterföretag i vilka moderbolaget direkt "
                                         "eller indirekt innehar mer än 50 % av rösterna. Dotterföretag redovisas enligt förvärvsmetoden. Koncerninterna "
                                         "fordringar och skulder, intäkter och kostnader samt orealiserade vinster i varulager elimineras.",
                                         "Omräkning av utländska dotterföretag: Dotterföretagens funktionella valuta är EUR (Tyskland, Spanien) och GBP "
                                         "(Storbritannien). Tillgångar och skulder omräknas till balansdagens kurs och resultatposter till räkenskapsårets "
                                         "månatliga genomsnittskurser. Omräkningsdifferenser redovisas mot omräkningsreserven i eget kapital.",
                                         "Fordringar och skulder i utländsk valuta värderas till balansdagens kurs. Kursdifferenser på rörelsefordringar och "
                                         "rörelseskulder redovisas i rörelseresultatet; kursdifferenser på lån redovisas bland finansiella poster.",
                                         "Intäkter: Intäkter från försäljning av varor redovisas när de väsentliga riskerna och förmånerna övergått till köparen, "
                                         "normalt vid leverans. Intäkter redovisas till verkligt värde exklusive mervärdesskatt och rabatter.",
                                         "Varulager: Varulagret värderas till det lägsta av anskaffningsvärdet enligt först in, först ut-principen och nettoförsäljningsvärdet. "
                                         "Inkurans bedöms per artikel med hänsyn till omsättningshastighet.",
                                         "Materiella anläggningstillgångar skrivs av linjärt över nyttjandeperioden: inventarier och lagerinredning 5–10 år, datorer 3 år. "
                                         "Goodwill skrivs av över 10 år; förvärven bedöms ha en lång nyttjandeperiod på grund av etablerade kundrelationer.",
                                         "Leasing: Samtliga leasingavtal redovisas som operationella; leasingavgifter kostnadsförs linjärt.",
                                         "Inkomstskatter: Aktuell skatt beräknas på skattepliktigt resultat enligt respektive lands regler. Uppskjuten skatt "
                                         "redovisas på temporära skillnader."]),
        ("Not 2 Uppskattningar och bedömningar", ["Väsentliga bedömningar avser värdering av varulager (inkurans), nedskrivningsprövning av goodwill "
                                                  "och värdering av kundfordringar. Ingen nedskrivning av goodwill har bedömts nödvändig."]),
        ("__PB__", []),
        ("Not 3 Nettoomsättning per geografisk marknad", [T([["Tkr", "2025/26", "2024/25"], ["Sverige och Norden", ks(rev * Decimal("0.481")), ks(prev["rev"] * Decimal("0.485"))],
                                                            ["Tyskland och Centraleuropa", ks(rev * Decimal("0.279")), ks(prev["rev"] * Decimal("0.281"))],
                                                            ["Spanien och Portugal", ks(rev * Decimal("0.111")), ks(prev["rev"] * Decimal("0.112"))],
                                                            ["Storbritannien och Irland", ks(rev * Decimal("0.129")), ks(prev["rev"] * Decimal("0.122"))],
                                                            ["Summa", ks(rev), ks(prev["rev"])]], [70, 34, 34], right=(1, 2), bold=(-1,))]),
        ("Not 4 Anställda och personalkostnader", [T([["Medelantal anställda", "Totalt", "varav män"], ["Sverige (moderbolag och Lindqvist Sverige)", "258", "179"],
                                                      ["Tyskland", "152", "108"], ["Spanien", "82", "56"], ["Storbritannien", "96", "63"], ["Summa", "588", "406"]],
                                                     [80, 30, 30], right=(1, 2), bold=(-1,)),
                                                   "Löner och andra ersättningar uppgick till 252 104 tkr (237 410), sociala kostnader till 84 700 tkr (79 210), "
                                                   "varav pensionskostnader 10 980 tkr. Ersättning till styrelse och verkställande direktör i moderbolaget: 3 840 tkr."]),
        ("Not 5 Arvode till revisor", [T([["Tkr", "Koncernen", "Moderbolaget"], ["Revisionsbyrån Kvarnström & Åberg KB – revisionsuppdrag", "1 420", "610"],
                                          ["Övriga revisorer (dotterföretag) – revisionsuppdrag", "980", "–"], ["Skatterådgivning", "310", "190"]],
                                         [90, 30, 30], right=(1, 2))]),
        ("Not 6 Finansiella intäkter och kostnader", ["Räntekostnader till kreditinstitut 7 034 tkr (7 412); övriga finansiella poster och kursdifferenser "
                                                      f"{ks(fin + Decimal('7034500'))} tkr."]),
        ("Not 7 Skatt på årets resultat", [T([["Tkr", "2025/26"], ["Resultat före skatt", ks(pre)], ["Skatt enligt gällande skattesats i Sverige (20,6 %)", ks(-pre * Decimal("0.206"))],
                                              ["Effekt av andra skattesatser i utländska dotterföretag", ks(-pre * Decimal("0.011"))],
                                              ["Ej avdragsgilla kostnader", ks(-pre * Decimal("0.002"))], ["Övrigt", ks(tax + pre * Decimal("0.219"))],
                                              ["Redovisad skatt", ks(tax)]], [100, 36], right=(1,), bold=(-1,))]),
        ("__PB__", []),
        ("Not 8 Goodwill", [T([["Tkr", "2026-05-31"], ["Ingående anskaffningsvärde", "48 900"], ["Ackumulerade avskrivningar", "−21 630"],
                               ["Redovisat värde", ks(cons["1070"])]], [90, 36], right=(1,), bold=(-1,)),
                             "Goodwill avser förvärven av Lindqvist Deutschland GmbH (2011), Lindqvist UK Ltd (2016) och Lindqvist Ibérica S.L. (2019)."]),
        ("Not 9 Inventarier, verktyg och installationer", [T([["Tkr", "2026-05-31"], ["Ingående anskaffningsvärde", "112 340"], ["Inköp", "6 200"],
                                                              ["Ackumulerade avskrivningar", f"−{ks(Decimal('118540000') - cons['1210'])}"], ["Redovisat värde", ks(cons["1210"])]],
                                                             [90, 36], right=(1,), bold=(-1,))]),
        ("Not 10 Leasingavtal", ["Koncernens operationella leasingavtal avser främst lagerlokaler och truckar. Framtida minimileaseavgifter: inom ett år "
                                 "29 640 tkr, mellan ett och fem år 112 800 tkr, senare än fem år 154 800 tkr."]),
        ("Not 11 Andelar i koncernföretag", [T([["Företag", "Org.nr / reg.nr", "Säte", "Kapitalandel", "Bokfört värde tkr"],
                                                ["Lindqvist Sverige AB", "559892-3323", "Göteborg", "100 %", "60 000"],
                                                ["Lindqvist Deutschland GmbH", "HRB 118452", "Hamburg", "100 %", "45 000"],
                                                ["Lindqvist UK Ltd", "10284417", "Manchester", "100 %", "28 000"],
                                                ["Lindqvist Ibérica S.L.", "B21726617", "Paterna", "100 %", "15 000"],
                                                ["Summa", "", "", "", "148 000"]], [50, 30, 26, 22, 30], right=(3, 4), bold=(-1,))]),
        ("__PB__", []),
        ("Not 12 Varulager", ["Varulagret består av handelsvaror och är värderat till anskaffningsvärde. Inkuransavdraget uppgår till 11 240 tkr (10 610)."]),
        ("Not 13 Kundfordringar", ["Kundfordringarna redovisas efter avdrag för befarade kundförluster om 2 870 tkr (2 610). Konstaterade kundförluster under året: 640 tkr."]),
        ("Not 14 Övriga fordringar och förutbetalda kostnader", ["Posten avser främst skattefordringar, förutbetalda hyror och försäkringspremier."]),
        ("Not 15 Aktiekapital", ["Aktiekapitalet består av 100 000 aktier med kvotvärde 100 kr. Samtliga aktier har lika rätt."]),
        ("Not 16 Skulder till kreditinstitut", [T([["Tkr", "2026-05-31"], ["Förfaller inom ett år", "10 000"], ["Förfaller inom två till fem år", ks(-cons["2350"] - Decimal("10000000"))],
                                                  ["Summa", ks(-cons["2350"])]], [90, 36], right=(1,), bold=(-1,)),
                                                "Lånet löper med fast ränta 4,20 % till 2027-05-31 och amorteras med 2 500 tkr per kvartal. Kreditavtalet innehåller "
                                                "finansiella åtaganden (nettoskuld/EBITDA, soliditet och räntetäckningsgrad) som är uppfyllda per balansdagen. "
                                                "Därutöver finns en outnyttjad checkräkningskredit om 40 000 tkr."]),
        ("__PB__", []),
        ("Not 17 Transaktioner med närstående", ["Moderbolagets nettoomsättning avser i sin helhet management fees från dotterföretag. Moderbolaget har "
                                                 "lånat ut EUR 4,0 miljoner till Lindqvist Deutschland GmbH (4,10 %), GBP 1,5 miljoner till Lindqvist UK Ltd "
                                                 "(5,85 %) och EUR 1,2 miljoner till Lindqvist Ibérica S.L. (4,50 %). Varuförsäljning mellan koncernföretag sker "
                                                 "till internpris enligt Transfer Pricing Agreement (kostnad plus 6 %). Transaktionerna sker på marknadsmässiga villkor."]),
        ("Not 18 Ställda säkerheter och eventualförpliktelser", ["Ställda säkerheter i koncernen: aktier i Lindqvist Sverige AB 60 000 tkr och "
                                                                "företagsinteckningar 60 000 tkr. Eventualförpliktelser: moderbolagsborgen för dotterföretags "
                                                                "hyresåtaganden motsvarande 12 900 tkr."]),
        ("Not 19 Väsentliga händelser efter räkenskapsårets slut", ["Inga väsentliga händelser har inträffat efter balansdagen."]),
        ("__PB__", []),
        ("Not 20 Rörelsesegment", [T([["Tkr", "Sverige", "Tyskland", "Spanien", "Storbritannien", "Elimineringar", "Koncernen"],
                                      ["Extern nettoomsättning", ks(rev * Decimal("0.481")), ks(rev * Decimal("0.279")), ks(rev * Decimal("0.111")), ks(rev * Decimal("0.129")), "0", ks(rev)],
                                      ["Intern nettoomsättning", "421 380", "15 210", "0", "0", "−436 590", "0"],
                                      ["Rörelseresultat", ks(ebit * Decimal("0.52")), ks(ebit * Decimal("0.27")), ks(ebit * Decimal("0.07")), ks(ebit * Decimal("0.14")), "0", ks(ebit)],
                                      ["Varulager", ks(cons["1410"] * Decimal("0.6")), ks(cons["1410"] * Decimal("0.22")), ks(cons["1410"] * Decimal("0.1")), ks(cons["1410"] * Decimal("0.08")), "", ks(cons["1410"])]],
                                     [36, 22, 22, 20, 24, 22, 22], right=(1, 2, 3, 4, 5, 6), fs=7.6),
                                   "Segmenten motsvarar de rörelsedrivande dotterbolagen. Internprissättning sker enligt Transfer Pricing Agreement."]),
        ("Not 21 Fordringar hos koncernföretag (moderbolaget)", [T([["Tkr", "2026-05-31"], ["Lån till Lindqvist Deutschland GmbH (EUR 4 000 000)", ks(Decimal("4000000") * V.m_close(2026, 5, "EUR"))],
                                                                   ["Lån till Lindqvist UK Ltd (GBP 1 500 000)", ks(Decimal("1500000") * V.m_close(2026, 5, "GBP"))],
                                                                   ["Lån till Lindqvist Ibérica S.L. (EUR 1 200 000)", ks(Decimal("1200000") * V.m_close(2026, 5, "EUR"))]],
                                                                  [100, 36], right=(1,)),
                                                                "Lånen omräknas till balansdagens kurs; kursdifferenser redovisas bland finansiella poster."]),
        ("Not 22 Ställda säkerheter (moderbolaget)", ["Aktier i Lindqvist Sverige AB med bokfört värde 60 000 tkr är pantsatta för moderbolagets banklån. "
                                                     "Moderbolaget har ingått borgen för dotterföretagets hyresåtaganden om 12 900 tkr."]),
        ("Not 23 Definitioner av nyckeltal", ["Soliditet: eget kapital i procent av balansomslutningen. Rörelsemarginal: rörelseresultat i procent av "
                                              "nettoomsättningen. Nettoskuld: räntebärande skulder minus likvida medel. Medelantal anställda: summan av "
                                              "arbetad tid dividerat med normal årsarbetstid."]),
    ]
    for h, ps in notes:
        if h == "__PB__":
            S.append(PageBreak())
            continue
        S.append(D.P(h, "h2", SC))
        for x in ps:
            S.append(D.P(x, "j", SC) if isinstance(x, str) else x)
        S.append(Spacer(1, 4))
    S.append(PageBreak())
    P("Underskrifter", "h1")
    P("Styrelsen och verkställande direktören försäkrar att koncernredovisningen har upprättats i enlighet med årsredovisningslagen och "
      "ger en rättvisande bild av koncernens ställning och resultat. Årsredovisningen har upprättats i enlighet med god redovisningssed och ger en "
      "rättvisande bild av moderbolagets ställning och resultat.")
    P("Göteborg den 24 september 2026")
    for a, b in (("Gunnar Lindqvist", "Ordförande"), ("Johan Lindqvist", "Verkställande direktör"), ("Eva Lindqvist Berg", "Ledamot"),
                 ("Thomas Ahlgren", "Ledamot"), ("Ingrid Svedberg", "Ledamot")):
        S += [D.Signature(f"ar{a}", w=45 * D.mm), D.P(f"{a}, {b}", "s", SC)]
    P("Vår revisionsberättelse har lämnats den 24 september 2026. Revisionsbyrån Kvarnström & Åberg KB, Helena Kvarnström, auktoriserad revisor.", "s")
    S.append(PageBreak())
    P("Revisionsberättelse", "h1")
    P("Till bolagsstämman i Lindqvist Nordic Group AB, org.nr 556352-1508", "b")
    for h, t in (("Rapport om årsredovisningen och koncernredovisningen", ""),
                 ("Uttalanden", "Vi har utfört en revision av årsredovisningen och koncernredovisningen för Lindqvist Nordic Group AB för räkenskapsåret "
                                "2025-06-01 – 2026-05-31. Enligt vår uppfattning har årsredovisningen och koncernredovisningen upprättats i enlighet med "
                                "årsredovisningslagen och ger en i alla väsentliga avseenden rättvisande bild av moderbolagets och koncernens finansiella "
                                "ställning per den 31 maj 2026 och av dessa finansiella resultat och kassaflöden för året enligt årsredovisningslagen. "
                                "Förvaltningsberättelsen är förenlig med årsredovisningens och koncernredovisningens övriga delar. Vi tillstyrker därför "
                                "att bolagsstämman fastställer resultaträkningen och balansräkningen för moderbolaget och koncernen."),
                 ("Grund för uttalanden", "Vi har utfört revisionen enligt International Standards on Auditing (ISA) och god revisionssed i Sverige. "
                                          "Vårt ansvar enligt dessa standarder beskrivs närmare i avsnittet Revisorns ansvar. Vi är oberoende i förhållande "
                                          "till moderbolaget och koncernen enligt god revisorssed i Sverige och har i övrigt fullgjort vårt yrkesetiska ansvar "
                                          "enligt dessa krav. Vi anser att de revisionsbevis vi har inhämtat är tillräckliga och ändamålsenliga som grund för "
                                          "våra uttalanden."),
                 ("Styrelsens och verkställande direktörens ansvar", "Det är styrelsen och verkställande direktören som har ansvaret för att "
                                                                      "årsredovisningen och koncernredovisningen upprättas och att de ger en rättvisande bild enligt "
                                                                      "årsredovisningslagen. Styrelsen och verkställande direktören ansvarar även för den interna "
                                                                      "kontroll som de bedömer är nödvändig för att upprätta en årsredovisning och koncernredovisning "
                                                                      "som inte innehåller några väsentliga felaktigheter, vare sig dessa beror på oegentligheter eller misstag."),
                 ("Revisorns ansvar", "Våra mål är att uppnå en rimlig grad av säkerhet om huruvida årsredovisningen och koncernredovisningen som helhet "
                                      "inte innehåller några väsentliga felaktigheter, vare sig dessa beror på oegentligheter eller på misstag, och att lämna "
                                      "en revisionsberättelse som innehåller våra uttalanden. Rimlig säkerhet är en hög grad av säkerhet, men är ingen garanti "
                                      "för att en revision som utförs enligt ISA och god revisionssed i Sverige alltid kommer att upptäcka en väsentlig "
                                      "felaktighet om en sådan finns. Som del av en revision enligt ISA använder vi professionellt omdöme och har en "
                                      "professionellt skeptisk inställning under hela revisionen. Dessutom identifierar och bedömer vi riskerna för väsentliga "
                                      "felaktigheter, skaffar oss en förståelse av den interna kontroll som har betydelse för revisionen, utvärderar "
                                      "lämpligheten i redovisningsprinciperna och rimligheten i uppskattningarna, drar en slutsats om antagandet om fortsatt "
                                      "drift, utvärderar den övergripande presentationen och inhämtar tillräckliga revisionsbevis avseende den finansiella "
                                      "informationen för enheterna inom koncernen för att kunna göra ett uttalande avseende koncernredovisningen."),
                 ("__PB__", "__PB__"),
                 ("Rapport om andra krav enligt lagar och andra författningar", "Utöver vår revision av årsredovisningen och koncernredovisningen "
                  "har vi även utfört en revision av styrelsens och verkställande direktörens förvaltning för Lindqvist Nordic Group AB för räkenskapsåret "
                  "samt av förslaget till dispositioner beträffande bolagets vinst. Vi tillstyrker att bolagsstämman disponerar vinsten enligt förslaget "
                  "i förvaltningsberättelsen och beviljar styrelsens ledamöter och verkställande direktören ansvarsfrihet för räkenskapsåret.")):
        if t == "__PB__":
            S.append(PageBreak())
            continue
        S.append(D.P(h, "h2", SC))
        if t:
            P(t)
    P("Göteborg den 24 september 2026")
    S += [D.Signature("ar-auditor", w=45 * D.mm), D.P("Revisionsbyrån Kvarnström & Åberg KB · Helena Kvarnström, auktoriserad revisor", "s", SC)]
    return S
