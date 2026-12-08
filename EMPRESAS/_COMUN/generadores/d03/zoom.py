"""Zoom cloud recordings of sales and CS calls: the transcript (.vtt, Zoom's format) and the notes the Tulpwerk
owner wrote afterwards (.docx), one folder per call."""
import datetime as dt

from .base import (D, CUST, PEOPLE, R, out, contact, cname, pname, first, d_nl, eur, TZ, UTC)

FOLDER = "Llamadas de venta - Zoom"
INDEX = []

# fillers per language: (speaker role, text) with roles 'tw' (Tulpwerk lead), 'c' (customer lead), 'c2' (second)
OPEN_NL = [("tw", "Goedemiddag allemaal, fijn dat jullie er zijn. Horen jullie me goed?"),
           ("c", "Ja, prima. Even wachten, {c2} komt er ook nog bij."),
           ("c2", "Ik ben er, sorry, vorige meeting liep uit."),
           ("tw", "Geen probleem. Ik heb het gesprek opgenomen voor de verslaglegging, is dat oké?"),
           ("c", "Ja hoor, geen bezwaar."),
           ("tw", "Top. Ik stel voor dat we eerst kort terugkijken, dan het belangrijkste onderwerp en dan de "
                  "vervolgstappen. We hebben ongeveer een half uur.")]
OPEN_EN = [("tw", "Good afternoon everyone, can you hear me all right?"),
           ("c", "Yes, loud and clear. {c2} is joining as well."),
           ("c2", "Hi, sorry I'm a minute late."),
           ("tw", "No worries. I'm recording this call for our notes, is that okay with you?"),
           ("c", "Sure, that's fine."),
           ("tw", "Great. I suggest a quick look back, then the main topic, then next steps. We have about thirty "
                  "minutes.")]
USAGE_NL = [("tw", "Als ik naar jullie gebruik kijk: zo'n {pct} procent van de medewerkers opent de app minstens één "
                   "keer per week, dat is boven het gemiddelde in jullie sector."),
            ("c", "Dat herken ik. De planners zijn vooral blij met de ruilfunctie, dat scheelt veel gebel."),
            ("c2", "Wat nog wel lastig is, is het overzicht per locatie als iemand op twee locaties werkt."),
            ("tw", "Klopt, daar komt in de volgende release een aparte weergave voor. Ik laat jullie die graag zien "
                   "als hij live staat."),
            ("c", "Graag. En de export naar het salarispakket loopt nu stabiel, dat was in het voorjaar anders."),
            ("tw", "Fijn om te horen. We hebben daar ook flink in geïnvesteerd na de problemen van april.")]
USAGE_EN = [("tw", "Looking at your usage, about {pct} per cent of your staff open the app at least once a week, "
                   "which is above average in your sector."),
            ("c", "That matches what we see. The planners like the shift swap feature, it saves a lot of phone calls."),
            ("c2", "What is still tricky is the overview per location when someone works at two sites."),
            ("tw", "Right, there's a separate view for that in the next release. Happy to show it once it's live."),
            ("c", "Please do. And the payroll export has been stable since the spring."),
            ("tw", "Good to hear, we invested quite a bit there.")]
CLOSE_NL = [("tw", "Dan vat ik even samen wat we hebben afgesproken, dan zet ik dat ook in de mail."),
            ("c", "Graag."),
            ("tw", "Ik stuur jullie vandaag of morgen een samenvatting, en dan spreken we elkaar weer zoals afgesproken."),
            ("c", "Prima. Dank voor je tijd."),
            ("c2", "Dank je wel, fijne dag nog."),
            ("tw", "Jullie ook, tot ziens.")]
CLOSE_EN = [("tw", "Let me sum up what we agreed, I'll also put it in an email."),
            ("c", "Please do."),
            ("tw", "I'll send a summary today or tomorrow and we'll talk again as agreed."),
            ("c", "Great. Thanks for your time."),
            ("c2", "Thank you, have a good day."),
            ("tw", "You too, bye.")]


SECTOR = {"zorg": ("zorgmedewerkers", "afdelingen", "nachtdiensten", "de cao VVT"),
          "kinderopvang": ("pedagogisch medewerkers", "groepen", "vroege diensten", "de cao Kinderopvang"),
          "retail": ("winkelmedewerkers", "filialen", "koopavonden", "de cao Retail"),
          "logistiek": ("orderpickers en chauffeurs", "hallen", "nachtploegen", "de cao Beroepsgoederenvervoer"),
          "horeca": ("bedieningsmedewerkers", "vestigingen", "seizoenskrachten", "de cao Horeca"),
          "facilitair": ("schoonmakers", "objecten", "avonddiensten", "de cao Schoonmaak"),
          "cultuur": ("crewleden", "zalen", "evenementdagen", "jullie eigen regeling")}
SECTOR_EN = {"zorg": ("care staff", "wards", "night shifts"), "kinderopvang": ("childcare staff", "groups", "early shifts"),
             "retail": ("store staff", "stores", "late openings"), "logistiek": ("pickers and drivers", "warehouses", "night shifts"),
             "horeca": ("service staff", "hotels", "seasonal workers"), "facilitair": ("cleaners", "sites", "evening shifts"),
             "cultuur": ("crew", "venues", "event days")}

# extra conversation blocks: each cue is (role, [variants]); a call takes several blocks, one variant per cue
BLOCKS_NL = [
    [("tw", ["Hoe gaat het met het inroosteren van de {w} op dit moment?", "Hoe ervaren de planners het werken met de {w} in Tulpwerk?"]),
     ("c", ["Over het algemeen goed. De {n} zijn het lastigst, daar hebben we altijd te weinig mensen voor.",
            "Redelijk. Vooral de {n} blijven puzzelen, maar dat ligt niet aan het systeem."]),
     ("tw", ["Gebruiken jullie de open-dienstenfunctie al, waarbij medewerkers zich zelf kunnen aanmelden?",
             "Hebben jullie de functie voor open diensten al aangezet? Dan kunnen mensen zelf reageren."]),
     ("c2", ["Op twee {l} wel, de rest nog niet. Daar willen de teamleiders het zelf houden.",
             "Nog niet overal. Een paar teamleiders vinden het spannend om controle uit handen te geven."]),
     ("tw", ["Wat we bij andere klanten zien is dat het per {l} uitrollen goed werkt. Ik kan een korte sessie met de "
             "teamleiders doen.", "Je kunt het per {l} aanzetten. Ik doe graag een korte demo voor de teamleiders."]),
     ("c", ["Dat is een goed idee, plan maar iets in na de zomer.", "Graag, dan kunnen ze hun vragen direct stellen."])],
    [("c2", ["Een vraag over {cao}: de nieuwe toeslagen per 1 juli, worden die automatisch meegenomen?",
             "Nog een praktische vraag: verwerken jullie de wijzigingen in {cao} zelf?"]),
     ("tw", ["De standaardregels uit {cao} updaten wij zelf. Afwijkende afspraken moeten jullie zelf instellen.",
             "Ja, de landelijke regels uit {cao} passen wij aan. Lokale afspraken blijven bij jullie beheer."]),
     ("c2", ["We hebben een paar afspraken met de OR over weekendtoeslagen die afwijken.",
             "Bij ons gelden een paar afwijkende afspraken met de ondernemingsraad."]),
     ("tw", ["Die kun je in het beheer per contracttype instellen. Ik stuur de handleiding nog even mee.",
             "Dat kan via beheer, regels per contractgroep. Ik zet de link in de samenvatting."]),
     ("c2", ["Top, dank je.", "Fijn."])],
    [("tw", ["Even kijken naar de supporttickets van het afgelopen kwartaal: {k} stuks, de meeste vragen over "
             "gebruikersbeheer.", "Jullie hadden het afgelopen kwartaal {k} tickets, vooral vragen, weinig echte bugs."]),
     ("c", ["Klopt, we hadden veel nieuwe mensen. De responstijd was meestal prima.",
            "Dat herken ik. Op één na zijn ze allemaal snel opgelost."]),
     ("tw", ["Is er iets waar jullie echt last van hadden?", "Zijn er dingen blijven liggen die je nog dwarszitten?"]),
     ("c2", ["De push-notificaties op sommige Android-telefoons kwamen een tijdje niet aan.",
             "Alleen dat de app op oudere telefoons af en toe vastliep."]),
     ("tw", ["Dat is opgelost in de laatste release, als het goed is merken jullie daar niets meer van.",
             "Daar is een fix voor uitgebracht, laat het weten als het nog voorkomt."])],
    [("tw", ["Op de roadmap staat voor het eerste kwartaal de budgetmodule: bezetting naast het personeelsbudget.",
             "Wat er aankomt: een module om de bezetting direct naast het budget te zien, gepland voor Q1."]),
     ("c", ["Interessant, dat doen we nu in Excel. Kost dat extra?", "Dat zou ons veel Excel schelen. Is dat een losse module?"]),
     ("tw", ["Voor Professional en Enterprise zit de basisversie erin, de uitgebreide variant wordt een add-on.",
             "De basis zit in jullie plan, de uitgebreide rapportages worden een aanvullende module."]),
     ("c", ["Houd ons op de hoogte, misschien willen we meedoen als pilot.", "Zet ons maar op de lijst voor de pilot."])],
    [("c2", ["Kan de koppeling met ons salarispakket ook de verlofuren meesturen?",
             "Een technische vraag: gaan de verlofuren ook mee in de export naar de salarisadministratie?"]),
     ("tw", ["Ja, als jullie Verlofbeheer gebruiken. Anders alleen de gewerkte uren en toeslagen.",
             "Dat kan, maar alleen met de module Verlofbeheer. Anders exporteren we de gewerkte uren."]),
     ("c2", ["Dan moeten we dat intern even bespreken.", "Goed om te weten, ik neem het mee naar de controller."]),
     ("tw", ["Ik stuur jullie een prijsindicatie voor de module, dan hebben jullie dat bij de hand.",
             "Ik zet een indicatie van de kosten in de mail."])],
    [("c", ["Over de factuur: kunnen jullie ons inkoopordernummer erop zetten? Onze crediteurenadministratie vraagt "
            "erom.", "Onze administratie wil graag een PO-nummer op de factuur, kan dat?"]),
     ("tw", ["Dat kan, dat komt als extra veld op de factuur. Stuur het nummer naar finance@tulpwerk.nl.",
             "Ja, we kunnen een referentieveld vullen. Mail het nummer even naar finance."]),
     ("c", ["Prima, doe ik.", "Doe ik vandaag nog."])],
    [("tw", ["Hoeveel gebruikers verwachten jullie het komende jaar, ongeveer?",
             "Verwachten jullie groei in het aantal medewerkers volgend jaar?"]),
     ("c", ["Ongeveer gelijk. Misschien iets meer flexkrachten in de piekmaanden.",
            "We groeien licht, vooral met tijdelijke krachten."]),
     ("tw", ["Bij de jaarlijkse herberekening nemen we het hoogste maandaantal van de laatste drie maanden, dat "
             "staat zo in de overeenkomst.", "Dat zien we terug bij de herberekening op de verjaardag van het "
             "contract, op basis van de laatste drie maanden."]),
     ("c2", ["Duidelijk.", "Oké, helder."])],
]
BLOCKS_EN = [
    [("tw", ["How is scheduling the {w} going at the moment?", "How do the planners find working with Tulpwerk for the {w}?"]),
     ("c", ["Generally fine. The {n} are the hardest, we're always short there.", "Not bad. The {n} remain a puzzle, but that's not the system."]),
     ("tw", ["Are you using the open shifts feature, where staff can sign up themselves?", "Have you switched on open shifts yet?"]),
     ("c2", ["At two {l}, not yet at the others.", "Not everywhere, some team leads prefer to keep control."]),
     ("tw", ["Rolling it out {l} by {l} works well. I can do a short session for the team leads.", "I'm happy to run a short demo for the team leads."]),
     ("c", ["Good idea, let's plan it.", "Please, then they can ask their questions directly."])],
    [("tw", ["Looking at last quarter's support tickets: {k} in total, mostly user management questions.", "You had {k} tickets last quarter, mostly questions."]),
     ("c", ["Right, we onboarded a lot of new staff. Response times were fine.", "Yes, almost all were solved quickly."]),
     ("c2", ["Only the push notifications on some Android phones were unreliable for a while.", "Just the app freezing on older phones now and then."]),
     ("tw", ["That was fixed in the latest release.", "There's a fix for that, let me know if it happens again."])],
    [("tw", ["On the roadmap for Q1: the budget module, staffing next to the personnel budget.", "Coming in Q1: staffing versus budget in one view."]),
     ("c", ["Interesting, we do that in Excel now. Is it extra?", "That would save us a lot of Excel. Separate module?"]),
     ("tw", ["The basic version is included in your plan; the extended reports will be an add-on.", "Basic is included, extended reporting will be an add-on."]),
     ("c", ["Keep us posted, we might join the pilot.", "Put us on the pilot list."])],
    [("c", ["About invoicing: could you put our purchase order number on the invoice?", "Our accounts payable team asks for a PO number on the invoice."]),
     ("tw", ["Sure, send it to finance@tulpwerk.nl and it will appear as a reference on the invoice.", "Yes, email the number to finance and we'll add it."]),
     ("c", ["Will do.", "I'll send it today."])],
]

# calls: date, time, customer, kind, Tulpwerk people (first = owner), language, main dialogue, notes
CALLS = [
    dict(date=dt.date(2026, 6, 10), time=(14, 0), code="C030", kind="Onderhandeling", tw=["tx03", "tw05"], fact="T04",
         topic="Kleine Reus - laatste ronde voorstel", main=[
             ("c", "We hebben de offerte intern besproken. Het bestuur wil graag door, maar de prijs per kindplaats "
                   "ligt bij ons onder druk."),
             ("tw", "Dat begrijp ik. In de offerte stond € 6,12 per gebruiker per maand voor Professional bij 380 "
                    "gebruikers."),
             ("c", "Als we drie jaar tekenen, wat kunnen jullie dan doen?"),
             ("tw2", "Bij een looptijd van 36 maanden kunnen we twaalf procent korting geven op de abonnementsprijs, "
                     "voor de hele looptijd. Dan kom je op € 5,39 per gebruiker."),
             ("c", "Twaalf procent voor drie jaar. En de verlofmodule erbij?"),
             ("tw", "Die zit er tegen lijstprijs in, € 0,85 per gebruiker. Implementatie € 5.000, die blijft gelijk."),
             ("c2", "En facturatie per kwartaal, met automatische incasso?"),
             ("tw", "Dat kan. Ik zet het in het orderformulier en stuur het vandaag nog via DocuSign."),
             ("c", "Dan hebben we een deal wat mij betreft, onder voorbehoud van de handtekening van de "
                   "voorzitter."),
             ("tw2", "Mooi. Dan starten we per 1 juli."),
         ], notes=["12% korting op de abonnementsprijs bij 36 maanden (Lotte akkoord in het gesprek).",
                   "Professional, 380 gebruikers, Verlofbeheer. Implementatie € 5.000.",
                   "Facturatie per kwartaal, SEPA-incasso. Start 1 juli 2026.",
                   "Actie Fleur: orderformulier via DocuSign; klant aanmaken in Stripe na ondertekening."]),
    dict(date=dt.date(2026, 6, 16), time=(10, 30), code="C080", kind="Exitgesprek", tw=["tx05"], fact="T06",
         topic="Duinrand - exitgesprek", main=[
             ("tw", "Jullie mail van vorige week was helder: jullie zeggen op per het einde van het contract, 31 "
                    "augustus. Ik wil vooral begrijpen waarom, en de overgang goed regelen."),
             ("c", "Het ligt niet aan jullie product. We hebben een nieuw HR-pakket gekozen voor de hele groep en daar "
                   "zit een roostermodule in. Dubbel betalen willen we niet."),
             ("tw", "Dat snap ik. Is dat besluit definitief, of is er ruimte voor een gesprek over de koppeling?"),
             ("c", "Definitief. Het contract met de nieuwe leverancier is getekend."),
             ("c2", "Wat we wel nodig hebben is een export van alle roosters en gewerkte uren van 2025 en 2026, voor "
                    "de accountant."),
             ("tw", "Die kunnen jullie zelf draaien tot en met 31 augustus, en daarna stellen we de data nog dertig "
                    "dagen beschikbaar. Ik stuur de handleiding mee."),
             ("c", "Prima. En de laatste facturatie is dan augustus?"),
             ("tw", "Ja, jullie hebben maandfacturatie, dus augustus is de laatste maand."),
         ], notes=["Opzegging per 31-08-2026 bevestigd (mail van 12-06, binnen de opzegtermijn).",
                   "Reden: nieuw HR-pakket met roostermodule voor de hele groep.",
                   "Data-export 2025-2026 voor de accountant; handleiding gestuurd.",
                   "Laatste factuur: augustus 2026."]),
    dict(date=dt.date(2026, 6, 23), time=(11, 0), code="C101", kind="Klachtgesprek", tw=["tw05"], fact="T22",
         topic="Polderpop - storing 9 juni", main=[
             ("c", "Jullie storing van 9 juni viel precies op de ochtend dat we vierhonderd vrijwilligers en "
                   "crewleden voor de opbouw aan het inroosteren waren. Dat heeft ons een halve dag gekost."),
             ("tw", "Dat begrijp ik heel goed en het spijt me echt. Het was een storing van 49 minuten in ons "
                    "datacenter, en we hebben de failover inmiddels verbeterd."),
             ("c", "Ik waardeer de uitleg, maar ik wil wel iets zien. We betalen elke maand en dit is ons drukste "
                   "seizoen."),
             ("tw", "Wat ik je kan aanbieden: juli en augustus rekenen we niet. Twee maanden gratis, als gebaar."),
             ("c", "Dat is netjes. Komt dat ook op papier?"),
             ("tw", "Ik bevestig het per mail en zorg dat het in de facturatie wordt verwerkt. Een addendum is niet "
                    "nodig, het is een eenmalige compensatie."),
             ("c", "Akkoord."),
         ], notes=["Compensatie voor de storing van 9 juni: juli en augustus 2026 gratis.",
                   "Bevestiging per mail door Lotte (24-06). Daan zet de coupon in Stripe."]),
    dict(date=dt.date(2026, 7, 9), time=(13, 30), code="C003", kind="Uitbreiding", tw=["tx04"], fact="T07",
         topic="Vechtstreek - uitbreiding wijkteams", main=[
             ("c", "Zoals gemaild: per 1 augustus nemen we de wijkteams van Breukelen en Loenen over. Dat zijn ruim "
                   "driehonderd medewerkers extra."),
             ("tw", "Gefeliciteerd. Dan gaan jullie van 900 naar ongeveer 1.250 gebruikers?"),
             ("c", "1.250, ja. En we willen dan ook urenregistratie, de wijkteams schrijven nu nog op papier."),
             ("tw", "Urenregistratie is € 1,25 per gebruiker per maand. De gebruikers rekenen we tegen jullie huidige "
                    "prijs. Ik maak een orderformulier per 1 augustus, dat loopt gelijk met jullie contract."),
             ("c2", "En dat komt gewoon op de maandfactuur?"),
             ("tw", "Ja, vanaf augustus ziet u het op de maandfactuur."),
             ("c", "Prima, stuur maar op."),
         ], notes=["Uitbreiding naar 1.250 gebruikers + Urenregistratie per 01-08-2026.",
                   "Orderformulier OF-2026 via DocuSign (getekend 14-07).",
                   "Actie Mehmet: doorzetten naar finance voor Stripe."]),
    dict(date=dt.date(2026, 7, 21), time=(15, 0), code="C131", kind="Kick-off", tw=["tx08", "tx06"], fact="T21",
         topic="Hotel Am Stadtpark Münster - kick-off", lang="en", main=[
             ("tw", "Welcome to Tulpwerk. Today is the kick-off: import of your staff, the roster rules for the hotel "
                    "and the go-live on 1 August."),
             ("c", "Thank you. One thing before we start: our data protection officer looked at your DPA."),
             ("tw", "Sure, what did he say?"),
             ("c", "He wants the Auftragsverarbeitungsvertrag in German, based on our own template. The English "
                   "version is not accepted by our group."),
             ("tw", "I understand. Our legal counsel, Milan, will send the DPA as a separate envelope. I'll ask him "
                    "about a German version."),
             ("c", "Good. We signed the subscription agreement and the order form already."),
             ("tw2", "For the import we need the staff list with contract hours by Friday."),
         ], notes=["Go-live 1 August 2026, 260 users, quarterly billing by card.",
                   "Customer's DPO wants a German AVV; Milan sends the DPA as a separate envelope.",
                   "Import of staff list by Friday 24 July."]),
    dict(date=dt.date(2026, 8, 12), time=(10, 0), code="C062", kind="Onderhandeling", tw=["tw06"], fact="T14",
         topic="DC Moerdijk-Zuid - onderhandeling", main=[
             ("c", "We hebben jullie offerte naast twee andere gelegd. Jullie zijn functioneel het sterkst, maar ook "
                   "het duurst."),
             ("tw", "Wat zou het verschil maken?"),
             ("c", "Korting op de abonnementsprijs en een lagere implementatie."),
             ("tw", "Bij 24 maanden kan ik acht procent korting geven op de abonnementsprijs. De implementatie blijft "
                    "€ 12.000, daar zit de koppeling met jullie WMS in."),
             ("c2", "Hoe factureren jullie die implementatie?"),
             ("tw", "Eenmalig, bij de start. Het abonnement maandelijks via incasso vanaf 1 september."),
             ("c", "Acht procent, 24 maanden, € 12.000 implementatie. Dat kan ik verdedigen."),
         ], notes=["8% korting bij 24 maanden (akkoord Lotte).",
                   "Professional + Urenregistratie, 700 gebruikers, maandelijkse incasso vanaf 01-09-2026.",
                   "Implementatie € 12.000 eenmalig bij start.", "Orderformulier volgt via DocuSign."]),
    dict(date=dt.date(2026, 8, 20), time=(13, 0), code="C001", kind="Verlengingsgesprek", tw=["tw07", "tw08", "tw02"],
         fact="T01", topic="Eemhorst - verlenging 2026", main=[
             ("c", "Ik ga eerlijk zijn: na juni twijfelden we serieus. Twee storingen in twee weken in de zomerplanning, "
                   "dat kunnen we ons niet permitteren."),
             ("tw3", "Dat begrijp ik. We hebben de testdekking voor multi-locatie flink uitgebreid en jullie omgeving "
                     "draait sinds juli op de nieuwe ruilmodule. Sindsdien geen incidenten."),
             ("c2", "Dat klopt, juli en augustus waren rustig."),
             ("tw", "We willen jullie graag houden. Ons voorstel: verlenging voor 24 maanden, 1.900 gebruikers, en "
                    "vijf procent korting op de geïndexeerde prijs, die prijs staat dan vast voor twee jaar."),
             ("c", "Vast voor twee jaar is belangrijk voor onze begroting. Vijf procent... kunnen jullie naar zeven?"),
             ("tw", "Vijf is echt het maximum bij deze omvang. Daarvoor krijgen jullie wel Premium Support met een "
                    "vaste contactpersoon, dat is Thijs."),
             ("c", "Goed. Dan doen we het. Stuur het orderformulier maar."),
             ("tw2", "Ik stuur het vandaag via DocuSign. Facturatie blijft jaarlijks vooraf per 1 september."),
         ], notes=["Verlenging 24 maanden per 01-09-2026, 1.900 gebruikers, 5% korting, prijs vast 24 maanden.",
                   "Premium Support blijft; Thijs vaste contactpersoon.",
                   "Jaarfactuur per 1 september, betaling per overschrijving.",
                   "Actie Thijs: orderformulier via DocuSign."]),
    dict(date=dt.date(2026, 9, 2), time=(9, 30), code="C043", kind="Gesprek opzegging", tw=["tx04", "tw14"], fact="T16",
         topic="Verbeek - opzegging", main=[
             ("c", "We hebben op 20 augustus opgezegd en nu krijgen we een brief dat het contract een jaar verlengd "
                   "is. Dat vinden we niet redelijk."),
             ("tw2", "Ik begrijp de frustratie. Het contract heeft een opzegtermijn van twee maanden voor het einde, "
                     "dus de opzegging had uiterlijk 31 juli binnen moeten zijn."),
             ("c", "Wij gingen ervan uit dat het per maand opzegbaar was na de eerste drie jaar."),
             ("tw2", "Nee, na de initiële looptijd wordt het steeds met twaalf maanden verlengd, artikel 9 van de "
                     "voorwaarden."),
             ("c2", "Kunnen we niet halverwege stoppen?"),
             ("tw", "We kunnen kijken naar minder gebruikers bij de herberekening, maar het contract loopt tot 30 "
                    "september 2027."),
             ("c", "Dan betalen we de factuur niet voordat dit is opgelost."),
         ], notes=["Klant betwist de verlenging; opzegging 20-08 kwam na de termijn (uiterlijk 31-07).",
                   "Contract verlengd tot 30-09-2027 (Milan).", "Klant dreigt de jaarfactuur van 1 oktober niet te betalen."]),
    dict(date=dt.date(2026, 9, 8), time=(11, 0), code="C044", kind="Uitbreiding", tw=["tx03"], fact="T13",
         topic="Brandsma - nieuwe vestigingen", main=[
             ("c", "Per half september openen we in Drachten en Heerenveen. Dat zijn 120 extra medewerkers."),
             ("tw", "Mooi. Dan gaan jullie naar 640 gebruikers. Wanneer willen jullie dat ingaat?"),
             ("c", "Vijftien september."),
             ("tw", "Dan reken ik de extra gebruikers naar rato tot het einde van jullie contractjaar, 31 maart. Dat "
                    "komt als aparte factuur."),
             ("c2", "Dus niet een heel jaar?"),
             ("tw", "Nee, alleen de resterende maanden. Bij de verlenging in april gaat het hele jaar over 640."),
         ], notes=["+120 gebruikers per 15-09-2026 (totaal 640).", "Naar rato tot 31-03-2027, aparte factuur."]),
    dict(date=dt.date(2026, 9, 9), time=(14, 30), code="C085", kind="Verlengingsgesprek", tw=["tx05"],
         topic="Hoge Veluwe - verlenging", main=[
             ("tw", "Jullie contract verlengt per 1 oktober weer voor een jaar. Zijn er wijzigingen in het aantal "
                    "medewerkers?"),
             ("c", "Ongeveer gelijk, misschien iets meer in het hoogseizoen."),
             ("tw", "Dan komt de jaarfactuur begin oktober, met de jaarlijkse indexatie."),
             ("c2", "Mag ik zeggen dat de betaling dit jaar wat later kan zijn? Onze liquiditeit is na de zomer altijd "
                    "krap tot de herfstvakantie."),
             ("tw", "Ik geef het door aan finance. Graag wel even laten weten wanneer jullie verwachten te betalen."),
         ], notes=["Verlenging per 01-10-2026 zonder wijzigingen.", "Klant waarschuwt voor late betaling na de zomer."]),
    dict(date=dt.date(2026, 9, 10), time=(10, 0), code="C004", kind="Verlengingsgesprek", tw=["tw08"], fact="T26",
         topic="Het Baken - verlenging", main=[
             ("c", "Het Baken staat er financieel niet ruim voor. Elke euro telt, en de indexatie van vorig jaar was "
                   "fors."),
             ("tw", "Dat begrijp ik. Vorig jaar was de inflatie hoog, dit jaar ligt de CPI rond de twee procent."),
             ("c", "Ook twee procent is voor ons veel geld. Kunnen jullie de indexatie dit jaar niet overslaan?"),
             ("tw", "Ik snap het. Ik ga ervan uit dat we de indexatie dit jaar achterwege laten, maar ik moet het nog "
                    "intern bespreken."),
             ("c", "Dat zou ons echt helpen. Dan verlengen we gewoon."),
             ("tw", "Dan noteer ik dat zo."),
         ], notes=["Verlenging per 01-10-2026.", "Klant vraagt indexatie 2026 over te slaan; intern bespreken.",
                   "Geen wijziging in aantal gebruikers."]),
    dict(date=dt.date(2026, 9, 24), time=(15, 0), code="C130", kind="Annual review", tw=["tx08"], lang="en",
         topic="Pflegedienst Rheinaue - annual review", main=[
             ("c", "The year was good. The nurses use the app a lot, especially for swapping weekend shifts."),
             ("tw", "Great. Your contract renews on 1 October. Any changes in the number of users?"),
             ("c", "Stable, about 520."),
             ("c2", "Can we get the leave module in German? Some of the older staff struggle with English labels."),
             ("tw", "The German translation is planned for Q1. I'll keep you posted."),
         ], notes=["Renewal 1 October 2026, ~520 users.", "Wants German labels in the leave module (Q1 2027)."]),
    dict(date=dt.date(2026, 10, 8), time=(11, 30), code="C035", kind="Verlengingsgesprek", tw=["tx05"],
         topic="De Boomhut - verlenging", main=[
             ("tw", "Per 1 november verlengt jullie contract weer. Hoe gaat het met de planning van de bso-locaties?"),
             ("c", "Goed. We openen in januari een nieuwe locatie, dan komen er misschien twintig mensen bij."),
             ("tw", "Die kunnen we gewoon toevoegen. De jaarfactuur van november komt met de jaarlijkse indexatie."),
         ], notes=["Verlenging per 01-11-2026.", "Nieuwe locatie januari 2027 (+20 gebruikers)."]),
    dict(date=dt.date(2026, 10, 15), time=(13, 0), code="C090", kind="Verlengingsgesprek", tw=["tx04"],
         topic="Glansrijk - verlenging", main=[
             ("tw", "Jullie verlengen per 1 november. Ik zie dat jullie het afgelopen jaar flink gegroeid zijn in "
                    "gebruikers."),
             ("c", "Klopt, we hebben twee nieuwe ziekenhuiscontracten. De schoonmakers daar plannen we ook via jullie."),
             ("tw", "Dan nemen we het hoogste aantal van de laatste drie maanden mee in de herberekening."),
             ("c2", "De jaarfactuur graag weer naar ons algemene factuuradres."),
         ], notes=["Verlenging per 01-11-2026, jaarfactuur.", "Herberekening gebruikers volgens contract."]),
    dict(date=dt.date(2026, 10, 20), time=(10, 0), code="C092", kind="Verlengingsgesprek", tw=["tx04"],
         topic="Rivierenland - verlenging", main=[
             ("tw", "Per 1 november gaat jullie volgende contractjaar in. Zijn er dingen die beter kunnen?"),
             ("c", "De rapportages per opdrachtgever. Die maken we nu nog in Excel."),
             ("tw", "Daar hebben we sinds de laatste release een standaardrapport voor. Ik laat het jullie zien."),
         ], notes=["Verlenging per 01-11-2026.", "Demo rapportage per opdrachtgever ingepland."]),
    dict(date=dt.date(2026, 11, 4), time=(14, 0), code="C063", kind="Escalatie", tw=["tx04", "tw12"],
         topic="Venlo Fulfilment - ontevredenheid support", main=[
             ("c", "Ik zal er niet omheen draaien: we kijken naar alternatieven. Drie keer in oktober duurde het meer "
                   "dan een dag voordat we antwoord hadden op een hoge-prioriteitsticket."),
             ("tw2", "Dat klopt, en dat is niet acceptabel. We hadden personeelstekort in het supportteam. Vanaf nu "
                     "pak ik jullie tickets persoonlijk op."),
             ("c", "Ons contract loopt tot februari. Als het voor die tijd niet beter wordt, verlengen we niet."),
             ("tw", "Helder. Ik maak een plan met wekelijkse check-ins tot de verlenging."),
         ], notes=["Klant overweegt niet te verlengen (verlenging 01-02-2027).", "Sem pakt hoge-prio tickets zelf op.",
                   "Wekelijkse check-in tot de verlenging."]),
    dict(date=dt.date(2026, 11, 19), time=(11, 0), code="C091", kind="QBR", tw=["tw08", "tw12"], fact="T15",
         topic="Wachtpost - QBR Q4", main=[
             ("c", "De export naar de salarisadministratie miste toeslaguren. Onze loonrun van 20 november was "
                   "bijna mislukt."),
             ("tw2", "De fix gaat mee in de release van 24 november. Tot die tijd draaien we de export handmatig "
                     "voor jullie na."),
             ("c", "Goed. En verder: ons contract loopt eind dit jaar af, toch? Drie jaar vanaf januari 2024."),
             ("tw", "Ik kijk het voor je na, ik meen dat het later was. Ik kom erop terug."),
             ("c", "Graag, want we moeten de begroting voor 2027 rond hebben."),
         ], notes=["Escalatie export toeslaguren; fix in release 24-11.",
                   "Klant vraagt naar einddatum contract (denkt eind 2026); Thijs zoekt het uit."]),
]


def vtt(path, cues, start_s=2.0):
    def ts(t):
        h, rem = divmod(t, 3600)
        m, s = divmod(rem, 60)
        return f"{int(h):02d}:{int(m):02d}:{s:06.3f}"
    lines = ["WEBVTT", ""]
    t = start_s
    for i, (spk, txt) in enumerate(cues, 1):
        dur = max(1.8, len(txt) / 11.0)
        lines += [str(i), f"{ts(t)} --> {ts(t + dur)}", f"{spk}: {txt}", ""]
        t += dur + 0.9 + (len(txt) % 7) * 0.8
    D.write_text(path, "\n".join(lines))
    return t


def speakers(call):
    c = call["code"]
    tw = call["tw"]
    sig, adm = contact(c, "sig"), contact(c, "adm")
    m = {"tw": pname(tw[0]), "c": cname(sig), "c2": cname(adm)}
    for k, pid in enumerate(tw[1:], 2):
        m[f"tw{k}"] = pname(pid)
    return m


def run():
    INDEX.clear()
    from . import zoom_talk
    zoom_talk.SEEN.clear()
    paths = []
    for call in CALLS:
        lang = call.get("lang", "nl")
        spk = speakers(call)
        r = R("zoom", call["code"], call["date"])
        ind = CUST[call["code"]]["industry"]
        if lang == "nl":
            w, l, n, cao = SECTOR[ind][0], SECTOR[ind][1], SECTOR[ind][2], SECTOR[ind][3]
        else:
            w, l, n = SECTOR_EN[ind]
            cao = ""
        fill = dict(c2=spk["c2"].split()[0], pct=r.randint(71, 93), w=w, l=l, n=n, cao=cao, k=r.randint(4, 23))
        from . import zoom_talk as ZT
        opening = [(role, txt.format(**fill)) for role, txt in (OPEN_NL if lang == "nl" else OPEN_EN)]
        closing = [(role, txt.format(**fill)) for role, txt in (CLOSE_NL if lang == "nl" else CLOSE_EN)]
        x, target, seq, before, main, after, nxt, closing = ZT.build(call, lang, opening, call["main"], closing)

        def est(items):
            return sum(max(1.8, len(t) / 11.0) + 0.9 + (len(t) % 7) * 0.8 for _, t in items)
        tail = nxt + closing
        i = 0
        while est(seq) < target * 0.45 - est(main) / 2 and i < 60:
            seq += before[i % len(before)]()
            i += 1
        seq += main
        i = 0
        while est(seq) + est(tail) < target and i < 80:
            seq += after[(i + r.randint(0, 5)) % len(after)]()
            i += 1
        seq += tail
        cues = []
        for j, (role, txt) in enumerate(seq):
            t = txt.strip()
            parts = [t] if len(t) < 120 or t.find(". ", 60) < 0 else [t[:t.find(". ", 60) + 1], t[t.find(". ", 60) + 2:]]
            for q, part in enumerate(parts):
                if part.strip():
                    cues.append((spk.get(role, spk["tw"]), ZT.speech_vary(part.strip(), (call["code"], j, q), lang)))
        h, mi = call["time"]
        local = dt.datetime(call["date"].year, call["date"].month, call["date"].day, h, mi, r.randint(0, 59), tzinfo=TZ)
        utc = local.astimezone(UTC)
        topic = call["topic"]
        folder = out(FOLDER, D.fname(f"{local:%Y-%m-%d %H.%M.%S} {topic}"))
        vtt_path = f"{folder}/GMT{utc:%Y%m%d-%H%M%S}_Recording.transcript.vtt"
        dur = vtt(vtt_path, cues)
        owner = call["tw"][0]
        c = CUST[call["code"]]
        title = (f"Notities {call['kind'].lower()} {c['hubspot_name']} {d_nl(call['date'])}" if lang == "nl" else
                 f"Notes {call['kind'].lower()} {c['hubspot_name']} {call['date']:%d %B %Y}")
        blocks = [("h1", title),
                  ("meta", (f"Zoom, {d_nl(call['date'])} {h:02d}:{mi:02d} - opname en transcript in de Zoom-map" if lang == "nl"
                            else f"Zoom, {call['date']:%d %B %Y} {h:02d}:{mi:02d} - recording and transcript in the Zoom folder")),
                  ("h2", "Aanwezig" if lang == "nl" else "Attendees"),
                  ("bullets", [f"{spk['c']} ({contact(call['code'], 'sig')['title']}, {c['hubspot_name']})",
                               f"{spk['c2']} ({contact(call['code'], 'adm')['title']}, {c['hubspot_name']})"]
                   + [f"{pname(p)} (Tulpwerk)" for p in call["tw"]]),
                  ("h2", "Afspraken en aandachtspunten" if lang == "nl" else "Agreements and points of attention"),
                  ("bullets", call["notes"]),
                  ("h2", "Vervolg" if lang == "nl" else "Next steps"),
                  ("p", ("Samenvatting per mail naar de klant. Deal en activiteiten bijgewerkt in HubSpot." if lang == "nl"
                         else "Summary sent to the customer by email. Deal and activities updated in HubSpot."))]
        notes_path = f"{folder}/{D.fname(title)}.docx"
        D.docx(notes_path, blocks, title=title, author=pname(owner),
               when=dt.datetime.combine(call["date"], dt.time(h + 1, mi)))
        paths += [vtt_path, notes_path]
        INDEX.append(dict(date=call["date"].isoformat(), time=f"{h:02d}:{mi:02d}", customer=call["code"],
                          kind=call["kind"], owner=owner, tulpwerk="|".join(pname(p) for p in call["tw"]),
                          customer_people=f"{spk['c']}|{spk['c2']}", language=lang, minutes=round(dur / 60, 1),
                          cues=len(cues), transcript=vtt_path, notes=notes_path, fact=call.get("fact", "")))
    return paths
