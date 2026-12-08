"""Brote Sur - all 70 proposals of propuestas.csv into Archivos - Google Drive/Propuestas y presupuestos/<año>/.
Writes _CONTROL/verdad/propuestas_documentos.csv (proposal id -> file, pages, format, total)."""
import csv
import os

from .base import DRIVE, V, PROP
from . import propuestas as P
from . import prop_tpl as T
from . import prop_data as PD
from . import prop_b0, prop_b1, prop_b2, prop_b3, prop_b4  # noqa: F401  (register their briefs)

T.EXPLICIT.update({
    "PROP-25-01-v1": lambda: PD.lacteos_verano(1),
    "PROP-25-01-v2": lambda: PD.lacteos_verano(2),
    "PROP-25-06-v1": lambda: PD.northfield_spring(1),
    "PROP-25-06-v2": lambda: PD.northfield_spring(2),
    "PROP-26-07-v1": PD.echeverria,
    "PROP-X-09": PD.don_vicente_web,
    "PROP-26-01-v1": lambda: PD.aromos_web(1),
    "PROP-26-01-v2": lambda: PD.aromos_web(2),
})


def missing():
    return [p["id"] for p in PROP if p["id"] not in T.EXPLICIT and p["id"] not in T.REG]


def run(out_root=DRIVE, ids=None, truth=True, log=print):
    miss = missing()
    assert not miss or ids, f"propuestas sin contenido: {miss}"
    rows, seen = [], set()
    for p in PROP:
        if ids and p["id"] not in ids:
            continue
        spec = T.spec_for(p["id"])
        path, n, ctx = P.make(spec, out_root)
        rel = os.path.relpath(path, out_root)
        assert rel not in seen, ("nombre repetido", rel)
        seen.add(rel)
        tot = sum(i.amount for i in ctx["lines"]) + (ctx["adj"].amount if ctx["adj"] else 0)
        assert tot == ctx["total"], (p["id"], tot, ctx["total"])
        rows.append([p["id"], "Archivos - Google Drive/" + rel.replace(os.sep, "/"), spec["format"], spec.get("lang", "es"), n,
                     p["moneda"], f"{ctx['total']:.2f}", f"{ctx['adj'].amount:.2f}" if ctx["adj"] else "0.00",
                     ctx["adj"].desc if ctx["adj"] else ""])
    if truth and not ids:
        with open(os.path.join(V, "propuestas_documentos.csv"), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id", "archivo", "formato", "idioma", "paginas", "moneda", "importe_neto", "linea_ajuste", "linea_ajuste_concepto"])
            w.writerows(rows)
    log(f"  propuestas: {len(rows)} PDFs")
    return rows
