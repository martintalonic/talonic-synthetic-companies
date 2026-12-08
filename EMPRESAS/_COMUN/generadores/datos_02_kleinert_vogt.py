"""Kleinert & Vogt (02): build every file in DATOS from the ground truth.

Run from the EMPRESAS folder, after the truth tables:
    python3 _COMUN/generadores/verdad_02_kleinert_vogt.py
    python3 _COMUN/generadores/datos_02_kleinert_vogt.py --clean      # empties DATOS first
    python3 _COMUN/generadores/datos_02_kleinert_vogt.py --muestras   # one of each document type into MUESTRAS/02

System exports (SAP Business One, DATEV, HubSpot, Personio) cover the whole period (Jan 2025 - Nov 2026). Documents
(Outlook, SharePoint, e-invoices, Teams) cover Jun - Nov 2026 (kv02.base.DOC_FROM) plus the earlier documents that the
key facts need. Deterministic: two runs give the same bytes. The file <-> record tables are written to
_CONTROL/verdad/*_documentos.csv."""
import importlib
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

STEPS = [
    ("SAP Business One (Tabellenexport)", "sap", "export_all"),
    ("DATEV (Buchungsstapel, Stammdaten, OPOS, SuSa)", "datev", "export_all"),
    ("HubSpot (CSV-Export)", "hubspot", "run"),
    ("Personio (Export)", "personio", "run"),
    ("SharePoint: Verträge", "vertraege", "run"),
    ("SharePoint: Einkauf", "einkauf", "run"),
    ("SharePoint: Zertifikate", "zert", "run"),
    ("SharePoint: Qualitätsmanagement", "qm", "run"),
    ("SharePoint: Vertrieb", "vertrieb", "run"),
    ("E-Rechnungen (XRechnung, ZUGFeRD, PDF, Scans)", "einvoice", "run"),
    ("Outlook", "outlook", "run"),
    ("Teams", "teams", "run"),
]


def _short(res):
    if isinstance(res, dict):
        return {k: v for k, v in res.items() if not isinstance(v, (list, tuple))}
    return res


def main(clean=False, sample=False, only=None):
    t = time.time()
    from kv02 import base
    if sample:
        base.set_sample_mode(True)
    root = base.OUT_ROOT
    if (clean or sample) and os.path.isdir(root) and not only:
        shutil.rmtree(root)
    for label, mod, fn in STEPS:
        if only and mod not in only:
            continue
        t0 = time.time()
        m = importlib.import_module(f"kv02.{mod}")
        res = getattr(m, fn)()
        print(f"{label}: {_short(res)}  ({time.time() - t0:.1f} s)", flush=True)
    if sample:  # one month of each monthly DATEV file is enough to show the format
        import glob
        for sub in ("Buchungsstapel", "OPOS"):
            for p in glob.glob(os.path.join(root, base.F["datev"], sub, "*")):
                if "2026-07" not in os.path.basename(p):
                    os.remove(p)
    if not only:
        print("Dokumententabellen:", base.write_registries())
    n, size = base.count_files(root)
    print(f"{n} Dateien, {size / 1e6:.1f} MB in {root}")
    print(f"total {time.time() - t:.1f} s")


if __name__ == "__main__":
    args = sys.argv[1:]
    only = [a.split("=", 1)[1] for a in args if a.startswith("--only=")]
    only = only[0].split(",") if only else None
    main(clean="--clean" in args, sample="--muestras" in args, only=only)
