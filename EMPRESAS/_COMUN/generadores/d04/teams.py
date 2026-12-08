"""Microsoft Teams: meeting transcripts (.vtt, as Teams exports them) and the minutes written afterwards (.docx).

Four kinds of meetings: fortnightly staffing (practice partners and engagement managers), the monthly billing review
(CFO, managing director, billing, management control), steering committees with clients, and one internal budget point.
Everything said comes from the ground truth (missions, invoices, Chorus statuses) or the engagement content."""
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal

from . import base as B
from .base import D
from .contenu import C as CONTENT

DOCS_ROWS = []

CLIENT_PEOPLE = {  # external attendees of steering committees
    "TRF-2604": [("Jean-Luc Faverjon", "Président"), ("Sylvain Rochas", "Directeur industriel")],
    "STR-2602P": [("Agnès Vautrin", "Directrice du patrimoine"), ("Rémi Fontanel", "Directeur général")],
    "STR-2605": [("Gilles Perraud", "Directeur"), ("Monique Jacquier", "Présidente")],
    "STR-2601P": [("Sylvie Brossard", "DGS"), ("Alain Marcoux", "Président de la communauté de communes")],
    "STR-2603": [("Bertrand Lacombe", "Directeur général délégué"), ("Pascale Velin-Coste", "Présidente")],
    "TRF-2605": [("Laurent Ferroux", "Directeur général"), ("Stéphanie Pirot", "Directrice supply chain")],
    "STR-2609": [("Philippe Garnier-Revol", "Directeur général"), ("Corinne Baud", "Directrice de la stratégie")],
    "TRF-2608": [("Damien Collomb", "Directeur général"), ("Julie Mercadier", "Directrice administrative et financière")],
}


from . import dialogue as DG
from .dialogue import P, lc, num, date_fr

FIRST_F = ["Isabelle", "Sandrine", "Véronique", "Delphine", "Laurence", "Céline", "Émilie", "Nathalie", "Stéphanie", "Aurélie",
           "Christelle", "Patricia", "Hélène", "Marine", "Audrey"]
FIRST_M = ["Nicolas", "Frédéric", "Christophe", "Sébastien", "Olivier", "Jérôme", "Pascal", "Arnaud", "Fabrice", "Ludovic",
           "Thierry", "Yannick", "Cédric", "Grégory", "Bruno"]
LAST = ["Girardot", "Bonnefoy", "Dupuy", "Chevallier", "Renard", "Perret", "Collet", "Brunet", "Morel", "Rolland", "Barbet",
        "Gauthier", "Fabry", "Michaud", "Ferrand", "Blanchard", "Lacour", "Charpin", "Poulain", "Vial", "Ducros", "Teyssier"]
ROLES = [("responsable qualité", "responsable qualité"), ("contrôleur de gestion", "contrôleuse de gestion"),
         ("directeur des ressources humaines", "directrice des ressources humaines"), ("responsable des opérations", "responsable des opérations"),
         ("chef de projet interne", "cheffe de projet interne"), ("directeur financier", "directrice financière"),
         ("responsable des achats", "responsable des achats"), ("cadre de santé", "cadre de santé"), ("responsable informatique", "responsable informatique"),
         ("directeur commercial", "directrice commerciale"), ("responsable logistique", "responsable logistique"), ("chargé de mission", "chargée de mission")]


def write_vtt(path, cues, seed, minutes):
    """Teams-style WebVTT. Speech at about 13.5 characters per second; the pauses (screen sharing, someone reading a
    slide, a question nobody answers right away) are spread so that the call lasts a duration within `minutes`."""
    rr = B.R("vtt", seed)
    durs = [max(1.6, len(t) / 13.5) for _, t in cues]
    speech = sum(durs)
    target = rr.uniform(*minutes) * 60
    gaps = [rr.choice([0.4, 0.7, 1.0, 1.6, 2.5, 4.0]) + (rr.uniform(15, 70) if rr.random() < 0.05 else 0) for _ in cues]
    k = max(0.2, (target - speech) / max(1.0, sum(gaps)))
    out, t = ["WEBVTT", ""], 0.0

    def ts(x):
        hh, rem = divmod(x, 3600)
        mi, sec = divmod(rem, 60)
        return f"{int(hh):02d}:{int(mi):02d}:{sec:06.3f}"
    for i, ((spk, txt), dur, gap) in enumerate(zip(cues, durs, gaps)):
        out += [f"{B.D.h(path, i, n=8)}-{B.D.h(path, i, 'x', n=4)}-{i}", f"{ts(t)} --> {ts(t + dur)}", f"<v {spk}>{txt}</v>", ""]
        t += dur + gap * k
    D.write_text(path, "\n".join(out))
    return t


def active_missions(d):
    return [m for m in B.MIS.values() if B.dd(m["start"]) <= d + dt.timedelta(days=14) and B.dd(m["work_end"]) >= d]


def eur0(x):
    return f"{B.D.num(Decimal(x), 0, ' ', ',')} euros"


SPOKEN = {"Rhone Solidaire Habitat": "Rhône Solidaire Habitat", "Saone-Lumiere": "Saône-Lumière", "Neolab": "Néolab",
          "Saint-Verand-les-Monts": "Saint-Vérand", "Alpes IF": "Alpes Ingénierie", "MPP Pilat": "MPP"}


def sp(c):
    return SPOKEN.get(c["short"], c["short"])


def fn_(name):
    return name.split(" ")[0] if not name.startswith("Dr ") else name.split(" ")[1]


# ------------------------------------------------------------------ common fragments
def opening(T, chair, people, kind, d):
    rr = T.rr
    T.say(chair, lambda r: P(r, ["Bonjour à tous", "Bonjour tout le monde", "Rebonjour", "Bonjour, bonjour", "Bon, bonjour à tous"])
          + P(r, [", je vois qu'on est presque au complet.", ", on attend encore une ou deux personnes.", ", merci d'être connectés.",
                  ", on va attendre une minute que les retardataires arrivent.", ", je lance l'enregistrement et la transcription si personne n'y voit d'objection."]))
    others = [x for x in people if x != chair]
    for p_ in rr.sample(others, min(len(others), rr.randint(2, 4))):
        T.ack(p_) if rr.random() < 0.5 else T.say(p_, lambda r: P(r, [f"Bonjour {fn_(chair)}", "Bonjour", "Salut", "Bonjour à tous"])
                                                 + P(r, [".", ", vous m'entendez bien ?", ", je suis dans un open space, je coupe mon micro entre deux.",
                                                         ", je suis en voiture pour le début, je passerai sur l'ordinateur dans dix minutes.",
                                                         ", j'ai un léger écho, dites-moi si c'est gênant."]))
    absent = rr.choice(others)
    T.say(chair, lambda r: P(r, [f"{fn_(absent)} nous rejoindra un peu plus tard", f"On commence sans {fn_(absent)}, qui finit un autre rendez-vous",
                                 f"{fn_(absent)} m'a prévenu d'un retard de quelques minutes"])
          + P(r, [", on peut démarrer.", ", je propose qu'on y aille.", ", allons-y.", " ; je partage l'ordre du jour."]))
    T.say(chair, lambda r: P(r, ["Vous voyez bien mon écran", "L'écran est partagé, c'est lisible de votre côté",
                                 "Je mets le support en plein écran", "Vous avez bien la page de garde du support"])
          + P(r, [" ?", ", ou je zoome un peu ?", " ? Dites-moi si ça rame.", ", sinon je vous l'envoie dans le chat ?"]))
    T.ack(rr.choice(people))
    return absent


def interruption(T, people, chair):
    rr = T.rr
    p_ = rr.choice(people)
    kinds = [
        lambda r: (p_, f"Pardon, {fn_(chair)}, tu as coupé à la fin, tu peux répéter la dernière phrase ?"),
        lambda r: (chair, f"{fn_(p_)}, on t'entend très mal, je crois que ta connexion décroche."),
        lambda r: (p_, P(r, ["Désolé, j'ai un appel urgent, je reviens dans deux minutes.", "Je dois prendre un appel de la direction, je reste connecté en écoute.",
                             "Excusez-moi, quelqu'un frappe à la porte, une seconde.", "Je vous perds par moments, je passe sur mon téléphone."])),
        lambda r: (p_, f"Je dois partir à {r.randint(10, 17)}h{r.choice(['00', '15', '30', '45'])}, je vous le dis tout de suite."),
        lambda r: (chair, P(r, ["Quelqu'un a un micro ouvert, on entend un clavier.", "Il y a de l'écho, quelqu'un peut couper son micro ?",
                                "On a un petit souci de partage, je relance.", "Teams vient de planter de mon côté, je reviens."])),
        lambda r: (p_, P(r, ["Je viens de vous mettre le lien dans le chat.", "J'ai posté le fichier dans le canal de l'équipe.",
                             "Le document est dans le dossier partagé, je mets le chemin dans la conversation."])),
    ]
    spk, txt = rr.choice(kinds)(rr)
    T.say(spk, txt + ("" if T.ok(txt) else ""))
    T.ack(chair if spk != chair else p_)


def closing(T, chair, people, nxt):
    rr = T.rr
    T.say(chair, lambda r: P(r, ["Je crois qu'on a fait le tour", "On arrive au bout de l'ordre du jour", "Il me semble qu'on a couvert l'essentiel",
                                 "On est un peu en retard sur l'horaire, je vais conclure", "Je regarde l'heure, on va s'arrêter là"])
          + P(r, [f" ; prochain rendez-vous le {nxt}.", f", on se retrouve le {nxt}.", f". Je vous propose de nous revoir le {nxt}.",
                  f", le prochain point est calé au {nxt}."]))
    q = rr.choice(people)
    T.say(q, lambda r: P(r, ["Juste une chose avant de partir", "Une dernière remarque", "Petite question rapide", "Un point très court"])
          + P(r, [f" : est-ce que tu peux renvoyer l'invitation pour le {nxt} ?", " : on aura le compte rendu quand ?",
                  " : je ne serai pas là la semaine prochaine, je préviens.", " : n'oubliez pas de mettre à jour le planning partagé."]))
    T.say(chair, lambda r: P(r, ["Oui, je m'en occupe", "Je fais ça dans la journée", "C'est prévu", "Bien noté"])
          + P(r, [", merci.", ". Merci à tous et bonne journée.", ", merci pour vos contributions.", ". Bonne fin de journée à tous."]))
    for p_ in rr.sample(people, min(3, len(people))):
        T.say(p_, P(rr, ["Merci, au revoir.", "Merci, bonne journée.", "Au revoir.", "Merci à toi.", "Bonne journée.", "Ciao.", "À plus."]))


# ------------------------------------------------------------------ steering committees
KPI_STR = ["part de marché régionale", "marge brute", "chiffre d'affaires export", "taux de croissance annuel", "nombre de références actives",
           "chiffre d'affaires par client", "taux de fidélisation", "rentabilité par gamme", "poids des trois premiers clients",
           "délai de retour sur investissement", "taux d'utilisation des capacités", "coût d'acquisition client", "valeur du carnet",
           "prix moyen de vente", "part des nouveaux produits"]
KPI_TRF = ["taux de service", "TRS moyen", "délai moyen de traitement", "taux d'annulation", "stock moyen en jours", "coût par commande",
           "taux d'absentéisme", "productivité par heure", "taux de reprise", "nombre d'incidents", "taux de respect du planning",
           "délai de traversée", "taux de remplissage", "coût logistique par colis", "taux de conformité"]
KPI_PUB = ["délai moyen de traitement des dossiers", "taux de satisfaction des usagers", "coût du service par habitant",
           "nombre d'agents par service", "taux de vacance", "délai de paiement des fournisseurs", "taux d'exécution budgétaire",
           "nombre de réclamations", "taux de rotation des agents", "temps d'attente moyen à l'accueil", "taux de dématérialisation"]
SITES = ["le site principal", "l'agence nord", "le siège", "l'équipe de nuit", "le deuxième site", "l'antenne sud", "l'équipe support",
         "le service central", "la plateforme", "l'atelier 2", "le pôle commercial"]


def kpis(m, rr):
    pub = B.CLI[m["client"]]["kind"] == "public"
    pool = KPI_PUB if pub else (KPI_STR if m["pole"] == "STR" else KPI_TRF)
    return rr.sample(pool, min(len(pool), rr.randint(8, 11)))


def client_staff(code, ext):
    rr = B.R("cstaff", code)
    out = list(ext)
    for i in range(3):
        fem = rr.random() < 0.5
        name = f"{rr.choice(FIRST_F if fem else FIRST_M)} {rr.choice(LAST)}"
        out.append((name, rr.choice(ROLES)[1 if fem else 0]))
    return out


def copil(r):
    code = r["mission"]
    m = B.MIS[code]
    c = B.CLI[m["client"]]
    k = CONTENT[code]
    d = B.dd(r["date"])
    org = r["organizer"]
    T = DG.Talk(r["id"])
    rr = T.rr
    ext = client_staff(code, CLIENT_PEOPLE.get(code, [(c["contact"], c["contact_role"])]))
    boss, bossr = ext[0]
    dv = [B.pname(a) for a in r["attendees"].split("|")]
    chair = B.pname(org)
    partner = B.pname(m["partner"]) if B.pname(m["partner"]) in dv else dv[1]
    cons = [x for x in dv if x not in (chair, partner)] or [chair]
    cl = [n_ for n_, _ in ext]
    people = dv + cl
    points, actions = [], []
    absent = opening(T, chair, people, "copil", d)
    # tour de table
    T.say(chair, lambda r_: P(r_, ["Comme il y a de nouveaux participants, je propose un rapide tour de table.",
                                   "On fait un tour de table express pour ceux qui ne se connaissent pas.",
                                   "Avant d'entrer dans le vif du sujet, un mot de présentation de chacun ?"]))
    for name, role in ext[1:]:
        T.say(name, lambda r_, name=name, role=role: f"{name}, {lc(role)}" + P(r_, [f" chez {sp(c)}.", ", je suis le sujet au quotidien.",
                                                                              f", je remplace un collègue pour ce comité.", ", j'ai participé aux ateliers de la phase précédente.",
                                                                              ", je suis surtout là pour les aspects chiffrés."]))
    pid_of = {B.pname(a): a for a in r["attendees"].split("|")}
    for name in cons:
        T.say(name, lambda r_, name=name: f"{name}, {lc(B.grade_label(pid_of[name]))}" + P(r_, [
            " sur la mission depuis le début.", ", je travaille sur les analyses chiffrées.", ", j'ai animé une partie des ateliers.",
            ", je m'occupe des entretiens et de la synthèse.", ", en appui sur la modélisation.", f", j'interviens surtout sur {r_.choice(SITES)}.",
            ", je suis arrivé sur la mission le mois dernier." if B.PEO[pid_of[name]]["sex"] == "M" else ", je suis arrivée sur la mission le mois dernier."]))
    T.say(boss, lambda r_: P(r_, ["Merci. Pour moi l'enjeu de ce comité", "Très bien. Ce que j'attends de cette séance",
                                  "Merci à vous. L'objectif pour nous aujourd'hui"])
          + P(r_, [" est de valider où on en est avant d'engager la suite.", ", c'est d'avoir une vision claire des arbitrages à faire.",
                   " : sortir avec des décisions, pas seulement des constats.", ", c'est de comprendre ce qui coince et pourquoi."]))
    # 1. objectives and planning
    T.say(chair, lambda r_: "Je rappelle rapidement les objectifs de la mission : " + "; ".join(lc(o) for o in k["obj"]) + ".")
    for o in k["obj"]:
        T.say(rr.choice(cons + [partner]), lambda r_, o=o: P(r_, ["Sur l'objectif « ", "Concernant « ", "Pour « "]) + lc(o) + P(r_, [
            " », on est conformes au cadrage.", " », on a un peu élargi le périmètre à votre demande.", " », c'est l'objet principal de la séance d'aujourd'hui.",
            " », on y reviendra dans la partie indicateurs.", " », les travaux sont bien engagés."]))
        if rr.random() < 0.4:
            T.ack(boss)
    span = (B.dd(m["end_ldm"]) - B.dd(m["start"])).days or 1
    T.say(chair, lambda r_: f"Côté calendrier, la mission a démarré le {date_fr(B.dd(m['start']))} et s'achève le {date_fr(B.dd(m['end_ldm']))} ; "
          f"nous sommes à environ {int(100 * (d - B.dd(m['start'])).days / span)} % de la durée prévue.")
    T.say(boss, lambda r_: P(r_, ["Et vous êtes dans les temps, globalement ?", "Ça tient toujours, la date de fin ?",
                                  "On n'a pas de glissement à craindre ?", "La fin d'année ne va pas tout décaler ?"]))
    T.say(chair, lambda r_: P(r_, ["Globalement oui, avec un point de vigilance", "Oui, à une semaine près", "Oui, si les données arrivent à temps",
                                   "Oui, sous réserve des disponibilités en décembre"]) + P(r_, [" sur la phase suivante.", " que je détaillerai tout à l'heure.",
                                                                                                 ", on en reparle dans les risques.", "."]))
    # 2. progress by phase and activity
    for j, (ph, acts) in enumerate(k["phases"]):
        frac = (d - B.dd(m["start"])).days / span
        st = "terminée" if frac > (j + 1) / len(k["phases"]) else ("en cours" if frac > j / len(k["phases"]) else "à venir")
        T.say(chair, lambda r_, ph=ph, st=st: P(r_, [f"Passons à la phase {j + 1}, {lc(ph)}, qui est {st}.", f"Phase {j + 1} maintenant : {lc(ph)}, statut {st}.",
                                                     f"On en vient à {lc(ph)} ; c'est la phase {j + 1}, aujourd'hui {st}."]))
        for a_ in acts:
            who = rr.choice(cons + [chair])
            n1 = rr.randint(3, 28)
            T.say(who, lambda r_, a_=a_, n1=n1: P(r_, ["Sur « ", "Concernant « ", "Pour ce qui est de « ", "Côté « ", "S'agissant de « "]) + lc(a_) + " »" + P(r_, [
                f", c'est bouclé depuis le {r_.randint(1, 28)} {B.MOIS[max(0, d.month - 2)]}.", f", on a réalisé {n1} des {n1 + r_.randint(0, 6)} étapes prévues.",
                f", on est à {r_.randint(40, 100)} % d'avancement.", f", il nous reste {r_.randint(1, 6)} rendez-vous à caler.",
                f", on a pris {r_.randint(1, 2)} semaine de retard à cause des congés.", f", c'est validé par {fn_(r_.choice(cl))}.",
                f", on a impliqué {n1} personnes de vos équipes.", f", les résultats sont en annexe {r_.randint(1, 9)} du support."]))
            q = rr.random()
            if q < 0.45:
                asker = rr.choice(cl)
                T.say(asker, lambda r_, a_=a_: P(r_, ["Est-ce que ", "Je voudrais savoir si ", "Une question : est-ce que ", "Juste pour être sûr, "])
                      + P(r_, [f"« {lc(a_)} » couvre aussi {r_.choice(SITES)} ?", f"vous avez pu voir {r_.choice(SITES)} dans ce cadre ?",
                               f"les remarques de {r_.choice(SITES)} ont été intégrées ?", f"on aura le détail par {r_.choice(['site', 'service', 'équipe', 'famille de produits'])} ?",
                               "les chiffres sont ceux de l'année dernière ou ceux de cette année ?"]))
                T.say(who, lambda r_: P(r_, ["Oui", "En partie", "Pas encore", "Oui, tout à fait", "Pour l'instant non"])
                      + P(r_, [f", on l'a traité la semaine du {r_.randint(1, 28)}.", ", c'est dans la version que vous recevrez demain.",
                               f", il nous manque les données de {r_.choice(SITES)}.", ", on a pris les douze derniers mois glissants.",
                               f", je vous propose d'en parler avec {fn_(r_.choice(cl))} en bilatéral.", ", c'est prévu dans la phase suivante."]))
                if rr.random() < 0.5:
                    T.ack(asker)
            elif q < 0.6:
                T.ack(rr.choice(cl))
            if rr.random() < 0.06:
                interruption(T, people, chair)
    # 3. indicators
    T.say(chair, lambda r_: P(r_, ["Je vous propose de passer aux indicateurs.", "Deuxième partie : les indicateurs clés.",
                                   "On passe maintenant au tableau des indicateurs, page suivante."]))
    for kp in kpis(m, rr):
        v0 = rr.uniform(10, 95)
        v1 = v0 * rr.uniform(0.82, 1.12)
        unit = rr.choice(["%", "points", "jours", "heures", "euros"])
        pres = rr.choice(cons + [chair])
        T.say(pres, lambda r_, kp=kp, v0=v0, v1=v1, unit=unit: P(r_, ["Le ", "Sur le ", "Pour le ", "Concernant le "]) + kp + P(r_, [
            f", on part de {B.D.num(v0, 1, ' ', ',')} {unit} et la cible est à {B.D.num(v1, 1, ' ', ',')} {unit}.",
            f" : {B.D.num(v0, 1, ' ', ',')} {unit} aujourd'hui, contre {B.D.num(v1, 1, ' ', ',')} {unit} chez les comparables.",
            f", la moyenne sur douze mois est de {B.D.num(v0, 1, ' ', ',')} {unit}, avec un pic à {B.D.num(v1, 1, ' ', ',')} {unit}.",
            f" se dégrade : {B.D.num(v1, 1, ' ', ',')} {unit} il y a un an, {B.D.num(v0, 1, ' ', ',')} {unit} maintenant."]))
        for _ in range(rr.randint(1, 4)):
            who = rr.choice(cl)
            T.say(who, lambda r_, kp=kp: P(r_, ["Ça me surprend un peu", "Ça correspond à ce qu'on ressent", "Je ne suis pas sûr de la méthode de calcul",
                                                "Il faudrait le croiser avec nos propres chiffres", "On a toujours eu du mal à mesurer ça",
                                                "C'est le chiffre que le conseil va regarder en premier"])
                  + P(r_, [f" pour le {kp}.", f", surtout sur {r_.choice(SITES)}.", ", honnêtement.", f" ; {fn_(r_.choice(cl))}, tu confirmes ?",
                           f", parce que l'an dernier on avait autre chose.", f" — on avait {r_.randint(2, 40)} % d'écart sur notre propre tableau."]))
            resp = rr.choice([pres, chair, partner])
            T.say(resp, lambda r_, kp=kp: P(r_, ["C'est une bonne remarque", "Je comprends", "Effectivement", "On a eu la même interrogation"])
                  + P(r_, [f" ; on a calculé le {kp} à partir de l'extraction de {r_.choice(['septembre', 'octobre', 'novembre', 'juin', 'juillet'])}.",
                           f", on peut refaire le calcul avec votre définition d'ici le {r_.randint(1, 28)}.",
                           ", l'écart vient surtout du périmètre retenu.", f", la méthode est détaillée en annexe {r_.randint(2, 12)}.",
                           f", on en reparle avec {fn_(r_.choice(cl))} pour caler la définition."]))
            if rr.random() < 0.3:
                T.ack(who)
        if rr.random() < 0.08:
            interruption(T, people, chair)
    # 4. findings
    T.say(partner, lambda r_: P(r_, ["Si vous le permettez, je reprends la main pour les constats.", "Je vais présenter les principaux constats.",
                                     "Venons-en aux constats, c'est le cœur de la séance."]))
    for i, cst in enumerate(k.get("constats", [])):
        pres = rr.choice([partner, chair] + cons)
        T.say(pres, lambda r_, cst=cst, i=i: P(r_, ["Premier constat" if i == 0 else f"Constat numéro {i + 1}", "Le point suivant", "Autre constat important"])
              + " : " + lc(cst) + ".")
        for _ in range(rr.randint(4, 9)):
            who = rr.choice(cl + cons)
            if who in cl:
                T.say(who, lambda r_, cst=cst: P(r_, ["Ce qui m'interroge", "Ce que je ne comprends pas", "Ce qu'il faudrait préciser",
                                                      "Pour être franc, ce qui me gêne", "Ce que nos équipes vont demander"])
                      + P(r_, [", c'est la part de responsabilité de chaque service.", ", c'est si ça vaut pour toute l'année.",
                               f", c'est l'impact sur {r_.choice(SITES)}.", ", c'est ce qu'on aurait pu faire autrement.",
                               ", c'est le lien avec le budget de l'an prochain.", f", c'est la source : vous l'avez eue par {fn_(r_.choice(cl))} ?"]))
            else:
                T.say(who, lambda r_: P(r_, ["Pour compléter", "Si je peux ajouter un élément", "Juste une précision", "Sur ce point"])
                      + P(r_, [f", on a croisé trois sources, dont les entretiens de {r_.choice(SITES)}.", f", l'écart est de {r_.randint(5, 35)} % entre les deux années.",
                               f", on retrouve le même phénomène dans {r_.randint(2, 7)} des {r_.randint(8, 14)} entretiens.",
                               ", ce n'est pas propre à votre organisation, on le voit souvent dans le secteur.",
                               f", le chiffre exact figure dans le tableau de la page {r_.randint(8, 40)}."]))
            if rr.random() < 0.35:
                T.ack(rr.choice(people))
        points.append(cst)
        if rr.random() < 0.15:
            interruption(T, people, chair)
    # 5. recommendations
    for i, rec in enumerate(k.get("reco", [])):
        T.say(partner, lambda r_, rec=rec: P(r_, ["Nous recommandons de ", "Notre recommandation est de ", "La piste que nous proposons : "])
              + lc(rec) + P(r_, [".", f", avec un démarrage possible en {r_.choice(['janvier', 'février', 'mars'])}.", ", à condition de nommer un porteur."]))
        for _ in range(rr.randint(3, 7)):
            who = rr.choice(cl)
            T.say(who, lambda r_: P(r_, ["Combien ça coûte", "Qui le porte chez nous", "Est-ce que c'est réaliste avec nos effectifs",
                                         "Qu'est-ce qu'on gagne concrètement", "Est-ce que d'autres l'ont fait", "Ça demande un investissement informatique"])
                  + P(r_, [" ?", ", d'après vous ?", f", par exemple sur {r_.choice(SITES)} ?", " à court terme ?"]))
            T.say(rr.choice([partner, chair] + cons), lambda r_: P(r_, ["En ordre de grandeur,", "D'après notre estimation,", "D'après nos retours d'expérience,",
                                                                         "Si on se base sur des cas comparables,", "Sans trop m'avancer,"])
                  + P(r_, [f" il faut compter {r_.randint(2, 18)} mois de mise en œuvre.", f" c'est {r_.randint(1, 4)} personnes à temps partiel pendant {r_.randint(6, 18)} mois.",
                           f" on vise un gain de {r_.randint(3, 15)} % sur {r_.choice(SITES)}.", f" {r_.randint(2, 5)} organisations comparables l'ont fait en moins d'un an.",
                           f" il faut compter entre {r_.randint(40, 90)} et {r_.randint(100, 250)} milliers d'euros.",
                           f" le retour sur investissement est de {r_.randint(12, 40)} mois."]))
            if rr.random() < 0.3:
                T.ack(who)
    # 6. risks
    T.say(chair, lambda r_: P(r_, ["Quelques mots sur les risques.", "Passons aux risques et points d'attention.", "Dernière partie technique : les risques."]))
    RISKS = ["la disponibilité des équipes en fin d'année", "la qualité des données transmises", "la résistance au changement de certains managers",
             "le calendrier budgétaire", "la dépendance à un prestataire informatique", "la charge des référents internes",
             "la communication auprès des équipes", "les élections professionnelles", "le départ d'un référent clé", "l'arbitrage budgétaire du conseil"]
    for rk in rr.sample(RISKS, rr.randint(5, 7)):
        T.say(rr.choice([chair] + cons), lambda r_, rk=rk: P(r_, ["Le premier risque, c'est ", "On voit aussi ", "Autre point d'attention : ", "Il y a enfin "])
              + rk + P(r_, [f", probabilité {r_.choice(['moyenne', 'forte', 'faible'])}.", "; on propose une parade dans le support.",
                            f", à surveiller d'ici le {r_.randint(1, 28)} {B.MOIS[min(11, d.month)]}.", ", qui pourrait décaler la phase suivante."]))
        for _ in range(rr.randint(1, 4)):
            who = rr.choice(cl)
            T.say(who, lambda r_, rk=rk: P(r_, ["De notre côté", "Pour nous", "Chez nous", "En interne"])
                  + P(r_, [", ce risque est bien identifié.", f", on peut libérer quelqu'un à mi-temps à partir du {r_.randint(1, 28)}.",
                           f", je vais en parler à {fn_(r_.choice(cl))}.", ", c'est le point qui m'inquiète le plus.", ", je ne crois pas que ce soit un vrai risque.",
                           f", on l'a déjà vécu sur {r_.choice(SITES)}.", f", on a {r_.randint(2, 6)} personnes qui partent à la retraite l'an prochain."]))
            T.ack(rr.choice([chair, partner]))
    # 7. decisions
    T.say(chair, lambda r_: P(r_, ["Il nous faut maintenant quelques décisions.", "Venons-en aux décisions attendues.", "J'ai listé les décisions à prendre aujourd'hui."]))
    DECS = ["valider les conclusions de l'étape", "arbitrer entre les deux scénarios présentés", "désigner un référent par site",
            "décaler l'atelier de restitution", "élargir le panel des personnes interrogées", "lancer les chantiers prioritaires",
            "présenter les travaux au conseil", "fixer le calendrier de la phase suivante"]
    open_dec = rr.randint(0, 4)
    for i, dc in enumerate(rr.sample(DECS, 5)):
        T.say(chair, lambda r_, dc=dc: P(r_, ["Décision ", "Point ", "Sujet "]) + f"{i + 1} : " + dc + P(r_, [" ?", ", êtes-vous d'accord ?", ", qu'en pensez-vous ?"]))
        for _ in range(rr.randint(2, 5)):
            T.say(rr.choice(cl), lambda r_: P(r_, ["Je suis plutôt favorable", "Je préfère attendre", "Il faut en parler en comité de direction",
                                                    "Pour moi c'est oui", "Je n'ai pas tous les éléments", "Ça me paraît logique"])
                  + P(r_, [".", ", mais avec un calendrier plus souple.", f", sous réserve de l'avis de {fn_(r_.choice(cl))}.", " vu ce qu'on a entendu.",
                           f" avant le {r_.randint(1, 28)}."]))
        if i == open_dec:
            T.say(boss, lambda r_: P(r_, ["On ne tranche pas aujourd'hui, je veux en parler", "Je laisse ce point ouvert, il faut que j'en discute",
                                          "Je préfère réserver ma réponse, je dois consulter"]) + P(r_, [" avec la présidence.", " avec le comité de direction.",
                                                                                                         " avec nos administrateurs.", " avec le directeur financier."]))
            points.append(f"Décision reportée : {dc}")
            actions.append((f"Trancher : {dc}", boss, B.fd(d + dt.timedelta(days=14))))
        else:
            T.say(boss, lambda r_: P(r_, ["On valide", "C'est acté", "Ok pour moi, on y va", "Validé"]) + P(r_, [".", ", merci.", " avec les remarques qu'on a faites."]))
            points.append(f"Décision : {dc}")
    # 8. next steps
    T.say(chair, lambda r_: P(r_, ["Pour la suite, voici le planning.", "Prochaines étapes, rapidement.", "Je termine par la suite des travaux."]))
    for ph, acts in k["phases"][1:]:
        for a_ in acts:
            dt_ = d + dt.timedelta(days=rr.randint(5, 50))
            T.say(rr.choice([chair] + cons), lambda r_, a_=a_, dt_=dt_: P(r_, ["On prévoit ", "On lance ", "On programme "]) + lc(a_)
                  + f" pour la semaine du {date_fr(dt_ - dt.timedelta(days=dt_.weekday()))}" + P(r_, [".", ", avec vos équipes.", ", sous réserve de vos disponibilités."]))
            if rr.random() < 0.4:
                T.say(rr.choice(cl), lambda r_: P(r_, ["Attention, cette semaine-là", "Cette date-là", "Ce créneau"])
                      + P(r_, [" on a l'inventaire.", " tombe pendant les vacances scolaires.", " on a notre conseil d'administration.", " ça me va."]))
    actions.append(("Envoyer le compte rendu et le support", chair, B.fd(d + dt.timedelta(days=3))))
    actions.append(("Transmettre les données complémentaires", boss, B.fd(d + dt.timedelta(days=10))))
    # Q&A rounds until the meeting reaches a realistic size
    target = rr.randint(560, 820)
    rounds = 0
    while len(T.cues) < target and rounds < 400:
        rounds += 1
        topic = rr.choice(k["enjeux"] + k["obj"] + [a_ for _, aa in k["phases"] for a_ in aa])
        asker = rr.choice(cl)
        T.say(asker, lambda r_, topic=topic: P(r_, ["Je reviens sur « ", "J'ai une question sur « ", "Pour revenir à « ", "Encore un mot sur « "]) + lc(topic) + " »"
              + P(r_, [" : comment vous l'articulez avec nos projets en cours ?", " : quelle est la prochaine étape concrète ?",
                       f" : est-ce que {r_.choice(SITES)} sera associé ?", " : qui pilote de notre côté ?", " : on a des éléments chiffrés ?",
                       f" : on peut en reparler le {r_.randint(1, 28)} ?"]))
        for _ in range(rr.randint(1, 3)):
            T.say(rr.choice([chair, partner] + cons), lambda r_: P(r_, ["Bonne question", "Oui", "C'est prévu", "On l'a noté", "Très juste", "Alors",
                                                                         "Je vais être honnête", "C'est un vrai sujet"])
                  + P(r_, [f" ; on vous fait une note d'une page d'ici le {r_.randint(1, 28)} {r_.choice(['décembre', 'janvier', 'novembre'])}.",
                           f", {fn_(r_.choice(cons))} s'en occupe avec {fn_(r_.choice(cl))}.", f", ça passe par {r_.choice(SITES)} en premier, puis par {r_.choice(SITES)}.",
                           f", c'est l'objet de l'atelier du {r_.randint(1, 28)}.", f", on en a parlé avec {fn_(r_.choice(cl))} {r_.choice(['mardi', 'jeudi', 'la semaine dernière', 'hier'])}.",
                           f", il y a {r_.randint(2, 9)} actions identifiées, dont {r_.randint(1, 2)} prioritaires.", ", je vous propose de le traiter hors séance.",
                           f" : on a {r_.randint(2, 12)} retours écrits sur ce point.", f", ça représente {r_.randint(3, 40)} jours de travail côté équipes."]))
            if rr.random() < 0.5:
                T.ack(asker)
        if rr.random() < 0.05:
            interruption(T, people, chair)
    nxt = date_fr(d + dt.timedelta(days=rr.randint(28, 45)))
    closing(T, chair, people, nxt)
    return T.cues, points, actions, (62, 88)


# ------------------------------------------------------------------ monthly billing review
def facturation(r):
    d = B.dd(r["date"])
    T = DG.Talk(r["id"])
    rr = T.rr
    chair = B.pname("dv07")
    lae, kar, marc = B.pname("dv57"), B.pname("dv58"), B.pname("dv02")
    people = [B.pname(a) for a in r["attendees"].split("|")]
    opening(T, chair, people, "facturation", d)
    prev = (d.replace(day=1) - dt.timedelta(days=1))
    mo = B.MOIS[prev.month - 1]
    T.say(chair, f"Revue de facturation {'d' + chr(39) if mo[0] in 'aeiou' else 'de '}{mo}. On fait comme d'habitude : mission par mission, puis les retards et Chorus.")
    issued = [i for i in B.INV if d - dt.timedelta(days=35) < B.dd(i["date"]) <= d and i["doc"] == "facture"]
    tot = sum(Decimal(i["ht"]) for i in issued)
    T.say(lae, f"Depuis la dernière revue, {len(issued)} factures pour {eur0(tot)} hors taxes.")
    points = [f"{len(issued)} factures émises depuis la dernière revue, {B.eur(tot, 0)} HT"]
    actions = []
    for m in sorted(active_missions(prev), key=lambda m: m["code"]):
        c = B.CLI[m["client"]]
        invs = [i for i in issued if i["mission"] == m["code"]]
        hrs = sum(Decimal(t["hours"]) for t in B.TE if t["project"] == m["code"] and t["date"][:7] == prev.strftime("%Y-%m"))
        T.say(chair, lambda r_: P(r_, [f"{sp(c)}, {m['harvest_name']}.", f"On passe à {sp(c)}.", f"Suivant : {sp(c)}, code {m['code']}.",
                                       f"{m['code']}, {sp(c)} ?"]))
        if invs:
            for i in invs:
                kind = {"regie": "la régie", "acompte": "l'acompte", "jalon": "l'échéance", "solde": "le solde"}.get(i["kind"], "la facture")
                T.say(lae, f"{kind[0].upper() + kind[1:]}, facture {i['number'][-4:]}, {eur0(i['ht'])} hors taxes"
                      + (", déposée dans Chorus." if i["chorus"] == "true" else ", partie par mail le " + date_fr(B.dd(i["date"])) + "."))
        else:
            T.say(lae, lambda r_: P(r_, ["Rien de facturé ce mois-ci", "Pas de facture sur la période", "Aucune facture ce mois"])
                  + P(r_, [f", c'est un forfait, prochaine échéance selon la LDM.", ", on attend le prochain jalon.", ", c'est normal vu l'échéancier."]))
        T.say(kar, lambda r_: f"Côté Harvest, {B.D.num(hrs / 8, 1, ' ', ',')} jours saisis sur {mo}" + P(r_, [
            ", cohérent avec le prévisionnel.", ", un peu au-dessus du plan de charge.", ", en ligne avec ce que le directeur de mission annonçait.",
            ", à vérifier avec l'équipe.", "."]))
        QA = [("Le client a validé le relevé de temps ?", ["Oui, validé par mail le {n}.", "Pas encore, je relance le directeur de mission.",
                                                          "Oui, sans remarque, le {n}."]),
              ("Les frais sont bien joints ?", ["Oui, le détail Harvest est en annexe.", "Il n'y en avait pas ce mois-ci.",
                                                "Oui, {k} justificatifs."]),

              ("Il y a eu des remarques du client ?", ["Aucune.", "Une question sur un intervenant, réglée par téléphone le {n}.",
                                                       "Une demande de détail par phase, je l'ai envoyée."]),
              ("Les heures sont toutes saisies ?", ["Oui, le directeur de mission a validé les feuilles de temps.",
                                                    "Il en manquait {k}, complétées depuis.", "À vérifier avec l'équipe, Karim regarde."]),
              ("Le prochain jalon est prévu quand ?", ["Selon la LDM, à la remise du prochain livrable.", "Le {n} du mois prochain, normalement.",
                                                      "Pas avant la fin de l'année."])]
        older = [i for i in B.INV if i["mission"] == m["code"] and i["doc"] == "facture" and B.dd(i["date"]) <= d - dt.timedelta(days=35)
                 and i["status"] != "Annulée (avoir)"]
        if older:
            o = max(older, key=lambda i: i["date"])
            pdt = B.dd(o["paid_date"]) if o["paid_date"] else None
            T.say(rr.choice([chair, marc]), f"Et la facture précédente, la {o['number'][-4:]}, elle est payée ?")
            if pdt and pdt <= d:
                T.say(lae, f"Oui, encaissée le {date_fr(pdt)}.")
            elif B.dd(o["due"]) >= d:
                T.say(lae, f"Pas encore, elle n'est échue que le {date_fr(B.dd(o['due']))}.")
            else:
                T.say(lae, f"Non, elle était due le {date_fr(B.dd(o['due']))}, je relance.")
        for q_, ans in rr.sample(QA, rr.randint(2, 4)):
            T.say(rr.choice([chair, marc, kar]), lambda r_, q_=q_: (lambda lead: lead + (lc(q_) if lead else q_))(P(r_, ["", f"Pour {sp(c)}, ", "Et ", "Question : "])))
            T.say(rr.choice([lae, kar]), lambda r_, ans=ans: P(r_, ans).format(n=f"{r_.randint(1, 28)} {B.MOIS[(d.month - 2) % 12]}", k=r_.randint(2, 9)))
        if rr.random() < 0.06:
            interruption(T, people, chair)
    late = [i for i in B.INV if i["doc"] == "facture" and B.dd(i["due"]) < d and (not i["paid_date"] or B.dd(i["paid_date"]) > d)
            and i["status"] != "Annulée (avoir)" and B.dd(i["date"]) <= d]
    T.say(chair, "Les retards de paiement maintenant.")
    for i in late:
        c = B.CLI[i["client"]]
        T.say(lae, f"{sp(c)}, facture {i['number'][-4:]}, {eur0(i['ttc'])} TTC, échue depuis le {date_fr(B.dd(i['due']))}.")
        T.say(rr.choice([chair, marc]), lambda r_: P(r_, ["On a relancé", "Qui a le contact", "Il faut appeler", "On envoie une deuxième relance"])
              + P(r_, [" ?", f" chez {sp(c)} ?", " cette semaine.", ", et en copie le directeur de mission."]))
        T.say(lae, lambda r_: P(r_, ["Oui, relance faite", "Je m'en occupe", "Relance par mail envoyée", "Je l'ai eu au téléphone"])
              + P(r_, [f" le {r_.randint(1, 28)}.", ", promesse de paiement sous huit jours.", ", pas de réponse pour l'instant.", "."]))
    if late:
        points.append("Factures échues non payées : " + ", ".join(sorted({B.CLI[i["client"]]["short"] for i in late})))
        actions.append(("Relancer les factures échues (deuxième relance)", lae, B.fd(d + dt.timedelta(days=5))))
    chorus = [c_ for c_ in B.CHD if B.dd(c_["deposit"]) <= d]
    if chorus:
        T.say(chair, "Et Chorus ?")
        for c_ in chorus:
            st = [x for x in B.CHS if x["chorus_id"] == c_["chorus_id"] and B.dd(x["date"]) <= d]
            if st and st[-1]["status"] not in ("Mise en paiement", "Rejetée"):
                T.say(lae, f"{sp(B.CLI[c_['client']])}, facture {c_['invoice'][-4:]} : « {st[-1]['status'].lower()} » depuis le {date_fr(B.dd(st[-1]['date']))}.")
                if rr.random() < 0.5:
                    T.ack(chair)
    vat = [v for v in B.rows_cache("tva.csv") if v["period"] == prev.strftime("%Y-%m")]
    if vat:
        T.say(chair, f"Pour info, la TVA de {mo} : {eur0(vat[0]['due'])} à payer.")
    extra = {
        "TEAMS-02": [("dv02", "Saône-Lumière, la facture de mai n'est toujours pas payée ?"),
                     ("dv57", "Non, ils disent qu'elle est en validation chez leur directrice financière."),
                     ("dv02", "J'en parle à Valérie Desgranges jeudi.")],
        "TEAMS-04": [("dv57", "Chorus : la facture de juin du CHI des Monts d'Or a été rejetée, il manquait le numéro d'engagement. "
                              "J'ai fait l'avoir et redéposé avec le bon de commande BC-2026-0412."),
                     ("dv07", "Il faut absolument reporter le numéro de bon de commande, c'est écrit dans la fiche client.")],
        "TEAMS-09": [("dv58", "Ferroux, la facture d'août est partie avec le détail des temps; ils n'ont pas fait de remarque.")],
        "TEAMS-13": [("dv57", "Confluent a payé l'acompte en juin; j'attends le solde."),
                     ("dv58", "Velcor, le plan stratégique est soldé, le dernier jalon est parti le 30 septembre.")],
        "TEAMS-18": [("dv07", "Le SMEGG : la facture de solde est déposée depuis le 1er octobre et toujours pas mandatée. On est à plus de trente jours."),
                     ("dv57", "Le service fait n'est pas validé, la directrice m'a dit qu'elle attendait le passage en bureau syndical."),
                     ("dv02", "On relance par écrit. Et les temps non facturés, Karim ?"),
                     ("dv58", "J'ai sorti la liste de Harvest; l'essentiel, c'est octobre en régie qui est parti le 4 et les forfaits en cours. "
                              "Je regarde le détail par client pour la prochaine revue.")],
    }
    for who, txt in extra.get(r["id"], []):
        T.say(B.pname(who), txt)
        points.append(txt)
    goal = rr.randint(300, 380)
    while len(T.cues) < goal:
        who = rr.choice(people)
        T.say(who, lambda r_: P(r_, ["Sur la trésorerie", "Pour la clôture avec le cabinet Ravier", "Côté notes de frais", "Sur les relances automatiques",
                                     "Pour le prévisionnel de décembre", "Concernant les justificatifs manquants dans Pennylane"])
              + P(r_, [f", il reste {r_.randint(3, 40)} éléments à traiter.", f", on fait un point le {r_.randint(1, 28)}.", ", rien de particulier.",
                       f", {fn_(r_.choice(people))} me transmet la liste.", ", je vous envoie le détail par mail.", ", c'est en cours."]))
        if rr.random() < 0.5:
            T.ack(rr.choice(people))
    closing(T, chair, people, date_fr(d + dt.timedelta(days=rr.randint(28, 33))))
    return T.cues, points, actions, (31, 44)


# ------------------------------------------------------------------ staffing
def staffing(r):
    d = B.dd(r["date"])
    T = DG.Talk(r["id"])
    rr = T.rr
    org = r["organizer"]
    chair = B.pname(org)
    people = [B.pname(a) for a in r["attendees"].split("|")]
    opening(T, chair, people, "staffing", d)
    points, actions = [], []
    ms = active_missions(d)
    nxt = [d + dt.timedelta(days=i) for i in range(1, 15)]
    nxt_s = {x.isoformat() for x in nxt}
    load = defaultdict(lambda: defaultdict(Decimal))
    for t in B.TE:
        if t["date"] in nxt_s:
            load[t["person"]][t["project"]] += Decimal(t["hours"]) / 8
    for pole, part in (("STR", "dv03"), ("TRF", "dv05")):
        pm = [m for m in ms if m["pole"] == pole]
        T.say(B.pname(part), f"Côté {'stratégie' if pole == 'STR' else 'transformation'}, {len(pm)} missions actives ou qui démarrent dans les quinze jours.")
        for m in pm:
            c = B.CLI[m["client"]]
            dm = B.pname(m["dm"])
            T.say(B.pname(part), lambda r_: P(r_, [f"{sp(c)} ?", f"{dm}, {sp(c)} ?", f"On passe à {sp(c)}.", f"{m['code']}, {sp(c)}."]))
            T.say(dm, lambda r_: P(r_, [f"Sur {sp(c)}", f"{sp(c)}", "De mon côté"])
                  + P(r_, [", ça avance bien.", ", on est dans les temps.", ", c'est un peu tendu avec le client.", ", on entre dans la phase la plus chargée.",
                           ", on termine les entretiens cette semaine.", ", le client a ajouté des demandes."]))
            for pid in [p for p in m["team"].split("|") if p not in ("dv01", "dv02", "dv03", "dv05", m["dm"])]:
                days = load[pid].get(m["code"], Decimal(0))
                if not days and rr.random() < 0.6:
                    continue
                T.say(dm, lambda r_, pid=pid, days=days: P(r_, [f"{fn_(B.pname(pid))} : {B.D.num(days, 1, ' ', ',')} jours prévus sur les deux prochaines semaines.",
                                                                 f"J'ai {fn_(B.pname(pid))} à {B.D.num(days, 1, ' ', ',')} jours d'ici la fin de la quinzaine.",
                                                                 f"Pour {fn_(B.pname(pid))}, le plan de charge dit {B.D.num(days, 1, ' ', ',')} jours.",
                                                                 f"{fn_(B.pname(pid))} est planifié{'e' if B.PEO[pid]['sex'] == 'F' else ''} à {B.D.num(days, 1, ' ', ',')} jours sur les deux semaines.",
                                                                 f"{B.D.num(days, 1, ' ', ',')} jours pour {fn_(B.pname(pid))} sur la période."]))
                if rr.random() < 0.5:
                    T.say(B.pname(part), lambda r_: P(r_, ["Ça suffit", "Tu en auras besoin de plus", "On peut le réduire", "Ça me paraît juste"])
                          + P(r_, [" ?", f" vu la charge de {sp(c)} ?", " ou tu veux un renfort ?", ", non ?"]))
                    T.say(dm, lambda r_: P(r_, ["Ça suffit", "Il m'en faudrait un peu plus", "Ça ira", "On verra après le comité"])
                          + P(r_, [".", f", disons {r_.choice(['une demi-journée', 'un jour', 'deux jours', 'trois jours'])} de plus.", ", je vous redis vendredi.", "."]))
            if rr.random() < 0.08:
                interruption(T, people, chair)
    ic = sorted({t["person"] for t in B.TE if t["date"] in nxt_s and t["project"] == "INT-IC"})
    if ic:
        T.say(chair, "Qui est en intercontrat sur la période ?")
        for pid in ic:
            h = sum(Decimal(t["hours"]) for t in B.TE if t["date"] in nxt_s and t["project"] == "INT-IC" and t["person"] == pid)
            T.say(rr.choice(people), f"{B.pname(pid)}, environ {B.D.num(h / 8, 1, ' ', ',')} jours disponibles.")
            T.say(chair, lambda r_, pid=pid: P(r_, [f"On peut mettre {fn_(B.pname(pid))} sur l'avant-vente", f"{fn_(B.pname(pid))} pourrait aider sur une proposition",
                                                    f"Je propose {fn_(B.pname(pid))} en renfort", f"{fn_(B.pname(pid))} peut avancer sur la capitalisation"])
                  + P(r_, [".", " en attendant.", " ?", " cette semaine."]))
    absn = sorted({t["person"] for t in B.TE if t["date"] in nxt_s and t["project"] == "INT-ABS"})
    if absn:
        T.say(chair, f"Absences prévues : " + ", ".join(fn_(B.pname(p)) + " " + B.pname(p).split(" ", 1)[1] for p in absn[:12]) + ".")
    extra = {
        "TEAMS-08": [("dv06", "Pour Rhodanienne, Marion Ducret m'a confirmé au téléphone qu'on démarre le 14 septembre. La lettre de mission est chez "
                              "leur président, elle devrait revenir signée d'ici quinze jours."),
                     ("dv05", "D'accord, on démarre, mais tu relances pour la signature.")],
        "TEAMS-12": [("dv04", "Velcor : le plan stratégique est remis, on enchaîne le 5 octobre sur la phase export en régie. Thomas reste sur le client."),
                     ("dv03", "Pense à bien créer le nouveau code projet.")],
        "TEAMS-16": [("dv33", "Néolab ops démarre le 2 novembre, Benoît et Théo, plus Bruno Delmas en appui data.")],
        "TEAMS-06": [("dv05", "Rappel : les congés d'été doivent être posés dans Harvest avant le 10 juillet, sinon on ne voit rien dans le plan de charge.")],
        "TEAMS-21": [("dv03", "Pour décembre, la facturation de novembre partira le 8, Laetitia sera en congé les premiers jours.")],
    }
    for who, txt in extra.get(r["id"], []):
        T.say(B.pname(who), txt)
        points.append(txt)
    for m in [m for m in ms if d <= B.dd(m["start"]) <= d + dt.timedelta(days=14)]:
        points.append(f"Démarrage {m['code']} {B.CLI[m['client']]['short']} le {B.fd(B.dd(m['start']))}")
        actions.append((f"Créer le projet {m['code']} dans Harvest et y affecter l'équipe", B.pname(m["dm"]), B.fd(B.dd(m["start"]))))
    for m in ms:
        if m["closed"] == "true" and d <= B.dd(m["work_end"]) <= d + dt.timedelta(days=21):
            points.append(f"Fin de {m['code']} {B.CLI[m['client']]['short']} le {B.fd(B.dd(m['work_end']))}")
    TOP = ["le recrutement d'un consultant senior", "les propositions en cours", "la formation du mois prochain", "le séminaire du cabinet",
           "les entretiens annuels", "la mise à jour des références", "les CV à jour pour les appels d'offres", "le planning de décembre"]
    goal = rr.randint(250, 330)
    while len(T.cues) < goal:
        tp = rr.choice(TOP)
        T.say(rr.choice(people), lambda r_, tp=tp: P(r_, ["Un mot sur ", "Petit point sur ", "On n'a pas parlé de ", "Avant de finir, "])
              + tp + P(r_, [f" : il y a {r_.randint(2, 9)} sujets ouverts.", f", on en reparle le {r_.randint(1, 28)}.", f" ; {fn_(r_.choice(people))} prend le sujet.",
                            ", je vous envoie un mail.", ", c'est en bonne voie."]))
        if rr.random() < 0.6:
            T.ack(rr.choice(people))
    closing(T, chair, people, date_fr(d + dt.timedelta(days=14)))
    return T.cues, points, actions, (26, 39)


# ------------------------------------------------------------------ Revermont budget point
def interne(r):
    d = B.dd(r["date"])
    T = DG.Talk(r["id"])
    rr = T.rr
    ol, cl_, hu = B.pname("dv14"), B.pname("dv03"), B.pname("dv16")
    people = [ol, cl_, hu]
    rev = [e for e in B.TE if e["project"] == "STR-2605" and B.dd(e["date"]) <= d]
    days = sum(Decimal(e["hours"]) for e in rev) / 8
    budget = B.MIS["STR-2605"]["budget_days"]
    opening(T, ol, people, "interne", d)
    T.say(ol, "Je voulais faire un point sur Revermont avant la fin de la mission.")
    T.say(ol, f"On est à {int(days)} jours saisis dans Harvest, pour {budget} jours vendus au forfait. Il reste deux semaines.")
    T.say(cl_, "Ça vient d'où ?")
    by_p = defaultdict(Decimal)
    by_m = defaultdict(Decimal)
    for e in rev:
        by_p[e["person"]] += Decimal(e["hours"]) / 8
        by_m[e["date"][:7]] += Decimal(e["hours"]) / 8
    for pid, v in sorted(by_p.items(), key=lambda x: -x[1]):
        T.say(ol, f"{B.pname(pid)} : {B.D.num(v, 1, ' ', ',')} jours.")
        if rr.random() < 0.5:
            T.ack(cl_)
    for mo, v in sorted(by_m.items()):
        y, m_ = map(int, mo.split("-"))
        T.say(hu, f"En {B.MOIS[m_ - 1]}, {B.D.num(v, 1, ' ', ',')} jours au total.")
    T.say(hu, "Les business plans : le conseil d'administration a demandé deux pistes de plus en juillet, on les a intégrées.")
    T.say(cl_, "Est-ce qu'on a fait un avenant à ce moment-là ?")
    T.say(ol, "Non. Gilles Perraud l'avait demandé oralement en comité, on n'a rien formalisé.")
    goal = rr.randint(150, 200)
    while len(T.cues) < goal:
        T.say(rr.choice(people), lambda r_: P(r_, ["Sur la restitution", "Pour le reste à faire", "Concernant la piste beurre AOP", "Pour la piste yaourts",
                                                   "Sur le business plan", "Pour l'équipe"])
              + P(r_, [f", il faut compter {r_.randint(2, 9)} jours.", ", on peut alléger la mise en forme.", f", {fn_(r_.choice(people))} finit d'ici vendredi.",
                       ", on garde le périmètre annoncé.", f", on a encore {r_.randint(2, 6)} réunions avec le client.", ", c'est quasiment terminé."]))
        if rr.random() < 0.5:
            T.ack(rr.choice(people))
    T.say(cl_, "Bon. On termine proprement, je vois avec Marc si on en parle au client à la restitution.")
    closing(T, cl_, people, date_fr(d + dt.timedelta(days=7)))
    points = [f"Revermont : {int(days)} jours saisis pour {budget} vendus; deux pistes supplémentaires demandées en juillet, sans avenant"]
    actions = [("Décider s'il faut proposer un avenant à Revermont", cl_, "30/10/2026")]
    return T.cues, points, actions, (16, 24)


def run():
    n = 0
    DG.reset()
    meetings = B.REUN if not B.sample() else [r for r in B.REUN if r["id"] in ("TEAMS-18",)]
    for r in meetings:
        d = B.dd(r["date"])
        kind = r["kind"]
        fn = {"staffing": staffing, "facturation": facturation, "copil": copil, "interne": interne}[kind]
        cues, points, actions, minutes = fn(r)
        org = r["organizer"]
        title = {"staffing": "Point staffing", "facturation": "Revue de facturation mensuelle", "interne": "Point budget Revermont"}.get(kind)
        if kind == "copil":
            title = f"COPIL {B.CLI[B.MIS[r['mission']]['client']]['short']} - {B.MIS[r['mission']]['harvest_name']}"
        hh, mi = map(int, r["time"].split(":"))
        stamp = f"{d.strftime('%Y%m%d')}_{hh:02d}{mi:02d}00"
        folder = B.out("Reuniones - Teams", B.email(org).split("@")[0], "Recordings")
        vtt_path = os.path.join(folder, D.fname(f"{title}-{stamp}-Transcription.vtt", 140))
        secs = write_vtt(vtt_path, cues, r["id"], minutes)
        att = [B.pname(a) for a in r["attendees"].split("|")]
        if kind == "copil":
            att += [n_ for n_, _ in CLIENT_PEOPLE.get(r["mission"], [])]
        blocks = [("h1", f"Compte rendu - {title}"),
                  ("meta", f"Réunion Teams du {B.flong(d)}, {r['time']} - durée {int(secs // 60)} min - rédigé par {B.pname(org)}"),
                  ("kv", [("Participants", ", ".join(att))]), ("h2", "Points abordés"), ("bullets", points or ["RAS"])]
        if actions:
            blocks += [("h2", "Actions"), ("table", ["Action", "Responsable", "Échéance"], [list(a) for a in actions])]
        if kind == "copil":
            blocks += [("h2", "Décisions"), ("p", "Le comité valide les travaux de l'étape et les orientations présentées, sous réserve des "
                                                   "compléments demandés.")]
        cr_path = os.path.join(B.out("Reuniones - Teams", B.email(org).split("@")[0], "Comptes rendus"),
                               D.fname(f"{d.strftime('%Y-%m-%d')} {title} - compte rendu.docx", 140))
        D.docx(cr_path, blocks, title=f"Compte rendu {title}", author=B.pname(org),
               when=dt.datetime(d.year, d.month, d.day, min(hh + 3, 19), 10))
        B.reg(vtt_path, "Teams", "transcription", r["id"], B.MIS[r["mission"]]["client"] if r["mission"] else "", r["mission"], d,
              f"{int(secs // 60)} min")
        B.reg(cr_path, "Teams", "compte_rendu", r["id"], B.MIS[r["mission"]]["client"] if r["mission"] else "", r["mission"], d)
        n += 2
    return n
