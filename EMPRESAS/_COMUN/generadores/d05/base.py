"""Wisłotrans (05): ground truth loading, paths, Polish formats, TTF fonts and PDF helpers for the DATOS generator."""
import csv
import datetime as dt
import json
import os
import random
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import docs as D  # noqa: E402
from comun import default_root, fmt_iban  # noqa: E402

from reportlab.lib import colors  # noqa: E402
from reportlab.lib.enums import TA_RIGHT, TA_CENTER, TA_JUSTIFY  # noqa: E402
from reportlab.lib.styles import ParagraphStyle  # noqa: E402
from reportlab.lib.units import mm  # noqa: E402
from reportlab.pdfbase import pdfmetrics  # noqa: E402
from reportlab.pdfbase.ttfonts import TTFont  # noqa: E402
from reportlab.platypus import Flowable, Paragraph, Table, TableStyle  # noqa: E402

ROOT = default_root(os.path.join(os.path.dirname(HERE), "x.py"))
CO_DIR = os.path.join(ROOT, "05 Wislotrans Logistyka - Polonia")
V = os.path.join(CO_DIR, "_CONTROL", "verdad")
CTRL = os.path.join(CO_DIR, "_CONTROL")
REPO = os.path.dirname(ROOT)
OUT = os.path.join(CO_DIR, "DATOS")
SAMPLES = os.path.join(REPO, "MUESTRAS", "05")
SAMPLE = False


def set_sample(flag):
    """Sample mode: every module writes one file of each type into MUESTRAS/05."""
    global OUT, SAMPLE
    SAMPLE = flag
    OUT = SAMPLES if flag else os.path.join(CO_DIR, "DATOS")


def out(*parts):
    return os.path.join(OUT, *parts)


TODAY = dt.date(2026, 12, 7)
P_START, P_END = dt.date(2026, 6, 1), dt.date(2026, 11, 30)
Q2 = Decimal("0.01")
ZERO = Decimal("0")


def R(*keys):
    """Deterministic random generator per item."""
    return random.Random(D.h("wislotrans", *keys, n=16))


def rows(name):
    with open(os.path.join(V, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def dd(s):
    return dt.date.fromisoformat(s) if s else None


def dtm(s):
    return dt.datetime.strptime(s, "%Y-%m-%d %H:%M") if s else None


def dec(s):
    return Decimal(s) if s not in (None, "") else ZERO


def b(s):
    return s == "true"


# ------------------------------------------------------------------ Polish formats
MIES = ["styczeń", "luty", "marzec", "kwiecień", "maj", "czerwiec", "lipiec", "sierpień", "wrzesień", "październik",
        "listopad", "grudzień"]
MIES_D = ["stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca", "sierpnia", "września",
          "października", "listopada", "grudnia"]
DNI = ["poniedziałek", "wtorek", "środa", "czwartek", "piątek", "sobota", "niedziela"]


def pl(x, dec_=2):
    """1234567.8 -> '1 234 567,80' (Polish: space for thousands, comma for decimals)."""
    return D.num(x, dec_, " ", ",")


def pln(x):
    return pl(x) + " zł"


def d_pl(d):
    return d.strftime("%d.%m.%Y") if d else ""


def dt_pl(t):
    return t.strftime("%d.%m.%Y %H:%M") if t else ""


def fecha_larga(d):
    return f"{d.day} {MIES_D[d.month - 1]} {d.year} r."


def slownie(x, cur="PLN"):
    """Amount in words, Polish (for invoices): 'jeden tysiąc dwieście złotych 50/100'."""
    jed = ["", "jeden", "dwa", "trzy", "cztery", "pięć", "sześć", "siedem", "osiem", "dziewięć"]
    nas = ["dziesięć", "jedenaście", "dwanaście", "trzynaście", "czternaście", "piętnaście", "szesnaście",
           "siedemnaście", "osiemnaście", "dziewiętnaście"]
    dzi = ["", "", "dwadzieścia", "trzydzieści", "czterdzieści", "pięćdziesiąt", "sześćdziesiąt", "siedemdziesiąt",
           "osiemdziesiąt", "dziewięćdziesiąt"]
    set_ = ["", "sto", "dwieście", "trzysta", "czterysta", "pięćset", "sześćset", "siedemset", "osiemset", "dziewięćset"]

    def trzy(n):
        s, d_, j = n // 100, (n // 10) % 10, n % 10
        out_ = [set_[s]]
        if d_ == 1:
            out_.append(nas[j])
        else:
            out_ += [dzi[d_], jed[j]]
        return " ".join(w for w in out_ if w)

    def forma(n, f1, f2, f5):
        if n == 1:
            return f1
        if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
            return f2
        return f5

    x = Decimal(x).quantize(Q2)
    neg = x < 0
    x = abs(x)
    zl = int(x)
    gr = int((x - zl) * 100)
    parts = []
    mln, tys, rest = zl // 1_000_000, (zl // 1000) % 1000, zl % 1000
    if mln:
        parts.append((trzy(mln) if mln > 1 else "jeden") + " " + forma(mln, "milion", "miliony", "milionów"))
    if tys:
        parts.append((trzy(tys) if tys > 1 else "jeden") + " " + forma(tys, "tysiąc", "tysiące", "tysięcy"))
    if rest or not parts:
        parts.append(trzy(rest) or "zero")
    unit = {"PLN": forma(zl, "złoty", "złote", "złotych"), "EUR": "euro"}[cur]
    cents = f"{gr:02d}/100"
    return ("minus " if neg else "") + " ".join(parts) + f" {unit} {cents}"


# ------------------------------------------------------------------ fonts
FONT_DIRS = ["/usr/share/fonts/truetype/liberation", "/usr/share/fonts/truetype/dejavu",
             "/usr/share/fonts/truetype/crosextra", "/usr/share/fonts/truetype/freefont"]


def _font_path(fn):
    for d_ in FONT_DIRS:
        p = os.path.join(d_, fn)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(fn)


_REG = set()


def reg(name, fn):
    if name not in _REG:
        pdfmetrics.registerFont(TTFont(name, _font_path(fn)))
        _REG.add(name)
    return name


reg("Arial", "LiberationSans-Regular.ttf")
reg("Arial-Bold", "LiberationSans-Bold.ttf")
reg("Arial-Italic", "LiberationSans-Italic.ttf")
reg("Times", "LiberationSerif-Regular.ttf")
reg("Times-B", "LiberationSerif-Bold.ttf")
reg("Times-I", "LiberationSerif-Italic.ttf")
reg("Calibri", "Carlito-Regular.ttf")
reg("Calibri-Bold", "Carlito-Bold.ttf")
reg("DejaVu", "DejaVuSans.ttf")
reg("DejaVu-Bold", "DejaVuSans-Bold.ttf")
reg("Mono", "LiberationMono-Regular.ttf")
reg("Mono-Bold", "LiberationMono-Bold.ttf")
FONT_FILES = {"Arial": "LiberationSans-Regular.ttf", "Arial-Bold": "LiberationSans-Bold.ttf",
              "Times": "LiberationSerif-Regular.ttf", "Calibri": "Carlito-Regular.ttf",
              "DejaVu": "DejaVuSans.ttf", "Hand": "FreeSerifItalic.ttf", "HandB": "FreeSansOblique.ttf",
              "Mono": "LiberationMono-Regular.ttf", "Mono-Bold": "LiberationMono-Bold.ttf",
              "DejaVu-Bold": "DejaVuSans-Bold.ttf", "Arial-Italic": "LiberationSans-Italic.ttf"}


def font_file(name):
    return _font_path(FONT_FILES[name])


def styles(base=8.5, font="Arial", bold="Arial-Bold"):
    S = {
        "n": ParagraphStyle("n", fontName=font, fontSize=base, leading=base * 1.28),
        "s": ParagraphStyle("s", fontName=font, fontSize=base - 1.5, leading=(base - 1.5) * 1.25),
        "xs": ParagraphStyle("xs", fontName=font, fontSize=base - 2.5, leading=(base - 2.5) * 1.25,
                             textColor=colors.HexColor("#555555")),
        "b": ParagraphStyle("b", fontName=bold, fontSize=base, leading=base * 1.28),
        "r": ParagraphStyle("r", fontName=font, fontSize=base, leading=base * 1.28, alignment=TA_RIGHT),
        "rb": ParagraphStyle("rb", fontName=bold, fontSize=base, leading=base * 1.28, alignment=TA_RIGHT),
        "c": ParagraphStyle("c", fontName=font, fontSize=base, leading=base * 1.28, alignment=TA_CENTER),
        "cb": ParagraphStyle("cb", fontName=bold, fontSize=base, leading=base * 1.28, alignment=TA_CENTER),
        "h1": ParagraphStyle("h1", fontName=bold, fontSize=base + 6, leading=(base + 6) * 1.2, spaceAfter=4),
        "h2": ParagraphStyle("h2", fontName=bold, fontSize=base + 2.5, leading=(base + 2.5) * 1.25, spaceBefore=6,
                             spaceAfter=3),
        "h3": ParagraphStyle("h3", fontName=bold, fontSize=base + 0.5, leading=(base + 0.5) * 1.3, spaceBefore=4,
                             spaceAfter=2),
        "j": ParagraphStyle("j", fontName=font, fontSize=base, leading=base * 1.38, spaceAfter=4, alignment=TA_JUSTIFY),
    }
    S["_font"], S["_bold"] = font, bold
    return S


ST = styles()


def P(text, style="n", S=None, markup=False):
    S = S or ST
    t = str(text)
    if not markup:
        t = escape(t).replace("\n", "<br/>")
    return Paragraph(t, S[style] if isinstance(style, str) else style)


def table(rows_, widths, header=True, right=(), font_size=8, S=None, grid=True, zebra=False, bold_rows=(),
          pad=2.2, header_bg="#E8E8E8", valign="TOP", span=None, center=()):
    S = S or ST
    st_n = ParagraphStyle("tn", parent=S["n"], fontSize=font_size, leading=font_size * 1.22)
    st_r = ParagraphStyle("tr", parent=st_n, alignment=TA_RIGHT)
    st_c = ParagraphStyle("tc", parent=st_n, alignment=TA_CENTER)
    st_b = ParagraphStyle("tb", parent=st_n, fontName=S["_bold"])
    st_br = ParagraphStyle("tbr", parent=st_b, alignment=TA_RIGHT)
    data = []
    for i, r in enumerate(rows_):
        bold = (header and i == 0) or i in bold_rows or (i - len(rows_)) in bold_rows
        out_ = []
        for j, v in enumerate(r):
            if isinstance(v, Flowable):
                out_.append(v)
            else:
                txt = escape("" if v is None else str(v)).replace("\n", "<br/>")
                st = (st_br if j in right else st_b) if bold else (st_r if j in right else (st_c if j in center else st_n))
                out_.append(Paragraph(txt, st))
        data.append(out_)
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    cmds = [("VALIGN", (0, 0), (-1, -1), valign), ("LEFTPADDING", (0, 0), (-1, -1), pad),
            ("RIGHTPADDING", (0, 0), (-1, -1), pad), ("TOPPADDING", (0, 0), (-1, -1), pad * 0.6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), pad * 0.8)]
    if grid:
        cmds.append(("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9A9A9A")))
    elif header:
        cmds.append(("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black))
    if header and header_bg:
        cmds.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(header_bg)))
    if zebra:
        for i in range(1 if header else 0, len(rows_)):
            if i % 2 == 0:
                cmds.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F5F5F5")))
    for s in span or ():
        cmds.append(("SPAN",) + tuple(s))
    t.setStyle(TableStyle(cmds))
    return t


def kv(pairs, widths, font_size=8, S=None):
    return table([[a, b_] for a, b_ in pairs], widths, header=False, font_size=font_size, S=S, grid=False, pad=1.2)


class TStamp(Flowable):
    """Rubber stamp with Polish letters (TTF)."""

    def __init__(self, lines, seed=0, w=52 * mm, h_=18 * mm, color="#2B3A8C", round_=False):
        super().__init__()
        self.lines, self.seed, self.w, self.h_, self.color, self.round_ = lines, seed, w, h_, color, round_

    def wrap(self, aw, ah):
        return self.w, self.h_

    def draw(self):
        rng = random.Random(str(self.seed))
        c = self.canv
        c.saveState()
        c.translate(self.w / 2, self.h_ / 2)
        c.rotate(rng.uniform(-7, 7))
        c.setStrokeColor(colors.HexColor(self.color))
        c.setFillColor(colors.HexColor(self.color))
        c.setLineWidth(1.2)
        c.roundRect(-self.w / 2 + 2, -self.h_ / 2 + 2, self.w - 4, self.h_ - 4, 2)
        n = len(self.lines)
        for i, t in enumerate(self.lines):
            c.setFont("Arial-Bold" if i == 0 else "Arial", 8 if i == 0 else 6.2)
            c.drawCentredString(0, (n - 1) * 3.9 - i * 7.8 - 2.2, t)
        c.restoreState()


# ------------------------------------------------------------------ ground truth
EMP = json.load(open(os.path.join(V, "empresa.json"), encoding="utf-8"))
SUM = json.load(open(os.path.join(V, "_resumen.json"), encoding="utf-8"))
CUS = {r["code"]: r for r in rows("klienci.csv")}
SITES = {r["id"]: r for r in rows("lokalizacje.csv")}
LANES = {r["lane_id"]: r for r in rows("relacje.csv")}
CEN = rows("cenniki.csv")
UMOWY = rows("umowy.csv")
FUEL_IDX = {r["month"]: Decimal(r["diesel_wholesale_pln_l"]) for r in rows("indeks_paliwowy.csv")}
NBP = {r["date"]: (r["table"], Decimal(r["eur_pln"])) for r in rows("kursy_nbp.csv")}
VEH = {r["id"]: r for r in rows("pojazdy.csv")}
VEH_BY_PLATE = {r["plate"]: r for r in VEH.values()}
TRL = {r["id"]: r for r in rows("naczepy.csv")}
DRV = {r["id"]: r for r in rows("kierowcy.csv")}
SUP = {r["code"]: r for r in rows("dostawcy.csv")}
ORD = rows("zlecenia.csv")
ORD_BY = {o["id"]: o for o in ORD}
KUR = rows("kursy.csv")
KUR_BY = {k["id"]: k for k in KUR}
SUR = rows("doplaty.csv")
SUR_BY = defaultdict(list)
for _s in SUR:
    SUR_BY[_s["order"]].append(_s)
INV = rows("faktury_sprzedazy.csv")
INV_BY = {i["id"]: i for i in INV}
INVL = defaultdict(list)
for _l in rows("faktury_sprzedazy_pozycje.csv"):
    INVL[_l["invoice"]].append(_l)
SESS = rows("sesje_ksef.csv")
PAY = rows("wplaty.csv")
OPEN_AR = rows("saldo_otwarcia_naleznosci.csv")
PUR = rows("faktury_zakupu.csv")
PUR_BY = {p["id"]: p for p in PUR}
PURL = defaultdict(list)
for _l in rows("faktury_zakupu_pozycje.csv"):
    PURL[_l["purchase"]].append(_l)
PAYOUT = rows("platnosci_dostawcy.csv")
FUEL = rows("paliwo_transakcje.csv")
TOLLS = rows("oplaty_drogowe.csv")
STOPS = rows("postoje_gps.csv")
CLAIMS = rows("reklamacje.csv")
CLAIM_BY = {c["id"]: c for c in CLAIMS}
TRAPS = {t["id"]: t for t in rows("trampas.csv")}
STORAGE = rows("magazyn_k06.csv")
ORG = {r["id"]: r for r in rows("organigrama.csv")}

NIP = EMP["nip"]
NIP_F = EMP["nip_fmt"]
NAME = EMP["legal_name"]
ADDR1 = EMP["street"]
ADDR2 = f"{EMP['postal']} {EMP['city']}"
DOMAIN = EMP["email_domain"]
TEL = EMP["phone"]
WEB = EMP["web"]
IBAN_PLN = EMP["iban_pln"]
IBAN_EUR = EMP["iban_eur"]


def nbp_rate(d):
    return NBP[d.isoformat()] if isinstance(d, dt.date) else NBP[d]


def mail_of(pid):
    name = ORG[pid]["name"]
    first, last = name.split()[0], name.split()[-1]
    tr = str.maketrans("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ", "acelnoszzACELNOSZZ")
    return f"{first[0].lower()}.{last.translate(tr).lower()}@{DOMAIN}"


PEOPLE = {pid: dict(id=pid, name=o["name"], first=o["name"].split()[0], title=o["title_local"], email=mail_of(pid))
          for pid, o in ORG.items()}
MAILBOX = {"spedycja": f"spedycja@{DOMAIN}", "rozliczenia": f"rozliczenia@{DOMAIN}", "zarzad": f"k.nowak@{DOMAIN}"}


def podpis(pid, mobile=True):
    p = PEOPLE[pid]
    r = R("tel", pid)
    lines = [p["name"], p["title"], NAME, f"{ADDR1}, {ADDR2}", f"tel. {TEL}" +
             (f" | kom. +48 {r.randint(500, 799)} {r.randint(100, 999)} {r.randint(100, 999)}" if mobile else ""),
             p["email"] + " | " + WEB]
    return "\n".join(lines)


def cust_name(code, when=None):
    c = CUS[code]
    if code == "K04" and when and when >= dt.date(2026, 9, 1):
        return "Detalix Automotive Poland Sp. z o.o."
    return c["legal_name"]


def site_addr(sid):
    s = SITES[sid]
    return f"{s['street']}, {s['postal']} {s['city']}"


CC_NAME = {"PL": "Polska", "DE": "Niemcy", "NL": "Holandia", "BE": "Belgia", "FR": "Francja", "IT": "Włochy",
           "CZ": "Czechy", "SK": "Słowacja", "AT": "Austria"}


def write(path, data):
    D.write_bytes(path, data)
    return path


def footer_canvas(lines, font="Arial", size=6.5):
    """on_page drawing a small company footer (letterhead)."""
    def _f(c, doc):
        c.setFont(font, size)
        c.setFillColor(colors.HexColor("#555555"))
        y = 12 * mm
        for ln in lines:
            c.drawCentredString(doc.pagesize[0] / 2, y, ln)
            y -= size * 1.25
    return _f
