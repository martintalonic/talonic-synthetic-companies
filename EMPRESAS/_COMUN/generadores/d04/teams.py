"""Microsoft Teams: meeting transcripts (.vtt, as Teams exports them) and the minutes written afterwards (.docx).

The text of each meeting is written by hand in guiones/<ID>.txt (one turn per line), from a brief built on the ground
truth (invoices, Harvest load, Chorus statuses, engagement content); this module only lays it out as a transcript with
realistic timestamps and writes the compte rendu from the #POINT / #ACTION lines.

Four kinds of meetings: fortnightly staffing (practice partners and engagement managers), the monthly billing review
(CFO, managing director, billing, management control), steering committees with clients, and one internal budget point.
Everything said comes from the ground truth (missions, invoices, Chorus statuses) or the engagement content."""
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal

from . import base as B
from .base import D




GUIONES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "guiones")
MINUTES = {"copil": (40, 55), "facturation": (20, 30), "staffing": (15, 25), "interne": (10, 15)}
SPOKEN = {"Rhone Solidaire Habitat": "Rhône Solidaire Habitat", "Saone-Lumiere": "Saône-Lumière", "Neolab": "Néolab",
          "Saint-Verand-les-Monts": "Saint-Vérand", "Alpes IF": "Alpes Ingénierie", "MPP Pilat": "MPP"}


def write_vtt(path, cues, seed, minutes):
    """Teams-style WebVTT. Speech at about 13.5 characters per second; the silences between turns are spread so that
    the recording lasts a duration within `minutes` (never less than half a second, never more than about a minute)."""
    rr = B.R("vtt", seed)
    durs = [max(1.4, len(t) / 13.5) for _, t in cues]
    speech = sum(durs)
    target = rr.uniform(*minutes) * 60
    gaps = [rr.choice([0.5, 0.8, 1.1, 1.6, 2.4, 3.5]) + (rr.uniform(10, 40) if rr.random() < 0.04 else 0) for _ in cues]
    k = min(6.0, max(0.25, (target - speech) / max(1.0, sum(gaps))))
    out, t = ["WEBVTT", ""], 0.0

    def ts(x):
        hh, rem = divmod(x, 3600)
        mi, sec = divmod(rem, 60)
        return f"{int(hh):02d}:{int(mi):02d}:{sec:06.3f}"
    for i, ((spk, txt), dur, gap) in enumerate(zip(cues, durs, gaps)):
        out += [f"{B.D.h(path, i, n=8)}-{B.D.h(path, i, 'x', n=4)}-{i}", f"{ts(t)} --> {ts(t + dur)}", f"<v {spk}>{txt}</v>", ""]
        t += dur + gap * k
    D.write_text(path, "\n".join(out))
    return t


def read_script(rid):
    """guiones/<ID>.txt: 'Speaker|text' per line; '#POINT: ...', '#ACTION: a|who|date', '#DEBUT_TARDIF', '#FIN_ANTICIPEE'."""
    cues, points, actions, flags = [], [], [], set()
    with open(os.path.join(GUIONES, f"{rid}.txt"), encoding="utf-8") as f:
        for ln in f:
            ln = ln.strip()
            if not ln:
                continue
            if ln.startswith("#POINT:"):
                points.append(ln[7:].strip())
            elif ln.startswith("#ACTION:"):
                parts = [x.strip() for x in ln[8:].split("|")]
                actions.append(tuple((parts + ["", "", ""])[:3]))
            elif ln.startswith("#"):
                flags.add(ln[1:].strip())
            elif "|" in ln:
                spk, txt = ln.split("|", 1)
                cues.append((spk.strip(), txt.strip()))
    return cues, points, actions, flags


def run():
    n = 0
    meetings = B.REUN if not B.sample() else [r for r in B.REUN if r["id"] in ("TEAMS-18",)]
    for r in meetings:
        d = B.dd(r["date"])
        kind = r["kind"]
        cues, points, actions, flags = read_script(r["id"])
        minutes = MINUTES[kind]
        org = r["organizer"]
        title = {"staffing": "Point staffing", "facturation": "Revue de facturation mensuelle", "interne": "Point budget Revermont"}.get(kind)
        if kind == "copil":
            title = f"COPIL {B.CLI[B.MIS[r['mission']]['client']]['short']} - {B.MIS[r['mission']]['harvest_name']}"
        hh, mi = map(int, r["time"].split(":"))
        stamp = f"{d.strftime('%Y%m%d')}_{hh:02d}{mi:02d}00"
        folder = B.out("Reuniones - Teams", B.email(org).split("@")[0], "Recordings")
        vtt_path = os.path.join(folder, D.fname(f"{title}-{stamp}-Transcription.vtt", 140))
        secs = write_vtt(vtt_path, cues, r["id"], minutes)
        att = [B.pname(a) for a in r["attendees"].split("|")]
        att += [x for x in dict.fromkeys(spk for spk, _ in cues) if x not in att]
        blocks = [("h1", f"Compte rendu - {title}"),
                  ("meta", f"Réunion Teams du {B.flong(d)}, {r['time']} - durée {int(secs // 60)} min - rédigé par {B.pname(org)}"),
                  ("kv", [("Participants", ", ".join(att))]), ("h2", "Points abordés"), ("bullets", points or ["RAS"])]
        if actions:
            blocks += [("h2", "Actions"), ("table", ["Action", "Responsable", "Échéance"], [list(a) for a in actions])]
        if kind == "copil":
            blocks += [("h2", "Décisions"), ("p", "Le comité valide les travaux de l'étape et les orientations présentées, sous réserve des "
                                                   "compléments demandés.")]
        cr_path = os.path.join(B.out("Reuniones - Teams", B.email(org).split("@")[0], "Comptes rendus"),
                               D.fname(f"{d.strftime('%Y-%m-%d')} {title} - compte rendu.docx", 140))
        D.docx(cr_path, blocks, title=f"Compte rendu {title}", author=B.pname(org),
               when=dt.datetime(d.year, d.month, d.day, min(hh + 3, 19), 10))
        B.reg(vtt_path, "Teams", "transcription", r["id"], B.MIS[r["mission"]]["client"] if r["mission"] else "", r["mission"], d,
              f"{int(secs // 60)} min")
        B.reg(cr_path, "Teams", "compte_rendu", r["id"], B.MIS[r["mission"]]["client"] if r["mission"] else "", r["mission"], d)
        n += 2
    return n
