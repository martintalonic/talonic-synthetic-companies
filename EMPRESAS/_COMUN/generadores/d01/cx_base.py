"""Shared building blocks for Brote Sur's contractual documents (suppliers, office, corporate, staff, clients)."""
import datetime as dt
import os
from decimal import Decimal, ROUND_HALF_UP

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_RIGHT
from reportlab.platypus import Spacer, PageBreak, KeepTogether, Table, TableStyle, CondPageBreak

from .base import D, DRIVE, CUIT, R, MESES, fecha_larga
from .contratos import (S, J, esc, clause, grid, letras, pesos, dni, ORD, VALERIA_DNI, BS_REG, STAMP_BS, curly)

mm = D.mm
CX = os.path.join(DRIVE, "Contratos")
RRHH = os.path.join(DRIVE, "Administración", "RRHH")
BS_DOM = "Gorriti 4870, 2° piso, Ciudad Autónoma de Buenos Aires"
BS_HEAD = (f"BROTE SUR COMUNICACIÓN S.R.L., CUIT {CUIT}, con domicilio legal en {BS_DOM}, {BS_REG}")
REGISTRY = []          # every document generated: dicts for _CONTROL


def q0(x):
    return Decimal(x).quantize(Decimal(1), ROUND_HALF_UP)


def ars(x, dec=2):
    return "$ " + D.num(Decimal(x), dec)


def fl(d):
    return fecha_larga(d)


def dnum(d):
    return d.strftime("%d/%m/%Y")


def dni_from_cuit(cuit):
    n = int(cuit.split("-")[1])
    return f"{n:,}".replace(",", ".")


def en_dias(d):
    return f"a los {letras(d.day)} ({d.day}) días del mes de {MESES[d.month - 1]} de {d.year}"


# ------------------------------------------------------------------ parties and signatures
def party(label, name, *, dni_=None, caracter=None, company=None, stamp=None, color="#1F2F6B", signed=True,
          esign=None):
    return dict(label=label, name=name, dni=dni_, caracter=caracter, company=company, stamp=stamp, color=color,
                signed=signed, esign=esign)


BS_VALERIA = party("Por LA AGENCIA", "Valeria Ponce", dni_=VALERIA_DNI, caracter="Socia gerente",
                   company="BROTE SUR COMUNICACIÓN S.R.L.", stamp=STAMP_BS)


def sig_cell(p, seed):
    out = []
    if p["esign"]:
        out.append(J(f"<font color='#0B5E3C'><b>Firmado electrónicamente</b><br/>{esc(p['esign'])}</font>", "t"))
        out.append(Spacer(1, 3 * mm))
    elif p["signed"]:
        out.append(D.Signature(seed, w=48 * mm, h_=14 * mm, color=p["color"]))
    else:
        out.append(Spacer(1, 14 * mm))
    out.append(J("______________________________", "n"))
    lines = [f"<b>{esc(p['label'])}</b>", "Firma"]
    lines.append(f"Aclaración: {esc(p['name'])}" if p["signed"] or p["esign"] else "Aclaración:")
    if p["dni"]:
        lines.append(f"DNI: {p['dni']}" if p["signed"] or p["esign"] else "DNI:")
    if p["caracter"]:
        lines.append(f"Carácter: {esc(p['caracter'])}")
    if p["company"]:
        lines.append(esc(p["company"]))
    out.append(J("<br/>".join(lines), "t"))
    if p["stamp"] and p["signed"] and not p["esign"]:
        out.append(D.Stamp(p["stamp"], seed=seed + "st", w=58 * mm, h_=17 * mm,
                           color="#2B3A8C" if "BROTE" in p["stamp"][0] else "#5A2D82"))
    return out


def sig_block(parties, seed, keep=True):
    cells = [sig_cell(p, f"{seed}-{i}") for i, p in enumerate(parties)]
    rows = [cells[i:i + 2] for i in range(0, len(cells), 2)]
    rows = [r + [""] * (2 - len(r)) for r in rows]
    t = Table(rows, colWidths=[83 * mm, 83 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
    return KeepTogether([Spacer(1, 6 * mm), t]) if keep else t


# ------------------------------------------------------------------ page furniture
def page_fn(header_left="", header_right="", initials=(), letterhead=None, footer=None):
    """initials: list of (seed, color) for the per-page rúbricas of the parties that signed."""
    def on_page(c, doc):
        w, h = D.A4
        if letterhead:
            letterhead(c, doc)
        if header_left or header_right:
            c.setFont("Times-Roman", 7.5)
            c.setFillColor(colors.HexColor("#444444"))
            c.drawString(25 * mm, h - 13 * mm, D.safe(header_left))
            c.drawRightString(w - 22 * mm, h - 13 * mm, D.safe(header_right))
            c.setLineWidth(0.3)
            c.line(25 * mm, h - 14.5 * mm, w - 22 * mm, h - 14.5 * mm)
        for k, (seed, col) in enumerate(initials):
            s = D.Signature(f"{seed}{doc.page % 3}", w=24 * mm, h_=9 * mm, color=col, strokes=1)
            s.wrap(0, 0)
            s.drawOn(c, w - 52 * mm - 30 * mm * k, 11 * mm)
        if footer:
            c.setFont("Helvetica", 6.5)
            c.setFillColor(colors.HexColor("#666666"))
            c.drawCentredString(w / 2, 14 * mm, D.safe(footer))
    return on_page


def letterhead(name, sub, color="#333333", mark=None):
    def lh(c, doc):
        w, h = D.A4
        col = colors.HexColor(color)
        c.setFillColor(col)
        if mark == "circle":
            c.circle(26 * mm, h - 17 * mm, 4 * mm, fill=1, stroke=0)
        elif mark == "tri":
            p = c.beginPath()
            p.moveTo(22 * mm, h - 21 * mm)
            p.lineTo(26 * mm, h - 13 * mm)
            p.lineTo(30 * mm, h - 21 * mm)
            p.close()
            c.drawPath(p, fill=1, stroke=0)
        else:
            c.rect(22 * mm, h - 21 * mm, 8 * mm, 8 * mm, fill=1, stroke=0)
        c.setFont("Helvetica-Bold", 11.5)
        c.drawString(33 * mm, h - 17 * mm, D.safe(name))
        c.setFillColor(colors.HexColor("#555555"))
        c.setFont("Helvetica", 7.2)
        c.drawString(33 * mm, h - 21.5 * mm, D.safe(sub))
        c.setStrokeColor(col)
        c.setLineWidth(0.8)
        c.line(22 * mm, h - 24 * mm, w - 22 * mm, h - 24 * mm)
    return lh


def bs_letterhead(c, doc):
    w, h = D.A4
    c.setFillColor(colors.HexColor("#2F6B4F"))
    c.rect(0, h - 9 * mm, w, 9 * mm, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(20 * mm, h - 6 * mm, "brote sur")
    c.setFont("Helvetica", 7.5)
    c.drawRightString(w - 20 * mm, h - 6 * mm, D.safe("comunicación · branding · contenido"))
    c.setFillColor(colors.HexColor("#6B6B6B"))
    c.setFont("Helvetica", 7)
    c.drawString(20 * mm, 12 * mm, D.safe("Brote Sur Comunicación S.R.L. · CUIT " + CUIT + " · Gorriti 4870, 2° piso, CABA · "
                                          "+54 11 4775-2390 · www.brotesur.com.ar"))


# ------------------------------------------------------------------ generic contract
def contract_story(*, title, subtitle=None, intro, considerandos=(), preamble_end=None, clauses, closing, parties, seed,
                   anexos=(), after_sign=()):
    st = [J(title, "tit")]
    if subtitle:
        st.append(J(subtitle, "sub"))
    else:
        st.append(Spacer(1, 4 * mm))
    for p in ([intro] if isinstance(intro, str) else intro):
        st.append(J(p))
    if considerandos:
        st.append(J("<b>CONSIDERANDO:</b>"))
        for i, c in enumerate(considerandos):
            st.append(J(f"({chr(97 + i)}) {c}", "li"))
    if preamble_end:
        st.append(J(preamble_end))
    for i, (t, ps) in enumerate(clauses, 1):
        clause(st, i, t, ps)
    st.append(Spacer(1, 3 * mm))
    st.append(KeepTogether([J(closing), sig_block(parties, seed, keep=False)]))
    st += list(after_sign)
    for t, flows in anexos:
        st += [PageBreak(), J(t, "ah")] + list(flows)
    return st


def initials_for(parties, seed):
    return [(f"{seed}-r{i}", p["color"]) for i, p in enumerate(parties) if p["signed"] and not p["esign"]]


# ------------------------------------------------------------------ emitting
def emit(path, story, *, mode, when, on_page=None, numbers="Página {p} de {n}", margins=(25, 22, 22, 26), title="",
         author="", creator="", meta=None):
    """mode: scan | digital | esign. Records the document for _CONTROL."""
    kw = dict(margins=margins, page_numbers=numbers, on_page=on_page, title=title, author=author, creator=creator)
    if mode == "scan":
        D.scan_story(path, story, seed=os.path.basename(path), when=when, **kw)
    else:
        D.build_pdf(path, story, **kw)
    if meta is not None:
        meta = dict(meta)
        meta.setdefault("formato", {"scan": "PDF escaneado", "digital": "PDF digital", "esign": "PDF con firma electrónica"}[mode])
        meta["ruta"] = os.path.relpath(path, os.path.dirname(os.path.dirname(DRIVE)))
        REGISTRY.append(meta)
    return path


def esign_record(doc_name, signers, completed, envelope_seed):
    """Audit page of a (fictional) e-signature service. signers: [(name, email, when_txt, ip)]."""
    st = [PageBreak(), J("REGISTRO DE FIRMA ELECTRÓNICA", "tit"), J("FirmaClara · constancia de finalización", "sub")]
    eid = D.h("firmaclara", envelope_seed, n=32).upper()
    st.append(grid([["Campo", "Detalle"], ["Documento", esc(doc_name)],
                    ["Identificador del sobre", f"{eid[:8]}-{eid[8:12]}-{eid[12:16]}-{eid[16:20]}-{eid[20:]}"],
                    ["Estado", f"Completado — {esc(completed)}"],
                    ["Huella del documento (SHA-256)", D.h("firmaclara", envelope_seed, "hash", n=64)]],
                   [48 * mm, 118 * mm]))
    st.append(Spacer(1, 5 * mm))
    rows = [["Firmante", "Correo electrónico", "Eventos", "IP"]]
    for n, e, w, ip in signers:
        rows.append([esc(n), esc(e), esc(w), ip])
    st.append(grid(rows, [34 * mm, 48 * mm, 62 * mm, 22 * mm]))
    st.append(Spacer(1, 4 * mm))
    st.append(J("Cada firmante aceptó operar por medios electrónicos y validó su identidad mediante un código enviado a su "
                "correo electrónico. La presente constancia integra el documento firmado. Firma electrónica en los términos "
                "de los artículos 288 del Código Civil y Comercial de la Nación y 5 de la Ley 25.506.", "j"))
    return st


def money_words(x):
    return pesos(q0(x))


def add_months(d, k):
    t = d.year * 12 + d.month - 1 + k
    return dt.date(t // 12, t % 12 + 1, 1)


def pesos_c(x):
    """Amount in words with cents, as written in Argentine contracts: PESOS ... CON 45/100 ($ 900.526,45)."""
    x = Decimal(x).quantize(Decimal("0.01"))
    c = int((x - int(x)) * 100)
    return f"PESOS {letras(int(x)).upper()}" + (f" CON {c:02d}/100" if c else "") + f" ($ {D.num(x, 2)})"


def short(name, n):
    """Cut a project name at a word boundary, the way people shorten file names."""
    if len(name) <= n:
        return name
    words = name[:n].rsplit(" ", 1)[0].split(" ")
    while len(words) > 1 and (words[-1].lower() in {"sin", "con", "de", "del", "la", "el", "los", "las", "y", "e", "en",
                                                     "para", "por", "a", "al", "–", "-"} or not words[-1]):
        words.pop()
    return " ".join(words).rstrip(" –-,.:;")
