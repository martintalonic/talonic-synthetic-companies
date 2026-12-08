"""Lindqvist Nordic Group (09): build every document in DATOS from the ground truth.

Run from the EMPRESAS folder, after the truth tables:
    python3 _COMUN/generadores/verdad_09_lindqvist.py
    python3 _COMUN/generadores/datos_09_lindqvist.py            # --clean empties DATOS first; --muestras writes one of each to MUESTRAS/09

Order: Fortnox (NG, SE), SAP (DE), Sage and OneDrive (UK), Spain's PDFs, Intercompany, SharePoint, consolidation, Outlook
(last: it attaches files the other steps wrote). Writes _CONTROL/verdad/documentos.csv and correos.csv. Deterministic."""
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main(clean=False, samples=False):
    t = time.time()
    from d09 import base as B
    if samples:
        B.use_samples()
    if (clean or samples) and os.path.isdir(B.Out.base):
        shutil.rmtree(B.Out.base)
    from d09 import fortnox, sap, sage, spain, ic_docs, sharepoint, konsol, others, outlook, supplier_pdf
    steps = [("Fortnox (NG, SE)", fortnox.run), ("Fortnox: supplier invoice images", supplier_pdf.run), ("SAP (DE)", sap.run), ("Sage and OneDrive (UK)", sage.run),
             ("Spain: PDFs", spain.run), ("Intercompany", ic_docs.run), ("SharePoint", sharepoint.run),
             ("Consolidation workbooks", konsol.run), ("UK and Spain: agreements and minutes", others.run), ("Outlook", outlook.run)]
    for label, fn in steps:
        t0 = time.time()
        print(f"{label}: {fn(sample=samples)}  ({time.time() - t0:.1f} s)", flush=True)
    if not samples:
        from comun import write_csv
        B.DOCS.sort(key=lambda r: r["path"])
        write_csv(B.TRUTH, "documentos.csv", B.DOCS)
        write_csv(B.TRUTH, "correos.csv", outlook.ROWS)
        from d09 import control
        print("Trampas y preguntas:", control.run())
        os.makedirs(os.path.join(B.CTRL_DIR, "resultados"), exist_ok=True)
    n = sum(len(fs) for _, _, fs in os.walk(B.Out.base))
    print(f"{n} files in {B.Out.base}  ·  total {time.time() - t:.1f} s")


if __name__ == "__main__":
    main(clean="--clean" in sys.argv, samples="--muestras" in sys.argv)
