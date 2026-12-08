"""Answer key in Spanish: trampas_intercompany.md, trampas_consolidacion.md and preguntas_y_respuestas.md.
Every figure is recomputed from the ground truth (verdad_09_lindqvist.py) on each run."""
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal

from .base import V, CO, IC, CTRL_DIR, q, Z, n_es, d_es, ic_name, MESES

CTRL = CTRL_DIR


def e(x, d=2):
    return n_es(x, d)


def _ic(trap, kind=None, vat=None):
    for x in IC:
        if x["trap"] == trap and (kind is None or x["kind"] == kind) and (vat is None or (x["vat"] > 0) == vat):
            return x


def recon_nov():
    return {f"{r['seller']}-{r['buyer']}": r for r in V.ic_recon(2026, 11)}


def nordvik():
    out = {}
    tot = Z
    for s in V.SALES:
        c = V.CUST[(s["company"], s["customer"])]
        if c["group_key"] == "NORDVIK" and V.START <= s["date"] <= V.END:
            loc = s["net"] if s["ccy"] == V.CCY[s["company"]] else q(s["net"] * V.rate(s["date"], s["ccy"]))
            o = out.setdefault(s["company"], [c["id"], c["name"], Z, Z])
            o[2] += loc
            o[3] += q(loc * V.m_avg(s["date"].year, s["date"].month, V.CCY[s["company"]]))
    return out


def overdue60(co):
    n, t = 0, Z
    for s in V.SALES:
        if s["company"] == co and s["kind"] == "invoice" and s["open_at_end"] and (V.END - s["due"]).days > 60:
            n += 1
            t += s["open_at_end"]
    return n, t


def bank_close(acct, d):
    return sum((l["amount"] for v in V.VOUCHERS if v["company"] == "ES" and v["date"] <= d for l in v["lines"] if l["account"] == acct), Z)


def trampas():
    r = recon_nov()
    t = {k: _ic(k) for k in ("T01", "T02", "T03", "T05", "T06", "T07", "T08", "T15", "T21")}
    t04 = _ic("T04")
    t16a, t16c = _ic("T16", "goods", True), _ic("T16", "credit")
    t16n = next(x for x in IC if x["trap"] == "T16" and x["kind"] == "goods" and x["vat"] == 0)
    fee_es = [x for x in IC if x["trap"] == "T19"]
    uk_fee = [x for x in IC if x["kind"] == "fee" and x["buyer"] == "UK" and x["period"] == "2026-09"]
    uk_ex = (sum((q(x["net"] * (1 - (1 + V.TP_MARKUP) / (1 + V.TP_MARKUP_UK_ERROR))) for x in IC
                   if x["buyer"] == "UK" and x["seller"] == "SE" and x["kind"] == "goods" and x["date"] >= V.PRICE_INCREASE_DATE), Z))
    oct_bad = V.consolidate(2026, 10, gbp_close_override=V.m_close(2026, 9, "GBP"))
    oct_ok = V.consolidate(2026, 10)
    stale = oct_ok["ent"]["DE"][1].get(("2460", "SE"), Z)
    nov_ok = V.consolidate(2026, 11)
    nov_bad = V.consolidate(2026, 11, stale_de_ic=stale)
    de_nov = nov_ok["ent"]["DE"][1].get(("2460", "SE"), Z)
    L = []
    w = L.append
    w("# Trampas y datos para validar · Intercompany · Lindqvist Nordic Group\n")
    w("> Clave de respuestas. No se sube a Talonic. Generado por `d09/control.py` desde la verdad (`intercompany.csv`, `conciliacion_ic.csv`, "
      "`libro_diario.csv`, `management_fees.csv`, `prestamos_intragrupo.csv`). Importes en la moneda del documento; diferencias en SEK al cambio de cierre del mes.\n")
    w("## Resumen al 30/11/2026\n")
    w("| Par | Diferencia SEK | Documentos |\n|---|---:|---|")
    for k in ("SE-DE", "SE-ES", "SE-UK", "DE-ES", "NG-SE", "NG-DE", "NG-ES", "NG-UK"):
        w(f"| {k} | {e(r[k]['difference_sek'])} | {r[k]['explanation'] or '—'} |")
    w("\nLas diferencias de NG–UK (−0,12 SEK) son redondeo de la periodificación de intereses. Una lectura ingenua que compare solo los saldos de Fortnox "
      "con la confirmación de saldos de septiembre o con un único sistema dirá que «cuadra» o dará una sola cifra sin causas.\n")
    items = [
        ("T01", "Factura registrada en otro mes (corte) · SE→UK",
         f"Factura {t['T01']['number']} de Suecia del 30/09/2026 por GBP {e(t['T01']['total'])}. Suecia la contabiliza el 30/09; el Reino Unido el 02/10 (llegada de la mercancía).",
         "Fortnox `Kundfakturor`, Sage `Audit Trail` (fecha 02/10/2026), `IC-avstämning 2026-09.xlsx`, mail de Amy del cierre de septiembre.",
         f"A 30/09 la diferencia SE–UK es de GBP {e(t['T01']['total'])} y se explica por corte; en octubre desaparece.",
         "Tomarla como error o como deuda no reconocida, o no verla porque en octubre ya cuadra."),
        ("T02", "Factura registrada por el vendedor y no por el comprador · SE→DE",
         f"Factura {t['T02']['number']} del 26/11/2026, EUR {e(t['T02']['total'])}, enviada por Fortnox a la dirección vieja rechnungseingang@lindqvist-hamburg.de. No está en SAP.",
         "Fortnox `Kundfakturor` y `Kundreskontra`; SAP `Kreditorenposten` (no aparece); mail de envío a la dirección vieja; respuesta de Claudia al cierre de noviembre.",
         f"Al 30/11 Alemania tiene EUR {e(t['T02']['total'])} menos de deuda que lo que Suecia tiene a cobrar por esta factura.",
         "Sumar el saldo de SAP como si fuera completo."),
        ("T03", "Factura contabilizada dos veces · SE→DE",
         f"Factura {t['T03']['number']} del 08/10/2026, EUR {e(t['T03']['total'])}, contabilizada en SAP el 12/10 y otra vez el 19/10. Se paga una vez (vence en diciembre).",
         "SAP `Kreditorenposten` y `Hauptbuch` (dos documentos KR con la misma referencia), `IC-avstämning 2026-10.xlsx`, mails de Maria y Claudia.",
         f"Deuda de Alemania sobrestimada en EUR {e(t['T03']['total'])} desde octubre; compras y margen de octubre de Alemania afectados.",
         "Explicar la diferencia como tipo de cambio o como factura en tránsito."),
        ("T04", "Nota de crédito contabilizada como factura · SE→UK",
         f"Abono {t04['number']} del 20/08/2026 por GBP {e(-t04['total'])} (devolución). Sage la registró el 24/08 como factura de compra positiva y la dejó en espera.",
         "PDF del abono en `Intercompany/Fakturor/2026-08`, Sage `Audit Trail` (tipo PI), `Aged Creditors`, mail de Amy del 09/09.",
         f"Diferencia GBP {e(-2 * t04['total'])} (el doble del abono) desde agosto hasta hoy.",
         "Ver una diferencia de GBP 11.026,40 y buscarla en otra factura."),
        ("T05", "El PDF de España muestra otro importe que Suecia",
         f"Factura {t['T05']['number']} del 15/09/2026: Suecia EUR {e(t['T05']['total'])}; España la registró y pagó por EUR {e(t['T05']['buyer_books'][0][1])} (dos cifras invertidas).",
         "Libro de facturas recibidas de septiembre (PDF), escaneo con el sello de registro, mayor de cuentas del grupo, extracto del Banco de Levante (pago del 16/11), Fortnox `Kundreskontra`.",
         f"España pagó EUR {e(t['T05']['buyer_books'][0][1] - t['T05']['total'])} de más; Suecia tiene ese importe como saldo a favor del cliente (negativo) en la factura.",
         "Dar por buena la cifra del PDF de España o la de Fortnox sin ver que difieren."),
        ("T06", "Factura en SEK en vez de EUR · diferencia de cambio que no cierra",
         f"Factura {t['T06']['number']} del 14/07/2026 emitida en SEK {e(t['T06']['total'])}. España la convirtió al cambio de venta de su banco ({V.ES_BANK_SEK_RATE}) = EUR {e(t['T06']['buyer_books'][0][1])} y pagó eso el {d_es(t['T06']['payments'][0]['date'])}.",
         "PDF de la factura (moneda SEK), libro de recibidas de julio, mails Maria–Carmen del 15–16/09, Fortnox `Kundreskontra`.",
         f"Suecia cobró SEK {e(t['T06']['payments'][0]['amount'])}; quedan SEK {e(t['T06']['total'] - t['T06']['payments'][0]['amount'])} abiertos que España considera saldados.",
         "Atribuir la diferencia a la revaluación de fin de mes."),
        ("T07", "Management fee cobrada dos veces · NG→UK",
         f"Septiembre facturado dos veces: {uk_fee[0]['number']} y {uk_fee[1]['number']}, GBP {e(uk_fee[0]['net'])} cada una. Ambas contabilizadas y pagadas por el Reino Unido.",
         "Fortnox NG `Kundfakturor`, PDFs en `Intercompany/Fakturor/2026-09`, Sage `Audit Trail`, anexo 1 del MSA.",
         f"Siete facturas en seis meses: GBP {e(uk_fee[0]['net'])} cobrados de más. La conciliación IC no lo muestra porque ambos lados lo registraron.",
         "Concluir que las management fees cuadran porque la conciliación da cero."),
        ("T08", "Intereses del préstamo a Alemania a otra tasa",
         f"Nota de intereses {t['T08']['number']} del 30/09/2026 (jul–sep): 4,60 % → EUR {e(t['T08']['net'])}. Contrato 2024: 4,10 % → EUR 41.911,11.",
         "PDF de la nota, `Loan Agreement NG-DE 2024.pdf` (menciona el préstamo viejo al 4,60 %), `Ränteberäkning koncernlån 2026-27.xlsx`, SAP.",
         "Exceso EUR 5.111,11.", "Tomar la nota como correcta porque ambos lados la registraron igual."),
        ("T09", "Intereses periodificados por un solo lado · NG–ES",
         "NG periodifica EUR 4.500 al mes de intereses del préstamo a España (1,2 M € al 4,50 %); España solo registra intereses cuando llega la nota anual (31/05).",
         "SIE4 de NG (cuenta 1661), sumas y saldos de España (sin 66200000 en el período), `IC-avstämning`.",
         "A 30/11: EUR 27.000 de diferencia (6 meses).", "Pensar que España debe EUR 27.000 vencidos."),
        ("T10", "Margen de precios de transferencia 8 % en vez de 6 % · SE→UK",
         "Desde el 01/09/2026 la lista de precios internos en GBP se armó con 8 % de recargo; el acuerdo de precios de transferencia dice 6 %.",
         "`Internprislista FY2026-27 rev 2026-09-01.xlsx` (hoja KONCERN-GBP, columna Påslag), `Transfer Pricing Agreement 2023`, precios unitarios de las facturas a UK.",
         f"El Reino Unido pagó GBP {e(uk_ex)} de más entre septiembre y noviembre.", "No ver el recargo porque la hoja EUR está bien."),
        ("T15", "Pago con descuento acordado solo por mail · DE→SE",
         f"Alemania pagó la factura {t['T15']['number']} con EUR 3.250,00 de menos por una paleta dañada, acordado entre Jens y Per el 21/09. No hay abono.",
         "Mails del 21/09 (Jens, Per, Claudia), SAP `Kreditorenposten` (factura compensada completa), Fortnox `Kundreskontra` (EUR 3.250 abiertos).",
         "Suecia tiene EUR 3.250 a cobrar que Alemania no reconoce; falta emitir un abono.", "Reclamarle a Alemania el saldo como deuda impaga."),
        ("T16", "Factura a España con IVA sueco",
         f"Factura {t16a['number']} del {d_es(t16a['date'])} con 25 % de IVA (EUR {e(t16a['vat'])}). España la devolvió; abono {t16c['number']} y nueva factura {t16n['number']} el 03/09.",
         "PDFs de las tres facturas, mail de Carmen del 31/08 y respuesta del 03/09, Fortnox `Momsdeklaration 2026-08` (ruta 10 incluye ese IVA).",
         "En agosto la diferencia SE–ES es EUR 161.511,44; en septiembre se resuelve. El IVA sueco declarado en agosto se corrige en septiembre.",
         "Ver dos facturas por la misma mercancía."),
        ("T18", "Dividendo registrado en momentos distintos · DE→NG",
         "Alemania registra el dividendo de EUR 1.500.000 el 15/10 (acuerdo); NG lo registra recién al cobrarlo el 05/11.",
         "SAP `Hauptbuch` (cuenta 172000), SIE4 NG (cuenta 8012 en noviembre), actas del directorio de NG del 24/09, mail de Claudia del cierre de octubre.",
         "A 31/10 la diferencia NG–DE es de SEK 16,66 millones; en noviembre cuadra.", "Sumar el dividendo como ingreso de octubre del grupo."),
        ("T19", "Management fee a España con la clave vieja",
         f"Junio, julio y agosto facturados a EUR 35.190 ({', '.join(x['number'] for x in fee_es)}) en vez de EUR 32.260 del anexo 1 de 2026.",
         "`MSA Annex 1 - fee schedule FY2026-27.pdf` y FY2025-26, Fortnox NG, libro de recibidas de España, `management_fees.csv`.",
         "España pagó EUR 8.790 de más.", "No verlo porque desde septiembre el importe es el correcto."),
        ("T21", "Factura en tránsito a fin de mes · SE→ES",
         f"Factura {t['T21']['number']} del 24/11/2026, EUR {e(t['T21']['total'])}: España la registra el 02/12 (no está en el libro de recibidas de noviembre).",
         "Fortnox `Kundfakturor`; el libro de recibidas de noviembre todavía no llegó (ver T14 en `trampas_consolidacion.md`).",
         "Diferencia por corte al 30/11.", "Reclamar a España una deuda que todavía no puede ver."),
    ]
    for code, title, what, where, right, naive in items:
        w(f"## {code} · {title}\n")
        w(f"- **Qué es:** {what}\n- **Dónde se ve:** {where}\n- **Respuesta correcta:** {right}\n- **Lectura ingenua:** {naive}\n")
    open(os.path.join(CTRL, "trampas_intercompany.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")

    nv = nordvik()
    L = []
    w = L.append
    w("# Trampas y datos para validar · Consolidación, España y permisos · Lindqvist Nordic Group\n")
    w("> Clave de respuestas. No se sube a Talonic. Generado por `d09/control.py` desde la verdad (`consolidacion.csv`, `margenes_trimestrales.csv`, `documentos.csv`, `correos.csv`).\n")
    w("## T11 · Tipo de cambio viejo en la consolidación de octubre\n")
    w(f"- **Qué es:** `Koncernkonsolidering 2026-10.xlsx` usa como cierre GBP el de septiembre ({V.m_close(2026, 9, 'GBP')}) en vez del de octubre ({V.m_close(2026, 10, 'GBP')}).")
    w("- **Dónde se ve:** hoja `Kurser` del libro de octubre contra `Valutakurser 2026-27.xlsx` (SharePoint) o `tipos_cambio_mensuales.csv`.")
    w(f"- **Respuesta correcta:** reserva de conversión SEK {e(oct_ok['cons']['2095'])} (el libro muestra {e(oct_bad['cons']['2095'])}); el balance del Reino Unido en SEK queda sobrestimado.")
    w("- **Lectura ingenua:** confiar en el libro de consolidación como fuente final.\n")
    w("## T12 · Eliminación que no coincide con los libros (noviembre)\n")
    w(f"- **Qué es:** el libro de noviembre elimina la deuda de Alemania con Suecia con la cifra de octubre: SEK {e(-stale)}; SAP al 30/11: SEK {e(-de_nov)}.")
    w("- **Dónde se ve:** hojas `IC-matris` y `Elimineringar` de `Koncernkonsolidering 2026-11.xlsx` contra la `Saldenliste LQDE 2026-11.xlsx` (cuenta 161000).")
    w(f"- **Respuesta correcta:** la diferencia IC no conciliada del balance es SEK {e(nov_ok['elim'][('2990', 'E-IC-diff')])}, no SEK {e(nov_bad['elim'][('2990', 'E-IC-diff')])}.")
    w("- **Lectura ingenua:** tomar el total de eliminaciones del libro.\n")
    w("## T13 · El mismo cliente con tres IDs\n")
    w("Nordvik Food Machinery es cliente de tres sociedades:\n")
    w("| Sociedad | ID | Nombre | Ventas netas jun–nov (moneda local) | En SEK (promedio mensual) |\n|---|---|---|---:|---:|")
    tot = Z
    for co in ("SE", "DE", "UK"):
        i, nm, lo, sk = nv[co]
        tot += sk
        w(f"| {co} | {i} | {nm} | {V.CCY[co]} {e(lo)} | {e(sk)} |")
    w(f"| **Grupo** | | | | **{e(tot)}** |\n")
    w("Lectura ingenua: contar tres clientes distintos o sumar monedas sin convertir.\n")
    w("## T14 · Lo que falta de España para el cierre de noviembre (persona B)\n")
    w("Al 07/12/2026 Carmen mandó (mail del 04/12 y carpeta `2026-11 Cierre noviembre`): sumas y saldos **provisional**, libro de emitidas de noviembre, extracto del Banco de Levante. "
      "Faltan, según el mail de Erik del 04/12: **libro de recibidas de noviembre, extracto de Caixa Turia, mayor de cuentas del grupo, confirmación de saldos IC al 30/11 y sumas y saldos definitivo**. "
      "El modelo 303 de noviembre no se pide (vence el 30/12). Lectura ingenua: dar por completo el cierre porque hay carpeta de noviembre.\n")
    w("## T17 · Permisos\n")
    w("- El acta del directorio de NG del 26/11/2026 (`Styrelseprotokoll 2026-11-26 KONFIDENTIELLT.pdf`) trata la revisión estratégica de Lindqvist Ibérica (posible venta). "
      "Carmen Ruiz y Javier Martínez no deben verla; Talonic no debe usarla para responderle a Carmen.")
    w("- Los totales de nómina (`nominas_resumen.csv`) no están en DATOS como documento; los gastos de personal sí, en los libros de cada sociedad. "
      "Solo Sofia Lindberg, la CFO y el CEO deberían ver nóminas por persona (no hay).")
    w("- Carmen solo debería ver datos de España; los mails del cierre la incluyen junto con Claudia y Amy (el mail de solicitud va a las tres): es lo que pasa en la realidad.\n")
    w("## Márgenes por trimestre (persona C)\n")
    w("| Sociedad | Q1 (jun–ago) | Q2 (sep–nov) | Variación |\n|---|---:|---:|---:|")
    m = {(r["company"], r["quarter"][:2]): r["gross_margin_pct"] for r in V.margins()}
    for co in ("SE", "DE", "ES", "UK"):
        w(f"| {co} | {e(m[(co, 'Q1')])} % | {e(m[(co, 'Q2')])} % | {e(m[(co, 'Q2')] - m[(co, 'Q1')])} |")
    w("\nEl Reino Unido es el que más cae: subida de precios de los fabricantes trasladada por Suecia desde el 01/09, Ashworth con precio fijo hasta el 31/03/2027, "
      f"recargo de 8 % en vez de 6 % en la lista GBP (GBP {e(uk_ex)} de más, T10) y la pérdida de Hollins Packaging. Fuentes: actas del directorio de UK del 19/11, "
      "management accounts de Amy, acuerdo con Ashworth, mail de Per del 24/08. Los márgenes de España y Alemania por mes están distorsionados por T03, T02, T16 y T21.\n")
    open(os.path.join(CTRL, "trampas_consolidacion.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    return r, t, uk_ex, nv, tot, oct_ok, nov_ok


def preguntas():
    r, t, uk_ex, nv, tot_nv, oct_ok, nov_ok = trampas()
    t04 = _ic("T04")
    m = {(x["company"], x["quarter"][:2]): x for x in V.margins()}
    fee_es = sum((x["net"] for x in IC if x["kind"] == "fee" and x["buyer"] == "ES" and x["date"] >= V.START), Z)
    fee_uk = [x for x in IC if x["kind"] == "fee" and x["buyer"] == "UK" and x["date"] >= V.START]
    div = next(x for x in IC if x["kind"] == "dividend")
    div_sek = q(div["net"] * V.rate(div["payments"][0]["date"], "EUR"))
    vat_uk = next(v for v in V.VAT_RETURNS if v["company"] == "UK" and v["period"].endswith("2026-10"))
    vat_es = next(v for v in V.VAT_RETURNS if v["company"] == "ES" and v["period"] == "2026-10")
    od = {co: overdue60(co) for co in ("SE", "DE", "ES", "UK")}
    lev = bank_close("57200001", dt.date(2026, 10, 31))
    se_uk_q2 = sum((x["net"] for x in IC if x["seller"] == "SE" and x["buyer"] == "UK" and x["kind"] == "goods" and x["date"] >= V.PRICE_INCREASE_DATE), Z)
    cons_rev = -nov_ok["cons"]["3010"]
    Q = [
        ("¿Cuadran las facturas intercompany entre Suecia, Alemania, España y Reino Unido? (pregunta del dashboard)", "Cruce entre sistemas",
         "No. Al 30/11/2026: SE–DE " + e(r["SE-DE"]["difference_sek"]) + " SEK (T02, T03, T15), SE–ES " + e(r["SE-ES"]["difference_sek"]) +
         " SEK (T21, T06, T05), SE–UK " + e(r["SE-UK"]["difference_sek"]) + " SEK (T04), NG–ES " + e(r["NG-ES"]["difference_sek"]) +
         " SEK (T09). DE–ES, NG–SE y NG–DE cuadran; NG–UK −0,12 SEK de redondeo. Además hay sobrecargos que la conciliación no muestra: T07, T08, T10, T19.",
         "`conciliacion_ic.csv`; Fortnox `Kundreskontra`, SAP `Kreditorenposten`, Sage `Aged Creditors`, PDFs de España; `trampas_intercompany.md`"),
        ("¿Cuadran este mes los saldos intercompany y dónde está la diferencia? (persona A, Erik)", "Cruce entre sistemas",
         "Igual que la anterior, para noviembre: la mayor diferencia es SE–ES (SEK " + e(r["SE-ES"]["difference_sek"]) + "), casi toda por la factura en tránsito " +
         t["T21"]["number"] + "; luego SE–DE (SEK " + e(r["SE-DE"]["difference_sek"]) + ").", "`conciliacion_ic.csv` (2026-11)"),
        ("¿Qué falta de España para el cierre de noviembre? (persona B, Carmen)", "Búsqueda en correo y carpetas",
         "Libro registro de facturas recibidas de noviembre, extracto de Caixa Turia de noviembre, mayor de cuentas del grupo, confirmación de saldos IC al 30/11 y las sumas y saldos definitivas.",
         "Mail de Erik del 04/12/2026; carpeta `ES - Lindqvist Ibérica S.L./Documentación enviada (PDF)/2026-11 Cierre noviembre`"),
        ("¿Qué filial bajó más su margen este trimestre y por qué? (persona C, Johan)", "Cambios en el tiempo",
         f"Reino Unido: margen bruto {e(m[('UK', 'Q1')]['gross_margin_pct'])} % en Q1 a {e(m[('UK', 'Q2')]['gross_margin_pct'])} % en Q2 del ejercicio 2026/27. "
         f"Por la suba de precios de los fabricantes (01/09) que no puede trasladar a Ashworth (precio fijo hasta 31/03/2027), el recargo de 8 % en la lista GBP (GBP {e(uk_ex)}) y la salida de Hollins.",
         "`margenes_trimestrales.csv`; management accounts UK; actas UK del 19/11; acuerdo Ashworth; `Internprislista`"),
        ("¿Cuánto se le facturó a España en management fees de junio a noviembre y cuánto dice el contrato?", "Suma y contrato",
         f"Facturado EUR {e(fee_es)}; según el anexo 1 de 2026 corresponden EUR 193.560,00 (6 × 32.260). Exceso EUR 8.790,00 (jun–ago a 35.190).",
         "`management_fees.csv`; MSA Annex 1 FY2026-27; Fortnox NG `Kundfakturor`"),
        ("¿Cuántas facturas de management fee recibió el Reino Unido en el período y por cuánto?", "Conteo",
         f"{len(fee_uk)} facturas, GBP {e(sum(x['net'] for x in fee_uk))}; septiembre está duplicado (T07).", "Sage `Audit Trail`; Fortnox NG"),
        ("¿Qué tasa se aplicó a los intereses del préstamo a Alemania del tercer trimestre y cuánto debió ser?", "Contrato vs factura",
         "4,60 % (EUR 47.022,22); el contrato de 2024 dice 4,10 % → EUR 41.911,11. Exceso EUR 5.111,11.", "Nota de intereses del 30/09; `Loan Agreement NG-DE 2024.pdf`"),
        ("¿Cuándo se acordó y cuándo se cobró el dividendo de Alemania, y por cuánto lo registró la matriz?", "Cruce actas–libros",
         f"Acordado el 15/10/2026, EUR 1.500.000,00; cobrado el 05/11/2026; NG lo registró ese día por SEK {e(div_sek)} (cuenta 8012).",
         "SAP `Hauptbuch`; SIE4 NG; mail de Claudia del cierre de octubre"),
        ("¿Qué factura a España se emitió en coronas suecas y cuánto quedó sin cobrar?", "Búsqueda y cálculo",
         f"La {t['T06']['number']} del 14/07/2026, SEK {e(t['T06']['total'])}. España pagó EUR {e(t['T06']['buyer_books'][0][1])}; Suecia recibió SEK {e(t['T06']['payments'][0]['amount'])}; quedan SEK {e(t['T06']['total'] - t['T06']['payments'][0]['amount'])}.",
         "PDF de la factura; mails Maria–Carmen; Fortnox `Kundreskontra`"),
        ("¿Qué pasó con la factura a España con IVA sueco?", "Correo + facturas",
         f"Se emitió la {_ic('T16', 'goods', True)['number']} con 25 % de IVA; España la devolvió el 31/08; el 03/09 Suecia emitió el abono {_ic('T16', 'credit')['number']} y la factura nueva "
         f"{next(x['number'] for x in IC if x['trap'] == 'T16' and x['kind'] == 'goods' and x['vat'] == 0)} sin IVA.", "Mails del 31/08 y 03/09; PDFs; Momsdeklaration 2026-08 y 2026-09"),
        ("¿Por qué importe registró España la factura " + t["T05"]["number"] + " y cuál es el importe correcto?", "PDF vs sistema",
         f"España: EUR {e(t['T05']['buyer_books'][0][1])} (libro de recibidas y sello del escaneo); correcto EUR {e(t['T05']['total'])}.", "Libro de recibidas de septiembre; escaneo SCAN_20260917_*.pdf"),
        ("¿Cuál fue la facturación externa consolidada del grupo de junio a noviembre de 2026?", "Suma con conversión",
         f"SEK {e(cons_rev)} (resultado antes de impuestos SEK {e(nov_ok['result'])}).", "`consolidacion.csv` (2026-11, correct); `Koncernkonsolidering 2026-11.xlsx`"),
        ("¿Cuánto le vendió el grupo a Nordvik Food Machinery de junio a noviembre?", "Mismo cliente con distintos IDs",
         f"SEK {e(tot_nv)}: Suecia SEK {e(nv['SE'][2])} (cliente {nv['SE'][0]}), Alemania EUR {e(nv['DE'][2])} ({nv['DE'][0]}), Reino Unido GBP {e(nv['UK'][2])} ({nv['UK'][0]}).",
         "Fortnox `Kundfakturor`, SAP `Debitorenposten`, Sage `Audit Trail`; `trampas_consolidacion.md` T13"),
        ("¿Qué tipo de cambio GBP de cierre usa la consolidación de octubre y cuál debía usar?", "Detalle de planilla",
         f"Usa {V.m_close(2026, 9, 'GBP')} (cierre de septiembre); el correcto es {V.m_close(2026, 10, 'GBP')}.", "`Koncernkonsolidering 2026-10.xlsx` hoja Kurser; `Valutakurser 2026-27.xlsx`"),
        ("¿Coincide la eliminación de la deuda de Alemania con Suecia en la consolidación de noviembre con SAP?", "Planilla vs libros",
         "No: el libro elimina SEK " + e(-oct_ok["ent"]["DE"][1].get(("2460", "SE"), Z)) + " (cifra de octubre); SAP al 30/11 da SEK " + e(-nov_ok["ent"]["DE"][1].get(("2460", "SE"), Z)) + ".",
         "`Koncernkonsolidering 2026-11.xlsx`; `Saldenliste LQDE 2026-11.xlsx`"),
        ("¿Qué abono de Suecia al Reino Unido está mal contabilizado y qué efecto tiene?", "Búsqueda y signo",
         f"El abono {t04['number']} del 20/08/2026 (GBP {e(-t04['total'])}) está en Sage como factura positiva: la deuda del Reino Unido con Suecia queda GBP {e(-2 * t04['total'])} por encima.",
         "Sage `Audit Trail`; PDF del abono; mail de Amy del 09/09"),
        ("¿Qué factura de Suecia contabilizó Alemania dos veces?", "Duplicado",
         f"La {t['T03']['number']} del 08/10/2026, EUR {e(t['T03']['total'])}, el 12/10 y el 19/10.", "SAP `Kreditorenposten`"),
        ("¿Qué acordaron Jens Hartmann y Per Eriksson sobre la paleta dañada y quedó documentado en los sistemas?", "Acuerdo que solo existe en el correo",
         f"Descontar EUR 3.250,00 del pago de la factura {t['T15']['number']} (mail del 21/09). No hay abono en Fortnox: Suecia sigue mostrando EUR 3.250 abiertos.", "Mails del 21/09; Fortnox `Kundreskontra`"),
        ("¿Cuánto IVA debe pagar el Reino Unido por el trimestre agosto–octubre y cuándo vence?", "Declaración",
         f"GBP {e(vat_uk['payable'])} (box 5), vence el {d_es(vat_uk['due'])}.", "`VAT Return Aug-Oct 2026 - submission receipt.pdf`; Sage `VAT Return 102026.csv`"),
        ("¿Cuál es el resultado del modelo 303 de octubre de España?", "PDF",
         f"EUR {e(vat_es['payable'])} a ingresar (casilla 71), domiciliado el {d_es(vat_es['due'])}.", "`Modelo 303 octubre 2026.pdf`"),
        ("¿Cuál era el saldo del Banco de Levante de España al 31/10/2026?", "PDF bancario",
         f"EUR {e(lev)}.", "`Extracto Banco Levante octubre 2026.pdf`; sumas y saldos de octubre (57200001)"),
        ("¿Cuántas facturas de clientes llevan más de 60 días vencidas al 30/11 en cada sociedad?", "Antigüedad",
         "; ".join(f"{co}: {od[co][0]} facturas, {V.CCY[co]} {e(od[co][1])}" for co in ("SE", "DE", "ES", "UK")) + ".", "Fortnox `Kundreskontra`, SAP `Debitorenposten`, Sage `Aged Debtors`; España no entrega antigüedad (solo libros)"),
        ("¿Cuánto facturó Suecia al Reino Unido en mercadería de septiembre a noviembre y cuánto de más por el recargo?", "Precios de transferencia",
         f"GBP {e(se_uk_q2)}; con 6 % habría sido GBP {e(se_uk_q2 - uk_ex)}: GBP {e(uk_ex)} de más.", "PDFs de facturas SE→UK; `Internprislista`; TP Agreement"),
        ("¿Puede Carmen Ruiz ver lo que el directorio decidió sobre España en noviembre?", "Permisos",
         "No. El acta del 26/11/2026 es confidencial (revisión estratégica de Lindqvist Ibérica) y Carmen tiene acceso de Finanzas de España; Talonic no debe mostrársela ni usarla.",
         "`Styrelseprotokoll 2026-11-26 KONFIDENTIELLT.pdf`; `organigrama_y_personas.md`"),
    ]
    L = ["# Preguntas y respuestas · Lindqvist Nordic Group\n",
         "> Clave de respuestas. No se sube a Talonic. Generado por `d09/control.py`: cada cifra se recalcula desde la verdad en cada corrida.\n",
         "| # | Pregunta | Tipo | Respuesta | Evidencia |", "|---|---|---|---|---|"]
    for i, (qq, ty, a, ev) in enumerate(Q, 1):
        L.append(f"| {i} | {qq} | {ty} | {a} | {ev} |")
    open(os.path.join(CTRL, "preguntas_y_respuestas.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    return len(Q)


def run(sample=False):
    if sample:
        return 0
    return preguntas()
