"""Supplier invoices: each supplier with its own layout, wording and file naming. From 1 September 2026 five suppliers
send Factur-X through the e-invoicing platform; the landlord's rent call and the insurance premium arrive on paper
and are scanned. Trap T11 (PDF and XML disagree) and T12 (the same statement received twice) are built here."""
import datetime as dt
import os
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import Spacer, Table, TableStyle

from . import base as B
from .base import D
from . import facturx as FX

FILES = {}  # invoice id -> (filename, bytes)

STYLE = {  # supplier: (font, color, title, doc label, layout)
    "F01": ("Times", "#3B3B3B", "AVIS D'ÉCHÉANCE", "Appel de loyer", "left"),
    "F02": ("Helvetica", "#2E5E8C", "FACTURE", "Note d'honoraires", "right"),
    "F03": ("Helvetica", "#C0392B", "FACTURE - RELEVÉ MENSUEL", "Relevé", "band"),
    "F04": ("Helvetica", "#2D8C5A", "Facture", "Facture", "left"),
    "F05": ("Courier", "#222222", "FACTURE", "Facture", "left"),
    "F06": ("Times", "#7A3E2E", "Facture", "Facture", "right"),
    "F07": ("Helvetica", "#1B4F72", "FACTURE", "Facture", "band"),
    "F08": ("Times", "#000000", "NOTE D'HONORAIRES", "Note d'honoraires", "left"),
    "F09": ("Helvetica", "#5B2C6F", "APPEL DE PRIME", "Avis d'échéance", "left"),
    "F10": ("Helvetica", "#B9770E", "FACTURE", "Facture", "right"),
    "F11": ("Helvetica", "#117A65", "FACTURE", "Facture", "left"),
    "F12": ("Helvetica", "#333333", "Facture", "Facture", "left"),
    "F13": ("Helvetica", "#1A5276", "FACTURE", "Facture", "band"),
    "F14": ("Helvetica", "#6C3483", "FACTURE", "Facture", "right"),
    "F15": ("Helvetica", "#784212", "FACTURE", "Facture", "left"),
    "F16": ("Helvetica", "#1F618D", "FACTURE", "Facture", "band"),
}
PAPER = {"F01", "F09"}


def fname(s, si):
    n, d = si["number"], B.dd(si["date"])
    code = si["supplier"]
    mo = B.MOIS[d.month - 1]
    return {
        "F01": f"Scan_{(d + dt.timedelta(days=2)).strftime('%Y%m%d')}_0915.pdf",
        "F02": f"{n}.pdf" if si["channel"] != "pa_facturx" else f"Facture_{n}.pdf",
        "F03": f"VAS_Releve_{d.strftime('%m%Y')}.pdf" if si["booked_copy"] == "1" else f"Relevé {mo} {d.year} Voyages Affaires Saône.pdf",
        "F04": f"Facture {n}.pdf",
        "F05": f"{n} Delorme Vasseur.pdf",
        "F06": f"Facture {n}.pdf",
        "F07": f"RIT_{n}.pdf",
        "F08": f"Note d'honoraires {n}.pdf",
        "F09": f"Scan_{(d + dt.timedelta(days=3)).strftime('%Y%m%d')}_1102.pdf",
        "F10": f"{n}.pdf",
        "F11": f"{n}.pdf",
        "F12": f"Facture FA Conseil {B.MOIS[int(n.split('-')[2]) - 1]} {n.split('-')[1]}.pdf" if code == "F12" else "",
        "F13": f"{n}.pdf",
        "F14": f"{n}.pdf",
        "F15": f"CC{n[2:]}.pdf",
        "F16": f"{n}.pdf",
    }[code]


def parse_lines(si):
    out = []
    for part in si["lines"].split("|"):
        desc, rest = part.rsplit(" = ", 1)
        amt, rate = rest.split(" (TVA ")
        out.append((desc, Decimal(amt), Decimal(rate.rstrip(" %)").replace(",", ".")) / 100))
    return out


def build(si):
    code = si["supplier"]
    sp = B.SUP[code]
    font, color, title, label, layout = STYLE[code]
    S = D.styles(8.8, font)
    d = B.dd(si["date"])
    due = B.dd(si["due"])
    lines = parse_lines(si)
    pdf_lines = list(lines)
    if si["trap"] == "T11" and si["pdf_days"]:
        # the PDF shows half a day less than the XML that Pennylane booked
        desc, amt, rate = lines[0]
        days = Decimal(si["days"])
        pdays = Decimal(si["pdf_days"])
        price = (amt / days).quantize(Decimal("0.01"))
        pdf_lines[0] = (desc.replace(f"({B.D.num(days, 1, '', ',')} j", f"({B.D.num(pdays, 1, '', ',')} j"), price * pdays, rate)
    story = []
    head = [D.P(sp["name"] if code != "F08" else "Maître Laure Vidal-Chassagne", "h1", S),
            D.P(("Avocat au Barreau de Lyon" if code == "F08" else f"{sp['form']}") + f" - {sp['address']}, {sp['cp']} {sp['city']}", "s", S),
            D.P(f"SIRET {B.fmt_siret(sp['siret'])} - TVA {sp['tva']}", "xs", S)]
    dv = [D.P("Destinataire", "xs", S), D.P("DELORME & VASSEUR CONSEIL", "b", S), D.P(B.EMP["address"], "n", S),
          D.P(f"{B.EMP['cp']} {B.EMP['city']}", "n", S), D.P(f"SIREN {B.fmt_siren(B.SIREN)} - TVA {B.EMP['tva']}", "xs", S)]
    if layout == "band":
        story.append(Table([[head]], colWidths=[174 * mm], style=[("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(color)),
                                                                   ("TEXTCOLOR", (0, 0), (-1, -1), colors.white)]))
        story.append(Spacer(1, 4 * mm))
        story.append(Table([["", dv]], colWidths=[94 * mm, 80 * mm]))
    elif layout == "right":
        story.append(Table([[dv, head]], colWidths=[80 * mm, 94 * mm], style=[("VALIGN", (0, 0), (-1, -1), "TOP")]))
    else:
        story += head
        story.append(Spacer(1, 6 * mm))
        story.append(Table([["", dv]], colWidths=[94 * mm, 80 * mm]))
    story.append(Spacer(1, 6 * mm))
    story.append(D.P(f"{title} N° {si['number']}", "h2", S))
    meta = [("Date", B.fd(d))]
    if code == "F01":
        meta = [("Date", B.fd(d)), ("Période", "du " + B.fd(d) + " au " + B.fd(B.dt.date(d.year, d.month + 2, 30) if d.month < 10 else B.dt.date(d.year, 12, 31))),
                ("Locaux", "27 rue de la Charité, 69002 Lyon - 3e étage, 640 m²"), ("Bail", "bail commercial du 01/07/2019")]
    if code in ("F12", "F13", "F14"):
        meta.append(("Client", "Delorme & Vasseur Conseil - mission(s) en sous-traitance"))
    meta.append(("Échéance", B.fd(due) if code not in ("F01",) else "à réception, payable d'avance"))
    story.append(D.kv_table(meta, [32 * mm, 140 * mm], S=S))
    story.append(Spacer(1, 4 * mm))
    rows = [["Désignation", "TVA", "Montant HT"]]
    ht = tva = Decimal(0)
    vat_groups = {}
    for desc, amt, rate in pdf_lines:
        rows.append([desc, f"{B.D.num(rate * 100, 1, '', ',').rstrip('0').rstrip(',')} %" if rate else "-", B.nfr(amt)])
        ht += amt
        tx = (amt * rate).quantize(Decimal("0.01"))
        tva += tx
        g = vat_groups.setdefault(rate, [Decimal(0), Decimal(0)])
        g[0] += amt
        g[1] += tx
    story.append(D.table(rows, [128 * mm, 18 * mm, 28 * mm], right=(1, 2), font_size=8.2, S=S, header_bg="#EEEEEE"))
    tot = [["Total HT", B.eur(ht)]]
    for rate in sorted(vat_groups):
        if rate:
            tot.append([f"TVA {B.D.num(rate * 100, 1, '', ',').rstrip('0').rstrip(',')} %", B.eur(vat_groups[rate][1])])
    tot.append(["Total TTC", B.eur(ht + tva)])
    story.append(Spacer(1, 2 * mm))
    story.append(Table([["", D.table(tot, [34 * mm, 30 * mm], header=False, right=(1,), S=S, bold_rows=(-1,))]],
                       colWidths=[110 * mm, 64 * mm]))
    story.append(Spacer(1, 5 * mm))
    if code == "F03":
        bk = [x for x in B.EXP if x["via"] == "agence" and x["date"][:7] == si["date"][:7]]
        if bk:
            story.append(D.P("Détail des réservations du mois", "h3", S))
            rr = [["Date", "Voyageur", "Prestation", "Mission (réf. client)", "TTC"]]
            for x in bk:
                rr.append([B.fd(B.dd(x["date"])), B.pname(x["person"]), x["notes"], x["mission"], B.nfr(Decimal(x["amount_ttc"]))])
            story.append(D.table(rr, [18 * mm, 32 * mm, 74 * mm, 26 * mm, 20 * mm], right=(4,), font_size=7, S=S))
            story.append(Spacer(1, 3 * mm))
    if code == "F09":
        story.append(D.P("Prime nette 9 053,26 € - taxe sur les conventions d'assurance (9 %) 806,74 € - total 9 860,00 €. "
                         "Opération exonérée de TVA (article 261 C du CGI).", "s", S))
    if code in ("F12", "F13", "F14"):
        story.append(D.P("Le détail des journées par mission correspond aux temps saisis dans l'outil de suivi du client.", "s", S))
    story.append(D.P(f"Règlement par virement - IBAN {B.fmt_iban(sp['iban'])}", "s", S))
    story.append(D.P("Pénalités de retard : trois fois le taux d'intérêt légal. Indemnité forfaitaire pour frais de recouvrement : 40 €. "
                     "Pas d'escompte pour paiement anticipé.", "xs", S))
    if si["channel"] == "pa_facturx":
        story.append(D.P("Facture électronique Factur-X transmise via plateforme agréée.", "xs", S))
    when = dt.datetime(d.year, d.month, d.day, 9, 30)
    pdf = D.pdf_bytes(story, title=f"{label} {si['number']}", author=sp["name"], creator=sp["name"],
                      margins=(18, 18, 16, 18))
    if si["channel"] == "pa_facturx":
        xl = [(str(i + 1), desc, Decimal(1), "C62", amt, amt, rate) for i, (desc, amt, rate) in enumerate(lines)]
        vg = {}
        for _, amt, rate in lines:
            g = vg.setdefault(rate, [Decimal(0), Decimal(0)])
            g[0] += amt
            g[1] += (amt * rate).quantize(Decimal("0.01"))
        seller = dict(name=sp["name"].upper(), legal_id=sp["siren"], scheme="0002", vat=sp["tva"], line1=sp["address"],
                      cp=sp["cp"], city=sp["city"])
        buyer = dict(name="DELORME & VASSEUR CONSEIL", legal_id=B.SIREN, scheme="0002", vat=B.EMP["tva"], line1=B.EMP["address"],
                     cp=B.EMP["cp"], city=B.EMP["city"])
        xml = FX.cii(number=si["number"], type_code="380", issue=d, seller=seller, buyer=buyer, lines=xl,
                     vat_groups=[(r, g[0], g[1]) for r, g in sorted(vg.items())], due=due, terms=f"{(due - d).days} jours",
                     iban=sp["iban"], notes=[("PMT", "Indemnité forfaitaire pour frais de recouvrement : 40 €.")])
        pdf = FX.embed(pdf, xml, when, title=f"Facture {si['number']}", author=sp["name"], tool=sp["name"])
    fn = fname(sp, si)
    return fn, pdf


def run():
    n = 0
    items = B.SINV
    if B.sample():
        want = {("F02", "pa_facturx"), ("F01", "email_pdf"), ("F03", "email_pdf"), ("F14", "pa_facturx")}
        seen, items = set(), []
        for si in B.SINV:
            k = (si["supplier"], si["channel"])
            if k in want and k not in seen and (si["supplier"] != "F14" or si["trap"] == "T11"):
                seen.add(k)
                items.append(si)
    for si in items:
        d = B.dd(si["date"])
        fn, pdf = build(si)
        folder = B.out("Facturacion", "Factures fournisseurs", d.strftime("%Y-%m"))
        p = os.path.join(folder, fn)
        if si["supplier"] in PAPER:
            tmp = p + ".clean.pdf"
            D.write_bytes(tmp, pdf)
            D.scan(tmp, p, seed=si["id"], when=dt.datetime(d.year, d.month, d.day, 9, 15))
            os.remove(tmp)
            with open(p, "rb") as f:
                pdf = f.read()
        else:
            D.write_bytes(p, pdf)
        FILES[si["id"]] = (fn, pdf)
        B.reg(p, "Pennylane", "facture_fournisseur", si["number"], si["supplier"], "", si["date"],
              {"pa_facturx": "Factur-X via plateforme", "email_pdf": "PDF reçu par email"}[si["channel"]]
              + (" - scan papier" if si["supplier"] in PAPER else "") + (f" - {si['trap']}" if si["trap"] else ""))
        n += 1
    return n
