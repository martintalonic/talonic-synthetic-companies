"""PayFit: payslips (one PDF per employee per month, sensitive), monthly payroll journal and the staff register.

The contribution lines are recomputed with the same rules as the ground truth and checked against paie.csv."""
import datetime as dt
import os
from decimal import Decimal, ROUND_HALF_UP

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import Spacer, Table, TableStyle

from . import base as B
from .base import D

S = D.styles(7.4, "Helvetica")
PMSS = Decimal("4005.00")
SMIC = Decimal("1823.03")
Z = Decimal(0)


def q2(x):
    return Decimal(x).quantize(Decimal("0.01"), ROUND_HALF_UP)


def lines_for(p, brut, gross, extra_lines):
    t1 = min(brut, PMSS)
    t2 = max(Z, min(brut, 8 * PMSS) - PMSS)
    cadre = p["cadre"] == "true"
    mand = p["mandataire"] == "true"
    L = []  # (section, label, base, rate_s, amt_s, rate_p, amt_p)
    maladie = Decimal("0.13") if brut > Decimal("2.5") * SMIC else Decimal("0.07")
    L.append(("Santé", "Sécurité sociale - Maladie, maternité, invalidité, décès", brut, None, Z, maladie, q2(brut * maladie)))
    L.append(("Santé", "Complémentaire santé", None, None, Decimal("41.00"), None, Decimal("62.00")))
    if cadre:
        L.append(("Santé", "Prévoyance cadres (tranche A)", t1, None, Z, Decimal("0.015"), q2(t1 * Decimal("0.015"))))
    L.append(("Accidents du travail", "Accidents du travail - maladies professionnelles", brut, None, Z, Decimal("0.0070"),
              q2(brut * Decimal("0.0070"))))
    L.append(("Retraite", "Sécurité sociale plafonnée", t1, Decimal("0.069"), q2(t1 * Decimal("0.069")), Decimal("0.0855"),
              q2(t1 * Decimal("0.0855"))))
    L.append(("Retraite", "Sécurité sociale déplafonnée", brut, Decimal("0.004"), q2(brut * Decimal("0.004")), Decimal("0.0211"),
              q2(brut * Decimal("0.0211"))))
    L.append(("Retraite", "Complémentaire tranche 1 (AGIRC-ARRCO)", t1, Decimal("0.0401"), q2(t1 * Decimal("0.0401")),
              Decimal("0.0601"), q2(t1 * Decimal("0.0601"))))
    if t2 > 0:
        L.append(("Retraite", "Complémentaire tranche 2 (AGIRC-ARRCO)", t2, Decimal("0.0986"), q2(t2 * Decimal("0.0986")),
                  Decimal("0.1478"), q2(t2 * Decimal("0.1478"))))
    if cadre:
        b = min(brut, 4 * PMSS)
        L.append(("Retraite", "APEC", b, Decimal("0.00024"), q2(b * Decimal("0.00024")), Decimal("0.00036"), q2(b * Decimal("0.00036"))))
    fam = Decimal("0.0525") if brut > Decimal("3.5") * SMIC else Decimal("0.0345")
    L.append(("Famille", "Famille", brut, None, Z, fam, q2(brut * fam)))
    if not mand:
        b = min(brut, 4 * PMSS)
        L.append(("Assurance chômage", "Assurance chômage", b, None, Z, Decimal("0.0400"), q2(b * Decimal("0.0400"))))
        L.append(("Assurance chômage", "AGS", b, None, Z, Decimal("0.0025"), q2(b * Decimal("0.0025"))))
    L.append(("Autres contributions", "Autres contributions dues par l'employeur (FNAL, CSA, formation, apprentissage, dialogue social)",
              brut, None, Z, Decimal("0.0293"), q2(brut * Decimal("0.0293"))))
    L.append(("Autres contributions", "Versement mobilité (AOM Lyon)", brut, None, Z, Decimal("0.0200"), q2(brut * Decimal("0.0200"))))
    prev_pat = sum((l[6] for l in L if l[1].startswith(("Prévoyance", "Complémentaire santé"))), Z)
    base_csg = q2(brut * Decimal("0.9825") + prev_pat)
    csg_d = q2(base_csg * Decimal("0.068"))
    csg_nd = q2(base_csg * Decimal("0.024")) + q2(base_csg * Decimal("0.005"))
    L.append(("CSG / CRDS", "CSG déductible de l'impôt sur le revenu", base_csg, Decimal("0.068"), csg_d, None, Z))
    L.append(("CSG / CRDS", "CSG/CRDS non déductible de l'impôt sur le revenu", base_csg, Decimal("0.029"), csg_nd, None, Z))
    return L, csg_nd


def rate_txt(r):
    if r is None:
        return ""
    return B.D.num(r * 100, 3 if (r * 100) != (r * 100).quantize(Decimal("0.01")) else 2, "", ",")


def payslip_pdf(row):
    pid = row["person"]
    p = B.PEO[pid]
    y, m = map(int, row["month"].split("-"))
    gross = Decimal(p["monthly_gross"])
    brut = Decimal(row["brut"])
    extra = []
    if brut != gross:
        if p["exit"] and p["exit"][:7] == row["month"]:
            extra.append(("Indemnité compensatrice de congés payés (11,5 jours)", q2(gross / Decimal("21.67") * Decimal("11.5"))))
        if brut - gross - sum((e[1] for e in extra), Z) > 0:
            extra.append(("Prime exceptionnelle sur objectifs", brut - gross - sum((e[1] for e in extra), Z)))
    L, csg_nd = lines_for(p, brut, gross, extra)
    tot_s = sum((l[4] for l in L), Z)
    tot_p = sum((l[6] for l in L), Z)
    assert tot_s == Decimal(row["cotisations_salariales"]) and tot_p == Decimal(row["cotisations_patronales"]), (pid, row["month"])
    first_d = dt.date(y, m, 1)
    last_d = (dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1))
    story = []
    emp = [D.P("DELORME & VASSEUR CONSEIL", "b", S), D.P(B.ADDR, "s", S), D.P(f"SIRET {B.fmt_siret(B.EMP['siret'])} - NAF {B.EMP['naf']}", "s", S),
           D.P("URSSAF Rhône-Alpes - Convention collective : bureaux d'études techniques, cabinets d'ingénieurs-conseils et "
               "sociétés de conseils (Syntec, IDCC 1486)", "xs", S)]
    sal = [D.P(p["name"].split(" ", 1)[1].upper() + " " + p["name"].split(" ")[0], "b", S),
           D.P(f"Matricule : {p['matricule']} - N° de sécurité sociale : {p_nir(pid)}", "s", S),
           D.P(f"Emploi : {p['title']} - Statut : {'cadre' if p['cadre'] == 'true' else 'non-cadre'}"
               + (" (mandataire social)" if p["mandataire"] == "true" else ""), "s", S),
           D.P(f"Classification Syntec : {syntec(p)} - Entrée le {B.fd(B.dd(p['entry']))}"
               + (f" - Sortie le {B.fd(B.dd(p['exit']))}" if p["exit"] else ""), "s", S),
           D.P("Durée du travail : " + ("forfait annuel de 218 jours" if p["cadre"] == "true" else "151,67 heures mensuelles"), "s", S)]
    t = Table([[emp, sal]], colWidths=[84 * mm, 90 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (1, 0), (1, 0), 0.5, colors.HexColor("#888888")),
                           ("LEFTPADDING", (1, 0), (1, 0), 5)]))
    story += [D.P("BULLETIN DE PAIE", "h1", S), D.P(f"Période du {B.fd(first_d)} au {B.fd(last_d)} - Paiement le "
                                                    f"{B.fd(B.dd(row['date_paiement']))} par virement", "n", S), Spacer(1, 3 * mm), t,
              Spacer(1, 3 * mm)]
    rows = [["Éléments de paie", "Base", "Taux sal. (%)", "Part salarié", "Taux pat. (%)", "Part employeur"]]
    bold = [0]
    rows.append(["Salaire de base", B.nfr(gross), "", B.nfr(gross), "", ""])
    for lab, amt in extra:
        rows.append([lab, "", "", B.nfr(amt), "", ""])
    rows.append(["SALAIRE BRUT", "", "", B.nfr(brut), "", ""])
    bold.append(len(rows) - 1)
    sec = None
    for (section, lab, base, rs, a_s, rp, a_p) in L:
        if section != sec:
            rows.append([section.upper(), "", "", "", "", ""])
            bold.append(len(rows) - 1)
            sec = section
        rows.append(["   " + lab, B.nfr(base) if base is not None else "", rate_txt(rs), B.nfr(a_s) if a_s else "",
                     rate_txt(rp), B.nfr(a_p) if a_p else ""])
    rows.append(["TOTAL DES COTISATIONS ET CONTRIBUTIONS", "", "", B.nfr(tot_s), "", B.nfr(tot_p)])
    bold.append(len(rows) - 1)
    tr = Decimal(row["titres_restaurant"])
    if tr:
        rows.append(["Titres-restaurant (18 titres, part salariale 5,60 €)", "", "", B.nfr(-tr), "", ""])
    rows.append(["NET À PAYER AVANT IMPÔT SUR LE REVENU", "", "", B.nfr(Decimal(row["net_avant_impot"])), "", ""])
    bold.append(len(rows) - 1)
    rows.append(["Impôt sur le revenu prélevé à la source", B.nfr(Decimal(row["net_imposable"])),
                 B.D.num(Decimal(row["pas_taux"]), 1, "", ","), B.nfr(-Decimal(row["pas"])), "", ""])
    rows.append(["NET PAYÉ", "", "", B.nfr(Decimal(row["net_paye"])), "", ""])
    bold.append(len(rows) - 1)
    story.append(D.table(rows, [74 * mm, 20 * mm, 17 * mm, 22 * mm, 17 * mm, 24 * mm], right=(1, 2, 3, 4, 5), font_size=6.9, S=S,
                         bold_rows=bold, pad=1.6, header_bg="#DDE6EA"))
    story.append(Spacer(1, 3 * mm))
    months_y = m if dt.date(y, 1, 1) >= B.dd(p["entry"]) else max(1, m - B.dd(p["entry"]).month + 1)
    cum = [["Net social", "Net imposable", "Coût total employeur", "Cumul brut (année)", "Cumul net imposable (année)", "Congés payés N-1 (solde)"],
           [B.nfr(Decimal(row["net_imposable"]) - csg_nd - Decimal("62.00")), B.nfr(Decimal(row["net_imposable"])),
            B.nfr(Decimal(row["cout_employeur"])), B.nfr(Decimal(row["brut"]) + gross * (months_y - 1)),
            B.nfr(Decimal(row["net_imposable"]) + (Decimal(row["net_imposable"]) - (brut - gross)) * (months_y - 1)),
            f"{B.D.num(Decimal(max(0, 25 - (m - 5) * 2 - (3 if m >= 8 else 0))) + Decimal('0.5') * (int(pid[2:]) % 3), 1, '', ',')} j"]]
    story.append(D.table(cum, [29 * mm] * 6, right=(0, 1, 2, 3, 4, 5), font_size=6.8, S=S))
    story.append(Spacer(1, 2 * mm))
    story.append(D.P("Dans votre intérêt et pour vous aider à faire valoir vos droits, conservez ce bulletin de paie sans limitation "
                     "de durée. Rubrique dédiée au bulletin de paie sur le portail www.service-public.fr.", "xs", S))
    return D.pdf_bytes(story, title=f"Bulletin de paie {B.MOIS[m - 1]} {y}", author="Delorme & Vasseur Conseil", creator="PayFit",
                       margins=(16, 16, 14, 16))


def p_nir(pid):
    import random
    rr = random.Random("nir" + pid)
    p = B.PEO[pid]
    by = int(p["birth_year"])
    body = f"{1 if p['sex'] == 'M' else 2}{by % 100:02d}{rr.randint(1, 12):02d}{rr.choice(['69', '69', '42', '01', '38', '75', '13'])}{rr.randint(1, 990):03d}{rr.randint(1, 999):03d}"
    key = 97 - int(body) % 97
    return f"{body[0]} {body[1:3]} {body[3:5]} {body[5:7]} {body[7:10]} {body[10:13]} {key:02d}"


def syntec(p):
    g = p["grade"]
    return {"ASS": "position 3.3, coefficient 270", "DM": "position 3.2, coefficient 210", "CS": "position 2.3, coefficient 150",
            "C": "position 2.2, coefficient 130", "A": "position 2.1, coefficient 115"}.get(
        g, "position 2.2, coefficient 130" if p["cadre"] == "true" else "ETAM position 3.1, coefficient 400")


def run():
    n = 0
    base = B.out("RRHH - PayFit")
    rows = B.PAIE
    if B.sample():
        rows = [r for r in B.PAIE if r["month"] == "2026-11" and r["person"] == "dv10"]
    for r in rows:
        p = B.PEO[r["person"]]
        last, first = p["name"].split(" ", 1)[1], p["name"].split(" ")[0]
        y, m = r["month"].split("-")
        fn = f"{y}-{m} - Bulletin de paie - {last} {first}.pdf"
        path = os.path.join(base, "Bulletins de paie", f"{y}-{m}", fn)
        D.write_bytes(path, payslip_pdf(r))
        B.reg(path, "PayFit", "bulletin_paie", r["person"], fecha=r["date_paiement"], nota="confidentiel")
        n += 1
    months = sorted({r["month"] for r in B.PAIE})
    if B.sample():
        months = months[-1:]
    for mo in months:
        y, m = map(int, mo.split("-"))
        rr = [["Matricule", "Salarié", "Emploi", "Salaire brut", "Cotisations salariales", "Cotisations patronales",
               "Titres-restaurant (part sal.)", "Net imposable", "Taux PAS (%)", "Impôt prélevé à la source", "Net payé",
               "Coût employeur"]]
        tot = [Decimal(0)] * 8
        for r in [x for x in B.PAIE if x["month"] == mo]:
            p = B.PEO[r["person"]]
            vals = [Decimal(r[k]) for k in ("brut", "cotisations_salariales", "cotisations_patronales", "titres_restaurant",
                                            "net_imposable", "pas", "net_paye", "cout_employeur")]
            tot = [a + b for a, b in zip(tot, vals)]
            rr.append([p["matricule"], p["name"], p["title"]] + vals[:5] + [Decimal(r["pas_taux"])] + vals[5:])
        rr.append(["", "TOTAL", f"{len(rr) - 1} salariés"] + tot[:5] + [None] + tot[5:])
        path = os.path.join(base, "Journal de paie", f"Journal de paie {B.MOIS[m - 1]} {y}.xlsx")
        D.xlsx(path, [dict(name=f"Journal {m:02d}-{y}", rows=rr, bold_rows=[0, len(rr) - 1], autofilter=True)], creator="PayFit",
               when=dt.datetime(y, m, 25, 17, 40))
        B.reg(path, "PayFit", "journal_paie", mo, fecha=f"{mo}-25", nota="confidentiel")
        n += 1
    rr = [["N° d'ordre", "Matricule", "Nom", "Prénom", "Sexe", "Nationalité", "Année de naissance", "Emploi", "Qualification",
           "Type de contrat", "Date d'entrée", "Date de sortie", "Motif de sortie"]]
    k = 0
    for pid in sorted(B.PEO, key=lambda x: (B.PEO[x]["entry"], x)):
        p = B.PEO[pid]
        if p["employee"] != "true":
            continue
        k += 1
        rr.append([k, p["matricule"], p["name"].split(" ", 1)[1].upper(), p["name"].split(" ")[0], p["sex"], "Française",
                   int(p["birth_year"]), p["title"], syntec(p), "Mandat social" if p["mandataire"] == "true" else "CDI",
                   B.dd(p["entry"]), B.dd(p["exit"]) if p["exit"] else None, "Démission" if p["exit"] else ""])
    path = os.path.join(base, "Registre unique du personnel - 07-12-2026.xlsx")
    D.xlsx(path, [dict(name="Registre", rows=rr, autofilter=True)], creator="PayFit", when=dt.datetime(2026, 12, 7, 9, 0))
    B.reg(path, "PayFit", "registre_personnel", fecha=B.TODAY, nota="confidentiel")
    n += 1
    return n
