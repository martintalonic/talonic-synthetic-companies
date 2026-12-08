"""Full-length agreements: customer framework agreements (Swedish), the warehouse lease, the bank facility, and the
intra-group agreements (transfer pricing, management services, loans). Every figure comes from the ground truth."""
import datetime as dt
from decimal import Decimal

from .base import D, V, CO, q, Z, n_sv, n_en, d_sv, R, ic_name
from .contract import SC


def T(rows, widths, right=(), fs=8.6):
    return D.table(rows, [w * D.mm for w in widths], right=right, font_size=fs, S=SC)


# ------------------------------------------------------------------ Ramavtal (customer framework agreement)
def ramavtal(c, start, disc):
    r = R("ramavtal-long", c["id"])
    vol = int(c["weight"] * 1150 * 1000) // 50 * 50 * 1000
    cl = [
        ("Definitioner", ["I detta avtal ska följande begrepp ha den innebörd som anges nedan.",
                          "- \"Avtalet\": detta ramavtal med bilagor.",
                          "- \"Avropsorder\": beställning som Kunden lägger under Avtalet via EDI, webbutik, e-post eller telefon till Lindqvists orderdesk.",
                          "- \"Lagerartikel\": artikel som Lindqvist enligt Bilaga 1 håller i lager i Hisings Backa eller i konsignationslager hos Kunden.",
                          "- \"Beställningsartikel\": artikel som Lindqvist anskaffar från tillverkaren efter Avropsorder.",
                          "- \"Bruttoprislista\": Lindqvists vid varje tid gällande prislista för respektive produktgrupp.",
                          "- \"Leveransdag\": helgfri vardag, med undantag för midsommarafton, julafton och nyårsafton."]),
        ("Avtalets omfattning", [f"Avtalet avser Lindqvists leveranser av lager, kraftöverföring, pneumatik, hydraulik, tätningar och underhållsartiklar "
                                 f"till Kundens anläggningar i {c['city']} med tillhörande lager och verkstäder. Avtalet reglerar de villkor som gäller för samtliga "
                                 "Avropsorder under avtalstiden. Kunden är inte skyldig att köpa någon viss volym, men parterna utgår vid prissättningen från "
                                 f"en förväntad årsvolym om cirka {n_sv(vol, 0)} kronor.",
                                 "Avtalet omfattar även teknisk rådgivning vid val av komponenter, tillståndsövervakning på begäran samt utbildning av Kundens "
                                 "underhållspersonal enligt Bilaga 3."]),
        ("Avropsorder och orderbekräftelse", ["Kunden lägger Avropsorder senast kl. 15.00 för leverans nästkommande Leveransdag. Lindqvist bekräftar "
                                              "Avropsorder inom två timmar under kontorstid med uppgift om leveransdag per orderrad. Beställningsartiklar "
                                              "bekräftas med tillverkarens leveranstid.",
                                              "Avropsorder ska ange Kundens ordernummer, kostnadsställe och leveransadress. Lindqvist fakturerar inte ordrar "
                                              "som saknar Kundens ordernummer förrän uppgiften har lämnats."]),
        ("Priser och rabatter", [f"Kunden erhåller {disc} % rabatt på Bruttoprislistan för Lagerartiklar och {max(disc - 4, 4)} % för Beställningsartiklar. "
                                 "Nettopriser för de artiklar som anges i Bilaga 1 gäller i stället för rabatten.",
                                 "Lindqvist får justera Bruttoprislistan och nettopriserna med trettio (30) dagars skriftligt varsel om tillverkarnas "
                                 "priser, valutakurser eller fraktkostnader förändras. Kunden har rätt att inom varseltiden begära att få ta del av "
                                 "underlaget för justeringen.",
                                 "Samtliga priser anges exklusive mervärdesskatt och avgifter."]),
        ("Leverans och emballage", ["Lagerartiklar levereras fritt Kundens godsmottagning (DAP, Incoterms 2020) vid ordervärde över 3 000 kr; vid lägre "
                                    "ordervärde debiteras en frakt- och hanteringsavgift om 195 kr per order. Leveranser sker i Lindqvists returemballage "
                                    "(EUR-pall och plastbackar) som återtas vid nästa leverans.",
                                    "Akuta leveranser utanför ordinarie tider (jourleverans) utförs med taxi eller bud och debiteras enligt Bilaga 2."]),
        ("Konsignationslager", ["Lindqvist kan efter överenskommelse placera ett konsignationslager hos Kunden för kritiska reservdelar. Varorna i "
                                "konsignationslagret förblir Lindqvists egendom till dess de tas ut. Kunden rapporterar uttag veckovis och svarar för "
                                "förvaring, försäkring och svinn. Inventering sker gemensamt två gånger per år; differenser faktureras."]),
        ("Fakturering och betalning", ["Leveranser faktureras med samlingsfaktura per vecka (fredag) med specifikation per Avropsorder. Faktura skickas "
                                       f"elektroniskt till {c['ap_email']} eller via Peppol. Betalningsvillkor är trettio (30) dagar netto från fakturadatum.",
                                       "Vid försenad betalning utgår dröjsmålsränta enligt räntelagen samt påminnelseavgift om 60 kr. Lindqvist har rätt att "
                                       "innehålla leveranser om förfallna fakturor inte betalats inom femton (15) dagar efter skriftlig påminnelse."]),
        ("Kreditlimit", [f"Kunden beviljas en kreditlimit om {n_sv(max(500000, vol // 5), 0)} kronor. Lindqvist får ompröva limiten om Kundens "
                         "kreditvärdighet försämras väsentligt."]),
        ("Mottagningskontroll och reklamation", ["Kunden ska kontrollera leveransen vid mottagandet och reklamera synliga skador och fel i antal inom fem "
                                                 "(5) Leveransdagar. Dolda fel reklameras inom skälig tid efter att de upptäckts, dock senast inom tolv (12) "
                                                 "månader från leveransen.",
                                                 "Felaktigt levererade Lagerartiklar återtas utan kostnad. Retur av korrekt levererade Lagerartiklar i obrutna "
                                                 "förpackningar godtas inom trettio (30) dagar mot en returavgift om 15 % av fakturerat belopp."]),
        ("Garanti", ["Lindqvist lämnar samma garanti som tillverkaren lämnar Lindqvist, dock minst tolv (12) månader från leverans. Garantin omfattar "
                     "inte fel som beror på felaktig montering, bristande smörjning, onormal driftmiljö eller normalt slitage."]),
        ("Ansvarsbegränsning", ["Lindqvists ansvar för fel och förseningar är begränsat till omleverans eller kreditering av den felaktiga varan. "
                                "Lindqvist ansvarar inte för produktionsbortfall, utebliven vinst eller annan indirekt skada, utom vid grov vårdslöshet "
                                "eller uppsåt. Lindqvists sammanlagda ansvar per kalenderår är begränsat till 15 % av det fakturerade värdet under "
                                "närmast föregående tolv månader."]),
        ("Produktansvar", ["Lindqvist ansvarar för skada på person och på annan egendom än den levererade varan enligt produktansvarslagen. Parterna "
                           "ska ha ansvarsförsäkring med betryggande belopp och på begäran visa försäkringsbrev."]),
        ("Force majeure", ["Part är befriad från påföljd för underlåtenhet att fullgöra förpliktelse enligt Avtalet om underlåtenheten har sin grund "
                           "i omständighet utanför partens kontroll, såsom krig, myndighetsåtgärd, arbetskonflikt, brand, översvämning, cyberangrepp, "
                           "omfattande driftstörning hos transportör eller brist på varor hos tillverkaren, och omständigheten inte skäligen kunde "
                           "förutses vid Avtalets ingående."]),
        ("Sekretess", ["Parterna ska behandla innehållet i Avtalet, priser, volymer och tekniska uppgifter som de tar del av som konfidentiella. "
                       "Sekretessen gäller under avtalstiden och tre år därefter."]),
        ("Personuppgifter", ["Parterna behandlar kontaktuppgifter till varandras anställda i enlighet med dataskyddsförordningen (EU) 2016/679, "
                             "endast för att administrera Avtalet."]),
        ("Uppförandekod och hållbarhet", ["Lindqvist följer Lindqvistkoncernens uppförandekod och ställer motsvarande krav på sina leverantörer. Kunden "
                                          "har rätt att en gång per år ta del av Lindqvists hållbarhetsredovisning och leverantörsbedömning."]),
        ("Avtalstid och uppsägning", [f"Avtalet gäller från {d_sv(start)} i två år och förlängs därefter med ett år i taget om det inte sägs upp "
                                      "skriftligen senast tre (3) månader före avtalstidens utgång.",
                                      "Part får säga upp Avtalet med omedelbar verkan om motparten väsentligt bryter mot Avtalet och inte vidtar rättelse "
                                      "inom trettio (30) dagar efter skriftlig anmaning, eller om motparten inleder likvidation, försätts i konkurs eller "
                                      "ansöker om företagsrekonstruktion."]),
        ("Ändringar och överlåtelse", ["Ändringar och tillägg till Avtalet ska vara skriftliga och undertecknade av båda parter. Avtalet får inte "
                                       "överlåtas utan motpartens skriftliga samtycke, dock får Lindqvist överlåta Avtalet till bolag inom Lindqvistkoncernen."]),
        ("Allmänna leveransbestämmelser", ["I den mån inte annat följer av Avtalet gäller NL 17 i tillämpliga delar. Vid motstridighet gäller i första "
                                           "hand Avtalet, i andra hand Bilaga 1–3 och i tredje hand NL 17."]),
        ("Tvist", ["Tvist i anledning av Avtalet ska avgöras av allmän domstol med Göteborgs tingsrätt som första instans. Svensk rätt ska tillämpas."]),
    ]
    prods = [["Artikelnr", "Benämning", "Produktgrupp", "Bruttopris kr", "Nettopris kr"]]
    for p in V.PRODUCTS:
        gross = q(p["cost_sek"] * Decimal("1.55"))
        net = q(gross * (1 - Decimal(disc) / 100 - (Decimal("0.03") if r.random() < 0.3 else 0)))
        prods.append([p["sku"], p["description"], p["family_name"].split(" / ")[0], n_sv(gross), n_sv(net)])
    sla = [["Tjänst", "Nivå", "Pris"], ["Leveransprecision Lagerartiklar", "≥ 97 % i rätt tid per månad", "ingår"],
           ["Orderbekräftelse", "inom 2 timmar", "ingår"], ["Jourleverans vardagar 16–22", "inom 3 timmar", "1 450 kr + 18 kr/km"],
           ["Jourleverans helg", "inom 4 timmar", "2 900 kr + 18 kr/km"], ["Teknisk support telefon", "vardagar 07–17", "ingår"],
           ["Tillståndsövervakning (vibration)", "en mätrunda per kvartal", "6 800 kr per tillfälle"],
           ["Utbildning lager- och smörjteknik", "halvdag, max 12 deltagare", "9 500 kr"], ["Konsignationslager", "inventering 2 gånger/år", "ingår"]]
    contacts = [["Roll", "Lindqvist", "Kunden"], ["Avtalsansvarig", "Per Eriksson, VD", c["contact"]],
                ["Kundansvarig säljare", f"{R('kam', c['id']).choice(['Jonas Wikström', 'Malin Ekberg', 'Tobias Hall'])}, KAM", c["contact"]],
                ["Orderdesk", "order@lindqvistgroup.se, 031-708 42 50", "Inköp"], ["Fakturafrågor", "ekonomi@lindqvistgroup.se", c["ap_email"]]]
    annex = [D.P("BILAGA 1 – NETTOPRISER OCH ARTIKELURVAL", "cl", SC), D.P(f"Rabatt på bruttoprislistan: {disc} %. Priser i SEK exklusive moms, gällande från {d_sv(start)}.", "j", SC),
             T(prods, [26, 62, 34, 24, 24], right=(3, 4), fs=8), D.PageBreak(),
             D.P("BILAGA 2 – SERVICENIVÅER OCH AVGIFTER", "cl", SC), T(sla, [62, 56, 44], fs=8.8), D.Spacer(1, 10),
             D.P("BILAGA 3 – KONTAKTPERSONER OCH RAPPORTERING", "cl", SC), T(contacts, [44, 62, 56], fs=8.8), D.Spacer(1, 6),
             D.P("Lindqvist lämnar kvartalsvis en rapport till Kunden med köpta volymer per produktgrupp, leveransprecision, reklamationer och förslag "
                 "till standardisering av artiklar. Parterna håller ett uppföljningsmöte per halvår.", "j", SC), D.PageBreak(),
             D.P("BILAGA 4 – ALLMÄNNA LEVERANSVILLKOR", "cl", SC)]
    for i, (h, t) in enumerate(ALLM_VILLKOR_SV, 1):
        annex += [D.P(f"{i}. {h}", "b", SC), D.P(t, "j", SC)]
    for h, items in RAM_MORE:
        annex += [D.PageBreak(), D.P(h, "cl", SC)] + [D.P("•  " + t, "j", SC) for t in items]
    return cl, annex


# ------------------------------------------------------------------ Hyresavtal (lease, Swedish standard form style)
def hyresavtal():
    cl = [
        ("§ 1 Parter", ["Hyresvärd: Fastighets AB Ringön, org.nr 556718-4402, Box 8812, 402 71 Göteborg.",
                        "Hyresgäst: Lindqvist Sverige AB, org.nr 559892-3323, Exportgatan 46, 422 46 Hisings Backa."]),
        ("§ 2 Fastighet och lokal", ["Fastigheten Göteborg Ringön 9:4. Lokalen omfattar lagerbyggnad om 21 400 kvm, kontor och personalutrymmen om "
                                     "3 200 kvm i två plan, totalt 24 600 kvm, samt 40 lastportar varav 12 med lastbrygga, utemark om 18 000 kvm för "
                                     "uppställning och 85 parkeringsplatser, allt enligt ritningar i Bilaga 1."]),
        ("§ 3 Ändamål", ["Lokalen ska användas för lager, partihandel och kontor. Hyresgästen får inte utan hyresvärdens skriftliga medgivande "
                         "använda lokalen för annat ändamål. Hyresgästen ansvarar för att verksamheten har erforderliga myndighetstillstånd."]),
        ("§ 4 Hyrestid och uppsägning", ["Hyrestiden löper från 2023-01-01 till 2032-12-31. Avtalet ska sägas upp senast nio (9) månader före "
                                         "hyrestidens utgång, annars förlängs det med fem (5) år i taget.",
                                         "Uppsägning ska ske skriftligen och delges motparten i den ordning som anges i 8 kap. jordabalken."]),
        ("§ 5 Hyra", ["Årshyran utgör 25 800 000 kr exklusive mervärdesskatt. Hyran betalas månadsvis i förskott senast sista vardagen före "
                      "varje kalendermånads början till hyresvärdens bankgiro 5361-2290.",
                      "Hyresvärden är frivilligt skattskyldig för mervärdesskatt för uthyrningen. Hyresgästen betalar mervärdesskatt på hyran och "
                      "övriga ersättningar enligt vid varje tid gällande skattesats."]),
        ("§ 6 Indexklausul", ["Hyran justeras årligen den 1 januari med förändringen i konsumentprisindex (KPI, 1980 = 100) mellan oktober månad "
                              "året före och oktober 2022 (basmånad). Hyran ska dock aldrig understiga den i § 5 angivna basårshyran. Indexuppräkningen "
                              "aviseras senast i december och beräknas enligt Bilaga 3."]),
        ("§ 7 Fastighetsskatt och avgifter", ["Hyresgästen ersätter hyresvärden för den del av fastighetsskatten som belöper på lokalen. Ersättningen "
                                              "betalas med 1/12 per månad tillsammans med hyran och justeras när taxeringen ändras."]),
        ("§ 8 Driftkostnader", ["Hyresgästen svarar för el, uppvärmning, vatten och avlopp, renhållning, snöröjning, sandning och skötsel av utemark "
                                "samt för egna abonnemang för tele och data. Fördelning av ansvaret framgår av gränsdragningslistan i Bilaga 2."]),
        ("§ 9 Lokalens skick", ["Lokalen överlåts i befintligt skick enligt besiktningsprotokoll 2022-12-15. Hyresgästen har haft tillfälle att "
                                "besiktiga lokalen och godtar dess skick."]),
        ("§ 10 Underhåll och reparationer", ["Hyresvärden svarar för yttre underhåll av byggnadens stomme, tak, fasader och huvudledningar för el, "
                                             "vatten och avlopp. Hyresgästen svarar för inre underhåll, lastportar, ramper, belysning, golv, lagerinredning "
                                             "och sprinkleranläggning enligt Bilaga 2. Hyresgästen ska utan dröjsmål anmäla skada till hyresvärden."]),
        ("§ 11 Ändring av lokalen", ["Hyresgästen får inte utan hyresvärdens skriftliga medgivande utföra ingrepp i byggnadens konstruktion. "
                                     "Installation av automatiserad plocklösning får ske efter godkännande av ritningar och konstruktionsberäkningar."]),
        ("§ 12 Försäkring", ["Hyresvärden försäkrar byggnaden. Hyresgästen ska hålla verksamheten, inredning och varulager försäkrade mot brand, "
                             "vattenskada, inbrott och avbrott samt ha ansvarsförsäkring om minst 20 000 000 kr per skada."]),
        ("§ 13 Säkerhet", ["Hyresgästen ska ställa säkerhet för sina förpliktelser i form av moderbolagsborgen från Lindqvist Nordic Group AB "
                           "motsvarande sex (6) månaders hyra. Borgen ska gälla under hyrestiden och tre månader därefter."]),
        ("§ 14 Andrahandsupplåtelse och överlåtelse", ["Hyresgästen får inte upplåta lokalen i andra hand eller överlåta hyresrätten utan "
                                                       "hyresvärdens skriftliga samtycke. Upplåtelse till bolag i samma koncern får dock ske efter anmälan."]),
        ("§ 15 Myndighetskrav", ["Hyresgästen svarar för åtgärder som myndighet föreskriver för verksamheten, såsom brandskydd, arbetsmiljö och "
                                 "miljötillstånd. Hyresvärden svarar för åtgärder som avser byggnaden i allmänhet."]),
        ("§ 16 Miljö", ["Parterna ska samverka för att minska fastighetens energiförbrukning. Hyresgästen lämnar årligen uppgift om elförbrukning "
                        "för hyresvärdens miljöredovisning. Hyresvärden installerar solceller på taket under 2025; producerad el debiteras "
                        "hyresgästen till självkostnad."]),
        ("§ 17 Tillträde och avflyttning", ["Hyresvärden har rätt att efter avisering besiktiga lokalen. Vid avflyttning ska hyresgästen återställa "
                                            "lokalen i det skick den var vid tillträdet med beaktande av normalt slitage, samt avlägsna egen lagerinredning."]),
        ("§ 18 Meddelanden", ["Meddelanden enligt detta avtal ska lämnas skriftligen med bud, rekommenderat brev eller e-post till de adresser "
                              "som anges i § 1 respektive avtalade kontaktpersoner."]),
        ("§ 19 Särskilda bestämmelser", ["Parterna är överens om att 12 kap. 57–60 §§ jordabalken inte ska tillämpas vid ändring av hyran under "
                                         "hyrestiden. Hyresgästen avstår från rätt till nedsättning av hyran för arbeten som hyresvärden utför "
                                         "enligt överenskommen åtgärdsplan."]),
        ("§ 20 Tvist", ["Tvist ska avgöras av allmän domstol eller hyresnämnd enligt lag."]),
    ]
    gl = [["Komponent", "Hyresvärd", "Hyresgäst"]]
    for comp, hv in [("Tak, stomme, fasader", "H"), ("Yttre VA-ledningar", "H"), ("Inre VA-installationer", "G"), ("Elcentral och huvudkabel", "H"),
                     ("Belysning inne och ute", "G"), ("Lastportar och ramper", "G"), ("Sprinkleranläggning, service", "G"), ("Sprinkler, huvudsystem", "H"),
                     ("Ventilation och värme, service", "G"), ("Ventilation och värme, utbyte", "H"), ("Golv lager", "G"), ("Lagerinredning (pallställ)", "G"),
                     ("Brandlarm", "G"), ("Inbrottslarm och passersystem", "G"), ("Utemark, snöröjning", "G"), ("Asfalt, beläggning", "H"),
                     ("Fönster och glas", "G"), ("Kontorsinredning", "G"), ("Personalutrymmen", "G"), ("Solceller", "H")]:
        gl.append([comp, "x" if hv == "H" else "", "x" if hv == "G" else ""])
    idx = [["År", "KPI oktober föregående år", "Index­förändring mot bas", "Årshyra kr"]]
    base = Decimal("387.24")
    hyra = Decimal("25800000")
    for y, k in ((2023, "387.24"), (2024, "414.36"), (2025, "419.87"), (2026, "423.12")):
        f = Decimal(k) / base
        idx.append([str(y), k, f"{n_sv((f - 1) * 100, 2)} %", n_sv(q(hyra * max(f, Decimal(1))), 0)])
    annex = [D.P("BILAGA 1 – RITNINGSFÖRTECKNING", "cl", SC),
             T([["Ritning", "Innehåll", "Datum"], ["A-40.1-101", "Situationsplan Ringön 9:4", "2022-09-30"], ["A-40.1-201", "Plan 1, lager och kontor", "2022-09-30"],
                ["A-40.1-202", "Plan 2, kontor och personalutrymmen", "2022-09-30"], ["A-40.3-101", "Fasader", "2022-09-30"], ["E-63-101", "Elcentraler", "2022-10-03"]],
               [36, 90, 30]),
             D.Spacer(1, 8), D.P("BILAGA 2 – GRÄNSDRAGNINGSLISTA", "cl", SC), T(gl, [90, 30, 30]), D.PageBreak(),
             D.P("BILAGA 3 – INDEXBERÄKNING", "cl", SC), T(idx, [20, 46, 46, 44], right=(3,)), D.Spacer(1, 6),
             D.P("Beräkningen görs av hyresvärden och aviseras med hyran för januari. Avrundning sker till hela kronor.", "j", SC), D.Spacer(1, 10),
             D.P("BILAGA 4 – ORDNINGSREGLER OCH SÄKERHET", "cl", SC)]
    for t in ["Lastning och lossning får endast ske vid anvisade portar. Uppställning av trailers på utemark får ske högst 48 timmar.",
              "Brandskyddsansvarig ska utses av hyresgästen och anmälas till hyresvärden. Systematiskt brandskyddsarbete ska dokumenteras årligen.",
              "Heta arbeten får utföras endast av personal med giltigt certifikat och efter anmälan till hyresvärdens fastighetsförvaltare.",
              "Avfall ska sorteras enligt hyresvärdens avfallsplan. Farligt avfall (oljor, batterier, lysrör) hämtas av godkänd entreprenör.",
              "Passersystem och larm administreras av hyresgästen; hyresvärden ska ha nycklar för tillträde vid nödläge.",
              "Snöröjning av lastytor ska vara utförd senast kl. 06.00 vardagar under vintersäsongen."]:
        annex.append(D.P("•  " + t, "j", SC))
    annex += table_annex(HYRES_MORE, {2: [55, 105]})
    return cl, annex


# ------------------------------------------------------------------ Kreditavtal (bank facility)
def kreditavtal():
    plan = [["Förfallodag", "Amortering kr", "Kvarstående kr"]]
    bal = Decimal("177500000")
    d = dt.date(2024, 8, 30)
    while d.year < 2029:
        bal -= Decimal("2500000")
        plan.append([d_sv(d), n_sv(2500000, 0), n_sv(bal, 0)])
        y, m = V.add_months(d.year, d.month, 3)
        d = V.last_bd(y, m, "SE")
    plan.append(["2029-05-31", n_sv(bal, 0) + " (slutbetalning)", "0"])
    cl = [
        ("Definitioner", ["- \"Banken\": Kattegatt Bank AB, org.nr 516401-9811.", "- \"Låntagaren\": Lindqvist Nordic Group AB, org.nr 556352-1508.",
                          "- \"Koncernen\": Låntagaren och dess dotterföretag.",
                          "- \"EBITDA\": Koncernens rörelseresultat före av- och nedskrivningar för de senaste tolv månaderna enligt koncernredovisningen.",
                          "- \"Nettoskuld\": Koncernens räntebärande skulder till kreditinstitut minus likvida medel.",
                          "- \"Soliditet\": Koncernens eget kapital i procent av balansomslutningen.",
                          "- \"Räntedag\": sista bankdagen i februari, maj, augusti och november.",
                          "- \"Uppsägningsgrund\": varje omständighet som anges under rubriken Uppsägningsgrunder."]),
        ("Krediten", ["Banken beviljar Låntagaren ett lån om 177 500 000 kr (låne-nr 4471-20) för refinansiering av förvärvslån och "
                      "allmänna rörelseändamål, samt en checkräkningskredit om 40 000 000 kr på konto 9650-431 176 2209 (limit-nr 4471-21)."]),
        ("Utbetalning", ["Lånet utbetalas på utbetalningsdagen 2024-05-31 under förutsättning att Banken mottagit undertecknat avtal, "
                         "pantsättningsavtal, styrelseprotokoll med beslut om upplåning, registreringsbevis samt bevis om företagsinteckningar."]),
        ("Ränta", ["Lånet löper med fast ränta om 4,20 % per år till och med 2027-05-31 (räntebindningstid). Ränta beräknas på utestående belopp "
                   "efter faktiskt antal dagar/360 och erläggs kvartalsvis i efterskott på Räntedag. Vid räntebindningstidens utgång erbjuder Banken "
                   "ny räntebindning; antas inte erbjudandet löper lånet med rörlig ränta (STIBOR 3M + 1,85 procentenheter).",
                   "Checkräkningskrediten löper med rörlig ränta STIBOR 1M + 1,60 procentenheter på utnyttjat belopp och en limitavgift om 0,25 % per år på beviljad limit."]),
        ("Amortering", ["Lånet amorteras med 2 500 000 kr per kvartal på Räntedag enligt amorteringsplanen i Bilaga 1. Återstående belopp förfaller "
                        "till betalning 2029-05-31."]),
        ("Förtidsbetalning", ["Låntagaren får förtidsbetala lånet helt eller delvis på Räntedag med 30 dagars varsel. Under räntebindningstiden "
                              "utgår ränteskillnadsersättning beräknad enligt Bankens vid varje tid gällande villkor."]),
        ("Avgifter", ["Låntagaren betalar en uppläggningsavgift om 450 000 kr vid utbetalningen och en årlig administrationsavgift om 25 000 kr."]),
        ("Finansiella åtaganden (kovenanter)", ["Låntagaren åtar sig att tillse att Koncernen vid varje kvartalsskifte uppfyller följande:",
                                                "- Nettoskuld/EBITDA understiger 3,0.", "- Soliditet överstiger 30 %.",
                                                "- Räntetäckningsgrad (EBITDA/räntekostnader) överstiger 4,0.",
                                                "Uppfyllelse ska redovisas i ett kovenantintyg enligt Bilaga 2, undertecknat av Låntagarens CFO, senast 45 dagar efter varje kvartalsskifte."]),
        ("Informationsåtaganden", ["Låntagaren ska till Banken lämna reviderad årsredovisning och koncernredovisning senast fyra månader efter "
                                   "räkenskapsårets utgång, kvartalsrapport för Koncernen senast 45 dagar efter varje kvartal, budget för kommande "
                                   "räkenskapsår senast 30 juni, samt utan dröjsmål information om omständighet som kan antas väsentligt försämra "
                                   "Låntagarens förmåga att fullgöra sina förpliktelser."]),
        ("Särskilda åtaganden", ["Låntagaren åtar sig att utan Bankens skriftliga samtycke inte ställa säkerhet för annan kredit (negative pledge), "
                                 "inte avyttra väsentlig del av verksamheten, inte lämna utdelning som medför att kovenanterna inte uppfylls, samt att "
                                 "Koncernens huvudsakliga bankförbindelse ska vara hos Banken."]),
        ("Säkerheter", ["Som säkerhet för lånet och checkräkningskrediten pantsätts samtliga aktier i Lindqvist Sverige AB samt företagsinteckningar "
                        "om 60 000 000 kr i Lindqvist Sverige AB. Lindqvist Sverige AB tecknar proprieborgen för Låntagarens förpliktelser."]),
        ("Garantier", ["Låntagaren garanterar att uppgifter som lämnats till Banken är riktiga och fullständiga, att det inte pågår tvist av väsentlig "
                       "betydelse samt att Koncernen följer tillämplig lag, inklusive regler om penningtvätt och sanktioner."]),
        ("Uppsägningsgrunder", ["Banken får säga upp krediten till omedelbar betalning om:",
                                "- Låntagaren inte betalar ränta eller amortering i rätt tid och dröjsmålet varar mer än fem bankdagar;",
                                "- ett finansiellt åtagande (kovenant) inte är uppfyllt;", "- Låntagaren eller väsentligt dotterföretag inställer betalningarna, "
                                "försätts i konkurs, ansöker om företagsrekonstruktion eller träder i likvidation;",
                                "- ägarförhållandena ändras så att familjen Lindqvist inte längre direkt eller indirekt äger mer än 50 % av aktierna;",
                                "- säkerheterna väsentligt försämras."]),
        ("Kostnader och skatter", ["Låntagaren ersätter Bankens kostnader för upprättande, ändring och indrivning. Betalningar ska ske utan avdrag för skatt."]),
        ("Överlåtelse", ["Banken får överlåta sina rättigheter enligt avtalet till annat kreditinstitut. Låntagaren får inte överlåta sina förpliktelser."]),
        ("Meddelanden", ["Meddelanden lämnas till Låntagarens CFO, karin.andersson@lindqvistgroup.se, respektive Bankens företagsrådgivare."]),
        ("Tillämplig lag och tvist", ["Svensk lag. Tvist avgörs av allmän domstol med Göteborgs tingsrätt som första instans."]),
    ]
    cert = [["Kovenant", "Krav", "Utfall (fylls i)", "Uppfyllt (ja/nej)"], ["Nettoskuld/EBITDA", "< 3,0", "", ""], ["Soliditet", "> 30 %", "", ""],
            ["Räntetäckningsgrad", "> 4,0", "", ""]]
    annex = [D.P("BILAGA 1 – AMORTERINGSPLAN LÅN 4471-20", "cl", SC), T(plan, [40, 50, 50], right=(1, 2)), D.PageBreak(),
             D.P("BILAGA 2 – KOVENANTINTYG (MALL)", "cl", SC), D.P("Till Kattegatt Bank AB. Avseende kvartal som slutar: ____________", "j", SC),
             T(cert, [50, 30, 40, 36]), D.Spacer(1, 10),
             D.P("Härmed intygas att Koncernen per ovan angivna datum uppfyller de finansiella åtagandena i kreditavtalet, och att ingen "
                 "uppsägningsgrund föreligger. Beräkningarna bifogas.", "j", SC),
             D.P("Ort och datum: ____________   Underskrift CFO: ____________", "j", SC), D.PageBreak(),
             D.P("BILAGA 3 – BANKENS ALLMÄNNA VILLKOR FÖR FÖRETAGSKREDITER (UTDRAG)", "cl", SC)]
    for i, (h, t) in enumerate(KREDIT_VILLKOR_SV, 1):
        annex += [D.P(f"{i}. {h}", "b", SC), D.P(t, "j", SC)]
    annex += table_annex(KREDIT_MORE, {2: [55, 105]})
    return cl, annex


# ------------------------------------------------------------------ intra-group agreements (English)
TP_EXTRA = [
    ("Functional analysis", ["The Distributor performs the purchasing, central warehousing, quality control, inventory management and dispatch "
                             "functions for the Group's European stock. It bears inventory risk (obsolescence and shrinkage) for its central "
                             "stock, foreign-exchange risk on its EUR purchases and on its sales to the Buyers, and the credit risk of the Buyers.",
                             "Each Buyer performs local sales, marketing, technical support, local warehousing and customer collection functions, "
                             "and bears the market risk and the customer credit risk in its territory. The Buyers do not own valuable intangibles; "
                             "the trade name \"Lindqvist\" is owned by the parent company and is licensed royalty-free.",
                             "The parties characterise the Distributor as a routine purchasing and logistics service provider and the Buyers as "
                             "limited-risk distributors."]),
    ("Transfer pricing method", ["The parties apply the transactional net margin method (TNMM) with the Distributor as the tested party for "
                                 "the supply function. The profit level indicator is the mark-up on total costs of the supply function. The mark-up "
                                 "in the Transfer price clause is set within the arm's length range of comparable independent purchasing and logistics companies.",
                                 "As a cross-check, the operating margin of each Buyer is compared with the interquartile range of comparable "
                                 "independent industrial distributors in its country (benchmark updated every three years; last update March 2023)."]),
    ("Benchmark results", ["The benchmark studies prepared by the Group's adviser give the following ranges, which the parties adopt for this Agreement:"]),
    ("Price list governance", ["The Internal Price List is prepared by the Distributor's order desk, checked by the Group Controller against the Transfer price clause "
                               "(mark-up and Price List Rate) and approved by the Group CFO before it is activated in the invoicing system. A price "
                               "list that has not been checked shall not be used for invoicing."]),
    ("Returns and claims", ["Goods damaged in transit or delivered in error are credited in full by credit note, against the delivery note and "
                            "photographs. Returns of correct goods are accepted within thirty days at the transfer price less a handling charge of "
                            "five per cent. Claims shall be made within ten business days after delivery."]),
    ("Currency", ["Each Buyer bears no exchange risk on the goods: transfer prices are fixed in its currency for the fiscal year at the Price List "
                  "Rate. The Distributor bears the exchange difference between the Price List Rate and the actual rate on the invoice date and "
                  "on the payment date."]),
]


def tp_ranges_table():
    return T([["Party", "Indicator", "Lower quartile", "Median", "Upper quartile"],
              ["Distributor (supply function)", "Mark-up on total costs", "4.1 %", "5.8 %", "7.9 %"],
              ["Lindqvist Deutschland GmbH", "Operating margin", "1.9 %", "3.2 %", "4.6 %"],
              ["Lindqvist Ibérica S.L.", "Operating margin", "1.4 %", "2.7 %", "3.9 %"],
              ["Lindqvist UK Ltd", "Operating margin", "1.7 %", "3.0 %", "4.4 %"]], [52, 40, 24, 20, 24], right=(2, 3, 4))


MSA_EXTRA = [
    ("Description of the Services", ["The Services comprise the following functions of the Service Provider:",
                                     "- General management: group strategy, budget and business planning, coordination of the subsidiaries' managing directors.",
                                     "- Finance: group accounting and consolidation, treasury and cash management, bank relations, tax coordination, "
                                     "transfer-pricing documentation, internal control and audit coordination.",
                                     "- IT: ERP and e-mail licences (Fortnox, SAP, Sage, Microsoft 365), network and security, help desk, hosting of the order system.",
                                     "- HR: group HR policies, management development, compensation benchmarks, recruitment of senior managers.",
                                     "- Insurance and legal: group insurance programme, contract templates, coordination of external legal counsel."]),
    ("Benefit test", ["The Services are rendered only where they give the Recipient an economic or commercial benefit that an independent "
                      "company would be willing to pay for or perform itself. Activities that duplicate services the Recipient performs itself, "
                      "and shareholder activities (the parent's own governance, financing of acquisitions, investor relations), are excluded."]),
    ("Cost Pool calculation", ["The Cost Pool includes the direct and indirect costs of the departments rendering the Services, as recorded in "
                               "the Service Provider's books on the cost centres listed in Annex 2, including personnel costs, IT licences and "
                               "hosting, external advisers, rent and office costs, travel and depreciation. Interest, taxes and costs of "
                               "shareholder activities are excluded. Pass-through costs (third-party licences invoiced at cost) are charged without mark-up."]),
    ("Allocation key", ["The allocation key is each Recipient's share of the Group's external net revenue in the preceding fiscal year, as shown "
                        "in the audited consolidated accounts, rounded to half a percentage point. Group Finance may propose a different key for a "
                        "specific service (for example IT user counts) if it reflects the benefit materially better; such a change requires an "
                        "amendment of Annex 1 signed by all parties."]),
    ("Documentation and reporting", ["The Service Provider keeps time records for the finance and IT staff, the cost-centre ledger and the "
                                     "calculation of the Cost Pool, and provides each Recipient with an annual statement of the Services rendered "
                                     "and the charge, within three months after the fiscal year."]),
    ("Liability", ["The Service Provider renders the Services with due care. Its liability is limited to the fees received for the Service "
                   "concerned in the twelve months before the claim, except in case of gross negligence or wilful misconduct."]),
]


def msa_cost_table():
    return T([["Cost centre", "Function", "Budget FY 2026/27 (SEK)"], ["100", "Group management", "6 950 000"], ["200", "Group finance", "11 480 000"],
              ["300", "Group IT and licences", "12 370 000"], ["400", "Group HR", "3 120 000"], ["500", "Insurance and legal coordination", "1 680 000"],
              ["900", "Office and travel (allocated)", "1 600 000"], ["", "Cost Pool", "37 200 000"], ["", "Mark-up 5 %", "1 860 000"],
              ["", "Total charge", "39 060 000"]], [30, 80, 50], right=(2,))


LOAN_EXTRA = [
    ("Definitions", ["- \"Business Day\": a day on which banks are open in Stockholm and, for EUR payments, TARGET2 is open, and for GBP payments, London.",
                     "- \"Interest Period\": each period ending on an interest payment date set out in the Interest clause.",
                     "- \"Event of Default\": any event listed in the Events of default clause.", "- \"Group\": Lindqvist Nordic Group AB and its subsidiaries."]),
    ("Payments", ["All payments are made in the currency of the Loan, in immediately available funds, to the Lender's account stated in Schedule 2, "
                  "without set-off or counterclaim and free of bank charges. If a payment date is not a Business Day, payment is made on the next "
                  "Business Day and interest is calculated accordingly."]),
    ("Default interest", ["On any amount not paid when due, default interest accrues at the interest rate agreed in this Agreement plus two (2) percentage points "
                          "from the due date until the date of actual payment."]),
    ("Events of default", ["Each of the following is an Event of Default:", "- the Borrower fails to pay any amount within thirty days after its due date;",
                           "- the Borrower is declared bankrupt, enters into insolvency, administration or similar proceedings, or ceases its business;",
                           "- the Borrower ceases to be a wholly owned subsidiary of the Lender;",
                           "- any representation given in this Agreement proves to have been materially incorrect.",
                           "On an Event of Default the Lender may declare the Loan, accrued interest and all other amounts immediately due and payable."]),
    ("Taxes", ["All payments by the Borrower are made without withholding unless required by law. If withholding is required, the Borrower deducts "
               "it, pays it to the competent authority and provides the receipt; the parties apply any exemption or reduced rate under the applicable "
               "double taxation treaty or EU directive."]),
    ("Transfer pricing", ["The parties consider the interest rate to be at arm's length. The Lender keeps documentation of the rate setting, "
                          "including the credit rating analysis and the comparable market rates at the date of this Agreement."]),
]


# ------------------------------------------------------------------ general terms appended as annexes
ALLM_VILLKOR_SV = [
    ("Leveranstid", "Leveranstiden räknas från den dag Lindqvist bekräftat Avropsordern. Om Lindqvist finner att avtalad leveranstid inte kan hållas ska "
                    "Kunden underrättas utan dröjsmål med angivande av ny beräknad leveranstid. Försenas leveransen av omständighet som Kunden "
                    "ansvarar för förlängs leveranstiden i motsvarande mån."),
    ("Förseningsvite", "Om leveransen av en Beställningsartikel försenas mer än en vecka utöver bekräftad leveranstid och förseningen beror på "
                       "Lindqvist har Kunden rätt till vite om 0,5 % av det avtalade priset för den försenade varan för varje påbörjad vecka, "
                       "dock högst 7,5 %. Vite är Kundens enda påföljd vid försening, utom vid grov vårdslöshet."),
    ("Äganderättsförbehåll", "Levererade varor förblir Lindqvists egendom till dess de betalats till fullo, i den utsträckning ett sådant förbehåll "
                             "är giltigt enligt tillämplig lag."),
    ("Ritningar och tekniska uppgifter", "Uppgifter i produktblad, kataloger och på Lindqvists webbplats är bindande endast i den mån Avtalet "
                                         "uttryckligen hänvisar till dem. Tillverkarens tekniska dokumentation gäller för produktens egenskaper."),
    ("Prövning och besiktning", "Kunden har rätt att på egen bekostnad närvara vid funktionsprov av större komponenter som Lindqvist monterar "
                                "eller provar före leverans, om detta avtalats i Avropsordern."),
    ("Returer och utbyte", "Returer ska föregås av returnummer från Lindqvists orderdesk. Varor som specialbeställts, kapats eller anpassats efter "
                           "Kundens anvisningar återtas inte. Elektroniska komponenter återtas endast i obruten originalförpackning."),
    ("Fel i levererad vara", "Lindqvist ska efter eget val avhjälpa fel genom reparation, utbyte eller kreditering. Kunden ska ge Lindqvist "
                             "tillgång till den felaktiga varan och lämna de uppgifter som behövs för att bedöma reklamationen. Kostnader för "
                             "demontering och montering ersätts inte, om inte annat avtalats skriftligen."),
    ("Skadestånd", "Part har rätt till ersättning för direkt skada som motparten orsakat genom vårdslöshet. Ersättning för indirekt skada, såsom "
                   "produktionsbortfall, utebliven vinst eller förlust av data, utgår inte. Begränsningen gäller inte vid grov vårdslöshet eller uppsåt."),
    ("Exportkontroll och sanktioner", "Kunden ska följa tillämpliga regler om exportkontroll och sanktioner vid vidareförsäljning eller export av "
                                      "levererade varor och på begäran lämna slutanvändarintyg."),
    ("Meddelanden", "Meddelanden enligt Avtalet ska lämnas skriftligen till de kontaktpersoner som anges i Bilaga 3. E-post anses mottagen samma "
                    "Leveransdag om den skickats före kl. 16.00, annars nästa Leveransdag."),
]

KREDIT_VILLKOR_SV = [
    ("Beräkning av ränta", "Ränta beräknas på utnyttjat kreditbelopp från utbetalningsdagen till och med dagen före betalningsdagen efter faktiskt "
                           "antal dagar och 360 dagar per år. Om räntebasen (STIBOR) är lägre än noll ska den anses vara noll."),
    ("Ränteskillnadsersättning", "Vid förtidsbetalning under räntebindningstid betalar Låntagaren ränteskillnadsersättning motsvarande skillnaden "
                                 "mellan avtalad ränta och den ränta Banken kan erhålla vid omplacering för återstående räntebindningstid, "
                                 "diskonterad till nuvärde."),
    ("Dröjsmålsränta", "Vid dröjsmål med betalning utgår dröjsmålsränta med den avtalade räntan plus tre procentenheter från förfallodagen till "
                       "betalning sker."),
    ("Ändrade förhållanden", "Om Bankens kostnader för krediten ökar till följd av ändrad lagstiftning, myndighetsbeslut eller kapitaltäckningsregler "
                             "har Banken rätt att justera räntan i motsvarande mån efter skriftligt meddelande."),
    ("Kvittning", "Banken har rätt att kvitta förfallna fordringar mot Låntagarens tillgodohavanden på konton i Banken."),
    ("Bankens rätt att lämna uppgifter", "Banken får lämna uppgifter om krediten till kreditupplysningsföretag och till företag inom Bankens koncern."),
    ("Behandling av personuppgifter", "Banken behandlar personuppgifter om Låntagarens företrädare i enlighet med Bankens integritetspolicy."),
    ("Begränsning av Bankens ansvar", "Banken är inte ansvarig för skada som beror på svenskt eller utländskt lagbud, myndighetsåtgärd, krigshändelse, "
                                      "strejk, blockad, bojkott, lockout eller annan liknande omständighet."),
]

LOAN_MORE = [
    ("Conditions precedent", ["The Loan is disbursed only when the Lender has received a certified copy of the Borrower's management "
                              "resolution approving this Agreement, a specimen of the signatures of its authorised signatories, and a confirmation "
                              "of the Borrower's account for payment."]),
    ("Undertakings", ["While any amount is outstanding the Borrower shall not, without the Lender's prior written consent: grant security over "
                      "its assets other than in the ordinary course of business; borrow from third parties in excess of the equivalent of "
                      "EUR 250,000; make loans to third parties; distribute dividends that would leave it unable to pay interest when due; "
                      "or change the nature of its business."]),
    ("Set-off", ["The Lender may set off any matured obligation of the Borrower against any amount the Lender owes the Borrower, including "
                 "management fees credited, provided that it informs the Borrower in writing."]),
    ("Counterparts and electronic signature", ["This Agreement may be signed in counterparts and by electronic signature, each of which is an original."]),
]


# ------------------------------------------------------------------ more annexes
def loan_schedules(co, amt, rate_):
    ccy = "EUR" if co in ("DE", "ES") else "GBP"
    note = [D.P("SCHEDULE 3 – FORM OF INTEREST NOTE", "cl", SC),
            T([["Field", "Content"], ["Issuer", "Lindqvist Nordic Group AB, Exportgatan 46, 422 46 Hisings Backa, Sweden, VAT SE556352150801"],
               ["Addressee", ic_name(co)], ["Reference", "Intra-group loan agreement dated as stated above"], ["Interest period", "from – to (both dates included)"],
               ["Calculation", f"principal × {rate_} % × days / basis"], ["Amount due", f"in {ccy}, 30 days after the note"],
               ["VAT", "Exempt financial service (no VAT)"], ["Payment to", f"IBAN {CO['NG']['iban']}, BIC {CO['NG']['bic']}"]], [40, 120]),
            D.PageBreak(), D.P("SCHEDULE 4 – FORM OF PREPAYMENT NOTICE", "cl", SC),
            D.P("To: Lindqvist Nordic Group AB, Group Finance. We refer to the intra-group loan agreement between you as Lender and us as Borrower. "
                "We hereby give notice that on ____________ (an interest payment date) we will prepay ____________ of the Loan together with accrued "
                "interest. This notice is irrevocable.", "j", SC),
            D.P("Place and date: ____________     For the Borrower: ____________ (authorised signatory)", "j", SC), D.PageBreak(),
            D.P("SCHEDULE 5 – ARM'S LENGTH ANALYSIS OF THE INTEREST RATE (SUMMARY)", "cl", SC),
            D.P("The rate was set by reference to the Borrower's stand-alone credit profile and to market rates for comparable unsecured term "
                "loans in the Loan currency at the date of the Agreement.", "j", SC),
            T([["Element", "Value"], ["Stand-alone rating (estimated, adviser's model)", "BB"], ["Reference rate at signing (5-year swap)", {"DE": "2.55 %", "ES": "1.95 %", "UK": "4.10 %"}[co]],
               ["Credit spread range BB, unsecured, 5 years", {"DE": "1.30 – 1.80 %", "ES": "2.20 – 2.80 %", "UK": "1.55 – 2.05 %"}[co]],
               ["Arm's length range all-in", {"DE": "3.85 – 4.35 %", "ES": "4.15 – 4.75 %", "UK": "5.65 – 6.15 %"}[co]],
               ["Agreed rate", f"{rate_} %"]], [100, 60])]
    return note


TP_ANNEX_MORE = [
    ("ANNEX 4 – FUNCTIONS, ASSETS AND RISKS", [["Function / risk", "Distributor (SE)", "Buyers (DE, ES, UK)"],
                                                ["Supplier selection and purchasing", "full", "none"], ["Central warehousing", "full", "local stock only"],
                                                ["Quality control of inbound goods", "full", "limited"], ["Local sales and marketing", "none", "full"],
                                                ["Technical support to customers", "limited", "full"], ["Customer invoicing and collection", "Nordic customers", "own market"],
                                                ["Inventory risk (central stock)", "yes", "no"], ["Inventory risk (local stock)", "no", "limited"],
                                                ["Market risk (customer prices)", "no", "yes"], ["Credit risk (customers)", "Nordic customers", "own market"],
                                                ["Credit risk (Buyers)", "yes", "n/a"], ["Foreign exchange risk on goods", "yes", "no (fixed price list)"],
                                                ["Intangibles (trade name)", "licensee", "licensee"]]),
    ("ANNEX 5 – SET OF COMPARABLE COMPANIES (SUPPLY FUNCTION)", [["Company (country)", "Activity", "Mark-up on total costs 2020-2022 (avg.)"],
                                                                 ["Nordisk Lagerlogistik AB (SE)", "Purchasing and warehousing", "4.3 %"],
                                                                 ["Baltic Supply Hub UAB (LT)", "Purchasing agent, industrial parts", "6.9 %"],
                                                                 ["Logistikzentrum Weser GmbH (DE)", "Contract warehousing", "5.2 %"],
                                                                 ["Danmark Komponentcentral ApS (DK)", "Central purchasing", "7.4 %"],
                                                                 ["Iberia Sourcing Services S.L. (ES)", "Purchasing agent", "3.9 %"],
                                                                 ["Polska Dystrybucja Centralna Sp. z o.o. (PL)", "Distribution centre", "8.1 %"],
                                                                 ["Suomen Hankintapalvelu Oy (FI)", "Purchasing services", "5.8 %"],
                                                                 ["Flanders Parts Depot NV (BE)", "Warehousing and dispatch", "6.4 %"],
                                                                 ["Alpen Beschaffung GmbH (AT)", "Purchasing agent", "4.6 %"],
                                                                 ["Norge Innkjøpssenter AS (NO)", "Central purchasing", "7.9 %"]]),
]

MSA_ANNEX_MORE = [
    ("ANNEX 2 – SERVICE CATALOGUE AND COST CENTRES", [["Cost centre", "Service", "Typical activities", "Recipients"],
                                                      ["100", "General management", "Strategy, budget process, MD meetings, group policies", "all"],
                                                      ["200", "Consolidation and reporting", "Monthly close coordination, consolidation, board pack", "all"],
                                                      ["210", "Treasury", "Bank relations, cash planning, FX monitoring, intra-group loans", "all"],
                                                      ["220", "Tax and transfer pricing", "TP documentation, VAT advice, tax audits support", "all"],
                                                      ["230", "Internal control", "Controls framework, IC reconciliation, audit coordination", "all"],
                                                      ["300", "ERP and licences", "Fortnox, SAP, Sage and Microsoft 365 licences, support", "all"],
                                                      ["310", "Network and security", "Firewall, backups, access management, endpoint security", "all"],
                                                      ["320", "Help desk", "First- and second-line support", "all"],
                                                      ["400", "HR", "Policies, management development, senior recruitment", "all"],
                                                      ["500", "Insurance and legal", "Group insurance programme, contract templates", "all"]]),
    ("ANNEX 3 – EXAMPLE OF THE ALLOCATION (FY 2026/27)", [["Recipient", "External revenue FY 2025/26 (MSEK)", "Key", "Annual charge SEK", "Monthly fee"],
                                                         ["Lindqvist Sverige AB", "1 147", "48.0 %", "18 748 800", "SEK 1 562 400"],
                                                         ["Lindqvist Deutschland GmbH", "668", "28.0 %", "10 936 800", "EUR 82 110"],
                                                         ["Lindqvist Ibérica S.L.", "265", "11.0 %", "4 296 600", "EUR 32 260"],
                                                         ["Lindqvist UK Ltd", "309", "13.0 %", "5 077 800", "GBP 33 060"],
                                                         ["Total", "2 389", "100 %", "39 060 000", ""]]),
]


def table_annex(items, widths_by_cols):
    out = []
    for title, rows in items:
        out += [D.PageBreak(), D.P(title, "cl", SC), T(rows, widths_by_cols[len(rows[0])], fs=8.6)]
    return out


RAM_MORE = [("BILAGA 5 – LOGISTIKINSTRUKTION", ["Godsmottagning hos Kunden: vardagar 06.30–15.00, port anges på följesedeln.",
                                               "Varje kolli märks med Kundens ordernummer, kostnadsställe och Lindqvists följesedelsnummer (SSCC-etikett).",
                                               "Pallar staplas högst 1,8 m; tunga artiklar (> 25 kg) placeras underst och märks.",
                                               "Farligt gods (smörjmedel i aerosol) transporteras enligt ADR och märks därefter.",
                                               "Följesedel skickas elektroniskt (DESADV) när leveransen lämnar Lindqvists lager.",
                                               "Avvikelser vid mottagandet noteras på fraktsedeln och rapporteras till orderdesk samma dag."]),
            ("BILAGA 6 – KVALITETS- OCH MILJÖKRAV", ["Lindqvist är certifierat enligt ISO 9001:2015 och ISO 14001:2015.",
                                                    "Lindqvist säkerställer att levererade produkter uppfyller REACH och RoHS samt att säkerhetsdatablad finns tillgängliga.",
                                                    "Tillverkarnas ursprungsintyg och försäkran om överensstämmelse (CE) lämnas på begäran.",
                                                    "Transporter i Göteborgsregionen utförs med fossilfria fordon i den mån det är möjligt; andelen rapporteras kvartalsvis.",
                                                    "Lindqvist återtar emballage och sorterar avfall från leveranser enligt Kundens avfallsplan."])]


HYRES_MORE = [("BILAGA 5 – TEKNISK BESKRIVNING", [["Installation", "Beskrivning"], ["Värme", "Fjärrvärme, takvärmare i lager, radiatorer i kontor"],
                                                  ["Ventilation", "FTX-aggregat kontor, frånluft lager, styrsystem via fastighetsnät"],
                                                  ["Sprinkler", "Våtrörssystem, klass OH3, bevakning via larmcentral"], ["El", "Abonnemang 1 600 A, laddstolpar 24 st för truckar"],
                                                  ["Lastportar", "40 st, varav 12 med hydraulisk lastbrygga och portskydd"], ["Belysning", "LED med närvarostyrning i hela lagret"],
                                                  ["Golv", "Betong, bärighet 50 kN/m²; planhet för höglager i gång 1–8"], ["Tak", "Plåttak med solceller (310 kWp)"]]),
              ("BILAGA 6 – MILJÖBILAGA (GRÖNT HYRESAVTAL)", [["Område", "Åtagande"], ["Energi", "Gemensam målsättning att minska energiförbrukningen med 10 % till 2027"],
                                                              ["Avfall", "Källsortering i minst sex fraktioner"], ["Transporter", "Laddplatser för elfordon på utemark"],
                                                              ["Material", "Miljöklassade material vid hyresgästanpassningar"], ["Uppföljning", "Årligt miljömöte mellan parterna"]]),
              ("BILAGA 7 – BORGENSFÖRBINDELSE", [["Borgensman", "Lindqvist Nordic Group AB, 556352-1508"], ["Gäldenär", "Lindqvist Sverige AB, 559892-3323"],
                                                 ["Borgensåtagande", "Proprieborgen såsom för egen skuld"], ["Belopp", "12 900 000 kr jämte ränta och kostnader"],
                                                 ["Giltighet", "Under hyrestiden och tre månader därefter"], ["Undertecknad", "Göteborg 2022-10-14, Johan Lindqvist och Karin Andersson"]])]

KREDIT_MORE = [("BILAGA 4 – PANTSÄTTNINGSAVTAL (AKTIER)", [["Pantsättare", "Lindqvist Nordic Group AB"], ["Pant", "Samtliga 50 000 aktier i Lindqvist Sverige AB (aktiebrev nr 1–50 000)"],
                                                          ["Panthavare", "Kattegatt Bank AB"], ["Förpliktelser som säkras", "Samtliga Låntagarens förpliktelser enligt kreditavtalet"],
                                                          ["Utdelning", "Tillfaller pantsättaren så länge ingen uppsägningsgrund föreligger"],
                                                          ["Rösträtt", "Utövas av pantsättaren så länge ingen uppsägningsgrund föreligger"],
                                                          ["Denuntiation", "Aktiebreven har överlämnats till Banken och anteckning gjorts i aktieboken"]]),
               ("BILAGA 5 – BORGENSFÖRBINDELSE (LINDQVIST SVERIGE AB)", [["Borgensman", "Lindqvist Sverige AB, 559892-3323"], ["Gäldenär", "Lindqvist Nordic Group AB"],
                                                                         ["Borgensåtagande", "Proprieborgen såsom för egen skuld"], ["Högsta belopp", "217 500 000 kr jämte ränta och kostnader"],
                                                                         ["Bolagsstämmobeslut", "Extra bolagsstämma 2024-05-27 (koncernintresse dokumenterat)"]])]
