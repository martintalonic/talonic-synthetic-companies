"""Serra do Ipê (06): build every document in DATOS from the ground truth.

Run from the EMPRESAS folder, after the truth tables:
    python3 _COMUN/generadores/verdad_06_serra_do_ipe.py
    python3 _COMUN/generadores/datos_06_serra_do_ipe.py --clean      # full run into DATOS (empties it first)
    python3 _COMUN/generadores/datos_06_serra_do_ipe.py --muestras   # one of each document type into MUESTRAS/06

Order: Sienge exports; NF-e and NFS-e; measurements; contracts; Drive (schedules, budgets, photos, photo reports);
WhatsApp; site diary; bank; Gmail (last, because it attaches files built by the previous steps). Writes the
*_documentos.csv tables into _CONTROL/verdad in the full run. Deterministic: two runs give the same bytes."""
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main(clean=False, sample=False):
    t = time.time()
    from d06 import base
    if sample:
        base.Out.root, base.Out.sample = base.MUESTRAS, True
        if os.path.isdir(base.MUESTRAS):
            shutil.rmtree(base.MUESTRAS)
    elif clean and os.path.isdir(base.DATOS):
        shutil.rmtree(base.DATOS)
    from d06 import sienge, nfse, nfe, medicoes, contratos, obras, whatsapp, diario, banco, gmail
    res = {}
    steps = [
        ("Sienge", "sienge", sienge.run),
        ("NFS-e emitidas y recibidas", "nfse", nfse.run),
        ("NF-e recibidas", "nfe", nfe.run),
        ("Boletines de medición", "medicoes", medicoes.run),
        ("Contratos y aditivos", "contratos", contratos.run),
        ("Drive: cronogramas, presupuestos, fotos", "obras", obras.run),
        ("WhatsApp", "whatsapp", whatsapp.run),
        ("Diario de obra", "diario", diario.run),
        ("Banco", "banco", banco.run),
        ("Gmail", "gmail", gmail.run),
    ]
    for label, key, fn in steps:
        t0 = time.time()
        res[key] = fn()
        n = len(res[key][0]) if isinstance(res[key], tuple) else (res[key] if isinstance(res[key], int) else len(res[key]))
        print(f"{label}: {n}  ({time.time() - t0:.1f} s)", flush=True)
    if not sample:
        from d06 import indices
        indices.write(res)
    print(f"total {time.time() - t:.1f} s")


if __name__ == "__main__":
    main(clean="--clean" in sys.argv, sample="--muestras" in sys.argv)
