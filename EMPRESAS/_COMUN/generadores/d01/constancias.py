"""Monotributo registration certificates that administration asks freelancers for: at onboarding (contract or supplier
form) and again in March 2026, after the January recategorisation. The category follows each freelancer's income
(what Brote Sur paid them, grossed up by their other clients) — except Diego Rodríguez, who stayed in category D after
July 2026 although Brote Sur alone paid him more than the category's cap in the twelve months to June 2026 (trap)."""
import datetime as dt
import os
from decimal import Decimal

from reportlab.platypus import Spacer, Table, TableStyle
from reportlab.lib import colors

from .base import D, SUP, REC, R, MESES, IPC
from .cx_base import CX
from . import cx_prov as P, cx_serv as V

mm = D.mm
Dt = dt.date
PROV = os.path.join(CX, "Proveedores")
FREEL = os.path.join(PROV, "Freelancers")
CATS = "ABCDEFGHIJK"
# Feb-2025 scale (locaciones y prestaciones de servicios): annual gross-income cap and monthly payment
CAP_2025_02 = [Decimal(x) for x in ("7813063.45", "11447046.44", "16050091.57", "19926340.10", "23439190.34",
                                    "29374695.90", "35128502.31", "53298417.30", "59657887.55", "68318880.36",
                                    "82370281.28")]
TOT_2025_02 = [Decimal(x) for x in ("32221.31", "36679.32", "42953.85", "55048.62", "70733.48", "87017.83", "103876.03",
                                    "173476.37", "248307.41", "304975.75", "370524.19")]
OS_2025_02 = Decimal("18300.00")
SIPA_2025_02 = [Decimal(x) for x in ("13663.17", "15029.48", "16532.43", "18185.68", "20004.24", "22004.67", "24205.14",
                                     "26625.65", "29288.22", "32217.04", "35438.75")]
IDX = {r["mes"]: Decimal(r["indice"]) for r in IPC}


def scale_factor(d):
    """Caps are updated in February and August with the CPI of the previous semester."""
    f = Decimal(1) if d >= Dt(2025, 2, 1) else IDX["2024-06"] / IDX["2024-12"]   # Aug-2024 scale before Feb-2025
    for upd, a, b in ((Dt(2025, 8, 1), "2025-06", "2024-12"), (Dt(2026, 2, 1), "2025-12", "2025-06"),
                      (Dt(2026, 8, 1), "2026-06", "2025-12")):
        if d >= upd:
            f *= IDX[a] / IDX.get(b, IDX["2025-01"] / Decimal("1.022"))
    return f


def r2(x):
    return Decimal(x).quantize(Decimal("0.01"))


def caps(d):
    f = scale_factor(d)
    return [r2(c * f) for c in CAP_2025_02], f


def recat_date(d):
    """Last recategorisation before d (they happen in January and July, effective February and August)."""
    if d >= Dt(d.year, 8, 1):
        return Dt(d.year, 8, 1), (Dt(d.year - 1, 7, 1), Dt(d.year, 6, 30))
    if d >= Dt(d.year, 2, 1):
        return Dt(d.year, 2, 1), (Dt(d.year - 1, 1, 1), Dt(d.year - 1, 12, 31))
    return Dt(d.year - 1, 8, 1), (Dt(d.year - 2, 7, 1), Dt(d.year - 1, 6, 30))


def bs_income(code, a, b):
    """What Brote Sur paid in [a, b]; before 2025 (no records) it is estimated from the first semester of 2025."""
    tot = sum((Decimal(r["total"]) for r in REC if r["proveedor"] == code and a.isoformat() <= r["fecha"] <= b.isoformat()),
              Decimal(0))
    if a < Dt(2025, 1, 1):
        h1 = sum((Decimal(r["total"]) for r in REC if r["proveedor"] == code and r["fecha"] < "2025-07-01"), Decimal(0))
        months = (min(b, Dt(2024, 12, 31)).year - a.year) * 12 + min(b, Dt(2024, 12, 31)).month - a.month + 1
        tot += r2(h1 / 6 * Decimal("0.72") * max(months, 0))
    return tot


def share(code):
    """Brote Sur's share of the freelancer's income (Diego and the landlord depend on Brote Sur)."""
    if code in ("S09",):
        return Decimal("1")
    if code == "S19":
        return Decimal("0.55")
    return Decimal(R("share", code).randint(30, 70)) / 100


FORCED = {"S09": "D"}   # Diego never left category D


def category(code, d):
    eff, (a, b) = recat_date(d)
    c, _ = caps(eff)
    income = bs_income(code, a, b) / share(code)
    k = next((i for i, cap in enumerate(c) if income <= cap), len(c) - 1)
    cat = CATS[k]
    if code in FORCED and d >= Dt(2026, 2, 1):
        cat = FORCED[code]
    return cat, eff, income, (a, b)


def monthly(cat, d):
    i = CATS.index(cat)
    f = scale_factor(d)
    sipa, os_ = r2(SIPA_2025_02[i] * f), r2(OS_2025_02 * f)
    tot = r2(TOT_2025_02[i] * f)
    return tot - sipa - os_, sipa, os_, tot


ACT = {"Fotografía": ("742000", "Servicios de fotografía"), "Fotografía de producto": ("742000", "Servicios de fotografía"),
       "Ilustración": ("741000", "Servicios de diseño especializado"), "Motion design": ("741000", "Servicios de diseño especializado"),
       "Desarrollo web": ("620100", "Servicios de consultores en informática y suministros de programas"),
       "Retoque fotográfico": ("742000", "Servicios de fotografía"), "Locución": ("900021", "Servicios de artistas y "
                                                                                           "locutores independientes"),
       "Traducción EN": ("749100", "Servicios de traducción e interpretación"),
       "Redacción": ("731009", "Servicios de publicidad n.c.p."), "Community management": ("731009", "Servicios de publicidad n.c.p."),
       "Edición de video": ("591200", "Servicios de postproducción cinematográfica"),
       "Diseño UX/UI": ("741000", "Servicios de diseño especializado"), "Animación 3D": ("591200", "Servicios de "
                                                                                             "postproducción cinematográfica"),
       "Alquiler de oficina": ("681098", "Servicios inmobiliarios realizados por cuenta propia, con bienes urbanos propios "
                                         "n.c.p."), "Abogada": ("691001", "Servicios jurídicos")}
BARRIOS = ["Palermo", "Villa Crespo", "Caballito", "Almagro", "Colegiales", "Villa Urquiza", "Chacarita", "Boedo",
           "Belgrano", "San Telmo", "Núñez", "Flores"]
CALLES = ["Thames", "Gurruchaga", "Acevedo", "Bonpland", "Humboldt", "Malabia", "Aráoz", "Lerma", "Charlone", "Conesa",
          "Zapiola", "Ciudad de la Paz", "Yatay", "Rivadavia", "Gascón", "Bulnes"]


def fiscal_address(code):
    r = R("domfiscal", code)
    return (f"{r.choice(CALLES)} {r.randint(200, 3900)}, {r.choice(['', 'piso ' + str(r.randint(1, 9)) + ' ', 'PB '])}"
            f"{'depto. ' + r.choice('ABCDEF') if r.random() < 0.7 else ''} - {r.choice(BARRIOS)}, Ciudad Autónoma de "
            f"Buenos Aires (C14{r.randint(10, 99)})").replace(",  -", " -").replace(", -", " -")


def adhesion(code):
    r = R("adh", code)
    return Dt(r.randint(2014, 2022), r.randint(1, 12), r.randint(1, 28))


def ver(code, d):
    h = D.h("monot", code, d.isoformat(), n=16).upper()
    return f"{h[:4]}-{h[4:8]}-{h[8:12]}-{h[12:]}"


def constancia_story(code, d):
    s = SUP[code]
    cat, eff, income, (a, b) = category(code, d)
    c, _ = caps(eff)
    integ, sipa, os_, tot = monthly(cat, eff)
    act = ACT[s["specialty"]]
    S = D.styles(8.6)
    st = [D.P("CONSTANCIA DE ADHESIÓN", "h1", S),
          D.P("Régimen Simplificado para Pequeños Contribuyentes (Monotributo)", "h3", S), Spacer(1, 4 * mm),
          D.kv_table([("CUIT", s["cuit"]), ("Apellido y nombre", s["name"].upper()),
                      ("Domicilio fiscal", fiscal_address(code)),
                      ("Fecha de adhesión al régimen", adhesion(code).strftime("%d/%m/%Y")),
                      ("Tipo de actividad", "Locaciones y prestaciones de servicios" if code != "S19"
                       else "Locación de inmuebles"),
                      ("Actividad principal", f"{act[0]} - {act[1]}"),
                      ("Categoría", f"{cat}"),
                      ("Vigencia de la categoría", f"desde el {eff.strftime('%d/%m/%Y')} (recategorización de "
                                                   f"{'enero' if eff.month == 2 else 'julio'} de {eff.year})"),
                      ("Ingresos brutos anuales máximos de la categoría", f"$ {D.num(c[CATS.index(cat)])}"),
                      ("Trabajador/a en relación de dependencia", "No"),
                      ("Adherentes a la obra social", "0")],
                     [70 * mm, 104 * mm], S=S, grid=True, font_size=8.6),
          Spacer(1, 5 * mm), D.P("Obligación mensual", "h3", S),
          D.table([["Componente", "Importe mensual"], ["Impuesto integrado", D.num(integ)],
                   ["Aporte al Sistema Integrado Previsional Argentino (SIPA)", D.num(sipa)],
                   ["Aporte al Sistema Nacional del Seguro de Salud", D.num(os_)], ["Total", D.num(tot)]],
                  [120 * mm, 40 * mm], right=(1,), S=S, bold_rows=(-1,)),
          Spacer(1, 6 * mm),
          D.P(f"Fecha de emisión: {d.strftime('%d/%m/%Y')} - Código de verificación: {ver(code, d)}", "s", S),
          Spacer(1, 2 * mm),
          D.P("La presente constancia acredita la adhesión al régimen a la fecha de emisión. No acredita el pago de las "
              "obligaciones mensuales. El contribuyente es responsable de recategorizarse semestralmente en función de los "
              "ingresos brutos devengados en los últimos doce meses.", "xs", S),
          Spacer(1, 6 * mm), D.qr(f"https://constancias.example.invalid/v/{ver(code, d)}", size=24 * mm)]
    return st, cat, eff, income


def folder(code):
    name = SUP[code]["name"]
    if code in P.FREELANCERS:
        return os.path.join(FREEL, D.fname(name))
    if code == "S19":
        return os.path.join(CX, "Oficina Gorriti")
    return os.path.join(PROV, "Constancias monotributo")


def fname(code, d):
    s = SUP[code]
    r = R("cfn", code, d.isoformat()).random()
    if r < 0.35:
        return f"constancia_{s['cuit'].replace('-', '')}.pdf" if r < 0.2 else f"Constancia_Monotributo_{s['cuit'].replace('-', '')}.pdf"
    mon = MESES[d.month - 1][:3]
    return f"Constancia monotributo - {s['name']} ({mon}-{d.year}).pdf"


def schedule():
    """[(code, date)] when each constancia was issued."""
    out = []
    for code, (kind, d, *_rest) in P.FREELANCERS.items():
        out.append((code, d - dt.timedelta(days=R("cd", code).randint(1, 6))))
    for code, (d, *_rest) in V.ALTA.items():
        if SUP[code]["vat_status"] == "MT" and code not in P.FREELANCERS:
            out.append((code, d - dt.timedelta(days=R("cd2", code).randint(1, 4))))
    active26 = {r["proveedor"] for r in REC if r["fecha"] >= "2026-01-01" and SUP[r["proveedor"]]["vat_status"] == "MT"}
    for code in sorted(active26):
        if code == "S23":
            continue
        out.append((code, Dt(2026, 3, 2) + dt.timedelta(days=R("c26", code).randint(0, 14))))
    out.append(("S09", Dt(2026, 9, 14)))
    return sorted(set(out), key=lambda x: (x[1], x[0]))


def build(code, d):
    build._seen = getattr(build, "_seen", set())
    st, cat, eff, income = constancia_story(code, d)
    path = os.path.join(folder(code), fname(code, d))
    base, ext = os.path.splitext(path)
    k = 2
    while path in build._seen:          # the same default name downloaded twice: the browser adds " (2)"
        path = f"{base} ({k}){ext}"
        k += 1
    build._seen.add(path)
    D.build_pdf(path, st, title="Constancia de adhesión", author="", creator="Constancias en línea", margins=(22, 22, 22, 22))
    return path, cat, eff, income


def run(only=None):
    build._seen = set()
    rows, docs = [], []
    for code, d in schedule():
        if only and code not in only:
            continue
        path, cat, eff, income = build(code, d)
        c, _ = caps(eff)
        eff2, (a, b) = recat_date(d)
        bs = bs_income(code, a, b)
        cap = c[CATS.index(cat)]
        trap = ""
        if code == "S09" and d >= Dt(2026, 8, 1):
            trap = (f"TRAMPA: Brote Sur sola le pagó $ {D.num(bs)} entre {a.strftime('%d/%m/%Y')} y {b.strftime('%d/%m/%Y')}, "
                    f"por encima del tope de la categoría {cat} ($ {D.num(cap)}); no se recategorizó")
        rows.append(dict(proveedor=code, nombre=SUP[code]["name"], cuit=SUP[code]["cuit"], fecha_emision=d.isoformat(),
                         categoria=cat, vigencia_desde=eff.isoformat(), tope_categoria=cap,
                         facturado_a_brote_sur_12m=bs, periodo_12m=f"{a.isoformat()}/{b.isoformat()}", trampa=trap,
                         ruta=os.path.relpath(path, os.path.dirname(os.path.dirname(os.path.dirname(CX))))))
        docs.append(path)
    return rows, docs
