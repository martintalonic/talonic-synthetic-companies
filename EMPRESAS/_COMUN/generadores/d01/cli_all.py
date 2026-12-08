"""Brote Sur - every document in Clientes/: content calendars (grillas) of the eight retainers, monthly and quarterly
reports, media plans, and the project documents (briefs, trackers, signed delivery notes). Writes the truth files
_CONTROL/verdad/clientes_documentos.csv (one row per file) and _CONTROL/verdad/entregables.csv (one row per grilla row)."""
import csv
import os

from .base import V, CLI, DRIVE
from . import clientes as C, cli_banks as CB, cli_docs as K

RET = ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8"]
SAMPLES = [  # approved samples, built by clientes.py
    ("brief", "R1", "P-26-09", "brief_pdf", C.brief_lacteos_dn26),
    ("seguimiento", "P12", "P-25-11", "seguimiento", C.seguimiento_ng),
    ("acta", "P12", "P-25-11", "acta", C.remito_ng),
]


def _pages(path):
    from pypdf import PdfReader
    return len(PdfReader(path).pages)


def run(out_root=None, clients=None, docs=True, plans=True, truth=True, log=print):
    base = os.path.join(out_root, "Clientes") if out_root else C.CLIENTES
    root = os.path.dirname(base)
    rel = lambda p: os.path.relpath(p, root)  # noqa: E731
    files, ent = [], []
    for c in clients or RET:
        n_g = n_r = 0
        for y, m in CB.months(c):
            p, st = C.grilla(c, y, m, base=base)
            n_g += 1
            ret = [o for o in st["posts"] if not o.get("camp")]
            files.append(dict(archivo=rel(p), tipo="grilla", cliente=c, proyecto="", periodo=f"{y}-{m:02d}",
                              paginas_o_filas=len(st["posts"]), planificadas=len(ret), publicadas=sum(1 for o in ret if o["m"]),
                              campaña=sum(1 for o in st["posts"] if o.get("camp")),
                              reels=sum(1 for o in ret if o["formato"] == "Reel" and o["m"]),
                              interacciones=st["inter"], alcance=st["reach_ig"], seguidores=sum(st["fol"].values()),
                              nota="; ".join(sorted({o["status"] for o in st["posts"] if o.get("status") != "Publicado"}))))
            sc = C.scope(c, y, m)
            for o in st["posts"]:
                mm = o["m"] or {}
                ent.append(dict(cliente=c, contrato=sc["contrato"], periodo=f"{y}-{m:02d}", n=o["n"], fecha=o["fecha"].isoformat(),
                                hora=o["hora"], red=o["red"], formato=o["formato"], pilar=o["p"], tema=o["tema"],
                                responsable=o["resp"], estado=o.get("status", "Publicado"), campaña=o.get("camp") or "",
                                reel_adicional=int(bool(o.get("extra"))), pasa_de_mes_anterior=int(bool(o.get("carry"))),
                                repost=int(bool(o.get("reused"))), alcance=mm.get("alcance", ""), interacciones=mm.get("inter", ""),
                                reproducciones=mm.get("repro") or ""))
        for y, m in C.report_months(c):
            p, n, st = C.reporte(c, y, m, base=base)
            n_r += 1
            ret = [o for o in st["posts"] if not o.get("camp")]
            files.append(dict(archivo=rel(p), tipo="reporte", cliente=c, proyecto="", periodo=f"{y}-{m:02d}",
                              paginas_o_filas=n, planificadas=len(ret), publicadas=sum(1 for o in ret if o["m"]),
                              campaña=sum(1 for o in st["posts"] if o.get("camp")),
                              reels=sum(1 for o in ret if o["formato"] == "Reel" and o["m"]), interacciones=st["inter"],
                              alcance=st["reach_ig"], seguidores=sum(st["fol"].values()),
                              nota=("trimestral" if CB.cfg(c, "report") == "quarterly" else "mensual") +
                                   f"; enviado {C.report_sent(c, y, m).isoformat()}"))
        log(f"  {c} {CLI[c]['trade_name']}: {n_g} grillas, {n_r} reportes")
    if plans and not clients:
        for mid in sorted(C.PLANS):
            p = C.plan_medios(mid, base=base)
            P_ = C.PLANS[mid]
            files.append(dict(archivo=rel(p), tipo="plan_de_medios", cliente=P_["client"], proyecto=C.PAUTA[mid]["project"],
                              periodo=C.PAUTA[mid]["meses"], paginas_o_filas=len(P_["lineas"]), planificadas="", publicadas="",
                              campaña="", reels="", interacciones="", alcance="", seguidores="",
                              nota=f"{mid}; inversión {C.PAUTA[mid]['gasto_total']}; refacturado {C.PAUTA[mid]['refacturado']}"))
        log(f"  planes de medios: {len(C.PLANS)}")
    if docs and not clients:
        nd = 0
        for kind, cl, pid, k, fn in SAMPLES:
            p = fn(base=base)
            files.append(dict(archivo=rel(p), tipo=kind, cliente=cl, proyecto=pid, periodo="", nota=k,
                              paginas_o_filas=_pages(p) if p.endswith(".pdf") else ""))
            nd += 1
        for sp in K.all_docs():
            p = K.build(sp, base=base)
            kind = "brief" if sp["kind"].startswith("brief") else sp["kind"]
            files.append(dict(archivo=rel(p), tipo=kind, cliente=sp["client"], proyecto=sp.get("project", ""), periodo="",
                              nota=sp["kind"], paginas_o_filas=_pages(p) if p.endswith(".pdf") else ""))
            nd += 1
        log(f"  documentos de proyectos: {nd}")
    if truth and not clients:
        cols = ["archivo", "tipo", "cliente", "proyecto", "periodo", "paginas_o_filas", "planificadas", "publicadas", "campaña",
                "reels", "interacciones", "alcance", "seguidores", "nota"]
        with open(os.path.join(V, "clientes_documentos.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, cols, extrasaction="ignore")
            w.writeheader()
            for r in files:
                w.writerow({k: r.get(k, "") for k in cols})
        with open(os.path.join(V, "entregables.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, list(ent[0]))
            w.writeheader()
            w.writerows(ent)
    return files


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else None
    cl = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    fs = run(out_root=out, clients=cl, truth=out is None)
    print(len(fs), "archivos")
