"""Customer invoices and credit notes issued from Pennylane as Factur-X (PDF + embedded CII XML), with the time and
expense detail of régie invoices on a second page."""
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import Spacer, Table, TableStyle, PageBreak, KeepTogether

from . import base as B
from .base import D
from . import facturx as FX

S = D.styles(8.6, "Helvetica")
FILES = {}  # number -> (filename, bytes) for email attachments

KIND_TITLE = {"regie": "FACTURE", "jalon": "FACTURE", "solde": "FACTURE", "acompte": "FACTURE D'ACOMPTE", "avoir": "AVOIR"}


def seller():
    e = B.EMP
    return dict(name="DELORME & VASSEUR CONSEIL", trading="Delorme & Vasseur Conseil", legal_id=e["siren"], scheme="0002",
                vat=e["tva"], line1=e["address"], cp=e["cp"], city=e["city"], email=B.EMAIL_COMPTA)


B.EMAIL_COMPTA = f"comptabilite@{B.DOMAIN}"


def buyer(code):
    c = B.CLI[code]
    pub = c["kind"] == "public"
    return dict(name=c["legal_name"] if pub else c["name_pennylane"], legal_id=c["siret"] if pub else c["siren"],
                scheme="0009" if pub else "0002", vat=c["tva"], line1=c["address"], cp=c["cp"], city=c["city"])


def terms_text(inv):
    c = B.CLI[inv["client"]]
    if c["kind"] == "public":
        return f"Délai global de paiement : {c['terms_days']} jours"
    if c["terms_end_of_month"] == "true":
        return f"{c['terms_days']} jours fin de mois"
    return f"{c['terms_days']} jours date de facture"


def person_days(number):
    by = defaultdict(Decimal)
    for e in B.TE:
        if e["invoice"] == number and e["billable"] == "true":
            by[e["person"]] += Decimal(e["hours"])
    return by


def frais_detail(number):
    return [x for x in B.EXP if x["invoice"] == number or x["invoice_again"] == number]


def build(inv):
    number = inv["number"]
    c = B.CLI[inv["client"]]
    m = B.MIS[inv["mission"]]
    lines = B.INVL[number]
    d = B.dd(inv["date"])
    due = B.dd(inv["due"])
    avoir = inv["doc"] == "avoir"
    pub = c["kind"] == "public"
    sign = -1 if avoir else 1
    story = []
    # header block
    title = KIND_TITLE[inv["kind"]]
    head_left = [D.P(title, "h1", S), D.P(f"N° {number}", "b", S), D.P(f"Date d'émission : {B.fd(d)}", "n", S)]
    if not avoir:
        head_left.append(D.P(f"Date d'échéance : {B.fd(due)}", "n", S))
    if avoir and inv["ref"]:
        ref = B.INV_BY[inv["ref"]]
        head_left.append(D.P(f"Avoir sur facture {inv['ref']} du {B.fd(B.dd(ref['date']))}", "n", S))
    cli_block = [D.P("Facturé à", "xs", S), D.P(c["legal_name"] if pub else c["name_pennylane"], "b", S),
                 D.P(c["address"], "n", S), D.P(f"{c['cp']} {c['city']}", "n", S)]
    if pub:
        cli_block.append(D.P(f"SIRET : {B.fmt_siret(c['siret'])}", "s", S))
    else:
        cli_block.append(D.P(f"SIREN : {B.fmt_siren(c['siren'])}", "s", S))
    cli_block.append(D.P(f"N° TVA : {c['tva']}", "s", S))
    t = Table([[head_left, cli_block]], colWidths=[88 * mm, 86 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (1, 0), (1, 0), 0.5, colors.HexColor("#9AA9AE")),
                           ("LEFTPADDING", (1, 0), (1, 0), 6), ("TOPPADDING", (1, 0), (1, 0), 4)]))
    story += [Spacer(1, 4 * mm), t, Spacer(1, 5 * mm)]
    # references
    refs = [("Mission", f"{m['title']} ({inv['mission']})"),
            ("Lettre de mission", f"du {B.fd(B.dd(m['ldm_signed']))}" if not pub else f"Marché notifié le {B.fd(B.dd(m['ldm_signed']))}")]
    if inv["period"]:
        y, mo = map(int, inv["period"].split("-"))
        refs.append(("Période", B.mois(y, mo, True)))
    if pub:
        refs.append(("N° d'engagement / bon de commande", inv["engagement"] or "-"))
        refs.append(("Code service", inv["code_service"] or "-"))
    refs.append(("Votre contact", f"{B.pname(m['dm'])}, {B.grade_label(m['dm']).lower()}"))
    story.append(D.kv_table(refs, [52 * mm, 122 * mm], font_size=8, S=S))
    story.append(Spacer(1, 4 * mm))
    # lines
    rows = [["Désignation", "Qté", "Unité", "PU HT", "Montant HT"]]
    for l in sorted(lines, key=lambda l: int(l["n"])):
        qty = Decimal(l["qty"])
        pu = Decimal(l["pu"])
        ht = Decimal(l["ht"])
        if avoir:
            rows.append([l["desc"], B.nfr(abs(qty)), l["unit"], B.nfr(abs(pu)), B.nfr(abs(ht))])
        else:
            rows.append([l["desc"], B.nfr(qty), l["unit"] + ("s" if l["unit"] == "jour" and qty > 1 else ""),
                         B.nfr(pu), B.nfr(ht)])
    story.append(D.table(rows, [98 * mm, 16 * mm, 16 * mm, 20 * mm, 24 * mm], right=(1, 3, 4), font_size=8, S=S,
                         header_bg=B.LIGHT))
    ht, tva, ttc = abs(Decimal(inv["ht"])), abs(Decimal(inv["tva"])), abs(Decimal(inv["ttc"]))
    tot = [["Total HT", B.eur(ht)], ["TVA 20 %", B.eur(tva)], ["Total TTC" if not avoir else "Total TTC de l'avoir", B.eur(ttc)]]
    if not avoir:
        tot.append(["Net à payer", B.eur(ttc)])
    tt = D.table(tot, [40 * mm, 30 * mm], header=False, right=(1,), font_size=8.5, S=S, bold_rows=(-1,))
    story.append(Table([["", tt]], colWidths=[104 * mm, 70 * mm], style=[("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story.append(Spacer(1, 5 * mm))
    # payment and legal mentions
    pay = []
    if not avoir:
        pay.append(D.P(f"<b>Conditions de paiement :</b> {B.D.safe(terms_text(inv))} - échéance le {B.fd(due)}.", "s", S, markup=True))
        pay.append(D.P(f"<b>Règlement par virement</b> - {B.EMP['bank']} - IBAN {B.fmt_iban(B.EMP['iban'])} - BIC {B.EMP['bic']}"
                       f" - Référence à rappeler : {number}", "s", S, markup=True))
        pay.append(D.P(B.MENTIONS_PUBLIC.format(n=c["terms_days"]) if pub else B.MENTIONS, "xs", S))
    else:
        pay.append(D.P("Le présent avoir vient en déduction de la facture citée en référence. Aucun remboursement n'est dû "
                       "si cette facture n'a pas été réglée.", "s", S))
    pay.append(D.P("Catégorie de l'opération : prestation de services. Option pour le paiement de la TVA d'après les débits.", "xs", S))
    pay.append(D.P("Facture électronique au format Factur-X (profil EN 16931) : les données structurées sont jointes au présent PDF "
                   "(factur-x.xml)." + (" Déposée sur Chorus Pro." if pub else ""), "xs", S))
    story += pay
    # annex: time and expenses
    if inv["kind"] == "regie" and not avoir:
        pdays = person_days(number)
        if pdays:
            story.append(PageBreak())
            story.append(D.P(f"Annexe - Détail des temps ({B.mois(*map(int, inv['period'].split('-')))})", "h2", S))
            story.append(D.P("Relevé issu de l'outil de suivi des temps. Une journée correspond à 8 heures de travail effectif.", "s", S))
            rr = [["Intervenant", "Fonction", "Heures", "Jours"]]
            order = {"ASS": 0, "DM": 1, "CS": 2, "C": 3, "A": 4}
            for pid in sorted(pdays, key=lambda p: (order.get(B.PEO[p]["grade"], 9), B.pname(p))):
                fn = B.grade_label(pid) if B.PEO[pid]["employee"] == "true" else {"CS": "Consultant senior", "C": "Consultant"}[B.PEO[pid]["grade"]]
                rr.append([B.pname(pid), fn, B.nfr(pdays[pid]), B.nfr(pdays[pid] / 8)])
            rr.append(["Total", "", B.nfr(sum(pdays.values())), B.nfr(sum(pdays.values()) / 8)])
            story.append(D.table(rr, [60 * mm, 50 * mm, 25 * mm, 25 * mm], right=(2, 3), font_size=8, S=S, bold_rows=(-1,),
                                 header_bg=B.LIGHT))
        fd_ = [x for x in frais_detail(number)]
        if fd_:
            story.append(Spacer(1, 6 * mm))
            story.append(D.P("Annexe - Frais de déplacement refacturés au réel (montants HT, TVA récupérée)", "h2", S))
            rr = [["Date", "Intervenant", "Nature", "Détail", "TTC", "HT"]]
            for x in fd_:
                rr.append([B.fd(B.dd(x["date"])), B.pname(x["person"]), x["category"], x["notes"], B.nfr(Decimal(x["amount_ttc"])),
                           B.nfr(Decimal(x["ht"]))])
            rr.append(["Total", "", "", "", B.nfr(sum(Decimal(x["amount_ttc"]) for x in fd_)),
                       B.nfr(sum(Decimal(x["ht"]) for x in fd_))])
            story.append(D.table(rr, [17 * mm, 32 * mm, 30 * mm, 55 * mm, 18 * mm, 18 * mm], right=(4, 5), font_size=7.2, S=S,
                                 bold_rows=(-1,), header_bg=B.LIGHT))
    elif m["frais"] == "reel" and not avoir:
        fd_ = frais_detail(number)
        if fd_:
            story.append(PageBreak())
            story.append(D.P("Annexe - Frais de déplacement refacturés au réel (montants HT, TVA récupérée)", "h2", S))
            rr = [["Date", "Intervenant", "Nature", "Détail", "TTC", "HT"]]
            for x in fd_:
                rr.append([B.fd(B.dd(x["date"])), B.pname(x["person"]), x["category"], x["notes"], B.nfr(Decimal(x["amount_ttc"])),
                           B.nfr(Decimal(x["ht"]))])
            rr.append(["Total", "", "", "", B.nfr(sum(Decimal(x["amount_ttc"]) for x in fd_)),
                       B.nfr(sum(Decimal(x["ht"]) for x in fd_))])
            story.append(D.table(rr, [17 * mm, 32 * mm, 30 * mm, 55 * mm, 18 * mm, 18 * mm], right=(4, 5), font_size=7.2, S=S,
                                 bold_rows=(-1,), header_bg=B.LIGHT))

    when = dt.datetime(d.year, d.month, d.day, 11, 5)
    pdf = D.pdf_bytes(story, title=f"{title.title()} {number}", author="Delorme & Vasseur Conseil", creator="Pennylane",
                      subject=number, on_page=lambda cv, doc: B.letterhead(cv, doc, title_right=f"{title.title()} {number}"),
                      margins=(18, 18, 30, 20), page_numbers="Page {p} / {n}")
    # Factur-X data
    xl = []
    for l in sorted(lines, key=lambda l: int(l["n"])):
        qty, pu, lht = Decimal(l["qty"]), Decimal(l["pu"]), Decimal(l["ht"])
        if avoir:
            qty, pu, lht = abs(qty), abs(pu), abs(lht)
        elif pu < 0:
            qty, pu = -qty, -pu
        xl.append((l["n"], l["desc"], qty, "DAY" if l["unit"] == "jour" else "C62", pu, lht, Decimal("0.20")))
    period = None
    if inv["period"]:
        y, mo = map(int, inv["period"].split("-"))
        period = (dt.date(y, mo, 1), (dt.date(y + (mo == 12), mo % 12 + 1, 1) - dt.timedelta(days=1)))
    notes = [("PMD", "Pénalités de retard : trois fois le taux d'intérêt légal." if not pub else
              "Intérêts moratoires : taux BCE majoré de huit points."),
             ("PMT", "Indemnité forfaitaire pour frais de recouvrement : 40 €."), ("AAB", "Pas d'escompte pour paiement anticipé."),
             ("TXD", "TVA acquittée sur les débits.")]
    pre = None
    if avoir and inv["ref"]:
        pre = (inv["ref"], B.dd(B.INV_BY[inv["ref"]]["date"]))
    xml = FX.cii(number=number, type_code="381" if avoir else ("386" if inv["kind"] == "acompte" else "380"), issue=d,
                 seller=seller(), buyer=buyer(inv["client"]), lines=xl, vat_groups=[(Decimal("0.20"), ht, tva)], due=due,
                 terms=terms_text(inv), iban=B.EMP["iban"], bic=B.EMP["bic"], buyer_ref=inv["code_service"] if pub else "",
                 order_ref=inv["engagement"] if pub else "", contract_ref=f"LDM {inv['mission']}", period=period,
                 notes=notes, preceding=pre)
    pdf = FX.embed(pdf, xml, when, title=f"{title.title()} {number}", author="Delorme & Vasseur Conseil")
    fn = f"{number}.pdf"
    FILES[number] = (fn, pdf)
    return fn, pdf


def run():
    folder = B.out("Facturacion", "Factures clients")
    n = 0
    invs = [i for i in B.INV if i["in_period"] == "true"]
    if B.sample():
        pick = {"FAC-2026-0186", "FAC-2026-0226", "AV-2026-0010"}
        invs = [i for i in invs if i["number"] in pick]
    for inv in invs:
        fn, pdf = build(inv)
        p = os.path.join(folder, fn)
        D.write_bytes(p, pdf)
        B.reg(p, "Pennylane", "facture_client" if inv["doc"] == "facture" else "avoir_client", inv["number"], inv["client"],
              inv["mission"], inv["date"], "Factur-X EN 16931")
        n += 1
    return n


def ensure_built(number):
    if number not in FILES:
        build(B.INV_BY[number])
    return FILES[number]
