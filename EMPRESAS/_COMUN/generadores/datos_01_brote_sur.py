"""Brote Sur (01): build every document in DATOS from the ground truth.

Run from the EMPRESAS folder, after the truth tables:
    python3 _COMUN/generadores/verdad_01_brote_sur.py
    python3 _COMUN/generadores/datos_01_brote_sur.py            # add --clean to empty DATOS first

Order: Colppy, Mercado Pago and the internal sheets; contracts; payroll, taxes, financial statements and monotributo
certificates; ARCA invoices and Mis Comprobantes; withholding certificates; the 70 commercial proposals; the client
folders (content calendars, reports, media plans, briefs, trackers and delivery notes); Gmail (three mailboxes as
Google Takeout .mbox and .eml) and Google Meet (notes and transcripts); last, the extended plan (ficha §11: trial balances,
2024 statements, fixed assets, ART, income tax on wages, holidays, card, bank, services, petty cash, registrations,
policies, supplier onboarding, union dues, management reports, credentials) and the answer key. Deterministic: two runs
give the same bytes."""
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main(clean=False):
    t = time.time()
    from d01.base import OUT
    if clean and os.path.isdir(OUT):
        shutil.rmtree(OUT)
    from d01 import sistemas, contratos, cx_run, cx_control, extras, arca, retenciones, prop_all, cli_all, gmail_meet, ext_run
    steps = [
        ("Colppy, Mercado Pago, planillas", sistemas.run),
        ("Contratos (empresa, clientes, oficina)", contratos.contracts),
        ("Contratos y documentos de proveedores", lambda: len(cx_run.build_all())),
        ("Control de contratos", cx_control.run),
        ("Sueldos, impuestos, EECC, monotributo", extras.run),
        ("ARCA: facturas y Mis Comprobantes", arca.run),
        ("Certificados de retención", retenciones.run),
        ("Propuestas y presupuestos (70)", lambda: len(prop_all.run(log=lambda *a: None))),
        ("Carpetas de clientes", lambda: len(cli_all.run(log=lambda *a: None))),
        ("Gmail y Google Meet", gmail_meet.run),
        ("Plan extendido (ficha §11) y preguntas", ext_run.run),
    ]
    for label, fn in steps:
        t0 = time.time()
        print(f"{label}: {fn()}  ({time.time() - t0:.1f} s)", flush=True)
    print(f"total {time.time() - t:.1f} s")


if __name__ == "__main__":
    main(clean="--clean" in sys.argv)
