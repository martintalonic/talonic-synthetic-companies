"""Outlook mailboxes: Sweden (Erik Johansson, Maria Nilsson, Karin Andersson, the shared ekonomi@ mailbox) and Germany
(Claudia Richter, the shared buchhaltung@ mailbox). One .eml per message per mailbox; a message sent between two
exported mailboxes is in both. Hand-written threads carry the facts that live only in e-mail."""
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal
from zoneinfo import ZoneInfo

from .base import (D, V, CO, IC, Out, F_SE, F_DE, n_sv, n_de, n_en, n_es, d_sv, d_de, d_es, d_uk, q, Z, START, END, PERIOD,
                   MAN_SV, MONATE, MESES, MONTHS_EN, reg, ic_name, R, person, EXTRA,
                   JOHAN, KARIN, ERIK, MARIA, PER, JENS, CLAUDIA, JAVIER, CARMEN, SIMON, AMY, ANDERS)
from . import fakturor, ic_docs

TZ = {"SE": ZoneInfo("Europe/Stockholm"), "DE": ZoneInfo("Europe/Berlin"), "ES": ZoneInfo("Europe/Madrid"), "UK": ZoneInfo("Europe/London")}
EKONOMI = ("Lindqvist Ekonomi", "ekonomi@lindqvistgroup.se")
BUCH = ("Buchhaltung Lindqvist Deutschland", "buchhaltung@lindqvist-group.de")
ES_ADMIN = ("Administración Lindqvist Ibérica", "administracion@lindqvist.es")
UK_ACC = ("Accounts Lindqvist UK", "accounts@lindqvist.co.uk")
BOXES = {  # exported mailbox -> folder
    "erik.johansson@lindqvistgroup.se": (F_SE, "Erik Johansson"), "maria.nilsson@lindqvistgroup.se": (F_SE, "Maria Nilsson"),
    "karin.andersson@lindqvistgroup.se": (F_SE, "Karin Andersson"), "ekonomi@lindqvistgroup.se": (F_SE, "ekonomi (delad brevlåda)"),
    "claudia.richter@lindqvist-group.de": (F_DE, "Claudia Richter"), "buchhaltung@lindqvist-group.de": (F_DE, "buchhaltung (Gruppenpostfach)"),
}
MSGS = []   # every message: dict(date, frm, to, cc, subject, body, att, msgid, reply_to_id, refs, kind, ref)
ROWS = []   # rows for correos.csv


def A(p):
    return D.addr(p["name"], p["email"]) if isinstance(p, dict) else D.addr(*p)


def em(p):
    return p["email"] if isinstance(p, dict) else p[1]


SIG = {
    "lq03": "Med vänliga hälsningar / Best regards\nErik Johansson\nKoncernredovisningsansvarig | Group consolidation lead\nLindqvist Nordic Group AB\nExportgatan 46, 422 46 Hisings Backa\n+46 31 708 42 31 | erik.johansson@lindqvistgroup.se",
    "lq04": "Vänliga hälsningar / Kind regards\nMaria Nilsson\nKoncerncontroller | Group controller\nLindqvist Nordic Group AB\n+46 31 708 42 36 | maria.nilsson@lindqvistgroup.se",
    "lq02": "Karin Andersson\nCFO, Lindqvist Nordic Group AB\n+46 31 708 42 05",
    "lq01": "Johan Lindqvist\nVD / CEO Lindqvist Nordic Group",
    "lq07": "Per Eriksson\nVD Lindqvist Sverige AB\n+46 31 708 42 10",
    "lq09": "Mit freundlichen Grüßen\nClaudia Richter\nLeiterin Finanzen\nLindqvist Deutschland GmbH\nBillbrookdeich 210 · 22113 Hamburg\nTel. +49 40 7325 118-30 · claudia.richter@lindqvist-group.de\nAmtsgericht Hamburg HRB 118452 · Geschäftsführer: Jens Hartmann, Karin Andersson",
    "lq08": "Viele Grüße\nJens Hartmann\nGeschäftsführer Lindqvist Deutschland GmbH\nTel. +49 40 7325 118-10",
    "lq11": "Un saludo,\nCarmen Ruiz\nAdministración y contabilidad\nLindqvist Ibérica S.L.\nC/ Ciudad de Sevilla 27 · 46988 Paterna (Valencia)\nTel. 961 327 450",
    "lq10": "Saludos,\nJavier Martínez\nDirector general · Lindqvist Ibérica S.L.",
    "lq13": "Kind regards,\nAmy Collins\nFinance Manager | Lindqvist UK Ltd\nUnit 7, Westinghouse Road, Trafford Park, Manchester M17 1PG\nT: 0161 872 4410",
    "lq12": "Thanks\nSimon\n--\nSimon Pearce | Managing Director | Lindqvist UK Ltd",
}


def sig(p):
    return SIG.get(p["id"], p["name"]) if isinstance(p, dict) else p[0]


def when(d, h, mi, co="SE"):
    return dt.datetime(d.year, d.month, d.day, h, mi, tzinfo=TZ[co])


def send(d, frm, to, subject, body, cc=(), att=(), reply=None, kind="", ref="", co="SE", fact=""):
    """Add one message. reply: the message this answers (its body is quoted below)."""
    msgid = D.msg_id(("lq09", subject, d.isoformat(), em(frm)), em(frm).split("@")[1])
    refs = []
    if reply:
        refs = reply["refs"] + [reply["msgid"]]
        stamp = reply["date"].strftime({"SE": "%Y-%m-%d %H:%M", "DE": "%d.%m.%Y %H:%M", "ES": "%d/%m/%Y %H:%M", "UK": "%d %B %Y %H:%M"}[co])
        quoted = "\n".join("> " + l for l in reply["body"].splitlines())
        hdr = {"SE": f"Från: {reply['frm']}\nSkickat: {stamp}\nTill: {', '.join(reply['to'])}\nÄmne: {reply['subject']}",
               "DE": f"Von: {reply['frm']}\nGesendet: {stamp}\nAn: {', '.join(reply['to'])}\nBetreff: {reply['subject']}",
               "ES": f"De: {reply['frm']}\nEnviado el: {stamp}\nPara: {', '.join(reply['to'])}\nAsunto: {reply['subject']}",
               "UK": f"From: {reply['frm']}\nSent: {stamp}\nTo: {', '.join(reply['to'])}\nSubject: {reply['subject']}"}[co]
        body = body + "\n\n" + hdr + "\n\n" + quoted
    m = dict(date=d, frm=A(frm), to=[A(t) for t in to], cc=[A(c) for c in cc], subject=subject, body=body, att=list(att),
             msgid=msgid, reply=reply["msgid"] if reply else None, refs=refs, kind=kind, ref=ref, fact=fact,
             addrs=[em(frm)] + [em(t) for t in to] + [em(c) for c in cc], sender=em(frm))
    MSGS.append(m)
    return m


def att_file(path, name=None):
    if os.path.exists(path):
        with open(path, "rb") as f:
            return (name or os.path.basename(path), f.read())
    return None


def _inv_bytes(x):
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "x.pdf")
        (fakturor.sap_invoice_de_es if x["seller"] == "DE" else fakturor.fortnox_invoice)(x, p)
        return open(p, "rb").read()


# ------------------------------------------------------------------ IC invoices sent by Fortnox / SAP
def ic_invoice_mails(sample=False):
    docs = [x for x in IC if x["kind"] != "dividend" and START <= x["date"] <= END]
    if sample:
        docs = [next(x for x in docs if x["trap"] == "T06"), next(x for x in docs if x["seller"] == "DE")]
    to_of = {"DE": BUCH, "ES": ES_ADMIN, "UK": UK_ACC, "SE": ("Lindqvist Sverige AB Leverantörsfakturor", "lev.faktura@lindqvistgroup.se")}
    for x in docs:
        r = R("icmail", x["id"])
        if x["seller"] == "DE":
            frm = ("Lindqvist Deutschland GmbH – Rechnungsversand", "rechnung@lindqvist-group.de")
            body = (f"Sehr geehrte Damen und Herren,\n\nanbei erhalten Sie unsere Rechnung {x['number']} vom {d_de(x['date'])} "
                    f"über {n_de(x['total'])} EUR.\n\nDiese E-Mail wurde automatisch erstellt.\n\nLindqvist Deutschland GmbH · Billbrookdeich 210 · 22113 Hamburg")
            m = send(when(x["date"], 18, r.randint(0, 59), "DE"), frm, [ES_ADMIN], f"Rechnung {x['number']} Lindqvist Deutschland GmbH",
                     body, cc=[BUCH], att=[(ic_docs.inv_name(x), _inv_bytes(x))], kind="ic_invoice", ref=x["id"], co="DE")
            continue
        to = to_of[x["buyer"]]
        if x["trap"] == "T02":
            to = ("Rechnungseingang Lindqvist DE", "rechnungseingang@lindqvist-hamburg.de")   # the old address
        kind = {"goods": "Faktura", "credit": "Kreditfaktura", "fee": "Faktura", "interest": "Räntefaktura"}[x["kind"]]
        body = (f"Hej!\n\nHär kommer {kind.lower()} {x['number']} från {ic_name(x['seller'])}.\n"
                f"Please find attached {('credit note' if x['kind'] == 'credit' else 'invoice')} {x['number']} from {ic_name(x['seller'])}.\n\n"
                f"Fakturadatum / Invoice date: {d_sv(x['date'])}\nFörfallodatum / Due date: {d_sv(x['due'])}\n"
                f"Belopp / Amount: {n_sv(x['total'])} {x['ccy']}\n\nMed vänliga hälsningar\n{ic_name(x['seller'])}\n\n"
                "Detta mejl har skickats från Fortnox. Svara inte på detta mejl; kontakta ekonomi@lindqvistgroup.se.")
        send(when(x["date"], 16, r.randint(0, 59)), ("Lindqvist Sverige AB via Fortnox" if x["seller"] == "SE" else "Lindqvist Nordic Group AB via Fortnox", "noreply@fortnox-faktura.se"),
             [to], f"{kind} {x['number']} från {ic_name(x['seller'])}", body, cc=[EKONOMI],
             att=[(ic_docs.inv_name(x), _inv_bytes(x))], kind="ic_invoice", ref=x["id"])


# ------------------------------------------------------------------ monthly close threads
def close_threads(sample=False):
    months = [(2026, 9), (2026, 11)] if sample else PERIOD
    for (y, m) in months:
        me = V.month_end(y, m)
        d0 = V.nth_bd(*V.add_months(y, m, 1), 1, "SE") if (y, m) != (2026, 11) else dt.date(2026, 12, 1)
        dl = V.nth_bd(*V.add_months(y, m, 1), 5, "SE")
        mon_en = MONTHS_EN[m]
        body = (f"Hi all,\n\nTime for the {mon_en} close. Please send by {d_uk(dl)} (working day 5):\n\n"
                "1. Trial balance at month end (SAP Saldenliste / Sage TB / sumas y saldos)\n"
                "2. Intercompany balances per counterparty, in transaction currency\n"
                "3. Bank balances at month end\n4. Anything unusual (accruals, disputes, credit notes not yet received)\n\n"
                f"Spain: as usual the full pack (sumas y saldos, libros registro emitidas/recibidas, both bank statements, mayor de cuentas del grupo, "
                f"IC balance confirmation at {d_es(me)}).\n\nRates for {mon_en}: EUR {V.m_close(y, m, 'EUR')} / GBP {V.m_close(y, m, 'GBP')} (closing), "
                f"average EUR {V.m_avg(y, m, 'EUR')} / GBP {V.m_avg(y, m, 'GBP')}.\n\n{sig(ERIK)}")
        t = send(when(d0, 8, 12), ERIK, [CLAUDIA, CARMEN, AMY], f"Month-end close {mon_en} {y} – reporting by WD5", body, cc=[MARIA, KARIN],
                 kind="close_request", ref=f"{y}-{m:02d}")
        r = R("close", y, m)
        # Germany
        sal = att_file(Out.p(F_DE, "ERP - SAP", "Sachkontensalden", f"Saldenliste LQDE {y}-{m:02d}.xlsx"))
        dd = V.nth_bd(*V.add_months(y, m, 1), 4, "DE") if (y, m) != (2026, 11) else dt.date(2026, 12, 4)
        bal_de = V.ic_balances(me)
        sek = -sum((v_ for (c, p, g), v_ in bal_de.items() if c == "DE" and p == "SE" and g == "2460"), Z)
        txt = (f"Hallo Erik,\n\nanbei die Saldenliste {MONATE[m]} {y}. Verbindlichkeiten gegenüber Lindqvist Sverige AB laut SAP: "
               f"{n_de(sek)} EUR, Darlehen NG unverändert 4.000.000,00 EUR.\n")
        if (y, m) == (2026, 11):
            txt += ("\nZur Info: eine Rechnung vom 26.11. aus Göteborg liegt uns nicht vor (Lieferung ist angekommen). "
                    "Bitte noch einmal an buchhaltung@lindqvist-group.de schicken, die alte Adresse rechnungseingang@ gibt es seit Juni nicht mehr.\n")
        if (y, m) == (2026, 10):
            txt += "\nDie Dividende (1,5 Mio. EUR) ist zum 15.10. als Verbindlichkeit gegenüber NG gebucht, Auszahlung Anfang November.\n"
        send(when(dd, 15, r.randint(0, 59), "DE"), CLAUDIA, [ERIK], f"AW: Month-end close {mon_en} {y} – reporting by WD5",
             txt + f"\n{sig(CLAUDIA)}", cc=[MARIA], att=[a for a in [sal] if a], reply=t, kind="close_reply", ref=f"DE-{y}-{m:02d}", co="DE")
        # UK
        tb = att_file(Out.p(F_UK_, "Contabilidad - Sage", "Trial Balance", f"Trial Balance {MONTHS_EN[m]} {y}.csv")) if False else None
        ma = att_file(Out.p("UK - Lindqvist UK Ltd", "Archivos - OneDrive", "Management Accounts", f"Lindqvist UK - Management Accounts {MONTHS_EN[m]} {y}.xlsx"))
        tb = att_file(Out.p("UK - Lindqvist UK Ltd", "Contabilidad - Sage", "Trial Balance", f"Trial Balance {MONTHS_EN[m]} {y}.csv"))
        du = V.nth_bd(*V.add_months(y, m, 1), 3, "UK") if (y, m) != (2026, 11) else dt.date(2026, 12, 3)
        utxt = f"Hi Erik,\n\nPlease find attached the trial balance and management accounts for {mon_en}.\n"
        if (y, m) == (2026, 9):
            utxt += "\nNote: Gothenburg's last invoice of September (dated 30/9) arrived with the goods on 2/10, so it is in our October ledger.\n"
        if (y, m) >= (2026, 9):
            utxt += "\nMargin is down again – Ashworth is still on the fixed 2025 prices, and the new IC price list from 1 Sep hurts.\n"
        send(when(du, 14, r.randint(0, 59), "UK"), AMY, [ERIK], f"RE: Month-end close {mon_en} {y} – reporting by WD5",
             utxt + f"\n{sig(AMY)}", cc=[MARIA], att=[a for a in (tb, ma) if a], reply=t, kind="close_reply", ref=f"UK-{y}-{m:02d}", co="UK")
        # Spain: Carmen sends the pack (partly, for November)
        folder = Out.p("ES - Lindqvist Ibérica S.L.", "Documentación enviada (PDF)", f"{y}-{m:02d} Cierre {MESES[m]}")
        files = []
        if os.path.isdir(folder):
            for fn in sorted(os.listdir(folder)):
                if fn.endswith(".pdf"):
                    files.append(att_file(os.path.join(folder, fn)))
        ds = V.nth_bd(*V.add_months(y, m, 1), 6, "ES") if (y, m) != (2026, 11) else dt.date(2026, 12, 4)
        if (y, m) == (2026, 11):
            stxt = ("Hola Erik,\n\nTe adjunto lo que tengo de noviembre: sumas y saldos (provisional, la gestoría todavía no ha cerrado), "
                    "el libro de emitidas y el extracto del Banco de Levante.\nEl resto te lo mando la semana que viene en cuanto me lo pase Vicent.\n\n" +
                    sig(CARMEN))
        else:
            stxt = (f"Hola Erik,\n\nAdjunto la documentación del cierre de {MESES[m]}: sumas y saldos, libros registro, extractos de los dos bancos, "
                    f"mayor de cuentas del grupo, modelos 303 y 349.\n" + ("Las facturas de Suecia escaneadas están en la carpeta compartida.\n" if m != 8 else
                    "En agosto hemos estado cerrados dos semanas, por eso hay menos facturas.\n") + "\n" + sig(CARMEN))
        send(when(ds, 13, r.randint(0, 59), "ES"), CARMEN, [ERIK], f"RE: Month-end close {mon_en} {y} – reporting by WD5", stxt, cc=[MARIA],
             att=[f for f in files if f], reply=t, kind="close_reply", ref=f"ES-{y}-{m:02d}", co="ES")
    # the November checklist for Spain (persona B)
    e = send(when(dt.date(2026, 12, 4), 16, 40), ERIK, [CARMEN], "Spain – November close: what we still need",
             "Hola Carmen,\n\nThank you for today's files. For the November close I still need from Spain:\n\n"
             "1. Libro registro de facturas recibidas – noviembre\n2. Extracto Caixa Turia – noviembre\n"
             "3. Mayor de cuentas del grupo (40300001, 40300002, 40300003, 16330000) – noviembre\n"
             "4. Confirmación de saldos intercompany a 30/11/2026 (signed)\n"
             "5. Sumas y saldos definitivo when the gestoría has closed\n\n"
             "Modelo 303 for November is not needed now (due 30/12).\n\nCould you send it by Wednesday 9/12? Gracias!\n\n" + sig(ERIK),
             cc=[MARIA], kind="checklist", ref="ES-2026-11", fact="ES_NOV_MISSING")


F_UK_ = "UK - Lindqvist UK Ltd"


# ------------------------------------------------------------------ hand-written threads (facts that live in e-mail)
def fact_threads():
    x15 = next(x for x in IC if x["trap"] == "T15")
    t = send(when(dt.date(2026, 9, 21), 9, 4, "DE"), JENS, [PER], "Lieferung KW 36 – beschädigte Palette / damaged pallet",
             "Hi Per,\n\none pallet of last week's delivery (your invoice " + x15["number"] + ") arrived with a broken corner – 3 gearmotors and a box of "
             "bearings damaged, photos attached in the next mail. The customer needs them on Friday so we will order new ones locally.\n\n"
             "Can we simply deduct EUR 3,250 from the payment instead of you sending a credit note? Saves everybody time.\n\n" + sig(JENS),
             kind="fact", ref=x15["id"], co="DE", fact="T15")
    t2 = send(when(dt.date(2026, 9, 21), 13, 27), PER, [JENS], "SV: Lieferung KW 36 – beschädigte Palette / damaged pallet",
              "Hi Jens,\n\nsorry about that – the pallet was double-stacked at Hisingen Åkeri. Yes, fine, deduct EUR 3 250 when you pay "
              + x15["number"] + ". I'll tell the order desk.\n\n" + sig(PER), reply=t, kind="fact", ref=x15["id"], fact="T15")
    send(when(dt.date(2026, 9, 21), 14, 2, "DE"), JENS, [CLAUDIA], "WG: Lieferung KW 36 – beschädigte Palette / damaged pallet",
         "Claudia, bitte bei Zahlung der Rechnung " + x15["number"] + " 3.250,00 EUR abziehen – mit Per abgesprochen, siehe unten.\n\nJens",
         reply=t2, kind="fact", ref=x15["id"], co="DE", fact="T15")
    # T16 Spain returns the invoice with Swedish VAT
    x16 = next(x for x in IC if x["trap"] == "T16" and x["vat"] > 0)
    t = send(when(dt.date(2026, 8, 31), 10, 15, "ES"), CARMEN, [EKONOMI], f"Factura {x16['number']} – IVA sueco / Swedish VAT",
             f"Buenos días,\n\nhemos recibido la factura {x16['number']} del {d_es(x16['date'])} con IVA sueco del 25 % ({n_es(x16['vat'])} EUR). "
             "Somos una sociedad española con NIF-IVA ESB21726617, la operación es una entrega intracomunitaria exenta.\n"
             "No la podemos registrar. ¿Podéis enviar un abono y una factura nueva sin IVA?\n\n" + sig(CARMEN), kind="fact", ref=x16["id"], co="ES", fact="T16")
    send(when(dt.date(2026, 9, 3), 11, 2), (EXTRA["se_ar"][0], EXTRA["se_ar"][2]), [CARMEN], f"SV: Factura {x16['number']} – IVA sueco / Swedish VAT",
         f"Hi Carmen,\n\nsorry for this – the customer card had the wrong VAT type after the system update. Credit note and new invoice without VAT "
         f"are sent today from Fortnox.\n\nBest regards\n{EXTRA['se_ar'][0]}\nKundreskontra, Lindqvist Sverige AB", cc=[EKONOMI, MARIA], reply=t, kind="fact",
         ref=x16["id"], fact="T16")
    # T06 invoice in SEK
    x6 = next(x for x in IC if x["trap"] == "T06")
    t = send(when(dt.date(2026, 9, 15), 9, 30), MARIA, [CARMEN], f"Invoice {x6['number']} – payment received",
             f"Hi Carmen,\n\nwe received EUR {n_en(x6['buyer_books'][0][1])} for invoice {x6['number']} (which was issued in SEK {n_sv(x6['total'])}, my mistake – "
             "the order desk used the wrong currency). After conversion there is SEK " + n_sv(x6["total"] - x6["payments"][0]["amount"]) +
             " left open on our side. How did you convert the invoice?\n\n" + sig(MARIA), kind="fact", ref=x6["id"], fact="T06")
    send(when(dt.date(2026, 9, 16), 12, 48, "ES"), CARMEN, [MARIA], f"RE: Invoice {x6['number']} – payment received",
         f"Hola Maria,\n\nla registramos en euros al cambio de Banco de Levante del día que llegó (1 EUR = {n_es(V.ES_BANK_SEK_RATE, 4)} SEK), "
         f"total {n_es(x6['buyer_books'][0][1])} EUR, y eso es lo que pagamos. Para nosotros está saldada.\n\n" + sig(CARMEN),
         reply=t, kind="fact", ref=x6["id"], co="ES", fact="T06")
    # T04 Amy's question about the credit note (unanswered)
    x4 = next(x for x in IC if x["trap"] == "T04")
    send(when(dt.date(2026, 9, 9), 15, 20, "UK"), AMY, [MARIA], "Intercompany difference August",
         f"Hi Maria,\n\nI have looked at the GBP 11,026.40 difference for August. Our ledger agrees with your statement except that your list shows "
         f"document {x4['number']} as minus 5,513.20 and we have it at 5,513.20 (Ryan posted it on 24/08). Is it an invoice or a credit? "
         "It is on hold in Sage until we hear from you.\n\n" + sig(AMY), kind="fact", ref=x4["id"], co="UK", fact="T04")
    # T03 Maria to Claudia
    x3 = next(x for x in IC if x["trap"] == "T03")
    t = send(when(dt.date(2026, 11, 10), 10, 5), MARIA, [CLAUDIA], "IC difference October – Lindqvist Sverige / Deutschland",
             f"Hi Claudia,\n\nat 31 October SAP shows EUR {n_en(x3['total'])} more payable to Sweden than our receivable. I cannot find it – could you send me "
             "the open items list for vendor 900010?\n\n" + sig(MARIA), kind="fact", ref=x3["id"], fact="T03")
    send(when(dt.date(2026, 11, 12), 16, 51, "DE"), CLAUDIA, [MARIA], "AW: IC difference October – Lindqvist Sverige / Deutschland",
         "Hallo Maria,\n\nanbei die OP-Liste (Kreditor 900010). Ich bin diese Woche im Jahresabschluss-Audit, schaue mir die Differenz nächste Woche an.\n\n" + sig(CLAUDIA),
         reply=t, att=[a for a in [att_file(Out.p(F_DE, "ERP - SAP", "Kreditorenposten FBL1N LQDE 01.06.2026-30.11.2026.xlsx"), "OP-Liste Kreditor 900010.xlsx")] if a],
         kind="fact", ref=x3["id"], co="DE", fact="T03")
    # Hollins (UK) and the price increase memo
    send(when(dt.date(2026, 8, 24), 8, 40), PER, [JENS, JAVIER, SIMON], "Price increase from manufacturers 1 September",
         "Hi all,\n\nBrenner, Tecnotrasmissioni and Hydroflex confirmed price increases of 3.5–4.5 % from 1 September. Johanna updates the internal "
         "price lists (EUR and GBP) for deliveries from 1 Sep. Please plan your customer price increases now.\n\n" + sig(PER), cc=[KARIN], kind="memo")
    # board report distribution
    for (y, m) in PERIOD[:-1]:
        d = V.nth_bd(*V.add_months(y, m, 1), 9, "SE")
        send(when(d, 17, 10), KARIN, [JOHAN], f"Månadsrapport {MAN_SV[m]} {y}",
             f"Hej Johan,\n\nhär är månadsrapporten för {MAN_SV[m]}. Kortfattat i mejlet: resultatet följer i stort budget; se kommentarerna på sista sidan.\n\n" + sig(KARIN),
             cc=[ERIK], att=[a for a in [att_file(Out.p(F_SE, "Archivos - SharePoint", "Ekonomi", "Koncernredovisning", "Månadsrapporter", f"Månadsrapport {y}-{m:02d}.pdf"))] if a],
             kind="board_report")
    # IC reconciliation circulated by Maria
    for (y, m) in PERIOD[:-1]:
        d = V.nth_bd(*V.add_months(y, m, 1), 7, "SE")
        send(when(d, 15, 30), MARIA, [CLAUDIA, CARMEN, AMY], f"IC reconciliation {MONTHS_EN[m]} {y}",
             f"Hi all,\n\nattached the intercompany reconciliation for {MONTHS_EN[m]}. Please look at the differences marked 'Utreds' for your company "
             "and come back to me before the next close.\n\n" + sig(MARIA), cc=[ERIK],
             att=[a for a in [att_file(Out.p("Intercompany", "IC-avstämning", f"IC-avstämning {y}-{m:02d}.xlsx"))] if a], kind="ic_recon")


# ------------------------------------------------------------------ noise
NOISE_SE = [("Fortnox", "nyheter@fortnox-nyheter.se", "Nyheter i Fortnox – {m}", "Hej!\n\nI {m} lanserar vi förbättrad valutahantering i leverantörsreskontran och nya rapporter.\n\nLäs mer på vår webb.\n\nFortnox AB"),
            ("Industrinytt Väst", "nyhetsbrev@industrinyttvast.se", "Veckans industrinyheter v.{w}", "Veckans nyheter från västsvensk industri: orderingång, investeringar och nya etableringar i regionen.\n\nAvregistrera dig här."),
            ("SharePoint Online", "no-reply@sharepointonline.com", "Erik Johansson har delat \"Koncernkonsolidering\" med dig", "Erik Johansson har delat en mapp med dig.\n\nÖppna"),
            ("Anders Berg", "anders.berg@lindqvistgroup.se", "Planerat underhåll av Fortnox-integrationen {d}", "Hej alla,\n\nintegrationen mellan orderdesk och Fortnox stängs av lördag kl. 06–10 för uppdatering.\n\n/Anders\nIT-chef"),
            ("Kattegatt Bank", "foretag@kattegattbank.se", "Ditt kontoutdrag för {m} finns i Internetbanken", "Hej!\n\nDitt kontoutdrag är nu tillgängligt i Internetbanken Företag.\n\nKattegatt Bank AB"),
            ("Konferens Ekonomidagarna", "info@ekonomidagarna-gbg.se", "Sista chansen: Ekonomidagarna i Göteborg", "Boka din plats på årets konferens för redovisning och controlling."),
            ("Sofia Lindberg", "sofia.lindberg@lindqvistgroup.se", "Julbord 2026 – anmälan", "Hej!\n\nÅrets julbord blir den 11 december på Eriksbergshallen. Anmäl dig senast 27/11.\n\nSofia")]
NOISE_DE = [("SAP Fiori Benachrichtigung", "no-reply@lqde-s4.lindqvist-group.de", "Workflow: Rechnung zur Freigabe ({d})", "Sie haben eine neue Aufgabe in Ihrem Posteingang: Lieferantenrechnung prüfen und freigeben."),
            ("Hamburger Wirtschaftsnachrichten", "newsletter@hh-wirtschaft-news.de", "Newsletter KW {w}", "Die wichtigsten Wirtschaftsnachrichten aus Hamburg und dem Norden."),
            ("Elbufer Bank", "service@elbufer-bank.de", "Ihr Kontoauszug {m} ist verfügbar", "Sehr geehrte Kundin, sehr geehrter Kunde,\n\nIhr elektronischer Kontoauszug steht im Online-Banking bereit."),
            ("IHK-Seminare Nord", "seminare@ihk-seminare-nord.de", "E-Rechnung ab 2027: Was Unternehmen jetzt tun müssen", "Ab 1.1.2027 müssen größere Unternehmen E-Rechnungen ausstellen. Melden Sie sich zum Webinar an.")]


def noise(sample=False):
    d = START
    k = 0
    while d <= END:
        if d.weekday() < 5:
            r = R("noise", d)
            if r.random() < (0.30 if not sample else 0.02):
                n = NOISE_SE[r.randint(0, len(NOISE_SE) - 1)]
                to = [r.choice([ERIK, MARIA, KARIN, EKONOMI])]
                send(when(d, r.randint(6, 18), r.randint(0, 59)), (n[0], n[1]), to,
                     n[2].format(m=MAN_SV[d.month], w=d.isocalendar()[1], d=d_sv(d)), n[3].format(m=MAN_SV[d.month]), kind="noise")
            if r.random() < (0.20 if not sample else 0.02):
                n = NOISE_DE[r.randint(0, len(NOISE_DE) - 1)]
                send(when(d, r.randint(6, 18), r.randint(0, 59), "DE"), (n[0], n[1]), [r.choice([CLAUDIA, BUCH])],
                     n[2].format(m=MONATE[d.month], w=d.isocalendar()[1], d=d_de(d)), n[3], kind="noise", co="DE")
        d += dt.timedelta(days=1)


# ------------------------------------------------------------------ Germany: supplier invoices and customer mail
def de_flow(sample=False):
    ps = [p for p in V.PURCH if p["company"] == "DE" and START <= p["date"] <= END]
    if sample:
        ps = ps[:2]
    for p in ps:
        sp = V.SUPP[("DE", p["supplier"])]
        r = R("demail", p["number"])
        dom = V.slug(sp["name"].split()[0])[:14]
        frm = (sp["name"], f"rechnung@{dom}.de")
        body = (f"Sehr geehrte Damen und Herren,\n\nim Anhang erhalten Sie unsere Rechnung {p['number']} vom {d_de(p['date'])} über "
                f"{n_de(p['total'])} EUR (netto {n_de(p['net'])} EUR zzgl. 19 % USt.).\nZahlbar bis {d_de(p['due'])} ohne Abzug.\n\n"
                f"Mit freundlichen Grüßen\n{sp['name']}")
        send(when(p["date"], r.randint(7, 17), r.randint(0, 59), "DE"), frm, [BUCH], f"Rechnung {p['number']}", body,
             att=[(f"Rechnung_{p['number'].replace('/', '-')}.pdf", _supplier_pdf_de(p, sp))], kind="supplier_invoice", ref=p["number"], co="DE")


def _supplier_pdf_de(p, sp):
    st = [D.P(sp["name"], "h1"), D.P(f"USt-IdNr. {sp['vat']}", "s"), D.Spacer(1, 10),
          D.P("\n".join(["Lindqvist Deutschland GmbH", "Kreditorenbuchhaltung", "Billbrookdeich 210", "22113 Hamburg"])), D.Spacer(1, 10),
          D.P(f"Rechnung Nr. {p['number']}", "h2"), D.P(f"Rechnungsdatum: {d_de(p['date'])} · Leistungsdatum: {d_de(p['date'])} · Ihre Kundennummer: {V.R('kd', sp['name']).randint(10000, 99999)}"),
          D.Spacer(1, 6),
          D.table([["Pos.", "Bezeichnung", "Betrag EUR"], ["1", {"goods": "Warenlieferung lt. Lieferschein", "rent": "Miete Lager und Büro", "freight": "Transportleistungen lt. Aufstellung",
                                                                   "energy": "Strom Abrechnungszeitraum", "lease": "Leasingrate Flurförderzeuge", "temp": "Arbeitnehmerüberlassung lt. Stundennachweis",
                                                                   "it": "IT-Service und Lizenzen", "audit": "Steuerberatung / Jahresabschlussarbeiten", "packaging": "Verpackungsmaterial",
                                                                   "telecom": "Telekommunikation", "office": "Unterhaltsreinigung"}.get(p["kind"], "Leistungen"), n_de(p["net"])],
                   ["", "Nettobetrag", n_de(p["net"])], ["", "Umsatzsteuer 19 %", n_de(p["vat"])], ["", "Rechnungsbetrag", n_de(p["total"])]],
                  [14 * D.mm, 120 * D.mm, 34 * D.mm], right=(2,), bold_rows=(-1,)),
          D.Spacer(1, 8), D.P(f"Zahlbar bis {d_de(p['due'])} ohne Abzug auf unser Konto (siehe Fußzeile).", "s")]
    return D.pdf_bytes(st, title=f"Rechnung {p['number']}", author=sp["name"], creator="Rechnungsdruck")


# ------------------------------------------------------------------ Sweden: customer remittances and payment reminders
def customer_mails(sample=False):
    se = [x for x in V.SALES if x["company"] == "SE" and x["kind"] == "invoice"]
    # remittance advices from the largest customers: one e-mail per customer and payment day, listing the invoices paid
    pays = defaultdict(list)
    for s in se:
        c = V.CUST[("SE", s["customer"])]
        if c["tier"] == "A" and s["payments"] and START <= s["payments"][0][0] <= END:
            pays[(s["customer"], s["payments"][0][0])].append(s)
    keys = sorted(pays)
    if sample:
        keys = keys[:1]
    for (cid, d) in keys:
        c = V.CUST[("SE", cid)]
        r = R("remit", cid, d)
        if r.random() > 0.45:
            continue
        lines = "\n".join(f"  Faktura {s['number']}  {d_sv(s['date'])}  {n_sv(s['total'])} {s['ccy']}" for s in pays[(cid, d)])
        tot = sum(s["total"] for s in pays[(cid, d)])
        send(when(d, r.randint(7, 11), r.randint(0, 59)), (f"{c['name']} Leverantörsreskontra", c["ap_email"]), [EKONOMI],
             f"Betalningsavisering {c['name']} {d_sv(d)}",
             f"Hej,\n\nVi har idag betalat följande fakturor till bankgiro {CO['SE']['bankgiro']}:\n\n{lines}\n\nSumma: {n_sv(tot)} SEK\n\n"
             f"Med vänlig hälsning\n{c['name']}\nEkonomiavdelningen", kind="remittance", ref=cid)
    # payment reminders for invoices more than ten days late
    late = [s for s in se if s["ccy"] == "SEK" and (not s["payments"] or (s["payments"][0][0] - s["due"]).days > 10)
            and s["due"] + dt.timedelta(days=10) <= END and s["date"] >= dt.date(2026, 5, 1)]
    if sample:
        late = late[:1]
    for s in late:
        c = V.CUST[("SE", s["customer"])]
        d = V.next_bd(s["due"] + dt.timedelta(days=10), "SE")
        if d < START:
            continue
        r = R("remind", s["number"])
        send(when(d, 7, r.randint(0, 59)), ("Lindqvist Sverige AB via Fortnox", "noreply@fortnox-faktura.se"), [(c["name"], c["ap_email"])],
             f"Påminnelse faktura {s['number']} från Lindqvist Sverige AB",
             f"Hej!\n\nVi har ännu inte fått betalt för faktura {s['number']} med förfallodatum {d_sv(s['due'])}, "
             f"belopp {n_sv(s['total'])} kr. Vänligen betala till bankgiro {CO['SE']['bankgiro']} med fakturanumret som referens.\n"
             "Har ni redan betalat kan ni bortse från denna påminnelse.\n\nMed vänliga hälsningar\nLindqvist Sverige AB, Kundreskontra\n"
             "Frågor: ekonomi@lindqvistgroup.se", cc=[EKONOMI], kind="reminder", ref=s["number"])


# ------------------------------------------------------------------ write
def write():
    by_box = defaultdict(list)
    for m in sorted(MSGS, key=lambda m: (m["date"], m["msgid"])):
        data = D.eml_bytes(frm=m["frm"], to=m["to"], cc=m["cc"] or None, subject=m["subject"], date=m["date"], body=m["body"],
                           msgid=m["msgid"], in_reply_to=m["reply"], references=m["refs"] or None, attachments=m["att"],
                           headers={"X-Mailer": "Microsoft Outlook 16.0", "Content-Language": "sv-SE" if "lindqvistgroup.se" in m["sender"] else "de-DE"})
        boxes = sorted({a for a in m["addrs"] if a in BOXES})
        for b in boxes:
            by_box[b].append((m, data))
        ROWS.append(dict(date=m["date"].isoformat(), sender=m["sender"], to="|".join(m["to"]), cc="|".join(m["cc"]), subject=m["subject"],
                         attachments="|".join(a[0] for a in m["att"]), mailboxes="|".join(boxes), message_id=m["msgid"], kind=m["kind"],
                         ref=m["ref"], fact=m["fact"]))
    n = 0
    for b, items in by_box.items():
        top, name = BOXES[b]
        box = D.Mailbox(Out.p(top, "Correo - Outlook", name))
        for m, data in items:
            box.add(m["date"], m["subject"], data)
        n += box.write()
        for m, _ in items:
            pass
    return n


def run(sample=False):
    MSGS.clear()
    ROWS.clear()
    ic_invoice_mails(sample)
    close_threads(sample)
    fact_threads()
    customer_mails(sample)
    noise(sample)
    de_flow(sample)
    n = write()
    for top, name in BOXES.values():
        p = Out.p(top, "Correo - Outlook", name)
        if os.path.isdir(p):
            for fn in os.listdir(p):
                reg(os.path.join(p, fn), "email", "DE" if top == F_DE else "SE")
    return n
