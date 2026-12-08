"""Garbí (10): build every document in DATOS from the ground truth.

Run from the EMPRESAS folder, after the truth tables:
    python3 _COMUN/generadores/verdad_10_garbi.py
    python3 _COMUN/generadores/datos_10_garbi.py --clean      # empties DATOS first
    python3 _COMUN/generadores/datos_10_garbi.py --sample     # one file of each type into MUESTRAS/10
Deterministic: two runs give the same bytes."""
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main(clean=False, sample=False, only=None):
    t = time.time()
    from d10.base import OUT, Out, ROOT
    if sample:
        Out.root = os.path.join(os.path.dirname(ROOT), "MUESTRAS", "10")
        Out.sample = True
        if os.path.isdir(Out.root):
            shutil.rmtree(Out.root)
    elif clean and os.path.isdir(OUT):
        shutil.rmtree(OUT)
    from d10 import verifactu, prestashop, amazon, recibidas, transportistas, banco, holded, gmail, trampas
    steps = [
        ("prestashop", "PrestaShop: exportaciones y albaranes", prestashop.run),
        ("amazon", "Amazon: informes, liquidaciones y facturas", amazon.run),
        ("verifactu", "Verifactu: facturas emitidas y registro", verifactu.run),
        ("recibidas", "Facturas recibidas", recibidas.run),
        ("transportistas", "Transportistas: etiquetas, manifiestos, facturas", transportistas.run),
        ("banco", "Banco (Norma 43) y TPV", banco.run),
        ("holded", "Holded: exportaciones y modelo 303", holded.run),
        ("gmail", "Gmail: cuatro buzones", gmail.run),
        ("trampas", "Trampas y preguntas (_CONTROL)", trampas.run),
    ]
    for key, label, fn in steps:
        if only and key not in only:
            continue
        t0 = time.time()
        print(f"{label}: {fn(sample=sample)}  ({time.time() - t0:.1f} s)", flush=True)
    print(f"total {time.time() - t:.1f} s")


if __name__ == "__main__":
    args = sys.argv[1:]
    only = [a[7:] for a in args if a.startswith("--only=")]
    main(clean="--clean" in args, sample="--sample" in args, only=only[0].split(",") if only else None)
