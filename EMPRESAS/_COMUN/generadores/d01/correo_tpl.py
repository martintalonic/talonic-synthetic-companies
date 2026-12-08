"""Brote Sur (01): template threads of the administrative mail (Gmail export, mostly administracion@).

Everything is read from verdad and from the files already in DATOS:
- issued invoices and credit notes, each with its ARCA PDF (comprobantes_emitidos.csv);
- the payment notices of the withholding agents with their certificates: the file in Drive or, for the three
  certificates that never reached Drive, the document rebuilt with retenciones.py; plus a few "te transferí" notes;
- received invoices: the supplier's PDF when ARCA/Recibidas has it, a notice without PDF otherwise (the 108 invoices that
  only exist in Mis Comprobantes never travel as a PDF), the bank-debit notices of S20/S21/S27, and some answers with
  the payment date of pagos.csv;
- the accounting firm (S22): payroll, F.931, IVA, IIBB, SICORE and Ganancias with the files in Drive and the paid bank
  receipts, and the firm's own invoices;
- the corporate card statement notices (gastos_tarjeta.csv, fin.CARD_DIC_2024);
- collection reminders for invoices paid late or overdue at the snapshot.
The approved hand-written samples (correo_claves) are reused unchanged: FA 1404, COB-0078 and FC 552 S05."""
import datetime as dt
import os
import tempfile
from collections import defaultdict

from . import arca as A
from . import correo_claves as K
from . import fin as F
from . import impuestos as IM
from . import retenciones as RT
from . import sueldos as SU
from .base import (ADMIN, ALIAS_MP, APL_BY_COB, APL_BY_INV, BANCO, CBU, CLI, COB, COB_BY_ID, CUIT, CVU, D, DIAS, INV,
                   INV_BY_ID, MESES, MESES_EN, PAG_BY_REC, PAGOS_CLI, PAUTA, PROY, R, REC, RET_BY_COB, SUP, SWIFT, TAR,
                   ars, dd, money, rows)
from .correo import TZ, Party, Thread, at, client, staff

TD = dt.timedelta
END = dt.date(2026, 11, 30)
LUCHO_START = dt.date(2026, 3, 2)   # Luciano Ferreyra joins administration (fin.HIRE)

CARO, LUCHO, VALE, JULI = staff("bs03"), staff("bs04"), staff("bs01"), staff("bs05")
CARO_EN = staff("bs03", en=True)
OWNER = {pid: staff(pid) for pid in ("bs05", "bs06", "bs07")}

SAMPLES = {"FA 00003-00001404", "COB-0078", "FC 00003-00000552 S05"}


# ------------------------------------------------------------------ helpers
def _rr(*k):
    return R("tpl", *k)


def _hm(key, lo, hi):
    a, b = (int(x[:2]) * 60 + int(x[3:]) for x in (lo, hi))
    v = _rr("hm", *key).randint(a, b)
    return f"{v // 60:02d}:{v % 60:02d}"


def _at(d, key, lo="09:00", hi="18:00"):
    return at(d, _hm(key, lo, hi))


def _after(w, key, lo, hi):
    """lo..hi minutes after w (lo >= 1), with the engine's seconds."""
    t = w + TD(minutes=_rr("after", *key).randint(lo, hi))
    return at(t.date(), t.strftime("%H:%M"))


def _bd(d):
    return F.bd(d)


def _bd_after(d, n=1):
    for _ in range(n):
        d = F.bd(d + TD(days=1))
    return d


def _bd_before(d, n=1):
    for _ in range(n):
        d -= TD(days=1)
        while d.weekday() >= 5 or d in F.HOL_AR:
            d -= TD(days=1)
    return d


def _dmy(d):
    return d.strftime("%d/%m/%Y")


def _dm(d):
    return d.strftime("%d/%m")


def _dia(d):
    return f"{DIAS[d.weekday()]} {d.day}/{d.month}"


def _mes(d):
    return f"{MESES[d.month - 1]} {d.year}"


def _b(*lines):
    """Body from lines; None lines are dropped (optional paragraphs)."""
    return "\n".join(x for x in lines if x is not None)


def _read(path):
    assert os.path.exists(path), path
    with open(path, "rb") as f:
        return f.read()


def _att(path, name=None):
    return name or os.path.basename(path), _read(path)


def _first(name):
    return name.split()[0]


def _paid_at(d, key):
    """When Carolina paid a VEP / boleta in home banking (sueldos.vep_receipt prints this time)."""
    return dt.datetime(d.year, d.month, d.day, 10 + R("hv", key).randint(0, 6), R("mv", key).randint(0, 59),
                       R("sv", key).randint(0, 59), tzinfo=TZ)


def _admin(d, key, p_lucho=0.6):
    return LUCHO if d >= LUCHO_START and _rr("who", *key).random() < p_lucho else CARO


def _sign(p):
    return _first(p.name)


def _saludo(w):
    return "Buen día" if w.hour < 13 else "Buenas tardes" if w.hour < 20 else "Buenas noches"


# ------------------------------------------------------------------ parties
AP_STYLE = {"R2": "gmail", "R4": "outlook", "R6": "gmail", "R8": "outlook", "P1": "outlook", "P3": "gmail",
            "P7": "gmail", "P10": "outlook", "P12": "outlook"}
CONTACT_STYLE = {"R2": "gmail", "R3": "outlook", "R4": "outlook", "R6": "gmail", "R7": "apple", "R8": "outlook",
                 "P1": "outlook", "P2": "outlook", "P3": "gmail", "P4": "outlook", "P7": "gmail", "P10": "outlook",
                 "P12": "outlook"}
PAU = Party(CLI["X2"]["contact_name"], CLI["X2"]["contact_email"], "apple", "es",
            "Pau Benlloch\nMar Abierto Estudio\nCarrer de Cádis 41 · 46006 València")
HUGO = Party("Hugo Sardi", "administracion@cuestaalta.com.ar", "gmail", "es",
             "Hugo Sardi\nAdministración\nBodega Cuesta Alta S.A.\nTel. (0261) 488-0915")
TES_RIB = Party("Andrea Pagano", "tesoreria@gruporibera.com.ar", "outlook", "es",
                "Lic. Andrea Pagano\nTesorería\nGrupo Ribera Desarrollos S.A.\nTel. (011) 4871-6600")
ANDINA_AP = Party("Proveedores Andina Farma", "proveedores@andinafarma.com.ar", "outlook", "es",
                  "Cuentas a Pagar\nLaboratorios Andina Farma S.A.\nAv. Bartolomé Mitre 3690 - Munro\n"
                  "Tel. (011) 4756-3300")
NG_AP = Party("Ramón Paz", PAGOS_CLI["P12"][1], "outlook", "es",
              "Ramón E. Paz\nAdministración\nDistribuidora Norte Grande S.A.\nTel. (0381) 433-7712")


def ap(code):
    if code == "R1":
        return K.LAC_AP
    if code == "R3":
        return K.RIB_PAGOS
    if code == "R2":
        return Party(PAGOS_CLI["R2"][0], PAGOS_CLI["R2"][1], "gmail")
    if code == "X1":
        return K.NF_AP
    p = PAGOS_CLI.get(code)
    return Party(p[0], p[1], AP_STYLE.get(code, "gmail")) if p else None


def contact(code):
    if code == "R1":
        return K.GABI
    if code == "R5":
        return K.MARTINA
    if code == "X1":
        return K.MEGAN
    if code == "X2":
        return PAU
    return client(code, style=CONTACT_STYLE.get(code))


def _ap_first(code):
    """First name of the accounts-payable person when the address is a person's (Silvia Arce at the clinic)."""
    p = PAGOS_CLI.get(code)
    if p and p[0].split()[0] not in ("Cuentas", "Administración", "Pagos", "Proveedores", "Tesorería",
                                     "Northfield"):
        return _first(p[0])
    return None


# ------------------------------------------------------------------ issued invoices
LAB = {"FA": "Factura A", "FB": "Factura B", "FE": "Factura E", "NCA": "Nota de crédito A"}


def _nro(inv):
    return f"{int(inv['pv']):04d}-{int(inv['numero']):08d}"


def _lab(inv):
    return f"{LAB[inv['tipo']]} {_nro(inv)}"


def _labn(inv):
    return f"{LAB[inv['tipo']]} N° {_nro(inv)}"


def _key(inv):
    return f"{inv['tipo'][:2] if inv['tipo'] != 'NCA' else 'NC'}-{int(inv['numero'])}"


def _arca_issued(inv):
    p = A.issued_path(inv)
    return os.path.basename(p), _read(p)


def _meses_txt(s):
    ms = [tuple(map(int, x.split("-"))) for x in s.split("|")]
    if len(ms) == 1:
        return f"{MESES[ms[0][1] - 1]} {ms[0][0]}"
    return f"{MESES[ms[0][1] - 1]} y {MESES[ms[1][1] - 1]} {ms[1][0]}"


def _desc(inv):
    """What the invoice is for, as it goes in the subject."""
    if inv["origen"] == "abono":
        return f"Abono {MESES[int(inv['periodo'][5:]) - 1]} {inv['periodo'][:4]}"
    if inv["origen"] == "pauta":
        return f"Reintegro pauta {_meses_txt(PAUTA[inv['ref']]['meses'])}"
    return inv["concepto"]


def _what(inv):
    """'correspondiente a ...' in the body."""
    if inv["origen"] == "abono":
        y, m = inv["periodo"][:4], int(inv["periodo"][5:])
        return f"al abono de servicios de comunicación de {MESES[m - 1]} {y} (contrato {inv['ref']})"
    if inv["origen"] == "pauta":
        pa = PAUTA[inv["ref"]]
        return (f"al reintegro de la inversión en pauta digital de {_meses_txt(pa['meses'])} ({pa['id']}) y al fee "
                f"de gestión")
    pr = PROY.get(inv["ref"])
    part = inv["concepto"].split(" – ")[-1] if " – " in inv["concepto"] else ""
    name = pr["name"] if pr else inv["concepto"]
    return f"al proyecto «{name}»" + (f", {part}" if part and part != name else "")


def _amounts(inv):
    lines = []
    if inv["origen"] == "pauta":
        pa = PAUTA[inv["ref"]]
        inv_m = money(pa["refacturado"])
        lines += [f"Inversión en medios (Meta y Google): {ars(inv_m)}",
                  f"Fee de gestión 10%: {ars(money(inv['neto']) - inv_m)}"]
    if inv["tipo"] == "FB":
        lines += [f"Importe total: {ars(inv['total'])}"]
    else:
        lines += [f"Importe neto: {ars(inv['neto'])}", f"IVA 21%: {ars(inv['iva'])}", f"Total: {ars(inv['total'])}"]
    return lines


def _vto_line(inv):
    d, v = dd(inv["fecha"]), dd(inv["vto_pago"])
    n = (v - d).days
    return f"Vencimiento de pago: {_dmy(v)}" + (f" ({n} días de la fecha de factura)" if n >= 30 else "")


WITHHOLDS = {c for c, x in CLI.items() if x["withholds"]}
NO_ACK = {"FA 00003-00001312", "FA 00003-00001402", "FA 00003-00001457", "FA 00003-00001470", "FA 00003-00001377"}


def _t_inv(inv, first):
    code = inv["client"]
    if code == "X1":
        return _t_inv_nf(inv)
    if code == "X2":
        return _t_inv_x2(inv)
    c = CLI[code]
    d = dd(inv["fecha"])
    apx, con = ap(code), contact(code)
    formal = apx is not None
    to, cc = ([apx], [con]) if formal else ([con], [])
    if inv["origen"] in ("proyecto", "pauta") and c["account_owner"] in OWNER:
        cc.append(OWNER[c["account_owner"]])
    rr = _rr("inv", inv["id"])
    if formal:
        subj = f"Brote Sur Comunicación SRL - {_lab(inv)} - {_desc(inv)}"
        hi = _ap_first(code)
        greet = f"Hola {hi}, buen día." if hi else ("Buenos días," if rr.random() < 0.7 else "Estimados, buenos días.")
        body = _b(greet, "",
                  f"Adjuntamos la {_labn(inv)}, correspondiente {_what(inv)}.", "",
                  *_amounts(inv), f"CAE: {inv['cae']}", _vto_line(inv), "",
                  "Datos para la transferencia:",
                  f"Brote Sur Comunicación S.R.L. - CUIT {CUIT}",
                  f"CVU {CVU} (Mercado Pago)", "",
                  "Les pedimos por favor que nos envíen el aviso de pago y los certificados de retención al momento de "
                  "pagar." if code in WITHHOLDS else None,
                  "" if code in WITHHOLDS else None,
                  "Muchas gracias.", "Saludos cordiales,")
    else:
        subj = (f"Factura {_desc(inv).lower() if inv['origen'] == 'abono' else _desc(inv)} - Brote Sur"
                if rr.random() < 0.75 else f"Brote Sur - {_lab(inv)}")
        fn = _first(c["contact_name"])
        tot = (f"por un total de {ars(inv['total'])}" if inv["tipo"] == "FB" else
               f"por un total de {ars(inv['total'])} (neto {ars(inv['neto'])} + IVA {ars(inv['iva'])})")
        what = _what(inv).replace("al abono de servicios de comunicación de", "del abono de") \
            .replace("al proyecto", "del proyecto").replace("al reintegro", "del reintegro")
        what = what.split(" (contrato")[0]
        datos = ("Los datos para transferir son los de siempre" if not first else "Te dejo los datos para la transferencia")
        body = _b(f"Hola {fn}, ¿cómo estás?", "",
                  f"Te paso la factura {what}: {_lab(inv)}, {tot}. Vence el {_dmy(dd(inv['vto_pago']))}.", "",
                  f"{datos}: CVU {CVU} (Mercado Pago), alias {ALIAS_MP}, a nombre de Brote Sur Comunicación S.R.L.",
                  "",
                  rr.choice(["Cualquier cosa me avisás.", "Cualquier duda, avisame.", "Quedo atenta por cualquier cosa."]),
                  "Saludos,")
    t = Thread(f"CORREO-T-{_key(inv)}", subj, labels={ADMIN: ["Facturas emitidas"]}, important=False,
               tipo="factura_emitida", ref=inv["id"])
    w = _at(d, ("inv", inv["id"]), "09:05", "12:40")
    t.add(CARO, to, w, body, cc=cc, att=[_arca_issued(inv)])
    _ack(t, inv, w, formal, apx, con)
    return t


def _ack(t, inv, w, formal, apx, con):
    code = inv["client"]
    if code in ("R1", "R3") or inv["id"] in NO_ACK or (code == "R5" and inv["fecha"] >= "2026-01-01"):
        return
    rr = _rr("ack", inv["id"])
    if formal:
        if rr.random() < 0.12:
            who = apx
            hi = _ap_first(code)
            txt = rr.choice(["Buenos días, recibimos la factura. Queda ingresada para pago según condiciones.",
                             "Recibida, gracias. La pasamos a pago.",
                             "Buen día. Recibida la factura, queda cargada para el próximo pago a proveedores."])
            t.add(who, [CARO], _after(w, ("ack", inv["id"]), 25, 260),
                  _b(txt, "", "Saludos,", hi or who.name), sig=False)
    elif rr.random() < 0.3:
        fn = _first(CLI[code]["contact_name"])
        txt = rr.choice(["Recibida, gracias!", "Gracias Caro!", "Perfecto, recibida. Gracias.",
                         "Gracias! Ya la paso a la contadora.", "Recibida 👍 Gracias!"])
        t.add(con, [CARO], _after(w, ("ack", inv["id"]), 18, 300), _b(txt, fn), sig=False)


def _wire_en(again):
    return _b("Same bank details as for the previous payment:" if again else "Payment by international wire transfer:",
              f"Beneficiary: Brote Sur Comunicación S.R.L. (Tax ID / CUIT {CUIT})",
              f"Bank: {BANCO}, Buenos Aires, Argentina", f"SWIFT/BIC: {SWIFT}", f"Account (CBU): {CBU}")


def _t_inv_nf(inv):
    """Northfield (X1): English, to AP with Megan and Julieta (account owner) in copy. FE 18 was the first invoice:
    'payment instructions are on the invoice' (the ARCA PDF shows Mercado Pago, cf. H04); later ones carry the wire."""
    d, v = dd(inv["fecha"]), dd(inv["vto_pago"])
    pr = PROY[inv["ref"]]
    first = inv["id"] == "FE 00004-00000018"
    t = Thread(f"CORREO-T-{_key(inv)}", f"Brote Sur Comunicacion SRL - Invoice E {_nro(inv)} - {pr['name']}",
               labels={ADMIN: ["Facturas emitidas", "Northfield"]}, important=False, tipo="factura_emitida",
               ref=inv["id"])
    body = _b("Hello,", "",
              f"Please find attached our invoice E {_nro(inv)} for {pr['name']} (100% of the project, billed on "
              f"delivery).", "",
              f"Amount: USD {D.num_en(inv['total'])}",
              f"Invoice date: {MESES_EN[d.month - 1]} {d.day}, {d.year}",
              f"Due date: {MESES_EN[v.month - 1]} {v.day}, {v.year} (net {(v - d).days})", "",
              "Payment instructions are included on the invoice." if first else _wire_en(True), "",
              "Please quote the invoice number in the payment reference, and let me know if you need anything else "
              "to process it.", "",
              "Best regards,")
    w = _at(d, ("inv", inv["id"]), "10:30", "13:30")
    t.add(CARO_EN, [K.NF_AP], w, body, cc=[K.MEGAN, JULI], att=[_arca_issued(inv)])
    if _rr("ack", inv["id"]).random() < 0.5:
        t.add(K.NF_AP, [CARO_EN], _after(w, ("ack", inv["id"]), 240, 420), cc=[K.MEGAN, JULI], body=_b(
            "Hi Carolina,", "", "Thank you, invoice received. It has been entered for payment on our standard terms.",
            "", "Best regards,"))
    return t


def _t_inv_x2(inv):
    """Mar Abierto Estudio (X2, València): Spanish, EUR, international wire."""
    d, v = dd(inv["fecha"]), dd(inv["vto_pago"])
    pr = PROY[inv["ref"]]
    t = Thread(f"CORREO-T-{_key(inv)}", f"Factura E {_nro(inv)} - {pr['name']} - Brote Sur",
               labels={ADMIN: ["Facturas emitidas"]}, important=False, tipo="factura_emitida", ref=inv["id"])
    body = _b("Hola Pau:", "",
              f"Te envío la factura E {_nro(inv)} por el proyecto «{pr['name']}», facturado al 100% a la entrega.", "",
              f"Importe: EUR {D.num(inv['total'])}", f"Fecha de factura: {_dmy(d)}", f"Vencimiento: {_dmy(v)}", "",
              "Datos para la transferencia internacional:",
              f"Beneficiario: Brote Sur Comunicación S.R.L. (CUIT {CUIT})",
              f"Banco: {BANCO} - Buenos Aires, Argentina", f"SWIFT/BIC: {SWIFT}", f"Cuenta (CBU): {CBU}", "",
              "Quedo a disposición por cualquier consulta.", "Un saludo,")
    w = _at(d, ("inv", inv["id"]), "09:20", "11:30")
    t.add(CARO, [PAU], w, body, cc=[JULI], att=[_arca_issued(inv)])
    t.add(PAU, [CARO], _after(w, ("ack", inv["id"]), 200, 330), cc=[JULI], body=_b(
        "Hola Carolina:", "", "Recibida, muchas gracias. La paso a contabilidad para que la incluyan en el próximo pago.",
        "", "Un saludo,", "Pau"), sig=False)
    return t


# credit notes: the reason is the one of H03, H07, H10 and H18 (comprobantes_emitidos.error / hechos_correo)
def _nc_41():
    nc, bad, new = (INV_BY_ID[x] for x in ("NCA 00003-00000041", "FA 00003-00001312", "FA 00003-00001314"))
    silvia, andres = ap("R6"), contact("R6")
    t = Thread("CORREO-T-NC-41", "Brote Sur - Corrección factura abril: NC A 0003-00000041 y Factura A 0003-00001314",
               labels={ADMIN: ["Facturas emitidas"]}, important=False, tipo="nota_credito",
               ref=";".join(x["id"] for x in (nc, new, bad)),
               nota="H03: la factura de abril (A 1312) salió con el importe de marzo; se anula con la NC 41 y se emite la "
                    "A 1314 con el ajuste.")
    w = at(dd(nc["fecha"]), "10:42")
    t.add(CARO, [silvia], w, cc=[andres], att=[_arca_issued(nc), _arca_issued(new)], body=_b(
        "Hola Silvia, buen día.", "",
        "Como te adelanté el jueves, te mando la corrección de la factura de abril:", "",
        f"- {_labn(nc)} por {ars(nc['total'])}, que anula la {_lab(bad)}. Esa factura salió con el importe de "
        "marzo, sin el ajuste por IPC de abril.",
        f"- {_labn(new)}, abono de abril 2025, con el importe correcto: neto {ars(new['neto'])} + IVA "
        f"{ars(new['iva'])} = {ars(new['total'])}. CAE {new['cae']}. Vence el {_dmy(dd(new['vto_pago']))}.", "",
        "Por favor, den de baja la 1312 y registren estas dos. Disculpas por la molestia.", "",
        "Saludos,"))
    t.add(silvia, [CARO], at(_bd_after(dd(nc["fecha"])), "09:16"), cc=[andres],
          body=_b("Gracias Carolina, recibidas las dos. Ya anulamos la anterior.", "", "Saludos,", "Silvia"), sig=False)
    return t


def _nc_42():
    nc, fa = INV_BY_ID["NCA 00003-00000042"], INV_BY_ID["FA 00003-00001377"]
    saldo = money(fa["total"]) - money(nc["total"])
    t = Thread("CORREO-T-NC-42", f"Brote Sur Comunicación SRL - Nota de crédito A {_nro(nc)} - Bonificación proyecto "
                                 "Trade marketing Q4", labels={ADMIN: ["Facturas emitidas"]}, important=False,
               tipo="nota_credito", ref=f"{nc['id']};{fa['id']}",
               nota="H07: bonificación del 30% sobre el saldo acordada por Valeria el 5/12/2025.")
    t.add(CARO, [ap("P12")], at(dd(nc["fecha"]), "11:08"), cc=[contact("P12"), VALE, JULI],
          att=[_arca_issued(nc)], body=_b(
              "Buenos días,", "",
              "Según lo acordado entre Valeria Ponce y Sergio Albarracín el viernes 5/12, adjuntamos la "
              f"{_labn(nc)} por la bonificación del 30% sobre el saldo del proyecto Trade marketing Q4 (material "
              "POP), por la entrega fuera de término.", "",
              f"Nota de crédito: neto {ars(nc['neto'])} + IVA {ars(nc['iva'])} = {ars(nc['total'])}",
              f"Comprobante asociado: {_lab(fa)} ({ars(fa['total'])})",
              f"Saldo a pagar de la {_lab(fa)}: {ars(saldo)}", "",
              f"Los datos para la transferencia son los mismos: CVU {CVU} (Mercado Pago).", "",
              "Saludos cordiales,"))
    return t


def _nc_43():
    nc, bad, new = (INV_BY_ID[x] for x in ("NCA 00003-00000043", "FA 00003-00001402", "FB 00003-00000227"))
    t = Thread("CORREO-T-NC-43", "Brote Sur - Factura febrero: NC A 0003-00000043 y Factura B 0003-00000227",
               labels={ADMIN: ["Facturas emitidas"]}, important=False, tipo="nota_credito",
               ref=";".join(x["id"] for x in (nc, new, bad)),
               nota="H10: la Fundación es exenta y necesita Factura B; se anula la A 1402 y se emite la B 227.")
    w = at(dd(nc["fecha"]), "10:05")
    fpv = ap("R8")
    t.add(CARO, [fpv], w, cc=[contact("R8")], att=[_arca_issued(nc), _arca_issued(new)], body=_b(
        "Buenos días,", "",
        "Tal como nos avisaron ayer, la factura de febrero salió por error como Factura A, y a la Fundación le "
        "corresponde Factura B por ser exenta en IVA. Les enviamos:", "",
        f"- {_labn(nc)} por {ars(nc['total'])}, que anula la {_lab(bad)}.",
        f"- {_labn(new)}, abono de servicios de comunicación de febrero 2026, por {ars(new['total'])}. "
        f"CAE {new['cae']}. Vence el {_dmy(dd(new['vto_pago']))}.", "",
        "Disculpen la confusión. La de marzo ya sale como Factura B, como todas las del año pasado.", "",
        "Saludos cordiales,"))
    return t


def _nc_44():
    nc, fa = INV_BY_ID["NCA 00003-00000044"], INV_BY_ID["FA 00003-00001457"]
    t = Thread("CORREO-T-NC-44", f"Brote Sur Comunicación SRL - Nota de crédito A {_nro(nc)} - Anulación factura "
                                 "agosto 2026", labels={ADMIN: ["Facturas emitidas"]}, important=False,
               tipo="nota_credito", ref=f"{nc['id']};{fa['id']}",
               nota="H18: el abono terminó el 31/07/2026 (baja con preaviso, H16); la factura de agosto se anula.")
    t.add(CARO, [ap("R4")], at(dd(nc["fecha"]), "12:14"), cc=[contact("R4"), OWNER["bs07"]],
          att=[_arca_issued(nc)], body=_b(
              "Buenos días,", "",
              "Como conversamos a partir de su mail del jueves 6/8, el contrato de abono finalizó el 31/07/2026 y la "
              f"{_lab(fa)} (abono agosto 2026) se emitió por error.", "",
              f"Adjuntamos la {_labn(nc)} por {ars(nc['total'])}, que la anula por el total. Con esto la cuenta de "
              "Ferretería Industrial Ombú queda sin saldo pendiente.", "",
              "Les pedimos disculpas por el error y les agradecemos estos años de trabajo juntos.", "",
              "Saludos cordiales,"))
    return t


NC_FN = {"NCA 00003-00000041": _nc_41, "NCA 00003-00000042": _nc_42, "NCA 00003-00000043": _nc_43,
         "NCA 00003-00000044": _nc_44}
NC_SENDS = {"FA 00003-00001314", "FB 00003-00000227"}   # travel with their credit note


def issued_threads():
    out, seen = [], set()
    for inv in sorted(INV, key=lambda r: (r["fecha"], r["id"])):
        iid = inv["id"]
        if iid == "FA 00003-00001404":
            t = K.t_factura_lacteos()
            t.tipo, t.ref = "factura_emitida", iid
            out.append(t)
        elif iid in NC_FN:
            out.append(NC_FN[iid]())
        elif iid not in NC_SENDS:
            out.append(_t_inv(inv, first=inv["client"] not in seen))
        seen.add(inv["client"])
    return out


# ------------------------------------------------------------------ payment notices (withholding agents)
def _pref(p):
    return ";".join([p["id"], p["inv"]] + [r["certificado"] for r in p["rets"]])


def _orig_name(p, rets):
    a = p["agent"]
    if a == "R1":
        return f"AvisoPago_{RT.PAYNUM[p['id']]}.pdf"
    if a == "R3":
        return f"OP_0001-{RT.PAYNUM[p['id']]:08d}.pdf"
    if a == "R2":
        return f"CamScanner {RT.r2_scan_time(rets[0]['certificado'], p['fecha']).strftime('%d-%m-%Y %H.%M')}.pdf"
    if a == "P1":
        r = rets[0]
        return f"{'CERT_GAN' if r['tipo'] == 'ganancias' else 'CERT_IIBB'}_{r['certificado']}.pdf"
    return f"Constancia Retencion IIBB {rets[0]['certificado']}.pdf"


def _rebuild(p, rets):
    with tempfile.TemporaryDirectory() as td:
        path = os.path.join(td, "x.pdf")
        RT.build(p, rets, path)
        return _read(path)


def _inv_short(inv_id):
    t, pv, n = RT.inv_parts(inv_id)
    return f"{LAB[t]} {pv:04d}-{n:08d}"


def _ret_lines(p, style):
    out = []
    for r in p["rets"]:
        if style == "sap":
            out.append(f"Retención {RT.TAX_LABEL[r['tipo']]} - certificado {r['certificado']}: {ars(r['importe'])}")
        elif style == "ribera":
            lab = "Retención Impuesto a las Ganancias - certificado" if r["tipo"] == "ganancias" else \
                "Retención IIBB CABA - constancia"
            out.append(f"{lab} {r['certificado']}: {ars(r['importe'])}")
        else:
            out.append(f"Retención {RT.TAX_LABEL[r['tipo']]} - certificado N° {r['certificado']}: {ars(r['importe'])}")
    return out


def _t_r1(p, atts, missing):
    doc = RT.PAYNUM[p["id"]]
    t, pv, n = RT.inv_parts(p["inv"])
    dest = f"CVU {CVU} (Mercado Pago)" if p["via"] == "cvu" else f"CBU {CBU} ({BANCO})"
    th = Thread(f"CORREO-T-{p['id']}", f"Aviso de pago {doc} - BROTE SUR COMUNICACION S.R.L.",
                labels={ADMIN: ["Cobranzas"]}, important=False, tipo="aviso_pago", ref=_pref(p))
    nc = [f"Nota de crédito asociada: {_inv_short(x[0])} - {ars(x[2])}" for x in p["nc"]]
    th.add(K.LAC_AP, [CARO], _at(p["fecha"], ("r1", p["id"]), "16:10", "19:40"), att=atts, sig=False, body=_b(
        "Estimado proveedor:", "",
        f"Le informamos que con fecha {p['fecha']:%d.%m.%Y} se efectuó el pago N° {doc} a favor de BROTE SUR "
        f"COMUNICACION S.R.L. (CUIT {CUIT}), según el siguiente detalle:", "",
        f"Documento cancelado: FAC {t[-1]} {pv:04d}-{n:08d} del {p['inv_fecha']:%d.%m.%Y} - {ars(p['total'])}",
        *nc, *_ret_lines(p, "sap"),
        f"Importe transferido: {ars(p['pagado'])}", f"Cuenta de destino: {dest}", "",
        "Se adjunta el aviso de pago con los certificados de retención correspondientes.", "",
        "Este es un mensaje generado automáticamente. Por consultas comuníquese con Cuentas a Pagar: "
        "proveedores@lacteosdelplata.com.ar - Tel. (0351) 497-2100 int. 318.", "",
        "Lácteos del Plata S.A.", "Cuentas a Pagar"))
    return th


def _t_r3(p, atts, missing):
    op = f"0001-{RT.PAYNUM[p['id']]:08d}"
    t, pv, n = RT.inv_parts(p["inv"])
    th = Thread(f"CORREO-T-{p['id']}", f"Grupo Ribera Desarrollos S.A. - Orden de Pago {op}",
                labels={ADMIN: ["Cobranzas"]}, important=False, tipo="aviso_pago", ref=_pref(p))
    dest = f"al CVU {CVU}" if p["via"] == "cvu" else f"a la cuenta CBU {CBU}"
    th.add(K.RIB_PAGOS, [CARO], _at(p["fecha"], ("r3", p["id"]), "14:20", "17:40"), att=atts, sig=False, body=_b(
        "Señores", "BROTE SUR COMUNICACION S.R.L.", f"CUIT {CUIT}", "",
        f"Les informamos que el {p['fecha'].strftime('%d/%m/%Y')} se emitió a su favor la Orden de Pago N° {op}, "
        "con el siguiente detalle:", "",
        f"Comprobante cancelado: FAC {t[-1]} {pv:04d}-{n:08d} del {p['inv_fecha'].strftime('%d/%m/%Y')} - "
        f"{ars(p['total'])}",
        *_ret_lines(p, "ribera"),
        f"Importe transferido: {ars(p['pagado'])}", "",
        f"La transferencia se envió {dest}. Adjuntamos la orden de pago y los comprobantes de retención.", "",
        "Este es un mensaje automático, por favor no lo responda. Consultas: tesoreria@gruporibera.com.ar - "
        "(011) 4871-6600.", "",
        "Grupo Ribera Desarrollos S.A.", "Tesorería"))
    return th


def _t_r2(p, atts, missing):
    r = p["rets"][0]
    t_, pv, n = RT.inv_parts(p["inv"])
    scan = RT.r2_scan_time(r["certificado"], p["fecha"])
    w = _after(at(scan.date(), scan.strftime("%H:%M")), ("r2", p["id"]), 4, 75)
    rr = _rr("r2", p["id"])
    subj = rr.choice([f"Retención IIBB - Fact {n}", f"Ret IIBB fact {n}", "Constancia de retención IIBB",
                      f"Retención factura {n}"])
    th = Thread(f"CORREO-T-{p['id']}", subj, labels={ADMIN: ["Cobranzas"]}, important=False, tipo="aviso_pago",
                ref=_pref(p), nota="Certificado que nunca llegó a Drive: solo está en este correo." if missing else "")
    tarde = "Buenas tardes" if w.hour >= 13 else "Buen día"
    if rr.random() < 0.6:
        body = _b(f"{tarde},", "",
                  f"Adjunto la constancia de retención de Ingresos Brutos N° {r['certificado']} por "
                  f"{ars(r['importe'])}, correspondiente al pago de la factura A {pv:04d}-{n:08d} "
                  f"({ars(p['total'])}) que les transferimos el {_dm(p['fecha'])}.", "", "Saludos,")
    else:
        body = _b(f"{tarde} Carolina,", "",
                  f"Te mando escaneada la retención de IIBB del pago de la factura {n} (transferencia del "
                  f"{_dm(p['fecha'])} por {ars(p['pagado'])}).", "",
                  "El original firmado queda acá en la bodega, si lo necesitan avisame y lo mando con la próxima "
                  "encomienda.", "", "Saludos,")
    th.add(HUGO, [CARO], w, body, att=atts)
    if missing or rr.random() < 0.15:
        th.add(CARO, [HUGO], _after(w, ("r2r", p["id"]), 30, 200),
               _b("Recibida, gracias Hugo.", "", "Saludos,", "Carolina"))
    return th


def _t_p1(p, atts, missing):
    op = p["ref"]
    t_, pv, n = RT.inv_parts(p["inv"])
    th = Thread(f"CORREO-T-{p['id']}", f"Laboratorios Andina Farma S.A. - {op} - Certificados de retención",
                labels={ADMIN: ["Cobranzas"]}, important=False, tipo="aviso_pago", ref=_pref(p))
    th.add(ANDINA_AP, [CARO], _at(p["fecha"], ("p1", p["id"]), "10:30", "15:50"), att=atts, body=_b(
        "Estimado proveedor:", "",
        f"Le informamos que se efectuó el pago de la {op} por {ars(p['pagado'])}, acreditado el "
        f"{_dmy(p['fecha'])} en la cuenta informada (CVU {CVU}).", "",
        f"Comprobante cancelado: Factura A {pv:04d}-{n:08d} - {ars(p['total'])}", *_ret_lines(p, "p1"), "",
        "Adjuntamos los certificados de retención. También puede descargarlos desde el Portal de Proveedores con su "
        "CUIT y contraseña.", "", "Saludos cordiales,"))
    return th


def _t_p12(p, atts, missing):
    r = p["rets"][0]
    t_, pv, n = RT.inv_parts(p["inv"])
    th = Thread(f"CORREO-T-{p['id']}", f"Constancia de retención IIBB {r['certificado']} - Brote Sur",
                labels={ADMIN: ["Cobranzas"]}, important=False, tipo="aviso_pago", ref=_pref(p))
    if p["nc"]:
        nc = p["nc"][0]
        what = (f"practicada en el pago del saldo de la factura A {pv:04d}-{n:08d}, neto de la "
                f"{_inv_short(nc[0]).replace('Nota', 'nota')} ({ars(nc[2])})")
    else:
        what = f"practicada en el pago de la factura A {pv:04d}-{n:08d} ({p['desc'] or 'anticipo'})"
    w = _at(p["fecha"], ("p12", p["id"]), "11:00", "17:30")
    th.add(NG_AP, [CARO], w, att=atts, cc=[contact("P12")],
           body=_b(f"{_saludo(w)},", "",
                   f"Les adjuntamos la constancia de retención de Ingresos Brutos N° {r['certificado']} por "
                   f"{ars(r['importe'])}, {what}. Importe transferido el {_dmy(p['fecha'])}: {ars(p['pagado'])}.", "",
                   "Saludos,"))
    return th


AGENT_FN = {"R1": _t_r1, "R2": _t_r2, "R3": _t_r3, "P1": _t_p1, "P12": _t_p12}


def payment_threads():
    files, order = defaultdict(list), []
    for p, rets, rel, note in RT._plan():
        if note == "copia duplicada":   # Lácteos sent it once; the "(1)" copy is a Drive duplicate
            continue
        if p["id"] not in files:
            order.append(p)
        files[p["id"]].append((rets, rel))
    out = []
    for p in order:
        if p["id"] == "COB-0078":
            t = K.t_ribera_op()
            t.tipo, t.ref = "aviso_pago", _pref(p)
            out.append(t)
            continue
        atts, missing = [], False
        for rets, rel in files[p["id"]]:
            if rel:
                data = _read(os.path.join(RT.BASE_DIR, rel))
            else:
                data, missing = _rebuild(p, rets), True
            atts.append((_orig_name(p, rets), data))
        out.append(AGENT_FN[p["agent"]](p, atts, missing))
    return out + transfer_notes()


NOTE_OK = {c for c, x in CLI.items() if not x["withholds"]} - {"R5", "X1", "X2", "P9", "P12"}


def transfer_notes():
    """A few clients without withholdings say they paid ("te transferí")."""
    out = []
    for c in COB:
        code = c["client"]
        if code not in NOTE_OK or RET_BY_COB.get(c["id"]) or _rr("note", c["id"]).random() > 0.16:
            continue
        invs = [INV_BY_ID[a["comprobante"]] for a in APL_BY_COB[c["id"]]]
        d = dd(c["fecha"])
        apx, con = ap(code), contact(code)
        who = apx or con
        rr = _rr("note-t", c["id"])
        labs = " y la ".join(_lab(i) for i in invs)
        me = CARO if d < LUCHO_START or rr.random() < 0.4 else LUCHO
        w = _at(d, ("note", c["id"]), "10:15", "17:45")
        if apx:
            hi = _ap_first(code)
            body = _b(f"{_saludo(w)}," if not hi else f"Hola {_sign(me)}, {_saludo(w).lower()}.", "",
                      f"Les informamos que en el día de hoy se transfirió {ars(c['importe'])} correspondiente a la "
                      f"{labs}.", "", "Saludos,", hi or apx.name)
        elif c["canal"] == "mp_link":
            body = _b("Hola Caro!" if me is CARO else "Hola Luciano!", "", f"Ya pagué por el link de Mercado Pago la {labs} ({ars(c['importe'])}).", "",
                      "Gracias!", _first(con.name))
        else:
            body = _b(rr.choice(["Hola Caro, ¿cómo va?", "Hola Carolina!", "Buenas Caro!"]) if me is CARO else
                      "Hola Luciano!", "",
                      f"Te aviso que hoy te transferí {ars(c['importe'])} por la {labs}.", "",
                      rr.choice(["Saludos!", "Abrazo,", "Gracias!"]), _first(con.name))
        inv0 = invs[0]
        t = Thread(f"CORREO-T-NOTA-{c['id']}", rr.choice([f"Pago {_lab(inv0)}", f"Transferencia factura {int(inv0['numero'])}",
                                                          "Pago factura", f"Pago {MESES[d.month - 1]}"]),
                   labels={ADMIN: ["Cobranzas"]}, important=False, tipo="aviso_pago",
                   ref=";".join([c["id"]] + [i["id"] for i in invs]))
        t.add(who, [me], w, body, sig=False)
        if rr.random() < 0.5:
            t.add(me, [who], _after(w, ("note-r", c["id"]), 20, 180),
                  _b(rr.choice(["Recibido, muchas gracias!", "Gracias, ya lo vemos acreditado.",
                                "Perfecto, gracias por avisar."]), "", "Saludos,", _sign(me)))
        out.append(t)
    return out


# ------------------------------------------------------------------ received invoices
WHAT_FL = {"S01": "las fotos", "S02": "las ilustraciones", "S03": "el motion", "S04": "el desarrollo",
           "S06": "la locución", "S07": "la traducción", "S08": "la redacción", "S11": "el diseño UX/UI",
           "S12": "las fotos de producto", "S13": "la producción de moda", "S14": "la animación 3D"}
MONTHLY_FL = {"S05": "los retoques", "S09": "el community de apoyo", "S10": "la edición de reels"}


def _rec_nro(r):
    return f"{int(r['pv']):05d}-{int(r['numero']):08d}"


def _rec_key(r):
    return f"CORREO-T-{r['tipo']}-{int(r['numero'])}-{r['proveedor']}"


def _rec_pdf(r):
    p = A.received_path(r)
    return os.path.basename(p), _read(p)


def _proj_txt(r):
    pr = PROY.get(r["project"])
    cl = CLI.get(r["client"])
    if pr and cl:
        return f"«{pr['name']}» de {cl['trade_name']}"
    return r["concepto"].split(" – ")[-1]


def _tail_mes(r):
    return r["concepto"].split(" – ")[-1] if " – " in r["concepto"] else _mes(dd(r["fecha"]))


def _reply_paid(t, r, w, to, key, name=None):
    """Administration answers with the payment date of pagos.csv. name: who they greet (None: no name)."""
    d = dd(r["fecha"])
    rd = _bd_after(d) if (w.hour >= 12 or d.weekday() >= 5) else _bd(d)
    pays = PAG_BY_REC[r["id"]]
    pd = dd(pays[0]["fecha"]) if pays else None
    if pd and pd < d:
        return
    if pd and pd < rd:
        rd = pd
    rw = _at(rd, ("rec-r",) + tuple(key), "09:10", "12:30")
    if rw <= w:
        rw = _after(w, ("rec-r2",) + tuple(key), 35, 150)
    if rw.date() > END:
        return
    me = _admin(rw.date(), key)
    rr = _rr("rec-r", *key)
    hi = f"Hola {name}, recibida." if name else "Recibida, gracias."
    if pd is None:
        txt = f"{hi} Queda para el próximo pago."
    elif pd > rw.date():
        txt = rr.choice([f"{hi} Sale con los pagos del {_dia(pd)}.",
                         f"{hi} La transferencia sale el {_dia(pd)}.",
                         f"{hi} Se transfiere el {_dia(pd)}."])
    elif pd == rw.date():
        txt = rr.choice([f"{hi} Ya la transferimos hoy.", f"{hi} Sale hoy por Mercado Pago."])
    else:
        txt = f"{hi} Ya la transferimos el {_dm(pd)}."
    t.add(me, [to], rw, _b(txt, "", "Saludos,", _sign(me)))


def _t_mt(r, has_pdf):
    """Monotributistas (freelancers, the landlord, the lawyer) invoice from ARCA and mail the PDF themselves."""
    code = r["proveedor"]
    s = SUP[code]
    d = dd(r["fecha"])
    who = Party(s["name"], s["email"], "gmail", "es")
    h = R("fl-habit", code)
    greet = h.choice(["Hola Caro!", "Hola Carolina, ¿cómo estás?", "Buenas Caro, ¿todo bien?", "Hola Caro, ¿cómo va?"])
    bye = h.choice(["Gracias!", "Saludos!", "Abrazo!", "Gracias, saludos."])
    style = h.randint(0, 3)
    fn = _first(s["name"])
    rr = _rr("mt", r["id"])
    to = LUCHO if d >= LUCHO_START and rr.random() < 0.25 else CARO
    if d >= LUCHO_START and to is CARO and rr.random() < 0.3:
        greet = greet.replace("Caro", "Caro y Luciano").replace("Carolina,", "Carolina y Luciano,")
    if to is LUCHO:
        greet = h.choice(["Hola Luciano!", "Hola Luciano, ¿cómo estás?"])
    evening = d.weekday() >= 5 or rr.random() < 0.55
    w = _at(d, ("mt", r["id"]), "18:30", "23:10") if evening else _at(d, ("mt", r["id"]), "09:40", "17:50")
    if code == "S19":
        subj = f"Alquiler {_tail_mes(r)} - Gorriti 4870"
        text = (f"Adjunto la factura del alquiler de {_tail_mes(r)}. El importe de este mes es {ars(r['total'])}."
                if has_pdf else
                f"Ya emití la factura del alquiler de {_tail_mes(r)} por {ars(r['total'])}; la tienen en ARCA. "
                "Esta vez no la pude descargar en PDF.")
        greet, bye = f"Carolina, {_saludo(w).lower()}.", "Saludos,\nRaúl Benegas"
    elif code == "S23":
        subj = h.choice(["Honorarios", "Factura honorarios"]) + f" - {r['concepto'].split(': ', 1)[-1]}"
        text = (f"Te adjunto la factura por {r['concepto'].split(': ', 1)[-1].lower()}, por {ars(r['total'])}."
                if has_pdf else
                f"Ya emití la factura por {r['concepto'].split(': ', 1)[-1].lower()} ({ars(r['total'])}); "
                "te tiene que aparecer en Mis Comprobantes.")
        greet, bye = f"{_saludo(w)} Carolina, ¿cómo estás?", "Saludos,\nPaula"
    else:
        if code in MONTHLY_FL:
            what = f"{MONTHLY_FL[code]} de {_tail_mes(r)}"
        else:
            what = f"{WHAT_FL.get(code, 'el trabajo')} de {_proj_txt(r)}"
        subj = [f"Factura {_mes(d)}", f"Factura {s['name']} - {_mes(d)}", f"Factura C {_rec_nro(r)}",
                f"{s['specialty']} - factura {MESES[d.month - 1]}"][style]
        if has_pdf:
            text = rr.choice([f"Te paso la factura por {what}.", f"Te mando la factura de {what}.",
                              f"Adjunto la factura por {what}. Son {ars(r['total'])}."])
        else:
            text = rr.choice([f"Ya te hice la factura por {what} ({ars(r['total'])}). No me deja bajar el PDF, pero "
                              "te tiene que aparecer en ARCA, en Mis Comprobantes.",
                              f"Te aviso que ya emití la factura por {what}, por {ars(r['total'])}. La ves en Mis "
                              "Comprobantes; si necesitás el PDF avisame y lo pido de nuevo."])
        bye = f"{bye}\n{fn}"
        if code == "S05":   # as in the approved sample (FC 552): "Pau", subject "Factura <mes> - Paula Medina"
            subj = f"Factura {_tail_mes(r).split()[0]} - Paula Medina"
            greet = "Hola Caro! ¿Cómo estás?" if to is CARO else "Hola Luciano! ¿Cómo estás?"
            fn, bye = "Pau", "Cualquier cosa me avisás. Gracias!\nPau"
            cl = CLI[r["client"]]["trade_name"] if r["client"] else ""
            cl = "Lácteos" if r["client"] == "R1" else cl
            if has_pdf:
                text = f"Te paso la factura de {_tail_mes(r)} por los retoques" + (f" de {cl}." if cl else ".")
    t = Thread(_rec_key(r), subj, labels={ADMIN: ["Proveedores"]}, important=False, tipo="factura_recibida",
               ref=r["id"], nota="" if has_pdf else "Sin PDF: la factura solo está en Mis Comprobantes.")
    t.add(who, [to], w, _b(greet, "", text, "", bye), att=[_rec_pdf(r)] if has_pdf else [])
    if code == "S19" or rr.random() < 0.38:
        _reply_paid(t, r, w, who, (r["id"],), name=None if code == "S19" else fn)
    return t


SUP_PERSON = {"S15": ("Marina Quintana", "Administración"), "S18": (None, "Administración"),
              "S17": ("Lorena", None)}


def _t_company(r):
    code = r["proveedor"]
    s = SUP[code]
    d = dd(r["fecha"])
    n = f"{int(r['pv']):04d}-{int(r['numero']):08d}"
    proj = _proj_txt(r) if r["project"] else ""
    tot = ars(r["total"])
    style = "plain" if code in ("S16", "S25") else "outlook" if code in ("S15", "S18", "S24") else "gmail"
    who = Party(s["name"].split(" S.")[0].replace(" Compañía de Seguros", ""), s["email"], style)
    if code == "S15":
        subj, body = f"Faro Films - Factura A {n}", _b(
            "Hola Carolina, ¿cómo estás?", "",
            f"Te adjuntamos la factura A {n} por la producción audiovisual de {proj}. Total {tot}, a 30 días de la "
            "fecha de factura.", "", "Cualquier consulta, a disposición.", "",
            "Saludos,", "Marina Quintana", "Administración - Faro Films S.R.L.")
    elif code == "S16":
        subj, body = f"Envío de comprobante electrónico FAC A {n}", _b(
            "Sr. Cliente:", "",
            f"Adjuntamos el comprobante electrónico FAC A {n} de fecha {_dmy(d)} por un importe de {tot}.", "",
            "Condición de venta: 30 días fecha de factura.", "",
            "Este correo fue enviado automáticamente desde nuestro sistema de gestión. Por favor no responda a esta "
            "dirección. Consultas: (011) 4931-0457.", "", "Imprenta Gráfica Belgrano S.A.")
    elif code == "S17":
        subj, body = f"Factura catering {_dm(d)}", _b(
            "Hola! ¿Cómo están?", "",
            f"Les paso la factura del catering de la jornada de rodaje ({proj}). Total {tot}. Los datos para "
            "transferir están en la factura.", "", "Gracias por elegirnos!", "Lorena - Sabores de Palermo")
    elif code == "S18":
        subj, body = f"Rental Luz y Cámara - Factura A {n}", _b(
            "Buenos días,", "",
            f"Adjuntamos la factura A {n} correspondiente al alquiler de equipos de iluminación y cámara para "
            f"{proj}. Importe total: {tot}. Vencimiento: 30 días fecha de factura.", "",
            "Saludos cordiales,", "Administración", "Rental Luz y Cámara S.A.")
    elif code == "S24":
        subj, body = f"Mensajería Rápida Palermo - Factura {MESES[d.month - 1]} {d.year}", _b(
            "Estimados,", "",
            f"Adjuntamos la factura A {n} por los envíos del período, por {tot}. El detalle de envíos está "
            "disponible en el portal de clientes.", "", "Saludos,", "Facturación", "Mensajería Rápida Palermo S.R.L.")
    elif code == "S25":
        subj, body = f"Librería Comercial Thames - Factura A {n}", _b(
            "Estimado cliente:", "",
            f"Adjuntamos su factura A {n} correspondiente al pedido entregado. Importe: {tot}. Condición: cuenta "
            "corriente 15 días.", "", "Gracias por su compra.", "Librería Comercial Thames S.A. - Thames 1885, CABA")
    else:  # S26
        subj, body = f"Cafetería Andes - Factura {MESES[d.month - 1]}", _b(
            "Hola, ¿cómo están?", "",
            f"Les enviamos la factura A {n} del mes: café en grano, insumos y el comodato de la máquina. Total "
            f"{tot}. Pueden abonar por transferencia dentro de los 10 días.", "",
            "Saludos,", "Cobranzas - Cafetería Distribuidora Andes")
    t = Thread(_rec_key(r), subj, labels={ADMIN: ["Proveedores"]}, important=False, tipo="factura_recibida",
               ref=r["id"])
    w = _at(d, ("co", r["id"]), "09:30", "17:30")
    t.add(who, [CARO], w, body, att=[_rec_pdf(r)], sig=False)
    if code not in ("S16", "S25") and _rr("co-r", r["id"]).random() < 0.22:
        _reply_paid(t, r, w, who, (r["id"],), name={"S15": "Marina", "S17": "Lorena"}.get(code))
    return t


def _t_debit(r):
    """S20, S21, S27 bill through their portals with automatic bank debit: a notice, never a PDF."""
    code = r["proveedor"]
    s = SUP[code]
    d = dd(r["fecha"])
    n = f"{int(r['pv']):04d}-{int(r['numero']):08d}"
    pays = PAG_BY_REC[r["id"]]
    deb = dd(pays[0]["fecha"]) if pays else _bd(d + TD(days=10))
    mes = _tail_mes(r)
    if code == "S20":
        who = Party("Fibra Urbana", s["email"], "plain")
        subj = f"Tu factura de {MESES[d.month - 1]} ya está disponible"
        body = _b("Hola, BROTE SUR COMUNICACION S.R.L.", "", f"Tu factura de {mes} ya está disponible.", "",
                  f"Factura: A {n}", f"Fecha de emisión: {_dmy(d)}", f"Importe: {ars(r['total'])}",
                  "N° de cliente: 2084471", "",
                  f"El importe se debitará automáticamente de tu cuenta el {_dmy(deb)}.", "",
                  "Podés ver y descargar tus facturas desde Mi Fibra, en la sección Facturación.", "",
                  "Fibra Urbana S.A.", "Este es un mensaje automático. No respondas a este correo.")
        unread = _rr("deb", r["id"]).random() < 0.5
    elif code == "S21":
        who = Party("Limpiezas Integrales Norte", s["email"], "outlook")
        subj = f"Factura servicio de limpieza - {mes}"
        body = _b("Buenos días,", "",
                  f"Les informamos que se emitió la factura A {n} por el servicio de limpieza de oficina de {mes}, "
                  f"por {ars(r['total'])}.", "",
                  f"Según la adhesión al débito directo, el importe se debitará de su cuenta bancaria el {_dmy(deb)}. "
                  "La factura se encuentra disponible en ARCA (Mis Comprobantes).", "",
                  "Saludos cordiales,", "Administración", "Limpiezas Integrales Norte S.R.L.")
        unread = _rr("deb", r["id"]).random() < 0.3
    else:
        who = Party("Seguros del Litoral", s["email"], "plain")
        subj = f"Aviso de débito - Póliza Integral de Comercio N° 07-114582 - {mes.split(' ', 2)[-1]}"
        body = _b("Estimado asegurado:", "",
                  f"Le informamos que se emitió la factura A {n} correspondiente a la {r['concepto'].split(' – ')[-1]} "
                  f"de su póliza Integral de Comercio N° 07-114582 (Gorriti 4870, 2° piso, CABA), por "
                  f"{ars(r['total'])}.", "",
                  f"El importe será debitado de la cuenta adherida el {_dmy(deb)}.", "",
                  "La factura electrónica puede consultarse en ARCA. Ante cualquier consulta, comuníquese con su "
                  "productor asesor.", "",
                  "Seguros del Litoral Compañía de Seguros S.A.", "Gerencia de Cobranzas")
        unread = _rr("deb", r["id"]).random() < 0.3
    t = Thread(_rec_key(r), subj, labels={ADMIN: ["Proveedores"]}, important=False, tipo="factura_recibida",
               ref=r["id"] + (f";{pays[0]['id']}" if pays else ""), unread=unread,
               nota="Débito automático; sin PDF (la factura solo está en Mis Comprobantes).")
    t.add(who, [CARO], _at(d, ("deb", r["id"]), "06:10", "09:20"), body, sig=False)
    return t


def received_threads():
    out = []
    for r in sorted(REC, key=lambda x: (x["fecha"], x["id"])):
        code = r["proveedor"]
        if r["id"] == "FC 00003-00000552 S05":
            t = K.t_freelance_paula()
            t.tipo, t.ref = "factura_recibida", r["id"]
            out.append(t)
        elif code == "S22":
            continue   # with the accounting firm
        elif code in A.NO_PDF_SUPPLIERS:
            out.append(_t_debit(r))
        elif A.uses_arca(code):
            has = A.received_has_pdf(r)
            if has or _rr("mt-nopdf", r["id"]).random() < 0.5:
                out.append(_t_mt(r, has))
        elif A.received_has_pdf(r):
            out.append(_t_company(r))
    return out


# ------------------------------------------------------------------ accounting firm (S22)
EST_DOM = SUP["S22"]["email"].split("@")[1]
EST_SIG = "Sarmiento & Galván S.R.L. - Estudio Contable\nAv. Callao 1046, 5° · C1023 CABA · Tel. (011) 4815-2290"
MARTIN = Party("Martín E. Sarmiento", f"msarmiento@{EST_DOM}", "outlook", "es", f"Cdor. Martín E. Sarmiento\nSocio\n{EST_SIG}")
ROMINA = Party("Romina Paredes", f"sueldos@{EST_DOM}", "outlook", "es", f"Romina Paredes\nÁrea laboral\n{EST_SIG}")
GONZALO = Party("Gonzalo Ibarra", f"impuestos@{EST_DOM}", "outlook", "es", f"Gonzalo Ibarra\nÁrea impositiva\n{EST_SIG}")
EST_FACT = Party("Sarmiento & Galván - Administración", SUP["S22"]["email"], "outlook")
L_EST = {ADMIN: ["Estudio contable"]}


def _per(s):
    m, y = s.split("/")
    return int(y), int(m)


def _caro_paid(t, d, key, att, to, cc=(), extra=""):
    w = _after(_paid_at(d, key), ("paid",) + tuple(key), 2, 35)
    rr = _rr("paid-t", *key)
    t.add(CARO, to, w, _b(rr.choice(["Pagado. Te adjunto el comprobante.", "Listo, pagado. Va el comprobante.",
                                     "Pagado, te adjunto el comprobante del banco."]), "", extra or None,
                          "" if extra else None, "Saludos,", "Carolina"), cc=list(cc), att=[att])


def _payroll():
    out = []
    liqs = defaultdict(list)
    for x in rows("sueldos.csv"):
        liqs[(x["periodo"], x["tipo"], x["fecha_pago"], x["liquidacion"])].append(x)
    for (per, kind, fpago, label), xs in sorted(liqs.items(), key=lambda kv: kv[0][2]):
        y, m = _per(per)
        pay = dd(fpago)
        liq = SU.liq_date(y, m, kind)
        folder = SU.sueldo_dir(y, m)
        rec = os.path.join(folder, SU.recibos_name(y, m, kind))
        res = os.path.join(folder, f"Resumen liquidacion SAC{'1' if m == 6 else '2'}-{y}.xlsx" if kind == "sac"
                           else f"Resumen liquidacion {m:02d}-{y}.xlsx")
        neto = sum(money(x["neto"]) for x in xs)
        gan = [money(x["ganancias"]) for x in xs if money(x["ganancias"])]
        sac = kind == "sac"
        subj = (f"Liquidación SAC {'1°' if m == 6 else '2°'} semestre {y}" if sac else
                f"Liquidación sueldos {MESES[m - 1]} {y}")
        t = Thread(f"CORREO-T-SUELDOS-{y}{m:02d}{'-SAC' if sac else ''}", subj, labels={ADMIN: ["Sueldos"]},
                   tipo="estudio_contable", ref=f"sueldos {label}", confidencial=True)
        what = f"del aguinaldo del {'primer' if m == 6 else 'segundo'} semestre" if sac else f"de {MESES[m - 1]} {y}"
        alta = ("Este mes ya incluye a Luciano Ferreyra, con alta desde el 02/03." if (y, m, kind) == (2026, 3, "mensual")
                else None)
        w = _at(liq, ("liq", per, kind), "15:10", "18:45")
        t.add(ROMINA, [CARO], w, att=[_att(rec), _att(res)], body=_b(
            "Hola Carolina, ¿cómo estás?", "", f"Te paso la liquidación {what}:", "",
            "- Recibos de sueldo (original y duplicado), para la firma.", "- Resumen de la liquidación en Excel.", "",
            f"Son {len(xs)} recibos. Total neto a depositar: {ars(neto)}. Fecha de pago: {_dia(pay)}.",
            f"En {len(gan)} recibos hay retención de Ganancias, {ars(sum(gan))} en total; va en el SICORE de "
            f"{MESES[m - 1]}." if gan else None,
            alta, "", "Cualquier duda me avisás.", "", "Saludos,"))
        rr = _rr("liq-r", per, kind)
        txt = rr.choice([f"Gracias Romi. Las transferencias salen el {_dia(pay)}.",
                         f"Gracias Romi, recibido. Pago el {_dia(pay)} y te mando los duplicados firmados la semana "
                         "que viene.",
                         f"Perfecto, gracias. Lo reviso y el {_dia(pay)} hacemos las transferencias."])
        t.add(CARO, [ROMINA], _after(w, ("liq-r", per, kind), 40, 170), _b(txt, "", "Saludos,", "Carolina"))
        out.append(t)
    return out


def _f931():
    out = []
    for x in rows("cargas_sociales_931.csv"):
        y, m = _per(x["periodo"])
        pres, due = dd(x["presentacion"]), dd(x["vencimiento"])
        folder = SU.sueldo_dir(y, m)
        f931 = f"F931 {m:02d}-{y}.pdf" if R("f931n", y, m).random() < 0.7 else f"931 {MESES[m - 1][:3]} {y}.pdf"
        vep = (f"VEP 931 {m:02d}-{y} pagado.pdf" if R("vepn", y, m).random() < 0.6
               else f"comprobante pago 931 {MESES[m - 1]}.pdf")
        t = Thread(f"CORREO-T-F931-{y}{m:02d}", f"F.931 {m:02d}/{y} - VEP", labels={ADMIN: ["Sueldos"]},
                   tipo="estudio_contable", ref=f"F.931 {x['periodo']};VEP {x['vep']}")
        w = _at(pres, ("931", y, m), "15:30", "18:40")
        t.add(ROMINA, [CARO], w, att=[_att(os.path.join(folder, f931))], body=_b(
            "Carolina:", "", f"Te adjunto el acuse del F.931 de {MESES[m - 1]} {y}, presentado hoy ({x['empleados']} "
                            "empleados).", "",
            f"Total a pagar: {ars(x['total'])}", f"VEP N° {x['vep']}", f"Vence: {_dia(due)}", "", "Saludos,"))
        _caro_paid(t, due, ("931", y, m), _att(os.path.join(folder, vep)), [ROMINA])
        out.append(t)
    return out


def _taxes():
    out = []
    imp = rows("impuestos.csv")
    for x in imp:
        tax = x["impuesto"]
        if tax not in ("IVA", "IIBB CABA", "SICORE Ganancias 4ta. cat."):
            continue
        y, m = _per(x["periodo"])
        pres, due = dd(x["presentacion"]), dd(x["vencimiento"])
        pay, favor = money(x["a_pagar"]), money(x["saldo_a_favor"])
        mes = f"{MESES[m - 1]} {y}"
        if tax == "IVA":
            pt = os.path.join(IM.iva_dir(y), f"PT IVA {m:02d}-{y}.xlsx")
            acu = os.path.join(IM.iva_dir(y), f"IVA {m:02d}-{y} acuse F2051.pdf" if R("ivan", y, m).random() < 0.75
                               else f"acuse iva {MESES[m - 1]} {y}.pdf")
            vep = os.path.join(IM.iva_dir(y), f"VEP IVA {m:02d}-{y}.pdf" if R("vivan", y, m).random() < 0.7
                               else f"pago iva {MESES[m - 1][:3]} {str(y)[2:]}.pdf")
            t = Thread(f"CORREO-T-IVA-{y}{m:02d}", f"IVA {m:02d}/{y} - papel de trabajo", labels=L_EST,
                       tipo="estudio_contable", ref=f"IVA {x['periodo']}" + (f";VEP {x['comprobante']}" if pay else ""))
            w1 = _at(_bd_before(pres, 2), ("iva1", y, m), "16:00", "18:50")
            t.add(GONZALO, [CARO], w1, att=[_att(pt)], body=_b(
                "Hola Carolina, ¿cómo estás?", "",
                f"Te paso el papel de trabajo de IVA {mes}, armado con los libros de Colppy.", "",
                f"Débito fiscal: {ars(x['determinado'])}",
                f"Crédito fiscal y retenciones computables: {ars(x['deducciones'])}",
                f"Saldo a pagar: {ars(pay)}" if pay else f"Saldo a favor: {ars(favor)}", "",
                f"Si no tenés comentarios, lo presentamos el {_dia(pres)}.", "", "Saludos,"))
            w2 = _at(pres, ("iva2", y, m), "15:00", "18:20")
            if pay:
                t.add(GONZALO, [CARO], w2, att=[_att(acu)], body=_b(
                    "Presentado. Te adjunto el acuse.", "",
                    f"VEP N° {x['comprobante']} por {ars(pay)}, vence el {_dia(due)}.", "", "Saludos,"))
                _caro_paid(t, due, ("iva", y, m), _att(vep), [GONZALO])
            else:
                t.add(GONZALO, [CARO], w2, att=[_att(acu)], body=_b(
                    f"Presentado sin saldo a pagar: queda un saldo a favor de {ars(favor)} para el período "
                    "siguiente. Te adjunto el acuse.", "", "Saludos,"))
        elif tax == "IIBB CABA":
            ddjj = os.path.join(IM.iibb_dir(y), f"DDJJ IIBB {m:02d}-{y}.pdf" if R("iibn", y, m).random() < 0.7
                                else f"IIBB anticipo {m} {y}.pdf")
            bol = os.path.join(IM.iibb_dir(y), f"Pago IIBB {m:02d}-{y}.pdf" if R("piibn", y, m).random() < 0.65
                               else f"comprobante iibb {MESES[m - 1]}.pdf")
            t = Thread(f"CORREO-T-IIBB-{y}{m:02d}", f"IIBB CABA {m:02d}/{y} - DDJJ y boleta", labels=L_EST,
                       tipo="estudio_contable",
                       ref=f"IIBB CABA {x['periodo']}" + (f";boleta {x['comprobante']}" if pay else ""))
            w = _at(pres, ("iibb", y, m), "15:00", "18:30")
            t.add(GONZALO, [CARO], w, att=[_att(ddjj)], body=_b(
                "Carolina:", "", f"Te adjunto la DDJJ de Ingresos Brutos CABA de {mes}, presentada hoy.", "",
                f"Impuesto determinado: {ars(x['determinado'])}",
                f"Retenciones sufridas computadas: {ars(x['deducciones'])}",
                (f"A pagar: {ars(pay)} - boleta N° {x['comprobante']}, vence el {_dia(due)}." if pay else
                 f"Sin saldo a pagar; queda un saldo a favor de {ars(favor)}."), "", "Saludos,"))
            if pay:
                _caro_paid(t, due, ("iibb", y, m), _att(bol), [GONZALO])
        else:
            vep = os.path.join(IM.IMP, "SICORE", str(y), f"VEP SICORE ganancias 4ta {m:02d}-{y}.pdf")
            t = Thread(f"CORREO-T-SICORE-{y}{m:02d}", f"SICORE {m:02d}/{y} - VEP", labels=L_EST,
                       tipo="estudio_contable", ref=f"SICORE {x['periodo']};VEP {x['comprobante']}")
            w = _at(pres, ("sicore", y, m), "15:20", "18:40")
            t.add(GONZALO, [CARO], w, body=_b(
                "Carolina:", "",
                f"Te paso el VEP de SICORE de {mes}: retenciones de Ganancias de 4ta. categoría practicadas en los "
                "sueldos.", "", f"Importe: {ars(pay)}", f"VEP N° {x['comprobante']}", f"Vence: {_dia(due)}", "",
                "Saludos,"))
            _caro_paid(t, due, ("sicore", y, m), _att(vep), [GONZALO])
        out.append(t)
    return out


def _ganancias():
    out = []
    imp = rows("impuestos.csv")
    pays = {g[0]: g for g in IM.gan_payments()}   # label -> (lab, folder, amount, date, key, periodo, sub)
    ddjj = {x["periodo"]: x for x in imp if x["impuesto"] == "Ganancias sociedades (DDJJ)"}
    rows_pay = [x for x in imp if x["impuesto"] == "Ganancias sociedades (pago)"]
    nxt = defaultdict(list)
    for x in rows_pay:
        if x["detalle"].startswith("Anticipo"):
            nxt[x["detalle"].split()[-1]].append(x)
    for yr, x in sorted(ddjj.items()):
        y = int(yr)
        pres, due = dd(x["presentacion"]), dd(x["vencimiento"])
        acu = os.path.join(IM.GAN_DIR, f"DDJJ {y}", f"F713 Ganancias {y} acuse.pdf")
        ants = sorted(nxt[str(y + 1)], key=lambda r: r["vencimiento"])
        saldo_row = [r for r in rows_pay if r["detalle"] == f"Saldo DDJJ Ganancias {y}"]
        t = Thread(f"CORREO-T-GAN-DDJJ-{y}", f"DDJJ Ganancias {y} - Brote Sur Comunicación S.R.L.",
                   labels={ADMIN: ["Estudio contable"], VALE.email: ["Estudio contable"]}, tipo="estudio_contable",
                   ref=f"Ganancias DDJJ {y}" + (f";VEP {saldo_row[0]['comprobante']}" if saldo_row else ""))
        pay, favor = money(x["a_pagar"]), money(x["saldo_a_favor"])
        if ants:
            a1 = ants[0]
            rest = [money(a["a_pagar"]) for a in ants[1:]]
            ant_txt = (f"Los anticipos de {y + 1} arrancan en junio: el primero es de {ars(a1['a_pagar'])}, con "
                       f"vencimiento el {_dmy(dd(a1['vencimiento']))}" +
                       (f", y los siguientes de {ars(rest[0])}." if rest else "."))
        else:
            ant_txt = None
        w = _at(pres, ("gan", y), "16:30", "19:10")
        t.add(MARTIN, [VALE, CARO], w, att=[_att(acu)], body=_b(
            "Valeria, Carolina:", "",
            f"Les adjunto el acuse de la declaración jurada de Ganancias {y} de la sociedad, presentada hoy.", "",
            f"Impuesto determinado: {ars(x['determinado'])}",
            f"Anticipos, retenciones y percepciones computables: {ars(x['deducciones'])}",
            f"Saldo a pagar: {ars(pay)}" if pay else f"Saldo a favor: {ars(favor)}", "",
            (f"El VEP del saldo ya está generado (N° {saldo_row[0]['comprobante']}) y vence mañana, {_dia(due)}."
             if pay else "No hay saldo a pagar. El saldo a favor queda en la cuenta de la sociedad; más adelante "
                         "vemos si conviene usarlo para compensar."),
            ant_txt, "", "Cualquier consulta, a disposición.", "", "Saludos,"))
        wv = _after(w, ("gan-v", y), 35, 150)
        t.add(VALE, [MARTIN], wv, cc=[CARO], sig=False, body=_b(
            "Gracias Martín." + (" Caro, pagalo mañana temprano así no se nos pasa." if pay else ""), "", "V."))
        if pay:
            lab = f"Saldo DDJJ Ganancias {y}"
            g = pays[lab]
            _caro_paid(t, due, g[4], _att(os.path.join(IM.GAN_DIR, g[1], f"VEP {lab}.pdf")), [VALE, MARTIN])
        out.append(t)
    for x in rows_pay:
        lab = x["detalle"]
        if lab.startswith("Saldo"):
            continue
        g = pays[lab]
        pres, due = dd(x["presentacion"]), dd(x["vencimiento"])
        k = lab.split()[1]
        t = Thread(f"CORREO-T-GAN-ANT-{g[5]}-{int(k):02d}", f"{lab} - VEP", labels=L_EST, tipo="estudio_contable",
                   ref=f"{lab};VEP {x['comprobante']}")
        w = _at(pres, ("ant", lab), "15:10", "18:40")
        t.add(GONZALO, [CARO], w, body=_b(
            "Carolina:", "", f"Te paso el VEP del anticipo N° {k} de Ganancias (período fiscal {g[5]}).", "",
            f"Importe: {ars(x['a_pagar'])}", f"VEP N° {x['comprobante']}", f"Vence: {_dia(due)}", "", "Saludos,"))
        _caro_paid(t, due, g[4], _att(os.path.join(IM.GAN_DIR, g[1], f"VEP {lab}.pdf")), [GONZALO])
        out.append(t)
    return out


def _estudio_invoices():
    out = []
    for r in sorted((x for x in REC if x["proveedor"] == "S22"), key=lambda x: x["fecha"]):
        if not A.received_has_pdf(r):
            continue   # only in Mis Comprobantes
        d = dd(r["fecha"])
        n = f"{int(r['pv']):04d}-{int(r['numero']):08d}"
        t = Thread(_rec_key(r), f"Sarmiento & Galván - Factura A {n} - Honorarios {_tail_mes(r)}",
                   labels={ADMIN: ["Proveedores", "Estudio contable"]}, important=False, tipo="factura_recibida",
                   ref=r["id"])
        w = _at(d, ("est-f", r["id"]), "10:00", "13:10")
        t.add(EST_FACT, [CARO], w, att=[_rec_pdf(r)], sig=False, body=_b(
            "Estimados:", "",
            f"Adjuntamos la factura A {n} correspondiente a los honorarios contables e impositivos de {_tail_mes(r)}, "
            f"por {ars(r['total'])} (neto {ars(r['neto'])} + IVA {ars(r['iva'])}).", "",
            "Forma de pago: transferencia bancaria dentro de los 15 días de recibida la factura. Los datos de la "
            "cuenta figuran en el comprobante.", "",
            "Saludos cordiales,", "Sarmiento & Galván S.R.L.", "Administración"))
        if _rr("est-r", r["id"]).random() < 0.3:
            _reply_paid(t, r, w, EST_FACT, (r["id"],))
        out.append(t)
    return out


def estudio_threads():
    return _payroll() + _f931() + _taxes() + _ganancias() + _estudio_invoices()


# ------------------------------------------------------------------ corporate card
BANK = Party("Plata Austral Empresas", "resumenes@plataaustral.com.ar", "plain")


def card_threads():
    by_m = defaultdict(list)
    for x in TAR:
        by_m[x["fecha"][:7]].append(x)
    months = [(2024, 12, F.CARD_DIC_2024)] + [(int(k[:4]), int(k[5:]), sum(money(x["importe_ars"]) for x in v))
                                              for k, v in sorted(by_m.items())]
    out = []
    for y, m, tot in months:
        close = F.month_end(y, m)
        due = close + TD(days=10)
        sent = close + TD(days=_rr("tc", y, m).randint(2, 4))
        if sent > END:
            continue
        t = Thread(f"CORREO-T-TC-{y}{m:02d}", "Tu resumen de Visa Business ya está disponible",
                   labels={ADMIN: ["Banco"]}, important=False, tipo="tarjeta", ref=f"gastos_tarjeta {y}-{m:02d}",
                   unread=_rr("tc-u", y, m).random() < 0.4)
        t.add(BANK, [CARO], _at(sent, ("tc", y, m), "05:40", "08:10"), sig=False, body=_b(
            "Hola, BROTE SUR COMUNICACION S.R.L.", "",
            "Ya podés consultar el resumen de tu tarjeta Visa Business terminada en 4417.", "",
            f"Fecha de cierre: {_dmy(close)}", f"Fecha de vencimiento: {_dmy(due)}", f"Saldo a pagar: {ars(tot)}", "",
            f"El saldo se debitará automáticamente de tu cuenta corriente en pesos terminada en {CBU[-4:]} en la fecha "
            "de vencimiento.", "",
            "Para ver el detalle de consumos ingresá a Plata Austral Empresas > Tarjetas > Resúmenes.", "",
            "Este es un mensaje automático. Por favor, no lo respondas.", f"{BANCO}"))
        out.append(t)
    return out


# ------------------------------------------------------------------ collection reminders
NO_REMIND_CLIENTS = {"R5", "X1", "P9"}          # Maleva (H05/H19-H23), Northfield, Kunan (H22): written by hand
NO_REMIND = {"FA 00003-00001377"}               # Norte Grande dispute (H06/H07)


def reminder_threads():
    out = []
    first_lucho = set()
    for inv in sorted(INV, key=lambda r: (r["fecha"], r["id"])):
        code = inv["client"]
        if inv["tipo"].startswith("NC") or inv["estado"] == "anulada" or code in NO_REMIND_CLIENTS or \
                inv["id"] in NO_REMIND:
            continue
        vto = dd(inv["vto_pago"])
        cobs = sorted((COB_BY_ID[a["cobro"]] for a in APL_BY_INV[inv["id"]]), key=lambda c: c["fecha"])
        last = dd(cobs[-1]["fecha"]) if cobs else None
        late = (last - vto).days if last else (END - vto).days
        if (last and late < 25) or (not last and late < 14):
            continue
        sd = _bd(vto + TD(days=14 + _rr("rem", inv["id"]).randint(0, 4)))
        if (last and sd > last - TD(days=2)) or sd > END:
            continue
        me = LUCHO if sd >= LUCHO_START else CARO
        apx, con = ap(code), contact(code)
        if code == "R3":
            apx = TES_RIB
        to, cc = ([apx], [con]) if apx else ([con], [])
        rr = _rr("rem-t", inv["id"])
        reatt = rr.random() < 0.5
        intro = None
        if me is LUCHO and code not in first_lucho:
            first_lucho.add(code)
            intro = "Les escribe Luciano Ferreyra, de administración de Brote Sur."
        when = f"{_lab(inv)} del {_dmy(dd(inv['fecha']))}, por {ars(inv['total'])}"
        if apx:
            body = _b("Buenos días,", "", intro, "" if intro else None,
                      f"Les escribimos por la {when}, que venció el {_dmy(vto)} y en nuestros registros figura impaga.",
                      "", "¿Nos podrían confirmar la fecha de pago?" + (" Se la adjuntamos nuevamente." if reatt else ""),
                      "Si ya fue abonada, les pedimos que nos envíen el comprobante así la imputamos.", "",
                      "Muchas gracias.", "Saludos cordiales,")
        else:
            fn = _first(con.name)
            body = _b(f"Hola {fn}, ¿cómo estás?", "",
                      f"Soy Luciano, de administración de Brote Sur." if intro else None, "" if intro else None,
                      f"Te escribo por la {when}, que venció el {_dmy(vto)}. ¿Me podrás confirmar cuándo sale el pago?"
                      + (" Te la adjunto de nuevo." if reatt else ""), "", "Gracias!", "Saludos,")
        subj = rr.choice([f"Recordatorio de pago - {_lab(inv)}", f"{_lab(inv)} - vencida",
                          f"Consulta fecha de pago factura {int(inv['numero'])}"])
        t = Thread(f"CORREO-T-REC-{_key(inv)}", subj, labels={ADMIN: ["Cobranzas"]}, important=False,
                   tipo="recordatorio", ref=";".join([inv["id"]] + [c["id"] for c in cobs]))
        w = _at(sd, ("rem", inv["id"]), "09:30", "12:50")
        t.add(me, to, w, body, cc=cc, att=[_arca_issued(inv)] if reatt else [])
        who = HUGO if code == "R2" else to[0]
        sign = "Andrea" if who is TES_RIB else _first(who.name) if (not apx or who is HUGO) else \
            (_ap_first(code) or who.name)
        if last and rr.random() < 0.68:
            rd = min(_bd_after(sd, rr.randint(0, 2)), last)
            rw = _at(rd, ("rem-r", inv["id"]), "11:00", "17:40")
            if rw <= w:
                rw = _after(w, ("rem-r2", inv["id"]), 45, 240)
            if rw.date() <= last:
                if last == rw.date():
                    txt = "Buenas tardes. Sale hoy, en el pago a proveedores de esta tarde."
                else:
                    txt = rr.choice([f"Buenos días. La tenemos programada para el {_dia(last)}.",
                                     f"Hola, sale en el pago del {_dia(last)}.",
                                     f"La factura está aprobada y programada para pago el {_dmy(last)}."])
                t.add(who, [me], rw, _b(txt, "", "Saludos,", sign), cc=cc, sig=False)
                if rr.random() < 0.35:
                    t.add(me, [who], _after(rw, ("rem-r3", inv["id"]), 15, 120),
                          _b("Perfecto, muchas gracias.", "", "Saludos,", _sign(me)))
        elif not last and rr.random() < 0.5:
            rw = _after(w, ("rem-r2", inv["id"]), 90, 400)
            if rw.date() <= END:
                t.add(who, [me], rw, _b("Hola, la estamos procesando. En estos días les confirmo la fecha.", "",
                                        "Saludos,", sign), cc=cc, sig=False)
        out.append(t)
    return out


# ------------------------------------------------------------------ all
def template_threads(skip=()):
    """All template threads in date order. skip: thread keys or truth ids (comprobante, cobro) whose threads another
    module already writes (e.g. a hand-written thread that sends the same credit note)."""
    out = issued_threads() + payment_threads() + received_threads() + estudio_threads() + card_threads() + \
        reminder_threads()
    skip = set(skip)
    if skip:
        out = [t for t in out if t.key not in skip and not (set(t.ref.split(";")) & skip)]
    out.sort(key=lambda t: (t.msgs[0]["at"], t.key))
    return out
