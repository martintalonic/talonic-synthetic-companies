"""Paper site diary (RDO - Relatório Diário de Obra): a printed form filled in by hand every working day.

Pampulha, Savassi and Buritis: the master of works scans the week's pages every Monday (one PDF per week, one page per
day). Vita Mater: the resident engineer photographs each page with his phone and sends it on WhatsApp; the office saves
the photos as they come ("WhatsApp Image ... .jpeg")."""
import datetime as dt
import io
import os
import tempfile
from collections import defaultdict

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from . import fotos
from .base import D, Out, DIARIO, DIARIO_ROWS, OBRAS, P, R, dd, item_of, MESES, obra_short
from .letterhead import logo

W, H = A4
try:
    pdfmetrics.registerFont(TTFont("Hand", "/usr/share/fonts/truetype/freefont/FreeSansOblique.ttf"))
    HAND = "Hand"
except Exception:  # noqa: BLE001
    HAND = "Helvetica-Oblique"
INK = ["#1F2F6B", "#22306E", "#1B2A5E"]
MESTRE = {"OB-201": "si06", "OB-202": "x01", "OB-203": "x02", "OB-198": "x08"}
ENGP = {"OB-201": "si05", "OB-202": "si07", "OB-203": "si07", "OB-198": "si05"}
FOLDER = {"OB-201": "Pampulha", "OB-202": "Savassi Corporate", "OB-203": "Vita Mater", "OB-198": "Alto Buritis"}
SHORT = {}


def short(oid, it):
    d = item_of(oid, it)["descricao"]
    d = d.split(",")[0].split("(")[0].split(":")[0]
    w = d.split()
    return " ".join(w[:6])


def hand(c, x, y, text, size=10, seed=0, maxw=None):
    """Hand-written-looking text: per-letter jitter, uneven size and a slight slope."""
    r = R("hand", seed, text[:20], x, y)
    c.saveState()
    c.setFillColor(colors.HexColor(r.choice(INK)))
    slope = r.uniform(-0.8, 0.8)
    cx = x
    for ch in D.safe(text):
        sz = size * r.uniform(0.92, 1.08)
        c.setFont(HAND, sz)
        c.drawString(cx, y + r.uniform(-0.6, 0.6) + (cx - x) * slope / 100, ch)
        cx += c.stringWidth(ch, HAND, sz) * r.uniform(0.98, 1.1)
        if maxw and cx - x > maxw:
            break
    c.restoreState()
    return cx


def hand_wrap(c, x, y, text, width, size=9.5, leading=13, seed=0, maxlines=8):
    words = D.safe(text).split()
    line, lines = "", []
    for w in words:
        t = (line + " " + w).strip()
        if c.stringWidth(t, HAND, size) * 1.05 > width:
            lines.append(line)
            line = w
        else:
            line = t
    if line:
        lines.append(line)
    for k, ln in enumerate(lines[:maxlines]):
        hand(c, x, y - k * leading, ln, size, seed=(seed, k))
    return y - len(lines[:maxlines]) * leading


def box(c, x, y, w, h, label=None):
    c.setLineWidth(0.7)
    c.rect(x, y - h, w, h)
    if label:
        c.setFont("Helvetica-Bold", 6.5)
        c.drawString(x + 2, y - 8, D.safe(label))


def check(c, x, y, on, seed):
    c.setLineWidth(0.6)
    c.rect(x, y, 7, 7)
    if on:
        r = R("chk", seed)
        c.saveState()
        c.setStrokeColor(colors.HexColor(INK[0]))
        c.setLineWidth(1.4)
        c.line(x - 1 + r.uniform(-1, 1), y + 2, x + 3, y - 1 + r.uniform(-1, 1))
        c.line(x + 3, y - 1, x + 10 + r.uniform(-1, 1), y + 10 + r.uniform(-1, 1))
        c.restoreState()


FUNC = [("Engenheiro", 1), ("Mestre / encarregado", 2), ("Pedreiros", 0.28), ("Serventes", 0.34), ("Carpinteiros", 0.12),
        ("Armadores", 0.10), ("Eletricistas / bombeiros", 0.06)]
SUBS_ON = {"OB-201": ["JR Instalações", "Hidrotec", "Construmão", "Sol Nascente", "Pinturas O. Preto"],
           "OB-202": ["Construmão", "Belo Vale", "Pinturas O. Preto", "Sol Nascente"],
           "OB-203": ["Belo Vale", "JR Instalações", "Hidrotec", "Pinturas O. Preto"], "OB-198": ["Pinturas O. Preto"]}
EQUIP = {"OB-201": "grua, elevador cremalheira, betoneira 400 L, serra circular", "OB-202": "grua, guincho, andaime fachadeiro, betoneira",
         "OB-203": "andaimes tubulares, furadeiras, aspirador industrial", "OB-198": "andaime, máquina de pintura"}


def page(c, row, page_no):
    oid = row["obra"]
    o = OBRAS[oid]
    d = dd(row["data"])
    seed = (oid, row["data"])
    r = R("rdo", *seed)
    # printed form
    logo(c, 16 * mm, H - 20 * mm, s=0.9)
    c.setFont("Helvetica-Bold", 13)
    c.drawCentredString(W / 2 + 20 * mm, H - 15 * mm, "RELATÓRIO DIÁRIO DE OBRA - RDO")
    c.setFont("Helvetica", 7)
    c.drawCentredString(W / 2 + 20 * mm, H - 20 * mm, "Construtora Serra do Ipê Ltda. - Modelo SDI-RDO-02 (rev. 2023)")
    c.setFont("Helvetica-Bold", 9)
    c.drawRightString(W - 14 * mm, H - 27 * mm, f"Folha nº {page_no:03d}")
    y = H - 30 * mm
    box(c, 14 * mm, y, 110 * mm, 12 * mm, "OBRA")
    box(c, 124 * mm, y, 40 * mm, 12 * mm, "DATA")
    box(c, 164 * mm, y, 32 * mm, 12 * mm, "DIA DA SEMANA")
    hand(c, 17 * mm, y - 10 * mm, obra_short(oid) if r.random() < 0.6 else o["nome"].replace("Residencial ", "Res. "), 11, seed)
    hand(c, 127 * mm, y - 10 * mm, d.strftime("%d/%m/%y") if r.random() < 0.5 else d.strftime("%d/%m/%Y"), 11, (seed, "d"))
    hand(c, 167 * mm, y - 10 * mm, row["dia_semana"], 10, (seed, "w"))
    y -= 14 * mm
    box(c, 14 * mm, y, 182 * mm, 16 * mm, "CONDIÇÕES DO TEMPO")
    c.setFont("Helvetica", 7.5)
    for k, (per, val) in enumerate([("Manhã", row["clima_manha"]), ("Tarde", row["clima_tarde"])]):
        yy = y - 8.5 * mm - k * 5 * mm
        c.drawString(18 * mm, yy, per)
        for j, op in enumerate(["bom", "nublado", "chuvoso"]):
            check(c, 34 * mm + j * 28 * mm, yy - 1, val == op, (seed, per, op))
            c.drawString(43 * mm + j * 28 * mm, yy, {"bom": "Bom", "nublado": "Nublado", "chuvoso": "Chuva"}[op])
    c.drawString(122 * mm, y - 8.5 * mm, "Praticável:")
    for j, op in enumerate(["sim", "parcial", "não"]):
        check(c, 138 * mm + j * 20 * mm, y - 9.5 * mm, row["praticavel"] == op, (seed, "p", op))
        c.drawString(147 * mm + j * 20 * mm, y - 8.5 * mm, op.capitalize())
    y -= 18 * mm
    box(c, 14 * mm, y, 90 * mm, 50 * mm, "EFETIVO PRÓPRIO")
    box(c, 106 * mm, y, 90 * mm, 50 * mm, "TERCEIROS / EQUIPAMENTOS")
    total = int(row["efetivo_proprio"])
    c.setFont("Helvetica", 7.5)
    rest = total
    for k, (fn, share) in enumerate(FUNC):
        yy = y - 13 * mm - k * 5 * mm
        c.drawString(17 * mm, yy, fn)
        c.line(70 * mm, yy - 1, 95 * mm, yy - 1)
        if total:
            n = share if isinstance(share, int) else int(total * share)
            if k == len(FUNC) - 1:
                n = max(0, rest)
            n = min(n, rest)
            rest -= n
            hand(c, 78 * mm, yy, str(n), 10, (seed, fn))
    c.drawString(17 * mm, y - 48 * mm, "TOTAL")
    hand(c, 78 * mm, y - 48 * mm, str(total), 11, (seed, "tot"))
    terc = int(row["efetivo_terceiros"])
    subs = SUBS_ON[oid][:]
    r.shuffle(subs)
    if terc:
        k = r.randint(1, min(3, len(subs)))
        parts = [terc // k] * k
        parts[-1] += terc - sum(parts)
        for j, (s, n) in enumerate(zip(subs[:k], parts)):
            hand(c, 109 * mm, y - 14 * mm - j * 6 * mm, f"{s}: {n}", 9.5, (seed, "t", j))
    else:
        hand(c, 109 * mm, y - 14 * mm, "—", 10, (seed, "t0"))
    c.setFont("Helvetica-Bold", 6.5)
    c.drawString(108 * mm, y - 34 * mm, "EQUIPAMENTOS")
    if total:
        hand_wrap(c, 109 * mm, y - 39 * mm, EQUIP[oid], 84 * mm, 8.8, 11, (seed, "eq"), maxlines=2)
    y -= 52 * mm
    box(c, 14 * mm, y, 182 * mm, 62 * mm, "SERVIÇOS EXECUTADOS")
    acts = [a for a in row["itens_em_execucao"].split("|") if a]
    lines = []
    flr = {"OB-201": 16, "OB-202": 13, "OB-203": 4, "OB-198": 12}[oid]
    for a in acts:
        loc = f"{r.randint(1, flr)}º pav."
        fl = floor_of(oid, a, d)
        if fl:
            loc = r.choice(fl).replace("pavimento", "pav.")
        if oid == "OB-203" and a == "3.4":
            loc = "1º pav." if d.month == 9 else ("2º pav." if d.month == 10 else "3º e 4º pav.")
        lines.append(f"{short(oid, a)} - {loc}")
    if int(row["efetivo_proprio"]) == 0:
        lines = ["Sem atividades"]
    yy = y - 13 * mm
    for k, ln in enumerate(lines):
        hand(c, 18 * mm, yy - k * 7 * mm, f"{k + 1}) {ln}", 10, (seed, "a", k))
    y -= 64 * mm
    box(c, 14 * mm, y, 182 * mm, 46 * mm, "OCORRÊNCIAS / OBSERVAÇÕES")
    occ = [o_ for o_ in row["ocorrencias"].split("|") if o_]
    yy = y - 13 * mm
    for k, t in enumerate(occ):
        yy = hand_wrap(c, 18 * mm, yy, t, 174 * mm, 9.5, 12.5, (seed, "o", k), maxlines=3) - 2
    if not occ:
        hand(c, 18 * mm, yy, r.choice(["Nada a registrar.", "Sem ocorrências.", "—", "Normal."]), 10, (seed, "o0"))
    y -= 48 * mm
    box(c, 14 * mm, y, 90 * mm, 22 * mm, "MESTRE DE OBRAS / RESIDENTE")
    box(c, 106 * mm, y, 90 * mm, 22 * mm, "ENGENHEIRO RESPONSÁVEL")
    D.Signature((seed, "m"), w=40 * mm, h_=11 * mm).drawOn(c, 30 * mm, y - 19 * mm)
    c.setFont("Helvetica", 7)
    c.drawString(17 * mm, y - 20.5 * mm, D.safe(P(MESTRE[oid])["name"]))
    if r.random() < 0.7 or d.weekday() == 4:
        D.Signature((seed, "e"), w=40 * mm, h_=11 * mm).drawOn(c, 122 * mm, y - 19 * mm)
    c.drawString(109 * mm, y - 20.5 * mm, D.safe(P(ENGP[oid])["name"]))
    c.setFont("Helvetica", 5.5)
    c.setFillColor(colors.HexColor("#9A9A9A"))
    c.drawString(14 * mm, 7 * mm, D.SYNTH_NOTE)
    c.setFillColor(colors.black)


def floor_of(oid, it, d):
    """Floors where a floor-by-floor item was measured in the month of d (from the boletim's memória)."""
    from .base import MED, MEDI
    ym = d.strftime("%Y-%m")
    for m in MED:
        if m["obra"] == oid and m["mes"] == ym:
            for x in MEDI[m["bm"]]:
                if x["item"] == it and x["locais"]:
                    return [l for l in x["locais"].split("|") if l]
    return None


def weeks(oid):
    rows = sorted([r for r in DIARIO_ROWS if r["obra"] == oid], key=lambda r: r["data"])
    out = defaultdict(list)
    for r in rows:
        d = dd(r["data"])
        monday = d - dt.timedelta(days=d.weekday())
        out[monday].append(r)
    return out


NAMES = {"OB-201": lambda m: f"Diario de obra Pampulha semana {m.strftime('%d-%m')}.pdf",
         "OB-202": lambda m: f"RDO Savassi {m.isoformat()}.pdf",
         "OB-198": lambda m: f"Diário Buritis {m.strftime('%d.%m.%Y')}.pdf"}


def page_no(oid, d):
    o = OBRAS[oid]
    y, m = int(o["inicio"][:4]), int(o["inicio"][5:])
    start = dt.date(y, m, 1)
    return 1 + int((d - start).days * 6 / 7)


def build_week(oid, monday, rows):
    folder = DIARIO(FOLDER[oid], monday.strftime("%Y-%m"))
    path = os.path.join(folder, NAMES[oid](monday))
    with tempfile.TemporaryDirectory() as td:
        clean = os.path.join(td, "c.pdf")
        c = canvas.Canvas(clean, pagesize=A4, invariant=1)
        for r in rows:
            page(c, r, page_no(oid, dd(r["data"])))
            c.showPage()
        c.save()
        scan_day = rows[-1]["data"]
        D.scan(clean, path, ("rdo", oid, monday), when=dd(scan_day) + dt.timedelta(days=2), dpi=96, quality=45)
    return path


def build_photo(row):
    """Vita Mater: phone photo of the page, saved from WhatsApp Web."""
    import subprocess
    d = dd(row["data"])
    rr = R("vmphoto", row["data"])
    when = dt.datetime(d.year, d.month, d.day, rr.randint(16, 18), rr.randint(0, 59), rr.randint(0, 59))
    with tempfile.TemporaryDirectory() as td:
        clean = os.path.join(td, "c.pdf")
        c = canvas.Canvas(clean, pagesize=A4, invariant=1)
        page(c, row, page_no("OB-203", d))
        c.showPage()
        c.save()
        subprocess.run(["pdftoppm", "-r", "80", "-png", clean, os.path.join(td, "p")], check=True)
        im = Image.open(os.path.join(td, [f for f in os.listdir(td) if f.endswith(".png")][0])).convert("RGB")
    # put the page on a table, slightly rotated, with uneven light
    bg = Image.new("RGB", (im.size[0] + 160, im.size[1] + 200), (112, 86, 60))
    im = im.rotate(rr.uniform(-4, 4), expand=True, fillcolor=(112, 86, 60))
    bg.paste(im, ((bg.size[0] - im.size[0]) // 2, (bg.size[1] - im.size[1]) // 2))
    shade = Image.linear_gradient("L").resize(bg.size).rotate(rr.choice([0, 90, 180, 270]))
    bg = Image.composite(bg, Image.new("RGB", bg.size, (60, 50, 40)), shade.point(lambda v: 170 + v // 3))
    name = f"WhatsApp Image {when.strftime('%Y-%m-%d at %H.%M.%S')}.jpeg"
    path = DIARIO(FOLDER["OB-203"], d.strftime("%Y-%m"), name)
    D.write_bytes(path, fotos.jpeg_bytes(bg, quality=62))
    return path


def run():
    docs = []
    for oid in ("OB-201", "OB-202", "OB-198"):
        wk = weeks(oid)
        keys = sorted(wk)
        if Out.sample:
            keys = [k for k in keys if k == dt.date(2026, 10, 12)] if oid == "OB-202" else []
        for monday in keys:
            p = build_week(oid, monday, wk[monday])
            docs.append({"obra": oid, "path": p, "dias": [r["data"] for r in wk[monday]]})
    vm = sorted([r for r in DIARIO_ROWS if r["obra"] == "OB-203"], key=lambda r: r["data"])
    if Out.sample:
        vm = [r for r in vm if r["data"] == "2026-10-14"]
    for r in vm:
        docs.append({"obra": "OB-203", "path": build_photo(r), "dias": [r["data"]]})
    return docs
