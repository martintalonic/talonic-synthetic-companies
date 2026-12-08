"""Payroll documents the accounting firm (Sarmiento & Galván) sends every month and administration files in Drive:
payslips in duplicate (LCT art. 140), the payroll summary workbook, the F.931 return with its employee list and the bank
receipt of the VEP that paid it. Every figure comes from fin.slip(), so payslips, F.931, bank and Colppy tie to the cent.

Drive snapshot: documents dated up to 30/11/2026 (the day the books were exported)."""
import datetime as dt
import os
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, FrameBreak, Spacer, Table, TableStyle, Paragraph,
                                KeepTogether)

from . import fin as F
from .base import D, CUIT, RAZON, DOM, R, MESES
from .contratos import letras
from .cx_base import RRHH
from .cx_soc import staff_cuil
from .cx_prov import EST

mm = D.mm
W, H = A4
SNAP = dt.date(2026, 11, 30)
SUEL = os.path.join(RRHH, "Sueldos")
SOFT = "LiquiSueldos 9 - Sarmiento & Galván"
ESTUDIO = "Sarmiento & Galván S.R.L. - Área laboral"
ACT = "Servicios de publicidad (731001)"
Q = F.q


def ars(x):
    return D.num(Decimal(x), 2)


def dd(d):
    return d.strftime("%d/%m/%Y")


def per(y, m):
    return f"{m:02d}/{y}"


def neto_letras(x):
    x = Decimal(x).quantize(Decimal("0.01"))
    c = int(round((x - int(x)) * 100))
    return f"Pesos {letras(int(x))} con {c:02d}/100"


def kind_label(y, m, kind):
    if kind == "sac":
        return f"S.A.C. {'1°' if m == 6 else '2°'} semestre {y}"
    return f"Mensual {MESES[m - 1]} {y}"


def sueldo_dir(y, m):
    return os.path.join(SUEL, str(y), f"{y}-{m:02d}")


def bank_account(pid):
    r = R("cta-sueldo", pid)
    n = f"{r.randint(10, 99)}{r.randint(1000000, 9999999)}"
    return f"Cta. sueldo N° 4-{n[:3]}-{n[3:]}/{r.randint(0, 9)}"


def legajo(pid):
    return F.LEGAJO[pid]


def cat_label(pid, short=False):
    c = F.CAT[pid]
    if c == "FC":
        return "Fuera de convenio"
    if c == "PAS":
        return "Pasante (Ley 26.427)"
    return c if short else f"{c} - CCT 130/75"


def modalidad(pid):
    return "Pasantía educativa" if F.CAT[pid] == "PAS" else "Tiempo indeterminado - jornada completa"


def antig(pid, d):
    h = F.HIRE[pid]
    months = (d.year - h.year) * 12 + d.month - h.month - (d.day < h.day)
    return f"{months // 12} a {months % 12} m"


# ------------------------------------------------------------------ numbering (one counter for the whole history)
def _all_liqs():
    out = [(2024, 12, "mensual", [F.slip(p, 2024, 12) for p in F.staff(2024, 12) if p != "bs15"])]
    return out + F.liquidations()


def receipt_numbers():
    """{(y, m, kind, pid): receipt number}. Receipts kept numbering from 2016; Dec-2024 starts at 1 742."""
    n, out = 1741, {}
    for y, m, kind, ss in _all_liqs():
        for s in sorted(ss, key=lambda s: legajo(s["pid"])):
            n += 1
            out[(y, m, kind, s["pid"])] = n
    return out


_NUM = {}


def rec_no(y, m, kind, pid):
    if not _NUM:
        _NUM.update(receipt_numbers())
    return _NUM[(y, m, kind, pid)]


def last_deposit(y, m, kind):
    """Last social-security deposit before the payment date (LCT art. 12 / Ley 17.250 art. 12)."""
    pd_ = F.pay_date(y, m, kind)
    py, pm = (y, m - 1) if m > 1 else (y - 1, 12)
    while F.f931_due(py, pm) > pd_:
        py, pm = (py, pm - 1) if pm > 1 else (py - 1, 12)
    return per(py, pm), F.f931_due(py, pm)


def liq_date(y, m, kind):
    """Day the firm closes the liquidation and emails the PDF (two business days before paying)."""
    d = F.pay_date(y, m, kind) - dt.timedelta(days=1)
    k = 0
    while True:
        if d.weekday() < 5 and d not in F.HOL_AR:
            k += 1
            if k == 2:
                return d
        d -= dt.timedelta(days=1)


# ------------------------------------------------------------------ payslip
_ST = {
    "n": ParagraphStyle("pn", fontName="Helvetica", fontSize=6.8, leading=8.2),
    "b": ParagraphStyle("pb", fontName="Helvetica-Bold", fontSize=6.8, leading=8.2),
    "r": ParagraphStyle("pr", fontName="Helvetica", fontSize=6.8, leading=8.2, alignment=TA_RIGHT),
    "rb": ParagraphStyle("prb", fontName="Helvetica-Bold", fontSize=6.8, leading=8.2, alignment=TA_RIGHT),
    "s": ParagraphStyle("ps", fontName="Helvetica", fontSize=5.8, leading=7),
    "sb": ParagraphStyle("psb", fontName="Helvetica-Bold", fontSize=5.8, leading=7),
    "c": ParagraphStyle("pc", fontName="Helvetica", fontSize=6.8, leading=8.2, alignment=TA_CENTER),
    "h": ParagraphStyle("ph", fontName="Helvetica-Bold", fontSize=10.5, leading=12),
    "hc": ParagraphStyle("phc", fontName="Helvetica-Bold", fontSize=8.5, leading=10, alignment=TA_CENTER),
}


def p(t, s="n"):
    return Paragraph(D.safe(t).replace("&", "&amp;").replace("<", "&lt;").replace("\n", "<br/>"), _ST[s])


def pm(t, s="n"):
    return Paragraph(D.safe(t), _ST[s])


def _box(rows, widths, styles=(), grid=True):
    t = Table(rows, colWidths=widths)
    cmd = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 2),
           ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.3)]
    if grid:
        cmd += [("BOX", (0, 0), (-1, -1), 0.7, colors.black), ("INNERGRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#777777"))]
    t.setStyle(TableStyle(cmd + list(styles)))
    return t


def slip_half(s, copy):
    """Flowables for one half page (ORIGINAL / DUPLICADO)."""
    pid, y, m, kind = s["pid"], s["y"], s["m"], s["kind"]
    pd_ = F.pay_date(y, m, kind)
    pas = F.CAT[pid] == "PAS"
    TW = W - 20 * mm
    head = _box([[pm(f"<b>{RAZON.upper()}</b><br/>CUIT {CUIT} · {DOM}<br/>Actividad: {ACT}", "n"),
                  pm(f"<b>{'RECIBO DE ASIGNACIÓN ESTÍMULO' if pas else 'RECIBO DE HABERES'}</b><br/>"
                     f"{'Ley 26.427' if pas else ('Ley 20.744 art. 140' if F.CAT[pid] == 'FC' else 'Ley 20.744 art. 140 · CCT 130/75')}"
                     f"<br/>{copy}", "c"),
                  pm(f"Recibo N° <b>{rec_no(y, m, kind, pid):06d}</b><br/>Liquidación: <b>{kind_label(y, m, kind)}</b><br/>"
                     f"Período: <b>{per(y, m)}</b>", "n")]],
                [TW * 0.47, TW * 0.25, TW * 0.28])
    emp = _box([[pm("<b>Legajo</b>", "s"), pm("<b>Apellido y nombre</b>", "s"), pm("<b>C.U.I.L.</b>", "s"),
                 pm("<b>Fecha de ingreso</b>", "s"), pm("<b>Antigüedad</b>", "s")],
                [p(str(legajo(pid))), p(F.name(pid).upper()), p(staff_cuil(pid)), p(dd(F.HIRE[pid])),
                 p(antig(pid, F.month_end(y, m)))],
                [pm("<b>Categoría</b>", "s"), pm("<b>Tarea / puesto</b>", "s"), pm("<b>Modalidad de contratación</b>", "s"),
                 pm("<b>Obra social</b>", "s"), pm("<b>Remuneración básica</b>", "s")],
                [p(cat_label(pid, True)), p(F.title(pid)), p(modalidad(pid)), p(F.OBRA_SOCIAL.split(" (")[0]),
                 p("$ " + ars(s["hab"][0][3] if kind == "mensual" else F.gross(pid, y, m)))]],
               [TW * 0.17, TW * 0.27, TW * 0.22, TW * 0.18, TW * 0.16],
               styles=[("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E6E6E6")),
                       ("BACKGROUND", (0, 2), (-1, 2), colors.HexColor("#E6E6E6"))])
    rows = [[pm("<b>Código</b>", "s"), pm("<b>Concepto</b>", "s"), pm("<b>Cantidad</b>", "s"),
             pm("<b>Haberes c/aportes</b>", "s"), pm("<b>Haberes s/aportes</b>", "s"), pm("<b>Deducciones</b>", "s")]]
    for code, conc, units, amt in s["hab"]:
        a = [p(ars(amt), "r"), p("", "r")]
        rows.append([p(code), p(conc), p(units)] + (a[::-1] if pas else a) + [p("", "r")])
    for code, conc, units, amt in s["ded"]:
        rows.append([p(code), p(conc), p(units), p("", "r"), p("", "r"), p(ars(amt), "r")])
    while len(rows) < 14:
        rows.append([pm("&nbsp;")] * 6)
    ded = s["rem"] - s["net"]
    tt = [p(ars(s["rem"]), "rb"), p("0,00", "rb")]
    rows.append([p(""), pm("<b>TOTALES</b>", "n"), p("")] + (tt[::-1] if pas else tt) + [p(ars(ded), "rb")])
    conc = _box(rows, [TW * 0.07, TW * 0.39, TW * 0.11, TW * 0.15, TW * 0.13, TW * 0.15],
                styles=[("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E6E6E6")),
                        ("LINEABOVE", (0, -1), (-1, -1), 0.7, colors.black),
                        ("INNERGRID", (0, 1), (-1, -2), 0, colors.white),
                        ("LINEBEFORE", (1, 0), (-1, -1), 0.3, colors.HexColor("#777777"))])
    acct = bank_account(pid)
    ld_per, ld_date = last_deposit(y, m, kind)
    net = _box([[pm(f"Lugar y fecha de pago: <b>C.A.B.A., {dd(pd_)}</b><br/>Forma de pago: acreditación en {acct} - "
                    f"{F.PAY_BANK}", "s"),
                 pm(f"<b>NETO A COBRAR</b>", "c"), pm(f"<b>$ {ars(s['net'])}</b>", "rb")],
                [pm(f"Son: {neto_letras(s['net'])}", "s"), "", ""]],
               [TW * 0.60, TW * 0.18, TW * 0.22],
               styles=[("SPAN", (0, 1), (-1, 1)), ("BACKGROUND", (1, 0), (2, 0), colors.HexColor("#EFEFEF"))])
    dep = pm(f"Último depósito de aportes y contribuciones: período {ld_per}, ingresado el {dd(ld_date)} en "
             f"{F.PAY_BANK} (F.931 - VEP)." + ("" if pas else
             " Los aportes con destino a la obra social se ingresan junto con el F.931."), "s")
    if copy == "DUPLICADO":
        legend = ("Recibí el importe neto de la presente liquidación en pago de " +
                  ("la asignación estímulo del período indicado" if pas else "mis haberes correspondientes al período indicado")
                  + " y copia firmada de este recibo, conforme a la legislación vigente.")
        who = "Firma del " + ("pasante" if pas else "empleado")
    else:
        legend = "El presente se emite en los términos del art. 140 de la Ley 20.744." if not pas else \
            "Asignación estímulo no remunerativa a los fines laborales (art. 15 Ley 26.427)."
        who = "Firma del empleador"
    sig = D.Signature("vp-r", w=32 * mm, h_=9 * mm, color="#1F2F6B") if copy == "ORIGINAL" else Spacer(32 * mm, 9 * mm)
    foot = Table([[pm(legend, "s"), sig], ["", pm(f"______________________________<br/>{who}" +
                                                  ("<br/>Valeria Ponce - Socia gerente" if copy == "ORIGINAL" else ""),
                                                  "c")]],
                 colWidths=[TW * 0.58, TW * 0.42])
    foot.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "BOTTOM"), ("ALIGN", (1, 0), (1, 0), "CENTER"),
                              ("LEFTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0),
                              ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    return [head, Spacer(1, 1.6 * mm), emp, Spacer(1, 1.6 * mm), conc, Spacer(1, 1.6 * mm), net, Spacer(1, 1.2 * mm), dep,
            Spacer(1, 1 * mm), foot]


def _two_up_doc(path, title, author, creator):
    D.ensure_dir(path)
    doc = BaseDocTemplate(path, pagesize=A4, leftMargin=10 * mm, rightMargin=10 * mm, topMargin=7 * mm, bottomMargin=9 * mm,
                          title=D.safe(title), author=D.safe(author), creator=D.safe(creator), producer=D.safe(creator),
                          invariant=1)
    hh = (H - 16 * mm) / 2
    fr = [Frame(10 * mm, 9 * mm + hh, W - 20 * mm, hh - 3 * mm, id="top", leftPadding=0, rightPadding=0, topPadding=0,
                bottomPadding=0),
          Frame(10 * mm, 9 * mm, W - 20 * mm, hh - 3 * mm, id="bot", leftPadding=0, rightPadding=0, topPadding=0,
                bottomPadding=0)]

    def on_page(c, d):
        c.saveState()
        c.setDash(2, 2)
        c.setLineWidth(0.3)
        c.setStrokeColor(colors.HexColor("#999999"))
        c.line(6 * mm, H / 2 + 1 * mm, W - 6 * mm, H / 2 + 1 * mm)
        c.setFont("Helvetica", 5.5)
        c.setFillColor(colors.HexColor("#9A9A9A"))
        c.drawString(10 * mm, 4.5 * mm, D.SYNTH_NOTE)
        c.drawRightString(W - 10 * mm, 4.5 * mm, D.safe(f"{SOFT} · hoja {d.page}"))
        c.restoreState()

    doc.addPageTemplates([PageTemplate(id="two", frames=fr, onPage=on_page)])
    return doc


def recibos_name(y, m, kind):
    if kind == "sac":
        base = f"Recibos_BROTE SUR_SAC{'1' if m == 6 else '2'}-{y}.pdf"
        alt = f"recibos aguinaldo {'junio' if m == 6 else 'diciembre'} {y}.pdf"
    else:
        base = f"Recibos_BROTE SUR_{m:02d}-{y}.pdf"
        alt = f"recibos {MESES[m - 1]} {str(y)[2:]}.pdf"
    return alt if R("recname", y, m, kind).random() < 0.22 else base


def build_recibos(y, m, kind, ss, folder=None):
    path = os.path.join(folder or sueldo_dir(y, m), recibos_name(y, m, kind))
    doc = _two_up_doc(path, f"Recibos {kind_label(y, m, kind)} - {RAZON}", ESTUDIO, SOFT)
    story = []
    for i, s in enumerate(sorted(ss, key=lambda s: legajo(s["pid"]))):
        story += slip_half(s, "ORIGINAL") + [FrameBreak()] + slip_half(s, "DUPLICADO")
        if i < len(ss) - 1:
            story.append(FrameBreak())
    doc.build(story)
    return path


# ------------------------------------------------------------------ summary workbook
def resumen_rows(ss):
    hdr = ["Legajo", "Apellido y nombre", "CUIL", "Categoría", "Ingreso", "Sueldo básico", "Antigüedad", "Presentismo",
           "Adic. a cuenta fut. aumentos", "S.A.C.", "Asignación estímulo", "Total remunerativo", "Jubilación 11%",
           "Ley 19.032 3%", "Obra social 3%", "FAECYS 0,5%", "Cuota sindical 2%", "Ganancias 4ta.", "Total descuentos",
           "Neto a cobrar", "Contribuciones patronales", "Costo total"]
    out = [hdr]
    for s in sorted(ss, key=lambda s: legajo(s["pid"])):
        h = {c: a for c, _, _, a in s["hab"]}
        d_ = {c: a for c, _, _, a in s["ded"]}
        z = Decimal("0.00")
        out.append([legajo(s["pid"]), F.name(s["pid"]), staff_cuil(s["pid"]), cat_label(s["pid"]), F.HIRE[s["pid"]],
                    h.get("0001", z), h.get("0020", z), h.get("0030", z), h.get("0050", z), h.get("0400", z), h.get("0010", z),
                    s["rem"], d_.get("0501", z), d_.get("0502", z), d_.get("0503", z), d_.get("0510", z), d_.get("0511", z),
                    d_.get("0590", z), s["rem"] - s["net"], s["net"], s["contrib"], s["rem"] + s["contrib"]])
    tot = ["", "TOTALES", "", "", ""] + [sum(r[i] for r in out[1:]) for i in range(5, len(hdr))]
    out.append(tot)
    return out


def f931_split(ss):
    """Employer contributions and employee withholdings by F.931 concept."""
    emp = [s for s in ss if s["cat"] != "PAS"]
    pas = [s for s in ss if s["cat"] == "PAS"]
    re = sum((s["rem"] for s in emp), Decimal(0))
    rp = sum((s["rem"] for s in pas), Decimal(0))
    contrib_total = sum(s["contrib"] for s in ss)
    os_c = Q(re * Decimal("0.06")) + Q(rp * Decimal("0.06"))
    lrt = Q(re * Decimal("0.018")) + Q(rp * Decimal("0.025"))
    scvo = Q(re * Decimal("0.002"))
    ss_c = contrib_total - os_c - lrt - scvo
    ap_os = sum(d[3] for s in emp for d in s["ded"] if d[0] == "0503")
    ap_ss = sum(s["ss"] for s in ss) - ap_os
    rows = [("351", "Contribuciones de Seguridad Social", ss_c), ("301", "Aportes de Seguridad Social", ap_ss),
            ("352", "Contribuciones de Obra Social", os_c), ("302", "Aportes de Obra Social", ap_os),
            ("312", "L.R.T. - Aseguradora de Riesgos del Trabajo", lrt), ("028", "Seguro Colectivo de Vida Obligatorio", scvo)]
    total = sum(r[2] for r in rows)
    assert total == sum(s["ss"] + s["contrib"] for s in ss)
    return rows, total


def build_resumen(y, m, kind, ss, folder=None):
    name = (f"Resumen liquidacion SAC{'1' if m == 6 else '2'}-{y}.xlsx" if kind == "sac"
            else f"Resumen liquidacion {m:02d}-{y}.xlsx")
    path = os.path.join(folder or sueldo_dir(y, m), name)
    rows = [[f"{RAZON} - CUIT {CUIT}"], [f"Liquidación: {kind_label(y, m, kind)} - fecha de pago {dd(F.pay_date(y, m, kind))}"],
            [f"Preparado por {ESTUDIO} el {dd(liq_date(y, m, kind))}"], []] + resumen_rows(ss)
    fm = {i: "#,##0.00" for i in range(5, 22)}
    fm[0] = "0"
    sheets = [dict(name="Liquidación", rows=rows, bold_rows=[0, 4, len(rows) - 1], freeze="C6", formats=fm,
                   widths={"B": 22, "C": 15, "D": 26})]
    tot = rows[-1]
    union = sum(s["union"] for s in ss)
    gan = sum(s["ganancias"] for s in ss)
    sind = [["Concepto", "Importe", "Vencimiento", "Observaciones"]]
    if True:
        y2, m2 = F.add_months(y, m, 1)
        sind += [["Aporte FAECYS 0,5% + cuota sindical 2% (afiliados)", union, F.bd(dt.date(y2, m2, 15)),
                  "Boleta de depósito sindical, período " + per(y, m)],
                 ["Retenciones Impuesto a las Ganancias 4ta. categoría (SICORE)", gan, F.bd(dt.date(y2, m2, 20)),
                  "Se ingresan con la DDJJ SICORE del mes"],
                 ["Neto a transferir a cuentas sueldo", tot[19], F.pay_date(y, m, kind), F.PAY_BANK]]
    sheets.append(dict(name="Otros pagos", rows=sind, formats={1: "#,##0.00"}, widths={"A": 58, "D": 44}))
    D.xlsx(path, sheets, creator="Pablo Iturbe", when=liq_date(y, m, kind))
    return path


# ------------------------------------------------------------------ F.931
def f931_present(y, m):
    """The firm files on the business day before the due date and emails the VEP."""
    d = F.f931_due(y, m) - dt.timedelta(days=1)
    while d.weekday() >= 5 or d in F.HOL_AR:
        d -= dt.timedelta(days=1)
    return d


def ver_code(*k):
    return D.h("f931", *k, n=12).upper()


def month_slips(y, m):
    if (y, m) == (2024, 12):
        return [s for _, _, _, ss in _all_liqs()[:1] for s in ss]
    return [s for yy, mm_, _, ss in F.liquidations() if (yy, mm_) == (y, m) for s in ss]


def by_employee(ss):
    acc = {}
    for s in ss:
        a = acc.setdefault(s["pid"], dict(rem=Decimal(0), sac=Decimal(0), ss=Decimal(0), contrib=Decimal(0)))
        a["rem"] += s["rem"]
        a["ss"] += s["ss"]
        a["contrib"] += s["contrib"]
        if s["kind"] == "sac":
            a["sac"] += s["rem"]
    return acc


def build_f931(y, m, folder=None):
    ss = month_slips(y, m)
    rows, total = f931_split(ss)
    pres = f931_present(y, m)
    name = f"F931 {m:02d}-{y}.pdf" if R("f931n", y, m).random() < 0.7 else f"931 {MESES[m - 1][:3]} {y}.pdf"
    path = os.path.join(folder or sueldo_dir(y, m), name)
    S = D.styles(8)
    emp = by_employee(ss)
    vc = ver_code(y, m)
    st = [D.P("ACUSE DE RECIBO DE DECLARACIÓN JURADA", "h2", S),
          D.P("Formulario 931 - Declaración jurada de aportes y contribuciones al Sistema Único de la Seguridad Social",
              "b", S), Spacer(1, 3 * mm),
          D.kv_table([("CUIT del empleador", CUIT), ("Razón social", RAZON.upper()), ("Período", per(y, m)),
                      ("Secuencia", "0 - Original"), ("Versión del aplicativo", "Declaración en línea v47"),
                      ("Fecha y hora de presentación", f"{dd(pres)} {9 + R('h931', y, m).randint(0, 8):02d}:"
                                                       f"{R('m931', y, m).randint(0, 59):02d}"),
                      ("Número de transacción", f"{R('tx931', y, m).randint(10 ** 9, 10 ** 10 - 1)}"),
                      ("Código de verificación", f"{vc[:4]}-{vc[4:8]}-{vc[8:]}"),
                      ("Cantidad de empleados declarados", str(len(emp))),
                      ("Actividad / zona", f"{ACT} - Ciudad Autónoma de Buenos Aires"),
                      ("Presentado por", f"Sarmiento & Galván S.R.L. (CUIT {EST['cuit']}) por delegación de servicio")],
                     [62 * mm, 112 * mm], S=S, grid=True),
          Spacer(1, 4 * mm), D.P("Montos que se ingresan", "h3", S)]
    rem = sum(e["rem"] for e in emp.values())
    sac = sum(e["sac"] for e in emp.values())
    t = [["Código", "Concepto", "Importe"],
         ["-", "Suma de remuneraciones (Rem. 1)" + (" - incluye S.A.C." if sac else ""), ars(rem)]]
    t += [[c, n, ars(v)] for c, n, v in rows]
    t.append(["", "TOTAL A INGRESAR", ars(total)])
    st.append(D.table(t, [18 * mm, 120 * mm, 36 * mm], right=(2,), S=S, bold_rows=(-1,)))
    st += [Spacer(1, 3 * mm),
           D.P(f"Vencimiento: {dd(F.f931_due(y, m))}. Forma de pago: Volante Electrónico de Pago (VEP) generado a "
               "nombre del contribuyente.", "s", S),
           Spacer(1, 5 * mm), D.P("Nómina de trabajadores declarados", "h3", S)]
    t2 = [["CUIL", "Apellido y nombre", "Modalidad", "Rem. total", "S.A.C.", "Aportes", "Contribuciones"]]
    for pid in sorted(emp, key=legajo):
        e = emp[pid]
        t2.append([staff_cuil(pid).replace("-", ""), F.name(pid).upper(),
                   "027 - Pasantía" if F.CAT[pid] == "PAS" else "008 - T. completo indet.",
                   ars(e["rem"]), ars(e["sac"]) if e["sac"] else "", ars(e["ss"]), ars(e["contrib"])])
    t2.append(["", "TOTALES", "", ars(rem), ars(sac) if sac else "", ars(sum(e["ss"] for e in emp.values())),
               ars(sum(e["contrib"] for e in emp.values()))])
    st.append(D.table(t2, [22 * mm, 44 * mm, 30 * mm, 22 * mm, 18 * mm, 19 * mm, 21 * mm], right=(3, 4, 5, 6), S=S,
                      font_size=7, bold_rows=(-1,), zebra=True))
    st += [Spacer(1, 5 * mm), D.P("La presente constituye constancia de presentación de la declaración jurada. Los datos "
                                  "declarados son de exclusiva responsabilidad del empleador.", "xs", S)]
    D.build_pdf(path, st, title=f"F931 {per(y, m)} - {CUIT}", author="Declaración en línea", creator="Declaración en línea",
                page_numbers="Hoja {p}")
    return path, total, pres


# ------------------------------------------------------------------ VEP + bank receipt
def vep_number(*k):
    return str(R("vep", *k).randint(10 ** 10, 10 ** 11 - 1))


def op_number(*k):
    return str(R("op", *k).randint(10 ** 8, 10 ** 9 - 1))


def vep_receipt(path, *, concept, periodo, codes, total, generated, paid, key, impuesto, form, author="Carolina Méndez",
                organismo="ARCA - Agencia de Recaudación y Control Aduanero", generado_por=None, doc_label="N° de VEP",
                title="Datos del Volante Electrónico de Pago", op_title="Pago de VEP - Operación realizada con éxito"):
    """Home-banking receipt of a paid VEP (Banco del Plata Austral, fictional)."""
    S = D.styles(8.5)
    from .base import CBU

    def head(c, doc):
        c.saveState()
        c.setFillColor(colors.HexColor("#0E4D45"))
        c.rect(0, H - 22 * mm, W, 22 * mm, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 15)
        c.drawString(18 * mm, H - 13 * mm, "Banco del Plata Austral")
        c.setFont("Helvetica", 8.5)
        c.drawString(18 * mm, H - 18 * mm, "Plata Austral Empresas · Banca por internet")
        c.drawRightString(W - 18 * mm, H - 13 * mm, D.safe("Comprobante de pago"))
        c.restoreState()

    vep = vep_number(key)
    st = [Spacer(1, 6 * mm), D.P(op_title, "h2", S), Spacer(1, 2 * mm),
          D.kv_table([("Fecha y hora", f"{dd(paid)} {10 + R('hv', key).randint(0, 6):02d}:{R('mv', key).randint(0, 59):02d}:"
                                        f"{R('sv', key).randint(0, 59):02d}"),
                      ("N° de operación", op_number(key)), ("Usuario", "CMENDEZ01 - Carolina Méndez"),
                      ("Cuenta debitada", f"Cuenta corriente en pesos N° {CBU[3:7]}-{CBU[8:15]}/{CBU[15]} - CBU {CBU[:8]}******{CBU[-4:]}"),
                      ("Titular", RAZON.upper())], [52 * mm, 122 * mm], S=S, grid=True),
          Spacer(1, 4 * mm), D.P(title, "h3", S),
          D.kv_table([(doc_label, vep), ("Organismo recaudador", organismo),
                      ("CUIT contribuyente", CUIT.replace("-", "")), ("Contribuyente", RAZON.upper()),
                      ("Formulario", form), ("Impuesto / concepto", impuesto), ("Período fiscal", periodo),
                      ("Generado por", generado_por or f"{EST['cuit'].replace('-', '')} - SARMIENTO & GALVAN S.R.L. el "
                                                        f"{dd(generated)}"),
                      ("Fecha de expiración", dd(F.month_end(paid.year, paid.month)))],
                     [52 * mm, 122 * mm], S=S, grid=True),
          Spacer(1, 4 * mm)]
    t = [["Impuesto", "Concepto", "Subconcepto", "Importe"]]
    t += [[a, b, c_, ars(v)] for a, b, c_, v in codes]
    t.append(["", "", "TOTAL PAGADO", ars(total)])
    st.append(D.table(t, [22 * mm, 64 * mm, 56 * mm, 32 * mm], right=(3,), S=S, bold_rows=(-1,)))
    st += [Spacer(1, 5 * mm),
           D.P(f"Son: {neto_letras(total)}.", "n", S), Spacer(1, 4 * mm),
           D.P("El presente comprobante acredita el débito en cuenta. La cancelación de la obligación queda sujeta a la "
               "imputación del organismo recaudador. Conserve este comprobante.", "xs", S)]
    D.build_pdf(path, st, title=f"Comprobante {doc_label.replace('N° de ', '')} {vep}", author=author, creator="Plata Austral Empresas",
                on_page=head, margins=(18, 18, 28, 20))
    return path, vep


def build_vep_931(y, m, total, pres, folder=None):
    ss = month_slips(y, m)
    rows, _ = f931_split(ss)
    paid = F.f931_due(y, m)
    name = (f"VEP 931 {m:02d}-{y} pagado.pdf" if R("vepn", y, m).random() < 0.6
            else f"comprobante pago 931 {MESES[m - 1]}.pdf")
    path = os.path.join(folder or sueldo_dir(y, m), name)
    codes = [(c, n, "019 - Obligación mensual", v) for c, n, v in rows if v]
    return vep_receipt(path, concept="F.931", periodo=per(y, m), codes=codes, total=total, generated=pres, paid=paid,
                       key=("931", y, m), impuesto="Seguridad social - empleadores", form="931")


# ------------------------------------------------------------------ run
def periods():
    """[(y, m)] whose F.931 belongs in the snapshot, Dec-2024 included (paid in January 2025)."""
    out = [(2024, 12)]
    out += [(y, m) for y, m in F.months(2025, 1, 2026, 11)]
    return out


def run(only=None):
    """only: optional set of (y, m) to build (samples). Returns rows for verdad/sueldos.csv and docs."""
    rows, docs = [], []
    for y, m, kind, ss in _all_liqs():
        if only and (y, m) not in only:
            continue
        if F.pay_date(y, m, kind) > SNAP:
            continue
        docs.append(build_recibos(y, m, kind, ss))
        docs.append(build_resumen(y, m, kind, ss))
        for s in ss:
            rows.append(dict(liquidacion=kind_label(y, m, kind), periodo=per(y, m), tipo=kind, legajo=legajo(s["pid"]),
                             empleado=F.name(s["pid"]), cuil=staff_cuil(s["pid"]), categoria=cat_label(s["pid"]),
                             recibo=f"{rec_no(y, m, kind, s['pid']):06d}", remunerativo=s["rem"], aportes=s["ss"],
                             sindicato=s["union"], ganancias=s["ganancias"], neto=s["net"], contribuciones=s["contrib"],
                             fecha_pago=F.pay_date(y, m, kind).isoformat()))
    f931 = []
    for y, m in periods():
        if only and (y, m) not in only:
            continue
        if F.f931_due(y, m) > SNAP:
            continue
        path, total, pres = build_f931(y, m)
        vp, vep = build_vep_931(y, m, total, pres)
        docs += [path, vp]
        f931.append(dict(periodo=per(y, m), presentacion=pres.isoformat(), vencimiento=F.f931_due(y, m).isoformat(),
                         total=total, vep=vep, empleados=len(by_employee(month_slips(y, m)))))
    return rows, f931, docs
