"""SharePoint: client files (the only client register), commercial proposals with their versions, lettres de mission
(signed scans, e-signed PDFs, unsigned drafts), avenants, public purchase orders, and deliverables (reports and
steering-committee decks)."""
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Spacer, PageBreak, Table, TableStyle, KeepTogether, CondPageBreak

from . import base as B
from .base import D
from .contenu import C as CONTENT

S = D.styles(10.6, "Helvetica")
S["j"] = ParagraphStyle("spj", parent=S["j"], alignment=TA_JUSTIFY, leading=15.4, spaceAfter=7)
S["li"] = ParagraphStyle("spli", parent=S["j"], leftIndent=6 * mm, firstLineIndent=-4 * mm, spaceAfter=2.5)
S["cov"] = ParagraphStyle("cov", parent=S["h1"], fontSize=24, leading=29, textColor=colors.HexColor(B.TEAL))
S["covs"] = ParagraphStyle("covs", parent=S["n"], fontSize=13, leading=17, textColor=colors.HexColor("#444444"))
ST = D.styles(11, "Times")
ST["j"] = ParagraphStyle("tj", parent=ST["j"], alignment=TA_JUSTIFY, fontSize=11, leading=15, spaceAfter=6)
ST["art"] = ParagraphStyle("tart", parent=ST["j"], fontName="Times-Bold", spaceBefore=5, spaceAfter=2, keepWithNext=1)
ST["li"] = ParagraphStyle("tli", parent=ST["j"], leftIndent=7 * mm, firstLineIndent=-4 * mm, spaceAfter=2)
ST["c"] = ParagraphStyle("tc", parent=ST["j"], alignment=TA_CENTER, fontName="Times-Bold", fontSize=12, leading=15)

SP = "Archivos - SharePoint"
ORD = {"ASS": 0, "DM": 1, "CS": 2, "C": 3, "A": 4}


def J(t, st="j", sty=None):
    return D.P(t, st, sty or S, markup=True)


def esc(s):
    from xml.sax.saxutils import escape
    return escape(D.safe(s))


def bullets(items, sty=None):
    sty = sty or S
    return [J(f"•&nbsp;&nbsp;{esc(x)}", "li", sty) for x in items]


def team_of(m):
    return [t for t in m["team"].split("|") if t]


def rates(m):
    return {"ASS": int(m["rate_ass"]), "DM": int(m["rate_dm"]), "CS": int(m["rate_cs"]), "C": int(m["rate_c"]), "A": int(m["rate_a"])}


def grade_of(pid):
    return B.PEO[pid]["grade"]


def days_split(m, total):
    """Split budgeted days by grade from the team composition (for proposals and LDMs)."""
    team = team_of(m)
    cnt = defaultdict(int)
    for pid in team:
        cnt[grade_of(pid)] += 1
    w = {"ASS": 0.5, "DM": 1.6, "CS": 2.4, "C": 2.6, "A": 2.2}
    tot = sum(w[g] * n for g, n in cnt.items())
    out, acc = {}, 0
    gs = sorted(cnt, key=lambda g: ORD[g])
    for g in gs[:-1]:
        out[g] = int(round(total * w[g] * cnt[g] / tot))
        acc += out[g]
    out[gs[-1]] = total - acc
    return out


def contact_civ(code):
    c = B.CLI[code]
    first = c["contact"].replace("Dr ", "").split(" ")[0]
    fem = first in ("Catherine", "Valérie", "Anne-Sophie", "Françoise", "Marion", "Sylvie", "Agnès", "Karine", "Hélène", "Josiane")
    return ("Madame" if fem else "Monsieur"), fem


# ------------------------------------------------------------------ client files (Word)
def fiche_client(code):
    c = B.CLI[code]
    ms = [m for m in B.MIS.values() if m["client"] == code]
    pub = c["kind"] == "public"
    civ, _ = contact_civ(code)
    rr = B.R("fiche", code)
    upd = max(B.dd(m["ldm_signed"]) for m in ms) + dt.timedelta(days=rr.randint(2, 20))
    upd = min(upd, dt.date(2026, 11, 26))
    blocks = [("h1", f"Fiche client - {c['short'].replace('-', ' ')}"),
              ("meta", f"Dernière mise à jour : {B.fd(upd)} par {B.pname('dv11')} - Pôle {('Stratégie' if c['pole'] == 'STR' else 'Transformation')}"),
              ("h2", "Identité"),
              ("kv", [("Raison sociale", c["legal_name"]), ("Forme juridique", c["form"]), ("SIREN", B.fmt_siren(c["siren"])),
                      ("SIRET (facturation)", B.fmt_siret(c["siret"])), ("N° TVA intracommunautaire", c["tva"]),
                      ("Adresse", f"{c['address']}, {c['cp']} {c['city']}"), ("Secteur", c["sector"])]),
              ("h2", "Contacts"),
              ("table", ["Nom", "Fonction", "Email", "Rôle dans la relation"],
               [[c["contact"], c["contact_role"], c["contact_email"], "Décideur / signataire" if not pub else "Référent du marché"],
                [f"Service comptabilité fournisseurs", "", f"{'factures' if not pub else 'comptabilite'}@{c['contact_email'].split('@')[1]}",
                 "Envoi des factures" if not pub else "Suivi des mandatements"]]),
              ("h2", "Facturation")]
    kv = [("Délai de paiement", f"{c['terms_days']} jours{' fin de mois' if c['terms_end_of_month'] == 'true' else ''}"),
          ("Mode d'envoi des factures", "Dépôt sur Chorus Pro (obligatoire)" if pub else f"Email à {c['contact_email']} et à la comptabilité")]
    if pub:
        kv.append(("SIRET destinataire Chorus Pro", c["siret"]))
        kv.append(("Code service", c["code_service"] or "non requis"))
        eng = [m["engagement"] for m in ms if m["engagement"]]
        kv.append(("N° d'engagement à reporter", ", ".join(eng) if eng else ("obligatoire (voir bon de commande)" if c["engagement_required"] == "true" else "non requis")))
    kv.append(("Compte Pennylane", c["pennylane_aux"]))
    blocks.append(("kv", kv))
    blocks.append(("h2", "Missions"))
    blocks.append(("table", ["Code", "Mission", "Type", "Début", "Fin prévue", "Directeur de mission"],
                   [[m["code"], m["title"], "Forfait" if m["kind"] == "forfait" else "Régie", B.fd(B.dd(m["start"])),
                     B.fd(B.dd(m["end_ldm"])), B.pname(m["dm"])] for m in sorted(ms, key=lambda m: m["start"])]))
    props = [p for p in B.rows_cache("propositions.csv") if p["client"] == code and not p["mission"]]
    if props:
        blocks.append(("h2", "Propositions non retenues"))
        blocks.append(("bullets", [f"{p['title']} ({B.fd(B.dd(p['date']))}) : {p['status']} - {p['note']}" for p in props]))
    blocks.append(("h2", "Notes"))
    notes = {
        "C01": "Relation historique (premier projet en 2019). Décisions validées par le conseil de famille. Après le plan stratégique, phase 2 export en régie.",
        "C04": "Paiements souvent en retard (relancer à J+10). Interlocutrice très disponible.",
        "C11": "Grand compte du pôle Transformation. Tarifs négociés (grille spécifique, voir LDM du 28/04/2026). Facturation à 45 jours fin de mois.",
        "C08": "Petit client, sensible au prix.", "C10": "Coopérative : décisions en conseil d'administration mensuel.",
        "P02": "Marché à bons de commande. Toujours reporter le n° de bon de commande dans Chorus Pro, sinon rejet.",
        "P03": "Validation du service fait parfois longue (élus).", "P06": "Code service obligatoire dans Chorus Pro.",
    }
    blocks.append(("p", notes.get(code, "Relation suivie par le directeur de mission. Aucun point particulier.")))
    p = B.out(SP, "Clients", c["short"], f"Fiche client {c['short'].replace('-', ' ')}.docx")
    D.docx(p, blocks, title=f"Fiche client {c['short']}", author=B.pname("dv11"), when=dt.datetime(upd.year, upd.month, upd.day, 17, 5))
    B.reg(p, "SharePoint", "fiche_client", code, code, "", upd)
    return p


def _rows_cache(name, _c={}):
    if name not in _c:
        _c[name] = B.rows(name)
    return _c[name]


B.rows_cache = _rows_cache


# ------------------------------------------------------------------ proposals
def cover(story, title, sub, client_name, date, conf=True):
    story += [Spacer(1, 45 * mm), D.P(title, S["cov"]), Spacer(1, 4 * mm), D.P(sub, S["covs"]), Spacer(1, 14 * mm),
              D.P(client_name, "h2", S), D.P(B.flong(date), "n", S), Spacer(1, 60 * mm)]
    if conf:
        story.append(D.P("Document confidentiel - propriété de Delorme & Vasseur Conseil. Ne pas diffuser sans accord.", "xs", S))
    story.append(PageBreak())


def proposal(p):
    code = p["mission"] or p["id"]
    m = B.MIS.get(p["mission"])
    k = CONTENT[code]
    cli = B.CLI.get(p["client"])
    cname = cli["legal_name"] if cli else p["prospect"]
    d = B.dd(p["date"])
    author = p["author"]
    story = []
    cover(story, "Proposition d'intervention", p["title"], cname, d)
    story.append(D.P("Sommaire", "h2", S))
    toc = ["1. Notre compréhension du contexte", "2. Enjeux et objectifs", "3. Démarche proposée", "4. Livrables", "5. Calendrier",
           "6. Équipe proposée", "7. Proposition financière", "8. Références", "9. Conditions"]
    story += [D.P(t, "n", S) for t in toc]
    story.append(PageBreak())
    story.append(D.P("1. Notre compréhension du contexte", "h2", S))
    story.append(J(esc(k["ctx"])))
    story.append(J(esc("Nous avons construit cette proposition à partir de nos échanges avec vos équipes et des documents que vous nous avez "
                       "transmis. Elle reflète notre compréhension de vos priorités ; nous l'ajusterons volontiers lors de la réunion de lancement.")))
    story.append(D.P("2. Enjeux et objectifs", "h2", S))
    story.append(D.P("Les enjeux", "h3", S))
    story += bullets(k["enjeux"])
    story.append(D.P("Les objectifs de la mission", "h3", S))
    story += bullets(k["obj"])
    story.append(D.P("3. Démarche proposée", "h2", S))
    story.append(J(esc(f"Nous proposons une démarche en {len(k['phases'])} phases, rythmée par un comité de pilotage à la fin de chacune.")))
    for i, (ph, acts) in enumerate(k["phases"], 1):
        story.append(D.P(f"Phase {i} - {ph}", "h3", S))
        story += bullets(acts)
    story.append(D.P("Modalités d'intervention", "h3", S))
    rr = B.R("propmod", p["id"])
    rows = [["Phase", "Entretiens", "Ateliers", "Livrable intermédiaire", "Instance de validation"]]
    for i, (ph, acts) in enumerate(k["phases"], 1):
        rows.append([ph, str(rr.randint(6, 22)) if i == 1 else str(rr.randint(0, 6)), str(rr.randint(1, 4)),
                     k["livr"][min(i - 1, len(k["livr"]) - 1)], "Comité de pilotage" if i < len(k["phases"]) else "Comité de direction"])
    story.append(D.table(rows, [48 * mm, 20 * mm, 18 * mm, 50 * mm, 34 * mm], font_size=8, S=S, header_bg=B.LIGHT))
    story.append(D.P("Facteurs clés de succès", "h3", S))
    story += bullets(["Un sponsor de direction générale impliqué à chaque comité de pilotage",
                      "La mise à disposition rapide des données (sous dix jours après le lancement)",
                      "Un binôme interne désigné pour assurer la continuité après notre départ",
                      "Une communication interne préparée dès la phase de diagnostic"])
    story.append(D.P("4. Livrables", "h2", S))
    story += bullets(k["livr"])
    story.append(J(esc("Chaque livrable est remis sous forme de rapport (format Word/PDF) et de support de présentation, après une relecture "
                       "par l'associé responsable. Les livrables intermédiaires sont discutés en séance avant leur version finale.")))
    story.append(D.P("Gouvernance proposée", "h3", S))
    rows = [["Instance", "Composition", "Fréquence", "Rôle"],
            ["Comité de pilotage", "Direction générale du client, associé et directeur de mission", "Fin de chaque phase",
             "Valide les orientations et les livrables"],
            ["Comité projet", "Référent client, directeur de mission, consultants", "Hebdomadaire",
             "Suit l'avancement, prépare les comités de pilotage"],
            ["Point d'avancement", "Directeur de mission et référent client", "Bimensuel (30 min)", "Arbitre les sujets opérationnels"]]
    story.append(D.table(rows, [32 * mm, 60 * mm, 30 * mm, 48 * mm], font_size=8, S=S, header_bg=B.LIGHT))
    story.append(D.P("Risques identifiés et parades", "h3", S))
    rows = [["Risque", "Probabilité", "Parade proposée"],
            ["Disponibilité limitée des interlocuteurs", "Moyenne", "Planning des entretiens validé dès le lancement"],
            ["Données incomplètes ou hétérogènes", "Élevée", "Liste des données transmise avant le démarrage, hypothèses documentées"],
            ["Résistance au changement", "Moyenne", "Association des managers aux ateliers, communication régulière"],
            ["Décalage de calendrier", "Faible", "Jalons courts et revue hebdomadaire en comité projet"]]
    story.append(D.table(rows, [55 * mm, 25 * mm, 90 * mm], font_size=8, S=S, header_bg=B.LIGHT))
    story.append(D.P("5. Calendrier", "h2", S))
    if m:
        start, end = B.dd(m["start"]), B.dd(m["end_ldm"])
    else:
        start = d + dt.timedelta(days=28)
        end = start + dt.timedelta(days=7 * (8 + p["budget_days"].__len__() % 6) if False else 7 * 12)
    weeks = max(4, (end - start).days // 7)
    n = len(k["phases"])
    rows = [["Phase", "Début", "Fin", "Durée"]]
    for i, (ph, _) in enumerate(k["phases"]):
        a = start + dt.timedelta(days=7 * (weeks * i // n))
        b = start + dt.timedelta(days=7 * (weeks * (i + 1) // n) - 3)
        rows.append([ph, B.fd(a), B.fd(b), f"{max(1, (weeks * (i + 1) // n) - (weeks * i // n))} semaines"])
    story.append(D.table(rows, [80 * mm, 28 * mm, 28 * mm, 28 * mm], font_size=8.5, S=S, header_bg=B.LIGHT))
    story.append(D.P("6. Équipe proposée", "h2", S))
    team = team_of(m) if m else [author]
    rows = [["Intervenant", "Rôle", "Expérience"]]
    for pid in sorted(team, key=lambda x: ORD.get(grade_of(x), 9)):
        if pid.startswith("ext"):
            rows.append([B.pname(pid), "Expert associé", "Consultant indépendant, plus de 15 ans d'expérience sectorielle"])
            continue
        yrs = 2026 - int(B.PEO[pid]["birth_year"]) - 23
        role = {"ASS": "Associé(e) responsable", "DM": "Directeur(trice) de mission", "CS": "Consultant(e) senior",
                "C": "Consultant(e)", "A": "Analyste"}[grade_of(pid)]
        rows.append([B.pname(pid), role, f"{max(1, yrs)} ans d'expérience en conseil" if grade_of(pid) != "A" else "Diplômé(e) d'école de commerce ou d'ingénieurs"])
    story.append(D.table(rows, [45 * mm, 50 * mm, 75 * mm], font_size=8.5, S=S, header_bg=B.LIGHT))
    story.append(D.P("Présentation des intervenants", "h3", S))
    SECT = {"STR": ["industrie pharmaceutique", "agroalimentaire", "services financiers", "secteur public local", "hôtellerie"],
            "TRF": ["transport et logistique", "industrie manufacturière", "santé", "distribution", "secteur public"]}
    for pid in sorted(team, key=lambda x: ORD.get(grade_of(x), 9)):
        r2 = B.R("cv", pid)
        if pid.startswith("ext"):
            bio = (f"{B.pname(pid)} intervient comme expert associé de Delorme & Vasseur Conseil depuis 2025. Après quinze ans en "
                   f"entreprise et en cabinet, il/elle accompagne des projets de {r2.choice(SECT['TRF'])} et de {r2.choice(SECT['STR'])}.")
        else:
            p_ = B.PEO[pid]
            pole = SECT.get(p_["pole"], SECT["STR"])
            school = r2.choice(["EM Lyon Business School", "Grenoble École de Management", "École Centrale de Lyon", "INSA Lyon",
                                "Sciences Po Lyon", "Université Lyon 3 (master)", "NEOMA", "Mines Saint-Étienne"])
            yrs = 2026 - int(p_["birth_year"]) - 23
            bio = (f"{B.pname(pid)}, {B.grade_label(pid).lower()}, a rejoint le cabinet en {B.dd(p_['entry']).year}. Diplômé(e) de {school}, "
                   f"{'il' if p_['sex'] == 'M' else 'elle'} compte {max(1, yrs)} ans d'expérience, principalement dans les secteurs "
                   f"{r2.choice(pole)} et {r2.choice(pole)}. Interventions récentes : "
                   f"{r2.choice(['plan stratégique', 'diagnostic organisationnel', 'transformation achats', 'PMO de programme', 'business plan', 'due diligence'])}"
                   f" et {r2.choice(['conduite du changement', 'étude de marché', 'lean management', 'schéma directeur', 'analyse financière'])}.")
        story.append(J(esc(bio)))
    story.append(D.P("7. Proposition financière", "h2", S))
    if m:
        rt = rates(m)
    else:
        rt = {"ASS": 2200, "DM": 1650, "CS": 1350, "C": 1050, "A": 780}
    if p["amount_ht"]:
        amount = Decimal(p["amount_ht"])
        days = int(p["budget_days"]) if p["budget_days"] else 40
        split = days_split(m, days) if m else {"ASS": 2, "DM": days // 5, "CS": days * 2 // 5, "C": days - 2 - days // 5 - days * 2 // 5}
        rows = [["Profil", "Jours", "TJM HT", "Montant HT"]]
        tot = Decimal(0)
        for g in sorted(split, key=lambda g: ORD[g]):
            v = Decimal(split[g] * rt[g])
            tot += v
            rows.append([B.GRADE_LABEL[g], str(split[g]), B.eur(rt[g], 0), B.eur(v, 0)])
        rows.append(["Total valorisé", str(sum(split.values())), "", B.eur(tot, 0)])
        if tot != amount:
            rows.append(["Remise commerciale" if tot > amount else "Ajustement", "", "", B.eur(amount - tot, 0)])
        rows.append(["Prix forfaitaire HT", "", "", B.eur(amount, 0)])
        story.append(J(esc(f"Nous vous proposons un prix forfaitaire et non révisable de {B.eur(amount, 0)} HT, établi sur la base de "
                           f"{sum(split.values())} jours d'intervention.")))
        story.append(D.table(rows, [60 * mm, 25 * mm, 35 * mm, 40 * mm], right=(1, 2, 3), font_size=8.5, S=S, bold_rows=(-1,),
                             header_bg=B.LIGHT))
        if m:
            ac = m["acompte_pct"]
            sched = ([f"Acompte de {ac} % à la signature de la lettre de mission"] if ac else []) + \
                    [f"{lab} : {pc} %" for lab, pc in _ms(m)]
            story.append(D.P("Échéancier de facturation", "h3", S))
            story += bullets(sched)
    else:
        est = Decimal(p["budget_days"] or 0)
        story.append(J(esc("Nous vous proposons une intervention en régie, facturée mensuellement sur la base des jours réellement passés, "
                           "selon les taux journaliers ci-dessous (une journée correspond à 8 heures de travail effectif).")))
        rows = [["Profil", "TJM HT"]] + [[B.GRADE_LABEL[g], B.eur(rt[g], 0)] for g in ["ASS", "DM", "CS", "C", "A"]]
        story.append(D.table(rows, [70 * mm, 35 * mm], right=(1,), font_size=8.5, S=S, header_bg=B.LIGHT))
        if p["note"] == "Grille tarifaire standard" or p["version"] == "v1" and p["mission"] == "TRF-2605":
            story.append(J(esc("Tarifs indiqués selon notre grille standard 2026.")))
    if m and m["frais"] == "reel":
        story.append(J(esc("Les frais de déplacement et d'hébergement seront refacturés au réel, sur justificatifs, hors TVA récupérable.")))
    elif m and m["frais"].startswith("forfait"):
        story.append(J(esc(f"Les frais sont facturés forfaitairement à {m['frais'][-1]} % des honoraires.")))
    else:
        story.append(J(esc("Les frais de déplacement dans la région lyonnaise sont inclus dans nos honoraires.")))
    story.append(D.P("8. Références", "h2", S))
    REFS = [("Plan stratégique d'un laboratoire pharmaceutique régional (2025)",
             "Diagnostic, scénarios et plan à 5 ans pour un laboratoire de 300 salariés; recentrage du portefeuille et feuille de route export.",
             "Plan adopté par le conseil; marge opérationnelle +1,8 point en 18 mois."),
            ("Transformation achats d'un groupe de transport (2025)",
             "Cartographie de 70 M€ de dépenses, organisation cible, négociation de 9 catégories.", "Gains de 3,1 M€ en année pleine."),
            ("Projet de territoire d'une communauté de communes de l'Ain (2024)",
             "Diagnostic partagé avec 18 maires, séminaire des élus, programme de 32 actions.", "Projet adopté à l'unanimité en conseil communautaire."),
            ("PMO d'un programme logistique dans la distribution (2024)",
             "PMO de 9 projets (entrepôt, WMS, transport), comités programme mensuels.", "Ouverture de l'entrepôt dans les délais et le budget."),
            ("Réorganisation des admissions d'un hôpital public (2025)",
             "Diagnostic des flux, bureau des admissions unique, préparation de la certification.", "Attente moyenne divisée par deux.")]
    r3 = B.R("refs", p["id"])
    for t, a_, res in r3.sample(REFS, 3):
        story.append(D.P(t, "h3", S))
        story.append(J(esc(f"Démarche : {a_}")))
        story.append(J(esc(f"Résultats : {res}")))
    story.append(D.P("9. Conditions", "h2", S))
    story.append(J(esc(f"Cette proposition est valable 60 jours à compter du {B.fd(d)}. L'intervention sera encadrée par une lettre de mission "
                       "reprenant nos conditions générales d'intervention.")))
    story.append(Spacer(1, 8 * mm))
    story.append(J(esc(f"{B.pname(author)}<br/>{B.grade_label(author)}<br/>{B.email(author)} - {B.EMP['tel']}").replace("&lt;br/&gt;", "<br/>")))
    story.append(PageBreak())
    story.append(D.P("Annexe - Conditions générales d'intervention", "h2", S))
    for i, (t, txt) in enumerate(CG, 1):
        story.append(D.P(f"Article {i} - {t}", "h3", S))
        story.append(J(esc(txt)))
    return D.pdf_bytes(story, title=f"Proposition {p['title']}", author=B.pname(author), creator="Microsoft Word",
                       on_page=lambda cv, doc: B.letterhead(cv, doc, title_right="Proposition d'intervention"),
                       margins=(22, 22, 32, 22), page_numbers="{p}")


def _ms(m):
    out = []
    for part in [x for x in m["milestones"].split("|") if x]:
        lab, rest = part.rsplit(" (", 1)
        pc = rest.split("%")[0]
        out.append((lab, pc))
    return out


PROP_NAMES = {
    "STR-2603": ["Proposition Velcor - Plan stratégique v1.pdf", "DV_Proposition_Velcor_PS2027_v2.pdf"],
    "STR-2605": ["Revermont - proposition diversification v1.pdf", "Revermont - proposition diversification v2 (prix révisé).pdf"],
    "TRF-2605": ["Ferroux - proposition PMO logistique V1.pdf", "Ferroux - proposition PMO logistique - V3 FINAL.pdf"],
    "STR-2609": ["AML_SchemaDirecteur2030_proposition_v1.pdf", "AML_SchemaDirecteur2030_proposition_v2_VF.pdf"],
    "TRF-2604": ["MPP Pilat - Lean usinage - proposition.pdf", "MPP Pilat - Lean usinage - proposition rev B.pdf"],
    "STR-2613": ["Saône-Lumière repositionnement 3 hôtels v1.pdf", "Saône-Lumière repositionnement 3 hôtels v2 final.pdf"],
    "TRF-2611": ["Proposition Ferroux organisation magasins.pdf", "Proposition Ferroux organisation magasins v2.pdf"],
}


def _cut(t, k):
    out = ""
    for w in t.split():
        if len(out) + len(w) + 1 > k:
            break
        out = (out + " " + w).strip()
    return out.rstrip(" -")


def prop_filename(p):
    code = p["mission"]
    if code in PROP_NAMES:
        return PROP_NAMES[code][0 if p["version"] == "v1" else 1]
    cli = B.CLI.get(p["client"])
    short = cli["short"] if cli else p["prospect"]
    rr = B.R("pfn", p["id"])
    d = B.dd(p["date"])
    pats = [f"Proposition {short} - {p['title']}.pdf", f"{d.strftime('%Y%m%d')}_Proposition_{short.replace(' ', '')}.pdf",
            f"PC {short} {d.strftime('%m-%Y')}.pdf", f"Offre {short} - {_cut(p['title'], 40)}.pdf",
            f"Proposition d'intervention {short}.pdf"]
    if cli and cli["kind"] == "public":
        pats = [f"Offre technique et financière - {short}.pdf", f"Mémoire technique {short}.pdf"]
    return D.fname(rr.choice(pats), 110) if rr.choice(pats).endswith(".pdf") else rr.choice(pats)


# ------------------------------------------------------------------ lettres de mission
CG = [
    ("Objet", "Les présentes conditions générales régissent les prestations de conseil réalisées par Delorme & Vasseur Conseil (le "
              "« Cabinet ») pour le compte du client désigné dans la lettre de mission (le « Client »). Elles forment avec la lettre de mission "
              "un ensemble contractuel indivisible ; en cas de contradiction, la lettre de mission prévaut."),
    ("Nature des obligations", "Le Cabinet est tenu à une obligation de moyens. Il s'engage à mettre en oeuvre les compétences et les "
                               "diligences d'un professionnel du conseil. Les décisions prises sur la base de ses recommandations relèvent "
                               "de la seule responsabilité du Client."),
    ("Obligations du Client", "Le Client s'engage à communiquer en temps utile les informations et documents nécessaires, à rendre "
                              "disponibles les interlocuteurs désignés et à valider les livrables dans un délai de dix jours ouvrés. "
                              "À défaut de remarque dans ce délai, les livrables sont réputés acceptés."),
    ("Modification du périmètre", "Toute modification du périmètre, du calendrier ou du nombre de jours prévu fait l'objet d'un avenant "
                                  "écrit signé par les deux parties avant sa mise en oeuvre. Les travaux réalisés au-delà du budget de jours "
                                  "d'un forfait sans avenant restent à la charge du Cabinet, sauf accord écrit du Client."),
    ("Honoraires et facturation", "Les honoraires sont exprimés hors taxes et majorés de la TVA au taux en vigueur. En régie, les temps "
                                  "sont décomptés sur la base de 8 heures par jour et facturés mensuellement à terme échu, avec le détail "
                                  "des temps. Les factures sont émises au format électronique (Factur-X) ou déposées sur Chorus Pro pour les "
                                  "entités publiques."),
    ("Conditions de paiement", "Les factures sont payables par virement au délai prévu dans la lettre de mission, sans escompte. Tout retard "
                               "entraîne de plein droit des pénalités au taux de trois fois le taux d'intérêt légal et une indemnité "
                               "forfaitaire de 40 € pour frais de recouvrement (articles L. 441-10 et D. 441-5 du Code de commerce). "
                               "Le Cabinet peut suspendre ses travaux en cas de retard de paiement supérieur à trente jours."),
    ("Confidentialité", "Chaque partie s'engage à garder confidentielles les informations de l'autre partie dont elle a connaissance "
                        "à l'occasion de la mission, pendant la mission et cinq ans après son terme."),
    ("Propriété intellectuelle", "Les livrables deviennent la propriété du Client après paiement intégral des honoraires. Le Cabinet conserve "
                                 "la propriété de ses méthodes, outils et savoir-faire, et peut citer le Client comme référence, sauf "
                                 "opposition écrite de celui-ci."),
    ("Responsabilité", "La responsabilité du Cabinet, toutes causes confondues, est limitée au montant des honoraires perçus au titre de "
                       "la mission. Le Cabinet n'est pas responsable des préjudices indirects. Il est assuré en responsabilité civile "
                       "professionnelle auprès d'une compagnie notoirement solvable."),
    ("Non-sollicitation", "Le Client s'interdit de solliciter ou d'engager tout collaborateur du Cabinet ayant participé à la mission, "
                          "pendant la mission et douze mois après son terme, sauf accord écrit du Cabinet."),
    ("Données personnelles", "Chaque partie respecte la réglementation applicable en matière de données personnelles (RGPD). Le Cabinet "
                             "ne traite les données du Client que pour les besoins de la mission."),
    ("Résiliation", "Chaque partie peut résilier la mission par lettre recommandée avec un préavis de trente jours. Les travaux réalisés "
                    "jusqu'à la date d'effet de la résiliation sont facturés au prorata ou au temps passé."),
    ("Durée", "La mission prend fin à la date indiquée dans la lettre de mission. Toute prolongation fait l'objet d'un avenant."),
    ("Droit applicable et litiges", "Les présentes sont soumises au droit français. À défaut d'accord amiable, tout litige relève de la "
                                    "compétence exclusive du Tribunal de commerce de Lyon."),
]
SIGNER = {"C01": ("Bertrand Lacombe", "Directeur général délégué"), "C02": ("Catherine Berthier", "Directrice générale"),
          "C03": ("Jean-Luc Faverjon", "Président"), "C04": ("Valérie Desgranges", "Directrice générale"),
          "C05": ("Gilles Perraud", "Directeur"), "C06": ("Anne-Sophie Mabire", "Directrice des opérations"),
          "C07": ("Raphaël Toussaint", "Président"), "C08": ("Françoise Ollier", "Directrice générale"),
          "C09": ("Dr Pierre-Yves Gaillard", "Directeur"), "C10": ("Bernard Chanrion", "Président du conseil d'administration"),
          "C11": ("Laurent Ferroux", "Directeur général"), "C12": ("Damien Collomb", "Directeur général"),
          "C13": ("Hervé Morel", "Président"), "C14": ("Thierry Ducret", "Président"), "C15": ("Philippe Garnier-Revol", "Directeur général")}
ESIGN = {"STR-2603", "STR-2606", "STR-2609", "TRF-2610", "STR-2610", "TRF-2605"}
END_ORIG = {"TRF-2604": dt.date(2026, 8, 31), "TRF-2605": dt.date(2026, 12, 31)}
AVENANTS = [  # mission, n, date, object
    ("TRF-2604", 1, dt.date(2026, 7, 20), "Prolongation de la mission jusqu'au 30 septembre 2026, sans modification du prix forfaitaire, "
                                          "pour tenir compte de la fermeture estivale de l'atelier du 3 au 21 août."),
    ("TRF-2607", 1, dt.date(2026, 8, 28), "Renfort de l'équipe par un(e) consultant(e) à compter du 1er septembre 2026, aux taux journaliers "
                                          "de la lettre de mission ; budget estimatif porté de 390 000 € HT à 460 000 € HT."),
    ("TRF-2605", 1, dt.date(2026, 9, 15), "Prolongation de la mission jusqu'au 31 mars 2027 (basculement de l'entrepôt reporté) ; extension "
                                          "du périmètre au plan de basculement des magasins de la vague 2 ; taux journaliers inchangés."),
]


def ldm(code, signed=True):
    m = B.MIS[code]
    c = B.CLI[m["client"]]
    k = CONTENT[code]
    d = B.dd(m["ldm_signed"])
    civ, fem = contact_civ(m["client"])
    signer, srole = SIGNER[m["client"]]
    end = END_ORIG.get(code, B.dd(m["end_ldm"]))
    partner = m["partner"]
    story = [Spacer(1, 2 * mm), D.P(f"Lyon, le {B.flong(d - dt.timedelta(days=2))}", "r", ST), Spacer(1, 4 * mm)]
    story += [D.P(c["legal_name"], "b", ST),
              D.P(f"À l'attention de {('Madame' if signer.split()[0] in ('Catherine', 'Valérie', 'Anne-Sophie', 'Françoise') else 'Monsieur')} {signer}", "n", ST),
              D.P(srole, "n", ST), D.P(c["address"], "n", ST), D.P(f"{c['cp']} {c['city']}", "n", ST), Spacer(1, 6 * mm)]
    story.append(J(f"<b>Objet : lettre de mission - {esc(m['title'])}</b><br/>Réf. : {code}", "j", ST))
    sal = "Madame" if signer.split()[0] in ("Catherine", "Valérie", "Anne-Sophie", "Françoise") else "Monsieur"
    story.append(J(esc(f"{sal},"), "j", ST))
    story.append(J(esc(f"Nous vous remercions de la confiance que vous nous témoignez. La présente lettre a pour objet de préciser la nature, "
                       f"l'étendue et les conditions de notre intervention, à la suite de notre proposition et de nos échanges."), "j", ST))
    secs = []
    secs.append(("1. Contexte et objectifs", [k["ctx"], "Les objectifs de la mission sont les suivants :"], k["obj"]))
    acts = []
    for i, (ph, a) in enumerate(k["phases"], 1):
        acts.append(f"Phase {i} - {ph} : " + "; ".join(x[0].lower() + x[1:] for x in a) + ".")
    secs.append(("2. Périmètre et démarche", ["Notre intervention se déroulera selon les phases suivantes :"], acts))
    secs.append(("3. Livrables", ["Nous remettrons les livrables suivants, présentés en comité de pilotage :"], k["livr"]))
    for title, paras, items in secs:
        story.append(D.P(title, "art", ST))
        for t in paras:
            story.append(J(esc(t), "j", ST))
        story += [J(f"-&nbsp;&nbsp;{esc(x)}", "li", ST) for x in items]
    story.append(D.P("4. Équipe et gouvernance", "art", ST))
    team = sorted(team_of(m), key=lambda x: ORD.get(grade_of(x), 9))
    rows = [["Intervenant", "Fonction"]]
    for pid in team:
        rows.append([B.pname(pid), "Expert associé (consultant indépendant)" if pid.startswith("ext") else B.grade_label(pid)])
    story.append(D.table(rows, [70 * mm, 80 * mm], font_size=9, S=ST))
    story.append(J(esc(f"La mission est placée sous la responsabilité de {B.pname(partner)}, {B.grade_label(partner).lower()}, et dirigée par "
                       f"{B.pname(m['dm'])}. Un comité de pilotage réunira votre direction et notre équipe à la fin de chaque phase. "
                       f"La composition de l'équipe pourra évoluer en fonction des besoins, à profil équivalent."), "j", ST))
    story.append(D.P("5. Calendrier", "art", ST))
    story.append(J(esc(f"La mission débutera le {B.flong(B.dd(m['start']))} et s'achèvera au plus tard le {B.flong(end)}."), "j", ST))
    story.append(D.P("6. Honoraires", "art", ST))
    rt = rates(m)
    if m["kind"] == "forfait":
        amt = Decimal(m["forfait_ht"])
        days = int(m["budget_days"])
        story.append(J(esc(f"Nos honoraires sont fixés forfaitairement à {B.eur(amt, 0)} HT ({lettres(int(amt))} euros hors taxes), "
                           f"soit {B.eur(amt * Decimal('1.2'), 0)} TTC. Ce forfait a été établi sur la base d'un budget de {days} jours "
                           f"d'intervention, répartis comme suit :"), "j", ST))
        split = days_split(m, days)
        rows = [["Profil", "Jours", "Taux journalier HT"]] + [[B.GRADE_LABEL[g], str(split[g]), B.eur(rt[g], 0)]
                                                              for g in sorted(split, key=lambda g: ORD[g])]
        rows.append(["Total", str(days), ""])
        story.append(D.table(rows, [70 * mm, 25 * mm, 45 * mm], right=(1, 2), font_size=9, S=ST))
        story.append(J(esc("Tout dépassement de ce budget qui résulterait d'une modification du périmètre à votre demande fera l'objet "
                           "d'un avenant préalable."), "j", ST))
    else:
        story.append(J(esc("Notre intervention est réalisée en régie. Les honoraires sont calculés sur la base des jours effectivement "
                           "passés, décomptés à partir de notre outil de suivi des temps (une journée correspondant à 8 heures), aux taux "
                           "journaliers suivants :"), "j", ST))
        rows = [["Profil", "Taux journalier HT"]] + [[B.GRADE_LABEL[g], B.eur(rt[g], 0)] for g in ["ASS", "DM", "CS", "C", "A"]]
        story.append(D.table(rows, [70 * mm, 45 * mm], right=(1,), font_size=9, S=ST))
        if code == "TRF-2605":
            story.append(J(esc("Ces taux, négociés pour la durée du programme, dérogent à notre grille standard 2026."), "j", ST))
        est = sum(Decimal(e["amount"]) for e in B.TE if e["project"] == code and e["billable"] == "true")
        est = (est * Decimal("0.9") / 10000).quantize(Decimal("1"), ROUND_HALF_UP) * 10000 if code != "TRF-2607" else Decimal("390000")
        story.append(J(esc(f"À titre indicatif, le budget est estimé à {B.eur(est, 0)} HT sur la durée de la mission."), "j", ST))
    story.append(D.P("7. Frais", "art", ST))
    story.append(J(esc({"reel": "Les frais de déplacement, d'hébergement et de restauration engagés pour les besoins de la mission sont refacturés "
                                "au réel, hors TVA récupérable, avec un relevé détaillé joint à chaque facture.",
                        "forfait4": "Les frais sont facturés forfaitairement à 4 % des honoraires, sur chaque facture.",
                        "forfait5": "Les frais sont facturés forfaitairement à 5 % des honoraires, sur chaque facture.",
                        "inclus": "Les frais de déplacement sont inclus dans les honoraires."}[m["frais"]]), "j", ST))
    story.append(D.P("8. Facturation et règlement", "art", ST))
    if m["kind"] == "forfait":
        sched = ([f"{m['acompte_pct']} % à la signature de la présente lettre de mission (facture d'acompte)"] if m["acompte_pct"] else [])
        sched += [f"{pc} % à l'issue de l'étape « {lab} »" for lab, pc in _ms(m)]
        story.append(J(esc("Les honoraires seront facturés selon l'échéancier suivant ; la facture de solde mentionnera les montants déjà "
                           "facturés en déduction :"), "j", ST))
        story += [J(f"-&nbsp;&nbsp;{esc(x)}", "li", ST) for x in sched]
    else:
        story.append(J(esc("Les honoraires sont facturés mensuellement, au début du mois suivant, avec le détail des temps par intervenant."), "j", ST))
    terms = f"{c['terms_days']} jours{' fin de mois' if c['terms_end_of_month'] == 'true' else ' à compter de la date de facture'}"
    story.append(J(esc(f"Les factures sont payables par virement à {terms}, sans escompte. Elles vous seront adressées au format électronique "
                       f"Factur-X à l'adresse {c['contact_email'].split('@')[0]}@... indiquée par vos services. Pénalités de retard : trois fois le taux "
                       f"d'intérêt légal ; indemnité forfaitaire pour frais de recouvrement : 40 €.").replace("@... indiquée par vos services",
                                                                                                        f"@{c['domain']}"), "j", ST))
    story.append(J(esc("Nos conditions générales d'intervention, jointes en annexe, font partie intégrante de la présente lettre de mission."), "j", ST))
    story.append(J(esc(f"Nous vous remercions de bien vouloir nous retourner un exemplaire de cette lettre revêtu de votre signature, précédée de "
                       f"la mention « Bon pour accord ». Nous vous prions d'agréer, {sal}, l'expression de nos salutations distinguées."), "j", ST))
    story.append(Spacer(1, 6 * mm))
    left = [D.P("Pour Delorme & Vasseur Conseil", "b", ST), D.P(f"{B.pname(partner)}, {B.grade_label(partner).lower()}", "n", ST)]
    right = [D.P(f"Pour {c['legal_name']}", "b", ST), D.P(f"{signer}, {srole}", "n", ST)]
    if signed:
        sd = d
        left.append(D.Signature(f"sig-{partner}", w=40 * mm))
        right += [D.P(f"« Bon pour accord » - le {B.fd(sd)}", "s", ST), D.Signature(f"sig-{signer}", w=40 * mm, color="#202060")]
    else:
        left.append(Spacer(1, 16 * mm))
        right.append(Spacer(1, 16 * mm))
    story.append(KeepTogether(Table([[left, right]], colWidths=[85 * mm, 85 * mm])))
    story.append(PageBreak())
    story.append(D.P("ANNEXE 1 - PLANNING PRÉVISIONNEL", "c", ST))
    st0, n_ph = B.dd(m["start"]), len(k["phases"])
    tot_w = max(4, (end - st0).days // 7)
    rows = [["Phase", "Début", "Fin", "Jalon"]]
    for i, (ph, _) in enumerate(k["phases"]):
        a_ = st0 + dt.timedelta(days=7 * (tot_w * i // n_ph))
        b_ = st0 + dt.timedelta(days=7 * (tot_w * (i + 1) // n_ph) - 3)
        rows.append([ph, B.fd(a_), B.fd(min(b_, end)), "Comité de pilotage" if i < n_ph - 1 else "Restitution finale"])
    story.append(D.table(rows, [70 * mm, 28 * mm, 28 * mm, 42 * mm], font_size=9, S=ST))
    story.append(Spacer(1, 8 * mm))
    story.append(D.P("ANNEXE 2 - CONDITIONS GÉNÉRALES D'INTERVENTION", "c", ST))
    story.append(D.P("Version du 1er janvier 2026", "c", ST))
    for i, (t, txt) in enumerate(CG, 1):
        story.append(D.P(f"Article {i} - {t}", "art", ST))
        story.append(J(esc(txt), "j", ST))
    return story


def lettres(n):
    U = ["zéro", "un", "deux", "trois", "quatre", "cinq", "six", "sept", "huit", "neuf", "dix", "onze", "douze", "treize", "quatorze",
         "quinze", "seize", "dix-sept", "dix-huit", "dix-neuf"]
    T = {2: "vingt", 3: "trente", 4: "quarante", 5: "cinquante", 6: "soixante"}

    def lt100(x):
        if x < 20:
            return U[x]
        t, u = divmod(x, 10)
        if t in (7, 9):
            base = "soixante" if t == 7 else "quatre-vingt"
            return base + ("-et-" if x == 71 else "-") + U[10 + u]
        if t == 8:
            return "quatre-vingt" + ("s" if u == 0 else "-" + U[u])
        return T[t] + ("" if u == 0 else ("-et-un" if u == 1 else "-" + U[u]))

    def lt1000(x):
        c, r = divmod(x, 100)
        s = "" if c == 0 else ("cent" if c == 1 else U[c] + "-cent" + ("s" if r == 0 else ""))
        if r:
            s = (s + "-" if s else "") + lt100(r)
        return s

    mi, r = divmod(n, 1000)
    out = ""
    if mi:
        out = "mille" if mi == 1 else lt1000(mi) + "-mille"
    if r:
        out = (out + "-" if out else "") + lt1000(r)
    return out or "zéro"


def esign_page(code, d, signers):
    rr = B.R("esign", code)
    tid = f"{rr.randint(10**7, 10**8 - 1):x}-{rr.randint(1000, 9999)}-{rr.randint(1000, 9999)}"
    story = [D.P("Certificat de preuve de signature électronique", "h2", S),
             D.P("Signature électronique avancée - règlement (UE) n° 910/2014 (eIDAS)", "s", S), Spacer(1, 3 * mm),
             D.kv_table([("Identifiant de la transaction", tid), ("Document", f"Lettre de mission {code}"),
                         ("Empreinte SHA-256 du document", B.D.h(code, "doc", n=32) + B.D.h(code, "doc2", n=32))],
                        [55 * mm, 115 * mm], S=S, grid=True)]
    rows = [["Signataire", "Email", "Méthode", "Horodatage"]]
    t0 = dt.datetime(d.year, d.month, d.day, 9 + rr.randint(0, 3), rr.randint(0, 59))
    for i, (name, mail) in enumerate(signers):
        t = t0 + dt.timedelta(minutes=rr.randint(20, 300) * i)
        rows.append([name, mail, "Code à usage unique (SMS)", t.strftime("%d/%m/%Y %H:%M:%S") + " (UTC+02:00)"])
    story.append(Spacer(1, 3 * mm))
    story.append(D.table(rows, [40 * mm, 55 * mm, 40 * mm, 35 * mm], font_size=7.5, S=S))
    return story


def bon_commande(code, ref, d, amount, label):
    m = B.MIS[code]
    c = B.CLI[m["client"]]
    rr = B.R("bc", ref)
    Sx = D.styles(9, "Helvetica")
    story = [D.P(c["legal_name"].upper(), "h2", Sx), D.P(f"{c['address']} - {c['cp']} {c['city']} - SIRET {B.fmt_siret(c['siret'])}", "s", Sx),
             Spacer(1, 8 * mm), D.P(f"BON DE COMMANDE N° {ref}", "h1", Sx), D.P(f"Date : {B.fd(d)}", "n", Sx), Spacer(1, 4 * mm),
             D.kv_table([("Fournisseur", f"DELORME & VASSEUR CONSEIL - SIRET {B.fmt_siret(B.EMP['siret'])}"),
                         ("Objet", label), ("Marché", f"Marché à procédure adaptée n° {d.year}-{rr.randint(10, 99)}"),
                         ("Imputation budgétaire", rr.choice(["Chapitre 011 - compte 6226 (honoraires)", "Compte 6228 - divers",
                                                              "Titre 3 - compte 6226"])),
                         ("Service destinataire", (c["code_service"] or "Direction générale") + " - à reporter dans Chorus Pro"),
                         ("Montant maximum HT", B.eur(amount)), ("TVA 20 %", B.eur(amount * Decimal("0.2"))),
                         ("Montant maximum TTC", B.eur(amount * Decimal("1.2")))], [50 * mm, 120 * mm], S=Sx, grid=True),
             Spacer(1, 4 * mm),
             D.P("Les factures doivent obligatoirement être déposées sur Chorus Pro et mentionner le numéro du présent bon de commande "
                 "(numéro d'engagement)" + (f" et le code service {c['code_service']}" if c["code_service"] else "") + ". "
                 "Toute facture ne comportant pas ces mentions sera rejetée.", "n", Sx),
             Spacer(1, 10 * mm), D.P("L'ordonnateur,", "n", Sx), D.Signature(f"ord-{ref}", w=38 * mm), D.P(c["contact"] + ", " + c["contact_role"], "s", Sx)]
    return story


# ------------------------------------------------------------------ deliverables
def report(code, title, d, kind="rapport"):
    m = B.MIS[code]
    c = B.CLI[m["client"]]
    k = CONTENT[code]
    rr = B.R("rep", code, title)
    story = []
    cover(story, title, m["title"], c["legal_name"], d)
    story.append(D.P("Sommaire", "h2", S))
    for t in ["Synthèse", "1. Rappel du contexte et des objectifs", "2. Démarche suivie", "3. Constats", "4. Recommandations",
              "5. Feuille de route", "Annexe - Personnes rencontrées"]:
        story.append(D.P(t, "n", S))
    story.append(PageBreak())
    story.append(D.P("Synthèse", "h2", S))
    story.append(J(esc(f"Ce document présente les résultats de nos travaux au {B.flong(d)}. Il a été établi à partir de "
                       f"{rr.randint(14, 38)} entretiens, de {rr.randint(3, 9)} ateliers et de l'analyse des données transmises par vos équipes.")))
    story += bullets([x for x in k.get("constats", [])[:3]] + [x for x in k.get("reco", [])[:2]])
    story.append(PageBreak())
    story.append(D.P("1. Rappel du contexte et des objectifs", "h2", S))
    story.append(J(esc(k["ctx"])))
    story += bullets(k["obj"])
    story.append(PageBreak())
    story.append(D.P("2. Démarche suivie", "h2", S))
    for i, (ph, acts) in enumerate(k["phases"], 1):
        story.append(D.P(f"Phase {i} - {ph}", "h3", S))
        story.append(J(esc("Activités réalisées : " + "; ".join(a[0].lower() + a[1:] for a in acts) + ".")))
    story.append(D.P("Calendrier des travaux", "h3", S))
    rows = [["Date", "Étape", "Participants"]]
    st0 = B.dd(m["start"])
    span = max(10, (d - st0).days)
    for j, lab in enumerate(["Réunion de lancement", "Fin des entretiens", "Atelier n° 1", "Atelier n° 2", "Comité de pilotage intermédiaire",
                             "Atelier de restitution"]):
        dj = st0 + dt.timedelta(days=int(span * (j + 0.3) / 6))
        rows.append([B.fd(dj), lab, rr.choice(["Direction générale et comité de direction", "Managers opérationnels", "Équipe projet client",
                                               "Référents métiers"])])
    story.append(D.table(rows, [25 * mm, 70 * mm, 75 * mm], font_size=8.5, S=S, header_bg=B.LIGHT))
    story.append(D.P("Synthèse des entretiens par thème", "h3", S))
    n_int = rr.randint(14, 38)
    rows = [["Thème", "Perçu comme satisfaisant", "À améliorer", "Critique"]]
    for th in k["enjeux"]:
        a_ = rr.randint(1, n_int // 3)
        b_ = rr.randint(n_int // 4, n_int // 2)
        rows.append([th, str(a_), str(b_), str(max(0, n_int - a_ - b_))])
    story.append(D.table(rows, [90 * mm, 28 * mm, 26 * mm, 26 * mm], right=(1, 2, 3), font_size=8.5, S=S, header_bg=B.LIGHT))
    story.append(J(esc(f"Lecture : sur {n_int} personnes interrogées, la répartition indique la perception de chaque thème. Les verbatims ci-dessous "
                       "sont anonymisés.")))
    VERB = ["« On a les données, mais personne ne les regarde ensemble. »", "« Les priorités changent tous les trois mois. »",
            "« Le sujet est connu depuis longtemps, il manque une décision. »", "« Les équipes sont prêtes à bouger si on leur explique pourquoi. »",
            "« On travaille beaucoup dans l'urgence. »", "« Les outils ne se parlent pas. »"]
    story += bullets(rr.sample(VERB, 4))
    story.append(PageBreak())
    story.append(D.P("3. Constats", "h2", S))
    TPL = ["{c}. Ce constat ressort de l'analyse des données et a été confirmé lors des entretiens avec les responsables concernés.",
           "{c}. Les équipes en ont conscience, mais aucune action structurée n'a encore été engagée.",
           "{c}. C'est l'un des principaux leviers identifiés ; il conditionne plusieurs recommandations de ce rapport.",
           "{c}. Cette situation est comparable à celle observée chez des acteurs de taille similaire, mais elle s'est dégradée depuis deux ans."]
    CONS = ["Si rien n'est fait, l'écart avec les acteurs comparables continuera de se creuser au cours des deux prochaines années.",
            "Cette situation pèse directement sur la rentabilité et mobilise des ressources qui pourraient être consacrées au développement.",
            "Elle complique aussi la lecture de la performance par la direction et retarde les décisions.",
            "Les équipes rencontrées partagent largement ce diagnostic, ce qui facilitera la mise en oeuvre des actions proposées."]
    for i, cst in enumerate(k.get("constats", []), 1):
        story.append(D.P(f"Constat {i}", "h3", S))
        story.append(J(esc(TPL[(i + len(code)) % len(TPL)].format(c=cst))))
        AN = ["Analyse : l'écart s'explique d'abord par l'organisation actuelle, construite par strates successives au fil de la croissance.",
              "Analyse : deux facteurs dominent, l'absence de pilotage consolidé et des règles de gestion qui diffèrent d'un site à l'autre.",
              "Analyse : le phénomène est concentré sur un petit nombre de cas, ce qui permet d'agir vite avec un effort limité.",
              "Analyse : les données disponibles ne permettaient pas jusqu'ici de mesurer ce point ; nous avons reconstitué l'historique sur trois ans.",
              "Analyse : la situation résulte d'arbitrages passés cohérents à l'époque, mais que l'évolution du marché a rendus coûteux.",
              "Analyse : les comparaisons avec des organisations de taille similaire montrent un écart significatif, confirmé par les entretiens."]
        story.append(J(esc(AN[(i * 2 + len(code) + len(title)) % len(AN)])))
        story.append(J(esc("Conséquences : " + CONS[(i + len(code)) % len(CONS)])))
    story.append(PageBreak())
    story.append(D.P("4. Recommandations", "h2", S))
    rows = [["#", "Recommandation", "Priorité", "Porteur"]]
    for i, r in enumerate(k.get("reco", []), 1):
        rows.append([str(i), r, ["Haute", "Haute", "Moyenne", "Moyenne", "Basse"][min(i - 1, 4)],
                     rr.choice(["Direction générale", "DAF", "Direction des opérations", "Direction commerciale", "Comité de direction"])])
    story.append(D.table(rows, [8 * mm, 110 * mm, 20 * mm, 32 * mm], font_size=8.5, S=S, header_bg=B.LIGHT))
    for i, r in enumerate(k.get("reco", []), 1):
        story.append(CondPageBreak(45 * mm))
        story.append(D.P(f"Recommandation {i} - {r}", "h3", S))
        story.append(D.kv_table([("Description", r + ", selon les modalités détaillées avec les équipes lors des ateliers."),
                                 ("Bénéfices attendus", rr.choice(["Amélioration de la marge et de la visibilité", "Réduction des délais et des coûts",
                                                                   "Meilleure qualité de service", "Sécurisation de la trajectoire"])),
                                 ("Prérequis", rr.choice(["Désignation d'un responsable et d'un budget", "Validation par le comité de direction",
                                                          "Disponibilité des données", "Accord des instances représentatives"])),
                                 ("Risques", rr.choice(["Charge des équipes pendant la mise en oeuvre", "Dépendance à un prestataire",
                                                        "Adhésion des managers intermédiaires"])),
                                 ("Calendrier", f"Lancement {rr.choice(['immédiat', 'au trimestre suivant', 'après validation budgétaire'])}")],
                                [35 * mm, 135 * mm], font_size=8.5, S=S, grid=True))
    story.append(PageBreak())
    story.append(D.P("5. Feuille de route", "h2", S))
    rows = [["Action", "Échéance", "Indicateur"]]
    for i, r in enumerate(k.get("reco", []), 1):
        q = (d.month - 1) // 3 + 1 + i
        rows.append([r, f"T{(q - 1) % 4 + 1} {d.year + (q - 1) // 4}", rr.choice(["Taux d'avancement", "Gain réalisé", "Délai moyen",
                                                                               "Taux de service", "Marge"])])
    story.append(D.table(rows, [110 * mm, 25 * mm, 35 * mm], font_size=8.5, S=S, header_bg=B.LIGHT))
    story.append(PageBreak())
    story.append(D.P("Annexe - Personnes rencontrées", "h2", S))
    from comun import AR_FIRST_F  # noqa: F401 (pool not used; French names below)
    FIRST = ["Isabelle", "Nicolas", "Sandrine", "Frédéric", "Christophe", "Véronique", "Sébastien", "Delphine", "Olivier", "Laurence",
             "Jérôme", "Céline", "Pascal", "Émilie", "Arnaud", "Nathalie", "Fabrice", "Stéphanie", "Ludovic", "Aurélie"]
    LAST = ["Girard", "Bonnet", "Dupuis", "Chevallier", "Renaud", "Perret", "Collet", "Brun", "Morin", "Rolland", "Barbier",
            "Gautier", "Fabre", "Michaud", "Ferrand", "Blanchard", "Lacroix", "Charpentier", "Poulain", "Vasseur"]
    ROLES = ["Directeur financier", "Responsable des opérations", "Contrôleuse de gestion", "Responsable qualité", "Directrice commerciale",
             "Chef de service", "Responsable RH", "Directeur technique", "Responsable logistique", "Chargée de mission"]
    rows = [["Nom", "Fonction", "Date"]]
    rows.append([c["contact"], c["contact_role"], B.fd(B.dd(m["start"]) + dt.timedelta(days=2))])
    for i in range(rr.randint(8, 14)):
        rows.append([f"{rr.choice(FIRST)} {rr.choice(LAST)}", rr.choice(ROLES),
                     B.fd(B.dd(m["start"]) + dt.timedelta(days=rr.randint(3, max(4, (d - B.dd(m['start'])).days))))])
    story.append(D.table(rows, [60 * mm, 70 * mm, 30 * mm], font_size=8.5, S=S, header_bg=B.LIGHT))
    return D.pdf_bytes(story, title=title, author=B.pname(m["dm"]), creator="Microsoft Word",
                       on_page=lambda cv, doc: B.letterhead(cv, doc, title_right=f"{c['short']} - {title}"),
                       margins=(22, 22, 32, 22), page_numbers="{p}")


class Slide:
    pass


def copil_deck(r):
    code = r["mission"]
    m = B.MIS[code]
    c = B.CLI[m["client"]]
    k = CONTENT[code]
    d = B.dd(r["date"])
    rr = B.R("deck", r["id"])
    Sd = D.styles(13, "Helvetica")
    Sd["h1"] = ParagraphStyle("dh1", parent=Sd["h1"], fontSize=24, leading=29, textColor=colors.HexColor(B.TEAL))
    Sd["t"] = ParagraphStyle("dt", parent=Sd["h1"], fontSize=19, leading=23, textColor=colors.HexColor(B.TEAL), spaceAfter=10)
    Sd["li"] = ParagraphStyle("dli", parent=Sd["n"], fontSize=13, leading=18, leftIndent=8 * mm, firstLineIndent=-5 * mm, spaceAfter=5)

    def slide(title, items=None, table=None):
        out = [D.P(title, Sd["t"])]
        for it in items or []:
            out.append(D.P(f"•&nbsp;&nbsp;{esc(it)}", Sd["li"], markup=True))
        if table:
            out.append(table)
        out.append(PageBreak())
        return out

    n_copil = sum(1 for x in B.REUN if x["mission"] == code and x["kind"] == "copil" and x["date"] <= r["date"])
    story = [Spacer(1, 40 * mm), D.P(f"Comité de pilotage n° {n_copil + 1 if code != 'TRF-2605' else n_copil + 4}", Sd["h1"]),
             D.P(m["title"], "h2", Sd), D.P(f"{c['legal_name']} - {B.flong(d)}", "n", Sd), PageBreak()]
    story += slide("Ordre du jour", ["Rappel des objectifs et du calendrier", "Avancement des travaux", "Principaux constats",
                                     "Points d'attention et décisions attendues", "Prochaines étapes"])
    rows = [["Phase", "Statut", "Commentaire"]]
    for i, (ph, _) in enumerate(k["phases"]):
        frac = (d - B.dd(m["start"])).days / max(1, (B.dd(m["end_ldm"]) - B.dd(m["start"])).days)
        st = "Terminée" if frac > (i + 1) / len(k["phases"]) else ("En cours" if frac > i / len(k["phases"]) else "À venir")
        rows.append([ph, st, rr.choice(["Conforme au planning", "Léger décalage (1 semaine)", "Validation attendue", "Lancée"])
                     if st != "À venir" else ""])
    story += slide("Avancement", table=D.table(rows, [100 * mm, 40 * mm, 110 * mm], font_size=12, S=Sd, header_bg=B.LIGHT))
    story += slide("Principaux constats", k.get("constats", [])[:4])
    story += slide("Recommandations et pistes", k.get("reco", [])[:4])
    pts = ["Disponibilité des interlocuteurs pendant la période", "Données complémentaires à transmettre par le client",
           "Validation des hypothèses de chiffrage", "Calendrier de restitution"]
    story += slide("Points d'attention et décisions attendues", pts[:3])
    story += slide("Prochaines étapes", [f"{ph}" for ph, _ in k["phases"][1:]] + [f"Prochain comité : à fixer"])
    pdf = D.pdf_bytes(story, title=f"COPIL {c['short']} {B.fd(d)}", author=B.pname(r["organizer"]), creator="Microsoft PowerPoint",
                      pagesize=landscape(A4), margins=(18, 18, 30, 18),
                      on_page=lambda cv, doc: B.letterhead(cv, doc, small=True, title_right=f"{c['short']} - COPIL {B.fd(d)}"),
                      page_numbers="{p}")
    return pdf


# ------------------------------------------------------------------ run
def run():
    n = 0
    props = B.rows_cache("propositions.csv")
    sample = B.sample()
    # client files
    for code in (["C11"] if sample else B.CLI):
        fiche_client(code)
        n += 1
    # proposals
    for p in props:
        if sample and p["id"] not in ("PR-STR-2605-v2",):
            continue
        cli = B.CLI.get(p["client"])
        short = cli["short"] if cli else p["prospect"]
        fn = prop_filename(p)
        path = B.out(SP, "Propositions commerciales", short, fn)
        D.write_bytes(path, proposal(p))
        B.reg(path, "SharePoint", "proposition", p["id"], p["client"], p["mission"], p["date"], p["status"])
        n += 1
    # a few Word drafts kept next to the PDFs
    for pid in (["PR-STR-2609-v1"] if sample else ["PR-STR-2609-v1", "PR-L5", "PR-TRF-2613-v1", "PR-STR-2613-v1"]):
        p = [x for x in props if x["id"] == pid][0]
        k = CONTENT[p["mission"] or p["id"]]
        cli = B.CLI.get(p["client"])
        short = cli["short"] if cli else p["prospect"]
        blocks = [("h1", f"Proposition - {p['title']}"), ("meta", f"BROUILLON v0 - {B.pname(p['author'])} - ne pas diffuser"),
                  ("h2", "Contexte"), ("p", k["ctx"]), ("h2", "Enjeux"), ("bullets", k["enjeux"]), ("h2", "Démarche"),
                  ("bullets", [f"{ph} : {', '.join(a)}" for ph, a in k["phases"]]), ("h2", "Budget"),
                  ("p", "[À compléter avec Inès : chiffrage en cours, viser autour de "
                        f"{B.nfr(Decimal(p['amount_ht']) * Decimal('1.05'), 0) if p['amount_ht'] else 'xx'} € HT]")]
        d = B.dd(p["date"]) - dt.timedelta(days=4)
        path = B.out(SP, "Propositions commerciales", short, f"{p['title'][:45]} v0 (brouillon).docx")
        D.docx(path, blocks, title=p["title"], author=B.pname(p["author"]), when=dt.datetime(d.year, d.month, d.day, 19, 12))
        B.reg(path, "SharePoint", "proposition_brouillon", p["id"], p["client"], p["mission"], d, "brouillon")
        n += 1
    # lettres de mission (private), purchase orders (public), avenants
    for code, m in B.MIS.items():
        c = B.CLI[m["client"]]
        if sample and code not in ("STR-2605", "TRF-2601P", "STR-2606"):
            continue
        folder = B.out(SP, "Lettres de mission", c["short"])
        d = B.dd(m["ldm_signed"])
        if c["kind"] == "public":
            refs = [(e["ref"], B.dd(e["date"]), Decimal(e["amount_ht"])) for e in B.ENG if e["mission"] == code]
            if not refs:
                refs = [(f"Commande du {B.fd(d)}", d, Decimal(m["forfait_ht"] or 0))]
            for ref, dref, amt in refs:
                story = bon_commande(code, ref, dref, amt, m["title"])
                tmp = os.path.join(folder, "_tmp.pdf")
                D.build_pdf(tmp, story, title=f"Bon de commande {ref}", author=c["legal_name"], creator="Logiciel financier")
                fn = D.fname((f"{ref} - {c['short']}.pdf" if ref.startswith("BC") else f"BC {ref} - {c['short']}.pdf") if not ref.startswith("Commande") else f"Bon de commande {c['short']} {dref.strftime('%d-%m-%Y')}.pdf")
                path = os.path.join(folder, fn)
                D.scan(tmp, path, seed=ref, when=dt.datetime(dref.year, dref.month, dref.day, 14, 0))
                os.remove(tmp)
                B.reg(path, "SharePoint", "bon_de_commande", ref, m["client"], code, dref, f"montant max {amt}")
                n += 1
            continue
        story = ldm(code, signed=True)
        title = f"Lettre de mission {c['short']} - {m['harvest_name']}"
        if code in ESIGN:
            signer, _ = SIGNER[m["client"]]
            story += [PageBreak()] + esign_page(code, d, [(B.pname(m["partner"]), B.email(m["partner"])), (signer, c["contact_email"])])
            path = os.path.join(folder, D.fname(f"LDM {c['short']} {code} - signée électroniquement.pdf"))
            D.build_pdf(path, story, title=title, author=B.pname(m["partner"]), creator="Microsoft Word",
                        on_page=lambda cv, doc: B.letterhead(cv, doc), margins=(25, 25, 32, 24), page_numbers="Page {p}/{n}")
            B.reg(path, "SharePoint", "lettre_mission_esign", code, m["client"], code, d)
        else:
            tmp = os.path.join(folder, "_tmp.pdf")
            D.build_pdf(tmp, story, title=title, author=B.pname(m["partner"]), creator="Microsoft Word",
                        on_page=lambda cv, doc: B.letterhead(cv, doc), margins=(25, 25, 32, 24), page_numbers="Page {p}/{n}")
            rr = B.R("ldmname", code)
            fn = rr.choice([f"LDM {c['short']} {d.year} signée.pdf", f"Scan_LDM_{c['short'].replace(' ', '')}_{d.strftime('%Y%m%d')}.pdf",
                            f"Lettre de mission {c['short']} - signée.pdf", f"{code} LDM signee.pdf"])
            path = os.path.join(folder, D.fname(fn))
            if os.path.exists(path):
                path = path[:-4] + f" {m['harvest_name']}.pdf"
            D.scan(tmp, path, seed=code, when=dt.datetime(d.year, d.month, d.day, 16, 30))
            os.remove(tmp)
            B.reg(path, "SharePoint", "lettre_mission_scan", code, m["client"], code, d, "signature manuscrite")
        n += 1
        if code in ("STR-2605", "TRF-2609", "STR-2608", "STR-2607", "TRF-2611"):
            dd_ = d - dt.timedelta(days=5)
            path = os.path.join(folder, D.fname(f"LDM {c['short']} - {m['harvest_name']} - projet v1.pdf"))
            D.build_pdf(path, ldm(code, signed=False), title=title + " (projet)", author=B.pname(m["dm"]), creator="Microsoft Word",
                        on_page=lambda cv, doc: B.letterhead(cv, doc), margins=(25, 25, 32, 24), page_numbers="Page {p}/{n}")
            B.reg(path, "SharePoint", "lettre_mission_projet", code, m["client"], code, dd_, "non signée")
            n += 1
    for (code, k, d, obj) in AVENANTS:
        if sample and code != "TRF-2604":
            continue
        m = B.MIS[code]
        c = B.CLI[m["client"]]
        signer, srole = SIGNER[m["client"]]
        story = [D.P(f"AVENANT N° {k} À LA LETTRE DE MISSION DU {B.fd(B.dd(m['ldm_signed']))}", "c", ST), Spacer(1, 4 * mm),
                 D.P(f"Mission : {m['title']} ({code})", "c", ST), Spacer(1, 6 * mm),
                 J(esc(f"Entre {c['legal_name']}, représentée par {signer}, {srole}, ci-après « le Client », et Delorme & Vasseur Conseil, "
                       f"SAS au capital de 150 000 €, RCS Lyon {B.fmt_siren(B.SIREN)}, représentée par {B.pname(m['partner'])}, "
                       f"ci-après « le Cabinet »,"), "j", ST),
                 J(esc("il a été convenu ce qui suit :"), "j", ST), D.P("Article 1 - Objet", "art", ST), J(esc(obj), "j", ST),
                 D.P("Article 2 - Autres dispositions", "art", ST),
                 J(esc("Toutes les autres dispositions de la lettre de mission et des conditions générales d'intervention demeurent inchangées."), "j", ST),
                 Spacer(1, 6 * mm), D.P(f"Fait à Lyon, le {B.fd(d)}, en deux exemplaires.", "n", ST), Spacer(1, 4 * mm),
                 Table([[[D.P("Pour le Cabinet", "b", ST), D.Signature(f"sig-{m['partner']}", w=40 * mm)],
                         [D.P("Pour le Client", "b", ST), D.Signature(f"sig-{signer}", w=40 * mm, color="#202060")]]],
                       colWidths=[85 * mm, 85 * mm])]
        folder = B.out(SP, "Lettres de mission", c["short"])
        tmp = os.path.join(folder, "_tmp.pdf")
        D.build_pdf(tmp, story, title=f"Avenant {k}", author=B.pname(m["partner"]), creator="Microsoft Word",
                    on_page=lambda cv, doc: B.letterhead(cv, doc), margins=(25, 25, 32, 24))
        path = os.path.join(folder, D.fname(f"Avenant {k} LDM {c['short']} signé.pdf"))
        D.scan(tmp, path, seed=f"av{code}{k}", when=dt.datetime(d.year, d.month, d.day, 11, 0))
        os.remove(tmp)
        B.reg(path, "SharePoint", "avenant", f"{code}-AV{k}", m["client"], code, d)
        n += 1
    # deliverables
    items = []
    for code, m in B.MIS.items():
        for lab, pc in _ms(m):
            dd_ = None
            for part in m["milestones"].split("|"):
                if part.startswith(lab):
                    dd_ = B.dd(part.rsplit("le ", 1)[1].rstrip(")"))
            if dd_ and B.START <= dd_ <= B.END:
                items.append(("rapport", code, lab, dd_))
        if m["kind"] == "regie" and m["closed"] == "true" and B.START <= B.dd(m["work_end"]) <= B.END:
            items.append(("rapport", code, "Rapport final de mission", B.dd(m["work_end"])))
    for r in B.REUN:
        if r["kind"] == "copil":
            items.append(("copil", r["mission"], r, B.dd(r["date"])))
    items.sort(key=lambda x: (x[3], x[1]))
    if sample:
        items = [i for i in items if (i[0] == "rapport" and i[1] == "STR-2605" and i[3].month == 7) or (i[0] == "copil" and i[1] == "STR-2602P"
                                                                                                         and i[3].month == 10)]
    for kind, code, x, d in items:
        m = B.MIS[code]
        c = B.CLI[m["client"]]
        folder = B.out(SP, "Livrables", c["short"], f"{code} {m['harvest_name']}")
        if kind == "rapport":
            title = x
            pdf = report(code, x, d)
            rr = B.R("livfn", code, x)
            fn = rr.choice([f"{c['short']} - {x}.pdf", f"{c['short']} - Rapport {m['harvest_name']} - {d.strftime('%d%m%Y')}.pdf",
                            f"{d.strftime('%Y%m%d')} {c['short']} {x[:40]} VF.pdf"])
            path = os.path.join(folder, D.fname(fn, 120))
            D.write_bytes(path, pdf)
            B.reg(path, "SharePoint", "livrable_rapport", code, m["client"], code, d, title)
        else:
            pdf = copil_deck(x)
            path = os.path.join(folder, D.fname(f"{c['short']} - Comité de pilotage {d.strftime('%d-%m-%Y')}.pdf"))
            D.write_bytes(path, pdf)
            B.reg(path, "SharePoint", "livrable_copil", x["id"], m["client"], code, d)
        n += 1
    return n
