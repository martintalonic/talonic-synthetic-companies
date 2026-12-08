"""Chorus Pro (public e-invoicing portal): export of the invoices issued with their status, the status history, and one
deposit summary per invoice. Statuses and fields are the ones the portal shows to a supplier."""
import datetime as dt
import os
from decimal import Decimal

from . import base as B
from .base import D

S = D.styles(8.8, "Helvetica")
TYPE_DEST = {"collectivite": "Collectivité territoriale (EPCI)", "hopital": "Établissement public de santé",
             "syndicat": "Syndicat mixte", "oph": "Office public de l'habitat", "epic": "Établissement public (EPIC)",
             "epa": "Établissement public administratif", "commune": "Collectivité territoriale (commune)"}


def run():
    n = 0
    folder = B.out("Facturacion", "Chorus Pro")
    last = {}
    for r in B.CHS:
        last[r["invoice"]] = r
    rows = [["Numéro de facture", "Identifiant Chorus Pro", "Type de facture", "Cadre de facturation", "Date de facture",
             "Date de dépôt", "Destinataire", "SIRET destinataire", "Code service", "Numéro d'engagement", "Montant HT",
             "Montant TVA", "Montant TTC", "Statut", "Date du statut", "Motif"]]
    for c in B.CHD:
        i = B.INV_BY[c["invoice"]]
        cl = B.CLI[c["client"]]
        st = last[c["invoice"]]
        rows.append([c["invoice"], c["chorus_id"], "Facture", "A1 - Dépôt par un fournisseur d'une facture",
                     B.fd(B.dd(i["date"])), B.fd(B.dd(c["deposit"])), cl["legal_name"], cl["siret"], c["code_service"],
                     c["engagement"], B.nfr_plain(Decimal(i["ht"])), B.nfr_plain(Decimal(i["tva"])), B.nfr_plain(Decimal(i["ttc"])),
                     st["status"], B.fd(B.dd(st["date"])), st["motif"]])
    p = os.path.join(folder, "Export factures émises - Chorus Pro - 07-12-2026.csv")
    D.write_text(p, "﻿" + D.csv_text(rows, sep=";"))
    B.reg(p, "Chorus Pro", "export_factures_emises", fecha=B.TODAY, nota=f"{len(rows) - 1} factures")
    n += 1
    rows = [["Identifiant Chorus Pro", "Numéro de facture", "Date", "Statut", "Motif / commentaire"]]
    for r in B.CHS:
        rows.append([r["chorus_id"], r["invoice"], B.fd(B.dd(r["date"])), r["status"], r["motif"]])
    p = os.path.join(folder, "Historique des statuts - Chorus Pro - 07-12-2026.csv")
    D.write_text(p, "﻿" + D.csv_text(rows, sep=";"))
    B.reg(p, "Chorus Pro", "historique_statuts", fecha=B.TODAY, nota=f"{len(rows) - 1} changements de statut")
    n += 1
    deps = B.CHD if not B.sample() else [c for c in B.CHD if c["invoice"] == "FAC-2026-0184"]
    for c in deps:
        i = B.INV_BY[c["invoice"]]
        cl = B.CLI[c["client"]]
        dep = B.dd(c["deposit"])
        story = [D.P("Chorus Pro", "h1", S), D.P("Récapitulatif du dépôt de facture", "h2", S), D.Spacer(1, 3)]
        kv = [("Identifiant de la facture", c["chorus_id"]), ("Numéro de facture", c["invoice"]),
              ("Mode de dépôt", "Dépôt PDF signé - Factur-X (portail)"), ("Cadre de facturation", "A1 - Facture de prestation"),
              ("Date de dépôt", f"{B.fd(dep)} à {9 + int(c['chorus_id'][-1]) % 6}:{int(c['chorus_id'][-3:-1]) % 60:02d}"),
              ("Fournisseur", f"DELORME & VASSEUR CONSEIL - SIRET {B.EMP['siret']}"),
              ("Destinataire", f"{cl['legal_name']} - SIRET {cl['siret']}"),
              ("Type de destinataire", TYPE_DEST.get(cl["public_category"], "Entité publique")),
              ("Code service", c["code_service"] or "(non renseigné)"),
              ("Numéro d'engagement", c["engagement"] or "(non renseigné)"),
              ("Date de facture", B.fd(B.dd(i["date"]))), ("Montant HT", B.eur(Decimal(i["ht"]))),
              ("Montant TTC", B.eur(Decimal(i["ttc"]))), ("Pièce jointe principale", f"{c['invoice']}.pdf"),
              ("Statut au dépôt", "Mise à disposition du destinataire")]
        story.append(D.kv_table(kv, [60 * D.mm, 110 * D.mm], font_size=8.5, S=S, grid=True))
        story.append(D.Spacer(1, 6))
        story.append(D.P("Le délai global de paiement court à compter de la date de réception de la facture par le destinataire, "
                         "soit la date de mise à disposition indiquée ci-dessus.", "s", S))
        p = os.path.join(folder, "Accusés de dépôt", f"Récapitulatif dépôt {c['chorus_id']} - {c['invoice']}.pdf")
        D.build_pdf(p, story, title=f"Récapitulatif de dépôt {c['chorus_id']}", author="Chorus Pro", creator="Chorus Pro")
        B.reg(p, "Chorus Pro", "recapitulatif_depot", c["invoice"], c["client"], i["mission"], c["deposit"])
        n += 1
    return n
