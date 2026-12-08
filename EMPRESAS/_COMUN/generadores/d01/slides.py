"""A small 16:9 slide engine on the reportlab canvas, for decks exported to PDF (proposals, client reports).

Coordinates are in points from the top-left corner of the slide (720 x 405, the size a 16:9 deck exports at).
Text wraps with platypus Paragraphs; charts are drawn by hand so they follow the house chart rules:
one hue per series, thin bars with rounded data ends on a flat baseline, recessive grid, few direct labels."""
import os
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle

from .base import D

W, H = 720.0, 405.0

# Arial-metric sans: what an office deck exported to PDF embeds. Helvetica if the font is not on this machine.
_FONT_DIRS = ["/usr/share/fonts/truetype/liberation", "/usr/share/fonts/truetype/crosextra",
              "/Library/Fonts", "/System/Library/Fonts/Supplemental"]


def _register(name, files):
    for d in _FONT_DIRS:
        p = os.path.join(d, files)
        if os.path.exists(p):
            try:
                pdfmetrics.registerFont(TTFont(name, p))
                return True
            except Exception:  # noqa: BLE001
                return False
    return False


SANS, SANS_B = "Helvetica", "Helvetica-Bold"
if _register("Sans", "LiberationSans-Regular.ttf") and _register("Sans-Bold", "LiberationSans-Bold.ttf"):
    _register("Sans-Italic", "LiberationSans-Italic.ttf")
    SANS, SANS_B = "Sans", "Sans-Bold"
    from reportlab.lib.fonts import addMapping
    addMapping("Sans", 0, 0, "Sans")
    addMapping("Sans", 1, 0, "Sans-Bold")
    addMapping("Sans", 0, 1, "Sans-Italic" if "Sans-Italic" in pdfmetrics.getRegisteredFontNames() else "Sans")
    addMapping("Sans", 1, 1, "Sans-Bold")
    addMapping("Sans-Bold", 1, 0, "Sans-Bold")
    addMapping("Sans-Bold", 0, 0, "Sans-Bold")
CAL, CAL_B = SANS, SANS_B  # Calibri-metric, for documents that come out of a word processor
if _register("Cal", "Carlito-Regular.ttf") and _register("Cal-Bold", "Carlito-Bold.ttf"):
    CAL, CAL_B = "Cal", "Cal-Bold"


def hx(c):
    return colors.HexColor(c) if isinstance(c, str) else c


def tint(c, f):
    """Mix a colour with white: f=0 is the colour, f=1 is white."""
    c = hx(c)
    return colors.Color(c.red + (1 - c.red) * f, c.green + (1 - c.green) * f, c.blue + (1 - c.blue) * f)


class Theme:
    def __init__(self, bg="#FFFFFF", ink="#1E2A24", muted="#6B6F6C", accent="#2F6B4F", accent2="#E9A23B",
                 soft="#EEF3EF", line="#D5DAD6", wordmark="brote sur", font=None, bold=None):
        self.bg, self.ink, self.muted, self.accent, self.accent2, self.soft, self.line = \
            hx(bg), hx(ink), hx(muted), hx(accent), hx(accent2), hx(soft), hx(line)
        self.wordmark = wordmark
        self.font, self.bold = font or SANS, bold or SANS_B


BROTE = Theme()


class Deck:
    def __init__(self, path, *, title="", author="", subject="", creator="", theme=BROTE, footer="", numbers=True,
                 note=D.SYNTH_NOTE, producer=None):
        D.ensure_dir(path)
        self.path, self.t, self.footer, self.numbers, self.note = path, theme, footer, numbers, note
        self.c = canvas.Canvas(path, pagesize=(W, H), invariant=1, pageCompression=1)
        self.c.setTitle(D.safe(title))
        self.c.setAuthor(D.safe(author))
        self.c.setSubject(D.safe(subject))
        self.c.setCreator(D.safe(creator))
        self.c.setProducer(D.safe(producer or creator) or "PDF")
        self.n = 0
        self._open = False

    # ---------------------------------------------------------------- slide lifecycle
    def new(self, bg=None, chrome=True):
        if self._open:
            self._close()
        self.n += 1
        self._open = True
        self._chrome = chrome
        c = self.c
        c.setFillColor(hx(bg) if bg else self.t.bg)
        c.rect(0, 0, W, H, fill=1, stroke=0)
        return self

    def _close(self):
        c = self.c
        if self._chrome:
            c.setFont(self.t.bold, 8.5)
            c.setFillColor(self.t.accent)
            c.drawString(36, 20, D.safe(self.t.wordmark))
            if self.footer:
                c.setFont(self.t.font, 7)
                c.setFillColor(self.t.muted)
                c.drawString(36 + c.stringWidth(D.safe(self.t.wordmark), self.t.bold, 8.5) + 10, 20.5, D.safe(self.footer))
            if self.numbers:
                c.setFont(self.t.font, 8)
                c.setFillColor(self.t.muted)
                c.drawRightString(W - 36, 20, str(self.n))
        if self.note:
            c.setFont("Helvetica", 5)
            c.setFillColor(colors.HexColor("#A0A0A0"))
            c.drawString(36, 7, self.note)
        c.showPage()
        self._open = False

    def save(self):
        if self._open:
            self._close()
        self.c.save()
        return self.path

    # ---------------------------------------------------------------- primitives
    def style(self, size=12, color=None, bold=False, align="left", leading=None, font=None, italic=False):
        f = font or (self.t.bold if bold else self.t.font)
        if italic and f == "Sans":
            f = "Sans-Italic"
        al = {"left": TA_LEFT, "center": TA_CENTER, "right": TA_RIGHT}[align]
        return ParagraphStyle("x", fontName=f, fontSize=size, leading=leading or size * 1.25, textColor=hx(color) if color else self.t.ink,
                              alignment=al)

    def text(self, x, y, w, txt, size=12, color=None, bold=False, align="left", leading=None, markup=False, font=None,
             italic=False, valign_h=None):
        """Draw wrapped text with its top at y; returns the height used."""
        t = D.safe(txt)
        if not markup:
            t = escape(t).replace("\n", "<br/>")
        p = Paragraph(t, self.style(size, color, bold, align, leading, font, italic))
        _, h = p.wrapOn(self.c, w, 10000)
        dy = 0
        if valign_h:
            dy = max(0, (valign_h - h) / 2)
        p.drawOn(self.c, x, H - y - dy - h)
        return h

    def height(self, w, txt, size=12, bold=False, leading=None, markup=False):
        t = D.safe(txt)
        if not markup:
            t = escape(t).replace("\n", "<br/>")
        p = Paragraph(t, self.style(size, None, bold, "left", leading))
        return p.wrapOn(self.c, w, 10000)[1]

    def rect(self, x, y, w, h, fill=None, stroke=None, r=0, lw=0.8):
        c = self.c
        if fill is not None:
            c.setFillColor(hx(fill))
        if stroke is not None:
            c.setStrokeColor(hx(stroke))
            c.setLineWidth(lw)
        if r:
            c.roundRect(x, H - y - h, w, h, r, fill=1 if fill is not None else 0, stroke=1 if stroke is not None else 0)
        else:
            c.rect(x, H - y - h, w, h, fill=1 if fill is not None else 0, stroke=1 if stroke is not None else 0)

    def line(self, x1, y1, x2, y2, color=None, lw=0.8, dash=None):
        c = self.c
        c.setStrokeColor(hx(color) if color else self.t.line)
        c.setLineWidth(lw)
        if dash:
            c.setDash(*dash)
        c.line(x1, H - y1, x2, H - y2)
        if dash:
            c.setDash()

    def circle(self, x, y, r, fill=None, stroke=None, lw=0.8):
        c = self.c
        if fill is not None:
            c.setFillColor(hx(fill))
        if stroke is not None:
            c.setStrokeColor(hx(stroke))
            c.setLineWidth(lw)
        c.circle(x, H - y, r, fill=1 if fill is not None else 0, stroke=1 if stroke is not None else 0)

    def poly(self, pts, fill=None, stroke=None, lw=0.8):
        c = self.c
        path = c.beginPath()
        path.moveTo(pts[0][0], H - pts[0][1])
        for x, y in pts[1:]:
            path.lineTo(x, H - y)
        path.close()
        if fill is not None:
            c.setFillColor(hx(fill))
        if stroke is not None:
            c.setStrokeColor(hx(stroke))
            c.setLineWidth(lw)
        c.drawPath(path, fill=1 if fill is not None else 0, stroke=1 if stroke is not None else 0)

    def string(self, x, y, s, size=10, color=None, bold=False, align="left", font=None):
        c = self.c
        c.setFont(font or (self.t.bold if bold else self.t.font), size)
        c.setFillColor(hx(color) if color else self.t.ink)
        s = D.safe(s)
        {"left": c.drawString, "right": c.drawRightString, "center": c.drawCentredString}[align](x, H - y, s)

    def width(self, s, size=10, bold=False, font=None):
        return self.c.stringWidth(D.safe(s), font or (self.t.bold if bold else self.t.font), size)

    # ---------------------------------------------------------------- blocks
    def kicker(self, x, y, txt, color=None):
        self.string(x, y, txt.upper(), 8, color or self.t.accent, bold=True)

    def title(self, txt, kicker=None, y=40, size=22, w=640, x=36, color=None):
        if kicker:
            self.kicker(x, y, kicker)
            y += 10
        h = self.text(x, y, w, txt, size=size, bold=True, color=color, leading=size * 1.15)
        return y + h

    def bullets(self, x, y, w, items, size=11.5, gap=6, color=None, bullet="•", bullet_color=None, leading=None):
        for it in items:
            sub = None
            if isinstance(it, tuple):
                it, sub = it
            self.string(x, y + size * 0.95, bullet, size, bullet_color or self.t.accent, bold=True)
            hgt = self.text(x + 14, y, w - 14, it, size=size, color=color, leading=leading, markup="<b>" in it)
            y += hgt
            if sub:
                y += 2
                y += self.text(x + 14, y, w - 14, sub, size=size - 2, color=self.t.muted)
            y += gap
        return y

    def numbered(self, x, y, w, items, size=11, gap=8):
        for i, it in enumerate(items, 1):
            self.circle(x + 9, y + 8, 9, fill=self.t.accent)
            self.string(x + 9, y + 11.5, str(i), 9, "#FFFFFF", bold=True, align="center")
            head, body = it if isinstance(it, tuple) else (it, None)
            hgt = self.text(x + 26, y + 1, w - 26, head, size=size, bold=True)
            if body:
                hgt += 2 + self.text(x + 26, y + hgt + 3, w - 26, body, size=size - 1.5, color=self.t.muted)
            y += max(hgt, 18) + gap
        return y

    def table(self, x, y, rows, widths, size=9, header=True, right=(), bold_rows=(), zebra=True, head_fill=None,
              head_color="#FFFFFF", pad=4, line=True, total_rows=(), font=None, bold_font=None):
        f, fb = font or self.t.font, bold_font or self.t.bold
        st = ParagraphStyle("t", fontName=f, fontSize=size, leading=size * 1.22, textColor=self.t.ink)
        st_r = ParagraphStyle("tr", parent=st, alignment=TA_RIGHT)
        st_b = ParagraphStyle("tb", parent=st, fontName=fb)
        st_br = ParagraphStyle("tbr", parent=st_b, alignment=TA_RIGHT)
        st_h = ParagraphStyle("th", parent=st_b, textColor=hx(head_color))
        st_hr = ParagraphStyle("thr", parent=st_h, alignment=TA_RIGHT)
        data = []
        n = len(rows)
        for i, r in enumerate(rows):
            out = []
            for j, v in enumerate(r):
                txt = escape(D.safe("" if v is None else str(v))).replace("\n", "<br/>")
                if header and i == 0:
                    s = st_hr if j in right else st_h
                elif i in bold_rows or (i - n) in bold_rows or i in total_rows or (i - n) in total_rows:
                    s = st_br if j in right else st_b
                else:
                    s = st_r if j in right else st
                out.append(Paragraph(txt, s))
            data.append(out)
        t = Table(data, colWidths=widths)
        cmds = [("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), pad),
                ("RIGHTPADDING", (0, 0), (-1, -1), pad), ("TOPPADDING", (0, 0), (-1, -1), pad * 0.7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), pad * 0.85)]
        if header:
            cmds.append(("BACKGROUND", (0, 0), (-1, 0), hx(head_fill) if head_fill else self.t.accent))
        if line:
            cmds.append(("LINEBELOW", (0, 1), (-1, -1), 0.4, self.t.line))
        if zebra:
            for i in range(1 if header else 0, n):
                if (i % 2 == 0) and i not in total_rows and (i - n) not in total_rows:
                    cmds.append(("BACKGROUND", (0, i), (-1, i), tint(self.t.soft, 0.3)))
        for i in total_rows:
            k = i if i >= 0 else n + i
            cmds.append(("BACKGROUND", (0, k), (-1, k), self.t.soft))
            cmds.append(("LINEABOVE", (0, k), (-1, k), 0.8, self.t.ink))
        t.setStyle(TableStyle(cmds))
        _, h = t.wrapOn(self.c, sum(widths), 10000)
        t.drawOn(self.c, x, H - y - h)
        return h

    def tile(self, x, y, w, h, value, label, delta=None, good=True, fill=None):
        self.rect(x, y, w, h, fill=fill or self.t.soft, r=6)
        self.string(x + 12, y + 18, label, 8.5, self.t.muted)
        self.string(x + 12, y + 18 + 26, value, 22, self.t.ink, bold=True)
        if delta:
            col = "#2F6B4F" if good else "#B3412F"
            arrow = "▲" if good else "▼"
            self.string(x + 12, y + h - 12, f"{arrow} {delta}", 8.5, col, font="DejaVu" if _DJ else None)

    def avatar(self, x, y, r, initials, fill=None):
        self.circle(x, y, r, fill=fill or self.t.accent)
        self.string(x, y + r * 0.35, initials, r * 0.85, "#FFFFFF", bold=True, align="center")

    # ---------------------------------------------------------------- charts
    def vbars(self, x, y, w, h, labels, values, fmt, color=None, emphasis=None, label_idx=None, ticks=3,
              value_size=8.5, label_size=8, muted_others=True):
        """Vertical bars on one axis. emphasis: index drawn in the full colour (others tinted).
        label_idx: indexes that get a value label (selective, not every bar)."""
        color = hx(color) if color else self.t.accent
        vmax = max(values) or 1
        top = _nice(vmax)
        base = y + h
        for k in range(ticks + 1):
            v = top * k / ticks
            yy = base - h * v / top
            self.line(x, yy, x + w, yy, color="#E6E8E6" if k else "#9AA19C", lw=0.5 if k else 0.8)
            if k:
                self.string(x - 4, yy + 3, fmt(v), 7, self.t.muted, align="right")
        n = len(values)
        slot = w / n
        bw = min(slot * 0.56, 46)
        for i, v in enumerate(values):
            bh = h * v / top
            bx = x + slot * i + (slot - bw) / 2
            emph = emphasis if isinstance(emphasis, (set, list, tuple)) else ({emphasis} if emphasis is not None else None)
            col = color if (emph is None or i in emph or not muted_others) else tint(color, 0.55)
            if bh > 0:
                self.rect(bx, base - bh, bw, bh, fill=col, r=min(4, bh / 2))
                self.rect(bx, base - min(bh, 4), bw, min(bh, 4), fill=col)
            self.string(bx + bw / 2, base + 12, labels[i], label_size, self.t.muted, align="center")
            if label_idx is not None and i in label_idx:
                self.string(bx + bw / 2, base - bh - 5, fmt(v), value_size, self.t.ink, bold=True, align="center")

    def hbars(self, x, y, w, labels, values, fmt, color=None, bar_h=14, gap=10, label_w=110, emphasis=None, size=9):
        color = hx(color) if color else self.t.accent
        vmax = max(values) or 1
        for i, (lab, v) in enumerate(zip(labels, values)):
            yy = y + i * (bar_h + gap)
            self.text(x, yy + 1, label_w - 6, lab, size=size, color=self.t.ink)
            bw = (w - label_w - 60) * v / vmax
            col = color if (emphasis is None or i == emphasis) else tint(color, 0.45)
            if bw > 0:
                self.rect(x + label_w, yy, bw, bar_h, fill=col, r=min(4, bw / 2))
                self.rect(x + label_w, yy, min(4, bw), bar_h, fill=col)
            self.string(x + label_w + bw + 6, yy + bar_h * 0.72, fmt(v), size, self.t.ink, bold=True)
        return y + len(values) * (bar_h + gap)

    def gantt(self, x, y, w, phases, weeks, label_w=170, row_h=20, color=None, week_label="Sem."):
        """phases: [(name, start_week (1-based), length_in_weeks, milestone_text_or_None)]"""
        color = hx(color) if color else self.t.accent
        cw = (w - label_w) / weeks
        for k in range(weeks):
            self.string(x + label_w + cw * k + cw / 2, y + 9, f"{week_label} {k + 1}", 7.5, self.t.muted, align="center")
            self.line(x + label_w + cw * k, y + 14, x + label_w + cw * k, y + 18 + row_h * len(phases), color="#ECEEEC", lw=0.5)
        for i, (name, s, n, ms) in enumerate(phases):
            yy = y + 18 + i * row_h
            self.text(x, yy + 3, label_w - 8, name, size=8.8)
            bx = x + label_w + cw * (s - 1) + 2
            self.rect(bx, yy + 4, cw * n - 4, row_h - 9, fill=color if not ms else tint(color, 0.35), r=4)
            if ms:
                tw = self.width(ms, 7.5)
                if bx + cw * n + 2 + tw <= x + w:
                    self.string(bx + cw * n + 2, yy + 13, ms, 7.5, self.t.muted)
                elif tw + 8 <= cw * n - 4:
                    self.string(bx + cw * n - 10, yy + 13, ms, 7.5, "#FFFFFF", bold=True, align="right")
                else:
                    self.string(bx - 4, yy + 13, ms, 7.5, self.t.muted, align="right")
        return y + 18 + row_h * len(phases)


def sprout(c, x, y, size=14, color="#2F6B4F"):
    """Brote Sur mark (a sprout: stem + two leaves) on a raw canvas, bottom-left coords at (x, y)."""
    c.saveState()
    col = hx(color)
    c.setStrokeColor(col)
    c.setFillColor(col)
    c.setLineWidth(size * 0.09)
    c.setLineCap(1)
    c.line(x + size * 0.5, y, x + size * 0.5, y + size * 0.62)
    for ang, dx in ((38, 1), (-38, -1)):
        c.saveState()
        c.translate(x + size * 0.5, y + size * 0.55)
        c.rotate(ang)
        c.ellipse(-size * 0.17, 0, size * 0.17, size * 0.5, fill=1, stroke=0)
        c.restoreState()
    c.restoreState()


def _nice(v):
    import math
    if v <= 0:
        return 1
    e = 10 ** math.floor(math.log10(v))
    for m in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10):
        if m * e >= v:
            return m * e
    return 10 * e


_FONT_DIRS.append("/usr/share/fonts/truetype/dejavu")
_DJ = _register("DejaVu", "DejaVuSans.ttf")  # has the arrows the base fonts lack
