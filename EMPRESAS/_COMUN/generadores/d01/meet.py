"""Brote Sur (01): Google Meet notes and transcripts, as Google Docs exported to .docx.

Meet saves two Docs in the organizer's Drive (Meet Recordings): the notes taken by Gemini (summary, details with
timestamps, suggested next steps) and the transcript (speaker turns with a timestamp every few minutes). The transcript
is written as dialogue; its timestamps come from the length of what each person says."""
import datetime as dt
import os

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor

from .base import D, MEET, R

WPS = 2.55     # words per second, Rioplatense conversation
GAP = 0.7      # seconds between turns
MARK = 300     # a timestamp line every 5 minutes or so
MES_AB = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sept", "oct", "nov", "dic"]


def _hms(s):
    s = int(s)
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def timeline(turns, seed):
    """[(speaker, text)] -> [(start_seconds, speaker, text)], total seconds."""
    rnd = R("meet-tl", seed)
    t = rnd.uniform(4, 11)
    out = []
    for spk, txt in turns:
        out.append((t, spk, txt))
        words = len(txt.split())
        t += words / WPS * rnd.uniform(0.92, 1.1) + GAP + (rnd.uniform(0.5, 2.5) if txt.endswith("?") else 0)
    return out, t


class Meeting:
    """mid: reuniones.csv id. title: the calendar event. start: aware datetime. organizer: (name, email).
    guests: [names] as Meet shows them. turns: [(speaker, text)]. summary: str. details: [(title, text, turn_index)].
    steps: [(owner, text)]."""

    def __init__(self, mid, title, start, organizer, guests, turns, summary, details, steps):
        self.mid, self.title, self.start, self.organizer, self.guests = mid, title, start, organizer, guests
        self.turns, self.summary, self.details, self.steps = turns, summary, details, steps
        self.tl, self.dur = timeline(turns, mid)

    @property
    def stamp(self):
        return f"{self.start:%Y/%m/%d %H:%M} GMT-03:00"

    def fname(self, kind):
        base = f"{self.title} - {self.start:%Y_%m_%d %H_%M} GMT-03_00 - {kind}"
        return D.fname(base, 150) + ".docx"

    @property
    def day(self):
        return f"{self.start.day} {MES_AB[self.start.month - 1]} {self.start.year}"

    def words(self):
        return sum(len(t.split()) for _, t in self.turns)


# ------------------------------------------------------------------ docx
def _doc():
    d = Document()
    st = d.styles["Normal"]
    st.font.name = "Arial"
    st.font.size = Pt(11)
    st.paragraph_format.space_after = Pt(6)
    for s in d.sections:
        s.left_margin = s.right_margin = Pt(72)
    return d


def _p(d, text="", size=11, bold=False, color=None, italic=False, after=6):
    p = d.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    if text:
        r = p.add_run(text)
        r.font.size, r.bold, r.italic = Pt(size), bold, italic
        if color:
            r.font.color.rgb = RGBColor.from_string(color)
    return p


def _save(d, path, when, title, author):
    cp = d.core_properties
    cp.title, cp.author, cp.last_modified_by = title, author, author
    cp.created = cp.modified = when.replace(tzinfo=None)
    cp.revision = 1
    D.ensure_dir(path)
    d.save(path)
    D._normalize_zip(path, when)
    return path


def notes_docx(m, path):
    d = _doc()
    _p(d, "📝 Notas", 20, after=2)
    _p(d, m.day, 10, color="5F6368", after=14)
    _p(d, m.title, 16, bold=True, after=8)
    p = _p(d, after=2)
    r = p.add_run("Invitados  ")
    r.font.size, r.font.color.rgb = Pt(10), RGBColor.from_string("5F6368")
    p.add_run(", ".join(m.guests)).font.size = Pt(10)
    p = _p(d, after=2)
    r = p.add_run("Archivos adjuntos  ")
    r.font.size, r.font.color.rgb = Pt(10), RGBColor.from_string("5F6368")
    p.add_run(m.title).font.size = Pt(10)
    p = _p(d, after=14)
    r = p.add_run("Registros de la reunión  ")
    r.font.size, r.font.color.rgb = Pt(10), RGBColor.from_string("5F6368")
    p.add_run("Transcripción").font.size = Pt(10)
    _p(d, "Resumen", 14, bold=True, after=4)
    _p(d, m.summary)
    _p(d, "Detalles", 14, bold=True, after=4)
    for title, text, ti in m.details:
        p = d.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(4)
        p.add_run(title + ": ").bold = True
        p.add_run(f"{text} ({_hms(m.tl[ti][0])})")
    _p(d, "Próximos pasos sugeridos", 14, bold=True, after=4)
    for who, text in m.steps:
        p = d.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        p.add_run("☐ ")
        p.add_run(f"[{who}] ").bold = True
        p.add_run(text)
    _p(d, "")
    _p(d, "Revisá las notas de Gemini para comprobar que sean correctas. Las notas se generan automáticamente y pueden "
          "tener errores.", 8.5, color="5F6368", italic=True)
    return _save(d, path, m.start + dt.timedelta(seconds=m.dur + 95), f"{m.title} - Notas de Gemini",
                 m.organizer[0])


def transcript_docx(m, path):
    d = _doc()
    _p(d, "📖 Transcripción", 20, after=2)
    _p(d, m.day, 10, color="5F6368", after=14)
    _p(d, f"{m.title} - Transcripción", 16, bold=True, after=10)
    _p(d, "Asistentes", 12, bold=True, after=2)
    _p(d, ", ".join(m.guests), after=12)
    _p(d, "Transcripción", 12, bold=True, after=6)
    next_mark = 0.0
    for t, spk, txt in m.tl:
        if t >= next_mark:
            _p(d, _hms(t if next_mark else 0), 10, bold=True, color="5F6368", after=4)
            next_mark = (int(t) // MARK + 1) * MARK
        p = d.add_paragraph()
        p.paragraph_format.space_after = Pt(6)
        p.add_run(f"{spk}: ").bold = True
        p.add_run(txt)
    _p(d, f"La reunión finalizó después de {_hms(m.dur)} 👋", 10, color="5F6368", after=10)
    _p(d, "Esta transcripción editable se generó automáticamente y puede contener errores. Los participantes pueden "
          "modificar el texto después de que se genera.", 8.5, color="5F6368", italic=True)
    return _save(d, path, m.start + dt.timedelta(seconds=m.dur + 60), f"{m.title} - Transcripción", m.organizer[0])


def write(m, root=None):
    root = root or MEET
    a = notes_docx(m, os.path.join(root, m.fname("Notas de Gemini")))
    b = transcript_docx(m, os.path.join(root, m.fname("Transcripción")))
    return a, b
