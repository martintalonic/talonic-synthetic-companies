"""Delorme & Vasseur Conseil (04): build every document in DATOS from the ground truth.

Run from anywhere, after the truth tables:
    python3 _COMUN/generadores/verdad_04_delorme_vasseur.py
    python3 _COMUN/generadores/datos_04_delorme_vasseur.py --clean      # empty DATOS first
    python3 _COMUN/generadores/datos_04_delorme_vasseur.py --muestras   # one of each type into MUESTRAS/04
    python3 _COMUN/generadores/datos_04_delorme_vasseur.py --only harvest,factures

Order: Harvest, Pennylane, customer invoices (Factur-X), supplier invoices, Chorus Pro, PayFit, SharePoint (client
files, proposals, lettres de mission, deliverables), Teams, Outlook. Deterministic: two runs give the same bytes."""
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main(argv):
    t = time.time()
    from d04 import base as B
    clean = "--clean" in argv
    muestras = "--muestras" in argv
    only = None
    if "--only" in argv:
        only = set(argv[argv.index("--only") + 1].split(","))
    root = B.MUESTRAS if muestras else B.DATOS
    if (clean or muestras) and os.path.isdir(root):
        shutil.rmtree(root)
    B.set_root(root, sample=muestras)
    from d04 import harvest, pennylane, factures, fournisseurs, chorus, payfit, sharepoint, teams, outlook
    steps = [
        ("harvest", "Harvest (exports CSV)", harvest.run),
        ("pennylane", "Pennylane (FEC, grand livre, balance, listes)", pennylane.run),
        ("factures", "Factures clients Factur-X", factures.run),
        ("fournisseurs", "Factures fournisseurs", fournisseurs.run),
        ("chorus", "Chorus Pro", chorus.run),
        ("payfit", "PayFit", payfit.run),
        ("sharepoint", "SharePoint", sharepoint.run),
        ("teams", "Teams", teams.run),
        ("outlook", "Outlook", outlook.run),
    ]
    for key, label, fn in steps:
        if only and key not in only:
            continue
        t0 = time.time()
        print(f"{label}: {fn()}  ({time.time() - t0:.1f} s)", flush=True)
    if not only:
        B.write_docs_table()
    print(f"total {time.time() - t:.1f} s")


if __name__ == "__main__":
    main(sys.argv[1:])
