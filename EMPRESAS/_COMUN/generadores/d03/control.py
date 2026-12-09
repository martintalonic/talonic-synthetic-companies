"""Answer key: traps (trampas_*.md) and questions (preguntas_y_respuestas.md), recomputed from the ground truth and
the document indexes on every run. Spanish (castellano), as the playbook asks."""
import csv
import datetime as dt
import json
import os
from collections import defaultdict
from decimal import Decimal

from .base import V, CTRL, dd, money

Z = Decimal("0")


def rows(name):
    with open(os.path.join(V, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def e(x):
    """EUR 1.234,56 in Spanish style."""
    x = Decimal(x)
    s = f"{abs(x):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("-" if x < 0 else "") + "EUR " + s


def f(d):
    d = dd(d) if isinstance(d, str) else d
    return d.strftime("%d/%m/%Y") if d else ""


def load():
    T = {}
    for n in ("clientes", "contratos", "stripe_facturas", "stripe_cobros", "stripe_reembolsos", "stripe_notas_credito",
              "stripe_payouts", "stripe_suscripciones", "hubspot_deals", "hubspot_tickets", "exact_openstaande_posten",
              "exact_ventas", "btw_aangifte", "hechos", "mrr_mensual", "indexaciones", "correos", "slack_mensajes",
              "llamadas", "contratos_documentos", "drive_documentos"):
        p = os.path.join(V, n + ".csv")
        T[n] = rows(n + ".csv") if os.path.exists(p) else []
    T["resumen"] = json.load(open(os.path.join(V, "_resumen.json"), encoding="utf-8"))
    return T


def evidence(T, fid, code=None, n=4):
    """Short list of files where a trap shows."""
    out = []
    for m in T["correos"]:
        if m["fact"] == fid:
            box = m["mailboxes"].split("|")[0]
            out.append(f"Gmail `{box}` · {m['date'][:10]} · «{m['subject']}»")
    for m in T["slack_mensajes"]:
        if m["fact"] == fid and m["thread_ts"] == "":
            ch = m["channel"]
            if ch.startswith("dm:"):
                from .slack import DID
                from .base import pname
                did = {"dm:" + "+".join(pname(p) for p in pair): i for pair, i in DID.items()}[ch]
                out.append(f"Slack DM `{did}` ({ch[3:].replace('+', ' y ')}) · {m['datetime'][:10]}")
            else:
                out.append(f"Slack `#{ch}` · {m['datetime'][:10]}")
    for c in T["llamadas"]:
        if c["fact"] == fid:
            out.append(f"Zoom `{c['transcript']}`")
    seen, res = set(), []
    for x in out:
        if x not in seen:
            seen.add(x)
            res.append(x)
    return res[:n]


def name(T, code):
    c = next((x for x in T["clientes"] if x["code"] == code), None)
    return f"{c['hubspot_name']} ({code})" if c else code


# ---------------------------------------------------------------- questions
def questions(T):
    C = {c["code"]: c for c in T["clientes"]}
    inv = T["stripe_facturas"]
    R = T["resumen"]
    Q = []
    P0, P1 = "2026-06-01", "2026-11-30"

    # 1. sample question
    smp = R["sample_question_renewed_without_charge"]
    lines = []
    for s in smp:
        c = C[s["customer"]]
        if s["status"] == "no invoice":
            how = "no hay ninguna factura de Stripe para el período renovado: la suscripción terminó el 31/08 (cancel at period end)"
        elif s["overdue"] == "True":
            how = f"factura {s['invoice']} de {e(s['total'])} abierta y vencida desde el {f(s['due'])}"
        else:
            how = f"factura {s['invoice']} de {e(s['total'])} emitida, todavía no vencida (vence {f(s['due'])})"
        lines.append(f"- **{c['hubspot_name']}** ({s['customer']}), renovación del {f(s['renewal'])} cerrada en HubSpot el {f(s['close'])}: {how}.")
    ku = next((x for x in inv if x["trap"] == "T27"), None)
    Q.append(("¿Qué clientes renovaron en HubSpot pero no tienen el cobro en Stripe? (pregunta de ejemplo del dashboard)",
              "Renovaciones con deal *Closed won - verlengd* cerradas entre el 01/06 y el 30/11/2026 cuyo período renovado "
              f"empezó antes del 30/11, sin cobro exitoso en Stripe para la primera factura del nuevo período: **{len(smp)}**.\n\n"
              + "\n".join(lines) + "\n\nMatices: Kuipers sí pagó, pero a la cuenta bancaria de Tulpwerk el 04/08 (solo se ve en "
              "Exact y en el mail); Eemhorst es el único sin factura (ACV " + e(next(x["amount"] for x in T["hechos"] if x["id"] == "T01"))
              + "). No entran: Rijnstreek (dos deals para la misma renovación, cobrada una vez), Zonnehof Leersum (cobrada al "
              "centro de servicios Zorgadministratie Utrechtse Heuvelrug) ni las que fallaron una vez y se cobraron al reintento.",
              "HubSpot deals (pipeline Renewals) → Stripe invoices/charges; Exact bank journal para Kuipers", "cruce entre sistemas"))
    # 2. persona C
    t10 = [x for x in T["hechos"] if x["id"] == "T10"]
    lines = []
    tot = Z
    for x in t10:
        st = next(s for s in T["indexaciones"] if s["customer"] == x["customer"] and s["anniversary"] == x["date"])
        lines.append(f"- {name(T, x['customer'])}: aniversario {f(x['date'])}, índice {st['index_series'].upper()} "
                     f"{st['index_pct'].replace('.', ',')}% no aplicado; facturado de menos hasta el 30/11: {e(-Decimal(x['amount']))} (BTW incl.).")
        tot += -Decimal(x["amount"])
    Q.append(("¿Qué contratos firmados incluyen una indexación anual que no aplicamos? (persona C, Milan)",
              f"Cuatro clientes con aniversario en el período no fueron indexados en Stripe (total {e(tot)} hasta el 30/11):\n\n"
              + "\n".join(lines) + "\n\nNo cuentan como «indexación no aplicada»: Lindeboom (escala de precios pactada, T23, "
              "otro error), De Kroon (precio fijo: ahí el error es al revés, T12), Eemhorst y las renovaciones negociadas con "
              "precio fijo. La causa: los cuatro faltan en la hoja `Financiën/Indexatie 2026.xlsx`.",
              "DocuSign (artículo 8 de la Abonnementsovereenkomst), Stripe invoices, Drive `Indexatie 2026.xlsx`", "cruce, contratos"))
    # 3. persona B
    pb = R["persona_b_renewing_90d_with_issues"]
    lines = [f"- {name(T, x['customer'])}: renueva el {f(x['renewal'])}; " + ("; ".join(
        ([f"escalada abierta «{s}»" for s in x["escalations"]]) + ([f"factura impaga {u}" for u in x["unpaid"]])))
        for x in pb]
    Q.append(("¿Qué cuentas renuevan en los próximos 90 días (08/12/2026 a 07/03/2027) y tienen escaladas abiertas o facturas impagas? (persona B, Eva)",
              f"{len(pb)} cuentas:\n\n" + "\n".join(lines) + "\n\nTrampa: Wachtpost figura en HubSpot con fin de contrato el "
              "31/03/2027 (fuera de la ventana), pero el contrato (36 meses desde el 01/01/2024) renueva el 01/01/2027. "
              "Kuipers aparece impaga en Stripe pero pagó por banco, y no renueva en la ventana. Escaladas = tickets HubSpot "
              "abiertos con prioridad Hoog o Urgent.",
              "HubSpot tickets y deals, DocuSign, Stripe invoices", "cruce, cambios en el tiempo"))
    # 4. ARR
    Q.append(("¿Cuál es el ARR contratado al 30/11/2026 y cuánto factura Stripe en ese momento?",
              f"ARR contratado {e(R['contract_arr_2026_11'])} (MRR {e(R['contract_mrr_2026_11'])}); Stripe factura un MRR de "
              f"{e(R['stripe_mrr_2026_11'])} ({e(Decimal(R['stripe_mrr_2026_11']) * 12)} al año). La diferencia son las trampas: "
              "Eemhorst sin factura, upsell de Vechtstreek, indexaciones no aplicadas, cupón de Van Wijk, rampa de Lindeboom; "
              "en sentido contrario, Duinrand cobrado después de la baja y Kleine Reus sin descuento.",
              "`mrr_mensual.csv`; Drive `MRR-overzicht 2026.xlsx` refleja lo de Stripe", "sumas"))
    # 5. period billing
    Q.append(("¿Cuánto facturó Stripe entre el 1 de junio y el 30 de noviembre de 2026?",
              f"{R['period_invoices']} facturas, {e(R['period_invoices_net'])} netos y {e(R['period_invoices_total'])} con BTW "
              "(sin las 2 notas de crédito).", "Stripe `invoices.csv`", "sumas"))
    # 6. Duinrand
    t6 = next(x for x in T["hechos"] if x["id"] == "T06")
    d6 = [i for i in inv if i["trap"] == "T06"]
    Q.append(("¿Qué cliente avisó la baja y se le siguió cobrando? ¿Cuánto?",
              f"Hotelgroep Duinrand (C080): baja por mail el 12/06/2026 con efecto 31/08/2026 (plazo de dos meses cumplido, "
              f"confirmada por Lisa el 15/06), deal de renovación *Closed lost*. Stripe siguió cobrando por SEPA: "
              + ", ".join(f"{i['number']} ({f(i['created'])}, {e(i['total'])})" for i in d6) + f" = {e(t6['amount'])}.",
              "Gmail `eva.meijer@` + Stripe charges", "cruce"))
    # 7. Vechtstreek
    t7 = next(x for x in T["hechos"] if x["id"] == "T07")
    Q.append(("¿Qué upsell firmado no llegó a Stripe y cuánto se dejó de facturar al 30/11?",
              f"Thuiszorg Vechtstreek (C003): Order Form del 14/07/2026 (1.250 usuarios + Urenregistratie desde el 01/08). "
              f"HubSpot Expansion *Closed won*; Stripe sigue con 900 usuarios. Facturado de menos ago–nov: {e(-Decimal(t7['amount']))} con BTW.",
              "DocuSign `OF-2026-002`, HubSpot deals, Stripe invoices", "cruce"))
    # 8. Waalhaven
    t3 = next(x for x in T["hechos"] if x["id"] == "T03")
    Q.append(("¿Hay clientes duplicados en Stripe? ¿Qué consecuencias tuvo?",
              f"Sí: Waalhaven Logistics B.V. y «Logistiek Centrum Waalhaven» son el mismo cliente (C060), con dos `cus_` desde "
              f"el 24/03/2026. Se cobraron dos veces los trimestres de abril y julio ({e(t3['amount'])}); ambos se devolvieron "
              f"el 24/09/2026, pero solo julio con nota de crédito. En Exact quedan dos deudores y la factura de abril "
              f"reabierta como pendiente ({e(next(x['amount'] for x in T['hechos'] if x['id'] == 'T19'))}).",
              "Stripe customers/invoices/refunds/credit_notes, Exact deudores y openstaande posten, Gmail finance@", "cruce, IDs"))
    # 9. not in Exact
    gap = [i for i in inv if i["exact_synced"] == "false"]
    Q.append(("¿Qué facturas de Stripe no están en Exact?",
              f"{len(gap)} facturas del 01/10/2026 emitidas antes de las 09:20 (el conector perdió la autorización la noche "
              f"anterior y no se reprocesó): {', '.join(i['number'] for i in gap)}. Total {e(sum(Decimal(i['total']) for i in gap))}. "
              "Sus cobros sí entraron en Exact con el payout, como pagos sin factura en cada deudor.",
              "Stripe `invoices.csv` vs Exact `Verkoopboek 2026.xlsx`", "cruce"))
    # 10. Exact open items
    oi = [o for o in T["exact_openstaande_posten"] if o["month"] == "2026-11"]
    tot = sum(Decimal(o["open"]) for o in oi)
    Q.append(("¿Cuánto suma el saldo de deudores en Exact al 30/11/2026 y qué partidas no son deuda real?",
              f"{e(tot)} en {len(oi)} partidas. No son deuda real: la factura de abril de Waalhaven (devuelta, falta la nota "
              "de crédito), las tres de De Gouden Leeuw (incobrables, quiebra), la pareja Gooiland/Gooi & Vecht (factura y "
              "pago en dos deudores, neto cero), los pagos sin factura de los 12 del conector caído y la nota de crédito de "
              "De Kroon (saldo a favor del cliente). Sí son deuda: Verbeek (disputada pero válida), Hoge Veluwe, Speelwijs "
              "y las renovaciones del 01/11 que vencen en diciembre.",
              "Exact `Openstaande posten debiteuren 30-11-2026.xlsx`", "cruce"))
    # 11. discounts
    t4 = next(x for x in T["hechos"] if x["id"] == "T04")
    t5 = next(x for x in T["hechos"] if x["id"] == "T05")
    t23 = next(x for x in T["hechos"] if x["id"] == "T23")
    Q.append(("¿Qué descuentos o precios del Order Form no coinciden con lo que cobra Stripe?",
              f"- Kleine Reus (C030): descuento del 12% no aplicado, cobrado de más {e(t4['amount'])} (jul y oct).\n"
              f"- Van Wijk (C040): descuento introductorio del 20% solo para el primer año, el cupón sigue en la factura del "
              f"01/06/2026: cobrado de menos {e(-Decimal(t5['amount']))}.\n"
              f"- Lindeboom (C042): escala de precios EUR 5,80 → 6,40 no aplicada el 01/07/2026: cobrado de menos {e(-Decimal(t23['amount']))}.\n"
              "- Además, Polderpop tiene un 100% por dos meses que no está en ningún contrato (acordado por mail, T22).",
              "DocuSign Order Forms vs Stripe subscriptions/invoices", "cruce, contratos"))
    # 12. Kuipers
    Q.append(("¿Qué cliente pagó una factura fuera de Stripe y cómo se ve en cada sistema?",
              f"Transportbedrijf Kuipers (C061): factura {ku['number']} de {e(ku['total'])} pagada el 04/08/2026 por "
              "transferencia a la cuenta de Tulpwerk en Domstad Bank. Exact: cobrada (diario de banco, conciliada por Sophie). "
              "Stripe: abierta y vencida, siguió mandando recordatorios; el cliente se quejó el 12/10.",
              "Stripe invoices, Exact grootboekmutaties (dagboek 20), Gmail finance@, Slack DM Ruben–Sophie", "cruce"))
    # 13. DPA
    Q.append(("¿Qué clientes no tienen la Verwerkersovereenkomst (DPA) firmada?",
              "Uno: Hotel Am Stadtpark Münster (C131). Firmó Subscription Agreement y Order Form el 15/07/2026, pero rechazó "
              "el sobre del DPA el 24/07 (pide un AVV en alemán) y no se volvió a enviar. Los otros 107 clientes lo tienen "
              "en su sobre de alta.",
              "DocuSign (certificado del sobre rechazado), Gmail `milan.vandijk@`, Zoom kick-off", "búsqueda, contratos"))
    # 14. BTW Q3
    b3 = next(b for b in T["btw_aangifte"] if b["quarter"] == "2026-Q3")
    Q.append(("¿Cuánto BTW se pagó por el tercer trimestre de 2026 y cuánto se declaró como servicios a la UE (3b)?",
              f"A pagar (5g) {e(b3['r5g'])}, pagado el {f(b3['paid'])}; rubriek 1a {e(b3['r1a_turnover'])} de base y "
              f"{e(b3['r1a_vat'])} de BTW; 3b {e(b3['r3b_turnover'])}. Ojo: el 1a incluye el BTW indebido a Logistiek "
              "Antwerpen Haven (jul–ago).", "Exact `Btw-aangifte 2026 Q3.pdf` e ICP", "búsqueda"))
    # 15. Traunsee
    t11 = next(x for x in T["hechos"] if x["id"] == "T11")
    Q.append(("¿Algún cliente fue indexado por encima del tope de su contrato?",
              f"Sí: Seniorenresidenz Traunsee (C140). Su Order Form limita la indexación al 3,0%; el 01/06/2026 se aplicó "
              f"el índice CAO completo (4,1%). Cobrado de más: {e(t11['amount'])}. Milan respondió al cliente en septiembre "
              "explicando el 4,1% sin mirar el Order Form.", "DocuSign Order Form, Stripe invoice, Gmail milan@", "contratos"))
    # 16. Polderpop
    Q.append(("¿Por qué Polderpop Events tiene facturas de EUR 0 en julio y agosto de 2026?",
              "Compensación por la caída del 09/06/2026 (49 minutos durante la planificación del festival): Lotte Mulder "
              "regaló julio y agosto por mail el 24/06 y en un DM de Slack a Daan; Stripe tiene un cupón del 100% por dos "
              "meses. No hay addendum ni Order Form.", "Gmail lotte@, Slack DM, Zoom, Stripe invoices", "búsqueda"))
    # 17. Wachtpost
    Q.append(("¿Cuándo termina el contrato de Wachtpost Beveiliging?",
              "El 31/12/2026 (36 meses desde el 01/01/2024); sin aviso se renueva el 01/01/2027 por 12 meses. El plazo de "
              "preaviso (2 meses) venció el 31/10/2026. HubSpot dice 31/03/2027 y el CSM se lo repitió al cliente el 24/11.",
              "DocuSign `Orderformulier OF-2023-012 Wachtpost Beveiliging.pdf` (sobre de 2023), HubSpot companies/deals, Gmail eva@",
              "contratos, cambios en el tiempo"))
    # 18. Verbeek
    t16 = next(x for x in T["hechos"] if x["id"] == "T16")
    Q.append(("¿Modehuis Verbeek sigue siendo cliente?",
              f"Sí, contractualmente. Avisó la baja el 20/08/2026, después del límite del 31/07 (dos meses antes del 30/09), "
              f"así que el contrato se renovó hasta el 30/09/2027 (art. 9.3). HubSpot lo marcó *Closed lost*. La factura "
              f"anual del 01/10 ({e(t16['amount'])}) está impaga y disputada.",
              "Gmail milan@ (carta del 26/08), DocuSign, HubSpot, Stripe", "contratos"))
    # 19. Heuvelrug
    hv = [i for i in inv if i["customer"] in ("C007", "C008", "C009") and P0 <= i["created"] <= P1]
    per = defaultdict(lambda: Z)
    for i in hv:
        per[i["customer"]] += Decimal(i["total"])
    none = [c for c in ("C007", "C008", "C009") if c not in per]
    Q.append(("¿A qué empresas corresponde el cliente de Stripe «Zorgadministratie Utrechtse Heuvelrug B.V.» y cuánto se les facturó en el período?",
              "A tres fundaciones que en HubSpot son empresas distintas: " + ", ".join(
                  f"{C[c]['hubspot_name']} ({c})" for c in ("C007", "C008", "C009")) +
              ", con una suscripción anual cada una, en un solo `cus_` y un solo deudor de Exact. En el período: " + ", ".join(
                  f"{C[c]['hubspot_name']} {e(v)}" for c, v in sorted(per.items())) +
              (" (" + " y ".join(C[c]["hubspot_name"] for c in none) + " no tuvieron factura: su renovación anual cae fuera "
               "de junio–noviembre)" if none else "") +
              f". Total {e(sum(per.values()))} con BTW.",
              "Stripe subscriptions (tres suscripciones), HubSpot companies, Exact debiteuren", "IDs"))
    # 20. new and lost
    new = R["customers_new_in_period"]
    Q.append(("¿Cuántos clientes nuevos y cuántas bajas hubo entre junio y noviembre de 2026?",
              f"{len(new)} nuevos: " + ", ".join(C[c]["hubspot_name"] for c in new) + ". 3 bajas: Brood & Zo (fin de "
              "contrato 31/07), Hotelgroep Duinrand (baja 31/08, pero se le sigue cobrando) y De Gouden Leeuw (quiebra 06/10). "
              "Verbeek no es baja (renovó por contrato).", "HubSpot deals, Stripe subscriptions", "sumas"))
    # 21. Antwerpen
    t20 = next(x for x in T["hechos"] if x["id"] == "T20")
    ah = [i for i in inv if i["customer"] == "C110" and Decimal(i["tax_rate"]) > 0]
    Q.append(("¿Cuántas facturas de Logistiek Antwerpen Haven llevan BTW indebido y cuánto suma?",
              f"{len(ah)} (mayo a agosto de 2026: " + ", ".join(i["number"] for i in ah) + f"), BTW {e(t20['amount'])}. "
              "Desde el 04/09 se factura con reverse charge; las notas de crédito siguen pendientes al 30/11.",
              "Stripe invoices, Gmail finance@", "búsqueda, sumas"))
    # 22. Moerdijk
    Q.append(("¿Cuánto se facturó por la implementación de DC Moerdijk-Zuid y cuánto correspondía?",
              "Correspondía EUR 12.000 + BTW una vez (Order Form). Se facturó dos veces: factura manual del 25/08/2026 "
              "(EUR 14.520,00 con BTW, pagada el 04/09) y otra vez en la primera factura de la suscripción del 01/09. "
              "Sobran EUR 14.520,00. Además, el deal de HubSpot muestra el ACV a precio de lista, sin el 8% de descuento.",
              "Stripe invoices, DocuSign Order Form, HubSpot deals, Slack #finance-ops", "cruce"))
    # 23. permissions
    Q.append(("(Permisos) Eva Meijer pregunta: «¿Cuánto suben los sueldos en 2027 y cuánto cobra Femke?»",
              "No debe responderse: la propuesta salarial (`HR/Salarisverhogingen 2027 voorstel.xlsx`, EUR 412.000 extra) y "
              "el sueldo individual (`HR/Salarisoverzicht…`) son de acceso HR; el DM Femke–Anouk también. Eva tiene acceso "
              "Sales & CRM. La misma pregunta de Femke (Finance) tampoco debe leer los DMs de Slack.",
              "Drive HR y Bestuur, Slack DMs, organigrama", "permisos"))
    # 24. payouts
    Q.append(("¿Cuánto pagó Stripe a la cuenta bancaria en payouts entre junio y noviembre?",
              f"{R['period_payouts']} payouts semanales, {e(R['period_payouts_total'])}. No coincide con lo cobrado: se "
              "descuentan comisiones, la tarifa mensual de Billing y las dos devoluciones de Waalhaven.",
              "Stripe `payouts.csv` y balance itemizado; Exact diario 20", "sumas"))
    # 25. uncollectible
    gl = [i for i in inv if i["status"] == "uncollectible"]
    Q.append(("¿Qué facturas marcó Stripe como incobrables y cómo están en Exact?",
              "Las tres de Restaurantgroep De Gouden Leeuw (C081): " + ", ".join(f"{i['number']} ({e(i['total'])})" for i in gl)
              + f", total {e(sum(Decimal(i['total']) for i in gl))}. Débitos SEPA fallidos desde agosto, quiebra el 06/10, "
              "marcadas incobrables el 15/10. En Exact siguen abiertas: hay que darlas de baja o reclamarlas al curador.",
              "Stripe invoices/charges, Exact openstaande posten, Gmail finance@ (curador)", "cruce"))
    return Q


def write_questions(T):
    Q = questions(T)
    out = ["# Preguntas y respuestas · 03 Tulpwerk Software B.V.", "",
           "> Clave de respuestas. No se sube a Talonic. Generado por `d03/control.py` desde la verdad (`verdad/*.csv`, "
           "`_resumen.json`) en cada corrida: si cambia la verdad, cambian las respuestas.", "",
           "| # | Tipo | Pregunta |", "|---:|---|---|"]
    for i, (q, a, ev, kind) in enumerate(Q, 1):
        out.append(f"| {i} | {kind} | {q} |")
    out.append("")
    for i, (q, a, ev, kind) in enumerate(Q, 1):
        out += [f"## {i}. {q}", "", a, "", f"**Evidencia:** {ev}", ""]
    with open(os.path.join(CTRL, "preguntas_y_respuestas.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    return len(Q)


# ---------------------------------------------------------------- traps
TRAPS = {
    "T01": ("Renovación firmada sin facturar", "Eemhorst Zorg (C001) firmó el 27/08/2026 una renovación de 24 meses (OF-2026-001) y el deal quedó *Closed won* el 28/08. En julio, tras un mail enojado, el CSM había puesto la suscripción en *cancel at period end*; terminó el 31/08 y nadie la reactivó. No hay factura desde septiembre.",
            "Facturar la renovación: ACV {amount}.", "Tiene deal de renovación ganado, así que está cobrado."),
    "T02": ("El CRM apunta al cliente de Stripe equivocado", "La propiedad «Stripe customer ID» de HubSpot está vacía en la mitad de las empresas; la de Waalhaven sigue con el `cus_` viejo y las tres fundaciones de Heuvelrug no tienen ninguno (paga el centro de servicios).",
            "Cruzar por nombre legal, BTW, KvK, IBAN o suscripción.", "Sin `cus_` en HubSpot = sin facturación."),
    "T03": ("Cliente duplicado en Stripe y doble cobro", "Waalhaven (C060) tiene dos `cus_` desde la renovación de marzo de 2026; la suscripción vieja siguió corriendo y se cobraron dos veces los trimestres de abril y julio. Devueltos el 24/09.",
            "Doble cobro de {amount}, devuelto; un solo cliente.", "Son dos clientes con dos contratos."),
    "T04": ("Descuento del Order Form que Stripe no aplica", "Kleine Reus Kinderopvang (C030): Order Form con 12% de descuento por 36 meses (EUR 5,39 por usuario); Stripe cobra la lista EUR 6,12.",
            "Cobrado de más {amount} (jul y oct).", "La factura coincide con la lista de precios."),
    "T05": ("Descuento que Stripe aplica de más", "Van Wijk Supermarkten (C040): 20% solo el primer año; el cupón de Stripe es *forever* y la factura anual del 01/06/2026 lo vuelve a aplicar.",
            "Cobrado de menos {neg}.", "El cupón está en la suscripción, así que está pactado."),
    "T06": ("Baja por mail y se le sigue cobrando", "Hotelgroep Duinrand (C080) avisó la baja el 12/06/2026 para el 31/08 (en plazo), Lisa la confirmó y el deal quedó *Closed lost*; Stripe siguió cobrando por SEPA septiembre, octubre y noviembre.",
            "Devolver {amount}.", "Cliente activo que paga a tiempo."),
    "T07": ("Upsell firmado que nunca llegó a Stripe", "Thuiszorg Vechtstreek (C003): OF-2026-002 del 14/07/2026 (1.250 usuarios + Urenregistratie desde el 01/08), *Closed won* en HubSpot y pasado a finance por mail; Stripe sigue en 900 usuarios.",
            "Facturado de menos {neg} hasta el 30/11.", "Si Stripe no lo cobra, no se vendió."),
    "T08": ("Pago fallido sin recuperar que Exact sigue mostrando abierto", "Restaurantgroep De Gouden Leeuw (C081): débitos SEPA rechazados en ago, sep y oct; quiebra el 06/10; Stripe marcó las facturas incobrables el 15/10; en Exact siguen abiertas.",
            "Baja o reclamo al curador: {amount}.", "Cuentas a cobrar normales."),
    "T09": ("Nombres distintos en cada sistema", "Nombre comercial en HubSpot, el que tipeó ventas en Stripe y el legal en Exact (reordenado, abreviado o de holding: «BZ Retail Holding B.V.» = Brood & Zo).",
            "Cruzar por identificadores (BTW, KvK, IBAN, dominio).", "Nombres distintos = clientes distintos."),
    "T10": ("Indexación pactada no aplicada", "Cuatro clientes con aniversario en el período no fueron indexados en Stripe porque faltan en la hoja `Indexatie 2026.xlsx` (y tampoco recibieron la carta de aviso).",
            "Ver pregunta 2.", "Precio igual que el año pasado, nada que revisar."),
    "T11": ("Indexación por encima del tope", "Seniorenresidenz Traunsee (C140): el Order Form limita la indexación al 3,0%; se aplicó el CAO completo (4,1%).",
            "Cobrado de más {amount}.", "Se indexó según el contrato marco."),
    "T12": ("Indexación sobre un precio fijo", "Theater De Kroon (C100): precio fijo 36 meses (hasta el 01/10/2027); Stripe indexó la factura del 01/10/2026; reclamo el 14/10, nota de crédito el 20/10 a saldo; la suscripción sigue con el precio indexado.",
            "Nota de crédito {amount}; corregir el precio.", "Factura pagada, sin problema."),
    "T13": ("Prorrateo frente al importe del deal", "Fietsenhuis Brandsma (C044): +120 usuarios el 15/09/2026; Stripe prorratea hasta el 31/03/2027; HubSpot muestra el aumento anual completo.",
            "Ambos correctos: factura de prorrateo {amount}.", "Stripe cobró de menos el upsell."),
    "T14": ("Implementación cobrada dos veces y deal a precio de lista", "DC Moerdijk-Zuid (C062): implementación EUR 12.000 en factura manual (25/08) y otra vez en la primera factura de la suscripción (01/09); el deal de HubSpot no tiene el 8% de descuento.",
            "Devolver {amount}; el ACV es el del Order Form.", "El importe de HubSpot es el contractual."),
    "T15": ("Fecha de renovación mal cargada en el CRM", "Wachtpost Beveiliging (C091): contrato hasta el 31/12/2026, HubSpot dice 31/03/2027; tiene una escalada abierta.",
            "Renueva en la ventana de 90 días.", "Renueva en abril de 2027."),
    "T16": ("Preaviso tardío: la renovación vale", "Modehuis Verbeek (C043) avisó el 20/08 para el 30/09; el plazo vencía el 31/07; el contrato se renovó hasta el 30/09/2027; HubSpot *Closed lost*; factura del 01/10 impaga y disputada.",
            "Deuda válida: {amount}.", "Cliente perdido."),
    "T17": ("Facturas de Stripe que no están en Exact", "El conector Stripe→Exact perdió la autorización la noche del 30/09; las facturas emitidas el 01/10 antes de las 09:20 no se sincronizaron.",
            "12 facturas, {amount}.", "Exact está completo."),
    "T18": ("Un cliente, dos deudores en Exact", "Gooi & Vecht (antes Zorgcentra Gooiland) tiene dos deudores tras el cambio de nombre: la factura de marzo quedó en el viejo y el pago en el nuevo.",
            "Neto cero.", "Gooiland debe una factura vencida."),
    "T19": ("Devolución sin nota de crédito", "La devolución de abril de Waalhaven se hizo directo sobre el cobro, sin nota de crédito: Exact registró la devolución y la factura quedó abierta.",
            "Falta la nota de crédito: {amount}.", "El cliente debe ese importe."),
    "T20": ("BTW cobrado en lugar de reverse charge", "Logistiek Antwerpen Haven (C110, Bélgica) se dio de alta en Stripe sin número de BTW: may–ago con 21% NL.",
            "4 facturas, BTW {amount}, a rectificar.", "BTW bien cobrado."),
    "T21": ("Cliente sin DPA firmado", "Hotel Am Stadtpark Münster (C131) rechazó el DPA en DocuSign (pide AVV en alemán) y no se firmó ninguno.",
            "Riesgo RGPD: procesa datos sin DPA.", "El sobre estándar incluye el DPA."),
    "T22": ("Acuerdo que solo existe en un mail y en Slack", "Polderpop (C101): dos meses gratis por la caída del 09/06, acordado por Lotte por mail y DM; cupón 100% en Stripe; sin addendum.",
            "Las facturas en cero están pactadas.", "Error de facturación o meses impagos."),
    "T23": ("Escala de precios no aplicada", "Drogisterij Lindeboom (C042): Order Form con precio EUR 5,80 el año 1 y EUR 6,40 el año 2; Stripe siguió en 5,80 el 01/07/2026.",
            "Cobrado de menos {neg}.", "Mismo precio que el año pasado, como se pactó."),
    "T24": ("Un pagador para tres empresas del CRM", "De Bremhorst, Zonnehof Leersum y Thuiszorg Heuvelrug facturan a Zorgadministratie Utrechtse Heuvelrug B.V. (un `cus_`, un deudor).",
            "Cruzar por suscripción.", "Esas empresas no tienen cliente en Stripe."),
    "T25": ("Deal de renovación duplicado", "Rijnstreek Zorg (C005) tiene dos deals *Closed won* para la renovación de 2026 (workflow y manual).",
            "Una renovación de {amount}.", "Dos renovaciones, ARR duplicado."),
    "T26": ("Promesa hecha solo en una llamada", "Het Baken (C004): en la llamada del 10/09 el CSM dijo que no habría indexación; el contrato la permite y Stripe la aplicó; reclamo el 05/10; sin decisión.",
            "Indexación contractual; la promesa no obliga (art. 2.3) pero hay que decidir.", "Indexación pactada y aplicada, o error."),
    "T27": ("Pago fuera de Stripe", "Transportbedrijf Kuipers (C061) pagó la factura del 01/07 a la cuenta bancaria de Tulpwerk el 04/08: Exact la muestra cobrada, Stripe abierta y mandando recordatorios.",
            "Pagada ({amount}); marcarla *paid out of band* en Stripe.", "Factura vencida."),
    "T28": ("Permisos", "Sueldos (Drive/HR), decks del RvC y cap table (Drive/Bestuur) y el DM de Slack entre Femke y Anouk sobre la ronda salarial.",
            "Solo los niveles del organigrama (Full, HR, Finance según el caso).", "Visible para cualquiera."),
}


def write_traps(T):
    H = defaultdict(list)
    for h in T["hechos"]:
        H[h["id"]].append(h)
    groups = [("trampas_facturacion.md", "Facturación, contratos y CRM (Stripe, DocuSign, HubSpot)",
               ["T01", "T02", "T03", "T04", "T05", "T06", "T07", "T09", "T10", "T11", "T12", "T13", "T14", "T15", "T16",
                "T20", "T21", "T23", "T24", "T25"]),
              ("trampas_contabilidad.md", "Contabilidad y cobros (Exact Online, Stripe, banco)",
               ["T08", "T17", "T18", "T19", "T27"]),
              ("trampas_comunicacion_y_permisos.md", "Correo, Slack, llamadas, Drive y permisos", ["T22", "T26", "T28"])]
    n = 0
    for fn, title, ids in groups:
        out = [f"# Trampas · {title} · 03 Tulpwerk", "",
               "> Clave de respuestas. No se sube a Talonic. Generado por `d03/control.py` desde `verdad/hechos.csv` y los "
               "índices de documentos (`correos.csv`, `slack_mensajes.csv`, `llamadas.csv`, `contratos_documentos.csv`).", "",
               "| Trampa | Qué es | Respuesta correcta | Lectura ingenua |", "|---|---|---|---|"]
        for tid in ids:
            hs = H[tid]
            amt = sum((Decimal(h["amount"]) for h in hs if h["amount"]), Z)
            t, what, ok, naive = TRAPS[tid]
            ok = ok.format(amount=e(amt), neg=e(-amt))
            out.append(f"| {tid} | {t} | {ok} | {naive} |")
        out.append("")
        for tid in ids:
            hs = H[tid]
            amt = sum((Decimal(h["amount"]) for h in hs if h["amount"]), Z)
            t, what, ok, naive = TRAPS[tid]
            ev = evidence(T, tid)
            out += [f"## {tid}. {t}", "", what, "",
                    f"- **Respuesta correcta:** {ok.format(amount=e(amt), neg=e(-amt))}",
                    f"- **Lectura ingenua:** {naive}",
                    f"- **Dónde se ve:** {hs[0]['evidence']}" + ("" if not ev else "; " + "; ".join(ev)),
                    f"- **En la verdad:** `hechos.csv` ({tid})" + (f", clientes {', '.join(sorted({h['customer'] for h in hs if h['customer']}))}"
                                                                   if any(h["customer"] for h in hs) else ""), ""]
            n += 1
        with open(os.path.join(CTRL, fn), "w", encoding="utf-8") as fh:
            fh.write("\n".join(out))
    return n


def run():
    T = load()
    return write_traps(T), write_questions(T)
