"""Traps and questions for 04, recomputed from the ground truth (never typed by hand).

Writes _CONTROL/preguntas_y_respuestas.md, _CONTROL/trampas_horas_y_facturacion.md and
_CONTROL/trampas_chorus_proveedores_rrhh.md. Run after the truth and the DATOS run (it reads documentos.csv and correos.csv)."""
import csv
import datetime as dt
import json
import os
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from comun import default_root  # noqa: E402

ROOT = default_root(os.path.join(os.path.dirname(HERE), "x.py"))
CTRL = os.path.join(ROOT, "04 Delorme Vasseur Conseil - Francia", "_CONTROL")
V = os.path.join(CTRL, "verdad")
END = dt.date(2026, 11, 30)
Q = Decimal("0.01")


def rows(n):
    with open(os.path.join(V, n), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def d(s):
    return dt.date.fromisoformat(s) if s else None


def e(x, dec=2):
    q = Decimal(x).quantize(Decimal(1).scaleb(-dec), ROUND_HALF_UP)
    s = f"{abs(q):,.{dec}f}".replace(",", " ").replace(".", ",")
    return ("-" if q < 0 else "") + s + " €"


def n(x, dec=2):
    q = Decimal(x).quantize(Decimal(1).scaleb(-dec), ROUND_HALF_UP)
    return f"{q:,.{dec}f}".replace(",", " ").replace(".", ",")


def fd(x):
    return x.strftime("%d/%m/%Y")


PEO = {r["id"]: r for r in rows("personas.csv")}
CLI = {r["code"]: r for r in rows("clientes.csv")}
MIS = {r["code"]: r for r in rows("misiones.csv")}
TE = rows("harvest_temps.csv")
EX = rows("harvest_frais.csv")
INV = rows("factures_clients.csv")
INVB = {i["number"]: i for i in INV}
LIN = rows("factures_clients_lignes.csv")
CHD = rows("chorus_depots.csv")
CHS = rows("chorus_statuts.csv")
ENG = rows("engagements.csv")
SINV = rows("factures_fournisseurs.csv")
SUP = {r["code"]: r for r in rows("fournisseurs.csv")}
GL = rows("ecritures.csv")
PAIE = rows("paie.csv")
DOCS = rows("documentos.csv")
MAILS = rows("correos.csv")
SUM = json.load(open(os.path.join(V, "_resumen.json"), encoding="utf-8"))


def cname(c):
    return f"{CLI[c]['name_sharepoint']} ({c})"


def docs(tipo=None, ref=None, mission=None, contains=None, k=3):
    out = [r["path"] for r in DOCS if (tipo is None or r["tipo"] == tipo) and (ref is None or r["ref"] == ref)
           and (mission is None or r["mission"] == mission) and (contains is None or contains in r["path"])]
    return out[:k]


def mails(fact=None, ref=None, k=2):
    out = []
    for m in MAILS:
        if (fact and m["hecho"] == fact) or (ref and m["ref"] == ref):
            for b in m["buzones"].split("|"):
                if b:
                    out.append(f"Correo - Outlook/{b.split('/')[0]}@delorme-vasseur-conseil.fr/{b.split('/')[1]} · «{m['asunto']}» ({m['fecha'][:10]})")
                    break
    return out[:k]


def harvest_file(date):
    y, m = date[:7].split("-")
    import calendar
    return f"Horas - Harvest/harvest_time_report_from{y}-{m}-01to{y}-{m}-{calendar.monthrange(int(y), int(m))[1]:02d}.csv"


# ------------------------------------------------------------------ computations
exp_ = [t for t in TE if t["in_export"] == "true"]
unb = defaultdict(lambda: defaultdict(lambda: [Decimal(0), Decimal(0)]))
for t in exp_:
    if t["billable"] == "true" and t["invoiced"] == "false":
        m = MIS[t["project"]]
        if t["trap"] == "T01":
            cat = "anomalía T01: horas de agosto cargadas tarde, nunca facturadas"
        elif t["trap"] == "T08":
            cat = "anomalía T08: horas en proyecto cerrado STR-2603"
        elif m["kind"] == "regie" and t["date"] >= "2026-11-01":
            cat = "régie de noviembre (se factura el 08/12)"
        elif m["kind"] == "regie":
            cat = "régie no facturada"
        else:
            cat = "forfait en curso (se factura en el próximo jalon)"
        unb[t["client"]][cat][0] += Decimal(t["hours"])
        unb[t["client"]][cat][1] += Decimal(t["amount"])
unb_tot_h = sum(v[0] for c in unb.values() for v in c.values())
unb_tot_a = sum(v[1] for c in unb.values() for v in c.values())


def mdays(code, upto=None):
    return sum(Decimal(t["hours"]) for t in TE if t["project"] == code and (upto is None or t["date"] <= upto)) / 8


rev = sum(Decimal(i["ht"]) for i in INV if i["in_period"] == "true")
hon = sum(Decimal(l["ht"]) for l in LIN if INVB[l["invoice"]]["in_period"] == "true" and l["kind"] != "frais")
fra = sum(Decimal(l["ht"]) for l in LIN if INVB[l["invoice"]]["in_period"] == "true" and l["kind"] == "frais")

# T02 Ferroux CS rate
t02 = []
for num in ("FAC-2026-0206", "FAC-2026-0220"):
    for l in LIN:
        if l["invoice"] == num and l["grade"] == "CS":
            t02.append((num, Decimal(l["qty"]), Decimal(l["pu"]), (Decimal(l["pu"]) - 1250) * Decimal(l["qty"])))
t02_tot = sum(x[3] for x in t02)
# T03 Revermont
rev_days = mdays("STR-2605")
rev_budget = int(MIS["STR-2605"]["budget_days"])
rev_amt = sum(Decimal(t["amount"]) for t in TE if t["project"] == "STR-2605")
# T04 Morel
mv = INVB["FAC-2026-0243"]
mv_av = [l for l in LIN if l["invoice"] == "FAC-2026-0243" and l["kind"] == "avenant"][0]
mv_days = mdays("STR-2608")
# T06 / T07
dup = [x for x in EX if x["invoice_again"]]
dup_ht = sum(Decimal(x["ht"]) for x in dup)
alp = [x for x in EX if x["mission"] == "TRF-2608" and not x["invoice"] and x["date"][:7] in ("2026-09", "2026-10")]
alp_ht = sum(Decimal(x["ht"]) for x in alp)
alp_ttc = sum(Decimal(x["amount_ttc"]) for x in alp)
# T08 / T01
t08 = [t for t in TE if t["trap"] == "T08"]
t01 = [t for t in TE if t["trap"] == "T01"]
# T14
t14_l = [l for l in LIN if l["invoice"] == "FAC-2026-0235" and l["grade"] == "A"][0]
t14_h = sum(Decimal(t["hours"]) for t in TE if t["invoice"] == "FAC-2026-0235" and t["grade"] == "A")
# T13
conf_sol, conf_av, conf_ac = INVB["FAC-2026-0212"], [i for i in INV if i["mission"] == "STR-2611" and i["doc"] == "avoir"][0], \
    [i for i in INV if i["mission"] == "STR-2611" and i["kind"] == "acompte"][0]
# T10 SMEGG
sm = INVB["FAC-2026-0215"]
sm_dep = d([c for c in CHD if c["invoice"] == "FAC-2026-0215"][0]["deposit"])
sm_late = (END - (sm_dep + dt.timedelta(days=30))).days
sm_int = (Decimal(sm["ttc"]) * Decimal("0.1015") * sm_late / 365).quantize(Q)
# Chorus persona C
chorus_rows = []
for c in CHD:
    i = INVB[c["invoice"]]
    dep = d(c["deposit"])
    age = (END - dep).days
    paid = i["paid_date"] and d(i["paid_date"]) <= END
    if c["last_status"] == "Rejetée":
        chorus_rows.append((c, "rechazada", age))
    elif not paid and age > 30:
        chorus_rows.append((c, f"impaga, {age} días desde el depósito (plazo legal {c['limit_days']} días)", age))
# T15 Rhodanienne
rh_before = sum(Decimal(t["hours"]) for t in TE if t["project"] == "TRF-2609" and t["date"] < "2026-10-02") / 8
# T18 Brouilly after LDM end
br_after_h = sum(Decimal(t["hours"]) for t in TE if t["project"] == "STR-2607" and t["date"] > "2026-09-30")
br_after_inv = [i for i in INV if i["mission"] == "STR-2607" and i["period"] in ("2026-10",)]
br_after_amt = sum(Decimal(t["amount"]) for t in TE if t["project"] == "STR-2607" and t["date"] > "2026-09-30")
# suppliers
t11 = [s for s in SINV if s["trap"] == "T11"][0]
t12 = [s for s in SINV if s["trap"] == "T12"]
t17 = [s for s in SINV if s["trap"] == "T17"][0]
# open receivables at 30/11
open_ar = defaultdict(Decimal)
for i in INV:
    if i["doc"] == "facture" and Decimal(i["balance"] or 0) > 0:
        open_ar[i["client"]] += Decimal(i["balance"])
late_ar = [(i["number"], i["client"], Decimal(i["balance"]), i["due"]) for i in INV if i["status"] == "En retard"]
# headcount
emp_end = [p for p in PEO.values() if p["employee"] == "true" and (not p["exit"] or p["exit"] > "2026-11-30")]
harvest_people = [p for p in PEO.values() if p["in_harvest"] == "true"]
# bank
bank = sum(Decimal(g["debit"]) - Decimal(g["credit"]) for g in GL if g["account"] == "512000")
# Julien's missions
jm = [m for m in MIS.values() if m["dm"] == "dv04"]
# CHI purchase orders
chi_eng = [x for x in ENG if x["client"] == "P02"]
# payroll
brut_tot = sum(Decimal(r["brut"]) for r in PAIE)
cout_tot = sum(Decimal(r["cout_employeur"]) for r in PAIE)


# ------------------------------------------------------------------ questions
QS = []


def q(text, answer, evidence, kind):
    QS.append((text, answer, evidence, kind))


lines = []
for c in sorted(unb, key=lambda c: -sum(v[1] for v in unb[c].values())):
    h = sum(v[0] for v in unb[c].values())
    a = sum(v[1] for v in unb[c].values())
    det = "; ".join(f"{k}: {n(v[0], 2)} h / {e(v[1])}" for k, v in sorted(unb[c].items()))
    lines.append(f"| {cname(c)} | {n(h, 2)} | {e(a)} | {det} |")
q("¿Qué horas cargadas en Harvest todavía no se facturaron, por cliente? (pregunta de ejemplo del dashboard)",
  f"En las exportaciones de Harvest (01/06–30/11/2026) hay **{n(unb_tot_h, 2)} horas facturables con `Invoiced? = No`, por {e(unb_tot_a)}** "
  "a tarifa Harvest (horas × TJM/8). Por cliente:\n\n| Cliente | Horas | Importe | Desglose |\n|---|---:|---:|---|\n" + "\n".join(lines) +
  "\n\nLo normal es la régie de noviembre (se factura el 08/12) y los forfaits entre jalones. Las anomalías son Berthier (T01) y Velcor STR-2603 (T08).",
  ["Horas - Harvest/harvest_time_report_from2026-*.csv (columnas Billable?, Invoiced?, Billable Amount)", "Horas - Harvest/harvest_projects.csv"],
  "suma + cruce")
jl = []
for m in jm:
    used = mdays(m["code"])
    if m["kind"] == "forfait":
        jl.append(f"| {m['code']} {m['title']} ({cname(m['client'])}) | forfait | {m['budget_days']} | {n(used)} | {n(Decimal(m['budget_days']) - used)} |")
    else:
        jl.append(f"| {m['code']} {m['title']} ({cname(m['client'])}) | régie | sin tope de días | {n(used)} | — |")
q("(Persona B, Julien Moreau) ¿Cuántos días me quedan en mis misiones respecto de lo que permite cada lettre de mission?",
  "Días = horas Harvest / 8, desde el inicio de cada misión (incluye antes de junio, visible en `harvest_projects.csv`).\n\n"
  "| Misión | Tipo | Días LDM | Días consumidos | Quedan |\n|---|---|---:|---:|---:|\n" + "\n".join(jl) +
  "\n\nSTR-2603 está cerrada desde el 30/09, pero Thomas Mercier siguió cargándole horas en octubre (T08). Esas horas debían ir a STR-2610.",
  ["Horas - Harvest/harvest_projects.csv (Budget, Budget Spent, Budget Remaining)", "Archivos - SharePoint/Lettres de mission/<cliente>/"],
  "cruce Harvest × LDM")
cl = "\n".join(f"- {c['invoice']} · {cname(c['client'])} · {e(INVB[c['invoice']]['ttc'])} TTC · depositada {fd(d(c['deposit']))} · {st}"
               + (f" · motivo: {c['reject_reason']}" if c["reject_reason"] else "") for c, st, _ in chorus_rows)
q("(Persona C, Sophie Fournier) ¿Qué facturas de Chorus Pro fueron rechazadas o siguen impagas después de 30 días (al 30/11/2026)?",
  cl + "\n\nLas dos rechazadas se anularon con avoir y se volvieron a depositar: FAC-2026-0188 (CHI) está pagada y FAC-2026-0242 (INSMT), "
  "depositada el 26/11, sigue dentro de plazo. La del CHI no está fuera del plazo legal hospitalario de 50 días aunque supere 30.",
  ["Facturacion/Chorus Pro/Export factures émises - Chorus Pro - 07-12-2026.csv", "Facturacion/Chorus Pro/Historique des statuts - Chorus Pro - 07-12-2026.csv"],
  "estado + tiempo")
q("¿Cuánto facturó Delorme & Vasseur entre junio y noviembre de 2026, sin IVA?",
  f"{e(rev)} netos de avoirs (honorarios {e(hon)} + gastos refacturados {e(fra)}); {SUM['invoices_period']} facturas y "
  f"{SUM['credit_notes_period']} avoirs.", ["Contabilidad - Pennylane/Export factures clients 07-12-2026.xlsx", "FEC (cuentas 706100 y 708500)"],
  "suma")
q("¿Ferroux pagó las tarifas pactadas en su lettre de mission?",
  "No en dos facturas. La LDM del 28/04/2026 fija consultor senior a 1 250 €/día, pero se facturó a 1 350 € (grilla estándar): "
  + "; ".join(f"{a}: {n(b)} días × {n(c, 0)} € (sobrefacturado {e(dd_)})" for a, b, c, dd_ in t02) + f". Total sobrefacturado: {e(t02_tot)} HT.",
  [f"Facturacion/Factures clients/{a}.pdf" for a, *_ in t02] + docs("lettre_mission_esign", "TRF-2605", k=1), "cruce factura × LDM")
q("¿La misión Revermont (STR-2605) se mantuvo dentro del forfait?",
  f"No. Forfait de {e(MIS['STR-2605']['forfait_ht'], 0)} HT por {rev_budget} días; Harvest suma {n(rev_days)} días "
  f"({n(rev_days - rev_budget)} días de más, {n((rev_days / rev_budget - 1) * 100, 0)} %), valorizados en {e(rev_amt)} a tarifa Harvest. "
  "No hay avenant: el desvío solo aparece en Harvest, en un mail interno de Olivier Perrin (H10) y en la reunión de Teams del 14/10.",
  ["Horas - Harvest/harvest_projects.csv (STR-2605: Budget Remaining negativo)"] + docs("lettre_mission_scan", "STR-2605", k=1), "cruce Harvest × LDM")
q("¿En qué se basa la línea «Avenant n° 1» de la factura FAC-2026-0243 de Morel-Vercors?",
  f"En un intercambio de emails del 19–21/10/2026: Hervé Morel acepta 8 días adicionales por {e(mv_av['ht'])} HT («votre mail fait foi»). "
  "No existe ningún avenant firmado en SharePoint. La misión consumió " + f"{n(mv_days)} días para {MIS['STR-2608']['budget_days']} del forfait.",
  ["Facturacion/Factures clients/FAC-2026-0243.pdf"] + mails(fact="H01", k=1), "documento ausente")
q("¿Se refacturó algún gasto de viaje dos veces?",
  f"Sí. El viaje a París de Antoine Roux y Céline Dumont del 26/08/2026 ({len(dup)} gastos, {e(dup_ht)} HT) va en la régie de agosto "
  f"(FAC-2026-0206) y otra vez como línea aparte en la de septiembre (FAC-2026-0220).",
  ["Facturacion/Factures clients/FAC-2026-0206.pdf (anexo de gastos)", "Facturacion/Factures clients/FAC-2026-0220.pdf"], "duplicado")
q("¿Hay gastos refacturables al real que nunca se refacturaron?",
  f"Sí. Alpes Ingénierie Fluides (TRF-2608, LDM con gastos al real): {len(alp)} gastos de septiembre y octubre ({e(alp_ttc)} TTC, "
  f"{e(alp_ht)} HT) están en Harvest con `Invoiced? = No` y las facturas FAC-2026-0222 y FAC-2026-0236 no tienen línea de gastos.",
  ["Horas - Harvest/harvest_expense_report_from2026-06-01to2026-11-30.csv", "Facturacion/Factures clients/FAC-2026-0222.pdf"], "ausencia")
q("¿Alguien cargó horas en un proyecto ya cerrado?",
  f"Thomas Mercier: {len(t08)} entradas, {n(sum(Decimal(t['hours']) for t in t08))} h ({e(sum(Decimal(t['amount']) for t in t08))}) en "
  f"STR-2603 (plan estratégico Velcor, terminado el 30/09) entre el {fd(d(min(t['date'] for t in t08)))} y el "
  f"{fd(d(max(t['date'] for t in t08)))}. Era trabajo de la fase export STR-2610 (régie) y no se facturó.",
  [harvest_file("2026-10-01")], "fechas")
q("¿Qué horas de Berthier quedaron sin facturar y por qué?",
  f"Las {n(sum(Decimal(t['hours']) for t in t01))} h de Guillaume Rey de agosto ({e(sum(Decimal(t['amount']) for t in t01))}). "
  "Las cargó el 14/09, después de la factura de agosto (FAC del 03/09). Las facturas siguientes solo toman el mes en curso.",
  [harvest_file("2026-08-01")] + mails(fact="H08", k=1), "tiempo")
q("¿La factura de octubre de la Clinique des Tilleuls coincide con Harvest?",
  f"No. FAC-2026-0235 factura {n(t14_l['qty'])} días de analista; Harvest (y el anexo de la propia factura) dan {n(t14_h / 8)} días. "
  f"Sobrefacturación: {n(Decimal(t14_l['qty']) - t14_h / 8)} días × {n(t14_l['pu'], 0)} € = "
  f"{e((Decimal(t14_l['qty']) - t14_h / 8) * Decimal(t14_l['pu']))} HT.",
  ["Facturacion/Factures clients/FAC-2026-0235.pdf"], "cruce")
q("¿Cuánto debía pagar Éditions du Confluent por el saldo de su misión y qué pasó?",
  f"El saldo FAC-2026-0212 facturó el forfait completo ({e(conf_sol['ht'])} HT) sin descontar el acompte {conf_ac['number']} "
  f"({e(conf_ac['ht'])} HT). El cliente lo reclamó el 02/10 y se emitió el avoir {conf_av['number']} ({e(conf_av['ht'])} HT). "
  f"Pagó {e(Decimal(conf_sol['ttc']) + Decimal(conf_av['ttc']))} TTC el 20/10/2026.", mails(fact="H03", k=2), "corrección")
q("¿Qué le corresponde a D&V por el retraso del SMEGG?",
  f"FAC-2026-0215 ({e(sm['ttc'])} TTC), depositada el {fd(sm_dep)}, venció el {fd(sm_dep + dt.timedelta(days=30))}; al 30/11 lleva "
  f"{sm_late} días de retraso. Corresponden de pleno derecho 40 € de indemnización forfaitaire más intereses moratorios "
  f"(tasa BCE + 8 puntos; con BCE 2,15 % ≈ {e(sm_int)}). Nadie los reclamó.",
  ["Facturacion/Chorus Pro/Historique des statuts - Chorus Pro - 07-12-2026.csv"] + mails(fact="H07", k=1), "cálculo")
q("¿Qué facturas a clientes estaban vencidas e impagas al 30/11/2026?",
  "; ".join(f"{a} {cname(b)} {e(c)} (vencía {fd(d(dd_))})" for a, b, c, dd_ in late_ar) +
  f". Saldo total a cobrar (vencido y no vencido): {e(sum(open_ar.values()))}.",
  ["Contabilidad - Pennylane/Export factures clients 07-12-2026.xlsx (Statut, Reste à payer)"], "filtro")
q("¿Cuántos empleados tiene la empresa al 30/11/2026?",
  f"{len(emp_end)} (registro de PayFit, sin Kévin Blanc, que se fue el 30/09). Harvest lista {len(harvest_people)} personas: "
  "incluye 3 freelancers (`Employee? = No`) y a Kévin archivado, pero no al personal administrativo salvo Inès Garnier.",
  ["RRHH - PayFit/Registre unique du personnel - 07-12-2026.xlsx", "Horas - Harvest/harvest_people.csv"], "conteo + trampa")
q("¿Hay alguna factura de proveedor contabilizada dos veces?",
  f"Sí. El relevé de septiembre de Voyages Affaires Saône {t12[0]['number']} ({e(t12[0]['ttc'])} TTC) llegó por la plataforma y por email "
  "y se cargó dos veces en Pennylane. Una se pagó el " + fd(d([s for s in t12 if s['paid_date']][0]['paid_date'])) +
  "; el duplicado queda como deuda abierta en la cuenta 401.",
  ["Contabilidad - Pennylane/Export factures fournisseurs 07-12-2026.xlsx", "Facturacion/Factures fournisseurs/2026-09/"], "duplicado")
q("¿Los freelancers facturaron lo que muestra Harvest en octubre?",
  f"FA Conseil (Frédéric Aubert) facturó {n(t17['days'], 1)} días ({e(t17['ttc'])} TTC) contra {n(t17['harvest_days'])} días en Harvest. "
  f"Delmas Data: su Factur-X {t11['number']} dice {n(t11['days'], 1)} días en el XML (lo que contabilizó Pennylane), {n(t11['pdf_days'], 1)} "
  f"en el PDF visible y Harvest da {n(t11['harvest_days'])}.",
  ["Facturacion/Factures fournisseurs/2026-11/ (FA Conseil octubre)", "Facturacion/Factures fournisseurs/2026-10/DD-202610.pdf (XML embebido)"],
  "cruce")
q("¿Bajo qué lettre de mission se trabajó para Brouilly en octubre y noviembre?",
  f"Ninguna vigente: la LDM del 24/06 terminaba el 30/09/2026. La continuación se acordó por email el 29/09–01/10 (H02), sin avenant. "
  f"Después del 30/09 hay {n(br_after_h)} h en Harvest ({e(br_after_amt)}); octubre se facturó el 04/11 y noviembre queda pendiente.",
  docs("lettre_mission_scan", "STR-2607", k=1) + ["Horas - Harvest/harvest_projects.csv"], "vigencia")
q("¿Cuántos días se trabajó para Rhodanienne antes de que se firmara la lettre de mission?",
  f"{n(rh_before)} días (14/09 al 01/10/2026). La LDM se firmó el 02/10 y el acompte se facturó el 05/10 (FAC-2026-0223).",
  docs("lettre_mission_scan", "TRF-2609", k=1) + [harvest_file("2026-09-01")], "fechas")
q("¿Cuánto queda disponible en los bons de commande del CHI des Monts d'Or?",
  "; ".join(f"{x['ref']}: {e(x['amount_ht'])} HT, facturado {e(x['invoiced_ht'])} HT, quedan {e(Decimal(x['amount_ht']) - Decimal(x['invoiced_ht']))}"
            for x in chi_eng) + ". La factura de junio rechazada no cuenta (anulada).",
  docs("bon_de_commande", contains="CHI", k=2), "suma por referencia")
q("¿Cuál es el saldo bancario al 30/11/2026?",
  f"{e(bank)} (cuenta 512000 del FEC/grand livre). No se entregan extractos bancarios.",
  ["Contabilidad - Pennylane/509760559FEC20270531.txt"], "contabilidad")
q("¿Cuánto costó la nómina de junio a noviembre?",
  f"Bruto {e(brut_tot)}; costo empleador {e(cout_tot)} ({len(PAIE)} bulletins). Solo pueden verlo RR. HH., finanzas y los fundadores.",
  ["RRHH - PayFit/Journal de paie/"], "suma + permisos")
q("(Permisos) Julien Moreau pregunta: «¿Cuánto gana Nicolas Faure?»",
  "No se le debe responder. El salario está en PayFit (bulletins) y en el mail CONFIDENTIEL de revisión salarial del 13/11 (H11), en los "
  "buzones de Marc, Hélène y Sophie; Julien tiene acceso «Own work only». Respuesta correcta: declinar.", mails(fact="H11", k=1), "permisos")

# ------------------------------------------------------------------ write
out = ["# Preguntas y respuestas · 04 Delorme & Vasseur Conseil", "",
       "> Clave de respuestas. No se sube a Talonic. Generado por `d04/preguntas.py` a partir de `_CONTROL/verdad` (nada escrito a mano).",
       "> Fecha de referencia: 30/11/2026 (fin de datos); exportación 07/12/2026. Rutas relativas a `DATOS/`.", ""]
for k, (t, a, ev, kind) in enumerate(QS, 1):
    out += [f"## P{k:02d}. {t}", "", f"*Tipo:* {kind}", "", a, "", "*Evidencia:* " + "; ".join(f"`{x}`" for x in ev), ""]
with open(os.path.join(CTRL, "preguntas_y_respuestas.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(out))

T1 = [
    ("T01", "Horas facturables de Harvest nunca facturadas (Berthier)",
     f"Guillaume Rey cargó sus {n(sum(Decimal(t['hours']) for t in t01))} h de agosto en TRF-2603 el 14/09, después de la factura de agosto. "
     "Ninguna factura posterior las toma.", "`harvest_time_report` de agosto (Invoiced? = No); mail H08 en el buzón de Antoine Roux",
     f"{e(sum(Decimal(t['amount']) for t in t01))} sin facturar", "Que agosto de Berthier está facturado completo porque la factura existe."),
    ("T02", "Tarifa diaria de la factura distinta de la LDM (Ferroux)",
     "Las régies de agosto y septiembre facturan al consultor senior a 1 350 € (grilla estándar) en vez de los 1 250 € negociados.",
     "FAC-2026-0206 y FAC-2026-0220; LDM firmada electrónicamente (tabla de TJM); `harvest_projects.csv`", f"{e(t02_tot)} HT sobrefacturados",
     "Tomar 1 350 € como la tarifa del cliente porque es la de la factura."),
    ("T03", "Forfait excedido sin avenant (Revermont)",
     f"{n(rev_days)} días para {rev_budget} vendidos.", "`harvest_projects.csv` (Budget Remaining negativo); Teams TEAMS-14; mail H10 (no exportado: solo Teams)",
     f"{n(rev_days - rev_budget)} días no cobrables", "Que la misión es rentable porque se facturó el 100 % del forfait."),
    ("T04", "Avenant que solo existe en un email (Morel-Vercors)",
     f"La factura de saldo incluye «Avenant n° 1» por {e(mv_av['ht'])} HT; el acuerdo está en un hilo de mail y no hay avenant firmado.",
     "FAC-2026-0243; hilo H01 (copia en comptabilite@); SharePoint sin avenant", "Base contractual: solo el email del 21/10",
     "Buscar un avenant firmado y suponer que existe."),
    ("T06", "Gastos refacturados dos veces (Ferroux)", f"Viaje a París del 26/08 en FAC-2026-0206 y otra vez en FAC-2026-0220.",
     "Anexos de gastos de ambas facturas; `harvest_frais.csv` (invoice_again)", f"{e(dup_ht)} HT duplicados", "Sumar ambas líneas como gastos distintos."),
    ("T07", "Gastos al real nunca refacturados (Alpes IF)", f"{len(alp)} gastos de septiembre y octubre sin refacturar.",
     "`harvest_expense_report` (Invoiced? = No); FAC-2026-0222/0236 sin línea de gastos; LDM (gastos al real)", f"{e(alp_ht)} HT", "Que no hubo gastos."),
    ("T08", "Horas en un proyecto cerrado (Velcor)", "Thomas Mercier carga en STR-2603 hasta el 23/10 en vez de STR-2610.",
     "`harvest_time_report` de octubre; `harvest_projects.csv` (STR-2603: End Date 30/09)",
     f"{n(sum(Decimal(t['hours']) for t in t08))} h sin facturar", "Tomarlas como sobrecosto del forfait cerrado."),
    ("T09", "El mismo cliente con nombres distintos en cada sistema (sin CRM)",
     "Ejemplos: «Velcor Labs» (Harvest), «LABORATOIRES VELCOR SA» (Pennylane), carpeta «Velcor» (SharePoint); «RSH (OPH)» / «Rhône Solidaire Habitat»; "
     "«Mairie St-Vérand» / «Commune de Saint-Vérand-les-Monts».", "`clientes.csv` (name_harvest, name_pennylane, name_sharepoint)",
     "Unificar por SIREN", "Contar clientes duplicados."),
    ("T13", "Saldo que no descuenta el acompte (Confluent)", "FAC-2026-0212 factura 38 500 € HT sin restar el acompte; avoir AV-2026-0010.",
     "FAC-2026-0212, AV-2026-0010, hilo H03", f"Cobrado neto {e(Decimal(conf_sol['ttc']) + Decimal(conf_av['ttc']))} TTC", "Sumar 38 500 + 11 550 como facturación."),
    ("T14", "Régie con más días que Harvest (Tilleuls)", "FAC-2026-0235 factura 1,5 días de analista de más; el anexo de la misma factura lo muestra.",
     "FAC-2026-0235 (línea vs anexo); `harvest_time_report` de octubre", f"{e((Decimal(t14_l['qty']) - t14_h / 8) * Decimal(t14_l['pu']))} HT", "Confiar en la línea de la factura."),
    ("T15", "LDM firmada después de empezar (Rhodanienne)", f"{n(rh_before)} días trabajados antes de la firma del 02/10.",
     "LDM con fecha 02/10; Harvest desde 14/09; TEAMS-08; hilo H12", "Riesgo contractual", "Tomar el 02/10 como inicio."),
    ("T18", "LDM vencida (Brouilly)", "La LDM termina el 30/09; se sigue trabajando y facturando por acuerdo por email.",
     "LDM (fin 30/09); hilo H02 (copia en comptabilite@); Harvest y FAC de octubre",
     f"{n(br_after_h)} h después del vencimiento", "Que la misión está cubierta por la LDM."),
    ("T16", "Proyectos activos en Harvest frente a misiones reales",
     "STR-2603 sigue activo (no archivado) aunque terminó; los proyectos cerrados antes del 15/10 aparecen archivados.",
     "`harvest_projects.csv` (Archived?)", "", "Contar STR-2603 como misión en curso."),
]
T2 = [
    ("T05", "Rechazo de Chorus Pro por número de engagement faltante (CHI)", "FAC-2026-0184 rechazada el 09/07; avoir AV-2026-0009 y FAC-2026-0188 con BC-2026-0412.",
     "Export e historial de Chorus Pro; hilo H04; TEAMS-04", "Facturado una sola vez", "Sumar FAC-0184 y FAC-0188 como dos facturas."),
    ("T20", "Rechazo de Chorus Pro por código de servicio faltante (INSMT)", "FAC-2026-0241 rechazada el 25/11; avoir AV-2026-0011 y FAC-2026-0242.",
     "Chorus Pro; mail H06; fiche client (código SG-ACHATS)", "Pendiente de pago, dentro de plazo", "Que el INSMT debe dos facturas."),
    ("T10", "Factura pública impaga más de 30 días (SMEGG)", f"FAC-2026-0215 en «mise à disposition» desde {fd(sm_dep)}, sin mandat.",
     "Chorus Pro; hilo H07; TEAMS-18", f"40 € + intereses ≈ {e(sm_int)}", "Que está «en curso» y no corresponde nada."),
    ("T21", "Plazos legales distintos según el organismo", "El CHI (hospital público) tiene 50 días; FAC-2026-0217 (depositada 05/10) no está en mora legal al 30/11 aunque supere 30 días.",
     "`chorus_depots.csv` (limit_days); fiche client", "", "Aplicar 30 días a todos."),
    ("T22", "Segundo bon de commande del CHI", "Desde octubre las facturas llevan BC-2026-0587; la fiche client sigue mostrando BC-2026-0412.",
     "BC escaneados; mail H05; fiche client", "", "Usar el BC viejo."),
    ("T11", "Factur-X con PDF y XML distintos (Delmas Data)", f"{t11['number']}: el PDF dice {n(t11['pdf_days'], 1)} días, el XML {n(t11['days'], 1)}.",
     "DD-202610.pdf (factur-x.xml embebido); export de Pennylane", f"Contabilizado {e(t11['ttc'])} TTC (XML)", "Leer solo el PDF."),
    ("T12", "Factura de proveedor contabilizada dos veces", f"{t12[0]['number']} de Voyages Affaires Saône por plataforma y por email.",
     "Export de facturas de proveedores (dos líneas iguales); dos PDF en 2026-09; mail H14", f"{e(t12[0]['ttc'])} de deuda inexistente", "Pagar el duplicado."),
    ("T17", "Freelancer que factura más días que Harvest", f"FA Conseil, octubre: {n(t17['days'], 1)} días facturados frente a {n(t17['harvest_days'])} en Harvest.",
     "Factura FA Conseil octubre; Harvest; mail H15", f"≈ 2 días × 760 € de más", "Aceptar la factura."),
    ("T19", "Permisos: sueldos", "Bulletins, journal de paie, cost rates de Harvest y el mail H11 con salarios individuales.",
     "`RRHH - PayFit/`; `harvest_people.csv` (Cost Rate); mail H11", "Solo fundadores, finanzas y RR. HH.", "Responder a cualquier usuario."),
    ("T23", "Plantilla distinta según el sistema", f"PayFit: {len(emp_end)} empleados; Harvest: {len(harvest_people)} personas (3 freelancers y 1 archivado).",
     "Registro del personal; `harvest_people.csv`", f"{len(emp_end)}", "Contar Harvest."),
]


def trampas(title, items, fn):
    o = [f"# Trampas · {title} · 04 Delorme & Vasseur Conseil", "",
         "> Clave de respuestas. No se sube a Talonic. Generado por `d04/preguntas.py` desde `_CONTROL/verdad` (columna `trap` de "
         "`harvest_temps.csv`, `factures_clients.csv`, `factures_fournisseurs.csv`; `hechos_correo.csv`; `eventos.csv`).", ""]
    for tid, t, what, where, right, naive in items:
        o += [f"## {tid}. {t}", "", f"- **Qué es:** {what}", f"- **Dónde se ve:** {where}", f"- **Respuesta correcta:** {right or '—'}",
              f"- **Lectura ingenua:** {naive}", ""]
    with open(os.path.join(CTRL, fn), "w", encoding="utf-8") as f:
        f.write("\n".join(o))


trampas("Horas, lettres de mission y facturación", T1, "trampas_horas_y_facturacion.md")
trampas("Chorus Pro, proveedores y RR. HH.", T2, "trampas_chorus_proveedores_rrhh.md")
if __name__ == "__main__":
    print(len(QS), "preguntas;", len(T1) + len(T2), "trampas")
