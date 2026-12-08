"""Google Drive: proposals, signed contracts (scans), withholding certificates, client folders."""
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Spacer, PageBreak, KeepTogether, Table, TableStyle

from comun import months, month_end
from .base import (D, DRIVE, CLI, SUP, ORG, INV, INV_BY_ID, COB_BY_ID, RET, PROY, PROP, PAUTA, ABON, CONT, IPC, HORAS,
                   CLI_DOM, CUIT, RAZON, DOM, PEOPLE, R, dd, money, fmt_d, MESES, MESES_EN, fecha_larga, mes_txt, TEL,
                   WEB, CBU, BANCO, SWIFT, fx)

mm = D.mm
Q2 = Decimal("0.01")
GREEN = colors.HexColor("#2F6B4F")
INK = colors.HexColor("#1E2A24")


def q(x):
    return Decimal(x).quantize(Q2, ROUND_HALF_UP)


def nice(x, step=10000):
    return (Decimal(x) / step).quantize(Decimal(1), ROUND_HALF_UP) * step


# ================================================================== proposals
ST = D.styles(9.5)
ST_EN = ST


def _bs_letterhead(c, doc):
    w, h = D.A4
    c.setFillColor(GREEN)
    c.rect(0, h - 9 * mm, w, 9 * mm, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(18 * mm, h - 6 * mm, "brote sur")
    c.setFont("Helvetica", 7.5)
    c.drawRightString(w - 18 * mm, h - 6 * mm, D.safe("comunicación · branding · contenido"))
    c.setFillColor(colors.HexColor("#6B6B6B"))
    c.setFont("Helvetica", 7)
    c.drawString(18 * mm, 12 * mm, D.safe(f"Brote Sur Comunicación S.R.L. · Gorriti 4870, 2° piso, CABA · {TEL} · {WEB}"))


KIND_DELIV = {
    "campaña": [("Concepto creativo y key visual", 0.22), ("Plan de contenidos y calendario (6 semanas)", 0.12),
                ("Producción de piezas para redes (estáticas y carruseles)", 0.20), ("Reels y videos cortos (guion, rodaje y edición)", 0.26),
                ("Adaptaciones para vía pública y punto de venta", 0.10), ("Reporte de resultados de la campaña", 0.10)],
    "packaging": [("Relevamiento de góndola y análisis de competencia", 0.12), ("Exploración de conceptos (3 rutas)", 0.20),
                  ("Desarrollo de la ruta elegida y sistema de familia", 0.30), ("Adaptación a SKUs y archivos de imprenta", 0.28),
                  ("Supervisión de pruebas de color", 0.10)],
    "branding": [("Diagnóstico y workshop de marca", 0.15), ("Estrategia y plataforma de marca", 0.15),
                 ("Identidad visual: logotipo, paleta, tipografías", 0.35), ("Manual de marca y aplicaciones", 0.25),
                 ("Plantillas para redes y papelería", 0.10)],
    "web": [("Arquitectura de información y wireframes", 0.15), ("Diseño UI (home + secciones internas)", 0.30),
            ("Desarrollo en CMS y versión mobile", 0.35), ("Carga de contenidos y SEO básico", 0.12), ("Capacitación y 30 días de soporte", 0.08)],
    "editorial": [("Concepto gráfico y grilla editorial", 0.20), ("Diseño y diagramación (hasta 60 páginas)", 0.45),
                  ("Infografías y gráficos", 0.20), ("Archivos finales para imprenta y versión digital", 0.15)],
    "redes": [("Estrategia y línea editorial", 0.20), ("Producción mensual de piezas", 0.45), ("Community management", 0.20),
              ("Reporte mensual de métricas", 0.15)],
    "pop": [("Diseño de material POP (exhibidores, góndola, afiches)", 0.40), ("Adaptaciones por cadena y formato", 0.25),
            ("Coordinación de impresión y entrega en depósito", 0.25), ("Fotografía de implementación", 0.10)],
    "audiovisual": [("Guion y storyboard", 0.20), ("Preproducción y casting", 0.15), ("Rodaje (2 jornadas)", 0.35),
                    ("Postproducción, color y sonido", 0.30)],
    "foto": [("Sesión de fotos (media jornada)", 0.45), ("Retoque y selección (30 fotos)", 0.25), ("Kit de plantillas para redes", 0.30)],
}
KIND_DELIV_EN = {
    "catalog": [("Art direction and layout system", 0.25), ("Catalog design (up to 48 pages)", 0.40), ("Social media assets (30 pieces)", 0.25),
                ("Final files and handoff", 0.10)],
    "campaign": [("Creative concept and key visual", 0.25), ("Social content (40 pieces, 8 short videos)", 0.45),
                 ("Adaptations for paid media", 0.20), ("Delivery and handoff", 0.10)],
    "brand": [("Illustration style exploration", 0.25), ("Final illustrations / brand kit", 0.55), ("Source files and usage guide", 0.20)],
}


def kind_of(title):
    t = title.lower()
    if "packaging" in t:
        return "packaging"
    if "branding" in t or "rediseño de marca" in t or "identidad" in t or "rebranding" in t:
        return "branding"
    if "web" in t or "sitio" in t:
        return "web"
    if "memoria" in t:
        return "editorial"
    if "pop" in t or "trade" in t:
        return "pop"
    if "audiovisual" in t:
        return "audiovisual"
    if "redes" in t:
        return "redes"
    if "fotos" in t or "marca personal" in t:
        return "foto"
    return "campaña"


def kind_en(title):
    t = title.lower()
    if "catalog" in t:
        return "catalog"
    if "kit" in t or "ilustr" in t or "illustr" in t:
        return "brand"
    return "campaign"


def split_amount(total, parts, rr):
    vals = [nice(Decimal(total) * Decimal(str(w * rr.uniform(0.9, 1.1))), 10000 if total > 100000 else 50) for _, w in parts]
    vals[-1] = Decimal(total) - sum(vals[:-1])
    return vals


def prop_client_name(p):
    if p["client"]:
        return CLI[p["client"]]["trade_name"], CLI[p["client"]]["legal_name"]
    return p["prospecto"], p["prospecto"]


CONTEXTO = {
    "campaña": "{cli} busca {obj}. Proponemos una campaña integrada con una idea central fuerte, piezas pensadas primero para "
               "mobile y un calendario que acompañe los momentos de mayor demanda.",
    "packaging": "{cli} necesita {obj}. El objetivo es ganar visibilidad en góndola sin perder el reconocimiento que la marca ya tiene.",
    "branding": "{cli} atraviesa un momento de cambio y necesita {obj}. Proponemos un proceso corto y participativo, con decisiones "
                "tomadas en conjunto en cada etapa.",
    "web": "{cli} necesita {obj}: un sitio claro, rápido y fácil de actualizar por su propio equipo.",
    "editorial": "{cli} necesita {obj}, con una pieza clara para socios y entidades financieras.",
    "redes": "{cli} quiere {obj}, con una presencia constante y una voz de marca reconocible.",
    "pop": "{cli} necesita {obj} para la temporada alta, con piezas listas para producir y entregar en tiempo.",
    "audiovisual": "{cli} busca {obj}. Proponemos una producción ágil, pensada para redes y para pantalla.",
    "foto": "{cli} quiere {obj}, con un material propio y profesional para sus redes.",
}
OBJ = {
    "campaña": ["aumentar la consideración de la marca en la temporada", "acompañar un lanzamiento con una campaña memorable",
                "llegar a un público más joven sin descuidar a sus clientes actuales"],
    "packaging": ["renovar el packaging de su línea", "unificar la familia de productos con un sistema visual consistente"],
    "branding": ["una identidad que refleje dónde está hoy la marca", "ordenar su marca y sus aplicaciones"],
    "web": ["un nuevo sitio institucional", "renovar su presencia digital"],
    "editorial": ["el diseño de su memoria y balance anual"],
    "redes": ["profesionalizar la gestión de sus redes sociales"],
    "pop": ["material de punto de venta para sus clientes mayoristas"],
    "audiovisual": ["contenido audiovisual propio"],
    "foto": ["construir su marca personal"],
}


def proposal_story(p, ver_note=""):
    rr = R("prop", p["id"])
    cur = p["moneda"]
    en = cur == "USD"
    trade, legal = prop_client_name(p)
    author = PEOPLE[p["autor"]]
    fecha = dd(p["fecha"])
    total = money(p["importe_neto"])
    S = ST
    story = [Spacer(1, 18 * mm)]
    if en:
        k = kind_en(p["titulo"])
        parts = KIND_DELIV_EN[k]
        story += [D.P("PROPOSAL", "s", S), D.P(p["titulo"], "h1", S), D.P(f"Prepared for {trade}", "h3", S),
                  D.P(f"Buenos Aires, {MESES_EN[fecha.month - 1]} {fecha.day}, {fecha.year} · Version {p['version']}", "n", S),
                  Spacer(1, 8 * mm), D.P("1. Context and goals", "h2", S),
                  D.P(f"{trade} asked Brote Sur for {p['titulo'].lower()}. Our team in Buenos Aires works in your time zone "
                      "for most of the day and reports progress every week.", "j", S),
                  D.P("2. Scope", "h2", S)]
        vals = split_amount(total, parts, rr)
        rows = [["Deliverable", f"Fee ({cur})"]] + [[a, D.num_en(v)] for (a, _), v in zip(parts, vals)] + [["Total", D.num_en(total)]]
        story += [D.table(rows, [125 * mm, 40 * mm], right=(1,), S=S, bold_rows=(-1,), font_size=9),
                  Spacer(1, 4 * mm), D.P("3. Timeline", "h2", S),
                  D.P(f"About {rr.choice([5, 6, 7, 8])} weeks from kick-off, with two rounds of changes per deliverable.", "j", S),
                  D.P("4. Terms", "h2", S),
                  D.P("Invoiced 100% on delivery with an Argentine export invoice (Factura E), payable by wire transfer "
                      f"within 45 days. Bank: {BANCO}, SWIFT {SWIFT}. Prices do not include taxes in your country.", "j", S),
                  Spacer(1, 10 * mm), D.P(f"{author['name']}\n{ORG[author['id']]['title_en']}\n{author['email']}", "n", S)]
        return story
    k = kind_of(p["titulo"])
    parts = KIND_DELIV[k]
    obj = rr.choice(OBJ[k])
    story += [D.P("PROPUESTA", "s", S), D.P(p["titulo"], "h1", S), D.P(f"Para {trade}", "h3", S),
              D.P(f"Buenos Aires, {fecha_larga(fecha)} · Versión {p['version']}{ver_note}", "n", S), Spacer(1, 8 * mm),
              D.P("1. Contexto y objetivos", "h2", S), D.P(CONTEXTO[k].format(cli=trade, obj=obj), "j", S),
              D.P("2. Qué incluye", "h2", S)]
    vals = split_amount(total, parts, rr)
    sym = {"ARS": "$", "EUR": "EUR"}[cur]
    rows = [["Entregable", f"Inversión ({sym}, neto de IVA)" if cur == "ARS" else f"Importe ({cur})"]]
    rows += [[a, D.num(v)] for (a, _), v in zip(parts, vals)]
    rows += [["Total", D.num(total)]]
    weeks = rr.choice([4, 5, 6, 8, 10, 12]) if k not in ("foto",) else 3
    story += [D.table(rows, [120 * mm, 50 * mm], right=(1,), S=S, bold_rows=(-1,), font_size=9), Spacer(1, 4 * mm),
              D.P("3. Cronograma", "h2", S),
              D.P(f"Duración estimada: {weeks} semanas desde la aprobación y el pago del anticipo. Incluye dos rondas de "
                  "cambios por entregable; cambios adicionales se cotizan aparte.", "j", S),
              D.P("4. Condiciones", "h2", S)]
    if cur == "ARS":
        cond = ("Forma de pago: 50% de anticipo a la aprobación y 50% a la entrega final. Los importes no incluyen IVA (21%). "
                "Validez de la propuesta: 15 días. Si el proyecto se extiende más de 60 días por causas ajenas a Brote Sur, "
                "el saldo se actualiza por IPC. Pago por transferencia a nuestra cuenta de Mercado Pago (CVU en la factura).")
    else:
        cond = ("Facturación del 100% a la entrega con factura de exportación (Factura E) en euros. Pago por transferencia "
                f"bancaria internacional a 30 días ({BANCO}, SWIFT {SWIFT}). Validez de la propuesta: 30 días.")
    story += [D.P(cond, "j", S), Spacer(1, 4 * mm),
              D.P("Para avanzar alcanza con responder este mail con la aprobación. ¡Gracias por la confianza!", "j", S),
              Spacer(1, 10 * mm), D.P(f"{author['name']}\n{author['title']}\n{author['email']}", "n", S)]
    return story


def proposal_filename(p):
    trade, _ = prop_client_name(p)
    lang = "Proposal" if p["moneda"] == "USD" else "Propuesta"
    return D.fname(f"{lang} Brote Sur - {trade} - {p['titulo']} - v{p['version']}") + ".pdf"


_names = {}
for _p in sorted(PROP, key=lambda x: (x["fecha"], x["id"])):
    _n = proposal_filename(_p)
    if _n in _names.values():
        _d = dd(_p["fecha"])
        _n = _n[:-4] + f" ({MESES[_d.month - 1][:3]} {_d.year})" + ".pdf"
    _names[_p["id"]] = _n


def proposal_path(p):
    return os.path.join(DRIVE, "Propuestas y presupuestos", _names[p["id"]])


def proposals():
    n = 0
    for p in PROP:
        D.build_pdf(proposal_path(p), proposal_story(p), title=p["titulo"], author=PEOPLE[p["autor"]]["name"],
                    creator="Google Docs", on_page=_bs_letterhead, margins=(20, 20, 16, 22))
        n += 1
    return n


# ================================================================== contracts (scanned) -> see contratos.py
def contracts():
    from . import contratos
    return contratos.contracts()


# ================================================================== withholding certificates
JUR = {"R1": "Córdoba", "R2": "Mendoza", "R3": "Buenos Aires", "P1": "Buenos Aires", "P12": "Tucumán"}
IIBB_ORG = {"Córdoba": "Dirección General de Rentas - Provincia de Córdoba",
            "Mendoza": "Administración Tributaria Mendoza",
            "Buenos Aires": "Agencia de Recaudación de la Provincia de Buenos Aires",
            "Tucumán": "Dirección General de Rentas - Provincia de Tucumán"}


def certificates():
    """The company's own registrations. Withholding certificates are built by retenciones.py; these three are to be
    redone under plan item 11 (Administración/Inscripciones)."""
    n = 0
    S = D.styles(9)
    own = os.path.join(DRIVE, "Administración", "Constancias")
    D.build_pdf(os.path.join(own, "Constancia de inscripción ARCA - Brote Sur (2026).pdf"),
                [D.P("CONSTANCIA DE INSCRIPCIÓN", "h2", S),
                 D.kv_table([("CUIT", CUIT), ("Denominación", RAZON.upper()), ("Forma jurídica", "Sociedad de Responsabilidad Limitada"),
                             ("Domicilio fiscal", DOM), ("Fecha de contrato social", "12/05/2016"),
                             ("Impuestos", "IVA - Responsable Inscripto · Ganancias sociedades · Empleador · Ingresos Brutos (CABA, local)"),
                             ("Actividad principal", "731001 - Servicios de comercialización de tiempo y espacio publicitario / "
                                                     "731009 - Servicios de publicidad n.c.p."),
                             ("Mes de cierre", "Diciembre"), ("Fecha de emisión", "06/01/2026")], [45 * mm, 125 * mm], font_size=9)],
                title="Constancia de inscripción", author="ARCA")
    D.build_pdf(os.path.join(own, "IIBB CABA - constancia de inscripción local.pdf"),
                [D.P("INGRESOS BRUTOS - CONTRIBUYENTE LOCAL CABA", "h2", S),
                 D.kv_table([("Razón social", RAZON.upper()), ("CUIT", CUIT), ("N° de inscripción", "1287413-05"),
                             ("Régimen", "General - local"), ("Alícuota", "5,00 %"), ("Fecha de alta", "01/06/2016")], [45 * mm, 125 * mm])],
                title="IIBB CABA", author="AGIP")
    S2 = D.styles(9)
    D.build_pdf(os.path.join(own, "Datos bancarios Brote Sur (para clientes).pdf"),
                [D.P("Datos para pagos", "h2", S2),
                 D.kv_table([("Razón social", RAZON), ("CUIT", CUIT), ("Mercado Pago - CVU", "0000003100071584236015"),
                             ("Alias", "brotesur.agencia.mp"), (f"{BANCO} - CBU", CBU), ("Para pagos del exterior", f"SWIFT {SWIFT}")],
                            [55 * mm, 115 * mm], font_size=9.5),
                 Spacer(1, 4 * mm), D.P("Enviar comprobantes y certificados de retención a administracion@brotesur.com.ar", "n", S2)],
                title="Datos bancarios", author="Carolina Méndez", on_page=_bs_letterhead, margins=(20, 20, 18, 22))
    return n + 3


# ================================================================== client folders
def report_kpis(code, y, m):
    rr = R("kpi", code, y, m)
    k = (y - 2025) * 12 + m
    base = {"R1": 48000, "R2": 21000, "R3": 33000, "R6": 6500}[code]
    seg = int(base * (1 + 0.018 * k) + rr.randint(-400, 400))
    alc = int(seg * rr.uniform(3.0, 3.6))
    inter = int(alc * rr.uniform(0.042, 0.05))
    return seg, alc, inter


SCOPE = {"R1": (20, 6), "R2": (16, 4), "R3": (24, 0), "R6": (10, 0)}


def monthly_report(code, y, m, quarterly=False):
    cl = CLI[code]
    owner = PEOPLE[cl["account_owner"]]
    seg, alc, inter = report_kpis(code, y, m)
    prev = report_kpis(code, *((y, m - (3 if quarterly else 1)) if m > (3 if quarterly else 1) else (y - 1, m + (9 if quarterly else 11))))
    piezas, reels = SCOPE[code]
    if code == "R2" and (y, m) >= (2026, 4):
        reels = 5
    if code == "R1" and (y, m) >= (2026, 3):
        reels = 8  # two extra reels a month since March 2026, fee unchanged (H11)
    rr = R("rep", code, y, m)
    S = D.styles(9.5)
    per = f"{mes_txt(y, m, True)}" if not quarterly else f"Trimestre {['', '1', '1', '1', '2', '2', '2', '3', '3', '3', '4', '4', '4'][m]} {y}"
    top = rr.sample(["carrusel de producto", "reel detrás de escena", "sorteo con influencers", "reel de receta", "post de lanzamiento",
                     "historia destacada de novedades", "reel de equipo", "video testimonial", "carrusel educativo"], 3)
    eng = Decimal(inter) / Decimal(alc) * 100
    rows = [["Indicador", "Período", "Anterior", "Variación"],
            ["Seguidores (total redes)", D.num(seg, 0), D.num(prev[0], 0), f"{D.num((seg - prev[0]) / prev[0] * 100, 1)} %"],
            ["Alcance", D.num(alc, 0), D.num(prev[1], 0), f"{D.num((alc - prev[1]) / prev[1] * 100, 1)} %"],
            ["Interacciones", D.num(inter, 0), D.num(prev[2], 0), f"{D.num((inter - prev[2]) / prev[2] * 100, 1)} %"],
            ["Engagement sobre alcance", f"{D.num(eng, 2)} %", f"{D.num(Decimal(prev[2]) / Decimal(prev[1]) * 100, 2)} %", ""]]
    entregado = [["Entregables", "Pactado", "Entregado"], ["Piezas estáticas y carruseles", str(piezas), str(piezas + rr.choice([0, 0, 1, -1]))]]
    if SCOPE[code][1]:
        entregado.append(["Reels / videos cortos", str(SCOPE[code][1] if code != "R2" or (y, m) < (2026, 4) else 5), str(reels)])
    story = [D.P(f"Reporte {'trimestral' if quarterly else 'mensual'} de redes sociales", "h1", S),
             D.P(f"{cl['trade_name']} · {per}", "h3", S), Spacer(1, 4 * mm), D.P("Resultados", "h2", S),
             D.table(rows, [60 * mm, 35 * mm, 35 * mm, 35 * mm], right=(1, 2, 3), S=S, font_size=9), Spacer(1, 4 * mm),
             D.P("Lo que mejor funcionó", "h2", S),
             D.P(f"1. {top[0].capitalize()}. 2. {top[1].capitalize()}. 3. {top[2].capitalize()}.", "j", S),
             D.P("Entregables del período", "h2", S),
             D.table(entregado, [90 * mm, 35 * mm, 35 * mm], right=(1, 2), S=S, font_size=9), Spacer(1, 4 * mm),
             D.P("Próximos pasos", "h2", S),
             D.P(rr.choice(["Probar más contenido en video corto y reforzar los formatos que mejor retienen.",
                            "Sumar una serie de contenidos educativos y testear horarios de publicación.",
                            "Preparar el calendario de la próxima temporada y revisar la pauta de apoyo.",
                            "Ajustar el tono de los copies según lo que comentan los seguidores."]), "j", S),
             Spacer(1, 6 * mm), D.P(f"Preparado por {owner['name']} · Brote Sur Comunicación", "s", S)]
    return story


BRIEF_Q = ["¿Qué problema de negocio queremos resolver?", "¿A quién le hablamos?", "¿Qué tiene que pensar, sentir o hacer la gente?",
           "Mandatorios de marca", "Entregables y formatos", "Fechas clave", "Presupuesto aprobado"]


def brief_blocks(pr):
    cl = CLI[pr["client"]]
    rr = R("brief", pr["id"])
    en = pr["currency"] == "USD"
    acc = fmt_d(dd(pr["accepted"]))
    prom = fmt_d(dd(pr["promised_delivery"]))
    if en:
        return [("h1", f"Creative brief - {pr['name']}"), ("meta", f"{cl['trade_name']} · approved {acc} · owner {PEOPLE[pr['owner']]['name']}"),
                ("h2", "Goal"), ("p", f"{cl['trade_name']} needs {pr['name'].lower()} ready for its season launch."),
                ("h2", "Audience"), ("p", rr.choice(["Outdoor enthusiasts 25-45 in the US Mountain West.", "Existing customers and newsletter subscribers."])),
                ("h2", "Deliverables"), ("bullets", [x for x, _ in KIND_DELIV_EN[kind_en(pr["name"])]]),
                ("h2", "Key dates"), ("p", f"Kick-off {acc}. Final delivery {prom}."),
                ("h2", "Budget"), ("p", f"USD {D.num_en(money(pr['net_amount']), 0)}, invoiced on delivery.")]
    k = kind_of(pr["name"])
    aud = {"R1": "familias con chicos, compradoras de supermercado 28-45", "R2": "consumidores de vino 30-55, turismo enológico",
           "R3": "compradores de primera vivienda e inversores", "P1": "farmacéuticos y consumidores de OTC",
           "P2": "turistas nacionales y extranjeros de nivel medio-alto", "P3": "socios productores y entidades financieras",
           "P5": "turistas de invierno, familias y grupos", "P6": "amantes del café de especialidad", "P7": "socios actuales y vecinos 18-40",
           "P8": "lectores de 12 a 16 años y docentes", "P9": "usuarios early adopters y prensa tech", "P10": "familias que eligen colegio",
           "P11": "seguidores interesados en entrenamiento", "P12": "comercios minoristas del NOA", "R7": "cerveceros caseros y turistas",
           "P4": "empresas que buscan asesoramiento legal"}.get(pr["client"], "público general")
    return [("h1", f"Brief - {pr['name']}"), ("meta", f"{cl['trade_name']} · aprobado el {acc} · responsable {PEOPLE[pr['owner']]['name']}"),
            ("h2", BRIEF_Q[0]), ("p", f"{cl['trade_name']} necesita {rr.choice(OBJ[k])}."),
            ("h2", BRIEF_Q[1]), ("p", aud.capitalize() + "."),
            ("h2", BRIEF_Q[2]), ("p", rr.choice(["Que la marca está cerca y entiende su día a día.", "Que vale la pena probarlo ahora.",
                                               "Que es la opción confiable de la categoría."])),
            ("h2", BRIEF_Q[3]), ("bullets", ["Respetar el manual de marca vigente", "Logo siempre sobre fondo limpio",
                                            rr.choice(["Tono cercano, con voseo", "Tono institucional", "Nada de humor en temas de salud"])]),
            ("h2", BRIEF_Q[4]), ("bullets", [x for x, _ in KIND_DELIV[k]]),
            ("h2", BRIEF_Q[5]), ("p", f"Aprobación: {acc}. Entrega final comprometida: {prom}."),
            ("h2", BRIEF_Q[6]), ("p", f"$ {D.num(money(pr['net_amount']), 0)} + IVA ({pr['billing']}).")]


def media_plan(mid):
    p = PAUTA[mid]
    cl = CLI[p["client"]]
    ms = p["meses"].split("|")
    rows = [["Plan de medios", f"{cl['trade_name']} - {PROY[p['project']]['name'] if p['project'] else 'always on'}"], [],
            ["Mes", "Plataforma", "Objetivo", "Inversión planificada $", "Inversión real $", "Fee 10% $", "A refacturar $"]]
    for mk in ms:
        for plat, tot in (("Meta Ads", money(p["gasto_meta"])), ("Google Ads", money(p["gasto_google"]))):
            v = (tot / len(ms)).quantize(Q2)
            rows.append([mk, plat, "Alcance y tráfico" if plat == "Meta Ads" else "Búsqueda y video", v, v, q(v * Decimal("0.1")), q(v * Decimal("1.1"))])
    return rows


def client_folders():
    base = os.path.join(DRIVE, "Clientes")
    n = 0
    folder = {c: D.fname(CLI[c]["nickname_cobranzas_2025"] or CLI[c]["trade_name"]) for c in CLI}
    # monthly / quarterly reports
    for code, start in (("R1", (2025, 1)), ("R2", (2025, 4)), ("R3", (2025, 1))):
        for y, m in months(start[0], start[1], 2026, 11):
            path = os.path.join(base, folder[code], "Reportes", f"Reporte {CLI[code]['trade_name']} {y}-{m:02d}.pdf")
            D.build_pdf(path, monthly_report(code, y, m), title=f"Reporte {y}-{m:02d}", author=PEOPLE[CLI[code]["account_owner"]]["name"],
                        creator="Google Slides", on_page=_bs_letterhead, margins=(20, 20, 16, 22))
            n += 1
    for y, m in ((2025, 3), (2025, 6), (2025, 9), (2025, 12), (2026, 3), (2026, 6), (2026, 9)):
        path = os.path.join(base, folder["R6"], "Reportes", f"Reporte trimestral Sonrisa Norte {y}-T{(m - 1) // 3 + 1}.pdf")
        D.build_pdf(path, monthly_report("R6", y, m, quarterly=True), title="Reporte trimestral", author=PEOPLE["bs06"]["name"],
                    creator="Google Slides", on_page=_bs_letterhead, margins=(20, 20, 16, 22))
        n += 1
    # project briefs
    for pid, pr in PROY.items():
        path = os.path.join(base, folder[pr["client"]], D.fname(pr["name"]), D.fname(f"Brief - {pr['name']}") + ".docx")
        D.docx(path, brief_blocks(pr), title=f"Brief {pr['name']}", author=PEOPLE[pr["owner"]]["name"], when=dd(pr["accepted"]))
        n += 1
    # media plans
    for mid in PAUTA:
        p = PAUTA[mid]
        path = os.path.join(base, folder[p["client"]], "Pauta", f"Plan de medios {mid} ({p['meses'].replace('|', ' a ')}).xlsx")
        D.xlsx(path, [{"name": "Plan", "rows": media_plan(mid), "bold_rows": [0, 2], "freeze": "A4"}], creator=PEOPLE["bs14"]["name"],
               when=dt.datetime.fromisoformat(p["meses"].split("|")[0] + "-01T10:00"))
        n += 1
    # content calendars for retainers (one per quarter, current year only)
    for code in ("R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8"):
        for y, m in ((2026, 1), (2026, 4), (2026, 7), (2026, 10)):
            if code == "R4" and (y, m) > (2026, 7):
                continue
            rr = R("cal", code, y, m)
            rows = [["Fecha", "Red", "Formato", "Tema", "Estado"]]
            d = dt.date(y, m, 1)
            fmts = ["Post", "Carrusel", "Reel", "Historia"]
            while d.month in (m, m + 1, m + 2) and d.year == y:
                if d.weekday() in (0, 2, 4) and rr.random() < 0.85:
                    rows.append([d, rr.choice(["Instagram", "Instagram", "TikTok", "Facebook", "LinkedIn"] if code in ("R3", "R4") else ["Instagram", "Instagram", "TikTok", "Facebook"]),
                                 rr.choice(fmts), rr.choice(["Producto", "Detrás de escena", "Efemérides", "Comunidad", "Lanzamiento", "Tips", "Testimonios"]),
                                 "Publicado" if d < dt.date(2026, 11, 30) else "Programado"])
                d += dt.timedelta(days=1)
            path = os.path.join(base, folder[code], "Calendarios", f"Calendario de contenidos {y} T{(m - 1) // 3 + 1}.xlsx")
            D.xlsx(path, [{"name": "Calendario", "rows": rows, "autofilter": True}], creator=PEOPLE[CLI[code]["account_owner"]]["name"],
                   when=dt.datetime(y, m, 1, 9, 30) - dt.timedelta(days=5))
            n += 1
    return n


def run():
    return {"propuestas": proposals(), "contratos": contracts(), "administracion": certificates(), "clientes": client_folders()}
