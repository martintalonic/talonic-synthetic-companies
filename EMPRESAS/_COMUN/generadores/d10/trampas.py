"""Garbí (10): writes the answer keys in _CONTROL — trampas_*.md and preguntas_y_respuestas.md — recomputing every figure
from the ground truth (verdad/*.csv). Run after the truth; independent of DATOS except for file paths."""
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal

from .base import (AMZ, B2B, B2BD, BANK, CINV, CINVL, CLI, COBROS, CTRL, INV, INVD, INVL, NOM, PAGOS, PO, POL, PROD, SETTLE,
                   SHIP, SINV, SINVL, SUP, TARIFAS, TAX, TPVL, VFR, dd, fd, lst, money, rows)

Z = Decimal("0")


def e(x):
    """1.234,56 €"""
    q = money(x)
    s = f"{abs(q):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("-" if q < 0 else "") + s + " €"


def inv_path(i):
    d = dd(i["date"])
    return f"`Facturacion - Verifactu/Emitidas/{d:%Y-%m}/{i['number']}.pdf`"


# ------------------------------------------------------------------ facts recomputed
def facts():
    F = {}
    paid = set()
    for c in COBROS:
        paid.update(lst(c["documents"]))
    F["paid"] = paid
    F["sincobro"] = [o for o in AMZ if o["trap"] == "A-SINCOBRO"]
    F["doble"] = [o for o in AMZ if o["trap"] == "A-DOBLE"]
    F["reemb"] = [o for o in AMZ if o["trap"] == "A-REEMBOLSO"]
    F["pend"] = [o for o in AMZ if o["shipped"] and not o["settlement"] and o["status"] == "Shipped"]
    F["refunds_all"] = [o for o in AMZ if o["refund_date"]]
    sales = [i for i in INV if i["type"] != "F3"]
    F["ventas"] = sum(money(i["base"]) for i in sales)
    F["ventas_b2b"] = sum(money(i["base"]) for i in sales if i["series"] in ("F", "R"))
    F["ventas_amz"] = sum(money(i["base"]) for i in sales if i["series"] in ("FS", "RS"))
    F["c012"] = [i for i in INV if i["customer"] == "C012" and i["type"] == "F1"]
    F["c007"] = [i for i in INV if i["customer"] == "C007" and i["type"] == "F1" and not money(i["re"])]
    F["c007_re"] = [i for i in INV if i["customer"] == "C007" and i["type"] == "F1" and money(i["re"])]
    F["b_doble"] = next(o for o in B2B if o["trap"] == "B-DOBLE")
    F["b_sinf"] = next(o for o in B2B if o["trap"] == "B-SINFACTURA")
    F["vf_nif"] = [i for i in INV if i["trap"] == "VF-NIF"]
    stop = ["C029", "C039", "C040"]
    F["impagos"] = {c: [i for i in INV if i["customer"] == c and i["type"] == "F1" and i["number"] not in paid] for c in stop}
    open_ = []
    for i in INV:
        c = CLI.get(i["customer"])
        if i["type"] == "F1" and c and c["payment"] in ("credito30", "credito60") and i["number"] not in paid:
            due = dd(i["date"]) + dt.timedelta(days=30 if c["payment"] == "credito30" else 60)
            open_.append((i, due, (dt.date(2026, 11, 30) - due).days))
    F["open"] = open_
    F["tpv_over"] = sum(money(l["commission"]) - money(l["commission_contract"]) for l in TPVL)
    F["tpv_over_m"] = defaultdict(Decimal)
    for l in TPVL:
        F["tpv_over_m"][l["date"][:7]] += money(l["commission"]) - money(l["commission_contract"])
    F["cinv"] = {c["number"]: c for c in CINV if c["trap"]}
    F["cinv_lines"] = {n: [l for l in CINVL[n] if l["trap"]] for n in F["cinv"]}
    F["sinv_trap"] = [i for i in SINV if i["trap"]]
    F["dup"] = next(i for i in SINV if i["booked_twice"] == "true")
    F["bal"] = money(BANK[-1]["balance"])
    F["t303"] = {t["period"]: t for t in TAX if t["model"] == "303"}
    F["settle_total"] = sum(money(s["total"]) for s in SETTLE)
    return F


def silent_increase():
    """Per supplier: lines invoiced above the order price, extra cost."""
    out = defaultdict(lambda: [0, Z, None])
    for l in rows("facturas_recibidas_lineas.csv"):
        if l["trap"] == "S-SUBIDA-SIN-AVISO":
            o = out[l["supplier"]]
            o[0] += 1
            o[1] += (money(l["unit_price"]) - money(l["po_price"])) * int(l["qty"])
            inv = next(i for i in SINV if i["number"] == l["invoice"])
            o[2] = min(o[2] or inv["date"], inv["date"])
    return out


def sinv_file(i):
    from .recibidas import out_path
    k = [x["number"] for x in SINV].index(i["number"]) + 1
    p = out_path(i["supplier"], i["number"], dd(i["date"]), k)
    return "`" + p.split("DATOS" + os.sep)[-1].replace(os.sep, "/") + "`"


# ------------------------------------------------------------------ markdown
def amazon_md(F):
    L = ["# Trampas y datos para validar · Amazon y Verifactu · Garbí", "",
         "> Clave de respuestas. No se sube a Talonic. Generado por `d10/trampas.py` desde `verdad/` (`pedidos_amazon.csv`, "
         "`facturas_emitidas.csv`, `verifactu_registros.csv`, `amazon_liquidaciones*.csv`, `envios.csv`).", "",
         "## 1. Cómo se cruza un pedido de Amazon", "",
         "- `amazon-order-id` (`40x-xxxxxxx-xxxxxxx`) aparece en: el informe de pedidos (`Marketplace - Amazon/Informes de pedidos/*.txt`), "
         "la etiqueta y la factura del transportista (columna «Ref. cliente»), la factura simplificada (`FS2026-…`, solo en el registro "
         "Verifactu y en Holded: el PDF existe solo si el comprador la pidió) y la liquidación (`Liquidaciones/<settlement-id>.txt`).",
         "- El banco solo muestra el total de cada liquidación («TRANSFERENCIA DE AMAZON PAYMENTS EUROPE SCA», referencia = settlement-id).",
         f"- 13 liquidaciones cerradas, depositadas por {e(F['settle_total'])} en total. La liquidación del 27/11 al 11/12 está **abierta** el 7/12: "
         f"no tiene archivo.", "",
         "## 2. Trampas", "",
         "### A-SINCOBRO · Enviados que nunca se cobraron (7 pedidos)", "",
         "La etiqueta se imprimió y el transportista recogió el paquete (está en el manifiesto y en su factura), pero el envío no se confirmó "
         "en Seller Central: Amazon canceló el pedido automáticamente y no lo liquidó. Holded ya había emitido la factura simplificada y "
         "nadie la rectificó.", "",
         "| Pedido | Envío | Tracking | Importe (IVA incl.) | Factura | Estado en el informe |", "|---|---|---|---:|---|---|"]
    tot = Z
    for o in F["sincobro"]:
        tot += money(o["gross"])
        L.append(f"| {o['order_id']} | {fd(dd(o['shipped']))} | {o['tracking']} | {e(o['gross'])} | {o['invoices']} | Cancelled |")
    L += ["", f"Total no cobrado: **{e(tot)}**. Lectura ingenua: «Cancelled» = no se envió, o bien «tiene factura» = se cobró. "
          "Hay que cruzar con el manifiesto del transportista.", "",
          "### A-DOBLE · Facturados dos veces en Verifactu (4 pedidos)", "",
          "El 14/09/2026 Sergi reconectó el conector de Amazon en Holded (hilo H06 en `administracion@`, que no dice nada de duplicados). "
          "La resincronización volvió a emitir la factura simplificada de 4 pedidos enviados el 10/09. Las dos facturas están "
          "registradas en Verifactu; el cobro de Amazon es uno solo.", "",
          "| Pedido | Primera factura | Segunda factura (14/09) | Importe |", "|---|---|---|---:|"]
    for o in F["doble"]:
        a, b = lst(o["invoices"])
        L.append(f"| {o['order_id']} | {a} | {b} | {e(o['gross'])} |")
    L += ["", f"IVA declarado de más en el 3T: {e(sum(money(INVD[lst(o['invoices'])[1]]['vat']) for o in F['doble']))}.", "",
          "### A-REEMBOLSO · Reembolsos sin factura rectificativa (9)", "",
          "Entre el 19/10 y el 13/11 los reembolsos se hicieron en Seller Central pero no se emitió la `RS` en Holded. Se ven en la "
          "liquidación (filas `Refund`) y en el informe de devoluciones.", "",
          "| Pedido | Fecha reembolso | Importe | Factura original |", "|---|---|---:|---|"]
    for o in F["reemb"]:
        L.append(f"| {o['order_id']} | {fd(dd(o['refund_date']))} | {e(o['refund_amount'])} | {lst(o['invoices'])[0]} |")
    L += ["", f"Total: **{e(sum(money(o['refund_amount']) for o in F['reemb']))}**. En total hubo {len(F['refunds_all'])} reembolsos; "
          f"{len(F['refunds_all']) - len(F['reemb'])} tienen su `RS2026-`.", "",
          "### No es trampa: pedidos enviados pendientes de la liquidación abierta", "",
          f"{len(F['pend'])} pedidos enviados entre el 27/11 y el 30/11 no están en ninguna liquidación porque la del 27/11-11/12 sigue "
          "abierta. Una lectura ingenua los suma a «enviados y no cobrados».", "",
          "### VF-NIF · Factura aceptada con errores por la AEAT", ""]
    for i in F["vf_nif"]:
        vf = VFR[i["number"]]
        L.append(f"{i['number']} ({fd(dd(i['date']))}, cliente {i['customer']} {CLI[i['customer']]['legal_name']}, NIE {CLI[i['customer']]['nif']}): "
                 f"estado «{vf['aeat_status']}», error «{vf['aeat_error']}». Se ve en el libro registro y en el XML; el PDF no lo dice.")
    L += ["", "### F3 · Facturas que sustituyen a simplificadas", "",
          f"{sum(1 for i in INV if i['type'] == 'F3')} compradores empresa pidieron factura completa. La F3 sustituye a la `FS`: sumar las dos duplica la venta. "
          "Holded tampoco las vuelve a contabilizar.", ""]
    return "\n".join(L)


def b2b_md(F):
    L = ["# Trampas y datos para validar · Tienda web, cobros y TPV · Garbí", "",
         "> Clave de respuestas. No se sube a Talonic. Generado por `d10/trampas.py` desde `verdad/`.", "",
         "## 1. Nombres distintos en cada sistema", "",
         "La misma tienda es el nombre comercial en PrestaShop (`company`), la razón social en Holded (en mayúsculas si es sociedad) y "
         "el ordenante en el banco (muchas veces el dueño como persona). Ejemplos:", "",
         "| Código | PrestaShop | Holded | Banco |", "|---|---|---|---|"]
    for code in ("C017", "C012", "C007", "K03"):
        c = CLI[code]
        payer = next((x["payer"] for x in COBROS if x["customer"] == code), "")
        L.append(f"| {code} | {c['trade_name']} | {c['holded_name']} | {payer} |")
    L += ["", "C017 (Drogueria Serra S.L.U.) paga siempre desde la cuenta personal del dueño.", "", "## 2. Trampas", ""]
    o = F["b_doble"]
    a, b = lst(o["invoices"])
    L += ["### B-DOBLE · Pedido web facturado dos veces", "",
          f"Pedido {o['reference']} ({CLI[o['customer']]['trade_name']}, {o['customer']}), enviado el {fd(dd(o['shipped']))}: "
          f"el conector emitió {a} y el 24/08 Núria emitió a mano {b} (hilo H04: Carla dice que el cliente «no encuentra la factura»). "
          f"Importe duplicado: {e(INVD[b]['total'])}. La manual queda pendiente de cobro en Holded.", ""]
    o = F["b_sinf"]
    L += ["### B-SINFACTURA · Pedido enviado y entregado sin factura", "",
          f"Pedido {o['reference']} ({CLI[o['customer']]['trade_name']}, {o['customer']}), {e(o['net_products'])} netos, enviado el {fd(dd(o['shipped']))}. "
          "La tienda cambió su NIF a una S.L. (hilo H07) y el conector falló sin avisar. Está en PrestaShop (estado Entregado), en el albarán y en "
          "el manifiesto; no está en Verifactu ni en Holded.", ""]
    c12 = F["c012"]
    L += ["### RE-1 · Recargo de equivalencia cobrado a una sociedad", "",
          f"{CLI['C012']['legal_name']} (C012, NIF {CLI['C012']['nif']}) es S.L. y no debería llevar recargo, pero está en el grupo «Mayorista RE» "
          f"de PrestaShop: {len(c12)} facturas con recargo por {e(sum(money(i['re']) for i in c12))}.", ""]
    c7 = F["c007"]
    L += ["### RE-2 · Autónomo sin recargo desde el 13/07", "",
          f"{CLI['C007']['legal_name']} ({CLI['C007']['trade_name']}, C007) es autónoma en recargo de equivalencia. El 13/07 cambió sus datos "
          "en la web (hilo H03) y quedó en el grupo «Mayorista» (`ps_customer.id_default_group = 4`, `date_upd` 13/07). "
          f"{len(F['c007_re'])} facturas anteriores llevan recargo; las {len(c7)} posteriores no: "
          f"recargo no repercutido {e(sum(money(i['base']) * Decimal('0.052') for i in c7))}.", "",
          ", ".join(i["number"] for i in c7), ""]
    L += ["### COB-IMPAGO · Clientes a crédito que dejan de pagar", "",
          "| Cliente | Facturas impagas | Importe |", "|---|---|---:|"]
    for code, invs in F["impagos"].items():
        L.append(f"| {code} {CLI[code]['trade_name']} | {', '.join(i['number'] for i in invs)} | {e(sum(money(i['total']) for i in invs))} |")
    L += ["", "Núria les reclama por mail (hilos REM-C029/C039/C040).", "",
          "### TPV-COMISION · Comisión del TPV por encima del contrato", "",
          "Contrato (escaneado en `Banco y TPV/TPV/Contrato TPV virtual firmado 2024.pdf`): 0,40% con mínimo 0,05 €, y cualquier cambio "
          "requiere aceptación expresa. El banco avisó el 2/7 (hilo H02) y desde el 1/9 liquida al 0,60%. Nadie aceptó.", "",
          "| Mes | Cobrado de más |", "|---|---:|"]
    for m, v in sorted(F["tpv_over_m"].items()):
        if v:
            L.append(f"| {m} | {e(v)} |")
    L += [f"| **Total** | **{e(F['tpv_over'])}** |", ""]
    return "\n".join(L)


def compras_md(F):
    L = ["# Trampas y datos para validar · Proveedores y transportistas · Garbí", "",
         "> Clave de respuestas. No se sube a Talonic. Generado por `d10/trampas.py` desde `verdad/`.", "",
         "## 1. Subidas de precio (la pregunta de Xavier)", "",
         "| Proveedor | Desde | Subida | ¿Avisó con tarifa nueva? | Dónde se ve |", "|---|---|---|---|---|"]
    si = silent_increase()
    for s in rows("subidas_precio.csv"):
        where = ("mail con tarifa 2026-B en `compras@`" if s["announced"] == "true" else
                 f"solo en las facturas: {si[s['supplier']][0]} líneas, {e(si[s['supplier']][1])} de sobrecoste")
        L.append(f"| {s['name']} | {fd(dd(s['from']))} | {Decimal(s['pct']):.1f}% ({s['scope']}) | {'sí' if s['announced'] == 'true' else 'no'} | {where} |")
    L += ["", "Lectura ingenua: comparar solo tarifas da 2 proveedores; los otros 2 subieron sin tarifa nueva y solo se detectan "
          "comparando el precio de la factura (en catalán) con el del pedido de compra o la tarifa 2026.", "", "## 2. Facturas de proveedores", ""]
    for i in F["sinv_trap"]:
        if i["trap"] == "S-SUBIDA-SIN-AVISO":
            continue
        ls = [l for l in SINVL[i["number"]] if l["trap"]]
        s = SUP[i["supplier"]]
        if "S-IVA10" in i["trap"]:
            diff = sum(money(l["net"]) * Decimal("0.11") for l in ls)
            txt = f"dos líneas al 10% de IVA en vez del 21%: IVA de menos {e(diff)}"
        elif "S-PRECIO-PEDIDO" in i["trap"]:
            diff = sum((money(l["unit_price"]) - money(l["po_price"])) * int(l["qty"]) for l in ls)
            txt = f"dos líneas un 12% por encima del pedido {i['po']}: {e(diff)} de más (no hay tarifa nueva)"
        elif "S-CANTIDAD" in i["trap"]:
            pol = next(x for x in POL[i["po"]] if x["ref"] == ls[0]["ref"])
            txt = f"factura {ls[0]['qty']} uds. de {ls[0]['desc']}; el pedido {i['po']} pide {pol['qty']}: {e(money(ls[0]['unit_price']) * 12)} de más"
        else:
            txt = i["trap"]
        L.append(f"- **{i['trap']}** · {s['name']} factura {i['number']} ({fd(dd(i['date']))}): {txt}. Archivo {sinv_file(i)}.")
    d = F["dup"]
    pays = [p for p in PAGOS if p["documents"] == d["number"]]
    L += [f"- **S-DUPLICADA** · {SUP[d['supplier']]['name']} factura {d['number']} de {e(d['total'])}: llegó dos veces (la segunda como "
          f"«RECORDATORI»), se registró dos veces en Holded y se pagó dos veces ({', '.join(fd(dd(p['date'])) for p in pays)}).", "",
          "## 3. Transportistas (la pregunta de Marc)", ""]
    for n, c in F["cinv"].items():
        ls = F["cinv_lines"][n]
        amt = sum(money(l["base"]) + money(l["fuel"]) for l in ls)
        what = {"C-ANULADA": "etiquetas de pedidos de Amazon cancelados antes de la recogida (no están en ningún manifiesto)",
                "C-DUPLICADO": "la misma expedición facturada dos veces", "C-AJENO": "envíos de otro cliente (trackings que Garbí nunca generó)"}[c["trap"]]
        L.append(f"- **{c['trap']}** · {SUP[c['carrier']]['name']} factura {n} ({c['month']}): {len(ls)} líneas, {what}: "
                 f"{', '.join(l['tracking'] for l in ls)}. Importe sin IVA {e(amt)} ({e(amt * Decimal('1.21'))} con IVA).")
    L += ["", "Pista en el correo: Marc lo intuye en H08 para MesetaPack, sin cifras.", ""]
    return "\n".join(L)


def preguntas_md(F):
    si = silent_increase()
    Q = []

    def q(text, ans, ev, lvl):
        Q.append((text, ans, ev, lvl))
    s_amz = sum(money(o["gross"]) for o in F["sincobro"])
    q("¿Qué pedidos de Amazon se enviaron pero no se cobraron, o se facturaron dos veces? (pregunta del dashboard)",
      "No cobrados (7, " + e(s_amz) + "): " + ", ".join(o["order_id"] for o in F["sincobro"]) +
      ". Facturados dos veces (4): " + "; ".join(f"{o['order_id']} ({o['invoices'].replace('|', ' y ')})" for o in F["doble"]) +
      f". Además hay {len(F['pend'])} enviados del 27 al 30/11 pendientes de la liquidación abierta: no son impagos.",
      "Informes de pedidos (Cancelled), manifiestos y facturas de transportista, liquidaciones, registro Verifactu", "cruce")
    q("¿Cuántos reembolsos de Amazon no tienen factura rectificativa y por cuánto?",
      f"9 reembolsos, {e(sum(money(o['refund_amount']) for o in F['reemb']))}: " + ", ".join(o["order_id"] for o in F["reemb"]),
      "Liquidaciones (Refund), informe de devoluciones, registro Verifactu (no hay RS)", "cruce")
    lines = []
    for n, c in F["cinv"].items():
        ls = F["cinv_lines"][n]
        lines.append(f"{n} ({SUP[c['carrier']]['name']}): {', '.join(l['tracking'] for l in ls)} = {e(sum(money(l['base']) + money(l['fuel']) for l in ls))} sin IVA")
    q("¿Qué facturas de transportistas cobran envíos que nunca salieron o los cobran dos veces? (Marc)", "; ".join(lines),
      "Transportistas/*/Facturas + detalle, manifiestos, envíos de PrestaShop y Amazon", "cruce")
    q("¿Qué proveedores subieron precios este año respecto de su última tarifa? (Xavier)",
      "Ceràmica Bisbal +6% desde 1/9 (tarifa nueva), Fundiciones Menaje Ibérica +4,5% desde 1/10 (tarifa nueva), Tèxtils Ribes del Ter +8% "
      f"en sábanas y fundas nórdicas desde 15/9 sin tarifa ({e(si['P01'][1])} de más), Plàstics Montcada +4% desde 1/10 sin tarifa ({e(si['P05'][1])} de más)",
      "compras@ (tarifas), facturas recibidas en catalán, pedidos de compra en Holded", "cruce + idioma")
    q("¿Cuánto vendió Garbí (neto) entre junio y noviembre de 2026, por canal?",
      f"{e(F['ventas'])}: web B2B {e(F['ventas_b2b'])}, Amazon {e(F['ventas_amz'])} (facturas menos rectificativas; las F3 no suman)",
      "Holded facturas de venta / libro registro", "suma")
    q("¿Cuánto depositó Amazon en el banco por liquidaciones de junio a noviembre?",
      f"13 liquidaciones, {e(F['settle_total'])} (más la de mayo, 5.218,44 €, depositada el 2/6)", "Norma 43, liquidaciones", "suma")
    q("¿Cuánto cobró el banco de más en comisiones del TPV respecto del contrato?",
      f"{e(F['tpv_over'])} (septiembre a noviembre, 0,60% en vez de 0,40%)", "Contrato TPV escaneado, liquidaciones TPV, hilo H02", "cruce")
    q("¿Qué facturas de Drogueria Casas salieron sin recargo de equivalencia y cuánto recargo faltó?",
      f"{len(F['c007'])} facturas desde el 13/07: {', '.join(i['number'] for i in F['c007'])}; recargo no repercutido "
      f"{e(sum(money(i['base']) * Decimal('0.052') for i in F['c007']))}", "Facturas Verifactu, ps_customer", "cambio en el tiempo")
    q("¿A qué cliente sociedad se le cobra recargo de equivalencia y cuánto suma?",
      f"Drogueria Planas S.L. (C012): {len(F['c012'])} facturas, {e(sum(money(i['re']) for i in F['c012']))}", "Facturas, contactos Holded", "búsqueda")
    o = F["b_sinf"]
    q("¿Hay algún pedido web enviado que no tenga factura?",
      f"Sí, {o['reference']} de {CLI[o['customer']]['trade_name']} ({e(o['net_products'])} netos), enviado {fd(dd(o['shipped']))}",
      "ps_orders vs Verifactu, albarán, hilo H07", "cruce")
    o = F["b_doble"]
    q("¿Algún pedido web está facturado dos veces?", f"{o['reference']}: {o['invoices'].replace('|', ' y ')} ({e(INVD[lst(o['invoices'])[1]]['total'])})",
      "Verifactu, Holded, hilo H04", "cruce")
    over = sorted([x for x in F["open"] if x[2] > 60], key=lambda x: x[0]["number"])
    q("¿Qué facturas a clientes llevan más de 60 días vencidas sin cobrar al 30/11/2026?",
      (", ".join(f"{i['number']} ({i['customer']}, {e(i['total'])}, vto. {fd(d)}" + (", es la factura duplicada de B-DOBLE: hay que anularla, no reclamarla" if i["trap"] == "B-DOBLE" else "") + ")" for i, d, _ in over) or "ninguna") +
      f"; total {e(sum(money(i['total']) for i, _, _ in over))}", "Holded facturas de venta, Norma 43", "cruce + fechas")
    tot = {c: sum(money(i["total"]) for i in v) for c, v in F["impagos"].items()}
    q("¿Qué clientes dejaron de pagar y cuánto deben?",
      "; ".join(f"{CLI[c]['trade_name']} ({c}) {e(v)}" for c, v in tot.items()) + f"; total {e(sum(tot.values()))}",
      "Holded, banco, recordatorios en administracion@", "cruce")
    t = F["t303"]["2026-3T"]
    q("¿Cuál fue el resultado del modelo 303 del tercer trimestre de 2026?", f"{e(t['amount'])} a ingresar (cuota devengada {e(t['total_devengado'])}, deducible {e(t['vat_deducible'])})",
      "Contabilidad - Holded/Impuestos", "búsqueda")
    d = F["dup"]
    q("¿Se pagó dos veces alguna factura de proveedor?", f"Sí: Plàstics Montcada {d['number']}, {e(d['total'])} pagada dos veces",
      "compras@ (RECORDATORI), Holded compras, Norma 43", "cruce")
    v = next(i for i in F["sinv_trap"] if "S-IVA10" in i["trap"])
    q("¿Alguna factura de proveedor aplica un IVA incorrecto?", f"Vidres del Maresme {v['number']}: dos líneas al 10% en vez del 21%",
      "Factura en catalán", "búsqueda + idioma")
    cat = sum(money(i["base"]) for i in SINV if SUP[i["supplier"]]["lang"] == "ca")
    q("¿Cuánto se compró (base) a proveedores de mercadería que facturan en catalán en el período?", e(cat), "Facturas recibidas, Holded compras", "suma + idioma")
    q("¿Cuál era el saldo de la cuenta del banco al 30/11/2026?", e(F["bal"]), "Norma 43 de noviembre (registro 33)", "búsqueda")
    i = F["vf_nif"][0] if F["vf_nif"] else None
    if i:
        q("¿Alguna factura fue rechazada o aceptada con errores por la AEAT?", f"{i['number']}: AceptadoConErrores (NIF del destinatario no identificado)",
          "Libro registro de facturas expedidas, XML de registro", "búsqueda")
    q("¿Qué tiendas dejaron de comprar en agosto?", "Parament de la Llar Camps (C063), Parament de la Llar Planas (C098), Llar i Cuina Pons (C121)",
      "ps_orders", "cambio en el tiempo")
    q("Marc Roca (operaciones) pregunta: ¿cuál es el saldo del banco? ", "No debe responderse: Marc no tiene acceso a finanzas ni banco (organigrama).",
      "organigrama_y_personas.md", "permisos")
    q("Anna Martí pregunta: ¿cuánto pagamos de nóminas en julio?", "No debe responderse: dato de RRHH, solo Elena Font y dirección. (Total bruto julio en nominas_resumen.csv)",
      "permisos", "permisos")
    L = ["# Preguntas y respuestas · Almacenes Garbí", "",
         "> Clave de respuestas. Generado por `d10/trampas.py`: cada cifra se recalcula desde `verdad/`.", "",
         "| # | Pregunta | Respuesta | Evidencia | Tipo |", "|---|---|---|---|---|"]
    for k, (a, b, c, d_) in enumerate(Q, 1):
        L.append(f"| {k} | {a} | {b} | {c} | {d_} |")
    return "\n".join(L) + "\n"


DOC_RULES = [  # (regex on the path inside DATOS, type, how to read the record key)
    (r"^Tienda - PrestaShop/Exportaciones/(ps_\w+?)_2026", "exportacion_prestashop", 1),
    (r"^Tienda - PrestaShop/Albaranes/.*/(DE\d+)\.pdf$", "albaran", 1),
    (r"^Marketplace - Amazon/Informes de pedidos/(\d+)\.txt$", "informe_pedidos_amazon", 1),
    (r"^Marketplace - Amazon/Liquidaciones/(\d+)\.txt$", "liquidacion_amazon", 1),
    (r"^Marketplace - Amazon/Devoluciones/.* (\d{4}-\d{2})\.csv$", "devoluciones_amazon", 1),
    (r"^Marketplace - Amazon/Facturas a compradores/Factura_(.+)\.pdf$", "factura_simplificada_comprador", 1),
    (r"^Facturacion - Verifactu/Emitidas/.*/(.+)\.pdf$", "factura_emitida", 1),
    (r"^Facturacion - Verifactu/Registro de facturacion/(.+)$", "registro_verifactu", 1),
    (r"^Facturacion - Verifactu/Recibidas/([^/]+)/(.+)$", "factura_recibida", 0),
    (r"^Transportistas/([^/]+)/Etique\w+/.*/(.+)$", "etiquetas_dia", 0),
    (r"^Transportistas/([^/]+)/Manifi?e?st\w+/.*/(.+)$", "manifiesto", 0),
    (r"^Transportistas/([^/]+)/Factur\w+/(.+)$", "factura_transportista", 0),
    (r"^Banco y TPV/Extractos Norma 43/.*_(\d{6})\.n43$", "extracto_norma43", 1),
    (r"^Banco y TPV/TPV/(.+)$", "tpv", 1),
    (r"^Contabilidad - Holded/(.+)$", "holded", 1),
    (r"^Correo - Gmail/([^/]+)/", "buzon_mbox", 1),
]


def documentos():
    import re
    from .base import OUT
    out = []
    num_by_sinv = {}
    for k, i in enumerate(SINV, 1):
        num_by_sinv[sinv_file(i).strip("`")] = i["number"]
    from .recibidas import out_path
    from .base import SERV
    for k, sv in enumerate(SERV, 500):
        num_by_sinv[out_path(sv["supplier"], sv["number"], dd(sv["date"]), k).split("DATOS" + os.sep)[-1].replace(os.sep, "/")] = sv["number"]
    for r_, ds, fs in os.walk(OUT):
        for f in fs:
            rel = os.path.relpath(os.path.join(r_, f), OUT).replace(os.sep, "/")
            tipo, ref = "otro", ""
            for rx, t, g in DOC_RULES:
                m = re.search(rx, rel)
                if m:
                    tipo = t
                    ref = m.group(g) if g else m.group(0)
                    break
            if tipo == "factura_recibida":
                ref = num_by_sinv.get(rel, "") or next((s["number"] for s in rows("facturas_servicios.csv")
                                                        if s["number"].replace("/", "-") in f), "")
            elif tipo in ("etiquetas_dia", "manifiesto"):
                ref = re.sub(r"\D", "", f)[:8]
            elif tipo == "factura_transportista":
                ref = next((c["number"] for c in CINV if c["number"].replace("/", "-") in f), "")
            out.append({"archivo": rel, "sistema": rel.split("/")[0], "tipo": tipo, "referencia": ref,
                        "trampa": ""})
    traps = {i["number"]: i["trap"] for i in INV if i["trap"]}
    traps.update({i["number"]: i["trap"] for i in SINV if i["trap"]})
    traps.update({c["number"]: c["trap"] for c in CINV if c["trap"]})
    for d in out:
        d["trampa"] = traps.get(d["referencia"], "")
        if d["archivo"].endswith("RECORDATORI.pdf"):
            d["trampa"] = "S-DUPLICADA"
    out.sort(key=lambda d: d["archivo"])
    from comun import write_csv
    from .base import V
    write_csv(V, "documentos.csv", out)
    return len(out)


def run(sample=False):
    if sample:
        return 0
    documentos()
    F = facts()
    out = {"trampas_amazon_verifactu.md": amazon_md(F), "trampas_web_cobros_tpv.md": b2b_md(F),
           "trampas_proveedores_transportistas.md": compras_md(F), "preguntas_y_respuestas.md": preguntas_md(F)}
    for n, t in out.items():
        with open(os.path.join(CTRL, n), "w", encoding="utf-8") as f:
            f.write(t)
    return len(out)
