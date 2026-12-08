"""Document writers for the DATOS generators.

PDF (reportlab), paper scans (poppler's pdftoppm + Pillow), Excel (openpyxl), Word (python-docx),
email (.eml, .mbox), Teams/Meet transcripts (.vtt).

Unlike the ground-truth generators, these need third-party packages:
reportlab, Pillow, openpyxl, python-docx, pypdf, and the `pdftoppm` command for scans.
They run where the data is generated; the Mac only receives the output.

Every PDF carries a one-line footer saying it is synthetic test data.
"""
import datetime as dt
import hashlib
import io
import mailbox
import mimetypes
import os
import random
import re
import subprocess
import tempfile
import unicodedata
import zipfile
from decimal import Decimal
from email import policy
from email.message import EmailMessage
from email.utils import format_datetime, formataddr
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo

from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (Flowable, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer,
                                Table, TableStyle)

TZ_AR = ZoneInfo("America/Argentina/Buenos_Aires")
TZ_DE = ZoneInfo("Europe/Berlin")
SYNTH_NOTE = "Synthetic test data - fictional company"

# ---------------------------------------------------------------- formatting
def num(x, dec=2, th=".", dp=","):
    """1234567.891 -> '1.234.567,89' (default) or with other separators."""
    q = Decimal(str(x)).quantize(Decimal(1).scaleb(-dec))
    s = f"{abs(q):,.{dec}f}".replace(",", "\x00").replace(".", dp).replace("\x00", th)
    return ("-" if q < 0 else "") + s


def num_en(x, dec=2):
    return num(x, dec, ",", ".")


def d_ar(d):
    return d.strftime("%d/%m/%Y")


def d_de(d):
    return d.strftime("%d.%m.%Y")


def pdate(s):
    return dt.date.fromisoformat(s) if s else None


def dec(s):
    return Decimal(s) if s not in (None, "") else Decimal("0")


_REPL = {"≈": "~", "→": "->", "−": "-", "ı": "i", "ł": "l", "Ł": "L", "đ": "d", "Đ": "D", "ß": "ß", " ": " ",
         " ": " ", "✓": "x", "≥": ">=", "≤": "<="}


def safe(s):
    """Text that the 14 standard PDF fonts (cp1252) can show; other letters lose their accent."""
    out = []
    for ch in str(s):
        try:
            ch.encode("cp1252")
            out.append(ch)
        except UnicodeEncodeError:
            out.append(_REPL.get(ch) or unicodedata.normalize("NFKD", ch).encode("ascii", "ignore").decode() or "?")
    return "".join(out)


def fname(s, maxlen=90):
    """A file name: no path separators or characters Windows/macOS dislike, NFC, trimmed."""
    s = unicodedata.normalize("NFC", str(s))
    s = re.sub(r'[\\/:*?"<>|\r\n\t]+', " ", s)
    s = re.sub(r"\s+", " ", s).strip(" .")
    return s[:maxlen].rstrip(" .")


def ensure_dir(path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)


def write_bytes(path, data):
    ensure_dir(path)
    with open(path, "wb") as f:
        f.write(data)


def write_text(path, text, encoding="utf-8"):
    ensure_dir(path)
    with open(path, "w", encoding=encoding, newline="") as f:
        f.write(text)


def h(*parts, n=16):
    return hashlib.sha1("|".join(map(str, parts)).encode()).hexdigest()[:n]


# ---------------------------------------------------------------- PDF
def styles(base=8.5, font="Helvetica"):
    bold = font + "-Bold" if font in ("Helvetica", "Times", "Courier") else font
    if font == "Times":
        font, bold = "Times-Roman", "Times-Bold"
    S = {
        "n": ParagraphStyle("n", fontName=font, fontSize=base, leading=base * 1.28),
        "s": ParagraphStyle("s", fontName=font, fontSize=base - 1.5, leading=(base - 1.5) * 1.25),
        "xs": ParagraphStyle("xs", fontName=font, fontSize=base - 2.5, leading=(base - 2.5) * 1.25, textColor=colors.HexColor("#555555")),
        "b": ParagraphStyle("b", fontName=bold, fontSize=base, leading=base * 1.28),
        "r": ParagraphStyle("r", fontName=font, fontSize=base, leading=base * 1.28, alignment=TA_RIGHT),
        "rb": ParagraphStyle("rb", fontName=bold, fontSize=base, leading=base * 1.28, alignment=TA_RIGHT),
        "c": ParagraphStyle("c", fontName=font, fontSize=base, leading=base * 1.28, alignment=TA_CENTER),
        "h1": ParagraphStyle("h1", fontName=bold, fontSize=base + 6, leading=(base + 6) * 1.2, spaceAfter=4),
        "h2": ParagraphStyle("h2", fontName=bold, fontSize=base + 2.5, leading=(base + 2.5) * 1.25, spaceBefore=6, spaceAfter=3),
        "h3": ParagraphStyle("h3", fontName=bold, fontSize=base + 0.5, leading=(base + 0.5) * 1.3, spaceBefore=4, spaceAfter=2),
        "j": ParagraphStyle("j", fontName=font, fontSize=base, leading=base * 1.35, spaceAfter=4),
    }
    S["_font"], S["_bold"] = font, bold
    return S


ST = styles()


def P(text, style="n", S=None, markup=False):
    """Paragraph from plain text (escaped). markup=True keeps <b>, <i>, <br/> tags."""
    S = S or ST
    t = safe(text)
    if not markup:
        t = escape(t).replace("\n", "<br/>")
    return Paragraph(t, S[style] if isinstance(style, str) else style)


def table(rows, widths, header=True, right=(), font_size=8, S=None, grid=True, zebra=False, bold_rows=(),
          pad=2.2, header_bg="#E8E8E8", valign="TOP", span=None):
    """rows: lists of str / numbers / flowables. right: column indexes aligned right."""
    S = S or ST
    st_n = ParagraphStyle("tn", parent=S["n"], fontSize=font_size, leading=font_size * 1.22)
    st_r = ParagraphStyle("tr", parent=st_n, alignment=TA_RIGHT)
    st_b = ParagraphStyle("tb", parent=st_n, fontName=S["_bold"])
    st_br = ParagraphStyle("tbr", parent=st_b, alignment=TA_RIGHT)
    data = []
    for i, r in enumerate(rows):
        bold = (header and i == 0) or i in bold_rows or (i - len(rows)) in bold_rows
        out = []
        for j, v in enumerate(r):
            if isinstance(v, Flowable):
                out.append(v)
            else:
                txt = escape(safe("" if v is None else v)).replace("\n", "<br/>")
                st = (st_br if j in right else st_b) if bold else (st_r if j in right else st_n)
                out.append(Paragraph(txt, st))
        data.append(out)
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    cmds = [("VALIGN", (0, 0), (-1, -1), valign), ("LEFTPADDING", (0, 0), (-1, -1), pad),
            ("RIGHTPADDING", (0, 0), (-1, -1), pad), ("TOPPADDING", (0, 0), (-1, -1), pad * 0.6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), pad * 0.8)]
    if grid:
        cmds.append(("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9A9A9A")))
    else:
        cmds.append(("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black) if header else ("NOSPLIT", (0, 0), (-1, -1)))
    if header and header_bg:
        cmds.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(header_bg)))
    if zebra:
        for i in range(1 if header else 0, len(rows)):
            if i % 2 == 0:
                cmds.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F5F5F5")))
    for s in span or ():
        cmds.append(("SPAN",) + tuple(s))
    t.setStyle(TableStyle(cmds))
    return t


def kv_table(pairs, widths, font_size=8, S=None, grid=False):
    """Two-column label/value block without header."""
    return table([[a, b] for a, b in pairs], widths, header=False, font_size=font_size, S=S, grid=grid, pad=1.2)


def qr(data, size=26 * mm):
    w = QrCodeWidget(data, barLevel="M")
    b = w.getBounds()
    bw, bh = b[2] - b[0], b[3] - b[1]
    d = Drawing(size, size, transform=[size / bw, 0, 0, size / bh, 0, 0])
    d.add(w)
    return d


class Box(Flowable):
    """A framed block (e.g. the big letter box on Argentine invoices)."""

    def __init__(self, text, w=14 * mm, h_=14 * mm, size=22, sub=None, font="Helvetica-Bold"):
        super().__init__()
        self.text, self.w, self.h_, self.size, self.sub, self.font = text, w, h_, size, sub, font

    def wrap(self, aw, ah):
        return self.w, self.h_

    def draw(self):
        c = self.canv
        c.setLineWidth(1)
        c.rect(0, 0, self.w, self.h_)
        c.setFont(self.font, self.size)
        c.drawCentredString(self.w / 2, self.h_ / 2 - self.size * 0.3 + (2 if self.sub else 0), safe(self.text))
        if self.sub:
            c.setFont("Helvetica", 5.5)
            c.drawCentredString(self.w / 2, 2.2, safe(self.sub))


class Signature(Flowable):
    """A hand-written-looking scribble, deterministic per seed."""

    def __init__(self, seed, w=45 * mm, h_=13 * mm, color="#1F2F6B", strokes=None):
        super().__init__()
        self.seed, self.w, self.h_, self.color, self.strokes = seed, w, h_, color, strokes

    def wrap(self, aw, ah):
        return self.w, self.h_

    def draw(self):
        rng = random.Random(str(self.seed))
        c = self.canv
        c.setStrokeColor(colors.HexColor(self.color))
        c.setLineCap(1)
        c.setLineJoin(1)
        n = self.strokes or rng.randint(2, 3)
        x = 2
        for s in range(n):
            c.setLineWidth(rng.uniform(0.7, 1.1))
            p = c.beginPath()
            y = self.h_ * rng.uniform(0.3, 0.6)
            p.moveTo(x, y)
            for _ in range(rng.randint(3, 6)):
                dx = rng.uniform(4, 11)
                p.curveTo(x + dx * 0.3, y + rng.uniform(-6, 9), x + dx * 0.7, y + rng.uniform(-8, 8),
                          x + dx, self.h_ * rng.uniform(0.15, 0.75))
                x += dx
                y = self.h_ * rng.uniform(0.2, 0.7)
                if x > self.w - 8:
                    break
            c.drawPath(p, stroke=1, fill=0)
            x += rng.uniform(1, 5)
            if x > self.w - 10:
                break
        c.setLineWidth(0.6)
        c.line(1, self.h_ * 0.12, min(x + 6, self.w - 1), self.h_ * rng.uniform(0.05, 0.2))


class Stamp(Flowable):
    """A rubber-stamp-like rotated frame with text (e.g. 'PAGADO', 'Eingegangen')."""

    def __init__(self, lines, seed=0, w=40 * mm, h_=16 * mm, color="#A11D2E"):
        super().__init__()
        self.lines, self.seed, self.w, self.h_, self.color = lines, seed, w, h_, color

    def wrap(self, aw, ah):
        return self.w, self.h_

    def draw(self):
        rng = random.Random(str(self.seed))
        c = self.canv
        c.saveState()
        c.translate(self.w / 2, self.h_ / 2)
        c.rotate(rng.uniform(-8, 8))
        c.setStrokeColor(colors.HexColor(self.color))
        c.setFillColor(colors.HexColor(self.color))
        c.setLineWidth(1.4)
        c.roundRect(-self.w / 2 + 2, -self.h_ / 2 + 2, self.w - 4, self.h_ - 4, 3)
        n = len(self.lines)
        for i, t in enumerate(self.lines):
            c.setFont("Helvetica-Bold" if i == 0 else "Helvetica", 9 if i == 0 else 7)
            c.drawCentredString(0, (n - 1) * 4.5 - i * 9 - 2.5, safe(t))
        c.restoreState()


def _numbered_canvas(fmt, x, y, size=7):
    """Canvas class that writes 'page p of n' on every page once the total is known."""
    from reportlab.pdfgen.canvas import Canvas

    class NumberedCanvas(Canvas):
        def __init__(self, *a, **k):
            Canvas.__init__(self, *a, **k)
            self._saved = []

        def showPage(self):
            self._saved.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            n = len(self._saved)
            for st in self._saved:
                self.__dict__.update(st)
                self.setFont("Helvetica", size)
                self.setFillColor(colors.HexColor("#555555"))
                self.drawRightString(x, y, safe(fmt.format(p=self._pageNumber, n=n)))
                Canvas.showPage(self)
            Canvas.save(self)
    return NumberedCanvas


def build_pdf(path, story, *, title="", author="", subject="", creator="", on_page=None, margins=(18, 18, 20, 22),
              pagesize=A4, note=SYNTH_NOTE, page_numbers=None):
    """margins in mm: left, right, top, bottom. on_page(canvas, doc) draws letterheads etc.
    page_numbers: format string like 'Seite {p}' / 'Página {p}' drawn bottom right."""
    ensure_dir(path)
    lm, rm, tm, bm = [m * mm for m in margins]

    def _page(c, doc):
        c.saveState()
        if on_page:
            on_page(c, doc)
        if note:
            c.setFont("Helvetica", 5.5)
            c.setFillColor(colors.HexColor("#9A9A9A"))
            c.drawString(lm, 7 * mm, note)
        if page_numbers and "{n}" not in page_numbers:
            c.setFont("Helvetica", 7)
            c.setFillColor(colors.HexColor("#555555"))
            c.drawRightString(pagesize[0] - rm, 7 * mm, safe(page_numbers.format(p=doc.page)))
        c.restoreState()

    doc = SimpleDocTemplate(path, pagesize=pagesize, leftMargin=lm, rightMargin=rm, topMargin=tm, bottomMargin=bm,
                            title=safe(title), author=safe(author), subject=safe(subject), creator=safe(creator),
                            producer=safe(creator) or "PDF", invariant=1)
    if page_numbers and "{n}" in page_numbers:
        doc.build(story, onFirstPage=_page, onLaterPages=_page,
                  canvasmaker=_numbered_canvas(page_numbers, pagesize[0] - rm, 7 * mm))
    else:
        doc.build(story, onFirstPage=_page, onLaterPages=_page)
    return path


def pdf_bytes(story, **kw):
    """Build a PDF in memory (for email attachments)."""
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "x.pdf")
        build_pdf(p, story, **kw)
        with open(p, "rb") as f:
            return f.read()


def _srand(n):
    """Seed the C library's rand(), which Pillow's effect_noise draws from: without it the noise of a scan depends on how
    many scans the process made before, and a partial rerun changes documents that did not change."""
    import ctypes
    import ctypes.util
    try:
        ctypes.CDLL(ctypes.util.find_library("c")).srand(ctypes.c_uint(n))
    except (OSError, AttributeError, TypeError):
        pass


def scan(pdf_path, out_path, seed, dpi=110, quality=50, when=None, skew=1.3, dirt=True):
    """Turn a clean PDF into a 'scanned' PDF: grey raster pages, a slight tilt, blur, noise, no text layer."""
    from PIL import Image, ImageFilter, ImageDraw
    rng = random.Random(str(seed))
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["pdftoppm", "-r", str(dpi), "-gray", pdf_path, os.path.join(td, "p")], check=True)
        pages = sorted(f for f in os.listdir(td) if f.endswith(".pgm"))
        imgs = []
        for i, pg in enumerate(pages):
            im = Image.open(os.path.join(td, pg)).convert("L")
            im = im.rotate(rng.uniform(-skew, skew), resample=Image.BICUBIC, fillcolor=255)
            im = im.filter(ImageFilter.GaussianBlur(rng.uniform(0.35, 0.6)))
            _srand(random.Random(f"{seed}|noise|{i}").randrange(2 ** 31))
            noise = Image.effect_noise(im.size, rng.uniform(10, 18)).point(lambda v: 255 - max(0, 128 - v) * 0.35)
            im = Image.composite(im, noise, Image.new("L", im.size, 225))
            tone = rng.randint(228, 246)
            im = im.point(lambda v, t=tone: int(v * (t / 255.0)) + (255 - t) // 6)
            if dirt:
                d = ImageDraw.Draw(im)
                for _ in range(rng.randint(2, 8)):
                    x, y = rng.randrange(im.size[0]), rng.randrange(im.size[1])
                    r = rng.uniform(0.5, 1.8)
                    d.ellipse([x - r, y - r, x + r, y + r], fill=rng.randint(60, 140))
                if rng.random() < 0.5:  # shadow along one edge
                    x0 = rng.choice([0, im.size[0] - 6])
                    d.rectangle([x0, 0, x0 + 5, im.size[1]], fill=rng.randint(150, 200))
            imgs.append(im)
        when = when or dt.datetime(2026, 12, 7)
        if isinstance(when, dt.date) and not isinstance(when, dt.datetime):
            when = dt.datetime(when.year, when.month, when.day, 9, 0)
        ensure_dir(out_path)
        imgs[0].save(out_path, "PDF", resolution=dpi, save_all=True, append_images=imgs[1:], quality=quality,
                     creationDate=when.timetuple(), modDate=when.timetuple(), producer="Scanner", creator="Scanner", title="")
    return out_path


def scan_story(out_path, story, seed, when=None, **kw):
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "clean.pdf")
        build_pdf(p, story, **kw)
        return scan(p, out_path, seed, when=when)


# ---------------------------------------------------------------- zip-based office files
def _normalize_zip(path, when):
    """Rewrite an OOXML zip with fixed timestamps so reruns give identical files."""
    when = when or dt.datetime(2026, 12, 7)
    stamp = (max(when.year, 1980), when.month, when.day, getattr(when, "hour", 0), getattr(when, "minute", 0), 0)
    with zipfile.ZipFile(path) as z:
        items = [(i.filename, z.read(i.filename)) for i in z.infolist()]
    # openpyxl stamps dcterms:modified with the time of saving: use the document's own date instead
    iso = dt.datetime(*stamp).strftime("%Y-%m-%dT%H:%M:%SZ").encode()
    items = [(n, re.sub(rb"(<dcterms:modified[^>]*>)[^<]*(</dcterms:modified>)", rb"\g<1>" + iso + rb"\g<2>", d)
              if n == "docProps/core.xml" else d) for n, d in items]
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in items:
            zi = zipfile.ZipInfo(name, date_time=stamp)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, data)


def _as_dt(when):
    if when is None:
        return dt.datetime(2026, 12, 7, 9, 0)
    if isinstance(when, dt.datetime):
        return when.replace(tzinfo=None)
    return dt.datetime(when.year, when.month, when.day, 9, 0)


def xlsx(path, sheets, creator="", when=None, date_fmt="DD/MM/YYYY", num_fmt="#,##0.00"):
    """sheets: list of dicts {name, rows, bold_rows=[0], widths={col_letter: w}, formats={col_idx: fmt}, freeze='A2',
    autofilter=True}. Decimal/float cells get num_fmt unless formats says otherwise; dates get date_fmt."""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter
    wb = Workbook()
    wb.remove(wb.active)
    for sh in sheets:
        ws = wb.create_sheet(title=fname(sh["name"], 31).replace("[", "(").replace("]", ")"))
        rows = sh["rows"]
        fmts = sh.get("formats", {})
        for r in rows:
            ws.append([v for v in r])
        bold_rows = sh.get("bold_rows", [0])
        fill = PatternFill("solid", fgColor=sh.get("header_fill", "D9E1F2")) if sh.get("header_fill", "D9E1F2") else None
        hdr = bold_rows[-1] if bold_rows else None
        widths = {}
        for ri, row in enumerate(ws.iter_rows(), start=0):
            for ci, cell in enumerate(row):
                v = cell.value
                if ri in bold_rows:
                    cell.font = Font(bold=True)
                    if fill and ri == hdr:
                        cell.fill = fill
                if ci in fmts and ri > (hdr if hdr is not None else -1):
                    cell.number_format = fmts[ci]
                elif isinstance(v, (dt.datetime, dt.date)):
                    cell.number_format = date_fmt
                elif isinstance(v, (Decimal, float)):
                    cell.number_format = num_fmt
                L = len(num(v) if isinstance(v, (Decimal, float)) else (date_fmt if isinstance(v, dt.date) else str(v if v is not None else "")))
                if ri not in bold_rows or ri == hdr:
                    widths[ci] = max(widths.get(ci, 0), min(L, 60))
        for ci, w in widths.items():
            ws.column_dimensions[get_column_letter(ci + 1)].width = max(8, w + 2)
        for col, w in sh.get("widths", {}).items():
            ws.column_dimensions[col].width = w
        if sh.get("freeze", True) and rows:
            ws.freeze_panes = sh["freeze"] if isinstance(sh.get("freeze"), str) else f"A{(hdr or 0) + 2}"
        if sh.get("autofilter") and rows and hdr is not None:
            ws.auto_filter.ref = f"A{hdr + 1}:{get_column_letter(max(len(r) for r in rows))}{len(rows)}"
    w = _as_dt(when)
    wb.properties.creator = creator
    wb.properties.lastModifiedBy = creator
    wb.properties.created = w
    wb.properties.modified = w
    ensure_dir(path)
    wb.save(path)
    _normalize_zip(path, w)
    return path


def xlsx_bytes(sheets, **kw):
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "x.xlsx")
        xlsx(p, sheets, **kw)
        with open(p, "rb") as f:
            return f.read()


def docx(path, blocks, title="", author="", when=None, base_size=10.5, font="Calibri"):
    """blocks: ('h1'|'h2'|'h3', text) · ('p', text) · ('b', text) bold paragraph · ('meta', text) small grey ·
    ('bullets', [texts]) · ('numbers', [texts]) · ('table', header, rows) · ('kv', [(label, value)])"""
    from docx import Document
    from docx.shared import Pt, RGBColor
    d = Document()
    stl = d.styles["Normal"]
    stl.font.name = font
    stl.font.size = Pt(base_size)
    for kind, *rest in blocks:
        if kind in ("h1", "h2", "h3"):
            d.add_heading(rest[0], level=int(kind[1]))
        elif kind == "p":
            d.add_paragraph(rest[0])
        elif kind == "b":
            d.add_paragraph().add_run(rest[0]).bold = True
        elif kind == "meta":
            r = d.add_paragraph().add_run(rest[0])
            r.font.size = Pt(base_size - 1.5)
            r.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
        elif kind in ("bullets", "numbers"):
            for t in rest[0]:
                d.add_paragraph(t, style="List Bullet" if kind == "bullets" else "List Number")
        elif kind == "table":
            header, rows = rest[0], rest[1]
            t = d.add_table(rows=1, cols=len(header))
            t.style = "Table Grid"
            for i, x in enumerate(header):
                t.rows[0].cells[i].text = str(x)
                for p in t.rows[0].cells[i].paragraphs:
                    for r in p.runs:
                        r.bold = True
            for row in rows:
                cells = t.add_row().cells
                for i, x in enumerate(row):
                    cells[i].text = "" if x is None else str(x)
        elif kind == "kv":
            for a, b in rest[0]:
                p = d.add_paragraph()
                p.add_run(f"{a}: ").bold = True
                p.add_run(str(b))
    w = _as_dt(when)
    cp = d.core_properties
    cp.title, cp.author, cp.last_modified_by = title, author, author
    cp.created, cp.modified, cp.revision = w, w, 1
    ensure_dir(path)
    d.save(path)
    _normalize_zip(path, w)
    return path


def docx_bytes(blocks, **kw):
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "x.docx")
        docx(p, blocks, **kw)
        with open(p, "rb") as f:
            return f.read()


# ---------------------------------------------------------------- email
def addr(name, email):
    return formataddr((name, email)) if name else email


def msg_id(seed, domain):
    return f"<{h(seed, n=24)}@{domain}>"


def eml_bytes(*, frm, to, subject, date, body, cc=None, bcc=None, msgid=None, in_reply_to=None, references=None,
              attachments=(), html=None, headers=None, reply_to=None):
    """frm/to/cc: 'Name <x@y>' strings or lists. date: aware datetime. attachments: (filename, bytes[, mime])."""
    m = EmailMessage(policy=policy.SMTP)
    m["From"] = frm
    m["To"] = ", ".join(to) if isinstance(to, (list, tuple)) else to
    if cc:
        m["Cc"] = ", ".join(cc) if isinstance(cc, (list, tuple)) else cc
    if bcc:
        m["Bcc"] = ", ".join(bcc) if isinstance(bcc, (list, tuple)) else bcc
    if reply_to:
        m["Reply-To"] = reply_to
    m["Subject"] = subject
    m["Date"] = format_datetime(date)
    m["Message-ID"] = msgid or msg_id((frm, subject, date.isoformat()), frm.split("@")[-1].strip(">"))
    if in_reply_to:
        m["In-Reply-To"] = in_reply_to
    if references:
        m["References"] = " ".join(references) if isinstance(references, (list, tuple)) else references
    m["MIME-Version"] = "1.0"
    for k, v in (headers or {}).items():
        m[k] = v
    m.set_content(body.replace("\r\n", "\n"), cte="quoted-printable")
    if html:
        m.add_alternative(html, subtype="html", cte="quoted-printable")
    for a in attachments:
        fn, data = a[0], a[1]
        mt = a[2] if len(a) > 2 else (mimetypes.guess_type(fn)[0] or "application/octet-stream")
        maintype, subtype = mt.split("/", 1)
        m.add_attachment(data, maintype=maintype, subtype=subtype, filename=fn)
    for i, part in enumerate(m.walk()):  # fixed boundaries: reruns give identical files
        if part.is_multipart():
            part.set_boundary(f"----=_Part_{i}_{h(m['Message-ID'], n=20)}")
    return m.as_bytes()


class Mailbox:
    """Collects messages of one mailbox; writes one .eml per message into folder (and optionally an .mbox)."""

    def __init__(self, folder):
        self.folder = folder
        self.items = []  # (datetime, filename, bytes)

    def add(self, date, subject, data):
        base = f"{date.strftime('%Y-%m-%d %H%M')} - {fname(subject, 70) or 'sin asunto'}"
        self.items.append((date, base, data))

    def write(self, mbox_path=None):
        os.makedirs(self.folder, exist_ok=True)
        used = set()
        self.items.sort(key=lambda x: (x[0], x[1]))
        for date, base, data in self.items:
            n, name = 1, base + ".eml"
            while name.lower() in used:
                n += 1
                name = f"{base} ({n}).eml"
            used.add(name.lower())
            write_bytes(os.path.join(self.folder, name), data)
        if mbox_path:
            ensure_dir(mbox_path)
            if os.path.exists(mbox_path):
                os.remove(mbox_path)
            mb = mailbox.mbox(mbox_path, create=True)
            for date, base, data in self.items:
                msg = mailbox.mboxMessage(data.replace(b"\r\n", b"\n"))
                msg.set_from("MAILER-DAEMON", date.astimezone(dt.timezone.utc).timetuple())
                mb.add(msg)
            mb.flush()
            mb.close()
        return len(self.items)


# ---------------------------------------------------------------- transcripts
def vtt(path, cues, start=0.0):
    """cues: list of (speaker, text). Durations follow the text length. Returns total seconds."""
    def ts(t):
        hh, rem = divmod(t, 3600)
        mi, s = divmod(rem, 60)
        return f"{int(hh):02d}:{int(mi):02d}:{s:06.3f}"
    out, t = ["WEBVTT", ""], start
    for i, (spk, txt) in enumerate(cues):
        dur = max(1.6, len(txt) / 14.5)
        out += [f"{h(path, i, n=8)}-{i}", f"{ts(t)} --> {ts(t + dur)}", f"<v {spk}>{txt}</v>", ""]
        t += dur + 0.4
    write_text(path, "\n".join(out))
    return t


def csv_text(rows, sep=";", lineterm="\r\n", quote_all=False):
    """CSV as a string with a given separator (for system exports with their own format)."""
    import csv
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=sep, lineterminator=lineterm,
                   quoting=csv.QUOTE_ALL if quote_all else csv.QUOTE_MINIMAL)
    for r in rows:
        w.writerow(["" if v is None else v for v in r])
    return buf.getvalue()
