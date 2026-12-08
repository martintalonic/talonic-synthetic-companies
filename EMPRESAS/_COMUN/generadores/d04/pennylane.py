"""Pennylane exports: FEC, grand livre, balance, customer and supplier invoice lists.

The FEC follows article A. 47 A-1 of the Livre des procédures fiscales: 18 tab-separated columns, dates AAAAMMJJ,
comma decimals, ISO 8859-15, file name SIRENFECAAAAMMJJ.txt (closing date of the fiscal year)."""
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal

from . import base as B
from .base import D

JLIB = {"AN": "A nouveaux", "VT": "Journal des ventes", "HA": "Journal des achats", "BQ": "Banque Rhodanienne de Crédit",
        "OD": "Opérations diverses", "PAIE": "Journal de paie", "NDF": "Notes de frais"}
ACC_LIB = {r["account"]: r["label"] for r in B.BAL}


def _lettering():
    """Letter 411/401 lines by invoice: invoice + payments (+ credit note) when the balance is zero."""
    groups = defaultdict(list)
    for i, g in enumerate(B.GL):
        if g["account"] in ("411000", "401000") and g["journal"] != "AN":
            key = (g["account"], g["aux"], g["piece"])
            groups[key].append(i)
    # credit notes letter with the invoice they cancel
    ref = {i["number"]: i["ref"] for i in B.INV if i["doc"] == "avoir"}
    merged = defaultdict(list)
    for (acc, aux, piece), idx in groups.items():
        target = ref.get(piece, piece)
        merged[(acc, aux, target)] += idx
    letters = {}
    n = 0
    for key in sorted(merged):
        idx = merged[key]
        bal = sum(Decimal(B.GL[i]["debit"]) - Decimal(B.GL[i]["credit"]) for i in idx)
        if bal == 0 and len(idx) > 1:
            n += 1
            code = ""
            k = n
            while k:
                k, r = divmod(k - 1, 26)
                code = chr(65 + r) + code
            last = max(B.GL[i]["date"] for i in idx)
            for i in idx:
                letters[i] = (code.rjust(2, "A"), last)
    return letters


def fec():
    cols = ["JournalCode", "JournalLib", "EcritureNum", "EcritureDate", "CompteNum", "CompteLib", "CompAuxNum", "CompAuxLib",
            "PieceRef", "PieceDate", "EcritureLib", "Debit", "Credit", "EcritureLet", "DateLet", "ValidDate", "Montantdevise",
            "Idevise"]
    let = _lettering()
    lines = ["\t".join(cols)]
    for i, g in enumerate(B.GL):
        d = B.dd(g["date"])
        valid = min(d + dt.timedelta(days=3), dt.date(2026, 12, 4))
        lt, dl = let.get(i, ("", ""))
        lines.append("\t".join([
            g["journal"], JLIB[g["journal"]], g["num"], d.strftime("%Y%m%d"), g["account"], g["account_label"],
            g["aux"], g["aux_label"], g["piece"], B.dd(g["piece_date"]).strftime("%Y%m%d"), g["label"].replace("\t", " "),
            B.D.num(Decimal(g["debit"]), 2, "", ","), B.D.num(Decimal(g["credit"]), 2, "", ","), lt,
            B.dd(dl).strftime("%Y%m%d") if dl else "", valid.strftime("%Y%m%d"), "", ""]))
    p = B.out("Contabilidad - Pennylane", f"{B.SIREN}FEC20270531.txt")
    D.ensure_dir(p)
    with open(p, "w", encoding="iso8859_15", newline="") as f:
        f.write("\r\n".join(lines) + "\r\n")
    B.reg(p, "Pennylane", "fec", fecha=B.END, nota=f"{len(lines) - 1} lignes, exercice 01/06/2026 - 31/05/2027 (à date du 30/11/2026)")
    return p


def grand_livre():
    by_acc = defaultdict(list)
    for g in B.GL:
        by_acc[g["account"]].append(g)
    rows = [["Delorme & Vasseur Conseil - Grand livre général"], ["Exercice du 01/06/2026 au 31/05/2027 - Période du 01/06/2026 au 30/11/2026"],
            [], ["Date", "Journal", "N° écriture", "Pièce", "Compte auxiliaire", "Libellé", "Débit", "Crédit", "Solde"]]
    bold = [0, 3]
    for acc in sorted(by_acc):
        rows.append([f"{acc} - {ACC_LIB.get(acc, '')}"])
        bold.append(len(rows) - 1)
        bal = Decimal(0)
        td = tc = Decimal(0)
        for g in by_acc[acc]:
            de, cr = Decimal(g["debit"]), Decimal(g["credit"])
            bal += de - cr
            td += de
            tc += cr
            rows.append([B.dd(g["date"]), g["journal"], g["num"], g["piece"], g["aux"], g["label"], de or None, cr or None, bal])
        rows.append(["", "", "", "", "", f"Total compte {acc}", td, tc, bal])
        bold.append(len(rows) - 1)
        rows.append([])
    p = B.out("Contabilidad - Pennylane", "Grand livre 2026-2027 au 30-11-2026.xlsx")
    D.xlsx(p, [dict(name="Grand livre", rows=rows, bold_rows=bold, freeze="A5", header_fill=None,
                    widths={"A": 11, "B": 7, "C": 11, "D": 18, "E": 14, "F": 58, "G": 13, "H": 13, "I": 14})],
           creator="Pennylane", when=dt.datetime(2026, 12, 7, 10, 12))
    B.reg(p, "Pennylane", "grand_livre", fecha=B.END)
    return p


def balance():
    rows = [["Delorme & Vasseur Conseil - Balance générale au 30/11/2026"], ["Exercice 2026-2027 (01/06/2026 - 31/05/2027)"], [],
            ["Compte", "Intitulé", "Mouvements débit", "Mouvements crédit", "Solde débiteur", "Solde créditeur"]]
    bold = [0, 3]
    cls = None
    tot = [Decimal(0)] * 4
    sub = [Decimal(0)] * 4
    CLASSES = {"1": "Classe 1 - Comptes de capitaux", "2": "Classe 2 - Comptes d'immobilisations",
               "4": "Classe 4 - Comptes de tiers", "5": "Classe 5 - Comptes financiers", "6": "Classe 6 - Comptes de charges",
               "7": "Classe 7 - Comptes de produits"}
    for r in B.BAL:
        de, cr = Decimal(r["debit"]), Decimal(r["credit"])
        if de == 0 and cr == 0:
            continue
        c = r["account"][0]
        if c != cls:
            if cls:
                rows.append(["", f"Total {CLASSES[cls]}"] + sub)
                bold.append(len(rows) - 1)
            cls = c
            sub = [Decimal(0)] * 4
        s = de - cr
        vals = [de, cr, s if s > 0 else Decimal(0), -s if s < 0 else Decimal(0)]
        sub = [a + b for a, b in zip(sub, vals)]
        tot = [a + b for a, b in zip(tot, vals)]
        rows.append([r["account"], r["label"]] + vals)
    rows.append(["", f"Total {CLASSES[cls]}"] + sub)
    bold.append(len(rows) - 1)
    rows.append(["", "TOTAL GÉNÉRAL"] + tot)
    bold.append(len(rows) - 1)
    p = B.out("Contabilidad - Pennylane", "Balance générale au 30-11-2026.xlsx")
    D.xlsx(p, [dict(name="Balance", rows=rows, bold_rows=bold, freeze="A5", header_fill=None,
                    widths={"A": 10, "B": 52, "C": 16, "D": 16, "E": 16, "F": 16})],
           creator="Pennylane", when=dt.datetime(2026, 12, 7, 10, 14))
    B.reg(p, "Pennylane", "balance", fecha=B.END)
    return p


def factures_clients():
    rows = [["Numéro", "Date d'émission", "Date d'échéance", "Client", "SIREN client", "Libellé", "Montant HT", "TVA",
             "Montant TTC", "Reste à payer", "Statut", "Date du dernier paiement", "Format", "Envoi", "Catégorie analytique"]]
    for i in B.INV:
        if i["date"] < "2026-06-01":
            continue
        c = B.CLI[i["client"]]
        m = B.MIS[i["mission"]]
        status = {"Payée": "Payée", "En retard": "En retard", "À venir": "À venir", "Imputé": "Avoir imputé",
                  "Annulée (avoir)": "Annulée"}[i["status"]]
        lib = {"regie": f"Honoraires {m['harvest_name']} - {i['period']}", "acompte": f"Acompte {m['harvest_name']}",
               "jalon": f"Échéance {m['harvest_name']}", "solde": f"Solde {m['harvest_name']}",
               "avoir": f"Avoir s/ {i['ref']}"}[i["kind"]]
        rows.append([i["number"], B.dd(i["date"]), B.dd(i["due"]), c["name_pennylane"], c["siren"], lib, Decimal(i["ht"]),
                     Decimal(i["tva"]), Decimal(i["ttc"]), Decimal(i["balance"]) if i["doc"] == "facture" else Decimal(0),
                     status, B.dd(i["paid_date"]) if i["paid_date"] else None, "Factur-X",
                     "Chorus Pro" if i["chorus"] == "true" else "Email", f"Mission: {i['mission']}"])
    p = B.out("Contabilidad - Pennylane", "Export factures clients 07-12-2026.xlsx")
    D.xlsx(p, [dict(name="Factures clients", rows=rows, autofilter=True)], creator="Pennylane",
           when=dt.datetime(2026, 12, 7, 10, 20))
    B.reg(p, "Pennylane", "liste_factures_clients", fecha=B.TODAY, nota=f"{len(rows) - 1} documents")
    return p


def factures_fournisseurs():
    rows = [["Fournisseur", "SIREN", "Numéro de facture", "Date", "Date d'échéance", "Catégorie", "Montant HT", "TVA",
             "Montant TTC", "Statut", "Date de paiement", "Source", "Justificatif"]]
    for s in B.SINV:
        sp = B.SUP[s["supplier"]]
        rows.append([sp["name"].upper(), sp["siren"], s["number"], B.dd(s["date"]), B.dd(s["due"]), sp["category"],
                     Decimal(s["ht"]), Decimal(s["tva"]), Decimal(s["ttc"]),
                     "Payée" if s["paid_date"] else "À payer", B.dd(s["paid_date"]) if s["paid_date"] else None,
                     "Plateforme (Factur-X)" if s["channel"] == "pa_facturx" else "Email (PDF)", "Oui"])
    p = B.out("Contabilidad - Pennylane", "Export factures fournisseurs 07-12-2026.xlsx")
    D.xlsx(p, [dict(name="Factures fournisseurs", rows=rows, autofilter=True)], creator="Pennylane",
           when=dt.datetime(2026, 12, 7, 10, 22))
    B.reg(p, "Pennylane", "liste_factures_fournisseurs", fecha=B.TODAY, nota=f"{len(rows) - 1} factures")
    return p


def run():
    fec()
    grand_livre()
    balance()
    factures_clients()
    factures_fournisseurs()
    return 5
