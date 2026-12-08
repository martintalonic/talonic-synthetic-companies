"""Garbí (10): Holded exports (sales invoices, purchases, contacts, products, purchase orders, journal) and the modelo 303
returns for Q2 and Q3 2026 as filed (AEAT receipt PDF)."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal

from reportlab.lib.units import mm
from reportlab.platypus import Spacer

from .base import (AMZD, B2BD, BANK, CINV, CLI, COBROS, D, DIR1, DIR2, INV, INVD, NIF, NOM, OPEN, PAGOS, PO, POL, PROD, R, RAZON,
                   SERV, SETTLE, SINV, SROWS, SUP, TAX, TPV, TPVL, customer_name, dd, fd, lst, money, path)

WHEN = dt.datetime(2026, 12, 7, 9, 48)


def paid_docs():
    paid = set()
    for c in COBROS:
        paid.update(lst(c["documents"]))
    for o in B2BD.values():
        if o["payment"] in ("Redsys (tarjeta)", "Transferencia bancaria") and o["invoices"]:
            paid.add(lst(o["invoices"])[0])
    for o in AMZD.values():
        if o["settlement"]:
            for i in lst(o["invoices"])[:1]:
                paid.add(i)
    return paid


def sales(sample=False):
    paid = paid_docs()
    rows = [["Fecha", "Num", "Fecha vencimiento", "Contacto", "NIF", "Descripción", "Subtotal", "IVA", "Recargo de equivalencia",
             "Total", "Cobrado", "Pendiente", "Estado", "Tags", "Serie"]]
    for i in INV:
        d = dd(i["date"])
        tot = money(i["total"])
        cust = i["customer"]
        if cust == "AMAZON":
            name, nif = "Clientes Amazon", ""
        elif cust.startswith("AMZB-"):
            name, nif = customer_name(cust), ""
        else:
            name, nif = CLI[cust]["holded_name"], CLI[cust]["nif"]
        is_paid = i["number"] in paid or i["type"] in ("R1", "R5", "F3")
        due = d
        c = CLI.get(cust)
        if c and c["payment"] in ("credito30", "credito60"):
            due = d + dt.timedelta(days=30 if c["payment"] == "credito30" else 60)
        desc = {"PrestaShop": f"Pedido {i['order_ref']}", "Amazon (conector)": f"Amazon {i['order_ref']}"}.get(i["origin"], i["note"] or "")
        tags = {"PrestaShop": "prestashop", "Amazon (conector)": "amazon"}.get(i["origin"], "manual")
        rows.append([d, i["number"], due, name, nif, desc, money(i["base"]), money(i["vat"]), money(i["re"]) if money(i["re"]) else None,
                     tot, tot if is_paid else Decimal("0"), Decimal("0") if is_paid else tot,
                     "Cobrada" if is_paid else ("Vencida" if due < dt.date(2026, 12, 7) else "Pendiente"), tags, i["series"]])
        if sample and len(rows) > 80:
            break
    p = path("Contabilidad - Holded", "Facturas de venta 2026-06 a 2026-11.xlsx")
    D.xlsx(p, [{"name": "Facturas", "rows": rows, "autofilter": True}], creator="Holded", when=WHEN)
    return p


def purchases(sample=False):
    paid = {p["documents"] for p in PAGOS}
    rows = [["Fecha", "Num", "Fecha vencimiento", "Proveedor", "NIF", "Descripción", "Subtotal", "IVA", "Retención", "Total",
             "Pagado", "Pendiente", "Estado", "Cuenta"]]
    docs = []
    for i in SINV:
        docs.append((i, i["number"], "Compra mercaderías", "60000000 Compras de mercaderías", Decimal("0")))
        if i["booked_twice"] == "true":
            docs.append((i, i["number"] + " (2)", "Compra mercaderías", "60000000 Compras de mercaderías", Decimal("0")))
    for s in SERV:
        acc = {"S01": "62100000 Arrendamientos", "S02": "62800000 Suministros", "S03": "62300000 Servicios profesionales",
               "S04": "62100001 Renting maquinaria", "S05": "62200000 Reparaciones y conservación", "S06": "62900001 Telecomunicaciones",
               "S07": "62900002 Seguridad", "P13": "60200000 Compras de embalajes"}[s["supplier"]]
        docs.append((s, s["number"], s["concept"], acc, money(s["irpf"])))
    for c in CINV:
        cc = dict(c, supplier=c["carrier"], base=c["subtotal"])
        docs.append((cc, c["number"], f"Portes {c['month']}", "62400000 Transportes", Decimal("0")))
    docs.sort(key=lambda x: (x[0]["date"], x[1]))
    for x, num, desc, acc, irpf in docs:
        s = SUP[x["supplier"]]
        tot = money(x["total"])
        ok = num.replace(" (2)", "") in paid if not num.endswith(" (2)") else True
        rows.append([dd(x["date"]), num.replace(" (2)", ""), dd(x["due"]), s["name"], s["nif"], desc, money(x["base"]), money(x["vat"]),
                     irpf if irpf else None, tot, tot if ok else Decimal("0"), Decimal("0") if ok else tot,
                     "Pagada" if ok else "Pendiente", acc])
        if sample and len(rows) > 40:
            break
    p = path("Contabilidad - Holded", "Compras y gastos 2026-06 a 2026-11.xlsx")
    D.xlsx(p, [{"name": "Compras", "rows": rows, "autofilter": True}], creator="Holded", when=WHEN)
    return p


def contacts():
    rows = [["ID", "Nombre", "Nombre comercial", "NIF", "Tipo", "Email", "Teléfono", "Dirección", "Población", "Código postal",
             "Provincia", "País", "Recargo de equivalencia", "Días de pago", "Cuenta contable", "Tags"]]
    for c in CLI.values():
        rows.append([c["holded_id"], c["holded_name"], c["trade_name"], c["nif"], "Cliente", c["email"], c["phone"], c["address"],
                     c["city"], c["postcode"], c["province"], "España", "Sí" if c["recargo_equivalencia"] == "true" or c["code"] == "C012" else "No",
                     {"credito30": 30, "credito60": 60}.get(c["payment"], 0), c["account"],
                     "cadena" if c["key_account"] == "true" else ("b2b" if c["ps_id_customer"] else "outlet")])
    for s in SUP.values():
        rows.append([s["holded_id"], s["name"], "", s["nif"], "Proveedor", s["email"], "", s["address"], s["city"], s["postcode"],
                     s["province"], "España", "No", s["terms_days"], s["account"], s["kind"]])
    p = path("Contabilidad - Holded", "Contactos.xlsx")
    D.xlsx(p, [{"name": "Contactos", "rows": rows, "autofilter": True}], creator="Holded", when=WHEN)
    return p


def products():
    rows = [["SKU", "Nombre", "Código de barras", "Proveedor", "Ref. proveedor", "Precio de coste", "Precio de venta", "IVA", "Peso (kg)",
             "Tags"]]
    for p in PROD.values():
        rows.append([p["ref"], p["name_es"], p["ean13"], SUP[p["supplier"]]["name"], p["supplier_ref"], money(p["cost_2026"]),
                     money(p["price_b2b"]), 21, Decimal(p["weight_kg"]), p["family"].lower() + (",amazon" if p["amazon"] == "true" else "")])
    pp = path("Contabilidad - Holded", "Productos.xlsx")
    D.xlsx(pp, [{"name": "Productos", "rows": rows, "autofilter": True}], creator="Holded", when=WHEN)
    return pp


def purchase_orders():
    rows = [["Fecha", "Num", "Proveedor", "Fecha entrega prevista", "SKU", "Ref. proveedor", "Producto", "Unidades", "Precio", "Subtotal"]]
    for po in PO.values():
        for l in POL[po["po"]]:
            rows.append([dd(po["date"]), po["po"], SUP[po["supplier"]]["name"], dd(po["expected"]), l["ref"], l["supplier_ref"],
                         PROD[l["ref"]]["name_es"], int(l["qty"]), money(l["unit_price"]), money(l["net"])])
    p = path("Contabilidad - Holded", "Pedidos de compra 2026.xlsx")
    D.xlsx(p, [{"name": "Pedidos de compra", "rows": rows, "autofilter": True}], creator="Holded", when=WHEN)
    return p


# ------------------------------------------------------------------ journal
ACC = {"572": "57200001 Banc Mediterrani c/c", "700": "70000001 Ventas mercaderías B2B", "701": "70000002 Ventas Amazon.es",
       "759": "75900000 Ingresos por servicios diversos", "477": "47700021 HP IVA repercutido 21%", "477RE": "47700052 HP recargo equivalencia 5,2%",
       "472": "47200021 HP IVA soportado 21%", "47210": "47200010 HP IVA soportado 10%", "4751": "47510000 HP acreedora retenciones",
       "4750": "47500000 HP acreedora IVA", "476": "47600000 Organismos SS acreedores", "465": "46500000 Remuneraciones pendientes",
       "640": "64000000 Sueldos y salarios", "642": "64200000 Seguridad Social a cargo empresa", "626": "62600002 Comisiones TPV",
       "6263": "62600001 Comisiones bancarias", "623A": "62300010 Comisiones Amazon", "627": "62700001 Publicidad Amazon",
       "629A": "62900005 Cuota vendedor Amazon", "430A": "43090000 Clientes Amazon", "4730": "47300000 HP retenciones y pagos a cuenta",
       "6300": "63000000 Impuesto sobre beneficios", "4309": "43099999 Clientes cobros pendientes de aplicar"}


def journal(sample=False):
    rows = [["Fecha", "Asiento", "Cuenta", "Descripción cuenta", "Concepto", "Documento", "Debe", "Haber"]]
    n = [0]
    entries = []

    def entry(d, concept, doc, lines):
        deb = sum(a for _, a, _ in lines if a > 0)
        hab = sum(-a for _, a, _ in lines if a < 0)
        assert abs(deb - hab) < Decimal("0.005"), (concept, doc, deb, hab)
        entries.append((d, concept, doc, lines))

    def acc(code):
        return ACC.get(code, code)
    for i in INV:
        d = dd(i["date"])
        if i["customer"] == "AMAZON" or i["customer"].startswith("AMZB-"):
            cust = ACC["430A"]
            sale = ACC["701"]
        else:
            c = CLI[i["customer"]]
            cust = f"{c['account']} {c['holded_name']}"
            sale = ACC["700"] if not i["note"].startswith("Refacturación") and i["order_ref"] != "" or i["customer"] == "C900" else ACC["759"]
        if i["type"] == "F3":
            continue  # replaces the simplified invoice: no new posting
        tot, base, vat, re = money(i["total"]), money(i["base"]), money(i["vat"]), money(i["re"])
        ls = [(cust, tot, ""), (sale, -base, ""), (ACC["477"], -vat, "")]
        if re:
            ls.append((ACC["477RE"], -re, ""))
        entry(d, f"Factura {i['number']}", i["number"], ls)
    for x in SINV:
        reps = 2 if x["booked_twice"] == "true" else 1
        s = SUP[x["supplier"]]
        for k in range(reps):
            from .base import SINVL
            v21 = sum(money(money(l["net"]) * Decimal(l["vat_rate"]) / 100) for l in SINVL[x["number"]] if l["vat_rate"] == "21")
            v10 = money(x["vat"]) - v21
            ls = [("60000000 Compras de mercaderías", money(x["base"]), ""), (ACC["472"], v21, "")]
            if v10:
                ls.append((ACC["47210"], v10, ""))
            ls.append((f"{s['account']} {s['name']}", -money(x["total"]), ""))
            entry(dd(x["date"]), f"Fra. {x['number']} {s['name']}", x["number"], ls)
    for x in SERV:
        s = SUP[x["supplier"]]
        exp = {"S01": "62100000 Arrendamientos", "S02": "62800000 Suministros", "S03": "62300000 Servicios profesionales",
               "S04": "62100001 Renting maquinaria", "S05": "62200000 Reparaciones y conservación", "S06": "62900001 Telecomunicaciones",
               "S07": "62900002 Seguridad", "P13": "60200000 Compras de embalajes"}[x["supplier"]]
        ls = [(exp, money(x["base"]), ""), (ACC["472"], money(x["vat"]), "")]
        if money(x["irpf"]):
            ls.append((ACC["4751"], -money(x["irpf"]), ""))
        ls.append((f"{s['account']} {s['name']}", -money(x["total"]), ""))
        entry(dd(x["date"]), f"Fra. {x['number']} {s['name']}", x["number"], ls)
    for x in CINV:
        s = SUP[x["carrier"]]
        entry(dd(x["date"]), f"Fra. {x['number']} {s['name']}", x["number"],
              [("62400000 Transportes", money(x["subtotal"]), ""), (ACC["472"], money(x["vat"]), ""),
               (f"{s['account']} {s['name']}", -money(x["total"]), "")])
    for nm in NOM:
        d = dd(nm["pay_date"])
        g, se, irpf, net, sc = (money(nm[k]) for k in ("gross", "ss_employee", "irpf", "net", "ss_company"))
        entry(d, f"Nóminas {nm['month']}", f"NOM-{nm['month']}",
              [(ACC["640"], g, ""), (ACC["642"], sc, ""), (ACC["476"], -(se + sc), ""), (ACC["4751"], -irpf, ""), (ACC["465"], -net, "")])
    for t in TAX:
        if t["model"] == "303":
            d = dd(t["date"])
            ls = [(ACC["477"], money(t["vat_21"]), ""), (ACC["477RE"], money(t["re_52"]), ""), (ACC["472"], -money(t["vat_deducible"]), ""),
                  (ACC["4750"], -money(t["amount"]), "")]
            entry(d, f"Liquidación IVA {t['period']}", f"303-{t['period']}", ls)
    # bank
    tpv_by_date = {l["date"]: l for l in TPVL}
    from .base import B2B_BY_ID
    tpv_ops = defaultdict(list)
    for t in TPV:
        tpv_ops[t["datetime"][:10]].append(t)
    set_by = defaultdict(lambda: defaultdict(Decimal))
    for r_ in SROWS:
        k = r_["amount-description"] if r_["amount-type"] != "Cost of Advertising" else "Advertising"
        set_by[r_["settlement-id"]][k] += money(r_["amount"])
    cob = {c["id"]: c for c in COBROS}
    for b in BANK:
        d = dd(b["date"])
        a = money(b["amount"])
        link = b["link"]
        bank_ = (ACC["572"], a, "")
        if link.startswith("COB-"):
            c = CLI[cob[link]["customer"]]
            entry(d, b["concept"].title()[:60], cob[link]["concept"][:30], [bank_, (f"{c['account']} {c['holded_name']}", -a, "")])
        elif link.startswith("TPV-"):
            day = link[4:]
            l = tpv_by_date[day]
            ls = [bank_, (ACC["626"], money(l["commission"]), "")]
            for t in tpv_ops[day]:
                c = CLI[B2B_BY_ID[t["id_order"]]["customer"]]
                ls.append((f"{c['account']} {c['holded_name']}", -money(t["amount"]), ""))
            entry(d, f"Liquidación TPV {fd(dd(day))}", f"TPV-{day}", ls)
        elif link.startswith("SET-"):
            sid = link[4:]
            g = set_by[sid]
            ls = [bank_]
            fees = -(g["Commission"] + g["DigitalServicesFee"] + g["RefundCommission"])
            if fees:
                ls.append((ACC["623A"], fees, ""))
            if g["Advertising"]:
                ls.append((ACC["627"], -g["Advertising"], ""))
            if g["Subscription Fee"]:
                ls.append((ACC["629A"], -g["Subscription Fee"], ""))
            ls.append((ACC["430A"], -(g["Principal"] + g["Shipping"]), ""))
            entry(d, f"Liquidación Amazon {sid}", sid, ls)
        elif link == "OPEN-AMZ":
            entry(d, "Liquidación Amazon 11873291044", "11873291044", [bank_, (ACC["430A"], -a, "")])
        elif link.startswith("NOM-"):
            entry(d, f"Pago nóminas {link[4:]}", link, [bank_, (ACC["465"], -a, "")])
        elif link.startswith("SS-"):
            entry(d, f"Seguros sociales {link[3:]}", link, [bank_, (ACC["476"], -a, "")])
        elif link.startswith("AEAT-"):
            mod = link.split("-")[1]
            cta = {"303": ACC["4750"], "111": ACC["4751"], "115": ACC["4751"], "202": ACC["4730"]}[mod]
            entry(d, f"Pago modelo {mod} {link.split('-', 2)[2]}", link, [bank_, (cta, -a, "")])
        elif link in ("FEE", "FEE-TPV"):
            entry(d, b["concept"].title(), "", [bank_, (ACC["6263"] if link == "FEE" else ACC["626"], -a, "")])
        else:
            # supplier / carrier payments and refunds to shops
            p = next((x for x in PAGOS if x["documents"] == link and money(x["amount"]) == -a and x["date"] == b["date"]), None)
            if p and p["party"] in SUP:
                s = SUP[p["party"]]
                entry(d, f"Pago {link}", link, [bank_, (f"{s['account']} {s['name']}", -a, "")])
            elif p:
                c = CLI[p["party"]]
                entry(d, f"Devolución pedido {link}", link, [bank_, (f"{c['account']} {c['holded_name']}", -a, "")])
            else:
                entry(d, b["concept"], link, [bank_, (ACC["4309"], -a, "")])
    entries.sort(key=lambda e: (e[0], e[2]))
    for d, concept, doc, lines in entries:
        n[0] += 1
        for acct, a, _ in lines:
            code, _, name = acct.partition(" ")
            rows.append([d, n[0], code, name, concept, doc, a if a > 0 else None, -a if a < 0 else None])
        if sample and n[0] > 60:
            break
    p = path("Contabilidad - Holded", "Libro diario 2026-06 a 2026-11.xlsx")
    D.xlsx(p, [{"name": "Libro diario", "rows": rows, "autofilter": True}], creator="Holded", when=WHEN)
    return p


# ------------------------------------------------------------------ modelo 303
def m303(t):
    S = D.styles(8.5)
    q = t["period"][5:]
    d = dd(t["date"])
    r = R("303", q)
    csv = "".join(r.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(16))
    story = [D.P("Agencia Tributaria", "h2", S), D.P("Justificante de presentación", "h3", S),
             D.kv_table([("Modelo", "303 - IVA. Autoliquidación"), ("Ejercicio / Periodo", f"2026 / {q}"), ("NIF", NIF),
                         ("Apellidos y nombre o razón social", RAZON.upper()), ("Fecha y hora de presentación", f"{fd(d)} 11:{r.randint(10, 59)}:{r.randint(10, 59)}"),
                         ("Número de justificante", f"303{r.randint(10**12, 10**13 - 1)}"), ("Código Seguro de Verificación", csv),
                         ("Presentado por", "VIDAL CASAS MONTSERRAT (en representación)")], [70 * mm, 100 * mm], font_size=8.5, S=S),
             Spacer(1, 5 * mm), D.P("Liquidación", "h3", S)]
    b21, v21, bre, re = (money(t[k]) for k in ("base_21", "vat_21", "base_re", "re_52"))
    bd, vd, res = money(t["base_deducible"]), money(t["vat_deducible"]), money(t["amount"])
    rows = [["Casilla", "Concepto", "Base imponible", "Tipo %", "Cuota"],
            ["07 / 08 / 09", "Régimen general", D.num(b21), "21,00", D.num(v21)],
            ["22 / 23 / 24", "Recargo de equivalencia", D.num(bre), "5,20", D.num(re)],
            ["27", "Total cuota devengada", "", "", D.num(v21 + re)],
            ["28 / 29", "Por cuotas soportadas en operaciones interiores corrientes", D.num(bd), "", D.num(vd)],
            ["45", "Total a deducir", "", "", D.num(vd)],
            ["46", "Resultado régimen general (27 - 45)", "", "", D.num(v21 + re - vd)],
            ["66", "Atribuible a la Administración del Estado (100%)", "", "", D.num(res)],
            ["71", "Resultado de la liquidación", "", "", D.num(res)]]
    story.append(D.table(rows, [24 * mm, 76 * mm, 28 * mm, 14 * mm, 28 * mm], right=(2, 3, 4), font_size=8, S=S, bold_rows=(-1,)))
    story += [Spacer(1, 5 * mm), D.kv_table([("Tipo de declaración", "I - Ingreso"), ("Importe", D.num(res) + " €"),
                                            ("Forma de pago", f"Domiciliación en cuenta {''.join(['ES', '**', ' **** **** ** ******', '9604'])}")],
                                           [70 * mm, 100 * mm], font_size=8.5, S=S),
              Spacer(1, 6 * mm), D.P(f"La autenticidad de este documento puede ser comprobada mediante el Código Seguro de Verificación {csv} "
                                     "en la sede electrónica de la Agencia Tributaria.", "s", S)]
    p = path("Contabilidad - Holded", "Impuestos", f"Modelo 303 2026 {q} - justificante.pdf")
    D.build_pdf(p, story, title=f"Modelo 303 2026 {q}", author="AEAT", creator="AEAT", margins=(18, 18, 16, 18))
    return p


def run(sample=False):
    out = [sales(sample), purchases(sample), contacts(), products(), purchase_orders(), journal(sample)]
    for t in TAX:
        if t["model"] == "303":
            out.append(m303(t))
            if sample:
                break
    return len(out)
