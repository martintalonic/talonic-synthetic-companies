"""Garbí (10): the three carriers' documents as their portals hand them over: labels (one PDF per carrier and pickup day,
one 100x150 mm label per page), pickup manifests signed by the driver (TransVallès on paper, scanned), and the monthly
invoices with their shipment detail (PDF + CSV/XLSX in each carrier's own format)."""
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal

from reportlab.graphics.barcode import code128
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.platypus import Spacer, Table, TableStyle

from comun import fmt_iban
from .base import (AMZD, B2BD, CINV, CINVL, CLI, D, DIR1, DIR2, NIF, R, RAZON, SHIP, SUP, TEL, dd, eur, fd, money, path)

NAME = {"T01": "TransVallès", "T02": "MesetaPack", "T03": "Xpress Llevant"}
FOLDER = {"T01": "TransVallès Express", "T02": "MesetaPack", "T03": "Xpress Llevant"}
COLOR = {"T01": "#0B6E4F", "T02": "#C0392B", "T03": "#1F4E9C"}
SERVICE = {"T01": "EXPRÉS 24H", "T02": "URGENTE 24/48", "T03": "ECONOMY 48-72H"}
FIRST = ["Laura", "Marc", "Sergio", "Ana", "Pablo", "Marta", "Javier", "Cristina", "David", "Elena", "Rubén", "Lucía", "Álvaro",
         "Nerea", "Iván", "Claudia", "Raúl", "Irene", "Adrián", "Sara", "Jordi", "Núria", "Óscar", "Paula", "Hugo", "Alba"]
LAST = ["García", "Martínez", "López", "Sánchez", "Pérez", "Romero", "Navarro", "Torres", "Ramírez", "Gil", "Serrano", "Molina",
        "Ortiz", "Delgado", "Castro", "Vidal", "Puig", "Ferrer", "Soler", "Marín", "Iglesias", "Moreno", "Cano", "Prieto"]
STREET = ["Calle Mayor", "Avenida de la Libertad", "Calle del Sol", "Calle Valencia", "Paseo Marítimo", "Calle Goya",
          "Carrer de Balmes", "Calle Real", "Avenida de América", "Calle San Francisco", "Carrer de Mallorca", "Calle Alcalá"]


def buyer(order_id):
    """Fictional consignee for an Amazon order (name and street are on the label only)."""
    r = R("buyer", order_id)
    return f"{r.choice(FIRST)} {r.choice(LAST)} {r.choice(LAST)}", f"{r.choice(STREET)}, {r.randint(1, 180)}" + \
        (f", {r.randint(1, 8)}º {r.choice('ABCD')}" if r.random() < 0.6 else "")


def consignee(s):
    if s["channel"] == "Amazon":
        n, a = buyer(s["order"])
        return n, a
    o = B2BD[s["order"]]
    c = CLI[o["customer"]]
    return c["trade_name"], c["address"]


def labels_by_day():
    by = defaultdict(list)
    for s in SHIP:
        by[(s["carrier"], s["pickup_date"])].append(s)
    return by


def label_file(car, day):
    d = dd(day)
    fn = {"T01": f"Etiquetes {d:%Y-%m-%d}.pdf", "T02": f"etiquetas_{d:%Y%m%d}.pdf", "T03": f"XL_labels_{d:%d-%m-%Y}.pdf"}[car]
    return path("Transportistas", FOLDER[car], {"T01": "Etiquetes", "T02": "Etiquetas", "T03": "Etiquetas"}[car], d.strftime("%Y-%m"), fn)


def draw_label(c, s, k, n_day):
    W, H = 100 * mm, 150 * mm
    car = s["carrier"]
    c.setFillColor(colors.HexColor(COLOR[car]))
    c.rect(0, H - 16 * mm, W, 16 * mm, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 15)
    c.drawString(5 * mm, H - 10.5 * mm, D.safe(NAME[car].upper()))
    c.setFont("Helvetica-Bold", 9)
    c.drawRightString(W - 5 * mm, H - 10 * mm, SERVICE[car])
    c.setFillColor(colors.black)
    c.setFont("Helvetica", 7)
    y = H - 22 * mm
    rem = "REMITENT" if car == "T01" else "REMITENTE"
    c.drawString(5 * mm, y, f"{rem}: {D.safe(RAZON)}")
    c.drawString(5 * mm, y - 3.2 * mm, D.safe(f"{DIR1}, {DIR2}"))
    c.drawString(5 * mm, y - 6.4 * mm, f"Tel. {TEL}")
    c.line(5 * mm, y - 8.5 * mm, W - 5 * mm, y - 8.5 * mm)
    name, addr = consignee(s)
    c.setFont("Helvetica", 7)
    c.drawString(5 * mm, y - 12.5 * mm, "DESTINATARI:" if car == "T01" else "DESTINATARIO:")
    c.setFont("Helvetica-Bold", 10)
    c.drawString(5 * mm, y - 17 * mm, D.safe(name)[:40])
    c.setFont("Helvetica", 9)
    c.drawString(5 * mm, y - 21.5 * mm, D.safe(addr)[:46])
    c.drawString(5 * mm, y - 26 * mm, D.safe(f"{s['postcode']} {s['city'].upper()} ({s['province']})")[:46])
    c.setFont("Helvetica-Bold", 30)
    c.drawString(5 * mm, y - 41 * mm, s["postcode"])
    c.setFont("Helvetica-Bold", 14)
    c.drawRightString(W - 5 * mm, y - 41 * mm, f"{1}/{s['bultos']}" if int(s["bultos"]) > 1 else "1/1")
    c.setFont("Helvetica", 8)
    c.drawString(5 * mm, y - 47 * mm, f"Pes / Peso: {D.num(Decimal(s['kg']), 2)} kg   Bultos: {s['bultos']}   Data: {fd(dd(s['pickup_date']))}")
    c.drawString(5 * mm, y - 51 * mm, D.safe(f"Ref. client: {s['order']}"))
    bc = code128.Code128(s["tracking"], barHeight=22 * mm, barWidth=0.38 * mm, humanReadable=False)
    bc.drawOn(c, (W - bc.width) / 2, 18 * mm)
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(W / 2, 13 * mm, s["tracking"])
    c.setFont("Helvetica", 6)
    c.drawString(5 * mm, 6 * mm, f"{k}/{n_day}  ·  {s['shipment']}")
    c.drawRightString(W - 5 * mm, 6 * mm, "Synthetic test data - fictional company")
    c.showPage()


def write_labels(car, day, ships):
    p = label_file(car, day)
    D.ensure_dir(p)
    c = canvas.Canvas(p, pagesize=(100 * mm, 150 * mm), invariant=1)
    c.setAuthor(NAME[car])
    c.setTitle(f"Labels {day}")
    for k, s in enumerate(ships, 1):
        draw_label(c, s, k, len(ships))
    c.save()
    return p


# ------------------------------------------------------------------ manifests
def manifest_story(car, day, ships):
    S = D.styles(8)
    d = dd(day)
    ca = car == "T01"
    title = "MANIFEST DE RECOLLIDA" if ca else "MANIFIESTO DE RECOGIDA"
    mid = ships[0]["manifest"]
    sup = SUP[car]
    story = [D.P(f"<font color='{COLOR[car]}'>{sup['name']}</font>", "h1", S, markup=True),
             D.P(f"{title} · {mid}", "h2", S),
             D.kv_table([("Client" if ca else "Cliente", f"{RAZON} (NIF {NIF})"),
                         ("Adreça de recollida" if ca else "Dirección de recogida", f"{DIR1}, {DIR2}"),
                         ("Data" if ca else "Fecha", fd(d)), ("Servei" if ca else "Servicio", SERVICE[car])],
                        [40 * mm, 130 * mm], font_size=8.5, S=S), Spacer(1, 4 * mm)]
    rows = [["#", "Expedició" if ca else "Envío", "Referència" if ca else "Referencia", "CP", "Població" if ca else "Población",
             "Bultos", "Kg"]]
    for k, s in enumerate(ships, 1):
        rows.append([k, s["tracking"], s["order"], s["postcode"], s["city"], s["bultos"], D.num(Decimal(s["kg"]), 1)])
    tb = sum(int(s["bultos"]) for s in ships)
    tk = sum(Decimal(s["kg"]) for s in ships)
    rows.append(["", f"{len(ships)} expedicions" if ca else f"{len(ships)} envíos", "", "", "Total", tb, D.num(tk, 1)])
    story.append(D.table(rows, [9 * mm, 36 * mm, 38 * mm, 14 * mm, 42 * mm, 14 * mm, 17 * mm], right=(0, 5, 6), font_size=7.3,
                         S=S, bold_rows=(-1,)))
    r = R("man", car, day)
    plate = f"{r.randint(1000, 9999)} {''.join(r.choice('BCDFGHJKLMNPRSTVWXYZ') for _ in range(3))}"
    driver = f"{r.choice(FIRST)} {r.choice(LAST)}"
    sig = Table([[D.P(("Signatura conductor" if ca else "Firma conductor") + f": {driver} · {'Matrícula' if ca else 'Matrícula'} {plate}", "s", S),
                  D.P("Signatura i segell client" if ca else "Firma y sello cliente", "s", S)],
                 [D.Signature(f"drv-{car}-{day}"), D.Stamp(["ALMACENES GARBÍ", "Expedicions · Sabadell"], seed=f"st-{day}", color="#1F3F8F")]],
                colWidths=[85 * mm, 85 * mm])
    hh = r.randint(16, 18)
    story += [Spacer(1, 6 * mm), D.P(("Hora de recollida" if ca else "Hora de recogida") + f": {hh}:{r.randint(0, 59):02d}", "n", S),
              Spacer(1, 2 * mm), sig]
    return story


def manifest_file(car, day, mid):
    d = dd(day)
    fn = {"T01": f"{mid}.pdf", "T02": f"Manifiesto_{mid}.pdf", "T03": f"{mid}.pdf"}[car]
    return path("Transportistas", FOLDER[car], {"T01": "Manifestos", "T02": "Manifiestos", "T03": "Manifiestos"}[car], d.strftime("%Y-%m"), fn)


def write_manifest(car, day, ships):
    ships = [s for s in ships if s["picked_up"] == "true"]
    if not ships:
        return None
    p = manifest_file(car, day, ships[0]["manifest"])
    story = manifest_story(car, day, ships)
    if car == "T01":
        D.scan_story(p, story, seed=f"man-{day}", when=dt.datetime.combine(dd(day) + dt.timedelta(days=1), dt.time(8, 50)),
                     title="", margins=(16, 16, 14, 16))
    else:
        D.build_pdf(p, story, title=f"Manifest {ships[0]['manifest']}", author=NAME[car], creator=NAME[car] + " Portal",
                    margins=(16, 16, 14, 16), page_numbers="Pág. {p}/{n}")
    return p


# ------------------------------------------------------------------ monthly invoices
def invoice_story(inv):
    car = inv["carrier"]
    ca = car == "T01"
    sup = SUP[car]
    S = D.styles(8)
    lines = CINVL[inv["number"]]
    d = dd(inv["date"])
    story = [D.P(f"<font color='{COLOR[car]}'>{sup['name']}</font>", "h1", S, markup=True),
             D.P(f"{sup['address']} · {sup['postcode']} {sup['city']} · NIF {sup['nif']} · {sup['email']}", "s", S), Spacer(1, 5 * mm)]
    meta = [("Factura núm." if ca else "Factura nº", inv["number"]), ("Data" if ca else "Fecha", fd(d)),
            ("Període" if ca else "Periodo", f"{inv['month'][5:]}/{inv['month'][:4]}"),
            ("Codi client" if ca else "Código cliente", {"T01": "0004417", "T02": "ES-0812290", "T03": "C-22187"}[car])]
    cli = [D.P(f"<b>{RAZON}</b>", "n", S, markup=True), D.P(f"NIF {NIF}", "n", S), D.P(DIR1, "n", S), D.P(DIR2, "n", S)]
    top = Table([[D.kv_table(meta, [30 * mm, 50 * mm], font_size=8.5, S=S), cli]], colWidths=[86 * mm, 88 * mm])
    top.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (1, 0), (1, 0), 0.5, colors.grey)]))
    story += [top, Spacer(1, 5 * mm)]
    base, fuel = money(inv["base"]), money(inv["fuel"])
    fuel_pct = {"T01": "4", "T02": "6", "T03": "5"}[car]
    summ = [["Concepte" if ca else "Concepto", "Unitats" if ca else "Unidades", "Import" if ca else "Importe"],
            ["Expedicions del període segons detall" if ca else "Envíos del periodo según detalle", len(lines), eur(base)],
            [f"Recàrrec combustible {fuel_pct}%" if ca else f"Recargo combustible {fuel_pct}%", "", eur(fuel)],
            ["Base imposable" if ca else "Base imponible", "", eur(money(inv["subtotal"]))],
            ["IVA 21%", "", eur(money(inv["vat"]))], ["TOTAL", "", eur(money(inv["total"]))]]
    story.append(D.table(summ, [110 * mm, 25 * mm, 39 * mm], right=(1, 2), font_size=8.5, S=S, bold_rows=(-1,)))
    due = dd(inv["due"])
    pay = (f"Forma de pagament: transferència a 30 dies a {fmt_iban(sup['iban'])} · Venciment {fd(due)}" if ca else
           f"Forma de pago: domiciliación bancaria SEPA (mandato GARBI-{car}) · Cargo el {fd(due)}")
    story += [Spacer(1, 3 * mm), D.P(pay, "s", S), Spacer(1, 6 * mm),
              D.P("DETALL D'EXPEDICIONS" if ca else "DETALLE DE ENVÍOS", "h3", S)]
    rows = [["Data" if ca else "Fecha", "Expedició" if ca else "Envío", "Ref. client" if ca else "Ref. cliente", "CP",
             "Població" if ca else "Población", "Bultos", "Kg", "Ports" if ca else "Portes", "Comb."]]
    for l in lines:
        rows.append([fd(dd(l["date"])), l["tracking"], l["ref_client"], l["postcode"], l["city"], l["bultos"],
                     D.num(Decimal(l["kg"]), 2), D.num(money(l["base"])), D.num(money(l["fuel"]))])
    story.append(D.table(rows, [17 * mm, 30 * mm, 33 * mm, 11 * mm, 30 * mm, 11 * mm, 13 * mm, 15 * mm, 12 * mm],
                         right=(5, 6, 7, 8), font_size=6.6, S=S, zebra=True))
    return story


def invoice_files(inv):
    car = inv["carrier"]
    num = inv["number"].replace("/", "-")
    base = path("Transportistas", FOLDER[car], {"T01": "Factures", "T02": "Facturas", "T03": "Facturas"}[car])
    pdf = os.path.join(base, {"T01": f"Factura {num}.pdf", "T02": f"{num}.pdf", "T03": f"Factura_{num}.pdf"}[car])
    return pdf, base


def write_invoice(inv):
    pdf, base = invoice_files(inv)
    car = inv["carrier"]
    D.build_pdf(pdf, invoice_story(inv), title=f"Factura {inv['number']}", author=SUP[car]["name"], creator=NAME[car],
                margins=(16, 16, 14, 18), page_numbers=("Pàgina {p} de {n}" if car == "T01" else "Página {p} de {n}"))
    lines = CINVL[inv["number"]]
    num = inv["number"].replace("/", "-")
    if car == "T01":
        rows = [["Data", "Expedició", "Referència client", "CP", "Població", "Bultos", "Kg", "Ports", "Combustible", "Total"]]
        for l in lines:
            rows.append([dd(l["date"]), l["tracking"], l["ref_client"], l["postcode"], l["city"], int(l["bultos"]), Decimal(l["kg"]),
                         money(l["base"]), money(l["fuel"]), money(l["base"]) + money(l["fuel"])])
        D.xlsx(os.path.join(base, f"Detall expedicions {num}.xlsx"), [{"name": "Detall", "rows": rows, "autofilter": True}],
               creator="TransVallès", when=dt.datetime.combine(dd(inv["date"]), dt.time(12, 0)))
    else:
        if car == "T02":
            rows = [["FECHA", "N_ENVIO", "REFERENCIA", "CP_DESTINO", "POBLACION", "BULTOS", "PESO_KG", "IMPORTE", "REC_COMB"]]
            for l in lines:
                rows.append([dd(l["date"]).strftime("%d/%m/%Y"), l["tracking"], l["ref_client"], l["postcode"], l["city"].upper(),
                             l["bultos"], D.num(Decimal(l["kg"]), 2), D.num(money(l["base"])), D.num(money(l["fuel"]))])
            D.write_text(os.path.join(base, f"detalle_envios_{num}.csv"), D.csv_text(rows, sep=";"), encoding="cp1252")
        else:
            rows = [["date", "tracking", "customer_ref", "zip", "city", "parcels", "weight", "price", "fuel_surcharge"]]
            for l in lines:
                rows.append([l["date"], l["tracking"], l["ref_client"], l["postcode"], l["city"], l["bultos"], l["kg"],
                             f"{money(l['base']):.2f}", f"{money(l['fuel']):.2f}"])
            D.write_text(os.path.join(base, f"{num}_detail.csv"), D.csv_text(rows, sep=","))
    return 2


def run(sample=False):
    n = 0
    by = labels_by_day()
    done = set()
    for (car, day), ships in sorted(by.items()):
        if sample and car in done:
            continue
        write_labels(car, day, ships)
        n += 1
        if write_manifest(car, day, ships):
            n += 1
        done.add(car)
    seen = set()
    for inv in CINV:
        if sample and (inv["carrier"] in seen):
            continue
        seen.add(inv["carrier"])
        n += write_invoice(inv)
    return n
