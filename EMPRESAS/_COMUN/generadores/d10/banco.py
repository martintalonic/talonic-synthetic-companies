"""Garbí (10): the bank account as Norma 43 files (AEB cuaderno 43, one per month, fixed-width 80-character records,
ISO-8859-1, CRLF) and the card terminal: monthly settlement statements (PDF + CSV of operations) and the signed contract."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal

from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Spacer

from comun import fmt_iban
from .base import (B2B_BY_ID, BANK, D, DIR1, DIR2, EMP, IBAN, NIF, R, RAZON, TPV, TPVL, dd, eur, fd, money, path)

BANKNAME = EMP["bank"]
ENT, OFI = IBAN[4:8], IBAN[8:12]
DC, CTA = IBAN[12:14], IBAN[14:24]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def amt14(x):
    return f"{int((abs(money(x)) * 100).to_integral_value()):014d}"


def ymd(d):
    return d.strftime("%y%m%d")


def fixed(s, n):
    s = D.safe(str(s)).upper()
    return (s + " " * n)[:n]


def n43_month(y, m, opening):
    start = dt.date(y, m, 1)
    end = (dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1))
    movs = [b for b in BANK if dd(b["date"]).year == y and dd(b["date"]).month == m]
    recs = []
    recs.append("11" + ENT + OFI + CTA + ymd(start) + ymd(end) + ("2" if opening >= 0 else "1") + amt14(opening) + "978" + "3" +
                fixed("ALMACENES GARBI DISTRIB SL", 26) + "   ")
    nd = nh = 0
    td = th = Decimal("0")
    for b in movs:
        a = money(b["amount"])
        dh = "2" if a > 0 else "1"
        if a > 0:
            nh += 1
            th += a
        else:
            nd += 1
            td += -a
        r = "22" + "    " + OFI + ymd(dd(b["date"])) + ymd(dd(b["value"])) + b["comun"] + b["propio"] + dh + amt14(a) + \
            b["doc"] + fixed(b["ref1"], 12) + fixed(b["ref2"], 16)
        recs.append(r)
        recs.append("2301" + fixed(b["concept"], 38) + fixed(b["extra"][:38], 38))
        if len(b["extra"]) > 38:
            recs.append("2302" + fixed(b["extra"][38:76], 38) + fixed(b["extra"][76:114], 38))
    final = opening + th - td
    recs.append("33" + ENT + OFI + CTA + f"{nd:05d}" + amt14(td) + f"{nh:05d}" + amt14(th) + ("2" if final >= 0 else "1") +
                amt14(final) + "978" + "    ")
    recs.append("88" + "9" * 18 + f"{len(recs):06d}" + " " * 54)
    for r in recs:
        assert len(r) == 80, (len(r), r)
    return "\r\n".join(recs) + "\r\n", final


def norma43(sample=False):
    bal = Decimal("212486.31")
    out = []
    for m in range(6, 12):
        text, bal2 = n43_month(2026, m, bal)
        p = path("Banco y TPV", "Extractos Norma 43", f"{ENT}{OFI}{CTA}_{2026}{m:02d}.n43")
        D.write_text(p, text, encoding="latin-1")
        out.append(p)
        bal = bal2
        if sample:
            break
    return out


# ------------------------------------------------------------------ card terminal
def redsys_order(op):
    o = B2B_BY_ID[op["id_order"]]
    return f"{int(o['id_order']) + 30127:012d}"


def tpv_month(y, m, sample=False):
    S = D.styles(8)
    liqs = [l for l in TPVL if dd(l["date"]).year == y and dd(l["date"]).month == m]
    ops = [t for t in TPV if t["datetime"][:7] == f"{y}-{m:02d}"]
    story = [D.P(f"<font color='#8B1E3F'>{BANKNAME}</font>", "h1", S, markup=True),
             D.P("Servicio de Comercio Electrónico · TPV Virtual", "h3", S),
             D.P(f"LIQUIDACIÓN MENSUAL DE OPERACIONES · {MESES[m - 1].upper()} {y}", "h2", S),
             D.kv_table([("Comercio", f"{RAZON} · NIF {NIF}"), ("Código de comercio (FUC)", EMP["tpv_merchant_code"]),
                         ("Terminal", EMP["tpv_terminal"]), ("Cuenta de abono", fmt_iban(IBAN)), ("Domicilio", f"{DIR1}, {DIR2}")],
                        [48 * mm, 120 * mm], font_size=8.5, S=S), Spacer(1, 4 * mm)]
    rows = [["Fecha", "Nº ops.", "Importe bruto", "Tasa", "Comisión", "Importe neto", "Fecha abono"]]
    for l in liqs:
        rows.append([fd(dd(l["date"])), l["operations"], D.num(money(l["gross"])), D.num(Decimal(l["rate_applied"]) * 100, 2) + " %",
                     D.num(money(l["commission"])), D.num(money(l["net"])), fd(dd(l["value_date"]))])
    tg = sum(money(l["gross"]) for l in liqs)
    tc = sum(money(l["commission"]) for l in liqs)
    rows.append(["Total", sum(int(l["operations"]) for l in liqs), D.num(tg), "", D.num(tc), D.num(tg - tc), ""])
    story.append(D.table(rows, [22 * mm, 16 * mm, 28 * mm, 18 * mm, 22 * mm, 28 * mm, 24 * mm], right=(1, 2, 3, 4, 5),
                         font_size=8, S=S, bold_rows=(-1,), zebra=True))
    story += [Spacer(1, 4 * mm), D.P("Comisión por operación calculada sobre el importe bruto con un mínimo de 0,05 € por operación de venta. "
                                     "Las devoluciones no generan comisión. Cuota mensual de mantenimiento del terminal: 24,20 € "
                                     "(cargo en cuenta el día 3 de cada mes).", "s", S),
              PageBreak(), D.P("DETALLE DE OPERACIONES", "h3", S)]
    rows = [["Fecha", "Hora", "Nº pedido", "Tipo", "Tarjeta", "Nº tarjeta", "Autoriz.", "Importe", "Comisión"]]
    for t in ops:
        tm = dt.datetime.fromisoformat(t["datetime"])
        rows.append([fd(tm.date()), tm.strftime("%H:%M:%S"), redsys_order(t), t["type"], t["card"], t["pan"], t["auth"],
                     D.num(money(t["amount"])), D.num(money(t["commission"]))])
    story.append(D.table(rows, [16 * mm, 14 * mm, 24 * mm, 17 * mm, 20 * mm, 30 * mm, 14 * mm, 18 * mm, 14 * mm],
                         right=(7, 8), font_size=6.8, S=S, zebra=True))
    p = path("Banco y TPV", "TPV", f"Liquidacion TPV {EMP['tpv_merchant_code']} {y}-{m:02d}.pdf")
    D.build_pdf(p, story, title=f"Liquidación TPV {m:02d}/{y}", author=BANKNAME, creator="BME Comercios", margins=(16, 16, 14, 18),
                page_numbers="Página {p} de {n}")
    csvrows = [["Fecha;Hora;Terminal;Pedido;Tipo operacion;Importe;Moneda;Tarjeta;Num tarjeta;Autorizacion;Comision;Fecha liquidacion"]]
    lines = ["Fecha;Hora;Terminal;Pedido;Tipo operacion;Importe;Moneda;Tarjeta;Num tarjeta;Autorizacion;Comision;Fecha liquidacion"]
    liqd = {l["date"]: l for l in liqs}
    for t in ops:
        tm = dt.datetime.fromisoformat(t["datetime"])
        lines.append(";".join([tm.strftime("%d/%m/%Y"), tm.strftime("%H:%M:%S"), EMP["tpv_terminal"], redsys_order(t), t["type"],
                               D.num(money(t["amount"])), "EUR", t["card"], t["pan"], t["auth"], D.num(money(t["commission"])),
                               fd(dd(liqd[tm.date().isoformat()]["value_date"]))]))
    p2 = path("Banco y TPV", "TPV", f"Operaciones TPV {EMP['tpv_merchant_code']} {y}{m:02d}.csv")
    D.write_text(p2, "\r\n".join(lines) + "\r\n", encoding="latin-1")
    return [p, p2]


def contract():
    S = D.styles(9, "Times")
    d = dt.date(2024, 3, 11)
    cl = [
        ("PRIMERA. Objeto.", "El Banco presta al Comercio el servicio de pago con tarjeta en comercio electrónico (TPV virtual) para las "
         "ventas realizadas en el establecimiento online b2b.almacenesgarbi.com, mediante la pasarela de pago homologada por el Banco."),
        ("SEGUNDA. Abono de las operaciones.", "El importe de las operaciones aceptadas se abonará en la cuenta del Comercio "
         f"{fmt_iban(IBAN)} el día hábil siguiente a la fecha de la operación (D+1), deducidas las comisiones pactadas. Las devoluciones se "
         "adeudarán en la misma liquidación."),
        ("TERCERA. Comisiones.", "Tasa de descuento: 0,40% sobre el importe de cada operación de venta, con un mínimo de 0,05 euros por "
         "operación, aplicable a tarjetas de débito, crédito y prepago de particulares y de empresa emitidas en el Espacio Económico Europeo. "
         "Cuota de mantenimiento del terminal virtual: 24,20 euros mensuales. Las devoluciones no devengan comisión."),
        ("CUARTA. Modificación de condiciones.", "Cualquier modificación de las comisiones deberá ser comunicada por escrito al Comercio con una "
         "antelación mínima de dos meses y aceptada expresamente por éste; a falta de aceptación expresa se mantendrán las condiciones "
         "aquí pactadas, sin perjuicio del derecho de cualquiera de las partes a resolver el contrato."),
        ("QUINTA. Seguridad.", "El Comercio se obliga a operar con autenticación reforzada (EMV 3-D Secure) y a custodiar las claves de acceso."),
        ("SEXTA. Duración.", "El contrato tiene duración indefinida. Cualquiera de las partes podrá resolverlo con un preaviso de un mes."),
        ("SÉPTIMA. Protección de datos.", "Las partes tratarán los datos personales conforme al Reglamento (UE) 2016/679."),
        ("OCTAVA. Jurisdicción.", "Las partes se someten a los juzgados y tribunales de Sabadell."),
    ]
    story = [D.P(BANKNAME, "h1", S), D.P("CONTRATO DE ADHESIÓN AL SERVICIO DE TPV VIRTUAL (COMERCIO ELECTRÓNICO)", "h2", S),
             D.P(f"Contrato nº TPV-{EMP['tpv_merchant_code']} · Oficina {OFI} Sabadell - Rambla", "n", S), Spacer(1, 4 * mm),
             D.P(f"En Sabadell, a {d.day} de {MESES[d.month - 1]} de {d.year}.", "j", S),
             D.P(f"De una parte, {BANKNAME} (en adelante, el Banco), representado por D.ª Marta Grau Esteve, directora de la oficina {OFI}. "
                 f"De otra parte, {RAZON}, con NIF {NIF} y domicilio en {DIR1}, {DIR2} (en adelante, el Comercio), representada por D. Jordi "
                 "Garbí Puig, administrador único. Ambas partes acuerdan las siguientes", "j", S), D.P("CLÁUSULAS", "h3", S)]
    for t, x in cl:
        story += [D.P(t, "b", S), D.P(x, "j", S)]
    story += [Spacer(1, 6 * mm), D.P("Por el Banco                                                                        Por el Comercio", "n", S),
              D.Signature("bank-sig"), D.Signature("jordi-sig")]
    p = path("Banco y TPV", "TPV", "Contrato TPV virtual firmado 2024.pdf")
    D.scan_story(p, story, seed="tpv-contract", when=dt.datetime(2024, 3, 12, 10, 0), title="", margins=(22, 22, 20, 20))
    return p


def run(sample=False):
    out = norma43(sample)
    for m in range(6, 12):
        out += tpv_month(2026, m, sample)
        if sample:
            break
    out.append(contract())
    return len(out)
