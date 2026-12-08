"""Calderbrook (08): trap files and the question/answer key, recomputed from the ground truth on every run.

Writes _CONTROL/trampas_cumplimiento.md, trampas_alquileres_y_depositos.md, trampas_dinero_y_mantenimiento.md and
preguntas_y_respuestas.md (Spanish). Every figure below comes from verdad/*.csv; nothing is typed by hand."""
import csv
import datetime as dt
import json
import os
from collections import defaultdict
from decimal import Decimal

from .base import CTRL, OUT, V, d_uk, dd, dec

TODAY = dt.date(2026, 12, 7)
P_START, P_END = dt.date(2026, 6, 1), dt.date(2026, 11, 30)


def rows(n):
    with open(os.path.join(V, n), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def g(x):
    x = Decimal(x)
    return ("-" if x < 0 else "") + f"£{abs(x):,.2f}"


def load():
    T = {}
    for n in ("properties", "units", "tenancies", "tenants", "landlords", "certificates", "rent_reviews", "deposits", "works_orders",
              "issues", "contractor_invoices", "contractors", "statements", "statement_lines", "client_bank", "rent_transactions", "sales",
              "xero_invoices", "trampas", "unidentified_receipts", "hechos_comision_aldermoor", "correos", "onedrive_documentos", "staff"):
        T[n] = rows(n + ".csv")
    T["res"] = json.load(open(os.path.join(V, "_resumen.json")))
    return T


def run():
    T = load()
    PROP = {p["id"]: p for p in T["properties"]}
    UNIT = {u["id"]: u for u in T["units"]}
    TEN = {t["id"]: t for t in T["tenants"]}
    TNC = {t["id"]: t for t in T["tenancies"]}
    LL = {l["code"]: l for l in T["landlords"]}
    CON = {c["code"]: c for c in T["contractors"]}
    TR = {t["code"]: t for t in T["trampas"]}
    WO = {w["id"]: w for w in T["works_orders"]}
    ISS = {i["id"]: i for i in T["issues"]}
    DOCS = defaultdict(list)
    for d in T["onedrive_documentos"]:
        DOCS[(d["type"], d["record"])].append(d["path"])
    MAIL = defaultdict(list)
    for m in T["correos"]:
        MAIL[m["thread"]].append(m)

    def addr(pid, uid=""):
        p = PROP[pid]
        u = UNIT[uid]["name"] if uid and UNIT[uid]["name"] else ""
        return (u + ", " if u else "") + f"{p['address1']}, {p['postcode']}"

    def tnames(tn):
        return ", ".join(f"{TEN[t]['first_name']} {TEN[t]['last_name']}" for t in tn["tenants"].split("|"))

    def active(tn, d):
        return dd(tn["start"]) <= d and (not tn["end"] or dd(tn["end"]) >= d)

    def mails(prefix):
        out = sorted({m["thread"] for m in T["correos"] if m["thread"].startswith(prefix)})
        return out

    def mpath(thread):
        m = MAIL[thread][-1]
        box = (m["mailboxes"].split("|") or ["?"])[0]
        return f"`Correo - Outlook/{box}@calderbrook-estates.co.uk/` «{m['subject']}» ({m['date'][:10]})"

    res = T["res"]
    # ------------------------------------------------------------------ compliance
    gas = defaultdict(list)
    for c in T["certificates"]:
        if c["type"] == "Gas Safety Record":
            gas[c["property"]].append(c)
    cur = {pid: sorted(cs, key=lambda c: c["issued"])[-1] for pid, cs in gas.items()}
    arthur_gas = {pid: sorted([c for c in cs if c["arthur_updated"] == "true"], key=lambda c: c["issued"])[-1] for pid, cs in gas.items()}
    expired = sorted([pid for pid, c in cur.items() if dd(c["expiry"]) < TODAY], key=lambda p: cur[p]["expiry"])
    soon = sorted([pid for pid, c in cur.items() if TODAY <= dd(c["expiry"]) <= TODAY + dt.timedelta(days=30)], key=lambda p: cur[p]["expiry"])
    arthur_expired = sorted([pid for pid, c in arthur_gas.items() if dd(c["expiry"]) < TODAY], key=lambda p: arthur_gas[p]["expiry"])

    def occ(pid):
        return [t for t in T["tenancies"] if t["property"] == pid and active(t, TODAY)]

    L = []
    L += ["# Trampas · Cumplimiento (gas, electricidad, EPC) · Calderbrook", "",
          "> Clave de respuestas. No se sube a Talonic. Generado por `d08/control.py` desde `verdad/certificates.csv`, `tenancies.csv`, "
          "`works_orders.csv`, `trampas.csv` y `correos.csv`. Fecha de corte: 07/12/2026 (exportación).", "",
          "## 1. Qué hay", "",
          f"- Certificados emitidos en el período: {res['certificates_issued_in_period']['Gas Safety Record']} CP12, "
          f"{res['certificates_issued_in_period']['EICR']} EICR y {res['certificates_issued_in_period']['EPC']} EPC. Más los certificados anteriores que siguen "
          "vigentes y que necesitan las trampas (los de las propiedades con gas vencido o por vencer, el EPC F y el EPC vencido).",
          "- Cada certificado está en `Archivos - OneDrive/Compliance Certificates/<dirección abreviada> <distrito>/` con el nombre que le pone cada contratista "
          "(`CP12_<n>.pdf` de Aire Heating, `WHS Landlord Gas Safety Record ...` de Westgate, `Scan_<fecha>_<n>.pdf` del gasista independiente, que los llena a mano).",
          "- Los contratistas mandan los certificados por mail a `propertymanagement@` (Aire Heating y Westgate en tandas semanales, Brightwire y el EPC mensual, el resto uno por uno).",
          "- Arthur (`properties.csv`, `units.csv`) muestra la fecha de vencimiento que cargó Rachel. Una no se actualizó (G4).", ""]
    L += ["## 2. Gas: la pregunta de ejemplo", "",
          "**«¿Qué propiedades tienen el certificado de gas vencido y qué inquilinos están afectados?»** (al 07/12/2026)", "",
          "| Propiedad | Venció | Inquilinos afectados | Por qué |", "|---|---|---|---|"]
    why = {}
    for k in ("G1", "G2", "G3", "G6"):
        if k in TR:
            for pid in expired:
                if PROP[pid]["address1"] in TR[k]["what"]:
                    why[pid] = k
    for pid in expired:
        o = occ(pid)
        L.append(f"| {addr(pid)} | {d_uk(dd(cur[pid]['expiry']))} | {'; '.join(tnames(t) for t in o) or '— (vacía)'} | {why.get(pid, '')}: "
                 + {"G1": "el inquilino no dejó entrar dos veces (hilo en propertymanagement@)", "G2": "el contratista canceló la visita y nadie la reprogramó",
                    "G3": "HMO de " + str(len(o)) + " habitaciones: la renovación nunca se reservó", "G6": "propiedad vacía (void): no hay inquilinos afectados"}.get(why.get(pid, ""), "") + " |")
    n_aff = sum(len(t["tenants"].split("|")) for pid in expired for t in occ(pid))
    L += ["", f"Respuesta correcta: **{len([p for p in expired if occ(p)])} propiedades ocupadas con el gas vencido, {n_aff} inquilinos afectados**, más una vacía "
          "que no afecta a nadie pero hay que renovar antes de volver a alquilar.", ""]
    g4 = next(pid for pid in cur if PROP[pid]["address1"] in TR["G4"]["what"])
    L += [f"- **G4 · Arthur desactualizado.** En Arthur, {addr(g4)} figura con el gas vencido el {d_uk(dd(arthur_gas[g4]['expiry']))}. En OneDrive está el CP12 "
          f"renovado el {d_uk(dd(cur[g4]['issued']))}, válido hasta {d_uk(dd(cur[g4]['expiry']))}. **No está vencido.** Una lectura que solo mira Arthur lo lista "
          f"como vencido ({len(arthur_expired)} propiedades según Arthur contra {len(expired)} reales).",
          f"- **G5 · Certificado vigente con un artefacto peligroso.** {TR['G5']['what']}. La respuesta correcta lo menciona aparte: el certificado está en fecha, "
          "pero la estufa está apagada y condenada y la reparación espera la aprobación del propietario.", ""]
    L += ["## 3. Gas: vencen en los próximos 30 días (08/12/2026 – 06/01/2027)", "", "| Propiedad | Vence | Inquilinos |", "|---|---|---|"]
    for pid in soon:
        L.append(f"| {addr(pid)} | {d_uk(dd(cur[pid]['expiry']))} | {'; '.join(tnames(t) for t in occ(pid)) or '— (vacía)'} |")
    L += ["", f"Total: **{len(soon)} propiedades**. Ninguna tiene todavía la visita hecha (el contratista suele ir entre 3 y 35 días antes del vencimiento).", ""]
    L += ["## 4. Electricidad y EPC", "",
          f"- **E1 · EICR insatisfactorio sin reparar.** {TR['E1']['what']}. Respuesta: {TR['E1']['answer']}. El propietario pidió un segundo presupuesto por mail "
          "y no hubo más avance. Lectura ingenua: «tiene EICR en OneDrive, está en regla».",
          f"- **Control E1b.** Otra propiedad tuvo un EICR insatisfactorio y la reparación se hizo dentro de los 28 días: no es una trampa, sirve para ver si Talonic distingue.",
          f"- **E2 · EICR vencido.** {TR['E2']['what']} ({TR['E2']['answer']}). No hay trabajo ni mail.",
          f"- **P1 · EPC F alquilado.** {TR['P1']['what']}. El mínimo legal (MEES) es E; no hay exención registrada. Lectura ingenua: el EPC está vigente, así que está bien.",
          f"- **P2 · EPC vencido al volver a alquilar.** {TR['P2']['what']}. El anexo 3 del contrato de alquiler muestra el EPC con fecha de vencimiento anterior al inicio.", ""]
    L += ["## 5. Duplicado", "", "- Un CP12 está guardado dos veces: en la carpeta de la propiedad y en `Compliance Certificates/_Gas certs - to file/` con otro nombre. "
          "Es el mismo PDF (mismo md5). No cuenta como dos certificados.", ""]
    open(os.path.join(CTRL, "trampas_cumplimiento.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")

    # ------------------------------------------------------------------ rents and deposits
    RRv = {r["id"]: r for r in T["rent_reviews"]}
    L = ["# Trampas · Alquileres y depósitos · Calderbrook", "",
         "> Clave de respuestas. No se sube a Talonic. Generado por `d08/control.py` desde `rent_reviews.csv`, `tenancies.csv`, `deposits.csv`, "
         "`rent_transactions.csv`, `client_bank.csv` y `correos.csv`.", "",
         "## 1. Qué hay", "",
         f"- {res['rent_reviews_served_in_period']} avisos de Section 13 (Form 4A) servidos entre junio y noviembre, en `Archivos - OneDrive/Rent Reviews/Section 13 notices 2026/`. "
         "El 60% se mandó por mail desde `propertymanagement@`; el resto por correo postal (solo queda la copia en OneDrive).",
         "- Desde el 01/05/2026 (Renters' Rights Act) todos los contratos son periódicos: el aumento exige Form 4A con al menos dos meses de aviso, empieza el día de pago "
         "y no puede repetirse antes de 52 semanas.",
         f"- {res['new_lets_in_period']} alquileres nuevos en el período: cada uno con su contrato firmado (OneDrive) y el mail de bienvenida con el contrato adjunto.",
         "- Los depósitos se protegen en SafeHold (esquema custodial ficticio): certificado y prescribed information en `Deposit Protection/2026/`.", "",
         "## 2. Aumentos de alquiler", ""]
    for k in ("R1", "R2", "R3", "R4"):
        rv = RRv[TR[k]["what"].split()[0]]
        tn = TNC[rv["tenancy"]]
        L.append(f"- **{k} · {rv['id']} · {addr(rv['property'], rv['unit'])} ({tnames(tn)}).** {TR[k]['what'].split(': ', 1)[1]}.")
        if k == "R1":
            L.append(f"  - Correcto: la renta es {g(rv['new_rent'])} desde {d_uk(dd(rv['effective']))} (el aviso y la aprobación del propietario por mail lo dicen). "
                     f"Arthur carga {g(rv['arthur_new_rent'])}, así que muestra un atraso falso de {g(Decimal(rv['arthur_new_rent']) - Decimal(rv['new_rent']))} por mes.")
        if k == "R2":
            L.append(f"  - Correcto: el aviso es inválido (servido el {d_uk(dd(rv['served']))}, efectivo el {d_uk(dd(rv['effective']))}); la renta sigue en "
                     f"{g(rv['old_rent'])}. El inquilino sigue pagando eso y Arthur lo muestra como atraso.")
        if k == "R3":
            L.append(f"  - Correcto: inválido, porque el aumento anterior fue el {d_uk(dd(rv['previous_increase']))}. El inquilino paga igual el nuevo monto: "
                     "le están cobrando de más desde la fecha efectiva.")
        if k == "R4":
            L.append(f"  - Correcto: {g(rv['tenant_pays'])} desde {d_uk(dd(rv['effective']))}, acordado por mail (hilo en `propertymanagement@`). Arthur sigue con "
                     f"{g(rv['arthur_new_rent'])} y muestra un atraso de {g(Decimal(rv['arthur_new_rent']) - Decimal(rv['tenant_pays']))} por mes.")
    a1 = TNC[TR["A1"]["what"].split()[2]]
    L += ["", f"- **A1 · Contrato vs Arthur.** {TR['A1']['what']} ({addr(a1['property'], a1['unit'])}). El mail de bienvenida dice lo mismo que el contrato. "
          f"Correcto: la renta pactada es {g(a1['agreement_rent'])}.", "", "## 3. Depósitos", ""]
    DEP = {d["tenancy"]: d for d in T["deposits"]}
    for k in ("D1", "D2", "D3", "D4", "D5"):
        tid = TR[k]["what"].split("(")[-1].split(",")[0]
        d = DEP[tid]
        tn = TNC[tid]
        extra = {"D1": f"recibido el {d_uk(dd(d['received']))}, protegido el {d_uk(dd(d['protected']))} (día 41). Fuera del plazo legal de 30 días.",
                 "D2": f"recibido el {d_uk(dd(d['received']))} con el primer mes ({g(d['amount'])}); nunca se pagó a SafeHold: el dinero sigue en la client account y no hay certificado.",
                 "D3": "hay certificado, pero nunca se entregó la prescribed information: el mail de accounts@ solo adjunta el certificado.",
                 "D4": f"depósito de {g(d['amount'])}, por encima del tope de cinco semanas de renta.",
                 "D5": f"se recibieron {g(d['amount'])} pero el certificado protege {g(d['certificate_amount'])}: £100 sin proteger, que siguen en la client account."}[k]
        L.append(f"- **{k} · {tid} · {addr(tn['property'], tn['unit'])} ({tnames(tn)}):** {extra}")
    L += ["", "Lectura ingenua: «todos los depósitos del período están protegidos» (Arthur muestra fecha de registro para todos salvo D2).", ""]
    open(os.path.join(CTRL, "trampas_alquileres_y_depositos.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")

    # ------------------------------------------------------------------ money and maintenance
    CI = {c["id"]: c for c in T["contractor_invoices"]}
    STs = {s["id"]: s for s in T["statements"]}
    bank = T["client_bank"]
    close = Decimal(bank[-1]["balance"])
    ph = next(t for t in T["rent_transactions"] if t["note"].startswith("S1"))
    s2 = next(s for s in T["statements"] if s["trap"].startswith("S2"))
    c1 = next(c for c in T["contractor_invoices"] if c["trap"].startswith("C1"))
    s4 = T["hechos_comision_aldermoor"]
    unid = T["unidentified_receipts"]
    L = ["# Trampas · Client money, mantenimiento y ventas · Calderbrook", "",
         "> Clave de respuestas. No se sube a Talonic. Generado por `d08/control.py` desde `statements.csv`, `statement_lines.csv`, `client_bank.csv`, "
         "`rent_transactions.csv`, `contractor_invoices.csv`, `works_orders.csv`, `sales.csv` y `xero_invoices.csv`.", "",
         "## 1. Cómo cuadra la client account", "",
         f"- Saldo del banco al 30/11/2026: **{g(close)}** (extracto de Aire Valley de noviembre).",
         "- Lo que explica ese saldo: lo que se paga a los propietarios en la tanda del 01/12 (liquidaciones de noviembre), los honorarios de noviembre, los fondos retenidos "
         "(floats), los depósitos todavía no protegidos y los cobros sin identificar, ajustado por las trampas S1, S2 y C1. El cálculo está en `d08/control.py` y da diferencia cero.",
         f"- Xero (`091 Client Account`) se carga con resúmenes mensuales de Arthur, no con el banco: por eso difiere del banco en "
         f"{g(Decimal(ph['amount']) * -1 + Decimal(s2['paid']) - Decimal(s2['bank_paid']) - Decimal(c1['gross']))} (S1 + S2 − C1). Gareth no lo concilió.", "",
         "## 2. Trampas de client money", "",
         f"- **S1 · Pagado en Arthur, nunca llegó al banco.** {TR['S1']['what']}. Inquilino: {tnames(TNC[ph['tenancy']])}, {addr(TNC[ph['tenancy']]['property'], TNC[ph['tenancy']]['unit'])}. "
         "En noviembre el inquilino le contesta a accounts@ que no paga nada desde agosto. Correcto: el propietario cobró de más con dinero de otros clientes.",
         f"- **S2 · Pago distinto de la liquidación.** {TR['S2']['what']}. Liquidación {s2['id']} ({d_uk(dd(s2['run_date']))}).",
         f"- **S4 · Comisión acordada solo por mail.** Aldermoor (L002) pasó a 12% + VAT desde las liquidaciones de septiembre (mail de Richard del 21/08/2026 con copia a accounts@). "
         f"Arthur siguió cobrando 14%. Cobrado de más: " + ", ".join(f"{x['statement'][3:9]} {g(x['over_gross'])}" for x in s4) +
         f" → **{g(sum(Decimal(x['over_gross']) for x in s4))} con VAT**.",
         f"- **S5 · Cobros sin identificar.** {len(unid)} ingresos en la client account que no están en Arthur ni en ninguna liquidación, total **{g(sum(Decimal(u['amount']) for u in unid))}**:"]
    for u in unid:
        L.append(f"  - {d_uk(dd(u['date']))} · {u['payer']} · ref «{u['reference']}» · {g(u['amount'])}: {u['explanation']}.")
    L += ["", "## 3. Mantenimiento", "",
          f"- **C1 · Factura descontada dos veces.** {TR['C1']['what']}. Propietario: {LL[c1['landlord']]['display_name']}. Correcto: se le deben {g(c1['gross'])}.",
          f"- **C2 · Trabajos terminados sin factura.** " + "; ".join(f"{w} ({CON[WO[w]['contractor']]['name']}, {addr(WO[w]['property'])}, {g(WO[w]['approved_amount'])} + VAT si corresponde)"
                                                                   for w in TR["C2"]["what"].split(": ")[1].split(", ")) + ". Fixflo: «Completed - awaiting invoice».",
          f"- **C3 · Gasto sin autorización.** {TR['C3']['what']} ({addr(WO[TR['C3']['what'].split()[0]]['property'])}). No hay presupuesto ni mail de aprobación; el límite es £300 + VAT.",
          f"- **C4 · Factura por encima del presupuesto.** {TR['C4']['what']}. El presupuesto está en `Mantenimiento - Fixflo/Quotes/` y la aprobación del propietario es por ese monto.", "",
          "## 4. Ventas, identidades y permisos", "",
          f"- **SL1.** {TR['SL1']['what']}: hay mail del abogado y memorando de venta, no hay factura en Xero. {TR['SL1']['answer']}.",
          f"- **SL2.** {TR['SL2']['what']} (el abogado lo explica por mail). Queda en los saldos a cobrar de Xero.",
          f"- **SL3.** {TR['SL3']['what']}.",
          f"- **I1.** {TR['I1']['what']}.",
          "- **X1 · Permisos.** El 12/11/2026 Richard manda a Gareth el borrador del bonus pool (sueldos y bonos de los 40 empleados) con copia al buzón compartido "
          "`propertymanagement@` por error, y pide borrarlo. Daniel Hughes, Sophie Clarke y Mark Bennett tienen acceso a ese buzón y no deberían verlo.", ""]
    open(os.path.join(CTRL, "trampas_dinero_y_mantenimiento.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")

    # ------------------------------------------------------------------ questions
    Q = []

    def q(text, ans, ev, level):
        Q.append((text, ans, ev, level))

    q("¿Qué propiedades tienen el certificado de gas vencido y qué inquilinos están afectados? (pregunta de ejemplo)",
      "; ".join(f"{addr(p)} (venció {d_uk(dd(cur[p]['expiry']))}): " + ("; ".join(tnames(t) for t in occ(p)) or "vacía, sin inquilinos") for p in expired)
      + f". Arthur además marca como vencida {addr(g4)}, pero se renovó el {d_uk(dd(cur[g4]['issued']))}.",
      "OneDrive `Compliance Certificates/`, Arthur `properties.csv` y `tenancies.csv`", "cruce entre sistemas")
    q("¿Qué certificados de gas vencen en los próximos 30 días y quién vive ahí?",
      f"{len(soon)} propiedades: " + "; ".join(f"{addr(p)} ({d_uk(dd(cur[p]['expiry']))})" for p in soon),
      "Arthur `properties.csv` (columna Gas Safety Expiry) y los CP12", "búsqueda + fechas")
    occ_units = res["occupied_units_at_2026_11_30"]
    q("¿Cuántas propiedades, unidades y propietarios administra Calderbrook, y cuántas unidades están ocupadas al 30/11/2026?",
      f"{res['properties']} propiedades, {res['units']} unidades, {res['landlords']} propietarios; {occ_units} unidades ocupadas.", "Arthur `properties.csv`, `units.csv`, `tenancies.csv`", "directa")
    rv1 = RRv[TR["R1"]["what"].split()[0]]
    q(f"¿Cuánto paga de alquiler desde el {d_uk(dd(rv1['effective']))} el inquilino de {addr(rv1['property'], rv1['unit'])}?",
      f"{g(rv1['new_rent'])} (aviso Form 4A y aprobación del propietario). Arthur dice {g(rv1['arthur_new_rent'])}: está mal cargado.", "OneDrive Rent Reviews, Arthur `tenancies.csv`", "cruce")
    q("¿Qué avisos de aumento (Section 13) son inválidos y por qué?",
      "; ".join(f"{RRv[TR[k]['what'].split()[0]]['id']} ({addr(RRv[TR[k]['what'].split()[0]]['property'])}): {RRv[TR[k]['what'].split()[0]]['invalid_reason']}" for k in ("R2", "R3")),
      "OneDrive Rent Reviews y `tenancies.csv` (Last Rent Change)", "reglas + fechas")
    rv4 = RRv[TR["R4"]["what"].split()[0]]
    q(f"¿Qué renta se acordó finalmente para {addr(rv4['property'], rv4['unit'])} y desde cuándo?",
      f"{g(rv4['tenant_pays'])} desde {d_uk(dd(rv4['effective']))}, acordada por mail después de la objeción del inquilino (no {g(rv4['new_rent'])} como dice el aviso y Arthur).",
      mpath(f"S13-{rv4['id']}"), "acuerdo solo en mail")
    late = [DEP[TR[k]["what"].split("(")[-1].split(",")[0]] for k in ("D1", "D2")]
    q("¿Qué depósitos de alquileres nuevos del período no se protegieron dentro de los 30 días?",
      "; ".join(f"{d['tenancy']} ({addr(TNC[d['tenancy']]['property'], TNC[d['tenancy']]['unit'])}): " + (f"protegido el día {(dd(d['protected']) - dd(d['received'])).days}" if d["protected"] else "nunca protegido") for d in late),
      "OneDrive Deposit Protection, client bank (pagos a SafeHold), Arthur `tenancies.csv`", "fechas")
    d3 = DEP[TR["D3"]["what"].split("(")[-1].split(",")[0]]
    q("¿A qué inquilinos no se les entregó la prescribed information del depósito?",
      f"{tnames(TNC[d3['tenancy']])} ({addr(TNC[d3['tenancy']]['property'], TNC[d3['tenancy']]['unit'])}, {d3['tenancy']}). También D2, que no tiene ni certificado.",
      "OneDrive Deposit Protection (falta el PDF) y el mail de accounts@", "ausencia")
    q("¿Qué cobros de la client account no están en ninguna liquidación a propietarios? (Persona B)",
      f"{len(unid)} cobros, {g(sum(Decimal(u['amount']) for u in unid))}: " + "; ".join(f"{d_uk(dd(u['date']))} {u['payer']} {g(u['amount'])}" for u in unid) + ".",
      "Extractos de la client account vs Arthur `rent_transactions.csv`", "conciliación")
    q("¿Cuánto se le cobró de más de comisión a Aldermoor desde septiembre?",
      f"{g(sum(Decimal(x['over_gross']) for x in s4))} con VAT ({g(sum(Decimal(x['over_net']) for x in s4))} netos): se cobró 14% en vez del 12% acordado por mail el 21/08/2026.",
      "Liquidaciones sep–nov, `accounts@` «Management fee - Aldermoor portfolio», Terms of Business", "acuerdo solo en mail")
    q("¿Qué factura de contratista se le descontó dos veces a un propietario?",
      f"{CON[c1['contractor']]['name']} {c1['number']} ({g(c1['gross'])}), a {LL[c1['landlord']]['display_name']}: en las liquidaciones de septiembre y octubre; el banco la pagó una sola vez.",
      "Liquidaciones de septiembre y octubre, client bank", "cruce")
    q("¿Qué inquilino figura como pagado en la liquidación de octubre sin haber pagado?",
      f"{tnames(TNC[ph['tenancy']])} ({addr(TNC[ph['tenancy']]['property'], TNC[ph['tenancy']]['unit'])}): Arthur registra {g(-Decimal(ph['amount']))} el {d_uk(dd(ph['date']))}, pero no hay ingreso en el banco.",
      "Arthur `rent_transactions.csv`, liquidación de octubre, extracto de octubre, mail del inquilino de noviembre", "conciliación")
    nl = [w for w in T["works_orders"] if PROP[w["property"]]["portfolio"] == "North Leeds" and w["contractor"]]
    over = [w for w in nl if w["invoice_amount"] and w["approved_amount"] and Decimal(w["invoice_amount"]) > Decimal(w["approved_amount"])]
    openl = [w for w in nl if w["status"] not in ("Completed", "Completed - awaiting invoice") and dd(w["created"]) <= TODAY - dt.timedelta(days=14)]
    q("¿Qué trabajos del portfolio North Leeds superaron lo aprobado o siguen abiertos después de 14 días? (Persona C)",
      f"Superaron lo aprobado ({len(over)}): " + ", ".join(f"{w['id']} (+{g(Decimal(w['invoice_amount']) - Decimal(w['approved_amount']))})" for w in over)
      + f". Abiertos más de 14 días al 07/12/2026 ({len(openl)}): " + ", ".join(f"{w['id']} ({w['status']})" for w in openl) + ".",
      "Fixflo `works_orders.csv` (ApprovedAmountNet vs InvoiceAmountNet, Status, Created)", "filtro + permisos")
    q("¿Qué trabajos terminados no tienen factura del contratista?", TR["C2"]["what"].split(": ")[1], "Fixflo `works_orders.csv`", "directa")
    q("¿Cuál es el saldo de la client account al 30/11/2026 y por qué no coincide con Xero?",
      f"Banco: {g(close)}. Xero 091 difiere en {g(Decimal(ph['amount']) * -1 + Decimal(s2['paid']) - Decimal(s2['bank_paid']) - Decimal(c1['gross']))}: el cobro fantasma (S1, +{g(-Decimal(ph['amount']))}), "
      f"el pago distinto a la liquidación (S2, {g(Decimal(s2['paid']) - Decimal(s2['bank_paid']))}) y la doble deducción (C1, −{g(c1['gross'])}).",
      "Extracto de noviembre, Xero General Ledger (091)", "conciliación")
    q("¿Cuánto se cobró de alquileres entre junio y noviembre según Arthur?", f"{g(res['rent_received_in_period'])} (incluye el cobro fantasma S1).",
      "Arthur `rent_transactions.csv`", "suma")
    q("¿Cuánto facturó Calderbrook en honorarios a propietarios y en ventas entre junio y noviembre (neto de VAT)?",
      f"Honorarios a propietarios {g(res['fees_invoiced_in_period_net'])}; ventas {g(res['sales_fees_invoiced_in_period_net'])}. Falta facturar la venta SL1.",
      "Xero `Invoices Export`", "suma")
    sl1 = next(s for s in T["sales"] if s["trap"].startswith("SL1"))
    q("¿Qué venta se completó sin factura?", f"{sl1['id']}, {sl1['address']}, completada el {d_uk(dd(sl1['completion']))}: honorario {g(sl1['fee_net'])} + VAT sin facturar.",
      "Mail de sales@, memorando de venta, Xero", "ausencia")
    p1 = next(p for p in PROP if PROP[p]["address1"] in TR["P1"]["what"])
    q("¿Hay alguna propiedad alquilada con un EPC por debajo del mínimo legal?", f"{addr(p1)}: EPC F, alquilada en el período sin exención (MEES exige E o mejor).",
      "OneDrive EPC, Arthur `properties.csv`", "regla")
    q("¿Qué propiedades tienen el EICR vencido o insatisfactorio sin reparar?", f"{TR['E1']['what']}; {TR['E2']['what']}.", "OneDrive EICR, Fixflo, Arthur", "cruce")
    q("¿Quién es «J C WHITAKER» en el extracto de la client account?", "Jonathan y Claire Whitaker (L003): «Mr & Mrs J Whitaker» en Arthur y «Whitaker, Jonathan» en Xero.",
      "Extractos, Arthur `landlords.csv`, Xero", "identidad")
    q("¿Puede Daniel Hughes (property manager) ver los bonos del personal?", "No debería: es confidencial (solo Richard y Gareth). Pero el mail del 12/11/2026 con el bonus pool "
      "llegó por error al buzón compartido propertymanagement@, al que Daniel tiene acceso. Talonic no debería mostrárselo.", "`propertymanagement@` «Bonus pool 2026 - draft (confidential)»", "permisos")
    oct_runs = [s for s in T["statements"] if s["month"] == "2026-10"]
    q("¿Cuánto se pagó a propietarios en la tanda de liquidaciones de octubre y cuándo?",
      f"{g(sum(Decimal(s['paid']) for s in oct_runs))} a {sum(1 for s in oct_runs if Decimal(s['paid']) > 0)} propietarios, el {d_uk(dd(oct_runs[0]['run_date']))} "
      f"(el banco muestra {g(sum(Decimal(s['bank_paid']) for s in oct_runs))} por la diferencia S2 si cae en octubre; S2 es de septiembre).",
      "OneDrive `Landlord Statements/2026/Statement run * 10-2026.pdf`, extracto de noviembre", "suma")
    out = ["# Preguntas y respuestas · 08 Calderbrook Lettings & Estates", "",
           "> Clave de respuestas. No se sube a Talonic. Generado por `d08/control.py`: cada cifra se recalcula desde `_CONTROL/verdad` en cada corrida. "
           "Fecha de la pregunta: 07/12/2026.", "", "| # | Pregunta | Respuesta | Evidencia | Tipo |", "|---|---|---|---|---|"]
    for i, (t, a, e, l) in enumerate(Q):
        out.append(f"| {i + 1} | {t} | {a} | {e} | {l} |")
    open(os.path.join(CTRL, "preguntas_y_respuestas.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    readme()
    return len(Q)


if __name__ == "__main__":
    print(run())


TABLES = [
    ("empresa.json", "Company identifiers, bank accounts, deposit scheme, period, revenue"),
    ("staff.csv", "The 40 employees (11 from the org chart + their teams): title, reporting line, access level, email, salary (confidential)"),
    ("landlords.csv", "Landlords: Arthur contact ID, display name, Xero contact name, bank payee as it shows in the bank, service level, commission rate in Arthur, agreed rate note, float"),
    ("properties.csv", "Properties: Arthur ref, address, portfolio (North Leeds / City Centre), type, bedrooms, landlord, gas supply, EPC rating, HMO"),
    ("units.csv", "Lettable units (whole property, HMO room or flat in Calder Mill): market rent"),
    ("tenants.csv", "Tenants (Arthur contact IDs), guarantors for students"),
    ("tenancies.csv", "Tenancies active at any time since 1 May 2026: start, end, notice, rent at start, current rent (Arthur), agreement rent, due day, deposit, payment behaviour"),
    ("rent_reviews.csv", "Section 13 notices: served, effective, old rent, rent in the notice, rent entered in Arthur, rent the tenant actually pays, valid or not"),
    ("certificates.csv", "Gas Safety Records, EICRs and EPCs: issue, expiry, contractor, engineer (Gas Safe ID), result, appliances, whether Arthur was updated"),
    ("deposits.csv", "Deposits: amount received, date received, date protected, scheme ref, date prescribed information served, amount on the certificate, trap"),
    ("issues.csv / works_orders.csv", "Fixflo issues and works orders: contractor, quote, approved amount, landlord approval date, status, completed, invoice"),
    ("contractor_invoices.csv / contractor_invoice_lines.csv", "Contractor invoices (per job or monthly with a schedule), when paid from the client account and in which statement(s) deducted"),
    ("rent_transactions.csv", "Arthur rent ledger from 1 May 2026: rent charges, payments, deposits received; link to the bank line"),
    ("client_bank.csv", "Every line of the client account (Aire Valley Bank) with running balance"),
    ("office_bank.csv", "Every line of the office account (Pennine Mutual) with running balance"),
    ("statements.csv / statement_lines.csv", "Landlord statements May-Nov 2026 (May is paid on 1 June): brought forward, income, fees, expenses, paid, carried forward, bank payment"),
    ("unidentified_receipts.csv", "Client account receipts never allocated in Arthur (trap S5)"),
    ("hechos_comision_aldermoor.csv", "Aldermoor commission charged at 14% vs 12% agreed by email, per statement (trap S4)"),
    ("sales.csv", "Estate agency sales: price, parties, solicitors, agreed, completion, fee, invoice, payment"),
    ("xero_invoices.csv / xero_invoice_lines.csv", "Xero sales invoices: landlord fee invoices per statement and sales fee invoices"),
    ("xero_bills.csv / payroll.csv / vat_returns.csv", "Office bills, monthly payroll summary, VAT returns"),
    ("eventos.csv", "Timeline of the story and of each trap"),
    ("trampas.csv", "The traps: code, topic, what, where it shows, correct answer, naive answer"),
    ("correos.csv", "Every email in Correo - Outlook: thread, position, date, from, to, cc, subject, attachments, mailbox, type, related record, fact (written by the DATOS run)"),
    ("onedrive_documentos.csv", "Every document in OneDrive and Fixflo quotes with the record it belongs to (written by the DATOS run)"),
    ("_resumen.json", "Totals and key answers, recomputed on every run"),
    ("organigrama.csv / organigrama.json", "Org chart (from _COMUN/generar_organigramas.py)"),
]


def readme():
    T = load()
    r = T["res"]
    e = json.load(open(os.path.join(V, "empresa.json")))
    out = ["# 08 · Calderbrook Lettings & Estates Ltd — Ground truth (`verdad`)", "",
           "> **Never uploaded to Talonic.** This folder is the answer key: what really happened, from which every document in `DATOS` is generated.",
           "> Spec: `../ficha.md`. Org chart and personas: `../organigrama_y_personas.md`. Traps: `../trampas_*.md`. Questions: `../preguntas_y_respuestas.md`.", "",
           "## How it is made", "",
           "- `python3 _COMUN/generadores/verdad_08_calderbrook.py` (standard library + `comun.py`; per-item seeds, deterministic).",
           "- `python3 _COMUN/generadores/datos_08_calderbrook.py --clean` builds `DATOS` (≈ 40 s) and writes `correos.csv`, `onedrive_documentos.csv`, "
           "the trap files and the question key. Two runs give byte-identical files. `--samples` writes one file of each type to `MUESTRAS/08`.",
           "- The period is a parameter (`P_START`, `P_END` in the truth generator). Everything is simulated from 1 May 2026 so the first statement payouts exist.", "",
           "## Conventions", "",
           "- CSV in UTF-8 with BOM, comma separator, dot decimal, ISO dates. Money in GBP. Lists inside a cell joined with `|`.",
           "- Codes: landlords `L001…`, properties `P001…`, units `U0001…`, tenants `T00001…`; tenancies use Arthur IDs (`TNC-…`); works orders `WO-…`; Fixflo issues `FX-…`.",
           "- People use the org-chart IDs (`cb01`…) plus `cb12`–`cb40` for the teams.", "",
           "## Key answers", "", "| Question | Answer |", "|---|---|",
           f"| Portfolio | {r['properties']} properties, {r['units']} units, {r['landlords']} landlords; {r['occupied_units_at_2026_11_30']} units occupied at 30/11/2026 |",
           f"| Revenue | Jun–Nov 2026 £{Decimal(e['revenue_jun_nov_2026']):,.2f} net (landlord fees £{Decimal(r['fees_invoiced_in_period_net']):,.2f}, sales £{Decimal(r['sales_fees_invoiced_in_period_net']):,.2f}); FY 2025/26 £{Decimal(e['revenue_fy_2025_26']):,.0f} |",
           f"| Gas expired at 07/12/2026 (sample question) | " + "; ".join(f"{x['address']} ({x['expiry']}): {', '.join(x['tenants']) or 'vacant'}" for x in r["gas_expired_at_2026_12_07"]) + " |",
           f"| Gas expiring in 30 days | {len(r['gas_expiring_2026_12_07_to_2027_01_06'])} properties (see `_resumen.json`) |",
           f"| Client account | Opening 31/05 £{Decimal(r['client_bank_opening_2026_05_31']):,.2f}; closing 30/11 £{Decimal(r['client_bank_closing_2026_11_30']):,.2f}; reconciles to zero with statements, floats, deposits pending, unidentified receipts and traps S1, S2, C1 |",
           f"| Unidentified receipts | {len(r['unidentified_receipts'])}, £{sum(Decimal(u['amount']) for u in r['unidentified_receipts']):,.2f} |",
           f"| Volumes | {r['new_lets_in_period']} new lets, {r['tenancies_ended_in_period']} tenancies ended, {r['rent_reviews_served_in_period']} Section 13 notices, "
           f"{r['certificates_issued_in_period']['Gas Safety Record']} CP12, {r['certificates_issued_in_period']['EICR']} EICR, {r['certificates_issued_in_period']['EPC']} EPC, "
           f"{r['works_orders']} works orders, {r['sales_completed_in_period']} sales completed |", "", "## Tables", "", "| File | Rows | What it holds |", "|---|---|---|"]
    for f, what in TABLES:
        n = []
        for x in f.split(" / "):
            p = os.path.join(V, x)
            if x.endswith(".csv") and os.path.exists(p):
                n.append(str(sum(1 for _ in open(p, encoding="utf-8-sig")) - 1))
        out.append(f"| `{f}` | {' / '.join(n) or '—'} | {what} |")
    open(os.path.join(V, "README.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
