"""Brote Sur (01): Gmail and Google Meet into DATOS, plus their truth tables.

Gmail: the three exported mailboxes (valeria@, administracion@, julieta@), each as a Google Takeout .mbox and as one
.eml per message. Threads come from three sources: key threads written by hand (correo_claves and its helpers),
templates for the administrative flow (correo_tpl) and noise (correo_ruido).
Meet: 45 meetings, notes by Gemini and transcript as .docx, in the organizer's 'Meet Recordings' folder.
Truth: verdad/correos.csv (one row per message) and verdad/reuniones_documentos.csv. Answer key:
_CONTROL/trampas_gmail_meet.md (gmail_meet_trampas)."""
import csv
import os
import shutil

from . import correo as C
from . import meet as M
from .base import GMAIL, MEET, OUT, V, rows


def _csv(name, data):
    with open(os.path.join(V, name), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]))
        w.writeheader()
        w.writerows(data)


def threads():
    from .correo_claves import key_threads
    from .correo_ruido import noise_threads
    from .correo_tpl import template_threads
    out = list(key_threads()) + list(template_threads()) + list(noise_threads(n_valeria=16, n_admin=140, n_julieta=54))
    seen, dup = set(), []
    for t in out:
        if t.key in seen:
            dup.append(t.key)
        seen.add(t.key)
    if dup:
        raise ValueError(f"thread keys repeated: {dup[:10]}")
    return out


def run_gmail():
    if os.path.isdir(GMAIL):
        shutil.rmtree(GMAIL)
    ex = C.Export()
    ths = threads()
    for th in ths:
        ex.add(th)
    n = ex.write(GMAIL)
    data = sorted(ex.rows, key=lambda r: (r["fecha"], r["thread"], int(r["n"])))
    _csv("correos.csv", data)
    per_box = {mb: len(v) for mb, v in ex.box.items()}
    return {"hilos": len(ths), "mensajes": len(data), "eml": n, **per_box}


def all_meetings():
    """The 45 meetings of reuniones.csv: status calls generated from the grillas, overridden by the hand-written ones
    (MEET-01..12, and MEET-26, the approved sample of a routine call)."""
    from . import meet_claves as K
    from .meet_claves_b import key_meetings_b
    from .meet_status import status_meetings
    by = {m.mid: m for m in status_meetings()}
    for m in [K.meet_01(), K.meet_02(), K.meet_03(), K.meet_04(), K.meet_05(), K.meet_06(), K.meet_26()] + \
            list(key_meetings_b()):
        by[m.mid] = m
    ids = {r["id"] for r in rows("reuniones.csv")}
    if set(by) != ids:
        raise ValueError(f"meetings missing {sorted(ids - set(by))} or extra {sorted(set(by) - ids)}")
    return sorted(by.values(), key=lambda m: (m.start, m.mid))


def run_meet():
    if os.path.isdir(MEET):
        shutil.rmtree(MEET)
    truth = {r["id"]: r for r in rows("reuniones.csv")}
    out = []
    for m in all_meetings():
        t = truth[m.mid]
        root = os.path.join(MEET, m.organizer[1], "Meet Recordings")
        a, b = M.write(m, root)
        out.append(dict(id=m.mid, fecha=m.start.strftime("%Y-%m-%d"), hora=m.start.strftime("%H:%M"),
                        cliente=t["client"], organizador=m.organizer[1], asistentes=", ".join(m.guests),
                        minutos=f"{m.dur / 60:.1f}", palabras=m.words(),
                        notas=os.path.relpath(a, OUT), transcripcion=os.path.relpath(b, OUT),
                        confidencial=t["confidencial"], hecho=t["hecho"]))
    out.sort(key=lambda r: (r["fecha"], r["hora"], r["id"]))
    _csv("reuniones_documentos.csv", out)
    return {"reuniones": len(out), "docx": 2 * len(out)}


def run():
    from . import gmail_meet_trampas
    a = run_gmail()
    b = run_meet()
    return {**a, **b, **gmail_meet_trampas.write()}
