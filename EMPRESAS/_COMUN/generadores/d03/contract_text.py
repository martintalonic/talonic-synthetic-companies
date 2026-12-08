"""Texts of Tulpwerk's contracts: Subscription Agreement (versions 2019, 2021, 2023.1, 2025) and the data processing
agreement, in Dutch and English. Each article is a list of numbered clauses; {placeholders} are filled per contract."""

VERSION_LABEL = {"2019": "2019", "2021": "2021", "2023": "2023.1", "2025": "2025"}


def v(ver, **opts):
    """Version-dependent values."""
    return opts[ver] if ver in opts else opts["default"]


# ---------------------------------------------------------------- Subscription Agreement, Dutch
def sa_nl(ver):
    notice = v(ver, default="drie (3) maanden", **{"2023": "twee (2) maanden", "2025": "twee (2) maanden"})
    pay_days = v(ver, default="veertien (14) dagen", **{"2025": "dertig (30) dagen", "2023": "dertig (30) dagen"})
    avail = v(ver, default="99,5%", **{"2023": "99,7%", "2025": "99,7%"})
    cap = v(ver, **{"2019": "het bedrag dat Klant in de zes (6) maanden voorafgaand aan de schadeveroorzakende "
                            "gebeurtenis aan Tulpwerk heeft betaald",
                    "default": "het bedrag dat Klant in de twaalf (12) maanden voorafgaand aan de schadeveroorzakende "
                               "gebeurtenis aan Tulpwerk heeft betaald, met een maximum van € 500.000"})
    if ver in ("2019", "2021"):
        index = ["De Vergoedingen worden jaarlijks per de verjaardag van de Ingangsdatum (de 'Indexatiedatum') "
                 "aangepast met het procentuele verschil tussen de consumentenprijsindex (CPI), reeks Alle "
                 "huishoudens (2015=100), zoals gepubliceerd door het Centraal Bureau voor de Statistiek (CBS), van de "
                 "tweede kalendermaand vóór de Indexatiedatum en die van dezelfde maand een jaar eerder.",
                 "Tulpwerk kondigt de indexatie ten minste dertig (30) dagen vóór de Indexatiedatum schriftelijk of "
                 "per e-mail aan. Het achterwege laten van een aankondiging of het niet (tijdig) toepassen van de "
                 "indexatie houdt geen afstand van recht in; Tulpwerk kan de indexatie alsnog toepassen.",
                 "Een indexatie geeft Klant geen recht om de Overeenkomst tussentijds te beëindigen."]
    elif ver == "2023":
        index = ["De Vergoedingen worden jaarlijks per de verjaardag van de Ingangsdatum (de 'Indexatiedatum') "
                 "aangepast met de procentuele jaarmutatie van de CBS-index 'Cao-lonen per uur inclusief bijzondere "
                 "beloningen', totaal cao-sectoren, van de tweede kalendermaand vóór de Indexatiedatum. Tulpwerk "
                 "kiest voor deze index omdat de kosten van haar dienstverlening grotendeels personeelskosten zijn.",
                 "Indien het CBS de index niet meer publiceert, geldt de index die daar naar aard het dichtst bij "
                 "komt. Een in het Orderformulier afgesproken maximum gaat voor.",
                 "Tulpwerk kondigt de indexatie ten minste dertig (30) dagen vóór de Indexatiedatum aan. Het niet "
                 "(tijdig) toepassen van de indexatie houdt geen afstand van recht in.",
                 "Een indexatie geeft Klant geen recht om de Overeenkomst tussentijds te beëindigen."]
    else:
        index = ["De Vergoedingen worden jaarlijks per de verjaardag van de Ingangsdatum (de 'Indexatiedatum') "
                 "aangepast met de procentuele jaarmutatie van de consumentenprijsindex (CPI), reeks Alle "
                 "huishoudens, zoals gepubliceerd door het CBS, van de tweede kalendermaand vóór de "
                 "Indexatiedatum, met een maximum van vier procent (4%) per jaar.",
                 "Een in het Orderformulier afgesproken vaste prijs, prijsstaffel of lager maximum gaat voor op lid 1.",
                 "Tulpwerk kondigt de indexatie ten minste dertig (30) dagen vóór de Indexatiedatum aan. Het niet "
                 "(tijdig) toepassen van de indexatie houdt geen afstand van recht in.",
                 "Een indexatie geeft Klant geen recht om de Overeenkomst tussentijds te beëindigen."]
    arts = [
        ("Definities", [
            "In deze Overeenkomst hebben de volgende begrippen, met een hoofdletter geschreven, de betekenis die "
            "daaraan in dit artikel wordt toegekend.",
            "Dienst: de door Tulpwerk als software-as-a-service aangeboden toepassing voor roosterplanning, "
            "personeelsplanning, urenregistratie en verlofbeheer, inclusief de mobiele app, zoals beschreven in de "
            "productbeschrijving op de website van Tulpwerk en zoals afgenomen volgens het Orderformulier.",
            "Gebruiker: een natuurlijke persoon die door of namens Klant een account in de Dienst heeft gekregen en "
            "in een kalendermaand ten minste één keer is ingepland of heeft ingelogd ('actieve Gebruiker').",
            "Orderformulier: het door Partijen ondertekende document waarin de afgenomen Dienst, het plan, het "
            "aantal Gebruikers, de Vergoedingen, de Ingangsdatum en de looptijd zijn vastgelegd, en elk later "
            "ondertekend orderformulier voor uitbreiding of verlenging.",
            "Ingangsdatum: de datum vermeld in het eerste Orderformulier waarop de Dienst beschikbaar wordt gesteld.",
            "Vergoedingen: de in het Orderformulier vermelde abonnementsvergoedingen, eenmalige vergoedingen en "
            "vergoedingen voor aanvullende modules.",
            "Klantgegevens: alle gegevens die Klant of Gebruikers in de Dienst invoeren of laten verwerken, "
            "waaronder persoonsgegevens van medewerkers van Klant.",
            "Werkdag: maandag tot en met vrijdag, met uitzondering van in Nederland algemeen erkende feestdagen."]),
        ("Toepasselijkheid en rangorde", [
            "Deze Overeenkomst is van toepassing op alle Orderformulieren tussen Tulpwerk en Klant. Algemene "
            "(inkoop)voorwaarden van Klant zijn uitdrukkelijk niet van toepassing.",
            "Bij strijdigheid geldt de volgende rangorde: (a) het Orderformulier, met dien verstande dat een later "
            "Orderformulier voorgaat op een eerder; (b) de Verwerkersovereenkomst, voor zover het de verwerking van "
            "persoonsgegevens betreft; (c) deze Overeenkomst; (d) de bijlagen.",
            "Afwijkingen van deze Overeenkomst gelden alleen als zij schriftelijk in een Orderformulier of in een "
            "door beide Partijen ondertekend addendum zijn overeengekomen. Toezeggingen in e-mail, chat of telefoon "
            "binden Tulpwerk niet, tenzij zij door een tekenbevoegde vertegenwoordiger schriftelijk zijn bevestigd."]),
        ("De Dienst", [
            "Tulpwerk stelt de Dienst vanaf de Ingangsdatum beschikbaar aan Klant en de Gebruikers, voor de duur van "
            "de Overeenkomst en uitsluitend ten behoeve van de interne bedrijfsvoering van Klant.",
            "Tulpwerk mag de Dienst aanpassen en verbeteren. Wijzigingen die de kernfunctionaliteit wezenlijk "
            "beperken, kondigt Tulpwerk ten minste drie (3) maanden vooraf aan.",
            "Klant is verantwoordelijk voor de juistheid van de ingevoerde Klantgegevens, waaronder cao-regels, "
            "toeslagen en contracturen. Tulpwerk controleert de inhoud van roosters niet op naleving van de "
            "Arbeidstijdenwet of de toepasselijke cao, tenzij dat uitdrukkelijk als functionaliteit is afgenomen.",
            "Klant zorgt zelf voor de apparatuur, internetverbinding en browsers die nodig zijn om de Dienst te "
            "gebruiken, overeenkomstig de systeemeisen op de website van Tulpwerk."]),
        ("Implementatie en onboarding", [
            "Tulpwerk richt de Dienst in volgens een implementatieplan dat Partijen bij de start vaststellen. Het plan "
            "bevat de te importeren stamgegevens, de in te richten cao-regels en toeslagen, de koppelingen met de "
            "salarisadministratie en de planning van trainingen.",
            "Klant wijst een projectleider aan die beslissingen kan nemen en zorgt dat de benodigde gegevens tijdig en "
            "in het afgesproken formaat worden aangeleverd. Vertraging die het gevolg is van het niet tijdig "
            "aanleveren van gegevens komt voor rekening van Klant.",
            "De eenmalige implementatievergoeding dekt de werkzaamheden uit het implementatieplan. Aanvullende "
            "werkzaamheden worden vooraf begroot en tegen het dan geldende uurtarief gefactureerd.",
            "De abonnementsvergoeding is verschuldigd vanaf de Ingangsdatum, ook als de implementatie op dat moment "
            "nog niet is afgerond, tenzij de vertraging aan Tulpwerk is toe te rekenen."]),
        ("Verplichtingen van Klant", [
            "Klant gebruikt de Dienst overeenkomstig de Overeenkomst, de documentatie en de toepasselijke wet- en "
            "regelgeving, waaronder de Arbeidstijdenwet en de AVG.",
            "Het is Klant niet toegestaan de Dienst te gebruiken voor het verwerken van gegevens van derden die geen "
            "medewerker of flexkracht van Klant zijn, de Dienst door te verkopen of ter beschikking te stellen aan "
            "andere rechtspersonen dan in het Orderformulier genoemd, of de beveiliging van de Dienst te testen "
            "zonder voorafgaande schriftelijke toestemming.",
            "Klant draagt zorg voor de beveiliging van de eigen omgeving, waaronder het tijdig intrekken van accounts "
            "van medewerkers die uit dienst gaan en het instellen van SSO of multifactorauthenticatie waar "
            "beschikbaar.",
            "Klant vrijwaart Tulpwerk voor aanspraken van derden die het gevolg zijn van gebruik van de Dienst in "
            "strijd met dit artikel."]),
        ("Gebruikers en herberekening", [
            "De Vergoedingen worden berekend over het aantal Gebruikers in het Orderformulier. Klant mag tussentijds "
            "Gebruikers toevoegen; bijkomende Gebruikers worden gefactureerd tegen het dan geldende tarief per "
            "Gebruiker uit het Orderformulier.",
            "Jaarlijks per de Indexatiedatum stelt Tulpwerk het aantal actieve Gebruikers vast over de voorafgaande "
            "drie kalendermaanden. Het hoogste maandaantal wordt het aantal Gebruikers voor het volgende "
            "contractjaar (herberekening). Een daling van het aantal Gebruikers wordt pas per die datum verwerkt.",
            "Een uitbreiding met meer dan vijftien procent (15%) van het aantal Gebruikers of met een aanvullende "
            "module wordt vastgelegd in een nieuw Orderformulier en naar rato gefactureerd tot het einde van de "
            "lopende factuurperiode.",
            "Accounts zijn persoonlijk. Klant draagt er zorg voor dat inloggegevens niet worden gedeeld."]),
        ("Vergoedingen en betaling", [
            "Klant is de Vergoedingen verschuldigd zoals vermeld in het Orderformulier. Alle bedragen zijn exclusief "
            "omzetbelasting en andere heffingen van overheidswege.",
            "Abonnementsvergoedingen worden vooruit gefactureerd per factuurperiode (maand, kwartaal of jaar) zoals "
            "vermeld in het Orderformulier. Eenmalige vergoedingen worden gefactureerd bij ondertekening of bij de "
            "start van de implementatie.",
            f"Facturen worden verstuurd via het facturatieplatform van Tulpwerk en zijn betaalbaar binnen "
            f"{pay_days} na factuurdatum, of worden, als Klant daarvoor kiest, automatisch geïncasseerd via "
            "SEPA-incasso of creditcard. Betaling geschiedt uitsluitend op de rekening die op de factuur is vermeld.",
            "Bij niet-tijdige betaling is Klant zonder ingebrekestelling in verzuim en is Klant de wettelijke "
            "handelsrente verschuldigd. Tulpwerk mag de toegang tot de Dienst opschorten als een factuur meer dan "
            "dertig (30) dagen na de vervaldatum onbetaald is, na een schriftelijke herinnering met een termijn van "
            "ten minste tien (10) Werkdagen.",
            "Bezwaren tegen een factuur meldt Klant binnen dertig (30) dagen na factuurdatum schriftelijk en "
            "gemotiveerd. Bezwaar schort de betalingsverplichting voor het onbetwiste deel niet op."]),
        ("Indexatie", index),
        ("Looptijd, verlenging en opzegging", [
            "De Overeenkomst gaat in op de Ingangsdatum en heeft de initiële looptijd die in het Orderformulier is "
            "vermeld.",
            f"Na afloop van de initiële looptijd wordt de Overeenkomst telkens stilzwijgend verlengd met een periode "
            f"van twaalf (12) maanden, tenzij een Partij de Overeenkomst uiterlijk {notice} vóór het einde van de "
            "lopende periode schriftelijk opzegt.",
            "Opzegging door Klant geschiedt per e-mail aan support@tulpwerk.nl of aan de accountmanager, of per "
            "aangetekende brief. Tulpwerk bevestigt de ontvangst van een opzegging binnen vijf (5) Werkdagen. Een "
            "opzegging die na de opzegtermijn wordt ontvangen, geldt als opzegging tegen het einde van de "
            "eerstvolgende verlengingsperiode.",
            "Elke Partij kan de Overeenkomst met onmiddellijke ingang schriftelijk ontbinden als de andere Partij "
            "(a) in staat van faillissement wordt verklaard of surseance van betaling aanvraagt, of (b) een "
            "wezenlijke verplichting niet nakomt en die tekortkoming niet binnen dertig (30) dagen na een "
            "schriftelijke ingebrekestelling herstelt.",
            "Bij beëindiging stelt Tulpwerk de Klantgegevens gedurende dertig (30) dagen beschikbaar voor export in "
            "een gangbaar formaat (CSV of Excel). Daarna worden de Klantgegevens verwijderd overeenkomstig de "
            "Verwerkersovereenkomst. Reeds betaalde Vergoedingen worden niet gerestitueerd, tenzij de beëindiging het "
            "gevolg is van een toerekenbare tekortkoming van Tulpwerk."]),
        ("Beschikbaarheid en support", [
            f"Tulpwerk spant zich in om de Dienst op jaarbasis voor ten minste {avail} van de tijd beschikbaar te "
            "hebben, gemeten per kalendermaand, met uitzondering van aangekondigd onderhoud (maximaal vier uur per "
            "maand, buiten werktijden) en storingen die buiten de invloedssfeer van Tulpwerk liggen.",
            "Storingen meldt Klant via het supportportaal of per e-mail. Tulpwerk hanteert de reactietijden uit "
            "Bijlage 1. Bij een kritieke storing (de Dienst is voor alle Gebruikers onbereikbaar) informeert Tulpwerk "
            "de contactpersoon van Klant ten minste elk uur over de voortgang.",
            "Als de beschikbaarheid in een kalendermaand onder het genoemde niveau zakt, heeft Klant op verzoek recht "
            "op een creditering volgens Bijlage 1. Andere compensatie, waaronder gratis maanden, is alleen van "
            "toepassing als die schriftelijk is overeengekomen.",
            "Premium Support, indien afgenomen, omvat een vaste contactpersoon, verruimde ondersteuningstijden en "
            "een kwartaalreview."]),
        ("Gegevensbescherming en beveiliging", [
            "Voor zover Tulpwerk bij de uitvoering van de Overeenkomst persoonsgegevens verwerkt ten behoeve van "
            "Klant, treedt Tulpwerk op als verwerker en Klant als verwerkingsverantwoordelijke. Partijen sluiten "
            "daartoe een verwerkersovereenkomst die voldoet aan artikel 28 AVG (de 'Verwerkersovereenkomst').",
            "Tulpwerk host de Dienst uitsluitend in datacenters binnen de Europese Economische Ruimte en treft "
            "passende technische en organisatorische maatregelen, waaronder versleuteling van gegevens tijdens "
            "transport en in rust, toegangsbeheer op basis van rollen en periodieke penetratietesten.",
            "Tulpwerk is gecertificeerd volgens ISO/IEC 27001 en verstrekt op verzoek het certificaat en de "
            "verklaring van toepasselijkheid."]),
        ("Intellectueel eigendom", [
            "Alle intellectuele eigendomsrechten op de Dienst, de software, de documentatie en de daarop gebaseerde "
            "verbeteringen berusten bij Tulpwerk of haar licentiegevers. Klant verkrijgt uitsluitend een "
            "niet-exclusief, niet-overdraagbaar gebruiksrecht voor de duur van de Overeenkomst.",
            "Klantgegevens blijven eigendom van Klant. Tulpwerk mag geanonimiseerde en geaggregeerde gegevens over het "
            "gebruik van de Dienst gebruiken om de Dienst te verbeteren.",
            "Tulpwerk vrijwaart Klant tegen aanspraken van derden wegens inbreuk op intellectuele eigendomsrechten "
            "door het gebruik van de Dienst overeenkomstig deze Overeenkomst."]),
        ("Geheimhouding", [
            "Partijen houden alle vertrouwelijke informatie die zij van elkaar ontvangen geheim, gebruiken die "
            "uitsluitend voor de uitvoering van de Overeenkomst en verstrekken die alleen aan medewerkers en "
            "adviseurs die de informatie nodig hebben en tot geheimhouding verplicht zijn.",
            "De geheimhoudingsplicht geldt niet voor informatie die al openbaar was, rechtmatig van een derde is "
            "verkregen of op grond van de wet of een rechterlijke uitspraak moet worden verstrekt.",
            "De geheimhoudingsplicht blijft na het einde van de Overeenkomst vijf (5) jaar van kracht."]),
        ("Aansprakelijkheid", [
            f"De totale aansprakelijkheid van Tulpwerk wegens een toerekenbare tekortkoming of onrechtmatige daad is "
            f"beperkt tot vergoeding van directe schade, tot ten hoogste {cap}.",
            "Tulpwerk is niet aansprakelijk voor indirecte schade, waaronder gevolgschade, gederfde winst, gemiste "
            "besparingen, schade door bedrijfsstagnatie en schade door onjuiste roosters die het gevolg zijn van "
            "door Klant ingevoerde gegevens.",
            "De beperkingen in dit artikel gelden niet bij opzet of bewuste roekeloosheid van de leidinggevenden "
            "van Tulpwerk.",
            "Een vordering tot schadevergoeding vervalt als Klant de schade niet binnen zes (6) maanden na het "
            "ontstaan schriftelijk bij Tulpwerk heeft gemeld."]),
        ("Overmacht", [
            "Geen van de Partijen is gehouden tot nakoming van enige verplichting als zij daartoe verhinderd is door "
            "overmacht. Onder overmacht van Tulpwerk wordt mede verstaan: storingen bij hostingpartijen of "
            "telecomaanbieders, grootschalige cyberaanvallen ondanks passende maatregelen, en overheidsmaatregelen.",
            "Duurt de overmacht langer dan zestig (60) dagen, dan mag elke Partij de Overeenkomst schriftelijk "
            "ontbinden, zonder over en weer tot schadevergoeding gehouden te zijn."]),
        ("Wijziging van de voorwaarden", [
            "Tulpwerk mag deze Overeenkomst wijzigen voor nieuwe klanten en per de eerstvolgende verlenging voor "
            "bestaande klanten. Tulpwerk maakt de nieuwe versie ten minste drie (3) maanden voor de verlenging bekend.",
            "Een wijziging die Klant wezenlijk benadeelt, geldt niet tijdens een lopende periode zonder schriftelijke "
            "instemming van Klant."]),
        ("Referenties en personeel", [
            "Tulpwerk mag de naam en het logo van Klant gebruiken in een referentielijst, tenzij Klant daartegen "
            "schriftelijk bezwaar maakt. Voor case studies en persberichten is voorafgaande toestemming nodig.",
            "Gedurende de Overeenkomst en twaalf (12) maanden daarna neemt geen van de Partijen medewerkers van de "
            "andere Partij die bij de uitvoering betrokken waren in dienst zonder voorafgaand overleg."]),
        ("Slotbepalingen", [
            "Tulpwerk mag de Overeenkomst overdragen aan een groepsmaatschappij of aan een rechtsopvolger van de "
            "onderneming. Klant mag de Overeenkomst alleen overdragen met schriftelijke toestemming van Tulpwerk, "
            "die niet op onredelijke gronden wordt geweigerd.",
            "Wijzigingen van de tenaamstelling of de factuurgegevens van Klant, bijvoorbeeld na een fusie, meldt "
            "Klant schriftelijk. Tot die melding is verwerkt, blijven facturen op naam van de oorspronkelijke "
            "contractant geldig.",
            "Als een bepaling van deze Overeenkomst nietig blijkt, blijven de overige bepalingen van kracht. "
            "Partijen vervangen de nietige bepaling door een geldige bepaling die zo dicht mogelijk aansluit bij de "
            "bedoeling van de nietige bepaling.",
            "Op deze Overeenkomst is Nederlands recht van toepassing. Geschillen worden voorgelegd aan de bevoegde "
            "rechter van de Rechtbank Midden-Nederland, locatie Utrecht.",
            "Elektronische ondertekening, waaronder via DocuSign, heeft dezelfde rechtskracht als ondertekening op "
            "papier."]),
    ]
    annex = ("Bijlage 1 - Serviceniveaus en ondersteuning", [
        ["Prioriteit", "Omschrijving", "Reactietijd", "Streeftijd oplossing"],
        ["Kritiek", "Dienst onbereikbaar voor alle Gebruikers", "30 minuten (24/7)", "4 uur"],
        ["Hoog", "Kernfunctie (publiceren rooster, ruilen) werkt niet", "2 uur (werkdagen 7-19 uur)", "1 Werkdag"],
        ["Normaal", "Functie werkt beperkt, er is een workaround", "1 Werkdag", "5 Werkdagen"],
        ["Laag", "Vraag of verzoek", "2 Werkdagen", "in overleg"]],
        [["Beschikbaarheid per maand", "Creditering van de maandvergoeding"],
         [f"lager dan {avail} maar ten minste 99,0%", "5%"], ["lager dan 99,0% maar ten minste 97,0%", "10%"],
         ["lager dan 97,0%", "25%"]])
    return arts, annex


# ---------------------------------------------------------------- Subscription Agreement, English
PRODUCT_NL = [["Functie", "Essentials", "Professional", "Enterprise"],
              ["Roosters maken en publiceren", "ja", "ja", "ja"], ["Mobiele app en ruilverzoeken", "ja", "ja", "ja"],
              ["Beschikbaarheid en voorkeuren", "ja", "ja", "ja"], ["Cao-regels en toeslagen", "basis", "uitgebreid", "uitgebreid"],
              ["Meerdere locaties en pools", "-", "ja", "ja"], ["Budget- en bezettingsplanning", "-", "ja", "ja"],
              ["Koppeling salarisadministratie", "export", "export", "API + export"], ["SSO (SAML)", "-", "-", "ja"],
              ["Rapportages", "standaard", "uitgebreid", "maatwerk"], ["Support", "werkdagen", "werkdagen", "werkdagen + 24/7 kritiek"]]
PRODUCT_EN = [["Feature", "Essentials", "Professional", "Enterprise"],
              ["Create and publish rosters", "yes", "yes", "yes"], ["Mobile app and shift swaps", "yes", "yes", "yes"],
              ["Availability and preferences", "yes", "yes", "yes"], ["Collective agreement rules and allowances", "basic", "extended", "extended"],
              ["Multiple locations and pools", "-", "yes", "yes"], ["Budget and staffing planning", "-", "yes", "yes"],
              ["Payroll integration", "export", "export", "API + export"], ["SSO (SAML)", "-", "-", "yes"],
              ["Reporting", "standard", "extended", "custom"], ["Support", "business days", "business days", "business days + 24/7 critical"]]


def sa_en(ver):
    notice = v(ver, default="three (3) months", **{"2023": "two (2) months", "2025": "two (2) months"})
    pay_days = v(ver, default="fourteen (14) days", **{"2025": "thirty (30) days", "2023": "thirty (30) days"})
    avail = v(ver, default="99.5%", **{"2023": "99.7%", "2025": "99.7%"})
    cap = v(ver, **{"2019": "the fees paid by Customer to Tulpwerk in the six (6) months preceding the event giving "
                            "rise to the claim",
                    "default": "the fees paid by Customer to Tulpwerk in the twelve (12) months preceding the event "
                               "giving rise to the claim, and in any case EUR 500,000"})
    if ver in ("2019", "2021"):
        index = ["The Fees shall be adjusted on each anniversary of the Effective Date (the 'Indexation Date') by the "
                 "percentage change in the consumer price index (CPI), series All households (2015=100), published "
                 "by Statistics Netherlands (CBS), for the second calendar month before the Indexation Date compared "
                 "with the same month one year earlier.",
                 "Tulpwerk shall announce the indexation at least thirty (30) days before the Indexation Date in "
                 "writing or by email. Failure to announce or to apply (in time) the indexation does not constitute "
                 "a waiver; Tulpwerk may still apply it.",
                 "Indexation does not entitle Customer to terminate the Agreement early."]
    elif ver == "2023":
        index = ["The Fees shall be adjusted on each anniversary of the Effective Date (the 'Indexation Date') by the "
                 "year-on-year percentage change of the CBS index 'Collectively agreed wages per hour including "
                 "special payments' (cao-lonen), all collective agreement sectors, for the second calendar month "
                 "before the Indexation Date.",
                 "If CBS discontinues the index, the index closest to it in nature shall apply. A maximum agreed in "
                 "the Order Form prevails.",
                 "Tulpwerk shall announce the indexation at least thirty (30) days before the Indexation Date. "
                 "Failure to apply the indexation (in time) does not constitute a waiver.",
                 "Indexation does not entitle Customer to terminate the Agreement early."]
    else:
        index = ["The Fees shall be adjusted on each anniversary of the Effective Date (the 'Indexation Date') by the "
                 "year-on-year percentage change of the consumer price index (CPI), series All households, published "
                 "by CBS, for the second calendar month before the Indexation Date, capped at four per cent (4%) a "
                 "year.",
                 "A fixed price, price ramp or lower cap agreed in the Order Form prevails over paragraph 1.",
                 "Tulpwerk shall announce the indexation at least thirty (30) days before the Indexation Date. "
                 "Failure to apply the indexation (in time) does not constitute a waiver.",
                 "Indexation does not entitle Customer to terminate the Agreement early."]
    arts = [
        ("Definitions", [
            "Capitalised terms in this Agreement have the meaning given to them in this article.",
            "Service: the software-as-a-service application for shift planning, workforce scheduling, time "
            "registration and leave management offered by Tulpwerk, including the mobile app, as described on "
            "Tulpwerk's website and as ordered under the Order Form.",
            "User: a natural person who has been given an account in the Service by or on behalf of Customer and who "
            "is scheduled or logs in at least once in a calendar month ('active User').",
            "Order Form: the document signed by the Parties stating the Service, plan, number of Users, Fees, "
            "Effective Date and term, and any later signed order form for an expansion or renewal.",
            "Effective Date: the date stated in the first Order Form on which the Service is made available.",
            "Fees: the subscription fees, one-off fees and fees for additional modules stated in the Order Form.",
            "Customer Data: all data entered into or processed through the Service by Customer or Users, including "
            "personal data of Customer's employees.",
            "Business Day: Monday to Friday, excluding public holidays in the Netherlands."]),
        ("Scope and order of precedence", [
            "This Agreement applies to all Order Forms between Tulpwerk and Customer. Customer's general (purchasing) "
            "terms and conditions are expressly excluded.",
            "In case of conflict the following order applies: (a) the Order Form, a later Order Form prevailing over "
            "an earlier one; (b) the Data Processing Agreement, as regards personal data; (c) this Agreement; "
            "(d) the annexes.",
            "Deviations from this Agreement are only valid if agreed in writing in an Order Form or in an addendum "
            "signed by both Parties. Commitments made by email, chat or telephone do not bind Tulpwerk unless "
            "confirmed in writing by an authorised signatory."]),
        ("The Service", [
            "Tulpwerk shall make the Service available to Customer and its Users from the Effective Date, for the "
            "term of the Agreement and solely for Customer's internal business purposes.",
            "Tulpwerk may modify and improve the Service. Changes that materially reduce core functionality shall "
            "be announced at least three (3) months in advance.",
            "Customer is responsible for the accuracy of Customer Data, including collective labour agreement rules, "
            "allowances and contract hours. Tulpwerk does not check rosters for compliance with working-time "
            "legislation unless such functionality has been ordered.",
            "Customer shall provide the equipment, internet connection and browsers required to use the Service, in "
            "line with the system requirements published by Tulpwerk."]),
        ("Implementation and onboarding", [
            "Tulpwerk configures the Service according to an implementation plan agreed by the Parties at the start. "
            "The plan sets out the master data to be imported, the collective agreement rules and allowances to be "
            "configured, the integrations with payroll and the training schedule.",
            "Customer appoints a project lead who can take decisions and ensures that the required data is provided "
            "on time and in the agreed format. Delays caused by late delivery of data are at Customer's risk.",
            "The one-off implementation fee covers the work in the implementation plan. Additional work is estimated "
            "in advance and invoiced at the hourly rate then in force.",
            "The subscription fee is due from the Effective Date, even if implementation has not been completed by "
            "then, unless the delay is attributable to Tulpwerk."]),
        ("Customer obligations", [
            "Customer shall use the Service in accordance with the Agreement, the documentation and applicable laws, "
            "including working-time legislation and the GDPR.",
            "Customer shall not use the Service to process data of persons who are not employees or flexible workers "
            "of Customer, resell the Service or make it available to legal entities other than those named in the "
            "Order Form, or test the security of the Service without prior written consent.",
            "Customer is responsible for the security of its own environment, including revoking accounts of "
            "employees who leave and enabling SSO or multi-factor authentication where available.",
            "Customer shall indemnify Tulpwerk against third-party claims resulting from use of the Service in breach "
            "of this article."]),
        ("Users and true-up", [
            "The Fees are calculated on the number of Users in the Order Form. Customer may add Users during the "
            "term; additional Users are invoiced at the per-User rate in the Order Form then in force.",
            "On each Indexation Date Tulpwerk shall determine the number of active Users over the preceding three "
            "calendar months. The highest monthly number becomes the number of Users for the next contract year "
            "(true-up). A decrease in Users is only processed as of that date.",
            "An expansion by more than fifteen per cent (15%) of the number of Users or with an additional module "
            "shall be recorded in a new Order Form and invoiced pro rata until the end of the current billing "
            "period.",
            "Accounts are personal. Customer shall ensure that login credentials are not shared."]),
        ("Fees and payment", [
            "Customer shall pay the Fees stated in the Order Form. All amounts exclude VAT and other government "
            "levies. For customers established in another EU Member State, VAT is reverse charged where applicable.",
            "Subscription fees are invoiced in advance per billing period (month, quarter or year) as stated in the "
            "Order Form. One-off fees are invoiced on signature or at the start of the implementation.",
            f"Invoices are sent through Tulpwerk's billing platform and are payable within {pay_days} of the invoice "
            "date or, if Customer so elects, collected automatically by SEPA Direct Debit or card. Payment shall "
            "only be made to the account stated on the invoice.",
            "If payment is late, Customer is in default without notice and owes statutory commercial interest under "
            "Dutch law. Tulpwerk may suspend access to the Service if an invoice remains unpaid more than thirty (30) "
            "days after the due date, after a written reminder giving at least ten (10) Business Days.",
            "Disputes about an invoice must be notified in writing, with reasons, within thirty (30) days of the "
            "invoice date. A dispute does not suspend payment of the undisputed part."]),
        ("Indexation", index),
        ("Term, renewal and termination", [
            "The Agreement commences on the Effective Date and has the initial term stated in the Order Form.",
            f"After the initial term, the Agreement renews automatically for successive periods of twelve (12) "
            f"months unless either Party gives written notice of termination at least {notice} before the end of the "
            "then-current term.",
            "Customer may give notice by email to support@tulpwerk.nl or to its account manager, or by registered "
            "letter. Tulpwerk shall confirm receipt of a notice within five (5) Business Days. Notice received after "
            "the notice period takes effect at the end of the next renewal period.",
            "Either Party may terminate the Agreement with immediate effect by written notice if the other Party "
            "(a) is declared bankrupt or applies for a moratorium of payments, or (b) materially breaches the "
            "Agreement and fails to remedy the breach within thirty (30) days of a written notice of default.",
            "On termination Tulpwerk shall keep Customer Data available for export in a common format (CSV or "
            "Excel) for thirty (30) days, after which it is deleted in accordance with the Data Processing "
            "Agreement. Fees already paid are not refunded unless termination results from Tulpwerk's breach."]),
        ("Availability and support", [
            f"Tulpwerk shall use reasonable efforts to make the Service available at least {avail} of the time, "
            "measured per calendar month, excluding announced maintenance (at most four hours a month, outside "
            "office hours) and incidents beyond Tulpwerk's reasonable control.",
            "Customer reports incidents through the support portal or by email. Tulpwerk applies the response times "
            "in Annex 1. During a critical incident Tulpwerk shall update Customer's contact at least hourly.",
            "If availability in a calendar month falls below that level, Customer is entitled on request to a "
            "service credit under Annex 1. Any other compensation, including free months, applies only if agreed in "
            "writing.",
            "Premium Support, if ordered, includes a dedicated contact, extended support hours and a quarterly "
            "review."]),
        ("Data protection and security", [
            "To the extent Tulpwerk processes personal data on behalf of Customer, Tulpwerk acts as processor and "
            "Customer as controller. The Parties enter into a data processing agreement meeting Article 28 GDPR "
            "(the 'Data Processing Agreement').",
            "Tulpwerk hosts the Service exclusively in data centres within the European Economic Area and takes "
            "appropriate technical and organisational measures, including encryption in transit and at rest, "
            "role-based access control and periodic penetration tests.",
            "Tulpwerk is certified to ISO/IEC 27001 and provides the certificate and statement of applicability on "
            "request."]),
        ("Intellectual property", [
            "All intellectual property rights in the Service, the software, the documentation and improvements "
            "thereto vest in Tulpwerk or its licensors. Customer obtains a non-exclusive, non-transferable right of "
            "use for the term of the Agreement.",
            "Customer Data remains Customer's property. Tulpwerk may use anonymised and aggregated usage data to "
            "improve the Service.",
            "Tulpwerk shall indemnify Customer against third-party claims that use of the Service in accordance with "
            "this Agreement infringes intellectual property rights."]),
        ("Confidentiality", [
            "Each Party shall keep confidential all confidential information received from the other, use it only "
            "to perform the Agreement and disclose it only to employees and advisers who need it and are bound by "
            "confidentiality.",
            "This does not apply to information that is public, lawfully obtained from a third party or required to "
            "be disclosed by law or court order.",
            "This obligation survives termination for five (5) years."]),
        ("Liability", [
            f"Tulpwerk's total liability for breach of contract or tort is limited to direct damage, up to at most "
            f"{cap}.",
            "Tulpwerk is not liable for indirect damage, including consequential loss, loss of profit, missed "
            "savings, business interruption and damage caused by incorrect rosters resulting from data entered by "
            "Customer.",
            "These limitations do not apply in the event of wilful misconduct or gross negligence of Tulpwerk's "
            "management.",
            "Any claim lapses unless notified in writing within six (6) months after the damage arose."]),
        ("Force majeure", [
            "Neither Party is obliged to perform any obligation if prevented by force majeure, which for Tulpwerk "
            "includes failures of hosting or telecom providers, large-scale cyber attacks despite appropriate "
            "measures, and government measures.",
            "If force majeure lasts more than sixty (60) days, either Party may terminate the Agreement in writing "
            "without liability for damages."]),
        ("Changes to the terms", [
            "Tulpwerk may amend this Agreement for new customers and, for existing customers, as of the next renewal. "
            "Tulpwerk shall publish the new version at least three (3) months before the renewal.",
            "A change that materially disadvantages Customer does not apply during a current term without Customer's "
            "written consent."]),
        ("References and staff", [
            "Tulpwerk may use Customer's name and logo in a reference list unless Customer objects in writing. Case "
            "studies and press releases require prior consent.",
            "During the Agreement and for twelve (12) months thereafter neither Party shall hire employees of the "
            "other Party who were involved in its performance without prior consultation."]),
        ("Miscellaneous", [
            "Tulpwerk may assign the Agreement to a group company or to a successor of its business. Customer may "
            "assign the Agreement only with Tulpwerk's written consent, which shall not be unreasonably withheld.",
            "Customer shall notify in writing any change of its name or billing details, for example after a "
            "merger. Until the change is processed, invoices in the name of the original contracting party remain "
            "valid.",
            "If any provision is void, the remaining provisions remain in force and the Parties shall replace the "
            "void provision by a valid one that comes as close as possible to its purpose.",
            "This Agreement is governed by the laws of the Netherlands. Disputes shall be submitted to the competent "
            "court of the District Court of Midden-Nederland, location Utrecht.",
            "Electronic signature, including through DocuSign, has the same legal effect as a handwritten "
            "signature."]),
    ]
    annex = ("Annex 1 - Service levels and support", [
        ["Priority", "Description", "Response time", "Target resolution"],
        ["Critical", "Service unavailable for all Users", "30 minutes (24/7)", "4 hours"],
        ["High", "Core function (publishing rosters, shift swaps) not working", "2 hours (business days 7am-7pm)", "1 Business Day"],
        ["Normal", "Function impaired, workaround available", "1 Business Day", "5 Business Days"],
        ["Low", "Question or request", "2 Business Days", "by agreement"]],
        [["Availability per month", "Credit on the monthly fee"], [f"below {avail} but at least 99.0%", "5%"],
         ["below 99.0% but at least 97.0%", "10%"], ["below 97.0%", "25%"]])
    return arts, annex


# ---------------------------------------------------------------- DPA
SUBPROCESSORS = [
    ("Nordwolk Cloud B.V.", "Amsterdam, Nederland", "Hosting en back-ups van de Dienst", "Nederland"),
    ("MailBrug B.V.", "Rotterdam, Nederland", "Versturen van e-mailnotificaties (roosters, ruilverzoeken)", "Nederland"),
    ("SMS-Centrale Benelux B.V.", "Eindhoven, Nederland", "Versturen van sms-notificaties", "Nederland"),
    ("Logboek Monitoring GmbH", "Frankfurt am Main, Duitsland", "Applicatie- en foutmonitoring", "Duitsland"),
]


def dpa_nl():
    arts = [
        ("Onderwerp en duur", [
            "Deze Verwerkersovereenkomst is onderdeel van de Abonnementsovereenkomst tussen Partijen en regelt de "
            "verwerking van persoonsgegevens door Tulpwerk (verwerker) ten behoeve van Klant "
            "(verwerkingsverantwoordelijke) bij het leveren van de Dienst.",
            "Deze Verwerkersovereenkomst geldt zolang Tulpwerk persoonsgegevens verwerkt in opdracht van Klant en "
            "eindigt niet eerder dan nadat alle persoonsgegevens zijn teruggegeven of verwijderd."]),
        ("Verwerking op instructie", [
            "Tulpwerk verwerkt de persoonsgegevens uitsluitend op basis van schriftelijke instructies van Klant, "
            "waaronder de instructies die blijken uit de Abonnementsovereenkomst en het gebruik van de Dienst door "
            "Klant, tenzij een op Tulpwerk van toepassing zijnde wettelijke bepaling haar tot verwerking verplicht.",
            "Tulpwerk stelt Klant onmiddellijk in kennis als een instructie naar haar oordeel inbreuk maakt op de "
            "AVG of andere wetgeving inzake gegevensbescherming.",
            "De categorieën betrokkenen, de soorten persoonsgegevens en de doeleinden van de verwerking staan in "
            "Bijlage A. Klant voert geen bijzondere persoonsgegevens in de Dienst in, met uitzondering van "
            "verzuimregistratie zonder medische gegevens als die module is afgenomen."]),
        ("Geheimhouding", [
            "Tulpwerk zorgt ervoor dat personen die onder haar gezag persoonsgegevens verwerken tot geheimhouding "
            "zijn verplicht en alleen toegang hebben voor zover dat voor hun werkzaamheden nodig is."]),
        ("Beveiliging", [
            "Tulpwerk neemt passende technische en organisatorische maatregelen om de persoonsgegevens te beveiligen "
            "tegen verlies en onrechtmatige verwerking, rekening houdend met de stand van de techniek en de risico's. "
            "De maatregelen staan in Bijlage B.",
            "Tulpwerk evalueert de maatregelen ten minste jaarlijks en laat haar informatiebeveiliging jaarlijks "
            "toetsen door een onafhankelijke certificerende instelling (ISO/IEC 27001)."]),
        ("Subverwerkers", [
            "Klant geeft Tulpwerk algemene toestemming om de subverwerkers in Bijlage C in te schakelen.",
            "Tulpwerk informeert Klant ten minste dertig (30) dagen vooraf over een voorgenomen nieuwe subverwerker. "
            "Klant kan binnen die termijn op redelijke gronden bezwaar maken; als Partijen geen oplossing vinden, mag "
            "Klant de betrokken Dienst opzeggen per de datum waarop de subverwerker wordt ingeschakeld.",
            "Tulpwerk legt subverwerkers ten minste dezelfde verplichtingen op als in deze Verwerkersovereenkomst en "
            "blijft jegens Klant aansprakelijk voor hun nakoming.",
            "Tulpwerk verwerkt de persoonsgegevens uitsluitend binnen de Europese Economische Ruimte."]),
        ("Rechten van betrokkenen", [
            "Tulpwerk ondersteunt Klant, voor zover redelijkerwijs mogelijk, bij het beantwoorden van verzoeken van "
            "betrokkenen tot inzage, rectificatie, wissing, beperking, overdraagbaarheid en bezwaar. Verzoeken die "
            "Tulpwerk rechtstreeks ontvangt, stuurt zij binnen vijf (5) Werkdagen door aan Klant."]),
        ("Inbreuken in verband met persoonsgegevens", [
            "Tulpwerk informeert Klant zonder onredelijke vertraging en uiterlijk binnen vierentwintig (24) uur nadat "
            "zij kennis heeft genomen van een inbreuk in verband met persoonsgegevens.",
            "De melding bevat ten minste de aard van de inbreuk, de (vermoedelijke) categorieën en aantallen "
            "betrokkenen en gegevens, de waarschijnlijke gevolgen en de genomen of voorgestelde maatregelen.",
            "Klant beslist over een melding aan de Autoriteit Persoonsgegevens en aan betrokkenen. Tulpwerk verleent "
            "daarbij de redelijkerwijs benodigde medewerking."]),
        ("Audit", [
            "Tulpwerk stelt Klant alle informatie ter beschikking die nodig is om de nakoming van artikel 28 AVG aan "
            "te tonen, in de eerste plaats door het overleggen van het ISO/IEC 27001-certificaat en een recent "
            "rapport van een penetratietest.",
            "Klant mag eenmaal per jaar, op eigen kosten en na een aankondiging van ten minste dertig (30) dagen, een "
            "audit laten uitvoeren door een onafhankelijke deskundige die tot geheimhouding is verplicht."]),
        ("Teruggave en verwijdering", [
            "Na het einde van de Abonnementsovereenkomst stelt Tulpwerk de persoonsgegevens gedurende dertig (30) "
            "dagen beschikbaar voor export en verwijdert zij daarna alle persoonsgegevens, inclusief kopieën, "
            "uiterlijk binnen negentig (90) dagen, tenzij een wettelijke bewaarplicht geldt.",
            "Back-ups worden binnen de reguliere back-upcyclus van vijfendertig (35) dagen overschreven."]),
        ("Aansprakelijkheid en slotbepalingen", [
            "Voor de aansprakelijkheid van Partijen onder deze Verwerkersovereenkomst geldt de regeling in de "
            "Abonnementsovereenkomst.",
            "Op deze Verwerkersovereenkomst is Nederlands recht van toepassing. Geschillen worden voorgelegd aan de "
            "Rechtbank Midden-Nederland, locatie Utrecht."]),
    ]
    annexes = [
        ("Bijlage A - Verwerkingen", [
            ["Onderwerp", "Omschrijving"],
            ["Betrokkenen", "Medewerkers, uitzendkrachten, oproepkrachten en stagiairs van Klant; beheerders"],
            ["Persoonsgegevens", "Naam, personeelsnummer, functie, afdeling/locatie, contracturen, beschikbaarheid, "
                                 "ingeplande en gewerkte diensten, verlof, e-mailadres, mobiel nummer, inloggegevens"],
            ["Doeleinden", "Opstellen en publiceren van roosters, ruilen van diensten, urenregistratie, verlofbeheer, "
                           "export naar de salarisadministratie van Klant"],
            ["Bewaartermijn", "Duur van de overeenkomst plus de termijn van artikel 9"]]),
        ("Bijlage B - Beveiligingsmaatregelen", [
            ["Maatregel", "Invulling"],
            ["Versleuteling", "TLS 1.2 of hoger tijdens transport; AES-256 in rust"],
            ["Toegang", "Rolgebaseerde autorisatie, multifactorauthenticatie voor medewerkers van Tulpwerk, SSO (SAML) "
                        "voor Klant"],
            ["Logging", "Audit-logging van inloggen en wijzigingen, 12 maanden bewaard"],
            ["Back-ups", "Dagelijks, versleuteld, in een tweede datacenter in Nederland, 35 dagen"],
            ["Testen", "Jaarlijkse penetratietest door een externe partij; kwetsbaarheidsscans wekelijks"],
            ["Organisatie", "ISO/IEC 27001, geheimhoudingsverklaringen, VOG voor medewerkers met productietoegang"]]),
        ("Bijlage C - Subverwerkers", [["Subverwerker", "Vestiging", "Activiteit", "Locatie verwerking"]]
         + [list(s) for s in SUBPROCESSORS]),
    ]
    return arts, annexes


def dpa_en():
    arts = [
        ("Subject matter and duration", [
            "This Data Processing Agreement forms part of the Subscription Agreement between the Parties and governs "
            "the processing of personal data by Tulpwerk (processor) on behalf of Customer (controller) in providing "
            "the Service.",
            "It applies for as long as Tulpwerk processes personal data on behalf of Customer and does not end "
            "before all personal data have been returned or deleted."]),
        ("Processing on instructions", [
            "Tulpwerk processes personal data only on documented instructions from Customer, including those "
            "resulting from the Subscription Agreement and Customer's use of the Service, unless required by Union "
            "or Member State law.",
            "Tulpwerk shall immediately inform Customer if, in its opinion, an instruction infringes the GDPR or "
            "other data protection law.",
            "The categories of data subjects, types of personal data and purposes are set out in Annex A. Customer "
            "shall not enter special categories of personal data into the Service, except absence registration "
            "without medical details where that module is ordered."]),
        ("Confidentiality", [
            "Tulpwerk ensures that persons authorised to process the personal data have committed themselves to "
            "confidentiality and only have access to the extent necessary for their tasks."]),
        ("Security", [
            "Tulpwerk implements appropriate technical and organisational measures to protect the personal data, "
            "taking into account the state of the art and the risks. The measures are listed in Annex B.",
            "Tulpwerk evaluates the measures at least annually and has its information security audited annually "
            "by an independent certification body (ISO/IEC 27001)."]),
        ("Sub-processors", [
            "Customer gives Tulpwerk general authorisation to engage the sub-processors listed in Annex C.",
            "Tulpwerk shall inform Customer at least thirty (30) days in advance of any intended new sub-processor. "
            "Customer may object on reasonable grounds within that period; if no solution is found, Customer may "
            "terminate the affected Service as of the date the sub-processor is engaged.",
            "Tulpwerk imposes on sub-processors obligations at least equivalent to those in this agreement and "
            "remains liable to Customer for their performance.",
            "Tulpwerk processes the personal data exclusively within the European Economic Area."]),
        ("Data subject rights", [
            "Tulpwerk assists Customer, insofar as reasonably possible, in responding to requests from data subjects "
            "for access, rectification, erasure, restriction, portability and objection. Requests received directly "
            "are forwarded to Customer within five (5) Business Days."]),
        ("Personal data breaches", [
            "Tulpwerk notifies Customer without undue delay and in any event within twenty-four (24) hours after "
            "becoming aware of a personal data breach.",
            "The notification describes at least the nature of the breach, the (likely) categories and numbers of "
            "data subjects and records, the likely consequences and the measures taken or proposed.",
            "Customer decides on notification to the supervisory authority and to data subjects; Tulpwerk provides "
            "reasonable assistance."]),
        ("Audits", [
            "Tulpwerk makes available all information necessary to demonstrate compliance with Article 28 GDPR, "
            "primarily by providing its ISO/IEC 27001 certificate and a recent penetration test report.",
            "Customer may, once a year, at its own cost and with at least thirty (30) days' notice, have an audit "
            "carried out by an independent expert bound by confidentiality."]),
        ("Return and deletion", [
            "After termination of the Subscription Agreement Tulpwerk keeps the personal data available for export "
            "for thirty (30) days and then deletes all personal data, including copies, within ninety (90) days, "
            "unless retention is required by law.",
            "Backups are overwritten within the regular backup cycle of thirty-five (35) days."]),
        ("Liability and final provisions", [
            "Liability under this agreement is governed by the Subscription Agreement.",
            "This agreement is governed by the laws of the Netherlands. Disputes shall be submitted to the District "
            "Court of Midden-Nederland, location Utrecht."]),
    ]
    annexes = [
        ("Annex A - Processing", [
            ["Subject", "Description"],
            ["Data subjects", "Customer's employees, agency and on-call workers, interns; administrators"],
            ["Personal data", "Name, employee number, job title, department/location, contract hours, availability, "
                              "scheduled and worked shifts, leave, email address, mobile number, login data"],
            ["Purposes", "Creating and publishing rosters, shift swaps, time registration, leave management, export "
                         "to Customer's payroll administration"],
            ["Retention", "Term of the agreement plus the period in article 9"]]),
        ("Annex B - Security measures", [
            ["Measure", "Implementation"],
            ["Encryption", "TLS 1.2 or higher in transit; AES-256 at rest"],
            ["Access", "Role-based authorisation, multi-factor authentication for Tulpwerk staff, SSO (SAML) for "
                       "Customer"],
            ["Logging", "Audit logging of logins and changes, kept 12 months"],
            ["Backups", "Daily, encrypted, in a second data centre in the Netherlands, 35 days"],
            ["Testing", "Annual external penetration test; weekly vulnerability scans"],
            ["Organisation", "ISO/IEC 27001, confidentiality undertakings, certificate of conduct for staff with "
                             "production access"]]),
        ("Annex C - Sub-processors", [["Sub-processor", "Establishment", "Activity", "Location of processing"]]
         + [[s[0], s[1].replace("Nederland", "Netherlands").replace("Duitsland", "Germany"), s[2], s[3]
             .replace("Nederland", "Netherlands").replace("Duitsland", "Germany")] for s in SUBPROCESSORS]),
    ]
    annexes[2][1][1][2] = "Hosting and backups of the Service"
    annexes[2][1][2][2] = "Sending email notifications (rosters, swap requests)"
    annexes[2][1][3][2] = "Sending text message notifications"
    annexes[2][1][4][2] = "Application and error monitoring"
    return arts, annexes
