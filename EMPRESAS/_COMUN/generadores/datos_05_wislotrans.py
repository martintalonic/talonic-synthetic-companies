"""Wisłotrans (05): build every document in DATOS from the ground truth.

Run from the EMPRESAS folder, after the truth tables:
    python3 _COMUN/generadores/verdad_05_wislotrans.py
    python3 _COMUN/generadores/datos_05_wislotrans.py --clean      # empties DATOS first
    python3 _COMUN/generadores/datos_05_wislotrans.py --samples    # one file of each type into MUESTRAS/05
    python3 _COMUN/generadores/datos_05_wislotrans.py --only cmr   # a single step

Steps: TMS exports; GPS, fuel and tolls; Comarch Optima; KSeF (FA(3) XML and UPO); CMR scans and phone photos;
file server (contracts, rate cards, claims); Outlook (three mailboxes); then the answer key in _CONTROL
(trampas_*.md, preguntas_y_respuestas.md). Deterministic: two runs give the same bytes."""
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main(argv):
    from d05 import base
    samples = "--samples" in argv
    base.set_sample(samples)
    only = argv[argv.index("--only") + 1] if "--only" in argv else None
    if ("--clean" in argv or samples) and os.path.isdir(base.OUT) and not only:
        shutil.rmtree(base.OUT)
    from d05 import tms, gps, optima, ksef, cmr, serwer, outlook, control
    steps = [("tms", "TMS KursPlan (CSV)", tms.run), ("gps", "GPS, paliwo, opłaty drogowe", gps.run),
             ("optima", "Comarch ERP Optima", optima.run), ("ksef", "KSeF FA(3) + UPO", ksef.run),
             ("cmr", "Skany CMR / POD", cmr.run), ("serwer", "Serwer plików", serwer.run),
             ("outlook", "Outlook", outlook.run)]
    if not samples:
        steps.append(("control", "Trampas y preguntas (_CONTROL)", control.run))
    t = time.time()
    for key, label, fn in steps:
        if only and key != only:
            continue
        t0 = time.time()
        print(f"{label}: {fn()}  ({time.time() - t0:.1f} s)", flush=True)
    print(f"total {time.time() - t:.1f} s")


if __name__ == "__main__":
    main(sys.argv[1:])
