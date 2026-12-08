"""Brote Sur - content banks of the retainer clients and the engine that turns them into monthly calendars.

Each retainer client has a bank module d01/cb_<code>.py (cb_r1 … cb_r8). The engine (plan()) walks the client's
retainer months in order and fills every slot of every month (dates and formats come from clientes.slots(), which
follows the contract's scope) with: the dated items of that month first, then evergreen items chosen by pillar
weight, least recently used first, never repeating a tema within GAP months. Campaign rows (content of a project
that is billed apart, e.g. Vendimia 2026) are added on top of the retainer slots and flagged with the project id.

Bank module API (every key optional unless marked *):
  CFG* = {
    "grilla_name": "Grilla Lácteos {MES} {y}",   # file name; tokens {MES} {Mes} {mes} {mm} {y} {yy}
    "reporte_name": "Reporte mensual Lácteos del Plata - {mes} {y}",   # clients with a monthly report
    "redes_txt": "Instagram, Facebook, TikTok",  # shown in the grilla header and the report
    "nets": {"Reel": "IG + TT", "Carrusel": "IG + FB", "Post": "IG + FB", "Historias": "IG + FB Stories"},
    "soc": {"IG": (52400, 1.5), "FB": (86100, 0.15), "TT": (9800, 5.2)},  # followers at Jan 2025, monthly growth %
    "boost": {"2025-08": 1.8},                    # extra growth points in campaign months
    "stories": 4, "carruseles": 5,                # sets of stories and carousels inside the monthly pieces
    "hours": {"Post": ["12:30", "19:00"], "Carrusel": ["12:30"], "Reel": ["20:00"], "Historias": ["10:00"]},
    "cm": "bs12", "apoyo": None,                  # community manager (bs id); weekend support freelancer name
    "resp": {"Reel": ["bs13"], "Carrusel": ["bs10", "bs08"], "Post": ["bs09", "bs10"], "Historias": ["bs15"]},
    "contact": "Gabi",                            # how the team calls the client's approver in comments
    "sent_bd": 4, "approve_bd": (1, 3),           # grilla sent N business days before the month; approval delay
    "comment_rate": 0.12,                         # share of rows with a generic client comment from COMMENTS
    "blackout": [(3, 24), (4, 2)],                # (month, day) with no brand posts
    "newsletter": None,                           # R4 only: {"hora": "09:00", "red": "Mail", "week": 2, "weekday": 1}
  }
  PILARES* = {"Recetas": 4, "Producto": 3, ...}  # relative weights for the evergreen fill
  ITEMS* = [dict(p=pilar, f="RCPH" formats allowed (R reel, C carrusel, P post, H historias, N newsletter),
                 tema=..., copy=..., tags=..., visual=..., com="" client comment, nota="", red=None (override),
                 months={3, 4} allowed months, desde="2025-08", hasta="2026-06", id=optional unique id)]
  DATED = [dict(fecha=(m, d) every year or (y, m, d) once, f="P" (one format), p=..., tema=..., copy=..., tags=...,
                visual=..., apr="05/03" (approval override), com="", nota="")]
  CAMPAIGN = {(y, m): {"project": "P-25-09", "name": "Lanzamiento sin lactosa",
                       "rows": [dict(fecha=(y, m, d), hora="20:00", f="R", red="IG + TT", p=..., tema=..., copy=..., tags=...,
                                     visual=..., resp="bs13", apr="dd/mm", com="", nota="")]}}
  COMMENTS = ["Gabi: ...", ...]                   # generic client comments (fit any piece)
  FECHAS = {(y, m): [(date, qué, qué hacemos)]}   # 'Fechas clave' tab; default: built from DATED and holidays
  REPORT = {...}                                  # monthly report texts (clients with a report), see clientes.reporte
"""
import calendar
import datetime as dt
import hashlib
import importlib
from collections import Counter

from .base import R, CONT, END

MODS = {"R1": "cb_r1", "R2": "cb_r2", "R3": "cb_r3", "R4": "cb_r4", "R5": "cb_r5", "R6": "cb_r6", "R7": "cb_r7", "R8": "cb_r8"}
FMT = {"Reel": "R", "Carrusel": "C", "Post": "P", "Historias": "H", "Newsletter": "N"}
FMT_INV = {v: k for k, v in FMT.items()}
GAP = 12            # months before a tema can come back
START = (2025, 1)

# Argentine national holidays 2025-2026 (fixed and moved), used for the 'Fechas clave' tab and business days
HOLIDAYS = {
    dt.date(2025, 1, 1): "Año Nuevo", dt.date(2025, 3, 3): "Carnaval", dt.date(2025, 3, 4): "Carnaval",
    dt.date(2025, 3, 24): "Día Nacional de la Memoria por la Verdad y la Justicia", dt.date(2025, 4, 2): "Día del Veterano y de los Caídos en Malvinas",
    dt.date(2025, 4, 17): "Jueves Santo", dt.date(2025, 4, 18): "Viernes Santo", dt.date(2025, 5, 1): "Día del Trabajador",
    dt.date(2025, 5, 2): "Feriado puente", dt.date(2025, 5, 25): "Revolución de Mayo", dt.date(2025, 6, 16): "Paso a la Inmortalidad de Güemes",
    dt.date(2025, 6, 20): "Día de la Bandera", dt.date(2025, 7, 9): "Día de la Independencia", dt.date(2025, 8, 15): "Feriado puente",
    dt.date(2025, 8, 17): "Paso a la Inmortalidad de San Martín", dt.date(2025, 10, 12): "Día del Respeto a la Diversidad Cultural",
    dt.date(2025, 11, 21): "Feriado puente", dt.date(2025, 11, 24): "Día de la Soberanía Nacional", dt.date(2025, 12, 8): "Inmaculada Concepción",
    dt.date(2025, 12, 25): "Navidad",
    dt.date(2026, 1, 1): "Año Nuevo", dt.date(2026, 2, 16): "Carnaval", dt.date(2026, 2, 17): "Carnaval",
    dt.date(2026, 3, 23): "Feriado puente", dt.date(2026, 3, 24): "Día Nacional de la Memoria por la Verdad y la Justicia",
    dt.date(2026, 4, 2): "Día del Veterano y de los Caídos en Malvinas", dt.date(2026, 4, 3): "Viernes Santo",
    dt.date(2026, 5, 1): "Día del Trabajador", dt.date(2026, 5, 25): "Revolución de Mayo", dt.date(2026, 6, 15): "Paso a la Inmortalidad de Güemes",
    dt.date(2026, 6, 20): "Día de la Bandera", dt.date(2026, 7, 9): "Día de la Independencia", dt.date(2026, 7, 10): "Feriado puente",
    dt.date(2026, 8, 17): "Paso a la Inmortalidad de San Martín", dt.date(2026, 10, 12): "Día del Respeto a la Diversidad Cultural",
    dt.date(2026, 11, 23): "Día de la Soberanía Nacional", dt.date(2026, 12, 7): "Feriado puente", dt.date(2026, 12, 8): "Inmaculada Concepción",
    dt.date(2026, 12, 25): "Navidad",
}

_mods, _plans = {}, {}


def bank(client):
    if client not in _mods:
        _mods[client] = importlib.import_module(f".{MODS[client]}", __package__)
    return _mods[client]


def cfg(client, key, default=None):
    return bank(client).CFG.get(key, default)


def bd(d):
    return d.weekday() < 5 and d not in HOLIDAYS


def add_bd(d, n):
    step = 1 if n >= 0 else -1
    while n:
        d += dt.timedelta(days=step)
        if bd(d):
            n -= step
    return d


def months(client):
    """Retainer months with data (Jan 2025 to Nov 2026), in order."""
    out = []
    for c in CONT:
        if c["client"] != client:
            continue
        a = max(START, (int(c["inicio"][:4]), int(c["inicio"][5:7])))
        b = (int(c["fin"][:4]), int(c["fin"][5:7])) if c["fin"] else (END.year, END.month)
        b = min(b, (END.year, END.month))
        y, m = a
        while (y, m) <= b:
            if (y, m) not in out:
                out.append((y, m))
            y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return sorted(out)


def _id(it, k):
    return it.get("id") or f"{it['p']}|{it['tema']}"


def items(client):
    B = bank(client)
    out = []
    seen = set()
    for k, it in enumerate(B.ITEMS):
        i = dict(it)
        i["id"] = _id(it, k)
        assert i["id"] not in seen, (client, "tema repetido en ITEMS", i["id"])
        seen.add(i["id"])
        out.append(i)
    return out


def dated(client, y, m):
    """Dated items that fall in (y, m): [(date, item)]."""
    out = []
    for it in getattr(bank(client), "DATED", []):
        f = it["fecha"]
        if len(f) == 2:
            if f[0] == m:
                out.append((dt.date(y, m, f[1]), it))
        elif (f[0], f[1]) == (y, m):
            out.append((dt.date(*f), it))
    return sorted(out, key=lambda x: x[0])


def anchors(client, y, m):
    return {d.day: FMT_INV[it["f"][0]] for d, it in dated(client, y, m)}


def _month_ok(it, y, m):
    k = f"{y}-{m:02d}"
    if it.get("months") and m not in it["months"]:
        return False
    if it.get("desde") and k < it["desde"]:
        return False
    if it.get("hasta") and k > it["hasta"]:
        return False
    return True


def _hash(*k):
    return int(hashlib.sha1("|".join(map(str, k)).encode()).hexdigest()[:8], 16)


def sent_date(client, y, m):
    """Day the month's grilla goes to the client: N business days before the 1st."""
    return add_bd(dt.date(y, m, 1), -cfg(client, "sent_bd", 4))


def approve_date(client, y, m):
    a, b = cfg(client, "approve_bd", (1, 3))
    return add_bd(sent_date(client, y, m), R("apr", client, y, m).randint(a, b))


def plan(client, strict=False):
    """{(y, m): [entry per slot]} for every retainer month; entry = dict(item fields + fecha, hora, formato, red, n, resp,
    apr, com, nota, camp=None|project id). Cached."""
    key = (client, strict)
    if key in _plans:
        return _plans[key]
    from . import clientes as C
    B = bank(client)
    pool = items(client)
    W = B.PILARES
    last = {}
    out = {}
    reuse = []
    seen_ids = {}
    carry = []
    for idx, (y, m) in enumerate(months(client)):
        sl = C.slots(client, y, m)
        chosen = [None] * len(sl)
        text_month = (client, y, m) in C.TEXT
        sc = C.scope(client, y, m)
        if text_month:
            for i, t in enumerate(C.TEXT[(client, y, m)]):
                chosen[i] = dict(p=t[0], tema=t[1], copy=t[2], tags=t[3], visual=t[4], resp=t[5], apr=t[6], com=t[7], nota=t[8],
                                 id=f"{t[0]}|{t[1]}", extra=t[8].startswith("Reel adicional"))
        for d, it in ([] if text_month else dated(client, y, m)):
            c = [i for i, o in enumerate(sl) if chosen[i] is None and o["fecha"] == d and FMT[o["formato"]] in it["f"]]
            assert c, (client, y, m, "no slot for dated item", d, it["tema"])
            chosen[c[0]] = dict(it, id=f"dated|{d}|{it['tema']}", dated=True)
        free_r = [i for i, o in enumerate(sl) if o["formato"] == "Reel" and chosen[i] is None]   # extra reels go on free slots
        xs = {free_r[len(free_r) * (2 * j + 1) // (2 * sc["extra"])] for j in range(sc["extra"])} if sc["extra"] and free_r else set()
        cnt = Counter(c["p"] for c in chosen if c)
        here = set()
        for i, o in enumerate(sl):
            if chosen[i]:
                continue
            f = FMT[o["formato"]]
            cand = [it for it in pool if f in it["f"] and _month_ok(it, y, m) and it["id"] not in here
                    and bool(it.get("extra")) == (i in xs)]
            fresh = [it for it in cand if idx - last.get(it["id"], -999) >= GAP]
            if not fresh:
                if strict or not cand:
                    raise AssertionError(f"{client} {y}-{m:02d}: sin piezas nuevas para {o['formato']} (banco agotado)")
                fresh = sorted(cand, key=lambda it: (last.get(it["id"], -999), _hash(client, y, m, i, it["id"])))[:2]
                reuse.append((client, y, m, fresh[0]["id"]))
            pills = {it["p"] for it in fresh}
            tot = sum(W.get(p, 1) for p in pills) or 1
            n_done = sum(cnt.values()) + 1
            pil = max(sorted(pills), key=lambda p: (W.get(p, 1) / tot * n_done - cnt[p], -_hash(client, y, m, i, p)))
            opts = [it for it in fresh if it["p"] == pil]
            it = min(opts, key=lambda it: (last.get(it["id"], -999), _hash(client, y, m, i, it["id"])))
            chosen[i] = it
            cnt[pil] += 1
            here.add(it["id"])
        for it in chosen:
            if not it.get("dated"):
                last[it["id"]] = idx
        rows = []
        apr0 = approve_date(client, y, m)
        com_bank = list(getattr(B, "COMMENTS", []))
        rate = cfg(client, "comment_rate", 0.12)
        used_com = set()
        for i, (o, it) in enumerate(zip(sl, chosen)):
            rr = R("row", client, y, m, i)
            resp = it.get("resp") or _resp(client, o, rr)
            com = it.get("com", "")
            if not text_month and not com and com_bank and rr.random() < rate:
                k = _hash("com", client, y, m, i) % len(com_bank)
                while k in used_com and len(used_com) < len(com_bank):
                    k = (k + 1) % len(com_bank)
                used_com.add(k)
                com = com_bank[k]
            rows.append(dict(o, p=it["p"], tema=it["tema"], copy=it.get("copy", ""), tags=it.get("tags", ""),
                             visual=it.get("visual", ""), resp=resp, apr=it.get("apr") or apr0.strftime("%d/%m"), com=com,
                             nota=it.get("nota", ""), red=it.get("red") or o["red"], camp=None, item=it["id"],
                             extra=bool(it.get("extra")), status="Publicado", reused=it["id"] in seen_ids and not it.get("dated")))
            if rows[-1]["reused"]:
                pd_ = seen_ids[it["id"]]
                rows[-1]["nota"] = ((rows[-1]["nota"] + " · ") if rows[-1]["nota"] else "") + \
                    f"Repost: ya salió el {pd_.strftime('%d/%m/%y')} (actualizar fecha y precios si aplica)"
            seen_ids[it["id"]] = o["fecha"]
        camp = getattr(B, "CAMPAIGN", {}).get((y, m))
        if camp:
            for k, r in enumerate(camp["rows"]):
                d = dt.date(*r["fecha"])
                fmt = FMT_INV[r["f"]]
                rows.append(dict(fecha=d, hora=r.get("hora") or cfg(client, "hours", {}).get(fmt, ["12:30"])[0], formato=fmt,
                                 red=r.get("red") or cfg(client, "nets").get(fmt, "IG + FB"), p=r["p"], tema=r["tema"], copy=r.get("copy", ""),
                                 tags=r.get("tags", ""), visual=r.get("visual", ""), resp=r.get("resp") or _resp(client, {"formato": fmt, "fecha": d}, R("crow", client, y, m, k)),
                                 apr=r.get("apr") or apr0.strftime("%d/%m"), com=r.get("com", ""),
                                 nota=r.get("nota") or f"Campaña {camp['name']} ({camp['project']}) - se factura aparte",
                                 camp=camp["project"], item=f"camp|{camp['project']}|{k}", extra=False, status="Publicado",
                                 reused=False))
        rows = _traps(client, y, m, rows, carry)
        rows.sort(key=lambda r: (r["fecha"], r["hora"], r["camp"] or ""))
        for n, r in enumerate(rows, 1):
            r["n"] = n
        out[(y, m)] = rows
    _plans[key] = out
    if reuse:
        _plans[(client, "reuse")] = reuse
    return out


# Traps that live in the calendars (documented in _CONTROL/trampas_clientes.md)
TRAPS = {
    ("R6", 2025, 7): {"sin_aprobacion": 2},          # two pieces never approved by the clinic: carried into August
    ("R5", 2026, 11): {"pausa": dt.date(2026, 11, 16)},  # Maleva: publications paused for non-payment, fee invoiced in full
}


def _traps(client, y, m, rows, carry):
    t = TRAPS.get((client, y, m), {})
    if t.get("sin_aprobacion"):
        cand = [r for r in rows if r["formato"] in ("Post", "Carrusel") and not r["camp"] and not r["item"].startswith("dated")]
        for r in cand[-t["sin_aprobacion"]:]:
            r.update(status="Sin aprobación", apr="Pendiente", m=None,
                     nota="No se publicó: sin aprobación de la clínica a tiempo. Pasa a agosto.")
            carry.append(dict(r))
    if t.get("pausa"):
        for r in rows:
            if r["fecha"] >= t["pausa"]:
                r.update(status="Pausado", nota=(r["nota"] + " · " if r["nota"] else "") +
                         "Pausado por falta de pago (aviso de Facundo a Martina, 13/11)")
    if carry and not t:
        days = [d for d in (dt.date(y, m, k) for k in range(1, 15)) if bd(d)]
        for k, r in enumerate(carry):
            d = days[2 + 2 * k]
            rows.append(dict(r, fecha=d, status="Publicado", apr=add_bd(dt.date(y, m, 1), 1).strftime("%d/%m"), carry=True,
                             nota=f"Pasa de {['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'][(m - 2) % 12]} "
                                  "(no se aprobó a tiempo)"))
        carry.clear()
    return rows


def _resp(client, o, rr):
    fmt = o["formato"]
    opts = cfg(client, "resp", {}).get(fmt) or {"Reel": ["bs13"], "Carrusel": ["bs10", "bs08"], "Post": ["bs09", "bs10"],
                                                 "Historias": ["bs15"], "Newsletter": ["bs11"]}[fmt]
    p = rr.choice(opts)
    if p == "bs15" and o["fecha"] < dt.date(2025, 8, 18):     # the intern joined in August 2025
        p = "bs12"
    return p


def check(client):
    """Strict run: raises if a month would need to repeat a tema within GAP months. Returns stats."""
    _plans.pop((client, True), None)
    p = plan(client, strict=True)
    n = sum(len(v) for v in p.values())
    temas = Counter(r["tema"] for v in p.values() for r in v)
    return {"meses": len(p), "filas": n, "temas_unicos": len(temas), "max_repeticiones": max(temas.values())}


def stats(client):
    """Non-strict run: rows, unique temas and the share of reposted items (allowed only after GAP months)."""
    p = plan(client)
    rows = [r for v in p.values() for r in v]
    ret = [r for r in rows if not r["camp"]]
    reused = sum(1 for r in ret if r["reused"])
    by_fmt = Counter(r["formato"] for r in ret)
    return {"meses": len(p), "filas": len(rows), "campaña": len(rows) - len(ret), "reposts": reused,
            "reposts_%": round(100 * reused / len(ret), 1), "items_banco": len(items(client)), "por_formato": dict(by_fmt)}
