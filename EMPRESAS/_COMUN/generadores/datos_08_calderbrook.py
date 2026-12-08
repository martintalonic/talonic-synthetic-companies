"""Calderbrook (08): build every document in DATOS from the ground truth.

Run from the EMPRESAS folder, after the truth tables:
    python3 _COMUN/generadores/verdad_08_calderbrook.py
    python3 _COMUN/generadores/datos_08_calderbrook.py            # add --clean to empty DATOS first
    python3 _COMUN/generadores/datos_08_calderbrook.py --samples  # one of each type into MUESTRAS/08

Order: Arthur Online exports and statement runs; Fixflo exports and quotes; Xero; bank; OneDrive (tenancy documents,
compliance certificates, contractor invoices, memoranda of sale); Outlook (attachments are the OneDrive files).
Deterministic: two runs give the same bytes. Writes verdad/onedrive_documentos.csv and verdad/correos.csv."""
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main(clean=False, samples=False):
    t = time.time()
    from d08.base import OUT, SAMPLES, Target, V, D
    from d08 import arthur, fixflo, xero, banco, tenancy, compliance, contractors, outlook
    if samples:
        if os.path.isdir(SAMPLES):
            shutil.rmtree(SAMPLES)
        T = Target(SAMPLES, sample=True)
        for m in (arthur, fixflo, xero, banco, tenancy, compliance, contractors, outlook):
            m.samples(T)
        print(f"{len(T.written)} samples in {SAMPLES} ({time.time() - t:.1f} s)")
        return
    if clean and os.path.isdir(OUT):
        shutil.rmtree(OUT)
    T = Target(OUT)
    docs = []

    def log(kind, key, path):
        docs.append({"type": kind, "record": key, "path": os.path.relpath(path, OUT)})
        outlook.DOCREG[(kind, key)] = path

    steps = [
        ("Arthur Online (CSV + statement runs)", lambda: arthur.run(T)),
        ("Fixflo (CSV + quotes)", lambda: fixflo.run(T)),
        ("Xero", lambda: xero.run(T)),
        ("Bank statements", lambda: banco.run(T)),
        ("OneDrive: tenancy documents", lambda: tenancy.run(T, log)),
        ("OneDrive: compliance certificates", lambda: compliance.run(T, log)),
        ("OneDrive: contractor invoices and memoranda of sale", lambda: contractors.run(T, log)),
        ("Outlook (4 shared mailboxes)", lambda: outlook.run(T)),
    ]
    for label, fn in steps:
        t0 = time.time()
        print(f"{label}: {fn()}  ({time.time() - t0:.1f} s)", flush=True)
    # quotes are logged by file name: Fixflo quote PDFs
    for w in sorted(os.listdir(os.path.join(OUT, "Mantenimiento - Fixflo", "Quotes"))):
        docs.append({"type": "quote", "record": "", "path": os.path.join("Mantenimiento - Fixflo", "Quotes", w)})
    D.write_text(os.path.join(V, "onedrive_documentos.csv"),
                 "﻿" + D.csv_text([["type", "record", "path"]] + [[d["type"], d["record"], d["path"]] for d in docs], sep=",", lineterm="\n"), "utf-8")
    from d08 import control
    print(f"Traps and questions (_CONTROL): {control.run()} questions")
    n = sum(len(fs) for _, _, fs in os.walk(OUT))
    print(f"files in DATOS: {n}  total {time.time() - t:.1f} s")


if __name__ == "__main__":
    main(clean="--clean" in sys.argv, samples="--samples" in sys.argv)
