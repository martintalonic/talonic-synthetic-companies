"""Outlook: six mailboxes exported as one .eml per message, in Outlook folders.

Mailboxes: Marc Vasseur, Hélène Delorme, Sophie Fournier, comptabilite@ (shared by Nathalie Bonnet and Laetitia Fabre),
Julien Moreau, Antoine Roux. A message reaches every exported mailbox among its sender and recipients (so the same
message can sit in two or three mailboxes). Content: invoices sent to private clients (the same Factur-X bytes as in
Facturacion), supplier invoices received by email, payment advices, reminders, proposals and lettres de mission,
steering committees, the accountant, payroll, internal notes, the threads of the facts H01-H16, and about 10 % noise."""
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal

from . import base as B
from .base import D
from . import factures as FAC
from . import fournisseurs as FOU
from .contenu import C as CONTENT

BOXES = {"dv02": "marc.vasseur", "dv01": "helene.delorme", "dv07": "sophie.fournier", "compta": "comptabilite",
         "dv04": "julien.moreau", "dv06": "antoine.roux"}
COMPTA = f"comptabilite@{B.DOMAIN}"
FOLD_IN, FOLD_OUT, FOLD_SPAM = "Boîte de réception", "Éléments envoyés", "Courrier indésirable"
MSGS = []   # dicts
THREADS = defaultdict(list)
JOURS_C = ["lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim."]
MOIS_C = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]


# ------------------------------------------------------------------ addresses and signatures
def who(x):
    """x: person id, 'compta', ('Name', 'email') tuple, or a raw email. Returns (name, email)."""
    if isinstance(x, tuple):
        return x
    if x == "compta":
        return ("Comptabilité Delorme & Vasseur", COMPTA)
    if x in B.PEO:
        return (B.pname(x), B.email(x))
    return ("", x)


def fmt(x):
    n, e = who(x)
    return D.addr(n, e)


def box_of(x):
    n, e = who(x)
    if e == COMPTA:
        return "compta"
    for pid, b in BOXES.items():
        if pid != "compta" and B.email(pid) == e:
            return pid
    return None


def sig(pid, short=False):
    if pid == "compta":
        pid = "dv57"
    if pid not in B.PEO:
        return ""
    if short:
        return f"\n{B.first(pid)}"
    return (f"\n--\n{B.pname(pid)}\n{B.title(pid)}\nDelorme & Vasseur Conseil\n{B.EMP['address']} - {B.EMP['cp']} {B.EMP['city']}\n"
            f"Tél. {B.EMP['tel']}\n{B.EMP['web']}")


def csig(code, name=None, role=None):
    c = B.CLI[code]
    return f"\n\n{name or c['contact']}\n{role or c['contact_role']}\n{c['legal_name']}\n{c['address']} - {c['cp']} {c['city']}"


# ------------------------------------------------------------------ message construction
def when(d, hh, mm=0):
    return dt.datetime(d.year, d.month, d.day, hh, mm, tzinfo=B.tz_paris())


def wd(d):
    """Move a weekend date to the next Monday."""
    while d.weekday() >= 5:
        d += dt.timedelta(days=1)
    return d


def quote(prev):
    dtp = prev["date"]
    n, e = who(prev["frm"])
    head = (f"\n\nDe : {n} <{e}>\nEnvoyé : {B.JOURS[dtp.weekday()]} {B.flong(dtp.date())} {dtp.strftime('%H:%M')}\n"
            f"À : {', '.join(who(t)[1] for t in prev['to'])}\n"
            + (f"Cc : {', '.join(who(t)[1] for t in prev['cc'])}\n" if prev["cc"] else "") + f"Objet : {prev['subject']}\n\n")
    return head + prev["body"]


def mail(thread, frm, to, subject, body, date, cc=(), att=(), kind="", ref="", fact="", conf=False, spam=False, reply=True,
         boxes=None):
    prev = THREADS[thread][-1] if THREADS[thread] else None
    full = body
    if prev and reply:
        full = body + quote(prev)
        if not subject.lower().startswith(("re", "tr")):
            subject = "RE: " + prev["subject"].replace("RE: ", "")
    msgid = D.msg_id((thread, len(THREADS[thread]), subject, date.isoformat()), who(frm)[1].split("@")[1])
    m = dict(thread=thread, n=len(THREADS[thread]) + 1, frm=frm, to=list(to), cc=list(cc), subject=subject, body=full, date=date,
             att=list(att), kind=kind, ref=ref, fact=fact, conf=conf, spam=spam, msgid=msgid,
             in_reply_to=prev["msgid"] if prev else None,
             refs=[x["msgid"] for x in THREADS[thread]], boxes=boxes)
    THREADS[thread].append(m)
    MSGS.append(m)
    return m


# ------------------------------------------------------------------ flows
def invoices_sent():
    for i in B.INV:
        if i["in_period"] != "true" or i["chorus"] == "true":
            continue
        c = B.CLI[i["client"]]
        m = B.MIS[i["mission"]]
        d = B.dd(i["date"])
        fn, pdf = FAC.ensure_built(i["number"])
        civ = "Madame, Monsieur,"
        if i["doc"] == "avoir":
            subj = f"Avoir {i['number']} - {c['legal_name']}"
            body = (f"{civ}\n\nVeuillez trouver ci-joint notre avoir {i['number']} d'un montant de {B.eur(abs(Decimal(i['ttc'])))} TTC, "
                    f"qui vient en déduction de la facture {i['ref']}.\n\nBien cordialement,\n\nLaetitia Fabre" + sig("dv57"))
        else:
            per = f" - {B.mois(*map(int, i['period'].split('-')))}" if i["period"] else ""
            subj = f"Facture {i['number']} - {m['harvest_name']}{per}"
            body = (f"{civ}\n\nVeuillez trouver ci-joint notre facture {i['number']} relative à la mission « {m['title']} »{per}, "
                    f"d'un montant de {B.eur(Decimal(i['ttc']))} TTC, payable au plus tard le {B.fd(B.dd(i['due']))}.\n\n"
                    "La facture est au format Factur-X : les données structurées sont intégrées au PDF.\n\n"
                    f"Nous restons à votre disposition pour toute question.\n\nBien cordialement,\n\nLaetitia Fabre" + sig("dv57"))
        to = [(c["contact"], c["contact_email"]), ("Comptabilité fournisseurs", f"factures@{c['domain']}")]
        mail(f"FAC-{i['number']}", "compta", to, subj, body, when(d, 11, 20 + int(i["number"][-2:]) % 30), cc=[m["dm"]],
             att=[(fn, pdf, "application/pdf")], kind="facture_envoyee", ref=i["number"])


def payment_advices():
    senders = {"C11": ("Service comptabilité fournisseurs", "comptabilite.fournisseurs"), "C01": ("Trésorerie Velcor", "tresorerie"),
               "C15": ("Comptabilité AML", "compta-fournisseurs"), "C02": ("Comptabilité Berthier", "compta")}
    for p in B.PAY:
        if p["date"] < "2026-06-01" or p["client"] not in senders:
            continue
        c = B.CLI[p["client"]]
        name, user = senders[p["client"]]
        d = B.dd(p["date"])
        body = (f"Bonjour,\n\nNous vous informons qu'un virement de {B.eur(Decimal(p['amount']))} a été émis ce jour en règlement de la "
                f"facture {p['invoice']}.\n\nDate d'exécution : {B.fd(d)}\nRéférence : {p['bank_label']}\n\nCordialement,\n\n{name}\n"
                f"{c['legal_name']}\n\nCe message est généré automatiquement, merci de ne pas y répondre.")
        mail(f"AVIS-{p['id']}", (name, f"{user}@{c['domain']}"), ["compta"], f"Avis de paiement - {c['name_pennylane']} - {p['invoice']}",
             body, when(d, 7, 45), kind="avis_paiement", ref=p["invoice"])


def reminders():
    for i in B.INV:
        if i["doc"] != "facture" or i["chorus"] == "true" or i["status"] == "Annulée (avoir)":
            continue
        due = B.dd(i["due"])
        paid = B.dd(i["paid_date"]) if i["paid_date"] else None
        c = B.CLI[i["client"]]
        for k, lag in enumerate((10, 30)):
            d = wd(due + dt.timedelta(days=lag))
            if d > B.END or d < B.START or (paid and paid <= d):
                continue
            if k == 0:
                body = (f"Madame, Monsieur,\n\nSauf erreur de notre part, la facture {i['number']} du {B.fd(B.dd(i['date']))}, d'un montant de "
                        f"{B.eur(Decimal(i['ttc']))} TTC, arrivée à échéance le {B.fd(due)}, n'a pas encore été réglée.\n\nNous vous remercions "
                        "de bien vouloir procéder à son règlement ou de nous indiquer si elle pose une difficulté. Si votre paiement a été "
                        "effectué entre-temps, merci de ne pas tenir compte de ce message.\n\nBien cordialement,\n\nLaetitia Fabre" + sig("dv57"))
                subj = f"Relance - facture {i['number']} échue le {B.fd(due)}"
            else:
                body = (f"Madame, Monsieur,\n\nMalgré notre précédente relance, la facture {i['number']} ({B.eur(Decimal(i['ttc']))} TTC) "
                        f"reste impayée à ce jour, {(d - due).days} jours après son échéance.\n\nNous vous rappelons que tout retard de "
                        "paiement entraîne de plein droit des pénalités de retard et une indemnité forfaitaire de 40 € pour frais de "
                        "recouvrement.\n\nMerci de nous indiquer la date de règlement prévue.\n\nCordialement,\n\nLaetitia Fabre" + sig("dv57"))
                subj = f"2e relance - facture {i['number']}"
            mail(f"REL-{i['number']}", "compta", [(c["contact"], c["contact_email"]), ("Comptabilité", f"factures@{c['domain']}")],
                 subj, body, when(d, 9, 5 + k), cc=["dv07"] if k else [], kind="relance", ref=i["number"], reply=k > 0)
            if c["code"] == "C04" and k == 0:
                mail(f"REL-{i['number']}", (c["contact"], c["contact_email"]), ["compta"], "",
                     f"Bonjour,\n\nLa facture est en circuit de validation chez notre directrice financière, le paiement partira avec "
                     f"notre prochaine campagne.\n\nBien à vous" + csig("C04"), when(wd(d + dt.timedelta(days=2)), 18, 2),
                     kind="relance", ref=i["number"])


def supplier_invoices():
    sender = {"F01": ("SCI Grenette Patrimoine", "gestion@sci-grenette.fr"), "F02": ("Cabinet Ravier & Associés", "facturation@ravier-associes.fr"),
              "F03": ("Voyages Affaires Saône", "comptabilite@voyages-affaires-saone.fr"), "F04": ("Nettoyage Pro Lyonnais", "factures@nettoyage-pro-lyonnais.fr"),
              "F05": ("Imprimerie des Terreaux", "contact@imprimerie-terreaux.fr"), "F06": ("Bellecour Réceptions", "events@bellecour-receptions.fr"),
              "F07": ("Rhône IT Services", "facturation@rhone-it.fr"), "F08": ("Laure Vidal-Chassagne", "cabinet@vidal-chassagne-avocat.fr"),
              "F10": ("Espace Confluence Séminaires", "reservations@espace-confluence.fr"), "F11": ("Lingua Rhône Traductions", "devis@lingua-rhone.fr"),
              "F12": ("Frédéric Aubert", "frederic@faconseil.fr"), "F13": ("Isabelle Ricard", "isabelle@ricardpublicconseil.fr"),
              "F14": ("Bruno Delmas", "bruno@delmasdata.fr"), "F15": ("Café & Co Distribution", "noreply-factures@cafeco-distribution.fr"),
              "F16": ("Fournitures Bureau Rhône", "adv@fbr-bureau.fr")}
    for si in B.SINV:
        if si["channel"] != "email_pdf" or si["supplier"] in ("F01", "F09") or si["date"] < "2026-06-01":
            continue
        name, addr = sender[si["supplier"]]
        if si["id"] not in FOU.FILES:
            fn, pdf = FOU.build(si)
        else:
            fn, pdf = FOU.FILES[si["id"]]
        d = wd(B.dd(si["date"]) + dt.timedelta(days=0 if si["supplier"] in ("F12", "F13", "F14") else 1))
        rr = B.R("supmail", si["id"])
        if si["supplier"] in ("F12", "F13", "F14"):
            body = (f"Bonjour,\n\nCi-joint ma facture {si['number']} pour le mois écoulé.\n\nBonne journée,\n{name.split()[0]}")
            if si["trap"] == "T17":
                body = (f"Bonjour Nathalie,\n\nCi-joint ma facture d'octobre : 14 jours, comme convenu avec Antoine pour la fin de la phase "
                        "Berthier et le démarrage de la vague 2.\n\nBonne journée,\nFrédéric")
        else:
            body = rr.choice([f"Bonjour,\n\nVeuillez trouver ci-joint la facture n° {si['number']}.\n\nCordialement,\n{name}",
                              f"Madame, Monsieur,\n\nNous vous prions de trouver en pièce jointe notre facture {si['number']} du {B.fd(B.dd(si['date']))}.\n\n"
                              f"Restant à votre disposition,\n\nLe service comptabilité\n{name}",
                              f"Bonjour,\n\nVotre facture est disponible en pièce jointe.\n\nMerci de votre confiance.\n{name}"])
        th = f"SUP-{si['id']}"
        mail(th, (name, addr), ["compta"], f"Facture {si['number']} - {name}" if rr.random() < 0.7 else f"{name} : votre facture {si['number']}",
             body, when(d, rr.randint(7, 17), rr.randint(0, 59)), att=[(fn, pdf, "application/pdf")], kind="facture_recue", ref=si["number"],
             fact="H15" if si["trap"] == "T17" else ("H14" if si["trap"] == "T12" else ""))


def proposals_and_ldm():
    props = B.rows_cache("propositions.csv")
    from . import sharepoint as SPm
    for p in props:
        d = B.dd(p["date"])
        if d < dt.date(2026, 5, 15) or not p["client"]:
            continue
        c = B.CLI[p["client"]]
        author = p["author"]
        boss = "dv03" if B.PEO[author]["pole"] == "STR" else "dv05"
        if author not in BOXES and boss not in BOXES and "dv02" not in BOXES:
            pass
        fn = SPm.prop_filename(p)
        th = f"PROP-{p['id']}"
        civ, fem = SPm.contact_civ(p["client"])
        body = (f"{'Chère' if fem else 'Cher'} {c['contact'].split(' ', 1)[0] if c['kind'] != 'public' else civ},\n\n"
                f"Suite à notre échange, je vous prie de trouver ci-joint notre proposition d'intervention « {p['title']} »"
                + (f" (version {p['version'][1:]}, qui intègre vos remarques)" if p["version"] != "v1" else "") + ".\n\n"
                "Je reste à votre disposition pour en parler de vive voix, et vous propose un point téléphonique la semaine prochaine.\n\n"
                f"Bien cordialement,\n\n{B.pname(author)}" + sig(author))
        if c["kind"] == "public":
            body = (f"Madame, Monsieur,\n\nDans le cadre de votre consultation, veuillez trouver ci-joint l'offre de Delorme & Vasseur Conseil "
                    f"(mémoire technique et proposition financière).\n\nNous restons à votre disposition.\n\nCordialement,\n\n{B.pname('dv60')}"
                    + sig("dv60"))
            author = "dv60"
        pdf = SPm.proposal(p)
        top = "dv01" if B.PEO[p["author"]]["pole"] == "STR" else "dv02"
        mail(th, author, [(c["contact"], c["contact_email"])], f"Proposition Delorme & Vasseur - {p['title']}", body,
             when(d, 18, 10), cc=[boss, "dv11", top], att=[(fn, pdf, "application/pdf")], kind="proposition", ref=p["id"])
        if p["status"] == "perdue":
            mail(th, (c["contact"], c["contact_email"]), [author], "", "Bonjour,\n\nMerci pour votre proposition. Après réflexion, nous avons "
                 "décidé de ne pas donner suite pour le moment. Nous ne manquerons pas de revenir vers vous.\n\nCordialement" + csig(p["client"]),
                 when(wd(d + dt.timedelta(days=18)), 10, 30), kind="proposition", ref=p["id"])
    for code, m in B.MIS.items():
        c = B.CLI[m["client"]]
        d = B.dd(m["ldm_signed"])
        if c["kind"] == "public" or d < dt.date(2026, 5, 15):
            continue
        th = f"LDM-{code}"
        mail(th, m["partner"], [(c["contact"], c["contact_email"])], f"Lettre de mission - {m['title']}",
             f"Bonjour,\n\nComme convenu, vous trouverez ci-joint la lettre de mission pour « {m['title']} ». Je vous remercie de nous en "
             f"retourner un exemplaire signé.\n\nNous démarrons le {B.fd(B.dd(m['start']))}.\n\nBien cordialement,\n\n{B.pname(m['partner'])}"
             + sig(m["partner"]), when(wd(d - dt.timedelta(days=3)), 17, 40), cc=[m["dm"]], kind="ldm", ref=code)
        mail(th, (c["contact"], c["contact_email"]), [m["partner"]], "",
             "Bonjour,\n\nVous trouverez ci-joint la lettre de mission signée.\n\nBonne journée" + csig(m["client"]),
             when(wd(d), 12, 15), cc=[m["dm"]], kind="ldm", ref=code)
        mail(th, m["partner"], ["compta"], "TR: Lettre de mission - " + m["title"],
             f"Pour la facturation : LDM {code} signée le {B.fd(d)}." + (f" Facture d'acompte de {m['acompte_pct']} % à émettre."
                                                                       if m["acompte_pct"] else " Régie, facturation mensuelle.")
             + f"\n\n{B.first(m['partner'])}", when(wd(d), 14, 2), cc=["dv07"], kind="ldm", ref=code)


def copil_mails():
    for r in B.REUN:
        if r["kind"] != "copil":
            continue
        m = B.MIS[r["mission"]]
        c = B.CLI[m["client"]]
        d = B.dd(r["date"])
        th = f"COPIL-{r['id']}"
        mail(th, r["organizer"], [(c["contact"], c["contact_email"])], f"Comité de pilotage du {B.fd(d)} - {m['harvest_name']}",
             f"Bonjour,\n\nJe vous confirme le comité de pilotage du {B.flong(d)} à {r['time'].replace(':', 'h')} (Teams, lien dans l'invitation).\n\n"
             f"Ordre du jour :\n- avancement des travaux\n- principaux constats\n- décisions attendues\n- prochaines étapes\n\n"
             f"Le support vous sera envoyé la veille.\n\nBien cordialement,\n\n{B.pname(r['organizer'])}" + sig(r["organizer"]),
             when(wd(d - dt.timedelta(days=6)), 9, 30), cc=[m["partner"]], kind="copil", ref=r["id"])
        mail(th, r["organizer"], [(c["contact"], c["contact_email"])], "",
             f"Bonjour,\n\nVous trouverez ci-joint le compte rendu et le support du comité de pilotage d'hier. Les actions sont reprises "
             f"en fin de document.\n\nBien cordialement,\n\n{B.pname(r['organizer'])}" + sig(r["organizer"]),
             when(wd(d + dt.timedelta(days=1)), 16, 45), cc=[m["partner"]], kind="copil", ref=r["id"])


def internal():
    staff = [p for p in B.PEO if B.PEO[p]["in_harvest"] == "true" and B.PEO[p]["employee"] == "true"]
    for (y, mo) in [(2026, k) for k in range(6, 12)]:
        last = B.dt.date(y, mo + 1, 1) - dt.timedelta(days=1) if mo < 12 else B.dt.date(y, 12, 31)
        d = last
        while d.weekday() >= 5:
            d -= dt.timedelta(days=1)
        mail(f"HARV-{y}{mo:02d}", "dv57", [("Consultants D&V", f"consultants@{B.DOMAIN}")],
             f"Rappel : saisie des temps Harvest de {B.MOIS[mo - 1]} avant le {B.fd(wd(d + dt.timedelta(days=1)))} midi",
             f"Bonjour à tous,\n\nLa facturation de la régie part le troisième jour ouvré du mois. Merci de compléter et de soumettre vos temps "
             f"et vos frais de {B.MOIS[mo - 1]} dans Harvest avant le {B.fd(wd(d + dt.timedelta(days=1)))} midi.\n\nRappel : une journée = 8 heures "
             "saisies sur le bon code projet. Les temps saisis après la facturation ne sont pas repris automatiquement : prévenez-moi.\n\n"
             "Merci !\nLaetitia" + sig("dv57"), when(d, 10, 2), cc=["dv04", "dv06"], kind="interne", ref=f"{y}-{mo:02d}",
             boxes=["dv04", "dv06", "compta"])
    for (y, mo) in [(2026, k) for k in range(6, 12)]:
        d = B.dt.date(y, mo, 24)
        while d.weekday() >= 5:
            d -= dt.timedelta(days=1)
        mail(f"PAIE-{y}{mo:02d}", "dv59", ["dv07", "dv09"], f"Paie {B.MOIS[mo - 1]} {y} - journal et virements à valider",
             f"Bonjour Sophie, bonjour Élodie,\n\nLa paie de {B.MOIS[mo - 1]} est clôturée dans PayFit. Total net à virer : "
             f"{B.eur(sum(Decimal(r['net_paye']) for r in B.PAIE if r['month'] == f'{y}-{mo:02d}'))} pour "
             f"{sum(1 for r in B.PAIE if r['month'] == f'{y}-{mo:02d}')} salariés. Le journal est dans PayFit.\n\nMerci de valider les virements "
             f"pour un paiement le {B.fd(B.dd([r['date_paiement'] for r in B.PAIE if r['month'] == f'{y}-{mo:02d}'][0]))}.\n\nSandrine" + sig("dv59"),
             when(d, 15, 20), kind="paie", ref=f"{y}-{mo:02d}", conf=True)
    acc = ("Pierre Ravier", "p.ravier@ravier-associes.fr")
    for (y, mo) in [(2026, k) for k in range(6, 12)]:
        d = wd(B.dt.date(y, mo, 17))
        prev = B.MOIS[mo - 2] if mo > 1 else "décembre"
        vat = [v for v in B.rows_cache("tva.csv") if v["period"] == f"{y}-{mo - 1:02d}"]
        txt = (f"la déclaration de TVA de {prev} est prête : TVA nette due {B.eur(Decimal(vat[0]['due']))}, prélèvement le "
               f"{B.fd(B.dd(vat[0]['paid']))}." if vat and vat[0]["paid"] else "la CA3 de mai a été télédéclarée.")
        mail(f"EC-{y}{mo:02d}", acc, ["dv07"], f"Clôture mensuelle {prev} - TVA et points en suspens",
             f"Bonjour Sophie,\n\nPour information, {txt}\n\nIl nous manque quelques justificatifs dans Pennylane (liste dans l'outil). "
             f"Pouvez-vous demander à Nathalie de les rattacher ?\n\nBien cordialement,\n\nPierre Ravier\nExpert-comptable\nCabinet Ravier & Associés",
             when(d, 9, 40), cc=["compta"], kind="expert_comptable", ref=f"{y}-{mo:02d}")
    mail("EC-AGO", acc, ["dv07"], "Comptes annuels 2025-2026 et convocation AGO du 17 novembre",
         "Bonjour Sophie,\n\nVous trouverez dans Pennylane les comptes annuels de l'exercice clos le 31 mai 2026 (bénéfice de 628 900 €) et "
         "la liasse fiscale. Le solde d'IS (61 200 €) sera prélevé le 15 septembre.\n\nJe prépare le projet de procès-verbal de l'AGO du "
         "17 novembre : affectation du résultat en autres réserves, comme convenu avec Marc et Hélène.\n\nBien cordialement,\n\nPierre Ravier",
         when(dt.date(2026, 9, 8), 11, 0), cc=["dv02"], kind="expert_comptable", ref="AGO")


# ------------------------------------------------------------------ hand-written threads (facts H01-H16)
def facts():
    mv = B.CLI["C13"]
    # H01 Morel-Vercors: extra days agreed by email only
    th = "H01"
    mail(th, ("Hervé Morel", mv["contact_email"]), ["dv03"], "Cibles supplémentaires",
         "Bonjour Claire,\n\nComme évoqué au téléphone, nous souhaitons que vous approchiez aussi les trois confiseries de la Drôme "
         "dont nous avons parlé (Nyons, Dieulefit et Crest). Pouvez-vous me dire ce que cela représente ?\n\nBien à vous,\n\nHervé Morel\nPrésident\n"
         "Chocolaterie Morel-Vercors", when(dt.date(2026, 10, 19), 19, 12), fact="H01", kind="hecho", ref="STR-2608")
    mail(th, "dv03", [("Hervé Morel", mv["contact_email"])],
         "", "Bonjour Hervé,\n\nMerci pour votre message. Pour ces trois cibles (analyse, prise de contact confidentielle et préparation "
             "des rencontres), nous estimons la charge à 8 jours complémentaires, soit 11 200 € HT.\n\nSi cela vous convient, nous intégrons "
             "ces cibles au rapport final du 27 novembre et je vous adresse un avenant.\n\nBien cordialement,\n\nClaire" + sig("dv03"),
         when(dt.date(2026, 10, 20), 8, 50), cc=["dv13"], fact="H01", kind="hecho", ref="STR-2608")
    mail(th, ("Hervé Morel", mv["contact_email"]), ["dv03"], "",
         "Claire,\n\nC'est d'accord pour les 8 jours, allez-y. Pas besoin de me renvoyer un document, votre mail fait foi.\n\nHervé",
         when(dt.date(2026, 10, 21), 7, 58), cc=["dv13"], fact="H01", kind="hecho", ref="STR-2608")
    mail(th, "dv03", ["dv13", "compta"], "TR: Cibles supplémentaires",
         "Mathilde, Laetitia : Morel valide 8 jours de plus (11 200 € HT). À facturer avec le solde, en mentionnant l'avenant n° 1.\n\nClaire",
         when(dt.date(2026, 10, 21), 9, 14), fact="H01", kind="hecho", ref="STR-2608")
    # H02 Brouilly: extension by email after the LDM expired
    br = B.CLI["C10"]
    th = "H02"
    mail(th, ("Sébastien Dubost", br["contact_email"]), ["dv13"], "Suite de la mission export",
         "Bonjour Mathilde,\n\nLe conseil a validé le plan d'action Asie. Nous aimerions que votre équipe continue de nous accompagner jusqu'à "
         "fin novembre, pour le salon de Singapour et les premiers rendez-vous importateurs, aux mêmes conditions.\n\nEst-ce possible ?\n\n"
         "Sébastien Dubost\nDirecteur commercial\nVignobles Coteaux de Brouilly Réunis", when(dt.date(2026, 9, 29), 18, 40), fact="H02",
         kind="hecho", ref="STR-2607")
    mail(th, "dv13", [("Sébastien Dubost", br["contact_email"])], "",
         "Bonjour Sébastien,\n\nAvec plaisir. Nous poursuivons donc l'accompagnement jusqu'au 27 novembre, aux taux journaliers de la lettre "
         "de mission du 24 juin, facturés mensuellement comme aujourd'hui.\n\nBien cordialement,\n\nMathilde Rousset\nDirectrice de mission\n"
         "Delorme & Vasseur Conseil\n\nPS : je mets Laetitia en copie pour la facturation.", when(dt.date(2026, 10, 1), 9, 5),
         cc=["dv03", "compta"], fact="H02", kind="hecho", ref="STR-2607")
    # H03 Confluent contests the final invoice
    cf = B.CLI["C08"]
    th = "H03"
    sol = [i for i in B.INV if i["mission"] == "STR-2611" and i["kind"] == "solde"][0]
    ac = [i for i in B.INV if i["mission"] == "STR-2611" and i["kind"] == "acompte"][0]
    mail(th, ("Françoise Ollier", cf["contact_email"]), ["compta"], f"Facture {sol['number']}",
         f"Bonjour,\n\nVotre facture {sol['number']} nous réclame la totalité du forfait ({B.eur(Decimal(sol['ht']))} HT). Nous avons pourtant "
         f"réglé en juin votre facture d'acompte {ac['number']} de {B.eur(Decimal(ac['ttc']))} TTC.\n\nMerci de corriger.\n\nFrançoise Ollier\n"
         "Directrice générale\nÉditions du Confluent", when(dt.date(2026, 10, 2), 14, 22), fact="H03", kind="hecho", ref=sol["number"])
    cn = [i for i in B.INV if i["mission"] == "STR-2611" and i["doc"] == "avoir"][0]
    mail(th, "compta", [("Françoise Ollier", cf["contact_email"])], "",
         f"Madame,\n\nVous avez raison, l'acompte n'a pas été déduit. Je vous prie de nous en excuser. Vous trouverez ci-joint l'avoir "
         f"{cn['number']} de {B.eur(abs(Decimal(cn['ttc'])))} TTC ; le solde restant dû est de "
         f"{B.eur(Decimal(sol['ttc']) + Decimal(cn['ttc']))} TTC.\n\nBien cordialement,\n\nLaetitia Fabre" + sig("dv57"),
         when(dt.date(2026, 10, 6), 10, 12), cc=["dv14"], att=[FAC.ensure_built(cn["number"]) + ("application/pdf",)], fact="H03",
         kind="hecho", ref=cn["number"])
    # H04 Chorus rejection CHI
    th = "H04"
    rej = [i for i in B.INV if i["mission"] == "TRF-2601P" and i["status"] == "Annulée (avoir)"][0]
    mail(th, "dv57", ["dv07", "dv34"], f"Rejet Chorus Pro - CHI des Monts d'Or - facture {rej['number']}",
         f"Bonjour,\n\nLa facture {rej['number']} (régie de juin, {B.eur(Decimal(rej['ttc']))} TTC) a été rejetée hier par le CHI dans Chorus "
         "Pro, motif : « Numéro d'engagement absent ou erroné ».\n\nJe fais un avoir et je redépose la facture avec le bon de commande "
         "BC-2026-0412. Nadia, tu confirmes que c'est bien ce numéro ?\n\nLaetitia", when(dt.date(2026, 7, 10), 8, 41), fact="H04",
         kind="hecho", ref=rej["number"], boxes=["dv07", "compta"])
    mail(th, "dv34", ["dv57"], "", "Oui, BC-2026-0412, c'est le bon de commande signé par M. Rigaud le 25 mai. Il est dans SharePoint.\n\nNadia",
         when(dt.date(2026, 7, 10), 9, 3), cc=["dv07"], fact="H04", kind="hecho", ref=rej["number"], boxes=["dv07", "compta"])
    # H05 second purchase order CHI
    chi = B.CLI["P02"]
    mail("H05", ("Benoît Rigaud", chi["contact_email"]), ["dv34"], "Nouveau bon de commande - mission admissions",
         "Bonjour Madame Haddad,\n\nLe premier bon de commande étant presque consommé, vous trouverez ci-joint le bon de commande n° BC-2026-0587 "
         "(180 000 € HT), à reporter sur vos factures à partir de celle de septembre.\n\nCordialement,\n\nBenoît Rigaud\nDirecteur adjoint, finances "
         "et admissions\nCHI des Monts d'Or", when(dt.date(2026, 9, 22), 11, 30), cc=["compta"], fact="H05", kind="hecho", ref="BC-2026-0587")
    # H06 INSMT rejection
    ins = [i for i in B.INV if i["mission"] == "TRF-2604P" and i["status"] == "Annulée (avoir)"][0]
    mail("H06", "dv57", ["dv07"], f"Chorus - INSMT - facture {ins['number']} rejetée",
         f"Sophie,\n\nRejet de la facture INSMT {ins['number']} : « Code service absent ». J'avais oublié de sélectionner SG-ACHATS au dépôt. "
         "Avoir et nouvelle facture demain.\n\nLaetitia", when(dt.date(2026, 11, 25), 16, 48), fact="H06", kind="hecho", ref=ins["number"])
    # H07 SMEGG unpaid
    sm = B.CLI["P03"]
    smf = max([i for i in B.INV if i["mission"] == "TRF-2602P" and i["doc"] == "facture"], key=lambda i: i["date"])
    mail("H07", "dv07", [("Marc-Antoine Pellet", sm["contact_email"])], f"Facture {smf['number']} - mission d'audit organisationnel",
         f"Monsieur le Directeur,\n\nNotre facture {smf['number']} du {B.fd(B.dd(smf['date']))} ({B.eur(Decimal(smf['ttc']))} TTC), déposée sur Chorus "
         "Pro le jour même, est toujours au statut « mise à disposition » et n'a pas été mandatée, alors que le délai global de paiement de "
         "30 jours est dépassé.\n\nPouvez-vous nous indiquer où en est la validation du service fait ?\n\nBien cordialement,\n\nSophie Fournier"
         + sig("dv07"), when(dt.date(2026, 11, 10), 10, 20), cc=["dv33", "compta"], fact="H07", kind="hecho", ref=smf["number"])
    mail("H07", ("Marc-Antoine Pellet", sm["contact_email"]), ["dv07"], "",
         "Madame,\n\nLe rapport a été présenté au bureau syndical du 24 novembre. Le service fait sera validé dans la foulée.\n\nCordialement,\n\n"
         "M.-A. Pellet\nDirecteur\nSMEGG", when(dt.date(2026, 11, 26), 17, 5), cc=["dv33"], fact="H07", kind="hecho", ref=smf["number"])
    # H08 late time entry Berthier
    mail("H08", ("Guillaume Rey", B.email("dv48")), ["dv06"], "Temps d'août Berthier",
         "Antoine,\n\nJe me rends compte que je n'avais pas saisi mes jours d'août sur Berthier avant de partir en congés. C'est fait ce matin "
         "dans Harvest (6 jours).\n\nGuillaume", when(dt.date(2026, 9, 14), 9, 12), fact="H08", kind="hecho", ref="TRF-2603")
    mail("H08", "dv06", ["dv48"], "", "Merci Guillaume, pas de souci.\n\nAntoine", when(dt.date(2026, 9, 14), 12, 40), fact="H08",
         kind="hecho", ref="TRF-2603")
    # H10 Revermont overrun (internal)
    mail("H10", ("Olivier Perrin", B.email("dv14")), ["dv03"], "Revermont - budget",
         f"Claire,\n\n{B.HECHOS['H10']['fact'].replace('Olivier Perrin signale en interne le ', 'Point sur le ')}. Les deux pistes ajoutées en juillet "
         "pèsent lourd. On en parle au point de demain ?\n\nOlivier", when(dt.date(2026, 10, 13), 21, 3), fact="H10", kind="hecho",
         ref="STR-2605", boxes=[])
    # H11 confidential salary review
    rows = sorted([p for p in B.PEO.values() if p["employee"] == "true" and not p["exit"] and p["grade"] in ("DM", "CS")],
                  key=lambda p: p["name"])
    table = "\n".join(f"- {p['name']} ({p['title']}) : {B.eur(Decimal(p['monthly_gross']), 0)} brut mensuel" for p in rows)
    mail("H11", "dv09", ["dv02", "dv01"], "CONFIDENTIEL - Revue des rémunérations 2027 (DM et seniors)",
         f"Marc, Hélène,\n\nComme demandé, voici la base de la revue des rémunérations 2027 pour les directeurs de mission et les consultants "
         f"seniors (salaires actuels) :\n\n{table}\n\nProposition d'enveloppe : 3,2 % de la masse salariale, avec un rattrapage pour "
         f"deux seniors en dessous du marché. On en parle jeudi.\n\nÉlodie" + sig("dv09"), when(dt.date(2026, 11, 13), 18, 22), cc=["dv07"],
         fact="H11", kind="hecho", conf=True)
    # H12 Rhodanienne LDM signed late
    rh = B.CLI["C14"]
    mail("H12", ("Marion Ducret", rh["contact_email"]), ["dv06"], "LDM signée",
         "Bonjour Antoine,\n\nEnfin ! Voici la lettre de mission signée par notre président. Désolée pour le délai, il était en déplacement.\n\n"
         "Marion Ducret\nDirectrice industrielle\nRhodanienne de Plasturgie", when(dt.date(2026, 10, 2), 16, 55), cc=["dv05"], fact="H12",
         kind="hecho", ref="TRF-2609")
    mail("H12", "dv06", ["compta"], "TR: LDM signée", "Laetitia, LDM Rhodanienne signée, tu peux faire la facture d'acompte de 30 %.\n\nAntoine",
         when(dt.date(2026, 10, 2), 17, 30), fact="H12", kind="hecho", ref="TRF-2609")
    # H14 travel agency statement twice
    vas = [s for s in B.SINV if s["supplier"] == "F03" and s["trap"] == "T12"]
    if vas:
        s0 = vas[0]
        fn, pdf = FOU.FILES.get(s0["id"]) or FOU.build(s0)
        mail("H14", ("Voyages Affaires Saône", "comptabilite@voyages-affaires-saone.fr"), ["compta"], f"Relevé de septembre - facture {s0['number']}",
             "Bonjour,\n\nVeuillez trouver ci-joint notre relevé de septembre. Pour rappel, nos factures vous sont aussi transmises au format "
             "électronique par votre plateforme depuis le 1er septembre.\n\nCordialement,\nService comptabilité\nVoyages Affaires Saône",
             when(dt.date(2026, 10, 1), 8, 12), att=[(fn, pdf, "application/pdf")], fact="H14", kind="hecho", ref=s0["number"])
    # H16 departure
    mail("H16", "dv09", ["dv02", "dv07"], "Départ de Kévin Blanc - solde de tout compte",
         "Bonjour,\n\nKévin Blanc quitte le cabinet ce soir (démission, fin de préavis). Son solde de tout compte comprend l'indemnité "
         "compensatrice de 11,5 jours de congés. Paul récupère son ordinateur et son badge. Laetitia, peux-tu désactiver son accès Harvest ?\n\n"
         "Élodie", when(dt.date(2026, 9, 30), 11, 5), cc=["dv12", "dv57"], fact="H16", kind="hecho", conf=True)


# ------------------------------------------------------------------ noise
NOISE = [
    ("La Lettre du Conseil", "newsletter@lettre-du-conseil.fr", "La Lettre du Conseil - n° {n} : tendances du marché du conseil en régions",
     "Au sommaire cette semaine : le marché du conseil en régions progresse de 6 %, la facturation électronique au 1er septembre, "
     "et notre entretien avec une associée d'un cabinet nantais.\n\nSe désabonner", False),
    ("Club des DAF Rhône-Alpes", "club@dafrhonealpes.fr", "Invitation - petit-déjeuner du Club des DAF : réforme de la facturation électronique",
     "Chère adhérente, cher adhérent,\n\nNous vous invitons à notre prochain petit-déjeuner consacré à la réforme de la facturation "
     "électronique et aux plateformes agréées. Inscription obligatoire.\n\nLe bureau du club", False),
    ("Lyon Entreprises Hebdo", "info@lyon-entreprises-hebdo.fr", "Lyon Entreprises Hebdo - l'actualité économique de la semaine",
     "Les entreprises de la métropole face à la hausse des coûts de l'énergie ; trois levées de fonds lyonnaises ; agenda des salons.", False),
    ("Rhône IT Services", "support@rhone-it.fr", "Maintenance planifiée de la messagerie - nuit de samedi à dimanche",
     "Bonjour,\n\nUne opération de maintenance est prévue cette nuit entre 22 h et 2 h. Des coupures de quelques minutes sont possibles.\n\n"
     "Le support Rhône IT Services", False),
    ("Service Client Livraison", "suivi@colis-express-livraison.com", "Votre colis est en attente - action requise",
     "Votre colis n'a pas pu être livré. Cliquez ici pour reprogrammer la livraison et régler les frais de 1,99 €.", True),
    ("Webinaires Gestion", "events@webinaires-gestion.fr", "Webinaire : piloter la rentabilité d'un cabinet de conseil",
     "Taux d'occupation, taux de réalisation, encours de production : les bonnes pratiques. Jeudi 11 h.", False),
    ("Sécurité Compte", "alerte@securite-messagerie-pro.com", "Votre boîte mail est presque pleine",
     "Votre quota est atteint à 98 %. Validez votre compte sous 24 h pour éviter la suppression de vos messages.", True),
    ("Syndic Presqu'île Gestion", "contact@presquile-gestion.fr", "Immeuble 27 rue de la Charité - intervention ascenseur",
     "Madame, Monsieur,\n\nL'ascenseur sera à l'arrêt mardi matin pour maintenance. Merci de votre compréhension.\n\nLe syndic", False),
]


def noise():
    targets = ["dv02", "dv01", "dv07", "compta", "dv04", "dv06"]
    for k in range(32):
        rr = B.R("noise", k)
        name, addr, subj, body, spam = NOISE[k % len(NOISE)]
        d = B.START + dt.timedelta(days=rr.randint(0, (B.END - B.START).days))
        to = targets[k % len(targets)]
        mail(f"NOISE-{k}", (name, addr), [to], subj.format(n=140 + k), body, when(d, rr.randint(6, 21), rr.randint(0, 59)), kind="ruido",
             spam=spam)


# ------------------------------------------------------------------ write
def placements(m):
    if m["boxes"] is not None and m["boxes"] != []:
        return [(b, FOLD_OUT if box_of(m["frm"]) == b else FOLD_IN) for b in m["boxes"]]
    out = []
    s = box_of(m["frm"])
    if s:
        out.append((s, FOLD_OUT))
    for x in m["to"] + m["cc"]:
        b = box_of(x)
        if b and b != s and b not in [o[0] for o in out]:
            out.append((b, FOLD_SPAM if m["spam"] else FOLD_IN))
    return out


def run():
    MSGS.clear()
    THREADS.clear()
    invoices_sent()
    payment_advices()
    reminders()
    supplier_invoices()
    proposals_and_ldm()
    copil_mails()
    internal()
    facts()
    noise()
    pick = None
    if B.sample():
        pick = set()
        want = ["facture_envoyee", "facture_recue", "relance", "ruido", "avis_paiement", "proposition"]
        for k in want:
            for m in MSGS:
                if m["kind"] == k:
                    pick.add(id(m))
                    break
        for m in MSGS:
            if m["thread"] in ("H01",) or (m["thread"] == "H11"):
                pick.add(id(m))
    boxes = defaultdict(lambda: defaultdict(list))
    rows = []
    n = 0
    for m in sorted(MSGS, key=lambda m: (m["date"], m["thread"], m["n"])):
        if pick is not None and id(m) not in pick:
            continue
        data = D.eml_bytes(frm=fmt(m["frm"]), to=[fmt(t) for t in m["to"]], cc=[fmt(t) for t in m["cc"]] or None, subject=m["subject"],
                           date=m["date"], body=m["body"], msgid=m["msgid"], in_reply_to=m["in_reply_to"],
                           references=m["refs"] or None, attachments=m["att"],
                           headers={**({"X-MS-Has-Attach": "yes"} if m["att"] else {}), "Content-Language": "fr-FR",
                                    **({"Sensitivity": "Company-Confidential"} if m["conf"] else {})})
        pl = placements(m)
        for b, folder in pl:
            boxes[BOXES[b]][folder].append((m["date"], m["subject"], data))
        rows.append(dict(thread=m["thread"], n=m["n"], fecha=m["date"].strftime("%Y-%m-%d %H:%M"), de=who(m["frm"])[1],
                         para="; ".join(who(t)[1] for t in m["to"]), cc="; ".join(who(t)[1] for t in m["cc"]), asunto=m["subject"],
                         adjuntos="|".join(a[0] for a in m["att"]), buzones="|".join(f"{BOXES[b]}/{f}" for b, f in pl),
                         message_id=m["msgid"], tipo=m["kind"], ref=m["ref"], hecho=m["fact"], confidencial=m["conf"]))
    for box, folders in boxes.items():
        for folder, items in folders.items():
            mb = D.Mailbox(B.out("Correo - Outlook", f"{box}@{B.DOMAIN}", folder))
            for d, subj, data in items:
                mb.add(d, subj, data)
            n += mb.write()
            for d, subj, data in items:
                pass
    if not B.sample():
        import csv
        p = os.path.join(B.V, "correos.csv")
        with open(p, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    for root, _, files in os.walk(B.out("Correo - Outlook")):
        for fn in files:
            B.reg(os.path.join(root, fn), "Outlook", "email", nota=os.path.basename(root))
    return n
