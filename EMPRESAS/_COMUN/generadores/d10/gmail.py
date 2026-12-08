"""Garbí (10): the four exported Gmail mailboxes (pedidos@, administracion@, compras@, atencioncliente@).

What is in them: PrestaShop's new-order notifications; the chains' purchase orders; Holded's invoice emails to shops;
supplier purchase orders, invoices and price lists (Catalan suppliers write in Catalan); service and carrier invoices;
the bank's notices; customer-service threads on returns and deliveries; the facts that live only in email (H01–H08);
and about 10% noise per mailbox. correos.csv in the truth lists every message."""
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal

from reportlab.lib.units import mm
from reportlab.platypus import Spacer

from .base import (AMZD, B2B, B2BD, B2BL, CINV, CLI, COBROS, CTRL, D, DOMAIN, EMP, EVENTS, INV, INVD, NIF, Out, PEOPLE, PO, POL,
                   PROD, R, RAZON, SERV, SINV, SUP, TARIFAS, V, dd, dtm, eur, fd, lst, money, path)
from .correo import EXPORT, Export, Party, Thread, at, staff
from . import verifactu, recibidas, transportistas

PED, ADM, COM, ATC = EXPORT
BOX = {"pedidos": PED, "admin": ADM, "compras": COM, "atc": ATC}
CARLA = staff("ga11", PED)
ORIOL = staff("ga12", PED)
NURIA = staff("ga03", ADM)
DAVID = staff("ga14", ADM)
XAVIER = staff("ga08", COM, "ca")
ANNA = staff("ga07", ATC)
IVET = staff("ga13", ATC)
MONTSE = staff("ga02")
MARC = staff("ga06", lang="ca")
SERGI = staff("ga10")
LAURA = staff("ga05")
PAU = staff("ga04")
SHOPBOT = Party("Garbí B2B", f"noreply@{DOMAIN}", "es", None)
HOLDED = Party(RAZON, ADM, "es", None)
BANKP = Party("Banc Mediterrani d'Empreses - Comercios", "comercios@bancmediterrani.es", "es", None, "outlook")
BANKN = Party("Banc Mediterrani d'Empreses", "avisos@bancmediterrani.es", "es", None)


def att_file(p, builder):
    """Bytes of a file already written to DATOS, or built in memory (sample runs)."""
    if os.path.exists(p):
        with open(p, "rb") as f:
            return f.read()
    return builder()


def shop_party(c):
    owner = c["owner"] or "Compras"
    first = owner.split()[0]
    sig = f"{first}\n{c['trade_name']}\n{c['city']}\nTel. {c['phone']}"
    return Party(owner if c["type"] == "autonomo" else f"{c['trade_name']}", c["email"], c["lang"], sig, R("st", c["code"]).choice(["gmail", "gmail", "outlook"]))


def sup_party(s):
    sig = f"{s['contact']}\n{s['name']}\n{s['address']} · {s['postcode']} {s['city']}\n{s['email']}"
    return Party(s["contact"], s["email"], s["lang"], sig, R("sst", s["code"]).choice(["gmail", "outlook", "outlook"]))


# ------------------------------------------------------------------ 1. PrestaShop notifications
def ps_notification(o):
    c = CLI[o["customer"]]
    t = dtm(o["date_add"]).replace(tzinfo=None)
    w = at(t.date(), t.strftime("%H:%M"), o["reference"])
    lines = "\n".join(f"  {l['qty']:>4} x {PROD[l['ref']]['name_es']} ({l['ref']})  {eur(money(l['unit_price']) * int(l['qty']) * (1 - Decimal(l['discount'])))}"
                      for l in B2BL[o["id_order"]])
    body = (f"Nuevo pedido en la tienda Garbí B2B\n\nCliente: {c['trade_name']} ({c['email']})\nPedido: {o['reference']} (id {o['id_order']})\n"
            f"Fecha: {fd(t.date())} {t:%H:%M}\nForma de pago: {o['payment']}\n\nProductos:\n{lines}\n\n"
            f"Total productos (sin IVA): {eur(money(o['net_products']))}\nPortes: {eur(money(o['shipping']))}\n\n"
            f"Dirección de entrega:\n{c['trade_name']}\n{c['address']}\n{c['postcode']} {c['city']} ({c['province']})\n\n"
            "Puede ver el pedido en el back office de la tienda.")
    th = Thread(f"PS-{o['reference']}", "notificacion_pedido", o["reference"])
    th.add(w, SHOPBOT, [Party("Pedidos Garbí", PED)], f"[Garbí B2B] Nuevo pedido: #{o['reference']} - {c['trade_name']}", body,
           sig=False, auto=True)
    return th


# ------------------------------------------------------------------ 2. chains' purchase orders
def chain_po_pdf(o):
    c = CLI[o["customer"]]
    S = D.styles(8.5)
    rows = [["Línea", "Ref. proveedor", "EAN", "Descripción", "Cantidad", "Precio"]]
    for k, l in enumerate(B2BL[o["id_order"]], 1):
        p = PROD[l["ref"]]
        rows.append([k * 10, p["ref"], p["ean13"], p["name_es"], l["qty"], D.num(money(p["price_b2b"]) * Decimal("0.95"))])
    story = [D.P(c["legal_name"], "h1", S), D.P(f"{c['address']} · {c['postcode']} {c['city']} · NIF {c['nif']}", "s", S),
             Spacer(1, 6 * mm), D.P(f"PEDIDO DE COMPRA {o['customer_po']}", "h2", S),
             D.kv_table([("Proveedor", f"{RAZON} (NIF {NIF})"), ("Fecha", fd(dd(o['date_add']))),
                         ("Entrega", "Almacén central, de 8 a 14 h"), ("Condiciones", "Dto. 5% s/ tarifa · pago 60 días")],
                        [30 * mm, 130 * mm], font_size=8.5, S=S), Spacer(1, 4 * mm),
             D.table(rows, [14 * mm, 28 * mm, 28 * mm, 70 * mm, 16 * mm, 18 * mm], right=(0, 4, 5), font_size=7.8, S=S),
             Spacer(1, 6 * mm), D.P("Indiquen nuestro número de pedido en albarán y factura.", "s", S)]
    return D.pdf_bytes(story, title=o["customer_po"], author=c["legal_name"], creator="Microsoft Word")


CHAIN_BUYER = {"K01": ("Montse Puigdollers", "ca"), "K02": ("Vicente Ferrandis", "es"), "K03": ("Begoña Lacasa", "es")}


def chain_po_thread(o):
    c = CLI[o["customer"]]
    name, lang = CHAIN_BUYER[c["code"]]
    buyer = Party(name, c["email"], lang, f"{name}\nDepartament de compres · {c['trade_name']}" if lang == "ca" else
                  f"{name}\nDepartamento de compras · {c['trade_name']}", "outlook")
    t = dtm(o["date_add"])
    w0 = at(t.date(), f"{max(7, t.hour - 1):02d}:{R('cp', o['id_order']).randint(0, 59):02d}", o["id_order"], "po")
    if w0 >= at(t.date(), t.strftime("%H:%M"), o["reference"]):
        w0 = at(t.date(), "07:05", o["id_order"])
    th = Thread(f"PO-{o['customer_po']}", "pedido_cadena", o["reference"])
    body = ("Bon dia,\n\nUs adjuntem la comanda " + o["customer_po"] + ". Si hi ha alguna referència sense estoc, aviseu-nos abans "
            "d'enviar.\n\nGràcies," if lang == "ca" else
            "Buenos días,\n\nAdjuntamos pedido " + o["customer_po"] + ". Rogamos confirmación y fecha de entrega.\n\nUn saludo,")
    th.add(w0, buyer, [Party("Pedidos Garbí", PED)], f"Pedido {o['customer_po']}" if lang == "es" else f"Comanda {o['customer_po']}",
           body, att=[(f"{o['customer_po']}.pdf", chain_po_pdf(o))])
    w1 = at(t.date(), t.strftime("%H:%M"), o["reference"]) + dt.timedelta(minutes=R("cr", o["id_order"]).randint(4, 40))
    sender = CARLA if R("who", o["id_order"]).random() < 0.7 else ORIOL
    r = ("Hola " + name.split()[0] + ",\n\nComanda registrada amb la referència " + o["reference"] + ". Sortida prevista en 24-48 h.\n\nSalutacions,"
         if lang == "ca" else "Hola " + name.split()[0] + ",\n\nPedido registrado con la referencia " + o["reference"] +
         ". Salida prevista en 24-48 h.\n\nSaludos,")
    th.add(w1, sender, [buyer], th.msgs[0]["subject"], r, cc=[Party("Pedidos Garbí", PED)] if sender.email != PED else [])
    return th


# ------------------------------------------------------------------ 3. Holded invoice emails
def invoice_email(inv):
    c = CLI[inv["customer"]]
    d = dd(inv["date"])
    vf_time = inv["vf_generated"][11:16]
    w = at(d, vf_time, inv["number"]) + dt.timedelta(minutes=R("ie", inv["number"]).randint(1, 9))
    p = verifactu.invoice_file(inv)
    pdf = att_file(p, lambda: D.pdf_bytes(verifactu.invoice_story(inv), on_page=verifactu._header, margins=(18, 18, 34, 20)))
    kind = "Factura rectificativa" if inv["type"] == "R1" else "Factura"
    body = (f"Estimado cliente,\n\nLe adjuntamos la {kind.lower()} {inv['number']} por importe de {eur(money(inv['total']))}.\n\n"
            f"{'Referencia de su pedido: ' + inv['order_ref'] + chr(10) + chr(10) if inv['order_ref'] else ''}"
            "Puede consultar la validez de la factura en la sede electrónica de la AEAT mediante el código QR que figura en el documento.\n\n"
            "Atentamente,\nAdministración · Almacenes Garbí Distribución S.L.\nadministracion@almacenesgarbi.com · +34 937 26 41 80")
    th = Thread(f"INV-{inv['number']}", "factura_emitida", inv["number"])
    th.add(w, HOLDED, [Party(c["holded_name"], c["email"])], f"{kind} {inv['number']} - {RAZON}", body, sig=False, auto=True,
           att=[(f"{inv['number']}.pdf", pdf)])
    return th


# ------------------------------------------------------------------ 4. purchase orders and supplier invoices
def po_pdf(po):
    s = SUP[po["supplier"]]
    S = D.styles(8.5)
    rows = [["SKU", "Ref. proveedor", "Producto", "Unidades", "Precio", "Subtotal"]]
    for l in POL[po["po"]]:
        rows.append([l["ref"], l["supplier_ref"], PROD[l["ref"]]["name_es"], l["qty"], D.num(money(l["unit_price"])), D.num(money(l["net"]))])
    net = money(po["net"])
    rows.append(["", "", "", "", "Subtotal", D.num(net)])
    story = [D.P("<font color='#1F6F78'>garbí</font>", "h1", S, markup=True), D.P(f"{RAZON} · NIF {NIF}", "s", S), Spacer(1, 5 * mm),
             D.P(f"PEDIDO DE COMPRA {po['po']}", "h2", S),
             D.kv_table([("Proveedor", f"{s['name']} (NIF {s['nif']})"), ("Fecha", fd(dd(po['date']))),
                         ("Entrega prevista", fd(dd(po["expected"]))), ("Lugar de entrega", "Carrer del Teler 18, 08202 Sabadell · muelle 2"),
                         ("Condiciones", f"Precios según tarifa vigente · pago {s['terms_days']} días")], [34 * mm, 130 * mm], font_size=8.5, S=S),
             Spacer(1, 4 * mm), D.table(rows, [26 * mm, 24 * mm, 70 * mm, 16 * mm, 18 * mm, 22 * mm], right=(3, 4, 5), font_size=7.8, S=S,
                                         bold_rows=(-1,)),
             Spacer(1, 4 * mm), D.P("Indiquen el número de pedido en el albarán y en la factura. IVA no incluido.", "s", S)]
    return D.pdf_bytes(story, title=po["po"], author=RAZON, creator="Holded")


def po_thread(po):
    s = SUP[po["supplier"]]
    sp = sup_party(s)
    d = dd(po["date"])
    w = at(d, f"{R('poh', po['po']).randint(9, 13)}:{R('pom', po['po']).randint(0, 59):02d}", po["po"])
    ca = s["lang"] == "ca"
    body = (f"Hola {s['contact'].split()[0]},\n\nUs envio la comanda {po['po']}. Entrega a partir del {fd(dd(po['expected']))}, moll 2.\n\nGràcies!"
            if ca else f"Hola {s['contact'].split()[0]},\n\nOs envío el pedido {po['po']}. Entrega a partir del {fd(dd(po['expected']))}.\n\nGracias,")
    th = Thread(f"POC-{po['po']}", "pedido_compra", po["po"])
    th.add(w, XAVIER if ca else staff("ga08", COM, "es"), [sp], f"Comanda {po['po']}" if ca else f"Pedido {po['po']}", body,
           att=[(f"{po['po']}.pdf", po_pdf(po))])
    if R("poconf", po["po"]).random() < 0.55:
        w2 = w + dt.timedelta(hours=R("pc2", po["po"]).randint(1, 26))
        th.add(w2, sp, [XAVIER], th.msgs[0]["subject"], ("Bon dia Xavier,\n\nRebuda. La servirem segons data indicada.\n\nSalutacions,"
                                                        if ca else "Buenos días Xavier,\n\nRecibido, lo preparamos para la fecha indicada.\n\nSaludos,"))
    return th


def sinv_thread(inv, k):
    s = SUP[inv["supplier"]]
    sp = sup_party(s)
    d = dd(inv["date"])
    w = at(d, f"{R('sih', inv['number']).randint(8, 18)}:{R('sim', inv['number']).randint(0, 59):02d}", inv["number"])
    p = recibidas.out_path(inv["supplier"], inv["number"], d, k)
    pdf = att_file(p, lambda: D.pdf_bytes(recibidas.goods_invoice(inv)))
    ca = s["lang"] == "ca"
    body = (f"Bon dia,\n\nUs adjuntem la factura {inv['number']} corresponent a la comanda {inv['po']}.\n\nAtentament,"
            if ca else f"Buenos días,\n\nAdjuntamos factura {inv['number']} correspondiente a su pedido {inv['po']}.\n\nUn saludo,")
    th = Thread(f"SINV-{inv['supplier']}-{inv['number']}", "factura_recibida", inv["number"])
    cc = [Party("Administració Garbí", ADM)] if R("sicc", inv["supplier"]).random() < 0.5 else []
    th.add(w, sp, [Party("Compres Garbí", COM)], f"Factura {inv['number']}", body, cc=cc, att=[(os.path.basename(p), pdf)])
    if not cc:
        w2 = w + dt.timedelta(hours=R("fw", inv["number"]).randint(1, 30))
        th.add(w2, XAVIER, [NURIA], f"Fwd: Factura {inv['number']}", "Núria, per comptabilitzar.\n\nXavier", quote=True,
               att=[(os.path.basename(p), pdf)])
    if inv["booked_twice"] == "true":
        w3 = w + dt.timedelta(days=18, hours=2)
        th.add(w3, sp, [Party("Compres Garbí", COM)], f"RECORDATORI: Factura {inv['number']}",
               "Bon dia,\n\nUs tornem a enviar la factura de referència per si no l'havíeu rebut.\n\nAtentament,",
               cc=[Party("Administració Garbí", ADM)], att=[(os.path.basename(p)[:-4] + " - RECORDATORI.pdf", pdf)])
    return th


def tariff_xlsx(sup, which):
    rows = [["Ref.", "Descripció" if SUP[sup]["lang"] == "ca" else "Descripción", "EAN", "Preu net" if SUP[sup]["lang"] == "ca" else "Precio neto",
             "Unitats/caixa" if SUP[sup]["lang"] == "ca" else "Uds/caja"]]
    for t in TARIFAS:
        if t["supplier"] == sup and t["tariff"] == which:
            p = PROD[t["ref"]]
            rows.append([t["supplier_ref"], p["name_ca"] if SUP[sup]["lang"] == "ca" else p["name_es"], p["ean13"], money(t["price"]), int(p["pack"])])
    return D.xlsx_bytes([{"name": f"Tarifa {which}", "rows": rows}], creator=SUP[sup]["name"],
                        when=dt.datetime(2026, 1, 8) if which == "2026" else dt.datetime(2026, 6, 10))


def tariff_threads():
    out = []
    for code, s in SUP.items():
        if s["kind"] != "mercaderia":
            continue
        sp = sup_party(s)
        ca = s["lang"] == "ca"
        w = at(dt.date(2026, 1, 8 + int(code[1:]) % 10), "10:15", code)
        th = Thread(f"TAR-{code}-2026", "tarifa", code)
        th.add(w, sp, [Party("Compres Garbí", COM)], "Tarifa 2026" if not ca else "Tarifa de preus 2026",
               ("Bon dia,\n\nUs fem arribar la tarifa de preus vigent a partir de l'1 de gener de 2026.\n\nCordialment,"
                if ca else "Buenos días,\n\nLes remitimos la tarifa de precios vigente desde el 1 de enero de 2026.\n\nAtentamente,"),
               att=[(f"Tarifa 2026 {s['name'].split(',')[0]}.xlsx", tariff_xlsx(code, "2026"))])
        out.append(th)
    # H01: Ceràmica Bisbal, new list from 1/9 (Catalan)
    s = SUP["P02"]
    th = Thread("TAR-P02-2026B", "tarifa", "P02", "H01")
    th.add(at("2026-06-11", "09:42", "h01"), sup_party(s), [Party("Compres Garbí", COM)], "Nova tarifa a partir de l'1 de setembre",
           "Benvolgut Xavier,\n\nEt fem saber que, per l'augment del cost de l'argila i de l'energia dels forns, a partir de l'1 de setembre "
           "de 2026 aplicarem la nova tarifa que t'adjunto (un 6% de mitjana). Les comandes fetes abans d'aquesta data es serviran amb els "
           "preus actuals.\n\nQuedem a la teva disposició per a qualsevol dubte.\n\nUna salutació cordial,",
           att=[("Tarifa 2026-B Ceramica Bisbal.xlsx", tariff_xlsx("P02", "2026-B"))])
    th.add(at("2026-06-11", "12:20", "h01b"), XAVIER, [sup_party(s)], "Nova tarifa a partir de l'1 de setembre",
           "Hola Enric,\n\nRebuda, gràcies per avisar amb temps. Intentarem avançar alguna comanda d'estiu.\n\nXavier")
    out.append(th)
    s = SUP["P06"]
    th = Thread("TAR-P06-2026B", "tarifa", "P06", "H05")
    th.add(at("2026-09-03", "16:05", "h05"), sup_party(s), [Party("Compras Garbí", COM)], "Actualización de tarifa - octubre 2026",
           "Estimados clientes:\n\nLes informamos de que a partir del 1 de octubre de 2026 entrará en vigor la tarifa 2026-B, con un incremento "
           "medio del 4,5% motivado por el coste del aluminio. Los pedidos confirmados antes de esa fecha mantendrán las condiciones actuales.\n\n"
           "Adjuntamos la nueva tarifa.\n\nAtentamente,",
           att=[("TARIFA 2026-B MENAJE IBERICA.xlsx", tariff_xlsx("P06", "2026-B"))])
    out.append(th)
    return out


# ------------------------------------------------------------------ 5. services and carrier invoices
def serv_thread(sv, k):
    s = SUP[sv["supplier"]]
    d = dd(sv["date"])
    p = recibidas.out_path(sv["supplier"], sv["number"], d, k)
    pdf = att_file(p, lambda: D.pdf_bytes(recibidas.service_invoice(sv)))
    ca = s["lang"] == "ca"
    sp = Party(s["name"].split(",")[0], s["email"], s["lang"], None, "outlook")
    body = (f"Benvolguts,\n\nAdjuntem la factura {sv['number']}.\n\nSalutacions," if ca else f"Estimado cliente,\n\nAdjuntamos su factura {sv['number']}.\n\nSaludos,")
    th = Thread(f"SERV-{sv['number']}", "factura_servicio", sv["number"])
    th.add(at(d, "08:30", sv["number"]) + dt.timedelta(minutes=R("sv", sv["number"]).randint(0, 300)), sp, [Party("Administració", ADM)],
           f"Factura {sv['number']}" if not ca else f"Factura {sv['number']} - {s['name'].split(',')[0]}", body, att=[(os.path.basename(p), pdf)])
    return th


def carrier_thread(inv):
    car = inv["carrier"]
    s = SUP[car]
    pdf_p, base = transportistas.invoice_files(inv)
    pdf = att_file(pdf_p, lambda: D.pdf_bytes(transportistas.invoice_story(inv)))
    d = dd(inv["date"])
    atts = [(os.path.basename(pdf_p), pdf)]
    num = inv["number"].replace("/", "-")
    det = os.path.join(base, f"Detall expedicions {num}.xlsx" if car == "T01" else (f"detalle_envios_{num}.csv" if car == "T02" else f"{num}_detail.csv"))
    if os.path.exists(det):
        atts.append((os.path.basename(det), open(det, "rb").read()))
    if car == "T01":
        body = f"Bon dia,\n\nUs adjuntem la factura {inv['number']} del mes i el detall d'expedicions.\n\nSalutacions,\nNúria Gasull\nFacturació · TransVallès Express"
        frm = Party("Núria Gasull", s["email"], "ca", None, "outlook")
    elif car == "T02":
        body = (f"Estimado cliente:\n\nYa tiene disponible su factura {inv['number']} correspondiente al periodo {inv['month']}. "
                f"Importe total: {eur(money(inv['total']))}. Se cargará en su cuenta el {fd(dd(inv['due']))}.\n\nMesetaPack Envíos Urgentes")
        frm = Party("MesetaPack Facturación", s["email"], "es", None)
    else:
        body = f"Hola,\n\nOs adjunto la factura {inv['number']} y el detalle de envíos del mes.\n\nUn saludo,\nSandra Pastor\nXpress Llevant Paqueteria"
        frm = Party("Sandra Pastor", s["email"], "es", None)
    th = Thread(f"CINV-{inv['number']}", "factura_transportista", inv["number"])
    th.add(at(d, "10:10", inv["number"]), frm, [Party("Administración Garbí", ADM)], f"Factura {inv['number']}", body, att=atts, sig=False,
           cc=[Party("Marc Roca", PEOPLE["ga06"]["email"])])
    return th


# ------------------------------------------------------------------ 6. collections and bank
def reminder_threads():
    out = []
    from .base import COBROS as CB
    paid = set()
    for c in CB:
        paid.update(lst(c["documents"]))
    for code in ("C029", "C039", "C040"):
        c = CLI[code]
        invs = [i for i in INV if i["customer"] == code and i["type"] == "F1" and i["number"] not in paid]
        if not invs:
            continue
        th = Thread(f"REM-{code}", "recordatorio", code)
        sp = shop_party(c)
        lst_ = "\n".join(f"- {i['number']} de {fd(dd(i['date']))}: {eur(money(i['total']))}" for i in invs[:4])
        first = dd(invs[0]["date"]) + dt.timedelta(days=40)
        th.add(at(first, "10:25", code), NURIA, [sp], "Facturas pendientes de pago - Almacenes Garbí",
               f"Buenos días,\n\nSegún nuestros registros, tienen pendientes de pago las siguientes facturas vencidas:\n\n{lst_}\n\n"
               "Les agradeceríamos que nos indicaran la fecha prevista de pago.\n\nGracias y un saludo,")
        r = R("rem", code)
        if code != "C040":
            th.add(at(first + dt.timedelta(days=r.randint(2, 6)), "19:40", code, "r"), sp, [NURIA],
                   "Facturas pendientes de pago - Almacenes Garbí",
                   ("Hola, estos meses estamos muy justos, en cuanto entre lo de Navidad os vamos haciendo transferencias. Perdonad."
                    if c["lang"] == "es" else "Hola, aquests mesos anem molt justos. Quan entri la campanya de Nadal us anirem pagant. Disculpeu."))
        th.add(at(dt.date(2026, 11, 16), "09:12", code, "r2"), NURIA, [sp], "Facturas pendientes de pago - Almacenes Garbí",
               "Buenos días,\n\nVolvemos a recordarles las facturas pendientes. Hasta que no se regularice la situación tendremos que "
               "servir los pedidos con pago anticipado.\n\nUn saludo,", cc=[Party("Carla Riera", PEOPLE["ga11"]["email"])])
        out.append(th)
    # chains' payment advices
    for cb in COBROS:
        if cb["customer"] in ("K01", "K02", "K03") and cb["kind"] == "factura":
            c = CLI[cb["customer"]]
            name, lang = CHAIN_BUYER[cb["customer"]]
            docs = lst(cb["documents"])
            th = Thread(f"PAY-{cb['id']}", "aviso_pago", cb["id"])
            body = (f"Benvolguts,\n\nAvui hem ordenat la transferència de {eur(money(cb['amount']))} corresponent a:\n" if lang == "ca" else
                    f"Estimados proveedores,\n\nLes informamos de que hoy hemos ordenado una transferencia por {eur(money(cb['amount']))} correspondiente a:\n")
            body += "\n".join(f"  {x}" for x in docs) + ("\n\nSalutacions,\nAdministració " if lang == "ca" else "\n\nAtentamente,\nAdministración ") + c["trade_name"]
            th.add(at(dd(cb["date"]), "11:30", cb["id"]), Party(f"Administración {c['trade_name']}", "pagos@" + c["email"].split("@")[1], lang, None, "outlook"),
                   [Party("Administración Garbí", ADM)], f"Aviso de pago {fd(dd(cb['date']))}", body, sig=False)
            out.append(th)
    return out


def tpv_letter_pdf():
    S = D.styles(9)
    story = [D.P(EMP["bank"], "h1", S), D.P("Comunicación de modificación de condiciones", "h2", S), Spacer(1, 4 * mm),
             D.P(f"{RAZON}\n{EMP['address']}\n{EMP['postcode']} {EMP['city']}", "n", S), Spacer(1, 4 * mm),
             D.P("Sabadell, 2 de julio de 2026", "n", S), Spacer(1, 3 * mm),
             D.P(f"Referencia: contrato de TPV virtual nº TPV-{EMP['tpv_merchant_code']}", "b", S),
             D.P("Muy señores nuestros:", "j", S),
             D.P("Les comunicamos que, con efectos 1 de septiembre de 2026, la tasa de descuento aplicable a las operaciones de su terminal "
                 "virtual pasará a ser del 0,60% sobre el importe de cada operación, manteniéndose el mínimo de 0,05 euros por operación y la "
                 "cuota mensual de mantenimiento.", "j", S),
             D.P("Si no estuvieran conformes con la nueva tasa, pueden ponerse en contacto con su oficina. Les agradecemos la confianza "
                 "depositada en nuestra entidad.", "j", S), Spacer(1, 6 * mm), D.P("Banca de Empresas · Oficina 0231 Sabadell - Rambla", "n", S)]
    return D.pdf_bytes(story, title="Modificación condiciones TPV", author=EMP["bank"], creator="BME")


def bank_threads():
    out = []
    th = Thread("BANK-H02", "banco", "TPV", "H02")
    th.add(at("2026-07-02", "08:05", "h02"), BANKP, [Party("Administración", ADM)], "Comunicación de modificación de condiciones - TPV virtual",
           "Estimado cliente:\n\nAdjuntamos comunicación relativa a las condiciones de su servicio de TPV virtual.\n\n"
           "Atentamente,\nBanca de Empresas\nBanc Mediterrani d'Empreses", sig=False,
           att=[("Comunicacion_condiciones_TPV_348921075.pdf", tpv_letter_pdf())])
    out.append(th)
    for m in range(6, 12):
        d = dt.date(2026 + (m == 12), m % 12 + 1, 2)
        th = Thread(f"BANK-EXT-{m}", "banco", f"2026-{m:02d}")
        th.add(at(d, "06:12", m), BANKN, [Party("Administración", ADM)], "Ya tiene disponible su extracto mensual",
               f"Estimado cliente:\n\nYa puede consultar en la banca online el extracto de su cuenta ES** **** **** **{EMP['iban'][-6:]} "
               f"correspondiente a {['junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre'][m - 6]} de 2026, así como la "
               "liquidación mensual de su TPV virtual.\n\nEste mensaje se ha generado automáticamente; por favor, no responda.", sig=False, auto=True)
        out.append(th)
    return out


# ------------------------------------------------------------------ 7. facts that live only in email
def fact_threads():
    out = []
    ev = {e["trampa"]: e for e in EVENTS if e["trampa"]}
    # H03: C007 changes group (RE disappears) — seen only as the customer's request
    c = CLI["C007"]
    sp = shop_party(c)
    th = Thread("H03", "cuenta", "C007", "H03")
    th.add(at("2026-07-13", "17:48", "h03"), sp, [Party("Pedidos Garbí", PED)], "Cambio de datos de la tienda",
           "Hola Carla,\n\nHe cambiado en la web la dirección del almacén nuevo de la tienda y el teléfono. Si necesitáis algo más me decís.\n\nGracias,")
    th.add(at("2026-07-14", "09:21", "h03b"), CARLA, [sp], "Cambio de datos de la tienda",
           "Hola,\n\nPerfecto, ya he revisado la ficha en la tienda y lo he dejado guardado. Gracias por avisar.\n\nUn saludo,")
    out.append(th)
    # H04: Núria types an invoice by hand for an order already invoiced
    o = next(x for x in B2B if x["trap"] == "B-DOBLE")
    invs = lst(o["invoices"])
    c = CLI[o["customer"]]
    th = Thread("H04", "factura_emitida", o["reference"], "H04")
    th.add(at("2026-08-24", "11:52", "h04"), CARLA, [Party("Núria Ferrer", ADM)], f"Factura comanda {o['reference']}",
           f"Núria,\n\n{c['trade_name']} em diu que no troba la factura de la comanda {o['reference']} (enviada el {fd(dd(o['shipped']))}). "
           "Me la pots fer arribar?\n\nGràcies!", )
    th.add(at("2026-08-24", "12:46", "h04b"), NURIA, [Party("Carla Riera", PEOPLE["ga11"]["email"])], f"Factura comanda {o['reference']}",
           f"Feta! T'adjunto la factura {invs[1]}. Ja l'he enviat també al client.\n\nNúria",
           att=[(f"{invs[1]}.pdf", att_file(verifactu.invoice_file(INVD[invs[1]]), lambda: D.pdf_bytes(verifactu.invoice_story(INVD[invs[1]]))))])
    out.append(th)
    # H06: Amazon connector re-sync
    th = Thread("H06", "amazon", "conector", "H06")
    th.add(at("2026-09-14", "09:35", "h06"), SERGI, [Party("Administración", ADM), LAURA], "Connector Amazon - Holded",
           "Bon dia,\n\nAquest matí el connector d'Amazon a Holded havia perdut l'autorització; l'he tornat a connectar i ha sincronitzat les "
           "comandes pendents dels últims dies. Ara torna a funcionar normal.\n\nSergi")
    th.add(at("2026-09-14", "10:02", "h06b"), NURIA, [SERGI], "Connector Amazon - Holded", "Gràcies Sergi!")
    out.append(th)
    # H07: customer changes NIF and the connector fails silently
    o = next(x for x in B2B if x["trap"] == "B-SINFACTURA")
    c = CLI[o["customer"]]
    sp = shop_party(c)
    th = Thread("H07", "cuenta", o["reference"], "H07")
    th.add(at(dd(o["date_add"]) - dt.timedelta(days=1), "18:30", "h07"), sp, [Party("Pedidos Garbí", PED)], "Nueva sociedad",
           ("Hola,\n\nOs aviso que desde este mes facturamos como sociedad limitada. He actualizado los datos fiscales en la web con el nuevo "
            "NIF. El próximo pedido ya a nombre de la sociedad, por favor." if c["lang"] == "es" else
            "Hola,\n\nUs aviso que a partir d'aquest mes facturem com a societat limitada. He canviat les dades fiscals a la web amb el NIF nou. "
            "La propera comanda ja a nom de la societat, si us plau."))
    th.add(at(dd(o["date_add"]), "09:05", "h07b"), ORIOL, [sp], "Nueva sociedad", "Recibido, gracias. Lo pasamos a administración.\n\nOriol",
           cc=[Party("Administración", ADM)])
    out.append(th)
    # H08: Marc mentions voided labels billed by MesetaPack
    th = Thread("H08", "transportista", "T02", "H08")
    th.add(at("2026-11-04", "08:14", "h08"), MARC, [Party("Administració", ADM)], "Factures MesetaPack",
           "Núria,\n\nAl tancar l'estiu vaig veure que a MesetaPack sortien etiquetes de comandes d'Amazon que es van cancel·lar abans de sortir. "
           "No sé si a la factura d'agost les cobren. Ho mires tu quan puguis?\n\nMarc", sig=False)
    out.append(th)
    return out


# ------------------------------------------------------------------ 8. customer service
def returns_threads():
    out = []
    for i in INV:
        if i["type"] != "R1":
            continue
        orig = INVD[i["rectifies"]]
        c = CLI[i["customer"]]
        sp = shop_party(c)
        from .base import INVL
        l = INVL[i["number"]][0]
        q = -int(l["qty"])
        d = dd(i["date"])
        th = Thread(f"ATC-{i['number']}", "incidencia", orig["order_ref"])
        motivo = R("mot", i["number"]).choice(["han llegado rotas", "vienen defectuosas", "no son las que pedimos"])
        if c["lang"] == "ca":
            motivo = {"han llegado rotas": "han arribat trencades", "vienen defectuosas": "tenen defectes",
                      "no son las que pedimos": "no són les que vam demanar"}[motivo]
            body = (f"Bon dia,\n\nDe la comanda {orig['order_ref']}, {q} unitats de {PROD[l['ref']]['name_ca']} {motivo}. Us adjunto foto. "
                    "Com ho fem?\n\nGràcies,")
        else:
            body = (f"Buenos días,\n\nDel pedido {orig['order_ref']}, {q} unidades de {PROD[l['ref']]['name_es']} {motivo}. ¿Cómo lo hacemos?\n\nGracias,")
        th.add(at(d - dt.timedelta(days=4), "10:40", i["number"]), sp, [Party("Atención al cliente Garbí", ATC)],
               f"Incidencia pedido {orig['order_ref']}", body)
        th.add(at(d - dt.timedelta(days=3), "09:15", i["number"], "b"), ANNA, [sp], f"Incidencia pedido {orig['order_ref']}",
               f"Hola,\n\nSentimos la incidencia. Os hacemos un abono de las {q} unidades; no hace falta devolverlas. "
               "Recibiréis la factura rectificativa por correo.\n\nUn saludo,\nAnna")
        out.append(th)
    # delivery incidents and questions (no money effect)
    shipped = [o for o in B2B if o["shipped"]]
    for k in range(34):
        o = shipped[(k * 37) % len(shipped)]
        c = CLI[o["customer"]]
        sp = shop_party(c)
        d = dd(o["shipped"]) + dt.timedelta(days=1)
        th = Thread(f"ATC-Q{k:02d}", "consulta", o["reference"])
        q = R("q", k).choice([
            (f"¿Me podéis decir cuándo llega el pedido {o['reference']}? No veo el seguimiento.",
             f"Hola, el pedido salió el {fd(dd(o['shipped']))} con número de seguimiento {o['tracking']}. Debería llegar mañana."),
            (f"El transportista ha dejado el pedido {o['reference']} con una caja abollada, de momento todo bien. Os aviso por si acaso.",
             "Gracias por avisar. Si al abrir encontráis algo roto nos decís y lo abonamos."),
            ("¿Tenéis previsto reponer las cestas de seagrass grandes? En la web salen agotadas.",
             "Hola, tenemos entrada prevista la semana que viene. Os avisamos en cuanto estén."),
            (f"Necesito un duplicado del albarán del pedido {o['reference']} para el inventario.",
             "Te lo adjuntamos desde la tienda: lo tienes en tu cuenta, apartado Pedidos, botón Albarán."),
        ])
        th.add(at(d, "11:05", k), sp, [Party("Atención al cliente", ATC)], R("qs", k).choice(["Consulta", "Pedido", "Duda pedido", "Entrega"]) + f" {o['reference']}", q[0])
        th.add(at(d, "12:31", k, "r"), R("who", k).choice([ANNA, IVET]), [sp], th.msgs[0]["subject"], q[1])
        out.append(th)
    return out


# ------------------------------------------------------------------ 9. noise
NOISE = [
    ("Fira Llar i Regal 2027", "info@firallar.cat", "ca", "Ja és obert el període d'inscripció d'expositors per a la Fira Llar i Regal 2027. Places limitades."),
    ("Newsletter Menaje Profesional", "newsletter@menajeprofesional.es", "es", "Las tendencias de cocina para el otoño: gres, colores tierra y vidrio reciclado."),
    ("Ofertas Material de Oficina", "ofertas@oficinadirecta24.es", "es", "Tóner y papel con un 30% de descuento solo esta semana."),
    ("Webinar Verifactu para pymes", "formacion@asesoriadigital-pyme.es", "es", "Te invitamos al webinar gratuito: cómo preparar tu empresa para Verifactu 2027."),
    ("Paquet retingut a duanes", "notificacions@envios-retencion.info", "ca", "El vostre paquet està retingut. Pagueu 1,99 € per alliberar-lo: http://bit-pago.info/x"),
    ("Gremi de Majoristes", "secretaria@gremimajoristes.cat", "ca", "Circular informativa: calendari laboral 2027 i conveni del comerç."),
    ("Su factura electrónica está disponible", "no-reply@facturas-pendiente.net", "es", "Descargue su factura pendiente en el enlace adjunto."),
    ("Catálogo Navidad Packaging", "ventas@packdecor.es", "es", "Nuevo catálogo de cajas regalo y papel kraft para campaña de Navidad."),
]


def noise_threads(box, n):
    out = []
    for k in range(n):
        subj, frm, lang, body = NOISE[(k + len(box)) % len(NOISE)]
        d = dt.date(2026, 6, 1) + dt.timedelta(days=R("nz", box, k).randint(0, 182))
        th = Thread(f"NZ-{box[:4]}-{k:03d}", "ruido", "")
        th.add(at(d, f"{R('nh', box, k).randint(6, 22):02d}:{R('nm', box, k).randint(0, 59):02d}", box, k),
               Party(subj.split()[0] + " " + (subj.split()[1] if len(subj.split()) > 1 else ""), frm, lang, None),
               [Party("", box)], subj, body + "\n\nSi no desea recibir más comunicaciones, haga clic aquí.", sig=False, auto=True)
        out.append((th, "Spam" in subj or frm.endswith((".info", ".net"))))
    return out


# ------------------------------------------------------------------ run
def run(sample=False):
    ex = Export()
    threads = []
    b2b = B2B if not sample else B2B[:3]
    for o in b2b:
        threads.append(ps_notification(o))
        if o["customer_po"]:
            threads.append(chain_po_thread(o))
    if sample:
        o = next(x for x in B2B if x["customer_po"])
        threads.append(chain_po_thread(o))
    invs = [i for i in INV if i["type"] in ("F1", "R1") and i["customer"] in CLI]
    for i in (invs if not sample else invs[:3]):
        threads.append(invoice_email(i))
    pos = list(PO.values())
    for po in (pos if not sample else pos[:2]):
        threads.append(po_thread(po))
    for k, inv in enumerate(SINV, 1):
        if sample and k > 3 and inv["booked_twice"] != "true":
            continue
        threads.append(sinv_thread(inv, k))
    for k, sv in enumerate(SERV, 500):
        if sample and k > 501:
            continue
        threads.append(serv_thread(sv, k))
    for inv in (CINV if not sample else CINV[:1]):
        threads.append(carrier_thread(inv))
    threads += tariff_threads() + reminder_threads() + bank_threads() + fact_threads() + returns_threads()
    noise = []
    counts = defaultdict(int)
    for th in threads:
        for m in th.msgs:
            for mb in EXPORT:
                if m["frm"].email == mb or mb in [p.email for p in m["to"] + m["cc"]]:
                    counts[mb] += 1
    for mb in EXPORT:
        noise += noise_threads(mb, max(3, counts[mb] // 9 if not sample else 3))
    for th in threads:
        ex.add(th)
    for th, spam in noise:
        ex.add(th, spam=spam)
    n = ex.write(path("Correo - Gmail"))
    if not sample:
        from comun import write_csv
        write_csv(V, "correos.csv", ex.rows)
    return n
