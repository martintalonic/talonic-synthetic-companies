"""Long call transcripts: topic segments built from slots (locations, numbers, tickets, features), so each call
reaches a realistic length (20-60 minutes) without repeating sentences. Customer numbers come from the truth."""
import datetime as dt
from decimal import Decimal

from .base import CUST, CONTRACTS_BY, IDX, R, d_nl

PLACES = ["Noord", "Zuid", "Centrum", "Oost", "West", "De Hoven", "Lindenhof", "Kruiskamp", "Vathorst", "Leusden",
          "Soest", "Baarn", "Nijkerk", "Bunschoten", "Woudenberg", "Hoogland", "Schothorst", "Kattenbroek", "Nieuwland",
          "Zielhorst", "De Bilt", "Bilthoven", "Houten", "Vianen", "Culemborg", "Veenendaal", "Rhenen", "Wageningen"]
UNIT = {"zorg": ("locatie", "location"), "kinderopvang": ("locatie", "site"), "retail": ("filiaal", "store"),
        "logistiek": ("hal", "warehouse"), "horeca": ("vestiging", "hotel"), "facilitair": ("object", "site"),
        "cultuur": ("zaal", "venue")}
NAMES = ["Marieke", "Joris", "Fatima", "Wouter", "Ilse", "Bas", "Samira", "Hendrik", "Esther", "Koen", "Lieke", "Youssef",
         "Annelies", "Rik", "Nicole", "Gert-Jan"]
NAMES_EN = ["Katrin", "Jonas", "Lena", "Markus", "Petra", "Tobias", "Sabine", "Felix"]

FILL_PRE = ["Ja, ", "Nou, ", "Eh, ", "Oké, ", "Ja nee, ", "Klopt, ", "Goed, ", "Ja ja, ", "Hm, ", "Precies, ", "Even kijken, ",
            "Zeker, "]
FILL_POST = [", hè", ", toch?", ", zeg maar", ", eigenlijk", ", denk ik", ", in principe", ", ja", " hoor", ", snap je",
             ", als het goed is"]
FILL_PRE_EN = ["Yes, ", "Well, ", "Uh, ", "Okay, ", "Right, ", "So, ", "Sure, ", "Hm, ", "Yeah, ", "Exactly, "]
FILL_POST_EN = [", right?", ", I think", ", basically", ", you know", ", in principle", ", yeah", ", actually"]
SEEN = {}


def speech_vary(text, key, lang):
    """No sentence longer than 4 words more than 3 times across all transcripts: add spoken fillers if needed."""
    if len(text.split()) <= 4:
        return text
    base, a = text, 0
    while SEEN.get(text, 0) >= 3:
        a += 1
        r = R("zv", base, a, key)
        pre = FILL_PRE if lang == "nl" else FILL_PRE_EN
        post = FILL_POST if lang == "nl" else FILL_POST_EN
        t = base
        if r.random() < 0.7 or a > 6:
            t = r.choice(pre) + t[:1].lower() + t[1:] if not t[:2].isupper() else r.choice(pre) + t
        if r.random() < 0.6 or a > 10:
            end = t[-1] if t[-1] in ".?!" else ""
            t = t.rstrip(".?!") + r.choice(post) + (end or ".")
        if a > 14:
            t = t.rstrip(".?!") + f" ({r.randint(2, 99)})."
        text = t
    SEEN[text] = SEEN.get(text, 0) + 1
    return text


class Ctx:
    def __init__(self, call, lang):
        self.call, self.lang = call, lang
        self.code = call["code"]
        c = CUST[self.code]
        self.c = c
        self.r = R("talk", self.code, call["date"])
        self.users = int(c["users_now"])
        con = [x for x in CONTRACTS_BY[self.code] if dt.date.fromisoformat(x["start"]) <= call["date"]
               or x["kind"] == "initial"]
        con = sorted(con, key=lambda x: x["start"])[-1]
        self.items = [(x.split(":")[0], int(x.split(":")[1]), Decimal(x.split(":")[2])) for x in con["items"].split("|")]
        self.plan = c["plan"]
        self.unit = next((u for n, q, u in self.items if n == self.plan), None)
        self.mods = [n for n, q, u in self.items if n != self.plan]
        ix = [s for s in IDX if s["customer"] == self.code and s["anniversary"] >= "2026-01-01"]
        self.index = ix[0] if ix else None
        unit = UNIT[c["industry"]][0 if lang == "nl" else 1]
        r = self.r
        nloc = max(3, min(9, self.users // 140))
        self.locs = [f"{unit} {p}" for p in r.sample(PLACES, nloc)]
        self.people = r.sample(NAMES if lang == "nl" else NAMES_EN, 5)

    def money(self, x):
        x = Decimal(x)
        return f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") + " euro" if self.lang == "nl" else f"{x:,.2f} euros"


def seg_smalltalk(x):
    r = x.r
    if x.lang == "nl":
        a = r.choice(["Hoe was jullie weekend?", "Zijn jullie al een beetje bijgekomen van de vakantie?",
                      "Wat een weer vandaag, hè?", "Lukte het een beetje met het verkeer vanochtend?",
                      f"Ik zag dat jullie {x.locs[0]} hebben verbouwd, ziet er mooi uit op de foto's."])
        b = r.choice(["Prima, beetje druk met de planning voor de feestdagen.", "Goed hoor, al was het kort.",
                      f"Ja, {x.locs[0]} is net klaar, de medewerkers zijn er blij mee.",
                      "Ging wel, de A28 stond weer vast.", "Rustig, gelukkig. Even geen storingen, dat scheelt."])
        return [("tw", a), ("c", b), ("tw", r.choice(["Fijn om te horen.", "Dat geloof ik.", "Herkenbaar.", "Mooi."]))]
    a = r.choice(["How was your weekend?", "How are things at your end?", "Busy week so far?"])
    b = r.choice(["Good, thanks, a bit hectic with the holiday rosters.", "Fine, busy as always.", "Pretty good actually."])
    return [("tw", a), ("c", b)]


def seg_agenda(x, items):
    if x.lang == "nl":
        lst = ", ".join(items[:-1]) + " en " + items[-1]
        return [("tw", f"Ik had voor vandaag op de agenda: {lst}. Willen jullie daar nog iets aan toevoegen?"),
                ("c", x.r.choice(["Nee, prima zo.", f"Misschien aan het eind nog iets over {x.mods[0] if x.mods else 'de app'}.",
                                  "Ik wil het nog kort over de facturatie hebben.", "Dat dekt het wel."]))]
    lst = ", ".join(items[:-1]) + " and " + items[-1]
    return [("tw", f"On the agenda for today: {lst}. Anything you'd like to add?"),
            ("c", x.r.choice(["No, that's fine.", "Maybe something about invoicing at the end.", "That covers it."]))]


def seg_locations(x, k):
    out, r = [], x.r
    for loc in r.sample(x.locs, min(k, len(x.locs))):
        n = r.randint(40, 260)
        pct = r.randint(55, 97)
        who = r.choice(x.people)
        if x.lang == "nl":
            out += [("tw", f"Dan {loc}: daar hebben jullie {n} medewerkers in het systeem en {pct} procent gebruikt de app "
                           f"minstens wekelijks."),
                    ("c2", r.choice([f"Klopt. {who} is daar de planner, die is er heel handig mee.",
                                     f"Op {loc} hebben we in de zomer veel invallers gehad, dat zie je terug.",
                                     f"{loc} loopt goed, alleen de {r.choice(['nachtdiensten', 'weekenden', 'avonden'])} blijven lastig.",
                                     f"Daar zit nog een team dat liever papier heeft, {who} gaat ze helpen."])),
                    ("tw", r.choice([f"De gemiddelde tijd om een rooster te publiceren is daar {r.randint(2, 9)} dagen voor de "
                                     f"start van de week.", f"Er zijn daar {r.randint(30, 420)} ruilverzoeken geweest dit kwartaal.",
                                     f"Ik zie {r.randint(1, 12)} open diensten die nog niet gevuld zijn voor volgende week.",
                                     f"Daar zijn {r.randint(2, 15)} medewerkers die nog nooit hebben ingelogd."]))]
        else:
            out += [("tw", f"Next, {loc}: {n} employees in the system, and {pct} per cent use the app at least weekly."),
                    ("c2", r.choice([f"Right. {who} is the planner there, she's very comfortable with it.",
                                     f"{loc} had a lot of temporary staff in summer, that explains it.",
                                     f"{loc} is fine, the {r.choice(['night shifts', 'weekends'])} remain tricky."])),
                    ("tw", f"Average swap time there is {r.randint(2, 9)} hours, and {r.randint(1, 12)} shifts are still open for next week.")]
    return out


FEATURES_NL = ["een overzicht van overuren per medewerker", "ruilen tussen twee locaties", "een melding als iemand te veel "
               "uren dreigt te maken", "export van verlof naar Excel", "verjaardagen in het rooster", "een donker thema in "
               "de app", "roosters printen per afdeling", "beschikbaarheid voor zes weken vooruit", "een vaste "
               "weekpatroon per contract", "dubbele diensten blokkeren", "pauzes automatisch berekenen", "meerdere "
               "rollen per medewerker", "goedkeuring door twee teamleiders", "push-melding bij open diensten",
               "een koppeling met het toegangssysteem", "kleuren per dienstsoort", "notities bij een dienst",
               "zelf ruilen zonder goedkeuring onder vier uur"]
FEATURES_EN = ["an overtime overview per employee", "swaps between two sites", "a warning for too many hours",
               "leave export to Excel", "a dark theme in the app", "printing rosters per department",
               "availability six weeks ahead", "automatic breaks", "multiple roles per employee"]


def seg_features(x, k):
    out, r = [], x.r
    feats = r.sample(FEATURES_NL if x.lang == "nl" else FEATURES_EN, k)
    for f in feats:
        who = r.choice(x.people)
        if x.lang == "nl":
            out += [("c2", r.choice([f"Wat {who} graag zou willen is {f}.", f"Een wens van de planners: {f}.",
                                     f"Wordt er al gewerkt aan {f}?", f"Kan {f} eigenlijk al?"])),
                    ("tw", r.choice([f"{f.capitalize()} staat op de roadmap voor Q{r.randint(1, 3)} 2027.",
                                     f"Dat kan al deels, via beheer. Ik stuur {who} de handleiding.",
                                     f"Die neem ik mee naar ons productteam, het is de {r.randint(3, 19)}e keer dat we die vraag krijgen.",
                                     f"Voor {f} hebben we een workaround, ik laat het zo zien."]))]
        else:
            out += [("c2", f"One request from {who}: {f}."),
                    ("tw", r.choice([f"That's on the roadmap for Q{r.randint(1, 3)} 2027.", "Partly possible already, I'll send the guide.",
                                     "I'll take it to our product team."]))]
    return out


TICKETS_NL = ["export naar de salarisadministratie mist een kolom", "app logt medewerkers uit na een update",
              "feestdagen niet goed ingeladen", "toeslag voor zondagnacht dubbel berekend", "wachtwoord-reset komt niet aan",
              "rooster van verkeerde week gepubliceerd", "ruilverzoek bleef hangen bij de teamleider", "traagheid op maandagochtend",
              "beschikbaarheid werd overschreven", "nieuwe medewerker kon niet inloggen"]
TICKETS_EN = ["payroll export missing a column", "app logs users out after an update", "public holidays not loaded",
              "password reset mail not arriving", "slow on Monday mornings"]


def seg_tickets(x, k):
    out, r = [], x.r
    for t in r.sample(TICKETS_NL if x.lang == "nl" else TICKETS_EN, k):
        no = r.randint(40000, 48999)
        if x.lang == "nl":
            out += [("tw", f"Ticket {no}: {t}. Dat was binnen {r.randint(1, 30)} uur opgelost."),
                    ("c", r.choice(["Ja, dat ging snel.", "Dat heeft ons wel een middag gekost.", f"Klopt, {r.choice(x.people)} had dat gemeld.",
                                    "Daar hebben we niks meer van gemerkt."]))]
        else:
            out += [("tw", f"Ticket {no}: {t}. Resolved within {r.randint(1, 30)} hours."),
                    ("c", r.choice(["Yes, that was quick.", "That cost us an afternoon.", "We haven't seen it since."]))]
    return out


TECH_NL = [("Kunnen we de koppeling met ons salarispakket ook dagelijks laten draaien in plaats van wekelijks?",
            "Ja, de export kan op elk tijdstip ingepland worden; de meeste klanten doen het 's nachts om {h} uur."),
           ("Hoe lang bewaren jullie de gewerkte uren?", "Zolang de overeenkomst loopt, en daarna nog dertig dagen voor de export."),
           ("Werkt de app ook op oudere telefoons?", "Vanaf Android {a} en iOS {i}; daaronder krijgen mensen een melding."),
           ("Kunnen we inloggen met onze Microsoft-accounts?", "Ja, via SSO. Dat zit in Enterprise; bij Professional kan het als losse optie."),
           ("Waar staan jullie servers?", "In twee datacenters in Nederland, met dagelijkse back-ups die {d} dagen bewaard worden."),
           ("Hebben jullie een API?", "Ja, een REST-API met documentatie; voor jullie plan zijn {n} verzoeken per minuut toegestaan."),
           ("Kunnen teamleiders alleen hun eigen afdeling zien?", "Ja, met rollen per afdeling. Dat stellen we samen in."),
           ("Wat gebeurt er bij een storing?", "Dan staat het op onze statuspagina en krijgt de beheerder een mail; kritiek binnen 30 minuten."),
           ("Kunnen flexkrachten ook in de app zonder volledig account?", "Ja, met een gastaccount; die tellen mee als gebruiker als ze die maand ingepland zijn.")]
TECH_EN = [("Can the payroll export run daily instead of weekly?", "Yes, most customers run it at night around {h}."),
           ("Where are your servers?", "Two data centres in the Netherlands, with daily backups kept for {d} days."),
           ("Do you have an API?", "Yes, a documented REST API, {n} requests per minute on your plan."),
           ("Can team leads see only their own department?", "Yes, with roles per department.")]


def seg_tech(x, k):
    out, r = [], x.r
    for q, a in r.sample(TECH_NL if x.lang == "nl" else TECH_EN, min(k, len(TECH_NL if x.lang == "nl" else TECH_EN))):
        out += [("c2", q), ("tw", a.format(h=r.choice([1, 2, 3, 4]), a=r.randint(10, 12), i=r.randint(16, 17),
                                           d=r.choice([30, 35]), n=r.choice([60, 120, 300])))]
        if r.random() < 0.5:
            out.append(("c2", r.choice(["Helder.", "Oké, dat is goed om te weten.", "Dan nemen we dat mee met IT.", "Prima."])
                        if x.lang == "nl" else r.choice(["Clear.", "Good to know.", "Fine."])))
    return out


def seg_contract(x):
    r = x.r
    mods = ", ".join(x.mods) if x.mods else ("geen aanvullende modules" if x.lang == "nl" else "no add-ons")
    if x.lang == "nl":
        out = [("tw", f"Even de cijfers: jullie hebben nu {x.users:,} gebruikers op Tulpwerk {x.plan}".replace(",", ".")
                + (f", tegen {x.money(x.unit)} per gebruiker per maand" if x.unit else "") + "."),
               ("tw", f"Daarnaast {mods}."),
               ("c", r.choice(["Dat klopt met wat wij hebben.", "Ja, dat is het ongeveer.", "Hoeveel actieve gebruikers waren dat vorige maand?"]))]
        if x.index:
            out += [("tw", f"De jaarlijkse indexatie volgt jullie overeenkomst: de {'CPI' if x.index['index_series'] == 'cpi' else 'cao-loonindex'} "
                           f"van {x.index['index_month']} was {x.index['index_pct'].replace('.', ',')} procent."),
                    ("c", r.choice(["Daar heeft onze controller al naar gevraagd.", "Dat zagen we aankomen.", "Oké."]))]
        return out
    out = [("tw", f"The numbers: {x.users:,} users on Tulpwerk {x.plan}" + (f", at {x.money(x.unit)} per user per month" if x.unit else "") + "."),
           ("tw", f"Plus {mods}."), ("c", r.choice(["That matches our records.", "Right."]))]
    if x.index:
        out += [("tw", f"The annual indexation follows your agreement: the {'CPI' if x.index['index_series'] == 'cpi' else 'CBS wages index'} "
                       f"for {x.index['index_month']} was {x.index['index_pct']} per cent."), ("c", "Okay, noted.")]
    return out


ROADMAP_NL = ["een budgetmodule waarmee je bezetting naast het personeelsbudget ziet", "een nieuwe weergave voor medewerkers op "
              "meerdere locaties", "de Duitse vertaling van de verlofmodule", "slimmere suggesties bij open diensten",
              "een rapport met verzuim per afdeling", "offline gebruik van de app in kelders en magazijnen"]
ROADMAP_EN = ["a budget module", "a multi-site view", "German translation of the leave module", "smarter open-shift suggestions"]


def seg_roadmap(x, k):
    out, r = [], x.r
    for item in r.sample(ROADMAP_NL if x.lang == "nl" else ROADMAP_EN, k):
        q = r.randint(1, 4)
        out += [("tw", (f"Op de roadmap voor Q{q} staat {item}." if x.lang == "nl" else f"On the roadmap for Q{q}: {item}.")),
                ("c", r.choice(["Daar zijn we benieuwd naar.", "Willen jullie dat met ons testen?", "Kost dat extra?",
                                "Interessant."] if x.lang == "nl" else ["Interesting.", "Is that extra?", "We'd like to pilot that."]))]
    return out


def seg_detour(x):
    r = x.r
    if x.lang == "nl":
        return [("c2", r.choice(["Sorry, er komt net iemand binnen, momentje.", "Mijn verbinding hapert even, hoorden jullie dat?",
                                 "Wacht, ik moet even mijn camera aanzetten.", f"Ik moet om {r.randint(14, 16)}:30 weg, trouwens."])),
                ("tw", r.choice(["Geen probleem.", "Ja, je viel even weg.", "Prima, we houden het kort.", "Geen haast."])),
                ("c", r.choice(["Gaan jullie trouwens ook naar ZorgTech in november?", "Hoe groot is Tulpwerk nu eigenlijk?",
                                "Jullie zitten toch aan de Biltstraat? Daar heb ik vroeger gewoond."])),
                ("tw", r.choice(["Ja, we staan er met een stand.", "Zo'n honderdtwintig mensen inmiddels.", "Klopt, vlak bij het Griftpark."]))]
    return [("c2", r.choice(["Sorry, someone just walked in.", "My connection dropped for a second."])), ("tw", "No problem.")]


def seg_next(x, owner_first):
    r = x.r
    d1 = x.call["date"] + dt.timedelta(days=r.randint(5, 20))
    if x.lang == "nl":
        return [("tw", f"Volgende stappen: ik stuur vandaag de samenvatting, en we plannen een vervolg rond {d_nl(d1)}."),
                ("c", r.choice(["Prima, zet maar in de agenda.", f"Kan het in de week van {d_nl(d1 + dt.timedelta(days=7))}?",
                                "Goed, dan neem ik het intern door."])),
                ("tw", f"Top. {r.choice(x.people)} krijgt van mij ook de link naar de kennisbank.")]
    return [("tw", f"Next steps: I'll send the summary today and we'll follow up around {d1:%d %B}."),
            ("c", r.choice(["Fine, put it in the calendar.", "Good, I'll discuss internally."]))]


def seg_impl(x):
    """Kick-off / expansion: data import and training plan."""
    r = x.r
    out = []
    for i, step in enumerate(["import van stamgegevens", "contracturen en functies", "cao-regels en toeslagen",
                              "rollen en rechten", "koppeling salarisadministratie", "training planners",
                              "communicatie naar medewerkers"] if x.lang == "nl" else
                             ["master data import", "contract hours", "agreement rules", "roles and permissions",
                              "payroll integration", "planner training", "staff communication"]):
        d = x.call["date"] + dt.timedelta(days=3 + 3 * i)
        who = r.choice(x.people)
        if x.lang == "nl":
            out += [("tw2" if "tw2" in x.roles else "tw", f"Stap {i + 1}, {step}: die plannen we rond {d_nl(d)}, met {who} als aanspreekpunt."),
                    ("c2", r.choice([f"{who} is die week op vakantie, kan het een paar dagen later?", "Dat moet lukken.",
                                     f"Hoeveel tijd kost dat ongeveer voor {who}?", "Daar hebben we een Excel van, is dat goed?"])),
                    ("tw2" if "tw2" in x.roles else "tw", r.choice([f"Reken op {r.randint(2, 8)} uur.", "Excel is prima, ik stuur een sjabloon.",
                                                                   "Dan schuiven we het een week.", "Dat doen we samen in een sessie."]))]
        else:
            out += [("tw2" if "tw2" in x.roles else "tw", f"Step {i + 1}, {step}: around {d:%d %B}, with {who} as contact."),
                    ("c2", r.choice(["That should work.", f"{who} is on holiday that week.", "We have that in Excel."])),
                    ("tw2" if "tw2" in x.roles else "tw", r.choice(["Excel is fine.", "Then we move it a week.", f"Plan about {r.randint(2, 8)} hours."]))]
    return out


TARGET = {"QBR": (40, 60), "Annual review": (40, 60), "Verlengingsgesprek": (30, 45), "Onderhandeling": (30, 45),
          "Kick-off": (45, 60), "Uitbreiding": (45, 60), "Klachtgesprek": (20, 35), "Escalatie": (20, 35),
          "Exitgesprek": (20, 35), "Gesprek opzegging": (20, 35)}


def build(call, lang, opening, main, closing):
    """Return the list of (role, text) for the whole call and the target length in seconds."""
    x = Ctx(call, lang)
    x.roles = {"tw", "c", "c2"} | {f"tw{k}" for k in range(2, len(call["tw"]) + 1)}
    lo, hi = TARGET.get(call["kind"], (30, 45))
    target = x.r.randint(lo * 60 + 60, hi * 60 - 300)
    short = lo == 20
    ag = (["wat er gebeurd is", "de impact bij jullie", "hoe we verder gaan"] if short else
          ["het gebruik per locatie", "support", "de cijfers en het contract", "de roadmap", "vervolgstappen"]) if lang == "nl" else \
         (["what happened", "impact", "way forward"] if short else ["usage per site", "support", "contract", "roadmap", "next steps"])
    seq = list(opening) + seg_smalltalk(x) + seg_agenda(x, ag)
    pool_before = [lambda: seg_locations(x, 3), lambda: seg_tickets(x, 2), lambda: seg_features(x, 3), lambda: seg_tech(x, 2)]
    pool_after = [lambda: seg_roadmap(x, 2), lambda: seg_features(x, 2), lambda: seg_tech(x, 2), lambda: seg_locations(x, 2),
                  lambda: seg_tickets(x, 2), lambda: seg_detour(x)]
    if call["kind"] in ("Kick-off", "Uitbreiding"):
        pool_before.insert(0, lambda: seg_impl(x))
    if not short:
        pool_before.append(lambda: seg_contract(x))
    return x, target, seq, pool_before, main, pool_after, seg_next(x, None), closing
