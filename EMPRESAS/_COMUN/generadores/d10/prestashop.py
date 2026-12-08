"""Garbí (10): PrestaShop 8 B2B shop. SQL-manager CSV exports with PrestaShop's table and field names
(ps_orders, ps_order_detail, ps_customer, ps_address, ps_product, ps_order_history, ps_order_state_lang) and one delivery
slip (albarán, #DE000nnn) per shipped order, as PrestaShop prints it."""
import datetime as dt
import hashlib
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import Spacer, Table, TableStyle

from .base import (B2B, B2BL, CLI, D, DIR1, DIR2, EMP, INVD, PROD, R, RAZON, SHIP_BY_ORDER, TEL, ZERO, dd, dtm, fd, lst,
                   money, path)

STATES = [(1, "En espera de pago por cheque"), (2, "Pago aceptado"), (3, "Preparación en curso"), (4, "Enviado"),
          (5, "Entregado"), (6, "Cancelado"), (7, "Reembolso"), (8, "Error en pago"), (10, "En espera de pago por transferencia bancaria"),
          (11, "Pago remoto aceptado"), (12, "Pedido pendiente por falta de stock (pagado)"),
          (14, "Crédito aprobado (pago aplazado)")]
SID = {n: i for i, n in STATES}
CARRIER = {"T01": (4, "TransVallès Express"), "T02": (5, "MesetaPack 24/48h"), "": (5, "MesetaPack 24/48h")}
MODULE = {"Redsys (tarjeta)": "redsys", "Transferencia bancaria": "ps_wirepayment", "Pago aplazado 30 días": "garbi_aplazado",
          "Pago aplazado 60 días": "garbi_aplazado"}
GROUP = {"autonomo": 5, "sociedad": 4, "key": 6}
EXPORT = "2026-12-07"


def sep(rows):
    return D.csv_text(rows, sep=";", lineterm="\n", quote_all=True)


def ps_dt(x):
    return x.strftime("%Y-%m-%d %H:%M:%S") if x else "0000-00-00 00:00:00"


def tax_rate(o):
    """The tax rule group the order ran with: 21% or 21% + RE 5.2% (PrestaShop sums both into one rate)."""
    c = CLI[o["customer"]]
    invs = lst(o["invoices"])
    if invs:
        return Decimal("26.2") if money(INVD[invs[0]]["re"]) else Decimal("21")
    re_ = c["recargo_equivalencia"] == "true" or c["code"] == "C012"
    if c["code"] == "C007" and o["date_add"][:10] >= "2026-07-13":
        re_ = False
    return Decimal("26.2") if re_ else Decimal("21")


def history(o):
    out = []
    for s in lst(o["states"]):
        name, t = s.rsplit("@", 1)
        out.append((name, dt.datetime.strptime(t, "%Y-%m-%d %H:%M")))
    return out


def delivery_numbers():
    n, out = 18214, {}
    for o in sorted(B2B, key=lambda x: (x["shipped"] or "9", x["id_order"])):
        if o["shipped"]:
            n += 1
            out[o["reference"]] = n
    return out


DELIV = delivery_numbers()


def exports(sample=False):
    orders = [["id_order", "reference", "id_shop_group", "id_shop", "id_carrier", "id_lang", "id_customer", "id_cart", "id_currency",
               "id_address_delivery", "id_address_invoice", "current_state", "secure_key", "payment", "conversion_rate", "module",
               "recyclable", "gift", "shipping_number", "total_discounts", "total_discounts_tax_incl", "total_discounts_tax_excl",
               "total_paid", "total_paid_tax_incl", "total_paid_tax_excl", "total_paid_real", "total_products", "total_products_wt",
               "total_shipping", "total_shipping_tax_incl", "total_shipping_tax_excl", "carrier_tax_rate", "round_mode", "round_type",
               "invoice_number", "delivery_number", "invoice_date", "delivery_date", "valid", "date_add", "date_upd", "note"]]
    detail = [["id_order_detail", "id_order", "id_order_invoice", "id_warehouse", "id_shop", "product_id", "product_attribute_id",
               "product_name", "product_quantity", "product_quantity_in_stock", "product_quantity_refunded", "product_quantity_return",
               "product_price", "reduction_percent", "reduction_amount", "group_reduction", "product_ean13", "product_reference",
               "product_supplier_reference", "product_weight", "id_tax_rules_group", "tax_name", "tax_rate", "total_price_tax_incl",
               "total_price_tax_excl", "unit_price_tax_incl", "unit_price_tax_excl", "purchase_supplier_price", "original_product_price"]]
    hist = [["id_order_history", "id_employee", "id_order", "id_order_state", "date_add"]]
    did, hid = 70411, 120934
    os_ = B2B[:25] if sample else B2B
    for o in os_:
        c = CLI[o["customer"]]
        rate = tax_rate(o)
        net = money(o["net_products"])
        ship = money(o["shipping"])
        wt = (net * (1 + rate / 100)).quantize(Decimal("0.01"))
        ship_wt = (ship * (1 + rate / 100)).quantize(Decimal("0.01"))
        h = history(o)
        st = SID[h[-1][0]]
        r = R("ps", o["id_order"])
        shipped = o["shipped"]
        car = CARRIER[o["carrier"]][0]
        paid_real = wt + ship_wt if h[-1][0] not in ("Cancelado",) and any(n == "Pago aceptado" for n, _ in h) else Decimal("0")
        orders.append([o["id_order"], o["reference"], 1, 1, car, 1, c["ps_id_customer"], int(o["id_order"]) + 30127, 1,
                       2000 + int(c["ps_id_customer"]), 2000 + int(c["ps_id_customer"]), st,
                       hashlib.md5(o["reference"].encode()).hexdigest(), o["payment"], "1.000000", MODULE[o["payment"]], 0, 0,
                       o["tracking"], "0.00", "0.00", "0.00", f"{wt + ship_wt:.2f}", f"{wt + ship_wt:.2f}", f"{net + ship:.2f}",
                       f"{paid_real:.2f}", f"{net:.2f}", f"{wt:.2f}", f"{ship_wt:.2f}", f"{ship_wt:.2f}", f"{ship:.2f}", f"{rate:.3f}",
                       2, 2, 0, DELIV.get(o["reference"], 0), "0000-00-00 00:00:00",
                       ps_dt(dt.datetime.combine(dd(shipped), dt.time(16, 0))) if shipped else "0000-00-00 00:00:00",
                       1 if st in (2, 3, 4, 5, 14) else 0, ps_dt(dtm(o["date_add"])), ps_dt(h[-1][1]),
                       (f"Pedido de compra {o['customer_po']}" if o["customer_po"] else "")])
        for l in B2BL[o["id_order"]]:
            p = PROD[l["ref"]]
            did += 1
            up = money(l["unit_price"]) * (1 - Decimal(l["discount"]))
            q = int(l["qty"])
            detail.append([did, o["id_order"], 0, 0, 1, p["ps_id_product"], 0, p["name_es"], q, q, 0, 0, f"{money(l['unit_price']):.6f}",
                           f"{Decimal(l['discount']) * 100:.2f}", "0.000000", "0.00", p["ean13"], p["ref"], p["supplier_ref"],
                           f"{Decimal(p['weight_kg']):.6f}", 2 if rate == 21 else 3,
                           "IVA ES 21%" if rate == 21 else "IVA ES 21% + RE 5,2%", f"{rate:.3f}",
                           f"{(up * q * (1 + rate / 100)).quantize(Decimal('0.01')):.6f}", f"{(up * q):.6f}",
                           f"{(up * (1 + rate / 100)):.6f}", f"{up:.6f}", f"{money(p['cost_2026']):.6f}", f"{money(p['price_b2b']):.6f}"])
        for name, t in h:
            hid += 1
            emp = 0 if name in ("Pago aceptado", "En espera de pago por transferencia bancaria") else (3 if name in ("Enviado", "Preparación en curso") else 2)
            if name == "Entregado":
                emp = 0
            hist.append([hid, emp, o["id_order"], SID[name], ps_dt(t)])
    cust = [["id_customer", "id_shop_group", "id_shop", "id_gender", "id_default_group", "id_lang", "id_risk", "company", "siret", "ape",
             "firstname", "lastname", "email", "newsletter", "optin", "website", "outstanding_allow_amount", "max_payment_days", "note",
             "active", "is_guest", "date_add", "date_upd"]]
    addr = [["id_address", "id_country", "id_state", "id_customer", "alias", "company", "lastname", "firstname", "address1", "address2",
             "postcode", "city", "other", "phone", "phone_mobile", "vat_number", "dni", "date_add", "date_upd", "active", "deleted"]]
    for c in sorted(CLI.values(), key=lambda x: int(x["ps_id_customer"] or 0)):
        if not c["ps_id_customer"]:
            continue
        r = R("cust", c["code"])
        own = (c["owner"] or "Departamento Compras").split()
        grp = 6 if c["key_account"] == "true" else (5 if c["type"] == "autonomo" else 4)
        if c["code"] == "C012":
            grp = 5   # an S.L. in the RE group
        if c["code"] == "C007":
            grp = 4   # moved out of the RE group on 13/07
        upd = "2026-07-13 18:02:11" if c["code"] == "C007" else f"{c['since']} 10:{r.randint(10, 59)}:00"
        pay_days = {"credito30": 30, "credito60": 60}.get(c["payment"], 0)
        cust.append([c["ps_id_customer"], 1, 1, 0, grp, 1, 0, c["trade_name"], "", "", own[0], " ".join(own[1:]) or "-", c["email"], 1, 0,
                     "", f"{6000 if pay_days == 30 else 40000 if pay_days == 60 else 0:.6f}", pay_days, "", 1, 0,
                     f"{c['since']} 09:{r.randint(10, 59)}:{r.randint(10, 59)}", upd])
        addr.append([2000 + int(c["ps_id_customer"]), 6, 0, c["ps_id_customer"], "Tienda", c["trade_name"], " ".join(own[1:]) or "-", own[0],
                     c["address"], "", c["postcode"], c["city"], "", c["phone"], "", "ES" + c["nif"] if c["type"] == "sociedad" else "",
                     c["nif"], f"{c['since']} 09:30:00", upd, 1, 0])
    states = [["id_order_state", "id_lang", "name", "template"]] + [[i, 1, n, ""] for i, n in STATES]
    prods = [["id_product", "id_supplier", "id_manufacturer", "id_category_default", "reference", "supplier_reference", "ean13",
              "name", "price", "wholesale_price", "weight", "minimal_quantity", "active", "date_add", "date_upd"]]
    cat = {"Cocina": 12, "Textil hogar": 13, "Orden y almacenaje": 14}
    for p in PROD.values():
        prods.append([p["ps_id_product"], int(p["supplier"][1:]), 0, cat[p["family"]], p["ref"], p["supplier_ref"], p["ean13"], p["name_es"],
                      f"{money(p['price_b2b']):.6f}", f"{money(p['cost_2026']):.6f}", f"{Decimal(p['weight_kg']):.6f}", p["pack"], 1,
                      "2024-01-15 10:00:00", "2026-01-12 09:41:27"])
    out = []
    for name, data in (("ps_orders", orders), ("ps_order_detail", detail), ("ps_order_history", hist), ("ps_customer", cust),
                       ("ps_address", addr), ("ps_product", prods), ("ps_order_state_lang", states)):
        p = path("Tienda - PrestaShop", "Exportaciones", f"{name}_{EXPORT}.csv")
        D.write_text(p, sep(data))
        out.append(p)
    return out


# ------------------------------------------------------------------ delivery slip
def slip_story(o, num):
    S = D.styles(8.5)
    c = CLI[o["customer"]]
    ship = SHIP_BY_ORDER[o["reference"]][0]
    story = []
    hdr = Table([[[D.P("<font color='#1F6F78'>garbí</font>", "h1", S, markup=True),
                   D.P("b2b.almacenesgarbi.com", "s", S)],
                  [D.P("<b>ALBARÁN DE ENTREGA</b>", "r", S, markup=True), D.P(f"{fd(dd(o['shipped']))}", "r", S),
                   D.P(f"#DE{num:06d}", "r", S)]]], colWidths=[100 * mm, 74 * mm])
    hdr.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story += [hdr, Spacer(1, 8 * mm)]
    a = [D.P("<b>Dirección de entrega</b>", "n", S, markup=True), D.P(c["trade_name"], "n", S), D.P(c["owner"] or "", "n", S),
         D.P(c["address"], "n", S), D.P(f"{c['postcode']} {c['city']}", "n", S), D.P(c["province"] + " - España", "n", S),
         D.P(c["phone"], "n", S)]
    b = [D.P("<b>Dirección de facturación</b>", "n", S, markup=True), D.P(c["legal_name"], "n", S), D.P(c["address"], "n", S),
         D.P(f"{c['postcode']} {c['city']}", "n", S), D.P(c["province"] + " - España", "n", S), D.P(f"NIF {c['nif']}", "n", S)]
    t = Table([[a, b]], colWidths=[87 * mm, 87 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    story += [t, Spacer(1, 6 * mm)]
    carrier = {"T01": "TransVallès Express", "T02": "MesetaPack 24/48h"}[o["carrier"]]
    story.append(D.table([["Referencia del pedido", "Fecha del pedido", "Transportista", "Seguimiento", "Bultos", "Peso"],
                          [o["reference"], fd(dd(o["date_add"])), carrier, o["tracking"], ship["bultos"],
                           D.num(Decimal(ship["kg"]), 1) + " kg"]],
                         [36 * mm, 26 * mm, 34 * mm, 38 * mm, 16 * mm, 24 * mm], font_size=8, S=S, header_bg="#DDEDEE"))
    story.append(Spacer(1, 5 * mm))
    rows = [["Referencia", "EAN13", "Producto", "Cantidad"]]
    for l in B2BL[o["id_order"]]:
        p = PROD[l["ref"]]
        rows.append([p["ref"], p["ean13"], p["name_es"], l["qty"]])
    rows.append(["", "", "Total unidades", sum(int(l["qty"]) for l in B2BL[o["id_order"]])])
    story.append(D.table(rows, [30 * mm, 30 * mm, 94 * mm, 20 * mm], right=(3,), font_size=8, S=S, header_bg="#DDEDEE", bold_rows=(-1,)))
    if o["customer_po"]:
        story += [Spacer(1, 3 * mm), D.P(f"Su pedido de compra: {o['customer_po']}", "n", S)]
    story += [Spacer(1, 10 * mm), D.P("Mercancía preparada por: almacén Garbí, turno de mañana. Compruebe los bultos en presencia del "
                                      "transportista; las incidencias deben anotarse en el albarán del transportista y comunicarse en 48 horas a "
                                      f"atencioncliente@{EMP['email_domain']}.", "s", S)]
    return story


def _foot(c, doc):
    c.setFont("Helvetica", 6.5)
    c.setFillColor(colors.HexColor("#555555"))
    c.drawCentredString(doc.pagesize[0] / 2, 13 * mm, D.safe(f"{RAZON} - {DIR1} - {DIR2} - Tel. {TEL}"))
    c.drawCentredString(doc.pagesize[0] / 2, 10.5 * mm, D.safe(f"Inscrita en el {EMP['registry']} - NIF {EMP['nif']}"))


def slip_file(o, num):
    return path("Tienda - PrestaShop", "Albaranes", o["shipped"][:7], f"DE{num:06d}.pdf")


def run(sample=False):
    n = len(exports(sample))
    done = 0
    for o in B2B:
        if not o["shipped"]:
            continue
        num = DELIV[o["reference"]]
        D.build_pdf(slip_file(o, num), slip_story(o, num), title=f"DE{num:06d}", author="PrestaShop", creator="PrestaShop 8.1.7",
                    on_page=_foot, margins=(18, 18, 14, 20))
        done += 1
        if sample and done >= 1:
            break
    return n + done
