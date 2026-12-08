"""Medivalle (07): build every document in DATOS from the ground truth.

Run from the EMPRESAS folder, after the truth tables:
    python3 _COMUN/generadores/verdad_07_medivalle.py
    python3 _COMUN/generadores/datos_07_medivalle.py --clean      # empty DATOS first
    python3 _COMUN/generadores/datos_07_medivalle.py --sample     # one document of each type into MUESTRAS/07

Order: TeamSystem exports; FatturaPA/SdI (issued, received, TD18); the file server (quality and regulatory, logistics,
data sheets, tenders, purchasing and administration); PEC; Outlook. Writes verdad/*_documentos.csv with the file of
every record. Deterministic: two runs give the same bytes."""
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main(clean=False, sample=False):
    t = time.time()
    from d07 import base
    if sample:
        dest = os.path.join(base.REPO, "MUESTRAS", "07")
        if os.path.isdir(dest):
            shutil.rmtree(dest)
        base.set_out(dest, sample=True)
    elif clean and os.path.isdir(base.out()):
        shutil.rmtree(base.out())
    from d07 import teamsystem, fatturapa, qualita, logistica, schede, gare, acquisti, pec, outlook
    steps = [("TeamSystem", teamsystem.run), ("FatturaPA / SdI", fatturapa.run), ("Server: qualità e regolatorio", qualita.run),
             ("Server: logistica (DDT)", logistica.run), ("Server: schede tecniche", schede.run), ("Server: gare", gare.run),
             ("Server: acquisti, commerciale, personale", acquisti.run), ("PEC", pec.run), ("Outlook", outlook.run)]
    for label, fn in steps:
        t0 = time.time()
        print(f"{label}: {fn()}  ({time.time() - t0:.1f} s)", flush=True)
    base.REG.write()
    if not sample:
        from d07 import trampas
        print(f"Trampas y preguntas: {trampas.run()}")
    print(f"total {time.time() - t:.1f} s")


if __name__ == "__main__":
    main(clean="--clean" in sys.argv, sample="--sample" in sys.argv)
