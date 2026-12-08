"""Lindqvist Ibérica S.L.: only PDFs. Every month Carmen Ruiz collects the close pack (the gestoría's trial balance,
the SII VAT books, the bank statements of two banks, the ledger of the group accounts, Modelo 303 and 349, the scanned
intercompany invoices with Spain's entry stamp) and drops it in the shared folder; she also emails most of it."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal

from reportlab.lib import colors

from .base import D, V, CO, CUST, SUPP, IC, IC_LINES, Out, F_ES, n_es, d_es, q, Z, START, END, PERIOD, MESES, reg, ic_name, R
from . import ledger as L
from . import fakturor

S = D.styles(7.6, "Helvetica")
GESTORIA = "Turia Assessors, S.L.P. · Gran Via Marqués del Túria 49, 46005 València"
ES_IC = {"SE": "40300001", "DE": "40300002", "NG": "40300003"}
VAL_MES = ["", "gener", "febrer", "març", "abril", "maig", "juny", "juliol", "agost", "setembre", "octubre", "novembre", "desembre"]

# what Carmen had sent for the November close by 7 Dec 2026 (persona B's question)
NOV_SENT = {"sumas", "emitidas", "levante"}


def folder(y, m, *p):
    return Out.p(F_ES, "Documentación enviada (PDF)", f"{y}-{m:02d} Cierre {MESES[m]}", *p)


def _hdr(title, sub):
    return [D.P(CO["ES"]["name"] + " · NIF " + CO["ES"]["nif"], "b", S), D.P(title, "h1", S), D.P(sub, "s", S), D.Spacer(1, 5)]


def _gestoria_foot(canv, doc):
    canv.saveState()
    canv.setFont("Helvetica", 6)
    canv.setFillColor(colors.HexColor("#555555"))
    canv.drawString(18 * D.mm, 12 * D.mm, D.safe(f"Elaborado por {GESTORIA} · Ejercicio 01/06/2026 - 31/05/2027"))
    canv.restoreState()


def _sub(l, v):
    """Subaccount as the gestoría keeps it: one per customer, supplier and group company."""
    a = l["account"]
    if a == "43000000":
        return l["cp"] or v["cp"], CUST[("ES", l["cp"] or v["cp"])]["name"]
    if a == "40000000":
        cp = l["cp"] or v["cp"]
        return cp, SUPP[("ES", cp)]["name"]
    if a == "40300000":
        return ES_IC[l["partner"]], ic_name(l["partner"])
    return a, V.ACCOUNT["ES"][a][0]


def sumas_saldos(y, m):
    me = V.month_end(y, m)
    acc = defaultdict(lambda: [Z, Z, Z, ""])   # opening, debit, credit, name
    for v in V.VOUCHERS:
        if v["company"] != "ES" or v["date"] > me or v["src"] == "YE":
            continue
        for l in v["lines"]:
            sub, nm = _sub(l, v)
            a = acc[sub]
            a[3] = nm
            if v["date"] < dt.date(y, m, 1):
                if L.is_pl("ES", l["account"]) and v["date"] < START:
                    continue
                a[0] += l["amount"]
            elif l["amount"] > 0:
                a[1] += l["amount"]
            else:
                a[2] -= l["amount"]
    rows = [["Cuenta", "Descripción", "Saldo anterior", "Debe", "Haber", "Saldo"]]
    tot = [Z, Z, Z, Z]
    for k in sorted(acc):
        o, d_, h, nm = acc[k]
        s = o + d_ - h
        if not (o or d_ or h):
            continue
        rows.append([k, nm[:46], n_es(o), n_es(d_), n_es(h), n_es(s)])
        tot = [tot[0] + o, tot[1] + d_, tot[2] + h, tot[3] + s]
    rows.append(["", "TOTALES", n_es(tot[0]), n_es(tot[1]), n_es(tot[2]), n_es(tot[3])])
    prov = " (PROVISIONAL)" if (y, m) == (2026, 11) else ""
    st = _hdr("Balance de sumas y saldos" + prov, f"Periodo {d_es(dt.date(y, m, 1))} a {d_es(me)} · Nivel: subcuentas · Fecha de emisión "
              f"{d_es(V.next_bd(dt.date(*V.add_months(y, m, 1), 4), 'ES')) if (y, m) != (2026, 11) else '04/12/2026'}") + \
        [D.table(rows, [20 * D.mm, 62 * D.mm, 24 * D.mm, 24 * D.mm, 24 * D.mm, 24 * D.mm], right=(2, 3, 4, 5), font_size=6.8, S=S, zebra=True, bold_rows=(-1,))]
    p = folder(y, m, f"Sumas y saldos {MESES[m]} {y}{' provisional' if prov else ''}.pdf")
    D.build_pdf(p, st, title="Sumas y saldos", author="Turia Assessors S.L.P.", creator="Contabilidad gestoría", on_page=_gestoria_foot,
                page_numbers="Página {p} de {n}", margins=(16, 14, 16, 18))
    return reg(p, "es_sumas_saldos", "ES", date=me)


def libro_emitidas(y, m):
    me = V.month_end(y, m)
    rows = [["N.º", "Fecha exp.", "Serie-número", "NIF destinatario", "Nombre o razón social", "Base imponible", "Tipo", "Cuota IVA", "Total", "Clave"]]
    tb = tv = Z
    k = 0
    for s in sorted([s for s in V.SALES if s["company"] == "ES" and V.ym(s["date"]) == (y, m)], key=lambda s: (s["date"], s["number"])):
        c = CUST[("ES", s["customer"])]
        k += 1
        rows.append([str(k), d_es(s["date"]), s["number"], c["vat"][2:] if c["country"] == "ES" else c["vat"], c["name"][:34], n_es(s["net"]),
                     "21%" if s["vat"] else "0%", n_es(s["vat"]), n_es(s["total"]), "01" if c["country"] == "ES" else "E5 (EIC)"])
        tb += s["net"]
        tv += s["vat"]
    rows.append(["", "", "", "", "TOTAL PERIODO", n_es(tb), "", n_es(tv), n_es(tb + tv), ""])
    st = _hdr("Libro registro de facturas expedidas (SII)", f"Periodo {MESES[m]} {y} · Consulta de registros presentados a la AEAT · "
              f"{k} registros") + [D.table(rows, [8 * D.mm, 15 * D.mm, 20 * D.mm, 21 * D.mm, 52 * D.mm, 20 * D.mm, 9 * D.mm, 17 * D.mm, 20 * D.mm, 12 * D.mm],
                                           right=(5, 7, 8), font_size=6.1, S=S, bold_rows=(-1,))]
    p = folder(y, m, f"Libro facturas emitidas {m:02d}-{y}.pdf")
    D.build_pdf(p, st, title="Libro registro facturas expedidas", author="AEAT SII", creator="Sede electrónica AEAT", page_numbers="Pág. {p}",
                margins=(10, 10, 14, 16))
    return reg(p, "es_libro_emitidas", "ES", date=me, note=f"{k} facturas, base {tb}")


def libro_recibidas(y, m):
    me = V.month_end(y, m)
    items = []
    for p in V.PURCH:
        if p["company"] == "ES" and V.ym(p["date"]) == (y, m):
            sp = SUPP[("ES", p["supplier"])]
            items.append((p["date"], p["date"], p["number"], sp["vat"][2:], sp["name"], p["net"], "21%", p["vat"], p["total"], "01", ""))
    for x in IC:
        if x["buyer"] != "ES":
            continue
        for bd, amt in x["buyer_books"]:
            if V.ym(bd) == (y, m):
                rate = "21%"
                cuota = q(amt * Decimal("0.21"))
                items.append((bd, x["date"], x["number"], CO[x["seller"]]["vat"], ic_name(x["seller"]), amt, rate, cuota, amt,
                              "09 (adq. intracom.)" if x["kind"] != "fee" else "09 (ISP serv.)", x["id"]))
    items.sort(key=lambda t: (t[0], t[2]))
    rows = [["N.º", "F. registro", "F. expedición", "N.º factura", "NIF emisor", "Nombre o razón social", "Base imponible", "Tipo", "Cuota deducible", "Total", "Clave"]]
    tb = tv = Z
    for k, t in enumerate(items, 1):
        rows.append([str(k), d_es(t[0]), d_es(t[1]), t[2], t[3], t[4][:30], n_es(t[5]), t[6], n_es(t[7]), n_es(t[8]), t[9]])
        tb += t[5]
        tv += t[7]
    rows.append(["", "", "", "", "", "TOTAL PERIODO", n_es(tb), "", n_es(tv), "", ""])
    st = _hdr("Libro registro de facturas recibidas (SII)", f"Periodo {MESES[m]} {y} · Consulta de registros presentados a la AEAT · {len(items)} registros") + \
        [D.table(rows, [7 * D.mm, 15 * D.mm, 15 * D.mm, 20 * D.mm, 21 * D.mm, 40 * D.mm, 19 * D.mm, 8 * D.mm, 17 * D.mm, 19 * D.mm, 16 * D.mm],
                 right=(6, 8, 9), font_size=6.0, S=S, bold_rows=(-1,))]
    p = folder(y, m, f"Libro facturas recibidas {m:02d}-{y}.pdf")
    D.build_pdf(p, st, title="Libro registro facturas recibidas", author="AEAT SII", creator="Sede electrónica AEAT", page_numbers="Pág. {p}",
                margins=(8, 8, 14, 16))
    return reg(p, "es_libro_recibidas", "ES", date=me, note=f"{len(items)} facturas")


def _statement_lines(acct, y, m):
    out = []
    for v in sorted(V.VOUCHERS, key=lambda v: (v["date"], v["order"], v.get("seq", 0))):
        if v["company"] != "ES" or V.ym(v["date"]) != (y, m):
            continue
        for l in v["lines"]:
            if l["account"] == acct:
                out.append((v["date"], v["text"], l["amount"], v))
    # SEPA collections arrive as one line per batch
    merged, batch = [], defaultdict(lambda: [Z, 0])
    for d, t, a, v in out:
        if v["src"] == "SALE_PAY" and t.startswith("Cobro remesa"):
            batch[d][0] += a
            batch[d][1] += 1
        else:
            merged.append((d, t, a, v))
    for d, (a, n) in batch.items():
        merged.append((d, f"REMESA SEPA CORE {d.strftime('%d%m')}-{n:03d} ({n} RECIBOS)", a, None))
    merged.sort(key=lambda t: (t[0], 0 if t[3] is None else 1, t[1]))
    return merged


def _bank_text(t, v):
    if v is None:
        return "ABONO " + t
    s = v["src"]
    up = t.upper()
    if s == "IC_PAY":
        return "TRANSF. EMITIDA A " + up.split("TRANSFERENCIA ")[-1].split(" FRA.")[0][:40] + " " + up.split("FRA. ")[-1]
    if s == "PURCH_PAY":
        return "TRANSFERENCIA " + up.replace("PAGO TRANSFERENCIA ", "")[:50]
    if s == "SALE_PAY":
        return "TRANSF. RECIBIDA " + CUST[("ES", v["cp"])]["name"].upper()[:34]
    if s == "DEVOLUCION":
        return "DEVOL. RECIBO SEPA " + CUST[("ES", v["cp"])]["name"].upper()[:30] + " (MD06)"
    if s == "REMESA":
        return "RECIBO SEPA " + CUST[("ES", v["cp"])]["name"].upper()[:30]
    return up[:60]


def extracto(bank, y, m):
    acct = "57200001" if bank == "levante" else "57200002"
    me = V.month_end(y, m)
    open_ = sum((l["amount"] for v in V.VOUCHERS if v["company"] == "ES" and v["date"] < dt.date(y, m, 1) for l in v["lines"] if l["account"] == acct), Z)
    lines = _statement_lines(acct, y, m)
    bal = open_
    if bank == "levante":
        rows = [["F. Operación", "F. Valor", "Concepto", "Importe", "Saldo"]]
        rows.append(["", "", "SALDO ANTERIOR", "", n_es(bal)])
        for d, t, a, v in lines:
            bal += a
            rows.append([d_es(d), d_es(d), _bank_text(t, v), n_es(a), n_es(bal)])
        st = [D.P("BANCO DE LEVANTE", "h1", S), D.P("Extracto de cuenta corriente", "h2", S),
              D.kv_table([("Titular", CO["ES"]["name"]), ("IBAN", CO["ES"]["iban"]), ("Periodo", f"{d_es(dt.date(y, m, 1))} - {d_es(me)}"),
                          ("Divisa", "EUR")], [30 * D.mm, 100 * D.mm], S=S), D.Spacer(1, 4),
              D.table(rows, [20 * D.mm, 20 * D.mm, 90 * D.mm, 24 * D.mm, 26 * D.mm], right=(3, 4), font_size=6.6, S=S),
              D.Spacer(1, 4), D.P(f"Saldo final a {d_es(me)}: {n_es(bal)} EUR", "b", S)]
        p = folder(y, m, f"Extracto Banco Levante {MESES[m]} {y}.pdf")
        creator = "Banco de Levante - Banca Empresas"
    else:
        rows = [["Data", "Concepte / Concepto", "Càrrec", "Abonament", "Saldo"]]
        for d, t, a, v in lines:
            bal += a
            rows.append([d_es(d), _bank_text(t, v), n_es(-a) if a < 0 else "", n_es(a) if a > 0 else "", n_es(bal)])
        st = [D.P("Caixa Turia", "h1", S), D.P(f"Extracte del compte / Extracto de cuenta · {VAL_MES[m]} {y}", "h2", S),
              D.P(f"{CO['ES']['name']} · {CO['ES']['iban2']} · Saldo inicial {n_es(open_)} EUR", "s", S), D.Spacer(1, 4),
              D.table(rows, [20 * D.mm, 94 * D.mm, 22 * D.mm, 22 * D.mm, 22 * D.mm], right=(2, 3, 4), font_size=6.8, S=S, zebra=True),
              D.Spacer(1, 4), D.P(f"Saldo final / Saldo final: {n_es(bal)} EUR", "b", S)]
        p = folder(y, m, f"Caixa Turia extracte {VAL_MES[m]} {y}.pdf")
        creator = "Caixa Turia Línia Empreses"
    D.build_pdf(p, st, title="Extracto", author=creator, creator=creator, page_numbers="{p}/{n}")
    return reg(p, "es_extracto_" + bank, "ES", date=me, note=f"saldo final {bal}")


def mayor_grupo(y, m):
    """Ledger of the group accounts (subaccounts 403000x, 1633, 662) for the month, as the gestoría prints it."""
    me = V.month_end(y, m)
    st = _hdr("Extracto de cuentas (mayor) – cuentas de empresas del grupo", f"Periodo {d_es(dt.date(y, m, 1))} a {d_es(me)}")
    for sub, nm, test in ((ES_IC["SE"], "Lindqvist Sverige AB", lambda l: l["account"] == "40300000" and l["partner"] == "SE"),
                          (ES_IC["DE"], "Lindqvist Deutschland GmbH", lambda l: l["account"] == "40300000" and l["partner"] == "DE"),
                          (ES_IC["NG"], "Lindqvist Nordic Group AB", lambda l: l["account"] == "40300000" and l["partner"] == "NG"),
                          ("16330000", "Préstamo Lindqvist Nordic Group AB", lambda l: l["account"] == "16330000")):
        open_ = -sum((l["amount"] for v in V.VOUCHERS if v["company"] == "ES" and v["date"] < dt.date(y, m, 1) for l in v["lines"] if test(l)), Z)
        rows = [["Fecha", "Asiento", "Concepto", "Debe", "Haber", "Saldo"], ["", "", "Saldo anterior", "", "", n_es(open_)]]
        bal = open_
        for v in sorted(V.VOUCHERS, key=lambda v: (v["date"], v.get("number") or "")):
            if v["company"] == "ES" and V.ym(v["date"]) == (y, m):
                for l in v["lines"]:
                    if test(l):
                        bal -= l["amount"]
                        rows.append([d_es(v["date"]), v["number"], v["text"][:52], n_es(l["amount"]) if l["amount"] > 0 else "",
                                     n_es(-l["amount"]) if l["amount"] < 0 else "", n_es(bal)])
        st += [D.P(f"{sub}  {nm}", "h3", S), D.table(rows, [17 * D.mm, 14 * D.mm, 85 * D.mm, 20 * D.mm, 20 * D.mm, 22 * D.mm],
                                                      right=(3, 4, 5), font_size=6.6, S=S), D.Spacer(1, 4)]
    p = folder(y, m, f"Mayor cuentas grupo {MESES[m][:3]}{str(y)[2:]}.pdf")
    D.build_pdf(p, st, title="Mayor cuentas grupo", author="Turia Assessors S.L.P.", creator="Contabilidad gestoría",
                on_page=_gestoria_foot, page_numbers="Página {p}")
    return reg(p, "es_mayor_grupo", "ES", date=me)


def modelo303(y, m):
    me = V.month_end(y, m)
    mv = L.movements("ES", dt.date(y, m, 1), me, skip=("VAT",))
    base_dom = -mv.get("70000000", Z)
    rep = -mv.get("47700000", Z)
    sop = mv.get("47200000", Z)
    ic_base = sum((amt for x in IC if x["buyer"] == "ES" for bd, amt in x["buyer_books"] if V.ym(bd) == (y, m) and x["kind"] in ("goods", "credit")), Z)
    isp_base = sum((amt for x in IC if x["buyer"] == "ES" for bd, amt in x["buyer_books"] if V.ym(bd) == (y, m) and x["kind"] == "fee"), Z)
    eic = -mv.get("70000001", Z)
    c = {"07": base_dom, "09": q(base_dom * Decimal("0.21")), "10": ic_base, "11": q(ic_base * Decimal("0.21")), "12": isp_base,
         "13": q(isp_base * Decimal("0.21")), "59": eic}
    c["27"] = c["09"] + c["11"] + c["13"]
    c["28"] = sop - c["11"] - c["13"]
    c["29"] = q(c["28"] * Decimal("0.21"))
    c["36"], c["37"] = c["10"], c["11"]
    c["40"], c["41"] = c["12"], c["13"]
    c["45"] = sop
    c["46"] = rep - sop
    c["71"] = c["46"]
    lab = {"07": "Régimen general – base imponible 21 %", "09": "Cuota 21 %", "10": "Adquisiciones intracomunitarias de bienes y servicios – base",
           "11": "Adquisiciones intracomunitarias – cuota", "12": "Otras operaciones con inversión del sujeto pasivo – base",
           "13": "Inversión del sujeto pasivo – cuota", "27": "Total cuota devengada", "28": "Cuotas soportadas en operaciones interiores corrientes – base",
           "29": "Cuotas soportadas en operaciones interiores corrientes – cuota", "36": "Adquisiciones intracomunitarias de bienes – base",
           "37": "Adquisiciones intracomunitarias de bienes – cuota", "40": "Rectificación / ISP servicios – base", "41": "ISP servicios – cuota",
           "45": "Total a deducir", "46": "Resultado régimen general", "59": "Entregas intracomunitarias de bienes y servicios",
           "71": "Resultado de la liquidación (a ingresar)"}
    rows = [["Casilla", "Concepto", "Importe"]] + [[k, lab[k], n_es(c[k])] for k in ("07", "09", "10", "11", "12", "13", "27", "28", "29",
                                                                                     "36", "37", "40", "41", "45", "46", "59", "71")]
    st = [D.P("Agencia Tributaria", "b", S), D.P("Modelo 303 – IVA. Autoliquidación", "h1", S),
          D.kv_table([("NIF", CO["ES"]["nif"]), ("Razón social", CO["ES"]["name"]), ("Ejercicio / Periodo", f"{y} / {m:02d}"),
                      ("Inscrito en SII", "Sí"), ("Forma de pago", "Domiciliación – " + CO["ES"]["iban"]),
                      ("Justificante", f"303{y}{V.R('303', y, m).randint(10 ** 8, 10 ** 9 - 1)}"),
                      ("CSV", f"{V.R('csv303', y, m).randint(10 ** 15, 10 ** 16 - 1):X}")], [40 * D.mm, 110 * D.mm], S=S), D.Spacer(1, 6),
          D.table(rows, [16 * D.mm, 128 * D.mm, 28 * D.mm], right=(2,), font_size=7.6, S=S)]
    p = folder(y, m, f"Modelo 303 {MESES[m]} {y}.pdf")
    D.build_pdf(p, st, title="Modelo 303", author="AEAT", creator="Sede electrónica AEAT")
    return reg(p, "es_303", "ES", date=me, note=f"casilla 71 = {c['71']}")


def modelo349(y, m):
    me = V.month_end(y, m)
    ops = defaultdict(lambda: Z)
    for x in IC:
        if x["buyer"] == "ES":
            for bd, amt in x["buyer_books"]:
                if V.ym(bd) == (y, m):
                    ops[(CO[x["seller"]]["vat"], ic_name(x["seller"]), "A" if x["kind"] in ("goods", "credit") else "I")] += amt
    for s in V.SALES:
        if s["company"] == "ES" and V.ym(s["date"]) == (y, m) and s["vat_code"] == "eu":
            c = CUST[("ES", s["customer"])]
            ops[(c["vat"], c["name"], "E")] += s["net"]
    rows = [["NIF operador comunitario", "Nombre", "Clave", "Base imponible"]]
    for k in sorted(ops):
        rows.append([k[0], k[1][:40], k[2], n_es(ops[k])])
    st = [D.P("Agencia Tributaria", "b", S), D.P("Modelo 349 – Declaración recapitulativa de operaciones intracomunitarias", "h2", S),
          D.P(f"{CO['ES']['name']} · NIF {CO['ES']['nif']} · Periodo {m:02d}/{y} · Presentación mensual", "n", S), D.Spacer(1, 6),
          D.table(rows, [40 * D.mm, 80 * D.mm, 14 * D.mm, 32 * D.mm], right=(3,), font_size=7.6, S=S)]
    p = folder(y, m, f"349 {MESES[m]} {y}.pdf")
    D.build_pdf(p, st, title="Modelo 349", author="AEAT", creator="Sede electrónica AEAT")
    return reg(p, "es_349", "ES", date=me)


def scans(y, m):
    """The intercompany invoices Spain received and booked in the month, scanned with the entry stamp."""
    out = []
    asiento = {v["ref"]: v["number"] for v in V.VOUCHERS if v["company"] == "ES" and v["src"] == "IC" and v.get("number")}
    for x in IC:
        if x["buyer"] != "ES" or x["kind"] not in ("goods", "credit", "fee"):
            continue
        for bd, amt in x["buyer_books"]:
            if V.ym(bd) != (y, m):
                continue
            stamp = (d_es(bd), asiento.get(x["id"], ""), f"{n_es(amt)} EUR" if x["trap"] in ("T05", "T06") else "OK C.R.")
            r = R("scan", x["id"])
            stamp_name = f"SCAN_{bd.strftime('%Y%m%d')}_{r.randint(800, 1750):04d}.pdf"
            import tempfile, os
            with tempfile.TemporaryDirectory() as td:
                clean = os.path.join(td, "c.pdf")
                (fakturor.sap_invoice_de_es if x["seller"] == "DE" else fakturor.fortnox_invoice)(x, clean, stamp=stamp)
                p = folder(y, m, "Facturas grupo escaneadas", stamp_name)
                D.scan(clean, p, seed=x["id"], when=dt.datetime(bd.year, bd.month, bd.day, 9 + r.randint(0, 7), r.randint(0, 59)))
            out.append(reg(p, "es_scan_factura_ic", "ES", ref=x["id"], date=bd, trap=x["trap"]))
    return out


def run(sample=False):
    months = [(2026, 9)] if sample else PERIOD
    for (y, m) in months:
        nov = (y, m) == (2026, 11)
        sumas_saldos(y, m)
        libro_emitidas(y, m)
        if not nov or "recibidas" in NOV_SENT:
            libro_recibidas(y, m)
        extracto("levante", y, m)
        if not nov:
            extracto("caixa", y, m)
            mayor_grupo(y, m)
            modelo303(y, m)
            modelo349(y, m)
            scans(y, m) if not sample else scans_sample(y, m)
    return True


def scans_sample(y, m):
    """Samples: only the T05 invoice (Spain's stamp shows the amount it typed)."""
    import tempfile, os
    x = next(x for x in IC if x["trap"] == "T05")
    bd, amt = x["buyer_books"][0]
    asiento = next(v["number"] for v in V.VOUCHERS if v["company"] == "ES" and v["src"] == "IC" and v["ref"] == x["id"])
    with tempfile.TemporaryDirectory() as td:
        clean = os.path.join(td, "c.pdf")
        fakturor.fortnox_invoice(x, clean, stamp=(d_es(bd), asiento, f"{n_es(amt)} EUR"))
        p = folder(y, m, "Facturas grupo escaneadas", f"SCAN_{bd.strftime('%Y%m%d')}_0937.pdf")
        D.scan(clean, p, seed=x["id"], when=dt.datetime(bd.year, bd.month, bd.day, 10, 12))
    return reg(p, "es_scan_factura_ic", "ES", ref=x["id"], date=bd, trap="T05")
