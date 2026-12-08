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


def write_vtt(path, cues, seed):
    """Teams-style WebVTT: speech at about 14 characters per second, with the pauses of a real call (screen sharing,
    someone reading a slide, a question nobody answers right away)."""
    rr = B.R("vtt", seed)
    out, t = ["WEBVTT", ""], 0.0

    def ts(x):
        hh, rem = divmod(x, 3600)
        mi, sec = divmod(rem, 60)
        return f"{int(hh):02d}:{int(mi):02d}:{sec:06.3f}"
    for i, (spk, txt) in enumerate(cues):
        dur = max(1.8, len(txt) / 13.5)
        out += [f"{B.D.h(path, i, n=8)}-{B.D.h(path, i, 'x', n=4)}-{i}", f"{ts(t)} --> {ts(t + dur)}", f"<v {spk}>{txt}</v>", ""]
        gap = rr.choice([0.6, 0.9, 1.4, 2.2, 3.5, 5.0])
        if rr.random() < 0.12:
            gap += rr.uniform(25, 95)
        t += dur + gap
    D.write_text(path, "\n".join(out))
    return t


OPEN = ["Bonjour tout le monde.", "Bonjour !", "On attend Camille ? Elle m'a dit qu'elle aurait cinq minutes de retard.",
        "Je partage mon écran, vous voyez le document ?", "Oui, c'est bon.", "Parfait, on y va."]
CLOSE = ["Je crois qu'on a fait le tour.", "Une dernière question ? Non ?", "Très bien. Merci à tous, bonne fin de journée.",
         "Merci, à bientôt."]


def active_missions(d):
    return [m for m in B.MIS.values() if B.dd(m["start"]) <= d + dt.timedelta(days=14) and B.dd(m["work_end"]) >= d]


def eur0(x):
    return f"{B.D.num(Decimal(x), 0, ' ', ',')} euros"


def staffing(r):
    d = B.dd(r["date"])
    org = r["organizer"]
    cues = [(B.pname(org), "Bonjour à tous, on attend encore une ou deux personnes... bon, on peut commencer, on a pas mal de sujets."),
            (B.pname("dv03" if org == "dv05" else "dv05"), "Oui, vas-y.")]
    points, actions = [], []
    ms = active_missions(d)
    starting = [m for m in ms if d <= B.dd(m["start"]) <= d + dt.timedelta(days=14)]
    ending = [m for m in ms if d <= B.dd(m["work_end"]) <= d + dt.timedelta(days=21) and m["closed"] == "true"]
    for pole, part in (("STR", "dv03"), ("TRF", "dv05")):
        pm = [m for m in ms if m["pole"] == pole and m not in starting]
        cues.append((B.pname(part), f"Côté {'stratégie' if pole == 'STR' else 'transformation'}, on a {len(pm)} missions en cours."))
        for m in pm[:9]:
            c = B.CLI[m["client"]]
            dm = m["dm"]
            rr = B.R("stf", r["id"], m["code"])
            txt = rr.choice([f"{c['short']}, ça avance bien, l'équipe est au complet.",
                             f"Sur {c['short']}, on est dans les temps, rien de particulier.",
                             f"{c['short']} : on a un pic de charge jusqu'à la fin du mois, je garde l'équipe telle quelle.",
                             f"Pour {c['short']}, j'aurais besoin d'une demi-journée de plus par semaine sur l'analyse."])
            cues.append((B.pname(dm), txt))
            team = [p for p in m["team"].split("|") if p not in ("dv01", "dv02", "dv03", "dv05", dm)]
            if team and rr.random() < 0.7:
                who = rr.choice(team)
                cues.append((B.pname(part), f"Et {B.pname(who).split()[0]}, toujours à plein dessus ?"))
                cues.append((B.pname(dm), rr.choice([f"Oui, jusqu'à la fin de la phase en cours.",
                                                     f"Plutôt trois jours par semaine, je peux la libérer le vendredi.",
                                                     f"Oui, mais je voudrais qu'il ou elle fasse aussi un peu d'avant-vente.",
                                                     "Oui. Pas de changement."])))
            points.append(f"{m['code']} {c['short']} ({B.pname(dm)}) : {txt}")
    for m in starting:
        c = B.CLI[m["client"]]
        team = ", ".join(B.pname(p) for p in m["team"].split("|") if p not in (m["partner"], m["dm"], "dv01", "dv02", "dv03", "dv05"))
        cues.append((B.pname(m["partner"] if m["partner"] in ("dv03", "dv05") else org),
                     f"Démarrage {c['short']} le {B.fd(B.dd(m['start']))}, {m['title'].lower()}. Équipe proposée : {team}."))
        cues.append((B.pname(m["dm"]), "Ça me va. Je fais le kick-off avec le client la première semaine."))
        points.append(f"Démarrage {m['code']} {c['short']} le {B.fd(B.dd(m['start']))} : {team}")
        actions.append((f"Créer le projet {m['code']} dans Harvest et y affecter l'équipe", B.pname(m["dm"]), B.fd(B.dd(m["start"]))))
    for m in ending:
        c = B.CLI[m["client"]]
        cues.append((B.pname(m["dm"]), f"{c['short']} se termine le {B.fd(B.dd(m['work_end']))}, les consultants seront disponibles ensuite."))
        points.append(f"Fin de {m['code']} {c['short']} le {B.fd(B.dd(m['work_end']))}")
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
        cues.append((B.pname(who), txt))
        points.append(txt)
    cues.append((B.pname(org), "Parfait, merci à tous. Prochain point dans deux semaines, même heure."))
    return cues, points, actions


def facturation(r):
    d = B.dd(r["date"])
    prev = (d.replace(day=1) - dt.timedelta(days=1))
    mo = B.MOIS[prev.month - 1]
    cues = [(B.pname("dv07"), "Bonjour à tous. Marc, tu nous entends ? Ton micro grésille un peu."),
            (B.pname("dv02"), "C'est mieux comme ça ? Je suis dans le train, je coupe la caméra."),
            (B.pname("dv07"), f"Oui, c'est bon. Revue de facturation {'d' + chr(39) if mo[0] in 'aeiou' else 'de '}{mo}. Laetitia, tu commences par ce qui est parti ?")]
    issued = [i for i in B.INV if B.dd(i["date"]) <= d and B.dd(i["date"]) > d - dt.timedelta(days=35) and i["doc"] == "facture"]
    tot = sum(Decimal(i["ht"]) for i in issued)
    cues.append((B.pname("dv57"), f"Oui. Depuis la dernière revue on a émis {len(issued)} factures pour {eur0(tot)} hors taxes. "
                                  "La régie est partie le troisième jour ouvré comme d'habitude."))
    points = [f"{len(issued)} factures émises depuis la dernière revue, {B.eur(tot, 0)} HT"]
    actions = []
    for i in sorted(issued, key=lambda i: -Decimal(i["ht"]))[:8]:
        c = B.CLI[i["client"]]
        m = B.MIS[i["mission"]]
        kind = {"regie": f"la régie de {B.MOIS[int(i['period'][5:]) - 1] if i['period'] else ''}", "acompte": "l'acompte",
                "jalon": "l'échéance intermédiaire", "solde": "le solde"}.get(i["kind"], "la facture")
        cues.append((B.pname("dv57"), f"{c['short']}, {kind}, facture {i['number'].replace('FAC-2026-', '')}, {eur0(i['ht'])} hors taxes"
                                      + (", déposée sur Chorus" if i["chorus"] == "true" else ", envoyée par mail") + "."))
        rr = B.R("fq", r["id"], i["number"])
        if rr.random() < 0.35:
            cues.append((B.pname(rr.choice(["dv02", "dv07", "dv58"])), rr.choice(["Ça correspond à ce qu'on avait prévu ?",
                                                                                  "Le client a validé le relevé de temps avant ?",
                                                                                  "OK.", "Bien."])))
            cues.append((B.pname("dv58"), rr.choice(["Oui, c'est cohérent avec Harvest.", "Oui, le directeur de mission avait validé.",
                                                     "Oui, rien à signaler."])))
    chorus = [c_ for c_ in B.CHD if B.dd(c_["deposit"]) <= d]
    if chorus:
        pend = []
        for c_ in chorus:
            st = [x for x in B.CHS if x["chorus_id"] == c_["chorus_id"] and B.dd(x["date"]) <= d]
            if st and st[-1]["status"] not in ("Mise en paiement", "Rejetée"):
                pend.append((c_, st[-1]))
        if pend:
            cues.append((B.pname("dv07"), "Et Chorus ?"))
            for c_, st in pend[:5]:
                cues.append((B.pname("dv57"), f"{B.CLI[c_['client']]['short']}, facture {c_['invoice'].replace('FAC-2026-', '')} : statut "
                                              f"« {st['status'].lower()} » depuis le {B.fd(B.dd(st['date']))}."))
    late = [i for i in B.INV if i["doc"] == "facture" and B.dd(i["due"]) < d and (not i["paid_date"] or B.dd(i["paid_date"]) > d)
            and i["status"] != "Annulée (avoir)" and B.dd(i["date"]) <= d]
    if late:
        names = sorted({B.CLI[i["client"]]["short"] for i in late})
        cues.append((B.pname("dv07"), f"Les retards de paiement ?"))
        cues.append((B.pname("dv57"), f"Il reste {len(late)} factures échues non payées : {', '.join(names)}. J'ai relancé par mail."))
        points.append(f"Factures échues non payées : {', '.join(names)}")
        actions.append(("Relancer les factures échues (deuxième relance)", B.pname("dv57"), B.fd(d + dt.timedelta(days=5))))
    extra = {
        "TEAMS-02": [("dv02", "Saône-Lumière, la facture de mai n'est toujours pas payée ?"),
                     ("dv57", "Non, ils disent qu'elle est en validation chez leur directrice financière."),
                     ("dv02", "J'en parle à Valérie Desgranges jeudi.")],
        "TEAMS-04": [("dv57", "Chorus : la facture de juin du CHI des Monts d'Or a été rejetée, il manquait le numéro d'engagement. "
                              "J'ai fait l'avoir et redéposé avec le bon de commande BC-2026-0412."),
                     ("dv07", "Il faut absolument reporter le numéro de bon de commande, c'est écrit dans la fiche client.")],
        "TEAMS-09": [("dv58", "Ferroux, la facture d'août est partie avec le détail des temps; ils n'ont pas fait de remarque."),
                     ("dv07", "Très bien.")],
        "TEAMS-13": [("dv57", "Confluent a payé l'acompte en juin; j'attends le solde."),
                     ("dv58", "Velcor, le plan stratégique est soldé, le dernier jalon est parti le 30 septembre.")],
        "TEAMS-18": [("dv07", "Le SMEGG : la facture de solde est déposée depuis le 1er octobre et toujours pas mandatée. On est à plus de trente jours."),
                     ("dv57", "Le service fait n'est pas validé, la directrice m'a dit qu'elle attendait le passage en bureau syndical."),
                     ("dv02", "On relance par écrit. Et les temps non facturés, Karim ?"),
                     ("dv58", "J'ai sorti la liste de Harvest; l'essentiel, c'est octobre en régie qui est parti le 4 et les forfaits en cours. "
                              "Je regarde le détail par client pour la prochaine revue.")],
    }
    for who, txt in extra.get(r["id"], []):
        cues.append((B.pname(who), txt))
        points.append(txt)
    cues.append((B.pname("dv07"), "Merci, on se revoit le mois prochain."))
    return cues, points, actions


def copil(r):
    code = r["mission"]
    m = B.MIS[code]
    c = B.CLI[m["client"]]
    k = CONTENT[code]
    d = B.dd(r["date"])
    ext = CLIENT_PEOPLE.get(code, [(c["contact"], c["contact_role"])])
    org = r["organizer"]
    cues = [(B.pname(org), f"Bonjour à tous, merci d'être là. Je vous propose de commencer : l'ordre du jour est à l'écran."),
            (ext[0][0], "Bonjour, allez-y.")]
    points, actions = [], []
    cues.append((B.pname(org), "Je rappelle rapidement les objectifs : " + "; ".join(o[0].lower() + o[1:] for o in k["obj"]) + "."))
    for j, (ph, acts) in enumerate(k["phases"]):
        cues.append((B.pname(org), f"Sur la phase {j + 1}, {ph.lower()} : " + ", ".join(a[0].lower() + a[1:] for a in acts[:3]) + "."))
        rr = B.R("cop", r["id"], j)
        if rr.random() < 0.6:
            cues.append((ext[min(j, len(ext) - 1)][0], rr.choice(["Combien de personnes avez-vous rencontrées au total ?",
                                                                  "Est-ce que les équipes de terrain ont été associées ?",
                                                                  "Le calendrier tient toujours ?", "D'accord, merci."])))
            cues.append((B.pname(org), rr.choice(["Une vingtaine, la liste est en annexe du support.",
                                                  "Oui, on a fait deux ateliers avec elles, c'était très riche.",
                                                  "Oui, à une semaine près.", "Je vous en prie."])))
    for i, cst in enumerate(k.get("constats", [])[:4]):
        who = r["attendees"].split("|")[min(1 + i, len(r["attendees"].split("|")) - 1)]
        cues.append((B.pname(who), f"Premier point de constat : {cst[0].lower() + cst[1:]}." if i == 0 else f"Ensuite, {cst[0].lower() + cst[1:]}."))
        if i % 2 == 0:
            cues.append((ext[0][0], "C'est cohérent avec ce qu'on voit. Est-ce que vous avez le détail par site ?"))
            cues.append((B.pname(org), "Oui, il est en annexe du support, on vous l'enverra avec le compte rendu."))
        points.append(cst)
    for i, rec in enumerate(k.get("reco", [])[:3]):
        cues.append((B.pname(org), f"Côté recommandations : {rec[0].lower() + rec[1:]}."))
        if len(ext) > 1 and i == 0:
            cues.append((ext[1][0], "Sur ce point il faudra en parler au prochain comité de direction."))
    cues.append((ext[0][0], "Très bien. Pour moi on valide cette étape, avec les remarques qu'on a faites."))
    cues.append((B.pname(org), "Merci. On vous envoie le compte rendu d'ici vendredi."))
    actions.append(("Envoyer le compte rendu et le support", B.pname(org), B.fd(d + dt.timedelta(days=3))))
    actions.append(("Transmettre les données complémentaires", ext[0][0], B.fd(d + dt.timedelta(days=10))))
    return cues, points, actions


def interne(r):
    rev = [e for e in B.TE if e["project"] == "STR-2605" and B.dd(e["date"]) <= B.dd(r["date"])]
    days = sum(Decimal(e["hours"]) for e in rev) / 8
    budget = B.MIS["STR-2605"]["budget_days"]
    cues = [(B.pname("dv14"), "Je voulais faire un point rapide sur Revermont avant la fin."),
            (B.pname("dv03"), "Vas-y."),
            (B.pname("dv14"), f"On est à {int(days)} jours saisis dans Harvest, pour {budget} jours vendus au forfait. Il reste deux semaines."),
            (B.pname("dv03"), "Ça vient d'où ?"),
            (B.pname("dv16"), "Les business plans : le conseil d'administration a demandé deux pistes de plus en juillet, on les a intégrées."),
            (B.pname("dv03"), "Est-ce qu'on a fait un avenant à ce moment-là ?"),
            (B.pname("dv14"), "Non. Gilles Perraud l'avait demandé oralement en comité, on n'a rien formalisé."),
            (B.pname("dv03"), "Bon. On termine proprement, je vois avec Marc si on en parle au client à la restitution.")]
    points = [f"Revermont : {int(days)} jours saisis pour {budget} vendus; deux pistes supplémentaires demandées en juillet, sans avenant"]
    actions = [("Décider s'il faut proposer un avenant à Revermont", B.pname("dv03"), "30/10/2026")]
    return cues, points, actions


def run():
    n = 0
    meetings = B.REUN if not B.sample() else [r for r in B.REUN if r["id"] in ("TEAMS-18",)]
    for r in meetings:
        d = B.dd(r["date"])
        kind = r["kind"]
        fn = {"staffing": staffing, "facturation": facturation, "copil": copil, "interne": interne}[kind]
        cues, points, actions = fn(r)
        org = r["organizer"]
        title = {"staffing": "Point staffing", "facturation": "Revue de facturation mensuelle", "interne": "Point budget Revermont"}.get(kind)
        if kind == "copil":
            title = f"COPIL {B.CLI[B.MIS[r['mission']]['client']]['short']} - {B.MIS[r['mission']]['harvest_name']}"
        hh, mi = map(int, r["time"].split(":"))
        stamp = f"{d.strftime('%Y%m%d')}_{hh:02d}{mi:02d}00"
        folder = B.out("Reuniones - Teams", B.email(org).split("@")[0], "Recordings")
        vtt_path = os.path.join(folder, D.fname(f"{title}-{stamp}-Transcription.vtt", 140))
        att_ids = r["attendees"].split("|")
        rr0 = B.R("open", r["id"])
        opening = [(B.pname(att_ids[k % len(att_ids)]), OPEN[k]) for k in range(len(OPEN)) if k != 2 or rr0.random() < 0.5]
        closing = [(B.pname(att_ids[(k + 1) % len(att_ids)] if k != 2 else org), CLOSE[k]) for k in range(len(CLOSE))]
        cues = opening + cues + closing
        secs = write_vtt(vtt_path, cues, r["id"])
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
