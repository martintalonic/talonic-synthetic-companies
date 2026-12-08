"""Brote Sur - Clientes/<cliente>/: content calendars (grillas), monthly reports, client briefs, project trackers,
signed delivery notes and media plans.

Everything ties to the truth: the scope of each retainer (contratos_abono.csv, plus the extra reels Lácteos asked for
from March 2026, H11), projects (proyectos.csv), received invoices (comprobantes_recibidos.csv), media spend
(pauta.csv and the card lines in gastos_tarjeta.csv). Social media figures are fictional but internally consistent:
followers accumulate month to month, and the monthly totals in a report are the sum of the posts in its grilla."""
import calendar
import datetime as dt
import os
import re
from collections import Counter
from decimal import Decimal

from .base import D, DRIVE, CLI, CONT, PEOPLE, MESES, R, dd
from . import cli_banks as CB

CLIENTES = os.path.join(DRIVE, "Clientes")
FOLDER = {"R1": "Lácteos del Plata", "R2": "Bodega Cuesta Alta", "R3": "Grupo Ribera", "R4": "Ferretería Ombú",
          "R5": "Tienda Maleva", "R6": "Clínica Sonrisa Norte", "R7": "Cervecería Lupular", "R8": "Fundación Puentes Verdes",
          "P1": "Andina Farma", "P2": "Hotel Alameda", "P3": "Cooperativa La Unión", "P4": "Estudio Ferrari",
          "P5": "Turismo Glaciar", "P6": "Café Alfaro", "P7": "Gimnasios Pulso", "P8": "Editorial Cometa", "P9": "Kunan Tech",
          "P10": "Colegio Los Aromos", "P11": "Martín Echeverría", "P12": "Norte Grande (Distribuidora)",
          "X1": "Northfield Outdoor (USA)", "X2": "Mar Abierto Estudio (Valencia)"}
DIAS_C = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]


def ym(y, m):
    return f"{y}-{m:02d}"


def prev(y, m, k=1):
    for _ in range(k):
        y, m = (y - 1, 12) if m == 1 else (y, m - 1)
    return y, m


# ------------------------------------------------------------------ retainer scope per month
EXTRA_REELS = {"R1": ((2026, 3), 2),          # H11 / MEET-06: +2 reels a month from March 2026, same fee
               "R2": ((2026, 2), 1, (2026, 3))}  # Adenda 1 CT-R2-2025 (DOC-032): +1 reel in Feb and Mar 2026, same fee


def contract(client, y, m):
    k = ym(y, m)
    for c in CONT:
        if c["client"] == client and c["inicio"][:7] <= k and (not c["fin"] or c["fin"][:7] >= k):
            return c
    return None


def scope(client, y, m):
    """(piezas, reels) promised by the contract in force, and the reels actually produced."""
    c = contract(client, y, m)
    if not c and (y, m) < (2025, 1):           # the retainer existed before the data starts: same scope as the first contract
        c = min((c for c in CONT if c["client"] == client), key=lambda c: c["inicio"], default=None)
    if not c:
        return None
    piezas = int(re.search(r"(\d+) piezas/mes", c["alcance"]).group(1))
    rm = re.search(r"(\d+) reels/mes", c["alcance"])
    reels = int(rm.group(1)) if rm else 0
    extra = 0
    e = EXTRA_REELS.get(client)
    if e and e[0] <= (y, m) <= (e[2] if len(e) > 2 else (9999, 12)):
        extra = e[1]
    return {"contrato": c["contrato"], "piezas": piezas, "reels": reels, "reels_prod": reels + extra, "extra": extra}


# ------------------------------------------------------------------ calendar skeleton (dates and formats)
ANCHORS = {("R1", 2026, 3): {8: "Post"}}      # dated content that must land on its day (8M)
BLACKOUT = {(3, 24), (4, 2)}                 # no brand posts on 24/3 and 2/4


def slots(client, y, m):
    """The month's publications without text: [{n, fecha, hora, formato, red}] sorted by date and time."""
    sc = scope(client, y, m)
    ns, nc = CB.cfg(client, "stories", 0), CB.cfg(client, "carruseles", 0)
    nets = CB.cfg(client, "nets")
    hours = CB.cfg(client, "hours", {})
    black = BLACKOUT | set(map(tuple, CB.cfg(client, "blackout", [])))
    nreels = sc["reels_prod"]
    npost = sc["piezas"] - ns - nc
    feed = npost + nc + nreels
    ndays = calendar.monthrange(y, m)[1]
    days = [d for d in range(1, ndays + 1) if dt.date(y, m, d).weekday() != 6 and (m, d) not in black]
    pick = [days[min(len(days) - 1, round(i * len(days) / feed))] for i in range(feed)]
    pick = sorted(set(pick))
    k = 0
    while len(pick) < feed:                    # fill collisions with the first free days
        if days[k] not in pick:
            pick.append(days[k])
        k += 1
    pick.sort()
    fmt = [None] * feed
    for i in range(nreels):
        fmt[min(feed - 1, round((i + 0.5) * feed / nreels))] = "Reel"
    free = [i for i in range(feed) if fmt[i] is None]
    for i in range(nc):
        fmt[free[round((i + 0.6) * len(free) / nc) - 1]] = "Carrusel"
    fmt = [f or "Post" for f in fmt]
    anc = dict(ANCHORS.get((client, y, m), {}))
    if (client, y, m) not in TEXT:
        anc.update(CB.anchors(client, y, m))
    taken = set()
    for d, f in sorted(anc.items()):
        if f in ("Historias", "Newsletter"):
            continue
        j = min((i for i in range(feed) if i not in taken), key=lambda i: (fmt[i] != f, abs(pick[i] - d)))
        pick[j] = d
        taken.add(j)
    order = sorted(range(feed), key=lambda i: pick[i])
    pick, fmt = [pick[i] for i in order], [fmt[i] for i in order]
    rr = R("slots", client, y, m)
    out = []
    for d, f in zip(pick, fmt):
        ch = rr.choice(hours.get("Post") or ["12:30", "19:00"])      # one draw per slot, as the first version did
        hs = hours.get(f) or {"Reel": ["20:00"], "Carrusel": ["12:30"], "Post": ["12:30", "19:00"]}[f]
        hora = ch if f == "Post" else hs[0] if len(hs) == 1 else R("hora", client, y, m, d, f).choice(hs)
        out.append({"fecha": dt.date(y, m, d), "hora": hora, "formato": f, "red": nets[f]})
    feed_days = [o["fecha"] for o in out if o["formato"] != "Reel"]
    st_days = [d for d, f in anc.items() if f == "Historias"]
    for i in range(ns):
        d = feed_days[min(len(feed_days) - 1, round((i + 0.5) * len(feed_days) / ns))]
        if i < len(st_days):
            d = dt.date(y, m, sorted(st_days)[i])
        out.append({"fecha": d, "hora": (hours.get("Historias") or ["10:00"])[0], "formato": "Historias", "red": nets["Historias"]})
    nl = CB.cfg(client, "newsletter")
    if nl:
        d = dt.date(y, m, 1)
        while d.weekday() != nl.get("weekday", 1):
            d += dt.timedelta(days=1)
        d += dt.timedelta(days=7 * (nl.get("week", 2) - 1))
        while not CB.bd(d):
            d += dt.timedelta(days=1)
        out.append({"fecha": d, "hora": nl.get("hora", "09:00"), "formato": "Newsletter", "red": nl.get("red", "Mail")})
    out.sort(key=lambda o: (o["fecha"], o["hora"]))
    for i, o in enumerate(out, 1):
        o["n"] = i
    return out


# ------------------------------------------------------------------ social figures
NETS = {"IG": "Instagram", "FB": "Facebook", "TT": "TikTok", "LI": "LinkedIn"}
_TOK = {"IG": "IG", "Instagram": "IG", "FB": "FB", "Facebook": "FB", "TT": "TT", "TikTok": "TT", "LI": "LI",
        "LinkedIn": "LI"}


def nets_in(red):
    return [_TOK[t] for t in re.findall(r"[A-Za-z]+", red or "") if t in _TOK]


def soc(client):
    return CB.cfg(client, "soc")


def primary(client):
    return CB.cfg(client, "primary", "IG")


def followers(client, net, y, m):
    base, g = soc(client)[net]
    boost = CB.cfg(client, "boost", {})
    if (y, m) < (2024, 12):            # before the data starts: walk back from the December 2024 base
        f, yy, mm = base, 2024, 12
        while (yy, mm) > (y, m):
            pct = g * R("folb", client, net, yy, mm).uniform(0.55, 1.35)
            f = round(f / (1 + pct / 100))
            yy, mm = (yy - 1, 12) if mm == 1 else (yy, mm - 1)
        return f
    f, yy, mm = base, 2025, 1
    while (yy, mm) <= (y, m):
        rr = R("fol", client, net, yy, mm)
        pct = g * rr.uniform(0.55, 1.35) + boost.get(ym(yy, mm), 0) * (2.2 if net == "TT" else 1)
        f = round(f * (1 + pct / 100))
        yy, mm = (yy + 1, 1) if mm == 12 else (yy, mm + 1)
    return f


def subscribers(client, y, m):
    a, b = CB.cfg(client, "newsletter")["subs"]
    ms = CB.months(client)
    k = ms.index((y, m)) / max(1, len(ms) - 1) if (y, m) in ms else 0
    return round(a + (b - a) * k + R("subs", client, y, m).randint(-30, 30))


def post_metrics(client, y, m, o):
    """Per-post figures: the client's main network first (IG, or LinkedIn for Ombú), then the second network where the
    post also ran (TikTok for reels; Facebook, Instagram or LinkedIn for the rest). Newsletters: opens and clicks."""
    rr = R("pm", client, y, m, o["n"], o["formato"])
    S, prim = soc(client), primary(client)
    fig = followers(client, prim, y, m)
    sec = [n for n in nets_in(o["red"]) if n != prim and n in S]
    f = o["formato"]
    if f == "Newsletter":
        subs = subscribers(client, y, m)
        opens = round(subs * rr.uniform(0.34, 0.42))
        clicks = round(opens * rr.uniform(0.07, 0.12))
        return {"alcance": opens, "inter": clicks, "inter_ig": clicks, "repro": 0, "subs": subs, "clics": clicks}
    if f == "Reel":
        reach = round(fig * rr.uniform(0.14, 0.34))
        inter = round(reach * rr.uniform(0.035, 0.075))
        plays = round(reach * rr.uniform(1.25, 1.65))
        tt = tt_int = 0
        if "TT" in sec:
            tt = round(followers(client, "TT", y, m) * rr.uniform(0.5, 2.6))
            tt_int = round(tt * rr.uniform(0.04, 0.08))
        return {"alcance": reach, "inter": inter + tt_int, "inter_ig": inter, "repro": plays + tt, "repro_ig": plays,
                "tt": tt, "guardados": round(inter * rr.uniform(0.08, 0.16)), "compartidos": round(inter * rr.uniform(0.1, 0.2)),
                "ret3": rr.uniform(0.38, 0.62), "tiempo": rr.uniform(6.5, 14.0)}
    if f == "Historias":
        reach = round(fig * rr.uniform(0.035, 0.06))
        return {"alcance": reach, "inter": round(reach * rr.uniform(0.03, 0.08)), "inter_ig": None, "repro": 0}
    k = (0.08, 0.17) if f == "Carrusel" else (0.055, 0.12)
    reach = round(fig * rr.uniform(*k))
    inter = round(reach * rr.uniform(*((0.04, 0.08) if f == "Carrusel" else (0.025, 0.055))))
    s2 = next((n for n in sec if n != "TT"), None)
    fb = fb_int = 0
    if s2:
        fb = round(followers(client, s2, y, m) * rr.uniform(0.018, 0.05))
        fb_int = round(fb * rr.uniform(0.01, 0.028))
    return {"alcance": reach, "inter": inter + fb_int, "inter_ig": inter, "fb": fb, "repro": 0,
            "guardados": round(inter * rr.uniform(0.1, 0.3 if f == "Carrusel" else 0.12))}


def month_rows(client, y, m):
    """The month's grilla rows (retainer slots with their content, campaign rows, carried and paused rows), each with
    its metrics in o['m'] (None when it was not published). Months outside the plan (before Jan 2025) get bare slots."""
    p = CB.plan(client)
    if (y, m) in p:
        rows = [dict(r) for r in p[(y, m)]]
    else:
        rows = [dict(o, status="Publicado", camp=None) for o in slots(client, y, m)]
    for o in rows:
        o["m"] = post_metrics(client, y, m, o) if o.get("status", "Publicado") == "Publicado" else None
    return rows


def stats_of(client, y, m, posts):
    pub = [o for o in posts if o["m"]]
    S, prim = soc(client), primary(client)
    fol = {n: followers(client, n, y, m) for n in S}
    rr = R("ms", client, y, m)
    reach_ig = max(round(fol[prim] * rr.uniform(1.15, 1.6)), max(o["m"]["alcance"] for o in pub) * 3)
    by_fmt = {}
    for o in pub:
        b = by_fmt.setdefault(o["formato"], {"n": 0, "alcance": 0, "inter": 0})
        b["n"] += 1
        b["alcance"] += o["m"]["alcance"]
        b["inter"] += o["m"]["inter_ig"] if o["m"]["inter_ig"] is not None else o["m"]["inter"]
    dm, cmn, rh = CB.cfg(client, "dm", (150, 260)), CB.cfg(client, "comments", (520, 900)), CB.cfg(client, "resp_h", (1.6, 3.4))
    return {"posts": posts, "pub": pub, "fol": fol, "reach_ig": reach_ig, "impr_ig": round(reach_ig * rr.uniform(2.6, 3.3)),
            "reach_fb": round(fol.get("FB", 0) * rr.uniform(0.22, 0.34)), "inter": sum(o["m"]["inter"] for o in pub),
            "repro": sum(o["m"]["repro"] for o in pub), "visitas": round(reach_ig * rr.uniform(0.045, 0.07)),
            "clics": round(reach_ig * rr.uniform(0.004, 0.008)), "by_fmt": by_fmt,
            "mensajes": rr.randint(*dm), "comentarios": rr.randint(*cmn), "resp_h": rr.uniform(*rh)}


def month_stats(client, y, m):
    return stats_of(client, y, m, month_rows(client, y, m))


def period_stats(client, mlist):
    """Stats of several months (quarterly report): flows add up, followers are those at the end of the period."""
    parts = [month_stats(client, y, m) for y, m in mlist]
    last = parts[-1]
    out = dict(last)
    out["posts"] = [o for p in parts for o in p["posts"]]
    out["pub"] = [o for p in parts for o in p["pub"]]
    for k in ("reach_ig", "impr_ig", "reach_fb", "inter", "repro", "visitas", "clics", "mensajes", "comentarios"):
        out[k] = sum(p[k] for p in parts)
    out["resp_h"] = sum(p["resp_h"] for p in parts) / len(parts)
    bf = {}
    for p in parts:
        for f, b in p["by_fmt"].items():
            x = bf.setdefault(f, {"n": 0, "alcance": 0, "inter": 0})
            for k in x:
                x[k] += b[k]
    out["by_fmt"] = bf
    return out



# ------------------------------------------------------------------ content of the calendars
# One entry per slot of slots(): (pilar, tema, copy, hashtags, visual, responsable, aprobacion, comentario, nota)
# responsable: bs ids of design/edit; aprobacion: date the client approved (dd/mm) or text.
TEXT = {}
TEXT[("R1", 2026, 3)] = [
    ("Momentos", "Vuelve la rutina: desayuno antes del cole",
     "Vuelve la rutina y el desayuno vuelve a la mesa. Un vaso de leche, tostadas y diez minutos sin apuro antes de "
     "salir: el mejor arranque para toda la familia. ¿Cómo son las mañanas en tu casa? ☀️🥛",
     "#LácteosDelPlata #DesayunoEnFamilia #VueltaALaRutina", "Foto mesa de desayuno familiar, luz de mañana. Caja leche entera 1 L + taza. Sin bebibles.",
     "bs09", "26/02", "Gabi: que no aparezca el bebible de frutilla (tiene sellos). Con leche y yogur natural, OK.", ""),
    ("Recetas", "4 desayunos para la semana en 5 minutos",
     "Lunes de planificación 📝 Te dejamos 4 desayunos que se arman en 5 minutos: yogur natural con granola y banana, "
     "tostadas con queso crema y tomate, licuado de frutilla y avena, y el clásico café con leche con tostadas y dulce de "
     "leche. Guardalo para la semana 👉",
     "#RecetasFáciles #Desayuno #LácteosDelPlata", "Carrusel 5 placas: portada + 1 desayuno por placa. Fondo crema, tipografía de marca.",
     "bs10", "26/02", "", ""),
    ("Producto", "Prueba a ciegas: sin lactosa vs. leche común",
     "Hicimos la prueba en la oficina: dos vasos, uno sin lactosa y otro común. ¿Adivinaron? 👀 Mismo sabor, mismo calcio, "
     "sin la lactosa. #SinLactosa de Lácteos del Plata, en caja de 1 L.",
     "#SinLactosa #LácteosDelPlata #PruebaACiegas", "Reel 30 s, cámara en mano, 4 personas del equipo de Lácteos (con autorización de imagen).",
     "bs13", "26/02", "Diego: los que aparecen firmaron la autorización, está en RRHH.", ""),
    ("Comunidad", "Encuesta: ¿desayuno dulce o salado?",
     "Story 1: encuesta «¿Dulce o salado?». Story 2: caja de preguntas «¿Qué no falta en tu desayuno?». Story 3: resultado + "
     "receta del carrusel del 3/3.", "", "3 stories, plantilla de encuestas de marca.", "bs15", "26/02", "", ""),
    ("Origen", "De Villa María a tu mesa",
     "Nuestra leche sale de tambos de la cuenca de Villa María y llega a la planta de Córdoba en menos de 24 horas. "
     "Productores con nombre y apellido, que conocemos hace años. 🐄",
     "#HechoEnCórdoba #Tambo #LácteosDelPlata", "Foto de archivo de la sesión en tambo (nov. 2025). Mapa simple de la cuenca.",
     "bs09", "26/02", "", ""),
    ("Recetas", "Licuado de banana y avena en 30 segundos",
     "Licuado de banana y avena con leche sin lactosa. 30 segundos, una licuadora y listo. ¿Lo probás mañana? 🍌",
     "#SinLactosa #Licuado #RecetasFáciles", "Reel cenital 30 s, manos + licuadora. Música de librería.", "bs13", "26/02", "", ""),
    ("Fechas", "8M: las mujeres del tambo",
     "Hoy, 8M, le damos el lugar a Marta, tambera de Las Varillas desde hace 31 años. Como ella, cientos de mujeres hacen "
     "que la leche llegue todos los días. Gracias. 💛",
     "#8M #MujeresRurales #LácteosDelPlata", "Retrato de Marta (sesión nov. 2025), placa con cita.", "bs08", "05/03",
     "Gabi: usar la foto de Marta de la sesión de noviembre, no la de stock. Texto aprobado por RR.II.", "Publicación institucional"),
    ("Producto", "Guía de quesos: cuál para cada cosa",
     "¿Cremoso, port salut, reggianito o ricota? Te armamos una guía rápida para saber cuál usar en cada receta: pizzas, "
     "tartas, pastas y picadas. 🧀 Guardala.",
     "#Quesos #GuíaDeQuesos #LácteosDelPlata", "Carrusel 6 placas, una por queso + portada. Fotos de producto 2025.", "bs10",
     "26/02", "Diego: el reggianito es de 180 g, no 200.", ""),
    ("Producto", "El 200 ml entra en cualquier mochila",
     "Para la oficina, el gimnasio o la facu: el bebible de 200 ml entra en cualquier mochila. Vainilla o durazno, ¿cuál es el tuyo?",
     "#Bebible #LácteosDelPlata", "Foto still life mochila abierta + 2 botellitas 200 ml. Público adulto.", "bs09", "26/02",
     "Diego: aclarar sabores disponibles (vainilla y durazno). Frutilla vuelve en mayo.", ""),
    ("Momentos", "La merienda de las 17 en la oficina",
     "Son las 17 en la oficina y alguien pregunta «¿quién trajo algo?». Nosotros, el yogur. 😅",
     "#Merienda #LácteosDelPlata", "Reel humor, 3 escenas en oficina, actores del equipo de Brote Sur.", "bs13", "26/02", "", ""),
    ("Producto", "¿Dónde lo encuentro?",
     "Story 1: «¿Dónde consigo el sin lactosa?». Story 2: mapa de zonas de Córdoba capital. Story 3: link al buscador de puntos "
     "de venta de la web.", "", "3 stories con sticker de link.", "bs15", "26/02",
     "Gabi: el buscador de la web se actualiza el 10/3, publicar después.", ""),
    ("Recetas", "Budín de yogur natural y limón",
     "El budín más fácil del mundo se mide con el pote de yogur 🍋 1 pote de yogur natural, 2 de harina, 1 de azúcar, 3 huevos "
     "y ralladura de limón. 40 minutos a horno medio. Receta completa en los comentarios.",
     "#Budín #RecetasFáciles #Yogur", "Foto budín cortado, luz lateral, pote de yogur natural de 190 g.", "bs10", "26/02", "", ""),
    ("Origen", "Un día en el tambo con Marta",
     "5 de la mañana en Las Varillas. Acompañamos a Marta en el primer ordeñe del día. Así empieza tu leche. 🐄",
     "#Tambo #HechoEnCórdoba #LácteosDelPlata", "Reel 45 s con material de la sesión de noviembre (Nicolás).", "bs13", "26/02", "", ""),
    ("Recetas", "3 salsas con crema de leche para las pastas del finde",
     "Domingo de pastas 🍝 Tres salsas con crema de leche: cuatro quesos, rosa y champiñones. Cantidades para 4 personas en "
     "cada placa.", "#Pastas #CremaDeLeche #RecetasFáciles", "Carrusel 4 placas, fotos de plato cenital.", "bs10", "26/02", "", ""),
    ("Comunidad", "UGC: el desayuno de @juli.cba",
     "Nos encantó el desayuno de @juli.cba 😍 Gracias por compartirlo. Etiquetanos en el tuyo y lo subimos.",
     "#LácteosDelPlata #TuDesayuno", "Repost de foto de usuaria (permiso pedido por DM el 12/3).", "bs12", "13/03",
     "Gabi: OK si tenemos el permiso por escrito (captura del DM en la carpeta).", ""),
    ("Producto", "Sin lactosa: lo que sí y lo que no",
     "¿La leche sin lactosa tiene menos calcio? No. Tiene el mismo calcio y las mismas proteínas que la leche común; la "
     "diferencia es que la lactosa ya viene descompuesta. ¿Más dudas? Dejalas en los comentarios.",
     "#SinLactosa #LácteosDelPlata", "Placa con 3 preguntas y respuestas. Tabla nutricional de la caja 1 L.", "bs09",
     "16/03 (Calidad)", "Gabi: pasa por Calidad (Ing. Ferrero) antes de publicar. Aprobado 16/3 con cambios en la 2da frase.", ""),
    ("Recetas", "Alfajores de maicena con repostero",
     "Alfajores de maicena con dulce de leche repostero, de los que se desarman en la boca. Receta en el video 👆",
     "#Alfajores #DulceDeLeche #RecetasFáciles", "Reel 40 s, proceso completo, cierre con coco rallado.", "bs13", "26/02", "", ""),
    ("Fechas", "Arranca el otoño: ¿chocolatada o café con leche?",
     "Story 1: «Llegó el otoño 🍂». Story 2: encuesta chocolatada / café con leche. Story 3: resultados + adelanto del post del "
     "repostero.", "", "3 stories, paleta otoño.", "bs15", "26/02", "", ""),
    ("Producto", "Otoño = dulce de leche: repostero 1 kg",
     "Llegó el otoño y vuelve el horno 🍂 El dulce de leche repostero de 1 kg es el que no se corre: ideal para rellenar, "
     "decorar y para los alfajores del jueves.", "#DulceDeLeche #Repostero #LácteosDelPlata",
     "Foto producto pote 1 kg + cuchara, fondo madera.", "bs09", "26/02", "", ""),
    ("Recetas", "Serie «30 segundos»: café con leche espumado sin máquina",
     "Café con leche espumado sin máquina: un frasco con tapa, leche caliente y 30 segundos de agitar. ☕ #30Segundos",
     "#30Segundos #CaféConLeche #LácteosDelPlata", "Reel 30 s, plano detalle, formato serie (cortina de marca nueva).",
     "bs13", "02/03", "", "Reel adicional - serie «30 segundos» (acordado 24/2)"),
    ("Momentos", "Desayuno largo, sin reloj",
     "Desayuno largo, sin reloj: tostadas francesas, panqueques con dulce de leche y licuado para compartir. ¿Con cuál arrancás?",
     "#DesayunoLargo #LácteosDelPlata", "Carrusel 4 placas, mesa larga, 4 personas adultas.", "bs10", "26/02", "", ""),
    ("Origen", "Cajas que vuelven: cómo reciclar nuestros envases",
     "Nuestras cajas son reciclables ♻️ Enjuagala, aplastala y llevala a un Punto Verde de la ciudad. Te contamos cómo en la placa.",
     "#Reciclá #Córdoba #LácteosDelPlata", "Placa infográfica 3 pasos + mapa de Puntos Verdes de Córdoba capital.", "bs09", "26/02",
     "Gabi: chequear con la Municipalidad que la lista de Puntos Verdes esté vigente.", ""),
    ("Producto", "Volvió la ricota en pote de 500 g",
     "Volvió la ricota en pote de 500 g 🙌 Para tartas, ñoquis o con miel en el desayuno.", "#Ricota #LácteosDelPlata",
     "Foto producto + 3 usos en recuadros.", "bs10", "26/02", "", ""),
    ("Momentos", "Después de entrenar: bebible 200 ml + banana",
     "Terminás de entrenar, abrís la mochila y está ahí. Bebible 200 ml + banana, el combo de siempre. 💪",
     "#Bebible #LácteosDelPlata", "Reel 20 s en gimnasio de barrio (locación gratuita, con permiso). Público adulto.", "bs13",
     "26/02", "", ""),
    ("Fechas", "Se viene Pascua: mandanos tu receta de rosca",
     "Story 1: «Se viene Pascua 🐣». Story 2: caja de preguntas «¿Cuál es la receta de rosca de tu familia?». Story 3: adelanto "
     "del carrusel.", "", "3 stories con caja de preguntas.", "bs15", "26/02", "", ""),
    ("Recetas", "Rosca de Pascua con crema pastelera, paso a paso",
     "La rosca de Pascua de toda la vida, paso a paso 🥯 Masa, crema pastelera con leche entera y el decorado. Guardala para "
     "el jueves santo.", "#RoscaDePascua #Pascua #RecetasFáciles", "Carrusel 7 placas, proceso fotografiado en estudio.",
     "bs08", "26/02", "Gabi: agregar placa final con los productos usados.", ""),
    ("Recetas", "Serie «30 segundos»: crema pastelera en el microondas",
     "Crema pastelera en el microondas, en serio. Leche, yema, azúcar y maicena, de a 30 segundos. 🍮 #30Segundos",
     "#30Segundos #CremaPastelera #LácteosDelPlata", "Reel 30 s, formato serie.", "bs13", "02/03", "",
     "Reel adicional - serie «30 segundos» (acordado 24/2)"),
    ("Fechas", "Semana Santa: tarta de ricota de la abuela",
     "Para la Semana Santa, la tarta de ricota de la abuela. Masa sablé, ricota, limón y pasas (si te gustan). Receta completa "
     "en el link de la bio.", "#SemanaSanta #TartaDeRicota #LácteosDelPlata", "Foto tarta entera + porción, estética casera.",
     "bs10", "26/02", "", ""),
]


# ------------------------------------------------------------------ Google Sheets-looking workbooks
def gsheet(path, sheets, when, creator=""):
    """sheets: [{name, rows, header_row (0-based), title_rows: [(row, text, size)], widths: {col: w}, wrap: {cols},
    formats: {col: fmt}, fill: hex for the header, status: (col, {value: hex}), validation: (col, [values]),
    freeze: 'A4', merge: ['A1:H1'], bold_rows: [...], total_rows: [...], heights: {row: h}, notes: [(cell, text)]}]"""
    from openpyxl import Workbook
    from openpyxl.comments import Comment
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation
    wb = Workbook()
    wb.remove(wb.active)
    thin = Side(style="thin", color="D0D0D0")
    for sh in sheets:
        ws = wb.create_sheet(sh["name"][:31])
        for r in sh["rows"]:
            ws.append(list(r))
        hdr = sh.get("header_row", 0)
        fill = PatternFill("solid", fgColor=sh.get("fill", "2F6B4F"))
        for row in ws.iter_rows():
            for cell in row:
                cell.font = Font(name="Arial", size=10)
                cell.alignment = Alignment(vertical="top", wrap_text=(cell.column - 1) in sh.get("wrap", ()))
                ci = cell.column - 1
                if cell.row - 1 > hdr and ci in sh.get("formats", {}):
                    cell.number_format = sh["formats"][ci]
                elif isinstance(cell.value, (dt.date, dt.datetime)):
                    cell.number_format = "DD/MM/YYYY"
                elif isinstance(cell.value, (Decimal, float)):
                    cell.number_format = "#,##0.00"
                if cell.row - 1 > hdr and cell.value is not None and sh.get("grid", True):
                    cell.border = Border(bottom=thin)
        if hdr is not None:
            for cell in ws[hdr + 1]:
                if cell.value is not None or sh.get("fill_empty_header"):
                    cell.font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
                    cell.fill = fill
                    cell.alignment = Alignment(vertical="center", wrap_text=True)
        for r, text, size in sh.get("title_rows", ()):
            c = ws.cell(row=r + 1, column=1, value=text)
            c.font = Font(name="Arial", size=size, bold=size >= 11, color="1E2A24" if size >= 11 else "6B6F6C")
        for r in sh.get("bold_rows", ()):
            for cell in ws[r + 1]:
                cell.font = Font(name="Arial", size=10, bold=True)
        for r in sh.get("total_rows", ()):
            for cell in ws[r + 1]:
                cell.font = Font(name="Arial", size=10, bold=True)
                cell.fill = PatternFill("solid", fgColor="EEF3EF")
        if sh.get("status"):
            col, cmap = sh["status"]
            for row in ws.iter_rows(min_row=hdr + 2):
                cell = row[col]
                if cell.value in cmap:
                    cell.fill = PatternFill("solid", fgColor=cmap[cell.value])
        if sh.get("validation"):
            col, vals = sh["validation"]
            dv = DataValidation(type="list", formula1='"' + ",".join(vals) + '"', allow_blank=True)
            L = get_column_letter(col + 1)
            dv.add(f"{L}{hdr + 2}:{L}{max(ws.max_row, hdr + 2)}")
            ws.add_data_validation(dv)
        for col, w in sh.get("widths", {}).items():
            ws.column_dimensions[get_column_letter(col + 1) if isinstance(col, int) else col].width = w
        for rng in sh.get("merge", ()):
            ws.merge_cells(rng)
        for r, h in sh.get("heights", {}).items():
            ws.row_dimensions[r + 1].height = h
        for cell, text in sh.get("notes", ()):
            ws[cell].comment = Comment(text, sh.get("note_author", "Brote Sur"))
        if sh.get("freeze"):
            ws.freeze_panes = sh["freeze"]
        ws.sheet_view.showGridLines = sh.get("gridlines", True)
    w = D._as_dt(when)
    wb.properties.creator = creator
    wb.properties.lastModifiedBy = creator
    wb.properties.created = w
    wb.properties.modified = w
    D.ensure_dir(path)
    wb.save(path)
    D._normalize_zip(path, w)
    return path


def initials(pid):
    n = PEOPLE[pid]["name"].split()
    return n[0][0] + n[-1][0]


# ------------------------------------------------------------------ grilla (content calendar)
STATUS = {"Publicado": "D9EAD3", "Aprobado": "FFF2CC", "En revisión": "FCE5CD", "Reprogramado": "F4CCCC",
          "Sin aprobación": "F4CCCC", "Pausado": "EAD1DC"}


def fmt_name(tpl, y, m, **kw):
    if callable(tpl):
        return tpl(y, m)
    mes = MESES[m - 1]
    return tpl.format(MES=mes.upper(), Mes=mes.capitalize(), mes=mes, mm=f"{m:02d}", m=m, y=y, yy=f"{y % 100:02d}", **kw)


def alcance_txt(client, sc):
    t = f"{sc['piezas']} piezas"
    if sc["reels"]:
        t += f" + {sc['reels']} reels"
    t += " por mes"
    if CB.cfg(client, "newsletter"):
        t += " + newsletter mensual"
    return t


def fechas_clave(client, y, m, rows):
    fx = getattr(CB.bank(client), "FECHAS", {}).get((y, m))
    if fx is not None:
        return [list(r) for r in fx]
    out = {}
    for d, it in CB.dated(client, y, m):
        out[d] = [d, it.get("ocasion") or it["tema"], it.get("que") or f"{CB.FMT_INV[it['f'][0]]}: {it['tema']}."]
    for d, h in sorted(CB.HOLIDAYS.items()):
        if (d.year, d.month) == (y, m) and d not in out:
            nopub = (m, d.day) in BLACKOUT | set(map(tuple, CB.cfg(client, "blackout", [])))
            out[d] = [d, h, "No se publica." if nopub else "Feriado: sale lo programado; respuestas en horario reducido."]
    camps = {}
    for r in rows:
        if r.get("camp"):
            camps.setdefault(r["camp"], []).append(r["fecha"])
    for pid, ds in camps.items():
        nm = getattr(CB.bank(client), "CAMPAIGN", {}).get((y, m), {}).get("name", pid)
        out.setdefault(min(ds), [min(ds), f"Campaña {nm}", f"{len(ds)} publicaciones de la campaña ({pid}), fuera del abono."])
    return [out[d] for d in sorted(out)]


def grilla(client, y, m, base=None):
    sc = scope(client, y, m)
    st = month_stats(client, y, m)
    posts = st["posts"]
    cm = CB.cfg(client, "cm", "bs12")
    prim = primary(client)
    hdr = ["N°", "Fecha", "Día", "Hora", "Red", "Formato", "Pilar", "Tema", "Copy", "Hashtags", "Visual / referencia",
           "Resp.", "Estado", "Aprobación cliente", "Comentarios del cliente", "Alcance IG" if prim == "IG" else "Alcance",
           "Interacciones", "Reproducciones", "Notas"]
    rows = [[f"GRILLA DE CONTENIDOS · {CLI[client]['trade_name'].upper()} · {MESES[m - 1].upper()} {y}"],
            [f"Abono {sc['contrato']}: {alcance_txt(client, sc)} · Redes: {CB.cfg(client, 'redes_txt')} · "
             f"Community: {PEOPLE[cm]['name']} · Cuenta: {PEOPLE[CLI[client]['account_owner']]['name']}"],
            [], hdr]
    for o in posts:
        mtr = o["m"] or {}
        apr = o.get("apr") or ""
        rows.append([o["n"], o["fecha"], DIAS_C[o["fecha"].weekday()], o["hora"], o["red"], o["formato"], o["p"], o["tema"],
                     o["copy"], o["tags"], o["visual"], initials(o["resp"]), o.get("status", "Publicado"),
                     f"Aprobado {apr}" if apr[:1].isdigit() else apr, o["com"], mtr.get("alcance"), mtr.get("inter"),
                     mtr.get("repro") or None, o["nota"]])
    ret = [o for o in posts if not o.get("camp")]
    pubr = [o for o in ret if o["m"]]
    n_reel = sum(1 for o in ret if o["formato"] == "Reel")
    n_nl = sum(1 for o in ret if o["formato"] == "Newsletter")
    n_pz = len(ret) - n_reel - n_nl
    p_reel = sum(1 for o in pubr if o["formato"] == "Reel")
    p_nl = sum(1 for o in pubr if o["formato"] == "Newsletter")
    p_pz = len(pubr) - p_reel - p_nl
    cnt = {f: sum(1 for o in ret if o["formato"] == f) for f in ("Post", "Carrusel", "Historias", "Reel")}
    det = f"{cnt['Post']} posts · {cnt['Carrusel']} carruseles · {cnt['Historias']} sets de historias"
    if any(o.get("carry") for o in ret):
        det += f" · incluye {sum(1 for o in ret if o.get('carry'))} piezas que pasaron del mes anterior"
    if len(pubr) < len(ret):
        det += f" · {len(ret) - len(pubr)} sin publicar (ver Estado)"
    res = [["RESUMEN DEL MES"], [], ["Concepto", "Abono", "Planificado", "Publicado", "Diferencia vs. abono", "Detalle"],
           ["Piezas (posts, carruseles e historias)", sc["piezas"], n_pz, p_pz, p_pz - sc["piezas"], det]]
    if sc["reels"] or n_reel:
        res.append(["Reels", sc["reels"], n_reel, p_reel, p_reel - sc["reels"], CB.cfg(client, "extra_txt", "") if sc["extra"] else ""])
    if CB.cfg(client, "newsletter"):
        nl = next((o for o in ret if o["formato"] == "Newsletter"), None)
        res.append(["Newsletter", 1, n_nl, p_nl, p_nl - 1,
                    f"Enviado a {D.num(nl['m']['subs'], 0)} suscriptores · {nl['m']['alcance']} aperturas · {nl['m']['clics']} clics"
                    if nl and nl["m"] else ""])
    tot_ab = sc["piezas"] + sc["reels"] + (1 if CB.cfg(client, "newsletter") else 0)
    res.append(["Total", tot_ab, len(ret), len(pubr), len(pubr) - tot_ab, ""])
    tot_rows = [len(res) - 1]
    camp = [o for o in posts if o.get("camp")]
    if camp:
        nm = getattr(CB.bank(client), "CAMPAIGN", {}).get((y, m), {}).get("name", camp[0]["camp"])
        res.append([f"Campaña {nm} (fuera del abono)", None, len(camp), sum(1 for o in camp if o["m"]), None,
                    f"Proyecto {camp[0]['camp']}: se factura aparte, no suma al abono"])
    res += [[], ["Por pilar", "Publicaciones", f"Alcance {prim}" if prim == "IG" else "Alcance", "Interacciones"]]
    bold = len(res) - 1
    pil = {}
    for o in posts:
        if not o["m"]:
            continue
        p = pil.setdefault(o["p"], [0, 0, 0])
        p[0] += 1
        p[1] += o["m"]["alcance"]
        p[2] += o["m"]["inter"]
    for k in sorted(pil, key=lambda k: -pil[k][0]):
        res.append([k] + pil[k])
    res.append(["Total", sum(v[0] for v in pil.values()), sum(v[1] for v in pil.values()), sum(v[2] for v in pil.values())])
    tot_rows.append(len(res) - 1)
    fechas = [["FECHAS CLAVE"], [], ["Fecha", "Qué", "Qué hacemos"]] + fechas_clave(client, y, m, posts)
    if (client, y, m) in TEXT:
        when = dt.datetime(y, m, calendar.monthrange(y, m)[1], 18, 40) + dt.timedelta(days=3)
    else:
        rr = R("gwhen", client, y, m)
        when = (dt.datetime(y, m, calendar.monthrange(y, m)[1], rr.randint(9, 19), rr.randint(0, 59))
                + dt.timedelta(days=rr.randint(1, 6)))
    name = fmt_name(CB.cfg(client, "grilla_name"), y, m)
    path = os.path.join(base or CLIENTES, FOLDER[client], CB.cfg(client, "grillas_dir", "Grillas"), str(y), D.fname(name) + ".xlsx")
    notes = CB.cfg(client, "notes", {}).get((y, m), [])
    gsheet(path, [
        {"name": f"{MESES[m - 1].capitalize()} {y}", "rows": rows, "header_row": 3,
         "title_rows": [(0, rows[0][0], 13), (1, rows[1][0], 9)], "freeze": "C5",
         "wrap": {7, 8, 9, 10, 14, 18}, "formats": {1: "DD/MM/YYYY", 15: "#,##0", 16: "#,##0", 17: "#,##0"},
         "widths": {0: 5, 1: 11, 2: 6, 3: 7, 4: 14, 5: 10, 6: 11, 7: 30, 8: 60, 9: 30, 10: 38, 11: 7, 12: 12, 13: 16,
                    14: 40, 15: 11, 16: 12, 17: 14, 18: 28},
         "status": (12, STATUS),
         "validation": (12, list(STATUS) if any(o.get("status", "Publicado") != "Publicado" for o in posts) else list(STATUS)[:4]),
         "heights": {3: 30}, "notes": notes, "note_author": PEOPLE[cm]["name"]},
        {"name": "Resumen", "rows": res, "header_row": 2, "title_rows": [(0, "RESUMEN DEL MES", 12)], "wrap": {5},
         "widths": {0: 38, 1: 12, 2: 13, 3: 13, 4: 20, 5: 70}, "bold_rows": [bold], "total_rows": tot_rows,
         "formats": {1: "#,##0", 2: "#,##0", 3: "#,##0", 4: "+0;-0;0"}},
        {"name": "Fechas clave", "rows": fechas, "header_row": 2, "title_rows": [(0, "FECHAS CLAVE", 12)],
         "widths": {0: 12, 1: 52, 2: 70}, "wrap": {1, 2}},
    ], when=when, creator="")
    return path, st


# ------------------------------------------------------------------ monthly report (Google Slides export)
def n0(x):
    return D.num(x, 0)


def pct(x, dec=1):
    return f"{x * 100:.{dec}f}".replace(".", ",") + " %"


def delta_txt(a, b, per="mes anterior"):
    d = (a - b) / b if b else 0
    return ("+" if d >= 0 else "") + pct(d) + f" vs. {per}", d >= 0


def soporte_h(client, y, m):
    return R("sop", client, y, m).randint(13, 20)


def tile(dk, x, y, w, h, value, label, delta=None, good=True):
    from .propuestas import SOFT, INK, MUTED
    dk.rect(x, y, w, h, fill=SOFT, r=6)
    lh = dk.text(x + 10, y + 9, w - 20, label, size=8.2, color=MUTED)
    dk.string(x + 10, y + 9 + lh + 22, value, 21 if lh < 12 else 19, INK, bold=True)
    if delta:
        dk.string(x + 10, y + h - 12, delta, 8.2, "#2F6B4F" if good else "#B3412F", bold=True)


def q(t):
    return f"“{t}”"


LECT = {"Carrusel": "Los carruseles de recetas se guardan mucho: son los que más vuelven a aparecer en el feed.",
        "Reel": "Los reels cortos, de un solo paso, retienen más y se comparten por mensaje directo.",
        "Post": "Las placas con una sola idea y producto a la vista funcionan mejor que las fotos ambientadas.",
        "Historias": "Las encuestas y cajas de preguntas sostienen la conversación diaria con quienes ya nos siguen."}


def _pick(client, key, y, m, pool):
    if not pool:
        return None
    return pool[CB._hash(key, client, y, m) % len(pool)]


def report_months(client):
    """[(y, m)] of the last month of every report period: monthly reports through October 2026 (the November report
    is sent in December, after the data ends), quarterly ones for full quarters."""
    rep = CB.cfg(client, "report")
    if not rep:
        return []
    ms = [x for x in CB.months(client) if x <= (2026, 10)]
    if rep == "quarterly":
        return [x for x in ms if x[1] % 3 == 0 and prev(*x, 2) in ms]
    return ms


def report_sent(client, y, m):
    if (client, y, m) in TEXT:
        sent = dt.date(y, m, 1) + dt.timedelta(days=calendar.monthrange(y, m)[1] + 6)
        while sent.weekday() >= 5:
            sent += dt.timedelta(days=1)
        return sent
    sent = dt.date(y, m, 1) + dt.timedelta(days=calendar.monthrange(y, m)[1] + R("rsent", client, y, m).randint(3, 8))
    while not CB.bd(sent):
        sent += dt.timedelta(days=1)
    return sent


def reporte(client, y, m, base=None):
    from . import slides as SL
    from .propuestas import producer, GREEN, MUTED, INK, SOFT, LINE
    RP = getattr(CB.bank(client), "REPORT", {})
    MO = RP.get("months", {}).get((y, m), {})
    quarterly = CB.cfg(client, "report") == "quarterly"
    sc = scope(client, y, m)
    if quarterly:
        mlist = [prev(y, m, 2), prev(y, m, 1), (y, m)]
        st = period_stats(client, mlist)
        pm = [prev(*mlist[0], 3 - k) for k in range(3)]
        pv = period_stats(client, pm) if scope(client, *pm[0]) else st
        qn = (m - 1) // 3 + 1
        per, per_prev, k_ab = "el trimestre", "trimestre anterior", 3
        Per = f"{['1er', '2do', '3er', '4to'][qn - 1]} trimestre {y}"
        col = f"Q{qn}"
    else:
        st = month_stats(client, y, m)
        pv = month_stats(client, *prev(y, m)) if scope(client, *prev(y, m)) else st
        per, per_prev, k_ab = "el mes", "mes anterior", 1
        Per = None
        col = MESES[m - 1].capitalize()
    pv_ok = scope(client, *prev(y, m, 3 if quarterly else 1)) is not None and (
        quarterly or prev(y, m) in CB.months(client) or prev(y, m) < CB.START)
    posts = st["posts"]
    pub = st["pub"]
    S, prim = soc(client), primary(client)
    nets = [n for n in ("IG", "FB", "TT", "LI") if n in S]
    if not pv_ok:          # first report of the retainer: the accounts existed before, so followers still have a delta
        pm_ = prev(*(mlist[0] if quarterly else (y, m)))
        pv = dict(pv, fol={n: followers(client, n, *pm_) for n in nets})
    sent = report_sent(client, y, m)
    mes = MESES[m - 1]
    Mes = mes.capitalize()
    mes_ant = MESES[prev(y, m)[1] - 1]
    name = fmt_name(CB.cfg(client, "reporte_name"), y, m, q=(m - 1) // 3 + 1)
    path = os.path.join(base or CLIENTES, FOLDER[client], CB.cfg(client, "reportes_dir", "Reportes"), str(y), D.fname(name) + ".pdf")
    tn = CLI[client]["trade_name"]
    foot = f"{tn} · Reporte {('Q%d' % ((m - 1) // 3 + 1)) if quarterly else mes} {y}"
    dk = SL.Deck(path, title=name, producer=producer(sent), footer=foot)
    t = dk.t
    cm = CB.cfg(client, "cm", "bs12")
    own = CLI[client]["account_owner"]
    redes_txt = RP.get("redes_txt") or CB.cfg(client, "redes_txt")
    # 1 cover
    dk.new(bg=t.accent, chrome=False)
    dk.circle(668, 372, 190, fill=SL.tint(t.accent, 0.1))
    dk.circle(668, 372, 120, fill=SL.tint(t.accent, 0.2))
    SL.sprout(dk.c, 36, SL.H - 52, 18, "#FFFFFF")
    dk.string(60, 48, "brote sur", 15, "#FFFFFF", bold=True)
    dk.string(36, 128, "REPORTE TRIMESTRAL DE REDES" if quarterly else "REPORTE MENSUAL DE REDES", 9, SL.tint(t.accent, 0.55), bold=True)
    dk.text(36, 140, 560, Per if quarterly else f"{Mes} {y}", size=40, color="#FFFFFF", bold=True)
    dk.text(36, 196, 520, f"{tn} · {redes_txt}", size=15, color=SL.tint(t.accent, 0.8))
    dk.string(36, 352, f"Enviado el {sent.day} de {MESES[sent.month - 1]} de {sent.year}", 10, "#FFFFFF")
    dk.string(36, 366, f"Preparado por {PEOPLE[cm]['name']} (community) y {PEOPLE[own]['name']} (cuentas)", 8,
              SL.tint(t.accent, 0.55))
    # 2 summary
    fol, fol0 = sum(st["fol"].values()), sum(pv["fol"].values())
    dk.new()
    y0 = dk.title(f"{Per if quarterly else Mes} en una mirada", "Resumen")
    has_reels = any(o["formato"] == "Reel" and not o.get("camp") for o in st["posts"])   # campaign reels are not retainer
    tiles = [(f"Seguidores ({len(nets)} redes)", n0(fol), fol, fol0),
             (f"Cuentas alcanzadas en {NETS[prim]}", n0(st["reach_ig"]), st["reach_ig"], pv["reach_ig"]),
             ("Interacciones", n0(st["inter"]), st["inter"], pv["inter"])]
    if has_reels:
        tiles.append((f"Reproducciones de reels (IG + TikTok)" if "TT" in S else "Reproducciones de reels", n0(st["repro"]),
                      st["repro"], pv["repro"]))
    else:
        tiles.append((f"Visitas al perfil de {NETS[prim]}", n0(st["visitas"]), st["visitas"], pv["visitas"]))
    for k, (lab, val, a, b) in enumerate(tiles):
        dtx, good = delta_txt(a, b, per_prev) if pv_ok else ("Primer reporte del abono", True)
        tile(dk, 36 + k * 166, y0 + 14, 154, 82, val, lab, dtx, good)
    nr = st["by_fmt"].get("Reel", {"n": 0})["n"]
    nr0 = pv["by_fmt"].get("Reel", {"n": 0})["n"]
    reel_avg, reel_avg0 = st["repro"] / max(1, nr), pv["repro"] / max(1, nr0)
    top = max(pub, key=lambda o: o["m"]["inter"])
    best_fmt = max((f for f in st["by_fmt"] if f not in ("Historias", "Newsletter")),
                   key=lambda f: st["by_fmt"][f]["inter"] / st["by_fmt"][f]["alcance"])
    ret = [o for o in posts if not o.get("camp")]
    camp = [o for o in posts if o.get("camp")]
    extra_rows = [o for o in ret if o.get("extra")]
    first_extra = sc["extra"] and not scope(client, *prev(y, m))["extra"]
    ctx = {"mes": mes, "Mes": Mes, "y": y, "mes_ant": mes_ant, "n_reel": nr, "reel_avg": n0(reel_avg), "reel_avg0": n0(reel_avg0),
           "reel_delta": f"{'+' if reel_avg >= reel_avg0 else ''}{pct(reel_avg / reel_avg0 - 1)}" if reel_avg0 else "",
           "fechas_extra": " y ".join(o["fecha"].strftime("%d/%m") for o in extra_rows), "n_pub": len(pub), "n_post": len(posts)}
    nret_pub = sum(1 for o in ret if o["m"])
    if has_reels:
        b1 = (f"Publicamos {nret_pub} piezas: {nret_pub - sum(1 for o in ret if o['m'] and o['formato'] == 'Reel')} entre posts, "
              f"carruseles e historias, y {sum(1 for o in ret if o['m'] and o['formato'] == 'Reel')} reels")
        b1 += (f" (incluye {sc['extra']} {RP.get('extra_short_first' if first_extra else 'extra_short', 'adicionales')})."
               if sc["extra"] else ".")
    else:
        cf = Counter(o["formato"] for o in ret if o["m"])
        b1 = (f"Publicamos {nret_pub} piezas en {per}: {cf['Post']} posts, {cf['Carrusel']} carruseles y {cf['Historias']} sets de "
              "historias.")
    if camp:
        b1 += f" Además, {len(camp)} publicaciones de la campaña {CB.bank(client).CAMPAIGN.get((y, m), {}).get('name', '')} " \
              "(fuera del abono; se reportan también acá porque salen por las mismas cuentas)."
    unpub = [o for o in ret if not o["m"]]
    if unpub:
        b1 += f" {len(unpub)} piezas planificadas no se publicaron (ver anexo)."
    gr = {n: st["fol"][n] - pv["fol"][n] for n in nets}
    if set(nets) == {"IG", "FB", "TT"} and abs(gr["FB"]) / max(1, pv["fol"]["FB"]) < 0.005:
        b2 = (f"Instagram sumó {n0(gr['IG'])} seguidores netos y TikTok {n0(gr['TT'])}; Facebook se mantiene estable "
              f"({'+' if gr['FB'] >= 0 else ''}{n0(gr['FB'])}).")
    else:
        parts = [f"{NETS[n]} {'sumó' if gr[n] >= 0 else 'perdió'} {n0(abs(gr[n]))}" for n in sorted(nets, key=lambda n: -gr[n])]
        b2 = "Seguidores netos en " + per + ": " + "; ".join(parts) + "."
    items = [b1, b2]
    if has_reels and pv_ok and nr0:
        if first_extra:
            items.append(f"Con más reels, la reproducción promedio por reel fue de {n0(reel_avg)} contra {n0(reel_avg0)} en "
                         f"{mes_ant}: " + ("sumar volumen no bajó el rendimiento." if reel_avg >= reel_avg0 * 0.97 else
                                           "sumar volumen no se tradujo en más alcance por pieza."))
        else:
            items.append(f"La reproducción promedio por reel fue de {n0(reel_avg)}, contra {n0(reel_avg0)} en "
                         f"{'el trimestre anterior' if quarterly else mes_ant}.")
    items.append(f"La publicación con más interacciones fue el {top['formato'].lower()} {q(top['tema'])} "
                 f"({D.num(top['m']['inter'], 0)} interacciones). El formato con mejor tasa de interacción fue el {best_fmt.lower()}.")
    if MO.get("resumen_extra"):
        items.append(MO["resumen_extra"].format(**ctx))
    dk.bullets(36, y0 + 120, 640, items, size=11 if len(" ".join(items)) < 760 else 10, gap=6)
    # 3 deliverables vs retainer
    dk.new()
    y0 = dk.title(f"Lo que entregamos en {per}", "Abono")
    cnt = Counter(o["formato"] for o in ret if o["m"])
    npz = cnt["Post"] + cnt["Carrusel"] + cnt["Historias"]
    rows = [["Entregable", "Abono", col, "Detalle"],
            ["Piezas (posts, carruseles e historias)", str(sc["piezas"] * k_ab), str(npz),
             f"{cnt['Post']} posts, {cnt['Carrusel']} carruseles y {cnt['Historias']} sets de historias"
             + (f". {MO['piezas_det']}" if MO.get("piezas_det") else "")]]
    if sc["reels"] or cnt["Reel"]:
        rows.append(["Reels", str(sc["reels"] * k_ab), str(cnt["Reel"]), RP.get("extra_txt", "") if sc["extra"] else ""])
    sop = CB.cfg(client, "soporte_h")
    if sop:
        rows.append(["Soporte creativo", f"{sop} h", f"{soporte_h(client, y, m)} h",
                     MO.get("soporte") or _pick(client, "sop", y, m, RP.get("soporte_pool", [])) or ""])
    if camp:
        rows.append([f"Campaña {CB.bank(client).CAMPAIGN.get((y, m), {}).get('name', '')}", "—", str(len(camp)),
                     f"Fuera del abono: proyecto {camp[0]['camp']}, se factura aparte"])
    rows.append(["Reporte trimestral" if quarterly else "Reporte mensual", "1", "1", "Este documento"])
    h = dk.table(36, y0 + 16, rows, [210, 60, 60, 318] if len(col) < 9 else [200, 55, 75, 318], size=10, right=(1, 2))
    alc = re.sub(r"^Renovación( \d{4})?: ", "", contract(client, y, m)["alcance"])
    alc = alc[0].lower() + alc[1:]
    alc = ", ".join(alc.split(", ")[:-1]) + " y " + alc.split(", ")[-1] if ", " in alc else alc
    dk.text(36, y0 + 30 + h, 640, f"Abono vigente: contrato {sc['contrato']} — {alc}.", size=8.5, color=MUTED)
    # 4 community
    dk.new()
    y0 = dk.title("Comunidad", "Seguidores")
    for k, net in enumerate(nets):
        x = 36 + k * 112
        a, b = st["fol"][net], pv["fol"][net]
        dk.rect(x, y0 + 14, 102, 92, fill=SOFT, r=6)
        dk.string(x + 10, y0 + 32, NETS[net], 9, MUTED)
        dk.string(x + 10, y0 + 60, n0(a), 19, INK, bold=True)
        dk.string(x + 10, y0 + 80, f"{'+' if a >= b else ''}{n0(a - b)} en {per}", 8.5, GREEN if a >= b else "#B3412F", bold=True)
        dk.string(x + 10, y0 + 94, f"({'+' if a >= b else ''}{pct((a - b) / b)})", 8, MUTED)
    labs, vals = [], []
    for k in range(5, -1, -1):
        yy, mm_ = prev(y, m, k)
        a, b = followers(client, prim, yy, mm_), followers(client, prim, *prev(yy, mm_))
        labs.append(MESES[mm_ - 1][:3].capitalize())
        vals.append(a - b)
    dk.string(380, y0 + 24, f"{NETS[prim]}: seguidores netos por mes", 9, MUTED, bold=True)
    dk.vbars(400, y0 + 40, 270, 170, labs, vals, n0, emphasis=5, label_idx={5})
    ctxt = MO.get("community") or _pick(client, "com", y, m, RP.get("community_pool", []))
    if ctxt:
        dk.text(36, y0 + 126, 320, ctxt.format(**ctx), size=10, color=INK)
    trows = [["Red"] + [MESES[prev(y, m, k)[1] - 1][:3].capitalize() for k in (2, 1, 0)]]
    for net in nets:
        trows.append([NETS[net]] + [n0(followers(client, net, *prev(y, m, k))) for k in (2, 1, 0)])
    trows.append(["Total"] + [n0(sum(followers(client, nn, *prev(y, m, k)) for nn in nets)) for k in (2, 1, 0)])
    dk.table(36, y0 + 190 - (16 if len(nets) > 3 else 0), trows, [110, 70, 70, 70], size=8.6, right=(1, 2, 3), total_rows=(-1,))
    src = [x for x in ("Meta Business Suite" if {"IG", "FB"} & set(nets) else "", "TikTok Analytics" if "TT" in nets else "",
                       "LinkedIn Analytics" if "LI" in nets else "") if x]
    src = ", ".join(src[:-1]) + " y " + src[-1] if len(src) > 1 else src[0]
    dk.text(36, 352, 640, f"Fuente: {src}, datos al último día del mes.", size=7.5, color=MUTED)
    # 5 formats
    dk.new()
    y0 = dk.title("Alcance e interacción por formato", NETS[prim])
    fl = [f for f in ("Reel", "Carrusel", "Post", "Historias") if f in st["by_fmt"]]
    rows = [["Formato", "Publicaciones", "Alcance promedio", "Interacciones prom.", "Tasa de interacción"]]
    ers = []
    for f in fl:
        b = st["by_fmt"][f]
        er = b["inter"] / b["alcance"]
        ers.append(er)
        rows.append([f if f != "Historias" else "Historias (sets)", str(b["n"]), n0(b["alcance"] / b["n"]), n0(b["inter"] / b["n"]),
                     pct(er)])
    dk.table(36, y0 + 16, rows, [110, 70, 90, 100, 90], size=9.5, right=(1, 2, 3, 4))
    dk.string(36, y0 + 152, "Tasa de interacción (interacciones / alcance)", 9, MUTED, bold=True)
    dk.hbars(36, y0 + 164, 470, [r[0] for r in rows[1:]], [e * 100 for e in ers], lambda v: f"{v:.1f}".replace(".", ",") + " %",
             emphasis=max(range(len(ers)), key=lambda i: ers[i]), bar_h=12, gap=8, label_w=110)
    bf = fl[max(range(len(ers)), key=lambda i: ers[i])]
    dk.rect(530, y0 + 16, 154, 130, fill=SOFT, r=6)
    dk.text(542, y0 + 28, 130, "Lectura", size=11, bold=True, color=GREEN)
    lect = MO.get("lect") or RP.get("lect", LECT)[bf]
    dk.text(542, y0 + 46, 130, f"El {bf.lower() if bf != 'Historias' else 'set de historias'} fue el formato con mejor tasa "
            f"{'del trimestre' if quarterly else 'del mes'}. {lect}", size=9.2)
    # 6 top 5
    dk.new()
    y0 = dk.title("Las 5 publicaciones con más interacciones", "Top del trimestre" if quarterly else "Top del mes")
    top5 = sorted([o for o in pub if o["formato"] not in ("Historias", "Newsletter")], key=lambda o: -o["m"]["inter"])[:5]
    w = (648 - 4 * 10) / 5
    for k, o in enumerate(top5):
        x = 36 + k * (w + 10)
        dk.rect(x, y0 + 14, w, 230, fill="#FFFFFF", stroke=LINE, r=6, lw=0.7)
        dk.rect(x + 8, y0 + 22, w - 16, 92, fill=SL.tint(GREEN, 0.25 + 0.12 * k), r=4)
        dk.string(x + w / 2, y0 + 72, o["formato"].upper(), 9, "#FFFFFF", bold=True, align="center")
        dk.string(x + 12, y0 + 132, f"#{k + 1} · {o['fecha'].strftime('%d/%m')}", 8, MUTED, bold=True)
        dk.text(x + 12, y0 + 138, w - 24, o["tema"], size=9.5, bold=True)
        dk.string(x + 12, y0 + 214, f"Alcance {n0(o['m']['alcance'])}", 8.2, INK)
        dk.string(x + 12, y0 + 226, f"Interacciones {n0(o['m']['inter'])}", 8.2, GREEN, bold=True)
        if o["m"]["repro"]:
            dk.string(x + 12, y0 + 238, f"Reprod. {n0(o['m']['repro'])}", 8.2, INK)
    second = " o ".join(NETS[n] for n in nets if n != prim)
    dk.text(36, 352, 640, f"Interacciones = me gusta, comentarios, guardados y compartidos ({NETS[prim]} + {second} según "
            "dónde se publicó).", size=7.5, color=MUTED)
    # 7 reels
    reels = [o for o in pub if o["formato"] == "Reel"]
    if reels:
        dk.new()
        y0 = dk.title("Reels", "Video")
        tt = "TT" in S
        rows = [["Fecha", "Reel", "Reprod. IG"] + (["Reprod. TikTok"] if tt else []) + ["Retención 3 s", "Tiempo prom.", "Compartidos"]]
        for o in reels:
            mm_ = o["m"]
            rows.append([o["fecha"].strftime("%d/%m"), o["tema"], n0(mm_["repro_ig"])] + ([n0(mm_["tt"])] if tt else [])
                        + [pct(mm_["ret3"], 0), f"{mm_['tiempo']:.1f} s".replace(".", ","), n0(mm_["compartidos"])])
        rows.append(["", "Total", n0(sum(o["m"]["repro_ig"] for o in reels))] + ([n0(sum(o["m"]["tt"] for o in reels))] if tt else [])
                    + ["", "", n0(sum(o["m"]["compartidos"] for o in reels))])
        ws = [40, 268, 70, 78, 66, 62, 64] if tt else [40, 346, 70, 66, 62, 64]
        sz = 8.6 if len(reels) <= 12 else 7.4
        dk.table(36, y0 + 12, rows, ws, size=sz, right=tuple(range(2, len(ws))), total_rows=(-1,), **({} if sz > 8 else {"pad": 2.4}))
        note = MO.get("reels_note") or (RP.get("extra_note_first") if first_extra else RP.get("extra_note") if sc["extra"] else None)
        if note:
            dk.text(36, 340, 640, note.format(**ctx), size=8.5, color=MUTED)
    # 8 community care
    dk.new()
    y0 = dk.title("Comunidad y atención", "Mensajes y comentarios")
    for k, (lab, val) in enumerate((("Mensajes directos", n0(st["mensajes"])), ("Comentarios respondidos", n0(st["comentarios"])),
                                   ("Tiempo medio de respuesta", f"{st['resp_h']:.1f} h".replace(".", ",")))):
        tile(dk, 36 + k * 120, y0 + 14, 110, 70, val, lab)
    dk.string(36, y0 + 108, "Temas de consulta (mensajes directos)", 9, MUTED, bold=True)
    at = MO.get("atencion")
    if not at:
        base_at = RP.get("atencion") or [("Consultas generales", 1.0)]
        ra = R("atmix", client, y, m)
        ws_ = [v * ra.uniform(0.8, 1.2) for _, v in base_at]
        tot = sum(ws_)
        at = [(a, w_ / tot) for (a, _), w_ in zip(base_at, ws_)]
        at.sort(key=lambda x: -x[1])
    dk.hbars(36, y0 + 120, 380, [a for a, _ in at], [v * 100 for _, v in at], lambda v: f"{v:.0f} %", bar_h=11, gap=7,
             label_w=170, emphasis=0, size=8.5)
    rr = R("aten", client, y, m)
    der = rr.randint(*RP.get("der_range", (4, 9)))
    ctx.update(der=der, a=min(3, der - 2), b=der - min(3, der - 2) - 1)
    dk.rect(420, y0 + 14, 264, 200, fill=SOFT, r=6)
    dk.text(432, y0 + 26, 240, RP.get("derivados_title", "Derivados a Atención al Cliente"), size=11, bold=True, color=GREEN)
    dtxt = MO.get("derivados") or _pick(client, "der", y, m, RP.get("derivados_pool", [])) or \
        "{der} consultas derivadas al equipo del cliente con el protocolo acordado. Ninguna escaló."
    dk.text(432, y0 + 44, 240, dtxt.format(**ctx), size=9.2)
    if MO.get("sentimiento"):
        sent_t = MO["sentimiento"]
    else:
        rs = R("sent", client, y, m)
        pos = rs.randint(70, 84)
        neg = rs.randint(3, 8)
        sent_t = (f"Sentimiento de comentarios: {pos} % positivo, {100 - pos - neg} % neutro, {neg} % negativo (clasificación "
                  f"manual sobre una muestra de {rs.choice([150, 200, 200, 250])}).")
    dk.text(432, y0 + 136, 240, sent_t, size=8.6, color=MUTED)
    # 9 learnings
    dk.new()
    y0 = dk.title("Lo que aprendimos", "Aprendizajes")
    pil = {}
    for o in pub:
        if o["formato"] in ("Historias", "Newsletter"):
            continue
        p = pil.setdefault(o["p"], [0, 0])
        p[0] += o["m"]["inter_ig"]
        p[1] += o["m"]["alcance"]
    bp = max(pil, key=lambda k: pil[k][0] / pil[k][1])
    why = RP.get("why", {}).get(bp, "")
    learn = [(f"{bp}: el pilar {'del trimestre' if quarterly else 'del mes'}",
              f"El pilar con mejor tasa fue {q(bp)} ({pct(pil[bp][0] / pil[bp][1])}). {why}".strip())]
    more = MO.get("learn")
    if not more:
        pool = RP.get("learn_pool", [])
        i0 = CB._hash("learn", client, y, m) % max(1, len(pool))
        more = [pool[(i0 + j) % len(pool)] for j in range(min(2, len(pool)))]
    learn += [(a.format(**ctx), b.format(**ctx)) for a, b in more[:2]]
    w = (648 - 2 * 18) / 3
    for k, (hd, bd_) in enumerate(learn):
        x = 36 + k * (w + 18)
        dk.rect(x, y0 + 18, w, 196, fill=SOFT, r=6)
        dk.string(x + 14, y0 + 52, f"{k + 1:02d}", 24, GREEN, bold=True)
        hh = dk.text(x + 14, y0 + 66, w - 28, hd, size=12.5, bold=True)
        dk.text(x + 14, y0 + 74 + hh, w - 28, bd_, size=9.6 if len(bd_) < 330 else 8.8)
    # 10 next month
    nm = MESES[m % 12]
    dk.new()
    y0 = dk.title("Próximo trimestre: lo que viene" if quarterly else f"{nm.capitalize()}: lo que viene", "Próximo trimestre" if quarterly else "Próximo mes")
    nxt = MO.get("next") or default_next(client, y, m)
    dk.bullets(36, y0 + 16, 400, [x.format(**ctx) for x in nxt], size=10.5 if len(" ".join(nxt)) < 620 else 9.6, gap=6)
    dk.rect(464, y0 + 12, 220, 150, fill=SOFT, r=6)
    dk.text(476, y0 + 24, 196, f"Necesitamos de {CB.cfg(client, 'short', tn)}", size=11, bold=True, color=GREEN)
    needs = MO.get("needs") or [_pick(client, "need", y, m, RP.get("needs_pool", ["Aprobación de la grilla del mes próximo."]))]
    dk.bullets(476, y0 + 44, 196, [x.format(**ctx) for x in needs], size=9, gap=4)
    # annex
    rows_all = [[str(o["n"]), o["fecha"].strftime("%d/%m"), o["formato"], o["red"], o["tema"],
                 n0(o["m"]["alcance"]) if o["m"] else "—", n0(o["m"]["inter"]) if o["m"] else o.get("status", "")] for o in posts]
    per_page = 14 if len(rows_all) <= 28 else 15
    npages = -(-len(rows_all) // per_page)
    if npages == 2:
        half = (len(rows_all) + 1) // 2
        chunks = [rows_all[:half], rows_all[half:]]
    else:
        chunks = [rows_all[i * per_page:(i + 1) * per_page] for i in range(npages)]
    for k, part in enumerate(chunks):
        dk.new()
        y0 = dk.title(f"Publicaciones {'del trimestre' if quarterly else 'del mes'} ({k + 1}/{len(chunks)})", "Anexo", size=18)
        rws = [["N°", "Fecha", "Formato", "Red", "Tema", "Alcance " + prim, "Interacciones"]] + part
        if k == len(chunks) - 1:
            rws.append(["", "", "", "", f"Total {len(pub)} publicaciones", n0(sum(o["m"]["alcance"] for o in pub)), n0(st["inter"])])
        dk.table(36, y0 + 8, rws, [28, 40, 58, 82, 300, 66, 74], size=7.6, right=(5, 6), pad=2.6,
                 total_rows=(-1,) if k == len(chunks) - 1 else ())
    # thanks
    dk.new(bg=t.accent, chrome=False)
    dk.circle(70, 405, 150, fill=SL.tint(t.accent, 0.1))
    SL.sprout(dk.c, 36, SL.H - 52, 18, "#FFFFFF")
    dk.string(60, 48, "brote sur", 15, "#FFFFFF", bold=True)
    dk.text(300, 120, 380, "¡Gracias!", size=40, bold=True, color="#FFFFFF")
    yy = 186
    for ln in [f"{PEOPLE[own]['name']} · {PEOPLE[own]['email']}", f"{PEOPLE[cm]['name']} · {PEOPLE[cm]['email']}",
               RP.get("status_txt", "Status semanal: lunes 10 h por videollamada.")]:
        yy += dk.text(300, yy, 380, ln, size=11, color="#FFFFFF") + 3
    dk.save()
    return path, dk.n, st


def default_next(client, y, m):
    ny, nm_ = (y + 1, 1) if m == 12 else (y, m + 1)
    out = []
    for d, it in CB.dated(client, ny, nm_):
        out.append(f"{it.get('ocasion') or it['tema']} ({d.day}/{d.month}): {CB.FMT_INV[it['f'][0]].lower()} {q(it['tema'])}.")
    c = getattr(CB.bank(client), "CAMPAIGN", {}).get((ny, nm_))
    if c:
        out.append(f"Campaña {c['name']}: {len(c['rows'])} publicaciones fuera del abono ({c['project']}).")
    if (ny, nm_) in CB.months(client):
        out.append(f"Grilla de {MESES[nm_ - 1]} enviada para aprobación el {CB.sent_date(client, ny, nm_).strftime('%d/%m')}.")
    return out[:5] or ["Sin novedades fuera del calendario habitual."]



# ------------------------------------------------------------------ media plans (Florencia Giménez)
from .base import PAUTA, INV, TAR, money  # noqa: E402

PLAN_M05 = {
    "titulo": "Lanzamiento Ribera Sur", "client": "R3", "version": "v3",
    "periodo": "20/04/2026 al 31/05/2026", "geo": "Quilmes, Bernal, Berazategui, Avellaneda y Lanús (+10 km)",
    "tandas": [("T1", "Lanzamiento: landing y apertura de la sala (2/5)", dt.date(2026, 4, 20), dt.date(2026, 5, 3)),
               ("T2", "Fin de semana de preventa (30 y 31/5)", dt.date(2026, 5, 27), dt.date(2026, 5, 31))],
    # (id, tanda, plataforma, campaña, objetivo, ubicaciones, audiencia, inversión, modelo, costo unitario, resultado)
    "lineas": [
        ("M1", "T1", "Meta Ads", "Clientes potenciales - formulario", "Clientes potenciales", "Feed, Reels y Stories (IG + FB)",
         "30-65 años · intereses: inversión inmobiliaria, departamentos, mudanza", 4400000, "CPL", 8800, "leads"),
        ("M2", "T1", "Meta Ads", "Mensajes a WhatsApp de la sala", "Mensajes", "Feed y Stories (IG + FB)",
         "30-65 años · zona sur", 1800000, "Costo por conversación", 3600, "conversaciones"),
        ("M3", "T1", "Meta Ads", "Video dron «Primera fila al río»", "Alcance / ThruPlay", "Reels y Stories",
         "25-65 años · zona sur + CABA sur", 1700000, "CPM", 2600, "impresiones"),
        ("M4", "T1", "Meta Ads", "Remarketing landing y video", "Clientes potenciales", "Feed y Stories",
         "Visitantes de la landing (30 d) y vistas del video al 50%", 600000, "CPL", 6000, "leads"),
        ("G1", "T1", "Google Ads", "Búsqueda - genéricas y marca", "Clientes potenciales (landing)", "Red de Búsqueda",
         "«departamentos en Quilmes», «departamentos frente al río», «departamentos en pozo zona sur», marca Ribera",
         3300000, "CPC", 450, "clics"),
        ("G2", "T1", "Google Ads", "YouTube in-stream 20\"", "Vistas de video", "YouTube in-stream omitible",
         "25-65 años · zona sur · intereses inmobiliarios", 2200000, "CPV", 38, "vistas"),
        ("M5", "T2", "Meta Ads", "Preventa 30 y 31/5 - formulario", "Clientes potenciales", "Feed, Reels y Stories",
         "30-65 años · zona sur · excluye leads de T1", 1700000, "CPL", 8500, "leads"),
        ("M6", "T2", "Meta Ads", "Remarketing leads sin visita", "Clientes potenciales", "Feed y Stories",
         "Leads de T1 sin visita agendada + visitantes de la landing", 800000, "CPL", 5000, "leads"),
        ("G3", "T2", "Google Ads", "Búsqueda - marca y Quilmes", "Clientes potenciales (landing)", "Red de Búsqueda",
         "Marca Ribera / Ribera Sur + «departamentos Quilmes»", 1100000, "CPC", 480, "clics"),
        ("G4", "T2", "Google Ads", "YouTube bumper 6\"", "Alcance", "YouTube bumper",
         "25-65 años · zona sur", 400000, "CPM", 2100, "impresiones"),
    ],
    "versiones": [(dt.date(2026, 3, 20), "v1", "Borrador interno: rango de 16 a 20 millones, tres tandas (abril, mayo y junio)."),
                  (dt.date(2026, 3, 25), "v2", "Presentado en la reunión del miércoles 25/3 (Lorena Báez, Facundo y Tomás): 18 millones "
                                               "en dos tandas."),
                  (dt.date(2026, 3, 25), "v3", "Aprobado por Lorena por mail (25/3, a la tarde). Se pasan $ 300.000 de YouTube a búsqueda "
                                               "en T1.")],
    "guardado": dt.datetime(2026, 5, 27, 19, 12),
    "name": "Plan de medios M-05 Ribera Sur v3 (aprobado)", "aprobada": "aprobada 25/03/2026",
    "preparo": "bs14", "cuenta": "bs07",
    "refact": {"T1": True, "T2": False},
    "prev_fact": {"T1": dt.date(2026, 5, 5), "T2": dt.date(2026, 6, 1)},
    "estado": {"T2": "Activada 27/5 - refacturar al cierre"},
    "tarjeta": lambda d: ("T1", "") if d.month == 4 else ("T1 / T2", "Incluye el saldo de T1 y la carga para T2"),
    "pendiente_nota": "Flor: armar factura T2 con el fee el 1/6",
    "weeks": (dt.date(2026, 4, 20), 6),
    "notes": [("K6", "Facu: OK de Lorena por mail el 25/3 (RE: Plan de medios Ribera Sur v3)")],
}
PLANS = {"M-05": PLAN_M05}
try:                                   # the other plans (M-01 to M-04, M-06) live in cli_pauta.py
    from .cli_pauta import PLANS as _P  # noqa: E402
    PLANS.update(_P)
except ImportError:
    pass


def plan_medios(mid, base=None):
    """Media plan workbook of a pauta id (Florencia's template). Every amount ties to pauta.csv, the card lines in
    gastos_tarjeta.csv and the re-billing invoice."""
    P_ = PLANS[mid]
    pa = PAUTA[mid]
    cl = CLI[P_["client"]]
    L = P_["lineas"]
    meta = sum(x[7] for x in L if x[2] == "Meta Ads")
    goog = sum(x[7] for x in L if x[2] == "Google Ads")
    assert meta == money(pa["gasto_meta"]) and goog == money(pa["gasto_google"]), (mid, meta, goog)
    by_t = {t[0]: sum(x[7] for x in L if x[1] == t[0]) for t in P_["tandas"]}
    refact = P_.get("refact") or {t[0]: True for t in P_["tandas"]}
    assert sum(v for k, v in by_t.items() if refact[k]) == money(pa["refacturado"]), (mid, by_t)
    assert sum(v for k, v in by_t.items() if not refact[k]) == money(pa["no_refacturado"]), (mid, by_t)
    inv = next(i for i in INV if i["origen"] == "pauta" and i["ref"] == mid)
    flor, facu = PEOPLE[P_.get("preparo", "bs14")], PEOPLE[P_.get("cuenta", CLI[P_["client"]]["account_owner"])]
    head = [[f"PLAN DE MEDIOS · {P_['titulo'].upper()} · {mid}"],
            [f"Cliente: {cl['legal_name']} · Contacto: {cl['contact_name']} ({cl['contact_role']}) · Cuenta: {facu['name']}"],
            [f"Período: {P_['periodo']} · Zona: {P_['geo']} · Versión {P_['version']} ({P_['aprobada']}) · Preparó: {flor['name']}"],
            []]
    hdr = ["Línea", "Tanda", "Plataforma", "Campaña", "Objetivo", "Ubicaciones", "Audiencia / segmentación", "Inicio", "Fin",
           "Días", "Inversión $ (sin IVA)", "Modelo", "Costo unitario est. $", "Resultado est.", "Unidad", "% del total"]
    rows = head + [hdr]
    tot = sum(x[7] for x in L)
    td = {t[0]: t for t in P_["tandas"]}
    for x in L:
        t = td[x[1]]
        res = round(x[7] / x[9] * (1000 if x[8] == "CPM" else 1))
        rows.append([x[0], x[1], x[2], x[3], x[4], x[5], x[6], t[2], t[3], (t[3] - t[2]).days + 1, x[7], x[8], x[9], res, x[10],
                     x[7] / tot])
    n0r = len(rows)
    rows.append(["", "", "", "Total plan", "", "", "", "", "", "", tot, "", "", "", "", 1.0])
    # summary and billing
    fee = Decimal("0.10")
    res = [["RESUMEN POR TANDA Y REFACTURACIÓN"], [f"Fee de gestión {int(fee * 100)}% sobre la inversión. La inversión la paga "
                                                   "Brote Sur con la tarjeta de la empresa y se refactura al cierre de cada tanda."], [],
           ["Tanda", "Descripción", "Fechas", "Meta Ads $", "Google Ads $", "Inversión $", "Fee 10% $", "Neto a refacturar $",
            "IVA 21% $", "Total con IVA $", "Refacturación prevista", "Factura", "Estado"]]
    tm, tg, tfe, billed_net = 0, 0, 0, 0
    est = {}
    for t in P_["tandas"]:
        m_ = sum(x[7] for x in L if x[1] == t[0] and x[2] == "Meta Ads")
        g_ = sum(x[7] for x in L if x[1] == t[0] and x[2] == "Google Ads")
        f_ = (m_ + g_) * fee
        tm, tg, tfe = tm + m_, tg + g_, tfe + f_
        net = m_ + g_ + f_
        billed = refact[t[0]]
        billed_net += net if billed else 0
        prev_b = P_.get("prev_fact", {}).get(t[0]) or dd(inv["fecha"])
        est[t[0]] = P_.get("estado", {}).get(t[0]) or f"Facturada {dd(inv['fecha']).strftime('%d/%m')}"
        res.append([t[0], t[1], f"{t[2].strftime('%d/%m')} al {t[3].strftime('%d/%m')}", m_, g_, m_ + g_, f_, net,
                    net * Decimal("0.21"), net * Decimal("1.21"), prev_b, f"A-{int(inv['numero'])}" if billed else "", est[t[0]]])
    res.append(["Total", "", "", tm, tg, tm + tg, tfe, tm + tg + tfe, (tm + tg + tfe) * Decimal("0.21"),
                (tm + tg + tfe) * Decimal("1.21"), "", "", ""])
    assert money(inv["neto"]) == billed_net, (mid, inv["neto"], billed_net)
    # card payments
    ctl = [["CONTROL DE PAGOS CON TARJETA"], ["Consumos de pauta de esta campaña en la tarjeta de la empresa (resumen de cuenta)."], [],
           ["Fecha", "Plataforma / concepto", "Importe $", "Tanda", "Nota"]]
    tc = 0
    tarj = P_.get("tarjeta") or (lambda d: (next((t[0] for t in P_["tandas"] if t[2] <= d <= t[3] + dt.timedelta(days=31)),
                                                 P_["tandas"][-1][0]), ""))
    for t in TAR:
        if t["media_id"] == mid:
            d = dd(t["fecha"])
            tc += money(t["importe_ars"])
            ctl.append([d, t["descripcion"], money(t["importe_ars"]), *tarj(d)])
    ctl.append(["", "Total pagado", tc, "", ""])
    bold = [len(ctl) - 1]
    assert tc == money(pa["gasto_total"]), (mid, tc)
    billed_t = "/".join(t[0] for t in P_["tandas"] if refact[t[0]])
    ctl += [[], ["", "Refacturado (A-%d, %s)" % (int(inv["numero"]), dd(inv["fecha"]).strftime("%d/%m/%Y")),
                 money(pa["refacturado"]), billed_t if len(P_["tandas"]) > 1 else P_["tandas"][0][0], ""]]
    bold.append(len(ctl) - 1)
    if money(pa["no_refacturado"]) or P_.get("pendiente_nota"):
        ctl.append(["", "Pendiente de refacturar", tc - money(pa["refacturado"]),
                    "/".join(t[0] for t in P_["tandas"] if not refact[t[0]]), P_.get("pendiente_nota", "")])
        bold.append(len(ctl) - 1)
    # flighting by week
    w0, nw = P_.get("weeks") or (P_["tandas"][0][2] - dt.timedelta(days=P_["tandas"][0][2].weekday()),
                                 (max(t[3] for t in P_["tandas"]) - P_["tandas"][0][2]).days // 7 + 2)
    weeks = [w0 + dt.timedelta(days=7 * k) for k in range(nw)]
    fl = [["FLIGHTING SEMANAL (inversión $ por semana, sin IVA)"], [], ["Línea", "Campaña"] + [f"Sem. {w.strftime('%d/%m')}" for w in weeks] + ["Total"]]
    for x in L:
        t = td[x[1]]
        days = (t[3] - t[2]).days + 1
        row = [x[0], x[3]]
        cells = []
        for w in weeks:
            dd_ = sum(1 for k in range(7) if t[2] <= w + dt.timedelta(days=k) <= t[3])
            cells.append(round(Decimal(x[7]) * dd_ / days) if dd_ else None)
        diff = x[7] - sum(c for c in cells if c)
        if diff:
            j = max(i for i, c in enumerate(cells) if c)
            cells[j] += diff
        fl.append(row + cells + [x[7]])
    fl.append(["", "Total"] + [sum((r[2 + k] or 0) for r in fl[3:]) or None for k in range(len(weeks))] + [tot])
    ver = [["VERSIONES"], [], ["Fecha", "Versión", "Cambios"]] + [[a, b, c] for a, b, c in P_["versiones"]]
    path = os.path.join(base or CLIENTES, FOLDER[P_["client"]], P_.get("dir", "Pauta"), D.fname(P_["name"]) + ".xlsx")
    money_f = "#,##0"
    stc = {est[t[0]]: ("D9EAD3" if refact[t[0]] else "FFF2CC") for t in P_["tandas"]}
    gsheet(path, [
        {"name": "Plan", "rows": rows, "header_row": 4, "title_rows": [(0, head[0][0], 13), (1, head[1][0], 9), (2, head[2][0], 9)],
         "freeze": "D6", "wrap": {3, 5, 6}, "formats": {7: "DD/MM/YYYY", 8: "DD/MM/YYYY", 10: money_f, 12: money_f, 13: money_f, 15: "0.0%"},
         "widths": {0: 7, 1: 7, 2: 12, 3: 30, 4: 22, 5: 24, 6: 46, 7: 11, 8: 11, 9: 6, 10: 17, 11: 20, 12: 14, 13: 14, 14: 15, 15: 10},
         "total_rows": [n0r], "fill": "1F4E79", "heights": {4: 30},
         "notes": P_.get("notes", []), "note_author": flor["name"]},
        {"name": "Resumen y refacturación", "rows": res, "header_row": 3, "title_rows": [(0, res[0][0], 12), (1, res[1][0], 9)],
         "formats": {3: money_f, 4: money_f, 5: money_f, 6: money_f, 7: money_f, 8: money_f, 9: money_f, 10: "DD/MM/YYYY"},
         "widths": {0: 8, 1: 44, 2: 15, 3: 14, 4: 14, 5: 14, 6: 13, 7: 18, 8: 14, 9: 16, 10: 14, 11: 10, 12: 34},
         "total_rows": [len(res) - 1], "fill": "1F4E79", "wrap": {1}, "heights": {3: 30}, "status": (12, stc)},
        {"name": "Flighting", "rows": fl, "header_row": 2, "title_rows": [(0, fl[0][0], 12)], "fill": "1F4E79",
         "formats": {k: money_f for k in range(2, 3 + len(weeks))}, "widths": {0: 7, 1: 34, **{k: 13 for k in range(2, 3 + len(weeks))}},
         "total_rows": [len(fl) - 1]},
        {"name": "Control tarjeta", "rows": ctl, "header_row": 3, "title_rows": [(0, ctl[0][0], 12), (1, ctl[1][0], 9)],
         "fill": "1F4E79", "formats": {0: "DD/MM/YYYY", 2: money_f}, "widths": {0: 12, 1: 40, 2: 15, 3: 9, 4: 44},
         "bold_rows": bold},
        {"name": "Versiones", "rows": ver, "header_row": 2, "title_rows": [(0, "VERSIONES", 12)], "fill": "1F4E79",
         "widths": {0: 12, 1: 9, 2: 90}},
    ], when=P_["guardado"], creator=flor["name"])
    return path


# ------------------------------------------------------------------ client briefs (the client's own documents)
def _lacteos_lh(c, doc):
    from reportlab.lib import colors
    w, h = D.A4
    mm_ = D.mm
    blue = colors.HexColor("#1D4E89")
    c.setFillColor(blue)
    p = c.beginPath()                       # a milk drop
    x, y = 22 * mm_, h - 22 * mm_
    p.moveTo(x, y + 9 * mm_)
    p.curveTo(x + 1.5 * mm_, y + 5 * mm_, x + 4 * mm_, y + 3.5 * mm_, x + 4 * mm_, y + 1.5 * mm_)
    p.curveTo(x + 4 * mm_, y - 1 * mm_, x + 2 * mm_, y - 2.5 * mm_, x, y - 2.5 * mm_)
    p.curveTo(x - 2 * mm_, y - 2.5 * mm_, x - 4 * mm_, y - 1 * mm_, x - 4 * mm_, y + 1.5 * mm_)
    p.curveTo(x - 4 * mm_, y + 3.5 * mm_, x - 1.5 * mm_, y + 5 * mm_, x, y + 9 * mm_)
    c.drawPath(p, fill=1, stroke=0)
    from . import slides as SL
    c.setFont(SL.CAL_B, 13)
    c.drawString(28 * mm_, h - 19 * mm_, "LÁCTEOS DEL PLATA")
    c.setFont(SL.CAL, 8)
    c.setFillColor(colors.HexColor("#5B6B7F"))
    c.drawString(28 * mm_, h - 23.2 * mm_, "Gerencia de Marketing")
    c.drawRightString(w - 22 * mm_, h - 19 * mm_, "MKT-F-07 · Brief de campaña · rev. 03")
    c.setStrokeColor(blue)
    c.setLineWidth(0.8)
    c.line(22 * mm_, h - 26 * mm_, w - 22 * mm_, h - 26 * mm_)
    c.setFont(SL.CAL, 7.5)
    c.setFillColor(colors.HexColor("#5B6B7F"))
    c.drawString(22 * mm_, 12 * mm_, "Lácteos del Plata S.A. · Av. Circunvalación Agustín Tosco 3450, Córdoba · Uso interno y de "
                 "agencias - Confidencial")


def brief_lacteos_dn26(base=None):
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import Paragraph, Spacer, Table, TableStyle, KeepTogether
    from . import slides as SL
    mm_ = D.mm
    blue = colors.HexColor("#1D4E89")
    S = {"n": ParagraphStyle("n", fontName=SL.CAL, fontSize=10.5, leading=13.6, spaceAfter=5),
         "t": ParagraphStyle("t", fontName=SL.CAL_B, fontSize=17, leading=21, textColor=blue, spaceAfter=2),
         "st": ParagraphStyle("st", fontName=SL.CAL, fontSize=11, leading=14, textColor=colors.HexColor("#5B6B7F"), spaceAfter=10),
         "h": ParagraphStyle("h", fontName=SL.CAL_B, fontSize=12, leading=15, textColor=blue, spaceBefore=9, spaceAfter=4),
         "b": ParagraphStyle("b", fontName=SL.CAL, fontSize=10.5, leading=13.6, leftIndent=12, bulletIndent=2, spaceAfter=2),
         "c": ParagraphStyle("c", fontName=SL.CAL, fontSize=9.5, leading=12),
         "cb": ParagraphStyle("cb", fontName=SL.CAL_B, fontSize=9.5, leading=12)}

    def P_(t, s="n"):
        return Paragraph(t, S[s])

    def bl(items):
        return [Paragraph(t, S["b"], bulletText="•") for t in items]

    def grid(rows, widths, head=True, shade_first=False):
        data = [[P_(c, "cb" if (head and i == 0) or (shade_first and j == 0) else "c") for j, c in enumerate(r)]
                for i, r in enumerate(rows)]
        t = Table(data, colWidths=[w * mm_ for w in widths])
        cmd = [("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#9FB3C8")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
               ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
        if head:
            cmd.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE6F1")))
        if shade_first:
            cmd.append(("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EEF3F8")))
        t.setStyle(TableStyle(cmd))
        return t

    st = [P_("Brief de campaña: Día del Niño 2026", "t"),
          P_("Yogures, postres y leches · Córdoba, Rosario, Mendoza y AMBA", "st"),
          grid([["Marca", "Lácteos del Plata (corporativa). Líneas: yogures bebibles, postres y leches"],
                ["Proyecto", "Día del Niño 2026 (domingo 16 de agosto)"],
                ["Código interno", "MKT-2026-014"],
                ["Solicita", "Gabriela Funes, Gerente de Marketing"],
                ["Agencia", "Brote Sur Comunicación, at. Agustina Paz (cuentas)"],
                ["Fecha del brief", "02/06/2026"],
                ["Propuesta de la agencia", "Hasta el viernes 12/06/2026, por mail a Gabriela Funes con copia a Silvia Correa"]],
               [45, 121], head=False, shade_first=True),
          P_("1. Antecedentes", "h"),
          P_("El Día del Niño es la semana de mayor venta de yogures y postres del segundo semestre. En 2025 la semana del 11 al 17 "
             "de agosto vendió un 18% más que el promedio de agosto en unidades, sin campaña de marca: solo hicimos precio en góndola "
             "con dos cadenas y un post en redes."),
          P_("Desde la entrada en vigencia de la Ley 27.642 de Promoción de la Alimentación Saludable, los productos con al menos un "
             "sello de advertencia no pueden tener publicidad, promoción ni patrocinio dirigidos a niñas, niños y adolescentes. En "
             "agosto de 2024 una cadena de Rosario nos retiró un exhibidor de postres por tener un personaje: no queremos repetirlo."),
          P_("En marzo de 2026 hicimos un estudio de hábitos de compra con una consultora externa (800 hogares con chicos de 3 a 12 "
             "años). Lo compartimos en la reunión de arranque; adelanto: la compra la decide un adulto en 9 de cada 10 casos y el 64% "
             "del consumo es en la merienda."),
          P_("2. Objetivos", "h"),
          *bl(["<b>De negocio:</b> crecer un 12% en unidades en la semana del 10 al 16/8 contra la misma semana de 2025 (yogures "
               "bebibles y postres, total país).",
               "<b>De comunicación:</b> que Lácteos del Plata sea la marca de la merienda en familia. El Día del Niño como tiempo "
               "compartido, no como regalo.",
               "<b>Reputacional:</b> cero observaciones por la ley de etiquetado (de cadenas, del público o de organismos)."]),
          P_("3. A quién le hablamos", "h"),
          P_("Madres y padres de 25 a 50 años con hijos de 3 a 12, NSE C2-C3, que hacen la compra semanal en supermercados y "
             "autoservicios de Córdoba, Rosario, Mendoza y el AMBA. <b>La campaña no le habla a los chicos</b> (ver punto 6)."),
          P_("4. Qué queremos decir", "h"),
          *bl(["<b>Mensaje:</b> la merienda en familia es el mejor momento del Día del Niño, y Lácteos del Plata está ahí.",
               "<b>Por qué creernos:</b> más de 55 años en la mesa de las familias del interior; leche de tambos de la cuenca de "
               "Villa María.",
               "<b>Tono:</b> cálido, cotidiano, con humor suave. Nada de culpa ni de excesos; nada de \"premiar\" a los chicos con "
               "producto."]),
          P_("5. Productos", "h"),
          grid([["Producto", "Sellos", "Rol en la campaña"],
                ["Yogur bebible 200 ml y 1 L (vainilla, durazno, frutilla)", "Exceso en azúcares", "Foco. Solo comunicación a adultos."],
                ["Postres (vainilla y dulce de leche)", "Exceso en azúcares y en grasas saturadas", "Foco. Solo comunicación a adultos."],
                ["Leche chocolatada 1 L", "Exceso en azúcares", "Secundario."],
                ["Leche entera y sin lactosa 1 L", "Sin sellos", "Puede aparecer en la merienda."],
                ["Yogur natural sin azúcar agregado 190 g", "Sin sellos", "Puede aparecer en la merienda."]],
               [64, 50, 52]),
          P_("6. Mandatorios y restricciones (Ley 27.642)", "h"),
          *bl(["Para productos con sellos: sin personajes, dibujos animados, celebridades, deportistas ni mascotas; sin juegos, "
               "concursos, regalos, coleccionables ni elementos interactivos dirigidos a chicos.",
               "Los envases aparecen con sus sellos de advertencia visibles y legibles. No se tapan ni se recortan.",
               "La pauta digital se segmenta a adultos de 25 a 50 y excluye canales, programas y públicos infantiles.",
               "Asuntos Legales (Silvia Correa) aprueba guion, key visual y cada pieza antes de publicar. Plazo de revisión: 3 días "
               "hábiles por ronda.",
               "Logo, colores y tipografía según el Manual de Marca 2024. Legales de promociones, si las hubiera, los redacta Legales."]),
          P_("7. Entregables que esperamos", "h"),
          *bl(["Concepto de campaña y key visual, con guía de aplicación.",
               "Spot de 30\" con cortes de 15\" y 6\" para TV regional (Córdoba) y digital.",
               "Contenido para redes de la campaña: 3 reels y entre 8 y 10 piezas (aparte del calendario del abono).",
               "Dos piezas para pantallas de vía pública en Córdoba capital y Rosario.",
               "Material para supermercados: afiche y cartel de góndola. La impresión la compramos nosotros con nuestro proveedor."]),
          P_("8. Medios", "h"),
          P_("TV regional y vía pública: los compra Lácteos directo con los medios (Compras). Pauta digital (Meta y Google/YouTube): "
             "hasta ARS 7.500.000 del 27/7 al 16/8, comprada por la agencia y refacturada con el fee habitual del 10%. Pedimos el plan "
             "de medios junto con la propuesta o en la semana siguiente."),
          P_("9. Presupuesto", "h"),
          grid([["Concepto", "Monto (sin IVA)", "Observaciones"],
                ["Producción (agencia y productora)", "Hasta ARS 23.000.000", "Incluye concepto, spot, fotos, reels y piezas"],
                ["Pauta digital", "Hasta ARS 7.500.000", "Más fee de gestión del 10%, se factura aparte"],
                ["TV regional, vía pública e impresión", "—", "Presupuesto de Lácteos, fuera de este brief"]],
               [62, 40, 64]),
          P_("Por política de compras, montos superiores a ARS 20.000.000 requieren orden de compra firmada por la Gerencia General. "
             "Pago a 60 días de la fecha de factura, con las retenciones de ley."),
          P_("10. Tiempos", "h"),
          grid([["Hito", "Fecha"],
                ["Reunión de arranque (videollamada)", "Jueves 04/06"],
                ["Propuesta de la agencia", "Viernes 12/06"],
                ["Aprobación y orden de compra", "Viernes 19/06"],
                ["Rodaje", "Semana del 13/07 (a confirmar)"],
                ["Salida al aire", "Lunes 27/07"],
                ["Día del Niño", "Domingo 16/08"],
                ["Entrega de originales y cierre", "Viernes 14/08"]], [100, 66]),
          P_("11. Aprobaciones y contactos", "h"),
          grid([["Rol", "Nombre", "Contacto"],
                ["Responsable del brief y aprobación final", "Gabriela Funes, Gerente de Marketing", "gabriela@lacteosdelplata.com.ar"],
                ["Revisión legal (Ley 27.642)", "Silvia Correa, Asuntos Legales", "scorrea@lacteosdelplata.com.ar"],
                ["Producto (yogures y postres)", "Martín Rivarola, Jefe de Producto", "mrivarola@lacteosdelplata.com.ar"],
                ["Producto (bebibles)", "Diego Arce, Jefe de Producto Bebibles", "darce@lacteosdelplata.com.ar"],
                ["Orden de compra", "Compras (Mariela Ríos)", "compras@lacteosdelplata.com.ar"]], [56, 58, 52]),
          Spacer(1, 6 * mm_),
          P_("Aprobó: Gabriela Funes · 02/06/2026", "c")]
    kept = []
    for f in st:                               # Word's "keep with next" on headings followed by a table
        if kept and isinstance(f, Table) and isinstance(kept[-1], Paragraph) and kept[-1].style.name == "h":
            kept[-1] = KeepTogether([kept[-1], f])
        else:
            kept.append(f)
    st = kept
    name = "BRIEF DIA DEL NIÑO 2026_LDP"
    path = os.path.join(base or CLIENTES, FOLDER["R1"], "Día del Niño 2026", D.fname(name) + ".pdf")
    D.build_pdf(path, st, title="Brief de campaña", author="Gabriela Funes", creator="Microsoft® Word para Microsoft 365",
                on_page=_lacteos_lh, margins=(22, 22, 32, 20), page_numbers="Página {p} de {n}")
    return path


# ------------------------------------------------------------------ project trackers (Julieta's style) and delivery notes
from .base import REC, INV_BY_ID, CLI_DOM, CUIT  # noqa: E402

D_ = dt.date
EXPRESO = {"name": "Expreso del Norte Cargas S.R.L.", "cuit": "30-71203958-4", "guia": "0045-00218734", "flete": 186300,
           "cai": "50441872369015", "cai_vto": D_(2026, 2, 28), "bultos": 10, "kg": 182, "m3": "1,60"}

NG_HITOS = [  # (hito, responsable, plan, real, comentario)
    ("Propuesta enviada (v1)", "bs05", D_(2025, 8, 3), D_(2025, 8, 3), ""),
    ("Aprobación: propuesta firmada", "Norte Grande", D_(2025, 9, 1), D_(2025, 9, 1), "Firmada por Sergio, escaneada en Contratos/Clientes."),
    ("Factura anticipo 50% (A-1355)", "bs03", D_(2025, 9, 2), D_(2025, 9, 2), ""),
    ("Kick-off con Trade y Ventas (videollamada)", "bs05", D_(2025, 9, 2), D_(2025, 9, 2), ""),
    ("Listado de los 40 PDV y medidas de góndola", "Norte Grande", D_(2025, 9, 5), D_(2025, 9, 12),
     "El 5/9 llegó con 31 PDV; Mariela Juárez lo completó el 12/9."),
    ("Muestras de producto en Gorriti", "Norte Grande", D_(2025, 9, 8), D_(2025, 9, 22),
     "Llegaron por expreso el 22/9. Faltaban 6 productos de la canasta: se usan fotos del catálogo de NG."),
    ("Concepto y key visual", "bs08", D_(2025, 9, 12), D_(2025, 9, 12), ""),
    ("Aprobación de concepto", "Norte Grande", D_(2025, 9, 15), D_(2025, 9, 17), ""),
    ("Fotografía de producto (Gastón Medina)", "bs08", D_(2025, 9, 10), D_(2025, 9, 25), "Se movió por las muestras."),
    ("Diseño de las 18 piezas originales", "bs09", D_(2025, 9, 19), D_(2025, 9, 30), ""),
    ("Animaciones para pantallas (Victoria Cabrera)", "bs13", D_(2025, 9, 26), D_(2025, 9, 30), ""),
    ("Artes finales enviados para aprobación", "bs09", D_(2025, 9, 24), D_(2025, 10, 1), ""),
    ("Aprobación de artes finales", "Norte Grande", D_(2025, 9, 26), D_(2025, 10, 8),
     "Sergio de viaje en Salta. OK por WhatsApp el 8/10 y por mail el 9/10."),
    ("Presupuesto imprenta (Gráfica Belgrano N° 7648)", "bs08", D_(2025, 9, 26), D_(2025, 10, 10),
     "Pedido el 8/10, aprobado por Rocío el 10/10. La imprenta entrega hasta el 30/10 (exhibidores troquelados: 15 días hábiles)."),
    ("Aviso a NG de la nueva fecha", "bs05", None, D_(2025, 10, 10), "Avisé a Sergio por teléfono que llega a fin de mes. No quedó por mail."),
    ("Impresión de los 40 kits", "Imprenta", D_(2025, 10, 8), D_(2025, 10, 30), ""),
    ("Rodaje video para salones mayoristas (Faro Films)", "bs13", D_(2025, 9, 22), D_(2025, 10, 20),
     "Primera fecha que tenía Faro. El video no está atado a la entrega del impreso."),
    ("Entrega de videos (3) y kit de vendedores", "bs13", D_(2025, 10, 3), D_(2025, 10, 28), ""),
    ("Despacho a Tucumán (expreso)", "bs05", D_(2025, 10, 9), D_(2025, 10, 31),
     f"{EXPRESO['name']}, guía {EXPRESO['guia']}, {EXPRESO['bultos']} bultos, flete pagado en origen (caja chica)."),
    ("Entrega en depósito de Norte Grande", "bs05", D_(2025, 10, 15), D_(2025, 11, 5), "Remito firmado en esta carpeta."),
    ("Factura saldo 50% (A-1377)", "bs03", D_(2025, 10, 15), D_(2025, 11, 6), ""),
    ("Reclamo de Norte Grande por la demora", "Norte Grande", None, D_(2025, 11, 12), "Mail de Sergio: pide descuento."),
    ("Llamada por el reclamo (Valeria y Julieta)", "bs01", None, D_(2025, 11, 13), "Se ofrece una bonificación, a definir."),
    ("Acuerdo: bonificación del 30% sobre el saldo", "bs01", None, D_(2025, 12, 5), ""),
    ("Nota de crédito A-42 ($ 2.310.000 + IVA)", "bs03", None, D_(2025, 12, 9), ""),
]
NG_PIEZAS = [  # pieza, uso, originales, material, por kit, imprime
    ("Afiche 50 × 70", "Mayoristas y autoservicios", 2, "Ilustración 170 g, 4/0", 10, "Brote Sur (Gráfica Belgrano)"),
    ("Exhibidor de mostrador", "Canasta navideña y sidras", 2, "Microcorrugado, 4/0, troquelado y armado", 3, "Brote Sur (Gráfica Belgrano)"),
    ("Stopper", "Ofertas de la semana", 3, "PVC 0,5 mm, 4/0, troquelado", 15, "Brote Sur (Gráfica Belgrano)"),
    ("Cenefa de góndola", "Almacén y bebidas", 3, "Artes finales", 0, "Norte Grande (resto de la red)"),
    ("Hablador de precio", "Cosecha del Norte", 2, "Artes finales", 0, "Norte Grande (resto de la red)"),
    ("Punta de góndola", "Fiestas y verano", 2, "Artes finales", 0, "Norte Grande (resto de la red)"),
    ("Vinilo de vidriera", "Almacenes de barrio", 2, "Artes finales", 0, "Norte Grande (resto de la red)"),
    ("Pieza digital para mensajería", "Vendedores a clientes", 2, "PNG y PDF", 0, "Digital"),
]


def seguimiento_ng(base=None):
    from .base import PROY
    pid, kits = "P-25-11", 40
    p = PROY[pid]
    cl = CLI[p["client"]]
    who = lambda x: PEOPLE[x]["name"] if x in PEOPLE else x  # noqa: E731
    rows = [[f"SEGUIMIENTO · {p['name'].upper()} · {cl['trade_name'].upper()}"],
            [f"Proyecto {pid} · Propuesta aceptada el {dd(p['accepted']).strftime('%d/%m/%Y')} · Entrega comprometida: "
             f"{dd(p['promised_delivery']).strftime('%d/%m/%Y')} en el depósito de Tucumán · Cuenta: {who(p['owner'])}"], [],
            ["N°", "Hito", "Responsable", "Fecha plan", "Fecha real", "Atraso (días)", "Estado", "Comentarios"]]
    for i, (h, r, a, b, c) in enumerate(NG_HITOS, 1):
        rows.append([i, h, who(r), a, b, (b - a).days if a and b else None, "Hecho", c])
    piezas = [["PIEZAS"], [f"Kits para los {kits} PDV clave: cada kit lleva 3 exhibidores, 10 afiches y 15 stoppers."], [],
              ["Pieza", "Uso", "Originales", "Material / formato", "Cant. por kit", f"Total impreso ({kits} kits)", "Imprime",
               "Arte aprobado"]]
    for pz, uso, orig, mat, pk, imp in NG_PIEZAS:
        piezas.append([pz, uso, orig, mat, pk or None, pk * kits or None, imp, D_(2025, 10, 8)])
    piezas.append(["Total", "", sum(x[2] for x in NG_PIEZAS), "", "", sum(x[4] * kits for x in NG_PIEZAS), "", ""])
    costs = [["COSTOS Y MARGEN (interno)"], [], ["Proveedor", "Concepto", "Comprobante", "Fecha", "Neto $", "IVA $", "Total $", "Nota"]]
    tn = 0
    for r in sorted((r for r in REC if r["project"] == pid), key=lambda r: r["fecha"]):
        sup = r["proveedor"]
        from .base import SUP
        nm = SUP[sup]["name"]
        costs.append([nm, r["concepto"].split(" – ")[0], f"{r['tipo']} {int(r['pv']):05d}-{int(r['numero']):08d}", dd(r["fecha"]),
                      money(r["neto"]), money(r["iva"]), money(r["total"]),
                      "Presup. 7648, conforme 10/10" if sup == "S16" else ""])
        tn += money(r["neto"])
    costs.append([EXPRESO["name"], "Flete a Tucumán (10 bultos)", f"Guía {EXPRESO['guia']}", D_(2025, 10, 31),
                  Decimal(EXPRESO["flete"]), None, Decimal(EXPRESO["flete"]), "Pagado en efectivo (caja chica), sin factura"])
    tn += EXPRESO["flete"]
    venta = money(p["net_amount"])
    nc = money(INV_BY_ID["NCA 00003-00000042"]["neto"])
    costs += [["Total costos de terceros", "", "", "", tn, None, None, ""], [],
              ["Facturado neto (A-1355 + A-1377)", "", "", "", venta, None, None, ""],
              ["Nota de crédito A-42 (bonificación 30% del saldo)", "", "", "", -nc, None, None, ""],
              ["Facturado neto final", "", "", "", venta - nc, None, None, ""],
              ["Margen sobre terceros", "", "", "", venta - nc - tn, None, None, f"{(venta - nc - tn) / (venta - nc) * 100:.1f} %".replace(".", ",")]]
    rec = [["RECLAMO"], [], ["Fecha", "Quién", "Canal", "Qué pasó"],
           [D_(2025, 11, 5), "Depósito NG", "Remito", "Recibido el material: 10 bultos, sin faltantes."],
           [D_(2025, 11, 12), "Sergio Albarracín", "Mail a Julieta", "Reclama: el material llegó el 5/11 y estaba prometido para el 15/10. "
                                                                       "La reposición de Fiestas arrancó el 20/10 sin POP. Pide descuento."],
           [D_(2025, 11, 13), "Valeria, Julieta, Sergio", "Videollamada", "Se reconoce la demora. Se ofrece una bonificación sobre el saldo, a definir."],
           [D_(2025, 11, 20), "Julieta", "Mail", "Propuesta: 20% sobre el saldo. Sergio responde que lo consulta con Dirección."],
           [D_(2025, 12, 5), "Valeria", "Mail", "Acuerdo final: 30% sobre el saldo (A-1377). NG paga el resto."],
           [D_(2025, 12, 9), "Administración", "ARCA", f"Nota de crédito A-42 por $ {D.num(nc, 0)} + IVA."]]
    name = "Seguimiento POP Q4 NG"
    path = os.path.join(base or CLIENTES, FOLDER["P12"], "POP Q4 2025", D.fname(name) + ".xlsx")
    mf = "#,##0"
    gsheet(path, [
        {"name": "Cronograma", "rows": rows, "header_row": 3, "title_rows": [(0, rows[0][0], 13), (1, rows[1][0], 9)],
         "freeze": "C5", "wrap": {1, 7}, "formats": {3: "DD/MM/YYYY", 4: "DD/MM/YYYY", 5: "0"},
         "widths": {0: 5, 1: 44, 2: 18, 3: 12, 4: 12, 5: 12, 6: 9, 7: 70}, "fill": "B45F06",
         "status": (6, {"Hecho": "D9EAD3"}), "validation": (6, ["Pendiente", "En curso", "Hecho"]),
         "notes": [("E24", "Julieta: 21 días de atraso contra la propuesta")], "note_author": PEOPLE["bs05"]["name"]},
        {"name": "Piezas", "rows": piezas, "header_row": 3, "title_rows": [(0, "PIEZAS", 12), (1, piezas[1][0], 9)], "fill": "B45F06",
         "formats": {7: "DD/MM/YYYY", 5: mf}, "widths": {0: 28, 1: 26, 2: 10, 3: 36, 4: 12, 5: 18, 6: 30, 7: 13},
         "total_rows": [len(piezas) - 1]},
        {"name": "Costos", "rows": costs, "header_row": 2, "title_rows": [(0, costs[0][0], 12)], "fill": "B45F06",
         "formats": {3: "DD/MM/YYYY", 4: mf, 5: mf, 6: mf}, "widths": {0: 44, 1: 30, 2: 22, 3: 12, 4: 14, 5: 12, 6: 14, 7: 40},
         "total_rows": [len(costs) - 6, len(costs) - 2, len(costs) - 1]},
        {"name": "Reclamo", "rows": rec, "header_row": 2, "title_rows": [(0, "RECLAMO", 12)], "fill": "B45F06",
         "formats": {0: "DD/MM/YYYY"}, "widths": {0: 12, 1: 24, 2: 16, 3: 90}, "wrap": {3}},
    ], when=dt.datetime(2025, 12, 9, 17, 25), creator=PEOPLE["bs05"]["name"])
    return path


def remito_ng(base=None):
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import Paragraph, Spacer, Table, TableStyle
    from .cx_serv import imp_lines
    from .base import REC_BY_ID
    mm_ = D.mm
    E = EXPRESO
    rec = REC_BY_ID["FA 00004-00000399 S16"]
    s = ParagraphStyle("s", fontName="Helvetica", fontSize=8.2, leading=10.4)
    sb = ParagraphStyle("sb", parent=s, fontName="Helvetica-Bold")
    hand = ParagraphStyle("hand", parent=s, fontName="Helvetica-Oblique", fontSize=11, leading=13, textColor=colors.HexColor("#1F2F8B"))

    def P_(t, st=s):
        return Paragraph(t, st)

    def box(rows, widths, head=False):
        t = Table([[P_(c, sb if head and i == 0 else s) if isinstance(c, str) else c for c in r] for i, r in enumerate(rows)],
                  colWidths=[w * mm_ for w in widths])
        cmd = [("GRID", (0, 0), (-1, -1), 0.6, colors.black), ("VALIGN", (0, 0), (-1, -1), "TOP"),
               ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
        if head:
            cmd.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E6E6E6")))
        t.setStyle(TableStyle(cmd))
        return t

    head = Table([[P_(f"<b><font size=13>{E['name'].upper()}</font></b><br/>Transporte de cargas · Buenos Aires · Tucumán · "
                      "Salta · Jujuy<br/>Terminal Barracas: Av. Iriarte 3350, CABA · (011) 4302-7741<br/>IVA Responsable "
                      f"Inscripto · CUIT {E['cuit']}"),
                   P_("<para alignment='center'><b><font size=22>R</font></b><br/>Cód. 91</para>"),
                   P_(f"<b><font size=11>REMITO / GUÍA DE CARGA</font></b><br/>N° {E['guia']}<br/>Fecha: 31/10/2025<br/>"
                      f"<b>DUPLICADO - REMITENTE</b>")]], colWidths=[92 * mm_, 18 * mm_, 60 * mm_])
    head.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, colors.black), ("LINEAFTER", (0, 0), (1, 0), 0.8, colors.black),
                              ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    lines = imp_lines(rec)
    st = [head, Spacer(1, 3 * mm_),
          box([["Remitente", f"BROTE SUR COMUNICACIÓN S.R.L. · CUIT {CUIT} · Gorriti 4870, 2° piso, CABA · Retiro a domicilio"],
               ["Destinatario", f"DISTRIBUIDORA NORTE GRANDE S.A. · CUIT {CLI['P12']['cuit']} · {CLI_DOM['P12']}"],
               ["Entregar en", "Depósito central (mismo domicilio). Lunes a viernes de 8 a 16 h. Contacto: Mariela Juárez."]], [28, 142]),
          Spacer(1, 3 * mm_),
          box([["Bultos", "Descripción (dice contener)", "Peso kg", "m³"],
               [str(E["bultos"]), f"Cajas de cartón con material POP impreso: {lines[0][1]} exhibidores de mostrador, {lines[1][1]} "
                                  f"afiches 50 × 70 y {lines[2][1]} stoppers (40 kits, 4 por caja)", str(E["kg"]), E["m3"]]],
              [16, 120, 17, 17], head=True),
          Spacer(1, 3 * mm_),
          box([["Valor declarado", f"$ {D.num(money(rec['total']))} (según factura A 0004-00000399 de Imprenta Gráfica Belgrano S.A.)"],
               ["Flete", f"PAGADO EN ORIGEN · Contado · $ {D.num(E['flete'])} (incluye seguro 1% sobre valor declarado)"],
               ["Plazo estimado", "4 a 5 días hábiles a San Miguel de Tucumán"],
               ["Observaciones", "Frágil - no apilar más de 4 cajas. Exhibidores armados en caja."]], [32, 138]),
          Spacer(1, 3 * mm_),
          P_(f"CAI N° {E['cai']} · Vto. CAI {E['cai_vto'].strftime('%d/%m/%Y')} · Imprenta Gráfica del Sur S.R.L., CUIT 30-68890215-9 · "
             "Habilitación N° 4417 · Del 0045-00210001 al 0045-00225000"),
          Spacer(1, 7 * mm_)]
    stamp = D.Stamp(["DISTRIBUIDORA NORTE GRANDE S.A.", "DEPÓSITO CENTRAL", "RECIBIDO 05 NOV 2025"], seed="ng-rem-st",
                    w=62 * mm_, h_=20 * mm_, color="#7A1F2B")
    recv = [P_("<b>RECIBÍ CONFORME (destinatario)</b>"), Spacer(1, 2 * mm_),
            D.Signature("ng-rem-sig", w=44 * mm_, h_=13 * mm_, color="#1F2F8B"),
            P_("Firma: ______________________________"),
            P_("Aclaración: <font name='Helvetica-Oblique' color='#1F2F8B' size='11'>Hugo Lescano</font>"),
            P_("DNI: <font name='Helvetica-Oblique' color='#1F2F8B' size='11'>27.845.310</font>"),
            P_("Fecha y hora: <font name='Helvetica-Oblique' color='#1F2F8B' size='11'>5/11/25 · 10:40</font>"),
            Spacer(1, 2 * mm_), P_("10 bultos, sin faltantes", hand), Spacer(1, 2 * mm_), stamp]
    chof = [P_("<b>Entregó (transporte)</b>"), Spacer(1, 2 * mm_), D.Signature("ng-rem-chof", w=40 * mm_, h_=12 * mm_, color="#202020"),
            P_("Chofer: Ramón Ibáñez · Interno 14")]
    t = Table([[recv, chof]], colWidths=[90 * mm_, 80 * mm_])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (0, 0), (-1, -1), 0.6, colors.black),
                           ("LINEAFTER", (0, 0), (0, 0), 0.6, colors.black)]))
    st.append(t)
    name = "remito expreso NG 5-11 firmado"
    path = os.path.join(base or CLIENTES, FOLDER["P12"], "POP Q4 2025", D.fname(name) + ".pdf")
    D.scan_story(path, st, seed="ng-remito", when=dt.datetime(2025, 11, 6, 11, 3), margins=(20, 20, 16, 16))
    return path
