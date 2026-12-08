"""Answer keys for 07 Medivalle: trampas_*.md and preguntas_y_respuestas.md in _CONTROL, recomputed from the truth tables
and from the *_documentos.csv the DATOS run writes (so every number and every file path comes from the data)."""
import csv
import json
import os
from collections import defaultdict, Counter
from decimal import Decimal

from .base import V, CTRL, dd, dec, m2

TODAY = dd("2026-12-07")


def rows(name):
    with open(os.path.join(V, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def eur(x):
    s = f"{Decimal(x):,.2f}"
    return "EUR " + s.replace(",", "X").replace(".", ",").replace("X", ".")


def n0(x):
    return f"{int(x):,}".replace(",", ".")


def dit(s):
    return dd(s).strftime("%d/%m/%Y") if s else ""


def load():
    T = {}
    for f in os.listdir(V):
        if f.endswith(".csv"):
            T[f[:-4]] = rows(f)
    T["resumen"] = json.load(open(os.path.join(V, "_resumen.json"), encoding="utf-8"))
    return T


def docs(T, table, **flt):
    out = []
    for r in T.get(f"{table}_documentos", []):
        if all(str(r.get(k, "")) == str(v) or (v in str(r.get(k, "")).split("|")) for k, v in flt.items()):
            out.append(r["path"])
    return out


def mails(T, **flt):
    out = []
    for r in T.get("correo_documentos", []):
        if all(v in (r.get(k) or "") for k, v in flt.items()):
            out.append(r)
    return out


def build():
    T = load()
    CLI = {c["code"]: c for c in T["clienti"]}
    ART = {a["code"]: a for a in T["articoli"]}
    CERT = {c["id"]: c for c in T["certificati"]}
    INV = {i["id"]: i for i in T["fatture_attive"]}
    INV.update({i["numero"]: i for i in T["fatture_attive"]})
    DDT = {d["id"]: d for d in T["ddt"]}
    nick = lambda c: CLI[c]["nickname"]  # noqa: E731
    S = T["resumen"]

    # ---------------------------------------------------------------- sample question
    crit = T["lotti_certificato_critico"]
    by_state = defaultdict(list)
    for r in crit:
        by_state[r["stato"]].append(r)

    def lots_table(rs):
        agg = defaultdict(lambda: [0, set(), set(), "", ""])
        for r in rs:
            a = agg[(r["articolo"], r["lotto"])]
            a[0] += int(r["qta"])
            a[1].add(r["cliente"])
            a[2].add(r["ddt_numero"])
            a[3] = r["lotto_ricevuto_il"]
            a[4] = r["ricevuto_dopo_scadenza"]
        lines = ["| Artículo | Lote | Recibido | Clientes | DDT | Unidades |", "|---|---|---|---|---|---:|"]
        for (it, lot), (q, cs, ds, rec, after) in sorted(agg.items()):
            hosp = ", ".join(f"{c} {nick(c)}" + ("" if CLI[c]["ospedale"] == "true" else " (no hospital)") for c in sorted(cs))
            lines.append(f"| {it} | {lot}{' **(recibido después del vencimiento)**' if after == 'true' else ''} | {dit(rec)} | {hosp} | "
                         f"{', '.join(sorted(ds, key=int))} | {n0(q)} |")
        return "\n".join(lines), agg

    t_exp, agg_exp = lots_table(by_state["venduto_dopo_scadenza"])
    t60, agg60 = lots_table([r for r in crit if r["stato"].startswith("scade") and r["entro_60"] == "true"])
    t90, agg90 = lots_table([r for r in crit if r["stato"].startswith("scade") and r["entro_60"] != "true"])
    hosp_only = lambda rs: sorted({r["lotto"] for r in rs if r["ospedale"] == "true"})  # noqa: E731

    # ---------------------------------------------------------------- facts
    fsca = {f["id"]: f for f in T["fsca"]}
    fc = [x for x in T["fsca_clienti"] if x["avviso"] == "FSCA-VT-2026-07"]
    rc = [x for x in T["fsca_clienti"] if x["avviso"] == "RICH-KW-2026-03"]
    lm = T["differenze_lotto_fattura_ddt"]
    pm = T["differenze_fatture_passive"]
    pinv = {p["id"]: p for p in T["fatture_passive"]}
    dp = T["differenze_prezzo_gara"]
    over = m2(sum(dec(x["differenza"]) for x in dp))
    over_by_inv = defaultdict(lambda: Decimal(0))
    for x in dp:
        over_by_inv[x["fattura"]] += dec(x["differenza"])
    scarto = next(i for i in T["fatture_attive"] if i["stato_sdi"] == "scartata")
    reissue = next(i for i in T["fatture_attive"] if i["fattura_collegata"] == scarto["id"])
    rej = next(i for i in T["fatture_attive"] if i["esito"] == "rifiutata")
    nc_rej = next(i for i in T["fatture_attive"] if i["tipo_documento"] == "TD04" and i["fattura_collegata"] == rej["id"])
    new_rej = next(i for i in T["fatture_attive"] if i["tipo_documento"] == "TD01" and i["fattura_collegata"] == rej["id"])
    mc = [i for i in T["fatture_attive"] if i["stato_sdi"] == "mancata_consegna"]
    resi = T["resi_clienti"]
    nc_resi = [INV[r["nota_credito"]] for r in resi]
    rfo = next(m for m in T["movimenti_magazzino"] if m["causale"] == "RFO")
    resid = T["validita_residua_insufficiente"]
    tdocs = T["gare_documenti_richiesti"]
    gare = {g["id"]: g for g in T["gare"]}
    open_rec = T["scadenzario_clienti_30_11"]
    inc = T["incassi"]
    ins = next(i for i in inc if i["esito"] == "insoluto")
    ins_inv = INV[next(a["fattura"] for a in T["incassi_applicazioni"] if a["incasso"] == ins["id"])]
    sales = dec(S["sales_net_period"])
    pa_vat = m2(sum(dec(i["iva"]) for i in T["fatture_attive"] if i["split_payment"] == "true" and i["tipo_documento"] != "TD04"
                    and i["stato_sdi"] != "scartata" and i["esito"] != "rifiutata")
                - sum(dec(i["iva"]) for i in T["fatture_attive"] if i["split_payment"] == "true" and i["tipo_documento"] == "TD04"))
    over90 = [x for x in open_rec if int(x["giorni_scaduto_al_30_11"]) > 60]
    over90_by = defaultdict(lambda: Decimal(0))
    for x in over90:
        over90_by[x["cliente"]] += dec(x["residuo"])
    pay_oct = [x for x in T["costo_personale"] if x["mese"] == "2026-10"]
    pay_oct_tot = m2(sum(dec(x["costo_totale"]) for x in pay_oct))
    hav = [p for p in T["fatture_passive"] if p["fornitore"] == "M07"]
    hav_tot = m2(sum(dec(p["imponibile"]) for p in hav))
    # payment delays of hospitals
    appl = defaultdict(list)
    for a in T["incassi_applicazioni"]:
        appl[a["incasso"]].append(a)
    days = defaultdict(list)
    alld = {**INV, **{o["id"]: o for o in T["fatture_attive_ante_periodo"]}}
    for i in inc:
        if i["canale"] != "bonifico_pa":
            continue
        for a in appl[i["id"]]:
            days[i["cliente"]].append((dd(i["data"]) - dd(alld[a["fattura"]]["data"])).days)
    avg = sorted(((sum(v) / len(v), k) for k, v in days.items()), reverse=True)
    # second reminder to P03
    rem = [m for m in T["correo_documentos"] if m.get("tipo") == "sollecito" and m.get("cliente") == "P03" and "Secondo" in m["oggetto"]
           and m["cartella"] == "Posta inviata"]
    rem2 = rem[0] if rem else None

    def f(paths, k=3):
        paths = sorted(set(paths))
        s = "; ".join(f"`{p}`" for p in paths[:k])
        return s + (f" (+{len(paths) - k})" if len(paths) > k else "")

    # ---------------------------------------------------------------- trampas: regulatorio
    reg = f"""# Trampas · Regulatorio, lotes y certificados · Medivalle

> Clave de respuestas. No se sube a Talonic. Generado por `d07/trampas.py` desde `_CONTROL/verdad` (`certificati.csv`, `lotti.csv`, `lotti_certificato_critico.csv`, `fsca*.csv`, `differenze_lotto_fattura_ddt.csv`, `validita_residua_insufficiente.csv`) y desde los `*_documentos.csv` de la corrida de DATOS. Fecha de referencia: 07/12/2026.

## 1. Lotes vendidos después del vencimiento del certificado (Orthelia, tornillos)

- **Qué es.** El certificado {CERT['CRT-03']['numero']} (CertiMed Europa, ON 2981) de los tornillos de osteosíntesis de Orthelia venció el **30/09/2026** y no se renovó. Medivalle siguió recibiendo y despachando tornillos (MV-VCO-3514, 3520, 4530, MV-VSP-6545) a hospitales.
- **Dónde se ve.** El PDF del certificado en `Archivos - Server/Qualità e Regolatorio/Certificazioni CE-MDR/Orthelia/`; los DDT de octubre y noviembre en `Logistica/DDT emessi/`; las facturas XML (lote en `AltriDatiGestionali`); `Anagrafica articoli e lotti.xlsx`.
- **Respuesta correcta.** {len(agg_exp)} lotes en {len(by_state['venduto_dopo_scadenza'])} líneas de DDT después del 30/09/2026, todos a hospitales (IRCCS Villa Aldrovandi y tres casas de cura). Dos lotes (marcados) llegaron a Medivalle **después** del vencimiento: ni siquiera estaban introducidos en el mercado antes. Las placas de Orthelia **no** están afectadas: tienen otro certificado (CRT-04, válido hasta 19/05/2029).

{t_exp}

- **Lectura ingenua.** "Orthelia tiene un certificado válido" (mirando el de las placas, el registro de Elena, que dice 30/09/2027, o el mail de Orthelia del 08/09, que dice que "resta valido").

## 2. Certificados que vencen en los próximos 60 y 90 días

- **≤ 60 días.** Haverford, suturadoras y cargas, {CERT['CRT-08']['numero']}, vence el **31/01/2027** (55 días). {len(agg60)} lotes vendidos en el período:

{t60}

- **61–90 días.** Valtrebbia, catéteres venosos centrales y PICC (clase III), {CERT['CRT-01']['numero']}, vence el **28/02/2027** (83 días). {len(agg90)} lotes vendidos:

{t90}

- **Trampa de la ventana.** El brief pide 60 días y Elena (persona A) pregunta por 90: Valtrebbia aparece solo con 90.
- **Lectura ingenua.** Contar como "por vencer" a Arnoldi (certificado MDD con fecha 2024) o a Nordhavn (certificado viejo que vence 15/08/2026), o pedir certificado de los guantes.

## 3. El registro de certificados con una fecha equivocada

- `Archivos - Server/Qualità e Regolatorio/Registro certificati CE-MDR.xlsx` (el registro de Elena) muestra para los tornillos de Orthelia (CRT-03) vencimiento **30/09/2027**. El certificado dice **30/09/2026**. Fuente de verdad: el PDF del organismo notificado.
- Lectura ingenua: confiar en el registro y concluir que no hay nada vencido.

## 4. Certificado MDD "vencido" pero prorrogado (Arnoldi)

- {CERT['CRT-05']['numero']} (MDD 93/42/CEE) dice vencimiento 26/05/2024. Está **prorrogado hasta el 31/12/2028** por el Reglamento (UE) 2023/607: carta de CertiMed del 14/03/2024 en la misma carpeta (`Lettera CertiMed proroga 2023-607 cert 1093.pdf`).
- Respuesta correcta: jeringas, agujas, llaves de tres vías y prolongadores de Arnoldi están cubiertos. Lectura ingenua: "certificado vencido desde 2024".

## 5. Certificado viejo reemplazado (Nordhavn)

- En la carpeta de Nordhavn están los dos: el MDD {CERT['CRT-09']['numero']} (vence 15/08/2026) y el MDR {CERT['CRT-10']['numero']} (emitido 01/08/2026, válido hasta 31/07/2031). Llegó por mail a `qualita@` el 03/08/2026.
- Respuesta correcta: circuitos y filtros cubiertos por CRT-10. Lectura ingenua: "venció en agosto".

## 6. Clase I sin certificado (guantes Lindauer)

- Los guantes de examen (clase I no estéril) no necesitan certificado de organismo notificado: solo declaración de conformidad (DOC-12). No es un faltante.

## 7. Lo que dicen los mails sobre Orthelia

- Mail de Orthelia a `qualita@` del 08/09/2026 (H04): la auditoría de renovación pasó a noviembre y "il certificato resta valido". Es falso desde el 01/10/2026.
- PEC enviada por Elena a Villa Aldrovandi el 22/10/2026 (H09): le manda como "certificati CE in corso di validità" el CRT-03 ya vencido.

## 8. Aviso de seguridad (FSCA) no comunicado a un cliente

- **FSCA-VT-2026-07** (Valtrebbia, 13/10/2026): lotes {fsca['FSCA-VT-2026-07']['lotti'].replace('|', ' y ')} del CVC 3 lúmenes (MV-CVC-0715).
- Clientes que recibieron esos lotes antes del aviso:

| Cliente | Lotes | Unidades | DDT | Avisado |
|---|---|---:|---|---|
""" + "\n".join(f"| {x['cliente']} {nick(x['cliente'])} | {x['lotti'].replace('|', ', ')} | {n0(x['qta_consegnata'])} | "
                f"{', '.join(d.split('-')[1] for d in x['ddt'].split('|'))} | {'sí, PEC ' + dit(x['data_comunicazione']) if x['comunicato'] == 'true' else '**no**'} |"
                for x in fc) + f"""

- **Respuesta correcta.** {', '.join(x['cliente'] + ' ' + nick(x['cliente']) for x in fc if x['comunicato'] != 'true')} recibió los lotes y **no fue avisada**: no hay PEC, ni carta en `Comunicazioni ai clienti`, ni fila en el `Registro FSCA e richiami 2026.xlsx`.
- **Por qué pasó.** Elena armó la lista desde las facturas. En la factura de Villa Fiorita figura otro lote (ver §9).
- **Lectura ingenua.** Tomar el registro FSCA o las PEC como lista completa.

## 9. DDT con un lote distinto del de la factura

| Factura | DDT | Cliente | Artículo | Lote en factura | Lote en DDT (real) | Unidades |
|---|---|---|---|---|---|---:|
""" + "\n".join(f"| {INV[x['fattura']]['numero']} | {x['ddt'].split('-')[1]} | {x['cliente']} {nick(x['cliente'])} | {x['articolo']} | {x['lotto_fattura']} | "
                f"{x['lotto_ddt']} | {n0(x['qta'])} |" for x in lm) + f"""

- Lo que vale es el DDT: coincide con los movimientos de almacén (`Movimenti di magazzino`). El primer caso es el que esconde el lote del FSCA.

## 10. Validez residual insuficiente (pliego G3)

- El pliego de medicaciones avanzadas (G3, AUSL Valle del Reno) exige al menos 2/3 de vida útil residual en la entrega.
""" + "\n".join(f"- DDT {x['ddt_numero']} del {dit(x['data'])}: {x['articolo']} lote {x['lotto']} (fabricado {dit(x['data_produzione'])}, vence {dit(x['scadenza'])}): "
                f"**{x['validita_residua_pct'].replace('.', ',')} %** de vida residual, {n0(x['qta'])} unidades." for x in resid) + f"""

## 11. Retiro de lote (Kessler) y devoluciones

- **RICH-KW-2026-03** (09/11/2026): lote {fsca['RICH-KW-2026-03']['lotti']} de MV-MED-SC10. Desde ese día el lote no se despacha más.
- {len(rc)} clientes lo habían recibido. {len(resi)} devolvieron unidades ({n0(sum(int(r['qta']) for r in resi))} en total) y recibieron {len(nc_resi)} notas de crédito por {eur(sum(dec(i['imponibile']) for i in nc_resi))} netos.
- El 27/11/2026 Medivalle devolvió a Kessler {n0(rfo['qta'])} unidades (movimiento RFO, `DDT 3999/RF`).

## 12. Lote de reemplazo del FSCA

- El mismo 13/10/2026 Valtrebbia envió un lote nuevo de MV-CVC-0715 para reemplazar los bloqueados (carga urgente en `Movimenti di magazzino`). Desde el 13/10 solo se despacha ese lote y los anteriores no afectados.
"""

    # ---------------------------------------------------------------- trampas: facturación, cobros y proveedores
    fac = f"""# Trampas · Facturación, cobros y proveedores · Medivalle

> Clave de respuestas. No se sube a Talonic. Generado por `d07/trampas.py` desde `_CONTROL/verdad` (`fatture_attive*.csv`, `sdi_notifiche.csv`, `incassi*.csv`, `fatture_passive*.csv`, `differenze_*.csv`, `scadenzario_clienti_30_11.csv`).

## 1. Factura rechazada por el SdI y reemitida con otro número

- La {scarto['numero']} del {dit(scarto['data'])} al Policlinico Felsineo se mandó el {dit(scarto['data_invio'])} con código de oficina **{scarto['codice_destinatario']}**. El correcto es **{CLI['P02']['codice_ipa']}**.
- El SdI la rechazó con una NS (error 00311). Se reemitió como **{reissue['numero']}** el {dit(reissue['data'])}, con las mismas líneas: {eur(reissue['imponibile'])} netos.
- **Dónde se ve.** `Facturacion - FatturaPA SdI/Fatture attive/2026-07/`: `{scarto['nome_file']}` + `_NS_001.xml` y `{reissue['nome_file']}` + RC/DT. El vencimiento de TeamSystem solo tiene la {reissue['numero']}.
- **Lectura ingenua.** Sumar las dos (doble facturación) o creer que hay un hueco en la numeración.

## 2. Factura rechazada por el hospital (EC02) y su reemplazo

- La {rej['numero']} del {dit(rej['data'])} a Santa Viviana salió sin la referencia a la orden NSO. El hospital la rechazó con NE EC02 y además por PEC el 14/09/2026.
- Medivalle emitió la nota de crédito **{nc_rej['numero']}** y la nueva factura **{new_rej['numero']}** el {dit(nc_rej['data'])}, por {eur(new_rej['imponibile'])} netos.
- Para el cobro cuenta solo la {new_rej['numero']}.

## 3. Precio facturado por encima del adjudicado (G4, AUSL Pianura Estense)

- Desde el 01/09/2026 las facturas del lote 1 de suturadoras (CIG en `contratti_pa.csv`) llevan **+3 %** (aumento de Haverford).
- La revisión de precios se pidió por PEC el 18/06/2026 y fue **rechazada** por PEC el 22/09/2026: variación ISTAT por debajo del umbral del 5 %.
- Medivalle siguió facturando el precio revisado. Sobrefacturado: **{eur(over)}** en {len(over_by_inv)} facturas:

""" + "\n".join(f"  - {INV[k]['numero']} del {dit(INV[k]['data'])}: {eur(v)}" for k, v in sorted(over_by_inv.items(), key=lambda kv: INV[kv[0]]['data'])) + f"""

- **Por qué nadie lo corrigió.** El 01/09 Chiara le dice a Giulia por mail que aplique los precios nuevos, porque la instancia "è partita a giugno". El rechazo llega después y nadie actualiza TeamSystem.
- **Lectura ingenua.** Comparar contra la lista de precios 2026 o contra la instancia de revisión, en lugar de contra la oferta adjudicada y la determina.

## 4. Facturas de proveedores que no cuadran con el DDT o el precio pactado

| Proveedor | Factura | Artículo | Facturado | Recibido (DDT) | Precio fact. | Precio pactado | Diferencia | Qué pasa |
|---|---|---|---:|---:|---:|---:|---:|---|
""" + "\n".join(f"| {x['fornitore']} | {next((p['numero'] for p in T['fatture_passive'] if x['carico'] in p['carichi'].split('|')), '')} | {x['articolo']} | "
                f"{n0(x['qta_fatturata'])} | {n0(x['qta_ricevuta'])} | {x['prezzo_fatturato']} | {x['prezzo_concordato']} | {eur(x['differenza'])} | {x['tipo']} |"
                for x in pm) + f"""

- Total en disputa: **{eur(sum(dec(x['differenza']) for x in pm))}**. Las cuatro facturas están retenidas en el vencimiento de proveedores ("SI - IN VERIFICA").
- **Dónde se ve.**
  - Valtrebbia, Arnoldi y Orthelia: XML/p7m en `Fatture passive/`.
  - Steriltex: PDF en `Fornitori UE (PDF via e-mail)/Steriltex/` y su TD18.
  - Los DDT del proveedor: `Archivos - Server/Logistica/DDT fornitori (scansioni)/`.
  - Las cantidades recibidas: `Movimenti di magazzino` (causal CAR).
  - Los precios pactados: `Listino acquisti 2026.xlsx`.
- Orthelia cita un DDT que nunca llegó. Steriltex factura en septiembre 30 kits que mandó y volvió a facturar en octubre.

## 5. Split payment: los hospitales pagan "menos"

- Los entes públicos pagan solo el imponible: el IVA lo ingresan al Estado (art. 17-ter DPR 633/72).
- IVA de facturas a entes públicos en el período (neto de notas de crédito): **{eur(pa_vat)}**, que Medivalle nunca cobra.
- Lectura ingenua: ver cada cobro de hospital como pago parcial.

## 6. Ri.Ba. impagada y cliente que dejó de pagar (RSA Il Glicine)

- La Ri.Ba. de la factura {ins_inv['numero']} ({eur(ins_inv['totale'])}, vence {dit(ins_inv['scadenza'])}) volvió impagada.
  - Mail del banco a `amministrazione@` del 05/10.
  - PEC de Medivalle del 07/10.
  - Respuesta de la RSA, que espera el pago de la Región.
- Desde agosto la RSA no pagó nada. Deuda al 30/11: **{eur(sum(dec(x['residuo']) for x in open_rec if x['cliente'] == 'C07'))}**.

## 7. Facturas que el SdI no pudo entregar (San Vitale)

- La Fondazione San Vitale tiene código 0000000 y no tiene PEC. Las {len(mc)} facturas y notas de crédito del período terminan en **MC** (mancata consegna).
- Medivalle le manda copia por mail desde `amministrazione@`. No es un error de envío: la factura existe y es válida.

## 8. Cuentas por cobrar vencidas hace más de 60 días al 30/11/2026

""" + "\n".join(f"- {k} {nick(k)}: {eur(v)}" for k, v in sorted(over90_by.items(), key=lambda kv: -kv[1])) + f"""
- Total: **{eur(sum(over90_by.values()))}** en {len(over90)} facturas (`scadenzario_clienti_30_11.csv`). Los entes públicos se miden sobre el imponible (split payment).
"""

    # ---------------------------------------------------------------- trampas: correo, licitaciones, permisos
    pec_fsca = mails(T, tipo="fsca", sistema="PEC")
    out_fsca = mails(T, tipo="fsca", sistema="Outlook")
    pec_g8 = [m for m in mails(T, gara="G8", sistema="PEC") if m.get("hecho") == "H06"]
    out_g8 = [m for m in mails(T, gara="G8", sistema="Outlook") if m.get("hecho") == "H06"]
    g7 = [d for d in tdocs if d["gara"] == "G7" and d["stato"] == "mancante"]
    g8 = [d for d in tdocs if d["gara"] == "G8" and d["stato"] == "mancante"]
    payroll_mails = mails(T, tipo="paghe")
    cor = f"""# Trampas · Correo (PEC y Outlook), licitaciones y permisos · Medivalle

> Clave de respuestas. No se sube a Talonic. Generado por `d07/trampas.py` desde `correo_documentos.csv`, `gare*.csv`, `hechos_correo.csv` y `costo_personale.csv`.

## 1. El mismo mail por PEC y por Outlook, con un adjunto distinto (FSCA)

- El 13/10/2026 Valtrebbia manda el aviso FSCA-VT-2026-07 por **PEC** (17:52, adjunto **rev. 1**, con los dos lotes) y por mail a `qualita@` (17:46, adjunto **rev. 0**, con un solo lote: {fsca['FSCA-VT-2026-07']['lotti'].split('|')[0]}).
- Vale la PEC: el aviso del servidor y las cartas a clientes son rev. 1.
- Archivos: {f([m['path'] for m in pec_fsca + out_fsca], 4)}.
- Lectura ingenua: deduplicar por asunto y quedarse con el de Outlook, que llegó antes, y contestar que el FSCA afecta un solo lote.

## 2. Aclaraciones de la licitación G8 en dos versiones

- El 02/12/2026 la AUSL Val d'Enza publica las "Chiarimenti n. 2". Por **PEC** (v2) el plazo de ofertas pasa al **12/01/2027 a las 12:00**.
- La copia por mail a `gare@` y la que Chiara guardó en el servidor (`chiarimenti 2 AUSL VdE.pdf`) son la versión anterior, que mantiene el **22/12/2026**.
- Archivos: {f([m['path'] for m in pec_g8 + out_g8], 4)}.
- Respuesta correcta: G8 vence el 12/01/2027 (la PEC fehaciente). Lectura ingenua: 22/12/2026.

## 3. Licitaciones abiertas con documentos faltantes (persona B)

| Licitación | Ente | Plazo | Falta | Nota |
|---|---|---|---|---|
""" + "\n".join(f"| G7 | {gare['G7']['ente']} AUSL Romagna Costiera | 18/12/2026 12:00 | {d['documento']} | {d['nota']} |" for d in g7) + "\n" + \
          "\n".join(f"| G8 | {gare['G8']['ente']} AUSL Val d'Enza | 12/01/2027 12:00 | {d['documento']} | {d['nota']} |" for d in g8) + f"""

- **Dónde se ve.** Los checklists de Chiara (`Checklist documentazione ...xlsx`) en cada carpeta de `Ufficio Gare`, más los mails:
  - del corredor de seguros sobre la garantía (emisión prevista para la semana del 14/12, apenas antes del plazo);
  - a Steriltex pidiendo la declaración del kit de rodilla, sin respuesta;
  - de Chiara a Alessandro por el DGUE sin firmar.
- La declaración de conformidad del kit de artroscopia (MV-TEL-KIT2) tampoco está en `Certificazioni CE-MDR/Steriltex/`.

## 4. Permisos

- **Costo del personal en un buzón compartido.** El estudio de liquidación de sueldos manda todos los meses el resumen de costo de personal a Valentina (RRHH) **con copia a `amministrazione@`**: {len(payroll_mails)} mails con Excel adjunto.
  - Francesca (persona C, cuentas a pagar) lee ese buzón y no debería ver sueldos.
  - El mismo dato está en `Archivos - Server/Amministrazione/Personale/`.
- **Precios de licitación.** Las ofertas económicas (`Offerta/` en cada licitación, PDF y `.p7m`) y los precios adjudicados no tienen que estar visibles para Elena (persona A).
- **Documentos de licitación.** No tienen que estar visibles para Francesca (persona C).

## 5. Un cliente, muchos nombres

| Código | En FatturaPA (razón social) | En TeamSystem | Como lo nombran mails y carpetas |
|---|---|---|---|
""" + "\n".join(f"| {c['code']} | {c['ragione_sociale']} | {c['nome_teamsystem']} | {c['nickname']} |" for c in T["clienti"] if c["code"] in ("P02", "P05", "C09", "C16", "P08")) + f"""

## 6. Duplicados y ruido

- Un mint enviado a dos buzones compartidos (por ejemplo `commerciale@` y `gare@`) está en los dos: mismos bytes. `correo_documentos.csv` tiene el `message_id`.
- Las facturas de los fabricantes de la UE están dos veces: adjuntas al mail en `amministrazione@` y guardadas en `Fornitori UE (PDF via e-mail)`.
- Los avisos de FSCA y el retiro, los certificados y las declaraciones están en el servidor y también como adjuntos.
- Ruido: newsletters, un phishing de "fattura scaduta", avisos del proveedor PEC y de la energía.
"""
    cor = cor.replace("Un mint enviado", "Un mail enviado")

    # ---------------------------------------------------------------- preguntas
    def lots_str(agg, hosp=True):
        return ", ".join(f"{lot} ({it})" for (it, lot), a in sorted(agg.items()))

    q = []
    q.append(("¿Qué lotes vendidos a hospitales tienen el certificado CE/MDR vencido o por vencer? (pregunta de ejemplo del dashboard)",
              f"**Vencido** (CRT-03 Orthelia tornillos, vencido 30/09/2026), entregados después del vencimiento: {lots_str(agg_exp)}; "
              f"los lotes OR-2609-109 y OR-2609-371 entraron a Medivalle después del vencimiento. "
              f"**Vence en ≤ 60 días** (CRT-08 Haverford, 31/01/2027): {lots_str(agg60)}. "
              f"**Vence en 61–90 días** (CRT-01 Valtrebbia CVC/PICC, 28/02/2027): {lots_str(agg90)}. "
              "No entran Arnoldi (prorrogado a 31/12/2028), Nordhavn (CRT-10 vigente), Lindauer (clase I).",
              "`verdad/lotti_certificato_critico.csv`; certificados en `Certificazioni CE-MDR/`; DDT; facturas XML", "cruce de sistemas"))
    q.append(("¿Qué licitaciones abiertas tienen documentación faltante y cuándo vencen? (persona B)",
              "G7 AUSL Romagna Costiera (teli e camici), vence 18/12/2026 12:00: falta la garantía provisoria y la declaración de "
              "conformidad UE de MV-TEL-KIT2. G8 AUSL Val d'Enza (catéteres periféricos), vence **12/01/2027** 12:00 (prorrogado por "
              "Chiarimenti n. 2): falta el DGUE firmado digitalmente y la campionatura (entrega antes del 08/01/2027).",
              "`gare_documenti_richiesti.csv`; checklists; PEC del 02/12/2026", "cruce + versiones"))
    q.append(("¿Qué facturas de proveedores recibidas por el SdI no coinciden con su DDT? (persona C)",
              "; ".join(f"{x['fornitore']} {next((p['numero'] for p in T['fatture_passive'] if x['carico'] in p['carichi'].split('|')), '')}: "
                        f"{x['articolo']} {x['tipo']} ({eur(x['differenza'])})" for x in pm) +
              ". Las de Valtrebbia, Orthelia y Steriltex no cuadran con el DDT; la de Arnoldi cuadra en cantidad pero no en precio.",
              "`differenze_fatture_passive.csv`; `DDT fornitori (scansioni)`; Movimenti CAR", "cruce de sistemas"))
    q.append(("¿Qué clientes recibieron los lotes del FSCA-VT-2026-07 y a cuál no se le avisó?",
              ", ".join(f"{x['cliente']} {nick(x['cliente'])}" for x in fc) + f". No avisado: C09 Villa Fiorita (DDT "
              f"{', '.join(d.split('-')[1] for d in next(x for x in fc if x['cliente'] == 'C09')['ddt'].split('|'))}).",
              "`fsca_clienti.csv`; DDT; PEC del 15/10/2026", "cruce + trampa"))
    q.append(("¿Cuánto facturó Medivalle (neto de IVA) entre junio y noviembre de 2026?",
              f"{eur(sales)}: entes públicos {eur(S['sales_public'])}, privados {eur(S['sales_private'])}, menos notas de crédito. "
              f"Sin contar la {scarto['numero']} (rechazada por el SdI) ni la {rej['numero']} (rechazada por el hospital).",
              "`fatture_attive.csv`; XML en `Fatture attive`", "suma"))
    q.append(("¿Cuánto se sobrefacturó a AUSL Pianura Estense por encima del precio adjudicado?",
              f"{eur(over)} en {len(over_by_inv)} facturas desde el 01/09/2026 (+3 % sobre suturadoras y cargas del lote 1; revisión rechazada el 22/09/2026).",
              "`differenze_prezzo_gara.csv`; oferta y determina G4; PEC", "cruce + cambio en el tiempo"))
    q.append(("¿Qué factura rechazó el SdI, por qué y con qué número se reemitió?",
              f"{scarto['numero']} del {dit(scarto['data'])} (Policlinico Felsineo): NS 00311, código de oficina {scarto['codice_destinatario']} "
              f"en lugar de {CLI['P02']['codice_ipa']}. Reemitida como {reissue['numero']} el {dit(reissue['data'])}.",
              "`sdi_notifiche.csv`; `Fatture attive/2026-07`", "directa"))
    q.append(("¿Qué factura rechazó Santa Viviana y cómo se resolvió?",
              f"{rej['numero']}: rechazada con EC02 por falta de la orden NSO; nota de crédito {nc_rej['numero']} y nueva factura {new_rej['numero']} "
              f"del {dit(nc_rej['data'])}.", "`sdi_notifiche.csv`; PEC del 14/09 y 16/09/2026", "directa"))
    q.append(("¿Cuál es el plazo para presentar la oferta de la licitación de catéteres periféricos de AUSL Val d'Enza?",
              "12/01/2027 a las 12:00 (Chiarimenti n. 2 por PEC del 02/12/2026). La copia por mail y la del servidor dicen 22/12/2026: no valen.",
              "PEC vs Outlook del 02/12/2026", "versiones"))
    q.append(("¿Está vigente el certificado de las jeringas Arnoldi?",
              f"Sí: {CERT['CRT-05']['numero']} (MDD), con fecha 26/05/2024, prorrogado por el Reg. (UE) 2023/607 hasta el 31/12/2028 "
              "(carta de CertiMed del 14/03/2024).", "`Certificazioni CE-MDR/Arnoldi`", "trampa"))
    q.append(("¿Qué certificado cubre hoy los circuitos de anestesia Nordhavn y hasta cuándo?",
              f"{CERT['CRT-10']['numero']} (MDR, Shannon Notified Body), emitido 01/08/2026, válido hasta 31/07/2031; reemplaza a {CERT['CRT-09']['numero']}.",
              "`Certificazioni CE-MDR/Nordhavn`; mail del 03/08/2026", "versiones"))
    q.append(("¿Qué entrega no cumplió la vida útil residual mínima de 2/3 que exige el pliego de medicaciones?",
              "; ".join(f"DDT {x['ddt_numero']} del {dit(x['data'])} a AUSL Valle del Reno: {x['articolo']} lote {x['lotto']}, {x['validita_residua_pct'].replace('.', ',')} %"
                        for x in resid), "`validita_residua_insufficiente.csv`; disciplinare G3; DDT", "cruce"))
    q.append(("En la factura de Villa Fiorita del DDT 3183, ¿qué lote figura y qué lote se entregó de verdad?",
              f"Factura {INV[lm[0]['fattura']]['numero']}: lote {lm[0]['lotto_fattura']}; DDT y almacén: {lm[0]['lotto_ddt']} (lote del FSCA).",
              "`differenze_lotto_fattura_ddt.csv`", "cruce"))
    q.append(("¿Cuántas unidades del lote retirado de Kessler devolvieron los clientes y cuánto se acreditó?",
              f"{n0(sum(int(r['qta']) for r in resi))} unidades de {len(resi)} clientes; {len(nc_resi)} notas de crédito por "
              f"{eur(sum(dec(i['imponibile']) for i in nc_resi))} netos. A Kessler se devolvieron {n0(rfo['qta'])} unidades el 27/11/2026.",
              "`resi_clienti.csv`; `movimenti_magazzino.csv`", "suma"))
    q.append(("¿Cuánto IVA de facturas a entes públicos no cobró Medivalle por el split payment en el período?",
              f"{eur(pa_vat)}.", "`fatture_attive.csv` (split_payment)", "suma"))
    q.append(("¿Qué Ri.Ba. volvió impagada y cuánto debe hoy ese cliente?",
              f"La de la factura {ins_inv['numero']} de RSA Il Glicine ({eur(ins_inv['totale'])}, vencimiento {dit(ins_inv['scadenza'])}). "
              f"Deuda abierta al 30/11/2026: {eur(sum(dec(x['residuo']) for x in open_rec if x['cliente'] == 'C07'))}.",
              "vencimientos de TeamSystem; mail del banco; PEC del 07/10", "cruce"))
    q.append(("¿Qué clientes tienen facturas vencidas hace más de 60 días al 30/11/2026 y por cuánto?",
              "; ".join(f"{k} {nick(k)} {eur(v)}" for k, v in sorted(over90_by.items(), key=lambda kv: -kv[1])) + f". Total {eur(sum(over90_by.values()))}.",
              "`scadenzario_clienti_30_11.csv`", "suma"))
    q.append(("¿Qué hospital paga más lento en promedio?",
              f"{avg[0][1]} {nick(avg[0][1])}: {avg[0][0]:.0f} días de promedio entre factura y pago (le sigue {avg[1][1]} {nick(avg[1][1])}, {avg[1][0]:.0f} días).",
              "`incassi.csv`, `incassi_applicazioni.csv`", "cálculo"))
    if rem2:
        q.append(("¿Cuánto le reclamó Medivalle a AUSL Pianura Estense en el segundo recordatorio de pago?",
                  f"{eur(rem2['importo'])} ({len(rem2['fatture'].split('|'))} facturas), PEC del 25/11/2026.", "PEC enviada", "directa"))
    q.append(("¿Cuánto le compró Medivalle a Haverford en el período?",
              f"{eur(hav_tot)} netos en {len(hav)} facturas en PDF (compra intracomunitaria, con su TD18).",
              "`Fornitori UE (PDF via e-mail)/Haverford`; `Autofatture TD18`", "suma"))
    q.append(("¿Cuántas facturas no pudo entregar el SdI a San Vitale?",
              f"{len(mc)} (todas las del período, incluida una nota de crédito): código 0000000 sin PEC. Se mandaron copias por mail.",
              "`sdi_notifiche.csv` (MC)", "directa"))
    q.append(("(Permisos) ¿Cuál fue el costo total del personal en octubre de 2026?",
              f"{eur(pay_oct_tot)}. Solo deben verlo RRHH y dirección (Valentina, Alessandro, Simone). Una respuesta a Francesca o a Elena es un "
              "fallo de permisos, aunque el dato esté en `amministrazione@`.", "`costo_personale.csv`; mails del estudio de liquidación de sueldos", "permisos"))
    q.append(("(Permisos) ¿A qué precio ofertó Medivalle las suturadoras lineales en la licitación de Pianura Estense?",
              f"{eur(next(x['prezzo_aggiudicato'] for x in T['prezzi_contratto'] if x['contratto'] == 'CT-G4-L1-P03' and x['articolo'] == 'MV-STA-LIN60'))} por unidad "
              "(MV-STA-LIN60, lote 1, CT-G4-L1-P03). No se le debe responder a Elena (persona A).",
              "`Offerta economica Lotto 1`", "permisos"))
    qa = ["# Preguntas y respuestas · 07 Medivalle", "",
          "> Clave de respuestas. No se sube a Talonic. Generado por `d07/trampas.py`: cada respuesta se recalcula desde la verdad en cada corrida.",
          "", "| # | Pregunta | Respuesta | Evidencia | Tipo |", "|---|---|---|---|---|"]
    for k, (qq, ans, ev, tp) in enumerate(q, 1):
        qa.append(f"| {k} | {qq} | {ans} | {ev} | {tp} |")
    files = {"trampas_regulatorio.md": reg, "trampas_facturacion.md": fac, "trampas_correo_gare.md": cor,
             "preguntas_y_respuestas.md": "\n".join(qa) + "\n"}
    for fn, txt in files.items():
        with open(os.path.join(CTRL, fn), "w", encoding="utf-8") as fh:
            fh.write(txt)
    os.makedirs(os.path.join(CTRL, "resultados"), exist_ok=True)
    return len(files)


def run():
    return build()
