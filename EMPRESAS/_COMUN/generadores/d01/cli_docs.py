"""Brote Sur - project documents in Clientes/<client>/<project folder>/.

Three builders, driven by spec dicts that live in cp_a.py and cp_b.py (one list DOCS per module):

  kind "brief_pdf"  - the client's own brief, written in Word and exported to PDF, on the client's letterhead.
  kind "brief_docx" - the client's own brief sent as a Word file.
  kind "brief_gdoc" - Brote Sur's internal brief (Google Docs export, agency header) when the client briefed by mail,
                      call or meeting; or the brief the agency wrote for a foreign client.
  kind "seguimiento" - the account's tracker (Google Sheets look): Cronograma, Entregables, Costos (supplier invoices of the
                      project read from comprobantes_recibidos.csv, plus extra lines), optional extra tabs.
  kind "acta"       - a signed delivery note / acceptance certificate, scanned (issuer Brote Sur or the client).

Common spec keys: kind*, client* (R1..X2), folder* (project folder name), file* (file name without extension),
project (P-xx-xx), when (datetime of the file).

Blocks (brief_pdf / brief_docx / brief_gdoc body):
  ("h", "1. Antecedentes")                       heading
  ("p", "text with <b>bold</b>")                 paragraph (simple <b>, <i> markup)
  ("bl", ["item", ...])                          bullets
  ("nl", ["item", ...])                          numbered list
  ("grid", rows, widths_mm, opts)                table; opts: {"head": True, "shade_first": False, "size": 9.5}
  ("kv", [(label, value), ...])                  two-column key/value table, first column shaded
  ("sp", 4)                                      vertical space in mm
  ("note", "small grey text")

brief_pdf / brief_docx extra keys:
  lh = {"name": "LÁCTEOS DEL PLATA", "sub": "Gerencia de Marketing", "code": "MKT-F-07 · Brief de campaña · rev. 03",
        "footer": "...", "color": "#1D4E89", "mark": "drop|circle|square|leaf|bar|none"}
  title, subtitle, body*, signoff ("Aprobó: ... · dd/mm/aaaa"), author, font ("cal"|"sans"|"serif"), page_numbers
brief_gdoc extra keys: title, subtitle, body*, author (bs id), meta [(k, v)] shown under the title.

seguimiento keys: title*, subtitle*, owner* (bs id), fill ("B45F06"),
  hitos* = [(hito, responsable (bs id, name or client), plan date|None, real date|None, comentario, estado="Hecho")],
  entregables = {"name": "Piezas", "header": [...], "rows": [[...]], "widths": {col: w}, "formats": {col: fmt},
                 "total": True, "subtitle": "..."},
  costos = True | {"extra": [(proveedor, concepto, comprobante, fecha, neto, iva, total, nota)], "notas": {sup_id: "..."},
                   "facturado": True}   # supplier invoices come from REC; billed amounts from emitidas
  tabs = [{"name", "header", "rows", "widths", "formats", "wrap", "title"}], notes = [(cell, text)] on Cronograma.
acta keys: issuer ("brote" | {"name", "lines": [...], "cuit"}), title*, numero, fecha* (date), lugar, intro*, items*
  [(cant, descripción, formato/entrega)], obs [texts], firmas* [{"rol", "nombre", "dni", "fecha", "stamp": [lines] | None,
  "hand": "handwritten note", "color": "#1F2F8B"}], scan_when (datetime), seed.
"""
import datetime as dt
import os
import re
from decimal import Decimal

from .base import D, CLI, PEOPLE, REC, INV, SUP, PROY, money, dd, CUIT
from .clientes import CLIENTES, FOLDER, gsheet

D_ = dt.date


def path_of(sp, ext, base=None):
    return os.path.join(base or CLIENTES, FOLDER[sp["client"]], sp["folder"], D.fname(sp["file"]) + ext)


def _who(x):
    return PEOPLE[x]["name"] if x in PEOPLE else x


# ------------------------------------------------------------------ PDF briefs
def _styles(font, color):
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from . import slides as SL
    if font == "serif":
        F, FB = "Times-Roman", "Times-Bold"
    elif font == "sans":
        F, FB = SL.SANS, SL.SANS_B
    else:
        F, FB = SL.CAL, SL.CAL_B
    c = colors.HexColor(color)
    grey = colors.HexColor("#5B6B7F")
    return F, FB, {
        "n": ParagraphStyle("n", fontName=F, fontSize=10.5, leading=13.6, spaceAfter=5),
        "t": ParagraphStyle("t", fontName=FB, fontSize=17, leading=21, textColor=c, spaceAfter=2),
        "st": ParagraphStyle("st", fontName=F, fontSize=11, leading=14, textColor=grey, spaceAfter=10),
        "h": ParagraphStyle("h", fontName=FB, fontSize=12, leading=15, textColor=c, spaceBefore=9, spaceAfter=4),
        "b": ParagraphStyle("b", fontName=F, fontSize=10.5, leading=13.6, leftIndent=12, bulletIndent=2, spaceAfter=2),
        "c": ParagraphStyle("c", fontName=F, fontSize=9.5, leading=12),
        "cb": ParagraphStyle("cb", fontName=FB, fontSize=9.5, leading=12),
        "note": ParagraphStyle("note", fontName=F, fontSize=8.5, leading=11, textColor=grey, spaceAfter=4),
    }


def _markup(t, F, FB):
    """<b> inside paragraphs, mapped to the bold font explicitly (the TTF families have no automatic bold mapping)."""
    return re.sub(r"<b>(.*?)</b>", lambda m_: f"<font name='{FB}'>{m_.group(1)}</font>", t)


def _story(body, S, F, FB, line_color="#9FB3C8", head_bg="#DCE6F1", first_bg="#EEF3F8"):
    from reportlab.lib import colors
    from reportlab.platypus import Paragraph, Spacer, Table, TableStyle, KeepTogether, ListFlowable, ListItem
    mm_ = D.mm
    P_ = lambda t, s="n": Paragraph(_markup(t, F, FB), S[s])  # noqa: E731

    def grid(rows, widths, head=True, shade_first=False, size=None):
        st_c, st_b = S["c"], S["cb"]
        if size:
            from reportlab.lib.styles import ParagraphStyle
            st_c = ParagraphStyle("cx", parent=S["c"], fontSize=size, leading=size * 1.26)
            st_b = ParagraphStyle("cbx", parent=S["cb"], fontSize=size, leading=size * 1.26)
        data = [[Paragraph(_markup(str(c), F, FB), st_b if (head and i == 0) or (shade_first and j == 0) else st_c)
                 for j, c in enumerate(r)] for i, r in enumerate(rows)]
        t = Table(data, colWidths=[w * mm_ for w in widths], repeatRows=1 if head else 0)
        cmd = [("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor(line_color)), ("VALIGN", (0, 0), (-1, -1), "TOP"),
               ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
        if head:
            cmd.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(head_bg)))
        if shade_first:
            cmd.append(("BACKGROUND", (0, 0), (0, -1), colors.HexColor(first_bg)))
        t.setStyle(TableStyle(cmd))
        return t

    out = []
    for blk in body:
        k = blk[0]
        if k == "h":
            out.append(P_(blk[1], "h"))
        elif k == "p":
            out.append(P_(blk[1]))
        elif k == "note":
            out.append(P_(blk[1], "note"))
        elif k == "bl":
            out += [Paragraph(_markup(t, F, FB), S["b"], bulletText="•") for t in blk[1]]
        elif k == "nl":
            out += [Paragraph(_markup(t, F, FB), S["b"], bulletText=f"{i}.") for i, t in enumerate(blk[1], 1)]
        elif k == "grid":
            o = blk[3] if len(blk) > 3 else {}
            out.append(grid(blk[1], blk[2], head=o.get("head", True), shade_first=o.get("shade_first", False), size=o.get("size")))
        elif k == "kv":
            out.append(grid([[a, b] for a, b in blk[1]], blk[2] if len(blk) > 2 else [45, 121], head=False, shade_first=True))
        elif k == "sp":
            out.append(Spacer(1, blk[1] * mm_))
        else:
            raise ValueError(f"bloque desconocido: {k}")
    kept = []
    for f in out:                               # Word's "keep with next" on headings followed by a table
        if kept and isinstance(f, Table) and isinstance(kept[-1], Paragraph) and kept[-1].style.name == "h":
            kept[-1] = KeepTogether([kept[-1], f])
        else:
            kept.append(f)
    return kept


def _letterhead(lh, F, FB):
    from reportlab.lib import colors

    def draw(c, doc):
        w, h = D.A4
        mm_ = D.mm
        col = colors.HexColor(lh.get("color", "#1D4E89"))
        grey = colors.HexColor("#5B6B7F")
        mark = lh.get("mark", "square")
        x0 = 22 * mm_
        c.setFillColor(col)
        tx = 22 * mm_
        if mark == "drop":
            p = c.beginPath()
            x, y = 22 * mm_, h - 22 * mm_
            p.moveTo(x, y + 9 * mm_)
            p.curveTo(x + 1.5 * mm_, y + 5 * mm_, x + 4 * mm_, y + 3.5 * mm_, x + 4 * mm_, y + 1.5 * mm_)
            p.curveTo(x + 4 * mm_, y - 1 * mm_, x + 2 * mm_, y - 2.5 * mm_, x, y - 2.5 * mm_)
            p.curveTo(x - 2 * mm_, y - 2.5 * mm_, x - 4 * mm_, y - 1 * mm_, x - 4 * mm_, y + 1.5 * mm_)
            p.curveTo(x - 4 * mm_, y + 3.5 * mm_, x - 1.5 * mm_, y + 5 * mm_, x, y + 9 * mm_)
            c.drawPath(p, fill=1, stroke=0)
            tx = 28 * mm_
        elif mark == "circle":
            c.circle(x0 + 3 * mm_, h - 19.5 * mm_, 3.6 * mm_, fill=1, stroke=0)
            tx = 30 * mm_
        elif mark == "square":
            c.rect(x0, h - 23 * mm_, 7 * mm_, 7 * mm_, fill=1, stroke=0)
            tx = 31 * mm_
        elif mark == "leaf":
            p = c.beginPath()
            p.moveTo(x0, h - 23 * mm_)
            p.curveTo(x0, h - 15 * mm_, x0 + 6 * mm_, h - 15 * mm_, x0 + 7 * mm_, h - 15.5 * mm_)
            p.curveTo(x0 + 7 * mm_, h - 21 * mm_, x0 + 3 * mm_, h - 23 * mm_, x0, h - 23 * mm_)
            c.drawPath(p, fill=1, stroke=0)
            tx = 31 * mm_
        elif mark == "bar":
            c.rect(0, h - 8 * mm_, w, 8 * mm_, fill=1, stroke=0)
        c.setFillColor(col)
        c.setFont(FB, 13)
        c.drawString(tx, h - 19 * mm_, lh["name"])
        c.setFont(F, 8)
        c.setFillColor(grey)
        if lh.get("sub"):
            c.drawString(tx, h - 23.2 * mm_, lh["sub"])
        if lh.get("code"):
            c.drawRightString(w - 22 * mm_, h - 19 * mm_, lh["code"])
        c.setStrokeColor(col)
        c.setLineWidth(0.8)
        c.line(22 * mm_, h - 26 * mm_, w - 22 * mm_, h - 26 * mm_)
        if lh.get("footer"):
            c.setFont(F, 7.5)
            c.setFillColor(grey)
            c.drawString(22 * mm_, 12 * mm_, lh["footer"])
    return draw


def brief_pdf(sp, base=None):
    from reportlab.platypus import Paragraph, Spacer
    lh = sp["lh"]
    F, FB, S = _styles(sp.get("font", "cal"), lh.get("color", "#1D4E89"))
    st = [Paragraph(_markup(sp["title"], F, FB), S["t"])]
    if sp.get("subtitle"):
        st.append(Paragraph(sp["subtitle"], S["st"]))
    st += _story(sp["body"], S, F, FB, line_color=lh.get("line", "#9FB3C8"), head_bg=lh.get("head_bg", "#DCE6F1"),
                 first_bg=lh.get("first_bg", "#EEF3F8"))
    if sp.get("signoff"):
        st += [Spacer(1, 6 * D.mm), Paragraph(sp["signoff"], S["c"])]
    path = path_of(sp, ".pdf", base)
    D.build_pdf(path, st, title=sp.get("pdf_title", sp["title"]), author=sp.get("author", ""),
                creator=sp.get("creator", "Microsoft® Word para Microsoft 365"), on_page=_letterhead(lh, F, FB),
                margins=sp.get("margins", (22, 22, 32, 20)), page_numbers=sp.get("page_numbers", "Página {p} de {n}"))
    return path


# ------------------------------------------------------------------ Word briefs
def brief_docx(sp, base=None):
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor, Mm
    lh = sp.get("lh", {})
    col = RGBColor.from_string(lh.get("color", "#1D4E89").lstrip("#").upper())
    d = Document()
    sec = d.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin = sec.right_margin = Mm(22)
    sec.top_margin, sec.bottom_margin = Mm(25), Mm(20)
    nstyle = d.styles["Normal"]
    nstyle.font.name = sp.get("docx_font", "Calibri")
    nstyle.font.size = Pt(10.5)
    for lv in (1, 2):
        hs = d.styles[f"Heading {lv}"]
        hs.font.name = sp.get("docx_font", "Calibri")
        hs.font.color.rgb = col
        hs.font.size = Pt(16 if lv == 1 else 12)
    if lh:
        hp = sec.header.paragraphs[0]
        r = hp.add_run(lh["name"])
        r.bold = True
        r.font.size = Pt(11)
        r.font.color.rgb = col
        if lh.get("sub"):
            r2 = hp.add_run(f"  ·  {lh['sub']}")
            r2.font.size = Pt(8)
        if lh.get("code"):
            p2 = sec.header.add_paragraph()
            p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            r3 = p2.add_run(lh["code"])
            r3.font.size = Pt(7.5)
        if lh.get("footer"):
            fr = sec.footer.paragraphs[0].add_run(lh["footer"])
            fr.font.size = Pt(7.5)

    def add_runs(p, text):
        for part in re.split(r"(<b>.*?</b>|<i>.*?</i>)", text):
            if not part:
                continue
            if part.startswith("<b>"):
                p.add_run(part[3:-4]).bold = True
            elif part.startswith("<i>"):
                p.add_run(part[3:-4]).italic = True
            else:
                p.add_run(part.replace("<br/>", "\n"))

    def shade(cell, hexc):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), hexc.lstrip("#"))
        tcPr.append(shd)

    def table(rows, head=True, shade_first=False, widths=None):
        t = d.add_table(rows=0, cols=len(rows[0]))
        t.style = "Table Grid"
        for i, r in enumerate(rows):
            cells = t.add_row().cells
            for j, x in enumerate(r):
                p = cells[j].paragraphs[0]
                add_runs(p, "" if x is None else str(x))
                for run in p.runs:
                    run.font.size = Pt(9.5)
                    if (head and i == 0) or (shade_first and j == 0):
                        run.bold = True
                if head and i == 0:
                    shade(cells[j], lh.get("head_bg", "#DCE6F1"))
                elif shade_first and j == 0:
                    shade(cells[j], lh.get("first_bg", "#EEF3F8"))
                if widths:
                    cells[j].width = Mm(widths[j])
        d.add_paragraph()

    d.add_heading(sp["title"], level=1)
    if sp.get("subtitle"):
        p = d.add_paragraph()
        r = p.add_run(sp["subtitle"])
        r.font.color.rgb = RGBColor(0x5B, 0x6B, 0x7F)
    for blk in sp["body"]:
        k = blk[0]
        if k == "h":
            d.add_heading(blk[1], level=2)
        elif k in ("p", "note"):
            p = d.add_paragraph()
            add_runs(p, blk[1])
            if k == "note":
                for r in p.runs:
                    r.font.size = Pt(8.5)
        elif k in ("bl", "nl"):
            for t in blk[1]:
                add_runs(d.add_paragraph(style="List Bullet" if k == "bl" else "List Number"), t)
        elif k == "grid":
            o = blk[3] if len(blk) > 3 else {}
            table(blk[1], head=o.get("head", True), shade_first=o.get("shade_first", False), widths=blk[2])
        elif k == "kv":
            table([[a, b] for a, b in blk[1]], head=False, shade_first=True, widths=blk[2] if len(blk) > 2 else [45, 121])
        elif k == "sp":
            d.add_paragraph()
    if sp.get("signoff"):
        d.add_paragraph()
        add_runs(d.add_paragraph(), sp["signoff"])
    w = D._as_dt(sp["when"])
    cp = d.core_properties
    cp.title, cp.author, cp.last_modified_by = sp.get("pdf_title", sp["title"]), sp.get("author", ""), sp.get("author", "")
    cp.created, cp.modified, cp.revision = w - dt.timedelta(hours=sp.get("edit_hours", 3)), w, sp.get("revision", 4)
    path = path_of(sp, ".docx", base)
    D.ensure_dir(path)
    d.save(path)
    D._normalize_zip(path, w)
    return path


# ------------------------------------------------------------------ internal briefs (Google Docs export)
def brief_gdoc(sp, base=None):
    from reportlab.platypus import Paragraph, Spacer
    from .drive import _bs_letterhead
    from .propuestas import GREEN
    F, FB, S = _styles("sans", GREEN)
    st = [Paragraph(_markup(sp["title"], F, FB), S["t"])]
    if sp.get("subtitle"):
        st.append(Paragraph(sp["subtitle"], S["st"]))
    if sp.get("meta"):
        st += _story([("kv", sp["meta"], [42, 124])], S, F, FB, line_color="#C9D6CE", first_bg="#EEF3EF")
        st.append(Spacer(1, 2 * D.mm))
    st += _story(sp["body"], S, F, FB, line_color="#C9D6CE", head_bg="#DDEBE2", first_bg="#EEF3EF")
    path = path_of(sp, ".pdf", base)
    D.build_pdf(path, st, title=sp.get("pdf_title", sp["title"]), author=_who(sp.get("author", "")), creator="Google Docs",
                on_page=_bs_letterhead, margins=(20, 20, 16, 22))
    return path


# ------------------------------------------------------------------ trackers
def project_costs(pid):
    """Supplier invoices booked to the project (comprobantes_recibidos.csv), oldest first."""
    return sorted((r for r in REC if r.get("project") == pid), key=lambda r: (r["fecha"], r["id"]))


def project_billing(pid):
    """Invoices and credit notes issued for the project (emitidas)."""
    return sorted((i for i in INV if i["ref"] == pid), key=lambda i: (i["fecha"], i["id"]))


def seguimiento(sp, base=None):
    pid = sp.get("project")
    fill = sp.get("fill", "B45F06")
    rows = [[sp["title"]], [sp["subtitle"]], [],
            ["N°", "Hito", "Responsable", "Fecha plan", "Fecha real", "Atraso (días)", "Estado", "Comentarios"]]
    for i, h in enumerate(sp["hitos"], 1):
        hito, r, a, b, c = h[:5]
        est = h[5] if len(h) > 5 else ("Hecho" if b else "Pendiente")
        rows.append([i, hito, _who(r), a, b, (b - a).days if a and b else None, est, c])
    sheets = [{"name": "Cronograma", "rows": rows, "header_row": 3, "title_rows": [(0, rows[0][0], 13), (1, rows[1][0], 9)],
               "freeze": "C5", "wrap": {1, 7}, "formats": {3: "DD/MM/YYYY", 4: "DD/MM/YYYY", 5: "0"},
               "widths": {0: 5, 1: 44, 2: 18, 3: 12, 4: 12, 5: 12, 6: 10, 7: 70}, "fill": fill,
               "status": (6, {"Hecho": "D9EAD3", "En curso": "FFF2CC", "Pendiente": "FCE5CD", "Cancelado": "EFEFEF"}),
               "validation": (6, ["Pendiente", "En curso", "Hecho", "Cancelado"]),
               "notes": sp.get("notes", []), "note_author": _who(sp["owner"])}]
    e = sp.get("entregables")
    if e:
        er = [[e.get("name", "Entregables").upper()], [e.get("subtitle", "")], [], e["header"]] + [list(r) for r in e["rows"]]
        tot = []
        if e.get("total"):
            ncol = len(e["header"])
            trow = ["Total"] + [""] * (ncol - 1)
            for j in e.get("sum_cols", []):
                trow[j] = sum((r[j] or 0) for r in e["rows"] if isinstance(r[j], (int, float, Decimal)))
            er.append(trow)
            tot = [len(er) - 1]
        sheets.append({"name": e.get("name", "Entregables"), "rows": er, "header_row": 3,
                       "title_rows": [(0, er[0][0], 12), (1, er[1][0], 9)], "fill": fill, "formats": e.get("formats", {}),
                       "widths": e.get("widths", {}), "wrap": set(e.get("wrap", ())), "total_rows": tot,
                       "status": e.get("status"), "validation": e.get("validation")})
    co = sp.get("costos")
    if co and pid:
        co = co if isinstance(co, dict) else {}
        mf = "#,##0"
        cr = [["COSTOS Y MARGEN (interno)"], [], ["Proveedor", "Concepto", "Comprobante", "Fecha", "Neto $", "IVA $", "Total $", "Nota"]]
        tn = Decimal(0)
        p = PROY[pid]
        usd = p["currency"] != "ARS"
        for r in project_costs(pid):
            cr.append([SUP[r["proveedor"]]["name"], r["concepto"].split(" – ")[0],
                       f"{r['tipo']} {int(r['pv']):05d}-{int(r['numero']):08d}", dd(r["fecha"]), money(r["neto"]),
                       money(r["iva"]) or None, money(r["total"]), co.get("notas", {}).get(r["proveedor"], "")])
            tn += money(r["neto"])
        for x in co.get("extra", []):
            cr.append(list(x))
            tn += Decimal(x[4])
        cr.append(["Total costos de terceros", "", "", "", tn, None, None, ""])
        tot_rows = [len(cr) - 1]
        if co.get("facturado", True):
            cr.append([])
            billed = Decimal(0)
            for i in project_billing(pid):
                sign = -1 if i["id"].startswith("NC") else 1
                net = money(i["neto"])
                if usd:
                    fx = Decimal(i["tipo_cambio"])
                    cr.append([f"{i['id']} ({dd(i['fecha']).strftime('%d/%m/%Y')})", f"{i['moneda']} {D.num(net, 2)}", "", "",
                               (net * fx).quantize(Decimal("1")) * sign, None, None, f"TC {D.num(fx, 2)} del día de la factura"])
                    billed += (net * fx).quantize(Decimal("1")) * sign
                else:
                    cr.append([f"{i['id']} ({dd(i['fecha']).strftime('%d/%m/%Y')})", i.get("concepto", "")[:60], "", "",
                               net * sign, None, None, ""])
                    billed += net * sign
            cr.append(["Facturado neto", "", "", "", billed, None, None, ""])
            tot_rows.append(len(cr) - 1)
            if billed:
                cr.append(["Margen sobre terceros", "", "", "", billed - tn, None, None,
                           f"{(billed - tn) / billed * 100:.1f} %".replace(".", ",")])
                tot_rows.append(len(cr) - 1)
        sheets.append({"name": "Costos", "rows": cr, "header_row": 2, "title_rows": [(0, cr[0][0], 12)], "fill": fill,
                       "formats": {3: "DD/MM/YYYY", 4: mf, 5: mf, 6: mf}, "widths": {0: 44, 1: 34, 2: 22, 3: 12, 4: 14, 5: 12, 6: 14, 7: 40},
                       "total_rows": tot_rows})
    for t in sp.get("tabs", []):
        tr = [[t.get("title", t["name"].upper())], [], t["header"]] + [list(r) for r in t["rows"]]
        sheets.append({"name": t["name"], "rows": tr, "header_row": 2, "title_rows": [(0, tr[0][0], 12)], "fill": fill,
                       "formats": t.get("formats", {}), "widths": t.get("widths", {}), "wrap": set(t.get("wrap", ()))})
    path = path_of(sp, ".xlsx", base)
    gsheet(path, sheets, when=sp["when"], creator=_who(sp["owner"]))
    return path


# ------------------------------------------------------------------ signed delivery notes / acceptance certificates
def acta(sp, base=None):
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import Paragraph, Spacer, Table, TableStyle
    mm_ = D.mm
    s = ParagraphStyle("s", fontName="Helvetica", fontSize=9, leading=11.6)
    sb = ParagraphStyle("sb", parent=s, fontName="Helvetica-Bold")
    tt = ParagraphStyle("tt", parent=s, fontName="Helvetica-Bold", fontSize=13, leading=16, alignment=1)
    P_ = lambda t, st=s: Paragraph(t, st)  # noqa: E731

    def box(rows, widths, head=False):
        t = Table([[P_(c, sb if head and i == 0 else s) if isinstance(c, str) else c for c in r] for i, r in enumerate(rows)],
                  colWidths=[w * mm_ for w in widths])
        cmd = [("GRID", (0, 0), (-1, -1), 0.6, colors.black), ("VALIGN", (0, 0), (-1, -1), "TOP"),
               ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
        if head:
            cmd.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E6E6E6")))
        t.setStyle(TableStyle(cmd))
        return t

    iss = sp.get("issuer", "brote")
    if iss == "brote":
        iss = {"name": "BROTE SUR COMUNICACIÓN S.R.L.", "lines": ["Gorriti 4870, 2° piso · C1414BJL · CABA",
                                                                 "hola@brotesur.com.ar · brotesur.com.ar"], "cuit": CUIT}
    head = Table([[P_(f"<b><font size=12>{iss['name']}</font></b><br/>" + "<br/>".join(iss.get("lines", []))
                      + (f"<br/>CUIT {iss['cuit']}" if iss.get("cuit") else "")),
                   P_(f"<b>{sp.get('doc_label', 'ACTA')}</b><br/>N° {sp.get('numero', '—')}<br/>Fecha: "
                      f"{sp['fecha'].strftime('%d/%m/%Y')}<br/>{sp.get('lugar', 'Ciudad Autónoma de Buenos Aires')}")]],
                 colWidths=[110 * mm_, 60 * mm_])
    head.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, colors.black), ("LINEAFTER", (0, 0), (0, 0), 0.8, colors.black),
                              ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 4),
                              ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    st = [head, Spacer(1, 5 * mm_), P_(sp["title"], tt), Spacer(1, 4 * mm_), P_(sp["intro"]), Spacer(1, 3 * mm_)]
    if sp.get("partes"):
        st += [box([[a, b] for a, b in sp["partes"]], [34, 136]), Spacer(1, 3 * mm_)]
    st.append(box([["Cant.", "Descripción", "Formato / entrega"]] + [[str(a), b, c] for a, b, c in sp["items"]], [14, 110, 46],
                  head=True))
    st.append(Spacer(1, 3 * mm_))
    for o in sp.get("obs", []):
        st.append(P_(o))
    st.append(Spacer(1, 8 * mm_))
    cells = []
    for f in sp["firmas"]:
        col = f.get("color", "#1F2F8B")
        hand = ParagraphStyle("hand", parent=s, fontName="Helvetica-Oblique", fontSize=11, leading=13, textColor=colors.HexColor(col))
        c = [P_(f"<b>{f['rol']}</b>"), Spacer(1, 2 * mm_),
             D.Signature(f"{sp.get('seed', sp['file'])}-{f['nombre']}", w=44 * mm_, h_=13 * mm_, color=col),
             P_("Firma: ______________________________"),
             P_(f"Aclaración: <font name='Helvetica-Oblique' color='{col}' size='11'>{f['nombre']}</font>")]
        if f.get("dni"):
            c.append(P_(f"DNI: <font name='Helvetica-Oblique' color='{col}' size='11'>{f['dni']}</font>"))
        if f.get("fecha"):
            c.append(P_(f"Fecha: <font name='Helvetica-Oblique' color='{col}' size='11'>{f['fecha']}</font>"))
        if f.get("hand"):
            c += [Spacer(1, 2 * mm_), P_(f["hand"], hand)]
        if f.get("stamp"):
            c += [Spacer(1, 2 * mm_), D.Stamp(f["stamp"], seed=f"{sp.get('seed', sp['file'])}-st-{f['nombre']}", w=62 * mm_,
                                               h_=20 * mm_, color=f.get("stamp_color", "#7A1F2B"))]
        cells.append(c)
    t = Table([cells], colWidths=[170 / len(cells) * mm_] * len(cells))
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (0, 0), (-1, -1), 0.6, colors.black),
                           ("LINEAFTER", (0, 0), (-2, 0), 0.6, colors.black)]))
    st.append(t)
    path = path_of(sp, ".pdf", base)
    D.scan_story(path, st, seed=sp.get("seed", sp["file"]), when=sp["scan_when"], margins=(20, 20, 16, 16))
    return path


BUILD = {"brief_pdf": brief_pdf, "brief_docx": brief_docx, "brief_gdoc": brief_gdoc, "seguimiento": seguimiento, "acta": acta}


def all_docs():
    """Every project document spec: the approved samples (built by clientes.py) are not repeated here."""
    out = []
    for mod in ("cp_a", "cp_b"):
        try:
            m = __import__(f"{__package__}.{mod}", fromlist=["DOCS"])
        except ImportError:
            continue
        out += m.DOCS
    return out


def build(sp, base=None):
    return BUILD[sp["kind"]](sp, base)
