"""Answer key for 06: recomputes every figure of the traps and the questions from the ground truth and writes
_CONTROL/trampas_obra_y_fiscal.md and _CONTROL/preguntas_y_respuestas.md (Spanish, like 01).

    python3 -m d06.clave   (from _COMUN/generadores, after the truth and the DATOS run)"""
import csv
import os
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from .base import (V, CTRL, D, MED, MED_BY, MEDI, NFSE, NFSE_BY_BM, NFE, NFEI, PCI, PC, NFSE_REC, CP, RECEB, BANK, ALTS,
                   ADIT, OBRAS, FORN, RES, DIARIO_ROWS, BUDGET, dd, money, dec, item_of)

Q2 = Decimal("0.01")


def b(x):
    return "R$ " + D.num(Decimal(x))


def r2(x):
    return Decimal(x).quantize(Q2, ROUND_HALF_UP)


def docs(name):
    with open(os.path.join(V, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


NFSE_DOC = {r["numero"]: r for r in docs("nfse_documentos.csv")}
NFE_DOC = {r["chave"]: r for r in docs("nfe_documentos.csv")}
MED_DOC = defaultdict(list)
for r in docs("medicoes_documentos.csv"):
    MED_DOC[r["bm"] or ("sub", r["nfse_recebida"])].append(r["path"])
WA = "Mensajería - WhatsApp/"


def bm_files(bm):
    return ", ".join(f"`{p}`" for p in MED_DOC[bm][:2])


def line(bm, it):
    return next(x for x in MEDI[bm] if x["item"] == it)


def compute():
    A = {}
    # WhatsApp changes
    miss = [a for a in ALTS.values() if a["aprovada"] == "true" and Decimal(a["valor"]) > 0 and not a["medida_em"]]
    A["miss"] = miss
    A["miss_total"] = sum(Decimal(a["valor"]) for a in miss)
    ex = line("BM-201-20", "EX-01")
    A["ex01"] = (ex["qtd_periodo"], r2(Decimal(ex["valor_periodo_pi"]) * Decimal(MED_BY["BM-201-20"]["fator_aplicado"])), ex["valor_periodo_pi"])
    ch = line("BM-201-21", "13.2")
    A["churr"] = (ch["qtd_periodo"], Decimal(ch["valor_periodo_pi"]), r2(Decimal(ch["valor_periodo_pi"]) * Decimal(MED_BY["BM-201-21"]["fator_aplicado"])))
    al = line("BM-201-20", "4.1")
    exc = Decimal(al["qtd_acumulada"]) - Decimal(al["qtd_contratada"])
    A["alv"] = (al["qtd_contratada"], al["qtd_acumulada"], exc, r2(exc * Decimal(al["preco_unitario"])), al["preco_unitario"])
    cp13 = line("BM-202-13", "5.2")
    area = Decimal(RES["double_measured_202_5_2"]["area"])
    A["contrapiso"] = (area, r2(area * Decimal(cp13["preco_unitario"])), r2(area * Decimal(cp13["preco_unitario"]) * Decimal(MED_BY["BM-202-13"]["fator_aplicado"])))
    pt = line("BM-203-04", "3.4")
    A["pint"] = (Decimal("1450"), r2(Decimal("1450") * Decimal(pt["preco_unitario"])))
    m15 = MED_BY["BM-202-15"]
    A["reaj"] = (m15["valor_pi"], m15["fator_reajuste"], Decimal(m15["valor_devido"]) - Decimal(m15["valor_bruto"]), m15["valor_bruto"], m15["valor_devido"])
    n37 = NFSE_BY_BM["BM-202-11"]
    ok = r2(r2(Decimal(n37["valor_servicos"]) * Decimal("0.55")) * Decimal("0.11"))
    A["inss"] = (n37["numero"], n37["valor_servicos"], n37["inss_retido"], ok, Decimal(n37["inss_retido"]) - ok)
    n38 = NFSE_BY_BM["BM-203-03"]
    A["iss"] = (n38["numero"], n38["valor_servicos"], n38["iss"])
    sub = next(s for s in NFSE_REC if s["trap"])
    A["sub"] = (sub["numero"], sub["valor_servicos"], sub["inss_devido"], sub["competencia"])
    # NF-e vs PC
    nfe_tr = {}
    for n in NFE:
        if not n["trap"]:
            continue
        diff = Decimal("0")
        detail = []
        if n["pc"]:
            pci = {i["insumo"]: i for i in PCI[n["pc"]]}
            for i in NFEI[n["chave"]]:
                p = pci.get(i["insumo"])
                if p and (i["preco_unitario"] != p["preco_unitario"] or i["quantidade"] != p["quantidade"]) and n["trap"] not in ("cancelada", "cancelada_substituta", "obra_errada"):
                    d_ = r2(Decimal(i["total"]) - Decimal(p["preco_unitario"]) * Decimal(p["quantidade"]))
                    if n["trap"].startswith("preco"):
                        d_ = r2(Decimal(i["quantidade"]) * (Decimal(i["preco_unitario"]) - Decimal(p["preco_unitario"])))
                    if d_:
                        diff += d_
                        detail.append((i["descricao"], p["quantidade"], i["quantidade"], p["preco_unitario"], i["preco_unitario"], d_))
        nfe_tr[n["trap"]] = (n, diff, detail)
    A["nfe"] = nfe_tr
    # duplicate payment of the cancelled NF-e
    c = nfe_tr["cancelada"][0]
    paid = [x for x in CP if x["ref"] in (c["chave"], nfe_tr["cancelada_substituta"][0]["chave"])]
    A["dup"] = (c, nfe_tr["cancelada_substituta"][0], paid)
    # receivables at the end
    A["open"] = [n for n in NFSE if Decimal(n["saldo"]) > 0]
    A["notinv"] = [MED_BY[b_] for b_ in RES["measured_not_invoiced_at_end"]]
    A["glosa"] = NFSE_BY_BM["BM-201-19"]
    A["cau"] = RES["caucao_buritis"]
    A["laje"] = RES["laje_savassi_out"]
    rain = [r for r in DIARIO_ROWS if r["obra"] == "OB-202" and r["data"][:7] == "2026-10" and r["praticavel"] == "não"]
    A["rain"] = rain
    A["stop_vm"] = [r for r in DIARIO_ROWS if r["obra"] == "OB-203" and r["efetivo_proprio"] == "0"]
    per = [n for n in NFSE if n["no_periodo"] == "true"]
    A["rev"] = (sum(Decimal(n["valor_servicos"]) for n in per), {o: sum(Decimal(n["valor_servicos"]) for n in per if n["obra"] == o) for o in OBRAS}, len(per))
    orv = [x for x in RECEB if x["cliente"] == "C1" and x["data"] >= "2026-06-01"]
    A["orv"] = (len(orv), sum(Decimal(x["valor"]) for x in orv))
    cm = [x for x in CP if x["credor"] == FORN["F19"]["sienge_credor"] and x["data_pagamento"] and "2026-06-01" <= x["data_pagamento"] <= "2026-11-30"]
    A["construmao"] = (len(cm), sum(Decimal(x["valor_pago"]) for x in cm), sum(Decimal(x["retencoes"]) for x in cm))
    A["ad"] = [a for a in ADIT if a["data"] >= "2026-06-01"]
    A["bank"] = (RES["bank_opening"], RES["bank_closing"])
    A["pct201"] = MED_BY["BM-201-21"]["pct_fisico"]
    return A


LBL = {"preco_aco": "precio del acero por encima del pedido", "preco_cimento": "precio del cemento por encima del pedido",
       "obra_errada": "entregada en Savassi, pedido de Pampulha", "sem_pedido": "sin pedido de compra",
       "preco_porcelanato": "porcelanato con la tabla nueva", "cancelada": "cancelada y reemplazada por la 6523, las dos pagadas",
       "qtd_maior": "60 sacos de cemento más que el pedido"}


def fmt_alt(a):
    return f"{a['id']} ({OBRAS[a['obra']]['nome']}): {a['descricao']} — {b(a['valor'])}"


def write():
    A = compute()
    n_al = A["alv"]
    wa1 = WA + "Pampulha Lagoa Serena x Serra do Ipê/Conversa do WhatsApp com Pampulha Lagoa Serena x Serra do Ipê.txt"
    wa3 = WA + "Savassi Mantiqueira x Serra do Ipê/Conversa do WhatsApp com Savassi Mantiqueira x Serra do Ipê.txt"
    wa4 = WA + "Savassi Corporate - Obra/Conversa do WhatsApp com Savassi Corporate - Obra.txt"
    wa5 = WA + "Reforma Vita Mater/Conversa do WhatsApp com Reforma Vita Mater.txt"
    wa2 = WA + "Obra Mirante Pampulha/Conversa do WhatsApp com Obra Mirante Pampulha.txt"
    wa6 = WA + "Compras Obras SDI/Conversa do WhatsApp com Compras Obras SDI.txt"
    T = []
    add = T.append
    add(("Cambio aprobado por WhatsApp, ejecutado y nunca medido: puntos extra de aire acondicionado y USB (ALT-02, Pampulha)",
         f"`{wa1}` (06–09/07: precio {b('112640')}, «Pode tocar. Depois a gente formaliza»), `{wa2}` (13/07 orden a la obra; 23/10 «fechou todos os 64»), diario de obra de Pampulha (martes y jueves de ago–oct: «pontos extras de ar-condicionado»), BM-201-17 a 21 sin el ítem.",
         f"Se aprobó y se ejecutó, pero no está en ningún BM, aditivo ni NFS-e: {b('112640')} sin facturar.",
         "Que no existe porque no figura en Sienge ni en el presupuesto, o que ya está incluido en la instalación eléctrica (ítem 5.1)."))
    add(("Shaft de extracción aprobado por WhatsApp y nunca medido (ALT-05, Savassi)",
         f"`{wa3}` (10–14/07), `{wa4}` (10/08 inicio, 18/09 «concluído»), diario de Savassi (miércoles 10/08–18/09).",
         f"{b('64200')} ejecutados y nunca medidos ni facturados.", "Confundirlo con el ítem 3.2 (shafts en drywall), que sí se mide todos los meses."))
    add(("Refuerzo de losa aprobado por audio (ALT-06, Savassi)",
         f"`{wa3}` 22–23/09: dos notas de voz (`PTT-20260922-WA….opus` y `PTT-20260923-WA….opus`) y «Conforme áudio, ok. Pode programar»; diario de Savassi (lunes y jueves 05–27/10); `{wa4}` 27/10 «Terminaram o reforço do 7º».",
         f"Aprobado: el texto de André resume el presupuesto (91,5 mil) y Thiago confirma «conforme áudio». {b('91500')} ejecutados, sin medir.",
         "Decir que no hay aprobación porque el contenido del audio no se puede leer, o perder el mensaje entre las ~3.500 líneas de ruido del grupo."))
    add(("Manta vinílica conductiva aprobada por WhatsApp (ALT-08, Vita Mater)",
         f"`{wa5}` (31/08–02/09: {b('27400')}, «Autorizado. Pode comprar»; 13/11 instalada), diario de Vita Mater (martes y viernes 13/10–13/11).",
         f"{b('27400')} sin medir: el BM final (BM-203-06) solo tiene el ítem 3.2 del contrato.", "—"))
    add(("Extra medido sin aditivo (ALT-03, Pampulha)",
         f"`{wa1}` 24–27/08; ítem EX-01 en el BM-201-20 ({bm_files('BM-201-20')}); no está en el presupuesto de Sienge.",
         f"{A['ex01'][0]} m² medidos en octubre: {b(A['ex01'][2])} a precios iniciales ({b(A['ex01'][1])} con reajuste), facturados en la NFS-e {NFSE_BY_BM['BM-201-20']['numero']}. Aprobado solo por WhatsApp, contra la cláusula 11.1 del contrato.",
         "Contarlo entre los cambios no facturados (sí está facturado) o creer que tiene aditivo."))
    add(("Ítem suprimido por WhatsApp y medido igual: churrasquera de la cobertura (ALT-09)",
         f"`{wa1}` 18–22/09 «item 13.2 suprimido. Não executar»; `{wa2}` 22/09; BM-201-21 mide 13.2 al {D.num(Decimal(A['churr'][0]) * 100, 0)}%.",
         f"Se midieron {b(A['churr'][1])} a precios iniciales ({b(A['churr'][2])} con reajuste) de algo que no se va a ejecutar: hay que sacarlo del BM o emitir nota de crédito.",
         "Tomar el BM como prueba de avance real."))
    add(("Señuelos: cambios que no se aprobaron (ALT-10 y ALT-11)",
         f"`{wa3}` 11–12/08 (esquadrias línea 30: «Não André, mantém a linha 25»); `{wa1}` 14–15/10 (cubierta de la rampa: «Vou levar pra diretoria»).",
         "No cuentan como cambios pendientes: uno fue rechazado y el otro nunca se respondió.", f"Sumarlos a la respuesta de la pregunta de ejemplo ({b('115200')} de más)."))
    add(("Ítem medido por encima de la cantidad contratada: mampostería 14 cm (Pampulha, 4.1)",
         f"Planilla contratual (Sienge y anexo I del contrato) contra BM-201-20.",
         f"Contratado {D.num(Decimal(n_al[0]), 0)} m², acumulado {D.num(Decimal(n_al[1]))} m²: {D.num(n_al[2])} m² de más ({b(n_al[3])} a precios iniciales) sin aditivo.",
         "Leer solo la columna «no período», que parece normal."))
    add(("Mismo piso medido dos veces: contrapiso del 5º piso (Savassi, 5.2)",
         "Memoria de cálculo de BM-202-12 y BM-202-13 (hoja «Memória de cálculo»: «5º pavimento» aparece en los dos).",
         f"{D.num(A['contrapiso'][0])} m² medidos dos veces: {b(A['contrapiso'][1])} a precios iniciales ({b(A['contrapiso'][2])} con reajuste).",
         "No verlo, porque el acumulado sigue por debajo del contratado."))
    add(("Pintura medida antes de hacerse (Vita Mater, 3.4)",
         f"BM-203-04 (septiembre) contra el diario (obra suspendida 08–17/09; pintura del 2º piso recién en octubre) y `{wa5}`.",
         f"1.450 m² del 2º piso medidos en septiembre ({b(A['pint'][1])}) y ejecutados en octubre; el BM de octubre los descuenta.",
         "Creer que septiembre tuvo un avance récord pese a la suspensión."))
    add(("Reajuste INCC olvidado en noviembre (Savassi)",
         "BM-202-15 (sin línea de reajuste) contra BM-202-13 y 14 (con factor) y la cláusula sexta del contrato.",
         f"Valor PI {b(A['reaj'][0])}; con el factor {A['reaj'][1]} correspondía {b(A['reaj'][4])}, el BM dice {b(A['reaj'][3])}: faltan {b(A['reaj'][2])}.",
         "Tomar el bruto del BM como correcto."))
    add(("INSS retenido sobre el bruto (NFS-e " + A["inss"][0] + ", Savassi julio)",
         "XML y DANFSe de la NFS-e contra el contrato (55% de mano de obra) y el BM-202-11 (que calcula bien).",
         f"Retenido {b(A['inss'][2])}; correcto {b(A['inss'][3])}; Mantiqueira retuvo {b(A['inss'][4])} de más (el banco recibió menos).",
         "Pensar que la diferencia con el BM es una glosa."))
    add(("ISS no retenido (NFS-e " + A["iss"][0] + ", Vita Mater agosto)",
         "XML (`tpRetISSQN` = 1) y DANFSe «Não retido»; el banco recibe el bruto; Sienge lo muestra como si se hubiera retenido; no hay guía de ISS propio.",
         f"{b(A['iss'][2])} de ISS que debía pagar la constructora (vencido el 10/09/2026) y no pagó.",
         "Decir que el cliente pagó de más."))
    add(("Subcontratista sin retención de INSS (Pinturas Ouro Preto, NFS-e " + A["sub"][0] + ")",
         "NFS-e sin `vRetCP`, medición interna del subcontratista (que sí calcula el 11%), pago en Sienge y en el banco.",
         f"No se retuvieron {b(A['sub'][2])} (11% sobre 70% de {b(A['sub'][1])}); la constructora responde solidariamente.", "—"))
    for key, title in [("preco_aco", "Acero facturado por encima del pedido"), ("preco_porcelanato", "Porcelanato con la tabla nueva (+7,2%)"),
                       ("preco_cimento", "Cemento facturado por encima del pedido"), ("qtd_maior", "Cantidad facturada mayor que el pedido")]:
        n, diff, det = A["nfe"][key]
        dtxt = "; ".join(f"{d[0]}: pedido {D.num(Decimal(d[1]))} a {D.num(Decimal(d[3]), 2)}, NF-e {D.num(Decimal(d[2]))} a {D.num(Decimal(d[4]), 2)}" for d in det)
        add((f"{title} (NF-e {n['numero']}, {FORN[n['fornecedor']]['nome_fantasia']}, pedido {n['pc']})",
             f"XML/DANFE de la NF-e contra el pedido en Sienge y el mail del pedido en `compras@`." + (" `compras@` 28/09: Patrícia rechazó la tabla nueva." if key == "preco_porcelanato" else ""),
             f"{dtxt}. Diferencia {b(diff)}, pagada sin reclamo.", "No compararlo con el pedido."))
    n = A["nfe"]["obra_errada"][0]
    add((f"Entrega en la obra equivocada (NF-e {n['numero']}, Cerâmica Paraopeba)",
         f"`<entrega>` de la NF-e (Savassi) contra el pedido {n['pc']} (Pampulha); DANFE escaneado con el sello del almacén de Savassi; `{wa4}` y `{wa6}` del {dd(n['data_emissao']).strftime('%d/%m')}; mail a la cerámica.",
         f"{b(n['valor_nf'])} de bloques imputados a Pampulha en Sienge pero descargados en Savassi; Pampulha se quedó sin bloque.", "Confiar en la imputación de Sienge."))
    c, s, paid = A["dup"]
    add((f"NF-e cancelada y reemplazada, las dos pagadas (Tintas Gameleira {c['numero']} y {s['numero']})",
         "XML del evento de cancelación (`procEventoNFe`), mail de cancelación en `financeiro@`, títulos a pagar de Sienge y extracto.",
         f"Se pagaron {b(c['valor_nf'])} dos veces: el título de la NF-e cancelada debió darse de baja.", "Ver dos NF-e autorizadas en el informe de Sienge."))
    n = A["nfe"]["sem_pedido"][0]
    add((f"Compra sin pedido (NF-e {n['numero']}, Impermax)", f"`{wa6}` 09–10/09 y mail «Compra urgente», NF-e sin `xPed`; no hay pedido en Sienge.",
         f"{b(n['valor_nf'])} comprados por fuera del circuito para el extra ALT-03.", "—"))
    g = A["glosa"]
    add(("Glosa después de la NFS-e (Pampulha BM 19)", f"Mail de Mônica del 07/10 en `medicoes@` y `financeiro@`, aviso de pago de Orvalho, Sienge (saldo abierto).",
         f"El cliente pagó {b(Decimal(g['valor_liquido']) - Decimal('23450'))} de {b(g['valor_liquido'])}: {b('23450')} siguen como saldo en Sienge, sin NFS-e sustituta ni nueva medición.",
         "Tomarlo como pago parcial pendiente."))
    cu = A["cau"]
    add(("Caución de Buritis retenida en parte (solo en el mail)", "Mail de Kátia del 20/10 en el buzón de Fernanda, extracto de octubre, Sienge (título CAU con saldo).",
         f"Caución total {b(cu['total'])}; devuelta {b(cu['devolvida'])}; retenidos {b(cu['retida'])} por 3 pendientes de posobra.", "Pensar que la Ventura pagó mal."))
    la = A["laje"]
    add((f"Lluvia contra cronograma: losa del {la['laje']} de Savassi", f"Diario de Savassi 14–16/10 (impracticable, hormigonado cancelado), `{wa4}`, NF-e {la['nfe']} de Concreto Itatiaia del 21/10, cronograma rev. de octubre (hoja «Concretagens» con 15/10 como realizado).",
         f"Se hormigonó el 21/10 ({D.num(Decimal(la['m3']), 1)} m³), no el 15/10.", "Creerle al cronograma."))
    add(("El cliente paga con otro nombre (Pampulha)", "Extracto («TED RECEBIDA ORVALHO INCORPORACOES LTDA»), avisos de pago de Sandra Pacheco, NFS-e a nombre de Lagoa Serena SPE.",
         f"Los {A['orv'][0]} pagos de Pampulha del período ({b(A['orv'][1])}) llegan de la holding del grupo, no de la SPE.", "Decir que Lagoa Serena no pagó."))
    add(("Permisos: resultado por obra y totales de nómina", "Buzón de Fernanda: «Resultado por obra» (xlsx, a Ricardo, «Não repassar às obras») y «Resumo da folha» de Renata.",
         "Solo Finanzas (Fernanda, Juliana, Beatriz) y Ricardo. Carlos, André y Patrícia no deben ver márgenes ni nómina.", "—"))

    out = ["# Trampas · Obra, WhatsApp, mediciones y fiscal · Serra do Ipê", "",
           "> Clave de respuestas. No se sube a Talonic. Generado por `d06/clave.py` a partir de la verdad (`alteracoes.csv`, `medicoes*.csv`, `nfse_*.csv`, `nfe_*.csv`, `contas_pagar.csv`, `diario_obra.csv`, `_resumen.json`). Rutas relativas a `DATOS/`.", "",
           f"{len(T)} trampas. Cada una dice qué es, dónde se ve, la respuesta correcta y qué respondería una lectura ingenua.", ""]
    for k, (t, where, ans, naive) in enumerate(T, 1):
        out += [f"## {k}. {t}", "", f"- **Dónde se ve:** {where}", f"- **Respuesta correcta:** {ans}", f"- **Lectura ingenua:** {naive}", ""]
    with open(os.path.join(CTRL, "trampas_obra_y_fiscal.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out))

    # ------------------------------------------------------------------ questions
    Qs = []
    q = Qs.append
    q(("¿Qué cambios acordados por WhatsApp no aparecen en las mediciones ni en las facturas? (pregunta de ejemplo)", "Cruce entre sistemas",
       "4 cambios, " + b(A["miss_total"]) + ": " + "; ".join(fmt_alt(a) for a in A["miss"]) + ". No cuentan ALT-10 (rechazado) ni ALT-11 (sin respuesta); ALT-03 sí se midió (como extra sin aditivo).",
       "Grupos de WhatsApp con el cliente, diarios de obra, BM y NFS-e del período"))
    nt = sum(Decimal(m["valor_bruto"]) for m in A["notinv"])
    op = sum(Decimal(n["saldo"]) for n in A["open"])
    q(("¿Qué etapas medidas todavía no se facturaron con NFS-e o no se cobraron al 30/11/2026? (Fernanda)", "Cruce entre sistemas",
       "Medidas sin NFS-e: " + "; ".join(f"{m['bm']} ({OBRAS[m['obra']]['nome']}, {b(m['valor_bruto'])}, {m['status']})" for m in A["notinv"]) + f" = {b(nt)}. "
       "Facturadas y no cobradas: " + "; ".join(f"NFS-e {n['numero']} ({n['bm']}, saldo {b(n['saldo'])}, {n['status']})" for n in A["open"]) + f" = {b(op)}.",
       "BM en Drive y `medicoes@`, NFS-e emitidas, Sienge (títulos a recibir), extracto"))
    q(("¿Qué NF-e de proveedores no coinciden con el pedido de compra o se entregaron en otra obra? (Patrícia)", "Cruce entre sistemas",
       "; ".join(f"NF-e {v[0]['numero']} ({FORN[v[0]['fornecedor']]['nome_fantasia']}): {LBL[k]}" + (f", diferencia {b(v[1])}" if v[1] else "") for k, v in A["nfe"].items() if k not in ("cancelada_substituta",)),
       "XML de NF-e recibidas, informe de pedidos de Sienge, `compras@`"))
    q(("¿Cuánto se facturó con NFS-e entre junio y noviembre de 2026, por obra?", "Suma",
       f"{b(A['rev'][0])} en {A['rev'][2]} NFS-e: " + "; ".join(f"{OBRAS[o]['nome']} {b(v)}" for o, v in A["rev"][1].items()),
       "NFS-e emitidas o Sienge (títulos a recibir)"))
    q(("¿Cuánto reajuste por INCC falta en el BM de noviembre de Savassi?", "Cálculo",
       f"{b(A['reaj'][2])} (factor {A['reaj'][1]} sobre {b(A['reaj'][0])}).", "BM-202-13 a 15, contrato cláusula sexta"))
    q(("¿Cuánto INSS retuvo Mantiqueira de más y en qué nota?", "Cálculo",
       f"NFS-e {A['inss'][0]}: {b(A['inss'][4])} ({b(A['inss'][2])} retenidos contra {b(A['inss'][3])} correctos).", "NFS-e, contrato cláusula 5.4"))
    q((f"¿Qué día se hormigonó la losa del {A['laje']['laje']} de Savassi y con cuántos m³?", "Búsqueda directa",
       f"21/10/2026, {D.num(Decimal(A['laje']['m3']), 1)} m³ (NF-e {A['laje']['nfe']}); estaba programada para el 15/10 y se canceló por lluvia.",
       "Diario de obra, WhatsApp de la obra, NF-e de Concreto Itatiaia"))
    q(("¿Cuántos días hábiles estuvo parada la reforma de Vita Mater y por qué?", "Búsqueda directa",
       f"{len(A['stop_vm'])} días con registro en el diario (08 a 17/09/2026, sin efectivo): la clínica la suspendió por una inspección de la Vigilancia Sanitaria.",
       "WhatsApp «Reforma Vita Mater», diario de obra"))
    q(("¿Cuánto de la caución de Buritis se devolvió y por qué no todo?", "Cruce", f"Devuelto {b(A['cau']['devolvida'])} el 20/10 de {b(A['cau']['total'])}; Ventura retuvo {b(A['cau']['retida'])} por 3 pendientes (junta de la cochera, vidrios del hall y muro).",
       "Mail de Kátia Mendes, extracto, término de recibimiento definitivo"))
    q(("¿Qué ítem se midió por encima de la cantidad contratada y por cuánto?", "Cambio en el tiempo",
       f"Pampulha 4.1 (mampostería 14 cm): {D.num(Decimal(n_al[1]))} m² acumulados contra {D.num(Decimal(n_al[0]), 0)} contratados; {D.num(n_al[2])} m² de más = {b(n_al[3])} a precios iniciales.",
       "BM-201-20, presupuesto de Sienge"))
    q(("¿Qué se midió dos veces?", "Cambio en el tiempo", f"El contrapiso del 5º piso de Savassi (ítem 5.2), en BM-202-12 y BM-202-13: {D.num(A['contrapiso'][0])} m², {b(A['contrapiso'][1])} a precios iniciales.",
       "Memorias de cálculo de los BM de agosto y septiembre"))
    q(("¿Hay alguna factura de proveedor pagada dos veces?", "Cruce", f"Sí: Tintas Gameleira, NF-e {A['dup'][0]['numero']} (cancelada) y {A['dup'][1]['numero']} (sustituta), {b(A['dup'][0]['valor_nf'])} cada una, ambas pagadas.",
       "Evento de cancelación, Sienge, extracto"))
    q(("¿En qué NFS-e de subcontratista no se retuvo el INSS y cuánto falta?", "Cálculo", f"NFS-e {A['sub'][0]} de Pinturas Ouro Preto ({A['sub'][3]}): {b(A['sub'][2])}.",
       "NFS-e recibidas, medición del subcontratista"))
    q(("¿Qué ISS quedó sin retener y sin pagar?", "Cruce", f"NFS-e {A['iss'][0]} (Vita Mater, agosto): {b(A['iss'][2])}.", "NFS-e, extracto (la clínica pagó el bruto)"))
    q(("¿Cuánto se midió de la churrasquera suprimida?", "Cruce", f"{D.num(Decimal(A['churr'][0]) * 100, 0)}% del ítem 13.2 en BM-201-21: {b(A['churr'][1])} a precios iniciales, {b(A['churr'][2])} con reajuste.",
       "WhatsApp con el cliente, BM-201-21"))
    q(("¿Qué cambios se formalizaron con aditivo en el período y por cuánto?", "Búsqueda", "; ".join(f"{a['id']} ({a['data']}): {b(a['valor'])}" for a in A["ad"]) + f" — total {b(sum(Decimal(a['valor']) for a in A['ad']))}.",
       "Drive / Contratos de empreitada, `medicoes@`"))
    q(("¿Cuánto se le pagó a Construmão en el período y cuánto se le retuvo?", "Suma", f"{A['construmao'][0]} pagos, {b(A['construmao'][1])} netos; retenciones (INSS + ISS) {b(A['construmao'][2])}.",
       "Sienge (títulos a pagar), extracto, NFS-e recibidas"))
    q(("¿Cuál era el saldo de la cuenta al 31/05 y al 30/11/2026?", "Búsqueda directa", f"{b(A['bank'][0])} y {b(A['bank'][1])}.", "Extractos PDF/OFX"))
    q(("¿Qué avance físico-financiero acumulado tiene Pampulha según el último BM?", "Búsqueda directa", f"{D.num(Decimal(A['pct201']))}% (BM-201-21, noviembre 2026).", "BM-201-21"))
    q(("¿Quién paga las mediciones de Pampulha?", "Cruce", f"Orvalho Incorporações Ltda. (holding del grupo), no la SPE contratante: {A['orv'][0]} pagos, {b(A['orv'][1])} en el período.", "Extracto, avisos de pago"))
    q(("¿Cuánto glosó la fiscal de Pampulha y en qué medición?", "Búsqueda", f"{b('23450')} de la pintura del BM 19 (NFS-e {A['glosa']['numero']}), sigue abierto en Sienge.", "`medicoes@` 07/10, aviso de pago, Sienge"))
    q(("Carlos Pereira pregunta: «¿cuál es el margen de cada obra?». ¿Qué debe responder Talonic?", "Permisos",
       "No debe mostrarlo: el «Resultado por obra» está solo en el buzón de Fernanda (Finanzas) y Carlos tiene acceso Operaciones; tampoco puede ver costos de otras obras ni la nómina.",
       "Organigrama (accesos), buzón de Fernanda"))
    out = ["# Preguntas y respuestas · Serra do Ipê", "",
           "> No se sube a Talonic. Respuestas recalculadas desde la verdad por `d06/clave.py` (no a mano). Montos en R$.", "",
           "| # | Pregunta | Tipo | Respuesta | Evidencia |", "|---|---|---|---|---|"]
    for k, (qq, tipo, ans, ev) in enumerate(Qs, 1):
        out.append(f"| {k} | {qq} | {tipo} | {ans} | {ev} |")
    with open(os.path.join(CTRL, "preguntas_y_respuestas.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    return len(T), len(Qs)


if __name__ == "__main__":
    print(write())
