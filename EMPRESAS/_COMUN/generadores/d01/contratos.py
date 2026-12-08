"""Signed agreements in Google Drive / Contratos, written at real-world length.

Ten retainer contracts (27 clauses + Anexos I-III, ~9-11 pages each, scanned with per-page initials),
the office lease, the Northfield MSA with SOW No. 1 (e-signed, not scanned), the Kunan NDA and Ombú's
termination letter with Brote Sur's 'RECIBIDO' stamp.
"""
import datetime as dt
import os
from decimal import Decimal, ROUND_HALF_UP
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import Spacer, PageBreak, KeepTogether, Table, TableStyle, CondPageBreak

from .base import (D, DRIVE, CLI, ABON, CONT, PROY, CLI_DOM, CUIT, RAZON, PEOPLE, R, dd, money, MESES, fecha_larga,
                   TEL, WEB, CBU, BANCO, CVU, ALIAS_MP, ADMIN, PAGOS_CLI)

mm = D.mm
BASE = os.path.join(DRIVE, "Contratos")

# ------------------------------------------------------------------ text helpers
ORD = ["PRIMERA", "SEGUNDA", "TERCERA", "CUARTA", "QUINTA", "SEXTA", "SÉPTIMA", "OCTAVA", "NOVENA", "DÉCIMA",
       "DÉCIMO PRIMERA", "DÉCIMO SEGUNDA", "DÉCIMO TERCERA", "DÉCIMO CUARTA", "DÉCIMO QUINTA", "DÉCIMO SEXTA",
       "DÉCIMO SÉPTIMA", "DÉCIMO OCTAVA", "DÉCIMO NOVENA", "VIGÉSIMA", "VIGÉSIMO PRIMERA", "VIGÉSIMO SEGUNDA",
       "VIGÉSIMO TERCERA", "VIGÉSIMO CUARTA", "VIGÉSIMO QUINTA", "VIGÉSIMO SEXTA", "VIGÉSIMO SÉPTIMA",
       "VIGÉSIMO OCTAVA", "VIGÉSIMO NOVENA", "TRIGÉSIMA"]

_U = ["", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce", "trece",
      "catorce", "quince", "dieciséis", "diecisiete", "dieciocho", "diecinueve", "veinte", "veintiuno", "veintidós",
      "veintitrés", "veinticuatro", "veinticinco", "veintiséis", "veintisiete", "veintiocho", "veintinueve"]
_T = ["", "", "", "treinta", "cuarenta", "cincuenta", "sesenta", "setenta", "ochenta", "noventa"]
_C = ["", "ciento", "doscientos", "trescientos", "cuatrocientos", "quinientos", "seiscientos", "setecientos",
      "ochocientos", "novecientos"]


def _tres(n, apoc=False):
    if n == 0:
        return ""
    if n == 100:
        return "cien"
    c, r = divmod(n, 100)
    out = [_C[c]] if c else []
    if r:
        if r < 30:
            w = _U[r]
        else:
            t, u = divmod(r, 10)
            w = _T[t] + (" y " + _U[u] if u else "")
        if apoc:
            w = w[:-3] + "ún" if w.endswith("veintiuno") else (w[:-1] if w.endswith("uno") else w)
        out.append(w)
    return " ".join(out)


def letras(n):
    """Integer to Spanish words (as used in contracts), e.g. 9600000 -> 'nueve millones seiscientos mil'."""
    n = int(n)
    if n == 0:
        return "cero"
    mill, rest = divmod(n, 1000000)
    miles, unid = divmod(rest, 1000)
    parts = []
    if mill:
        parts.append("un millón" if mill == 1 else _tres(mill, True) + " millones")
    if miles:
        parts.append("mil" if miles == 1 else _tres(miles, True) + " mil")
    if unid:
        parts.append(_tres(unid))
    return " ".join(parts)


def pesos(x):
    x = Decimal(x)
    return f"PESOS {letras(int(x)).upper()} ($ {D.num(x, 0)})"


def dni(name):
    r = R("dni", name)
    n = r.randint(17_200_000, 33_900_000)
    return f"{n:,}".replace(",", ".")


def phone(seed, mobile=True, area="11"):
    r = R("tel", seed)
    if mobile:
        return f"+54 9 {area} {r.randint(3000, 6999)}-{r.randint(1000, 9999)}"
    return f"+54 {area} {r.randint(4000, 4999)}-{r.randint(1000, 9999)}"


def esc(s):
    return escape(D.safe(s))


def ym_add(y, m, k):
    t = y * 12 + (m - 1) + k
    return t // 12, t % 12 + 1


def mes_corto(y, m):
    return f"{MESES[m - 1]} {y}"


# ------------------------------------------------------------------ styles
def _styles():
    S = D.styles(10, "Times")
    S["j"] = ParagraphStyle("cj", parent=S["j"], fontSize=10, leading=13.6, spaceAfter=4.2, alignment=TA_JUSTIFY)
    S["li"] = ParagraphStyle("cli", parent=S["j"], leftIndent=9 * mm, firstLineIndent=-5 * mm, spaceAfter=2.4)
    S["cl"] = ParagraphStyle("ccl", parent=S["j"], fontName="Times-Bold", spaceBefore=5, spaceAfter=3, keepWithNext=1)
    S["tit"] = ParagraphStyle("ctit", parent=S["j"], fontName="Times-Bold", fontSize=12.5, leading=16, alignment=TA_CENTER,
                              spaceAfter=2)
    S["sub"] = ParagraphStyle("csub", parent=S["j"], alignment=TA_CENTER, spaceAfter=10)
    S["ah"] = ParagraphStyle("cah", parent=S["j"], fontName="Times-Bold", fontSize=11, alignment=TA_CENTER, spaceAfter=8,
                             leading=14)
    S["t"] = ParagraphStyle("ct", parent=S["n"], fontSize=8.8, leading=10.8)
    S["tb"] = ParagraphStyle("ctb", parent=S["t"], fontName="Times-Bold")
    return S


S = _styles()


def curly(t):
    """Straight double quotes to typographic ones (alternating open/close)."""
    out, op = [], True
    for ch in t:
        if ch == '"':
            out.append("\u201c" if op else "\u201d")
            op = not op
        else:
            out.append(ch)
    return "".join(out)


def J(text, style="j"):
    """Paragraph with <b>/<i> markup allowed; caller escapes dynamic parts with esc()."""
    return D.P(curly(text), style, S, markup=True)


def clause(story, k, title, paras):
    story.append(CondPageBreak(28 * mm))
    story.append(J(f"{ORD[k - 1]}. {esc(title.upper())}.", "cl"))
    sub = 0
    for p in paras:
        if isinstance(p, tuple):              # ("li", text) indented list item
            story.append(J(p[1], "li"))
        else:
            sub += 1
            story.append(J(f"{k}.{sub}. {p}"))


def grid(rows, widths, header=True, bold_first_col=False, font=8.8):
    st_n = ParagraphStyle("gn", parent=S["t"], fontSize=font, leading=font * 1.23)
    st_b = ParagraphStyle("gb", parent=st_n, fontName="Times-Bold")
    data = []
    for i, r in enumerate(rows):
        line = []
        for j, c in enumerate(r):
            if hasattr(c, "wrap"):
                line.append(c)
            else:
                b = (header and i == 0) or (bold_first_col and j == 0)
                line.append(D.P(str(c), st_b if b else st_n, markup=True))
        data.append(line)
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    sty = [("GRID", (0, 0), (-1, -1), 0.5, colors.black), ("VALIGN", (0, 0), (-1, -1), "TOP"),
           ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
           ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]
    if header:
        sty.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E6E6E6")))
    t.setStyle(TableStyle(sty))
    return t


# ------------------------------------------------------------------ parties
BS_REG = ("inscripta en la Inspección General de Justicia el 12 de mayo de 2016 bajo el N° 4.218 del Libro 148 de "
          "Sociedades de Responsabilidad Limitada")
VALERIA_DNI = "25.873.441"

CLI_REG = {
    "R1": "inscripta en el Registro Público de la Provincia de Córdoba bajo la Matrícula N° 4.512-A, Año 1998",
    "R2": "inscripta en el Registro Público de Sociedades Anónimas de la Provincia de Mendoza bajo el Legajo N° 8.391",
    "R3": "inscripta en la Dirección Provincial de Personas Jurídicas de la Provincia de Buenos Aires bajo la Matrícula N° 112.457",
    "R4": "inscripta en la Dirección Provincial de Personas Jurídicas de la Provincia de Buenos Aires bajo la Matrícula N° 61.208",
    "R5": "inscripta en la Inspección General de Justicia bajo el N° 7.744 del Libro 141 de Sociedades de Responsabilidad Limitada",
    "R6": "inscripta en la Dirección Provincial de Personas Jurídicas de la Provincia de Buenos Aires bajo el Legajo N° 198.330",
    "R7": "inscripta en el Registro Público de Comercio de la Provincia de Río Negro, Circunscripción San Carlos de "
          "Bariloche, bajo el N° 2.947, Tomo XIX",
    "R8": "con personería jurídica otorgada por Resolución de la Inspección General de Justicia N° 1.137/2011",
}

# who signs for the client, and on what authority
SIGNER = {
    "R1": ("Ricardo Alessandri", "Director Comercial y apoderado",
           "conforme poder general de administración otorgado por escritura N° 212 de fecha 14 de marzo de 2022, pasada "
           "ante el Escribano Martín Ruiz Moreno, titular del Registro Notarial N° 618 de la ciudad de Córdoba"),
    "R2": ("Mariana Cabrera Lucero", "Gerente General",
           "con facultades suficientes conforme surge del Acta de Directorio N° 214 de fecha 9 de enero de 2025"),
    "R3": ("Esteban Ribera", "Presidente del Directorio",
           "con facultades suficientes conforme surge del estatuto social y del Acta de Asamblea de designación de autoridades "
           "de fecha 28 de abril de 2023"),
    "R4": ("Héctor Gaitán", "Gerente Comercial y apoderado",
           "conforme poder especial otorgado por escritura N° 87 de fecha 3 de febrero de 2021, pasada ante la Escribana "
           "Silvia Quintana, adscripta al Registro Notarial N° 4 de Avellaneda"),
    "R5": ("Martina Quiroga", "Socia gerente", "con facultades suficientes conforme surge del contrato social"),
    "R6": ("Andrés Villar", "Socio gerente y Director", "con facultades suficientes conforme surge del contrato social"),
    "R7": ("Nahuel Echeverry", "Socio gerente", "con facultades suficientes conforme surge del contrato social"),
    "R8": ("Carlos Mainetti", "Presidente del Consejo de Administración",
           "con facultades suficientes conforme surge del estatuto de la Fundación y del acta de designación de autoridades "
           "de fecha 6 de mayo de 2024"),
}

ACTIVIDAD = {
    "R1": "la elaboración y comercialización de productos lácteos (leches, yogures, quesos y bebibles lácteos), con "
          "distribución en todo el territorio nacional",
    "R2": "la elaboración, fraccionamiento y comercialización de vinos finos, con distribución nacional y exportación, y a "
          "la explotación de un centro de visitas enoturístico en Perdriel, Luján de Cuyo",
    "R3": "el desarrollo, la construcción y la comercialización de emprendimientos inmobiliarios residenciales en la zona "
          "norte del Gran Buenos Aires",
    "R4": "la comercialización mayorista y minorista de herramientas, insumos y artículos de ferretería industrial",
    "R5": "el diseño y la comercialización de indumentaria y accesorios a través de su tienda en línea y de un local a la "
          "calle en el barrio de Palermo",
    "R6": "la prestación de servicios de odontología general y especializada en su sede de Florida, partido de Vicente López",
    "R7": "la elaboración de cerveza artesanal y a la explotación de un bar de fábrica en la ciudad de San Carlos de Bariloche",
    "R8": "la promoción, sin fines de lucro, de proyectos de educación ambiental y de huertas comunitarias en barrios "
          "populares",
}

# Anexo I parameters per contract
SCOPE = {
    "CT-R1-2025": dict(redes=["Instagram", "TikTok", "Facebook"], piezas=20, reels=6, hist=10, soporte=20,
                       reporte="mensual", reunion="semanal (martes, 10 h, por videollamada)", handle="@lacteosdelplata"),
    "CT-R2-2025": dict(redes=["Instagram", "Facebook"], piezas=16, reels=4, hist=8, reporte="mensual",
                       reunion="quincenal (por videollamada)", handle="@bodegacuestaalta"),
    "CT-R2-2026": dict(redes=["Instagram", "Facebook"], piezas=16, reels=5, hist=8, reporte="mensual",
                       reunion="quincenal (por videollamada)", handle="@bodegacuestaalta"),
    "CT-R3-2024": dict(redes=["Instagram", "Facebook", "LinkedIn"], piezas=24, reels=0, hist=6, reporte="mensual",
                       reunion="semanal (jueves, 9.30 h, por videollamada)", handle="@gruporibera", lanzamientos=True),
    "CT-R4-2022": dict(redes=["LinkedIn", "Instagram", "Facebook"], piezas=12, reels=0, hist=3, reporte="breve",
                       reunion="mensual (presencial o por videollamada)", handle="@ferreteriaombu", newsletter=True),
    "CT-R5-2023": dict(redes=["Instagram", "TikTok"], piezas=16, reels=4, hist=12, reporte="breve",
                       reunion="quincenal (por videollamada)", handle="@tiendamaleva", ecommerce=True),
    "CT-R6-2023": dict(redes=["Instagram", "Facebook"], piezas=10, reels=0, hist=4, reporte="trimestral",
                       reunion="mensual (por videollamada)", handle="@sonrisanorte", salud=True),
    "CT-R7-2025": dict(redes=["Instagram", "TikTok"], piezas=12, reels=3, hist=6, reporte="breve",
                       reunion="quincenal (por videollamada)", handle="@cervecerialupular", alcohol=True),
    "CT-R8-2025": dict(redes=["Instagram", "Facebook", "LinkedIn"], piezas=8, reels=0, hist=3, reporte="trimestral",
                       reunion="mensual (por videollamada)", handle="@puentesverdes", social=Decimal(3000000)),
    "CT-R8-2026": dict(redes=["Instagram", "Facebook", "LinkedIn"], piezas=8, reels=0, hist=3, reporte="trimestral",
                       reunion="mensual (por videollamada)", handle="@puentesverdes", social=Decimal(3900000)),
}
SCOPE["CT-R2-2025"]["alcohol"] = SCOPE["CT-R2-2026"]["alcohol"] = True
SCOPE["CT-R1-2025"]["alimentos"] = True

# original fees of the contracts signed before the data period (the truth's fee_inicial is the level in force in late 2024)
ORIGINAL_FEE = {"CT-R4-2022": Decimal(405000), "CT-R5-2023": Decimal(530000), "CT-R6-2023": Decimal(740000)}

CONSIDERANDOS = {
    "CT-R1-2025": [
        "Que LA AGENCIA presta servicios de comunicación y gestión de redes sociales a EL CLIENTE desde marzo de 2019, en "
        "virtud de sucesivos acuerdos anuales, el último de los cuales vence el 31 de diciembre de 2024;",
        "Que, a solicitud de EL CLIENTE y conforme las conversaciones mantenidas entre LAS PARTES durante el mes de diciembre "
        "de 2024, se acordó para el nuevo período un esquema de actualización semestral del honorario —en lugar del esquema "
        "trimestral aplicado hasta la fecha— y un plazo de pago de sesenta (60) días, en contrapartida de lo cual se fija "
        "un plazo de vigencia de veinticuatro (24) meses;"],
    "CT-R2-2025": [
        "Que durante febrero y marzo de 2025 LA AGENCIA desarrolló para EL CLIENTE la campaña \"Vendimia 2025\", conforme la "
        "propuesta PROP-25-02 (versión 2) aceptada el 20 de febrero de 2025, con resultados satisfactorios para ambas partes;",
        "Que EL CLIENTE desea contar, en adelante, con un servicio continuo de gestión de redes sociales y de producción de "
        "contenido de marca, en los términos de la propuesta de abono enviada por LA AGENCIA el 12 de marzo de 2025;"],
    "CT-R2-2026": [
        "Que LAS PARTES celebraron el 27 de marzo de 2025 el Contrato N° CT-R2-2025, cuya vigencia vence el 31 de marzo de "
        "2026;",
        "Que LAS PARTES desean renovar la relación por un nuevo período de doce (12) meses, ampliando el alcance a cinco (5) "
        "reels mensuales y fijando como honorario inicial el vigente en marzo de 2026, de $ 5.872.000 más IVA, incrementado "
        "en un cinco por ciento (5%);"],
    "CT-R3-2024": [
        "Que LA AGENCIA presta servicios a EL CLIENTE desde agosto de 2021 bajo la modalidad de proyectos puntuales "
        "(lanzamientos comerciales y piezas institucionales);",
        "Que EL CLIENTE desea centralizar en LA AGENCIA su comunicación institucional y la gestión de sus redes sociales bajo "
        "la modalidad de abono mensual, manteniendo la contratación por proyecto para los lanzamientos de nuevos "
        "emprendimientos;"],
    "CT-R4-2022": [
        "Que EL CLIENTE desea iniciar una estrategia de comunicación digital orientada a clientes profesionales, instaladores "
        "y empresas (B2B), y recibir de LA AGENCIA un servicio mensual de redes sociales y de newsletter;"],
    "CT-R5-2023": [
        "Que EL CLIENTE comercializa sus productos principalmente a través de su tienda en línea y desea contar con contenidos "
        "para redes sociales orientados a la conversión y al acompañamiento de sus lanzamientos de colección;"],
    "CT-R6-2023": [
        "Que EL CLIENTE desea dar a conocer sus servicios en la zona norte del Gran Buenos Aires, respetando las limitaciones "
        "propias de la publicidad de servicios de salud;"],
    "CT-R7-2025": [
        "Que EL CLIENTE desea acompañar con contenidos en redes sociales sus lanzamientos de temporada y la actividad de su bar "
        "de fábrica, con foco en el público local y turístico de San Carlos de Bariloche;"],
    "CT-R8-2025": [
        "Que EL CLIENTE es una entidad sin fines de lucro con la que LA AGENCIA colabora desde marzo de 2024;",
        "Que LA AGENCIA, en el marco de su programa de tarifa social, ofrece a organizaciones de la sociedad civil una "
        "bonificación del cincuenta por ciento (50%) sobre su tarifario vigente, sin ajuste durante el año calendario;"],
    "CT-R8-2026": [
        "Que LAS PARTES celebraron el Contrato N° CT-R8-2025, que vence el 31 de diciembre de 2025;",
        "Que LAS PARTES desean renovarlo para el año 2026 en las mismas condiciones de tarifa social, con el honorario que "
        "resulta de aplicar la bonificación del cincuenta por ciento (50%) sobre el Tarifario 2026 de LA AGENCIA;"],
}

STAMP_BS = ["BROTE SUR COMUNICACIÓN S.R.L.", f"CUIT {CUIT}", "Valeria Ponce - Socia Gerente"]


def _client_stamp(code):
    cl = CLI[code]
    name = cl["legal_name"].upper()
    signer, role, _ = SIGNER[code]
    return [name if len(name) <= 34 else name[:34], signer, role.split(" y ")[0]]


def _fee_of(ct):
    cid = ct["contrato"]
    if cid in ORIGINAL_FEE:
        return ORIGINAL_FEE[cid]
    if ct["fee_inicial_neto_ars"]:
        return Decimal(ct["fee_inicial_neto_ars"])
    ini = dd(ct["inicio"])
    row = [a for a in ABON if a["contract"] == cid and a["period"] == ini.strftime("%Y-%m")]
    return money(row[0]["fee_net_ars"]).quantize(Decimal(1))


def adjustment_months(ct, n=4):
    ini = dd(ct["inicio"])
    idx = ct["indexacion"]
    if idx == "fijo anual":
        return []
    months = (1, 4, 7, 10) if idx == "trimestral" else (1, 7)
    gap = 3 if idx == "trimestral" else 6
    out, y, m = [], ini.year, ini.month
    k = 1
    while len(out) < n:
        yy, mm_ = ym_add(y, m, k)
        k += 1
        if mm_ in months and (yy - y) * 12 + mm_ - m >= gap:
            lag = 5 if idx == "trimestral" else 8
            out.append(((yy, mm_), ym_add(yy, mm_, -2), ym_add(yy, mm_, -lag)))
    return out


# ------------------------------------------------------------------ retainer contract
def retainer_story(ct):
    cid, code = ct["contrato"], ct["client"]
    cl = CLI[code]
    sc = SCOPE[cid]
    firm, ini = dd(ct["firmado"]), dd(ct["inicio"])
    fin = dd(ct["fin"]) if ct["fin"] and code != "R4" else None   # Ombú's end date comes from its termination
    fee = _fee_of(ct)
    idx = ct["indexacion"]
    signer, role, power = SIGNER[code]
    fisco = "ARCA (ex AFIP)" if firm >= dt.date(2024, 10, 1) else "AFIP"
    letra = cl["invoice_letter"]
    pay_days = int(cl["pay_days"])
    owner = PEOPLE[cl["account_owner"]]
    city = cl["city"]
    wh = [w for w in cl["withholds"].split("|") if w]
    renov = ct["fee_inicial_neto_ars"] == "" or cid == "CT-R8-2026"
    social = sc.get("social")

    # clause order (to build cross references)
    keys = ["def", "obj", "alc", "oag", "ocl", "proc", "plazo", "hon", "act", "fac", "mora", "gastos", "adic", "pi",
            "conf", "datos", "accesos", "nocontr", "resp", "fm", "resc", "efectos", "cesion", "notif", "sellos", "integ",
            "jur"]
    N = {k: i + 1 for i, k in enumerate(keys)}

    def ref(k):
        return ORD[N[k] - 1].capitalize().replace("Décimo p", "Décimo P").replace("Vigésimo p", "Vigésimo P")

    story = [J("CONTRATO DE LOCACIÓN DE SERVICIOS PROFESIONALES<br/>DE COMUNICACIÓN Y GESTIÓN DE REDES SOCIALES", "tit"),
             J(f"(Modalidad abono mensual) — Contrato N° {cid}", "sub")]
    rep_cli = (f"{esc(cl['legal_name'].upper())}, CUIT {cl['cuit']}, con domicilio legal en {esc(CLI_DOM[code])}, "
               f"{esc(CLI_REG[code])}, representada en este acto por {esc(signer)}, DNI {dni(signer)}, en su carácter de "
               f"{esc(role)}, {esc(power)}")
    story.append(J(
        f"En la Ciudad Autónoma de Buenos Aires, a los {letras(firm.day)} ({firm.day}) días del mes de {MESES[firm.month - 1]} "
        f"de {firm.year}, entre: <b>(i) BROTE SUR COMUNICACIÓN S.R.L.</b>, CUIT {CUIT}, con domicilio legal en Gorriti 4870, "
        f"2° piso, Ciudad Autónoma de Buenos Aires, {BS_REG}, representada en este acto por su socia gerente, Valeria Ponce, "
        f"DNI {VALERIA_DNI}, con facultades suficientes conforme surge del contrato social (en adelante, \"LA AGENCIA\"); y "
        f"<b>(ii)</b> {rep_cli} (en adelante, \"EL CLIENTE\"; y conjuntamente con LA AGENCIA, \"LAS PARTES\", y cada una de "
        "ellas, individualmente, \"LA PARTE\");"))
    story.append(J("<b>CONSIDERANDO:</b>"))
    cons = [f"Que LA AGENCIA es una sociedad dedicada a la prestación de servicios de comunicación, branding, producción de "
            "contenidos y gestión de redes sociales, y cuenta con la estructura, el personal y la experiencia necesarios para "
            "prestar los Servicios objeto del presente;",
            f"Que EL CLIENTE es {'una entidad dedicada a' if code == 'R8' else 'una empresa dedicada a'} "
            f"{esc(ACTIVIDAD[code])};"] + [esc(c) for c in CONSIDERANDOS[cid]] + [
            "Que LAS PARTES han negociado de buena fe los términos y condiciones del presente y desean dejar constancia escrita "
            "de ellos;"]
    for i, c in enumerate(cons):
        story.append(J(f"({chr(97 + i)}) {c}", "li"))
    story.append(J("POR ELLO, LAS PARTES convienen celebrar el presente contrato de locación de servicios (el \"Contrato\"), "
                   "que se regirá por las cláusulas siguientes y, supletoriamente, por los artículos 1251 y siguientes del "
                   "Código Civil y Comercial de la Nación:"))

    # 1 definitions
    clause(story, N["def"], "Definiciones", [
        "A los fines del presente Contrato, los términos que se indican a continuación tendrán el significado que se les "
        "asigna, ya sea que se utilicen en singular o en plural:",
        ("li", "(a) <b>\"Servicios\"</b>: los servicios descriptos en la cláusula " + ref("obj") + " y detallados en el Anexo I."),
        ("li", "(b) <b>\"Piezas\"</b>: cada publicación, gráfica estática, carrusel, animación, video corto (\"reel\"), historia o "
               "texto producido por LA AGENCIA en el marco de los Servicios."),
        ("li", "(c) <b>\"Plan Mensual de Contenidos\"</b>: el calendario de publicaciones que LA AGENCIA propondrá a EL CLIENTE "
               "para cada mes calendario, conforme la cláusula " + ref("proc") + "."),
        ("li", "(d) <b>\"Honorario Mensual\"</b>: la contraprestación mensual pactada en la cláusula " + ref("hon") +
               " y en el Anexo II."),
        ("li", "(e) <b>\"Inversión en Medios\"</b> o <b>\"Pauta\"</b>: los importes que se abonen a plataformas publicitarias "
               "(Meta, Google, TikTok, LinkedIn u otras) para la difusión paga de contenidos."),
        ("li", "(f) <b>\"Día Hábil\"</b>: cualquier día de lunes a viernes, excluidos los feriados nacionales y los días no "
               "laborables en la Ciudad Autónoma de Buenos Aires."),
        ("li", "(g) <b>\"Información Confidencial\"</b>: la definida en la cláusula " + ref("conf") + "."),
        ("li", "(h) <b>\"IPC\"</b>: el Índice de Precios al Consumidor, nivel general, total nacional, publicado mensualmente por "
               "el Instituto Nacional de Estadística y Censos (INDEC)."),
        "Los títulos de las cláusulas se incluyen sólo por conveniencia y no afectarán su interpretación.",
    ])
    # 2 object
    redes = ", ".join(sc["redes"][:-1]) + " y " + sc["redes"][-1] if len(sc["redes"]) > 1 else sc["redes"][0]
    clause(story, N["obj"], "Objeto", [
        f"Por el presente, EL CLIENTE encomienda a LA AGENCIA, y ésta acepta, la prestación de servicios profesionales de "
        f"planificación, producción de contenidos y gestión de las cuentas de EL CLIENTE en {redes}, con el alcance, las "
        f"cantidades y los niveles de servicio que se detallan en el Anexo I, que forma parte integrante del presente. En "
        f"términos generales, el alcance comprende: {esc(ct['alcance'])}.",
        "LA AGENCIA prestará los Servicios con autonomía técnica y organizativa, con su propio personal y sus propios medios, "
        "sin que exista entre LAS PARTES relación de dependencia, sociedad, agencia comercial, mandato ni representación "
        "alguna. Ninguna de LAS PARTES podrá obligar a la otra frente a terceros.",
        "LA AGENCIA se obliga a prestar los Servicios con la diligencia y el profesionalismo propios de una agencia de "
        "comunicación. LAS PARTES reconocen que se trata de una obligación de medios y que LA AGENCIA no garantiza resultados "
        "determinados en términos de alcance, interacciones, seguidores, consultas o ventas, que dependen también de factores "
        "ajenos a su control, como los algoritmos y las políticas de las plataformas.",
    ])
    # 3 scope
    clause(story, N["alc"], "Alcance y exclusiones", [
        "Los Servicios comprenden exclusivamente las prestaciones enumeradas en el Anexo I. Las cantidades mensuales allí "
        "indicadas no son acumulables: las Piezas no solicitadas o no aprobadas por EL CLIENTE durante un mes no se trasladan "
        "al mes siguiente, salvo que la demora sea imputable a LA AGENCIA.",
        "Quedan expresamente excluidos del Honorario Mensual, entre otros:",
        ("li", "(i) la Inversión en Medios;"),
        ("li", "(ii) las producciones fotográficas o audiovisuales que requieran locaciones, modelos, talentos, equipos de "
               "alquiler, catering o traslados;"),
        ("li", "(iii) la compra de imágenes de bancos, tipografías, música o licencias de terceros;"),
        ("li", "(iv) las campañas especiales, los lanzamientos de productos o emprendimientos y las acciones con "
               "influenciadores;"),
        ("li", "(v) el desarrollo, el diseño o el mantenimiento de sitios web, tiendas en línea y landing pages;"),
        ("li", "(vi) los servicios de prensa y relaciones públicas, y la atención de crisis fuera del horario del Anexo I más "
               "allá del primer aviso;"),
        ("li", "(vii) las traducciones a otros idiomas y la impresión de materiales."),
        "Los trabajos excluidos podrán ser encargados por EL CLIENTE conforme el procedimiento de la cláusula " + ref("adic") + ".",
    ])
    # 4 agency obligations
    extra_oblig = []
    if sc.get("salud"):
        extra_oblig.append(("li", "(h) observar la normativa aplicable a la publicidad de servicios de salud y la Ley 26.529 de "
                                  "Derechos del Paciente, absteniéndose de publicar imágenes, testimonios o datos de pacientes "
                                  "sin su consentimiento escrito, que EL CLIENTE deberá recabar y conservar;"))
    if sc.get("alcohol"):
        extra_oblig.append(("li", "(h) incluir en todas las Piezas que promocionen bebidas alcohólicas las leyendas exigidas "
                                  "por la Ley 24.788 (\"Beber con moderación\" y \"Prohibida su venta a menores de 18 años\"), "
                                  "configurar las restricciones de edad disponibles en cada plataforma y abstenerse de "
                                  "asociar el consumo con la conducción de vehículos o con el éxito social o deportivo;"))
    if sc.get("alimentos"):
        extra_oblig.append(("li", "(h) respetar en las Piezas la información nutricional, los sellos de advertencia y las "
                                  "restricciones de comunicación previstas por la Ley 27.642 de Promoción de la Alimentación "
                                  "Saludable, conforme la información que EL CLIENTE le suministre;"))
    clause(story, N["oag"], "Obligaciones de LA AGENCIA", [
        "Sin perjuicio de las demás obligaciones previstas en el presente, LA AGENCIA se obliga a:",
        ("li", "(a) prestar los Servicios en los plazos y con los niveles de servicio establecidos en el Anexo I;"),
        ("li", "(b) asignar a la prestación de los Servicios al equipo detallado en el Anexo III, y comunicar por escrito "
               "cualquier reemplazo de sus integrantes principales con al menos diez (10) Días Hábiles de anticipación, "
               "salvo causas de fuerza mayor;"),
        ("li", "(c) presentar el Plan Mensual de Contenidos y el informe de resultados en los plazos del Anexo I;"),
        ("li", "(d) respetar el manual de marca, el tono de comunicación, las políticas de comunicación y los criterios de "
               "moderación que EL CLIENTE le haya comunicado por escrito;"),
        ("li", "(e) cumplir la normativa aplicable en materia de publicidad, lealtad comercial, defensa del consumidor, "
               "protección de datos personales y propiedad intelectual;"),
        ("li", "(f) mantener al día sus obligaciones laborales, previsionales e impositivas respecto del personal afectado a "
               "los Servicios, y acreditarlo a requerimiento fundado de EL CLIENTE;"),
        ("li", "(g) resguardar las credenciales de acceso conforme la cláusula " + ref("accesos") + ";"),
    ] + extra_oblig + [
        "LA AGENCIA informará a EL CLIENTE, en forma inmediata, cualquier comentario, mensaje o situación en las cuentas que "
        "pudiera afectar la reputación de EL CLIENTE, conforme el protocolo de escalamiento del Anexo I.",
    ])
    # 5 client obligations
    clause(story, N["ocl"], "Obligaciones de EL CLIENTE", [
        "EL CLIENTE se obliga a:",
        ("li", "(a) abonar el Honorario Mensual y los demás importes previstos en el presente en tiempo y forma;"),
        ("li", "(b) designar un responsable de aprobaciones con facultades suficientes para aprobar Planes y Piezas, que se "
               "indica en el Anexo III, y comunicar por escrito su reemplazo;"),
        ("li", "(c) proveer en tiempo oportuno la información, los materiales, los productos, las imágenes y los accesos que "
               "LA AGENCIA razonablemente requiera para prestar los Servicios;"),
        ("li", "(d) garantizar que los materiales que entregue a LA AGENCIA no infringen derechos de terceros, y que cuenta "
               "con las autorizaciones de uso de imagen de las personas que en ellos aparezcan;"),
        ("li", "(e) informar con al menos quince (15) días de anticipación los lanzamientos, promociones y fechas relevantes "
               "de su calendario comercial;"),
        ("li", "(f) validar la exactitud de precios, condiciones y bases de promociones, información técnica o regulada y "
               "cualquier otro dato sobre sus productos o servicios contenido en las Piezas, que será de su exclusiva "
               "responsabilidad."),
        "Las demoras de EL CLIENTE en el cumplimiento de sus obligaciones suspenderán los plazos a cargo de LA AGENCIA por un "
        "período equivalente, sin que ello afecte el Honorario Mensual.",
    ])
    # 6 procedure
    clause(story, N["proc"], "Procedimiento de trabajo y aprobaciones", [
        "Dentro de los últimos cinco (5) Días Hábiles de cada mes, LA AGENCIA enviará a EL CLIENTE el Plan Mensual de "
        "Contenidos del mes siguiente, con la propuesta de temas, formatos, textos y fechas de publicación.",
        "EL CLIENTE deberá aprobar u observar el Plan y cada Pieza dentro de las cuarenta y ocho (48) horas hábiles de "
        "recibidos. Transcurrido ese plazo sin observaciones, LA AGENCIA podrá considerarlos aprobados, salvo que se trate de "
        "Piezas que incluyan precios, promociones, información regulada o declaraciones institucionales, que sólo se "
        "publicarán con aprobación expresa.",
        "Cada Pieza incluye hasta dos (2) rondas de cambios. Las rondas adicionales y los cambios sustanciales sobre Piezas ya "
        "aprobadas se considerarán trabajos adicionales en los términos de la cláusula " + ref("adic") + ".",
        "Las aprobaciones se comunicarán por correo electrónico o a través de la herramienta de gestión de proyectos que LAS "
        "PARTES acuerden. Las aprobaciones por mensajería instantánea sólo tendrán valor si son confirmadas por correo "
        "electrónico dentro de las veinticuatro (24) horas.",
        f"LAS PARTES mantendrán una reunión de seguimiento con frecuencia {esc(sc['reunion'])}, y una reunión de revisión de "
        "resultados y planificación con frecuencia " + ("trimestral." if sc["reporte"] == "trimestral" else "mensual."),
    ])
    # 7 term
    if fin:
        meses = (fin.year - ini.year) * 12 + fin.month - ini.month + 1
        plazo = [
            f"El presente Contrato tendrá vigencia desde el {fecha_larga(ini)} hasta el {fecha_larga(fin)}, es decir, por un "
            f"plazo de {letras(meses)} ({meses}) meses (el \"Plazo\").",
            "Vencido el Plazo, el Contrato se extinguirá de pleno derecho sin necesidad de notificación alguna, salvo que LAS "
            "PARTES acuerden por escrito su renovación con una anticipación no menor a treinta (30) días a la fecha de "
            "vencimiento.",
            "Si vencido el Plazo LAS PARTES continuaran con la prestación de los Servicios sin haber suscripto un nuevo "
            "contrato, se entenderá que el presente se prorroga por tiempo indeterminado en las mismas condiciones, pudiendo "
            "cualquiera de ellas resolverlo conforme la cláusula " + ref("resc") + "."]
    else:
        plazo = [
            f"El presente Contrato entrará en vigencia el {fecha_larga(ini)} y se celebra por tiempo indeterminado.",
            "LAS PARTES acuerdan un período inicial mínimo de seis (6) meses contados desde el inicio de la vigencia, durante "
            "el cual no podrá ejercerse la facultad de rescisión sin causa prevista en la cláusula " + ref("resc") + ".",
            "Transcurrido el período inicial mínimo, cualquiera de LAS PARTES podrá resolver el Contrato conforme la cláusula "
            + ref("resc") + "."]
    clause(story, N["plazo"], "Plazo", plazo)
    # 8 fee
    iva = (fee * Decimal("0.21")).quantize(Decimal("0.01"))
    hon = [f"Como única y total contraprestación por los Servicios, EL CLIENTE abonará a LA AGENCIA un Honorario Mensual de "
           f"{pesos(fee)} más el Impuesto al Valor Agregado (IVA) a la alícuota vigente, actualmente del veintiuno por ciento "
           f"(21%), lo que a la fecha de firma representa un importe total de $ {D.num(fee + iva)} por mes."]
    if social:
        hon.append(f"El Honorario Mensual incluye una bonificación del cincuenta por ciento (50%) sobre el valor de lista de "
                   f"$ {D.num(social, 0)} más IVA que, según el tarifario de LA AGENCIA vigente a la fecha de firma, corresponde "
                   "a un servicio de igual alcance. La bonificación se otorga en atención al carácter de entidad sin fines de "
                   "lucro de EL CLIENTE y quedará sin efecto, de pleno derecho, si EL CLIENTE perdiera dicho carácter.")
    if cid == "CT-R2-2026":
        hon.append("El Honorario Mensual resulta de incrementar en un cinco por ciento (5%) el honorario vigente en marzo de 2026 "
                   "bajo el Contrato N° CT-R2-2025 ($ 5.872.000 más IVA), según lo acordado por LAS PARTES.")
    hon += ["El Honorario Mensual es independiente de la cantidad de Piezas efectivamente solicitadas por EL CLIENTE en cada "
            "mes, en tanto LA AGENCIA haya puesto a disposición los recursos comprometidos en el Anexo I.",
            "Todos los importes del presente se expresan y se abonarán en pesos, moneda de curso legal en la República "
            "Argentina."]
    if sc.get("soporte"):
        hon.append(f"El Honorario Mensual incluye hasta {letras(sc['soporte'])} ({sc['soporte']}) horas mensuales de soporte "
                   "creativo. Las horas excedentes, previamente autorizadas por EL CLIENTE por correo electrónico, se "
                   "facturarán al mes siguiente a la tarifa horaria de dirección de arte o de diseño senior, según "
                   "corresponda, del tarifario vigente de LA AGENCIA. Las horas no utilizadas no son acumulables.")
    clause(story, N["hon"], "Honorarios", hon)
    # 9 adjustment
    if idx == "fijo anual":
        act = ["El Honorario Mensual permanecerá fijo durante todo el Plazo y no estará sujeto a actualización alguna.",
               "LAS PARTES revisarán el Honorario Mensual aplicable a un eventual período siguiente con al menos treinta (30) "
               "días de anticipación al vencimiento del Plazo, sobre la base del tarifario de LA AGENCIA vigente a esa fecha."]
    else:
        if idx == "trimestral":
            meses_aj, lag, txt_per = "enero, abril, julio y octubre", 5, "trimestralmente"
        else:
            meses_aj, lag, txt_per = "enero y julio", 8, "semestralmente"
        first = adjustment_months(ct, 1)[0][0]
        act = [f"El Honorario Mensual se actualizará {txt_per}, con la facturación de los meses de {meses_aj} de cada año "
               "(cada uno, un \"Mes de Ajuste\"), aplicando al Honorario Mensual vigente el coeficiente que resulte de dividir "
               f"el IPC correspondiente al segundo mes anterior al Mes de Ajuste por el IPC correspondiente al "
               f"{'quinto' if lag == 5 else 'octavo'} mes anterior al Mes de Ajuste, conforme la siguiente fórmula:",
               ("li", f"<b>H(n) = H(n−1) × IPC(m−2) / IPC(m−{lag})</b>, donde H(n) es el nuevo Honorario Mensual; H(n−1), el "
                      "Honorario Mensual vigente en el mes anterior al Mes de Ajuste; y m, el Mes de Ajuste."),
               "El resultado se redondeará a la unidad de mil de pesos más próxima. El primer ajuste se aplicará en el primer Mes "
               f"de Ajuste en que hayan transcurrido al menos {'tres (3)' if lag == 5 else 'seis (6)'} meses desde el inicio de "
               f"la vigencia, es decir, con la facturación de {mes_corto(*first)}. El Anexo II contiene el calendario de "
               "ajustes y un ejemplo de cálculo.",
               "Se utilizará el último IPC publicado por el INDEC a la fecha del cálculo. Si el INDEC rectificara un índice ya "
               "aplicado, no se practicarán reliquidaciones retroactivas. Si el IPC dejara de publicarse, se aplicará el índice "
               "que oficialmente lo reemplace o, en su defecto, el que LAS PARTES acuerden de buena fe.",
               "LA AGENCIA comunicará por correo electrónico el nuevo Honorario Mensual, con el detalle del cálculo, antes de "
               "la emisión de la factura del Mes de Ajuste. La falta o el retraso de esa comunicación no implicará renuncia al "
               "ajuste, cuya diferencia podrá facturarse dentro de los sesenta (60) días siguientes.",
               "Si la variación del IPC de un período de ajuste superara el quince por ciento (15%), cualquiera de LAS PARTES "
               "podrá requerir la renegociación del Honorario Mensual. Mientras dure la renegociación se aplicará el ajuste "
               "previsto en esta cláusula."]
    clause(story, N["act"], "Actualización del Honorario Mensual", act)
    # 10 invoicing and payment
    fac = [f"LA AGENCIA emitirá mensualmente una Factura \"{letra}\" electrónica por el Honorario Mensual correspondiente al mes "
           "en curso, dentro de los primeros cinco (5) Días Hábiles de cada mes, y la enviará a la dirección de correo "
           "electrónico de EL CLIENTE indicada en el Anexo III.",
           f"EL CLIENTE abonará cada factura dentro de los {letras(pay_days)} ({pay_days}) días corridos contados desde su "
           "fecha de emisión, mediante transferencia a la cuenta de LA AGENCIA que se indica en el Anexo II o a la que LA "
           "AGENCIA informe en el futuro por medio fehaciente. El pago se considerará efectuado en la fecha de acreditación de "
           "los fondos."]
    if code in ("R1", "R3"):
        fac.append("EL CLIENTE emitirá una orden de compra anual abierta por el Honorario Mensual, cuyo número informará a LA "
                   "AGENCIA por correo electrónico. La falta de emisión o de renovación de la orden de compra no autorizará a "
                   "EL CLIENTE a demorar los pagos.")
    if wh:
        regs = []
        if "ganancias" in wh:
            regs.append(f"del Impuesto a las Ganancias (Resolución General {fisco} N° 830)")
        if "iibb" in wh:
            jur = {"R1": "de la Provincia de Córdoba", "R2": "de la Provincia de Mendoza",
                   "R3": "de la Provincia de Buenos Aires (ARBA)"}.get(code, "de la jurisdicción que corresponda")
            regs.append(f"del Impuesto sobre los Ingresos Brutos {jur}")
        if "iva" in wh:
            regs.append(f"del Impuesto al Valor Agregado (Resolución General {fisco} N° 2854)")
        fac.append("EL CLIENTE, en su carácter de agente de retención, practicará las retenciones " + ", ".join(regs[:-1]) +
                   (" y " if len(regs) > 1 else "") + regs[-1] + ", según corresponda, y entregará a LA AGENCIA los "
                   "certificados respectivos dentro de los diez (10) Días Hábiles de practicada cada retención, por correo "
                   "electrónico a la dirección de administración indicada en el Anexo III. Los importes retenidos sólo se "
                   "considerarán pagados contra la entrega del certificado correspondiente.")
    else:
        fac.append("Si EL CLIENTE fuese designado agente de retención o de percepción de algún tributo, deberá informarlo a LA "
                   "AGENCIA y entregarle los certificados respectivos dentro de los diez (10) Días Hábiles de practicada cada "
                   "retención. Los importes retenidos sólo se considerarán pagados contra la entrega del certificado.")
    fac.append("Las facturas que no sean observadas por escrito, con indicación precisa de los motivos, dentro de los diez (10) "
               "días corridos de recibidas se considerarán aceptadas. La observación parcial de una factura no autoriza a "
               "retener el pago de los importes no observados.")
    clause(story, N["fac"], "Facturación y forma de pago", fac)
    clause(story, N["mora"], "Mora", [
        "La mora se producirá de pleno derecho por el mero vencimiento de los plazos, sin necesidad de interpelación judicial o "
        "extrajudicial alguna.",
        "Las sumas adeudadas devengarán, desde la fecha de vencimiento y hasta la de su efectivo pago, un interés moratorio "
        "equivalente a la tasa activa que perciba el Banco de la Nación Argentina en sus operaciones de descuento de documentos "
        "a treinta (30) días.",
        "Si la mora excediera de treinta (30) días, LA AGENCIA podrá, previa intimación fehaciente por el plazo de quince (15) "
        "días, suspender total o parcialmente la prestación de los Servicios hasta la regularización de los pagos, sin "
        "responsabilidad alguna, o resolver el Contrato por culpa de EL CLIENTE en los términos de la cláusula " + ref("resc") + ".",
    ])
    clause(story, N["gastos"], "Gastos e Inversión en Medios", [
        "La Inversión en Medios será abonada, como regla, directamente por EL CLIENTE a las plataformas, mediante su propio "
        "medio de pago asociado a las cuentas publicitarias.",
        "Cuando, a pedido de EL CLIENTE, LA AGENCIA abone la Inversión en Medios con sus propios medios de pago, la refacturará "
        "a EL CLIENTE en el mes siguiente por el importe efectivamente debitado —incluidos los impuestos y percepciones "
        "aplicados por las plataformas—, con más un cargo de gestión del diez por ciento (10%) más IVA, acompañando los "
        "comprobantes emitidos por las plataformas. LA AGENCIA podrá requerir un anticipo cuando la inversión mensual estimada "
        "supere el Honorario Mensual.",
        "Los gastos de traslado fuera del Área Metropolitana de Buenos Aires, de envíos y otros gastos razonables vinculados "
        "a los Servicios, previamente aprobados por EL CLIENTE por escrito, serán reembolsados contra la presentación de los "
        "comprobantes respectivos.",
    ])
    clause(story, N["adic"], "Trabajos adicionales", [
        "Los trabajos no comprendidos en el Anexo I serán cotizados por LA AGENCIA mediante presupuesto escrito, elaborado "
        "sobre la base de su tarifario vigente, y sólo se ejecutarán una vez aprobado por EL CLIENTE por escrito.",
        "Los presupuestos tendrán una validez de quince (15) días corridos. Salvo pacto en contrario, los trabajos adicionales "
        "se facturarán un cincuenta por ciento (50%) a la aprobación del presupuesto, en concepto de anticipo, y el saldo a "
        "la entrega.",
        "Los trabajos adicionales se regirán por las disposiciones del presente Contrato en todo lo que no se encuentre "
        "previsto en el presupuesto respectivo.",
    ])
    clause(story, N["pi"], "Propiedad intelectual", [
        "Los derechos patrimoniales de autor sobre las Piezas finales aprobadas se transfieren a EL CLIENTE en forma exclusiva, "
        "sin límite temporal ni territorial, para su uso en cualquier medio, con el pago total del Honorario Mensual "
        "correspondiente al mes de su producción.",
        "Los bocetos, las propuestas no seleccionadas, los archivos de trabajo, las plantillas, las metodologías y el "
        "conocimiento técnico de LA AGENCIA seguirán siendo de su exclusiva propiedad.",
        "Los elementos de terceros incluidos en las Piezas (imágenes de bancos, tipografías, música) se licencian conforme sus "
        "propias condiciones, que LA AGENCIA informará a EL CLIENTE, quien deberá respetarlas.",
        "LA AGENCIA podrá exhibir las Piezas publicadas en su portfolio, su sitio web y sus presentaciones comerciales, salvo "
        "oposición expresa y por escrito de EL CLIENTE.",
        "La cesión de los derechos de imagen de las personas que participen en producciones se limitará a los plazos y medios "
        "previstos en las respectivas autorizaciones.",
    ])
    clause(story, N["conf"], "Confidencialidad", [
        "Se considera Información Confidencial toda información comercial, financiera, técnica, estratégica o de cualquier "
        "otra naturaleza, incluyendo planes de lanzamiento, precios, datos de ventas, bases de clientes y credenciales de "
        "acceso, que una PARTE reciba de la otra con motivo del presente, cualquiera sea su soporte y aunque no se encuentre "
        "identificada como confidencial.",
        "La PARTE receptora se obliga a: (a) utilizar la Información Confidencial exclusivamente para el cumplimiento del "
        "Contrato; (b) no divulgarla a terceros, salvo a sus empleados, asesores y subcontratistas que necesiten conocerla y "
        "que estén obligados por deberes de confidencialidad equivalentes; y (c) protegerla con un grado de diligencia no "
        "inferior al que utiliza para su propia información confidencial.",
        "No se considerará Información Confidencial la que: (a) sea o devenga de dominio público sin culpa de la PARTE "
        "receptora; (b) estuviera legítimamente en poder de la PARTE receptora antes de recibirla; (c) sea recibida "
        "legítimamente de un tercero sin obligación de confidencialidad; o (d) deba revelarse por orden judicial o de "
        "autoridad competente, en cuyo caso la PARTE receptora notificará a la otra en forma inmediata.",
        "Las obligaciones de esta cláusula subsistirán durante la vigencia del Contrato y por tres (3) años posteriores a su "
        "extinción.",
    ])
    clause(story, N["datos"], "Protección de datos personales", [
        "En la gestión de las cuentas de EL CLIENTE, LA AGENCIA podrá acceder a datos personales de usuarios (comentarios, "
        "mensajes directos, consultas y datos de contacto). A tal efecto, LA AGENCIA actuará como prestadora de servicios de "
        "tratamiento por cuenta de EL CLIENTE en los términos del artículo 25 de la Ley 25.326 de Protección de los Datos "
        "Personales.",
        "LA AGENCIA se obliga a: (a) tratar los datos únicamente para la prestación de los Servicios y conforme las "
        "instrucciones de EL CLIENTE; (b) no cederlos ni utilizarlos para fines propios; (c) adoptar las medidas de seguridad "
        "previstas por la normativa vigente y por la Agencia de Acceso a la Información Pública; y (d) destruirlos o "
        "devolverlos a la extinción del Contrato.",
        "EL CLIENTE será responsable de la licitud de las bases de datos que entregue a LA AGENCIA y de contar con los "
        "consentimientos necesarios para su tratamiento.",
    ])
    clause(story, N["accesos"], "Cuentas, accesos y credenciales", [
        "Las cuentas de EL CLIENTE en redes sociales y plataformas publicitarias son y seguirán siendo de su exclusiva "
        "titularidad. EL CLIENTE otorgará a LA AGENCIA accesos con el rol de administrador o editor a través de las "
        "herramientas de gestión empresarial de cada plataforma, sin compartir sus contraseñas personales.",
        "LA AGENCIA se obliga a utilizar autenticación en dos pasos, a limitar los accesos a los integrantes del equipo del "
        "Anexo III y a notificar a EL CLIENTE, dentro de las veinticuatro (24) horas, cualquier acceso no autorizado o "
        "incidente de seguridad del que tome conocimiento.",
        "A la extinción del Contrato, LA AGENCIA removerá sus accesos y entregará a EL CLIENTE, dentro de los cinco (5) Días "
        "Hábiles, el detalle de los usuarios y permisos que hubiera administrado.",
    ])
    clause(story, N["nocontr"], "No contratación de personal", [
        "Durante la vigencia del Contrato y por doce (12) meses posteriores a su extinción, ninguna de LAS PARTES contratará, "
        "en relación de dependencia o en forma independiente, directa o indirectamente, a personal de la otra que haya "
        "intervenido en la prestación de los Servicios, sin el consentimiento previo y escrito de esta última.",
        "En caso de incumplimiento, la PARTE incumplidora abonará a la otra, en concepto de cláusula penal, una suma "
        "equivalente a seis (6) remuneraciones brutas mensuales de la persona contratada, calculadas sobre la última "
        "remuneración percibida.",
    ])
    clause(story, N["resp"], "Responsabilidad e indemnidad", [
        "La responsabilidad total de LA AGENCIA por cualquier reclamo derivado del Contrato, cualquiera sea su causa, no "
        "excederá el importe equivalente a la suma de los Honorarios Mensuales efectivamente percibidos durante los tres (3) "
        "meses anteriores al hecho que originó el reclamo, salvo dolo o culpa grave.",
        "LA AGENCIA no será responsable por lucro cesante, pérdida de chance ni daños indirectos, ni por las consecuencias de "
        "cambios en los algoritmos, políticas, funcionalidades o disponibilidad de las plataformas, incluyendo la suspensión o "
        "restricción de cuentas por causas no imputables a LA AGENCIA.",
        "EL CLIENTE mantendrá indemne a LA AGENCIA frente a cualquier reclamo de terceros originado en los materiales, datos, "
        "precios, promociones o instrucciones provistos o aprobados por EL CLIENTE. LA AGENCIA mantendrá indemne a EL CLIENTE "
        "frente a reclamos de terceros por infracción de derechos de propiedad intelectual sobre elementos creados por LA "
        "AGENCIA.",
    ])
    clause(story, N["fm"], "Caso fortuito y fuerza mayor", [
        "Ninguna de LAS PARTES será responsable por el incumplimiento de sus obligaciones cuando éste obedezca a caso fortuito "
        "o fuerza mayor en los términos del artículo 1730 del Código Civil y Comercial de la Nación, incluyendo las caídas o "
        "interrupciones generalizadas de las plataformas, siempre que lo notifique a la otra PARTE dentro de las cuarenta y "
        "ocho (48) horas de producido.",
        "Si el caso fortuito o la fuerza mayor se prolongara por más de treinta (30) días, cualquiera de LAS PARTES podrá "
        "resolver el Contrato sin responsabilidad alguna, debiendo EL CLIENTE abonar los Servicios prestados hasta esa fecha.",
        "La imposibilidad de pago por razones económicas o financieras no constituirá caso fortuito ni fuerza mayor.",
    ])
    clause(story, N["resc"], "Rescisión y resolución", [
        ("Cualquiera de LAS PARTES" + (", transcurrido el período inicial mínimo previsto en la cláusula " + ref("plazo") + ","
                                       if not fin else "") +
         " podrá rescindir el Contrato sin expresión de causa, notificando a la otra en forma fehaciente con una anticipación "
         "no menor a treinta (30) días corridos. La rescisión sin causa no generará derecho a indemnización alguna a favor de "
         "ninguna de LAS PARTES."),
        "Cualquiera de LAS PARTES podrá resolver el Contrato por incumplimiento de la otra, cuando ésta no subsanara el "
        "incumplimiento dentro de los diez (10) Días Hábiles de intimada fehacientemente a hacerlo, sin perjuicio de su derecho "
        "a reclamar los daños y perjuicios que correspondan.",
        "Cualquiera de LAS PARTES podrá resolver el Contrato en forma inmediata si la otra solicitara su concurso preventivo, "
        "se le decretara la quiebra o incurriera en cesación de pagos.",
        "La extinción del Contrato, cualquiera sea su causa, no eximirá a EL CLIENTE del pago de los Honorarios Mensuales "
        "devengados hasta la fecha efectiva de extinción —incluido el mes en curso cuando la notificación se reciba después "
        "del día quince (15)— ni de los trabajos adicionales aprobados y en ejecución.",
    ])
    clause(story, N["efectos"], "Efectos de la extinción", [
        "Dentro de los quince (15) Días Hábiles posteriores a la extinción del Contrato y siempre que EL CLIENTE haya "
        "cancelado la totalidad de los importes adeudados, LA AGENCIA entregará a EL CLIENTE los archivos finales y editables "
        "de las Piezas publicadas durante los últimos doce (12) meses, en los formatos de uso habitual.",
        "LA AGENCIA colaborará de buena fe con EL CLIENTE, y con la agencia que éste eventualmente designe, en la transición "
        "de las cuentas, por un plazo de hasta treinta (30) días posteriores a la extinción y con un máximo de cinco (5) horas "
        "de trabajo, sin cargo adicional.",
        "Las cláusulas de propiedad intelectual, confidencialidad, protección de datos, no contratación, responsabilidad y "
        "jurisdicción subsistirán a la extinción del Contrato.",
    ])
    clause(story, N["cesion"], "Cesión y subcontratación", [
        "Ninguna de LAS PARTES podrá ceder total o parcialmente el Contrato ni los derechos y obligaciones que de él emanan sin "
        "el consentimiento previo y escrito de la otra.",
        "LA AGENCIA podrá subcontratar tareas específicas (fotografía, edición de video, locución, ilustración) con "
        "profesionales independientes, manteniéndose como única responsable frente a EL CLIENTE por el cumplimiento de los "
        "Servicios y de las obligaciones de confidencialidad.",
    ])
    mail_cli = cl["contact_email"]
    clause(story, N["notif"], "Domicilios y notificaciones", [
        "A todos los efectos del Contrato, LAS PARTES constituyen domicilio en los indicados en el encabezamiento, donde serán "
        "válidas todas las notificaciones judiciales y extrajudiciales que se cursen, mientras no se notifique fehacientemente "
        "su cambio.",
        f"Las comunicaciones operativas (aprobaciones, envío de Planes, Piezas, informes y facturas) podrán cursarse por "
        f"correo electrónico a las direcciones del Anexo III. Las notificaciones de rescisión, resolución, intimaciones y "
        f"cambios de domicilio deberán cursarse por carta documento o por correo electrónico con confirmación de lectura a "
        f"valeria@brotesur.com.ar (LA AGENCIA) y a {esc(mail_cli)} (EL CLIENTE), con copia al domicilio constituido.",
    ])
    clause(story, N["sellos"], "Impuesto de sellos", [
        "El impuesto de sellos que pudiera corresponder por la celebración del presente será soportado por LAS PARTES en "
        "partes iguales. LA AGENCIA tendrá a su cargo la liquidación y el pago ante la jurisdicción que corresponda, y EL "
        "CLIENTE le reintegrará el cincuenta por ciento (50%) del importe abonado contra la presentación del comprobante.",
    ])
    clause(story, N["integ"], "Integridad, modificaciones y anexos", [
        "El Contrato, junto con sus Anexos I (Alcance de los Servicios y niveles de servicio), II (Honorarios, facturación y "
        "actualización) y III (Equipo de trabajo y contactos), constituye el acuerdo íntegro entre LAS PARTES respecto de su "
        "objeto y reemplaza cualquier propuesta, negociación o acuerdo previo, verbal o escrito" +
        (", sin perjuicio de los importes devengados bajo el contrato anterior" if renov else "") + ".",
        "Toda modificación del Contrato o de sus Anexos deberá formalizarse por escrito y ser firmada por representantes con "
        "facultades suficientes de ambas PARTES. En caso de discrepancia entre el cuerpo del Contrato y sus Anexos, "
        "prevalecerá el cuerpo del Contrato.",
        "La tolerancia de una PARTE frente al incumplimiento de la otra no implicará renuncia a sus derechos. La nulidad de "
        "alguna cláusula no afectará la validez de las restantes.",
    ])
    clause(story, N["jur"], "Ley aplicable y jurisdicción", [
        "El Contrato se rige por las leyes de la República Argentina.",
        "Antes de iniciar cualquier acción judicial, LAS PARTES procurarán resolver sus diferencias mediante negociaciones de "
        "buena fe durante un plazo de quince (15) días contados desde la notificación de la controversia, sin perjuicio de la "
        "mediación prejudicial obligatoria prevista por la Ley 26.589.",
        "Para cualquier controversia derivada del Contrato, LAS PARTES se someten a la jurisdicción de los Tribunales "
        "Nacionales de Primera Instancia en lo Comercial de la Ciudad Autónoma de Buenos Aires, con renuncia expresa a "
        "cualquier otro fuero o jurisdicción que pudiera corresponderles.",
    ])
    story.append(Spacer(1, 3 * mm))
    story.append(J("En prueba de conformidad, previa lectura y ratificación, LAS PARTES firman dos (2) ejemplares de un mismo "
                   "tenor y a un solo efecto, uno para cada una de ellas, en el lugar y la fecha indicados en el encabezamiento."))
    story.append(_signatures(cid, code))

    # ------------------------------------------------------------ Anexo I
    story += [PageBreak(), J(f"ANEXO I<br/>ALCANCE DE LOS SERVICIOS Y NIVELES DE SERVICIO<br/>Contrato N° {cid}", "ah")]
    story.append(J(f"<b>1. Cuentas gestionadas.</b> {esc(redes)} — cuenta principal {esc(sc['handle'])}. Cualquier cuenta "
                   "adicional (otras redes, cuentas de producto o de sucursal) se cotizará como trabajo adicional."))
    rows = [["Componente", "Detalle", "Cantidad / frecuencia"],
            ["Estrategia y planificación", "Plan Mensual de Contenidos con temas, formatos, textos (copy), etiquetas y fechas de "
             "publicación. Revisión de la estrategia de contenidos y de la línea gráfica.", "1 plan por mes; revisión trimestral"],
            ["Piezas gráficas", "Posteos estáticos y carruseles (hasta 6 imágenes por carrusel), adaptados a los formatos de cada "
             "red; incluye redacción y hasta dos rondas de cambios.", f"{sc['piezas']} piezas por mes"]]
    if sc["reels"]:
        rows.append(["Videos cortos (reels)", "Guion breve, edición con material provisto por EL CLIENTE o captado por LA "
                     "AGENCIA con equipo liviano en una visita mensual al AMBA, subtítulos y música de biblioteca licenciada. "
                     "Duración de hasta 45 segundos.", f"{sc['reels']} reels por mes (incluidos en el total de piezas)"])
    rows.append(["Historias", "Historias de acompañamiento (encuestas, cuentas regresivas, repost de menciones, destacados).",
                 f"hasta {sc['hist']} por semana"])
    rows.append(["Community management", "Moderación y respuesta de comentarios y mensajes directos conforme el manual de "
                 "respuestas acordado; derivación de consultas comerciales al contacto de EL CLIENTE.",
                 "lunes a viernes de 9 a 18 h"])
    if sc.get("soporte"):
        rows.append(["Soporte creativo", "Adaptaciones de piezas para punto de venta, trade, comunicación interna o "
                     "presentaciones, a pedido de EL CLIENTE.", f"hasta {sc['soporte']} horas por mes"])
    if sc.get("newsletter"):
        rows.append(["Newsletter", "Redacción, diseño y programación de un newsletter con novedades de productos, en la "
                     "plataforma de envío de EL CLIENTE (base de hasta 8.000 contactos).", "1 envío por mes"])
    if sc.get("lanzamientos"):
        rows.append(["Soporte de lanzamientos", "Participación en las reuniones de lanzamiento de nuevos emprendimientos y "
                     "adaptación a redes del material de campaña provisto por EL CLIENTE o producido bajo presupuesto "
                     "separado.", "según calendario de EL CLIENTE"])
    if sc.get("ecommerce"):
        rows.append(["Catálogo y tienda", "Etiquetado de productos en publicaciones y actualización del catálogo de la "
                     "tienda en redes con la información provista por EL CLIENTE.", "con cada lanzamiento de colección"])
    rep = {"mensual": ("Informe mensual de resultados en PDF (alcance, interacciones, crecimiento de seguidores, mejores "
                       "publicaciones, recomendaciones).", "dentro de los 10 Días Hábiles del mes siguiente"),
           "trimestral": ("Informe trimestral de resultados en PDF con la evolución de los indicadores principales.",
                          "dentro de los 15 Días Hábiles del trimestre siguiente"),
           "breve": ("Resumen mensual de métricas principales enviado por correo electrónico.",
                     "dentro de los 10 Días Hábiles del mes siguiente")}[sc["reporte"]]
    rows.append(["Informe de resultados", rep[0], rep[1]])
    rows.append(["Reuniones", "Reunión de seguimiento y reunión de planificación.", esc(sc["reunion"])])
    story.append(grid(rows, [36 * mm, 88 * mm, 42 * mm]))
    story.append(Spacer(1, 4 * mm))
    story.append(J("<b>2. Niveles de servicio.</b> LA AGENCIA cumplirá los siguientes plazos máximos, computados en horas o "
                   "Días Hábiles dentro del horario de atención (lunes a viernes de 9 a 18 h):"))
    story.append(grid([["Actividad", "Plazo máximo"],
                       ["Envío del Plan Mensual de Contenidos", "últimos 5 Días Hábiles del mes anterior"],
                       ["Envío de Piezas para aprobación", "3 Días Hábiles antes de la fecha de publicación"],
                       ["Correcciones (por ronda)", "2 Días Hábiles desde el pedido"],
                       ["Primera respuesta a mensajes directos", "4 horas hábiles"],
                       ["Respuesta a comentarios", "8 horas hábiles"],
                       ["Aviso al responsable de EL CLIENTE ante comentarios críticos o situaciones de crisis",
                        "1 hora hábil (fuera de horario: al día hábil siguiente, salvo crisis grave)"],
                       ["Informe de resultados", rep[1]]], [110 * mm, 56 * mm]))
    story.append(Spacer(1, 4 * mm))
    story.append(J("<b>3. Protocolo de escalamiento.</b> Ante comentarios ofensivos, reclamos reiterados, menciones de "
                   "organismos de control o de medios de prensa, o cualquier situación con potencial de crisis, LA AGENCIA: (a) "
                   "no responderá públicamente sin aprobación expresa de EL CLIENTE; (b) avisará por teléfono y por correo "
                   "electrónico al responsable de aprobaciones y, en su defecto, al firmante del Contrato; (c) propondrá un "
                   "texto de respuesta dentro de las dos (2) horas hábiles; y (d) documentará el caso en el informe del mes."))
    story.append(J("<b>4. Exclusiones.</b> Rigen las exclusiones de la cláusula " + ref("alc") + " del Contrato. A modo de "
                   "referencia, no están incluidos: la Inversión en Medios, las producciones con locación o talentos, la compra "
                   "de licencias de terceros, las campañas y lanzamientos especiales, el desarrollo web y las acciones con "
                   "influenciadores."))

    # ------------------------------------------------------------ Anexo II
    story += [PageBreak(), J(f"ANEXO II<br/>HONORARIOS, FACTURACIÓN Y ACTUALIZACIÓN<br/>Contrato N° {cid}", "ah")]
    tot = fee + iva
    idx_txt = {"trimestral": "Trimestral (enero, abril, julio y octubre) — IPC INDEC, fórmula de la cláusula " + ref("act"),
               "semestral": "Semestral (enero y julio) — IPC INDEC, fórmula de la cláusula " + ref("act"),
               "fijo anual": "Sin ajuste durante el Plazo (tarifa social)"}[idx]
    rows = [["Concepto", "Detalle"],
            ["Honorario Mensual neto a la fecha de firma", f"$ {D.num(fee)}"],
            ["IVA 21%", f"$ {D.num(iva)}"],
            ["Total mensual a la fecha de firma", f"<b>$ {D.num(tot)}</b>"],
            ["Comprobante", f"Factura \"{letra}\" electrónica, punto de venta 3"],
            ["Emisión", "dentro de los primeros 5 Días Hábiles de cada mes, por el mes en curso"],
            ["Plazo de pago", f"{pay_days} días corridos desde la fecha de emisión"],
            ["Actualización", idx_txt]]
    if social:
        rows.insert(2, ["Valor de lista (sin bonificación)", f"$ {D.num(social)} — bonificación 50% tarifa social"])
    story.append(grid(rows, [62 * mm, 104 * mm], bold_first_col=True))
    story.append(Spacer(1, 4 * mm))
    story.append(J("<b>Datos para el pago.</b> Titular: Brote Sur Comunicación S.R.L. — CUIT " + CUIT + "."))
    story.append(grid([["Cuenta", "Datos"],
                       ["Cuenta en Mercado Pago (preferida)", f"CVU {CVU} — Alias {ALIAS_MP}"],
                       [f"Cuenta corriente en pesos — {esc(BANCO)}", f"CBU {CBU}"]], [62 * mm, 104 * mm]))
    story.append(Spacer(1, 4 * mm))
    story.append(J(f"<b>Datos de facturación de EL CLIENTE.</b> Razón social: {esc(cl['legal_name'])} — CUIT {cl['cuit']} — "
                   f"Condición frente al IVA: {'IVA Responsable Inscripto' if cl['vat_status'] == 'RI' else 'IVA Sujeto Exento'}"
                   f" — Domicilio fiscal: {esc(CLI_DOM[code])}."))
    adj = adjustment_months(ct, 4)
    if adj:
        story.append(J("<b>Calendario de los primeros ajustes.</b>"))
        rows = [["Mes de Ajuste", "Coeficiente a aplicar", "Base"]]
        for (y, m), a, b in adj:
            rows.append([mes_corto(y, m).capitalize(), f"IPC {mes_corto(*a)} / IPC {mes_corto(*b)}",
                         "Honorario vigente en " + mes_corto(*ym_add(y, m, -1))])
        story.append(grid(rows, [36 * mm, 70 * mm, 60 * mm]))
        story.append(Spacer(1, 3 * mm))
        lag = 5 if idx == "trimestral" else 8
        story.append(J(f"<b>Ejemplo ilustrativo de cálculo</b> (valores hipotéticos, no vinculantes): Honorario vigente "
                       f"H(n−1) = $ 1.000.000; IPC(m−2) = 7.864,1; IPC(m−{lag}) = {'7.122,2' if lag == 5 else '6.498,3'}. "
                       f"Coeficiente = {'1,1042' if lag == 5 else '1,2102'}. H(n) = $ 1.000.000 × "
                       f"{'1,1042 = $ 1.104.200' if lag == 5 else '1,2102 = $ 1.210.200'}, que redondeado a la unidad de mil "
                       f"resulta en <b>{'$ 1.104.000' if lag == 5 else '$ 1.210.000'}</b> más IVA."))
    story.append(J("<b>Trabajos adicionales.</b> Se cotizan conforme la cláusula " + ref("adic") + " sobre la base del "
                   "tarifario vigente de LA AGENCIA. La gestión de Inversión en Medios abonada por LA AGENCIA devenga un cargo "
                   "del diez por ciento (10%) más IVA sobre el importe debitado por las plataformas."))
    if firm.year >= 2025 or cid == "CT-R1-2025":
        f_t = Decimal("1.32") if firm >= dt.date(2026, 1, 1) else Decimal(1)
        ref_rows = [["Servicio adicional (referencia)", "Unidad", "Precio neto"]]
        for srv, un, p in (("Pieza estática adicional", "unidad", 135000), ("Reel adicional (guion, edición, subtítulos)",
                                                                              "unidad", 420000),
                           ("Hora de diseño senior", "hora", 38000), ("Hora de dirección de arte", "hora", 52000),
                           ("Producción de fotos (jornada, sin locación)", "jornada", 1650000)):
            v = (Decimal(p) * f_t / 10000).quantize(Decimal(1), ROUND_HALF_UP) * 10000
            ref_rows.append([srv, un, f"$ {D.num(v, 0)}"])
        story.append(Spacer(1, 2 * mm))
        story.append(grid(ref_rows, [100 * mm, 26 * mm, 40 * mm]))
        story.append(J("Valores de referencia del tarifario de LA AGENCIA a la fecha de firma, netos de IVA, sujetos a actualización.", "xs"))

    # ------------------------------------------------------------ Anexo III
    story += [PageBreak(), J(f"ANEXO III<br/>EQUIPO DE TRABAJO Y CONTACTOS<br/>Contrato N° {cid}", "ah")]
    story.append(J("<b>1. Equipo de LA AGENCIA.</b>"))
    team = [("Dirección general y firmante", "bs01"), ("Dirección de cuentas", "bs05"),
            ("Ejecutivo/a de cuentas (contacto diario)", cl["account_owner"]), ("Dirección creativa", "bs02"),
            ("Dirección de arte", "bs08"), ("Community management", "bs12")]
    rows = [["Rol", "Nombre", "Correo electrónico", "Teléfono"]]
    for rol, pid in team:
        p = PEOPLE[pid]
        rows.append([rol, p["name"], p["email"], phone(pid)])
    rows.append(["Administración y facturación", PEOPLE["bs03"]["name"], ADMIN, f"{TEL} int. 104"])
    story.append(grid(rows, [52 * mm, 34 * mm, 48 * mm, 32 * mm], font=8.4))
    story.append(Spacer(1, 4 * mm))
    story.append(J("<b>2. Contactos de EL CLIENTE.</b>"))
    area = {"R1": "351", "R2": "261", "R7": "294"}.get(code, "11")
    rows = [["Rol", "Nombre", "Correo electrónico", "Teléfono"],
            ["Firmante", signer, "—", "—"],
            ["Responsable de aprobaciones", f"{cl['contact_name']} ({cl['contact_role']})", cl["contact_email"],
             phone(cl["contact_email"], area=area)]]
    pg = PAGOS_CLI.get(code)
    rows.append(["Recepción de facturas y pagos", pg[0] if pg else cl["contact_name"], pg[1] if pg else cl["contact_email"],
                 phone(code + "pagos", mobile=False, area=area)])
    rows.append(["Contacto de guardia (crisis)", cl["contact_name"], cl["contact_email"], phone(cl["contact_email"], area=area)])
    story.append(grid(rows, [52 * mm, 40 * mm, 46 * mm, 28 * mm], font=8.4))
    story.append(Spacer(1, 4 * mm))
    story.append(J("<b>3. Reemplazos.</b> Los reemplazos de los integrantes del equipo se comunicarán conforme la cláusula " +
                   ref("oag") + ". Los cambios de contactos de EL CLIENTE se informarán por correo electrónico y tendrán efecto "
                   "desde su recepción, sin necesidad de modificar el presente Anexo."))
    story.append(Spacer(1, 10 * mm))
    story.append(_signatures(cid, code, small=True))
    return story


def _signatures(cid, code, small=False):
    signer, role, _ = SIGNER[code]
    cl = CLI[code]
    left = [D.Signature(cid + "-bs", w=48 * mm, h_=14 * mm),
            J("______________________________", "n"),
            J(f"<b>Por LA AGENCIA</b><br/>Firma<br/>Aclaración: Valeria Ponce<br/>DNI: {VALERIA_DNI}<br/>Carácter: Socia gerente<br/>"
              "BROTE SUR COMUNICACIÓN S.R.L.", "t")]
    right = [D.Signature(cid + "-cl", w=48 * mm, h_=14 * mm, color="#202020"),
             J("______________________________", "n"),
             J(f"<b>Por EL CLIENTE</b><br/>Firma<br/>Aclaración: {esc(signer)}<br/>DNI: {dni(signer)}<br/>Carácter: {esc(role)}<br/>"
               f"{esc(cl['legal_name'].upper())}", "t")]
    if not small:
        left.append(D.Stamp(STAMP_BS, seed=cid + "st1", w=58 * mm, h_=17 * mm, color="#2B3A8C"))
        right.append(D.Stamp(_client_stamp(code), seed=cid + "st2", w=62 * mm, h_=17 * mm, color="#5A2D82"))
    t = Table([[left, right]], colWidths=[83 * mm, 83 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    return KeepTogether([Spacer(1, 6 * mm), t])


def _contract_page(cid, header_left, header_right, initials=True):
    def on_page(c, doc):
        w, h = D.A4
        c.setFont("Times-Roman", 7.5)
        c.setFillColor(colors.HexColor("#444444"))
        c.drawString(25 * mm, h - 13 * mm, D.safe(header_left))
        c.drawRightString(w - 22 * mm, h - 13 * mm, D.safe(header_right))
        c.setLineWidth(0.3)
        c.line(25 * mm, h - 14.5 * mm, w - 22 * mm, h - 14.5 * mm)
        if initials:
            for k, (seed, col, x) in enumerate(((cid + "-ra", "#1F2F6B", w - 82 * mm), (cid + "-rb", "#202020", w - 52 * mm))):
                s = D.Signature(f"{seed}{doc.page % 3}", w=24 * mm, h_=9 * mm, color=col, strokes=1)
                s.wrap(0, 0)
                s.drawOn(c, x, 11 * mm)
    return on_page


def retainer_filename(ct):
    cl = CLI[ct["client"]]
    return D.fname(f"{ct['contrato']} - {cl['legal_name']} - contrato de abono firmado") + ".pdf"


def build_retainer(ct, out_path=None, clean=False):
    cid, code = ct["contrato"], ct["client"]
    path = out_path or os.path.join(BASE, retainer_filename(ct))
    kw = dict(title="", margins=(25, 22, 22, 26), page_numbers="Página {p} de {n}",
              on_page=_contract_page(cid, f"Contrato N° {cid}", f"Brote Sur Comunicación S.R.L. — {CLI[code]['legal_name']}"))
    story = retainer_story(ct)
    if clean:
        return D.build_pdf(path, story, **kw)
    return D.scan_story(path, story, seed=cid, when=dd(ct["firmado"]) + dt.timedelta(days=2), **kw)


# ================================================================== office lease
LEASE_FIRST_RENT = Decimal(1225000)


def lease_story():
    story = [J("CONTRATO DE LOCACIÓN DE INMUEBLE<br/>CON DESTINO COMERCIAL (OFICINAS)", "tit"), Spacer(1, 4 * mm)]
    story.append(J(
        "En la Ciudad Autónoma de Buenos Aires, a los veintidós (22) días del mes de febrero de 2024, entre el Sr. <b>RAÚL "
        "BENEGAS</b>, DNI 34.740.050, CUIT 20-34740050-6, de estado civil casado, con domicilio real en Charcas 4418, 6° B, "
        "Ciudad Autónoma de Buenos Aires, inscripto como Monotributista ante la AFIP (en adelante, \"EL LOCADOR\"), por una "
        "parte; y por la otra, <b>BROTE SUR COMUNICACIÓN S.R.L.</b>, CUIT " + CUIT + ", con domicilio legal en Gorriti 4870, 2° "
        "piso, Ciudad Autónoma de Buenos Aires, " + BS_REG + ", representada en este acto por su socia gerente, Valeria Ponce, "
        "DNI " + VALERIA_DNI + " (en adelante, \"LA LOCATARIA\"), se celebra el presente contrato de locación, sujeto a las "
        "cláusulas siguientes y, en lo no previsto, a las disposiciones de los artículos 1187 y siguientes del Código Civil y "
        "Comercial de la Nación, con las modificaciones introducidas por el Decreto de Necesidad y Urgencia N° 70/2023:"))
    C = []
    C.append(("Objeto", [
        "EL LOCADOR da en locación a LA LOCATARIA, y ésta acepta, la unidad funcional N° 6, ubicada en el segundo piso del "
        "edificio sito en la calle Gorriti 4870, Ciudad Autónoma de Buenos Aires (Nomenclatura Catastral: Circunscripción 18, "
        "Sección 19, Manzana 45, Parcela 12; Partida de ABL N° 3.104.257), de propiedad de EL LOCADOR según título inscripto en "
        "el Registro de la Propiedad Inmueble bajo la Matrícula FR 18-4471/6 (en adelante, \"EL INMUEBLE\").",
        "EL INMUEBLE tiene una superficie cubierta aproximada de ciento treinta y ocho metros cuadrados (138 m²) y se compone "
        "de recepción, tres (3) ambientes de trabajo, sala de reuniones, cocina, dos (2) baños y un depósito, con las "
        "instalaciones, artefactos y accesorios que se detallan en el Inventario que como Anexo I forma parte del presente."]))
    C.append(("Destino", [
        "EL INMUEBLE se destinará exclusivamente al funcionamiento de las oficinas administrativas y del estudio de diseño y "
        "comunicación de LA LOCATARIA, actividad que se encuentra habilitada en la zonificación correspondiente, quedando "
        "prohibido darle otro destino, aun en forma parcial o temporaria, incluido el de vivienda.",
        "La obtención de la habilitación comercial, si correspondiera, estará a cargo de LA LOCATARIA, comprometiéndose EL "
        "LOCADOR a suscribir la documentación que a tal efecto le sea requerida. La falta de obtención de la habilitación no "
        "eximirá a LA LOCATARIA del pago de los alquileres."]))
    C.append(("Plazo", [
        "El plazo de la locación es de treinta y seis (36) meses, contados a partir del 1 de marzo de 2024, venciendo en "
        "consecuencia el 28 de febrero de 2027, fecha en la cual LA LOCATARIA deberá restituir EL INMUEBLE libre de ocupantes "
        "y de cosas, sin necesidad de interpelación alguna.",
        "LAS PARTES podrán convenir la renovación del contrato con una anticipación no menor a noventa (90) días al vencimiento "
        "del plazo. El silencio de cualquiera de ellas no importará renovación tácita."]))
    C.append(("Precio", [
        f"El precio de la locación para el primer mes (marzo de 2024) se fija en la suma de {pesos(LEASE_FIRST_RENT)}. Los "
        "meses siguientes se abonarán con la actualización prevista en la cláusula siguiente.",
        "EL LOCADOR, en su carácter de Monotributista, emitirá por cada período una Factura \"C\" electrónica a nombre de LA "
        "LOCATARIA, que enviará por correo electrónico dentro de los primeros tres (3) días hábiles de cada mes."]))
    C.append(("Actualización del precio", [
        "Conforme lo autorizado por el artículo 1199 del Código Civil y Comercial de la Nación, con la redacción dada por el "
        "Decreto N° 70/2023, LAS PARTES acuerdan que el precio se actualizará mensualmente. El precio de cada mes resultará de "
        "aplicar al precio del mes anterior la última variación mensual del Índice de Precios al Consumidor (IPC), nivel "
        "general, publicada por el INDEC a la fecha de emisión de la factura.",
        "El resultado se redondeará a la unidad de mil de pesos más próxima. EL LOCADOR informará en cada factura el precio del "
        "mes anterior, la variación aplicada y el precio resultante.",
        "Si el IPC dejara de publicarse, se aplicará el índice que lo reemplace oficialmente. En ningún caso la aplicación del "
        "índice podrá dar como resultado una disminución del precio."]))
    C.append(("Forma y lugar de pago", [
        "El precio se abonará por mes adelantado, del primero (1) al diez (10) de cada mes, mediante transferencia a la cuenta "
        "de Mercado Pago de titularidad de EL LOCADOR, CVU 0000003100034740050112, o a la cuenta que EL LOCADOR indique en el "
        "futuro por escrito. El comprobante de la transferencia servirá de suficiente recibo.",
        "La recepción de pagos parciales o fuera de término no implicará novación ni renuncia a los intereses y derechos de EL "
        "LOCADOR."]))
    C.append(("Mora", [
        "La mora en el pago del alquiler se producirá en forma automática por el mero vencimiento del plazo, y devengará un "
        "interés punitorio del cero coma cinco por ciento (0,5%) diario sobre el importe adeudado, sin perjuicio del derecho "
        "de EL LOCADOR de solicitar el desalojo por falta de pago de dos (2) períodos consecutivos, previa intimación en los "
        "términos del artículo 1222 del Código Civil y Comercial de la Nación."]))
    C.append(("Depósito en garantía", [
        f"LA LOCATARIA entrega en este acto a EL LOCADOR la suma de {pesos(LEASE_FIRST_RENT)}, equivalente a un (1) mes de "
        "alquiler, en concepto de depósito en garantía, sirviendo el presente de suficiente recibo.",
        "El depósito será restituido a LA LOCATARIA al finalizar la locación, actualizado al valor del último mes de alquiler, "
        "una vez verificado el estado de EL INMUEBLE y la cancelación de los servicios, expensas e impuestos a cargo de LA "
        "LOCATARIA. EL LOCADOR podrá retener las sumas necesarias para cubrir deudas o reparaciones a cargo de LA LOCATARIA."]))
    C.append(("Garantía", [
        "En garantía del cumplimiento de todas las obligaciones asumidas por LA LOCATARIA, ésta contrata un seguro de caución "
        "por alquiler con Caución Austral Seguros S.A., póliza N° 01-118.442, a favor de EL LOCADOR, por un monto equivalente "
        "al total de los alquileres del plazo contractual, que deberá mantenerse vigente hasta la restitución de EL INMUEBLE.",
        "La póliza deberá actualizarse anualmente en función del precio vigente. La falta de renovación o de actualización de "
        "la póliza dentro de los treinta (30) días de requerida será causal de resolución del contrato."]))
    C.append(("Expensas, servicios e impuestos", [
        "Estarán a cargo de LA LOCATARIA: (a) las expensas ordinarias del consorcio; (b) los servicios de energía eléctrica, "
        "gas, agua, internet y telefonía, que deberá transferir a su nombre dentro de los treinta (30) días; y (c) la "
        "contribución de Alumbrado, Barrido y Limpieza (ABL).",
        "Estarán a cargo de EL LOCADOR: las expensas extraordinarias, el impuesto inmobiliario y cualquier tributo que grave la "
        "propiedad del inmueble.",
        "LA LOCATARIA deberá exhibir a EL LOCADOR, a su requerimiento, los comprobantes de pago de los conceptos a su cargo."]))
    C.append(("Estado del inmueble e inventario", [
        "LA LOCATARIA declara recibir EL INMUEBLE en buen estado de conservación, pintado a nuevo, con todas sus instalaciones "
        "funcionando y con los artefactos y accesorios detallados en el Anexo I, en el estado allí descripto, y se obliga a "
        "restituirlo en las mismas condiciones, salvo el desgaste producido por el buen uso y el transcurso del tiempo."]))
    C.append(("Mejoras y modificaciones", [
        "LA LOCATARIA no podrá realizar modificaciones estructurales ni mejoras que alteren la distribución de los ambientes sin "
        "la conformidad previa y escrita de EL LOCADOR. Quedan autorizadas desde ya la instalación de mobiliario, cableado de "
        "datos, iluminación adicional y cartelería interior, siempre que se retiren al finalizar la locación reparando los "
        "daños que se ocasionen.",
        "Las mejoras que LA LOCATARIA realice, aun autorizadas, quedarán en beneficio de EL INMUEBLE sin derecho a "
        "indemnización alguna, salvo pacto escrito en contrario."]))
    C.append(("Conservación y reparaciones", [
        "LA LOCATARIA tendrá a su cargo las reparaciones derivadas del uso ordinario (artefactos de iluminación, cerraduras, "
        "canillas, burletes, pintura interior) y las que se originen en su culpa o en la de sus dependientes o visitantes.",
        "EL LOCADOR tendrá a su cargo las reparaciones necesarias para mantener EL INMUEBLE en condiciones de ser usado para el "
        "destino pactado, incluidas las que afecten la estructura, las cañerías embutidas, la impermeabilización y las "
        "instalaciones generales. LA LOCATARIA deberá comunicar por escrito cualquier desperfecto dentro de las cuarenta y "
        "ocho (48) horas de advertido."]))
    C.append(("Prohibiciones", [
        "Queda prohibido a LA LOCATARIA: (a) ceder el contrato o subarrendar EL INMUEBLE, total o parcialmente, aun a título "
        "gratuito; (b) introducir materiales inflamables, explosivos o peligrosos; (c) realizar actividades que perturben la "
        "tranquilidad de los demás ocupantes del edificio; y (d) incumplir el reglamento de copropiedad, cuya copia declara "
        "recibir.",
        "No se considerará subarriendo la permanencia en EL INMUEBLE de clientes, proveedores o colaboradores de LA LOCATARIA en "
        "el marco de su actividad habitual."]))
    C.append(("Seguros", [
        "LA LOCATARIA contratará y mantendrá vigente durante toda la locación un seguro integral de comercio que cubra "
        "incendio de contenido, responsabilidad civil frente a terceros y daños por agua, por un monto no inferior a cincuenta "
        "millones de pesos ($ 50.000.000), actualizable anualmente."]))
    C.append(("Inspección", [
        "EL LOCADOR o quien éste designe podrá visitar EL INMUEBLE una (1) vez por trimestre, en días hábiles y horario de "
        "oficina, previo aviso con cuarenta y ocho (48) horas de anticipación, para verificar su estado. Durante los últimos "
        "tres (3) meses de la locación, LA LOCATARIA deberá permitir la visita de interesados dos (2) días por semana."]))
    C.append(("Rescisión anticipada", [
        "LA LOCATARIA podrá rescindir anticipadamente el contrato una vez transcurridos seis (6) meses desde su inicio, "
        "notificando su decisión a EL LOCADOR en forma fehaciente con una anticipación no menor a sesenta (60) días.",
        "En tal caso, LA LOCATARIA abonará a EL LOCADOR, en concepto de indemnización, una suma equivalente a un mes y medio (1,5) "
        "de alquiler si la rescisión se produce durante el primer año de la locación, y a un (1) mes de alquiler si se produce "
        "con posterioridad."]))
    C.append(("Restitución", [
        "Al vencimiento del plazo o a la extinción del contrato por cualquier causa, LA LOCATARIA deberá restituir EL INMUEBLE "
        "libre de ocupantes y de cosas, con las llaves y en el estado indicado en la cláusula Décimo Primera, labrándose el acta "
        "respectiva.",
        "Por cada día de demora en la restitución, LA LOCATARIA abonará, en concepto de cláusula penal, una suma equivalente al "
        "tres por ciento (3%) del último alquiler mensual, sin perjuicio del precio correspondiente al período de ocupación."]))
    C.append(("Domicilios y notificaciones", [
        "LAS PARTES constituyen domicilios especiales en los indicados en el encabezamiento —EL LOCADOR en Charcas 4418, 6° B, y "
        "LA LOCATARIA en EL INMUEBLE—, donde serán válidas todas las notificaciones. Asimismo, LAS PARTES aceptan como válidas "
        "las comunicaciones cursadas a los correos electrónicos raul.benegas@gmail.com y administracion@brotesur.com.ar, en los "
        "términos del artículo 75 del Código Civil y Comercial de la Nación, salvo para la notificación de la rescisión."]))
    C.append(("Impuesto de sellos", [
        "El impuesto de sellos que corresponda por la celebración del presente será soportado por LAS PARTES en partes iguales."]))
    C.append(("Jurisdicción", [
        "Para cualquier controversia derivada del presente, LAS PARTES se someten a la jurisdicción de los Tribunales Nacionales "
        "en lo Civil de la Ciudad Autónoma de Buenos Aires, con renuncia a cualquier otro fuero o jurisdicción."]))
    for i, (t, ps) in enumerate(C, 1):
        clause(story, i, t, ps)
    story.append(Spacer(1, 3 * mm))
    story.append(J("En prueba de conformidad, se firman tres (3) ejemplares de un mismo tenor y a un solo efecto —uno para cada "
                   "parte y otro para el pago del impuesto de sellos— en el lugar y fecha indicados en el encabezamiento."))
    left = [D.Signature("lease-loc", w=48 * mm, h_=14 * mm, color="#202020"), J("______________________________", "n"),
            J("<b>EL LOCADOR</b><br/>Firma<br/>Aclaración: Raúl Benegas<br/>DNI: 34.740.050", "t")]
    right = [D.Signature("lease-bs", w=48 * mm, h_=14 * mm), J("______________________________", "n"),
             J(f"<b>LA LOCATARIA</b><br/>Firma<br/>Aclaración: Valeria Ponce<br/>DNI: {VALERIA_DNI}<br/>Carácter: Socia gerente<br/>"
               "BROTE SUR COMUNICACIÓN S.R.L.", "t"),
             D.Stamp(STAMP_BS, seed="lease-st", w=58 * mm, h_=17 * mm, color="#2B3A8C")]
    t = Table([[left, right]], colWidths=[83 * mm, 83 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    story.append(KeepTogether([Spacer(1, 6 * mm), t]))
    # Anexo I inventory
    story += [PageBreak(), J("ANEXO I<br/>INVENTARIO Y ESTADO DEL INMUEBLE<br/>Gorriti 4870, 2° piso, UF 6", "ah")]
    inv = [["Ambiente", "Elementos", "Estado"],
           ["Recepción (14 m²)", "Puerta de acceso blindada con cerradura de doble paleta (3 llaves); portero eléctrico con "
            "frente de calle; 2 artefactos de iluminación LED de embutir; piso de porcelanato 60×60.", "Muy bueno"],
           ["Ambiente de trabajo 1 (32 m²)", "4 artefactos LED de embutir; 2 equipos de aire acondicionado split frío/calor "
            "4.500 frigorías (marca y número de serie según constancia adjunta); 6 tomacorrientes dobles; persiana de aluminio.",
            "Muy bueno"],
           ["Ambiente de trabajo 2 (26 m²)", "3 artefactos LED; 1 equipo split 3.000 frigorías; 4 tomacorrientes dobles; "
            "cortina roller blackout.", "Bueno"],
           ["Ambiente de trabajo 3 (18 m²)", "2 artefactos LED; 1 equipo split 2.250 frigorías; 3 tomacorrientes dobles.",
            "Bueno"],
           ["Sala de reuniones (16 m²)", "Puerta vidriada; 2 artefactos LED colgantes; 1 equipo split 2.250 frigorías; "
            "soporte de pared para pantalla.", "Muy bueno"],
           ["Cocina (9 m²)", "Mesada de granito con bacha simple y grifería monocomando; anafe eléctrico de 2 hornallas; "
            "termotanque eléctrico de 50 litros; alacena y bajo mesada de melamina.", "Bueno (alacena con bisagra floja)"],
           ["Baño 1", "Inodoro con mochila; lavatorio con pie; grifería; espejo; extractor.", "Muy bueno"],
           ["Baño 2", "Inodoro con mochila; lavatorio de colgar; grifería; espejo.", "Bueno (azulejo partido junto al lavatorio)"],
           ["Depósito (5 m²)", "Estantería metálica amurada de 5 estantes; 1 artefacto LED.", "Bueno"],
           ["General", "Pintura látex blanca a nuevo en todos los ambientes; tablero eléctrico con disyuntor y 8 térmicas; "
            "cableado de red categoría 6 con rack de pared; 2 matafuegos ABC de 5 kg con carga vigente hasta 11/2024.",
            "Muy bueno"],
           ["Llaves entregadas", "3 llaves de la puerta de acceso a la unidad; 2 llaves del edificio; 2 llaves del depósito; "
            "2 controles remotos del portón de servicio.", "—"]]
    story.append(grid(inv, [38 * mm, 94 * mm, 34 * mm]))
    story.append(Spacer(1, 4 * mm))
    story.append(J("Lecturas de medidores al 1 de marzo de 2024: energía eléctrica 048.221 kWh; agua (medidor general del "
                   "edificio, sin medición individual). LAS PARTES dejan constancia de haber verificado conjuntamente el "
                   "estado de EL INMUEBLE y su conformidad con el presente inventario."))
    return story


# ================================================================== Kunan NDA (Kunan's template)
def nda_story():
    story = [J("ACUERDO DE CONFIDENCIALIDAD Y NO DIVULGACIÓN", "tit"), J("Proyecto \"Lanzamiento app Kunan\"", "sub")]
    story.append(J(
        "Entre <b>KUNAN TECH S.A.S.</b>, CUIT 30-92252632-6, con domicilio en Av. Hipólito Yrigoyen 146, piso 9, ciudad de "
        "Córdoba, inscripta en la Inspección de Personas Jurídicas de la Provincia de Córdoba bajo la Matrícula N° 31.207-A, "
        "representada en este acto por Bruno Salvatierra, DNI " + dni("Bruno Salvatierra") + ", en su carácter de apoderado "
        "(en adelante, \"KUNAN\" o la \"Parte Reveladora\"); y <b>BROTE SUR COMUNICACIÓN S.R.L.</b>, CUIT " + CUIT + ", con "
        "domicilio en Gorriti 4870, 2° piso, Ciudad Autónoma de Buenos Aires, representada en este acto por Julieta Sosa, DNI "
        + dni("Julieta Sosa") + ", en su carácter de apoderada conforme poder especial otorgado por escritura N° 45 del 3 de "
        "febrero de 2023 (en adelante, la \"Agencia\" o la \"Parte Receptora\"), se celebra el presente acuerdo de "
        "confidencialidad (el \"Acuerdo\"):"))
    story.append(J("<b>ANTECEDENTES.</b> KUNAN se encuentra desarrollando una aplicación móvil cuyo lanzamiento comercial está "
                   "previsto para el segundo semestre de 2026, y ha solicitado a la Agencia el desarrollo de la identidad de "
                   "marca y de la campaña de lanzamiento (el \"Proyecto\"). Para ello, KUNAN deberá compartir con la Agencia "
                   "información sensible sobre el producto, su modelo de negocio, sus usuarios y su financiamiento."))
    C = [("Información Confidencial", [
        "Se considera Información Confidencial toda información, en cualquier soporte, que KUNAN revele a la Agencia con motivo "
        "del Proyecto, incluyendo: (a) funcionalidades, diseño, código, prototipos y hoja de ruta de la aplicación; (b) "
        "nombre comercial, marcas en trámite y fecha de lanzamiento; (c) métricas de usuarios de la versión de prueba; (d) "
        "modelo de negocio, precios y proyecciones financieras; y (e) la existencia, las condiciones y los inversores de su "
        "ronda de financiamiento en curso.",
        "La Información Confidencial comprende también los análisis, notas y materiales que la Agencia elabore a partir de "
        "ella."]),
         ("Obligaciones de la Parte Receptora", [
        "La Agencia se obliga a: (a) utilizar la Información Confidencial exclusivamente para el Proyecto; (b) no revelarla a "
        "terceros sin autorización previa y escrita de KUNAN; (c) limitar el acceso a los integrantes de su equipo que "
        "necesiten conocerla, informándoles de su carácter confidencial; (d) no realizar copias salvo las estrictamente "
        "necesarias; y (e) almacenarla en entornos con control de acceso.",
        "La Agencia será responsable por el incumplimiento del presente Acuerdo por parte de sus empleados, colaboradores y "
        "subcontratistas."]),
         ("Excepciones", [
        "No será Información Confidencial la que: (a) sea de dominio público sin culpa de la Agencia; (b) la Agencia conociera "
        "legítimamente con anterioridad; (c) sea desarrollada en forma independiente por la Agencia; o (d) deba revelarse por "
        "orden judicial o de autoridad competente, en cuyo caso la Agencia notificará inmediatamente a KUNAN y revelará "
        "únicamente la información estrictamente requerida."]),
         ("Comunicación pública y portfolio", [
        "La Agencia no hará referencia pública al Proyecto, ni incluirá a KUNAN o a sus piezas en su portfolio, hasta que KUNAN "
        "haya anunciado públicamente el lanzamiento de la aplicación. Con posterioridad, la Agencia podrá exhibir las piezas "
        "publicadas, sin revelar Información Confidencial."]),
         ("Devolución y destrucción", [
        "A la finalización del Proyecto o a requerimiento de KUNAN, la Agencia devolverá o destruirá la Información Confidencial "
        "dentro de los diez (10) días hábiles y lo confirmará por escrito, pudiendo conservar una copia de los entregables "
        "finales y de la correspondencia comercial."]),
         ("Plazo", [
        "El presente Acuerdo entrará en vigencia en la fecha de su firma y se mantendrá vigente por dos (2) años. Las "
        "obligaciones de confidencialidad respecto de la información relativa al financiamiento de KUNAN subsistirán por tres "
        "(3) años desde la firma."]),
         ("Ausencia de licencia", [
        "Nada de lo dispuesto en el presente Acuerdo otorga a la Agencia licencia o derecho alguno sobre la Información "
        "Confidencial ni sobre los derechos de propiedad intelectual de KUNAN. Las condiciones comerciales del Proyecto se "
        "rigen por la propuesta aceptada por KUNAN, que no se ve modificada por el presente."]),
         ("Incumplimiento", [
        "El incumplimiento del presente Acuerdo facultará a KUNAN a reclamar los daños y perjuicios que acredite, y a solicitar "
        "las medidas cautelares necesarias para hacer cesar la divulgación."]),
         ("Ley aplicable y jurisdicción", [
        "El presente Acuerdo se rige por las leyes de la República Argentina. Para cualquier controversia, las partes se someten "
        "a los Tribunales Ordinarios de la ciudad de Córdoba, con renuncia a cualquier otro fuero o jurisdicción."])]
    for i, (t, ps) in enumerate(C, 1):
        clause(story, i, t, ps)
    story.append(J("Se firman dos (2) ejemplares de un mismo tenor, en Córdoba y en la Ciudad Autónoma de Buenos Aires, el 1 de "
                   "junio de 2026."))
    left = [D.Signature("nda-k", w=46 * mm, h_=14 * mm, color="#202020"), J("______________________________", "n"),
            J(f"<b>Por KUNAN TECH S.A.S.</b><br/>Bruno Salvatierra — Apoderado (CFO)<br/>DNI {dni('Bruno Salvatierra')}", "t")]
    right = [D.Signature("nda-b", w=46 * mm, h_=14 * mm), J("______________________________", "n"),
             J(f"<b>Por BROTE SUR COMUNICACIÓN S.R.L.</b><br/>Julieta Sosa — Apoderada<br/>DNI {dni('Julieta Sosa')}", "t")]
    t = Table([[left, right]], colWidths=[83 * mm, 83 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    story.append(KeepTogether([Spacer(1, 6 * mm), t]))
    return story


def _kunan_page(c, doc):
    w, h = D.A4
    c.setFillColor(colors.HexColor("#4B2BB5"))
    c.circle(27 * mm, h - 14 * mm, 3.2 * mm, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#222222"))
    c.setFont("Helvetica-Bold", 11)
    c.drawString(32 * mm, h - 15.5 * mm, "kunan")
    c.setFont("Helvetica", 7)
    c.drawRightString(w - 22 * mm, h - 15 * mm, "Kunan Tech S.A.S. · Legal · Modelo NDA unilateral v3.2")


# ================================================================== Ombú termination letter
def ombu_story():
    S3 = D.styles(10.5, "Times")
    story = [Spacer(1, 6 * mm), D.P("Avellaneda, 25 de junio de 2026", "r", S3), Spacer(1, 6 * mm),
             D.P("Señores\nBROTE SUR COMUNICACIÓN S.R.L.\nGorriti 4870, 2° piso - CABA\nAt. Sra. Valeria Ponce / Sr. Facundo "
                 "Romero\nPresente", "n", S3), Spacer(1, 6 * mm),
             D.P("Ref.: Contrato de locación de servicios N° CT-R4-2022 — Comunicación de rescisión sin causa", "b", S3),
             Spacer(1, 4 * mm)]
    paras = [
        "De nuestra mayor consideración:",
        "Por medio de la presente, y conforme lo previsto en la cláusula Vigésimo Primera, punto 21.1, del contrato de la "
        "referencia, suscripto el 20 de abril de 2022, les comunicamos nuestra decisión de rescindir sin causa el servicio "
        "mensual de comunicación y redes sociales, con el preaviso de treinta (30) días allí establecido.",
        "En consecuencia, el último mes de prestación del servicio y de facturación del abono será julio de 2026, inclusive. "
        "A partir del 1 de agosto de 2026 no deberá emitirse factura alguna por el abono.",
        "La decisión responde exclusivamente a la reducción del presupuesto de marketing dispuesta por el Directorio para el "
        "segundo semestre, y no a la calidad del trabajo realizado, que valoramos especialmente durante estos cuatro años.",
        "Les solicitamos, conforme la cláusula Vigésimo Segunda del contrato: (i) la entrega de los archivos finales y "
        "editables de las piezas publicadas durante los últimos doce meses, incluidas las plantillas del newsletter; (ii) el "
        "detalle de los usuarios y permisos administrados por ustedes en nuestras cuentas, y la remoción de dichos accesos al "
        "31 de julio de 2026; y (iii) la remisión de la última factura y del estado de cuenta a administracion@ferreteriaombu"
        ".com.ar.",
        "Quedamos a disposición para coordinar la transición con nuestro equipo interno. Agradecemos el acompañamiento de "
        "estos años.",
        "Sin otro particular, saludamos a ustedes muy atentamente."]
    for t in paras:
        story.append(D.P(t, "j", S3))
    story += [Spacer(1, 8 * mm), D.Signature("ombu-baja", w=50 * mm, h_=15 * mm, color="#1A1A1A"),
              D.P("Héctor Gaitán\nGerente Comercial y apoderado\nFERRETERÍA INDUSTRIAL OMBÚ S.A.", "n", S3),
              Spacer(1, 10 * mm)]
    rec = Table([[D.Stamp(["RECIBIDO", "26 JUN 2026", "BROTE SUR COMUNICACIÓN"], seed="ombu-rec", w=56 * mm, h_=19 * mm,
                          color="#2B3A8C"),
                  D.Signature("ombu-rec-firma", w=30 * mm, h_=11 * mm, strokes=1)]], colWidths=[62 * mm, 40 * mm])
    rec.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    rec.hAlign = "RIGHT"
    story.append(rec)
    return story


def _ombu_page(c, doc):
    w, h = D.A4
    c.setFillColor(colors.HexColor("#B3261E"))
    c.rect(22 * mm, h - 24 * mm, 9 * mm, 9 * mm, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 9)
    c.drawCentredString(26.5 * mm, h - 21 * mm, "O")
    c.setFillColor(colors.HexColor("#222222"))
    c.setFont("Helvetica-Bold", 12)
    c.drawString(34 * mm, h - 19 * mm, D.safe("FERRETERÍA INDUSTRIAL OMBÚ S.A."))
    c.setFont("Helvetica", 7.5)
    c.drawString(34 * mm, h - 23.5 * mm, D.safe("Herramientas · Insumos industriales · Fijaciones   |   Av. Mitre 2245 - "
                                                "B1870 Avellaneda - Buenos Aires   |   www.ferreteriaombu.com.ar"))
    c.setStrokeColor(colors.HexColor("#B3261E"))
    c.setLineWidth(1)
    c.line(22 * mm, h - 27 * mm, w - 22 * mm, h - 27 * mm)
    c.setFont("Helvetica", 6.5)
    c.setFillColor(colors.HexColor("#666666"))
    c.drawCentredString(w / 2, 14 * mm, "CUIT 30-60641367-6 · IVA Responsable Inscripto · Tel. (011) 4201-7730")


# ================================================================== Northfield MSA (Northfield's template, e-signed)
def _en_styles():
    E = D.styles(9.6, "Helvetica")
    E["j"] = ParagraphStyle("ej", parent=E["j"], fontSize=9.6, leading=13, spaceAfter=4.5, alignment=TA_JUSTIFY)
    E["li"] = ParagraphStyle("eli", parent=E["j"], leftIndent=9 * mm, firstLineIndent=-5 * mm, spaceAfter=2.5)
    E["cl"] = ParagraphStyle("ecl", parent=E["j"], fontName="Helvetica-Bold", spaceBefore=6, spaceAfter=3, keepWithNext=1)
    E["tit"] = ParagraphStyle("etit", parent=E["j"], fontName="Helvetica-Bold", fontSize=15, leading=19, alignment=TA_CENTER)
    E["sub"] = ParagraphStyle("esub", parent=E["j"], alignment=TA_CENTER, spaceAfter=10, textColor=colors.HexColor("#555555"))
    E["t"] = ParagraphStyle("et", parent=E["n"], fontSize=8.6, leading=10.8)
    return E


E = _en_styles()


def JE(text, style="j"):
    return D.P(text, style, E, markup=True)


def msa_story():
    st = [JE("MASTER SERVICES AGREEMENT", "tit"),
          JE("Creative &amp; Content Services — Agreement No. NOC-MSA-2025-014", "sub")]
    st.append(JE(
        "This Master Services Agreement (the \"<b>Agreement</b>\") is entered into as of May 20, 2025 (the \"<b>Effective "
        "Date</b>\") by and between <b>Northfield Outdoor Co.</b>, a Colorado corporation (EIN 84-3176502), with its principal "
        "place of business at 1650 Wynkoop St, Suite 300, Denver, CO 80202, USA (\"<b>Northfield</b>\"), and <b>Brote Sur "
        "Comunicación S.R.L.</b>, a limited liability company organized under the laws of the Argentine Republic (CUIT "
        + CUIT + "), with its registered office at Gorriti 4870, 2nd floor, C1414 Buenos Aires, Argentina (\"<b>Agency</b>\"). "
        "Northfield and Agency are each a \"<b>Party</b>\" and together the \"<b>Parties</b>\"."))
    st.append(JE("<b>Background.</b> Northfield designs and sells outdoor apparel and equipment in the United States and "
                 "Canada. Agency provides design, branding and content production services. Northfield wishes to engage "
                 "Agency from time to time on a project basis, and the Parties wish to set out the terms that will govern "
                 "every such engagement."))
    secs = [
        ("Definitions", [
            "\"<b>Deliverables</b>\" means all materials that Agency creates and delivers to Northfield under a SOW, including "
            "designs, layouts, photographs, videos, copy and production files.",
            "\"<b>SOW</b>\" means a statement of work executed by both Parties that references this Agreement and describes "
            "the services, Deliverables, schedule and fees for a particular project.",
            "\"<b>Pre-Existing Materials</b>\" means materials owned or licensed by Agency before the applicable SOW, "
            "including templates, tools, know-how and stock assets.",
            "\"<b>Confidential Information</b>\" has the meaning set out in Section 9."]),
        ("Services and Statements of Work", [
            "Agency will perform the services described in each SOW (the \"<b>Services</b>\") in a professional and "
            "workmanlike manner, consistent with generally accepted industry standards.",
            "Each SOW is governed by this Agreement. In case of conflict, this Agreement prevails unless the SOW expressly "
            "states that a specific provision of the Agreement is modified for that SOW only.",
            "Northfield is not obligated to issue any minimum number of SOWs, and Agency is not obligated to accept any SOW."]),
        ("Change Orders", [
            "Either Party may request changes to the scope, schedule or Deliverables of a SOW. No change is binding until "
            "documented in a written change order signed by both Parties, stating its impact on fees and schedule. Email "
            "confirmation by the Northfield project lead identified in the SOW is sufficient for changes that do not "
            "increase the fees by more than ten percent (10%)."]),
        ("Fees, Invoicing and Payment", [
            "Northfield will pay the fees set out in each SOW. All fees are stated and payable in United States dollars "
            "(USD).",
            "Unless otherwise stated in the SOW, Agency will invoice one hundred percent (100%) of the SOW fees upon delivery "
            "of the final Deliverables. Northfield acknowledges that Agency will issue its invoices as Argentine electronic "
            "export invoices (\"Factura E\") in USD.",
            "Northfield will pay each undisputed invoice within forty-five (45) days of the invoice date by international wire "
            "transfer to the bank account indicated in the invoice. Each Party bears its own bank charges; intermediary bank "
            "fees, if any, will be borne by Northfield so that Agency receives the full invoiced amount.",
            "Northfield must notify Agency in writing of any disputed amount within fifteen (15) days of receipt of the "
            "invoice, stating the reasons in reasonable detail, and must pay the undisputed portion when due.",
            "Late payments bear interest at the lesser of one percent (1%) per month or the maximum rate permitted by law."]),
        ("Taxes", [
            "Fees are exclusive of taxes. Each Party is responsible for its own income taxes. The Parties understand that the "
            "Services are exported services rendered from Argentina, and Northfield will not withhold any taxes from payments "
            "unless required by applicable U.S. law, in which case it will provide Agency with the official receipts."]),
        ("Expenses", [
            "Northfield will reimburse reasonable out-of-pocket expenses (such as stock licenses, fonts or courier) only if "
            "pre-approved in writing and supported by receipts. Agency will invoice approved expenses at cost, without markup."]),
        ("Acceptance", [
            "Northfield will review each Deliverable within five (5) business days of delivery and either accept it or "
            "provide a written description of any non-conformity with the SOW. Agency will correct non-conformities at no "
            "additional cost and re-deliver. A Deliverable is deemed accepted if Northfield does not reject it within the "
            "review period or uses it in production."]),
        ("Intellectual Property", [
            "Upon Northfield's payment in full of the fees under the applicable SOW, Agency assigns to Northfield all right, "
            "title and interest, including copyright, in and to the final Deliverables, excluding Pre-Existing Materials and "
            "third-party materials.",
            "Agency grants Northfield a perpetual, worldwide, royalty-free, non-exclusive license to use any Pre-Existing "
            "Materials incorporated in the Deliverables, solely as part of the Deliverables.",
            "Third-party materials (stock images, fonts, music) are licensed under their own terms, which Agency will "
            "identify in the delivery notes.",
            "Agency may display published Deliverables in its portfolio and on its website after Northfield's public "
            "release, unless Northfield objects in writing."]),
        ("Confidentiality", [
            "\"Confidential Information\" means non-public information disclosed by one Party to the other in connection with "
            "this Agreement, including product plans, collections, pricing, launch dates and customer data.",
            "The receiving Party will use the Confidential Information only to perform this Agreement, will not disclose it "
            "except to its personnel and contractors who need to know it and are bound by similar obligations, and will "
            "protect it with at least reasonable care.",
            "These obligations do not apply to information that is or becomes public through no fault of the receiving "
            "Party, was lawfully known to it before disclosure, is independently developed, or must be disclosed by law. "
            "They survive for three (3) years after termination of this Agreement."]),
        ("Data Protection", [
            "Agency does not expect to process personal data of Northfield customers. If a SOW requires it, the Parties will "
            "agree on a data processing addendum before any personal data is shared."]),
        ("Warranties", [
            "Agency warrants that (a) the Services will be performed in accordance with the SOW; (b) to its knowledge, the "
            "Deliverables (excluding materials provided by Northfield) will not infringe third-party intellectual property "
            "rights; and (c) it has the right to enter into this Agreement.",
            "EXCEPT AS EXPRESSLY STATED IN THIS AGREEMENT, NEITHER PARTY MAKES ANY OTHER WARRANTY, EXPRESS OR IMPLIED, "
            "INCLUDING ANY WARRANTY OF MERCHANTABILITY OR FITNESS FOR A PARTICULAR PURPOSE."]),
        ("Indemnification", [
            "Agency will defend and indemnify Northfield against third-party claims alleging that the Deliverables infringe "
            "such third party's intellectual property rights, except to the extent the claim arises from materials or "
            "instructions provided by Northfield. Northfield will defend and indemnify Agency against third-party claims "
            "arising from materials provided by Northfield or from Northfield's products."]),
        ("Limitation of Liability", [
            "EXCEPT FOR BREACH OF CONFIDENTIALITY OR INDEMNIFICATION OBLIGATIONS, NEITHER PARTY WILL BE LIABLE FOR INDIRECT, "
            "INCIDENTAL, CONSEQUENTIAL OR PUNITIVE DAMAGES, AND EACH PARTY'S TOTAL LIABILITY UNDER THIS AGREEMENT WILL NOT "
            "EXCEED THE FEES PAID OR PAYABLE UNDER THIS AGREEMENT IN THE TWELVE (12) MONTHS PRECEDING THE CLAIM."]),
        ("Independent Contractor", [
            "Agency is an independent contractor. Nothing in this Agreement creates an employment, partnership, joint venture "
            "or agency relationship. Agency is solely responsible for its personnel, including their compensation, taxes and "
            "social security contributions."]),
        ("Non-Solicitation", [
            "During the term and for twelve (12) months thereafter, neither Party will directly solicit for employment any "
            "employee of the other Party who was involved in the Services, without the other Party's written consent. "
            "General job postings are not solicitation."]),
        ("Term and Termination", [
            "This Agreement starts on the Effective Date and continues until terminated by either Party upon thirty (30) "
            "days' written notice. Termination of this Agreement does not terminate any SOW in progress, which will continue "
            "to be governed by this Agreement until completed, unless terminated under Section 16.2.",
            "Either Party may terminate a SOW for material breach not cured within fifteen (15) days of written notice. If "
            "Northfield terminates a SOW for convenience, it will pay Agency for Services performed up to the termination "
            "date, pro rata to the Deliverables completed, plus non-cancellable expenses."]),
        ("Force Majeure", [
            "Neither Party is liable for delays caused by events beyond its reasonable control, including natural disasters, "
            "epidemics, governmental action, power or internet outages and labor disputes not involving its own personnel, "
            "provided it gives prompt notice and uses reasonable efforts to resume performance. Payment obligations are not "
            "excused by force majeure."]),
        ("Notices", [
            "Notices under this Agreement must be in writing and sent by email with confirmation of receipt, or by "
            "internationally recognized courier, to: Northfield — Attn: Creative Director, megan@northfieldoutdoor.com, with a "
            "copy to legal@northfieldoutdoor.com; Agency — Attn: Valeria Ponce, valeria@brotesur.com.ar. Invoices will be "
            "sent to ap@northfieldoutdoor.com."]),
        ("Assignment and Subcontracting", [
            "Neither Party may assign this Agreement without the other Party's prior written consent, except to a successor "
            "in a merger or sale of substantially all of its assets. Agency may use freelance subcontractors, remaining "
            "responsible for their performance and confidentiality."]),
        ("Governing Law and Venue", [
            "This Agreement is governed by the laws of the State of Colorado, without regard to its conflict-of-law rules. "
            "The state and federal courts located in Denver, Colorado, will have exclusive jurisdiction over any dispute, and "
            "each Party consents to their personal jurisdiction. The United Nations Convention on Contracts for the "
            "International Sale of Goods does not apply."]),
        ("Miscellaneous", [
            "This Agreement, together with its SOWs, is the entire agreement between the Parties on its subject matter and "
            "supersedes all prior proposals and understandings. Amendments must be in writing and signed by both Parties. If "
            "any provision is held unenforceable, the remainder will continue in effect. No waiver is effective unless in "
            "writing.",
            "This Agreement may be executed electronically and in counterparts, each of which is an original and all of "
            "which together are one instrument. The English version of this Agreement controls."]),
    ]
    for i, (t, ps) in enumerate(secs, 1):
        st.append(CondPageBreak(26 * mm))
        st.append(JE(f"{i}. {t.upper()}", "cl"))
        for k, p in enumerate(ps, 1):
            st.append(JE(f"{i}.{k} {p}"))
    st.append(Spacer(1, 4 * mm))
    st.append(JE("IN WITNESS WHEREOF, the Parties have executed this Agreement as of the Effective Date."))
    st.append(_esig_table("msa"))
    # Exhibit A: SOW No. 1
    st += [PageBreak(), JE("EXHIBIT A — STATEMENT OF WORK No. 1", "tit"),
           JE("Spring catalog design &amp; social assets — under Master Services Agreement NOC-MSA-2025-014", "sub")]
    rows = [["Item", "Detail"],
            ["SOW reference", "NOC-SOW-2025-031 (Agency project P-25-06)"],
            ["Northfield project lead", "Megan Holloway, Creative Director — megan@northfieldoutdoor.com"],
            ["Agency project lead", "Julieta Sosa, Account Director — julieta@brotesur.com.ar"],
            ["Start date", "May 21, 2025"],
            ["Final delivery date", "June 30, 2025"],
            ["Fees", "USD 18,000.00 (eighteen thousand US dollars), fixed fee"],
            ["Invoicing", "100% upon delivery of final Deliverables (Argentine export invoice, \"Factura E\")"],
            ["Payment terms", "Net 45 days from invoice date, by international wire transfer"]]
    st.append(_en_grid(rows, [45 * mm, 121 * mm]))
    st.append(Spacer(1, 4 * mm))
    st.append(JE("<b>1. Scope.</b> Agency will design the Spring 2025 digital catalog and a set of social media assets for the "
                 "Spring collection launch, based on product photography, copy deck and brand guidelines provided by "
                 "Northfield."))
    rows = [["#", "Deliverable", "Specifications", "Qty"],
            ["1", "Digital catalog", "Up to 48 pages, 8.5 × 11 in, interactive PDF with product links; print-ready version "
             "with 0.125 in bleed", "1"],
            ["2", "Catalog cover concepts", "Three (3) initial concepts; one selected for development", "3"],
            ["3", "Social static posts", "1080 × 1350 px, from catalog photography, with copy adaptation", "24"],
            ["4", "Stories / vertical assets", "1080 × 1920 px, animated (up to 6 s) or static", "18"],
            ["5", "Email headers", "600 px wide, for three (3) launch emails", "3"],
            ["6", "Production files", "Packaged InDesign and layered source files, fonts list, links", "1 set"]]
    st.append(_en_grid(rows, [8 * mm, 40 * mm, 102 * mm, 16 * mm]))
    st.append(Spacer(1, 4 * mm))
    st.append(JE("<b>2. Schedule.</b>"))
    rows = [["Milestone", "Date"],
            ["Kick-off call and asset handover", "May 21, 2025"],
            ["Cover concepts and catalog layout system", "May 30, 2025"],
            ["Catalog first full draft (round 1)", "June 11, 2025"],
            ["Catalog round 2 and social assets round 1", "June 20, 2025"],
            ["Final files (catalog, social, email headers)", "June 30, 2025"]]
    st.append(_en_grid(rows, [110 * mm, 56 * mm]))
    st.append(Spacer(1, 4 * mm))
    st.append(JE("<b>3. Revisions.</b> The fee includes two (2) rounds of consolidated revisions per Deliverable. Additional "
                 "rounds will be billed at USD 45 per design hour, subject to a change order under Section 3 of the "
                 "Agreement."))
    st.append(JE("<b>4. Northfield responsibilities.</b> Provide final product photography, approved copy deck, price list "
                 "and SKU links by May 23, 2025, and consolidate feedback from its stakeholders into a single document per "
                 "round. Delays in these inputs will shift the schedule accordingly."))
    st.append(JE("<b>5. Assumptions.</b> No photo retouching beyond basic color correction and clipping is included. Stock "
                 "imagery, if needed, will be purchased by Northfield or reimbursed as an approved expense."))
    st.append(Spacer(1, 3 * mm))
    st.append(_esig_table("sow1"))
    return st


def _en_grid(rows, widths):
    st_n = ParagraphStyle("en", parent=E["t"])
    st_b = ParagraphStyle("eb", parent=st_n, fontName="Helvetica-Bold")
    data = [[D.P(str(c), st_b if i == 0 else st_n, markup=True) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9AA5A0")),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E3ECE7")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 2.5),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return t


ESIG = {"msa": (("Megan Holloway", "Creative Director", "May 20, 2025 11:42 AM MDT"),
                ("Valeria Ponce", "Managing Partner", "May 20, 2025 03:15 PM ART")),
        "sow1": (("Megan Holloway", "Creative Director", "May 20, 2025 11:44 AM MDT"),
                 ("Julieta Sosa", "Account Director", "May 20, 2025 03:18 PM ART"))}


def _esig_table(key):
    (n1, t1, d1), (n2, t2, d2) = ESIG[key]

    def cell(party, name, title, when, seed, color):
        return [JE(f"<b>{party}</b>", "t"), D.Signature(seed, w=44 * mm, h_=12 * mm, color=color),
                JE(f"Name: {name}<br/>Title: {title}<br/>Signed electronically: {when}<br/>"
                   f"Signature ID: {D.h('esig', key, name, n=8).upper()}", "t")]
    t = Table([[cell("NORTHFIELD OUTDOOR CO.", n1, t1, d1, key + "nf", "#0B2E6B"),
                cell("BROTE SUR COMUNICACIÓN S.R.L.", n2, t2, d2, key + "bs", "#0B2E6B")]], colWidths=[83 * mm, 83 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (0, 0), (0, 0), 0.4, colors.HexColor("#9AA5A0")),
                           ("BOX", (1, 0), (1, 0), 0.4, colors.HexColor("#9AA5A0")), ("LEFTPADDING", (0, 0), (-1, -1), 5)]))
    return KeepTogether([Spacer(1, 4 * mm), t])


def esig_certificate():
    st = [JE("Electronic Signature Record", "tit"), JE("Generated by Northfield Outdoor Co. contract workflow", "sub")]
    doc_id = D.h("northfield", "msa", n=32).upper()
    rows = [["Field", "Value"],
            ["Document", "Master Services Agreement NOC-MSA-2025-014 + Exhibit A (SOW No. 1)"],
            ["Envelope ID", f"{doc_id[:8]}-{doc_id[8:12]}-{doc_id[12:16]}-{doc_id[16:20]}-{doc_id[20:32]}"],
            ["Pages", "All pages of the Agreement and Exhibit A"],
            ["Sent by", "Megan Holloway (megan@northfieldoutdoor.com) — May 20, 2025 11:38 AM MDT"],
            ["Status", "Completed — May 20, 2025 03:18 PM ART (12:18 PM MDT)"]]
    st.append(_en_grid(rows, [38 * mm, 128 * mm]))
    st.append(Spacer(1, 5 * mm))
    rows = [["Signer", "Email", "Events", "IP address"],
            ["Megan Holloway", "megan@northfieldoutdoor.com", "Viewed 11:40 AM MDT · Signed MSA 11:42 AM · Signed SOW 11:44 AM",
             "203.0.113.48"],
            ["Valeria Ponce", "valeria@brotesur.com.ar", "Viewed 03:11 PM ART · Signed MSA 03:15 PM", "198.51.100.23"],
            ["Julieta Sosa", "julieta@brotesur.com.ar", "Viewed 03:16 PM ART · Signed SOW 03:18 PM", "198.51.100.23"]]
    st.append(_en_grid(rows, [30 * mm, 46 * mm, 66 * mm, 24 * mm]))
    st.append(Spacer(1, 5 * mm))
    st.append(JE("Each signer agreed to conduct business electronically and adopted the signature shown in the document. "
                 "The document hash recorded at completion was "
                 f"SHA-256 {D.h('northfield', 'hash', n=64)}.", "j"))
    return st


def _northfield_page(c, doc):
    w, h = D.A4
    c.setFillColor(colors.HexColor("#1F4E3D"))
    p = c.beginPath()
    p.moveTo(22 * mm, h - 18 * mm)
    p.lineTo(26 * mm, h - 11 * mm)
    p.lineTo(30 * mm, h - 18 * mm)
    p.close()
    c.drawPath(p, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#1F4E3D"))
    c.setFont("Helvetica-Bold", 10)
    c.drawString(33 * mm, h - 17 * mm, "NORTHFIELD OUTDOOR CO.")
    c.setFont("Helvetica", 7)
    c.setFillColor(colors.HexColor("#666666"))
    c.drawRightString(w - 22 * mm, h - 17 * mm, "NOC-MSA-2025-014 · Confidential")
    c.drawString(22 * mm, 12 * mm, f"Envelope {D.h('northfield', 'msa', n=8).upper()} · Page {doc.page}")


# ================================================================== folder build
EXTRA = {
    "lease": "Contrato de locación - Gorriti 4870 2do piso - 2024-2027.pdf",
    "msa": "Northfield Outdoor - Master Services Agreement + SOW 1 (signed).pdf",
    "nda": "Kunan Tech - acuerdo de confidencialidad (firmado).pdf",
    "ombu": "Ombú - nota de rescisión del abono (junio 2026).pdf",
}


def _cf(base, code):
    """Contratos/Clientes/<trade name>: one folder per client, as in cx_cli.cfolder."""
    return os.path.join(base, "Clientes", D.fname(CLI[code]["trade_name"]))


def build_extras(base=None):
    base = base or BASE
    out = []
    p = os.path.join(base, "Oficina Gorriti", EXTRA["lease"])
    D.scan_story(p, lease_story(), seed="lease", when=dt.date(2024, 2, 23), margins=(25, 22, 22, 26),
                 page_numbers="Página {p} de {n}",
                 on_page=_contract_page("lease", "Contrato de locación — Gorriti 4870, 2° piso, UF 6",
                                        "Benegas / Brote Sur Comunicación S.R.L."))
    out.append(p)
    p = os.path.join(_cf(base, "X1"), EXTRA["msa"])
    D.build_pdf(p, msa_story() + [PageBreak()] + esig_certificate(), title="Master Services Agreement NOC-MSA-2025-014",
                author="Northfield Outdoor Co. Legal", creator="Northfield contract workflow", margins=(22, 22, 26, 20),
                on_page=_northfield_page)
    out.append(p)
    p = os.path.join(_cf(base, "P9"), EXTRA["nda"])
    D.scan_story(p, nda_story(), seed="nda", when=dt.date(2026, 6, 2), margins=(25, 22, 26, 26),
                 page_numbers="Página {p} de {n}", on_page=_kunan_page)
    out.append(p)
    p = os.path.join(_cf(base, "R4"), EXTRA["ombu"])
    D.scan_story(p, ombu_story(), seed="ombu", when=dt.date(2026, 6, 26), margins=(25, 22, 32, 22), on_page=_ombu_page)
    out.append(p)
    return out


def contracts(base=None):
    base = base or BASE
    n = 0
    for ct in CONT:
        build_retainer(ct, os.path.join(_cf(base, ct["client"]), retainer_filename(ct)))
        n += 1
    return n + len(build_extras(base))
