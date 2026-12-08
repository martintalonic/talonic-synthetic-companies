"""Brote Sur proposals: templates around the per-proposal content.

A brief is a function brief(v) -> dict registered with @group(ids...). The template adds what every Brote Sur
proposal has and what must agree with the rest of the data set: cover and date (from propuestas.csv), credentials
for prospects and new clients (clients and delivered projects at that date), changes against the previous version
(computed from the items), investment (tied to importe_neto), terms per client (payment days, invoice letter, VAT
status, CUIT), next steps and acceptance."""
import datetime as dt
from decimal import Decimal

from .base import CLI, PROY, PEOPLE, CUIT, TEL, WEB, RAZON, dd
from .propuestas import It, PROP_BY_ID, price, fm, fdate  # noqa: F401  (It re-exported for the brief modules)

REG = {}        # proposal id -> (brief_fn, version)
EXPLICIT = {}   # proposal id -> fn() returning a complete spec (the approved samples)


def group(*ids):
    def deco(fn):
        for pid in ids:
            REG[pid] = (fn, int(PROP_BY_ID[pid]["version"]))
        return fn
    return deco


def versions_of(pid):
    base = pid.rsplit("-v", 1)[0]
    return sorted(int(r["version"]) for k, r in PROP_BY_ID.items() if k.rsplit("-v", 1)[0] == base and "-v" in k)


# ------------------------------------------------------------------ credentials at a date
CASES = {
    "P-25-01": ("campaign", "Lácteos del Plata · Verano a sorbos (2025)",
                "Campaña de verano para la línea bebibles: spot, reels, vía pública en Córdoba y kit para kioscos.",
                "Lácteos del Plata · summer 2025", "Summer campaign for a dairy drinks line: TV spot, reels, out-of-home and point of sale."),
    "P-25-02": ("campaign", "Bodega Cuesta Alta · Vendimia 2025",
                "Campaña de Vendimia: concepto, fotos en viñedo, piezas para redes y material para la bodega.",
                "Bodega Cuesta Alta · harvest 2025", "Harvest campaign for a Mendoza winery: concept, vineyard photography, social and on-site materials."),
    "P-25-03": ("packaging", "Andina Farma · packaging línea OTC (2025)",
                "Rediseño de packaging de 11 SKU de venta libre, con sistema de colores por necesidad y textos regulatorios.",
                "Andina Farma · OTC packaging", "Packaging redesign for 11 over-the-counter SKUs, with a color system by need state."),
    "P-25-04": ("branding", "Hotel Alameda · rebranding (2025)",
                "Nueva identidad del hotel boutique de Salta y aplicación en señalética, papelería y sitio de reservas.",
                "Hotel Alameda · rebrand", "New identity for a boutique hotel in Salta, rolled out to signage, stationery and the booking site."),
    "P-25-05": ("campaign", "Turismo Glaciar · temporada de invierno 2025",
                "Campaña para vender excursiones de invierno en El Calafate: fotos, reels y piezas para agencias.",
                "Turismo Glaciar · winter 2025", "Winter campaign for a Patagonian tour operator: photography, reels and agency kit."),
    "P-25-06": ("editorial", "Northfield Outdoor · catálogo Spring 2026",
                "Diseño y retoque del catálogo de 44 páginas para una marca outdoor de Denver, EE.UU.",
                "Northfield Outdoor · Spring 2026 catalog", "44-page dealer catalog and social launch kit for an outdoor brand in Denver."),
    "P-25-07": ("campaign", "Grupo Ribera · lanzamiento Ribera Norte (2025)",
                "Lanzamiento de la segunda torre: identidad del proyecto, renders, landing y pauta digital.",
                "Grupo Ribera · Ribera Norte launch", "Real estate launch: project identity, renders, landing page and paid media."),
    "P-25-08": ("editorial", "Cooperativa La Unión · memoria y balance 2024",
                "Diseño editorial de la memoria anual: 56 páginas, infografías y versión digital.",
                "Cooperativa La Unión · annual report", "56-page annual report with infographics and a digital version."),
    "P-25-09": ("campaign", "Lácteos del Plata · lanzamiento sin lactosa (2025)",
                "Campaña de primavera para la nueva línea sin lactosa, con pauta digital gestionada por Brote Sur.",
                "Lácteos del Plata · lactose-free launch", "Spring launch of a lactose-free line, with paid media managed by us."),
    "P-25-10": ("branding", "Café Alfaro · marca y packaging (2025)",
                "Marca, packaging y fotos de producto para una tostadora de especialidad que vende en su local y a cafeterías.",
                "Café Alfaro · brand and packaging", "Brand identity, packaging and product photography for a specialty coffee roaster."),
    "P-25-12": ("social", "Northfield Outdoor · Holiday 2025",
                "Contenido para redes de la temporada de fiestas: fotos, reels y piezas para mail.",
                "Northfield Outdoor · Holiday 2025", "Holiday social content: stills, reels and email assets."),
    "P-25-13": ("branding", "Mar Abierto Estudio · ilustraciones (2025)",
                "Serie de ilustraciones para el sitio de un estudio de arquitectura de València.",
                "Mar Abierto Estudio · illustrations", "Illustration series for the website of an architecture studio in Valencia, Spain."),
    "P-25-14": ("campaign", "Gimnasios Pulso · «Pulso 2026»",
                "Campaña de verano para seis sedes en Rosario: concepto, fotos, reels y piezas para cada sede.",
                "Gimnasios Pulso · summer campaign", "Summer campaign for a six-location gym chain in Rosario."),
    "P-25-15": ("campaign", "Editorial Cometa · colección juvenil (2025)",
                "Lanzamiento de una colección de novelas juveniles: identidad de la colección, booktrailers y piezas para librerías.",
                "Editorial Cometa · YA collection", "Launch of a young-adult book series: series identity, trailers and bookstore materials."),
    "P-26-01": ("web", "Colegio Los Aromos · sitio institucional (2026)",
                "Sitio de 8 secciones con recorrido de admisiones, formulario y agenda de visitas, home en inglés.",
                "Colegio Los Aromos · website", "Bilingual school website with an admissions flow and visit booking."),
    "P-26-02": ("campaign", "Bodega Cuesta Alta · Vendimia 2026",
                "Segunda campaña de Vendimia, con pauta en Mendoza y contenido en el viñedo.",
                "Bodega Cuesta Alta · harvest 2026", "Second harvest campaign, with paid media in Mendoza."),
    "P-26-03": ("campaign", "Grupo Ribera · lanzamiento Ribera Sur (2026)",
                "Lanzamiento de un desarrollo de 120 unidades: concepto, renders, sala de ventas y pauta digital.",
                "Grupo Ribera · Ribera Sur launch", "Launch of a 120-unit development: concept, renders, sales gallery and paid media."),
    "P-26-04": ("web", "Estudio Ferrari · identidad y sitio (2026)",
                "Identidad y sitio para un estudio contable de CABA.",
                "Estudio Ferrari · identity and website", "Identity and website for an accounting firm in Buenos Aires."),
    "P-26-05": ("campaign", "Turismo Glaciar · temporada de invierno 2026",
                "Segunda temporada de invierno: reels en el glaciar y kit para agencias de viaje.",
                "Turismo Glaciar · winter 2026", "Second winter season: reels on the glacier and a travel-agency kit."),
    "P-26-06": ("social", "Northfield Outdoor · Summer 2026",
                "Contenido para redes de la colección de verano.",
                "Northfield Outdoor · Summer 2026", "Social content for the summer collection."),
    "P-26-08": ("branding", "Kunan Tech · lanzamiento de app (2026)",
                "Marca de producto, sistema visual de la app y campaña de lanzamiento para una fintech de Córdoba.",
                "Kunan Tech · app launch", "Product brand, app visual system and launch campaign for a fintech in Córdoba."),
    "P-26-09": ("campaign", "Lácteos del Plata · Día del Niño 2026",
                "Campaña dirigida a madres y padres, respetando la ley de etiquetado frontal.",
                "Lácteos del Plata · Children's Day", "Children's Day campaign aimed at parents, within front-of-pack labeling rules."),
    "P-26-10": ("editorial", "Cooperativa La Unión · memoria y balance 2025",
                "Segunda memoria anual con la cooperativa: 64 páginas y versión web.",
                "Cooperativa La Unión · annual report 2025", "Second annual report: 64 pages and a web version."),
    "P-26-11": ("branding", "Mar Abierto Estudio · kit de marca para app (2026)",
                "Kit de marca e íconos para la app de un estudio de València.",
                "Mar Abierto Estudio · app brand kit", "Brand kit and icon set for a studio's app in Valencia."),
    "P-26-12": ("campaign", "Hotel Alameda · temporada alta 2026",
                "Campaña de temporada alta para el hotel: fotos, reels y piezas para agencias.",
                "Hotel Alameda · high season", "High-season campaign for a boutique hotel in Salta."),
    "P-26-13": ("packaging", "Andina Farma · packaging dermocosmética (2026)",
                "Packaging de una línea dermocosmética de 9 SKU.",
                "Andina Farma · skincare packaging", "Packaging for a 9-SKU dermocosmetic line."),
    "P-26-14": ("campaign", "Cervecería Lupular · cerveza de temporada (2026)",
                "Etiqueta y lanzamiento de una cerveza de temporada en Bariloche.",
                "Cervecería Lupular · seasonal beer", "Label and launch of a seasonal beer in Bariloche."),
    "P-26-15": ("social", "Northfield Outdoor · Holiday 2026",
                "Contenido de fiestas para redes y mail.",
                "Northfield Outdoor · Holiday 2026", "Holiday social and email content."),
}


# long-running retainer work, used when there are not enough delivered projects before a date
RETAINER_CASES = [
    ("R1", "campaign", "Lácteos del Plata · marca y redes desde 2019",
     "Gestión de redes, campañas estacionales y material de punto de venta para una láctea de Córdoba.",
     "Lácteos del Plata · since 2019", "Social media, seasonal campaigns and point-of-sale materials for a dairy brand."),
    ("R3", "campaign", "Grupo Ribera · desarrollos inmobiliarios desde 2021",
     "Comunicación de los lanzamientos del grupo: identidad de cada proyecto, renders, salas de venta y pauta digital.",
     "Grupo Ribera · since 2021", "Launch communication for a real estate developer: project identities, renders and paid media."),
    ("R6", "social", "Clínica Sonrisa Norte · redes y contenidos desde 2023",
     "Calendario de contenidos, fotos del equipo y campañas de prevención para una clínica odontológica.",
     "Clínica Sonrisa Norte · since 2023", "Content calendar and prevention campaigns for a dental clinic."),
    ("R8", "social", "Fundación Puentes Verdes · comunicación desde 2024",
     "Redes, informe anual y campañas de donación para una fundación ambiental.",
     "Fundación Puentes Verdes · since 2024", "Social media, annual report and donation campaigns for an environmental foundation."),
]


def clients_at(d, exclude=None):
    out = []
    for code, c in CLI.items():
        if code == exclude or code == "P11":
            continue
        since = dd(c["client_since"])
        until = dd(c["client_until"]) if c["client_until"] else None
        if since <= d and (until is None or until >= d):
            out.append(c["trade_name"])
    return out


def cases_at(d, tags=None, exclude=None, n=2, lang="es"):
    rows = []
    for pid, (tag, h_es, b_es, h_en, b_en) in CASES.items():
        p = PROY[pid]
        if not p["delivered"] or dd(p["delivered"]) >= d or p["client"] == exclude:
            continue
        rows.append((dd(p["delivered"]), tag, (h_es, b_es) if lang == "es" else (h_en, b_en)))
    rows.sort(key=lambda r: r[0], reverse=True)
    pref = [r for r in rows if tags and r[1] in tags] + [r for r in rows if not tags or r[1] not in tags]
    out = [r[2] for r in pref[:n]]
    for code, tag, h_es, b_es, h_en, b_en in sorted(RETAINER_CASES, key=lambda r: (not tags or r[1] not in tags)):
        if len(out) >= n:
            break
        if code != exclude and dd(CLI[code]["client_since"]) <= d:
            out.append((h_es, b_es) if lang == "es" else (h_en, b_en))
    return out


def needs_creds(row):
    c = CLI.get(row["client"])
    return c is None or dd(c["client_since"]) > dd(row["fecha"])


def creds_slide(row, tags, lang="es"):
    d = dd(row["fecha"])
    names = clients_at(d, row["client"])[:12]
    n_staff = 15 if d >= dt.date(2026, 3, 2) else 14
    if lang == "en":
        return {"t": "creds", "kicker": "About us", "title": "Brote Sur in a nutshell",
                "intro": f"A Buenos Aires communications agency founded in 2016: {n_staff} people across strategy, design, copywriting, "
                         "video production and digital media, working with brands across Argentina and abroad.",
                "clients_label": "Some clients", "cases_label": "Recent work", "clients": names,
                "cases": cases_at(d, tags, row["client"], lang="en")}
    return {"t": "creds", "kicker": "Quiénes somos", "title": "Brote Sur en una slide",
            "intro": f"Agencia de comunicación con base en Palermo, fundada en 2016. Somos {n_staff} personas entre estrategia, diseño, "
                     "redacción, producción audiovisual y medios digitales, y trabajamos con marcas de todo el país.",
            "clients": names, "cases": cases_at(d, tags, row["client"])}


def creds_blocks(row, tags):
    d = dd(row["fecha"])
    n_staff = 15 if d >= dt.date(2026, 3, 2) else 14
    cs = cases_at(d, tags, row["client"])
    return [("h1", "Quiénes somos"),
            ("p", f"Brote Sur es una agencia de comunicación con base en Palermo, Buenos Aires, fundada en 2016. Somos un equipo de {n_staff} "
                  "personas entre estrategia, diseño, redacción, producción audiovisual y medios digitales, y trabajamos con marcas de "
                  "consumo masivo, turismo, salud, educación y servicios de todo el país."),
            ("h2", "Algunos clientes"), ("p", " · ".join(clients_at(d, row["client"])[:12])),
            ("h2", "Proyectos recientes"), ("bul", [f"<b>{h}.</b> {b}" for h, b in cs])]


# ------------------------------------------------------------------ terms per client
COND = {"RI": "Responsable inscripto", "EX": "IVA exento", "MT": "Monotributista", "EXT": "Cliente del exterior"}


def _year(row):
    return max(2025, dd(row["fecha"]).year)


def terms_es(row, b):
    c = CLI.get(row["client"])
    year = _year(row)
    cur = row["moneda"]
    if cur == "EUR":
        out = ["<b>Facturación:</b> 100% a la entrega de los archivos finales.",
               f"<b>Pago:</b> transferencia internacional a {c['pay_days'] if c else 30} días de la fecha de factura "
               "(Banco del Plata Austral S.A., SWIFT BPAUARBAXXX; datos completos en la factura).",
               "<b>Factura:</b> tipo E (exportación de servicios), sin IVA argentino. Si corresponde, el IVA español lo liquida el cliente por inversión del sujeto pasivo.",
               "<b>Validez:</b> 15 días."]
    else:
        days = c["pay_days"] if c else "15"
        out = [b.get("billing_es") or "<b>Facturación:</b> 50% de anticipo a la aprobación y 50% a la entrega final.",
               f"<b>Pago:</b> transferencia bancaria a {days} días de la fecha de factura.",
               "<b>Validez de la propuesta:</b> 15 días corridos.",
               f"<b>Cambios:</b> dos rondas de ajustes por pieza. Rondas adicionales: hora de diseño senior {fm(price('h_sr', year))} + IVA."]
    out += b.get("terms_extra", [])
    if b.get("not_included"):
        out.append("<b>No incluye:</b> " + b["not_included"])
    return out


def terms_en(row, b):
    c = CLI.get(row["client"])
    rate = price("h_usd", _year(row))
    out = ["<b>Billing:</b> 100% on delivery of final files.",
           f"<b>Payment:</b> wire transfer, net {c['pay_days'] if c else 30}. Banco del Plata Austral S.A., SWIFT BPAUARBAXXX (full details on the invoice).",
           "<b>Invoice:</b> type E (export of services), issued by Brote Sur Comunicación S.R.L., Buenos Aires, Argentina.",
           "<b>Validity:</b> 15 days.",
           f"<b>Revisions:</b> two rounds per asset. Extra work at USD {rate}/hour, always quoted first.",
           "<b>Ownership:</b> all rights to the final files transfer to the client upon payment."]
    out += b.get("terms_extra", [])
    if b.get("not_included"):
        out.append("<b>Not included:</b> " + b["not_included"])
    return out


def bill_foot(row, lang):
    c = CLI.get(row["client"])
    if not c:
        return None
    if lang == "en":
        from .base import CLI_DOM
        return f"<b>Bill to:</b> {c['legal_name']} · {CLI_DOM[c['code']].replace(' - Estados Unidos', ', USA')} · {c['foreign_tax_id']}."
    tax = f"CUIT {c['cuit']}" if c["cuit"] else c["foreign_tax_id"]
    return (f"<b>Datos de facturación:</b> {c['legal_name']} · {tax} · {COND[c['vat_status']]} · Factura {c['invoice_letter']}. "
            f"Emite {RAZON}, CUIT {CUIT}.")


def invest_note(row, b, lang):
    year = _year(row)
    cur = row["moneda"]
    if cur == "USD":
        base = (f"Rate: USD {price('h_usd', year)} per design hour ({year} rate for international clients). Prices in US dollars. "
                "Export of services: invoice type E, no VAT or sales tax charged.")
    elif cur == "EUR":
        base = "Valores en euros. Exportación de servicios: factura E, sin IVA argentino."
    else:
        base = f"Valores en pesos argentinos, netos de IVA, según tarifario {year}."
    return (base + " " + b.get("invest_extra", "")).strip()


# ------------------------------------------------------------------ assembling a proposal
def _client_name(row):
    c = CLI.get(row["client"])
    return c["trade_name"] if c else row["prospecto"]


def _legal(row):
    c = CLI.get(row["client"])
    return c["legal_name"] if c else row["prospecto"]


def _folder(row):
    pid = row["id"]
    if pid.startswith("PROP-25"):
        return "2025"
    if pid.startswith("PROP-26"):
        return "2026"
    return row["fecha"][:4]


def _prev(pid, fn, v):
    if v <= 1:
        return None
    base = pid.rsplit("-v", 1)[0]
    pb = fn(v - 1)
    return {"id": f"{base}-v{v - 1}", "items": pb["items"], "p0": pb.get("p0"), "mode": pb.get("mode", "mgmt")}


def _check_why(spec, b, v):
    if v <= 1:
        return
    from .propuestas import fit, diff
    prow, row = PROP_BY_ID[spec["prev"]["id"]], PROP_BY_ID[spec["id"]]
    from .base import money
    a = fit(spec["prev"]["items"], money(prow["importe_neto"]), max(2025, dd(prow["fecha"]).year), spec["prev"].get("mode", "mgmt"),
            spec["prev"].get("p0"), seed=(spec["prev"]["id"],))
    n = fit(spec["items"], money(row["importe_neto"]), max(2025, dd(row["fecha"]).year), spec.get("mode", "mgmt"), spec.get("p0"),
            seed=(spec["id"],))
    missing = [t for t, *_ in diff(a, n) if t != "__adj__" and t not in b["changes"][1]]
    assert not missing, (spec["id"], "sin motivo para", missing)


def deck(pid):
    fn, v = REG[pid]
    b = fn(v)
    row = PROP_BY_ID[pid]
    lang = b.get("lang", "es")
    au = PEOPLE[row["autor"]]
    multi = len(versions_of(pid)) > 1
    d = dd(row["fecha"])
    name, role = b["contact"]
    if lang == "en":
        dl = fdate(d, "en") + (f" · Version {v}" if multi else "")
        small = f"Prepared by {au['name']} for {name}, {role}"
    else:
        dl = fdate(d) + (f" · Versión {v}" + (f" ({b['vlabel']})" if b.get("vlabel") else "") if multi else "")
        small = f"Preparado por {au['name']} para {name}, {role}"
    cl = _client_name(row)
    slides = [{"t": "cover", "eyebrow": b.get("eyebrow") or (("Proposal · " if lang == "en" else "Propuesta · ") + cl),
               "title": b["title"], "sub": b.get("sub"), "size": b.get("title_size", 38), "date_line": dl, "small": small}]
    if b.get("creds", needs_creds(row)):
        slides.append(creds_slide(row, b.get("creds_tags"), lang))
    slides += b["slides"]
    if v > 1:
        intro, why = b["changes"]
        slides.append({"t": "changes", "kicker": ("Version " if lang == "en" else "Versión ") + str(v),
                       "title": f"What changed from v{v - 1}" if lang == "en" else f"Qué cambió respecto de la v{v - 1}",
                       "intro": intro, "why": dict(why, **({} if "__adj__" in why else
                                                            {"__adj__": "Recalculated on the new scope." if lang == "en" else "Se recalcula sobre el nuevo alcance."}))})
    slides.append({"t": "invest", "kicker": "Investment" if lang == "en" else "Inversión",
                   "title": "Investment" if lang == "en" else "Inversión", "note": invest_note(row, b, lang)})
    tl = terms_en(row, b) if lang == "en" else terms_es(row, b)
    half = (len(tl) + 1) // 2
    slides.append({"t": "terms", "kicker": "Terms" if lang == "en" else "Condiciones",
                   "title": "Terms" if lang == "en" else "Condiciones comerciales", "cols": [tl[:half], tl[half:]],
                   "bsize": 10 if len(tl) > 8 else 10.5, "foot": bill_foot(row, lang)})
    if b.get("next"):
        slides.append({"t": "numbered", "kicker": "Next steps" if lang == "en" else "Próximos pasos",
                       "title": "Next steps" if lang == "en" else "Cómo seguimos", "w": 560, "items": b["next"]})
    slides.append({"t": "thanks", "title": "Thank you." if lang == "en" else "Gracias.",
                   "lines": [au["name"], (b.get("author_title") or au["title"]) + " · Brote Sur", au["email"], TEL],
                   **({"foot": "Buenos Aires, Argentina  ·  " + WEB} if lang == "en" else {})})
    spec = {"id": pid, "format": "deck", "lang": lang, "folder": _folder(row), "file": b["file"],
            "doc_title": b.get("doc_title") or b["file"].rsplit(".", 1)[0],
            "footer": b.get("footer") or (f"{cl} · {b.get('short', b['title'])} · " + ("Proposal" if lang == "en" else "Propuesta")
                                          + (f" v{v}" if multi else "") + ("" if lang == "en" else " · Confidencial")),
            "items": b["items"], "mode": b.get("mode", "mgmt"), "p0": b.get("p0"),
            "adj_label": b.get("adj_label") or ("Project management & coordination" if lang == "en" else
                                                "Dirección de proyecto y gestión de producción"),
            "slides": slides, "prev": _prev(pid, fn, v)}
    _check_why(spec, b, v)
    return spec


def doc(pid):
    fn, v = REG[pid]
    b = fn(v)
    row = PROP_BY_ID[pid]
    au = PEOPLE[row["autor"]]
    d = dd(row["fecha"])
    multi = len(versions_of(pid)) > 1
    name, role = b["contact"]
    meta = [("Para", f"{name} · {role}")]
    if b.get("org_line"):
        meta.append((b.get("org_label", "Empresa"), b["org_line"]))
    meta.append(("Fecha", fdate(d)))
    if v > 1:
        prow = PROP_BY_ID[f"{pid.rsplit('-v', 1)[0]}-v{v - 1}"]
        meta.append(("Reemplaza a", f"Propuesta versión {v - 1} del {fdate(dd(prow['fecha']))}"))
    meta += [("Preparado por", f"{au['name']}, {b.get('author_title') or au['title']}"), ("Validez", "15 días")]
    sub = b.get("sub") or _client_name(row)
    if multi and not b.get("hide_version"):
        sub += f" · Versión {v}" + (f" ({b['vlabel']})" if b.get("vlabel") else "")
    blocks = [("title", b["title"], sub), ("meta", meta)]
    body = list(b["blocks"])
    if v > 1:
        intro, why = b["changes"]
        ch = [("h1", f"Qué cambió respecto de la versión {v - 1}"), ("p", intro),
              ("changes", dict(why, **({} if "__adj__" in why else {"__adj__": "Se recalcula sobre el nuevo alcance."})))]
        h1s = [i for i, x in enumerate(body) if x[0] == "h1"]
        at = h1s[1] if len(h1s) > 1 and b.get("changes_after_first", True) else 0
        body = body[:at] + ch + body[at:]
    if b.get("creds", needs_creds(row) and not b.get("short")):
        body = creds_blocks(row, b.get("creds_tags")) + body
    blocks += body
    blocks += [("h1", "Inversión"), ("invest", invest_note(row, b, "es"))]
    blocks += [("h1", "Forma de pago y condiciones" if not b.get("short") else "Forma de pago y plazos"), ("bul", terms_es(row, b))]
    if b.get("closing"):
        blocks += b["closing"]
    if not b.get("short"):
        blocks += [("h1", "Aceptación"),
                   ("p", b.get("accept") or "Si están de acuerdo, nos devuelven esta propuesta firmada o nos confirman por mail y arrancamos."),
                   ("sign", (f"Por {_legal(row)}", f"Por {RAZON}"))]
    # number the h1 sections
    k = 0
    out = []
    for x in blocks:
        if x[0] == "h1" and not b.get("short"):
            k += 1
            x = ("h1", f"{k}. {x[1]}")
        out.append(x)
    spec = {"id": pid, "format": "doc", "lang": "es", "folder": _folder(row), "file": b["file"],
            "doc_title": b.get("doc_title") or b["file"].rsplit(".", 1)[0],
            "header_right": b.get("header_right") or f"{b.get('short_title', 'Propuesta')} · {_client_name(row)} · {MES[d.month - 1]} {d.year}",
            "items": b["items"], "mode": b.get("mode", "mgmt"), "p0": b.get("p0"),
            "adj_label": b.get("adj_label") or "Dirección de proyecto y gestión", "blocks": out, "prev": _prev(pid, fn, v)}
    _check_why(spec, b, v)
    return spec


MES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def spec_for(pid):
    if pid in EXPLICIT:
        return EXPLICIT[pid]()
    fn, v = REG[pid]
    kind = fn(v).get("kind", "deck")
    return deck(pid) if kind == "deck" else doc(pid)
