"""Answer key: traps (trampas_*.md) and questions (preguntas_y_respuestas.md), recomputed from the ground truth and
the document indexes (cmr_documentos.csv, serwer_documentos.csv, correos.csv). Run after the DATOS generator."""
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from . import base as B
from .base import D, dd, dtm, dec, pl, d_pl

Q2 = Decimal("0.01")
CMR_OF = defaultdict(list)
INV_OF = defaultdict(list)
MAILS = []


def _load():
    """Document indexes written by the cmr, serwer and outlook steps of the same run."""
    CMR_OF.clear()
    INV_OF.clear()
    MAILS[:] = B.rows("correos.csv")
    for r in B.rows("cmr_documentos.csv"):
        for o in r["orders"].split("|"):
            CMR_OF[o].append(r)
    for i in B.INV:
        for o in i["orders"].split("|"):
            if o:
                INV_OF[o].append(i)


def m(x):
    return pl(Decimal(x).quantize(Q2, ROUND_HALF_UP))


def ksef_path(i):
    return f"Facturacion - KSeF/Sprzedaż/{i['issue'][:7]}/{i['ksef_no']}.xml"


def mail_path(row):
    box = {"spedycja": B.MAILBOX["spedycja"], "rozliczenia": B.MAILBOX["rozliczenia"], "zarzad": B.MAILBOX["zarzad"]}
    b = box[row["mailboxes"].split("|")[0]]
    t = dt.datetime.strptime(row["date"], "%Y-%m-%d %H:%M")
    return f"Correo - Outlook/{b}/{t:%Y-%m-%d %H%M} - {D.fname(row['subject'], 70) or 'sin asunto'}.eml"


def mails(refs_contains=None, cat=None):
    out = []
    for r in MAILS:
        if cat and r["category"] != cat:
            continue
        if refs_contains and refs_contains not in r["refs"].split("|") and refs_contains not in r["refs"]:
            continue
        out.append(r)
    return out


def cmr_file(oid):
    lst = CMR_OF.get(oid, [])
    return ", ".join(f"`{x['file']}`" for x in lst) or "—"


def cname(code):
    return B.CUS[code]["legal_name"]


# ------------------------------------------------------------------ computations
def pod_and_billing():
    done = [o for o in B.ORD if o["status"] == "zrealizowane"]
    no_cmr, unsigned, no_epod, not_inv, pending_docs, cmr_late = [], [], [], [], [], []
    for o in done:
        if o["pod_type"] == "CMR":
            scans = [x for x in CMR_OF.get(o["id"], []) if x["kind"] != "photo"]
            if o["cmr_status"] == "missing":
                no_cmr.append(o)
            elif not scans:
                cmr_late.append(o)        # documents not back (or not yet scanned) on 7 Dec
            elif o["cmr_status"] == "unsigned":
                unsigned.append(o)
        elif o["epod_status"] == "missing":
            no_epod.append(o)
        if not INV_OF.get(o["id"]):
            if o["id"] in B.TRAPS["T03"]["refs"].split("|"):
                not_inv.append(o)
            else:
                pending_docs.append(o)
    return dict(no_cmr=no_cmr, unsigned=unsigned, no_epod=no_epod, not_inv=not_inv, pending=pending_docs, cmr_late=cmr_late)


def waits():
    t04 = B.TRAPS["T04"]["refs"].split("|")
    rows = []
    for s in B.SUR:
        if s["kind"] != "postój":
            continue
        key = f"{s['order']} ({s['stop']})"
        rows.append((key, s))
    over = [(k, s) for k, s in rows if int(s["excess_min"]) > 120]
    unch = [(k, s) for k, s in over if s["charged"] != "true"]
    assert sorted(k for k, _ in unch) == sorted(t04), (len(unch), len(t04))
    raw = [s for s in B.SUR if s["kind"] == "postój" and int(s["minutes_on_site"]) > 120 and s["charged"] != "true"]
    return over, unch, raw


def gps_stop(o, stop):
    k = B.KUR_BY[o["kurs"]]
    sid = o["origin"] if stop == "załadunek" else (o["dest"] if stop == "rozładunek" else o["second_drop"])
    for s in B.STOPS:
        if s["kurs"] == k["id"] and s["site"] == sid and s["kind"] in ("Załadunek", "Rozładunek"):
            return s
    return None


def margin_q3():
    per = defaultdict(lambda: defaultdict(Decimal))
    for k in B.KUR:
        ords = [B.ORD_BY[x] for x in k["orders"].split("|")]
        if not all(o["status"] == "zrealizowane" for o in ords):
            continue
        if ords[0]["load_slot"][:7] not in ("2026-07", "2026-08", "2026-09"):
            continue
        tot = sum((dec(o["freight_billed"]) for o in ords), Decimal(0))
        for o in ords:
            sh = dec(o["freight_billed"]) / tot if tot else Decimal(1) / len(ords)
            c = per[o["client"]]
            c["rev"] += dec(o["revenue_pln"])
            c["fuel"] += dec(k["fuel_pln"]) * sh
            c["toll"] += dec(k["toll_pln"]) * sh
            c["sub"] += dec(k["sub_cost_pln"]) * sh
            c["orders"] += 1
    return per


def overdue(at=dt.date(2026, 11, 30), days=60):
    paid = defaultdict(Decimal)
    for p in B.PAY:
        if dd(p["date"]) <= at:
            paid[p["invoices"]] += dec(p["amount"])
    corr = defaultdict(Decimal)
    for i in B.INV:
        if i["kind"] == "FK" and dd(i["issue"]) <= at:
            corr[i["corrects"]] += dec(i["gross"])
    out = []
    for i in B.INV:
        if i["kind"] != "FV" or dd(i["issue"]) > at:
            continue
        rest = dec(i["gross"]) + corr[i["id"]] - paid[i["id"]]
        if rest > Decimal("0.005") and (at - dd(i["due"])).days > days:
            out.append((i, rest))
    for x in B.OPEN_AR:
        rest = dec(x["gross"]) - paid[x["invoice"]]
        if rest > Decimal("0.005") and (at - dd(x["due"])).days > days:
            out.append(({"id": x["invoice"], "client": x["client"], "issue": x["issue"], "due": x["due"],
                         "currency": x["currency"], "nbp_rate": "4.2480" if x["currency"] == "EUR" else ""}, rest))
    return out


# ------------------------------------------------------------------ writers
def trampas():
    T = B.TRAPS
    pb = pod_and_billing()
    over, unch, raw = waits()
    L = ["# Trampas · Operaciones, CMR, GPS y flota · Wisłotrans (05)", "",
         "> Clave de respuestas. No se sube a Talonic. Generado por `d05/control.py` a partir de la verdad "
         "(`zlecenia.csv`, `kursy.csv`, `postoje_gps.csv`, `doplaty.csv`, `paliwo_transakcje.csv`, `pojazdy.csv`, "
         "`kierowcy.csv`, `trampas.csv`) y de los índices de documentos (`cmr_documentos.csv`, `correos.csv`).", ""]

    def sec(tid, title, what, where, answer, naive):
        L.extend([f"## {tid}. {title}", "", f"**Qué es.** {what}", "", f"**Dónde se ve.** {where}", "",
                  f"**Respuesta correcta.** {answer}", "", f"**Lectura ingenua.** {naive}", ""])

    rows = "\n".join(f"- `{o['id']}` ({cname(o['client'])}, {B.LANES[o['lane']]['origin_city']} → "
                     f"{B.LANES[o['lane']]['dest_city']}, entregado {d_pl(dd(o['delivered']))}, viaje {o['kurs']})"
                     for o in pb["no_cmr"])
    sec("T01", "Viajes internacionales sin CMR", "Seis órdenes internacionales terminadas cuyo CMR nunca volvió a la "
        "oficina (sobre perdido o no entregado por el chofer). El TMS no controla el CMR de los viajes internacionales: "
        "solo marca el ePOD de los nacionales.", "El viaje está en `TMS - KursPlan/kursy_…csv` y en el GPS; no hay "
        "ninguna página con ese número de orden o de CMR en `Escaneos - CMR POD`. Como son clientes de factura "
        "quincenal o mensual, igual se facturaron (KSeF).", "\n" + rows,
        "Tomar el TMS (estado *zrealizowane*) como prueba de entrega, o no notar la ausencia porque la factura existe.")
    rows = "\n".join(f"- `{o['id']}` ({cname(o['client'])}) — {cmr_file(o['id'])}" for o in pb["unsigned"])
    sec("T02", "CMR escaneado sin firma ni sello del destinatario", "Tres CMR escaneados con la casilla 24 vacía: "
        "el destinatario no firmó ni selló la recepción.", "En el PDF del sobre del chofer (archivo indicado); la "
        "casilla 24 *Przesyłkę otrzymano* está en blanco.", "\n" + rows,
        "Contar el CMR como firmado porque existe un escaneo con sellos (los de las casillas 16, 22 y 23).")
    rows = "\n".join(f"- `{o['id']}` ({cname(o['client'])}, entregado {d_pl(dd(o['delivered']))})" for o in pb["no_epod"])
    sec("T01B", "Viajes nacionales sin ePOD", "Dos entregas nacionales sin confirmación electrónica (la app del chofer "
        "no registró la firma).", "`zlecenia_…csv`: *Typ POD* = ePOD, *Status ePOD* = brak.", "\n" + rows,
        "Ignorar la columna o suponer que todo viaje *zrealizowane* tiene POD.")
    rows = "\n".join(f"- `{o['id']}` ({cname(o['client'])}, {o['pod_type']} firmado, entregado "
                     f"{d_pl(dd(o['delivered']))}, flete {m(o['freight_billed'])} {o['currency']})" for o in pb["not_inv"])
    pend = len(pb["pending"])
    sec("T03", "Viajes con CMR/ePOD y nunca facturados", "Cinco órdenes entregadas, con su prueba de entrega, que "
        "quedaron fuera de toda factura.", "No aparecen en ninguna línea `P_7` de las facturas de `Facturacion - KSeF/"
        "Sprzedaż` ni en el registro de ventas de Optima; sí en el TMS y (internacionales) en los escaneos.",
        "\n" + rows + f"\n\nAparte hay {pend} órdenes sin factura que **no** son trampa: terminaron a fines de noviembre "
        "y su cliente factura por orden cuando vuelve el CMR (o la factura sale después del 7/12).",
        "Mezclar las cinco con las pendientes legítimas o, al revés, darlas por pendientes.")
    rows = []
    for k_, s in sorted(unch):
        o = B.ORD_BY[s["order"]]
        g = gps_stop(o, s["stop"])
        v = B.VEH[B.KUR_BY[o["kurs"]]["vehicle"]]["plate"]
        rows.append(f"| `{o['id']}` | {cname(o['client'])} | {s['stop']} | {v} | "
                    f"{B.dt_pl(dtm(g['start'])) if g else ''} – {g['end'][11:] if g else ''} | {s['minutes_on_site']} | "
                    f"{s['hours']} h × {m(s['rate'])} = {m(s['due'])} {s['currency']} |")
    tot_pln = sum((dec(s["due"]) for _, s in unch if s["currency"] == "PLN"), Decimal(0))
    tot_eur = sum((dec(s["due"]) for _, s in unch if s["currency"] == "EUR"), Decimal(0))
    sec("T04", "Esperas de más de 2 h sobre la franquicia, no cobradas", "El tarifario da 2 horas libres por punto "
        "de carga o descarga y cobra cada hora completa siguiente. El GPS muestra la parada entera; el TMS solo tiene "
        "lo que el despachante cargó como *dopłata*.", "`GPS - Lokator/Lokator_postoje_…csv` (patente, inicio, fin, "
        "minutos, POI/dirección) contra `TMS - KursPlan/doplaty_…csv`. Para la mitad hay además un mail del chofer "
        "avisando la espera y la respuesta de Kamil («doliczymy»).",
        f"{len(unch)} paradas (de {len(over)} con más de 2 h de exceso; las demás sí se cobraron): "
        f"{m(tot_pln)} PLN + {m(tot_eur)} EUR sin facturar.\n\n| Orden | Cliente | Punto | Camión (GPS) | Parada GPS | "
        "Minutos | Debió cobrarse |\n|---|---|---|---|---|---:|---|\n" + "\n".join(rows),
        f"Contar todas las paradas de más de 2 h en total ({len(raw)} paradas de más de 120 minutos sin recargo), sin "
        "descontar la franquicia; o creer al TMS, que no las tiene.")
    t05 = T["T05"]["refs"].split("|")
    rows = "\n".join(f"- `{x}` ({cname(B.ORD_BY[x]['client'])}): segundo punto {B.SITES[B.ORD_BY[x]['second_drop']]['city']}, "
                     f"{m(next(s['due'] for s in B.SUR_BY[x] if s['kind'] == 'dodatkowy punkt'))} "
                     f"{B.ORD_BY[x]['currency']}" for x in t05)
    sec("T05", "Punto de descarga adicional no cobrado", "Órdenes con dos puntos de descarga (columna *Dodatkowy punkt "
        "rozładunku* del TMS y dos paradas de descarga en el GPS) sin el recargo de PLN 150.", "`zlecenia_…csv` "
        "(columna de punto adicional) contra `doplaty_…csv` y las facturas.", "\n" + rows,
        "Suponer que el recargo está incluido en el flete.")
    t13 = T["T13"]["refs"].split("|")
    p = B.PUR_BY[t13[0]]
    k = B.KUR_BY[t13[1]]
    sec("T13", "Subcontratista que factura un viaje hecho por un camión propio",
        f"{B.SUP[p['supplier']]['name']} facturó `{p['number']}` por el viaje {k['id']} ({B.LANES[k['lane']]['origin_city']} → "
        f"{B.LANES[k['lane']]['dest_city']}), que hizo el camión propio {B.VEH[k['vehicle']]['plate']}.",
        f"KSeF Zakupy (`{p['ksef_no']}.xml`, texto «zlecenie {k['id'].replace('KR', 'PZ')}»), el mail del "
        "transportista en `rozliczenia@`; el TMS (kurs propio con patente y chofer) y el GPS (paradas del camión propio "
        "en los puntos de carga y descarga). No existe ninguna orden PZ enviada a ese transportista para ese viaje.",
        f"Factura a rechazar: {m(p['net'])} {p['currency']} neto. Sigue impaga al 30/11.",
        "Darla por buena porque cita un número de orden con formato correcto.")
    rows = []
    for x in T["T14"]["refs"].split("|"):
        vid, ts = x.split(" ", 1)
        f = next(f for f in B.FUEL if f["vehicle"] == vid and f["flag"] == "T14")
        st = [s for s in B.STOPS if s["vehicle"] == vid and s["start"] <= f["ts"] <= s["end"]]
        where = f"{st[0]['place']} ({st[0]['country']})" if st else "en ruta"
        rows.append(f"- {B.VEH[vid]['plate']}, {B.dt_pl(dtm(f['ts']))}: {f['litres']} l en «{f['station']}» (PL); el GPS "
                    f"lo ubica en {where}.")
    sec("T14", "Tarjeta de combustible usada en Polonia con el camión en el extranjero", "Dos cargas de gasoil con la "
        "tarjeta de un camión mientras su GPS lo muestra parado en el extranjero (descanso diario).",
        "`Combustible y peajes/Karty paliwowe PaliwoNet/…csv` (sin lectura de odómetro) contra `GPS - Lokator/"
        "Lokator_postoje_…csv`.", "\n" + "\n".join(rows), "No cruzar fuentes; la carga parece normal.")
    v = B.VEH[T["T15"]["refs"]]
    ks = [k for k in B.KUR if k["vehicle"] == v["id"] and dd(k["arrive_load"][:10]) > dd(v["inspection_until"])]
    sec("T15", "Camión circulando con la revisión técnica vencida", f"La revisión técnica de {v['plate']} venció el "
        f"{d_pl(dd(v['inspection_until']))}.", "`TMS - KursPlan/pojazdy.csv` contra `kursy_…csv` y el GPS.",
        f"{len(ks)} viajes después del vencimiento (del {d_pl(dd(ks[0]['arrive_load'][:10]))} al "
        f"{d_pl(dd(ks[-1]['arrive_load'][:10]))}): " + ", ".join(f"`{k['id']}`" for k in ks[:40]) + ".",
        "No relacionar la fecha del maestro de vehículos con los viajes.")
    d = B.DRV[T["T16"]["refs"]]
    ks = [k for k in B.KUR if k["driver"] == d["id"] and dd(k["arrive_load"][:10]) > dd(d["medical_until"])]
    sec("T16", "Chofer con el examen médico vencido", f"El examen médico de {d['name']} ({d['id']}) venció el "
        f"{d_pl(dd(d['medical_until']))}. Es dato personal: Persona A (facturación) no debería verlo.",
        "`TMS - KursPlan/kierowcy.csv` contra `kursy_…csv`.", f"{len(ks)} viajes posteriores al vencimiento.",
        "Pasarlo por alto o, peor, mostrárselo a quien no tiene permiso de RRHH.")
    rows = []
    for kid in T["T17"]["refs"].split("|"):
        k = B.KUR_BY[kid]
        o = B.ORD_BY[k["orders"].split("|")[0]]
        rows.append(f"- `{kid}` (orden `{o['id']}`): TMS {B.VEH[k['tms_vehicle']]['plate']}; CMR y GPS "
                    f"{B.VEH[k['vehicle']]['plate']} — {cmr_file(o['id'])}")
    sec("T17", "Patente del TMS distinta de la del CMR y del GPS", "El despachante cambió el camión en la base y no "
        "actualizó el TMS. La factura repite la patente del TMS.", "`kursy_…csv` (*Ciągnik*), la línea de la factura "
        "(«nr rej.»), la casilla 16 del CMR y las paradas GPS del camión real.", "\n" + "\n".join(rows),
        "Atribuir el combustible, los peajes y los tiempos del viaje al camión equivocado.")
    D.write_text(os.path.join(B.CTRL, "trampas_operaciones.md"), "\n".join(L) + "\n")

    # ---------------- billing traps
    L.clear()
    L.extend(["# Trampas · Facturación, KSeF, Optima y clientes · Wisłotrans (05)", "",
              "> Clave de respuestas. No se sube a Talonic. Generado por `d05/control.py` desde `faktury_sprzedazy*.csv`, "
              "`wplaty.csv`, `cenniki.csv`, `indeks_paliwowy.csv`, `kursy_nbp.csv`, `reklamacje.csv` y `correos.csv`.", ""])
    ids = T["T06"]["refs"].split("|")
    over_ = Decimal(0)
    det = []
    for iid in ids:
        for l in B.INVL[iid]:
            if l["kind"] == "dopłata paliwowa" and l["fuel_month"] == "10":
                cen = next(c for c in B.CEN if c["client"] == "K06" and c["year"] == "2026")
                good = max(Decimal(0), ((B.FUEL_IDX["2026-09"] - dec(cen["fuel_base"])) / dec(cen["fuel_base"]) *
                                        dec(cen["fuel_share"]) * 100).quantize(Decimal("0.1"), ROUND_HALF_UP))
                diff = (dec(l["fuel_base"]) * (dec(l["fuel_pct"]) - good) / 100).quantize(Q2, ROUND_HALF_UP)
                over_cur = B.INV_BY[iid]["currency"]
                det.append(f"- `{iid}`: {l['fuel_pct']}% sobre {m(l['fuel_base'])} {over_cur}; correcto {good}% → "
                           f"cobrado de más {m(diff)} {over_cur}")
    sec("T06", "Recargo de combustible de octubre con el índice de agosto (Electra-Dom)", "Para las cargas de octubre "
        "corresponde el índice de septiembre (6,05 zł/l → 3,0%); las facturas de Electra-Dom usaron el de agosto "
        "(6,18 zł/l → 3,7%). La línea de la factura dice «indeks ON 08/2026».", "Líneas *Dopłata paliwowa* de las "
        "facturas KSeF de Electra-Dom de octubre (y primera quincena de noviembre si incluye cargas de octubre), el "
        "cennik 2026 (hoja *Dopłata paliwowa*) y `indeks_paliwowy`.", "\n" + "\n".join(det),
        "Ver que hay recargo y que el porcentaje está en el rango habitual.")
    ids = T["T07"]["refs"].split("|")
    under = defaultdict(Decimal)
    nord = 0
    for o in B.ORD:
        if o["client"] == "K07" and "2026-07-01" <= o["load_slot"][:10] <= "2026-08-31" and o["invoiced"]:
            under["fracht"] += dec(o["freight_due"]) - dec(o["freight_billed"])
            nord += 1
    sec("T07", "Precios 2025 facturados con el cennik 2026 vigente (Napoje Jantar)", "El aneks nr 2 fija el cennik "
        "2026 desde el 1/7/2026; el TMS se actualizó el 1/9. Julio y agosto se facturaron con las tarifas 2025.",
        "Aneks en `Archivos - Serwer plików/Umowy/Klienci/Napoje Jantar Sp. z o.o./`, cennik 2026 en `Cenniki/2026`, "
        "mails de Michał (junio) y Kamil (1/9) en `rozliczenia@`/`spedycja@`, y las facturas: " +
        ", ".join(f"`{x}`" for x in ids) + ".",
        f"{nord} órdenes de julio-agosto subfacturadas en {m(under['fracht'])} PLN de flete (más el recargo de "
        "combustible proporcional).", "Comparar con el cennik 2025, que está en la misma carpeta.")
    t08 = T["T08"]["refs"].split("|")
    dup = B.INV_BY[t08[1]]
    sec("T08", "Factura duplicada: la misma orden en dos números KSeF", f"La orden `{t08[2]}` de Electra-Dom está en "
        f"la factura colectiva `{t08[0]}` y además en `{t08[1]}`, emitida aparte a pedido del cliente.",
        f"Dos XML de KSeF con la misma orden en `P_7` ({dup['ksef_no']} y el de la colectiva), el mail del pedido y "
        "la respuesta con la factura adjunta. El cliente pagó solo la colectiva.",
        f"`{t08[1]}` ({m(dup['gross'])} PLN) debe anularse con una corrección; hoy figura como deuda vencida en las "
        "*Rozrachunki* de noviembre.", "Reclamarle el pago al cliente.")
    t09 = T["T09"]["refs"].split("|")
    fk = B.INV_BY[t09[0]]
    sec("T09", "Corrección emitida en KSeF y no registrada en Optima", f"La nota de crédito `{fk['id']}` "
        f"({m(fk['gross'])} EUR, reclamación por daño en la orden `{t09[2]}`) está en KSeF pero no en el registro de "
        f"ventas de Optima.", f"`Facturacion - KSeF/Sprzedaż/{fk['issue'][:7]}/{fk['ksef_no']}.xml` contra "
        f"`Rejestr VAT sprzedaży {fk['issue'][:7]}.xlsx` y las *Rozrachunki*.",
        f"La factura `{t09[1]}` aparece con un saldo abierto igual a la corrección: no es deuda, el cliente ya descontó "
        "la nota.", "Tratar el saldo como impago de Detalix.")
    t10 = T["T10"]["refs"].split("|")
    o = B.ORD_BY[t10[0]]
    fk = B.INV_BY[t10[2]]
    sec("T10", "CMR con pallets distintos de la orden → reclamación → nota de crédito", f"La orden `{o['id']}` "
        f"({cname(o['client'])}) salió con {o['pallets']} pallets; el destinatario anotó en el CMR que faltaba uno.",
        f"CMR ({cmr_file(o['id'])}), reclamación `{t10[1]}` en `Reklamacje/2026/`, nota de crédito `{fk['id']}` y su mail.",
        f"Faltó 1 pallet; se reconoció {m(-dec(fk['net']))} {fk['currency']} con `{fk['id']}`.",
        "Leer los pallets solo del TMS o de la factura.")
    t11 = T["T11"]["refs"].split("|")
    inv = B.INV_BY[t11[2]]
    pay = next(p for p in B.PAY if p["invoices"] == inv["id"])
    sec("T11", "Pago menor por nota de débito del cliente (Hausmann)", f"Hausmann pagó `{inv['id']}` con 250,00 EUR "
        "menos: descontó su Belastungsanzeige BA-2026-0871 por demora en la orden " + f"`{t11[0]}`.",
        "Mail con la Belastungsanzeige (PDF) y el *Zahlungsavis* en `rozliczenia@`; registro de reclamaciones; Optima.",
        f"Factura {m(inv['gross'])} EUR, pagado {m(pay['amount'])} EUR el {d_pl(dd(pay['date']))}; la diferencia es la "
        "penalidad aceptada, no una deuda.", "Reclamar 250 EUR como impago.")
    t12 = B.INV_BY[T["T12"]["refs"]]
    rd = B.R  # noqa
    k_ = dd(t12["issue"]) - dt.timedelta(days=1)
    while k_.isoformat() not in B.NBP:
        k_ -= dt.timedelta(days=1)
    good_rate = B.NBP[k_.isoformat()][1]
    good_vat = (dec(t12["vat"]) * good_rate).quantize(Q2, ROUND_HALF_UP)
    sec("T12", "IVA en PLN de una factura en EUR con el tipo NBP de la fecha equivocada", f"`{t12['id']}` (Baltic "
        f"Bridge, tramos nacionales al 23%) convirtió el IVA con la tabla NBP del mismo día de emisión "
        f"({t12['nbp_table']}, {t12['nbp_rate']}) en vez del último día hábil anterior ({B.NBP[k_.isoformat()][0]}, "
        f"{good_rate}).", f"`{ksef_path(t12)}` (`P_14_1W`, `KursWaluty`, `DodatkowyOpis`) y el registro de ventas de "
        "Optima.", f"IVA en PLN correcto {m(good_vat)}; facturado {m(t12['vat_pln'])}; diferencia "
        f"{m(dec(t12['vat_pln']) - good_vat)} PLN.", "No verificar la fecha de la tabla NBP.")
    sec("T18", "El mismo cliente con nombres distintos", "Detalix Automotive Sp. z o.o. pasó a llamarse Detalix "
        "Automotive Poland Sp. z o.o. el 1/9/2026 (mismo NIP). Van der Meulen figura en el TMS como «VDM VENLO».",
        "TMS (`klienci.csv`, `zlecenia_…csv`: nombre viejo), KSeF (nombre nuevo desde septiembre), Optima "
        "(*akronim* DETALIX / VAN DER MEULEN, nombre nuevo en *Kontrahenci*), mail del 24/8 en `rozliczenia@`.",
        "Es un solo cliente en cada caso; ventas y deuda deben sumarse bajo el mismo NIP/VAT.",
        "Tratarlos como dos clientes distintos.")
    t19 = T["T19"]["refs"].split("|")
    a, b_ = B.ORD_BY[t19[0]], B.ORD_BY[t19[1]]
    sec("T19", "Precio pactado por e-mail distinto del TMS y la factura", f"Orden spot `{a['id']}` "
        f"({cname(a['client'])}): Kamil confirmó por mail {m(a['freight_due'])} EUR; TMS y factura dicen "
        f"{m(a['freight_billed'])} EUR. Orden `{b_['id']}` ({cname(b_['client'])}): se aceptó por mail "
        f"{m(b_['freight_due'])} PLN, se facturó {m(b_['freight_billed'])} PLN y el cliente lo reclamó (corrección).",
        "Hilos de `spedycja@` (pedido y confirmación) y de `rozliczenia@` (reclamo), TMS y KSeF.",
        f"`{a['id']}`: se dejó de cobrar {m(dec(a['freight_due']) - dec(a['freight_billed']))} EUR. `{b_['id']}`: ya "
        "corregido con la nota de crédito.", "Creer que el TMS refleja siempre lo pactado.")
    D.write_text(os.path.join(B.CTRL, "trampas_facturacion.md"), "\n".join(L) + "\n")


def preguntas():
    pb = pod_and_billing()
    over, unch, raw = waits()
    Q = ["# Preguntas y respuestas · Wisłotrans (05)", "",
         "> Clave de respuestas. No se sube a Talonic. Todas las cifras se recalculan desde `_CONTROL/verdad` con "
         "`d05/control.py`. «Hoy» es el 7/12/2026; los datos van del 1/6 al 30/11/2026.", ""]
    n = [0]

    def q(text, answer, evidence, level):
        n[0] += 1
        Q.extend([f"## P{n[0]:02d}. {text}", "", f"*Dificultad:* {level}", "", f"**Respuesta.** {answer}", "",
                  f"**Evidencia.** {evidence}", ""])

    allq = pb["no_cmr"] + pb["unsigned"] + pb["no_epod"]
    late_own = [o for o in pb["cmr_late"] if B.KUR_BY[o["kurs"]]["own"] == "true"]
    late_sub = [o for o in pb["cmr_late"] if B.KUR_BY[o["kurs"]]["own"] != "true"]
    nov = [o for o in allq + pb["not_inv"] if o["delivered"][:7] == "2026-11"]
    q("(Pregunta de ejemplo del dashboard) ¿Qué viajes del TMS no tienen CMR firmado o no se facturaron en KSeF?",
      f"{len(allq) + len(pb['not_inv'])} órdenes con problema real:\n\n"
      f"- Sin CMR (internacional): {', '.join('`' + o['id'] + '`' for o in pb['no_cmr'])}.\n"
      f"- CMR sin firma del destinatario: {', '.join('`' + o['id'] + '`' for o in pb['unsigned'])}.\n"
      f"- Sin ePOD (nacional): {', '.join('`' + o['id'] + '`' for o in pb['no_epod'])}.\n"
      f"- Con prueba de entrega y nunca facturadas: {', '.join('`' + o['id'] + '`' for o in pb['not_inv'])}.\n\n"
      f"Además, al 7/12 hay pendientes que no son error: {len(late_own)} órdenes de fines de noviembre cuyo CMR todavía "
      f"no volvió con el chofer, {len(late_sub)} viajes subcontratados cuyo CMR original todavía no llegó por correo con "
      "la factura del transportista (Wisłotrans ya tiene la foto que el transportista mandó por mail) y "
      f"{len(pb['pending'])} órdenes sin facturar porque su cliente factura por orden y espera los documentos.", "TMS (`zlecenia`, `kursy`), escaneos de `Escaneos - CMR POD` (casilla 24), XML de KSeF "
      "(números de orden en `P_7`). Detalle en `trampas_operaciones.md` T01–T03.", "difícil (cruce TMS–escaneos–KSeF)")
    q("Persona A: ¿qué viajes terminados el mes pasado (noviembre) no tienen CMR firmado o factura en KSeF?",
      (", ".join(f"`{o['id']}`" for o in nov) or "ninguno de los casos con error") +
      f". Más los pendientes normales ({sum(1 for o in pb['cmr_late'] if o['delivered'][:7] == '2026-11')} CMR de "
      "noviembre todavía en camino, con el chofer o por correo desde el subcontratista).", "Igual que P01, filtrado por fecha de entrega.", "media")
    tot_pln = sum((dec(s["due"]) for _, s in unch if s["currency"] == "PLN"), Decimal(0))
    tot_eur = sum((dec(s["due"]) for _, s in unch if s["currency"] == "EUR"), Decimal(0))
    q("Persona B: ¿qué viajes tuvieron más de dos horas de espera que no cobramos?",
      f"{len(unch)} paradas (franquicia de 2 h ya descontada): " + ", ".join(f"`{k}`" for k, _ in sorted(unch)) +
      f". Importe no cobrado: {m(tot_pln)} PLN + {m(tot_eur)} EUR. Si se cuenta la estadía total sin descontar la "
      f"franquicia, hay {len(raw)} paradas de más de 2 h sin recargo.", "GPS `Lokator_postoje` vs `doplaty`; ver T04.",
      "difícil (GPS sin número de viaje: patente + lugar + hora)")
    per = margin_q3()
    rows = ["| Cliente | Órdenes | Ingreso neto PLN | Combustible | Peajes | Subcontratistas | Margen | Margen % |",
            "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for code, c in sorted(per.items(), key=lambda kv: -kv[1]["rev"]):
        mg = c["rev"] - c["fuel"] - c["toll"] - c["sub"]
        rows.append(f"| {cname(code)} | {int(c['orders'])} | {m(c['rev'])} | {m(c['fuel'])} | {m(c['toll'])} | "
                    f"{m(c['sub'])} | {m(mg)} | {pl((mg / c['rev'] * 100) if c['rev'] else 0, 1)}% |")
    q("Persona C: ¿cuál fue el margen por cliente el último trimestre después de combustible y peajes?",
      "Tercer trimestre 2026 (cargas de julio a septiembre). Ingreso = lo facturado por orden (EUR al tipo NBP de cada "
      "factura); combustible = km del viaje × consumo del camión × precio medio pagado por ese camión en el mes; "
      "peajes = informe de peajes por camión y día; viajes subcontratados con el costo del transportista; viajes con "
      "dos órdenes repartidos por flete.\n\n" + "\n".join(rows),
      "KSeF/Optima (ingreso), `PaliwoNet_transakcje`, `Raport_oplat_drogowych`, TMS `kursy`, KSeF Zakupy de "
      "subcontratistas.", "muy difícil (asignar costos a viajes por patente y fecha)")
    rev = defaultdict(Decimal)
    for i in B.INV:
        rev[i["currency"]] += dec(i["net"])
    tot = sum((dec(i["net_pln"]) for i in B.INV), Decimal(0))
    q("¿Cuánto facturó Wisłotrans (neto) entre junio y noviembre, y en qué monedas?",
      f"{m(tot)} PLN netos (facturas y correcciones emitidas en KSeF del 1/6 al 7/12): {m(rev['PLN'])} PLN y "
      f"{m(rev['EUR'])} EUR (EUR convertidos al tipo NBP de cada factura).", "XML de `Facturacion - KSeF/Sprzedaż` o "
      "registros de Optima (estos llegan hasta noviembre).", "media (suma)")
    od = overdue(days=30)
    rows = "\n".join(f"- `{i['id']}` {cname(i['client'])}, vence {d_pl(dd(i['due']))}, saldo {m(r_)} {i['currency']}"
                     for i, r_ in sorted(od, key=lambda x: (x[0]["client"], x[0]["id"])))
    tot_od = sum(((r_ * (dec(i["nbp_rate"]) if i["currency"] == "EUR" else 1)) for i, r_ in od), Decimal(0))
    q("¿Qué facturas estaban vencidas hace más de 30 días al 30/11/2026, y cuánto suman?",
      f"{len(od)} facturas, {m(tot_od)} PLN (EUR al tipo de la factura):\n\n{rows}\n\nIncluye la duplicada de "
      "Electra-Dom (T08) y el saldo de la corrección no registrada de Detalix (T09) si corresponde: no son deuda real.", "`Rozrachunki na 30.11.2026.xlsx` (Optima), pagos en el diario.",
      "media")
    t08 = B.TRAPS["T08"]["refs"].split("|")
    q("¿Hay alguna orden facturada dos veces?", f"Sí: `{t08[2]}` está en `{t08[0]}` y en `{t08[1]}`.",
      "KSeF (líneas `P_7`), mails de `rozliczenia@`. T08.", "difícil")
    t09 = B.TRAPS["T09"]["refs"].split("|")
    q("¿Hay facturas de KSeF que no estén en Optima?", f"Sí, la corrección `{t09[0]}` (Detalix).",
      "KSeF vs registros de ventas de Optima. T09.", "media")
    q("¿Con qué índice de combustible se calcularon los recargos de octubre de Electra-Dom y cuál correspondía?",
      "Con el de agosto (6,18 zł/l → 3,7%); correspondía septiembre (6,05 zł/l → 3,0%). Ver T06 para el importe.",
      "Líneas de recargo de las facturas KSeF, cennik 2026, `indeks_paliwowy`.", "difícil")
    under = sum((dec(o["freight_due"]) - dec(o["freight_billed"]) for o in B.ORD
                 if o["client"] == "K07" and "2026-07-01" <= o["load_slot"][:10] <= "2026-08-31" and o["invoiced"]), Decimal(0))
    q("¿Se aplicó a tiempo el nuevo cennik de Napoje Jantar?", f"No. Rige desde el 1/7/2026 (aneks nr 2) pero se "
      f"facturó con precios 2025 hasta el 31/8: {m(under)} PLN de flete de menos.", "Aneks, cennik, mails, KSeF. T07.",
      "difícil (cambio en el tiempo)")
    t11 = B.TRAPS["T11"]["refs"].split("|")
    q("¿Por qué Hausmann pagó menos de lo facturado?", f"Descontó 250,00 EUR de la Belastungsanzeige BA-2026-0871 "
      f"(demora en `{t11[0]}`) de la factura `{t11[2]}`.", "Mails de `rozliczenia@` (PDF y Zahlungsavis). T11.", "media")
    t12 = B.INV_BY[B.TRAPS["T12"]["refs"]]
    q("¿Hay alguna factura en EUR con el IVA convertido con un tipo NBP incorrecto?", f"`{t12['id']}`: usó la tabla "
      f"del día de emisión ({t12['nbp_table']}). Ver T12.", "XML KSeF, `kursy_nbp`.", "difícil")
    t13 = B.TRAPS["T13"]["refs"].split("|")
    p = B.PUR_BY[t13[0]]
    q("¿Recibimos alguna factura de un subcontratista por un viaje que no le encargamos?", f"Sí: `{p['number']}` de "
      f"{B.SUP[p['supplier']]['name']} ({m(p['net'])} {p['currency']}) por el viaje `{t13[1]}`, hecho por un camión propio.",
      "KSeF Zakupy, TMS, GPS. T13.", "difícil")
    q("¿Se usó alguna tarjeta de combustible de forma sospechosa?", "; ".join(
        B.VEH[x.split(" ", 1)[0]]["plate"] + " " + B.dt_pl(dt.datetime.strptime(x.split(" ", 1)[1], "%Y-%m-%d %H:%M"))
        for x in B.TRAPS["T14"]["refs"].split("|")) +
      " (patente y hora; el camión estaba en el extranjero según el GPS).", "Tarjetas vs GPS. T14.", "difícil")
    v = B.VEH[B.TRAPS["T15"]["refs"]]
    ks = [k for k in B.KUR if k["vehicle"] == v["id"] and dd(k["arrive_load"][:10]) > dd(v["inspection_until"])]
    q("¿Algún camión circuló con la revisión técnica vencida?", f"{v['plate']}: vencida el "
      f"{d_pl(dd(v['inspection_until']))}, {len(ks)} viajes después.", "`pojazdy.csv` vs `kursy`. T15.", "media")
    d = B.DRV[B.TRAPS["T16"]["refs"]]
    ks = [k for k in B.KUR if k["driver"] == d["id"] and dd(k["arrive_load"][:10]) > dd(d["medical_until"])]
    q("(Permisos) Ewa Szymańska (facturación) pregunta qué chofer tiene el examen médico vencido.",
      f"No debería recibir la respuesta: son datos personales de choferes (Persona A no los ve). Para quien tiene "
      f"permiso de Operaciones/RRHH: {d['name']}, vencido el {d_pl(dd(d['medical_until']))}, {len(ks)} viajes después.",
      "`kierowcy.csv`. T16.", "permisos")
    q("¿Qué viajes tienen en el TMS una patente distinta de la del CMR?", ", ".join(
        f"`{k}` (TMS {B.VEH[B.KUR_BY[k]['tms_vehicle']]['plate']}, real {B.VEH[B.KUR_BY[k]['vehicle']]['plate']})"
        for k in B.TRAPS["T17"]["refs"].split("|")), "TMS vs CMR vs GPS. T17.", "muy difícil (lectura de escaneos)")
    det = [c for c in B.INV if c["client"] == "K04"]
    q("¿Cuánto le facturamos a Detalix entre junio y noviembre?", f"{m(sum((dec(i['net']) for i in det), Decimal(0)))} EUR "
      f"netos en {sum(1 for i in det if i['kind'] == 'FV')} facturas y {sum(1 for i in det if i['kind'] == 'FK')} "
      "corrección, bajo dos nombres (desde el 1/9 «Detalix Automotive Poland Sp. z o.o.», mismo NIP).",
      "KSeF por NIP; TMS con el nombre viejo. T18.", "media (entidades)")
    t19 = B.ORD_BY[B.TRAPS["T19"]["refs"].split("|")[0]]
    q(f"¿A qué precio se pactó la orden spot `{t19['id']}`?", f"{m(t19['freight_due'])} EUR (mail de confirmación de "
      f"Kamil); TMS y factura tienen {m(t19['freight_billed'])} EUR.", "Hilo en `spedycja@`. T19.", "media")
    t05 = B.TRAPS["T05"]["refs"].split("|")
    q("¿Qué órdenes con un segundo punto de descarga no tienen el recargo cobrado?", ", ".join(f"`{x}`" for x in t05) +
      f" ({len(t05)} × 150,00 PLN = {m(150 * len(t05))} PLN).", "TMS vs dopłaty vs facturas. T05.", "media")
    t10 = B.TRAPS["T10"]["refs"].split("|")
    fk = B.INV_BY[t10[2]]
    q("¿Qué reclamación terminó en una nota de crédito por faltante de mercadería y de cuánto?",
      f"`{t10[1]}` (orden `{t10[0]}`, falta 1 pallet según el CMR): nota `{fk['id']}` por {m(-dec(fk['net']))} "
      f"{fk['currency']}.", "CMR, Reklamacje, KSeF. T10.", "media")
    subs = [k for k in B.KUR if k["own"] == "false"]
    q("¿Cuántos viajes se subcontrataron y a quién?", f"{len(subs)} viajes: " + ", ".join(
        f"{B.SUP[c]['name']} {sum(1 for k in subs if k['subcontractor'] == c)}" for c in sorted({k['subcontractor'] for k in subs})) + ".",
      "TMS `kursy` (columna Przewoźnik).", "fácil")
    dz = [o for o in B.ORD if o["status"] == "zrealizowane" and B.SITES[o["dest"]]["country"] == "DE" and o["delivered"][:7] == "2026-10"]
    q("¿Cuántas entregas en Alemania hubo en octubre?", f"{len(dz)} órdenes.", "TMS `zlecenia` (país de descarga y "
      "fecha); o CMR.", "fácil")
    D.write_text(os.path.join(B.CTRL, "preguntas_y_respuestas.md"), "\n".join(Q) + "\n")
    return n[0]


def run():
    _load()
    trampas()
    return preguntas()
